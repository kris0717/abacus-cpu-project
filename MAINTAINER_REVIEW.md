# PR #8697 maintainer review 修改记录

发布的核心修改 commit：`3f95773`；原本地验证 commit：`c4c0de4`。二者代码树相同。

对应 [Critsium-xy 的 review](https://github.com/deepmodeling/abacus-develop/pull/8697)。
下列英文段落是逐条回复草稿，尚未发布到 GitHub。

| Review | 修改 | 验证 |
| --- | --- | --- |
| FFTW 旧版 getter / 初始化顺序 | 删除 `fftw_planner_nthreads()` 依赖；`setupFFT()` 在创建 Z plans 前初始化线程并明确选择 OMP 线程数；Y plans 临时使用 1 线程 | 官方 FFTW 3.3.8 头文件语法编译通过 |
| PW Makefile GNU 链接 | 增加 `-lfftw3_omp`，放在 `-lfftw3` 前 | 两个 GNU Makefile 的 OpenMP dry run 均通过；Intel marker 检查通过 |
| 嵌套 FFTW 线程 | 每个 band worker 限制 active levels 为 1，结束后恢复；保留 X/Z plans 的线程设置 | 四线程 FFTW plans + 两层 OpenMP 的测试通过；GOMP 探针修复前退出 86，修复后通过 |
| float scratch 对齐 | float specialization 使用 `fftwf_malloc` / `fftwf_free` | 6 个 float 测试通过；分配探针通过；改回 double 分配的变异退出 87 |
| benchmark 目录 | 从核心 `examples/` 删除，移到本仓库 `scripts/`，说明位于 `BENCHMARK.md` | Python 编译与 bash 语法检查通过；真实 SCF smoke 通过 |
| Gamma / OpenMPI | 改名 `Si8_single_kpt` 并去掉无效 `gamma_only`；OpenMPI/OpenRTE 加 `--bind-to none`，MPICH 不加 | launcher 参数检查通过；MPICH 实际运行收敛；未收敛输入退出 1 |
| 测试 / header | 删除 `Complex` alias；一个 Veff 跨调用、两个 k 点、`isk={0,1}` 复用；显式包含 `<cstddef>` | double 6/6、float build 12/12；相关 CTest 3/3；MPI 双进程各 53/53 |

## Reply drafts

1. [FFTW compatibility](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5082338001)

   Removed the getter dependency entirely. `FFT_CPU<double>::setupFFT()` now initializes FFTW threads before any Z/X/Y plans and owns the planner setting using `omp_get_max_threads()`. Y planning temporarily selects one thread, then restores that explicit setting. Syntax compilation with the official FFTW 3.3.8 header passes.

2. [GNU Makefile linkage](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5082338006)

   Added `-lfftw3_omp` before `-lfftw3` in the PW API Makefile's GNU branch. Dry runs verify both GNU/OpenMP entry points link the threaded FFTW library; both Intel paths retain `__MKL`.

3. [Nested FFTW execution](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5082338010)

   Each band worker now limits active OpenMP levels to one and restores its previous setting after processing bands. X/Z plans retain production threading. Tests initialize FFTW with four planner threads and enable two active levels. A GOMP probe catches the original nested FFTW team (exit 86) and passes with the fix.

4. [Float buffers](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5082338015)

   Added the `__FLOAT_FFTW` specialization using `fftwf_malloc` and `fftwf_free`. The float-enabled build passes six double and six float cases. An allocation probe passes; changing the float specialization back to double allocation causes exit 87. The Veff test target also supplies `fft_cpu_float.cpp`, which is absent from `planewave_serial`.

5. [Benchmark placement and launch](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5082338018)

   Removed the harness and README from ABACUS `examples/`; they now live in this external benchmark repository. New inputs use `Si8_single_kpt` without `gamma_only`. Historical `Si8_gamma` results are explicitly documented as a single Gamma k-point with complex PW FFTs. OpenMPI/OpenRTE launches add `--bind-to none` before `taskset`; MPICH retains its supported arguments. Launcher argument checks and an actual MPICH SCF smoke pass.

6. [Test reuse and includes](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5082338023)

   Removed the generic `Complex` alias, added `<cstddef>` to the header, and reused one Veff instance across fallback/parallel calls, both k-points and `isk={0,1}` with distinct spin potentials. Double and float cases pass.

## Exact verification

Commands below run from the ABACUS checkout. Local tools and dependency prefix are `/home/cuikaiqi/abacus-env`; replace that prefix on another machine.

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
python3 tools/03_code_analysis/agent_governance_check.py --staged
build/abacus_pw_para --version
```

Version output: `ABACUS version v3.11.0-beta16`.
The final staged governance check has no errors. Header warnings are justified by direct use of `std::size_t`, `std::shared_ptr` and `std::vector`. There is no INPUT or public API change requiring an INPUT reference update.

The first float build needed the same local Fortran library search path used by the existing native build. A later configure hit a GoogleTest network update error; reusing the fetched dependency with `FETCHCONTENT_UPDATES_DISCONNECTED=ON` succeeded. Float tests initially exposed the missing float FFT implementation in the serial test library; the final test target includes it.

Probe sources are preserved in [verification/maintainer-review/debug](verification/maintainer-review/debug). Compile them as shared libraries with `gcc -shared -fPIC`, `-ldl`, and `-fopenmp` for `check_nested.c`, then set `LD_PRELOAD` when running the operator test. The float allocation probe is used only with `--gtest_filter='*Float*'`.

From this benchmark repository:

```bash
python3 -m py_compile scripts/reproduce_abacus_bench.py
bash -n scripts/run_benchmark.sh
python3 scripts/reproduce_abacus_bench.py --baseline ../abacus-baseline/build/abacus_pw_para --candidate ../abacus-develop/build/abacus_pw_para --out verification/maintainer-review/smoke --cases Si8_single_kpt --omp 4 --reps 1
python3 scripts/reproduce_abacus_bench.py --baseline ../abacus-baseline/build/abacus_pw_para --candidate ../abacus-develop/build/abacus_pw_para --out verification/maintainer-review/unconverged --cases Si8_single_kpt --omp 1 --reps 1 --scf-nmax 1
```

Smoke: converged with energy spread `0.00e+00 eV`. The negative check exits 1 and reports no speedup. These runs validate execution and convergence checks; the complete performance matrix was not rerun. Historical performance results remain tied to their recorded commits. Full MKL/KML/Sunway, GPU and LCAO builds were not run; backend syntax checks do not replace those builds.
