"""P69/SEC — the no-dead-contract-classes standing gate.

The P69 finding (proven live by the session's own reference sweeps): the
contract layer the P68 gate never walked carries the same dead-weight
class — 27 zero-reference names (28 def sites): a dozen DRF serializer
classes (+1 cascade) never routed to any view, four permission classes
never applied by any view (security-shaped capability protecting
nothing), four exception classes never raised or caught, six model
members no consumer calls (an abstract base no concrete model inherits
plus methods/properties and the system-role definitions dict
duplicated inline by the live role-creation path), the flat-service
method in the single ``apps/*/services.py`` module the P68 gate's
directory-only glob never walked (the seam hole this gate closes), and
a contextvar getter whose variable is set but never read anywhere.

(The register's exact items are listed — by name, with line evidence —
in ``docs/REMEDIATION_PLAN_2026-12-01_P69.md`` §1 and the P69 report;
deliberately NOT repeated here: the gate's own corpus is part of the
reference walk, so naming a REAL dead def in this file's prose or
fixtures would mask exactly the def it stands for — the
self-contamination lesson, encoded here as it was in the P68 gate's
synthetic-only fixtures.)

The walk: collect every non-dunder, non-convention def and class in the
contract modules, then count whole-tree token references over the
backend tree + the repo scripts. A def whose name appears ONLY at its
own def site(s) is dead and flagged. The counting is deliberately
CONSERVATIVE (tokens anywhere — comments, docstrings, string literals,
another class's same-named member — all count as references): the gate
can never false-flag a live def; a masked dead def is a false negative,
not a false positive.

The convention skips grow exactly by the dispatch conventions this
audit verified live: the P68 dunder + FRAMEWORK_DISPATCH set, plus the
DRF serializer naming dispatch (``get_*``/``validate_*`` — proven live
by the method-field getters and field validators), the Django manager
convention (``create_user``/``create_superuser`` — called by the
``createsuperuser`` management command by name), and the DRF permission
pair (``has_permission``/``has_object_permission``).

RED on the base tree: the 27-name register. GREEN: 0.
"""

from __future__ import annotations

import ast
import re
from collections import Counter
from pathlib import Path

import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = Path(__file__).resolve().parents[3]

# The reference corpus: the whole backend tree + the repo scripts.
CORPUS_ROOTS = [BACKEND_ROOT / "apps", BACKEND_ROOT / "common", BACKEND_ROOT / "config",
                BACKEND_ROOT / "tests", REPO_ROOT / "scripts"]

DUNDER_NAMES = {"__init__", "__str__", "__repr__", "__call__", "__eq__", "__hash__"}
# Django/DRF magic entry points a def must keep even when no tree
# reference names them (the P68 set, unchanged).
FRAMEWORK_DISPATCH = {
    "save", "delete", "clean", "clean_fields", "validate", "get_queryset",
    "get_serializer_class", "perform_create", "perform_update", "perform_destroy",
    "get_object", "list", "retrieve", "create", "update", "destroy",
}
# The Django user-manager convention: the ``createsuperuser`` management
# command invokes ``create_superuser`` (and ``create_user``) by name.
MANAGER_CONVENTION = {"create_user", "create_superuser"}
# The DRF permission pair dispatched by BasePermission.__call__.
PERMISSION_DISPATCH = {"has_permission", "has_object_permission"}

CONVENTION_SKIP = DUNDER_NAMES | FRAMEWORK_DISPATCH | MANAGER_CONVENTION | PERMISSION_DISPATCH


def _contract_modules() -> list[Path]:
    """The contract seam this gate pins: the serializer, permission,
    exception, model, flat-service and middleware modules (the P68
    service-directory seam stays pinned by the P68 gate; together the
    two gates cover every service shape — including the single-file
    ``apps/coa/services.py`` hole)."""
    out: list[Path] = []
    out.extend(sorted(BACKEND_ROOT.glob("apps/*/serializers.py")))
    out.extend(sorted(BACKEND_ROOT.glob("apps/*/serializers/*.py")))
    out.extend(sorted(BACKEND_ROOT.glob("apps/*/permissions.py")))
    out.extend(sorted(BACKEND_ROOT.glob("apps/*/services.py")))
    out.extend(sorted(BACKEND_ROOT.glob("apps/*/models.py")))
    out.extend(sorted(BACKEND_ROOT.glob("apps/*/models/*.py")))
    out.extend(sorted(BACKEND_ROOT.glob("common/exceptions.py")))
    out.extend(sorted(BACKEND_ROOT.glob("common/models.py")))
    out.extend(sorted(BACKEND_ROOT.glob("common/middleware/*.py")))
    return sorted(set(out))


def _is_serializer_module(path: Path) -> bool:
    return "serializers" in str(path)


def _collect_defs(tree: ast.AST, serializer_module: bool) -> list[str]:
    """Every non-dunder, non-convention def at module level or as a method
    of a top-level class, plus top-level classes themselves. Inner classes
    (``class Meta`` and friends — a direct child of a class) are Django
    scaffolding, not contract defs, and are skipped; so is everything
    deeper. Serializer modules additionally skip the ``get_*``/``validate_``
    DRF naming dispatch."""
    names: list[str] = []

    def visit(node: ast.AST, depth: int) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = child.name
                if not (name.startswith("__") and name.endswith("__")):
                    skip = name in CONVENTION_SKIP
                    drf_dispatch = name.startswith("get_") or name.startswith("validate_")
                    if serializer_module and drf_dispatch:
                        skip = True
                    # collect: classes only at module level (depth 0);
                    # functions at module level or as methods of a
                    # top-level class (depth 0/1). Inner classes at
                    # depth 1 are scaffolding (``Meta``) — skipped.
                    collectable = isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) \
                        or depth == 0
                    if not skip and collectable and depth <= 1:
                        names.append(name)
                visit(child, depth + 1)
            else:
                visit(child, depth + 1)

    visit(tree, 0)
    return names


def _token_counts(corpus: str) -> Counter:
    return Counter(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", corpus))


def _find_dead(defs: Counter, tokens: Counter) -> list[str]:
    """A name is dead when its total token count equals its def count —
    every occurrence in the corpus IS a def site, nothing references it."""
    return sorted(name for name, d in defs.items() if tokens.get(name, 0) <= d)


def _walk_the_real_tree() -> list[str]:
    corpus_parts: list[str] = []
    for root in CORPUS_ROOTS:
        for p in sorted(root.rglob("*.py")):
            corpus_parts.append(p.read_text(encoding="utf-8", errors="replace"))
    tokens = _token_counts("\n".join(corpus_parts))

    defs: Counter = Counter()
    for module_path in _contract_modules():
        source = module_path.read_text(encoding="utf-8", errors="replace")
        defs.update(_collect_defs(ast.parse(source, filename=str(module_path)),
                                  _is_serializer_module(module_path)))
    return _find_dead(defs, tokens)


def test_no_dead_contract_defs_in_the_contract_seam() -> None:
    """No contract-layer def (serializer/permission/exception/model/
    flat-service/middleware) may be zero-referenced across the tree."""
    offenders = _walk_the_real_tree()
    assert not offenders, (
        "Dead contract-layer defs found (defs with zero references anywhere "
        "in the tree — dead weight presenting as capability, the P69 register): "
        f"{offenders}. Either wire the def to a real consumer or delete it; "
        "the P68/P69 disposition is Delete."
    )


@pytest.mark.parametrize(
    "sanctioned_shape",
    [
        # a serializer class referenced by a view elsewhere in the corpus
        (
            {"synthetic_serializer": 1},
            {"synthetic_serializer": 3},
        ),
        # two same-named defs where the sibling carries a reference —
        # the conservative pass (the gate never false-flags)
        (
            {"synthetic_same_name": 2},
            {"synthetic_same_name": 3},
        ),
        # a module-level function (not just class methods) with a caller
        (
            {"synthetic_helper_fn": 1},
            {"synthetic_helper_fn": 5},
        ),
        # a def whose ONLY extra mention is a comment still counts as
        # referenced (the conservative token count)
        (
            {"synthetic_comment_case": 1},
            {"synthetic_comment_case": 2},
        ),
    ],
)
def test_the_gate_tolerates_referenced_shapes(sanctioned_shape) -> None:
    defs, tokens = sanctioned_shape
    assert _find_dead(Counter(defs), Counter(tokens)) == []


@pytest.mark.parametrize(
    "dead_shape",
    [
        # the P69 finding shape: one def site, only the def token
        # (synthetic names ONLY: the gate's own corpus is part of the
        # reference walk, so a self-test naming a REAL dead def would
        # mask exactly the def it stands for — the self-contamination
        # lesson)
        ({"synthetic_dead_class": 1}, {"synthetic_dead_class": 1}),
        # three sibling defs, zero external references
        ({"_synthetic_private_helper": 3}, {"_synthetic_private_helper": 3}),
        # a def with not even a token (impossible in-tree, but pinned)
        ({"never_anywhere": 1}, {}),
    ],
)
def test_the_gate_flags_the_dead_shapes(dead_shape) -> None:
    defs, tokens = dead_shape
    assert _find_dead(Counter(defs), Counter(tokens)) != []


def test_the_collect_walk_skips_conventions_and_inner_classes() -> None:
    """Django/DRF magic, the serializer naming dispatch, the manager
    convention and inner classes (``Meta``) are never candidates — they
    are dispatched by convention, not by tree reference; and a class at
    depth >= 2 is framework scaffolding, not a contract def."""
    source = (
        "class SynthSerializer(serializers.Serializer):\n"      # depth 0 — collected
        "    class Meta:\n"                                       # depth 2 — skipped
        "        model = None\n"
        "    def get_field(self, obj):\n"                         # get_* — skipped
        "        return obj\n"
        "    def validate_field(self, value):\n"                 # validate_* — skipped
        "        return value\n"
        "    def save(self):\n"                                   # framework — skipped
        "        pass\n"
        "    def synth_method(self):\n"                           # depth 1 — collected
        "        return 1\n"
        "\n"
        "class SynthModel(models.Model):\n"                      # depth 0 — collected
        "    def create_user(self, username):\n"                 # manager convention — skipped
        "        return username\n"
        "    def has_permission(self, request, view):\n"         # DRF permission — skipped
        "        return True\n"
        "    def synth_plain(self):\n"                            # depth 1 — collected
        "        return 2\n"
        "\n"
        "def synth_module_fn():\n"                                # depth 0 — collected
        "    return 3\n"
    )
    assert sorted(_collect_defs(ast.parse(source), serializer_module=True)) == [
        "SynthModel", "SynthSerializer", "synth_method", "synth_module_fn", "synth_plain",
    ]
