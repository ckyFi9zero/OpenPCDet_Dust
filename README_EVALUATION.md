# OpenPCDet PointPillar 评估使用说明

## 环境信息

- **Python**: 3.11.15
- **PyTorch**: 2.11.0+cu128
- **spconv-cu120**: 2.3.3
- **CUDA Driver**: 570.133.20

## 快速开始

### 评估预训练模型

```bash
cd /home/bbbb/OpenPCDet

# 激活环境
conda activate dustnet

# 评估 KITTI 数据集
python tools/test.py \
    --cfg_file tools/cfgs/kitti_models/pointpillar.yaml \
    --batch_size 1 \
    --workers 0 \
    --ckpt pointpillar_7728.pth \
    --launcher none
```

**关键参数说明：**
- `--workers 0` - **必须设置为0**（避免多进程CUDA初始化问题）
- `--batch_size 1` - 推荐使用1
- `--ckpt` - 预训练权重路径

## 预期结果

评估约需15-20分钟，预期指标（KITTI训练集）：

| 类别 | IoU阈值 | Easy | Moderate | Hard |
|------|---------|------|----------|------|
| **Car** | 0.7 | 98.73% | 92.16% | 88.58% |
| **Pedestrian** | 0.5 | 65.19% | 58.86% | 56.01% |
| **Cyclist** | 0.5 | 85.55% | 81.60% | 77.07% |

## 配置文件

### 1. 模型配置
**路径**: `tools/cfgs/kitti_models/pointpillar.yaml`

关键配置：
```yaml
DATA_CONFIG:
    _BASE_CONFIG_: tools/cfgs/dataset_configs/kitti_dataset.yaml
    
    DATA_PROCESSOR:
        - NAME: transform_points_to_voxels
          VOXEL_SIZE: [0.16, 0.16, 4]
          MAX_POINTS_PER_VOXEL: 32
          MAX_NUMBER_OF_VOXELS:
              train: 16000
              test: 40000
```

### 2. 数据集配置
**路径**: `tools/cfgs/dataset_configs/kitti_dataset.yaml`

关键配置：
```yaml
DATASET: 'KittiDataset'
DATA_PATH: '/home/bbbb/dataset/data_object_velodyne'

POINT_CLOUD_RANGE: [0, -39.68, -3, 69.12, 39.68, 1]

DATA_SPLIT:
    train: train
    test: train  # 使用训练集进行验证

INFO_PATH:
    train: [kitti_infos_train.pkl]
    test: [kitti_infos_train.pkl]
```

## 数据集结构

```
/home/bbbb/dataset/data_object_velodyne/
├── training/
│   ├── velodyne/           # 点云数据 (.bin)
│   ├── label_2/            # 标注文件
│   ├── calib/              # 标定文件
│   └── image_2/            # 图像（可选）
└── kitti_infos_train.pkl   # 预处理的info文件
```

## 已修复的问题

### Voxelization 除零错误

**症状**: 评估时出现 `Floating point exception (exit code 136)`

**根本原因**: OpenPCDet 使用的旧 spconv API（Point2VoxelCPU3d）在当前环境中有bug

**解决方案**: 已修改 `pcdet/datasets/processor/data_processor.py`，优先使用新的 PointToVoxel API

**详细说明**: 参见 `FIXED_VOXELIZATION_BUG.md`

## 常见问题

### 1. 多进程模式crash
**问题**: 使用 `--workers 4` 时出现 floating point exception

**解决**: 必须使用 `--workers 0`（单进程模式）

### 2. 数据集加载失败
**问题**: `Total samples for KITTI dataset: 0`

**检查**:
- 确认 `DATA_PATH` 路径正确
- 确认 `kitti_infos_train.pkl` 存在
- 确认数据集结构符合 KITTI 格式

### 3. CUDA out of memory
**解决**: 降低 `--batch_size` 到 1

## 修改记录

### 2026-07-16
- ✅ 修复 voxelization 除零错误
- ✅ 验证预训练权重评估功能正常
- ✅ 配置文件路径和参数修正

## 下一步工作

完成预训练权重验证后，可以进行：
1. 从真实矿区数据中提取噪声特征（雾、尘、雪回波）
2. 将噪声注入到 KITTI 点云帧中
3. 评估噪声对检测性能的影响

## 相关文件

- `FIXED_VOXELIZATION_BUG.md` - 详细的bug修复记录
- `pcdet/datasets/processor/data_processor.py` - 修改的核心文件
