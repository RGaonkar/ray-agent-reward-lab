# Ray Summit Proposal

## Title

Scaling Reward Signal Stress Tests for Agentic Post-Training with Ray

## Abstract

Agentic post-training pipelines increasingly optimize models against reward functions, verifiers,
and process signals. But brittle rewards can push agents toward shortcuts instead of robust task
solving. This talk presents a Ray-based pipeline for distributed reward stress testing: paired
rollout sweeps, task/interface perturbations, proxy-reward traps, trace-level debugging, and
dashboards for diagnosing reward failures before they become training failures.

## Audience

ML infrastructure engineers, applied AI researchers, agent platform builders, RL/post-training
teams, and evaluation engineers.

## Topics

- Agentic AI
- Reinforcement Learning
- Post Training
- Ray Deep Dives

## Takeaways

- How to model reward-signal stress testing as a Ray workload.
- How to run distributed rollout sweeps across reward designs, perturbations, and seeds.
- How proxy rewards and naive process rewards fail under agentic pressure.
- How to persist trace-level artifacts for debugging reward failures.
- How to add reward diagnostics before and during post-training loops.

## Why This Is A Ray Talk

The core workload is distributed environment interaction. Ray provides the rollout fanout,
worker isolation, and scalable execution path needed to move from a few hand-inspected trajectories
to hundreds or thousands of paired reward stress tests.

