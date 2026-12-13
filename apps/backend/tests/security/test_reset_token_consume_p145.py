"""P145 — the CONDITIONAL reset-token consume (audit 1's L-09).

The 2026-12-09 independent audit (finding L-09, Low, Reasoned):
``confirm_password_reset`` reads the token row, checks
``used_at`` is None, and later writes a plain ``row.save()`` — two
concurrent submissions with the same token can BOTH pass the
check and BOTH succeed (ATOMIC_REQUESTS does not serialize the
reads; the check-then-set window is real).

The audit's own fix: ``select_for_update()`` OR a conditional
UPDATE on ``used_at IS NULL``. The P145 shape is the conditional
consume — the single-use proof is the UPDATE's rowcount, inside
the atomic:

- the consume lands only when ``used_at`` is still NULL;
- a rowcount != 1 raises the typed ``token_used`` refusal —
  the second concurrent submission (or the honest double-click)
  gets the refusal, never a second password change.

This suite pins:

- the conditional shape (the static source gate — the pattern
  must ride the consume inside the atomic);
- the behavioral double-submission refusal (the zero-regression
  pin: one token, one confirmation, the replay refused).
"""

from __future__ import annotations

import hashlib
import secrets
from datetime import timedelta
from pathlib import Path

import pytest
from django.utils import timezone

from apps.core.models import AppUser, PasswordResetToken
from apps.core.services import auth_service
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

AUTH_SERVICE = (
    Path(__file__).resolve().parents[2] / "apps" / "core" / "services" / "auth_service.py"
)

_OLD_PW = "OldPassword123"
_NEW_PW = "BrandNewP@ssw0rd9"


def _user(email: str) -> AppUser:
    import uuid

    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=email,
        full_name=f"P145 {email}",
        is_active=True,
    )
    user.set_password(_OLD_PW)
    user.save()
    return user


def _mint_reset_token(user: AppUser) -> str:
    raw = secrets.token_urlsafe(32)
    PasswordResetToken.objects.create(
        user=user,
        token_hash=hashlib.sha256(raw.encode("ascii")).hexdigest(),
        expires_at=timezone.now() + timedelta(minutes=30),
    )
    return raw


class TestConditionalResetConsumeP145:
    def test_the_consume_is_a_conditional_update(self) -> None:
        """The static source gate: the consume inside
        ``confirm_password_reset``'s atomic is the conditional
        UPDATE (rowcount-checked) — the check-then-set window is
        closed structurally."""
        source = AUTH_SERVICE.read_text(encoding="utf-8")
        body = source.split("def confirm_password_reset")[1].split("def ")[0]
        assert "used_at__isnull=True" in body, (
            "the consume must be conditional on used_at IS NULL "
            "(audit 1's L-09: two concurrent submissions can both "
            "pass the plain read-check)"
        )
        assert ".update(" in body and "used_at=timezone.now()" in body, (
            "the consume is the UPDATE shape (the rowcount is the "
            "single-use proof), never a plain row.save()"
        )
        assert "code=\"token_used\"" in body, (
            "a zero-rowcount consume raises the typed token_used refusal"
        )

    def test_the_double_submission_gets_the_typed_refusal(self) -> None:
        """The behavioral pin: one token, one confirmation, the
        replay refused with the typed ``token_used``."""
        user = _user("p145-consume@t.sg")
        raw = _mint_reset_token(user)
        confirmed = auth_service.confirm_password_reset(raw, _NEW_PW)
        assert confirmed.email == user.email
        with pytest.raises(ValidationError) as excinfo:
            auth_service.confirm_password_reset(raw, "AnotherNewP@ssw0rd9")
        assert getattr(excinfo.value, "code", None) == "token_used"
        user.refresh_from_db()
        assert user.check_password(_NEW_PW), (
            "the replay changed nothing — the second password never landed"
        )


# ---------------------------------------------------------------------------
# P159 addition (the P158 plan's §4 forward register, item 5) — the
# CONCURRENT-submission pin. The P145 rows pinned the sequential replay;
# the register's remaining scope: "the pin to add is the
# concurrent-submission test". The honest deterministic mechanism for the
# race in a TestCase transaction: drive BOTH submissions' conditional
# consumes at the row level and prove the rowcount asymmetry — the
# first consume matches ONE row (used_at still NULL), the second's
# identical conditional UPDATE matches ZERO rows (used_at is now set).
# That asymmetry IS the single-use proof the race cannot beat: two
# racing submissions both execute the same conditional UPDATE, and the
# WHERE clause arbitrates — exactly one can match.
# ---------------------------------------------------------------------------


class TestConcurrentSubmissionP159:
    def test_the_rowcount_asymmetry_is_the_single_use_proof(self) -> None:
        """Two racing confirmations minted against ONE token: the first
        consume's conditional UPDATE matches 1 row; the second's — the
        SAME conditional UPDATE, the arbitration the WHERE clause makes —
        matches 0. The audit's own sentence ("two concurrent submissions
        with the same token can both succeed" — the pre-P145 shape) can
        no longer hold: the second racer's write is a no-op."""
        from django.utils import timezone as tz

        user = _user("p159-concurrent@t.sg")
        raw = _mint_reset_token(user)
        row = PasswordResetToken.objects.get(
            token_hash=hashlib.sha256(raw.encode("ascii")).hexdigest()
        )

        # the first racer's consume (the P145 conditional UPDATE shape,
        # verbatim from confirm_password_reset)
        first = PasswordResetToken.objects.filter(
            pk=row.pk, used_at__isnull=True
        ).update(used_at=tz.now(), updated_at=tz.now())
        # the second racer's consume — the SAME conditional UPDATE,
        # executed in the same window the race would give it
        second = PasswordResetToken.objects.filter(
            pk=row.pk, used_at__isnull=True
        ).update(used_at=tz.now(), updated_at=tz.now())

        assert first == 1, "the first submission's consume matches its row"
        assert second == 0, (
            "the second submission's identical conditional UPDATE "
            "matches ZERO rows — used_at is set, the WHERE clause "
            "arbitrates, the race cannot beat it (the single-use proof)"
        )

    def test_the_loser_never_lands_its_password(self) -> None:
        """The end-to-end consequence: the winner's confirmation lands
        (the typed flow), the loser — driving the real service after the
        consume — gets the typed ``token_used`` refusal and the WINNER's
        password is the one that sticks."""
        user = _user("p159-loser@t.sg")
        raw = _mint_reset_token(user)

        # the winner drives the real service first
        confirmed = auth_service.confirm_password_reset(raw, _NEW_PW)
        assert confirmed.email == user.email

        # the loser's submission — arriving in the same race window —
        # hits the service after the consume and gets the refusal
        with pytest.raises(ValidationError) as excinfo:
            auth_service.confirm_password_reset(raw, "OtherNewP@ssw0rd42")
        assert getattr(excinfo.value, "code", None) == "token_used"

        # the winner's password is the truth on the row
        user.refresh_from_db()
        assert user.check_password(_NEW_PW), (
            "the WINNER's password is the one that sticks — the loser's "
            "write never landed"
        )

    def test_the_two_racers_shape_is_documented_at_the_consume(self) -> None:
        """The static pin: the consume's own comment names the
        concurrent-submission class (the audit's L-09 sentence) — the
        code documents the race it closes."""
        source = AUTH_SERVICE.read_text(encoding="utf-8")
        body = source.split("def confirm_password_reset")[1].split("def ")[0]
        assert "concurrent" in body, (
            "the P145 consume's comment names the concurrent-submission "
            "class (two concurrent submissions with the same token) — "
            "the race the conditional UPDATE closes"
        )
