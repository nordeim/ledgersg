"""P266 — the E112 object-set boot proof (the census drift gate).

E101 (P264) proves the seven schemas EXIST at boot; E111 (P244) proves
the schema-rung LEDGER matches the tree's schema file. NEITHER proves
the object SET: a manually-dropped table or policy answers silent at
boot today — the rung ledger's version string stays honest while the
objects behind it drift.

The check (`ledgersg.E112`, WARNING-level per the registered design):
count ``information_schema.tables`` over the E101 schema set and
``pg_policies`` against the tree's census (48/157 at P265 — the census
constants re-pin in-step on every census-moving rung, the corpus
convention). A drifted count answers a warning naming the drift and
the apply-path remedy (the E111 held-volume hint idiom — a dropped
object is a drifted volume, never a boot error; the operator decides).

An unreachable/uninitialized database answers SILENT (the E096
conservative precedent — the connection failure is the app's own boot
failure, not this check's finding).
"""

from __future__ import annotations

import re
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

BACKEND_ROOT = Path(__file__).resolve().parents[2]

# the census the P265 tree carries (48 tables / 157 policies over the
# E101 schema set — the same constants the check pins)
EXPECTED_TABLES = 48
EXPECTED_POLICIES = 157


class _CensusCursor:
    """Answers the two count probes with the configured pair."""

    def __init__(self, tables: int, policies: int) -> None:
        self._tables = tables
        self._policies = policies
        self.captured: list[str] = []

    def execute(self, sql: str, params: Any = None) -> None:  # noqa: ARG002
        self.captured.append(sql)
        if "pg_policies" in sql:
            self._result: list[tuple[int]] = [(self._policies,)]
        elif "information_schema.tables" in sql:
            # the census probe (the P213 filter convention rides it)
            assert "NOT LIKE 'auth_%'" in sql, (
                "the table probe must carry the P213 census filter "
                "(Django's own tables are not domain objects)"
            )
            self._result = [(self._tables,)]
        else:
            raise AssertionError(f"unexpected probe: {sql}")

    def fetchall(self) -> list[tuple[int]]:
        return self._result


class _CensusConnection:
    def __init__(self, tables: int, policies: int) -> None:
        self._tables = tables
        self._policies = policies

    @contextmanager
    def cursor(self) -> Any:
        yield _CensusCursor(self._tables, self._policies)


class _BrokenConnection:
    @contextmanager
    def cursor(self) -> Any:
        raise RuntimeError("connection refused")
        yield  # pragma: no cover — the raise is the contract


def _check() -> Any:
    """Import base settings lazily (the module-level import order of
    Django settings makes a direct import fragile under collection)."""
    from config.settings import base

    return base.check_schema_object_set


class TestTheObjectSetBootCheckP266:
    def test_the_check_exists_and_is_registered(self) -> None:
        check = _check()
        assert callable(check), (
            "config/settings/base.py must define check_schema_object_set "
            "(the E112 object-set boot proof — the P265 register's E111 "
            "family extension)"
        )
        source = (BACKEND_ROOT / "config" / "settings" / "base.py").read_text()
        assert 'id="ledgersg.E112"' in source, "the check must register as ledgersg.E112"
        # the P243 checks registry (the family's registration seam)
        assert re.search(
            r"@_p243_checks\.register\(\"compatibility\"\)\s*\ndef check_schema_object_set",
            source,
        ), "the check must ride the P243 checks registry like its siblings"

    def test_a_drifted_table_count_answers_the_warning(self, monkeypatch: Any) -> None:
        check = _check()
        fake = _CensusConnection(EXPECTED_TABLES - 1, EXPECTED_POLICIES)
        monkeypatch.setattr("django.db.connections", {"default": fake})
        findings = check(app_configs=None)
        assert len(findings) == 1
        assert findings[0].id == "ledgersg.E112"
        assert "table" in findings[0].msg.lower()
        assert str(EXPECTED_TABLES) in findings[0].msg
        assert str(EXPECTED_TABLES - 1) in findings[0].msg

    def test_a_drifted_policy_count_answers_the_warning(self, monkeypatch: Any) -> None:
        check = _check()
        fake = _CensusConnection(EXPECTED_TABLES, EXPECTED_POLICIES - 1)
        monkeypatch.setattr("django.db.connections", {"default": fake})
        findings = check(app_configs=None)
        assert len(findings) == 1
        assert findings[0].id == "ledgersg.E112"
        assert "polic" in findings[0].msg.lower()

    def test_the_aligned_census_boots_silent(self, monkeypatch: Any) -> None:
        check = _check()
        fake = _CensusConnection(EXPECTED_TABLES, EXPECTED_POLICIES)
        monkeypatch.setattr("django.db.connections", {"default": fake})
        assert check(app_configs=None) == []

    def test_an_unreachable_database_answers_silent(self, monkeypatch: Any) -> None:
        """The E096 conservative precedent: the connection failure is
        the app's own boot failure, not this check's finding."""
        check = _check()
        monkeypatch.setattr("django.db.connections", {"default": _BrokenConnection()})
        assert check(app_configs=None) == []

    def test_the_warning_carries_the_apply_path_hint(self, monkeypatch: Any) -> None:
        """The E111 held-volume idiom: the remedy is named — the drift
        names the schema file reload / the rung apply path."""
        check = _check()
        fake = _CensusConnection(EXPECTED_TABLES - 1, EXPECTED_POLICIES)
        monkeypatch.setattr("django.db.connections", {"default": fake})
        findings = check(app_configs=None)
        assert findings[0].hint, "the warning must carry the apply-path hint"
        assert "database_schema.sql" in findings[0].hint

    def test_the_id_is_not_taken_elsewhere(self) -> None:
        """E112 joins the checks family as its next id — nothing else
        in the tree claims it."""
        import subprocess

        out = subprocess.run(
            ["rg", "-l", r"ledgersg\.E112", "config", "apps", "common"],
            cwd=BACKEND_ROOT,
            capture_output=True,
            text=True,
        ).stdout.split()
        assert out == ["config/settings/base.py"], (
            f"E112 must be exactly the object-set check — found in: {out}"
        )


@pytest.mark.django_db
class TestTheObjectSetBootCheckLiveP266:
    def test_the_dev_database_answers_silent_at_the_pinned_census(self) -> None:
        """The live proof: the standing dev database (the §0-fresh
        substrate) carries the exact census the tree pins."""
        from django.db import connection

        with connection.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM information_schema.tables WHERE "
                "table_schema IN ('core','coa','gst','journal','invoicing',"
                "'banking','audit') AND table_name NOT LIKE 'django_%' "
                "AND table_name NOT LIKE 'auth_%' "
                "AND table_name NOT LIKE 'token_blacklist_%'"
            )
            tables = cur.fetchall()[0][0]
            cur.execute("SELECT count(*) FROM pg_policies")
            policies = cur.fetchall()[0][0]
        assert tables == EXPECTED_TABLES, (
            f"the dev DB's table census drifted: {tables} != {EXPECTED_TABLES} "
            "(the test DB loads from the same schema file — a drift here "
            "means the census constants need the in-step re-pin)"
        )
        assert policies == EXPECTED_POLICIES
