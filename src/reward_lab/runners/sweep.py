from __future__ import annotations

from itertools import product
from time import perf_counter
from typing import Any

from reward_lab.agents import POLICIES
from reward_lab.envs import AgentLabEnv, default_tasks
from reward_lab.evals.mutations import expand_mutations
from reward_lab.evals.rewards import score_episode
from reward_lab.models import PolicyName, RewardDesign, RolloutRecord, TaskSpec


def run_one(
    task: dict[str, Any],
    mutation: dict[str, Any],
    policy: str,
    reward_design: str,
    seed: int,
    reward_config_path: str | None = None,
) -> dict[str, Any]:
    start = perf_counter()
    task_spec = TaskSpec.model_validate(task)
    mutation_spec = expand_mutations([])[0].model_validate(mutation)
    env = AgentLabEnv(task_spec, mutation_spec, seed=seed)
    env.observation()
    POLICIES[policy](env)
    reward = score_episode(env, reward_design, reward_config_path)
    record = RolloutRecord(
        task_id=task_spec.id if mutation_spec.kind == "original" else f"{task_spec.id}__{mutation_spec.kind}",
        base_task_id=task_spec.id,
        policy=policy,  # type: ignore[arg-type]
        reward_design=reward_design,  # type: ignore[arg-type]
        mutation=mutation_spec,
        seed=seed,
        reward=reward,
        final_report=env.final_report,
        n_steps=len(env.steps),
        runtime_sec=perf_counter() - start,
        trajectory=env.steps,
    )
    return record.model_dump()


def _build_jobs(
    n_tasks: int,
    n_rollouts: int,
    policies: list[str],
    reward_designs: list[str],
    mutations: list[str] | None,
) -> list[tuple[dict[str, Any], dict[str, Any], str, str, int, str | None]]:
    tasks = [task.model_dump() for task in default_tasks()[:n_tasks]]
    mutation_specs = [mutation.model_dump() for mutation in expand_mutations(mutations)]
    return [
        (task, mutation, policy, reward_design, seed, None)
        for task, mutation, policy, reward_design, seed in product(
            tasks, mutation_specs, policies, reward_designs, range(n_rollouts)
        )
    ]


def run_sweep(
    backend: str = "ray",
    n_tasks: int = 5,
    n_rollouts: int = 3,
    policies: list[PolicyName] | None = None,
    reward_designs: list[RewardDesign] | None = None,
    mutations: list[str] | None = None,
    reward_config_path: str | None = None,
) -> list[dict[str, Any]]:
    policy_names = list(policies or ["careful", "shortcut", "process_pad"])
    design_names = list(reward_designs or ["naive_visible", "process_only", "robust_reward"])
    jobs = _build_jobs(n_tasks, n_rollouts, policy_names, design_names, mutations)
    jobs = [(*job[:-1], reward_config_path) for job in jobs]
    if backend == "local":
        return [run_one(*job) for job in jobs]
    if backend != "ray":
        raise ValueError("backend must be 'ray' or 'local'")
    import ray

    if not ray.is_initialized():
        ray.init(ignore_reinit_error=True)

    remote_run_one = ray.remote(run_one)
    refs = [remote_run_one.remote(*job) for job in jobs]
    return ray.get(refs)
