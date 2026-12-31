"""P336 / remediation-wave item D4 — the service profile's boot gates.

The audit finding (POSTURE-01 / 12-31_1 DEP-04 / 12-30_4 H-02, validated at
source): ``config/settings/service.py`` — the Docker/script API entrypoint
profile — ran ONLY its SECRET_KEY strength gate. It registered NONE of the
boot checks the production profile registers (``ledgersg.E095`` the runtime
DB role, ``E096`` the known-password refusal, ``W097`` the breach-corpus
knobs, ``E097`` the AP encryption key, ``E098`` the MFA encryption key,
``E099`` the WebAuthn RP pair, ``E100`` the MFA recovery pepper, ``E101``
the schema presence), and it inherited ``REQUIRE_FILING_MFA=False`` from the
base profile while production defaults the flag True. A container booting
``config.settings.service`` therefore passed ``manage.py check`` with a
superuser serving role, a published placeholder password, or the localhost
passkey pair — every posture production refuses.

The decided fix: the eight gates move VERBATIM into
``config/settings/boot_gates.py`` (they register themselves on import);
production AND service both star-import that module; service defaults
filing MFA ON through the blank-tolerant ``_config_bool`` reader, so a
non-strict deployment keeps the explicit opt-out (``REQUIRE_FILING_MFA=false``).

The contract this file pins (RED first, then GREEN):

- **Registration** — a fresh interpreter under the service profile carries
  the eight check functions in Django's check registry, each on the
  ``database`` tag (the channel production's gates ride).
- **Filing MFA** — the service profile answers True with no override and
  with a BLANK value, and False only on the explicit opt-out.
- **Production keeps its surface** — every name the standing gate tests
  import from ``config.settings.production`` (the eight checks, the private
  helpers the p310/p330/p333 tests read) is still importable from there and
  IS the shared module's object (one definition, two profiles).
- **The service key gate stays** — a weak SECRET_KEY still refuses the boot
  with ``ImproperlyConfigured`` (the P14/H-9 posture is not weakened).

Every profile-level assertion runs in a SUBPROCESS: the checks registry is
process-global, and this test process already imports the production
profile through other gate tests, so an in-process look would describe the
pytest process, not the service profile's own boot.
"""

from __future__ import annotations

import ast
import importlib
import os
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from types import ModuleType

BACKEND = Path(__file__).resolve().parents[2]
SERVICE_PROFILE = "config.settings.service"
# >= 50 chars, neither weak prefix (service.py's own gate), no denylisted
# literal (production's) — a key every profile boots on.
STRONG_KEY = "p336-d4-service-profile-boot-gate-key-" + "k" * 40

# The eight production boot gates, with the check id each one reports. The
# order is config/settings/boot_gates.py's own (production.py's before the
# move). The breach-corpus gate is WARNING-class — ``ledgersg.W097``.
EIGHT_GATES: tuple[tuple[str, str], ...] = (
    ("check_runtime_db_role", "ledgersg.E095"),
    ("check_runtime_db_known_password", "ledgersg.E096"),
    ("check_breach_corpus_knobs", "ledgersg.W097"),
    ("check_ap_encryption_key", "ledgersg.E097"),
    ("check_mfa_encryption_key", "ledgersg.E098"),
    ("check_webauthn_rp_pair", "ledgersg.E099"),
    ("check_mfa_recovery_pepper", "ledgersg.E100"),
    ("check_schema_presence", "ledgersg.E101"),
)
GATE_NAMES = tuple(name for name, _check_id in EIGHT_GATES)

# The private helpers and constants the gates close over. A star import
# carries only public names, so production.py must re-import these
# explicitly — the standing tests read them off the production module
# (test_key_custody_denylist_p310 / _dev_literal_denylist_p330 /
# _key_custody_whitespace_p333 / _known_role_password_p122 / _hardening_p264).
MOVED_HELPERS = (
    "_PUBLISHED_DEV_FERNET_KEYS",
    "_fernet_key_bytes",
    "_PUBLISHED_DEV_FERNET_KEY_BYTES",
    "_is_published_fernet_key",
    "_KNOWN_PLACEHOLDER_PASSWORD",
    "REQUIRED_SCHEMAS",
)

_BOOT = (
    "import os, django\n"
    f"os.environ.setdefault('DJANGO_SETTINGS_MODULE', {SERVICE_PROFILE!r})\n"
    "django.setup()\n"
)

# The task's own probe, verbatim: the check registry as a fresh service
# profile boot leaves it.
_REGISTRY_PROBE = _BOOT + (
    "from django.core.checks.registry import registry\n"
    "print(sorted(f.__name__ for f in registry.registered_checks))\n"
)

# The same registry, name → tags (the registration CHANNEL: a gate off the
# ``database`` tag would not ride production's check phase).
_TAGS_PROBE = _BOOT + (
    "from django.core.checks.registry import registry\n"
    "print(sorted((f.__name__, f.tags) for f in registry.registered_checks))\n"
)

_FLAG_PROBE = _BOOT + "from django.conf import settings\nprint(settings.REQUIRE_FILING_MFA)\n"


def _service_env(**overrides: str) -> dict[str, str]:
    """The subprocess environment for a service-profile boot.

    The invoking environment minus the three knobs under test
    (``DJANGO_SETTINGS_MODULE`` — pytest's own says ``testing`` — plus
    ``SECRET_KEY`` and ``REQUIRE_FILING_MFA``), then a strong SECRET_KEY and
    the caller's overrides. With no ``DJANGO_SETTINGS_MODULE`` in the
    environment the probe's own ``setdefault`` selects the service profile.
    """
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"DJANGO_SETTINGS_MODULE", "SECRET_KEY", "REQUIRE_FILING_MFA"}
    }
    env["SECRET_KEY"] = STRONG_KEY
    env.update(overrides)
    return env


def _run_probe(source: str, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-c", source],
        cwd=BACKEND,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )


def _last_stdout_line(proc: subprocess.CompletedProcess[str]) -> str:
    lines = [line for line in proc.stdout.splitlines() if line.strip()]
    assert lines, f"the probe printed nothing on stdout; stderr:\n{proc.stderr[-4000:]}"
    return lines[-1]


class TestTheServiceProfileRegistersTheBootGates:
    def test_the_eight_production_gates_are_registered_under_service(self) -> None:
        """THE row: the service profile's own boot registers every gate the
        production profile registers — a Docker/script API boot now runs the
        runtime-role, known-password, breach-corpus, envelope-key, RP-pair,
        recovery-pepper and schema-presence checks."""
        proc = _run_probe(_REGISTRY_PROBE, _service_env())
        assert proc.returncode == 0, (
            "the service profile must boot on a strong SECRET_KEY; stderr:\n"
            f"{proc.stderr[-4000:]}"
        )
        registered = set(ast.literal_eval(_last_stdout_line(proc)))
        missing = [name for name in GATE_NAMES if name not in registered]
        assert not missing, (
            "the service profile must register the production boot gates — "
            f"missing from the check registry: {missing} (registered: "
            f"{sorted(registered)})"
        )

    def test_each_gate_rides_the_database_tag(self) -> None:
        """The channel is part of the contract: each gate is registered on
        the ``database`` tag exactly as it is under production (a gate
        registered without it would skip the database check phase)."""
        proc = _run_probe(_TAGS_PROBE, _service_env())
        assert proc.returncode == 0, proc.stderr[-4000:]
        tags_by_name = dict(ast.literal_eval(_last_stdout_line(proc)))
        for name in GATE_NAMES:
            assert tuple(tags_by_name[name]) == ("database",), (
                f"{name} must ride the 'database' tag under the service "
                f"profile — got {tags_by_name.get(name)!r}"
            )


class TestFilingMfaDefaultsOnUnderService:
    @pytest.mark.parametrize(
        ("override", "expected"),
        [
            pytest.param(None, "True", id="no-env-override"),
            pytest.param("false", "False", id="explicit-opt-out"),
            pytest.param("", "True", id="blank-value"),
        ],
    )
    def test_require_filing_mfa(self, override: str | None, expected: str) -> None:
        """The service profile defaults filing MFA ON (the production
        posture — privileged statutory filing waits for the factor). A
        non-strict deployment keeps the EXPLICIT opt-out; a blank value is
        unset, never off (the P334/P335 blank-tolerant reader)."""
        env = _service_env() if override is None else _service_env(REQUIRE_FILING_MFA=override)
        proc = _run_probe(_FLAG_PROBE, env)
        assert proc.returncode == 0, proc.stderr[-4000:]
        assert _last_stdout_line(proc) == expected, (
            f"REQUIRE_FILING_MFA under config.settings.service with override "
            f"{override!r} must read {expected} — got {_last_stdout_line(proc)!r}"
        )


class TestProductionStillExportsTheGates:
    def test_every_moved_name_is_importable_from_production(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The move must not break a standing gate test: every check and
        private helper reads off ``config.settings.production`` still, and
        each IS the shared module's object (one definition, two profiles —
        never a second copy that could drift). Imported the way the p330 /
        p333 / p159 gate tests import it: cache cleared, a strong key in the
        environment, then a plain import."""
        for mod in list(sys.modules):
            if mod.startswith("config.settings"):
                del sys.modules[mod]
        monkeypatch.setenv("SECRET_KEY", STRONG_KEY)
        monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")

        boot_gates: ModuleType = importlib.import_module("config.settings.boot_gates")
        production: ModuleType = importlib.import_module("config.settings.production")

        for name in GATE_NAMES + MOVED_HELPERS:
            assert hasattr(production, name), (
                f"config.settings.production must keep exporting {name} — the "
                "standing gate tests import it from there"
            )
            assert getattr(production, name) is getattr(boot_gates, name), (
                f"{name} must be the shared boot-gates object, re-exported — "
                "not a second definition"
            )

    def test_production_keeps_its_own_secret_key_denylist(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The production SECRET_KEY gate is production's own (it predates
        the shared module and reads the profile's SECRET_KEY): its denylist
        stays defined in production.py and is NOT part of boot_gates."""
        for mod in list(sys.modules):
            if mod.startswith("config.settings"):
                del sys.modules[mod]
        monkeypatch.setenv("SECRET_KEY", STRONG_KEY)
        monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/1")

        boot_gates: ModuleType = importlib.import_module("config.settings.boot_gates")
        production: ModuleType = importlib.import_module("config.settings.production")

        assert hasattr(production, "_KNOWN_DEFAULT_KEYS")
        assert not hasattr(boot_gates, "_KNOWN_DEFAULT_KEYS")


class TestTheServiceKeyGateStays:
    @pytest.mark.parametrize(
        "weak_key",
        [
            pytest.param("django-secret-key-for-hf-space-1760000000", id="published-prefix"),
            pytest.param("short-service-key", id="too-short"),
        ],
    )
    def test_a_weak_secret_key_still_refuses_the_boot(self, weak_key: str) -> None:
        """The P14/H-9 posture survives the new gates: the service profile
        still exits non-zero with ``ImproperlyConfigured`` on a weak key."""
        proc = _run_probe(_BOOT + "print('BOOTED')\n", _service_env(SECRET_KEY=weak_key))
        assert proc.returncode != 0, (
            f"SECRET_KEY={weak_key!r} must not boot the service profile"
        )
        assert "ImproperlyConfigured" in proc.stderr, proc.stderr[-4000:]
        assert "SECRET_KEY" in proc.stderr, proc.stderr[-4000:]


class TestTheContainedStacksLoopbackPasskeyLane:
    """P336/D4 follow-through — the contained stack DECLARES its passkey
    posture instead of inheriting the dev default silently.

    The consequence of registering E099 for the service profile: the
    contained Docker stack (apps/backend/docker-compose.yml — loopback-
    bound, no browser caller by design) carries no RP pair in its env
    anchor, so base's documented localhost pair reaches the gate and the
    api's ``manage.py check && runserver`` command refuses to boot.

    The resolution keeps the gate honest. The stack declares its posture
    explicitly (``WEBAUTHN_CONTAINED_LOOPBACK=1`` in the compose anchor),
    and the gate answers a VISIBLE warning (``ledgersg.W099``) for the two
    dev-default refusals only — the split-brain pair stays an Error, a
    real pair boots clean, and nothing changes for production: that
    profile never binds the setting from the environment, so the variable
    is inert there and the production lane keeps its full Error.
    """

    _LANE_PROBE = (
        _BOOT + "from django.conf import settings\n"
        "print(settings.WEBAUTHN_CONTAINED_LOOPBACK)\n"
    )

    @pytest.mark.parametrize(
        ("override", "expected"),
        [
            pytest.param(None, "False", id="unset-is-strict"),
            pytest.param("1", "True", id="declared"),
            pytest.param("true", "True", id="declared-true"),
            pytest.param("0", "False", id="explicitly-off"),
            pytest.param("", "False", id="blank-is-strict"),
        ],
    )
    def test_the_service_profile_reads_the_declaration(
        self, override: str | None, expected: str
    ) -> None:
        """Unset or blank = the strict lane (the default); only an explicit
        truthy value declares the contained posture (the blank-tolerant
        ``_config_bool`` reader — a padded ``.env`` row never declares)."""
        env = (
            _service_env()
            if override is None
            else _service_env(WEBAUTHN_CONTAINED_LOOPBACK=override)
        )
        proc = _run_probe(self._LANE_PROBE, env)
        assert proc.returncode == 0, proc.stderr[-4000:]
        assert _last_stdout_line(proc) == expected, (
            f"WEBAUTHN_CONTAINED_LOOPBACK under config.settings.service with "
            f"override {override!r} must read {expected} — got "
            f"{_last_stdout_line(proc)!r}"
        )

    def test_the_contained_stack_declares_the_lane_in_its_env_anchor(self) -> None:
        """The contained stack's shared env anchor carries the declaration
        as a DEFAULT-ON interpolation (the DEBUG knob's shape): the file's
        default is the loopback-contained stack, and an operator who
        publishes the api for a browser flips it off and sets a real pair
        through a compose override file."""
        from tests.security.test_backend_docker_compose_truth_p336 import (
            _default,
            _env,
        )

        value = str(_env("api")["WEBAUTHN_CONTAINED_LOOPBACK"])
        assert _default(value, "LEDGERSG_DOCKER_WEBAUTHN_CONTAINED_LOOPBACK") == "1", (
            "the anchor must declare the contained passkey posture as "
            f"${{LEDGERSG_DOCKER_WEBAUTHN_CONTAINED_LOOPBACK:-1}} — got {value!r}"
        )

    @pytest.mark.parametrize(
        ("rp_id", "origin"),
        [
            pytest.param("localhost", "http://localhost:3000", id="the-dev-pair"),
            pytest.param("", "", id="unset"),
            pytest.param("localhost", "http://localhost:8000", id="plain-http-loopback"),
        ],
    )
    def test_the_declared_lane_answers_a_visible_warning(
        self, rp_id: str, origin: str
    ) -> None:
        """The two dev-default refusals become ONE visible warning — never
        silence: ``manage.py check`` prints it on every boot."""
        from django.core import checks
        from django.test import override_settings

        from config.settings import boot_gates

        with override_settings(WEBAUTHN_CONTAINED_LOOPBACK=True):
            result = boot_gates.check_webauthn_rp_pair(None, _rp_id=rp_id, _origin=origin)
        assert [item.id for item in result] == ["ledgersg.W099"], [
            (item.id, type(item).__name__) for item in result
        ]
        assert all(isinstance(item, checks.Warning) for item in result)
        assert "contained" in result[0].msg.lower(), result[0].msg

    def test_the_undeclared_lane_still_refuses(self) -> None:
        """Without the declaration the dev pair is the full boot Error (the
        P159 gate, unchanged)."""
        from django.core import checks
        from django.test import override_settings

        from config.settings import boot_gates

        with override_settings(WEBAUTHN_CONTAINED_LOOPBACK=False):
            result = boot_gates.check_webauthn_rp_pair(
                None, _rp_id="localhost", _origin="http://localhost:3000"
            )
        assert [item.id for item in result] == ["ledgersg.E099"]
        assert all(isinstance(item, checks.Error) for item in result)

    @pytest.mark.parametrize(
        ("rp_id", "origin"),
        [
            pytest.param(
                "app.ledgersg.example", "https://other.example", id="two-real-hosts"
            ),
            pytest.param(
                "localhost", "https://app.ledgersg.example", id="loopback-rp-real-origin"
            ),
            pytest.param(
                "app.ledgersg.example", "http://app.ledgersg.example", id="plain-http-real-host"
            ),
        ],
    )
    def test_a_mismatched_pair_stays_an_error_in_the_declared_lane(
        self, rp_id: str, origin: str
    ) -> None:
        """The declaration covers the loopback posture ONLY: a split pair,
        or a plain-http origin on a real host, is wrong everywhere."""
        from django.core import checks
        from django.test import override_settings

        from config.settings import boot_gates

        with override_settings(WEBAUTHN_CONTAINED_LOOPBACK=True):
            result = boot_gates.check_webauthn_rp_pair(
                None, _rp_id=rp_id, _origin=origin
            )
        assert [item.id for item in result] == ["ledgersg.E099"], [
            (item.id, type(item).__name__) for item in result
        ]
        assert all(isinstance(item, checks.Error) for item in result)

    def test_a_real_pair_boots_clean_in_the_declared_lane(self) -> None:
        from django.test import override_settings

        from config.settings import boot_gates

        with override_settings(WEBAUTHN_CONTAINED_LOOPBACK=True):
            result = boot_gates.check_webauthn_rp_pair(
                None,
                _rp_id="app.ledgersg.example",
                _origin="https://app.ledgersg.example",
            )
        assert result == []

    def test_only_the_service_profile_binds_the_declaration(self) -> None:
        """The production, development, testing and base profiles never bind
        the setting from the environment — the variable is inert there."""
        for name in ("base", "development", "testing", "production"):
            source = (BACKEND / "config" / "settings" / f"{name}.py").read_text(
                encoding="utf-8"
            )
            assert "WEBAUTHN_CONTAINED_LOOPBACK" not in source, (
                f"config/settings/{name}.py must not bind WEBAUTHN_CONTAINED_LOOPBACK — "
                "the contained-posture declaration is the service profile's alone"
            )
        service = (BACKEND / "config" / "settings" / "service.py").read_text(encoding="utf-8")
        assert "WEBAUTHN_CONTAINED_LOOPBACK" in service
