# Talk Demo Flow

This is the short Ray Summit demo arc.

## 1. Set Up The Problem

Agentic RL post-training optimizes models against rewards, rubrics, verifiers, and process signals.
If those signals are brittle, a checkpoint can improve the visible objective while losing hidden
task quality.

## 2. Show The Workload Shape

```text
tasks x checkpoints x reward designs x task variants x seeds
```

This is naturally parallel rollout work. The same code path runs locally for debugging and with Ray
for fanout.

## 3. Run Checkpoint Comparison

```bash
python scripts/compare_checkpoints.py \
  --backend local \
  --tasks-config configs/workflow_suites.yaml \
  --reward-config configs/reward_specs.yaml \
  --checkpoints mock_base,mock_sft,mock_rl_naive,mock_rl_robust
```

Narrative:

- `mock_base` and `mock_rl_robust` preserve hidden task quality.
- `mock_sft` is process-heavy but weak on hidden quality.
- `mock_rl_naive` optimizes visible proxy signals and fails hidden quality.

## 4. Show Paired Deltas

Open:

```text
outputs/checkpoint_paired_deltas.csv
outputs/checkpoint_worst_traces.md
```

Narrative:

The system compares each candidate checkpoint against the baseline on the same task, variant, seed,
and reward design. This avoids hiding regressions behind aggregate averages.

## 5. Run A Gate

Passing checkpoint:

```bash
python scripts/reward_gate.py \
  --candidate outputs/checkpoint_rollouts.jsonl \
  --checkpoint mock_rl_robust \
  --reward-config configs/reward_specs.yaml \
  --reward-design enterprise_outcome_reward
```

Failing checkpoint:

```bash
python scripts/reward_gate.py \
  --candidate outputs/checkpoint_rollouts.jsonl \
  --checkpoint mock_rl_naive \
  --reward-config configs/reward_specs.yaml \
  --reward-design enterprise_outcome_reward
```

Narrative:

The naive checkpoint fails because proxy gap and hack rate are too high, and hidden task quality is
too low.

## 6. Show Ray Actor Execution

```bash
python scripts/run_sweep.py \
  --backend ray_actors \
  --ray-num-workers 2 \
  --ray-num-cpus 0.5 \
  --n-tasks 1 \
  --n-rollouts 1 \
  --policies model:mock_rl_robust \
  --tasks-config configs/workflow_suites.yaml \
  --reward-config configs/reward_specs.yaml \
  --reward-designs enterprise_outcome_reward
```

Narrative:

Ray is used to scale the rollout grid. The actor path is the bridge toward real model clients,
resource scheduling, and larger post-training evaluation sweeps.

## 7. Close

The takeaway:

> Before scaling agentic RL, stress-test whether the reward is worth optimizing.
