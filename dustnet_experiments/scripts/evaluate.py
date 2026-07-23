#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json

from experiment_lib import DEFAULT_CONFIG, load_config, run_experiment


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one unified KITTI experiment.")
    parser.add_argument("--model", required=True)
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--gpu", default="0")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG))
    parser.add_argument("--force", action="store_true", help="Run even when a completed log exists.")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    result = run_experiment(
        load_config(args.config),
        args.model,
        args.dataset,
        gpu=args.gpu,
        force=args.force,
        dry_run=args.dry_run,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

