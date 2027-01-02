"""P351 — the contained backend stack's MFA enrolment truth (the fresh
audit's find) + the register's MFAA-09 docstring truth.

**The find (the P336/D4 deliverable audited fresh at P351):** the
contained backend stack's ``backend-env`` anchor sets NEITHER
``MFA_ENCRYPTION_KEY`` NOR ``MFA_RECOVERY_PEPPER`` — so
``begin_enrollment`` dies at ``seal()`` (``_fernet()`` fails closed on
an empty key, the typed envelope error) and, since P350's
serving-posture mint gate, ``confirm_enrollment`` would refuse with
``mfa_recovery_pepper_required``. The stack that promises
agent-interactive MFA could never complete a single enrolment; the
E098/E100 boot gates never caught it because both are rows-present
windows and a fresh database holds no rows.

The closure: the orchestrator's ``ensure_docker_env`` mints BOTH keys
(the SECRET_KEY pattern) and idempotently appends them to an existing
``.docker.env``; the compose carries both as ``${VAR:?…}`` REQUIRED
rows. The enforcement chain — compose refuses unset/empty, E098
refuses a set-but-invalid Fernet key at boot, E100 refuses a weak
pepper at boot — is airtight without a new health probe.

**MFAA-09 (the register's Informational row):** the ``deactivate``
docstring claimed the platform's model is "ONE factor per user … no
second factor can remain" — false: ``begin_registration`` carries no
anti-coexistence guard, so a confirmed-TOTP user CAN hold a live
passkey. The BEHAVIOR (the P190 step-up demand) is the stricter
posture and never weakens; only the doc's justification lied.
"""

from __future__ import annotations

import re
import subprocess  # noqa: S403 — the repo's own orchestrator recipe, trusted
from pathlib import Path
from typing import Any

import yaml
from django.test import TestCase

BACKEND = Path(__file__).resolve().parents[2]  # apps/backend

COMPOSE = BACKEND / "docker-compose.yml"
ORCHESTRATOR = BACKEND / "backend_api_service_docker.sh"
BOOT_GATES = BACKEND / "config" / "settings" / "boot_gates.py"
MFA_SERVICE = BACKEND / "apps" / "core" / "services" / "mfa_service.py"

FERNET_VAR = "LEDGERSG_DOCKER_MFA_ENCRYPTION_KEY"
PEPPER_VAR = "LEDGERSG_DOCKER_MFA_RECOVERY_PEPPER"


def _env(name: str = "api") -> dict[str, Any]:
    """The api service's resolved environment (the YAML merge key pulls
    in the shared backend-env anchor)."""
    compose: dict[str, Any] = yaml.safe_load(COMPOSE.read_text(encoding="utf-8"))
    services: dict[str, Any] = compose["services"]
    environment: dict[str, Any] = services[name]["environment"]
    return environment


def _orchestrator() -> str:
    return ORCHESTRATOR.read_text(encoding="utf-8")


def _mint_command(var: str) -> str:
    """The ``$(...)`` command inside the orchestrator's fresh-mint line
    for ``var`` — the recipe AS WRITTEN (never a re-typed copy)."""
    src = _orchestrator()
    line = re.search(rf'echo "{var}=\$\(([^)]*)\)', src)
    assert line is not None, (
        f"the orchestrator's fresh-mint block must mint {var} "
        "(the P351 contained-stack enrolment closure)"
    )
    return line.group(1)


def _run_recipe(command: str) -> str:
    """Execute a mint recipe exactly as bash would (the orchestrator's
    own idiom) and return its stripped stdout."""
    proc = subprocess.run(  # noqa: S603 — the repo's own recipe, trusted
        ["bash", "-c", command],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    assert proc.returncode == 0, f"the recipe must run: {proc.stderr}"
    return proc.stdout.strip()


class TestTheComposeEnvRowsP351(TestCase):
    def test_both_mfa_keys_are_required_env_rows(self) -> None:
        """The backend-env anchor carries BOTH keys as compose REQUIRED
        interpolations — ``up`` without them fails fast (the SECRET_KEY
        shape), never the fail-closed enrolment at first use."""
        env = _env()
        for setting, var in (
            ("MFA_ENCRYPTION_KEY", FERNET_VAR),
            ("MFA_RECOVERY_PEPPER", PEPPER_VAR),
        ):
            value = env.get(setting)
            assert isinstance(value, str) and value, (
                f"the compose's backend-env must carry {setting} — the "
                "contained stack's MFA enrolment is fail-closed without "
                "it (seal() dies on the empty key; the P350 mint gate "
                "refuses the un-peppered confirm)"
            )
            pattern = r"\$\{" + re.escape(var) + r":\?[^}]*\}"
            assert re.search(pattern, value) is not None, (
                f"{setting} must be the REQUIRED interpolation "
                f"${{{var}:?…}} — an optional row lets the stack boot "
                "into the fail-closed enrolment silently"
            )


class TestTheOrchestratorMintP351(TestCase):
    def test_the_fresh_mint_block_carries_both_rows(self) -> None:
        """A FRESH .docker.env gains both keys (the P95 secrets-mint
        pattern — nothing interactive, nothing published)."""
        src = _orchestrator()
        for var in (FERNET_VAR, PEPPER_VAR):
            assert re.search(rf'echo "{var}=\$\(', src) is not None, (
                f"ensure_docker_env's fresh-mint block must mint {var} "
                "(the P351 contained-stack enrolment closure)"
            )

    def test_missing_rows_are_appended_to_an_existing_file(self) -> None:
        """The idempotent append: a pre-P351 .docker.env (which cannot
        hold sealed TOTP rows — the seal itself was impossible) gains
        the two keys on the next orchestrator run, no ``reinit``, no
        volume loss."""
        src = _orchestrator()
        assert "ensure_mfa_env_rows" in src, (
            "the orchestrator must carry the idempotent "
            "ensure_mfa_env_rows helper (append-not-reinit)"
        )
        assert re.search(rf'echo "{FERNET_VAR}=', src) is not None, (
            "the append helper must write the Fernet key row"
        )
        assert re.search(rf'echo "{PEPPER_VAR}=', src) is not None, (
            "the append helper must write the pepper row"
        )

    def test_the_fernet_recipe_produces_a_key_cryptography_accepts(self) -> None:
        """The behavioural proof: the recipe AS WRITTEN in the
        orchestrator mints a key the cryptography library's own Fernet
        constructor accepts (urlsafe-b64 of exactly 32 bytes, padding
        kept)."""
        from cryptography.fernet import Fernet

        key = _run_recipe(_mint_command(FERNET_VAR))
        Fernet(key)  # raises on any invalid shape — the E098 boot check

    def test_the_pepper_recipe_clears_the_e100_floor(self) -> None:
        """The pepper recipe AS WRITTEN clears E100's 32-char entropy
        floor (the boot gate's own strength arm)."""
        pepper = _run_recipe(_mint_command(PEPPER_VAR))
        assert len(pepper) >= 32, (
            f"the minted pepper is {len(pepper)} chars — E100's floor "
            "is 32 (the boot gate would refuse the stack)"
        )


class TestTheBootChainP351(TestCase):
    def test_the_boot_gates_close_the_runtime_gaps(self) -> None:
        """The chain that makes the compose rows airtight at boot:
        E098 refuses a SET-but-invalid Fernet key (not just a missing
        one); E100 refuses a weak pepper. With compose refusing
        unset/empty, no malformed value reaches the first enrolment."""
        gates = BOOT_GATES.read_text(encoding="utf-8")
        assert "MFA_ENCRYPTION_KEY is set but is not a valid Fernet" in gates, (
            "E098's set-key format check must stay (the chain's "
            "format leg — a garbage Fernet key would otherwise pass "
            "boot and die confusingly at the first seal)"
        )
        assert "MFA_RECOVERY_PEPPER is too weak" in gates, (
            "E100's strength arm must stay (the chain's entropy leg)"
        )


class TestTheDeactivateDocstringP351(TestCase):
    """MFAA-09: the docstring's factor-model truth (the behaviour — the
    P190 step-up demand — is the stricter posture and never changes)."""

    def test_the_one_factor_claim_is_gone(self) -> None:
        src = MFA_SERVICE.read_text(encoding="utf-8")
        body = src.split("def deactivate")[1].split("\ndef ")[0]
        assert "ONE factor per user" not in body, (
            "the deactivate docstring must not claim ONE factor per "
            "user — a confirmed-TOTP user CAN hold a live passkey "
            "(begin_registration has no anti-coexistence guard; the "
            "uq_totp_device_live index constrains TOTP rows only)"
        )
        assert "no second factor can remain" not in body

    def test_the_docstring_acknowledges_coexistence(self) -> None:
        src = MFA_SERVICE.read_text(encoding="utf-8")
        body = src.split("def deactivate")[1].split("\ndef ")[0]
        assert "coexist" in body, (
            "the corrected docstring must acknowledge that TOTP and a "
            "passkey coexist — and that the step-up window (the factor "
            "being disabled) is the demand that holds either way"
        )
