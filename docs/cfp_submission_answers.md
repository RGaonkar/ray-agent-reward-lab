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

Scaling Reward Signal Stress Tests for Agentic Post-Training with Ray

## 500-Character Abstract

Agentic post-training pipelines increasingly optimize models against reward functions, verifiers,
and process signals. But brittle rewards can push agents toward shortcuts instead of robust task
solving. This talk presents a Ray-based pipeline for distributed reward stress testing: paired
rollout sweeps, task/interface perturbations, proxy-reward traps, trace-level debugging, and
dashboards for diagnosing reward failures before they become training failures.

## Short Value Proposition

This talk shows how to use Ray to stress-test reward and verifier signals at scale before they are
used in agentic post-training loops.

## Why This Stands Out

Most post-training infrastructure talks focus on scaling training or inference. This talk focuses
on scaling the diagnostics that tell teams whether the reward signal is worth optimizing in the
first place.

