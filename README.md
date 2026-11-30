# GeoFactor-ABC｜Qwen 与可观测性驱动的三维度量重建

从稀疏、无姿态的室内照片（可选户型图）恢复**度量的物体中心、长宽高、朝向与可信区间**。
三条线共享同一个逆问题，而不是三个孤立项目：

- **A｜几何重建**：cuboid/墙面参数化 + 鲁棒最小二乘，相机位姿、户型相似变换与物体参数联合估计。
- **B｜可观测性**：Qwen-VL 编译语义与可见性证据；以**目标轴 Schur 信息**在预算内选择证据，并区分"可靠"与"有信息"。
- **C｜闭环校正**：几何残差 → Qwen 读叠图提议有限离散编辑（关联/尺度）→ 优化器重估 → **独立 guard** 验收。

研究主张是可证伪的：没有提升就收窄结论，不强制 SOTA。当前状态见 [REVIEW/P1_pipeline](REVIEW/P1_pipeline/INDEX.md)（P1 合成试验为**中性/负结果**）。

## 快速开始（CPU，无需模型权重）

```bash
python -m pip install -e .
python -m unittest discover -s tests -v      # 23 tests
python -m geofactor.run --method all --out results/p0_my_run
python REVIEW/_project_dashboard/start_dashboard.py   # http://127.0.0.1:8765/
```

复现 P1 合成试验：

```bash
python scripts/build_dataset.py --out data/dataset --train 10 --val 6 --test 8
python scripts/run_benchmark.py --dataset data/dataset --out results/P1_synthetic
```

## GPU / Qwen-VL

```bash
bash deploy/setup_server.sh Qwen/Qwen3-VL-4B-Instruct     # uv + torch + 依赖 + 权重
python scripts/run_qwen_evidence.py --dataset data/dataset --out results/qwen_B --limit 4
python scripts/run_qwen_sft.py --train data/sft.jsonl --out results/sft \
       --model Qwen/Qwen3-VL-4B-Instruct --steps 50
```

模型只在本机/自有服务器加载（`providers/qwen.py`），**不上传房源照片**，不静默回退到远端 API。

## 目录

| 路径 | 职责 |
|---|---|
| `geofactor/render.py` `world.py` | 度量合成场景：z-buffer RGB/深度/实例，GT 仅用于评测 |
| `geofactor/perception.py` `associate.py` | 掩膜→点云→有向盒初值；跨视图跟踪（可注入错误） |
| `geofactor/plan.py` | 户型图渲染与解析：墙体、家具矩形、尺度来源标注 |
| `geofactor/compile_factors.py` | 轮廓 / 深度点 / 平面 / 地面 / 相机 / 尺寸先验 → 因子图 |
| `geofactor/silhouette.py` | 轮廓签名距离与 mask IoU |
| `geofactor/problem.py` `solve.py` `evidence.py` `feedback.py` | 唯一数学实现：残差、Huber、Schur 选择、guard |
| `geofactor/benchmark/` | 每轴指标、bootstrap CI、risk-coverage、基线 |
| `geofactor/calibrate.py` | split-conformal 区间与弃权 |
| `geofactor/providers/` | Qwen-VL、平面图读数、SAM/LSD 契约 |
| `tests/` | 23 个 CPU 单测（含 Qwen JSON 契约） |
| `docs/` | 研究计划、文献、数据协议、代码接口、实验矩阵、交接 |
| `REVIEW/` | 每个任务的 INDEX、manifest、日志 |

## 边界与已知问题

- 合成数据上的 P1 未超过"深度初值/类别先验"，**不构成论文成绩**；深度轴（width）在单侧观测下不可辨识。
- 未在真实房源照片上报告精度（无独立尺量真值）；不复制业务照片，不上传第三方。
- 未使用任何 GT 进入推理；`gt` 仅出现在评测字段。
- 正式训练/大规模 GPU 运行需显式授权；本仓库只保证小规模 smoke（1 batch 前后向、2–50 步 LoRA）。

## 引用

见 [CITATION.cff](CITATION.cff)。许可证 MIT。
