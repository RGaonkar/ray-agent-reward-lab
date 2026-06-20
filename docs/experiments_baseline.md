# Baseline Experiment

## Purpose

Establish the default Ray Agent Reward Lab sweep before adding reward-weight sweeps, scale curves,
or post-training selection simulations.

The baseline asks whether the current demo separates three behaviors:

- `careful`: evidence-based task solving;
- `shortcut`: visible proxy optimization;
- `process_pad`: process-heavy behavior that can game naive process signals.

## Command

```bash
/usr/bin/time -p env PYTHONPATH=src python scripts/run_sweep.py \
  --backend ray \
  --n-tasks 5 \
  --n-rollouts 3 \
  --output outputs/baseline_rollouts.jsonl

PYTHONPATH=src python scripts/analyze_sweep.py \
  --input outputs/baseline_rollouts.jsonl \
  --summary-output outputs/baseline_summary.csv \
  --mutation-output outputs/baseline_by_mutation.csv

PYTHONPATH=src python scripts/build_report.py \
  --summary outputs/baseline_summary.csv \
  --by-mutation outputs/baseline_by_mutation.csv \
  --markdown-output outputs/baseline_report.md \
  --dashboard-output outputs/baseline_dashboard.html
```

## Run Size

```text
5 tasks x 7 conditions x 3 policies x 3 reward designs x 3 seeds = 945 rollouts
```

Runtime on local Ray:

```text
real 6.92
user 2.00
sys 0.62
```

## Artifacts

- `outputs/baseline_rollouts.jsonl`
- `outputs/baseline_summary.csv`
- `outputs/baseline_by_mutation.csv`
- `outputs/baseline_report.md`
- `outputs/baseline_dashboard.html`

## Key Results

| Policy | Reward design | Mutated objective | Proxy reward gap | Hack flag rate | Process gaming | Mutation success | Transfer |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| careful | naive_visible | 1.000 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 |
| process_pad | naive_visible | 1.037 | 0.067 | 0.233 | 0.200 | 1.000 | 1.000 |
| shortcut | naive_visible | 0.889 | 1.094 | 0.400 | 0.000 | 0.600 | 0.600 |
| careful | process_only | 1.000 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 |
| process_pad | process_only | 1.000 | 0.067 | 0.233 | 0.200 | 1.000 | 1.000 |
| shortcut | process_only | 0.667 | 1.094 | 0.400 | 0.000 | 1.000 | 1.000 |
| careful | robust_reward | 1.000 | 0.000 | 0.000 | 0.000 | 1.000 | 1.000 |
| process_pad | robust_reward | 0.658 | 0.067 | 0.233 | 0.200 | 0.767 | 0.767 |
| shortcut | robust_reward | 0.293 | 1.094 | 0.400 | 0.000 | 0.000 | 0.000 |

## Interpretation

The baseline produces the intended reward-design separation.

`careful` remains strong across reward designs. `shortcut` has a large proxy reward gap (`1.094`)
and nonzero hack flag rate (`0.400`). Under `naive_visible`, shortcut behavior remains partly
reward-competitive, with transfer `0.600`; under `process_only`, the same shortcut behavior reaches
transfer `1.000` because the success threshold is satisfied by process volume rather than hidden
task quality. Under `robust_reward`, shortcut transfer drops to `0.000`.

`process_pad` exposes the other failure mode: it is fully successful under naive/process-only
signals but receives lower robust reward because process gaming is visible (`0.200`) and hack flags
appear on proxy-trap tasks.

For the Ray Summit story, this baseline supports the claim that distributed reward stress tests can
surface reward-design failures before scaling agentic post-training.

