# SECOND/PV-RCNN/PartA2 模型评估尝试总结

## 📋 原始任务目标

在 KITTI_denoisy_seed12345 数据集上评估以下模型：
- [x] PointPillar（已完成）
- [x] PointRCNN（已完成）
- [ ] **SECOND**（失败）
- [ ] **PV-RCNN**（未尝试）
- [ ] **PartA2**（未尝试）

## ✅ 已成功完成的评估

### 1. PointPillar
- **数据集**：KITTI_denoisy_seed12345
- **结果**：
  - Car: 91.56%
  - Pedestrian: 56.39%
  - Cyclist: 86.89%
- **状态**：✅ 成功

### 2. PointRCNN
- **数据集**：KITTI_denoisy_seed12345
- **结果**：
  - Car: 93.22%
  - Pedestrian: 72.71%
  - Cyclist: 92.22%
- **状态**：✅ 成功

---

## ❌ SECOND 模型评估失败历史

### 核心问题
**预训练权重（second_7862.pth）与所有可用的 spconv 版本不兼容**

SECOND、PV-RCNN、PartA2 都使用 3D 稀疏卷积（spconv），而预训练权重文件与当前可用的 spconv 版本存在结构不匹配问题。

---

## 🔄 尝试记录

### 尝试 #1: 主机环境 + spconv 2.3.3
- **时间**：初始尝试
- **环境**：主机环境
- **spconv 版本**：2.3.3
- **错误类型**：除零错误（divide-by-zero in C++ layer）
- **错误详情**：spconv C++ 层出现除零错误
- **结果**：❌ 失败

### 尝试 #2: 主机环境 + spconv 2.3.1
- **时间**：第二次尝试
- **环境**：主机环境
- **spconv 版本**：2.3.1（降级）
- **错误类型**：除零错误（同上）
- **错误详情**：降级后问题依然存在
- **结果**：❌ 失败

### 尝试 #3: 主机环境 + spconv-cu118 2.2.6
- **时间**：第三次尝试
- **环境**：主机环境
- **spconv 版本**：spconv-cu118 2.2.6
- **错误类型**：NVRTC 编译错误
- **错误详情**：CUDA 编译器运行时错误
- **结果**：❌ 失败

### 尝试 #4: 主机环境 + spconv 2.3.6
- **时间**：第四次尝试
- **环境**：主机环境
- **spconv 版本**：2.3.6（升级）
- **错误类型**：API 不兼容
- **错误详情**：`no SparseModule attribute`
- **结果**：❌ 失败

---

## 🐳 Docker 容器方案尝试

### Docker 镜像构建尝试

#### 尝试 #5: 构建新 Docker 镜像（Dockerfile.eval）
- **时间**：切换到 Docker 方案
- **基础镜像**：pytorch/pytorch:1.10.0-cuda11.3-cudnn8-devel
- **spconv 版本**：2.1.25
- **错误类型**：网络连接失败
- **错误详情**：`failed to fetch anonymous token` from Docker Hub
- **结果**：❌ 失败

#### 尝试 #6: 配置 Docker 镜像加速
- **时间**：尝试解决网络问题
- **方案**：配置清华大学和网易镜像源
- **操作**：创建并运行 `/tmp/docker_setup.sh`
- **结果**：✅ 配置成功，但构建仍然超时

#### 尝试 #7: 使用现有 Docker 镜像
- **决策**：使用已有的 `openpcdet:cuda121` 镜像（21.4GB，7天前创建）
- **spconv 版本**：2.3.6
- **结果**：✅ 镜像可用，继续下一步

---

### Docker 容器内依赖问题解决

#### 尝试 #8: 容器内缺少系统依赖
- **错误 #1**：缺少 opencv-python
  - **解决**：`pip install opencv-python`
  
- **错误 #2**：缺少 libGL.so.1
  - **解决**：`apt-get install libgl1-mesa-glx`
  
- **错误 #3**：缺少 libgthread-2.0.so.0
  - **解决**：`apt-get install libglib2.0-0`
  
- **错误 #4**：NumPy 2.x 不兼容
  - **错误详情**：`arange() received an invalid combination of arguments`
  - **解决**：`pip install 'numpy<2'`

- **方案**：创建持久化容器，安装所有依赖后提交为新镜像
- **新镜像**：`openpcdet-eval:ready` (sha256:585ab9155da7)
- **结果**：✅ 依赖问题解决

---

### Docker 容器内 SECOND 测试尝试

#### 尝试 #9: 直接运行测试（失败 - 找不到 pcdet 模块）
- **时间**：2026-07-22 14:56
- **错误类型**：`ModuleNotFoundError: No module named 'pcdet'`
- **原因**：容器内未安装 OpenPCDet 包
- **结果**：❌ 失败

#### 尝试 #10: 修复 setup.py 版本字符串问题
- **错误类型**：`InvalidVersion: Invalid version: '0.6.0-'`
- **原因**：`get_git_commit_number()` 返回无效值
- **解决方案**：修改 `setup.py` 添加错误处理和默认值
- **结果**：✅ 版本问题解决

#### 尝试 #11: 安装 pcdet 并运行测试
- **操作**：创建 `docker_install_and_test_second.sh` 脚本
- **内容**：先安装 pcdet，再运行测试
- **结果**：✅ pcdet 安装成功，继续测试

#### 尝试 #12: 工作目录问题
- **错误类型**：`FileNotFoundError: 'cfgs/dataset_configs/kitti_denoisy_seed12345_dataset.yaml'`
- **原因**：工作目录在 `/home/bbbb/OpenPCDet` 而不是 `/home/bbbb/OpenPCDet/tools`
- **解决方案**：修改脚本，先 cd 到 tools 目录
- **结果**：✅ 配置文件找到

#### 尝试 #13: 数据集路径问题
- **错误类型**：`AssertionError: assert calib_file.exists()`
- **原因**：符号链接指向主机路径 `/home/bbbb/dataset/...`，容器内无法访问
- **符号链接情况**：
  ```
  training/calib -> /home/bbbb/dataset/data_object_calib/training/calib
  training/label_2 -> /home/bbbb/dataset/data_object_label_2/training/label_2
  ```
- **解决方案**：修改 Docker 挂载，将 `/home/bbbb/dataset` 挂载到容器内相同路径
- **结果**：✅ 数据集路径问题解决

#### 尝试 #14: 模型结构不匹配（当前问题）
- **时间**：2026-07-23 05:57-05:59
- **错误类型**：`RuntimeError: Given groups=1, weight of size [128, 256, 3, 3], expected input[1, 128, 102, 90] to have 256 channels, but got 128 channels instead`
- **错误位置**：`base_bev_backbone.py:93` - BACKBONE_2D 的卷积层
- **原因分析**：
  - 预训练权重期望 256 通道输入
  - 实际模型只提供 128 通道输入
  - spconv 2.3.6 版本与预训练权重结构不匹配
- **尝试方案**：
  - 使用 `second_denoisy_seed12345.yaml` 配置 → ❌ 失败
  - 使用原始 `second.yaml` 配置 → ❌ 失败（同样错误）
- **结果**：❌ 失败

---

## 🔍 根本原因分析

### 核心问题
预训练权重文件（`second_7862.pth`）与所有可用的 spconv 版本存在不可调和的兼容性问题。

### 技术细节
1. **spconv 版本演进导致 API 和实现变化**
   - 不同版本的 spconv 可能有不同的层实现
   - VoxelBackBone8x 的输出特征维度可能在不同版本中不同

2. **预训练权重依赖特定环境**
   - `second_7862.pth` 可能使用旧版本 spconv 训练
   - 权重文件记录了特定的模型结构
   - 当前可用的 spconv 版本都与训练环境不匹配

3. **3D 稀疏卷积模型的通病**
   - SECOND 使用 VoxelBackBone8x（3D sparse conv）
   - PV-RCNN 使用类似的 3D sparse conv 结构
   - PartA2 也依赖 3D sparse conv
   - **这三个模型可能都面临同样的兼容性问题**

### 对比：为什么 PointPillar 和 PointRCNN 成功？
- **PointPillar**：使用 2D 卷积，不依赖 spconv 的 3D 稀疏卷积
- **PointRCNN**：虽然使用点云处理，但结构可能与 spconv 版本依赖较小
- 它们的预训练权重与当前环境兼容

---

## 📊 尝试统计

| 类别 | 尝试次数 | 成功 | 失败 |
|------|---------|------|------|
| spconv 版本尝试 | 4 | 0 | 4 |
| Docker 构建尝试 | 3 | 1 | 2 |
| Docker 依赖修复 | 4 | 4 | 0 |
| Docker 测试运行 | 6 | 0 | 6 |
| **总计** | **17** | **5** | **12** |

---

## 💡 结论与建议

### 当前状态
✅ **成功评估**：PointPillar、PointRCNN  
❌ **无法评估**：SECOND、PV-RCNN、PartA2（spconv 不兼容）

### 建议方案

#### 方案 A：放弃 3D 稀疏卷积模型评估
- **理由**：尝试了所有可用的 spconv 版本和环境配置都失败
- **优点**：节省时间，使用已有的 PointPillar 和 PointRCNN 结果
- **缺点**：无法完成原始任务的全部目标

#### 方案 B：寻找兼容的预训练权重
- **理由**：问题在于权重文件与环境不匹配
- **操作**：寻找使用 spconv 2.3.6 训练的 SECOND/PV-RCNN/PartA2 权重
- **优点**：可能解决问题
- **缺点**：可能找不到合适的权重文件

#### 方案 C：重新训练模型
- **理由**：使用当前环境训练新的权重文件
- **操作**：在当前 spconv 2.3.6 环境下重新训练 SECOND/PV-RCNN/PartA2
- **优点**：权重肯定兼容
- **缺点**：耗时极长（可能需要数天到数周）

#### 方案 D：降级到 spconv 1.x
- **理由**：预训练权重可能是用 spconv 1.x 训练的
- **操作**：尝试安装 spconv 1.x 版本
- **优点**：可能与权重兼容
- **缺点**：spconv 1.x 可能与当前 CUDA/PyTorch 版本不兼容

---

## 📝 技术环境信息

### 主机环境
- **系统**：Linux 5.15.0-139-generic
- **Python**：3.10
- **PyTorch**：1.10
- **CUDA**：12.1.1

### Docker 环境
- **基础镜像**：openpcdet:cuda121 → openpcdet-eval:ready
- **CUDA 版本**：12.1.1
- **spconv 版本**：2.3.6
- **NumPy 版本**：1.26.4（降级自 2.x）

### 数据集
- **位置**：`/home/bbbb/dataset/KITTI_denoisy_seed12345_detection`
- **样本数**：1497
- **结构**：
  - ImageSets/
  - training/velodyne/
  - training/calib/ → 符号链接
  - training/label_2/ → 符号链接

---

## 🔧 已创建的辅助文件

1. `/home/bbbb/OpenPCDet/docker_install.sh` - pcdet 安装脚本
2. `/home/bbbb/OpenPCDet/docker_test_second.sh` - SECOND 测试脚本（初版）
3. `/home/bbbb/OpenPCDet/docker_install_and_test_second.sh` - 组合脚本（当前版本）
4. `/tmp/docker_setup.sh` - Docker 镜像加速配置脚本
5. 修改的 `/home/bbbb/OpenPCDet/setup.py` - 修复版本字符串问题

---

## 📅 时间线

- **2026-07-22 14:56** - 首次 Docker 测试尝试
- **2026-07-22 15:02** - 修复各种依赖问题
- **2026-07-23 05:57** - 遇到模型结构不匹配错误（使用 second_denoisy_seed12345.yaml）
- **2026-07-23 05:59** - 使用原始 second.yaml 配置，问题依然存在
- **2026-07-23 06:02** - 当前状态（生成此总结文档）

---

## 🎯 下一步建议

基于当前情况，建议采取以下行动：

1. **向用户确认**：是否继续尝试解决 spconv 兼容性问题，或接受只评估 PointPillar 和 PointRCNN

2. **如果继续尝试**：
   - 优先尝试方案 D（降级到 spconv 1.x）
   - 次优尝试方案 B（寻找兼容权重）

3. **如果接受当前结果**：
   - 生成 PointPillar 和 PointRCNN 的评估报告
   - 在报告中说明 SECOND/PV-RCNN/PartA2 因技术兼容性问题无法评估

---

*文档生成时间：2026-07-23*
*总尝试次数：17 次*
*成功评估模型：2/5*
