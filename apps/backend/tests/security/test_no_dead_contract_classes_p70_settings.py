"""P70/SEC — the no-dead-settings-keys standing gate (the settings tier).

The P70 finding (proven live by the session's own reference sweep): the
settings modules carry the same dead-weight class the P68/P69 gates
closed on the service and contract seams — a module-level configuration
assignment whose name appears NOWHERE else in the tree: not read by any
code, not composed into another setting, not guarded by an ``if KEY:``
wiring. Configuration presenting as behavior — a no-op assignment that
looks like it configures a framework mechanism while the real mechanism
lives elsewhere (in this repo's case, in the pytest configuration's
addopts, read directly this session).

(The register's exact items are listed — by name, with line evidence —
in ``docs/REMEDIATION_PLAN_2026-12-01_P70.md`` §1 and the P70 report;
deliberately NOT repeated here: the gate's own corpus is part of the
reference walk, so naming a REAL dead key in this file's prose or
fixtures would mask exactly the key it stands for — the
self-contamination lesson, encoded here as it was in the P68/P69
gates' synthetic-only fixtures.)

The walk: collect every module-level ``UPPER_CASE`` assignment across
``config/settings/*.py``; skip the framework-contract keys (the Django
core settings and the library families — Celery, CORS, ratelimit, DRF,
SimpleJWT, CSP, storages, django-extensions — consumed BY NAME by the
framework, never by a tree reference) and the ``ENV_*`` decoupled
shapes; then count whole-tree token references over the backend tree +
the repo scripts. A key whose total token count equals its own
assignment count is dead and flagged — every occurrence IS an
assignment site, nothing reads it. The counting is deliberately
CONSERVATIVE (tokens anywhere — comments, docstrings, string
literals, an ``if KEY:`` guard, an in-file composition into another
setting — all count as references): the gate can never false-flag a
live key; a masked dead key is a false negative, not a false positive.

RED on the base tree: the register. GREEN: 0.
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
CORPUS_ROOTS = [
    BACKEND_ROOT / "apps",
    BACKEND_ROOT / "common",
    BACKEND_ROOT / "config",
    BACKEND_ROOT / "tests",
    REPO_ROOT / "scripts",
]

# The Django core settings contract — consumed by the framework BY NAME
# (never by a tree reference). Only the keys the repo actually assigns.
DJANGO_CORE_CONTRACT = {
    "ADMINS",
    "ALLOWED_HOSTS",
    "ASGI_APPLICATION",
    "AUTH_PASSWORD_VALIDATORS",
    "AUTH_USER_MODEL",
    "CACHES",
    "DATABASES",
    "DATABASE_ROUTERS",
    "DEBUG",
    "DEBUG_PROPAGATE_EXCEPTIONS",
    "DEFAULT_AUTO_FIELD",
    "EMAIL_BACKEND",
    "INSTALLED_APPS",
    "LANGUAGE_CODE",
    "LOGGING",
    "MANAGERS",
    "MIDDLEWARE",
    "PASSWORD_HASHERS",
    "ROOT_URLCONF",
    "SECRET_KEY",
    "SEND_BROKEN_LINK_EMAILS",
    "STATIC_ROOT",
    "STATIC_URL",
    "STORAGES",
    "TEMPLATES",
    "TEST_RUNNER",
    "TIME_ZONE",
    "USE_I18N",
    "USE_TZ",
    "WSGI_APPLICATION",
    "X_FRAME_OPTIONS",
    "BASE_DIR",
}
# Library-family contract prefixes — the same by-name consumption rule
# (Celery, django-cors-headers, django-ratelimit, the security headers,
# session/CSRF cookie keys, SimpleJWT, django-csp, django-extensions).
LIBRARY_PREFIXES = (
    "CELERY_",
    "CORS_",
    "RATELIMIT_",
    "SECURE_",
    "SESSION_",
    "CSRF_",
    "EMAIL_",
    "SHELL_PLUS",
    "CONTENT_SECURITY_POLICY",
)
LIBRARY_EXACT = {"REST_FRAMEWORK", "SIMPLE_JWT"}
# The environment-decoupled naming shapes (the template documents them;
# they are env reads by design, not tree-referenced config).
ENV_SHAPE = re.compile(r"^ENV_|_ENV$")


def _is_framework_contract(name: str) -> bool:
    if name in DJANGO_CORE_CONTRACT or name in LIBRARY_EXACT:
        return True
    return name.startswith(LIBRARY_PREFIXES) or bool(ENV_SHAPE.search(name))


def _settings_modules() -> list[Path]:
    return sorted((BACKEND_ROOT / "config" / "settings").glob("*.py"))


def _collect_assignments(module: Path) -> Counter:
    """Module-level ``UPPER_CASE = ...`` assignments, non-contract only."""
    tree = ast.parse(module.read_text(encoding="utf-8", errors="replace"), filename=str(module))
    names = Counter()
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if (
                    isinstance(target, ast.Name)
                    and re.fullmatch(r"[A-Z][A-Z0-9_]+", target.id)
                    and not _is_framework_contract(target.id)
                ):
                    names[target.id] += 1
    return names


def _token_counts(corpus: str) -> Counter:
    return Counter(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", corpus))


def _find_dead(assignments: Counter, tokens: Counter) -> list[str]:
    """A key is dead when its total token count equals its assignment
    count — every occurrence in the corpus IS an assignment site."""
    return sorted(name for name, a in assignments.items() if tokens.get(name, 0) <= a)


def _walk_the_real_tree() -> list[str]:
    corpus_parts: list[str] = []
    for root in CORPUS_ROOTS:
        for p in sorted(root.rglob("*.py")):
            corpus_parts.append(p.read_text(encoding="utf-8", errors="replace"))
    tokens = _token_counts("\n".join(corpus_parts))

    assignments: Counter = Counter()
    for module_path in _settings_modules():
        assignments.update(_collect_assignments(module_path))
    return _find_dead(assignments, tokens)


def test_no_dead_settings_keys_in_the_settings_seam() -> None:
    """No non-contract settings key may be zero-referenced across the
    tree — dead configuration presenting as behavior."""
    offenders = _walk_the_real_tree()
    assert not offenders, (
        "Dead settings keys found (module-level assignments with zero "
        "readers anywhere in the tree — configuration presenting as "
        f"behavior, the P70 register): {offenders}. Either wire the key "
        "to a real consumer or delete it; the P70 disposition is Delete."
    )


@pytest.mark.parametrize(
    "sanctioned_shape",
    [
        # a custom key read by a consumer elsewhere in the corpus
        (
            {"SYNTH_TIME_BUDGET": 1},
            {"SYNTH_TIME_BUDGET": 4},
        ),
        # an in-file composition (the *_APPS shape): the key feeds
        # another setting — alive
        (
            {"SYNTH_APP_SET": 1},
            {"SYNTH_APP_SET": 2},
        ),
        # the ``if KEY:`` wiring shape (a conditional integration): the
        # guard itself is a read — alive
        (
            {"SYNTH_HOOK_DSN": 1},
            {"SYNTH_HOOK_DSN": 5},
        ),
        # the same key assigned in two settings modules, referenced once
        (
            {"SYNTH_DUAL_MODE": 2},
            {"SYNTH_DUAL_MODE": 3},
        ),
        # a comment-only extra mention still counts (the conservative
        # token count — the gate never false-flags)
        (
            {"SYNTH_COMMENT_CASE": 1},
            {"SYNTH_COMMENT_CASE": 2},
        ),
    ],
)
def test_the_gate_tolerates_referenced_shapes(sanctioned_shape) -> None:
    assignments, tokens = sanctioned_shape
    assert _find_dead(Counter(assignments), Counter(tokens)) == []


@pytest.mark.parametrize(
    "dead_shape",
    [
        # the P70 finding shape: one assignment, only the assignment token
        # (synthetic names ONLY: the gate's own corpus is part of the
        # reference walk, so a self-test naming a REAL dead key would
        # mask exactly the key it stands for — the self-contamination
        # lesson)
        ({"SYNTH_DEAD_FLAG": 1}, {"SYNTH_DEAD_FLAG": 1}),
        # the same dead key assigned in every settings module
        ({"SYNTH_DEAD_EVERYWHERE": 4}, {"SYNTH_DEAD_EVERYWHERE": 4}),
        # a key with not even a token (impossible in-tree, but pinned)
        ({"never_anywhere_setting": 1}, {}),
    ],
)
def test_the_gate_flags_the_dead_shapes(dead_shape) -> None:
    assignments, tokens = dead_shape
    assert _find_dead(Counter(assignments), Counter(tokens)) != []


def test_the_collect_walk_skips_framework_contract_keys() -> None:
    """The Django core contract, the library prefixes and the ENV_* shapes
    are never candidates — they are consumed BY NAME by the framework or
    the environment, not by tree references; only the custom keys walk."""
    source = (
        "SYNTH_CUSTOM_DEPTH = 4\n"  # custom — collected
        "CORS_SYNTH_FAMILY = []\n"  # library prefix — skipped
        "CELERY_SYNTH_KNOB = True\n"  # library prefix — skipped
        "RATELIMIT_SYNTH_LIMIT = 10\n"  # library prefix — skipped
        "REST_FRAMEWORK = {}\n"  # library exact — skipped
        "DEBUG = True\n"  # Django core — skipped
        "ENV_SYNTH_VALUE = 1\n"  # ENV_ shape — skipped
    )
    import tempfile

    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as fh:
        fh.write(source)
        path = Path(fh.name)
    try:
        assert dict(_collect_assignments(path)) == {"SYNTH_CUSTOM_DEPTH": 1}
    finally:
        path.unlink()
