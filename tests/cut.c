// Linux x86-64 test helper. Trace our own disposable CLI child only.
// The kernel supplies the actual short write under RLIMIT_FSIZE. Kill at
// syscall exit before user code can retry, report an error or print a receipt.
#define _GNU_SOURCE
#include <sys/ptrace.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <unistd.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void require(int ok, const char *what) {
    if (!ok) { perror(what); exit(1); }
}

int main(int argc, char **argv) {
    if (argc < 5) return 2;
    const char *point=argv[1];
    int part=atoi(argv[2]);
    pid_t child=fork();
    require(child>=0,"fork");
    if (!child) {
        if (part>0) {
            struct stat st;
            require(stat("project.jsonl",&st)==0,"stat");
            rlim_t end=st.st_size+part;
            struct rlimit limit={end,end};
            require(setrlimit(RLIMIT_FSIZE,&limit)==0,"limit");
        }
        require(ptrace(PTRACE_TRACEME,0,0,0)==0,"trace child");
        execv(argv[3],argv+3);
        _exit(127);
    }
    int status;
    require(waitpid(child,&status,0)==child && WIFSTOPPED(status),"exec stop");
    require(ptrace(PTRACE_SETOPTIONS,child,0,PTRACE_O_TRACESYSGOOD|PTRACE_O_EXITKILL)==0,"options");
    unsigned long nr=0,fd=0;
    int syncs=0;
    for (;;) {
        require(ptrace(PTRACE_SYSCALL,child,0,0)==0,"resume");
        require(waitpid(child,&status,0)==child && WIFSTOPPED(status)
                && WSTOPSIG(status)==(SIGTRAP|0x80),"expected syscall");
        struct __ptrace_syscall_info info;
        require(ptrace(PTRACE_GET_SYSCALL_INFO,child,sizeof info,&info)>0,"syscall info");
        if (info.op==PTRACE_SYSCALL_INFO_ENTRY) {
            nr=info.entry.nr;
            fd=info.entry.args[0];
        } else if (info.op==PTRACE_SYSCALL_INFO_EXIT && !info.exit.is_error) {
            if ((nr==SYS_write || nr==SYS_writev) && fd>2 && (strcmp(point,"write")==0 || strcmp(point,"hold-write")==0)) {
                require(part ? info.exit.rval==part : info.exit.rval>0,"write length");
                break;
            }
            if (nr==SYS_fsync && ++syncs==atoi(point)) break;
            if (nr==SYS_ftruncate && strcmp(point,"truncate")==0) break;
        }
    }
    if (strcmp(point,"hold-write")==0) {
        // The parent launches competing CLIs while this child still owns flock.
        fprintf(stderr, "locked %d\n", (int)child);
        require(getchar()=='K',"release test barrier");
    }
    require(kill(child,SIGKILL)==0,"SIGKILL");
    require(waitpid(child,&status,0)==child && WIFSIGNALED(status) && WTERMSIG(status)==SIGKILL,"kill outcome");
}
