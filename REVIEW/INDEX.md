# REVIEW · 唯一入口（GeoFactorABC）

工作流规则：所有用户检查材料集中在 `REVIEW/`，本文件是唯一入口。每项任务一份权威
结论、一份权威配置、一份运行记录。未运行 ≠ 完成；失败与负结果一律保留。

更新：2026-11-30 22:55。

## 一句话现状

端到端管线（世界生成→渲染→感知→关联→户型→因子图→求解→证据→闭环）可复现且
单测全通过；**P1 受控合成集上 A/B/C 未超过简单基线（负结果保留）**。本轮补齐了
C 线的实例重关联编辑空间、B 线的 conformal 校准入口、A 线的多起点初始化，以及
Level-V 真实数据的统一评测契约，并在 lf2 上跑通首个真实数据 Baseline
（CV-Bench 20 题 accuracy 0.700，随机基线 0.4225）。**真实度量数据（ARKitScenes 3DOD /
3D-FRONT）与全部外部主干权重仍属授权/下载阻塞，正式实验与论文结论尚未开始。**

## 状态总表

| 线 | 本轮机制进展 | 证据 | 状态 |
|---|---|---|---|
| A · 几何 | cover 单向轮廓残差消除内缩偏置；多起点初始化 | `_bench_cover/table.md`、`results/P1_multistart/multistart.json` | **已完成（含负结果）**：多起点按 train loss 选择 14.895%→15.193%，反而变差 |
| B · 证据 | Qwen 零样本标签已在 lf2 实测；split-conformal 校准已运行 | `results/P1_qwen_lf2/`、`results/P1_calibration/` | **完成（含负结果）**：过度覆盖 94.55–98.21%，弃权无 selective-risk 收益 |
| C · 闭环 | **实例重关联（原子整视图重绑定）实现 + 3 单测**；swap 对照实验 | `tests/test_reassoc.py`、`REVIEW/C_feedback/INDEX.md` | **完成（部分修复、不显著）**：C 60.14%→50.28%，CI 30.28–72.80%；无误修（val 接受率 0.0） |
| D · 标注 | 属 ABCD 仓，见该仓 `REVIEW/INDEX.md` | — | — |
| 真实数据 | Level-M / Level-V 分层契约；CV-Bench 标注 + 图像 parquet 405 MB | `REVIEW/S4_real_data/INDEX.md` | **Level-V 契约与首个零样本评测完成**（accuracy 0.700） |

## 阶段索引

| 目录 | 内容 | 入口 |
|---|---|---|
| `00_project/` | P0 复现、测试日志、交付审计、数据审计 | `INDEX.md` |
| `AUDIT_2026_11_30/` | 公式/代码一致性、单位/坐标系/相似变换、ARKitScenes 真值泄漏审计 | `INDEX.md` |
| `A_geometry/` | A 线几何重建与残差定义 | `INDEX.md` |
| `B_evidence/` | B 线证据选择、置信与校准 | `INDEX.md` |
| `C_feedback/` | C 线闭环修复、swap 对照、重关联 | `INDEX.md` |
| `P1_pipeline/` | P1 合成集主表、机制消融、swap 负结果 | `INDEX.md` |
| `S4_real_data/` | Level-M / Level-V 统一实验基准、数据契约、阻塞项 | `INDEX.md` |
| `_project_dashboard/` | 只读看板（localhost:8765） | `README.md` |

## 权威文件（不在 REVIEW 内但必须一并检查）

| 文件 | 用途 |
|---|---|
| `TASKS.md` | 滚动任务清单（完成/运行中/未开始/阻塞） |
| `docs/AI_HANDOFF.md` | 接续交接记录 |
| `docs/BASELINE_REGISTRY.md` | Baseline/数据/权重登记表（只写已核实事实） |
| `docs/07_实验矩阵.md` | 正式实验矩阵与阶段门禁 |
| `configs/p1_cover.json` | 本轮 P1 的唯一权威配置 |

## 关键结论（可复查）

1. **负结果**：cover 配置 n=8 上 A=14.92%、B=14.70%、C=15.28%，仍劣于
   `category_prior` 12.23%；`depth_box` 15.37%。width（远离相机轴）误差最大。
2. **机制**：`inject_swap` 一个视图内交换两个 track 的全部观测，旧的逐因子
   `alternatives` 无法撤销，导致 A/B/C 在 swap 集上崩溃（175–189%）。
   新复合动作原子重绑定整视图，由独立 guard 损失门控。
3. **零样本 Qwen**：B 标签 3/4 场景契约通过；D 线 PCK@5 召回 0/15、0 个有效
   像素因子。均如实保留，不得标为"模型已跑通即完成"。
4. **分层**：Level-M（MAPE，米）与 Level-V（VQA accuracy）严禁混排；
   CV-Bench 的 `target_size` 在 805/2638 条上是**像素面积**（非米制），
   全部记录都无绝对尺寸/位姿/深度真值，不能作为 Level-M 基准。

5. **A 线多起点是负结果**：固定 5 起点按 train loss（不含 GT）选择，test 8 景
   单起点 14.895% → 多起点 15.193%，`base` 起点 0/8 被选中。train loss 最小的盆地
   不对应最小 MAPE，与宽度轴系统偏置一致；额外预算 5 次 fit/景已如实登记。
6. **首个真实数据 Baseline（Level-V）**：CV-Bench 固定 20 题子集，
   Qwen3-VL-4B-Instruct accuracy 0.700 vs 随机 0.4225；2D/Count 最弱 0.400。
   19/20 答案解析成功、无调用错误。**n=20，不构成论文成绩，也不得与 Level-M MAPE 混排。**
7. **C-reassoc 是部分修复，H3 未获支持**：注入 1 处交换后 C 60.14%→50.28%
   （改善 9.86 pp，CI 30.28–72.80% 与 C 重叠）；3 景改善、1 景恶化 −66.21 pp、
   2 景漏修、1 景选错 guard 视图。等预算 11.88 vs 12.67 次动作/景；
   无错误 val/test 上接受率 0.0（无误修）。详见 `REVIEW/C_feedback/INDEX.md`。
8. **B 线 conformal 校准是负结果**：val 定分位数、test 独立评估，
   目标 90% 覆盖实测 94.55–98.21%（过度覆盖）；弃权率 22.22–23.61%，
   但可辨识轴 MAPE 14.67% 与弃权轴 14.78% 几乎相同 → **弃权未带来
   selective-risk 收益**。W 轴分位数 75.5% 使区间近乎无信息。
   样本 6/8 景，不得外推。详见 `docs/BASELINE_REGISTRY.md` §2.1。

## 用户检查点（需用户判断，最多 3 项）

1. **数据授权**：ARKitScenes 3DOD 条款同意、3D-FRONT/FUTURE、Structured3D 申请
   —— 这是 Level-M 真实数据主表的唯一前置，Agent 无法代办。
2. **资源预算**：是否启动其余约 185 GB 主干权重队列与 GPU 正式实验（当前只有
   Qwen3-VL-4B-Instruct 完成零样本验收；LoRA/SFT/RL 未执行）。
3. **机制确认**：C 线复合重关联取消 log-size 信赖域、改由独立 guard 门控，
   属于本轮数学/协议变化，请确认是否接受该设计再进入正式实验。

## 门禁

`S6 正式实验与论文` 未开始。前置：S2 数据授权、S3 权重、S5 机制验证均未完成前，
不生成任何排行榜或论文结论。
