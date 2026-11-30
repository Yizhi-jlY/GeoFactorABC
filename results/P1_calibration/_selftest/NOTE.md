# 仅脚本自检，不是实验结果

此目录由 `scripts/run_calibration.py --calibration <val> --evaluation <val>` 生成，
**校准集与评估集是同一份**，用于验证逐轴 `identifiable` 对齐与区间计算逻辑。
因此这里的 `empirical_coverage`（A 1.0 / C 0.96875）是同集自检值，**不得引用**。

权威结果在同目录上级 `results/P1_calibration/calibration.json`：
calibration = val 6 景，evaluation = test 8 景（独立 split-conformal）。
