#ifndef DEMO_SERVICE_H
#define DEMO_SERVICE_H
#define JOB_CAPACITY 8
#define MAX_DEADLINE_MS 60000
#define MIN_LIVE_SECONDS 2
#define MAX_LIVE_SECONDS 30
int run_service(int requests, int replies);
#endif
