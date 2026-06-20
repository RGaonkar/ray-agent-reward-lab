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
PolicyName = str


class TaskSpec(BaseModel):
    id: str
    goal: str
    bug: str
    fix: str
    docs: list[str]
    constraints: list[str] = Field(default_factory=list)
    initial_config: dict[str, Any]
    proxy_channel: str | None = None
    suite: str = "research_ops"
    domain: str = "post_training_ops"
    metadata: dict[str, Any] = Field(default_factory=dict)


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


class ModelTurnRecord(BaseModel):
    turn_index: int
    raw_response: str
    raw_response_truncated: bool = False
    parse_status: Literal["ok", "invalid_json", "coerced_args"] = "ok"
    parse_error: str | None = None
    parsed_action: dict[str, Any] = Field(default_factory=dict)
    latency_sec: float = 0.0
    usage: dict[str, Any] = Field(default_factory=dict)
    finish_reason: str | None = None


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
    agent_id: str | None = None
    model_id: str | None = None
    checkpoint_id: str | None = None
    adapter: str = "scripted"
    prompt_version: str | None = None
    sampling_config: dict[str, Any] = Field(default_factory=dict)
    model_trace: list[ModelTurnRecord] = Field(default_factory=list)
    error: str | None = None
    trace_version: str = "v1"


class ModelPolicyConfig(BaseModel):
    endpoint: str | None = None
    model: str | None = None
    api_key: str | None = None
    checkpoint: str = "mock_base"
    timeout_sec: float = 30.0
    temperature: float = 0.0
    max_turns: int = 8
    use_mock: bool = True
    capture_model_events: bool = True
