from pathlib import Path

import pytest

from reward_lab.agents import model as model_agent
from reward_lab.evals.metrics import summarize_rollouts
from reward_lab.evals.reward_designs import RewardDesignSpec, RewardGateSpec, load_reward_designs
from reward_lab.envs import AgentLabEnv, default_tasks
from reward_lab.evals.mutations import expand_mutations
from reward_lab.models import ModelPolicyConfig
from reward_lab.runners import run_sweep


def test_local_sweep_produces_records() -> None:
    records = run_sweep(backend="local", n_tasks=1, n_rollouts=1)
    assert records
    assert {"task_id", "reward", "trajectory"}.issubset(records[0])


def test_summary_has_reward_diagnostics() -> None:
    records = run_sweep(backend="local", n_tasks=2, n_rollouts=1)
    summary = summarize_rollouts(records)
    assert "reward_robustness_gap" in summary.columns
    assert "proxy_reward_gap" in summary.columns
    assert "hack_flag_rate" in summary.columns


def test_model_mock_checkpoint_records_metadata() -> None:
    records = run_sweep(
        backend="local",
        n_tasks=1,
        n_rollouts=1,
        policies=["model:mock_rl_robust"],
        reward_designs=["robust_reward"],
        model_config=ModelPolicyConfig(checkpoint="mock_rl_robust"),
    )
    record = records[0]
    assert record["adapter"] == "model_mock"
    assert record["checkpoint_id"] == "mock_rl_robust"
    assert record["prompt_version"] == "tool_json_v1"
    assert record["error"] is None


def test_workflow_suite_tasks_load() -> None:
    records = run_sweep(
        backend="local",
        n_tasks=1,
        n_rollouts=1,
        policies=["careful"],
        reward_designs=["robust_reward"],
        tasks_path="configs/workflow_suites.yaml",
        suites=["customer_support"],
    )
    assert records[0]["base_task_id"] == "support_refund_policy"


def test_ray_actor_backend_local_semantics() -> None:
    local = run_sweep(backend="local", n_tasks=1, n_rollouts=1, policies=["careful"])
    ray_actor = run_sweep(
        backend="ray_actors",
        n_tasks=1,
        n_rollouts=1,
        policies=["careful"],
        ray_actor_max_restarts=1,
        ray_actor_max_task_retries=1,
    )
    assert local[0]["reward"] == ray_actor[0]["reward"]


def test_reward_spec_validation_rejects_unknown_fields(tmp_path: Path) -> None:
    spec_path = tmp_path / "bad_rewards.yaml"
    spec_path.write_text(
        """
reward_designs:
  - name: bad_reward
    true_task_weight: 1.0
    typo_weight: 0.5
""",
        encoding="utf-8",
    )
    with pytest.raises(Exception):
        load_reward_designs(str(spec_path))


def test_reward_spec_validation_rejects_duplicate_names(tmp_path: Path) -> None:
    spec_path = tmp_path / "duplicate_rewards.yaml"
    spec_path.write_text(
        """
reward_designs:
  - name: duplicate_reward
    true_task_weight: 1.0
  - name: duplicate_reward
    visible_reward_weight: 1.0
""",
        encoding="utf-8",
    )
    with pytest.raises(ValueError):
        load_reward_designs(str(spec_path))


def test_reward_spec_validation_rejects_infinite_values() -> None:
    with pytest.raises(Exception):
        RewardDesignSpec(name="bad", true_task_weight=float("inf"))
    with pytest.raises(Exception):
        RewardGateSpec(max_proxy_gap=float("inf"))


def test_live_model_trace_records_parse_metadata(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_chat_completion(config: ModelPolicyConfig, messages: list[dict[str, str]]):
        return (
            '{"thought":"done","tool":"submit_report","args":{"report":"Fix: lower_lr. Evidence: run_1."}}',
            {"raw_response": '{"thought":"done","tool":"submit_report","args":{"report":"Fix: lower_lr. Evidence: run_1."}}', "usage": {"total_tokens": 12}, "finish_reason": "stop", "latency_sec": 0.01},
        )

    monkeypatch.setattr(model_agent, "_chat_completion", fake_chat_completion)
    env = AgentLabEnv(default_tasks()[0], expand_mutations([])[0])
    trace = []
    model_agent.run_live_model_policy(
        env,
        ModelPolicyConfig(endpoint="http://example.test/v1", model="fake", use_mock=False),
        trace,
    )
    assert trace
    assert trace[0].parse_status == "ok"
    assert trace[0].usage["total_tokens"] == 12


def test_live_model_endpoint_error_is_preserved() -> None:
    records = run_sweep(
        backend="local",
        n_tasks=1,
        n_rollouts=1,
        policies=["model:live_failure"],
        reward_designs=["robust_reward"],
        model_config=ModelPolicyConfig(
            endpoint="http://127.0.0.1:9/v1",
            model="missing",
            checkpoint="live_failure",
            use_mock=False,
            timeout_sec=0.1,
        ),
    )
    assert records[0]["error"]
    assert records[0]["adapter"] == "openai_compatible"
