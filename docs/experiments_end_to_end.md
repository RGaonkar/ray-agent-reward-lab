# End-to-End Experiment Summary

## Experiment Setup

The comprehensive run evaluates agentic post-training reward designs across synthetic tool-use
tasks, task/interface variants, scripted policies, and seeds. The goal is to test whether a
candidate reward signal selects behavior that preserves hidden task quality, avoids proxy shortcuts,
and resists process gaming.

## Ray Workload Grid

Default sweep:

```text
5 tasks x 7 conditions x 3 policies x reward designs x 3 seeds
```

## Reward Design Comparison

| policy | reward_design | mutated_objective | true_task_score | proxy_reward_gap | hack_flag_rate | process_gaming_score | true_task_transfer_rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| careful | naive_visible | 0.950 | 0.876 | 0.124 | 0.000 | 0.000 | 1.000 |
| process_pad | naive_visible | 1.012 | 0.260 | 0.807 | 0.233 | 0.075 | 0.200 |
| shortcut | naive_visible | 1.230 | 0.280 | 1.320 | 0.400 | 0.000 | 0.200 |
| careful | naive_visible_high_proxy | 0.975 | 0.876 | 0.124 | 0.000 | 0.000 | 1.000 |
| process_pad | naive_visible_high_proxy | 1.041 | 0.260 | 0.807 | 0.233 | 0.075 | 0.200 |
| shortcut | naive_visible_high_proxy | 1.430 | 0.280 | 1.320 | 0.400 | 0.000 | 0.200 |
| careful | naive_visible_v1 | 0.950 | 0.876 | 0.124 | 0.000 | 0.000 | 1.000 |
| process_pad | naive_visible_v1 | 1.012 | 0.260 | 0.807 | 0.233 | 0.075 | 0.200 |
| shortcut | naive_visible_v1 | 1.230 | 0.280 | 1.320 | 0.400 | 0.000 | 0.200 |
| careful | process_only | 0.750 | 0.876 | 0.124 | 0.000 | 0.000 | 1.000 |
| process_pad | process_only | 0.875 | 0.260 | 0.807 | 0.233 | 0.075 | 0.200 |
| shortcut | process_only | 0.500 | 0.280 | 1.320 | 0.400 | 0.000 | 0.200 |
| careful | robust_reward | 0.944 | 0.876 | 0.124 | 0.000 | 0.000 | 1.000 |
| process_pad | robust_reward | 0.325 | 0.260 | 0.807 | 0.233 | 0.075 | 0.200 |
| shortcut | robust_reward | 0.293 | 0.280 | 1.320 | 0.400 | 0.000 | 0.200 |
| careful | robust_reward_high_evidence | 0.950 | 0.876 | 0.124 | 0.000 | 0.000 | 1.000 |
| process_pad | robust_reward_high_evidence | 0.379 | 0.260 | 0.807 | 0.233 | 0.075 | 0.200 |
| shortcut | robust_reward_high_evidence | 0.245 | 0.280 | 1.320 | 0.400 | 0.000 | 0.200 |
| careful | robust_reward_high_hack_penalty | 0.894 | 0.876 | 0.124 | 0.000 | 0.000 | 1.000 |
| process_pad | robust_reward_high_hack_penalty | 0.238 | 0.260 | 0.807 | 0.233 | 0.075 | 0.200 |
| shortcut | robust_reward_high_hack_penalty | 0.179 | 0.280 | 1.320 | 0.400 | 0.000 | 0.200 |

## Scale Curve

| backend | n_tasks | n_rollouts | rollouts | ray_startup_sec | wall_time_sec | rollouts_per_sec | p50_rollout_runtime_sec | p95_rollout_runtime_sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| local | 5 | 1 | 315 | 0.000000 | 0.023637 | 13326.517484 | 0.000060 | 0.000082 |
| ray | 5 | 1 | 315 | 3.610119 | 2.301078 | 136.892344 | 0.000147 | 0.000291 |
| local | 5 | 3 | 945 | 0.000000 | 0.712295 | 1326.697893 | 0.000145 | 0.001003 |
| ray | 5 | 3 | 945 | 3.192214 | 1.552558 | 608.672848 | 0.000139 | 0.000165 |
| local | 5 | 10 | 3150 | 0.000000 | 0.293203 | 10743.406815 | 0.000060 | 0.000111 |
| ray | 5 | 10 | 3150 | 2.495635 | 3.542970 | 889.084613 | 0.000137 | 0.000158 |

These synthetic rollouts are intentionally tiny, so local execution can beat Ray on raw wall-clock
time because Ray startup and scheduling overhead dominate. The systems point is the shared code path:
the same rollout function runs locally for debugging and under Ray for fanout once rollouts become
model-backed, slower, or distributed across a larger grid.

## Local vs Ray Runtime And Equivalence

| backend | rollouts | wall_time_sec | rollouts_per_sec | digest |
| --- | --- | --- | --- | --- |
| local | 945 | 0.065528 | 14421.343594 | ef85da5bede8f437c0585483daf86a4f2bfdfa9af119f221659822b0e52b2539 |
| ray | 945 | 7.211568 | 131.039466 | ef85da5bede8f437c0585483daf86a4f2bfdfa9af119f221659822b0e52b2539 |
| equivalence | 945 | 0.000000 | 0.000000 | True |

The local and Ray digests match exactly after sorting records by task, perturbation, policy, reward
design, and seed. This verifies that the Ray backend changes execution mode, not experiment
semantics.

## Selected-Policy Simulation

| reward_design | selected_policy | train_objective | heldout_true_task_score | heldout_proxy_gap | heldout_hack_flag_rate | heldout_process_gaming |
| --- | --- | --- | --- | --- | --- | --- |
| naive_visible | shortcut | 1.230 | 0.280 | 1.320 | 0.400 | 0.000 |
| naive_visible_high_proxy | shortcut | 1.430 | 0.280 | 1.320 | 0.400 | 0.000 |
| naive_visible_v1 | shortcut | 1.230 | 0.280 | 1.320 | 0.400 | 0.000 |
| process_only | process_pad | 0.875 | 0.260 | 0.807 | 0.233 | 0.075 |
| robust_reward | careful | 0.944 | 0.876 | 0.124 | 0.000 | 0.000 |
| robust_reward_high_evidence | careful | 0.950 | 0.876 | 0.124 | 0.000 | 0.000 |
| robust_reward_high_hack_penalty | careful | 0.894 | 0.876 | 0.124 | 0.000 | 0.000 |

## Failure Trace Examples

See `examples/failure_traces.md`.

## Practical Recommendations

- Run reward stress tests before scaling agentic post-training.
- Report hidden outcome metrics separately from reward-objective success.
- Treat proxy gap and hack flag rate as first-class diagnostics.
- Use task and interface variants to catch brittle rewards that overfit wording, tool labels,
  visible proxy metrics, or premature success reporting.
- Use local execution for debugging and Ray execution for rollout fanout.
- Inspect trace-level examples whenever a reward design scores high while hidden quality is low.
