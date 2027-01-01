"""
P223 (the report-5/report-6 actionable-follow-ups wave) — the six
code rows the two 2026-12-15 independent audit reports validated live
or at source THIS session, pinned.

The findings (each validated on THIS stack before the plan was written):

* **M02 (report 5):** ``POST /journal-entries/entries/`` with a
  balanced NEGATIVE pair (``debit=-5`` / ``credit=-5``) answered
  ``500 internal_error`` — the serializer pair has no ``min_value``,
  so the DB's ``chk_base_debit_xor_credit`` CHECK raises the
  IntegrityError and the request dies the 500 (reproduced live this
  session; the log names the constraint).
* **M03 (report 5):** the settings PATCH with an UNKNOWN key answered
  ``200 "Settings updated successfully"`` + ``updated_fields: []``
  (the false-success class — reproduced live), and
  ``gst_dereg_date`` EARLIER than ``gst_reg_date`` was accepted
  (``200`` — an impossible statutory chronology, reproduced live).
* **M05 (report 6, LSG8-M05):** on an APPROVED org, evidence-only
  PATCHes bypassed every IGDS rule — a future ``igds_approval_date``
  (2027-01-01) and then a NULL date both landed ``200`` while the
  approval stayed active (reproduced live this session).
* **M06 (report 5, LSG8-M06):** ``AuditEventLog.emit``'s non-critical
  branch has no savepoint — a failed emission poisons the caller's
  transaction (the exact P221-bug #4 class; validated at source).
* **M09 (report 6, LSG8-M09):** ``audit.append_event``'s
  ``('core','organisation')`` branch assigns ``v_org_id := v_src_id``
  WITHOUT the live-row existence check every other whitelisted
  subject carries (validated at source).
* **L01 (report 6, LSG8-L01):** the settings GET hard-codes
  ``igds_verification: "declared"`` — an unapproved (or withdrawn)
  org still reads ``"declared"`` (reproduced live this session).

The fix (all serializer/view/schema-function code — NO schema rung,
the census HOLDS at 42/141 and the version HOLDS at v1.2.67):

1. the journal line pair gains ``min_value=Decimal("0")`` (the DB
   CHECK surfaces as the typed 400, never the 500);
2. the IGDS evidence rules extend to ANY IGDS-keyed write on an
   approved org (the reference present + the date present and not
   future — the evidence-only class joins the toggle class);
3. both hard-coded label literals read the truthful
   ``"declared" if approved else "none"``;
4. the settings PATCH refuses unknown keys with the typed 400
   ``unknown_settings_key`` + enforces the dereg-after-reg ordering;
5. the non-critical emit wraps its cursor in ``transaction.atomic()``
   (a savepoint — a failed emission rolls back only itself);
6. the append_event organisation branch gains the live-row SELECT
   (the NULL keeps the existing unknown-org refusal).

The gate rows (14): the negative-amount pair (2), the evidence-only
IGDS pair + the withdrawal control (3), the truthful label pair (2),
the unknown-key + dereg-ordering pair + the control (3), the
savepoint row (1), the org-existence trio (3).
"""

from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from django.utils import timezone as dj_tz
from rest_framework import status

from apps.core.models import AppUser, AuditEventLog, Organisation
from tests.conftest import mint_refresh

if TYPE_CHECKING:
    from rest_framework.test import APIClient

    from apps.core.models import Account, FiscalPeriod

pytestmark = pytest.mark.django_db

BACKEND_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_FILE = BACKEND_ROOT / "database_schema.sql"


# ---------------------------------------------------------------------------
# the M02 rows — the negative journal amounts (the 500 class)
# ---------------------------------------------------------------------------


def _tomorrow() -> date:
    """P341: the future-date rule is tested against the RUN date — a
    literal 'future' date (2027-01-01) is in the past on any later run."""
    from datetime import timedelta

    from django.utils import timezone as dj_tz

    return dj_tz.localdate() + timedelta(days=1)


class TestNegativeJournalAmountsP223:
    def test_a1_balanced_negative_pair_is_the_typed_400(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """THE row the report's E16 names: a balanced NEGATIVE pair
        (debit=-5/credit=0 × 2 — the pair that passed every serializer
        gate and died the 500 on the DB CHECK) must be the typed 400
        naming the non-negativity rule. (RED on the unfixed tree: the
        500 ``internal_error``.)"""
        url = f"/api/v1/{test_organisation.id}/journal-entries/entries/"
        ar = test_accounts["1410"]
        rev = test_accounts["4000"]
        response = auth_client.post(
            url,
            {
                "entry_date": "2026-12-15",
                "source_type": "MANUAL",
                "narration": "p223 negative pair",
                "fiscal_period_id": str(test_fiscal_period.id),
                "lines": [
                    {
                        "account_id": str(ar.id),
                        "description": "negative debit",
                        "debit": "-5",
                        "credit": "0",
                    },
                    {
                        "account_id": str(rev.id),
                        "description": "negative credit",
                        "debit": "0",
                        "credit": "-5",
                    },
                ],
            },
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"the negative pair must be the typed 400, got {response.status_code}: {response.data}"
        )
        body = response.json() if hasattr(response, "json") else dict(response.data)
        assert body.get("error", {}).get("code") != "internal_error", (
            "the 500-class internal_error shape must never answer a client-input error"
        )

    def test_a2_single_negative_debit_alone_is_the_typed_400(
        self,
        auth_client: APIClient,
        test_organisation: Organisation,
        test_accounts: dict[str, Account],
        test_fiscal_period: FiscalPeriod,
    ) -> None:
        """The single-line arm: one negative debit (unbalanced —
        already refused, but on the NON-NEGATIVITY rule, not the
        balance rule alone — the field error names the bound)."""
        url = f"/api/v1/{test_organisation.id}/journal-entries/entries/"
        ar = test_accounts["1410"]
        response = auth_client.post(
            url,
            {
                "entry_date": "2026-12-15",
                "source_type": "MANUAL",
                "narration": "p223 single negative",
                "fiscal_period_id": str(test_fiscal_period.id),
                "lines": [
                    {
                        "account_id": str(ar.id),
                        "description": "negative debit",
                        "debit": "-5",
                        "credit": "0",
                    }
                ],
            },
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"got {response.status_code}: {response.data}"
        )


# ---------------------------------------------------------------------------
# the M05 rows — the evidence-only IGDS writes (the bypass class)
# ---------------------------------------------------------------------------


def _p223_user() -> AppUser:
    from datetime import timedelta

    return AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"p223_{uuid.uuid4().hex[:8]}@example.com",
        full_name="P223 Followups",
        is_active=True,
        email_verified_at=dj_tz.now(),
        # the P150 grandfather stamp (the p221 gate's own shape): the
        # factor-less privileged Owner passes the gst_settings step-up
        # gate while the enrolment window is open
        mfa_enrolment_deadline=dj_tz.now() + timedelta(days=14),
    )


def _p223_org(**kwargs: object) -> Organisation:
    _igds = kwargs.pop("igds", False)
    _kw: dict[str, object] = {}
    if _igds:
        _kw = {
            "igds_approval_reference": "IGDS-P223-0001",
            "igds_approval_date": date(2026, 1, 1),
        }
    return Organisation.objects.create(
        id=uuid.uuid4(),
        name=f"P223 Org {uuid.uuid4().hex[:4]}",
        legal_name="P223 Org Pte Ltd",
        uen=f"P223{uuid.uuid4().hex[:6].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M12345678X",
        gst_reg_date=date(2024, 1, 1),
        gst_scheme="STANDARD",
        gst_filing_frequency="MONTHLY" if _igds else "QUARTERLY",
        igds_approved=bool(_igds),
        fy_start_month=1,
        base_currency="SGD",
        timezone="Asia/Singapore",
        is_active=True,
        **_kw,
    )


def _p223_client_and_org(igds: bool) -> tuple[APIClient, Organisation]:
    from rest_framework.test import APIClient

    from apps.core.models import Role, UserOrganisation

    user = _p223_user()
    org = _p223_org(igds=igds)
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
        accepted_at=dj_tz.now(),
    )
    client = APIClient()
    refresh = mint_refresh(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {str(refresh.access_token)}")
    return client, org


class TestIGDSEvidenceOnlyWritesP223:
    def test_b1_evidence_only_future_date_refused(self) -> None:
        """THE row the report's LSG8-M05 names: on an APPROVED org, a
        PATCH carrying ONLY ``igds_approval_date`` with a FUTURE date
        must be refused — the future-date rule extends to the
        evidence-only write. (RED on the unfixed tree: 200 + the
        impossible date persisted.)"""
        client, org = _p223_client_and_org(igds=True)
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"igds_approval_date": _tomorrow().isoformat()},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"the evidence-only future date must be refused — got "
            f"{response.status_code}: {response.data}"
        )
        org.refresh_from_db()
        assert org.igds_approval_date == date(2026, 1, 1), (
            "nothing persisted — the original evidence stays"
        )

    def test_b2_evidence_only_null_date_refused(self) -> None:
        """The second arm of the same finding: a PATCH carrying ONLY
        a NULL date must be refused — an approved org cannot hold the
        approval without its effective date. (RED on the unfixed
        tree: 200 + the NULL landed with the approval still active.)"""
        client, org = _p223_client_and_org(igds=True)
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"igds_approval_date": None},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"got {response.status_code}: {response.data}"
        )
        org.refresh_from_db()
        assert org.igds_approval_date == date(2026, 1, 1)

    def test_b3_unapprove_still_clears_the_triple(self) -> None:
        """The control: the P221 withdrawal contract must NOT regress
        — un-approving still clears the whole evidence triple. (GREEN
        on both the unfixed and the fixed tree.)"""
        client, org = _p223_client_and_org(igds=True)
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"igds_approved": False},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        org.refresh_from_db()
        assert org.igds_approved is False
        assert org.igds_approval_reference is None
        assert org.igds_approval_date is None


# ---------------------------------------------------------------------------
# the L01 rows — the truthful label (the "declared" hardcode)
# ---------------------------------------------------------------------------


class TestTheTruthfulIGDSLabelP223:
    def test_c1_unapproved_org_reads_none(self) -> None:
        """THE row the report's LSG8-L01 names: the settings GET on an
        UNAPPROVED org must read ``igds_verification: "none"`` — the
        hard-coded "declared" lied on every unapproved org. (RED on
        the unfixed tree: "declared".)"""
        client, org = _p223_client_and_org(igds=False)
        response = client.get(f"/api/v1/{org.id}/settings/")
        assert response.status_code == status.HTTP_200_OK, response.data
        assert response.data.get("igds_verification") == "none", (
            f"an unapproved org must read 'none' — got {response.data.get('igds_verification')!r}"
        )

    def test_c2_withdrawn_org_reads_none_on_both_surfaces(self) -> None:
        """The parity arm: after a withdrawal the label reads "none"
        on BOTH read surfaces — the settings GET and the org payload
        (the org serializer already carried the truthful method field;
        the settings GET must agree with it). (RED on the unfixed
        tree: the settings GET keeps "declared" after the
        withdrawal.)"""
        client, org = _p223_client_and_org(igds=True)
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"igds_approved": False},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        settings_body = client.get(f"/api/v1/{org.id}/settings/").data
        org_body = client.get(f"/api/v1/{org.id}/").json()
        assert settings_body.get("igds_verification") == "none", (
            f"settings GET after withdrawal: {settings_body.get('igds_verification')!r}"
        )
        assert org_body.get("igds_verification") == "none", (
            f"org payload after withdrawal: {org_body.get('igds_verification')!r}"
        )


# ---------------------------------------------------------------------------
# the M03 rows — the unknown-key false-success + the dereg ordering
# ---------------------------------------------------------------------------


class TestSettingsKeyTruthP223:
    def test_d1_unknown_key_is_the_typed_400(self) -> None:
        """THE row the report's E20 names: a PATCH with an UNKNOWN
        key must be refused with the typed 400 ``unknown_settings_key``
        — never the false-success ``200 "Settings updated
        successfully"`` + ``updated_fields: []``. (RED on the unfixed
        tree: the 200 false success.)"""
        client, org = _p223_client_and_org(igds=False)
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"totally_unknown_field": "x"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"the unknown key must be the typed 400 — got {response.status_code}: {response.data}"
        )

    def test_d2_dereg_before_reg_is_refused(self) -> None:
        """The statutory-chronology arm: ``gst_dereg_date`` EARLIER
        than ``gst_reg_date`` is an impossible record — the typed 400.
        (RED on the unfixed tree: the 200 acceptance reproduced live
        this session.)"""
        client, org = _p223_client_and_org(igds=False)
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"gst_dereg_date": "2023-01-01"},
            format="json",
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST, (
            f"a dereg date before the registration date is impossible — "
            f"got {response.status_code}: {response.data}"
        )
        org.refresh_from_db()
        assert org.gst_dereg_date is None

    def test_d3_valid_dereg_after_reg_lands(self) -> None:
        """The control: a VALID dereg date (after the registration
        date) still lands — the ordering rule must not over-block the
        legitimate F8-preparation write."""
        client, org = _p223_client_and_org(igds=False)
        response = client.patch(
            f"/api/v1/{org.id}/settings/",
            {"gst_dereg_date": "2026-12-31"},
            format="json",
        )
        assert response.status_code == status.HTTP_200_OK, response.data
        org.refresh_from_db()
        assert org.gst_dereg_date == date(2026, 12, 31)


# ---------------------------------------------------------------------------
# the M06 row — the non-critical emit savepoint
# ---------------------------------------------------------------------------


class TestEmitSavepointP223:
    def test_e1_failed_non_critical_emission_leaves_the_transaction_usable(
        self, test_organisation: Organisation, test_user: AppUser
    ) -> None:
        """THE row the report's LSG8-M06 names: a NON-critical
        ``AuditEventLog.emit`` with a deliberately-invalid action must
        leave the surrounding transaction USABLE — the follow-up write
        in the same atomic block commits (the savepoint proof). (RED on
        the unfixed tree: the poisoned transaction raises on the
        follow-up.)"""
        from django.db import transaction

        from apps.core.models import Contact

        with transaction.atomic():
            # the deliberately-invalid action — the CHECK refuses the
            # word; the non-critical emission must swallow it AT ITS
            # OWN savepoint
            AuditEventLog.emit(
                user_id=test_user.id,
                action="NOT_A_REAL_ACTION_WORD",
                entity_schema="gst",
                entity_table="contact",
                entity_id=None,
                new_data={"p223": "savepoint proof"},
                critical=False,
            )
            # the follow-up write in the SAME transaction block must
            # still work — the emission's failure rolled back only
            # itself
            Contact.objects.create(
                id=uuid.uuid4(),
                org=test_organisation,
                contact_type="CUSTOMER",
                name=f"p223-savepoint-{uuid.uuid4().hex[:8]}",
                email=f"p223sp{uuid.uuid4().hex[:8]}@example.com",
                is_active=True,
            )
        # the block committed: the contact row is visible OUTSIDE it
        assert Contact.objects.filter(name__startswith="p223-savepoint-").exists(), (
            "the follow-up write committed — the transaction survived"
        )


# ---------------------------------------------------------------------------
# the M09 rows — the append_event organisation existence check
# ---------------------------------------------------------------------------


class TestAppendEventOrgExistenceP223:
    def test_f1_nonexistent_org_uuid_refused(self) -> None:
        """THE row the report's LSG8-M09 names: ``audit.append_event``
        with a random (nonexistent) ``core.organisation`` UUID must
        RAISE — the live-subject existence check every other
        whitelisted table carries. (RED on the unfixed tree: the row
        LANDS anchored to the bogus UUID.)"""
        from django.db import connection, transaction

        bogus = uuid.uuid4()
        # the savepoint isolation the emit seam itself now uses: the
        # refusal must not poison THIS transaction either
        with (
            pytest.raises(Exception, match="audit append"),
            transaction.atomic(),
            connection.cursor() as cursor,
        ):
            cursor.execute(
                "SELECT audit.append_event("
                "%s::uuid, %s::text, %s::text, %s::text, %s::uuid, "
                "%s::text, %s::text, %s::uuid, "
                "%s::jsonb, %s::jsonb, %s::inet, %s::text, %s::text)",
                [
                    None,
                    "LOGIN",
                    "core",
                    "organisation",
                    str(bogus),
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                ],
            )
        # and nothing landed
        from django.db import connection as _conn

        with _conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM audit.event_log "
                "WHERE entity_schema='core' AND entity_table='organisation' "
                "AND entity_id = %s",
                [str(bogus)],
            )
            assert cur.fetchone()[0] == 0, "no row for the bogus UUID"

    def test_f2_real_org_uuid_derives_from_the_live_row(
        self, test_organisation: Organisation
    ) -> None:
        """The positive arm: a REAL organisation UUID lands its row
        with the org derived from the LIVE row (the row's org_id IS
        the organisation's own id — the anchor stays truthful)."""
        from django.db import connection

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT audit.append_event("
                "%s::uuid, %s::text, %s::text, %s::text, %s::uuid, "
                "%s::text, %s::text, %s::uuid, "
                "%s::jsonb, %s::jsonb, %s::inet, %s::text, %s::text)",
                [
                    None,
                    "LOGIN",
                    "core",
                    "organisation",
                    str(test_organisation.id),
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                    None,
                ],
            )
            row_id = cursor.fetchone()[0]
        assert row_id is not None
        from django.db import connection as _conn

        with _conn.cursor() as cur:
            cur.execute("SELECT org_id FROM audit.event_log WHERE id = %s", [row_id])
            landed = cur.fetchone()[0]
        assert str(landed) == str(test_organisation.id), (
            "the org anchor derives from the LIVE organisation row"
        )

    def test_f3_the_schema_file_carries_the_existence_check(self) -> None:
        """The schema-file pin: the append_event organisation branch
        in ``database_schema.sql`` must SELECT the live row (the
        existence check) — never the bare assignment."""
        text = SCHEMA_FILE.read_text(encoding="utf-8")
        # the branch must exist AND carry the SELECT — the bare
        # ``v_org_id := v_src_id;`` assignment is the finding's shape
        needle = "SELECT id INTO v_org_id FROM core.organisation"
        assert needle in text, (
            "the append_event organisation branch must carry the "
            "live-row SELECT (the LSG8-M09 existence check)"
        )


# ---------------------------------------------------------------------------
# the negative-amount bound row — the serializer field contract
# ---------------------------------------------------------------------------


class TestTheSerializerBoundP223:
    def test_g1_the_line_fields_carry_the_min_value_bound(self) -> None:
        """The field-contract pin: the journal line serializer pair
        carries ``min_value=Decimal("0")`` — the bound the DB CHECK
        already enforces, surfaced at the serializer as the typed
        400 (the report's own recommended fix)."""
        from apps.journal.serializers import JournalLineCreateSerializer

        for field_name in ("debit", "credit"):
            field = JournalLineCreateSerializer().fields[field_name]
            assert getattr(field, "min_value", None) == Decimal("0"), (
                f"{field_name} must carry min_value=0 — got {getattr(field, 'min_value', None)!r}"
            )
