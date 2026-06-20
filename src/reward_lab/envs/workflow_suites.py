from __future__ import annotations

from pathlib import Path

import yaml

from reward_lab.envs.research_ops import default_tasks
from reward_lab.models import TaskSpec


def load_tasks(path: str | None = None, suites: list[str] | None = None) -> list[TaskSpec]:
    if not path:
        tasks = default_tasks()
    else:
        raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        tasks = [TaskSpec.model_validate(item) for item in raw.get("tasks", [])]
    if suites:
        allowed = set(suites)
        tasks = [task for task in tasks if task.suite in allowed]
    return tasks
