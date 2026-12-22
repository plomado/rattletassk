// A small launcher avoids carrying Python's high-water RSS into wait4.
#include <stdio.h>
#include <sys/wait.h>
#include <unistd.h>
#include <time.h>
#include <sys/resource.h>

int main(int argc, char **argv) {
    struct timespec start, end;
    struct rusage usage;
    int status;
    if (argc < 2 || clock_gettime(CLOCK_MONOTONIC, &start)) return 1;
    pid_t pid = fork();
    if (pid < 0) return 1;
    if (!pid) {
        if (!freopen("/dev/null", "w", stdout)) _exit(126);
        execv(argv[1], argv + 1);
        _exit(127);
    }
    if (wait4(pid, &status, 0, &usage) < 0 || status != 0) return 1;
    if (clock_gettime(CLOCK_MONOTONIC, &end)) return 1;
    double ms = (end.tv_sec-start.tv_sec)*1000.0 + (end.tv_nsec-start.tv_nsec)/1e6;
    printf("%.3f %ld\n", ms, usage.ru_maxrss);
    return 0;
}
