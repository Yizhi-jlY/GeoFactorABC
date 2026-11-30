# AI_HANDOFF（2026-11-30）
课题 GeoFactorABC，用户决定 A/B/C 均开展且自行检查。本轮工作流 v2.2 的项目级 INDEX 在 REVIEW/00_project/INDEX.md。新 Agent 应先读 README、AGENTS.md、docs/00/01/02/03/04/05/06/07，运行 P0；当前可执行 NumPy/SciPy 核心已经验证。Qwen/SAM 与真实数据未验证，不能报训练完成。
## 立即任务
P0-GPU：独立安装 checkpoint 对应环境，确认模型图像尺寸/processor/输出坐标、实际 vision template assistant tokens、GPU memory，跑一次推理和两步 LoRA、记录日志。数据：ARKitScenes、3D-FRONT 选择有真值场景，做公开 split 与标注，不将房源弱标签视为真实尺寸。A：实现自动相机/plan/遮挡/association，逐个 residual 单测。B：训练正负 evidence，建立校准、info selection。C：生成多备选错误库，独立 guard 和测试，接 Qwen proposer/overlay；必须有 deterministic controls。之后忠实复现、统一 benchmark、P1/P2 逐步运行。任务具体接口在 06，baseline 优先级及原文在 04。
## 状态
已确认：问题、工作流、素材计数、P0 测试结果。未确认：论文部分原文 full tables/weights SHA、真实 pitch/yaw/尺度/标注、model execution/训练、正式公平比较/结果。待补齐的字段按 NOT_REPORTED/UNKNOWN 记。用户本轮要求生成框架，不要求正式重训、不发送业务照片。
