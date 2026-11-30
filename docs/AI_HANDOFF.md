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
