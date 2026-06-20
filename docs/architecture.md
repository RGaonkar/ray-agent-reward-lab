# Architecture

## Workload Shape

Reward-signal stress testing expands a compact eval set into a distributed rollout grid:

```text
tasks x reward designs x policies x perturbations x seeds
```

Each rollout is independent, which makes the workload a natural Ray fit.

## Components

1. **Driver**
   Builds the sweep grid and selects `local` or `ray` backend.

2. **Ray rollout workers**
   Each worker runs one tool-use episode in the synthetic agent environment.

3. **Trace sink**
   Rollouts are persisted as JSONL records with task metadata, reward components, final report, and
   trajectory.

4. **Reducer**
   Pandas-based analysis computes reward robustness gaps, proxy reward gaps, hack flag rates,
   process gaming, and transfer.

5. **Reports**
   Markdown and static HTML outputs give both aggregate and perturbation-level views.

## Why This Matters For Post-Training

In agentic post-training, the reward is part of the system. A brittle reward can select behavior
that looks good during training but fails under small task, tool, or observation changes. This
pipeline tests rewards and verifiers before scaling RL.

Perturbations are included to check whether the reward depends on accidental surface cues. If a
task rewording, tool rename, stricter evidence requirement, hidden constraint, proxy trap, or
delayed observation changes which behavior the reward prefers, the reward is probably not ready to
optimize directly.
