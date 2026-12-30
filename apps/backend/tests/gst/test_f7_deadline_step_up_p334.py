"""P334 / Wave G1 — ``extend_f7_deadline`` rides the ``filing`` step-up
window (report 4's L-09, never ledgered before this wave).

Every sibling statutory seam — filing (``file_return``), the amendment
(``amend_return``), the GST registration and payment seams — demands a
fresh MFA step-up window from an MFA-enrolled actor (the GitHub-sudo
model). The F7 deadline extension — an IRAS officer's direction that
moves a statutory due date and writes the reason into the return's
notes — carried only the status/date/reason gates. The service took no
actor at all. Fix: ``actor_id`` + ``actor_sid`` are threaded from the
view and ``require_step_up(actor_id, scope="filing", sid=actor_sid)``
runs after the row lock, before the write; the non-MFA actor is
untouched (the opt-in zero-regression contract).
"""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any

import pytest
from django.utils import timezone

from apps.core.models import GSTReturn, Organisation
from apps.core.services import mfa_service
from common.exceptions import MfaStepUpRequired
from tests.gst.test_f7_date_expired_seams_p333 import _f7, _filed_f5
from tests.security.test_mfa_step_up_p137 import (
    _enabled_device,
    _fresh_step_code,
    _user,
)

pytestmark = pytest.mark.django_db

REASON = "IRAS officer Tan directed an extension (case ref 2026-F7-0042)."


def _deadline() -> date:
    return timezone.localdate() + timedelta(days=30)


class TestTheF7DeadlineExtensionDemandsTheFilingWindow:
    def test_g1a_an_mfa_actor_without_a_window_is_refused(
        self, test_organisation: Organisation
    ) -> None:
        source = _filed_f5(test_organisation, date(2026, 1, 31))
        f7 = _f7(
            test_organisation, source, due=timezone.localdate() + timedelta(days=5), status="DRAFT"
        )
        actor = _user("p334-f7-ext@ledgersg.example.sg")
        _enabled_device(actor)

        with pytest.raises(MfaStepUpRequired) as excinfo:
            from apps.gst.services import GSTReturnService

            GSTReturnService.extend_f7_deadline(
                org_id=test_organisation.id,
                f7_return_id=f7.id,
                new_deadline=_deadline(),
                reason=REASON,
                actor_id=actor.id,
                actor_sid="p334-f7-lineage",
            )
        assert getattr(excinfo.value, "code", None) == "mfa_step_up_required"
        assert (excinfo.value.details or {}).get("scope") == "filing"
        f7.refresh_from_db()
        assert f7.filing_due_date != _deadline(), "the refusal wrote nothing"

    def test_g1b_after_the_filing_step_up_the_extension_lands(
        self, test_organisation: Organisation
    ) -> None:
        source = _filed_f5(test_organisation, date(2026, 1, 31))
        f7 = _f7(
            test_organisation, source, due=timezone.localdate() + timedelta(days=5), status="DRAFT"
        )
        actor = _user("p334-f7-ext-ok@ledgersg.example.sg")
        secret = _enabled_device(actor)
        mfa_service.step_up(
            actor, _fresh_step_code(secret), sid="p334-f7-lineage", scope="filing"
        )

        from apps.gst.services import GSTReturnService

        moved = GSTReturnService.extend_f7_deadline(
            org_id=test_organisation.id,
            f7_return_id=f7.id,
            new_deadline=_deadline(),
            reason=REASON,
            actor_id=actor.id,
            actor_sid="p334-f7-lineage",
        )
        assert moved.filing_due_date == _deadline()
        assert REASON in (moved.notes or "")

    def test_g1c_a_non_mfa_actor_is_untouched(self, test_organisation: Organisation) -> None:
        """The opt-in contract: a actor without MFA never meets the gate."""
        source = _filed_f5(test_organisation, date(2026, 1, 31))
        f7 = _f7(
            test_organisation, source, due=timezone.localdate() + timedelta(days=5), status="DRAFT"
        )
        actor = _user("p334-f7-ext-plain@ledgersg.example.sg")

        from apps.gst.services import GSTReturnService

        moved = GSTReturnService.extend_f7_deadline(
            org_id=test_organisation.id,
            f7_return_id=f7.id,
            new_deadline=_deadline(),
            reason=REASON,
            actor_id=actor.id,
            actor_sid="p334-f7-lineage",
        )
        assert moved.status == "DRAFT"
        assert GSTReturn.objects.get(id=f7.id).filing_due_date == _deadline()


class TestTheViewThreadsTheActor:
    def test_g1d_the_view_passes_actor_id_and_sid(
        self, auth_client: Any, test_organisation: Organisation
    ) -> None:
        """The HTTP seam reaches the gate: the view derives the actor
        from the request (the filing view's own two helpers)."""
        source = _filed_f5(test_organisation, date(2026, 1, 31))
        f7 = _f7(
            test_organisation, source, due=timezone.localdate() + timedelta(days=5), status="DRAFT"
        )
        response = auth_client.post(
            f"/api/v1/{test_organisation.id}/gst/returns/{f7.id}/extend-f7-deadline/",
            {"new_deadline": _deadline().isoformat(), "reason": REASON},
            format="json",
        )
        # the shared fixture user carries no MFA device → the gate is
        # silent and the extension lands through the HTTP seam
        assert response.status_code == 200, getattr(response, "data", None)
        assert GSTReturn.objects.get(id=f7.id).filing_due_date == _deadline()
