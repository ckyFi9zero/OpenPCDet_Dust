# DustNet KITTI 三数据集五模型统一评估

本报告由 `scripts/generate_report.py` 从 OpenPCDet 完整日志自动生成。

## 评估口径

- 共同验证集：1497 帧（005984–007480）
- 数据版本：Original / Noisy / Denoised
- 主指标：KITTI 3D AP_R40
- IoU：Car 0.7；Pedestrian、Cyclist 0.5
- 数值顺序：Easy / Moderate / Hard

## Car 3D AP_R40（IoU=0.7）

| 模型 | 数据 | Easy | Moderate | Hard |
|---|---|---:|---:|---:|
| PointPillar | Original | 91.78 | 82.71 | 79.56 |
| PointPillar | Noisy | 90.29 | 80.50 | 76.09 |
| PointPillar | Denoised | 91.49 | 82.38 | 79.08 |
| PointRCNN | Original | 93.79 | 84.34 | 81.30 |
| PointRCNN | Noisy | 87.31 | 73.77 | 68.80 |
| PointRCNN | Denoised | 93.40 | 83.80 | 79.04 |
| SECOND | Original | 94.25 | 85.65 | 82.61 |
| SECOND | Noisy | 93.94 | 85.12 | 81.92 |
| SECOND | Denoised | 94.14 | 85.37 | 82.18 |
| PV-RCNN | Original | 95.88 | 88.74 | 86.45 |
| PV-RCNN | Noisy | 95.73 | 86.50 | 85.54 |
| PV-RCNN | Denoised | 95.75 | 86.67 | 86.14 |
| PartA2 | Original | 96.18 | 86.83 | 85.98 |
| PartA2 | Noisy | 94.88 | 86.21 | 83.75 |
| PartA2 | Denoised | 95.16 | 86.36 | 83.89 |

## Pedestrian 3D AP_R40（IoU=0.5）

| 模型 | 数据 | Easy | Moderate | Hard |
|---|---|---:|---:|---:|
| PointPillar | Original | 59.35 | 53.69 | 49.82 |
| PointPillar | Noisy | 57.87 | 52.77 | 48.80 |
| PointPillar | Denoised | 59.06 | 53.45 | 49.45 |
| PointRCNN | Original | 72.55 | 67.37 | 60.62 |
| PointRCNN | Noisy | 61.44 | 56.21 | 50.70 |
| PointRCNN | Denoised | 71.64 | 64.99 | 59.93 |
| SECOND | Original | 61.02 | 57.78 | 53.84 |
| SECOND | Noisy | 61.19 | 57.42 | 53.32 |
| SECOND | Denoised | 61.07 | 57.91 | 54.04 |
| PV-RCNN | Original | 69.15 | 62.73 | 59.73 |
| PV-RCNN | Noisy | 67.32 | 60.95 | 57.56 |
| PV-RCNN | Denoised | 67.45 | 61.35 | 58.50 |
| PartA2 | Original | 71.64 | 66.55 | 63.32 |
| PartA2 | Noisy | 71.13 | 65.98 | 62.75 |
| PartA2 | Denoised | 71.54 | 66.25 | 63.01 |

## Cyclist 3D AP_R40（IoU=0.5）

| 模型 | 数据 | Easy | Moderate | Hard |
|---|---|---:|---:|---:|
| PointPillar | Original | 86.78 | 73.91 | 70.32 |
| PointPillar | Noisy | 75.39 | 58.75 | 55.51 |
| PointPillar | Denoised | 86.71 | 73.71 | 69.96 |
| PointRCNN | Original | 92.14 | 80.45 | 75.60 |
| PointRCNN | Noisy | 79.08 | 65.97 | 61.57 |
| PointRCNN | Denoised | 93.83 | 82.38 | 77.98 |
| SECOND | Original | 84.75 | 74.61 | 71.52 |
| SECOND | Noisy | 82.98 | 71.25 | 67.32 |
| SECOND | Denoised | 84.69 | 74.53 | 71.42 |
| PV-RCNN | Original | 92.78 | 83.46 | 78.97 |
| PV-RCNN | Noisy | 91.75 | 80.98 | 77.87 |
| PV-RCNN | Denoised | 93.34 | 82.93 | 78.34 |
| PartA2 | Original | 90.90 | 80.08 | 75.70 |
| PartA2 | Noisy | 90.50 | 79.85 | 75.76 |
| PartA2 | Denoised | 91.05 | 80.08 | 75.74 |

## Denoised 相对 Noisy 的提升

使用 Moderate 3D AP_R40，正值表示去噪有效。

| 模型 | Car | Pedestrian | Cyclist | 三类平均 |
|---|---:|---:|---:|---:|
| PointPillar | +1.88 | +0.69 | +14.96 | +5.84 |
| PointRCNN | +10.03 | +8.78 | +16.41 | +11.74 |
| SECOND | +0.25 | +0.49 | +3.28 | +1.34 |
| PV-RCNN | +0.17 | +0.40 | +1.96 | +0.84 |
| PartA2 | +0.15 | +0.27 | +0.23 | +0.22 |

## Denoised 与 Original 的差距

使用 Moderate 3D AP_R40，正值表示 Denoised 超过 Original。

| 模型 | Car | Pedestrian | Cyclist |
|---|---:|---:|---:|
| PointPillar | -0.33 | -0.24 | -0.20 |
| PointRCNN | -0.54 | -2.38 | +1.94 |
| SECOND | -0.28 | +0.13 | -0.07 |
| PV-RCNN | -2.08 | -1.38 | -0.53 |
| PartA2 | -0.48 | -0.29 | -0.01 |

## Final recall

| 模型 | 数据 | 0.3 | 0.5 | 0.7 |
|---|---|---:|---:|---:|
| PointPillar | Original | 0.9453 | 0.8981 | 0.6894 |
| PointPillar | Noisy | 0.9287 | 0.8797 | 0.6651 |
| PointPillar | Denoised | 0.9392 | 0.8918 | 0.6808 |
| PointRCNN | Original | 0.8956 | 0.8702 | 0.7476 |
| PointRCNN | Noisy | 0.8241 | 0.7886 | 0.6582 |
| PointRCNN | Denoised | 0.8978 | 0.8731 | 0.7547 |
| SECOND | Original | 0.9558 | 0.9097 | 0.7183 |
| SECOND | Noisy | 0.9456 | 0.9001 | 0.7073 |
| SECOND | Denoised | 0.9495 | 0.9030 | 0.7073 |
| PV-RCNN | Original | 0.9739 | 0.9500 | 0.8094 |
| PV-RCNN | Noisy | 0.9576 | 0.9294 | 0.7845 |
| PV-RCNN | Denoised | 0.9682 | 0.9427 | 0.8010 |
| PartA2 | Original | 0.9723 | 0.9453 | 0.8004 |
| PartA2 | Noisy | 0.9596 | 0.9306 | 0.7829 |
| PartA2 | Denoised | 0.9665 | 0.9388 | 0.7944 |

## 日志索引

### PointPillar

- Original：`output/kitti_models/pointpillar/dustnet_original_common1497/eval/epoch_7728/val/default/log_eval_20260723-165052.txt`
- Noisy：`output/kitti_models/pointpillar/dustnet_noisy_common1497/eval/epoch_7728/val/default/log_eval_20260723-165108.txt`
- Denoised：`output/kitti_models/pointpillar/dustnet_local_common1497/eval/epoch_7728/val/default/log_eval_20260723-165255.txt`

### PointRCNN

- Original：`output/kitti_models/pointrcnn/dustnet_original_common1497/eval/epoch_7870/val/default/log_eval_20260723-152701.txt`
- Noisy：`output/kitti_models/pointrcnn/dustnet_noisy_common1497/eval/epoch_7870/val/default/log_eval_20260723-152714.txt`
- Denoised：`output/kitti_models/pointrcnn/dustnet_local/eval/epoch_7870/val/default/log_eval_20260723-153055.txt`

### SECOND

- Original：`output/kitti_models/second/dustnet_original_common1497/eval/epoch_7862/val/default/log_eval_20260723-151610.txt`
- Noisy：`output/kitti_models/second/dustnet_noisy_common1497/eval/epoch_7862/val/default/log_eval_20260723-151625.txt`
- Denoised：`output/kitti_models/second/dustnet_local/eval/epoch_7862/val/default/log_eval_20260723-144411.txt`

### PV-RCNN

- Original：`output/kitti_models/pv_rcnn/dustnet_original_common1497/eval/epoch_8369/val/default/log_eval_20260723-151913.txt`
- Noisy：`output/kitti_models/pv_rcnn/dustnet_noisy_common1497/eval/epoch_8369/val/default/log_eval_20260723-151926.txt`
- Denoised：`output/kitti_models/pv_rcnn/dustnet_local/eval/epoch_8369/val/default/log_eval_20260723-144803.txt`

### PartA2

- Original：`output/kitti_models/PartA2/dustnet_original_common1497/eval/epoch_7940/val/default/log_eval_20260723-152340.txt`
- Noisy：`output/kitti_models/PartA2/dustnet_noisy_common1497/eval/epoch_7940/val/default/log_eval_20260723-152351.txt`
- Denoised：`output/kitti_models/PartA2/dustnet_local/eval/epoch_7940/val/default/log_eval_20260723-145310.txt`
