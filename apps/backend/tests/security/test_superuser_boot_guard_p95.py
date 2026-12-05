"""P95 — the superuser runtime-role boot guard (audit A05's code half).

The 2026-12-05 independent audit (finding A05, High) verified that no
production guard rejects a superuser runtime DB role: the documented/
default container, dev and test stacks run the application as a
PostgreSQL superuser, for whom FORCE RLS is inert — every tenant
boundary rests on application code alone.

The fix (T5): ``config/settings/production.py`` registers a Django
system check that connects and reads ``rolsuper OR rolbypassrls`` for
the CURRENT role and reports an error when either is set — the compose
container's own ``python manage.py check`` (the pre-runserver gate)
fails the boot. The SECRET_KEY gate (H-06) is the precedent: fail fast
on a deployment shape the platform's security model cannot honor.
"""

import sys
from contextlib import contextmanager

STRONG_KEY = "a" * 64


def _import_production(monkeypatch):
    for mod in list(sys.modules):
        if mod.startswith("config.settings"):
            del sys.modules[mod]
    monkeypatch.setenv("SECRET_KEY", STRONG_KEY)
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")
    import config.settings.production as production

    return production


class _FakeCursor:
    def __init__(self, connection, privileged: bool):
        self._connection = connection
        self._privileged = privileged

    def execute(self, sql, params=None):  # noqa: ARG002 — the contract
        self._connection.captured_sql = sql

    def fetchone(self):
        return (self._privileged,)


class _FakeConnection:
    def __init__(self, privileged: bool):
        self._privileged = privileged
        self.captured_sql = ""

    @contextmanager
    def cursor(self):
        yield _FakeCursor(self, self._privileged)


class TestSuperuserBootGuardP95:
    def test_guard_exists_and_is_registered(self, monkeypatch):
        from django.core.checks.registry import registry

        production = _import_production(monkeypatch)
        check = getattr(production, "check_runtime_db_role", None)
        assert check is not None, (
            "production.py must define check_runtime_db_role (the A05 "
            "superuser boot guard)"
        )
        assert check in set(registry.registered_checks), (
            "the guard must be a registered Django system check (it must "
            "run on `manage.py check` — the compose container's own "
            "pre-runserver gate)"
        )

    def test_guard_errors_on_superuser_role(self, monkeypatch):
        import django.db

        production = _import_production(monkeypatch)
        monkeypatch.setattr(
            django.db, "connection", _FakeConnection(privileged=True)
        )
        errors = production.check_runtime_db_role(app_configs=None)
        assert errors, "the guard must report an error for a superuser role"
        assert errors[0].id.startswith("ledgersg."), (
            "the error must carry the project's check id namespace"
        )
        assert "superuser" in errors[0].msg.lower()

    def test_guard_errors_on_bypassrls_role(self, monkeypatch):
        import django.db

        production = _import_production(monkeypatch)
        monkeypatch.setattr(
            django.db, "connection", _FakeConnection(privileged=True)
        )
        errors = production.check_runtime_db_role(app_configs=None)
        assert errors, "the guard must also fire for BYPASSRLS roles"

    def test_guard_passes_for_the_app_role(self, monkeypatch):
        import django.db

        production = _import_production(monkeypatch)
        monkeypatch.setattr(
            django.db, "connection", _FakeConnection(privileged=False)
        )
        errors = production.check_runtime_db_role(app_configs=None)
        assert errors == [], (
            "the guard must pass for the least-privilege app role "
            "(ledgersg_app — the documented serving shape)"
        )


def test_guard_sql_reads_the_role_privilege_flags(monkeypatch):
    """The guard's SQL must read rolsuper OR rolbypassrls for
    current_user — the two privilege flags that disable FORCE RLS."""
    production = _import_production(monkeypatch)
    import django.db

    fake = _FakeConnection(privileged=False)
    monkeypatch.setattr(django.db, "connection", fake)
    production.check_runtime_db_role(app_configs=None)
    sql = fake.captured_sql
    assert "rolsuper" in sql and "rolbypassrls" in sql and "current_user" in sql, (
        f"the guard must query rolsuper/rolbypassrls for current_user — got {sql!r}"
    )
