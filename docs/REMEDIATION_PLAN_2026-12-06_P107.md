# Remediation Plan — P107: the breach-clock + audit-export + hygiene batch

> **Date:** 2026-12-06 · **Sprint:** P107 · **Session:** 235
> **Source register:** the two independent audits
> `docs/Independent_Code_Review_Audit_Report_2026-12-06_1.md` (R1) and
> `docs/Independent_Code_Review_Audit_Report_2026-12-06_2.md` (R2) —
> re-validated finding-by-finding against the **P106-remediated**
> codebase BEFORE this plan was written (the P106 fixes spot-verified in
> code this session: the RC posting split at journal_service L504-529,
> the SGUEN derivation at xml_mapping_service L230, the CSP 8 KB cap,
> the compose bind knob L115, the serializer EXACT contract L130/186).
>
> **Baseline reproduced before any change:** backend **1748 passed ×2**
> (44.97s + 45.82s) · vitest **905/905 (113 files)** (153.02s) · the dev
> stack live (PG 17 rootless :5432, Redis :6379, backend :8000 health
> 200, web :3000) · both databases at v1.2.14 (**35 domain objects /
> 117 policies** probed live; the audit.event_log.changed_fields column
> DEFAULT '{}' NOT NULL verified) · `git pull` clean (HEAD `44ebe4e0`).

## 0. The validation ledger (every finding re-checked against the P106 code)

### R1 (report 1) — the GST/regulatory audit

| Code | Claim | Verdict (this session, against the P106 code) |
|---|---|---|
| H-01/H-02 | GL↔F5 posting divergence | **FIXED (P106)** — the claimability split + AP-net verified in code (L504-529); the 14 invariant tests green in both baseline runs |
| M-01 | Box 13 includes RC purchases | **FIXED (P106)** — the P95 pin corrected; invariants green |
| M-05 | Peppol identity pair | **FIXED (P106)** — the parenthesised derivation + SGUEN form at L230 |
| L-01/L-02/L-03/L-04 | CSP cap / bodyless 204 / PDF map / compose bind | **FIXED (P106)** — all four verified in code this session |
| L-05 | Documentation drift | **FIXED in part (P106)** — the README security rows corrected; the PAD backlog stays registered forward |
| M-02/M-03/M-04/M-08 | apportionment / TX-E / time-of-supply / F7-F8-IGDS | **OPEN, disclosed** — the README known-limitations section carries them; each needs operator/domain decisions (registered forward, unchanged) |
| M-06 | PINT-SG local subset | **DISCLOSED (P106)** — the README row re-scoped; the artefact vendoring stays forward |
| **M-07** | **Breach log has no notification clock** | **CONFIRMED OPEN** — `grep timedelta\|deadline\|overdue\|due` in breach_log_service.py / models/pdpa_breach_log.py → nothing; only `pdpc_notified_at` stamps exist. **THIS SPRINT'S FLAGSHIP** |
| L-06 | Suite not hermetic | OPEN — registered forward (test-infra posture; conflicts with the zero-skip doctrine) |

### R2 (report 2) — the compliance/security audit

| Code | Claim | Verdict |
|---|---|---|
| H-01 | F5 seams (FX fallback / manual boxes) | PARTIALLY — the FX path fails CLOSED at posting (P82); the manual-box cross-validation registered forward (tied to R1-M-04) |
| H-02 | PINT-SG conformance; ProfileID | ProfileID **FIXED (P106)** — the server-side pin; the live sandbox round-trip stays forward (external service) |
| H-03 | No production superuser guard | **REFUTED** (P95/A05 `ledgersg.E095` guard at production.py:189-229) |
| H-04 | serializer tolerance + posted-header freeze | Part 1 **FIXED (P106, verified in code)**; **part 2 now VERIFIED-CLOSED**: the P95/A08 trigger `journal.prevent_mutation` pins the FULL header (entry_number/entry_date/narration/source_type/source_id/posted_by/reference/posted_at/fiscal_year_id/fiscal_period_id/org_id/reversal_of_id — database_schema.sql L2503-2516) + `tests/invariants/test_journal_header_immutable_p95.py` (5 pins) + NO PATCH endpoint exists on the journal surface (views.py: JournalEntryDetailView is GET-only). Nothing left to build |
| H-05 | changed_fields NULL class | **FIXED (P106)** — the column contract probed live this session (DEFAULT '{}' NOT NULL) |
| H-06 | rotation soak | **DONE (P106)** — the soak tests ride the 1748 baseline |
| **M-01** | **39 broad excepts / 1 print / 1 assert** | **CONFIRMED residue (44 unannotated broad excepts + 2 prints)** — the sampled sites are deliberate fail-closed/fail-open patterns (typed re-raise, logged-and-continue); the genuine residue is the 2 prints. **THE BOUNDED CUT THIS SPRINT** (the audit's own verdict: "none is a defect") |
| M-02 | number-allocation concurrency | **NOW VERIFIED-CLOSED** — `uq_doc_org_type_number UNIQUE(org_id, document_type, document_number)` (schema L1161) + `core.get_next_document_number` (FOR UPDATE, L1869) + `approve_document` atomic + select_for_update + the P96 stress test `test_document_sequence_concurrency_p96.py` (8 threads × 25 allocations, unique+contiguous) + the P100 approval pins. The audit's "Reasoned, Open" missed the P96 stress test; this session closes it with evidence |
| M-03 | access token in JS memory | accepted risk (the docs reworded P106) |
| M-04 | PDPA erase-block | **REFUTED** (the P102 test pins the floor) |
| M-05 | SGT/UTC date-line sweep | OPEN — registered forward (its own batch; the P84 instance fixed) |
| M-06 | doc corpus outgrows gate | partially addressed; the archival refactor stays forward |
| M-07 | bundled audit_runner vacuous PASS | noted — the `skills/` tree is EXCLUDED from code checking/testing/compilation by the operator instruction; no change |
| L-01 | .env.example thin | **REFUTED** (sweep-verified; re-run this sprint in the docs batch) |
| L-02 | no repo-wide query budget | registered forward |

### The P105 forward register (carried)

"the audit-log export/digest surface" + "the breach-log e2e spec" — both
land THIS sprint (items B and D below). MFA stays long-term forward.

## 1. The work items (TDD, RED-first)

### P107-A — the PDPA breach notification clock (R1-M-07, schema v1.2.15)

The s26 duty is the module's most time-critical obligation and the
console cannot warn the DPO the clock is running out. The statutory
basis re-verified THIS session against Singapore Statutes Online and
the PDPC "Guide on Managing and Notifying Data Breaches" (s26D(1)):
notify the PDPC **as soon as practicable and in any case no later than
3 calendar days after the day the organisation makes the assessment
that the breach is notifiable**.

- **A1 — the schema (v1.2.15).** `core.pdpa_breach_log` gains two
  nullable TIMESTAMPTZ columns: `assessed_notifiable_at` (the moment
  the first notifiable assessment landed) and `pdpc_due_at` (the
  statutory deadline — the END of the 3rd calendar day after the
  assessment day). The idempotent P107 block (ADD COLUMN IF NOT
  EXISTS); the header v1.2.15; the changelog row; the §13 ladder row.
  NO table/policy change — **35 objects / 117 policies UNCHANGED**.
- **A2 — the service stamp.** `breach_log_service.assess_breach`:
  when the outcome is NOTIFIABLE_PDPC / NOTIFIABLE_PDPC_INDIVIDUALS
  and `assessed_notifiable_at` is NULL, stamp it
  (**first-notifiable-wins** — a re-assessment cannot extend the
  statutory clock) and compute `pdpc_due_at` (SGT calendar semantics
  — Django's Asia/Singapore timezone). A NOT_NOTIFIABLE assessment
  stamps neither. The stamps ride the existing update_fields list and
  the audit emission's new_data.
- **A3 — the read surface.** `BreachLogSerializer` gains the two
  stamps + a `clock_status` SerializerMethodField derived against
  `timezone.now()`: `NOT_RUNNING` (no notifiable assessment yet) ·
  `NOTIFIED` (`pdpc_notified_at` set — the duty met) · `OVERDUE`
  (past due, unnotified) · `DUE_IN_N_DAYS` (the running clock). The
  list API inherits the fields by construction.
- **A4 — the beat sweep.** `apps/core/tasks.py` gains
  `sweep_breach_clocks()` (the pdpa-breach-clock-sweep row seeded
  daily by `scripts/seed_beat_tasks.py` — the ack-sla-sweep precedent
  verbatim): per org, count notifiable-unnotified-OVERDUE records and
  log the warning (the beat log IS the alert surface).
- **A5 — the web chip.** The settings breach-log card renders the
  clock chip per row: OVERDUE (the danger style) · DUE_IN_N_DAYS ≤ 1
  (the warning style) · NOTIFIED (the success style) · NOT_RUNNING
  (neutral). (+vitest)
- **A6 — the pins.** The schema-shape test (both columns present,
  nullable — pre-existing rows carry NULL by design) · the service
  matrix (first-notifiable-wins; re-assessment does not extend;
  NOT_NOTIFIABLE stamps neither) · the clock derivation matrix · the
  sweep counting · the version-pin test v1.2.15.

### P107-B — the audit-log CSV export (the P105 forward register)

The governance read surface (P105) gains the export half: the DPO's
investigation pack, hash-anchored (the P102 subject-access doctrine).

- **B1 — the endpoint.** `GET /orgs/{org}/audit-log/export/`
  (can_manage_org-gated — the list view's own governance gate): the
  same `action` / `entity_table` filters, the full filtered set
  rendered as CSV (RFC 4180 — the serializer's public fields, the
  newline convention), `text/csv` + `Content-Disposition: attachment`.
  The trailer carries the row count + the **SHA-256 digest** of the
  canonical CSV body (the tamper-evidence anchor — the P102
  `_INTEGRITY_ALGORITHM` doctrine). Bounded: the export refuses
  beyond 10,000 rows with a typed 400 (`export_too_large` — the
  honest bound; the pager is the surface for larger walks). The
  export is a read: no audit emission (the P105 read doctrine).
- **B2 — the pins.** The auth gate (member 403, manager 200) · the
  CSV shape (header row, the trailer pair) · filter propagation ·
  digest determinism (same filter → same digest) · the bound · the
  RLS scoping (another org's rows never leak).

### P107-C — the bounded hygiene cut (R2-M-01)

- **C1 — the 2 prints.** `apps/peppol/services/ap_storecove_adapter.py:52`
  and `config/celery.py:28` — the debug prints become `logger.debug`
  calls (the tree keeps zero `print(` in production code).
- **C2 — the sweep gate.** A standing no-print-in-prod test pins the
  class (the repo tree, `skills/` excluded).
- The 44 unannotated broad excepts stay: the sampled sites are the
  documented fail-closed/fail-open/typed-re-raise patterns (the
  audit's own verdict: none is a defect); the narrowing batch stays
  registered forward.

### P107-D — the breach-log e2e spec (the P105 forward register)

- **D1.** `e2e/breach-clock.spec.ts` (the pdpa.spec.ts API-driven
  pattern + the per-run credentials convention): log a breach →
  assess NOTIFIABLE_PDPC → the list surface carries the clock pair →
  the overdue derivation (a past-due fixture through the API's own
  assessment stamps). e2e:full **74 → 75**.

### P107-E — the docs batch (the operator's standing deliverables)

- README: the P107 milestone + the Current-Status rows (backend
  1748 → 1748+N, e2e 74 → 75) + the compliance section's breach-clock
  row updated.
- AGENTS.md + CLAUDE.md heads (CLAUDE 2.104.0) — the P107 entry.
- The corpus manifest (backend 1748 → 1748+N / web 905 → 905+M / e2e
  75) + the six status surfaces via `scripts/status_block.py`.
- `docs/DEPLOYMENT.md`: the §13 ladder row (v1.2.14 → v1.2.15) + the
  §4/§7 counts (35/117 and 1748+N).
- `API_CLI_Usage_Guide.md` 3.41.0 + the P107 addendum (the breach
  clock contract — the stamps, the s26D derivation, the clock_status
  vocabulary; the audit-log export contract — the CSV shape, the
  digest, the bound).
- Both posters: the P107 history line + the new counts.
- `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`: the §8
  readiness numbers post-P107.
- The root `.env.example`: the P107 re-verification entry (zero new
  knobs — the clock is a domain constant, not a knob; the sweep stays
  zero-drift).
- `worklog.md` + `docs/session_235.md` + the screenshots (the P107
  money shot: the breach card's OVERDUE clock chip + the audit-log
  export; the standing dashboard/banking/mobile-nav set).

## 2. The verification gate (POST-change, the full table)

pytest full ×2 (1748 → 1748+N: the A/B/C pins, the version-pin
update) · vitest (905 → 905+M — the A5 web pins) · tsc 0 · eslint 0/0 ·
ruff 0 tree-wide · `make lint-mechanical` 0 · `make format-check` 0 ·
mypy ratchet measured (≥673/823) · **e2e:full 75/75** · mobile-nav +
translate + the live browser walk — the FORTY-FIFTH consecutive
TailwindCSS-v4 verdict (the 375px drawer probes) · rls_smoke 13/13 as
ledgersg_app · the corpus gate 4/4 (the manifest bumped FIRST) · the
schema gates (v1.2.15 header + the §13 ladder row + the 35/117 counts
UNCHANGED) · the Docker gates (35/35 static — the counts unchanged)
· the env sweep zero drift · both live DBs re-applied at v1.2.15 (the
idempotent patch path) · the screenshots pixel-verified.

## 3. Registered forward (deliberately not executed)

M-02 apportionment + the attribution table (R1) · M-03 TX-E
rename/split (R1) · M-04 time-of-supply + the manual-box
cross-validation (R1+R2-H-01) · M-08 prescribed periods/F7/F8/IGDS
(R1) · the official PINT-SG artefact vendoring + the live AP sandbox
round-trip (R1-M-06/R2-H-02) · the broad-except narrowing batch
(R2-M-01's 44 sites — the deliberate patterns, batch-annotated) · the
date-line sweep (R2-M-05) · L-06 hermetic-suite posture (R1) · the
PAD/doc-corpus archival refactor (R1-L-05/R2-M-06) · the repo-wide
query budget (R2-L-02) · MFA (long-term) · the live Docker build
proof (no daemon in this sandbox) · F-13.
