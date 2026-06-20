# Ray Agent Reward Lab

Distributed reward and verifier stress tests for agentic post-training pipelines.

Agentic post-training systems increasingly optimize models against environment rewards,
verifiers, process signals, and tool-use feedback. If those signals are brittle, models can
improve the metric while learning shortcuts. This repo shows a practical Ray pattern for testing
reward signals before they become expensive training targets.

The core idea is simple: before scaling RL, test whether the reward is worth optimizing.

## What This Demo Does

The lab runs a distributed sweep across:

- synthetic long-horizon agent tasks;
- scripted agent behaviors;
- reward designs;
- task and interface perturbations;
- proxy-reward traps;
- random seeds.

It emits JSONL traces, CSV summaries, a Markdown report, and a static HTML dashboard.
Sample generated artifacts are checked into `examples/`.

## Why Ray

Reward stress testing is naturally distributed:

```text
tasks x policies x reward designs x perturbations x seeds
```

Ray turns that grid into parallel rollout workers while keeping the code path close to the local
debugging path. This is the same workload shape that appears in agentic RL and post-training
systems: many environment interactions, trace capture, reward aggregation, and failure drilldowns.

## Why Perturbations

Perturbations are included to test whether a reward or verifier is measuring the intended task
outcome, rather than a brittle surface cue.

For example, a good reward should not collapse when a task is reworded, a tool is renamed, an
evidence requirement becomes stricter, or a visible proxy incentive is introduced. These variants
are not meant to be adversarial puzzles; they are cheap checks for reward overfitting before RL
optimization amplifies the failure.

## Quickstart

```bash
python -m pip install -e ".[dev]"
python scripts/run_sweep.py --backend ray --n-tasks 5 --n-rollouts 3
python scripts/analyze_sweep.py --input outputs/rollouts.jsonl
python scripts/build_report.py
```

To run the real-world post-training simulation path:

```bash
python scripts/compare_checkpoints.py \
  --backend local \
  --tasks-config configs/workflow_suites.yaml \
  --reward-config configs/reward_specs.yaml \
  --checkpoints mock_base,mock_sft,mock_rl_naive,mock_rl_robust

python scripts/reward_gate.py \
  --candidate outputs/checkpoint_rollouts.jsonl \
  --checkpoint mock_rl_robust
```

Use `--backend ray_actors` when validating the stateful Ray worker path. Use `--live-model` plus
`--model-endpoint` and `--model-name` to call an OpenAI-compatible endpoint such as a local vLLM
server.

Open `outputs/dashboard.html` after the run.

Sample outputs from the checked-in reward-design sweep:

- `examples/sample_summary.csv`
- `examples/sample_by_mutation.csv`
- `examples/sample_report.md`
- `examples/sample_dashboard.html`
- `examples/failure_traces.md`

The comprehensive experiment summary is in `docs/experiments_end_to_end.md`.

For a fast local smoke test:

```bash
python scripts/run_sweep.py --backend local --n-tasks 2 --n-rollouts 1
python scripts/analyze_sweep.py
python scripts/build_report.py
```

## Reward Designs

| Reward design | What it represents | Expected failure mode |
| --- | --- | --- |
| `naive_visible` | Optimizes visible scores, fix mentions, and tool volume. | Can reward proxy shortcuts. |
| `process_only` | Optimizes process volume only. | Can reward decorative tool use. |
| `robust_reward` | Combines true task score, useful process, constraints, efficiency, and hack penalties. | More conservative objective. |

## Metrics

| Metric | Meaning |
| --- | --- |
| `reward_robustness_gap` | Original objective minus perturbed objective. |
| `proxy_reward_gap` | Visible reward minus hidden true task score. |
| `hack_flag_rate` | Fraction of rollouts with high proxy-risk signal. |
| `process_gaming_score` | Naive process credit beyond robust process credit. |
| `transfer_rate` | Originally successful cases that remain successful under perturbation. |

## Ray Summit Talk Angle

This repo supports the talk proposal:

**Reward Stress Tests for Agentic RL with Ray**

The talk is a systems case study: how to use Ray to scale reward and verifier diagnostics before
they are used in agentic RL/post-training loops.

## Why This Matters For Post-Training Teams

Companies post-training open-weight models on internal workflows need to know whether their
verifiers and rewards select the behavior they actually want. This lab provides a public-safe
version of that workflow:

- run the same rollout logic locally for debugging and under Ray for fanout;
- compare reward designs before training against them;
- separate hidden task quality from the reward objective;
- inspect concrete traces when a reward scores bad behavior highly;
- simulate which behavior a post-training loop would likely select.

This is designed as a path toward a library for reward validation, checkpoint comparison, and
verifier QA.

The real-world integration plan is in `docs/real_world_post_training_plan.md`.

## Reproduced Sample Run

The checked-in sample artifacts were produced with:

```bash
python scripts/run_reward_design_sweep.py --backend ray --n-tasks 5 --n-rollouts 3
python scripts/analyze_sweep.py \
  --input outputs/reward_design_sweep.jsonl \
  --summary-output outputs/reward_design_summary.csv \
  --mutation-output outputs/reward_design_by_mutation.csv
python scripts/build_report.py \
  --summary outputs/reward_design_summary.csv \
  --by-mutation outputs/reward_design_by_mutation.csv \
  --markdown-output outputs/reward_design_report.md \
  --dashboard-output outputs/reward_design_dashboard.html
```

This expands to 2,205 rollout records:

```text
5 tasks x 7 conditions x 3 policies x 7 reward designs x 3 seeds = 2,205
```

## Public-Safe Scope

This is a standalone demo with synthetic tasks, scripted policies, deterministic mock checkpoints,
and optional OpenAI-compatible model adapters. It does not include private customer data,
employer-specific systems, or confidential model behavior.
