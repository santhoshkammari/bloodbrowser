// Starting and taking back the loader of a page, which is a process of this same program.
// posix_spawn instead of fork: the browser has threads, and fork of a threaded process is no safe thing.
#define _GNU_SOURCE 1
#include <fcntl.h>
#include <signal.h>
#include <spawn.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

extern char **environ;

// A pipe whose ends close when anything else execs, so no other loader can keep a page's pipe alive.
int bb_pipe2(int *fds) { return pipe2(fds, O_CLOEXEC) == 0 ? 0 : -1; }

// Starts a copy of this program to load one page: it takes the address and the pipe to write to.
// The url comes as bytes with a length, so it may hold anything but a NUL.
int bb_spawn(const char *url, long long n, int fd) {
    if (n < 0 || n > 1000000) return -1;
    char self[4096];
    ssize_t got = readlink("/proc/self/exe", self, sizeof(self) - 1);
    if (got <= 0) return -1;
    self[got] = 0;
    char *zurl = (char *) malloc((size_t) n + 1);
    if (zurl == 0) return -1;
    memcpy(zurl, url, (size_t) n);
    zurl[n] = 0;
    // The spawn moves the loader's end of the pipe onto fd 3 of the loader; every other end closes at its exec.
    char *argv[] = { self, (char *) "--tab", zurl, (char *) "3", 0 };
    posix_spawn_file_actions_t acts;
    if (posix_spawn_file_actions_init(&acts) != 0) { free(zurl); return -1; }
    posix_spawn_file_actions_adddup2(&acts, fd, 3);
    pid_t pid = -1;
    int r = posix_spawn(&pid, self, &acts, 0, argv, environ);
    posix_spawn_file_actions_destroy(&acts);
    free(zurl);
    return r == 0 ? (int) pid : -1;
}

// Takes back a loader that has ended, so nothing is left behind.
int bb_wait(int pid) { int state = 0; return waitpid(pid, &state, 0) == pid; }

// Ends a loader that will not end.
int bb_kill(int pid) { return kill(pid, SIGKILL); }

// Lets a loader that will not end rest, so that it can be ended.
int bb_sleep(long long ms) {
    struct timespec ts = { ms / 1000, (ms % 1000) * 1000000 };
    return nanosleep(&ts, 0) == 0 ? 0 : -1;
}

// A loader has no console of its own: its own errors and any report of its crash go away, so a
// page that dies does not write into the browser's console.
int bb_quiet(void) {
    int fd = open("/dev/null", O_WRONLY);
    if (fd < 0) return -1;
    int one = dup2(fd, 1), two = dup2(fd, 2);
    close(fd);
    return one < 0 || two < 0 ? -1 : 0;
}
