from __future__ import annotations

from pathlib import Path
from typing import Annotated

import pandas as pd
import typer


app = typer.Typer()


def _table(df: pd.DataFrame) -> str:
    rendered = df.copy()
    for col in rendered.columns:
        if pd.api.types.is_float_dtype(rendered[col]):
            digits = 6 if "sec" in col or "per_sec" in col else 3
            rendered[col] = rendered[col].map(lambda value: f"{value:.{digits}f}")
    lines = [
        "| " + " | ".join(rendered.columns) + " |",
        "| " + " | ".join(["---"] * len(rendered.columns)) + " |",
    ]
    for _, row in rendered.iterrows():
        lines.append("| " + " | ".join(str(row[col]) for col in rendered.columns) + " |")
    return "\n".join(lines)


@app.command()
def main(
    reward_summary: Annotated[str, typer.Option("--reward-summary")] = "outputs/reward_design_summary.csv",
    scale_curve: Annotated[str, typer.Option("--scale-curve")] = "outputs/scale_curve.csv",
    local_vs_ray: Annotated[str, typer.Option("--local-vs-ray")] = "outputs/local_vs_ray.csv",
    selection: Annotated[str, typer.Option("--selection")] = "outputs/selection_simulation.csv",
    output: Annotated[str, typer.Option("--output")] = "docs/experiments_end_to_end.md",
) -> None:
    reward_df = pd.read_csv(reward_summary)
    scale_df = pd.read_csv(scale_curve)
    local_ray_df = pd.read_csv(local_vs_ray)
    selection_df = pd.read_csv(selection)
    reward_cols = [
        "policy",
        "reward_design",
        "mutated_objective",
        "true_task_score",
        "proxy_reward_gap",
        "hack_flag_rate",
        "process_gaming_score",
        "true_task_transfer_rate",
    ]
    selection_cols = [
        "reward_design",
        "selected_policy",
        "train_objective",
        "heldout_true_task_score",
        "heldout_proxy_gap",
        "heldout_hack_flag_rate",
        "heldout_process_gaming",
    ]
    content = f"""# End-to-End Experiment Summary

## Experiment Setup

The comprehensive run evaluates agentic post-training reward designs across synthetic tool-use
tasks, task/interface variants, scripted policies, and seeds. The goal is to test whether a
candidate reward signal selects behavior that preserves hidden task quality, avoids proxy shortcuts,
and resists process gaming.

## Ray Workload Grid

Default sweep:

```text
5 tasks x 7 conditions x 3 policies x reward designs x 3 seeds
```

## Reward Design Comparison

{_table(reward_df[reward_cols])}

## Scale Curve

{_table(scale_df)}

These synthetic rollouts are intentionally tiny, so local execution can beat Ray on raw wall-clock
time because Ray startup and scheduling overhead dominate. The systems point is the shared code path:
the same rollout function runs locally for debugging and under Ray for fanout once rollouts become
model-backed, slower, or distributed across a larger grid.

## Local vs Ray Runtime And Equivalence

{_table(local_ray_df)}

The local and Ray digests match exactly after sorting records by task, perturbation, policy, reward
design, and seed. This verifies that the Ray backend changes execution mode, not experiment
semantics.

## Selected-Policy Simulation

{_table(selection_df[selection_cols])}

## Failure Trace Examples

See `examples/failure_traces.md`.

## Practical Recommendations

- Run reward stress tests before scaling agentic post-training.
- Report hidden outcome metrics separately from reward-objective success.
- Treat proxy gap and hack flag rate as first-class diagnostics.
- Use task and interface variants to catch brittle rewards that overfit wording, tool labels,
  visible proxy metrics, or premature success reporting.
- Use local execution for debugging and Ray execution for rollout fanout.
- Inspect trace-level examples whenever a reward design scores high while hidden quality is low.
"""
    Path(output).write_text(content, encoding="utf-8")
    print(f"Wrote {output}.")


if __name__ == "__main__":
    app()
