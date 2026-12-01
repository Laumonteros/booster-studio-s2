"""Run main and PR #24 sequentially, retrying only unfinished match slots."""

import argparse
import json
from pathlib import Path
import subprocess
import sys


MAX_RETRIES = 3


def run_cohort(label, checkout, package, opponent, output, work, count=16):
    harness = checkout / "scripts/run_team_batch.py"
    pending = list(range(1, count + 1))
    finished = {}
    retry = 0
    while pending:
        if retry > MAX_RETRIES:
            raise RuntimeError(f"{label}: exhausted {MAX_RETRIES} retry batches; unfinished slots: {pending}")
        batch = f"{label}-retry-{retry:02}" if retry else label
        batch_output = output / batch
        if batch_output.exists() or batch_output.is_symlink():
            raise FileExistsError(f"{batch}: output path already exists: {batch_output}")
        print(f"{batch}: running slots {pending}", flush=True)
        command = [sys.executable, "-u", str(harness), "--package", str(package),
                   "--opponent-package", str(opponent), "--matches", str(count),
                   "--workers", "1", "--no-capture", "--batch", batch,
                   "--output", str(output), "--work", str(work)]
        if retry:
            command += ["--match-indices", *map(str, pending)]
        status = subprocess.run(command, cwd=checkout).returncode
        summary = batch_output / "summary.json"
        if not summary.is_file():
            raise RuntimeError(f"{batch}: harness exited {status} without a summary; cannot reconcile results")
        rows = json.loads(summary.read_text())
        by_name = {row["match"]: row for row in rows}
        expected = {f"match-{slot:02}": slot for slot in pending}
        if len(by_name) != len(rows) or by_name.keys() != expected.keys():
            raise RuntimeError(f"{batch}: summary did not account for exactly the requested slots")
        for name, slot in expected.items():
            row = by_name[name]
            if row["status"] == "finished":
                if (row["regular_seconds"], row["end_reason"], row["side"]) != (
                    600, "time_expired", "home" if slot % 2 else "away"
                ):
                    raise RuntimeError(f"{batch}/{name}: unexpected regulation result or side")
                finished[slot] = dict(row, batch=batch)
        pending = [slot for slot in pending if slot not in finished]
        retry += 1
    results = [finished[slot] for slot in sorted(finished)]
    (output / label / "consolidated-summary.json").write_text(json.dumps(results, indent=2) + "\n")
    print(f"{label}: {len(results)}/{count} regulation matches finished across {retry} batch(es)", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("main-checkout", "pr24-checkout", "main-package", "pr24-package",
                 "opponent-package", "output", "work"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()
    for name in ("main_checkout", "pr24_checkout", "main_package", "pr24_package",
                 "opponent_package", "output", "work"):
        setattr(args, name, getattr(args, name).resolve())
    for label, checkout, package in (
        ("main-vs-yyc", args.main_checkout, args.main_package),
        ("pr24-vs-yyc", args.pr24_checkout, args.pr24_package),
    ):
        run_cohort(label, checkout, package, args.opponent_package, args.output, args.work)


if __name__ == "__main__":
    main()
