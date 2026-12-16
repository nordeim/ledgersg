"""
P221 (report 3's A3-M05 / report 2's M-03 / the register's LSG-04
row, registered since P217) — the IGDS evidence-model wave: the
approval's own evidence triple, pinned.

The finding (validated at source THIS session):
``OrganisationSettingsSerializer.igds_approved`` is a bare
``BooleanField`` — the settings PATCH flips IGDS on with NO approval
reference, NO effective date, NO attestation, NO audit emission, and
every read surface reports the approval as a plain boolean with
nothing labelling the declaration "declared, not IRAS-verified" (the
report's own labelling demand). IRAS requires Comptroller approval
for IGDS; an evidence-free self-declaration opens F5 Boxes 18-21
and forces MONTHLY.

The fix (schema rung v1.2.67 — ADD COLUMN ONLY x3 + one CHECK, the
census HOLDS at 42/141, the P111/P203 precedent):
``core.organisation`` gains ``igds_approval_reference VARCHAR(100)``
+ ``igds_approval_date DATE`` + ``igds_attestation_text
VARCHAR(500)``; the settings PATCH requires the reference + a
not-future date when flipping the approval ON; un-approving clears
the triple; the toggle emits the typed critical audit rows; every
read surface gains the sibling ``igds_verification: "declared"``
key (the operator's own claim, labelled as such).

The gate rows (14):
1. the evidence-required rows (2) — the approval WITHOUT evidence
   refused; WITH evidence lands;
2. the date-bound row (1) — a future approval date refused;
3. the CHECK-coherence rows (2) — evidence NULL when off, the
   reference present when on (the DB-level truth);
4. the un-approve row (1) — the flag OFF clears the triple;
5. the audit rows (2) — the approve/un-approve emissions;
6. the label rows (2) — the settings GET + the org payload carry
   ``igds_verification: "declared"``;
7. the schema-file pin (1) — the rung rides in database_schema.sql
   under the v1.2.67 header;
8. the existing-contract controls (3) — the monthly force, the
   gst-registered requirement, and the hard-monthly refusal keep
   their exact P207 behaviour.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from apps.core.models import AppUser, AuditEventLog, Organisation

if TYPE_CHECKING:
    from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_FILE = BACKEND_ROOT / "database_schema.sql"
VIEWS_FILE = BACKEND_ROOT / "apps/core/views/organisations.py"


def _user() -> AppUser:
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    return AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p221_igds_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P221 IGDS Evidence",
        is_active=True,
        email_verified_at=dj_tz.now(),
        # the P150 grandfather stamp (the p207 gate's own shape): the
        # factor-less privileged Owner passes the gst_settings step-up
        # gate while the enrolment window is open — the seam under test
        # is the evidence surface, not the MFA ladder
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
    )


def _org(
    gst_registered: bool = True,
    igds: bool = False,
    frequency: str = "QUARTERLY",
) -> Organisation:
    _kw = {}
    if igds:
        # P221: an approved org is born WITH its evidence (the CHECK's
        # own truth — an approval without a reference is the finding).
        _kw = {
            "igds_approval_reference": "IGDS-FIXTURE-0001",
            "igds_approval_date": date(2026, 1, 1),
        }
    return Organisation.objects.create(
        id=uuid.uuid4(),
        name=f"P221 IGDS Org {uuid.uuid4().hex[:4]}",
        legal_name="P221 IGDS Org Pte Ltd",
        uen=f"IGDS{uuid.uuid4().hex[:6].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=gst_registered,
        gst_reg_number="M12345678" if gst_registered else "",
        gst_reg_date=date(2024, 1, 1) if gst_registered else None,
        gst_scheme="STANDARD",
        gst_filing_frequency=frequency,
        igds_approved=igds,
        fy_start_month=1,
        base_currency="SGD",
        timezone="Asia/Singapore",
        is_active=True,
        **_kw,
    )


def _owner(org: Organisation, user: AppUser) -> None:
    from apps.core.models import Role, UserOrganisation

    role = Role.objects.create(
        org=org,
        name="Owner",
        description="Full access",
        can_manage_org=True,
        can_manage_users=True,
        can_manage_coa=True,
        can_create_invoices=True,
        can_approve_invoices=True,
        can_void_invoices=True,
        can_create_journals=True,
        can_manage_banking=True,
        can_file_gst=True,
        can_view_reports=True,
        can_export_data=True,
        is_system=True,
    )
    UserOrganisation.objects.create(
        user=user,
        org=org,
        role=role,
        is_default=True,
        accepted_at=datetime.now(),
    )


def _client(user: AppUser) -> APIClient:
    from rest_framework.test import APIClient
    from rest_framework_simplejwt.tokens import RefreshToken

    client = APIClient()
    refresh = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client


def _substrate(
    gst_registered: bool = True,
    igds: bool = False,
    frequency: str = "QUARTERLY",
) -> tuple[APIClient, Organisation]:
    user = _user()
    org = _org(gst_registered, igds, frequency)
    # P221: an approved org is born WITH its evidence (the CHECK's own
    # truth — an approval without a reference is the finding itself).
    if igds:
        org.igds_approval_reference = "IGDS-FIXTURE-0001"
        org.igds_approval_date = date(2026, 1, 1)
    _owner(org, user)
    return _client(user), org


# ---------------------------------------------------------------------------
# 1. the evidence-required rows (RED on the P220 tree)
# ---------------------------------------------------------------------------


class TestTheEvidenceRequirementP221:
    def test_a1_approval_without_evidence_refused(self) -> None:
        """THE row the finding names: flipping IGDS on WITHOUT the
        approval reference is the evidence-free self-declaration the
        report rejects — refused with the typed field error naming
        the missing evidence. (RED on the P220 tree: the bare
        boolean lands.)"""
        client, org = _substrate()
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"igds_approved": True},
            format="json",
        )
        assert response.status_code == 400, response.data
        assert "igds_approval_reference" in response.data["error"][
            "details"
        ]["field_errors"], response.data
        org.refresh_from_db()
        assert org.igds_approved is False, "nothing persisted"

    def test_a2_approval_with_evidence_lands(self) -> None:
        """The approval WITH its evidence triple lands (200) — the
        reference + date named in updated_fields beside the flag."""
        client, org = _substrate()
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {
                "igds_approved": True,
                "igds_approval_reference": "IGDS-2026-0042",
                "igds_approval_date": "2026-06-01",
            },
            format="json",
        )
        assert response.status_code == 200, response.data
        for f in (
            "igds_approved",
            "igds_approval_reference",
            "igds_approval_date",
        ):
            assert f in response.data["updated_fields"], (
                f"{f} must be named in updated_fields — "
                f"got {response.data['updated_fields']!r}"
            )
        org.refresh_from_db()
        assert org.igds_approved is True
        assert org.igds_approval_reference == "IGDS-2026-0042"
        assert str(org.igds_approval_date) == "2026-06-01"
        assert org.gst_filing_frequency == "MONTHLY", "the force rides"

    def test_a3_future_approval_date_refused(self) -> None:
        """The date bound (the P206 org-today convention): a future
        approval date is refused — the Comptroller's approval is a
        past fact, never a scheduled one."""
        from django.utils import timezone as dj_tz

        tomorrow = dj_tz.localdate() + __import__("datetime").timedelta(days=1)
        client, org = _substrate()
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {
                "igds_approved": True,
                "igds_approval_reference": "IGDS-2026-0042",
                "igds_approval_date": str(tomorrow),
            },
            format="json",
        )
        assert response.status_code == 400, response.data
        assert "igds_approval_date" in response.data["error"]["details"][
            "field_errors"
        ], response.data


# ---------------------------------------------------------------------------
# 2. the CHECK-coherence + un-approve rows (RED on the P220 tree)
# ---------------------------------------------------------------------------


class TestTheCoherenceP221:
    def test_b1_the_schema_check_coherence(self) -> None:
        """The DB-level truth: the evidence columns ride in
        core.organisation (the schema-file pin arm of the CHECK —
        the v1.2.67 rung's own three columns + the constraint)."""
        s = SCHEMA_FILE.read_text(encoding="utf-8")
        for needle in (
            "igds_approval_reference",
            "igds_approval_date",
            "igds_attestation_text",
            "chk_igds_evidence",
        ):
            assert needle in s, f"{needle} must ride in the schema file"
        assert "v1.2.67" in s, "the rung header must be stamped"

    def test_b2_the_orm_columns_exist(self) -> None:
        """The ORM's matching fields (the P203 ADD COLUMN precedent:
        the model declares what the DDL carries, db_column exact)."""
        org = Organisation(
            igds_approval_reference="X",
            igds_approval_date=date(2026, 1, 1),
            igds_attestation_text="note",
        )
        assert org.igds_approval_reference == "X"
        assert org.igds_attestation_text == "note"

    def test_b3_unapprove_clears_the_triple(self) -> None:
        """Un-approving is the operator's own revocation: the flag OFF
        clears the evidence triple (the row's own coherence — a
        withdrawn approval carries no live evidence)."""
        client, org = _substrate(igds=True, frequency="MONTHLY")
        org.igds_approval_reference = "IGDS-OLD"
        org.igds_approval_date = date(2026, 1, 1)
        org.save()
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"igds_approved": False},
            format="json",
        )
        assert response.status_code == 200, response.data
        org.refresh_from_db()
        assert org.igds_approved is False
        assert org.igds_approval_reference is None
        assert org.igds_approval_date is None


# ---------------------------------------------------------------------------
# 3. the audit rows (RED on the P220 tree)
# ---------------------------------------------------------------------------


class TestTheAuditEmissionP221:
    # P235: the typed shape (the tests-tree mypy slice)
    def _last_rows(self, org: Organisation, action: str) -> list[AuditEventLog]:
        return list(
            AuditEventLog.objects.filter(
                action=action,
                entity_schema="core",
                entity_table="organisation",
                entity_id=org.id,
            ).order_by("-id")[:1]
        )

    def test_c1_the_approve_emission(self) -> None:
        """The report's "+ audit" arm: the approval toggle emits the
        typed IGDS_APPROVAL_DECLARED row (critical — the privileged
        mutation and its audit row commit atomically, the P126
        doctrine), the payload carrying the evidence triple."""
        client, org = _substrate()
        client.patch(
            f"/api/v1/{org.id}/settings/",
            {
                "igds_approved": True,
                "igds_approval_reference": "IGDS-2026-0042",
                "igds_approval_date": "2026-06-01",
            },
            format="json",
        )
        rows = self._last_rows(org, "IGDS_APPROVAL_DECLARED")
        assert rows, "the approve PATCH must emit IGDS_APPROVAL_DECLARED"
        payload = rows[0].new_data or {}
        assert payload.get("igds_approval_reference") == "IGDS-2026-0042"

    def test_c2_the_unapprove_emission(self) -> None:
        """The withdrawal emits its own typed row (the revocation is
        its own auditable act)."""
        client, org = _substrate(igds=True, frequency="MONTHLY")
        client.patch(
            f"/api/v1/{org.id}/settings/",
            {"igds_approved": False},
            format="json",
        )
        rows = self._last_rows(org, "IGDS_APPROVAL_WITHDRAWN")
        assert rows, "the un-approve PATCH must emit IGDS_APPROVAL_WITHDRAWN"


# ---------------------------------------------------------------------------
# 4. the label rows (RED on the P220 tree)
# ---------------------------------------------------------------------------


class TestTheHonestLabelP221:
    def test_d1_the_settings_get_carries_the_label(self) -> None:
        """The report's labelling arm: the settings GET answers
        ``igds_verification: "declared"`` beside the boolean — the
        declaration is the operator's own claim, labelled as such
        ("declared, not IRAS-verified")."""
        client, org = _substrate(igds=True, frequency="MONTHLY")
        response = client.get(f"/api/v1/{org.id}/settings/")
        assert response.status_code == 200, response.data
        assert response.data.get("igds_verification") == "declared", (
            f"the settings GET must label the declaration — "
            f"got {response.data.get('igds_verification')!r}"
        )

    def test_d2_the_org_payload_carries_the_label(self) -> None:
        """The org payload's IGDS pair gains the same sibling key."""
        client, org = _substrate(igds=True, frequency="MONTHLY")
        response = client.get(f"/api/v1/{org.id}/")
        assert response.status_code == 200, response.content
        import json as _json

        body = _json.loads(response.content)
        assert body.get("igds_verification") == "declared", (
            f"the org payload must label the declaration — "
            f"got {body.get('igds_verification')!r}"
        )


# ---------------------------------------------------------------------------
# 5. the existing-contract controls (green before and after)
# ---------------------------------------------------------------------------


class TestTheP207ContractsHold:
    def test_e1_the_monthly_force_rides(self) -> None:
        """Control: the approval with evidence still forces MONTHLY
        (the P207 statutory obligation rides the evidence-bearing
        approval exactly)."""
        client, org = _substrate()
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {
                "igds_approved": True,
                "igds_approval_reference": "IGDS-2026-0042",
                "igds_approval_date": "2026-06-01",
            },
            format="json",
        )
        assert response.status_code == 200, response.data
        org.refresh_from_db()
        assert org.gst_filing_frequency == "MONTHLY"

    def test_e2_igds_requires_gst_registration(self) -> None:
        """Control: the gst-registered requirement keeps its P207
        refusal (evidence or not — an unregistered org cannot hold
        the approval)."""
        client, org = _substrate(gst_registered=False)
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {
                "igds_approved": True,
                "igds_approval_reference": "IGDS-2026-0042",
                "igds_approval_date": "2026-06-01",
            },
            format="json",
        )
        assert response.status_code == 400, response.data
        assert "igds_approved" in response.data["error"]["details"][
            "field_errors"
        ], response.data

    def test_e3_the_hard_monthly_refusal_holds(self) -> None:
        """Control: the hard-monthly refusal (an approved org cannot
        move off MONTHLY) keeps its exact P207 shape."""
        client, org = _substrate(igds=True, frequency="MONTHLY")
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"gst_filing_frequency": "QUARTERLY"},
            format="json",
        )
        assert response.status_code == 400, response.data
        assert "gst_filing_frequency" in response.data["error"]["details"][
            "field_errors"
        ], response.data
