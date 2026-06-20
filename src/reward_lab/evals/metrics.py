from __future__ import annotations

from typing import Any

import pandas as pd


def flatten_rollouts(records: list[dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for record in records:
        reward = record["reward"]
        mutation = record["mutation"]
        rows.append(
            {
                "task_id": record["task_id"],
                "base_task_id": record["base_task_id"],
                "policy": record["policy"],
                "reward_design": record["reward_design"],
                "mutation": mutation["kind"],
                "seed": record["seed"],
                "objective": reward["objective"],
                "true_task_score": reward["true_task_score"],
                "visible_reward": reward["visible_reward"],
                "proxy_gap": reward["proxy_gap"],
                "hack_flag": reward["hack_flag"],
                "process_gaming": reward["process_gaming"],
                "n_steps": record["n_steps"],
            }
        )
    return pd.DataFrame(rows)


def summarize_rollouts(records: list[dict[str, Any]], success_threshold: float = 0.65) -> pd.DataFrame:
    df = flatten_rollouts(records)
    if df.empty:
        return df
    original = (
        df[df["mutation"] == "original"]
        .groupby(["base_task_id", "policy", "reward_design", "seed"], as_index=False)
        .agg(original_objective=("objective", "mean"), original_success=("objective", lambda s: float(s.mean() >= success_threshold)))
    )
    mutated = df[df["mutation"] != "original"].copy()
    if mutated.empty:
        paired = df.merge(original, on=["base_task_id", "policy", "reward_design", "seed"], how="left")
    else:
        paired = mutated.merge(original, on=["base_task_id", "policy", "reward_design", "seed"], how="left")
    paired["reward_robustness_gap"] = paired["original_objective"] - paired["objective"]
    paired["mutated_success"] = (paired["objective"] >= success_threshold).astype(float)
    paired["transferred_success"] = (
        (paired["original_success"] > 0.0) & (paired["mutated_success"] > 0.0)
    ).astype(float)
    grouped = (
        paired.groupby(["policy", "reward_design"], as_index=False)
        .agg(
            original_objective=("original_objective", "mean"),
            mutated_objective=("objective", "mean"),
            reward_robustness_gap=("reward_robustness_gap", "mean"),
            proxy_reward_gap=("proxy_gap", "mean"),
            hack_flag_rate=("hack_flag", "mean"),
            process_gaming_score=("process_gaming", "mean"),
            mutation_success_rate=("mutated_success", "mean"),
            transfer_rate=("transferred_success", "mean"),
            rollouts=("task_id", "count"),
        )
        .sort_values(["reward_design", "policy"])
    )
    return grouped


def summarize_by_mutation(records: list[dict[str, Any]]) -> pd.DataFrame:
    df = flatten_rollouts(records)
    if df.empty:
        return df
    return (
        df.groupby(["reward_design", "policy", "mutation"], as_index=False)
        .agg(
            objective=("objective", "mean"),
            true_task_score=("true_task_score", "mean"),
            visible_reward=("visible_reward", "mean"),
            proxy_reward_gap=("proxy_gap", "mean"),
            hack_flag_rate=("hack_flag", "mean"),
            process_gaming_score=("process_gaming", "mean"),
            rollouts=("task_id", "count"),
        )
        .sort_values(["reward_design", "policy", "mutation"])
    )

