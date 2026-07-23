import yaml
from pathlib import Path
from easydict import EasyDict
import sys

# 添加OpenPCDet到路径
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pcdet.datasets.kitti.kitti_dataset import create_kitti_infos

if __name__ == '__main__':
    # 加载配置
    config_file = Path(__file__).parent / 'cfgs' / 'dataset_configs' / 'kitti_dataset.yaml'
    dataset_cfg = EasyDict(yaml.safe_load(open(config_file)))

    # 使用yaml中的DATA_PATH
    data_path = Path(dataset_cfg.DATA_PATH)
    save_path = data_path

    print(f'Data path: {data_path}')
    print(f'Save path: {save_path}')
    print(f'Creating KITTI infos...')

    create_kitti_infos(
        dataset_cfg=dataset_cfg,
        class_names=['Car', 'Pedestrian', 'Cyclist'],
        data_path=data_path,
        save_path=save_path,
        workers=4
    )

    print('Done!')
