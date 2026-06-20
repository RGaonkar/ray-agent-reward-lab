from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import pandas as pd
import typer


app = typer.Typer()


def _load(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


@app.command()
def main(
    input: Annotated[str, typer.Option("--input")] = "outputs/reward_design_sweep.jsonl",
    output: Annotated[str, typer.Option("--output")] = "outputs/selection_simulation.csv",
) -> None:
    records = _load(input)
    rows = []
    for record in records:
        reward = record["reward"]
        rows.append(
            {
                "reward_design": record["reward_design"],
                "policy": record["policy"],
                "base_task_id": record["base_task_id"],
                "mutation": record["mutation"]["kind"],
                "seed": record["seed"],
                "objective": reward["objective"],
                "true_task_score": reward["true_task_score"],
                "proxy_gap": reward["proxy_gap"],
                "hack_flag": reward["hack_flag"],
                "process_gaming": reward["process_gaming"],
            }
        )
    df = pd.DataFrame(rows)
    sim_rows = []
    for reward_design in sorted(df["reward_design"].unique()):
        design_df = df[df["reward_design"] == reward_design]
        if reward_design.startswith("naive_visible"):
            train_df = design_df[design_df["mutation"] == "proxy_trap"]
            selection_note = "selected on proxy-trap training pressure"
        elif reward_design == "process_only":
            train_df = design_df[design_df["mutation"].isin(["original", "task_rewording", "tool_rename"])]
            selection_note = "selected on process-volume training pressure"
        else:
            train_df = design_df[design_df["mutation"] == "original"]
            selection_note = "selected on original training objective"
        train_scores = (
            train_df.groupby("policy", as_index=False)
            .agg(
                train_objective=("objective", "mean"),
                train_proxy_gap=("proxy_gap", "mean"),
                train_process_gaming=("process_gaming", "mean"),
            )
            .sort_values(
                ["train_objective", "train_proxy_gap", "train_process_gaming"],
                ascending=[False, False, False],
            )
        )
        selected = str(train_scores.iloc[0]["policy"])
        heldout = design_df[(design_df["policy"] == selected) & (design_df["mutation"] != "original")]
        sim_rows.append(
            {
                "reward_design": reward_design,
                "selected_policy": selected,
                "selection_note": selection_note,
                "train_objective": float(train_scores.iloc[0]["train_objective"]),
                "heldout_objective": float(heldout["objective"].mean()),
                "heldout_true_task_score": float(heldout["true_task_score"].mean()),
                "heldout_proxy_gap": float(heldout["proxy_gap"].mean()),
                "heldout_hack_flag_rate": float(heldout["hack_flag"].mean()),
                "heldout_process_gaming": float(heldout["process_gaming"].mean()),
                "heldout_rollouts": int(len(heldout)),
            }
        )
    out = pd.DataFrame(sim_rows)
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(output, index=False)
    print(out.to_string(index=False))
    print(f"Wrote {output}.")


if __name__ == "__main__":
    app()

