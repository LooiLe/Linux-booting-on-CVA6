#define _GNU_SOURCE
#include "ipc.h"
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <stddef.h>
#include <time.h>
#include <unistd.h>

static uint64_t clock_ns(clockid_t clock)
{
    struct timespec ts;
    if (clock_gettime(clock, &ts) == -1)
        return 0;
    return (uint64_t)ts.tv_sec * 1000000000 + (uint64_t)ts.tv_nsec;
}

uint64_t now_ns(void) { return clock_ns(CLOCK_MONOTONIC); }
uint64_t thread_ns(void) { return clock_ns(CLOCK_THREAD_CPUTIME_ID); }
int pipe_pair(int fd[2]) { return pipe2(fd, O_NONBLOCK | O_CLOEXEC); }

/* Magic and big-endian fields give a stable, bounded wire format. A
 * truncated, corrupt or stalled partial frame ends the connection. */
static int transfer(int fd, unsigned char *bytes, int writing, int timeout_ms)
{
    const size_t size = 4 + FIELDS * 8;
    const uint64_t end = now_ns() + (uint64_t)timeout_ms * 1000000;
    size_t offset = 0;
    while (offset < size) {
        uint64_t now = now_ns();
        if (now >= end) {
            errno = ETIMEDOUT;
            return offset || writing ? -1 : 0;
        }
        struct pollfd watch = { .fd = fd, .events = writing ? POLLOUT : POLLIN };
        int left = (int)((end - now + 999999) / 1000000);
        int ready = poll(&watch, 1, left);
        if (ready < 0 && errno != EINTR)
            return -1;
        if (ready <= 0)
            continue;
        ssize_t count = writing ? write(fd, bytes + offset, size - offset)
                                : read(fd, bytes + offset, size - offset);
        if (count < 0) {
            if (errno == EINTR || errno == EAGAIN)
                continue;
            return -1;
        }
        if (!count) {
            errno = EPROTO;
            return offset ? -1 : -2;
        }
        offset += (size_t)count;
    }
    return 1;
}

int send_frame(int fd, const struct frame *frame, int timeout_ms)
{
    unsigned char bytes[4 + FIELDS * 8] = { 'D', 'M', '0', '1' };
    for (size_t i = 0; i < FIELDS; ++i)
        for (size_t b = 0; b < 8; ++b)
            bytes[4 + i * 8 + b] = (unsigned char)(frame->value[i] >> (56 - b * 8));
    return transfer(fd, bytes, 1, timeout_ms);
}

int receive_frame(int fd, struct frame *frame, int timeout_ms)
{
    unsigned char bytes[4 + FIELDS * 8];
    int rc = transfer(fd, bytes, 0, timeout_ms);
    if (rc != 1)
        return rc;
    if (bytes[0] != 'D' || bytes[1] != 'M' || bytes[2] != '0' || bytes[3] != '1') {
        errno = EPROTO;
        return -1;
    }
    for (size_t i = 0; i < FIELDS; ++i) {
        frame->value[i] = 0;
        for (size_t b = 0; b < 8; ++b)
            frame->value[i] = (frame->value[i] << 8) | bytes[4 + i * 8 + b];
    }
    return 1;
}
