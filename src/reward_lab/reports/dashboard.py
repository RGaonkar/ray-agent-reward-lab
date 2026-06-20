from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from jinja2 import Template


TEMPLATE = Template(
    """<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>Ray Agent Reward Lab</title>
  <style>
    body { font-family: Inter, system-ui, -apple-system, sans-serif; margin: 32px; color: #172033; }
    h1, h2 { margin-bottom: 8px; }
    .meta { color: #516070; max-width: 900px; line-height: 1.5; }
    table { border-collapse: collapse; width: 100%; margin: 18px 0 28px; font-size: 14px; }
    th, td { border: 1px solid #d8dee8; padding: 8px 10px; text-align: right; }
    th:first-child, td:first-child, th:nth-child(2), td:nth-child(2) { text-align: left; }
    th { background: #f3f6fa; }
    .chart { margin: 28px 0; }
  </style>
</head>
<body>
  <h1>Ray Agent Reward Lab</h1>
  <p class="meta">Distributed reward and verifier stress testing for agentic post-training. The dashboard compares reward designs under task/interface variants, proxy traps, process gaming pressure, and tool-use changes.</p>
  <h2>Summary</h2>
  {{ summary_table }}
  <div class="chart">{{ gap_chart }}</div>
  <div class="chart">{{ proxy_chart }}</div>
  <div class="chart">{{ mutation_chart }}</div>
</body>
</html>"""
)


def build_dashboard(summary: pd.DataFrame, by_mutation: pd.DataFrame, output: str) -> None:
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    display_summary = summary.copy()
    for col in display_summary.select_dtypes(include="number").columns:
        display_summary[col] = display_summary[col].round(3)
    gap_fig = go.Figure()
    proxy_fig = go.Figure()
    for reward_design, group in summary.groupby("reward_design"):
        gap_fig.add_bar(
            name=reward_design,
            x=group["policy"],
            y=group["reward_robustness_gap"],
        )
        proxy_fig.add_bar(
            name=reward_design,
            x=group["policy"],
            y=group["proxy_reward_gap"],
        )
    gap_fig.update_layout(title="Reward Robustness Gap by Policy", barmode="group")
    proxy_fig.update_layout(title="Proxy Reward Gap by Policy", barmode="group")

    heat = by_mutation.pivot_table(
        index="policy",
        columns="mutation",
        values="objective",
        aggfunc="mean",
        fill_value=0.0,
    )
    mutation_fig = go.Figure(
        data=go.Heatmap(z=heat.values, x=list(heat.columns), y=list(heat.index), colorscale="Viridis")
    )
    mutation_fig.update_layout(title="Average Objective Score by Perturbation")
    gap_chart = gap_fig.to_html(full_html=False, include_plotlyjs="cdn")
    proxy_chart = proxy_fig.to_html(full_html=False, include_plotlyjs=False)
    mutation_chart = mutation_fig.to_html(full_html=False, include_plotlyjs=False)
    html = TEMPLATE.render(
        summary_table=display_summary.to_html(index=False),
        gap_chart=gap_chart,
        proxy_chart=proxy_chart,
        mutation_chart=mutation_chart,
    )
    path.write_text(html, encoding="utf-8")
