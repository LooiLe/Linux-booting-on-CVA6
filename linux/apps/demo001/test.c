#define _DEFAULT_SOURCE
#include "ipc.h"
#include "prime.h"
#include "service.h"
#include <assert.h>
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>

static void interrupted(int sig) { (void)sig; }

static void wait_exit(pid_t pid, int expected)
{
    int status;
    assert(waitpid(pid, &status, 0) == pid);
    assert(WIFEXITED(status) && WEXITSTATUS(status) == expected);
}

static void framing(void)
{
    int fd[2];
    assert(pipe_pair(fd) == 0);
    assert(signal(SIGUSR1, interrupted) != SIG_ERR);
    pid_t writer = fork();
    assert(writer >= 0);
    if (!writer) {
        close(fd[0]);
        unsigned char frame[4 + FIELDS * 8] = { 'D', 'M', '0', '1' };
        frame[11] = 42;
        assert(write(fd[1], frame, 2) == 2);
        usleep(10000);
        assert(kill(getppid(), SIGUSR1) == 0);
        usleep(10000);
        assert(write(fd[1], frame + 2, sizeof(frame) - 2) == (ssize_t)sizeof(frame) - 2);
        close(fd[1]);
        _exit(0);
    }
    close(fd[1]);
    struct frame frame;
    assert(receive_frame(fd[0], &frame, 1000) == 1 && frame.value[0] == 42);
    assert(receive_frame(fd[0], &frame, 1000) == -2);
    close(fd[0]);
    wait_exit(writer, 0);

    assert(pipe_pair(fd) == 0);
    assert(write(fd[1], "D", 1) == 1);
    assert(receive_frame(fd[0], &frame, 10) == -1 && errno == ETIMEDOUT);
    assert(write(fd[1], "D", 1) == 1);
    close(fd[1]);
    assert(receive_frame(fd[0], &frame, 1000) == -1 && errno == EPROTO);
    close(fd[0]);

    assert(pipe_pair(fd) == 0);
    close(fd[0]);
    assert(send_frame(fd[1], &frame, 1000) == -1 && errno == EPIPE);
    close(fd[1]);
}

static struct frame exchange(int req, int res, uint64_t command, uint64_t a,
                             uint64_t b, uint64_t reserved)
{
    struct frame f = { .value = {command, a, b, reserved} };
    assert(send_frame(req, &f, 1000) == 1);
    assert(receive_frame(res, &f, 1000) == 1);
    return f;
}

enum finish { CLEAN, CORRUPT, DISCONNECTED };

static void integration(enum finish finish)
{
    int req[2], res[2];
    assert(pipe_pair(req) == 0 && pipe_pair(res) == 0);
    pid_t child = fork();
    assert(child >= 0);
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
    if (finish == CORRUPT) {
        unsigned char invalid[4 + FIELDS * 8] = {0};
        assert(write(req[1], invalid, sizeof(invalid)) == (ssize_t)sizeof(invalid));
        close(req[1]);
        close(res[0]);
        wait_exit(child, 1);
        return;
    }
    struct frame f = exchange(req[1], res[0], INFO, 0, 0, 0);
    assert(f.value[ID] == (uint64_t)child && f.value[STATE] && f.value[COUNT] &&
           f.value[STATE] != f.value[COUNT]);
    assert(exchange(req[1], res[0], SUBMIT, 1, 100, 0).value[RESULT] == INVALID);
    assert(exchange(req[1], res[0], SUBMIT, 100, 0, 0).value[RESULT] == INVALID);
    assert(exchange(req[1], res[0], 99, 0, 0, 0).value[RESULT] == INVALID);
    assert(exchange(req[1], res[0], INFO, 0, 0, 1).value[RESULT] == INVALID);
    uint64_t ids[JOB_CAPACITY];
    for (unsigned i = 0; i < JOB_CAPACITY; ++i) {
        f = exchange(req[1], res[0], SUBMIT, 100 + i, 5000, 0);
        assert(f.value[RESULT] == OK && f.value[ID] == i + 1);
        ids[i] = f.value[ID];
    }
    assert(exchange(req[1], res[0], INFO, 0, 0, 0).value[BATCHES] == JOB_CAPACITY);
    assert(exchange(req[1], res[0], SUBMIT, 100, 5000, 0).value[RESULT] == FULL);
    assert(exchange(req[1], res[0], SAMPLE, 0, 0, 0).value[RESULT] == BUSY);
    for (unsigned i = 0; i < JOB_CAPACITY; ++i) {
        uint64_t end = now_ns() + 2000000000;
        do {
            f = exchange(req[1], res[0], STATUS, ids[i], 1, 0);
            assert(f.value[RESULT] == OK && f.value[ID] == ids[i]);
        } while (f.value[STATE] < DONE && now_ns() < end);
        assert(f.value[STATE] == DONE && f.value[COUNT] == prime_batch(2, 100 + i));
        assert(exchange(req[1], res[0], STATUS, ids[i], 1, 0).value[RESULT] == MISSING);
    }
    assert(exchange(req[1], res[0], INFO, 0, 0, 0).value[BATCHES] == 0);
    if (finish == CLEAN) {
        uint64_t id = exchange(req[1], res[0], SUBMIT, PRIME_LIMIT, 5000, 0).value[ID];
        uint64_t end = now_ns() + 2000000000;
        assert(id);
        do {
            f = exchange(req[1], res[0], STATUS, id, 0, 0);
        } while (f.value[STATE] == QUEUED && now_ns() < end);
        assert(f.value[STATE] == RUNNING);
        assert(exchange(req[1], res[0], CANCEL, id, 0, 0).value[RESULT] == OK);
        do {
            f = exchange(req[1], res[0], STATUS, id, 1, 0);
        } while (f.value[STATE] < DONE && now_ns() < end);
        assert(f.value[STATE] == CANCELLED && f.value[TID]);
    }
    if (finish == CLEAN)
        assert(exchange(req[1], res[0], QUIT, 0, 0, 0).value[RESULT] == OK);
    else
        assert(exchange(req[1], res[0], SUBMIT, PRIME_LIMIT, 5000, 0).value[RESULT] == OK);
    close(req[1]);
    close(res[0]);
    wait_exit(child, 0);
}

int main(void)
{
    assert(signal(SIGPIPE, SIG_IGN) != SIG_ERR);
    assert(prime_batch(2, 2) == 1 && prime_batch(2, 100) == 25 &&
           prime_batch(2, 1000) == 168 && prime_batch(4, 4) == 0);
    framing();
    integration(CLEAN);
    integration(CORRUPT);
    integration(DISCONNECTED);
    puts("prime, framing, EOF, EPIPE, validation, queue accounting and shutdown PASS");
    return 0;
}
