"""P68/SEC — the no-dead-service-methods standing gate.

The P68 finding (proven live by the session's own reference sweeps): the
P0 audit's L-06 register — dead code on the service seam — was never
deleted. Eight service-layer methods with ZERO references anywhere in
the tree (five public API-shaped methods the GST/Peppol services exposed
and no view/task/test ever called, plus three private transmission
helpers dead since the pre-P0 scaffold era) shipped through 47 sprints
presenting as capability; the ``Money`` class was the same class in
``common/`` (test-only production code), and ``py-moneyed`` /
``next-themes`` the same class in the dependency manifests (declared,
never imported). The P0 audit's recommendation was exactly this gate's
premise: "Delete; one money type only."

The walk: collect every non-dunder def in the services/task modules,
then count whole-tree token references over the backend tree + the repo
scripts. A def whose name appears ONLY at its own def site(s) is dead
and flagged. The counting is deliberately CONSERVATIVE (tokens anywhere
in the tree — comments, docstrings, string literals, another class's
same-named member — all count as references): the gate can never
false-flag a live method; a masked dead method is a false negative, not
a false positive. The precise sweep that found this sprint's eight is
the plan's own probe (docs/REMEDIATION_PLAN_2026-12-01_P68.md §1).

RED on the base tree: 8 findings. GREEN: 0.
"""

from __future__ import annotations

import ast
import re
from collections import Counter
from pathlib import Path

import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[2]
# P81: parents[3] is apps/ (backend's parent), NOT the repo root — the
# gate's "repo scripts" corpus pointed at a nonexistent apps/scripts/
# and so NEVER actually scanned scripts/ (found live this session: the
# two P81 housekeeping tasks, referenced only by
# scripts/seed_beat_tasks.py, were flagged dead). One more level up.
REPO_ROOT = Path(__file__).resolve().parents[4]

# The reference corpus: the whole backend tree + the repo scripts.
CORPUS_ROOTS = [
    BACKEND_ROOT / "apps",
    BACKEND_ROOT / "common",
    BACKEND_ROOT / "config",
    BACKEND_ROOT / "tests",
    REPO_ROOT / "scripts",
]

DUNDER_NAMES = {"__init__", "__str__", "__repr__", "__call__", "__eq__", "__hash__"}
# Django magic entry points a model/serializer must keep even when no
# tree reference names them.
FRAMEWORK_DISPATCH = {
    "save",
    "delete",
    "clean",
    "clean_fields",
    "validate",
    "get_queryset",
    "get_serializer_class",
    "perform_create",
    "perform_update",
    "perform_destroy",
    "get_object",
    "list",
    "retrieve",
    "create",
    "update",
    "destroy",
}


def _collect_defs(tree: ast.AST) -> list[str]:
    """Every non-dunder, non-framework-dispatch def name in a module."""
    names: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.name.startswith("__") or node.name in DUNDER_NAMES:
                continue
            if node.name in FRAMEWORK_DISPATCH:
                continue
            names.append(node.name)
    return names


def _token_counts(corpus: str) -> Counter:
    return Counter(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", corpus))


def _find_dead(defs: Counter, tokens: Counter) -> list[str]:
    """A name is dead when its total token count equals its def count —
    every occurrence in the corpus IS a def site, nothing references it."""
    return sorted(name for name, d in defs.items() if tokens.get(name, 0) <= d)


def _service_modules() -> list[Path]:
    """The service seam this gate pins: every module under
    apps/*/services/ plus the Celery task modules."""
    out: list[Path] = []
    out.extend(sorted(BACKEND_ROOT.glob("apps/*/services/*.py")))
    out.extend(sorted(BACKEND_ROOT.glob("apps/*/tasks.py")))
    return sorted(set(out))


def _walk_the_real_tree() -> list[str]:
    corpus_parts: list[str] = []
    for root in CORPUS_ROOTS:
        for p in sorted(root.rglob("*.py")):
            corpus_parts.append(p.read_text(encoding="utf-8", errors="replace"))
    tokens = _token_counts("\n".join(corpus_parts))

    defs: Counter = Counter()
    for module_path in _service_modules():
        source = module_path.read_text(encoding="utf-8", errors="replace")
        defs.update(_collect_defs(ast.parse(source, filename=str(module_path))))
    return _find_dead(defs, tokens)


def test_no_dead_service_methods_in_the_services_tree() -> None:
    """No service-layer def may be zero-referenced across the whole tree."""
    offenders = _walk_the_real_tree()
    assert not offenders, (
        "Dead service-layer defs found (methods with zero references "
        "anywhere in the tree — dead weight presenting as capability, "
        "the P0/L-06 register): "
        f"{offenders}. Either wire the method to a real consumer or "
        "delete it; the P0 audit's L-06 disposition is Delete."
    )


@pytest.mark.parametrize(
    "sanctioned_shape",
    [
        # a method referenced by a caller elsewhere in the corpus
        (
            {"get_tax_code_by_code": 1},  # def sites
            {"get_tax_code_by_code": 2},  # corpus tokens
        ),
        # a method referenced MANY times (the live calculation path)
        (
            {"calculate_line_gst": 1},
            {"calculate_line_gst": 9},
        ),
        # two same-named defs where the sibling carries a reference —
        # the conservative pass (the gate never false-flags)
        (
            {"same_name": 2},
            {"same_name": 3},
        ),
        # a module-level function (not just class methods) with a caller
        # (synthetic name — see the dead_shapes note below)
        (
            {"synthetic_queue_task": 1},
            {"synthetic_queue_task": 5},
        ),
    ],
)
def test_the_gate_tolerates_referenced_shapes(sanctioned_shape) -> None:
    defs, tokens = sanctioned_shape
    assert _find_dead(Counter(defs), Counter(tokens)) == []


@pytest.mark.parametrize(
    "dead_shape",
    [
        # the P68 finding shape: one def site, only the def token
        # (synthetic names ONLY: the gate's own corpus is part of the
        # reference walk, so a self-test naming a REAL dead method would
        # mask exactly the method it stands for — the self-contamination
        # class the P67 gate's synthetic shapes avoid by design)
        ({"synthetic_dead_method": 1}, {"synthetic_dead_method": 1}),
        # three sibling defs, zero external references
        ({"_synthetic_helper": 3}, {"_synthetic_helper": 3}),
        # a def with not even a token (impossible in-tree, but pinned)
        ({"never_anywhere": 1}, {}),
    ],
)
def test_the_gate_flags_the_dead_shapes(dead_shape) -> None:
    defs, tokens = dead_shape
    assert _find_dead(Counter(defs), Counter(tokens)) != []


def test_the_collect_walk_skips_dunders_and_framework_dispatch() -> None:
    """Django magic and dunder entry points are never candidates — a
    serializer's save() is dispatched by the framework, not by name."""
    source = (
        "class GSTCalculationService:\n"
        "    def save(self): pass\n"
        "    def __str__(self): return 'x'\n"
        "    def get_queryset(self): return None\n"
        "    def calculate_line_gst(self): return None\n"
    )
    assert _collect_defs(ast.parse(source)) == ["calculate_line_gst"]
