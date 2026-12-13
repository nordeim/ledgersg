"""P132 / audit-2 M-06: the AP-secret rotation runbook + the boot
fail-closed check (RED-first).

The audit's finding: "Storecove AP secret envelope: rotation/scope
runbook thin … rotation procedure, per-env separation, and missing-key
boot behaviour not evidenced in surfaces read … Impact: painful
rotation under pressure; confusing boot failure. Fix:
key-gen/rotation/dual-read runbook + boot fail-closed check + startup
test."

The contract this file pins:
- **the dual-read rotation window** — ``AP_ENCRYPTION_KEY_PREVIOUS``
  (decrypt-only): a token sealed under the OLD key keeps
  transmitting during the rotation window; ``seal`` always uses the
  PRIMARY (new writes rotate forward); both-stale raises the typed
  ``ap_credential_undecryptable`` (never hand back garbage);
- **the boot fail-closed check** — ``check_ap_encryption_key``
  (``@checks.register("database")``, the E095/E096 convention — the
  compose container's own pre-runserver gate): an invalid key, a
  sealed-rows-but-no-key deployment, or a rotation-drift row fails
  the boot (``ledgersg.E097``) — the confusing-first-transmission
  failure the audit named, now fail-fast;
- **the env template** — both knobs documented in
  ``apps/backend/.env.example`` (the sweep gate's contract);
- **the runbook** — DEPLOYMENT §12.6 carries the rotation procedure
  (the P117 doc-truth pin convention).
"""

from __future__ import annotations

import sys
from contextlib import contextmanager
from pathlib import Path

import pytest
from django.core.exceptions import ImproperlyConfigured  # noqa: F401 — the import-time gates
from django.test import override_settings

from common.ap_crypto import seal, unseal
from common.exceptions import ValidationError as AppValidationError

REPO_ROOT = Path(__file__).resolve().parents[4]
TEMPLATE = REPO_ROOT / "apps" / "backend" / ".env.example"
DEPLOYMENT = REPO_ROOT / "docs" / "DEPLOYMENT.md"


def _import_production(monkeypatch):
    strong_key = "a" * 64
    for mod in list(sys.modules):
        if mod.startswith("config.settings"):
            del sys.modules[mod]
    monkeypatch.setenv("SECRET_KEY", strong_key)
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")
    import config.settings.production as production  # noqa: F401

    return production


def _fresh_key() -> str:
    from cryptography.fernet import Fernet

    return Fernet.generate_key().decode()


class _FakeCursor:
    def __init__(self, connection, rows):
        self._connection = connection
        self._rows = rows
        self.captured_sql = ""

    def execute(self, sql, params=None):  # noqa: ARG002 — the contract
        self._connection.captured_sql = sql

    def fetchall(self):
        return self._rows


class _FakeConnection:
    def __init__(self, rows):
        self.rows = rows
        self.captured_sql = ""

    @contextmanager
    def cursor(self):
        yield _FakeCursor(self, self.rows)


# ---------------------------------------------------------------------------
# 1. the dual-read rotation window — the ap_crypto seam
# ---------------------------------------------------------------------------


class TestDualReadRotation:
    def test_the_previous_key_unseals_the_old_token(self) -> None:
        """THE audit row: a rotation must not brick the sealed rows —
        the old-key token keeps transmitting under the KEY/PREVIOUS
        pair (the dual-read window)."""
        old_key, new_key = _fresh_key(), _fresh_key()
        with override_settings(
            AP_ENCRYPTION_KEY=old_key, AP_ENCRYPTION_KEY_PREVIOUS=""
        ):
            token = seal("storecove-secret")
        with override_settings(
            AP_ENCRYPTION_KEY=new_key, AP_ENCRYPTION_KEY_PREVIOUS=old_key
        ):
            assert unseal(token) == "storecove-secret", (
                "the dual-read window: the old token must decrypt via "
                "AP_ENCRYPTION_KEY_PREVIOUS"
            )

    def test_seal_always_uses_the_primary(self) -> None:
        """New writes rotate forward: ``seal`` uses the PRIMARY only —
        the PREVIOUS key is decrypt-only."""
        old_key, new_key = _fresh_key(), _fresh_key()
        with override_settings(
            AP_ENCRYPTION_KEY=old_key, AP_ENCRYPTION_KEY_PREVIOUS=""
        ):
            old_token = seal("secret-a")
        with override_settings(
            AP_ENCRYPTION_KEY=new_key, AP_ENCRYPTION_KEY_PREVIOUS=old_key
        ):
            new_token = seal("secret-b")
            assert unseal(new_token) == "secret-b"
        with (
            override_settings(AP_ENCRYPTION_KEY=new_key, AP_ENCRYPTION_KEY_PREVIOUS=""),
            pytest.raises(AppValidationError, match="cannot be decrypted"),
        ):
            unseal(old_token)  # the old token without the previous key

    def test_both_stale_raises_the_typed_error(self) -> None:
        """A token NEITHER key decrypts raises the typed
        ``ap_credential_undecryptable`` — never garbage."""
        third = _fresh_key()
        with override_settings(
            AP_ENCRYPTION_KEY=third, AP_ENCRYPTION_KEY_PREVIOUS=""
        ):
            stale = seal("doomed")
        with (
            override_settings(
                AP_ENCRYPTION_KEY=_fresh_key(), AP_ENCRYPTION_KEY_PREVIOUS=_fresh_key()
            ),
            pytest.raises(AppValidationError) as exc,
        ):
            unseal(stale)
        assert "cannot be decrypted" in str(exc.value)

    def test_the_rotation_is_idempotent_for_sealed_values(self) -> None:
        """``seal`` on an already-sealed value passes through (the
        model's re-save contract — re-sealing a rotated row is a plain
        save)."""
        key = _fresh_key()
        with override_settings(AP_ENCRYPTION_KEY=key, AP_ENCRYPTION_KEY_PREVIOUS=""):
            token = seal("secret")
        with override_settings(AP_ENCRYPTION_KEY=key, AP_ENCRYPTION_KEY_PREVIOUS=""):
            assert seal(token) == token


# ---------------------------------------------------------------------------
# 2. the production boot check — the E097 fail-closed gate
# ---------------------------------------------------------------------------


class TestTheProductionBootCheck:
    def test_the_check_exists_and_is_registered(self, monkeypatch) -> None:
        from django.core.checks.registry import registry

        production = _import_production(monkeypatch)
        check = getattr(production, "check_ap_encryption_key", None)
        assert check is not None, (
            "production.py must define check_ap_encryption_key "
            "(the M-06 AP-secret boot guard)"
        )
        assert check in set(registry.registered_checks), (
            "the guard must be a registered Django system check (it must "
            "run on `manage.py check` — the compose container's own "
            "pre-runserver gate)"
        )

    def test_an_invalid_key_fails_the_boot(self, monkeypatch) -> None:
        """A key that is not a valid Fernet key fails the boot — every
        seal/unseal would raise at use (the misconfigured envelope)."""
        import django.db

        production = _import_production(monkeypatch)
        monkeypatch.setattr(
            django.db, "connection", _FakeConnection(rows=[("enc:bogus",)])
        )
        errors = production.check_ap_encryption_key(
            app_configs=None, _key="not-a-fernet-key", _previous="",
        )
        assert errors and errors[0].id == "ledgersg.E097", (
            "the invalid-key shape must fail the boot with E097"
        )
        assert "not a valid Fernet key" in errors[0].msg

    def test_sealed_rows_with_no_key_fail_the_boot(self, monkeypatch) -> None:
        """THE audit's own row: a deployment holding sealed
        credentials with NO key boots GREEN today and fails confusingly
        at the first transmission — the boot must refuse."""
        import django.db

        production = _import_production(monkeypatch)
        monkeypatch.setattr(
            django.db, "connection", _FakeConnection(rows=[("enc:token",)])
        )
        errors = production.check_ap_encryption_key(
            app_configs=None, _key="", _previous=""
        )
        assert errors and errors[0].id == "ledgersg.E097"
        assert "cannot" in errors[0].msg.lower()

    def test_sealed_rows_with_the_working_pair_boot(self, monkeypatch) -> None:
        """The healthy shape: sealed rows + a key that decrypts them —
        the boot is clean."""
        import django.db

        key = _fresh_key()
        with override_settings(AP_ENCRYPTION_KEY=key, AP_ENCRYPTION_KEY_PREVIOUS=""):
            token = seal("storecove-secret")
        production = _import_production(monkeypatch)
        monkeypatch.setattr(
            django.db, "connection", _FakeConnection(rows=[(token,)])
        )
        errors = production.check_ap_encryption_key(
            app_configs=None, _key=key, _previous=""
        )
        assert errors == []

    def test_rotation_drift_fails_the_boot(self, monkeypatch) -> None:
        """The rotation-drift catch: a sealed row NEITHER key decrypts
        (an incomplete rotation) surfaces at boot, not at the first
        send."""
        import django.db

        third = _fresh_key()
        with override_settings(AP_ENCRYPTION_KEY=third, AP_ENCRYPTION_KEY_PREVIOUS=""):
            stale = seal("stale-secret")
        production = _import_production(monkeypatch)
        monkeypatch.setattr(
            django.db, "connection", _FakeConnection(rows=[(stale,)])
        )
        errors = production.check_ap_encryption_key(
            app_configs=None,
            _key=_fresh_key(),
            _previous=_fresh_key(),
        )
        assert errors and errors[0].id == "ledgersg.E097"
        assert "rotation" in errors[0].msg.lower()

    def test_no_sealed_rows_and_no_key_boot_clean(self, monkeypatch) -> None:
        """Peppol unused: no sealed rows, no key — the platform runs
        (``seal`` still fails closed at use, the P97 doctrine)."""
        import django.db

        production = _import_production(monkeypatch)
        monkeypatch.setattr(
            django.db, "connection", _FakeConnection(rows=[])
        )
        errors = production.check_ap_encryption_key(
            app_configs=None, _key="", _previous=""
        )
        assert errors == []

    def test_the_census_reads_the_sealed_rows(self, monkeypatch) -> None:
        """The SQL pin: the census reads the sealed credential rows
        (the probe surface the drift gate walks)."""
        import django.db

        production = _import_production(monkeypatch)
        fake = _FakeConnection(rows=[])
        monkeypatch.setattr(django.db, "connection", fake)
        production.check_ap_encryption_key(
            app_configs=None, _key="", _previous=""
        )
        sql = fake.captured_sql
        assert "organisation_peppol_settings" in sql and "enc:" in sql, (
            f"the census must read the sealed rows — got {sql!r}"
        )


# ---------------------------------------------------------------------------
# 3. the env template + the runbook — the operator surfaces
# ---------------------------------------------------------------------------


class TestTheEnvTemplateAndRunbook:
    def test_the_env_template_carries_both_keys(self) -> None:
        template = TEMPLATE.read_text(encoding="utf-8")
        assert "AP_ENCRYPTION_KEY=" in template
        assert "AP_ENCRYPTION_KEY_PREVIOUS=" in template, (
            "apps/backend/.env.example must document the dual-read knob "
            "(the sweep gate's contract: a config() read needs its key)"
        )

    def test_the_runbook_documents_the_rotation(self) -> None:
        doc = DEPLOYMENT.read_text(encoding="utf-8")
        assert "12.6" in doc and "AP-secret" in doc or "AP secret" in doc, (
            "DEPLOYMENT §12.6 (the AP-secret rotation runbook) must exist"
        )
        assert "AP_ENCRYPTION_KEY_PREVIOUS" in doc, (
            "the runbook must name the dual-read knob pair"
        )
        assert "ledgersg.E097" in doc, (
            "the runbook must document the E097 boot gate"
        )

    def test_the_base_settings_carry_the_previous_knob(self) -> None:
        from config.settings import base  # type: ignore[attr-defined]

        assert getattr(base, "AP_ENCRYPTION_KEY_PREVIOUS", None) is not None, (
            "config/settings/base.py must read AP_ENCRYPTION_KEY_PREVIOUS "
            "(default empty — unset = no dual-read window)"
        )
