#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from experiment_lib import DEFAULT_CONFIG, EXPERIMENT_DIR, collect_all, load_config, write_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Collect all completed evaluation metrics.")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG))
    parser.add_argument(
        "--output", default=str(EXPERIMENT_DIR / "results" / "metrics.csv")
    )
    args = parser.parse_args()

    rows = collect_all(load_config(args.config))
    output = Path(args.output)
    write_csv(rows, output)
    print(json.dumps({"rows": len(rows), "output": str(output)}, ensure_ascii=False))


if __name__ == "__main__":
    main()

