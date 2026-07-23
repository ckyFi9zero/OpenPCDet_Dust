#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

from experiment_lib import DEFAULT_CONFIG, load_config, run_experiment


def run_gpu_queue(config, gpu, jobs, force, dry_run):
    results = []
    for model, dataset in jobs:
        result = run_experiment(config, model, dataset, gpu, force, dry_run)
        print(json.dumps(result, ensure_ascii=False), flush=True)
        results.append(result)
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Run all 5 x 3 unified KITTI experiments.")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG))
    parser.add_argument("--gpus", default="0,1", help="Comma-separated GPU ids.")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    config = load_config(args.config)
    gpus = [gpu.strip() for gpu in args.gpus.split(",") if gpu.strip()]
    if not gpus:
        raise SystemExit("At least one GPU id is required.")

    jobs = [
        (model, dataset)
        for model in config["models"]
        for dataset in config["datasets"]
    ]
    queues = {gpu: [] for gpu in gpus}
    for index, job in enumerate(jobs):
        queues[gpus[index % len(gpus)]].append(job)

    results = []
    with ThreadPoolExecutor(max_workers=len(gpus)) as executor:
        pending = {
            executor.submit(
                run_gpu_queue,
                config,
                gpu,
                queues[gpu],
                args.force,
                args.dry_run,
            ): gpu
            for gpu in gpus
        }
        for future in as_completed(pending):
            gpu = pending[future]
            try:
                results.extend(future.result())
            except Exception as exc:
                raise RuntimeError(f"Experiment queue failed on GPU {gpu}") from exc

    print(f"Finished {len(results)} experiments.")


if __name__ == "__main__":
    main()
