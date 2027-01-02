# 代码审查与验证依据

核查范围为上游 `0d35f6f` 至候选 `1376140`。本文件整理规范、实现和执行证据，
个人审阅职责见 [贡献说明](CONTRIBUTION.md)。上游批准及合并记录见 [MERGE_REVIEW.md](MERGE_REVIEW.md)。

## 实现与规范检查

初版处理的关键问题包括：

1. 初版在核心仓库提供 benchmark；maintainer 后续要求移出，现位于本仓库 `scripts/reproduce_abacus_bench.py` 与 [BENCHMARK.md](BENCHMARK.md)。
2. 新增测试由四能带扩展为 4/16/17 能带与两种 FFT 顺序，覆盖四线程并行门槛。
3. 私有 FFT 缓冲区改用每线程独立 `fftw_malloc`，满足新数组执行对齐要求。
4. 基准明确检查 SCF 收敛，拒绝未收敛但退出成功的运行。
5. KML/MKL/Sunway 保留原能带路径；native FFTW 二进制在该后端保护前后 SHA-256 相同。

治理检查没有 ERROR，剩余两项头文件依赖提示与一项文档同步提示。
`<memory>`/`<vector>` 直接用于缓冲区所有权；核心 example README 已补充说明，
INPUT 与公共接口未变化。准确输出见 [governance-final.log](verification/governance-final.log)。

设计判断：Veff 直接读取基组 FFT 映射，未来可将私有缓冲区变换迁入基组模块。
测试 CMake 复用现有 serial target 模式，生产源拆分时应同步源列表。

## 单元与 MPI 测试

下列测试在 OMP=1/2/4、OPENBLAS_NUM_THREADS=1 下分别通过：

| 测试 | 每种线程数的结果 |
|---|---|
| MODULE_PW_Hamilt_Kernels_UTs | 17/17 |
| MODULE_PW_PW_Kernels_UTs | 3/3 |
| MODULE_PW_basis_pw_k_serial | 7/7，另 1 项手动计时测试跳过 |
| MODULE_PW_op_pw_veff | 6/6 |
| MODULE_PW_op_pw_meta | 1/1 |

MPI PW 测试在 MPI=1/OMP=2 下为 52/52（1 skipped），MPI=2/OMP=1 下为 53/53。
精确命令与完整输出见 [core-tests.log](verification/core-tests.log)。

## 回归测试敏感性与收敛检查

六个 Veff 参数组合对比单线程和四线程输出。只将并行路径势能乘法减半时，四个
并行用例失败、两个回退用例通过；恢复后六个通过。故意失败的输出保存在
[operator-mutation.log](verification/operator-mutation.log)，不属于最终代码失败。

`scf_nmax=1` 的真实 SCF 未收敛，基准脚本按预期退出 1，不报告加速比。
输出见 [unconverged-check.log](verification/unconverged-check.log)。

## 性能验证与范围

最终九组配置均通过收敛及 1e-8 eV 能量容差检查，最大能量差为 1.59e-12 eV，
端到端加速为 1.059–1.251×。全部配置与各次时间见
[summary.json](data/final/summary.json)，测法见 [复现说明](REPRODUCE.md)。

本机未运行 GPU、LCAO 或其他 FFT 后端构建，也未测硬件计数器。每组固定硅输入
仅三次实测，不主张统计显著性。

## Maintainer review 后续修改

PR #8697 的 6 个 review 线程（含 7 类修改要求）均已对应修改并逐条回复，新验证见
[MAINTAINER_REVIEW.md](MAINTAINER_REVIEW.md)。初版测量表保留历史 commit 的结果；
`Si8_gamma` 实际为单 Gamma k 点，使用复数 PW FFT，新的输入名称为
`Si8_single_kpt`。新 smoke run 与 float 测试不替代完整性能矩阵。
