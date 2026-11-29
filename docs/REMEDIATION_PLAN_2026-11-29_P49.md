# LedgerSG — Remediation Plan (P49 Sprint: The Fresh-Host Substrate Truth — The Bootstrap's Silent Filter-Param Break + The E2E Helper's Contact-Consistency Gap)

**Date:** 2026-11-29 (session 101)
**Base commit:** `986f6788` (main — post-P48 + the session-99/100 logs)
**Method for execution:** TDD at the execution level — the RED state is the executed fresh-host failure set reproduced on the base tree this session (e2e:full **45/48** with the exact 400 named by the failure output); the GREEN is the cold-start path re-walked end to end (the wiped dev DB → the schema reload → the FIXED bootstrap → the asserted substrate → e2e:full **48/48** first-run). `skills/` excluded from all checks/tests/compilation; **zero production source files in the diff** (the backend services and the web `src/` tree are untouched — the fixes are the substrate tooling, the e2e helper, and the docs); no schema changes (v1.2.2 carries forward); **no new spec files** (the 3 existing p11 specs are the standing gates — they flip 45/48 → 48/48 on the cold-start path).

---

## 0. The detailed TODO list (the execution checklist)

- [ ] T1 — the bootstrap's 4 `?document_type=` sites → `?type=` (the API contract; `scripts/bootstrap_demo_substrate_session40.sh` lines 87, 105, 112, 143)
- [ ] T2 — the loud CN creation (the P25 loud-failure precedent: capture the response, exit 1 on failure — no more `> /dev/null || true` on the CN POST/approve)
- [ ] T3 — the p11 helper's contact derivation (`apps/web/e2e/p11.spec.ts`: `DocumentRow.contact_id` + the CN creation uses the original invoice's own contact)
- [ ] T4 — the substrate re-verification gate: wipe `ledgersg_dev` → reload the schema → the FIXED bootstrap → assert through the API that an APPROVED `SALES_CREDIT_NOTE` exists (via `?type=`)
- [ ] T5 — the GREEN gate: `npm run test:e2e:full` **48/48 first-run** on the re-bootstrapped substrate (the 3 p11 specs flip red→green)
- [ ] T6 — the full matrix re-run on the remediated tree: backend 1199P/0F/5S · vitest 779/779 · tsc 0 · eslint 0E/0W · rls_smoke 13/13 · mobile-nav 17/17 (the sixty-seventh settlement) + the `translate` probe · the P46/P47/P48 probes · build:server + prod-CSP 5/5 · ruff 148/73 exact · lint-mechanical 0 · npm audit 0 · the coverage ratchet
- [ ] T7 — 8 DOM-verified + pixel-verified screenshots (344-351, the session-98 capture conventions)
- [ ] T8 — the `.env.example` zero-drift sweep re-run (both templates)
- [ ] T9 — the docs truth pass: README (the fresh-DB claim correction + the P49 milestone + the e2e row), CLAUDE 2.49.0 → 2.50.0, AGENTS (header truths + the P49 lesson), SKILL 2.35.0 → 2.36.0, PAD 3.38.0 → 3.39.0, DEPLOYMENT (§9 counts 779/92 + §11 the substrate assertion one-liner + the P49 revision note), the API guide validated (NO bump — no contract change), ci.yml, the worklog, the session-101 log, this plan's report
- [ ] T10 — the three commits (the code, the screenshots, the docs) + the push via the SSH wrapper + the post-push raw logs (session-102/103)

---

## 1. The audit (Mode C) — the findings

### High

**TOOLING-P49-M1 — the bootstrap script's documents queries use a filter param the API does not read: `?document_type=` where the contract is `?type=` (4 sites) — silently ignored, so the demo substrate's APPROVED credit note NEVER lands on a fresh host, and the p11 e2e trio fails (45/48).**

- **The sites:** `scripts/bootstrap_demo_substrate_session40.sh` — line 87 (step 4a's APPROVED-invoice reuse query), line 105 (step 4b's `CN_COUNT` guard), line 112 (step 4b's DRAFT-CN lookup), line 143 (the fodder loop's `approved_count`).
- **The contract:** the view reads `request.query_params.get("type")` (`apps/backend/apps/invoicing/views.py:189`); the API guide documents `GET …/invoicing/documents/?type=SALES_INVOICE&search=…` (API_CLI_Usage_Guide.md line 351); the web client and every other e2e spec use `?type=` (`quotes-client.tsx:15`, `invoices.spec.ts:217/278/398`, `credit-notes.spec.ts:78/108/373`). The whole-tree sweep found **zero other `document_type=` users** — the bootstrap script is the single outlier.
- **The execution evidence (this session, fresh host, base tree `986f6788`):**
  1. After the bootstrap printed "step 4b — credit note OK", the demo org carried **13 documents and ZERO credit notes** — the `CN_COUNT` guard (`len(results)`) counted ALL 13 documents (the type filter ignored) ≠ 0, so the CN-creation block was skipped entirely, its success echo masking the skip.
  2. The param comparison, live: `?document_type=SALES_CREDIT_NOTE` → count **13** (ignored); `?type=SALES_CREDIT_NOTE` → count **0** (the contract).
  3. The re-run hazard, live: `?document_type=SALES_INVOICE&status=APPROVED` returns **QT-00001 — a SALES_QUOTE** — as `results[0]` (the list orders by `-issue_date, -document_number`; the quote is the newest APPROVED row) — the step-4a reuse query can hand a non-invoice to the CN's `related_document_id` (the contact/cap mismatch class).
- **The consequence chain (all executed):** no APPROVED CN in the substrate → p11's `postedCn` predicate never matches → the CN-creation branch runs → **M2's 400** → the p11 trio (F5 boxes, contacts round-trip, dashboard GST) fails → **e2e:full 45/48** — the documented baseline "48/48 first-run green" (AGENTS header, DEPLOYMENT §7/§11, README line 648 "re-proven on the first run of a fresh DB") is **NOT reproducible from a cold start**. The accumulated substrate (the INFO-46-2 register) masked this for 25+ sessions: the P48 host's CN-00001 was APPROVED (the session-97 log's "Demo substrate intact (CN-00001→INV-00001, 67 invoices)"), so the p11 CN-creation branch never ran there.
- **The reachability:** every fresh host following DEPLOYMENT §2→§11 (the documented path) + `npm run test:e2e:full`.

### Medium

**E2E-P49-M2 — the p11 `ensureDemoActivity` helper pairs a REUSED posted invoice with an arbitrary contact for the credit-note creation: the backend's same-contact rule (P14/H-4) 400s whenever the first qualifying posted invoice belongs to another spec's contact.**

- **The mechanics:** `apps/web/e2e/p11.spec.ts` resolves `contactId = contacts.results[0]?.id` (the contact-edit round-trip's PATCH target — an arbitrary choice the list's ordering makes) and uses it as the `contact_id` for EVERY document the helper creates — including the CN whose `related_document_id` is `postedInv`, found by predicate (ANY APPROVED/PAID invoice with `total_incl − amount_paid ≥ 272.50`). On a real substrate that predicate selects the credit-notes spec's INV-00014 (1090.00, contact E2E-P45-ORIGINAL), while `contacts.results[0]` is the bootstrap's Demo Trading contact — the backend rejects the pair. Executed: `400 {"error":{"code":"validation_error","message":"The credit note contact must match the original invoice's contact."}}`.
- **The self-sufficiency gap:** the helper's own contract is "reuse what exists, create what's missing" — but the reuse path never derived the CN's contact from the original invoice. The P40 (the find-or-create DRAFT CN) and P47 (the search-based first-non-void-row lookup) e2e self-sufficiency precedents are exactly this class: a helper that depends on substrate ordering it does not control.
- **The fix:** `DocumentRow` gains `contact_id` (the list serializer already returns it — verified live); the CN creation passes the original invoice's own contact (`postedInv?.contact_id ?? contactId` — the create-invoice branch falls back to `contactId`, which IS the created invoice's contact by construction).

### The standing DOC-P49-L pattern

**DOC-P49-L1 — the docs truths roll forward with the sprint, and the fresh-host claims are corrected:** README (line 648's "48/48 … re-proven on the first run of a fresh DB" — execution-disproven on the base tree this session; corrected to the P49 truth with the fixed-bootstrap precondition, plus the P49 milestone section and the e2e row), CLAUDE 2.49.0 → 2.50.0, AGENTS (the header truths + the P49 lesson: a filter param nobody validates is a silent contract break — the tooling must speak the API's documented param names, and only a cold-start re-walk proves a fresh-host contract), SKILL 2.35.0 → 2.36.0, PAD 3.38.0 → 3.39.0, DEPLOYMENT (§9's frontend-gate block: the stale "771 vitest tests (91 files)" → **779/92**; §11 gains the substrate verification one-liner — the exact checkable gap that let M1 hide; the P49 revision note), the worklog + the session-101 log. **The API guide stays v3.16.0** — no API contract changes in this sprint (the diff touches tooling + e2e infra only); the guide's `?type=` documentation was CORRECT all along (the bootstrap was the outlier); its payment/report contracts were re-validated live this session through the P46/P47/P48 probes.

## 2. The standing verdicts (re-settled this session, base tree)

- **Mobile nav: working as expected, NO TailwindCSS v4 bug** — `mobile-nav-audit.js` **17/17** (the sixty-sixth settlement) + the `translate` probe PASS; the trap-4 site statically clean (the nav's `space-y-1` children carry no explicit margins — `shell.tsx:315`); the palette pins in place (`globals.css` `@theme` hex values — traps 1/2/5); the `nextjs16-tailwind4`/`tailwind-patterns` skills consulted; `docs/Tailwind-V4-Validation-Report.md` re-read.
- **Vitest + Playwright suites: in place and current** — `apps/web/vitest.config.ts` (the per-glob coverage ratchet at the measured floors) + `apps/web/playwright.config.ts` (the serial live contract encoded in the config) driving **779 unit specs (92 files) + 48 e2e specs**, all green through the configs this session; the coverage ratchet green (`npm run test:coverage` exit 0). No config changes required.
- **The `.env.example` sweep: zero drift both templates** — every backend var read (17/17 with readers; the sweep re-run this session); the web's 2 LIVE vars both read.
- **The recent-changes audit (the P48 commit `18a6e818`)** — the posting-basis surfaces re-read in source + re-verified live: the P48 posting-basis probe PASS (AR −20.00 exactly once), the P47 AR-reconciliation probe PASS (the netting contracts unchanged), the P46 marker-reuse probe PASS; the money truths internally consistent (TB balanced 3,111.28; BS balanced; aged AR 2,790.40 = the dashboard's outstanding). The full-surface walk shows only the documented INFO-45-1 class.

## 3. The execution plan (phases)

### Phase 1 — RED (executed and preserved on the base tree)

The evidence set (all executed this session on the fresh host, base tree `986f6788`):
1. `npm run test:e2e:full` on the fresh substrate: **45/48** — the p11 trio fails at `ensureDemoActivity`'s `created.ok()` (the failure outputs name the CN-creation 400).
2. The substrate inspection: 13 documents, ZERO credit notes after the bootstrap "completed" (the `CN_COUNT` guard counted all documents).
3. The param comparison, live: `?document_type=SALES_CREDIT_NOTE` → 13; `?type=SALES_CREDIT_NOTE` → 0.
4. The exact 400 reproduction: the CN POST with `contacts.results[0]` against INV-00014 (the P45 marker invoice) → "The credit note contact must match the original invoice's contact."

### Phase 2 — GREEN (the implementation)

| Task | Fix | Verification |
|---|---|---|
| T1 | **The bootstrap's filter params (M1):** the 4 `?document_type=` sites → `?type=` (the documented contract). | T4's asserted substrate (the CN_COUNT guard counts credit notes; the CN lands + approves on the fresh host). |
| T2 | **The loud CN creation (M1 hardening — the P25 precedent):** the CN POST's `> /dev/null \|\| true` mask → capture the response body and exit 1 on failure (the same loud-failure convention the P25 fix gave the invoice creation in this same script); the approve call's failure made loud the same way. | A failed CN creation prints the backend's rejection and stops the script (no more masked skips). |
| T3 | **The p11 helper's contact derivation (M2):** `DocumentRow` gains `contact_id`; the CN creation uses the original invoice's own contact (`postedInv?.contact_id ?? contactId`). | T5's GREEN run (the helper succeeds whether it reuses or creates). |
| T4 | **The substrate re-verification gate:** wipe `ledgersg_dev` → reload the v1.2.2 schema → the FIXED bootstrap → assert through the API: an APPROVED `SALES_CREDIT_NOTE` exists (the `?type=` query), the step-4b echo carries the CN id. | The asserted substrate (the exact DEPLOYMENT §11 check this sprint adds). |

### Phase 3 — the full gate matrix (the cold-start path re-walked)

1. The complete §2→§11 cold-start on the wiped dev DB: PG (already live) → the schema reload → the stack restart on the clean DB → the FIXED bootstrap → the substrate assertion → **`npm run test:e2e:full` 48/48 first-run** (the GREEN gate — the 3 p11 specs flip red→green; the strongest possible proof of the updated DEPLOYMENT.md).
2. The full matrix on the remediated tree: backend **1199P/0F/5S** (unchanged — zero backend files in the diff) · vitest **779/779 (92 files)** · `tsc` 0 · whole-tree eslint **0E/0W** · `rls_smoke` **13/13 as `ledgersg_app`** · `mobile-nav-audit.js` **17/17** (the sixty-seventh settlement) · the `translate` probe PASS · the P46 marker-reuse probe re-PASS · the P47 AR-reconciliation probe re-PASS · the P48 posting-basis probe re-PASS · `build:server` green + `prod-csp-smoke.js` **5/5** · `make lint-mechanical` exit 0 · the production ruff count **148** / tests **73** exact · `npm audit` 0 · the coverage ratchet green.
3. Screenshots: 8 DOM-verified + pixel-verified captures (`docs/screenshots/344-351_*_session101.png`, md5-unique, the session-95/98 capture conventions): the P49 surfaces (the credit-notes list carrying the bootstrap's APPROVED CN — the substrate row this sprint restores; the documents list filtered by type — the contract the bootstrap now speaks) plus the standing set (the dashboard, the aged AR, the trial balance, the banking payments, the invoices list, the mobile nav open).
4. The `.env.example` truth sweep re-run (the P49 surfaces read no environment variable; zero drift expected).

### Phase 4 — the docs truth pass

| Doc | Update |
|---|---|
| README.md | the P49 milestone section; the e2e row's fresh-DB claim corrected (the fixed-bootstrap precondition); the test-arithmetic rows (no count changes — zero new specs) |
| CLAUDE.md | version 2.49.0 → 2.50.0, the status block, the P49 milestone |
| AGENTS.md | the header gate row (the P49 fresh-host truth), the P49 lesson (the substrate-contract lesson: tooling must speak the API's documented param names; a success echo is not a success proof — assert the state; only a cold-start re-walk proves a fresh-host contract) |
| ledgersg_SKILL.md | the quick-ref numbers, version 2.35.0 → 2.36.0 |
| Project_Architecture_Document.md | version 3.38.0 → 3.39.0, the testing-infrastructure note (the substrate contract) |
| docs/DEPLOYMENT.md | §9's frontend-gate counts (771/91 → **779/92**); §11 the substrate verification one-liner (the checkable fresh-host assertion); the P49 revision note (the cold-start re-walk) |
| API_CLI_Usage_Guide.md | **validated, no version bump** — no API contract changes; the `?type=` filter documentation confirmed correct (validated live); the payment/report contracts re-verified through the probes |
| worklog.md | the session-101 entry (prepended) |
| docs/session_101.md | the polished session log |
| .github/workflows/ci.yml | the header counts (if stale) |

## 4. Deferred register (updated, carried forward)

**Fixed this sprint (removed from the register):** the bootstrap's filter-param break (TOOLING-P49-M1); the p11 helper's contact-consistency gap (E2E-P49-M2); DEPLOYMENT §9's stale counts + README's fresh-DB claim (DOC-P49-L1).

**Registered this sprint (documented residuals, not shipped):**
- **INFO-49-1:** the bootstrap's step-4a invoice-reuse query picks the NEWEST APPROVED invoice (the list orders by `-issue_date, -document_number`) — in a pathological re-run (all CNs deleted while invoices accumulated) the reused original may lack cap headroom for the 218.00 CN; the T2 loud failure surfaces the 400 instead of masking it. A cap-aware reuse predicate is the registered refinement, not shipped.
- The INFO-46-2 substrate-drift register carries forward (the fresh-host reproducibility dimension is now closed — the cold-start path is proven; the accumulated-substrate reset question stays open).

**Still deferred (with rationale, unchanged unless noted):** INFO-48-1 (the persisted-recognition-state question); INFO-48-2 (the currency-allocation model); INFO-47-1 (the legacy unallocated residual); INFO-46-2/46-3 (the accumulated substrate; the marker-probe detail-scan cost); INFO-45-1 (the cold-reload 401 console-noise class — observed again this session in the full walk); the loading-window submit race (the P44 register); the quote-email product decision (the P39 register); the ruff semantic batch — **148 production findings** (the mypy-gate conversation stays the registered precondition); the tests/-tree residual — **73** (E501×73); the `unit_code` modeling gap; the Invoice-path BillingReference declaration; BR-CO-11/12/18; the Storecove adapter's outbound call; the `/accounts/search/` limit-contract migration; the capped-default flip; the audit-log INSERT policy (DDL); BE-L3/BE-L4 locking; the CSV errors[] strings; dead-letter design; UEN checksum; the NULL-context SELECT tradeoff; H-05b models; PaymentsTab prefill; the TanStack incompatibility; the membership-cache window; the P20-era FE-M2/M3 designs; CI hardening (the mypy gate); the version-story reconciliation — the P21–P48 deferred registers carry forward unchanged.

## 5. Acceptance criteria

- The RED evidence preserved (the 4-item set above, executed on the base tree — the failure outputs name the defect).
- The GREEN: the cold-start path re-walked — the wiped dev DB + the schema reload + the FIXED bootstrap → the substrate assertion (an APPROVED CN exists, queried by `?type=`) → **`npm run test:e2e:full` 48/48 first-run** on the re-bootstrapped substrate.
- The full matrix green on the remediated tree (every Phase-3 gate, counts exact: 1199P · 779/779 · ruff 148/73 · 17/17 · 13/13 · 5/5).
- **Zero production source files in the diff** (the backend `.py` and the web `src/` trees untouched); `skills/` untouched by all checks; `git status` shows only the intended files.
- The docs pass complete (every Phase-4 row); the plan + the report under `docs/` in the `REMEDIATION_*_P49` convention; the session-101 log; the worklog entry; 8 pixel-verified screenshots (344-351); the `.env.example` sweep documented (zero drift); the API guide validation recorded (no bump).
- The push: three commits (the code, the screenshots, the docs) to `main` via the SSH wrapper, then the post-push raw logs (session-102/103).

## 6. Open decisions (resolved with judgment)

- **Zero new spec files.** The 3 existing p11 specs ARE the P49 gates — they fail on the base tree for exactly the right reason (the substrate contract + the helper's contact gap) and flip green through the cold-start re-walk. Inventing new spec files to "have gates" when the standing suite already gates the exact contract would be coverage theater; the e2e trio is the honest gate, and the substrate assertion (T4 + DEPLOYMENT §11) makes the contract checkable on every future fresh host.
- **The dev-DB wipe mid-sprint.** Safe: the pytest suite targets `test_ledgersg_dev` (untouched); the probes re-create their own data; this `ledgersg_dev` was bootstrapped 40 minutes ago (no accumulated history worth preserving — the INFO-46-2 question is orthogonal). And it is the STRONGEST proof available: the exact §2→§11 path a fresh host walks, re-verified against the updated guide.
- **The loud-failure hardening rides along (T2).** The P25 precedent is the same silent-mask class in the same script; without it the fixed script can still fail silently on pathological paths (the cap-mismatch class). Loud beats silent for a substrate tool whose whole job is "the data exists after this runs."
- **No API guide version bump.** No API contract changes (the diff touches tooling + e2e infra); the guide's `?type=` documentation was CORRECT (the bootstrap was the outlier — validated live both ways); the P46/P47/P48 probes re-validated the guide's payment/report contracts this session. A bump would misdocument a contract change that did not happen.
- **The mobile-nav verdict needs no code change.** 17/17 + the translate probe PASS + the static trap-site check — the standing fix (the session-9 CTA class-form fix) holds; nothing to remediate.
- **The vitest/playwright configs need no change.** Verified in place, current, and driving the full suites green (the standing P47/P48 verdict re-settled with this session's evidence: 779 specs + 48 e2e through the configs, the coverage ratchet green).
