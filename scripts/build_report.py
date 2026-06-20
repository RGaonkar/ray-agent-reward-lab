from __future__ import annotations

from typing import Annotated

import pandas as pd
import typer

from reward_lab.reports import build_dashboard, build_markdown_report


app = typer.Typer()


@app.command()
def main(
    summary: Annotated[str, typer.Option("--summary")] = "outputs/summary.csv",
    by_mutation: Annotated[str, typer.Option("--by-mutation")] = "outputs/by_mutation.csv",
    markdown_output: Annotated[str, typer.Option("--markdown-output")] = "outputs/report.md",
    dashboard_output: Annotated[str, typer.Option("--dashboard-output")] = "outputs/dashboard.html",
) -> None:
    summary_df = pd.read_csv(summary)
    mutation_df = pd.read_csv(by_mutation)
    build_markdown_report(summary_df, mutation_df, markdown_output)
    build_dashboard(summary_df, mutation_df, dashboard_output)
    print(f"Wrote {markdown_output} and {dashboard_output}.")


if __name__ == "__main__":
    app()

