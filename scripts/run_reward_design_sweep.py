from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from reward_lab.evals.reward_designs import load_reward_designs
from reward_lab.runners import run_sweep


app = typer.Typer()


@app.command()
def main(
    backend: Annotated[str, typer.Option("--backend")] = "ray",
    reward_config: Annotated[str, typer.Option("--reward-config")] = "configs/reward_designs.yaml",
    output: Annotated[str, typer.Option("--output")] = "outputs/reward_design_sweep.jsonl",
    n_tasks: Annotated[int, typer.Option("--n-tasks")] = 5,
    n_rollouts: Annotated[int, typer.Option("--n-rollouts")] = 3,
) -> None:
    designs = list(load_reward_designs(reward_config).keys())
    records = run_sweep(
        backend=backend,
        n_tasks=n_tasks,
        n_rollouts=n_rollouts,
        reward_designs=designs,
        reward_config_path=reward_config,
    )
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record) + "\n")
    print(f"Wrote {len(records)} reward-design sweep rollouts to {output}.")


if __name__ == "__main__":
    app()

