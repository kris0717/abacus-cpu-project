### Reminder
- [x] I have read `AGENTS.md` and `docs/developers_guide/agent_governance.md`.
- [x] I have linked an issue or explained why this PR does not need one.
- [x] I have added adequate unit tests and/or case tests.
- [x] I have listed the exact verification commands and results.
- [x] I have described user-visible behavior, including INPUT changes.
- [x] I have explained the core-module impact.
- [x] I have listed governance exception requirements (none).

### Linked Issue
No existing issue: this is a scoped CPU PW performance improvement. No physical model or INPUT parameter changes.

### What's changed?
## Summary
CPU PW SCF spends repeated time in local-potential FFTs and nonlocal projector loops. This change reduces per-band barriers and grid copies, improves projector locality, and avoids nested FFTW y-plan execution.

```text
CPU + one rank/pool + non-gamma + scalar + >=4 bands/thread
  -> distribute bands over OpenMP threads
     -> private FFTW-allocated scratch arrays
     -> inverse FFT -> multiply Veff -> forward FFT -> accumulate
other configurations
  -> retain per-band/grid execution
```

- `Veff` uses band parallelism only for native FFTW OpenMP CPU workloads with sufficient bands. Each thread owns separately FFTW-allocated buffers; small band groups fall back to grid parallelism. KML/MKL/Sunway retain their previous execution path.
- Create y-direction FFTW plans with one planner thread because callers already parallelize over x planes; restore the previous planner setting and retain x/z settings. Avoid nested grid OpenMP regions when called from the band region.
- Apply the scalar CPU potential directly to the FFT bundle buffer to remove two full-grid copies per band.
- Reorder nonlocal contractions for contiguous output and cached coefficients; precompute `|G+k|` and beta mappings; simplify exact phase multiplication; hoist FFT normalization.
- Add six operator comparisons covering 4/16/17 bands, both FFT orders and two k-points, and a reproducible example at `examples/cpu_pw_bench/`.

### Unit Tests and/or Case Tests for my changes
## Evidence
**Before:** the initial candidate regressed on a small-band OMP=4 case. The new regression test originally missed the optimized branch after a band-count guard was added.
**After:** all nine predefined local configurations improve versus the clean pinned baseline. A mutation halving the potential only in the parallel branch fails the four parallel test cases; the two fallback cases pass. Restoring production code passes all six cases.

Exact commands run (from the repository root):
```bash
# These five executables were each run with OMP_NUM_THREADS=1, 2 and 4,
# always with OPENBLAS_NUM_THREADS=1:
build/source/source_pw/module_pwdft/kernels/test/MODULE_PW_Hamilt_Kernels_UTs --gtest_brief=1
build/source/source_basis/module_pw/kernels/test/MODULE_PW_PW_Kernels_UTs --gtest_brief=1
build/source/source_basis/module_pw/test_serial/MODULE_PW_basis_pw_k_serial --gtest_brief=1
build/source/source_pw/module_pwdft/unittests/MODULE_PW_op_pw_veff --gtest_brief=1
build/source/source_pw/module_pwdft/unittests/MODULE_PW_op_pw_meta --gtest_brief=1
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 mpirun -np 1 build/source/source_basis/module_pw/test/MODULE_PW_pw_test --gtest_brief=1
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 mpirun -np 2 build/source/source_basis/module_pw/test/MODULE_PW_pw_test --gtest_brief=1
python3 examples/cpu_pw_bench/reproduce_abacus_bench.py --baseline ../abacus-baseline/build/abacus_pw_para --candidate build/abacus_pw_para --out ../abacus-cpu-project/data/final --omp 1 2 4 --reps 3
python3 examples/cpu_pw_bench/reproduce_abacus_bench.py --baseline ../abacus-baseline/build/abacus_pw_para --candidate build/abacus_pw_para --out ../abacus-cpu-project/verification/unconverged --cases Si8_gamma --omp 1 --reps 1 --scf-nmax 1
python3 tools/03_code_analysis/agent_governance_check.py --base 0d35f6f --head HEAD
```

Results: Hamilt kernels 17/17, PW kernels 3/3, serial basis 7/7 (one manual timer benchmark skipped), Veff 6/6, meta 1/1. MPI=1/OMP=2 PW tests 52/52 (one skipped); MPI=2/OMP=1 53/53. The forced-unconverged check correctly returns exit 1 and emits no speedup.

Environment: Intel i5-10200H, four physical cores/eight logical CPUs; Ubuntu 26.04.1; GCC 15.2.0; Release `-O3 -DNDEBUG`; FFTW 3.3.10, OpenBLAS 0.3.34, LibXC 7.2.2 and MPICH 4.3.2. Both executables use the same compiler/library configuration with LCAO/ELPA disabled. Baseline commit: `0d35f6fff61d5c13b21d23eba6e627c5cfffbc7a`.

One warm-up per executable/configuration, three alternating paired repetitions, one MPI rank, physical-core pinning, `OPENBLAS_NUM_THREADS=1`. Times below are separate medians; speedups are medians of paired ratios and can differ from the ratio of medians.

| Local case | OMP | Base wall(s) | Candidate wall(s) | Wall speedup | Veff speedup | Energy spread(eV) |
|---|---:|---:|---:|---:|---:|---:|
| Si2_80Ry_6k | 1 | 8.035 | 7.566 | 1.0673x | 1.0827x | 0.00e+00 |
| Si2_80Ry_6k | 2 | 5.511 | 5.176 | 1.0648x | 1.0907x | 0.00e+00 |
| Si2_80Ry_6k | 4 | 4.618 | 4.229 | 1.0958x | 1.1220x | 1.99e-13 |
| Si8_60Ry_4k | 1 | 24.539 | 23.018 | 1.0748x | 1.1060x | 0.00e+00 |
| Si8_60Ry_4k | 2 | 17.087 | 15.613 | 1.0944x | 1.1276x | 0.00e+00 |
| Si8_60Ry_4k | 4 | 17.783 | 14.210 | 1.2514x | 1.3567x | 3.41e-13 |
| Si8_gamma | 1 | 3.383 | 3.203 | 1.0586x | 1.1111x | 0.00e+00 |
| Si8_gamma | 2 | 2.510 | 2.344 | 1.0722x | 1.1020x | 0.00e+00 |
| Si8_gamma | 4 | 2.695 | 2.281 | 1.1606x | 1.3261x | 1.59e-12 |

Raw inputs, logs, environment hashes, test output, mutation check and report: https://github.com/kris0717/abacus-cpu-project . These are fixed local example measurements, not a claim about external grading workloads or cross-device performance.

Checks not run: CUDA/ROCm, LCAO, KML/MKL/Sunway builds and hardware-counter profiling. The band-parallel optimization is excluded on unverified FFT providers; GPU execution is excluded by the CPU type guard. Existing shared CPU FFT changes still need the usual upstream CI/backend review.

### Governance Notes
- INPUT/docs changes: no INPUT or public API change. The new example README documents scope, measurements, sources and exact reproduction steps; no user INPUT reference update is needed.
- Core-module impact: CPU local/nonlocal PW operators and the shared CPU FFT implementation; MPI operator execution retains its existing per-band path. Scalar CPU fallback avoids copies; noncollinear operator flow is preserved while its CPU contraction is reordered.
- Header dependencies: `<memory>` and `<vector>` directly own per-thread scratch buffers and introduce no additional project-layer dependency.
- Exceptions requested: none. No new global dependency or access-control test hack; modified oversized `fft_cpu.cpp` shrinks.

## Merge Danger
**Door:** two-way; revert the commits to restore the prior implementation.

**Blast Radius:** CPU.
The shared CPU FFT planner change also reaches other CPU FFT users, so normal numerical/backend CI review remains relevant. Local energy checks allow 1e-8 eV instead of claiming bit-identical results.
