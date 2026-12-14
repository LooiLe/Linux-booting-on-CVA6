#ifndef DEMO_IPC_H
#define DEMO_IPC_H
#include <stdint.h>

enum command { INFO = 1, SUBMIT, STATUS, CANCEL, SAMPLE, QUIT, LIVE_SAMPLE };
enum state { QUEUED = 1, RUNNING, DONE, EXPIRED, CANCELLED };
enum result { OK, INVALID, FULL, MISSING, BUSY };
enum field { RESULT, ID, STATE, COUNT, BATCHES, TID, CPU_NS, WALL_NS,
             VOL_BEFORE, VOL_AFTER, INV_BEFORE, INV_AFTER, START_NS,
             END_NS, WINDOW_START, WINDOW_END, FIELDS };
struct frame { uint64_t value[FIELDS]; };
#define NO_COUNTER UINT64_MAX

uint64_t now_ns(void);
uint64_t thread_ns(void);
int pipe_pair(int fd[2]);
/* 1 frame, 0 idle timeout, -1 I/O or protocol error, -2 clean EOF. */
int receive_frame(int fd, struct frame *frame, int timeout_ms);
int send_frame(int fd, const struct frame *frame, int timeout_ms);
#endif
