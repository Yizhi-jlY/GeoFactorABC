# B｜观测信息和 Qwen

状态：READY_FOR_REVIEW（Agent 自行检查；不需要用户逐项批准）；研究方案与 CPU P0 已交付，正式实验未执行。

## 证据
- [docs/02_B_可观测性.md](../../docs/02_B_可观测性.md)
- [geofactor/evidence.py](../../geofactor/evidence.py)
- [geofactor/providers/qwen.py](../../geofactor/providers/qwen.py)
- [scripts/train_qwen_sft.py](../../scripts/train_qwen_sft.py)
- [geofactor/reward.py](../../geofactor/reward.py)
- [results/P0_synthetic/run.json](../../results/P0_synthetic/run.json)

## 未完成/限制
- lf2 的四场景 Qwen 零样本推理已归档，完整标签通过 3/4。 [P1 GPU 实测](../P1_pipeline/INDEX.md)
- Qwen 训练仍待执行
- 候选校准、GRPO及公开评测未完成 → **更正：split-conformal 校准本轮已完成（负结果）**；GRPO / 公开评测仍未完成

## 第三轮 · split-conformal 校准实测（2026-11-30，负结果）

权威产物：`results/P1_calibration/calibration.json` / `table.md`；唯一入口
`scripts/run_calibration.py`。协议：val 6 景按轴绝对相对误差取 `alpha=0.1`
分位数（目标 90% 覆盖），test 8 景**独立**评估；仅对
`uncertainty.identifiable=True` 的轴给有限区间，否则弃权。
`results/P1_calibration/_selftest/` 是同集脚本自检，**不是结果，不得引用**。

| method | 目标覆盖 | 实测 | gap | 弃权率 | MAPE 可辨识轴 | MAPE 弃权轴 | L/W/H 分位数 | 区间数 |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| A | 90 | 94.64 | 4.64 | 22.22 | 14.67 | 15.78 | 33.3/75.5/52.9 | 56/72 |
| B | 90 | 94.55 | 4.55 | 23.61 | 14.67 | 14.78 | 33.3/75.5/52.7 | 55/72 |
| C | 90 | 98.21 | 8.21 | 22.22 | 15.19 | 15.60 | **136.6**/75.5/52.7 | 56/72 |
| C-reassoc | 90 | 94.55 | 4.55 | 23.61 | 14.67 | 14.79 | 33.3/75.5/52.7 | 55/72 |

**观察**：全部方法过度覆盖（区间保守）；W 轴分位数 75.5% 使区间近乎无信息；
C 的 L 轴 136.6% > 1（下界为负）说明其退化使分位数失效。
**关键负结果**：可辨识轴 MAPE（14.67–15.19%）与弃权轴（14.78–15.78%）几乎相同，
**按 `identifiable` 弃权没有带来 selective-risk 收益**。

**机制解释（待验证猜想，非结论）**：局部线性化秩判据抓的是"数学不可辨识方向"，
而本合成集主误差来自宽度轴单侧观测的残差系统偏置，两者不是同一回事。
样本 6/8 景、合成域，不得外推；H2 未获支持。
完整数值与逐轴记录见 `calibration.json` 的 `rows`。
