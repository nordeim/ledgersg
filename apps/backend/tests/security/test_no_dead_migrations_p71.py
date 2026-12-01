"""P71/SEC — the no-dead-migrations standing gate (the migration surface).

The P71 finding (proven live by the session's own reference sweep): the
tree's LAST migrations directory — ``common/migrations/`` — plus the
``pre_migrate`` signal handler wired in ``common/apps.py`` are the
scaffold-era schema-creation pretense. The repo's SQL-First posture
retired the migration machinery: the schema is the shipped
``database_schema.sql`` (loaded via psql per DEPLOYMENT.md §4 —
"never run migrations"; a migrate-run DB is itself documented as a
deviation), pytest runs under ``--no-migrations``, and ``makemigrations``
is prohibited. A migrations directory or a pre/post_migrate handler
under a LOCAL app is dead weight that PRESENTS as schema behavior while
the real mechanism lives elsewhere — the same dead-weight class the
P68/P69/P70 gates closed on the service, contract, symbol and settings
seams, plus a posture-inconsistent artifact if ever executed (the
register's own SQL carried ``GRANT USAGE ... TO PUBLIC`` grants the RLS
design never makes).

(The register's exact items are listed — by name, with line evidence —
in ``docs/REMEDIATION_PLAN_2026-12-01_P71.md`` §1 and the P71 report;
deliberately NOT repeated here: the gate's own corpus is part of the
reference walk, so naming a REAL dead item in this file's prose or
fixtures would mask exactly the item it stands for — the
self-contamination lesson, encoded here as it was in the
P68/P69/P70 gates' synthetic-only fixtures.)

The walk: collect every LOCAL app (the ``LOCAL_APPS`` list parsed from
``config/settings/base.py`` — third-party and Django apps are framework
guests, their trees are not ours to walk); then:

1. no LOCAL app may ship a ``migrations/`` directory (any file in it —
   a Django migration, a raw SQL note, or the package marker — is the
   retired machinery);
2. no app-config module under the LOCAL apps may register a
   ``pre_migrate`` or ``post_migrate`` signal handler (the events never
   fire — the handlers are dead wiring by posture).

The walk is deliberately CONSERVATIVE (an app is flagged ONLY on a
directory that exists or a signal name that parses; the gate can never
false-flag a live app; a masked violation is a false negative, not a
false positive).

RED on the base tree: the register. GREEN: 0.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[2]

# The signal names the retired migration machinery could ever fire —
# a registration of either under a LOCAL app's config is dead wiring.
MIGRATION_SIGNALS = ("pre_migrate", "post_migrate")


def _local_apps_from_source(source: str) -> list[str]:
    """Parse a ``LOCAL_APPS = [...]`` assignment (AST — no Django
    bootstrap: the gate stays a pure file walk like the P68/P69/P70
    gates)."""
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            getattr(t, "id", None) == "LOCAL_APPS" for t in node.targets
        ):
            elts = getattr(node.value, "elts", [])
            return [
                e.value for e in elts
                if isinstance(e, ast.Constant) and isinstance(e.value, str)
            ]
    return []


def _local_apps() -> list[str]:
    base = (BACKEND_ROOT / "config" / "settings" / "base.py").read_text(
        encoding="utf-8", errors="replace"
    )
    return _local_apps_from_source(base)


def _app_module_root(app: str, backend_root: Path = BACKEND_ROOT) -> Path:
    """The local app's package directory (``common`` -> common/; an
    ``apps.x`` -> apps/x/)."""
    return backend_root / Path(*app.split("."))


def _migrations_dirs(backend_root: Path = BACKEND_ROOT,
                     apps: list[str] | None = None) -> list[str]:
    """LOCAL apps that ship a migrations/ directory (any contents)."""
    apps = apps if apps is not None else _local_apps()
    return sorted(
        app for app in apps
        if (_app_module_root(app, backend_root) / "migrations").is_dir()
    )


def _signals_in_source(source: str, app: str) -> list[str]:
    """The migration-signal wiring inside one app-config source."""
    return [f"{app}:{sig}" for sig in MIGRATION_SIGNALS if sig in source]


def _migration_signal_wiring(backend_root: Path = BACKEND_ROOT,
                              apps: list[str] | None = None) -> list[str]:
    """LOCAL apps whose app-config module registers a pre/post_migrate
    signal handler (the import or the .connect wiring naming either)."""
    apps = apps if apps is not None else _local_apps()
    wired: list[str] = []
    for app in apps:
        cfg = _app_module_root(app, backend_root) / "apps.py"
        if not cfg.is_file():
            continue
        src = cfg.read_text(encoding="utf-8", errors="replace")
        wired.extend(_signals_in_source(src, app))
    return sorted(set(wired))


def test_no_local_app_ships_a_migrations_directory() -> None:
    """No LOCAL app may ship a migrations/ directory — the SQL-First
    posture retired the migration machinery (the schema is the shipped
    database_schema.sql; pytest runs --no-migrations)."""
    offenders = _migrations_dirs()
    assert not offenders, (
        "LOCAL apps shipping a migrations/ directory found (the retired "
        "migration machinery — never executed by any documented flow, "
        f"the P71 register): {offenders}. The schema is "
        "apps/backend/database_schema.sql; the P71 disposition is Delete."
    )


def test_no_local_app_registers_a_migration_signal_handler() -> None:
    """No LOCAL app-config may register a pre/post_migrate handler — the
    events never fire under the documented flows (migrations are never
    run); the wiring is dead and its handlers historically carried
    posture-inconsistent grants."""
    offenders = _migration_signal_wiring()
    assert not offenders, (
        "Migration signal wiring found under LOCAL app configs (the "
        "pre/post_migrate events never fire — the wiring is dead, the "
        f"P71 register): {offenders}. The P71 disposition is Delete."
    )


@pytest.mark.parametrize(
    "source,expected",
    [
        # a plain LOCAL_APPS list
        ('LOCAL_APPS = ["SYNTH_A", "SYNTH_B"]', ["SYNTH_A", "SYNTH_B"]),
        # dotted names keep their dots
        ('LOCAL_APPS = ["apps.SYNTH_D"]', ["apps.SYNTH_D"]),
        # a non-string element is skipped; the list still parses
        ('LOCAL_APPS = ["SYNTH_C", 1]', ["SYNTH_C"]),
        # no LOCAL_APPS assignment — empty walk
        ("OTHER_APPS = []", []),
    ],
)
def test_the_apps_parse(source: str, expected: list[str]) -> None:
    assert _local_apps_from_source(source) == expected


@pytest.mark.parametrize(
    "app,ships_dir,expected_flag",
    [
        # a local app without a migrations dir — not flagged (the norm)
        ("SYNTH_APP_PLAIN", False, False),
        # a local app WITH one — flagged (the P71 finding shape)
        ("SYNTH_APP_DEAD", True, True),
        # the dotted form resolves the same way
        ("apps.SYNTH_DOTTED_DEAD", True, True),
    ],
)
def test_the_dir_walk_flags_only_apps_that_ship_one(
    app: str, ships_dir: bool, expected_flag: bool, tmp_path: Path
) -> None:
    """The dir walk resolves an app's package root (dotted or plain)
    and flags exactly the apps that ship a migrations/ directory.
    Synthetic app names ONLY (the self-contamination lesson)."""
    pkg = tmp_path / Path(*app.split("."))
    pkg.mkdir(parents=True)
    if ships_dir:
        (pkg / "migrations").mkdir()
    apps = [app]
    assert bool(_migrations_dirs(tmp_path, apps)) == expected_flag


@pytest.mark.parametrize(
    "source,expected",
    [
        # no signal wiring — tolerated
        ("class C:\n    pass\n", []),
        # unrelated signal wiring — tolerated (not the migration pair)
        ("class C:\n    def ready(self):\n        x.connect(f)\n", []),
        # a pre_migrate registration — flagged (the P71 shape)
        (
            "class C:\n    def ready(self):\n        pre_migrate.connect(f)\n",
            ["SYNTH_CFG_APP:pre_migrate"],
        ),
        # a post_migrate registration — flagged
        (
            "class C:\n    def ready(self):\n        post_migrate.connect(f)\n",
            ["SYNTH_CFG_APP:post_migrate"],
        ),
    ],
)
def test_the_signal_walk_flags_only_the_migration_pair(
    source: str, expected: list[str]
) -> None:
    """The signal walk flags exactly pre_migrate/post_migrate wiring in
    an app-config source (synthetic names only)."""
    assert _signals_in_source(source, "SYNTH_CFG_APP") == expected
