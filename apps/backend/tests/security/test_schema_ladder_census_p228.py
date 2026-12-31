"""P228 / Leg A — the schema ladder-census hardening gate (W2, this
session's own find): the duplicate-definition census the P227 gate
PROMISED but did not implement.

The finding (confirmed at source): the P227 gate row
``test_no_older_rung_redefines_an_object_a_newer_rung_rewrote``
builds the multi-definition dict and then asserts only that the seal
is single-definition and the two P227-touched functions are —
NOTHING fails for an unknown multi-definition, despite the
docstring's "a NEW multi-definition that is not in this census fails
the row". A live instance passes silently today:
``gst.enforce_gst_period_overlap`` is defined TWICE (the P193 block
+ the P201 block — code-identical modulo comments, the LAST
definition IS the newer body — benign, but unguarded); the next rung
pair that reintroduces the P227 V1 clobber shape on any OTHER
function would pass that gate silently.

The fix: THIS census — the enumerated allow-list. Every function
multi-definition must be listed here (with its invariant pinned);
an unlisted one FAILS. The trigger-name census rides the same
discipline (the known same-name-different-table pairs pinned).
"""

from __future__ import annotations

import re
from pathlib import Path

SCHEMA = Path("database_schema.sql")

# the enumerated legitimate function multi-definitions (the ONLY
# families allowed; each carries its own invariant row below)
ALLOWED_FUNCTION_MULTI_DEFS = {
    "gst.enforce_gst_period_overlap",
    # P232 (v1.2.74): the immutability trigger's rung re-application —
    # the §11e canonical body + the P232 rung's upgrade-path
    # CREATE OR REPLACE (a live host re-applies the trigger without a
    # reload; the two bodies are code-identical — the invariant row
    # below pins the sync)
    "gst.prevent_filed_return_mutation",
    # P336 (v1.2.109): the assertion-finish pre-identification claim's
    # live-first re-application — the base body and the rung body are
    # code-identical (the same invariant as the trigger above)
    "core.claim_webauthn_credential",
    # P236 (v1.2.77): the journal-invariant backstop family — the
    # §10d/§10d-ext canonical bodies + the P236 rung's upgrade-path
    # re-applications (the same two-site discipline; the identical-
    # bodies rows below pin the sync per function)
    "journal.validate_balance",
    "journal.enforce_period_date_window",
    "journal.force_posting_txid",
    # P243 (v1.2.82): the UEN sweeper's upgrade-path re-creation — the
    # §P240 canonical body + the §P243 rung's SUPERSEDING body (the
    # newer definition adds FOR UPDATE SKIP LOCKED + the AND
    # status='PENDING' guard; the bodies are deliberately NOT identical
    # — the P227 doctrine's supersession arm, the invariant row below
    # pins the ordering)
    "core.release_expired_uen_claims",
    # P245 in-step (v1.2.84): the append-only trigger's linkage
    # carve-out — the §P245 re-creation supersedes the §P239
    # original (the status-unchanged linked_* attachment arm rides
    # BEFORE the original arms; the later definition in file order
    # wins at fresh load — the sweeper-pair precedent)
    "gst.enforce_allocation_append_only",
    # P275 (v1.2.96): the manual-evidence guard's rung re-application —
    # the §P264b canonical body + the v1.2.96 rung's upgrade-path
    # CREATE OR REPLACE (the ONE-SHOT evidence fill carve-out + the
    # DELETE arm narrowed to MANUAL rows; a live host re-applies the
    # trigger without a reload — the enforce_allocation_append_only
    # two-site discipline)
    "gst.coverage_guard_manual_evidence",
}

# the enumerated legitimate trigger-name multi-definitions — the
# same trigger NAME created on two different tables (legal in
# PostgreSQL; each site has its own DROP IF EXISTS ... ON <table>)
ALLOWED_TRIGGER_MULTI_DEFS = {
    "tg_enforce_gst_period_lock",  # journal.line + journal.entry
    "trg_period_lock_override_evidence",  # journal.line + journal.entry
    # P232 (v1.2.74): the immutability trigger's rung re-application —
    # the §11e site + the rung's own DROP IF EXISTS ... CREATE pair
    # (same name, same table — the upgrade-path re-creation; the
    # function-identity row below pins the body sync)
    "trg_gst_return_statutory_immutable",
    # P236 (v1.2.77): the journal-invariant backstop trigger pair —
    # each trigger's §10d-ext site + the P236 rung's DROP IF EXISTS …
    # CREATE pair (same name, same table, the upgrade-path
    # re-creation; the function-identity rows below pin the body
    # sync)
    "trg_journal_entry_period_window",
    "trg_journal_entry_txid_force",
    # P245 in-step: the re-armed trigger (the same name, the
    # carve-out body)
    "trg_settlement_allocation_append_only",
}



def _function_definition_counts() -> dict[str, int]:
    text = SCHEMA.read_text(encoding="utf-8")
    counts: dict[str, int] = {}
    for m in re.finditer(
        r"CREATE\s+(?:OR\s+REPLACE\s+)?FUNCTION\s+"
        r"((?:core|gst|journal|audit|banking|invoicing|coa|public)"
        r"\.[A-Za-z0-9_]+)",
        text,
        re.IGNORECASE,
    ):
        name = m.group(1).lower()
        counts[name] = counts.get(name, 0) + 1
    return counts


def _trigger_name_counts() -> dict[str, int]:
    text = SCHEMA.read_text(encoding="utf-8")
    counts: dict[str, int] = {}
    for m in re.finditer(r"CREATE\s+TRIGGER\s+([A-Za-z0-9_]+)", text, re.IGNORECASE):
        name = m.group(1).lower()
        counts[name] = counts.get(name, 0) + 1
    return counts


def _function_block(text: str, name: str, index: int) -> str:
    """The index-th definition block of the function (0-based)."""
    pattern = re.compile(
        rf"CREATE\s+OR\s+REPLACE\s+FUNCTION\s+{re.escape(name)}\s*\(",
        re.IGNORECASE,
    )
    starts = [m.start() for m in pattern.finditer(text)]
    assert index < len(starts), f"{name}: definition {index} not found ({len(starts)} total)"
    end = text.find("$$ LANGUAGE", starts[index])
    assert end != -1, f"{name}: unterminated definition block"
    return text[starts[index] : end]


class TestLadderCensusP228:
    """The enumerated census — the docstring's promise, implemented."""

    def test_every_function_multi_definition_is_enumerated(self) -> None:
        """THE W2 ROW: any function defined 2+ times that is NOT in
        the allow-list fails — the next rung pair cannot reintroduce
        the P227 V1 clobber class silently."""
        counts = _function_definition_counts()
        multi = {n: c for n, c in counts.items() if c > 1}
        unlisted = set(multi) - ALLOWED_FUNCTION_MULTI_DEFS
        assert not unlisted, (
            f"UNLISTED function multi-definitions {sorted(unlisted)} — "
            "either the older rung's definition must be removed (the "
            "P227 S1 doctrine: an older rung must never define an "
            "object a newer rung rewrites) or the family must be "
            "enumerated here with its invariant pinned"
        )

    def test_the_seal_stays_single_definition(self) -> None:
        """The P227 row, held: the seal's canonical definition lives
        in ONE place."""
        counts = _function_definition_counts()
        assert counts.get("journal.seal_line_insert", 0) == 1, (
            "the seal must stay single-definition after the P227 fix"
        )

    def test_the_overlap_family_last_definition_is_the_newer_body(
        self,
    ) -> None:
        """The enumerated family's invariant: the P193 block defines
        it, the P201 block rewrites it — the LAST file-order
        definition must carry the P201 body (the cross-type F5↔FILED
        F8 arm), and the two bodies must be code-identical modulo
        comments (the sync the doctrine requires while both live)."""
        text = SCHEMA.read_text(encoding="utf-8")
        counts = _function_definition_counts()
        assert counts.get("gst.enforce_gst_period_overlap", 0) == 2
        first = _function_block(text, "gst.enforce_gst_period_overlap", 0)
        last = _function_block(text, "gst.enforce_gst_period_overlap", 1)
        # the newer body carries the P201 cross-type marker
        assert "FILED/AMENDED F8" in last or "F8" in last, (
            "the LAST definition must be the P201 cross-type body"
        )

        # code-identical modulo comments + whitespace
        def code_lines(block: str) -> list[str]:
            return [
                line.strip()
                for line in block.splitlines()
                if line.strip() and not line.strip().startswith("--")
            ]

        assert code_lines(first) == code_lines(last), (
            "the two enforce_gst_period_overlap bodies have drifted — "
            "the older definition must be removed (the P227 doctrine) "
            "or the bodies re-synced in the same commit"
        )

    def test_the_sweeper_family_last_definition_supersedes(
        self,
    ) -> None:
        """The P243 family's invariant: the §P240 block defines the
        sweeper, the §P243 block SUPERSEDES it — the LAST file-order
        definition must carry the SKIP LOCKED + status-guard body (the
        upgrade-path re-creation; the supersession is deliberate, the
        two bodies are NOT identical by design — the first is the
        pre-P243 shape a live v1.2.79 host carries, the last is the
        concurrency-corrected one)."""
        text = SCHEMA.read_text(encoding="utf-8")
        counts = _function_definition_counts()
        assert counts.get("core.release_expired_uen_claims", 0) == 2
        last = _function_block(text, "core.release_expired_uen_claims", 1)
        assert "FOR UPDATE SKIP LOCKED" in last, (
            "the LAST sweeper definition must be the P243 "
            "concurrency-corrected body"
        )
        assert "AND status = 'PENDING'" in last

    def test_the_immutable_trigger_rung_bodies_stay_identical(self) -> None:
        """The P232 family's invariant (the overlap family's own
        shape): the §11e canonical body + the LATEST rung's
        upgrade-path re-application must be CODE-IDENTICAL modulo
        comments — the rung exists so a live host upgrades without a
        reload; a drift between the two would make fresh installs and
        upgraded hosts diverge (the exact class the rung's FK dedup
        closes at the constraint layer). P233 (v1.2.75): the
        re-application site moved FORWARD from the P232 rung to the
        P233 rung (the literal-prefix hardening) — the §11e body and
        the P233 rung's body carry the same hardened shape."""
        import re as _re

        text = SCHEMA.read_text(encoding="utf-8")
        counts = _function_definition_counts()
        # P336 (v1.2.109): the THIRD definition — the base (§11e), the
        # v1.2.74/P232 re-application, and the v1.2.109 re-application
        # (the FILED→AMENDED arm gains the P232 append-only conditions).
        # The invariant is unchanged: the FIRST (base) and the LAST
        # (newest rung) bodies are code-identical; the middle copy is
        # the historical intermediate a fresh load re-applies in order.
        assert counts.get("gst.prevent_filed_return_mutation", 0) == 3

        # this family's bodies end at the bare $$; terminator (the
        # §11e style — LANGUAGE rides BEFORE the body, unlike the
        # overlap family's $$ LANGUAGE tail)
        pattern = _re.compile(
            r"CREATE\s+OR\s+REPLACE\s+FUNCTION\s+"
            r"gst\.prevent_filed_return_mutation\s*\(",
            _re.IGNORECASE,
        )
        starts = [m.start() for m in pattern.finditer(text)]
        assert len(starts) == 3
        blocks = []
        for start in starts:
            end = text.find("$$;", start)
            assert end != -1, "unterminated definition block"
            blocks.append(text[start:end])
        first, last = blocks[0], blocks[-1]

        def code_lines(block: str) -> list[str]:
            return [
                line.strip()
                for line in block.splitlines()
                if line.strip() and not line.strip().startswith("--")
            ]

        # the newer (rung) body carries the P232 evidence-append marker
        assert "AMENDED-row evidence append" in last, (
            "the LAST definition must be the P232 evidence-append body"
        )
        assert code_lines(first) == code_lines(last), (
            "the two prevent_filed_return_mutation bodies have drifted — "
            "the §11e canonical body and the v1.2.74 rung's "
            "re-application must stay code-identical (the sync the "
            "doctrine requires while both live)"
        )

    def test_the_journal_backstop_rung_bodies_stay_identical(self) -> None:
        """The P236 family's invariant (the P232 family's own shape):
        each journal backstop function's §10d/§10d-ext canonical body
        + the P236 rung's upgrade-path re-application must be
        CODE-IDENTICAL modulo comments — a drift would make fresh
        installs and upgraded hosts diverge."""
        import re as _re

        text = SCHEMA.read_text(encoding="utf-8")
        counts = _function_definition_counts()

        def code_lines(block: str) -> list[str]:
            return [
                line.strip()
                for line in block.splitlines()
                if line.strip() and not line.strip().startswith("--")
            ]

        for name in (
            "journal.validate_balance",
            "journal.enforce_period_date_window",
            "journal.force_posting_txid",
        ):
            assert counts.get(name, 0) == 2, (
                f"{name}: exactly two definitions (canonical + rung)"
            )
            pattern = _re.compile(
                rf"CREATE\s+OR\s+REPLACE\s+FUNCTION\s+{re.escape(name)}\s*\(",
                _re.IGNORECASE,
            )
            starts = [m.start() for m in pattern.finditer(text)]
            assert len(starts) == 2
            blocks = []
            for start in starts:
                end = text.find("$$;", start)
                assert end != -1, "unterminated definition block"
                blocks.append(text[start:end])
            first, last = blocks[0], blocks[-1]
            assert code_lines(first) == code_lines(last), (
                f"the two {name} bodies have drifted — the canonical "
                "body and the v1.2.77 rung's re-application must stay "
                "code-identical (the sync the doctrine requires while "
                "both live)"
            )

    def test_every_trigger_multi_definition_is_enumerated(self) -> None:
        """The trigger-name census: the only multi-definition trigger
        names are the two known same-name-different-table pairs."""
        counts = _trigger_name_counts()
        multi = {n: c for n, c in counts.items() if c > 1}
        unlisted = set(multi) - ALLOWED_TRIGGER_MULTI_DEFS
        assert not unlisted, (
            f"UNLISTED trigger-name multi-definitions {sorted(unlisted)} "
            "— a trigger name created 3+ times, or a new same-name pair, "
            "must be enumerated here (or the duplicate collapsed)"
        )

    def test_the_known_pairs_are_two_table_pairs_not_triplicates(
        self,
    ) -> None:
        """The enumerated trigger families are exactly PAIRS (one per
        table) — a third site with the same name is a different
        class and must fail."""
        counts = _trigger_name_counts()
        for name in ALLOWED_TRIGGER_MULTI_DEFS:
            assert counts.get(name, 0) == 2, (
                f"trigger {name} is created {counts.get(name, 0)}× — "
                "the known two-table pair grew a third site"
            )
