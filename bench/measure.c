// Fork from a small parent so maxrss excludes the Python fixture generator.
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <time.h>
#include <sys/wait.h>
#include <sys/resource.h>
int main(int argc, char **argv) {
    if(argc<2)return 1;
    struct timespec start,stop;
    struct rusage usage;
    int status;
    clock_gettime(CLOCK_MONOTONIC,&start);
    pid_t pid=fork();
    if(pid<0)return 2;
    if(!pid){execvp(argv[1],argv+1);_exit(127);}
    if(wait4(pid,&status,0,&usage)!=pid||!WIFEXITED(status)||WEXITSTATUS(status))return 3;
    clock_gettime(CLOCK_MONOTONIC,&stop);
    printf("%.3f %ld\n",1000.*(stop.tv_sec-start.tv_sec)+(stop.tv_nsec-start.tv_nsec)/1e6,usage.ru_maxrss);
}
