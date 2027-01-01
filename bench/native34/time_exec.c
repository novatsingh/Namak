// Small fork parent keeps the Python driver's own high water mark out of wait4().
#define _GNU_SOURCE
#include <stdio.h>
#include <sys/wait.h>
#include <sys/resource.h>
#include <time.h>
#include <stdlib.h>
#include <unistd.h>
#include <fcntl.h>
#include <errno.h>
static double clocksec(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}
int main(int ac,char **av){
    if(ac<3)return 2;
    int fd=av[1][0]==45?open("/dev/null",O_WRONLY):open(av[1],O_CREAT|O_EXCL|O_WRONLY,0600);if(fd<0)return 3;
    double t=clocksec();pid_t pid=fork();
    if(pid<0)return 4;
    if(pid==0){dup2(fd,1);close(fd);execvp(av[2],av+2);_exit(127);}
    int status;struct rusage r;
    while(wait4(pid,&status,0,&r)<0){if(errno!=EINTR)return 5;}
    double elapsed=clocksec()-t;
    if(!WIFEXITED(status)||WEXITSTATUS(status))return 6;
    printf("%.9f %.6f %ld\n",elapsed,r.ru_utime.tv_sec+r.ru_stime.tv_sec+(r.ru_utime.tv_usec+r.ru_stime.tv_usec)*1e-6,r.ru_maxrss);
}
