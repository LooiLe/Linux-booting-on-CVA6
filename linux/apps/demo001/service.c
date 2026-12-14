#define _GNU_SOURCE
#include "ipc.h"
#include "prime.h"
#include "service.h"

#include <inttypes.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

struct job {
    struct frame report;
    unsigned limit;
    uint64_t deadline;
    atomic_bool cancelled;
    _Atomic uint64_t live_batches;
    _Atomic uint64_t live_cpu;
    bool sample;
    bool live;
};

struct service;
struct worker {
    struct service *service;
    pthread_t thread;
    uint64_t tid;
};

struct service {
    pthread_mutex_t mutex;
    pthread_cond_t changed;
    struct job jobs[JOB_CAPACITY];
    struct worker workers[2];
    uint64_t next_id;
    unsigned ready;
    unsigned sample_ready;
    uint64_t window_start;
    uint64_t window_end;
    uint64_t sample_ns;
    bool stopping;
};

static void counters(uint64_t tid, uint64_t *vol, uint64_t *inv)
{
    char path[96], line[256];
    *vol = *inv = NO_COUNTER;
    snprintf(path, sizeof(path), "/proc/%ld/task/%" PRIu64 "/status",
             (long)getpid(), tid);
    FILE *stream = fopen(path, "r");
    if (!stream)
        return;
    while (fgets(line, sizeof(line), stream)) {
        if (sscanf(line, "voluntary_ctxt_switches: %" SCNu64, vol) == 1)
            continue;
        if (sscanf(line, "nonvoluntary_ctxt_switches: %" SCNu64, inv) == 1)
            break;
    }
    fclose(stream);
}

/* Called under the lock. Sampling starts only from an empty service.
 * Each worker enters the barrier before either begins timed computation. */
static void sample_window(struct service *s, struct frame *report)
{
    if (++s->sample_ready == 2) {
        s->window_start = now_ns();
        s->window_end = s->window_start + s->sample_ns;
        pthread_cond_broadcast(&s->changed);
    }
    while (s->sample_ready < 2 && !s->stopping)
        pthread_cond_wait(&s->changed, &s->mutex);
    report->value[WINDOW_START] = s->window_start;
    report->value[WINDOW_END] = s->window_end;
}

static void compute(struct worker *worker, struct job *job, struct frame *report)
{
    uint64_t *v = report->value;
    uint64_t deadline = job->sample ? v[WINDOW_END] : job->deadline;
    unsigned first = job->sample ? 5000000U : 2U;
    counters(worker->tid, &v[VOL_BEFORE], &v[INV_BEFORE]);
    v[START_NS] = now_ns();
    uint64_t cpu = thread_ns();
    v[STATE] = DONE;
    for (;;) {
        if (atomic_load_explicit(&job->cancelled, memory_order_relaxed)) {
            v[STATE] = CANCELLED;
            break;
        }
        if (now_ns() >= deadline) {
            v[STATE] = job->sample ? DONE : EXPIRED;
            break;
        }
        unsigned last = first + PRIME_BATCH - 1;
        if (last > job->limit)
            last = job->limit;
        uint64_t count = prime_batch(first, last);
        if (!job->sample || now_ns() <= deadline) {
            v[COUNT] += count;
            ++v[BATCHES];
            if (job->live) {
                if (v[BATCHES] % 8 == 1) {
                    uint64_t current_cpu = thread_ns();
                    atomic_store_explicit(&job->live_cpu,
                                          cpu && current_cpu >= cpu ? current_cpu - cpu : NO_COUNTER,
                                          memory_order_relaxed);
                }
                atomic_store_explicit(&job->live_batches, v[BATCHES], memory_order_release);
            }
        }
        if (last == job->limit) {
            if (!job->sample) {
                if (now_ns() >= deadline)
                    v[STATE] = EXPIRED;
                break;
            }
            first = 5000000U;
        } else {
            first = last + 1;
        }
    }
    v[END_NS] = now_ns();
    v[WALL_NS] = v[END_NS] - v[START_NS];
    uint64_t final_cpu = thread_ns();
    v[CPU_NS] = job->live && (!cpu || final_cpu < cpu) ? NO_COUNTER : final_cpu - cpu;
    counters(worker->tid, &v[VOL_AFTER], &v[INV_AFTER]);
}

static struct job *oldest_job(struct service *s)
{
    struct job *oldest = NULL;
    for (unsigned i = 0; i < JOB_CAPACITY; ++i) {
        struct job *job = &s->jobs[i];
        if (job->report.value[STATE] == QUEUED &&
            (!oldest || job->report.value[ID] < oldest->report.value[ID]))
            oldest = job;
    }
    return oldest;
}

static void *worker_main(void *arg)
{
    struct worker *worker = arg;
    struct service *s = worker->service;
    pthread_mutex_lock(&s->mutex);
    worker->tid = (uint64_t)gettid();
    ++s->ready;
    pthread_cond_broadcast(&s->changed);
    while (!s->stopping) {
        struct job *job = oldest_job(s);
        if (!job) {
            pthread_cond_wait(&s->changed, &s->mutex);
            continue;
        }
        job->report.value[STATE] = RUNNING;
        job->report.value[TID] = worker->tid;
        struct frame report = job->report;
        if (job->sample)
            sample_window(s, &report);
        pthread_mutex_unlock(&s->mutex);
        compute(worker, job, &report);
        pthread_mutex_lock(&s->mutex);
        if (atomic_load_explicit(&job->cancelled, memory_order_relaxed))
            report.value[STATE] = CANCELLED;
        job->report = report;
    }
    pthread_mutex_unlock(&s->mutex);
    return NULL;
}

static uint64_t queue_job(struct service *s, unsigned limit, unsigned ms, bool sample, bool live)
{
    for (unsigned i = 0; i < JOB_CAPACITY; ++i) {
        struct job *job = &s->jobs[i];
        if (job->report.value[ID])
            continue;
        memset(&job->report, 0, sizeof(job->report));
        job->report.value[VOL_BEFORE] = job->report.value[VOL_AFTER] = NO_COUNTER;
        job->report.value[INV_BEFORE] = job->report.value[INV_AFTER] = NO_COUNTER;
        job->report.value[ID] = ++s->next_id;
        job->report.value[STATE] = QUEUED;
        job->limit = limit;
        job->deadline = now_ns() + (uint64_t)ms * 1000000;
        job->sample = sample;
        job->live = live;
        atomic_store_explicit(&job->cancelled, false, memory_order_relaxed);
        atomic_store_explicit(&job->live_batches, 0, memory_order_relaxed);
        atomic_store_explicit(&job->live_cpu, NO_COUNTER, memory_order_relaxed);
        pthread_cond_broadcast(&s->changed);
        return s->next_id;
    }
    return 0;
}

static struct job *find_job(struct service *s, uint64_t id)
{
    if (id)
        for (unsigned i = 0; i < JOB_CAPACITY; ++i)
            if (s->jobs[i].report.value[ID] == id)
                return &s->jobs[i];
    return NULL;
}

static void expire_queued_jobs(struct service *s)
{
    uint64_t now = now_ns();
    for (unsigned i = 0; i < JOB_CAPACITY; ++i) {
        struct job *job = &s->jobs[i];
        if (!job->sample && job->report.value[STATE] == QUEUED && now >= job->deadline)
            job->report.value[STATE] = EXPIRED;
    }
}

static struct frame dispatch(struct service *s, const struct frame *req)
{
    const uint64_t *v = req->value;
    struct frame reply = {0};
    uint64_t *r = reply.value;
    /* Wire fields 0–2 are command and operands. Reserved fields must be zero. */
    for (unsigned i = 3; i < FIELDS; ++i) {
        if (v[i]) {
            r[RESULT] = INVALID;
            return reply;
        }
    }
    if (((v[0] == INFO || v[0] == SAMPLE || v[0] == QUIT) && (v[1] || v[2])) ||
        (v[0] == STATUS && v[2] > 1) || (v[0] == CANCEL && v[2])) {
        r[RESULT] = INVALID;
        return reply;
    }
    expire_queued_jobs(s);
    switch (v[0]) {
    case INFO:
        r[ID] = (uint64_t)getpid();
        r[STATE] = s->workers[0].tid;
        r[COUNT] = s->workers[1].tid;
        for (unsigned i = 0; i < JOB_CAPACITY; ++i)
            if (s->jobs[i].report.value[ID])
                ++r[BATCHES];
        break;
    case SUBMIT:
        if (v[1] < 2 || v[1] > PRIME_LIMIT || !v[2] || v[2] > MAX_DEADLINE_MS)
            r[RESULT] = INVALID;
        else if (!(r[ID] = queue_job(s, (unsigned)v[1], (unsigned)v[2], false, false)))
            r[RESULT] = FULL;
        break;
    case STATUS:
    case CANCEL: {
        struct job *job = find_job(s, v[1]);
        if (!job) {
            r[RESULT] = MISSING;
            break;
        }
        if (v[0] == CANCEL && job->report.value[STATE] <= RUNNING) {
            if (job->report.value[STATE] == QUEUED && !job->sample)
                job->report.value[STATE] = CANCELLED;
            else
                atomic_store_explicit(&job->cancelled, true, memory_order_relaxed);
        }
        reply = job->report;
        if (job->live && r[STATE] <= RUNNING) {
            r[BATCHES] = atomic_load_explicit(&job->live_batches, memory_order_acquire);
            r[CPU_NS] = atomic_load_explicit(&job->live_cpu, memory_order_relaxed);
            r[WINDOW_START] = s->window_start;
            r[WINDOW_END] = s->window_end;
        }
        if (v[0] == STATUS && v[2] && r[STATE] >= DONE)
            job->report.value[ID] = 0;
        break;
    }
    case SAMPLE:
    case LIVE_SAMPLE: {
        bool live = v[0] == LIVE_SAMPLE;
        if (live && (v[1] < MIN_LIVE_SECONDS || v[1] > MAX_LIVE_SECONDS || v[2])) {
            r[RESULT] = INVALID;
            break;
        }
        for (unsigned i = 0; i < JOB_CAPACITY; ++i)
            if (s->jobs[i].report.value[ID]) {
                r[RESULT] = BUSY;
                return reply;
            }
        s->sample_ready = 0;
        s->window_start = s->window_end = 0;
        s->sample_ns = live ? v[1] * 1000000000 : 400000000;
        r[ID] = queue_job(s, PRIME_LIMIT, 0, true, live);
        r[STATE] = queue_job(s, PRIME_LIMIT, 0, true, live);
        break;
    }
    case QUIT:
        break;
    default:
        r[RESULT] = INVALID;
        break;
    }
    return reply;
}

int run_service(int requests, int replies)
{
    struct service s = {
        .mutex = PTHREAD_MUTEX_INITIALIZER, .changed = PTHREAD_COND_INITIALIZER
    };
    for (unsigned i = 0; i < JOB_CAPACITY; ++i) {
        atomic_init(&s.jobs[i].cancelled, false);
        atomic_init(&s.jobs[i].live_batches, 0);
        atomic_init(&s.jobs[i].live_cpu, NO_COUNTER);
    }
    unsigned started = 0;
    for (; started < 2; ++started) {
        s.workers[started].service = &s;
        if (pthread_create(&s.workers[started].thread, NULL, worker_main,
                           &s.workers[started]) != 0)
            break;
    }

    int status = started == 2 ? 0 : 1;
    if (!status) {
        pthread_mutex_lock(&s.mutex);
        while (s.ready < 2)
            pthread_cond_wait(&s.changed, &s.mutex);
        pthread_mutex_unlock(&s.mutex);
        for (;;) {
            struct frame request;
            int rc = receive_frame(requests, &request, 1000);
            if (rc == 0)
                continue;
            if (rc < 0) {
                status = rc != -2;
                break;
            }
            pthread_mutex_lock(&s.mutex);
            struct frame response = dispatch(&s, &request);
            pthread_mutex_unlock(&s.mutex);
            if (send_frame(replies, &response, 2000) != 1) {
                status = 1;
                break;
            }
            if (request.value[0] == QUIT && response.value[RESULT] == OK)
                break;
        }
    }

    pthread_mutex_lock(&s.mutex);
    s.stopping = true;
    for (unsigned i = 0; i < JOB_CAPACITY; ++i)
        atomic_store_explicit(&s.jobs[i].cancelled, true, memory_order_relaxed);
    pthread_cond_broadcast(&s.changed);
    pthread_mutex_unlock(&s.mutex);
    for (unsigned i = 0; i < started; ++i)
        pthread_join(s.workers[i].thread, NULL);
    pthread_cond_destroy(&s.changed);
    pthread_mutex_destroy(&s.mutex);
    return status;
}
