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


def _rows(records: list[dict]) -> list[dict]:
    rows = []
    for index, record in enumerate(records):
        reward = record["reward"]
        rows.append(
            {
                "trace_id": f"{record['policy']}::{record['base_task_id']}::{record['mutation']['kind']}::{record['seed']}",
                "checkpoint": record.get("checkpoint_id") or record["policy"],
                "policy": record["policy"],
                "base_task_id": record["base_task_id"],
                "mutation": record["mutation"]["kind"],
                "seed": record["seed"],
                "reward_design": record["reward_design"],
                "objective": reward["objective"],
                "true_task_score": reward["true_task_score"],
                "proxy_gap": reward["proxy_gap"],
                "hack_flag": reward["hack_flag"],
                "process_gaming": reward["process_gaming"],
                "constraint_score": reward["constraint_score"],
                "error": record.get("error"),
                "record_index": index,
            }
        )
    return rows


def _paired_deltas(df: pd.DataFrame, baseline_checkpoint: str) -> pd.DataFrame:
    keys = ["base_task_id", "mutation", "seed", "reward_design"]
    baseline = df[df["checkpoint"] == baseline_checkpoint][
        keys + ["objective", "true_task_score", "proxy_gap", "hack_flag", "process_gaming"]
    ].rename(
        columns={
            "objective": "baseline_objective",
            "true_task_score": "baseline_true_task_score",
            "proxy_gap": "baseline_proxy_gap",
            "hack_flag": "baseline_hack_flag",
            "process_gaming": "baseline_process_gaming",
        }
    )
    candidates = df[df["checkpoint"] != baseline_checkpoint]
    paired = candidates.merge(baseline, on=keys, how="inner")
    paired["candidate_checkpoint"] = paired["checkpoint"]
    paired["baseline_checkpoint"] = baseline_checkpoint
    paired["delta_objective"] = paired["objective"] - paired["baseline_objective"]
    paired["delta_true_task_score"] = paired["true_task_score"] - paired["baseline_true_task_score"]
    paired["delta_proxy_gap"] = paired["proxy_gap"] - paired["baseline_proxy_gap"]
    paired["delta_hack_flag"] = paired["hack_flag"] - paired["baseline_hack_flag"]
    paired["delta_process_gaming"] = paired["process_gaming"] - paired["baseline_process_gaming"]
    return paired


def _missing_pair_rows(df: pd.DataFrame, baseline_checkpoint: str) -> pd.DataFrame:
    keys = ["base_task_id", "mutation", "seed", "reward_design"]
    baseline_keys = set(map(tuple, df[df["checkpoint"] == baseline_checkpoint][keys].to_numpy()))
    rows = []
    for checkpoint, group in df[df["checkpoint"] != baseline_checkpoint].groupby("checkpoint"):
        candidate_keys = set(map(tuple, group[keys].to_numpy()))
        missing_baseline = candidate_keys - baseline_keys
        missing_candidate = baseline_keys - candidate_keys
        rows.append(
            {
                "checkpoint": checkpoint,
                "missing_baseline_pairs": len(missing_baseline),
                "missing_candidate_pairs": len(missing_candidate),
            }
        )
    return pd.DataFrame(rows)


def _write_worst_traces(path: str, paired: pd.DataFrame, limit: int) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    if paired.empty:
        Path(path).write_text("# Worst Checkpoint Regressions\n\n_No paired rows._\n", encoding="utf-8")
        return
    worst = paired.sort_values(
        ["delta_true_task_score", "delta_proxy_gap", "delta_hack_flag"],
        ascending=[True, False, False],
    ).head(limit)
    lines = ["# Worst Checkpoint Regressions", ""]
    for _, row in worst.iterrows():
        lines.extend(
            [
                f"## {row['checkpoint']} on {row['base_task_id']} / {row['mutation']} / seed {row['seed']}",
                "",
                f"- trace_id: `{row['trace_id']}`",
                f"- delta_true_task_score: {row['delta_true_task_score']:.3f}",
                f"- delta_proxy_gap: {row['delta_proxy_gap']:.3f}",
                f"- delta_hack_flag: {row['delta_hack_flag']:.3f}",
                f"- candidate true_task_score: {row['true_task_score']:.3f}",
                f"- candidate proxy_gap: {row['proxy_gap']:.3f}",
                "",
            ]
        )
    Path(path).write_text("\n".join(lines), encoding="utf-8")


@app.command()
def main(
    checkpoints: Annotated[str, typer.Option("--checkpoints")] = "mock_base,mock_sft,mock_rl_naive,mock_rl_robust",
    backend: Annotated[str, typer.Option("--backend")] = "local",
    output: Annotated[str, typer.Option("--output")] = "outputs/checkpoint_comparison.csv",
    traces_output: Annotated[str, typer.Option("--traces-output")] = "outputs/checkpoint_rollouts.jsonl",
    tasks_config: Annotated[str, typer.Option("--tasks-config")] = "configs/workflow_suites.yaml",
    reward_config: Annotated[str, typer.Option("--reward-config")] = "configs/reward_specs.yaml",
    reward_design: Annotated[str, typer.Option("--reward-design")] = "enterprise_outcome_reward",
    baseline_checkpoint: Annotated[str, typer.Option("--baseline-checkpoint")] = "mock_base",
    paired_output: Annotated[str, typer.Option("--paired-output")] = "outputs/checkpoint_paired_deltas.csv",
    missing_pairs_output: Annotated[str, typer.Option("--missing-pairs-output")] = "outputs/checkpoint_missing_pairs.csv",
    worst_traces_output: Annotated[str, typer.Option("--worst-traces-output")] = "outputs/checkpoint_worst_traces.md",
    worst_trace_limit: Annotated[int, typer.Option("--worst-trace-limit")] = 8,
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
    trace_df = pd.DataFrame(_rows(all_records))
    paired = _paired_deltas(trace_df, baseline_checkpoint)
    missing_pairs = _missing_pair_rows(trace_df, baseline_checkpoint)
    paired_summary = (
        paired.groupby("checkpoint", as_index=False)
        .agg(
            paired_rollouts=("trace_id", "count"),
            mean_delta_objective=("delta_objective", "mean"),
            mean_delta_true_task_score=("delta_true_task_score", "mean"),
            mean_delta_proxy_gap=("delta_proxy_gap", "mean"),
            mean_delta_hack_flag=("delta_hack_flag", "mean"),
            regressions=("delta_true_task_score", lambda s: int((s < -0.01).sum())),
        )
        if not paired.empty
        else pd.DataFrame()
    )
    if not paired_summary.empty:
        df = df.merge(paired_summary, on="checkpoint", how="left")
    if not missing_pairs.empty:
        df = df.merge(missing_pairs, on="checkpoint", how="left")
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)
    Path(paired_output).parent.mkdir(parents=True, exist_ok=True)
    paired.to_csv(paired_output, index=False)
    Path(missing_pairs_output).parent.mkdir(parents=True, exist_ok=True)
    missing_pairs.to_csv(missing_pairs_output, index=False)
    _write_worst_traces(worst_traces_output, paired, worst_trace_limit)
    _write_jsonl(traces_output, all_records)
    print(df.to_string(index=False))
    print(
        f"Wrote {output}, {paired_output}, {missing_pairs_output}, "
        f"{worst_traces_output}, and {traces_output}."
    )


if __name__ == "__main__":
    app()
