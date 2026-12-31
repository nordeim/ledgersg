"""P103/M-06 — the schema's two-source DDL drift gate.

The independent audit's M-06 ("Schema repeats policy sections:
maintainability drag, not a live bug"): the §12 DO-block generates four
policies per table for a hand-maintained VALUES list (19 tables at
v1.2.11) while every table added since P95 gets a hand-written
"§17-pattern" block — two sources that can drift apart as the file
grows, and (pre-P103) two verbatim dead duplicates: §12's
organisation special-case block (superseded by §17's hardened
P95/A04 set) and §18's byte-identical re-creation of §17's
event_log SELECT+INSERT pair.

The contract this file pins (RED first, then GREEN):

- **Single source per policy**: every ``(policy_name, table)`` pair
  appears in EXACTLY ONE ``CREATE POLICY`` in ``database_schema.sql``
  — the dead-duplicate class is structurally impossible.
- **The two sources are disjoint**: no table is BOTH in the §12
  generator's VALUES list AND the target of a hand-written
  ``CREATE POLICY`` (a table is either generated or hand-written).
- **No silent gap (live, the suite's test DB)**: every table carrying
  an ``org_id`` column in the seven domain schemas has RLS enabled
  AND forced AND at least one policy — a future table with org_id
  that misses BOTH sources fails the suite.
- **The audit action vocabulary is single-source**: every
  ``CHECK (action IN (...))`` word list in the file (the §9 table DDL
  and each sprint's re-add block) is IDENTICAL — a word added to one
  list without the other fails the suite.
- **The entity whitelist carries the P103 entry**:
  ``('gst', 'peppol_transmission_log')`` — the PEPPOL_ACK emission's
  audited entity (its own org-bearing row, the P96 live-row
  doctrine).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from django.db import connection

pytestmark = pytest.mark.django_db

_SCHEMA = Path(__file__).resolve().parents[2] / "database_schema.sql"


@pytest.fixture(scope="module")
def schema_sql() -> str:
    return _SCHEMA.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# the parses
# ---------------------------------------------------------------------------


def _generator_tables(sql: str) -> set[str]:
    """The §12 DO-block's VALUES list — the GENERATED set (source A)."""
    loop = re.search(
        r"FOR v_table IN\s*\n\s*SELECT schemaname, tablename\s*\n\s*FROM \(VALUES\n(.*?)\) AS t\(",
        sql,
        re.S,
    )
    assert loop, "the §12 generator loop must exist in database_schema.sql"
    return set(re.findall(r"\('([a-z]+)', '([a-z_]+)'\)", loop.group(1)))


def _hand_created_policies(sql: str) -> dict[tuple[str, str], int]:
    """Every hand-written CREATE POLICY — (policy_name, table) -> count."""
    found: dict[tuple[str, str], int] = {}
    for name, table in re.findall(r"CREATE POLICY\s+(\w+)\s+ON\s+([a-z]+\.[a-z_]+)", sql):
        found[(name, table)] = found.get((name, table), 0) + 1
    return found


def _action_word_lists(sql: str) -> list[set[str]]:
    """Every CHECK (action IN (...)) word list (the vocabulary sources)."""
    blocks = re.findall(r"action IN \((.*?)\)\)", sql, re.S)
    assert blocks, "the audit action CHECK must exist in the schema"
    lists = []
    for block in blocks:
        words = set(re.findall(r"'([A-Z_]+)'", block))
        assert words, f"an action CHECK block parsed empty: {block[:60]!r}"
        lists.append(words)
    return lists


# ---------------------------------------------------------------------------
# the single-source doctrine
# ---------------------------------------------------------------------------


class TestSingleSourcePolicies:
    def test_every_policy_created_exactly_once(self, schema_sql):
        """One CREATE POLICY per (policy_name, table) — the dead-duplicate
        class (§12's organisation block, §18's event_log repeat) is gone."""
        duplicates = {
            pair: count for pair, count in _hand_created_policies(schema_sql).items() if count > 1
        }
        assert not duplicates, (
            f"policies defined more than once (the M-06 dead-DDL class): {duplicates}"
        )

    def test_generated_and_hand_sources_are_disjoint(self, schema_sql):
        """A table is either in the §12 generator's list or hand-written —
        never both (the drift hazard the audit named)."""
        generated = _generator_tables(schema_sql)
        hand_tables = {table for (_name, table) in _hand_created_policies(schema_sql)}
        overlap = {f"{s}.{t}" for (s, t) in generated} & hand_tables
        assert not overlap, (
            f"tables BOTH generated (§12) and hand-written: {overlap} — "
            "pick one source (the M-06 single-source doctrine)"
        )

    def test_the_generator_covers_the_nineteen_v112_set(self, schema_sql):
        """The generator's list is the historical 19-table set (the
        pre-P95 corpus) — the pin the disjointness assertion rides on."""
        generated = _generator_tables(schema_sql)
        assert len(generated) == 19, (
            f"the §12 VALUES list grew/shrank ({len(generated)} rows) — "
            "extend this pin in the same change"
        )


# ---------------------------------------------------------------------------
# the live no-gap gate
# ---------------------------------------------------------------------------


class TestNoSilentRlsGap:
    def test_every_org_id_table_is_guarded_live(self) -> None:
        """Live (the suite's test DB): every table with an org_id column
        in the seven domain schemas has RLS enabled + forced + >=1
        policy. A table that misses both DDL sources fails here."""
        with connection.cursor() as cur:
            cur.execute(
                """
                SELECT n.nspname || '.' || c.relname,
                       c.relrowsecurity, c.relforcerowsecurity
                FROM pg_class c
                JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE c.relkind = 'r'
                  AND c.relname IN (
                      SELECT table_name FROM information_schema.columns
                      WHERE column_name = 'org_id'
                        AND table_schema IN
                            ('core','coa','gst','journal','invoicing','banking','audit')
                  )
                  AND n.nspname IN
                      ('core','coa','gst','journal','invoicing','banking','audit')
                """
            )
            rows = cur.fetchall()
        assert rows, "the org_id table probe read an empty corpus"
        unguarded = []
        for tbl, rls_on, rls_forced in rows:
            with connection.cursor() as cur:
                cur.execute(
                    """
                    SELECT count(*) FROM pg_policies
                    WHERE schemaname || '.' || tablename = %s
                    """,
                    [tbl],
                )
                if not rls_on or not rls_forced or cur.fetchone()[0] == 0:
                    unguarded.append(tbl)
        assert not unguarded, (
            f"org_id tables without (forced) RLS + policies — the silent gap class: {unguarded}"
        )


# ---------------------------------------------------------------------------
# the vocabulary single-source
# ---------------------------------------------------------------------------


class TestActionVocabularySingleSource:
    def test_all_action_check_lists_are_identical(self, schema_sql):
        """The §9 table DDL's CHECK and each sprint's re-add block must
        carry the SAME word set — vocabulary drift fails the suite."""
        lists = _action_word_lists(schema_sql)
        first = lists[0]
        drifted = [i for i, words in enumerate(lists) if words != first]
        assert not drifted, (
            f"action-CHECK word lists drifted (blocks {drifted} differ from "
            f"the first): {[sorted(words) for words in lists]}"
        )

    def test_the_p103_word_is_admitted(self, schema_sql):
        """PEPPOL_ACK joins the vocabulary (the M-08 emission's word)."""
        lists = _action_word_lists(schema_sql)
        assert all("PEPPOL_ACK" in words for words in lists), (
            "the PEPPOL_ACK word must be in EVERY action-CHECK list "
            "(the §9 source + the re-add blocks)"
        )

    def test_the_entity_whitelist_admits_the_transmission_log(self, schema_sql):
        """append_event's entity whitelist gains
        ('gst','peppol_transmission_log') — the log's own org-bearing row
        is the PEPPOL_ACK emission's org source (the P96 doctrine)."""
        whitelist = re.search(
            r"IF \(v_src_schema, v_src_table\) NOT IN \((.*?)\) THEN",
            schema_sql,
            re.S,
        )
        assert whitelist, "append_event's entity whitelist must exist"
        assert "('gst', 'peppol_transmission_log')" in whitelist.group(1), (
            "append_event's entity whitelist must admit gst.peppol_transmission_log "
            "(the PEPPOL_ACK emission's audited entity)"
        )


# ---------------------------------------------------------------------------
# the schema version
# ---------------------------------------------------------------------------


def test_the_version_header_is_v11213(schema_sql):
    """The file stamps v1.2.18 (the P110 batch — the changelog's newest
    row wins, the P91 derived-version doctrine; the P106 session moved
    this pin v1.2.13 → v1.2.14, P107 to v1.2.15, P108 to v1.2.16,
    P109 to v1.2.17, P110 to v1.2.18)."""
    header = re.search(r"Version:\s+([\d.]+)", schema_sql)
    # P133 in-step: v1.2.29 -> v1.2.29 (the audit-coverage transient
    # security-artifact rung — the ladder's close + the token_hash redaction).
    # P134 in-step: v1.2.29 -> v1.2.30 (the app-role DB timeouts
    # rung — audit 1's F-05 executable half).
        # P156 in-step: v1.2.41 -> v1.2.42 (the partial-exemption
    # completion rung — audit 1's M-09, COLUMN-ONLY).
    # P193 in-step: v1.2.52 -> v1.2.53 (the F5 period-overlap rung, report 1's H-1).
        # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
# P209 in-step: v1.2.62 -> v1.2.63 (the operator-unlock word rung — FUNCTION + CONSTRAINT rider).
# P239 in-step: v1.2.77 -> v1.2.78 (the settlement-allocation
#    ledger rung — NEW TABLE + trigger + 3 policies; census → 43/144).
# P240 in-step: 43/144/38 -> 44/147/39 (the claim-then-verify
# lifecycle rung — core.uen_claim + its THREE §17b policies +
# its trg_audit trigger; header v1.2.78 -> v1.2.79).
# P241 in-step: 44/147/39 -> 45/150/40 (the sole-filer
# break-glass rung — core.filing_break_glass + its THREE §17b
# policies + its trg_audit trigger; header v1.2.79 -> v1.2.80).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P249 in-step: the v1.2.85 coverage rung re-pin (the census 46 → 47/154,
# the header/banner 1.2.85).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
# P251 in-step: the v1.2.86 logout-scoping rung re-pin (the
# header/banner 1.2.86).
    # P253 in-step: the v1.2.87 TOTP future-window rung re-pin (ADD COLUMN ONLY).
    # P265 in-step: the v1.2.89 standing-register rung re-pin (the allocation
    # linkage re-pointing guard; the census HOLDS 48/157).
    # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
    # P312 in-step: the v1.2.103 statutory-evidence rung re-pin.
    # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
    assert header and header.group(1) == "1.2.109", (
        "the header must carry the changelog's latest version (v1.2.36 — the P147 rung)"
    )
    changelog_head = schema_sql.split("VERSION CHANGELOG")[1][:120]
    # P194 in-step: v1.2.53 -> v1.2.54 (the TOTP ladder rung, report 1's M-3).
# P195 in-step: v1.2.54 -> v1.2.55 (the F8 retained-asset conjunct rung, report 2's H-06).
# P197 in-step: v1.2.55 -> v1.2.56 (the generic email-outbox rung).
# P201 in-step: v1.2.57 -> v1.2.58 (the F5↔FILED-F8 cross-type overlap rung — TRIGGER-BODY-ONLY).
# P202 in-step: v1.2.58 -> v1.2.59 (the scope-stamped step-up-window rung — ADD COLUMN ONLY).
# P203 in-step: v1.2.59 -> v1.2.60 (the RC/OVR regime rung — ADD COLUMN ONLY x2).
# P204 in-step: v1.2.60 -> v1.2.61 (the regime-evidence rung — ADD COLUMN ONLY x5).
# P207 in-step: v1.2.61 -> v1.2.62 (the MFA-policy resolver rung — FUNCTION ONLY).
    # P240 in-step: v1.2.78 -> v1.2.79 (the claim-then-verify lifecycle rung).
    # P241 in-step: v1.2.79 -> v1.2.80 (the sole-filer break-glass record rung).
# P242 in-step: v1.2.80 -> v1.2.81 (the re-baseline index
# rider — the one-live-record backstop on core.filing_break_glass;
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# the census HOLDS at 46/151: an index adds neither a table
# nor a policy).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P243 in-step: the v1.2.82 five-report rung re-pin (the census HOLDS 46/151).
# P244 in-step: the census moves 45/150 -> 46/151 (the schema-rung ledger rung)
# P244 in-step: the v1.2.83 schema-rung ledger rung re-pin (the census MOVES 46/151 -> 46/151).
# P245 in-step: the v1.2.84 settlement cash/GL linkage rung re-pin (the census HOLDS 46/151).
    # P251 in-step: the changelog's newest-row pin (the v1.2.86 row).
    # P285 in-step: the RLS purge rung's newest-row pin (the v1.2.97 row).
    # P295 in-step: the v1.2.101 recovery-completion rung re-pin.
    # P336 in-step: the v1.2.109 rung re-pin (the header/banner 1.2.109).
    assert "v1.2.109" in changelog_head, "newest row must be v1.2.109 (P325 in-step)"
    # P156 in-step: v1.2.41 -> v1.2.42 (the partial-exemption rung)
