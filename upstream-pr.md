### Reminder
- [x] I have read `AGENTS.md` and `docs/developers_guide/agent_governance.md`.
- [x] I have explained why this PR does not need a linked issue.
- [x] I have added focused operator tests and case verification.
- [x] I have listed exact verification commands and observed results.
- [x] I have described user-visible behavior and core-module impact.
- [x] No governance exception is requested.

### Linked Issue
No existing issue: this is a scoped CPU PW performance improvement with no physical model, INPUT or public API change.

### What's changed?
## Summary

CPU PW SCF repeats local-potential FFTs and nonlocal projector contractions. This change reduces per-band barriers and grid copies, improves projector locality, and prevents nested FFTW teams when distributing bands over OpenMP workers.

```text
native FFTW + CPU + one rank/pool + non-gamma scalar + >=4 bands/thread
  -> distribute bands to workers with private aligned scratch
  -> limit each worker to one active OpenMP level
  -> inverse FFT -> Veff -> forward FFT -> accumulate
other configurations
  -> existing per-band execution with CPU grid-copy reduction
```

- FFT setup initializes threads before creating any plans. It explicitly selects the OMP thread count for X/Z plans and temporarily selects one thread for Y plans, avoiding the FFTW >=3.3.9 getter dependency.
- Band workers restore their OpenMP active-level settings after execution. Float buffers use `fftwf_malloc`/`fftwf_free`; double buffers use `fftw_malloc`/`fftw_free`.
- Both Intel Makefiles retain `__MKL`; the PW API GNU Makefile now links `-lfftw3_omp` before `-lfftw3`. KML/MKL/Sunway retain their previous band execution path.
- Nonlocal contractions use contiguous output and cached coefficients; beta mappings and `|G+k|` are precomputed and FFT normalization is hoisted.
- Operator tests cover 4/16/17 bands, both FFT orders, two k-points, distinct spin potentials and reuse of one operator. They create four-thread FFTW plans and enable two active OpenMP levels. Float-enabled builds include six additional cases.
- The PR-specific benchmark was removed from `examples/` and moved to https://github.com/kris0717/abacus-cpu-project . New inputs call the single Gamma k-point case `Si8_single_kpt`, omit the ignored PW `gamma_only` option, and preserve taskset's mask with OpenMPI `--bind-to none`.
- The branch also carries the repository-wide Intel CI hotfix from #8708: Intel APT sources and cached package lists are removed before `apt-get update`, since oneAPI is preinstalled in the CI image. This only unblocks the Intel CI jobs and can be dropped once #8708 merges upstream.

### Unit Tests and/or Case Tests for my changes
## Evidence

**Before:** compilation with an FFTW header lacking the new getter fails. A GOMP probe with production-style four-thread plans and nested OpenMP enabled detects an active nested FFTW team (exit 86). A mutation using double allocation for float scratch is detected by the allocation probe (exit 87).

**After:** official FFTW 3.3.8 header compilation passes; double Veff tests pass 6/6, float-enabled tests pass 12/12, and both probes pass. Related CTest targets pass 3/3; MPI=2/OMP=1 PW tests pass 53/53 on each rank. The single-k-point smoke converges within 1e-8 eV; the forced-unconverged run correctly exits 1 without a speedup.

The prior Intel CI failure came from `apt.repos.intel.com` metadata, before compilation. The #8708 hotfix was pushed so the Intel build jobs can run again.

Exact commands from the ABACUS checkout:

```bash
cmake -S . -B build -DFETCHCONTENT_UPDATES_DISCONNECTED=ON
cmake --build build -j4 --target abacus_pw_para MODULE_PW_op_pw_veff MODULE_PW_op_pw_meta MODULE_PW_pw_test MODULE_PW_basis_pw_k_serial
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 ctest --test-dir build --output-on-failure -R '^(MODULE_PW_op_pw_veff|MODULE_PW_op_pw_meta|MODULE_PW_basis_pw_k_serial)$'
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 mpirun -np 2 build/source/source_basis/module_pw/test/MODULE_PW_pw_test --gtest_brief=1
cmake -S . -B build-review-float -G Ninja -DCMAKE_BUILD_TYPE=Release -DENABLE_LCAO=OFF -DENABLE_ELPA=OFF -DENABLE_FLOAT_FFTW=ON -DBUILD_TESTING=ON -DCMAKE_PREFIX_PATH=/home/cuikaiqi/abacus-env -DCMAKE_EXE_LINKER_FLAGS=-L/home/cuikaiqi/abacus-env/lib -DFETCHCONTENT_UPDATES_DISCONNECTED=ON
cmake --build build-review-float -j4 --target MODULE_PW_op_pw_veff
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 build-review-float/source/source_pw/module_pwdft/unittests/MODULE_PW_op_pw_veff --gtest_brief=1
g++ -std=c++11 -fopenmp -D__FFTW3 -Isource -I/tmp/abacus-review-8697/fftw-3.3.8/api -fsyntax-only source/source_base/module_fft/fft_cpu.cpp
cmake-format --check source/source_pw/module_pwdft/unittests/CMakeLists.txt
python3 tools/03_code_analysis/agent_governance_check.py --base origin/develop --head HEAD
build/abacus_pw_para --version
```

Both Makefiles were dry-run checked with `make -n -B INTEL=OFF CXX=g++ GPU=OFF OPENMP=ON` and `INTEL=ON CXX=mpiicpc`. FFT/Veff syntax compilation passed with `__MKL`, `__KML` and `__SW` separately. The local executable reports `v3.11.0-beta16`.

Raw results, probe sources, exact benchmark commands and replies for all six review threads are recorded in https://github.com/kris0717/abacus-cpu-project/blob/main/MAINTAINER_REVIEW.md . The original nine-configuration measurements remain associated with their recorded commits in `data/final/`; they are not presented as a rerun of this revision. The new smoke checks validate execution and convergence.

Checks not run: full MKL/KML/Sunway, GPU and LCAO builds, hardware counters and a complete performance matrix for this revision. Syntax checks do not replace backend builds. The OpenMPI command composition was checked; actual local MPI runtime verification used MPICH.

### Governance Notes
- INPUT/docs: no INPUT, physical model or public API change requiring an INPUT reference update. Benchmark documentation and reproduction steps are in the external repository, following the maintainer's requested scope.
- Core impact: CPU local/nonlocal PW operators and shared CPU FFT setup. MPI operator execution retains its existing per-band path; GPU band execution is excluded by the CPU guard.
- Headers: `<memory>`, `<vector>` and `<cstddef>` directly support scratch ownership and `std::size_t` without a new project-layer dependency.
- Exceptions: none. No new global dependency or access-control test hack. Modified `fft_cpu.cpp` is now 500 lines.

## Merge Danger

**Door:** two-way; revert the commits to restore the prior implementation.

**Blast Radius:** CPU.
Shared CPU FFT setup also reaches other CPU FFT users; normal upstream numerical and backend CI remains necessary.
