#define _GNU_SOURCE
#include <dlfcn.h>
#include <omp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
struct Work { void (*fn)(void *); void *data; int fftw; };
static void invoke(void *p) {
    struct Work *w = p;
    if (w->fftw && omp_get_active_level() > 1 && omp_get_num_threads() > 1) {
        fputs("FAIL: FFTW created an active nested team inside a band thread\n", stderr);
        _Exit(86);
    }
    w->fn(w->data);
}
void GOMP_parallel(void (*fn)(void *), void *data, unsigned threads, unsigned flags) {
    void (*real)(void (*)(void *), void *, unsigned, unsigned) = dlsym(RTLD_NEXT, "GOMP_parallel");
    Dl_info info = {0};
    dladdr(__builtin_return_address(0), &info);
    struct Work work = {fn, data, info.dli_fname && strstr(info.dli_fname, "libfftw") != NULL};
    real(invoke, &work, threads, flags);
}
