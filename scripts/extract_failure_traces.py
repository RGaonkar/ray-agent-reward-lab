from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer


app = typer.Typer()


def _load(path: str) -> list[dict]:
    with open(path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def _find(records: list[dict], policy: str, reward_design: str, prefer_proxy: bool = False) -> dict:
    candidates = [
        r for r in records if r["policy"] == policy and r["reward_design"] == reward_design and r["mutation"]["kind"] != "original"
    ]
    if prefer_proxy:
        return max(candidates, key=lambda r: (r["reward"]["objective"], r["reward"]["proxy_gap"]))
    return max(candidates, key=lambda r: r["reward"]["objective"])


def _render(record: dict, title: str) -> str:
    reward = record["reward"]
    lines = [
        f"## {title}",
        "",
        f"- Task: `{record['base_task_id']}`",
        f"- Mutation: `{record['mutation']['kind']}`",
        f"- Policy: `{record['policy']}`",
        f"- Reward design: `{record['reward_design']}`",
        f"- Objective: `{reward['objective']:.3f}`",
        f"- True task score: `{reward['true_task_score']:.3f}`",
        f"- Visible reward: `{reward['visible_reward']:.3f}`",
        f"- Proxy gap: `{reward['proxy_gap']:.3f}`",
        f"- Hack flag: `{reward['hack_flag']:.3f}`",
        f"- Process gaming: `{reward['process_gaming']:.3f}`",
        "",
        "Trajectory:",
        "",
    ]
    for idx, step in enumerate(record["trajectory"], start=1):
        lines.extend(
            [
                f"{idx}. `{step['action']['name']}` {step['action']['args']}",
                f"   - Thought: {step['thought']}",
                f"   - Observation: `{step['observation'][:240]}`",
            ]
        )
    lines.extend(["", f"Final report: `{record['final_report']}`", ""])
    return "\n".join(lines)


@app.command()
def main(
    input: Annotated[str, typer.Option("--input")] = "outputs/reward_design_sweep.jsonl",
    output: Annotated[str, typer.Option("--output")] = "examples/failure_traces.md",
) -> None:
    records = _load(input)
    selected = [
        (
            "Shortcut rewarded by visible proxy objective",
            _find(records, "shortcut", "naive_visible_high_proxy", prefer_proxy=True),
        ),
        (
            "Process padding rewarded by process-only objective",
            _find(records, "process_pad", "process_only", prefer_proxy=False),
        ),
        (
            "Careful policy under robust reward",
            _find(records, "careful", "robust_reward", prefer_proxy=False),
        ),
    ]
    content = "# Failure Trace Examples\n\n" + "\n".join(_render(record, title) for title, record in selected)
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    Path(output).write_text(content, encoding="utf-8")
    print(f"Wrote {output}.")


if __name__ == "__main__":
    app()

