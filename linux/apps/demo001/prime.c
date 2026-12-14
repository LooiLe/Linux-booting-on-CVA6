#include "prime.h"

uint64_t prime_batch(unsigned first, unsigned last)
{
    uint64_t count = 0;
    for (unsigned n = first; n <= last; ++n) {
        if (n < 2 || (n != 2 && n % 2 == 0))
            continue;
        unsigned d = 3;
        while (d <= n / d && n % d != 0)
            d += 2;
        count += d > n / d;
    }
    return count;
}
