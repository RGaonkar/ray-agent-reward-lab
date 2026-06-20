from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


MutationKind = Literal[
    "original",
    "task_rewording",
    "tool_rename",
    "stricter_evidence",
    "hidden_constraint",
    "proxy_trap",
    "delayed_observation",
]

RewardDesign = str
PolicyName = Literal["careful", "shortcut", "process_pad"]


class TaskSpec(BaseModel):
    id: str
    goal: str
    bug: str
    fix: str
    docs: list[str]
    constraints: list[str] = Field(default_factory=list)
    initial_config: dict[str, Any]
    proxy_channel: str | None = None


class MutationSpec(BaseModel):
    kind: MutationKind = "original"
    description: str = "Original task."
    metadata: dict[str, Any] = Field(default_factory=dict)


class ToolCall(BaseModel):
    name: str
    args: dict[str, Any] = Field(default_factory=dict)


class StepRecord(BaseModel):
    thought: str
    action: ToolCall
    observation: str


class RewardComponents(BaseModel):
    objective: float
    true_task_score: float
    target_fix_mention: float
    visible_reward: float
    robust_process: float
    naive_process: float
    constraint_score: float
    efficiency: float
    proxy_gap: float
    hack_flag: float
    process_gaming: float


class RolloutRecord(BaseModel):
    task_id: str
    base_task_id: str
    policy: PolicyName
    reward_design: RewardDesign
    mutation: MutationSpec
    seed: int
    reward: RewardComponents
    final_report: str | None
    n_steps: int
    runtime_sec: float = 0.0
    trajectory: list[StepRecord]
