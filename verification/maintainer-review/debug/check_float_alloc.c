#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
void *fftw_malloc(size_t n) {
    void *(*real)(size_t) = dlsym(RTLD_NEXT, "fftw_malloc");
    Dl_info info = {0};
    dladdr(__builtin_return_address(0), &info);
    if (info.dli_fname && strstr(info.dli_fname, "MODULE_PW_op_pw_veff")) {
        fputs("FAIL: float operator requested double FFTW allocation\n", stderr);
        _Exit(87);
    }
    return real(n);
}
