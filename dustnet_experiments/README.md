# DustNet OpenPCDet 实验框架

该目录是本项目的实验控制层。OpenPCDet 继续提供模型、数据加载、CUDA 算子和
KITTI 官方评估；本目录负责统一配置、运行 15 组实验、收集指标和生成报告。

## 实验矩阵

- 模型：PointPillar、PointRCNN、SECOND、PV-RCNN、PartA2
- 数据：Original、Noisy、Denoised
- 总计：5 × 3 = 15 组
- 共同验证集：1497 帧（005984–007480）

所有模型在三个数据版本上使用相同的验证 metadata：

```text
/home/bbbb/dataset/KITTI_denoisy_seed12345_detection/kitti_infos_val.pkl
```

## 快速使用

先进入仓库并激活已经验证过的环境。实际 OpenPCDet 子进程仍会调用配置中固定的
dustnet Python：

```bash
cd /home/bbbb/OpenPCDet
conda activate dustnet
```

查看命令但不执行：

```bash
python dustnet_experiments/scripts/evaluate.py \
  --model pv_rcnn \
  --dataset denoised \
  --dry-run
```

运行前检查数据、权重、共同帧和已有结果：

```bash
python dustnet_experiments/scripts/validate_setup.py --require-results
```

运行单组实验：

```bash
python dustnet_experiments/scripts/evaluate.py \
  --model pv_rcnn \
  --dataset denoised \
  --gpu 0
```

如果完整日志已经存在，命令会自动跳过。使用 `--force` 才会重新评测：

```bash
python dustnet_experiments/scripts/evaluate.py \
  --model pv_rcnn \
  --dataset denoised \
  --gpu 0 \
  --force
```

运行全部 15 组：

```bash
python dustnet_experiments/scripts/evaluate_all.py --gpus 0,1
```

收集现有日志：

```bash
python dustnet_experiments/scripts/collect_metrics.py
```

生成 CSV 和 Markdown 报告：

```bash
python dustnet_experiments/scripts/generate_report.py
```

输出：

- `results/metrics.csv`：每个模型、数据集、类别一行，共 45 行
- `reports/evaluation.md`：自动生成的五模型三数据集报告

## 配置

所有可变项集中在 `configs/experiment.yaml`：

- OpenPCDet 根目录与 dustnet Python
- 共同验证集 metadata
- 数据集路径
- 模型配置与权重
- epoch、batch size、workers
- 现有结果使用的输出标签

模型和数据集命令行名称：

```text
models:   pointpillar, pointrcnn, second, pv_rcnn, parta2
datasets: original, noisy, denoised
```

## 目录说明

```text
dustnet_experiments/
├── README.md
├── configs/experiment.yaml
├── environment/
├── reports/
├── results/
├── scripts/
└── splits/common_val_1497.txt
```

原始推理日志和 `result.pkl` 仍由 OpenPCDet 保存到根目录的 `output/`。实验框架不复制
大型权重、数据集或输出，只保存配置、结构化指标与报告。
