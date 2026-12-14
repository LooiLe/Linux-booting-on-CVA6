#define _GNU_SOURCE
#include "ipc.h"
#include "prime.h"
#include "service.h"

#include <ctype.h>
#include <errno.h>
#include <inttypes.h>
#include <poll.h>
#include <sched.h>
#include <signal.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

struct connection { int requests; int replies; pid_t child; };

static const char *state_name(uint64_t state)
{
    static const char *const names[] = { "unknown", "queued", "running",
                                         "done", "expired", "cancelled" };
    return state < sizeof(names) / sizeof(*names) ? names[state] : names[0];
}

static int call(struct connection *c, uint64_t command, uint64_t a, uint64_t b,
                struct frame *reply)
{
    const struct frame request = { .value = {command, a, b} };
    if (send_frame(c->requests, &request, 2000) != 1 ||
        receive_frame(c->replies, reply, 2000) != 1) {
        fprintf(stderr, "IPC failed for command %" PRIu64 "\n", command);
        return -1;
    }
    return (int)reply->value[RESULT];
}

static void pause_ms(long ms)
{
    struct timespec remaining = { .tv_sec = ms / 1000, .tv_nsec = (ms % 1000) * 1000000 };
    while (nanosleep(&remaining, &remaining) < 0 && errno == EINTR)
        continue;
}

static int await_job(struct connection *c, uint64_t id, unsigned ms, struct frame *r)
{
    uint64_t end = now_ns() + (uint64_t)ms * 1000000;
    do {
        int result = call(c, STATUS, id, 1, r);
        if (result)
            return -1;
        if (r->value[STATE] >= DONE)
            return 0;
        pause_ms(5);
    } while (now_ns() < end);
    fprintf(stderr, "job %" PRIu64 " did not finish in the client wait budget\n", id);
    return -1;
}

static void print_counter(const char *label, uint64_t before, uint64_t after)
{
    if (before == NO_COUNTER || after == NO_COUNTER || after < before)
        printf(" %s=unavailable", label);
    else
        printf(" %s=%" PRIu64 "->%" PRIu64 "(+%" PRIu64 ")", label, before, after, after - before);
}

static void print_job(const struct frame *r)
{
    const uint64_t *v = r->value;
    printf("job=%" PRIu64 " state=%s count=%" PRIu64 " batches=%" PRIu64
           " tid=%" PRIu64 " cpu_ns=%" PRIu64 " wall_ns=%" PRIu64,
           v[ID], state_name(v[STATE]), v[COUNT], v[BATCHES], v[TID], v[CPU_NS], v[WALL_NS]);
    if (v[STATE] >= DONE) {
        print_counter("vol", v[VOL_BEFORE], v[VOL_AFTER]);
        print_counter("invol", v[INV_BEFORE], v[INV_AFTER]);
    }
    putchar('\n');
}

static int kernel_timeouts(void)
{
    const int requested[] = {5, 10, 25, 100, 500};
    int fd[2];
    if (pipe_pair(fd) < 0)
        return -1;
    int failed = 0;
    for (size_t i = 0; i < sizeof(requested) / sizeof(*requested); ++i) {
        struct pollfd p = { .fd = fd[0], .events = POLLIN };
        uint64_t start = now_ns();
        uint64_t end = start + (uint64_t)requested[i] * 1000000;
        int rc;
        unsigned interruptions = 0;
        int remaining = requested[i];
        while ((rc = poll(&p, 1, remaining)) < 0 && errno == EINTR) {
            ++interruptions;
            uint64_t now = now_ns();
            remaining = now >= end ? 0 : (int)((end - now + 999999) / 1000000);
        }
        uint64_t elapsed = now_ns() - start;
        printf("kernel_wait requested_ms=%d elapsed_us=%" PRIu64
               " poll_rc=%d revents=%d eintr=%u\n",
               requested[i], elapsed / 1000, rc, p.revents, interruptions);
        if (rc != 0 || p.revents || elapsed < (uint64_t)requested[i] * 1000000)
            failed = 1;
    }
    close(fd[0]);
    close(fd[1]);
    return failed ? -1 : 0;
}

static int sampling(struct connection *c)
{
    struct frame pair, probe, a, b;
    if (call(c, SAMPLE, 0, 0, &pair))
        return -1;
    uint64_t start = now_ns();
    uint64_t query_start;
    do {
        query_start = now_ns();
        if (call(c, STATUS, pair.value[ID], 0, &probe))
            return -1;
        if (probe.value[STATE] == QUEUED)
            pause_ms(1);
    } while (probe.value[STATE] == QUEUED && now_ns() - start < 250000000);
    bool responsive = probe.value[STATE] == RUNNING;
    printf("service_query_during_work state=%s latency_us=%" PRIu64 "\n",
           state_name(probe.value[STATE]), (now_ns() - query_start) / 1000);
    if (await_job(c, pair.value[ID], 2500, &a) ||
        await_job(c, pair.value[STATE], 2500, &b))
        return -1;
    print_job(&a);
    print_job(&b);
    uint64_t *x = a.value, *y = b.value;
    bool overlap = x[START_NS] < y[END_NS] && y[START_NS] < x[END_NS];
    bool evidence = x[STATE] == DONE && y[STATE] == DONE && x[TID] != y[TID] &&
                    x[CPU_NS] && y[CPU_NS] && x[BATCHES] && y[BATCHES] &&
                    x[WINDOW_START] == y[WINDOW_START] && x[WINDOW_END] == y[WINDOW_END] &&
                    overlap && responsive;
    printf("shared_window start_ns=%" PRIu64 " end_ns=%" PRIu64
           " worker1=%" PRIu64 "..%" PRIu64 " worker2=%" PRIu64 "..%" PRIu64 " result=%s\n",
           x[WINDOW_START], x[WINDOW_END], x[START_NS], x[END_NS], y[START_NS], y[END_NS],
           evidence ? "progress-observed" : "inconclusive");
    return evidence ? 0 : -1;
}

static int check_job(struct connection *c, unsigned limit, unsigned ms,
                     uint64_t state, uint64_t count)
{
    struct frame r;
    if (call(c, SUBMIT, limit, ms, &r) || await_job(c, r.value[ID], 3500, &r))
        return -1;
    print_job(&r);
    return r.value[STATE] == state && (state != DONE || r.value[COUNT] == count) ? 0 : -1;
}

static int demo(struct connection *c)
{
    struct frame r;
    if (kernel_timeouts() || check_job(c, 100, 3000, DONE, 25) ||
        check_job(c, PRIME_LIMIT, 1, EXPIRED, 0))
        return -1;
    if (call(c, SUBMIT, PRIME_LIMIT, 3000, &r))
        return -1;
    uint64_t id = r.value[ID];
    if (call(c, CANCEL, id, 0, &r) || await_job(c, id, 3500, &r) ||
        r.value[STATE] != CANCELLED)
        return -1;
    print_job(&r);
    if (check_job(c, 1000, 3000, DONE, 168) || sampling(c) ||
        call(c, INFO, 0, 0, &r) || r.value[BATCHES])
        return -1;
    puts("functional_checks=PASS retained_jobs=0");
    return 0;
}

static bool number(const char *token, uint64_t *value)
{
    if (!token || !isdigit((unsigned char)token[0]))
        return false;
    char *end;
    errno = 0;
    *value = strtoull(token, &end, 10);
    return !errno && !*end;
}

static int interactive(struct connection *c)
{
    char line[160];
    printf("Commands: submit LIMIT MS | status ID | collect ID | cancel ID | "
           "info | sample | timeouts | quit\n");
    while (fputs("demo> ", stdout), fgets(line, sizeof(line), stdin)) {
        if (!strchr(line, '\n') && !feof(stdin)) {
            int ch;
            while ((ch = getchar()) != '\n' && ch != EOF)
                continue;
            puts("invalid input");
            continue;
        }
        char *save;
        char *name = strtok_r(line, " \r\t\n", &save);
        if (!name)
            continue;
        char *first = strtok_r(NULL, " \r\t\n", &save);
        char *second = strtok_r(NULL, " \r\t\n", &save);
        char *extra = strtok_r(NULL, " \r\t\n", &save);
        struct frame r;
        uint64_t a = 0, b = 0, cmd = 0;
        if (!strcmp(name, "submit") && !extra && number(first, &a) && number(second, &b))
            cmd = SUBMIT;
        else if (!second && number(first, &a)) {
            if (!strcmp(name, "status") || !strcmp(name, "collect")) {
                cmd = STATUS;
                b = !strcmp(name, "collect");
            } else if (!strcmp(name, "cancel"))
                cmd = CANCEL;
        } else if (!first) {
            if (!strcmp(name, "quit"))
                return 0;
            if (!strcmp(name, "info"))
                cmd = INFO;
            else if (!strcmp(name, "sample")) {
                if (sampling(c))
                    puts("sample unsuccessful");
                continue;
            } else if (!strcmp(name, "timeouts")) {
                if (kernel_timeouts())
                    puts("timeout check failed");
                continue;
            }
        }
        if (!cmd) {
            puts("invalid input");
            continue;
        }
        int rc = call(c, cmd, a, b, &r);
        if (rc < 0)
            return -1;
        if (rc)
            printf("service rejected request code=%d\n", rc);
        else if (cmd == INFO)
            printf("service=%" PRIu64 " worker_tids=%" PRIu64 ",%" PRIu64 " retained_jobs=%" PRIu64 "\n",
                   r.value[ID], r.value[STATE], r.value[COUNT], r.value[BATCHES]);
        else if (cmd == SUBMIT)
            printf("accepted job=%" PRIu64 "\n", r.value[ID]);
        else
            print_job(&r);
    }
    return ferror(stdin) ? -1 : 0;
}

static int reap(pid_t child)
{
    uint64_t end = now_ns() + 2000000000;
    int status;
    do {
        pid_t rc = waitpid(child, &status, WNOHANG);
        if (rc == child)
            return WIFEXITED(status) && WEXITSTATUS(status) == 0 ? 0 : -1;
        if (rc < 0 && errno != EINTR)
            return -1;
        pause_ms(10);
    } while (now_ns() < end);
    fprintf(stderr, "service shutdown exceeded budget, terminating child\n");
    kill(child, SIGKILL);
    while (waitpid(child, &status, 0) < 0 && errno == EINTR)
        continue;
    return -1;
}

int main(int argc, char **argv)
{
    bool automated = argc == 2 && !strcmp(argv[1], "--demo");
    if (argc != 1 && !automated) {
        fprintf(stderr, "usage: %s [--demo]\n", argv[0]);
        return 2;
    }
    setvbuf(stdout, NULL, _IOLBF, 0);
    if (signal(SIGPIPE, SIG_IGN) == SIG_ERR)
        return 1;
    int req[2], res[2];
    if (pipe_pair(req) < 0)
        return 1;
    if (pipe_pair(res) < 0) {
        close(req[0]);
        close(req[1]);
        return 1;
    }
    pid_t child = fork();
    if (child < 0) {
        close(req[0]);
        close(req[1]);
        close(res[0]);
        close(res[1]);
        return 1;
    }
    if (!child) {
        close(req[1]);
        close(res[0]);
        int rc = run_service(req[0], res[1]);
        close(req[0]);
        close(res[1]);
        _exit(rc);
    }
    close(req[0]);
    close(res[1]);
    struct connection c = { req[1], res[0], child };
    struct frame info;
    int rc = call(&c, INFO, 0, 0, &info);
    if (!rc && info.value[ID] == (uint64_t)child && child != getpid() &&
        info.value[STATE] && info.value[COUNT] && info.value[STATE] != info.value[COUNT]) {
        printf("client_pid=%ld service_pid=%ld worker_tids=%" PRIu64 ",%" PRIu64
               " online_cpus=%ld policy=%d\n", (long)getpid(), (long)child,
               info.value[STATE], info.value[COUNT], sysconf(_SC_NPROCESSORS_ONLN),
               sched_getscheduler(0));
        rc = automated ? demo(&c) : interactive(&c);
    } else {
        rc = -1;
    }
    struct frame reply;
    int quit = call(&c, QUIT, 0, 0, &reply);
    close(c.requests);
    close(c.replies);
    int cleanup = reap(c.child);
    printf("service_reaped=%s\n", cleanup ? "FAIL" : "PASS");
    return rc || quit || cleanup ? 1 : 0;
}
