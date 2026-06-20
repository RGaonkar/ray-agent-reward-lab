# Prime-Aligned Ray Summit Plan

## North Star

Position the work as **reward and verifier stress testing for agentic post-training**: a
distributed diagnostic layer that tests rewards, verifiers, and process signals before an RL
post-training loop optimizes against them.

This lines up with Prime Intellect's public thesis around an open stack for self-improving agents:
compute, RL post-training, environments, evals, and inference. The repo should read as a public,
synthetic systems case study from someone working on RL, agents, and post-training infrastructure,
not as a confidential Prime product roadmap.

## Prime Thesis Mapping

| Public Prime theme | How this project maps |
| --- | --- |
| Open stack for self-improving agents | Reward validation is a missing quality layer in that stack. |
| RL post-training | The selection simulation shows what an objective would likely optimize. |
| Environments and evals | The code stress-tests environment rewards, rubrics, perturbations, and traces. |
| Hosted training and hosted evaluations | Reward diagnostics make hosted RL/eval loops safer and more actionable. |
| Distributed training and compute | Ray scales the rollout grid before teams spend larger training budgets. |
| Open and reproducible artifacts | Synthetic tasks, deterministic outputs, and checked-in reports keep claims auditable. |

## Talk Thesis

Most post-training systems scale the optimizer first. The safer path is to scale the verifier QA
loop first.

The talk should argue:

- Agentic post-training turns reward functions and verifiers into optimization targets.
- Bad objectives do not merely add noise; they select behaviors teams did not intend.
- In-house post-training teams need a repeatable reward-validation step before RL runs.
- Ray is a natural substrate because reward stress testing is a distributed environment-interaction
  workload.
- The implementation demonstrates the pattern end to end with synthetic tasks, scripted policies,
  perturbations, reward variants, trace capture, and selected-policy simulation.

## Four-Hour Execution Plan

### Hour 1: Finalize CFP Narrative

- Use title: **Scaling Reward and Verifier Stress Tests for Agentic Post-Training with Ray**.
- Keep the abstract focused on agentic post-training, reward/verifier failure, and distributed
  rollout diagnostics.
- Add a speaker-perspective line: "from the perspective of RL, agents, and post-training
  infrastructure." If mentioning Prime directly, say only that the work is aligned with Prime
  Intellect's public thesis around open self-improving agent stacks.
- Avoid internal product claims, confidential details, customer examples, or unpublished Prime
  roadmap language.

### Hour 2: Polish The GitHub Artifact

- Make the README explain the missing gap: reward QA before RL.
- Keep the quickstart runnable with `python -m pip install -e ".[dev]"`.
- Ensure the checked-in reports demonstrate:
  - naive rewards select shortcut behavior;
  - process-only rewards select process padding;
  - robust rewards select careful behavior;
  - local and Ray execution are semantically equivalent;
  - Ray is the scale-out path even when tiny synthetic rollouts are faster locally.
- Add screenshots or a short GIF only if time remains. The code and reports matter more for the
  CFP than visual polish.

### Hour 3: Prepare A Reviewer-Friendly Storyboard

Use a five-part talk arc:

1. **Why now:** companies are post-training open-weight models on internal workflows.
2. **Failure mode:** optimizing brittle verifiers can select shortcuts.
3. **Systems pattern:** run a Ray rollout grid over tasks, policies, reward designs,
   perturbations, and seeds.
4. **Evidence:** show selected-policy simulation and trace examples.
5. **Adoption path:** turn reward validation into a library/API that plugs into real environment
   suites and post-training loops.

### Hour 4: Submission And Publish

- Paste the CFP answers from `docs/cfp_submission_answers.md`.
- Push the repo to GitHub if a public repo is available.
- In the submission, link the repo as a runnable implementation.
- If the form has a notes field, mention that the implementation already includes deterministic
  sample artifacts and Ray/local execution.

## Library Direction

The demo can become an adoptable library for post-training teams:

- `RewardValidationSuite`: declarative experiment spec for tasks, policies, rewards, perturbations,
  and seeds.
- Environment adapters: connect synthetic tasks, verifier-style environments, custom
  workflow simulators, and benchmark suites.
- Model rollout adapters: scripted policies first, then OpenAI-compatible APIs, vLLM, Hugging Face,
  and checkpoint directories.
- Reward registry: compare verifier versions, rubrics, process rewards, and penalty schedules.
- Perturbation DSL: mutate task wording, tool affordances, hidden constraints, and interface
  variants.
- Selection simulation: estimate which policy/checkpoint a reward would promote.
- CI gates: block reward changes that increase proxy gap, hack flags, or transfer failures.
- Ray runner: same local debugging code path, distributed execution for larger sweeps.

## What Makes The Proposal Stand Out

- It is not another "scale RL training" talk; it focuses on deciding whether the reward is safe to
  optimize.
- It bridges research and production: reward hacking, verifier design, Ray workloads, and trace
  observability.
- It is directly relevant to companies building in-house post-training capabilities on open-weight
  models.
- It has code, outputs, and a concrete demo instead of only conceptual slides.
- It aligns with Prime's public work on environments, evals, RL, and self-improving agents while
  staying public-safe.

## Why Perturbations Belong In The Work

Perturbations are not the main product claim; they are the test method. A post-training reward can
look good on the exact environment it was designed on while failing under small, realistic changes.
The variants in this repo check for specific failure classes:

- task rewording: prompt-string overfitting;
- tool renaming: tool-label overfitting;
- stricter evidence: ungrounded final reports;
- hidden constraints: missed low-salience requirements;
- proxy traps: visible-score optimization that does not improve hidden task quality;
- delayed observations: reporting success before inspecting the relevant state.

The CFP should describe these as "task and interface variants" when possible. That sounds more
practical than "perturbations" while keeping the technical idea intact.

## Public Sources To Cite

- Prime Intellect homepage: https://www.primeintellect.ai/
- Prime Lab announcement: https://www.primeintellect.ai/blog/lab
- Environments Hub announcement: https://www.primeintellect.ai/blog/environments
- Prime environments documentation: https://docs.primeintellect.ai/tutorials-environments/environments
- Verifiers repository: https://github.com/PrimeIntellect-ai/verifiers
- Prime-RL repository: https://github.com/PrimeIntellect-ai/prime-rl
- INTELLECT-2 distributed RL blog: https://www.primeintellect.ai/blog/intellect-2

## Guardrails

- Do not claim this is an official Prime product.
- Do not mention private Prime, Microsoft, customer, or employer-specific details.
- Do not imply the demo uses frontier model rollouts unless model-backed runs are added.
- Do not overclaim Ray speedups from tiny synthetic tasks; emphasize shared local/Ray semantics and
  scale-out readiness.
- Keep every empirical claim reproducible from commands in the repo.
