# AI_HANDOFF（2026-11-30）

## 当前状态 · lf2 GPU 验收

- Qwen3-VL-4B-Instruct 已在 lf2 的 3 号 RTX 4090 上以 BF16 运行，固定 revision 为 `ebb281ec70b05090aa6165b016eac8ec08e71b17`。虚拟环境、权重和合成数据都在 `~/local/geofactor`，完整运行目录为 `~/local/geofactor/runs/20261130-qwen3vl`。 [部署与复跑](../deploy/README.md)
- 单图 1.66 秒，B 标签 smoke 9.69 秒、10/10 候选通过严格校验，峰值分配显存 8.56 GiB。 [Smoke 报告](../results/P1_qwen_lf2/smoke/report.json)
- 四场景 B 的 JSON 可解析率为 4/4，完整标签通过率为 3/4。三个可配对场景的尺寸 MAPE 从 20.997% 降至 19.992%。seed 1203 漏标，另外两景排除了全部候选因子。 [P1 记录](../REVIEW/P1_pipeline/INDEX.md)
- 27 项 CPU 单测已在本地和 lf2 复跑。模型验证范围为零样本推理，LoRA、真实公开数据评测与平面图读数实验仍待执行。 [CPU 记录](../results/P1_qwen_lf2/env/cpu-audit.json)

## 项目入口

课题 GeoFactorABC，用户决定 A/B/C 均开展且自行检查。本轮工作流 v2.2 的项目级 INDEX 在 REVIEW/00_project/INDEX.md。新 Agent 应先读 README、AGENTS.md、docs/00/01/02/03/04/05/06/07，然后运行 P0。NumPy/SciPy 核心已经验证，SAM 与真实数据仍待验证。
## 立即任务
已完成 checkpoint 推理和图像处理器检查。训练阶段还需验证 assistant token 掩码及两步 LoRA。数据工作包括在 ARKitScenes、3D-FRONT 选择有真值的公开 split，随后推进 A 的相机与户型输入、B 的标签校准和 C 的独立 guard 对照。接口见 06，基线与原文见 04。
## 状态
已确认的问题、工作流、素材计数和 P0 测试结果在项目级 REVIEW 中。部分外部论文原表及权重、真实相机参数、尺量与标注、模型训练和正式比较仍待验证。待补齐字段按 NOT_REPORTED/UNKNOWN 记。

---

# 第二轮接续（2026-11-30 晚）

## 本轮完成
1. 端到端管线落地：`render.py`（z-buffer、近平面裁剪、K 随分辨率缩放）、`world.py`（可见性约束采样）、
   `perception.py`（反投影→有向盒→轮廓 IoU 粗搜索）、`silhouette.py`、`associate.py`（跟踪/平面 RANSAC/角点配对）、
   `plan.py`（户型渲染+解析+尺度来源）、`compile_factors.py`、`scene_builder.py`、`calibrate.py`、`benchmark/`。
2. 测试 9 → 23 全通过；P0 数值与 `results/P0_synthetic/run.json` 完全一致（可复现）。
3. P1 受控合成集 24 场景（10/6/8），结果见 `REVIEW/P1_pipeline/INDEX.md`：A 18.8%、B 19.1%、C 20.9%，
   未超过 depth_box 15.4% 与 category_prior 12.2% → **负结果**，已定位到深度轴不可辨识等问题。
4. 部署：`deploy/setup_server.sh`、`deploy/run_on_server.sh`、systemd 单元；已同步至服务器 `~/Desktop/GeoFactorABC`，看板 :8765 可用。
5. Qwen：`providers/qwen.py` 重写（严格 JSON 抽取、重试、调用日志、MockVL 仅测试）、`providers/plan_reader.py`、
   `scripts/run_qwen_evidence.py`、`scripts/build_sft_data.py`、`scripts/train_qwen_sft.py` 重写（梯度累积/显存记录）。
6. GitHub：https://github.com/Yizhi-jlY/GeoFactorABC （CI 模板在 `deploy/ci/ci.yml`，需带 workflow scope 的 token 才能启用）。

## 未完成
- GPU：LoRA 和正式训练仍待执行。已完成的推理验收见本文开头。
- 真实公开数据（ARKitScenes/3D-FRONT）解析与评测；`data/` 目录尚未落地。
- test split 未注入关联错误，C 无可修目标。
- D 线属 ABCD 仓。

---

# 第三轮接续（2026-11-30 晚，Agent 自主推进）

## 本轮完成（均有可复查证据）

1. **状态纠正**：Qwen3-VL-4B-Instruct 权重 8.9 GB 已完整落盘并完成 lf2 GPU 零样本验收
   （此前登记"下载中"已过期）；CV-Bench 的 141 MB 只是 `.incomplete` 缓存，
   本轮补齐 `test_2d/3d.parquet` 共 405 MB，并解包全部 2638 张图。
2. **C 线能力缺口修复**：`feedback.reassociation_actions` / `repair_reassoc` 实现
   原子整视图实例重关联，由独立 guard 损失门控；`run.py` 新增 `C-reassoc`；
   `run_benchmark.py` 记录 `feedback_actions`、接受率与逐轴 `identifiable`。
   `tests/test_reassoc.py` 3 项通过（复合动作精确撤销成对交换、不触碰物体级先验、guard 独立）。
3. **cover 全量复跑**（n=8）：A 14.92% / B 14.70% / C 15.28%，仍劣于
   category_prior 12.23%（`_bench_cover/table.md`），负结果保留。
4. **A 多起点（负结果）**：固定 5 起点按 train loss 选择（不含 GT），
   单起点 14.895% → 多起点 15.193%，`base` 0/8 被选中
   （`results/P1_multistart/multistart.json`）。train loss 最小盆地 ≠ 最小 MAPE。
5. **真实数据统一基准（Level-M / Level-V 分层）**：`geofactor/data/cvbench.py`
   契约 `cvbench-1.0`、`scripts/run_cvbench_eval.py` 唯一入口、
   `results/S4_cvbench/dataset_audit.json`（2638 题、任务分布、文件 SHA-256）。
   核实 `target_size` 在 805/2638 条上是**像素面积**而非米制真值。
   **首个真实数据 Baseline**：CV-Bench 固定 20 题子集，lf2 GPU 5 上
   Qwen3-VL-4B-Instruct accuracy **0.700**（随机 0.4225，18.4 s，19/20 解析成功），
   结果拉回 `results/S4_cvbench/qwen3vl_4b/`。
6. **阻塞项核实**：MapAnything=`facebookresearch/map-anything`（Apache-2.0 代码）、
   SceneAligner=`Cornell-VAILab/SceneAligner`（MIT）、G²VLM=`InternRobotics/G2VLM`
   （Apache-2.0）；ReVSI/SpatialScore 的正确 HF 候选 id；VSI-Bench/MindCube/PointArena id。
   详见 `docs/BASELINE_REGISTRY.md`。
7. **交付**：`REVIEW/INDEX.md` 唯一入口、`REVIEW/S4_real_data/INDEX.md`、
   `docs/07_实验矩阵.md` 当前矩阵、`docs/BASELINE_REGISTRY.md` 复核；
   两仓 `sync_shared.py` 扩展并 `--check` 一致；ABC 38 项 / ABCD 45 项单测全通过；
   看板 8765/8766 = 200。

8. **C 线对照实验完成（部分修复、不显著）**：注入 1 处交换 n=8，
   A 82.05 / B 64.94 / C 60.14 / **C-reassoc 50.28%**（CI 30.28–72.80%）；
   无错误 val 接受率 0.0（无误修），等预算 11.88 vs 12.67 次动作/景。
   逐场景归因（3 景改善、1 景恶化 −66.21 pp、2 景漏修、1 景选错视图）见
   `REVIEW/C_feedback/INDEX.md`。**H3 未获支持**，不得宣称 C 线有效。

9. **cover v2 全量重跑完成**：test 8 景 A 14.92 / B 14.70 / C 15.28 /
   C-reassoc 14.70（与 B 一致，无错误不误修）；含逐轴 `identifiable` 标记，
   供 B 线校准评估。
10. **B 线 split-conformal 校准完成（负结果）**：val 6 校准 / test 8 独立评估，
    目标 90% 覆盖实测 94.55–98.21%（过度覆盖），弃权率 22.22–23.61%，
    可辨识轴 MAPE 14.67% ≈ 弃权轴 14.78% → **弃权无 selective-risk 收益**。
    `results/P1_calibration/calibration.json`；`_selftest/` 仅为脚本自检，不引用。

## 未完成 / 阻塞（不得标为完成）
- Level-M 真实数据：ARKitScenes 3DOD 条款同意、3D-FRONT/FUTURE、Structured3D 申请。
- 其余约 185 GB 主干权重、SAM3/VGGT/MASt3R/MapAnything 等权重与运行。
- LoRA/SFT/RL、真实照片评测、Qwen-Image 许可（`other`）审阅。
- **S6 正式实验与论文：未开始。**

## 数学/协议变化（需用户确认后才进入正式实验）

1. `C-reassoc` 取消 log-size 信赖域上限，改由**独立 guard 损失**作为唯一接受保护；
   理由：真正的交换修复必然大幅移动尺寸估计，信赖域会拒绝全部真实修复。
   每个动作的 train/guard 损失与跳变都记入 `feedback_trace` 供审计。
2. Level-M（MAPE，米）与 Level-V（VQA accuracy）**分层且禁止混排**。

## 验证命令

```bash
python -m unittest discover -s tests -v
python scripts/run_benchmark.py --config configs/p1_cover.json --dataset <ds> --out <out>
python scripts/run_calibration.py --calibration <val/summary.json> --evaluation <test/summary.json> --out <out>
python scripts/run_multistart.py --dataset <ds> --out <out>
python scripts/run_cvbench_eval.py --data-root /tmp/data/CV-Bench --out <out> --mock
```
