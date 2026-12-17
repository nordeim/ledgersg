"""P232 / Leg A — the F8 creation-route family (the register's head
statutory item — LSG9-M04, validated at source this session; the
plan: ``docs/REMEDIATION_PLAN_2026-12-16_P232.md``).

The pre-fix posture (confirmed on the P231 tree):

- ``create_f8_final`` exists and is tested (31 service-level call
  sites, all tests) but NO route invokes it — ``gst/urls.py``
  exposes retained-assets + declare-final only. The audit's own
  words: "a real deregistration journey cannot be completed
  publicly" (LSG9-M04: "F8 remains externally unreachable").
- ``file_return``'s F8-conditional gate covers outstanding F5s
  only — the retained-asset declaration is OPTIONAL at filing
  (``build_final_return_checklist`` is explicitly
  ``never_blocks_filing``): an F8 with NO declaration files. The
  audit's acceptance line: "require explicit zero/exception
  declaration or complete schedule … unresolved declarations
  cannot file."
- The schedule can mutate UNDER a standing declaration:
  ``add_retained_asset`` resets the review stamps but never voids
  ``retained_asset_declaration`` — declare none (empty schedule) →
  add an asset → the contradictory declaration survives and (with
  the declaration gate) would file.

The statutory basis (IRAS "Cancelling GST Registration", the p195
header's own re-verification): the F8 final return covers the
segment after the last filed F5 through the deregistration date;
output tax is due on retained assets above S$10,000 in the
claimed-or-acquired conjunct class (Boxes 1/6) subject to the
going-concern exception; ALL outstanding returns must be filed
before the final return.

The fix this wave: the public ``POST returns/create-f8/`` route
(the step-up-gated deregistration journey's own ceremony, scope
``gst_registration``) + the filing-completeness gate + the
declaration-staleness closure. Schema rung v1.2.74 (the trigger's
evidence-append clause + the 'EXPIRED' status widening + the
CREATE TABLE FK dedup — see the repairs module for the F7 family).
"""

from __future__ import annotations

import re
import uuid as uuid_mod
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from django.utils import timezone as dj_timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.models import GSTReturn, Organisation
from apps.gst.services import GSTReturnService
from common.exceptions import ValidationError

pytestmark = pytest.mark.django_db

SCHEMA = Path(__file__).resolve().parents[2] / "database_schema.sql"
CREATE_F8 = "create-f8"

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


def _dereg_ready(org: Organisation, dereg: date) -> None:
    """The deregistration-ready posture: the dereg date set on the org
    (the P217 GST-critical column), no unfiled F5s in scope."""
    org.gst_dereg_date = dereg
    org.save(update_fields=["gst_dereg_date"])


def _computed(ret: GSTReturn) -> GSTReturn:
    """The DRAFT→COMPUTED transition (direct ORM — the compute path is
    not under test; the fileable status is the substrate)."""
    ret.status = "COMPUTED"
    ret.computed_at = dj_timezone.now()
    ret.save(update_fields=["status", "computed_at"])
    ret.refresh_from_db()
    return ret


def _stamp_fileable_boxes(ret: GSTReturn) -> GSTReturn:
    """The derived-box CHECK satisfiers (direct ORM — the compute path
    is not under test) + the COMPUTED restamp after the declaration
    writes (declare_final_return's own REVIEWED-reset doctrine)."""
    for field, value in _FILED_BOXES.items():
        setattr(ret, field, value)
    ret.status = "COMPUTED"
    ret.save()
    ret.refresh_from_db()
    return ret


def _file(org: Organisation, ret: GSTReturn, actor: Any) -> GSTReturn:
    return GSTReturnService.file_return(
        org_id=org.id,
        return_id=ret.id,
        filed_by_id=actor.id,
        filing_reference="IRAS-P232-F8",
    )


def _post_create_f8(client: APIClient, org: Organisation) -> Any:
    return client.post(
        f"/api/v1/{org.id}/gst/returns/{CREATE_F8}/",
        {},
        format="json",
    )


def _viewer_client(org: Organisation) -> APIClient:
    """A member WITHOUT can_file_gst (the Viewer — the permission
    pin's own actor). P233/Z5: the client is BEARER-minted — the
    force_authenticate shape never set request.org_id (the tenant
    middleware takes the anonymous branch without a Bearer), so the
    403 was IsOrgMember's, never CanFileGST's — the pin was not
    attributable (the a5b control now proves it: the SAME client
    reads the returns list 200 while create-f8 refuses 403)."""
    from apps.core.models import AppUser, Role, UserOrganisation
    from apps.core.services.auth_service import generate_tokens

    viewer = AppUser.objects.create(
        id=uuid_mod.uuid4(),
        email=f"viewer_{uuid_mod.uuid4().hex[:8]}@example.com",
        full_name="P232 Viewer",
        is_active=True,
        email_verified_at=dj_timezone.now(),
    )
    viewer.set_password("testpassword123")
    viewer.save()
    viewer_role = Role.objects.create(
        org=org,
        name="Viewer P232",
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
        org=org,
        role=viewer_role,
        is_default=False,
        accepted_at=dj_timezone.now(),  # P233/Z5: an ACCEPTED member —
        # the middleware's verify_membership requires it (a PENDING
        # member is denied at the RLS seam, before CanFileGST runs)
    )
    client = APIClient()
    tokens = generate_tokens(viewer)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
    return client


# ---------------------------------------------------------------------------
# a — the public creation route
# ---------------------------------------------------------------------------


class TestCreateF8RouteP232:
    def test_a1_the_route_creates_the_final_return(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
    ) -> None:
        """THE headline: POST ``returns/create-f8/`` on a dereg-ready
        org → 201 + the F8 DRAFT row with the statutory segment (the
        registered-date fallback when no F5 was ever filed)."""
        _dereg_ready(test_organisation, date(2026, 6, 30))
        response = _post_create_f8(auth_client, test_organisation)
        assert response.status_code == status.HTTP_201_CREATED, response.content
        body = response.json()["return"]
        assert body["return_type"] == "F8"
        assert body["status"] == "DRAFT"
        row = GSTReturn.objects.get(id=body["id"])
        assert row.return_type == "F8"
        assert row.period_start == test_organisation.gst_reg_date
        assert row.period_end == date(2026, 6, 30)

    def test_a2_the_step_up_gate_and_the_ceremony(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """The deregistration journey's own ceremony: the MFA-armed
        owner (TOTP confirmed) WITHOUT a step-up window → the typed
        403 ``mfa_step_up_required`` (scope ``gst_registration`` — the
        org toggle's own, the P218 scope-stamping doctrine); after the
        ceremony the same POST → 201."""
        import time as time_mod

        import jwt as pyjwt
        import pyotp

        from apps.core.services import mfa_service
        from apps.core.services.auth_service import generate_tokens

        def _fresh_step_code(secret: str) -> str:
            """A code from the NEXT timestep (deterministic under the
            shared anti-replay counter — the p174 helper shape)."""
            next_step = (int(time_mod.time() // 30) + 1) * 30
            return str(pyotp.TOTP(secret).at(next_step))

        _dereg_ready(test_organisation, date(2026, 6, 30))
        secret = mfa_service.begin_enrollment(test_user, "testpassword123")["secret"]
        mfa_service.confirm_enrollment(test_user, pyotp.TOTP(secret).now(), "testpassword123")
        client = APIClient()
        tokens = generate_tokens(test_user)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        sid = pyjwt.decode(tokens["access"], options={"verify_signature": False})["sid"]
        response = _post_create_f8(client, test_organisation)
        assert response.status_code == status.HTTP_403_FORBIDDEN, response.content
        body: dict[str, Any] = response.json()
        error = body.get("error", body)
        assert error.get("code") == "mfa_step_up_required"
        details = error.get("details", {})
        assert details.get("scope") == "gst_registration"
        # the ceremony (the scope-stamped window on the SAME lineage,
        # a FRESH code — the shared anti-replay counter refuses the
        # enrollment code's replay) → the same POST lands
        mfa_service.step_up(
            test_user,
            _fresh_step_code(secret),
            sid=sid,
            scope="gst_registration",
        )
        response = _post_create_f8(client, test_organisation)
        assert response.status_code == status.HTTP_201_CREATED, response.content

    def test_a4_the_dereg_date_precondition_surfaces(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
    ) -> None:
        """No ``gst_dereg_date`` → the typed refusal (the service's
        own gate, surfaced through the route)."""
        response = _post_create_f8(auth_client, test_organisation)
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.content

    def test_a5_the_outstanding_f5s_refusal_surfaces(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
    ) -> None:
        """An unfiled F5 within the deregistration scope → the typed
        ``outstanding_returns_unfiled`` refusal through the route."""
        _dereg_ready(test_organisation, date(2026, 6, 30))
        GSTReturn.objects.create(
            org=test_organisation,
            return_type="F5",
            period_start=date(2026, 1, 1),
            period_end=date(2026, 1, 31),
            filing_due_date=date(2026, 2, 28),
            status="DRAFT",
        )
        response = _post_create_f8(auth_client, test_organisation)
        assert response.status_code == status.HTTP_400_BAD_REQUEST, response.content
        body: dict[str, Any] = response.json()
        error = body.get("error", body)
        assert error.get("code") == "outstanding_returns_unfiled"

    def test_a6_the_permission_set_gates_non_filers(
        self,
        test_organisation: Organisation,
    ) -> None:
        """A member WITHOUT ``can_file_gst`` → 403 (the GST-surface
        convention — the retained-assets/declare-final posture).
        P233/Z5: the Bearer-minted viewer (the middleware sets
        org_id/org_role — IsOrgMember ADMITS them), so the 403 is
        CanFileGST's alone."""
        client = _viewer_client(test_organisation)
        _dereg_ready(test_organisation, date(2026, 6, 30))
        response = _post_create_f8(client, test_organisation)
        assert response.status_code == status.HTTP_403_FORBIDDEN, response.content

    def test_a5b_the_viewer_reaches_the_org_surface(
        self,
        test_organisation: Organisation,
    ) -> None:
        """P233/Z5 — the attributability control: the SAME Bearer
        viewer READS the returns list 200 (the middleware set
        org_id, IsOrgMember admitted them) while ``create-f8``
        refuses 403 → the refusal is attributable to CanFileGST
        ALONE (the pre-P233 force_authenticate shape 403'd both —
        the pin was a tautology)."""
        client = _viewer_client(test_organisation)
        response = client.get(f"/api/v1/{test_organisation.id}/gst/returns/")
        assert response.status_code == status.HTTP_200_OK, response.content

    def test_a7_the_idempotence_returns_the_same_f8(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
    ) -> None:
        """The service's own contract through the route: a second POST
        returns the SAME F8 (never a duplicate segment)."""
        _dereg_ready(test_organisation, date(2026, 6, 30))
        first = _post_create_f8(auth_client, test_organisation)
        assert first.status_code == status.HTTP_201_CREATED, first.content
        second = _post_create_f8(auth_client, test_organisation)
        assert second.status_code == status.HTTP_201_CREATED, second.content
        assert first.json()["return"]["id"] == second.json()["return"]["id"], (
            "the create route is idempotent over the period"
        )


# ---------------------------------------------------------------------------
# b — the filing-completeness gate + the staleness closure
# ---------------------------------------------------------------------------


class TestF8DeclarationGateP232:
    def _draft_f8(self, org: Organisation) -> GSTReturn:
        """An F8 DRAFT through the service seam (the dereg-ready
        posture; the route itself is the a-family's own contract)."""
        _dereg_ready(org, date(2026, 6, 30))
        return GSTReturnService.create_f8_final(org_id=org.id)

    def test_b1_an_undeclared_f8_cannot_file(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """THE completeness contract: an F8 whose
        ``retained_asset_declaration`` is NULL refuses at
        ``file_return`` with the typed ``retained_assets_undeclared``
        — "require explicit zero/exception declaration or complete
        schedule" (the audit's own acceptance line)."""
        f8 = _computed(self._draft_f8(test_organisation))
        with pytest.raises(ValidationError) as raised:
            _file(test_organisation, f8, test_user)
        assert raised.value.code == "retained_assets_undeclared"

    def test_b2_the_declared_none_control_files(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """The honest control: the explicit ZERO declaration (the
        empty schedule) → the filing SUCCEEDS (the gate's own
        zero-asset path — GREEN before and after the wave)."""
        f8 = _computed(self._draft_f8(test_organisation))
        GSTReturnService.declare_final_return(
            org_id=test_organisation.id,
            return_id=f8.id,
            retained_assets_total_omv=Decimal("0"),
            retained_assets_none=True,
            going_concern_exception=False,
        )
        f8.refresh_from_db()
        filed = _file(test_organisation, _stamp_fileable_boxes(f8), test_user)
        assert filed.status == "FILED"

    def test_b3_a_schedule_mutation_voids_the_standing_declaration(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """The staleness closure: declare none (empty schedule) → ADD
        an asset → the declaration is VOID (NULL — the certification
        dies with the evidence it certified) → the filing refuses
        ``retained_assets_undeclared`` again."""
        f8 = _computed(self._draft_f8(test_organisation))
        GSTReturnService.declare_final_return(
            org_id=test_organisation.id,
            return_id=f8.id,
            retained_assets_total_omv=Decimal("0"),
            retained_assets_none=True,
            going_concern_exception=False,
        )
        f8.refresh_from_db()
        assert f8.retained_asset_declaration is not None
        GSTReturnService.add_retained_asset(
            org_id=test_organisation.id,
            return_id=f8.id,
            description="Company car retained post-deregistration",
            open_market_value=Decimal("45000.0000"),
            input_tax_claimed=True,
            going_concern_transfer=False,
            acquired_as_going_concern=False,
            source_document_ref="INV-2026-0042",
        )
        f8.refresh_from_db()
        assert f8.retained_asset_declaration is None, (
            "the schedule mutation must void the standing declaration"
        )
        with pytest.raises(ValidationError) as raised:
            _file(
                test_organisation,
                _stamp_fileable_boxes(f8),
                test_user,
            )
        assert raised.value.code == "retained_assets_undeclared"

    def test_b4_the_redeclare_remedy_files(
        self,
        test_organisation: Organisation,
        test_user: Any,
    ) -> None:
        """After b3's void, the operator re-declares over the NEW
        schedule → the filing succeeds (the two-call remedy)."""
        f8 = _computed(self._draft_f8(test_organisation))
        GSTReturnService.declare_final_return(
            org_id=test_organisation.id,
            return_id=f8.id,
            retained_assets_total_omv=Decimal("0"),
            retained_assets_none=True,
            going_concern_exception=False,
        )
        GSTReturnService.add_retained_asset(
            org_id=test_organisation.id,
            return_id=f8.id,
            description="Company car retained post-deregistration",
            open_market_value=Decimal("45000.0000"),
            input_tax_claimed=True,
            going_concern_transfer=False,
            acquired_as_going_concern=False,
            source_document_ref="INV-2026-0042",
        )
        GSTReturnService.declare_final_return(
            org_id=test_organisation.id,
            return_id=f8.id,
            retained_assets_total_omv=Decimal("45000.0000"),
            retained_assets_none=False,
            going_concern_exception=False,
        )
        f8.refresh_from_db()
        assert f8.retained_asset_declaration is not None
        stamped = _stamp_fileable_boxes(f8)
        # P237/M04 (the exact-box gate): the qualifying OMV (S$45,000,
        # input-tax-claimed) now ROUTES through Boxes 1/6 at file time —
        # the re-declare remedy files with the routed figures (the
        # pre-P237 fixture's 10000/900 stamps read as understated under
        # the new typed retained_asset_boxes_incomplete gate; the
        # remedy's own intent — the two-call redeclare then files — is
        # unchanged)
        stamped.box1_std_rated_supplies = Decimal("45000.0000")
        stamped.box4_total_supplies = Decimal("45000.0000")
        stamped.box6_output_tax = Decimal("4050.0000")
        stamped.box8_net_gst = Decimal("4050.0000")
        stamped.box18_net_gst_copy = Decimal("4050.0000")
        stamped.box20_total_tax = Decimal("4050.0000")
        stamped.save()
        stamped.refresh_from_db()
        filed = _file(test_organisation, stamped, test_user)
        assert filed.status == "FILED"


# ---------------------------------------------------------------------------
# b5 — the schema-source pins (the p18 doctrine)
# ---------------------------------------------------------------------------


class TestF8SchemaSourcePinsP232:
    @pytest.mark.parametrize(
        ("label", "pattern"),
        [
            (
                "the widened status CHECK carries EXPIRED (CREATE TABLE)",
                r"status\s+VARCHAR\(20\)\s+NOT\s+NULL\s+DEFAULT\s+'DRAFT'[\s\S]{0,400}?CHECK\s*\(\s*status\s+IN\s*\(\s*'DRAFT',\s*'COMPUTED',\s*'REVIEWED',\s*'FILED',\s*'AMENDED',\s*'EXPIRED'\s*\)\s*\)",
            ),
            (
                "the CREATE TABLE source_return_id carries NO inline "
                "REFERENCES (the named rung FK is the sole one)",
                r"source_return_id\s+UUID\s*,",
            ),
            (
                "the immutability trigger sanctions the AMENDED-row evidence append",
                r"OLD\.status\s*=\s*'AMENDED'[\s\S]{0,200}?AND\s+NEW\.status\s*=\s*'AMENDED'",
            ),
        ],
    )
    def test_b5_the_schema_source_pins(self, label: str, pattern: str) -> None:
        source = SCHEMA.read_text(encoding="utf-8")
        assert re.search(pattern, source) is not None, f"the v1.2.74 rung pin failed: {label}"
