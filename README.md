# ABACUS CPU 平面波优化课程项目

基于公开上游 ABACUS `0d35f6f` 的 CPU 平面波 Hamiltonian 优化。
原始性能矩阵（候选 `1376140`）包含 3 个硅算例 × 1/2/4 线程 × 3 次配对实测，全部收敛。
端到端加速为 **1.059–1.251×**，最大能量差 **1.59e-12 eV**。

[PR #8697](https://github.com/deepmodeling/abacus-develop/pull/8697) 经两位维护者批准，
于 2027-01-01 合入上游 `develop`，合并提交为 [`5618aec`](https://github.com/deepmodeling/abacus-develop/commit/5618aec5cbb2435ee361490228ce889a98ea1b3b)。
[合并与审查记录](MERGE_REVIEW.md) 列出了六条审查意见、对应回复、16 项 GitHub Actions 检查和 2 项文档构建的通过记录。
九组数据来自审查修订前的候选版本，修订后另有[验证记录](MAINTAINER_REVIEW.md)。

## 课程报告与补充实验

[课程报告（公开版 PDF）](output/pdf/course-report.pdf)含完整性能表、三张图和上游审查记录。
[原始日志复算](verification/recomputed.csv)可用 [核验脚本](scripts/verify_runs.py) 核对。
另用 ABACUS v3.10.1 运行 [Si2 截断能试验](data/Si2-cutoff/README.md)，80 Ry 与 100 Ry 相差 0.002424 meV/原子。补测不计入上述加速比。

## 仓库与提交

- 上游：https://github.com/deepmodeling/abacus-develop
- 公开核心 fork：https://github.com/kris0717/abacus-develop
- 核心分支：`perf/cpu-pw-veff-nonlocal-vnl`
- 公开资料仓库：https://github.com/kris0717/abacus-cpu-project
- 上游 PR 和准确 commit：见 [submission.json](submission.json)
- 课程报告：[最终 PDF](output/pdf/course-report.pdf) / [技术说明与数据表](report.md) / [审查前的历史 PDF](output/pdf/abacus_cpu_project_report.pdf)
- 演示材料：[历史 PDF](output/pdf/abacus_cpu_presentation.pdf) / [可编辑源稿](presentation.md)

旧报告和演示 PDF 保留为历史记录。完整课程报告和补充的截断能实验见上方链接。

## AI 使用与个人贡献

项目较多使用 AI 辅助编码、调试与自动化验证。本人承担任务定义、候选方案提供、
验证要求、项目推进和材料审查。完整说明见 [CONTRIBUTION.md](CONTRIBUTION.md)，
报告第六部分概述了辅助环节和验证方法。

## 数据与证据

- [最终结果](data/final/summary.md)，[机器可读数据](data/final/summary.json)
- `data/final/runs/`：72 次运行，含预热与实测的 INPUT/STRU/KPT、stdout、SCF 日志与 run.json
- `verification/`：官方测试、变异测试、未收敛负向检查、治理检查、环境和构建设置
- [数据出处与许可](DATA_SOURCES.md)，[技术实现与验证记录](DISCUSSION.md)
- [代码审查](REVIEW.md)，[PR 初稿](upstream-pr.md)和[上游最终记录](MERGE_REVIEW.md)
- `figures/`：PNG 与 SVG 数据图，全部从同一份最终 JSON 生成

大体积的电荷密度 restart 是运行副产物，未纳入 Git；用于复现和核验的输入、
能量、计时、收敛证据和完整文本日志均纳入版本管理。赝势从固定上游读取，
资料仓库通过出处和 SHA-256 定位，不另行复制不含独立许可声明的第三方文件。

## 复现

完整构建、测量与报告生成步骤见 [REPRODUCE.md](REPRODUCE.md)。
构建好核心候选和固定基线后，在资料仓库根目录运行：

```bash
bash scripts/run_benchmark.sh ../abacus-develop ../abacus-baseline
```

需要 Python 3、Linux taskset/lscpu、MPI，以及上游构建所需的数学库。
本仓库的 `BENCHMARK.md` 给出完整构建与测试命令。
本机使用 GCC 15.2.0、FFTW 3.3.10、OpenBLAS 0.3.34、LibXC 7.2.2、
MPICH 4.3.2；两份程序均为 `-O3 -DNDEBUG` Release。

下列命令可重建技术报告和演示图表，保留单独用课程模板排版的最终报告。

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/build_report.py
```

脚本使用系统 DejaVu Sans 与 Droid Sans Fallback 字体，分别覆盖拉丁字符和中文。
Ubuntu 可安装 `fonts-dejavu-core fonts-droid-fallback`。重新生成会覆盖本地同名 PDF。

## 验证结论与限制

官方 Hamilt/PW kernels、serial basis、Veff/meta 和 MPI PW 测试通过；新增 Veff
回归测试包含 6 个参数组合。将仅并行路径势能乘法改错能导致测试失败，恢复后通过。
`scf_nmax=1` 的负向实验正确返回非零且不报告加速比。

测试覆盖一台 4 核 CPU、9 个性能配置，不包含 GPU、LCAO 或其他 FFT 后端构建。
每组 3 次重复不支持统计显著性主张。报告使用 Amdahl 与带宽流量模型分析，
没有测量硬件计数器或 CPI，网格读写量按双精度复数的字节数估算。

## 许可

本仓库自有脚本和文档使用 MIT 许可，见 [LICENSE](LICENSE)。核心代码依循上游
LGPL-3.0。第三方赝势的出处、元数据与许可范围见 DATA_SOURCES.md。
