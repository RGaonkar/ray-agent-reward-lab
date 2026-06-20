from reward_lab.evals.metrics import summarize_rollouts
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

