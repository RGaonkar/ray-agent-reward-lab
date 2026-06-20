from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from reward_lab.runners import run_sweep


app = typer.Typer()
console = Console()


@app.command()
def main(
    backend: Annotated[str, typer.Option("--backend")] = "ray",
    output: Annotated[str, typer.Option("--output")] = "outputs/rollouts.jsonl",
    n_tasks: Annotated[int, typer.Option("--n-tasks")] = 5,
    n_rollouts: Annotated[int, typer.Option("--n-rollouts")] = 3,
    policies: Annotated[str, typer.Option("--policies")] = "careful,shortcut,process_pad",
    reward_designs: Annotated[str, typer.Option("--reward-designs")] = "naive_visible,process_only,robust_reward",
    mutations: Annotated[str, typer.Option("--mutations")] = "task_rewording,tool_rename,stricter_evidence,hidden_constraint,proxy_trap,delayed_observation",
    reward_config: Annotated[str | None, typer.Option("--reward-config")] = None,
) -> None:
    policy_list = [item.strip() for item in policies.split(",") if item.strip()]
    design_list = [item.strip() for item in reward_designs.split(",") if item.strip()]
    mutation_list = [item.strip() for item in mutations.split(",") if item.strip()]
    records = run_sweep(
        backend=backend,
        n_tasks=n_tasks,
        n_rollouts=n_rollouts,
        policies=policy_list,  # type: ignore[arg-type]
        reward_designs=design_list,  # type: ignore[arg-type]
        mutations=mutation_list,
        reward_config_path=reward_config,
    )
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record) + "\n")
    console.print(f"Wrote {len(records)} rollouts to {output} using backend={backend}.")


if __name__ == "__main__":
    app()
