#!/usr/bin/env python3
from __future__ import annotations

import argparse
import pickle
from pathlib import Path

from experiment_lib import DEFAULT_CONFIG, latest_complete_log, load_config


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate datasets, weights, split, and results.")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG))
    parser.add_argument(
        "--require-results",
        action="store_true",
        help="Also require one completed evaluation log for all 15 experiments.",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    project = Path(config["project"]["root"])
    errors: list[str] = []

    python = Path(config["project"]["python"])
    common_info = Path(config["project"]["common_info"])
    if not python.is_file():
        errors.append(f"Python does not exist: {python}")
    if not common_info.is_file():
        errors.append(f"Common info does not exist: {common_info}")
        frame_ids = []
    else:
        with common_info.open("rb") as stream:
            infos = pickle.load(stream)
        frame_ids = [str(info["point_cloud"]["lidar_idx"]) for info in infos]
        expected = config["project"]["sample_count"]
        if len(frame_ids) != expected:
            errors.append(f"Common info has {len(frame_ids)} samples; expected {expected}")
        if len(frame_ids) != len(set(frame_ids)):
            errors.append("Common info contains duplicate frame ids")

    for model_key, model in config["models"].items():
        cfg = project / "tools" / model["config"]
        checkpoint = project / model["checkpoint"]
        if not cfg.is_file():
            errors.append(f"{model_key} config does not exist: {cfg}")
        if not checkpoint.is_file():
            errors.append(f"{model_key} checkpoint does not exist: {checkpoint}")

    for dataset_key, dataset in config["datasets"].items():
        root = Path(dataset["data_path"])
        velodyne = root / "training" / "velodyne"
        if not velodyne.is_dir():
            errors.append(f"{dataset_key} velodyne directory does not exist: {velodyne}")
            continue
        missing = [frame_id for frame_id in frame_ids if not (velodyne / f"{frame_id}.bin").is_file()]
        if missing:
            errors.append(
                f"{dataset_key} is missing {len(missing)} common frames; first: {missing[0]}"
            )

    completed = 0
    for model_key in config["models"]:
        for dataset_key in config["datasets"]:
            log = latest_complete_log(config, model_key, dataset_key)
            if log:
                completed += 1
            elif args.require_results:
                errors.append(f"Missing completed result: {model_key}/{dataset_key}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        raise SystemExit(f"Validation failed with {len(errors)} error(s).")

    print(
        f"Validation passed: {len(config['models'])} models, "
        f"{len(config['datasets'])} datasets, {len(frame_ids)} common frames, "
        f"{completed}/15 completed results."
    )


if __name__ == "__main__":
    main()
