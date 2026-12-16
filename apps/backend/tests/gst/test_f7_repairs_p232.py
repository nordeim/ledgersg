"""P232 / Leg C — the P231-regression repair family (the fresh-eyes
audit's runtime-confirmed finds; the plan:
``docs/REMEDIATION_PLAN_2026-12-16_P232.md``).

The pre-fix posture (confirmed on the P231 tree, three of the four
runtime-probed):

- **The AMENDED-source stamp crash (the wave's HIGH):** the
  documented amend-then-F7 lifecycle 500s. ``request_f7`` accepts an
  AMENDED source (the P158 doctrine), but ``file_return``'s P231
  supersession stamp writes the AMENDED source row and the §11e
  immutability trigger sanctions ONLY the FILED→AMENDED transition
  (plus the one-shot payment write) — the AMENDED→AMENDED evidence
  append matches no clause and the WHOLE filing transaction dies as
  an unhandled ``ProgrammingError``. The pre-P231 flow filed cleanly.
- **The expired-F7 remedy is undeliverable:** the
  ``f7_request_expired`` refusal tells the operator to "request a
  fresh F7" — but the active-only idempotence returns the SAME
  expired DRAFT forever (runtime-probed: ``again.id == first.id``).
  IRAS's own model ("the request is deleted") is unimplemented.
- **``extend_f7_deadline`` accepts PAST deadlines** — a backdated
  "extension" bricks the request window (runtime-probed).
- The serializer's "read-only" lineage triple is 2/3 writable; the
  tenant middleware's cutoff pin misses the session-authenticated
  early-return path; the model has no EXPIRED status.

The fix this wave: the v1.2.74 rung (the trigger's evidence-append
clause + the 'EXPIRED' status widening + the CREATE TABLE FK dedup —
see the F8 module for the route family) + the service/serializer/
middleware repairs.
"""

from __future__ import annotations

import re
from datetime import UTC, date, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from django.http import HttpResponse
from django.utils import timezone as dj_timezone

from apps.core.models import GSTReturn, Organisation
from apps.gst.serializers import GSTReturnDetailSerializer
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

SCHEMA = Path(__file__).resolve().parents[2] / "database_schema.sql"

# the fixture figures (the p231 shape): satisfy the derived-box
# CHECKs at FILED — box4 = box1+2+3, box8 = box6-box7, box18 = box8,
# box20 = 18+19
_FILED_BOXES = {
    "box1_std_rated_supplies": Decimal("10000.0000"),
    "box4_total_supplies": Decimal("10000.0000"),
    "box6_output_tax": Decimal("900.0000"),
    "box8_net_gst": Decimal("900.0000"),
    "box18_net_gst_copy": Decimal("900.0000"),
    "box20_total_tax": Decimal("900.0000"),
}


def _filed_f5(org: Organisation, start: date, end: date) -> GSTReturn:
    """A FILED F5 (direct ORM — the generation/filing path is not
    under test; the period row is the substrate)."""
    return GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=start,
        period_end=end,
        filing_due_date=end + timedelta(days=28),
        status="FILED",
        filing_declaration={"amendments": []},
        **_FILED_BOXES,
    )


def _computed(ret: GSTReturn) -> GSTReturn:
    ret.status = "COMPUTED"
    ret.computed_at = dj_timezone.now()
    ret.save(update_fields=["status", "computed_at"])
    ret.refresh_from_db()
    return ret


def _file_f7(org: Organisation, f7: GSTReturn, actor: Any) -> GSTReturn:
    return GSTReturnService.file_return(
        org_id=org.id,
        return_id=f7.id,
        filed_by_id=actor.id,
        filing_reference="IRAS-P232-F7",
    )


@pytest.fixture
def jan_filed(test_organisation: Organisation) -> GSTReturn:
    return _filed_f5(test_organisation, date(2026, 1, 1), date(2026, 1, 31))


# ---------------------------------------------------------------------------
# c1/c2 — the AMENDED-source filing (the HIGH regression) + the control
# ---------------------------------------------------------------------------


class TestAmendedSourceStampingP232:
    def test_c1_the_amend_then_f7_lifecycle_files(
        self,
        test_organisation: Organisation,
        jan_filed: GSTReturn,
        test_user: Any,
    ) -> None:
        """THE regression's headline: F5 FILED → ``amend_return``
        (the P158 documented flow — the marker the REVISED figures
        ride) → ``request_f7`` on the AMENDED source → file the F7 →
        SUCCEEDS, the source's declaration carrying the supersession
        evidence with the HONEST ``previous_status: "AMENDED"`` (the
        P231 hardcode said "FILED"). Pre-fix: the raw trigger
        exception, the whole filing dead."""
        amended = GSTReturnService.amend_return(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="Box 1 overstated by 2000 — the F7 carries the revision",
            filer_id=test_user.id,
        )
        assert amended.status == "AMENDED"
        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=amended.id,
            reason="the revised figures for the overstated Box 1",
        )
        filed = _file_f7(test_organisation, _computed(f7), test_user)
        assert filed.status == "FILED"
        amended.refresh_from_db()
        assert amended.status == "AMENDED"
        declaration = amended.filing_declaration
        assert declaration is not None, "the source row carries its declaration"
        amendments = declaration["amendments"]
        supersede = [
            entry
            for entry in amendments
            if entry.get("superseded_by_f7") == str(filed.id)
        ]
        assert supersede, "the supersession evidence must land on the source"
        assert supersede[0]["previous_status"] == "AMENDED"

    def test_c2_the_filed_source_control_stamps_filed(
        self,
        test_organisation: Organisation,
        jan_filed: GSTReturn,
        test_user: Any,
    ) -> None:
        """The control (the p231 c1 contract through this module's own
        fixture): a FILED source stamps with ``previous_status:
        "FILED"`` — GREEN before and after the wave."""
        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="the control row's request",
        )
        filed = _file_f7(test_organisation, _computed(f7), test_user)
        assert filed.status == "FILED"
        jan_filed.refresh_from_db()
        assert jan_filed.status == "AMENDED"
        declaration = jan_filed.filing_declaration
        assert declaration is not None, "the source row carries its declaration"
        amendments = declaration["amendments"]
        supersede = [
            entry
            for entry in amendments
            if entry.get("superseded_by_f7") == str(filed.id)
        ]
        assert supersede
        assert supersede[0]["previous_status"] == "FILED"


# ---------------------------------------------------------------------------
# c3/c4 — the expired-request retirement (the IRAS deleted semantics)
# ---------------------------------------------------------------------------


class TestExpiredRequestRetirementP232:
    def test_c3_a_re_request_after_expiry_mints_the_successor(
        self,
        test_organisation: Organisation,
        jan_filed: GSTReturn,
        test_user: Any,
    ) -> None:
        """The IRAS deleted-request semantics, tombstoned: an ACTIVE
        F7 whose 14-day window is gone (``filing_due_date`` yesterday)
        → ``request_f7`` again → a NEW F7 (a distinct UUID, revision 2,
        a fresh window) and the old row EXPIRED (the tombstone status
        + the notes line — the revision history survives). Pre-fix:
        the SAME expired DRAFT returns forever."""
        first = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="the first request — left unfiled past its window",
        )
        first.filing_due_date = dj_timezone.localdate() - timedelta(days=1)
        first.save(update_fields=["filing_due_date"])
        second = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="the fresh request after the first expired",
        )
        assert second.id != first.id, (
            "an expired request must never be returned as the fresh one"
        )
        assert second.revision_no == 2
        assert second.filing_due_date == dj_timezone.localdate() + timedelta(
            days=14
        )
        first.refresh_from_db()
        assert first.status == "EXPIRED"
        assert "expired" in (first.notes or "").lower()

    def test_c4_the_retired_row_is_unfileable(
        self,
        test_organisation: Organisation,
        jan_filed: GSTReturn,
        test_user: Any,
    ) -> None:
        """The tombstone's own control: the retired row refuses at
        ``file_return`` (the not-in-FILEABLE refusal naming EXPIRED —
        never a resurrection path), and the row stays visible (the
        honest history)."""
        first = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="the request that will expire unfiled",
        )
        first.filing_due_date = dj_timezone.localdate() - timedelta(days=1)
        first.save(update_fields=["filing_due_date"])
        GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="the retirement trigger",
        )
        first.refresh_from_db()
        assert first.status == "EXPIRED"
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.file_return(
                org_id=test_organisation.id,
                return_id=first.id,
                filed_by_id=test_user.id,
                filing_reference="IRAS-P232-EXP",
            )
        assert "EXPIRED" in str(raised.value)
        # the honest history: the row stays in the lister's set
        assert GSTReturn.objects.filter(id=first.id).exists()


# ---------------------------------------------------------------------------
# c5 — the extension validation
# ---------------------------------------------------------------------------


class TestExtensionValidationP232:
    def test_c5_a_past_deadline_is_refused(
        self,
        test_organisation: Organisation,
        jan_filed: GSTReturn,
    ) -> None:
        """A backdated "extension" bricks the window — refused with
        the typed ``invalid_deadline``; a FUTURE date is accepted
        whatever the previous deadline (the officer's own direction —
        the evidence trail records the previous → new pair)."""
        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="the extension row's request",
        )
        with pytest.raises(ValidationError) as raised:
            GSTReturnService.extend_f7_deadline(
                org_id=test_organisation.id,
                f7_return_id=f7.id,
                new_deadline=dj_timezone.localdate() - timedelta(days=30),
                reason="the mis-keyed officer direction (past date)",
            )
        assert raised.value.code == "invalid_deadline"
        # the future-but-shortening date: the officer's direction
        shortening = GSTReturnService.extend_f7_deadline(
            org_id=test_organisation.id,
            f7_return_id=f7.id,
            new_deadline=dj_timezone.localdate() + timedelta(days=2),
            reason="the officer shortened the window by direction",
        )
        assert shortening.filing_due_date == dj_timezone.localdate() + timedelta(days=2)


# ---------------------------------------------------------------------------
# c6 — the serializer read-only triple
# ---------------------------------------------------------------------------


class TestSerializerReadOnlyTripleP232:
    def test_c6_the_lineage_triple_is_read_only(self) -> None:
        """The ADR's own claim, enforced: all three lineage fields are
        read-only on the detail serializer (the service seam is the
        sole writer). Pre-fix: ``requested_at``/``revision_no`` are
        writable ModelSerializer fields."""
        fields = GSTReturnDetailSerializer().fields
        assert fields["source_return_id"].read_only
        assert fields["requested_at"].read_only
        assert fields["revision_no"].read_only


# ---------------------------------------------------------------------------
# d1 — the middleware session-path cutoff pin
# ---------------------------------------------------------------------------


class TestMiddlewareSessionPathPinP232:
    def test_d1_a_session_user_with_a_revocation_stamp_is_anonymous(
        self, test_user: Any
    ) -> None:
        """The P231 pin's missing arm: Django's session-authenticated
        ``request.user`` (the early-return path — BEFORE the Bearer
        branch) must consult the row it already carries: a post-EPOCH
        ``access_revoked_before`` (the column's epoch default is the
        schema's own "no event ever" marker — any later stamp is a
        real security event) yields ANONYMOUS (fail-closed: a session
        predates the revocation-event model; the auth-hash covers
        password changes only)."""
        from django.http import HttpRequest
        from django.utils import timezone as tz

        from common.middleware.tenant_context import TenantContextMiddleware

        test_user.access_revoked_before = tz.now()
        test_user.save(update_fields=["access_revoked_before"])
        request = HttpRequest()
        request.user = test_user  # the session-authenticated shape
        assert request.user.is_authenticated
        middleware = TenantContextMiddleware(
            lambda r: HttpResponse("ok")  # the get_response callable — unused here
        )
        assert middleware._get_authenticated_user(request) is None

    def test_d1b_the_clean_session_user_passes(self, test_user: Any) -> None:
        """The control: a session user at the column's epoch default
        (the schema's own "no event ever" marker — NOT NULL DEFAULT
        '1970-01-01') still authenticates through the early-return
        path — GREEN before and after the wave."""
        from datetime import datetime

        from django.http import HttpRequest

        from common.middleware.tenant_context import TenantContextMiddleware

        assert test_user.access_revoked_before == datetime(
            1970, 1, 1, tzinfo=UTC
        ), "the fresh user carries the epoch default (no event ever)"
        request = HttpRequest()
        request.user = test_user
        middleware = TenantContextMiddleware(lambda r: HttpResponse("ok"))
        assert middleware._get_authenticated_user(request) == test_user


# ---------------------------------------------------------------------------
# d2 — the extend-route HTTP wiring (the route-level rows)
# ---------------------------------------------------------------------------


class TestExtendRouteWiringP232:
    def test_d2_the_route_envelopes_and_permissions(
        self,
        test_organisation: Organisation,
        jan_filed: GSTReturn,
        auth_client: Any,
        test_user: Any,
    ) -> None:
        """The extend-f7-deadline route's own HTTP contract (no
        route-level rows existed — the P231 gates stopped at the
        service + serializer): the viewer's 403 + the typed 400
        envelopes (the past deadline → ``invalid_deadline``; the blank
        reason → ``extension_reason_required``)."""
        from apps.core.models import AppUser, Role, UserOrganisation

        f7 = GSTReturnService.request_f7(
            org_id=test_organisation.id,
            return_id=jan_filed.id,
            reason="the route-wiring row's request",
        )
        url = (
            f"/api/v1/{test_organisation.id}/gst/returns/{f7.id}/"
            "extend-f7-deadline/"
        )
        # (a) the past deadline → the typed 400
        response = auth_client.post(
            url,
            {
                "new_deadline": str(
                    dj_timezone.localdate() - timedelta(days=1)
                ),
                "reason": "the mis-keyed direction via the route",
            },
            format="json",
        )
        assert response.status_code == 400, response.content
        body: dict[str, Any] = response.json()
        error = body.get("error", body)
        assert error.get("code") == "invalid_deadline"
        # (b) the SHORT reason (non-blank, under the 10-char evidence
        # bar) → the typed 400 ``extension_reason_required`` (the
        # whitespace-only form is the serializer's own field error —
        # DRF trims before the blank check)
        response = auth_client.post(
            url,
            {
                "new_deadline": str(
                    dj_timezone.localdate() + timedelta(days=7)
                ),
                "reason": "short",
            },
            format="json",
        )
        assert response.status_code == 400, response.content
        body = response.json()
        error = body.get("error", body)
        assert error.get("code") == "extension_reason_required"
        # (c) the viewer (no can_file_gst) → 403
        import uuid as uuid_mod

        viewer = AppUser.objects.create(
            id=uuid_mod.uuid4(),
            email=f"viewer_ext_{jan_filed.id.hex[:6]}@example.com",
            full_name="P232 Viewer Ext",
            is_active=True,
            email_verified_at=dj_timezone.now(),
        )
        viewer.set_password("testpassword123")
        viewer.save()
        viewer_role = Role.objects.create(
            org=test_organisation,
            name="Viewer P232 Ext",
            description="Read-only",
            can_manage_org=False,
            can_manage_users=False,
            can_manage_coa=False,
            can_create_invoices=False,
            can_approve_invoices=False,
            can_void_invoices=False,
            can_create_journals=False,
            can_manage_banking=False,
            can_file_gst=False,
            can_view_reports=True,
            can_export_data=False,
            is_system=False,
        )
        UserOrganisation.objects.create(
            user=viewer,
            org=test_organisation,
            role=viewer_role,
            is_default=False,
        )
        from rest_framework.test import APIClient

        viewer_client = APIClient()
        viewer_client.force_authenticate(user=viewer)
        response = viewer_client.post(
            url,
            {
                "new_deadline": str(
                    dj_timezone.localdate() + timedelta(days=7)
                ),
                "reason": "a valid-length reason the viewer cannot make",
            },
            format="json",
        )
        assert response.status_code == 403, response.content


# ---------------------------------------------------------------------------
# d3 — the model STATUS_CHOICES pin (the source-level doctrine)
# ---------------------------------------------------------------------------


class TestModelStatusChoicesPinP232:
    def test_d3_the_model_carries_the_expired_status(self) -> None:
        """The model's vocabulary mirrors the widened CHECK: the
        EXPIRED tombstone is a first-class status (the lister and the
        gates read it)."""
        from apps.core.models.gst_return import GSTReturn as Model

        choices = dict(Model.STATUS_CHOICES)
        assert "EXPIRED" in choices
        source = SCHEMA.read_text(encoding="utf-8")
        assert re.search(
            r"'AMENDED',\s*'EXPIRED'\s*\)", source
        ), "the schema's status CHECK must carry the widened set"


# ---------------------------------------------------------------------------
# the source-level pin: the rung's own section header
# ---------------------------------------------------------------------------


class TestRungSectionPinP232:
    def test_the_v1_2_74_rung_section_exists(self) -> None:
        source = SCHEMA.read_text(encoding="utf-8")
        assert "v1.2.75" in source, (
            "the P232 rung section must exist in the schema source"
        )
