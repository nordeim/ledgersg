"""P153 / Leg B — the breach-corpus gauge (audit 2's M-06): the
screening's silent-off state made VISIBLE.

The problem (confirmed at source at ``8b6876a8``): the corpus reader
reads an unset knob or a missing file as the EMPTY set — screening
off, one log line, forever. The availability doctrine is deliberate
and RIGHT (never block login on infra failure — fail-open at request
time stays); the gap is the INVISIBILITY: production could run for
months with screening off and nobody paged.

The fix: the gauge (``corpus_status`` — loaded + the entry count, the
booleans-and-integers-only unauthenticated hygiene) surfaced on the
health payload's additive ``breach_corpus`` block (the P134
audit_emit precedent), plus the boot-time WARNING system check (the
boot never fails — the E095/E096 convention's warning class).
"""

import hashlib
from pathlib import Path
from types import ModuleType

import pytest
from django.test import override_settings

from apps.core.services.breach_screening_service import (
    corpus_status,
    is_breached_password,
)

pytestmark = pytest.mark.django_db


def _corpus_file(tmp_path: Path, digests: list[str]) -> str:
    p = tmp_path / "password_corpus.txt"
    p.write_text("\n".join(digests) + "\n", encoding="utf-8")
    return str(p)


class TestTheCorpusGaugeP153:
    def test_the_loaded_gauge(self, tmp_path):
        """A real corpus file → loaded: true + the entry count (the
        pager's view: the screening is ON and this big)."""
        digest = hashlib.sha1(b"correct horse").hexdigest()  # noqa: S324 — the HIBP export shape is sha1 by design
        path = _corpus_file(tmp_path, [digest, "# a comment line", ""])
        with override_settings(BREACH_PASSWORD_CORPUS_FILE=path):
            # the mtime cache is per (path, purpose) — a fresh path is a
            # fresh key
            gauge = corpus_status("password")
        assert gauge["loaded"] is True
        assert gauge["corpus_entries"] == 1  # the comment + blank excluded

    def test_the_absent_gauge_is_false_not_silent(self) -> None:
        """An unset knob → loaded: FALSE — the off state is a visible
        boolean, not a silent empty set."""
        with override_settings(BREACH_PASSWORD_CORPUS_FILE=""):
            gauge = corpus_status("password")
        assert gauge["loaded"] is False
        assert gauge["corpus_entries"] == 0

    def test_the_missing_file_gauge_is_false(self, tmp_path):
        """A knob pointing at a missing file → loaded: false (the
        reader's OSError branch — visible, not silent)."""
        with override_settings(
            BREACH_PASSWORD_CORPUS_FILE=str(tmp_path / "nope.txt")
        ):
            gauge = corpus_status("password")
        assert gauge["loaded"] is False
        assert gauge["corpus_entries"] == 0

    def test_the_fail_open_doctrine_is_unchanged(self) -> None:
        """The audit's own constraint: keep fail-open at request time —
        a missing corpus never raises, the probe just returns False."""
        with override_settings(BREACH_PASSWORD_CORPUS_FILE=""):
            assert is_breached_password("whatever") is False


class TestTheHealthGaugeP153:
    def test_the_health_payload_carries_the_breach_corpus_block(self, client):
        """The additive ``breach_corpus`` block (the P134 audit_emit
        precedent) — the gauge as booleans + integers ONLY (the
        unauthenticated hygiene: no paths, no payloads)."""
        response = client.get("/api/v1/health/")
        assert response.status_code == 200
        payload = response.json()
        assert "breach_corpus" in payload
        block = payload["breach_corpus"]
        assert set(block) == {"password", "email"}
        for gauge in block.values():
            assert set(gauge) == {"loaded", "corpus_entries"}
            assert isinstance(gauge["loaded"], bool)
            assert isinstance(gauge["corpus_entries"], int)


class TestTheBootCheckP153:
    @pytest.fixture
    def production(self, monkeypatch: pytest.MonkeyPatch):
        """Import config.settings.production with a boot-shaped
        SECRET_KEY (the P122 pattern: patch the cached base module,
        reload production)."""
        import importlib

        strong_key = "P153-gauge-test-secret-key-" + "x" * 40
        monkeypatch.setenv("SECRET_KEY", strong_key)
        import config.settings.base as base

        monkeypatch.setattr(base, "SECRET_KEY", strong_key)
        import config.settings.production as mod

        return importlib.reload(mod)

    def test_the_boot_check_warns_on_empty_knobs(self, production: ModuleType) -> None:
        """The E095/E096 convention's WARNING class: an empty corpus
        knob in production boots (the availability doctrine — the
        check never fails the boot) but the warning is VISIBLE."""
        check = production.check_breach_corpus_knobs

        class _App:  # the check's app_configs arg shape
            pass

        with override_settings(
            BREACH_PASSWORD_CORPUS_FILE="", BREACH_EMAIL_CORPUS_FILE=""
        ):
            messages = check(_App())
        assert any(m.id == "ledgersg.W097" for m in messages)
        # both knobs warn (the password + the email purposes)
        assert (
            len([m for m in messages if m.id == "ledgersg.W097"]) == 2
        )

    def test_the_boot_check_is_clean_with_knobs_set(
        self, production: ModuleType, tmp_path
    ):
        check = production.check_breach_corpus_knobs

        class _App:
            pass

        path = _corpus_file(  # noqa: S324 — the corpus export shape is sha1 by design
            tmp_path, [hashlib.sha1(b"x").hexdigest()]  # noqa: S324
        )
        with override_settings(
            BREACH_PASSWORD_CORPUS_FILE=path, BREACH_EMAIL_CORPUS_FILE=path
        ):
            messages = check(_App())
        assert not any(m.id == "ledgersg.W097" for m in messages)
