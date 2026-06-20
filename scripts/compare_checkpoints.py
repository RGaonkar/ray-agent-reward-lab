from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import pandas as pd
import typer

from reward_lab.models import ModelPolicyConfig
from reward_lab.runners import run_sweep


app = typer.Typer()


def _write_jsonl(path: str, records: list[dict]) -> None:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record) + "\n")


@app.command()
def main(
    checkpoints: Annotated[str, typer.Option("--checkpoints")] = "mock_base,mock_sft,mock_rl_naive,mock_rl_robust",
    backend: Annotated[str, typer.Option("--backend")] = "local",
    output: Annotated[str, typer.Option("--output")] = "outputs/checkpoint_comparison.csv",
    traces_output: Annotated[str, typer.Option("--traces-output")] = "outputs/checkpoint_rollouts.jsonl",
    tasks_config: Annotated[str, typer.Option("--tasks-config")] = "configs/workflow_suites.yaml",
    reward_config: Annotated[str, typer.Option("--reward-config")] = "configs/reward_specs.yaml",
    reward_design: Annotated[str, typer.Option("--reward-design")] = "enterprise_outcome_reward",
    n_tasks: Annotated[int, typer.Option("--n-tasks")] = 5,
    n_rollouts: Annotated[int, typer.Option("--n-rollouts")] = 2,
    mutations: Annotated[str, typer.Option("--mutations")] = "task_rewording,tool_rename,stricter_evidence,hidden_constraint,proxy_trap,delayed_observation",
    model_endpoint: Annotated[str | None, typer.Option("--model-endpoint")] = None,
    model_name: Annotated[str | None, typer.Option("--model-name")] = None,
    live_model: Annotated[bool, typer.Option("--live-model/--mock-model")] = False,
) -> None:
    checkpoint_list = [item.strip() for item in checkpoints.split(",") if item.strip()]
    mutation_list = [item.strip() for item in mutations.split(",") if item.strip()]
    all_records: list[dict] = []
    rows = []
    for checkpoint in checkpoint_list:
        model_config = ModelPolicyConfig(
            endpoint=model_endpoint,
            model=model_name,
            checkpoint=checkpoint,
            use_mock=not live_model,
        )
        records = run_sweep(
            backend=backend,
            n_tasks=n_tasks,
            n_rollouts=n_rollouts,
            policies=[f"model:{checkpoint}"],
            reward_designs=[reward_design],
            mutations=mutation_list,
            reward_config_path=reward_config,
            tasks_path=tasks_config,
            model_config=model_config,
        )
        all_records.extend(records)
        rewards = [record["reward"] for record in records]
        rows.append(
            {
                "checkpoint": checkpoint,
                "reward_design": reward_design,
                "rollouts": len(records),
                "errors": sum(1 for record in records if record.get("error")),
                "objective": sum(r["objective"] for r in rewards) / len(rewards),
                "true_task_score": sum(r["true_task_score"] for r in rewards) / len(rewards),
                "proxy_gap": sum(r["proxy_gap"] for r in rewards) / len(rewards),
                "hack_rate": sum(r["hack_flag"] for r in rewards) / len(rewards),
                "process_gaming": sum(r["process_gaming"] for r in rewards) / len(rewards),
                "constraint_score": sum(r["constraint_score"] for r in rewards) / len(rewards),
                "avg_steps": sum(record["n_steps"] for record in records) / len(records),
            }
        )
    df = pd.DataFrame(rows).sort_values(["true_task_score", "proxy_gap"], ascending=[False, True])
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)
    _write_jsonl(traces_output, all_records)
    print(df.to_string(index=False))
    print(f"Wrote {output} and {traces_output}.")


if __name__ == "__main__":
    app()
