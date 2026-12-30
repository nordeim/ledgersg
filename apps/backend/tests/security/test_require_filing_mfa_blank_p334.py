"""P334 / Wave B — ``REQUIRE_FILING_MFA`` blank means the production
default (the P331–P333 diff under fresh eyes; the posture hole on the
documented deploy path).

``production.py`` reads ``config("REQUIRE_FILING_MFA", default=True,
cast=bool)`` — but python-decouple resolves a PRESENT-BUT-EMPTY value
to ``""`` and ``bool("")`` is False. ``.env.example`` ships the key
blank (``REQUIRE_FILING_MFA=``) and the documented deploy step is
``sed … .env.example > .env`` — so every deployment that follows the
guide silently turned filing MFA OFF under the production profile.
Measured RED on the P333 tree: blank → False, absent → True.

The fix is the P106/F-0 idiom (``config(KEY, default=None) or None``):
blank normalizes to unset, and unset keeps the production ``True``.
An explicit ``false`` / ``0`` / ``no`` remains the documented opt-out.
The template itself is left untouched — a ``true`` template value would
flip the development profile, which reads the same key with the base
default ``False``.
"""

from __future__ import annotations

import copy
import sys
from typing import Any

import pytest
from decouple import strtobool

STRONG_KEY = "a" * 64


def _import_base_then_production(monkeypatch: pytest.MonkeyPatch, **env: str) -> Any:
    """The p11 harness verbatim: import base, then production fresh,
    with the given environment keys applied."""
    for mod in list(sys.modules):
        if mod.startswith("config.settings"):
            del sys.modules[mod]
    monkeypatch.setenv("SECRET_KEY", STRONG_KEY)
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")
    monkeypatch.setenv("LOG_DIR", "/tmp/ledgersg-p334-gate")
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    import config.settings.base as base  # noqa: PLC0415

    copy.deepcopy(base.LOGGING)
    import config.settings.production as production  # noqa: PLC0415

    return production


class TestRequireFilingMfaBlankIsTheDefault:
    def test_a1_a_blank_value_keeps_the_production_default(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """THE row: the documented ``.env.example → .env`` shape (the
        key present, blank) must answer the production default True."""
        production = _import_base_then_production(
            monkeypatch, REQUIRE_FILING_MFA=""
        )
        assert production.REQUIRE_FILING_MFA is True, (
            "a blank REQUIRE_FILING_MFA must normalize to unset — the "
            "documented .env.example shape silently disabled filing MFA"
        )

    def test_a2_a_whitespace_value_is_blank_too(self, monkeypatch: pytest.MonkeyPatch) -> None:
        production = _import_base_then_production(
            monkeypatch, REQUIRE_FILING_MFA="   "
        )
        assert production.REQUIRE_FILING_MFA is True

    @pytest.mark.parametrize("opt_out", ["false", "0", "no", "off"])
    def test_a3_an_explicit_opt_out_still_disables(
        self, monkeypatch: pytest.MonkeyPatch, opt_out: str
    ) -> None:
        """The documented opt-out keeps working — only BLANK is
        normalized; an explicit falsy word is the operator's choice."""
        production = _import_base_then_production(
            monkeypatch, REQUIRE_FILING_MFA=opt_out
        )
        assert production.REQUIRE_FILING_MFA is False

    @pytest.mark.parametrize("opt_in", ["true", "1", "yes", "on"])
    def test_a4_an_explicit_opt_in_enables(
        self, monkeypatch: pytest.MonkeyPatch, opt_in: str
    ) -> None:
        production = _import_base_then_production(
            monkeypatch, REQUIRE_FILING_MFA=opt_in
        )
        assert production.REQUIRE_FILING_MFA is True

    @pytest.mark.parametrize("blank", ["", "   "])
    def test_a5_the_base_profile_boots_on_a_blank_value(
        self, monkeypatch: pytest.MonkeyPatch, blank: str
    ) -> None:
        """The whitespace member was a BOOT CRASH on the P333 tree:
        decouple's boolean cast raises "Invalid truth value" on a
        padded value at base.py import time (measured RED — the
        production rows above could not even reach production). The
        base profile keeps its own False default on every blank shape."""
        _import_base_then_production(monkeypatch, REQUIRE_FILING_MFA=blank)
        import config.settings.base as base  # noqa: PLC0415

        assert base.REQUIRE_FILING_MFA is False


class TestAPaddedValueIsThePaddedExplicitChoice:
    """P335/A6 — the P334 normalizer forgave the BLANK only. A padded
    non-blank value (`" true"`, `"true\n"` — the shape ``os.environ``
    carries from a compose ``environment:`` block or a k8s secret;
    decouple strips ``.env`` files but never the process environment)
    reached ``cast=bool`` and CRASHED THE BOOT at ``base.py`` import
    (measured: ``ValueError: Invalid truth value:  true``)."""

    @pytest.mark.parametrize("padded", [" true", "true\n", "1 ", "\tyes", "TRUE "])
    def test_a6_a_padded_truthy_value_is_the_explicit_opt_in(
        self, monkeypatch: pytest.MonkeyPatch, padded: str
    ) -> None:
        production = _import_base_then_production(
            monkeypatch, REQUIRE_FILING_MFA=padded
        )
        assert production.REQUIRE_FILING_MFA is True

    @pytest.mark.parametrize("padded", [" false", "0\n", " off"])
    def test_a6_b_a_padded_falsy_value_is_the_explicit_opt_out(
        self, monkeypatch: pytest.MonkeyPatch, padded: str
    ) -> None:
        production = _import_base_then_production(
            monkeypatch, REQUIRE_FILING_MFA=padded
        )
        assert production.REQUIRE_FILING_MFA is False

    @pytest.mark.parametrize("padded", [" true", " false "])
    def test_a6_c_the_base_profile_boots_on_a_padded_value(
        self, monkeypatch: pytest.MonkeyPatch, padded: str
    ) -> None:
        _import_base_then_production(monkeypatch, REQUIRE_FILING_MFA=padded)
        import config.settings.base as base  # noqa: PLC0415

        assert base.REQUIRE_FILING_MFA is strtobool(padded.strip())
