# LedgerSG Remediation Report P103 — The IRAS-Ack Reconciliation + Retention-Completion + Schema-Hygiene Batch (M-06/M-07/M-08)

**Date:** 2026-12-06 (session 227)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-06_P103.md` (validated against the
codebase before execution — every finding re-verified live, the baseline
reproduced first: backend 1611 · vitest 875 · the dev stack alive at
v1.2.11)
**Scope:** the P102 forward register's top items — M-06 (the single-source
DDL + the generator-drift gate), M-07 (the retention matrix's financial
rows + the hash-anchored export), M-08 (the IRAS acknowledgment
reconciliation), F-13 re-registered; schema v1.2.11 → **v1.2.12** (DDL
hygiene + the PEPPOL_ACK word + the entity whitelist — NO new tables)

## 1. The validation (RED-first, every claim re-measured)

**M-06 — CONFIRMED as the maintainability hazard the audit named.** The
§12 DO-block generates 4 policies for a 19-table hand-maintained VALUES
list while every table since P95 gets a hand-written block; the live
probe found **zero current gap** (all 26 org_id tables RLS-enabled +
forced with ≥1 policy each) but TWO dead duplicates read in the file:
§12's organisation special-case (superseded by §17's hardened P95/A04
form — dead weight on every fresh load) and §18's byte-identical
re-creation of §17f's event_log SELECT+INSERT pair (§19 drops the
INSERT and installs the writer right after — the documented lifecycle).

**M-07 — CONFIRMED as the two-part remainder.** The matrix covered the
PDPA-side rows only (the financial classes "Not in scope" — the
platform-wide schedule the audit asked for was absent), and the
subject-access export carried **no integrity anchor** (the tamper-evidence
gap).

**M-08 — CONFIRMED at the source level.** `mlr_status` /
`mlr_received_at` / `iras_submission_id` are declared on
`PeppolTransmissionLog` and written by **zero code paths** (grep
verified); no ack ingestion, no reconciliation surface, no SLA alert —
the operational half of the InvoiceNow mandate unbuilt.

**The RED run** (three new files, 31 cases): **23 RED exactly as
designed + 4 pre-green pins** (the today-truth structural pins: the
generator/hand-source disjointness, the live no-gap read, the
action-CHECK lists equal pre-word, the 19-table set pin) + the 4-case
doc-truth extension (the matrix's financial rows). GREEN landed the DDL
hygiene + the vocabulary + the whitelist + the acknowledgement service
+ the views/URLs + the sweep task + the digest — **31/31 GREEN**, the
full-suite blast radius ONLY the two documented pins (the P81 beat seed
4 → 5, the p91 §13 ladder's v1.2.12 row) — zero code regressions.

## 2. The remediation (what landed)

1. **Schema v1.2.12** (`database_schema.sql`): the two dead duplicate
   policy blocks REMOVED (the §12 organisation special-case + §18's
   verbatim event_log pair — the sections keep their rationale comments
   naming the single source); the audit action vocabulary admits
   **PEPPOL_ACK** in BOTH the §9 fresh-load CHECK and the accumulated
   re-add block (the lists pinned EQUAL by the new gate); the
   append_event entity whitelist admits **('gst',
   'peppol_transmission_log')** — the log's own org-bearing row is the
   emission's org source (the P96 live-row doctrine); the changelog row
   + the header bump + the END banner's stale v1.2.5 corrected. A fresh
   load lands the IDENTICAL end-state as v1.2.11 — **34 domain objects /
   113 policies** (verified by reload before and after).
2. **The single-source drift gate** (`tests/security/
   test_schema_rls_generator_drift_p103.py`, 8 tests): one CREATE POLICY
   per (name, table) across the whole file; the §12 generator's list
   disjoint from the hand-written targets; every live org_id table
   enabled+forced+policed; the two action-CHECK word lists equal — the
   M-06 drift class structurally impossible.
3. **The IRAS ack reconciliation** (`apps/peppol/services/
   acknowledgement_service.py` + views + serializers + tasks):
   `POST /api/v1/{org}/peppol/acks/` (manager-gated — the
   PeppolSettingsView.PATCH precedent; the reference contract: both keys
   may ride one payload, the message id is the lookup, the IRAS
   reference the stamp, cross-wired pairs resolving to different logs =
   the typed `ack_reference_conflict`; ACCEPTED → DELIVERED / REJECTED
   → REJECTED; the mlr stamps + the `iras_submission_id` column's
   first-ever writer; idempotent-calm re-ingest — no second audit row;
   the changed decision supersedes; the calm 404 `ack_not_found`);
   `GET /api/v1/{org}/peppol/exception-queue/` (the live-derived three
   classes — ACK_OVERDUE past the 3-day SLA / STUCK_TRANSMITTING past
   24h / REJECTED_UNACTIONED — every entry with age_days, the floors
   riding the envelope); the `sweep_ack_overdue` beat task (the FIFTH
   seed `peppol-ack-sla-sweep` — the daily per-org SLA alert; the P81
   pin extended to 5).
4. **The retention completion + the hash anchor** (the matrix + the
   service + the web): the matrix's NEW §2b — the platform-wide
   financial schedule (the journal/GST/banking/document/Peppol-evidence
   classes under the IRAS 5-year floor, the books' skeleton, the
   framework tables; the operator's ack-SLA reconciliation duty row)
   pinned by the extended pdpa-doc truth gate; the subject-access
   export's NEW integrity block (the SHA-256 digest of the canonical
   subjects JSON — riding the response AND the append-only DATA_EXPORT
   audit row; the public `verify_subject_access_export()` for the
   later dispute; the stranger's export digests its empty list); the
   PrivacyCard renders the digest line (+2 vitest).
5. **F-13 — re-registered** (the git-lfs / archive-branch /
   skills-submodule decisions stay the operator's own; no code, the P81
   doctrine).

## 3. The gate (POST-change, all green)

backend **1642P/0F/0S ×2** (1611 + 31 the P103 batch) · vitest
**877/877 (108 files)** (875 + 2 the digest pair) · tsc 0 · eslint 0/0 ·
ruff 0 tree-wide · `make lint-mechanical` 0 · `make format-check` 0 ·
mypy ratchet **651/823** (measured; the new service/views/serializers
follow their tiers' existing untyped conventions) · **e2e:full 74/74**
(the clean re-run after the log-path fix) · mobile-nav + translate —
the FORTY-FIRST consecutive sprint, no TailwindCSS v4 bug · rls_smoke
13/13 as `ledgersg_app` (the 8001 server restarted with current code) ·
the corpus-truth gate 4/4 (**1642 · 877 · 74 · badge 2593**) · the env
sweep zero drift (the SLA floors are service constants — the P100
numbering doctrine) · the Docker gates 22/22 (no count change — the DDL
is hygiene-only; the orchestrator's `version` subcommand reads v1.2.12
live) · the schema gates (v1.2.12 header + changelog + the §13 ladder
row + the §4 count 34/113 unchanged + the p91/p84/pdpa-doc gates) ·
the screenshots 881-884 pixel-verified (the privacy card's digest line
— the M-07b money shot with the DOM truth asserted — + the standing
dashboard/banking/mobile-nav set).

## 4. The honest notes (the session's own findings, each fixed + proven)

1. **The dev-server log-path breakage — the first e2e run's 7
   failures.** The dev-server restart redirected stdout to a scratch
   file while the P89/P101 e2e specs read the delivered-email evidence
   from **/tmp/backend.log — the canonical daemonize location**. The
   token extraction failed → the confirms posted garbage → 400s; the
   interrupted first run left 8 stale pending invitations that broke
   the second run's strict-mode locators. The fix: the server
   restarted on the canonical path + the residue cleaned + the rate
   budget flushed → **74/74 on the clean re-run**. The lesson (the
   DEPLOYMENT troubleshooting row already documented the path — the
   restart must honour it).
2. **The whole-file reload IS a full wipe.** `database_schema.sql`
   begins with DROP SCHEMA CASCADE ×7 — re-running the file against the
   dev DB (the §4 reload) wipes the demo substrate with it. The e2e
   suite never noticed (it bootstraps its own per-run substrate — the
   P99 self-sufficiency design proving itself); the standing surfaces
   did. The fix: the documented §9 one-command re-bootstrap
   (`bash scripts/bootstrap_demo_substrate_session40.sh`) — the
   capture set then landed. The lesson: after any §4 reload, re-run the
   substrate bootstrap.
3. **The both-references design decision.** The RED file's first draft
   pinned "exactly one reference" — the GREEN design deliberately
   allows BOTH keys on one payload (the operator's relay posts the AP
   message id + the IRAS reference that came back on the ack): the
   message id is the lookup, the IRAS reference the stamp; the true
   conflict is a cross-wired pair resolving to DIFFERENT logs (the
   400 `ack_reference_conflict` — nothing stamped, proven by the test).
4. **The full-suite logger orphaning.** The sweep test's log-capture
   attached to a re-fetched `logging.getLogger("apps.peppol.tasks")`
   and saw NOTHING in the full suite — a sibling test's dictConfig
   (`disable_existing_loggers`) had orphaned the module's own logger
   reference. The fix: the capture monkeypatches the TASKS MODULE's
   `logger` attribute directly — the only stable seam in a
   reconfigured logging tree.

## 5. The register forward

M-01 (the SECRET_KEY default — the P2 register's remainder), L-01
(digest-pinned base image — needs the live Docker daemon this sandbox
lacks), MFA (long-term), the admin unlock console, the web re-send
surface, the breach-notification surface (operator-runbook territory),
the live Docker build proof (no daemon — re-registered), F-13 (the
operator's own decisions). Plan: `docs/REMEDIATION_PLAN_2026-12-06_P103.md`.
