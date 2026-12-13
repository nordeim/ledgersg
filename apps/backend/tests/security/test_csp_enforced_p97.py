"""P97 — the CSP enforcing flip (audit A20).

The base profile ships ``CONTENT_SECURITY_POLICY = None`` ("Disable
enforcing mode initially") with the report-only dict carrying the real
posture — the enforcing mode was never flipped. The audit (A20):
enforce on HTML-serving surfaces.

The fix (T4): the PRODUCTION profile enforces the same directive set
(``CONTENT_SECURITY_POLICY`` = the report-only dict's DIRECTIVES); base
and dev keep the report-only posture (the tooling surface); the
``prod-csp-smoke.js`` gate re-proves the headers.
"""

import sys
from pathlib import Path

STRONG_KEY = "a" * 64


def _import_settings(name: str):
    for mod in list(sys.modules):
        if mod.startswith("config.settings"):
            del sys.modules[mod]
    import os

    os.environ.setdefault("SECRET_KEY", STRONG_KEY)
    os.environ.setdefault("REDIS_URL", "redis://localhost:6379/1")
    os.environ.setdefault("AP_ENCRYPTION_KEY", "x" * 44)
    import importlib

    return importlib.import_module(f"config.settings.{name}")


class TestCSPEnforced:
    def test_the_production_profile_enforces_csp(self) -> None:
        production = _import_settings("production")
        assert production.CONTENT_SECURITY_POLICY is not None, (
            "A20: the production profile must ENFORCE the CSP (the "
            "report-only era is over — the header must carry the policy)"
        )
        directives = production.CONTENT_SECURITY_POLICY.get("DIRECTIVES", {})
        assert directives.get("default-src") == ["'none'"]
        assert directives.get("object-src") == ["'none'"]

    def test_base_keeps_the_report_only_posture_documented(self) -> None:
        """Base/dev keep report-only (the migration path for local
        tooling); the posture is explicit in the source."""
        source = Path("config/settings/base.py").read_text()
        assert "CONTENT_SECURITY_POLICY_REPORT_ONLY" in source, (
            "the report-only posture stays visible in base (the local tooling surface)"
        )

    def test_the_prod_csp_smoke_script_exists(self) -> None:
        script = Path("../../scripts/prod-csp-smoke.js")
        assert script.exists(), "the prod CSP smoke gate must exist"
