#!/usr/bin/env python3
from __future__ import annotations

import csv
import os
import re
import subprocess
from pathlib import Path
from typing import Any

import yaml


EXPERIMENT_DIR = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = EXPERIMENT_DIR / "configs" / "experiment.yaml"


def load_config(path: str | Path = DEFAULT_CONFIG) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as stream:
        config = yaml.safe_load(stream)
    return config


def validate_selection(config: dict[str, Any], model: str, dataset: str) -> None:
    if model not in config["models"]:
        raise ValueError(f"Unknown model {model!r}; choose from {', '.join(config['models'])}")
    if dataset not in config["datasets"]:
        raise ValueError(f"Unknown dataset {dataset!r}; choose from {', '.join(config['datasets'])}")


def output_tag(config: dict[str, Any], model: str, dataset: str) -> str:
    model_cfg = config["models"][model]
    return model_cfg.get("dataset_output_tags", {}).get(
        dataset, config["datasets"][dataset]["output_tag"]
    )


def result_dir(config: dict[str, Any], model: str, dataset: str) -> Path:
    project = Path(config["project"]["root"])
    model_cfg = config["models"][model]
    return (
        project
        / "output"
        / "kitti_models"
        / model_cfg["output_name"]
        / output_tag(config, model, dataset)
        / "eval"
        / f"epoch_{model_cfg['epoch']}"
        / "val"
        / "default"
    )


def latest_complete_log(config: dict[str, Any], model: str, dataset: str) -> Path | None:
    logs = sorted(result_dir(config, model, dataset).glob("log_eval_*.txt"), reverse=True)
    for log in logs:
        if "Evaluation done." in log.read_text(encoding="utf-8", errors="replace"):
            return log
    return None


def build_command(
    config: dict[str, Any], model: str, dataset: str
) -> tuple[list[str], dict[str, str], Path]:
    validate_selection(config, model, dataset)
    project_cfg = config["project"]
    model_cfg = config["models"][model]
    dataset_cfg = config["datasets"][dataset]
    project = Path(project_cfg["root"])
    tools_dir = project / "tools"

    command = [
        project_cfg["python"],
        "test.py",
        "--cfg_file",
        model_cfg["config"],
        "--batch_size",
        str(project_cfg["batch_size"]),
        "--workers",
        str(project_cfg["workers"]),
        "--ckpt",
        str(project / model_cfg["checkpoint"]),
        "--extra_tag",
        output_tag(config, model, dataset),
        "--set",
        "DATA_CONFIG.DATA_PATH",
        dataset_cfg["data_path"],
        "DATA_CONFIG.INFO_PATH.test",
        project_cfg["common_info"],
    ]

    conda_prefix = project_cfg["conda_prefix"]
    env = os.environ.copy()
    env["CUDA_HOME"] = conda_prefix
    env["PATH"] = f"{conda_prefix}/bin:/usr/bin:/bin"
    torch_lib = f"{conda_prefix}/lib/python3.11/site-packages/torch/lib"
    existing_ld = env.get("LD_LIBRARY_PATH")
    env["LD_LIBRARY_PATH"] = (
        f"{conda_prefix}/lib:{torch_lib}:{existing_ld}"
        if existing_ld
        else f"{conda_prefix}/lib:{torch_lib}"
    )
    return command, env, tools_dir


def run_experiment(
    config: dict[str, Any],
    model: str,
    dataset: str,
    gpu: str,
    force: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    complete_log = latest_complete_log(config, model, dataset)
    if complete_log and not force and not dry_run:
        return {"status": "skipped", "model": model, "dataset": dataset, "log": str(complete_log)}

    command, env, cwd = build_command(config, model, dataset)
    env["CUDA_VISIBLE_DEVICES"] = str(gpu)
    if dry_run:
        return {
            "status": "dry-run",
            "model": model,
            "dataset": dataset,
            "cwd": str(cwd),
            "command": command,
            "gpu": str(gpu),
            "existing_log": str(complete_log) if complete_log else None,
        }

    subprocess.run(command, cwd=cwd, env=env, check=True)
    complete_log = latest_complete_log(config, model, dataset)
    if complete_log is None:
        raise RuntimeError(f"Evaluation exited successfully but no completed log was found: {model}/{dataset}")
    return {"status": "completed", "model": model, "dataset": dataset, "log": str(complete_log)}


def _triple(pattern: str, text: str) -> list[float]:
    match = re.search(pattern, text)
    if not match:
        raise ValueError(f"Metric pattern not found: {pattern}")
    return [float(value) for value in match.groups()]


def parse_log(log: Path) -> dict[str, Any]:
    text = log.read_text(encoding="utf-8", errors="replace")
    sample_match = re.search(r"Total samples for KITTI dataset: (\d+)", text)
    if not sample_match:
        raise ValueError(f"Sample count not found in {log}")

    metrics: dict[str, Any] = {
        "log": str(log),
        "sample_count": int(sample_match.group(1)),
        "recall": {},
        "ap_r40": {},
    }
    for threshold in ("0.3", "0.5", "0.7"):
        recall = re.search(rf"recall_rcnn_{re.escape(threshold)}: ([0-9.]+)", text)
        if not recall:
            raise ValueError(f"Recall {threshold} not found in {log}")
        metrics["recall"][threshold] = float(recall.group(1))

    for class_name in ("Car", "Pedestrian", "Cyclist"):
        block_match = re.search(
            rf"{class_name} AP@[^\n]+:.*?{class_name} AP_R40@[^\n]+:\n"
            rf"(.*?)(?=\n(?:Car|Pedestrian|Cyclist) AP@|\Z)",
            text,
            re.S,
        )
        if not block_match:
            raise ValueError(f"{class_name} AP_R40 block not found in {log}")
        block = block_match.group(1)
        metrics["ap_r40"][class_name] = {
            metric: _triple(
                rf"{metric}\s+AP:([0-9.]+), ([0-9.]+), ([0-9.]+)", block
            )
            for metric in ("bbox", "bev", "3d")
        }
    return metrics


def collect_all(config: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for model_key, model_cfg in config["models"].items():
        for dataset_key, dataset_cfg in config["datasets"].items():
            log = latest_complete_log(config, model_key, dataset_key)
            if log is None:
                raise FileNotFoundError(f"No completed result for {model_key}/{dataset_key}")
            parsed = parse_log(log)
            if parsed["sample_count"] != config["project"]["sample_count"]:
                raise ValueError(
                    f"{model_key}/{dataset_key} has {parsed['sample_count']} samples; "
                    f"expected {config['project']['sample_count']}"
                )
            for class_name, class_metrics in parsed["ap_r40"].items():
                rows.append(
                    {
                        "model_key": model_key,
                        "model": model_cfg["name"],
                        "dataset_key": dataset_key,
                        "dataset": dataset_cfg["name"],
                        "class": class_name,
                        "bbox_easy": class_metrics["bbox"][0],
                        "bbox_moderate": class_metrics["bbox"][1],
                        "bbox_hard": class_metrics["bbox"][2],
                        "bev_easy": class_metrics["bev"][0],
                        "bev_moderate": class_metrics["bev"][1],
                        "bev_hard": class_metrics["bev"][2],
                        "3d_easy": class_metrics["3d"][0],
                        "3d_moderate": class_metrics["3d"][1],
                        "3d_hard": class_metrics["3d"][2],
                        "recall_0.3": parsed["recall"]["0.3"],
                        "recall_0.5": parsed["recall"]["0.5"],
                        "recall_0.7": parsed["recall"]["0.7"],
                        "sample_count": parsed["sample_count"],
                        "log": parsed["log"],
                    }
                )
    return rows


CSV_FIELDS = [
    "model_key", "model", "dataset_key", "dataset", "class",
    "bbox_easy", "bbox_moderate", "bbox_hard",
    "bev_easy", "bev_moderate", "bev_hard",
    "3d_easy", "3d_moderate", "3d_hard",
    "recall_0.3", "recall_0.5", "recall_0.7",
    "sample_count", "log",
]


def write_csv(rows: list[dict[str, Any]], destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
