"""P330 / Wave D4 — the production key-custody denylist covers the
PUBLISHED development literals (the 2026-12-29 audit reports 1/2/5's
C-01 residue, validated at source: ``_KNOWN_DEFAULT_KEYS`` carried the
runner key only; ``development.py`` publishes two Fernet envelope keys
that the production E097/E098 gates accepted).

The scope doctrine: the development profile's throwaway literals stay
exactly as they are (the owner's standing z_sandbox env instruction);
what changes is that the PRODUCTION profile refuses to boot with them —
a repo reader can never seal or unseal production credentials under a
published key.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[4]
DEV_SETTINGS = REPO_ROOT / "apps" / "backend" / "config" / "settings" / "development.py"

# the two literals development.py publishes (read from the file so the
# pin follows the source, never a drifting copy)
def _published_dev_keys() -> list[str]:
    import re

    source = DEV_SETTINGS.read_text(encoding="utf-8")
    return re.findall(r'"(ZGV2LW9ubHkt[A-Za-z0-9+/=]+)"', source)


def _import_production(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    for mod in list(sys.modules):
        if mod.startswith("config.settings"):
            del sys.modules[mod]
    monkeypatch.setenv("SECRET_KEY", "a" * 64)
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")
    import config.settings.production as production  # noqa: F401

    return production


class TestThePublishedDevLiteralDenylistP330:
    def test_d4a_the_development_profile_publishes_two_envelope_keys(self) -> None:
        """The fixture pin: development.py carries exactly the two
        Fernet literals the denylist must name (the file is the
        source of truth — a third literal would be a new exposure)."""
        keys = _published_dev_keys()
        assert len(keys) == 2, keys

    @pytest.mark.parametrize("index", [0, 1])
    def test_d4b_the_ap_gate_refuses_a_published_literal(
        self, monkeypatch: pytest.MonkeyPatch, index: int
    ) -> None:
        """E097: a production boot with development's published AP (or
        MFA) envelope key as AP_ENCRYPTION_KEY is refused — named."""
        production = _import_production(monkeypatch)
        literal = _published_dev_keys()[index]
        errors = production.check_ap_encryption_key(
            app_configs=None, _key=literal, _previous=""
        )
        assert errors and errors[0].id == "ledgersg.E097"
        assert "published" in errors[0].msg.lower()

    @pytest.mark.parametrize("index", [0, 1])
    def test_d4c_the_mfa_gate_refuses_a_published_literal(
        self, monkeypatch: pytest.MonkeyPatch, index: int
    ) -> None:
        """E098: the same refusal on the MFA envelope key — as the
        primary OR the rotation-previous slot."""
        production = _import_production(monkeypatch)
        literal = _published_dev_keys()[index]
        errors = production.check_mfa_encryption_key(
            app_configs=None, _key=literal, _previous=""
        )
        assert errors and errors[0].id == "ledgersg.E098"
        assert "published" in errors[0].msg.lower()
        errors = production.check_mfa_encryption_key(
            app_configs=None, _key=_fresh(), _previous=literal
        )
        assert errors and errors[0].id == "ledgersg.E098"

    def test_d4d_a_fresh_key_boots_clean(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """The control: a freshly generated key is not refused."""
        production = _import_production(monkeypatch)
        key = _fresh()
        assert production.check_ap_encryption_key(app_configs=None, _key=key, _previous="") == []


def _fresh() -> str:
    from cryptography.fernet import Fernet

    return Fernet.generate_key().decode()
