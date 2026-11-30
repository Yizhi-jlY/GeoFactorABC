# AI_HANDOFF（2026-11-30）
课题 GeoFactorABC，用户决定 A/B/C 均开展且自行检查。本轮工作流 v2.2 的项目级 INDEX 在 REVIEW/00_project/INDEX.md。新 Agent 应先读 README、AGENTS.md、docs/00/01/02/03/04/05/06/07，运行 P0；当前可执行 NumPy/SciPy 核心已经验证。Qwen/SAM 与真实数据未验证，不能报训练完成。
## 立即任务
P0-GPU：独立安装 checkpoint 对应环境，确认模型图像尺寸/processor/输出坐标、实际 vision template assistant tokens、GPU memory，跑一次推理和两步 LoRA、记录日志。数据：ARKitScenes、3D-FRONT 选择有真值场景，做公开 split 与标注，不将房源弱标签视为真实尺寸。A：实现自动相机/plan/遮挡/association，逐个 residual 单测。B：训练正负 evidence，建立校准、info selection。C：生成多备选错误库，独立 guard 和测试，接 Qwen proposer/overlay；必须有 deterministic controls。之后忠实复现、统一 benchmark、P1/P2 逐步运行。任务具体接口在 06，baseline 优先级及原文在 04。
## 状态
已确认：问题、工作流、素材计数、P0 测试结果。未确认：论文部分原文 full tables/weights SHA、真实 pitch/yaw/尺度/标注、model execution/训练、正式公平比较/结果。待补齐的字段按 NOT_REPORTED/UNKNOWN 记。用户本轮要求生成框架，不要求正式重训、不发送业务照片。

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
- GPU：torch/transformers 安装、Qwen 权重下载与真实推理（服务器下载进行中，见 `~/gf_install.log`）。
- 真实公开数据（ARKitScenes/3D-FRONT）解析与评测；`data/` 目录尚未落地。
- test split 未注入关联错误，C 无可修目标。
- D 线属 ABCD 仓。
