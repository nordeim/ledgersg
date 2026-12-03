# LedgerSG — Remediation Plan P81: The Storecove Contract-Truth Pass (the AP Boundary's Invented Payload + the Premature DELIVERED + the Never-Scheduled Polls) + the TenantModel Auto-Assign Defect

**Date:** 2026-12-03 (session 181)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-03_P80.md` (executed at `5f8c9b57`, CI GREEN; the user's commits `78a7c2cd`/`8120e944` added the session-181 log + the two external audit reports)
**Inputs validated:** this plan is the execution vehicle for the **verified** findings of the two external audit reports (`docs/AUDIT_REPORT_LEDGERSG_2026-12-03_1.md`, `docs/AUDIT_REPORT_LEDGERSG_2026-12-03_2.md`) — every finding below was re-verified against the source this session before inclusion (the reports' claims that did NOT survive verification are listed in §4 with the evidence).
**Sandbox path:** the recycle took the repo, Redis, the venv, node_modules, chromium-1208 and paramiko (PG's root + deb cache + the ssh shim survived; the PG data was the stale `pg_notify`-missing shape from a different cluster lineage — the P63 wipe-and-reinit path). Rebuilt through the P80 runbook: PG (30 tables · 99 policies into BOTH DBs, first attempt), Redis 7.2.5 (PONG), venv, node_modules + chromium-1208, the `.env` files verbatim, the stack up (backend 200 · web 307), the substrate canonical. Baseline: **pytest 1286P/0S ×2 · vitest 795/795 ×2 (running) · tsc 0 · eslint 0 · mypy 822/823 · the sweep holds · mobile-nav 17/17 + translate PASS — the EIGHTEENTH consecutive sprint, NO TailwindCSS v4 bug** (re-proven before any change).

---

## 1. The findings (each verified against the source this session, executed where possible)

### P81-M1 (the headline — audit report 2's F-01, SPEC-VERIFIED by the auditor, re-verified in source this session): the Storecove adapter's payload is an invented contract — every real transmission would 400/422

`ap_storecove_adapter.py::_prepare_payload` (line 204) emits:

```json
{"document": {"type": "Invoice", "format": "UBL", "content": "<raw XML>", "encoding": "UTF-8"},
 "recipient": {"scheme": "0195", "id": "..."},
 "sender": {"client_id": "..."}}
```

Against Storecove's OpenAPI v2.0.1 `DocumentSubmission` (the auditor's spec cross-check; the endpoint is `POST /api/v2/document_submissions`), the real contract is:

- `document` = `SendableDocument`: `documentType` (required, e.g. `"Invoice"` / `"CreditNote"`), `rawDocumentData` = `{document: <base64-encoded XML> (required)}` — the adapter's `type`/`format`/`content`/`encoding` keys do not exist;
- `legalEntityId` (mandatory unless `receiveGuid`) — the adapter sends none;
- `routing` = `{eIdentifiers: [{scheme, id}]}` — the adapter invents a top-level `recipient` object instead;
- `idempotencyGuid` (optional; a duplicate submission returns 422) — the adapter sends none, so a Celery retry after a TIMEOUT can double-submit a real invoice;
- the invented top-level `sender.client_id` does not exist in the contract.

**The masking (why the suite is green):** every test mocks HTTP (`test_ap_storecove.py` mocks `requests.Session`), and the demo org carries no Peppol settings — no test ever asserts the payload's shape against the AP's real contract. The repo's own doctrine (contract-truth gates everywhere else) was never applied at the AP seam.

**The fix (TDD, RED-first):** rewrite `_prepare_payload` to the real `DocumentSubmission`:

```python
{
  "document": {
    "documentType": "CreditNote" if <type is credit note> else "Invoice",
    "rawDocumentData": {"document": base64.b64encode(xml.encode()).decode()},
  },
  "legalEntityId": self.legal_entity_id,      # new: replaces client_id
  "routing": {"eIdentifiers": [{"scheme": scheme, "id": participant}]},
  "idempotencyGuid": str(transmission_log_id),  # retry-safe: a retry resubmits the same GUID
}
```

The `legalEntityId` needs a settings column: `OrganisationPeppolSettings.access_point_legal_entity_id` (the `access_point_client_id` column is repurposed in name and doctrine — see the schema note below). The recipient `scheme`/`id` are parsed from the full peppol_id (`"0195:..."` → scheme 0195), no longer hardcoded. The contract tests pin the exact payload shape (base64 present, `documentType` type-aware, `legalEntityId` threaded, `routing.eIdentifiers` populated, `idempotencyGuid` = the log id) — RED first against the current invented shape, then GREEN on the rewrite.

### P81-M2 (F-02 + F-03 + F-15, VERIFIED): premature DELIVERED + unscheduled status polling + the type-truth gap at the AP seam

- `_update_log_with_result` writes `status = "DELIVERED"` on HTTP 201 — but 201 is AP **acceptance**, not network delivery; `ap_adapter_base.py::TransmissionResult.success()` defaults to `status=DELIVERED` (line 68) for the same reason.
- `check_transmission_status_task` exists (tasks.py:194) but NOTHING ever schedules it: `config/celery.py` defines no `beat_schedule`, `django_celery_beat`'s `DatabaseScheduler` is configured (base.py:282) yet no `PeriodicTask` row is ever seeded (verified: zero references outside the tasks' own docstrings), and no code path calls `check_transmission_status_task.delay(...)` after a successful send — the recipient-side REJECTED/FAILED verdict can never land.
- F-03: `_prepare_payload` hardcodes `"type": "Invoice"` and scheme `"0195"` for ALL documents — a SALES_CREDIT_NOTE is declared "Invoice" at the AP boundary (the P34/P38 type-truth class surviving at the adapter seam).
- F-15: `authenticate()` treats HTTP 404 as auth success (line 95: "API is reachable, auth likely valid") — a misconfigured base URL reports as authenticated.

**The fix:**
1. A new `AP_ACCEPTED`-after-201 semantic: `_update_log_with_result` writes `status = "TRANSMITTING"` (the enum value already exists) + the AP's message id on 201 — DELIVERED becomes reachable ONLY through the status check confirming `"delivered"`. `TransmissionResult.success()` keeps its signature but gains an explicit `status` parameter the adapter passes (`TRANSMITTING` on 201; `DELIVERED` only from `_parse_status_response`).
2. The status-check scheduling: `transmission_service` enqueues `check_transmission_status_task.delay(message_id, org_id)` (ETA +60s, then the task re-enqueues itself on a backoff while still in flight, capped) after a successful send. This is the DatabaseScheduler-compatible path that needs NO beat row for the per-message polls.
3. The housekeeping beat rows (cleanup + overdue sweep) seeded idempotently: a small `scripts/seed_beat_tasks.py` (creates `django_celery_beat.PeriodicTask` rows only if absent) called by the bootstrap + documented in DEPLOYMENT §6 — the operator no longer depends on tribal knowledge.
4. The type-truth: `_prepare_payload` takes the document type; SALES_CREDIT_NOTE → `documentType: "CreditNote"` (and the routing scheme parsed from the peppol_id, not hardcoded).
5. `authenticate()`: 404 → `False` (an unreachable/misrouted endpoint is NOT authentication).

### P81-M3 (audit report 1's H-01, CONFIRMED-LIVE this session — executed): `TenantModel.save()`'s auto-assign guard raises instead of assigning

`common/models.py:74` reads `if not self.org:` — but with `org_id` unset, the descriptor raises `RelatedObjectDoesNotExist` (a `DoesNotExist` subclass, not falsy). **Executed RED this session**: a `Contact(name=..., contact_type='CUSTOMER')` saved with a current-org context in place raised `RelatedObjectDoesNotExist: Contact has no org.` The auto-assign path the method was written for can never run. (Why the suite is green: every service path passes `org` explicitly — the middleware-context path is the untested one.)

**The fix:** guard on the raw column: `if not self.org_id:` — the report 1's own recommended fix, plus a regression test that constructs a `TenantModel` subclass with no org, sets the tenant context, saves, and asserts `org_id` was populated from the context (RED first — it raises today).

### The explicitly deferred findings (recorded, not this sprint — the honest scope)

- **F-04 (FX posting)**: verified real (0 refs in journal_service, `fx_gain_loss=0.0000` hardcoded) but it is a **P82-scale engine change** (base_* threading + rate source + realized gain/loss + revaluation) — deferring to its own sprint as report 2 itself sequences (P82).
- **F-05 (live e2e in CI)**: real (the CI e2e job runs no-backend shape 15P/38S) — its own sprint (P83), it needs CI-service plumbing.
- **F-06/F-14/F-16 (the corpus drift: badge 2127, 2,096 intro, 1270 table row, backend README v1.0.1/NUMERIC(10,4), CLAUDE 1199/P40 table, PAD 1199/779, SKILL 1199, DEPLOYMENT §7 1279)**: real and verified — **the mechanical number corrections happen in THIS sprint's docs batch** (§3 T5) with the measured P81 numbers, and the standing corpus-truth gate is report 2's P84 (next sprint, so the gate lands against a settled corpus once, not against a moving one).
- **R1 H-02 (AuditEventLog `on_delete=CASCADE`)**: the DB table verifiably carries NO FK (schema §audit.event_log — checked this session); the model-level CASCADE is ORM-declared only. Real but lower-impact than report 1 argues (no DB cascade exists to fire; the model declaration is the drift) — folding the model alignment (`on_delete=DO_NOTHING`) into this sprint as a small TDD item (P81-M4) since the report explicitly asked for verification, and the verification is done.
- **R1 M-01 (Contact.contact_type blank)**: the DB CHECK forbids blank; the model allows it. The API serializer requires it (P80's backfill carries it explicitly) — aligning the model (`default="CUSTOMER"`) is a one-line P81-M4 companion with a test.

## 2. What this plan deliberately does NOT do

- **No live Storecove transmission** (no credentials in the sandbox; the contract rewrite is pinned to the OpenAPI v2.0.1 shape the auditor cross-checked — the runtime probe is explicitly UNVERIFIED-RUNTIME in the report and stays so).
- **No F-04 FX engine change, no F-05 CI plumbing** (deferred to P82/P83 per §1).
- **No schema-wide rewrite** — the ONE schema change is `gst.organisation_peppol_settings.access_point_client_id` → repurposed with a new column `access_point_legal_entity_id` added alongside (the old column stays for rollback; the model reads the new one) — SQL-first, gated by the P71 no-migrations doctrine, loaded into BOTH DBs by the documented §4 path.
- **No web source change expected** (the transmission surfaces are backend-only; the web suite is the inertness proof at 795/795).

## 3. The TDD contract per task

- **T1 (P81-M1, the payload):** RED — new contract tests assert the `DocumentSubmission` shape (base64 `rawDocumentData`, `documentType`, `legalEntityId`, `routing.eIdentifiers`, `idempotencyGuid`); they FAIL against the current invented payload. GREEN — the rewrite. The old payload keys (`format`, `content`, `encoding`, `recipient`, `sender`) appear nowhere.
- **T2 (P81-M2, the lifecycle):** RED — a test that a 201 write leaves the log `TRANSMITTING` with the AP message id (it writes DELIVERED today); a test that a successful send enqueues the status-check task (nothing enqueues it today); a test that `authenticate()` returns False on 404 (True today); a test that a credit note's payload carries `documentType: "CreditNote"` (Invoice today). GREEN — the semantic + scheduling + probe fixes. The beat seeding script + its idempotence test.
- **T3 (P81-M3, TenantModel):** RED — the executed-this-session probe as a regression test (raises today). GREEN — the `org_id` guard; the test asserts context-population.
- **T4 (P81-M4, the audit-model + contact-type alignments):** RED — a test asserting the model's `on_delete` is DO_NOTHING (CASCADE today); a test asserting `Contact.contact_type` has a default the DB CHECK accepts. GREEN — the two model alignments.
- **T5 (the matrix + the docs):** pytest (1286 + the new tests) ×2 · vitest 795/795 ×2 (inertness) · tsc/eslint 0 · mypy (the ratchet may move — the adapter rewrite is typed; shrink or hold, never grow) · build + prod-CSP smoke 5/5 · **e2e:full 53/53** · the CI shape · rls_smoke 13/13 · **mobile-nav 17/17 + translate (the eighteenth sprint, re-proven POST-change)** · the probes · npm audit 0 + pip-audit 0 · the `.env.example` sweep · the docs batch (README badge/status-table numbers F-06 corrected to the measured counts + Quick Start F-11 sequenced through §3/§4 + backend README M-04 corrected to v1.2.4/NUMERIC(19,4) + the API guide P81 addendum + DEPLOYMENT §6 beat-seeding note + the corpus headers + the `.env.example` P81 entry) · the posters aligned (ds1 + qw4) · the screenshots (600-607) · the audit-validation annex (§4 below) appended to the P81 report — the two external reports get their verification verdicts recorded in the repo.

## 4. The audit-report verification register (the deliverable the user asked for: "need your verification and validation")

| Report | Finding | This session's verdict | Evidence |
|---|---|---|---|
| R1 | H-01 TenantModel.save guard raises | **CONFIRMED-LIVE (executed)** | the probe above; `common/models.py:74` |
| R1 | H-02 audit model CASCADE vs no-FK design | **CONFIRMED (model-level)** — the DB table has NO FK (schema verified); the ORM declaration is the drift; fixed as P81-M4 | `database_schema.sql` §audit.event_log; `common/models.py:60` |
| R1 | M-01 Contact.contact_type blank vs DB CHECK | **CONFIRMED** (P80 already hit it live) — model default added as P81-M4 | `contact_contact_type_check`; P80 report |
| R1 | M-02 production CSP report-only | **CONFIRMED** — `base.py:382` `CONTENT_SECURITY_POLICY = None`; docs-only correction this sprint (the enforce-vs-report decision is the operator's; the README language is corrected to say report-only) | `config/settings/base.py` |
| R1 | M-03/M-04 + R2 F-06/F-16 (counts, versions, precision drift) | **CONFIRMED** (all the cited numbers found in the docs) — mechanical corrections in T5; the standing gate next sprint | README badge/lines; DEPLOYMENT:14; backend README:103,113 |
| R1 | L-01 Storecove 404 auth / R2 F-15 | **CONFIRMED** — fixed in T2 | adapter:95 |
| R1 | L-02 GST schemes lowercase duplicates | **CONFIRMED-AS-DESCRIBED but LOW** (a reporting-vocabulary nit; deferred to the hygiene sprint P85) | model choices |
| R1 | L-03 package.json separator keys | **CONFIRMED** (present) — deferred to P86 hygiene (cosmetic, breaks nothing; npm tolerates) | package.json |
| R1 | L-04 db_table quoting hack | **CONFIRMED-AS-DESIGNED** — the P34-era schema-qualified backend contract, documented in the PAD; not a defect; the auditor's own fix suggestion is already the implemented design | model db_table |
| R1 | L-05 Beta classifier + web README boilerplate | **CONFIRMED** — classifier aligned in T5 (the repo's own docs say production-grade; the classifier follows), web README replaced in T5 | pyproject:13 |
| R2 | F-01 payload incompatible | **CONFIRMED (source)** — executed as P81-M1; the runtime half stays UNVERIFIED-RUNTIME (no credentials) honestly | adapter:204-227 |
| R2 | F-02 premature DELIVERED + no polls | **CONFIRMED** — executed as P81-M2 | transmission_service:317; celery.py; base.py:282 |
| R2 | F-03 credit note as Invoice | **CONFIRMED** — executed as P81-M2 | adapter:220 |
| R2 | F-04 FX unconverted | **CONFIRMED** — deferred to P82 (own sprint, report 2's own sequence) | journal_service: 0 refs |
| R2 | F-05 CI no live e2e | **CONFIRMED** — deferred to P83 | ci.yml |
| R2 | F-07 RLS trust boundary wording | **CONFIRMED-AS-REGISTERED** — the P67 note already registers it; the README differentiator row is reworded in T5 (the engineering change — membership-cache invalidation — is a real change deferred to P85) | P67 note |
| R2 | F-08 WCAG AAA badge / security-100% / Beta | **CONFIRMED** — badge corrected to AA + the claim scoped in T5 | globals.css:13 vs README badge |
| R2 | F-09 "zero JWT exposure" wording | **CONFIRMED-AS-WORDING** — PAD rule reworded in T5 (the implementation is the documented design: no persistent storage; refresh never handled by JS) | PAD |
| R2 | F-10 OVERDUE unreachable | **CONFIRMED** — the beat-seeding script (T2) seeds the overdue sweep as one of its three rows | model:34 |
| R2 | F-11 Quick Start fails fresh | **CONFIRMED** — Quick Start rewritten in T5 to the §3/§4 sequence + the runbook pointer | README:1363-1366 |
| R2 | F-12 BCRS no UI affordance | **CONFIRMED (backend-complete only)** — deferred to P86 (a UI feature, not a truth fix; the README wording is scoped in T5 to "API-side") | invoice-form.tsx: 0 refs |
| R2 | F-13 repo hygiene | **CONFIRMED-AS-OBSERVED** — the archive/LFS/submodule decisions are the operator's; recorded, not executed (out of scope for a remediation sprint; the screenshots/skills are the repo's documented convention) | tree |
| R2 | F-14 stale roadmap items | **CONFIRMED** — the two roadmap lines ticked in T5 | README roadmap |
| R1 M-05 / R2 (narrative overload) | sprint history dominates onboarding | **PARTIALLY-ACCEPTED** — the standing pattern (README status table + AGENTS Current Status) IS the repo's convention and its consumers (agents) navigate it by design; the deep history already lives in worklog.md + docs/session_*.md. No restructure this sprint (it would touch every doc the truth gate will pin next sprint); the top-of-file status blocks stay current and short | — |

## 5. The gate (post-change, the full matrix)

pytest **(1286 + the new T1-T4 tests)P/0F/0S × 2** · vitest **795/795 × 2** (inertness — zero web source change) · tsc 0 · eslint 0 · ruff 0 on the touched files · the mypy ratchet (hold-or-shrink) · `build:server` green + the prod-CSP smoke 5/5 · **e2e:full 53/53 + the deterministic RESET OK** · the CI shape 15P/38S · rls_smoke 13/13 · **mobile-nav 17/17 + the translate probe PASS (the EIGHTEENTH consecutive sprint — NO TailwindCSS v4 bug, re-proven POST-change)** · the p47/p48/p53/p54/p55/p58/p62/p63/p72f3 probes PASS · 8 screenshots (600-607) DOM-truth asserted + pixel-verified · the `.env.example` zero-drift sweep (the P81 entry) · npm audit 0 + pip-audit 0 · **the after-push CI verification**.

## 6. The deliverables

This plan · the P81 report (with the audit-report verification register as its annex) · the session-182 log · the worklog entry · the adapter rewrite + the lifecycle/scheduling fixes + the TenantModel fix + the two model alignments + the beat-seeding script (all TDD RED-first) · the schema column addition (SQL-first, both DBs) · the docs batch (README badge/status/Quick Start/backend-README corrections + the API guide P81 addendum + DEPLOYMENT §6 note + the corpus headers + `.env.example`) · the posters (ds1 + qw4) aligned to P81 · the screenshots (600-607) + the capture/verify scripts · the commit + the SSH-wrapper push + the after-push CI verification.
