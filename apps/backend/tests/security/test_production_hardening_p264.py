"""P264 Wave A — the production hardening family (the PR-2/PR-3
validated F-1 + F-2 + the E101 boot check).

The three seams this module pins:

- A1 (F-1): the production API profile is JSON-ONLY — the base
  settings' ``BrowsableAPIRenderer`` (an HTML/template surface
  selected by ``Accept: text/html``) never ships to production. The
  test loads the PRODUCTION SETTINGS MODULE and asserts the resolved
  renderer list (PR-2's own doctrine: "load the settings module, not
  the string list — a renderer override that is shadowed by a later
  rebind would pass a string assertion and fail in production").

- A2 (F-2): the custom DB backend carries NO runtime DDL — the
  pre-P264 ``get_new_connection`` caught every exception, reconnected
  without the search_path, executed ``CREATE SCHEMA`` ×7 plus
  ``GRANT USAGE … TO PUBLIC``, and retried (PR-2's N-11: PostgreSQL
  silently ignores absent schemas in search_path — the fallback's
  stated premise was never a real failure mode; what the blanket
  except actually swallowed was credentials/network/connection-limit
  failures, misreported as "missing schemas" and retried with DDL
  that widened schema usage to PUBLIC). The AST walker catches any
  ``execute()`` call carrying DDL verbs or f-string SQL; the source
  scan catches the blanket swallow itself.

- A3 (E101): the fail-closed schema-presence boot check — the
  replacement for the deleted runtime CREATE-SCHEMA fallback. A
  deployment whose database is missing a domain schema answers a
  boot ERROR naming it (never a silently-recreated empty schema at
  request time); an unreachable database returns no finding (the
  E096 conservative precedent — the app's own connection fails the
  boot there).
"""

import ast
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import Any, cast

STRONG_KEY = "a" * 64

REQUIRED_SCHEMAS = (
    "core",
    "coa",
    "gst",
    "journal",
    "invoicing",
    "banking",
    "audit",
)


def _import_production(monkeypatch: Any) -> Any:
    for mod in list(sys.modules):
        if mod.startswith("config.settings"):
            del sys.modules[mod]
    monkeypatch.setenv("SECRET_KEY", STRONG_KEY)
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")
    import config.settings.production as production

    return production


class TestProductionRenderersP264:
    """A1 (F-1) — the browsable API never ships to production."""

    def test_production_renderers_are_json_only(self, monkeypatch: Any) -> None:
        production = _import_production(monkeypatch)
        renderers = production.REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"]
        assert (
            "rest_framework.renderers.BrowsableAPIRenderer" not in renderers
        ), "the Browsable API's HTML/template surface must not ride the production profile"
        assert renderers == [
            "common.renderers.DecimalSafeJSONRenderer",
        ], "the production API is JSON-only (DecimalSafeJSONRenderer)"

    def test_base_keeps_the_browsable_renderer_for_development(
        self, monkeypatch: Any
    ) -> None:
        """The dev posture is untouched: base still carries the browsable
        renderer for local development (the production rebind is the
        copy-on-write doctrine, never a base-settings removal)."""
        _import_production(monkeypatch)  # the import itself is the act (the settings re-evaluation)
        from config.settings import base

        renderers = cast(
            "list[str]", base.REST_FRAMEWORK["DEFAULT_RENDERER_CLASSES"]
        )
        assert "rest_framework.renderers.BrowsableAPIRenderer" in renderers


class _FakeCursor:
    def __init__(self, connection: Any, schemas: list[str]) -> None:
        self._connection = connection
        self._schemas = schemas
        self.captured_sql = ""

    def execute(self, sql: str, params: Any = None) -> None:  # noqa: ARG002 — the DB-API contract
        self.captured_sql = sql

    def fetchall(self) -> list[tuple[str]]:
        return [(name,) for name in self._schemas]


class _FakeConnection:
    def __init__(self, schemas: list[str]) -> None:
        self._schemas = schemas
        self.captured_sql = ""

    @contextmanager
    def cursor(self) -> Any:
        cursor = _FakeCursor(self, self._schemas)
        yield cursor
        self.captured_sql = cursor.captured_sql


class TestSchemaPresenceBootCheckP264:
    """A3 (E101) — the fail-closed replacement for the runtime DDL."""

    def test_check_exists_and_is_registered(self, monkeypatch: Any) -> None:
        production = _import_production(monkeypatch)
        check = getattr(production, "check_schema_presence", None)
        assert check is not None, (
            "production.py must define check_schema_presence (the E101 "
            "schema-presence boot check — the fail-closed replacement for "
            "the deleted runtime CREATE SCHEMA fallback)"
        )

    def test_missing_schema_fails_the_boot(self, monkeypatch: Any) -> None:
        production = _import_production(monkeypatch)
        check = production.check_schema_presence
        # every schema except 'audit' present → the boot error names audit
        fake = _FakeConnection([s for s in REQUIRED_SCHEMAS if s != "audit"])
        monkeypatch.setattr(
            "django.db.connections",
            {"default": fake},
        )
        errors = check(app_configs=None)
        assert len(errors) == 1
        assert errors[0].id == "ledgersg.E101"
        assert "audit" in errors[0].msg

    def test_all_schemas_present_boots_clean(self, monkeypatch: Any) -> None:
        production = _import_production(monkeypatch)
        check = production.check_schema_presence
        fake = _FakeConnection(list(REQUIRED_SCHEMAS))
        monkeypatch.setattr(
            "django.db.connections",
            {"default": fake},
        )
        assert check(app_configs=None) == []

    def test_unreachable_database_returns_no_finding(self, monkeypatch: Any) -> None:
        """The E096 conservative precedent: an unreachable/uninitialized
        database is the app's own connection failure, not this check's
        finding (the boot fails at the connection there)."""

        class _BrokenConnection:
            @contextmanager
            def cursor(self) -> Any:
                raise RuntimeError("connection refused")
                yield  # pragma: no cover — the raise is the contract

        production = _import_production(monkeypatch)
        check = production.check_schema_presence
        monkeypatch.setattr(
            "django.db.connections",
            {"default": _BrokenConnection()},
        )
        assert check(app_configs=None) == []


class TestBackendNoRuntimeDDL:
    """A2 (F-2) — the DB backend never executes DDL at request time."""

    DDL_VERBS = ("CREATE SCHEMA", "GRANT ", "ALTER ", "DROP ")

    def test_backend_executes_no_ddl(self) -> None:
        from common.db.backend import base

        tree = ast.parse(
            Path(base.__file__).read_text(encoding="utf-8"),
        )
        offenders: list[tuple[int, str]] = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            if not isinstance(node.func, ast.Attribute) or node.func.attr != "execute":
                continue
            for arg in node.args:
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    if any(v in arg.value.upper() for v in self.DDL_VERBS):
                        offenders.append((node.lineno, arg.value))
                elif isinstance(arg, ast.JoinedStr):
                    offenders.append((node.lineno, "<f-string SQL>"))
        assert offenders == [], f"runtime DDL in the DB backend: {offenders}"

    def test_connection_errors_are_not_swallowed(self) -> None:
        """The blanket except was the misreporting engine (a credential
        failure retried as DDL). The file must carry no bare
        ``except Exception`` after the fix."""
        from common.db.backend import base

        source = Path(base.__file__).read_text(encoding="utf-8")
        assert "except Exception" not in source, (
            "the DB backend must surface connection failures as connection "
            "failures — never a blanket swallow"
        )
