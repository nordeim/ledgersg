"""P214 — the app-tier doc-truth gate (the backend README + the
TESTING guide + the web STARTUP_GUIDE/README pair).

The wave's head (the standing stale-live-figure sweep, re-run at the
P213 tree): the drift class P213's gate shut on the poster + the
Hostinger skill families was found this session on the app-level
operator docs — the FIRST docs a backend or frontend operator opens
inside each app directory:

- **F-A — ``apps/backend/README.md`` (six stale rows):** the
  prerequisites row read "Python 3.13+" (the pyproject pins
  ``>=3.12``); the Project Structure tree's schema row read
  "schema v1.2.4" (the header: v1.2.66); the Design Principles row
  read "130 columns" NUMERIC(19,4) (the live census: 61); the
  Testing block pointed at a nonexistent ``apps/core/tests/
  test_auth.py``; the Development Commands block listed ``make
  migrate`` as a runnable command (the target is the deliberate
  exit-1 SQL-First guard); and the API Endpoints table named
  ``GET /api/v1/{org_id}/invoices/`` (the route never resolves —
  the real list route is ``invoicing/documents/``).
- **F-B — ``apps/backend/TESTING.md`` (three stale rows):** the
  fixture block read "ledgersg_test" (the settings' canonical
  default is ``test_ledgersg_dev``); the same block read
  "Migrations are applied" (the suite runs ``--no-migrations`` —
  migrations are permanently disabled in this architecture); the
  tail read "Test Count: 51" (the manifest: 3751).
- **F-C — ``apps/web/STARTUP_GUIDE.md`` + ``apps/web/README.md``:**
  foreign absolute paths (``/home/project/Ledger-SG`` + ``/opt/
  venv``); the Static Export Mode instructed ``npm run build`` +
  ``npm run serve`` (neither script exists); the required-env
  block presented the reserved ENABLE_* flags as read variables;
  and the web README carried the create-next-app boilerplate.

This suite pins the app-tier doc family to the LIVE truth sources
(the pyproject pins, the schema header, the test-DB census, the URL
resolver, the Makefile, the settings' canonical DB name, the
package.json scripts, the manifest) — the P84 corpus-truth doctrine
extended to the app-level surfaces the finite pinned set never
covered. A future schema rung, dependency pin, route change, or
suite-count change without the matching doc edit then FAILS — the
drift class structurally pinned shut.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from django.db import connection
from django.urls import Resolver404, resolve

pytestmark = pytest.mark.django_db

REPO = Path(__file__).resolve().parents[4]
BACKEND_README = REPO / "apps" / "backend" / "README.md"
TESTING_GUIDE = REPO / "apps" / "backend" / "TESTING.md"
STARTUP_GUIDE = REPO / "apps" / "web" / "STARTUP_GUIDE.md"
WEB_README = REPO / "apps" / "web" / "README.md"
SCHEMA_FILE = REPO / "apps" / "backend" / "database_schema.sql"
PYPROJECT = REPO / "apps" / "backend" / "pyproject.toml"
MAKEFILE = REPO / "apps" / "backend" / "Makefile"
SETTINGS_TESTING = REPO / "apps" / "backend" / "config" / "settings" / "testing.py"
WEB_PACKAGE = REPO / "apps" / "web" / "package.json"
MANIFEST = REPO / "scripts" / "status_manifest.json"

ZERO_UUID = "00000000-0000-0000-0000-000000000000"


def _manifest() -> dict[str, int]:
    """The manifest's integer numbers, typed (the p213 idiom — read
    the JSON directly, no cross-tree import, the mypy pin holds)."""
    raw: dict[str, object] = json.loads(MANIFEST.read_text())
    return {k: v for k, v in raw.items() if isinstance(v, int)}


def _schema_version() -> str:
    text = SCHEMA_FILE.read_text()
    match = re.search(r"Version:\s+(\d+\.\d+\.\d+)", text)
    assert match is not None, "the schema file's VERSION header is unparseable"
    return match.group(1)


def _python_floor() -> str:
    """The pyproject's requires-python floor (e.g. 3.12 for >=3.12)."""
    text = PYPROJECT.read_text()
    match = re.search(r'requires-python\s*=\s*">=(\d+\.\d+)"', text)
    assert match is not None, "the pyproject's requires-python pin is unparseable"
    return match.group(1)


def _numeric_census() -> int:
    """The live NUMERIC(19,4) column census (the p198 idiom — the
    test DB is the canonical shape the schema load produces)."""
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT count(*) FROM information_schema.columns "
            "WHERE data_type = 'numeric' "
            "AND numeric_precision = 19 AND numeric_scale = 4 "
            "AND table_schema NOT IN ('pg_catalog', 'information_schema')"
        )
        return int(cursor.fetchone()[0])


def _makefile_targets() -> set[str]:
    text = MAKEFILE.read_text()
    return set(re.findall(r"^([a-zA-Z][\w:-]*):", text, re.MULTILINE))


def _npm_scripts() -> set[str]:
    raw: dict[str, object] = json.loads(WEB_PACKAGE.read_text())
    scripts = raw.get("scripts")
    assert isinstance(scripts, dict)
    return {k for k in scripts if isinstance(k, str)}


def _canonical_test_db() -> str:
    """The settings' canonical test-DB default (test_ledgersg_dev —
    the name the testing settings read from the environment)."""
    text = SETTINGS_TESTING.read_text()
    match = re.search(
        r"os\.environ\.get\(\"DB_NAME\",\s*\"([\w]+)\"\)", text
    )
    assert match is not None, (
        "the testing settings' DB_NAME default row is unparseable"
    )
    return match.group(1)


class TestTheBackendReadme:
    """F-A — the six stale rows on the backend's operator front door."""

    def test_the_python_floor_row_matches_the_pyproject(self) -> None:
        """The prerequisites floor == the pyproject's requires-python.

        RED at the P213 tree: the row read "Python 3.13+" while the
        pyproject pins >=3.12 (the corpus-pinned README and
        DEPLOYMENT both say 3.12+; the live venv runs 3.12.16).
        """
        expected = _python_floor()
        text = BACKEND_README.read_text()
        row = re.search(r"-\s*Python\s+(\d+\.\d+)\+", text)
        assert row is not None, "the README's Python floor row is missing"
        assert row.group(1) == expected, (
            f"the README's Python floor row reads {row.group(1)}+ — the "
            f"pyproject pins >={expected} (update the row with the pin, "
            "in the same commit)"
        )

    def test_the_schema_version_row_matches_the_header(self) -> None:
        """The Project Structure tree's schema row == the schema header.

        RED at the P213 tree: the row read "schema v1.2.4" while the
        header read v1.2.66 — sixty-plus rungs stale.
        """
        expected = _schema_version()
        text = BACKEND_README.read_text()
        row = re.search(r"PostgreSQL schema v(\d+\.\d+\.\d+)", text)
        assert row is not None, (
            "the README's schema-version row (the 'PostgreSQL schema "
            "vX.Y.Z' anchor) is missing"
        )
        assert row.group(1) == expected, (
            f"the README's schema-version row reads {row.group(1)} — "
            f"the schema header says {expected} (update the row with "
            "the rung, in the same commit)"
        )

    def test_the_numeric_column_claim_matches_the_live_db(self) -> None:
        """The Design Principles column claim == the live census.

        RED at the P213 tree: the row read "(130 columns across the
        schema)" while the live census read 61.
        """
        expected = _numeric_census()
        text = BACKEND_README.read_text()
        row = re.search(
            r"NUMERIC\(19,4\)[^\n]*?\((\d+) columns across the schema", text
        )
        assert row is not None, (
            "the README's NUMERIC(19,4) column-count row is missing"
        )
        assert int(row.group(1)) == expected, (
            f"the README's column-count row reads {row.group(1)} — the "
            f"live DB census says {expected} (the DB-derived figure; "
            "update the row with the schema rung, in the same commit)"
        )

    def test_the_pytest_example_paths_exist(self) -> None:
        """Every pytest example path in the README exists in the tree.

        RED at the P213 tree: the Testing block read "pytest
        apps/core/tests/test_auth.py" — the path does not exist
        (the real layout is tests/).
        """
        text = BACKEND_README.read_text()
        mentioned = re.findall(r"pytest ([\w./]+\.py)", text)
        assert mentioned, "the README carries no pytest example paths"
        backend_root = REPO / "apps" / "backend"
        dead = [p for p in mentioned if not (backend_root / p).is_file()]
        assert not dead, (
            f"the README's pytest example paths do not exist: {dead} — "
            "the real layout is tests/<family>/ (re-aim the examples at "
            "real files, in the same commit)"
        )

    def test_the_make_commands_exist_and_the_guard_is_not_runnable(self) -> None:
        """Every make command exists; the migrate guard is not a command.

        RED at the P213 tree: the Development Commands block listed
        "make migrate" as a runnable command — the target is the
        deliberate exit-1 SQL-First guard (a fresh host following the
        README hits an error by design).
        """
        text = BACKEND_README.read_text()
        block = re.search(
            r"## Development Commands\n+```bash\n(.*?)```", text, re.DOTALL
        )
        assert block is not None, "the README's Development Commands block is missing"
        # command rows only — the block's own comments (the guard note)
        # legitimately name `make migrate` without instructing it
        commands = re.findall(r"^make ([\w-]+)", block.group(1), re.MULTILINE)
        assert commands, "the Development Commands block carries no make rows"
        targets = _makefile_targets()
        missing = [c for c in commands if c not in targets]
        assert not missing, (
            f"the README's make commands do not exist in the Makefile: "
            f"{missing} (the backend-local targets live in "
            "apps/backend/Makefile — re-aim the rows, in the same commit)"
        )
        guards = [c for c in commands if c in ("migrate", "migrations")]
        assert not guards, (
            "the README's Development Commands block lists the "
            f"{guards} guard(s) as runnable commands — migrations are "
            "permanently disabled (SQL-First; make migrate exits 1 by "
            "design); present the guard as a guard, never a command"
        )

    def test_the_endpoint_rows_resolve_in_the_url_config(self) -> None:
        """Every endpoints-table row resolves in the live URL config.

        RED at the P213 tree: the table read
        "GET /api/v1/{org_id}/invoices/" — the route never resolves
        (the real list route is invoicing/documents/).
        """
        text = BACKEND_README.read_text()
        table = re.search(r"## API Endpoints.*?```", text, re.DOTALL)
        assert table is not None, "the README's API Endpoints section is missing"
        paths = re.findall(r"`(GET|POST|PUT|PATCH|DELETE) (/[^`]+)`", text)
        assert paths, "the endpoints table carries no route rows"
        unresolved: list[str] = []
        for _method, route in paths:
            concrete = route.replace("{org_id}", ZERO_UUID)
            try:
                resolve(concrete)
            except Resolver404:
                unresolved.append(route)
        assert not unresolved, (
            f"the README's endpoint rows never resolve in the URL "
            f"config: {unresolved} — the live routes live in "
            "config/urls.py + the apps' urls/ modules (re-aim the rows "
            "at real routes, in the same commit)"
        )


class TestTheTestingGuide:
    """F-B — the three stale rows on the testing guide."""

    def test_the_db_name_row_matches_the_settings_default(self) -> None:
        """The guide's test-DB name == the settings' canonical default.

        RED at the P213 tree: the guide read "ledgersg_test" while
        the settings' env-only default is test_ledgersg_dev.
        """
        expected = _canonical_test_db()
        text = TESTING_GUIDE.read_text()
        row = re.search(r"Test database exists \(`([\w]+)`", text)
        assert row is not None, (
            "the guide's test-database row (the 'Test database exists' "
            "anchor) is missing"
        )
        assert row.group(1) == expected, (
            f"the guide's test-database row reads {row.group(1)} — the "
            f"settings' canonical default is {expected} (DB_NAME is "
            "read from the environment only; update the row, in the "
            "same commit)"
        )

    def test_the_guide_carries_the_no_migrations_doctrine(self) -> None:
        """The guide must not instruct 'migrations are applied'.

        RED at the P213 tree: the Fixture Failures block read
        "Migrations are applied" as a prerequisite — the suite runs
        --reuse-db --no-migrations; migrations are permanently
        disabled in this architecture (make migrate exits 1).
        """
        text = TESTING_GUIDE.read_text()
        assert "Migrations are applied" not in text, (
            "the guide's fixture block instructs 'Migrations are "
            "applied' — the suite runs --reuse-db --no-migrations and "
            "migrations are permanently disabled (SQL-First; the "
            "schema loads from database_schema.sql); the prerequisite "
            "is the loaded schema, never applied migrations"
        )
        assert "--no-migrations" in text, (
            "the guide must carry the --no-migrations doctrine (the "
            "pytest.ini addopts own it; the guide documents the same "
            "contract)"
        )

    def test_the_tail_count_matches_the_manifest(self) -> None:
        """The tail 'Test Count' row == the manifest's backend figure.

        RED at the P213 tree: the tail read "Test Count: 51" while
        the manifest read 3751 (the February-era block).
        """
        m = _manifest()
        text = TESTING_GUIDE.read_text()
        row = re.search(r"Test Count\*{0,2}:\s*(\d+)", text)
        assert row is not None, "the guide's tail Test Count row is missing"
        assert int(row.group(1)) == m["backend"], (
            f"the guide's tail Test Count reads {row.group(1)} — the "
            f"manifest says {m['backend']} (the count is manifest-"
            "pinned; bump it with the corpus, in the same commit)"
        )


class TestTheWebOperatorPair:
    """F-C — the STARTUP_GUIDE's stale rows + the web README's
    scaffold boilerplate."""

    def test_the_startup_guide_carries_no_foreign_absolute_paths(self) -> None:
        """No foreign absolute paths in the runbook.

        RED at the P213 tree: the guide read
        "cd /home/project/Ledger-SG/apps/backend" and
        "source /opt/venv/bin/activate" — no clone of this repo
        carries either path.
        """
        text = STARTUP_GUIDE.read_text()
        foreign = re.findall(r"/(?:home|opt)/[\w./-]+", text)
        assert not foreign, (
            f"the STARTUP_GUIDE carries foreign absolute paths: "
            f"{foreign} — the repo layout is apps/backend/.venv (write "
            "the runbook repo-relative, in the same commit)"
        )
        assert "apps/backend" in text and ".venv" in text, (
            "the guide must carry the repo layout (apps/backend + the "
            ".venv convention) once the foreign paths are corrected"
        )

    def test_the_startup_guide_npm_scripts_exist(self) -> None:
        """Every npm-run mention exists in the package.json scripts.

        RED at the P213 tree: the Static Export Mode instructed
        "npm run build" + "npm run serve" — neither script exists
        (the only production path is build:server).
        """
        text = STARTUP_GUIDE.read_text()
        mentioned = set(re.findall(r"npm run ([\w:-]+)", text))
        assert mentioned, "the guide carries no npm run rows"
        scripts = _npm_scripts()
        dead = sorted(mentioned - scripts)
        assert not dead, (
            f"the guide's npm run rows do not exist in package.json: "
            f"{dead} — the script set is the package.json's own "
            "(re-aim the runbook at real scripts, in the same commit)"
        )

    def test_the_startup_guide_env_block_is_live_truth(self) -> None:
        """The required-env block names only the LIVE pair.

        RED at the P213 tree: the block presented the three
        ENABLE_* flags as required feature flags — the .env.example
        marks them RESERVED — NOT read by the code (only
        NEXT_PUBLIC_API_URL + NEXT_OUTPUT_MODE are live).
        """
        text = STARTUP_GUIDE.read_text()
        block = re.search(
            r"### Required Environment Variables.*?```bash\n(.*?)```",
            text,
            re.DOTALL,
        )
        assert block is not None, (
            "the guide's required-environment block is missing"
        )
        body = block.group(1)
        reserved = [
            name
            for name in ("NEXT_PUBLIC_ENABLE_PEPPOL",
                         "NEXT_PUBLIC_ENABLE_GST_F5",
                         "NEXT_PUBLIC_ENABLE_BCRS")
            if re.search(rf"{name}=\w+", body)
        ]
        assert not reserved, (
            f"the guide's required-env block presents the reserved "
            f"flags {reserved} as live variables — the .env.example "
            "marks them RESERVED — NOT read by the code; only "
            "NEXT_PUBLIC_API_URL + NEXT_OUTPUT_MODE are live (mark "
            "the trio reserved, in the same commit)"
        )
        for live_name in ("NEXT_PUBLIC_API_URL", "NEXT_OUTPUT_MODE"):
            assert f"{live_name}=" in body, (
                f"the required-env block must carry the live variable "
                f"{live_name}"
            )

    def test_the_web_readme_is_project_truth_not_scaffold(self) -> None:
        """The web README carries the project truth, not the scaffold.

        RED at the P213 tree: the README was the untouched
        create-next-app boilerplate (the P73 dead-surface class's
        last scaffold artifact — no project truth, no command, no
        doc pointer).
        """
        text = WEB_README.read_text()
        assert "bootstrapped with create-next-app" not in text, (
            "the web README carries the create-next-app boilerplate — "
            "a dead scaffold surface; carry the project truth (the "
            "app's purpose + the live-docs pointers + the canonical "
            "commands), in the same commit"
        )
        assert "DEPLOYMENT.md" in text, (
            "the web README must point at the live docs "
            "(docs/DEPLOYMENT.md — the deployment guide) once the "
            "boilerplate is replaced"
        )
