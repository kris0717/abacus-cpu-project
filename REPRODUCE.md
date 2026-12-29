# 构建、复现与查看证据

基线与候选必须使用相同编译器、数学库和 Release flags。本机环境见
[environment.json](verification/environment.json) 与
[构建设置](verification/abacus-develop-build-settings.txt)。

## 准备与构建

需要 Linux、Python 3、taskset/lscpu、CMake、Ninja、C++11 编译器、MPI、
FFTW3 OpenMP、BLAS/LAPACK、ScaLAPACK、LibXC；构建测试还需 GoogleTest。

在同一个父目录 clone 两个仓库，然后在核心仓库建立固定基线 worktree：

```bash
git clone -b perf/cpu-pw-veff-nonlocal-vnl https://github.com/kris0717/abacus-develop.git
git clone https://github.com/kris0717/abacus-cpu-project.git
cd abacus-develop
git worktree add --detach ../abacus-baseline 0d35f6f
cmake -S ../abacus-baseline -B ../abacus-baseline/build -G Ninja \
  -DCMAKE_BUILD_TYPE=Release -DENABLE_LCAO=OFF -DENABLE_ELPA=OFF -DBUILD_TESTING=OFF
cmake --build ../abacus-baseline/build -j4 --target abacus_pw_para
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DENABLE_LCAO=OFF -DENABLE_ELPA=OFF -DBUILD_TESTING=ON
cmake --build build -j4 --target abacus_pw_para MODULE_PW_op_pw_veff \
  MODULE_PW_Hamilt_Kernels_UTs MODULE_PW_PW_Kernels_UTs \
  MODULE_PW_basis_pw_k_serial MODULE_PW_pw_test MODULE_PW_op_pw_meta
```

非系统数学库须给两次配置传入相同 `-DCMAKE_PREFIX_PATH=<prefix>` 和匹配的
`-DLibxc_DIR=<prefix>/lib/cmake/Libxc`。已有 baseline worktree 时复用它，不重复创建。
详细说明见本仓库 `BENCHMARK.md`。

## 运行性能矩阵

从上面的核心仓库目录切换到资料仓库并执行：

```bash
cd ../abacus-cpu-project
bash scripts/run_benchmark.sh ../abacus-develop ../abacus-baseline
```

新结果写入 `data/reproduction/`，已提交的 `data/final/` 保留原始实验。
每组分别预热两份程序一次，再交替运行三对；一个 MPI rank，OMP=1/2/4，
绑定可用物理核，OPENBLAS_NUM_THREADS=1。

速度为配对时间比的中位数，时间列为各自时间的中位数，两种计算可略有差异。
能量差取每组六次实测的 max-min。运行须成功、明确 SCF 收敛、提供能量与 Veff
计时，并通过 1e-8 eV 容差，才能报告有效加速比。

查看 [summary.md](data/final/summary.md) 和 [summary.json](data/final/summary.json)。
72 个原始目录含 18 次预热和 54 次实测的 INPUT/STRU/KPT、stdout、SCF 日志与 run.json。

## 正确性与负向验证

从核心仓库根目录运行：

```bash
OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 \
  build/source/source_pw/module_pwdft/unittests/MODULE_PW_op_pw_veff --gtest_brief=1
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 mpirun -np 2 \
  build/source/source_basis/module_pw/test/MODULE_PW_pw_test --gtest_brief=1
python3 ../abacus-cpu-project/scripts/reproduce_abacus_bench.py \
  --baseline ../abacus-baseline/build/abacus_pw_para --candidate build/abacus_pw_para \
  --out ../abacus-cpu-project/verification/unconverged-reproduction \
  --cases Si8_single_kpt --omp 1 --reps 1 --scf-nmax 1
```

最后一条故意限制 SCF 迭代，应退出 1，显示 converged=False 和 speedup=None。
这是收敛保护的预期结果。其余已执行测试与变异验证见 [REVIEW.md](REVIEW.md)。

## 生成报告与图表

在资料仓库根目录执行：

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/build_report.py
```

需 DejaVu Sans 和 Droid Sans Fallback 字体；Ubuntu 对应 `fonts-dejavu-core` 与
`fonts-droid-fallback`。生成器从 `data/final/summary.json` 生成报告、演示 PDF、
Markdown 源稿和 PNG/SVG 图表，不修改原始运行数据。

历史 `Si8_gamma` 标签只表示单 Gamma k 点：PW 会将 `gamma_only` 重置为 false。
新脚本使用 `Si8_single_kpt`，移除了该无效参数。OpenMPI 自动追加
`--bind-to none`，让 `taskset` 保留物理核掩码；MPICH 不追加此参数。
