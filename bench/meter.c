// Linux only. Keep the parent tiny so the Python driver's RSS is not counted.
#define _GNU_SOURCE
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
#include <stdio.h>
#include <errno.h>
static double seconds(struct timeval t) { return t.tv_sec + t.tv_usec/1e6; }
static double now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return t.tv_sec + t.tv_nsec/1e9;
}
int main(int argc,char **argv) {
    if(argc<2) return 2;
    struct rusage u;
    int status;
    double start=now();
    pid_t pid=fork();
    if(pid<0) return 2;
    if(!pid) {
        execv(argv[1],argv+1);
        perror("execv");
        _exit(127);
    }
    while(wait4(pid,&status,0,&u)<0) if(errno!=EINTR) return 2;
    fprintf(stderr,"\nMETER %.9f %.6f %.6f %ld\n",now()-start,seconds(u.ru_utime),seconds(u.ru_stime),u.ru_maxrss);
    return WIFEXITED(status)?WEXITSTATUS(status):1;
}
