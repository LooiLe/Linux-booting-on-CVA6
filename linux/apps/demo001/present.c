#define _GNU_SOURCE
#include "client.h"
#include "prime.h"

#include <errno.h>
#include <inttypes.h>
#include <poll.h>
#include <sched.h>
#include <stdio.h>
#include <sys/utsname.h>
#include <unistd.h>

#define SNAPSHOT_MS 300
#define NS_PER_MS UINT64_C(1000000)

static int exchange(struct connection *c, const char *label, uint64_t command,
                    uint64_t a, uint64_t b, struct frame *reply)
{
    printf("request  %-9s arg1=%" PRIu64 " arg2=%" PRIu64 "\n", label, a, b);
    uint64_t start = now_ns();
    int result = call(c, command, a, b, reply);
    printf("response %-9s rc=%d round_trip_us=%" PRIu64 "\n",
           label, result, (now_ns() - start) / 1000);
    return result;
}

static int collect(struct connection *c, uint64_t id, uint64_t state, uint64_t count)
{
    struct frame report;
    if (await_job(c, id, 3500, &report))
        return -1;
    printf("collected job=%" PRIu64 " state=%s primes=%" PRIu64 " tid=%" PRIu64 "\n",
           id, state_name(report.value[STATE]), report.value[COUNT], report.value[TID]);
    return report.value[ID] == id && report.value[STATE] == state &&
           (state != DONE || report.value[COUNT] == count) ? 0 : -1;
}

static int jobs(struct connection *c)
{
    struct frame long_job, short_job, reply;
    if (exchange(c, "SUBMIT", SUBMIT, PRIME_LIMIT, 5000, &long_job) ||
        exchange(c, "SUBMIT", SUBMIT, 100, 3000, &short_job))
        return -1;
    uint64_t long_id = long_job.value[ID];
    uint64_t end = now_ns() + 500 * NS_PER_MS;
    do {
        if (call(c, STATUS, long_id, 0, &reply))
            return -1;
        if (reply.value[STATE] == QUEUED)
            pause_ms(2);
    } while (reply.value[STATE] == QUEUED && now_ns() < end);
    if (exchange(c, "STATUS", STATUS, long_id, 0, &reply))
        return -1;
    printf("job=%" PRIu64 " state=%s while another job is retained\n",
           reply.value[ID], state_name(reply.value[STATE]));
    if (reply.value[STATE] != RUNNING) {
        puts("Running status was not captured. Job-management test is inconclusive.");
        return -1;
    }
    if (exchange(c, "CANCEL", CANCEL, long_id, 0, &reply) ||
        collect(c, long_id, CANCELLED, 0) ||
        collect(c, short_job.value[ID], DONE, 25) ||
        exchange(c, "SUBMIT", SUBMIT, PRIME_LIMIT, 1, &reply) ||
        collect(c, reply.value[ID], EXPIRED, 0) ||
        exchange(c, "SUBMIT", SUBMIT, 1000, 3000, &reply) ||
        collect(c, reply.value[ID], DONE, 168) ||
        exchange(c, "INFO", INFO, 0, 0, &reply))
        return -1;
    printf("retained_jobs=%" PRIu64 "\n", reply.value[BATCHES]);
    return reply.value[BATCHES] ? -1 : 0;
}

static void print_delta(uint64_t before, uint64_t after)
{
    if (before == NO_COUNTER || after == NO_COUNTER || after < before)
        fputs("unavailable", stdout);
    else
        printf("%" PRIu64 "->%" PRIu64 " (+%" PRIu64 ")", before, after, after - before);
}

static void worker_row(uint64_t elapsed, const struct frame *status,
                       uint64_t increment, uint64_t rtt)
{
    const uint64_t *v = status->value;
    printf("%10" PRIu64 " | %7" PRIu64 " | %7" PRIu64 " | %5" PRIu64 " | ",
           elapsed, v[TID], v[BATCHES], increment);
    if (v[CPU_NS] == NO_COUNTER)
        printf("%11s", "unavailable");
    else
        printf("%11" PRIu64, v[CPU_NS] / NS_PER_MS);
    printf(" | %6" PRIu64 " | %s\n", rtt, state_name(v[STATE]));
}

static int live_workers(struct connection *c, unsigned seconds)
{
    struct frame pair, rows[2];
    if (exchange(c, "LIVE", LIVE_SAMPLE, seconds, 0, &pair))
        return -1;
    uint64_t ids[] = { pair.value[ID], pair.value[STATE] };
    uint64_t previous[2] = {0}, cpu[2] = {NO_COUNTER, NO_COUNTER};
    bool done[2] = {false, false};
    uint64_t stop = now_ns() + (seconds + 4) * UINT64_C(1000000000);

    puts("Sampled worker progress. Each row is a separate STATUS exchange.");
    puts("Elapsed ms |     TID | Batches | Delta |      CPU ms | RTT us | State");
    do {
        for (unsigned i = 0; i < 2; ++i) {
            if (done[i])
                continue;
            uint64_t start = now_ns();
            if (call(c, STATUS, ids[i], 0, &rows[i]))
                return -1;
            const uint64_t *v = rows[i].value;
            uint64_t now = now_ns();
            done[i] = v[STATE] >= DONE;
            if (v[ID] != ids[i] || v[BATCHES] < previous[i] ||
                (v[CPU_NS] != NO_COUNTER && cpu[i] != NO_COUNTER && v[CPU_NS] < cpu[i]))
                return -1;
            if (v[WINDOW_START] && v[TID])
                worker_row((now - v[WINDOW_START]) / NS_PER_MS, &rows[i],
                           v[BATCHES] - previous[i], (now - start) / 1000);
            previous[i] = v[BATCHES];
            cpu[i] = v[CPU_NS];
        }
        if (done[0] && done[1])
            break;
        pause_ms(SNAPSHOT_MS);
    } while (now_ns() < stop);

    if (!done[0] || !done[1]) {
        puts("Live sample exceeded its client observation budget.");
        return -1;
    }
    const uint64_t *a = rows[0].value, *b = rows[1].value;
    bool progress = a[STATE] == DONE && b[STATE] == DONE && a[TID] != b[TID] &&
                    a[WINDOW_START] && a[WINDOW_START] == b[WINDOW_START] &&
                    a[WINDOW_END] == b[WINDOW_END] && a[BATCHES] && b[BATCHES];
    struct frame released;
    for (unsigned i = 0; i < 2; ++i) {
        const uint64_t *v = rows[i].value;
        printf("TID %" PRIu64 " voluntary ", v[TID]);
        print_delta(v[VOL_BEFORE], v[VOL_AFTER]);
        fputs("  involuntary ", stdout);
        print_delta(v[INV_BEFORE], v[INV_AFTER]);
        putchar('\n');
        if (exchange(c, "COLLECT", STATUS, ids[i], 1, &released) ||
            released.value[STATE] != v[STATE])
            return -1;
    }
    printf("live_worker_progress=%s\n", progress ? "PASS" : "INCONCLUSIVE");
    puts("Sampled progress and counter totals do not identify scheduling transitions.");
    return progress ? 0 : -1;
}

static void next_stage(unsigned seconds, bool step)
{
    if (!step) {
        printf("Next stage in %u s.\n", seconds);
        pause_ms((long)seconds * 1000);
        return;
    }
    printf("Enter to advance, or auto-advance in %u s.\n", seconds);
    uint64_t end = now_ns() + seconds * UINT64_C(1000000000);
    uint64_t now;
    while ((now = now_ns()) < end) {
        struct pollfd input = { .fd = STDIN_FILENO, .events = POLLIN };
        int rc = poll(&input, 1, (int)((end - now + NS_PER_MS - 1) / NS_PER_MS));
        if (rc < 0 && errno == EINTR)
            continue;
        if (rc > 0 && (input.revents & POLLIN)) {
            char ch;
            ssize_t n = read(STDIN_FILENO, &ch, 1);
            if ((n == 1 && ch != '\n') || (n < 0 && errno == EINTR))
                continue;
        }
        return;
    }
}

int run_presentation(struct connection *c, const struct frame *info,
                     const struct presentation *options)
{
    uint64_t began = now_ns();
    struct utsname os;
    if (uname(&os) < 0)
        return -1;
    unsigned hold = (options->duration - options->sample) / 3;
    cpu_set_t affinity;
    puts("\nDEMO-001P | Linux processes, pipes and POSIX workers");
    printf("Linux %s | %s | CPUs online: %ld", os.release, os.machine,
           sysconf(_SC_NPROCESSORS_ONLN));
    if (sched_getaffinity(0, sizeof(affinity), &affinity) == 0)
        printf(" | allowed by affinity: %d\n", CPU_COUNT(&affinity));
    else
        puts(" | affinity: unavailable");
    printf("Client %ld | Service %ld | Workers %" PRIu64 ", %" PRIu64 "\n",
           (long)getpid(), (long)c->child, info->value[STATE], info->value[COUNT]);
    printf("Scheduling policy IDs: client %d, service %d (0 = SCHED_OTHER)\n",
           sched_getscheduler(0), sched_getscheduler(c->child));

    puts("\n1. Pipe requests, concurrent jobs, cancellation and deadline");
    if (jobs(c))
        return -1;
    next_stage(hold, options->step);
    puts("\n2. Live CPU-bound workers");
    if (live_workers(c, options->sample))
        return -1;
    next_stage(hold, options->step);
    puts("\n3. Open-writer empty-pipe poll timeouts");
    if (kernel_timeouts(true))
        return -1;
    puts("Individual observations. The job deadline was a separate userspace check.");
    next_stage(options->duration - options->sample - hold * 2, options->step);

    struct frame info_after;
    if (exchange(c, "INFO", INFO, 0, 0, &info_after) || info_after.value[BATCHES])
        return -1;
    puts("4. Cleanup | retained_jobs=0 | requesting service shutdown");
    printf("presentation_checks=PASS elapsed_ms=%" PRIu64 "\n",
           (now_ns() - began) / NS_PER_MS);
    return 0;
}
