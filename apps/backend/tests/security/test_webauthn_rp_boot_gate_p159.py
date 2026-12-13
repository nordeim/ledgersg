"""P159 / audit 2's L-04 — the WebAuthn RP pair's production boot gate
(``ledgersg.E099``).

The audit's finding (verified at source): the passkey RP defaults are
localhost in dev/test — ``config/settings/base.py`` carries
``WEBAUTHN_RP_ID = config(..., default="localhost")`` and
``WEBAUTHN_ORIGIN = config(..., default="http://localhost:3000")``
(line 413-414) — correct for dev/test and documented in DEPLOYMENT
§12.11, but the production settings file registers FIVE boot checks
(E095 the runtime role, E096 the known password, W097 the breach corpus,
E097 the AP key, E098 the MFA key) and NONE asserts the RP pair: a
production deployment that forgets the two knobs silently serves
passkey ceremonies bound to ``localhost`` — every production client
fails the ceremony at the browser's origin check, and worse, a
misconfigured proxy could bind the RP to the wrong host.

The audit's own fix: "Recommend asserting non-localhost RP id/origin in
the production boot gate (extend E098-style checks)."

The E099 gate (this sprint): a production-path-only ERROR —
``check_webauthn_rp_pair`` refuses to boot when either knob still carries
its localhost default (or any bare hostname without a dot), or when the
origin is not https. Dev/test keep the documented defaults (the check
never registers there).
"""
from __future__ import annotations

import sys
from pathlib import Path


def _import_production(monkeypatch):
    strong_key = "a" * 64
    for mod in list(sys.modules):
        if mod.startswith("config.settings"):
            del sys.modules[mod]
    monkeypatch.setenv("SECRET_KEY", strong_key)
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")
    import config.settings.production as production  # noqa: F401

    return production


class TestTheE099Gate:
    def test_the_check_exists_and_is_registered(self, monkeypatch) -> None:
        from django.core.checks.registry import registry

        production = _import_production(monkeypatch)
        check = getattr(production, "check_webauthn_rp_pair", None)
        assert check is not None, (
            "production.py must define check_webauthn_rp_pair — the "
            "WebAuthn RP boot guard (audit 2's L-04, the E098-style "
            "extension the register names)"
        )
        assert check in set(registry.registered_checks), (
            "check_webauthn_rp_pair must be REGISTERED — an unregistered "
            "check never runs at boot (the E095-E098 convention)"
        )

    def test_the_localhost_rp_id_fails_the_boot(self, monkeypatch) -> None:
        production = _import_production(monkeypatch)
        errors = production.check_webauthn_rp_pair(
            app_configs=None, _rp_id="localhost", _origin="https://ledgersg.example.sg",
        )
        assert errors and errors[0].id == "ledgersg.E099", (
            "the localhost WEBAUTHN_RP_ID default must fail the production "
            "boot with ledgersg.E099 (audit 2's L-04)"
        )
        assert "WEBAUTHN_RP_ID" in errors[0].msg, (
            "the refusal must name the knob the operator must set"
        )

    def test_the_localhost_origin_fails_the_boot(self, monkeypatch) -> None:
        production = _import_production(monkeypatch)
        errors = production.check_webauthn_rp_pair(
            app_configs=None, _rp_id="ledgersg.example.sg",
            _origin="http://localhost:3000",
        )
        assert errors and errors[0].id == "ledgersg.E099", (
            "the localhost WEBAUTHN_ORIGIN default must fail the "
            "production boot with ledgersg.E099"
        )
        assert "WEBAUTHN_ORIGIN" in errors[0].msg

    def test_the_plain_http_origin_fails_the_boot(self, monkeypatch) -> None:
        production = _import_production(monkeypatch)
        errors = production.check_webauthn_rp_pair(
            app_configs=None, _rp_id="ledgersg.example.sg",
            _origin="http://ledgersg.example.sg",
        )
        assert errors and errors[0].id == "ledgersg.E099", (
            "a plain-http production origin must fail the boot — the "
            "WebAuthn ceremony requires a secure context (the browser "
            "refuses credential creation on insecure origins; the gate "
            "fails it at boot, never at the first ceremony)"
        )

    def test_a_real_pair_boots_clean(self, monkeypatch) -> None:
        production = _import_production(monkeypatch)
        errors = production.check_webauthn_rp_pair(
            app_configs=None, _rp_id="ledgersg.example.sg",
            _origin="https://ledgersg.example.sg",
        )
        assert errors == [], (
            "a real RP pair (a registrable host + an https origin that "
            "matches it) must boot clean — the gate refuses only the "
            "misconfigured shapes"
        )

    def test_the_origin_must_match_the_rp_host(self, monkeypatch) -> None:
        """A https origin on a DIFFERENT host than the RP id is the
        split-brain shape — the browser binds the credential to the RP id
        while the ceremony is served from another origin; every
        production ceremony fails. The gate names it at boot."""
        production = _import_production(monkeypatch)
        errors = production.check_webauthn_rp_pair(
            app_configs=None, _rp_id="ledgersg.example.sg",
            _origin="https://other.example.org",
        )
        assert errors and errors[0].id == "ledgersg.E099", (
            "the origin/rp-id mismatch must fail the boot — the pair must "
            "describe ONE deployment host"
        )

    def test_the_hint_points_at_the_deployment_runbook(self, monkeypatch) -> None:
        production = _import_production(monkeypatch)
        errors = production.check_webauthn_rp_pair(
            app_configs=None, _rp_id="localhost", _origin="http://localhost:3000",
        )
        assert errors, "the localhost pair must fail"
        hint = errors[0].hint or ""
        assert "12.11" in hint or "DEPLOYMENT" in hint, (
            "the refusal's hint must point at the passkey runbook "
            "(docs/DEPLOYMENT.md §12.11) — the E097/E098 convention"
        )


class TestTheDevDefaultsStay:
    def test_base_keeps_the_documented_dev_defaults(self) -> None:
        """The dev/test defaults are DOCUMENTED and correct (audit 2's
        L-04 says so itself: 'Documented; production sets its own knobs').
        The gate is production-path-only — base.py keeps the defaults."""
        base = (Path(__file__).resolve().parents[2]
                / "config" / "settings" / "base.py").read_text()
        assert 'WEBAUTHN_RP_ID = config("WEBAUTHN_RP_ID", default="localhost")' in base, (
            "config/settings/base.py keeps the documented dev/test "
            "localhost default for WEBAUTHN_RP_ID — the E099 gate lives "
            "in production.py only (the audit's own posture: dev "
            "defaults documented, production asserted)"
        )
        assert (
            'WEBAUTHN_ORIGIN = config("WEBAUTHN_ORIGIN", '
            'default="http://localhost:3000")' in base
        ), (
            "base.py's WEBAUTHN_ORIGIN keeps the documented dev default"
        )

    def test_development_and_testing_never_register_the_check(self, monkeypatch) -> None:
        for mod_name in ("config.settings.development", "config.settings.testing"):
            for mod in list(sys.modules):
                if mod.startswith("config.settings"):
                    del sys.modules[mod]
            monkeypatch.setenv("SECRET_KEY", "a" * 64)
            monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")
            mod = __import__(mod_name, fromlist=["*"])
            assert not hasattr(mod, "check_webauthn_rp_pair"), (
                f"{mod_name} must NOT define the RP boot check — the gate "
                "is the production path's own (dev/test keep the "
                "documented localhost defaults)"
            )

