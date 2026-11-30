# A｜几何逆问题

状态：READY_FOR_REVIEW（Agent 自行检查；不需要用户逐项批准）；研究方案与 CPU P0 已交付，正式实验未执行。

## 证据
- [docs/01_A_几何重建.md](../../docs/01_A_几何重建.md)
- [geofactor/geometry.py](../../geofactor/geometry.py)
- [geofactor/problem.py](../../geofactor/problem.py)
- [geofactor/solve.py](../../geofactor/solve.py)
- [geofactor/assemble.py](../../geofactor/assemble.py)
- [results/P0_synthetic/run.json](../../results/P0_synthetic/run.json)

## 未完成/限制
- 真实相机/户型/实例自动初始化未完成
- 权重未运行；合成非准确率证明

## 第三轮 · 观测模型偏置与多起点（2026-11-30）

1. **cover 单向轮廓残差（已完成）**：分割掩膜偏保守，双侧 signed distance 会把盒子
   系统性内缩；改为 `r=max(r,0)`（`configs/p1_cover.json` 的 `silhouette_mode=cover`）。
   全量 n=8：A 18.83→**14.92%**、B 19.09→**14.70%**、C 20.93→**15.28%**，
   width 26.52→19.16%；仍劣于 `category_prior` 12.23% 与 `depth_box` 15.37%，
   **负结果保留**。证据 `_bench_cover/table.md`。
2. **多起点初始化（已完成，负结果）**：`scripts/run_multistart.py` 固定 5 个确定性起点
   （`base`、`yaw±0.15`、`log-size±0.10`），按 **train loss** 选择（绝不使用 GT）。
   test 8 景：单起点 14.895% → 多起点 **15.193%**（+0.30 pp）；`base` 起点 0/8 被选中
   （yaw+ 4、yaw- 1、size+ 1、size- 2）。说明 train loss 最小的收敛盆地不对应最小
   MAPE，与宽度轴残差系统偏置一致，多起点无法缓解。
   证据 `results/P1_multistart/multistart.json`；额外预算 5 次 fit/景，不宣称等预算。

**结论**：本轮 A 线交付的是可复现的偏置定位与诚实的负结果，不是方法有效性证明。
真实相机/户型/实例自动初始化、外部权重仍未完成。