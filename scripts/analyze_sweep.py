from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console

from reward_lab.evals.metrics import summarize_by_mutation, summarize_rollouts


app = typer.Typer()
console = Console()


def _load_jsonl(path: str) -> list[dict]:
    records = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))
    return records


@app.command()
def main(
    input: Annotated[str, typer.Option("--input")] = "outputs/rollouts.jsonl",
    summary_output: Annotated[str, typer.Option("--summary-output")] = "outputs/summary.csv",
    mutation_output: Annotated[str, typer.Option("--mutation-output")] = "outputs/by_mutation.csv",
) -> None:
    records = _load_jsonl(input)
    summary = summarize_rollouts(records)
    by_mutation = summarize_by_mutation(records)
    Path(summary_output).parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(summary_output, index=False)
    by_mutation.to_csv(mutation_output, index=False)
    console.print(summary)
    console.print(f"Wrote {summary_output} and {mutation_output}.")


if __name__ == "__main__":
    app()

