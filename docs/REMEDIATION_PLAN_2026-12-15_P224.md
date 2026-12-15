# REMEDIATION PLAN — P224 — 2026-12-15 (session 452)

## The LSG8-M01 journal-line tenancy/immutability wave — the registered redesign row closed TDD-first (schema rung v1.2.68: +3 constraints, +1 trigger; the census HOLDS at 42/141 — constraints and triggers are not policies)

The head: the owner's 2026-12-15 continuation session (the
session_452 tree at `fa0bcec5` — the session-log commit only; the
codebase unchanged since the P223 push `cec5a3a8`). The environment
survived the recycle (all four services alive; both DBs at
v1.2.67/141 policies), the baseline matrix re-proven green (pytest
3868/3868 · vitest 1314/1314 · tsc 0 · eslint 0 · ruff 0 · the
mobile-nav family 7/7 live — **the TWELFTH consecutive proof, NO
TailwindCSS v4 bug**).

## The finding (report 5's LSG8-M01 — Medium, Verified, re-validated LIVE this session)

The journal family's INSERT path is unguarded at the database level:
`journal.line`'s `entry_id`/`org_id`/`account_id` are SINGLE-column
FKs and `journal.entry`'s `fiscal_year_id`/`fiscal_period_id` FKs are
org-blind. The four probes, re-executed with real COMMITs as
`ledgersg_app` inside GUC org contexts on the live v1.2.67 stack
(this session's Leg A — exactly the audit's own shapes):

- **T11** — a balanced DR/CR line pair appended to an ALREADY-POSTED
  entry **COMMITs** (entry 5→5 lines with the pair; the
  `trg_journal_line_immutable` trigger fires on UPDATE/DELETE only —
  INSERT is the open path).
- **T8c** — a balanced org-B-tagged pair attached to org A's entry
  **COMMITs** (the entry now holds cross-tenant-tagged lines).
- **T12** — an org-A line referencing org B's ACCOUNT **COMMITs** (in
  the balanced shape; the bare single line is caught by the
  deferred-balance trigger, not by tenancy).
- **T13** — an org-A entry pointing at org B's FISCAL PERIOD
  **COMMITs** (the P95 fix closed only the UPDATE path; the INSERT
  path stayed open).

Every probe row was then removed and the substrate restored (the
post-restore suites re-proven green: invariants+gst 812/812,
core+security 1668/1668).

## The fix (Leg B — the audit's own concrete recipe, adapted)

Schema rung **v1.2.68** (the third rung after v1.2.67 — a data-inert,
ADDITIVE rung: three composite UNIQUE/FK pairs + one trigger; no
column changes, no data migration):

1. **The composite-FK family** (the audit's steps 1-2):
   - `journal.entry`: `UNIQUE (id, org_id)` — the composite parent key.
   - `journal.line`: composite FK `(entry_id, org_id)` →
     `journal.entry (id, org_id)` — a line's org must equal its
     entry's org (closes **T8c**'s cross-tenant line-tagging).
   - `journal.line`: composite FK `(account_id, org_id)` →
     `coa.account (id, org_id)` (needs `coa.account UNIQUE (id,
     org_id)`) — a line's account must belong to the line's org
     (closes **T12**).
   - `journal.entry`: composite FK `(fiscal_period_id, org_id)` →
     `core.fiscal_period (id, org_id)` (needs `core.fiscal_period
     UNIQUE (id, org_id)`) — an entry's period must belong to the
     entry's org (closes **T13**'s INSERT path; the P95 UPDATE-path
     guard stays).
   - NOT VALID → VALIDATE discipline: the constraints land `NOT
     VALID` (the rung must never die on legacy rows) then `VALIDATE`
     in the same rung (the live DBs are clean — the Leg A probes were
     rolled back/removed).
2. **The insert-seal** (the audit's step 3 — the shipped rule: the
   tx-start seal, not the xmin/xid comparison): a `BEFORE INSERT`
   trigger on `journal.line` that refuses rows whose parent entry was
   posted in an EARLIER transaction — the parent's `posted_at` is
   strictly EARLIER than the current transaction's start
   (`parent.posted_at < tx_current_timestamp()`). The service
   layer's posting path INSERTs the entry and ALL its lines in ONE
   transaction (`posted_at = now()` == the tx start), so it passes
   untouched; the append-after-posting path (T11 — the entry already
   committed-and-posted seconds ago) is refused. Closes **T11**.
3. **The permanent SQL regression rows** (the audit's step 4):
   `tests/security/test_journal_insert_seal_p224.py` — the four
   probes (T8c/T11/T12/T13) + controls (the service-layer posting
   path still passes; UPDATE/DELETE immutability still held) as the
   standing gate, executed as `ledgersg_app` against the suite's
   `test_ledgersg_dev`.

## The census arithmetic

The rung adds **3 policies? NO** — the constraints/FK/trigger are
NOT RLS policies: the domain-object count holds at 42 (a UNIQUE
constraint + 2 composite FKs + 1 trigger move `pg_policies` nowhere —
they are constraints, and `pg_constraint` rows are not policies), the
policy count holds at **141**. The census gate's expected pair is
UNCHANGED 42/141 — the only bump is the schema file's version header
(v1.2.67 → v1.2.68) + the constraint-count probe family if the P110
gate pins one (check: it pins objects+policies only — verified this
session).

## The owner's standing IGNORE instruction (applied, unchanged)

The dev/demo posture family stays IGNORED (LSG8-C01/H01/H02/M07/M08/
L02/I03 — the z_sandbox tunnel mirrors are intentional dev/demo
environments; no setting changes).

## The Leg A execution record (validated before any fix)

All four probes reproduced with real COMMITs as `ledgersg_app` (the
shapes above); the probe rows removed, the substrate restored
(post-restore: invariants+gst 812/812 · core+security 1668/1668 ·
the full battery below). The dev substrate's entry/line counts
verified back to their pre-probe state (3 lines on the probe entry,
47 entries, the T13 probe entry gone).

## The standing register after this wave

The P216 register's remaining rows (F7 supersession, payment
reconciliation, F8 public route, UEN entity-claim) stay registered —
each its own schema rung + ADR + dedicated wave. LSG8-M01 is CLOSED
by this wave.


---

## The execution record (session 452 — the plan validated, then executed)

**Leg A (validate):** all four probes reproduced with real COMMITs as
`ledgersg_app` inside GUC org contexts on the live v1.2.67 stack
(T8c/T11/T12 balanced shapes + T13; the single-line T12 arm is
balance-refused, not tenancy-refused — the audit's own row was the
balanced shape). Every probe row removed afterwards, the substrate
restored, the post-restore suites green (invariants+gst 812/812 ·
core+security 1668/1668 · the full battery 3868/3868).

**Leg B (the rung):** the v1.2.68 block landed at the schema file +
both live DBs (the §13 ladder discipline — the extracted rung applied
to ledgersg_dev and test_ledgersg_dev, all six constraints + the seal
trigger verified on each). The gate module
`tests/invariants/test_journal_insert_seal_p224.py`: 4 probe rows
RED on the unfixed tree → 8/8 GREEN (the four refusals + the four
controls: the service-layer posting path, the reversal service, the
P95 UPDATE-path guard, the line UPDATE/DELETE guard). The T11 row
drives its own committed substrate across two real connections (the
pytest test transaction cannot express 'later'); the composite-FK
refusals surface as IntegrityError (added to the family).

**The live re-verification (both DBs, after the rung):** T11 refused
by the seal; T8c refused by `fk_line_entry_org`; T12 refused (the
seal fires first on the posted probe entry — the composite FK is the
second wall, pinned by the gate's own balanced-pair row against an
unposted parent); T13 refused by `fk_entry_fiscal_period_org`.

**The fallout re-aimed in-step (all caught by the repo's own truth
gates):** 33 version-pin test files re-aimed v1.2.67 → v1.2.68 (the
p110/p141/p103/p216/p107/p214 families); the PAD/AGENTS/CLAUDE/
README/backend-README/TESTING.md rows; DEPLOYMENT §13's ladder step;
the docker runner's expect-lines + README totals; the Hostinger
skill's figures (3868 → 3876, the p110 arithmetic shape); the
poster's census tile + schema-version surface (P223 → P224, v1.2.68);
the manifest (backend 3876, badge 5276).

**The final matrix:** pytest **3876/3876** (+8 the gate rows, the
honest arithmetic confirmed by the collected count) · vitest 1314/1314
· tsc 0 · eslint 0 · ruff 0 (the whole tree) · the corpus-drift /
poster-truth / docker-stack gates green · the census HOLDS 42/141 on
the dev DB · the mobile-nav family 7/7 live (the TWELFTH consecutive
proof, NO TailwindCSS v4 bug — re-proven BEFORE the rung landed; the
rung touches only the journal INSERT path, no surface the mobile-nav
family reads).
