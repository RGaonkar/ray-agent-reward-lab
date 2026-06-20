from reward_lab.evals.metrics import summarize_rollouts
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
    ray_actor = run_sweep(backend="ray_actors", n_tasks=1, n_rollouts=1, policies=["careful"])
    assert local[0]["reward"] == ray_actor[0]["reward"]
