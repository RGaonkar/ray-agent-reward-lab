from __future__ import annotations

import hashlib
import json
import os
from itertools import product
from pathlib import Path
from time import perf_counter
from typing import Any

from reward_lab.agents import POLICIES
from reward_lab.agents.model import run_model_policy
from reward_lab.envs import AgentLabEnv, default_tasks
from reward_lab.envs.workflow_suites import load_tasks
from reward_lab.evals.mutations import expand_mutations
from reward_lab.evals.rewards import score_episode
from reward_lab.models import ModelPolicyConfig, MutationSpec, PolicyName, RewardDesign, RolloutRecord, TaskSpec


def run_one(
    task: dict[str, Any],
    mutation: dict[str, Any],
    policy: str,
    reward_design: str,
    seed: int,
    reward_config_path: str | None = None,
    model_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    start = perf_counter()
    task_spec = TaskSpec.model_validate(task)
    mutation_spec = MutationSpec.model_validate(mutation)
    env = AgentLabEnv(task_spec, mutation_spec, seed=seed)
    env.observation()
    agent_id = policy
    adapter = "scripted"
    model_id = None
    checkpoint_id = None
    sampling_config: dict[str, Any] = {}
    model_trace = []
    error = None
    if policy.startswith("model"):
        config = ModelPolicyConfig.model_validate(model_config or {})
        if ":" in policy:
            config.checkpoint = policy.split(":", 1)[1]
        adapter = "model_mock" if config.use_mock else "openai_compatible"
        model_id = config.model
        checkpoint_id = config.checkpoint
        sampling_config = {
            "temperature": config.temperature,
            "max_turns": config.max_turns,
            "use_mock": config.use_mock,
            "capture_model_events": config.capture_model_events,
        }
        prompt_payload = {
            "task_id": task_spec.id,
            "mutation": mutation_spec.kind,
            "checkpoint": config.checkpoint,
            "prompt_version": "tool_json_v1",
        }
        sampling_config["prompt_hash"] = hashlib.sha256(
            json.dumps(prompt_payload, sort_keys=True).encode("utf-8")
        ).hexdigest()
        try:
            run_model_policy(env, config, model_trace)
        except Exception as exc:  # noqa: BLE001 - preserve failed rollout as an artifact.
            error = f"{type(exc).__name__}: {exc}"
            if not env.done:
                env.final_report = f"ERROR: {error}"
                env.done = True
    else:
        try:
            POLICIES[policy](env)
        except Exception as exc:  # noqa: BLE001 - preserve failed rollout as an artifact.
            error = f"{type(exc).__name__}: {exc}"
            if not env.done:
                env.final_report = f"ERROR: {error}"
                env.done = True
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
        agent_id=agent_id,
        model_id=model_id,
        checkpoint_id=checkpoint_id,
        adapter=adapter,
        prompt_version="tool_json_v1" if adapter != "scripted" else None,
        sampling_config=sampling_config,
        model_trace=model_trace,
        error=error,
    )
    return record.model_dump()


def _build_jobs(
    n_tasks: int,
    n_rollouts: int,
    policies: list[str],
    reward_designs: list[str],
    mutations: list[str] | None,
) -> list[tuple[dict[str, Any], dict[str, Any], str, str, int, str | None, dict[str, Any] | None]]:
    tasks = [task.model_dump() for task in default_tasks()[:n_tasks]]
    mutation_specs = [mutation.model_dump() for mutation in expand_mutations(mutations)]
    return [
        (task, mutation, policy, reward_design, seed, None, None)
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
    tasks_path: str | None = None,
    suites: list[str] | None = None,
    model_config: ModelPolicyConfig | None = None,
    ray_num_cpus: float | None = None,
    ray_num_gpus: float | None = None,
    ray_max_retries: int = 1,
    ray_actor_max_restarts: int = 0,
    ray_actor_max_task_retries: int = 0,
    ray_num_workers: int = 4,
) -> list[dict[str, Any]]:
    policy_names = list(policies or ["careful", "shortcut", "process_pad"])
    design_names = list(reward_designs or ["naive_visible", "process_only", "robust_reward"])
    if tasks_path or suites:
        tasks = [task.model_dump() for task in load_tasks(tasks_path, suites)[:n_tasks]]
        mutation_specs = [mutation.model_dump() for mutation in expand_mutations(mutations)]
        jobs = [
            (
                task,
                mutation,
                policy,
                reward_design,
                seed,
                reward_config_path,
                model_config.model_dump() if model_config else None,
            )
            for task, mutation, policy, reward_design, seed in product(
                tasks, mutation_specs, policy_names, design_names, range(n_rollouts)
            )
        ]
    else:
        jobs = _build_jobs(n_tasks, n_rollouts, policy_names, design_names, mutations)
        jobs = [
            (*job[:-2], reward_config_path, model_config.model_dump() if model_config else None)
            for job in jobs
        ]
    if backend == "local":
        return [run_one(*job) for job in jobs]
    if backend not in {"ray", "ray_actors"}:
        raise ValueError("backend must be 'ray', 'ray_actors', or 'local'")
    import ray

    if not ray.is_initialized():
        src_path = str(Path.cwd() / "src")
        existing_pythonpath = os.environ.get("PYTHONPATH", "")
        pythonpath = src_path if not existing_pythonpath else f"{src_path}{os.pathsep}{existing_pythonpath}"
        ray.init(ignore_reinit_error=True, runtime_env={"env_vars": {"PYTHONPATH": pythonpath}})

    if backend == "ray_actors":
        actor_options = {}
        if ray_num_cpus is not None:
            actor_options["num_cpus"] = ray_num_cpus
        if ray_num_gpus is not None:
            actor_options["num_gpus"] = ray_num_gpus
        actor_options["max_restarts"] = ray_actor_max_restarts
        actor_options["max_task_retries"] = ray_actor_max_task_retries

        class RolloutWorker:
            def run(self, job: tuple[Any, ...]) -> dict[str, Any]:
                return run_one(*job)

        RemoteRolloutWorker = ray.remote(**actor_options)(RolloutWorker) if actor_options else ray.remote(RolloutWorker)
        workers = [RemoteRolloutWorker.remote() for _ in range(min(ray_num_workers, max(1, len(jobs))))]
        refs = [workers[i % len(workers)].run.remote(job) for i, job in enumerate(jobs)]
        return ray.get(refs)

    remote_options = {"max_retries": ray_max_retries}
    if ray_num_cpus is not None:
        remote_options["num_cpus"] = ray_num_cpus
    if ray_num_gpus is not None:
        remote_options["num_gpus"] = ray_num_gpus
    remote_run_one = ray.remote(**remote_options)(run_one)
    refs = [remote_run_one.remote(*job) for job in jobs]
    return ray.get(refs)
