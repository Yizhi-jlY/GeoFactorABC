# 总体研究计划与核验

状态：READY_FOR_REVIEW（Agent 自行检查；不需要用户逐项批准）；研究方案与 CPU P0 已交付，正式实验未执行。

## 证据
- [docs/00_研究计划.md](../../docs/00_研究计划.md)
- [docs/04_文献与Baseline.md](../../docs/04_文献与Baseline.md)
- [docs/05_数据与协议.md](../../docs/05_数据与协议.md)
- [docs/06_代码框架与接口.md](../../docs/06_代码框架与接口.md)
- [docs/07_实验矩阵.md](../../docs/07_实验矩阵.md)
- [docs/08_论文与交接.md](../../docs/08_论文与交接.md)
- [REVIEW/00_project/data_audit.json](../../REVIEW/00_project/data_audit.json)
- [REVIEW/00_project/tests.log](../../REVIEW/00_project/tests.log)
- [REVIEW/00_project/P0报告.md](../../REVIEW/00_project/P0报告.md)
- [results/P0_synthetic/run.json](../../results/P0_synthetic/run.json)
- [results/P0_verified/run.json](../../results/P0_verified/run.json)
- [configs/matrix.csv](../../configs/matrix.csv)
- [docs/AI_HANDOFF.md](../../docs/AI_HANDOFF.md)

## 未完成/限制
- 公开数据 GT 待准备，正式复现/训练尚未执行
- 部分原文完整表图未取得，已标 NOT_REPORTED

## 补充检查
- [原文复现任务书](../../docs/09_原文复现任务书.md)
- [P0 合成结果图](P0_visual.png)
- [本地看板 HTTP 测试](dashboard_check.log)
- [P1 拟冻结设置](../../configs/p1_proposed.json)

## P1 管线条目（2026-11-30 增补）
- [P1_pipeline](P1_pipeline/INDEX.md)：多视图合成集（24 场景）、A/B/C 与两基线对照、每轴误差与 CI。
- 结果事实表：`results/P1_synthetic/table.md`；原始 summary/manifest 同目录。
- 结论：H1/H2/H3 未获支持（负结果），原因与下一步已列。
