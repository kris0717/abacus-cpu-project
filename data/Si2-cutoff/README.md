# Si₂ 原胞的平面波截断能收敛试验

2027 年 1 月 2 日，使用独立安装的 ABACUS v3.10.1（启动日志显示 d2933c7）补做数值验证。这里的运行时间不计入 PR #8697 的性能结果。

## 输入与方法

原始 [Si₂ 基线输入](https://github.com/kris0717/abacus-cpu-project/tree/2c026811230114324eb1c34ae3681eab8b13d7ac/data/final/runs/Si2_80Ry_6k_omp1_base-r0) 除赝势路径外原样保存在 `reference/`。保持两个 Si 原子、10.2 bohr 晶格常数、Γ 中心 6×6×6 网格、双精度 CPU、dav_subspace 和 scf_thr = 10⁻⁷。只改变 ecutwfc。程序自动设置 ecutrho 为 ecutwfc 的 4 倍。各目录沿用原始 suffix，输出名均为 `OUT.Si2_80Ry_6k`，实际截断能由各自的 INPUT 与 running_scf.log 确认。

赝势 [Si.pz-vbc.UPF](https://github.com/deepmodeling/abacus-develop/blob/0d35f6fff61d5c13b21d23eba6e627c5cfffbc7a/tests/PP_ORB/Si.pz-vbc.UPF) 来自原项目指定的上游提交。其 SHA-256 与项目 DATA_SOURCES.md 及本实验 runs/checksums.txt 一致。脚本在运行时下载并核对，资料库不另行分发该赝势。

## 观察

用每个原胞的最终总能量 E（eV）计算 ΔE = 1000 × [E(截断能) − E(100 Ry)] / 2，单位为 meV/原子。100 Ry 仅作本组有限参考。各点取自 running_scf.log 的 !FINAL_ETOT_IS，完整精度见 [cutoff.csv](runs/cutoff.csv)。

| ecutwfc / Ry | 原胞总能 / eV | ΔE / (meV/原子) | 最大平面波数 npwx | FFT 网格 |
|---:|---:|---:|---:|---:|
| 40 | −215.6698950094 | 2.584271 | 1158 | 30³ |
| 50 | −215.6741447590 | 0.459396 | 1596 | 36³ |
| 60 | −215.6749598893 | 0.051831 | 2100 | 36³ |
| 70 | −215.6750538983 | 0.004827 | 2685 | 40³ |
| 80 | −215.6750587038 | 0.002424 | 3250 | 45³ |
| 90 | −215.6750610806 | 0.001236 | 3860 | 45³ |
| 100 | −215.6750635519 | 0 | 4512 | 45³ |

从 80 Ry 提至 100 Ry，最大平面波数增加约 38.8%，每个原子的总能量仅降低约 0.00242 meV。这个结果支持原项目为该 Si₂ 算例选用 80 Ry。试验没有扫描 k 点网格，也无法据此推断其他赝势、结构或应力等物理量的收敛情况。

七组计算均约化至 16 个不可约 k 点，自动选取 14 条能带，5 步 SCF 收敛，最后一次 DRHO 最大为 1.9573×10⁻⁸。各组的 warning.log 均记录首轮本征值阈值过宽，running_scf.log 中可见程序自动降低该阈值，之后给出电荷密度收敛标志和最终能量。各点输入与文本输出均保留，省略与复算无关的电荷密度 restart 文件。

## 环境与复核

计算在 Docker Desktop 的 Linux x86-64 临时容器中运行，宿主处理器为 Intel Core Ultra 9 185H。容器使用 python:3.11-slim，镜像摘要为 sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34。[conda-forge 的 ABACUS](https://anaconda.org/conda-forge/abacus) 构建号 cpu_mpi_mpich_h256c82d_303，MPICH 4.3.2、FFTW 3.3.10、OpenBLAS 0.3.34。直接运行可执行文件，1 个 MPI 进程，OpenMP 和 BLAS 各 1 个线程。

在此目录中用 Python 3.11 或 3.12 和标准库复核归档日志。该命令会从原始日志重建 runs/cutoff.csv。

```bash
python sweep.py audit
```

在支持 x86-64-v3 的 Linux 环境中，可用 micromamba 重建当时的依赖并重新计算。新结果写入 fresh-runs/，原始归档保留。若已经有相同的赝势文件，可加 --pp-dir 指定其目录。

```bash
micromamba create -y -p "$PWD/abacus-env" -f environment-linux-64.txt
python sweep.py run --exe "$PWD/abacus-env/bin/abacus" --out fresh-runs
```

公开副本将输入和日志里的赝势绝对路径统一替换为 /opt/abacus/tests/PP_ORB，去掉本地用户名。计算参数、能量和计时均保留原值。SHA256SUMS 对应公开副本。使用示例路径时的命令如下。

```bash
python sweep.py run --exe /opt/abacus/bin/abacus --pp-dir /opt/abacus/tests/PP_ORB
```

七个算例均执行成功。第一版汇总程序只识别新版 SCF 收敛标记，随后按 v3.10.1 的 `charge density convergence is achieved` 增补识别规则并检查参数、末步 DRHO 和最终能量。最终 CSV 由修订后的 audit 命令从原始日志生成。
