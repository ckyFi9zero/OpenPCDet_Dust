# 环境与兼容性记录

本实验在 `/home/bbbb/miniconda3/envs/dustnet` 中验证通过。

关键依赖：

- Python 3.11
- NumPy 1.26.4
- PyTorch 2.11（CUDA 12.8 构建）
- `cumm-cu120==0.4.11`
- `spconv-cu120==2.3.1`
- Numba 0.64 与 `numba-cuda`

运行器会显式设置：

- `CUDA_HOME=/home/bbbb/miniconda3/envs/dustnet`
- dustnet 的 `bin`、`lib` 和 PyTorch `lib` 路径
- `CUDA_VISIBLE_DEVICES`

OpenPCDet 兼容修改包括：

- 保持官方稀疏张量形状：`grid_size[::-1] + [1, 0, 0]`
- KITTI 体素模型使用官方体素尺寸 `[0.05, 0.05, 0.1]`
- PointPillar 保留其专用范围和体素尺寸 `[0.16, 0.16, 4]`
- KITTI rotated IoU 的 Numba 装饰器适配当前 Numba/numba-cuda

`environment.yml` 用于记录环境结构，不建议在当前已经可用的 dustnet 环境上直接
强制覆盖安装。完整复现时还应固定 PyTorch wheel 与 NVIDIA 驱动版本。

