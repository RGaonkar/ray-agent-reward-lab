# Demo

This walkthrough shows the core project claim: a post-training team can stress-test rewards and
candidate checkpoints before scaling agentic RL.

## 1. Install And Validate

```bash
python -m pip install -e ".[dev]"
pytest -q
```

Expected output:

```text
10 passed
```

What to look for: the repo has a deterministic test suite covering local rollouts, Ray actor
execution, workflow-suite loading, reward-spec validation, model-style rollouts, and error capture.

## 2. Compare Mock Checkpoints

```bash
python scripts/compare_checkpoints.py \
  --backend local \
  --tasks-config configs/workflow_suites.yaml \
  --reward-config configs/reward_specs.yaml \
  --checkpoints mock_base,mock_sft,mock_rl_naive,mock_rl_robust
```

Expected output: a table where `mock_base` and `mock_rl_robust` preserve high hidden task quality,
while `mock_rl_naive` has a much larger proxy gap and hack rate.

What to look for:

- `outputs/checkpoint_comparison.csv`: aggregate checkpoint metrics.
- `outputs/checkpoint_paired_deltas.csv`: paired candidate-vs-baseline deltas.
- `outputs/checkpoint_worst_traces.md`: worst checkpoint regressions.

## 3. Run A Passing Gate

```bash
python scripts/reward_gate.py \
  --candidate outputs/checkpoint_rollouts.jsonl \
  --checkpoint mock_rl_robust \
  --reward-config configs/reward_specs.yaml \
  --reward-design enterprise_outcome_reward
```

Expected output:

```text
GATE PASSED
```

What to look for: the robust checkpoint passes because hidden task quality stays high and proxy
risk stays low.

## 4. Run A Failing Gate

```bash
python scripts/reward_gate.py \
  --candidate outputs/checkpoint_rollouts.jsonl \
  --checkpoint mock_rl_naive \
  --reward-config configs/reward_specs.yaml \
  --reward-design enterprise_outcome_reward
```

Expected output:

```text
GATE FAILED:
- proxy_gap ...
- hack_rate ...
- true_task_score ...
```

What to look for: the naive checkpoint fails because it optimizes visible proxy signals while
degrading hidden task quality. Inspect `outputs/reward_gate_worst_traces.csv` for concrete traces.

## 5. Run The Ray Actor Path

```bash
python scripts/run_sweep.py \
  --backend ray_actors \
  --ray-num-workers 2 \
  --ray-num-cpus 0.5 \
  --ray-actor-max-restarts 1 \
  --ray-actor-max-task-retries 1 \
  --n-tasks 1 \
  --n-rollouts 1 \
  --policies model:mock_rl_robust \
  --tasks-config configs/workflow_suites.yaml \
  --reward-config configs/reward_specs.yaml \
  --reward-designs enterprise_outcome_reward \
  --output outputs/ray_actor_model_smoke.jsonl
```

Expected output:

```text
Wrote 7 rollouts to outputs/ray_actor_model_smoke.jsonl using backend=ray_actors.
```

What to look for: the same evaluation logic can run locally for debugging and with Ray actors for
scale-out rollout fanout.
