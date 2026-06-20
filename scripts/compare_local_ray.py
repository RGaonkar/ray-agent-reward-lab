from __future__ import annotations

import hashlib
import json
from pathlib import Path
from time import perf_counter
from typing import Annotated

import pandas as pd
import typer

from reward_lab.runners import run_sweep


app = typer.Typer()


KEYS = ("base_task_id", "mutation", "policy", "reward_design", "seed")


def _canonical(records: list[dict]) -> list[dict]:
    stripped = []
    for record in records:
        item = {
            "base_task_id": record["base_task_id"],
            "mutation": record["mutation"]["kind"],
            "policy": record["policy"],
            "reward_design": record["reward_design"],
            "seed": record["seed"],
            "reward": record["reward"],
            "final_report": record["final_report"],
            "n_steps": record["n_steps"],
            "trajectory": record["trajectory"],
        }
        stripped.append(item)
    return sorted(stripped, key=lambda row: tuple(str(row[key]) for key in KEYS))


def _digest(records: list[dict]) -> str:
    payload = json.dumps(_canonical(records), sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


@app.command()
def main(
    output: Annotated[str, typer.Option("--output")] = "outputs/local_vs_ray.csv",
    n_tasks: Annotated[int, typer.Option("--n-tasks")] = 5,
    n_rollouts: Annotated[int, typer.Option("--n-rollouts")] = 3,
) -> None:
    rows = []
    results = {}
    for backend in ["local", "ray"]:
        start = perf_counter()
        records = run_sweep(backend=backend, n_tasks=n_tasks, n_rollouts=n_rollouts)
        wall_time = perf_counter() - start
        results[backend] = records
        rows.append(
            {
                "backend": backend,
                "rollouts": len(records),
                "wall_time_sec": wall_time,
                "rollouts_per_sec": len(records) / wall_time if wall_time > 0 else 0.0,
                "digest": _digest(records),
            }
        )
    rows.append(
        {
            "backend": "equivalence",
            "rollouts": len(results["local"]),
            "wall_time_sec": 0.0,
            "rollouts_per_sec": 0.0,
            "digest": str(_digest(results["local"]) == _digest(results["ray"])),
        }
    )
    df = pd.DataFrame(rows)
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)
    print(df.to_string(index=False))
    print(f"Wrote {output}.")


if __name__ == "__main__":
    app()

