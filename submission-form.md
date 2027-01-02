# 课程项目提交表

## 二、仓库信息

上游原始仓库（fork 来源）：https://github.com/deepmodeling/abacus-develop

核心仓库（代码 + commit 历史）：https://github.com/kris0717/abacus-develop/tree/perf/cpu-pw-veff-nonlocal-vnl

资料仓库（文档 / 资料 / 日志）：https://github.com/kris0717/abacus-cpu-project

向上游 PR：https://github.com/deepmodeling/abacus-develop/pull/8697

三仓库均为 public。PR 于 2027-01-01 合入上游 `develop`，合并提交为 [`5618aec`](https://github.com/deepmodeling/abacus-develop/commit/5618aec5cbb2435ee361490228ce889a98ea1b3b)。
两位维护者批准合并，16 项 GitHub Actions 检查和 2 项文档构建均通过，详见[合并与审查记录](MERGE_REVIEW.md)。

## 三、报告正文

更新报告见[课程报告公开版](output/pdf/course-report.pdf)，另有[补充实验](data/Si2-cutoff/README.md)。合并前的[报告 PDF](output/pdf/abacus_cpu_project_report.pdf) 保留作历史记录。

演示材料保留[历史 PDF](output/pdf/abacus_cpu_presentation.pdf) 与[可编辑源稿](presentation.md)。

最终原始输入、数据及运行日志：data/final/

数据出处、版本及许可：DATA_SOURCES.md

AI 使用与个人贡献说明：[CONTRIBUTION.md](CONTRIBUTION.md) 与报告第六部分。

技术讨论与验证记录：[DISCUSSION.md](DISCUSSION.md) 和 [REVIEW.md](REVIEW.md)。

## 个人贡献

个人贡献自述已由本人确认，见 CONTRIBUTION.md。项目较多使用 AI 辅助编码与验证；
本人承担任务定义、候选方案提供、验证要求、项目推进和材料审查。

## 测量版本与范围

`data/final/` 的九组加速比取本机三次配对时间比的中位数。基线为 `0d35f6f`，候选为
`1376140`。审查修订后另做了[算子与单 Γ 点验证](MAINTAINER_REVIEW.md)，未重测完整矩阵。
