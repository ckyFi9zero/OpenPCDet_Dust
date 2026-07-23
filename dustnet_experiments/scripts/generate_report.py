#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from experiment_lib import DEFAULT_CONFIG, EXPERIMENT_DIR, collect_all, load_config, write_csv


CLASSES = (
    ("Car", "0.7"),
    ("Pedestrian", "0.5"),
    ("Cyclist", "0.5"),
)


def fmt(value: float) -> str:
    return f"{value:.2f}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate the unified Markdown report.")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG))
    parser.add_argument(
        "--output",
        default=str(EXPERIMENT_DIR / "reports" / "evaluation.md"),
    )
    parser.add_argument(
        "--csv",
        default=str(EXPERIMENT_DIR / "results" / "metrics.csv"),
    )
    args = parser.parse_args()

    config = load_config(args.config)
    rows = collect_all(config)
    write_csv(rows, Path(args.csv))
    lookup = {
        (row["model_key"], row["dataset_key"], row["class"]): row for row in rows
    }

    lines = [
        "# DustNet KITTI 三数据集五模型统一评估",
        "",
        "本报告由 `scripts/generate_report.py` 从 OpenPCDet 完整日志自动生成。",
        "",
        "## 评估口径",
        "",
        f"- 共同验证集：{config['project']['sample_count']} 帧（005984–007480）",
        "- 数据版本：Original / Noisy / Denoised",
        "- 主指标：KITTI 3D AP_R40",
        "- IoU：Car 0.7；Pedestrian、Cyclist 0.5",
        "- 数值顺序：Easy / Moderate / Hard",
        "",
    ]

    for class_name, iou in CLASSES:
        lines.extend(
            [
                f"## {class_name} 3D AP_R40（IoU={iou}）",
                "",
                "| 模型 | 数据 | Easy | Moderate | Hard |",
                "|---|---|---:|---:|---:|",
            ]
        )
        for model_key, model_cfg in config["models"].items():
            for dataset_key, dataset_cfg in config["datasets"].items():
                row = lookup[(model_key, dataset_key, class_name)]
                lines.append(
                    f"| {model_cfg['name']} | {dataset_cfg['name']} | "
                    f"{fmt(row['3d_easy'])} | {fmt(row['3d_moderate'])} | "
                    f"{fmt(row['3d_hard'])} |"
                )
        lines.append("")

    lines.extend(
        [
            "## Denoised 相对 Noisy 的提升",
            "",
            "使用 Moderate 3D AP_R40，正值表示去噪有效。",
            "",
            "| 模型 | Car | Pedestrian | Cyclist | 三类平均 |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    gains: dict[str, list[float]] = {}
    for model_key, model_cfg in config["models"].items():
        values = [
            lookup[(model_key, "denoised", class_name)]["3d_moderate"]
            - lookup[(model_key, "noisy", class_name)]["3d_moderate"]
            for class_name, _ in CLASSES
        ]
        gains[model_key] = values
        lines.append(
            f"| {model_cfg['name']} | {values[0]:+.2f} | {values[1]:+.2f} | "
            f"{values[2]:+.2f} | {sum(values) / len(values):+.2f} |"
        )

    lines.extend(
        [
            "",
            "## Denoised 与 Original 的差距",
            "",
            "使用 Moderate 3D AP_R40，正值表示 Denoised 超过 Original。",
            "",
            "| 模型 | Car | Pedestrian | Cyclist |",
            "|---|---:|---:|---:|",
        ]
    )
    for model_key, model_cfg in config["models"].items():
        values = [
            lookup[(model_key, "denoised", class_name)]["3d_moderate"]
            - lookup[(model_key, "original", class_name)]["3d_moderate"]
            for class_name, _ in CLASSES
        ]
        lines.append(
            f"| {model_cfg['name']} | {values[0]:+.2f} | {values[1]:+.2f} | "
            f"{values[2]:+.2f} |"
        )

    lines.extend(
        [
            "",
            "## Final recall",
            "",
            "| 模型 | 数据 | 0.3 | 0.5 | 0.7 |",
            "|---|---|---:|---:|---:|",
        ]
    )
    for model_key, model_cfg in config["models"].items():
        for dataset_key, dataset_cfg in config["datasets"].items():
            row = lookup[(model_key, dataset_key, "Car")]
            lines.append(
                f"| {model_cfg['name']} | {dataset_cfg['name']} | "
                f"{row['recall_0.3']:.4f} | {row['recall_0.5']:.4f} | "
                f"{row['recall_0.7']:.4f} |"
            )

    lines.extend(["", "## 日志索引", ""])
    project_root = Path(config["project"]["root"])
    for model_key, model_cfg in config["models"].items():
        lines.append(f"### {model_cfg['name']}")
        lines.append("")
        for dataset_key, dataset_cfg in config["datasets"].items():
            log = Path(lookup[(model_key, dataset_key, "Car")]["log"])
            try:
                display = log.relative_to(project_root)
            except ValueError:
                display = log
            lines.append(f"- {dataset_cfg['name']}：`{display}`")
        lines.append("")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"Generated {output} from {len(rows)} metric rows.")


if __name__ == "__main__":
    main()

