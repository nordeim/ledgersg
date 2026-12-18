"""P243 — the ADR-3 family (the break-glass review governance): the
five 2026-12-18 external audit reports' governance rows
(``_18_1#M05``, ``_18_2#M05``, ``_18_3#M03``, ``_18_5#M06`` —
``docs/Independent_Code_Review_Audit_Report_2026-12-18_{1,2,3,5}.md``).

The pre-fix posture (validated at source): ``review_break_glass``
accepts ANY existing account as the reviewer — including the
emergency's own creator (``operator.id == record.created_by_id``
never checked) — and a repeated ``--review`` silently OVERWRITES the
prior review metadata; the "independent review" the model docstring
asserts is an operator attestation with no enforced separation. The
create seam's ``IntegrityError`` catch is BARE (every DB integrity
error maps to ``break_glass_already_active`` — a non-uniqueness
failure would be misclassified; ``_18_4``'s "closed at source"
row was checked and is wrong: the catch at
``filing_break_glass_service.py:200`` translates all comers).

The fix (ADR-P243 §ADR-3): the self-review refusal (the typed
``reviewer_same_as_creator``), the re-review immutability (the typed
``break_glass_already_reviewed`` — the review evidence never
rewrites), and the narrowed catch (SQLSTATE 23505 + the constraint
name — any other integrity error propagates honestly, the P234
SQLSTATE-narrowing doctrine).
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any
from uuid import uuid4

import pytest
from django.db.utils import IntegrityError
from django.utils import timezone as dj_tz

from apps.core.models import (
    AppUser,
    FilingBreakGlass,
    Organisation,
)
from apps.core.services import filing_break_glass_service as fbg
from apps.core.services.org_policy_service import FOUR_EYES_KEY
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

_INDEX_NAME = "uq_filing_break_glass_one_active"


def _user(email: str) -> AppUser:
    return AppUser.objects.create(
        id=uuid4(), email=email, full_name=f"P243 {email}", is_active=True
    )


def _set_knob(org: Organisation, *, enabled: bool) -> Any:
    from apps.core.services import org_policy_service

    return org_policy_service.set_policy(
        org, FOUR_EYES_KEY, {"enabled": enabled}
    )


def _create_bg(
    org: Organisation, user: AppUser,
    reason: str = "Sole director overseas filing window",
) -> FilingBreakGlass:
    return fbg.create_break_glass(org=org, user=user, reason=reason)


def _record_with_creator(org: Organisation) -> tuple[FilingBreakGlass, AppUser]:
    """A live record with a NAMED creator (the self-review probe
    needs the created_by identity)."""
    creator = _user("p243-creator@ledgersg.example.sg")
    record = FilingBreakGlass.objects.create(
        org=org,
        reason="p243 review probe row",
        status="ACTIVE",
        created_by=creator,
        expires_at=dj_tz.now() + timedelta(days=7),
    )
    return record, creator


class TestTheReviewGovernanceP243:
    def test_c1_the_self_review_refuses(
        self, test_organisation: Organisation
    ) -> None:
        """The headline row: the creator cannot stamp themselves as
        the independent reviewer (``operator.id ==
        record.created_by_id`` → the typed
        ``reviewer_same_as_creator``). RED on the unfixed tree where
        the self-review lands clean."""
        record, creator = _record_with_creator(test_organisation)
        with pytest.raises(ValidationError) as raised:
            fbg.review_break_glass(record.id, creator, "looked fine")
        assert raised.value.code == "reviewer_same_as_creator"

    def test_c2_the_independent_review_control(
        self, test_organisation: Organisation
    ) -> None:
        """The control: a DIFFERENT reviewer stamps the review — the
        metadata lands (the operator-attestation channel, unchanged
        for the honest case)."""
        record, _creator = _record_with_creator(test_organisation)
        reviewer = _user("p243-reviewer@ledgersg.example.sg")
        reviewed = fbg.review_break_glass(record.id, reviewer, "verified")
        assert reviewed.reviewed_by_id == reviewer.id
        assert reviewed.reviewed_at is not None

    def test_c3_the_re_review_refuses_the_overwrite(
        self, test_organisation: Organisation
    ) -> None:
        """The immutability row: an already-reviewed record refuses a
        second review (the typed ``break_glass_already_reviewed``) —
        the review evidence never rewrites. RED on the unfixed tree
        where the second review silently overwrites."""
        record, _creator = _record_with_creator(test_organisation)
        first_reviewer = _user("p243-r1@ledgersg.example.sg")
        fbg.review_break_glass(record.id, first_reviewer, "first pass")
        second_reviewer = _user("p243-r2@ledgersg.example.sg")
        with pytest.raises(ValidationError) as raised:
            fbg.review_break_glass(record.id, second_reviewer, "rewrite")
        assert raised.value.code == "break_glass_already_reviewed"

    def test_c4_the_narrowed_catch_row(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The SQLSTATE narrowing: an IntegrityError that is NOT the
        one-active-index violation PROPAGATES untranslated (never the
        false ``break_glass_already_active``) — the misclassification
        risk ``_18_3#M03`` named."""
        from unittest.mock import patch

        _set_knob(test_organisation, enabled=True)
        with (
            patch(
                "apps.core.services.filing_break_glass_service."
                "FilingBreakGlass.objects.create",
                side_effect=IntegrityError(
                    "insert or update on table "
                    "\"core.filing_break_glass\" violates foreign key "
                    "constraint \"filing_break_glass_org_id_fkey\""
                ),
            ),
            pytest.raises(IntegrityError),
        ):
            _create_bg(test_organisation, test_user)

    def test_z1_the_p242_race_catch_still_translates(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """The floor control: the GENUINE race (the unique violation
        naming the one-active index) still converts to the typed
        ``break_glass_already_active`` — the P242 contract
        byte-untouched."""
        from unittest.mock import patch

        _set_knob(test_organisation, enabled=True)
        with (
            patch(
                "apps.core.services.filing_break_glass_service."
                "FilingBreakGlass.objects.create",
                side_effect=IntegrityError(
                    "duplicate key value violates unique constraint "
                    f"{_INDEX_NAME}"
                ),
            ),
            pytest.raises(ValidationError) as raised,
        ):
            _create_bg(test_organisation, test_user)
        assert raised.value.code == "break_glass_already_active"
