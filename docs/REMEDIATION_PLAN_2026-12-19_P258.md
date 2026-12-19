# REMEDIATION_PLAN_2026-12-19_P258

**The wave's register:** the P257 plan's REGISTERED follow-ons
(the migration-runner assurance family + the DB-level settlement
backstops), each re-validated at source this session, PLUS the
doc-truth rows from the newly-landed VPS runbook's §11 (the owner's
`49d152dd` push — docs only: `docs/hostinger_vps_deployment_runbook.md`
+ summaries 6/7 + the session-521 log; no new audit reports, no
code changes).

**The dev/demo-posture family stays IGNORED** (the owner's standing
instruction — no z_sandbox env changes).

---

## The validated rows (this session's own source checks)

### A — report 7's C1/H1: the migration-runner assurance family (the P257 plan's REGISTERED #1)

**VALIDATED AT SOURCE (H1):** the §P249 rung block
(`database_schema.sql:12418+`, 6.6 KB) carries **zero**
`append_event` text — the fresh schema's `audit.append_event`
definition (the single site at schema 281116) includes the
`('gst','invoicenow_coverage_document')` whitelist member (at
289162, inside that definition), but the P249 rung script never
re-creates the function: **an upgraded DB keeps the pre-P249
function, whose whitelist lacks the coverage row** — every explicit
coverage emission raises 42501 on an upgraded database (the audit's
exact finding: "explicit coverage emissions through that routine
can be rejected after upgrade").

**VALIDATED AT SOURCE (C1):** `apply_p243_rung.py:89-95` extracts
`-- P243 → -- P236` — but P244/P245 were later inserted between
those markers, so a re-run commits all three sections then fails the
45/150 census assertion and exits before the second database. AND
`_stamp_schema_rung.py:44-47` stamps the **current file's** header
version + live SHA-256 with a UPSERT that **overwrites** the
version row — not the applied rung's own identity; the version-set
check is the report's named gap (a failed/half-applied run can still
be stamped current).

**The fix (this wave, the audit's own acceptance shape adapted to
the house doctrine):**

1. **The P249 rung gains the append_event replacement** — the rung
   script extracts the fresh function definition (the §P249-anchor →
   the function's end) and applies it after the table block, so an
   upgraded DB's function carries the coverage whitelist member. The
   rung's `_rung_sql()` widens to `[_table_block, _append_event_block]`
   — applied in that order (the function is idempotent
   `CREATE OR REPLACE`).
2. **The ordered-history assertion** — `_stamp_schema_rung.py` gains
   a fail-closed pre-stamp gate: the applied version must be
   strictly **greater** than every version already in
   `core.schema_rung_history` for that DB (the numeric
   major.minor.patch comparison, never the lexical `max()`); a
   re-stamp of the current version is a no-op-with-warning (the
   idempotent re-run contract the scripts document), a stamp of an
   EARLIER version refuses (the interrupted-run shape C1 names).
3. **The apply scripts' interrupted-run gate** — `apply_p249_rung.py`
   (the wave's target script; the family's pattern) gains the
   postcondition probes the audit's acceptance names: after the
   DDL, the script asserts the routine's normalized definition
   matches the fresh schema's (`pg_get_functiondef` vs the extracted
   text, whitespace-normalized) BEFORE the stamp runs — a drift
   refuses and never stamps.

**Oracle rows (RED-first):** the fresh-vs-upgraded routine parity
(the upgraded function carries the coverage whitelist member — the
psql-level probe the audit's own experiment ran), the ordered-history
gate (an earlier-version stamp refuses; the current-version stamp
idempotent), the interrupted-run shape (a failed apply never stamps).

### B — the DB-level settlement backstops (the P257 plan's REGISTERED #2; reports 2/5's composite-key ask)

**VALIDATED AT SOURCE:** `gst.settlement_allocation`'s three
evidence columns (`database_schema.sql:9980-9991`) are
**single-column FKs** — `linked_payment_id → banking.payment(id)`
etc. — with the at-most-one CHECK + the three partial uniques, but
NO org-consistency constraint: a payment belonging to org A can be
linked onto org B's allocation (the audits' cross-tenant evidence
row; report 5's LSG21-H04: "tenant-composite evidence keys"). The
service layer validates org match, but the direct-SQL boundary does
not (the audits' "DB correction invariants equivalent to service
checks").

**The fix (this wave):** the **composite-FK backstop** — the
evidence columns become org-scoped: the rung drops the three
single-column FKs and adds
`FOREIGN KEY (org_id, linked_payment_id) REFERENCES
banking.payment(org_id, id)` (the payment/bank_transaction/journal
tables each carry org_id; PostgreSQL needs the referenced columns
UNIQUE — a `UNIQUE (org_id, id)` rides each parent if absent). The
Django mirror stays untouched (the FKs remain the model's own
single-column shape — the ORM only reads through them; the SQL-first
doctrine's exact family: the DDL is the source of truth the mirrors
track).

**Oracle rows (RED-first):** the cross-tenant link refuses at the
SQL boundary (org B's allocation + org A's payment → 42501/23503
class refusal), the same-org link still lands, the fresh-schema load
carries the composite FKs (the p213/p244 schema-census family holds
— no new objects: the three FK constraints swap shape, the census
count stays 48/157).

### C — the VPS doc-truth wave (the runbook's §11, rows 1/2/3/5/6; the fresh-runbook family)

**VALIDATED AT SOURCE (all 8 rows live-checked):** the canonical VPS
docs' stale spots — (1) the SKILL's 42/141 census (live: 48/157, four
sites: lines 32/1018/1069/1094); (2) the 161-files vitest count
(line 521; live: 165); (3) the migrate contradiction (§4's
SQL-first wording vs the wipe runbook's required framework
`manage.py migrate --noinput`); (5) the status header's P205-era
`2fb03f39` commit line; (6) the wipe procedure's absence as a
first-class SKILL section (lives only in Addenda 13-15 + lessons
33-35 — the runbook's own A.15 pointer). Rows 4/7/8 (A.9's dev-web
command, the cage e2e honesty, the open CR-5) are the runbook's own
recorded posture — no canonical-doc change needed this wave beyond
the pointer the §11 row 6 fix carries.

**The fix:** the five stale rows corrected in the canonical docs
(the census + file-count + commit-line + the migrate-wording
clarification + the A.15 wipe appendix pointing at the runbook) —
the doc-truth wave, no code.

---

## The waves

- **Wave A** (C1/H1): the P249 rung's append_event replacement +
  the ordered-history stamp gate + the apply script's
  routine-parity postcondition (3 RED rows first — the probes the
  audit's own acceptance names).
- **Wave B** (backstops): the composite-FK family on the three
  evidence columns (3 RED rows — the cross-tenant refusal at the
  SQL boundary).
- **Wave C** (doc-truth): the five stale-row corrections in the
  canonical VPS docs (no code, no tests).

**Out of scope this wave (REGISTERED for P259+):** the remaining
apply-family scripts' individual hardening (the p243 marker
insertion fix — the report's C1 deeper ask — is the next wave's own
schema-family decision; this wave's gate + parity probes establish
the pattern on the P249 script the report's controlled experiment
actually ran); the NEXT z-mirror refresh (standing — Docker
unavailable in the authoring sandbox).

## The certification bar

backend pytest (the +6 new rows ride the suite) · vitest 1343 ·
tsc/eslint 0 · e2e:full 86 · both mypy ratchets at their pins ·
ruff clean (the bare gate) · the corpus re-pin to P258 (manifest,
CHANGELOG 3.99.91, the count sweep, the poster, the API guide's
P258 Addendum, the sandbox skill, the docker family, session_522 +
completion report + worklog).
