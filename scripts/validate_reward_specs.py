from __future__ import annotations

from typing import Annotated

import typer

from reward_lab.evals.reward_designs import load_reward_designs


app = typer.Typer()


@app.command()
def main(
    reward_config: Annotated[str, typer.Option("--reward-config")] = "configs/reward_specs.yaml",
) -> None:
    designs = load_reward_designs(reward_config)
    print(f"Validated {len(designs)} reward designs from {reward_config}:")
    for name in sorted(designs):
        spec = designs[name]
        print(f"- {name}: {spec.model_dump(exclude={'name'}, exclude_defaults=True)}")


if __name__ == "__main__":
    app()
