# C｜离散连续几何反馈 · 实例重关联（2026-11-30 第三轮）

状态：**代码完成并有对照实验证据；结论为「部分修复、不显著」**。本页是 C 线唯一权威结论。
正式实验未执行，以下数值均为受控合成集上的诊断实验，**不构成论文成绩**。

## 00 · 结论先行

`inject_swap` 在**一个视图**内交换两个 track 的全部观测（轮廓 + 反投影点），
旧的逐因子 `alternatives` 无法撤销成对交换，导致 A/B/C 全部崩溃。本轮新增的
**原子整视图重关联**（`C-reassoc`）在注入 1 处交换的 8 场景上把
C 从 **60.14%** 降到 **50.28%**（改善 9.86 pp，A 为 82.05%）。
但这是**部分修复**：3 个场景大幅改善、1 个场景严重恶化、2 个漏修、1 个选错视图；
bootstrap 95% CI 为 **30.28% – 72.80%**，与 C 的 CI 重叠，**H3 未获统计支持**。

## 02 · 机制与公式（本轮数学变化，需用户确认）

设 `p.factors` 中每个因子带 `(view, object, kind)`。一次 `inject_swap` 产生
`{(v,a)→b, (v,b)→a}` 的成对错误。新编辑空间定义**复合选择**：

```
C(v,a,b) = { fid -> {"object": b}  for fid in F(v,a) }
         ∪ { fid -> {"object": a}  for fid in F(v,b) }
F(v,o)   = { f : f.view=v, f.object=o, f.kind ∈ {silhouette,points,pixel,line} }
```

物体级先验（`size_prior`/`floor`）与平面图因子**不重绑定**：物体参数本身是对的，
错的只是图像观测的归属。接受判据沿用独立 guard：

```
accept = loss_fit(x̂, C) < loss_fit(x, ∅) - ε
     AND loss_guard(x̂)  < loss_guard(x)  - ε
```

**与原 `repair` 的三点差异**（全部记入 `feedback_trace` 供审计）：

1. 一个动作 = 一个视图的成对重绑定，而不是单个因子的 `object` 翻转。
2. **取消 log-size 信赖域**（`max_log_size_jump`）：真正的交换修复必然把尺寸估计
   从远处错误盆地拉回，信赖域会拒绝全部真实修复。独立 guard 损失是唯一保护。
   每个动作的 `train_before/guard_before/train_after/guard_after/max_log_size_jump` 均记录。
3. 一次性枚举全部可行动作、取 train loss 最小的被接受者，不做多轮迭代。

预算：`history` 每行 = 一次 `fit`；实测 `C-reassoc` 平均 **11.88 次动作/场景**，
原 `C` 枚举 **12.67 次/场景**，两者同 `configs/p1_cover.json` 上限，属**等预算对照**。

## 03 · 配置与复现

| 项 | 值 |
|---|---|
| 配置 | `configs/p1_cover.json`（seed 42，`silhouette_mode=cover`，`max_nfev=400`） |
| 无错误集 | `_ds_cover_full`（train 10 / val 6 / test 8） |
| 注入集 | `python scripts/build_dataset.py --config configs/p1_cover.json --out _ds_swap_cover --train 10 --val 6 --test 8 --swap-errors 1` |
| 命令 | `python scripts/run_benchmark.py --config configs/p1_cover.json --dataset _ds_swap_cover --methods depth_box,category_prior,A,B,C,C-reassoc --out _bench_swap_cover` |
| 代码 | `geofactor/feedback.py`（`reassociation_actions` / `repair_reassoc`）、`geofactor/run.py`（`C-reassoc`） |
| 单测 | `tests/test_reassoc.py` 3 项：复合动作精确撤销交换、不触碰物体级先验、guard 独立且记录完整 |

## 06 · 结果表

### 无交换错误（cover 配置，n=8）

| method | MAPE | length | width | height | within10 |
|---|---:|---:|---:|---:|---:|
| depth_box | 15.37 | 14.23 | 20.42 | 11.45 | 47.22 |
| category_prior | 12.23 | 12.51 | 11.03 | 13.16 | 47.22 |
| A | 14.92 | 13.83 | 19.39 | 11.52 | 52.78 |
| B | 14.70 | 13.51 | 19.16 | 11.43 | 54.17 |
| C | 15.28 | 14.03 | 19.44 | 12.38 | 51.39 |

val（6 景，无错误）上 `C-reassoc` 接受率 **0.0**、MAPE 14.67% 与 B **完全相同**
→ **无误修**；原 C 在同数据上退到 17.86%（单因子枚举会做噪声改动）。

### 注入 1 处跨视图实例交换（n=8）

| method | MAPE | length | width | height | within10 | 平均动作数 | 接受率 |
|---|---:|---:|---:|---:|---:|---:|---:|
| depth_box | 15.37 | 14.23 | 20.42 | 11.45 | 47.22 | - | - |
| category_prior | 12.23 | 12.51 | 11.03 | 13.16 | 47.22 | - | - |
| A | 82.05 | 97.85 | 116.59 | 31.73 | 29.17 | 0 | - |
| B | 64.94 | 108.16 | 60.54 | 26.11 | 29.17 | 0 | - |
| C | 60.14 | 90.49 | 60.26 | 29.68 | 29.17 | 12.67 | - |
| **C-reassoc** | **50.28** | 95.43 | 40.57 | **14.85** | **38.89** | **11.88** | **0.75** |

`C-reassoc` 的 bootstrap 95% CI（MAPE）= 30.28% – 72.80%，样本量 8。

### 逐场景归因（诊断，不外推）

| seed | 错误视图 | A | B | C | C-reassoc | 接受 | 选中动作 | Δ(C→C-re) |
|---:|---|---:|---:|---:|---:|:---:|---|---:|
| 1200 | v1 | 83.13 | 48.76 | 48.76 | 48.76 | 否 | — | 0.00 |
| 1201 | v0 | 91.39 | 91.48 | 91.48 | **19.17** | 是 | v0 t0↔t1 | **+72.31** |
| 1202 | v0 | 49.67 | 45.43 | 45.43 | **111.64** | 是 | v0 t0↔t1 | **−66.21** |
| 1203 | v0 | 67.13 | 67.58 | 67.04 | 63.73 | 是 | v0 t1↔t2 | +3.31 |
| 1204 | v0 | 103.89 | 87.96 | 88.04 | **26.09** | 是 | v0 t0↔t1 | **+61.95** |
| 1205 | v1 | 27.54 | 28.78 | 28.78 | 28.78 | 否 | — | 0.00 |
| 1206 | v0 | 101.36 | 17.14 | 17.14 | 18.21 | 是 | v0 t1↔t2 | −1.08 |
| 1207 | v0 | 132.34 | 132.36 | 94.48 | 85.89 | 是 | **v2（guard 视图，选错）** | +8.59 |

**三类失败（可证伪的下一步）**：

1. **漏修**：1200 / 1205 的交换落在 `v1`（第二个 candidate 视图），guard 门控拒绝了全部
   动作 —— 说明单个 guard 损失不足以区分这两个视图的绑定错误。
2. **误修/恶化**：1202 从 45.43% 恶化到 111.64%（−66.21 pp）。train loss 下降但
   尺寸真值变差，与 A 线多起点负结果一致：**loss 与 MAPE 不对齐**。
3. **选错视图**：1207 接受的是 `v2`（guard 视图）动作，而真实错误在 `v0`；
   guard 因子绑定固定，但 `x̂` 变化仍会改变 guard loss，独立性只是部分成立。

净改善主要由 1201/1204 两景驱动，去掉任一景后结论都会反转。**不得宣称 H3 被支持。**

## 07 · 证据路径

- 事实表：`_bench_cover/table.md`、`_bench_swap_cover/table.md`；
  逐场景原始输出：`_bench_swap_cover/summary.json`（含 `reassoc_meta.chosen` 与逐动作 history）。
- 代码：`geofactor/feedback.py`、`geofactor/run.py`、`scripts/run_benchmark.py`。
- 契约测试：`tests/test_reassoc.py`；AB CD 仓经 `sync_shared.py` 同源。
- 历史负结果（`--swap-errors 2`，旧配置）：`results/P1_synthetic/table_swap.md`
  （A 175.71 / B 180.15 / C 188.65），**保留不删除**。

## 01 · 需要用户判断

1. 是否接受「取消 log-size 信赖域、改由独立 guard 门控」这一协议变化。
2. 是否要求把 guard 扩展为多视图/多假设，以处理漏修与选错视图（会改变编辑空间定义，需新消融）。
3. 在真实数据授权前，是否继续在合成集上扩大样本量以收窄 CI。
