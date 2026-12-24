"""P289 Wave C — the machinery pre-flight + the auth seam + the
copy honesty (the plan: docs/REMEDIATION_PLAN_2026-12-22_P289.md
§1 Wave C).

L-2: apply_p288_rung.py applies its DDL BEFORE the already-ahead
check — re-running an old rung against a NEWER volume silently
narrows the action vocabulary and exits 0. The pre-flight version
gate reads the ledger first (the stamper's own conventions: the
version-tuple numeric comparison, the fresh-boot pass-through) and
skips the DDL on an already-ahead volume.

I-1: the sweep and the re-check compare the sid claim in two
different shapes (raw vs stringified) — one comparison shape
everywhere.

I-3/I-4: the copy honesty — the command's help discloses that
--verify COMPLETES interrupted publishes (a mutating reconciliation,
never a read-only walk), and _recover_archive's docstring notes the
org-row dependency.
"""

from __future__ import annotations

from datetime import UTC
from pathlib import Path
from typing import TYPE_CHECKING, Any
from uuid import uuid4

import pytest
from rest_framework_simplejwt.state import token_backend
from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
    OutstandingToken,
)

if TYPE_CHECKING:
    from apps.core.models import AppUser

from apps.core.services.auth_service import (
    _SWEEP_RECHECK_PASSES,
    _revoke_replayed_lineage,
)

pytestmark = pytest.mark.django_db

REPO_ROOT = (
    __file__.rsplit("/apps/backend/tests/", 1)[0]
)
RUNG_SCRIPT = REPO_ROOT + "/scripts/apply_p288_rung.py"
COMMAND_FILE = (
    REPO_ROOT
    + "/apps/backend/apps/core/management/commands/"
    + "retention_purge_admin.py"
)
SERVICE_FILE = (
    REPO_ROOT
    + "/apps/backend/apps/core/services/retention_service.py"
)


class TestTheRungPreflightGate:
    """L-2: the DDL never fires on an already-ahead volume."""

    def test_c1a_the_gate_precedes_the_ddl(self) -> None:
        """The source pin (the p286 d4 convention): the script reads
        the ledger BEFORE the DDL and skips on a newer rung.
        P298/Wave C re-aim: the gate is now the shared-module delegation
        (scripts/_rung_pre_flight.py — the numeric comparison form
        `_version_tuple` lives THERE)."""
        src = Path(RUNG_SCRIPT).read_text(encoding="utf-8")
        assert "from _rung_pre_flight import pre_flight_gate" in src, (
            "P298 re-aim: the gate rides the shared module (the "
            "inline duplication retired; behavior byte-preserved)"
        )
        shared_src = Path(
            RUNG_SCRIPT
        ).parent.joinpath("_rung_pre_flight.py").read_text(encoding="utf-8")
        assert "_version_tuple" in shared_src, (
            "the numeric comparison form (the stamper's own "
            "convention — '1.2.100' > '1.2.99' as tuples, never "
            "lexical text max) lives in the shared gate module"
        )
        gate_at = src.find("_pre_flight_gate")
        assert gate_at != -1, "the pre-flight gate must exist"
        assert gate_at < src.find("def apply("), (
            "the gate must be defined beside the apply path"
        )
        # the gate's call precedes the DDL's run inside apply()
        apply_at = src.find("def apply(")
        call_at = src.find("_pre_flight_gate(", apply_at)
        run_ddl_at = src.find('["-c", _RUNG_DDL]', apply_at)
        assert apply_at != -1 and call_at != -1 and run_ddl_at != -1
        assert call_at < run_ddl_at, (
            "the version gate must run BEFORE the DDL — an old rung "
            "re-run against a newer volume must skip, never narrow"
        )
        assert 'SystemExit(3)' in src, (
            "the all-skipped outcome is the typed already-ahead exit"
        )

    def test_c1b_the_tuple_comparison_is_numeric(self) -> None:
        """The gate's comparison form: '1.2.100' > '1.2.99' as
        tuples — the lexical text max would answer the opposite.
        P298/Wave C re-aim: the comparison lives in the shared gate
        module (the p288 wrapper delegates to it)."""
        import importlib.util

        shared = (
            Path(RUNG_SCRIPT).parent / "_rung_pre_flight.py"
        ).resolve()
        spec = importlib.util.spec_from_file_location(
            "_rung_pre_flight_p289", str(shared)
        )
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        assert mod._version_tuple("1.2.100") > mod._version_tuple("1.2.99")
        assert mod._version_tuple("1.2.99") == mod._version_tuple("1.2.99")


class TestTheSidNormalization:
    """I-1: one comparison shape everywhere — the net revocation of a
    non-string sid lineage is pinned through the normalization."""

    def _mint_lineage(self, user: AppUser, sid: Any) -> str:
        """An outstanding refresh token carrying the given sid claim
        (minted through the token backend, the c1a convention)."""
        from datetime import datetime

        token = str(token_backend.encode(
            {
                "token_type": "refresh",
                "exp": int(
                    datetime(
                        2030, 1, 1, tzinfo=UTC
                    ).timestamp()
                ),
                "jti": uuid4().hex,
                "user_id": str(user.id),
                "sid": sid,
            }
        ))
        OutstandingToken.objects.create(
            user=user, jti=uuid4().hex, token=token,
            expires_at=datetime(2030, 1, 1, tzinfo=UTC),
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
        )
        return token

    def test_c2a_a_non_string_sid_replay_still_kills_the_lineage(
        self, test_user: Any
    ) -> None:
        """The seam's own contract decodes the replayed token RAW
        (verify=False — the sid claim is whatever the token carries):
        a replayed token whose sid is the INT 42 with an outstanding
        sibling whose sid is the STRING "42" is ONE logical lineage —
        the raw comparison misses it in BOTH loops today (the initial
        "42"==42 is False; the re-check "42"==42 is False)."""
        replayed = self._mint_lineage(test_user, 42)  # the int claim
        sibling = self._mint_lineage(test_user, "42")  # the str twin

        revoked = _revoke_replayed_lineage(replayed)

        assert revoked >= 1
        assert BlacklistedToken.objects.filter(
            token__token=sibling
        ).exists(), (
            "the non-string sid replay still kills the WHOLE lineage "
            "— one comparison shape everywhere (str on both sides)"
        )

    def test_c2b_the_recheck_cap_still_binds(self) -> None:
        """The standing cap pin (the c1b control) — the normalization
        refactor never touches the loop bound."""
        assert _SWEEP_RECHECK_PASSES == 3


class TestTheCopyHonesty:
    """I-3/I-4: the operator-facing copy tells the truth."""

    def test_c3a_the_help_discloses_the_mutating_reconciliation(
        self,
    ) -> None:
        src = Path(COMMAND_FILE).read_text(encoding="utf-8")
        assert "MUTATING reconciliation" in src, (
            "--verify COMPLETES interrupted publishes — the help must "
            "say so (never a read-only walk)"
        )

    def test_c3b_the_docstring_notes_the_org_dependency(self) -> None:
        src = Path(SERVICE_FILE).read_text(encoding="utf-8")
        assert "org" in src and "hard-deleted" in src, (
            "the recovery audit row anchors on the living org — a "
            "hard-deleted org is the permanent errors-arm shape"
        )
