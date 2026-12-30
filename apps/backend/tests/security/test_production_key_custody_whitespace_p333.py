"""P333 / Wave D — the production key-custody denylist compares DECODED
key bytes (the P330 denylist's exact-string residue).

The registered finding: ``value in _PUBLISHED_DEV_FERNET_KEYS`` was an
exact string match while ``Fernet(key.encode())`` accepts the key with
surrounding whitespace or without its ``=`` padding — so a published
development literal padded with ``"\\n"`` / ``"\\r"`` / ``" "`` passed
the E097/E098 boot check. The testing profile's two published envelope
literals were missing from the denylist altogether, and the same
whitespace class let a published SECRET_KEY literal (a leading space)
and a weak recovery pepper (padded to the 32-char floor) boot.

The fix under test: the Fernet gates compare the DECODED key bytes
against the decoded denylist (decode errors fall through to the
existing "not a valid Fernet key" refusal — never a clean pass), the
denylist carries every development AND testing literal, and the
SECRET_KEY / pepper gates measure the stripped value. The existing
error codes and messages are unchanged.
"""

from __future__ import annotations

import base64
import importlib
import re
import sys
from pathlib import Path
from typing import Any

import pytest
from django.core.exceptions import ImproperlyConfigured

REPO_ROOT = Path(__file__).resolve().parents[4]
SETTINGS_DIR = REPO_ROOT / "apps" / "backend" / "config" / "settings"
DEV_SETTINGS = SETTINGS_DIR / "development.py"
TESTING_SETTINGS = SETTINGS_DIR / "testing.py"

# the whitespace shapes Fernet tolerates around a key (proven live: the
# Rust Fernet discards them exactly like the stdlib decoder)
TRAILING_PADDING = ["\n", "\r", " ", "\t", "  ", "\n\r", " \r\n"]
LEADING_PADDING = [" ", "\n", "\t"]

# the published SECRET_KEY inventory with a published >= 50-char member
# (the P310 sweep: the runner fallback + the development throwaway)
PUBLISHED_SECRET_KEYS = [
    "ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef",
    "django-insecure-development-only-throwaway-key-0000000001",
]


def _published_dev_keys() -> list[str]:
    """The two literals development.py publishes (the P330 pin — read
    from the file so the pin follows the source)."""
    return re.findall(r'"(ZGV2LW9ubHkt[A-Za-z0-9+/=]+)"', DEV_SETTINGS.read_text(encoding="utf-8"))


def _published_testing_keys() -> list[str]:
    """The two envelope literals testing.py publishes (the P333 gap)."""
    return re.findall(
        r'"(dGVzdC1vbmx5[A-Za-z0-9+/=]+)"', TESTING_SETTINGS.read_text(encoding="utf-8")
    )


def _testing_secret_key() -> str:
    """The testing profile's throwaway SECRET_KEY literal."""
    match = re.search(
        r'^SECRET_KEY = "([^"]+)"', TESTING_SETTINGS.read_text(encoding="utf-8"), re.MULTILINE
    )
    assert match is not None, "testing.py must publish its labelled throwaway SECRET_KEY"
    return match.group(1)


def _fresh() -> str:
    from cryptography.fernet import Fernet

    return Fernet.generate_key().decode()


def _reset_settings_modules(monkeypatch: pytest.MonkeyPatch, secret_key: str) -> None:
    """Forget every imported settings module and point the environment
    at the given SECRET_KEY (the P310/P330 idiom)."""
    for mod in list(sys.modules):
        if mod.startswith("config.settings"):
            del sys.modules[mod]
    monkeypatch.setenv("SECRET_KEY", secret_key)
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")


def _import_production(monkeypatch: pytest.MonkeyPatch) -> Any:
    """Import the production profile fresh under a strong SECRET_KEY.
    Any — the module is re-imported per test, outside the type checker's
    view (the P330 test's own posture)."""
    _reset_settings_modules(monkeypatch, "a" * 64)
    return importlib.import_module("config.settings.production")


def _boot_production(monkeypatch: pytest.MonkeyPatch, secret_key: str) -> None:
    """The boot itself: importing the profile runs the module-level
    SECRET_KEY gate, which raises ImproperlyConfigured on a refused key."""
    _reset_settings_modules(monkeypatch, secret_key)
    importlib.import_module("config.settings.production")


class TestThePublishedLiteralInventoryP333:
    def test_da_the_testing_profile_publishes_two_envelope_keys(self) -> None:
        """The fixture pin: testing.py carries exactly the two Fernet
        literals the denylist must name."""
        keys = _published_testing_keys()
        assert len(keys) == 2, keys

    def test_db_the_denylist_names_every_published_literal(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The source-truth pin: production.py's denylist carries the
        development AND the testing literals, in both forms (the P310
        membership idiom)."""
        production = _import_production(monkeypatch)
        for literal in _published_dev_keys() + _published_testing_keys():
            assert literal in production._PUBLISHED_DEV_FERNET_KEYS, literal
            assert (
                base64.urlsafe_b64decode(literal) in production._PUBLISHED_DEV_FERNET_KEY_BYTES
            ), literal
        assert _testing_secret_key() in production._KNOWN_DEFAULT_KEYS


class TestTheFernetGatesRefusePaddedPublishedKeysP333:
    @pytest.mark.parametrize("side", ["trailing", "leading"])
    @pytest.mark.parametrize("padding", TRAILING_PADDING + LEADING_PADDING)
    @pytest.mark.parametrize("index", [0, 1])
    def test_dc_e097_refuses_a_whitespace_padded_development_literal(
        self, monkeypatch: pytest.MonkeyPatch, index: int, padding: str, side: str
    ) -> None:
        """The registered shape: a published key with surrounding
        whitespace is a valid Fernet key — and must still be refused
        by name."""
        production = _import_production(monkeypatch)
        literal = _published_dev_keys()[index]
        padded = literal + padding if side == "trailing" else padding + literal
        from cryptography.fernet import Fernet

        Fernet(padded.encode())  # the premise: Fernet accepts it

        errors = production.check_ap_encryption_key(app_configs=None, _key=padded, _previous="")
        assert errors and errors[0].id == "ledgersg.E097", errors
        assert "published" in errors[0].msg.lower(), errors

    @pytest.mark.parametrize("padding", TRAILING_PADDING)
    def test_dd_e098_refuses_a_padded_literal_in_both_slots(
        self, monkeypatch: pytest.MonkeyPatch, padding: str
    ) -> None:
        production = _import_production(monkeypatch)
        padded = _published_dev_keys()[1] + padding
        errors = production.check_mfa_encryption_key(app_configs=None, _key=padded, _previous="")
        assert errors and errors[0].id == "ledgersg.E098", errors
        assert "published" in errors[0].msg.lower(), errors
        errors = production.check_mfa_encryption_key(
            app_configs=None, _key=_fresh(), _previous=padded
        )
        assert errors and errors[0].id == "ledgersg.E098", errors

    @pytest.mark.parametrize("index", [0, 1])
    def test_de_the_unpadded_encoding_is_refused_too(
        self, monkeypatch: pytest.MonkeyPatch, index: int
    ) -> None:
        """Fernet also accepts the published key with its ``=`` padding
        stripped (the same 32 bytes) — the decoded-bytes comparison
        closes that twin."""
        production = _import_production(monkeypatch)
        unpadded = _published_dev_keys()[index].rstrip("=")
        from cryptography.fernet import Fernet

        Fernet(unpadded.encode())  # the premise

        errors = production.check_ap_encryption_key(app_configs=None, _key=unpadded, _previous="")
        assert errors and errors[0].id == "ledgersg.E097", errors
        assert "published" in errors[0].msg.lower(), errors

    @pytest.mark.parametrize("padding", ["", *TRAILING_PADDING])
    @pytest.mark.parametrize("index", [0, 1])
    def test_df_the_testing_literals_are_refused(
        self, monkeypatch: pytest.MonkeyPatch, index: int, padding: str
    ) -> None:
        """The P333 gap: the testing profile's published envelope keys
        never boot production — plain or padded."""
        production = _import_production(monkeypatch)
        literal = _published_testing_keys()[index] + padding
        errors = production.check_ap_encryption_key(app_configs=None, _key=literal, _previous="")
        assert errors and errors[0].id == "ledgersg.E097", errors
        assert "published" in errors[0].msg.lower(), errors
        errors = production.check_mfa_encryption_key(app_configs=None, _key=literal, _previous="")
        assert errors and errors[0].id == "ledgersg.E098", errors


class TestTheControlsP333:
    def test_dg_a_fresh_key_boots_clean(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """The inertness control: a freshly generated key is not
        refused — with or without a trailing newline in the env var."""
        production = _import_production(monkeypatch)
        key = _fresh()
        assert production.check_ap_encryption_key(app_configs=None, _key=key, _previous="") == []
        assert production.check_mfa_encryption_key(app_configs=None, _key=key, _previous="") == []
        assert (
            production.check_ap_encryption_key(app_configs=None, _key=key + "\n", _previous="")
            == []
        )

    def test_dh_an_undecodable_key_fails_closed(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """A decode error never becomes a clean pass: the value is
        refused by the validity arm with the standing message."""
        production = _import_production(monkeypatch)
        errors = production.check_ap_encryption_key(
            app_configs=None, _key="not-a-fernet-key", _previous=""
        )
        assert errors and errors[0].id == "ledgersg.E097", errors
        assert "not a valid fernet key" in errors[0].msg.lower(), errors
        errors = production.check_mfa_encryption_key(
            app_configs=None, _key="not-a-fernet-key", _previous=""
        )
        assert errors and errors[0].id == "ledgersg.E098", errors


class TestTheSecretKeyGateP333:
    """The module-level gate (production.py's H-06 check): the same
    whitespace class — the gate measures the STRIPPED value."""

    @pytest.mark.parametrize("padding", ["", " ", "\n", "\t"])
    def test_di_the_testing_literal_refuses_the_boot(
        self, monkeypatch: pytest.MonkeyPatch, padding: str
    ) -> None:
        with pytest.raises(ImproperlyConfigured):
            _boot_production(monkeypatch, " " + _testing_secret_key() + padding)

    @pytest.mark.parametrize("literal", PUBLISHED_SECRET_KEYS)
    def test_dj_a_leading_space_no_longer_launders_a_published_literal(
        self, monkeypatch: pytest.MonkeyPatch, literal: str
    ) -> None:
        """The registered shape: ``" django-insecure-…"`` passes the
        exact-membership arm AND the prefix arm — pre-P333 it BOOTED."""
        assert len(literal) >= 50  # the length arm alone never refuses it
        with pytest.raises(ImproperlyConfigured):
            _boot_production(monkeypatch, " " + literal)

    def test_dk_a_strong_key_still_boots(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """The inertness control: a strong random value boots — with a
        trailing newline too (the strip never refuses a strong key)."""
        _boot_production(monkeypatch, "b" * 64)
        _boot_production(monkeypatch, "b" * 64 + "\n")

    def test_dl_whitespace_no_longer_reaches_the_length_floor(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """49 characters plus a space is not a 50-char key."""
        with pytest.raises(ImproperlyConfigured):
            _boot_production(monkeypatch, "b" * 49 + " ")


class TestTheRecoveryPepperGateP333:
    """ledgersg.E100: the entropy floor measures the STRIPPED pepper."""

    def test_dm_a_padded_weak_pepper_is_refused(self, monkeypatch: pytest.MonkeyPatch) -> None:
        production = _import_production(monkeypatch)
        errors = production.check_mfa_recovery_pepper(
            app_configs=None, _pepper="short" + " " * 27, _rows=[]
        )
        assert errors and errors[0].id == "ledgersg.E100", errors
        assert "weak" in errors[0].msg.lower(), errors
        assert "5 chars" in errors[0].msg, errors

    def test_dn_a_strong_pepper_with_surrounding_whitespace_still_boots(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        production = _import_production(monkeypatch)
        assert (
            production.check_mfa_recovery_pepper(
                app_configs=None, _pepper=" p333-pepper-" + "x" * 48 + "\n", _rows=[]
            )
            == []
        )
