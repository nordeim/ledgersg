"""P234 / Leg A — the webauthn-ratelimit env-seam family (the
fresh-eyes audit's Y12; the plan:
``docs/REMEDIATION_PLAN_2026-12-16_P234.md``).

The pre-fix posture (confirmed at source this session):
``apps/backend/.env.example`` documents ``WEBAUTHN_RATELIMIT_IP`` /
``WEBAUTHN_RATELIMIT_USER`` as template rows, but the settings
HARDCODE the values (``base.py`` "10/minute"/"5/minute";
``development.py`` "60/minute" both) — setting the rows in ``.env``
does nothing (the rows imply an operability they do not have).

The fix this wave (the P215/CR pattern): both profiles wire the pair
through ``config()`` with TODAY's literals as the defaults —
default-parity by construction (the canonical/CI/docker behaviour is
unchanged: env unset, byte-identical values), the operator's env
honoured when set. The template's inert rows retire to
commented-out optional-knob shape (the template's own convention for
optional knobs — the canonical ``cp .env.example .env`` copy flow
must never silently tighten the dev profile's e2e budgets).

This suite pins the seam to its default-parity contract (the
p215/CR evaluation method): the seam present (the source pin), the
env-unset value byte-identical to today's literal (subprocess,
chain-aware per the p215 re-scope lesson — the ``.env`` row wins
when a host deliberately carries one), and the env-set value
honouring the operator's env (the honour proof).
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

from django.test import SimpleTestCase

BACKEND = Path(__file__).resolve().parents[2]
BASE_PY = BACKEND / "config" / "settings" / "base.py"
DEV_PY = BACKEND / "config" / "settings" / "development.py"
BACKEND_ENV = BACKEND / ".env"

# today's literals (the default-parity contract): base and dev
_BASE_IP = "10/minute"
_BASE_USER = "5/minute"
_DEV_IP = "60/minute"
_DEV_USER = "60/minute"

_PROBE = (
    "import django; django.setup(); "
    "from django.conf import settings; "
    "print(settings.WEBAUTHN_RATELIMIT_IP, settings.WEBAUTHN_RATELIMIT_USER)"
)


def _env_row(var: str) -> str | None:
    """The ``apps/backend/.env`` row for var, when the host carries
    one (the p215 re-scope lesson: the parity control expects what
    the host chain resolves — the .env row when present, else the
    code default)."""
    if not BACKEND_ENV.exists():
        return None
    match = re.search(rf"^{var}=(\S*)", BACKEND_ENV.read_text(encoding="utf-8"), re.M)
    return match.group(1) if match and match.group(1) else None


def _probe_settings(module: str, env_extra: dict[str, str] | None = None) -> tuple[str, str]:
    """Load the given settings module in a scrubbed subprocess and
    return the resolved (IP, USER) pair."""
    env = dict(os.environ)
    env["DJANGO_SETTINGS_MODULE"] = module
    env.pop("WEBAUTHN_RATELIMIT_IP", None)
    env.pop("WEBAUTHN_RATELIMIT_USER", None)
    if env_extra:
        env.update(env_extra)
    result = subprocess.run(
        [sys.executable, "-c", _PROBE],
        capture_output=True,
        text=True,
        cwd=BACKEND,
        env=env,
    )
    assert result.returncode == 0, (
        f"the subprocess probe failed on {module}: "
        f"{result.stderr[-500:]}"
    )
    ip, user = result.stdout.split()
    return ip, user


class TestWebauthnRatelimitSeamP234(SimpleTestCase):
    """The seam's default-parity contract (the p215/CR shape)."""

    def test_s1_base_default_parity(self) -> None:
        """Env unset (and no deliberate .env row) → the base profile
        resolves today's byte-identical literals — the canonical
        production/CI/docker behaviour unchanged by construction."""
        ip, user = _probe_settings("config.settings.base")
        row_ip = _env_row("WEBAUTHN_RATELIMIT_IP")
        row_user = _env_row("WEBAUTHN_RATELIMIT_USER")
        expected_ip = row_ip if row_ip is not None else _BASE_IP
        expected_user = row_user if row_user is not None else _BASE_USER
        assert (ip, user) == (expected_ip, expected_user), (
            "the base profile's env-unset webauthn budgets must stay "
            f"byte-identical to the literals ({_BASE_IP}/{_BASE_USER}; a "
            f"deliberate .env row wins) — found {ip}/{user}"
        )

    def test_s2_dev_default_parity(self) -> None:
        """Env unset (and no deliberate .env row) → the development
        profile resolves today's byte-identical relaxed budgets (the
        e2e suite's own posture) — unchanged by construction."""
        ip, user = _probe_settings("config.settings.development")
        row_ip = _env_row("WEBAUTHN_RATELIMIT_IP")
        row_user = _env_row("WEBAUTHN_RATELIMIT_USER")
        expected_ip = row_ip if row_ip is not None else _DEV_IP
        expected_user = row_user if row_user is not None else _DEV_USER
        assert (ip, user) == (expected_ip, expected_user), (
            "the dev profile's env-unset webauthn budgets must stay "
            f"byte-identical to the literals ({_DEV_IP}/{_DEV_USER}; a "
            f"deliberate .env row wins) — found {ip}/{user}"
        )

    def test_s3_the_seam_honours_the_env(self) -> None:
        """The honour proof: a fresh settings load with
        ``WEBAUTHN_RATELIMIT_IP`` set produces the env value (the
        seam the template's rows always implied — pre-fix: the
        settings hardcode the pair and the env does nothing)."""
        ip, _user = _probe_settings(
            "config.settings.development",
            env_extra={"WEBAUTHN_RATELIMIT_IP": "7/minute"},
        )
        assert ip == "7/minute", (
            "the webauthn rate budget must honour the env knob when set "
            f"— expected 7/minute, found {ip}"
        )

    def test_s4_the_seam_is_present_at_source(self) -> None:
        """The p18 source-pin: both profiles carry the ``config()``
        seam with today's literals as the defaults (the CR-1
        hardcode-over-env shape is dead). The ``str()`` wrap is the
        mypy-shape (decouple's untyped ``config()`` returns Any — the
        bare return in ``config/ratelimits.py`` would trip the
        product ratchet's no-any-return row)."""
        base_text = BASE_PY.read_text(encoding="utf-8")
        dev_text = DEV_PY.read_text(encoding="utf-8")
        assert re.search(
            r'WEBAUTHN_RATELIMIT_IP = str\(config\(\s*"WEBAUTHN_RATELIMIT_IP",'
            r'\s*default="10/minute"',
            base_text,
        ), "base.py must wire the IP knob through config() with today's literal default"
        assert re.search(
            r'WEBAUTHN_RATELIMIT_USER = str\(config\(\s*"WEBAUTHN_RATELIMIT_USER",'
            r'\s*default="5/minute"',
            base_text,
        ), "base.py must wire the USER knob through config() with today's literal default"
        assert re.search(
            r'WEBAUTHN_RATELIMIT_IP = str\(\s*_cors_config\(\s*"WEBAUTHN_RATELIMIT_IP",'
            r'\s*default="60/minute"',
            dev_text,
        ), "development.py must wire the IP knob with today's dev literal default"
        assert re.search(
            r'WEBAUTHN_RATELIMIT_USER = str\(\s*_cors_config\(\s*"WEBAUTHN_RATELIMIT_USER",'
            r'\s*default="60/minute"',
            dev_text,
        ), "development.py must wire the USER knob with today's dev literal default"
