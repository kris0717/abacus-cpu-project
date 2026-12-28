# 输入、数据、版本与许可

## 上游代码

- 项目：deepmodeling/abacus-develop
- 来源：https://github.com/deepmodeling/abacus-develop
- 基线 commit：`0d35f6fff61d5c13b21d23eba6e627c5cfffbc7a`
- 核心候选 commit：`1376140`（完整 SHA 见 submission.json）
- 上游根许可：GNU LGPL-3.0，原文 https://github.com/deepmodeling/abacus-develop/blob/0d35f6fff61d5c13b21d23eba6e627c5cfffbc7a/LICENSE

## 赝势

- 原文件：`tests/PP_ORB/Si.pz-vbc.UPF`
- 逐字节来源：https://github.com/deepmodeling/abacus-develop/blob/0d35f6fff61d5c13b21d23eba6e627c5cfffbc7a/tests/PP_ORB/Si.pz-vbc.UPF
- SHA-256：`6ab22ac0f3309ea597fc4a0c634d11b9c81e1c3a99d9d504eebee2b79a5d699b`
- PP_INFO 标明作者 Von Barth-Car (<1984)，由 PWSCF 格式自动转换；生成程序为 unknown code。
- PP_HEADER：Si，NC，PZ，4 个价电子，431 个径向网格点。
- 文件未给出独立许可声明；上游仓库有 LGPL-3.0 根许可，本项目不推断该赝势的独立授权范围。
- 资料仓库记录出处/哈希并由核心仓库读取，没有独立复制该赝势。

## 自测输入

Si2/Si8 硅金刚石原胞/常规胞几何和数值设置由实验脚本固定。
它们不是外部下载数据，也不是评分方指定的官方 benchmark。
晶格常数 10.2 bohr，Si2 cutoff 80 Ry/kmesh 6x6x6；Si8 cutoff 60 Ry/kmesh 4x4x4；
gamma 版单 k 点。原子坐标、k 点、INPUT 在每个 run 目录中完整保存。
脚本源码：https://github.com/kris0717/abacus-develop/blob/perf/cpu-pw-veff-nonlocal-vnl/examples/cpu_pw_bench/reproduce_abacus_bench.py

## 原始测量数据

- 数据来源：2026-12-28 本机运行，Intel i5-10200H，4 物理核。
- 原始记录：data/final/runs/*/run.json、stdout.log、OUT.*/running_scf.log。
- 输入：同目录 INPUT/STRU/KPT 和 ABACUS 输出的 INPUT.info/KPT.info。
- 54 次实测 + 18 次预热，共 72 次；9 个配置各 3 对实测。
- 可执行文件与脚本 SHA-256：data/final/environment.json。
- 数值与速度结论：data/final/summary.json，所有配置 valid=true。
- 原始日志保留实际输出；报告没有重新编造、补写或改动测量数值。

## 参考材料

- 上游开发规范：https://github.com/deepmodeling/abacus-develop/blob/0d35f6fff61d5c13b21d23eba6e627c5cfffbc7a/AGENTS.md
- 代理治理：https://github.com/deepmodeling/abacus-develop/blob/0d35f6fff61d5c13b21d23eba6e627c5cfffbc7a/docs/developers_guide/agent_governance.md
- CMake 规范：https://github.com/deepmodeling/abacus-develop/blob/0d35f6fff61d5c13b21d23eba6e627c5cfffbc7a/docs/developers_guide/cmake_guidelines.md
- 官方单元测试随固定上游 source/ 提供；精确命令和结果见 verification/core-tests.log。
- 课程要求由提交者提供文字转写，其中有关自测 benchmarks 的一句识别不确定。

## 本仓库自有内容

自有文档、图表生成代码及测量记录使用 MIT，见 LICENSE。
该许可不覆盖第三方上游代码或赝势；核心修改依循上游代码许可。
