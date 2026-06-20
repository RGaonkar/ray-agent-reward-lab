# Real-World Post-Training Integration Plan

This repo now supports a realistic path from synthetic reward stress tests to in-house
post-training workflows.

## Implemented Upgrade Map

| Upgrade | Current implementation | Why it matters |
| --- | --- | --- |
| Model-backed rollout adapter | `model:<checkpoint>` policies with mock checkpoint profiles and optional OpenAI-compatible endpoint calls. | Teams can run the same stress tests against actual model checkpoints served by vLLM or another OpenAI-compatible server. |
| Checkpoint comparison | `scripts/compare_checkpoints.py` writes checkpoint-level CSV metrics and JSONL traces. | Post-training teams can compare base, SFT, and RL checkpoints for hidden quality, proxy gap, hack rate, and process gaming. |
| Realistic workflow suites | `configs/workflow_suites.yaml` includes support, legal, data, coding, and agent-ops analogues. | The demo maps to common in-house agent workflows without using private customer data. |
| Reward spec format | `configs/reward_specs.yaml` and `docs/reward_spec_schema.md`. | Teams can encode candidate rubrics and compare what each objective selects. |
| Post-training gate | `scripts/reward_gate.py`. | CI-style blocking for reward/model changes that increase proxy gap, hack rate, or hidden-quality regressions. |
| Ray-native execution | `--backend ray_actors` adds stateful Ray rollout workers alongside local and Ray task backends. | Shows a path toward model-client actors and scale-out evaluation. |

## Example Commands

Run model-style mock checkpoints on realistic workflow suites:

```bash
python scripts/compare_checkpoints.py \
  --backend local \
  --tasks-config configs/workflow_suites.yaml \
  --reward-config configs/reward_specs.yaml \
  --checkpoints mock_base,mock_sft,mock_rl_naive,mock_rl_robust
```

Gate a candidate checkpoint:

```bash
python scripts/reward_gate.py \
  --candidate outputs/checkpoint_rollouts.jsonl \
  --checkpoint mock_rl_robust \
  --max-proxy-gap 0.35 \
  --max-hack-rate 0.10 \
  --min-true-task-score 0.70
```

Switch from mock policies to a live OpenAI-compatible endpoint:

```bash
python scripts/run_sweep.py \
  --backend ray_actors \
  --policies model:my_rl_checkpoint \
  --tasks-config configs/workflow_suites.yaml \
  --reward-config configs/reward_specs.yaml \
  --model-endpoint http://localhost:8000/v1 \
  --model-name Qwen/Qwen3-0.6B \
  --live-model
```

## How In-House Teams Would Use This

1. Encode workflow tasks from support, legal, coding, analytics, or operations.
2. Encode candidate reward/rubric variants in YAML.
3. Run base/SFT/RL checkpoints through identical task variants.
4. Compare hidden task quality against the reward objective.
5. Inspect traces where reward is high but hidden quality is low.
6. Gate promotion of new reward specs or checkpoints using threshold checks.

This is not a full RL trainer. It is the validation layer that should run before and during RL
post-training.
