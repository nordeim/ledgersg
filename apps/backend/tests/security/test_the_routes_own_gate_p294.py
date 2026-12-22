"""P294/Wave C — the refresh route's own gate (the P293 audit folds).

The P293 changeset's fresh-eyes audit (the standing self-audit
mandate over commit f35c116b) found the wave's lawful-claim gates
protected exactly the two WRITERS (the replay sweep and the logout
fence) — the refresh ROUTE's own non-replay path still reached the
fence read and the user lookup with the RAW user_id claim, answering
the unhandled 500 class the wave's own title targeted. This file
pins the route-level closure (F-1) and the two comparison-shape
folds (F-2 bool sids, F-5 the stamper's --applied-by literal).
"""

from __future__ import annotations

import os
import subprocess
import sys
import uuid as uuid_module
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

if TYPE_CHECKING:
    from apps.core.models import AppUser

BACKEND = Path(__file__).resolve().parents[2]
REPO_ROOT = __file__.rsplit("/apps/backend/tests/", 1)[0]
STAMPER = Path(REPO_ROOT) / "scripts" / "_stamp_schema_rung.py"


def _mint_refresh(test_user: AppUser, *, sid: Any, user_id: Any = None) -> str:
    """A signature-valid refresh token carrying an explicit sid and
    user_id claim pair (the p293 b-series shape — the falsy-twin
    classes the platform's own mint never produces)."""
    from rest_framework_simplejwt.state import token_backend
    from rest_framework_simplejwt.token_blacklist.models import OutstandingToken

    jti = uuid_module.uuid4().hex
    token = str(token_backend.encode({
        "token_type": "refresh",
        "exp": int(datetime(2030, 1, 1, tzinfo=UTC).timestamp()),
        "iat": int(datetime(2026, 1, 1, tzinfo=UTC).timestamp()),
        "jti": jti,
        "sid": sid,
        "user_id": (
            str(test_user.id) if user_id is None else user_id
        ),
    }))
    OutstandingToken.objects.create(
        user=test_user, jti=jti, token=token,
        expires_at=datetime(2030, 1, 1, tzinfo=UTC),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    return token


@pytest.mark.django_db
class TestTheRoutesOwnGateP294:
    """F-1: the falsy-user_id 500 class closed at the ROUTE's own
    boundary — the typed refusal precedes the fence read and the user
    lookup (the b4-twin that drives refresh_access_token directly,
    never the sweep)."""

    def test_c1_a_falsy_user_id_answers_the_typed_refusal(
        self, test_user: AppUser
    ) -> None:
        """user_id='' (present, falsy, not a UUID): pre-P294 the fence
        read filtered SessionRevoke with the RAW claim and answered an
        unhandled django ValidationError (a 500 on the refresh route);
        the route's own typed refusal is the fixed platform message."""
        from apps.core.services.auth_service import refresh_access_token
        from common.exceptions import ValidationError

        token = _mint_refresh(test_user, sid="abc", user_id="")
        with pytest.raises(ValidationError) as exc_info:
            refresh_access_token(token)
        assert "Invalid or expired refresh token" in str(exc_info.value), (
            "the route's own typed message — never the ORM's raw "
            "ValidationError (the 500 class the P293 title targeted)"
        )

    def test_c1b_an_int_zero_user_id_answers_the_typed_refusal(
        self, test_user: AppUser
    ) -> None:
        """The int-0 twin: the UUIDField coercion raises AttributeError
        pre-P294 — the same unhandled 500 class, closed at the seam."""
        from apps.core.services.auth_service import refresh_access_token
        from common.exceptions import ValidationError

        token = _mint_refresh(test_user, sid="abc", user_id=0)
        with pytest.raises(ValidationError) as exc_info:
            refresh_access_token(token)
        assert "Invalid or expired refresh token" in str(exc_info.value)

    def test_c1c_a_lawful_token_still_rotates(
        self, test_user: AppUser
    ) -> None:
        """The control: the gate never weakens a lawful rotation — the
        platform's own minted pair passes untouched."""
        from apps.core.services.auth_service import refresh_access_token

        token = _mint_refresh(test_user, sid="lawful-sid")
        payload = refresh_access_token(token)
        assert "access" in payload

    def test_c2_a_bool_sid_is_not_a_rowable_lineage_key(self) -> None:
        """F-2: `isinstance(True, int)` is True, so the pre-P294
        `_fence_sid_is_rowable` recorded fence rows with sid='True'/
        'False' from a foreign mint — a bool claim is not a lineage
        key."""
        from apps.core.services.auth_service import _fence_sid_is_rowable

        assert _fence_sid_is_rowable(True) is False, (
            "a JSON bool claim must never form a fence row"
        )
        assert _fence_sid_is_rowable(False) is False
        # the lawful shapes stay rowable (the control)
        assert _fence_sid_is_rowable("abc") is True
        assert _fence_sid_is_rowable(0) is True
        assert _fence_sid_is_rowable("x" * 64) is True
        # the unlawful shapes stay refused (the control)
        assert _fence_sid_is_rowable("x" * 65) is False
        assert _fence_sid_is_rowable({"a": 1}) is False


class TestTheAppliedByShapeP294:
    """F-5: the stamper's --applied-by is the one remaining
    operator-supplied literal f-string-interpolated into the stamp
    SQL — the typed shape-check joins the argv seam's own refusal
    family (the P293 canonical-triplet gate closed the version
    completely; the provenance column gets the same discipline)."""

    def test_c5_a_malformed_applied_by_answers_the_typed_refusal(
        self,
    ) -> None:
        """A value carrying quote/space characters (the SQL-injection
        shape) answers the typed refusal naming the flag — BEFORE any
        database is touched (the same read order the P293 a-series
        pinned for the dangling flags)."""
        proc = subprocess.run(
            [
                sys.executable, str(STAMPER),
                "--applied-by", "bad value'; DROP TABLE x; --",
                "--rung-version", "1.2.100",
            ],
            capture_output=True, text=True, check=False,
            env={**os.environ, "PGPASSWORD": "x"},
        )
        assert proc.returncode != 0, (
            "a malformed --applied-by value must refuse"
        )
        assert "--applied-by" in (proc.stderr + proc.stdout), (
            "the typed refusal NAMES the flag the operator malformed"
        )
        assert "Traceback" not in proc.stderr, (
            "never a raw traceback on a statutory record"
        )

    def test_c5b_every_in_family_literal_passes_the_shape(self) -> None:
        """The control: every applied_by the family actually writes
        (the apply scripts' own labels, the schema's FRESH-BOOT and
        STANDALONE-UPGRADE provenance words, the runner's
        mirror-initdb) matches the shape — the gate refuses nothing
        lawful."""
        import re

        pattern = re.compile(r"^[A-Za-z0-9._:-]{1,100}$")
        for lawful in (
            "apply_p244_rung",
            "apply_p294_rung",
            "FRESH-BOOT",
            "STANDALONE-UPGRADE",
            "fresh-boot",
            "manual",
            "mirror-initdb",
            "test_audit",
            "a" * 100,
        ):
            assert pattern.match(lawful), (
                f"the shape-check must pass the family's own value: {lawful}"
            )
        for unlawful in (
            "bad value",
            "x'; DROP TABLE t; --",
            "",
            "a" * 101,
            "inject\tion",
        ):
            assert not pattern.match(unlawful), (
                f"the shape-check must refuse: {unlawful!r}"
            )
