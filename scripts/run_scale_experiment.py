from __future__ import annotations

from pathlib import Path
from statistics import median, quantiles
from time import perf_counter
from typing import Annotated

import pandas as pd
import typer

from reward_lab.runners import run_sweep


app = typer.Typer()


def _p95(values: list[float]) -> float:
    if not values:
        return 0.0
    if len(values) < 20:
        return max(values)
    return quantiles(values, n=20)[18]


def _run_once(backend: str, n_tasks: int, n_rollouts: int) -> dict[str, float | int | str]:
    startup_sec = 0.0
    if backend == "ray":
        import ray

        ray.shutdown()
        start = perf_counter()
        ray.init(ignore_reinit_error=True)
        startup_sec = perf_counter() - start
    start = perf_counter()
    records = run_sweep(backend=backend, n_tasks=n_tasks, n_rollouts=n_rollouts)
    wall_time_sec = perf_counter() - start
    runtimes = [float(record.get("runtime_sec", 0.0)) for record in records]
    return {
        "backend": backend,
        "n_tasks": n_tasks,
        "n_rollouts": n_rollouts,
        "rollouts": len(records),
        "ray_startup_sec": startup_sec,
        "wall_time_sec": wall_time_sec,
        "rollouts_per_sec": len(records) / wall_time_sec if wall_time_sec > 0 else 0.0,
        "p50_rollout_runtime_sec": median(runtimes) if runtimes else 0.0,
        "p95_rollout_runtime_sec": _p95(runtimes),
    }


@app.command()
def main(
    output: Annotated[str, typer.Option("--output")] = "outputs/scale_curve.csv",
    n_tasks: Annotated[int, typer.Option("--n-tasks")] = 5,
    rollout_counts: Annotated[str, typer.Option("--rollout-counts")] = "1,3,10",
    include_local: Annotated[bool, typer.Option("--include-local/--ray-only")] = True,
) -> None:
    rows = []
    counts = [int(item.strip()) for item in rollout_counts.split(",") if item.strip()]
    for n_rollouts in counts:
        if include_local:
            rows.append(_run_once("local", n_tasks, n_rollouts))
        rows.append(_run_once("ray", n_tasks, n_rollouts))
    df = pd.DataFrame(rows)
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)
    print(df.to_string(index=False))
    print(f"Wrote {output}.")


if __name__ == "__main__":
    app()

