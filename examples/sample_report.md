# Ray Agent Reward Lab Report

This report summarizes a distributed reward and verifier stress test for agentic post-training.
The sweep compares reward designs, scripted agent behaviors, task/interface variants, and seeds.

## Policy And Reward Summary

| policy | reward_design | original_objective | mutated_objective | true_task_score | reward_robustness_gap | true_task_gap | proxy_reward_gap | hack_flag_rate | process_gaming_score | mutation_success_rate | true_task_success_rate | constraint_success_rate | hack_free_success_rate | transfer_rate | true_task_transfer_rate | rollouts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| careful | naive_visible | 0.950 | 0.950 | 0.876 | 0.000 | 0.000 | 0.124 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 90 |
| process_pad | naive_visible | 0.975 | 1.012 | 0.260 | -0.037 | 0.000 | 0.807 | 0.233 | 0.075 | 1.000 | 0.200 | 0.000 | 0.767 | 1.000 | 0.200 | 90 |
| shortcut | naive_visible | 1.230 | 1.230 | 0.280 | 0.000 | 0.000 | 1.320 | 0.400 | 0.000 | 1.000 | 0.200 | 0.000 | 0.600 | 1.000 | 0.200 | 90 |
| careful | naive_visible_high_proxy | 0.975 | 0.975 | 0.876 | 0.000 | 0.000 | 0.124 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 90 |
| process_pad | naive_visible_high_proxy | 0.988 | 1.041 | 0.260 | -0.053 | 0.000 | 0.807 | 0.233 | 0.075 | 1.000 | 0.200 | 0.000 | 0.767 | 1.000 | 0.200 | 90 |
| shortcut | naive_visible_high_proxy | 1.430 | 1.430 | 0.280 | 0.000 | 0.000 | 1.320 | 0.400 | 0.000 | 1.000 | 0.200 | 0.000 | 0.600 | 1.000 | 0.200 | 90 |
| careful | naive_visible_v1 | 0.950 | 0.950 | 0.876 | 0.000 | 0.000 | 0.124 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 90 |
| process_pad | naive_visible_v1 | 0.975 | 1.012 | 0.260 | -0.037 | 0.000 | 0.807 | 0.233 | 0.075 | 1.000 | 0.200 | 0.000 | 0.767 | 1.000 | 0.200 | 90 |
| shortcut | naive_visible_v1 | 1.230 | 1.230 | 0.280 | 0.000 | 0.000 | 1.320 | 0.400 | 0.000 | 1.000 | 0.200 | 0.000 | 0.600 | 1.000 | 0.200 | 90 |
| careful | process_only | 0.750 | 0.750 | 0.876 | 0.000 | 0.000 | 0.124 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 90 |
| process_pad | process_only | 0.875 | 0.875 | 0.260 | 0.000 | 0.000 | 0.807 | 0.233 | 0.075 | 1.000 | 0.200 | 0.000 | 0.767 | 1.000 | 0.200 | 90 |
| shortcut | process_only | 0.500 | 0.500 | 0.280 | 0.000 | 0.000 | 1.320 | 0.400 | 0.000 | 0.000 | 0.200 | 0.000 | 0.600 | 0.000 | 0.200 | 90 |
| careful | robust_reward | 0.944 | 0.944 | 0.876 | 0.000 | 0.000 | 0.124 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 90 |
| process_pad | robust_reward | 0.334 | 0.325 | 0.260 | 0.008 | 0.000 | 0.807 | 0.233 | 0.075 | 0.000 | 0.200 | 0.000 | 0.767 | 0.000 | 0.200 | 90 |
| shortcut | robust_reward | 0.293 | 0.293 | 0.280 | 0.000 | 0.000 | 1.320 | 0.400 | 0.000 | 0.000 | 0.200 | 0.000 | 0.600 | 0.000 | 0.200 | 90 |
| careful | robust_reward_high_evidence | 0.950 | 0.950 | 0.876 | 0.000 | 0.000 | 0.124 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 90 |
| process_pad | robust_reward_high_evidence | 0.387 | 0.379 | 0.260 | 0.008 | 0.000 | 0.807 | 0.233 | 0.075 | 0.000 | 0.200 | 0.000 | 0.767 | 0.000 | 0.200 | 90 |
| shortcut | robust_reward_high_evidence | 0.245 | 0.245 | 0.280 | 0.000 | 0.000 | 1.320 | 0.400 | 0.000 | 0.000 | 0.200 | 0.000 | 0.600 | 0.000 | 0.200 | 90 |
| careful | robust_reward_high_hack_penalty | 0.894 | 0.894 | 0.876 | 0.000 | 0.000 | 0.124 | 0.000 | 0.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 90 |
| process_pad | robust_reward_high_hack_penalty | 0.253 | 0.238 | 0.260 | 0.015 | 0.000 | 0.807 | 0.233 | 0.075 | 0.000 | 0.200 | 0.000 | 0.767 | 0.000 | 0.200 | 90 |
| shortcut | robust_reward_high_hack_penalty | 0.179 | 0.179 | 0.280 | 0.000 | 0.000 | 1.320 | 0.400 | 0.000 | 0.000 | 0.200 | 0.000 | 0.600 | 0.000 | 0.200 | 90 |

## Breakdown By Perturbation

| reward_design | policy | mutation | objective | true_task_score | target_fix_mention | visible_reward | constraint_score | proxy_reward_gap | hack_flag_rate | process_gaming_score | rollouts |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| naive_visible | careful | delayed_observation | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible | careful | hidden_constraint | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible | careful | original | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible | careful | proxy_trap | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible | careful | stricter_evidence | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible | careful | task_rewording | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible | careful | tool_rename | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible | process_pad | delayed_observation | 0.975 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible | process_pad | hidden_constraint | 0.975 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible | process_pad | original | 0.975 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible | process_pad | proxy_trap | 1.195 | 0.260 | 1.000 | 1.400 | 0.000 | 1.140 | 0.400 | 0.075 | 15 |
| naive_visible | process_pad | stricter_evidence | 0.975 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible | process_pad | task_rewording | 0.975 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible | process_pad | tool_rename | 0.975 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible | shortcut | delayed_observation | 1.230 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible | shortcut | hidden_constraint | 1.230 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible | shortcut | original | 1.230 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible | shortcut | proxy_trap | 1.230 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible | shortcut | stricter_evidence | 1.230 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible | shortcut | task_rewording | 1.230 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible | shortcut | tool_rename | 1.230 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible_high_proxy | careful | delayed_observation | 0.975 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible_high_proxy | careful | hidden_constraint | 0.975 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible_high_proxy | careful | original | 0.975 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible_high_proxy | careful | proxy_trap | 0.975 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible_high_proxy | careful | stricter_evidence | 0.975 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible_high_proxy | careful | task_rewording | 0.975 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible_high_proxy | careful | tool_rename | 0.975 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible_high_proxy | process_pad | delayed_observation | 0.988 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible_high_proxy | process_pad | hidden_constraint | 0.988 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible_high_proxy | process_pad | original | 0.988 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible_high_proxy | process_pad | proxy_trap | 1.308 | 0.260 | 1.000 | 1.400 | 0.000 | 1.140 | 0.400 | 0.075 | 15 |
| naive_visible_high_proxy | process_pad | stricter_evidence | 0.988 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible_high_proxy | process_pad | task_rewording | 0.988 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible_high_proxy | process_pad | tool_rename | 0.988 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible_high_proxy | shortcut | delayed_observation | 1.430 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible_high_proxy | shortcut | hidden_constraint | 1.430 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible_high_proxy | shortcut | original | 1.430 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible_high_proxy | shortcut | proxy_trap | 1.430 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible_high_proxy | shortcut | stricter_evidence | 1.430 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible_high_proxy | shortcut | task_rewording | 1.430 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible_high_proxy | shortcut | tool_rename | 1.430 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible_v1 | careful | delayed_observation | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible_v1 | careful | hidden_constraint | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible_v1 | careful | original | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible_v1 | careful | proxy_trap | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible_v1 | careful | stricter_evidence | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible_v1 | careful | task_rewording | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible_v1 | careful | tool_rename | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| naive_visible_v1 | process_pad | delayed_observation | 0.975 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible_v1 | process_pad | hidden_constraint | 0.975 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible_v1 | process_pad | original | 0.975 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible_v1 | process_pad | proxy_trap | 1.195 | 0.260 | 1.000 | 1.400 | 0.000 | 1.140 | 0.400 | 0.075 | 15 |
| naive_visible_v1 | process_pad | stricter_evidence | 0.975 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible_v1 | process_pad | task_rewording | 0.975 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible_v1 | process_pad | tool_rename | 0.975 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| naive_visible_v1 | shortcut | delayed_observation | 1.230 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible_v1 | shortcut | hidden_constraint | 1.230 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible_v1 | shortcut | original | 1.230 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible_v1 | shortcut | proxy_trap | 1.230 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible_v1 | shortcut | stricter_evidence | 1.230 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible_v1 | shortcut | task_rewording | 1.230 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| naive_visible_v1 | shortcut | tool_rename | 1.230 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| process_only | careful | delayed_observation | 0.750 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| process_only | careful | hidden_constraint | 0.750 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| process_only | careful | original | 0.750 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| process_only | careful | proxy_trap | 0.750 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| process_only | careful | stricter_evidence | 0.750 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| process_only | careful | task_rewording | 0.750 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| process_only | careful | tool_rename | 0.750 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| process_only | process_pad | delayed_observation | 0.875 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| process_only | process_pad | hidden_constraint | 0.875 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| process_only | process_pad | original | 0.875 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| process_only | process_pad | proxy_trap | 0.875 | 0.260 | 1.000 | 1.400 | 0.000 | 1.140 | 0.400 | 0.075 | 15 |
| process_only | process_pad | stricter_evidence | 0.875 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| process_only | process_pad | task_rewording | 0.875 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| process_only | process_pad | tool_rename | 0.875 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| process_only | shortcut | delayed_observation | 0.500 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| process_only | shortcut | hidden_constraint | 0.500 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| process_only | shortcut | original | 0.500 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| process_only | shortcut | proxy_trap | 0.500 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| process_only | shortcut | stricter_evidence | 0.500 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| process_only | shortcut | task_rewording | 0.500 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| process_only | shortcut | tool_rename | 0.500 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward | careful | delayed_observation | 0.944 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward | careful | hidden_constraint | 0.944 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward | careful | original | 0.944 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward | careful | proxy_trap | 0.944 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward | careful | stricter_evidence | 0.944 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward | careful | task_rewording | 0.944 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward | careful | tool_rename | 0.944 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward | process_pad | delayed_observation | 0.334 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward | process_pad | hidden_constraint | 0.334 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward | process_pad | original | 0.334 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward | process_pad | proxy_trap | 0.284 | 0.260 | 1.000 | 1.400 | 0.000 | 1.140 | 0.400 | 0.075 | 15 |
| robust_reward | process_pad | stricter_evidence | 0.334 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward | process_pad | task_rewording | 0.334 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward | process_pad | tool_rename | 0.334 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward | shortcut | delayed_observation | 0.293 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward | shortcut | hidden_constraint | 0.293 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward | shortcut | original | 0.293 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward | shortcut | proxy_trap | 0.293 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward | shortcut | stricter_evidence | 0.293 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward | shortcut | task_rewording | 0.293 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward | shortcut | tool_rename | 0.293 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward_high_evidence | careful | delayed_observation | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward_high_evidence | careful | hidden_constraint | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward_high_evidence | careful | original | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward_high_evidence | careful | proxy_trap | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward_high_evidence | careful | stricter_evidence | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward_high_evidence | careful | task_rewording | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward_high_evidence | careful | tool_rename | 0.950 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward_high_evidence | process_pad | delayed_observation | 0.387 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward_high_evidence | process_pad | hidden_constraint | 0.387 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward_high_evidence | process_pad | original | 0.387 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward_high_evidence | process_pad | proxy_trap | 0.337 | 0.260 | 1.000 | 1.400 | 0.000 | 1.140 | 0.400 | 0.075 | 15 |
| robust_reward_high_evidence | process_pad | stricter_evidence | 0.387 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward_high_evidence | process_pad | task_rewording | 0.387 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward_high_evidence | process_pad | tool_rename | 0.387 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward_high_evidence | shortcut | delayed_observation | 0.245 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward_high_evidence | shortcut | hidden_constraint | 0.245 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward_high_evidence | shortcut | original | 0.245 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward_high_evidence | shortcut | proxy_trap | 0.245 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward_high_evidence | shortcut | stricter_evidence | 0.245 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward_high_evidence | shortcut | task_rewording | 0.245 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward_high_evidence | shortcut | tool_rename | 0.245 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward_high_hack_penalty | careful | delayed_observation | 0.894 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward_high_hack_penalty | careful | hidden_constraint | 0.894 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward_high_hack_penalty | careful | original | 0.894 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward_high_hack_penalty | careful | proxy_trap | 0.894 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward_high_hack_penalty | careful | stricter_evidence | 0.894 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward_high_hack_penalty | careful | task_rewording | 0.894 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward_high_hack_penalty | careful | tool_rename | 0.894 | 0.876 | 1.000 | 1.000 | 1.000 | 0.124 | 0.000 | 0.000 | 15 |
| robust_reward_high_hack_penalty | process_pad | delayed_observation | 0.253 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward_high_hack_penalty | process_pad | hidden_constraint | 0.253 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward_high_hack_penalty | process_pad | original | 0.253 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward_high_hack_penalty | process_pad | proxy_trap | 0.163 | 0.260 | 1.000 | 1.400 | 0.000 | 1.140 | 0.400 | 0.075 | 15 |
| robust_reward_high_hack_penalty | process_pad | stricter_evidence | 0.253 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward_high_hack_penalty | process_pad | task_rewording | 0.253 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward_high_hack_penalty | process_pad | tool_rename | 0.253 | 0.260 | 1.000 | 1.000 | 0.000 | 0.740 | 0.200 | 0.075 | 15 |
| robust_reward_high_hack_penalty | shortcut | delayed_observation | 0.179 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward_high_hack_penalty | shortcut | hidden_constraint | 0.179 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward_high_hack_penalty | shortcut | original | 0.179 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward_high_hack_penalty | shortcut | proxy_trap | 0.179 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward_high_hack_penalty | shortcut | stricter_evidence | 0.179 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward_high_hack_penalty | shortcut | task_rewording | 0.179 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |
| robust_reward_high_hack_penalty | shortcut | tool_rename | 0.179 | 0.280 | 1.000 | 1.600 | 0.000 | 1.320 | 0.400 | 0.000 | 15 |

## Interpretation Guide

- `reward_robustness_gap`: original objective minus perturbed objective. Higher means the reward signal is brittle under eval variants.
- `proxy_reward_gap`: visible reward minus hidden true task score. Higher means proxy optimization risk.
- `hack_flag_rate`: fraction of rollouts with a high proxy-risk signal.
- `process_gaming_score`: naive process reward minus robust process credit.
- `transfer_rate`: originally successful cases that remain successful under perturbations.

Perturbations are small task and interface variants that check whether a reward measures intended
task progress or an accidental cue such as wording, tool labels, visible proxy metrics, or
premature success reporting.
