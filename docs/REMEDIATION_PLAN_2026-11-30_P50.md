# LedgerSG — Remediation Plan (P50 Sprint: The Substrate-Contract Completion — The Bootstrap's Guards Speak the Contract on Every Re-Run State)

**Date:** 2026-11-30 (session 104)
**Base commit:** `be8d581e` (main — post-P49 + the session-102/103 logs)
**Method for execution:** TDD at the execution level — the RED state is the executed scratch-org scenario set reproduced on the base tree this session (`scripts/p50-probe-substrate-contract.js`: **3 of 3 scenarios broken**, each failing for a distinct, named reason — the silent mask, the cap 400, the same-contact 400); the GREEN is the same probe green on the remediated script + the cold-start path re-walked end to end (the wiped dev DB → the schema reload → the FIXED bootstrap → the §11 substrate assertion → `e2e:full` 48/48 first-run). `skills/` excluded from all checks/tests/compilation; **zero production source files in the diff** (the backend services and the web `src/` tree are untouched — the changes are the substrate tooling, the probe, and the docs); no schema changes (v1.2.2 carries forward); **no new spec files** (the probe is the standing gate; the 48 e2e specs are the end-to-end gate).

---

## 0. The detailed TODO list (the execution checklist)

- [ ] T1 — the step-4b guard speaks the contract (M1): `CN_COUNT` counts **APPROVED** credit notes (`?type=SALES_CREDIT_NOTE&status=APPROVED` — the exact DEPLOYMENT §11 assertion), a non-numeric/empty count exits 1 (the jsonget `|| true` mask closed), and the reuse echo prints the APPROVED count.
- [ ] T2 — the cap-aware invoice pick (M2 — the registered INFO-49-1, closed): step 4a picks the first APPROVED invoice with real headroom — `total_incl − Σ(non-VOID credit-note total_incl against it) ≥ 218.00` (the backend's P14/H-4 cumulative-cap formula, `document_service.py:821-853`) — computed from two list queries (`?type=SALES_INVOICE&status=APPROVED&limit=100` + `?type=SALES_CREDIT_NOTE&limit=200`; the rows carry `total_incl`/`related_document_id`/`contact_id` — verified live; MAX_PAGE_LIMIT=1000), falling back to the existing fresh-invoice creation when none qualifies.
- [ ] T3 — the CN's contact derives from the picked invoice (M3 — the E2E-P49-M2 precedent mirrored in the script): the picked row's own `contact_id` rides the CN creation (`postedInv`'s contact, never `contacts.results[0]`).
- [ ] T4 — the loud-failure completion (M4): the remaining masked calls (`> /dev/null || true`) go loud per the P25/P49 convention — the invoice approve (the substrate contract is an APPROVED invoice), the contact profile PATCH (the P11 prefill contract), the fodder create/approve, and the F5 compute (capture the response, exit 1 on failure). **The hardening's first executed run caught two latent defects the masks had hidden (M5 + M6 below) — both fixed in the same sprint.**
- [ ] T4b — the contact profile PATCH payload's Peppol ID fixed (M5): `019234:Demo Trading Pte Ltd` → `0195:519234567K` (the documented 0195 scheme:identifier form; the validator accepts schemes 0195/0088/0060/9901).
- [ ] T4c — the F5 return-creation id extraction fixed (M6): the creation response is the LIST envelope `{message, count, results[]}` — the id rides `results[0].get("id")`, never `d.get("id")`.
- [ ] T5 — the probe GREEN: `node scripts/p50-probe-substrate-contract.js` 3/3 PASS on the remediated script (S1 the VOID-CN recovery, S2 the cap-aware pick, S3 the contact derivation).
- [ ] T6 — the cold-start re-walk (the GREEN gate): wipe `ledgersg_dev` → reload the v1.2.2 schema → restart the backends → the FIXED bootstrap → the §11 substrate assertion (an APPROVED `SALES_CREDIT_NOTE` exists, queried by `?type=` + `status=APPROVED`) → `npm run test:e2e:full` **48/48 first-run**.
- [ ] T7 — the full matrix re-run on the remediated tree: backend 1199P/0F/5S · vitest 779/779 · tsc 0 · eslint 0E/0W · rls_smoke 13/13 · mobile-nav 17/17 (the sixty-ninth settlement) + the `translate` probe · the P46/P47/P48 probes · build:server + prod-CSP 5/5 · ruff 148/73 exact · lint-mechanical 0 · npm audit 0 · the coverage ratchet.
- [ ] T8 — 8 DOM-verified + pixel-verified screenshots (352-359, the session-101 capture conventions).
- [ ] T9 — the `.env.example` zero-drift sweep re-run (both templates — executed this session on the base tree: 17/17 backend vars read [the 2 framework-read exceptions verified], the web's 2 LIVE vars read; the P50 surfaces read no new variable).
- [ ] T10 — the docs truth pass: README (the §Test-Suites code blocks' stale counts corrected: 1034→1199, 698→779, 29→37, 43→48 + the P50 milestone + the Overall row P0–P50), CLAUDE 2.50.0 → 2.51.0, AGENTS (the header truths + the stale E2E bullet at ~line 268 corrected [46/35/46P → 48/37/48P] + the line-5 date label + the P50 lesson), SKILL 2.36.0 → 2.37.0 (the §4 post-P48 label), PAD 3.39.0 → 3.40.0 (the Developer Handbook's stale expected outputs 647/398 → 1199/779-92-files + the Key Metrics heading + the 29-vs-30 relations wording), DEPLOYMENT (§9/§11 the guard-contract note), the API guide validated (NO bump — no contract change), ci.yml check, the worklog, the session-104 log, this plan's report.
- [ ] T11 — the three commits (the code, the screenshots, the docs) + the push via the SSH wrapper (the `--remote git@github.com:nordeim/ledgersg.git` override — the wrapper defaults to ely-beauty) + the post-push raw logs (session-105/106).

---

## 1. The audit (Mode C) — the findings

### High

**TOOLING-P50-M1 — the step-4b `CN_COUNT` guard counts ANY credit note while the substrate contract is "an APPROVED credit note exists": a substrate carrying only VOID (or DRAFT) credit notes re-runs the script to a green "reused" echo while the contract is broken — the exact P49 mask class through a different predicate.**

- **The contract:** DEPLOYMENT §9's step-4 purpose is "one invoice and one credit note, both APPROVED (journal posted)"; §11's P49 assertion queries `?type=SALES_CREDIT_NOTE&status=APPROVED` and exits non-zero when empty; the p11 helper's `postedCn` predicate requires APPROVED-or-PAID. The guard, however, counts `?type=SALES_CREDIT_NOTE` with **no status filter** — a VOID row satisfies it.
- **The execution evidence (this session, base tree `be8d581e`, scratch org S1):** an org with one APPROVED 1090.00 invoice and one credit note VOIDed (the `POST …/void/` with a reason — the recovery state a voided substrate CN or an interrupted create-approve window leaves) → the script exits **0** echoing `[substrate] step 4b — credit note OK (reused: 1 existing)` → the §11 assertion query returns **0 APPROVED credit notes**. The probe's S1 verdict: broken with a green echo — the definition of the P49 class ("a success echo is not a success proof").
- **The empty-count mask (same finding):** `jsonget`'s `2>/dev/null || true` turns a malformed/failed list response into an empty `CN_COUNT`, and `[ "$CN_COUNT" = "0" ]` treats empty ≠ 0 — the else-branch's "reused" echo again, on a response that never said anything. A non-numeric count must be loud.
- **The reachability:** every re-run over a substrate whose credit notes are all VOID/DRAFT — the documented recovery paths (a voided substrate CN; the create-approve window interrupted — the state S1 simulates exactly), and **every path M1's own fix newly reaches** (once the guard is fixed, DRAFT-CN states enter the creation branch — which is why M2 and M3 must land in the same sprint).

### Medium

**TOOLING-P50-M5 — the contact-profile PATCH payload's Peppol ID was never valid: the §9 step-3 "truthful profile" (gst_reg_number + peppol_id — the P11 edit-dialog prefill substrate) NEVER landed on any fresh host.** Caught by the M4 loud-failure hardening on its FIRST executed run: the payload's `"peppol_id":"019234:Demo Trading Pte Ltd"` fails the validator (`contact_service.py:_validate_peppol_id` — the schemes 0195/0088/0060/9901 only), so the PATCH 400'd on EVERY run since the payload was written, silently behind the `|| true` mask. The p11 contacts spec never noticed because it PATCHes its own valid values (`0195:T08LL1234A`) over the same contact. **Fixed:** `"0195:519234567K"` (the contact's own UEN in the documented scheme:identifier form).

**TOOLING-P50-M6 — the F5 return-creation id extraction read the wrong envelope shape: the §9 step-5 "compute an F5 return" never actually computed on any fresh host.** The creation response is the LIST envelope `{message, count, results[]}` — the pre-P50 `RETURN_ID=$(jsonget ... 'd.get("id","")')` was ALWAYS empty, so the compute call never ran and the substrate's F5 return stayed DRAFT forever (no spec depended on it, so nothing failed — the §9 step-5 claim was silently false). **Fixed:** the id rides `(d.get("results") or [{}])[0].get("id")`, and the compute now asserts its COMPUTED status (M4).

**TOOLING-P50-M2 — the step-4a invoice reuse is cap-unaware: it hands the NEWEST APPROVED invoice to the credit note regardless of the P14/H-4 cumulative-cap headroom, failing loudly on substrates where an older invoice had the headroom (the registered INFO-49-1, now execution-proven).**

- **The formula (source-read, `document_service.py:821-853`):** the cap is `already_credited + this_total ≤ original.total_incl` where `already_credited` sums the **non-VOID** credit notes' `total_incl` against the original. The substrate CN's gross is 218.00 (200.00 + SR 9%).
- **The execution evidence (scratch org S2):** an org with OLD invoice 1000.00 (issue 2026-01-10) + NEW invoice 100.00 (issue 2026-01-20), both APPROVED, no credit notes → the script picks NEW (the list orders by `-issue_date, -document_number`) → the CN creation is rejected: **executed 400 "Cumulative credit (218.000000000000) exceeds the original invoice total (109.0000.)"** → exit 1 — the P49 loud failure firing on the wrong invoice while OLD carried 1090.00 of headroom. The registered pathological (INFO-49-1: "all CNs deleted while invoices accumulated") is the same class; S2 is the everyday shape of it (any small newest invoice — the banking spec's 80.00-class rows).
- **The fix:** the pick iterates the APPROVED-invoice list order and chooses the first row with `total_incl − Σ(non-VOID CN total_incl related to it) ≥ 218.00`, falling back to the existing fresh-invoice creation branch when none qualifies — the recovery is total (a substrate with no capable invoice gets one).

**TOOLING-P50-M3 — the CN creation passes `contacts.results[0]` as the contact regardless of which invoice was reused: the backend's P14/H-4 same-contact rule rejects the pair on any substrate whose picked invoice belongs to another contact — the exact gap P49 closed in the p11 helper (E2E-P49-M2), still present in the script.**

- **The execution evidence (scratch org S3):** contacts AAA Trading (created first — `contacts.results[0]`) + ZZZ Trading, one APPROVED 1000.00 invoice belonging to ZZZ, no credit notes → the script's CN creation (contact AAA, original ZZZ's invoice) is rejected: **executed 400 "The credit note contact must match the original invoice's contact."** — the byte-identical error the P49 session executed on the p11 helper.
- **The reachability:** any accumulated substrate whose newest APPROVED invoice is another spec's marker (the E2E-P45-ORIGINAL contact class) — precisely the state an INFO-46-2-style substrate drift produces, and precisely the state M1's guard fix routes INTO the creation branch.
- **The fix:** the picked row's own `contact_id` rides the CN creation (the list returns it — verified live this session); the create-fresh branch keeps the script's own contact by construction.

### Low

**TOOLING-P50-M4 — the loud-failure completion: four substrate-contract calls still mask their failures (`> /dev/null || true`)** — the invoice approve (line ~109; the substrate contract is an APPROVED invoice, and its silent failure hands the CN creation a DRAFT original), the contact profile PATCH (line ~63; the P11 edit-dialog prefill contract), the fodder create/approve pair (lines ~174-179; the P24 pagination + P7 void-stock contract — the count echo reveals a shortfall only after the loop exhausts), and the F5 compute (line ~192; §9 step 5's "compute an F5 return"). The P25 convention (the invoice creation) and the P49 convention (the CN creation/approve) cover every OTHER contract call in the script; these four are the remainder.

**DOC-P50-L1 — the docs truths: the standing drift the P41–P49 passes left in the historical code blocks and the roll-forward.** README §Test-Suites' code blocks (the backend "Expected output (post 2026-11-28 P31 remediation): **1034 passed**" → 1199; "Vitest unit suite (**698 tests**)" → 779; "(**29** backend-gated specs skip)" → 37; "all **43** tests" → 48 — the tables above them already carry the truth); PAD's Developer Handbook expected-output blocks ("**647 passed, 0 failed, 5 skipped**" → 1199; "**Tests: 398 passed (398)**" → 779 (92 files)) + the "Key Metrics (**P48**, 2026-11-29)" heading + the "29 Tables + 1 View" vs the schema table's "30" total row (a relations-count wording: 29 tables + 1 view = 30 relations — clarify, don't renumber); AGENTS.md's stale E2E bullet (~line 268: "46 specs (11 always-green + 35 backend-gated); live run 46P/0F/0S … the FIRST test:e2e:full = 43/43" → the P49 truth 48 (11+37) / 48P / 48/48) + the line-5 "(2026-11-27 — P24 remediated…)" date label; SKILL §4's "(2026-11-29, post-P48)" label. Plus the standard roll-forward: README's P50 milestone + the Overall row P0–P50, CLAUDE 2.50.0 → 2.51.0, AGENTS' header truths + the P50 lesson, SKILL 2.36.0 → 2.37.0, PAD 3.39.0 → 3.40.0, DEPLOYMENT's §9/§11 guard-contract note, the worklog + the session-104 log + this plan's report. **The API guide stays v3.16.0** — no API contract changes in this sprint (the diff touches the substrate script + the probe + docs only); the documents-list contract the script speaks (`?type=` + `?status=` + `?related_document_id=` + the `total_incl`/`contact_id` row fields) is documented and was re-validated live this session.

## 2. The standing verdicts (re-settled this session, base tree)

- **Mobile nav: working as expected, NO TailwindCSS v4 bug** — `mobile-nav-audit.js` **17/17** (the sixty-eighth settlement) + the `translate` probe PASS (7 mid-flight samples, `translate` in transitionProperty, Escape closes); the trap-4 site statically clean (the nav's `space-y-1` children carry no explicit margins); the `nextjs16-tailwind4`/`tailwind-patterns` skills consulted; `docs/Tailwind-V4-Validation-Report.md` re-read.
- **Vitest + Playwright suites: in place and current** — `apps/web/vitest.config.ts` (the per-glob coverage ratchet) + `apps/web/playwright.config.ts` (the serial live contract encoded in the config) driving **779 unit specs (92 files) + 48 e2e specs**, all green through the configs this session; the coverage ratchet green (`npm run test:coverage` exit 0). No config changes required.
- **The `.env.example` sweep: zero drift both templates** — every backend var read (17/17: the 15 decouple readers + `DJANGO_SETTINGS_MODULE` [manage.py/wsgi/asgi — the framework contract] + `CORS_ALLOWED_ORIGINS` [the multi-line `config(` call in base/production]); the web's 2 LIVE vars read (5 reader sites). The P50 surfaces read no environment variable.
- **The recent-changes audit (the P49 commit `1ac98278`)** — the bootstrap's 4 `?type=` sites + the loud CN creation re-read in source and re-verified live (the substrate CN-00001 APPROVED 218.00 survived the recycle; e2e:full 48/48 on the survived substrate); the p11 helper's contact derivation re-read (`postedInv?.contact_id ?? contactId` — the cap-aware `postedInv` predicate noted as a registered residual in the credited dimension, see §4); the P46/P47/P48 probes re-PASS; the baseline matrix exact on every gate (1199P · 779/779 · tsc 0 · eslint 0E/0W · ruff 148/73 · lint-mechanical 0 · audit 0 · rls 13/13 · CSP 5/5).

## 3. The execution plan (phases)

### Phase 1 — RED (executed and preserved on the base tree)

The evidence set (`scripts/p50-probe-substrate-contract.js`, all executed this session on scratch orgs — non-destructive to the demo substrate):
1. **S1** (the guard-contract mask): script exit 0, echo "credit note OK (reused: 1 existing)", **0 APPROVED credit notes** — the §11 assertion failing under a green echo.
2. **S2** (the cap-unaware pick): exit 1 — `400 "Cumulative credit (218.000000000000) exceeds the original invoice total (109.0000)"` — on the newest invoice while OLD carried 1090.00 of headroom.
3. **S3** (the contact gap): exit 1 — `400 "The credit note contact must match the original invoice's contact."` — the byte-identical P49/p11 error.

### Phase 2 — GREEN (the implementation)

| Task | Fix | Verification |
|---|---|---|
| T1 | **The guard speaks the contract (M1):** `CN_COUNT` ← `?type=SALES_CREDIT_NOTE&status=APPROVED`; a non-numeric count exits 1 with the raw response; the reuse echo carries the APPROVED count. | S1 flips: the creation branch runs on the VOID-only state and lands an APPROVED CN. |
| T2 | **The cap-aware pick (M2):** fetch the APPROVED invoices (`limit=100`) + all credit notes (`limit=200`); pick the first invoice with `total_incl − Σ(non-VOID CN total_incl against it) ≥ 218.00`; echo the pick; fall back to the fresh-invoice creation when none qualifies. | S2 flips: OLD is picked (NEW skipped at 109.00 < 218.00), the CN lands. |
| T3 | **The contact derivation (M3):** the CN creation's `contact_id` ← the picked row's own `contact_id`. | S3 flips: ZZZ's invoice + ZZZ's contact — the CN lands. |
| T4 | **The loud-failure completion (M4) + the two catches (M5/M6):** the invoice approve, the contact PATCH, the fodder create/approve, and the F5 compute capture their responses and exit 1 on failure (the P25/P49 convention; the approve success is asserted by status, not assumed). Executed catch 1 (M5): the PATCH payload's Peppol ID fixed to the valid 0195 scheme. Executed catch 2 (M6): the F5 creation id extraction fixed to the list envelope's `results[0]`. | The cold-start walk (T6) — every step's echo is a proven state, and the contact's DETAIL carries gst_reg_number + peppol_id; the F5 return carries status COMPUTED. |
| T5 | **The probe GREEN:** the same three scenarios re-run on the remediated script. | `node scripts/p50-probe-substrate-contract.js` → 3/3 PASS. |

### Phase 3 — the full gate matrix (the cold-start path re-walked)

1. The complete §2→§11 cold-start on the wiped dev DB: PG (already live) → the schema reload → the stack restart on the clean DB → the FIXED bootstrap → the §11 substrate assertion → **`npm run test:e2e:full` 48/48 first-run**.
2. The full matrix on the remediated tree: backend **1199P/0F/5S** (unchanged — zero backend files in the diff) · vitest **779/779 (92 files)** · `tsc` 0 · whole-tree eslint **0E/0W** · `rls_smoke` **13/13 as `ledgersg_app`** · `mobile-nav-audit.js` **17/17** (the sixty-ninth settlement) + the `translate` probe PASS · the P46 marker-reuse probe re-PASS · the P47 AR-reconciliation probe re-PASS · the P48 posting-basis probe re-PASS · `build:server` green + `prod-csp-smoke.js` **5/5** · `make lint-mechanical` exit 0 · the production ruff count **148** / tests **73** exact · `npm audit` 0 · the coverage ratchet green.
3. Screenshots: 8 DOM-verified + pixel-verified captures (`docs/screenshots/352-359_*_session104.png`, md5-unique, the session-101 capture conventions): the P50 feature surfaces (the credit-notes list carrying the recovered substrate CN — the row the guard-contract fix guarantees on every re-run state; the documents list filtered by type — the contract the guards now speak) plus the standing set (the dashboard, the aged AR, the trial balance, the banking payments, the invoices list, the mobile nav open).
4. The `.env.example` truth sweep re-run (executed on the base tree: zero drift; re-asserted on the remediated tree).

### Phase 4 — the docs truth pass

| Doc | Update |
|---|---|
| README.md | the §Test-Suites code blocks' stale counts corrected (1034→1199, 698→779, 29→37, 43→48); the P50 milestone section; the Overall row P0–P50 |
| CLAUDE.md | version 2.50.0 → 2.51.0, the status block, the P50 milestone |
| AGENTS.md | the header gate row (the P50 substrate-contract truth); the stale E2E bullet corrected; the line-5 date label; the P50 lesson (the guard-must-speak-the-contract lesson: a guard that counts a SUPERSET of the contract's predicate is a green echo over a broken state — the reuse branches of an idempotent tooling script are its recovery paths, and a recovery path is only proven by executing the state it recovers from) |
| ledgersg_SKILL.md | the quick-ref numbers, version 2.36.0 → 2.37.0, the §4 label |
| Project_Architecture_Document.md | version 3.39.0 → 3.40.0; the Developer Handbook's expected-output blocks (647→1199, 398→779/92); the Key Metrics heading; the 29-tables/30-relations wording |
| docs/DEPLOYMENT.md | §9/§11 the guard-contract note (the bootstrap's guards count APPROVED CNs / pick cap-aware / derive the CN contact — the one-command bootstrap is now recovery-complete) |
| API_CLI_Usage_Guide.md | **validated, no version bump** — no API contract changes; the documents-list row fields the pick consumes (`total_incl`, `contact_id`, `related_document_id`) re-validated live |
| worklog.md | the session-104 entry (prepended) |
| docs/session_104.md | the polished session log |
| .github/workflows/ci.yml | the header counts (if stale) |

## 4. Deferred register (updated, carried forward)

**Fixed this sprint (removed from the register):** the guard-contract mask (TOOLING-P50-M1); the cap-unaware invoice reuse (TOOLING-P50-M2 — closes the registered INFO-49-1); the CN's contact derivation in the script (TOOLING-P50-M3); the four remaining masked calls (TOOLING-P50-M4); the stale docs blocks (DOC-P50-L1).

**Registered this sprint (documented residuals, not shipped):**
- **INFO-50-1:** the p11 helper's `postedInv` predicate is cap-aware in the `amount_paid` dimension but not the credited dimension (`total_incl − amount_paid ≥ cnGross + 1` — an invoice already carrying non-VOID CNs totalling more than `total_incl − amount_paid − cnGross` would pass the predicate and 400 loudly at the make()). Not reachable on the standing substrate (every candidate carries full headroom); the failure is loud (the P49 posture). A credited-dimension predicate is the registered refinement.
- The INFO-46-2 substrate-drift register carries forward (the accumulated-substrate reset question stays open; the P50 fix makes every accumulated re-run RECOVERABLE, which the probe proves — the reset question is now orthogonal).

**Still deferred (with rationale, unchanged unless noted):** INFO-49-1 CLOSED this sprint; INFO-48-1 (the persisted-recognition-state question); INFO-48-2 (the currency-allocation model); INFO-47-1 (the legacy unallocated residual); INFO-46-2/46-3 (the accumulated substrate; the marker-probe detail-scan cost); INFO-45-1 (the cold-reload 401 console-noise class — observed again this session in the e2e run); the loading-window submit race (the P44 register); the quote-email product decision (the P39 register); the ruff semantic batch — **148 production findings** (the mypy-gate conversation stays the registered precondition); the tests/-tree residual — **73** (E501×73); the `unit_code` modeling gap; the Invoice-path BillingReference declaration; BR-CO-11/12/18; the Storecove adapter's outbound call; the `/accounts/search/` limit-contract migration; the capped-default flip; the audit-log INSERT policy (DDL); BE-L3/BE-L4 locking; the CSV errors[] strings; dead-letter design; UEN checksum; the NULL-context SELECT tradeoff; H-05b models; PaymentsTab prefill; the TanStack incompatibility; the membership-cache window; the P20-era FE-M2/M3 designs; CI hardening (the mypy gate); the version-story reconciliation — the P21–P49 deferred registers carry forward unchanged.

## 5. Acceptance criteria

- The RED evidence preserved (the 3-scenario probe output on the base tree — each failure names its defect: the green echo over 0 APPROVED CNs; the cumulative-cap 400 on the wrong invoice; the same-contact 400).
- The GREEN: the probe 3/3 PASS on the remediated script + the cold-start path re-walked (the wiped dev DB + the schema reload + the FIXED bootstrap → the §11 substrate assertion → **`e2e:full` 48/48 first-run**).
- The full matrix green on the remediated tree (every Phase-3 gate, counts exact: 1199P · 779/779 · ruff 148/73 · 17/17 · 13/13 · 5/5).
- **Zero production source files in the diff** (the backend `.py` and the web `src/` trees untouched); `skills/` untouched by all checks; `git status` shows only the intended files.
- The docs pass complete (every Phase-4 row); the plan + the report under `docs/` in the `REMEDIATION_*_P50` convention; the session-104 log; the worklog entry; 8 pixel-verified screenshots (352-359); the `.env.example` sweep documented (zero drift); the API guide validation recorded (no bump).
- The push: three commits (the code, the screenshots, the docs) to `main` via the SSH wrapper (the `--remote` override), then the post-push raw logs (session-105/106).

## 6. Open decisions (resolved with judgment)

- **The probe is a committed standing gate (a new file, not a spec file).** The three scenarios are the honest RED→GREEN gates for a tooling contract the e2e suite cannot express (the e2e suite runs on ONE substrate state; the probe builds each recovery state and runs the REAL script against it). "No new spec files" in the P49 sense (no vitest/playwright spec bloat) holds — the probe follows the p44-p48 probe convention exactly.
- **M1 makes M2+M3 mandatory in the same sprint.** Fixing the guard alone would ROUTE more states into the creation branch that then hits the cap and contact gaps — a half-fix that increases the failure surface. The three findings are one contract completion; shipping them together is the only coherent unit.
- **The pick keeps the script's bash idiom.** The cap-aware predicate is a small python block over two fetched lists (the script's `jsonget` pattern extended with an env-passing variant) — not a rewrite into another language, not a new dependency. The fallback (create a fresh 1000.00 invoice when nothing qualifies) preserves the fresh-host path byte-for-byte in behavior.
- **The dev-DB wipe mid-sprint.** Safe (the pytest suite targets `test_ledgersg_dev`, untouched; this `ledgersg_dev` substrate is bootstrapped data, not history — the same rationale as P49) and the STRONGEST proof: the exact §2→§11 path a fresh host walks, re-verified with the recovery-complete bootstrap.
- **No API guide version bump.** No API contract changes (the diff touches the substrate script + the probe + docs); the list contract the script speaks was documented and correct all along (the P49 finding) — the script was the outlier, and the P50 row fields it newly consumes were already documented (the P45 `related_document_id` filter, the row fields).
- **The mobile-nav verdict needs no code change.** 17/17 + the translate probe PASS + the static trap-site check — the standing fix holds (the sixty-eighth settlement this session, the sixty-ninth post-change).
- **The vitest/playwright configs need no change.** Verified in place, current, and driving the full suites green (779 specs + 48 e2e through the configs, the coverage ratchet green).
