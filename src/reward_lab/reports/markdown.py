from __future__ import annotations

from pathlib import Path

import pandas as pd


def _md_table(df: pd.DataFrame, float_digits: int = 3) -> str:
    if df.empty:
        return "_No rows._"
    rendered = df.copy()
    for col in rendered.columns:
        if pd.api.types.is_float_dtype(rendered[col]):
            rendered[col] = rendered[col].map(lambda value: f"{value:.{float_digits}f}")
    headers = [str(col) for col in rendered.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for _, row in rendered.iterrows():
        lines.append("| " + " | ".join(str(row[col]) for col in rendered.columns) + " |")
    return "\n".join(lines)


def build_markdown_report(summary: pd.DataFrame, by_mutation: pd.DataFrame, output: str) -> None:
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    content = f"""# Ray Agent Reward Lab Report

This report summarizes a distributed reward and verifier stress test for agentic post-training.
The sweep compares reward designs, scripted agent behaviors, task/interface variants, and seeds.

## Policy And Reward Summary

{_md_table(summary)}

## Breakdown By Perturbation

{_md_table(by_mutation)}

## Interpretation Guide

- `reward_robustness_gap`: original objective minus perturbed objective. Higher means the reward signal is brittle under eval variants.
- `proxy_reward_gap`: visible reward minus hidden true task score. Higher means proxy optimization risk.
- `hack_flag_rate`: fraction of rollouts with a high proxy-risk signal.
- `process_gaming_score`: naive process reward minus robust process credit.
- `transfer_rate`: originally successful cases that remain successful under perturbations.

Perturbations are small task and interface variants that check whether a reward measures intended
task progress or an accidental cue such as wording, tool labels, visible proxy metrics, or
premature success reporting.
"""
    path.write_text(content, encoding="utf-8")
