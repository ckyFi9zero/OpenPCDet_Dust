#!/usr/bin/env python3
"""
为KITTI_denoisy_seed12345_detection数据集生成info pkl文件
"""
import yaml
from pathlib import Path
from easydict import EasyDict
import sys

# 添加OpenPCDet到路径
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pcdet.datasets.kitti.kitti_dataset import create_kitti_infos

if __name__ == '__main__':
    # 数据集路径
    data_path = Path('/home/bbbb/dataset/KITTI_denoisy_seed12345_detection')
    save_path = data_path

    print('=' * 60)
    print('为KITTI_denoisy_seed12345_detection生成info文件')
    print('=' * 60)
    print(f'Data path: {data_path}')
    print(f'Save path: {save_path}')

    # 加载基础配置（只需要基本结构）
    config_file = Path(__file__).parent / 'cfgs' / 'dataset_configs' / 'kitti_dataset.yaml'
    dataset_cfg = EasyDict(yaml.safe_load(open(config_file)))

    # 覆盖数据路径
    dataset_cfg.DATA_PATH = str(data_path)

    print('\n开始创建KITTI infos...')
    create_kitti_infos(
        dataset_cfg=dataset_cfg,
        class_names=['Car', 'Pedestrian', 'Cyclist'],
        data_path=data_path,
        save_path=save_path,
        workers=4
    )

    print('\n' + '=' * 60)
    print('完成！')
    print('=' * 60)
    print(f'\n生成的文件:')
    print(f'  - {save_path}/kitti_infos_train.pkl')
    print(f'  - {save_path}/kitti_infos_val.pkl')
    print(f'  - {save_path}/kitti_infos_trainval.pkl')
