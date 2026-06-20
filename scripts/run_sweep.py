from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from reward_lab.runners import run_sweep
from reward_lab.models import ModelPolicyConfig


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
    tasks_config: Annotated[str | None, typer.Option("--tasks-config")] = None,
    suites: Annotated[str, typer.Option("--suites")] = "",
    model_endpoint: Annotated[str | None, typer.Option("--model-endpoint")] = None,
    model_name: Annotated[str | None, typer.Option("--model-name")] = None,
    model_api_key: Annotated[str | None, typer.Option("--model-api-key")] = None,
    model_checkpoint: Annotated[str, typer.Option("--model-checkpoint")] = "mock_base",
    live_model: Annotated[bool, typer.Option("--live-model/--mock-model")] = False,
    ray_num_cpus: Annotated[float | None, typer.Option("--ray-num-cpus")] = None,
    ray_num_gpus: Annotated[float | None, typer.Option("--ray-num-gpus")] = None,
    ray_max_retries: Annotated[int, typer.Option("--ray-max-retries")] = 1,
    ray_actor_max_restarts: Annotated[int, typer.Option("--ray-actor-max-restarts")] = 0,
    ray_actor_max_task_retries: Annotated[int, typer.Option("--ray-actor-max-task-retries")] = 0,
    ray_num_workers: Annotated[int, typer.Option("--ray-num-workers")] = 4,
) -> None:
    policy_list = [item.strip() for item in policies.split(",") if item.strip()]
    design_list = [item.strip() for item in reward_designs.split(",") if item.strip()]
    mutation_list = [item.strip() for item in mutations.split(",") if item.strip()]
    suite_list = [item.strip() for item in suites.split(",") if item.strip()] or None
    model_config = ModelPolicyConfig(
        endpoint=model_endpoint,
        model=model_name,
        api_key=model_api_key,
        checkpoint=model_checkpoint,
        use_mock=not live_model,
    )
    records = run_sweep(
        backend=backend,
        n_tasks=n_tasks,
        n_rollouts=n_rollouts,
        policies=policy_list,  # type: ignore[arg-type]
        reward_designs=design_list,  # type: ignore[arg-type]
        mutations=mutation_list,
        reward_config_path=reward_config,
        tasks_path=tasks_config,
        suites=suite_list,
        model_config=model_config,
        ray_num_cpus=ray_num_cpus,
        ray_num_gpus=ray_num_gpus,
        ray_max_retries=ray_max_retries,
        ray_actor_max_restarts=ray_actor_max_restarts,
        ray_actor_max_task_retries=ray_actor_max_task_retries,
        ray_num_workers=ray_num_workers,
    )
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record) + "\n")
    console.print(f"Wrote {len(records)} rollouts to {output} using backend={backend}.")


if __name__ == "__main__":
    app()
