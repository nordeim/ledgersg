"""P151 / Leg A — the structured filing declaration (audit 2's H-02
short-term + M-02): the JSONB record that replaces free-text `notes`
as the filing's evidence surface.

The problem (confirmed at source at ``e476c358``): the FILED record's
evidence — the override deltas, the reason, the myTax confirmation —
lives in a formatted string appended to ``notes``; there is no
structured query surface and no cryptographic proof of what was
submitted vs what the subledger computed. Disputes resolve to
screenshots, not receipts.

The fix (the audit's own shape, rung v1.2.40 COLUMN-ONLY):
``core.gst_return.filing_declaration`` — written once at the FILED
transition: the 21 boxes as filed, the computed snapshot (pre-override)
with its SHA-256, the structured overrides array ({box, computed,
filed, reason, filer, at} — M-02's own shape), the myTax confirmation,
and the amendments array (``amend_return`` appends structured entries).
The human-readable notes line is RETAINED (display); the declaration
is the query/hash surface.
"""

import hashlib
import json
import uuid
from datetime import date
from pathlib import Path

import pytest
from django.utils import timezone

from apps.core.models import AppUser, GSTReturn, Organisation, Role, UserOrganisation
from apps.gst.services.return_service import GSTReturnService

pytestmark = pytest.mark.django_db

DEC_BOXES = ("box1_std_rated_supplies", "box6_output_tax", "box8_net_gst")


def _book(email_domain: str = "p151.test"):
    """A factor-less privileged owner (the standing P150 grandfather) +
    an org + a COMPUTED return ready to file."""
    user = AppUser.objects.create(
        id=uuid.uuid4(),
        email=f"filer@{email_domain}",
        full_name="P151 Filer",
        is_active=True,
        mfa_enrolment_deadline=timezone.now() + timezone.timedelta(days=14),
    )
    user.set_password("testpassword123")
    user.save()
    org = Organisation.objects.create(
        name=f"Decl Org {email_domain}",
        uen=f"UEN{uuid.uuid4().hex[:8]}",
        gst_registered=False,
    )
    role = Role.objects.create(
        org=org,
        name="Owner",
        can_manage_org=True,
        can_file_gst=True,
    )
    UserOrganisation.objects.create(
        user=user, org=org, role=role, is_default=True, accepted_at=timezone.now()
    )
    gst_return = GSTReturn.objects.create(
        org=org,
        return_type="F5",
        period_start=date(2026, 1, 1),
        period_end=date(2026, 1, 31),
        filing_due_date=date(2026, 2, 28),
        status="COMPUTED",
        # a computed position: the subledger's word
        box1_std_rated_supplies="10000.0000",
        box6_output_tax="900.0000",
        box8_net_gst="900.0000",
        box4_total_supplies="10000.0000",
        box18_net_gst_copy="900.0000",
        box20_total_tax="900.0000",
        computed_at=timezone.now(),
    )
    return user, org, gst_return


class TestTheDeclarationP151:
    def test_a_plain_filing_writes_the_declaration(self) -> None:
        """THE fix: the FILED transition writes the structured record —
        the boxes as filed, the filer, the timestamp, the myTax
        confirmation, the snapshot with its hash, the empty
        amendments."""
        user, org, gst_return = _book()
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            filing_reference="MYTAX-2026-01",
        )
        d = filed.filing_declaration
        assert d is not None, "the declaration exists"
        assert d["filer"] == str(user.id)
        assert d["filed_at"] is not None
        assert d["filing_reference"] == "MYTAX-2026-01"
        assert d["amendments"] == []
        assert d["boxes"]["box1_std_rated_supplies"] == "10000.0000"
        assert d["boxes"]["box6_output_tax"] == "900.0000"
        # the computed snapshot: the subledger's word, pre-override
        assert d["computed_snapshot"]["box1_std_rated_supplies"] == "10000.0000"

    def test_the_snapshot_hash_is_verifiable(self) -> None:
        """The cryptographic proof — P201 RE-AIM: the SHA-256 covers
        the canonical JSON of BOTH shapes (``boxes`` — the as-filed
        figures — AND ``computed_snapshot`` — the subledger's word);
        anyone can recompute it from the declaration's own two shapes
        and compare. The pre-P201 hash covered the snapshot only,
        leaving the as-filed boxes outside the receipt (the blind
        spot that hid the IGDS file-seam leak)."""
        user, org, gst_return = _book()
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=gst_return.id, filed_by_id=user.id
        )
        d = filed.filing_declaration
        assert d is not None, "the declaration exists"
        canonical = json.dumps(
            {"boxes": d["boxes"], "computed_snapshot": d["computed_snapshot"]},
            sort_keys=True,
        )
        expected = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        assert d["snapshot_sha256"] == expected

    def test_an_override_filing_carries_the_structured_overrides(self) -> None:
        """M-02's own shape: {box, computed, filed, reason, filer, at} —
        the query surface ('all filings with Box 6 overrides > $X'),
        not a formatted string. The P108 review gate: filer-written
        figures require the REVIEWED transition first."""
        user, org, gst_return = _book()
        GSTReturn.objects.filter(pk=gst_return.pk).update(status="REVIEWED")
        filed = GSTReturnService.file_return(
            org_id=org.id,
            return_id=gst_return.id,
            filed_by_id=user.id,
            boxes={"box6_output_tax": "850.0000"},
            override_reason="P151: the tourist-refund adjustment",
        )
        d = filed.filing_declaration
        assert len(d["overrides"]) == 1
        entry = d["overrides"][0]
        assert entry["box"] == "box6_output_tax"
        assert entry["computed"] == "900.0000"
        assert entry["filed"] == "850.0000"
        assert entry["reason"] == "P151: the tourist-refund adjustment"
        assert entry["filer"] == str(user.id)
        assert entry["at"] is not None
        # the boxes-as-filed carry the override; the snapshot keeps the computed word
        assert d["boxes"]["box6_output_tax"] == "850.0000"
        assert d["computed_snapshot"]["box6_output_tax"] == "900.0000"

    def test_the_amendment_appends_the_structured_entry(self) -> None:
        """M-02's second half: the amendment trail — a structured
        {reason, filer, at, previous_status} entry, not a timestamped
        string append."""
        user, org, gst_return = _book()
        GSTReturnService.file_return(
            org_id=org.id, return_id=gst_return.id, filed_by_id=user.id
        )
        amended = GSTReturnService.amend_return(
            org_id=org.id,
            return_id=gst_return.id,
            reason="P151: the box-6 correction",
            filer_id=user.id,
        )
        d = amended.filing_declaration
        assert len(d["amendments"]) >= 1  # P312: the reversal disclosure may append
        entry = d["amendments"][0]
        assert entry["reason"] == "P151: the box-6 correction"
        assert entry["filer"] == str(user.id)
        assert entry["at"] is not None
        assert entry["previous_status"] == "FILED"

    def test_a_pre_rung_row_amends_without_a_crash(self) -> None:
        """The honest fallback: a pre-v1.2.40 FILED row has no
        declaration; the amendment still works (the notes-only trail,
        disclosed) — never a crash on the legacy book. The legacy row is
        created directly (status FILED at INSERT — the immutability
        trigger guards UPDATE/DELETE, not the pre-rung book's own
        shape)."""
        user, org, gst_return = _book()
        legacy = GSTReturn.objects.create(
            org=org,
            return_type="F5",
            period_start=date(2026, 2, 1),
            period_end=date(2026, 2, 28),
            filing_due_date=date(2026, 3, 31),
            status="FILED",
            filed_at=timezone.now(),
            filed_by=user,
            iras_confirmation="LEGACY-2026-01",
            notes="",
            # the pre-rung shape: no declaration
            filing_declaration=None,
        )
        amended = GSTReturnService.amend_return(
            org_id=org.id,
            return_id=legacy.id,
            reason="P151: the legacy amendment",
            filer_id=user.id,
        )
        assert amended.status == "AMENDED"
        assert "Amendment: P151: the legacy amendment" in (amended.notes or "")
        assert amended.filing_declaration is None, "the legacy row stays NULL (the honest state)"

    def test_the_detail_serializer_surfaces_the_declaration(self) -> None:
        """The read surface: the detail's `filing_declaration` block —
        the API consumer's receipt."""
        from apps.gst.serializers import GSTReturnDetailSerializer

        user, org, gst_return = _book()
        filed = GSTReturnService.file_return(
            org_id=org.id, return_id=gst_return.id, filed_by_id=user.id
        )
        data = GSTReturnDetailSerializer(filed).data
        assert "filing_declaration" in data
        assert data["filing_declaration"]["snapshot_sha256"] == (
            filed.filing_declaration["snapshot_sha256"]
        )


class TestTheRungSourceGatesP151:
    def test_the_schema_rung_carries_the_column(self) -> None:
        sql = (Path("database_schema.sql")).read_text(encoding="utf-8")
        assert "filing_declaration" in sql, "the v1.2.40 column"
        # P158/P189 in-step: v1.2.51 -> v1.2.52 (the retained-asset schedule rung, M-08).
        # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P198 in-step: v1.2.56 -> v1.2.57 (the passkey-arm probe-ladder rung — ADD COLUMN ONLY).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
# P209 in-step: v1.2.62 -> v1.2.63 (the operator-unlock word rung — FUNCTION + CONSTRAINT rider).
# P239 in-step: 42/141/37 -> 43/144/38 (the settlement-allocation
# ledger rung — gst.settlement_allocation + its THREE §17b policies
# + its trg_audit trigger; header v1.2.77 -> v1.2.78).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# the census HOLDS at 45/150: an index adds neither a table
# nor a policy).
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 45/150).
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 45/150 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
        # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P324 in-step: the v1.2.105 filing-evidence rung re-pin.
        # P325 in-step: the v1.2.106 statutory-retention rung re-pin
        # (the L-4 classification five).
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in sql, "the header bump"
        assert "-- Version:    1.2.40" not in sql.split("VERSION CHANGELOG")[0]

    def test_the_model_carries_the_field(self) -> None:
        model = (Path("apps/core/models/gst_return.py")).read_text(encoding="utf-8")
        assert "filing_declaration" in model, "the model field"
