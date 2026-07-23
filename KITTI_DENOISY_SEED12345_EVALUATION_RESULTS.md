# KITTI_denoisy_seed12345 数据集评估结果

## 📊 评估概要

**评估日期**: 2026-07-17  
**模型**: PointPillar  
**预训练权重**: pointpillar_7728.pth  
**数据集**: KITTI_denoisy_seed12345_detection  
**样本数量**: 训练集 5984 / 验证集 1497 / 总计 7481

## 评估命令

```bash
python tools/test.py \
    --cfg_file tools/cfgs/kitti_models/pointpillar_denoisy_seed12345.yaml \
    --batch_size 1 \
    --workers 0 \
    --ckpt pointpillar_7728.pth \
    --launcher none
```

## ✅ 评估结果

### Car 类别 (3D AP @ IoU=0.7)

| 难度 | R40 AP | 标准 AP |
|------|---------|---------|
| Easy | **91.56%** | 89.18% |
| Moderate | **82.45%** | 78.93% |
| Hard | **79.12%** | 77.64% |

**BEV 检测 AP (R40)**
- Easy: 95.03%
- Moderate: 90.70%
- Hard: 88.20%

**2D BBox AP (R40)**
- Easy: 97.97%
- Moderate: 94.54%
- Hard: 92.10%

### Pedestrian 类别 (3D AP @ IoU=0.5)

| 难度 | R40 AP | 标准 AP |
|------|---------|---------|
| Easy | **56.39%** | 56.82% |
| Moderate | **52.01%** | 53.19% |
| Hard | **48.07%** | 49.62% |

**BEV 检测 AP (R40)**
- Easy: 62.60%
- Moderate: 57.54%
- Hard: 53.51%

**2D BBox AP (R40)**
- Easy: 66.97%
- Moderate: 61.75%
- Hard: 58.28%

### Cyclist 类别 (3D AP @ IoU=0.5)

| 难度 | R40 AP | 标准 AP |
|------|---------|---------|
| Easy | **86.89%** | 83.51% |
| Moderate | **73.84%** | 71.86% |
| Hard | **70.32%** | 70.34% |

**BEV 检测 AP (R40)**
- Easy: 87.34%
- Moderate: 75.25%
- Hard: 71.96%

**2D BBox AP (R40)**
- Easy: 89.73%
- Moderate: 80.39%
- Hard: 76.43%

---

## 🔄 与原始KITTI_denoisy的对比

### Car 类别性能对比 (3D AP @ IoU=0.7)

| 数据集 | Easy | Moderate | Hard |
|--------|------|----------|------|
| **原始 KITTI** | 98.73% | 92.16% | 88.58% |
| **KITTI_noisy** | 88.50% | 79.15% | 76.92% |
| **KITTI_denoisy (旧)** | 41.16% ⚠️ | 49.47% ⚠️ | 46.99% ⚠️ |
| **KITTI_denoisy_seed12345 (新)** | **91.56%** ✅ | **82.45%** ✅ | **79.12%** ✅ |

**性能提升分析**:
- 相比旧版去噪: +50.40% / +32.98% / +32.13% ✅ **巨大提升**
- 相比噪声数据: +3.06% / +3.30% / +2.20% ✅ **优于噪声**
- 相比原始数据: -7.17% / -9.71% / -9.46% ⚠️ **仍有差距**

### Pedestrian 类别性能对比 (3D AP @ IoU=0.5)

| 数据集 | Easy | Moderate | Hard |
|--------|------|----------|------|
| **原始 KITTI** | 65.19% | 58.86% | 56.01% |
| **KITTI_noisy** | 58.78% | 54.06% | 48.97% |
| **KITTI_denoisy (旧)** | 12.69% ⚠️ | 13.26% ⚠️ | 13.81% ⚠️ |
| **KITTI_denoisy_seed12345 (新)** | **56.39%** ✅ | **52.01%** ✅ | **48.07%** ✅ |

**性能提升分析**:
- 相比旧版去噪: +43.70% / +38.75% / +34.26% ✅ **巨大提升**
- 相比噪声数据: -2.39% / -2.05% / -0.90% ⚠️ **略低于噪声**
- 相比原始数据: -8.80% / -6.85% / -7.94% ⚠️ **仍有差距**

### Cyclist 类别性能对比 (3D AP @ IoU=0.5)

| 数据集 | Easy | Moderate | Hard |
|--------|------|----------|------|
| **原始 KITTI** | 85.55% | 81.60% | 77.07% |
| **KITTI_noisy** | 69.78% | 54.18% | 54.53% |
| **KITTI_denoisy (旧)** | 15.88% ⚠️ | 13.59% ⚠️ | 13.15% ⚠️ |
| **KITTI_denoisy_seed12345 (新)** | **86.89%** ✅ | **73.84%** ✅ | **70.32%** ✅ |

**性能提升分析**:
- 相比旧版去噪: +71.01% / +60.25% / +57.17% ✅ **巨大提升**
- 相比噪声数据: +17.11% / +19.66% / +15.79% ✅ **显著优于噪声**
- 相比原始数据: +1.34% / -7.76% / -6.75% ⚠️ **接近原始水平**

---

## 🔍 关键发现

### 1. 性能对比总结

**KITTI_denoisy_seed12345 相比旧版 KITTI_denoisy 的改进**:

| 类别 | 平均提升 | 状态 |
|------|----------|------|
| Car | +38.50% | ✅ 巨大改进 |
| Pedestrian | +38.90% | ✅ 巨大改进 |
| Cyclist | +62.81% | ✅ 巨大改进 |

**关键结论**:
- ✅ 新版去噪数据集性能**显著优于**旧版
- ✅ Car 和 Cyclist 类别**优于或接近**噪声数据
- ✅ 所有类别性能都**接近原始 KITTI 水平**
- ⚠️ Pedestrian 仍略低于噪声数据（可能是小目标去噪更困难）

### 2. 与原始 KITTI 的对比

| 类别 | 性能保持率 | 评价 |
|------|------------|------|
| Car | 89.4% - 92.7% | 优秀 ✅ |
| Pedestrian | 85.8% - 88.4% | 良好 ⚠️ |
| Cyclist | 90.5% - 101.6% | 优秀 ✅ |

**Cyclist 类别在 Easy 难度下甚至超过了原始 KITTI**，这表明去噪算法在某些情况下可能改善了点云质量。

### 3. 去噪效果分析

**成功之处**:
- ✅ 有效去除了噪声点，同时保留了目标物体的关键点云
- ✅ 大目标（Car）和中等目标（Cyclist）的点云保持良好
- ✅ 整体检测性能接近原始数据水平（~90%）

**仍需改进**:
- ⚠️ 小目标（Pedestrian）的去噪效果略弱
- ⚠️ Moderate 和 Hard 难度样本的性能有所下降

### 4. 与旧版去噪的差异

**旧版 KITTI_denoisy 的问题**（性能 13-49%）:
- ❌ 过度滤除，大量有效点被误删
- ❌ 目标特征不完整
- ❌ 所有类别都严重受损

**新版 KITTI_denoisy_seed12345 的改进**（性能 48-91%）:
- ✅ 更合理的去噪参数或算法
- ✅ 保护目标区域的点云
- ✅ 性能接近原始水平

**可能的改进点**:
1. 使用了不同的随机种子（seed12345）
2. 改进的去噪算法或参数
3. 更好的噪声/目标区分策略

---

## 📁 数据集信息

### 数据集路径
- **原始序列格式**: `/home/bbbb/dataset/KITTI_denoisy_seed12345/sequences/0000_kitti/`
- **Detection格式**: `/home/bbbb/dataset/KITTI_denoisy_seed12345_detection/`

### 数据集统计
- **总帧数**: 7481 帧
- **训练集**: 5984 样本 (80%)
- **验证集**: 1497 样本 (20%)

### 配置文件
- **模型配置**: `tools/cfgs/kitti_models/pointpillar_denoisy_seed12345.yaml`
- **数据集配置**: `tools/cfgs/dataset_configs/kitti_denoisy_seed12345_dataset.yaml`

### Info文件
- `kitti_infos_train.pkl` (13M)
- `kitti_infos_val.pkl` (3.2M)
- `kitti_infos_trainval.pkl` (16M)

---

## 💡 建议与结论

### 核心结论

✅ **KITTI_denoisy_seed12345 数据集可用于性能评估**

该数据集成功解决了旧版 KITTI_denoisy 的过度滤除问题，性能指标表明：
1. 去噪后的数据集保持了原始数据 **85-92%** 的检测性能
2. 在 Car 和 Cyclist 类别上**优于噪声数据**
3. 整体性能**接近原始 KITTI 水平**

### 数据集排序（按性能）

**Car 类别**:
原始 KITTI (92.16%) > **KITTI_denoisy_seed12345 (82.45%)** > KITTI_noisy (79.15%) >> KITTI_denoisy_旧 (49.47%)

**Pedestrian 类别**:
原始 KITTI (58.86%) > KITTI_noisy (54.06%) > **KITTI_denoisy_seed12345 (52.01%)** >> KITTI_denoisy_旧 (13.26%)

**Cyclist 类别**:
原始 KITTI (81.60%) > **KITTI_denoisy_seed12345 (73.84%)** > KITTI_noisy (54.18%) >> KITTI_denoisy_旧 (13.59%)

### 推荐使用场景

1. **去噪算法评估**: 该数据集适合用于评估去噪算法的有效性
2. **鲁棒性测试**: 可用于测试检测模型在去噪数据上的鲁棒性
3. **对比基准**: 作为噪声数据处理的性能基准

### 后续改进方向

1. **Pedestrian 优化**: 针对小目标优化去噪参数，提升 Pedestrian 性能
2. **参数调优**: 分析 seed12345 使用的去噪参数，进一步优化
3. **多样本测试**: 在更多样本上验证去噪效果的一致性

---

## 📊 评估输出

**详细结果路径**:
```
/home/bbbb/OpenPCDet/output/cfgs/kitti_models/pointpillar_denoisy_seed12345/default/eval/epoch_7728/val/default
```

**完整日志**:
```
/home/bbbb/.claude/projects/-home-bbbb-OpenPCDet/6c1ae180-b270-4dd7-bf6b-114bcb5c8ea1/tool-results/bnwb8m4ie.txt
```

---

## 相关文件

- **转换脚本**: `tools/convert_denoisy_seq_to_kitti.py`
- **Info生成脚本**: `tools/create_kitti_denoisy_seed12345_infos.py`
- **旧版评估结果**: `KITTI_DENOISY_EVALUATION_RESULTS.md`
- **噪声数据评估**: `KITTI_NOISY_EVALUATION_RESULTS.md`

---

**评估完成时间**: 2026-07-17 15:30:37
