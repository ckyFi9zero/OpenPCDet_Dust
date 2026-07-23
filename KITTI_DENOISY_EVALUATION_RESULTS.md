# KITTI_denoisy 数据集评估结果

## ⚠️ 重要发现：去噪数据集性能异常

**评估日期**: 2026-07-16  
**模型**: PointPillar  
**预训练权重**: pointpillar_7728.pth

## 评估命令

```bash
python tools/test.py \
    --cfg_file tools/cfgs/kitti_models/pointpillar_denoisy.yaml \
    --batch_size 1 \
    --workers 0 \
    --ckpt pointpillar_7728.pth \
    --launcher none
```

## 🔴 性能对比：三个数据集

### Car 类别 (3D AP @ IoU=0.7)

| 数据集 | Easy | Moderate | Hard |
|--------|------|----------|------|
| **原始 KITTI** | 98.73% | 92.16% | 88.58% |
| **KITTI_noisy** | 88.50% | 79.15% | 76.92% |
| **KITTI_denoisy** | **41.16%** ⚠️ | **49.47%** ⚠️ | **46.99%** ⚠️ |

**性能变化**:
- 原始 → 噪声: -10.23% / -13.01% / -11.66%
- **噪声 → 去噪: -47.34% / -29.68% / -29.93%** ❌
- **原始 → 去噪: -57.57% / -42.69% / -41.59%** ❌

### Pedestrian 类别 (3D AP @ IoU=0.5)

| 数据集 | Easy | Moderate | Hard |
|--------|------|----------|------|
| **原始 KITTI** | 65.19% | 58.86% | 56.01% |
| **KITTI_noisy** | 58.78% | 54.06% | 48.97% |
| **KITTI_denoisy** | **12.69%** ⚠️ | **13.26%** ⚠️ | **13.81%** ⚠️ |

**性能变化**:
- 原始 → 噪声: -6.41% / -4.80% / -7.04%
- **噪声 → 去噪: -46.09% / -40.80% / -35.16%** ❌
- **原始 → 去噪: -52.50% / -45.60% / -42.20%** ❌

### Cyclist 类别 (3D AP @ IoU=0.5)

| 数据集 | Easy | Moderate | Hard |
|--------|------|----------|------|
| **原始 KITTI** | 85.55% | 81.60% | 77.07% |
| **KITTI_noisy** | 69.78% | 54.18% | 54.53% |
| **KITTI_denoisy** | **15.88%** ⚠️ | **13.59%** ⚠️ | **13.15%** ⚠️ |

**性能变化**:
- 原始 → 噪声: -15.77% / -27.42% / -22.54%
- **噪声 → 去噪: -53.90% / -40.59% / -41.38%** ❌
- **原始 → 去噪: -69.67% / -68.01% / -63.92%** ❌

## 详细指标

### Car 类别

**3D检测 AP**
- Easy: 41.16%
- Moderate: 49.47%
- Hard: 46.99%

**BEV检测 AP**
- Easy: 48.62%
- Moderate: 59.35%
- Hard: 56.17%

**2D BBox AP**
- Easy: 56.21%
- Moderate: 64.75%
- Hard: 62.84%

### Pedestrian 类别

**3D检测 AP**
- Easy: 12.69%
- Moderate: 13.26%
- Hard: 13.81%

**BEV检测 AP**
- Easy: 13.85%
- Moderate: 14.43%
- Hard: 14.94%

**2D BBox AP**
- Easy: 18.33%
- Moderate: 19.27%
- Hard: 20.09%

### Cyclist 类别

**3D检测 AP**
- Easy: 15.88%
- Moderate: 13.59%
- Hard: 13.15%

**BEV检测 AP**
- Easy: 16.08%
- Moderate: 13.75%
- Hard: 13.43%

**2D BBox AP**
- Easy: 18.57%
- Moderate: 22.26%
- Hard: 21.91%

## 🔍 问题分析

### 核心问题

**去噪后的数据集性能显著低于噪声数据集**，这是一个严重的异常现象。正常情况下，去噪应该：
1. ✅ 恢复或接近原始数据集的性能
2. ✅ 至少优于噪声数据集

但实际结果显示：
- ❌ 所有类别性能都大幅下降
- ❌ 下降幅度达到 30-70%
- ❌ 性能甚至远低于噪声数据集

### 可能的原因

#### 1. 去噪算法过度滤除 ⚠️

**最可能的原因**：去噪算法可能过于激进，不仅去除了噪声点，还误删了大量目标物体的有效点云。

表现：
- 所有类别性能都大幅下降
- Pedestrian 和 Cyclist 受影响最严重（只剩 13-16% AP）
- 小目标（行人、自行车）比大目标（汽车）受影响更严重

可能原因：
- 去噪阈值设置不当
- 去噪方法无法区分噪声点和稀疏目标点
- 滤波器参数过于保守

#### 2. 点云密度严重不足

去噪后剩余的点云可能：
- 数量过少，无法满足检测器的输入要求
- 密度不均，导致目标特征不完整
- 几何结构被破坏，影响特征提取

#### 3. 数据格式或预处理问题

可能存在的技术问题：
- 点云坐标系变换错误
- Intensity 值被改变或归一化不当
- 点云保存格式与原始数据不一致
- Info pkl 文件与实际点云不匹配

#### 4. 标定信息不一致

虽然标注和标定是软链接的，但如果：
- 去噪过程改变了点云的坐标系
- 点云与相机坐标的对应关系被破坏
- 这会导致 FOV 过滤出现问题

## 🔧 建议的诊断步骤

### 1. 检查点云统计信息（优先级：高）

比较三个数据集的点云统计：

```bash
# 检查点云文件大小
ls -lh /home/bbbb/dataset/data_object_velodyne/training/velodyne/000000.bin
ls -lh /home/bbbb/dataset/KITTI_noisy/training/velodyne/000000.bin
ls -lh /home/bbbb/dataset/KITTI_denoisy/training/velodyne/000000.bin

# 统计点数
python -c "
import numpy as np
for name, path in [
    ('原始', '/home/bbbb/dataset/data_object_velodyne/training/velodyne/000000.bin'),
    ('噪声', '/home/bbbb/dataset/KITTI_noisy/training/velodyne/000000.bin'),
    ('去噪', '/home/bbbb/dataset/KITTI_denoisy/training/velodyne/000000.bin')
]:
    points = np.fromfile(path, dtype=np.float32).reshape(-1, 4)
    print(f'{name}: {len(points)} 点')
"
```

**预期结果**：
- 原始 ≈ 去噪 < 噪声
- 如果去噪 << 原始，说明过度滤除

### 2. 可视化点云（优先级：高）

可视化对比同一帧的三个版本：

```bash
python tools/visualize_open3d.py \
    --data_path /home/bbbb/dataset/KITTI_denoisy \
    --sample_idx 000000
```

**检查内容**：
- 目标物体的点云是否完整
- 是否存在大片空洞
- Intensity 值分布是否正常
- 坐标范围是否正确

### 3. 检查数据加载（优先级：中）

验证数据集是否正确加载：

```python
# 创建测试脚本
from pcdet.datasets import KittiDataset
dataset = KittiDataset(
    dataset_cfg=cfg.DATA_CONFIG,
    class_names=['Car', 'Pedestrian', 'Cyclist'],
    training=False,
    root_path='/home/bbbb/dataset/KITTI_denoisy'
)
print(f'数据集大小: {len(dataset)}')
sample = dataset[0]
print(f'点云shape: {sample["points"].shape}')
print(f'GT boxes: {sample["gt_boxes"].shape}')
```

### 4. 对比单帧检测结果（优先级：中）

对同一帧分别使用三个数据集进行检测，对比：
- 检测框数量
- 置信度分布
- 漏检情况

### 5. 检查去噪算法参数（优先级：高）

如果是自定义去噪方法：
- 审查去噪算法的阈值设置
- 检查是否有点云数量的日志
- 验证去噪前后的点云数量变化

## 📋 紧急建议

### 立即行动

1. **检查典型帧的点云统计**
   ```bash
   cd /home/bbbb/OpenPCDet
   python tools/check_point_cloud_data.py
   ```

2. **可视化对比**
   - 选择几个典型帧（有车、行人、自行车）
   - 对比三个版本的点云
   - 确认目标物体是否被过度滤除

3. **调整去噪参数**
   - 如果确认是过度滤除，需要：
     - 放宽去噪阈值
     - 保护目标区域的点云
     - 使用更温和的滤波方法

### 备选方案

如果去噪方法确实过于激进：

1. **分区域去噪**
   - 在 GT box 附近使用更保守的参数
   - 远离目标的区域可以激进去噪

2. **保留最小密度**
   - 确保每个体素至少保留一定数量的点
   - 避免完全清空某些区域

3. **使用学习型去噪**
   - 训练一个分类器区分噪声和有效点
   - 而不是使用简单的阈值过滤

## 相关文件

- **配置文件**: `tools/cfgs/kitti_models/pointpillar_denoisy.yaml`
- **数据集配置**: `tools/cfgs/dataset_configs/kitti_denoisy_dataset.yaml`
- **数据集路径**: `/home/bbbb/dataset/KITTI_denoisy`
- **评估输出**: `.claude/projects/*/tool-results/bisvup82p.txt`
- **对比结果**: `KITTI_NOISY_EVALUATION_RESULTS.md`

## 结论

⚠️ **KITTI_denoisy 数据集当前不可用于性能评估**

去噪后的数据集性能异常，需要：
1. 诊断根本原因（最可能是过度滤除）
2. 调整去噪算法参数
3. 重新生成去噪数据集
4. 再次评估验证

**当前最优数据集排序**：原始 KITTI > KITTI_noisy >> KITTI_denoisy ❌
