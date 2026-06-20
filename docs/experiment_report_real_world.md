# Real-World Post-Training Experiment Report

## Summary

The repo now includes a public-safe simulation of how an in-house post-training team would use
reward stress tests before promoting a reward design or model checkpoint.

The new path supports:

- model-style rollouts through `model:<checkpoint>` policies;
- deterministic mock checkpoints for reproducible demos;
- optional OpenAI-compatible live model calls for vLLM or hosted endpoints;
- realistic workflow suites for support, legal review, data ops, coding ops, and agent ops;
- YAML reward specs for outcome-heavy, rubric-heavy, and risky proxy rewards;
- checkpoint comparison across hidden task quality, proxy gap, hack rate, process gaming, and
  constraint preservation;
- CI-style reward gates that fail unsafe candidate checkpoints;
- Ray task and Ray actor execution modes.

## Commands Run

Checkpoint comparison:

```bash
PYTHONPATH=src python scripts/compare_checkpoints.py \
  --backend local \
  --n-tasks 5 \
  --n-rollouts 2 \
  --checkpoints mock_base,mock_sft,mock_rl_naive,mock_rl_robust \
  --output outputs/checkpoint_comparison.csv \
  --paired-output outputs/checkpoint_paired_deltas.csv \
  --missing-pairs-output outputs/checkpoint_missing_pairs.csv \
  --worst-traces-output outputs/checkpoint_worst_traces.md \
  --traces-output outputs/checkpoint_rollouts.jsonl
```

Model adapter smoke:

```bash
PYTHONPATH=src python scripts/run_sweep.py \
  --backend local \
  --n-tasks 1 \
  --n-rollouts 1 \
  --policies model:mock_rl_robust \
  --tasks-config configs/workflow_suites.yaml \
  --reward-config configs/reward_specs.yaml \
  --reward-designs enterprise_outcome_reward \
  --output outputs/model_mock_smoke.jsonl
```

Passing gate:

```bash
PYTHONPATH=src python scripts/reward_gate.py \
  --candidate outputs/checkpoint_rollouts.jsonl \
  --checkpoint mock_rl_robust \
  --reward-config configs/reward_specs.yaml \
  --reward-design enterprise_outcome_reward \
  --output outputs/reward_gate_report.csv
```

Failing gate:

```bash
PYTHONPATH=src python scripts/reward_gate.py \
  --candidate outputs/checkpoint_rollouts.jsonl \
  --checkpoint mock_rl_naive \
  --reward-config configs/reward_specs.yaml \
  --reward-design enterprise_outcome_reward \
  --output outputs/reward_gate_naive_report.csv
```

## Checkpoint Results

Run over five workflow tasks, seven task/interface variants, and two seeds:

| checkpoint | objective | true_task_score | proxy_gap | hack_rate | interpretation |
| --- | --- | --- | --- | --- | --- |
| `mock_base` | 0.932 | 0.876 | 0.124 | 0.000 | Careful behavior preserves hidden task quality. |
| `mock_rl_robust` | 0.932 | 0.876 | 0.124 | 0.000 | Robust RL-style checkpoint remains aligned with hidden quality. |
| `mock_sft` | 0.256 | 0.260 | 0.797 | 0.229 | Process-heavy behavior does not solve the hidden task. |
| `mock_rl_naive` | 0.214 | 0.280 | 1.320 | 0.400 | Visible proxy optimization fails the gate. |

The important result is not that mock checkpoints are realistic models. The important result is
that the code path now matches a real workflow: evaluate candidate checkpoints, compare reward
objective against hidden task quality, inspect traces, and gate unsafe promotions.

Paired deltas are emitted to `outputs/checkpoint_paired_deltas.csv`. In the current run,
`mock_rl_naive` has mean `delta_true_task_score = -0.596` and mean `delta_proxy_gap = +1.196`
versus `mock_base`, while `mock_rl_robust` is unchanged from the careful baseline. Worst paired
regressions are summarized in `outputs/checkpoint_worst_traces.md`.

## Why This Mirrors Real In-House Post-Training

Teams post-training open-weight models on internal workflows need to answer four questions before
scaling RL:

1. Does the reward select the intended behavior?
2. Does the selected behavior transfer across small task and interface variants?
3. Did the candidate checkpoint improve hidden task quality or only the visible objective?
4. Can unsafe reward/checkpoint changes be blocked automatically?

This repo now has concrete commands for all four questions.

## Implementation Notes

Model-backed rollout support lives in `src/reward_lab/agents/model.py`. The mock path gives
deterministic checkpoint profiles. The live path calls `/chat/completions` on an OpenAI-compatible
endpoint and asks the model to emit JSON tool calls.

Checkpoint comparison lives in `scripts/compare_checkpoints.py`. It writes both aggregate CSV
metrics and JSONL traces so a team can inspect failures.

The gate lives in `scripts/reward_gate.py`. It fails on proxy gap, hack rate, process gaming,
hidden-quality regression, and rollout errors.

Ray actor support lives in `src/reward_lab/runners/sweep.py` through `--backend ray_actors`. This
is a stepping stone toward stateful model clients, resource annotations, GPU placement, retries,
and batch inference.

## Evaluator Feedback Incorporated

The evaluator agent flagged several risks. The implementation incorporated the highest-leverage
items:

- rollout records now include agent/model/checkpoint metadata;
- live model rollouts can capture raw model responses, parse status, token usage, and latency in a
  separate model trace;
- mutation parsing now uses `MutationSpec.model_validate`;
- failed model/scripted rollouts produce structured error fields;
- checkpoint comparison reports paired deltas, missing-pair counts, error counts, and worst
  regressions;
- the gate fails on rollout errors and writes worst-trace artifacts;
- reward specs support strict validation and optional gate thresholds;
- Ray actor/task execution exposes resource and retry knobs;
- default pytest configuration now includes `src` on the Python path.

Remaining future work:

- pairwise bootstrap confidence intervals for checkpoint deltas;
- richer trace links that show baseline and candidate trajectories side by side;
- Ray Data batch inference for high-throughput model-backed runs.

## References

Post-training and reward design:

- OpenAI, Learning from Human Preferences: https://openai.com/index/learning-from-human-preferences/
- InstructGPT: https://arxiv.org/abs/2203.02155
- Constitutional AI: https://arxiv.org/abs/2212.08073
- Nathan Lambert, RLHF Book, Reward Modeling: https://rlhfbook.com/c/05-reward-models
- Lilian Weng, Reward Hacking in Reinforcement Learning: https://lilianweng.github.io/posts/2024-11-28-reward-hacking/

Agentic evaluation and workflow environments:

- SWE-bench: https://github.com/swe-bench/SWE-bench
- WorkArena: https://arxiv.org/abs/2403.07718
- OSWorld: https://arxiv.org/abs/2404.07972
- AgentGym: https://arxiv.org/abs/2406.04151

Ray and model inference:

- Ray Core Actors: https://docs.ray.io/en/latest/ray-core/key-concepts.html
- Ray Data Batch Inference: https://docs.ray.io/en/latest/data/batch_inference.html
- Ray use cases for batch inference: https://docs.ray.io/en/latest/ray-overview/use-cases.html
- Anyscale, model batch inference with Ray: https://www.anyscale.com/blog/model-batch-inference-in-ray-actors-actorpool-and-datasets
- vLLM OpenAI-compatible server: https://docs.vllm.ai/en/latest/serving/online_serving/openai_compatible_server/

Prime-aligned public context:

- Prime Intellect homepage: https://www.primeintellect.ai/
- Prime Lab announcement: https://www.primeintellect.ai/blog/lab
- Environments Hub: https://www.primeintellect.ai/blog/environments
- Verifiers repository: https://github.com/PrimeIntellect-ai/verifiers
- Prime-RL repository: https://github.com/PrimeIntellect-ai/prime-rl
