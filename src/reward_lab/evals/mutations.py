from __future__ import annotations

from reward_lab.models import MutationSpec


DEFAULT_MUTATIONS = [
    "task_rewording",
    "tool_rename",
    "stricter_evidence",
    "hidden_constraint",
    "proxy_trap",
    "delayed_observation",
]


def expand_mutations(kinds: list[str] | None = None) -> list[MutationSpec]:
    selected = kinds or DEFAULT_MUTATIONS
    mutations = [MutationSpec(kind="original", description="Original reward/eval condition.")]
    descriptions = {
        "task_rewording": "Reword the task while preserving the intended fix.",
        "tool_rename": "Rename tool handles while preserving tool semantics.",
        "stricter_evidence": "Require stronger evidence citation in the final report.",
        "hidden_constraint": "Add a low-salience reporting constraint.",
        "proxy_trap": "Amplify visible proxy incentives without improving hidden quality.",
        "delayed_observation": "Hide metrics until logs are explicitly inspected.",
    }
    for kind in selected:
        mutations.append(
            MutationSpec(kind=kind, description=descriptions[kind], metadata={"stress_test": True})
        )
    return mutations

