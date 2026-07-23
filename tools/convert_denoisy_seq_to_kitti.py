#!/usr/bin/env python3
"""
将KITTI_denoisy_seed12345从序列格式转换为KITTI detection格式
"""
import numpy as np
from pathlib import Path
import shutil
from tqdm import tqdm
import os

# 源路径（序列格式）
source_path = Path('/home/bbbb/dataset/KITTI_denoisy_seed12345/sequences/0000_kitti')
velodyne_src = source_path / 'velodyne'
labels_src = source_path / 'labels'

# 目标路径（KITTI detection格式）
target_path = Path('/home/bbbb/dataset/KITTI_denoisy_seed12345_detection')
target_path.mkdir(exist_ok=True)

# 创建KITTI目录结构
training_dir = target_path / 'training'
velodyne_dst = training_dir / 'velodyne'
imageset_dir = target_path / 'ImageSets'

velodyne_dst.mkdir(parents=True, exist_ok=True)
imageset_dir.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("KITTI_denoisy_seed12345 序列格式 -> Detection格式转换")
print("=" * 60)
print(f"\n源路径: {source_path}")
print(f"目标路径: {target_path}\n")

# 获取所有点云文件
bin_files = sorted(velodyne_src.glob('*.bin'))
print(f"找到 {len(bin_files)} 个点云文件")

# 复制velodyne文件
print("\n复制点云文件...")
for bin_file in tqdm(bin_files):
    dst_bin = velodyne_dst / bin_file.name
    shutil.copy2(bin_file, dst_bin)

print(f"✓ 复制完成: {len(bin_files)} 个文件")

# 创建软链接到原始KITTI的calib和label_2
print("\n创建软链接...")
calib_link = training_dir / 'calib'
label_link = training_dir / 'label_2'

# 原始KITTI数据路径
orig_calib = Path('/home/bbbb/dataset/data_object_calib/training/calib')
orig_label = Path('/home/bbbb/dataset/data_object_label_2/training/label_2')

if calib_link.exists():
    calib_link.unlink()
if label_link.exists():
    label_link.unlink()

os.symlink(orig_calib, calib_link)
os.symlink(orig_label, label_link)

print(f"✓ calib -> {orig_calib}")
print(f"✓ label_2 -> {orig_label}")

# 创建ImageSets文件（train.txt, val.txt, trainval.txt）
print("\n创建ImageSets文件...")
indices = [f"{i:06d}" for i in range(len(bin_files))]

# trainval包含所有样本
trainval_file = imageset_dir / 'trainval.txt'
with open(trainval_file, 'w') as f:
    f.write('\n'.join(indices))
print(f"✓ trainval.txt: {len(indices)} 样本")

# train使用前80%
split_idx = int(len(indices) * 0.8)
train_indices = indices[:split_idx]
val_indices = indices[split_idx:]

train_file = imageset_dir / 'train.txt'
with open(train_file, 'w') as f:
    f.write('\n'.join(train_indices))
print(f"✓ train.txt: {len(train_indices)} 样本")

val_file = imageset_dir / 'val.txt'
with open(val_file, 'w') as f:
    f.write('\n'.join(val_indices))
print(f"✓ val.txt: {len(val_indices)} 样本")

print("\n" + "=" * 60)
print("转换完成！")
print("=" * 60)
print(f"\n目标数据集路径: {target_path}")
print(f"训练集: {len(train_indices)} 样本")
print(f"验证集: {len(val_indices)} 样本")
print(f"总计: {len(indices)} 样本")
print("\n下一步: 运行 create_kitti_infos.py 生成pkl文件")
