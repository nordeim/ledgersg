# Remediation Plan — P131: the historical rate bands + the period-lock override audit seam + the audit-coverage banking/invoicing rung (audit 1's F-06, audit 2's M-03 + M-01's first ladder rung)

> **Date:** 2026-12-08 · **Sprint:** P131 · **Session:** 274
> **Source register:** the two 2026-12-08 independent audits (committed
> `b8e097fc`, both auditing HEAD `314620ed` = the P127 tree; re-validated
> finding-by-finding in the P128 plan's §0 ledger; the P130-relevant rows
> re-validated in the P130 plan's §0). This sprint executes the P130 §4
> forward register's first two legs **plus the audit-2 M-01 ladder's
> first rung** — all three ride the ONE schema rung **v1.2.27**:
>
> - **Audit 1's F-06 (Low).** "Historical GST rate bands exist only for
>   `SR` and `TX` … Only `SR` and `TX` have 8 %/7 % rows. Other
>   positive-rate codes (`BL`, `IM`, `DS`, `RC`, `TX-E`, `TX-RE`, …)
>   are seeded at 9 % from 2024-01-01 only. `add_line` calls
>   `TaxCodeService.is_effective` and rejects the document ('not
>   effective on the document date') … back-dated entry or migration of
>   2023-or-earlier transactions using those codes is impossible." The
>   audit's fix: "Seed the historical bands for every positive-rate
>   system code, with a parity test extending the existing 18-code
>   catalogue gate."
> - **Audit 2's M-03 (Medium).** "Period-lock override GUC lacks a
>   dedicated alerting seam … operator override is session GUC
>   `ledgersg.period_lock_override='on'` with no described
>   alert/approval/audit row … legitimate correction indistinguishable
>   from misuse without voluntary record." The audit's fix: "emit audit
>   row + alert on override fire, require ticket reference, surface in
>   GST UI."
> - **Audit 2's M-01 (Medium, the first ladder rung).** "DB audit
>   coverage 14 of ~36 mutating tables … ~22 tables still
>   app-emit-only … Fix: continue ladder documents → journals →
>   payments → banking, each with a RED-first direct-SQL test." The
>   banking domain + the invoicing remainder are the un-covered seam:
>   `banking.bank_account`, `banking.bank_transaction`,
>   `banking.payment_allocation`, `invoicing.document_attachment`
>   (documents/journals/payments themselves are covered since the
>   P11-era triggers + the P126 six).
>
> **Baseline reproduced before any change (this session — the sandbox
> survived the recycle: PG 17 + both DBs + the venv + node_modules +
> chromium; both dev servers up, the demo login 200 against the intact
> canonical substrate):** backend **2134** (57.88s) · vitest
> **932/932** (150.25s) · tsc **0** · eslint **0 errors / 0 warnings**
> · mypy ratchet **682≤823** · env sweep **zero drift** · mobile-nav
> **17/17 — the EIGHTY-SEVENTH consecutive verdict: NO TailwindCSS v4
> bug**.

## 0. The validation ledger (this session's re-validation of the three P131 findings at the P130 tree)

Re-checked finding-by-finding at HEAD `d26f91d1` (the P130 tree + the
user's session-log commits) before planning:

| ID | Sev | Status at P130 | This session's re-validation |
|---|---|---|---|
| audit 1 F-06 | Low | OPEN — this sprint | `database_schema.sql`'s HISTORICAL section (≈L3584–3615) seeds the 8 % band (2023-01-01→2023-12-31) and the 7 % band (2007-07-01→2022-12-31) for **exactly two codes — `SR` and `TX`** (grep-verified: the two INSERT blocks carry 2 rows each). The positive-rate system catalogue is 8 codes — `SR`, `DS`, `TX`, `IM`, `TX-E`, `BL`, `RS`, `TX-RE` (the P123 parity spec's rate column: all 0.0900) — so **six codes carry NO historical band** (DS, IM, TX-E, BL, RS, TX-RE): a back-dated document on any of them fails `is_effective` ("not effective on the document date" — `tax_code_service.py:164`, the fail-closed resolution). The org-scoped copies are single-band by design (the seed copies the current row only), so the SYSTEM band is the only back-dated path — the `get_tax_code_by_code` resolution rule (org-scoped wins, else system, latest effective_from in force) already honours the sibling-band shape for SR/TX today. Confirmed. |
| audit 2 M-03 | Medium | OPEN — this sprint | `core.enforce_gst_period_lock()` (schema ≈L2953–2993): the override branch is `IF current_setting('ledgersg.period_lock_override', true) = 'on' THEN RETURN NEW` — **no ticket, no audit row, no alert** (grep: `period_lock_override_ticket` has zero hits; `PERIOD_LOCK_OVERRIDE` has zero hits in the schema and the app tree). The audit-trail vocabulary (`audit.event_log.action` CHECK, ≈L1695) has no override word; `audit.append_event`'s emission whitelist has no journal entry. The P121 test pins the pre-ticket contract (`test_the_privileged_override_allows_the_write` sets only the override GUC — the P101-gated-contract-update precedent applies). The app-side surfaces: the audit-log API/UI treat `action` as a free string (no closed vocabulary client-side), so the new word flows through with no web change. Confirmed. |
| audit 2 M-01 | Medium | OPEN — this sprint (the first rung) | The 14 covered tables (grep `CREATE TRIGGER trg_audit`): organisation, document, document_line, journal entry, journal line, gst return, payment, contact, coa account, tax_code, fiscal_year, fiscal_period, user_organisation, role. The un-covered mutating tables in the audit's own ladder order — the banking domain (`banking.bank_account`, `banking.bank_transaction`, `banking.payment_allocation` — all RLS'd, verified live in the test DB) + the invoicing remainder (`invoicing.document_attachment`, RLS'd) — are app-emit-only: a direct SQL write leaves NO audit row. The P126 pattern (DROP+CREATE on the shared `audit.log_change()`) is the established extension mechanism. Confirmed. |
| the remaining register rows (M-06/M-07/M-02, F-01 option 2, F-05/F-08/F-09, M-05, H-01 live half, H-02, H-03) | — | unchanged from the P130 §4 register | Not re-litigated — the P128/P129/P130 §0 ledgers hold; the forward register order stands. |

## 1. The design (the legs, TDD RED-first — all three ride schema v1.2.27)

### A. The historical rate bands for every positive-rate system code (audit 1's F-06)

**A1 — the seed block (fresh installs).** The HISTORICAL section's two
INSERT blocks gain the six missing codes each — every row mirrors the
current-row's full flag set (is_input/is_output/is_claimable/
is_reverse_charge + the F5 boxes + `is_gst_charged`/`name` EXPLICIT,
the P123 doctrine) at the historical rate: **8 % band**
(2023-01-01 → 2023-12-31) and **7 % band** (2007-07-01 → 2022-12-31)
for `DS`, `IM`, `TX-E`, `BL`, `RS` (with the P120 semantics:
is_claimable FALSE + is_residual_input_tax TRUE) and `TX-RE`
(is_residual_input_tax TRUE). Descriptions carry the historical
suffix ("Deemed Supply (8%)", …) — the SR/TX convention.

**A2 — the existing-host rung.** One guarded
`INSERT … SELECT * FROM (VALUES …) AS v(…) WHERE NOT EXISTS (… code
AND org_id IS NULL AND effective_from …)` — the P109 TX-RE
idempotence pattern (the UNIQUE(org_id, code, effective_from)
constraint does NOT catch duplicate system rows — NULL org_id rows
are distinct — so the anti-join IS the idempotence). A v1.2.26 host
re-runs it; the second pass is a no-op.

**A3 — the parity gate.** `tests/gst/test_historical_rate_bands_p131.py`
(the P123 file's conventions):
- the **RED rows** — every positive-rate system code carries the 8 %
  band and the 7 % band (six codes × two bands are missing at the
  current tree);
- the **band truth rows** — SR's 7 % band spans 2007-07-01 →
  2022-12-31 at 0.0700; the 8 % band 2023-01-01 → 2023-12-31 at
  0.0800; no band overlaps the current row's window;
- the **zero-rate truth row** — the 0-rate codes (ZR/ES/…) carry
  exactly ONE row each (no bands — a 0 % code has no rate history);
- the **flags-mirror row** — each new band row's IO/claim/RC flags +
  F5 boxes match its code's current row (the parity spec's values);
- the **back-dated resolution row** — `get_tax_code_by_code(None,
  'DS', date(2023, 6, 1))` resolves the 8 % system band (the
  audit's own consequence: back-dated entry becomes possible);
- the **rung pin** — the schema file carries the guarded INSERT (the
  idempotence), and the file's header says **1.2.27**.

### B. The period-lock override audit/alert seam (audit 2's M-03)

**B1 — the ticket gate (the BEFORE function).** The override branch of
`core.enforce_gst_period_lock()` gains the attribution requirement:
`current_setting('ledgersg.period_lock_override_ticket', true)` must
be a non-empty trimmed string — an override session that set the
override GUC but no ticket is REFUSED (`RAISE EXCEPTION … 'the
period-lock override requires a ticket reference …'`, the same
check_violation grade). Fail-closed: an unattributable override never
reaches the ledger. The operator contract becomes the GUC PAIR
(`SET ledgersg.period_lock_override = 'on'; SET
ledgersg.period_lock_override_ticket = '<ticket>'`).

**B2 — the evidence emission (a dedicated AFTER trigger).** A new
`audit.period_lock_override_evidence()` function + two trigger
attachments (`trg_period_lock_override_evidence` on `journal.entry`
AFTER INSERT OR UPDATE OF entry_date, org_id + on `journal.line`
AFTER INSERT OR UPDATE — mirroring the §11f gate's event set): when
the override GUC is 'on', the row emission fires through
`audit.append_event` — action **`PERIOD_LOCK_OVERRIDE`**, entity =
the written row, org anchored on the **journal entry** (the live
org-bearing subject — for a line, its parent entry; for an entry,
itself — the AFTER timing makes the row visible to the org-source
SELECT, which the BEFORE timing would not), `new_data` carrying the
ticket + the write facts (the table, the row id, the entry date, the
moved-from/moved-to on re-dating), the actor from
`core.current_user_id()` (NULL for a pure psql maintenance session —
the honest shape). The emission is ATOMIC with the write (the same
transaction — the P126 critical-emission doctrine by construction);
a per-row emission is the faithful "every write fact under override
is recorded". The GUC-off path is a no-op (one `current_setting`
read — no measurable cost on the hot path).

**B3 — the vocabulary + the whitelist.** The `audit.event_log.action`
CHECK gains `PERIOD_LOCK_OVERRIDE` (the CREATE TABLE inline list +
the P101c double-name drop-list re-ADD block — the established
pattern); `audit.append_event`'s entity whitelist gains
`('journal', 'entry')` — the live org-bearing row doctrine (the
`core.user_organisation` precedent: journal.entry carries org_id on
its own row).

**B4 — the tests.**
`tests/security/test_period_lock_override_seam_p131.py` (the P121
file's fixtures/conventions):
- the **RED row** — the override write WITH the ticket lands the
  `PERIOD_LOCK_OVERRIDE` row on the payment… on the journal entry
  (currently: zero rows — the silent-override era);
- the **ticket row** — the override WITHOUT the ticket is refused
  (the fail-closed attribution; the write does not land);
- the **entry-INSERT row** — an override entry insert emits the entry
  row + a row per line (the AFTER timing proves the org anchor
  resolves — the BEFORE-timing trap documented);
- the **re-dating row** — an override entry re-date emits with the
  moved-from/moved-to facts;
- the **no-override truth row** — a normal (unlocked-period) write
  emits NO override row (the inertness pin);
- the **P121 contract update** — `test_the_privileged_override_
  allows_the_write` gains the ticket GUC (the P130/P101
  gated-contract-update precedent).

### C. The audit-coverage banking/invoicing rung (audit 2's M-01, the first ladder rung)

**C1 — the four triggers.** `trg_audit_bank_account`,
`trg_audit_bank_transaction`, `trg_audit_payment_allocation`,
`trg_audit_document_attachment` — each `AFTER INSERT OR UPDATE OR
DELETE` → `audit.log_change()` (the P126 pattern: DROP+CREATE, the
§13-ladder idempotence). The DB audit coverage goes **14 → 18
tables**; the banking domain is fully covered (payment was already);
the invoicing remainder (document_attachment) closes the invoicing
domain.

**C2 — the tests.**
`tests/audit/test_trigger_coverage_p131.py` (the P126 file's
conventions): the schema census (the four DROP+CREATE pairs ship;
the changelog names v1.2.27); per-table RED-first direct-ORM rows
(the audit's own prescribed test shape — a direct write lands the
CREATE row; the UPDATE lands the changed-field diff; the DELETE row
survives as evidence); the org attribution (each row carries the
org) — banking/payment_allocation fixtures per the existing banking
test conventions.

### D. The Docker-stack review round (the standing ask)

The four deployment files (`apps/backend/docker-compose.yml`,
`apps/backend/docker-initdb/02-test-db.sh`,
`apps/backend/backend_api_service_docker.sh`,
`apps/backend/tests/check_docker_health.py`) re-reviewed against the
P93–P130 posture; any genuine defect repaired with the in-step gate
pin updates (the schema-header pin inside the p110 gate moves to
v1.2.27). The live build-and-boot proof stays deferred (no Docker
daemon in this sandbox — the P11/P93 constraint, verified standing).

### E. The docs + corpus batch

The P131 plan (this file) · CHANGELOG entry · the manifest bump
(backend 2134 → 2134+N, web 932 unchanged, e2e 81 unchanged, badge
recompute) + the corpus surfaces (README badge/suites/Backend Suite
row; CLAUDE Frontend row; PAD Test Coverage row; DEPLOYMENT
expected-count; the sandbox skill §8 numbers) · the AGENTS/CLAUDE
heads · DEPLOYMENT (the **§13 ladder rung v1.2.26 → v1.2.27** + the
P131 revision preamble + the override-ticket operator note in the
period-lock context) · the API guide (a version bump noting the
audit-trail's new PERIOD_LOCK_OVERRIDE action word — the envelope is
additive; no endpoint changes) · both posters' counts · the worklog +
the session_274 log. The `.env.example` sweep re-proves zero drift
(no new env keys this sprint — the GUC pair is a DB-session seam, not
an app env var).

## 2. The work items (TDD, RED-first)

- **A —** the RED historical-bands suite → the GREEN seed rows (the
  fresh block + the guarded rung) + the version bump (header +
  changelog + the 11 in-step test pins + the p110 docker pin).
- **B —** the RED override-seam suite → the GREEN ticket gate + the
  evidence function/triggers + the vocabulary + the whitelist + the
  P121 contract update.
- **C —** the RED coverage suite → the four GREEN triggers.
- **D —** the Docker review round + any repair + the gate pins.
- **E —** the docs + corpus batch (manifest bumped FIRST) + the
  verification matrix + the screenshots (the session-274 pair) + the
  worklog + the session_274 log.

## 3. The verification gate (POST-change, the full table)

**The schema refresh mechanics (the §4 discipline):** the test DB
(`test_ledgersg_dev`, disposable) gets the v1.2.27 blocks via the
idempotent rung application; the live dev DB (`ledgersg_dev`) gets
the SAME rung (never the full file — the §13 ladder warning). Both
re-verified by the parity/coverage tests themselves.

pytest full ×2 (**2134+N**) · vitest **932/932** (the web tree is
untouched this sprint) · tsc 0 · eslint 0 errors / 0 warnings · ruff
0 tree-wide · mypy ratchet ≤823 (no app code changes expected — the
legs are schema + tests; if `period_lock.py`'s docstring changes, the
touched modules type clean) · **e2e:full 81/81 ×2** (no API surface
change — the sprint is DB-level; the `/tmp/backend.log` truncation
before each run, the §7a lesson) · rls_smoke 13/13 · the corpus gate
(manifest bumped FIRST) · the Docker static gates (the 58
docker-named tests, the p110 pin at v1.2.27) · the doc-truth gates
(re-run AFTER the doc batch) · the env sweep (zero drift — no new
keys) · the mobile-nav probe (the EIGHTY-EIGHTH verdict) · the
screenshots (pixel-verified) · **schema v1.2.27** (the header + the
changelog + the §13 ladder rung; 35 domain objects / 117 policies
UNCHANGED — DML + triggers + one CHECK re-ADD + one function CREATE +
the whitelist CREATE OR REPLACE).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **Audit 2's M-06** — the AP-secret rotation runbook + the boot
   fail-closed check + the startup test · **M-07** — the CSV
   companion disclosure (the bundle README convention — CSV bytes
   stay stable) · **M-02** — the emit classification table (publish
   the call-site census, the new-security-adjacent default).
2. **Audit 2's M-01 remaining rungs** — the core-domain tables
   (app_user? the exchange_rate/currency globals, organisation_
   setting, document_sequence) and the gst-domain remainder
   (threshold_snapshot, organisation_peppol_settings) — the next
   ladder sprint.
3. **Audit 1's F-01 option (2)** — the stronger blocking semantics ·
   **F-05** (the request-transaction I/O deferral — architectural) ·
   **F-08** (CI permissions + SHA pins) · **F-09** (the demo-image
   hardening) · **I-01's remainder** · **I-03** · the dev host-split
   cookie alignment (audit 2's M-05).
4. **The M-03 surface rider** — the GST-UI-facing override query
   surface (a settings/GST panel listing the recent override rows
   with their tickets — the audit trail already carries the rows;
   the dedicated panel is presentation).
5. **The H-01 live half** — the sandbox `DELIVERED` receipt: needs a
   daemon/network-equipped host (Storecove AP round-trip).
6. **The long-term register** (unchanged): audit 2's **H-02**
   MFA/TOTP/WebAuthn + step-up + breach-corpus screening · **H-03's**
   export-consumer propagation legs · the live Docker build proof ·
   IRAS API filing.
