# REMEDIATION PLAN — 2027-01-02 — P348

> **Wave:** P348 (session 701) — the self-audit and register-baseline wave
> **Baseline:** `main` @ `9966b2e8` (the owner's session_700 record) · schema rung **v1.2.109 holds** (no schema-file edit this wave — both FK fixes are MODEL-side truth alignment, the P347 doctrine) · CHANGELOG 3.168.0 → **3.169.0**
> **Consumes:** the P346/P347 product surfaces audited fresh (the "rigorous code audit of recent code changes" ask) + the P347 register's named "first to triage" row (MFAA-05) + the owner's five z-sandbox commits (`43599d29`→`0cc26c03`) re-validated against the post-P347 tree

## 0. Standing exclusions (the owner's standing instructions, unchanged)

- The dev/demo posture of the z_sandbox mirror is intentional; dev-status and demo-credential rows in audit reports are not remediated.
- The z-mirror rebuild is the owner's; this wave acts only on the mirror's observed behaviour. The mirror's web tier stopped completing browser logins late in this wave's standing loop (the API answers 200 via curl; Cloudflare-level throttling after the day's probe volume is the likely cause) — the wave's earlier same-day proofs stand; no action.
- The Django 6.1 upgrade is skipped. `skills/` is excluded from code checking, testing and compilation.
- The v1.2.110 rung family and the tax-owner / accounting-owner rulings stay REGISTERED.

## 1. What this wave set out to do

1. Audit the last two waves' own product changes with fresh eyes (the P346 surrogate comparator + serializer flags; the P347 six-FK parity fix, the reporter mask, the recovery scope, the web hints) — including a WHOLE-TREE FK-action sweep rather than the report's named-eight instance list.
2. Re-validate the P347 register rows at HEAD and build the missing baseline: the MFAA-05 triage (the P346 register's named "first to triage" — the renewable factor-less grace window).
3. Cross-check the owner's five z-sandbox commits (the up/down/verify wrapper family) against the post-P347 tree — the P347 count re-pin edited the OLD pinned docker surfaces; the owner's NEW files are covered by no corpus gate, so their expectations were checked by hand.
4. The standing validation loop: the three audit scripts against the mirror, the mobile navigation on the deployed app, the vitest coverage run (the P347 lesson: run it every wave), tsc/eslint.
5. Close what the audit found, TDD-first; re-pin the corpus; the documents; the commit + push.

## 2. The validation ledger

Every row was verified at HEAD `9966b2e8` before planning. "Verified" = executed or observed; "Reasoned" = read at source.

| Source | Row | Verdict at HEAD | Disposition |
|---|---|---|---|
| The whole-tree FK sweep (this wave's own probe, every first-party `many_to_one` FK vs the live `pg_constraint` base constraints) | **`AccountSubType.account_type`** declares `CASCADE` where the DDL declares bare `REFERENCES` (`coa.account_sub_type.account_type_id`, `database_schema.sql` — NO ACTION) — the 12-31_2 M-05 class, a site BOTH the report's named-eight AND the P347 gate missed | Verified live (the sweep) + at source | **FIXED test-first** (Wave B) |
| The sweep | **`BankTransaction.bank_account`** declares `CASCADE` where the DDL declares bare (`banking.bank_transaction.bank_account_id`) — the second missed site | Verified live + at source | **FIXED test-first** (Wave B) |
| The sweep | The P347 gate's action map reads `'r' → PROTECT` — **wrong**: PostgreSQL `confdeltype 'r'` is SQL `RESTRICT`, which maps to Django `RESTRICT`. Never exercised (none of the eight rows carries an `'r'`), so no wrong assertion ever executed — a latent bug in my own P347 gate | Verified at source (Django's `ForeignKey` docs + the constraint catalog) | **FIXED** (Wave B — the P348 gate carries the corrected map; the P347 file's map is corrected in step) |
| The sweep | `journal.line.entry_id` carries TWO constraints (the base `ON DELETE CASCADE` at `database_schema.sql:1220` + the composite `fk_line_entry_org`, bare) — the model's `CASCADE` MIRRORS the base; the P347 gate's "one action per column" assertion would have rejected this true mirror had the column been in its CASES | Verified live + at source | **FIXED by design** (Wave B — the P348 gate compares against the BASE single-column constraint, composites excluded) |
| The sweep | `Payment.contact` / `Payment.bank_account`: model `RESTRICT` vs DDL bare (NO ACTION) — both refuse the parent delete; the ORM refuses earlier with a typed error. NOT the M-05 class (no child writes are planned) | Verified live + at source | **BY DESIGN** — the stricter-ORM class, pinned by the P348 gate's allowance (DDL bare + model in {SET_NULL, PROTECT, RESTRICT}) |
| The sweep | `InvoiceDocument.contact` / `PaymentAllocation.document`: model `RESTRICT` vs DDL `ON DELETE RESTRICT` — true mirrors (the sweep's first pass mislabeled them through the buggy `'r'` map) | Verified at source | MIRRORS (pinned by the P348 gate) |
| The sweep | `Permission.content_type` + `PeriodicTask.interval/crontab/solar/clocked`: third-party models (django.contrib.auth, django_celery_beat) hard-coding `CASCADE` against the DDL's NO ACTION; no repo code path deletes those parents (grep clean) | Verified live + grep | **BY DESIGN** (framework-owned; the DDL's NO ACTION is the guard; the P348 gate excludes third-party apps) |
| The sweep | `AuditEventLog.org` carries NO FK by design (the P81 immutability doctrine — the trail survives the org) | Verified (the model's own comment) | **BY DESIGN** (the gate's documented exclusion) |
| P347's own report | The "label drift between the mirror's deployed build and HEAD" claim (dialog "Navigation" vs "Main navigation") | **WITHDRAWN** — the claim was an unverified inference: HEAD's dialog carries `aria-label="Navigation"` (`shell.tsx:319`) and the inner `<nav>` carries `"Main navigation"` (`:411`); no probe ever matched the deployed dialog by name (the mobile-nav probes use `[role="dialog"]` selectors). The local screenshot probe failed on `/main navigation/i` because the dialog's name is "Navigation" — fully explained by HEAD's source, no drift needed. The deployed dialog's actual name could not be re-verified this wave (the mirror's web tier stopped completing browser logins; the API answers 200 via curl) | Corrected (this row) |
| 2027-01-02_1 F-10 | "HTML 404s for /api/* routing misses" | **FIXED at HEAD** — `config/urls.py:215-273` carries the P209 JSON 404/500 fallback handlers for `/api/` (`handler404 = "config.urls.api_json_404"`); the report's row observed the mirror's older build | Disposition updated (fixed at HEAD; the mirror's build is the owner's) |
| 12-31_2 C-01b (the P347 reporter mask) | The broadened `hidden_settings` pattern (`REDIS|CELERY|…|LOCATION|_URL`) affects ONLY the settings frame — Django 6's POST cleansing rides `request.sensitive_post_parameters` decorators, not the filter's pattern (verified in `django/views/debug.py:202-215`) | Verified at source (the vendored Django) | Sound (the over-masking of harmless `*_URL` settings is the fail-closed direction; documented) |
| The P346/P347 product surfaces | The surrogate comparator, the serializer flags, the six P347 FK sites, the recovery scope, the web hints — re-audited deep; the tree's ORM delete sites (`peppol/tasks.py`, `coverage_service.py`, `document_service.py`, `payment_service.py`, `pdpa_service.py`) delete none of the DO_NOTHING parents | Reasoned (every site re-read) | Sound (no regression) |
| The owner's five z-sandbox commits | The up/down/verify wrapper family — the verify harness asserts the rung (v1.2.109), the census (informational), the §8a/class-K psql contract, the redis forwarder, the 10/10 sanity check; **NO test-count pins** — the P347 count re-pin (94→96 e2e etc.) staled nothing in the new family | Verified (every expectation read against the tree) | Consistent; **one gap**: nothing pins the verify env's `EXPECT_RUNG` to the schema header — the drift class the corpus gates close elsewhere is open here |
| The P347 register rows 10–14 | F-05 (mirror-side), GSTA-01/02/03/06/07, F-04/GSTA-04/05/08, MFAA-01/02/04–07, F-06…F-12, the v1.2.110 family, M-01b | Re-validated at HEAD (the cited code unchanged) | REGISTERED (unchanged; MFAA-05's baseline lands this wave) |
| MFAA-05 (the P346 register's "first to triage") | The 14-day `mfa_enrolment_deadline` grace window: `stamp_enrolment_windows` re-stamps PAST/NULL deadlines on every policy save (the documented rescue — the login refusal's own copy names it); the never-weaken rule (an ACTIVE window is never moved) is test-pinned (`test_mfa_policy_p157.py:514`); the past-window policy save is refused (`organisations.py:855-887` + `gate_seam_enrolment`) — so the audit's "renewable grace" requires TWO staggered factor-less listed managers alternating re-saves; within the window everything except the REQUIRE_FILING_MFA trio (filing, F7 amend, GST payment) stays reachable | Verified (every seam read; the P157 pins confirmed) | **TRIAGED — the baseline document lands this wave** (`docs/MFAA05_ENROLMENT_WINDOW_TRIAGE_P348.md`); the rescue-vs-lockout choice is the owner's ruling (three options with tradeoffs documented) |
| The standing loop | zero-filing **20/20 exit 0**; the browser probe **8/8** (9 events: the Cloudflare beacon + the expected post-logout 401s); the live API harness **46/1/47 exit 1** (the one failure the registered mirror-side F-05 row); the mobile nav **12/12, zero page errors** on the deployed app; vitest **195 files / 1565**, the coverage ratchet green at the P347 floors; tsc 0; eslint 0 | Verified (every run executed this wave) | The baseline holds |

## 3. Waves

### Wave A — the fresh audit (DONE, Verified)

§2's ledger. The headline: auditing P347's own fix found its class-completion gaps (two missed sites, the gate's latent map bug, the one-action-per-column design flaw) — plus one of my own P347 report claims withdrawn (the label-drift inference).

### Wave B — the FK-parity completion (TDD)

- **B1 — the whole-tree gate:** `tests/security/test_fk_action_tree_parity_p348.py` — walks EVERY first-party concrete model FK (`many_to_one`), reads the LIVE base single-column constraint's `confdeltype` (composites with `conkey` cardinality > 1 excluded — they are the additive RLS-parity family, never the model's declaration surface), and asserts: mirror (`model action == the mapped DDL action`) or the documented stricter-ORM allowance (DDL bare + model in {SET_NULL, PROTECT, RESTRICT}). Third-party apps (`auth`, `contenttypes`, `django_celery_beat`, …) and `AuditEventLog.org` (the P81 no-FK doctrine) are the documented exclusions. The corrected map: `'r' → RESTRICT`. RED at base on exactly the two missed sites.
- **B2 — the model fixes:** `AccountSubType.account_type` and `BankTransaction.bank_account` → `DO_NOTHING` (the P347 comment pattern, citing the DDL). GREEN after.
- **B3 — the P347 gate's map:** the eight-row file's `ACTION_TO_ON_DELETE` corrected in step (`'r' → RESTRICT`); its eight rows re-run green.
- **B4 — the z-sandbox verify-rung parity gate:** `tests/security/test_z_sandbox_verify_rung_parity_p348.py` — `docker/z-dev-sandbox-verify.env`'s `EXPECT_RUNG` must equal the schema header's version (born green; its red-day is the next rung landing without the docker env moving — the class the corpus gates close for the runner counts).

### Wave C — the MFAA-05 triage baseline (the register deliverable)

`docs/MFAA05_ENROLMENT_WINDOW_TRIAGE_P348.md` — the owner's decision document: the exact mechanics (the stamp, the never-weaken pin, the past-window save refusal), the staggered two-manager loop, the within-window blast radius, and three remediation options (anchor-the-stamp-to-NULL-only; require-a-factor-on-the-re-scuer; widen the step-up scope) with tradeoffs. No behavior change without the ruling.

### Wave D — the Docker families (statically re-validated, unchanged)

Both families hold their contracts (the backend family from P347; the owner's z-sandbox family from §2). No daemon in this sandbox to validate a change; nothing edited. `docker/z_sandbox_last_refresh_summary.md` carries the P348 row.

### Wave E — corpus re-pin + documents + delivery

The manifest to P348 / session_701 / the observed figures; the surfaces the gates name; CHANGELOG 3.169.0; the version cells; `docs/session_701.md`; `worklog.md`; the poster; the dev-sandbox skill addendum; a fresh screenshot set from the local stack (`docs/screenshots/*-p348*`); the commit on `main` + the push via the SSH wrapper; the completion email.

## 4. ToDo

| # | Item | Status |
|---|---|---|
| 1 | Wave A — the fresh audit (the P346/P347 surfaces, the whole-tree FK sweep, the z-sandbox cross-check, the standing loop) | DONE (§2) |
| 2 | Wave B1 — the whole-tree FK gate (RED on the two missed sites) | DONE |
| 3 | Wave B2 — the two model fixes → GREEN | DONE |
| 4 | Wave B3 — the P347 gate's map corrected, its rows re-run green | DONE |
| 5 | Wave B4 — the z-sandbox verify-rung parity gate | DONE |
| 6 | Wave C — the MFAA-05 triage baseline document | DONE |
| 7 | Wave D — the Docker families re-validated; the refresh summary row | DONE |
| 8 | Wave E — the corpus re-pin, the documents, the screenshots, the commit + push + email | DONE |
| 9 | F-05; GSTA-01/02/03/06/07; F-04/GSTA-04/05/08; MFAA-01/02/04–07 (05's baseline now landed); F-06…F-12; the v1.2.110 family; M-01b | REGISTERED — owner rulings (unchanged) |
| 10 | The vitest / playwright configs | UNCHANGED — no web source changed this wave; the P347 ratchet floors verified green in this wave's run |
| 11 | `.env.example` | UNCHANGED — re-verified zero-drift this wave |
| 12 | A live Docker boot of either family | OUT OF SCOPE (no daemon in this sandbox) |

## 5. Gates recorded this wave

Recorded in `docs/session_701.md` (the **Gates** paragraph): the backend zero-skip run on the frozen tree, the vitest run with the coverage ratchet, the live audit scripts against the mirror, the mobile-nav 12/12, and the corpus gates after the re-pin.
