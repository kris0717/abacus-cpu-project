# ABACUS PR #8697 合并与审查记录

GitHub 用户 [kris0717](https://github.com/kris0717) 于 2026-12-28 09:35:20 提交 [PR #8697](https://github.com/deepmodeling/abacus-develop/pull/8697)。mohanchen 于 2027-01-01 14:37:47 将分支的 7 个提交压缩合并至 `develop`。时间均为北京时间。

合并提交为 [`5618aec`](https://github.com/deepmodeling/abacus-develop/commit/5618aec5cbb2435ee361490228ce889a98ea1b3b)，[改动](https://github.com/deepmodeling/abacus-develop/pull/8697/files) 涉及 15 个文件，增加 657 行、删除 213 行。

[GitHub 合并差异文件](https://github.com/deepmodeling/abacus-develop/commit/5618aec5cbb2435ee361490228ce889a98ea1b3b.diff)共 56,100 字节，SHA-256 为 `d92e0ade4842d668876ca7e530b06e2e60f2682ef63b92c8321798976f13cd3d`。

[原始九组实测](data/final/summary.md) 对应基线 `0d35f6f` 和候选 `1376140`。审查修订后的[算子测试和单 Γ 点检查](MAINTAINER_REVIEW.md)只验证了相应路径的正确性，合并版本未重跑这九组性能测试。

## 维护者审查

| 事项 | 意见 | 修订说明 |
|---|---|---|
| FFTW 初始化顺序与旧版头文件 | [原评论](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5082338001) | [作者回复](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5083884885) |
| GNU Makefile 的 OpenMP 链接库 | [原评论](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5082338006) | [作者回复](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5083885487) |
| 限制能带并行区内嵌套的 FFTW 线程组 | [原评论](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5082338010) | [作者回复](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5083885926) |
| 单精度工作区的分配与释放 | [原评论](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5082338015) | [作者回复](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5083886393) |
| 基准脚本位置、单 Γ 点命名和进程绑核 | [原评论](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5082338018) | [作者回复](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5083886897) |
| 跨 k 点复用工作区与自旋势偏移覆盖 | [原评论](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5082338023) | [作者回复](https://github.com/deepmodeling/abacus-develop/pull/8697#discussion_r5083887409) |

- 2027-01-01 12:46:17 [Critsium-xy 批准合并](https://github.com/deepmodeling/abacus-develop/pull/8697#pullrequestreview-6581146779)。
- 2027-01-01 14:35:32 [mohanchen 批准合并](https://github.com/deepmodeling/abacus-develop/pull/8697#pullrequestreview-6581580590)。

## 合并前的自动检查

PR 的最后一次提交为 [`d47dce0`](https://github.com/deepmodeling/abacus-develop/commit/d47dce0c550ccf9d2dbf3b151b4845b2d9c35c6b)。[GitHub Checks API](https://api.github.com/repos/deepmodeling/abacus-develop/commits/d47dce0c550ccf9d2dbf3b151b4845b2d9c35c6b/check-runs) 记录的 16 项 GitHub Actions 检查全部通过。另有 [2 项 Read the Docs 构建](https://api.github.com/repos/deepmodeling/abacus-develop/commits/d47dce0c550ccf9d2dbf3b151b4845b2d9c35c6b/status)通过，分别对应 abacus-develop 与 abacus-rtd。合计 18 项。

| GitHub Actions 检查项 | 结果 |
|---|---|
| abacus_basic_ser [compile, GNU, no MPI, no OpenMP] | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055542/job/164402455110) |
| abacus_pw_para [compile, MPI, OpenMP] | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055542/job/164402455091) |
| abacus_std_para [compile, Intel] | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055542/job/164402455076) |
| abacus_basic_para [compile, no ELPA, MPI, OpenMP] | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055542/job/164402455070) |
| abacus_pw_gpu [compile, MPI, OpenMP, CUDA] | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055542/job/164402455068) |
| abacus_basic_gpu [compile, MPI, OpenMP, CUDA] | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055542/job/164402455057) |
| abacus_pw_ser [compile, GNU, no MPI, no OpenMP] | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055542/job/164402455028) |
| abacus_max_para [compile, Intel] | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055542/job/164402455021) |
| abacus_basic_para [compile, Makefile, Intel] | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055588/job/164402454968) |
| abacus_max_para [build+test, GNU, MPI, OpenMP] | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055605/job/164402454932) |
| pre-commit | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055583/job/164402454835) |
| abacus_ml_para [compile, GNU] | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055542/job/164402454830) |
| Governance checks | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055586/job/164402454828) |
| abacus_basic_gpu [build+test, GNU, MPI, OpenMP, CUDA] | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055540/job/164402454750) |
| abacuslite | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055582/job/164402454694) |
| PyTest | [success](https://github.com/deepmodeling/abacus-develop/actions/runs/53091055565/job/164402454657) |
