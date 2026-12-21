"""P286 Wave B — the replay revocation's availability (the P285/C1
self-audit; ``docs/REMEDIATION_PLAN_2026-12-22_P286.md`` §1 Wave B, §3
decision 2).

The P285 shape coupled the protective revocation to audit-writer
availability: ``AuditEventLog.emit(..., critical=True)`` sat INSIDE the
sweep's ``transaction.atomic()`` and re-raises on failure — an
audit-writer outage (disk full, the append trigger refusing, a
serialization failure) rolled back the fence row AND the sweep, and the
exception escaped the refresh view as a 500 (it catches only
``ValidationError``). The family survived exactly when the operator
could not see why.

The fix (§3 decision 2 — a documented, seam-scoped deviation from the
P126 same-transaction doctrine): the fence row + lineage sweep commit
in their own atomic; the CRITICAL audit row lands AFTER the sweep in
its own atomic whose failure is caught, CRITICAL-logged, and never
rolls back the sweep or 500s the refresh. The reasoning: SimpleJWT's
own blacklist already guarantees the 401 for the presented token; the
sweep is the ADDED protection (the family's death); refusing both to
preserve a log row inverts the priority — a security control is not an
availability sacrifice for an audit trail whose facts (the fence row)
are themselves durable evidence.
"""

from __future__ import annotations

import base64
import json
import uuid
from typing import Any

import pytest

from apps.core.models import AppUser

pytestmark = pytest.mark.django_db


def _user(email: str) -> AppUser:
    from django.utils import timezone as dj_tz

    return AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P286 {email}",
        is_active=True,
        email_verified_at=dj_tz.now(),  # P197: the refresh gate
    )


def _sid_of(raw_refresh: str) -> str:
    payload = raw_refresh.split(".")[1]
    payload += "=" * (-len(payload) % 4)
    import typing

    claims: dict[str, Any] = typing.cast(
        "dict[str, Any]", json.loads(base64.urlsafe_b64decode(payload))
    )
    return str(claims["sid"])


def _lineage_refresh(user: AppUser, sid: str) -> str:
    from rest_framework_simplejwt.tokens import RefreshToken

    token = RefreshToken.for_user(user)
    token["sid"] = sid
    return str(token)


class TestTheRevocationsAuditOutageAvailability:
    def test_b1_the_family_dies_even_when_the_audit_writer_is_down(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The outage exhibit: every audit emit raises; the replay must
        STILL answer the typed refusal, the fence row must SURVIVE
        (committed past the outage), and the newest rotated token must
        be dead (the family died despite the outage).

        The CRITICAL-log probe rides the MODULE'S OWN logger reference
        (the p103/p188 house-idiom — ``monkeypatch.setattr(module,
        'logger', probe)``): a sibling test's mid-suite logging
        reconfiguration (the testing profile's LOGGING dict carries
        ``disable_existing_loggers: True``) orphans the configured
        logger tree, so a caplog capture finds nothing in the
        full-family run though it passes isolated — the module
        attribute is the only seam a re-configured tree cannot cut."""
        import logging

        from apps.core.models import AuditEventLog, SessionRevoke
        from apps.core.services import auth_service
        from apps.core.services.auth_service import refresh_access_token
        from common.exceptions import ValidationError

        captured: list[logging.LogRecord] = []

        class _Probe(logging.Handler):
            def emit(self, record: logging.LogRecord) -> None:
                captured.append(record)

        probe = logging.getLogger("p286.replay.outage.probe")
        probe.handlers.clear()
        probe.addHandler(_Probe())
        probe.setLevel(logging.CRITICAL)
        probe.propagate = False
        monkeypatch.setattr(auth_service, "logger", probe)

        user = _user("outage-a@p286.example.com")
        sid = uuid.uuid4().hex
        r1 = _lineage_refresh(user, sid)

        rotated = refresh_access_token(r1)
        r2 = rotated["refresh"]
        assert _sid_of(r2) == sid

        # THE OUTAGE — every emit raises (disk full / trigger refusal /
        # serialization failure — the audit writer is DOWN)
        def _writer_down(*_args: Any, **_kwargs: Any) -> None:
            raise RuntimeError("audit writer outage (disk full)")

        monkeypatch.setattr(
            AuditEventLog, "emit", staticmethod(_writer_down)
        )

        # the REPLAY under the outage — the typed refusal, never a
        # 500 (the pre-P286 shape let the emit's RuntimeError escape
        # the sweep's atomic and the view's catch)
        with pytest.raises(ValidationError):
            refresh_access_token(r1)

        # (1) the fence row SURVIVED the outage (the sweep committed —
        # the emit's failure rolled back nothing)
        fence = SessionRevoke.objects.filter(user=user, sid=sid).first()
        assert fence is not None, (
            "P286 B1: the fence row died with the audit writer — the "
            "revocation was traded for a log line"
        )
        assert fence.reason == "REPLAY"

        # (2) the outage was CRITICAL-logged (the operator's evidence)
        critical_records = [
            r
            for r in captured
            if r.levelno >= logging.ERROR and "audit" in r.getMessage().lower()
        ]
        assert critical_records, (
            "the audit-writer outage must be CRITICAL-logged (the "
            "emit failure is the operator's reconciliation signal)"
        )

        # (3) the family died anyway — the newest rotated token is
        # refused (at the fence: the cross-artifact kill the sweep
        # committed past the outage)
        with pytest.raises(ValidationError):
            refresh_access_token(r2)

    def test_b2_the_happy_path_audit_row_still_lands(self) -> None:
        """The doctrine's other arm: with the writer HEALTHY, the
        CRITICAL audit row still lands (the restructure changed the
        ordering, not the artifact)."""
        from apps.core.models import AuditEventLog, SessionRevoke
        from apps.core.services.auth_service import refresh_access_token
        from common.exceptions import ValidationError

        user = _user("outage-b@p286.example.com")
        sid = uuid.uuid4().hex
        r1 = _lineage_refresh(user, sid)
        rotated = refresh_access_token(r1)
        del rotated

        with pytest.raises(ValidationError):
            refresh_access_token(r1)

        assert SessionRevoke.objects.filter(
            user=user, sid=sid, reason="REPLAY"
        ).exists()
        row = (
            AuditEventLog.objects.filter(
                user_id=user.id,
                action="LOGOUT",
                entity_schema="core",
                entity_table="app_user",
            )
            .order_by("-id")
            .first()
        )
        assert row is not None, "the healthy-writer audit row must land"
        import typing

        new_data = typing.cast("dict[str, Any]", row.new_data)
        assert new_data["operation"] == "REFRESH_REPLAY_LINEAGE_REVOKED"
        assert new_data["sid"] == sid
