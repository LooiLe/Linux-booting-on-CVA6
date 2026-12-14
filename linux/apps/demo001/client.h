#ifndef DEMO_CLIENT_H
#define DEMO_CLIENT_H
#include "ipc.h"
#include <stdbool.h>
#include <sys/types.h>

struct connection { int requests; int replies; pid_t child; };
struct presentation { unsigned duration; unsigned sample; bool step; };

const char *state_name(uint64_t state);
int call(struct connection *c, uint64_t command, uint64_t a, uint64_t b,
         struct frame *reply);
void pause_ms(long ms);
int await_job(struct connection *c, uint64_t id, unsigned ms, struct frame *r);
void print_job(const struct frame *r);
int kernel_timeouts(bool table);
int run_presentation(struct connection *c, const struct frame *info,
                     const struct presentation *options);
#endif
