"""P177 / Leg C — the lister-default footgun rung (F-4, schema v1.2.52
FUNCTION-ONLY, the census UNCHANGED at 39/129/34).

The finding (four cycles of proof): ``core.list_organisation_ids``'s
``p_active_only BOOLEAN DEFAULT TRUE`` is a footgun the repo's own
history documents — P174 introduced the lister with the active-only
default; P175 discovered the default had silently narrowed three
statutory sweeps and restored the explicit FALSE at the call sites;
P176's new reminder service had to remember FALSE all over again.
Every new sweep caller must remember the trap — the default itself is
the defect.

The fix: the rung flips the default to FALSE (the all-orgs statutory
semantics — a deactivation is an operational state, not a data freeze)
so the SAFE failure direction becomes the default: a forgotten
argument over-includes (an extra reminder to a deactivated org)
rather than under-including (a statutory alert silently not firing —
the exact death the P174 cycle found). Active-only becomes the
explicit opt-in (the turnover monitor already passes ``TRUE, TRUE``
explicitly; no call site in the tree relies on the old default — all
three task callers pass their argument).

The live application (the §13 ladder, as the schema-loading
SUPERUSER): a v1.2.52 host re-runs the CREATE OR REPLACE — idempotent.
"""

from __future__ import annotations

import os
import re
import uuid
from pathlib import Path

import psycopg
from django.conf import settings
from django.test import TestCase

SCHEMA = Path(__file__).resolve().parents[2] / "database_schema.sql"

# P215/CR-3: the host segment honours the TEST_PG_HOST env seam — the
# test-invocation-only knob for hosts where PostgreSQL is reached off
# loopback (the Unix-socket CageFS class the Hostinger VPS documents:
# TEST_PG_HOST=<the socket directory>). Env unset: the byte-identical
# loopback DSN (the concatenation form keeps the {db} placeholder and
# the literal 5432 port untouched).
_PG_TEST_HOST = os.environ.get("TEST_PG_HOST", "127.0.0.1")
_PG_TEST_PORT = os.environ.get("TEST_PG_PORT", "5432")

# the APP-ROLE connection (the RLS-subject role — the P160/P174 suite's
# own DSN shapes, the dev-parity passwords the sandbox skill documents)
APP_DSN = (
    "host=" + _PG_TEST_HOST + " port=" + _PG_TEST_PORT + " dbname={db} user=ledgersg_app "
    "password=CHANGE_ME_IN_PRODUCTION"
)
OWNER_DSN = (
    "host=" + _PG_TEST_HOST + " port=" + _PG_TEST_PORT + " dbname={db} user=ledgersg "
    "password=ledgersg_secret_to_change"
)


# ---------------------------------------------------------------------------
# 1. the schema-source pins — the rung's own text
# ---------------------------------------------------------------------------


class TestTheSchemaRungP177:
    def test_the_lister_default_is_the_all_orgs_semantics(self) -> None:
        """The footgun's closure: ``p_active_only`` defaults FALSE (the
        statutory all-orgs semantics — the safe failure direction);
        active-only is the explicit opt-in. Today the default is TRUE
        (the trap P174/P175/P176 each had to route around)."""
        sql = SCHEMA.read_text(encoding="utf-8")
        block = re.search(
            r"CREATE OR REPLACE FUNCTION core\.list_organisation_ids\(",
            sql,
        )
        assert block is not None, "the lister exists in the schema"
        header = sql[block.start() : sql.find("AS $$", block.start())]
        assert re.search(
            r"p_active_only\s+BOOLEAN\s+DEFAULT\s+FALSE", header
        ), (
            "the p_active_only DEFAULT is FALSE (the all-orgs statutory "
            "semantics — the P177 rung; the TRUE default was the footgun "
            "P174/P175/P176 each had to route around)"
        )

    def test_the_comment_carries_the_p177_doctrine(self) -> None:
        sql = SCHEMA.read_text(encoding="utf-8")
        block = re.search(
            r"COMMENT ON FUNCTION core\.list_organisation_ids IS\n(.+?)';",
            sql,
            re.DOTALL,
        )
        assert block is not None, "the lister COMMENT exists"
        comment = block.group(1)
        assert "P177" in comment, "the comment names the P177 rung"
        assert "safe failure direction" in comment, (
            "the comment carries the doctrine (over-inclusion is the safe "
            "failure direction)"
        )

    def test_the_version_family_moves_in_step(self) -> None:
        sql = SCHEMA.read_text(encoding="utf-8")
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
        # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
        # linkage re-pointing guard; the census HOLDS 48/157).
        # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
        # P310 in-step: the v1.2.102 apportionment rung re-pin.
        # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
        assert "Version:    1.2.109" in sql, "the header bump"
        assert "v1.2.67 (2026-12-15)" in sql, (
            "the historical changelog ladder keeps its older rows "
            "(the newest is v1.2.89 — this row pins the ladder's "
            "permanence, not its head) — the P243/L04 doc-truth fix"
        )

    def test_the_call_sites_stay_explicit(self) -> None:
        """The flip changes no call site's behaviour: every caller in the
        tree passes its argument explicitly (the peppol trio FALSE, the
        turnover monitor TRUE+TRUE, the reminder FALSE) — the inertness
        pin (the P176 source-gate family)."""
        backend = SCHEMA.parent
        for rel, expected in (
            ("apps/peppol/tasks.py", "list_organisation_ids(FALSE)"),
            (
                "apps/gst/services/turnover_monitor_service.py",
                "list_organisation_ids(TRUE, TRUE)",
            ),
            (
                "apps/gst/services/filing_reminder_service.py",
                "list_organisation_ids(FALSE)",
            ),
        ):
            src = (backend / rel).read_text(encoding="utf-8")
            assert expected in src, f"{rel} keeps its explicit argument"


# ---------------------------------------------------------------------------
# 2. the live-DB proof — the default's behaviour, pinned
#    (the P160/P174 two-connection shape)
# ---------------------------------------------------------------------------


class TestTheLiveDbDefaultP177(TestCase):
    """The default's own semantics under the serving role: the BARE
    call (the argument a future caller forgets) returns a DEACTIVATED
    org — the safe failure direction; the explicit opt-in still
    filters it."""

    def test_the_bare_call_returns_the_deactivated_org(self) -> None:
        active_id = uuid.uuid4()
        inactive_id = uuid.uuid4()
        db = settings.DATABASES["default"]["NAME"]
        with psycopg.connect(OWNER_DSN.format(db=db), autocommit=True) as owner:
            for org_id, is_active in ((active_id, True), (inactive_id, False)):
                owner.execute(
                    "INSERT INTO core.organisation (id, name, entity_type, "
                    "gst_registered, is_active) VALUES (%s, %s, "
                    "'PRIVATE_LIMITED', FALSE, %s)",
                    [str(org_id), f"P177 Lister {org_id.hex[:8]}", is_active],
                )
            try:
                with psycopg.connect(
                    APP_DSN.format(db=db), autocommit=True
                ) as conn:
                    bare = {
                        str(row[0])
                        for row in conn.execute(
                            "SELECT * FROM core.list_organisation_ids()"
                        ).fetchall()
                    }
                    self.assertIn(
                        str(active_id),
                        bare,
                        "the active org appears under the bare call (the control)",
                    )
                    self.assertIn(
                        str(inactive_id),
                        bare,
                        "the DEACTIVATED org appears under the bare call — "
                        "the all-orgs default (the safe failure direction: "
                        "over-inclusion, never the silently-dead statutory "
                        "sweep)",
                    )
                    # the explicit opt-in still filters (the turnover
                    # monitor's own semantics, unchanged)
                    active_only = {
                        str(row[0])
                        for row in conn.execute(
                            "SELECT * FROM core.list_organisation_ids(TRUE, TRUE)"
                        ).fetchall()
                    }
                    self.assertIn(str(active_id), active_only)
                    self.assertNotIn(
                        str(inactive_id),
                        active_only,
                        "the explicit active-only opt-in still filters the "
                        "deactivated org (the turnover monitor's contract)",
                    )
            finally:
                for org_id in (active_id, inactive_id):
                    owner.execute(
                        "DELETE FROM audit.event_log WHERE org_id = %s",
                        [str(org_id)],
                    )
                    owner.execute(
                        "DELETE FROM core.organisation WHERE id = %s",
                        [str(org_id)],
                    )
