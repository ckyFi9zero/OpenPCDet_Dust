# KITTI_noisy 数据集评估结果

## 评估信息

- **评估日期**: 2026-07-16
- **模型**: PointPillar
- **预训练权重**: pointpillar_7728.pth
- **数据集路径**: /home/bbbb/dataset/KITTI_noisy
- **配置文件**: tools/cfgs/kitti_models/pointpillar_noisy.yaml

## 评估命令

```bash
python tools/test.py \
    --cfg_file tools/cfgs/kitti_models/pointpillar_noisy.yaml \
    --batch_size 1 \
    --workers 0 \
    --ckpt pointpillar_7728.pth \
    --launcher none
```

## 性能结果

### Car 类别 (IoU@0.7)

**3D检测 AP**
| 难度 | KITTI原始 | KITTI_noisy | 性能下降 |
|------|-----------|-------------|----------|
| Easy | 98.73% | 88.50% | -10.23% |
| Moderate | 92.16% | 79.15% | -13.01% |
| Hard | 88.58% | 76.92% | -11.66% |

**BEV检测 AP**
- Easy: 90.19%
- Moderate: 88.24%
- Hard: 83.34%

**2D BBox AP**
- Easy: 90.82%
- Moderate: 89.91%
- Hard: 87.78%

### Pedestrian 类别 (IoU@0.5)

**3D检测 AP**
| 难度 | KITTI原始 | KITTI_noisy | 性能下降 |
|------|-----------|-------------|----------|
| Easy | 65.19% | 58.78% | -6.41% |
| Moderate | 58.86% | 54.06% | -4.80% |
| Hard | 56.01% | 48.97% | -7.04% |

**BEV检测 AP**
- Easy: 61.89%
- Moderate: 57.63%
- Hard: 52.98%

**2D BBox AP**
- Easy: 69.52%
- Moderate: 63.78%
- Hard: 60.72%

### Cyclist 类别 (IoU@0.5)

**3D检测 AP**
| 难度 | KITTI原始 | KITTI_noisy | 性能下降 |
|------|-----------|-------------|----------|
| Easy | 85.55% | 69.78% | -15.77% |
| Moderate | 81.60% | 54.18% | -27.42% |
| Hard | 77.07% | 54.53% | -22.54% |

**BEV检测 AP**
- Easy: 71.15%
- Moderate: 55.07%
- Hard: 55.54%

**2D BBox AP**
- Easy: 74.88%
- Moderate: 61.71%
- Hard: 61.54%

## 关键发现

### 1. 噪声影响程度排序
1. **Cyclist受影响最严重** (最大下降27.42%)
   - Moderate难度: -27.42%
   - Hard难度: -22.54%
   - 可能原因: 体积小、点云稀疏、容易被噪声淹没

2. **Car相对鲁棒** (下降10-13%)
   - 体积大、点云密集
   - 但仍有显著性能下降

3. **Pedestrian居中** (下降4-7%)
   - 性能下降相对平稳

### 2. 难度级别影响
- Hard难度样本受噪声影响更显著
- 噪声加剧了原本就困难的检测场景

### 3. 检测指标对比
- 3D检测性能下降最明显
- BEV检测性能略好于3D检测
- 2D BBox检测受影响相对较小

## 数据集信息

### 目录结构
```
/home/bbbb/dataset/KITTI_noisy/
├── training/
│   ├── velodyne/           # 添加了沙尘噪声的点云数据
│   ├── label_2/            # 软链接到原始标注
│   └── calib/              # 标定文件
├── kitti_infos_train.pkl
├── kitti_infos_val.pkl
├── kitti_infos_trainval.pkl
└── kitti_infos_test.pkl
```

### 配置文件
- **数据集配置**: `tools/cfgs/dataset_configs/kitti_noisy_dataset.yaml`
- **模型配置**: `tools/cfgs/kitti_models/pointpillar_noisy.yaml`

## 评估参数

- **Batch Size**: 1
- **Workers**: 0 (避免多进程CUDA问题)
- **Voxel Size**: [0.16, 0.16, 4]
- **Point Cloud Range**: [0, -39.68, -3, 69.12, 39.68, 1]
- **Max Points Per Voxel**: 32
- **Max Voxels (test)**: 40000

## 下一步实验建议

### 1. 误检分析
- 可视化检测失败的场景
- 分析False Positive和False Negative的分布
- 识别噪声影响的典型模式

### 2. 噪声特征分析
- 统计噪声点的分布特征
- 分析噪声密度与检测性能的关系
- 研究噪声对不同距离目标的影响

### 3. 鲁棒性改进方向
- **数据增强**: 在训练时加入噪声增强
- **预处理**: 设计噪声过滤算法
- **模型改进**: 增强特征提取的鲁棒性
- **后处理**: 优化NMS参数以适应噪声场景

### 4. 对比实验
- 不同噪声强度下的性能曲线
- 其他检测模型在噪声数据上的表现
- 噪声过滤方法的效果评估

## 技术细节

### 已解决的问题
- ✅ Voxelization除零错误（使用新的PointToVoxel API）
- ✅ 多进程CUDA初始化冲突（使用workers=0）
- ✅ 配置文件路径正确映射

### 环境信息
- Python: 3.11.15
- PyTorch: 2.11.0+cu128
- spconv-cu120: 2.3.3
- CUDA Driver: 570.133.20

## 相关文件
- `README_EVALUATION.md` - 原始KITTI评估说明
- `FIXED_VOXELIZATION_BUG.md` - Voxelization bug修复记录
- 评估输出日志: `.claude/projects/*/tool-results/bvw0uxn5q.txt`
