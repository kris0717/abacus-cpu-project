# ABACUS CPU 平面波优化课程项目

基于公开上游 ABACUS `0d35f6f` 的 CPU 平面波 Hamiltonian 优化。
最终固定自测矩阵：3 个硅算例 × 1/2/4 线程 × 3 次配对实测，全部收敛；
端到端加速为 **1.059–1.251×**，最大能量差 **1.59e-12 eV**。
这些本机数据用于复现与分析，评分方的统一负载需由课程提交者确认。

## 仓库与提交

- 上游：https://github.com/deepmodeling/abacus-develop
- 公开核心 fork：https://github.com/kris0717/abacus-develop
- 核心分支：`perf/cpu-pw-veff-nonlocal-vnl`
- 公开资料仓库：https://github.com/kris0717/abacus-cpu-project
- 上游 PR 和准确 commit：见 [submission.json](submission.json)
- 课程报告：[PDF](output/pdf/abacus_cpu_project_report.pdf) / [可编辑 Markdown](report.md)
- 演示材料：[PDF](output/pdf/abacus_cpu_presentation.pdf) / [可编辑源稿](presentation.md)

PR 提交不代表合并；未主张上游合并加分。姓名、学号、团队成员和贡献自述未提供，
报告未编造个人信息。报告按提供的六部分文字要求组织，没有额外课程模板文件。

## 数据与证据

- [最终结果](data/final/summary.md)，[机器可读数据](data/final/summary.json)
- `data/final/runs/`：72 次运行，含预热与实测的 INPUT/STRU/KPT、stdout、SCF 日志与 run.json
- `verification/`：官方测试、变异测试、未收敛负向检查、治理检查、环境和构建设置
- [数据出处与许可](DATA_SOURCES.md)，[AI 使用与技术讨论](DISCUSSION.md)
- [代码审查](REVIEW.md)，[上游 PR 正文](upstream-pr.md)
- `figures/`：PNG 与 SVG 数据图，全部从同一份最终 JSON 生成

大体积的电荷密度 restart 是运行副产物，未纳入 Git；用于复现和核验的输入、
能量、计时、收敛证据和完整文本日志均纳入版本管理。赝势从固定上游读取，
资料仓库通过出处和 SHA-256 定位，不另行复制不含独立许可声明的第三方文件。

## 复现

将两个仓库置于同一父目录：

```bash
git clone -b perf/cpu-pw-veff-nonlocal-vnl https://github.com/kris0717/abacus-develop.git
git clone https://github.com/kris0717/abacus-cpu-project.git
cd abacus-develop
# 依照 examples/cpu_pw_bench/README.md 构建候选和干净基线。
cd ../abacus-cpu-project
bash scripts/run_benchmark.sh ../abacus-develop ../abacus-baseline
```

需要 Python 3、Linux taskset/lscpu、MPI，以及上游构建所需的数学库。
核心仓库的 `examples/cpu_pw_bench/README.md` 给出完整构建与测试命令。
本机使用 GCC 15.2.0、FFTW 3.3.10、OpenBLAS 0.3.34、LibXC 7.2.2、
MPICH 4.3.2；两份程序均为 `-O3 -DNDEBUG` Release。

重新生成报告和图表（不重跑实验）：

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/build_report.py
```

脚本使用系统 DejaVu Sans 与 Droid Sans Fallback 字体，分别覆盖拉丁字符和中文；
Ubuntu 可安装 `fonts-dejavu-core fonts-droid-fallback`。最终 PDF 已渲染核验。

## 验证结论与限制

官方 Hamilt/PW kernels、serial basis、Veff/meta 和 MPI PW 测试通过；新增 Veff
回归测试包含 6 个参数组合。将仅并行路径势能乘法改错能导致测试失败，恢复后通过。
`scf_nmax=1` 的负向实验正确返回非零且不报告加速比。

测试覆盖一台 4 核 CPU、9 个性能配置，不包含 GPU、LCAO 或其他 FFT 后端构建。
每组 3 次重复不支持统计显著性主张。报告使用 Amdahl 与带宽流量模型分析，
未编造 Roofline 坐标、硬件性能计数器或 CPI。

## 许可

本仓库自有脚本和文档使用 MIT 许可，见 [LICENSE](LICENSE)。核心代码依循上游
LGPL-3.0。第三方赝势的出处、元数据与许可范围见 DATA_SOURCES.md。
