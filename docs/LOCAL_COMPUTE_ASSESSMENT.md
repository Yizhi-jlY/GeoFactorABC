# 本地主机算力可行性评估（2026-12-01 实测）

> 目的：回答「外部 baseline / 训练能否放到当前本地 Windows 主机运行」。
> 结论基于本机实机探测 + 三个官方仓库 README 原文核实，不含推测性能数字。

## 1. 本机实测配置

| 项 | 实测值 |
|---|---|
| OS | Windows 11 专业版，10.0.26300，64 位 |
| CPU | AMD Ryzen 7 8745HS，8 核 / 16 线程 |
| GPU | **AMD Radeon 780M（RDNA3 核显 / APU，共享系统内存）**；另有 GameViewer / spacedesk / Microsoft Remote Display 三个虚拟显示适配器 |
| NVIDIA 硬件 | **无任何 NVIDIA 设备**（PnP 全量检索无匹配；`C:\Program Files\NVIDIA Corporation`、`nvml.dll`、`nvcuda.dll` 均不存在；`nvidia-smi` 不在 PATH） |
| CUDA | 无 `nvcc`、无 CUDA Toolkit |
| 容器 / 子系统 | Docker 无；`wsl.exe` 存在但被安全策略禁止启动，且宿主无 NVIDIA GPU 可透传 |
| 内存 | 27.75 GB 总，**实测可用仅 3.51 GB**（Chrome / ChatGPT / WorkBuddy / 内存压缩占用为主；Top 进程合计未占满，属多进程碎片化占用） |
| 磁盘 | C: 952.8 GB，空闲 **624 GB**（充足） |
| Python | 3.13.14 |
| 已装关键包 | 仅 `cv2 5.1.0`；**torch / torchvision / transformers / accelerate / bitsandbytes / vllm / onnxruntime / open3d / trimesh 全部未安装** |
| 本地权重 | 无任何 `.safetensors` / `.bin` / `.gguf` / `.pth`；HF 缓存为空（模型全在 `lf2`） |

## 2. 逐模型判定矩阵

| 模型 / 任务 | 官方要求（README 原文核实） | 本机缺口 | 判定 |
|---|---|---|---|
| **Qwen3-VL-4B / Qwen3.5-4B 推理** | PyTorch + CUDA；BF16 权重约 8–9 GB 显存 | 无 NVIDIA GPU；无 torch/transformers；可用内存 3.51 GB | ❌ **不可行**，继续放 `lf2`（此前 CV-Bench / MindCube / ARKit Qwen baseline 均在 lf2 GPU 4/5 上完成） |
| **WildDet3D 官方推理** | `torch==2.5.1 + cu121` 锁版本；**必须从源码编译 `vis4d_cuda_ops`**；SAM3 ViT + LingBot-Depth DINOv2 ViT-L/14 共 **~1.2B 参数 / 4.7 GB ckpt**；推理代码全程 `.cuda()`；官方加速基准为 H100 80GB | 无 CUDA → 自定义 CUDA 算子无法编译；框架未装；内存不足 | ❌ **不可行**，必须 `lf2` |
| **Boxer 官方推理** | `torch>=2.0` + OWLv2 / DINOv3 / BoxerNet 三个 ckpt；官方仅在 **macOS(MPS) 与 Fedora(CUDA)** 测试；FAQ 明确「Windows 未测试，但核心模型应该能跑」；提供 `--force_cpu` 开关 | 唯一存在 CPU 通道，但三模型同时加载远超 3.51 GB；torch 未装；Windows 未验证；输入还需内参 + 重力方向（序列另需 6DoF 位姿） | ⚠️ 理论可装 CPU 版，**实际不可用，且不构成可信的官方基准复现环境** |
| **CuTR / Cubify Anything 官方推理** | torch 2.x；`demo.py` 官方支持 `--device cpu`（MPS/CUDA 为首选）；`cutr_rgbd.pth` / `cutr_rgb.pth` 两版权重 | 同 Boxer：torch 未装、内存不足、Windows 未测；另需 CA-1M WebDataset | ⚠️ CPU 路径存在但不实用；建议 `lf2` |
| **Qwen 4B 级训练 / LoRA** | 至少 16–24 GB 显存（或等价统一内存） | 无 GPU，可用内存 3.51 GB | ❌ **完全不可行**，必须 `lf2` |
| **A/B/C 因子图求解、GeoUtility 边际效用、Oracle 上限诊断** | `scipy.least_squares`，纯 CPU | 无缺口（此前真实 chair 场景 ABC 端到端即在本机跑通） | ✅ **完全可行**，本地是主战场 |
| **数据接入 / GT 审计 / 论文精读 / 可视化 / 看板** | cv2 已装，磁盘 624 GB 空闲 | 无缺口 | ✅ **完全可行** |
| **CA-1M 小规模子集下载** | `data/train.txt` / `data/val.txt` 链接 + curl；WebDataset 每 capture 一个 tar；支持 `--video-ids` 只下单个视频 | 磁盘充足；需联网 | ✅ 可行（许可约束见 §4） |

### 为什么 AMD 780M 不能作为替代加速路径（诚实说明）

- ROCm / HIP SDK 在 Windows 上**不支持 Radeon 780M 这类 APU 核显（gfx1103）**；PyTorch ROCm 官方 wheel 亦不覆盖该架构。Linux 下也需 `HSA_OVERRIDE_GFX_VERSION` 类 hack，且不在官方支持矩阵。
- `torch-directml` 已停止活跃维护，算子覆盖不足以承载 VLM 多模态与 3D 检测栈；**对自定义 CUDA 算子（WildDet3D 的 vis4d ops）无任何替代**。
- ONNX Runtime DirectML / llama.cpp Vulkan 可跑量化 LLM，但 4B 级 VLM 的视觉编码器 + KV cache + 运行时开销在 3.51 GB 可用内存下不成立，且速度无法支撑 2638 题级评测。

## 3. 建议的节点分工（延续既有工作流，不改动实验协议）

| 节点 | 承担 |
|---|---|
| **本地 Windows 主机** | 纯 CPU 几何求解器、GeoUtility 证据效用学习、Oracle 上限实验与消融、数据契约/GT 审计、CA-1M 子集下载与许可核查、论文研读、可视化、看板汇总、两仓登记同步 |
| **`lf2`（RTX4090）** | 全部官方 baseline 推理（WildDet3D / Boxer / CuTR）、Qwen3-VL / Qwen3.5 推理与训练、需要 GPU 的批量评测 |

即：用户任务清单中 **第二、三、六项（GeoUtility / Oracle / 创新性核查）可完全本地推进**；**第一、四、五项（官方 baseline / 更强初值 / 训练）必须依赖 lf2**。不得把本地 CPU 结果当作与 lf2 GPU baseline 同协议的对比。

## 4. 顺带核实：CA-1M 许可与训练测试独立性（来自 CuTR 官方 README）

- **数据许可**：CA-1M / CA-VQA 为 **CC-BY-NC-ND 4.0**。`ND`（NoDerivatives）意味着**不得对外分发派生/改编版本**——内部实验可用，但再分发我们生成的派生标注产物受限，需在论文中说明。
- **模型许可**：CuTR 权重受 **Apple ML Research Model Terms of Use** 约束（与数据许可不同，需分别核查）。
- **下载方式**：`data/train.txt`、`data/val.txt` 内为逐文件链接；WebDataset tar 每 capture 一个（`ca1m-[split]-XXXXXXX.tar`）；`--video-ids` 可只下单个视频；Boxer 仓库另有 `scripts/download_ca1m_sample.py` 可拉 `ca1m-val-42898570` 单序列。**满足「先下载小规模子集」要求**。
- **⚠️ 独立性风险（必须核查）**：官方原文写明 CA-1M 与 ARKitScenes **「generally share the same underlying captures」**，CA-1M 只保留成功配准到激光扫描仪的采集。我们已有的 10 个 ARKitScenes 场景（`40753679/86`、`40776203/04`、`40777060/63/65/69/73/79`）**可能与 CA-1M train/val 重叠**。若用 CA-1M 训练、ARKitScenes 评测而不做 video_id 碰撞检查，将构成数据泄漏。
  → **下一步必做**：拉取 `data/train.txt` / `data/val.txt`，与本地 10 个 video_id 做集合碰撞；重叠场景从训练或评测中剔除，并在登记中记录。
- 官方 train/val split 文件明确存在（train.txt / val.txt 分离），CA-VQA 另有按任务划分的 train 文件与独立 val。

## 5. 本评估未覆盖 / 待办

- 8 篇论文中除 WildDet3D / Boxer / CuTR 外，其余（Seeing Is Not Measuring、GR3D、See and Detect、Chain of Spatial Thoughts、Qwen-3D）的开源状态与代码依赖尚未逐篇核实，暂不对其本地可行性下结论。
- 未实测 CPU 推理的实际吞吐（因框架未安装，且内存约束已足以判定不可用）。
- 释放内存（关闭 Chrome / ChatGPT 等）后可释放至 ~15–20 GB，但仍不足以改变 §2 的判定（缺的是 CUDA 与自定义算子，不只是内存）。
