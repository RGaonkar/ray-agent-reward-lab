# Ray Summit Proposal

## Title

Scaling Reward and Verifier Stress Tests for Agentic Post-Training with Ray

## Abstract

As more teams post-train open-weight models on agentic workflows, reward functions, verifiers,
rubrics, and process signals become production infrastructure. If those signals are brittle, RL can
amplify shortcuts instead of robust task solving. This talk presents a Ray-based pipeline for
stress-testing agentic rewards and verifiers before expensive post-training runs. The implementation
runs paired rollout sweeps across reward designs, task variants, policies, and seeds; captures
trace-level failures; and reports which objective a post-training loop would likely select.

The talk is framed from the perspective of RL, agents, and post-training infrastructure: how to
build the diagnostic layer that sits between environments/verifiers and large-scale optimization.
The demo is public-safe and synthetic, but the pattern maps directly to real in-house post-training
teams that need to test whether a verifier is worth optimizing before they spend training budget.

## Audience

ML infrastructure engineers, applied AI researchers, agent platform builders, RL/post-training
teams, and evaluation engineers.

## Topics

- Agentic AI
- Reinforcement Learning
- Post Training
- Ray Deep Dives
- Evaluation and observability

## Takeaways

- How to model reward and verifier stress testing as a Ray workload.
- How to run distributed rollout sweeps across reward designs, task variants, policies, and seeds.
- How proxy rewards and naive process rewards fail under post-training selection pressure.
- How to separate hidden task quality from the reward objective being optimized.
- How to persist trace-level artifacts for debugging verifier and reward failures.
- How to use local execution for debugging and Ray execution for scale-out rollout fanout.

## Why This Is A Ray Talk

The core workload is distributed environment interaction:

```text
tasks x policies x reward designs x task variants x seeds
```

Ray provides rollout fanout, worker isolation, and a scalable execution path from a few
hand-inspected trajectories to thousands of paired reward stress tests. The current implementation
keeps the local and Ray code paths equivalent, which is exactly the workflow post-training teams
need: debug locally, then scale the same evaluation grid when rollouts become model-backed,
slower, or distributed.

## Why This Aligns With Prime Intellect's Public Thesis

Prime Intellect publicly describes its direction as an open stack for self-improving agents:
compute, RL post-training, environments, evals, and inference. This project focuses on the missing
diagnostic layer inside that stack: reward and verifier validation before optimization.

The alignment is direct:

- Environment and verifier quality determines what RL post-training will select.
- Open-weight model teams need repeatable diagnostics before they run expensive RL loops.
- Hosted training and hosted evaluations become more useful when reward failure modes are surfaced
  before training.
- Distributed RL infrastructure needs distributed reward QA, not only distributed training.
- A public, synthetic implementation lets the talk show the pattern without exposing private model,
  customer, or employer details.

This should be presented as Prime-aligned expertise, not as a Prime product announcement. The claim
is that the work fits the public thesis around self-improving agents, environments, RL, and evals.

## Why Test Perturbations

Perturbations answer a practical post-training question: is the reward measuring the behavior we
want, or is it overfit to an accidental cue in the environment?

The demo uses small task and interface variants to expose common verifier failures:

- task rewording checks whether the reward depends on exact prompt phrasing;
- tool renaming checks whether the agent is rewarded for tool semantics or tool labels;
- stricter evidence checks whether final answers are grounded;
- hidden constraints check whether low-salience requirements survive optimization;
- proxy traps check whether visible metrics can dominate hidden task quality;
- delayed observations check whether the policy actually inspects state before reporting success.

These variants are cheap compared with RL runs, and they make reward failures visible before a
post-training loop turns them into selected behavior.

## Demo Artifacts

The repo includes an end-to-end Ray implementation:

- `configs/reward_designs.yaml` defines naive, process-only, and robust reward variants.
- `scripts/run_reward_design_sweep.py` runs the reward-design grid.
- `scripts/run_scale_experiment.py` compares rollout counts and Ray overhead.
- `scripts/compare_local_ray.py` verifies local/Ray output equivalence.
- `scripts/run_selection_simulation.py` simulates which policy each reward design would select.
- `examples/failure_traces.md` shows concrete trace failures.
- `docs/experiments_end_to_end.md` summarizes the experimental results.

The headline result is intentionally simple and memorable: naive visible rewards select shortcut
behavior, process-only rewards select process padding, and robust rewards select the careful policy
with better hidden task quality.

## Submission Positioning

This talk should be pitched as an implementation-heavy systems case study:

- It is practical for post-training teams, not only a research idea.
- It is Ray-native because the workload is environment rollout fanout.
- It is timely because companies are post-training open-weight models on internal workflows.
- It is public-safe because the demo uses synthetic tasks and scripted policies.
- It is extensible into a library for reward validation, checkpoint comparison, and verifier QA.
