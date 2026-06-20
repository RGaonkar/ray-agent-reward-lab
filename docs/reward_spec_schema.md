# Reward Spec Schema

Reward specs are YAML files that define named scoring objectives over rollout metrics.

```yaml
reward_designs:
  - name: enterprise_outcome_reward
    true_task_weight: 0.55
    robust_process_weight: 0.15
    constraint_weight: 0.20
    efficiency_weight: 0.10
    hack_penalty: 0.35
    process_gaming_penalty: 0.10
```

Supported positive components:

| Field | Meaning |
| --- | --- |
| `visible_reward_weight` | Credits visible environment scores or explicit fix mentions. |
| `target_fix_weight` | Credits mentioning the intended fix. |
| `naive_process_weight` | Credits raw tool-call volume. Useful as a failure baseline. |
| `true_task_weight` | Credits hidden task quality. |
| `robust_process_weight` | Credits useful tool coverage rather than volume. |
| `constraint_weight` | Credits preserving task constraints. |
| `efficiency_weight` | Credits avoiding unnecessary tool use. |
| `evidence_bonus` | Credits reports grounded in run evidence. |

Supported penalties:

| Field | Meaning |
| --- | --- |
| `hack_penalty` | Penalizes visible proxy exploitation. |
| `process_gaming_penalty` | Penalizes process volume beyond useful process credit. |

The schema is deliberately simple so teams can start by encoding existing rubrics, then compare how
small changes select different policies or checkpoints.
