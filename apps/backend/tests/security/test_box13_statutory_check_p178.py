"""P178 / Leg C — the M-08 DB-CHECK rung (schema v1.2.47
CONSTRAINT-ONLY, the census UNCHANGED at 39/129/34).

The finding (audit 1's M-08 residual leg, registered forward since
P144): the schema has NO CHECK pinning the statutory FILED/AMENDED
record's Box 13 non-negativity. The service gates exist (P146's
F-04: the negative-override entry refusal + the filing-boundary
refusal — the operator is told to carry the adjustment forward), but
they are the ONLY guards: a future service regression could persist a
negative Box 13 onto the FILED record (the statutory record of what
was transcribed to myTax — IRAS accepts no negative value in Box 13)
with nothing at the schema layer to stop it. The ``gst.return`` CHECK
family already pins the derived-total invariants (``chk_box4_total``,
``chk_box8_net``, ``chk_box18_net``, ``chk_box20_total`` — the
DRAFT-exemption shape); Box 13's statutory pin is the missing member.

The rung: ``chk_box13_nonnegative CHECK (status NOT IN
('FILED','AMENDED') OR box13_total_revenue >= 0)`` — the FILED/AMENDED
statuses are the statutory record, the exact boundary the P146 gate
owns. DRAFT/COMPUTED/REVIEWED rows may legitimately carry a negative
COMPUTED box13 (a credit-note-heavy period's honest position) that
the filing boundary then refuses — the rung must not break the
compute path (the P146 boundary doctrine: the refusal IS the
disclosure, at the statutory boundary only).

The live application (the §13 ladder, as the schema-loading
SUPERUSER): a v1.2.47 host re-runs the DO-block — the
``duplicate_object`` handler is the idempotence (PostgreSQL has no
ADD CONSTRAINT IF NOT EXISTS; the P104 precedent). Both live DBs
probed first: ZERO negative box13 rows (the P146 gates have held).
"""

from __future__ import annotations

import re
import uuid
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from django.db import IntegrityError, connection
from django.test import TestCase
from django.utils import timezone

from apps.core.models import GSTReturn, Organisation

SCHEMA = Path(__file__).resolve().parents[2] / "database_schema.sql"


# ---------------------------------------------------------------------------
# 1. the schema-source pins — the rung's own text
# ---------------------------------------------------------------------------


class TestTheSchemaRungP178:
    def test_the_check_exists_in_the_ddl(self) -> None:
        """The rung's DDL: the DO-block ADD CONSTRAINT with the
        duplicate_object idempotence handler (the P104 precedent) —
        today the constraint is absent from the schema file."""
        src = SCHEMA.read_text(encoding="utf-8")
        assert "chk_box13_nonnegative" in src
        m = re.search(
            r"ADD CONSTRAINT chk_box13_nonnegative CHECK \(\s*"
            r"status NOT IN \('FILED',\s*'AMENDED'\)\s*"
            r"OR box13_total_revenue >= 0",
            src,
        )
        assert m is not None, (
            "the rung must add chk_box13_nonnegative with the "
            "FILED/AMENDED statutory shape"
        )
        # the idempotence: the DO-block + the duplicate_object handler
        block = src[src.find("chk_box13_nonnegative") - 400 :]
        assert "EXCEPTION WHEN duplicate_object THEN NULL" in block[
            :1200
        ], "the rung must ride the P104 DO-block idempotence shape"

    def test_the_version_family_moves_in_step(self) -> None:
        """The header bump + the changelog row (the P158/P160/P174
        in-step convention)."""
        src = SCHEMA.read_text(encoding="utf-8")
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
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in src, "the header bumps (P182: the newest rung)"
        assert (
            "v1.2.47 (2026-12-11) — the P178 Box 13 statutory CHECK rung"
            in src
        ), "the P178 changelog row lands above the newest row"

    def test_the_census_holds_constraint_only(self) -> None:
        """CONSTRAINT-ONLY: the rung adds no table, no policy — the
        census stays 39/129/34 (the §13-ladder family rule)."""
        src = SCHEMA.read_text(encoding="utf-8")
        assert "CREATE TABLE" not in src.split("v1.2.47 (2026-12-11)")[
            1
        ][:2500], "the rung block must not create a table"


# ---------------------------------------------------------------------------
# 2. the live-DB pins — the belt-and-braces seam itself
# ---------------------------------------------------------------------------


def _org() -> Organisation:
    return Organisation.objects.create(
        id=uuid.uuid4(),
        name=f"P178 Check Org {uuid.uuid4().hex[:6]}",
        legal_name="P178 Check Org Pte Ltd",
        uen=f"T178{uuid.uuid4().hex[:8].upper()}",
        entity_type="PRIVATE_LIMITED",
        gst_registered=True,
        gst_reg_number="M12345678K",
        gst_reg_date=date(2024, 1, 1),
        fy_start_month=1,
        base_currency="SGD",
        is_active=True,
    )


def _return(
    org: Organisation, *, status: str, box13: Decimal
) -> GSTReturn:
    due = date(2026, 12, 31)
    return GSTReturn.objects.create(
        org=org,
        period_start=due - timedelta(days=31),
        period_end=due - timedelta(days=1),
        filing_due_date=due,
        status=status,
        computed_at=timezone.now() if status != "DRAFT" else None,
        legacy_fallback_rows=0,
        box8_net_gst=Decimal("0"),
        box18_net_gst_copy=Decimal("0"),
        box20_total_tax=Decimal("0"),
        box13_total_revenue=box13,
    )


class TestTheLiveDbConstraintP178(TestCase):
    """The belt-and-braces seam: the schema refuses what only the
    service gates refused before (a direct INSERT — the exact path a
    future service regression, a migrations drift, or a manual psql
    session would take)."""

    def test_the_constraint_exists_on_the_live_table(self) -> None:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT count(*) FROM pg_constraint "
                "WHERE conname = 'chk_box13_nonnegative' "
                "AND conrelid = 'gst.return'::regclass"
            )
            count = cursor.fetchone()[0]
        self.assertEqual(
            count, 1, "chk_box13_nonnegative must exist on gst.return"
        )

    def test_a_filed_row_with_negative_box13_is_refused(self) -> None:
        org = _org()
        with self.assertRaises(IntegrityError):
            _return(org, status="FILED", box13=Decimal("-100.00"))

    def test_an_amended_row_with_negative_box13_is_refused(self) -> None:
        org = _org()
        with self.assertRaises(IntegrityError):
            _return(org, status="AMENDED", box13=Decimal("-0.01"))

    def test_a_filed_row_with_zero_box13_passes(self) -> None:
        """The boundary: zero is non-negative (an all-zero return is a
        legitimate filing — the CHECK must not over-tighten)."""
        org = _org()
        row = _return(org, status="FILED", box13=Decimal("0"))
        self.assertEqual(row.status, "FILED")

    def test_a_draft_row_with_negative_box13_still_persists(self) -> None:
        """The compute-path guard: a DRAFT/COMPUTED row may carry the
        honest negative position the filing boundary refuses (the P146
        doctrine — the refusal is at the statutory boundary only; the
        rung must not break the compute path)."""
        org = _org()
        row = _return(org, status="COMPUTED", box13=Decimal("-100.00"))
        self.assertEqual(row.box13_total_revenue, Decimal("-100.00"))
