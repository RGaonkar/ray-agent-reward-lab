# Ray Summit CFP Draft Answers

## Proposed Session Topic

Select:

- Agentic AI
- Reinforcement Learning
- Post Training
- Ray Deep Dives

## Industry

AI Natives or Other: AI infrastructure / Agentic AI.

## Audience

Advanced if emphasizing architecture and Ray execution details.

Intermediate if emphasizing practical case study and implementation pattern.

## Title

Reward Stress Tests for Agentic RL with Ray

## 500-Character Abstract

As teams post-train open-weight models on agentic workflows, rewards and verifiers become
optimization targets. Brittle signals can select shortcuts instead of robust task solving. This
talk presents a Ray-based pipeline for distributed stress tests across reward designs, task
variants, policies, and seeds, with trace-level debugging and selected-policy simulation before
expensive RL runs.

Character count: 392

## Longer Abstract

Agentic post-training pipelines increasingly optimize models against reward functions, verifiers,
rubrics, tool-use signals, and process feedback. If those signals are brittle, RL can amplify proxy
shortcuts instead of robust task solving. This talk presents a Ray-based pipeline for
stress-testing candidate rewards and verifiers before they become expensive training targets.

The implementation runs a distributed grid across synthetic long-horizon tasks, scripted policies,
reward designs, task/interface variants, and seeds. It captures JSONL traces, aggregate
metrics, dashboards, local-vs-Ray equivalence checks, and a selected-policy simulation that shows
which behavior each reward design would likely promote. In the demo, naive visible rewards select
shortcut behavior, process-only rewards select process padding, and robust rewards select the
careful policy with stronger hidden task quality.

The session is designed for post-training teams, agent infrastructure builders, and evaluation
engineers who need a practical pattern for scaling reward and verifier diagnostics before RL
optimization. The demo is public-safe and synthetic, but the workflow maps directly to teams
post-training open-weight models on internal workflows.

## Short Value Proposition

This talk shows how to use Ray to stress-test reward and verifier signals before they are optimized
in agentic post-training loops.

## Why This Stands Out

Most post-training infrastructure talks focus on scaling training or inference. This talk focuses
on scaling the diagnostics that tell teams whether the reward signal is worth optimizing in the
first place.

It also has a concrete implementation: reward-design sweeps, Ray/local execution, scale curves,
selected-policy simulation, and trace examples. That makes the talk actionable for companies
building in-house post-training pipelines around open-weight models.

## Speaker Perspective

Frame this as expertise from an RL, agents, and post-training infrastructure practitioner. If the
submission allows a short affiliation/context note, use language like:

> This talk is aligned with Prime Intellect's public thesis around an open stack for
> self-improving agents: compute, RL post-training, environments, evals, and inference. The demo is
> a public-safe pattern for testing rewards and verifiers before optimization.

Avoid positioning it as an official Prime product announcement.

## Reviewer-Friendly Bullets

- Ray-native workload: `tasks x policies x reward designs x task variants x seeds`.
- Practical gap: reward/verifier QA before expensive RL post-training.
- Demo included: deterministic synthetic tasks, trace capture, CSV/Markdown/HTML reports.
- Result: naive rewards select shortcuts, process-only rewards select process padding, robust
  rewards select careful behavior.
- Audience value: a pattern in-house post-training teams can adapt to their own environments.

## Backup Titles

- Scaling Reward Stress Tests for Agentic Post-Training
- Scaling Reward Validation for Agentic Post-Training with Ray
- Before You Train the Agent: Scaling Reward Diagnostics with Ray
- Scaling Verifier Stress Tests for Agentic RL with Ray
