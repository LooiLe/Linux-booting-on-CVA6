#ifndef DEMO_PRIME_H
#define DEMO_PRIME_H
#include <stdint.h>
#define PRIME_BATCH 256U
#define PRIME_LIMIT 10000000U
uint64_t prime_batch(unsigned first, unsigned last);
#endif
