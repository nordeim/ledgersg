"""P310 (Wave B) — the production key-custody denylist completion
(the 2026-12-26 audit reports' C-01 repo-side row; report 4 verified
the live HMAC match against the runner's published fallback literal,
and the pre-P310 gate's three arms — membership/len-50/prefix — all
miss it: 63 chars, no django-insecure prefix, not in the two-literal
denylist).

The pin: every key literal the public repo publishes must REFUSE the
production boot. The family's literal inventory (swept this session):
the z-sandbox runner's fallback (docker/run_z_sandbox_tests.sh:73 +
the .before snapshot + the refresh summary's dev-secrets row), the
development profile's throwaway SECRET_KEY, and the classic
django-insecure pair (the pre-P310 denylist). The runner's own
fallback stays (the z_sandbox test machinery per the owner's
standing env instruction) — THIS gate is the defense line that makes
the published literal production-unbootable.
"""

from __future__ import annotations

import sys
from typing import Any

import pytest
from django.core.exceptions import ImproperlyConfigured

# the published-literal inventory (swept at HEAD this session)
PUBLISHED_LITERALS = [
    # the z-sandbox runner fallback (docker/run_z_sandbox_tests.sh:73) —
    # 63 chars, no django-insecure prefix: the gate's blind spot
    "ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef",
    # the development profile's throwaway (development.py:30)
    "django-insecure-development-only-throwaway-key-0000000001",
    # the classic pair (the pre-P310 denylist — must stay refused)
    "django-insecure-change-in-production",
    "your-secret-key-here-change-in-production",
]

STRONG_KEY = "b" * 64


def _boot_production_with(monkeypatch: Any, secret_key: str) -> None:
    """Import the production profile fresh with the given SECRET_KEY."""
    for mod in list(sys.modules):
        if mod.startswith("config.settings"):
            del sys.modules[mod]
    monkeypatch.setenv("SECRET_KEY", secret_key)
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")
    import config.settings.base  # noqa: F401  (base first, the p11 idiom)
    import config.settings.production  # noqa: F401


class TestTheKeyCustodyDenylistP310:
    @pytest.mark.parametrize("literal", PUBLISHED_LITERALS)
    def test_each_published_literal_refuses_the_boot(
        self, monkeypatch: Any, literal: str
    ) -> None:
        """The denylist row: a repo-published key literal answers
        ImproperlyConfigured at the production boot — never a silent
        boot signing JWTs with a key a public reader can read."""
        with pytest.raises(ImproperlyConfigured):
            _boot_production_with(monkeypatch, literal)

    def test_the_strong_key_still_boots(self, monkeypatch: Any) -> None:
        """The inertness control: a strong random value (>= 50 chars,
        not a published literal) boots the production profile."""
        _boot_production_with(monkeypatch, STRONG_KEY)

    def test_the_denylist_file_names_every_literal(self) -> None:
        """The source-truth pin: production.py's _KNOWN_DEFAULT_KEYS
        carries every literal in the published inventory (the denylist
        and this pin read the same family — a future published literal
        joins both here)."""
        import config.settings.production as production  # the tested module

        for literal in PUBLISHED_LITERALS:
            assert literal in production._KNOWN_DEFAULT_KEYS

    def test_the_runner_fallback_is_the_gates_blind_spot_no_more(
        self, monkeypatch: Any
    ) -> None:
        """The audit's exact live shape: the runner literal is 63
        chars (passes the len arm) and carries no django-insecure
        prefix (passes the prefix arm) — the denylist membership is
        the ONLY arm that refuses it (the pre-P310 gate booted it)."""
        literal = PUBLISHED_LITERALS[0]
        assert len(literal) >= 50
        assert not literal.startswith("django-insecure")
        with pytest.raises(ImproperlyConfigured):
            _boot_production_with(monkeypatch, literal)
