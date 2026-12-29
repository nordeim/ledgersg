## [3.149.0] — 2026-12-29 — P328: the settlement link lane's duplicate-feedback closure (the P327 class's one remaining member — the hook toast alongside the SettlementDialog's own typed-refusal alert, both TanStack callbacks firing on the real round trip) + the file step-up retry's silent dead end (the P327 skip's own blast radius — the step-up gate runs BEFORE the segregation gate, so the verified retry surfaces reviewer_filer_same with the dialog closed and the hook toast skipped: no feedback at all): backend 5386 (holds — the wave is web-tier only), vitest 1461 → 1467 (+4 the link-skip rows +2 the retry rows), e2e 86 (holds), badge 6939

- **The register**: no new independent audit reports landed (the owner's follow-up `c1351641` carries only `docs/session_660.md` — the owner's own record of the P327 completion); the prior eight reports' register re-validated against the P327 tree with the M-3 (the org PATCH unknown-field gate) and M-4 (the monthrange fixtures) closures spot-verified at source; the standing rows unchanged (C-01/C-02/C-03/H-01 owner-side per the intentional dev/demo mirror posture; H-02/H-03 registered for their own waves; M-4/M-6 owner-side; L-06 the pillow watch re-checked live — PyPI latest stays 13.0.0); this session's OWN fresh-eyes audit over the P326/P327 seams (the same-class sweep over EVERY hook whose consumer renders typed codes in-dialog — the pay/review/amend/banking lanes audited clean: no typed-code dialog surface, the hook toast is the only feedback; the F7/declare-final/register alert surfaces are zod field errors) — TWO new finds (§1 A and §1 B), both the duplicate-feedback/blast-radius doctrine family; the mobile-nav live probe re-run on the running stack **17/17** (the compiled v4-safe `transitionProperty: "transform, translate, visibility"` shape, no Tailwind-v4 bug).
- **A (MEDIUM — fresh-eyes find 1: the settlement link lane's duplicate feedback)**: `useLinkCashEvidence`'s `onError` toasted "Link refused" for every `ApiError` while the SettlementDialog renders the same typed refusals in-dialog (`REFUSAL_COPY` maps the five link codes — `cash_evidence_already_linked`, `cash_evidence_org_mismatch`, `cash_evidence_currency_mismatch`, `cash_evidence_one_only`, `allocation_reversed` — and the fallback line covers any other non-null code). **CLOSED (RED 2 rows → GREEN + the two controls)**: the non-null-code skip (the dialog IS the feedback — mapped or fallback); the code-less `ApiError` and the transport fault keep their toasts (the dialog renders nothing for them — the P176 blast-radius lesson honored at the boundary).
- **B (MEDIUM — fresh-eyes find 2: the P327 skip's own blast radius — the file step-up retry's silent dead end)**: the backend's gate ordering (`file_return`: the step-up gate at ~2280 before the segregation gate at ~2533) means an MFA-enabled filer's first submit answers `mfa_step_up_required` WITHOUT the segregation gate ever running; the verified retry then runs the downstream gates for the first time with the filing dialog CLOSED (it yielded to the prompt) — `reviewer_filer_same` at the retry had NO feedback surface: the callsite handled only the MFA code and the P327 hook-level skip had removed the toast the retry consumed as its only feedback. **CLOSED (RED 2 rows → GREEN)**: `handleFilingStepUpVerified`'s `onError` gains the explicit branch — the two skipped codes toast the refusal's own message at the CALLSITE (the retry path's own feedback lane), the StepUpPrompt mock-capture rows driving the full cycle first-refusal → prompt → verify → retry → refusal → toast.
- **The corpus re-pin**: the manifest P328/session_661 — 5386 (holds)/1467/86/6939 (vitest +6); CHANGELOG 3.149.0; the version cells 3.149.0 (AGENTS/PAD) + ledgersg_SKILL 2.102.0 + CLAUDE 2.212.0 + the API guide 3.115.0's P328 addendum (no API-visible change — both closures are web-tier feedback routing) + the poster's P328 family + the README/AGENTS/CLAUDE/PAD/DEPLOYMENT/TESTING/setup-skill/hostinger/docker-family count cells + 4 P328 screenshots PIL-verified under docs/screenshots/ + the .env.example zero-drift sweep.
- **Gates re-established**: pytest **5386/0/0** (the attempt-measure honestly recorded: the untouched-tree baseline measured 5383+3 — the poster's plan-link pin rows correctly detecting the new P328 plan file against the not-yet-re-aimed poster cells, the corpus machinery working; the post-change run green after the re-pin), vitest **1467/1467** (+6 the P328 rows), tsc **0**, eslint **0**, ruff ×3 **0**, the mypy ratchets **0/0 (product) + 3428/3428 (tests)**, e2e **86** (the canonical full runner — the 94th consecutive mobile-nav no-Tailwind-v4-bug proof riding inside), the populated-upgrade drill **PARITY**; the `.env.example` zero-drift sweep; `npm audit` **0**.

## [3.148.0] — 2026-12-29 — P327: the audit-index discoverability closure (the register's own 21-report drift — the P286/G3 re-run contract never executed after five report batches: 87 report files on disk vs 66 rows in docs/AUDIT_INDEX.md, the five 2026-12-28 reports that drove the P324/P325 remediations themselves undiscoverable through the register) + the file-hook's duplicate-feedback residual (the two in-dialog refusal codes that still toast): backend 5383 → 5386 (+3 the audit-index truth gate), vitest 1459 → 1461 (+2 the duplicate-feedback rows), e2e 86 (holds), badge 6933

- **The register**: the eight requested independent audit reports (`2026-12-28_{1..5}` + `2026-12-27_{1,2,4}`) re-read in full and their findings deduplicated against the current tree — every category-(d) row CLOSED at source by P318–P326 (the five 2026-12-28 reports' own headline rows: N-1/N-2/M-1..M-5/L-01/L-1/L-2 at P324, M-7/L-3/L-4 at P325, the P326 web/container halves; the three 2026-12-27 reports' rows by P318–P321); the remaining rows are the standing classes — C-01/C-02/C-03/H-01 owner-side/deployment-side (the intentional dev/demo mirror posture, ignored BY DESIGN), H-02/H-03 registered for their own waves (tax-advice dependent), M-4/M-6 owner-side (GitHub settings), L-06 the pillow watch (re-checked live THIS session: PyPI latest stays 13.0.0 — the fix STILL not shipped); the P326 plan's §3 standing rows re-read (unchanged); this session's OWN fresh-eyes audit over the P325/P326 seams (the P326 web lane re-read at source, the P326 container-lane family re-read, the P325 service gate + attestation + serializer lane re-read, the mobile-nav live probe **17/17** on the running stack — the compiled v4-safe `transitionProperty: "transform, translate, visibility"` pair, no Tailwind-v4 bug; the baseline matrix measured GREEN on the untouched tree: pytest 5383/0/0 · vitest 1459/1459 (178 files) · tsc 0 · eslint 0 — the P326 manifest counts reproduced exactly) — TWO new finds (§1 A and §1 B).
- **A (MEDIUM — this session's fresh-eyes find 1: the audit-report register's own discoverability drift — the P286/G3 row executed)**: `docs/AUDIT_INDEX.md` carried **66 reports · last re-pinned 2026-12-22 (P286)** while the docs/ tree now holds **87** matching report files — five batches landed since (2026-12-23 ×7 → P294–P297; 2026-12-26 ×5 → P306–P310; 2026-12-27 ×4 → P311–P318; 2026-12-28 ×5 → P319–P326; the 12-25 plans consumed the standing mandate, no reports that day) and the register the P286/G3 row built silently missed **21 reports**. The closure: `scripts/build_audit_index.py`'s PLAN_MAP gains the four date families + the index regenerated 66 → 87 + the standing truth gate `tests/security/test_audit_index_truth_p327.py` (RED on the stale index, GREEN after the rebuild — the count line equals the docs glob count [the three `2026-12-23_consolidated*` artifacts the builder's regex skips excluded identically], every report file's date+seq has a row in BOTH directions, the last-re-pinned line carries P327 — a future batch landing without the re-run fails the suite, the register's own drift class structurally impossible).
- **B (MEDIUM — this session's fresh-eyes find 2: the file hook's duplicate-feedback residual — the P175/P177 doctrine's own two missing rows)**: `useFileGSTReturn`'s hook-level `onError` skipped exactly the two MFA codes but NOT the filing dialog's OWN typed refusal codes — `residual_input_tax_unacknowledged` (the P326 in-dialog residual alert + dialog-stays-open posture, the whole point of the P326 wave) and `reviewer_filer_same` (the P154 in-dialog segregation disclosure whose own test header says "instead of the generic failure toast"). On the real round trip both TanStack callbacks fire — the generic "Filing failed" toast carrying the full ~50-word refusal message ALONGSIDE the in-dialog alert. The dialog-level tests mock the hook entirely (the mock's `mutate` captures the callsite handler), so the duplicate was invisible to the family. The closure: the two codes join the skip list (the in-dialog surfaces ARE the feedback), RED-first — the two hook rows measured RED then GREEN (the P175/P177 test idiom).
- **The corpus re-pin**: the manifest P327/session_659 — 5386/1461/86/6933 (backend +3, vitest +2); CHANGELOG 3.148.0; the version cells 3.148.0 (AGENTS/PAD) + ledgersg_SKILL 2.101.0 + CLAUDE 2.211.0 + the API guide 3.114.0's P327 addendum (no API-visible change — the skip is web-tier feedback routing) + the poster's P327 family + the README/AGENTS/CLAUDE/PAD/DEPLOYMENT/TESTING/setup-skill/hostinger/docker-family count cells + 4 P327 screenshots PIL-verified under docs/screenshots/ + the .env.example zero-drift sweep.
- **Gates re-established**: pytest **5386/0/0** (the attempt-measure honestly recorded below); vitest **1461/1461** (178 files, +2 the P327 rows); tsc **0**; eslint **0**; ruff ×3 **0**; the mypy ratchets **0/0 (product) + 3428/3428 (tests)**; e2e **86** (the canonical full runner — the 93rd consecutive mobile-nav no-Tailwind-v4-bug proof riding inside); the populated-upgrade drill **PARITY** (exit 0); the `.env.example` zero-drift sweep; `npm audit` **0**.

## [3.147.0] — 2026-12-29 — P326: the container-lane v1.2.106 parity mirror (the backend-Docker 4-file family's rung-verification ladder trailed the schema at v1.2.105 — the P325 statutory-retention rung had NO container probes) + the web file lane's residual-acknowledgment affordance (the P325/L-3 API lane's own UI half — `useFileGSTReturn` carried only the myTax reference; a web filer on the zero-basis state hit the typed 400 whose remedy the UI could not execute): backend 5375 → 5383 (+8 the P326 docker family), vitest 1452 → 1459 (+6 the dialog family +1 the hook row), e2e 86 (holds), badge 6928

- **The register**: no new independent audit reports landed (the owner's follow-up `998c21fe` carries only `docs/session_657.md` — the P325 closure log); the FIVE 2026-12-28 reports' register re-read row-by-row — every P324/P325-closed row CLOSED at source (N-1/N-2/M-1..M-5/L-01/L-1/L-2 at P324; M-7/L-3/L-4 at P325; L-5 rejected), the standing rows unchanged (C-01/C-02/H-01 owner-side, H-02/H-03 registered for their own waves, M-6 owner-side); the P325 plan's §3 standing rows re-read (unchanged; the pillow L-06 watch re-checked live THIS session: PyPI latest stays 13.0.0 — the fix STILL not shipped); this session's OWN fresh-eyes audit over the P324/P325 seams (the three new appliers' extraction guards + postconditions, THE_CHAIN + the drill re-run LIVE — **PARITY, exit 0**, all 11 dimensions + the RESTRICT refusal + the RLS probes; the L-3 gate + the declaration attestation + the serializer/view lane re-read at source; the five ORM PROTECT mirrors verified against live `pg_constraint` — all five statutory org FKs RESTRICT on `test_ledgersg_dev`; the label_baseline re-sourcing re-read; the F7 confirm-trail labels honest — `source_filed` reads the FILED row in-row; the mobile-nav live cycle at BOTH states — the compiled `transitionProperty: "transform, translate, visibility"` + the v4 `translate: -100%` closed posture, the **92nd consecutive no-Tailwind-v4-bug proof**; `npm audit` re-run live: 0 vulnerabilities; vitest + playwright configs re-read intact) — TWO new finds (the A/B rows below). The plan: `docs/REMEDIATION_PLAN_2026-12-29_P326.md` (validated against the codebase before execution).
- **A (MEDIUM — this session's fresh-eyes find 1): the container-lane v1.2.106 parity mirror**: the backend-Docker 4-file family's rung-verification ladder stopped at v1.2.105 — `tests/check_docker_health.py`'s steady-state probe set carried `P294_PAYMENT_RESTRICT_SQL` (v1.2.100) + `P312_RESTRICT_SQL` (v1.2.103) + `P324_EVIDENCE_COLUMNS_SQL` (v1.2.105) and NOTHING for the v1.2.106 statutory-retention rung; `docker-initdb/02-test-db.sh` ended at `verify_p324_rung_or_die`; the orchestrator `backend_api_service_docker.sh` stayed at 2.48.0 — a stale pre-v1.2.106 volume booting on the current image passed every existing check silently while the five statutory-evidence org FKs still read CASCADE (exactly the class the P324 container-lane row closed for the evidence columns). **CLOSED**: the `P325_RESTRICT_SQL` steady-state probe (the five statutory org FKs — `core.consent_record`, `core.pdpa_breach_log`, `core.filing_break_glass`, `core.uen_claim`, `gst.reminder_delivery` — counted `ON DELETE RESTRICT` on BOTH databases, expected 5; a stale volume surfaces UNHEALTHY naming `scripts/apply_p325_rung.py`) + the `verify_p325_rung_or_die` first-boot refusal mirror (a stale volume aborts the first boot rather than silently carrying the CASCADE org FKs the ORM PROTECT mirrors would fight at runtime) + the orchestrator's **2.49.0** version entry + the README's container-alternative note re-pinned — the P324 precedent extended, NO compose change (both databases take the rung at initdb from the schema file itself). The 8-row RED-first text-pin family (the p119 text-assertion class — the probe, the mirror, the both-DB invocations, the five-table naming, the version entry, the README note).
- **B (MEDIUM — this session's fresh-eyes find 2): the web file lane's residual-acknowledgment affordance (the P325/L-3 API lane's own UI half)**: the P325 closure wired `residual_acknowledged` through the API (the serializer boolean + the view tender + the service's typed 400 `residual_input_tax_unacknowledged` + the declaration attestation) but the FRONTEND file lane never learned it — `useFileGSTReturn`'s payload carried only the myTax reference, and a web filer on the zero-basis residual state (residual input tax > 0, `apportionment_rate` None) hit the typed 400 whose remedy copy names `residual_acknowledged = true` — a flag the UI provided NO control to send (the operator's only lane was the raw API). **CLOSED**: the hook's payload gains the boolean; the filing-confirmation dialog rides the return detail's apportionment block (`recovery_rate` — the serializer's own mirror of `apportionment_rate`) and renders the acknowledgment checkbox + the residual disclosure EXACTLY on the zero-basis state (the quiet controls — a real rate, a zero residual — stay quiet); the client-side gate never wastes the round trip (the P176 required-reference precedent — the unacknowledged submit never reaches the mutation, the inline alert renders); the typed 400 surfaces the same alert inline with the dialog staying open (the P154 segregation doctrine — the belt-and-braces server lane); the step-up pending capture carries the flag (the P175 full-payload doctrine — the verified retry re-fires the ACKNOWLEDGED filing). The 6-row vitest family (the checkbox-on-the-zero-basis-state row + the two quiet controls + the client gate row + the acknowledged-payload row + the typed-400 inline row) + the hook's payload row in `use-reports.test.tsx` + the four older test files' partial mocks extended with the `useGSTReturn` default shape (the P319 convention — the partial mock must carry the hooks the client imports).
- **The corpus re-pin**: the manifest P326/session_658 — 5383/1459/86/6928 (backend +8, vitest +7); CHANGELOG 3.147.0; the version cells 3.147.0 (AGENTS/PAD) + ledgersg_SKILL 2.100.0 + CLAUDE 2.210.0; the README badge + standing-gate line + the Test Suites intro + the Backend Suite row + the breakdown rows + the pytest expected-output comment + the npm vitest line + the container-alternative note (v2.49.0); the AGENTS/PAD header sentences + Key Metrics + Test Breakdown rows (the Total Passing row in BOTH copies — the P159 doctrine) + the CLAUDE Frontend/Backend rows; DEPLOYMENT.md §7's expected-output comment + §9's vitest line; TESTING.md's tail count; the dev-sandbox skill's intro counts; the hostinger skill's figure rows + the P110 arithmetic summand (5382 + 1 = 5383); the poster's P326 family (the top comment trio, the meta description, the prov line's sprint, the badge cell 6,928, the sprint tile's plan link, the register line, the foot-prov, the stat-note 5,383/1,459); the docker family (the z-summary's wave label + session pointer, the z-sandbox skill's §0.1 target brief, the runner's expect-lines, the docker/README totals row); the 4 P326 screenshots PIL-verified under `docs/screenshots/` (the mobile-nav open + the login + the dashboard + the reports/F5 surface).
- **Gates re-established**: pytest **5383/0/0** (the attempt-measure honestly recorded: the first baseline measured 5352+31 [the 31 = the corpus pin surfaces detecting the manifest's P326 cells against the not-yet-re-aimed corpus — each fixed in-step, the machinery working], the definitive re-run green); vitest **1459/1459** (178 files, +7 the P326 rows); tsc **0**; eslint **0**; ruff ×3 **0**; the mypy ratchets **0/0 (product) + 3428/3428 (tests)**; e2e **86** (the canonical full runner — the mobile-nav no-Tailwind-v4-bug proof riding inside); the drill **PARITY (exit 0)** re-verified live this session; the `.env.example` sweep **zero drift**; the health self-test + `bash -n` on the two shell files re-run green after the container-lane additions.

## [3.146.0] — 2026-12-29 — P325: the populated-upgrade chain completion (M-7, this session's LIVE-verified DRIFT — the drill's chain ended at the v1.2.103 applier while the header read v1.2.105; a populated volume upgrading through the applier family MISSED the two P324 evidence columns the code itself writes) + the residual-input-tax filing acknowledgment (L-3) + the CASCADE retention classification (L-4 — THE RUNG v1.2.106) + the file-time computed-label re-sourcing (this session's fresh-eyes find): backend 5356 → 5375 (+19 the P325 families), vitest 1452 (holds), e2e 86 (holds), badge 6913

- **The register**: no new independent audit reports landed (the owner's follow-up `62378dfd` carries only `docs/session_656.md` — the P324 closure log); the FIVE 2026-12-28 reports' standing rows re-read — the three actionable pre-registered rows (M-7, L-3, L-4) re-validated THIS session at source AND live; the P324 plan's §3 standing rows re-read (unchanged; the pillow L-06 watch re-checked live: PyPI latest stays 13.0.0 — the fix STILL not shipped); this session's OWN fresh-eyes audit over the P323/P324 seams (the snapshot write, the review evidence, the declaration build, the N-1 apportionment closure, the M-1 supersession relocation [the in-place declaration dict mutates before the row's own save — holds], the M-3 PATCH gate, the box-lane riders, the decimal-gate exponent rewrite [every expansion edge traced by hand], the mobile-nav live cycle [the compiled `transition-[transform,translate,visibility]` + the `translate-x-0` identity — the v4-safe shape, the 91st consecutive no-Tailwind-v4-bug proof]) — ONE new find (the D row below). The plan: `docs/REMEDIATION_PLAN_2026-12-29_P325.md` (validated against the codebase before execution).
- **A (HIGH — r5's M-7 row, grown LIVE — the wave's headline): THE DRILL DRIFTED, live-verified this session**: `scripts/populated_upgrade_parity.py` run against the current tree answered **DRIFT (exit 1)** — `fresh-only: gst.return:computed_boxes_snapshot` + `review_evidence` — the applier chain (`THE_CHAIN`) ended at `apply_p311_rung.py` (v1.2.102 → v1.2.103) while the schema header read v1.2.105; **a populated volume upgrading through the current applier family misses the two evidence columns the P324 code itself writes** (the rung landed without an applier — the dev DB got it inline; the DEPLOYMENT §13 live-upgrade lane had no scripted path). **CLOSED**: the chain now carries EVERY rung applier since the v1.2.102 baseline — `scripts/apply_p318_rung.py` (the v1.2.104 seed-row arm: the 1.2.102 FRESH-BOOT row an upgraded volume was missing), `scripts/apply_p324_rung.py` (the v1.2.105 evidence columns: the extraction-guarded ADD COLUMN pair + the postconditions on both columns + the ledger stamp), `scripts/apply_p325_rung.py` (the v1.2.106 five, Wave C) — and the drill answers **PARITY (exit 0)** live: all 11 catalog dimensions + the RESTRICT refusal over live rows + the app-role negative probes; the a5 row of the 5-row RED-first family pins the **never-trail invariant** (the chain's LAST applier's rung version == the schema header's rung version — the drill can never again drift a rung behind the file it compares against); the DEPLOYMENT §13 lane documents the three appliers (the live-database upgrade path for the v1.2.105/v1.2.106 rungs); the appliers ran live over the dev DB this session (the p324 idempotent re-stamp + the p325 five-FK apply, both postcondition-verified).
- **B (MEDIUM — r5's L-3 row): the residual-input-tax filing acknowledgment**: the P319/C zero-basis WARNING existed at the serializer (residual input tax + NO attribution basis → the operator-decision disclosure) but the FILING seam neither blocked nor recorded an acknowledgment — the filer could file the un-attributed residual state silently. **CLOSED**: `file_return` gains the `residual_acknowledged: bool = False` tender; the zero-basis state (`residual_input_tax > 0 and apportionment_rate is None`) without the flag answers the typed 400 `residual_input_tax_unacknowledged` (the same remedy copy the warning carries — acknowledge, apply a tax-approved longer-period rate via the box override with workings, or let the residual wait; never a silent filing); WITH the flag the filing proceeds (the acknowledged lane — never a hard block, the statutory act proceeds with the filer's attestation) and the declaration carries `{"residual_acknowledged": true, "residual_acknowledged_by", "residual_acknowledged_at"}` (who decided, on record). The API lane: the file endpoint's serializer declares the boolean; the view rides it through. The 5-row RED-first family (the refusal + the acknowledged attestation + the two quiet controls [residual 0, real rate] + the serializer lane).
- **C (MEDIUM — r5's L-4 row, validated live — 18 CASCADE org FKs): THE RUNG v1.2.106 — the statutory-retention classification**: the FIVE statutory-evidence org FKs move CASCADE → RESTRICT — `core.consent_record` (the PDPA consent evidence), `core.pdpa_breach_log` (the breach assessment records), `core.filing_break_glass` (the break-glass audit trail), `core.uen_claim` (the UEN identity-claim evidence), `gst.reminder_delivery` (the statutory reminder delivery log) — each with the ORM `on_delete=PROTECT` mirror (the P282/P318/P324 Payment convention: the collector never deletes the evidence rows before the DB restriction fires); the THIRTEEN cascade-intended config/workspace tables keep the cascade by the DOCUMENTED classification (bank_account, account, document_sequence, email_invitation, exchange_rate, fiscal_period, fiscal_year, organisation_setting, role, user_organisation, peppol_settings, tax_code, contact — the intended org-teardown shape, and the downstream NO ACTION web [journal lines → accounts, journal entries → the fiscal pair] already refuses the deletion for any org with history; the cascade is the EMPTY-org lane only); the schema's v1.2.106 changelog row carries the full 18-way split. Five FK-action moves are census-blind — the census HOLDS 48/158. The 5-row RED-first family (the five DDL RESTRICTs + the five ORM PROTECT mirrors + the collector's ProtectedError over a clean org + the cascade-intended 13's stability pin + the classification comment pin); the P324 M-5 alignment sweep re-run green (all 15 DDL RESTRICT tables carry ORM mirrors).
- **D (LOW — this session's fresh-eyes find over the P324 seams): the file-time computed-label re-sourcing**: the file-time `structured_overrides` record's `"computed"` key and the notes' delta trail read `computed_snapshot` — the IN-ROW pre-override figures — which for a REVIEWED row are the REVIEWED figures, not the compute's word (the N-2 label-consistency residual: the declaration's 21-box baseline block re-sourced to the persisted snapshot at P324, but a confirming tender on a reviewed row carried `computed: <the reviewed figure>` under the "computed" word; the notes said "no material deltas" comparing the reviewed figure to itself). **CLOSED**: both readers re-source from the persisted compute-time snapshot (`label_baseline` — the same baseline the declaration's `computed_snapshot` builds from; the legacy pre-rung lane keeps the in-row word, the only word it has); the `override_divergence` block's own "reviewed" fields stay in-row by design (the P318/C contract — filed vs REVIEWED, the labels honest). The 4-row RED-first family (the re-sourced record + the re-sourced notes trail + the legacy fallback control + the divergence-contract control [the divergent tender stays the P319 refusal's own]).
- **The corpus re-pin**: the manifest P325/session_657 — 5375/1452/86/6913 (backend +19); CHANGELOG 3.146.0; the version cells 3.146.0 (AGENTS/PAD) + ledgersg_SKILL 2.99.0 + CLAUDE 2.209.0 + the API guide 3.112.0's P325 addendum (THE API-VISIBLE changes this wave: the file endpoint's `residual_acknowledged` boolean + the typed 400 `residual_input_tax_unacknowledged` + the declaration's attestation keys + the overrides record's re-sourced "computed" key); the poster's P325 family (the wave label, the census note, the prov line's sprint, the plan links, the sprint tile, the register line, the foot-prov, the badge cell 6913, the meta description); the README/AGENTS/CLAUDE/PAD/DEPLOYMENT count cells + expect-lines (the standing-gate line gains the drill-PARITY clause); the backend README's schema row; the TESTING.md tail count; the setup SKILL's header count; the p207 guide-head window widened 81000 → 84000 per its own documented in-step convention; the schema-header pin families re-aimed at v1.2.106 (the E111 stubs, the 12 MFA-family pins, the rung-banner pairs — the attempt-measure honestly recorded below).
- **Gates re-established**: pytest **5375/0/0** (the definitive close-out; the attempt-measure honestly recorded en route — the first baseline measured 5343+32 [the 32 = the schema-header pin families detecting the v1.2.106 bump against the not-yet-re-aimed corpus cells + the p213/p214/p233 count surfaces the manifest re-pin moved; each fixed in-step, the machinery working]); vitest **1452/1452** (177 files, no frontend change this wave — the standing posture); tsc **0**; eslint **0**; ruff ×3 **0**; the mypy ratchets **0/0 (product) + 3428/3428 (tests)**; e2e **86** (the canonical runner; the mobile-nav no-Tailwind-v4-bug proof riding inside); the drill **PARITY (exit 0)** live; the `.env.example` sweep **zero drift**.

## [3.145.0] — 2026-12-29 — P324: the filing-evidence integrity closure (the compute-time snapshot + the override-derived GL posting — r5's N-1/N-2) + the F7 supersession persistence + the typed reversal (M-1/M-2) + the org PATCH gate (M-3) + the month-end fixtures (M-4) + the Payment PROTECT mirror (M-5) + the decimal-gate magnitude rewrite (L-01): backend 5332 → 5356 (+24 the P324 families), vitest 1451 → 1452 (+1 the L-01 magnitude block), e2e 86 (holds), badge 6894

- **The register**: the FIVE new independent audit reports (`Independent_Code_Review_Audit_Report_2026-12-28_1.md` … `_5.md`) read in full and EVERY register row re-validated against the current tree at source this session (the N-1/N-2/M-1..M-5/L-01/L-1 rows each carry their re-read seam; the L-5 demo-password claim re-tested and REJECTED as not-reproducing — every doc surface says `demo1234pass`); the three older reports' standing rows re-read (all owner-side/deployment-side — unchanged); the P323 plan's §3 standing rows re-read (unchanged; the pillow L-06 watch re-checked live: PyPI latest 13.0.0 — the fix STILL not shipped). The plan: `docs/REMEDIATION_PLAN_2026-12-29_P324.md` (validated against the codebase before execution).
- **A (CRITICAL+HIGH — r5's own headline pair, the filing-evidence integrity closure): THE SCHEMA RUNG v1.2.105** — the two evidence columns `gst.return.computed_boxes_snapshot` (the immutable full-21-box compute-time snapshot persisted AT THE COMPUTE, before any review lane writes the row) + `gst.return.review_evidence` (the per-box review-stage override records — {box, computed, reviewed, reviewer, reason, at}, the r5 audit's own demanded shape); both nullable JSONB ADD COLUMN IF NOT EXISTS, the census HOLDS 48/158. **N-2 CLOSED**: `file_return`'s `computed_snapshot`/`declaration_snapshot`/`snapshot_sha256` built from the ROW the review already overwrote — the r5 exhibit (computed Box 7 = 135, the declaration's `computed_snapshot.box7 = 0` with `overrides = []`) — now builds from the PERSISTED snapshot (the declaration carries `snapshot_source: "computed_boxes_snapshot"`; the legacy pre-rung lane discloses `"row_at_filing"` — the P151 NULL-declaration tolerance doctrine, never a fabricated source); the review-stage overrides ride the declaration's `overrides` array with the `stage: "review"` + reviewer/reason/at keys. **N-1 CLOSED**: the filing seam's `post_apportionment_adjustment` derives its journal amount from the figure ACTUALLY FILED — filed Box 7 − directly-attributable input tax (directly-attributable = the snapshot's computed Box 7 − the computed apportioned figure, so the override's delta flows 1:1 into the GL), cent-quantised HALF_UP (the GL's own granularity); a review override BELOW the directly-attributable figure is the typed `derived_negative` skip (the audit's own refuse lane, disclosed on the declaration, never a block on the statutory filing); the ledger's 1600 equals the FILED Box 7 after every filing — the audit's own demanded test assertion. The 11-row RED-first family (the snapshot existence/shape rows, the immutability row, the evidence records row, the declaration-source rows, the GL rows: the full-kill + the partial + the negative + the quantisation + the plain-lane control).
- **B (MEDIUM — r5's M-1/M-2, the F7 supersession seam)**: the supersession stamp + reversal block RELOCATED above the filing's own save (the pre-fix block mutated the in-memory declaration AFTER the row's last save — the supersession_reversal never persisted; the POST response showed the entry id, a later GET returned none; the FILED-row immutability trigger forbids a second save — the fix is ordering) + `reverse_apportionment_adjustment` returns the TYPED result `{"reversed", "skipped"}` — `no_entry_to_reverse` vs `reversal_refused: <verbatim cause>` distinguishable on BOTH callers (the F7 supersession seam + the amend lane; the pre-fix blanket `no_apportionment_entry` masked the refusal) + the reversal walks its date candidates BEFORE the F7's own FILED save lands (the not-yet-FILED F7 never locks its own period against the source's reversal — r5's locked-period exhibit closed). The 5-row RED-first family (the persistence re-read, the typed no-entry word, the typed pair contract, the locked-period landing, the amend-lane typed word).
- **C (MEDIUM — r5's M-3, the org detail PATCH's unknown-field gate)**: `OrganisationUpdateSerializer.validate` rejects unknown top-level keys with the typed 400 naming the unsupported fields (the whole payload refused, never a partial apply) — the P223 settings-PATCH doctrine extended to the detail lane (r5's live exhibits: `gst_filing_frequency` + `gst_dereg_date` both answered 200 with the fields silently dropped). The 4-row RED-first family + the P6/F-10 phantom-address row updated to the new PATCH contract.
- **D (MEDIUM — r5's M-4 + M-5 + the L-01/L-1/L-2 riders)**: the three test files' day-28 fiscal-period fixtures move to `calendar.monthrange` month-end (the 10 rows that failed on the 29th-31st — `test_filed_period_ack_p134` + `test_tax_point_warning_p130` + `test_f7_supersession_reversal_p318`); the **Payment org-FK ORM PROTECT mirror** (the DDL said RESTRICT since v1.2.100/P294 while the model inherited TenantModel's CASCADE — the collector deleted the statutory payment evidence before the DB restriction fired; the P282/P318 convention) + the **ORM-vs-pg_constraint alignment sweep** (every DDL RESTRICT org-FK table has an ORM PROTECT mirror and vice versa — the drift detector the audit's own fix demanded); the **web decimal-gate's expandDecimal exponent-branch rewrite** (the point computes from the UNSTRIPPED integer-part length — `"0.0000001e0"` counts 7 decimal places, not 1; `"0.001e2"` counts 1, not 0; the strip moves to the integer-digits output only); the **divergence refusal's honest remedy copy** (the `reviewed_boxes_divergent` message never names the review endpoint — the dead path for the REVIEWED row it fires on; the confirming tender + the force-recompute loop named — r5's L-1); the **lint-gate ruff paths resolve beside the RUNNING interpreter** (the venv-portable shape — r5's L-2).
- **E (the audit-report validation sweep itself)**: the five reports' register cross-checked against the codebase row-by-row — the C-01/C-02/C-03/H-01/H-02/H-03 standing rows stay owner-side/deployment-side (the intentionally-deployed dev/demo mirror posture per the user's own instruction + the git-history credential incidents + the InvoiceNow transaction-date/cohort seams — registered for their own waves, tax-advice dependent); M-6 branch protection owner-side; M-7's populated-upgrade drill extension registered forward; L-3/L-4 registered forward; the L-5 demo-password claim rejected as not-reproducing.
- **The corpus re-pin**: the manifest P324/session_656 — 5356/1452/86/6894 (backend +24; vitest +1); CHANGELOG 3.145.0; the version cells 3.145.0 (AGENTS/PAD) + ledgersg_SKILL 2.98.0 + CLAUDE 2.208.0 + the API guide 3.111.0's P324 addendum (THE API-VISIBLE changes this wave: the declaration's evidence keys + the typed skips + the PATCH's unknown-field 400 + the message shapes); the poster's P324 family (the wave label, the census note, the prov line's sprint, the plan links, the sprint tile, the register line, the foot-prov, the stat-note, the badge cell 6894, the meta description); the README/AGENTS/CLAUDE/PAD/DEPLOYMENT count cells + expect-lines; the docker family (the backend stack's P324 probe row + the z-summary's wave label + the z-sandbox skill's §0.1 target + the env-note's wave range + the runner's web expectation + the docker/README totals row); the dev-sandbox skill's P324 lessons; the backend-Docker 4-file family (the `P324_EVIDENCE_COLUMNS` steady-state probe in `tests/check_docker_health.py` + the `verify_p324_rung_or_die` first-boot mirror in `docker-initdb/02-test-db.sh` + the orchestrator's v2.48.0 entry); the `.env.example` zero-drift sweep re-executed live (backend 44⊆48, web 1⊆2); the corpus pin families green after the re-pin (the first-run pin rows — the poster cells detecting the new P324 plan file — green after the re-pin).
- **Gates re-established**: pytest **5356/0/0** (the definitive close-out; the attempt-measures honestly recorded en route — the first baseline measured 5337+19 [the corpus pins detecting the new P324 plan file against the not-yet-re-pinned poster cells + the 3 real regression rows the wave's own changes surfaced: the P6/F-10 phantom-address pin, the quantize-rounding rider + its population count, the retention export's field census — each fixed in-step, the machinery working], and the first definitive attempt's 5349+7 [the E501 on the re-pinned rls-generator line + the six corpus cells the re-pin pass itself missed — AGENTS' embedded PAD-body rows (the Key Metrics head + the Test Breakdown trio) + DEPLOYMENT's §7 expected row + §9 vitest row — plus the populated-upgrade drill's PATH/psql knob] re-aimed/fixed in-step, the re-run green); vitest **1452/1452** (177 files); tsc **0**; eslint **0** (the decimal-gate rewrite clean); ruff **0**; the mypy ratchets **0/0 (product) + 3428/3428 (tests)**; e2e **86** (the canonical full runner; the mobile-nav no-Tailwind-v4-bug proof riding inside); the `.env.example` sweep **zero drift**.

## [3.144.0] — 2026-12-28 — P323: the box-lane NUMERIC(19,4) bound closure (the magnitude + the precision riders — the P274 class closed on the box lanes, the wave's own A row) + the dialog family's shared decimal-gate module (the five-dialog same-class sweep): backend 5327 → 5332 (+5 the P323 family), vitest 1424 → 1451 (+27 the decimal-gate + dialog families), e2e 86 (holds), badge 6869

- **The register**: no new independent audit reports (the 8-report family all closed by P318/P319, re-verified by P320's row-by-row pass; the standing §3 posture unchanged); the P322 plan's §3 standing rows re-read (all owner-side or standing watches — unchanged); the live pillow check (PyPI latest 13.0.0 — the fix release STILL not shipped, L-06 stands); this session's OWN fresh-eyes audit on NEW angles (the systematic same-class sweep over EVERY numeric input surface that POSTs a bounded value — the dialog-family inventory diff'd against each lane's own backend gates, then LIVE-verified on the running stack twice). The plan: `docs/REMEDIATION_PLAN_2026-12-28_P323.md` (validated against the codebase before execution).
- **A (HIGH — this session's own find, LIVE-verified twice on the running stack BEFORE the fix): the box-write lane's NUMERIC(19,4) bound riders in `_validate_override_box_value`**: the P319-shared per-box tender gate carried the allow-list + the Decimal parse + the finite pair — but NOT the two bounds the column itself carries (the exact class P274 closed for the coverage service's `_amount`: "an oversized or over-precise value reached PostgreSQL and answered DataError → 500"): **(a) the magnitude rider (the 500-class)** — a box tender of `"1e15"` (16 integer digits ≥ the column's 15-digit bound — every one of the 21 box columns is NUMERIC(19,4), verified at the model) passed the parse + finite gates, reached the DB UPDATE, and answered the UNTYPED **HTTP 500 `internal_error`** (the un-caught DataError — live-verified pre-fix on the 2029-Q4 COMPUTED row); **(b) the precision rider (the SILENT round + the certified-vs-stored divergence)** — a box tender of `"1.00001"` (5 decimal places > the column's 4) passed the same gates and PostgreSQL SILENTLY ROUNDED at the write (the re-read showed `box1=1.0000`) while the response body AND the notes' own delta trail echoed the UN-ROUNDED figure (`reviewed=1.00001`) — the statutory record stored a different number than the reviewer certified, and the divergence derived a **filing loop** (the operator re-tenders what they believe they certified → the P319 `reviewed_boxes_divergent` refusal fires against the stored rounded value → the remedy says route through the review seam → the re-review rounds again — the certified figures could never file). The file lane's own posture live-verified (the P319 gate order protects it: the segregation + divergence refusals precede the box validation — but the shared helper covers both call sites and the fix landed once, for both). Closed TDD RED-first (the 5-row pytest family: the magnitude refusal, the precision refusal, the at-bound control `999999999999999.9999` — exactly the column's bound, legal, never over-refused — and the parse/finite controls re-run green): `_validate_override_box_value` gains the two gates the coverage service's `_amount` has carried since P274 — the magnitude bound (`abs(box_value) >= Decimal("1000000000000000")` → the typed ValidationError, the plain-value P206 message convention) and the precision bound (`-exponent > 4` → the typed refusal, the same as-tuple exponent arithmetic). The LIVE re-probes on the running stack post-fix: both riders answer the **TYPED 400s** (the exact messages above), the row's reviewed state untouched.
- **B (MEDIUM — the same-class sweep at the web tier: the dialog family's decimal-gate closure)**: the systematic inventory of every `inputMode="decimal"` surface that POSTs a bounded value (6 members: the invoice line rows are regex-gated `≤2dp/≤4dp` — clean; the settlement dialog is display-only — clean; the rest closed): the **shared `src/lib/decimal-gate.ts` module** — `isParseableDecimal` (the P322 dialog-local helper PROMOTED to the one canonical seam; the DECIMAL_GRAMMAR gate matters because JS's `Number()` is LOOSER than Decimal — it parses the hex/binary/octal literals "0x50"/"0b101" that Decimal refuses) + `decimalPlacesOf` + `significantDecimalPlacesOf` (the DRF-DecimalField mirror — the serializer's precision check is VALUE-based so the API's own 4dp-rendered echoes pass) + `integerDigitsOf` (the expanded-form counters riding the STRING's expansion, never the float — float64's 17-significant-digit precision loss cannot misjudge the at-bound value `999999999999999.9999`; the exponent form expands exactly the way Decimal does: "1e-5" → 5 decimal places, trailing zeros count). Five dialogs now mirror their own lane's backend bounds: **coverage-dialog** (net/gst amounts — previously NO numeric gates at all, the family's zero-gate member: a malformed "abc" rode the round-trip to the service's typed 400 `coverage_invalid_amount`); **payment-dialog** (payment_amount — the positive-only refine let `Number("Infinity") > 0` PASS; the DRF `DecimalField(15,2)` finite/2dp/10^13 bounds now mirrored); **declare-final-dialog** (retained_assets_total_omv — the ≥0 refine only; the `DecimalField(19,4)` bounds now mirrored); **retained-assets-dialog** (open_market_value — the >0 refine only; the same mirror); **review-figures-dialog** (the P322 exemplar EXTENDED with the wave's own two new backend gates — ≤4dp + <10^15 — the family's exact-mirror exemplar stays current with its API's full gate set). The 27-row vitest family (13 decimal-gate unit rows + 14 dialog rows). The LIVE UI walk through the REAL dialogs: the coverage dialog's malformed/over-precision/over-magnitude probes rendered the inline errors + the Declare submit stayed disabled (the round-trip NEVER fired), the review-figures dialog's magnitude + precision probes rendered the per-box inline errors + the Certify submit stayed disabled.
- **C (recurring — the standing environmental rows, re-measured)**: the hooks-tier coverage pair carried honestly (the pin NOT lowered); the pillow L-06 watch re-checked live (PyPI latest 13.0.0 — the fix STILL not shipped); the **89th consecutive mobile-nav no-Tailwind-v4-bug proof** (the live 11-point agent-browser cycle re-probed GREEN this session at 375×812: the open posture, the compiled `transition-property: transform, translate, visibility` — the Tailwind-v4-safe shape, the Escape close, the link-navigation auto-close, the body lock/unlock) + the e2e full runner carrying the canonical proof.
- **D (the corpus re-pin)**: the manifest P323/session_654 — 5332/1451/86/6869 (backend +5; vitest +27); CHANGELOG 3.144.0; the version cells 3.144.0 (AGENTS/PAD) + ledgersg_SKILL 2.97.0 + CLAUDE 2.207.0 + the API guide 3.110.0's P323 addendum (**the API-VISIBLE change this wave: the two new typed 400s on the review lane's box tender** — the magnitude + the precision refusals, the guide's box-override contract rows carry them; + the p207 guide-head window widened 74000 → 80000 per its own documented in-step convention); the poster's P323 family (the wave label, the census note, the prov line's sprint, the plan links, the sprint tile, the register line, the foot-prov, the stat-note, the badge cell 6869, the meta description); the README/AGENTS/CLAUDE/PAD/DEPLOYMENT count cells + expect-lines (the badge 6869, the frontend rows 1451/177 files, the Key Metrics rows, the Test Breakdown tables, the npm-test lines); the docker family (the z-summary's wave label, the z-sandbox skill's §0.1 target — the count-moving verb "moves the target to" per the P303 grammar, the env-note's wave range, the runner's web expectation, the docker/README totals row); the hostinger skill's figure rows + the summand; the dev-sandbox skill's P323 lessons; 4 P323 screenshots (PIL-verified) under docs/screenshots/ (the two gate inline-error states among them — the wave's own product surfaces); the `.env.example` zero-drift sweep re-executed live at cutoff; the corpus pin families green after the re-pin (the 3 first-run pin rows — the poster cells detecting the new P323 plan file — green after the re-pin).
- **Gates re-established**: pytest **5332/0/0** (the definitive close-out; the attempt-measures honestly recorded en route — the first run measured 5329+3 [the corpus pins detecting the new P323 plan file against the not-yet-re-pinned poster cells, the machinery working], and the first definitive attempt's 5331+1 [the TESTING.md tail-count surface — one further unpinned count surface the initial re-pin pass missed] re-pinned, the re-run green); vitest **1451/1451** (177 files); tsc **0**; eslint **0** (the new module + the five dialogs + the new families clean); ruff **0**; the mypy ratchets **0/0 (product) + 3428/3428 (tests)**; e2e **86/86** (the canonical full runner; the 89th consecutive mobile-nav no-Tailwind-v4-bug proof riding inside); the `.env.example` sweep **zero drift**.

## [3.143.0] — 2026-12-28 — P322: the review-figures dialog's bound-mirroring closure (the two un-mirrored input gates — the parseable-decimal per-box gate + the 500-char reason cap) + the fourth fresh-eyes audit on NEW angles: backend 5327 (HOLDS — a web-tier gate closure, the backend seam's own family already pins the bounds), vitest 1418 → 1424 (+6 the P322 family), e2e 86 (holds), badge 6837

- **The register**: no new independent audit reports (the 8-report family all closed by P318/P319, re-verified by P320's row-by-row pass; the standing §3 posture unchanged); the P321 plan's §3 standing rows re-read (all owner-side or standing watches — unchanged); the live pillow check (PyPI latest 13.0.0 — the fix release STILL not shipped, L-06 stands); this session's OWN fresh-eyes audit of the P321 code on NEW angles (the P321 changeset itself at source, the mobile-nav live DOM-verified interaction cycle, the 17-box frontend/backend parity diff, the query-invalidation prefix, the stale-row status-gate probe). The plan: `docs/REMEDIATION_PLAN_2026-12-28_P322.md` (validated against the codebase before execution).
- **A (MEDIUM — this session's own find, the P321 dialog's own bound-mirroring gap — the dialog family's zod convention not followed on two bounds)**: the **ReviewFiguresDialog** (the P321 wave's own product surface) was the only member of the reports-page dialog family that did NOT mirror the backend's input bounds client-side (the three P319/D dialogs all mirror via their zod schemas — f7-request's `reason: max(500)`, f7-deadline's `min(10)/max(500)`, declare-final's numeric refine, retained-assets' `Number(v)` refine + `max(200)/max(120)`); the P321 dialog carried ONLY the ≥10-char reason gate while the other two bounds rode a full HTTP round-trip before the backend's typed 400 surfaced in the error toast: **(a)** the 17 box inputs carried NO Decimal-parseable/finite gate (a malformed "abc"/"50.00.00"/emptied value passed the changed-box gate and round-tripped to the backend's `Invalid value for 'box6_output_tax': abc` — the `_validate_override_box_value` parse/finite gates) and **(b)** the override_reason textarea carried NO 500-char cap (the backend `CharField(max_length=500)` — the "at most 500 characters" refusal after the round-trip). Closed TDD RED-first (the 6-row vitest family measured RED — 5 rows failed + the unchanged-source control row passed — then GREEN): the `isParseableDecimal(value)` helper (the exact mirror of the backend's parse+finite pair — `value.trim() !== "" && Number.isFinite(Number(value))`), the per-box inline error rendered under the offending CHANGED box only (the delta-consistent semantics — an unchanged box never rides the payload so its server-trusted value needs no client gate), the textarea's `maxLength={500}` (the HTML-level hard cap making the over-cap state structurally unreachable for real user input) + the state-level cap gate (the belt-and-braces row — `fireEvent` bypasses the HTML maxLength, the state gate defends that edge), and the submit gate extension (`changedCount > 0 && reasonPasses && !reasonOverCap && !hasInvalidBox && !isPending`).
- **A (the LIVE full-stack UI walk — the P320 LIVE-WALK lesson class, through the REAL dialog)**: the malformed-value probe (typing "abc" into the real dialog's Box 6 → the inline error rendered under the box + the submit stayed disabled — the round-trip NEVER fired; the emptied-field probe the same); then the corrected value (50.00) + the evidence reason → the submit through the running stack — the row flipped COMPUTED → REVIEWED, the detail echoed `box6=50.0000` + the server-derived `box8=50.0000`, the notes carried the computed-vs-reviewed delta (`computed=0.0000 reviewed=50.00`). The walk's throwaway row (2025-Q3, older than the demo org's ladder — the e2e's own throwaway-period doctrine) stays as honest demo evidence.
- **D (the audit verdict — the backend VERIFIED CLEAN again, the fourth pass on NEW angles)**: the mobile-nav live DOM-verified proof (the full interaction cycle green at 375×812 — the toggle's aria-label flip, the drawer's compiled `transition-property: transform, translate, visibility` [the Tailwind v4-safe shape], the closed posture, the 8 visible anchors, the body overflow lock/unlock, Escape + backdrop + toggle close, the link-navigation auto-close — NO Tailwind v4 bug); the 17-box frontend/backend parity diff (the dialog's OVERRIDABLE_BOXES vs the backend's OVERRIDABLE_BOX_FIELDS frozenset — a 17/17 set-diff match, zero drift); the query-invalidation prefix (the certify mutation's `[orgId, "gst"]` prefix-matches the detail query's key); the stale-row status gate (a review tendered on a row that flipped past COMPUTED answers the backend's typed refusal inside the row lock — fail-closed at both tiers); the two-lane hook re-read at source (the plain lane posts `{}` byte-identically; the payload lane carries `{boxes, override_reason}`); the P321 vitest families' honesty; the file-side posture re-verified (the plain filing files exactly what the reviewer saw — the file-time box tender is the documented API-level confirming lane, never a UI gap).
- **B (recurring — the standing environmental rows)**: the hooks-tier coverage pair — the post-change measure **76.92 / 75.94 / 76.55 / 65.34** (the P321 posture holds exactly; the A row's gates live in the component, not the hooks tier) vs the 79/79/79/66 pins — the environmental drift band carried honestly, the pin NOT lowered. The pillow L-06 watch re-checked live: the fix release has STILL not shipped (PyPI latest 13.0.0).
- **The corpus re-pin**: the manifest P322/session_652 — 5327/1424/86/6837 (backend HOLDS; vitest +6); CHANGELOG 3.143.0; the version cells 3.143.0 (AGENTS/PAD) + ledgersg_SKILL 2.96.0 + CLAUDE 2.206.0 + the API guide 3.109.0's P322 addendum (ZERO API-visible changes — the UI-gate closure row); the poster's P322 family (the wave label, the census note, the prov line's sprint, the plan links, the sprint tile, the register line, the foot-prov, the stat-note, the badge cell, the meta description); the README/AGENTS/CLAUDE/PAD/DEPLOYMENT count cells + expect-lines (the badge 6837, the frontend rows 1424, the Key Metrics rows, the Test Breakdown tables, the npm-test lines); the docker family (the z-summary's wave label, the z-sandbox skill's §0.1 target, the env-note's wave range, the runner's web expectation, the docker/README totals row); the dev-sandbox skill's P322 lessons; 4 P322 screenshots (PIL-verified) under docs/screenshots/ (the dialog's inline-error state among them — the wave's own product surface); the `.env.example` zero-drift sweep re-executed live at cutoff; the corpus pin families green after the re-pin (the 3 first-run pin rows — the poster cells detecting the new P322 plan file — green after the re-pin).
- **Gates re-established**: pytest **5327/0/0** (the definitive close-out; the first run measured 5324+3 — the corpus pins detecting the new P322 plan file against the not-yet-re-pinned poster cells, the machinery working); vitest **1424/1424** (175 files); tsc **0**; eslint **0** (the changed dialog + the new family clean); ruff ×3 **0**; the mypy ratchets **0/0 (product) + 3428/3428 (tests)**; e2e **86/86** (the canonical full runner, 6.5m; the 88th consecutive mobile-nav no-Tailwind-v4-bug proof riding inside); the `.env.example` sweep **zero drift**.

## [3.142.0] — 2026-12-28 — P321: the review-figures UI closure (the P319 capability's own web lane — the "Certify figures" dialog + the two-lane review hook) + the third fresh-eyes audit on NEW angles: backend 5327 (HOLDS — a web-tier closure, the backend seam's own family already pins the payload), vitest 1412 → 1418 (+6 the P321 family), e2e 86 (holds), badge 6831

- **The register**: no new independent audit reports (the 8-report family all closed by P318/P319, re-verified by P320's row-by-row pass); the P320 plan's §3 standing rows re-read (all owner-side or standing watches — unchanged); the live pillow check (PyPI latest 13.0.0 — the fix release STILL not shipped, L-06 stands); this session's OWN fresh-eyes audit of the P318+P319 code on NEW angles (the lock-ordering sweep, the re-pinned e2e specs' assertion honesty, the P318/P319 test families' own honesty, the vitest +17 rows' mock class, the endpoint-coverage sweep). The plan: `docs/REMEDIATION_PLAN_2026-12-28_P321.md` (validated against the codebase before execution).
- **A (MEDIUM — this session's own find, the r3-M-03 class on the P319 seam itself)**: the P319 review-figures capability (the REVIEWER certifies the FINAL figures at the review transition) was API-only — `useReviewGSTReturn` (the P10 wiring, pre-P319) posted `{}`, while the UI's own statutory surfaces (the reg-34 note "override Box 7 through the reviewed box-override path" + the LPA hint "adjust the difference in Box 7 via the box override with a reason") instructed operators to an operation the web app could not perform. Closed TDD (RED-first): the **ReviewFiguresDialog** (the 17 OVERRIDABLE boxes pre-filled with the row's CURRENT values from the detail — the derived 4/8/18/20 never render, the server re-derives them; the payload carries ONLY the changed boxes, the delta-certification semantics mirroring the backend's snapshot-delta trail; the ≥10-char evidence-reason gate; the submit disabled until ≥1 changed box AND the reason passes) + the **`useReviewGSTReturn` two-lane extension** (the plain string lane byte-identical — the P10 one-click callers unchanged; the payload lane carries `{boxes, override_reason}`) + the **"Certify figures" row action** on COMPUTED rows (the one-click plain Review stays the fast path beside it) + the vitest family (6 rows: the dialog's pre-fill/gates/delta-payload/cancel + the hook's two lanes).
- **A (the LIVE full-stack UI walk — the P320 LIVE-WALK lesson class)**: the REAL dialog submitted the certified Box 6 (50.00) through the running stack — the row flipped COMPUTED → REVIEWED, the detail echoed `box6=50.0000` + the server-derived `box8=50.0000` (the non-IGDS 18/20 pair correctly blanked — the P201 doctrine), the notes carried the computed-vs-reviewed delta; the negative probe answered the typed `reviewed_boxes_divergent` refusal on a deliberately divergent file-time tender (HTTP 400, the review-seam remedy named); the plain filing filed EXACTLY what the reviewer saw (FILED, `box6=50.0000`). The walk's drill row (2026-Q3, older than the demo org's 2029 period ladder — the e2e's own throwaway-period doctrine) stays as honest demo evidence: the retention floor (period_end + 5 years, trigger-derived, never writable) structurally closes the same-day purge — the P282 doctrine working as designed (a P321 lesson).
- **B (recurring — the standing environmental rows)**: the hooks-tier coverage pair on this tree — pre 76.06/75.36/75.72/61.7 vs the 79/79/79/66 pins, the same environmental drift band P320 measured (the pin NOT lowered, the drift carried honestly); the post-change measure recorded at cutoff. The pillow L-06 watch re-checked live: the fix release has STILL not shipped (PyPI latest 13.0.0).
- **D (the audit verdict — the backend VERIFIED CLEAN on the new angles, the third pass)**: the lock-ordering sweep (every GST-return lane takes exactly ONE row lock — `GSTReturn.objects.select_for_update()`; the create lane locks the Organisation first with the trigger's FOR UPDATE mirroring the same direction — no org↔return cycle anywhere); the re-pinned e2e specs (f5-statutory-notes + reports) read at source — every assertion matches the P319 posture; the P318/P319 test families honest (the segregation family's 9 rows, the supersession family's 4 rows, the drill battery's 3 pins); the vitest +17 rows' mock class honestly scoped (the contract risk closed by the P320 live walks + the API-level e2e); the endpoint-coverage sweep (every gst URLconf route carries an api-client builder with a UI consumer except the documented hint-only lanes — lpa-proposal + incidental-exempt — whose remedies the A row's dialog now performs).
- **The corpus re-pin**: the manifest P321/session_650 — 5327/1418/86/6831 (backend HOLDS; vitest +6); CHANGELOG 3.142.0; the version cells 3.142.0 (AGENTS/PAD) + ledgersg_SKILL 2.95.0 + CLAUDE 2.205.0 + the API guide 3.108.0's P321 addendum (the UI-reachability closure row — ZERO API-visible changes); the poster's P321 family; the README/AGENTS/PAD/DEPLOYMENT/TESTING/docker-family count cells + expect-lines; the dev-sandbox skill's P321 lessons (the drill-row FILED-permanence posture + the retention-floor lesson); 4 P321 screenshots (PIL-verified) under docs/screenshots/ (the Certify-figures dialog among them); the `.env.example` zero-drift sweep re-executed live at cutoff; the corpus pin families green after the re-pin (the 3 first-run pin rows — the poster cells detecting the new P321 plan file — green after the re-pin).
- **Gates re-established**: pytest **5327/0/0** (the definitive close-out; the two attempt-measures en route — the baseline run's 5324+3, the corpus pin family correctly detecting the new P321 plan file against the not-yet-re-pinned poster cells, and the first definitive run's 5323+4, four further unpinned count surfaces the initial re-pin pass missed [the z-sandbox runner's web expectation + docker/README's totals row + the poster's meta-description badge count + the p207 guide-head window widening 70000→72000 per the test's own documented in-step convention], all re-pinned and re-verified green); vitest **1418/1418** (174 files); tsc **0**; eslint **0**; ruff ×3 **0**; the mypy ratchets **0/0 (product) + 3428/3428 (tests)**; e2e **86/86** (the canonical full runner; the 87th consecutive mobile-nav no-Tailwind-v4-bug proof riding inside); the `.env.example` sweep **zero drift**.

## [3.141.0] — 2026-12-28 — P320: the evidence wave — the P318/P319 fresh-eyes audit VERIFIED CLEAN + the three un-walked F7/F8 flows' live full-stack closure + the hooks-tier coverage re-measure (the environmental drift carried honestly, the pin NOT lowered): backend 5327 (HOLDS — no code change, no new rows), vitest 1412 (holds), e2e 86 (the 86th consecutive mobile-nav no-Tailwind-v4-bug proof), badge 6825 (holds)

- **The register**: the 8 independent audit reports (the 4×2026-12-27 + the 4×2026-12-26 family) re-validated row-by-row against the CURRENT tree — every P318 and P319 fix re-verified in place, plus the older waves' spot re-verifications (r5's H-07 the banking headline, r5's M-02 the AR-only overdue census, r3's H-01 the supersession reversal's three-outcome disclosure) + the P319 plan's §3 standing rows re-read (all owner-side, unchanged) + this session's OWN fresh-eyes audit of the P318+P319 changes (the "rigorous audit of the recent remediation waves" the standing instruction demands). The plan: `docs/REMEDIATION_PLAN_2026-12-28_P320.md` (validated against the codebase before execution). **NO code change this wave** — the audit found no defect; every row below is recorded EVIDENCE, not a TDD lane.
- **A (MEDIUM — the live-verification gap on the P319/D flows, closed with evidence)**: the P319/D wave landed the four F7/F8 UI flows with full vitest families but only ONE live walk (the F7 request through the real UI, 201 — session 646); the OTHER THREE flows' mocks could not catch a live contract mismatch. This session's static parity re-verified the contracts first (the api-client URL builders match `apps/gst/urls.py`'s five routes byte-for-byte; the four dialog schemas match the four serializers' field names/bounds), then **the three flows walked live through the real HTTP stack**: the F7 deadline extension on the demo org's FILED F5 → F7 substrate (201 on the request, 200 on the extension, the disclosure echoed on the detail read — the new_deadline + the correspondence reason + the 14-day statutory window), the F8 creation + the retained-assets schedule (201 + 201 on add, 200 on delete, the schedule count verified before/after), and declare-final (the three statutory declarations POSTed, the declaration echoed on the detail read) + the typed negative probe (a divergent declaration answered `retained_asset_total_mismatch` — the refusal channel verified live). All green; the demo substrate cleaned after (the dereg date reverted, the drill's F8 removed — the demo tenant's own rows untouched). The three dialogs' own UI rendering is captured in the 4 P320 screenshots.
- **B (MEDIUM — the P319-registered environmental row, re-measured)**: the hooks-tier coverage ratchet on THIS session's tree (the P319 code now the pre-change baseline): lines 76.39 / functions 75.36 / branches 64.44 / statements 76.04 — ALL below the 79/79/66/79 pins, as last session (the pre-change tree fails the tier here too — an environment-class delta, not a regression; the pin NOT lowered; the CI gate reasoned not to run the coverage tier). The pillow CVE-2026-137940 watch re-checked live at PyPI: the fix release (13.1.0) has STILL not shipped — L-06 stands.
- **C (the corpus re-pin + the deliverables)**: the manifest P320/session_648 — 5327/1412/86/6825 (the counts HOLD — no new rows this wave); CHANGELOG 3.141.0; the version cells 3.141.0 (AGENTS/PAD) + ledgersg_SKILL 2.94.0 + CLAUDE 2.204.0 + the API guide 3.107.0 (the P320 addendum: the three live-walked flows' evidence rows); the poster's P320 family; the README/AGENTS/CLAUDE/PAD/DEPLOYMENT/TESTING/docker-family count cells + expect-lines (all hold — the count-narrative rows gain the P320 wave label); the dev-sandbox skill's P320 lessons (the live-walk class: the vitest mock cannot catch a live contract mismatch — walk the flow through the real stack before claiming the closure); 4 P320 screenshots (PIL-verified) under docs/screenshots/ (dashboard desktop, GST desktop with the extended-deadline row, the F7 request dialog, the mobile nav open at 375×812); the `.env.example` zero-drift sweep re-executed live at cutoff; worklog + session_648; the commit + the push via the SSH wrapper.
- **D (the audit verdict — VERIFIED CLEAN, the baseline statement for the next wave's register)**: this session's fresh-eyes audit of the P318 + P319 changes found NO defect. The evidence (every seam read at source this session, every gate executed): the review seam (`review_return` + `GSTReturnReviewSerializer` — the early box-name allow-list lane before the row lock, the ≥10-char override_reason gate with boxes, the computed snapshot taken BEFORE the reviewer's figures apply, the shared `_validate_override_box_value` helper lifted from the file lane byte-identically, the derived-identity parity — box4/box8 re-derive + `_derive_igds_boxes`' 18/20 pair, the SAME four the file lane recomputes, the IGDS refusal and the negative gate mirrored, the notes evidence trail with the computed-vs-reviewed deltas); the file-time refusal (`reviewed_boxes_divergent` — the gate ORDER verified at source: stale-computation gate → the P108 review gate → the P319 divergence refusal → the P125 legacy-fallback gate → the apply loop; Decimal VALUE-equality never representation; the refusal message names the review-seam remedy); the zero-basis warning (the serializer's condition — residual > 0 AND rate is None — equals the compute-time log's); the SR-rate derivation (`_sr_rate_at` — org-scoped rows win over system rows via nulls_last, latest effective_from within the effective window; the 9% literal survives only as the no-code fallback); the tv bool guard (isinstance refused typed BEFORE the int() coercion); the drill battery (the 11 dimensions' normalisation queries, the table_grants GROUP BY on explicit columns, the app-role count==0 assertion on both volumes); the frontend (the four dialogs' zod schemas, the five URL builders, the row-action gates, the `[orgId, "gst"]` invalidation prefix); the same-class sweep (`amend_return` takes NO boxes, the F7 proposal lane is a PURE read, `retained_asset_declaration` is a JSONField).
- **Gates re-established on the untouched tree**: pytest **5327/0/0** (the definitive suite, PGBIN_PSQL seam set); vitest **1412/1412** (172 files); tsc **0**; eslint **0**; ruff ×3 **0**; the mypy ratchets **0/0 (product) + 3428/3428 (tests)**; e2e **86/86** (the canonical full runner; the 86th consecutive mobile-nav no-Tailwind-v4-bug proof riding inside); the `.env.example` sweep **zero drift**.

## [3.140.0] — 2026-12-28 — P319: the P318-registered rows executed — the segregation product-shape (the review seam's figures payload + the file-time divergence refusal), the parity drill's app-role battery, the zero-basis apportionment warning, the F7/F8 UI-flow closure, the hardening batch (the tv bool guard + the F8 SR-rate derivation + the axe family): backend 5327 (+16 the P319 rows + 5 corpus re-pin rows re-measured), vitest 1412 (+17), e2e 86 (holds), badge 6825

- **The register**: the P318-registered rows executed (the "full segregation product-shape registered next wave" carry) + the re-validated carried rows from the four 2026-12-27 audit reports (r2's M-01 drill battery, r3's M-02 zero-basis warning, r3's M-03 UI closure, r4's L-03 tv guard, r3's I-03 rate literal, r3's L-02 axe rows). The plan: `docs/REMEDIATION_PLAN_2026-12-28_P319.md` (validated against the codebase before execution). The codebase register closed TDD:
- **A (HIGH — the P318-registered segregation product-shape, r3's M-01 deepened)**: the reviewer now certifies the FINAL figures — `POST /gst/returns/{id}/review/` accepts the optional `{boxes, override_reason}` body (the same per-box validation the file lane carries; override_reason ≥ 10 chars required with boxes; the derived identities re-derive under the review's own write; the pre-apply computed snapshot rides the delta trail), and `file_return` with boxes on a COMPUTED (never-reviewed) return now REFUSES with the typed 400 `reviewed_boxes_divergent` — the pre-P319 shape let the filer write figures the reviewer never saw (the segregation gap the override_divergence disclosure merely narrated). The REVIEWED lane with boxes is byte-identical to the P318 shape (the disclosure continues). The re-review loop: a recompute on a REVIEWED row returns it to COMPUTED and the review re-stamps. The new `test_segregation_refusal_p319.py` family (9 rows) pins the refusal, the review-with-boxes happy path, the re-review loop, the reason gate, the plain-review control; the P318 c1 family re-pinned to the refusal posture; the p99/p14/p108/p125 families re-measured.
- **B (MEDIUM — r2's M-01, the parity drill's advertised-but-never-exercised app-role probes)**: the populated-upgrade drill's docstring advertised app-role probes that never ran. The drill now executes the app-role battery: the RLS refusal probe (a `set role ledgersg_app` write answers the typed refusal) + the table-grants dimension under `set role ledgersg_app` (zero rows — the least-privilege contract), beside the dimension breadth 9 → 11 (the table-grants + table-privileges dimensions). The new `test_drill_battery_p319.py` family + the p313 family re-pinned.
- **C (MEDIUM — r3's M-02, the zero-basis apportionment lane)**: a return with residual input tax but NO supplies apportioned NOTHING (rate None) with no disclosure — the operator could silently read "no basis" as 0% recovery. The serializer's `warnings` list + the compute-time `[f5-compute]` log line now disclose the no-attribution-basis lane (the named remedy: the box-override lane with workings, or wait for a period with supplies). The new `test_zero_basis_apportionment_p319.py` family.
- **D (MEDIUM — r3's M-03, the F7/F8 UI-flow closure)**: the four backend seams that had NO frontend caller gain full UI flows on the reports page — the FILED row's "Request F7" (the reason dialog, ≥1 char — the evidence trail), the F7 row's "Extend deadline" (new_deadline + correspondence reason), and the F8 row's retained-assets schedule dialog (list/create/delete) + "Declare final" (the three explicit statutory declarations). The four new dialogs (`f7-request-dialog.tsx`, `f7-deadline-dialog.tsx`, `retained-assets-dialog.tsx`, `declare-final-dialog.tsx`) + the `use-reports.ts` hooks + the api-client URL builders. The vitest families: the hooks' mock-api tests + the dialogs' render tests (+17 rows with the E3 family). The F5 lifecycle walked live through the full stack this session: compute → review → file via the API, then the F7 request dialog through the UI (201 — the F7 DRAFT row landed with the 14-day window).
- **E (the hardening batch)**: E1 (r4's L-03) the tv bool guard — a signed token with `tv: true` (bool is an int subclass; `int(True)` = 1) answered epoch-1 instead of the typed `access_revoked` refusal; the guard lands before `int()`. The new `test_bool_tv_guard_p319.py` family. E2 (r3's I-03) the F8 retained-asset deemed-tax rate now DERIVES from the SR tax code in force at the return's tax point (the seeded rate history 0.07/0.08/0.09; the 9% literal survives only as the no-code fallback, disclosed in the test). The new `test_f8_rate_derivation_p319.py` family. E3 (r3's L-02) the axe batch — the org switcher's + the breach-log button's accessible names now CONTAIN their visible text (WCAG 2.5.3 label-content-name), and the card-title primitive renders `<h2>` (the systemic h1→h3 heading-order skip closed — every dashboard page's h1 followed card h3s with no h2); the live axe sweep re-run green on settings/dashboard/reports (0 violations, wcag2a/2aa/21a/21aa/22aa). E4 (r3's L-07) validated NO-ACTION (the rung scripts' resolution chains carry the portability contract). E5 (r3's L-06, the pillow CVE) stays the standing dependency watch.
- **F (the corpus re-pin + the deliverables)**: the manifest P319/session_646 — 5327/1412/86/6825; CHANGELOG 3.140.0; the version cells 3.140.0 (AGENTS/PAD) + ledgersg_SKILL 2.93.0 + CLAUDE 2.203.0 + the API guide 3.106.0 (the P319 addendum: the review payload + the refusal + the warning + the rate derivation + the UI closures); the poster's P319 family; the README/AGENTS/CLAUDE/PAD/DEPLOYMENT count cells; the docker family's expect-lines; the dev-sandbox skill's figures + the env-seam lessons; 4 P319 screenshots (PIL-verified) under docs/screenshots/; the `.env.example` zero-drift sweep re-executed live (backend 47 config() reads ⊆ 48 template keys, web 1 ⊆ 2 — SWEEP OK) + the knob note (the env-level test/docker trio documented); the 85th consecutive mobile-nav no-Tailwind-v4-bug proof (the live agent-browser verification, 375×812, the nav-open shot DOM-verified); the p216/p213/p228 corpus pins re-aimed (incl. the inherited v1.2.103→v1.2.104 literal residual); worklog + session_646; the commit + the push via the SSH wrapper.

## [3.139.0] — 2026-12-27 — P318: the four 2026-12-27 independent audit reports' register — the F7 supersession's own reversal (the double-post closed), the ORM RESTRICT mirrors (PROTECT), the override-divergence disclosure, the 1.2.102 fresh-boot seed row (THE RUNG: v1.2.103 → v1.2.104): backend 5306 (+11 named + 2 lint-gate rows), vitest 1395 (holds), e2e 86 (holds), badge 6787

- **The register**: FOUR new independent audit reports (`2026-12-27_{1,2,3,4}`) landed, all validated at source against the P317 tree. The cross-report consensus owner-side rows (C-01/C-02/C-03 the key-custody/history/runbook family, H-01 the dev mirror, H-02/H-03 the InvoiceNow cohorts) stay owner-side by the standing instruction (the z_sandbox dev/demo env is intentional). The codebase register closed TDD:
- **A (HIGH — r3's H-01, the F7 supersession double-post)**: the supersession block in `file_return` marked the source AMENDED but NEVER reversed the source's apportionment journal while the F7's own filing posted its own entry — ledger 1600 carried BOTH (r3's live exhibit: Box 7 27.00, ledger net 36.00, 2× 9.00 journals; F5→F7→F7 would triple-post). The block now reverses the source's entry INSIDE the filing transaction, riding the SAME §11e override-pair + disarm shape the amend seam carries (the P316 pattern), disclosing the outcome on the F7's declaration (`supersession_reversal`: the landed entry_id, or the typed skip reason; the F7's filing never blocks — the statutory act is its own). The new `test_f7_supersession_reversal_p318.py` family (4 rows) pins the ledger equality (∑GL(1600) == the F7's Box 7), the F5→F7→F7 never-triple-post exhibit, the disclosure, and the no-apportionment skip lane.
- **B (HIGH — r1/r2/r4's H-04 + r3's H-05, the ORM CASCADE mirrors)**: the v1.2.103 rung moved the DDL org FKs of `gst.threshold_snapshot` + `banking.bank_transaction` (+ `journal.entry`) to ON DELETE RESTRICT, but the Django mirrors kept `on_delete=CASCADE` — Django's collector deleted the statutory evidence BEFORE the DB restriction fired (r1's dynamic proof: the threshold-only org deleted both rows silently; our own b3 reproduction: the journal cascade reached the immutable-line trigger mid-delete). All three mirrors move to the P282 "ORM RESTRICT mirror" PROTECT convention (`retained_asset`/`gst_return`/`settlement_allocation`/`invoice_document` already carried it). The new `test_orm_retention_p318.py` family (4 rows) pins the threshold-only-org, bank-feed-org, and journal-org refusals + the clean-org control.
- **C (MEDIUM — r3's M-01, the override divergence)**: the filed declaration gains the `override_divergence` block — which boxes moved vs the row's REVIEWED figures, who reviewed, who filed (the operator-visible audit trail on the segregation gap; r3's exhibit: reviewer saw Box 6 = 90.00, filer filed 0.00). The new `test_override_divergence_p318.py` family (3 rows) pins the divergent lane, the confirming lane (diverged=False), and the plain-filing control (no block). The full segregation-of-duties product shape (store overrides pre-review + attest-hash + refuse at filing) is registered for the next wave.
- **D (LOW — r3's L-01, the fresh-boot seed gap)**: the schema block commented "the v1.2.102 fresh-boot seed" INSERTed 1.2.103 — a fresh boot's rung ledger skipped the 1.2.102 row entirely (validated live on this session's own fresh load; the E111 numeric-tuple gate was silent either way). THE RUNG v1.2.104 inserts the missing 1.2.102 FRESH-BOOT row + the 1.2.104 FRESH-BOOT row; the banner pair re-pins; the E111 seed-chain pin lands (2 rows); six version-cell test sites re-pin 1.2.103→1.2.104. A seed-row insert moves neither the object nor the policy count — the census HOLDS 48/158.
- **E (MEDIUM — r1/r4's M-02, the vitest race)**: `providers-index.test.tsx` mounted `<Providers>` without mocking the api client and without awaiting the mount-time `checkSession` — on scheduling-dependent hosts vitest exited 1 on unhandled `window is not defined` rejections (r1's verified full-suite exit-1). The composition test gains the sibling family's own deterministic mock + the settled wait. Not a suppression: the unhandled-rejection failure mode stays armed.
- **F (MEDIUM — r1/r4's M-03 + this session's own a3 reproduction, the portability trio)**: (i) the populated-parity drill's `_psql` joins the tests' own PGBIN_PSQL precedence (the knob never reached the drill — a host without psql on PATH answered SystemExit(2) mid-test; this session's own baseline reproduced it); (ii) the d2c sanitized PATH uses a guaranteed-empty tempdir, never `/usr/bin:/bin` (a host with the client installed answered the credentials refusal, not the typed exit 2); (iii) the DSN parity loader pops TEST_PG_PORT alongside TEST_PG_HOST.
- **G (the mirror-env commits' own validation)**: `c33dad27`'s period_lock rename (`locked` → `is_locked`) validated cosmetic (the a2b/p235 rows pass unchanged); the container env repairs (SECRET_KEY strong-override + GIT_CONFIG safe.directory) match log_16's mirror run (5293/0 container-side). No action — carried in the record.
- **Backend 5293 + 11 named + the 2 p160 lint-gate rows re-measured = **5306** (the three new families: 4 + 4 + 3; the definitive end-of-wave suite measured 5306/0/0); the corpus re-pin: the manifest P318/session_644, version cells 3.139.0 (AGENTS/PAD) + ledgersg_SKILL 2.92.0 + CLAUDE 2.202.0 + API guide 3.105.0, the poster's P318/1.2.104 family, the z-sandbox/dev-sandbox labels, the README/AGENTS/CLAUDE/PAD/DEPLOYMENT count cells, worklog + session_644.
## [3.137.0] — 2026-12-27 — P317: the P316 register's own self-audit — the C1 disarm verified clean on all lanes; the lost C2 half landed (b1's false claim reworded); 3 stale corpus cells synced; the poster's P315 label fixed: backend 5293 (holds), vitest 1395 (holds), e2e 86 (holds), badge 6774

- **The audit register**: the remote's only new commit was session_641.md — no new independent audit reports. The P316 own-changeset fresh-eyes audit verified the C1 disarm CLEAN on every lane (the normal lanes disarm inside the savepoint; the exception lane's rollback cancels arm+disarm; no other production code arms the pair; the c1/c1b fixtures schema-valid, no cross-test ordering; the badge arithmetic 5293+1395+86=6774 exact) — and found 5 defects, all closed this wave.
- **D1 (the lost half of P316/C2)**: the first b1 re-wording script asserted on the b1c anchor and aborted BEFORE the write — the b1 docstring + assertion still carried the false "(without the pair the INSERT was refused check_violation)" claim. Landed now: the honest claims (the past-period fixture's today-first candidate passes the trigger on its own; the pair's own DB-layer arm is the c1 family's proof). Zero false claims remaining in the file; the tests stay green.
- **D2**: the CHANGELOG 3.136.0 C2/C3 bullet's "b1/b1c re-worded" overclaim — true now that D1 landed.
- **D3**: the 3.136.0 re-pin bullet's trailing summand 5290+1=5291 → 5292+1=5293 (internally consistent with the amended manifest parenthetical).
- **D4**: worklog Session 640's stale re-pin line 5291/6772 → 5293/6774.
- **D5**: the poster's visible "remediation plan (P315)" label vs the P316 href — the label + the whole wave-cell family now P317 (label, hrefs, sprint tiles, prov rows; counts hold 5293/6774).
- **No new tests** (the wave is docstring/cell honesty — the counts hold); the corpus re-pin: the manifest P317/session_642, version cells 3.137.0 (AGENTS/PAD) + ledgersg_SKILL 2.91.0 + CLAUDE 2.201.0, the z-sandbox/dev-sandbox labels, worklog + session_642.

## [3.136.0] — 2026-12-27 — P316: the P315 register's own self-audit — the override pair's DISARM at the seam's block end (the SET LOCAL scope leak closed), the honest test docstrings, the manifest's stale-by-one closed: backend 5293 (re-measured — the baseline 5291 + the wave's own c1/c1b pair), vitest 1395 (holds), e2e 86 (holds), badge 6774

- **C1 (HIGH — the override scope leak)**: the P315 comment claimed "The GUC reverts with the savepoint" — FALSE on the success/no-apportionment lanes: `set_config(..., true)` is SET LOCAL (lasts to the END of the transaction; RELEASE SAVEPOINT does not cancel it), so the §11e pair stayed ARMED for the rest of the request transaction — a latent bypass for any future journal write, plus PERIOD_LOCK_OVERRIDE evidence attributed to the amend ticket. The seam now **DISARMS the pair at the with-block end** (the tight local invariant, independent of the outer transaction's later work). Proven at the DB trigger's own arm by the new c1 family: the ARMED pair carries a locked-window INSERT; the DISARMED pair is refused `check_violation`; the post-amend fresh write is refused.
- **C2/C3 (the honest docstrings)**: the P315 b1/b1c test docstrings re-worded — the past-period fixture's today-first candidate passes the DB trigger on its own (the pair's own DB-layer arm is the c1 family's proof); b1c's refusal is the app guard's (assert_not_gst_locked at create_entry), not the DB trigger's.
- **C4 (the manifest's stale-by-one)**: the P315 cell said 5290 but the definitive suite measured 5291 (P314's own count was 5288, its cell said 5287; +3 the P315 family = 5291). Re-measured: the manifest **5293**/badge **6774** (the baseline 5291 + the c1/c1b pair — the definitive end-of-wave suite), all derived cells in-step (the drift was structurally invisible — the pin families compare doc cells to the manifest, not to the suite).
- **C5 (standing note)**: the success lane's enrichment save fires a second `trg_audit_gst_return` audit row (one amend → two gst.return rows) — house style (the skip lane has the identical shape; no Django signals exist anywhere); the row is the change-log's own truth. No change.
- **C6 (cosmetic)**: the P315 B2 elif body's one-extra-level indent.
- **The corpus re-pin**: the manifest (5293/6774/P316/session_640), the version cells 3.136.0 (AGENTS/PAD) + ledgersg_SKILL 2.90.0 + CLAUDE 2.200.0, the poster's sprint/prov/foot cells + plan links → P316, all count rows in-step (README/AGENTS/PAD/hostinger/DEPLOYMENT/TESTING/docker family/runner expect-lines + the hostinger summand 5292+1=5293), worklog + session_640.

## [3.135.0] — 2026-12-27 — P315: the P314 register's own self-audit + the outstanding ratchet closure — the §11e override pair at the amend seam (the DB layer's period-lock trigger has no exemption concept), the success lane's disclosure, the drill's literal 23503: backend 5287 → 5290, vitest 1395 (holds), e2e 86 (holds), badge 6768 → 6771

- **The outstanding item closed first**: the tests-tree mypy ratchet's +2 drift (3430 > the pinned 3428 — the P313 drill test's `failing_probe_run` lacked annotations + the import/return Any) → 3428/3428 GREEN again, no re-pin needed (the honest shrink held).
- **B1 (HIGH — the fresh-eyes finding)**: the P314 app-layer `exclude_return_id` exemption admits at the guard and is DEFEATED at the DB layer — `core.enforce_gst_period_lock` (BEFORE INSERT on journal.entry) has no exemption concept; the walk's period_end candidate always sits inside the row's own FILED/AMENDED window → the INSERT was refused `check_violation` → the catch-all labelled it `posting_error`. The amend seam's statutory reversal now rides the **§11e GUC override pair** (transaction-scoped `set_config('ledgersg.period_lock_override','on',true)` + the ticket `amend:<return>:<reason>`, the app's own RLS-tenant precedent): the ticket gate fail-closed, the `PERIOD_LOCK_OVERRIDE` audit row emitted (the P131 attribution doctrine — a legitimate correction distinguishable by record), the GUC reverting with the savepoint.
- **B2 (the behavioral proof + the disclosure gap)**: three behavioral tests (the original `GST_APPORTIONMENT` entry `is_reversed=True` after amend; the audit row exists; an unrelated manual writer into the locked window still refused) — and the exposed gap closed: the SUCCESS lane now discloses `apportionment_reversal: {posted: true, entry_id, entry_date}` in the amendments trail (the P312 doctrine: operator-visible on EVERY lane, never silent on the happy path).
- **B3/B5 (cosmetic)**: the `exclude_return_id` kwarg indent; the per-DB REFUSED verdict now prints to stderr (the aggregate's own channel — an operator grepping stderr sees the whole refusal).
- **B4**: the populated-upgrade drill's refusal probe runs with `PSQL_ERROR_VERBOSITY=verbose` — the SQLSTATE 23503 is now LITERALLY observable (the P314 match rode the message-text arm; the "23503 observed" claim was overstated). The drill re-executed LIVE: PARITY exit 0.
- **The corpus re-pin**: the manifest (backend 5287 → **5290** (+3 the P315 behavioral family), badge 6768 → **6771**, wave P315, session_log session_638), the version cells 3.135.0 (AGENTS/PAD) + ledgersg_SKILL 2.89.0 + CLAUDE 2.199.0, the poster's sprint/prov/foot cells + plan links → P315, all count rows in-step (README/AGENTS/PAD/hostinger/DEPLOYMENT/TESTING/docker family/runner expect-lines), worklog + session_638.

## [3.134.0] — 2026-12-27 — P313 + P314: the P312 self-audit register and the P313 self-audit register — the populated-upgrade drill's own truth, the applier verdicts, the apportionment/amend mirrors, the coverage envelope, and the corpus re-pin: backend 5278 → 5287, vitest 1395 (holds), e2e 86 (holds), badge 6759 → 6768

- **P313 (the P312 own-changeset fresh-eyes audit — no new independent reports; 12 raised, 8 landed, 4 closed as nits)**: Wave A the drill's own truth (the baseline resolves to the ELDEST pickaxe hit whose header READS v1.2.102 — the previous newest-hit named the removal hit and the drill compared fresh-vs-fresh, a tautological PARITY; the population carries the rung's own RESTRICT families; a failed catalog probe never answers PARITY; the temp-file leak closed) — LIVE EXECUTION PARITY exit 0; Wave B the refused-verdict handling; Wave C the reversal walk + the verbatim skip cause + the single amendment record; Wave D the coverage envelope's URL semantics + the CI psql install.
- **P314 (the P313 own-changeset fresh-eyes audit — 7 raised, all validated)**: A1 the refused lane NEVER stamps (the fall-through stamped both databases on a damaged volume — the p294 precedent's SystemExit(1)); A2 the amend seam's reversal walk passes the return's OWN id as the lock exemption (the row being amended is BY DEFINITION the covering row — its own window never blocks its own statutory reversal; every OTHER covering row still refuses) — threaded through period_lock/journal_service create_entry+create_reversal; A3 the drill's bank_transaction population seeded its bank_account source (a zero-row INSERT..SELECT was a silent no-op) + the population is ASSERTED; A4 the RESTRICT refusal probe verifies the FK violation 23503 (an infra failure is exit 2, never PARITY); A5 the coverage envelope's page links are RELATIVE (the P201 authority-leak doctrine — build_absolute_uri baked the serving Host); A6 the stale lane pin re-aimed at the posting_refused: format.
- **The corpus re-pin (the P313 registered follow-up, executed)**: the poster's sprint/prov/foot cells P312 → P314 (the latest plan's own commit), the manifest counts re-measured (backend 5278 → 5287, badge 6759 → 6768), the version cells 3.133.0 → 3.134.0 (AGENTS/PAD) + ledgersg_SKILL 2.87.0 → 2.88.0 + CLAUDE 2.198.0 (from 2.197.0), the CHANGELOG entry, worklog + session_635/session_636.

# Changelog

## [3.133.0] — 2026-12-27 — P312: the P311 register executed — the rung applier's own truth (the twin-source guard + the stamp argv), the apportionment posting's honest lanes, THE RUNG v1.2.103 (the statutory-evidence org-FK RESTRICT), the robustness truths, and the populated-upgrade parity drill: backend 5265 → 5278, vitest 1395 (holds), e2e 86 (holds), badge 6746 → 6759

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-27_P312.md`; the P311 plan's §0 register re-validated at HEAD `1a1d16ad` — every row personally re-verified at source this session: the H-1 guard executed first-hand (it raised), the M-1/L-2 lanes traced at `return_service.py` + `apportionment_service.py`, the org-FK targets read at `database_schema.sql`, the 29 port-literal sites censused, the break-glass Textarea read; plus the 2026-12-23 audit family's still-present validated residue — the coverage GET unpaginated, the empty/degraded dashboard key gap, the isdigit family, the corpus literal residue — every row source-verified): P311 was plan-only; this wave executed its Waves A-F plus the two repo-side 12-23 rows folded in.
- **Wave A — the rung applier's own truth (H-1)**: `apply_p310_rung.py`'s twin-source guard aborted on EVERY invocation — `_RUNG_DDL`'s NOTICE split over two adjacent SQL literals vs the schema's single literal (executed first-hand: GUARD-RAISES at HEAD; the live DBs carried the rung — the SCRIPT was dead-on-arrival for existing databases, the exact migration path it exists for). The fix: the single-literal NOTICE (byte-identical to the schema's §13 block, the per-line-strip + em-dash normalization widened in-step) + the stamp-call's `--rung-version` argv restored (the temp reference's own finding — the env-only form). The applier re-executed live: applied + stamped on both databases. The family test `test_rung_applier_guards_p312.py` (3 rows) pins the guard passes at HEAD + the family sweep + the argv form.
- **Wave B — the apportionment posting's honest lanes (M-1 + L-2)**: the posting moved ABOVE `gst_return.save()` (the self-lock dies by ordering — a lock query never sees the row being filed), the entry date walks the candidates `[today, period_end]` (the early/out-of-order filing lane posts dated the period END — the candidate walk catching the repo's own `common.exceptions.ValidationError`), the posting rides its own savepoint (a DB-level failure rolls back to the savepoint — the filing transaction stays usable, L-2), and every skip lane is OPERATOR-VISIBLE: `filing_declaration.apportionment_gl` carries `{"posted": true, entry_date, entry_id}` or `{"posted": false, "skip_reason": "degenerate_pool"|"no_open_fiscal_period"|"posting_error"}` (M-1 — the never-silently-skip doctrine; the module's own promised GL note finally lands). The amend seam mirrors the disclosure in the amendments trail (`apportionment_reversal`). Tests `test_apportionment_lanes_p312.py` (5 rows: b1 the out-of-order lane posts dated period_end, b2 the degenerate pool discloses, b3 the savepoint lane, b4 the amend disclosure, b5 the happy-path control) — the P310 reconciliation gate stays GREEN (5/5, the standing invariant).
- **Wave C — THE RUNG v1.2.103 (the statutory-evidence org-FK RESTRICT)**: `gst.threshold_snapshot` + `banking.bank_transaction` org FKs CASCADE → RESTRICT (the ADR-P182 turnover evidence + the imported bank-feed evidence; an org with statutory rows refuses deletion — the p286 journal.entry + p294 banking.payment precedents; the census HOLDS 48/158 — the FK-action move is census-blind). The schema file's FK lines + the §13 rung block + the VERSION CHANGELOG row + `scripts/apply_p311_rung.py` (the single-literal guard from birth) + the docker-initdb/health-contract mirrors in-step (the `verify_p312_rung_or_die` probe + the P312_RESTRICT_SQL probe). THE RUNG applied + stamped on both databases (the applier executed live this session). The version banners re-pinned 1.2.102 → 1.2.103 across the test tree (the established family) + the corpus cells.
- **Wave D — the robustness truths (+ the 12-23 family's actionable residue)**: **D1** the restore runbook's fail-closed rewrite (restore into FRESH names + `ON_ERROR_STOP=1` + the verification pass + the switch-and-drop — the live databases never dropped before the replacement is proven); **D2** the port seam (`pg_test_port()` in `tests/_pg_seams.py` — `TEST_PG_PORT`, the empty-knob doctrine; the live DSN call-sites re-pointed across the test tree); **D3** the break-glass Textarea's visible label + id; **D4** the `isascii` digit hardening at the 4 sites (the Arabic-Indic digit class refuses); **D5** the parse-guard's `UnicodeDecodeError` arm (a binary tests file answers a clean verdict); **D6** the empty/degraded dashboard's `bills_overdue` key parity; **D7** the `_field_error_summary` list-of-dicts branch (the `lines[0].unit_price` leaf walk); **D9** the `CaptureQueriesContext` budget pin on the bank-list seam (I-3); **D10** the coverage GET's additive `?limit=&offset=` envelope (the 12-23 M-04/M3/CON-M3 row); **D11** the audit-corpus literal scrub (the dev `SECRET_KEY` literal family redacted). `temp/` deleted (the reference salvaged into the Wave A fix; the root census pin closes).
- **Wave E — the populated-upgrade parity drill (M-03)**: `scripts/populated_upgrade_parity.py` — a populated volume at the PREVIOUS rung (extracted from git history) + the representative statutory rows upgrades through the applier chain to the fresh schema's shape (the catalog dimensions: tables/columns/policies/constraints + the postconditions). **Executed live this session: PARITY (exit 0)** — the populated v1.2.102 volume upgraded to the fresh v1.2.103 shape through `apply_p311_rung.py`. The CI mirror: the `populated-upgrade-parity` job in `.github/workflows/ci.yml` (full-history checkout — the baseline ref needs git history; the postgres:17 service; statically validated — the runner cannot execute here). The full v1.2.89 replay (the audits' 18-scenario class) stays REGISTERED as the CI-lane follow-up — the honest scoping the drill's own first execution demanded (the era scripts' pre-flight refusals ARE the populated-upgrade failure mode the drill exists to catch).
- **Wave F — the corpus + the deliverables**: the 5-shot screenshot set (login/dashboard/banking at 1280×720 + the mobile pair at 375×812, PIL-verified md5-unique); the `.env.example` zero-drift sweep (48 backend vars + the web set — every var verified used; DJANGO_SETTINGS_MODULE in manage.py/wsgi/asgi); the vitest + tsc definitive runs; the corpus re-pin (the manifest counts re-measured, the version cells 3.133.0 (AGENTS/PAD) + ledgersg_SKILL 2.87.0 + CLAUDE 2.197.0, CHANGELOG 3.133.0, the poster + sprint label P310 → P312 + plan links, the docker family's v1.2.103 rows, DEPLOYMENT's expect line + the §13 ladder row v1.2.103, the API guide's 3.101.0 + the P312 Addendum, worklog + session_632); the deliverables the session's own mandate added: DEPLOYMENT's P312 revision header, the sandbox SKILL's fresh-figures row, the backend Docker family's v1.2.103 mirrors, the docker/ z-dev-sandbox family's P312 brief.
- **The gate matrix (the definitive runs)**: pytest **5278/5278 zero-skip** (the bare invocation — the run ladder: the wave's changes + the corpus re-pin walk); vitest **1395/1395 (170 files)**; tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3428/3428 (tests — the ratchet holds; the two union-attr rows the UnicodeDecodeError arm introduced fixed in-step, the baseline re-verified at 3428) · census **48/158 both DBs at v1.2.103** (the FK move is census-blind; the rung stamp verified) · the populated-upgrade drill **PARITY** · the mobile-nav 11-point probe **11/11 — the 78th consecutive no-Tailwind-v4-bug proof** (live at 375×812 through the real UI login, executed pre-change on the freshly rebuilt sandbox); screenshots PIL-verified 5/5 md5-unique.
- **The corpus re-pin**: the manifest (backend **5278**, web 1395, e2e 86, badge **6759**, wave P312, session_log session_632 + the P312 note ahead of the P310 history), the runner expect-lines, the version cells 3.132.0 → **3.133.0** (AGENTS/PAD) + ledgersg_SKILL 2.86.0 → **2.87.0** + CLAUDE **2.197.0** (from 2.196.0), the poster's sprint label P310 → **P312** + the plan links + the foot-prov, the docker family's v1.2.103 rows + the P312 upstream brief, DEPLOYMENT's expect line + the §13 ladder row v1.2.103, the API guide's **P312 Addendum** (four consumer-visible changes: the apportionment GL disclosure + the coverage pagination + the dashboard key parity + the nested-message leaf walk), worklog + session_632.

## [3.132.0] — 2026-12-27 — P310: the five 2026-12-26 audit reports' repo-side convergence — the revocation backstop (tv/sid required), the production key denylist, THE RUNG v1.2.102 (the apportionment's GL counterpart), and the display/document truths: backend 5238 → 5265, vitest 1394 → 1395 (170 files), e2e 86 (holds), badge 6718 → 6746

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-26_P310.md`; the five NEW independent audit reports that landed after P309 — `Independent_Code_Review_Audit_Report_2026-12-26_{1..5}.md`, commits `bbef4e52` → `5bfd09d5` — deduplicating to one root-cause set, EVERY repo-side row personally re-verified at source this session (file:line + the live probe where the audit claimed one: the H-02 chain reproduced end-to-end from the RS seed flags through the F5 compute to the absent journal; the L-01 ErrorDetail repr leak confirmed live on the demo org; the H-01 wrong-tv-401 vs omitted-claims-200 local-stack proof exactly as the source reads); plus the standing mandate's channel-1 fresh-eyes subagent audit over the P309 changeset `a3028826` — HOLDS behaviorally, 7 findings, 3 actionable; plus the P309 register's standing rows re-validated: rule 4's shape narrowness stays standing-registered; the UnicodeDecodeError parse-guard lane stays registered-not-implemented — both dispositions unchanged): **H-01 (r4/r5)** the tokens-without-tv/sid skip the epoch + logout-lineage revocation (`authentication.py:130,160` — `if tv is not None:`); **C-01 repo-side** the production denylist misses the published literals (the runner's 63-char `Z_SANDBOX_SECRET_KEY` fallback passes the E097 boot gate's three arms); **H-02 (r4; H-03 r5)** the F5 apportionment grows Box 7 with NO GL counterpart (r4's live exhibit: ledger 180 vs Box 7 264.60 — exactly the apportioned 84.60; no apportionment journal exists anywhere); **H-03 (r4; H-07 r5)** the Banking card headlines the OPENING balance (the serializer carries no current-balance field); **M-01 (r4/r5)** the tax-invoice PDF prints "UEN: None" when the org has no UEN; **M-02 (r4; r5's M-01 pair)** a full tax invoice > S$1,000 can be issued with no SUPPLIER address (the P129 gate checks the CUSTOMER side only); **M-03 (r4; M-02 r5)** "invoices overdue" counts supplier bills (the receivables-framed card); **M-05 (r4; M-03 r5)** `_journal_cash_magnitude` queries bank accounts per allocation and never nets transfer legs (a bank-to-bank transfer counts as cash paid); **L-01 (r4; L-02 r5)** the validation envelope leaks `ErrorDetail(...)` reprs (confirmed live); **A-1/A-2/A-5 (the fresh-eyes residue)** the dead `ENV_DICT_FILES` list, the seam-call exemption's DSN-guard asymmetry, the runbook's stale 5233 rows (the corpus fossil class recurring). The mirror dev-status family IGNORED by design (the z_sandbox dev/demo environment per the owner's standing instruction); the owner-side rows (credential history, branch protection, secret scanning) stay registered owner-side; the InvoiceNow ruling family stays registered; M-06 coverage_position's bounded-batch row stays REGISTERED with its measurement.
- **Wave A — the authentication hardening (H-01)**: `get_user()`'s two gates become unconditional — a validated access token whose payload carries NO `tv` or NO `sid` answers the typed 401 `access_revoked` ("Session token missing required claims; sign in again."). The refusal is fail-closed on every lane (missing, non-numeric `tv`, non-string `sid`); the P243/P251 "a missing claim keeps the legacy semantics" doctrine is RETIRED (the platform's every mint stamps both claims — a claimless token is either a pre-rung mint past its hour TTL or a foreign coin). The pins re-aimed in-step (the doctrine reversal TDD RED-first: p243's missing-tv rows + p251's missing-sid row assert the NEW refusal) + the new required-claims family (a claimless mint at `/auth/me/` answers 401 on both the tv-less and sid-less variants; the platform mint's epoch-bump inertness control).
- **Wave B — the production key-custody gate (C-01 repo-side)**: `_KNOWN_DEFAULT_KEYS` gains the published-literal family — the runner literal, the dev-profile throwaway, and the compose-file dev literals swept this session; the E097 gate's shape (membership + len-50 + prefix) stays; the denylist is the widened arm. TDD: the boot-gate test family boots the production check with each literal and asserts `ImproperlyConfigured` — RED at HEAD (the runner literal passed — the audit's exact blind spot), GREEN after. The runner fallback itself stays untouched (the z_sandbox test environment's own machinery — the production denylist is the line that makes the published literal unable to ever boot a production profile).
- **Wave C — the GL↔F5 apportionment truth (H-02): THE SCHEMA RUNG v1.2.101 → v1.2.102** (the census HOLDS 48/158 — a CHECK move is census-blind, the p294/p295 precedent; the rung family at the established shape: the CHECK edit + the VERSION CHANGELOG row + `scripts/apply_p310_rung.py` (the era-gated DROP/ADD CONSTRAINT with the pre-flight; applied to BOTH databases this session) + the `check_docker_health.py` probe + the docker-initdb first-boot mirror + the DEPLOYMENT §13 ladder row) — `journal.entry.source_type` gains `'GST_APPORTIONMENT'` (the 15th value); the filing seam posts ONE adjustment entry when `apportioned_input_tax > 0` (Dr GST-Input 1600 the apportioned total / Cr each expense account that carried the period's capitalized residual pool, largest-remainder so the credits sum EXACTLY; idempotent per `(source_type, source_id)`); the amendment seam posts the reversal (every leg flipped — the corrections-are-reversals doctrine); the reconciliation standing gate (`tests/security/test_gl_f5_reconciliation_p310.py`: after a FILED return the ledger's 1600 movements equal Box 7 and the 2600 movements equal Box 6 — RED at HEAD where the ledger missed the apportioned amount, exactly r4's exhibit class).
- **Wave D — the display truths (H-03 + M-03 + M-05)**: the `current_balance` read-only field on the bank-account serializer (the GL account's live ΣDr−ΣCr — the opening balance rides the same GL as an OPENING_BALANCE entry) + the web zod schema + the Banking card's headline re-aimed to `current_balance` with the opening labelled — **budget-neutral at the list seam** (the list query's annotate, the per-account detail fallback; the N+1 closure observed live at the query-budget gate); the dashboard's `overdue` split (SALES_INVOICE-only + the additive `bills_overdue`; the compliance alert names its population honestly); the cash-evidence netting (a PAYMENT's eligible magnitude = credits − debits over the entry's cash-account lines, floored at zero — internal bank-to-bank transfers net to zero, never cash paid to IRAS) + the bank-account set hoisted out of the allocation loop (one query per return).
- **Wave E — the document truths (M-01 + M-02 + L-01)**: the PDF UEN conditional (`{% if org.uen %}` on both the invoice and quote templates — no more "UEN: None"); the supplier-address arm of the P129 gate (a full tax invoice > S$1,000 on a GST-registered org refuses typed when the ORG'S `address_line_1` is blank — IRAS requires BOTH sides; the refusal lands inside the atomic block before the legal-number allocation); the ErrorDetail flattening (`_field_error_summary` walks the first error PATH to a leaf; the `details.field_errors` body deep-converts every ErrorDetail to its plain string — the live-probe class RED at HEAD, GREEN after). The E2 rider the certification run itself found: the substrate bootstrap's own invoice approve met the new gate (the demo org carried no address — the OrganisationCreateSerializer takes no address fields, they are UPDATE-only, so a create-payload address is the accepted-then-dropped silent no-op class) — the substrate's step-2 now lands the address through the unconditional idempotent `PATCH /api/v1/{org_id}/` on both the create and reuse paths (the e2e certification then green at 86/86).
- **Wave F — the fresh-eyes residue + the corpus re-pin**: the runbook's 5233 fossil rows re-aimed (the F1 row); the seam-scope file's dead `ENV_DICT_FILES` list wired to the pin's enforced tuple; the seam-call exemption's DSN guard mirroring the env-read narrowing; the p228 arithmetic pin's group-3 guard; the five-shot screenshot set PIL-verified 5/5 md5-unique; the `.env.example` zero-drift sweep (no new env knobs this wave — the files carry verbatim); **the tests-tree raw-mint re-point** (the conftest's own `mint_refresh` helper — the platform-shaped mint stamping tv/sid + the org claims; 87 files' raw `RefreshToken.for_user`/`AccessToken.for_user` mints re-pointed, the machinery tests' deliberate claimless mints untouched; the conftest org fixture gains the supplier address — the E2 gate's compliant-by-default shape, the P129 customer-address precedent on the org's own side).
- **The gate matrix (the definitive runs)**: baseline pytest **5238/5238 zero-skip at HEAD** (the bare invocation — the canonical runner's own form; the in-app tests trees ride the bare collection); the wave's runs: 5265 collected — the convergence walk (run #1 the wave changes: the raw-mint family surfaced 470 → the re-point + the claim stamping → the corpus re-pin → run #5's residue: the in-app trees' own raw mints (391 tests the scoped runs never saw) re-pointed in-step); the definitive re-run below; vitest **1395/1395 (170 files)** (the +1 the banking-card current_balance render row; the 5 fixture-owed failures repaired: the schema/page fixtures' missing `current_balance` key); e2e **86/86** (the canonical isolated runner); tsc 0 · eslint 0 · npm audit 0 high · ruff ×3 0 (the in-app trees' lint rows + the rung script's E501 wrapped) · mypy 0/0 + **3428/3428 (the tests ratchet HOLDS — the count unchanged; the mint's return annotation the cascade root)** · warnings-ratchet 0 · census **48/158 both DBs at v1.2.102** · schema-parity PARITY ×11 · the mobile-nav 11-point probe **11/11 pre-change — the 77th consecutive no-Tailwind-v4-bug proof** (live at 375×812 through the real UI login on the freshly minted pair `p310probe6c9cc6@ledgersg.sg`); screenshots PIL-verified 5/5 md5-unique (login/dashboard/banking-p310 at 1280×720 + p310-mobile-dashboard/nav-open at 375×812 — the banking card carries the wave's own current_balance headline).
- **The corpus re-pin**: the manifest (backend **5265**, web **1395** (170 files), e2e 86, badge **6746**, wave P310, session_log session_630 + the P310 note ahead of the P309 history), the runner expect-lines ×3 (5238 → 5265), the version cells 3.131.0 → **3.132.0** (AGENTS/PAD) + ledgersg_SKILL 2.85.0 → **2.86.0** + CLAUDE **2.196.0** (from 2.195.0), the poster's count cells + sprint label P309 → P310 + the plan links, the docker family's count rows + the P310 upstream brief + the refresh summary's expected counts, the Hostinger targets + the arithmetic label P245→P309 → **P245→P310** + the runbook's figure rows (the F1 fossil class closed at its recurring site), DEPLOYMENT's expect line + the §13 ladder row v1.2.102, TESTING.md, the dev-sandbox SKILL's P310 notes, the API guide's **P310 Addendum** (seven consumer-visible changes: the required-claims 401 + `current_balance` + the apportionment journal + the overdue split + the supplier-address arm + the ErrorDetail flattening + the PDF UEN conditional), worklog + session_630.

## [3.131.0] — 2026-12-26 — P309: the gate's own scope completion — the P308 register's blind-spot rows implemented (rule 5 + the exemption doctrine + the containment pins) + the pin family's own strength (the multiplicity doctrine) + the Hostinger arithmetic fossil pinned: backend 5233 → 5238, vitest 1394 (holds), e2e 86 (holds), badge 6713 → 6718

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-26_P309.md`; the P308 register's own blind-spot rows come due — "the AST gate's scope rows (the scripts/ tree …; the env-read exemption can swallow a DSN-shaped default; the bin FILE form outside the default position) and the f-string DSN blind spot" — plus the standing mandate's channel-1 fresh-eyes subagent audit over the P308 changeset `08b15dd4` answering 7 findings, every load-bearing one personally re-verified at source before the plan; NO new audit reports landed after the 2026-12-23 set — the newest repo doc is the owner's session_626 log; the register's standing rows all owner-side/ruling-bound): **F-1 [MED]** the p224 "×2" pin enforces membership, not multiplicity — two byte-identical fragments under one `fragment in src` assert: a single-site re-vert of either p224 site passes the pin silently (the "a re-vert of ANY seam'd site answers a RED row" sentence stronger than the pin can prove); **F-2 [MED]** the Hostinger SKILL's arithmetic row `5222 passed + this 1 = 5233/5233` — internally inconsistent (the P308 blanket-replace moved the total but not the summand; the P302-F6 fossil class recurring because the row was un-pinned); **F-3 [LOW-MED]** the substrate contingency pin expects `rows.get("DB_HOST", "127.0.0.1")` while the development settings' own default is `localhost` — a `.env` omitting `DB_HOST` false-REDs the pin on correct behavior; **F-4 [LOW]** the empty-knob doctrine stops at `TEST_PG_HOST` — a present-but-EMPTY ambient `PGHOST=""` survives `setdefault` (only absent keys are filled); the spawned scripts would get the libpq socket-dir retarget; **F-5 [INFO]** the gate's exemption slice `args[1:]` exempts nothing for seam calls (the fallback IS `args[0]`) while the docstring calls the seam-call fallbacks "sanctioned exemptions" — latent until rule 5 makes it load-bearing; **F-6/F-7 [INFO]** rule 4's shape narrower than the abstract (the honestly-registered row, stands) + the parse guard covers `SyntaxError` only (the `UnicodeDecodeError` lane registered, not implemented — a binary-garbage tests file is outside the doctrine's own threat model). The measured shapes (every row swept before planning): the bin FILE live inventory exactly four surfaces (the p294 `or`-arm — the offender class; the p295 ×2 env-read default position — the sanctioned class; the p110/p306 — ALLOWED); the f-string DSN inventory exactly two sanctioned sites; the scripts/ tree 29 `os.environ.get("PGHOST", ...)` fallbacks across 24 scripts, every one the canonical loopback `127.0.0.1`.
- **Wave A — the bin FILE rule (the register's row + the fresh-eyes F-5)**: the AST standing gate gains **rule 5** — a string Constant under the sandbox bin dir + `/` (the psql binary FILE form) is DB-reach OUTSIDE a default position — **RED-first: the rule-5 probe executed statically at HEAD answered exactly one offender, the p294 `or`-arm** (observed live: the gate's own offender row at `tests/security/test_rung_v1_2_100_p294.py:272`, GREEN after the fix). The seam-call exemption extends to the fallback argument (`args[0]` for `pg_test_host`/`psql_binary`/`require_psql` — the docstring-vs-code mismatch fixed in the same changeset) while the env-read exemption NARROWS (a DSN-shaped default is no longer exempt — the registered swallow lane closed; zero live instances). The p294 `or`-arm itself rides the seam: `psql_bin = _pg_seams.psql_binary("<sandbox>/bin/psql")` (unset knobs → the same sandbox psql FILE byte-identical — no psql on this PATH, verified; the knob precedence widens to the family's own: PGBIN_PSQL → PG_BIN dual-tolerant → PATH → fallback; the skip guard + the binary-path convention drill unchanged).
- **Wave B — the blind-spot containment pins (the registered rows' remedies)**: the new pin file `tests/security/test_pg_seam_scope_p309.py` — **the f-string DSN inventory pin** (the tests tree's `host=`-bearing JoinedStr inventory is EXACTLY the sanctioned set: the `test_db_conn.py` app-lane diagnostic + the parity pin's own assertion f-string — a new f-string DSN construction site answers a RED row naming the file, invisible to the gate's four constant rules until seamed or justified) and **the scripts/ PGHOST family doctrine pin** (every `os.environ.get("PGHOST", <default>)` fallback in `scripts/**` is exactly the canonical loopback `127.0.0.1` — the 29-site family's value-coherence; the family exists ≥ 1; the gate's scope stays the tests tree by the PR-4's own design — the scripts' fallbacks are the app's own defaults, the register's distinction made standing: a drifted fallback answers RED, a gate extension never flags legitimate app code).
- **Wave C — the pin family's own strength + the posture rider (F-1 + F-3 + F-4)**: the `CALL_SITE_PINS` table becomes `(file, fragment, expected_count)` — the assert is count-based (`src.count(fragment) == expected_count`; the p224 byte-identical pair collapses to ONE entry with expected 2) — a single-site re-vert of either p224 line answers RED (the multiplicity doctrine; "a re-vert of ANY seam'd site" now literally true). The substrate contingency pin's fallback expectation aligns to the development settings' own default (`localhost` — the contingency the pin's own docstring documents; the false-RED lane closed). The three `_env()` helpers gain the empty-PGHOST normalization (after the setdefault, a present-but-empty `PGHOST` normalizes to the seam value — the spawn-side twin of the P308 empty-knob doctrine; a genuinely exported `PGHOST` still wins) — **RED-first: the pin executed against HEAD's setdefault-only bodies answered `''`, GREEN after the guard**.
- **Wave D — the corpus rows (F-2)**: the Hostinger arithmetic fossil corrected (`5222 passed + this 1` → `5232 passed + this 1 = 5233/5233` — the summand re-derives with every wave per the row's own parenthetical) + **the arithmetic-coherence pin** in the corpus-pin gate `test_corpus_pins_p228.py` (the row's summand + 1 must equal the manifest's backend count, read from the manifest itself — the next blanket-replace fossil answers RED at the corpus gate; **RED observed live at the fossil row before the fix**). The P309 plan's own §3 doctrine rows: the scripts/ tree stays OUT of the gate's scope (the value-coherence pin instead); the env-first default-position bin FILE stays sanctioned (the register's own line); the exemption change is a prerequisite, not a weakening (the docstring's own claim made code-true while the env-read lane narrows in the same changeset).
- **The gate matrix (the definitive runs)**: baseline pytest **5233/5233 zero-skip at HEAD before any change** (8:04); run #1 after the waves: **5238 collected — 5232 passed / 6 failed** where the 6 = the poster-era re-pin-owed class (3 rows: the poster's sprint label P308 vs the P308→P309 register advance) + the lint-gate pair (the new pin file's `import pytest` straggler + the p294 mypy `str | None` narrowing pair — both fixed in-step: the TYPE_CHECKING form, the `assert psql_bin is not None` narrowing; ruff ×3 0 + mypy 3428/3428 after) — the certification re-run below; vitest **1394/1394** (169 files); e2e **86/86** (the canonical isolated minted-credentials runner — the logout-blacklist teardown + the plain-backend restoration green); tsc 0 · eslint 0 · npm audit 0 high (both modes) · ruff ×3 0 · mypy 0/0 + 3428/3428 (the tests ratchet holds — the new pin file annotated, the count unchanged) · warnings-ratchet 0/0 · census **48/158 both DBs** (v1.2.101 HOLDS — no rung) · schema-parity **PARITY ×11** · the durable eyJ sweep zero live literals · the mobile-nav 11-point probe **11/11 pre-change — the 76th consecutive no-Tailwind-v4-bug proof** (live at 375×812 through the real UI login on the freshly minted pair `p309probe…@ledgersg.sg` with the register/verify-email/confirm ceremony — the outbox's newest token, the single-use revocation honored; the 12-char minimum password doctrine observed) · screenshots PIL-verified 5/5 md5-unique (login/dashboard/reports-p309 at 1280×720 + p309-mobile-dashboard/nav-open at 375×812).
- **The corpus re-pin**: the manifest (backend **5238**, web 1394, e2e 86, badge **6718**, wave P309, session_log session_627 — the P309 note ahead of the P308 history), the runner expect-lines ×3 (5233 → 5238), the version cells 3.130.0 → **3.131.0** (AGENTS/PAD) + ledgersg_SKILL 2.84.0 → **2.85.0** + CLAUDE **2.195.0** (from 2.194.0), the poster's count cells + sprint label P308 → P309 + the plan links + the meta description, the docker family's count rows + the P309 upstream brief, the Hostinger targets + the arithmetic label P245→P308 → **P245→P309**, DEPLOYMENT's expect line, TESTING.md, the dev-sandbox SKILL's P309 session notes at the ladder top, the API guide's P309 Addendum.

## [3.130.0] — 2026-12-26 — P308: the seam family's own completeness — the fresh-eyes convergence wave: the env-dict lane joins the seam + the pins the annotations already claimed + the posture robustness + the pre-existing straggler: backend 5223 → 5233, vitest 1394 (holds), e2e 86 (holds), badge 6703 → 6713

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-26_P308.md`; a fresh-eyes convergence wave — the standing mandate's channel-1 subagent audit over the P307 changeset `b9e2e0d7` answered 13 findings, every load-bearing one personally re-verified at source before the plan; NO new audit reports landed after the 2026-12-23 set — the newest repo doc is the owner's session_623 log; the register's 14 open rows stay owner-side/ruling-bound): **F-2 [MED-HIGH]** the env-dict lane — the p285/p286/p287 `_env()` helpers' `env.setdefault("PGHOST", "127.0.0.1")` is the seam family's own last hardcoded lane (with `TEST_PG_HOST` exported, the direct psql argv rides the seam while every SPAWNED script — the stamper, the era scripts, all reading `os.environ.get("PGHOST", ...)` — still dials loopback: the split-brain); **F-1 [HIGH]** the AST gate's ALLOWED annotation claims a p306-t7 sentinel pin that does not exist (a re-vert of the t7 live host arg passes the whole battery today); **F-5 [MED]** 3 of the 7 DSN sites ride the seam with no parity pin (p224 ×2 + p245 — a dropped-segment regression passes every pin); **F-3 [MED]** the new loader-hygiene pin false-REDs under the EXPORT posture the seam exists to serve (`before.pop("TEST_PG_HOST")` + the "not in after" assert — the docker `stack_test` and the z-mirror runner both export the knob; the repaired loader correctly restores the ambient value and the pin accuses it of leaking); **F-7 [LOW-MED]** the pre-existing straggler `tests/test_db_conn.py` — `load_env()` plants every `.env` row into the process env with NO restore (the exact F2a class fixed in p215 last wave, missed here — it even plants `DB_NAME=ledgersg_dev` mid-session, the P62/BE-C1 hazard) + `sys.exit(1)` mid-test kills the whole session; **F-8 [LOW]** the empty-knob asymmetry (an exported-EMPTY `TEST_PG_HOST` answers `""` and silently retargets the DSN to the libpq socket-dir default; `require_psql` corrupts a file-shaped default); **F-9/F-10 [LOW]** the count-label drift (the "+7 parity/+13 value-pins" narrative buckets are actually +6/+14 — the +39 total exact; 5 surfaces carry the mislabels) + the docker family's stale P306 attributions; **F-4/F-6 [MED]** the gate's blind-spot register + the substrate tools' `.env` contingency (unpinned).
- **Wave A — the env-dict lane joins the seam (F-2 + the gate's rule 4 + the parse guard)**: the three `_env()` helpers' PGHOST default becomes `env.setdefault("PGHOST", _pg_seams.pg_test_host())` (unset → the historical `127.0.0.1` byte-identical; exported → the spawned scripts dial the same host the direct argv dials — the hand-off surface is the env DICT, the spawned scripts' own `PGHOST` contract unchanged). The AST standing gate gains **rule 4** (the env-dict host default: a host literal as the second argument of a `.setdefault` call naming `PGHOST`/`PGHOSTADDR` — collected in the same single pass, O(n) preserved) — **RED-first proven against HEAD's pristine copies: exactly the three sites**; plus the parse guard (a syntax-broken test file answers a clean offender row, never a collection crash — the F-4e rider).
- **Wave B — the pins the annotations already claim (F-1 + F-5)**: the new call-site pin family (`test_pg_seam_completeness_p308.py` — the p306 t7 live site + the p224 ×2 function-internal DSN constructions + the p245 site, source-truth pins asserting every seam'd site carries the seam call; RED-provable against the pristine pre-P307 copies where the sites carried literals). The gate's ALLOWED docstring for p306 now names the pin that actually exists.
- **Wave C — the posture robustness + the helper's own edges (F-3 + F-8 + F-6)**: the loader-hygiene pin drops the `before.pop()` — the honest assertion is `after == before` with the AMBIENT value included (the zero-export canonical posture unchanged; the export posture no longer false-REDs — the merge-gate proof executed live with `TEST_PG_HOST=<sentinel>` exported, GREEN). `_pg_seams.pg_test_host` normalizes the exported-EMPTY lane to the fallback (never the libpq socket-dir silent retarget — a whitespace-only knob is the same misconfiguration; a genuine host still wins, the unset-lane parity untouched). `require_psql` passes a file-shaped default verbatim (the dual tolerance the `psql_binary` lane already carries). The substrate tools' `.env` contingency pin: the DEVELOPMENT settings resolve the sandbox `.env`'s own coordinates through the same decouple lane the three tools ride (the four-surface parity — the tools + the live app answer the same coordinates; the fresh-checkout-without-`.env` contingency documented in the pin).
- **Wave D — the pre-existing straggler + the corpus corrections (F-7 + F-9/F-10)**: `tests/test_db_conn.py`'s `load_env()` becomes read-only (the rows return as an overlay — the process env NEVER mutated; the exported env wins, the `.env` row second — the decouple precedence), the failure paths answer `pytest.fail` (never `sys.exit` — a mid-test exit kills the whole session); the diagnostic's own role documented (an APP-lANE live diagnostic — DB_HOST, never the TEST_PG_HOST test seam). The count-label corrections on the 5 surfaces (README ×2 lines, worklog, session_622, DEPLOYMENT — "+7/+13" → "+6/+14", the +39 total exact); the docker family's refresh summary + z-sandbox SKILL re-aimed from the stale P306 attributions to the P307 narrative (then to P308 with the corpus).
- **The gate matrix (the definitive runs)**: pytest (bare) **5233 collected — 5230 passed / 3 failed** at run #1 where the 3 = the poster-era re-pin-owed class (the P308 plan file advanced the register — resolved by this corpus re-pin; the post-re-pin standalone re-run: 13/13 green over p213/p228), vitest **1394/1394** (169 files), e2e **86/86** (the canonical isolated runner, the logout-blacklist teardown + plain-backend restoration green), tsc 0 · eslint 0 · npm audit 0 (both modes) · ruff ×3 0 · mypy 0/0 + 3428/3428 (the tests ratchet holds — the new pin file annotated) · warnings-ratchet 0/0 · census **48/158 both DBs** (v1.2.101 HOLDS — no rung) · schema-parity **PARITY ×11** · the durable eyJ sweep zero live literals · the mobile-nav 11-point probe **11/11 pre-change — the 75th consecutive no-Tailwind-v4-bug proof** (live at 375×812 through the real UI login on the freshly minted pair with the register/verify-email/confirm ceremony — the outbox's newest token, the single-use revocation honored) · screenshots PIL-verified 5/5 md5-unique (login/dashboard/reports-p308 at 1280×720 + p308-mobile-dashboard/nav-open at 375×812) · the export-posture proof (the hygiene pin GREEN under `TEST_PG_HOST=<sentinel>`).
- **The corpus re-pin**: the manifest (backend **5233**, web 1394, e2e 86, badge **6713**, wave P308, session_log session_624 — the P308 note ahead of the corrected P307 history), the runner expect-lines ×3 (5223 → 5233), the version cells 3.129.0 → **3.130.0** (AGENTS/PAD) + ledgersg_SKILL 2.84.0 + CLAUDE 2.194.0, the poster's count cells + sprint label P307 → P308 + the plan links, the docker family's count rows + the P308 brief, the Hostinger targets + the arithmetic label P245→P308, DEPLOYMENT's expect line, TESTING.md, the dev-sandbox SKILL's P308 session notes at the ladder top.

## [3.129.0] — 2026-12-26 — P307: the seam's own completion + the host's own doctrine — the PR-4 merge wave: the TEST_PG_HOST/PGBIN_PSQL/PG_BIN seam family lands for all eleven files + the fresh-test-DB trap closes + the substrate tools resolve their env like the live app: backend 5184 → 5223, vitest 1394 (holds), e2e 86 (holds), badge 6664 → 6703

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-26_P307.md`; a PR-merge wave — the owner's PR-4 `docs/independent_PR4_to_merge_after_careful_validation_against_current_codebase.md`, validated live on the Hostinger VPS at `c479d69c` during the 2026-12-26 wipe-and-redeploy, merged under the repo's own doctrines: TDD RED-first, the p215 parity law — the canonical sandbox's suite green with ZERO env exports before AND after — the never-merge guard intact): every PR-4 claim re-validated at HEAD before planning (V-1 through V-13 — the eleven files' DSN sites, subprocess `-h` args, sandbox psql paths; the three substrate tools' `DB_*` setdefault blocks read at source; the compactor's raw `os.environ` Redis sweep) — all confirmed exactly as the PR-4 documents. The environment recovered from the seventh recycle (the PG data dir alone survived; the test DB reloaded from `database_schema.sql`; census 48/158 on BOTH databases before any change).
- **Wave A — the seam's own completion (PR-4 FIX-1 + FIX-2)**: the new shared helper `apps/backend/tests/_pg_seams.py` carries the three invocation-only knobs with byte-identical unset-env defaults (`pg_test_host` — TEST_PG_HOST; `psql_binary` — PGBIN_PSQL → PG_BIN (dual-tolerant) → which → fallback; `require_psql` — resolve-or-skip-loudly), and the eleven files adopt the seam at their RUNTIME sites only (the p224/p245/p226/p227/p236/p244 DSNs, the p244/p263/p285/p286/p287 psql `-h` argv hosts + binary paths, the p306 t7 live host arg — assertion data and monkeypatched fixtures untouched per the PR-4's own V-6/V-13 scope honesty). +5 resolution pins + +7 DSN parity pins (the p215 `_load_dsn_module` idiom extended to the module-`_DSN` family — unset answers the historical literal byte-identical; the sentinel answers the sentinel-bearing DSN) + the AST standing gate below.
- **Wave B — the era's own standing gate + the fresh-DB fixture (FIX-3 + FIX-4)**: `tests/security/test_no_unseamed_host_literals_pr4.py` walks every `tests/**/*.py` file's AST (the p213 lesson — never substring) flagging the three DB-reach literal forms (the argv host adjacency to `"-h"`, the sandbox bin-dir constant, the `host=` DSN prefix) with the sanctioned exemptions (env-read defaults, the seam's own fallbacks, the ALLOWED assertion-data set — each entry justified; RED-first proven against HEAD's pristine 28-literal register; single-pass O(n) — the O(n²) draft answered in ~60s). The p295 d1c/d1d pair takes the conftest's own `test_organisation` fixture — the `pytest.fail` crutch and the bare `anchor[0][0]` deleted; **the fresh-test-DB first-run proof observed live this session** (drop + reload + the full suite's FIRST RUN: d1c/d1d green straight away — the V-9/V-10 trap closed).
- **Wave C — the substrate tools' own doctrine + the two riders (FIX-5 + FIX-6 + C3/C4)**: the three self-bootstrapping tools (`reset_substrate.py`, `compact_demo_substrate.py`, `gc_probe_orgs.py`) lose their `DB_*` setdefault blocks — the development settings resolve the family through decouple exactly as the live app does (`.env` first-class; an exported OS env var still wins — the Makefile/CI contract unchanged; the gate-only live smoke: the tool boots through the decouple path and answers its honest verdict); the compactor's `_configured_redis_url()` resolves the configured universe the way the app resolves it (the settings' `CACHES["default"]["LOCATION"]` first, raw os.environ second, the loopback default last) and `_redis_sweep_targets()` rides it — the `("127.0.0.1", 6379)` companion stays. The riders: `docs/setup_pg_z.sh`'s P63/M2 guard gains the Default FILE probe (a partial file loss within a surviving directory fires the re-extraction — the sixth recycle's class, the P306-registered environment-side row); the 13 era scripts' `RUNG_VERSION`/`FROM_PAIRS` constants gain VALUE-pins (each script's constants equal the schema file's own rung-comment chain — a future constants edit that would silently refuse genuine baselines answers a RED row; t9's name-presence widened to value-presence). +12 substrate pins (RED-first at HEAD: the pristine copies carry the blocks) + the C3 guard pin + the C4 value-pins (+14).
- **The definitive run's own live finds (repaired in-step, pinned)**: **F2a — the p215 loader's env-leak** — `_load_dsn_module`'s finally arm restored the MUTATED env snapshot, leaking `TEST_PG_HOST=10.0.0.9` into the process env for every LATER test — inert while the knob's consumers were import-time constants, LIVE the day the PR-4 runtime seams landed (the leaked host flowed into the p244 machinery's psql argv; the connection timed out; the a2/a7 rows failed mid-suite and passed standalone — the order-dependence that exposed it) — repaired (the original snapshot restored) + pinned in the parity file (a probe load leaves the env exactly as it found it); the lint/annotation stragglers of the new pin files (E402/I001/TC00x/UP037 — the seam imports hoisted into the top blocks, the TYPE_CHECKING form, the quoted-annotation removals) and the mypy tests-ratchet growth (+6 → 0 — the ratchet holds 3428/3428).
- **Wave D — the standing deliverables**: the mobile-nav 11-point probe — **the 74th consecutive** no-Tailwind-v4-bug proof (live at 375×812 through the real UI login on the freshly minted pair with the verify-email/confirm ceremony, executed PRE-change per the doctrine; the 11 points: the hamburger aria-expanded flip, the 8-link drawer, the computed `transition-property: transform, translate, visibility`, the live drawer contract, the link navigation with auto-close to `/reports/`, Escape, the backdrop coordinate click at edge coords, the X button, the drawer's closed-rest visibility=hidden, the backdrop unmounted-after-close, zero console/page errors); the five-shot screenshot set PIL-verified 5/5 md5-unique (`login/dashboard/reports-p307.png` at 1280×720 + `p307-mobile-dashboard/nav-open.png` at 375×812); the `.env.example` zero-drift sweep (the 48-row backend file covering every code-read variable; the web's keys covered; the root index intact); the vitest 1394/1394 re-verified; the PR-4 merge gate #7 (the VPS runbook's §6 host-patch table RETIRED at PR-4 — the eleven files ride the seam; the battery is green with the exports alone; the CR-5 and the fresh-DB-seam workaround rows CLOSED); the backend Docker stack's `test` entry gains the seam family (TEST_PG_HOST=db + PGHOST=db + the throw-away-layer postgresql-client — the contained suite rides the sanctioned interface); the corpus re-pin AFTER the definitive observation (backend 5223, vitest 1394, e2e 86, badge **6703**; the manifest note re-aimed to the P307 narrative + `session_621`; the runner expect-lines 5184 → 5223 ×3 sites; the version cells 3.128.0 → 3.129.0; the API guide's P307 Addendum; the poster's count cells + the sprint label; the docker family's count rows; the Hostinger rows' arithmetic label `P245→P306` → `P245→P307`).
## [3.128.0] — 2026-12-26 — P306: the writer's own doctrine + the era's own gate — the E111 family's writer sees the full token + the CON-M2 FROM-aware era gate lands: backend 5143 → 5184, vitest 1394 (holds), e2e 86 (holds), badge 6623 → 6664

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-26_P306.md`; the standing mandate — the P305 changeset self-audit over commits `ac3d15be` + `056fd023`, the three channels: a fresh-eyes subagent pass + a personal source verification of every finding + the register re-validation, PLUS the P305-registered CON-M2 FROM-version residual — the doctrine-class row, honored with the P305 plan's documented adoption trap as the design constraint): the fresh-eyes register verified the P305 capture-side change behaviorally exact for all four pinned shapes (the subagent EXECUTED the old and new function bodies side-by-side; no OLD-caught form missed by NEW, no new false-silent escape; the t8 pin RED-first verified; the archive redaction 27/27 complete; the corpus re-pin consistent across all 17 surfaces) with the headline residue: **F1 the WRITER-side truncation escape** — `scripts/_stamp_schema_rung.py:32`'s `_header_version()` still carried the P305-era truncating regex: a hand-edited 4-part header `'1.2.101.1'` truncated to `'1.2.101'`, PASSED `_is_canonical_triplet` (the truncated prefix IS canonical), and the ledger row was stamped with the phantom value — the writer-side twin of the exact truncation class the P305 commit message declared completed on the check side (reproduced at source: the old pattern captures `'1.2.101'` from `'1.2.101.1'`); **F2** the widened regex's first-match anchoring (latent — the live file carries exactly ONE canonical `Version:` site, pinned); **F3** the "mobile-nav 17/17" stale-era label on the re-pinned status lines (the current-era probe is the 11-point one); **F4** the CHANGELOG trailing-dot mechanism prose imprecision; F5/F6 informational (the pre-existing stale cells; the `.abc`-shape capture naming).
- **Wave A — the writer's own doctrine (the fresh-eyes F1 row)**: the stamper's capture widens to the SAME full dotted-digit run the check side carries — `Version:\s+(\d+(?:\.\d+)*\.?)` — and the read boundary gains the canonical refusal: a NON-canonical capture answers the typed SystemExit naming the raw value and the expected form (the P292/C2 + P293/A2 refusal family the boundary already answers for the unparseable shape); a 4-part header, a trailing-dot shape, a 2-part shape, an Nd header, and a leading-zero header all land in the typed refusal — never a truncated canonical prefix stamped as the phantom current version. The canonical capture is byte-identical — `'1.2.101'` stamps exactly as before (the live file's single header site verified). +5 pins RED-first (`tests/security/test_e111_writer_header_p306.py`: t1 the 4-part refusal — RED observed on the pre-fix tree [the probe answered the truncated prefix silently], t2 the trailing-dot, t3 the canonical control, t4 the F2 anchoring rider [the live file's single-canonical-site census], t5 the loose shapes). The E111 family slice 8 → 13. Backend 5143 → 5148.
- **Wave B — the era's own gate (the CON-M2 FROM-version residual's closure — the P305-registered doctrine-class row, the adoption trap honored)**: the shared module `scripts/_rung_pre_flight.py` gains `era_pre_flight_gate` + `era_gated_databases` (the `LEDGER_FROM_VERSION = "1.2.83"` cornerstone — the P244 rung that created the ledger; the census FROM-pair pre-check BEFORE the DDL; the strict `\d+/\d+` parser; the both-dims era-ahead comparison with MIXED pairings refused fail-closed; the branch-named verdict copy — LEDGER-AHEAD vs CENSUS-AHEAD). **The 13 pre-P244 era scripts adopt the gate before their DDL** (`apply_p227_bodies.py` + `apply_p228`–`apply_p243`, rungs v1.2.70–v1.2.82 — each script's `RUNG_VERSION` + `FROM_PAIRS` derived from the schema file's own rung-comment chain: the 42/141 HOLD era through v1.2.77; p239 42/141→43/144; p240 →44/147; p241 →45/150; p242/p243 HOLD 45/150; the p244/p245-style `sys.path.insert` bootstrap so `runpy.run_path` resolves the sibling module from any cwd): a ledger-bearing volume answers the typed already-ahead skip (the DDL never re-runs — the era scripts' current-tree re-run posture is now the typed no-op; the live drill observed the typed exit 3 on all 13 scripts against the current volumes), a pre-ledger volume (core present + the ledger absent — the exact state the shared gate REFUSES as damaged: the P305-documented adoption trap) proceeds with its census FROM-pair pre-checked — a genuine pre-.83 baseline is NEVER refused, and a wrong-baseline volume aborts BEFORE mutation (the register's own demand). `apply_p241_rung`'s own post-apply census allow-list widened to the p243 treatment (`{"45/150","48/157","48/158"}` — the pre-P306 shape demanded `48/157` strictly: the CON-M2 class live at p241 on the current tree). +36 pins RED-first (`tests/security/test_era_pre_flight_p306.py`: the verdict matrix t1–t8 [the trap-honoring t4 — a genuine pre-ledger FROM-pair volume PROCEEDS, never the damaged-volume refusal; the live exit-3 pin t7], the 13-script source pins t9/t10 [the gate call + constants + the gate-precedes-the-DDL runtime ordering + the raw-DBS-loop ban], the p241 allow-list pin t11). Backend 5148 → 5184.
- **The Wave B design audit (the P304 decision-#2 principle — each doctrine row gets its own fresh-eyes pass)**: the design validated BEFORE implementation (the verdict matrix, the trap-honoring, the FROM-pair chain verified against the schema file's own rung comments — never DEPLOYMENT's drifted ladder, the era-ahead comparison's fail-closed posture; the HIGH findings: p241's own stale census gate demanding the widening; the era gate must take host/user EXPLICITLY — never the shared gate's os.environ seams — with each script's own auth contract wired) AND the changeset audited before the commit (the F1 run-path portability regression fixed — the p244/p245 bootstrap idiom carried into all 13; the I001 form fixed; the pin files' mypy annotations fixed; the empty-FROM_PAIRS guard added). The design audit's own census-drift find: 7 "47/151" cells across DEPLOYMENT/AGENTS/CLAUDE re-aimed to the schema file's own rung-comment chain (the P241/P242/P243/P244/P245/P249 ladder rows).
- **Wave C — the standing deliverables**: the mobile-nav 11-point probe — the **73rd consecutive** no-Tailwind-v4-bug proof (live at 375×812 through the real UI login on the freshly minted pair — the register + verify-email/confirm ceremony with the token extracted from the `core.email_outbox` body; the 11 points: the hamburger aria-expanded flip, the 8-link drawer, the computed `transition-property: transform, translate, visibility`, the live drawer contract, the link navigation with auto-close to `/reports/`, Escape, the backdrop coordinate click at edge coords, the X button, the backdrop unmounted-after-close, zero console/page errors); the five-shot screenshot set PIL-verified 5/5 md5-unique; the `.env.example` zero-drift sweep (the 48-row backend file covering every code-read variable; the web's keys covered; the root index intact); the vitest + playwright suites re-verified green via the established lanes; **F3 — the "mobile-nav 17/17" stale-era label re-aimed to 11/11** on the three status lines (AGENTS/README/PAD — the current probe form; `rls_smoke 17/17` is a different real gate and stays); **F4 — the P305 CHANGELOG entry's trailing-dot mechanism clause corrected in-step** (the `len==3` short-circuit names the mechanism; the empty-`isdigit` path belongs to the `'1.2.'` shape); the corpus re-pin AFTER the definitive observation (backend 5184, vitest 1394, e2e 86, badge **6664**; the manifest note re-aimed to the P306 narrative + `session_618`; the runner expect-lines 5143 → 5184 ×3 sites; the version cells 3.127.0 → 3.128.0; the orchestration script 2.46.0; ledgersg_SKILL 2.82.0; the API guide's P306 Addendum; the poster's count cells + the sprint label + the plan links + the meta description; the docker family's count rows; the Hostinger rows + the arithmetic label `P245→P306`; the PAD's Test Coverage rows; the CLAUDE backend row; the dev-sandbox SKILL's P306 session notes at the ladder top).
- **The REGISTERED items after P306**: the standing rows unchanged (the owner-side revocation family [the GitHub API branch-protection probe RATE-LIMITED from this sandbox this session — the unauthenticated quota; the eleventh-consecutive posture assumed HELD, no action either way], the tax-owner ruling family, FIN-01 netting, OPS-01 pagination, BCRS, SB-I, S-L2, the step-up sid alignment, the org-FK family, the p243 family's raw env-honour, the parity gate's fixed scratch name + hardcoded census ratchet + the D3 views-dimension latent, A2 status-blind membership, the dropped VERBOSITY belt, the CI-lane follow-ups, D1's ledger COMMENT [rung-bound], D2's mint family boundary, the t3 header coupling, the certification-copy phrasing note, the pre-existing stale cells [the N-3 doctrine class], the loose `isdigit()` sites, the `.before` hygiene file [owner-bound to CON-C1], Django 6.1 [the standing skip], z-mirror [owner-side — the next mirror cycle re-aims at 5184 through the manifest-driven runner]) + the NEW registrations: the `setup_pg_z.sh` partial-tree guard (the P63/M2 guard checks the timezonesets DIRECTORY's existence — this session's recycle dropped files WITHIN it [the `Default` file] without removing the directory; the server answered the `timezone_abbreviations` FATAL until the debs were re-extracted — the one-line hardening probes the `Default` file itself; a one-line register for the next environment-side pass) and the `apply_p244` fresh-re-load posture (the design audit's coherence note: the ledger's own rung rides the SHARED gate, so a genuine held v1.2.82 volume still cannot reach .83 through the apply family — the fresh-file re-load is the only path; the trap's one-rung-later instance, registered).

## [3.127.0] — 2026-12-25 — P305: the capture-side's own doctrine + the mirror's own arithmetic — the E111 family's capture sees the full token: backend 5142 → 5143, vitest 1394 (holds), e2e 86 (holds), badge 6622 → 6623

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-25_P305.md`; the standing mandate — the P304 changeset self-audit over commit `eafca915`, the three channels: a fresh-eyes subagent pass + a personal source verification of every finding + the register re-validation, PLUS the owner's post-P304 landing `ad1d6625` + `9c9257da` — `docs/session_615.md` + the consolidated register's wave-5 re-validation §15 + the consolidated-report summary + the z-mirror rebuild log, all validated at HEAD this session): the fresh-eyes register verified the P304 code change real and behaviorally exact for its two pinned shapes (the mock targets correct, the family slice real, the corpus counts consistent across all 17 surfaces) with the headline residue the E111 family's own CAPTURE-side escape: **F1** the header regex `Version:\s+(\d+\.\d+\.\d+)` captures a PREFIX — a hand-edited 4-part header `'1.2.101.1'` truncates to `'1.2.101'`, passes the P304 guard clause-for-clause, and equates a canonical ledger (reproduced live on the check function by this session's own probe → the false-silent `[]`); a 2-part header answers the None-silent the same way; **F2** the t6/t7 pins never assert the arm's id/level; **F3** t7 lacks the Nd value-naming assertion; **F4** the manifest's byte-format drift (1-space indent, no trailing newline — the parent's 2-space form restored); **F5** the guard's `len==3` clause was tautological under the 3-group capture (dissolves with the fix); **F6** the dev-sandbox SKILL's ladder only LOCALLY newest-first (the pre-convention segments annotated); **F7** the Hostinger arithmetic row's range label lags one wave; F8 the cross-register F-label collision (informational).
- **Wave A (the capture-side's own doctrine — the fresh-eyes F1 row)**: the header regex now captures the FULL dotted-digit run — `Version:\s+(\d+(?:\.\d+)*\.?)` — so the guard's `len(file_parts) == 3` clause carries the verdict for the first time on this surface: a 4-part hand-edit `'1.2.101.1'` answers the malformed-header warning arm (id `ledgersg.E111`) naming the raw full header; a 2-part header answers it too (the None-silent closed); the trailing-dot shape lands in the warning (the split's empty 4th
part makes `len(file_parts) == 3` fail — the short-circuit; the
empty-`isdigit` path itself belongs to the `'1.2.'` shape). [P306/F4: the mechanism clause corrected in-step.] The canonical capture is byte-identical — `'1.2.101'` over a canonical ledger still answers `[]` (the live boot check re-observed clean, no false fire). +1 pin t8 in `tests/security/test_e111_file_header_p304.py` (the 4-part header, RED-first observed on the pre-fix tree — the probe reproduced the truncated equated silent) + the F2/F3 hardening riding the same file (t6/t7 gain the `id == "ledgersg.E111"` + the `Warning`-level assertions; t7 gains the Nd value-naming assertion — the raw `١٠١` renders in the message). The E111 family slice 8/8 (p300 2 + p301 3 + p304 3); ruff/mypy clean on the touched files. Backend **5142 → 5143**.
- **Wave B (the mirror's own arithmetic + the audit's own honesty)**: the z-mirror rebuild log (the owner's `--no-cache` round, committed by `9c9257da`) validated P304 end-to-end — backend 5142/0/0 (the second consecutive run, the P51 discipline), vitest 1394/0/0 (169 files), census 48/158 both DBs, the tunnel login green, the `P304/A` marker present in the container with the old naive parse gone — **the z-mirror re-aim row CLOSES on the received feedback**; the committed rebuild log's 27 published dev-default values (5 classes — the Z_SANDBOX fallback SECRET_KEY ×4, the Redis default ×7, the DB dev password ×8, `CHANGE_ME_IN_PRODUCTION` ×4, the demo password ×4; the register's §15.2 pre-commit catch: no new credential value, the exposure the pattern-growth) redacted at HEAD per the P301 marker pattern (the CON-C3 archive-tier doctrine's newest member — `[REDACTED-DEV-DEFAULT-P305 — the published repo dev default; never a live credential — no revocation owed]`; the sibling start-log-14's zero-literal convention the supporting evidence); the manifest's byte format restored (the 2-space indent + the trailing newline); the Hostinger arithmetic row's range label re-aimed (`P245→P303` → `P245→P305`); the dev-sandbox SKILL's two pre-convention ladder segments annotated with the era note.
- **The CON-M2 FROM-version residual — RE-VALIDATED and re-registered**: 13 scripts (`apply_p227_bodies.py` + `apply_p228–p243` ×12) still lack `_rung_pre_flight` (the register's P298-era "15 of 33" now 13 — P299/Wave D brought p288/p294 in); the DDL-before-census ordering confirmed at source in `apply_p243_rung.py` (the DDL lands at `:147-154`, the census probe at `:155-182`). **The re-validation's own find — the adoption trap**: the shared `_rung_pre_flight` verbatim would REFUSE genuine pre-v1.2.82 baselines (the gate reads "core schema present + no rung-ledger table" as a DAMAGED volume → refused), breaking the exact .81 upgrade path the era scripts serve — the correct shape is a FROM-aware variant (a pre-.82 volume PROCEEDS with its census FROM-pair pre-checked BEFORE the DDL). REGISTERED for the next doctrine-class pass — a design-bearing change over 13 scripts, never a mechanical adoption, never a rider on this wave's capture fix.
- **Wave C (the standing deliverables)**: the mobile-nav 11-point probe — the **72nd consecutive** no-Tailwind-v4-bug proof (live at 375×812 through the real UI login on a freshly minted pair — the register + verify-email ceremony with the token extracted from the `core.email_outbox` body's confirm-URL scoped to the probe's own email; the 11 points: the hamburger aria-label flip, the 8-link drawer, the computed `transition-property: transform, translate, visibility`, the link navigation with auto-close to `/reports/`, Escape, the backdrop coordinate click, the X button, unmounted-after-close, zero console/page errors); the five-shot screenshot set (`login/dashboard/reports-p305.png` at 1280×720 + `p305-mobile-dashboard/nav-open.png` at 375×812) PIL-verified 5/5, md5-unique; the `.env.example` zero-drift sweep (the 48-row backend file covering every code-read variable — `TEST_REDIS_URL` the documented no-row by design; the web's keys covered — the commented rows + the framework built-ins; the root index intact); the vitest + playwright suites re-verified green via the established lanes (no config churn); the corpus re-pin AFTER the definitive observation (backend **5143**, vitest **1394**, e2e **86**, badge **6623**; the manifest note re-aimed to P305/session_616 + the F4 byte format restored; the runner expect-lines 5142 → 5143 ×3 sites; the version cells 3.126.0 → 3.127.0; the orchestration script 2.45.0; ledgersg_SKILL 2.81.0; the API guide's P305 Addendum; the poster's count cells + the sprint label + the plan links + the meta description; the docker family's count rows; the Hostinger rows; the PAD's Test Coverage rows; the CLAUDE backend row; the dev-sandbox SKILL's P305 notes at the ladder top).
- **NO schema rung — v1.2.101 HOLDS; the census HOLDS 48/158 both DBs.** Observed gates: pytest **5143/5143 zero-skip** (the definitive clean run — the baseline's 4 failures decomposed: 3 re-pin-owed poster-era pins [resolved by the re-pin] + 1 transient lint-gate flake [the mid-edit contamination class, green standalone]), vitest **1394/1394** (169 files), e2e **86/86** (the canonical `npm run test:e2e:full` minted-credentials runner), tsc 0, eslint 0, npm audit 0 high (both modes), ruff ×3 0, mypy 0/0 + tests 3428/3428, warnings-ratchet 0/0, census 48/158 both DBs, `make schema-parity` PARITY across the 11 dimensions (the direct invocation with the PG env contract), mobile-nav 11/11 (the 72nd consecutive), screenshots PIL-verified 5/5, the durable eyJ sweep tree-wide → zero live literals, the archive-tier Z_SANDBOX sweep → zero surviving values, badge **6623**.
- **The REGISTERED items after P305**: the CON-M2 FROM-version residual (re-validated — the 13-script inventory + the naive-adoption trap documented; the next doctrine-class pass's row with the FROM-aware design constraint), and the standing rows unchanged (the owner-side revocation family, the tax-owner ruling family, FIN-01 netting, OPS-01 pagination, BCRS, SB-I, S-L2, the step-up sid alignment, the org-FK family, the p243 family's raw env-honour, the parity gate's fixed scratch name + hardcoded census ratchet + the D3 views-dimension latent, A2 status-blind membership, the dropped VERBOSITY belt, the CI-lane follow-ups, D1's ledger COMMENT [rung-bound], D2's mint family boundary, the t3 header coupling, the certification-copy phrasing note, the pre-existing stale cells [the N-3 doctrine class: the poster's 41-vs-40 split], the loose `isdigit()` sites [no int() consumer], the `.before` hygiene file [owner-bound to CON-C1], Django 6.1 [the standing skip], z-mirror [the row closed on the received feedback — the next cycle re-aims at 5143 through the manifest-driven runner]).

## [3.126.0] — 2026-12-25 — P304: the file-side's own doctrine + the audit's own honesty — the E111 family's last unaligned surface joins: backend 5140 → 5142, vitest 1394 (holds), e2e 86 (holds), badge 6620 → 6622

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-25_P304.md`; the standing mandate — the P303 changeset self-audit over commit `c408efb4`, the three channels: a fresh-eyes subagent pass + a personal source verification of every finding + the register re-validation, PLUS the owner's post-P303 landing `e91e06e0` — `docs/session_613.md` + the consolidation register's wave-4 re-validation §14, all validated at HEAD this session): the fresh-eyes register verified the P303 code changes genuinely comment/docstring-only (no behavior bytes; the p234 pin re-aim sound — both alternation branches verified) with the residue all doc-precision: F1 the prior manifest note's Wave C sentence described an intermediate state (the parenthetical re-aim) as the committed end state (the brief was replaced wholesale by the re-pin); F2 four "no test bytes"/"byte-identical" overstatements (the docker-script header, the worklog clause, the P303 plan, the API guide's sentence — the first two era-locked, the living sites qualified at P304); F3 the prior log's "the two comment-touched files re-run green 12/12" mislabeled the count (the two touched files carry 8 tests, re-run this session 8 passed; 12/12 is the p233+p234 corpus-pin pair, re-run this session 12 passed); F4 the P303 plan's "44 settings reads" figure was the stale P302-era number (the live count is 48); F5 the dev-sandbox SKILL's P303 notes block sat one position too low in the newest-first ladder (P302 → P303 → P301); F6 DEPLOYMENT's expect line carried a duplicated "[+23 the P293 rows" clause (this session's own verification found TWO more siblings on the same line — the p215 and p199 wave-ledger labels, all three collapsed).
- **Wave A (the file-side's own doctrine — the P303-registered F6 row, dispositioned by the doctrine pass)**: the E111 file-side header read in `base.py` joins the family's canonical triplet doctrine — the parsed header passes the same `isascii() and isdigit()` + no-leading-zero guard the ledger rows have passed since P301/P302; a malformed FILE header (a leading-zero `'1.2.0101'`, an Arabic-Indic `'1.2.١٠١'`) answers the NEW malformed-header warning arm (id `ledgersg.E111`, naming the non-canonical header and the hand-edit-past-the-stamper's-gate path it surfaces) instead of the numeric-equal false silent — both shapes reproduced live by this session's own probe before the fix (the regex matched both; both parsed to `(1, 2, 101)` and equated a canonical ledger → `[]`). +2 pins in `tests/security/test_e111_file_header_p304.py` (t6 the leading-zero header, t7 the Arabic-Indic header — both RED-first observed on the pre-fix tree, the file-side read mocked via `pathlib.Path.read_text`, the ledger stubbed canonical); the E111 family slice 7/7 (p300 2 + p301 3 + p304 2); the live boot check re-observed clean (the real canonical header v1.2.101 equates the live ledger — no false fire). The threat-model note stands in the warning's own prose: the file is repo-controlled and stamper-gated — the arm surfaces the hand-edit (the defense-in-depth the family's own never-false-silent doctrine demands). Backend **5140 → 5142**.
- **Wave B (the audit's own honesty)**: the manifest note re-aimed by this wave's re-pin (the F1 class recorded — the note narrates the committed end state, not an intermediate); the living overstated sites qualified (the API guide's "byte-identical" sentence — this entry's own class; the docker script's 2.44.0 header carries the accurate "plus the two file-side pins"); the dev-sandbox SKILL's P303 notes block moved above the P302 block (the newest-first ladder restored; the P304 block inserted at the top); the DEPLOYMENT expect line's three duplicated clauses collapsed to one each (the lineage chains unchanged). The era-locked miscounts (F3's "12/12", F4's "44") stay immutable history — the corrections documented in this entry and the session log.
- **Wave C (the standing deliverables)**: the mobile-nav 11-point probe — the **71st consecutive** no-Tailwind-v4-bug proof (live at 375×812 through the real UI login on a freshly minted pair — the register + verify-email ceremony with the token read from the `core.email_outbox` row scoped to the probe's own email, the P303-documented extraction trap honored); the five-shot screenshot set (`login/dashboard/reports-p304.png` at 1280×720 + `p304-mobile-dashboard/nav-open.png` at 375×812) PIL-verified 5/5, md5-unique (the reports shot re-captured after the first attempt caught the login-bounce class — byte-identical to the login shot, caught by the md5 check itself); the `.env.example` zero-drift sweep (the 48 backend settings reads covered — `TEST_REDIS_URL` the documented no-row by design; the web's 10 keys covered — the commented rows + the framework built-ins; the root index intact); the corpus re-pin AFTER the definitive observation (backend **5142**, vitest **1394**, e2e **86**, badge **6622**; the manifest note re-aimed to P304/session_614; the runner expect-lines 5140 → 5142 ×3 sites; the version cells 3.125.0 → 3.126.0; the orchestration script 2.44.0; ledgersg_SKILL 2.80.0; the API guide's P304 Addendum; the poster's count cells + the sprint label + the plan links; the docker family's count rows).
- **NO schema rung — v1.2.101 HOLDS; the census HOLDS 48/158 both DBs.** Observed gates: pytest **5142/5142 zero-skip** (the definitive clean run), vitest **1394/1394** (169 files), e2e **86/86** (the canonical `npm run test:e2e:full` minted-credentials runner, the logout-blacklist teardown green), tsc 0, eslint 0, npm audit 0 high (both modes), ruff ×3 0, mypy 0/0 + tests 3428/3428, warnings-ratchet 0/0, census 48/158 both DBs, `make schema-parity` PARITY across the 11 dimensions (the direct invocation with the PG env contract), mobile-nav 11/11 (the 71st consecutive), screenshots PIL-verified 5/5, the durable eyJ sweep tree-wide → zero live literals, badge **6622**.
- **The REGISTERED items after P304**: the CON-M2 FROM-version pre-check residual (the pre-P244 apply scripts' DDL-before-census ordering — the named residual stays the next doctrine-class pass's row: the scripts are era-locked apply paths whose rungs are applied everywhere live), the mirror summary's own "re-aims at 5139" line (the owner's era-locked round log — informational; the manifest-driven runner now at 5142), and the standing rows unchanged (the owner-side revocation family, the tax-owner ruling family, FIN-01 netting, OPS-01 pagination, BCRS, SB-I, S-L2, the step-up sid alignment, the org-FK family, the p243 family's raw env-honour, the parity gate's fixed scratch name + hardcoded census ratchet + the D3 views-dimension latent, A2 status-blind membership, the dropped VERBOSITY belt, the CI-lane follow-ups, D1's ledger COMMENT [rung-bound], D2's mint family boundary, the t3 header coupling, the certification-copy phrasing note, the pre-existing stale cells [the N-3 doctrine class: the poster's 41-vs-40 split], the loose `isdigit()` sites [no int() consumer], the `.before` hygiene file [owner-bound to CON-C1], Django 6.1 [the standing skip], z-mirror [the owner's — the next cycle re-validates this wave's file-side change at 5142]).

## [3.125.0] — 2026-12-25 — P303: the doctrine's true name + the census class's completion — a doc-side wave: backend 5140 (holds), vitest 1394 (holds), e2e 86 (holds), badge 6620 (holds)

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-25_P303.md`; the standing mandate — the P302 changeset self-audit over commit `eb7d3617`, the three channels: a fresh-eyes subagent pass + a personal source verification of every finding + the register re-validation, PLUS the owner's post-P302 mirror landing `42c5931e` — `docs/session_611.md` the z-mirror tunnel-hang round [the Category R `allowedDevOrigins` fix in `next.config.ts`, the class-Q §18 sanity-check fix in `z_sandbox_sanity_check.py`, the mirror test summary, the procedure doc's Category R section] — all validated at HEAD this session): the fresh-eyes register found the P302 CODE clean (the 14-shape equivalence probe over the guard; the t5 pin reproduced RED live on the pre-P302 tree; the full suite re-run 5140/5140 inside the audit) — the actionable residue all doc-side: F1 the z-sandbox SKILL's P302 brief carried the P301 changeset's description under the P302 label (the off-by-one-wave class); F2 DEPLOYMENT §4b's census expect read `46` while a fresh v1.2.101 load answers 48; F3 DEPLOYMENT's two census queries unfiltered (the exact Wave-C class); F4 the doctrine function's NAME wrong across the wave's own prose — it is `_is_canonical_triplet`, never the `_is_canonical_tuple` the P301/P302 prose propagated into 10+ surfaces (the clause content accurate everywhere); F5 the refresh summary's relabeled row carried a duplicated clause.
- **Wave A (the doctrine's true name — F4)**: `_is_canonical_triplet` restored across the LIVING surfaces — the guard's own comment in `base.py`, the t5 module docstring, the API guide's three addendum sites, the dev-sandbox SKILL's partial-alignment lesson row; the manifest note rides the re-pin; the era-locked history (session logs, CHANGELOG history, the P301/P302 plans, commit messages) stays immutable (the F5-class certification-copy doctrine — the correction documented here). Comment-only: the touched files re-run green (12/12), mypy clean, no test bytes.
- **Wave B (the census class's completion — F2 + F3 + the registered HF_SPACE sites; BOTH stale expects re-derived by this session's own live probes)**: DEPLOYMENT §4b's table-census expect re-derived 46 → **48** with the full rung chain (+P244 `core.schema_rung_history`, +P249 `gst.invoicenow_coverage_document`, +P251 `core.session_revoke` — the census 47/154 → 48/157 at v1.2.86; live: 47 relations + the 1 domain view `audit.org_event_log`); the money-column expect re-derived 48 → **73** (re-measured live on BOTH databases — the fresh-eyes pass had missed this second stale expect; found by this session's own Wave-B verification of the doc's own queries); the §4 prose re-aimed from the v1.2.33-era "38 tables + 1 view = 39" to the v1.2.101 shape with the framework-table truth corrected (django_*/token_blacklist_* land in `public` — the old prose's true half — while the auth_* family lands in `core` once `manage.py migrate` runs: the P62/P299 posture); the §4b + §12 restore queries adopt the `auth_`-excluding form (a pytest-touched volume reads 50 unfiltered — the `core.auth_group`/`core.auth_group_permissions` residue); the registered TROUBLESHOOT_HF_SPACE sites (the diagnostic + the entrypoint TABLE_COUNT) scoped the same — the census class closes completely.
- **Wave C (the prose honesty residue — F1 + F5)**: the z-sandbox SKILL's upstream brief parenthetical re-aimed to the wave's actual content (ending the label↔content off-by-one-wave lag; then re-aimed again by this wave's own re-pin to the P303 brief with the counts holding); the refresh summary's duplicated "session_609 is the owner's upload…" clause collapsed to one (the lineage chain unchanged).
- **Wave D (the standing deliverables)**: the mobile-nav 11-point probe — the **70th consecutive** no-Tailwind-v4-bug proof (live at 375×812 through the real UI login on a freshly minted pair — the register + verify-email ceremony with the token read from the `core.email_outbox` INSERT when the e2e runner's traffic floods the log tail); the five-shot screenshot set PIL-verified 5/5 (md5-unique; `login/dashboard/reports-p303.png` at 1280×720 + `p303-mobile-dashboard/nav-open.png` at 375×812); the `.env.example` zero-drift sweep (the 48 backend settings reads covered — `TEST_REDIS_URL` the documented no-row by design; the web's keys covered — `NODE_ENV` the framework built-in, `E2E_DEMO_*` documented commented rows; the root index intact); the vitest + playwright suites re-verified green via the established lanes (no config churn — the P295+ settled shape); the corpus re-pin AFTER the definitive observation (a counts-HOLD wave: the manifest note re-aimed to P303/session_612, the runner expect-lines hold at 5140, the version cells 3.124.0 → 3.125.0).
- **NO schema rung — v1.2.101 HOLDS; the census HOLDS 48/158; the count 5140 unchanged — one corpus pin re-aimed in-step** (the definitive run caught the p234 target-sentence pin demanding the "moves the target to" verb a counts-HOLD wave must not write; the regex now accepts both forms — the P300/P299 pin-re-aim precedent; every fix else doc/comment-level). Observed gates: pytest 5140/5140 zero-skip (the definitive run), vitest 1394/1394 (169 files), e2e 86/86 (the canonical `npm run test:e2e:full` minted-credentials runner, the logout-blacklist teardown green), tsc/eslint 0, npm audit 0 high (both modes), ruff ×3 0, mypy 0/0 + tests 3428/3428, warnings-ratchet 0/0, census 48/158 both DBs, `make schema-parity` PARITY across the 11 dimensions (the direct invocation with the PG env contract), mobile-nav 11/11 (the 70th consecutive), screenshots PIL-verified 5/5, the durable `eyJ[A-Za-z0-9_.-]{20,}` sweep zero live literals, badge **6620 (holds)**.
- **The REGISTERED follow-ups**: the file-side header-read asymmetry (the regex + naive int parse would accept a leading-zero FILE header while ledger rows of the same shape are malformed-skipped — repo-controlled, stamper-gated; the next doctrine pass's row), the mirror summary's own "the next mirror cycle re-aims at 5139" line (the owner's era-locked round log — the manifest-driven runner holds at 5140, the next mirror cycle re-aims automatically), and the standing owner rows (the revocations, the `.before` hygiene file bound to the CON-C1 remediation, D1's ledger COMMENT [rung-bound], D2's mint family boundary, D3's views-dimension latent, the t3 header coupling, the loose `isdigit()` sites [no int() consumer], the pre-existing stale cells [the N-3 doctrine class], Django 6.1 [the standing skip], z-mirror — the owner's, the next cycle re-validates the P302 code-level change at 5140).

## [3.124.0] — 2026-12-25 — P302: the guard's own completion — the leading-zero clause + the register's feedback rows — backend 5139 → 5140, vitest 1394 (holds), badge 6619 → 6620

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-25_P302.md`; the standing mandate — the P301 changeset self-audit over commit `b15eeebd`, the three channels: a fresh-eyes subagent pass + a personal source verification of every finding + the register re-validation, PLUS the owner's post-P301 audit landing `a5b2a19c` — `docs/session_609.md` + the consolidation register's wave-3 re-validation section §13, the first bidirectional round: the register's findings drove P299/P300 remediations the register then verified): **Wave A (the fresh-eyes F1, verified live by this session's own probe)** — the P301 isascii alignment was PARTIAL: the family's canonical `_is_canonical_tuple` (`scripts/_stamp_schema_rung.py`) ALSO rejects `len(part) > 1 and part.startswith("0")`, so a DB-reachable row `'1.2.0101'` (the column is VARCHAR(20) with no format CHECK) still passed the P301 guard, parsed `int('0101')` → 101 → the tuple (1, 2, 101) EQUATED the file header v1.2.101 → the check answered `[]` — the FALSE SILENT, the exact masking class the P301 t4 pin closes for the Nd shape. The clause joins the guard verbatim (clause-for-clause `_is_canonical_tuple` alignment); +1 pin (`tests/security/test_e111_rung_drift_p301.py` t5 — the leading-zero-only ledger answers the "none (no readable rung rows)" warning posture), RED-first (the probe observed `[]` on the pre-fix tree), GREEN with the clause (the E111 family slice 15/15).
- **Wave B (the prose honesty rows, all verified at source)**: the b3 docstring's INVERTED month-set corrected (`test_missing_periods_quarterly_p298.py` — "the registration month is ITSELF a calendar anchor on {Mar, Jun, Sep, Dec} and one month earlier on the rest" was doubly wrong: the anchor arithmetic `steps = m % 3` puts the ITSELF-anchor on {Jan, Apr, Jul, Oct}, the NEXT month on {Mar, Jun, Sep, Dec}, TWO months later on {Feb, May, Aug, Nov}; the anchor is always at-or-after; the "~4-6 months" range corrected to ~5-7 — comment-only, the file re-runs 9/9 green, behavior byte-identical); the refresh summary's session-log row relabeled (`docs/session_606.md` label vs the `session_608` content — the incoherence the P301 re-aim installed; now the honest 604→609 lineage); the z-sandbox SKILL's P301 parenthetical de-duplicated (two back-to-back blocks both carried the P300 wave's description under the P301 label — one block, the P301 content); the Hostinger skill's arithmetic fossil re-derived ("4785 passed + this 1" — a stale P294-era summand ≠ 5139 — now "5139 passed + this 1 = 5140/5140", the true arithmetic); the "tree-wide scan" wording scoped to the sweep's actual file scope (`docs/archive/` — the scope-honesty class).
- **Wave C (the wave-3 register's row-22 feedback — the recipe's census scoping)**: the mirror procedure doc's census sites (§6 step-3 ×2, the §20 restore verification, two more) adopted the `auth_`-excluding form — a pytest-touched volume reads 50 unfiltered (the `--reuse-db` `core.auth_group`/`core.auth_group_permissions` residue) and the operator false-alarms "partial restore"; verified live on the touched test DB (50 unfiltered vs 48 filtered); the dev-sandbox SKILL's own census probe joined in-step (this wave's environment doc); the register's durable sweep pattern `eyJ[A-Za-z0-9_.-]{20,}` adopted for this wave's QA sweep (tree-wide → zero live literals); the TROUBLESHOOT_HF_SPACE sites REGISTERED (out of the named feedback's scope).
- **Wave D (the standing deliverables)**: the mobile-nav 11-point probe — the **69th consecutive** no-Tailwind-v4-bug proof (live at 375×812 through the real UI login on a freshly minted pair — the register + verify-email ceremony with the console backend's quoted-printable `=3D` normalization: the toggle, the drawer DOM `transition-[transform,translate,visibility]`, rect.x 0/-256, the computed `transition-property`, 9 anchors, body locked, Escape, backdrop, X, link navigation with auto-close — 11/11); the five-shot screenshot set PIL-verified 5/5 (md5-unique; the login shot after `cookies clear` + reload); the `.env.example` zero-drift sweep (the 44 settings reads covered; the web's 20 keys; the root index intact); the corpus re-pin AFTER the definitive observation (the manifest 5140/1394/86/6620/session_610, the runner expect-lines, the poster's 8 surfaces, AGENTS/PAD/CLAUDE/README/TESTING/DEPLOYMENT, the Hostinger skill's three rows, the docker family, the dev-sandbox header, ledgersg_SKILL's project_state, the orchestration script 2.42.0, the API guide's P302 Addendum).
- **NO schema rung — v1.2.101 HOLDS; the census HOLDS 48/158.** Observed gates: pytest 5140 collected (the interim definitive run: 5136 passed + 4 re-pin-owed corpus pins — the poster-era class — flipping green with the re-pin; the final clean run re-verified), vitest 1394/1394 (169 files, zero runtime warnings — no web surface change), e2e 86/86 (the canonical minted-credentials runner), tsc/eslint 0, npm audit 0 high (both modes), ruff ×3 0, mypy 0/0 + tests 3428/3428 (the pin file typed at birth — zero new findings), warnings-ratchet 0/0, census 48/158 both DBs, `make schema-parity` PARITY across the 11 dimensions (the auth_-scoped gate), mobile-nav 11/11 (the 69th consecutive), screenshots PIL-verified 5/5, badge 6620.
- **The REGISTERED follow-ups**: the certification-copy phrasing note (the commit-message-vs-docs interim count discrepancy — the fresh-eyes F5, immutable history), the pre-existing stale cells (the N-3 doctrine class: AGENTS/PAD "Last Updated", README's P293 milestone block, the poster's 41-vs-40 table-count header cell), the TROUBLESHOOT_HF_SPACE census sites, the loose `isdigit()` sites outside the version family (no int() consumer), and the standing owner rows (the revocations, the `.before` hygiene file bound to the CON-C1 remediation, D1's ledger COMMENT [rung-bound], D2's mint family boundary, D3's views-dimension latent, the t3 header coupling, Django 6.1 [the standing skip], z-mirror — the owner's, this wave's code-level change re-validates at the next run).

## [3.123.0] — 2026-12-25 — P301: the mirror's arithmetic made honest — the owner's round's own drift row closed + the parse guard's doctrine alignment — backend 5137 → 5139, vitest 1394 (holds), badge 6617 → 6619

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-25_P301.md`; the standing mandate — the P300 changeset self-audit over commit `9ed48159`, the three channels: a fresh-eyes subagent pass + a personal source verification of every finding + the register re-validation, PLUS the owner's 2026-12-25 z-mirror rebuild round's repo-side residue — owner commit `1dc5f15c`, its mirror re-run observed 43F/3S on a purged volume at the P299 tree, ALL six invocation classes J–O fixed by the owner inside `docker/`, none a code regression): **the drift row**: the owner's round reverted the runner's backend expect-lines to `5135` (the P299-tree count its mirror observed) OFF the HEAD manifest (`5137`) — the p178 count-parity gate RED, observed live as the baseline full-suite run's ONLY failure. **The companion row (the fresh-eyes pass's F1)**: the E111 parse guard's doctrine gap — the P300 repair's ledger-side guard `all(part.isdigit())` is LOOSER than the family's own canonical doctrine (`scripts/_stamp_schema_rung.py`'s `_is_canonical_tuple` guards with `part.isascii() and part.isdigit()`, its own comment naming "unicode digits" as the rejected class): a superscript row `'1.2.²'` passes the guard then `int('²')` raises OUTSIDE the SQL try/except — crashing the check registry itself (the docstring's own "Malformed ledger rows are skipped boot-safely (the never-crash clause)" violated); an Arabic-Indic row `'1.2.١٠١'` parses numeric-equal (`int('١٠١')` → 101) — a false-silent drift mask. Both shapes DB-reachable (the column is VARCHAR(20) with no format CHECK). The register's standing rows all HELD (the owner's new `docs/django_upgrade_from_v6.0.11_to_v6.1.4_concerns_and_recommendations.md` consulted — its staged-upgrade recommendation stays out of scope per the standing skip).
- **Wave A — the p178 closure + the isascii alignment (RED-first: the p178 row observed RED on the baseline; the t3/t4 pins observed RED on the pre-fix tree — `int('²')` escaping the registry; the numeric-equal parse answering a false silent)**: (A1) the three `5135` expect-lines in `docker/run_z_sandbox_tests.sh` re-aimed at the manifest — the owner's class-M `-u 65534` unprivileged pytest leg + `HOME=/tmp` + the nobody-owned ruff cache + the image-side bakes stay untouched, COUNTS ONLY. (A2) the ledger-side guard becomes `part.isascii() and part.isdigit()` — the stamper's own canonical doctrine, the one-line family alignment; both unicode shapes join the malformed class (skipped boot-safely). **+2 new pins** (`tests/security/test_e111_rung_drift_p301.py`): t3 the superscript crash pin (the stubbed `'1.2.²'` row answers the check WITHOUT raising; the verdict comes from the parseable rows alone) + t4 the Nd skip pin (the `'1.2.١٠١'`-only ledger answers the "none (no readable rung rows)" warning posture — never a tuple that equates the file version and masks drift).
- **Wave B — the archive tier's second residue (the fresh-eyes F2 — the P300 wave's own "ZERO residue" QA-gate claim was overstated)**: 5 eyJ placeholder literals across 2 more `docs/archive/` files (`README_v2.md` ×3 — the `"eyJ..."` truncated shapes; `AUTHENTICATION_FLOW_REMEDIATION_PLAN.md` ×2 — the `eyJ0eXAiOiJKV1QiLCJhbGc...` header variant) redacted to the `[REDACTED-SESSION-CREDENTIAL-P301 — see the register; placeholder class]` marker (the placeholder-honest distinction: these were never live credentials — no revocation owed, unlike the P300 full-token marker). The tree-wide QA gate re-run: `grep -rn eyJ docs/archive/` answers ZERO — the P300 claim true at HEAD.
- **Wave C — the b3 re-anchor's prose honesty (the fresh-eyes F3, comment-only, the pinned behavior byte-identical — the file re-runs 9/9 green)**: the pre-P298 walk named CALENDAR-anchored (the 1/4/7/10 grid the P298-era docstring names — never "anchored on the registration month, stepping 3"); the 12-of-12 claims scoped to their two verified invariants (the HEAD walk's disclosure non-empty on every clock month + the guard-removal drill listing the still-open quarter on every clock month — the reverted walk's own discrimination stays 4-of-12, the P298 birth's bound); the "always the registration's NEXT month" claim conditioned to its 4-of-12 residue clock months {Mar, Jun, Sep, Dec}; the drill's RED row named 2026-10-01→2026-12-31 (a quarterly grid's cursor months never include December itself).
- **Wave D — the standing deliverables**: the mobile-nav 11-point probe — the **68th consecutive** no-Tailwind-v4-bug proof (live at 375×812 through the real UI login on a freshly minted pair — the register + verify-email ceremony) + the five-shot screenshot set (PIL-verified 5/5, md5-unique) + the `.env.example` zero-drift sweep (the root index + both app templates — 48 backend keys covering every settings read) + the corpus re-pin AFTER the definitive observation (the manifest 5139/1394/86/6619/session_608; the runner expect-lines joining the manifest — p178's own doctrine; the poster; AGENTS/PAD/CLAUDE/README/TESTING/DEPLOYMENT; the Hostinger skill; the dev-sandbox skill's header; both docker lines; the refresh summary's counts + session-log rows; the orchestration script 2.41.0).
- **NO schema rung — v1.2.101 HOLDS; the census HOLDS 48/158** (the test DB's auth-residue is the P299-documented posture). Observed gates: pytest **5139/5139** zero-skip after the corpus re-pin (the definitive run's 3 re-pin-owed answered by the pin; all corpus gates 27/27), vitest 1394/1394 (169 files, zero runtime warnings — no web surface change), e2e 86/86 (the canonical minted-credentials runner), tsc/eslint 0, npm audit 0 high (both modes), ruff ×3 0, mypy 0/0 + 3428/3428, warnings-ratchet 0/0, census 48/158 both DBs, `make schema-parity` PARITY across the 11 dimensions (the auth_-scoped gate), mobile-nav 11/11 (the 68th consecutive), screenshots PIL-verified 5/5, badge **6619**. The registered follow-ups: the ledger table's stale MAX(version) COMMENT (fold into the next rung), the mint doctrine's family boundary (p130/p34/p286 sites), the parity gate's views-dimension auth_ exclusion (pre-existing latent).

## [3.122.0] — 2026-12-25 — P300: the boot gate's own arithmetic — the E111 lexical-max repair + the landed update report's archive-tier redaction — backend 5135 → 5137, vitest 1394 (holds), badge 6615 → 6617

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-25_P300.md`; the standing mandate — the P299 changeset self-audit over commit `08318bab`, the three channels: a fresh-eyes subagent pass + a personal source verification of every finding + the register re-validation, PLUS the first post-wave audit landing since the corpus — `docs/Independent_Code_Review_Audit_Report_2026-12-23_consolidated_report_update.md`, owner commit `1c66a39b`, its verdict table re-validated at HEAD: H3/M4/H5/L2/L4 resolved ✓, M2 largely, C2/C3 partial, M8 more closed, the 14 open rows all owner-side or ruling-bound): **the headline pair (A1+A2, the interlocked defects)**: the P244 E111 rung-drift boot check executed `SELECT max(version)` — the VARCHAR **lexical** max — so a fully-runged volume holding BOTH '1.2.99' and '1.2.101' rows answered '1.2.99' ('9' > '1' at the patch position) and the check FALSE-FIRED "the ledger trails the file" on every volume that had received all rungs since v1.2.100 landed (P294) — observed live on BOTH dev databases (the histories contain the 1.2.100/1.2.101 rows; the lexical max reads '1.2.99'; `manage.py check` fired the false warning first-hand). The doctrine existed for exactly this (`_version_tuple` — `scripts/_stamp_schema_rung.py:86`; the P294 a2-probe fix's own comment: "the stamper's own `_version_tuple` doctrine exists for exactly this") — the P244 boot check was the family's missed member. **The interlock**: the p244 a6 pin's aligned-arm filter `endswith("schema_rung_drift")` NEVER matched the check's real id `ledgersg.E111` (verified False) — the "aligned tree answers no E111" assertion was a TAUTOLOGY that masked the false warning the moment v1.2.100 landed; its docstring also promised a "trailed ledger" arm the test never had. The register's standing rows all HELD. The recycle dropped the services (PG17 + Redis re-brought-up; both DBs at census 158 policies; the dev servers restarted for the probe).
- **Wave A — the E111 numeric truth (A1+A2, RED-first: the corrected aligned arm FAILED on the current tree — the live test DB's trap shape)**: the check fetches the version ROWS and computes the numeric-tuple max (the `_version_tuple` doctrine, a local triplet parse; malformed rows skipped boot-safely; the empty ledger keeps the warning posture — a file at the current rung over an empty ledger IS drift); the warning renders the TRUE newest rung; the file version parses the same way. The a6 pin re-aimed in place: the filter matches the real id + the promised drifted arm lands (the stubbed trailed ledger carrying the trap interlude — its true newest 1.2.100 named, never the lexically-taller 1.2.99). **+2 new pins** (`tests/security/test_e111_rung_drift_p300.py`): the stubbed trap pair (the fully-runged ledger {1.2.98…1.2.101} answers SILENT; the trailed arm names the true newest) + the t2 auth_-premise guard (the schema file owns no auth_-prefixed table in the seven app schemas — the P299 parity-gate exclusion's premise pinned; the moment a rung adds one, the pin forces the exclusion to be re-scoped).
- **Wave B — the CON-C3 archive-tier redaction (the landed update report's one actionable expansion)**: 9 committed JWT literals across 3 `docs/archive/` files redacted at HEAD to the `[REDACTED-SESSION-CREDENTIAL-P300 — revoke the lineage; see the register]` shape (the 3 FULL HS256 access tokens in `docs_updated.md` + the truncated mock shapes in the two API reports — including the `eyJ0eXAiOi…` header variants an `eyJhbGciOi`-only grep misses; the sweep regex `eyJ[A-Za-z0-9_.-]{20,}` covers the whole detection class). The tree-wide QA gate: `docs/archive/` answers ZERO `eyJ` residue. The revocation + the git-history scrub stay owner-side (the register's standing row, joined by the archive lineage family).
- **Wave C — the b3 clock re-anchor (C1, the fresh-eyes pass's Medium)**: `test_b3`'s registration (TODAY − 120d floored → 2026-08) left the pin VACUOUS on the current clock — under the P299 anchor a NULL-offset org registered August walks its first period 2026-10-01→2026-12-31 (not yet ended) → `missing == []` → the assertion loop never ran (a no-op implementation passed it) and the comment "the previous ones are missing" was factually false. The re-anchor is clock-relative and lands on the CURRENT month's own residue class mod 3, ~7+ months back: the pre-fix walk's cursor grid then necessarily CONTAINS the current month (the 4-of-12 discrimination widened to 12-of-12 — the removal drill verified RED on the reverted pre-P298 walk, the still-open quarter 2026-12-01→2026-12-31 caught) + the `assert missing` non-vacuity guard (a vacuous pass is the C1 defect's own shape).
- **Wave D — the parity gate's doc-truth tail (D1+D2)**: the exit-contract docstring names the both-fail precedence (a FAILED scratch-drop answers exit 2 even when drift was already found — the infra bucket outranks the drift verdict; the drift message still prints) + the `_psql()`/`_validated_user()` refusal prints join `stderr` (the finally-drop's own convention); D2 lands as Wave A's t2 premise guard.
- **NO schema rung — v1.2.101 HOLDS; the census HOLDS 48/158.** Observed gates: pytest 5137 collected — 5134 + the 3 re-pin-owed (the expected poster-re-pin class) → the corpus re-pin → the final clean definitive run; vitest 1394/1394 (169 files, ZERO warnings — no web surface change, the baseline IS the final-tree observation); e2e 86/86 (the canonical `npm run test:e2e:full` minted-credentials runner); tsc/eslint 0; npm audit 0 high (both modes); ruff ×3 0; mypy 0/0 + 3428/3428 (the new P300 file typed at birth — zero new findings); warnings-ratchet 0/0; census 48/158 both DBs (the test DB's auth-residue is the P299-documented posture); `make schema-parity` PARITY across 11 dimensions (the auth_-scoped gate, re-run green post-Wave-D); mobile-nav 11/11 (the 67th consecutive no-Tailwind-v4-bug proof, live at 375×812 through the real UI login); screenshots PIL-verified 5/5 (md5-unique); the badge 6617.
- **The in-wave empirical find (the definitive run's own flake, fixed family-wide)**: the first full run's single failure — `uq_account_org_code` UniqueViolation (org 0016afff…, code 3566) inside the p274 l3 test — reproduced the P294 run-unique-mint doctrine's own class: the settlement-family fixtures minted account codes from `uuid4().hex[:3]` (12 bits — 4096 values, `:04d`), so within-org collisions ride the birthday bound across the suite's back-to-back mints. The family repair: all **15 mint sites across 9 test files** widened to `hex[:7]` (28 bits) formatted `:08d` — inside the schema's own code constraint (`CHECK code ~ '^[0-9]{3,10}$'`); all 9 family slices re-run green (57/57).
- **The corpus re-pin (after the definitive observation)**: the manifest (5137/1394/86/6617, session_606 + the P300 note), the poster (sprint P300 + the counts + both plan links + the meta description), AGENTS/PAD/CLAUDE/README/TESTING/DEPLOYMENT (the status lines, Key Metrics, Total Passing, the expected-output comments, the badge URL), the Hostinger skill (the p110 arithmetic row + the two end-state rows), both docker lines (the runner expect-lines 5137, the README totals, the refresh summary's counts + session-log rows + the P300 wave row), the dev-sandbox skill (the header count + the P300 session notes), the API guide's P300 Addendum, the orchestration script 2.40.0. The REGISTERED rows after P300: the standing owner rows (the PAT + lineage revocations — joined by the archive JWT lineage, the git-history scrub, branch protection, the dev-mirror posture family, Django 6.1, z-mirror), the tax-owner ruling family, FIN-01, OPS-01, BCRS, SB-I, S-L2, the step-up sid, the org-FK family, the p243 family's raw env-honour, the parity gate's fixed scratch + census ratchet, A2 status-blind membership, the CI-lane follow-ups, and the fresh-eyes I-class rows (the clock-gated pins, the raw PGUSER argv re-read, the legit-$ refusal nuance, the source-text c-pins).

## [3.121.0] — 2026-12-25 — P299: the prescribed grid's own disclosure — the P298 changeset self-audit's validated set + the pin re-aims — backend 5124 → 5135, vitest 1393 → 1394, badge 6603 → 6615

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-25_P299.md`; the standing mandate — the P298 changeset self-audit over commit `455f286e`, the three channels: a fresh-eyes subagent pass + a personal source verification of every finding + the register re-validation): **1 High, 5 Medium, 6 Low** — the headline High (A1): the P298 quarterly fix anchored `get_missing_filing_periods`' cycle on the REGISTRATION month, justified by "the org model does not carry" the IRAS assignment — **factually false**: `Organisation.gst_prescribed_offset_months` (P111/v1.2.19) IS the carried IRAS-assigned prescribed accounting period offset, and the whole prescribed-grid family (`create_return_periods`, `current_prescribed_period`, `last_ended_prescribed_period`) anchors on `(m − offset) mod 3 == 0` — the P298 disclosure was the family's odd one out (a NULL-offset org registered February walked Feb/May/Aug/Nov "missing" forever while its real returns' Apr/Jul/Oct/Jan starts were never credited — the membership is `period_start` equality, so the grids never intersect). No new audit report landed after the consolidated corpus (its roadmap's actionable rows were all executed or registered by P298; its residual-risk point (a) answered by this sandbox's executed gates). The register's standing rows all HELD. The environment persisted (PG17 + Redis + both DBs at census 158 policies; the dev servers restarted for the probe).
- **Wave A — the prescribed-grid re-fix (A1 + D2 — the wave's one product-code fix)**: `get_missing_filing_periods` joins the prescribed-grid family — the QUARTERLY cycle anchors on the org's own `gst_prescribed_offset_months` (NULL = the calendar grid Jan/Apr/Jul/Oct), the FIRST anchor at-or-after the registration month (day-insensitive — the create path's own quarterly branch); the MONTHLY first period joins the create path's P158 forward anchor (a day-1 registration's first period is the registration month; a mid-month registration's first period is the FOLLOWING month — the registration month was never a prescribed period). The P298 docstring's false justification corrected in-step; the P298 entry's wrong claim named here (the release records stay frozen — the correction lands in the next entry, the corpus-tail convention). The re-aims: `test_b2` (pinned the P298 bug shape — Feb reg → Feb→Apr; the corrected contract: Feb reg + NULL offset → **Apr→Jun**, Feb/Mar never named) + the standing pins verified re-green (g4/g6 day-1 monthly regs, b1/b4 Jan calendar anchors, b3/b5 assertion-based). +4 new grid pins (a1 the offset grid — an offset=1 org registered 2026-01-15 owes Feb→Apr first, never Jan→Mar, RED-verified; a3 the monthly forward anchor — a Jan-15 monthly registrant owes February first, never January, RED-verified; a4 THE CREATE-GRID PARITY PIN — `create_return_periods` from the registration date, then the disclosure must name nothing missing, and the deleted-row disclosure names exactly that period, RED-verified; a5 the `CaptureQueriesContext` N-independence pin — ~83 walked periods answer ≤3 queries, the N+1 regression guard). The grid-family slice re-verified green: 78/78 (the prescribed-anchor P111/P158 invariants, the dashboard period-truth family, the period-creation integrity, the P193 overlap family).
- **Wave B — the test-quality repair (B1 + B2 + B3)**: the banking guard pin re-aimed at the BEHAVIOR — a `console.warn` spy opens all four dialogs (Receive/Make/Import through the real BankingClient tabs + Reconcile through the expanded transaction row) and asserts NO Radix `Missing … Description` warning — comment-immune (the P298 source-count pin matched the file's OWN comment literals: 8 matches, 4 real + 4 in the P298 comments — deleting all four real attributes still passed it; the drill: removing one attribute now fails BOTH the behavior pin and the comment-stripped exact-count pin). `test_b3`'s docstring claim corrected (it discriminates only in the four calendar-quarter months — the P298 wave's own RED observation rode one of them). The Reconcile dialog's own hooks join the test's mock set (`useSuggestMatches`/`useReconcileTransaction` — the P19-era opens never reached them).
- **Wave C — the schema-parity gate's exit contract (C1-C4 + the empirically-found residue)**: `scripts/schema_parity_check.py` — (1) `_psql()` validates every candidate `is_file` (the P296 doctrine: a dead end answers the TYPED refusal — SystemExit 2, never an untyped `FileNotFoundError`); (2) the fresh-schema-load failure answers the INFRA exit (2 — "the comparison itself could not run"), never drift's 1; (3) `PGUSER` is validated a bare SQL identifier (`^[A-Za-z_][A-Za-z0-9_]*$`) before ANY DDL interpolation — a hostile value (statement separators) answers the typed refusal, never rides the CREATE/DROP; (4) the finally-drop's failure is LOUD (stderr + SystemExit 2 — a leaked scratch database never rides a green PARITY); (5) THE EMPIRICAL FINDING (observed live this wave: the gate answered exit 1 at census 50/158 after any pytest session): the Django test runner's auth family (`core.auth_group` + `core.auth_group_permissions`, created live-side by pytest `--reuse-db`, carrying `ledgersg_app` grants via ALTER DEFAULT PRIVILEGES) is scoped OUT of the census and every table-scoped dimension — the comparison is the FILE'S OWN object set, like-for-like; the file owns no `auth_` table in the seven app schemas (`public.auth_permission` is outside the scanned schemas). +7 contract pins (`tests/security/test_schema_parity_contract_p299.py` — the source-level guards + the two live module-level refusal probes, both exiting before any DB connection). The gate re-run GREEN end-to-end at the hardened tree (PARITY across all 11 dimensions).
- **Wave D — the doc-truth tail**: `_rung_pre_flight.py`'s stale docstring corrected (p288/p294 now DELEGATE — the module IS the reference implementation); the return_service + test-module docstrings corrected in-step with Wave A; the banking test file's P298 narrative re-headed (the P299 pin re-aim note).
- **NO schema rung** — v1.2.101 HOLDS (every fix is service/test/script/doc level; the P293/P296/P297/P298 no-rung precedent); the census HOLDS 48/158 on both DBs.
- **The gates (all observed first-hand)**: pytest **5135 collected — 5131 passed + 4 poster re-pin-owed → the corpus re-pin → the final run's count** · vitest **1394/1394** (169 files, ZERO warnings) · e2e `npm run test:e2e:full` **86/86** · tsc 0 · eslint 0 · `npm audit` **0 high** (the P298 closure holds) · `make lint` ×3 0 · `make lint-mypy` 0/0 + `make lint-mypy-tests` **3428/3428** (the +6 mypy regression in the new test file fixed in-wave — the typed `_load_module` shape) · `make warnings-ratchet` 0/0 · the `.env.example` sweep zero drift (47 backend reads + 1 web read) · census **48/158** both DBs at **v1.2.101** · `make schema-parity` **PARITY across all 11 dimensions** (the auth_-scoped fresh-vs-live diff, re-run after the hardening) · the mobile-nav 11-point probe **11/11 — the 66th consecutive no-Tailwind-v4-bug proof** (live at 375×812 through the real UI login: `transition-[transform,translate,visibility]` in the DOM, rect.x 0/-256, the computed transition-property, 9 anchors, body locked, Escape, backdrop, X, link navigation with auto-close) · screenshots PIL-verified **5/5** (login/dashboard/reports at 1440×900 + mobile-dashboard/mobile-nav-open at 375×812 — all five unique, md5-verified) · the badge **6603 → 6615**.
- **The REGISTERED items after P299**: the standing owner rows unchanged (the PAT/lineage revocation + the git-history scrub decision + branch protection [owner-side]; the tax-owner ruling family [the staggered-cycle ASSIGNMENT for NULL-offset orgs whose real-world cycle is staggered — a data-entry fact, not a model gap; the InvoiceNow period basis, the applicability cohorts, the ME mapping], FIN-01 netting, OPS-01 pagination + the bounded-batch row, BCRS disclosure, SB-I invariants, S-L2 advisory-lock, the step-up sid alignment, the org-FK family beyond banking.payment, the dev-mirror posture family [ignored by design], Django 6.1 [skipped], z-mirror [the owner's, independent — this wave's code-level changes re-validate at the mirror's next run; NO rung to apply]) + the P298 registered rows (H-04 corpus-edit, the v1.2.89→ladder parity harness [CI-lane], the mirror web-container's setup failures) + this wave's info rows (A2 status-blind membership [the honest default — a DRAFT return IS an unfiled statutory return], D1 the dropped VERBOSITY belt [redundant — the text-match belt carries the class], the p243 family's raw env-honour [the portability contract], the parity gate's fixed scratch name + hardcoded census ratchet [the family convention]).

## [3.120.0] — 2026-12-25 — P298: the audit corpus's own convergence — the seven reports' validated actionable set + the owner-mandated deliverable wave — backend 5113 → 5124, vitest 1392 → 1393, badge 6591 → 6603

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-25_P298.md`; every row re-validated at HEAD `c45a818d` before planning): the seven NEW independent audit reports (`docs/Independent_Code_Review_Audit_Report_2026-12-23_{1..7}.md`, all landing after P297's `89281be6`) — deduplicated into ONE finding registry (report `_3` §1's canonical table) and validated against the codebase this session: the actionable set executed, the statutory/owner rows HELD (the tax-owner ruling family [H3/H4], FIN-01 netting, OPS-01 pagination — never blind-fixed, the P285 window-rejection precedent), the dev-mirror posture family IGNORED per the owner's standing instruction (the z_sandbox dev/demo env is intentional), z-mirror rebuild left to the owner (acting only on reported findings), Django 6.1 skipped per instruction. The environment itself was fully rebuilt this session (the recycle class: repo re-cloned at HEAD, rootless PG17 re-provisioned via `docs/setup_pg_z.sh`, both databases re-loaded [census 48/158 at v1.2.101 fresh-boot], Redis 7.2.5 rebuilt from source, the venv + node_modules + chromium-1208 reinstalled, the demo substrate bootstrapped — the demo login answering 200).
- **Wave A — the dependency-security triage (H-03/R2, R7-M05)**: `npm audit fix` in apps/web — `es-toolkit` 1.44.0 → 1.54.0 (the production chain via recharts; GHSA-mc5p-3gj7-h877 / CVE-2026-144776, patched 1.53.1) + `parse5` 8.0.0 → 8.1.1 (the dev chain via jsdom; GHSA-wp8c-jm64-5g84 / CVE-2026-133245, patched 8.1.1) — both transitive, in-range for the parents, the LOCKFILE alone (no package.json churn). The closure: `npm audit` 0 high + tsc 0 + eslint 0 + the full vitest green.
- **Wave B — the quarterly missing-periods fix (report `_6`'s R3-M01 — the batch's ONE product-code bug, the audits' own live reproduction)**: `get_missing_filing_periods` (`return_service.py`) — the period spans `step` months (the pre-fix `period_end` rode the cursor's OWN month: a QUARTERLY filer read one-month rows `2026-01-01 → 2026-01-31` while the same org's real return covers `2026-01-01 → 2026-03-31`); the cycle anchors on the registration month (a `2026-02-01` registrant's first period is Feb→Apr — the pre-fix 1/4/7/10 anchor silently DROPPED February and March from the disclosure); only periods with `period_end < today` are disclosed (a not-yet-ended period is not a skipped statutory return — honestly applied to BOTH frequencies; the standing MONTHLY pins stay green); the existing rows fetch in ONE bulk query (the per-period `.exists()` N+1 dies). +5 tests (`tests/gst/test_missing_periods_quarterly_p298.py` — the span, the non-Jan anchor, the in-progress exclusion, the bulk shape, the monthly control). The IRAS staggered-cycle assignment itself stays REGISTERED under the tax-owner ruling family (the org model carries no assigned-cycle field).
- **Wave C — the rung-tooling era honesty (M-02/R2, the family's shared-module adoption gap)**: (1) `apply_p243_rung.py`'s census allow-list admits the CURRENT pair — `{"45/150", "48/157", "48/158"}` (a v1.2.101-tree re-run is the idempotent riders' no-op, never a false CENSUS DRIFT; the P259/P263 era-aware rationale, the f1 pin re-aimed at the triple); (2) the 11 pre-P244 scripts (p228..p242) resolve psql through the family's `_resolve_psql` fallback chain (PG_BIN → the sandbox rootless path-if-exists → `shutil.which`) — the hard author-sandbox absolutes retire (the portability contract; the l2/l1 subprocess pins stay green); (3) p288/p294's inline pre-flight gates BECAME delegations to the shared `scripts/_rung_pre_flight.py` module (the P295/Wave-F1 canonical shape; 215 lines of duplication die, behavior byte-preserved, the behavioral pins re-aimed at the shared module's monkeypatch target). +6 pins (`tests/security/test_rung_tooling_era_p298.py` — the allow-list coverage, the era comment, the resolution chains, the conditional fallback shape, the p288/p294 adoption, the post-P244 family-wide gate census).
- **Wave D — the vitest warning class (L-02/R2, refresh-reproduced live)**: the four banking `DialogContent`s (Receive Payment, Make Payment, Import Statement, Reconcile) gain `aria-describedby={undefined}` (the Radix contract for description-less dialogs — the sr-only `DialogTitle`s from P285/A5 stay; the five `Missing Description` warnings die) + the `dashboard-truth` fixture's `compliance_alerts` entry gains its `id` (the API shape's own field — the React unique-key warning dies). +1 source-level guard pin (the design-tokens guard-shape convention). The full vitest run now emits ZERO warnings.
- **Wave E — the secret hygiene (C-01/R3-C02, the audits' Critical exposures)**: the Docker Hub PAT (`dckr_pat_…` at the procedure doc's :711/:713) and the committed refresh JWT (the auto-logout note's :38) are REDACTED from the operational docs (the command/capture shapes preserved). **REGISTERED as the owner's immediate action**: the PAT's revocation on Docker Hub + the session lineage's revocation + the git-history scrub decision (redaction at HEAD does not scrub history — the procedure doc's §13 pitfall table gains the row). No z_sandbox dev env setting touched (the credential VALUES are redacted from the repo's own docs; the dev env stays exactly as the owner left it).
- **Wave F — the docs family**: (1) the restore runbook (`procedure.md` §20 + Appendix C) — the fail-closed recipe replaces the plain `pg_dumpall` replay (report `_4`'s EXECUTED mixed-state oracle: a plain dump carries 0 DROP statements; replaying into a populated cluster continues past duplicate-object errors and post-snapshot rows SURVIVE — the pre-fix claim "the restore drops and recreates all objects" was wrong): stop the writers → DROP/CREATE the targets → `ON_ERROR_STOP=1` replay → the census verification (48/158) + the sanity script; the off-host versioned-backup posture documented; (2) the WebAuthn pair (`Z_SANDBOX_WEBAUTHN_RP_ID` / `Z_SANDBOX_WEBAUTHN_ORIGIN`) joins the external recipe's minimal required list (five knobs — the pre-fix three-knob recipe deployed a broken passkey surface; the E099 production boot guard verifies them at cutover) + the auto-logout doc's duplicated-fragment editing artifact repaired; (3) the credential provenance (both demo-credential truths named with their volume-provenance — the fresh-volume bootstrap default vs the standing mirror volume's `sanity_check.py` constant); (4) the runbook's Category-I contradiction reconciled (the a475d0c4 grant was REVERTED at 4862665f — the verification table's "Absent — correctly reverted" is the HEAD truth).
- **Wave H — the mechanical parity gate (M-05's residual)**: `scripts/schema_parity_check.py` + `make schema-parity` — a scratch database loaded fresh from `database_schema.sql` is diffed against the live `test_ledgersg_dev` across 11 normalized catalog dimensions (columns, constraints+validation, indexes, triggers, function bodies, RLS policies+flags, app-role grants, views, sequences, rung versions) — exit 1 on drift (the inline-vs-standalone rung-duplication class the 2026-12-21_2 report's DB-01 proved real); the scratch DB is created, diffed, and dropped read-only on the live side. Green at HEAD. The full v1.2.89→v1.2.101 populated-ladder harness (executed green by the audits' validation sessions) stays REGISTERED as the CI-lane follow-up.
- **Wave G — the owner-mandated deliverables**: the mobile-nav 11-point probe **11/11 — the 65th consecutive no-Tailwind-v4-bug proof** (the drawer contract live at 375×812 through the real UI login: `transition-[transform,translate,visibility]` in the DOM, rect.x=0 open/-256 closed, the computed `transition-property: transform, translate, visibility`, 9 anchors, body locked, Escape, backdrop, X, link navigation with auto-close — all first-hand through agent-browser); the five-shot screenshot set PIL-verified (`docs/screenshots/` — login/dashboard/reports at 1440×900 + mobile-dashboard/mobile-nav-open at 375×812); the vitest + playwright configs verified ESTABLISHED and green (the standing mandate satisfied by the verified lanes — `vitest.config.ts` 1393/169 files, `playwright.config.ts` 86/86; no config churn warranted); the `.env.example` sweep zero-drift (the corpus gates re-run green); `DEPLOYMENT.md`'s fresh-host quick path re-validated end-to-end on the fully-recycled sandbox (every step green) + the `make schema-parity` verification step; the API guide's P298 Addendum (the quarterly disclosure's corrected shape); the poster's 8 surfaces re-pinned; the dev-sandbox skill's P298 rebuild notes; the backend Docker quartet verified aligned (the orchestration script 2.38.0 with the P298 notes — the compose/02-test-db/health-check contract unchanged, the no-rung wave); the `docker/` family re-pinned (the runner's expect-lines, the README totals, the z-sandbox skill's briefs, the refresh summary's P298 row + the P297 duplication repaired, the env-settings/tunnel-readme credential provenance).
- **The gates (all observed first-hand)**: pytest **5124 collected, 5121 passed + 3 poster re-pin-owed → the final run clean** (the third-run doctrine) · vitest **1393/1393** (169 files, ZERO warnings) · e2e `npm run test:e2e:full` **86/86** · tsc 0 · eslint 0 · `npm audit` **0 high** (the Wave-A closure) · `make lint` ×3 0 · `make lint-mypy` + `make lint-mypy-tests` (3428) · census **48/158** (v1.2.101 HOLDS, no rung) · `make schema-parity` **PARITY across all 11 dimensions** (the fresh load vs the live test DB) · screenshots PIL-verified 5/5 · the badge **6591 → 6603**.
- **The REGISTERED items after P298**: the owner's immediate actions (the Docker PAT revocation + the committed session lineage's revocation + the git-history scrub decision + branch protection [the GitHub-settings rows] — all owner-side, never code); the standing owner rows unchanged (the tax-owner ruling family [H3/H4 — the InvoiceNow period basis, the applicability cohorts, the ME mapping], FIN-01 netting, OPS-01 pagination + the bounded-batch row, BCRS disclosure, SB-I invariants, S-L2 advisory-lock, the step-up sid alignment, the org-FK family beyond banking.payment, the dev-mirror posture family [ignored by design], Django 6.1 [skipped], z-mirror [the owner's, independent]) + the prior registered info rows; the audits' own corpus-edit finding (H-04 — the Critical rows deleted from reports _1/_5 without remediation) REGISTERED (the owner's records preserved verbatim); the full v1.2.89→ladder parity harness (the CI-lane follow-up); the mirror web container's settings-page/mfa-card setup failures (cause unknown — never blind-fixed).

## [3.119.0] — 2026-12-23 — P297: the mirror's own truth — the PR pair's verified verdicts + the fresh load's own posture — backend 5112 → 5113, vitest 1390 → 1392, badge 6591

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-23_P297.md`; every row re-validated at HEAD `a475d0c4` before planning): the owner's z-mirror rebuild landed (4 containers healthy, census 48/158, backend 5018/91/3 + web 1360/4/10 at `0086835c`) and its PR pair was validated **EMPIRICALLY — every claim tested, not just read**: **PR-2's mechanism DISPROVEN** (the fresh-load probe: a scratch DB loaded with the current `database_schema.sql` measures ledgersg_app holding SELECT+INSERT+UPDATE on `core.app_user` and ZERO tables missing SELECT — the unconditional blanket `GRANT … ON ALL TABLES IN SCHEMA core,…` at ~5203, present since the repo's origin, covers every table existing at load time; the ALTER DEFAULT PRIVILEGES mechanism claim was true of that statement but irrelevant; the observed mirror gap came from the mirror volume's own Category-G "restore §15 posture" over-revoke; the owner's a475d0c4 explicit grant KEPT as belt-and-braces, the ~20-tables follow-up DROPPED as disproven) + **PR-1's Category B root-caused to the invocation environment** (the z-sandbox compose's `x-dev-env` anchor sets `DB_USER: ledgersg_app` for the api service — a bare `docker exec z_sandbox_api pytest` inherits the serving role and runs under FORCE RLS without the test-setup privileges; the same test file ERRORS as ledgersg_app and passes **7/7** as the canonical `DB_USER=ledgersg` superuser; the `tenant_context` fixture NOT adopted — the suite's contract is the superuser invocation, already documented at the procedure §8 command + `run_z_sandbox_tests.sh:356`) + **Category C not reproducible** at the pinned ruff 0.15.2 (the three named tests pass 10/10; `ruff --fix` NOT adopted). The P296 changeset self-audit (performed personally — the standing mandate): **0 Critical, 0 High, 1 Medium, 2 Low** — the Wave-B discriminator + both narrowed arms + the Wave-C resolution chain verified clean at source; the sanity-check script clean for its dev purpose. The register's standing rows all HELD; the six 2026-12-21 reports' 4 STILL_OPEN partials re-verified CLOSED at HEAD; the mobile-nav 11-point probe **11/11 — the 63rd consecutive** no-Tailwind-v4-bug proof.
- **Wave A — the doc-truth tail (M-1 + L-1):** PAD's status-header badge cell read **6565** — the P295 value — while the manifest and AGENTS read 6588 (the P296 re-pin updated the line's counts but missed the badge cell; unpinned by every gate — the exact unpinned-surface drift class); fixed to 6588 with the in-step note + **the p233/g7 pin** (RED-first): the At-P status-header line's badge token in BOTH AGENTS and PAD must equal the manifest's `badge_total` — the LAST unpinned count surface, killed at the manifest (the pin rides the re-pin's own source of truth and survives every future wave without editing). The "Key Metrics (P287, 2026-12-22)" section header — a stale era label implying a snapshot both copies no longer carry — neutralized to "Key Metrics (manifest-pinned)" in both PAD copies.
- **Wave B — the mirror's own truth (the PR pair's verdicts recorded):** the validation verdicts APPENDED to both PR docs (the owner's records preserved verbatim — the verdict sections clearly marked): PR-1 **NOT MERGED** (the code-fixable set is empty — the empirically-verified root causes + the canonical invocation already documented), PR-2's grant already merged by the owner (kept) + the mechanism corrected + the follow-up dropped; the procedure doc's §13 pitfall rows B/C/G/I re-classified with the verified root causes (B and G share the DB_USER inheritance; C is the pinned-ruff pass; I gains the fresh-load verdict) + the Category B/C/I subsections' P297 addenda + §16's note that the code-fixable set is now EMPTY (the green-matrix path at the mirror is the FULL §8 command — 5113/1392/86 expected).
- **Wave C — the compile engine's honest skip (the Category H closure):** the mirror web container's vitest run failed the two compile-engine files at SETUP — a STATIC `import { compile } from "tailwindcss"` errors the WHOLE FILE before any test body can react. Both engine-dependent files now load through guarded dynamic probes (`shell-compiled-transition-css.test.ts`: the beforeAll engine probe + `ctx.skip()` on the three engine assertions; `design-tokens.test.ts`: the beforeAll pipeline try/catch + the guarded compiled assertions — the source-level + vocabulary assertions keep running) — an environment where the engine cannot load degrades to a NAMED skip (the load error in the runner output), never a file-level error; where the engine loads (the sandbox, CI, every standard host) everything runs UNCHANGED. The vitest-4 API probes that shaped the guard (both recorded in the session log): `it.each` does NOT pass the TestContext to its rows (a `ctx.skip()` in the each-body crashes with TypeError) and `it.skipIf(fn)` treats a FUNCTION argument as truthy-always (never calls it) — the each-rows became a per-it registration loop. The guard-shape source pin (+2 vitest rows in design-tokens' own P297 describe, no new file — the 169-file count holds) + the behavioral drill: `node_modules/tailwindcss` moved aside → **12 skipped + 5 passed** (the engine-dependent set skips honestly; the resolver test's failure under the drill is the missing-package artifact — honest for a broken install, absent in the mirror's real native-load-failure mode).
- **NO schema rung** — v1.2.101 HOLDS (every fix is test/doc/web-test level; the P293/P296 no-rung precedent); the census HOLDS 48/158 on both DBs (the fresh-load probe re-observed).
- **The measured gates** (observed at the definitive runs): pytest **5113/5113** (5112 + 1 the g7 pin; run 1 answered 5110 + 3 — exactly the poster re-pin-owed class, green immediately after the re-pin) · vitest **1392/1392** (169 files — +2 the guard-shape pins) · e2e **86/86** (the full minted lane; the first attempt answered 84-not-run — the sandbox recycle had wiped the Playwright browsers, reinstalled and re-run green) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + **3428/3428** (tests) · warnings-ratchet **0/0** · census 48/158 both DBs at **v1.2.101** · the `.env.example` sweep zero drift (47 backend reads) · screenshots PIL-verified 5/5 (the **64th** consecutive mobile-nav no-Tailwind-v4-bug proof: 11/11 live at 375×812 + the compiled `transition-[transform,translate,visibility]` contract inside the capture) · badge **6591**.
- **The REGISTERED items after P297:** the mirror web container's settings-page/mfa-card setup failures (cause unknown — no mirror vitest log; never blind-fixed; the honest-skip guard covers the engine-load class); the owner's a475d0c4 schema comment reads "P298" (kept verbatim — the owner's own label for their mirror-cycle grant; this wave is P297, the next sequential authored wave); the standing owner rows unchanged (S-L2 advisory-lock, the step-up sid alignment, the org-FK family beyond banking.payment, the tax-owner ruling family, FIN-01 netting, OPS-01 pagination + the bounded-batch row, BCRS disclosure, SB-I invariants, GitHub branch-protection, Django 6.1, the dev-mirror posture family) + the P296 registered info rows (p243's raw env-honour, the ratchet errors-arm copy, the DO-block race, d2c's PATH-sanitize, f1b/f1c's live-DB coupling, the codemod indentation, the index text-typed `->>`).

## [3.118.0] — 2026-12-23 — P296: the seam's own completeness — the named violation + the resolution chain's one convention — backend 5089 → 5112, vitest 1390 (holds), badge 6588

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-23_P296.md`; every row re-validated at HEAD `ce87dd80` before planning): the standing self-audit mandate re-run over the P295 changeset (commit `c76a6b50`, audited twice — a fresh-eyes subagent pass + a personal source verification of every finding): **0 Critical, 0 High, 2 Medium, 5 Low, 8 Info** (the P295 core held — the STATIC_ROOT rebind, the ratchet errors arm, the v1.2.101 rung's schema↔applier DDL parity, the logout identity gate's ordering, all 17 sibling RUNG_VERSION constants verified against their scripts' pre-existing stamp literals). The register's standing rows all HELD (owner-ruling-bound or measurement-gated); no new audit-report batch (the six 2026-12-21 reports stay the baseline; their 4 STILL_OPEN partials re-verified CLOSED at HEAD). The mobile-nav 11-point probe: **11/11 — the 61st consecutive** no-Tailwind-v4-bug proof. The standing exclusions hold: the dev-mirror posture family ignored-by-design; z-mirror rebuild stays the owner's; Django 6.1 stays skipped.
- **Wave A — the corpus tail's own tail (M-1 + L-3 + L-4):** the break-glass END-banner pin's incidental-pass repair — the P295 re-pin flipped the head literal and the comment but left the tail assertion at `v1.2.100` (the last 1.2.100 in the schema file sits 1788 chars from EOF, INSIDE the 2000-char tail window, so the stale assertion passed incidentally; the repin script's END-banner rule matched only the `"LedgerSG v1.2.100 "` prefixed shape — the exact p216-class miss the P295 final-phase batch fixed for three literals, this fourth site was missed); the AGENTS npm-test block's surviving `170 passed (170)` → 169; the z-sandbox skill's historical P294 row `4292→5019` → the honest `4292→5036` (verified against commit `955f4023`'s runner diff).
- **Wave B — the emit catch's own name (M-2, the P219 doctrine on both recovery arms):** the two P295/D3 catches treated ANY `IntegrityError` from the recovery-row emit as the losing-racer idempotent outcome — the compensating arm's catch sat in front of the pre-existing audit-outage handler (a foreign violation answered `ok` with no error row), and the resumable arm's inner-savepoint catch swallowed the emit failure and published (an un-audited publish reporting `ok`). The module-level `_is_recovery_completion_unique_violation` (the cause-walk: sqlstate 23505 + the constraint's own NAME `uq_event_log_recovery_completes` — the coverage_service/P219 idiom); only the NAMED violation keeps the idempotent outcome; every other violation is the audit-outage class (the compensating arm's outage handling extracted to ONE shared closure; the resumable arm's foreign violation re-raises into its own audit-outage family — `reached_link` stays False, the publish never runs). Ten pins (b1a–b1d the discriminator matrix; b2/b2b/b2c the compensating arm incl. the narrowing invariant — a 23505 from a DIFFERENT constraint is the outage class; b3/b3b/b3c the resumable arm incl. the same invariant); the b5 family regression 18/18 (b5g's REAL-DB interleave contract holds).
- **Wave C — the resolution chain's one convention (L-2, the L-1b doctrine completed):** the P295 closure left THREE resolution conventions alive, each with its own hole — the `_psql` loop shape (12 members) validated candidates with `exists()` (a directory-shaped PG_BIN became argv[0]); the `_resolve` family (p244/p245/p249/p251) + the SHARED stamper joined `dir/psql` without checking the join exists (a directory lacking psql returned a phantom path, skipping both the which fallback and the typed refusal); the sandbox-join members (p253/p258/p264/p265) checked the join with `exists()`. ONE convention now: the dual-tolerant, is_file-validated chain (`scripts/adopt_resolution_chain_p296.py`, the Wave-F driver idiom — pre-checked, loudly-failing) — PG_BIN may be the psql BINARY path or the DIRECTORY containing it (the stamper's own dual tolerance); the finally-selected path is validated a FILE; every dead end answers the typed refusal. Live-verified: all 17 siblings answer the typed exit 3 against the v1.2.101 volumes under the binary convention; the directory convention resolves the join (the stamper's refused-earlier probe; apply_p295 at its own version answers the documented idempotent re-run rc=0 — the ledger carries exactly ONE 1.2.101 row per DB). Eleven pins (c1a/c1b the stamper; c2a/c2b/c2c the loop shape incl. the binary-path control; c3a/c3b the resolve family; c4a–d the family source pins). p243's raw env-honour REGISTERED as the P243 portability contract (l2-pinned byte-verbatim, `test_apply_script_portability_p243`).
- **Wave D — the test-quality tail (L-1 + L-5):** the tautological f3b re-aimed at the REAL historical token (`verify.returncode != 0 or` — the original asserted the reversed token, which never existed in the pre-P295 sources, so the pin passed vacuously); the extraction guard `_guard_rung_copy`'s marker lookups answer the TYPED refusal (a reworded banner never surfaces as a raw `str.index` ValueError) + the guard's FIRST pins (d4 the live-schema parity control; d4b the reworded-banner typed refusal).
- **NO schema rung** — v1.2.101 HOLDS (every fix is service/script/test/doc level; the P293 no-rung precedent); the census HOLDS 48/158 on both DBs.
- **The `make typecheck` pre-existing posture (named, not fixed):** the developer-facing full-strict report over `mypy apps common config` carries 854 pre-existing errors in 43 in-app test files (the p6/p8/p47/p48-era `no-untyped-def` debt) — the GATE is the ratchet family (product 0/0, tests 3428/3428, both green before and after; the tree measures 854/43 both before and after — zero new).
- **The measured gates** (observed clean on the third definitive run — the honest trail: run 1's 3 poster pins and run 2's 1 version-cell pin were each exactly the re-pin-owed class, green immediately after their re-pins): pytest **5112/5112** (5089 + 23) ZERO skip · vitest **1390/1390** (169 files) · e2e **86/86** (the full minted lane) · tsc/eslint 0 · ruff ×3 0 · mypy 0/0 + **3428/3428** (tests) · warnings-ratchet **0/0** (the errors arm live) · census **48/158** both DBs at **v1.2.101** · corpus drift green (all 248 gates re-observed after the re-pin at the final tree) · the `.env.example` sweep zero drift · screenshots PIL-verified 5/5 (the 62nd consecutive mobile-nav no-Tailwind-v4-bug proof: 11/11 live at 375×812 + the compiled `transition-[transform,translate,visibility]` contract inside the capture) · badge **6588**.
- **The REGISTERED items after P296:** p243's raw env-honour (the P243 portability contract — the untyped-crash class applies only to a set-but-bogus PG_BIN, fail-loud at subprocess time); the ratchet errors-arm copy (over-specific for teardown-only errors — safe direction); the standing owner rows unchanged (S-L2 advisory-lock, the step-up sid alignment, the org-FK family beyond banking.payment, the tax-owner ruling family, FIN-01 netting, OPS-01 pagination + the bounded-batch row, BCRS disclosure, SB-I invariants, GitHub branch-protection, z-mirror rebuild, Django 6.1, the dev-mirror posture family).
## [3.117.0] — 2026-12-23 — P295: the tree's own writability — the read-only volume's fixture truth + the register's standing rows — backend 5036 → 5089, vitest 1390 (holds), badge 6565

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-23_P295.md`; every row re-validated at HEAD `af5ad4ea` before planning): three convergent channels — (a) the standing self-audit mandate re-run over the P294 changeset (commit `955f4023`, audited twice — a fresh-eyes subagent pass + a personal source verification of every finding): **1 High, 1 Medium, 3 Low, 9 Info** (the P294 core held — the unique_uen mint, the `_canonical_uuid` route gate, the v1.2.100 rung, the rc==3 trio, the stamper shape-check, the CSS-compile hardening all verified correct; the H-1: the whitenoise-closure session fixture's unconditional mkdir against the mirror's read-only `/repo` mount — the wave's own headline artifact would have errored EVERY test at setup on the exact environment it was built to unblock); (b) the P294 plan's register re-validated: 3 rows admitted (the recovery-row unique-completes rung; the apply family's 17 ungated siblings; the cross-user logout identity gate), 5 held (FIN-01/OPS-01/bounded-batch/BCRS/SB-I — ruling-bound or measurement-gated); (c) no new audit-report batch (the six 2026-12-21 reports stay the baseline; their 4 STILL_OPEN partials verified CLOSED at HEAD). The standing exclusions hold: the dev-mirror posture family ignored-by-design; z-mirror rebuild stays the owner's; Django 6.1 stays skipped.
- **Wave A — the tree's own writability (H-1 + I-9):** the testing profile's `STATIC_ROOT` rebinds to the host tempdir (`config/settings/testing.py`) — the same layer-ownership contract collectstatic gives production; the conftest session fixture stays as the existence guarantee (it now ensures the temp path); pinned by w3 (the read-only-tree contract: the testing profile's STATIC_ROOT must resolve OUTSIDE the repo tree — RED on the pre-P295 value, `BASE_DIR/"staticfiles"`); w1/w2 stay green in every environment. The root `.gitignore` gains `apps/backend/staticfiles/` (the dev-server/collectstatic artifact never rides `git add`).
- **Wave B — the ratchet's own error arm (M-1 + L-3):** the warnings ratchet's zero-count repair had opened a false-negative — a partial-collection summary (`10 passed, 1 error in 3.4s`, rc=2) read as measured and answered `RATCHET OK (0/0)` while part of the family never ran; the summary classifier is extracted (`summary_warning_count`) and refuses the errors shape (scoped to the SUMMARY line, never stdout — the p209-filename regression stays green), pinned by b1a–b1g. The two stale correction-surface numbers fixed (`docker/z_sandbox_last_refresh_summary.md`: the badge 6510 → 6512, +15 → +17; `scripts/status_manifest.json` note: the header re-pin 4292→5036).
- **Wave C — the applier's own conventions (L-1 + L-2 + the L-1b in-flight find):** `apply_p294_rung.py`'s `_psql` adopts the p286/p288 settled shape (candidates + exists-check + the typed exit-2 refusal — pinned by d2c); the a2 poison test's cleanup fixture gains the setup-side arm (a crashed predecessor's residue never blocks the reproduction — the pin was the poison). The C1 live re-check then surfaced **L-1b**, the deeper split: the SHARED stamper's `_psql_args` treated PG_BIN as a DIRECTORY while the p286/p288 appliers treat it as the BINARY path — one invocation chain, two conventions; an operator following the runbook got the applier working and the STAMP step crashing (reproduced live: `apply_p294_rung.py` rc=1 mid-stamp). The stamper's resolution becomes dual-tolerant (file → use it; directory → PG_BIN/psql; neither → which psql; nothing → the typed refusal) — pinned by d2d (the refused-earlier stamp under the binary-path convention, exit 3, no write); the Wave-F adoption then surfaced the same split in the p244-family's `_resolve` + the p253-family's `_psql`/`_psql_args` — both adopt the dual-tolerant resolution.
- **Wave D — the v1.2.101 recovery-completion rung (the register's standing row since P289):** the retention-purge recovery audit row (`RETENTION_PURGE_RECOVERED` in `audit.event_log`) carried idempotency only at the application layer (the `_recovery_row_claimed` check-then-emit guard whose own docstring names the residual: "both racers check before either commits"); the rung lands the PARTIAL unique index `uq_event_log_recovery_completes` on `audit.event_log ((new_data ->> 'completes')) WHERE action = 'RETENTION_PURGE_RECOVERED'` — the DB layer decides (the same layer that owns every other immutability guarantee on the trail); the dirty-volume doctrine applies (the rung counts existing duplicates first — 0 creates, >0 the duplicate-evidence NOTICE + skip: never deletes a statutory row to land a constraint). The emit side catches the unique violation as the already-claimed idempotent outcome (the resumable arm's `ok`; the compensating arm's own inner savepoint keeps a losing racer's publish alive); the b5f practical-race pin is strengthened by b5g (the TRUE interleave: the guard blinded, the second racer's emit FIRES, the DB refuses, exactly one row lands). `scripts/apply_p295_rung.py` (born on the shared pre-flight module, the extraction guard pinning its DDL to the schema's own §13 block); the 41 version-family pins re-pinned (the p286-tail future-row probe 1.2.101 → 1.2.102); the test volume's 21-orphan residue (the P294 session's own 3-orphan class, grown by the interim full-suite runs) cleaned + the payment FK VALIDATED. The census HOLDS 48/158.
- **Wave E — the logout route's own identity gate (the register's standing row since P293):** `logout_view` presented the refresh token to `logout_user` with no check that it belonged to `request.user` — the fence write took the PAYLOAD's user_id while the RLS GUC rode the ACCESS-TOKEN caller, so a cross-user presentation hit `WITH CHECK (user_id = core.current_user_id())` and answered an unhandled 500 (fail-loud, present since P291; dev/test superuser-blind). `logout_user` gains the keyword-only `caller_id`: both sides canonicalize through the existing `_canonical_uuid`; a mismatch answers the typed `refresh_not_owned` 401 (the refresh route's own mapping family) BEFORE the blacklist AND the fence write — no side effects (a possessor must not DoS the victim's lineage: blacklisting a foreign token would hand any possessor a session-kill vector; the refusal itself is the report). `caller_id=None` keeps the standalone-service shape (e1–e1e: the cross-user service shape, the view's 401 envelope, the lawful same-user control, the standalone control, the non-canonical-claim twin).
- **Wave F — the apply family's own alignment (the register's standing row):** 17 of the 19 stamping members learned "already-ahead" only from the stamper's POST-HOC rc==3 (the P289/L-2 class: re-running an old rung against a newer volume silently narrows the action vocabulary and exits 0). `scripts/_rung_pre_flight.py` — the p294 gate's verbatim extraction, parameterized (`pre_flight_gate` + `version_tuple` + the `gated_databases` loop idiom); the 17 siblings (p244–p286) adopt it (each gains its `RUNG_VERSION` constant — one source of truth for the gate and the stamp), live-verified: all 17 answer the typed exit 3 against the v1.2.101 volumes with the DDL never running. The probe-failure honesty split (the P291/D convention: a failed probe answers "the postcondition probe itself failed (fatal)" over an UNOBSERVED state, never a verification claim) lands in p278/p280/p281/p282 + the p264/p265 finals; p253 gains its missing postcondition probe (the column-exists catalog read). 30 pins (f1a–f1c behavioral + the 17 source pins + the split/probe pins); four behavioral tests honestly re-aimed at the stronger contract (the p263 f5a/f5b + the p286-tail c2b + the p287 b1/b1b — the scratch ledgers wind back to the rung's era, the true held-volume shape; the f6 source pin re-aims at the constant).
- **The final-phase verification (the definitive run's own finds):** the session boundary cut the final verification mid-flight — the first post-recycle definitive re-run (every gate re-observed first-hand) answered **5081 passed / 8 failed**: the Wave-G corpus re-pin had been written after the last full suite run, so its green was an inference, not an observation. The 8: three p216-family version literals still asserting v1.2.100 (the P295 in-step comments present but the literals un-flipped — and the comment copy described the v1.2.100 payment-FK change, not v1.2.101's recovery index; both corrected); five correction-surface pins (the AGENTS version cell still 3.116.0 + its stale Total; the PAD backend/version cells; the z-sandbox summary pointer rows; the dev-sandbox setup-skill header). The triage also caught an unguarded truth drift: the vitest file count reads **169** (measured in both runs) while six living docs claimed 170 (README, AGENTS, PAD, DEPLOYMENT §7, docker/README, the hostinger skill — the P294-era records stay history). All repaired in-step; the corpus families re-verified green; the definitive gates below re-OBSERVED. The lesson rides the plan's §3 decision 5: a corpus re-pin is green only when the definitive run observes it — the same race the P294 lesson names.
- **The gates** (the observed post-repair definitive run): pytest **5089/5089** (5036 + 53) ZERO skip · vitest **1390/1390** (169 files) · e2e **86/86** (the full minted lane) · tsc/eslint 0 · ruff ×3 0 · mypy 0/0 + **3428/3428** (tests) · warnings-ratchet **0/0** (the errors arm live) · census **48/158** both DBs at **v1.2.101** · corpus drift green · screenshots PIL-verified 5/5 (the 60th consecutive mobile-nav no-Tailwind-v4-bug proof: 11/11 live + the compiled contract inside the capture) · badge **6565**.
## [3.116.0] — 2026-12-23 — P294: the mirror's own isolation — the fixture's run-unique UEN + the v1.2.100 payment-retention rung — backend 5019 → 5036, vitest 1389 → 1390, badge 6512

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-23_P294.md`; every row re-validated at HEAD `4da9efce` before planning): three convergent channels — (a) the owner's z-mirror feedback (`docs/z_sandbox_deploy_run_tests_log.md`, the post-P293 rebuild: deployment itself verified, census 48/158 both DBs + health green + substrate seeded; the suites RED — 3544 `organisation_uen_key` UniqueViolations on the hardcoded UEN `123456789A` cascading into 1772 errors, 3 vitest CSS-compile failures, the log's own verdict: "test-isolation fixes … at the code level"); (b) the standing self-audit mandate re-run over the P293 changeset (commit `f35c116b`, audited twice): **0 Critical, 0 High, 0 Medium, 1 Low, 5 Info** (the P293 core held); (c) the six 2026-12-21 audit reports re-validated a third time at HEAD: 33 halves already fixed by P285–P293, 8 registered, 5 ignored-by-design, and exactly 2 STILL-OPEN partials (report 5's banking.payment org-FK half; report 6's runner-provenance half) + 2 narrow residuals (the runner header drift; DEPLOYMENT's v1.2.90 wording gap). The standing exclusions hold: the dev-mirror posture family stays ignored-by-design; z-mirror rebuild stays the owner's (this wave acts ONLY on the mirror's reported findings); Django 6.1 stays skipped.
- **Wave A — the fixture's own name (M-A + M-B + L-A, the mirror's test-isolation prescription):** the shared `test_organisation` fixture hardcoded UEN `123456789A` (conftest.py:93) and the `test_api_endpoints.py` local twin hardcoded the SAME literal — under `--reuse-db` any committed row with that UEN (a `transaction=True` class whose teardown never ran: a crashed run, a killed concurrent process — the mirror's exact stale-PID shape) poisoned every later fixture use. The `unique_uen()` run-unique mint (the local-company form `^\d{9}[A-Z]$`, uuid-seeded — the same discipline 30+ per-test sites already apply) lands in the shared fixture + the twin; the p17 mutability assertion captures the minted value (never the literal). The isolation contract is pinned by `tests/test_fixture_isolation_p294.py` (a1 the mint validity + run-uniqueness, a2 the poisoned-volume survival — the mirror's exact failure reproduced as the RED matrix, a3 the twin's adoption).
- **Wave B — the mirror's own config truths (L-B + L-C + L-D + M-C):** the runner header stops contradicting its own gate (157 → 158 policies, 4292 → the live count); the fresh-boot provenance rewrite finally tells the truth (`applied_by='manual'` → `'mirror-initdb'` — the P285/F4 promise; the health probe's `<> 'fresh-boot'` tolerance verified); `TEST_PG_HOST` is exported beside the loopback forwarder (the P215/CR-3 seam the 16 direct-psycopg files honour — a manual docker-exec run now inherits a working host); the CSS-compile companion (`shell-compiled-transition-css.test.ts` — the mirror's 3 environmental failures) hardens to the runtime's own module resolution (`createRequire` + `resolve.paths` with the legacy probes as fallback) + the node environment (the jsdom transform layer leaves its failure surface; the global setup gains the DOM guard) + the layout-independence pin; the Playwright reporter gains the JUnit XML (`playwright-report.xml` — the e2e lane joins the backend/vitest evidence contract, uploaded by both CI e2e jobs).
- **Wave C — the refresh route's own gate (the P293 audit's F-1 + the folds):** the P293 lawful-claim gates protected the two WRITERS only — a signature-valid not-yet-blacklisted refresh token with a non-canonical user_id claim (`""`/`0`) still reached the fence read and the user lookup with the RAW claim and answered the unhandled 500 class the P293 title targeted; the `_canonical_uuid` gate at the route's top answers the typed refusal BEFORE any DB read (pinned by the route-level b4-twin driving `refresh_access_token` directly — c1/c1b, with the lawful-rotation control c1c). The folds: a bool sid is not a rowable lineage key (`isinstance(True, int)` recorded `sid='True'` fence rows from a foreign mint); the sweep's `user_key`/raw-claim asymmetry aligns to one comparison shape; the `_canonical_uuid` local UUID import folds to the module import; the admin command's two `survivors` access shapes align; the stamper's `--applied-by` gains the typed shape-check (`^[A-Za-z0-9._:-]{1,100}$` — the one remaining operator-supplied SQL-interpolated literal joins the argv seam's own refusal family; every in-family value passes, verified).
- **Wave D — the v1.2.100 payment-retention rung + the apply family:** `banking.payment`'s org FK CASCADE → RESTRICT (report 5's L-01 OPEN half — the journal.entry twin went RESTRICT at v1.2.98; the statutory payment record never reads as org-delete-cascadable; NO code path deletes organisations, the lifecycle is soft-deactivate). The inline §3 definition moves to RESTRICT for fresh loads + the §13 rung re-applies for held volumes (the v1.2.98 (c) DO-block shape verbatim: drop whatever org FK the volume carries, re-add RESTRICT, the orphan NOT VALID fallback — never deletes a statutory row to land a constraint; the first live apply answered the doctrine: 3 orphaned test-residue rows landed NOT VALID, were cleaned, the constraint validated). `scripts/apply_p294_rung.py` (the pre-flight gate + the rc==3 convention + the RESTRICT/one-constraint postconditions); the rc==3 trio (p244/p249/p251 — the P293 register's Info-5) adopts the settled already-ahead warning; DEPLOYMENT's v1.2.90 entry names the real apply path (the append_event ORDER BY repair rides `apply_p274_rung.py`'s §P274b arm, never the standalone block alone).
- **The in-step re-pins the rung owns:** the schema-header literals in test_rc_attribution_p158 / test_webauthn_p139 / test_webauthn_probe_ladder_rung_p198 / test_schema_rls_generator_drift_p103 / test_retention_rung_p285 / test_known_role_password_p122 / test_truth_corpus_payment_bounds_p216 / test_security_notifications_p211 (the P156/P157 convention); the p244 a2 fresh-boot probe loses its lexical `ORDER BY version DESC` (it answered 1.2.99 the moment the header moved to 1.2.100 — the stamper's own `_version_tuple` doctrine exists for exactly this) and binds through psql's injection-safe `:'ver'`; the p286 c2b scratch future-row rides 1.2.101 (the seed now carries 1.2.100); the schema's own comment parity (the §0.14a apostrophe trap — three apostrophes in the v1.2.100 comments flipped the RS-AT literal-run pairing; removed at source).
- **The census HOLDS 48/158** (an FK action move adds no table, no policy); schema v1.2.99 → **v1.2.100**.
- **The web surface:** +1 vitest test (the CSS-compile resolver's layout-independence pin — 170 files); the **59th consecutive** mobile-nav no-TailwindCSS-v4-bug proof (11/11 live at 375×812 — the drawer contract, Escape, visibility, the X hit-target, the axe scan, the compiled `translate` property — plus the CI-contract twin green under the hardened resolver).
- **The gate-hygiene tail (the definitive run's own finds):** the first full-suite candidate raced the corpus re-pin edits (31 mid-edit version-family failures — the 33 remaining live `1.2.99` pins across 30 files re-pinned to `1.2.100`, halves re-run green 195 + 261). Running the full gate set then surfaced three latent defects: **the whitenoise noise closure** — the P266 warnings ratchet measured 199 vs its 196 pin, and the discriminating experiment (the P268 pin-era TREE re-run in THIS environment answers exactly 196) proves the +3 is the P274/P275/P282 waves' three new client-instantiating family tests (the ratchet is a manual gate outside CI — five sessions missed it); ALL 199 were ONE message (whitenoise's `No directory at: .../staticfiles/` — one UserWarning per test-Client middleware load on a tree without `collectstatic`); the fix at source, never a filter: the session-scoped autouse fixture (`tests/conftest.py`) ensures STATIC_ROOT exists before the FIRST Client loads — pinned by `tests/core/test_static_root_noise_p294.py` (w1 the middleware-load zero-warning contract, RED on a fresh checkout; w2 the STATIC_ROOT-by-session-start contract); the family count collapses 199 → 0 and the full suite's warning noise drops 1215 → 171. **the pytest.ini dead key** — P187's `-p no:cacheprovider` sat at column 0 OUTSIDE the `addopts` block, so configparser read `-p no` as an unknown top-level option (the `PytestConfigWarning` every run) AND the cache provider was never actually disabled (`.pytest_cache` kept minting); the flag moves into `addopts` — P187's intent finally engaged (verified: no cache minted, zero config warnings). **the ratchet's own zero-count bug** — `warnings_ratchet.py`'s never-exercised empty-summary branch false-positived at the legitimate 0 (`"error" in stdout.lower()` matches the collected PATHS — `test_error_envelope_unification_p209.py` carries the substring); the honest discriminator: a summary carrying "N passed/failed" measured something — count the legitimate 0. The warnings baseline re-pins DOWN 196 → 0 (the honest shrink, `--update-baseline`).
- **The measured gates**: backend pytest **5036/5036** (5019 + 17, ZERO-SKIP, the canonical bare-`pytest` scope — the +2: the whitenoise closure's w1/w2 [the middleware loads with zero 'No directory at' warnings + STATIC_ROOT exists by session start] riding the gate-hygiene tail) · vitest **1390/1390** (170 files) · e2e **86/86** (re-verified post-tail; the junit reporter emits `playwright-report.xml` — both CI e2e jobs upload it) · tsc 0 · eslint 0 (the whole-tree CI gate) · ruff ×3 0 · mypy 0/0 + 3428/3428 (both ratchets hold) · **the warnings-ratchet 0/0** (re-pinned DOWN 196 → 0) · the screenshot set PIL-verified (re-captured through the `.mjs` rewrite — the same drawer contract answered live) · the full corpus re-pin (manifest, README, AGENTS/PAD/CLAUDE, ledgersg_SKILL 2.78.0, the poster, both docker lines, DEPLOYMENT §7, the API guide's P294 Addendum, the hostinger + dev-sandbox skills, TESTING.md).
- **The REGISTERED items after P294:** the S-L2 residue (the advisory-lock provable closure — a design wave the owner calls); the recovery-row unique-completes constraint (needs its own rung; the duplicate is benign); the step-up family's sid alignment (`mfa_service.py`'s + `webauthn_service.py`'s truthiness gates — fail-closed, outside the fence family); the cross-user logout RLS shape (pre-existing since P291, fail-loud); the org-FK CASCADE family beyond banking.payment (bank_account + the settings tables — the owner's retention ruling; this wave closed ONLY the validated payment half); the populated-volume rehearsal rides the owner's z-mirror; the tax-owner ruling family, FIN-01 netting, OPS-01 pagination, the bounded-batch row, and the BCRS component disclosure stay REGISTERED; the SB-I info family REGISTERED as invariants; the dev-mirror posture family stays ignored-by-design; z-mirror stays the owner's; Django 6.1 stays skipped.

## [3.115.0] — 2026-12-22 — P293: the seam's own completeness — the argv's dangling flag + the fence's own evidence (v1.2.99 holds) — backend 4996 → 5019, vitest 1389 (holds), badge 6494

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-22_P293.md`; every row re-validated at HEAD `991f27b8` before planning — a fresh-eyes subagent pass over each family + a personal source verification of every Medium/Low, the headline finds empirically reproduced before any code changed): the standing self-audit mandate re-run over the P292 changeset (commit `84fdac8a` — the verdict's own evidence wave). **3 Medium, 9 Low, 8 Info found — zero Critical, zero High** (the P292 core held: every evidence sibling spoken for and named, the fresh banner derivation real and behavioral, the guard-before-every-use ordering correct at source, the fence's int/str key parity clean at every DB boundary, the missing-sid stock semantics preserved, no new resurrection path). No new audit-report batch landed (the six 2026-12-21 reports stay the baseline, 66 in `docs/AUDIT_INDEX.md`). The standing exclusions hold: the dev-mirror posture family stays ignored-by-design; z-mirror stays the owner's; Django 6.1 stays skipped.
- **Wave A — the argv seam's own completeness (M-A + L-A):** the dangling `--rung-version`/`--applied-by` (a flag with no value) answered a RAW IndexError traceback on a statutory record — the exact untyped-traceback class the P292/C comment ("the argv/header read needs no guard of its own") claimed closed (true for malformed VALUES, false for a truncated command line; reproduced twice). And the guard's "expected the N.N.N triplet" message was never ENFORCED: `1.2` (2-part), `1.2.99.1` (4-part — which compares GREATER than the current rung and was stampable), `-1.2.99`, `' 1. 2. 99'`, `1_0.2.99` (PEP-515), `+1.2.99`, `١.٢.٩٩` (unicode digits) and `1.02.99` (leading zero) all passed the int-parse-only guard. The `_argv_value` helper answers the typed refusal naming the flag at the seam; the canonical-triplet enforcement (three plain ASCII integer parts, no leading zeros) makes the message true — the 18 apply-family literals and the regex-validated header read pass untouched.
- **Wave B — the fence family's own evidence + hardening (M-B + M-C + L-E + L-F):** the sweep's fence-write test asserted only the blacklist count (a get_or_create regression passed) — the fence ROW itself is now asserted (sid "0", reason REPLAY); the successor-propagation seam ("a presented lineage stays presented") had ZERO positive coverage — the chain is pinned (sid=0 rotates → the successor carries the sid; the fence row lands → the successor's own rotation refuses `refresh_revoked`); the falsy/over-long claim shapes (a signature-valid user_id `""`/`0`; a sid whose str() exceeds VARCHAR(64)) reached the DB and answered unhandled ValidationError/DataError 500s on the refresh and logout routes — the `_canonical_uuid` (the round-trip check: short/int shapes parse as padded UUIDs but never round-trip) + `_fence_sid_is_rowable` (scalar + the column's own bound; never truncated — a lineage key is never mangled) lawful-claim gates now skip honestly at both writers: an unusable user_id returns 0 (the replay is still refused by the CALLER at both call sites — the sweep is defense-in-depth, never the refusal itself), an over-long sid skips the fence ROW while the outstanding sweep still blacklists the lineage (more revocation, never less), and the logout's blacklist — its own guarantee — is untouched; a DB failure on a LAWFUL row still fails the logout honestly (the P251 doctrine draws the line at claim lawfulness). The int-sid successor's resource-layer fate (the access layer's isinstance fail-closed refusal regardless of any fence row — a behavior tightening P292 never declared) is DECLARED and pinned: the platform mints str sids only, a raw int sid is a foreign mint, and normalizing at the successor would silently legitimize foreign mints — the fail-closed guard IS the doctrine.
- **Wave C — the survivor's own name (L-C + L-D + L-I):** the SURVIVOR line printed a BARE BASENAME while every other arm prints full paths (a multi-volume archive forced the operator to guess the volume) — every survivor entry now carries the FULL PATH (the same scope the mismatched/missing/errors arms print; the P292 a-series assertions re-aimed to the strictly-stronger full-path membership); a digest-good TWIN sibling of a named survivor (a retry's byte-identical leftover — reproduced: `survivors=[s1]`, `debris=[s2]` in one report) landed in `debris` — the debris walk's twin check makes an AGED leftover that shares a named survivor's final-name prefix AND re-derives to the SAME digest ride the survivor verdict (a different-digest leftover keeps its debris verdict — the never-chase doctrine stands); the two unpinned survivor sites (the compensating emit-outage, the broad-except reached_link), the survivors DEDUPE, and the command's SURVIVOR line + summary count gain their pins; the SURVIVOR copy acknowledges the anchor-less shape (re-running alone never clears it — the manifest row needs its own hand-link) and the summary line reads the key directly like every sibling arm.
- **Wave D — the probe's own honesty (L-G + L-H):** a FAILED probe (code ≠ 0 — a psql/connection failure inside the container) was reported as "a stale volume — reinit or re-run the schema" — the misattribution class the P291 G-2 doctrine ("a failed probe is never permission to classify") closed in BOTH rung gates but never extended to the health probe family; the failure branch now splits on code ≠ 0 FIRST (the probe-failure copy names the real cause), the healthy-banner count-mismatch keeps the stale-volume copy, and the unparseable-banner diagnosis stands; the `sql is P263_APPLY_PATH_STAMP_SQL` identity comparison becomes `==` (identical today, refactor-proof — identity degraded silently under any refactor that routed the SQL through a string operation).
- **Wave E — the copy's own pin (L-B):** the apply gate's "the DDL apply is refused" copy (P292/E1) shipped UNPINNED — the plan's promised e1 test never existed; the pin lands behaviorally (the P291 d1 connection-refused fixture shape: the refusal copy names the DDL apply, never "the stamp").
- **NO schema rung** — v1.2.99 HOLDS (every fix is service/command/script level; the P287/P290/P291/P292 precedent); the census HOLDS 48/158 on both DBs.
- **NO web surface change** — the standing suites re-run green as the proof (the **58th consecutive** mobile-nav no-TailwindCSS-v4-bug proof: the 17/17 probe + the live drawer contract — aside `visibility: visible`, `transition-property: transform, translate, visibility`, 9 links in the open drawer at 375×812 — executed pre-wave at the localhost origin).
- **The measured gates**: backend pytest **5019/5019** (4996 + 23, ZERO-SKIP, the canonical bare-`pytest` scope) · vitest **1389/1389** (169 files) · e2e **86/86** (the canonical full runner, POST-CHANGE against the restarted P293 backend) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3428/3428 (both ratchets hold) · the 5-shot screenshot set PIL-verified · the full corpus re-pin.
- **The REGISTERED items after P293:** the S-L2 residue (the advisory-lock provable closure — a design wave the owner calls); the apply-rung family's pre-flight gate (p245–p287 siblings — P293's Wave A lands the argv/triplet seam the whole family shares at the stamper; the family note carries the rc==3 fatal trio p244/p249/p251); the recovery-row unique-completes constraint (needs a rung; the duplicate is benign); the step-up family's sid alignment (`mfa_service.py`'s + `webauthn_service.py`'s truthiness gates — fail-closed, outside the fence family); the cross-user logout RLS shape (pre-existing since P291, fail-loud); the populated-volume rehearsal rides the owner's z-mirror; the tax-owner ruling family, FIN-01 netting, OPS-01 pagination, the bounded-batch row, and the BCRS component disclosure stay REGISTERED; the SB-I info family REGISTERED as invariants; the dev-mirror posture family stays ignored-by-design; z-mirror stays the owner's; Django 6.1 stays skipped.

## [3.114.0] — 2026-12-22 — P292: the verdict's own evidence — the survivor's name + the fence's read-side parity (v1.2.99 holds) — backend 4978 → 4996, vitest 1389 (holds), badge 6471

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-22_P292.md`; every row re-validated at HEAD `1bf6c515` before planning — a fresh-eyes subagent pass over each family + a personal source verification of every Medium/Low, all confirmed at source line by line, the headline family empirically reproduced against the real verify walk): the standing self-audit mandate re-run over the P291 changeset (commit `eabb24f3` — the report's own coherence wave). **2 Medium, 4 Low, 2 Info found — zero Critical, zero High** (the P291 core held: the typed bad-list guard exact, the probe-failure split correctly ordered in both gates, the `reached_link` discriminator with no misrouting path, the dry-run NOTICE copy accurate, the health probe's whole-file read/UnicodeDecodeError/path-param mechanics clean). No new audit-report batch landed (the six 2026-12-21 reports stay the baseline, 66 in `docs/AUDIT_INDEX.md`). The standing exclusions hold: the dev-mirror posture family stays ignored-by-design; z-mirror stays the owner's; Django 6.1 stays skipped.
- **Wave A — the verdict's own evidence + the survivor's name (M-A the Medium + L-C + Info-2):** the one-report-one-verdict doctrine was INCOMPLETE — the arms whose verdict leaves the row's evidence ONLY in the staging sibling never spoke for it: the ok-path's three sub-arms (`target.is_symlink()`, the unreadable-final OSError, `final_digest != digest`) all `continue` BEFORE the sibling scan, and the resumable arm's publish-conflict `raise` left `sibling_match` unlinked AND unspoken — the debris walk then named the row's ONLY recoverable evidence "a leftover staging file no manifest row needs … reclaim by hand" (factually false copy) in the SAME report that said "the evidence must BE at the final name" (empirically reproduced: the dangling-squat fixture answered `mismatched=[return_X.json]` AND `debris=[return_X.json.<uuid>.staging]` in ONE report). Every such arm now scans `_scan_staging_sibling` for the digest-good sibling, speaks for it, and the NEW `survivors` report arm NAMES it — the abstention shapes' survivors were invisible pre-P292 (named in no report arm at all: the errors arm names only the target, `in_flight` does not carry it, `debris` is suppressed); the command prints the SURVIVOR line + the summary count; the genuinely unattributed aged staging file KEEPS its debris verdict (the control). The four previously-untested `spoken_for` sites (the compensating anchor-less/outage, the publish OSError, the reached_link generic) gain their pins.
- **Wave B — the health probe's honest diagnosis (M-B + L-4):** the P291 G-6 "unparseable banner" detail split was DEAD CODE — `value` is the stripped stdout of a `psql -tAc` count probe (a digit string), NEVER the literal `'unknown'`; the banner derivation is consumed at IMPORT TIME into `P263_APPLY_PATH_STAMP_SQL`, so an unparseable banner made the probe answer `"0"` and the operator still read "a stale volume — reinit or re-run the schema" — the exact misattribution the wave claimed to kill. The failure branch now consults a FRESH `_schema_banner_version()` derivation for the banner-derived probe's count-mismatch shape ("the schema banner version is unparseable — fix the schema file, not the volume"); the behavioral test (a monkeypatched banner + a per-SQL stubbed probe runner) replaces the vacuous e4 source-grep's claim (the pin stays green untouched).
- **Wave C — the stamper's own argv seam (L-A):** the operator-supplied `--rung-version` (e.g. `v1.2.100` → `int('v1')`) and the header read's bare `assert` answered raw ValueError/AssertionError tracebacks on a statutory record — the exact untyped-traceback class the P291/A1 ledger-row guard closes, at the seam every one of the 18 apply scripts shares. The typed refusal now lands at `_ordered_history_gate`'s function boundary (every caller: main's argv read, the apply family's subprocess invocations, direct calls) + `_header_version`'s assert converts to the same typed SystemExit family.
- **Wave D — the fence's read-side parity (L-B):** the P291/C2 logout fence rows were DEAD ON ARRIVAL for the very twins they were written for — the rotation's fence READ (`if sid:`), the successor's sid PROPAGATION (`if sid:`), the replay sweep's fence WRITE (`if not sid or not user_id: return 0`), and the sessions console's lineage marker (`bool(sid and …)`) all still gated on FALSY: a presented refresh token with `sid=0`/`sid=""` got its fence row written at logout but the rotation NEVER READ it (the resurrection check skipped — the security gap), the sweep never wrote its twin, the console showed `lineage_revoked: false`. All four align to `is not None` (a PRESENTED falsy sid is a REAL lineage claim; a MISSING sid — the key absent — keeps the stock semantics, the control test).
- **Wave E — the copy tail (Info-1):** the apply-gate's probe-failure copy names what THIS gate refuses — "the DDL apply is refused" (the stamper's own twin keeps "the stamp"; the verbatim copy was only true for one of the two gates).
- **NO schema rung** — v1.2.99 HOLDS (every fix is service/command/script level, the P287/P290/P291 precedent); the census HOLDS 48/158 on both DBs.
- **The measured gates**: backend pytest **4996/4996** (4978 + 18, ZERO-SKIP, the canonical bare-`pytest` scope) · vitest **1389/1389** (169 files) · e2e **86/86** (POST-CHANGE, the canonical full runner) · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3428/3428 (both ratchets hold) · the **57th** consecutive mobile-nav no-Tailwind-v4-bug proof (17/17 + the live drawer contract at the localhost origin — aside `transition-property: transform, translate, visibility`, 9 links) · the 5-shot screenshot set PIL-verified · the full corpus re-pin (manifest, README, AGENTS/PAD/CLAUDE, ledgersg_SKILL.md 2.76.0, the poster's 7 surfaces, both docker lines, DEPLOYMENT §7/§12, the API guide's P292 Addendum, the dev-sandbox SKILL, the worklog).
## [3.113.0] — 2026-12-22 — P291: the report's own coherence — the shared stamper's typed exit + the one-report-one-verdict doctrine (v1.2.99 holds) — backend 4960 → 4978, vitest 1389 (holds), badge 6453

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-22_P291.md`; every row re-validated at HEAD `2e00c07c` before planning — a fresh-eyes subagent pass over each family + a personal source verification of every Medium/Low, all confirmed at source line by line): the standing self-audit mandate re-run over the P290 changeset (commit `ea3d5c60` — the read's own honesty wave). **1 Medium, 4 Low, 11 Info found — zero Critical, zero High** (the P290 core held: the except-split audited clean at all three call sites, the liveness doctrine calibrated at one constant, the ValidationError pass-through structurally safe by AST-verified per-row catch, the preflight parity complete, the health probe's dynamic derivation true). No new audit-report batch landed (the six 2026-12-21 reports stay the baseline, 66 in `docs/AUDIT_INDEX.md`). The standing exclusions hold: the dev-mirror posture family stays ignored-by-design; z-mirror stays the owner's; Django 6.1 stays skipped.
- **Wave A — the stamper's own typed exit (G-1, the Medium):** the malformed-version typed guard had landed in `apply_p288_rung.py` only — the SHARED stamper (`scripts/_stamp_schema_rung.py`'s `_ordered_history_gate`, the single writer every apply script imports and the standalone re-stamp hits) still crashed a raw `ValueError` on a malformed ledger row (`1.2.99-beta` through `max(existing, key=_version_tuple)`), the exact untyped-traceback-on-a-statutory-record class P290/D3 claimed to close. The mirrored `try/except ValueError → SystemExit` lands in the stamper, and BOTH exits now name ONLY the offending rows (G-7 — the pre-P291 `{versions!r}` dumped the whole ledger; the per-row shape names the malformed value, never the well-formed siblings).
- **Wave B — one report, one verdict (F-1 + F-1a):** a sibling whose age sat at the grace boundary — young at the manifest arm's stat (T1), aged at the debris walk's re-stat (T2, the walk's own tail) — landed in BOTH `in_flight` ("do NOT reclaim it") and `debris` ("reclaim by hand") in ONE report (the dedup at the assembly collapsed duplicates within `in_flight` only). The new `spoken_for` set makes the manifest arms' own words WIN within one report: the debris walk names only what NO arm spoke for. The set also covers the resumable arm's abstention shapes (pre-P290, the same family): the audit-outage errors arm and the anchor-less arm both promise "the staging sibling survives for the next --verify" while the debris walk invited the hand destruction of the row's ONLY evidence in the same report — both abstention arms (and the compensating arm's own anchor-less/outage shapes) now speak for their survivor. The unattributed aged staging file keeps its debris verdict (the control). The docstrings tell the doctrine's own truth (F-2's unbounded deferral under mtime refresh — the conservative trade; F-4's in-flight/debris split naming + the unstat-able conservative bin).
- **Wave C — the emit-side doctrine guard + the logout fence (F-3 + G-9):** the resumable arm's `except ValidationError: raise` relied on the "emit cannot raise ValidationError" contract holding FOREVER — a future `AuditEventLog.emit` change would have misrouted an audit outage to the MISMATCHED arm (a false tamper claim, the exact doctrine violation P289/A4 fixed). The `reached_link` discriminator (the emit block runs before the flag flips) routes an emit-side ValidationError to the errors arm's no-publish copy; the publish's own typed conflicts keep the per-row MISMATCHED verdict (the control). The logout fence's falsy gate (`if sid and user_id:`) aligns to `is not None` — the int-0 sid twin writes its `SessionRevoke` fence row like every other presented lineage (P290/D4's "one comparison shape, literally everywhere" completes at the last falsy seam).
- **Wave D — the probe-failure's own honesty (G-2, the family fix):** a FAILED namespace probe (returncode ≠ 0 — a transient connection drop between the two subprocess calls) was reported as a VERIFIED damaged volume ("the core schema is present … a DAMAGED held volume") in BOTH the apply gate and the stamper's twin — the copy asserted what the probe never established. Both gates split the arms: a failed probe answers its own refusal copy naming the stderr (still fail-closed `refused`); the count ≥ 1 shape keeps the damaged-volume diagnosis (the P285 f3b exhibit's copy, now only ever stated when the probe actually ran).
- **Wave E — the health probe's own parity + the copy tails (G-3, G-4, G-6, F-5):** the banner derivation read only the FIRST 4096 BYTES while its docstring claimed "02-test-db.sh's grep, the identical derivation" (the initdb chain and the stamper read the whole file) — a header past the cap answered `'unknown'`, a false-UNHEALTHY on a healthy volume; the whole-file read (+ the optional `path` testability seam) makes the claim true at the mechanism level. A non-UTF-8 schema file raised an unhandled `UnicodeDecodeError` AT IMPORT TIME (the value is consumed at module level) instead of the documented `'unknown'` fallback — `except (OSError, UnicodeDecodeError)` closes the fail-closed hole. The unknown-path failure copy names the real cause ("the schema banner version is unparseable"), never the "stale volume" misattribution; the dry-run NOTICE names the layer the operator actually hits first (the command's own `--archive-dir` gate; the service's RETENTION-PURGE-ARCHIVE is the layer beneath), and the "stays green" comment scopes to the dir class (the id/eligibility validators still refuse — the faithful rehearsal).
- **NO schema rung** — v1.2.99 holds, the census HOLDS **48/158** (every fix is service/command/script level; the P287/P290 precedent).
- **NO web surface change** — the standing suites re-run green as the proof (the **56th consecutive mobile-nav no-TailwindCSS-v4-bug proof**: the 17/17 probe + the live drawer contract `transition-property: transform, translate, visibility` with 9 links in the open drawer at 375×812, both executed pre-wave; the screenshots' own lesson this wave — the capture scripts must navigate via `localhost:3000` (the same-site chain the cookie doctrine documents): at `127.0.0.1:3000` the SameSite=Lax refresh cookie from the cross-site login XHR is never stored, and the cold reload of a protected route bounces to /login — the p289/p290 reshot class, root-caused once and for all).
- **The standing gates:** pytest **4978** (4960 + 18: the stamper's typed exit 2, the one-report verdict 4 [the boundary race, the audit-outage survivor, the anchor-less survivor, the unattributed control], the emit-side guard + the logout fence 3 [the drifted emit answers errors, the publish-conflict control, the zero-sid fence row], the probe-failure honesty 4 [the failed-probe copy + the damaged-volume control, both gates], the health-probe parity + the copy 5 [the non-UTF-8 fallback, the past-4096 banner, the default-path control, the unparseable copy, the NOTICE's layer naming]; 0 failed 0 skipped, the canonical bare-`pytest` scope) · vitest **1389** (169 files) · tsc **0** · eslint 0/0 · ruff ×3 0 (incl. `make lint-scripts`) · mypy holds **0/0 + 3428/3428** (both pins hold) · schema **v1.2.99** (holds) · census **48/158** (holds, both DBs) · e2e holds **86** (the canonical full runner, POST-CHANGE against the restarted P291 backend) · the corpus re-pin rides the measured counts.
- **The REGISTERED items after P291:** the S-L2 residue (the advisory-lock provable closure — a design wave the owner calls); the apply-rung family's pre-flight gate (p245–p287 siblings — the family note; P291's Waves A/D land the stamper-side typed exit and the probe-failure honesty WITHIN the family, the note stays for the remaining siblings); the recovery-row unique-completes constraint (needs a rung; the duplicate is benign); the populated-volume rehearsal rides the owner's z-mirror; the tax-owner ruling family, FIN-01 netting, OPS-01 pagination, the bounded-batch row, the BCRS component disclosure stay REGISTERED; the SB-I info family REGISTERED as invariants; the dev-mirror posture family stays ignored-by-design; z-mirror stays the owner's; Django 6.1 stays skipped.

# Changelog
## [3.112.0] — 2026-12-22 — P290: the read's own honesty — the corrupt-final crash + the arms' liveness doctrine (v1.2.99 holds) — backend 4943 → 4960, vitest 1389 (holds), badge 6435

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-22_P290.md`; every row re-validated at HEAD `270e42cc` before planning — a fresh-eyes subagent audit + a personal source verification of every High/Medium/Low, both the High and the Medium empirically confirmed and the vacuous-pin find added by the personal pass): the standing self-audit mandate re-run over the P289 changeset (commit `b8894866` — the reconciliation honesty wave). **1 High, 1 Medium, 3 Low, 5 Info found — zero Critical** (the P289 core held: the deferred reclaim, the idempotency guard, the lexists pre-flight, the numeric tuple comparison all audited clean; the one High lived in P289's own L-5 fix). No new audit-report batch landed (the six 2026-12-21 reports stay the baseline, 66 in `docs/AUDIT_INDEX.md`). The standing exclusions hold: the dev-mirror posture family stays ignored-by-design; z-mirror stays the owner's; Django 6.1 stays skipped.
- **Wave A — the strict digest's own honesty (F-1, the High):** `_rederive_file_digest(strict=True)` re-raised `ValueError`/`AttributeError` too — the docstring said "re-raises the OSError" but the except tuple covered all three, so a readable-but-CORRUPT final (non-JSON garbage, or valid-JSON-non-dict) crashed the whole `--verify` walk mid-report with a raw `JSONDecodeError` past every catch arm — the canonical corruption shape regressed from a precise MISMATCHED to an unattributed crash. The fix is the except SPLIT the docstring always claimed: only the READ failure re-raises when strict (the errors arm); the parse/shape failures fold to the empty digest in every mode (the MISMATCHED verdict — the read succeeded, the content is wrong).
- **Wave B — the arms' liveness doctrine (F-2, the Medium):** the compensating and resumable arms had NO liveness discriminator — a LIVE purge's own Phase-3 window (the link landed, the unlink pending; empirically reproduced by the subagent's `_fsync_dir` interleave) or the Phase-2-commit→Phase-3-link window presented the interrupted-recovery shape to a concurrent `--verify`, landing a spurious `RETENTION_PURGE_RECOVERED` CRITICAL row narrating an interruption that never happened — permanent statutory noise on the append-only trail. Both arms now consult the sibling's age through the new `_sibling_is_possibly_live` helper (the debris walk's own A7 grace; an unstat-able sibling answers possibly-live — the B3 conservative doctrine): a young sibling answers **ok** on the compensating side (the final IS published and digest-ok) and publishes nothing on the resumable side, both naming the sibling **IN-FLIGHT** with the re-run instruction; the interrupted publish's audit completion or resume lands on the NEXT `--verify` after the grace window. The `in_flight` report list dedupes (the manifest arms and the debris walk can name the same file). The b5f row delivers the P289 plan's a3a true-race pin (the post-commit interleave: exactly ONE row — the practical window collapses).
- **Wave C — the conflict arm's doctrine + the copy honesty (F-2a/F-7, F-6, F-8):** the resumable arm's broad except swallowed `_publish_archive`'s typed conflict (the dangling-symlink squat, the EEXIST-different-content race) into the UNKNOWN copy — the `except ValidationError: raise` pass-through now routes them to the per-row **MISMATCHED** arm (the doctrinal verdict: the evidence must BE at the final name; the atomic already rolled the emit back; the emit path cannot raise ValidationError by the `AuditEventLog` contract). The P288 a2a pin STRENGTHENS from the vacuous `"mismatch" in msg.lower()` (it matched the "0 mismatched" summary label while the row actually answered UNVERIFIABLE — the personal trace's own find) to `"1 mismatched"` — the docstring's claim becomes true. The IN-FLIGHT copy stops asserting "is younger than" for the unstat-able shape (the age is UNKNOWN — the conservative bin), and the help's "(it never deletes)" scopes to the truth (it never deletes EVIDENCE — a staging sibling is reclaimed only after its publish is audited).
- **Wave D — the pre-flight parity + the machinery (F-3, F-4, F-5, F-9):** the dry run's no-dir shape now DISCLOSES the commit's own refusal (a green dry run without `--archive-dir` never meant the commit would pass — the comment overclaimed); the preview and the commit share the ONE `_preflight_paths` helper (the absolute / is-dir / occupied-name refusals fire identically in both paths — parity by construction, never per-class test discipline); `apply_p288_rung.py`'s gate reads the ledger with `VERBOSITY=verbose` (the live SQLSTATE match — the stamper's own P286/C1 fix), REFUSES a damaged held volume (the core schema present with the ledger dropped — the P285 f3b exhibit, the stamper's namespace discriminator; never "fresh-boot"), returns the `"refused"` verdict its docstring always listed (apply() owns the typed exit), and answers the typed exit NAMING the row on a malformed version row (never a raw `ValueError` traceback); `_decode_lineage_sid`'s falsy filter aligns to `is not None` (the int-0 sid twin re-checks like the initial sweep — one comparison shape, literally everywhere).
- **The fixtures' own honesty (B5):** the three retention test files' `_stage_sibling` helpers stamp the sibling PAST the in-flight grace (the honest crash-observed-after-the-window shape); the P288 a2b race-mock carries the `strict` kwarg (the P289 ok-arm call shape — the single-positional mock TypeErrors on future reuse); the a1a crash fixture ages its real Phase-1 staging file before the re-run; a7a's live-purge sibling is staged without the backdate.
- **NO schema rung** — v1.2.99 holds, the census HOLDS **48/158** (every fix is service/command/script level; the P287 precedent).
- **NO web surface change** — the standing suites re-run green as the proof (the **55th consecutive mobile-nav no-TailwindCSS-v4-bug proof**: the 17/17 probe + the live drawer contract `transition-property: transform, translate, visibility` with 9 links in the open drawer at 375×812, both executed pre-wave).
- **The standing gates:** pytest **4960** (4943 + 17: the strict-digest honesty 2 [the readable non-JSON + the non-dict JSON finals answer MISMATCHED, never a mid-walk crash], the liveness doctrine 6 [the live-Phase-3 race never recovers, the fresh-compensating ok + in-flight, the after-grace completion, the fresh-resumable in-flight, the after-grace resume, the racing-verify a3a interleave], the conflict doctrine 2 [the dangling squat + the EEXIST-different-content race answer MISMATCHED], the preflight/machinery 5 [the no-dir disclosure, the validator parity, the damaged-volume refusal, the malformed-row typed exit, the int-0 sid twin], the copy honesty 2; 0 failed 0 skipped, the canonical bare-`pytest` scope) · vitest **1389** (169 files) · tsc **0** · eslint 0/0 · ruff ×3 0 (incl. `make lint-scripts`) · mypy holds **0/0 + 3428/3428** (both pins hold) · schema **v1.2.99** (holds) · census **48/158** (holds, both DBs) · e2e holds **86** · the corpus re-pin rides the measured counts.
- **The REGISTERED items after P290:** the S-L2 residue (the advisory-lock provable closure — a design wave the owner calls); the apply-rung family's pre-flight gate (p245–p287 siblings — the family note; P288's script hardened again this wave); the recovery-row unique-completes constraint (the airtight L-1 closure — needs a rung; the duplicate is benign; the b5f pin proves the practical guard); the populated-volume rehearsal rides the owner's z-mirror; the tax-owner ruling family, FIN-01 netting, OPS-01 pagination, the bounded-batch row, the BCRS component disclosure stay REGISTERED; the SB-I info family REGISTERED as invariants; the dev-mirror posture family stays ignored-by-design; z-mirror stays the owner's; Django 6.1 stays skipped.

# Changelog
## [3.111.0] — 2026-12-22 — P289: the reconciliation's own honesty — the unaudited-publish window's closure + the walk's doctrine gaps (v1.2.99 holds) — backend 4924 → 4943, vitest 1389 (holds), badge 6418

- **The input** (the plan: `docs/REMEDIATION_PLAN_2026-12-22_P289.md`; every row re-validated at HEAD `90d71986` before planning — a fresh-eyes subagent audit + a personal source verification of every Medium/Low): the standing self-audit mandate re-run over the P288 changeset (the recovery machinery + the seam tails + S-L2's re-check). **2 Medium, 6 Low, 4 Info found — zero Critical/High** (the P288 core itself held: the committed/published split, the bounded re-check, the rowcount promote, the rung word parity all audited clean). No new audit-report batch landed (the six 2026-12-21 reports stay the baseline, 66 in `docs/AUDIT_INDEX.md`). The standing exclusions hold: the dev-mirror posture family stays ignored-by-design; z-mirror stays the owner's; Django 6.1 stays skipped.
- **Wave A — the reconciliation's own honesty (the two Mediums):** **M-1 the walk's symlink doctrine** — the verify walk's ok arm blessed a digest-equal SYMLINK at the final name (the exact layout `_publish_archive`'s own P288 guard rejects: "the evidence must BE at the final name, never merely reachable through a link someone else owns"); the ok arm now routes a symlink to the mismatched arm, and the MISMATCHED copy names all three shapes (tamper, corruption, or a squatted symlink). **M-2 the unaudited-publish window** — `_publish_archive` unlinked the staging sibling INSIDE the recovery's atomic, so a link-then-commit-failure published durably with the `RETENTION_PURGE_RECOVERED` emit rolled back (and the docstring's claim "--verify re-reports the row; the sibling survives" was false on both counts; the errors-arm copy "no publish happened" was false for the post-link shapes). The closure, four moves: the **deferred reclaim** (`_publish_archive(defer_reclaim=True)` — the sibling's unlink moves past the commit), the **compensating arm** (a digest-ok final with its surviving sibling + no recovery row is the interrupted shape — the NEXT `--verify` completes the audit row and reclaims; a row already landed just reclaims, answering ok), the **honest error copy** (the `reached_link` split: pre-link failures keep the a4b "no publish happened" truth verbatim; post-link failures say the publish state is UNKNOWN — the sibling survives for the next `--verify`), and **L-1's idempotency guard** (both the resumable and the compensating arms check for an existing `RETENTION_PURGE_RECOVERED` row with `new_data->>'completes' == row.id` before emitting — the racing-verify duplicate window collapses; the residual both-check-before-either-commits duplicate is documented benign). **L-5 folds in**: `_rederive_file_digest(strict=True)` re-raises the OSError — an unreadable-but-present final answers the errors arm (UNVERIFIABLE), never a "tamper or corruption" accusation without a read.
- **Wave B — the purge's own pre-flight + the classification doctrine:** **L-3** — `purge_return`'s Phase-0 pre-check becomes `os.path.lexists` — a DANGLING symlink at the final name (which answers False to `exists()`) is now the typed `RETENTION-PURGE-ARCHIVE-EXISTS` refusal BEFORE the destructive delete (the pre-P289 shape committed the purge and only then refused at the publish, stranding the evidence on staging). **L-4** — the `--purge` dry run is a faithful rehearsal: the new service-level `preview_purge` runs the commit's own cheap pre-flight validators (the id parse, the eligibility floor, the absolute-dir check, `is_dir`, the occupied/dangling final name) and refuses typed where the commit would refuse; the happy-path copy and the no-`--as-user` contract stay (the p282 pins hold). **L-6** — a staging sibling whose mtime cannot be read is IN-FLIGHT (unknown age is the possibly-live shape — the conservative bin), never DEBRIS ("reclaim by hand" was the invitation to destroy possibly-live evidence). **I-2** — the orphan walk compares realpaths on both sides (a differently-spelled `--archive-dir` — a `..` segment, a symlinked mount — is no longer a false ORPHAN; the purge-side canonicalization was DECLINED: the manifest's stored path is the operator's own spelling, deterministic and absolute, and the verify-side normalization closes the class without touching the statutory record's shape).
- **Wave C — the machinery pre-flight + the auth seam + the copy:** **L-2** — `scripts/apply_p288_rung.py` gains the pre-flight version gate (the DDL never fires on an already-ahead volume: the ledger is read FIRST, a newer rung skips with exit 3 — the typed already-ahead no-op; same-version re-runs stay idempotent; the fresh-boot 42P01 path proceeds — the stamper's own conventions, the numeric `_version_tuple` comparison '1.2.100' > '1.2.99', never the lexical text max). The apply-family siblings (p245–p287) keep their shape — REGISTERED as the family note. **I-1** — the sid normalization: `sid_s = str(sid)` minted once at the sweep's top, both loops compare the stringified form (the pre-P289 initial loop compared the raw claim while the re-check compared the stringified form — a str-twin lineage of an int-sid replay slipped both; the seam's own contract decodes the replayed token RAW, so the claim is whatever the token carries). **I-3/I-4** — the copy honesty: the command's help discloses that `--verify` COMPLETES interrupted publishes ("a MUTATING reconciliation, never a read-only walk — it never deletes"); `_emit_recovery_row`'s docstring notes the org-row dependency (a hard-deleted org is the permanent errors-arm shape) and carries the corrected two-run claim.
- **NO schema rung** — v1.2.99 holds, the census HOLDS **48/158** (every fix is service/command/script level; the compensating arm reuses `RETENTION_PURGE_RECOVERED`; a rung with no DDL is noise — the P287 precedent).
- **NO web surface change** — the standing suites re-run green as the proof (the **54th consecutive mobile-nav no-Tailwind-v4-bug proof**: the 17/17 probe + the live drawer contract `transition-property: transform, translate, visibility` with 9 links rendered at 375×812, both executed pre-wave; the probe's own lesson — the console email backend's quoted-printable `=3D` token encoding needs the canonical bootstrap-script normalisation, the raw grep finds a truncated token).
- **The standing gates:** pytest **4943** (4924 + 19: the reconciliation honesty matrix 13 + the preflight/seams 6; 0 failed 0 skipped, the canonical bare-`pytest` scope) · vitest **1389** (169 files) · tsc **0** · eslint 0/0 · ruff ×3 0 (incl. `make lint-scripts`) · mypy holds **0/0 + 3428/3428** (both pins hold — the new lanes land typed clean) · schema **v1.2.99** (holds) · census **48/158** (holds, both DBs) · e2e holds **86** · the corpus re-pin rides the measured counts (manifest, README badge + milestone, AGENTS/CLAUDE/PAD, the poster's 8 surfaces, both docker lines, both SKILLs, the hostinger skill, DEPLOYMENT §7/§12/§13, the API guide's P289 addendum).
- **The REGISTERED items after P289:** the S-L2 residue (a rotation committing after the final re-check pass; the advisory-lock provable closure — a design wave the owner can call); the apply-rung family's pre-flight gate (p245–p287 siblings — the family note; P288's script fixed this wave); the recovery-row unique-completes constraint (the airtight L-1 closure — needs a rung; the duplicate is benign); the populated-volume rehearsal rides the owner's z-mirror (the rung to apply: `scripts/apply_p288_rung.py`); the tax-owner ruling family, FIN-01 netting, OPS-01 pagination, the bounded-batch row, the BCRS component disclosure stay REGISTERED; the SB-I info family REGISTERED as invariants; the dev-mirror posture family stays ignored-by-design; z-mirror stays the owner's; Django 6.1 stays skipped.

# Changelog
## [3.110.0] — 2026-12-22 — P288: the recovery's own honesty — the post-commit staging survivor + the audited --verify recovery + S-L2's post-sweep re-check (v1.2.99) — backend 4897 → 4924, vitest 1389 (holds), badge 6399

- **The two inputs** (the plan: `docs/REMEDIATION_PLAN_2026-12-22_P288.md`; every row re-validated at HEAD before planning): the standing self-audit mandate re-run over the P287 changeset (the two-phase purge + the seam tails) — which found a **Critical** in the new recovery machinery's own seams — plus the register's own head row **S-L2** (the replay sweep's read-committed rotation race), mechanism-mapped at source and near-closed. The six 2026-12-21 audit reports remain the baseline (66 in `docs/AUDIT_INDEX.md`, regenerated byte-identical); no new report batch landed. The standing exclusions hold: the dev-mirror posture family stays ignored-by-design; z-mirror stays the owner's; Django 6.1 stays skipped; the tax-owner ruling family stays REGISTERED.
- **Wave A — the recovery machinery (the P287 self-audit's finds, all RED-first):** **SA-C1 the Critical — the post-commit staging survivor**: the pre-P288 `finally` reclaimed the staging file whenever the publish failed, even AFTER the delete transaction committed — when the staging file is the ONLY surviving copy of the purged statutory evidence (disk-full at the link, a squatted final name, and the typed `retention_purge_archive_conflict` all destroyed it; the registered row's own doctrine, "never discard an existing archive simply to make retry succeed", violated in the one window the two-phase design exists for). The reclaim is now bounded by the **COMMIT**, never the publish — a post-commit publish failure KEEPS the staging sibling for `--verify`'s recovery arm, and the typed conflict message points at the survivor. **SA-H1 — the walk's resilience**: the recovery arm routes through `_publish_archive` (EEXIST → digest-compare → idempotent-success-or-typed-conflict — the pre-P288 bare `os.link` crashed the whole reconciliation on a race or a dangling symlink) with per-row `OSError` accumulation (the new `errors` arm — a reconciliation tool must never abort mid-report) and the **symlink guard** on the idempotent arm (a symlink squatting the final name answers through the mismatched arm — the evidence must BE at the final name, never merely reachable). **SA-M1 — the manifest's path integrity**: a RELATIVE `--archive-dir` is refused typed at purge time (the statutory record must never carry a CWD-dependent path), a relative manifest path is the malformed arm (the pre-P288 CWD-era rows named honestly), and a nonexistent `--verify --archive-dir` is the typed refusal (never a false-green "0 orphans"). **SA-M2 — the audited recovery**: every completed `--verify` recovery lands its own **`RETENTION_PURGE_RECOVERED` CRITICAL audit row** (the v1.2.99 vocabulary rung — `new_data` carries `return_id`/`archive_path`/`archive_sha256`/`recovered_from`/`completes`; the emit and the filesystem publish ride ONE transaction — an audit outage prevents the publish (no unauditable privileged mutation), a publish failure rolls the emit back (no phantom row)). **SA-M3 — the statutory mode**: the staged (and therefore published) archive is `0o600` (operator-only PII — the pre-P288 `0o644` was world-readable). **SA-L1 — the typed boundary**: `--return` parses as a UUID at the argparse boundary (the empty-default sentinel honoured), `--as-user` UUID-validates before the id filter, and the paths build only from the validated id (the pre-P288 shape probed `<archive_dir>/return_<raw>.json` with the operator's unvalidated input and crashed untyped on a non-UUID). **SA-L2a — the in-flight grace**: a staging sibling younger than 15 minutes is named **IN-FLIGHT** ("a purge may be RUNNING — do NOT reclaim"), never debris — the pre-P288 wording invited the operator to destroy a live purge's evidence. **The SA-I fold-ins**: the malformed row ids join the nonzero exit message; the stale `noqa: P103` dies; the NULL retention floor is the explicit typed refusal (an assert is stripped under `python -O`).
- **Wave B — the seam tails' own tails:** the v1.2.98 rung probe's convalidated wording is **three-way** (a PROBE FAILURE is its own UNKNOWN state with the probe's stderr printed — the pre-P288 shape asserted the unobserved NOT VALID); the set-default-org promote is **rowcount-aware** (the membership was fetched unlocked — deliberate, the P287 §3 decision 9 posture — so a revocation landing between the fetch and the write made the write a 0-ROW update; Django's `save()` never raises and the view answered a **phantom 200** "Default organisation updated" having written NOTHING — now the typed 409 `membership_revoked_midrequest`, the demotions rolling back with the refusal; the DB-level audit trigger fires identically on the queryset path).
- **Wave C — the REGISTERED S-L2 head row's near-closure:** the **post-sweep re-check** — after the sweep loop, inside the SAME atomic, a bounded fixed-point re-run of the not-blacklisted predicate blacklists any successor committed after the sweep's first SELECT (the window shrinks from [the SELECT → the outer request commit] to [the final re-check pass → the outer commit]; the pass cap **3** stops a mint-on-every-pass flood — a named constant; the `SessionRevoke` fence and the 15-minute access-token TTL remain the guarantees; a rotation committing after the final pass stays the REGISTERED residue — serializable isolation stays DECLINED per P287 §3 decision 8, the advisory-lock alternative stays REGISTERED). The replay-revocation CRITICAL log's wording carries the re-check truth. The RED test mints the racing successor on a SECOND connection (the a2b two-connection precedent; the test owns its committed debris via the replica-role teardown).
- **The schema rung v1.2.98 → v1.2.99** (`scripts/apply_p288_rung.py`, applied to BOTH live DBs, fail-closed postconditions): `audit.event_log`'s `chk_event_log_action` CHECK re-derives with `RETENTION_PURGE_RECOVERED` — at EVERY action-CHECK site (the single-source doctrine; the p103/p222 gates hold, the site count 9 → 10 re-pinned in-step). The census HOLDS **48/158** (a CHECK-constraint word moves no table, no policy). The alignment pass's own correction: the plan's first draft said "no rung" — the vocabulary dependency (a new audit action word needs the schema CHECK extended) was caught BEFORE execution, and reusing `RETENTION_PURGE_APPLIED` was rejected (it would double the manifest and muddy the one-purge-one-row invariant).
- **NO web surface change** — the standing suites re-run green as the proof (the 53rd consecutive mobile-nav no-Tailwind-v4-bug proof: the 17/17 probe + the live drawer contract, both executed pre-wave).
- **The standing gates:** pytest **4924** (4897 + 27: the recovery matrix 19 + the seam tails 4 + the re-check 4; 0 failed 0 skipped, the canonical bare-`pytest` scope) · vitest **1389** (169 files) · tsc **0** · eslint 0/0 · ruff 0 (incl. `make lint-scripts`) · mypy holds **3428/3428** (tests) · schema **v1.2.98 → v1.2.99** · census **48/158** (holds) · e2e holds **86** · the corpus re-pin rides the measured counts (manifest, README badge + milestone, AGENTS/CLAUDE/PAD, the poster's 8 surfaces, both docker lines, both SKILLs, the hostinger skill, DEPLOYMENT §7/§13, the API guide's P288 addendum).
- **The REGISTERED items after P288:** the S-L2 residue (a rotation committing after the final re-check pass; the advisory-lock provable closure — a design wave the owner can call); the populated-volume v1.2.89→v1.2.99 rehearsal rides the owner's z-mirror; the tax-owner ruling family, FIN-01 netting (the counter-leg evidence model), OPS-01 pagination (measurement-backed), the bounded-batch row, the BCRS component disclosure stay REGISTERED; the SB-I info family (the bootstrap's SELECT-policy parity, the F5/F8 overlap invariant, the replay-revocation residual wording) REGISTERED as invariants; the dev-mirror posture family stays ignored-by-design; z-mirror stays the owner's; Django 6.1 stays skipped.

# Changelog
## [3.109.0] — 2026-12-22 — P287: the archive's own durability — the two-phase purge + the P286 seam tails — backend 4875 → 4897, vitest 1388 → 1389, badge 6372

- **The REGISTERED head row closed** (the plan: `docs/REMEDIATION_PLAN_2026-12-22_P287.md`; every row re-validated at HEAD before planning): **R2-DB-03 / R6-M06** — "archive writes and database rollback can diverge". The pre-P287 `purge_return` wrote the FINAL archive file INSIDE the delete transaction: a DB rollback left the final file blocking retry (W1), disk-full truncated the final name (W2), a post-commit power loss could lose the page-cache-only archive (W3 — the purge commits WAL-durable while the statutory evidence may not exist), concurrent purges TOCTOU-overwrote (W4), and no reconciliation existed (W5). The reports' prescription, executed verbatim.
- **Wave A — the two-phase purge:** the archive export is **STAGED durably OUTSIDE the delete transaction** (serialize from the live rows; `O_CREAT|O_EXCL` + file fsync + directory fsync — the evidence reaches the platter BEFORE any delete; the staging name is a unique `return_<id>.json.<uuid>.staging` SIBLING, never the final name); the delete transaction now opens with the reports' commit-time re-checks — the return row locked **`FOR UPDATE`** (concurrent purges serialize; the lock also blocks a concurrent child INSERT via the FK's `FOR KEY SHARE` conflict — the reports' "serialize on the return"), the floor/hold/status re-checked on the locked row, and the child snapshot **re-serialized and digest-compared** (a child that landed in the staging window refuses typed `retention_purge_snapshot_changed` — never an incomplete archive; the digest basis already excludes the volatile envelope keys, so the comparison is deterministic); the **post-commit atomic publish** (`os.link` — EEXIST is the TOCTOU-safe never-overwrite; equal digests are an idempotent success, unequal refuses typed `retention_purge_archive_conflict`); a failed attempt leaves at most a staging sibling — **the retry is never blocked** (W1's death). **`retention_purge_admin --verify`** — the reconciliation protocol: the CRITICAL audit rows ARE the manifest (the durable record of path + digest); an interrupted publish is **auto-completed from the staging file** (the W3 recovery), a missing/tampered archive is a **nonzero CRITICAL naming every affected path**, orphan final files and staging debris are **named, never deleted**. The simulation matrix the reports demanded, all RED-first: disk-full (the mid-write OSError never touches the final name; the retry succeeds), duplicate workers (the row-lock probe — a second connection's `FOR UPDATE NOWAIT` is refused 55P03 while the purge transaction holds the row), audit failure (the rollback never blocks the retry), restore (`--verify` completes the interrupted publish and re-derives the digest).
- **Wave B — the P286 seam tails (the standing self-audit mandate re-run over the P286 changeset):** the v1.2.98 rung's **NOT VALID landing is operator-visible** (the orphan-count NOTICE prints on success — `capture_output` swallowed it — and a `convalidated` companion probe reports the FK's validated state in the summary; a dirty volume is never indistinguishable from a clean one); the dashboard's `unfiled_gst_liability` bounds to **prior-period F5/F8** (an unfiled F7 correction carries the corrected FULL-PERIOD Box 18 — beside its FILED F5 the card overstated by the whole period; the correction's delta accounting belongs to the amendment flow's own disclosures; the current prescribed period's own COMPUTED preview is excluded — it is the card's Box 8 story, never a second presentation; the bound rides the same `current_prescribed_period` anchor the card itself uses); the replay-revocation CRITICAL log says the **savepoint truth** (not "committed" while the request transaction still rides); a concurrent `set-default-org` flip that loses the one-default race surfaces as the **typed 409 `default_org_flip_conflict`** (the v1.2.98 partial unique index is the guard; the demotion loop now locks in deterministic pk order — the deadlock-free shape; `select_for_update` was rejected by design: on this non-org-scoped route it would apply the org-scoped UPDATE policy's USING and silently lock nothing under the serving role — the P286 A2b blind-spot class); the stamper's fresh-boot bootstrap carries the **schema's own posture** (ENABLE RLS + the role-guarded SELECT grant for `ledgersg_app` — no privilege-gap window before the full load); the dead pair removed (`build_audit_index`'s unreachable `PLAN_MAP["2026-12-21"]` entry; `apply_p253_rung`'s vestigial `SEED_SQL = None`); the set-default-org refusal copy covers **both truths** ("deactivated or not visible to your account" — the defensive RLS branch never misreads as a deactivation).
- **Wave C — the web copy:** the card's unfiled line reads **"Unfiled prior returns owed:"** (the B2/B3 basis honest at the operator's eyes).
- **Wave D — the doc honesty (the corpus re-pin's unreached rows):** `AGENTS.md`'s expected-output blocks (the P48-era `1199 passed` / `779 passed`) + the P57 metrics label; `PAD`'s 46-domain-objects row (internally inconsistent with its own §4); `README`'s PG badge (16+ → 17+), 45-domain-tables row, the P0–P80 overall row, the P235 Latest Milestone, the P201 orchestrator comment, the P226 footer; `CLAUDE`'s v1.2.84 Database row + the P86 milestone header; `ledgersg_SKILL.md`'s P89-era status sections (refreshed off the manifest doctrine — the header now names the manifest as the only current-status surface); `DEPLOYMENT`'s 30-object backup-verify count + the two-phase purge operator note; the **p216 CLAUDE-row pin re-aimed at the live truth** (the pin had codified the stale v1.2.84 alongside the row for 40+ waves — the pin and the row drifted together, hiding the drift the P286 self-audit found).
- **NO schema rung** — v1.2.98 holds, the census HOLDS **48/158** (the purge hardening, the dashboard filters and the seam tails are service/view-level; a rung with no DDL is noise).
- **The standing gates:** pytest **4897** (4875 + 22; 0 failed 0 skipped, the canonical bare-`pytest` scope) · vitest **1389** (169 files) · tsc **0** · eslint 0/0 · ruff 0 (incl. `make lint-scripts`) · mypy holds **3428/3428** (tests; the new lanes land typed clean — a `_VerifyReport` TypedDict retired the command's ignore comments) · schema **v1.2.98** · census **48/158** (holds) · e2e holds **86** (the **52nd consecutive mobile-nav no-Tailwind-v4-bug proof** — the 17/17 probe + the live drawer contract `transition-property: transform, translate, visibility` with 9 links rendered, both executed pre-wave) · the corpus re-pin rides the measured counts (manifest, README badge, AGENTS/CLAUDE/PAD, the poster's 8 surfaces, both docker lines, both SKILLs, the hostinger skill, DEPLOYMENT, the API guide's P287 addendum).
- **The REGISTERED items after P287:** S-L2 (the replay sweep's read-committed rotation race — bounded by the access-token TTL + the rotation-top fence; the fence row is the recovery record); the populated-volume v1.2.89→v1.2.98 rehearsal rides the owner's z-mirror; the tax-owner ruling family, FIN-01 netting (the counter-leg evidence model), OPS-01 pagination (measurement-backed), the BCRS component disclosure stay REGISTERED; the dev-mirror posture family stays ignored-by-design; z-mirror stays the owner's; Django 6.1 stays skipped.

# Changelog
## [3.108.0] — 2026-12-22 — P286: the ratchet's own teeth — the self-audit wave + the registered rung family (v1.2.98) — backend 4850 → 4875, vitest 1384 → 1388, badge 6349

- **The two inputs** (the plan: `docs/REMEDIATION_PLAN_2026-12-22_P286.md`; every row re-validated at HEAD before planning): the owner's mandate — a rigorous code audit of the P284/P285 waves themselves "to establish baseline for the registered items" — plus the residual register (the six 2026-12-21 reports' findings P285 explicitly REGISTERED or half-landed). The self-audit found four real defects in the P285 wave's own seams, including a HIGH: the C3 demotion loop's GUC clobber. The standing exclusions hold: the dev-mirror posture family stays ignored-by-design; z-mirror stays the owner's; Django 6.1 stays skipped; the tax-owner ruling family stays REGISTERED.
- **Wave A — the org-creation correctness (the P285/C3 defect):** the demotion loop set `app.current_org_id` to each PRIOR org and never restored it — every query after `_assign_owner_role` ran under the WRONG org's RLS context, so the serving role's second-org creation was refused by `rls_insert_tax_code` (the tax-code seed lands after the loop) and rolled back; the pytest lane's superuser connection made RLS inert and was structurally blind. The fix reorders to **demote-then-create** with the GUC restored to the new org between them (also the v1.2.98 one-default index's own precondition), and adds the **app-role second-org lane** (`SET LOCAL ROLE ledgersg_app` — the missing test shape). `set-default-org` refuses an inactive target with the typed `organisation_inactive` (the C2 chokepoint's last bypass — the default is the audit-attribution org) and the flip now LANDS under the serving role (the pre-P286 org-scoped UPDATE policies silently no-op'd both the demotion and the promotion on the non-org-scoped route — the per-row org-context fix).
- **Wave B — the replay revocation's availability:** the P285/C1 emit sat INSIDE the sweep's atomic and re-raises — an audit-writer outage rolled back the fence row + sweep and escaped as a 500 (the view catches only ValidationError): the family survived exactly when the operator could not see why. The emit now lands in its OWN atomic AFTER the sweep, its failure caught + CRITICAL-logged (a documented, seam-scoped deviation from the P126 same-transaction doctrine: SimpleJWT's blacklist already guarantees the 401; the fence row the sweep committed is itself durable evidence). The test rides the p103 logger-orphan idiom (the module's own logger reference — the testing profile's `disable_existing_loggers` orphans the tree mid-suite).
- **Wave C — the migration machinery's own tail:** the P285/F3 fresh-boot detector matched `"42P01" in stderr`, but psql at default VERBOSITY prints NO SQLSTATE — the documented fresh-boot path was dead (live-verified). The gate now runs `-v VERBOSITY=verbose` AND namespace-probes: a genuine fresh boot (no core schema) BOOTSTRAPS the ledger and stamps; a damaged held volume (core schema present, ledger dropped) still refuses. `apply_p285_rung` honors the stamper's exit 3 (the already-ahead no-op — the p279/p281/p282 callers' own branch; the re-apply on a newer ledger is the documented warning, never a false fatal). `apply_p253_rung` routes its stamp through the shared stamper (the inline `manual` provenance tail — reports 3's M01 / 4's F-M06 — dies; the behavioral test stamps a held volume at v1.2.86 and asserts the honest `apply_p253_rung` provenance).
- **Wave D — the registered rung v1.2.97 → v1.2.98 (`scripts/apply_p286_rung.py`, fail-closed postconditions):** the six auth-table DELETE REVOKEs (`core.totp_device`, `totp_recovery_code`, `webauthn_credential`, `webauthn_challenge`, `password_reset_token`, `email_verification_token` — report 5's H-04 extension; no production code path deletes them: tokens consume via used-shaped flags, devices revoke softly; the least-privilege answer is the REVOKE, not a policy granting a capability nothing exercises); the **one-default partial unique index** `uq_user_organisation_one_default (user_id) WHERE is_default` (report 4's F-M01 schema half — the P285/C3 demotion made structural; a held volume's legacy multi-default rows are adjudicated all-but-newest before the index builds); `journal.entry`'s org FK **CASCADE → RESTRICT** (report 5's registered L-01 — the immutable GL never reads as org-delete-cascadable; a dirty volume's orphaned rows fall back to NOT VALID: forward-enforced, never deleted to make a constraint land). The census HOLDS **48/158**.
- **Wave E — the web surface (the registered web family):** the dashboard gains **`unfiled_gst_liability`** (+`_display`) — the sum of Box 18 over COMPUTED/REVIEWED returns (report 5's L-03: the current-period Box 8 stays the card's own value; the unfiled sibling answers the audit's exhibit — a dashboard reading 0.00 while a computed overdue return carried 117.00; the card renders the amber line when non-zero); the coverage dialog surfaces the P285/B2 **late/timing disclosure counters** (a muted line under the badge grid — the backend-only disclosure reaches the operator's eyes); the settlement refusal **links the File F5 action** (report 3's M02 — the pre-filing state reads as a next step, never a dead-end error).
- **Wave F — the coverage POST boundaries (reports 4's F-L02 / 6's L01):** the declare / manual-evidence / supersede family rides strict boundary serializers — an UNKNOWN KEY refuses with the typed `coverage_unknown_field` (a typo — `documentdate` — was silently dropped and the DEFAULT applied, creating wrong statutory evidence with a 201); a non-scalar value refuses `coverage_invalid_field_type` (a dict reached the service's `str()` coercion and was STORED as its literal repr). The service keeps every domain rule (the single source of truth — the serializer is the boundary guard).
- **Wave G — the doc honesty:** the z-sandbox SKILL's census gate `42/141 → 48/158` (the LIVE measured pair — the stale gate was the drift class report 1's M02 flagged); the PAD's 45-domain-objects row → the live **48** (47 tables + 1 view, per-schema counts re-measured); **`docs/AUDIT_INDEX.md`** — the rolling register of the 66 independent audit reports (date, focus, the consuming wave; `scripts/build_audit_index.py`).
- **The standing gates:** pytest **4875** (4850 + 25; 0 failed 0 skipped, the canonical bare-`pytest` scope) · vitest **1388** (169 files) · tsc **0** · eslint 0/0 · ruff 0 · mypy holds **3428/3428** (the new lanes land typed clean) · schema **v1.2.97 → v1.2.98** · census **48/158** (holds) · e2e holds **86** (the 51st consecutive mobile-nav no-Tailwind-v4-bug proof — `transition-property: transform, translate, visibility` live-verified at 375px) · the corpus re-pin rides the measured counts (manifest, README badge, AGENTS/CLAUDE/PAD, poster, both docker lines, both SKILLs, the hostinger skill, DEPLOYMENT, the API guide addendum).
- **The REGISTERED items after P286:** the **archive-purge transactional boundary** (R2-DB-03/R6-M06 — staged durable export, resumable manifest, commit-time hold re-check) is **P287's first candidate**; the populated-volume v1.2.89→v1.2.98 rehearsal rides the owner's z-mirror; the tax-owner ruling family, FIN-01 netting, OPS-01 pagination, the bounded-batch row, the BCRS component disclosure stay REGISTERED; the dev-mirror posture family stays ignored-by-design.

# Changelog
## [3.107.0] — 2026-12-22 — P285: the evidence's own honesty — the six-report convergence wave — backend 4807 → 4850, vitest 1381 → 1384, badge 6320

- **The convergence** (the six new independent audit reports — `docs/Independent_Code_Review_Audit_Report_2026-12-21_1..6.md` — every finding re-validated against the codebase before planning; the plan: `docs/REMEDIATION_PLAN_2026-12-22_P285.md`): the reports converge on one theme — surfaces that present certainty the evidence does not carry. The window-rejection claims (reports 5/6's R5/R6 class) did **NOT reproduce** (the honest verdict: a false positive, documented in the plan's §0); the DialogTitle warnings, the build-gate defect and the substantive seams below all did. The register re-validated: the tax-owner ruling family, FIN-01 netting (a signed-net + counter-leg evidence model, not a one-line cap), the bounded-batch row (the 10k ceiling holds), OPS-01 pagination, the journal.entry org-FK RESTRICT + the gst_payable label (the next rung/web wave) stay REGISTERED; z-mirror stays the owner's; Django 6.1 stays skipped.
- **Wave A — the release gate (frontend):** the P281 review-row test lane passed the wrong props (`organisationId` where the component takes `orgId` + `onClose`) — the lane was red-on-green territory and `tsc --noEmit` exited TS2322: the standing `tsc 0` claim was FALSE. The lane renders with the component's real props and **tsc exits 0** again; the coverage dialog grows the explicit **review banner** (the violet review warning BEFORE the green all-clear — review is a classification debt, never a compliance breach) + the **effective deadline** on the row (`effective_deadline ?? deadline` — the early-filing projection becomes visible; `CoveragePosition` carries the field); the badge grid holds six members at the small tier; the AP settings Save disables on an invalid URL shape; the four dialogs that mounted Radix Dialog without a title carry **sr-only DialogTitle** (the 157-row banking lane runs warning-free). Vitest 1381 → **1384** (168 files).
- **Wave B — the Peppol coverage engine:** the settings GET now returns `access_point_url` + `access_point_legal_entity_id` (non-secret, `None` when absent — the reload-then-unrelated-save round-trip can no longer wipe the stored AP credentials); `coverage_position` counts `LATE_SUBMITTED`/`TIMING_UNKNOWN` inside `totals["submitted"]` (an evidenced submission is a submission — the disclosure counters `late_submitted`/`timing_unknown` carry the distinction) and the invariant row asserts `sum(primary buckets) == len(rows)` over mixed collections; `_component_amounts` skips `is_bcrs_deposit` lines (the F5 engine's own exclusion mirrored at the coverage seam — an SR invoice with a BCRS deposit classifies `STANDARD_RATED`, never `MIXED_REVIEW_REQUIRED`); `supersede_declaration` reads the original INSIDE the transaction under `select_for_update()` (the concurrent double-POST becomes the typed one-shot refusal, never the trigger's 500) with the correction's audit row `critical=True`; `submit_manual_evidence` + `count_unmaterialised_source_documents` filter `declaration_status='ACTIVE'` (a SUPERSEDED declaration no longer satisfies or shadows a source document).
- **Wave C — the session integrity:** a blacklisted-token presentation at the refresh seam is **REPLAY** — the seam revokes every outstanding token of the `sid` lineage (+ the CRITICAL audit row) and the whole family dies with the replayed predecessor (the cookie-era "the family survives" doctrine re-aimed to the stricter reuse-detection reading the report demands); org-scoped mutations on an `is_active=False` organisation refuse with the typed `organisation_inactive` at the middleware chokepoint (list-only filtering was never enough) and the default-org claim never embeds an inactive org; `_assign_owner_role` demotes the prior `is_default` memberships in the same transaction (one default, always).
- **Wave D — the archive's field census (the report's critical):** the P283/P284 archive serialized the return's core money fields but not its own evidence — `_serialize_return` now carries EVERY statutory field the model has (Boxes 9–17, 19, 21, the filing declaration with its 21-box snapshot + SHA-256 + the override/amendment evidence, the retained-asset declaration, the amendment lineage, the review/file/pay stamps, the IRAS confirmation fields); the coverage children gain the submission evidence (`submitted_at`, `evidence_ref`, `submission_status`, the declaration/supersession chain, the exclusion reason, the counterparty UEN, the components) and the allocations gain the reversal state + evidence links; `archive_version` bumps to **2** (the envelope self-describes the contract — existing archives stay readable, completeness-unknown, never silently relabelled). The **field-census drift-gate** (the P284 FK-census doctrine at the field grain): a test walks the `GSTReturn` model's concrete field list against the serialized key set (and the same for both child maps) — a future field addition **fails the census** until the archive carries it.
- **Wave E — the RLS purge rung (schema v1.2.96 → v1.2.97, `scripts/apply_p285_rung.py`):** the coverage document gains its DELETE policy `rls_delete_invoicenow_coverage` (the app role's rebuild sweep becomes REAL under FORCE RLS — the stale-row delete was a silent no-op for the serving role; a manual declaration stays append-only to the serving role, the P279 doctrine holds); the three AUTHORISED-PURGE guards require `pg_has_role(session_user, 'ledgersg_retention', 'member')` **alongside** the `app.retention_purge` GUC (the one-line `SET` tamper switch dies) with the floor/hold checks on every child guard and the SGT civil date basis (`app.sgt_date()`-shaped, never `now()::date`); the `ledgersg_retention` operator role is provisioned with narrow DELETE grants on the retention families. The census moves **48/157 → 48/158**.
- **Wave F — the migration machinery (the held-volume upgrade path):** the two missing rung scripts exist again (`apply_p274_rung.py` v1.2.90, `apply_p275_rung.py` v1.2.91 — a held-volume v1.2.89 → v1.2.97 walk has every rung); `apply_p279_rung.py` preflights and SKIPS its historical trigger DDL when the installed body already carries the v1.2.96 vocabulary (never reinstall an older body); `_stamp_schema_rung` returns a **typed outcome per database** (a history-read failure is a REFUSAL, never permission-to-continue — the fail-open gate closes; the P278–P282 callers stop phrase-matching combined stdout); the standalone upgrade blocks stamp `STANDALONE-UPGRADE` provenance (never FRESH-BOOT) and the runner stops rewriting the fresh-boot row to `manual`.
- **The standing gates:** pytest **4850** (4807 + 43; 0 failed 0 skipped) · vitest **1384** (168 files) · tsc **0** (the claim is true again) · eslint 0/0 · ruff 0 · mypy holds **3428** · schema **v1.2.96 → v1.2.97** · census **48/158** · e2e holds **86** (the mobile-nav proof rides the standing lane) · the corpus re-pin rides the measured counts.
## [3.106.0] — 2026-12-21 — P284: the archive's completeness — the reminder-delivery evidence + the last silent cascade into the statutory record — backend 4802 → 4807, badge 6274

- **The re-audit's find** (the standing instruction's rigorous code audit of the P282–P283 retention family; the plan: `docs/REMEDIATION_PLAN_2026-12-21_P284.md`): the FK census of `gst."return"` shows **five** incoming foreign keys; the P283 archive serialized **three** children. `gst.reminder_delivery.return_id` — **ON DELETE CASCADE at the DB** (the P186 delivery-outbox family, deliberately operational at P278) — was silently cascaded by the purge's raw `DELETE`, **unarchived**: the filing-reminder delivery history (which milestones fired, when, to which recipient, the sent stamps) is the evidence the app discharged its notification duty, and LSG26-M05's doctrine (the purge must not erase evidence) demands it ride the archive.
- **Wave A — the completeness:** `archive_return` gains `reminder_deliveries` (the milestone, the recipient, the claim-lease pair, the sent evidence stamp — ordered `(milestone_day, recipient_email)` for the digest's determinism); `purge_return`'s children-first order becomes **EXHAUSTIVE by construction** — every FK child deleted explicitly after being archived, so the raw return delete never relies on a silent DB cascade.
- **Wave B — the no-silent-cascade doctrine, made structural:** the FK census drift-gate — a test that walks `pg_constraint` for every FK into `gst."return"` and asserts each child is ARCHIVED (its rows serialized by `archive_return`), RESTRICT at the DB (the P278 statutory mirror), or the self-FK (the amendment lineage — a parent reference). A future FK addition into the statutory record **fails the census** until its family is handled — the doctrine is enforced by the schema's own truth, never a hand-maintained list.
- **Wave C — the recovery note:** the command's `--archive-dir` help now documents the honest recovery: a purge whose transaction rolls back AFTER the file write leaves a stale archive of a return that was never purged — a faithful snapshot of live evidence (harmless), and the retry's never-overwritten refusal names the recovery (remove the stale file, re-run). The safe direction is deliberate: an archive without a purge beats a purge without an archive.
- **The scope decision:** the reminder family stays operational (model + DB CASCADE — a COMPUTED return's normal owner-initiated delete must not refuse on delivery-log rows); the purge path is covered by the explicit delete, and the census gate holds the doctrine. The split is the deliberate P278 scope, now documented in the census test.
- **The register re-validated:** the turnover monitor + the cohort ruling + the IRAS-exception policy beyond F7 (also a tax-owner ruling — P267/P268's own framing) stay REGISTERED; the normalized child-table composition + the GitHub branch-protection rows stay REGISTERED; the bounded-batch row stays measurement-backed REGISTERED at 10k (3.67s; the ceiling holds); z-mirror + Django 6.1 stay the owner's / skipped.
- **The standing gates:** pytest **4807** (4802 + 5; 0 failed 0 skipped) · vitest holds **1381** (168 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema holds **v1.2.96** (no rung — service + command + test surface only) · census holds **48/157** · e2e holds **86** · the corpus re-pin rides the measured counts.

## [3.105.0] — 2026-12-21 — P283: the retention-aware archival tier — the export-before-purge guarantee — backend 4792 → 4802, badge 6269

- **LSG26-M05's last arm** (the retention-aware archival; the plan: `docs/REMEDIATION_PLAN_2026-12-21_P283.md`). The register re-validated: the turnover monitor + the cohort/transaction-date ruling stay REGISTERED (tax-owner rulings); the IRAS-exception policy beyond F7, the normalized child-table composition, the GitHub branch-protection rows stay REGISTERED; z-mirror stays the owner's; Django 6.1 stays skipped.
- **Wave A — the archival serialization:** `retention_service.archive_return` + `archive_document_and_digest` (the PDPA export convention: the canonical JSON + the SHA-256 digest over the EVIDENCE basis — the document minus the volatile envelope keys `archived_at`/`archived_by`, so the same evidence always digests the same). The children (the coverage rows, the settlement allocations, the retained assets) are read from the LIVE rows before any delete — the archive is never a post-hoc reconstruction — in a self-describing envelope (archive_version, schema_version, org, the period, the operator).
- **Wave B — the export-before-purge guarantee (structural):** `--archive-dir <dir>` is REQUIRED for `--purge --commit` (no archive, no purge); the dir must exist (the purge never creates trees); the target `return_<id>.json` must not exist (a prior archive is never overwritten — the append-only doctrine at the file level); the archive lands BEFORE the deletes; the CRITICAL audit row carries the archive path + the SHA-256 digest (the receiver re-derives by stripping the same two envelope keys — the round-trip lane proves it).
- **Wave C — the bounded-batch 10k measurement:** the coverage rebuild at 10,000 documents — **3.67s (2,725 docs/s)** on this sandbox's test DB (the P278 1k measurement: 0.31s, 3,232 docs/s); the register's 60s ceiling HOLDS — the row stays measurement-backed REGISTERED at 10k (the P278 rule: the read-side batching graduates only on a ceiling failure). `scripts/measure_rebuild_p283.py` is the reproducible probe (the raw-SQL set-based creation — the bulk_create UNNEST path hits the doc_type enum cast — with the self-cleaning finally block).
- **The standing gates:** pytest **4802** (4792 + 10; 0 failed 0 skipped) · vitest holds **1381** (168 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema holds **v1.2.96** (no rung — the archival is service + command surface only) · census HOLDS **48/157** · e2e holds **86** · the corpus re-pin rides the measured counts.

## [3.104.0] — 2026-12-21 — P282: the retention policy's completion — the ORM RESTRICT mirror + the statutory floor — schema v1.2.96, backend 4766 → 4792, badge 6259

- **The register's oldest standing row, completed** (report 2's **LSG26-M05** — the ledger families' own retention policy; the plan: `docs/REMEDIATION_PLAN_2026-12-21_P282.md`). The register re-validated: the turnover monitor + the cohort/transaction-date ruling stay REGISTERED (tax-owner rulings); the IRAS-exception policy beyond F7, the bounded-batch row (0.31s at 1k), the normalized child-table composition stay REGISTERED; the GitHub metadata rows stay REGISTERED (the branch-protection ask — an owner's repo-settings action); z-mirror stays the owner's; Django 6.1 stays skipped.
- **Wave A — the ORM RESTRICT mirror (this wave's own re-audit find):** the P278 rung (v1.2.92) flipped ten FKs `ON DELETE CASCADE → RESTRICT` at the DB level, but the ORM declarations still cascaded — Django's deletion collector follows the MODEL's declaration (children deleted first, in Python), so the DB RESTRICT **never fired on any Django-driven delete** (any management shell, test or future cleanup job calling `org.delete()` cascaded the statutory evidence silently — LSG26-M05's exact scenario). Nine FK sites flip to `on_delete=PROTECT` (GSTReturn.org, InvoiceDocument.org, PeppolTransmissionLog.org, RetainedAsset.org + .return, GSTSettlementAllocation.org + .return, InvoiceNowCoverageDocument.org + .gst_return — the `TenantModel` base stays CASCADE for the non-statutory families; the settings' org FK stays CASCADE, the exact mirror; the transmission's `document_id` is a raw UUID — the DB RESTRICT covers it).
- **Wave B — the statutory floor (schema rung v1.2.95 → v1.2.96, `scripts/apply_p282_rung.py`):** `gst."return"` gains `retention_until DATE` (**DERIVED** by the `trg_return_retention_stamp` trigger — `period_end + 5 years`, the IRAS five-year record-keeping doctrine; never a writable value, never an app-side stamp a raw insert could skip) + `legal_hold BOOLEAN NOT NULL DEFAULT FALSE` (the owner's hold). The statutory guard (`prevent_filed_return_mutation`) gains the **AUTHORISED-PURGE arm** (past the floor, not held, the purge command's session setting `app.retention_purge = 'authorised'` — the audit row rides the command; the raw path stays refused at ANY grant level) + the **retention-METADATA arm** (the hold's own toggle + the rung's back-fill — the stamp and the hold are never statutory evidence). The deletion policy lives in the guard's own doctrine home (the design collision with the guard's absolute FILED/AMENDED/EXPIRED permanence resolved there).
- **Wave C — the authorised purge path (LSG26-M05's own remedy):** `apps/core/services/retention_service.py` + the `retention_purge_admin` command (the break-glass idiom: dry-run by default, `--commit` the explicit write, `--as-user` required, the CRITICAL `AuditEventLog` row on the surviving org anchor, the honest typed refusals — the floor, the hold, the status, the unknown return). The purge acts one return at a time (never a bulk sweep), FILED/AMENDED only (a pre-filing return is the app's own lifecycle; an EXPIRED tombstone is never deletable), children-first (the PROTECT mirror's own demand). The legal hold's own toggle (`--hold` / `--release`, audited). The allocation + coverage child guards gain the purge carve-out; the audit action vocabulary grows the three `RETENTION_*` words at every action-CHECK site.
- **The finds along the way:** the schema file's guard bodies evolve across multiple `CREATE OR REPLACE` sites (the base + the rung re-applies — a fresh load's live body is the LAST); the extraction now takes the last body (the first-body extraction had re-applied a stale guard — 22 settlement rows failed until the fix); the p235 script's embedded body re-synced (the n5 drift pin); the schema file's partial-index anchor repaired (`uq_gst_return_f5_f8_period` is a PARTIAL index — the fresh load is clean again).
- **The standing gates:** pytest **4792** (4766 + 26; 0 failed 0 skipped) · vitest holds **1381** (168 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema **v1.2.95 → v1.2.96** · census HOLDS **48/157** · e2e holds **86** · the corpus re-pin rides the measured counts.

## [3.103.0] — 2026-12-21 — P281: the component composition + the review row's web rendering — schema v1.2.95, backend 4758 → 4766, vitest 1377 → 1381, badge 6233

- **The register's deeper rung** (report 2's **LSG26-M03** FIRST fix shape: "preserve component-level amounts/classifications for mixed documents"; the plan: `docs/REMEDIATION_PLAN_2026-12-20_P281.md`): P280's marker verdict now carries its evidence — the composition is preserved. The register re-validated: the GitHub metadata rows are the branch-protection ask (R2's LSG26-M07 / R5's repeat) — **an owner's repo-settings action** (a commit cannot set branch protection); the statutory turnover monitor, the cohort/transaction-date ruling, the IRAS-exception policy beyond F7, the ledger families' retention, the bounded-batch row all stay REGISTERED; z-mirror stays the owner's; Django 6.1 stays skipped.
- **Wave A — the component composition (schema rung v1.2.94 → v1.2.95, `scripts/apply_p281_rung.py`):** the coverage document gains the eight nullable per-family columns `component_{sr,zr,es,os}_{net,gst}` NUMERIC(19,4) (NULL = the family absent); **the unified identity scan** — `_component_amounts` derives the per-family (net, gst) sums AND `_supply_type` becomes its set-logic consumer (one scan, both consumers; the aggregate GST is the SR component's own evidence; the composition agrees with the verdict by construction). The build's desired/diff/bulk machinery writes them (no new write shape); the position's rows expose the `components` list. The manual rows stay component-free (the composition is a BUILD artifact — the P264/A04 ownership doctrine).
- **The P280 latent find repaired:** the P280 model field-widen hit `document_type` instead of `supply_type` (the first max_length=16 in the file) — Django's `bulk_update` truncates at the model's max_length (the create path does not), so the a8 rebuild's MIXED row was stored as the 16-char `MIXED_REVIEW_REQ` and refused by the six-value CHECK. `supply_type` now `max_length=24`, `document_type` reverted to its DB width (16), and the `SUPPLY_TYPES` choices grown with the two markers.
- **Wave B — the review row's web rendering (this wave's own re-audit of the P279/P280 changes):** P280 grew the position's vocabulary but the dialog was never taught it — the review row rendered with NO style mapping and the dedicated counter was INVISIBLE. The dialog now renders the **REVIEW** badge (the P271 every-totals-member doctrine), the **REVIEW_REQUIRED violet tier** (the operator's own resolution — never blank, never a red overdue alarm), and the **composition disclosure** on review rows (the per-family amounts line: "SR 100.00 (GST 9.00) · ZR 100.00 (GST 0.00)"); the `CoveragePosition` type grows `totals.review_required` + the row's `components` (with the defensive optional — an older API response may lack the member).
- **The standing gates:** pytest **4766** (4758 + 8; 0 failed 0 skipped) · vitest **1381** (1377 + 4; 168 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy **holds the 3428 pin** · schema **v1.2.94 → v1.2.95** · census HOLDS **48/157** (eight columns on an existing table are census-neutral) · the numeric-column census **65 → 73** · e2e holds **86** · the corpus re-pin rides the measured counts.

## [3.102.0] — 2026-12-21 — P280: the classification honesty + the correction seam's step-up — schema v1.2.94, backend 4743 → 4758, vitest holds 1377, badge 6221

- **The register's strongest remaining product row** (report 2's **LSG26-M03**: "Supply classification still invents certainty for mixed or missing evidence" — *Reasoned*; the plan: `docs/REMEDIATION_PLAN_2026-12-20_P280.md`): positive aggregate GST immediately yielded one document-level STANDARD_RATED (a mixed SR+ZR document lost its composition) and absent metadata became "a confident zero-rated assertion rather than an explicit unknown". The P279 REGISTERED items re-validated: the statutory turnover monitor, the cohort/transaction-date ruling, the IRAS-exception policy beyond F7, the ledger families' retention, the GitHub metadata rows, the bounded-batch row (0.31s at 1k) all stay REGISTERED; z-mirror stays the owner's; Django 6.1 stays skipped; **the component-level amounts preservation stays REGISTERED** (the deeper rung if the owner wants it).
- **Wave A — the review markers (schema rung v1.2.93 → v1.2.94, `scripts/apply_p280_rung.py`):** the coverage supply_type column widens VARCHAR(16) → VARCHAR(24) and its CHECK admits `MIXED_REVIEW_REQUIRED` + `UNKNOWN_REVIEW_REQUIRED` (the build's honest verdict); `ck_coverage_gst_only_standard` admits MIXED as a GST-carrying class (the mixed document's SR component is real GST). `_supply_type` restructured: the aggregate GST counts as the SR **component** (never pre-empts the composition count — a mixed SR+ZR document with positive GST reads MIXED); **2+ families → MIXED_REVIEW_REQUIRED; absent evidence → UNKNOWN_REVIEW_REQUIRED** (the report's exact ask); the pure families and the OVR identity quartet hold (identity-driven, never UNKNOWN); the family flags initialise outside the lines block (a charged line-less document reads STANDARD_RATED — the hoist bug the P257 c3 row caught).
- **Wave B — the position reads:** the coverage position's review rows read `REVIEW_REQUIRED` + count ONLY in the dedicated `review_required` bucket — **excluded from the compliant/overdue denominators until the source evidence resolves** (the rebuild's content comparison re-classifies). The manual-declaration vocabulary holds its four real classes (the markers are the BUILD's verdict, never declared).
- **Wave C — the P279 register's step-up rider:** `supersede_declaration` joins the deliberate statutory acts — `require_step_up` with the `coverage_correction` scope (registered in BOTH frozensets — the P218 equality gate holds); the typed `MfaStepUpRequired` 403 on a stale, absent or foreign-scope window; the correction lands on a fresh sid-bound window.
- **The doctrine re-aim:** the P257 c4 pin asserted the ZERO_RATED fallback for absent evidence was "never an invented label" — the audit's finding is that it WAS the invented label; the pin re-aims to UNKNOWN_REVIEW_REQUIRED.
- **The standing gates:** pytest **4758** (4743 + 15; 0 failed 0 skipped) · vitest **holds 1377** (no web change) · tsc 0 · eslint 0/0 · ruff 0 · mypy **holds the 3428 pin** · schema **v1.2.93 → v1.2.94** · census HOLDS **48/157** (a column widening + two CHECK replacements are census-neutral) · e2e holds **86** · the corpus re-pin rides the measured counts.

## [3.101.2] — 2026-12-21 — P279: the manual declaration's controlled supersession — schema v1.2.93, backend 4732 → 4743, vitest holds 1377, badge 6206

- **The register's most consequential product row** (report 2's **LSG26-H06**: "Manual coverage declarations have no controlled correction mechanism" — *Verified*; the plan: `docs/REMEDIATION_PLAN_2026-12-20_P279.md`): the P264 trigger refused every UPDATE/DELETE on a manual row and no supersede route existed — a wrong date, counterparty, amount or evidence reference was permanently operative ("none is an acceptable controlled accounting correction workflow"). The P278 REGISTERED items re-validated: the statutory turnover monitor, the cohort/transaction-date ruling, the stored mixed-supply classification, the IRAS-exception policy beyond F7, the ledger families' retention, the GitHub metadata rows, the measurement-backed bounded-batch row (0.31s at 1k) all stay REGISTERED; z-mirror stays the owner's; Django 6.1 stays skipped.
- **Wave A — the supersession state machine (schema rung v1.2.92 → v1.2.93, `scripts/apply_p279_rung.py`):** `gst.invoicenow_coverage_document` gains `declaration_status` (ACTIVE|SUPERSEDED — the terminal state), the `supersedes_declaration_id` self-FK chain, and the `supersession_reason`/`superseded_at`/`superseded_by_id` columns (the reason/actor/timestamp the report demands); the P264 unique key narrows to ACTIVE rows (a partial unique INDEX — one EFFECTIVE declaration per key; the superseded chain keeps its immutable identity without blocking the successor); the manual-evidence guard's THIRD carve-out — the ONE-SHOT supersession flip (ACTIVE → SUPERSEDED + the reason/at/by fill; every other column frozen; the same-trigger RAISEs stay for everything else). The state-machine lane: 6 rows (the flip, the one-shot rule, the frozen content, the partial unique, the absolute DELETE, the chain's queryability).
- **Wave B — the correction transaction:** `supersede_declaration` — the successor row carries the corrected content through `declare_document`'s OWN validation path (no second basis), the original's terminal flip, and the VOID audit row (`old_data` the original's identity, `new_data` the reason + the successor) land ATOMICALLY — a correction that cannot be audited does not happen. The API route `POST invoice-now-coverage/{id}/supersede/` (CanFileGST — the filer's deliberate act, the declare family's posture): the typed refusals — `coverage_already_superseded` (400), `coverage_not_a_manual_declaration` (400), `coverage_supersession_reason_required` (400), the cross-org declaration → 404 (the tenant isolation reads exactly like a miss); a failed successor validation rolls the whole correction back (no half-flip).
- **Wave C — the position reads:** the coverage position, the rebuild's existing-rows match, and the declare duplicate gate all filter `declaration_status='ACTIVE'` — the report's "position reads must use only the effective successor while preserving the entire chain"; the superseded original never counts toward the position and never blocks the successor's key.
- **The honest finds along the way:** a partial unique cannot ride `ALTER TABLE ADD CONSTRAINT` — the partial form is a unique INDEX (Django's own `UniqueConstraint(condition=)` idiom); the same-transaction `now()` stability makes an identical re-flip a frozen no-op (the one-shot probe carries new intent); a trigger RAISE maps to the generic `Exception` (the P264 house idiom, not `IntegrityError`); the audit write path is `AuditEventLog.emit`; and `pg_index`'s predicate column is `indpred`.
- **The standing gates:** pytest **4743** (4732 + 11; 0 failed 0 skipped — one settlement row flaked mid-run and passed standalone, the known concurrency-artifact class) · vitest **holds 1377** (no web change) · tsc 0 · eslint 0/0 · ruff 0 · mypy **holds the 3428 pin** (the +3 growth fixed at the source) · schema **v1.2.92 → v1.2.93** · census HOLDS **48/157** · e2e holds **86**.

## [3.101.1] — 2026-12-21 — P278: the statutory evidence chain's retention hardening + the coverage-rebuild measurement — schema v1.2.92, backend 4723 → 4732, vitest holds 1377, badge 6195

- **The register's two measurement/action rows** (the plan: `docs/REMEDIATION_PLAN_2026-12-20_P278.md`; the P277 register re-validated in full — the statutory turnover monitor, the cohort/transaction-date ruling, the stored mixed-supply classification, the adjustment-posting workflow, the IRAS-exception policy beyond F7, the GitHub metadata rows all stay REGISTERED; the z-mirror stays the owner's (no feedback); Django 6.1 stays skipped).
- **Wave A — the statutory evidence chain's retention hardening (report 2's LSG26-M05: the five-year retention vs the cascade-delete design):** schema rung **v1.2.91 → v1.2.92** (`scripts/apply_p278_rung.py`): **ten FKs flip ON DELETE CASCADE → ON DELETE RESTRICT** — `gst."return"`(org_id), `invoicing.document`(org_id), `gst.peppol_transmission_log`(org_id, document_id), `gst.retained_asset`(org_id, return_id), `gst.settlement_allocation`(org_id, return_id), `gst.invoicenow_coverage_document`(org_id, gst_return_id) — an org with live statutory records REFUSES deletion; the archived-org path (`is_active=False`) is the honest cessation handling (its records stay readable through the RLS window — the lane's a8 proof); the ledger families stay CASCADE (their own retention is the register's separate design row). The lane: `tests/security/test_retention_restrict_p278.py` (8 rows — the per-family REFUSALS, the statutory-clean org deletes clean, the parent-level REFUSALS, the archived-org read side). The schema file's ten inline FK lines flipped in place (`scripts/flip_p278_fks.py` — fresh initdb loads carry RESTRICT directly).
- **Wave B — the coverage-rebuild measurement at SCALE (report 1's OPS-01: "reasoned, not benchmarked"):** `tests/perf/test_coverage_rebuild_scale_p278.py` — the 1,000-document period's full `build_coverage_ledger` walk, **MEASURED at 0.31s (3,232 docs/s)**, pinned under the 60s pathological-class ceiling. The register's measurement-first answer: the bounded-batch/set-based reconciliation **stays REGISTERED** — no proven need at this scale; if a future measurement fails the ceiling, the batching fix graduates to the next wave's headline.
- **The honest finds along the way:** the ORM's bulk UNNEST path cannot cast the `doc_type` enum (the benchmark seeds via raw SQL with explicit casts); the tax-code rate is a FRACTION (0–1, `chk_rate_range`); the transmission log's `document_id` is a raw UUID column, not an ORM FK; the test-DB orphans from a killed mid-flush baseline refuse the FK rebuild until cleaned (the rung's pre-flight caught it).
- **The standing gates:** pytest **4732 passed / 0 failed / 0 skipped** (the ZERO-SKIP suite; 4723 → 4732 — the retention lane's 8 + the benchmark's 1) · vitest **holds 1377** (no web change this wave) · tsc 0 · eslint 0/0 · ruff 0 · mypy **holds the 3428 pin** · schema **v1.2.91 → v1.2.92** (the rung) · census HOLDS **48/157** (a constraint DROP/ADD moves no table, no policy) · e2e holds **86**.

## [3.101.0] — 2026-12-21 — P277: the app-role lane's full-family sweep + the rolling-sales card's display honesty — backend 4717 → 4723, vitest 1372 → 1377, badge 6186

- **The register's two actionable rows** (the plan: `docs/REMEDIATION_PLAN_2026-12-20_P277.md`; the P276 register re-validated in full — the z-mirror stays the owner's (no feedback), Django 6.1 stays skipped, the statutory turnover monitor / the cohort ruling / the stored mixed-supply classification / the adjustment-posting workflow / the retention-cascade design / the IRAS-exception policy / the coverage-rebuild batching / the GitHub metadata rows all stay REGISTERED).
- **Wave A — the app-role lane's full-family sweep** (the P276 completion report's own next-wave candidate): the structural matrix — the **41-table FORCE RLS census pinned at the measured count** (a new tenant table without its policy REFUSES the gate, forcing the registration — the corpus-truth doctrine), every family table carries a SELECT-scope policy (whatever its name: the `schema_rung_history` platform disclosure and the security family's user-keyed shapes are the documented exceptions), the `ledgersg_app` SELECT grant on every family table, and every `rls_select` policy keyed on a GUC basis (the org GUC or the user GUC — never a `USING (true)` relaxation). Plus the seeded extension: four more audit-critical families (`gst.settlement_allocation`, `banking.bank_transaction`, `journal.entry` — honouring the P243 min-two-lines doctrine in the seed — and `gst.peppol_transmission_log`), the OWNER connection seeding via raw SQL with minimal parents, the APP connection probing: invisible outside the tenant window, visible inside it.
- **Wave B — the rolling-sales card's display honesty (report 7's LSG27-M09 display arm):** the card names itself **"Rolling 12-month sales"** (never the statutory-sounding "GST Threshold"), carries the basis callout (the P209 `gst_threshold_basis` key naming the IRAS calendar-year taxable-turnover test), and the SAFE member renders the information tone (the slate bar — never the compliance accent). The WARNING/CRITICAL members keep their semantics; the statutory turnover monitor itself (calendar + prospective bases) stays REGISTERED (a tax-owner ruling). R3's mixed-currency monitor ask re-verified at source (the base-currency sums).
- **The lane's honest structural finds:** the family's policy NAMES are not uniform (`schema_rung_history_select` USING (true) — the health endpoint's own disclosure; the security family keys on the user GUC) — the matrix pins the SHAPES, not the names; the journal's seed must carry its two lines (the P243 integrity trigger).
- **The standing gates:** pytest **4723 passed / 0 failed / 0 skipped** (the ZERO-SKIP suite; 4717 → 4723 — the full-family module's 6 rows) · vitest **1372 → 1377** (the rolling-sales card module's 5 rows) · tsc 0 · eslint 0/0 · ruff 0 · mypy **holds the 3428 pin** · schema HOLDS **v1.2.91** (no rung — read/display-side only) · census 48/157.

## [3.100.9] — 2026-12-21 — P276: the evidence lifecycle's completion — the web affordance + the timeliness dimensions + the app-role lane — backend 4702 → 4717, vitest 1366 → 1372, badge 6175

- **The register's next three actionable rows** (the plan: `docs/REMEDIATION_PLAN_2026-12-20_P276.md`; the P275 register re-validated in full — the z-mirror stays the owner's (no feedback), Django 6.1 stays skipped, the cohort/transaction-date ruling stays a tax-owner decision, the stored mixed-supply classification stays REGISTERED).
- **Wave A — the evidence web affordance:** the coverage dialog's DECLARED rows gain the inline **Add evidence** disclosure (the IRAS reference + the optional submitted-at timestamp; an omitted timestamp honestly reads `TIMING_UNKNOWN`, never a fabricated "now"). The affordance is absent on SUBMITTED rows (the one-shot doctrine's UI arm — an evidenced row never re-points) and on EXCLUDED rows. The typed refusals (the one-shot `coverage_evidence_already_submitted`, the filed period, the bounded lengths) render inline, never a silent close. The api-client gains the `invoiceNowCoverageEvidence` member + the hook `useSubmitCoverageEvidence` (the P272 declaration's own refetch idiom).
- **Wave B — the timeliness dimensions (report 7's LSG27-M04):** "late evidence is indistinguishable from timely submission" — the position read's computed status now derives **`LATE_SUBMITTED`** (the evidence arrived on a civil date past the projected effective deadline — the `localdate` idiom, never the UTC `.date()` trap) and **`TIMING_UNKNOWN`** (evidence without a timestamp — the honest unknown). A disclosure vocabulary, never a gate: the F5 filing gate reads the evidence's PRESENCE (the P273 doctrine), never its timeliness — IRAS assesses the penalties; the ledger discloses the facts. The dialog's chip map gains the amber `LATE_SUBMITTED` + the slate `TIMING_UNKNOWN`.
- **Wave C — the app-role pytest lane (report 8's role-disparity finding):** "the pre-auth RLS defects historically escaped pytest" — the lane (`tests/security/test_app_role_lane_p276.py`, the P160/P174 two-connection convention: the OWNER connection seeds, `ledgersg_app` probes) sweeps the pre-auth RLS fence matrix: the RLS-subject proof, the cross-tenant invisibility of the RLS-critical families (invoicing.document, gst.return, invoicing.contact, gst.invoicenow_coverage_document), the tenant window's own visibility (the fence opens exactly at the window; a second org's rows stay invisible even inside org A's window), and the §15 grant boundaries (no UPDATE on the append-only audit trail, no DELETE on app_user/currency, no DDL). The lane closes the disparity INSIDE the one suite (the ZERO-SKIP doctrine holds); the module owns its committed-world cleanup (the P179 idiom — the SQL-first unmanaged models never flush).
- **The lane's honest corrections along the way:** the app_user INSERT is LEGAL for the serving role (the registration flow needs it — the boundary is the append-only audit trail, not the user table); the trigger's DELETE-arm doctrine verified intact.
- **The standing gates:** pytest **4717 passed / 0 failed / 0 skipped** (the ZERO-SKIP suite; 4702 → 4717 — 15 new rows: the lane's 9 + the timeliness' 6) · vitest **1366 → 1372** (the dialog evidence module's 6 rows) · tsc 0 · eslint 0/0 · ruff 0 · mypy **holds the 3428 pin** · schema HOLDS **v1.2.91** (no rung — the status is read-computed) · census 48/157.

## [3.100.8] — 2026-12-20 — P275: the two-way reconciliation model's BUILD side (the registered model's landing wave) + the manual-evidence lifecycle + the F7 display honesty — backend 4683 → 4702, badge 6154, schema v1.2.90 → v1.2.91

- **The register's landing wave** (the plan: `docs/REMEDIATION_PLAN_2026-12-20_P275.md`; the standing register of P272/P273/P274 re-validated in full): the two-way coverage model's read side (P268–P271) and write seam (P272/P273) were the landed halves — the BUILD-side decisions stayed REGISTERED across three waves. This wave takes them with the open product decisions resolved in the plan's §3 (each documented): the checksum form, the version-stamp basis, the deletion policy, and the one-shot upgrade carve.
- **Wave A — the persisted content identity (schema rung v1.2.91):** `gst.invoicenow_coverage_document` gains `content_checksum CHAR(16)` (a stable 16-hex truncated SHA-256 over the row's materialised content fields — the P270 comparison basis, hashed; the canonical field order is the contract) + `build_version VARCHAR(12)` (the schema version at materialisation). BOTH writers stamp them (the build and `declare_document`); the staleness read gains the checksum fast path (a matching stored digest skips the field comparison — the observable semantics UNCHANGED, the field comparison stays the authority). The census HOLDS 48/157 (columns only).
- **Wave B — the batch-upsert build:** the per-document `update_or_create` loop (one SELECT + one INSERT/UPDATE per document — the pre-P275 shape) becomes a batched materialisation: ONE bulk INSERT for new rows + ONE bulk UPDATE for changed rows + ZERO writes for unchanged rows (the checksum is the skip test). The write shape is CONSTANT in the document count (pinned by the query-budget row: a 12-document steady-state rebuild issues no writes at all; one content change + one new document issues at most 3 write statements). The P264/P256 doctrines ride unchanged (the manual-row skip, the preserved evidence).
- **Wave C — the resolved deletion policy:** a stale SOURCE-LINKED row (its source voided, basis-moved, or deleted — `source_document_id` NULL via ON DELETE SET NULL) is the build's own materialisation gone stale, NOT evidence: the next build DELETES it (the ledger mirrors the return at build time). The trigger's DELETE arm narrows to MANUAL rows (the append-only doctrine intact — source rows were always deletable in doctrine, the pre-v1.2.91 trigger guarded ALL deletes); the P268 read keeps its between-builds disclosure role.
- **Wave D — the manual-evidence UPGRADE seam:** a DECLARED row (declared without its evidence reference) gains its IRAS submission evidence exactly ONCE — `submit_manual_evidence` (the typed refusals mirroring `declare_document`'s own family: the one-shot, the filed period, the non-manual row, the bounded lengths) + `POST /api/v1/{org_id}/peppol/invoice-now-coverage/evidence/` (POST-only by design — the append-only doctrine's own shape; CanFileGST, the declaration endpoint's own floor). The DB half is the v1.2.91 rung's guarded carve-out: the trigger permits a manual row's `evidence_ref`/`submitted_at` fill from NULL exactly once, every other column frozen. The lifecycle completes: the upgraded row reads SUBMITTED at the position read.
- **Wave E — the F7 display honesty (R8 §5.1's named residual):** a REQUESTED F7 whose five-year correction window closed during the 14-day request lifetime still displays its `filing_due_date`, but the deadlines read now discloses `f7_window_closed` on the serialized row (computed from the SAME `_f7_correction_window_close` helper the file/amend/request seams enforce — one policy, every surface). The member is additive (present on every row: false for F5s and open-window F7s).
- **The re-audit pass (the mandate's own ask):** all eight independent reports' open residuals verified remediated by P274 at source (the OS/OP 500, the SGT deadline, the refund sign, the measured journal, the MFA fail-closed, the dashboard base-currency/schema, the AP fields, the attribution freeze) — no new findings beyond the register. The dev/demo-posture family stays IGNORED per the standing instruction; the z-mirror rebuild stays the owner's (no feedback received); Django 6.1 stays skipped (django-celery-beat 2.9.0 still pins `Django<6.1`).
- **The standing gates:** pytest **4702 passed / 0 failed / 0 skipped** (the ZERO-SKIP suite; 4683 → 4702 — 19 new rows across 3 modules) · vitest **holds 1366 (165 files)** (the evidence endpoint's web affordance is REGISTERED for the next wave; the API guide documents the seam) · tsc 0 · eslint 0/0 · ruff 0 · mypy **holds the 3428 pin** · schema **v1.2.91** · census 48/157.

## [3.100.7] — 2026-12-20 — P274: the eight independent audits' convergence wave (the coverage ledger's statutory honesty, the settlement cash arm's measured truth, the MFA fail-closed gate, the dashboard's honest health, the migration tooling's fail-closed fences) — backend 4637 → 4683, badge 6135, schema v1.2.89 → v1.2.90

- **The inputs:** the EIGHT independent code review audit reports (`docs/Independent_Code_Review_Audit_Report_2026-12-20_{1..8}.md`, landed at `03c0aa8c`) reviewed and validated finding-by-finding at source — every file:line claim re-read against the tree before any wave was planned. The dev/demo-posture family (the published `Z_SANDBOX_SECRET_KEY`, DEBUG, the public admin, plain HTTP, non-Secure cookies, report-only CSP) stays IGNORED per the owner's standing instruction (the `ledgersg.jesspete.shop` pair is an intentionally deployed dev/demo testing environment — the z_sandbox dev env settings are unchanged). The z-mirror image rebuild stays the owner's independent handling; the Django 6.1 upgrade stays skipped (django-celery-beat 2.9.0 still pins `Django<6.1`). LSG24-H05 dismissed as stale (the P263 active-only org filter verified at source and live). The plan: `docs/REMEDIATION_PLAN_2026-12-20_P274.md`.
- **Wave A — the coverage ledger's statutory honesty (the eight reports' convergent top finding, R1-HIGH-01 / R4-GST-01 / R5-R16-H01 / R6-LSG27-H02 / R7-H01 / R8-AUD-H01):** an approved OS/OP document classified `OUT_OF_SCOPE` with no `exclusion_reason`, the v1.2.88 `ck_coverage_exclusion_has_reason` CHECK refused the INSERT, and the F5 compute answered HTTP 500 for the whole period (verified live by four reports independently). The build now derives the statutory exclusion basis from the document's own tax-code identity; the CHECK stands untouched; a MANUAL row's own reason is never overwritten. The code-family dispatch follows the code's identity (`{OS,OP,NA}→OUT_OF_SCOPE`, `{ZR,ZP,ME}→ZERO_RATED`, `{ES,ES33,ESN33,EP}→EXEMPT` — NA previously misread EXEMPT). The deadline derives from the **Singapore civil date** (`_tz.localdate(filed_at)` — the pre-P274 UTC `.date()` read the prior day for every filing between midnight and 08:00 SGT, marking unsubmitted rows OVERDUE on the filing day itself). The position read projects a MANUAL row's effective deadline from the return's own earlier-of arm (the additive `effective_deadline` member — the stored row stays immutable, the append-only trigger is never asked to UPDATE). The view's default return lookup excludes the FULL immutable family {FILED, AMENDED, EXPIRED}; the declaration's amounts enforce the NUMERIC(19,4) column contract (the typed `coverage_invalid_amount` refusal — the pre-P274 shape let `1e20` through to a DataError → 500). 21 backend rows RED first across three modules.
- **Wave B — the settlement cash arm's measured truth (R1-HIGH-02 / FIN-01 / R8-AUD-H06):** `linked_sum` and `reconciled_cash` are liability-SIGNED (a REFUND allocation nets against PAYMENTs on a positive liability — the pre-P274 shape summed every allocation positively: a 72.00 liability with PAYMENT allocations 30+20 and a REFUND 20 linked read reconciled 70.00 instead of 30.00). The journal arm no longer credits the full allocation on the operator's assertion — it MEASURES the entry's posted, unreversed, base-currency bank/cash GL lines matching the allocation's direction and caps recognition at `min(allocation, eligible cash)` (a non-cash journal is an attestation, never reconciled cash). Three link-time typed guards join `link_cash_evidence` (`cash_evidence_currency_mismatch` on the bank arm, `cash_evidence_journal_no_cash_leg`, `cash_evidence_journal_reversed`) — the read-side measurement stays as the defense-in-depth over the pre-P274 population. 10 backend rows RED first.
- **Wave C — the MFA login gate fails CLOSED (R2-LSG26-M02 / R5-R16-M04 / R6-LSG27-M02 / R8-AUD-M03):** a password-verified login whose confirmed device vanishes between the gate's read and the verify (a concurrent deactivation racing the login) now answers the typed `mfa_state_changed` refusal — the pre-P274 `return` completed the login single-factor. 4 rows RED first.
- **Wave D — the dashboard's honest health (R1-MED-05 / R5-R16-H02 / R1-UI-02):** the three revenue aggregations (MTD/YTD/threshold) sum the BASE-currency pair (`base_total_amount − base_total_gst`) — a multi-currency period no longer sums mixed document currencies under an SGD label. An OVERDUE unfiled return raises the HIGH alert (the pre-P274 `days_remaining > 0` bound hid the penalty-bearing state entirely); a FILED/AMENDED prescribed-period return suppresses the approaching arm. The web schema carries `UNAVAILABLE` + `dashboard_state`/`gst_threshold_basis`/`degraded_reason` (the backend payload's own keys since P263, unparseable before) and the `compliance_alerts.id` is the backend's own `overdue_{org}` shape (never `.uuid()`); the client renders the degraded banner with a retry — never zero-shaped figures. 6 backend rows + the web rows RED first.
- **Wave E — the migration tooling's fail-closed fences (R1-CRIT-01 / R1-HIGH-03 / R8-AUD-M02 / R2-LSG26-M04):** the p243 extractor's END fence was the comment header's OWN closing border — the extracted span carried 60 lines of comments and ZERO executable DDL (a genuine v1.2.81 upgrade executed nothing and aborted at the rider gate; the extraction now fences at the DDL's own trailing separator and the pinned test asserts the DDL is present). The p244/p251 rungs stamp THEIR OWN versions fatally (the pre-P274 shape omitted `--rung-version` — the stamper pinned the TIP 1.2.89, a FALSE stamp — and treated a failed stamp as a printed warning). `_ordered_history_gate` fails CLOSED (only the relation-does-not-exist fresh-boot shape proceeds). The p244 a3 gate accepts the FRESH-BOOT ledger posture as a distinct, truthful apply path (a plain `psql -f` load of the live file IS its own application — this very environment's both-DBs-fresh-boot state was the proof fixture), and the z-mirror runner's provenance rewrite (`fresh-boot` → `manual`) is DELETED — the ledger keeps the truthful label of how the schema was provisioned.
- **Wave G — schema rung v1.2.90 (R1-DB-01 / R2-M01 / R5-R16-M03 / R6-LSG27-M01 / R7-M01 / R8-AUD-M01):** `gst.enforce_allocation_append_only`'s fast path stripped `linked_at`/`linked_by` from the jsonb comparison and carried no predicate on them — a post-attachment rewrite of WHO attached the cash evidence and WHEN passed the trigger. The attribution tuple is now frozen once ANY `linked_*` FK is set (writable only WITH the first attachment); the census HOLDS 48/157 (trigger-only). `audit.append_event`'s default-org resolution gains `ORDER BY accepted_at DESC, created_at DESC` beside the service-level demotion. 5 direct-SQL rows RED first (the rung applied to both local databases live).
- **Wave H — the org membership determinism (R5-R16-M02):** a new Owner membership demotes the user's previous default in the same transaction (the live demo user held 11 `is_default: true` rows); the JWT's `default_org_id` claim reads the single default deterministically (the ordered `.first()`s).
- **The web honesty quartet (R1-UI-01 / MED-01 / LOW-02):** the coverage dialog's green all-clear is gated on the COMPLETE ledger (`missing_source_rows`/`extra_source_rows`/`stale_source_rows`/`activation.ledger_stale` — the four keys the GET has returned since P268–P270, now consumed) with the discrepancy banner first; the deadline-rule copy states the CURRENT rule. The settlement dialog renders `reconciled_cash`/`cash_shortfall` (both were dropped from the interface), the honest UNPAID copy (never "(DECLARED_SETTLED)"), and all three evidence link kinds. The InvoiceNow settings card gains the four AP onboarding inputs the P263 serializer always carried (the HTTPS-only URL, the write-only key/client pair, the numeric legalEntityId — client-side mirrors of the typed refusals). The 5 standing ESLint warnings cleared (0 errors / 0 warnings): the dashboard banner's non-JSX statement (which was also unrendered — the banner now actually renders), the two `no-location-assign-relative-destination` rows, and the two `react-hooks/incompatible-library` rows (documented disables).
- **The date-fragility find (this session's own, exposed by the fresh environment):** 30 settlement/dashboard fixtures computed `period_end = localdate() − 20 days` — when the Asia/Singapore civil date lands on a month's day 1 (this sandbox runs UTC; the civil date rolls past midnight), `period_end.replace(day=1) == period_end` and `chk_return_dates` refuses the row. The fixtures re-anchor on the previous month's LAST day (a valid statutory period end on any calendar day).
- **The standing gates:** pytest **4683 passed / 0 failed / 0 skipped** (the ZERO-SKIP suite; 4637 → 4683 — 46 new rows across 7 modules) · vitest **1366 passed (165 files)** (1361 → 1366 — the settings card's 5 AP rows) · tsc 0 · eslint **0 errors / 0 warnings** · ruff 0 (×3) · mypy 0/0 + the tests ratchet **holds at the 3428 pin** (this environment's fresh venv measured 3436 until the session's own `_tz` access was typed away — the ratchet is green at pin, no re-pin) · schema **v1.2.90** · census 48/157.

The corpus re-pin: the manifest (backend 4683 · badge 6135 · the P274 note · session_554) · the AGENTS/PAD count rows + the Total Passing row (6,135) · the version cells 3.100.7/2.181.0 · the README badge + standing-gate row + suite table + Database row (v1.2.90) · TESTING.md's tail count · the backend README's schema row · the poster's labels + prov lines + stat note + both plan links · the z-sandbox SKILL's target sentence + the dev-sandbox SKILL's head counts + vitest expect line · the docker runner's expect-lines (4683/1366/86) + the z-summary's P274 upstream row · DEPLOYMENT's §7 expected count + §13 operator row · the API guide's P274 Addendum · the backend Docker service script 2.34.0.

## [3.100.6] — 2026-12-20 — P273: the coverage declaration's UI-arm vocabulary honesty (the write seam's affordance close) — backend 4635 → 4637, badge 6084, schema HOLDS v1.2.89

- **The finding, this cycle's own audit of the write seam's UI arm, validated at source with a live scratch reproduction (a vitest module run live, all five arms green, captured then deleted):** the P272 form is honest but carries 1/3 of the POST's own documented vocabulary — the CoverageDialog's declaration form (the ONLY UI write path) hardcoded `supply_type: "STANDARD_RATED"`, `direction: "INWARD"`, `document_type: "INVOICE"`: the honest EXCLUSION (an OUT_OF_SCOPE supply with its reason), the EXEMPT/ZERO_RATED purchases, the CREDIT_NOTE/DEBIT_NOTE purchases, and the OUTWARD non-Peppol evidence (the POST's own documented second use case, named in the view's docstring) were UNDECLARABLE from the UI — while the dialog's own red gap callout instructed "Declare their evidence or **the honest exclusion** below", an instruction pointing at a form that could not declare an exclusion. The vitest module's own POSITION fixture carried an EXCLUDED row (OUT_OF_SCOPE with its reason) — the READ side rendering a status the WRITE path could never create. The date input also ignored the period the dialog already holds (no min/max bounds, the period unnamed in the hint), and the position read never disclosed the return's status (the operator learned the filed-period refusal only at submit).
- **The fix (Wave A, the additive read key):** `coverage_position`'s `return` block gains `status` — the return's own lifecycle status, the filed-period pre-disclosure (the declaration form gates on the immutable family FILED/AMENDED/EXPIRED the POST refuses with `coverage_period_filed` BEFORE the operator types). The typed refusal stays the backend's own guard — the disclosure is additive, never a bypass. 2 backend rows RED first (the open-return disclosure + the filed-return immutable-family row).
- **The fix (Wave B, the form's full vocabulary):** the declaration form gains the direction (INWARD/OUTWARD), document-type (INVOICE/CREDIT_NOTE/DEBIT_NOTE), and supply-type (STANDARD_RATED/ZERO_RATED/EXEMPT/OUT_OF_SCOPE) selects; the exclusion reason renders only for OUT_OF_SCOPE and the button gates on it (the P264/A06 invariant's client-side mirror); the GST input disables for non-standard supplies and the payload sends "0" (the A06 rule the `coverage_gst_not_allowed` refusal guards at the server); the date input carries `min`/`max` from the position's own return block with the hint naming the actual period; the counterparty falls back honestly (empty sends null — the P272 null-honesty arm's "Unknown counterparty"); and the filed-period gate replaces the form with the refusal's own vocabulary. The POST's own contract is UNCHANGED — every refusal family stands exactly as before. 8 web rows RED first (the exclusion declaration, the required-reason gate, the OUTWARD evidence, the document-type select, the period bounds, the GST-zero arm, the filed-period gate, the counterparty fallback).
- **The fix (Wave B's reachability arm, found live at the screenshot capture):** the P250 wiring rode the Settlement precedent's FILED-only gate — the returns table's Coverage action rendered ONLY on FILED rows, but the declaration POST refuses a filed period (`coverage_period_filed`), so the form (the P250-P273 write path itself) was unreachable for its primary use case: declaring the period's non-Peppol purchases + exclusions BEFORE filing. The action now rides its OWN condition — every non-tombstone row (`canFileGst && row.status !== "EXPIRED"`; the EXPIRED F7 record is not a coverage surface) — and the dialog's filed-gate (the additive status disclosure) renders the honest already-filed note on the immutable family while the form serves the open periods. The FILED-only placement never surfaced through five waves of coverage work because the vitest rows mocked the position directly (the dialog module) or used a FILED row (the wiring row's fixture) — the live screenshot capture was the first honest walk of the demo substrate's OPEN return. 2 web rows RED first (the COMPUTED row's Coverage action + the EXPIRED tombstone control).
- **The standing re-validations:** the Django 6.1 re-check ran live (django-celery-beat 2.9.0 still pins `Django<6.1` — REGISTERED, skipped per instruction); the audit reports 11–15 and the PR1/PR3 standing rows re-validated (nothing new admitted); the mobile-nav family live 86/86 (the canonical post-change full run — the **38th** consecutive no-Tailwind-v4-bug proof); the .env.example sweep zero-drift; the coverage family's own modules (P268–P272) unchanged and green; the manual-row deadline at early filing re-examined and left REGISTERED (the append-only trigger refuses the UPDATE — the two-way model owns the decision).

The corpus re-pin: the manifest (backend 4637 · badge 6084 · the P273 note · session_552) · the AGENTS/PAD count rows + the Total Passing row (6,084) · the version cells 3.100.6/2.180.0 · the README badge + standing-gate row + suite table + expected-output comment · TESTING.md's tail count · the hostinger rows · the poster's labels + prov lines + stat note + both plan links · the z-sandbox SKILL's target sentence + vitest expect line · the docker runner's expect-lines + the z-summary's P273 upstream row · DEPLOYMENT §13 (the affordance-close operator row) + §7's expected count (4637) + the vitest row (1361) · the API guide's P273 Addendum (ONE consumer-visible addition — the additive `return.status` member) · the backend Docker service script 2.33.0.

# Changelog
## [3.100.5] — 2026-12-20 — P272: the coverage declaration write seam's evidence honesty (the null-coercion arm + the web form's fabrication arm) — backend 4628 → 4635, badge 6072, schema HOLDS v1.2.89

- **The finding, this cycle's own audit of the write seam the read family feeds, validated at source with a live scratch reproduction (all six arms green, captured then deleted):** the P268–P271 read family made every coverage READ honest, but two writers still fabricated the statuses those reads report. (a) The BACKEND arm — `declare_document`'s `_bounded` family ran `str(payload.get(field))`, so a JSON `null` VALUE became the literal string `"None"` (truthy): `evidence_ref: null` stored "None" and the row read SUBMITTED (fabricated statutory evidence — the P263 doctrine's own vocabulary bypassed); `exclusion_reason: null` read EXCLUDED (a fabricated exclusion that also bypassed the P264/A06 OUT_OF_SCOPE reason requirement); `document_ref: null` keyed a row on the ref "None"; `counterparty_name: null` stored "None" in the counterparty column. (b) The WEB arm — the CoverageDialog's declaration form manufactured the synthetic `DECLARED-{ref}` evidence string (the row read SUBMITTED, the green all-clear fired over no statutory evidence, and the DECLARED status the read family built its vocabulary for was UNREACHABLE from the only UI write path) and hardcoded `document_date: today` with no date input (the P256 period-membership typed refusal made the form unusable for every past-period return — the dialog's own primary use case).
- **The fix (the write-seam evidence-honesty slice):** `_bounded`'s null handling — a JSON null takes the ABSENT key's semantics (stored NULL / the honest fallbacks / the typed requirement refusals: `coverage_document_ref_required` on a null ref, `coverage_exclusion_reason_required` on an OUT_OF_SCOPE null reason — the invariant restored); the OTHER `str(payload.get(...))` sites all landed in typed refusals already (audited — the direction/type/date/channel/supply_type vocabulary checks), so the damage was exactly the one function. The web form: the operator's OWN document date (a required input, the button gates on it) + the OPTIONAL IRAS submission reference (a declaration without a reference is the honest DECLARED status — the form sends no evidence when the field is empty); the fabricated string is RETIRED. 7 backend rows RED first (6/7 — the real-string control already held) + 3 web rows RED first (the honest declaration, the optional reference, the date-gated button; the r3 flow updated for the new required date input).
- **The standing re-validations:** the Django 6.1 re-check ran live (django-celery-beat 2.9.0 still pins `Django<6.1` — REGISTERED, skipped per instruction); the audit reports 11–15 and the PR1/PR3 standing rows re-validated (nothing new admitted); the mobile-nav family live 86/86 (the canonical post-change full run — the **37th** consecutive no-Tailwind-v4-bug proof); the .env.example sweep zero-drift; the read family's own modules (P268–P271) unchanged and green.

The corpus re-pin: the manifest (backend 4635 · badge 6072 · the P272 note · session_550) · the AGENTS/PAD count rows + the Total Passing row (6,072) · the version cells 3.100.5/2.179.0 · the README badge + standing-gate row + suite table + expected-output comment · TESTING.md's tail count · the hostinger rows · the poster's labels + prov lines + stat note + both plan links · the z-sandbox SKILL's target sentence + vitest expect line · the sandbox SKILL's P272 lessons (three) · the docker runner's expect-lines + the z-summary's P272 upstream row · DEPLOYMENT §13 (the write-seam operator row) + §7's expected count (4635) · the API guide's P272 Addendum (ONE consumer-visible correction) · the backend Docker service script 2.32.0.

# Changelog
## [3.100.4] — 2026-12-20 — P271: the coverage totals' status-vocabulary honesty (the DECLARED bucket — the totals-grain arm of the read family) — backend 4621 → 4628, badge 6062, schema HOLDS v1.2.89

- **The totals-grain gap, found by this cycle's audit of the P249→P270 read family and validated at source with a live scratch reproduction:** a covered document whose ledger row carries `submitted_at` WITHOUT `evidence_ref` reads `submission_status: "DECLARED"` (the P263 split: an operator's declaration of intent, never a statutory submission) — and fell into NO totals bucket: the five-key totals (submitted/pending/overdue/excluded/never_submitted) were born at P249 with the four-status vocabulary and the P263 split added the fifth status WITHOUT widening the aggregation. Measured: the DECLARED row read an ALL-ZERO totals dict while the rows array carried it; the web dialog's green all-clear ("Every covered document carries its submission evidence or an honest exclusion") was FALSE over it; a CLI consumer reading only totals could not see the row at all.
- **The fix (the read-side totals slice):** `coverage_position`'s totals gain the additive `declared` member (the elif arm beside the four); `_row_status` itself unchanged; `never_submitted` keeps the P249 r5 never-ATTEMPTED doctrine (PENDING + OVERDUE only — a declaration IS an attempt assertion, never the IRAS "never attempted" gap). The web CoverageDialog: the DECLARED badge joins the four (the grid widens to five), a styled status chip replaces the bare fallback render, and the gap callout fires over BOTH unevidenced populations (never-attempted AND declared-but-unevidenced — the honest split named in the callout).
- **The standing re-validations:** the Django 6.1 re-check ran live (django-celery-beat 2.9.0 still pins Django<6.1 — REGISTERED, skipped per instruction); the audit reports 11–15 and the PR1/PR3 standing rows re-validated (nothing new admitted); the mobile-nav family live 86/86 (the canonical full runner — the 36th consecutive no-Tailwind-v4-bug proof); the .env.example sweep zero-drift.
- **The environment lesson (this session's own):** the documented schema-only test-DB rebuild is the ONLY sound path — a DiscoverRunner-driven scratch setup ran Django's migrations partially, left the legacy 4-column django_content_type (the pre-2.2 name column), and the schema reload's CREATE TABLE IF NOT EXISTS no-opped over it (the race gate failed on the null-name insert); the drop + reload repair confirmed it.

The corpus re-pin: the manifest (backend 4628 · badge 6062 · the P271 note · session_548) · the AGENTS/PAD count rows + the Total Passing row (6,062) · the version cells 3.100.4/2.178.0 · the README badge + standing-gate row + suite table + expected-output comment · TESTING.md's tail count · the hostinger rows · the poster's labels + prov lines + stat note + both plan links · the z-sandbox SKILL's P271 lessons (three) · the docker runner's expect-lines + the z-summary's P271 upstream row · DEPLOYMENT §13 (the declared-totals operator row + the expected count) · the API guide's P271 Addendum · the backend Docker service script 2.31.0.

# Changelog

The sprint-notes landing surface (audit 2's M-06: "move sprint
notes to CHANGELOG links"). Each entry links the plan + the
session log; the claim→proof map lives in
`docs/CLAIMS_REGISTRY.md`; the counts live in
`scripts/status_manifest.json`.

## [3.100.3] — 2026-12-20 — P270: the coverage reads' content honesty (the stale read — the content arm of the read family) — backend 4613 → 4621, badge 6050, schema HOLDS v1.2.89

The plan: `docs/REMEDIATION_PLAN_2026-12-20_P270.md` — this cycle's own fresh audit finding (the coverage read family's content arm — the registered two-way model's read-side slice), validated at source with a live scratch reproduction before admission. NO schema rung (the wave is read/test/docs-side; the census HOLDS 48/157). ONE consumer-visible addition (the API guide's P270 Addendum records it).

- **Wave A — the stale read (the content arm):** after `build_coverage_ledger`, a source document's AMOUNTS edit read `missing=0 extra=0` while the row carried the stale net/gst; an ISSUE-DATE edit (still in the period basis) read the same silence with the stale `document_date` — the GET presented a false all-clear over drifted content, the exact gap the P269 registered-models baseline table named ("the reads now carry BOTH sides but only at the IDENTITY grain, never the content grain"). The NEW `count_stale_source_documents` audits the SAME content the build materialises — the comparison basis is the build's own `update_or_create` defaults recomputed from the source's CURRENT content (the identity triple + the stable content fields: document date, counterparty pair, supply type, net/gst, deadline); the attempt-dependent fields (channel, evidence) are never compared (the preserved-evidence doctrine); manual declarations are never stale (the preservation doctrine); rows whose source left the build's set are the extras read's rows (the P268 split holds). The GET gains the additive `stale_source_rows` key + the either-of-three `ledger_stale` activation. 8 rows RED first (the amounts/date/filing-basis/type edit arms + the manual/left-the-set/aligned controls + the GET wiring row).
- **The domain rules the RED phase itself surfaced:** the NUMBER-edit arm is STRUCTURALLY UNREACHABLE — the DB's own `trg_document_number_immutable` trigger freezes the legal number after approval (IRAS sequentiality: "the status machine, payment columns and void fields stay free — only the number is frozen"), and DRAFT documents (the only editable status) are never in `_COVERED_STATUSES`; the VOID transition requires `void_reason` (`chk_document_void`). The read's identity-triple comparison still holds the frozen number as defense in depth; the reachable drift is the amounts, the issue date, the return's filing-due basis, and the document type.
- **A P269-era corpus drift caught by the gates:** the p84 corpus-truth gate flagged README's pytest expected-output comment carrying the P269 session's PROJECTED 4612 (the measured count was 4613 — the correction batch missed this one line). Re-aimed to the measured 4621 with the P270 label.
- **The standing re-validation:** the mobile-nav family live **7/7** (the **35th** consecutive no-Tailwind-v4-bug proof, the canonical `test:e2e:full` runner with the per-run minted pair); the Django 6.1 re-check ran live (django-celery-beat 2.9.0's wheel METADATA still pins `Django<6.1` — REGISTERED, and skipped per the owner's instruction); the audit reports 11–15 re-validated with a targeted pass (nothing new admitted); the PR1/PR3 standing rows re-checked (the renderer set, the DDL fallback, the exact-match reconcile, the declare-race savepoint, the import identity, the removed claim — all hold); the .env.example sweep zero-drift; the mypy tests ratchet HOLDS at 3428/3428 (the new module lands typed clean).

The corpus re-pin: the manifest (backend 4621 · badge 6050 · the P270 note · session_546) · the AGENTS/PAD count rows + the Total Passing row (6,050) · the version cells 3.100.3/2.177.0 · the README badge + standing-gate row + suite table + expected-output comment · TESTING.md's tail count · the hostinger rows · the poster's labels + prov lines + stat note · the z-sandbox SKILL's P270 lessons (three) · the docker runner's expect-lines + the z-summary's P270 upstream row · DEPLOYMENT §13 (the coverage-read content operator row) · the API guide's P270 Addendum · the backend Docker service script 2.30.0.

## [3.100.2] — 2026-12-20 — P269: the coverage missing read's identity honesty + the registered-models baseline (the identity arm of the read family, and the next wave's intake) — backend 4608 → 4613, badge 6042, schema HOLDS v1.2.89

The plan: `docs/REMEDIATION_PLAN_2026-12-20_P269.md` — this cycle's own fresh audit finding (the coverage read family's identity arm) + the owner-mandated baseline mapping of the four code-side REGISTERED rows, each validated at source before admission. NO schema rung (the wave is read/test/docs-side; the census HOLDS 48/157). ONE consumer-visible correction (the API guide's P269 Addendum records it).

- **Wave A — the missing read's identity alignment:** the coverage ledger row's identity is the build's OWN (direction, ledger_type, ref) triple (`uq_invoicenow_coverage_document`), and the DB enforces source-document uniqueness only per `(org, document_type, document_number)` — two documents of DIFFERENT types legitimately share a number. But the missing read `count_unmaterialised_source_documents` tested membership on the BARE ref: a built invoice's ref satisfied a missing credit note's membership (the cross-type arm) and an OUTWARD manual declaration's ref satisfied a missing INWARD purchase (the cross-direction arm) — both read FALSE-CLEAN. The read now audits the SAME identity triple the build materialises. 4 rows RED first (the two collision arms, the same-triple manual control, the aligned control). The same-triple manual arm stays legitimate coverage (the preservation doctrine).
- **The corpus tail drift (found the same session):** the AGENTS.md copy's `Total Passing` row carried the P255-era 5,863 for ELEVEN waves — the p159 gate pinned its sibling rows but never the total. The NEW p159 gate row (the wave’s fifth backend row) pins the total to the manifest's badge_total in BOTH copies; the row re-aimed.
- **The warnings-ratchet determinism (found the same session):** the P268 tree measured 196 during session 542 and 198 during session 544 — the same commit, different GC schedule; the delta was exactly the psycopg connection-GC `ResourceWarning` family. The ratchet's census gains the narrow filter (the psycopg destructor message class only — every other ResourceWarning and the whole naive-datetime family stay counted); the measurement is deterministic now (196/196 × 3 consecutive runs) and the pin HOLDS at 196.
- **Wave B — the registered-models baseline (the owner's mandate, no invention):** the four code-side REGISTERED rows mapped at source in the plan's §1 — the full two-way reconciliation model (no checksum/version columns; the build update_or_creates per document; content-drift rows invisible to both reads), the per-org applicability/cohort model (the IGDS applicability block is serializer-level only; no cohort entity), the adjustment-posting workflow (the De Minimis adjustment is a computed proposal with no posting seam), the retention/cascade design (no retention policy on any ledger family; manual rows append-only by trigger only). The next remediation wave's intake reads the table, never re-derives.
- **The standing re-validation:** the mobile-nav family live 7/7 (the **34th** consecutive no-Tailwind-v4-bug proof, the canonical `test:e2e:full` runner); the Django 6.1 re-check ran live (django-celery-beat 2.9.0's wheel METADATA still pins `Django<6.1` — REGISTERED, and skipped per the owner's instruction); the audit reports 11–15 re-validated with a targeted pass; the .env.example sweep zero-drift.

The corpus re-pin: the manifest (backend 4613 · badge 6042 · the P269 note · session_544) · the AGENTS/PAD `Total Passing` row (the new p159 pin) · the version cells 3.100.2/2.176.0 · the README badge + standing-gate row + expected-count line · TESTING.md's tail count · the hostinger rows (4612+1=4613) · the poster's labels + prov lines + stat note · the z-sandbox SKILL's P269 lessons (three) · the docker runner's expect-lines + the z-summary's P269 upstream row · DEPLOYMENT §13 (the coverage-read identity operator row) · the API guide's P269 Addendum · the backend Docker service script 2.29.0.

Certification: backend **4613/4613** (4608 + 5, ZERO-SKIP, the bare-`pytest` scope) · vitest **1343/1343** · e2e **86/86** · tsc/eslint 0 · mypy 0/0 + 3428/3428 · ruff ×3 0 · `warnings-ratchet` 196/196 · badge **6042** · schema HOLDS **v1.2.89** · census HOLDS **48/157**.

## [3.100.1] — 2026-12-20 — P268: the coverage staleness read's basis and its two-way honesty (the N-08 read-side twin, and M03's extras) — backend 4599 → 4608, badge 6037, schema HOLDS v1.2.89

The plan: `docs/REMEDIATION_PLAN_2026-12-20_P268.md` — this cycle's own fresh audit finding (the coverage read family), each row re-validated at source before admission. NO schema rung (the wave is read/test/docs-side; the census HOLDS 48/157). ONE consumer-visible ADDITIVE change (the API guide's P268 Addendum records it).

- **Wave A — the staleness read's basis alignment (the N-08 read-side twin):** the P265 fix moved `build_coverage_ledger` to the computation's own tax-point basis, but the READ twin `count_unmaterialised_source_documents` (the GET's `missing_source_rows` + the `ledger_stale` activation) still filtered `issue_date` alone — a freshly-built, perfectly-reconciled ledger read FALSE-STALE (the moved-out arm) and a moved-in document with its row missing read FALSE-CLEAN. The read now audits the SAME set the build materialises (the period_basis Q idiom verbatim). 4 rows RED first (the moved-out arm, the moved-in arm, the tax-point-NULL control, the aligned control).
- **Wave B — the two-way staleness read (audit report 12's LSG23-M03, the read-side slice of the registered two-way reconciliation):** the one-sided `missing_source_rows` never saw the OVER-COMPLETE side — rows whose source document was DELETED (the SET NULL FK), VOIDED out of `_COVERED_STATUSES`, or tax-point-moved out of the basis; the build `update_or_create`s and NEVER deletes, so they lingered invisible. The NEW `count_extra_source_documents` + the GET's additive `extra_source_rows` key + `ledger_stale` on EITHER side; `is_manual` declarations never extras (the preservation doctrine); NO build change, NO deletion policy (the full model stays REGISTERED). 5 rows RED first (the deleted/voided/basis-moved orphans, the manual control, the aligned control).
- **The standing re-validation:** the Django 6.1 re-check ran live again (django-celery-beat 2.9.0 still pins `Django<6.1` — REGISTERED); the audit reports 11–15 re-validated with a targeted pass; the mobile-nav family live 7/7 (the **33rd** consecutive no-Tailwind-v4-bug proof); the .env.example sweep zero-drift.

The corpus re-pin: the manifest (backend 4608 · badge 6037 · the P268 note) · CHANGELOG 3.100.1 · the PAD + README standing-gate rows · CLAUDE 2.175.0 · the version cells · the poster's labels + prov lines · the z-sandbox SKILL's P268 lessons (three: the read/write filter pair, the one-sided completeness contract, the __dirname depth check) · the docker runner's expect-lines + the z-summary's P268 upstream row · DEPLOYMENT §13 (the coverage-read operator row) · the API guide's P268 Addendum + the coverage section's P268 paragraph · the backend Docker service script 2.28.0.

Certification: backend **4608/4608** (4599 + 9, ZERO-SKIP, the bare-`pytest` scope) · vitest **1343/1343** · e2e **86/86** · tsc/eslint 0 · mypy 0/0 + 3428/3428 · ruff ×3 0 · `warnings-ratchet` 196/196 (re-pinned DOWN from 198 — the measured shrink, the shrink-only doctrine) · badge **6037** · schema HOLDS **v1.2.89** · census HOLDS **48/157**.

## [3.100.0] — 2026-12-20 — P267: the filing-seam window and the corpus-claim honesty (the F7 five-year gate at submission, and the claimed-version drift) — backend 4591 → 4599, badge 6028, schema HOLDS v1.2.89

The plan: `docs/REMEDIATION_PLAN_2026-12-20_P267.md` — the P266 standing register's last technical row + this cycle's own fresh audit finding, each re-validated at source before admission. NO schema rung (both waves code/test/docs-side; the census HOLDS 48/157). ONE consumer-visible contract change (the API guide's P267 Addendum records it).

- **The F7 filing-seam window gate (Wave A — audit report 11's GST-04, "check both limits at submission"):** the five-year correction window (`_f7_correction_window_close`, the P257 calendar-anniversary rule) gated BOTH creation seams (`amend_return`, `request_f7`) but never the FILE seam — an F7 requested inside the window could sit COMPUTED while the fifth anniversary passed, and the filing was accepted. `file_return` now refuses the typed 400 `f7_correction_window_expired` (the boundary day accepts — the inclusive-boundary doctrine; F7-ONLY by construction: an ordinary late F5 keeps its filed_late family; the 14-day extension seam moves only the request's own lifetime, never this horizon). 7 rows RED first (the audits' exact scenario, the boundary day, the day-after, the leap-day normalisation, the F5 control, the extension-independence, the expired-request inverse control). The register row's exception-policy half stays REGISTERED (no documented-IRAS-exception seam is invented).
- **The corpus-claim honesty (Wave B — this cycle's own audit finding):** the P266 corpus re-pin claimed "CLAUDE 2.174.0" in three prose surfaces while the commit itself bumped the file to 2.173.0 — the claimed-vs-file drift class no gate caught. The three surfaces corrected to the measured value + the NEW p233 family gate row (g6: the CHANGELOG head's CLAUDE-version claim, when present, must equal the file's Version cell). CLAUDE's own header keeps its N-3 doctrine (the gate pins only the CLAIM).
- **The standing re-validation:** the audit reports 11–15 re-validated end-to-end at `a1845347` (every key remediation surface confirmed at source); the Django 6.1 re-check ran live again (django-celery-beat 2.9.0 still pins `Django<6.1` — REGISTERED); the mobile-nav family live 7/7 (the **32nd** consecutive no-Tailwind-v4-bug proof); the .env.example sweep zero-drift.

The corpus re-pin: the manifest (backend 4599 · badge 6028 · the P267 note) · CHANGELOG 3.100.0 · the PAD + README standing-gate rows · CLAUDE 2.174.0 (the file bumps this wave — the claim becomes true) · the version cells · the poster's labels + prov lines · the z-sandbox SKILL's P267 lessons (three: the sequential-ratchet rule, the setsid doctrine, the claim-vs-file verification) · the docker runner's expect-lines + the z-summary's P267 upstream row · DEPLOYMENT §13 (the F7 filing-seam operator row) · the API guide's P267 Addendum + the F7 window section's third-seam note · the backend Docker service script 2.27.0.

Certification: backend **4599/4599** (4591 + 8, ZERO-SKIP, the bare-`pytest` scope) · vitest **1343/1343** · e2e **86/86** · tsc/eslint 0 · mypy 0/0 + 3428/3428 (the tests pin re-pinned DOWN from 3430 — the shrink-only doctrine, the measured value) · ruff ×3 0 · `warnings-ratchet` 198/198 · badge **6028** · schema HOLDS **v1.2.89** · census HOLDS **48/157**.

## [3.99.99] — 2026-12-20 — P266: the test-hygiene closure (the fixture clock, the warnings ratchet, the p198 settle, and the boot census) — backend 4582 → 4591, badge 6020, schema HOLDS v1.2.89

The plan: `docs/REMEDIATION_PLAN_2026-12-20_P266.md` — the P265 register's actionable rows, each re-validated at source before admission. NO schema rung (all four waves are code/test-side; the census HOLDS 48/157). NO API contract change (the guide's P266 Addendum records the operator-side shape).

- **The fixture-clock sweep (Wave A):** the naive-datetime fixture family — 80% of the suite's warnings (849 RuntimeWarnings in the census family set: 253 bare `date.today()`/`datetime.now()` sites across 82 files) — swept to the aware idioms (`timezone.now()`/`localdate()`, the same clock production runs); the P109 no-bare-clock doctrine EXTENDED to the tests tree (the new gate row in `tests/invariants/test_no_naive_today.py` with the intentional-naive exceptions enumerated — the naive-payload refusal rows stay naive BY DESIGN).
- **The warnings shrink-only ratchet (Wave B):** NEW `scripts/warnings_ratchet.py` + `scripts/.warnings_baseline` (pinned 198, the post-sweep honest count — never the pre-sweep 1056) + the `make warnings-ratchet` gate — the R15/F1 fallback lane built (the Django-removal family ships as pytest errors; third-party families counted, never-growing).
- **The p198 deterministic settle (Wave C):** the registered P265 residual CLOSED — the five pagination rows run on the deterministic wait (the triple conjunction: the target fetch landed + nothing in flight + the DOM shows the settled summary) inside act scopes, with the pass-through `configure({ asyncWrapper: (cb) => cb() })` (the true root: userEvent's pointer chain rides RTL's default asyncWrapper which clears the act flag) — the 25-strong stderr family ELIMINATED, the whole vitest tree warning-clean at 1343/1343.
- **The E112 object-set boot proof (Wave D):** NEW `ledgersg.E112` check (the census drift gate, WARNING-level per the registered design) — E101 proves the schemas exist, E111 the rung version; E112 now proves the OBJECT SET (the tables/policies count vs the tree's census, the P213 filter convention, the E096 unreachable-silent precedent). 8 rows RED against the missing check first; the live boot answers silent on the aligned database.
- **The Django 6.1 re-check:** ran live again — django-celery-beat 2.9.0 (the latest, wheel METADATA inspected) still pins `Django<6.1`; the upgrade stays REGISTERED with the pre-documented warning-family move.

The corpus re-pin: the manifest (backend 4591 · badge 6020 · the P266 note) · CHANGELOG 3.99.99 · the PAD + README standing-gate rows · CLAUDE 2.173.0 · the version cells · the poster's six labels · the z-sandbox SKILL's P266 lessons (six: the assertion-literal doctrine, the AST-aware import insertion, the module-level alias scoping, the userEvent asyncWrapper root cause, the Makefile tab, the P213 census filter) · the docker runner's expect-lines + the z-summary's P266 upstream row · DEPLOYMENT §13 (the E112 gate + the warnings-ratchet operator row) · the API guide's P266 Addendum · the backend Docker service script 2.26.0.

Certification: backend **4591/4591** (4582 + 9, ZERO-SKIP, the bare-`pytest` scope) · vitest **1343/1343** (act()-warning-clean) · e2e **86/86** · tsc/eslint 0 · mypy 0/0 + 3430 · ruff ×3 0 · `warnings-ratchet` 198/198 · badge **6020** · schema HOLDS **v1.2.89** · census HOLDS **48/157**.

## [3.99.98] — 2026-12-20 — P265: the standing-register closure (the framework alignment, the tax-point basis, the linkage guard, and the runner honesty) — backend 4573 → 4582, badge 6011, schema v1.2.89

The standing registers of P263/P264, every row re-validated at source
against the post-P264 tree before admission
(`docs/REMEDIATION_PLAN_2026-12-20_P265.md` — the plan's own §0
ledger); the five audit reports 11-15 re-validated end-to-end by an
independent pass (all FIXED findings confirmed in code; the pass's two
residuals — the p245 fail-open stamp and the docker/README + README
IGDS doc rows — are this wave's Waves D + F).

**Wave A — the framework alignment:** the Django 6.0.11 → 6.1.4 bump
was attempted and is **BLOCKED UPSTREAM** (django-celery-beat 2.9.0 —
the latest release — pins `Django<6.1`; the pin set must stay
solvable for fresh installs; the block documented in pyproject +
pytest.ini, with the 6.1 warning-family move pre-documented for the
wave that re-opens it: Django 6.1 removed `RemovedInDjango61Warning`
— verified against the wheel's own source). The stubs align to the
runtime instead: **django-stubs 5.2.9 → 6.0.9** (the 6.0 line), seven
stubs-induced typing errors fixed at the source (the get_or_create
defaults narrowing, the alert_level str, the id__in list, the
TypedDict rows, the django_celery_beat.models override), the tests
ratchet SHRINKS 3432 → **3430**.

**Wave B — the coverage period-basis alignment (N-08, the register's
tax-point row):** `build_coverage_ledger` filters the period's
documents on the return's OWN `COALESCE(tax_point_date,
document_date)` basis (the F5 boxes' own gate —
calculation_service.py:335; the staleness gate's own period_basis
idiom) — a document whose payment moved its tax point INTO the period
now appears in the ledger (was missing: understated coverage) and a
document issued in-period whose tax point sits outside no longer does
(was overcounting). 4 TDD rows.

**Wave C — the v1.2.89 rung (the allocation linkage re-pointing
guard, R14 M04's residual):** the P245 carve-out narrows to
ATTACH-ONCE — each `linked_*` column may fill from NULL exactly once
(the fresh cash-evidence attachment) or hold still; a re-point (value
→ a different value) and an unlink (value → NULL) refuse at the DB
(the twin of the service seam's `cash_evidence_already_linked`
refusal; the correction row is the sole remedy). TRIGGER-BODY-ONLY —
the census HOLDS 48/157; NEW `scripts/apply_p265_rung.py` (the
apply_p264 pattern, proven live + idempotent on both databases). 4
TDD rows.

**Wave D — the migration-runner p245 closure (R15 DB-02's residual,
caught by the independent re-validation pass):**
`apply_p245_rung.py`'s stamp failure becomes FATAL (never
warning-then-done) and the stamp names the RUNG's own version
(`--rung-version 1.2.84` — the F2 doctrine). 1 TDD row.

**Wave E — the vitest act() hygiene (the register's standing row):**
`IS_REACT_ACT_ENVIRONMENT = true` lands in the setup file (the React
19 + RTL 16 + vitest 4 contract) and the genuine not-wrapped /
suspended classes are eliminated across 7 test files (the awaited
userEvent submit, the act-wrapped provider calls, the act-wrapped
fireEvent/focus sites). The p198 asyncWrapper residual (RTL's
waitFor flag-clearing × the react-query resolution) is REGISTERED —
never papered over.

**Wave F — the doc-truth residuals (R11 DOC-01's missed pair):** the
docker/README stale v1.2.58/42/141 rows re-pinned to the live
v1.2.89/48/157 pair; the README Boxes 18-21 IGDS wording aligned to
the guide's gated behavior.

The corpus re-pin: the manifest (backend 4582 · badge 6011 · the
tests ratchet 3430) · CHANGELOG 3.99.98 · the PAD + README
standing-gate rows · CLAUDE 2.172.0 · the schema-version in-step
family at v1.2.89 · the docker runner's expect-lines + the z-summary
row · the poster labels · the API guide's P265 Addendum · the
sandbox SKILL's rebuild lessons.

## [3.99.97] — 2026-12-19 — P264: the PR1 + PR-2/PR3 validated merge (the production hardening, the declaration semantics, the reconciliation exactness, the bank import identity) — backend 4534 → 4573, badge 6002, schema v1.2.88

The three independent PR documents
(`docs/independent_PR1_to_merge_after_careful_validation_against_current_codebase.md`
· `docs/PR-2.md` ·
`docs/independent_PR3_to_merge_after_careful_validation_against_current_codebase.md`)
read in full and **every finding re-validated at source in this
sandbox against the post-P263 tree** before admission (the plan's own
§0 validation ledger: `docs/REMEDIATION_PLAN_2026-12-19_P264.md`) —
the PRs' own patches audited the same way they audited each other:
the findings P263 already fixed better are marked so, the patches
that would be worse than the current code are superseded (PR-1's
rate-inference FIX-4, PR-2's FIX-8 deadline re-arm), and PR-2's four
corrections of PR-1 (the dead OUT_OF_SCOPE branch, the unsafe
source_document_id discriminator, the COALESCE'd index namespaces,
the E097/E098 id collisions) are honoured. The dev/demo-posture
family stays IGNORED per the owner's standing instruction.

**Wave A — the production hardening (F-1 + F-2):** the Browsable
API's HTML surface leaves the production profile (the copy-on-write
`REST_FRAMEWORK` rebind — development keeps it); the DB backend's
runtime `CREATE SCHEMA` ×7 + `GRANT USAGE … TO PUBLIC` fallback is
DELETED (its premise was never a real PostgreSQL failure mode — a
search_path naming absent schemas is silently ignored at connect;
what the blanket except actually swallowed was credential/network
failures, misreported and retried with DDL that widened usage to
PUBLIC), replaced by the fail-closed **ledgersg.E101**
schema-presence boot check (the E095–E100 convention's next id —
PR-2's proposed E097/E098 were both taken).

**Wave B — the declaration semantics (A03 + A06/N-03 + N-02 + N-07
+ A02):** the duplicate-declaration race answers the SAME typed
`coverage_duplicate_document` the pre-check answers (the savepoint +
the constraint-name dispatch — a genuine two-thread race test pins
it); the bounded fields refuse typed at the column limits
(50/200/20/100 — the DataError-500 class closed); the schema's own
promised invariants land (an exclusion requires its reason; only a
standard-rated supply carries GST; net and GST carry the same sign
— a credit note legitimately negatives both); a naive `submitted_at`
refuses typed (USE_TZ); the supply classification reads the LINE's
own rate snapshot over the code's current rate; the channel identity
comes from ANY Peppol attempt (a FAILED send keeps channel PEPPOL
with evidence null — statutory evidence still rides DELIVERED-only).

**Wave C — the reconciliation exactness (A08, the Blocker):**
`reconcile()` requires the EXACT amount — the S$1.00 tolerance
auto-cleared unexplained variances with no adjustment journal,
leaving the bank ledger and the statement permanently differing by
the residual. `suggest_matches()` keeps its tolerance (the candidate
surface); the adjustment-posting workflow is REGISTERED (it needs a
CA-signed account code — PR-2's own disclosure).

**Wave D + E — the v1.2.88 rung (A09/N-04 + A04/A07/N-10):** the
bank import identity becomes `external_id > reference > description`
(two namespaces, never COALESCE'd) backed by TWO partial unique
indexes (`uq_bank_txn_external_identity` +
`uq_bank_txn_reference_identity`, org_id included — the rung's
pre-flight queries ran clean on both dev DBs); the IntegrityError
branch reports the race loser in `duplicates[]`. The coverage
ledger gains the EXPLICIT `is_manual` provenance column (never
inferred from `source_document_id` — that FK is ON DELETE SET NULL):
`declare_document` stamps it, the build SKIPS manual rows entirely
(the pre-P264 shape overwrote every field but evidence_ref on each F5
recompute), and the `coverage_guard_manual_evidence` trigger makes a
manual row's UPDATE/DELETE refuse at the DB (the
enforce_allocation_append_only idiom — the append-only doctrine the
table comment always claimed). `scripts/apply_p264_rung.py` ships
the held-volume transition (the apply_p258 pattern: pre-flights,
one-transaction DDL, postcondition probes, the rung-versioned
stamp, idempotent re-run — proven live on both databases).

**Wave F + G — the hygiene + the dependency alignment:** the
pytest.ini dead `filterwarnings` key resolved (`-p no:warnings`
dropped; warnings visible; the Django-6.1 removal signals are
ERRORS now — the symbol verified in the installed Django); the
schema's stale P249-era table comment re-pinned (the census
hand-written `46 → 47/151` + the superseded deadline wording); the
absolute-security-claims gate lands (the "100% secure" wording
banned from the tracked claim surfaces — the tree-side half of
PR-2's FIX-14; the GitHub description itself is the owner's action
item); `eslint-config-next` aligns to the resolved Next 16.4.6
(the two react-hooks v6 set-state-in-effect findings fixed with the
React-documented render-time adjustment — no guardrail weakened).
**REGISTERED:** the Django 6.0.11 → 6.1.4 upgrade (its own wave —
PR-2/PR-3's converged recommendation), the reconciliation
adjustment-posting workflow, the retention/cascade conflict, N-08
(the tax-point period membership), the warnings shrink-only error
ratchet for third-party deprecations. Plan:
`docs/REMEDIATION_PLAN_2026-12-19_P264.md` · session log:
`docs/session_534.md`.

## [3.99.96] — 2026-12-19 — P263: the audit-reports-11–15 remediation (the settlement-view truth, the coverage semantics, the migration provenance) — backend 4489 → 4534, badge 5963

The five NEW independent audit reports
(`docs/Independent_Code_Review_Audit_Report_2026-12-19_{11,12,13,14,15}.md`)
read in full and **every code-level finding re-validated at source in
this sandbox** before admission (the plan's own §0 validation ledger:
`docs/REMEDIATION_PLAN_2026-12-19_P263.md`). The dev/demo-posture
family stays IGNORED per the owner's standing instruction (the
z_sandbox demo env's intentional settings). Plan:
`docs/REMEDIATION_PLAN_2026-12-19_P263.md` · session log:
`docs/session_532.md`.

**Wave A — the settlement cash truth, end to end (AUDIT-H01 +
FIN-01/GST-01(r15)/AUDIT-M01):** `GSTReturnSettlementView.get`
serialized an explicit dict that DROPPED the six P245/P256
cash-reconciliation fields (`cash_state`/`linked_sum`/
`unlinked_amount`/`unmatched_cash`/`cash_shortfall`/`reconciled_cash`)
and every per-row `linked_*` evidence id — the service computed
them, the web `SettlementDialog` rendered them, HTTP never carried
them (the service-only tests + the mocked frontend tests both missed
the gap). The cash arithmetic compared the RAW SIGNED bank amount
with the positive allocation — an ordinary −100 bank debit on a
S$100 payable produced reconciled −100, shortfall 200, so the
P263 admission gate verifies direction (a PAYMENT expects a debit; a
REFUND expects a credit), void state and bank-side currency BEFORE
any amount reaches the reconciliation (wrong-direction/voided/
mismatched evidence contributes zero, never negative), caps by
allocation, surfaces the excess as unmatched, skips reversed journal
entries and kills the N+1 (`select_related`). The race fallback's
`IntegrityError` handler got its savepoint (the 25P02
aborted-transaction class). The P245/P256 fixtures'
`payment_type="RECEIVED"` payments linked to PAYMENT-to-IRAS
allocations were the wrong-direction shape the audits flagged —
updated to the honest MADE.

**Wave B — the InvoiceNow coverage semantics (GST-01/GST-02/GST-03/
API-01 + AUDIT-M03/H03 + the PERF-01 read path):** `_supply_type`
now dispatches on the tax code's OWN identity (ZR/ZP/ME at zero rate
→ ZERO_RATED; the ES family → EXEMPT; OS/OP → OUT_OF_SCOPE; the
strongest reportable component wins mixed documents) — the P257 shape
labelled every pure ZR export EXEMPT (the reports' live exhibit
INV-00002). The statutory deadline pair: pre-filing the deadline is
the FILING DUE date (a customer payment term is not an arm of the
IRAS rule), and `file_return` re-materialises the ledger in the
filing's own transaction (an early filing collapses the stored
deadlines to min(filed_at, filing_due_date)). A timestamp without
evidence reads DECLARED (never SUBMITTED — evidence only). The
malformed `?return_id=` answers the typed 400 (never the ORM 500);
an unknown return the 404 family; the channel vocabulary aligns to
the DB CHECK (OTHER refuses typed, never dies at INSERT); the AP
onboarding fields (url/key/legalEntityId — write-only, HTTPS-only,
numeric LEI) are real writes (the PATCH no-op closes; the key stays
sealed at rest). The builder's read path drops its N+1 family
(prefetched lines+codes, period-scoped transmissions, batched
existing-row reads). The stale SQL deadline comments corrected
(comment-only, the P252 docs-only precedent — no rung bump).

**Waves C/D/E — the parity/hygiene family (MFA-01/AUDIT-M02/
L03-H02/M06(r12)):** the step-up arm shares the login arm's
`_replay_refused` decision (the one clock/replay policy both arms
promised) + a second consecutive future jump re-stamps the newly
skipped window; the refresh fence's non-ATOMIC else-branch runs its
SessionRevoke read INSIDE the atomic block (the transaction-local
GUC died at the block's exit — the fence silently opened outside
ATOMIC requests); `GET /organisations/` filters `is_active` by
default (the `?include_inactive=true` contract keeps the audit
trail reachable); the dashboard's fail-open shape became an explicit
degraded state (`dashboard_state: "degraded"`, `gst_threshold_status:
"UNAVAILABLE"` — a failed compute is NEVER a SAFE zero) + the
threshold metric is labelled the non-statutory rolling-sales trend
it is.

**Wave F — the migration-runner provenance (DB-01/DB-02/C02/M06):**
the p243 census is era-aware (45/150 after the riders on a genuine
v1.2.81 baseline, 48/157 on an already-current tree — the
unconditional pin aborted every real .81 upgrade); the stamper
stamps the RUNG the apply script names (`--rung-version`), never the
schema file's tip; the p249 parity probe resolves the routine by
catalog join (the truncated-signature cast raised 42883 on every
fresh DB) and a failed probe/stamp is FATAL; the p253 psql chain
falls back to `shutil.which` and STOPS on the first failure; the NEW
`scripts/apply_p258_rung.py` ships the missing held-volume
transition (the three org-composite evidence FKs: parent uniques →
orphan pre-check → the swap → the 3/0 postcondition → the rung
stamp; idempotent re-run safe).

**The gates after:** backend **4534/4534** (+45 rows: the
settlement-view HTTP 4 + the cash-direction 8 + the coverage
semantics 12 + the AP onboarding 7 + the parity fixes 8 + the
migration runner 6) · vitest 1343 · e2e 86 · tsc/eslint clean · mypy
0/0 + 3431/3431 (tests) · ruff clean (all three gates) · badge
**5963** · schema HOLDS v1.2.87 (comment-only edit; the ledger stamp
re-armed to the live file hash) · census HOLDS 48/157. The live
probe this session: the mobile-nav drawer's computed
`transition-property: transform, translate, visibility` (the
Tailwind v4 slide-in fix intact — 7 fresh screenshots under
`docs/screenshots/p263_*.png`). IGNORED: the dev/demo-posture
family. REGISTERED for P264+: the NEXT mirror refresh (standing),
the statutory taxable-turnover monitor, the per-org InvoiceNow
applicability/cohort model, the two-way coverage reconciliation,
the append-only trigger re-pointing guard, the vitest act() warnings.

## [3.99.95] — 2026-12-19 — P262: the per-org isolation made real (the reminder sweep) — backend 4487 → 4489

The session-528 full-suite flake's mechanism, read at source (the
plan: `docs/REMEDIATION_PLAN_2026-12-19_P262.md`; the upstream pull
was the owner's push of the session-528 log — docs-only, no new
audits).

**The bug:** the filing-reminder sweep iterated orgs in
`core.list_organisation_ids(FALSE)`'s order — a `SETOF uuid` SQL
function with NO ORDER BY (heap-scan order, non-deterministic in a
`--reuse-db` full-suite DB with hundreds of org rows) — and on a
delivery failure the per-claim `except` block **re-raised**, killing
the whole sweep mid-loop. When the scan order put org B before org A,
org B's simulated SMTP failure aborted the sweep **before org A was
ever swept** — org A's `sent_at` evidence never landed, and the P186
module's own "the per-org isolation the audit asked for" was only
ever order-luck. The P186 plan's decision (3) intended the sweep to
keep iterating orgs with the failure counted; the shipped `raise`
delivered abort-without-completion.

**The fix (TDD, RED 3/11 → GREEN 14/14 — 2 new rows + the 1 updated row):** the raise is dropped —
the failure is counted + logged (`logger.exception` rides the beat
log), the failed claim stays unstamped (the 15-minute lease recovers
it on the next run), and the sweep continues to the next org; the
`_list_org_ids` seam (the named helper over the cursor call) lets
the order-independence rows force the adversarial B-before-A order.
The 3 new rows: the B-before-A determinism row (org A stamped even
when B is swept first) · the every-org-failing no-raise row (the
sweep cannot die mid-loop, ever — `failed == n`, zero exceptions) ·
the updated partial-failure row (its `pytest.raises(RuntimeError)`
harness was asserting the bug's own shape; it now asserts the
completed-sweep contract: no raise, `failed >= 1`, A stamped, B
unstamped).

**The gates after:** backend **4489/4489** · vitest 1343 · e2e 86 ·
tsc/eslint clean · both mypy ratchets at their pins · ruff clean
(the bare + lint-scripts gates) · badge **5918** · schema HOLDS
v1.2.87 · census HOLDS 48/157. IGNORED: the dev/demo-posture family
per the owner's standing instruction. REGISTERED for P263+: the
NEXT mirror refresh (standing — Docker unavailable).


## [3.99.94] — 2026-12-19 — P261: the class-map closure (the immunity oracle) — backend 4484 → 4487

The P260 plan's REGISTERED forward item closed (the plan:
`docs/REMEDIATION_PLAN_2026-12-19_P261.md`; the upstream pull was
the owner's push of the session-526 log — docs-only, no new audits).

**The wave — the immunity oracle:** the P260 lesson (the P259
survey's short-lookahead classifier mis-called three real insertions
as prose) demanded the same honest re-verification of the *immune*
claims before the register closed. The live re-verification:

1. **The signature-slice family ADMITS live** — the
   `journal.prevent_mutation` slice (3,325 chars), the
   `gst.compute_f5_return` slice (26,807 chars), and the p249
   `audit.append_event` companion (10,722 chars) all carry zero
   column-0 foreign headers; a `$$;`-terminated function-body slice
   cannot carry a foreign rung block.
2. **The inline family extracts no span** — p229, p231, p232, p233,
   p235, p236, p239, p253 extract no schema text at all (p229/p231
   define a `SCHEMA` path they never use; p253 reads the schema only
   as checksum-bytes for its seed stamp).

The claims were honest — so the wave is their promotion to a
**machine-checked oracle** (3 rows,
`tests/security/test_class_map_closure_p261.py`): the live
admissions, the inline no-extraction invariant, and the sabotage
row — a synthetic signature-slice carrying a column-0 foreign rung
header REFUSES (the immune class is guarded by detection, not
trusted by construction; a future edit that breaks a fence is
caught).

**No code remediation this wave.** The class map is now closed:
marker-pair (guarded + admitted, P259/P260) · signature-slice
(immune + oracle-pinned) · inline (no-extraction + oracle-pinned).

**The gates after:** backend **4487/4487** · vitest 1343 · e2e 86 ·
tsc/eslint clean · both mypy ratchets at their pins · ruff clean
(the bare + lint-scripts gates) · badge **5916** · schema HOLDS
v1.2.87 · census HOLDS 48/157. IGNORED: the dev/demo-posture family
per the owner's standing instruction. REGISTERED for P262+: the NEXT
mirror refresh (standing — Docker unavailable).


## [3.99.93] — 2026-12-19 — P260: the family-wide extraction-guard adoption — three real insertions fixed — backend 4481 → 4484

The P259 plan's REGISTERED follow-on (the plan:
`docs/REMEDIATION_PLAN_2026-12-19_P260.md`; the upstream pull was
again docs-only — the owner's push of the session-524 log).

**Wave A — the family adoption that found three real bugs:** every
marker-pair extractor (p240, p241, p242, p243, p244, p245, p249,
p251) now consults `_extraction_guard.guard_foreign_rungs` at its
psql boundary BEFORE any database is touched. The adoption's RED row
(r2: the guard admits every live extraction) exposed THREE real
insertion-class contaminations the P259 survey's short-lookahead
classifier had mis-called prose:

1. **p241's span carried p242's whole block** (the re-baseline index
   rider) — re-fenced to the block's own trailing separator (the P259
   p243 pattern), and its era-pinned 45/150 census re-aimed to the
   live 48/157 pair.
2. **p245's span carried the §P258 composite-FK block** (my own P258
   wave's mid-block placement) — relocated to a standalone position
   after p245's closing notice+END; the at-most-one CHECK (P245's own
   register) returned to p245's span before its seed.
3. **p249's append_event companion carried 16,172 chars of foreign
   DDL** (the §20 breach-log/organisation riders — 29 statements)
   because its fence was "the next top-level CREATE" instead of the
   function's own closing `$$;` — re-fenced.

**The guard refinement:** the header regex is now LINE-ANCHORED — a
real rung block opens with a column-0 `-- PNNN.` header; prose
mentions of other rungs ride on INDENTED continuation lines (the
P221/P223 whitelisting prose inside function bodies) and are legal.
The un-anchored P259 shape false-refused every span whose function
bodies carry such mentions.

**Live proofs:** the re-fenced p241, the relocated p245, and the
re-fenced p249 all re-apply green on both databases; the p243
regression holds; the rung ledger re-stamped
`p260_insertion_class`. 3 test rows
(`tests/security/test_extraction_guard_family_p260.py`).

**The gates after:** backend **4484/4484** · vitest 1343 · e2e 86 ·
tsc/eslint clean · the tests mypy ratchet at its pin · the product
ratchet 0/0 · ruff clean (the bare + lint-scripts gates) · badge
**5913** · schema HOLDS v1.2.87 (a block relocation only) · census
HOLDS 48/157. IGNORED: the dev/demo-posture family per the owner's
standing instruction. REGISTERED for P261+: the NEXT mirror refresh
(standing — Docker unavailable).


## [3.99.92] — 2026-12-19 — P259: the p243 insertion fix — the extraction fence + the guard + the live census pair — backend 4477 → 4481

The P258 plan's REGISTERED follow-on (re-validated at source this
session; the plan: `docs/REMEDIATION_PLAN_2026-12-19_P259.md`): the
apply-family marker hardening — report 7's C1 deeper ask.

**Wave A — the p243 insertion fix (the C1 interrupted-run source):**
`apply_p243_rung.py` extracted `-- P243 → -- P236` — a 20,472-char
span into which FOUR foreign blocks had been inserted after the
script was written (the P244 ledger rung at 497828, the P245 linkage
rung at 500872, the §P258 composite-FK block at 501794, and the
trailing evidence region). A re-run shipped all four to database A,
then failed the era-pinned 45/150 census AFTER the commit. The fix:
the extraction's END fence is the block's OWN trailing separator
(the first `-- ─────────────` after the start marker); the shared
`scripts/_extraction_guard.py` (`guard_foreign_rungs`) refuses any
span carrying a foreign `-- PNNN` header BEFORE any database is
touched; and the era-pinned 45/150 census is re-aimed to the live
48/157 pair (the second half of the interrupted-run shape — the era
pin refused every LEGITIMATE re-run on the live tree). **The live
re-run proved both halves green on both databases** — and the guard
demonstrably works: it caught a line-initial `-- P259` header my
own Wave B doc edit introduced mid-flight (reworded; the comment
shape now avoids the header pattern). 4 test rows
(`tests/security/test_p243_extraction_fence_p259.py`).

**Wave B — the doc-truth row:** the P243 block's stale adjacency
comment ("immediately before the §P236 header") corrected to name the
actual adjacency (three rungs intervene); the rung ledger re-stamped
`p259_extraction_fence`.

**The gates after:** backend **4481/4481** · vitest 1343 · e2e 86 ·
tsc/eslint clean · the tests mypy ratchet at its pin · the product
ratchet 0/0 · ruff clean (the bare gate) · badge **5910** · schema
HOLDS v1.2.87 · census HOLDS 48/157. IGNORED: the dev/demo-posture
family per the owner's standing instruction. REGISTERED for P260+:
the apply-family scripts' adoption of `_extraction_guard` as they
are next touched (p244/p249/p251 verified clean at this tree); the
NEXT mirror refresh (standing).


## [3.99.91] — 2026-12-19 — P258: the REGISTERED families' wave — the migration-runner assurance + the settlement composite backstops + the VPS doc-truth — backend 4471 → 4477

The P257 plan's REGISTERED follow-ons (re-validated at source this
session; the plan: `docs/REMEDIATION_PLAN_2026-12-19_P258.md`) in
three waves, 6 new test rows, all RED-first:

**Wave A — report 7's C1/H1 (the migration-runner assurance
family):** the P249 rung script now applies the
`audit.append_event` **replacement** (the fresh definition, the
second block after the table machinery) — an upgraded database's
function gains the coverage whitelist member the audit's
controlled experiment found missing (the pre-P258 rung left the
pre-P249 function in place, refusing explicit coverage emissions
with 42501). `_stamp_schema_rung.py` gains the **ordered-history
gate**: an earlier-version stamp REFUSES (the interrupted-run shape
C1 names — live-proven: 1.2.86 refused, 1.2.87 the documented
idempotent re-stamp, 1.2.88 allowed); the numeric tuple comparison,
never the lexical max. The rung's postcondition compares the
upgraded routine's **normalized** definition against the fresh
schema's BEFORE the stamp (the audit's own acceptance row).
`tests/security/test_migration_runner_assurance_p258.py` 3 rows.

**Wave B — report 5's LSG21-H04 / report 2's composite-key ask (the
DB-level settlement backstops):** the three evidence columns become
**org-scoped composite FKs** — `FOREIGN KEY (org_id,
linked_payment_id) REFERENCES banking.payment(org_id, id)` (and the
bank-transaction/journal siblings; the parents gain the
UNIQUE (org_id, id) the composite reference needs). An org-A
payment can no longer back org-B's allocation at the direct-SQL
boundary — the cross-tenant row refuses on the composite FK's own
constraint name (live-proven), the same-org row lands. The census
HOLDS 48/157 (the FK shape swap moves no objects/policies); the
rung ledger re-stamped `p258_composite_fk_backstop`.
`tests/gst/test_settlement_composite_fk_p258.py` 3 rows.

**Wave C — the VPS doc-truth wave (the runbook §11's five stale
rows):** the canonical SKILL's end-state census corrected to
48/157 (the four P207-era sites era-marked, the history stays
honest); the vitest file count 161 → 165; the framework-migrate
wording clarified (the SQL-first doctrine owns the domain tables,
`manage.py migrate` owns only the auth/django framework tables at
wipe step 7); the status header's P205-era commit line marked
historical (the addendum chain is the live record); the **A.15
wipe-and-redeploy appendix** lands as the first-class pointer (the
recurring wipe is the canonical refresh path since P235 — A.13's
in-place ladder is the superseded shape).

**The gates after:** backend **4477/4477** · vitest 1343 · e2e 86 ·
tsc/eslint clean · the tests mypy ratchet at its pin · the product
ratchet 0/0 · ruff clean (the bare gate) · badge **5906** · schema
HOLDS v1.2.87 · census HOLDS 48/157. IGNORED: the dev/demo-posture
family per the owner's standing instruction. REGISTERED for P259+:
the apply-family scripts' individual marker hardening (the p243
insertion fix); the NEXT mirror refresh (standing).


## [3.99.90] — 2026-12-19 — P257: the REGISTERED families' wave — the coverage deadline's statutory pair · the F7 calendar anniversary · the race-fallback fingerprint · the supply-type quartet — backend 4457 → 4471

The P256 plan's REGISTERED follow-ons, each re-validated at source
(the plan: `docs/REMEDIATION_PLAN_2026-12-19_P257.md`), in three TDD
waves, 14 new test rows, all RED-first:

**Wave A — the coverage deadline's actual-filing-date arm (report 7
H3 / report 2's H03 tail):** the submission deadline is now the IRAS
rule — the earlier of the return's **actual filing date** and its
**filing due date** (the pre-P257 shape took the doc's own dates:
report 2's live evidence, a Q4-2026 return due 2027-01-31 stored a
2026-11-15 declaration's deadline as 2026-11-15). Pre-filing, the
honest doc-date estimate stands; at/after filing the statutory pair
wins — the rows re-materialise on the F5 compute seam (the P256
wiring). `tests/peppol/test_coverage_deadline_p257.py` 5 rows (the
early-filed/on-time/late-filed/pre-filing/post-filing-rebuild
oracles the audits named).

**Wave B — the F7 calendar anniversary + the race fallback's
fingerprint (report 7 H2 + report 2's LSG19-M07):** one shared
`_f7_correction_window_close(period_end)` — the CALENDAR
anniversary (the IRAS e-tax guide's worked example: 31 Dec 2023 →
**31 Dec 2028**; the pre-P257 1825 elapsed days closed 29 Dec 2028,
two days early — the audit's exact finding), gating BOTH
`amend_return` AND `request_f7` (the request path carried no window
gate at all — the audits' inconsistent-entry-point row); the 29-Feb
period close normalises to 28 Feb. The idempotency race fallback now
carries the SAME `request_hash` fingerprint comparison the normal
replay path has (a raced duplicate with a different payload answers
the typed `idempotency_payload_mismatch`, never the winner's row as
a silent replay). `tests/gst/test_f7_calendar_and_race_p257.py` 5
rows. The P244 boundary family's fixture moved to the calendar
doctrine in-step (the elapsed-days fixture sits ON the anniversary —
the audit's own point).

**Wave C — the coverage ledger's supply-type quartet (report 1's
supply-type row):** `_supply_type` is a document-level read now — a
document whose lines all carry exempt (non-GST-charged) tax codes
reads `EXEMPT` (the pre-P257 amount-only shape collapsed every
zero-tax document to `ZERO_RATED`); the OVR `supply_class` family
reads `ZERO_RATED`; a taxed document reads `STANDARD_RATED`; the
zero-tax no-evidence fallback stays honest.
`tests/peppol/test_supply_type_p257.py` 4 rows.

**Wave D — the documented policy row (no code):** the MFA
clock-tolerance policy is pinned as documentation (report 4's
MFA-01 / report 7's M5): ONE ±1-step window governs every TOTP arm
— enrollment confirm, login, step-up all call the shared
`_matched_counter`; the parity was already structural, and the
mfa_service docstring + the API guide now SAY so (the audits' own
recommendation: "document whether the difference is intentional").

**The gates after:** backend **4471/4471** · vitest 1343 · e2e 86 ·
tsc/eslint clean · the tests mypy ratchet at its pin · the product
ratchet 0/0 · badge **5900** · schema HOLDS v1.2.87 · census HOLDS
48/157. IGNORED: the dev/demo-posture family per the owner's
standing instruction. REGISTERED for P258+: the migration-runner
assurance family (report 7's C1/H1 — its own dual-DB acceptance
gate: the apply scripts' append_event drift + the normalized
definition assertion); the DB-level settlement backstops; the NEXT
mirror refresh (standing).


## [3.99.89] — 2026-12-19 — P256: the 2026-12-19 audit cohort's validated High/Medium waves — link-cash 500 · refresh RLS fence · coverage wiring · dashboard parity · critical audit · settlement truth — backend 4434 → 4457

The nine 2026-12-19/18 audit reports (deduplicated by root cause,
every row re-validated at the tree first — the plan:
`docs/REMEDIATION_PLAN_2026-12-19_P256.md`) remediated in five TDD
waves, 23 new test rows, all RED-first:

**Wave A — the link-cash HTTP 500 (LSG19-H01/LSG21-H01/LSG22-H01,
live-proven on the authoring stack BEFORE the fix):** the URL
converters hand the view `uuid.UUID` objects and the view re-wrapped
them (`AttributeError` → 500 on EVERY well-formed call). The re-wrap
removed; `return_id` rides the service call (the allocation lookup
scoped to the return named in the URL — the ownership the audits
asked for); the HTTP-level tests the audits demanded
(`tests/gst/test_link_cash_http_p256.py` 5 rows: happy path, wrong
return, cross-org, malformed UUID, replay-idempotent).

**Wave B — the refresh-path RLS fence (LSG19-H02 et al.; proven at
the DB as `ledgersg_app`: 0 revoke rows visible without the GUC, 1
with it):** `refresh_access_token` now sets the transaction-local
`app.current_user_id` from the VERIFIED token before the
SessionRevoke lookup (the P160/P179 house seam) — the fence's read
is admitted under the serving role; `tests/security/
test_refresh_rls_fence_p256.py` 3 rows (the GUC-order capture, the
app-role visibility contrast, the source scan).

**Wave C — the coverage ledger's operational gaps (LSG19-H03/M02 et
al.):** `build_coverage_ledger` wired into `generate_f5` (the F5
compute materialises the period's rows — the audits' live `rows=0`
over a period full of approved documents); the GET reports
staleness HONESTLY (`missing_source_rows` + `ledger_stale` — the
P144 read-only doctrine honored: the GET never writes); the POST
gains strict typed parsing (malformed dates/decimals/enums answer
typed 400s, never 500s — the audits' live probe); the house
`{error:{code,message}}` envelope; the NULL-due-date guard; the
manual-evidence preservation on rebuild; the period-membership
refusal; `tests/peppol/test_coverage_wiring_p256.py` 7 rows.

**Wave D — the dashboard's sibling parity (LSG19-M01 et al.; the
audits' live 1300-vs-1500 shape):** `query_revenue_mtd` and
`query_gst_threshold_status` now include OVERDUE and net
SALES_CREDIT_NOTE (the ytd's own P243 parity); the S$1M threshold
monitor no longer overstates turnover;
`tests/reporting/test_dashboard_sibling_parity_p256.py` 3 rows
(including the three-surface agreement).

**Wave E — the critical audit + the settlement cash truth
(LSG19-M03/M04 et al.):** `_emit_account_audit` forwards the
`critical` flag to `AuditEventLog.emit` and RE-RAISES on a critical
emission failure (the `_emit_mfa_audit` precedent — the audits'
fail-open finding); `get_settlement_position` reconciles from the
EVIDENCE amounts (`reconciled_cash`/`cash_shortfall` surfaced — a
S$1 payment on a S$5 allocation no longer reads
CASH_RECONCILED), and a filed return with NO cash evidence reads
UNPAID (never DECLARED_SETTLED);
`tests/gst/test_settlement_cash_truth_p256.py` 5 rows.

**The gates after:** backend **4457/4457** · vitest 1343 · e2e 86 ·
tsc/eslint clean · bare ruff + scripts-tree clean · the tests mypy
ratchet **3432** · the product mypy ratchet **0/0** (the views.py
URL-converter annotations) · the p112 freeze **60 → 61** (the
critical re-raise's broad-except) · badge **5886** · schema HOLDS
v1.2.87 · census HOLDS 48/157. IGNORED: the dev/demo-posture family
per the owner's standing instruction. REGISTERED for P257+: the
coverage deadline's actual-filing-date arm, the migration-runner
assurance family (report 7's C1/H1), the F7 calendar-anniversary
decision, the MFA step-up parity, the DB-level settlement
backstops.


## [3.99.88] — 2026-12-19 — P255: the z-mirror refresh validated + the P249 typing tail closed + the coverage property-call regression pin — backend 4431 → 4434

The owner executed the P254 z-mirror refresh on the real Docker host
(`7a1223e2`: volumes wiped, fresh initdb at v1.2.87, census 45/150 →
48/157, the FULL canonical run **4431/1343/86 ALL GREEN** after their
in-step fixes). This wave **validated the independent changes** and
closed what they exposed (the plan:
`docs/REMEDIATION_PLAN_2026-12-19_P255.md`):

**The genuine runtime bug the mirror caught (MY P249's own defect):**
`coverage_position` called `is_configured` — a `@property` — WITH
PARENS: `TypeError: 'bool' object is not callable` for every org
holding a Peppol settings row (the coverage read broke for exactly
the configured orgs the ledger serves). The owner's fix validated
LIVE this wave; the module
`tests/peppol/test_coverage_property_regression_p255.py` (**3 rows**)
pins it both ways — the RED claim proven live by scratch-reverting
the one-line fix (a1 fails with the exact TypeError; a3 the source
scan fires), restored → 3/3 GREEN. **The bug class can't return
silently** (a3: no `.is_configured()` paren call anywhere in apps/).

**The P249 typing tail** (the cold-cache product ratchet's +3): the
three untyped defs in `apps/peppol/views.py` — `get_permissions`
(restored to the file's own `Sequence[_SupportsHasPermission]`
house shape P249's diff had replaced), `_get_org → Organisation`,
`_get_return → GSTReturn`. The product ratchet **3 > 0 → 0/0**
again, zero behavior change (the peppol family 91/91). The other
mirror findings (the auth_service `cast("Token", …)` pair, the
mfa_service `exclude_pk: uuid.UUID`, the E100 `_rows` narrowing)
were the owner's own at-source fixes — all examined, executed, and
confirmed this wave (the affected families 84/84 + the module 10/10).

**The z-mirror register row moves**: the P254 refresh **VALIDATED**
(the cycle's row CLOSED); the NEXT refresh (the P255+ tree) stays
REGISTERED as standing posture.

Backend **4431 → 4434** (+3); web holds **1343**; e2e holds **86**
(the 55th consecutive mobile-nav proof); the badge **5860 → 5863**.
NO schema rung (the census HOLDS 48/157, the schema HOLDS v1.2.87).

## [3.99.87] — 2026-12-18 — P254: the recovery-code pepper re-key (the REGISTERED hardening half of L06b) — HMAC-SHA-256 + the server pepper + the dual-read window + the E100 boot gate, backend 4421 → 4431

The P253 plan's REGISTERED half, landed TDD-first (the plan:
`docs/REMEDIATION_PLAN_2026-12-18_P254.md`; report 4's LSG18-L06b
storage half — the audit's exact words: "Recovery hashes are unsalted
SHA-256, which is fine for 128-bit codes but weak for legacy 10-char
codes" — with the remedy "use HMAC-SHA-256 with a server pepper").

**The peppered mint**: the new `MFA_RECOVERY_PEPPER` settings knob
(base.py, the MFA_ENCRYPTION_KEY house block); with it set, the mint
writes `HMAC-SHA-256(pepper, code)` digests (the `_recovery_digest`
helper) — a leaked `code_hash` column alone cannot be brute-forced
offline (the pepper is not in the database). With no pepper the mint
keeps the standing plain sha256 (the dev/testing postures and every
pre-existing test row byte-identical — the back-compat contract).

**The dual-read migration window** (the E097/E098 rotation precedent
the codebase already carries): the consume probes BOTH forms — the
peppered HMAC beside the plain sha256 — so rows minted before the
pepper keep consuming (never bricks a holder mid-login, the P253
availability doctrine). The P253 force-re-mint is digest-form-agnostic
(the mint-time probe) — the interplay row pinned: a legacy consume
still revokes the legacy siblings under the pepper.

**The production boot gate `ledgersg.E100`** (the seventh registered
check, the E098 mirror): a deployment holding outstanding
recovery-code rows with NO pepper refuses the production boot; a
too-weak pepper (< 32 chars — the entropy floor) refuses it too; no
rows + no pepper is CLEAN (MFA unused — the platform runs). The
dev/testing profiles keep the empty default (the z_sandbox family
stays IGNORED per the owner's standing instruction).

**The env contract**: both `.env.example` templates carry the
annotated block (the root index map + the backend executable row);
the sweep re-run live: **SWEEP OK — zero drift**; the runbook lands
as DEPLOYMENT §12.9c (the pepper posture + the E100 gate + the
window-retirement note); the docker env doc carries the knob note
(the mirror refresh itself stays REGISTERED — Docker unavailable in
the authoring sandbox this session).

The gate module `tests/security/test_recovery_pepper_p254.py`
(**10 rows RED-first all green** — the a-family: the peppered mint,
the round-trip, the dual-read window, the back-compat control, the
P253 interplay; the b-family: the E100 registration, the weak-pepper
refusal, the posture refusal, the clean shapes).

Backend **4421 → 4431** (+10); web holds **1343**; e2e holds **86**
(the 54th consecutive mobile-nav proof); the badge **5850 → 5860**.
NO schema rung (the pepper is service/settings-level; the census
HOLDS 48/157, the schema HOLDS v1.2.87).

## [3.99.86] — 2026-12-18 — P253: the REGISTERED hygiene tail — the TOTP future-window availability fix (schema rung v1.2.87) + the legacy recovery-code force-re-mint + the sweeper's runtime guard, backend 4411 → 4421

The session-509 independent re-validation sweep's REGISTERED tail, landed
TDD-first (the plan:
`docs/REMEDIATION_PLAN_2026-12-18_P253.md`; report 4's LSG18-L06 pair + the
reports' own named remedies).

**(a) The TOTP future-window availability fix (LSG18-L06a) — schema rung
v1.2.87, ADD COLUMN ONLY** (`core.totp_device.skipped_window_start`, the
census HOLDS 48/157): a code accepted from the +1 (future-skew) window
pinned the monotonic `last_used_counter` above the current window, so the
legitimate holder's CURRENT code was refused with the typed `invalid_totp`
for up to ~30 s (the audit's availability nit). The one-shot state: the
future-jump acceptance stamps the skipped window's start; the skipped
window's own code verifies EXACTLY ONCE (the `_replay_refused` exception
clears the stamp at its acceptance — the same window's code cannot verify
twice), the stamp self-expires across the window roll, and the +1 code's
own replay still meets the pin equality and refuses — the anti-replay
doctrine and the monotonic pin byte-unchanged for every consumed window.

**(b) The legacy recovery-code force-re-mint (LSG18-L06b's own named
remedy)**: the pre-P145 10-char rows are brute-forceable at rest and
cannot be re-hashed in place, so a consumed legacy row (the mint-time
probe: minted before the 2026-12-09 cutover) REVOKES its outstanding
legacy siblings in the same consume path — the holder is never bricked
mid-login (the legacy row still consumes), but the legacy shape never
survives to the next use. The 128-bit shape keeps the standing batch
semantics. The HMAC-pepper re-key stays REGISTERED (the dual-read
migration story for existing digests).

**(c) The sweeper's runtime UUID guard** (reports 3 L02 + 5 LSG18-L02's
named remedy): `_expire_stale` gains the runtime
`assert isinstance(org_id, uuid.UUID)` at the f-string SQL's
interpolation point — defense-in-depth beside the P240 typed signature.

**(d) The doc-truth one-liners + the verify row**: the p177 parenthetical
reads v1.2.87; the docker SKILL's manual vitest leg reads 165/1343; the
act()/DialogTitle warnings row closed by inspection — ZERO `act(...)`
warnings across the suite (the P243-era banking fix holds).

The gate module `tests/security/test_mfa_future_window_p253.py`
(**10 rows RED-first all green** — the a-family: the future-window
availability + the replay refusals + the monotonic contract + the typed
word; the b-family: the legacy consume + the sibling revocation + the
new-shape control + the atomicity; the c-family: the guard fires on the
non-UUID shape, the live UUID sweeps). The full MFA family re-certified
137/137 on the clean v1.2.87 database.

Backend **4411 → 4421** (+10); web holds **1343**; e2e holds **86** (the
53rd consecutive mobile-nav proof — the agent-browser live check at
375px: the drawer opens `expanded=true`, the links visible, the Reports
navigation lands; the Tailwind v4 standalone-`translate` discipline
holding; screenshots 2932-2937). The badge **5840 → 5850**. The register
after the wave: the recovery-code pepper re-key + the docker z-mirror
re-verification stay REGISTERED; the dev/demo-posture family stays
IGNORED per the owner's standing instruction.

## [3.99.85] — 2026-12-18 — P252: the idempotency status-prose drift closure (the P251 §2.3 promise, landed) — the typed 400 named honestly, backend 4404 → 4411

The P251 plan's §2.3 promised the 409-vs-400 doc-side alignment "in
the same wave"; the register tail recorded it CLOSED, but the seven
prose sites were never edited. This wave lands the promise honestly:
the `idempotency_payload_mismatch` refusal raises
`common.exceptions.ValidationError` — **HTTP 400** (the
`wrap_response` envelope) — while seven prose sites (the schema rung
banner + the `request_hash` column comment, the service docstring +
the replay-check comment, the model field comment, the P243 module
header + the b2 docstring) said "typed 409". The prose now names the
real 400 + the typed code (the code IS the machine-readable refusal).
**The scope limit is pinned by the gate**: the OTHER 409 prose is TRUE
and stays — `overlapping_period` / `overlapping_filed_period` /
`allocation_already_reversed` / the P149 second-payment refusal raise
`DuplicateResource` (the literal 409), and the PDPA retention-floor
refusal answers a literal `HTTP_409_CONFLICT` Response.

The TDD gate module `tests/security/test_idempotency_prose_truth_p252.py`
(**7 rows RED-first all green**): the a-family scans the schema file +
the app code + the test tree for any line naming the idempotency code
beside the wrong status (the drift class dies structurally; the gate
never audits itself); the b-family re-proves the P243 row at the
service seam (the changed-payload replay raises the 400-class refusal,
the identical replay still answers the original row); the c-family
pins the scope limit (the true-409 family's prose must survive a
future "simplification" untouched). The P243 family re-certified green
beside it (16/16).

Backend **4404 → 4411** (+7 the gate module); web holds **1343**; e2e
holds **86** (the 52nd consecutive mobile-nav proof — the agent-browser
live check at 375px re-proved: the drawer opens `expanded=true`, the
links visible, the navigation lands; the Tailwind v4
standalone-`translate` discipline holding); the badge **5833 → 5840**.
The schema holds **v1.2.86**, the census holds **48/157** — a
docs-only wave, NO object moves. The screenshots 2927-2931 (the
session-509 set). The register after the wave: the docker z-mirror
re-verification stays REGISTERED (needs a Docker host); the
dev/demo-posture family stays IGNORED per the owner's standing
instruction.

## [3.99.84] — 2026-12-18 — P251: the logout access-token scoping (the register's last design row) + the UEN pre-dispatch gate + the strict calculate serializer, backend 4388 → 4404

The register's logout row (the LSG18-M01 family — "access token survives
logout", carried since the five 2026-12-18 reports; the plan:
`docs/REMEDIATION_PLAN_2026-12-18_P251.md`): the **sid-keyed lineage
revocation**. THE SCHEMA RUNG: **v1.2.86** — the NEW `core.session_revoke`
(one table, THREE §17b policies, NO DELETE, the audit trigger; the census
MOVES **47/154 → 48/157**). The seams: `logout_user` writes the lineage's
revocation row (the sid read from the pre-decoded payload —
`decode(verify=False)` keeps the SIGNATURE gate but skips the blacklist
gate, so an ALREADY-BLACKLISTED predecessor still records the kill);
the resource-layer sid check (`CORSJWTAuthentication.get_user`, beside
the P243 `tv` epoch check) refuses every access token whose sid names a
revoked lineage with the typed 401 `access_revoked` — **exactly the
logged-out lineage dies** (the other devices' sessions — a DIFFERENT sid —
keep working; logout is a per-session act, never logout-everywhere);
the rotation cross-artifact fence (a revoked-lineage refresh token
cannot mint a successor — the typed `refresh_revoked`, fenced BEFORE
the blacklist lookup so the honest lineage-scoped refusal surfaces);
the sessions console's `lineage_revoked` honesty (the outstanding
successors of a dead lineage show the honest state, never a live
imposture). **9 TDD rows RED-first all green** (the a1-a7 family + the
view-wiring row + the fence row).

The P243 ADR-4 transmission half (the M06/M07 "UEN verification is not
a statutory-use gate" family): the **UEN VERIFIED gate on the Peppol
pre-dispatch** — when the org-level `require_verified_uen_filing` knob
is ON, a PENDING or effectively-EXPIRED claim refuses `transmit_invoice`
with the typed `uen_claim_unverified` BEFORE the transmission-log row
is created (the refused attempt leaves no transmission evidence);
VERIFIED and LEGACY (the grandfather bridge) proceed; knob OFF (the
default) keeps the demo/sandbox posture. **5 TDD rows RED-first all
green**.

The LSG18-L02 remainder: the **strict calculate serializer** — an
unknown body-field NAME on `/gst/calculate/` answers the typed 400
`unknown_request_field` naming the offending key and the accepted set
(never the silent drop that computed a plausible-but-wrong statutory
answer). **2 TDD rows RED-first all green**. The P113 note: the
resource-layer sid check adds ONE indexed EXISTS SELECT per
authenticated request — the `invoicing/documents/` budget moves
5 → 6 with the rung's own remediation-plan note (the ratchet's
documented cost, never a silent bump).

Backend **4388 → 4404** (+16); web holds **1343**; e2e holds **86**; the
badge **5817 → 5833**. The corpus re-pin: the manifest P251/session_508,
the runner expect-lines (4404/1343/86 + the census 48/157), the z-summary,
the README badge + the database cell v1.2.86, the AGENTS header matrix,
the CLAUDE backend cell, the DEPLOYMENT §13 ladder step. The register
after the wave: the dev/demo-posture family stays IGNORED per the
owner's standing instruction.

## [3.99.83] — 2026-12-18 — P250: the GST InvoiceNow coverage ledger's web surface (the P249 backend's member panel): the CoverageDialog, web 1336 → 1343

The register's follow-on row (the P246-P248 family's own pattern:
backend first, then the surface): **the CoverageDialog** on the
reports page — the per-return posture beside the returns it
covers. The **position badges** (SUBMITTED / PENDING / OVERDUE /
EXCLUDED — the backend's computed-at-read figures, never a
client-side re-derivation), the **never-submitted gap callout**
(the audit's own "required documents never attempted" — the
compliance posture's own disclosure), the **activation honesty
verbatim** (`is_configured` is the AP presence, NOT the C5/IRAS
activation — the H03 naming ask, rendered in the UI), the **ledger
rows table** (the direction/channel/reference/counterparty, the
earlier-of deadline, the computed status badge — the
OVERDUE_NEVER_SUBMITTED row visually distinct, the evidence ref,
the exclusion's honest reason), and the **INWARD declaration form**
(the P249 POST — the typed `coverage_duplicate_document` /
`coverage_period_filed` refusals surfaced inline, never a generic
error). The wiring: the returns table's **Coverage** row action
(the P246 Settlement precedent — the FILED rows) + the conditional
mount (the P150 payment-dialog pattern — the position query fires
only when the dialog opens). The **useCoveragePosition /
useDeclareCoverageDocument** hooks (the use-organisation family) +
the `invoiceNowCoverage` endpoint (the optional `?return_id=`).
**7 TDD vitest rows RED-first all green** (the 5-row dialog module
+ the endpoint row + the r5 wiring row; the reports-page family's
auto-mock extended in-step). Web **1336 → 1343**; the four web
gates clean (tsc · eslint · vitest 1343/1343 · the standalone
build); Tailwind v4 discipline held. Backend holds **4388**; e2e
holds **86**; the badge **5810 → 5817**. The register after the
wave: the logout access-token scoping stays REGISTERED; the
dev/demo-posture family stays IGNORED per the owner's standing
instruction.

## [3.99.82] — 2026-12-18 — P249: the GST InvoiceNow coverage ledger (audit 1's LSG16-H03 High — the register's heaviest row): the distinct compliance ledger, backend 4377 → 4388

The H03 remedy's own first item: **the distinct GST InvoiceNow
compliance ledger** — one row per covered document, BOTH directions
(the supplies AND the purchases), Peppol and non-Peppol, with the
**earlier-of deadline** (the relevant GST filing date vs the
document's own due date — IRAS's rule), the submission evidence,
the honest exclusions, and the **never-submitted coverage** the
transmission-log exception queue cannot see (the audit: "required
documents never attempted"). **The model** (`gst.invoicenow_coverage_document`,
schema rung **v1.2.85** — the census 46 → 47/151): the unique
identity (org + period + direction + type + reference), the
computed-at-read status (a row without evidence past its deadline
is OVERDUE_NEVER_SUBMITTED — never a silently stored green), the
exclusion's honest reason. **The service**
(`peppol/services/coverage_service.py`): `build_coverage_ledger`
(the idempotent materialisation from the source documents — the
Peppol channel + the IRAS evidence ride the transmission log),
`declare_document` (the manual INWARD purchases / the non-Peppol
OUTWARD evidence / the exclusions — the typed refusals:
`coverage_duplicate_document`, `coverage_period_filed`),
`coverage_position` (the honest read: the totals, the
never-submitted gap, the overdue set, the **activation honesty**
— `is_configured` is the AP presence, NOT the C5/IRAS activation).
**The API** (`GET/POST /api/v1/{org_id}/peppol/invoice-now-coverage/`):
the member-open position read (the UEN-claim/break-glass read
doctrine) + the filer-gated declaration (CanFileGST, the filing
family's floor). 11 TDD rows RED-first (the 7-row service module +
the 4-row view module). Backend **4377 → 4388**; web holds 1336;
e2e holds 86. The register after the wave: the coverage ledger's
WEB surface (the member panel — the P246-P248 family's own
pattern) and the logout access-token scoping stay REGISTERED; the
dev/demo-posture family stays IGNORED per the owner's standing
instruction.

## [3.99.81] — 2026-12-18 — P248: the break-glass record web surface (the web UI trio's LAST row — the trio COMPLETE) — the BreakGlassCard, web 1330 → 1336

The trio's LAST row — **the web UI surfaces trio is COMPLETE**
(P246 the settlement ledger · P247 the UEN claim position · P248
the break-glass record). **The BreakGlassCard**
(`apps/web/src/app/(dashboard)/settings/components/break-glass-card.tsx`
— the settings page's org-identity section, beside the UenClaimCard):
the posture badge (NONE / ACTIVE / EXPIRED / REVIEWED / REVOKED),
the record's own words (the explicit emergency reason) + the window
countdown (days_remaining), the record action (the typed reason
textarea + the confirm, gated on can_file_gst — the POST's own
floor) with the typed 400 refusals inline (the service's own codes:
break_glass_not_required / break_glass_second_filer_available /
break_glass_reason_required / break_glass_already_active), and the
operator-shell copy (the review/revocation ride the shell — the
P210 read doctrine). **The File flow's sole-filer flavour**: the
reports page's typed `reviewer_filer_same` refusal (the four-eyes
sole-filer flavour — the backend's remedy copy names the
break-glass) renders the settings-card link beside the P154 copy —
the remedy findable at the moment it is needed. **The seams**: the
`useBreakGlassPosition`/`useRecordBreakGlass` hooks + the
`filingBreakGlass` endpoint. 6 TDD rows RED-first (the 5-row card
module + the sole-filer segregation row with the generic flavour's
pin); the settings-page family's auto-mock extended in-step (the
two hooks' honest defaults); web 1330 → 1336; backend holds 4377;
e2e holds 86 (the 48th mobile-nav proof at the close). The register
after the wave: the InvoiceNow purchases/C5 wave (H03) and the
logout scoping stay REGISTERED; the dev/demo-posture family stays
IGNORED per the owner's standing instruction.

## [3.99.80] — 2026-12-18 — P247: the UEN claim position web surface (the web UI trio's second row — LSG16-M06's productization) — the UenClaimCard, web 1325 → 1330

The trio's second row. **The UenClaimCard**
(`apps/web/src/app/(dashboard)/settings/components/uen-claim-card.tsx`
— the settings page's org-identity section, beside the GST
classification card): the claim lifecycle badge (PENDING / VERIFIED
/ EXPIRED / RELEASED / LEGACY) with the honest posture copy (a
PENDING claim is a *reservation*, not a verified identity), the
reservation window countdown (days_remaining + expires_at), the
evidence record (the operator's verification reference + date on
VERIFIED), and the **filing-gate disclosure** (the
`require_verified_uen_filing` statutory control named — never a
silent surprise at File time; the LEGACY pre-rung holding
disclosed, never re-released by the sweeper). DISCLOSURE-ONLY by
design: the lifecycle actions ride the operator shell (the P210
read doctrine). **The seams**: the `useUenClaimPosition` hook (the
use-organisation family) + the `uenClaim` endpoint. 5 TDD rows
RED-first; the settings-page family's auto-mock reproduced with
the new hook's honest default (the vi.mocked contract preserved);
web 1325 → 1330; backend holds 4377; e2e holds 86 (the 47th
mobile-nav proof at the close). The register after the wave: the
trio's LAST surface (the break-glass record), the InvoiceNow
purchases/C5 wave (H03), and the logout scoping stay REGISTERED;
the dev/demo-posture family stays IGNORED per the owner's
standing instruction.

## [3.99.79] — 2026-12-18 — P246: the settlement-ledger web surface (the web UI trio's first row, executed TDD-first) — the SettlementDialog + the hooks + the row action, web 1318 → 1325

The P245 register's productization row. **The SettlementDialog**
(`apps/web/src/app/(dashboard)/reports/settlement-dialog.tsx`):
the P239 position figures (the liability/payments/outstanding +
the state badge) beside the P245 cash arm (the DECLARED_SETTLED /
PARTIAL_CASH_LINKED / CASH_RECONCILED disclosure with the
linked_sum / unlinked_amount / unmatched_cash figures — the
two-tier evidence posture), the append-only allocations table
(the POSTED/REVERSED badges), and the link-cash action (the
payment picker + the typed-refusal surfacing — the 409
duplicate-reuse conflict IS the disclosure). **The seams**: the
`useSettlementPosition` / `useLinkCashEvidence` hooks (the
use-reports family) + the `returnSettlement` /
`allocationLinkCash` endpoints + the reports page's Settlement
row action on the FILED rows (the PaymentDialog family's third
dialog). Tailwind v4 discipline held (the compiled-in utility
family only — no arbitrary-value runtime classes). 7 TDD rows
RED-first; the reports family's eight mock blocks extended
in-step; web 1318 → 1325; backend holds 4377; e2e holds 86 (the
next proof is the 46th mobile-nav run). The register after the
wave: the web UI trio's REMAINING two surfaces (the UEN claim
position, the break-glass record), the InvoiceNow purchases/C5
wave (H03), and the logout scoping stay REGISTERED; the
dev/demo-posture family stays IGNORED per the owner's standing
instruction.

## [3.99.78] — 2026-12-18 — P245: the settlement cash/GL linkage wave (the audit reports' LSG16-M03/M03/LSG18-M03 cash half — the linked-evidence rung + the DECLARED_SETTLED vs CASH_RECONCILED split, executed TDD-first), closed by the P245 families (7 rows — THE RUNG: v1.2.83 → v1.2.84, the census HOLDS 46/151)

The P244 register's settlement row. **THE v1.2.84 RUNG**: the
linked-evidence column family on `gst.settlement_allocation` —
`linked_payment_id` / `linked_bank_transaction_id` /
`linked_journal_entry_id` (the nullable FK trio to
`banking.payment` / `bank_transaction` / `journal.entry`) + the
at-most-one CHECK (`chk_settlement_cash_one_evidence`) + the THREE
duplicate-cash-reuse partial uniques (`uq_settlement_allocation_payment`
/ `_bank_txn` / `_journal` — one cash object backs at most ONE live
allocation; REVERSED rows keep their historical links) + the
append-only trigger's linkage carve-out (the status-unchanged
linked_* attachment — the declared figures stay frozen). **The
service seam** (`link_cash_evidence`): the audit's own validation
order — the one-only discipline, the reversal discipline, the
org-scoped existence guard, the currency guard, then the
duplicate-cash-reuse refusal (the read + the unique backstop
convert the race; the identical re-link is idempotent — the P243
replay doctrine). **The position read's cash arm**:
`DECLARED_SETTLED` (no linked evidence — the honest P239 posture) /
`PARTIAL_CASH_LINKED` / `CASH_RECONCILED` + `linked_sum` +
`unlinked_amount` (the exception queue's figure) + `unmatched_cash`
(the bank-side residue). 7 TDD rows RED-first, all green; applied to
both live DBs. The corpus re-pin: 43 version pins v1.2.83 → v1.2.84
+ the counts (backend 4377 · web 1318 · badge 5781). The register
after the wave: the InvoiceNow purchases/C5 wave (H03), the web UI
surfaces trio, and the logout scoping stay REGISTERED; the
dev/demo-posture family stays IGNORED per the owner's standing
instruction.

## [3.99.77] — 2026-12-18 — P244: the schema-rung ledger wave (the P243 register's two self-contained rows — the migration-ledger rung + the F7 correction boundary batch, executed TDD-first), closed by the P244 families (10 rows across the ledger module — THE RUNG: v1.2.82 → v1.2.83, the census MOVES 45/150 → 46/151)

The two self-contained rows of the P243 register
(`docs/REMEDIATION_PLAN_2026-12-18_P244.md` — the remaining four
REGISTERED rows are full product waves). **THE v1.2.83 RUNG**: the
NEW `core.schema_rung_history` migration ledger (reports
_18_1#LSG16-M08 arm 2 / _18_5#LSG18-M09 arm 2 — the durable
version/checksum/provenance record a held-volume host reads at
boot): the five-column table (the UNIQUE version, the identity-PK
arrival order, applied_at, checksum, applied_by) + its ONE §17b
SELECT policy (the runtime role witnesses, never forges — the writes
are exclusively the superuser apply path's) + the fresh-boot seed
(the FRESH-BOOT checksum sentinel) + the apply-path stamp family
(`scripts/apply_p244_rung.py` + the shared
`scripts/_stamp_schema_rung.py` — the live file SHA-256 +
provenance) + the **E111 rung-drift boot check** (the ledger's
MAX(version) vs the schema file's header; a trailed ledger answers
the WARNING naming the apply script — fail-open with a HINT when the
table is absent, the pre-rung volume posture). **THE F7 CORRECTION
BOUNDARY BATCH** (report _18_1#LSG16-M07's F7 arm): the five-year
window the amendment flow never gated — a FILED return past five
years from its period close answers the typed
`f7_correction_window_expired` (the boundary day accepts, the +1 day
refuses; the F7_CORRECTION_WINDOW_YEARS=5 constant). The corpus
re-pin: 43 live version pins v1.2.82 → v1.2.83 (the
`scripts/p244_repin_corpus.py` walk) + the census in-steps
(p110/p228/p242 — 46/151) + the counts (backend 4370 · web 1318 ·
badge 5774, the `scripts/bump_status_corpus_p244.py` walk) + the
Docker health contract's two new probes (the ledger table + the
seeded row). The register after the wave: the InvoiceNow
purchases/C5 wave (H03), the settlement cash/GL linkage, the web UI
surfaces trio, and the logout scoping stay REGISTERED; the
dev/demo-posture family stays IGNORED per the owner's standing
instruction.

## [3.99.76] — 2026-12-18 — P243: the five-report validation wave (the 2026-12-18 external audit round validated row-by-row against the codebase; the fifteen validated code-level rows landed TDD-first; the dev/demo-posture family IGNORED per the owner's standing instruction), closed by the P243 families (67 rows across 13 modules — THE FIVE-RIDER RUNG: v1.2.81 → v1.2.82, the census HOLDS 45/150)

The five `Independent_Code_Review_Audit_Report_2026-12-18_{1..5}.md`
reports (the external round the session-498 record itself recommended)
— every row validated against the tree and dispositioned (the plan:
`docs/REMEDIATION_PLAN_2026-12-18_P243.md`, the ADR-per-row record):
**15 FIX families landed** (the token_version epoch [the same-second
cutoff residual + the linearised refresh rotation — the five reports'
M01/M02 consensus, the P231 seam re-aimed to the locked reality], the
settlement request_hash fingerprint + the reversal partial unique
index + the narrowed race-catches, the break-glass self-review +
re-review refusals + the constraint-narrowed create catch, the UEN
statutory gate knob `require_verified_uen_filing` + the receipt
disclosure, the Storecove provider-aware `is_configured` + the named
pre-dispatch refusal, the dashboard revenue OVERDUE + credit-note
netting [the live-verified 1,500-vs-1,300 books gap], the deadline
surface's overdue rows + the missing-periods disclosure, the auth-edge
conditional consume + the critical unlock audit, the journal min-lines
deferred trigger [the header-only T9/T10 execution proofs], the
reports strict-param guard, the E110 window-bounds boot check, the
env-parameterized apply-runner, the doc-truth ring [the README
InvoiceNow claim re-scope — the H03 narrowing], the web polish
[autocomplete tokens + the banking dialog description]). **6
REGISTERED** (H03 the InvoiceNow purchases/C5 coverage wave; the
settlement cash/GL linkage; the web UI surfaces for the settlement/
UEN/break-glass trio; the `schema_rung_history` migration ledger; the
logout access-token scoping; the strict-serializer posture). **6
IGNORED** (the dev/demo-posture family per the owner's standing
instruction — the published dev signing-key fallback, the dev serving,
the shared demo Owner, the dev envelope keys, the throttle budget,
the demo-data residue). **1 FALSE POSITIVE** (`_18_2#M10` — the zeroed
Box 18/20 on a FILED return is P201's one-gate deliberately zeroing
the IGDS pair for non-IGDS filers; reports _18_3/_18_5's by-design
analysis confirmed at source). The last wave validated FIRST on the
recycled sandbox: the full P242 matrix green (pytest 4292 · vitest
1316 · tsc/eslint/ruff ×3/mypy both ratchets 0 · rls_smoke 17/17 ·
the env sweep · the Docker self-test · mobile-nav 17/17 · e2e:full
86/86 — the 43rd consecutive mobile-nav live proof). The corpus
re-pin: 43 live version pins v1.2.81 → v1.2.82 (the
`scripts/p243_repin_corpus.py` walk); the Docker health contract gains
the five v1.2.82 rider probes; the fresh-host DEPLOYMENT walk
re-stamped with the session-500 rebuild validation; the API guide's
3.99.48 entry (the eight consumer-visible changes); the poster's
figures refreshed; the dev-sandbox SKILL's session-500 walk appended.

## [3.99.75] — 2026-12-17 — P242: the re-baseline audit wave (the register-closure epoch's fresh-eyes pass over the never-externally-audited P236–P241 era; the audit's TWO execution-proven Medium rows landed in-wave, TDD-first), closed by the P242 families (12 rows across 2 new modules — THE INDEX RIDER: v1.2.80 → v1.2.81, the census HOLDS 45/150)

The four reports' schema-rung register closed at P241; the
session-497 record's own recommendation named the next wave: "a
fresh independent audit to re-baseline the codebase." This wave IS
that re-baseline (the plan:
`docs/REMEDIATION_PLAN_2026-12-17_P242.md`; the audit record:
`docs/Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md` —
honestly labelled: the remediation agent's own fresh-eyes Mode C
pass, NOT a substitute for an external independent round, which
stays the owner's option). The never-externally-audited surface
(the P236–P241 era: schema v1.2.77–v1.2.80, the settlement ledger,
the UEN claim lifecycle, the break-glass record, the strict filing
profile) swept with the four reports' own defect classes as the
checklist — RLS enabled AND forced live-proven, 10 SECURITY
DEFINER functions with 0 PUBLIC EXECUTE, the compute-only read
doctrine, the idempotency-first seams, the append-only triggers,
the typed-refusal vocabulary. The regression assessment: CLEAN
(the four rungs' removed lines are reformat-class only — every
removed token re-verified present). The prior-resolution matrix
re-run: every row of the four reports now CLOSED / IGNORED (the
dev/demo-posture family per the standing instruction) / BY
DESIGN / REGISTERED — zero orphans. `npm audit` 0 · `pip check`
clean. THE LAST WAVE VALIDATED FIRST: the full matrix re-run on
the unmodified P241 tree before any change (pytest 4280/4280 ·
vitest 1316 · tsc/eslint/ruff ×3 0 · mypy 0/0 + 3432/3432 ·
rls_smoke 17/17 · the env sweep · the Docker self-test ·
e2e:full 86/86 — the 41st consecutive mobile-nav live proof, NO
TailwindCSS v4 bug). The two findings, both landed whole:

- **RB1 (NEW, Medium, proven by execution — the v1.2.81 index
  rider)**: `core.filing_break_glass`'s own table comment asserts
  "One live record per org", but the DDL never enforced it — the
  audit's rolled-back live probe landed TWO ACTIVE rows for one
  org (the exact V2/V3 class: a service-level invariant without
  its DB backstop, against the repo's own P234/P235 doctrine).
  The fix: the partial unique index
  `uq_filing_break_glass_one_active (org_id) WHERE status =
  'ACTIVE'` — the census HOLDS 45/150 (an index adds neither a
  table nor a policy: the first census-HOLD rung with an object
  change since P204) — + the service seam's catch converting the
  genuine race's unique violation to the typed
  `break_glass_already_active` (never a 500). The
  never-over-blocks control: the EXPIRED flip and the REVOKED
  cancellation leave the predicate — the P241 re-emergency
  journey byte-unchanged.
- **RB2 (the standing register's Y18 row, re-validated live and
  closed)**: the breach-flag residual — the flag trio stamped the
  corpus-hit pair but never fed the P229 `access_revoked_before`
  cutoff, so a flagged (presumed-compromised, NIST 800-63B
  §5.1.1.2) user's OTHER devices rode their access TTL (the
  audit's live probe: the pre-flag token answered 200 at
  `GET /api/v1/auth/me/`). The fix: the SEVENTH lifecycle event —
  `_alert_user` stamps the cutoff in the same atomic write (the
  P179 fail-closed ordering untouched). The placement holds BY
  CONSTRUCTION: `login_user` screens BEFORE the mint, so the
  discovery login's fresh token SURVIVES (the P137 availability
  doctrine — the corpus-hit journey byte-unchanged) while the
  daily sweep's flag (no login in flight) kills every outstanding
  pre-flag token at its next request; the once-stamp dedup never
  re-stamps; the P141 next-login refusal and the retire-password
  flow unchanged.

The families: `tests/core/test_break_glass_backstop_p242.py` (the
rung row, the DB row, the invariant row — the audit's probe made a
gate — the service-catch row, the re-emergency control, the census
HOLD row) + `tests/security/test_breach_flag_cutoff_p242.py` (the
stamp row, the refusal row, the discovery-login control, the dedup
control, the sweep row, the retire-password control). Backend 4280
→ 4292, web holds 1316 (badge 5694); the register after this wave:
RB1/RB2 CLOSED — Y17 + the UX/scope notes + the branch-protection
owner action stay REGISTERED; the dev/demo-posture family stays
IGNORED per the owner's standing instruction.

## [3.99.74] — 2026-12-17 — P241: the M07-deeper sole-filer break-glass record wave (the register's next row — the explicit, time-limited, expiring, audited, independently reviewed emergency grant + the payment-seam MFA answer, ADR-P241), closed by the P241 break-glass family (38 rows across 1 new module — THE SCHEMA RUNG: v1.2.79 → v1.2.80, the census MOVES 44/147 → 45/150, the register's third object move)

The P240 register's remainder named ONE row; this wave executes it
COMPLETELY (the plan:
`docs/REMEDIATION_PLAN_2026-12-17_P241.md`; the session log:
`docs/session_496.md`; the corpus bump:
`scripts/bump_status_corpus_p241.py` + the census re-pin
`scripts/p241_repin_corpus.py` + the rung
`scripts/apply_p241_rung.py`). With it, the four reports'
schema-rung register is EMPTY (M04-deeper P238, M05-deeper P239,
M06-deeper P240, M07-deeper P241 — every deeper row landed its own
rung). The dev/demo-posture family stays IGNORED per the owner's
standing instruction:

- **The rung (v1.2.80)**: the NEW `core.filing_break_glass` — the
  EXPLICIT emergency record, SEPARATE from the org policy row (the
  knob is the org's standing posture; the record is the per-incident
  evidence): the required `reason` (the deliberate act's own words),
  the status vocabulary ACTIVE (the TIME-LIMITED grant — the 7-day
  `FILING_BREAK_GLASS_WINDOW_DAYS` window, deliberately shorter than
  every 14-day grace in the repo) / EXPIRED (the lazy sweep) /
  REVOKED (the operator's terminal cancellation), the
  `reviewed_by`/`reviewed_at`/`review_note` INDEPENDENT-review
  stamps (metadata, never a status — use-first-review-after; the org
  has no second reviewer BY CONSTRUCTION). The NEW
  `core.expire_stale_filing_break_glass()` ORG-SCOPED SECURITY
  DEFINER sweeper (the pinned search_path, EXECUTE for the app role
  alone — the §19/p226 doctrine). THREE org-scoped §17b policies
  (SELECT/INSERT/UPDATE — NO DELETE, NO delete grant: immutable
  emergency evidence) + the audit trigger. The census MOVES 44/147
  → 45/150 (one table, three policies — the register's third object
  move); the covered tables 39 → 40. The audit vocabulary gains the
  FOUR lifecycle words (FILING_BREAK_GLASS_CREATED / _USED /
  _REVIEWED / _REVOKED) at every action-CHECK site (the p222
  comma-clean doctrine; no new site) + the append_event whitelist
  gains ('core','filing_break_glass').
- **The P144 read-only doctrine (live-probed, the wave's own
  catch)**: a GET's request-spanning transaction is SET TRANSACTION
  READ ONLY, and the read-only check fires on EVERY DML command —
  inside SECURITY DEFINER functions too. The position read
  therefore COMPUTES a stale ACTIVE record's EXPIRED state and
  writes NOTHING (the compute-only doctrine); the materialising
  sweep runs at the WRITE seams (the create's stale-check, the
  filing gate's grant read, the operator review/revoke). **The
  P240 rider (the same seam class)**: the P240 position read
  carried its sweeper UNCONDITIONALLY — a stale claim + the GET
  would refuse the read-only transaction (the latent 500; it only
  ever passed because no API test carried a stale claim). The rider
  applies the compute-only doctrine to the P240 read — the
  materialising sweep and the uen release keep running at the P240
  write seams (the duplicate gate, the create/PATCH seams, the
  operator shell); every P240 row stays green, the z3 acceptance
  row proves the stale-claim GET answers 200 with the computed
  EXPIRED state.
- **The seams**: the create's honesty gates (the knob must be ON —
  `break_glass_not_required`; the org census must be the sole-filer
  shape — `break_glass_second_filer_available`; one live record per
  org — `break_glass_already_active`; the reason required —
  `break_glass_reason_required`); the filing-gate carve-out (the
  SOLE-FILER strict-knob shape ALONE, the census re-read at filing
  time: an ACTIVE record lets the filing proceed and emits the
  critical FILING_BREAK_GLASS_USED row naming the statutory return;
  without a record the refusal copy names the break-glass seam);
  the count gate (knob OFF, ≥2 filers) and every MFA refusal are
  NEVER break-glass-able (the record substitutes no credential).
- **The payment-seam MFA answer (the register's own question,
  answered YES)**: under `REQUIRE_FILING_MFA` (production ON,
  dev/testing keep the P150 grandfather doctrine) BOTH
  `gst_payment` seams — `pay_return` and `record_allocation` —
  refuse a factor-less PRIVILEGED actor with the typed
  `payment_mfa_required` (money evidence waits for the factor,
  exactly like the return itself; the filing seam keeps its own
  `filing_mfa_required`; the idempotency-first read keeps its
  doctrine — a retried key answers its row before any gate).
- **The API pair**: `GET /api/v1/{org_id}/filing-break-glass/`
  (member-open, the P210 read doctrine — the org's members SEE the
  emergency posture) + `POST` (CanFileGST + the "filing" step-up
  window — the P194 central policy reuses the filing family's own
  scope; one 5-minute window covers create-the-record and
  file-the-return). NO HTTP surface for the review/revocation —
  the operator shell IS the independent-review channel.
- **The operator shell** (the mfa_unlock_totp_device /
  uen_claim_admin convention): `manage.py filing_break_glass_admin`
  with `--review --record <uuid> --note <text> --as-user <operator>
  [--commit]` (the INDEPENDENT review stamps — the audit row names
  the reviewer) and `--revoke --record <uuid> [--reason]
  --as-user <operator> [--commit]` (the grant dies going forward)
  — dry-run by default, `--commit` lands the write, every committed
  action emits its CRITICAL FILING_BREAK_GLASS_REVIEWED /
  FILING_BREAK_GLASS_REVOKED audit row.

## [3.99.73] — 2026-12-17 — P240: the M06-deeper claim-then-verify UEN lifecycle wave (the register's next row — the time-limited reservations, audited dispute/transfer and verified ownership, ADR-P240), closed by the P240 lifecycle family (25 rows across 1 new module — THE SCHEMA RUNG: v1.2.78 → v1.2.79, the census MOVES 43/144 → 44/147, the register's second object move)

The P239 register's remainder named two schema-rung rows; this
wave executes the next one COMPLETELY (the plan:
`docs/REMEDIATION_PLAN_2026-12-17_P240.md`; the session log:
`docs/session_494.md`; the corpus bump:
`scripts/bump_status_corpus_p240.py` + the census re-pin
`scripts/p240_repin_corpus.py` + the vocabulary rider
`scripts/p240_audit_vocab.py` + the rung
`scripts/apply_p240_rung.py`). The last one (M07-deeper the
sole-filer break-glass record) stays REGISTERED — its own
rung+ADR wave:

- **The rung (v1.2.79)**: the NEW `core.uen_claim` — the
  reservation lifecycle's own evidence trail, SEPARATE from the
  org row's identity columns (the statutory identity never
  rewrites; the claim records WHO holds the reservation, WHEN it
  expires, and WHAT evidence verified it): the status vocabulary
  PENDING (the time-limited reservation) / VERIFIED (the standing
  one) / EXPIRED / RELEASED / TRANSFERRED (the audited terminal
  releases), the `expires_at` window, the `supersedes_claim_id`
  transfer chain (the P239 reverses convention — the mistaken
  row's evidence retained, its reservation dropped). The NEW
  `core.release_expired_uen_claims()` SECURITY DEFINER sweeper
  (the pinned search_path — the lazy release must run under the
  app-role RLS server too): every PENDING claim past its window
  flips to EXPIRED and its org's `uen` reservation releases (SET
  NULL — the reservation IS the org row's uen, so the UNIQUE and
  the neutral duplicate gate keep protecting by construction).
  The one-time deactivated-org sweep (LSG11-M04's own live
  evidence — the deactivated probe org still held its UEN). THREE
  org-scoped §17b policies (SELECT/INSERT/UPDATE — NO DELETE, NO
  delete grant: immutable lifecycle evidence, the P239 precedent)
  + the audit trigger + the app-role grant + EXECUTE on the
  sweeper. The census MOVES 43/144 → 44/147 (one table, three
  policies — the register's second object move); the covered
  tables 38 → 39. The audit vocabulary gains the THREE lifecycle
  words (UEN_CLAIM_VERIFIED / UEN_CLAIM_TRANSFERRED /
  UEN_CLAIM_RELEASED) at every action-CHECK site (the p222
  comma-clean doctrine; no new site) + the append_event whitelist
  gains ('core','uen_claim').
- **The claim-then-verify state machine**: creating an org WITH a
  UEN lands a PENDING claim in the same transaction (the
  `UEN_CLAIM_WINDOW_DAYS` setting, default 14 — the P150
  enrolment-grace convention); unverified claims EXPIRE (the
  lazy sweeper materialises the release at the duplicate gate and
  the position read — the freed UEN re-claims WITHOUT database
  edits, the audit's own acceptance line); a VERIFIED claim never
  expires; a LEGACY org (uen set, no claim row) reads LEGACY and
  is never re-released (the P239 legacy-stamp doctrine — every
  existing demo substrate org and e2e journey rides untouched).
- **The seams**: the duplicate gate consults the sweeper FIRST
  (a live PENDING/VERIFIED claim and a LEGACY holding still
  refuse with the SAME P237 neutral copy — the oracle stays
  shut); the deactivation view RELEASES the org's live claim
  (LSG11-M04's "Release the UEN on org deactivation"); the PATCH
  uen change relinquishes the old claim and lands a fresh
  PENDING one (the re-claim rides the same window).
- **The operator path** (the mfa_unlock_totp_device convention:
  the operator shell IS the recovery channel — NO HTTP surface
  for the privileged actions): `manage.py uen_claim_admin` with
  `--verify` (PENDING → VERIFIED with the evidence), `--transfer`
  (the audited dispute/transfer: the holding claim → TRANSFERRED
  with its org's reservation released, the target org's successor
  claim → VERIFIED with the evidence and the supersedes chain),
  `--release` (the explicit release) — all dry-run by default
  with `--commit`, all emitting the CRITICAL
  UEN_CLAIM_VERIFIED/TRANSFERRED/RELEASED audit rows (the P126
  doctrine: an unauditable privileged mutation does not happen).
- **The API**: `GET /api/v1/{org_id}/uen-claim/` — the
  member-open position read (the P210 read doctrine): the honest
  state machine (NONE/LEGACY/PENDING/VERIFIED/EXPIRED/RELEASED/
  TRANSFERRED), the window's days remaining, the evidence, the
  releases. The P237 floor stays green (the neutral duplicate
  copy + the UNIQUE protection unchanged); the API guide carries
  the 3.99.45 statement.
- **The gates**: tests/core/test_uen_claim_lifecycle_p240.py (25
  rows — Leg A the rung, Leg B the lifecycle, Leg C the API +
  command, the P237 floor controls); the full matrix green
  (pytest 4242/4242 · vitest 1316 · tsc 0 · eslint 0 · ruff ×3 0
  · mypy 0/0 + 3432/3432 · rls_smoke 17/17 · e2e 86/86 · the env
  sweep 45/46/0 · the Docker health self-test PASS); the corpus
  re-aimed end-to-end (the manifest + every corpus-truth
  surface).

## [3.99.72] — 2026-12-17 — P239: the M05-deeper settlement-allocation ledger wave (the register's recommended next row — the append-only allocations with idempotency keys, liability/cash reconciliation and controlled corrections, ADR-P239), closed by the P239 ledger family (35 rows across 1 new module — THE SCHEMA RUNG: v1.2.77 → v1.2.78, the census MOVES 42/141 → 43/144, the first object move since P197)

The P238 register's remainder named three schema-rung rows; this
wave executes the recommended one COMPLETELY (the plan:
`docs/REMEDIATION_PLAN_2026-12-17_P239.md`; the session log:
`docs/session_492.md`; the corpus bump:
`scripts/bump_status_corpus_p239.py` + the census re-pin
`scripts/p239_repin_corpus.py` + the rung
`scripts/apply_p239_rung.py`). The last two (M06-deeper the
claim-then-verify lifecycle, M07-deeper the sole-filer break-glass
record) stay REGISTERED — each its own rung+ADR wave:

- **The rung (v1.2.78)**: the NEW append-only
  `gst.settlement_allocation` — SEPARATE from the statutory amounts
  (a ledger write never mutates the boxes or the P149 stamps): the
  idempotency UNIQUE `(return_id, idempotency_key)` (the
  duplicate-retry contract), the PAYMENT/REFUND directions (the
  amount STRICTLY positive — the TYPE carries the sign), the
  POSTED/REVERSED statuses, the `reverses_allocation_id`
  controlled-correction link. The NEW
  `gst.enforce_allocation_append_only` trigger (the DB-level
  immutable-evidence guarantee): DELETE never applies; UPDATE is the
  POSTED→REVERSED flip ONLY (any other column drift refuses); the
  correction INSERT requires a POSTED same-return target. THREE
  org-scoped §17b policies (SELECT/INSERT/UPDATE — NO DELETE, NO
  delete grant: append-only is the doctrine) + the audit trigger +
  the app-role grant. The census MOVES 42/141 → 43/144 (one table,
  three policies — the first object move since P197); the covered
  tables 37 → 38.
- **The reconciliation state machine** (the position read): the
  liability is the FILED Box 8; the settled figure is the signed sum
  of POSTED rows; the states OUTSTANDING → PARTIAL → SETTLED →
  OVERPAID beside NOTHING_PAYABLE / REFUND_PENDING /
  REFUND_PARTIAL / REFUND_RECEIVED — with the IRAS sub-S$5
  disregard at the boundary (iras.gov.sg "Completing GST returns":
  a net GST payable or refundable below S$5 needs no payment or
  refund and is not carried forward — the states NO_PAYMENT_REQUIRED
  and NO_REFUND_MADE carry it, `sub_sgbfive_disregard: true`
  discloses it). The legacy bridge: a pre-rung P149 stamp
  contributes implicitly and is disclosed — never a double count.
- **The seams**: `record_allocation` (the idempotency-first read
  answers the SAME row on a retry; the row lock + the gst_payment
  step-up; the PAYMENT gate requires a positive liability, the
  REFUND gate requires IRAS-side money and refuses beyond it — the
  typed `refund_exceeds_credit`; the correction dispatch flips the
  target REVERSED and appends the replacement in one transaction,
  with the typed `allocation_not_correctable` /
  `correction_type_mismatch` gates; the pay-seam row is not
  ledger-correctable — the amendment flow is its remedy, the P149
  doctrine). `pay_return` KEEPS its one-shot exact contract and
  appends its own ledger row in the same transaction (the
  `pay-seam:{return_id}` key — the two surfaces never diverge);
  on a return whose ledger holds POSTED rows the pay seam answers
  the typed `already_settled_via_allocations` (the stamps would
  double-count). The API pair: `POST …/allocations/` (CanFileGST)
  + `GET …/settlement/` (member-open, the P210 read doctrine).
- **The acceptance evidence** (the reports' own list, to the cent):
  full · partial (500 of 900 → PARTIAL, outstanding 400.00) ·
  under (the next 400 → SETTLED) · over (1000 of 900 → OVERPAID,
  credit 100.00) · refund (the credit refunded → SETTLED; the
  refund position received in full → REFUND_RECEIVED) · sub-S$5
  (a 3.00 liability → NO_PAYMENT_REQUIRED; a −3.00 liability →
  NO_REFUND_MADE) · duplicate-retry (the same key returns the same
  row, one contribution) · concurrent-payment (two keys, both land,
  the sum reconciles) · correction (the mistaken row REVERSED with
  its evidence retained, the replacement POSTED, the position
  re-reads to the cent) — and the P237 floor stays green (the
  one-shot /pay/ contract unchanged).

The matrix on the remediated tree: pytest **4217/4217** (the first
full run surfaced the expected corpus-pin family — 69 rows, the
first census move since P197: the p186-era census ladder pins, the
header/banner family, the docker health/initdb pair, the p187
quantize population 84 → 86, the p214/p225/p228/p234/p91/p110/
p141 doc-truth rows — all re-aimed in-step, the second run green) ·
vitest 1316/1316 · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + the
tests ratchet 3432/3432 (the 35 new rows annotated in-step) ·
rls_smoke 17/17 on the restarted :8001 app-role server · the env
sweep SWEEP OK (44/45/0 + 1/2/0 — zero drift, no new keys); the
census re-pin rides `scripts/p239_repin_corpus.py` (66 live pins
moved with the P239 in-step annotation, the p186 convention).

## [3.99.71] — 2026-12-17 — P238: the M04-deeper compute wave (the register's next row — the F8 auto-include compute + the cross-cancellation straddle family, each with its own ADR: ADR-P238 retires the P111 disclosure freeze for the qualifying class), closed by the P238 auto-include family (11 rows across 1 new module — NO schema rung, v1.2.77 holds, census 42/141)

The P237 register's remainder named four deeper rows; this wave
executes the non-schema one COMPLETELY (the plan:
`docs/REMEDIATION_PLAN_2026-12-17_P238.md`; the session log:
`docs/session_490.md`; the corpus bump:
`scripts/bump_status_corpus_p238.py`). The last three (M05-deeper the
allocation ledger, M06-deeper the claim-then-verify lifecycle,
M07-deeper the sole-filer break-glass record) stay REGISTERED — each
its own schema-rung wave:

- **M04-deeper — the auto-include compute (ADR-P238)**: at the
  `generate_f5` seam, an F8 whose qualifying claimed-or-acquired
  conjunct OMV exceeds S$10,000 (neither the going-concern exception
  nor the explicit-none declaration standing) derives the deemed
  supply into the statutory boxes itself — Box 1 += the OMV, Box 6 +=
  the cents-quantized ROUND_HALF_UP 9% output tax, Boxes 4/8
  re-derived, the 18/20 pair re-run through the shared IGDS gate.
  Placement sits AFTER the apportionment (the deemed supply rides
  Boxes 1/6 directly per the IRAS box rule; the reg-28/para-7.2 bases
  stay on the trading-period figures). The double-count is closed by
  construction: every recompute re-reads the base boxes fresh from
  the documents and re-adds the deemed supply exactly once. The P237
  file-time gate stays as the override path's backstop; the
  operator's journey simplifies (compute → review → file WITHOUT
  manual box overrides — the audit's own remedy shape).
- **The straddle family** (LSG13-M01's acceptance evidence): the
  segment's own trading supplies and the deemed supply coexist in the
  same boxes without double-count or loss — the exact-boxes rows
  (S$2,000 + S$180 GST segment supplies beside the S$10,000.01 +
  S$900.00 deemed supply → Box 1 12,000.01, Box 6 1,080.00); the
  threshold boundary (exactly S$10,000.00 → no auto-include, the
  "exceeds" doctrine); the mixed history (the unclaimed class never
  enters); the exception-after-compute drop (the flags re-read every
  compute); the FILED immutability.
- **The checklist read-surface honesty**: a COMPUTED F8 whose schedule
  routes reads the auto-include detail (the compute carried the
  deemed supply — verify at review), never the stale "route … at
  filing" manual-override copy; the fresh-DRAFT copy stays (the p189
  pin); the routed done-flag stays FILED-only (the evidence doctrine).
- The RetainedAsset model docstring re-aimed to the ADR-P238 doctrine
  (the P111 freeze retired for the qualifying class alone); the p187
  quantize population re-pinned 82 → 84 in-step (the compute seam's
  deemed-supply tax + the checklist's routed detail figure, both
  cents-quantized ROUND_HALF_UP).

The matrix on the remediated tree: pytest **4182/4182** (the first
full run surfaced the expected corpus-pin family — the poster
schema/sprint surfaces, the p228 poster-foot pin, and the p187
quantize population; all re-aimed in-step, the second run green) ·
vitest 1316/1316 · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + the
tests ratchet 3432/3432 (the 11 new rows annotated in-step) ·
rls_smoke 17/17 · e2e:full 86/86 (the 35th consecutive mobile-nav
live proof, NO TailwindCSS v4 bug) · the env sweep SWEEP OK · the
Docker health self-test PASS; the live-DB probe ALL GREEN on both
DBs (census HOLDS 42/141 — no rung). The corpus bump: backend 4171 →
**4182**, web holds **1316**, e2e holds **86**, badge **5584**; every
corpus-truth surface re-aimed (AGENTS 3.99.71, CLAUDE 2.158.0, PAD
3.99.71, the README badge + Backend Suite row, the API guide 3.99.43
— the auto-include statement PREPENDED to the version ladder, the
poster counts + stat-note + meta, the runner expect-lines, the
z-summary addendum, the z-sandbox SKILL target sentence, the
dev-sandbox SKILL header, the Hostinger skill figures + the p110
arithmetic, TESTING.md tail, DEPLOYMENT §7's expected-output comment).


## [3.99.70] — 2026-12-17 — P237: the register-execution wave (the standing register's M04–M07 + W11, the owner's instruction, each at the audit-recommended minimum: the stale-DRAFT-F7 gate order + the F8 retained-asset exact-box gate + the settlement reconciliation floor + the neutral duplicate-UEN copy + the REQUIRE_FILING_MFA production default), closed by the P237 gate family (29 gate rows + controls across 5 new modules — NO schema rung, v1.2.77 holds, census 42/141)

The standing register's five deferred statutory rows, executed at the
minimum the 2026-12-17 reports themselves name as the floor (the plan:
`docs/REMEDIATION_PLAN_2026-12-17_P237.md`; the session log:
`docs/session_488.md`; the corpus bump:
`scripts/bump_status_corpus_p237.py`). Every leg is a service-layer
typed gate or a settings flag — NO schema rung (v1.2.77 holds, the
census HOLDS 42/141 on both live DBs):

- **W11 — the stale-DRAFT-F7 gate order** (the P235 register's own
  wrinkle): `file_return`'s `f7_request_expired` gate now precedes
  the generic "compute the return first" raise (after the
  FILED/AMENDED and EXPIRED branches, for every unfiled status) — a
  DRAFT F7 past its window answers the expiry truth, never a
  compute-a-deleted-request remedy.
- **M04 — the F8 retained-asset exact-box gate** (LSG13-M01 /
  LSG15-M05): `retained_asset_boxes_incomplete` at file time — a
  qualifying claimed-or-acquired OMV above S$10,000 (no going-concern
  exception, no explicit-none) must route through Box 1 (≥ the OMV)
  and Box 6 (≥ the 9% output tax quantized to cents); over-statement
  stays fileable (the period's own supplies); the exception and
  explicit-zero paths file unchanged. The auto-include compute and
  the cross-cancellation straddle family stay REGISTERED.
- **M05 — the settlement reconciliation floor** (LSG11-M08 /
  LSG13-M02 / LSG14-M05 / LSG15-M06): `pay_return` reconciles the
  tendered amount to the FILED Box-8 liability — `settlement_amount_mismatch`
  (both numbers in the refusal) on a mismatch; `nothing_payable` on a
  zero or refund-position row. The append-only allocation ledger
  (partial/over/refund, idempotency keys, controlled corrections)
  stays REGISTERED.
- **M06 — the neutral duplicate-UEN copy** (LSG11-M04 / LSG13-M04 /
  LSG14-M04 / LSG15-M08): the existence-oracle disclosure ("An
  organisation with this UEN already exists.") retired on all three
  sites (the serializer guard, the create service's and the PATCH
  view's IntegrityError fallbacks) — one neutral copy ("verified
  entity ownership is required"); the duplicate protection unchanged.
  The claim-then-verify lifecycle stays REGISTERED.
- **M07 — the REQUIRE_FILING_MFA production default** (LSG11-M05 /
  LSG13-M05 / LSG14-M02 / LSG15-M09): the deployment-profile flag —
  production defaults ON (a factor-less PRIVILEGED filer refuses with
  the typed `filing_mfa_required` even inside the enrolment grace);
  the dev/testing profiles keep the base default OFF (the P150
  grandfather doctrine the e2e bootstrap journey rides; the z_sandbox
  dev/demo mirror untouched per the owner's standing instruction).
  Four-eyes default-on-at-two-filers: verified held (the P154
  count-based gate). The sole-filer break-glass record stays
  REGISTERED.

The gate family: `tests/gst/test_stale_draft_f7_order_p237.py` (3
rows) · `tests/gst/test_f8_exact_box_gate_p237.py` (9) ·
`tests/gst/test_settlement_reconciliation_p237.py` (6) ·
`tests/core/test_uen_neutral_duplicate_p237.py` (5) ·
`tests/gst/test_filing_mfa_required_p237.py` (6) — backend 4142 →
**4171**, web holds **1316**, e2e holds **86**, badge **5573**. The
P232 b4 fixture re-pinned to the routed-boxes contract (in-step);
the p187 quantize population re-pinned 81 → 82 (the M04 gate's one
production site, in-step); the corpus surfaces re-aimed
(`scripts/bump_status_corpus_p237.py`); the `.env.example` gains the
`REQUIRE_FILING_MFA` row (the sweep reads 44/45/0 — zero drift).

## [3.99.69] — 2026-12-17 — P236: the DB-invariant backstop and truth-surface wave (the FOUR 2026-12-17 independent audit reports reconciled finding-by-finding: the journal trio's DB backstops [schema rung v1.2.77] + the reporting FX base-currency basis + the tax-code PATCH strictness + the cold-login mfa_locked UI truth), closed by the P236 gate family (16 gate rows + 9 controls across 5 new modules)

The four independent audit reports (`docs/Independent_Code_Review_Audit_Report_2026-12-17_{1,2,3,4}.md`
— the LSG11/LSG13/LSG14/LSG15 series, all against the same `a19e9a7e`
live build) read in full and re-validated finding-by-finding against
the source tree, the live dev stack, and the live database — every
finding carries a recorded disposition in the plan
(`docs/REMEDIATION_PLAN_2026-12-17_P236.md`; the session log:
`docs/session_477.md`): **5 CONFIRMED-and-fixed** (the V1 reporting
FX basis, the V2/V3/V4 journal DB-backstop trio, the V5 tax-code
PATCH silent-drop, the V6 cold-login mfa_locked masking, the V11
health build_sha shape), **4 REFUTED with evidence** (the sessions
`is_current` cookie-contract live proof, the `limit=abc` typed-400
live proof, the PUBLIC-EXECUTE definer census answering 0 on both
DBs, the chk_box18/20 all-zero escape documented-by-design), **13
dev/demo-posture findings IGNORED** per the owner's standing
instruction (the z_sandbox tunnel mirror is the INTENTIONAL
dev/demo environment), the statutory big-ticket rows stay
REGISTERED (M04-M07 + W11), and the mobile-nav verdict stays CLEAN
(the Tailwind v4 `translate` fix rides `shell.tsx`; the e2e leg
re-proves it live — the 27th consecutive proof). Schema rung
**v1.2.77** (the trigger-body rung: the journal trio's DB backstops;
the census HOLDS at 42/141 — no tables, no columns, no policies).
THREE consumer-visible changes:

- **The journal trio's DB backstops land (the v1.2.77 rung —
  V2/V3/V4).** `journal.validate_balance` gains TWO arms: the
  per-line base-vs-transaction consistency check (base must equal
  round(transaction × rate, 4) per line — a zeroed-base line is
  refused at COMMIT) and the per-(entry, currency)
  transaction-balance arm (a one-sided TRANSACTION-currency line
  pair with zeroed base columns — the audit reports' live repro —
  is refused with the typed UNBALANCED message naming the
  currency); the NEW `journal.enforce_period_date_window` BEFORE
  INSERT OR UPDATE trigger refuses an entry dated outside its
  fiscal period's [start_date, end_date] window (the service layer
  always gated this — the DB backstop is the P234/P235
  belt-and-braces doctrine); the NEW `journal.force_posting_txid`
  BEFORE INSERT trigger coerces any client-supplied `posting_txid`
  to `txid_current()` (the forged-lineage class dies at INSERT; the
  DEFAULT's honest value is byte-identical). The P226 sentinel
  control is REDESIGNED (b3d): the sentinel 0 becomes a
  BACKFILL-ONLY artifact forged via `session_replication_role =
  replica` — the exact posture an upgraded legacy DB carries. The
  file-truth riders: the END banner re-pinned (it had drifted to
  v1.2.75 while the top read v1.2.76) and the `\set ON_ERROR_STOP
  on` header lands after the guard comment block (a plain `psql -f`
  load now STOPS at the PG ≥ 16 guard's refusal instead of
  continuing past it — the V8 fail-closed hygiene row).
- **The financial reports aggregate the BASE-currency columns (V1 —
  the LSG11-M01/LSG15-M04 finding).** The P&L, the Balance Sheet
  (line items AND section totals), and `get_account_balance`
  switched `F("credit")-F("debit")` → `F("base_credit")-F("base_debit")`
  (and the mirrored debit forms) — the P98/M-04 convention the
  trial balance already carried, applied to the four surfaces it
  missed. An FX book (rate ≠ 1) now reports the true base figures
  under the base-currency label (a USD 100.00 line at rate 1.35
  answers SGD 135.00, never the 100.00 transaction figure the
  pre-P236 surfaces published); SGD-only books are byte-identical
  (rate 1 ⇒ base == transaction per line).
- **The tax-code PATCH goes strict (V5 — the LSG14-M01 finding).**
  The statutory family (`code`, `f5_supply_box`, `f5_purchase_box`,
  `f5_tax_box`, `is_gst_charged`, `effective_from`, `effective_to`,
  `is_input`, `is_output`) is DECLARED on `TaxCodeUpdateSerializer`
  as typed pass-through fields — a PATCH carrying a statutory field
  the old serializer silently dropped (200, field gone, `updated_at`
  bumped on nothing) now answers the typed 400
  `statutory_field_immutable` (the P226 service-seam guard
  adjudicates each: the changed value refuses, the identical value
  passes); `code` joins `STATUTORY_FIELDS`; an ALL-no-op PATCH no
  longer writes (the `save()` skip — `updated_at` stays put);
  `name`/`description`/`is_active` remain editable.

Plus the UI-truth and provenance pair: the login form renders the
`mfa_locked` lockout notice on the COLD form too (V6 — the mfaStep
gate masked it behind the generic invalid-credentials copy; the
backend's locked-first order was already correct), and the health
body's ungated `build_sha` shortens to the 8-char form when
`LEDGERSG_BUILD_SHA` is injected (V11 — the detail-gated body keeps
the FULL SHA); the PAD/AGENTS early-summary rows re-aim at the
42-object census (V10 — the "33 Tables + 1 View" drift); the
transitive `node-semver` ReDoS advisory closed pre-plan by
`npm audit fix` (V9 — dev-only, vitest re-run green post-fix).

The fallout family (the legacy fixtures the new backstops exposed):
the P224 t11/t13 probes' `current_date` entries re-dated inside
their Jan-2024 periods (a 2026 date against a 2024 period was never
a legal shape — the window backstop now refuses it first), the
P47/P48/dashboard old-model fixtures' zeroed-base lines gain their
explicit base columns (rate 1 ⇒ base = transaction; the per-line
consistency arm refused them at `SET CONSTRAINTS ALL IMMEDIATE`),
the version-pin sweep's five stragglers re-aimed (p183's DDL gate,
p160's header rung, p216's three needles — v1.2.76 → v1.2.77), the
corpus count surfaces the bump script missed re-aimed (the AGENTS/
PAD Test Breakdown tables 1314/4117/5,517 → 1316/4142/5,544, the
CLAUDE Database row, the docker runner's web expect-line + the
docker README's Expected-suite-totals row, the poster's meta
description), the p207 sweep-note window widens 28000 → 32000 (the
P215 note measured at byte 29016 with the P214 at 29859), the two
new gate modules' imports moved into TYPE_CHECKING blocks (the bare
ruff gate's TC001/TC003 findings — the P160 honesty row), and the
LOST 3.99.67 ENTRY HEADER RESTORED (the P235 commit's CHANGELOG
edit had replaced the P234 header line instead of inserting above
it — the body below is byte-identical to `1bb809c6`).

The corpus bump: `scripts/bump_status_corpus_p236.py` (backend
4117 → 4142 [+25], web_unit 1314 → 1316 [161 files], badge 5517 →
5544; the manifest's wave P236, session_log session_477). API
guide 3.99.41 (the version chain + the tax-code PATCH contract
row). The .env.example family re-proven (the env sweep SWEEP OK —
no new env vars this wave). The final matrix: pytest 4142/4142 (the
certification re-run ×2) · vitest 1316/1316 (161 files) · tsc 0 ·
eslint 0 · ruff ×3 0 · mypy product 0/0 + the tests-tree ratchet
3432/3432 · rls_smoke 17/17 as ledgersg_app on :8001 · e2e:full
86/86 (mobile-nav 17/17 — the 27TH consecutive live proof, NO
TailwindCSS v4 bug) · census HOLDS 42/141 on both DBs · schema
v1.2.77 applied on both live DBs (the three trigger bodies +
both banners + the ON_ERROR_STOP header; the three-body identity
§10d/§11c + the rung section + `scripts/apply_p236_rung.py`).

## [3.99.68] — 2026-12-17 — P235: the tombstone-backstop and ratchet-truth wave (the session's own fresh-eyes audit over P234: the remedy-truth sweep's two missed seams closed + the EXPIRED tombstone's missing DB backstop + the tests-tree mypy ratchet's +123 drift closed — the register's head row), closed by the P235 gate family (17 rows)

This session's own fresh-eyes audit of the P234 changes (two
read-only legs — one walking the P234 statutory seam at source with
live DB probes and re-executing the 19 gate rows, one re-walking the
~30 corpus surfaces + the env-example parity + the frontend
mobile-nav/Tailwind v4 posture + the three independent audit reports
re-validated finding-by-finding — plus the operator's source
verification; the plan:
`docs/REMEDIATION_PLAN_2026-12-17_P235.md`; the session log:
`docs/session_475.md`). Schema rung **v1.2.76** (the trigger-body
rung: the EXPIRED tombstone's DB-level terminality; the census HOLDS
at 42/141 — no tables, no policies). FOUR consumer-visible changes:

- **The EXPIRED tombstone's terminality is enforced at the DB level
  (the v1.2.76 rung — the W3 finding).** The §11e immutability
  trigger guarded FILED/AMENDED only: any UPDATE on a retired
  tombstone passed every arm (the service gates were the only
  defense) and a direct DELETE erased the revision history the
  retirement code's own doctrine preserves. The DELETE arm widens
  with the tombstone's own message and a new UPDATE arm refuses
  `OLD.status = 'EXPIRED'` outright — the retired row never
  recomputes, never extends, never files, never declares, never
  pays. The retirement write itself is untouched (the guard reads
  OLD — the row being retired is still DRAFT/COMPUTED/REVIEWED at
  the write); the successor F7 mint is an INSERT; every EXPIRED
  test fixture is an INSERT (verified — the widening is safe by
  construction). The three bodies in step: §11e, the P235 rung
  section, and `scripts/apply_p235_rung.py` (applied to both live
  DBs; the p234 n5 pin re-aimed at the new script, the P233
  moved-forward convention).
- **The remedy-truth sweep's two missed seams close (W1/W2).**
  `pay_return`'s non-FILED refusal told an EXPIRED row to "file the
  return first" — a dead path post-P234 (`file_return` refuses the
  tombstone with `return_expired_unfileable`); the seam branches
  EXPIRED to its own typed `return_expired_unpayable` naming the
  FILED statutory record as the pay seam (and the generic branch's
  URL gains the `/api/v1/{org_id}` prefix every other seam message
  carries). `declare_incidental_exempt`'s immutable window refused
  only FILED/AMENDED — a computed-then-expired F7 with a live
  box3-minus-reg33 pool ADMITTED the reg 29(3) write (the
  terminality violation); the seam branches EXPIRED to its own
  typed `return_expired_undeclarable` BEFORE the pool check (the
  pool copy's "Declare after computing" is a dead path on a
  tombstone — `generate_f5` refuses EXPIRED post-P233).
- **The P234 EXPIRED copies name the FILED/AMENDED record (W8).**
  `request_f7` accepts FILED **or AMENDED** sources; the copies
  said "the period's FILED record" — one remedy named where two
  exist. Both seams widen (the r1/r2 contracts otherwise
  unchanged).
- **The tests-tree mypy ratchet's +123 drift is CLOSED — the
  register's head row (W4/W5), and the gate becomes a standing
  pytest row.** The P203 tree measured exactly 3441 (the pin was
  honest); the drift was purely the post-P204 modules (+124/−1
  across 35 files, fully mapped by a (file, message) multiset
  diff). The annotation slice fixed every added finding honestly
  (real types per the P199 doctrine — helpers annotated at the
  definition, `fetchone()` narrowed by assertion, generics
  parametrised, middleware dummies made to conform, stale ignores
  deleted); the pin re-pins DOWNWARD 3441 → 3432 (the shrink
  headroom zero — the drift can never silently re-inflate), and
  the ratchet itself joins the suite as a standing pytest row (the
  "carried, not measured" failure mode — 31 waves of claims that
  were never run — dies structurally). The false-green "3441/3441
  (tests)" cells on the three status headers re-aim at the honest
  manifest-pinned count (the corpus gate now enforces it).

The gates: `tests/gst/test_tombstone_seams_p235.py` (6 rows),
`tests/security/test_tombstone_backstop_p235.py` (5 rows),
`tests/security/test_mypy_slice_p235.py` (2 rows),
`tests/security/test_corpus_pins_p235.py` (4 rows) — 13 RED first,
then GREEN; the mypy slice verified by the ratchet itself (0 added
findings remaining vs the P203 baseline). The corpus bump:
`scripts/bump_status_corpus_p235.py` (backend 4100 → 4117, badge
5500 → 5517; the manifest gains `mypy_tests` 3432, `wave` P235 and
`session_log` session_475 — the c-rows pin the headers' mypy cell,
the ruff ×3 convention, the z-summary pointer and the wave label).

## [3.99.67] — 2026-12-16 — P234: the remedy-truth and env-parity wave (the session's own fresh-eyes audit over P233: the EXPIRED tombstone's dead-end remedy copy at two seams closed + the create-f8 race catch narrowed to the P219 doctrine + the route/rung pin gaps + the env-parity family), closed by the P234 gate family (19 rows)

*(the entry header restored this wave — the P235 commit's CHANGELOG
edit inserted the 3.99.68 body above this entry's body but replaced
this header line instead of keeping it; the body below is the
original 3.99.67 text, byte-identical to `1bb809c6`)*

This session's own fresh-eyes audit of the P233 changes (two
read-only legs — one walking the P233 statutory seam at source
with live DB probes, one re-walking the ~30 corpus surfaces + the
env-example parity + the frontend mobile-nav/Tailwind v4 posture —
plus the operator's source verification; the plan:
`docs/REMEDIATION_PLAN_2026-12-16_P234.md`; the session log:
`docs/session_473.md`). **NO schema rung this wave** (v1.2.75
holds; the census HOLDS 42/141). FOUR consumer-visible changes:

- **The EXPIRED tombstone's refusals name the honest remedy (the
  P233 closure's copy residue).** P233 made the tombstone terminal
  at every seam, but the refusals the closure left behind
  advertised DEAD ENDS: `generate_f5`'s widened gate reused the
  FILED/AMENDED message verbatim ("Use the amendment flow to
  correct it" — but `request_f7` on the EXPIRED row itself
  refuses: the source must be FILED/AMENDED; the tombstone was
  never filed), and `file_return`'s generic branch told an EXPIRED
  row to "compute the return first" — a path that dead-ends at the
  immutable refusal post-P233 (the exact remedy-chain residue
  class the P233 Z1 finding condemned, on the file seam). Both
  seams branch EXPIRED to its OWN typed refusal —
  `return_expired_immutable` (the compute seam) and
  `return_expired_unfileable` (the file seam) — whose copy names
  the successor F7 as the period's live request and the
  fresh-request path on the FILED source. The FILED/AMENDED
  contracts ride unchanged (the r3/r4 controls).
- **The create-f8 race catch narrows to the DDL's own violation
  (the P219 doctrine).** The P233 catch was a BARE
  `except IntegrityError` → re-read → return winner; a NON-unique
  violation on the insert (a CHECK/NOT-NULL/FK class) coinciding
  with a concurrently-committed F8 would answer a WRONG 201 "race
  won", masking a genuine failure. The catch now matches
  SQLSTATE 23505 + `uq_gst_return_f5_f8_period` exactly (the
  `_integrity_error_is_f8_period_race` helper, the
  `_integrity_error_is_retained_asset_duplicate` pattern 60 lines
  away): the race class returns the winner, every other violation
  surfaces the honest typed `f8_create_refused` refusal carrying
  the constraint's own name.
- **The retained-asset declaration window widens to the
  tombstone.** `_get_f8_for_declaration`'s immutable window
  refused only FILED/AMENDED — an EXPIRED-status F8 (no production
  seam mints one; the retirement is F7-only) would have passed the
  schedule/declaration window. The window widens to
  `("FILED", "AMENDED", "EXPIRED")` — the P233 widen's straggler
  (defense-in-depth, ORM-pinned like every immutable-window row).
- **The webauthn rate-limit pair becomes LIVE env knobs (the
  P215/CR default-parity shape).** `apps/backend/.env.example`
  documented `WEBAUTHN_RATELIMIT_IP`/`_USER` but the settings
  HARDCODED the values — the rows did nothing. Both profiles now
  wire the pair through `config()` with today's literals as the
  defaults (env unset: byte-identical values, the canonical/CI/
  docker behaviour unchanged by construction; the template rows
  carry the DEV-relaxed values the copied `.env` always resolved
  — the template's own DEBUG=true convention). Pinned by the
  `tests/security/test_env_seams_p234.py` suite (the p215/CR
  pattern: source pin + chain-aware parity subprocesses + the
  honour proof).

The env-parity family (the owner's standing
`.env.example`-matches-the-codebase deliverable): the root
`.env.example` index map REGAINED the nine P134-P193 backend vars
it had drifted below the app template (`MFA_ENCRYPTION_KEY` +
`_PREVIOUS`, the `BREACH_*` corpus trio, `HEALTH_DETAIL_TOKEN`,
`TRUSTED_PROXIES`, the `WEBAUTHN_RP_ID`/`_ORIGIN` pair) + the web
template's e2e section gained the three tooling vars the runner
reads (`E2E_BACKEND_LOG`, `E2E_FORCED_RESET_EMAIL`,
`E2E_FORCED_RESET_PASSWORD` — the P141/P199-era additions). The
pin coverage: the `f8_degenerate_segment` route-level 400 envelope
(the P233 service rows never pinned it), the rung script's
trigger-body identity (§11e vs `scripts/apply_p233_rung.py` — the
hand-run mechanical diff becomes a standing row), and four more
corpus surfaces join the pinned set (DEPLOYMENT §9's e2e row, the
z-sandbox SKILL target sentence, the web template's e2e header,
the root index's completeness — the p234 corpus-pins gate).

## [3.99.66] — 2026-12-16 — P233: the terminality-and-truth wave (the session's own fresh-eyes audit over P232: the EXPIRED-tombstone resurrection closed + the F8 segment/race/lock hygiene + the literal-prefix trigger rung + the unpinned-corpus gate), closed by the P233 gate family (20 rows)

This session's own fresh-eyes audit of the P232 changes (two
read-only legs — one walking the F8/F7 statutory seam at source
with live DB probes, one re-walking the ~30 corpus surfaces + the
frontend mobile-nav/Tailwind v4 posture — plus the operator's
source verification; the plan:
`docs/REMEDIATION_PLAN_2026-12-16_P233.md`; the session log:
`docs/session_471.md`). Schema rung **v1.2.75** (the trigger's
literal-prefix hardening; the census HOLDS 42/141). FIVE
consumer-visible changes:

- **The EXPIRED tombstone is terminal at EVERY seam.** The P232
  retirement ("never a resurrection path") was enforceable only at
  `file_return` — `generate_f5`'s immutable family refused
  FILED/AMENDED but let an EXPIRED row through the force branch
  (`force_recalculate=true` → `status="COMPUTED"`), and the P232
  remedy chain itself advertised the path ("compute the return
  first" → "use force_recalculate"). With a successor minted (the
  normal post-retirement state) the resurrection UPDATE violated
  `uq_gst_return_f7_active` as an unhandled 500; without one, the
  whole un-death chain (force-compute → extend → file) walked. The
  immutable family widens to `("FILED", "AMENDED", "EXPIRED")` —
  the successor F7 is the period's live request.
- **The F8 degenerate segment refuses typed.** The empty-segment
  clamp fired only on `segment_start > dereg` (strict): a same-day
  registration (`gst_reg_date == gst_dereg_date`) or a last FILED
  F5 ending `dereg − 1 day` derived a one-day period that
  `chk_return_dates` refuses — the raw IntegrityError 500 (the
  audit's finding), and the SAME off-by-one lived in the rederive
  seam (`_rederive_f8_segment_if_stale` — an F5 filed under a live
  F8 500ed the F5's own filing transaction). Both closed: the
  create answers the typed 400 `f8_degenerate_segment` (the
  operator's remedy: the dates, or the last return's correction);
  the rederive clamp widens to `>=` (the degenerate tail skips the
  save via the boundary continue — the honest no-op).
- **The create-f8 race answers with the winner.** The
  filter-then-create was not serialized: a concurrent double-POST
  answered one 201 and one 500 (the partial unique
  `uq_gst_return_f5_f8_period` was exactly the backstop — no
  corruption). The create now wraps in a savepoint, catches the
  unique violation, re-reads, and returns the WINNER's row (the
  201 both callers see — never the transient 500).
- **The declaration/schedule gate locks.** The P232
  staleness-closure void decision read an UNLOCKED row — a
  declaration committed between the read and the asset insert was
  never voided (the TOCTOU: a contradictory declaration could
  reach FILED via deliberately interleaved requests).
  `_get_f8_for_declaration` takes `select_for_update` (the
  `file_return` lock's own doctrine, one seam up).
- **The trigger's append-only evidence clause is LITERALLY
  append-only (schema rung v1.2.75).** The v1.2.74 notes test
  (`NEW.notes LIKE (COALESCE(OLD.notes,'') || '%')`) treated a
  wildcard character inside the HISTORICAL notes (operator override
  text lands in notes at filing) as a pattern wildcard — a rewrite
  of the wildcard region passed. The literal prefix test
  (`left(NEW.notes, length(COALESCE(OLD.notes,''))) IS NOT
  DISTINCT FROM COALESCE(OLD.notes,'')`) refuses any rewrite; the
  NULL→text introduction stays sanctioned (the zero-length prefix
  — the service stamp's own zero-notes shape, previously a `'%'`
  pattern accident, now an explicit argument). The P232 rung's
  re-application site moved forward to the P233 rung (the p228
  identical-bodies invariant holds: §11e + the LATEST rung).

Plus the unpinned-corpus re-aim (the AUDIT-2 surface-by-surface
walk: the README breakdown rows' P183-era figures, the README exec
block's P73/P83-era figures, the setup-SKILL header, the Hostinger
arithmetic line, the AGENTS/PAD version cells) — and the standing
gate `tests/security/test_corpus_pins_p233.py` (5 rows) that pins
them all to the manifest: the drift class dies. The M04 deeper
pieces (exact-box compute, cross-cancellation supplies), M05
(payment reconciliation), M06 (UEN verification), M07 (governance
defaults) stay REGISTERED — each its own rung+ADR wave. The
dev/demo posture family stays IGNORED per the owner's standing
instruction.

## [3.99.65] — 2026-12-16 — P232: the F8-creation-route wave (the register's head statutory item LSG9-M04 — the publicly-unreachable final return + the filing-completeness gate + the P231-regression repairs: the AMENDED-source stamp crash, the expired-request retirement, the extension validation), closed by the P232 gate family (24 rows)

This session's own fresh-eyes audit of the P231 changes (two
read-only legs — one runtime-probing the F7 seam, one re-walking the
corpus + scoping the F8 route — plus the operator's source
verification; the plan:
`docs/REMEDIATION_PLAN_2026-12-16_P232.md`; the session log:
`docs/session_469.md`; the design record:
`docs/ADR-P232-F8-creation-route.md`). Schema rung **v1.2.74** (the
trigger's evidence-append clause + the 'EXPIRED' status widening +
the fresh-install FK dedup; the census HOLDS 42/141). FIVE
consumer-visible changes:

- **The public F8 creation route (LSG9-M04's headline).**
  `POST /api/v1/{org_id}/gst/returns/create-f8/` — the
  deregistration journey's own statutory step, previously
  externally unreachable (`create_f8_final` was test-only). The
  route carries the F8 family's permission posture
  (`CanFileGST`), an empty request body (the segment derives from
  the org's filing record), and the `gst_registration` step-up
  gate — the org toggle and the final return's creation share the
  ONE ceremony (the P218 scope-stamping doctrine).
- **The filing-completeness gate.** `file_return` refuses an F8
  whose retained-asset declaration is unresolved with the typed
  400 `retained_assets_undeclared` — the audit's acceptance line:
  "require explicit zero/exception declaration or complete
  schedule … unresolved declarations cannot file." The
  schedule-mutation staleness closure: `add`/`remove_
  retained_asset` VOID any standing declaration (the certification
  dies with the evidence it certified); the re-declare is the
  remedy.
- **The amend-then-F7 lifecycle files again (the session's HIGH
  regression, runtime-confirmed).** Filing an F7 whose source is
  already AMENDED previously died as an unhandled 500 (the §11e
  immutability trigger refused the AMENDED→AMENDED evidence
  append); the v1.2.74 trigger sanctions the append-only evidence
  write (notes + the declaration's amendments array, status
  unchanged), and the stamp records the HONEST
  `previous_status: "AMENDED"`.
- **The expired-request retirement (the IRAS deleted-request
  semantics).** A re-request after the 14-day window closes now
  retires the dead request (status `'EXPIRED'` — a new tombstone
  status, the revision history preserved, never a row DELETE) and
  mints the SUCCESSOR with a fresh window; the
  `f7_request_expired` refusal's "request a fresh F7" remedy is
  finally TRUE.
- **The extension validation + the seam hygiene.**
  `extend-f7-deadline` refuses a PAST deadline (the typed
  `invalid_deadline` — a backdated write is a brick, not an
  extension); the tenant middleware's cutoff pin now covers the
  session-authenticated early-return path (a post-epoch
  revocation stamp → ANONYMOUS, fail-closed); the detail
  serializer's lineage triple is read-only by construction; fresh
  installs land ONE FK on `source_return_id` (the named
  `fk_gst_return_source_return`, `ON DELETE SET NULL` — the
  CREATE TABLE's inline REFERENCES is gone).

The M04 deeper pieces (the retained-asset exact-box compute into
Boxes 1/6, the cross-cancellation supplies, the
outstanding-payments gate) + M05 (payment reconciliation) + M06
(UEN) + M07 (governance defaults) stay REGISTERED — each its own
rung+ADR wave. The dev/demo posture family stays IGNORED per the
owner's standing instruction.

## [3.99.64] — 2026-12-16 — P231: the F7-supersession wave (the register's first statutory redesign — the amendment-request lifecycle: source lineage, successive supersession, the 14-day expiry + the auditor extension), closed by the P231 gate family (19 rows)

This session's own fresh-eyes audit of the P230 changes (two
read-only legs + the operator's source verification + the live
baseline's own find; the plan:
`docs/REMEDIATION_PLAN_2026-12-16_P231.md`; the session log:
`docs/session_467.md`; the design record:
`docs/ADR-P231-F7-supersession.md`). Schema rung **v1.2.73**. FIVE
consumer-visible changes:

- **The successive-supersession contract (LSG9-M03's headline).**
  `POST /api/v1/{org_id}/gst/returns/{return_id}/request-f7/` now
  mints a SUCCESSOR F7 when the period's previous F7 is terminal
  (FILED/AMENDED) — never reuses the terminal UUID (the audit's live
  reproduction: a second request returned the already-FILED row);
  returns the existing ACTIVE draft while one is open (the
  idempotence, now active-only); and REFUSES a stale source with the
  typed 400 `stale_f7_source` (the named return is not the period's
  latest filing — the lineage tracks myTax's latest F5/F7/F8).
- **The lineage triple on every return detail read:**
  `source_return_id` (the FILED record this F7 corrects), 
  `requested_at` (the request clock's anchor), `revision_no` (the
  period's F7 sequence — F5→F7→F7 produces revisions 1 and 2 as
  DISTINCT linked records). NULL = a pre-rung row.
- **The 14-day request expiry.** IRAS deletes an F7 request not
  submitted within 14 days: filing an F7 whose `filing_due_date` is
  before today answers the typed 400 `f7_request_expired` (filing ON
  the due date passes). The auditor exception is its own seam:
  **`POST /api/v1/{org_id}/gst/returns/{return_id}/extend-f7-deadline/`**
  (CanFileGST; `{new_deadline, reason}` — the correspondence evidence
  ≥10 chars; ACTIVE F7s only) records the IRAS officer's different
  deadline BEFORE filing.
- **The supersession stamping.** Filing an F7 marks its SOURCE return
  AMENDED in the same transaction (the status, the notes line, the
  declaration's amendments entry naming the F7 — the amend_return
  shape). The corrected record never keeps a bare FILED status.
- **The proposal + confirm trail source ANY filed type.** The F7
  proposal (`GET .../f7-proposal/`) and the filing's confirm trail
  now resolve the F8→F7 and F7→F7 lineages (the F7's own
  `source_return_id` first; the legacy fallback is the period's
  latest filed return of ANY type — the F5-centred `.first()` is
  gone).
- The seam-hardening set rides along: the refresh rotation re-reads
  the cutoff immediately before the successor mint (the row-read→mint
  TOCTOU window closes to the mint span); the tenant middleware pins
  the cutoff in-process too (a pre-cutoff token is anonymous before
  any RLS GUC); the flake-closure family extends to the TOTP-arm
  harnesses (the p173/p174/p179 reorders + the p139 register-journey
  re-mint — the baseline run's own live find).

Pinned shut by `tests/gst/test_f7_supersession_p231.py` (15 rows) +
`tests/security/test_seam_hardening_p231.py` (4 rows): 16 RED first
on the P230 tree, then GREEN. Schema rung v1.2.73 (the lineage
triple + the unique-constraint split:
`uq_gst_return_f5_f8_period` keeps the old F5/F8 semantics exactly;
`uq_gst_return_f7_active` allows ONE ACTIVE F7 per period with
unlimited historical); the census HOLDS at 42/141.

## [3.99.63] — 2026-12-16 — P230: the seam-completion wave (the P229 cutoff extended to EVERY business view + the refresh-rotation cutoff + the compose mount-truth landing), closed by the P230 gate family (19 rows)

This session's own fresh-eyes audit of the P229 changes (two
read-only legs + the operator's source verification; the plan:
`docs/REMEDIATION_PLAN_2026-12-16_P230.md`; the session log:
`docs/session_465.md`). THREE consumer-visible changes:

- **Y1 (the headline): the access-revocation cutoff now guards EVERY
  authenticated endpoint.** The P229 check lives in
  `CORSJWTAuthentication.get_user` — but only the auth namespace
  rode the default class: TWELVE business view modules (101 view
  classes: coa 7, banking 13, journal 9, peppol 4, gst 21,
  invoicing 16, reporting 4, audit_log 2, pdpa 8, organisations 8,
  members 5, fiscal 4) overrode `authentication_classes` with STOCK
  SimpleJWT `JWTAuthentication` (signature+expiry only) — a
  pre-cutoff access token authenticated on every business surface
  until its TTL. All 12 modules now ride the project class (the
  settings default; the OPTIONS-skip contract identical to the auth
  namespace every e2e test exercises — browser preflights are
  short-circuited by `CorsMiddleware` before DRF).
- **Y2: the refresh rotation consults the cutoff.** A rotation
  straddling a security event (the presented token passing
  `check_blacklist` before the sweep's SELECT, the successor
  outstood after it) escaped blacklisting entirely — the successor's
  access tokens carried `iat > cutoff` and passed every check. The
  rotation now refuses a refresh minted strictly before the stamp's
  whole second (the SAME floored STRICT-< semantics; best-effort
  blacklist of the presented token first — the P194 shape). The
  straddle race shrinks to the sub-second residual the access side
  documents.
- **Y6: an out-of-range `iat` claim answers the typed 401, never a
  500.** PyJWT rejects the non-int and FUTURE iat at decode; a huge
  NEGATIVE integer passed decode+verify and reached our
  `datetime.fromtimestamp` unguarded. The coercion guard answers
  `access_revoked` (fail-closed).

The atomic tails (Y3/Y5): the webauthn arm/remove revocations ride
their `transaction.atomic()` blocks (the TOTP arm/disarm shape — the
credential write, the audit row, and the session revocation commit
together or not at all); `change_password`'s write+stamp pair is
atomic at the service seam. The six-event doc truth (Y7): the TOTP
arm/disarm + the passkey arm/remove + the password change + the
email-token reset all stamp the cutoff (the webauthn pair was never
documented). The §15 operator warning (Y8): any §15 blanket-grant
re-run MUST be followed by the four v1.2.72 REVOKEs (the comment in
`database_schema.sql` names them; comment-only — NO rung, v1.2.72
HOLDS, the census HOLDS at 42/141).

The Docker truth (Y9-Y14, static-verified — no daemon here): the
compose scripts mounts `../scripts` → `../../scripts` (the
P229-claimed fix that NEVER LANDED — the stack was dead as written;
the p154/p176/p104/p110 gates re-aimed to the FIXED literals); the
orchestrator `shell` dispatch forwards its args (the with-args
branch was dead code — `shell -c 'pwd'` silently no-oped);
`stack_test` honours `POSTGRES_TEST_DB`; the orchestrator banner
v2.14.0 → v2.15.0; the exhaustive TEN-privilege grant census in
`check_docker_health.py` + `02-test-db.sh` (the pre-P230 probes
sampled one privilege per table — a partial drift read healthy).
The docker/README historical addenda restored to their own era
figures (the P229 retroactive re-aim had made the P215/P216 addenda
contradict themselves) + the PG row 16 → 17-trixie.

The gates: `tests/security/test_access_revocation_p230.py` (19
rows: the twelve per-module business refusals a1-a12, the fresh
control a13, the refresh pair b1-b2, the webauthn pair c1-c2, the
iat pair d1-d1b) — RED first on the unfixed tree (14 RED + 4
controls/pins), then GREEN. Backend 3998 → 4017 (+19); vitest holds
at 1314; e2e holds at 86; badge 5398 → 5417.

## [3.99.62] — 2026-12-16 — P229: the register-retirement wave (schema rung v1.2.72 — the access-revocation cutoff column + the §15 reference-grant revocations), closed by the P229 gate family (18 rows across 2 modules)

The standing register's two additions retire (session 463; the plan:
`docs/REMEDIATION_PLAN_2026-12-16_P229.md`; the session log:
`docs/session_463.md`). ONE consumer-visible behavioural change:

- **X1 (V10 / R3 LSG9-L01 — "the smallest next candidate" per
  session 462): the four security-lifecycle events now kill the
  outstanding ACCESS tokens, not just the refresh rotation.** The MFA
  arm (confirm_enrollment), the MFA disarm (deactivate),
  change_password, and the email-token password reset all flow
  through the ONE seam `auth_service._blacklist_all_user_tokens`;
  the seam now also stamps `core.app_user.access_revoked_before`
  (schema rung v1.2.72 — the resource-layer cutoff), and
  `CORSJWTAuthentication.get_user` refuses a token whose `iat` (int
  epoch seconds) names a second STRICTLY before the stamp's whole
  second (floored). A same-second mint SURVIVES — the JWT `iat`
  claim carries whole seconds, sub-second ordering is beyond the
  spec; the residual window shrinks from the TTL (60 min dev /
  15 min prod) to under one second. The 401 code is `access_revoked`;
  the remedy is the re-login (a fresh login after the stamp lives).
  A missing `iat` claim is refused outright (fail-closed; SimpleJWT
  always sets it — no live caller regresses). ZERO extra queries (the
  user row is already loaded by the stock fetch). The per-session
  `revoke_session` rider stays TTL-riding (REGISTERED: per-user cutoff
  semantics cannot name ONE lineage without a per-sid registry).
- **X2 (LSG10-I04): the four RLS-absent reference tables lose every
  runtime DML privilege the application never exercises** — REVOKE
  DELETE on `core.app_user` (no runtime delete path exists anywhere;
  the PDPA erasure redacts, never deletes the row) + REVOKE
  INSERT/UPDATE/DELETE on `core.currency`, `coa.account_type`,
  `coa.account_sub_type` (schema-seeded reference data, zero runtime
  writes). The P119 precedent (REVOKE beats a trigger for the
  no-privilege-at-all posture). The app_user column-level arm is
  deliberately NOT taken (the ORM full-row SELECT contract — the
  decision register).

Schema rung v1.2.72 (ONE ADDITIVE COLUMN + GRANT EDITS — the census
HOLDS at 42/141); applied to BOTH live databases via
`scripts/apply_p229_rung.py` (the apply_p228 precedent). The gates:
`tests/security/test_access_revocation_p229.py` (12 rows) +
`tests/security/test_reference_table_grants_p229.py (6 rows) — RED
first on the unfixed tree (15 RED + 3 controls), then GREEN. Backend
3980 → 3998 (+18); vitest holds at 1314; e2e holds at 86; badge
5380 → 5398.

The wave's own live finds, fixed in-step: the backend contained-stack
compose's `../scripts` mount resolved to the nonexistent
`apps/scripts` (the repo root is `../../scripts` — the P110/P176
gates assert only the literal, so the stack was dead as written);
`docs/DEPLOYMENT.md` §12.3's role-hardening block shipped an invalid
single-statement ALTER (the SET clauses are a separate ALTER ROLE …
SET form — the exact syntax error this session hit live); the
version-pin sweep (36 + 5 pins) and the p158 parity-regex break (a
stray apostrophe in a P229 schema comment — SKILL convention 14, no
apostrophes in SQL comments).

## [3.99.61] — 2026-12-16 — P228: the P227-residuals wave (schema rung v1.2.71 — the STORED box-13 OOS column + the twin's RC dead-term removal), closed by the P228 gate family (33 rows across 8 modules)

This session's own audit of the P227 changes (three read-only legs:
the schema-rung review, the Python-rows review, the register/
Docker/corpus + three-report closure validation — every register
item confirmed still open; the three reports' 55 rows fully
re-mapped, six previously-un dispositioned Informational rows
recorded). The findings, validated at source + on the live DBs:

- **W1 (the headline)** — the P227 V8 OOS disclosure DERIVED the
  figure at read time (``OOS = GL − basis − variance``), an identity
  that assumes the P183 columns were written by the compute. But the
  v1.2.49 rung added ``box13_document_basis`` /
  ``box13_gl_variance`` as ``NOT NULL DEFAULT 0`` with NO backfill:
  a pre-P183 FILED row (box13 = the old document-sum, basis = 0,
  variance = 0) derived ``OOS = box13`` and rendered "Box 13
  includes {entire revenue} of out-of-scope supplies" — a FALSE
  compliance disclosure on the in-place-upgrade path. A legacy row
  and a legitimately-computed pure-OS row are stored-shape-IDENTICAL
  (basis 0 / variance 0), so no read-time heuristic can separate
  them — only the compute can know, and only if it persists what it
  already accumulates. The v1.2.71 rung: the STORED
  ``gst."return".box13_out_of_scope`` column (the
  ``legacy_fallback_rows`` precedent — the compute persists it, the
  twin's INSERT writes it, the serializer reads it; legacy rows keep
  DEFAULT 0, the honest never-computed posture).
- **W3** — the twin's apportionment block carried five dead
  ``(v_box1 - v_rc_value)`` terms (the variable is always 0 at that
  point — its only assignment is the later SELECT INTO; the RC
  deemed-supply joins Box 1 AFTER the block). Correct today only by
  symmetric staleness; a future edit moving one RC statement would
  silently double-exclude or double-include RC. The terms REMOVED
  (numerically identity-preserving — the p148 rate-50 row holds) +
  the ordering-invariant lesson comment.
- **W2** — the P227 ladder-order gate's census row did not implement
  its documented promise (nothing failed for an unknown
  multi-definition; ``gst.enforce_gst_period_overlap`` — defined
  twice, P193 + P201, code-identical modulo comments — passed
  silently). The hardened census: the enumerated allow-list
  (functions + trigger names), an unlisted multi-definition FAILS,
  the overlap family pinned (last-is-newest + code-identical).
- **W4** — the OOS warning line rounded HALF_EVEN (the f-string
  default) while the apportionment field rounded HALF_UP — the two
  consumer surfaces could disagree on the last cent (x.xx50). Both
  HALF_UP now (the p187 population re-pinned 80 → 81).
- **W5** — the tax-code statutory-refusal remedy phrase "under your
  own code string" read as the blocked same-string path (the
  duplicate guard refuses it); re-aimed to "a NEW (non-reserved)
  code string".
- **W6** — the dashboard cache was blind to the injected ``today``
  anchor (a hit served the wrong-anchor payload; an injected compute
  poisoned the 5-minute production key). The anchor rides the key
  (``dashboard:{org}:{iso}`` for injected anchors; the production
  key byte-identical).
- **W7** — four corpus surfaces the prior sweeps missed re-aimed +
  pinned (the poster's stat-note "3,777 backend" → the manifest
  figure, the poster's foot-prov "P182" → the current wave, the
  poster's top-comment figures, the README frontend row's e2e split
  15+66 → 15+71): ``tests/security/test_corpus_pins_p228.py``.
- **W8** — the three 2026-12-16 reports' six previously-
  undispositioned Informational rows recorded (five no-action:
  meta/by-knob/already-satisfied; **R2 LSG10-I04 REGISTERED** — the
  column-grant tightening family for the four RLS-absent reference
  tables).
- **W9/W10** — the test-debt rows (the p226 alert gate's vacuous
  conditional tightened date-deterministically; the P227 core seam's
  missing behavioral rows driven; the p154 gate's stale assert
  message re-aimed; the p187 docstring re-pinned with the count).

The final matrix: pytest **3980/3980** (3947 + 33) · vitest
1314/1314 · tsc 0 · eslint 0 · ruff ×2 0 · rls_smoke 17/17 (re-proven
after the twin body change) · the census HOLDS 42/141 · **the fresh
scratch load carries the v1.2.71 truth** (seal = txid, guard
present, the OOS column, the twin writes it, the dead RC terms gone
— ``scripts/p228_scratch_load_check.sh``) · badge 5347 → 5380 ·
schema v1.2.69 → v1.2.70 → **v1.2.71**. The standing register after
this wave: the four statutory redesigns (F7 supersession, the F8
final-return creation route, payment reconciliation, UEN
claim-verification) + the filing-governance defaults + the GitHub
branch-protection owner action + V10 (the access-token TTL row) +
**LSG10-I04 (the column-grant tightening family)**; the dev/demo
posture family stays IGNORED per the owner's standing instruction.

## [3.99.60] — 2026-12-16 — P227: the fresh-eyes-audit wave (schema rung v1.2.70 — the fresh-load seal clobber + the txid re-stamp hole + the twin's dead OOS arm), closed by the P227 gate family (36 rows across 9 modules)

This session's own audit of the P226 changes (three read-only legs:
the schema-rung review, the Python-rows review, the three-report
closure validation — every P226-closed row re-verified present,
12/12). The findings, validated at source + on the live DBs:

- **The CRITICAL fresh-load find (V1)** — the changelog ladder is
  newest-first, so the v1.2.68 rung's clock-based
  ``seal_line_insert`` definition executed LAST on every fresh
  top-to-bottom ``psql -f`` load and silently CLOBBERED the v1.2.69
  txid seal (reproduced on a scratch load: exit 0, census 42/141, 0
  PUBLIC-EXECUTE definers — and the DEFEATED clock body). Every
  fresh deployment, fresh Docker volume, and volume-wiping refresh
  shipped the N4/N5 bypasses with every countable gate green. The
  fix: the v1.2.68 block's function + trigger DDL removed (the
  canonical definition lives in the v1.2.69 block ALONE) + the
  seal-body probes (the Docker initdb chain + the health contract +
  the ``test_schema_ladder_order_p227.py`` file-order rows — the
  doctrine: an older rung must never define an object a newer rung
  rewrites).
- **V2** — ``journal.entry.posting_txid`` was app-role-mutable (the
  ``prevent_mutation`` guard list omitted it): a re-stamp +
  same-transaction line INSERT defeated the seal. The v1.2.70 §11c
  guard: a NON-NULL ``posting_txid`` may never change (the
  NULL-allowance keeps the fresh-load backfill legal).
- **V3+V4** — the ``gst.compute_f5_return`` twin's OOS subtraction
  was DEAD CODE (the variance assignment ran while
  ``v_box13_out_of_scope`` was still 0 — the stored variance read
  OOS revenue as UNEXPLAINED, the exact LSG10-L03 false positive on
  the twin side; the p148 gate even pinned the divergent 50.0000
  against the Python 0.00) + the ``is_output`` predicate drifted
  from the Python document-side definition. The fix: the SELECT INTO
  moved above the variance + the filter dropped; the p148 pin flips
  to the one-truth 0.0000 + the pure-OS + mis-coded rows.
- **V5** — the router's CORE org-scoped include still swallowed
  ImportError silently (the residual of the LSG10-L05 class): the
  core include rides the ``_include_org_module`` semantics + the
  census pins the core ``""`` prefix.
- **V6** — the dashboard's "GST Filing Approaching" alert was
  mathematically unreachable (the current period's due date is
  always >= 28 days out; the 14-day window never fired — dead logic
  pre- AND post-P226). The alert re-keys to
  ``last_ended_prescribed_period`` (the filing actually upcoming).
- **V7** — the settings PATCH refused ``semi_annual`` writes (the
  frequency the create path rejects with the P201 typed conflict and
  the dashboard degrades silently; the DB CHECK stays permissive for
  legacy rows — the P201 doctrine).
- **V8** — ``box13_out_of_scope`` finally reaches the API consumer:
  the return DETAIL's ``apportionment`` block derives it from the
  stored identity (GL − basis − variance) + the review-note line
  names it when non-zero.
- **V9** — the tax-code refusal messages re-aimed to honest remedies
  (no more advertising the blocked new-band and shadow-code paths).
- **V11 (report 2's LSG10-I02, dropped by the P226 triage)** — the
  output-encoding pins: the invoice/quote/email templates escape a
  hostile contact name (the autoescape contract pinned; the
  structural safety gets its evidence).
- **V10 (report 3's LSG9-L01, dropped by the P226 triage)** — the
  access-token-TTL-after-MFA-arm row joins the four-eyes/
  privileged-MFA register (PR-23) with an explicit disposition.
- **V12 (report 3's LSG9-L03)** — closed as already-documented (the
  explanatory comment pre-dates P226; P206 validated no rung
  needed).

The final matrix: pytest **3947/3947** (+36) · vitest 1314/1314 ·
tsc 0 · eslint 0 · ruff ×2 0 · rls_smoke 17/17 · mobile-nav 7/7 live
(the FIFTEENTH consecutive proof, NO TailwindCSS v4 bug — re-proven
BEFORE the rung landed) · the census HOLDS 42/141 on both live DBs ·
**the fresh scratch load: exit 0, census 42/141, 0 PUBLIC-EXECUTE
definers, AND the seal body IS the txid version** (the new probe —
the P226 validation's blind spot closed) · badge 5311 → 5347 ·
schema v1.2.69 → v1.2.70. The corpus re-aimed in-step (the p227 bump
script); the Docker initdb/health contracts gain the seal-body probe
(orchestrator v2.14.0); the dev/demo posture family stays IGNORED
per the owner's standing instruction; the four statutory redesigns +
the filing-governance defaults + the GitHub branch-protection owner
action + the V10 row stay REGISTERED.

## [3.99.59] — 2026-12-16 — P226: the 2026-12-16 three-report wave (schema rung v1.2.69 — the P224 doctrine completion + the report-2 code-level rows), closed by the P226 gate family (32 rows across 8 modules)

The three independent audit reports (2026-12-16 _1/_2/_3) reviewed,
reconciled against the prior five, and validated LIVE on the public
mirror. The actionable code-level rows closed TDD-first this wave:

- **LSG9-M01/LSG10-M02 (the N1/N2 probes)** — ``journal.entry``'s
  fiscal-year linkage was tenant-blind and period/year-unpaired: rung
  v1.2.69 lands ``core.fiscal_year UNIQUE (id, org_id)`` + the entry
  composite FK ``(fiscal_year_id, org_id)`` + ``core.fiscal_period
  UNIQUE (id, fiscal_year_id)`` + the pairing FK
  ``(fiscal_period_id, fiscal_year_id)``.
- **LSG9-M02/LSG10-M03 (the N4/N5 probes)** — the P224 timestamp seal
  admitted the t0/t1/t2 interleaving and a future ``posted_at``: the
  REWRITTEN ``journal.seal_line_insert`` proves same-transaction
  lineage (``journal.entry.posting_txid`` DEFAULT ``txid_current()``;
  legacy rows backfill the never-appendable sentinel 0).
- **LSG9-L01/LSG10-L01** — the definer EXECUTE hygiene: REVOKE FROM
  PUBLIC + explicit ledgersg_app GRANT on the seven SECURITY DEFINER
  functions (the discovery: ``audit.append_event`` had NEVER carried
  the app grant — the revoke-alone would have broken the app-role
  audit writer).
- **LSG10-M01** — the tax-code statutory write-once
  (``statutory_field_immutable``; the audit's live 9%→5% PATCH repro).
- **LSG10-M06** — the dashboard's prescribed-period truth
  (``GSTReturnService.current_prescribed_period``: MONTHLY windows,
  staggered quarters, last-day-of-month due dates — the day-30 shape
  is gone).
- **LSG10-L02** — the payment-date honesty (the nested ``payment.paid_at``
  renders the declared org-zone DATE; the message prints localtime).
- **LSG10-L03** — the box-13 out-of-scope known reconciling item
  (``box13_out_of_scope`` disclosure; the variance reads the
  UNEXPLAINED divergence; the SQL twin carries the same basis).
- **LSG10-L04** — the org-create unknown-key gate (the P223 class,
  create path).
- **LSG10-L05** — the router boot honesty (``_include_org_module`` +
  ``URLCONF_TOLERANT_IMPORTS`` + the route census — a broken module
  import fails the boot loudly outside tests).
- **LSG9-L02** — the runner's evidence-log family (complete teed
  output per suite under ``docker/logs/<stamp>/``, the
  failing-identity block + artifact path on failure, an unwritable
  log fails the run).
- **LSG9-L03/LSG10-L06** — the status-drift sweep (the AGENTS/PAD
  headers, the CLAUDE Database row, the schema END banner v1.2.14 →
  v1.2.69, the README footer, the P224 plan heading's 42/144 typo).
- **This session's own find** — the P224 gate's T11 row failed on a
  FRESH test DB (the committed-``app_user``-residue assumption);
  fixed self-sufficient.

The dev/demo posture family (the reports' C01/H01/H02/M04/M08 arms —
the z_sandbox tunnel mirrors) stays IGNORED per the owner's standing
instruction; the four statutory redesigns (F7 supersession, F8
creation route, payment reconciliation, UEN claim-verification) + the
filing-governance defaults + the GitHub branch-protection owner action
stay REGISTERED (each its own rung + ADR + wave).

The final matrix: pytest **3911/3911** (+32) · vitest 1314/1314 ·
tsc 0 · eslint 0 · ruff ×2 0 · rls_smoke 17/17 · mobile-nav 7/7 live
(the FOURTEENTH consecutive proof, NO TailwindCSS v4 bug — re-proven
BEFORE the rung landed) · the census HOLDS 42/141 on both live DBs +
the fresh scratch load · badge 5279 → 5311 · schema v1.2.68 → v1.2.69.
The corpus re-aimed in-step (the p226 bump script); the backend Docker
health contract gains the definer-hygiene probe (the orchestrator
v2.13.0 + the initdb chain); the docker/ mirror docs carry the P226
refresh brief. Plan:
[REMEDIATION_PLAN_2026-12-16_P226.md](docs/REMEDIATION_PLAN_2026-12-16_P226.md)
+ the execution record.

## [3.99.58] — 2026-12-15 — P225: the README Current Status table's manifest-parity wave (report 6's LSG8-L04 — the stale-figures row closed TDD-first), closed by the standing gate `tests/security/test_readme_status_table_p225.py` (3 rows)

The audit's Verified row: the README's ``Current Status`` table still
carried figures three-plus months stale — ``924 unit tests`` (the
manifest says 1314), ``2235 tests passing`` (3876), ``v1.2.19`` (the
schema header says v1.2.68) — while the same file's header block and
the corpus-truth gate carried the live numbers. An operator reading
the table made release decisions from stale counts.

The fix (L04's own recommended shape): the three rows re-aimed to the
manifest-pinned figures (the frontend row 1314 unit + 86 e2e; the
backend row 3876→3879 tests passing after this wave's own +3; the
database row v1.2.68), and the 3-row gate pins them to the manifest
the same way the p159/p84 gates pin the other surfaces — the table can
never drift again without a failing row. RED 3/3 → GREEN 3/3 on the
unfixed tree.

The corpus re-aimed in-step: badge 5276 → 5279 (backend 3876 → 3879,
+3 gate rows); the AGENTS/PAD/CLAUDE/README/backend-README/TESTING.md
rows, DEPLOYMENT §7's expected-output comment, the docker runner's
expect-lines + README totals, the Hostinger skill's figures, the
poster's tile + meta (5,279).

The screenshot set refreshed (the standing ask deferred from P224):
the session-455 10-page capture (2714-2723 — login, dashboard,
invoices, ledger, settings, banking, reports, the Trial Balance tab,
the mobile nav closed + open), all 10 pixel-verified non-blank and
pairwise distinct (the flat trial-balance shot was a duplicate of the
reports frame — caught by the pixel check and re-captured through the
tab click). The mobile-nav pair re-proves the TailwindCSS v4 verdict
POST-P225: NO bug (the THIRTEENTH consecutive live proof, 7/7 e2e).

The `.env.example` zero-drift check: exact key parity with the live
`.env` (no missing rows, no extra rows).

The dev/demo posture family IGNORED per the owner's standing
instruction.

## [3.99.57] — 2026-12-15 — P224: the journal-line tenancy/immutability INSERT rung (report 5's LSG8-M01 — the registered redesign row closed TDD-first), closed by the standing gate `tests/invariants/test_journal_insert_seal_p224.py` (8 rows)

**Schema rung v1.2.68** (ADDITIVE, data-inert: three composite UNIQUE keys
+ three composite FKs NOT VALID → VALIDATE + one BEFORE INSERT trigger;
the census HOLDS at 42/141 — constraints and triggers are not policies).
The audit's four probes (T8c/T11/T12/T13 — reproduced with real COMMITs
as `ledgersg_app` on the live v1.2.67 stack this session, the substrate
restored after each) closed at the database level:

- `journal.entry` UNIQUE `(id, org_id)` + composite FK
  `(fiscal_period_id, org_id)` → `core.fiscal_period` — an entry's
  period belongs to its org (**T13**'s INSERT arm closed; the P95
  UPDATE guard stays);
- `journal.line` composite FK `(entry_id, org_id)` → entry (**T8c** —
  cross-tenant line-tagging refused);
- `journal.line` composite FK `(account_id, org_id)` → `coa.account`
  (**T12** — cross-tenant accounts refused);
- `trg_journal_line_insert_seal` — a line may only join an entry in the
  entry's own posting transaction (**T11** — the append-after-posting
  path refused; the service layer's single-transaction posting passes
  untouched — pinned by the gate's two-connection control row).

The corpus re-aimed in-step: badge 5268 → 5276 (backend 3868 → 3876,
+8 gate rows); the version pins re-aimed v1.2.67 → v1.2.68 (the p110/
p141/p103/p216 gates, the PAD/AGENTS/CLAUDE/README/backend-README/
TESTING.md rows, DEPLOYMENT §13's ladder step, the docker runner's
expect-lines, the Hostinger skill's figures, the poster's tile).

The dev/demo posture family IGNORED per the owner's standing
instruction.

## [3.99.56] — 2026-12-15 — P223: the report-5/report-6 actionable-follow-ups wave (the two 2026-12-15 audit reports' validated code rows closed TDD-first), closed by the standing gate `tests/core/test_p223_audit_followups.py` (15 rows)

**The mandate:** the owner's 2026-12-15 continuation session — the environment rebuilt from scratch after the recycle (PG 17 · Redis · venv · web; both DBs at v1.2.67/141), the mobile-nav family re-proven live (the ELEVENTH consecutive proof, NO TailwindCSS v4 bug), then the two audit reports validated LIVE: LSG8-M02/M03/M05/L01 reproduced on this stack; M06/M09 validated at source. The dev/demo posture family IGNORED per the owner's standing instruction.

**The fix (15-row gate, 11 RED / 4 controls → 15/15 GREEN; NO schema rung — the census HOLDS at 42/141, the version HOLDS at v1.2.67):** (1) the journal line pair's `min_value=0` — the DB CHECK surfaces as the typed 400, never the 500; (2) the IGDS evidence rules extend to ANY IGDS-keyed write on an approved org (the future/NULL evidence-only dates refused); (3) all three label sites read the truthful `declared-if-approved-else-none`; (4) the settings PATCH refuses unknown keys with the typed 400 + enforces dereg-after-reg ordering; (5) the non-critical emit branch's savepoint (a failed emission rolls back only itself — the P221 poison class closed at the seam); (6) `append_event`'s organisation branch SELECTs the live row (a bogus UUID RAISES) — landed at the schema file + BOTH live DBs.

**The verification matrix:** pytest **3868/3868** (3853 + 15, the honest arithmetic) · vitest 1314/1314 · tsc 0 · eslint 0 · ruff 0 · e2e:full 86/86 · the corpus gates green (badge 5253 → 5268) · the env sweep zero-drift · screenshots 2704-2713 (10 files, ALL pixel-verified).

**The standing register after this wave:** the P216 redesign rows (F7 supersession, payment reconciliation, F8 public route, UEN entity-claim) + the journal.line composite-FK/insert-seal family (R5-M01) — each its own schema rung + ADR + dedicated wave.

## [3.99.55] — 2026-12-15 — P222: the missing-comma regression-gate wave (the external mirror-refresh finding, docs/external_test_discovered_bug_with_fix_for_review_and_validation.md bug #4 — the owner's z_sandbox Docker run found a missing comma at database_schema.sql:8683 that made Postgres concatenate 'IGDS_APPROVAL_WITHDRAWN' + 'MFA_DEVICE_LOCKED' into one bogus CHECK word, fixed by the owner at ea8dde5f), closed with the standing gate the finding's own regression-shape demand prescribed

**The mandate:** the owner's 2026-12-15 continuation session (session 449's prompt) — the workspace re-cloned after a sandbox recycle (HEAD ea8dde5f), the environment rebuilt from scratch (PG 17 rootless initdb · Redis · the venv · backend + web), the external finding validated at source, then the regression gate.

**THE GATE FOUND REAL MATERIAL (this wave's own find):** the owner's ea8dde5f fix closed the FINAL vocabulary block's comma, but **six more latent sites of the same class persisted in blocks 2–7** — the intermediate `ALTER TABLE ... ADD CONSTRAINT chk_event_log_action` re-derives. Executed standalone (any operator re-apply from the file's §13 ladder, any fresh-load sequence hitting them), every `MFA_DEVICE_LOCKED` / `IGDS_APPROVAL_WITHDRAWN` / `MFA_DEVICE_OPERATOR_UNLOCK` / `RECOVERY_CODE_USED` emit would CHECK-fail-swallowed — the same silent audit-row-loss + transaction-poisoning class. All six closed this wave; both live DBs re-applied (39 words, 0 merged words, census 141 policies holds).

**The gate (TDD: 11 rows, tests/security/test_audit_vocab_live_census_p222.py):** (1) the adjacent-literal scanner — every word-literal line inside the seven vocabulary blocks carries its trailing comma (the bug #4 class detector); (2) the live-census pair — the test DB's `pg_get_constraintdef` word list must contain both IGDS words as separate entries + the device-lock word, the live count equals the file's final-block count, no merged word exists; (3) the parity row — the file's final-block word set equals the live word set, both directions; (4) the doctrine pin — the schema file carries the P222 lesson beside the rung row; (5) the control — a planted merged literal in a scratch copy FAILS the scanner (the row that would have caught bug #4 the day it shipped).

**The verification matrix:** pytest **3853/3853** (3842 + 11, the honest arithmetic confirmed against the collected count) · vitest 1314/1314 · e2e 86/86 · ruff 0 · the corpus gates green (badge **5242 → 5253**, the schema version HOLDS at v1.2.67 — no rung, the comma fix is file-internal) · the mobile-nav family 17/17 live — **the TENTH consecutive live proof, NO TailwindCSS v4 bug**.

**The standing register after this wave:** the P216 register's four remaining rows (F7 supersession, the payment reconciliation, the F8 public route, the UEN entity-claim) — unchanged. The external finding's regression-gate demand is CLOSED.

## [3.99.54] — 2026-12-15 — P221: the IGDS evidence-model wave (report 3 A3-M05 / report 2 M-03 / the register LSG-04, held since P217 — validated open at source a FIFTH time, closed TDD-first with schema rung v1.2.67), closed by the standing gate `tests/core/test_igds_evidence_p221.py` (13 rows)

**The mandate:** the owner's 2026-12-15 continuation session (session 446's prompt) — the workspace refreshed (the remote's `28db9274` = the session-445 log preserved as `docs/session_446.md`; the code tree byte-identical to the pushed P220 state), the environment verified, the smoke matrix green (the standing gates 26/26 · ruff 0 · **the mobile-nav family 17/17 live — the NINTH consecutive live proof, NO TailwindCSS v4 bug**), then the fifth-order audit: the register's next material. **The verdict:** the four reports' rows are all closed/ignored/registered; of the P216 register's five redesign rows, **the IGDS evidence model (A3-M05/LSG-04) is the one that fits a single additive rung** — validated open at source: `igds_approved` was a bare `BooleanField` (no approval reference, no effective date, no attestation, no audit emission on the toggle, no "declared, not IRAS-verified" label — every read reported a plain boolean).

1. **The evidence triple (schema rung v1.2.67 — ADD COLUMN ONLY x3 + one NOT VALID CHECK, the census HOLDS at 42/141, the P111/P203 precedent):** `core.organisation` gains `igds_approval_reference VARCHAR(100)` + `igds_approval_date DATE` + `igds_attestation_text VARCHAR(500)`; `chk_igds_evidence` (NOT VALID — the existing rows grandfathered) keeps the row coherent: evidence NULL when the approval is off, the reference present when on.
2. **The write surface:** the settings PATCH requires the reference + a not-future date when flipping the approval ON (IRAS requires Comptroller approval — an evidence-free self-declaration is exactly the finding); the un-approval clears the triple; the evidence keys ride the `gst_settings` step-up gate (the statutory mutation class).
3. **The audit emission (the "+ audit" arm):** the toggle emits the typed critical rows `IGDS_APPROVAL_DECLARED` / `IGDS_APPROVAL_WITHDRAWN` (the P126 doctrine — the mutation and its audit row commit atomically; the evidence triple rides the payload). Schema riders: the `append_event` emission whitelist gains `('core','organisation')` with the org-anchor special-case (the org's own id IS the org_id), and the `chk_event_log_action` vocabulary widens at ALL SEVEN sites (the single-source doctrine — every action-CHECK list identical).
4. **The honest label (the labelling arm):** every read surface (the settings GET, the org payload, the serializer read-back) gains `igds_verification: "declared"` — the declaration is the operator's own claim, labelled as such ("declared, not IRAS-verified"); the IRAS-verified state is a future vocabulary slot, never invented.

**The verification matrix:** pytest **3842/3842** (3829 + 13 gate rows; the honest corpus arithmetic — the P220 lesson applied: `collected-count before + gate rows = collected-count after`) · vitest 1314/1314 · e2e 86/86 · ruff 0 · the corpus bump (badge **5229 → 5242**, the schema-version pins v1.2.66 → v1.2.67) · the fallout re-aimed in-step: the IGDS-family fixtures (p207/p208/p193/p109/p99/p111/p201/p206 — the approved orgs now born WITH evidence, the flips carry it), the p65 whitelist class-proof (core.role now carries the non-whitelisted proof), the p103 single-source gate, the version-pin families, the poster's era surfaces, DEPLOYMENT §13's ladder row, the Hostinger p110 arithmetic.

**The standing register after this wave:** the P216 register's four remaining rows (F7 supersession, the payment reconciliation, the F8 public route, the UEN entity-claim) — each its own schema rung + ADR + dedicated wave. The IGDS evidence row is CLOSED.

## [3.99.53] — 2026-12-15 — P220: the MFA resolver EXECUTE-hygiene + argument-binding wave (the four 2026-12-15 audit reports' LSG-L02 row closed TDD-first with schema rung v1.2.66), closed by the standing gate `tests/security/test_mfa_resolver_execute_binding_p220.py` (8 rows)

**The mandate:** the owner's 2026-12-15 continuation session (session 444's prompt) — the workspace refreshed (the remote's `ee429013` = the session-443 log preserved as `docs/session_444.md`; the code tree byte-identical to the pushed P219 state), the environment verified, the smoke matrix green (the standing gates 34/34 · ruff 0 · the mobile-nav family 17/17 live — the EIGHTH consecutive live proof, NO TailwindCSS v4 bug), then the fourth-order audit: the register's next material. **The verdict:** the P216 redesign family (F7 supersession, the payment reconciliation, the F8 public route, the IGDS evidence, the UEN entity-claim) each needs an ADR + a dedicated wave — and **LSG-L02 (report 4's defence-in-depth row, held REGISTERED since P216) is the one row that fits a single tight schema rung**, verified open at source: the resolver trusts its argument (the WHERE filters on the supplied UUID, never consulting `app.current_user_id`), the blanket §15 grant leaves PostgreSQL's default PUBLIC execute riding under it (the live DB answered `has_function_privilege('public', ...) = TRUE`), and the schema comment's absolute "foreign returns nothing" claim was never enforced by the function itself.

1. **The GUC-binding arm:** `core.resolve_enforced_mfa_bindings` answers rows only when the argument matches `app.current_user_id` (the documented login GUC the middleware sets on every auth-scoped request); a MISMATCH answers the empty set (never an error — the empty answer is indistinguishable from "no bindings", no fingerprint text); a NULL GUC (the operator/CLI path with no login context) keeps the argument path (the documented trusted-caller contract, so the management consults keep working).
2. **The EXECUTE pair:** `REVOKE EXECUTE ... FROM PUBLIC` + `GRANT EXECUTE ... TO ledgersg_app` after the blanket grant — only the serving role keeps the consult (the owner keeps it implicitly as the schema-loading superuser).
3. **The comment-truth leg:** the resolver's comment re-worded to the enforced truth (the GUC-matching caller's own bindings).

**The verification matrix:** pytest **3829/3829** (+8 the p220 gate rows) · vitest 1314/1314 · e2e 86/86 · ruff 0 · the corpus bump `scripts/bump_status_corpus_p220.py` (the manifest + the surfaces: backend **3822 → 3829**, badge **5222 → 5229**, the schema-version pins v1.2.65 → v1.2.66) · the in-step fallout re-aimed (the p207 header pin, the backend-README row, the poster's top-comment pin, TESTING.md's tail count) · FUNCTION ONLY — **the census HOLDS at 42/141** (the P134/P207 precedent).

**The standing register after this wave:** the P216 register (F7 supersession, the payment reconciliation, the F8 public route, the IGDS evidence, the UEN entity-claim) remains the whole remaining queue — with LSG-L02 closed, the four 2026-12-15 reports' rows are now all closed, ignored-by-instruction, or registered-as-redesign.

## [3.99.52] — 2026-12-15 — P219: The retained-asset integrity-truth wave (the four 2026-12-15 audit reports re-validated a THIRD time against the P218 remediated tree; the mobile-nav family 17/17 live — the seventh consecutive live proof, NO TailwindCSS v4 bug; their LAST actionable code-level residual closed TDD-first), closed by the standing gate `tests/gst/test_retained_asset_integrity_truth_p219.py` (5 rows) + the one code-seam edit

**The mandate:** the owner's 2026-12-15 continuation session (session 442's prompt) — the workspace refreshed (the remote's `1d352a91` = the session-441 log preserved as `docs/session_442.md`; the code tree byte-identical to the pushed P218 state), the environment verified, the smoke matrix green, then the third-order audit: the class sweeps. The validation verdict: P218's two residuals verified closed; the **P126 criticality family swept CLEAN at source** (every privileged-mutation emission critical; the observability rows deliberately fail-open — recorded so no future session re-derives it); the dev/demo posture family still IGNORED per the owner's standing instruction; and **one genuinely-open LSG-L04-class residual** (the LAST actionable code-level row the four reports carry):

1. **The F8 retained-asset declaration's IntegrityError catch (report 4's LSG-L04 class + report 1's LSG7-L02 twin)** — `gst/services/return_service.py:2658` caught broad `IntegrityError` and unconditionally returned the duplicate-description refusal: every UNRELATED violation (a CHECK, an FK, a different unique constraint) wore the misleading "already on the schedule … rename the entry" remedy. **Fix:** the catch narrows to the named violation alone — SQLSTATE 23505 + the constraint pair (the DDL's `uq_retained_asset_description` / the ORM-migration's `retained_asset_return_id_description_key`, both the SAME declared UNIQUE(return_id, description)); every other violation surfaces the honest typed `retained_asset_refused` refusal carrying the constraint's own text — the P206/P217 precedent applied to the F8 seam. The narrowing helper's truth table is pinned by the gate's own contract row.

**The verification matrix:** pytest **3822/3822** (+5 the p219 gate rows) · vitest 1314/1314 · e2e 86/86 · ruff 0 · the corpus bump `scripts/bump_status_corpus_p219.py` (the manifest + the surfaces: backend **3816 → 3822**, badge **5216 → 5222**) · the poster's sprint tile + figures re-aimed at P219 · NO schema rung — v1.2.65 holds, the census holds at 42/141.

**The standing register after this wave:** the P216 register (F7 supersession, the payment reconciliation, the F8 public route, the IGDS evidence, the UEN entity-claim) + the LSG-L02 schema-side EXECUTE-hygiene row remain the forward queue — the next wave's material is the schema rungs, NOT code-level residuals: this wave closed the last one the four 2026-12-15 reports carry.

## [3.99.51] — 2026-12-15 — P218: The step-up scope-stamping + unlock-audit-atomicity wave (the four 2026-12-15 audit reports re-validated against the P217 remediated tree with the smoke matrix green + the mobile-nav family 13/13 live — the sixth consecutive live proof, NO TailwindCSS v4 bug; their two remaining actionable code-level residuals closed TDD-first), closed by the standing gate `tests/security/test_step_up_stamping_unlock_audit_p218.py` (9 rows) + the two code-seam edits

**The mandate:** the owner's 2026-12-15 continuation session (session 440's prompt) — the workspace refreshed (the remote's `176bfd58` = the session-439 log preserved as `docs/session_440.md`), the environment verified (PG 17 + Redis + both dev servers survived the recycle), the smoke matrix green, then the second-order audit: the four reports re-read row-by-row against the post-P217 tree. The validation verdict: P217's five closed (the standing gate 16/16 inside the smoke), the P216-registered redesign family still REGISTERED, the dev/demo posture family still IGNORED per the owner's standing instruction — and **two actionable code-level residuals genuinely open** (both `Verified at source`, both carried by ≥2 of the four reports):

1. **LSG-L01/LSG7-L01 (the step-up scope-stamping gap)** — `STEP_UP_STAMPED_SCOPES` held only `{filing, role_grants}`; the other ten registered scopes accepted ANY fresh same-session window (one ordinary ceremony opened the disarm / passkey removal / org deactivation / GST payment within the TTL). **Fix:** the stamped set equals the WHOLE registry (the twelve) — a window covers ONLY its own scope (one ceremony, one seam), an unstamped window covers NOTHING (the P202 doctrine extended registry-wide); the p218 gate pins the registry equality (a future scope joins BOTH frozensets or the gate fails — drift can never silently ungat a seam).
2. **LSG-L03 (the operator-unlock audit atomicity gap)** — the `mfa_unlock_totp_device` reset + its audit row were unatomic and the emit was fail-open (a real unlock could commit without its audit row). **Fix:** the reset + the emit land inside ONE `transaction.atomic()` with `critical=True` — the P126 contract the membership mutations ride: an unlock that cannot be audited does not happen.

**The fallout re-aimed in-step (the whole-registry stamping's intentional tightening):** the existing ceremony helpers stamp their own seam's scope — p136/p146/p184/p190 (the disarm/passkey windows), p194 (the five P194-five gates), p139 (the exports family + the sidless lineage row), p202 (the shared-model rows re-aimed at the refusal direction — the shared model is RETIRED, pinned by the re-aimed rows).

**The verification matrix:** pytest **3816/3816** (+9 the p218 gate rows) · vitest 1314/1314 · e2e 86/86 · ruff 0 · the corpus bump `scripts/bump_status_corpus_p218.py` (the manifest + the surfaces: backend **3807 → 3816**, badge **5207 → 5216**) · the poster's sprint tile + figures re-aimed at P218 · NO schema rung — v1.2.65 holds, the census holds at 42/141.

## [3.99.50] — 2026-12-15 — P217: The invoicing-truth + settings-surface wave (the four 2026-12-15 audit reports — `docs/Independent_Code_Review_Audit_Report_2026-12-15_{1..4}.md` — validated at the live tree with the full baseline matrix green [pytest 3791/3791 · vitest 1314/1314 · e2e:full 86/86 first-run clean · the mobile-nav family 13/13 live — NO TailwindCSS v4 bug, the fifth consecutive live proof]; their five actionable code-level residuals closed TDD-first), closed by the standing gate `tests/invoicing/test_summary_journal_org_truth_p217.py` (16 rows) + the five code-seam edits

**The mandate:** the owner's 2026-12-15 continuation session — the workspace re-cloned at `cd0b02e0` and the sandbox FULLY-REBUILT (the §1–§7 path: rootless PG 17 via `setup_pg_z.sh`, the roles + both databases + the schema load [42/141 census on BOTH, the `--set app_password` seam, the grants + the statutory REVOKEs], Redis 7.2.5 built from source, the venv [Python 3.12.16 / Django 6.0.11], `npm install` + the chromium-1208, the `.env` files verbatim from `.env.example`, the framework migrate, the canonical substrate bootstrap, both dev servers up). **The baseline re-proven BEFORE any change: pytest 3791/3791 · vitest 1314/1314 · e2e:full 86/86 first-run clean · the mobile-nav family 13/13 live under per-run credentials.**

**The five residuals closed (each RED-first, each named by ≥2 of the four reports):**

1. **The DocumentSummaryView AR/AP split (report 3's A3-M01, live evidence)** — the summary's `total_outstanding` summed ALL doc types with no CN netting and no AR/AP split; `overdue_count` counted credit notes. The view now re-derives the pair through the dashboard service's own `_netted_outstanding` semantics: `total_outstanding_ar` (invoices+debit notes netted by unapplied CNs, per-document floor 0) + `total_outstanding_ap` (payables reported separately) + the legacy `total_outstanding` carrying the AR figure (the field's own documented semantics) + `overdue_count` keyed to the AR invoice family with the amount-paid bound.
2. **The manual-journal guard narrowing (A3-M02/LSG-M08, live evidence reports 3+4)** — the P208 guard over-blocked the seeded equity class (3000 Share Capital / 3200 Current Year Earnings, `is_system`): a company could not book its opening capital (DR Bank / CR Share Capital → 400 `system_control_account`). The guard now keys on `is_control` OR the seeded forbidden-code family (1600/2600 GST pair + 3100 retained earnings) — the 3000/3200 capital class posts (the sanctioned opening-capital path); the GST/control/RE refusals stay pinned.
3. **The IntegrityError constraint-name mapping (A3-L03/LSG-L04, all four reports)** — the three catch sites (create + update services + the settings-PATCH twin) mapped EVERY integrity violation to the "UEN already exists" field error. Only `organisation_uen_key` (SQLSTATE 23505) maps to the UEN error now; every other violation surfaces the typed `integrity_refused` naming the constraint.
4. **The CN-against-DRAFT refusal (A3-L01)** — a credit note can no longer be issued against an unapproved (DRAFT/SENT) original — the cumulative-credit cap rides an approved original's figures only.
5. **The gst_dereg_date settings surface (LSG-M02, live 200-no-op)** — the field joins the `OrganisationSettingsSerializer` write surface (step-up-gated under the GST-critical family, set-requires-gst_registered) + the settings GET envelope — the F8 final-return creation's own dependency.

**The verification matrix:** pytest **3807/3807** (+16 the p217 gate rows; the p89 summary query budget re-aimed ≤7 [the split's four walks], the p187 quantize pin 77→79 [the two `_netted_outstanding` money() sites], the p11/p14/p38 CN-posting fixtures approve their originals in-step — the intentional contract change's fallout, each re-aimed at the new truth) · vitest 1314/1314 · e2e 86/86 · the corpus bump `scripts/bump_status_corpus_p217.py` (the manifest + the twelve surfaces: backend **3791 → 3807**, badge **5191 → 5207**) · the poster's sprint tile + prov line + meta re-aimed at P217 · NO schema rung — v1.2.65 holds, the census holds at 42/141 · the dev/demo posture family IGNORED per the owner's standing instruction.

## [3.99.49] — 2026-12-14 — P216: The truth-corpus + payment-evidence-bounds wave (the six 2026-12-14 round-10 audit reports — `docs/Independent_Code_Review_Audit_Report_2026-12-14_{1..6}.md` — validated at the live tree with the full baseline matrix green; their four actionable residuals closed), closed by the standing gate `tests/security/test_truth_corpus_payment_bounds_p216.py` (14 rows) + the surface corrections + the three code-seam edits

**The mandate:** the owner's 2026-12-14 continuation session — the workspace refreshed from the remote (`7c6fe15e` — the clone was full; the sandbox was FULLY-RECYCLED, the §1–§7 rebuild path ran in full: `setup_pg_z.sh`, the roles + both databases + the schema load [42/141, the `--set app_password` seam, the grants + the P199 statutory REVOKEs], Redis 7.2.5 built from source, the venv [Python 3.12.16 / Django 6.0.11], `npm install` + the matching chromium-1208, the `.env` files verbatim from `.env.example`, the framework migrate, the substrate bootstrap canonical, both dev servers up [backend healthy, login 200, web 307]). **The baseline re-proven BEFORE any change: pytest 3777/3777 · vitest 1314/1314 (160 files)** — the P215 matrix reproduced exactly on the fresh rebuild. The six round-10 audit reports re-validated at THIS tree: every code-level row closed by the P206–P215 waves (the closure gates green inside the baseline); the dev/demo posture family IGNORED per the owner's standing instruction (the z_sandbox dev env + the demo credentials are the intentional testing/demo deployment); R9-L6 parked per the P16 doctrine. The mobile-nav + TailwindCSS v4 verdict re-proven live: **the mobile-nav family 11/11 + navigation 6/6 under per-run credentials** (the P23/FE-M1 translate contract, the P13/H-2 visibility contract, the axe scan — NO TailwindCSS v4 bug at this tree).

**The sprint (TDD RED-first, +14 backend tests → 3791; NO schema rung — v1.2.65 holds, the census HOLDS at 42/141; the dev/demo posture family deliberately untouched):** the four actionable residuals the six reports name (each validated at source this session):

- **The truth-corpus drift family (R10-L3 / R10-L6 / LSG-08 / report-4 L-04)** — the CURRENT-status surfaces the p84 corpus gate did NOT pin, re-aimed at the manifest/schema-header/pyproject truth sources: the AGENTS.md + PAD headers' P201-era sentence ("pytest 3504 · vitest 1287 · badge 4877 · v1.2.58" — four waves stale, ~1.7k tests undercounted), the PAD's Total-Passing row (**4,110** vs the manifest's 5,177) + its Django 6.0.10 stack row + its 39-domain-objects row, the CLAUDE backend row (the 1642-tests / v1.2.11 figures) + the CLAUDE database row, and the README roadmap's unchecked `[ ] 2FA/MFA` row (the MFA/TOTP/WebAuthn family shipped since P136 → checked + annotated DONE). The p216 gate pins every one of these surfaces to the manifest — the N-3 drift class becomes structurally impossible on them too.
- **The three `{value!r}` repr-leak sites (R10-L2)** — `return_service.py` lines 2641/2727/2887 (`open_market_value` / `retained_assets_total_omv` / `payment_amount`) moved to the plain `{value!s}` rendering the P206-fixed sibling box message uses (no more `Decimal('5')`-style text in operator-facing validation messages).
- **The IGDS whole-dollar presentation tail (report-4 L-05)** — `box18_net_gst_copy`, `box19_deferred_import_gst`, `box20_total_tax` join `_WHOLE_DOLLAR_BOXES` (IRAS "Completing GST returns": only Boxes 6 and 7 carry cents; the exact 4dp figures stay in `boxes`; the presentation is what the filer transcribes onto the myTax form).
- **The payment-date upper bound (report-6 R10-M3's date half)** — `GSTReturnPaymentSerializer.payment_date` gains the future-date refusal + the `pay_return` parity seam (the typed `future_dated_payment` refusal — never trust the view to pre-validate; the CLI / service-direct paths are bounded the same way). The deeper reconciliation redesign (partial/over-payment states) stays REGISTERED — a schema rung + a lifecycle change belonging to a dedicated wave with its own ADR.

**The verification matrix:** pytest **3791/3791** (exactly 3777 + the module's own 14 rows; ZERO existing tests moved — the repr/whole-dollar/payment-bound seams ride the existing green families: the full GST family re-proven 572/572 in-step) · vitest **1314/1314** (160 files — no web-code change) · the mobile-nav family live under per-run credentials · the corpus bump `scripts/bump_status_corpus_p216.py` (the manifest + the ten surfaces: backend **3777 → 3791**, badge **5177 → 5191**) · the API guide **3.99.23** (the P216 register row — the one API-contract change: a future-dated `payment_date` now 400s) · the docker-family P216 addenda · this session log + the worklog entry + the sandbox SKILL's lessons section.

**The fallout (the honest count):** the RED measured **10 failed / 4 passed** across the one new module before any fix (the 10 seam rows failing exactly as the plan predicted, the 4 controls passing as designed); three authoring-path lessons closed in-step (the repo-root `parents[]` depth, the multi-line blockquote status sentence needing the joined-line matcher, the era-stamped P15 narrative's historical Django 6.0.10 sentence staying era-stamped per the P64 doctrine — the gate narrowed to the LIVING rows).

## [3.99.48] — 2026-12-14 — P215: The host-adaptation env-seam merge wave (the Hostinger VPS change request CR-1…CR-4 — `docs/changes_merge_request_with_justifications.md`, the pending upstream decision Addendum 8 records — merged upstream as four default-parity env seams), closed by the standing gate `tests/security/test_host_adaptation_env_seams_p215.py` (13 rows) + the seam edits

**The mandate:** the owner's 2026-12-14 continuation session — the workspace refreshed from the remote (`cee12663` — the clone was full: the sandbox was FULLY-RECYCLED, the §1–§7 rebuild path ran in full: `setup_pg_z.sh` after a half-alive data-dir wipe, the roles + both databases + the schema load [42/141, the P199 statutory REVOKEs], Redis 7.2.5 built from source, the venv, `npm install` + the matching chromium-1208, the `.env` files verbatim from `.env.example`, the framework migrate, the substrate bootstrap canonical, both dev servers up [backend healthy, login 200, web 307]). The four 2026-12-13 audit reports re-validated at THIS tree: every code-level row closed by the P206–P214 waves (the closure gates green inside the baseline); the dev-posture family IGNORED per the owner's standing instruction; R9-L6 parked per the P16 doctrine. The fresh-eyes stale-surface sweep: NO new unpinned live surface (every remaining stale-figure match sits in era-stamped historical narrative, the P64 doctrine). The mobile-nav shell re-read at source (the P23/FE-M1 + P13/H-2 fixes intact); the vitest/playwright suites re-proven. **The head: the CR document's four host-adaptation seams — the pending upstream decision — MERGED.**

**The baseline re-proven BEFORE any change: pytest 3764/3764** (the P214 matrix reproduced; the first rebuild run's 34 failures all the one fresh-load root cause — the schema §15 `ledgersg_app` password meta-variable, fixed per the §4 load-time seam — and the second run's 2 failures both the wave's OWN mid-flight artifacts: the un-linted new module + the P215 plan landing before the poster's sprint re-aim, both closed in-step) + **vitest 1314/1314 (160 files)** re-proven in-step. The posture pair re-proven clean: **pip-audit 0 known vulnerabilities / npm audit 0** (prod + full). The RED measured **10 failed / 3 passed** across the one new module `tests/security/test_host_adaptation_env_seams_p215.py` — the 10 seam rows failing exactly as the plan predicted, the 3 controls (the default-parity rows) passing as designed.

**The sprint (TDD RED-first, +13 backend tests → 3777; NO production behaviour change — the four seams default byte-identical, the canonical/CI/docker behaviour unchanged by construction; NO schema rung — v1.2.65 holds, the census HOLDS at 42/141):**

- **Leg A — the standing host-adaptation env-seam gate:** `tests/security/test_host_adaptation_env_seams_p215.py` — 13 rows in four classes pinning the four seams to the CR document's own default-parity contract: the CR-4 seam (the playwright `webServer.url` reads `PLAYWRIGHT_BASE_URL`) + its control (both fallbacks the same string); the CR-2 seam (the testing cache `LOCATION` reads the seam) + its control (the running session's value IS the canonical string) + the honour proof (the subprocess with the env set); the CR-1 seam (the dev `ALLOWED_HOSTS` in the `Csv()` idiom) + the parity subprocess (env unset → `['localhost', '127.0.0.1']`) + the honour subprocess (env set → the operator's hosts); the CR-3 rows (one per DSN file: a fresh importlib load, env unset → the byte-identical literal, `TEST_PG_HOST` set → the honoured host segment, plus the never-merge guard: no file carries the literal VPS socket path).
- **Leg B — the seam edits (GREEN 13/13):** `apps/web/playwright.config.ts` — the `webServer.url` → the `baseURL` line's own expression; `config/settings/testing.py` — the cache `LOCATION` → `os.environ.get("TEST_REDIS_URL", "redis://localhost:6379/1")` (the same file's own P62/BE-C1 DB_NAME doctrine — a deliberate strengthening over the CR document's literal `config()` form: decouple measurably resolves an EMPTY `.env` row to `''` instead of the default, so the canonical `.env.example`→`.env` copy flow would retarget the suite's cache — the P62 trap class; invocation envs are honoured identically); `config/settings/development.py` — the `ALLOWED_HOSTS` → the base profile's own `Csv()` idiom (the P96 default posture preserved); the five DSN files — `import os` + `_PG_TEST_HOST` + the concatenation form at all 9 sites (the `{db}` placeholder + the literal 5432 port untouched).
- **Leg C — the docs batch:** the CR document's status → MERGED UPSTREAM at P215; the Hostinger status doc's **Addendum 9** (the merge record + the VPS follow-through: the patches drop at its next refresh, the cage's quirks become environment, not code); the `.env.example`'s TEST_REDIS_URL documentation comment (NO uncommented row — the P62 doctrine); the corpus bump `scripts/bump_status_corpus_p215.py` (the ten surfaces + the manifest + the TESTING.md tail + the Hostinger figure rows re-aimed in-step: backend **3764 → 3777**, badge **5164 → 5177**); the docker-family P215 addenda on `docker/README.md` + `docker/z-sandbox-tests-execution_SKILL.md`; the start_log_6 forward note's P215 line; the API guide **3.99.22** (the P215 register row — NO API surface change; the p207 gate's version pin re-aimed in-step); this session log + the worklog entry + the sandbox SKILL's lessons section.
- **Leg D — the full matrix + the live proofs + the artifacts:** the whole battery (below) + the live proofs on :8000 + the CR-3 live-socket proof (the p147 suite under `TEST_PG_HOST=<the sandbox's own PG socket dir>` — the Unix-socket connection, 4/4, the exact mode the VPS runs) + the screenshots (the 375px mobile-nav drawer CLOSED + OPEN pair included — the standing TailwindCSS v4 verdict re-proven: no v4 bug at this tree).

**The fallout (the honest count):** TWO standing-gate catches on the wave's own mid-flight state, both measured and closed in-step — the p160 bare-lint gate caught the new module's TC003 (the `types.ModuleType` import — moved into the TYPE_CHECKING block), and the p213 gate caught the P215 plan landing before the poster's sprint re-aim (the corpus bump's own in-step re-aim convention closed it). Two regex lessons at authoring (the P213 wrap class: the seam expressions wrap E501 — the gate's parsers widened to the parenthesised expression, not the single line). The decouple empty-row trap measured at authoring (`TEST_REDIS_URL=` in `.env` resolves to `''`, not the default) — the CR-2 form strengthened to the P62 doctrine BEFORE the parity row could go red on a fresh rebuild.

## [3.99.47] — 2026-12-14 — P214: The app-tier doc-truth wave (the standing stale-live-figure sweep — re-run this session at the P213 tree — found the drift class P213's gate shut on the poster + Hostinger families on the app-level operator docs: the backend README's six stale rows + the TESTING guide's three + the web STARTUP_GUIDE/README pair), closed by the standing gate `tests/security/test_apptier_doc_truth_p214.py` (13 rows) + the surface corrections

**The mandate:** the owner's 2026-12-14 continuation session — the workspace refreshed from the remote (`8f0189f1` — the pull brought session_427.md only, a docs-only change; the running services re-verified intact with their PROCESSES alive — the P186 full-survival shape: PG 17 rootless on :5432 [both DBs, the schema header v1.2.65, the policy census 141], Redis :6379 PONG, the backend :8000 healthy `{"status":"healthy","database":"connected"}`, the web :3000 live at 307, the venv [Python 3.12.16 / Django 6.0.11], the vitest/playwright configs, the mobile-nav contract specs). The four 2026-12-13 audit reports re-validated at THIS tree: every code-level row closed by the P206–P211 waves; the dev-posture family IGNORED per the owner's standing instruction; R9-L6 parked per the P16 doctrine. The P213 gate module re-read with fresh eyes (the nine rows + the manifest-direct idiom); the P211 notification seam's four call sites verified; the P212 floor module re-read (three rows green); the mobile-nav shell re-read at source (the P23/FE-M1 translate-in-transition-list fix + the P13/H-2 visibility contract + the focus trap — all intact).

**The baseline re-proven BEFORE any change: pytest 3751/3751** (8:12, zero failures — the P213 matrix reproduced exactly, zero flakes) + **vitest 1314/1314 (160 files)** re-proven in-step. The posture pair re-proven clean: **pip-audit 0 known vulnerabilities / npm audit 0** (prod + full). The RED measured **13 failed / 0 passed** across the one new module `tests/security/test_apptier_doc_truth_p214.py` — every row failing on the measured stale rows exactly as the plan predicted.

**The sprint (TDD RED-first, +13 backend tests → 3764; NO production code, NO web-code change — vitest 1314 unchanged; NO schema rung — v1.2.65 holds, the census HOLDS at 42/141):**

- **Leg A — the standing app-tier doc-truth gate:** `tests/security/test_apptier_doc_truth_p214.py` — 13 rows pinning the app-level operator docs to the LIVE truth sources: the backend README's Python floor (the pyproject's `>=3.12`), the schema row (the header's v1.2.65), the NUMERIC(19,4) column census (the DB-derived 61), the pytest example paths (the real `tests/` layout), the make-command rows (the Makefile's targets + the migrate guard never a command), the endpoint rows (the live URL resolver — `{org_id}` → a zero UUID), the TESTING guide's DB name (the settings' canonical `test_ledgersg_dev`), the migration doctrine (the `--no-migrations` contract), the tail count (the manifest), the STARTUP_GUIDE's paths (no foreign absolutes), its npm scripts (the package.json's own set), its env block (the LIVE pair, the ENABLE_* trio reserved), the web README's project truth (the DEPLOYMENT pointer, not the create-next-app boilerplate).
- **Leg B — the surface corrections (GREEN 13/13):** `apps/backend/README.md` — Python 3.13+ → **3.12+**, the schema row v1.2.4 → **v1.2.65**, the NUMERIC claim 130 → **61** (DB-derived), the pytest example → `tests/integration/test_auth_api.py` + the canonical-invocation note, the `make migrate` row → the guard note (migrations permanently disabled — SQL-First), the endpoint row → `GET /api/v1/{org_id}/invoicing/documents/` + the API guide pointer; `apps/backend/TESTING.md` — the DB name → `test_ledgersg_dev`, the migration row → the doctrine row, the tail → Test Count **3764** (manifest-pinned); `apps/web/STARTUP_GUIDE.md` — the foreign paths → the repo layout, the Static Export Mode → the truth (build:server is the only production path; no build/serve script exists), the env block → the LIVE pair with the reserved trio marked; `apps/web/README.md` — the create-next-app boilerplate → a minimal project-true README (the purpose + the live-docs pointers + the canonical commands).
- **Leg C — the docs batch:** the corpus bump `scripts/bump_status_corpus_p214.py` (the ten surfaces + the manifest + the TESTING.md tail + the Hostinger figure rows re-aimed in-step: backend **3751 → 3764**, badge **5151 → 5164**); the docker-family P214 addenda on `docker/README.md` + `docker/z-sandbox-tests-execution_SKILL.md` (the F-A closure convention); the start_log_6 forward note's P214 line (a mirror refresh needs NO schema work and NO venv work); the API guide **3.99.21** (the P214 register row — NO API surface change; the p207 guide-route gate's version pin re-aimed in-step); CHANGELOG **3.99.47**; the sandbox SKILL's 8a-unvicies lessons section (the session's live lessons); this session log + the worklog entry.
- **Leg D — the full matrix + the live proofs + the artifacts:** the whole battery (below) + the live proofs on :8000 + the screenshots **2373–2380** (the login, the dashboard, the settings + settings#security, the invoices, the banking, the 375px mobile-nav drawer CLOSED + OPEN pair — the pair verified differing).

**The fallout (the honest count):** four mid-wave regex lessons (the P213 wrap-tolerance class, applied at authoring — a bold-marked tail row, a shifted closing paren, a guard-comment catch, a table-scoped anchor) + TWO standing-gate catches on the wave's own mid-flight state, both measured and closed in-step: the p178 parity gate flagged the docker README's WRAPPED expected-totals row (the bump script's single-line pair missed the mid-phrase wrap — the pair + the assert added), and the p80 runbook gate flagged the wave's own §8 tail text carrying the forbidden `ledgersg_test` literal (the wave documentation itself tripping the pin — reworded to "the wrong test-DB name"). The final full matrix re-ran clean: **3764/3764**.

## [3.99.46] — 2026-12-14 — P213: The unpinned-surface truth wave (the standing stale-live-figure sweep — re-run this session at the P212 tree — found the drift class P212's F-A closed on the docker family on TWO more unpinned surfaces: the poster's stat-tile family + the Hostinger skill's live rows)

**The mandate:** the owner's 2026-12-14 continuation session — the workspace refreshed from the remote (`96b17ec7` — the pull brought session_425.md only, a docs-only change; the running services re-verified intact with their PROCESSES alive — the P186 full-survival shape: PG 17 rootless on :5432 [both DBs at schema v1.2.65], Redis :6379 PONG, the backend :8000 healthy, the web :3000 at 307, the venv [Python 3.12.16 / Django 6.0.11]). The four `docs/Independent_Code_Review_Audit_Report_2026-12-13_{1..4}.md` reports + the external API authorization audit re-validated finding-by-finding at THIS tree: every code-level row closed by the P206–P211 waves (the closure gates green inside the baseline); the dev-posture family IGNORED per the owner's standing instruction; R9-L6 parked per the P16 doctrine; the phone/fax-masking residuals unactionable without live canonical data. The P211 notification seam + the P212 floor gate re-audited with fresh eyes (all four call sites + the three rows verified); the mobile-nav shell re-read (the P23/FE-M1 translate fix intact). **The baseline re-proven BEFORE any change: pytest 3742/3742** (7:01, zero failures — the P212 matrix reproduced exactly, zero flakes). **The posture pair re-proven clean: pip-audit 0 / npm audit 0** (the per-session cadence row). The head: the stale-live-figure sweep found the F-A drift class on the poster (the census tiles 129/39 vs the live 141/42, the no-JS/sr-only fallback 4,268 vs the badge 5,142, the prov line "sprint P178 · schema v1.2.47 · manifest 2026-12-11" + the top comment's v1.2.61 — two mutually-inconsistent stale schema versions vs the live v1.2.65, the sprint tile + both plan links twelve waves stale) + the Hostinger skill (the "backend venv (Django 6.0.10)" row + the install comment vs the pyproject's 6.0.11; the end-state figures 3594/1312 + the §11 validated-tree row + the p110 arithmetic vs the manifest's 3742/1314).

**The sprint (TDD RED-first, +9 backend tests → 3751; NO production code, NO web-code change — vitest 1314 unchanged; NO schema rung — v1.2.65 holds, the census HOLDS at 42/141):**

- **Leg A — the standing unpinned-surface truth gate:** `tests/security/test_unpinned_surface_truth_p213.py` — 9 rows pinning the poster's census tiles + the tests fallback (a11y parity: the no-JS text == the sr-only companion == the badge) + BOTH schema-version surfaces + the sprint-era tile/links + the Hostinger Django rows + the figure rows + the p110 arithmetic to the LIVE truth sources (the manifest, the schema file's VERSION header, the test-DB census [the p198 idiom], the pyproject's django pin, the docs/ plan register's highest P-number). **RED measured: 9 failed / 0 passed** at the P212 tree — every row failing on the measured stale figures.
- **Leg B — the surface corrections (GREEN 9/9):** the poster — the policies tile 129 → **141**, the objects tile 39 → **42**, the tests fallback 4,268 → **5,142** (visible fallback + sr-only companion), the prov line → "sprint P213 · schema v1.2.65 · manifest 2026-12-14", the top comment's schema row → v1.2.65 + the P213 generation note, the sprint tile → "210+ · latest P213", both plan links → `REMEDIATION_PLAN_2026-12-14_P213.md`; the Hostinger skill — the venv row + the install comment → **Django 6.0.11**, the end-state figures → **3751/1314**, the §11 validated-tree manifest row → **3751/1314/86/17**, the p110 arithmetic → **3750 + this 1 = 3751/3751** (the in-step re-aim after the corpus bump — the gate's own first catch, measured and closed in-step).
- **Leg C — the docs batch:** the corpus bump `scripts/bump_status_corpus_p213.py` (the ten surfaces + the manifest: backend **3742 → 3751**, badge **5142 → 5151** — the poster's tests tile now bumped on ALL FOUR fields, the P213 gate's own requirement); the docker-family P213 addenda on `docker/README.md` + `docker/z-sandbox-tests-execution_SKILL.md` (the F-A closure convention — the wave's addenda on BOTH surfaces); the start_log_6 forward note's P213 line (a mirror refresh needs NO schema work and NO venv work — v1.2.65 + Django 6.0.11 both hold; the rebuild simply bakes the new tree); the API guide **3.99.20** (the P213 register row — NO API surface change; the p207 gate pin re-aimed in-step); this session log + the worklog entry + the sandbox SKILL's lessons section.
- **Leg D — the full matrix + the live proofs + the artifacts:** the whole battery (below) + the live proofs on :8000 + the screenshots **2365–2372** (the login, the dashboard, the settings + settings#security, the invoices, the banking, the 375px mobile-nav drawer CLOSED + OPEN pair — the pair verified differing).

## [3.99.45] — 2026-12-14 — P212: The dependency-security wave (the standing pip-audit posture check — re-run this session at the P211 tree — surfaced SEVEN CVEs in exactly one package, django 6.0.10, every one fixed in the same-line 6.0.11 patch release: CVE-2026-132092 [the `range`/`in`-lookup SQL-injection row, the one with live exposure through the ORM lookup path] + CVE-2026-132809 / -124827 [the gis pair — inert here] + CVE-2026-127929 / -119642 [the admin changelist pair — inert in production, ENABLE_ADMIN defaults false] + CVE-2026-115868 [truncatechars_html] + CVE-2026-125673 [UpdateCacheMiddleware] — the bump closes all seven at minimal risk; the npm twin re-proven clean in-step [npm audit: 0, prod + full])

**The mandate:** the owner's 2026-12-14 continuation session — the workspace refreshed from the remote (`adfd033c` — the pull brought session_423.md only, a docs-only change; the running services re-verified intact: PG 17 rootless on :5432 [both DBs, the schema header v1.2.65], Redis :6379 PONG, the backend :8000 healthy, the rls daemon :8001, the web :3000 [307], the venv [Python 3.12.16 / Django 6.0.10], the vitest/playwright configs, the mobile-nav contract specs) → the four `docs/Independent_Code_Review_Audit_Report_2026-12-13_{1..4}.md` reports + the external API authorization audit re-validated at THIS tree (every code-level row closed by P206–P211; the dev-posture family IGNORED per the standing instruction; R9-L6 parked; the residual phone/fax masking unactionable without live data) → the P211 deliverable re-audited with fresh eyes (the notification templates' claims verified against the code: the disable DOES revoke every session, the recovery-code consume DOES clear the whole ladder, the success DOES reset the ladder; the AgentMail probe credential-clean; the pin sweep consistent; the corpus surfaces 5139 = the manifest) → **the standing security-posture check re-run: pip-audit found 7 vulnerabilities in django 6.0.10 — the wave's head** (+ the F-A docs gap: the docker-family addendum surfaces stopped at P210). The plan: `docs/REMEDIATION_PLAN_2026-12-14_P212.md`.

**The baseline re-proven BEFORE any change: pytest 3739/3739** (7:16, zero failures — the P211 matrix reproduced exactly). The RED measured **1 failed / 2 passed** across the one new module `tests/security/test_dependency_security_floor_p212.py` (3 rows: the CVE-floor row RED at [6, 0, 10]; the manifest↔venv coherence row + the floor-constant row the passing controls).

**The sprint (TDD RED-first, +3 backend tests → 3742; NO web-code change — vitest 1314 unchanged; NO schema rung — v1.2.65 holds, the census HOLDS at 42/141):**

- **Leg A — the dependency-security floor gate:** `tests/security/test_dependency_security_floor_p212.py` — the CVE floor row (the installed Django ≥ 6.0.11, the seven-CVE register named in the module docstring), the manifest↔venv coherence row (the pyproject's `django==X` equals the INSTALLED version — the P9/S-4 root-stub's own lesson class), the floor-constant self-check. GREEN: the pyproject bump `django==6.0.10` → `django==6.0.11` + the venv reinstall (the editable install re-resolves — `Successfully installed django-6.0.11`).
- **Leg B — the posture re-proof:** pip-audit on the bumped venv → **0 known vulnerabilities** (the transcript: "no vulnerabilities found" — only the editable-skip table); npm audit → **0** (prod + full). The "zero known advisories" claims re-anchored to the re-proven posture.
- **Leg C — the docs batch + the F-A closure:** the README badge/tree/tech-table/H-8-H-9 row (Django 6.0.11); the CLAUDE H-8+H-9 row; the AGENTS stack lines; the sandbox SKILL's pinned-stack line; **the F-A closure** — the P211 + P212 addenda written on `docker/README.md` + `docker/z-sandbox-tests-execution_SKILL.md` (the P211 wave had bumped the runner's expect-lines + the corpus surfaces but missed these two unpinned addendum surfaces — they read 3726/5126 while the runner read 3739); the runner's expect-lines re-aimed 3739 → **3742**; the start_log_6 forward note's P212 line (the mirror refresh must REBUILD the image so the manifest's django==6.0.11 flows into the baked venv — no schema work); the API guide 3.99.19 (the p207 gate pin re-aimed in-step); this entry; the heads re-verified (the corpus surfaces unchanged at 3739/1314/86 — **the count moves to 3742 only in the manifest + the surfaces the bump script re-stamps**).
- **Leg D — the full matrix + the live proofs + the artifacts:** pytest **3742/3742** (the bump moved ZERO existing tests — the only delta the module's own 3 rows) · vitest 1314 · tsc 0 · eslint 0E/0W · ruff ×2 0 + bare · mypy ratchet + the tests pin · rls_smoke 17/17 · the docker gates · e2e:full 86/86 (the mobile-nav family inside — the standing TailwindCSS v4 verdict re-proven) · the corpus surfaces + the badge 5139 → **5142** · the env sweep zero-drift · the screenshots · the session log + the worklog + the commit + the SSH-wrapper push.

## [3.99.44] — 2026-12-14 — P211: The out-of-band security-notification wave (audit report 1's F-09 closed at last — the LOW row that waited on the owner's SMTP side through P207/P209/P210, the AgentMail credentials arrived this session: the three notification kinds MFA_DEVICE_LOCKED / MFA_DISABLED / RECOVERY_CODE_USED ride the P197 outbox seam — queue-in-transaction + best-effort dispatch, the availability doctrine, the bounded-retry drain; schema rung v1.2.65 — CONSTRAINT-WIDENING ONLY, the census HOLDS at 42/141)

**The mandate:** the owner's 2026-12-14 continuation session — the workspace refreshed from the remote (`927ea351` — the pull brought session_421.md only), the environment survived intact (PG 17 rootless, Redis, the backend :8000 healthy, the rls daemon :8001, the web :3000 live, the venv [Python 3.12.16 / Django 6.0.10], the vitest/playwright configs, the mobile-nav contract specs). The four `docs/Independent_Code_Review_Audit_Report_2026-12-13_{1..4}.md` reports re-validated finding-by-finding at THIS tree: every code-level row is closed by P206–P210; the dev-posture family stays IGNORED per the owner's standing instruction (the z_sandbox tunnels are the intentional dev/demo environment); R9-L6 stays parked per the P16 doctrine. The ONE actionable open row across all four reports: **F-09** — "No out-of-band notification for security events … a legitimate user is never told about repeated TOTP failures, a lock, or a recovery code being burned. Fix: transactional email on MFA_DEVICE_LOCKED, MFA_DISABLED, recovery-code use (and 'N codes left')" — the row that waited on the owner's SMTP side, and the owner supplied the live credentials THIS session (AgentMail — smtp.agentmail.to:465 SSL, the inbox as the user, the API key as the password). The remediation executed TDD-first — the full RED measured **12 failed / 1 passed** (the census-holds row passed pre-fix: the constraint-widening rung adds no object) across the one module `tests/core/test_security_notifications_p211.py` (13 rows: the kind rung 5 + the notification seam 5 + the settings knobs 3). The plan: `docs/REMEDIATION_PLAN_2026-12-14_P211.md` (the §0a source-validation ledger, every row measured at THIS tree).

**Leg A — the kind rung v1.2.65 (CONSTRAINT-WIDENING ONLY):** `core.email_outbox.kind`'s CHECK widens with the three notification kinds — `MFA_DEVICE_LOCKED`, `MFA_DISABLED`, `RECOVERY_CODE_USED` — the DROP + re-ADD block in the schema's VERSION CHANGELOG section (the idempotent form every §13 rung carries; the fresh-load CREATE TABLE block widens in-step), applied to BOTH live DBs this session. NO new object: **the census HOLDS at 42/141** (the constraint is replaced, nothing is added). The model registry (`EmailOutbox.KINDS`) gains the three rows; the p197 table-shape row's kind-set assertion widened in-step; the version pins sweep v1.2.64 → v1.2.65 across the 34 gate files (the P204 in-step convention, `scripts/pin_sweep_p211.py` — assert lines only, the historical attribution comments stay at their named version); DEPLOYMENT §13's ladder gains the v1.2.65 row.

**Leg B — the notification seam + the four sites:** the new `apps/core/services/security_notification_service.py` (the F-09 dispatcher — four thin functions riding `send_via_outbox`: the TOTP lock with the unlock-window minutes, the passkey twin's lock with the arm word, the disarm, the recovery-code consume with the audit's own "N codes left" count) + the three plain-text templates under `apps/core/templates/core/email/` (the breach-alert pattern: the calm copy, the never-click-a-link doctrine, the plain-text shape). The four call sites: `mfa_service._record_wrong_code`'s lock transition (the minutes derive from the row's own `locked_until`), `webauthn_service._charge_required_probe`'s twin (the earliest live-set lock window), `mfa_service.deactivate` (AFTER the atomic tail — the audit row is the fail-closed evidence inside the transaction; the email is the courtesy that never rolls a completed disarm back), `_consume_recovery_code` (the remaining count after the single-use consume). The availability doctrine holds end-to-end: the `_notify` seam swallows even the queue-write failure class (the p112 broad-except freeze honestly bumped 55 → 57 with the in-step note), pinned by the module's control row — a transport failure leaves the durable PENDING row (the drain retries it) and NEVER breaks the lock/consume/disarm.

**Leg C — the production SMTP knobs:** `config/settings/production.py` gains the EMAIL (SMTP) block — the six `config()`-read knobs (EMAIL_BACKEND / EMAIL_HOST / EMAIL_PORT / EMAIL_USE_SSL / EMAIL_HOST_USER / EMAIL_HOST_PASSWORD); **every default is Django's own**, so a host that sets nothing keeps the pre-P211 posture byte-identically (the smtp backend against localhost:25, no credentials, no SSL). The dev/service profiles stay console — UNTOUCHED per the owner's standing instruction (the z_sandbox dev env). The `.env.example` pair (the backend template's six executable rows + the root index's map rows) + DEPLOYMENT §12.4's rewrite (the wired state: the six-knob block, the AgentMail worked example, the outbox doctrine note — no live credential ever committed).

**Leg D — the live AgentMail SMTP proof (the owner's side, this sandbox):** `scripts/p211_agentmail_smtp_probe.py` — a standalone probe reading every credential from ENV ONLY (never literals, never echoed, the env file shredded after the run): the SSL session to smtp.agentmail.to:465, the login (the API-key-as-password shape), the three notification-shaped sends to the owner's OWN inbox (self-addressed — zero third parties), and the IMAP arrival check (imap.agentmail.to:993, the SUBJECT search form the provider supports). **The transcript: SMTP login OK — the three sends OK — the IMAP arrival OK (both probe batches landed, verified by the inbox header inspection).** F-09's live evidence complete: the relay works, the notification payloads transmit, the delivery is verifiable.

**The matrix (this session's own runs):** the baseline re-proven BEFORE any change: pytest **3726/3726** (the P210 matrix reproduced exactly, zero flakes, 403s). Post-change: pytest **3739/3739** (+13 — the honest fallout measured by the full matrix at exactly 5 in-step rows, each closed: the p197 model-map kind-set row widened, the p112 broad-except freeze bumped 55 → 57 with the note, the bare-gate I001 import-sort fix, the scripts-gate trailing-whitespace/E501/E741 fixes) · vitest **1314/1314** (160 files — no web-code change this wave) · tsc 0 · eslint 0E/0W · ruff ×2 0 (product + scripts) + the bare gate · mypy ratchet 0/0 (product) + **the tests pin HOLDS at 3441/3441** (the module's 6 initial typing rows fixed in-step) · rls_smoke **17/17 as ledgersg_app** · the docker backend-stack gates **71/71** (the p110 fresh-boot ON_ERROR_STOP load family included) · e2e:full **86/86** (the canonical runner — the mobile-nav family inside, **the standing TailwindCSS v4 verdict re-proven: no v4 bug at this tree**) · the corpus-drift gate 4/4 (the badge **5126 → 5139**, `scripts/bump_status_corpus_p211.py` — the ten surfaces + the README expected-comment) · the env sweep zero-drift (41 config() reads ⊆ the 44 template keys — the six new SMTP rows templated, the sweep re-stamped in both .env.example files) · the live SMTP proof (Leg D above).

**Docs:** the P211 plan + this CHANGELOG entry + DEPLOYMENT §12.4's rewrite + §13's v1.2.65 ladder row + §7's expected line · the corpus bump across the ten surfaces (README/CLAUDE/PAD/AGENTS/the docker family/the poster/the sandbox SKILL/DEPLOYMENT) · the sandbox SKILL's §8a quindecies lesson (the notification wave's own row) · the session log `docs/session_422.md` + the worklog entry · the screenshots (the session's numbered set — the login page, the dashboard, the settings/security surfaces, the 375px mobile-nav drawer pair) · the commit to main + the SSH-wrapper push.

## [3.99.43] — 2026-12-14 — P210: The read-posture unification wave (the external API authorization audit's six validated findings closed — `docs/external_api_authorization_audit_report_to_validate_via_code_review.md`, the independent z-sandbox container verification log: an 81-probe live authorization sweep of the Viewer role against the public tunnels, "no authorization bypass found — Viewer is genuinely read-only", the six contract-consistency rows closed TDD-first: the banking 403 plain-string family X-1 joins the P209 typed envelope — the ten sites raise the typed `permission_denied`, the message text unchanged so the toast UX is byte-identical; the fiscal-year list read spill X-2 retired — the class-level `CanCreateJournals` gated nothing but the GET (the view is GET-only), the read joins the sibling periods posture, member-open; the GST returns read gate X-3 — the list/detail GETs member-open (the read-only Viewer doctrine: the dashboard already surfaces the GST figures; the four sibling GST reads were member-open), every write keeps `CanFileGST` at the method level, the typed refusal; the global-role seed idempotence X-4 — schema rung v1.2.64, the §14a five INSERTs become the guarded `WHERE NOT EXISTS` form (Postgres UNIQUE(org, name) treats NULL orgs as DISTINCT, so a re-run of the seed silently appended a second Owner/Viewer/… row — the audit's live substrate carried exactly the duplicate pair; the census HOLDS at 42/141, DATA-SEED ONLY, nothing applies to an existing DB); the guide's P196 register→login example X-5 gains the P197 verified-gate annotation (the trap the audit's own first harness run fell into — the fresh-account login answers the state-blind 401 until the emailed link is confirmed); the contact DELETE X-6 joins the P106 bodyless-204 verb contract — RFC 9110 §9.3.5, the org deactivate and member revoke already answer bodyless 204s, the web hook discards the response)

**The mandate:** the owner's 2026-12-14 continuation session — the workspace refreshed from the remote (`be1a0feb` + the pull's four new files: the external API authorization audit report, the hostinger VPS pair, session_419.md the raw narrative log), the environment survived intact (PG 17 rootless, Redis, the backend :8000 healthy, the web :3000 live, the venv [Python 3.12.16 / Django 6.0.10], the vitest/playwright configs, the mobile-nav contract specs). The audit's six findings cross-validated at THIS tree (`de5c24f3`) before planning; the remediation executed TDD-first — the full RED measured **13 failed / 9 passed** across the five new modules before any fix (A: 5F/1P · B-fiscal: 2F/1P · B-gst: 2F/5P · D: 2F/1P · C: 2F/1P). The plan: `docs/REMEDIATION_PLAN_2026-12-14_P210.md`.

**Leg A — X-1 (the banking 403 typed-envelope family):** the audit's finding 1 — "Four different 403 body shapes … banking is the outlier against the typed-envelope doctrine." Post-P209 the other three families were already unified; the banking family's TEN sites (the bank-account create/patch/delete trio, the payments receive/make/void/allocate quad, the transaction import, the reconcile/unreconcile pair) returned the plain-string `{"error": "You do not have permission to …"}` body. The fix: every site raises the typed `PermissionDenied` (`{"error":{"code":"permission_denied","message":"<the same text>","details":{}}}`) — the message text unchanged, the toast UX byte-identical, the LAST plain-string 403 in the API closed. The capable control: a `can_manage_banking` member reaches the serializer (the gate no longer blocks the capable caller).

**Leg B — X-2 + X-3 (the read-posture pair):** the audit's findings 2 and 3 — the fiscal-year list 403'd the Viewer while the sibling periods view didn't (`CanCreateJournals` at class level over a GET-only view — the docstring's stale "POST: Create new fiscal year" named a method that never existed; the write gate gated nothing but the read), and the GST returns list/detail reads 403'd the Viewer while the four sibling GST reads (F7/LPA proposals, deadlines, turnover status) were member-open. The intent decision (the audit's own open question, taken per the standing best-judgment mandate): **read-only visibility IS the intent** — the P14/M-5 doctrine names the Viewer read-only, the dashboard already surfaces the GST figures to the Viewer. The fix: `FiscalYearListView` drops the class-level write gate (the read joins the sibling posture, member-open); `GSTReturnListCreateView` and `GSTReturnDetailView` drop the class-level `CanFileGST` — the GETs member-open, the POSTs (the create path and the F5 recompute) keep the gate at the METHOD level (the typed refusal).

**Leg C — X-4 (the seed-idempotence rung v1.2.64):** the audit's finding 4 — two identical NULL-org Owner rows on its live substrate, seeded 11 minutes apart (Postgres UNIQUE(org, name) cannot dedupe NULL-org rows; the bare multi-row VALUES INSERT had no guard). The fix: the §14a "System Roles" seed becomes the five guarded `INSERT … SELECT … WHERE NOT EXISTS (SELECT 1 FROM core.role WHERE org_id IS NULL AND name = …)` statements — a re-run of the block is a no-op (the other §14 seed families carry explicit PKs whose re-run fails LOUD; the roles family was the silent-duplicate outlier). The schema rung **v1.2.64** (DATA-SEED ONLY — no new object, **the census HOLDS at 42/141**, the fresh-boot ON_ERROR_STOP load re-proven green; nothing applies to an existing DB — existing substrates carrying pre-P210 duplicates keep their rows [the guard prevents the class, never performs surgery]). The version pins sweep v1.2.63 → v1.2.64 across the 35 gate files (the P204 in-step convention); DEPLOYMENT §13's ladder gains the v1.2.64 row.

**Leg D — X-6 (the contact DELETE verb):** the audit's finding 6 — "contact DELETE returns 200 soft-deactivate while member revoke/org deactivate return 204." The repo's own doctrine is the P106 row (the org deactivate's bodyless 204 per RFC 9110 §9.3.5). The fix: the contact DELETE answers the bodyless 204 (the soft-deactivation itself unchanged; the web hook discards the response — verified; the Viewer 403 gate unchanged). **Leg E — X-5 (the guide annotation, docs-only):** the P196 §2 register→login example gains the P197 verified-gate annotation — the fresh-account login answers the state-blind 401 until the emailed link is confirmed (the exact trap the audit's first harness run fell into); the scripted harnesses MUST insert the confirm between register and login.

**The matrix (this session's own runs):** the baseline re-proven BEFORE any change: pytest **3704/3704** (the P209 matrix reproduced exactly, zero flakes). Post-change: pytest **3726/3726** (+22, ZERO fallout — the honest fallout measured by the full matrix at exactly 0 failures: the changes were fully contained, the only in-step fix was the DEPLOYMENT §13 ladder row the p91 gate caught) · vitest **1314/1314** (160 files — no web-code change this wave) · tsc 0 · eslint 0E/0W · ruff ×2 0 (product + scripts) + the bare gate · mypy ratchet 0/0 (product) + **the tests pin HOLDS at 3441/3441** (the P210 modules fully typed — the 4 initial dict-type-arg rows fixed in-step) · rls_smoke **17/17 as ledgersg_app** (the :8001 daemon restarted onto the remediated tree) · the docker backend-stack gates **60/60** (the p110 fresh-boot ON_ERROR_STOP load + the census 42/141 with the guarded seed) · the corpus-drift gate 4/4 (the badge **5104 → 5126**, `scripts/bump_status_corpus_p210.py` — the ten surfaces + the README expected-comment) · the env sweep zero-drift (38 keys, no new env rows) · the live proofs on the restarted :8000 (the fiscal-year read 200, the GST returns read 200, the contact DELETE 204 bodyless, the capable banking caller reaching the validation layer — the external audit's own harness shape: register → stamp → login → org → probes, zero residue).

## [3.99.42] — 2026-12-14 — P209: The envelope unification wave (the P208 forward register's named head: the JSON 404/500 fallback handlers for /api/ — R9-L1's production half, the malformed-UUID/unknown-sub-route HTML finally answers the typed envelope; the DRF-native error-envelope unification F-08 — every serializer 400 / detail-only 401-405-429 shape rides the ONE `{"error":{code,message,details}}` contract, the field errors under `details.field_errors`; the lock-cap operator unlock R9-L2 — the new `mfa_unlock_totp_device` command, the reseal precedent's own shape; the dashboard threshold rename R9-L8 — `gst_threshold_amount` → `current_turnover`, the alerts twin misnomer becomes `gst_threshold_limit`; schema rung v1.2.63 — FUNCTION rider + CONSTRAINT rider, the census HOLDS at 42/141)

**The mandate:** the owner's 2026-12-14 continuation session — the four `docs/Independent_Code_Review_Audit_Report_2026-12-13_{1..4}.md` reports' remaining rows taken from the P208 §2 forward register, cross-validated at THIS tree (`c246b5f9`), the remediation executed TDD-first (every RED measured before its fix: the full RED measured **23 failed / 6 passed** across the four modules). The dev-posture family (the z_sandbox tunnel `ledgersg.jesspete.shop` / `ledgersg-api.jesspete.shop`, the demo credentials, the DEBUG profile, the mirror's settings) stays IGNORED per the owner's standing instruction. The plan: `docs/REMEDIATION_PLAN_2026-12-14_P209.md` (the §0a source-validation ledger, every row measured at THIS tree).

**Leg A — R9-L1's production half (report 2's Low, the envelope family's own head): the JSON 404/500 handlers.** The audit's live evidence: `…/documents/not-a-uuid/` and unknown sub-routes returned Django's HTML — with DEBUG=False (the production and testing profiles) the plain HTML 404 page, breaking every scripted consumer (the API-first e2e doctrine). The fix: `handler404` + `handler500` registered in the ROOT urlconf — both answer the typed JSON envelope for every `/api/` path (the malformed-UUID converter miss, the unknown sub-route, the namespace typo); every non-API path keeps Django's default HTML behaviour (the passthrough control pinned). The DEBUG=True technical page in the z_sandbox dev profile stays IGNORED per the owner's standing instruction (the R9-H2 dev-profile rider: with DEBUG=True Django short-circuits the handlers — never touched).

**Leg B — F-08 (the breaking half, "every consumer surfaces at once" per the P208 register): the DRF-native envelope unification.** One seam in `custom_exception_handler`: after the DRF fallback, every non-envelope body is wrapped — the serializer ValidationErrors become `{"error":{"code":"validation_error","message":"<field: first-msg>","details":{"field_errors":{field:[msgs]}}}}` (the message the web's own `extractDrfFieldErrors` built — the toast UX is byte-identical), and the detail-only shapes (NotAuthenticated 401, AuthenticationFailed, PermissionDenied 403, NotFound 404, MethodNotAllowed 405, ParseError, NotAcceptable, UnsupportedMediaType, Throttled 429) map through the typed `_DRF_NATIVE_CODE_MAP` code table with DRF's own detail string as the message. The consumer sweep: the corpus' 400-path field asserts moved in-step (10 rows across 7 files — the honest fallout measured by the post-GREEN full matrix at exactly 15 failures: the 10 envelope rows + the action-vocabulary single-source gate + the lint gates + the DEPLOYMENT §13 ladder row, each closed in-step); the web `api-client.ts` reads `error.details.field_errors` for the `ApiError.errors` map (the legacy raw-shape reader kept as the fallback for the pre-P209 mocks); the vitest rows updated + two new contract rows; the API guide's unified-envelope contract section.

**Leg C — R9-L2 (report 2's Low): the lock-cap operator unlock.** The audit's evidence: the 10th wrong-code lock writes the 100-year `DEVICE_LOCK_CAP_WINDOW` and "no support unlock path is documented" — an owner who lost the recovery codes had NO path. The fix is the audit's own named shape ("add an operator unlock"): the NEW management command `mfa_unlock_totp_device` (the `mfa_reseal_devices` precedent's own contract — dry-run by default, `--commit` to write, `--user <email-or-uuid>` for ONE account, the full ladder reset [locked_until/lock_count/failed_attempts — the next wrong code starts at rung #1], zero-secret logging, the audit row `MFA_DEVICE_OPERATOR_UNLOCK` through `AuditEventLog.emit` on the auth shape). The schema rung **v1.2.63** (FUNCTION rider + CONSTRAINT rider — the auth-shape action vocabulary gains the word; the `chk_event_log_action` CHECK re-derives with it, the P194 drop+re-add form; **the census HOLDS at 42/141**; the version pins sweep v1.2.62 → v1.2.63 across the 36 gate files, the P204 in-step convention). NO HTTP unlock surface (an attacker-reachable unlock endpoint is the opposite of the lock's purpose — the operator shell is the recovery channel the audit itself names). The recovery-path documentation lands in DEPLOYMENT §12's MFA runbook + the guide's `mfa_locked` copy.

**Leg D — R9-L8 (report 2's Low): the dashboard threshold rename.** The audit's evidence: the dashboard body carried `gst_threshold_amount: "SGD 1,300.15"` (the CURRENT rolling 12-month turnover, not a threshold) beside `gst_threshold_limit`. The worse twin found validating at THIS tree: the alerts endpoint emitted `gst_threshold_amount` carrying a DIFFERENT value — `str(GST_THRESHOLD_LIMIT)`, the limit itself (the same key name, two endpoints, two meanings). The fix: the dashboard's field renames to `current_turnover` (the value it actually carries); the alerts endpoint's key renames to `gst_threshold_limit` (its own value); `gst_threshold_status`/`gst_threshold_utilization` (already the integer percent, correctly named) unchanged; the web sweep (the zod schema field, the render line, the vitest mock, the e2e mock) + the guide's field table.

**The riders:** F-11 (the FILED self-attestation copy — the guide's filing section now states "FILED here means recorded as filed, not accepted by IRAS" + the late-filing facts the app already computes); F-12 (the step-up ergonomics — the web's `StepUpPrompt` already threads the scope [the P202 stamp], verified at this tree; the closure documented, the 30-second TOTP window pin is the RFC's own anti-replay, not a defect). R9-L6 (the UEN checksum) stays parked per the P16 doctrine (ACRA-conditional); F-09 (the out-of-band notifications) stays the owner's side.

**Matrix:** pytest 3704/3704 (+28) · vitest 1314/1314 (+2) · e2e:full 86/86 (mobile-nav 17/17 — the standing TailwindCSS v4 verdict re-proven: no v4 bug) · mypy 0/0 (product) + the tests pin HOLDS at 3441 (the P209 modules fully typed) · tsc 0 · eslint 0E/0W · ruff ×2 0 + the bare gate · rls_smoke 17/17 · corpus badge 5074 → **5104** (`scripts/bump_status_corpus_p209.py` — the ten surfaces). **Schema rung v1.2.63** (FUNCTION + CONSTRAINT rider, the census HOLDS at 42/141; the version pins swept across the 36 gate files). **Committed to main and pushed** via the SSH wrapper.



## [3.99.41] — 2026-12-14 — P208: The filing-seam four-eyes wave (the P207 forward register's named head: the org-level maker-checker toggle R9-M2 — `require_four_eyes_filing` rides the P157 policy registry, reviewer≠filer enforced regardless of member census when on, the single-user fallback documented; the manual-journal control-account guard R9-M1's remaining half — the schema's own `coa.account.is_control` doctrine finally enforced at the API; the frequency-transition control R8-L2 — MONTHLY↔QUARTERLY refuses while live returns exist; the Box-13 variance gate + the BCRS deposit guard F-06 — the non-gating warning becomes the REVIEWED attestation; NO schema rung — the census HOLDS at 42/141, the pins stay v1.2.62)

**The mandate:** the owner's 2026-12-14 continuation session — the four `docs/Independent_Code_Review_Audit_Report_2026-12-13_{1..4}.md` reports' remaining rows taken from the P207 §2 forward register, cross-validated at THIS tree (`b2f05fe0`), the remediation executed TDD-first (every RED measured before its fix: the full RED measured 18 failed / 11 passed across the four modules). The dev-posture family (the z_sandbox tunnel, the demo credentials, the DEBUG profile, the mirror's settings) stays IGNORED per the owner's standing instruction. The plan: `docs/REMEDIATION_PLAN_2026-12-14_P208.md` (the §0a source-validation ledger, every row measured at THIS tree).

**Leg A — R9-M2 (report 2's Medium, the forward register's own named head): the four-eyes filing toggle.** The audit's live evidence: the same Owner moved COMPUTED → REVIEWED → FILED within one second (reviewer == filer, MFA disabled) — the P154 segregation gate fires only at ≥2 filing-capable members, and the P150 grandfather window passes factor-less privileged actors for 14 days. The fix, the audit's own named shape (b): the organisation policy key `require_four_eyes_filing` (body `{"enabled": true}`) riding the P157 registry (the validator, the registry row, the description, the `PUT /{org_id}/settings/policies/{key}/` upsert, the member-readable list) — and the `file_return` strict arm: knob ON, reviewer==filer refuses REGARDLESS of the member census (the typed `reviewer_filer_same`, the message naming the knob's own remedy: add a second filing-capable member or turn the policy off — the toggle IS the documented single-user fallback). Knob off/absent: the P154 count-based gate unchanged (zero regression, pinned). The docs half (c): the guide's step-up-on-filing claims now state the 14-day grandfather window next to the claim (the misreadability the audit actually flagged). The audit's part (a) — shortening the P150 window — deliberately NOT taken (the repo's documented onboarding tolerance; an owner policy decision).

**Leg B — R9-M1's account-class half (report 2's Medium): the manual-journal control-account guard.** The audit's live repro: a MANUAL entry `DR 1010 / CR 2600 GST Output Tax` returned 201 — the GL GST liability moved with NO Box 6 movement (the silent GL-to-F5 reconciliation break). The schema's own `is_control` column comment has said it all along: "Control accounts (AR, AP) receive postings only from sub-ledger documents, not manual journals" — the API never enforced it. The guard: `JournalService.create_entry` refuses MANUAL lines on `is_system OR is_control` accounts (the typed `system_control_account` naming the offending account + the sanctioned paths); the REVERSAL flow and every system posting word stay exempt. The fixture alignment: `tests/conftest.py::test_accounts` now mirrors the real seed's flags (pre-P208 it stamped `is_system=True` on EVERY account — the divergence the guard would have fired on every revenue line); the in-step corpus sweep moved the affected MANUAL-entry fixtures off the system accounts (the intent of every touched test preserved — balance, locking, concurrency, pagination; 20 files swept in-step).

**Leg C — R8-L2 (report 4's Low): the frequency-transition control.** The settings PATCH can no longer change MONTHLY ↔ QUARTERLY while live (DRAFT/COMPUTED/REVIEWED) returns exist — the typed field error names the live count + the controlled path (close/file the live returns first, then change the frequency; the calendar regenerates). The caller's OWN frequency word alone fires the census — the P207 IGDS monthly FORCE (the statutory obligation riding the approval) bypasses by construction (the check runs before the force injection).

**Leg D — F-06 (report 1's Low): the Box-13 variance gate + the BCRS deposit guard.** (a) The invoice-line serializer refuses an `is_bcrs_deposit` line whose account resolves (the repo's own Box-13 GL basis pair — REVENUE + OTHER_INCOME, the FK-code/char COALESCE) to a revenue account — the typed field error names the class (a deposit is a liability movement, never revenue) + the deposits-liability remedy; (b) `file_return` refuses the FILED transition from COMPUTED when `box13_gl_variance != 0` — the typed `box13_variance_review_required` (the review transition IS the attestation the compute's own warning always demanded; REVIEWED still files; zero-variance COMPUTED still files directly).

**NO schema rung** (the census HOLDS at 42/141, the pins stay v1.2.62 — every leg is application-level). **Matrix:** pytest 3676/3676 (+29) · vitest 1312/1312 · e2e:full 86/86 · mobile-nav 17/17 (the standing TailwindCSS v4 verdict re-proven — no v4 bug) · ruff ×2 0 + the bare gate · mypy 0/0 (product) + the tests pin HOLDS at 3441 (the P208 modules fully typed) · tsc 0 · eslint 0E/0W · corpus badge 5074. **Docs:** the P208 plan, CHANGELOG 3.99.41, the API guide 3.99.15 (the four-eyes policy key section + the grandfather-window claim fix + the variance-gate contract), DEPLOYMENT §16, the corpus bump across the ten surfaces, the docker/ family P208 addenda (3676/1312/86), the sandbox SKILL, the screenshots (session 416), the worklog + the session log.

## [3.99.40] — 2026-12-14 — P207: The MFA-policy resolver wave (the 2026-12-13 audits' highest remaining finding closed — the org-policy MFA lookup's RLS invisibility under the app role on auth routes, the fail-open R8-H3, closed by the SECURITY DEFINER resolver the audit's own fix names; the IGDS onboarding seam F-02 — `igds_approved` finally has a write surface, the remedy the P206 file-seam refusal message promises; the registration-date bound F-07; the API-guide route sweep R9-L5 with its doc-test; schema rung v1.2.62 — FUNCTION ONLY, the census HOLDS at 42/141)

**The mandate:** the owner's 2026-12-14 continuation session — the four `docs/Independent_Code_Review_Audit_Report_2026-12-13_{1..4}.md` reports' remaining rows taken from the P206 §2 forward register, cross-validated at THIS tree (`70dd2b60`), the remediation executed TDD-first (every RED measured before its fix). The dev-posture family (the z_sandbox tunnel `ledgersg.jesspete.shop` / `ledgersg-api.jesspete.shop`, the demo credentials, the DEBUG profile, the mirror's settings) stays IGNORED per the owner's standing instruction. The plan: `docs/REMEDIATION_PLAN_2026-12-14_P207.md` (the §0a source-validation ledger, every row measured at THIS tree).

**The head (R8-H3, report 4's HIGH — the P206 forward register's own named head):** the org-policy MFA consult's RLS invisibility CLOSES. `enforced_mfa_bindings` read `core.organisation_setting` for the `require_mfa_for_roles` knob rows — on the auth routes the middleware sets ONLY `app.current_user_id` (no org GUC), and the table's generic SELECT policy is `org_id = core.current_org_id()`, so under the documented `ledgersg_app` serving role the policy query returned NO rows and `bindings` was empty: a factor-less member of a knob-listed role, past the 14-day grace window, was treated as having no enforcing bindings at login/refresh (the fail-open in the control meant for otherwise-unprivileged roles — the audit's complete source/SQL trace). The fix is the audit's own named shape: **`core.resolve_enforced_mfa_bindings(p_user_id)` — the SECURITY DEFINER resolver** (schema rung **v1.2.62, FUNCTION ONLY** — no table, no policy, no trigger, no index; the census HOLDS at 42/141, the P134 role-rung precedent; the pinned `search_path` + STABLE — the `audit.append_event` M-6a discipline; owned by the schema-loading superuser — the §19 doctrine's own documented behaviour for SECURITY DEFINER functions). The resolver returns ONLY the caller's accepted org/role binding rows (the exact triple the refusal's own disclosure always carried — no new tenant data surfaces; a foreign user's consult returns nothing); the RLS policy itself is UNTOUCHED (the audit's "do not weaken" row — the app-role context still cannot read the table directly, pinned by the A1 row). `enforced_mfa_bindings` consults the resolver through the request connection — under the app role the consult finally WORKS, and the login/refresh gates see the binding they must enforce. The app-role rows (the `_connect_as_app` p65 precedent, committed substrate): (A1) the ORM knob read returns ZERO rows under the app-role auth context — the fail-open re-proven live at this tree; (A2) the resolver returns the binding triple under the SAME context; (A3) a foreign consult returns nothing (the no-cross-tenant row); (A3b) an unlisted role is not a binding; (A4/A4b) the consult's dict shape unchanged (the P157 family re-runs green); (A5/A5b) the login gate refuses the past-window listed actor + the within-window grandfather passes; (A6) the source pins + the census row. The app-role HTTP regression the audit names (a non-privileged listed role + the expired window, login AND refresh) runs as the live `:8001` app-role server proof this session (the `rls_smoke` convention — `DB_USER=ledgersg_app`).

**The IGDS onboarding seam (R1-F-02, the P206 refusal message's own promised remedy):** `igds_approved` finally has a write surface — `PATCH /{org_id}/settings/` accepts `igds_approved` (a BooleanField under the `gst_settings` step-up scope — the tax-registration shape, the audit's own scope row; the source pin B6). The approval REQUIRES GST registration (the typed 400 mirrors the `chk_igds_requires_gst` DB CHECK — the P11/M-5 doctrine); setting it TRUE **FORCES `gst_filing_frequency=MONTHLY`** (IRAS: IGDS-approved businesses file monthly — both fields named in `updated_fields`), and a payload carrying a non-monthly frequency while IGDS stands REFUSES with the field error (the monthly obligation is hard — the contradictory word is refused loudly, never silently overridden; the hard-monthly refusal covers the PATCH that tries to move off MONTHLY while the approval stands). The settings GET envelope carries `igds_approved`, and the org payload (`OrganisationSerializer` — the org detail/list rows) gains `igds_approved` + `gst_filing_frequency` (F-02's exposure row + F-07's visibility row — the org payload's frequency was invisible before). Pre-P207 the whole Boxes 18-21 section, the monthly obligation, and the P206 file-seam refusal's named remedy exercised a state no write surface could reach except by direct SQL.

**The registration-date bound (R1-F-07's date half):** `POST /auth/organisations/` and `PATCH /{org_id}/settings/` refuse a `gst_reg_date` more than 30 days in the future with the typed field error (the audit's own live repro `2099-01-01` → 201 pre-P207); a near-future effective-date registration within the tolerance passes; past dates and today are unchanged (the instance-merged shape for the PATCH — the P11/M-5 doctrine).

**The API-guide route sweep (R2-R9-L5) + the doc-test:** the guide's dead route rows corrected to the real registered routes — the audit's own named `/generate/` family (`POST …/gst/returns/{id}/generate/` — the route does not exist; the recompute is the force-recompute POST `POST …/gst/returns/{id}/?force=true`) swept at every absolute, shell-variable and relative form, PLUS fifteen other dead route families found by the sweep and fixed (the auth `password-reset` pair, the auth `refresh` route, the `banking/`-prefixed bank-account/payment families, the `invoicing/`-prefixed contacts/documents/pdf/send-invoicenow families, the member role-change PATCH seam, the `audit-log` read, the banking CSV import); the incidental-exempt declaration's response message now names the real force-recompute POST (the pre-P207 message advised the nonexistent `/generate/` route — the R9-L4 class's second instance, fixed at `apps/gst/views.py`); the deliberate trap/historical mentions stay whitelisted with reasons. The standing gate: **`tests/test_api_guide_routes_p207.py`** — the doc-test extracts every ABSOLUTE documented route from the guide, normalizes placeholders, and asserts each resolves against the live URL registry (the registered wildcard matches any documented literal; the documented wildcard needs a registered wildcard) — the drift cannot recur. The guide's version header: **3.99.13 → 3.99.14**.

**The rider (the mypy pin's honest one-row shrink):** the tests-tree measured 3442 at THIS tree — one over the P203-era 3441 pin (PRE-EXISTING drift, not the P207 files — the four new modules are fully typed, 0 errors each; measured by stashing the whole change set: both trees identical at 3442). The honest fix is the shrink-only doctrine's own shape: ONE row annotated (`test_mfa_totp_p136.py`'s enrolment head) — the tree returns to 3441 and the pin is NEVER raised.

**The forward register (the next wave's own heads):** R9-M2 (the four-eyes filing seam — the maker≠filer toggle + the MFA-at-first-privileged-action row), the journal control-account half of R9-M1 (the CoA account-type seam), the envelope unification family (F-08/R9-L1), F-06 (the BCRS-to-revenue guard), F-09 (the out-of-band MFA notifications), R9-L2 (the lock-cap operator unlock), R9-L6 (the UEN/GST-number checksum — conditional on ACRA), R9-L8 (the dashboard threshold renaming), R8-L2 (the frequency-transition control), F-11/F-12 — see the plan's §2.

**The matrix (this session's own runs):** the full baseline re-proven BEFORE any change: pytest **3615/3615** (the P206 matrix reproduced exactly). The post-change matrix (the runs in the plan's checklist): pytest **3647/3647** (3615 + 32 the P207 rows: the resolver 12 [including the None-actor contract row] + the IGDS write surface 10 + the reg-date bound 5 + the guide doc-test 5) · vitest · tsc · eslint · ruff ×2 0 · mypy 0/0 (product) + **3441/3441** (the tests pin HOLDS) · e2e:full · mobile-nav 17/17 · the docker four-piece gates · the env sweep zero-drift (`.env.example` verified against the code) · the version pins swept v1.2.61 → v1.2.62 (33 files, the P204 in-step convention).

## [3.99.39] — 2026-12-14 — P206: The file-seam integrity wave (the 2026-12-13 audits' four statutory-seam escapes closed at the code level — the IGDS escape hatch that filed IGDS-only Boxes into a non-IGDS org's immutable receipt, the payment_date discarded in favour of now(), the period-creation blanket IntegrityError swallow, the journal source_type forge, the blank-UEN collision, the wrong-route error string, the Python-repr leak, the payment evidence missing from the DETAIL read; NO schema rung — the census HOLDS at 42/141, the pins stay v1.2.61)

**The mandate:** the owner's 2026-12-14 session — the four `docs/Independent_Code_Review_Audit_Report_2026-12-13_{1..4}.md` reports reviewed, cross-validated against the codebase at THIS tree (`b86e5ca3`), the deduplicated master list built, the remediation executed TDD-first (every RED measured before its fix). The dev-posture family (the z_sandbox tunnel `ledgersg.jesspete.shop` / `ledgersg-api.jesspete.shop`, the demo credentials, the DEBUG profile, the mirror's settings) stays IGNORED per the owner's standing instruction. The plan: `docs/REMEDIATION_PLAN_2026-12-14_P206.md` (the §0a source-validation ledger, every row measured at THIS tree).

**The head (three audits' corroborated finding — R1-F-01 / R2-R9-L3 / R4-R8-M1):** the IGDS file-seam escape hatch CLOSES. `file_return`'s non-IGDS arm re-applied the identity pair (`box18 = box8`, `box20 = 18 + 19`) whenever a REVIEWED box19 override was nonzero — a fifteen-box filer's immutable receipt carried the IGDS-only section — while the repo's own docs (CHANGELOG P201, the test docstrings) claimed a typed `igds_section_requires_approval` refusal that existed NOWHERE in the code (three independent greps: 0 hits). The fix: the typed refusal the docs promise (IRAS reserves Boxes 18-21 for the IGDS section; the MES figures belong to Box 9); the blessing test `test_non_igds_box19_override_keeps_the_p99_capture` REPLACED by the refusal row; the p99 module's box19/21 capture row re-aimed to the IGDS-approved org (its own statutory context) + the non-IGDS refusal row; the IGDS-approved identity rows UNCHANGED (the `test_igds_box19_override_still_flows_into_box20` contract re-pinned green).

**The payment evidence pair (R4's R8-M2 + R8-L1):** `pay_return` now PERSISTS the operator's declared `payment_date` in `paid_at` (the org-timezone convention — midnight Singapore of the declared date; the pre-P206 shape discarded the signature's field and stamped the write instant: a payment declared 2026-11-15 read back the write time), `updated_at` stays the write clock; `GSTReturnDetailSerializer.Meta.fields` gains `payment` (the declared SerializerMethodField carrier — the amount/reference/date triple) + `paid_at` — the unpaid detail renders the quiet null triple.

**The period-creation swallow (R4's R8-M3):** the `except IntegrityError: continue` NARROWS — the exact-duplicate race (the UNIQUE's own class, plus the trigger-path exact-window F5 sibling — the trigger raises BEFORE the INSERT, so the unique race actually surfaces as the trigger's 23514) keeps the idempotent skip; every OTHER integrity violation re-raises through the typed mapping (`overlapping_period` for the trigger's GST-P201 signature — the exact-window-over-FILED-F8 class the pre-check deliberately routes into the catch; `period_create_refused` with the constraint's message otherwise) — never again the silent `201 Created 0 return periods`.

**The journal forge (R2's R9-M1, the API half):** `JournalEntryCreateSerializer.source_type` restricts to MANUAL alone — the twelve system vocabularies are refused with the field error naming the services' own channel (a client-posted SALES_INVOICE-typed entry forged system provenance and could move the GST control accounts without a Box 6 movement); the system vocabulary stays the services' own. The control-account half is registered forward (needs the CoA account-type seam of its own).

**The UEN normalisation (R1's F-03):** the create/update services store a BLANK UEN as NULL (PG UNIQUE treats NULLs distinct — the second UEN-less org registers; the pre-P206 shape collided on the empty STRING and read the twice-false "UEN already exists" message for a caller who filed no UEN at all); a REAL duplicate still refuses with the honest message; the model mirror's `uen` gains `null=True` (the DDL column was always nullable — the alignment, not a schema change).

**The rider pair (R2's R9-L4 + R9-L7):** the `return_already_filed` message names the REAL route (`request-f7/` — the underscore form 404s live); the invalid-box-value message renders the plain value (never the Python `Decimal('…')` repr).

**The forward register (the next wave's own heads):** R8-H3 (the org-policy MFA lookup's RLS invisibility under the app role on auth routes — needs a schema rung with a scoped SECURITY DEFINER resolver), F-02 (the `igds_approved` write surface), R9-M2 (the four-eyes filing seam), the journal control-account guard, the envelope unification family (F-08/R9-L1), the API-guide route sweep (R9-L5), R1's Low cluster (F-06/F-07/F-09), R2's R9-L2/L6/L8, R4's R8-L2 — see the plan's §2.

**The matrix (this session's own runs):** pytest **3615/3615** (+21 the P206 modules: the IGDS refusal 5 + the payment evidence 6 + the period-creation integrity 3 + the journal source guard 3 + the UEN normalisation 3 + the rider pair 2, and the p99 module's +1 refusal row; the P201 blessing row replaced by its refusal twin — net 0) · vitest **1312/1312** (160 files) · e2e:full **86/86** · mobile-nav **17/17** (the standing TailwindCSS v4 verdict re-proven at this tree — no v4 bug) · ruff ×2 0 · mypy 0/0 (product) + **3441/3441** (the tests pin HOLDS — the P206 modules are fully typed) · tsc 0 · eslint 0E/0W · the env sweep zero-drift (`.env.example` verified against the code). NO schema rung (the census HOLDS at 42 objects / 141 policies on both DBs; the version pins stay v1.2.61); NO new env rows.

**The environment note (this session's own §15 lesson):** the fresh-sandbox rebuild's first baseline run failed EXACTLY 28 RLS-family rows — the plain `psql -f database_schema.sql` load leaves `ledgersg_app`'s password UNSET (the schema's §15 provisions the role through a psql VARIABLE, `:'app_password'` — only the documented `-v` invocation or the explicit `ALTER ROLE` sets it). The sandbox SKILL's §3 already documents the doctrine; this session's addition: the first-baseline 28-failure signature IS this cause (restore the documented `CHANGE_ME_IN_PRODUCTION` default with one ALTER ROLE, re-apply the grants + the statutory REVOKEs, re-run — the second full run 3594/3594). The SKILL's §8 numbers and the §15 lesson carry to the doc batch.


## [3.99.38] — 2026-12-13 — P205: The counterparty-classification wave (the P203 monitors' own input columns become OPERABLE — the contact write surfaces finally EXPOSE the model's classification flag, the honest gst_reg_number→flag derivation, the update path's country normalisation; the web surfaces: the edit dialog's classification pair + the row badge + the document detail's supply-class badge; NO schema rung — the columns exist since seed, the census HOLDS at 42/141)

**The mandate:** the standing continuation chain (P204 delivered at `28bd6e9a`, remote-verified; the owner's session-log commit `6558f114` landed since — `docs/session_411.md` is the P204 wave's own log). The input: the P204 plan's §2 forward register (every row re-validated at THIS tree) — the parked rows stay parked (the multi-regime organisation, the P16 UEN checksum, the F5-over-FILED-F8 reverse, the outbox swap, the mirror's live refresh [no Docker daemon this session], the P154 ADR's myTax family [DEFERRED per its own reopen conditions]). The wave's own head, measured at THIS tree before any code moved: the P203 monitors' input columns are NOT operable — the regime monitors read the contact's `is_gst_registered` (the RC counterparty test) and `country='SG'` + `is_gst_registered=FALSE` (the OVR §3.2 B2C test), but the write serializers never declared the flag. The dev-posture family (the tunnel, the demo credentials, DEBUG) stays IGNORED per the owner's standing instruction; the plan: `docs/REMEDIATION_PLAN_2026-12-13_P205.md` (the §0a ledger, every row measured at THIS tree).

**(a) THE SEAM (the session's own validated find — the P201/R5-M2 silent-drop class):** the create serializer declared neither `is_gst_registered` nor `gst_reg_number` (the create/PATCH asymmetry — the PATCH accepted the number since P11/M-4), and the update serializer accepted the number but never the flag; DRF silently drops every undeclared key, so a GST-registered B2B customer created through the API carried the model default FALSE forever — its REMOTE_SERVICE sales INFLATED the OVR B2C slice and the operator had NO surface to correct the classification. The monitors' own SQL (verified in-source): `compute_rc_liability`'s `AND c.is_gst_registered = FALSE` (line 142) and `compute_ovr_liability`'s `AND c.country = 'SG' AND c.is_gst_registered = FALSE` (lines 185–186) — the columns the monitors read are the columns the API could not set.

**(b) THE FIX (the P201 `contact_type` precedent's own shape):** both write surfaces finally EXPOSE the columns — `ContactCreateSerializer` accepts `is_gst_registered` + `gst_reg_number` (`required=False`, no serializer defaults: absent keys keep the model's documented defaults — zero drift for every pre-P205 client), `ContactUpdateSerializer` accepts `is_gst_registered`. **The honest derivation (both paths' validate()):** a non-empty `gst_reg_number` derives `is_gst_registered=True` when the flag is ABSENT from the payload — the number IS the registration evidence (the P201 mapping's own shape: the caller's explicit word always wins, the absent key derives); an EXPLICIT flag always wins (the cancelled-registration edge — a number on file with the counterparty deregistered — stays operator-owned); a CLEARED number derives nothing (a cleared number does not deregister the counterparty). No hard contradiction CHECK (the number-on-file edge is legitimate; the P203 NO-GO against hard regime CHECKs is the same doctrine).

**(c) THE COUNTRY NORMALISATION (the silent miss):** `create_contact` always uppercased (`country.upper()`); `update_contact`'s setattr loop passed the raw value — a PATCH `{"country": "sg"}` persisted `'sg'` (CHAR(2), no CHECK) and the OVR belonging test (`c.country = 'SG'`) missed the contact FOREVER, silently. The service now normalises on BOTH paths (the single-writer seam — every caller benefits: the API, the seed, the compactor).

**(d) THE LIST ROW'S ADDITIVE KEY + THE WEB SURFACES:** `ContactListSerializer` rows gain `is_gst_registered` (the detail read always carried it — the row badge's carrier). The contacts edit dialog gains the Country field (the EDIT_FIELDS row, prefilled from the DETAIL payload — the P11/H-1 doctrine) + the GST-registered switch (register-bound, WCAG, the classification hint copy), both riding the save PATCH; the contact row renders the GST-registered badge; the invoice detail renders the supply-class badge for the non-STANDARD classes (REMOTE_SERVICE → "Remote service (OVR B2C)", LVG → "Low-value goods (OVR B2C)" — the P204 form's own display words; STANDARD renders nothing — the ordinary supply is the default, zero clutter).

**(e) THE MONITOR-EFFECT PROOFS (the seam's end-to-end rows, the P203 monitors):** an OVR org's REMOTE_SERVICE sale to a non-registered SG contact feeds the B2C slice, and the SAME contact PATCHed registered through the API drops OUT (`b2c_remote_lvg_12m` reads zero after); the RC twin — a supplier PATCHed registered (the number alone deriving the flip) drops out of the imported-services assessable. The monitors' input columns are now operable through the documented API — the §3.2 B2C test's own words ("a non-GST registered customer") are finally a settable classification, not a seed-only accident.

**(f) NO RUNG, NO ANNOTATION LEG, NO SWEeps:** NO schema rung (both columns exist since seed — the census HOLDS at 42/141; the version pins stay v1.2.61; no version-family sweep); NO annotation leg (the honest probe re-measures the TAIL EMPTY at this tree — `classes: {} across 0 files`; the pin HOLDS at 3441; the refused classes stay refused — the shrink-slice doctrine continues only if an honest predicate is found); no new env rows (`.env.example` zero-drift holds — the wave reads existing columns only).

**(g) The matrix (all by execution, the canonical `pytest --reuse-db --no-migrations` invocation):** pytest **3594/3594** (+15 exactly — the `tests/invoicing/test_contact_regime_classification_p205.py` module: the create-surface rows 4 + the update-surface rows 4 + the endpoint rows 4 + the monitor-effect rows 2 + the service-normalisation row 1; the no-drift control rows passed at RED — the honest control) · vitest **1312/1312** (160 files; +6: the contact-classification module's three rows + the supply-class badge module's three rows) · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet **0/0 (product)** + **≤3441 (tests — measured 3441, the count may never grow)** · rls_smoke **17/17 LIVE as ledgersg_app in DISCOVERY mode** · e2e:full **86/86 POST-change** (the mobile-nav 17/17 — no TailwindCSS v4 bug, the standing verdict re-proven) · the corpus badge 4971 → **4992** (`scripts/bump_status_corpus_p205.py`); the API guide 3.99.11 → **3.99.12** (the contact create/PATCH additive fields + the derivation rule + the country normalisation + the list key — the P205 Addendum); AGENTS/CLAUDE 3.99.38 / 2.153.0 (the N-3 head-drift doctrine: CHANGELOG's top entry + the manifest are the only current-status surfaces); screenshots 1022–1029 (session 412 — the hero: the contacts edit dialog's classification pair).

**The forward register:** the multi-regime organisation (RC + OVR simultaneously — the ADR's own registered tail, parked until measured demand) · the declaration UX surfaces (the P182 forecast / the P203 RC forecast + OVR global declarations are API-only today — the settings page carries no declaration form; a wave of its own if the demand is measured) · the mypy tests TAIL's hard remainder (the refused classes; the honest predicate hunt continues) · the P16 UEN checksum row (conditional — re-verified again this cycle: ACRA publishes the format only) · the F5-over-FILED-F8 posture's reverse direction (conditional — the creation clamp guards today) · the outbox SMTP/SES swap (owner credentials) · the z-sandbox mirror's live refresh (the v1.2.61 rung + the image rebuild — the owner's side action; the docker/ SKILL carries the procedure) · the RC/OVR return-form submission surfaces (the P154 ADR's myTax family — DEFERRED per its own reopen conditions) · audit 6's P2 rows (the filing-time F8 consistency warnings; the regulatory-fixture family) · the next audit's findings as the owner directs (P206+).

## [3.99.37] — 2026-12-13 — P204: The regime-evidence wave (the P203 forward register's actionable rows closed TDD-first: the RC/OVR snapshot rows on the P182 evidence table — schema rung v1.2.61 ADD COLUMN ONLY ×5, the census HOLDS at 42/141; the quote→invoice conversion's supply-class carry — the class-loss rider; the web invoice-form's supply-class select + the credit-note's original-class inheritance; the `rls_smoke.py` verify-email channel made self-contained — the discovery's missed daemon-log family + the consumed-token re-use, reproduced live twice; the mypy probe's literal-default classification predicate repaired at the root — the coincidence match, the honest tail re-measures EMPTY, the pin HOLDS at 3441)

**The mandate:** the standing continuation chain (P203 delivered at `8992ad16`, remote-verified; the owner's session-log commit `936c5478` landed since — `docs/session_410.md` is the P203 wave's own log). The input: the P203 plan's §2 forward register (every row re-validated at THIS tree `936c5478`) — the RC/OVR snapshot rows ("if the monitors earn them" — they did: the P182 evidence-table pattern is live and proven, and the P203 class monitors need exactly that evidence trail), the invoice-form UI select for `supply_class` (the API carries the flag first; the form surface is the web-polish tail), and the mypy tests TAIL's fifth slice. The session's own escapes, validated live before any code moved: the `rls_smoke.py` verify-email channel (the discovery's candidate list MISSES this environment's daemonized-runserver log family — `/tmp/daemon-8001.log`, `/tmp/daemon-8000.log` — so the :8001 smoke greps the :8000 canonical log, the P198 foreign-channel class recurred; and the calm-register → grep-the-last-token heuristic re-uses a CONSUMED token whenever the log carries prior runs' tokens — the `token_used` false-FAIL the fresh-log rotation workaround papered over in sessions 410 AND 411) + the committed probe's `literal-default` classification predicate (a COINCIDENCE match — `len(blockers) == literal_fixable` — that mislabeled refused defs as candidates). The dev-posture family (the tunnel, the demo credentials, DEBUG) stays IGNORED per the owner's standing instruction; the plan: `docs/REMEDIATION_PLAN_2026-12-13_P204.md` (the §0a ledger, every row measured at THIS tree).

**(a) THE SCHEMA RUNG v1.2.61 (ADD COLUMN ONLY ×5, the census HOLDS at 42/141):** `gst.threshold_snapshot` gains the class evidence — `registration_regime` (the org's word at snapshot + the four-word CHECK, the P203 org vocabulary), `rc_imported_services_value` (the RC monitor's completed-CY imported read — 0 when the org is not RC), `ovr_b2c_remote_value` (the OVR monitor's trailing-12-month B2C slice — 0 when not OVR), `ovr_global_turnover_declared` (the operator's declaration, NULL when none — the refusal-to-invent doctrine), `regime_alert_level` (the class monitor's ladder word + the CHECK — 'NONE' when no class monitor runs). The ZERO-DRIFT contract: the EXISTING columns keep their domestic meaning for EVERY org (the domestic registration question stays live for RC/OVR orgs too — an RC org exceeding S$1M LOCAL taxable turnover still must ordinarily register; the existing `alert_level` keeps the domestic monitor's word). The two CHECKs ride the P104 DO-block idempotence; every pre-rung row re-reads at the defaults.

**(b) THE SNAPSHOT DISPATCH + THE API SURFACES:** `record_snapshot` threads the org's own regime word — an RC org's row carries `imported_services_cy` + the RC ladder word; an OVR org's row carries `b2c_remote_lvg_12m` + the declared global + the conjunctive ladder word; a NONE/DOMESTIC org's row carries the defaults (byte-identical domestic columns — the zero-drift row); the same-day re-record UPDATES the class columns on the same row id (the upsert contract holds); the monthly beat sweep threads unchanged (the SECURITY DEFINER lister + the tenant-context windows verbatim). Both API snapshot bodies gain the five additive keys — `latest_snapshot` on `GET /{org_id}/gst/turnover-status/` + the POST response's `snapshot` body (the 3.99.11 additive contract; a NONE org answers the keys at their defaults).

**(c) THE CONVERSION-LOSS RIDER:** `convert_quote_to_invoice` threads the quote's `supply_class` — a REMOTE_SERVICE quote converts to a REMOTE_SERVICE invoice (measured at THIS tree: the conversion create passed NO class and the OVR B2C read missed the correction's twin; the same doctrine as the credit-note's same-contact rule — the corrected/converted supply stays assessable). A STANDARD quote converts as the ordinary supply, byte-identical to every pre-rung conversion.

**(d) THE WEB SUPPLY-CLASS SURFACES:** the shared invoice schema gains `supply_class` (z.enum over the SALES-side words STANDARD/REMOTE_SERVICE/LVG, default STANDARD — the imported words stay the purchase-side API's own channel; every pre-existing flow byte-identical); the invoice form (invoice + quote share the component) gains the label-associated register-bound select (the P20/FE-H1 programmatic association idiom, WCAG 1.3.1/4.1.2) with the OVR B2C helper copy; `buildDocumentPayload` threads the picked word; `buildCreditNotePayload` INHERITS the original's class (a REMOTE_SERVICE original's correction carries REMOTE_SERVICE so the monitor's CREDIT_NOTE sign nets the B2C slice down — else the monitor inflates by the un-netted credit note; a legacy null-class original falls back STANDARD); the detail hook's type surface carries `supply_class` (the P203 read seam). The vitest rows: the NEW payload module's six builder/schema rows + the NEW form-select module's three rows (+9); the touched existing rows re-aimed in-step (the `toEqual` payload shape + the CN fixtures + the `Invoice` literal carry the additive key).

**(e) THE ESCAPED RESIDUAL (Leg 0 — the live-reproduced smoke weakness):** `scripts/rls_smoke.py`'s verify-email channel becomes SELF-CONTAINED — (1) the discovery candidates gain the daemonized-runserver family names (`/tmp/daemon-8001.log`, `/tmp/daemon-8000.log`; the "8001" family filter keeps its semantics — the P198 doctrine re-applied); (2) the verify step marks the channel's byte size, POSTs the always-calm resend (THE delivery this run owns — the calm register mints nothing, P196), then greps only the appended TAIL in a bounded retry (≤4 × 0.5s for the console write). RED = the live discovery-mode failure reproduced this session (the `token_used` false-FAIL against a history-carrying log — twice: once per discovery run); GREEN = the live smoke **17/17 in DISCOVERY mode with NO log rotation**, twice consecutively (the second run against the first run's own consumed tokens — the exact RED condition, now reproducibly green). The token channel stays the console backend's real delivery record.

**(f) THE MEASUREMENT-TRUTH FIX (the P203 visitor doctrine's sibling):** the committed probe's `literal-default` classification predicate was a COINCIDENCE match — `len(blockers) == literal_fixable` counts a def as a candidate whenever the REMAINING unknown params happen to equal the literal-defaulted count (the three measured rows — `walk(patterns, prefix="")`, `_seed_coa(org_id, gst_registered=True)` ×2 — each hold an unknown param the annotator's own doctrine REFUSES on the whole def); repaired at the root (`scripts/probe_mypy_tail_p202.py` — the honest classes: a def whose ONLY unannotated params carry literal defaults is the literal-default class; a def with no unannotated params is the pure-none class), the honest tail re-measures **EMPTY** (`classes: {}`) — the mechanical TAIL is CLOSED; the pin **HOLDS at 3441** (annotating the mislabeled rows would have been a type GUESS — the doctrine's own refusal; the refused classes — value-returning bodies, unknown params without literal defaults — stay the registered hard tail). The new backend module is born annotated at zero (the P203 house standard): the tests pin holds 3441/3441 with the 12 new rows contributing nothing.

**(g) The matrix (all by execution, the canonical `pytest --reuse-db --no-migrations` invocation):** pytest **3579/3579** (+12 exactly — the snapshot module's rows: the DDL rung 2 + the dispatch 6 + the API surfaces 2 + the conversion carry 2) · vitest **1306/1306** (158 files; +9: the supply-class payload module's six rows + the NEW invoice-form select module's three rows) · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet **0/0 (product)** + **≤3441 (tests — measured 3441, the count may never grow)** · rls_smoke **17/17 LIVE as ledgersg_app in DISCOVERY mode, no log rotation** · e2e:full **86/86 POST-change** (the mobile-nav 17/17 — no TailwindCSS v4 bug, the standing verdict re-proven) · the corpus badge 4950 → **4971** (`scripts/bump_status_corpus_p204.py`); CHANGELOG 3.99.37; the API guide 3.99.10 → **3.99.11** (the snapshot's five additive keys on both surfaces + the conversion carry + the web form select — the P204 Addendum); AGENTS/PAD 3.99.37 / CLAUDE 2.152.0 (the N-3 head-drift doctrine: CHANGELOG's top entry + the manifest are the only current-status surfaces).

**The forward register:** the multi-regime organisation (RC + OVR simultaneously — the ADR's own registered tail, parked until measured demand) · the mypy tests TAIL's hard remainder (the value-returning fixtures · the unknown-param helpers without literal defaults — the refused classes; the mechanical TAIL is CLOSED) · the P16 UEN checksum row (conditional — re-verified again this cycle: ACRA publishes the format only) · the F5-over-FILED-F8 posture's reverse direction (conditional — the creation clamp guards today) · the outbox SMTP/SES swap (owner credentials) · the z-sandbox mirror's live refresh (the v1.2.61 rung + the image rebuild — the owner's side action; the docker/ SKILL's P204 row carries the procedure) · the RC/OVR return-form submission surfaces (the P154 ADR's myTax family) · the next audit's findings as the owner directs (P205+).

---

## [3.99.36] — 2026-12-13 — P203: The RC/OVR regime wave (the ADR-P202 execution contract implemented TDD-first: the organisation's registration-regime vocabulary — NONE/DOMESTIC/RC/OVR, schema rung v1.2.60 ADD COLUMN ONLY x2, the census HOLDS at 42/141; the document's supply-class vocabulary — the two assessables' flags at the document grain; the RC imported-services monitor + the OVR B2C slice monitor against the IRAS-verified thresholds — the box mapping VERIFIED against the e-Tax Guide's 10th ed. §11.1.1, cited-then-coded; the regime-aware turnover-status dispatch; the two declaration policy keys; the settings PATCH's step-up rider; the web registration-class card + the reports banner's regime-aware copy; the mypy tests TAIL's fourth slice — the committed probe's always-True visitor bug found live and repaired, the pin 3451 → 3441; the P202 corpus-script escape closed — the wrap-pair family header)

**The mandate:** the standing continuation chain (P202 delivered at `30417ff6`, remote-verified; the owner's session-log commits `b60430b3`/`d6f60a45` landed since — `docs/session_409.md` is the P202 wave's own log). The input: the P202 plan's §2 forward register — the RC/OVR regime implementation against the ADR (`docs/ADR-P202-RC-OVR-regime.md` — the register's own named P203 head), the mypy tests TAIL's shrink-slice doctrine, and the session's own validated escape (the P202 corpus-bump script's missing wrap-pair family header — the script landed after session 409's background matrix had passed its scripts-gate rows, the two standing-RED gate-honesty rows this wave closes at Leg 0). Every row re-validated at THIS tree (`d6f60a45`) before any code moved (the plan's §0a ledger: `docs/REMEDIATION_PLAN_2026-12-13_P203.md`; the dev-posture family — the tunnel, the demo credentials, DEBUG — stays IGNORED per the owner's standing instruction).

**(a) THE BOX-MAPPING GATE (the ADR's implementation-time prerequisite — VERIFIED, cited):** IRAS e-Tax Guide *GST: Reverse Charge* (10th ed.) §11.1.1 — the imported-services/LVG value renders in **Box 1, Box 5 and Box 14**; the self-accounted output tax in **Box 6**; the claimable input tax in **Box 7**; the unpaid-invoice recovery adjustments in **Box 7 + Box 11** (§11.2); the exempt-only concession (§11.1.2) reports the value in Box 1 + Box 14 and the output tax in Box 6. The F5 compute ALREADY renders `is_reverse_charge` rows in exactly this shape (P95/A02 — the in-source note names the same authority) — the rung moves NO box arithmetic; the regime only changes WHAT feeds the boxes. The thresholds, cited: RC = the imported services + LVG within the RC scope strictly > S$1M in a 12-month period (§10.1.1(a) the calendar-year retrospective; §10.1.1(b) the operator's own expectation); OVR = the supplier belonging outside SG with global turnover > S$1M AND B2C remote services/LVG to SG-belonging customers > S$100K (the remote-services guide §2.1; B2C is §3.2 verbatim — "a non-GST registered customer, which includes non-GST registered individuals and businesses").

**(b) THE SCHEMA RUNG v1.2.60 (ADD COLUMN ONLY ×2, the census HOLDS at 42/141):** `core.organisation.gst_registration_regime VARCHAR(16) NOT NULL DEFAULT 'NONE'` + the CHECK `('NONE','DOMESTIC','RC','OVR')` (the ADR §2's own vocabulary — at most ONE class per organisation in this first cut, the multi-regime tail registered forward) and `invoicing.document.supply_class VARCHAR(16) NOT NULL DEFAULT 'STANDARD'` + the CHECK `('STANDARD','IMPORTED_SERVICE','IMPORTED_LVG','REMOTE_SERVICE','LVG')` (the ADR's own "flagged imported-services" purchase-side words + "the remote/LVG flags" sales-side words — ONE vocabulary column at the document grain, both assessables). The two CHECKs ride the P104 DO-block idempotence (a CHECK is not a policy — the census count never moves); every pre-rung row re-reads as NONE/STANDARD, never an error.

**(c) THE REGIME MONITORS (the P182 service's own conventions — READS, the P144 doctrine):** `apps/gst/services/regime_monitor_service.py` — `compute_rc_liability` reads the purchase-typed documents carrying the imported classes whose counterparty carries NO SG GST registration (the ADR §2's own counterparty test) at the tax point (the P108 COALESCE), the CREDIT_NOTE sign netting corrections, the five-live-status guard, against the S$1M threshold on the P182 window pair (the completed-CY statutory read + the rolling-12m disclosure + the operator-declared prospective — the policy key `rc_imported_services_forecast`, the FORECAST_KEY shape verbatim: amount + REQUIRED basis 8-200 chars + ordered ≤366-day window); `compute_ovr_liability` reads the SALES-typed documents carrying the remote/LVG classes to SG-country NON-GST-registered contacts (the §3.2 B2C test) against S$100K, with the global figure ALWAYS the operator's declaration (the key `ovr_global_turnover_declared` — the refusal-to-invent doctrine: the platform never computes the number it cannot see); the OVR ladder is CONJUNCTIVE — CRITICAL only when BOTH conditions live, the undeclared slice crossing stays WATCH. `compute_registration_liability` is the regime-aware dispatch: a NONE/DOMESTIC org answers today's `compute_turnover` body byte-identical PLUS the one `registration_regime` key (additive-first); RC/OVR answer their own class bodies. The settings PATCH's `gst_registration_regime` joins `_GST_CRITICAL_SETTINGS` (the P194/M-08 doctrine — the tax-registration shape demands the fresh step-up window, scope `gst_settings`), and the document create threads `supply_class` through the typed serializer + the service (the ChoiceField default keeps every pre-change caller byte-identical).

**(d) THE WEB HALF:** the settings page's NEW registration-class card (the classification card's pattern — the four-word pick, the can_manage_org gate, the typed 403 rendering its own StepUpPrompt with the verified retry re-firing the same PATCH), the reports banner's regime-aware copy (the org's OWN class + THAT class's monitor — the P199 boundary collapses into the real surface: RC renders the imported-services S$1M copy, OVR the conjunctive S$100K/S$1M copy, NONE keeps today's domestic copy byte-identical), the org hook's additive `gst_registration_regime` field + the `useUpdateOrgSettings` mutation (the P175 typed-403 skip), the document detail serializer's additive `supply_class` read.

**(e) THE MYPY TESTS FOURTH SLICE (the shrink-slice doctrine — the pin never rises):** the committed probe's own body visitor had a REAL BUG this wave found live — `probe.visit(node)` on a def dispatched straight to the nested-def early-return, so the OUTER def's own body was never visited and every def measured "none-returning" (the always-True probe that mis-measured the tail's candidate classes at 151+11); repaired at the root (`scripts/probe_mypy_tail_p202.py` — the scoped truth: visit the OUTER def's own body statements; a nested def's return/yield belongs to the nested def's scope), the honest class re-measures at 18 defs. `scripts/annotate_literal_defaults_p203.py` extends the house doctrine to the literal-default param class (the P199 predicates + the repaired scoped probe, the E501 whole-def refuse, the per-file parse guard): 22 insertions, the pin **3451 → 3441**, ruff clean post-pass, the touched families spot-proven green. The probe-bug fix itself is the wave's honest-discipline row: a measurement tool that cannot measure is not a measurement tool.

**(f) THE ESCAPED RESIDUAL (Leg 0):** `scripts/bump_status_corpus_p202.py` joins the wrap-pair family's file-level `# ruff: noqa: E501` header (the p201/p200/… precedent; the script landed after session 409's background matrix had passed its scripts-gate rows, so the 15 E501 wrap-pair lines and the family-header row went unseen — the two gate-honesty rows this wave closes). The new `scripts/bump_status_corpus_p203.py` is born with the header (the lesson applied in-step).

**(g) The matrix (all by execution, the canonical `pytest --reuse-db --no-migrations` invocation):** pytest **3567/3567** (+30 exactly — the vocabulary module's 9 + the monitors module's 21) · vitest **1297/1297** (156 files; +10: the turnover-banner module's five regime rows + the NEW registration-class card module's five rows) · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet **0/0 (product)** + **≤3441 (tests — the fourth slice's pin, measured 3441, the count may never grow)** · rls_smoke **17/17 LIVE as ledgersg_app** on the restarted :8001 · e2e:full **86/86 POST-change** (the mobile-nav 17/17 — no TailwindCSS v4 bug, the standing verdict re-proven) · the corpus badge 4910 → **4950**; CHANGELOG 3.99.36; the API guide 3.99.9 → **3.99.10** (the regime vocabulary + the supply-class param + the turnover-status class bodies + the two declaration keys + the cited box mapping — the P203 Addendum); AGENTS/PAD 3.99.36 / CLAUDE 2.151.0 (the N-3 head-drift doctrine: CHANGELOG's top entry + the manifest are the only current-status surfaces).

**The forward register:** the multi-regime organisation (RC + OVR simultaneously — the ADR's own registered tail) · the invoice-form UI select for `supply_class` + the RC/OVR snapshot/beat extension (the P182 evidence-table pattern, when the monitors earn it) · the mypy tests TAIL beyond the fourth slice (the value-returning fixtures · the unknown-param helpers without literal defaults) · the P16 UEN checksum row (conditional — re-verified again this cycle: ACRA publishes the format only) · the F5-over-FILED-F8 posture's reverse direction (conditional — the creation clamp guards today) · the outbox SMTP/SES swap (owner credentials) · the z-sandbox mirror's live refresh (the v1.2.60 rung + the image rebuild — the owner's side action; the docker/ SKILL's P203 row carries the procedure) · the next audit's findings as the owner directs (P204+).

---

## [3.99.35] — 2026-12-13 — P202: The standing-register wave (the P201 forward register's actionable rows closed TDD-first: the scope-stamped step-up windows — report 7's R5-I2, one fresh code no longer opens every gated seam, the crown jewels `filing`/`role_grants` demand a window stamped for their own scope, schema rung v1.2.59 ADD COLUMN ONLY; the lock-ladder's atomic rung + the REAL TOTP cap — report 7's race residue closed in BOTH factor arms + report 4's N-4's copy-only cap made true enforcement, the 10th lock never self-clears; the hint-cookie Domain knob — the split-host reload-bounce's registered fix, default host-only; the mypy tests TAIL's third slice — the single-line-signature class, 4314 → 3451; the RC/OVR regime ADR — the register's own named deliverable; the health-detail token rotation runbook)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-13_P202.md` §1):** the input this cycle is the P201 plan's §2 forward register — every row re-validated at THIS tree before any code moved (the §0a source-validation ledger; session 408's verification pass had confirmed the P201 tree clean, and `docs/z-dev-sandbox_containers_start_log_4.md` is the informational mirror-refresh log — the mirror's own P202 refresh stays the owner's side action, the docker/ family carries the procedure). Schema rung **v1.2.59 ADD COLUMN ONLY** (`core.app_user.mfa_step_up_scope` — the census HOLDS at 42/141, the v1.2.54/v1.2.57 precedents). API contract changes: the step-up ceremony gains the optional registry-validated `scope` on BOTH factor arms (the typed `invalid_step_up_scope` 400; the coverage rule — a window covers its own scope plus every ordinary seam; `filing`/`role_grants` demand their own stamp), and the TOTP cap copy drops the minutes at the 10th lock (the lock no longer self-clears — the recovery-code escape is the whole message) — the guide moves **3.99.8 → 3.99.9**. New env knob: `SESSION_HINT_COOKIE_DOMAIN` (the `.env.example` documents it; the sweep gate green; the z-sandbox passthrough is `Z_SANDBOX_SESSION_HINT_DOMAIN`, unset = today's posture).

**(b) THE SCOPE-STAMPED STEP-UP WINDOWS (Leg A — report 7's R5-I2, the schema rung):** the window key was USER+SESSION-level (`mfa_step_up_at` + `mfa_step_up_sid`); `require_step_up`'s `scope` argument served registry membership and the 403 disclosure and NOTHING else — one fresh code opened EVERY gated seam for 300 s (the GitHub-sudo model the report called acceptable while asking for the high-value seam to demand a window stamped for its scope). The fix: the window key gains its third member — `mfa_step_up_scope`, stamped by BOTH factor arms (the TOTP confirm's serializer gains the optional validated `scope`; the webauthn assertion finish pops + validates + threads it beside the browser payload) and read by the gate's coverage rule: a window covers its OWN scope plus every NON-stamped scope, and the two crown jewels (`filing`/`role_grants`) demand a window stamped for THEMSELVES — the cross-jewel refusal is total (a filing-stamped window never covers role_grants, and vice versa). A NULL stamp (a pre-change row, an unstamped ceremony) keeps the shared model for the ordinary seams and simply re-steps-up for the stamped pair — fail-closed, additive, non-breaking; the 300 s TTL bounds the deploy-time disruption to nil. The web `StepUpPrompt` threads its existing `scope` prop into BOTH ceremony POSTs (the client change is two payload lines; the e2e journeys ride the prompt unchanged). The gates: `tests/security/test_step_up_scope_stamp_p202.py` (15 rows: the stamped demand, the shared-model pins, the cross-jewel refusal, the lineage guard, the loud registry at both API seams, the webauthn mirror) + the 4 corpus re-aims (the p149/p137/p150 rows that primed unstamped windows for filing).

**(c) THE LOCK-LADDER'S ATOMIC RUNG + THE REAL CAP (Leg B — report 4's N-4 + report 7's race residue):** the rung pick read `lock_count` in a SEPARATE query evaluated inside the `update()` args (both factor arms — the webauthn twin carried the same shape per-row), so two concurrent crossings could both read the same pre-update rung and pick the same window (one rung short — never a bypass, but the escalation the ladder promises). The fix: ONE shared `_ladder_window_case(cap_window)` builder (beside the constants it reads) moves the rung pick INTO the conditional UPDATE as a `Case()` on the row's OWN pre-update `lock_count` — one statement, atomic per-row (PostgreSQL serialises same-row UPDATEs); the separate reads are gone from both arms (the P146-style static source gate pins the shape). **The real cap:** at the 10th cumulative lock the TOTP arm's window becomes `DEVICE_LOCK_CAP_WINDOW` (≈100 years — never self-clears): the recovery-code path (the ladder reset it already is) stays the ONLY self-service exit, exactly what the cap copy has promised since P194 — and the copy drops the nonsense minutes (a never-clearing window has none). **The passkey asymmetry is the design:** the passkey arm KEEPS the 24-hour wait at its cap rung — a passkey-only account carries no recovery codes; hard-locking it would brick the account (the honest WAIT copy stays, pinned by the asymmetry row). NO schema rung. The gates: `tests/security/test_lock_ladder_atomicity_p202.py` (12 rows: the static shape pair, the cap constant, the three rung semantics rows, the never-clearing cap, the copy pair, the two exit pins, the passkey asymmetry).

**(d) THE HINT-COOKIE DOMAIN KNOB (Leg C — `docker/README.md` row 20's registered closure, option 2):** the JS-readable `session_hint` marker was host-only — on the split-host topology the hint lives on the API hostname and is invisible to the web origin's JS; the pre-flight refresh never fires after a reload drops the in-memory token (the bounce). The knob: `SESSION_HINT_COOKIE_DOMAIN` (unset/empty = HOST-ONLY, the localhost DX posture and the z_sandbox mirror UNTOUCHED — pinned byte-identical; set = the hint morsel carries `Domain=` and the web hostname reads the marker). Only the HINT moves — the HttpOnly refresh token stays host-only on the API host (where it is sent and needed; widening its domain would only loosen it — pinned). `delete_session_hint` clears under the SAME domain (a mismatched delete would strand the cookie). The gates: `tests/core/test_session_hint_domain_knob_p202.py` (6 rows). The `.env.example` pair + the root index carry the knob; `docker/README.md` row 20 + the known-limitation paragraph + `docker/env_settings_explained.md` + the z-sandbox compose passthrough name the closure.

**(e) THE MYPY TESTS TAIL'S THIRD SLICE (Leg D — the pin never rises):** the measured gap — the P199/P200 annotators own only MULTI-LINE signatures (the `_signature_closer` scan is empty by construction for a single-line signature), so ~1,450 none-returning defs whose signature closes on the def line itself (the dominant remaining `no-untyped-def` shape) were never candidates. `scripts/annotate_single_line_returns_p202.py` extends the SAME doctrine to that shape (the P199 predicates imported verbatim; the body-below check refuses one-liners; the 100-char limit refuses the E501 overflow; the per-file parse guard): **1,449 `-> None` annotations across 232 files, the pin 4314 → 3451** (−863 with the cascade), ruff clean post-pass, the audit/invariant families spot-proven green. **The ADR (Leg E):** `docs/ADR-P202-RC-OVR-regime.md` — the RC/OVR regimes' design contract (the register's own named deliverable; the statutory basis re-verified against IRAS sources this cycle — the S$1M-in-12-months imported-services RC threshold, the OVR remote-supplies/LVG B2C class; the box-mapping verification gate registered as the P203 implementation-time prerequisite — cited-then-coded, never invented). **The P16 row re-verified live (Leg E's rider):** ACRA still publishes the UEN FORMAT only — the check-letter algorithm remains unpublished (the 2026 sources re-checked; reverse-engineered third-party tools exist and are explicitly unofficial) — the row stays conditional. **The rotation runbook (Leg F):** DEPLOYMENT §12 gains the health-detail token's four-step zero-downtime rotation procedure (the detail endpoint fails CLOSED without the token — the rotation window never widens access).

**(f) The matrix (all by execution, post-bump):** pytest **3537/3537** (+33 the P202 rows [15 scope-stamp + 12 ladder-atomicity/cap + 6 the domain-knob module + the re-aimed rows]) · vitest **1287/1287** (155 files; the step-up-prompt rows re-aimed STRONGER — the scope now rides both ceremony POSTs) · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet **0/0 (product)** + **≤3451 (tests — the third slice's pin, measured 3451, the count may never grow)** · rls_smoke 17/17 LIVE as ledgersg_app on :8001 · e2e:full **86/86 POST-change** (the mobile-nav verdict — no TailwindCSS v4 bug, the standing verdict re-proven) · the corpus badge 4877 → **4910**; CHANGELOG 3.99.35; the API guide 3.99.8 → **3.99.9** (the step-up `scope` param + the coverage rule + the cap copy + the knob note); AGENTS 3.99.35 / CLAUDE 2.150.0 (the N-3 head-drift doctrine: CHANGELOG's top entry + the manifest are the only current-status surfaces).

**The forward register:** the RC/OVR regime IMPLEMENTATION (P203+) — against the Leg E ADR, the box mapping verified against the IRAS e-Tax Guide at implementation time · the mypy tests TAIL beyond the third slice (the default-carrying/unknown-param helpers · the value-returning fixtures) · the P16 UEN checksum row (conditional — re-verified 2026-12-13: ACRA publishes the format only) · the F5-over-FILED-F8 posture's reverse direction (structurally guarded today; a direct guard registers if the F8 window ever becomes operator-settable) · the outbox SMTP/SES swap (owner credentials) · the split-host reload-bounce's operator-side closure (the knob is the registered fix's implementation; single-hostname routing stays option (1)) · the z-sandbox mirror's live refresh (the v1.2.59 rung + the image rebuild — the docker/ SKILL's P202 row carries the procedure) · the next audit's findings as the owner directs (P203+).

## [3.99.34] — 2026-12-13 — P201: The audit-residual wave (the five 2026-12-12 audits' validated residuals closed: the IGDS file-seam gate — the audits' one High, a non-IGDS org's FILED receipt never leaks the IGDS 18/20 pair; the F5↔FILED-F8 cross-type overlap guard — schema rung v1.2.58 TRIGGER-BODY-ONLY, the census HOLDS at 42/141; the web safe-redirect guard — the backslash-blind open-redirect residual closed at all three login sites; the backend Low-cluster — the negative-rate refusal, the F8-shaped silent skip, the unknown-frequency bypass, the backward monthly anchor, the unified TOTP word, the FILED-status copy, the relative pagination links, the package-derived health version + the LEDGERSG_BUILD_SHA knob, the receipt hash's as-filed coverage, the contact_type exposure + the document role gate; the dep pins)



**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-13_P201.md` §1):** the NEW input this cycle is the owner's FIVE independent audit reports (`docs/Independent_Code_Review_Audit_Report_2026-12-12_3/4/5/6/7.md`) — every finding re-validated at THIS tree before any code moved (the §0a source-validation ledger: the dev-posture family stays IGNORED per the owner's standing instruction — the z_sandbox mirror is an intentional dev/demo environment; the reports' INVALID rows — the NULL-frequency premise, the demo-org 404, the UEN checksum-by-design, the mfa_required oracle — documented as such). Schema rung **v1.2.58 TRIGGER-BODY-ONLY** (`CREATE OR REPLACE FUNCTION gst.enforce_gst_period_overlap` — the census HOLDS at 42/141, no new object, no policy change). API contract changes: the unified TOTP refusal word on the confirm arm (`invalid_totp_code` → `invalid_totp`), the `contact_type` mapping on the contact create, RELATIVE pagination page links (no authority in the envelope), the health version derived from the installed package + the additive `build_sha` key — the guide moves **3.99.7 → 3.99.8**. New env knob: `LEDGERSG_BUILD_SHA` (the `.env.example` documents it; the sweep gate green).

**(b) THE IGDS FILE-SEAM GATE (Leg A — the audits' one High, R4-N1 = R5-H1):** `file_return` re-derived `box18 = box8` + `box20 = 18 + 19` UNCONDITIONALLY at the statutory boundary — the compute seams' `igds_approved` gate never rode the filing, so a non-IGDS org's immutable FILED receipt carried the IGDS section (the audits' live shape: Box 18 = S$58.50 with `igds_section=not_applicable`). The fix: ONE shared `_derive_igds_boxes` helper (the org read, the identity arm for IGDS, the zero arm for the general filer) threaded through compute-initial, the P193 residual-apportionment restore, AND the file seam — the RED row reproduced the audit's exact leak before the fix, GREEN after. **The P99/A11 escape hatch survives the gate:** a non-IGDS org's REVIEWED `box19` override (the MES-deferred import GST capture the p99 module pins) flows through the identity arm — the only DB-legal shape for a filed box19 (the zero arm requires 19 = 0); the leak stays closed exactly for the NO-override shape. The gate: `tests/gst/test_igds_file_seam_p201.py` (4 rows: the leak RED, the IGDS identity, the P99 capture, the IGDS override flow).

**(c) THE F5↔FILED-F8 CROSS-TYPE GUARD (Leg B — audits _6 LSG-M-02 / _3 N-5, the schema rung):** all three layers scoped the P193 overlap sibling predicate to `return_type="F5"` — the project's own P196 control filed an F5 over a FILED F8 cleanly: the Feb–Apr segment was already declared in the statutory F8 (the record never mutates), so the F5 double-declared the same supplies. The fix extends the sibling set ACROSS TYPES at every layer — the service `_refuse_overlapping_filed_p193` + the create-side predicate + the v1.2.58 trigger body: an F5 candidate refuses against F5 siblings of any status AND against FILED/AMENDED **F8** siblings (F7s stay exempt — the P153 amendment contract; a LIVE F8 still re-derives — the P196 doctrine, pinned unchanged). The P196 plan's line-34 prose bug ("the P193 gate already refuses an F5 over a FILED F8" — contradicted by its own control) carries the P201 correction bracket; the P196 control itself now asserts the typed refusal (a STRONGER boundary: the mutation path is refused outright). The rung's doc riders: the v1.2.53 comment's wrong "NO extension dependencies" claim corrected (the §1 block loads btree_gist). The gates: `tests/gst/test_f5_f8_overlap_guard_p201.py` (6 rows: the create/file refusals, the F7 exemption, the adjacency boundary, the live-F8 re-derivation, the direct-SQL trigger row).

**(d) THE WEB SAFE-REDIRECT GUARD (Leg C — audits _3 N-1 / _5 R5-L1 / _7 R3-N1):** all three login sites (the credential arm + both passkey finishes) guarded redirects with `startsWith("/") && !startsWith("//")` — WHATWG normalizes `\` to `/` in special URLs, so `/\evil.com` slipped the path-only check (CWE-601, the P16/FE-M1 residual). The shared `safeRedirect` (`src/lib/safe-redirect.ts`): any backslash refused outright, everything else resolved against the app's own origin, a same-origin path preserved with query + hash verbatim. The gate: `src/lib/__tests__/safe-redirect.test.ts` (8 rows — the audit's own `/\evil.com` shape, protocol-relative, off-site absolutes, the param-less/empty/bare-word shapes, the path+query+hash preservation).

**(e) THE BACKEND LOW-CLUSTER (Leg D — one seam per module, each RED-first):** D1 the negative GST rate answers the typed `gst_rate_negative` (the pre-fix branch made it indistinguishable from zero-rated on every line, document, posting and F5 box). D2 the duplicate-window pre-check is SAME-TYPE only (an F8/F7 holding the identical window no longer silently `continue`s the requested F5 slot away). D3 an org frequency outside MONTHLY/QUARTERLY answers the typed `filing_frequency_conflict` (the pre-fix tuple check let legacy values bypass the binding entirely). D4 the monthly branch joins the P158 FORWARD-anchor contract (a mid-month start anchors to the NEXT month's day 1 — the p111/p158 pins re-aimed in-step). D5 the TOTP refusal word UNIFIED to `invalid_totp` (the confirm arm's `invalid_totp_code` retired; the p136 pins + the web mock re-aimed; the per-endpoint request FIELD names stay their own contracts). D6 the not-fileable copy branches on status (FILED/AMENDED name the F7 amendment flow — the new `return_already_filed` code; the DRAFT shape keeps the compute-first copy). D7 the pagination page links are RELATIVE (the dev `Host` no longer bakes into every API client's cursor — the p25/p26 absolute-URL pins re-aimed on the relative shape). D8 the health + API-root versions derive from the installed package (`importlib.metadata` — pyproject's single source) + the additive `LEDGERSG_BUILD_SHA` env knob surfaces as `build_sha` when the CI/image build injects it. D9 the filing receipt's `snapshot_sha256` covers BOTH shapes (the as-filed `boxes` AND `computed_snapshot` — the blind spot that hid the pre-P201 IGDS mismatch; the p151 hash pin re-aimed). D10 the contact create EXPOSES `contact_type` (the model's own column — the web app's use-contacts.ts sends CUSTOMER/SUPPLIER/BOTH and DRF silently dropped it, its own comment: "The old contact_type key was silently ignored") with case-insensitive normalization to the DB CHECK's vocabulary, the flags derived (the service's single-writer stands), and the document seam gains the ROLE GATE (the typed `contact_not_supplier` / `contact_not_customer` — a purchase bill no longer accepts a customer-only contact). The dep pins (Leg E info): `django-ratelimit==4.1.0` + `requests==2.34.2` (audit _3 N-4 — the ranges floated across the mirror's baked set; pip resolution re-verified).

**(f) The matrix (all by execution, post-bump):** pytest **3504/3504** (+53 the P201 rows [4 IGDS-seam + 6 cross-type-guard + 5 negative-rate + 8 create-periods + 3 TOTP-unification + 5 filed-status/receipt-hash + 4 infra-provenance + 8 contact-role + 9 the backend-Docker build-provenance module `tests/security/test_docker_build_provenance_p201.py` + the re-aimed rows]) · vitest **1287/1287** (155 files; +8 the safe-redirect module) · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet **0/0 (product)** + **≤4314 (tests — measured 4312, the pin never rises)** · rls_smoke 17/17 LIVE as ledgersg_app on :8001 · e2e:full **86/86 POST-change** (the mobile-nav verdict — no TailwindCSS v4 bug, re-proven 17/17 this cycle) · the corpus badge 4816 → **4877**; CHANGELOG 3.99.34; the API guide 3.99.7 → **3.99.8** (the TOTP word, `contact_type`, the relative page links, the health shape, the new refusal codes); AGENTS 3.99.34 / CLAUDE 2.149.0 (the heads now CARRY THE STATUS POINTER — the N-3 head-drift doctrine: CHANGELOG's top entry + the manifest are the only current-status surfaces). **The backend Docker build-provenance batch (the D8 knob's contained-stack completion):** the compose `x-backend-build` anchor forwards `LEDGERSG_DOCKER_BUILD_SHA` into the Dockerfile's `ARG` (deliberately NOT re-declared in the runtime anchor — an empty re-declaration would clobber the image's ENV bake and muddy the provenance claim), the Dockerfile bakes `ARG`/`ENV` `LEDGERSG_BUILD_SHA`, the orchestrator's `compose_cmd` exports the checkout's HEAD SHA on EVERY invocation (a persisted `.docker.env` SHA would go stale after a git pull — a stale claim is worse than none) and the `version` probe surfaces the checkout + the LIVE image's version/build_sha pair (the stale-image drift detector), and the health checker's `_api_health` parses the body's `version`/`build_sha` fail-soft into its detail (an HTML body is never a provenance claim; the read bound rises 256 → 2048 so the JSON parse reaches the pair).

**The forward register:** the mypy tests TAIL (the default-carrying/unknown-param helpers — the pin never rises) · the RC/OVR regime IMPLEMENTATION (needs its own ADR) · the P16 UEN checksum row (conditional) · the F5-over-FILED-F8 posture's REVERSE direction (an F8 candidate over a FILED F5 — structurally guarded by the creation clamp today; a direct guard registers if the F8 window ever becomes operator-settable) · the outbox SMTP/SES swap (owner credentials) · the split-host reload-bounce (operator topology) · the health-detail token rotation runbook · the scope-stamped step-up windows · the real DEVICE_LOCK_CAP enforcement + the `_record_wrong_code` ladder-rung race residue.

## [3.99.33] — 2026-12-12 — P200: The mirror-residual wave (the CORS knob binds under development settings — start_log_3's live-verified residual closed; the register-form flip gains its native regression guard — the mirror's third app bug pinned; the mypy tests second shrink slice — the E501 re-wrap class, 4473 → 4314)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-12_P200.md` §1):** the NEW input this cycle is the owner's independent z-sandbox mirror verification (`docs/z-dev-sandbox_containers_start_log_3.md` — the P199 matrix reproduced in the mirror: backend 3449, web 1278, e2e 86) whose actionable residuals are this wave's head. NO schema rung (the census HOLDS at 42/141); NO new env knobs (`.env.example` re-verified zero-drift — the CORS knob was already documented at line 46).

**(b) THE CORS KNOB (Leg A — the mirror's live-verified residual):** `config/settings/development.py:55` answered `CORS_ALLOW_ALL_ORIGINS = True` UNCONDITIONALLY — django-cors-headers gives allow-all precedence over `CORS_ALLOWED_ORIGINS`, so the operator's explicit knob (env var or the `.env` line the `.env.example` itself documents) NEVER bound in dev; the tunnelled mirror reflected ATTACKER origins WITH credentials. The fix: `CORS_ALLOW_ALL_ORIGINS = not config("CORS_ALLOWED_ORIGINS", default="")` — knob set → allow-all OFF, the explicit list binds; unset → the DX allow-all default stands. **Live-proven on the restarted :8000: the allowed origin (`http://localhost:3000`) reflected exactly; the attacker origin receives NO CORS header (refused)** — the mirror's probe shape, closed. The gate module `tests/security/test_cors_knob_binding_p200.py` (2 rows: the env-set reload row + the unset-at-the-config-boundary row). RED 1/2 → GREEN 2/2.

**(c) THE REGISTER-FLIP GUARD (Leg B — the mirror's fixed bug gets its native pin):** the mirror's third app bug (fixed at source in `e0bd9436`: `showAcceptPanel` keys on the INVITEE's email, not any live session — the e2e owner's cookies riding the same browser context flipped the register form to the accept panel mid-fill) had NO native row. The new vitest row pins the foreign-session guard; **proven real by execution: the row FAILS with the fix reverted (1 failed) and PASSES with it restored (6/6).**

**(d) THE SECOND SHRINK SLICE (Leg C — the E501 re-wrap class, now mechanical):** the P199 annotator SKIPPED whole defs whose annotated param line would exceed the house limit; the P200 `--rewrap` extension rebuilds those signatures one-param-per-line at the def's indent (the house signature style; the same fixture-typed map; default-carrying/marker shapes still skip — the tail) with per-file parse-guard reverts and in-place-first edit ordering. **159 annotations across 45 files: the mypy tests pin 4473 → 4314 (−159; every rewrapped def cleared its `no-untyped-def` row)**; ruff clean on the tests tree post-pass; the rewrapped families spot-proven (22 passed); the pin re-measured by execution and re-pinned at 4314.

**(e) The matrix (all by execution, post-bump):** pytest **3451/3451** (+2 the p200 CORS module) · vitest **1279/1279** (154 files; +1 the flip guard) · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet **0/0 (product)** + **≤4314/4314 (tests — the second slice's pin)** · rls_smoke 17/17 LIVE · e2e:full **86/86 POST-change** (the mobile-nav verdict — no TailwindCSS v4 bug, re-proven 17/17 this cycle) · the corpus badge 4813 → **4816**; CHANGELOG 3.99.33; the API guide stays 3.99.7 (zero API change); AGENTS 3.99.33 / CLAUDE 2.148.0.

**The forward register:** the mypy tests TAIL beyond the mechanical classes (the default-carrying and unknown-param helpers — the shrink-slice doctrine continues) · the RC/OVR regime IMPLEMENTATION (needs its own ADR) · the P16 UEN checksum row (conditional) · the F5-over-FILED-F8 standing posture · the outbox's SMTP/SES swap · the split-host reload-bounce (operator topology) · the health-detail token rotation runbook (the mirror's operator-side row).


## [3.99.32] — 2026-12-12 — P199: The standing-register wave (the hooks-tier thin siblings — use-policies + use-toast + use-reports — COMPLETED; the mypy tests ratchet is BORN — the two-tree convention upgraded from "excluded" to "pinned, shrink-only", the birth measure 4647 → 4473; the RC/OVR regime disclosure — the P182 ADR's honest boundary made user-visible)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-12_P199.md` §1):** the forward register's own actionable head executed — the three NAMED hooks-tier thin siblings (the P183 register's own list, re-measured live this cycle: `use-policies` 58.33% statements / 33.33% branches with NO test module at all, `use-toast` 56.00% / **10.00%** — the tier's thinnest, `use-reports` 67.12% with three untested hooks) + the mypy tests remainder (measured live at **4647 errors / 325 files**; the P183 era measured 4045/275 — the debt grew UNTRACKED because no gate pinned it) + the reverse-charge/overseas-vendor regime row (the P182 ADR's own out-of-scope note: "the monitor's target class is the domestic unregistered SMB; the regimes need their own ADR" — invisible to the user until this wave). NO schema rung (the census HOLDS at 42/141); NO API contract change; NO new env knobs (`.env.example` re-verified zero-drift).

**(b) THE HOOKS WAVE (Leg A — the P181 mirror):** `use-toast.test.tsx` (NEW, 11 rows — the reducer's four cases verbatim, the `TOAST_LIMIT` slice, the dismiss-all arm, the remove queue under fake timers with COUNT-DELTA assertions, the duplicate-queue guard, the imperative `toast()` trio, the `onOpenChange` wiring, the subscription + unmount teardown); `use-policies.test.tsx` (NEW, 9 rows — the list query + its `enabled` gating, `mfaRolesOf`/`classificationOf` with the never-saved/malformed defaults, the two save mutations' stamped-window toast pair + the invalidation) — the module's own TDD find: the **singular stamped-window copy dropped the word "fresh"** ("a enrolment window" → "a fresh enrolment window", `use-policies.ts` fixed in-step); `use-reports` additions (7 rows — the hook-level pagination contract, the `useGSTReturn` detail + its disabled arm, `useCreateGSTReturnPeriods`' payload + toast pair + invalidation + the typed failure copy, `useF7Proposal`'s endpoint + gating). **11 + 9 + 7 rows; the hooks tier re-measured for the floor re-aim.**

**(c) THE MYPY TESTS RATCHET (Leg B — the P57 doctrine extended):** `scripts/mypy_ratchet.py` gains the `--tests` scope (the second pin `scripts/.mypy_tests_baseline`; the crash-is-hard-fail and no-mypy guards inherited) + the Makefile `lint-mypy-tests` gate. The doctrine upgrade: the two-tree convention's "the tests' verification is the pytest suite itself" SURVIVES — the ratchet does not type-gate the tests' content, it PINS the debt ceiling (shrink-only, `--update-baseline` never upward). The FIRST shrink slice: `scripts/annotate_test_returns_p199.py` — the fixture-typed annotator (the conftest's OWN return types: `api_client: APIClient`, `test_user: AppUser`, `test_organisation: Organisation`, `test_tax_codes: dict[str, TaxCode]`, `test_accounts: dict[str, Account]`, `test_fiscal_period: FiscalPeriod`, `monkeypatch: pytest.MonkeyPatch` — real types, NEVER `Any`), position-based AST edits (reverse document order), a per-file parse-guard revert, the `from __future__ import annotations` + TYPE_CHECKING-block import placement (the house TCH doctrine), and the E501 guard (a def whose annotated line would exceed the house limit is skipped WHOLE — the re-wrap class stays in the register's tail). **600 annotations across 65 files: 4647 → 4473 (−174; the annotated class cleared the no-untyped-def rows; the no-untyped-call tail rides the helpers the map does not own)**; the spot families re-proven green post-pass (16 + 190); the affected-files full matrix below.

**(d) THE REGIME DISCLOSURE (Leg C):** the turnover banner gains the honest boundary line under the body copy (`data-testid="turnover-monitor-regime-note"`: "This monitor tracks the domestic unregistered business — the reverse-charge and overseas vendor (OVR) registration regimes are assessed separately.") — the P182 ADR's own out-of-scope note made user-visible; copy-only, inside the banner, no API change. The row pins the note's presence + containment + the four copy anchors. **RED 1/6 → GREEN 7/7.**

**(e) THE CYCLE'S LIVE FINDS (the environment battery's own):** the SKILL §3's blanket app-role grant block (`GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES`) run AFTER the schema load silently DEFEATS the schema §15's statutory REVOKEs (`REVOKE DELETE ON gst.return/journal.entry FROM ledgersg_app`, `REVOKE UPDATE, DELETE ON audit.event_log` — the p119 belt-and-braces): the fresh rebuild's first pytest run failed exactly ONE row (`test_app_role_cannot_delete_statutory_rows`) until the REVOKEs were re-applied — the SKILL §3 carries the re-REVOKE rider this wave (the doc-truth fix). The mobile-nav audit's first run hung on Turbopack's cold `/dashboard` compile on a 2-CPU box (warmed: 17/17 clean — NOT a defect; the mandate's own verdict re-proven: **no TailwindCSS v4 bug**).

**The matrix (all by execution, post-bump):** pytest **3449/3449** (+3 the p199 ratchet module) · vitest **1278/1278** (154 files; +28 the three hooks modules + the regime-note row) · tsc 0 · eslint 0E/0W · ruff ×2 0 (apps/backend strict + the repo-root scripts gate) · mypy ratchet **0/0 (product)** + **≤4473/4473 (tests — the birth pin)** · rls_smoke **17/17 LIVE** as ledgersg_app on :8001 · e2e:full **86/86 POST-change** (the mobile-nav verdict — no TailwindCSS v4 bug) · the corpus: backend 3446 → **3449**, web 1250 → **1278**, e2e 86, badge 4782 → **4813** (`scripts/bump_status_corpus_p199.py` — the ten CURRENT-status surfaces). The gates: `tests/security/test_mypy_tests_ratchet_p199.py` + `src/hooks/__tests__/use-toast.test.tsx` + `src/hooks/__tests__/use-policies.test.tsx` + the use-reports/turnover-banner additions.

**The forward register:** the mypy tests TAIL (the hand-residue beyond the fixture-typed mechanical slice — the E501 re-wrap class, the unknown-param helpers, the value-returning fixtures) · the reverse-charge/overseas-vendor regime IMPLEMENTATION (needs its own ADR; the disclosure row landed) · the P16 UEN checksum row (re-verified conditional this cycle — ACRA publishes the FORMAT only, no algorithm) · the F5-over-FILED-F8 overlap standing posture · the outbox's SMTP/SES transport swap (the standing `EMAIL_BACKEND` knob — a live transport needs the owner's credentials).


## [3.99.31] — 2026-12-12 — P198: The probe-ladder wave (the M-2 twin COMPLETED — the passkey arm's `webauthn_required` probe joins the 5-strike ladder, schema rung v1.2.57 ADD COLUMN ONLY, the census HOLDS at 42/141; L-02-r2's consumer half — the reports page adopts the paginated returns list)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-12_P198.md` §1):** the forward register's own head executed — P194's own registered twin ("the `webauthn_required` login-gate oracle [the M-2 twin on the passkey arm] — registered here, out of that wave's scope") + L-02-r2's consumer half (P196's forward register) + the outbox dispatcher's deployment row (P197's forward register). The P194 answer to M-2 charged the TOTP arm's no-code probe with the device-scoped 5-strike ladder; the passkey branch raised the typed `webauthn_required` with NO charge — a correct password on a passkey-holding (TOTP-less) account was an UNTHROTTLED password-validity confirmation. Schema rung **v1.2.57 ADD COLUMN ONLY**: `core.webauthn_credential` gains the three v1.2.54 `totp_device` ladder columns verbatim (`failed_attempts` / `locked_until` / `lock_count`) — **the census HOLDS at 42/141**; NO new policy, NO trigger change, NO index; NO new env knobs (`.env.example` re-verified zero-drift — the ladder constants are the shared `mfa_service` module-level keys).

**(b) THE TWIN (Legs A+B):** the no-ceremony probe charges the user's WHOLE live credential set (the SET is the account's passkey factor — one probe budget regardless of the device count, the single-budget mirror of the one-TOTP-device arm); the F() expression + the conditional-UPDATE lock (the P146/F-01a concurrency doctrine, verbatim mirror) consumes the counter on lock and escalates the window off the cumulative `lock_count` (15 min → 1 h → 24 h cap — the M-3 ladder, the shared constants); the all-locked probe answers the typed `webauthn_locked` carrying the minutes (the `mfa_locked` mirror) — at the cap rung the copy names the honest WAIT remedy (the passkey arm never names the recovery-code hatch it does not have: the recovery codes are the TOTP enrolment's own rows); the finish gates the PRESENTED locked credential (the `verify_login_code` mirror) — an unlocked SIBLING still finishes, the multi-device recovery path the single-device TOTP arm never had; a successful assertion resets the user's WHOLE live set's ladder (`lock_count` included — the `_consume_recovery_code` precedent: the legitimate holder is back); the account lockout counter stays UNTOUCHED (the password was right — the standing doctrine); the lock evidence rides the standing `MFA_DEVICE_LOCKED` vocabulary word. The DoS lever is the accepted I-2 class (the TOTP arm's own accepted trade-off since P136), documented in the plan §1.5. **Leg A RED 4/2 → GREEN 6/6; Leg B RED 9/9 → GREEN 9/9; the standing families re-proven (p139/p142/p146/p178/p194/p157 + the login/auth callers 168+70).**

**(c) THE REPORTS CONSUMER HALF (Leg C):** `useGSTReturns` gains the page params (`?year=&limit=&offset=` — the P196 paginated envelope's consumer); the reports page adopts the shared `TablePagination` under the returns table (`RETURNS_PAGE_SIZE = 20`, the truthful "Showing x–y of z" summary, the boundary-disabled pair — the contacts surface's own mirror); the year change batches the restart into the SAME event (the contacts debounce-timer contract — never a stale-offset first fetch) and the org switch rides the render-time reset (the P25/FE-L3 ledger contract). **RED 5/5 → GREEN 5/5; the reports family 77/77.**

**(d) THE LIVE FIND (the smoke's own channel):** `rls_smoke.py`'s default log discovery picked the :8000 canonical log (under ACTIVE DEBUG writes, its mtime always wins the naive max) when the smoke targets the :8001 app-role server — the token channel read a server the smoke is not testing. The discovery is now family-aware (the targeted base's own log family wins; the SKILL's canonical `/tmp/rls_backend.log` joins the candidates). **rls_smoke 17/17 LIVE re-proven on the current code.**

**(e) THE DEPLOYMENT ROW (the outbox forward register):** DEPLOYMENT §7 gains the dispatcher's cron contract — the command is the seam (`manage.py dispatch_email_outbox`): the recommended cadence (once per 5-15 minutes), the `--commit` gate (dry-run first), the lease/retry semantics (the 15-min crashed-worker lease, the bounded retry → terminal FAILED), and the exit criteria (the drain returns zero PENDING).

**The matrix (all by execution, post-bump):** pytest **3446/3446** (the bare house shape, 7:21; +15 exactly — 6 rung + 9 charge, the count matched the pre-run arithmetic first-pass) · vitest **1250/1250** (152 files; +5) · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet 0/0 · rls_smoke **17/17 LIVE** as ledgersg_app on :8001 · e2e:full 86/86 POST-change (the mobile-nav verdict — no TailwindCSS v4 bug) · the corpus: backend 3431 → **3446**, web 1245 → **1250**, e2e 86, badge 4762 → **4782** (`scripts/bump_status_corpus_p198.py` — the ten CURRENT-status surfaces). The gates: `tests/security/test_webauthn_probe_ladder_rung_p198.py` + `tests/security/test_webauthn_probe_charge_p198.py` + `src/app/(dashboard)/reports/__tests__/returns-pagination-p198.test.tsx`.


## [3.99.30] — 2026-12-12 — P197: The outbox wave (the standing register's generic-email-outbox dispatcher COMPLETED — the durable transport-evidence table + the claim-first dispatcher, schema rung v1.2.56, the census 41/137/35 → 42/141/36; report 1's L-1-r1's FULL closure — the verified-email gates: the state-blind login 401 + the calm re-mint, the webauthn finishes, the typed refresh re-check, the typed org-creation refusal — the register→login chain oracle dies HERE)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-12_P197.md` §1):** the forward register's own head executed — the P128-era standing row (the generic-email-outbox dispatcher) + the L-1-r1 full closure vehicle P196 forward-registered ("the register→login chain oracle closes only here"). Schema rung **v1.2.56 ADD TABLE ONLY**: `core.email_outbox` (kinds: VERIFICATION_EMAIL / PASSWORD_RESET / INVITATION / BREACH_ALERT / FILING_REMINDER / INVOICE; claim-first dispatch — the P186 `gst.reminder_delivery` doctrine generalized: the row IS the transport evidence, the 15-minute crashed-worker lease, a stamped row never re-claimable, the bounded retry → terminal FAILED), the §17b four-policy RLS set + the P133-class audit trigger — **the census 41/137/35 → 42/141/36**; the P186 dedup triple row stays the BUSINESS evidence (the two-evidence split). The verified-email gate is STATE-BLIND (the M-04/P142 doctrine, not a typed refusal — a typed refusal would re-open the chain oracle); the refresh re-check is TYPED with NO blacklist (the token is premature, not compromised — the M-05 blacklist is the retire-password doctrine); the org-creation gate is TYPED (the P154 shape — the caller is authenticated, no enumeration surface); the fixtures' default flips to verified (the P150 grandfather doctrine); NO new env knobs (`.env.example` re-verified zero-drift).

**(b) LEG A — the outbox rung:** the schema block (the header v1.2.56 + `core.email_outbox` + the four §17b policies + the issuance evidence trigger + the status/claim-path + recipient indexes) applied to BOTH live DBs idempotently; the `EmailOutbox` model (`managed=False`, the §17b mirror); the census gates re-aimed in-step (the p186 canonical row 42/141, the p133 covered-table pin 36→37, the p136 object/policy pair, the p110 fresh-boot census, the p141 container cluster's initdb pairing); the version-pin sweep (`scripts/bump_version_pins_p197.py`, the p195 shape — the ~77 current-rung pins across the test tree + the DEPLOYMENT §13 v1.2.56 upgrade row the p91 gate derives). **RED 10/10 measured at base → GREEN 10/10.**

**(c) LEG B — the queue seam + the dispatcher:** `queue_email()` writes the PENDING row in-transaction; the send sites dispatch-at-queue-time best-effort (the availability doctrine: a send failure NEVER fails the business request — the row stays PENDING for the sweep); the management command `dispatch_email_outbox` (the P185 `mfa_reseal_devices` shape) drains PENDING + reclaims expired leases (bounded, dry-run-observable); two concurrent dispatchers cannot double-claim (FOR UPDATE SKIP LOCKED); the transport is UNCHANGED (Django's console backend in dev — the e2e token channel keeps working byte-identically). **The six send sites routed:** the P101 verification email, the password-reset email, the P89 invitation email, the breach alert, the P186 filing reminder (its own dedup triple stays; the outbox row is the transport evidence), the invoice PDF email (the multi-part attachment re-generates at dispatch — the at-least-once doctrine documented). **RED 15/15 at the service rows → the module grew to 17 with the invitation + invoice routing rows → GREEN 17/17.**

**(d) LEG C — the verified-email gates at the mint sites:** the login gate lands after `screen_login`, before the token mint (the P141/P143 breach-trio journey is preserved — the corpus-hit first login completes the trio, the flag sets, the NEXT login answers `password_reset_required`, the P141 gate PRECEDES the verified gate); a CORRECT password on an unverified account answers the SAME generic 401 `invalid_credentials` a wrong password answers (byte-identical; the lockout counter stays untouched — the password was right) + the CALM re-mint (`_refuse_unverified_calmly`, best-effort, the ≥15-minute latest-token-age guard so a login flood cannot become an email flood) — **the register→login chain oracle DIES**: register (calm 201) → login answers the same 401 for a fresh account (unverified) and a taken one (wrong password); the only remaining differentiator is the EMAIL channel — which requires inbox control, which IS the verification factor. The refresh re-check (after the M-05 block): the typed 401 `email_verification_required`, the presented token NOT blacklisted (the verify step restores rotation without a re-login — the pre-P196 unverified long-lived refresh lineages close at their next refresh). The webauthn login + passwordless finishes gate after the assertion proof (the M-04 begin's state-blind set already covers the unverified state — no begin change). The register view's calm copy names the verify step. **RED 7/4 → GREEN 11/11.**

**(e) LEG D — the org-creation gate:** `create_organisation` refuses the typed `email_not_verified` (the P154 message shape verbatim, org-creation worded — names the `POST /auth/verify-email/` remedy) BEFORE any seed (the refusal is total: no org, no seeds, no membership, no outbox row — an unverified creator NEVER mints tenancy); a verified creator's POST is unchanged. **RED 3/1 → GREEN 4/4.**

**(f) LEG E — the measured re-aim wave (all green):** **Backend** — conftest `test_user` + the login-caller files' `_user()` helpers default to verified (the P150 grandfather posture; the gate modules keep their explicit unverified rows); the register/refresh/org-creation families re-aimed (the p64/p65 fixtures, the p137 census, the api_endpoints rows, the p194 split class, the p196 register module, the p96 routing re-aim, the p136 covered pins 36→37). **Web** — `auth-provider.register` RETIRES the auto-login chain (the honest post-register state: register → the calm "check your email" → the emailed link → sign in; the register form's accept-panel branch order fixed — `needsVerification` renders BEFORE the P154 accept panel), the claim/verify-gate/provider vitests re-aimed — **register family 37/37**. **Scripts** — `rls_smoke.py`'s chain splits register → **verify-email** → login (**15 → 17 steps**; the token read normalizes the console backend's quoted-printable `=3D` escapes + `=\n` soft wraps — the e2e runner's own `tokenFromLog` shape, found live when the smoke's first run failed); `bootstrap_demo_substrate_session40.sh`'s step-1 gains the same verify step + the same quoted-printable normalization (the always-calm resend fallback for the standing demo user). **E2E** — the runner's forced-reset pair verifies right after the register; `password-reset.spec.ts`'s throwaway journeys + `email-invitations.spec.ts`'s two claim journeys re-aimed to the verify-then-login shape; `members.spec.ts` already carried the step (P155).

**(g) THE GATE-PROOF MATRIX (all by execution, post-bump):** pytest **3431/3431** (the bare `pytest` house shape, 6:21; +42 the four modules — 3431 collected matches the pre-run arithmetic exactly; the first pass 3429+2 — the stale p104/p98 docker-pin pair [the containers' EXPECTED_DOMAIN_OBJECTS moved to 42 in-step but the two tests' pins were missed], re-aimed + re-proven 12/12) · vitest **1245/1245** (151 files; +1) · tsc **0** (the two re-aimed test factories' mock shapes cast `as never` — the house idiom; the holder's register call typed) · eslint **0E/0W** (the P197 copy's apostrophe escaped; the orphaned submitForm helper removed) · ruff ×2 **0** (the rls_smoke `body` residue) · mypy ratchet **0/0** · rls_smoke **17/17 LIVE as ledgersg_app on :8001** (the register → verify-email → login chain proven against the running backend — the gate's own live closure) · **e2e:full 86/86 POST-change** (the mobile-nav verdict — no TailwindCSS v4 bug) · the doc-truth gates + the docker static family green post-bump. The corpus: backend 3389 → **3431**, web 1244 → **1245**, e2e 86 unchanged, badge 4719 → **4762** (`scripts/bump_status_corpus_p197.py`, the manifest the single source). The API guide moves **3.99.5 → 3.99.6** (the P197 addendum); `AGENTS.md` → **3.99.30** / `CLAUDE.md` → **2.145.0** (the L-6 drift check); DEPLOYMENT §13's v1.2.56 upgrade row + §16's P197 history row.

**(h) NO-GO (unchanged):** the audit pair's live-test residue on the public tunnel instance; the `skills/` tree (excluded from code checking/testing/compilation by the owner's instruction); `docs/archive/**`; the standing forward rows (the mypy tests remainder, the reverse-charge/overseas-vendor regimes, the hooks-tier thin siblings, the `webauthn_required` login-gate oracle twin, the web reports-page pagination adoption [L-02-r2's consumer half], the P16 UEN checksum row [lands if ACRA publishes the algorithm], the F5-over-FILED-F8 overlap [the P193 gate's own standing posture]) + the outbox's own forward rows (the SMTP/SES transport swap via the standing `EMAIL_BACKEND` knob; the dispatcher's cron/daemon wiring on production hosts — the command is the seam).


## [3.99.29] — 2026-12-12 — P196: The 2026-12-12 audit pair's listing/UX wave (report 2's L-02-r2 COMPLETED — the paginated GST returns list, the P28 pushdown family's fifth surface; report 1's L-1-r1 COMPLETED — the calm, enumeration-blind register with the mint retired to the login ceremony; report 1's L-3-r1 COMPLETED — the tax-code LIST row truth, `is_current` + `effective_to`; report 1's L-7-r1 COMPLETED — the format-only UEN disclosure; plus the P195-registered edge COMPLETED — the F8-segment re-derivation at a post-creation F5 filing)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-12_P196.md` §1):** the listing/UX family minuted as P196 in P195 §3 executes THIS wave — all four rows + the P195-registered edge re-validated at source at `633f4977` (the §0a ledger) with the UEN-checksum basis re-fetched live (the ACRA check-letter algorithm remains unpublished — the P16 format-only minute stands; the third-party reverse-engineered shapes are not a basis for refusing numbers). NO schema rung this wave (every leg is code/copy — the census HOLDS at 41/137/35; the §13 v1.2.55 row stands as landed in P195). The shape decisions: L-02-r2's contacts-shaped wiring (the lazy queryset + the deterministic `-period_start, id` order + the byte-identical back-compat half); L-1-r1's CALM register (the token mint RETIRES — the login ceremony is the only browser mint site; the residual register→login chain oracle documented honestly, its full closure forward-registered with the verified-email gate); L-3-r1's row-level truth (additive keys, the default list STAYS the full rate history — the P14/M-10 band-dedup); L-7-r1's disclosure (never a checksum); the edge's re-derivation under the locks (the creation formula reused, the M-10 stamp-clear inline, the degenerate tail mirrored).

**(b) L-02-r2 (the paginated returns list — the wave's head):** `GSTReturnService.list_returns` returns the LAZY queryset ordered `-period_start, id` (the pagination module's own docstring demands the deterministic total order — a page boundary must never skip or duplicate a row; the F5+F7 window-share the overlap trigger's own design allows is the tie pair the module pins). The view mirrors the contacts shape EXACTLY: `parse_limit_offset` → with `limit` ABSENT the response stays byte-identical `{results, count}` (every existing consumer — the web reports hook, the e2e specs, the bootstrap — keeps working); with it, the queryset slice renders SQL LIMIT/OFFSET and `page_envelope` lands `{results, count(TOTAL), next, previous}` with the caller's `status`/`year` filters preserved in the page URLs; garbage params ride the standing typed 400s (P7/F-11 + P25/BE-L4: `offset` without `limit` is the caller's paging bug). The P28 pushdown family gains its FIFTH surface (`TestReturnsPushdownP28` — the SQL-bounded fetch + the COUNT(*) total against `gst"."return`). **RED 6/1 → GREEN 7/7** (the back-compat control GREEN at base) + the standing families (85 + 460 gst + 52 pagination).

**(c) L-1-r1 (the calm register):** `POST /api/v1/auth/register/` answers the SAME 201 `{message}` body for a fresh address (the account IS created, unverified, the P101 verification email still mints calmly) and a taken one (the SILENT no-op: no account, no mutation, no delivery — the P142 state-blind precedent, no probe notices; the serializer's field-scoped "Email already registered." error IS DEAD). **The token mint RETIRES from register** — no `user`, no `tokens`, no session cookie in either channel (the pre-P196 envelope answered only for a fresh address, which was itself the enumeration oracle); the login ceremony (the password proof) is the only mint site (the P194 envelope stands at login/refresh/webauthn-login; the split module's register rows re-aim in-step). The race collision (two concurrent same-email registers) lands on the unique constraint and the loser answers the SAME calm body (never a 500). The web auth-provider's `register` re-aims to the two-step chain — register → the automatic login with the credentials just chosen — so the user-visible journey, the orgs fetch and the P154 invitation-claim ceremony are all UNCHANGED (the e2e invitation journey survives byte-for-byte); the taken-address case surfaces the honest 401 copy ("this address may already have an account — sign in with your existing password, or use Forgot password"). The register→login chain oracle is documented residual (bounded by the 5/hour/IP register limit + the account-creation trail every free-address probe leaves); the full closure — verified email before org creation/login usability — is FORWARD-REGISTERED with the outbox wave. **RED 6/3 → GREEN 9/9**; the measured re-aim wave: the register families (test_auth_api trio, the p194 split class, the refresh-cookie row, the api_endpoints pair, the atomic-rollback crash seam — the mock moves to the register_user symbol), `scripts/rls_smoke.py`'s register step (the bootstrap script's own standing login fallback), the provider + register-page + new-organisation vitests — **124/124 across the register families, all green**.

**(d) L-3-r1 (the tax-code row truth):** `TaxCodeListSerializer` gains the ADDITIVE `is_current` (a SerializerMethodField: the row's own window covers TODAY — never the `effective_on` filter's echo; a 2023 row returned by an as-of list honestly reads false) and `effective_to` (the window's other bound, `null` for open-ended rows). The default list STAYS the full rate history (the B-3/H-04 pinned contract + the P14/M-10 band-dedup — the rate-history management truth); `?effective_on=` stays the picker's as-of affordance (the audit's `?as_of=` name already shipped as `effective_on` — one thing, one name). **RED 4/1 → GREEN 5/5** — the org-shadow row re-shaped to the band-dedup contract's own truth (the org's identical band shadows the system row; a DISTINCT future band rides beside it reading `is_current: false`, the from-bound truth) + the standing tax-code families 69/69.

**(e) L-7-r1 (the format-only UEN disclosure):** no checksum — re-verified live this cycle (the algorithm remains unpublished; the P16 minute stands, and the acceptance of the audit's own arbitrary-check-letter examples `202412345K` / `M90012345X` is now PINNED by test so no future wave tightens into an invented algorithm). The disclosure lands at every surface: the create + PATCH refusal copies name the scope ("Format validation only — the check letter is not verified against official records"), the shared web `uenSchema` message mirrors it, and the org-creation form carries the helper note beside the field (the audit's "document 'format-only' in the UI" — the UI half). **RED 2/1 → GREEN 3/3** + the core families 159/159 + the vitest disclosure row 6/6.

**(f) THE P195-REGISTERED EDGE (the F8-segment re-derivation):** `_rederive_f8_segment_if_stale` — inside the F5's `file_return` transaction, after the F5's own gates and FILED save, the live (DRAFT/COMPUTED/REVIEWED) F8 whose window contains the F5's `period_end` is locked (`select_for_update` — lock order: the F5 first, the F8 second; the F8's own filing locks only the F8, so no cycle) and its `period_start` re-derives with the creation's own bounded formula (`f5.period_end + 1 day`; the degenerate tail — the F5 ends ON the deregistration date — reuses the F5's own `period_start`, the creation clamp mirrored exactly). A REVIEWED F8 re-enters COMPUTED with the reviewer stamps cleared in the SAME single save (the M-10 doctrine reused — "the review stamps die with the mutation that invalidated them"; one UPDATE, one `trg_audit_gst_return` evidence row) and the notes land the timestamped re-derivation line. FILED/AMENDED F8s are NEVER touched (the statutory record never mutates — pinned by the control row); an F5 ending beyond the deregistration date never moves the segment (the P195 bounded-set doctrine on the re-derivation path); the F5's own filing returns normally (the side effect is never a refusal). **RED 6/2 → GREEN 8/8** + the F8 standing families 74/74.

**(g) THE GATE-PROOF MATRIX (all by execution):** the wave's five modules GREEN at their own gates (7 + 9 + 5 + 3 + 8 rows) + the P28 family's fifth surface; the full re-verification matrix post-bump — pytest **3389/3389** (the bare `pytest` house shape, 6:15; +33 the five new modules' rows — 3389 collected matches the pre-run arithmetic exactly) · vitest **1244/1244** (151 files; +2 the register-page 401/400 split + the org-creation disclosure) · tsc **0** · eslint **0E/0W** · ruff ×2 **0** (the 6 first-pass findings fixed: the SIM103 inline, the F401/I001/F402/B905/E501 set in the new modules) · mypy ratchet **0/0** · rls_smoke **15/15** · the doc gates + the docker static family post-bump · **e2e:full 86/86 POST-change** (the mobile-nav verdict **17/17 — no TailwindCSS v4 bug**). The corpus: backend 3356 → **3389**, web 1242 → **1244**, e2e 86 unchanged, badge 4684 → **4719** (`scripts/bump_status_corpus_p196.py`, the manifest the single source). The API guide moves **3.99.4 → 3.99.5** (the P196 addendum: the paginated returns envelope + the calm-register ceremony + the tax-code row truth + the UEN format-only note + the F8 re-derivation; the P194 mint-sites block re-aimed in-step — the register RETIRED from the mint set); `AGENTS.md` → **3.99.29** / `CLAUDE.md` → **2.144.0** (the L-6 drift check); DEPLOYMENT §16's P196 history row (NO §13 rung — the census HOLDS).

**(h) NO-GO (unchanged):** the audit pair's live-test residue on the public tunnel instance; the `skills/` tree (excluded from code checking/testing/compilation by the owner's instruction); `docs/archive/**`; the standing forward rows (the mypy remainder, the reverse-charge regimes, the hooks-tier siblings, the email-outbox dispatcher, the `webauthn_required` login-gate oracle twin, the verified-email org-creation gate [L-1-r1's full closure], the web reports-page pagination adoption [L-02-r2's consumer half], the P16 UEN checksum row [lands if ACRA publishes the algorithm], the F5-over-FILED-F8 overlap [the P193 gate's own "F8s are their own type" standing posture]).


## [3.99.28] — 2026-12-12 — P195: The 2026-12-12 audit pair's F8 statutory wave (report 2's H-06 COMPLETED — the acquired-as-going-concern conjunct in the $10,000 retained-asset threshold, schema rung v1.2.55; report 2's M-07 COMPLETED — the FILED-bounded final segment + the outstanding-returns refusal + the calendar-month due date; report 2's M-10 COMPLETED — the review invalidation on schedule/declaration mutation; report 2's L-01-r2 COMPLETED — the box1_box6_routed checklist truth)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-12_P195.md` §1):** the F8 statutory family minuted as P195 in P194 §3 executes THIS wave — all four rows re-validated at source at `628c8923` (the §0a ledger) with the IRAS basis re-fetched live (the "Cancelling GST Registration" page: the $10,000 class is the CONJUNCT — "assets on which input tax has been claimed; and any assets which were obtained by you as part of the business assets transferred to you as a going concern"; "Submit the GST F8 and account for GST within one month from the end of the prescribed accounting period stated on the return"). The shape decisions: H-06's conjunct with a DISTINCT incoming fact (the MES/A3PL deemed-claimed class rides the existing `input_tax_claimed` — its help_text already reads "(or deemed claimed)"); M-07's FILED/AMENDED-only selection bounded by the deregistration date + the typed `outstanding_returns_unfiled` refusal at BOTH creation and finalization (the IRAS "File all outstanding GST returns" order) + the one-calendar-month due date preserving the day (the audit's liquidation example: 14 Nov → 14 Dec — the disclosure block's own copy "due 1 month after the period" finally holds); M-10's MUTABLE-WITH-RESET posture (the audit's primary remedy — the P158 recompute precedent's stamp-clear at the evidence seam, not an immutable-until-unreview transition); L-01's both-boxes truth with the 9% reconciliation observation + the override-reason rider (the checklist stays a READ surface — never_blocks_filing).

**(b) H-06 (the acquired-as-going-concern conjunct — schema rung v1.2.55):** `gst.retained_asset.acquired_as_going_concern boolean NOT NULL DEFAULT FALSE` (ADD COLUMN ONLY — inline in the CREATE TABLE for fresh installs + the idempotent `ADD COLUMN IF NOT EXISTS` block for every post-§13 host re-running the file; applied to both live DBs; the census HOLDS at 41/137/35). The fact is the INCOMING class — assets obtained as part of the business assets transferred to the registrant as a going concern from a GST-registered person — DISTINCT from the outgoing `going_concern_transfer` exception flag (an asset can honestly be both: acquired via TOGC in year 1, leaving with the final TOGC). The three threshold surfaces re-aim to the conjunct `input_tax_claimed OR acquired_as_going_concern`: the checklist's threshold sum, `declare_final_return`'s cross-check (the declared total must equal the CONJUNCT sum — the refusal wording names the class), and the checklist's effective total. The declaration JSONB GAINS `threshold_class_sum` beside `claimed_class_sum` (additive — the P151 doctrine: old rows lack the key exactly like NULL-declaration rows). The model/serializer/schedule-read/API-seam gain the field; the disclosure block's `assets_rule` tells the WHOLE rule; NO historical inference (pre-rung rows read FALSE — the operator re-states the fact on the live schedule). **RED 11/11 → GREEN 11/11** (the standalone P195 module); the standing mixed-histories row re-named in-step (`test_the_threshold_scope_excludes_the_never_claimed_class` — the never-claimed-never-acquired class stays OUTSIDE; the P189 doctrine stands).

**(c) M-07 (the bounded segment + the outstanding refusal + the calendar-month due date):** `last_end` selects `FILED/AMENDED` only AND `period_end <= gst_dereg_date` — a future-dated DRAFT can no longer push the final segment past the deregistration date (the pre-fix bug handed the empty-segment fallback the DRAFT's own `period_start` and the inverted pair reached `chk_return_dates` — the audit's "database date-check error"); the fallback reads the SAME bounded set. The typed `outstanding_returns_unfiled` refusal (naming the count + the first example + the remedy) fires at BOTH gates: `create_f8_final` (an unfiled F5 — DRAFT/COMPUTED/REVIEWED — inside the registration's life blocks creation; a future-dated DRAFT beyond the dereg date never blocks) and `file_return`'s F8-conditional finalization re-check (under the row lock, beside the P193 overlap gate; an F5's own filing is untouched). The due date: `_one_calendar_month_later` — one calendar month after the deregistration date preserving the day, month-length clamped (30 Apr → 30 May; 31 Jan → 28 Feb; 14 Nov → 14 Dec) — the F8-specific IRAS wording wins over the F5's month-end convention (F5 periods are calendar-aligned so the two readings coincide there). **RED 11/5 → GREEN 16/16** (the standalone module + the F5-control row proving the gate is F8-only); the p111 standing row re-aimed in-step (dereg 4/30 → due 5/30, was 5/31 — the doctrine changed, the house convention).

**(d) M-10 (the review invalidation on evidence mutation):** the shared `_reset_f8_review_on_mutation` helper — a REVIEWED F8 that gains or loses a schedule row, or whose final declarations are re-stated, returns to COMPUTED with `reviewed_at`/`reviewed_by_id` cleared (the P158 recompute precedent applied at the evidence seam: "the review stamps die with the status they certify"), inside the caller's transaction with `trg_audit_gst_return` landing the UPDATE evidence row (the invalidation is never a silent write). DRAFT rows are untouched (nothing certified, nothing to clear — no invented COMPUTED); the FILED/AMENDED immutability stands (the reset never fires there — the gate refuses first); the operator re-reviews via the standing `review_return` (COMPUTED → REVIEWED re-opens; the P154 segregation + P108 override gates re-engage on the fresh stamps). **RED 5/2 → GREEN 7/7** (the three mutation surfaces + the DRAFT control + the re-review cycle + the audit-evidence row + the filed-immutability control).

**(e) L-01-r2 (the box1_box6_routed checklist truth):** `routed` now requires BOTH boxes — FILED/AMENDED AND Box 1 > 0 AND Box 6 > 0 (the pre-fix item read routed on Box 1 alone: output tax unrecorded but the item claimed complete — the audit's exact complaint). The detail carries the reconciliation OBSERVATION: the filed Box 1/Box 6 figures beside the 9% standard-rate computation, with the mixed-rate/override-reason rider for divergent histories (the P14 evidence trail — the reasoned override path); the one-sided shapes name the missing figure with the routing remedy. `never_blocks_filing` unchanged (the reg-28/P111 disclosure doctrine — the checklist is the operator's pre-flight view, never a filing gate). **RED 4/5 → GREEN 9/9** (the audit's exact row + both-boxes + the symmetric hole + the reconciliation trio + the DRAFT pre-flight control + the never-blocks control).

**(f) THE VERSION-PIN SWEEP (the P193/P194 in-step convention):** schema rung v1.2.54 → **v1.2.55** — the header, the schema file's own VERSION CHANGELOG row, and the 76 current-rung pins across 31 test files (`scripts/bump_version_pins_p195.py`: the `Version: 1.2.55` header asserts, the `changelog_head` gates at p103/p107, the DEPLOYMENT §13 ladder row the p91 doc-drift gate derives — the residue report confirms only the HISTORICAL mentions stay at 1.2.54: the P194 ladder module's own docstring + the two rung-attribution comments). The API guide moves **3.99.3 → 3.99.4** (the P195 addendum: the acquired-as-going-concern body field + the conjunct cross-check + the outstanding refusal + the calendar-month due date + the review reset + the both-boxes checklist); `AGENTS.md` → **3.99.28** / `CLAUDE.md` → **2.143.0** (the L-6 drift check); DEPLOYMENT §13's v1.2.55 upgrade step + §16's P195 history row.

**(g) THE GATE-PROOF MATRIX (all by execution):** the wave's four modules GREEN at their own gates (11 + 16 + 7 + 9 rows); the full re-verification matrix post-bump — pytest **3356/3356** (the bare `pytest` house shape; +43 the four new F8 modules; 3356 collected verified pre-run) · vitest **1242/1242** (151 files — no frontend change this wave) · ruff ×2 **0** · mypy ratchet **0/0** (178 source files, the two-tree exclude) · rls_smoke **15/15** · the corpus/doc-truth gates post-bump (the ten CURRENT-status surfaces + the p84/p159/p161/p92/p102/p191 families) + the docker static family · **e2e:full 86/86 POST-change** (the mobile-nav verdict **17/17 — no TailwindCSS v4 bug**). The corpus: backend 3313 → **3356**, web 1242 unchanged, e2e 86 unchanged, badge 4641 → **4684** (`scripts/bump_status_corpus_p195.py`, the manifest the single source).

**(h) NO-GO (unchanged):** the audit pair's live-test residue on the public tunnel instance; the `skills/` tree (excluded from code checking/testing/compilation by the owner's instruction); `docs/archive/**`; the standing forward rows (the mypy remainder, the reverse-charge regimes, the hooks-tier siblings, the email-outbox dispatcher, the `webauthn_required` login-gate oracle twin) + the P196 register (the listing/UX wave: L-02-r2's paginated `list_returns`, L-1-r1, L-3-r1, L-7-r1 — plus this wave's registered edge: the F8-segment re-derivation after a post-creation F5 filing, the admin path today).


## [3.99.27] — 2026-12-12 — P194: The 2026-12-12 audit pair's auth/session wave (report 2's H-05 COMPLETED — the header-gated refresh-body split; report 2's M-05 COMPLETED — the forced-reset re-check at refresh; report 2's M-04 COMPLETED — the state-blind passwordless begin; report 2's M-09 COMPLETED — the guarded WebAuthn pre-check; report 2's M-08 COMPLETED — the central step-up registry + the FIVE new gates; report 1's M-3 COMPLETED — the TOTP escalating-lock ladder, schema rung v1.2.54; report 1's M-2 COMPLETED — the honest mfa_required posture + the device-scoped no-code charge)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-12_P194.md` §1):** the auth/session family minuted as P194 in P193 §1 executes THIS wave — all seven rows re-validated at source at `28fa7966` (the §0a ledger). The shape decisions: H-05's CONTRACT SPLIT (the explicit API-client header `X-LedgerSG-API-Client: v1` selects the body-refresh channel — browsers are the cookie channel by contract); M-2's DOC-CORRECT + the no-code charge (the challenge-after-password shape is NIST 800-63B-accepted; the THROTTLE the audit suggests lands as the device-scoped counter); M-3's escalating ladder on a cumulative `lock_count` column (rung v1.2.54, ADD COLUMN ONLY — the census HOLDS at 41/137/35); M-04's state-blind begin with the finish-time enforcement (the audit's own recommended shape); M-05's revoke-then-refuse; M-08's one central registry + five gates; M-09's guarded pre-check reusing the typed refusal code the verifier path already answers.

**(b) H-05 (THE WAVE'S HEAD — the header-gated refresh-body split):** the single-source `_token_envelope` module (`response_with_tokens` + `body_refresh_channel`, one gate for the whole family) wires the FOUR mint sites (register, login, refresh, the WebAuthn login): the browser envelope carries `{access, access_expires}` + the HttpOnly rotation cookie — the `refresh` secret NEVER renders in a browser-shaped body (the bundle contract row pins the key absent); the explicit `X-LedgerSG-API-Client: v1` header keeps the full `{access, refresh, access_expires}` pair (the API contract). The INPUT contract moves with it: the refresh + logout views honour the body `refresh` field ONLY with the same header — a header-less body presentation falls to the cookie, and with no cookie answers the standing "no refresh token" 401. **RED 7/4 → GREEN 11/11**; the measured blast radius re-aimed in-step: the 12 backend test files (180 rows green — the API-shaped rows gain the header, NEW browser rows pin the shrunk envelope), the e2e runner teardown + `creds.ts` + the specs, the web TS types (`auth-provider` — the browser envelope type drops `refresh`; the provider never read it), the guide's login/refresh/logout chapters + the standing curl examples.

**(c) M-05 (the forced-reset re-check at refresh):** the refresh path's user-row consult (the P157 enrolment block) gains the re-check — a session minted BEFORE the flag now finds `password_reset_required_at` set: the refresh attempt BLACKLISTS the presented token and answers the typed 401 `password_reset_required` (revoke-then-refuse — the audit's "revoke rather than rotate"; the successor never mints; the second attempt with the dead token answers the P112 revoked 401). The minted access token lives out its short life (the ≤15-min exposure the audit accepts); the session lineage dies at the next refresh. **RED 3/1 → GREEN 55/55** (the module + the whole refresh family).

**(d) M-04 (the state-blind passwordless begin):** `begin_passwordless` retires its two begin-time raises — a locked, forced-reset-flagged, inactive, passkey-less or unknown email answers by the SAME state-blind rule (a live passkey answers the real challenge; otherwise the synthesized decoy) — the account-state enumeration oracle is closed. The lockout + forced-reset gates fire at the ASSERTION FINISH, after the passkey proof identifies the caller (the `:658-659` pair MOVED to after-verification — a garbage-signature probe no longer reveals the locked state). The begin's docstring gate-order rewrites in-step. **RED 3/9 → GREEN 61/61** (the six-state matrix module + the whole WebAuthn family; the four P142 rows re-aimed to the state-blind contract).

**(e) M-09 (the guarded WebAuthn pre-check):** the user-controlled `authenticatorData` pre-read moves inside the guarded path — invalid base64, empty, undersized (decoded < 37 bytes: 32 rpIdHash + 1 flags + 4 counter) and oversized (> 64 KB) all answer the typed 400 `webauthn_verification_failed` (the exact code the verifier's own failure path uses — one code for the whole malformed family), never a 500. The serializer keeps its generic-shape role; the service guard is the single source of truth. **RED 6/2 → GREEN 29/29** (the invalid-base64, empty, 1-byte, 32-byte, 36-byte boundary, non-ASCII and oversized rows).

**(f) M-08 (the central step-up registry + the FIVE new gates):** `mfa_service` gains `STEP_UP_SCOPES` — the central frozenset naming every gated scope; `require_step_up` validates membership (an unregistered scope is the fail-closed internal refusal — drift cannot silently ungat). FIVE new gates join the standing five: `passkey_removal` (the service + the view, the sid plumbed — the parity row: the passkey removal now demands the SAME password + step-up ceremony as the TOTP deactivation), `org_deactivation` (the org DELETE view), `gst_registration` (the GST toggle), the conditional `gst_settings` subset (a PATCH touching `gst_registered`/`gst_reg_number`/`gst_reg_date`/`gst_scheme`/`gst_filing_frequency` is gated; a profile-only PATCH stays ungated), and `bank_details` (the bank-account PATCH). The P150 tier doctrine binds each: factor-less unprivileged actors pass (the substrate, the rls_smoke rows, the e2e users — unaffected); MFA-enabled actors need the 5-minute session-lineage window; privileged factor-less actors get the enrolment refusal. The frontend wires the shared `StepUpPrompt` on the four surfaces (the passkey card's remove flow, the GST classification card, the settings GST toggle, the bank-account dialog — the mfa-card's factor-switch + re-fire pattern); the vitest prompt rows pin render + re-fire; the e2e `passkey.spec` removal leg re-aims through the same CDP virtual authenticator's step-up ceremony. **RED 13/5 → GREEN 18/18** + vitest 8/8.

**(g) M-3 (the TOTP escalating-lock ladder — schema rung v1.2.54):** `core.totp_device.lock_count integer NOT NULL DEFAULT 0` (ADD COLUMN ONLY, idempotent block, applied to both live DBs; the census HOLDS at 41/137/35). The ladder: each lock increments the cumulative count and the window escalates **15 min → 60 min → the 24-hour cap** (`DEVICE_LOCK_LADDER_MINUTES` — lock #3 and every later lock stay 24 h; the P101 self-clearing reset-on-lock shape is dead: the counter no longer resets at the lock). At `lock_count ≥ 10` (≈ 50 cumulative wrong codes — the NIST ≤ 100 counsel at the conservative end) the `mfa_locked` answer carries the recovery-code remedy copy. Each lock transition emits the typed `MFA_DEVICE_LOCKED` audit row (the action word registered at EVERY ladder block — the p103 single-source drift gate's live catch); the emission keys on the update rowcount (the lock transition itself, not the wrong-code row); a valid code OR the recovery-code escape resets `failed_attempts` + `locked_until` + `lock_count` (the cap's way back); the success-code path demands a strictly-later timestep (the anti-replay rule). **RED 7/1 → GREEN 15/15**; the version-pin family re-aimed in-step (1.2.53 → 1.2.54 across the header + the changelog + the standing clusters).

**(h) M-2 (the honest `mfa_required` posture + the no-code charge):** the doc surfaces drop the false claim — `mfa_service`'s module docstring, the `auth_service` code comment and the guide's P136 addendum now say the truth: the challenge FOLLOWS a correct password (the two-request login the web page itself uses; NIST 800-63B accepts the shape — the second factor bounds the attacker). The THROTTLE the audit suggests lands as the device-scoped no-code charge: a correct-password + confirmed-device + NO-code response now increments the same `_record_wrong_code` counter (a prober accumulates to the M-3 ladder's budget — five no-code probes lock the device); the legitimate two-request login's SUCCESS resets it (zero UX cost). **RED 6/1 → GREEN** (the grep-pinned doc rows: no "never leaks"/"no oracle" claim survives; the charge rows; the UX-safety row).

**(i) THE IN-STEP RE-AIM WAVE + THE GATES' LIVE CATCHES:** the grandfather stamps (p8's `_make_limited_member`, p11's PATCH rows, the organisation_settings family — the P150 14-day window stamps, the conftest's own posture); the passkey-removal ceremony re-aims (p184 ×3, p146, p139 — the `_p194_open_step_up_window` helper; the revoked-credential-vs-sign-count check order verified before the move); the version-pin sweep (p107's `changelog_head` cluster the first pass missed) + the docs-ladder row (p91 — DEPLOYMENT §13's v1.2.54 step); the p126 substrate row (the shared test DB reloaded from the schema per the documented path — the mid-cycle cleanup had wiped the seed tax_code audit rows below the fresh-load baseline a fresh CI host always has); the p112 broad-except freeze (the Leg B best-effort blacklist narrowed to `(AttributeError, TokenError)` — the rotation's own precedent at :440; the freeze HOLDS at 53); the p160 ruff row; **tsc's live catch** (the passkey-card test's inline 3-arg `ApiError` rows vs the real 5-arg class — the `stepUpRefusal` factory cast, the mfa-card house pattern); **the 6 mypy regressions** (the audit_log shape narrowing at five sites — the house pattern; the ratchet back to 0/0).

**(j) THE GATE-PROOF MATRIX (all by execution):** the wave's modules (A–H) GREEN at their own gates; the full re-verification matrix ran post-bump — pytest **3313/3313** (the bare `pytest` house shape; +66 the seven new modules) · vitest **1242/1242** (151 files) · tsc 0 · eslint **0E/0W** · ruff ×2 0 · mypy ratchet **0/0** · rls_smoke **15/15** · the corpus/doc-truth gates re-run post-bump (49 rows) + the docker static family (62 rows) · **e2e:full 86/86 POST-change** (the mobile-nav verdict **17/17 — no TailwindCSS v4 bug**; the teardown's refresh blacklist through the P194 header re-aim). **The e2e's own live catch:** the first e2e:full pass surfaced a 14-spec contiguous tail failure (72/86) — the `passwordless.spec.ts` teardown's password-re-auth'd removal was the EIGHTH step-up re-aim site the Leg E wave MISSED (the typed 403 prompt answered the confirm click; the run pair's credential stayed ACTIVE — every later spec's login answered `webauthn_required`, the runner's own teardown included); the teardown re-aimed with the same CDP ceremony (the passkey.spec's shape), the residue cleaned, the re-run **86/86** with the pair's credentials both revoked at teardown. **The baseline at base was re-verified fresh by execution** (pytest 3247/3247, vitest 1240/1240 [151 files], rls_smoke 15/15, the fast static gates all 0).

**(k) NO-GO (unchanged):** the audit pair's live-test residue on the public tunnel instance; the `skills/` tree (excluded from code checking/testing/compilation by the owner's instruction); `docs/archive/**`; the standing forward rows (the mypy remainder, the reverse-charge regimes, the hooks-tier siblings, the email-outbox dispatcher — the M-3 lock e-mail rides it when it exists, the `webauthn_required` login-gate oracle twin) + the P195 (the F8 statutory wave) and P196 (the listing/UX wave) registers this plan carries forward.


## [3.99.26] — 2026-12-12 — P193: The 2026-12-12 audit pair's statutory data-integrity wave (report 1's H-1 + report 2's H-02 COMPLETED — the F5 period-overlap trio; report 2's H-03 COMPLETED — the IGDS pair-gating in BOTH implementations; report 2's H-01 COMPLETED — the credential forms' method="post"; report 1's M-1 COMPLETED — the ghost-id 404 mapping; report 1's L-5/report 2's M-06 COMPLETED — the token-expiry metadata from config; report 1's M-4 COMPLETED — the filed_late derived flag; report 1's L-4 COMPLETED — the remedy-route truth; report 1's L-2 COMPLETED — the health-detail token gate; report 2's L-03 COMPLETED — the eslint trio) + the deployment-posture batch (the docker/ family's hardening knobs + the tunnel README's before-you-expose checklist)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-12_P193.md` §1):** the owner's new 2026-12-12 audit pair was validated finding-by-finding at source (the §0a ledger — every code-level row confirmed at `6eed25b8`); the statutory data-integrity legs execute THIS wave, the auth/session legs (H-05's header-gated refresh-body split, the M-2/M-3/M-04/M-05/M-08/M-09 family) register as P194 with the design minuted, the F8 statutory family (H-06/M-07/M-10/L-01) as P195, the listing/UX family (L-02/L-1/L-3/L-7) as P196. **The overlap backstop is a TRIGGER, not an EXCLUDE constraint** — the house schema carries no extension dependencies (`btree_gist` may not be grantable on the §13-ladder's host role); the §11f `enforce_gst_period_lock` is the standing precedent, the org-row FOR UPDATE is the serialisation point, and the service-level exact-window exclusion keeps the P179 idempotent-window contract intact (the race loser still lands in the IntegrityError catch, never in the new refusal).

**(b) THE STATUTORY HEAD — H-1/H-02 (the F5 period-overlap trio):** report 2 reproduced the double-declaration LIVE (a quarterly F5 accepted over a FILED January monthly, recomputing the same S$750 of supplies); report 1's live org held a FILED monthly October AND a DRAFT quarterly Q4 covering October. THREE layers close it: **the FREQUENCY BINDING** — `create_return_periods` derives the frequency from `core.organisation.gst_filing_frequency` (a conflicting body is the typed 400 `filing_frequency_conflict` carrying the org's own value; the org-row `select_for_update()` doubles as the overlap serialisation point); **the OVERLAP REFUSAL** — a create whose derived window partially overlaps an existing F5 answers the typed 409 `overlapping_period` naming the conflicting return (exact duplicates stay the idempotent skip's jurisdiction — the `.exclude(period_start=period_start, period_end=period_end)` predicate); **the FILED GATES** — `generate_f5`/`file_return` refuse the typed 409 `overlapping_filed_period` when the return's window overlaps a FILED/AMENDED sibling (F5-vs-F5 only: F7s share the amended return's window BY DESIGN, the F7 exemption row). **The DB backstop:** schema rung **v1.2.53 TRIGGER-ONLY** — `gst.enforce_gst_period_overlap()` + the `trg_gst_return_period_overlap` attachment (BEFORE INSERT OR UPDATE OF org_id/period_start/period_end/return_type; the org-row FOR UPDATE serialises racing writers; the census HOLDS at 41/137/35 — no tables, no columns). The 14-row module: RED at base 9/14 (the binding rows, the overlap rows, the filed gates, the trigger rows, the concurrency row) → **14/14 GREEN**.

**(c) H-03 (the IGDS pair-gating in BOTH implementations):** the Python `if apportioned:` block unconditionally restored Box 18 = Box 8 + Box 20 = 18+19 — un-zeroing the pair the `igds_approved` gate had set the moment the org had a residual to apportion (the audit's live shape: a non-IGDS org showed Box 18 = S$58.50 while its payload said `igds_section="not_applicable"`); the SQL twin `gst.compute_f5_return` had NO IGDS predicate at all (the pair derived for EVERY org). The fix: the apportionment block re-derives 18/20 only for IGDS orgs + the twin gains the `v_igds` lookup and the CASE pair (the v1.2.53 FUNCTION-BODY rider — the audit's own named missing fixture, non-IGDS + residual apportionment, pins BOTH implementations: 4 rows, RED 2 → GREEN 4/4).

**(d) H-01 (the credential forms):** all three credential-bearing forms (`login/page.tsx`, `register-form.tsx`, `reset-password-form.tsx`) carried `onSubmit` with NO `method` attribute — with JS disabled (report 2's real-Chromium proof) the native GET submission serialised the PASSWORD into the URL. `method="post"` on all three + the 3-row vitest contract module (RED 3/3 → GREEN 3/3; the auth-form families 57/57).

**(e) M-1 (the ghost-id 404):** `custom_exception_handler` never mapped Django's `ObjectDoesNotExist` — ≥29 unguarded `select_for_update().get(...)` sites answered 500 for well-formed ghost UUIDs on write endpoints while GET answered 404 (report 1's live evidence: approve/void/generate/file all 500). The single-source mapping the audit named: the handler gains the `ObjectDoesNotExist` → 404 `not_found` branch (INFO-logged with the model name) — every service site inherits it. The 12-row parametrised walk (10 endpoint families + the GET-side pin + the direct handler row): **RED 11/12 → GREEN 12/12** (the serializer-guarded pair — payment-allocate/bank-tx-reconcile — keeps its designed typed 400 "not found in this organisation" refusal; the row pins the never-5xx contract).

**(f) L-5/M-06 (the token-expiry metadata):** `generate_tokens` hard-coded `access_expires = now + 15 min` while the refresh path derived from `SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"]` — two lifetimes for one token (report 2's live evidence: register reported 900s, the JWT carried 3600s). The fix: the config-derived shape; the 3-row module moves the profile to 7 minutes at BOTH SimpleJWT cache layers (`api_settings` + the `AccessToken.lifetime` class attribute — `override_settings` alone cannot reach either): **RED 2/3 → GREEN 3/3**.

**(g) M-4 (the filed_late flag) + L-4 (the remedy route) + L-03 (the eslint trio):** the FILED/AMENDED surface gains the derived `filed_late` + `days_late` (from the stored `filed_at` vs `filing_due_date` — the lateness evidence no longer vanishes at the penalty moment; the P160 `filing_late` contract unchanged, 5 rows RED 5 → GREEN 5/5); the never-computed file refusal now names the REAL generation route (`POST /api/v1/{org_id}/gst/returns/{id}/` — the pre-fix text advised the non-existent `/generate/` route, 2 rows); the totp-validity-copy trio's unused mock params are pinned at their call site (eslint **0 errors / 0 warnings**).

**(h) L-2 (the health-detail token gate) + the deployment batch:** the public `/api/v1/health/` shrinks to status/connectivity/version with ONE knob — `HEALTH_DETAIL_TOKEN` (templated in `.env.example`; UNSET keeps the full detail body: the Docker healthcheck, the P134/P153 pins and the readiness gates all hold, 5 rows RED 3 → GREEN 5/5; the in-network probes — the backend compose healthcheck, the z-mirror healthcheck, `check_docker_health.py` — send `X-Health-Token` through the same value). The z-sandbox compose plumbs the four before-you-expose knobs the audits named (`TRUSTED_PROXIES`, `CORS_ALLOWED_ORIGINS`, `WEBAUTHN_RP_ID`, `WEBAUTHN_ORIGIN` — all settings-read, never compose-plumbed before); `docker/readme_cloudflare_tunnel_config.md` gains the P193 hardening addendum (the Cloudflare Access steps, the edge HTTPS/HSTS rows, the single-hostname topology preference, the demo-credential rotation doctrine); `docker/env_settings_explained.md` documents the five new variables; the docker static gates stay green (79 rows incl. the p94 anchor symmetry the knob's anchor move satisfies).

**(i) THE IN-STEP RE-AIM WAVE (the binding's own blast radius):** six standing suites called `create_return_periods` with MONTHLY on default-QUARTERLY orgs (the mixed calendars the binding now refuses) — p111 ×3, p158, the gst-calculation API row, p18, p19 (+ the p176 reminder fixture's overlapping windows + the p109 row that pinned the OLD unconditional 18/20 restatement + the p153 F7-file-trail row caught by the filed-gate's F5-scope fix). All re-aimed to orgs whose own frequency says what the call passes (the binding's own contract); the reminders fixture derives non-overlapping 41-day bands; the p109 row's org goes IGDS (the restatement identity it asserts is the IGDS org's derivation now).

**(j) THE GATE-PROOF MATRIX (all by execution):** the wave's modules (A–I) GREEN at their own gates; the full re-verification matrix runs post-bump (the §4 TODO's closing rows) — pytest, vitest, tsc/eslint 0E/0W, ruff ×2, mypy, rls_smoke, mobile-nav POST-change, e2e:full POST-change, the static + corpus/parity/docs-index/env gates. **The baseline at base was re-verified fresh this cycle after a full environment rebuild** (pytest 3200/3200, vitest 1237/1237, e2e:full 86/86, mobile-nav verdict #171 17/17 — no TailwindCSS v4 bug, rls_smoke 13/13, the schema census 41/137 both DBs).

**(k) NO-GO (unchanged):** the audit pair's live-test residue on the public tunnel instance (the tunnel operator's own GC substrate sweep is the documented path — `scripts/gc_probe_orgs.py`); the `skills/` tree (excluded from code checking/testing/compilation by the owner's instruction); `docs/archive/**`; the standing forward rows (the mypy remainder, the reverse-charge regimes, the hooks-tier siblings, the email-outbox dispatcher) + the P194/P195/P196 registers this plan opens.

## [3.99.25] — 2026-12-11 — P192: The advisory PG-guard note (audit 1's AUD-14 COMPLETED — the register's LAST action row; the 2026-12-11 audit pair's action rows are now ALL closed) + THE E2E CLOSURE (the P190/P191 carried caveat's proof)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-11_P192.md` §1):** audit 1's AUD-14 — "the schema's PostgreSQL ≥ 16 guard aborts only its own `DO` block under `psql` without `ON_ERROR_STOP`; everything else loads on PG 15." The P179 wave landed the doctrine on the main paths (DEPLOYMENT §7's note + exact commands, `docker-initdb/02-test-db.sh`'s two flagged loads); this cycle's audit found the ONE missed edge: **`docker/run_tests.sh` line 17 loaded the schema unflagged** — the `docker/` family's own test-runner, exactly the "advisory under default flags" shape. The fix is the CALLER contract (never the guard block itself — it is correct as designed).

**(b) THE FIX + THE PIN (TDD):** `docker/run_tests.sh` gains `-v ON_ERROR_STOP=1` (matching the initdb script's own shape; the file's `set -e` then makes the guard's raise the hard refusal it was designed to be) + the p110 Docker-gate family gains the class-pinning census row (`TestTheSchemaLoadFlagCensusP192` — every `psql` load of `database_schema.sql` in the `docker/` family's scripts must carry the flag; a NEW edge script loading unflagged fails a gate, not a review). RED at base: **1 offender named** (`run_tests.sh:17`) → **16/16 GREEN**.

**(c) THE E2E CLOSURE (the fourth diagnosis — v4, the deterministic shape):** the P191 cycle's v3 had a silent logic bug — its wait condition (`wait <= stepMs`) could NEVER fire (the computed `wait` is always > the step length), so v3 silently degraded to the current window's code, which is always ≤ the leg-8 login's consumed counter — the anti-replay branch refused it every time (`invalid_totp`), reproduced across two full-suite runs. **v4:** wait past the NEXT 30s boundary (≤ one step), THEN take `nextStepCode` — with `L` the login's consumed counter and `W` the post-wait window, `matched = W+1 > L` holds by construction (the wait skips the whole window the login lived in), and the request-time offset (+1 or 0) sits inside the ±1 skew window — both branches pass deterministically. **The proof: e2e:full 86/86, ZERO failures** — the mfa journey's disable leg walked the step-up gate cleanly for the first time since P190, the journey ends MFA-free, and no later spec cascades. The P190/P191/P192 carried caveat is CLOSED.

**(d) THE VERIFICATION:** pytest **3200/3200** · vitest **1237/1237** (150 files) · tsc 0 / eslint 0E · ruff ×2 gates 0 · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav verdict **#170** 17/17 POST-change (no TailwindCSS v4 bug) · e2e:full **86/86** (THE CLOSURE) · the static + corpus/parity/docs-index/env gates green post-bump. The corpus: backend 3199 → **3200** (+1), web 1237 UNCHANGED, the badge 4522 → **4523**.

## [3.99.24] — 2026-12-11 — P191: The compliance-wording product copy (audit 1's AUD-13 COMPLETED — the neutral-wording wave: every live IRAS-compliance self-assertion becomes a support-truth statement [the label surfaces carry "IRAS F5-Ready" — the README tagline, the layout title, the not-found echo, the shell footer; the layout description carries the audit's own sentence "Prepares IRAS GST F5 figures (submission on myTax)"; the README badges move the regulator-blessing claim → "IRAS F5 Preparation" + the closed-set claim → "audit findings triaged" — the register IS a living triage; the § header's compliance wording → "IRAS F5 Preparation"; the PDF row's adjective → "IRAS-regulation tax invoices"; the poster's meta count 4,130 → 4,510 → 4,522 (the drift find: the badge was bumped while the meta kept a pre-P184 count); the registry gains the neutral-wording doctrine preamble]; the regulation CITATIONS stay untouched [Reg 11, the 5-year floor, the statutory basis, the partial-exemption — the platform implements what the regulation says; it never claims the regulator's blessing; the ASSERTION is banned, never the CITATION]; the API guide stays 3.99.1 [copy-only]; NO schema rung — the census HOLDS at 41/137/35)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-11_P191.md` §1):** audit 1's AUD-13 — "the product copy's compliance claim and the README badges are self-assertions. Recommend neutral wording… and keeping the P159 claims-registry doctrine." The label surfaces get the compressed support-truth ("F5-Ready" — the audit's sentence is for PROSE surfaces); the badges say what the platform does ("F5 Preparation") and what the register does ("triaged" — the P183–P191 waves ARE a living triage, never a closed set); the census spans the root docs + the web src + the backend apps trees (a new component re-using the old marketing string becomes a CI failure, not a review hope); the archive is excluded (historical documents keep their period language — the registry's precedence note governs).

**(b) THE GATE (TDD-first):** `tests/security/test_claims_wording_p191.py` — 12 rows: 4 banned-phrase census (the root docs + the web src + the backend apps + the badge block — the shields URLs percent-encode spaces, so the census reads BOTH the decoded and the encoded shapes) · 3 required-wording (the tagline + the layout metadata + THE MYTAX TRUTH PIN — the file toast's "Submit the figures in the myTax Portal" + the declaration card's "myTax confirmation" can never be silently copy-edited away) · 2 badge rows (the triaged pair + the poster's meta count == the manifest badge) · 2 header rows (the § header + the registry's doctrine preamble) · 1 over-scrub guard (the Reg-11 citation survives — the census pins the ASSERTION doctrine, not the CITATION doctrine). RED at `67b288ac`: **9 RED / 3 PASS** → **12/12**; the p118 claims-registry gate stays **9/9**.

**(c) THE LIVE FINDS:** the root-census dir-branch (the root `node_modules` — build state from this cycle's npm runs — exposed that the p159 gate's dir branch never applied the file-branch's own git-ignored doctrine; the tracked-content rule now applies to dirs too) · the poster's meta count (three sprints stale) · the p190-script splice residue (the SKILL §8 + DEPLOYMENT §7 lines carried a literal `' + P190_TAIL + '` from the p190 bump script's own old bug — both repaired with the real tail, and the p191 script's anchors re-aimed at the repaired shapes).

**(d) THE VERIFICATION:** pytest **3199/3199** · vitest **1237/1237** (150 files) · tsc 0 / eslint 0E · ruff ×2 gates 0 · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav 17/17 — verdict #169 POST-change: NO TailwindCSS v4 bug · e2e:full **86/86** (the P190 caveat CLOSED — the re-aimed mfa journey's full-suite proof) · the static + corpus/parity/docs-index/env gates green post-bump. The corpus: backend 3187 → **3199** (+12), web 1237 UNCHANGED (the copy wave touched no web rows — the gst-engine test-header neutralisation was in-place), the badge 4510 → **4522**.

## [3.99.23] — 2026-12-11 — P190: The MFA-deactivation step-up gate (audit 1's AUD-08 COMPLETED — the disarm joins the step-up-gated seam family: `deactivate()` gains the `sid` parameter + the `require_step_up(scope="mfa_deactivate")` gate between the device read and the P184 atomic tail [the password re-auth stays FIRST — the lockout counter moves on a wrong password whatever the window state; the factor-less caller keeps the `mfa_not_enabled` shape — the gate never runs for them]; the view threads `actor_sid(request)` so the window binds to the caller's token lineage [the P149 doctrine: a sid-less or wrong-lineage caller fail-closes — an unbindable window is no window]; the mfa-card UI joins the StepUpPrompt family [the 403 branch + the verified re-fire + the cancel path — 3 vitest rows]; the API guide moves **3.99.0 → 3.99.1**; DEPLOYMENT §12.10's list moves five → **six seams**; NO schema rung — the census HOLDS at 41/137/35)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-11_P190.md` §1):** audit 1's AUD-08 ("MFA deactivation needs only the password … Anyone with a hijacked session plus the password can strip the factor within the grandfather window. Fix: Require a fresh step-up (or the factor itself) to disable; block disable for privileged members unless another factor remains."). The house already owns the ceremony (`step_up(user, code, sid)` opens the 5-minute window; the client owns the prompt) — the gate IS the audit's "the factor itself" (the window is opened by a totp code or the passkey assertion). **The privileged clause is satisfied BY DESIGN, registered not implemented:** the platform's model is one factor per user (`uq_totp_device_live` + the P185 single-challenge passkey doctrine; `status()` reports one posture) — there is never "another factor" to remain, and the window already requires possession proof of the ONE factor being disabled; inventing a factor-count model would be a schema change the audit did not ask for.

**(b) THE GATES (TDD-first):** `tests/security/test_mfa_deactivate_step_up_p190.py` — 14 rows: 4 window (the typed refusal with the scope/ttl/factor details + the device INTACT behind the refusal; the fresh-window disarm; the stale-window refusal; the wrong-sid refusal) · 3 order (the wrong password still moves the lockout counter; the factor-less `mfa_not_enabled` shape; the atomic tail lands only on the gated success) · 3 sid (the sid-less fail-close; the own-sid pass-through; the re-minted-token refusal) · 2 privileged (with a window disarms; without one refuses — never a silent pass) · 2 view (the 403 envelope end-to-end; the post-ceremony 200). RED at `59664e22`: **13 RED / 1 PASS** (the pass: the factor-less row, already true) → **14/14**.

**(c) THE IN-STEP RE-AIM WAVE (the doctrine's own rows):** the p136/p184/p146 deactivate rows — 7 rows across three modules — re-aimed at the gated world: the `_open_window` helper (a next-step code; the enrollment consumed the current timestep's counter) rides the disarm rows, and the p136 view row now asserts BOTH the window-less 403 AND the post-ceremony 200 (the seam's own new contract). The vitest mfa-card suite: +3 rows (the 403 branch renders the prompt; the verified ceremony re-fires the same mutation; the cancel path) — with the mocked-module ApiError lesson (the card's `instanceof ApiError` catch reads the MOCKED class — a plain Error subclass falls to the generic branch) and the webcount surfaces (CLAUDE.md's Frontend row + the PAD twins, named by the p84/p159 gates themselves).

**(d) THE VERIFICATION:** pytest **3187/3187 ×2** · vitest **1237/1237** (150 files) · tsc 0 / eslint 0E · ruff ×3 gates 0 · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav 17/17 — verdict #168 POST-change: NO TailwindCSS v4 bug · e2e:full **86/86** · the static + corpus/parity/docs-index/env gates green post-bump. The corpus: backend 3173 → **3187** (+14), web 1234 → **1237** (+3), the badge 4493 → **4510**.

## [3.99.22] — 2026-12-11 — P189: The F8 retained-asset schedule (audit 2's M-08 COMPLETED — the final return gains the retained-asset inventory the disclosure only ever named: the NEW `gst.retained_asset` table [schema rung v1.2.52 ADDITIVE-ONLY, the census 40/133/35 → **41/137/35** — the OMV, the `input_tax_claimed` historical fact, the `going_concern_transfer` flag, UNIQUE(return_id, description)] + the `retained_asset_declaration` JSONB on `gst."return"` [the P151 NULL-is-honest shape] + three NEW endpoints [POST/DELETE the schedule rows; POST the three explicit declarations] + the five-row `final_return_checklist` READ surface [never_blocks_filing — the reg-28/P111 disclosure doctrine preserved] + the declaration echo on the existing `final_return_disclosure` block; the API guide moves **3.98.0 → 3.99.0** [the NEW endpoints + the new F8-detail keys]; the platform NEVER computes the output tax — Box 1/6 stays the operator's own overrides, the P111 doctrine)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-11_P189.md` §1):** audit 2's M-08 ("F8 retained-asset GST is a disclosure, not a complete filing workflow … No reviewed model captures retained-asset open market value, historical input tax or going-concern exceptions. IRAS requires applicable retained assets and certain pre-cancellation supplies in Box 1/6. Fix / test: Add a retained-asset schedule and final-return checklist with explicit zero/exception declarations and filing-declaration evidence. Test below/above $10,000, mixed input-tax histories, going concern and late invoices."). The P111/C disclosure (the `notes` line + the serializer's `final_return_disclosure` block) named the $10,000 rule but captured nothing. **The fix:** the SCHEDULE is a table (the P186 `reminder_delivery` precedent — one cycle old: §17b four-policy RLS, the P133-class audit trigger, the explicit app-role grant, CREATE-IF-NOT-EXISTS idempotence); the DECLARATIONS ride a JSONB column on the return (the P151 `filing_declaration` shape — NULL = a pre-rung F8); the CHECKLIST is a read surface only (never a file_return gate — the reg-28/P111 doctrine: a gate would re-introduce the silent-inventory failure mode); the Box 1/6 routing stays the operator's own overrides (the audit's own confidence note: a completeness gap, not a claim every F8 is wrong).

**(b) THE GATES (TDD-first):** `tests/gst/test_retained_asset_schedule_p189.py` — 16 rows: 4 schedule (add/remove/the typed duplicate/the non-F8 refusal) · 4 declaration (the stated-total-vs-sum cross-check with both numbers, the none-requires-empty refusal, the going-concern-uniformity refusal, the FILED immutability refusal) · 3 threshold (below/above the $10,000 line with the Box 1/6 routing named; the declared-total basis) · 2 checklist (the five-item shape + `never_blocks_filing`; the fresh-F8 pre-flight view) · 2 mixed-history (the claimed-class-only scope — 8000 claimed + 9000 not-claimed reads UNDER the threshold; the schedule read carries both classes) · 1 API (the three reverse()'d routes). RED-first at `e77d8ad7`: **16/16 failed** (every surface absent) → **16/16**.

**(c) THE IN-STEP RE-PIN WAVE (the P158 convention, tree-wide this time):** the v1.2.52 rung moved the schema header, the census (40/133 → 41/137 objects+policies, 35 → 36 audit-covered tables, 39 → 40 CREATE TABLE statements), and the Docker cluster's coherence pins. The re-pin touched **26 test files** (the version-header pins across tests/gst + tests/invariants + tests/security + tests/core; the census pins in the p107/p109/p111/p121/p122/p133/p136/p137/p139/p150/p186 families; the Docker coherence chain p98/p104/p106/p110/p141 + `check_docker_health.py`'s EXPECTED_* pair + its self-test fakes + `02-test-db.sh`'s fail-closed pair) + the doc census surfaces (DEPLOYMENT §4's verify comment 40 → 41 + §13's ladder gaining the v1.2.51 → v1.2.52 step; the SKILL §3's object/policy counts + §6's convention-6 line). The bump script (`scripts/bump_status_corpus_p189.py`) moved the corpus batch (backend 3157 → **3173**, badge 4477 → **4493**) across the ten CURRENT-status surfaces — made **re-runnable** this cycle (the idempotent badge step; the P186–P188 scripts died on a re-run after a partial pass).

**(d) THE VERIFICATION:** pytest **3173/3173 ×2** · vitest **1234/1234** (150 files) · tsc 0 / eslint 0E (3 pre-existing warnings) · ruff ×3 gates 0 · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav 17/17 — verdict #166 POST-change: NO TailwindCSS v4 bug · e2e:full **86/86** · the static + corpus/parity/docs-index/env gates green post-bump. The API guide moves 3.98.0 → **3.99.0** (the first minor bump since P182 — the three NEW endpoints + the two new F8-detail keys).

## [3.99.21] — 2026-12-11 — P188: The bounded corpus reader (audit 2's M-07 COMPLETED — the breach-corpus reader is FULLY STREAMING: the probe walks the file line-by-line against the ONE digest, NO set is ever built; the P137-era mtime cache is RETIRED with the set it held; the gauge counts lines metadata-only — the P153 `{loaded, corpus_entries}` shape UNCHANGED; the NEW `BREACH_CORPUS_MAX_BYTES` ceiling (default 256 MiB, 0 = unbounded) fails OPEN loudly; NO schema rung — the census stays 40/133/35; NO API contract change — the guide stays 3.98.0)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-11_P188.md` §1):** audit 2's M-07 ("Breach-corpus reads are unbounded in memory … `fh.read().splitlines()` and a full frozenset load every digest per process. Health status invokes the same reader, so health traffic can force both large loads. Multi-worker deployments multiply memory and mtime changes repeat it."). The pre-P188 reader materialised the WHOLE corpus as a `frozenset` cached per mtime generation; `corpus_status` rode the same reader, so every health request held the full set; no size knob existed. **The fix:** `_probe_corpus` (the streaming membership walk — O(1) memory, the corpus stays drop-in: no sortedness precondition, no index format; malformed/partial lines are never hits while valid digests still are) + `_count_corpus` (the metadata-only gauge walk — `corpus_entries` is the same honest count, at the cost of counting lines, never materialising) + the `_over_ceiling` guard (`BREACH_CORPUS_MAX_BYTES`: a corpus over it reads as OFF — the availability doctrine's own arm, never a boot gate, never a login blocker — but LOUDLY, `logger.error`; 0 = the operator's explicit unbounded escape hatch). The alternatives REJECTED in the minute: the sorted-file binary search (pushes a format contract onto the operator — a NEW failure mode the availability doctrine forbids) and the bounded cache (the cache's value was amortising a set-build that no longer exists; its cost WAS the defect).

**(b) THE GATES (TDD-first):** `tests/security/test_bounded_corpus_reader_p188.py` — 15 rows: 4 streaming-probe (hit/miss/trim+lowercase/the `_CORPUS_CACHE`-is-gone pin) · 3 gauge (the honest count from the count walk; `loaded` iff count > 0; the health payload's P153 shape pinned end-to-end) · 3 ceiling (over → OFF + the loud log; under → normal; 0 → unbounded) · 2 availability (unset/missing → OFF — the P137 doctrine rows) · 2 tolerance (malformed/partial lines; comments-only file) · 1 RSS (a ~1 MiB corpus probes with the process RSS high-water delta under 4 MiB — the audit's "test RSS with a corpus larger than the worker budget" answered in miniature). RED-first at `d737b0d4`: **5 failed / 10 passed** → **15/15**.

**(c) THE MID-CYCLE LIVE FINDS:** (1) the p188 bump script's §7b insertion spliced INSIDE the DEPLOYMENT assert's continuation lines (a syntax error at `bump_status_corpus_p188.py:249` the scripts-lint gate caught on the full run) — repaired, and the README expected-output row (P187's own miss, the p84 corpus gate's catch) is now the script's own §7b surface so every later derivation carries it. (2) **the logger-orphan interaction:** the ceiling row's caplog capture found nothing in the full-family run though it passed isolated — binary search across the security family pinned `test_iras_ack_reconciliation_p103.py`, whose own docstring names the mechanism ("a sibling test's dictConfig disables existing loggers"): a mid-suite `dictConfig(disable_existing_loggers=True)` orphans `ledgersg.security` forever. The fix is the p103 house idiom — probe the MODULE'S OWN `logger` reference (monkeypatched), never the re-fetched name. The lesson is pinned in the module docstring + the SKILL §9.

**(d) THE VERIFICATION:** pytest **3157/3157 ×2** · vitest **1234/1234** (150 files) · tsc 0 / eslint 0E (3 pre-existing warnings) · ruff ×3 gates 0 (the p188 bump script now in the clean set) · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav 17/17 — verdict #164 POST-change: NO TailwindCSS v4 bug · e2e:full **86/86** · the static + corpus/parity/docs-index/env gates green post-bump (the README expected-output row now in-step). The corpus batch: backend 3142 → **3157** (+15), web 1234 unchanged, e2e 86 unchanged, the badge 4462 → **4477**, moved by `scripts/bump_status_corpus_p188.py` across the nine CURRENT-status surfaces + §7b.

## [3.99.20] — 2026-12-11 — P187: The ambient-rounding completion (audit 2's M-06 COMPLETED — the residual 60 production `.quantize(` sites across 10 files now carry `rounding=ROUND_HALF_UP` explicitly; the exact-half tie-break at every read boundary is context-independent, pinned by the new AST gate `tests/invariants/test_quantize_rounding_p187.py` [every production quantize names its rounding mode]; NO schema rung — the census stays 40/133/35; NO API contract change — the guide stays 3.98.0, presentation-only)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-11_P187.md` §1):** audit 2's M-06 ("Document preview summaries inherit ambient Decimal rounding … Summary `quantize(Decimal("0.01"))` calls omit the rounding mode after accepting 4dp line amounts. Under normal ROUND_HALF_EVEN, `1.005` summarizes to `1.00`; the project's HALF_UP convention gives `1.01`.") — P179's Leg M fixed the NAMED sites (the calculation_service summary block); the class defect reached further: an AST scan at the P187 base counted **82 total `.quantize(` calls corpus-wide, 68 unguarded, 60 in production** (the serializers' presentation surfaces [20], the partial-exemption report blocks [18], decimal_utils' own arithmetic helpers [10], turnover_monitor's display blocks [4], gst views [3], and the payment/aged/invoicing/invoice-line/tax-code seams [6]). The live probe: `Decimal("1.005").quantize(Decimal("0.01"))` answers `1.00` under the ambient default — the audit's exact scenario, open at every residual site. **The fix is per-site explicit rounding** — the alternative (a settings-import global `getcontext().rounding = HALF_UP`) is REJECTED: an invisible thread-local global inverts the audit's "specify explicitly" doctrine, forks behaviour across entrypoints, and silently changes every third-party library's arithmetic; the house rejected the class at P179 already, and per-site explicit is the only shape the AST gate can pin. **The public contract answer (the audit's second ask):** public line nets ARE 2dp statutory bases at every read surface — the P146/F-14 "the raw 4dp storage figure never leaks" doctrine; the presentation quantize IS the boundary, and its tie-break is now independent of the caller's thread state.

**(b) THE GATES (TDD-first):** `tests/invariants/test_quantize_rounding_p187.py` — 12 rows: 3 AST-gate (every production quantize names its mode [the scan excludes `tests/` — the honest residue: a test may legitimately assert floor behaviour under the default context]; the deliberate ROUND_DOWN truncation class stays explicit and admitted; the measured 74-call population pinned) · 3 boundary (the audit's raw-4dp exact-half fixture presented through `get_net_gst` answers "1.01" under the default context; the same under a polluted ROUND_HALF_EVEN caller context — the ambient-inheritance probe; the arithmetic helpers [sum_money/multiply_money/divide_money/calculate_percentage/extract_gst_from_inclusive] answer HALF_UP at the half of the 4dp class under the polluted context) · 2 helper-contract (money/rate keep their localcontext arms — the regression pin; round_half_up unchanged) · 2 serializer/report (the 4dp storage never leaks — the boundary row; the partial-exemption report idiom) · 2 doctrine (the contract prose; the tests-outside-the-gate residue). RED-first at `853b87b4`: **4 failed / 8 passed** (after the test-shape corrections: the scan's tests/ exclusion, the real symbol names, the 4dp fixture class — MONEY_PLACES is 4dp, so the half probes need 5dp inputs) → **12/12**.

**(c) THE MID-CYCLE LIVE FINDS:** the baseline's own detector — the full-suite run tripped `test_root_artefact_census_p159` on `dir:.pytest_cache`: my own earlier erroneous ROOT-level pytest invocation (collecting the excluded `skills/` tree and losing pytest.ini's rootdir) created the root cache dir, which the P186 `git add -A` then tracked. Repaired in-cycle (untracked, removed, `.gitignore` gains `.pytest_cache/`) and the lesson is now the SKILL §8 note: **run pytest from `apps/backend/` only**. The patcher's own finds: the multiline `quantize(` calls (the paren-matching arm), the E501 wraps (12 lines), the missing import in invoicing/views (the F821), and the import-sorting arm (I001).

**(d) THE VERIFICATION:** pytest **3142/3142 ×2** · vitest **1234/1234** (150 files) · tsc 0 / eslint 0E (3 pre-existing warnings) · ruff ×3 gates 0 · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav 17/17 — verdict #162 POST-change: NO TailwindCSS v4 bug · e2e:full **86/86** · the static + corpus/parity/docs-index/env gates green post-bump · the session-385 screenshots 8/8 (slots 2184–2191). The corpus batch: backend 3130 → **3142** (+12), web 1234 unchanged, e2e 86 unchanged, the badge 4450 → **4462**, moved by `scripts/bump_status_corpus_p187.py` (the P186 lesson applied: every replace-pair anchor audited BEFORE the run — the README expected-output row the p186 script missed is now in-step).

## [3.99.19] — 2026-12-11 — P186: The filing-reminder delivery outbox (audit 2's M-05, the standing register's head — the durable (return_id, milestone_day, recipient_email) evidence row makes every sweep retry idempotent; the FIRST new table since P139 [schema rung v1.2.51, the census 39/129/34 → 40/133/35]) — NO API contract change (the guide stays 3.98.0; the beat-log's deduped/failed keys are additive)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-11_P186.md` §1):** audit 2's M-05 ("Reminder retries are not idempotent … there is no durable delivery record. The docstring itself says a same-day rerun re-sends email. A later-org failure and retry repeats earlier successful sends.") — the outbox row IS the delivery evidence, not a queue: the sweep keeps its single-pass shape but every send is preceded by a CLAIM against `gst.reminder_delivery`'s UNIQUE triple (the INSERT's IntegrityError arm IS the ON CONFLICT DO NOTHING, savepoint-wrapped so a caller's ambient transaction survives the refusal; the ORM cannot express it natively — the UNIQUE decides, no read window). Claim-first → send → stamp `sent_at`: a crashed worker leaves an unstamped lease the next run re-takes (a 15-minute `claim_expires_at`; a stamped row is NEVER re-claimed — the evidence is final). The milestone key is the SET MEMBER (14 / 3 / -1 — `REMINDER_MILESTONE_DAYS`), never the calendar date: a re-run on ANY day dedupes the same milestone. **The partial-failure shape (the audit's own org-A/org-B scenario):** the per-recipient loop isolates orgs — A's stamped evidence survives B's send failure (the failure counts in `failed` and re-raises for Celery's retry semantics), the retry re-enters, B re-claims and delivers, A dedupes (NEVER re-sent).

**(b) THE SCHEMA RUNG v1.2.51 (ADDITIVE-ONLY, the FIRST new table since P139):** `gst.reminder_delivery` (id · return_id FK · org_id FK · milestone_day SMALLINT CHECK IN (14,3,-1) · recipient_email VARCHAR(254) · claimed_at · claim_expires_at · sent_at · the UNIQUE triple) + the §17b four-policy RLS set (the hand-created block — the §12 generator set stays at its historical 19) + the P133-class audit trigger (`trg_audit_reminder_delivery` — the delivery rows land the immutable trail) + the explicit app-role grant (the P138 self-contained-rung convention) + the `REMINDER_SENT` vocabulary word at ALL FIVE action-CHECK sites (the P152 DNC precedent) + the `('gst','reminder_delivery')` entity-whitelist pair in `audit.append_event` (the P96/P104 live-row doctrine — the row carries org_id on itself). The census moves **39/129/34 → 40/133/35**, re-pinned in-step across the 11 census suites + the p111 file-derived table count (38 → 39) + the version-pin family (105 tokens, the p186 repin script).

**(c) THE GATES (TDD-first):** `tests/gst/test_reminder_outbox_p186.py` — 12 rows (2 idempotence [the audit's "a same-day rerun re-sends" sentence answered: run 2 sends nothing; the later-day rerun dedupes the same milestone] · 2 partial-failure [the audit's own scenario, both halves] · 2 claim semantics [the live lease holds mid-send; the expired lease re-claims; the stamped row is final] · 2 evidence [the stamp + the trigger row; the five-site vocabulary] · 2 schema [the 40/133 census live; the UNIQUE's raw-INSERT refusal] · 2 regression [the unstaffed org still warns, no rows claimed; the task seam byte-identical]). RED-first at `78368d06`: **11 failed / 1 passed** → **12/12** after the legs. The mid-cycle live catches: the ambient-transaction poisoning (the claim's IntegrityError needed the savepoint arm — the django_db shape), the LEASE_HELD-vs-DEDUPED vocabulary (the first tests wrote DEDUPED for a live lease; the three-word vocabulary is the design's own truth), and the canonical census filter (the django_%/auth_%/token_blacklist_% exclusions — my first query counted 42).

**(d) THE VERIFICATION:** pytest **3130/3130 ×2** · vitest **1234/1234** · tsc 0 / eslint 0E · ruff ×3 0 (the p186 module + the two repin scripts pass the scripts gate) · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav 17/17 — verdict #160 POST-change: NO TailwindCSS v4 bug · e2e:full **86/86** · the static + corpus/parity/docs-index/env gates green post-bump · the session-383 screenshots 8/8 (slots 2168–2175). The corpus batch: backend 3118 → **3130** (+12), web 1234 unchanged, e2e 86 unchanged, the badge 4438 → **4450**, moved by `scripts/bump_status_corpus_p186.py`.

## [3.99.18] — 2026-12-11 — P185: The ceremony serialization + the reseal completion (audit 2's M-03 + M-02, the standing register's head — the per-user FOR UPDATE lock at every begin + the live-challenge DDL backstop [schema rung v1.2.50 INDEX-ONLY] + the `mfa_reseal_devices` rotation-completion command) — NO API contract change (the guide stays 3.98.0; the two new typed refusals ride the existing envelope)

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-11_P185.md` §1):** audit 2's M-03 ("Enrollment and challenge begin operations are not serialised per user … parallel tabs/retries can create competing ceremonies or make the first client's challenge unusable; a partial-unique constraint may turn the race into an IntegrityError instead of duplicates; that remains an uncontrolled failure") — the user row IS the ceremony's serialization point: every begin path (`begin_enrollment` TOTP + `_mint_challenge`'s four WebAuthn callers — registration / login / passwordless / step_up) takes the AppUser row FOR UPDATE inside ONE `transaction.atomic()` block FIRST (the P146 per-device doctrine lifted to the user row — the audit's own fix text), then the supersede/mint runs inside the SAME block. The webauthn supersede now consumes ALL unconsumed same-kind rows (an expired-but-unconsumed row is already dead — the TTL is its own lifecycle; consuming it keeps the index predicate IMMUTABLE: `NOW()` cannot ride an index predicate — the rung's live design note). The schema rung **v1.2.50 INDEX-ONLY** adds the partial-unique index `uq_webauthn_challenge_live_kind` (ONE unconsumed challenge row per user+kind — the DDL backstop for any future begin that skips the lock; the IntegrityError answers as the typed `webauthn_challenge_conflict`, never an uncontrolled 500; the census UNCHANGED at 39/129/34). The TOTP side needs NO new index — `uq_totp_device_live` already backstops the enrollment create (the typed `mfa_enrolment_conflict`).

**(b) M-02 (the reseal completion):** the NEW `python manage.py mfa_reseal_devices` batch command — **dry-run by default** (`--commit` writes), **bounded** (`--batch-size` default 100, `--sleep` default 0.5s between batches), **resumable** (each row's envelope write is its own committed atomic unit; a killed run's mixed state is completed by a re-run; a second run reports `already on the primary` rows and re-seals nothing), **verify-before-write** (the candidate envelope round-trips under the PRIMARY before the stored row is replaced), **fail-closed accounting** (an unsealable row is reported by id — never the secret — the healthy rows still re-seal, the command exits non-zero), **zero secret logging**. The DEPLOYMENT §12.9 rotation runbook's "re-seal lazily as users re-verify" sentence is replaced by the command's procedure (the completion mechanism the lazy story never was — dormant users' rows complete too; the E098 drift probe stays the completion check).

**(c) THE GATES (TDD-first):** `tests/security/test_mfa_ceremony_serialization_p185.py` — 12 rows (the two supersede observables [the second begin sees the first's superseded state — one live row by construction]; the two typed-conflict refusals [the DDL backstops answered typed]; the four reseal rows [dry-run inert / commit reseals under the rotation window / the idempotent no-op / the unknown-key failure reported with the healthy rows still re-sealed]; the two source-gate rows [the lock-before-mint order + the no-secret-logging walk]; the two single-ceremony happy paths [the lock adds no friction]). RED-first at `c6f6a056`: 7 failed / 5 passed → **12/12** after the legs.

**(d) THE BASELINE REPAIR (the cycle's first live find, fixed before the plan):** the P184 corpus bump missed the PAD's Test Breakdown table — `AGENTS.md`/`Project_Architecture_Document.md` carried Backend 3094 / Total 4,268 while the manifest read 3106/4426 — caught by the baseline's own `test_pad_metric_truth_p159` gate (the detector the P159 doctrine built); both rows re-pinned, and the new p185 bump script now owns BOTH the Test-Coverage and the Test-Breakdown pairs (the miss class closed at the script level).

**(e) THE VERIFICATION:** pytest **3118/3118 ×2** · vitest **1234/1234** · tsc 0 / eslint 0E · ruff ×3 (the p185 module + the command + the repin/bump scripts pass the scripts gate) · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav 17/17 — verdict #158 POST-change: NO TailwindCSS v4 bug · e2e:full **86/86** · the static gates (docs-index / count-parity / corpus / census / runbook / Docker) green post-bump · the session-381 screenshots 8/8 (slots 2152–2159). The corpus batch: backend 3106 → **3118** (+12), web 1234 unchanged, e2e 86 unchanged, the badge 4426 → **4438**, moved by `scripts/bump_status_corpus_p185.py`.

## [3.99.17] — 2026-12-11 — P184: The MFA lifecycle audit criticality (audit 2's M-01, the standing register's head — the four state-mutating emissions fail-closed critical + atomic; the observability words' residual-availability minute) — NO schema rung, NO API contract change

**(a) THE DECISION (the classification minute, `docs/REMEDIATION_PLAN_2026-12-11_P184.md` §1):** the audit's own remedy text — "Classify security-state emissions as critical and atomic, or explicitly minute a residual-availability decision" — P184 takes the FIRST arm for the four lifecycle words: `MFA_ENABLED` (arming TOTP), `MFA_DISABLED` (the disarm), `MFA_PASSKEY_ADDED` (planting a credential), `MFA_PASSKEY_REMOVED` (stripping a credential) all become `critical=True` (the P126 `AuditEventLog.emit` mechanism — the emit re-raises after logging at ERROR, the caller's transaction rolls back) and each lifecycle method wraps its mutation tail in ONE `transaction.atomic()` block: a lifecycle change that cannot be audited does not happen (the P126 membership model, made self-sufficient — the ambient ATOMIC_REQUESTS transaction still covers the view path). The SECOND arm is minuted in writing for the two observability words: `LOGIN` and `MFA_STEP_UP` stay fail-open (a degraded audit writer must never refuse a legitimate login or step-up). The alternatives minuted: the all-critical variant REJECTED (a login refused because the audit writer is degraded is an availability defect the audit does not ask for); the enqueue-and-retry variant REJECTED for this cycle (M-05's outbox is the register's own standing item; the atomic commit IS the retry boundary — the operator re-runs the lifecycle action, the typed refusal carries the failure); the trigger-only variant REJECTED (the triggers capture row shapes, not the curated entity-anchored vocabulary the emission whitelist is built on).

**(b) THE REPAIR (no rung — v1.2.49 holds; the census UNCHANGED at 39/129/34):** `mfa_service._emit_mfa_audit` + `webauthn_service._emit_audit` gain the `critical: bool = False` kwarg — the critical leg emits WITHOUT the blanket swallow (the emit's own re-raise propagates to the caller's atomic block), the default leg keeps the loud-swallow contract exactly. `confirm_enrollment`: the confirm stamp, the 8-code mint, the session revoke, and the emission land inside ONE atomic block (the failure-accounting paths — the wrong-code counter — stay OUTSIDE on purpose: the lockout ledger survives the typed refusals). `deactivate`: the revoke, the recovery-set revoke, the session revoke, and the emission in ONE block. `finish_registration`: the emission MOVES INSIDE the method's existing atomic block (the credential write + the conditional challenge consumption + the emission as one unit — the pre-P184 shape had the emission OUTSIDE, where a failed emission left the passkey planted unaudited). `remove_credential`: the revoke + the emission in ONE block. NO view changes, NO signature changes, NO API surface changes.

**(c) THE SUITES:** `tests/security/test_mfa_emit_criticality_p184.py` — 12 rows (RED-first at `16c35dbe`: 8 failed / 4 passed): the four classification rows (mock `AuditEventLog.emit`, assert the `critical` kwarg per lifecycle action — the P126 classification shape), the four rollback rows (surgical fault-injection — the writer dies ONLY for the target action; each asserts the typed raise AND the unchanged state: `confirmed_at` null + no recovery codes, `revoked_at` null, no credential row, the credential un-revoked), the two fail-open pins (the helper-level residual-availability minute — `_emit_mfa_audit(user, "LOGIN")` and `_emit_audit(user, "MFA_STEP_UP")` with the writer faulted swallow), the two happy-path rows (critical is not fragile — the writer up, the arming lands its `MFA_ENABLED` row with the codes, the strip lands its `MFA_PASSKEY_REMOVED` row with the revoke). No premise updates — no existing row pinned the old swallow on the lifecycle words.

**(d) THE API CONTRACT (UNCHANGED — the guide stays 3.98.0):** the emission contract is service-internal; the four lifecycle endpoints' request/response shapes are byte-identical (the critical re-raise surfaces as the internal-error 500 under the ATOMIC_REQUESTS rollback — the correct posture for an atomicity failure, not an API behavior).

**(e) THE VERIFICATION:** pytest **3106/3106 ×2** consecutive (84.1 s + 84.4 s) · vitest **1234/1234** (150 files) · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff ×3 gates green (the new bump script passes the scripts gate) · mypy ratchet 0/0 · rls_smoke 13/13 as `ledgersg_app` · mobile-nav **17/17 — verdict #156 POST-change: NO TailwindCSS v4 bug** · e2e:full **86/86** (6.3 m) · the corpus/census/Docker/docs-index/env static gates green post-bump · the session-379 screenshots 8/8 (slots 2136–2143). The corpus batch: backend 3094 → **3106** (+12), web 1234 unchanged, e2e 86 unchanged, the badge 4414 → **4426**, moved by `scripts/bump_status_corpus_p184.py` (the manifest + the README badge/intro/Backend row + the README expected-output comment + the PAD/AGENTS twins + the z-sandbox expect-lines + the docker README's expected totals + the poster + the sandbox SKILL §8 pytest line + the DEPLOYMENT §7 expected line; the CLAUDE frontend row and the docker schema pin UNCHANGED — a backend-only cycle with no rung).

## [3.99.16] — 2026-12-11 — P183: The F5 Box-13 P&L sourcing (audit 2's H-03 + audit 1's AUD-06, the standing register's head, ADR-P183-governed) — the second schema rung since P178 + the second API contract change since P178

**(a) THE DECISION (ADR-P183, `docs/ADR-P183-box13-pl-sourcing.md` — the product ADR first):** Box 13 moves from the GST-mapped sales-document aggregation to the accounting basis IRAS defines for it — the period's P&L operating revenue per the books: the GL journal lines posted to REVENUE-typed accounts (`coa.account_type.code = 'REVENUE'` — the seeded 4000/4100/4200/4300 family, resolved through the FK with the `account_type` VARCHAR fallback), netted `base_credit − base_debit` (the SGD base columns), the entry date within the F5 window. The IRAS exclusions ride the COA by construction — the type-7 OTHER_INCOME family (grants, disposal gains) and the asset/liability families never feed it; journal-only revenue (manual journals crediting revenue accounts — accruals, year-end adjustments) IS included — the P&L truth the document-sum can never see. The pre-P183 document-sum survives as the DISCLOSED reconciliation basis (`box13_document_basis`) + the variance (`box13_gl_variance`) — a non-zero variance WARNs through the P120 legacy_fallback_rows pattern (the service log + the serializer warnings array + the F5 panel's note; the filer never files a divergent figure blind). The supply-side boxes (1–8, 14) are UNCHANGED — one return, two statutes. The entity rules (group representatives, foreign companies, backdated registration, sole proprietorships, the F8 retained-asset schedule) are registered out-of-scope in the ADR's own forward note.

**(b) THE RUNG (v1.2.49, ADDITIVE-ONLY):** `gst."return"` gains `box13_document_basis NUMERIC(19,4) NOT NULL DEFAULT 0` + `box13_gl_variance NUMERIC(19,4) NOT NULL DEFAULT 0` — the disclosed reconciliation pair persisting through the review/file lifecycle (the P120 precedent). The census UNCHANGED at 39/129/34; the idempotent `ADD COLUMN IF NOT EXISTS` ALTER on BOTH databases (the §13 ladder row); the SQL twin `gst.compute_f5_return` re-created in-step (the GL read for v_box13 + the two columns in the INSERT — one implementation basis, one truth); the version-pin family re-pinned by `scripts/p183_repin_version_family.py` (96 tokens).

**(c) THE SUITES:** `tests/gst/test_box13_gl_sourcing_p183.py` — 12 rows (RED-first at `7f09fe1b`: 11 failed): the posted operating-revenue tie (both bases agree — the ordinary sale), the journal-only revenue inclusion (the accrual the document-sum missed — the variance disclosed), the grant exclusion (the type-7 OTHER_INCOME account), the agency-receipt exclusion (the liability family), the fixed-asset-disposal exclusion, the capital-asset document line's GL-basis exclusion + the document-basis carry + the variance (the P182 one-sale-two-statutes pin, now on the revenue box), the credit-note netting through the GL (the reversal legs), the posted USD sale's SGD base, the mixed-book payload (all three keys), the supply-boxes-unchanged pin (Box 1/6 still carry the capital-asset sale — GST is due), the SQL-twin agreement (the same three figures + the persisted columns), the DDL gate (the two columns at the pinned v1.2.49). The premise updates (NOT deletions — the P182 p155 convention): the p160 characterization module's box13 rows flip to the `box13_document_basis` key (the module's truth is the DOCUMENT routing); the f5_tieout fixture posts its sales document through the production path (the tie-out stays 1600.00 under the GL basis); the twin_alignment p148's `_sale` posts + its out-of-scope row flips to the honest P&L premise (the out-of-scope sale IS revenue in the books — 150.00 on the GL basis, 100.00 on the document basis, the variance 50.00 disclosed); the p95 FX module's box13 row flips to the document-basis key (its FX truth is the document-side SGD base). The web half: the F5 panel's Box-13 reconciliation note (the P124 fallback-note's shape — both figures + the divergence class + the REVIEWED attestation remedy; quiet at zero variance) + the Box-13 label repair ("Total value of supplies" → "Total value of revenue" — the IRAS form's own noun) — 2 vitest rows.

**(d) THE API CONTRACT (the guide moves 3.97.0 → 3.98.0):** the F5 detail payload gains `box13_document_basis` + `box13_gl_variance` (the top-level detail keys — the serializer always sends both, "0.00" variance is the normal tied case) and the `warnings` array gains the non-zero-variance row (the reconciliation disclosure + the REVIEWED attestation remedy); the boxes' own `box13` value is redefined to the P&L basis (the schema's own column semantics — the API's documented surface change).

**(e) THE VERIFICATION:** pytest **3094/3094 ×2** consecutive (86.4 s + 91.1 s) · vitest **1234/1234** (150 files) + **the coverage gate exit 0 with the floors UNCHANGED** · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff ×3 gates green (the new repin + bump scripts pass the scripts gate) · mypy ratchet 0/0 · rls_smoke 13/13 as `ledgersg_app` · mobile-nav **17/17 — verdict #155 POST-change: NO TailwindCSS v4 bug** + the translate probe PASS · e2e:full **86/86** (6.2 m through the canonical runner) · the corpus/census/Docker/docs-index/env static gates green post-bump · the session-377 screenshots 8/8 pixel-verified (2120–2127). The corpus batch: backend 3082 → **3094** (+12), web 1232 → **1234** (+2), the badge 4400 → **4414**, moved by `scripts/bump_status_corpus_p183.py` (the manifest + the README badge/intro/rows + the two expected-output comments + CLAUDE/PAD/AGENTS twins + the z-sandbox expect-lines + the docker README's expected totals + the docker README's live first-boot schema pin v1.2.48 → v1.2.49 with the volume-upgrade note + the poster + the sandbox SKILL §8 + the DEPLOYMENT §7 expected line).

## [3.99.15] — 2026-12-11 — P182: The registration monitor's statutory-basis redesign (audit 2's H-02, the standing register's head, ADR-P182-governed) — the first schema rung since P178 + the first API contract change since P178

**(a) THE DECISION (ADR-P182, `docs/ADR-P182-registration-monitor-statutory-basis.md` — the product ADR first, the P181 register's own wording):** the monitor's four-level vocabulary (the DDL's own CHECK — NONE/WATCH/WARNING/CRITICAL) stays; the LEVELS' DRIVERS move to the IRAS statutory basis — **CRITICAL = the completed CALENDAR YEAR's taxable turnover strictly `>` S$1m** (the 1 Jan–31 Dec window preceding the evaluation date; the application window closes **30 January** of the following year — the alert carries the deadline + the overdue state; exactly S$1m NEVER triggers — IRAS's "more than"), **WARNING = the operator's DECLARED evidenced forecast strictly `>` S$1m** (the P157 policy key `gst_registration_forecast` — the amount + a REQUIRED 8–200-char evidence basis + an ordered ≤366-day effective window, `declared_at` server-stamped, CanManageOrg-gated, the §11a DB audit trigger lands the change row: the declaration itself is evidence), **WATCH = the rolling run-rate or the declared forecast `>=` 80%** (the audit's own notify band — a courtesy notification, never a statutory determination). The **capital-asset exclusion** rides the existing COA: sales lines posted to FIXED_ASSET-sub-typed GL accounts (1510/1520/1530) are excluded from the registration turnover AND the run-rate — disclosed via `capital_assets_excluded`, NEVER from the F5 boxes (one sale, two statutes — the F5/F7 compute is untouched, pinned by the box-compute row). The rolling-365 window + the trailing-90-day ×4 annualisation are INFORMATIONAL ONLY since P182 (the refusal-to-invent doctrine: the platform never invents the operator's own expectation).

**(b) THE RUNG (v1.2.48, ADDITIVE-ONLY — the first since P178):** `gst.threshold_snapshot` gains `statutory_cy_revenue NUMERIC(12,4) NOT NULL DEFAULT 0` (the completed-CY basis — `threshold_pct` carries THIS basis's pct, its own "the retrospective basis" comment stays true) + `forecast_amount NUMERIC(12,4)` (nullable — the declaration that drove the WARNING level, NULL when none). The census UNCHANGED at 39/129/34 (no new tables, no new policies); the idempotent `ADD COLUMN IF NOT EXISTS` ALTER on BOTH databases (the §13 ladder row); the version-pin family re-pinned by `scripts/p182_repin_version_family.py` (93 tokens; the P178 suite's own rung locator preserved — the locator-skip rule's one live catch this cycle, found by the suite's own red row).

**(c) THE SUITES:** `tests/gst/test_turnover_monitor_statutory_p182.py` — 19 rows (RED-first at `a905fcf5`: 16 failed): the exactly-S$1m boundary, the one-cent crossing + the deadline + the overdue state (both the open-window and closed-window evaluations), the year-boundary basis flip (31 Dec → 1 Jan: the completed year rolls), the capital-asset-only crossing + the mixed case + the run-rate exclusion + the F5-boxes-still-carry-the-sale pin, the mid-year rolling crossing never firing the statutory bands (WATCH at most), the declared-forecast WARNING at zero trailing sales, the expired-forecast ignore, the exactly-at-threshold forecast (strict `>`), the validator's four typed refusals, the snapshot upsert writing the two new columns + the NULL-forecast row, the DDL gate (the two columns + the pinned header), the view pair (the statutory payload + the policy-surface PUT round-trip). The p155 module's premise rows flipped in-step (the supersession note — the module's own truths that hold keep their rows: the Box1+Box2 read basis, the credit-note netting, the registered-org posture, the upsert, the audit trigger, the sweep seam, the view gates). The web half: the reports page's turnover banner's statutory copy — 6 vitest rows replacing 5 (the calendar-year CRITICAL headline + the deadline + the overdue state + the open-window variant, the declared-forecast WARNING copy with the operator's own evidence basis riding the copy, the run-rate WATCH band, the quiet pins).

**(d) THE API CONTRACT (the guide moves 3.96.0 → 3.97.0 — the first REAL surface change since P178):** the turnover-status payload gains the statutory keys (`statutory_basis`, `basis_year`, `statutory_cy_taxable`, `capital_assets_excluded`, `rolling_pct`, `forecast` {amount, pct, basis, declared_at, effective_from, effective_to} | null, `application_deadline` | null, `overdue`) and the two pct keys are REDEFINED (`retrospective_pct` = the statutory calendar-year pct; `prospective_pct` = the declared-forecast pct, `0.00` when none); the latest-snapshot row carries the two new columns; the policy surface gains the third registered key (`gst_registration_forecast`).

**(e) THE VERIFICATION:** pytest **3082/3082 ×2** consecutive · vitest **1232/1232** + the coverage gate exit 0 (the floors UNCHANGED — the hooks tier holds its P181 repair at 72.64/61.2/70/72.34; the file count 150 unchanged) · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff ×3 gates (the new repin + bump scripts pass the scripts gate) · mypy ratchet 0/0 · rls_smoke 13/13 as `ledgersg_app` · mobile-nav 17/17 — verdict **#154 POST-change: NO TailwindCSS v4 bug** + the translate probe PASS (7 mid-flight samples) · e2e:full 86/86 (6.1 m) · the corpus/census/Docker/docs-index/env static gates green post-bump · the session-375 screenshots 8/8 pixel-verified (2104–2111). The corpus batch: backend 3063 → 3082 (+19), web 1231 → 1232 (+1), the badge 4380 → **4400**, moved by `scripts/bump_status_corpus_p182.py`.

**Plan:** `docs/REMEDIATION_PLAN_2026-12-11_P182.md` · **Session log:** `docs/session_375.md` · **ADR:** `docs/ADR-P182-registration-monitor-statutory-basis.md`

## [3.99.14] — 2026-12-11 — P181: The hooks-tier fragility repair (the register's head — the tier passed at 1.29–2.33-point margins with six 0%-covered hooks, the P180 register's own next-dilution head) + the use-accounts trailing-? edge repair

**(a) THE LIVE FIND (F-3, the register's head — confirmed by execution at the pulled HEAD `d5435e1c`):** the hooks tier passed FRAGILE — measured 59.29/53.05/51.33/59.29 (stmts/branch/funcs/lines) against the floors 58/51/49/57, margins of 1.29/2.05/2.33/2.29 points — with six dilution sources at **0%**: use-accounts.ts (59 lines — the invoice form's posting-account picker + the bank-account dialog's GL picker), use-audit-log.ts (65 — the governance console's first reader of audit.event_log), use-fiscal.ts (121 — the fiscal open/close console), use-pdpa.ts (257 — the subject-rights surface: consents, DNC clearance, erasure, subject access, the s26 breach console), use-peppol.ts (76 — the InvoiceNow settings card), use-sessions.ts (48 — the account-security console). Any new hook file or a covered-sibling regression trips the tier's 1.29-point floor margin. **THE DECISION (the P180 contract verbatim):** TIER TESTS, the floors UNCHANGED.

**(b) THE REPAIR (six suites, 42 rows, the file count 144 -> 150):** use-accounts (7 rows — the filters->URLSearchParams building with the undefined-entry filtering + insertion order + the is_bank GL-picker variant, the enabled gate, useRevenueAccounts' composed filter); use-audit-log (5 — the P24 envelope `{results, count, next, previous, field_level_deltas_from}`, the filter set's own insertion order, the enabled gate); use-fiscal (9 — the years/periods reads + the three mutations through the shared `useFiscalMutation` seam with every POST URL pinned + BOTH invalidation keys asserted through the invalidateQueries spy + the onError arms with the `error.message || "Please try again."` fallback); use-pdpa (14 — the marketing-clearance probe with the factory's own `?channel=` suffix, the DNC evidence write, the consent lifecycle with the MARKETING purpose + the withdraw reason payload, the erasure's empty-object body + both invalidations, the subject-access export with the integrity anchor, the breach console's list/log/assess trio with the `{id, ...payload}` destructure pinned); use-peppol (5 — the settings read + the PATCH with both invalidations [peppol-settings + organisation] + the onError fallbacks); use-sessions (2 — the console read + the jti-path revoke).

**(c) THE IN-STEP EDGE REPAIR (the tier test's own find, RED-first):** `useAccounts(orgId, {})` appended a lone trailing `?` (`/api/v1/{org}/accounts/?` — a truthy empty object entered the query-string branch and built `?` + `""`) — harmless server-side but a different cache/URL surface than the no-filter read; the build now yields the BARE list URL when no defined entries exist (the queryKey + every defined-filter URL byte-identical; no production consumer passes an empty filter — the bank-account dialog and both invoice forms pass defined keys or ride useRevenueAccounts).

**(d) THE GATE:** `vitest run --coverage` exits 0 with the floors UNCHANGED — the hooks tier 59.29 -> **72.64** statements / 53.05 -> 61.21 branches / 51.33 -> 70.00 functions; the six dilution sources at ~100% each (use-audit-log 92.31 branches — the tier's own margins now 14.6/10.2/21.0 points); the lib/providers tiers hold their P180 gains; the whole-suite floor holds; the file count 144 -> 150 (the new suites sit under the config's own `**/__tests__/**` exclusion — the numerators moved, the denominator did not).

**(e) THE CORPUS BATCH:** web 1189 -> 1231 (+42), the badge 4338 -> 4380, the z-sandbox expected totals in-step; the sandbox SKILL §8's vitest line; the poster; CLAUDE/PAD/AGENTS twins — all moved by `scripts/bump_status_corpus_p181.py`.

**(f) NO backend change, NO schema change (v1.2.47 HOLDS, the census UNCHANGED at 39/129/34), NO API contract change (the guide stays 3.96.0 with the P181 no-contract-change addendum).** The verification: vitest 1231/1231 (150 files, the coverage run) · the coverage gate exit 0 · pytest 3063/3063 x2 · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff x3 gates · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav 17/17 (verdict #153 POST-change: NO TailwindCSS v4 bug) + the translate probe PASS (7 mid-flight samples) · e2e:full 86/86 (6.0 m) · the corpus/census/Docker/docs-index/env static gates green post-bump · the session-373 screenshots 9/9 pixel-verified (2044-2052). Plan: `docs/REMEDIATION_PLAN_2026-12-11_P181.md`; the session log: `docs/session_373.md`.

## [3.99.13] — 2026-12-11 — P180: The frontend coverage-ratchet standing-red repair (the F-2 register head — the coverage gate was RED: the src/lib + src/providers per-glob floors sat above the measured 138-file surface) + the honest Frontend-row corpus repair

**(a) THE LIVE FIND (F-2, the register's head — confirmed by execution, reproduced at the pulled HEAD):** `vitest run --coverage` failed the src/lib per-glob floor (statements 68.04 < 75, branches 73.86 < 80, functions 50.42 < 57, lines 68.92 < 77) and all four src/providers floors (60/51.92/56/59.4 vs 63/58/63/62) — the thresholds were last re-measured at the P65-era 94-file surface while the suite grew to 138 files; the four dilution sources were real production surfaces with zero or near-zero tests (webauthn.ts 3.3% — the passkey ceremony seam; utils.ts 7.1%; providers/index.tsx 0%; api-client.ts 68.7%; auth-provider.tsx 60.6%). **THE DECISION (the plan's own contract):** TIER TESTS, the floors UNCHANGED — the P65 floor(measured) convention exists for a changed-surface re-measurement, never a dilution lowering; the P68 downward precedent is file-deletion only.

**(b) THE REPAIR (five new suites + the sixth leg, 70 rows):** the webauthn.ts suite (18 rows — the base64url codec round-trip + the pad-normalization branches, both parse directions with the displayName fallback + the empty defaults, the webAuthnAvailable probe's three arms, both serialized ceremonies with the getTransports fallback + the null-credential typed throws); the utils.ts suite (17 rows — cn's conflict resolution + falsy filtering, formatCurrency's number/string/NaN/decimals/negative arms, formatDate's string/Date/invalid/options arms, generateId, debounce's trailing-only call + the rapid-call reset); the api-client endpoints completion (11 rows — the six never-called factory families + the banking transaction tail, every URL pinned against the backend's URL table); the queryClient callbacks suite (11 rows — the retry predicate's 401/403 carve-out + the generic budget, the retryDelay curve with the 30 s cap, the cache posture, the mutations onError split); the providers-index suite (3 rows — the composition root renders children, the auth context defined inside, the Toaster's viewport in the tree); the auth-provider completion (10 rows — login's totp_code branching, the logout teardown both ways, hasPermission's three rows, the useAuth outside-provider throw, switchOrg's unknown-id no-op, refreshOrganisations' org-less recovery, register's org-less honest state).

**(c) THE GATE:** the coverage gate exits 0 with the floors UNCHANGED — src/lib 68.04 -> 90.37 statements / 73.86 -> 93.96 branches / 50.42 -> 80.67 functions / 68.92 -> 90.35 lines; src/providers 60 -> 95.45 / 51.92 -> 75 / 56 -> 96 / 59.4 -> 96.03; the whole-suite floor holds; the web file count 138 -> 144.

**(d) THE CORPUS BATCH:** web 1119 -> 1189 (+70), the badge 4268 -> 4338, the z-sandbox expected totals in-step; the README's Frontend Unit Tests row repaired from the stale P140-era 1000/122-file counts (the AUD-12 doc-drift class — the row the corpus gates never pinned); the coverage-gate row moves the honest warning -> green with the P180 note.

**(e) NO backend change, NO schema change (v1.2.47 HOLDS, the census UNCHANGED at 39/129/34), NO API contract change (the guide stays 3.96.0 with the P180 no-contract-change addendum).** The verification: vitest 1189/1189 x2 (the plain run + the coverage run) · the coverage gate exit 0 · pytest 3063/3063 · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff x3 gates · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav 17/17 (verdict #152: NO TailwindCSS v4 bug) + the translate probe PASS · e2e:full 86/86 · the corpus/census/Docker static gates green post-bump. Plan: `docs/REMEDIATION_PLAN_2026-12-11_P180.md`; the session log: `docs/session_371.md`.

## [3.99.12] — 2026-12-11 — P179: The two 2026-12-11 independent audit reports' remediation (four Highs closed at source: the passkey login bypass AUD-01, the GUC scope leak AUD-02/H-04, the negative-box statutory repair H-01, the breach-alert fail-open H-05) + nine Mediums/Lows + the P161 docs-index family repair (the cycle's live find — the gate was RED at base)

**(a) THE LIVE FIND (the SEVENTH consecutive audit-revalidation find, MEDIUM — confirmed by execution at the base):** the P161 docs-index gate was standing-RED — the owner's new 2026-12-11 audit pair (`Independent_Code_Review_Audit_Report_2026-12-11_1/2.md`) tripped the historical-class census because `FAMILY_PATTERNS` hardcoded the 2026-12-09 date trio while the module's own docstring says "the session/plan/**audit** families are appended per sprint". **THE FIX:** the dated audit-report family generalises (`^Independent_Code_Review_Audit_Report_\d{4}-\d{2}-\d{2}_\d\.md$`), the contradictory historical pattern is removed, and `docs/README.md`'s family section names the convention — the pre-P161 pairs stay in `docs/archive/`.

**(b) AUD-01 (HIGH — the audit's executed R1, the passkey login bypass):** the webauthn_required enforcement depended on what the CLIENT chose to send — `if not totp_code and has_live_credential(...)`: a passkey-only account + the correct password + ANY non-empty junk `totp_code` fell through to `generate_tokens()` (a full JWT pair on the password alone; the passkey factor added no protection at the login endpoint for exactly the population it exists to protect). **THE FIX:** the conjunct is gone — the branch refuses the passkey-only caller with the typed `webauthn_required` whatever the payload carried (4 rows: the R1 repro, the no-tokens half, the sibling-bypass row, the precedence row).

**(c) AUD-02/H-04 (HIGH per report 2 — the audit's executed R2, the session-scoped GUC leak):** `set_login_user_context` passed `set_config('app.current_user_id', %s, FALSE)` on BOTH branches — the value survived the request transaction on the pooled connection (CONN_MAX_AGE 600/60), while every other `set_config` in the codebase uses `TRUE` (the house pattern the helper's own docstring cites). A later request or worker task on the same connection could read the PREVIOUS user's id through the v1.2.47 owner-conjunct RLS policies — the fail-closed doctrine's own exception class. **THE FIX:** both branches move to `TRUE` (3 rows: the R2 leak row, the completed-login half, the source pin).

**(d) H-01 (HIGH — the negative-box statutory repair, the IRAS primary source re-verified this session):** the P146 premise ("IRAS accepts no negative value box on the F5") was WRONG — the official IRAS "Completing GST returns" guidance says "If a credit note or reversal results in a negative amount, enter a minus (-) sign before the figure. However, negative amounts are not allowed in Box 13 (Revenue)". The over-broad gate refused every negative VALUE box, so a valid credit-note-heavy period could not be filed as computed. **THE FIX:** the hard refusal narrows to `NON_NEGATIVE_BOX_FIELDS = {box13_total_revenue}` — the v1.2.47 `chk_box13_nonnegative` DB rung's exact boundary; every other box files negative (the credit-note shape, with the override evidence trail); the P146 module re-pinned in-step (6 new rows + the premise rows).

**(e) H-05 (HIGH — the breach-alert forced-reset failed OPEN):** `_alert_user` ran email → audit → stamp: any earlier exception skipped the stamp while `screen_login`'s catch-all let the login proceed — an SMTP/audit outage left a corpus-hit (presumed compromised) user logging in without the forced reset, forever. **THE FIX:** the stamps land FIRST (the state-before-notifications rule); the email + audit ride the calm doctrine (4 rows: the email-failure stamp, the audit-failure stamp, the next-login refusal, the ordering source pin; the broad-except freeze moves 50 → 52 in-step — the documented class).

**(f) The Mediums/Lows (each RED-first):** AUD-05 the staleness gate reads the computation's own `COALESCE(tax_point_date, document_date)` basis (the payment-allocation tax-point move into the period refuses the filing — the under-declaration hole); AUD-07 the non-ASCII `totp_code` compares as BYTES (the typed `invalid_totp`, never a TypeError 500 — the R3 row); AUD-03's reachable half the NEW-shape 128-bit recovery codes pass a locked device (the designed escape hatch; the 6-digit TOTP space stays guarded); AUD-04 the enrolment remedy points at the LIVE route `POST /api/v1/auth/mfa/` (the 404 `/mfa/enroll/` gone; the three pins re-pinned); AUD-09 the amend seam is the FIFTH step-up seam (the FILED→AMENDED transition rides `require_step_up` with the sid threaded from the view); AUD-10 a provided-but-blank `filing_reference` refuses typed at the service boundary (the None default stays the P176 registered doctrine); M-04 the reminder recipients carry the accepted-membership conjunct; L-01 the p176 fixtures derive from the service clock; M-06 the summary quantizes name their HALF_UP mode (the ambient ROUND_HALF_EVEN no longer floors the exact-half cent); AUD-11 the `create_return_periods` window semantics documented.

**(g) Registered (the plan's forward register):** H-02's statutory redesign (the next cycle's head — the calendar-year retrospective basis + the strict `>` threshold + the capital-asset exclusion + evidenced forecasts; a product ADR first), H-03/AUD-06's Box-13 GL sourcing (the revenue-account flag; the OVR/myTax family), M-01 (the audit-emit criticality decision), M-02+M-03 (the rotation/reseal runbook + the ceremony serialization), M-05 (the reminder outbox), M-07 (the bounded corpus reader), M-08 (the F8 retained-asset schedule), AUD-08 (the deactivate factor requirement), AUD-13 (the compliance-wording product copy), the typing remainder (mypy tests — unchanged).

The API surface: four REAL behavior changes (the passkey login refusal contract, the amend step-up 403, the Box-13-only negative rule, the recovery-under-lock escape hatch — the guide moves 3.95.0 → 3.96.0). Verification: pytest **3063/3063 ×2** (77.5 s each) · vitest **1119/1119** · e2e **86/86** · tsc 0 · eslint 0E · ruff ×3 gates green · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav **17/17 — verdict #150: NO TailwindCSS v4 bug (re-verified PRE- and POST-change)** + translate PROBE PASS · env sweep zero drift · corpus + census + Docker gates green (badge 4227 → **4268**; the schema rung v1.2.47 HOLDS — NO schema change this cycle).

## [3.99.11] — 2026-12-11 — P178: The lint-scripts gate-honesty repair (the cycle's live find — the Makefile's own third ruff target was standing-RED with 49 E501 violations while the verification matrices claimed "ruff 0 all three gates") + the z-sandbox count re-pin (the mirror's expected totals, three sprints behind the manifest — now gated) + the M-08 Box 13 statutory CHECK rung (schema v1.2.47 CONSTRAINT-ONLY) + the F-7 WebAuthn step-up sid gate (the TOTP arm's own contract)

**(a) THE LINT-SCRIPTS GATE-HONESTY REPAIR (the SIXTH consecutive audit-revalidation live find, MEDIUM — confirmed by execution, the repo's own GATE surface):** the Makefile's `lint-scripts` target (the third ruff gate, whose own comment says "a gate nobody runs is a rubber stamp") was standing-RED — 49 E501 violations across 11 repo scripts (the `bump_status_corpus_p*.py` family P154→P177 + `e2e_endpoint_freq_p113.py` + `p173_postfix.py`), 44 already present at the P176 and P177 bases, with P177's own bump script contributing 5 — while the P176/P177 verification matrices claimed "ruff 0 all three gates". The divergence: the sessions' third gate was the repo-root DEFAULT profile (`ruff check scripts/` — ruff's default E4/E7/E9/F rule set EXCLUDES E501, so it passes), not the Makefile's own target (whose closed-class selector includes E501 under the root pyproject's line-length=100). The P160 gate-honesty suite pinned the bare + mechanical invocations but never the scripts gate — the exact honesty gap P160 itself was built to close. **THE FIX:** the missing pin (`tests/security/test_scripts_gate_honesty_p178.py` — the P160 suite's own subprocess shape, running the Makefile's exact selector on `../../scripts`) + the honest repair: the P59 wrap-pair-data noqa convention extended to the nine bump scripts (their long lines ARE the corpus replace-pair strings), the two regex stragglers wrapped via adjacent string-literal concatenation (identical string values — verified by execution), the I001 import-sorts auto-fixed, and the SIM105/B904 residue hand-fixed (`contextlib.suppress` + `raise ... from None`). `make lint-scripts` is green and pinned forever.

**(b) THE Z-SANDBOX COUNT RE-PIN (MEDIUM, verified by reading — the mirror's own honesty):** `docker/run_z_sandbox_tests.sh` pinned the mirror's expected totals at backend 2931 / web 1075 (the P175-era counts, five spots) and `docker/README.md`'s "Expected suite totals" row repeated them (its provenance row even carried the older session_349 "2940 passed") — three sprints behind the manifest (3000/1118/86 at the P178 base). The mirror's own purpose ("the same test results validated independently") requires the expected totals to track `scripts/status_manifest.json` — the mirror runs the SAME suites from the SAME mounted tree. **THE FIX:** the new count-parity gate (`tests/security/test_z_sandbox_count_parity_p178.py` — parses the runner's expect-lines and the README's expected-totals row, compares against the manifest; the provenance row is exempt as the dated historical record of the last live run) + the re-pin to the post-P178 counts (3022/1119/86) + the README's doctrine note (the expected totals track the manifest, never hand-typed). No live mirror re-run this cycle (no Docker daemon in the sandbox — the static gates + the coherence gate + the new parity gate are the verifiable surface; the live re-run stays deferred to a Docker-capable host, recorded honestly).

**(c) THE M-08 DB-CHECK RUNG (audit 1's registered residual leg — schema v1.2.47 CONSTRAINT-ONLY, the census UNCHANGED at 39/129/34):** the schema had NO CHECK pinning the statutory FILED/AMENDED record's Box 13 non-negativity — the P146 service gates (the negative-override entry refusal + the filing-boundary refusal) were the only guards; a future service regression could persist a negative Box 13 onto the FILED record (the statutory record of what was transcribed to myTax — IRAS accepts no negative value in Box 13) with nothing at the schema layer to stop it. **THE RUNG:** `gst.return` gains `chk_box13_nonnegative CHECK (status NOT IN ('FILED','AMENDED') OR box13_total_revenue >= 0)` — the derived-total CHECK family's (chk_box4_total / chk_box8_net / chk_box18_net / chk_box20_total) missing statutory member; the DRAFT/COMPUTED/REVIEWED rows keep the honest negative computed position the filing boundary refuses (the compute path untouched — the P146 doctrine: the refusal is at the statutory boundary only). The idempotence: the P104 DO-block + the duplicate_object handler (PostgreSQL has no ADD CONSTRAINT IF NOT EXISTS). The rung applied live to BOTH DBs (zero negative rows probed first in both); the version-pin family re-pinned in-step (84 tokens, `scripts/p178_repin_version_family.py` with its --check gate); the §13 ladder row + the §16 row + the §7 expected counts moved in-commit. RED: 8 backend rows (the schema-source pins, the live-DB insert refusals for FILED and AMENDED, the zero-boundary pass, the DRAFT compute-path guard, the version family, the census-holds pin).

**(d) THE F-7 WEBAUTHN STEP-UP SID GATE (the registered P175 polish row, executed):** the two step-up FINISH arms disagreed on the sid-less caller — the TOTP arm (`mfa_service.step_up`) refuses with the typed `step_up_sid_missing` BEFORE any code check (the P149/Leg B fail-closed shape), but the WebAuthn arm let the sid-less finish COMPLETE: it consumed the challenge, wrote `mfa_step_up_sid=None` (the P175 clearing semantics), and returned 200 with `step_up_expires_at` — a window the gate can never honor (`require_step_up` demands sid equality; a NULL stamp_sid always refuses). The operator saw success, retried, and hit the SAME 403 with no exit but guessing. **THE FIX (the TOTP arm's own contract):** the `step_up` arm refuses the sid-less caller with the typed `step_up_sid_missing` BEFORE the challenge consumption (no state burned — the ceremony survives the re-login; the login/passwordless arms are unaffected: they mint their own session and never read the sid). The P175 row re-pinned in-step (its discriminating invariant — the sid-less finish never extends a sid-bound lineage — now holds BY REFUSAL, stronger than by clearing; the TTL owns the expiry). RED: 4 backend rows + 1 vitest row (the prompt's inline `step-up-error` surface renders the re-login remedy via `refusalMessage`). **The API surface: a REAL behavior change (the webauthn step-up finish's sid-less arm 200 → the typed 400 `step_up_sid_missing` — the guide moves 3.94.0 → 3.95.0).**

**The audit-revalidation tallies (the mandated review, both 2026-12-09 reports re-validated finding-by-finding at `8f78e8a3`):** report 1 = 25 CLOSED · 3 PARTIAL (M-04 accepted-design, M-06 scope-half, M-08 — **the DB-CHECK leg closed this sprint; the GL-sourcing leg stays registered** [the revenue-account flag — the OVR/myTax product-decision family]) · 1 N-A; report 2 = 16 CLOSED (I-04 re-verified closed at P177) · 1 PARTIAL (H-02 ADR-deferred) · 1 OPEN registered product decision (I-05) · 2 N-A. All P177 legs verified landed (the code + both live DBs at v1.2.46 with the flipped default; the 9 beat rows). The typing remainder re-measured (`mypy tests` → 4045/275, unchanged).

**Verification:** backend **3022/3022 (+22, RED-first)** · vitest **1119/1119 (+1, foreground)** · e2e:full **86/86** · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff: **the Makefile's THREE targets green — `make lint` + `make lint-mechanical` + `make lint-scripts` (the honest third gate, pinned by its own suite)** · mypy ratchet **0/0** · rls_smoke **13/13** · mobile-nav **17/17 — verdict #147/#148: NO TailwindCSS v4 bug** + translate PROBE PASS · env sweep zero drift · corpus + census + Docker gates green (badge 4204 → **4227**; the manifest + the six surfaces + the AGENTS twin moved in-commit; the census UNCHANGED at 39/129/34 — the rung is CONSTRAINT-ONLY). Plan: `docs/REMEDIATION_PLAN_2026-12-11_P178.md` · session log: `docs/session_365.md`.

## [3.99.10] — 2026-12-11 — P177: The reminder-recipient RLS repair (the cycle's live find — the P176 filing-due reminder flow was dead-on-arrival under the app-role deployment: the recipient query ran OUTSIDE the tenant_context window) + the enrolment-prompt five-surface batch (the registered forward item — the typed mfa_enrolment_required refusal gets its persistent panel) + the lister-default footgun rung (F-4, schema v1.2.46 FUNCTION-ONLY — p_active_only defaults FALSE)

**(a) THE REMINDER-RECIPIENT RLS REPAIR (the FIFTH consecutive audit-revalidation live find, HIGH — confirmed by execution):** the P176 filing-due reminder flow's recipient query was RLS-blind under the app-role serving role. `send_filing_due_reminders` queried the milestone returns INSIDE the per-org `tenant_context` window but called `_filing_capable_emails(org_id)` OUTSIDE it — `set_config(..., true)` is transaction-scoped, the GUC reverts when the with-block commits, and the `core.user_organisation` SELECT policy (`org_id = core.current_org_id() OR user_id = core.current_user_id()`) admits ZERO rows under the NULL GUC pair. Under the contained stack's `DB_USER=ledgersg_app`, every org answered "no filing-capable member": the sweep logged the unstaffed-milestone warning and sent NOTHING, every day, forever — **the I-04 flow was dead-on-arrival in the containerized deployment**, the exact P174 RLS-blindness class, in the P176 code's own blast radius (dev/pytest never see it — the superuser connection bypasses RLS, the same blind spot). **The probe (the two-connection shape):** app-role with no GUC → 0 recipients; the same query inside the window → 1 recipient. **THE FIX (the breach-clock sweep's own shape):** both RLS-bound reads ride the SAME tenant window (the recipient read stays lazy — only when a milestone return exists, the short-circuit preserved); the email delivery keeps running outside (the in-memory objects carry everything the template reads). The template's dead `user_name` variable (always "Hello there" — one email goes to MANY recipients; a per-user greeting is structurally impossible) becomes the honest `Hello,`. RED: 4 backend rows (the two-connection blindness+seam pair, the source-order gate rows — the honest discriminating pin under the superuser connection, the P174 dispatch-spy doctrine; the greeting row).

**(b) THE ENROLMENT-PROMPT FIVE-SURFACE BATCH (the registered forward item #5, executed whole):** the typed 403 `mfa_enrolment_required` refusal (an MFA-policy-gated org whose actor has NO device) had no persistent surface on ANY step-up-gated dashboard surface — the login page renders the enrolment-window copy (P157), but the five surfaces rendered nothing: the P175/P176 toast skips and the P176 inline-Alert gate left a vanishing toast as the only feedback (the P176 Alert-gate comment claimed "the prompt... ARE the feedback for those codes" — no enrolment prompt existed on any dashboard surface). **THE FIX:** the shared `EnrolmentRequiredPanel` (the login-page P157 copy class — the enrolment-window story + the manager-rescue remedy, `role="alert"`, a Close affordance, deliberately NO code input: the member has no factor yet, a TOTP field would be a dead end) rendered by the five hosts: the receive-payment form (the first attempt AND the acknowledge retry — the P176 pattern doctrine), the make-payment form (mirrored), the reports client (the file and pay flows — the dialogs yield, the panel renders), the audit-log export, and the members role-change dialog. The five hooks' toast skips gain the enrolment code beside the step-up code (the panel IS the feedback — the P175/P176 duplicate-feedback doctrine, extended). RED: 11 vitest rows (the panel rows for the five surfaces with the enrolment-window + manager-rescue copy assertions, the acknowledge-retry mirror row, the five hook-skip rows).

**(c) THE LISTER-DEFAULT FOOTGUN RUNG (F-4, the registered forward item #1 — schema v1.2.46 FUNCTION-ONLY, the census UNCHANGED at 39/129/34):** `core.list_organisation_ids`' `p_active_only BOOLEAN DEFAULT TRUE` was a trap four cycles of repo history documented — P174 introduced it; P175 discovered the default had silently narrowed three statutory sweeps and restored the explicit FALSE; P176's new service had to remember FALSE all over again. **THE RUNG:** the default flips to FALSE — the all-orgs statutory semantics (a deactivation is an operational state, not a data freeze) is the default and the SAFE failure direction (a forgotten argument over-includes: an extra sweep on a deactivated org; never under-includes: a statutory alert silently not firing — the exact death the P174 cycle found). Active-only becomes the explicit opt-in (the turnover monitor already passes `TRUE, TRUE`; every call site in the tree passes its argument explicitly — the flip changes no call site's behaviour, the inertness pin). The rung applied live to BOTH DBs via the §13 ladder (as the schema-loading SUPERUSER, the §13 role rule); the version-pin family re-pinned in-step (79 tokens, the P174 repin convention); the P174 live-DB pair re-pinned to the new bare-call contract. RED: 5 backend rows (the schema-source pins, the live-DB bare-call default row, the version family, the comment doctrine, the call-site inertness pin).

**The audit-revalidation tallies (the mandated review, both 2026-12-09 reports re-validated finding-by-finding at `4b780237`):** report 1 = 25 CLOSED (H-03's statutory pair landed at P176, re-verified) · 3 PARTIAL (M-04 accepted-design, M-06 scope-half, M-08 residuals — verified open) · 1 N-A; report 2 = 16 CLOSED · **1 re-opened to PARTIAL (I-04 — the P176 closure was honest in dev/pytest but the app-role deployment shape is the P177 live find; Leg A re-closes it)** · 1 PARTIAL (H-02 ADR-deferred) · 1 OPEN registered product decision (I-05) · 2 N-A. The typing remainder re-measured by execution (`mypy tests` → 4045/275, grown with the P176 suites). All P176 legs verified landed.

**Verification:** backend **3000/3000 (+9, RED-first; two consecutive clean runs — 86 s and 85 s)** · vitest **1118/1118 (+11, foreground, two runs)** · e2e:full **86/86 PASSED (6.1 m, the live runner; the daemonized backend with the fresh /tmp/backend.log — the P176 lesson held)** · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff 0 all three gates (the mechanical gate caught the new test file's SIM117 LIVE — fixed in-commit) · mypy ratchet **0/0** · rls_smoke **13/13** (the app-role server on :8001) · mobile-nav **17/17 — verdict #145/#146: NO TailwindCSS v4 bug (re-verified PRE- and POST-change)** + translate PROBE PASS · env sweep zero drift (no new env keys) · corpus + census + Docker gates green (badge 4184 → **4204**; the manifest + the six surfaces + the AGENTS twin moved in-commit; the census UNCHANGED at 39/129/34 — the rung is FUNCTION-ONLY, never table DDL). **The API surface: NO contract change this sprint (the repairs are deployment posture + web feedback surfaces; the guide stays 3.94.0 with the P177 addendum).** Plan: `docs/REMEDIATION_PLAN_2026-12-11_P177.md` · session log: `docs/session_363.md`.

## [3.99.9] — 2026-12-11 — P176: The filing-due reminder flow (audit 2's I-04 CLOSED — the proactive half of the P160 late-flag pair, nobody was ever TOLD) + the beat-row auto-seed (NEW-7 CLOSED — a fresh container volume's DatabaseScheduler otherwise schedules NOTHING) + the 409-acknowledge retry completion (the P175 blast-radius fix — the toast skip removed the acknowledge path's only feedback without adding the prompt handling) + the filing-reference statutory pair (audit 1's H-03 residuals CLOSED — the API boundary requires the myTax acknowledgement)

**(a) THE FILING-DUE REMINDER FLOW (audit 2's I-04, the registered forward item since P174):** a filer had a late FLAG (P160) but nobody was ever TOLD — the master plan's own Celery row read "filing-due reminders (the registered I-04 forward item — no reminder task exists yet)". **THE FLOW (the house task pattern, the ack-SLA/breach-clock/turnover precedents):** `apps/gst/services/filing_reminder_service.py` + the `apps.gst.tasks.send_filing_due_reminders` Celery task + the `gst-filing-reminder-sweep` beat row (daily) + the plain-text email template. Discovery rides `core.list_organisation_ids(FALSE)` (the P174/P175 all-orgs semantics — a deactivated org's statutory filing duty survives its operational state; the NULL-GUC worker's own ORM iteration sees zero orgs under the RLS SELECT policy). The population: unfiled statuses (DRAFT/COMPUTED/REVIEWED — the P11/M-11 visibility contract) whose `days_until_due` hits a MILESTONE day — **D-14 (fortnight warning), D-3 (final warning), D-1-overdue (the first overdue day)** — the STATELESS dedup: a return is emailed at most three times, once per milestone, NO stored stamp (the refusal-to-invent doctrine — IRAS assesses penalties; the reminder only says "due / past due, unfiled"; the honest miss-risk: a beat outage spanning a milestone day misses that day's email, the late flag and the dashboard banner remain the read surface). The recipients: the org's filing-capable members (`UserOrganisation` rows with `role__can_file_gst=True` — the Owner role seeds the flag TRUE; the schema's own privileged-class predicate uses the same flag). RED: 12 rows (the milestone rows, the non-milestone quiet, the FILED/AMENDED exclusion, the deactivated-org pin, the discovery source pin, the no-filer observability row, the milestone-set doctrine pin, the task-delegation + seeder-row + template rows).

**(b) THE BEAT-ROW AUTO-SEED (NEW-7, the registered forward item):** the compose initdb chain (01-schema → 02-test-db → 03-app-role) provisions the `django_celery_beat` tables but never the rows — a fresh volume's beat container runs the DatabaseScheduler on an EMPTY schedule: every beat-dependent repair (the P174 RLS-discovery re-wiring, the P175 scope restoration, the P176 reminder sweep) lands "green" in pytest while a fresh container deployment silently runs NOTHING. **THE FIX (the forward register's own words — "an api-entrypoint hook, not a PG initdb script"):** the compose api command runs the seeder BEFORE runserver and the beat container runs it BEFORE `celery beat` (idempotent — every boot re-verifies the nine rows, repairing any drift), both via the `/repo-scripts` read-only mount (the api service's P154 mount, extended to beat — the P154 compactor exec's own pattern; the script resolves its Django settings via the editable install + the container env). `check_docker_health.py` gains the beat-row probe (a stack whose scheduler has NOTHING to schedule is UNHEALTHY — ≥ 9 enabled rows). RED: 6 static-gate rows + the self-test row (the P141 static-gate class; the compose assertions textual, the seeder idempotence pinned by the P81 suite).

**(c) THE 409-ACKNOWLEDGE RETRY COMPLETION (this cycle's audit-revalidation live find, the P175 blast radius, Medium):** both banking forms have a THIRD retry path the P173/P174/P175 sweeps never covered — `handleAcknowledge` (the typed-409 `FiledPeriodConfirm` acknowledge retry). Its catch was bare; if the step-up window (300 s TTL) expired while the operator read the filed-period disclosure, the acknowledged retry hit the `PaymentService.allocate` gate FIRST (the gate runs before the 409 check) and returned the typed 403 — the hook's `onError` SKIPS the toast (the P175 fix, correct for the first-attempt path) and the handler opened NO prompt: **the confirm dialog simply disappeared with ZERO feedback — P175 made this specific path worse**, the exact "silent dead end" class the sprint claimed to have eliminated. **THE FIX (TDD RED-first, both forms):** `handleAcknowledge`'s catch gains the typed-403 branch (the factor disclosure, the prompt re-opens — the refusal IS the disclosure); `handleStepUpVerified`'s catch gains the typed-409 branch (the window is FRESH after the verify, the gate passes, the crossing check can fire — the confirm surface renders without a wasted second click); the inline `isError` Alert gains the typed-code gate (a typed 403 renders the StepUpPrompt, a typed 409 renders the FiledPeriodConfirm — never a generic failure Alert ALONGSIDE, the duplicate-feedback class the P175 toast skip fixed at the toast level; non-typed failures keep the surface — the honest guard). RED: 8 vitest rows (4 per form).

**(d) THE FILING-REFERENCE STATUTORY PAIR (audit 1's H-03 residuals):** `filing_reference` was OPTIONAL at the API boundary (`required=False, allow_blank=True`) — an operator could file with NO myTax acknowledgement and the FILED record's `iras_confirmation` landed empty; the web dialog's label even said "(optional)" (the product surface actively instructing the evidence is disposable). IRAS e-filing ALWAYS yields an acknowledgement reference — recording it is the statutory evidence the P151 declaration promised (the receipt card's own copy tells the filer to copy it). **THE FIX:** the `GSTReturnFileSerializer` boundary requires it (a 400 naming the field — the typed-error doctrine; the SERVICE signature keeps `str | None` — internal callers and the test corpus construct filings directly, the boundary is the operator-facing contract); the web dialog's label drops "(optional)" and the submit refuses a blank/whitespace reference client-side (never a wasted round trip); the `FilingDeclarationCard` renders an "unconfirmed" chip when a FILED record's `iras_confirmation` is empty (a legacy row or a direct service-construction — the display never claims a fully-filed statutory record the evidence does not support). RED: 4 backend rows (the missing/blank 400s, the compliant 200, the service-seam pin) + 5 vitest rows (the empty/whitespace refusals, the label, the chip pair). The e2e filing specs already send references (`E2E-P108-GATE`, `E2E-P150-PAY`) — no e2e change warranted; the P154 segregation rows re-pinned in-step (the compliant payload shape).

**(e) The audit-log export's generic error surface (F-5, Informational):** `handleExport`'s catch handled only the typed 403 (correctly re-opens the prompt); any other error was silently swallowed — the card now carries the inline failure message (never a silent swallow, cleared at the next attempt; 2 vitest rows). **The audit-revalidation tallies (the mandated review, both 2026-12-09 reports re-validated finding-by-finding at `6e6b90f9`):** report 1 = 24 CLOSED · 4 PARTIAL (H-03 now closed, M-04 accepted-design, M-06 scope-half, M-08 residuals) · 1 N-A; report 2 = 16 CLOSED (I-04 now closed) · 1 PARTIAL (H-02 ADR-deferred) · 1 OPEN registered product decision (I-05) · 2 N-A. All P175 legs verified landed (the full-payload filing retry, the FALSE scope restoration, the sid-less stamp pin, the toast skips).

**Verification:** backend **2991/2991 (+22, RED-first; two consecutive clean runs)** · vitest **1107/1107 (+15, foreground)** · e2e:full **86 nominal** (the live runner at close) · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff 0 all three gates · mypy ratchet **0/0** · rls_smoke **13/13** (the app-role server on :8001) · mobile-nav **17/17 — verdict #143/#144: NO TailwindCSS v4 bug (re-verified PRE- and POST-change)** + translate PROBE PASS · env sweep zero drift · corpus + census + Docker gates green (badge 4147 → **4184**; the manifest + the six surfaces + the AGENTS twin moved in-commit; the census UNCHANGED at 39/129/34 — NO schema rung: the reminder flow adds a Celery task + an email template + a seeder row + compose command lines, not DDL; the live dev DB seeded to the nine rows). **The API surface: a REAL contract change — the file endpoint's `filing_reference` is now REQUIRED (the guide moves 3.93.0 → 3.94.0 with the P176 section).** Plan: `docs/REMEDIATION_PLAN_2026-12-11_P176.md` · session log: `docs/session_361.md`.

## [3.99.8] — 2026-12-10 — P175: The filing step-up seam's web-half completion (the oldest step-up wiring never received the P173 treatment — the verified retry DROPPED filing_reference, the confirmation dialog never YIELDED on the 403, the retry had no re-arm) + the beat-sweep inactive-org scope restoration (the P174 lister's active-only default was an accidental narrowing) + the sid-less step-up stamp lineage pin

**(a) THE FIND (the cycle's audit-1 re-validation, NEW-A, Medium):** the filing step-up wiring — the OLDEST step-up surface (P137), the one that inspired the pattern — never received the P173 pay-flow treatment: (1) the verified retry fired `fileReturn.mutate({ returnId })` while the first attempt sent `{returnId, filing_reference}` — the myTax acknowledgement was silently DROPPED on the MFA path (statutory evidence loss); (2) the 403 branch never closed the confirmation dialog — the Radix overlay sat over the StepUpPrompt's inputs, blocking them (the exact defect class P173 fixed on the pay surface; the vitest row's `pointer-events: none` failure is the live proof); (3) the retry had no typed-403 re-arm — a second refusal was the generic toast's silent dead end; plus zero vitest coverage for the filing prompt. **THE FIX (TDD RED-first, the P173 template carried back):** the pending state captures the FULL payload (`filingStepUpPending: {returnId, filing_reference}`); the 403 branch yields the dialog (`setFilingConfirm(null)`) before opening the prompt; the retry re-fires the captured payload with the re-armed typed-403 branch. RED: 4 vitest rows (the prompt renders AND the dialog yields; the retry carries the FULL payload — filing_reference included; a second 403 re-opens the prompt; cancel dismisses).

**(b) THE SECOND FIND (NEW-D, Low):** the pay and role-grant verified retries also lacked the re-arm (`handlePayStepUpVerified` had no onError; `handleRoleStepUpVerified` was try/finally with no catch — a second 403 was an unhandled rejection). Both gain the P174 banking-forms re-arm (+2 vitest rows). **THE THIRD FIND (NEW-E, Low):** five hooks lacked the typed-403 toast skip the allocate hook got at P174 (receive/make payment, file/pay GST return, change role) — on the FIRST typed 403 the prompt rendered AND the generic failure toast fired alongside (the duplicate-noise class). One line each, the `useAllocatePayment` pattern (+5 vitest rows).

**(c) THE BEAT-SWEEP SCOPE RESTORATION (NEW-B, Low — the P174 repair's own blast radius):** the v1.2.45 lister's `p_active_only` DEFAULT (TRUE) accidentally narrowed three sweeps to ACTIVE orgs — pre-P174 they iterated ALL orgs. A deactivated org's APPROVED documents were never marked OVERDUE, its stale non-final transmission logs never cleaned, its IRAS-ack SLA alerts silenced. **THE FIX:** the three peppol call sites pass `list_organisation_ids(FALSE)` explicitly (the pre-P174 semantics, deliberately restored — a deactivation is an operational state, not a data freeze; the turnover monitor keeps its own active+unregistered filter); the lister's COMMENT gains the scope disclosure (applied live to both DBs); the schema banner's engine label honestly reads "16+" (the floor, both stacks). RED: 5 rows (the three dispatch-spy rows — the honest discriminating pin under the superuser connection; the source pin; the lister FALSE live-DB pair).

**(d) THE SID-LESS STAMP LINEAGE PIN (N-4):** the WebAuthn step-up finish's sid-less arm refreshed `mfa_step_up_at` while LEAVING the old `mfa_step_up_sid` — a previous lineage's window got a TTL extension by a finish that never proved its ownership. The step-up arm now ALWAYS writes the sid (None clears the previous lineage) — a sid-less finish extends nobody's window (+1 backend row, RED-first). **The doctrine residuals:** the seeder module docstring's line-wrapped "DELIVERED-log cleanup" (which EVADED its own substring gate — the assertion is now whitespace-normalised); `require_step_up`'s docstring still claimed the pre-P150 "factor-less passes silently" contract; the p18 cleanup test's first docstring retained the retired unscoped-refusal contract; DEPLOYMENT §13's v1.2.45 step now names the ROLE rule (rungs apply as the SUPERUSER or a BYPASSRLS role — a plain-owner-applied SECURITY DEFINER lister is itself FORCE-RLS-subject, the exact silent death reintroduced through the deployment seam); the scope-list docstrings (auth view, step-up prompt, MfaStepUpRequired) gain the fifth scope gst_payment; the exceptions' default-details comments pin ADR-P172.

**Verification:** backend **2969/2969 (+6, RED-first)** · vitest **1092/1092 (+11, foreground — the §8a background-death lesson held)** · e2e:full **84 passed + 1 documented fail-soft skip + 1 SIGKILL** (the host's global OOM killer — infrastructure, zero assertion failures across 5 runs; the kernel log's `global_oom` entry is the evidence; the P174 record's clean 85 stands as the code-level baseline, and the changed surfaces are fully covered by the unit rows) · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff 0 all three gates · mypy ratchet **0/0** · rls_smoke **13/13** (the app-role server) · mobile-nav **17/17 — verdict #142: NO TailwindCSS v4 bug (re-verified POST-change)** + translate PROBE PASS · env sweep zero drift · corpus + census + Docker gates green (badge 4130 → **4147**; the manifest + the six surfaces + the AGENTS twin moved in-commit; the census UNCHANGED at 39/129/34 — NO schema rung: the lister bodies change a COMMENT and the callers change their arguments, not the DDL). The session_359 screenshot set (1990-1998, 9/9 md5-unique, pixel-verified — `scripts/verify-screenshots-p175.py`). Plan: `docs/REMEDIATION_PLAN_2026-12-10_P175.md` · log: `docs/session_359.md`.

## [3.99.7] — 2026-12-10 — P174: The banking sid-seam twin (the create-with-allocations path — the P173 defect class, found live by this cycle's audit re-validation) + the beat-sweep RLS-discovery repair (six of the eight seeded beat tasks were silently dead under the app-role deployment — schema rung v1.2.45 FUNCTION-ONLY, the census UNCHANGED at 39/129/34)

**(a) THE FIRST FIND (the cycle's audit-1 re-validation, found live, never named by any audit):** the banking create-with-allocations step-up seam was broken for exactly the users it exists to gate — `create_received_with_allocations`/`create_made_with_allocations` called the sid-gated `PaymentService.allocate` with NO `actor_sid` (and no parameter slot to pass one) while the dedicated `PaymentAllocateView` threads `actor_sid=mfa_service.actor_sid(request)`; the P149 gate requires `sid is not None and stamp_sid == sid`, so every MFA-ENABLED actor creating a payment WITH allocations was ALWAYS refused 403 — fail-closed, never a security hole, but the web's ONLY allocation UX (the AllocationSection rides both create forms) sat on the unreachable path. **THE FIX (TDD RED-first, the P173 `pay_return` template mirrored):** both create services gain `actor_sid: str | None = None` and thread it into the internal allocate call; the two views source `mfa_service.actor_sid(request)`; the forms' verified retry gains the re-arm — a SECOND typed 403 (the window expired mid-retry) re-opens the `StepUpPrompt`, never the silent dead end the bare `catch` left (2 vitest rows). RED: 7 rows (the fresh-bound window opens the seam at BOTH twins; the foreign-lineage refusal at the create path — no orphaned payment; the view threading + the view's fail-closed arm; the two source pins). **(b) THE SECOND FIND (the cycle's audit-2 re-validation, the HIGH systemic one):** six of the eight seeded Celery beat tasks were RLS-blind under the documented `DB_USER=ledgersg_app` serving role (the contained stack's own "RLS-proving environment") — every sweep's DISCOVERY query ran outside any `tenant_context`, and every tenant-table SELECT policy is `USING (org_id = core.current_org_id())` with the GUC NULL on a worker (the repo's own P17 doctrine: "a worker querying tenant rows sees NOTHING"): the statutory s26D breach-clock alert, the IRAS-ack SLA alert, the OVERDUE marking, the Peppol status-poll backstop, the M-07 turnover snapshots and the transmission-cleanup row (a guaranteed daily no-op whose seed description inverted the task's own retention doctrine — "DELIVERED-log cleanup") all silently never ran; the pytest suite's own superuser connection was the blind spot. **THE FIX (schema rung v1.2.45, FUNCTION-ONLY — the §19 `purge_expired_pdpa_tokens` precedent):** three SECURITY DEFINER discovery listers — `core.list_organisation_ids(BOOLEAN, BOOLEAN)` (the org lister, the turnover sweep's unregistered filter rides the parameters), `gst.list_inflight_transmission_pairs()` (the TRANSMITTING pairs), `core.list_overdue_breach_org_ids()` (the s26D orgs) — search_path pinned, EXECUTE granted to `ledgersg_app`; the five tasks re-wired onto them (the bodies keep their per-org `tenant_context` batches — the discovery is the only RLS-blind step); the doctrine-contradicting worker comment at `peppol/tasks.py` retired; the cleanup task's unscoped call becomes the all-orgs sweep (the beat row becomes functional; the P18 test re-pinned to the new contract). The honest proof: the P160 two-connection shape — a fresh `ledgersg_app` connection reads ZERO rows on the direct queries (the exact production failure, pinned) while the listers return the seeded rows (the seam, opened) — 10 RED-first rows. The version-pin family re-pinned in-step (76 tokens, `scripts/p174_repin_version_family.py` — the P160 convention; the rung-locator-skip rule added after the p160 suite's own locator was caught by the check). **(c) The pointer residuals:** the ADR-P172 citation (b) corrected (`tests/security/test_webauthn_p139.py` — the 120 s challenge rows' real home); DEPLOYMENT §6b's beat sample refreshed to the 8-row shape + the P174 note; the master plan's "email reminders" line registered forward (I-04); the `MfaEnrolmentRequired` docstring amended to the honest contract (the login gate renders the enrolment branch; the seam flavour's message carries the remedy — the seam-prompt rendering stays registered forward); the `useAllocatePayment` hook's typed-403 skip (the 409's own pattern, carried to the 403 class — 1 vitest row). **Verification:** backend **2963/2963 (+17)** · vitest **1081/1081 (+3)** · e2e:full **86 (85 + 1 documented fail-soft skip)** · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff 0 all three gates · mypy ratchet **0/0** (the core-tasks UUID-row typing caught by the ratchet LIVE) · rls_smoke 13/13 · mobile-nav **17/17 (verdict #140: NO TailwindCSS v4 bug — re-verified POST-change)** + translate PROBE PASS · env sweep zero drift · corpus + census + Docker gates green (badge 4110 → **4130**, the manifest + the six surfaces + the AGENTS twin moved in-commit). The API surface: a behavior REPAIR with NO surface change (the create-with-allocations 403 contract became ACTUALLY deliverable for MFA callers — the guide stays 3.93.0 with the P174 addendum note). Plan: `docs/REMEDIATION_PLAN_2026-12-10_P174.md` · session log: `docs/session_357.md`.

## [3.99.6] — 2026-12-10 — P173: The gst_payment sid-seam repair (the audit re-validation's own live find) + the TTL-ADR completion (audit 2's L-01 residuals) + the invariants typing slice (the P171 Leg B re-run, the family's top-8 files, 536 → 237) — NO schema rung — v1.2.44 HOLDS (the census UNCHANGED at 39/129/34)

**(a) THE FIND (this cycle's audit-1 re-validation, found live, never named by any audit):** the `gst_payment` step-up seam was broken for exactly the users it exists to gate — `pay_return` called `require_step_up(actor_id, scope="gst_payment")` with NO sid while its own template (`file_return`) threads `sid=actor_sid` from the view's verified token; the P149 gate requires `sid is not None and stamp_sid == sid`, so an MFA-ENABLED actor with a fresh, correctly-bound step-up stamp was ALWAYS refused — fail-closed, never a security hole, but the happy path was unreachable by construction (the API guide's P149 addendum promised a window the API could never accept; the web pay surface had no `mfa_step_up_required` branch at all). **THE FIX (TDD RED-first, file_return's own template mirrored):** `pay_return` gains `actor_sid: str | None = None` and threads it into the gate; the view sources `mfa_service.actor_sid(request)`; the web pay flow gains the filing flow's exact typed-403 pattern — the refusal renders the `StepUpPrompt` (factor off `error.details.factor`, the dialog yields so the overlay never sits over the prompt) and the verified retry re-fires the same mutation with the captured payload (the P137 banking-forms doctrine, now on the reports surface). RED: 5 rows (the service-level fresh-bound window opens the seam; the view threads the callers' sid; the foreign-lineage arms pin the fail-closed contract at both levels; the source pins) + 3 web rows (the scope copy renders the prompt; the verified retry re-fires the SAME payload; cancel dismisses). **(b) Audit 2's L-01 CLOSED (the P172 ADR's own residuals, never delivered):** the TTL constants' in-code comments now point at `docs/ADR-P172-TTL-doctrine.md` (the audit's literal ask); the ADR joined `docs/README.md`'s live-contract table AND the census `LIVE_DOCS` set; the ADR's own citation corrected (`tests/core/test_step_up_sid_p149.py`, not `tests/security/…`). **(c) Audit 1's I-01 residuals:** the PAD/AGENTS/README architecture-diagram labels' stale "PostgreSQL 16" → 17 (three surfaces; the CLAUDE docker-context rows correctly describe the compose stack's `postgres:16-alpine` image and stay) + the README prerequisite's pre-P91 floor line. **(d) Leg D — the invariants typing slice (the P171 Leg B re-run):** the family's top-8 files fully typed, triple-gated per file — p109 (67 — the apportionment suite, the tax_rate Decimal|None narrow + the `_columns` generic), p106 (42 — the GL reconciliation, the `_f5` str-dates truth), p148 (38 — the twin alignment, the `re.Match` narrow), p119 (35 — the immutability suite, the psycopg `_raw`/`_journal_entry` honest shapes), p129 (31 — the completeness suite, the `_sr_line_totaling` str-amount truth), tieout (30 — the nested `_doc`/`_line` minters), p111 (28 — the prescribed periods, `list[GSTReturn]` + the IGDS fixture), p108 (28 — the tax point, the banking seam helpers) — **the family 536 → 237 (299 raw), the whole tests/ tree 4333 → 4031**, the family suite **222/222** green throughout; the rebuilt annotator (`scripts/p173_annotate.py` — the P171 tool was lost with its session) + the post-pass (`scripts/p173_postfix.py`). **Verification:** backend **2946/2946 (+6)** · vitest **1078/1078 (+3)** · e2e:full **86 (85 + 1 documented fail-soft skip)** · tsc 0 · eslint 0E · ruff 0 both gates + the scripts profile · mypy ratchet **0/0** · rls_smoke 13/13 · mobile-nav **17/17 (verdict #139: NO TailwindCSS v4 bug — re-verified POST-change)** + translate PROBE PASS · env sweep zero drift · corpus + census + Docker gates green (badge 4101 → **4110**, the manifest + the surfaces moved in-commit). The API surface: the P149 addendum's contract became ACTUALLY DELIVERABLE for MFA-enabled callers (a behavior repair, no new codes — the guide stays 3.93.0 with the P173 addendum note). Plan: `docs/REMEDIATION_PLAN_2026-12-10_P173.md` · session log: `docs/session_355.md`.

## [3.99.5] — 2026-12-10 — P172: The audit-residual closure (audit 1's M-01 the passwordless UV demand + L-02 the ceremony hardening) + the P171-loss validation and recovery slice (the tests-tree Leg A re-run, 65 raw → 0) — NO schema rung — v1.2.44 HOLDS (the census UNCHANGED at 39/129/34)

**(a) The P171 loss, validated:** the lost sprint's commit `1a55241d` was never pushed (the session-352 record); the top-level tests/ tree re-measures the exact pre-P171 **4399 raw / 286 files** — the work is genuinely gone, not silently landed. The recovery slice re-runs the lost sprint's Leg A: `tests/conftest.py` (17 — the P171 lesson applied: the `pytest.mark.integration` rebind block is LIVE runtime code, kept with block-level `type: ignore[attr-defined]`s, never deleted), the middleware pair (20 — fixtures typed, helpers typed), the performance pair (17 — the budget fixtures' honest dict generics + the Viewer-role narrow), `tests/check_docker_health.py` (11 — the docker SDK's no-stubs Any bridge + the FakeContainer shapes) — the slice mypy-0, triple-gated. **(b) Audit 1's M-01 CLOSED (the live Medium the P161 register's mis-sweep conflated with audit 2's M-01 entropy row):** the passwordless passkey ceremony now demands user verification — `user_verification=UserVerificationRequirement.REQUIRED` at `begin_passwordless` (the browser prompts PIN/biometric) + the UV-flag pre-check at the finish (the typed `webauthn_user_verification_missing` 400, the counter pre-check's own precedent) + the library's `require_user_verification` backstop; the login kind (the password is the knowledge factor) and the step-up kind (the authenticated session) keep UV optional — pinned by the conditional's other arms. **(c) Audit 1's L-02 residuals CLOSED:** the library's exception text no longer rides the client message at both finishes (the generic refusal + the server-side `logger.warning(..., exc_info=True)` — the `_emit_audit` module's own lazy-import pattern); the challenge consumption is CONDITIONAL (`consumed_at__isnull=True` + the rowcount witness — a lost race surfaces as the typed `webauthn_challenge_consumed` 400, and the paired credential/counter write rolls back inside the same `transaction.atomic()` — the P159 atomic lint gate caught the first draft's write-before-raise ordering LIVE and the fix is its own recipe). **(d) The doc batch:** DEPLOYMENT §4b (the role-password bootstrap seam — the 22-failure first-run trap this session hit and closed) + the §16 P172 row; the PAD/AGENTS Box 13 row's honest rewording (M-08's residual leg); the TTL doctrine ADR (`docs/ADR-P172-TTL-doctrine.md`, audit 2's L-01); the stale `return_service.py:349` amend comment (the P153 semantics). **Verification:** backend **2940/2940 (+9)** · vitest **1075/1075** · e2e:full **86 (85 + 1 documented fail-soft skip)** · tsc 0 · eslint 0E · ruff 0 both gates · mypy ratchet **0/0** · rls_smoke 13/13 · mobile-nav **17/17 (verdict #138: NO TailwindCSS v4 bug)** + translate PROBE PASS · env sweep zero drift · corpus gates green after the manifest bump (badge 4092 → **4101**). The API surface: ADDITIVE typed-error codes + the options field value (the guide moves 3.92.0 → **3.93.0**). Plan: `docs/REMEDIATION_PLAN_2026-12-10_P172.md` · session log: `docs/session_353.md`.

## [3.99.4] — 2026-12-20 — P170: THE PRODUCT-CODE MYPY-0 MILESTONE (98 raw, 39 files → 0) — the ratchet raw 98→0 re-pinned (THE FULL-TREE ZERO) — the ninth dedicated typing sprint (NO schema rung — v1.2.44 HOLDS, the census UNCHANGED at 39/129/34)

**(a) Leg A — peppol + coa (23):** `xml_mapping_service` (11 — the invoice/org/contact/line model surfaces + the tax_by_code dict generic) · `coa/serializers` (6 — the Account generics + the many=True ReturnList honest `list[dict]` local) · the `TransmissionResult` dataclass's **field-vs-factory name duality** (mypy cannot express a classmethod shadowing its own field; the collision poisoned every downstream resolution — the storecove "bool not callable" family): override **1e** (file-scoped `no-redef`, the 1d precedent) + the two poisoned call sites de-toisoned via the **direct constructor** (same sugar, no shadowing). **(b) Leg B — common + config (21):** the router protocol (django.db.models.Model — the correct stub path), pagination/views/decimal_utils/renderers/audit_context/backend generics and defs, `common/models.ImmutableModel.save` — **the exact django-stubs supertype match** (keyword-only `*`, `bool | tuple[ModelBase, ...]`, ModelBase from django.db.models.base, future-annotations + TYPE_CHECKING), `config/settings/production`'s CSP same-name rebind documented + the checks defs typed (one dead `[misc]` ignore removed). **(c) Leg C — the service tails (17):** aged (the netting map's honest `dict[UUID | None, Decimal]` — the key IS the FK shape), tax_code/journal closure params, `journal_service` — **the P10 CONTRACT LESSON**: the tightening of `user_id` to required was REFUSED by `test_void_user_contract_p10` (user_id=None must raise a CLEAN ValidationError at the caller — the fail-closed gate lives at transition_status's VOID arm, never at create_entry); the honest restoration: the `UUID | None` unions back verbatim + the Any-typed local bridge over the stub-vs-runtime FK gap; `bank_account_service` — **the paynow NULL lesson**: the "" coercion was REFUSED by the live DB probe (the columns ARE nullable — information_schema verified; null is the correct wire value, the P9 test asserts it) — the model's `null=True` declaration added (the model telling its own table's truth; `makemigrations --check`: NO drift) + `Combinable`'s true stub path. `wrap_response` widened honestly: `Callable[..., HttpResponse]` (the audit CSV export IS a plain HttpResponse; DRF Response is its subclass — the supertype is the decorator's real traffic). **(d) Leg D — core (17):** the P167 narrow-helper pattern ×2 (me_view + the pdpa breach views — `AppUser | AnonymousUser` narrowed once per view file), the three placeholder urls files (`list[Any]`), the five model `__str__`/clock defs, `exchange_rate_service`'s org_id boundary coercion, the audit-log export's honest HttpResponse return, organisation_service/breach_screening tails. **THE MILESTONE: the product code (apps/common/config minus tests) is mypy-0 AND the full-tree ratchet re-pins at 0.** **A real regression caught by the family suites**: the direct-constructor change dropped the factory's `status=DELIVERED` default (the storecove check-status test caught PENDING ≠ DELIVERED) — the default kept explicit at the call; the e2e probe's translate gate re-run clean (one transient exit). **Verification:** backend **2931/2931 unchanged** · vitest **1075/1075** · e2e:full **86/86** · tsc/eslint 0 · ruff 0 both gates · rls_smoke 13/13 · translate PASS · env sweep zero drift · mobile-nav **17/17 (verdict #137: NO TailwindCSS v4 bug)** · corpus + census + Docker gates green (badge 4092 UNCHANGED). The API surface is UNCHANGED (the guide stays 3.92.0). Plan: `docs/REMEDIATION_PLAN_2026-12-20_P170.md` · session log: `docs/session_350.md`.

## [3.99.3] — 2026-12-20 — P169: The core/common non-test remainder (66 raw, six files) — the ratchet raw 162→98 (−64, re-pinned) — the eighth dedicated typing sprint (NO schema rung — v1.2.44 HOLDS, the census UNCHANGED at 39/129/34)

**(a) `common/exceptions.py` (12):** the base class's honest `status_code: int` — django's constant pins `Literal[500]` and all NINE subclass overrides (400/403/404/409/429/502) collided; the annotation at the source killed the whole assignment family AND two pre-existing `# type: ignore[assignment]` comments (now honestly DEAD — removed, never left stale); the two module-level defs (`rate_limit_exceeded_view` + `custom_exception_handler`) with the `future-annotations` + TYPE_CHECKING import form; the `details` dict generic. **(b) `common/middleware/tenant_context.py` (8):** the middleware `__init__`'s Callable; `_get_authenticated_user`'s `AppUser` (the P167 narrow-helper's concrete model — the module's runtime `User = get_user_model()` binding stayed for the query); the TWO dynamic request attrs (`org_id`/`org_role`) — the stub's closed HttpRequest vs the middleware's documented attr contract: the honest Any-typed local keeps the ORIGINAL plain assignments; the JWT `user_id` boundary — **a real regression caught and reverted live**: the first `int()` coercion broke the UUID-pk lookup (5 RLS 403s; the base-run control proved it), restored verbatim with the UUID-typed local; the `User` valid-type (the binding is a value, not a type). **(c) `apps/core/models/app_user.py` — `AppUserManager(BaseUserManager["AppUser"])`:** the UN-parameterized manager made EVERY `.objects.get()` return Any (the tenant_context no-any-return's true source) — the generic at the class, zero ripples. **(d) `apps/core/services/breach_log_service.py` (6):** the actor_user AppUser pair, the QuerySet return, the two org_id lookup-boundary coercions (the P168 pattern). **(e) `apps/core/serializers/pdpa.py` (11) — override 1d (NEW):** the pdpa serializer's `source` FIELD name collides with DRF's own `Field.source` member (the stub's `source: Callable | str | None`) — the field name is the product's API-surface vocabulary asserted by tests; a pyproject file-scoped disable (`assignment`, this one file) per the 1c precedent, with the rationale written there. **(f) `apps/core/serializers/auth.py` (13):** the register/login/password validate surfaces (`value: str -> str` — the P168 field-truth doctrine) + the generics. **(g) `apps/core/services/pdpa_service.py` (16):** the report/row dicts (`dict[str, Any]`), `_parse_iso`'s honest `datetime | None`, the erase `_hard_delete`'s honest UNION params (user_id None = the system-actor row; retention_until None = NO floor = the unconditional delete — the unions are the contract, not a hack). **Verification:** backend **2931 unchanged** · vitest **1075/1075** · e2e:full **86/86** · tsc/eslint 0 · ruff 0 both gates · rls_smoke 13/13 · translate PASS · env sweep zero drift · mobile-nav **17/17 (verdict #136: NO TailwindCSS v4 bug)** · corpus + census + Docker gates green (badge 4092 UNCHANGED). The API surface is UNCHANGED (the guide stays 3.92.0). Plan: `docs/REMEDIATION_PLAN_2026-12-20_P169.md` · session log: `docs/session_348.md`.

## [3.99.2] — 2026-12-19 — P168: The invoicing app's mypy-0 closeout (the FOURTH fully-typed app: 15 raw — tests 8 + tasks 5 + contact_service 2) + the banking serializers family (46 raw — 15 generics + 41 defs) — the ratchet raw 216→162 (−54, re-pinned) — the seventh dedicated typing sprint (NO schema rung — v1.2.44 HOLDS, the census UNCHANGED at 39/129/34)

**(a) The invoicing closeout:** `test_peppol_integration.py` — the repo's FIRST fully-typed test directory (6 `-> None` defs + the honest None-narrow on `.first()`'s union: `assert settings is not None` — the branch's contract IS the not-configured case); `tasks.py` — the celery truth extended via the ESTABLISHED override-1b form (the decorator is third-party untyped; invoicing + core's task files join peppol/gst in the pyproject block — the same honest treatment, no per-line ignores), `send_invoice_email_task`'s `self: Task` + `-> Any` (the celery bind + result reality — tenant_context's P163 Any docstring pattern), `_send_invoice_email`'s full honest signature + the EXPLICIT UUID coercion at the task-payload boundary (`UUID(org_id)` — the P167 doctrine: the ORM's silent coercion, made visible); `contact_service.py` — `**kwargs: Any` / `**updates: Any` on the two create/update surfaces. **(b) The banking serializers family (46):** 15 generics from each file's OWN Meta.model (`ModelSerializer[Payment]`, `Serializer[dict[str, Any]]` — the journal precedent, never guessed); `get_paynow_id`'s `obj: BankAccount` + the honest `str()` narrow on the CharField descriptor's Any; the DRF method surfaces' TRUE shapes my batch's str-defaults exposed and the fix made honest: `validate_opening_balance(value: Decimal)` (DecimalField), `validate_gl_account(value: Account)` (PrimaryKeyRelatedField's instance), `validate_transactions(value: list[dict[str, Any]])`, `validate_allocations -> list[...]` (its list return) — the lesson: DRF validate_x's `value` is whatever ITS field delivers, never a default. **The measurement honesty (P167 doctrine held):** only the pinned raw ratchet is claimed. **Verification:** backend **2931 unchanged** (the 400-family selections green before and after) · vitest **1075/1075** · e2e:full **86/86** · tsc/eslint 0 · ruff 0 both gates · rls_smoke 13/13 · translate PASS · env sweep zero drift · mobile-nav **17/17 (verdict #135: NO TailwindCSS v4 bug)** · corpus + census + Docker gates green (badge 4092 UNCHANGED). The API surface is UNCHANGED (the guide stays 3.92.0). Plan: `docs/REMEDIATION_PLAN_2026-12-19_P168.md` · session log: `docs/session_346.md`.

## [3.99.1] — 2026-12-18 — P167: The invoicing/views typing sprint — 32 raw fully typed (raw 251→216, the pinned ratchet; the normalized basis corrected — see the session log) + the gst service's honest LineGstResult TypedDict (3 union-attr gone) + the docker/ mirror's TRIXIE re-base (postgres:17-trixie + node:24-slim — both digests live-verified) — the sixth dedicated typing sprint (NO schema rung — v1.2.44 HOLDS, the census UNCHANGED at 39/129/34)

**(a) The str→UUID signature truth, the invoicing rung:** 36 path params flipped across the file (org_id/contact_id/document_id/line_id/…) — the URL layer binds `<uuid:>` converters ONLY (verified: zero `str:` in apps/invoicing/urls.py), so every `str` annotation was the P166 lie family. The 18 function-local `from uuid import UUID` duplicates swept (the module-level import made each redundant). **(b) The envelope wrap:** `page_envelope(..., serializer.data, ...)` — DRF stubs type `.data` as ReturnDict (they cannot switch on `many=True`), the LIVE runtime returns ReturnList (a list subclass — proven live); the codebase's own journal/banking precedent `list(serializer.data)` lands at both sites. **(c) The gst service's honest return:** `dict[str, Decimal | bool]` — the union existed only to let `is_bcrs_exempt` ride along while the three monetary keys are ALWAYS Decimal; the repo's FIRST TypedDict (`LineGstResult`) gives each key its true type and kills the 3 downstream union-attrs WITHOUT touching the views. **(d) The reassignment lies:** the contact filters' `str | None` locals reassigned to bool, and the document list's parse block — fresh honest locals (`contact_id: UUID | None`, `date_from_parsed: date | None`). **(e) The 5 user-union sites:** one module-level `_authenticated_user` narrow helper (the P165/P166 doctrine, centralized). **(f) The 26-def mechanical pass** (the saved AST method). **The docker/ trixie re-base (the cycle prompt's explicit ask):** the db image → `postgres:17-trixie@sha256:97fb5337...af1a9` (live-verified via the Docker Hub API; the owner-specified layer `0fcd3693...c121` is the same image's amd64 layer); the BACKEND Dockerfile's base → the same 17-trixie image (its stock python3 + the added python3-venv/pip — the honest mirror of setup_leg_venv.sh); the web image → `node:24-slim@sha256:115c0283...d27b8` (the sandbox's OWN Node v24.23.0, live-verified) — the P166 placeholder digest RETIRES. **Verification:** backend **2931 unchanged** (the 662-family first) · vitest 1075/1075 · e2e:full 86/86 · tsc/eslint 0 · ruff 0 both gates · rls_smoke 13/13 · translate PASS · env sweep zero drift · mobile-nav **17/17 (verdict #134: NO TailwindCSS v4 bug)** · corpus + census + Docker gates green (badge 4092 UNCHANGED). The API surface is UNCHANGED (the guide stays 3.92.0). Plan: `docs/REMEDIATION_PLAN_2026-12-18_P167.md` · session log: `docs/session_344.md`.

## [3.99.0] — 2026-12-17 — P166: The core/views-tail typing sprint — pdpa, organisations, members, audit_log + fiscal ALL fully typed (raw 314→251 · normalized 281→262 — the −63 shrink) + the NEW docker/ z-dev-sandbox mirror (a second, fully-contained 4-service compose: PG17 + Redis + the backend venv + the web dev server, code + both schemas baked at build) (NO schema rung — v1.2.44 HOLDS, the census UNCHANGED at 39/129/34)

**The fifth dedicated typing sprint** (the P165 register's headline: the core/views tail). The register's numbers (pdpa 5 · organisations 4) had grown at the newer, narrower basis: the honest scope measured **53 raw** across the five files + the same-family rows in peppol (8) and the audit_read_service chain. **(a) The str→UUID signature LIE — the sprint's live find:** every view method read `def get(self, request, org_id: str)` — but the URL layer binds `<uuid:org_id>` and Django's uuid converter produces a **UUID instance at runtime** (proven live: `resolve()` on the real URLConf). The annotations were lying; the ORM lookup worked only because Django coerces. The honest fix — **the annotation tells the truth**: 24 signature params across fiscal/organisations/peppol/pdpa/members/audit_log flipped `str` → `UUID` (zero casts, zero coercions, zero behavior change; the suite is the proof: the 542-test family selection green before and after). **(b) The audit chain's honest return:** `audit_read_service.list_events` returned `tuple[object, int]` — the `object` made every downstream `for row in rows` an attr-defined error. The honest shape: `tuple[QuerySet[AuditEventLog], int]` + `org_id: UUID`. **(c) members' dead config + 2 arg-types:** the 5 stale `# type: ignore[no-untyped-call]` comments sat on `has_permission` calls that ARE typed (P82 typed the exceptions; the permissions file is mypy-0) — removed in one sweep; the withdraw site got the UUID truth; the unlock site got the P165 narrow doctrine. **(d) pdpa's ValidationError envelope:** the 222 call passed a dict POSITIONALLY where the typed signature reads `message: str | None` — live-rendered both shapes and proved they differ; the honest `details={...}` form (the codebase's own established shape at mfa_service/org_policy/payment_service) now carries the typed 400 envelope contract. **(e) The 34-def mechanical pass** (the saved AST script `scripts/legE_defs_p166.py`): `request: Request`, path params per (a), `-> Response`; the two `get_permissions` overrides carry the DRF stubs' own protocol type. **The P166 lesson (the honest catch, from the P160 gate family):** `_SupportsHasPermission` is STUB-ONLY — importing it at runtime broke 222 tests until it moved under `TYPE_CHECKING` + `from __future__ import annotations` (the annotation-laziness contract); the placement lesson: `__future__` imports must sit at the file head. The bare ruff gate ran IMMEDIATELY after every import edit (the P165 lesson, executed). **The shrink, both bases:** raw **314 → 251** (re-pinned, RATCHET OK) and normalized **281 → 262**. **The NEW docker/ deliverable:** `docker/docker-compose-z-dev-sandbox.yml` — the sandbox MIRROR: 4 services (PG 17 — the sandbox's own major; Redis; the backend venv image with the code COPIED at build + the dev extras so pytest runs inside; the web dev server image) + the same initdb chain (schema → test-db → app-role) + a NEW step 04: the both-databases object-count verification (the P62 doctrine enforced at boot). Statically validated (`yaml` parse + the 4-service/health/initdb contracts asserted; no Docker daemon in the authoring sandbox — stated plainly in docker/README.md). **Verification:** backend **2931 unchanged** (the 542-family first) · vitest 1075/1075 · e2e:full 86/86 · tsc/eslint 0 · ruff 0 both gates · rls_smoke 13/13 · translate PASS · env sweep zero drift · mobile-nav **17/17 (verdict #133: NO TailwindCSS v4 bug)** · corpus + census + Docker gates green (badge 4092 UNCHANGED). The API surface is UNCHANGED (the guide stays 3.92.0). Plan: `docs/REMEDIATION_PLAN_2026-12-17_P166.md` · session log: `docs/session_342.md` · the mirror: `docker/README.md`.

## [3.98.0] — 2026-12-16 — P165: The Auth-Surface Typing Sprint — core/views/auth.py, core/views/_refresh_cookie.py + core/services/auth_service.py ALL Fully Typed (raw 353 → 314 · the §8a-quater normalized 304 → 281 — the −39 shrink) (NO schema rung — v1.2.44 HOLDS, the census UNCHANGED at 39/129/34)

**The fourth dedicated typing sprint** (the P164 plan's forward register headline: the MFA/auth surface's OWN sprint). Three files, three honest families. **(a) The django_ratelimit stub-less family (9 raw):** verified live — the library (4.1.0) ships no py.typed and no stubs — so the established disposition applied: `django_ratelimit.decorators` joined the pyproject section-1 import-untyped list and `apps.core.views.auth` joined section 1b's untyped-decorator list (the celery/config.celery precedent), which retired **18 stale per-line `# type: ignore[untyped-decorator]` comments** in one sweep. **(b) The DRF user-union narrows (6 sites):** django-stubs types `request.user` as `AppUser | AnonymousUser`; every site sits inside an `IsAuthenticated`-gated view, so the codebase's own `_mfa_caller` doctrine applied — the explicit `isinstance(caller, AppUser)` fail-closed refusal (`change_password`, `my_organisations`, `set_default_org` ×2 lookups, `sessions_list`, `session_revoke`, `logout`'s audit caller) — zero behavioral delta (the gate already refuses anonymous), the narrow makes it typed AND defense-in-depth. **(c) The simplejwt annotation gap (3 sites):** verified live in the installed source — `Token.__init__` is annotated `Optional[Token]` but the runtime `decode()` path takes the encoded str (its own documented usage); the honest boundary fix: an explicit commented `cast("Token", raw)` at the three call sites (auth_service 329/585, auth.py `_cookie_jti`), plus the typed local for the Any-typed `["jti"]` claim read. **The chain-source work:** `_refresh_cookie.py`'s seven defs typed (`HttpResponse`/`HttpRequest` — 29/29 cookie suite green before and after) + `auth_service`'s seven service defs (the QuerySet[UserOrganisation] return, the session dicts) + **the AppUser manager typed at ITS source** — `create_user`/`create_superuser` fully annotated, which killed the service's untyped-call chain from the model layer; the live find there: the manager sits ABOVE the `AppUser` class, so the return annotations are string-quoted forward refs (mypy resolves them; runtime never evaluates annotations) — proven live with a real `create_user` + delete round-trip. **The shrink, both bases:** the ratchet's raw 353 → **314** (re-pinned, RATCHET OK) and the §8a-quater normalized 304 → **281**. **Verification:** backend 2931 unchanged (the auth family first: 497/497 — auth/login/logout/session/mfa/lockout/refresh/password/webauthn/ratelimit/register/verify-email) · vitest 1075/1075 · tsc/eslint 0 · ruff 0 both gates · rls_smoke 13/13 (app role) · translate PASS · env sweep zero drift · mobile-nav 17/17 (verdict #131: NO TailwindCSS v4 bug) · the corpus + census + Docker gates green (the manifest + badge 4092 UNCHANGED — the typing sprint adds zero tests by design). The API surface is UNCHANGED (the guide stays 3.92.0). Plan: `docs/REMEDIATION_PLAN_2026-12-16_P165.md` · session log: `docs/session_340.md`.

## [3.97.0] — 2026-12-15 — P164: The Serializers Typing Slice — invoicing, journal, gst + organisation Serializers ALL Fully Typed (raw 440 → 353 · the §8a-quater normalized 327 → 304 — the −87 shrink) (NO schema rung — v1.2.44 HOLDS, the census UNCHANGED at 39/129/34)

**The third dedicated typing sprint** (the P163 plan's forward register row 1). The dominant family was the **generic-Serializer parameters** — 44 raw classes — and the fix was the codebase's OWN convention, verified live at planning time: `djangorestframework-stubs` 3.16.8 sees `Serializer[_IN]` / `ModelSerializer[_MT]` (the single instance-type parameter), and core/serializers/auth.py + organisation.py already carry the parameterized heads. A saved AST script (`scripts/serializer_typeargs_p164.py`) parameterized **44 class heads** exactly (the P162 regex lesson: AST, never regex): invoicing 14 · journal 6 · gst 14 · organisation 10. The per-site tails: `_masked_or_true` typed at ITS def (kills the 5-site chain + the no-any-returns in one move — the P102/M-03 read rule), the DRF `validate(self, attrs/data)` contracts, the **honest money defaults** (journal's `DecimalField(default=0)` → `default=Decimal("0")` — the int was the lie), the tax-point getter's honest `date | None` (the model's date fields, never str), `get_source_document`'s honest `dict | None` (the None path was real), and `ensure_uen_available` + the two `validate_base_currency` sites + the PATCH merge's typed effective-dict. **The live find — the instance-param trap:** `OrganisationSettingsSerializer` got `Serializer[dict[str, Any]]` from the mechanical pass, which made mypy type `self.instance` as a dict — but the view passes an Organisation INSTANCE (`OrganisationSettingsSerializer(org, data=...)`). The honest parameter is `Serializer[Organisation]`: `_IN` is the **instance** type DRF wraps, not the attrs shape. The instance-merged GST-consistency reads (`instance.gst_registered` etc.) then resolved cleanly. **The shrink, both bases:** the ratchet's raw 440 → **353** (re-pinned via the script's own `--update-baseline`, `RATCHET OK`) and the §8a-quater normalized 327 → **304**. A widened probe (including `common/`) read 1260 — noted here so the next sprint doesn't mistake the ratchet's `apps`-only basis for a regression. **Verification:** backend 2931 unchanged (the family suites first: invoicing+contact 566/566, journal+gst+organisation 583/583) · vitest 1075/1075 · tsc/eslint 0 · ruff 0 both gates · rls_smoke 13/13 (app role) · translate PASS · env sweep zero drift · mobile-nav 17/17 (verdict #129: NO TailwindCSS v4 bug) · the corpus gate + census + Docker gates 38/38 (the manifest + badge 4092 UNCHANGED — the typing slice adds zero tests by design). The API surface is UNCHANGED (the guide stays 3.92.0). Plan: `docs/REMEDIATION_PLAN_2026-12-15_P164.md` · session log: `docs/session_338.md`.

## [3.96.0] — 2026-12-14 — P163: The Services-Layer Typing Slice — document_service, transmission_service, payment_service, calculation_service, return_service, dashboard_service + the peppol XML family ALL Fully Typed (raw 534 -> 440; the §8a-quater normalized 412 -> 327 — the -85 shrink) + THE NEW CANONICAL POSTER ALIGNED (docs/ledgersg_poster.html — the owner's P161-stamped file brought to the P162 truth + the 375px overflow fixed) (NO schema rung — v1.2.44 HOLDS, the census UNCHANGED at 39/129/34)

**The second dedicated typing sprint** (the P162 forward register's registered row). The doctrine held: an annotation is a claim about EXISTING code, never a behavior change — the 2931-test suite is the proof, and it caught one violation live (the P120 counter below). The legs: **document_service 13->0** (the union-attr family's honest `latest is None` refusal; the `lines: list | None` signature; the dereg-date narrow; the AppUser params; the queue_task chain typed at ITS source — tenant_context 2->0), **transmission_service 9->0** (the org_uuid boundary coercions; the blank=True contract coercion — the model's error fields are blank=True NOT null=True, so the honest seam is the empty string, never NULL; the honest TransmissionStatus return replacing the function-local import; the `get_adapter_for_org(str(org.id))` call-site fix), **payment_service 12->0** (the poster_id guards — the entry's not-None claim explicit per the P47 comment's own truth; the transient-attr MODEL annotation — `Payment.tax_point_warnings` declared on the model as a class annotation [NO column], the honest fix that RETIRED the type: ignore the first draft staged), **calculation_service 6->0** (the F5 boxes' honest `dict[str, Decimal | int]` alias — the ONE int disclosure counter among Decimals; the tuple narrow), **return_service 5->0** (the walrus-in-isinstance lesson — mypy binds the walrus to the FULL union, so the narrow needs a helper or a rebind; the trail's own names — a loop reusing an outer loop's variable is no-redef), **dashboard_service 5->0** (the date.isoformat() boundary — get_f5_box_amounts takes ISO strings; the eight JSON-envelope signatures typed), and **the peppol XML family** (xml_validation 6->0 via the ValidationResult alias + the three defs; xml_generator 0; the lxml import joins weasyprint in the pyproject stub-less overrides — verified live: no py.typed markers). **The live find (the suite policing its own sprint):** the P120 fallback-disclosure counter — my first payload build stringified it (`'1' == 1` failed); the contract is the INT, preserved in-loop. The gst suite re-ran 279/279. **The poster work** (this cycle's standing ask, executed first): the owner's new canonical `docs/ledgersg_poster.html` was P161-stamped — 8 claim edits brought it to the P162 truth (the plan links, the manifest date, the mypy-ratchet terminal line), the mechanical claims check passed 15/15 vs the manifest, the JS-off render verified (10.7k chars), the copy-button smoke green — and the 375px overflow (513px scroll width) FIXED: the hero CTA stack + the clone row at 620px, the `minmax(0,1fr)` grid-blowout fix (the classic 1fr-resolves-to-auto trap: the ledger table's nowrap min-content blew the single track to 364px inside 335px), the ledger table's own scroll box. Zero overflow at 375px, both viewports captured (1760/1761). **The shrink, both bases:** the ratchet's raw 534 -> **440** (re-pinned via the script's own --update-baseline) and the §8a-quater normalized 412 -> **327** — both reproduce exactly. **Verification:** backend 2931 unchanged · vitest 1075/1075 · tsc/eslint 0 · ruff 0 both gates · rls_smoke 13/13 · translate PASS · env sweep zero drift · mobile-nav 17/17 (verdict #127: NO TailwindCSS v4 bug) · the corpus gate + census + Docker gates (the manifest + badge 4092 UNCHANGED — the typing slice adds zero tests by design). The API surface is UNCHANGED (the guide stays 3.92.0). Plan: `docs/REMEDIATION_PLAN_2026-12-14_P163.md` · session log: `docs/session_335.md`.

## [3.95.0] — 2026-12-14 — P162: The Typing Shrink Sprint — the Five Views Files Fully Typed (banking/gst/coa/journal/reporting: 69 normalized classes -> 0) + core/permissions Typed + the Ratchet Re-Pinned (raw 823 -> 534; the §8a-quater normalized 486 -> 412 — the -74 shrink) (NO schema rung — v1.2.44 HOLDS, the census UNCHANGED at 39/129/34)

**The first dedicated typing sprint** (the P161 forward register's one concrete engineering row). The doctrine held throughout: **an annotation is a claim about EXISTING code, never a behavior change** — the 2931-test suite is the proof, and it caught one violation live (below). The honest techniques, all at the source, never `# type: ignore`: (1) the **AST-driven annotation pass** — 64 untyped `request` defs gained `request: Request` (the members.py convention), replacing a regex approach that broke multi-line signatures twice before being retired; (2) the **org_id/positional-arg UUID coercions** — 26 service-call keywords + 9 positional sites gained `UUID(str(...))`, the file's own established boundary convention; (3) the **parsed-name shape** for every re-binding — a variable re-bound across a type change (`str|None -> bool/UUID/date/int`) is the assignment-error class, so every parsed form gets its own name (`is_active_parsed`, `year_parsed`, `date_to`, `fiscal_period`, `parent_id_parsed`, the Decimal tuple rows); (4) the **honest actor-id helper** — `_authenticated_user_id()` in gst/views: the IsAuthenticated seam's `request.user.id` claim refused loudly when absent (the typed `actor_id_missing` refusal), never a fabricated nil-UUID filer; (5) the **page_envelope list()** convention (many=True `.data` is a ReturnList at runtime but ReturnDict in the stubs); (6) the **sum() Decimal start** (the explicit `Decimal("0")` start is identical arithmetic and honest typing); (7) **core/permissions typed** (the DRF BasePermission subclasses — the `has_permission` untyped-call class in the views was OUR module's own untyped defs, fixed at the source, the `permission_field: str | None` annotation, and the `bool()` narrow on the getattr-typed role flag). **The live find (the suite doing its job):** the gst returns list 500'd — `year_parsed` was bound inside `if year:` then read unconditionally at the call (a NameError when the param is absent — the EXACT class the P161 session documented from P160's own rung-locator). The fix binds every parsed name UNCONDITIONALLY (`year_parsed: int | None = parse_int_param(...) if year else None`); an AST sweep of all touched files verified no sibling of the class remains (three flags were the nested-function over-match, each verified safe by direct read). **The mypy bases, both pinned:** the ratchet's raw basis 823 -> **534** (`scripts/.mypy_baseline` re-pinned via the script's own `--update-baseline` after the fix) and the §8a-quater normalized basis 486 -> **412** (apps-only, sed `:N:`-strip, sort -u) — both reproduce exactly twice. **Verification:** backend 2931 unchanged (the annotations touched zero behavior — the 51-suite gst/perf re-run + the full suite clean) · vitest 1075/1075 · e2e:full 86/86 · tsc/eslint 0 · ruff 0 both gates · rls_smoke 13/13 · translate PASS · env sweep zero drift · mobile-nav 17/17 (verdict #125: NO TailwindCSS v4 bug) · the corpus gate 8/8 (the manifest + badge UNCHANGED — the test corpus did not move). The API surface is UNCHANGED (an annotation never moves an endpoint; the guide stays 3.92.0). Plan: `docs/REMEDIATION_PLAN_2026-12-14_P162.md` · session log: `docs/session_334.md`.

## [3.94.0] — 2026-12-13 — P161: The Small-Finishes Sprint — the TOTP Validity Copy + the Seal Re-Seal Log + the Docs Historical Sweep + the scripts/ Lint Register + the Dead-Exports Timeout (audit 2's L-02 + L-05 + audit 1's I-02 second half + the P61 register's closure + this session's own live find; NO schema rung — v1.2.44 HOLDS, the census UNCHANGED at 39/129/34)

**The register, swept to empty (this sprint's validation):** every item of both 2026-12-09 audits re-validated at source — M-04 (audit 2) was already CLOSED by P153 (`propose_f7_figures` + the routed `f7-proposal/` endpoint + the web dialog — the refusal-to-invent doctrine UNCHANGED), H-02's medium-term checklist by P151 (the transcribe→confirm→receipt dialog), and L-03 (audit 2) by P134 (`common/audit_metrics.py` — the three counters wired at emit, surfaced on `/api/v1/health/`). The honest remainder was the small finishes. **Leg A — L-02 (the TOTP validity copy):** the login MFA step carries the user-facing sentence — "Authenticator codes stay valid for about 90 seconds after they appear; if the current one fails, wait for the next" — the audit's own "codes remain valid ~90 s to reduce support load"; the recovery-code rider names the single-use semantics (the P140 contract's user side); 3 vitest rows driving the typed `mfa_required` refusal the login-mfa-step suite's own way. **Leg B — L-05 (the seal re-seal log):** `mfa_crypto.seal`'s idempotent branch — the audit's "silent double-seal acceptance can mask caller bugs" — emits ONE debug record on the re-seal class (the observable); the return is UNCHANGED (the idempotence is convenient BY DESIGN); the normal path stays quiet; 3 rows. **Leg C — audit 1's I-02, the second half:** P159 archived the ROOT artefacts; the `docs/` tree itself still buried the live contract — **234 historical-class files** (the pre-P100 session summaries, the 2026-11-24→12-08 remediation reports and audit pairs, the validation/status reports, the one-off design/prompt artefacts) `git mv`-ed to `docs/archive/` + **`docs/README.md`** — the live-contract index (one row per CURRENT doc, the per-sprint families by convention, the archive pointer) + the census gate `test_docs_index_p161.py` (a new historical-class file at top level fails the suite with the archive-or-justify remedy); 3 rows. **Leg D — the P61 register closed:** the repo-root `scripts/` tree (never gated — the backend gate's scope is `apps/backend`) — the F401/E401/E702 mechanical classes fixed at the source, the E402 probe-bootstrap class scoped via the NEW repo-root `pyproject.toml` (the `probe_*` per-file-ignores, the documented django.setup convention), and `test_scripts_tree_lint_p161.py` pins the default-profile gate at zero; the backend's strict profile is deliberately NOT forced onto operational probes (S603/S105 are their design, not their defects); 2 rows. **Leg E — the dead-exports timeout (this session's live find):** the P69 whole-corpus AST gate (12.3 s standalone) flaked vitest's 10 s default under the full suite's 16-worker contention (1 failed | 1071 passed at the baseline, clean on re-run) — the 30 s testTimeout allowance documents the gate's own design cost; NOT a skip, NOT a restructure. **The live finds:** the `.ruff_cache` census lesson (the new root pyproject's tool cache becomes a root entry — gitignored + whitelisted in the P159 census), and the `caplog.set_level` order-dependence (a context-manager `at_level` record can vanish when a full-suite neighbor's logging teardown resets the logger's effective level — the whole-test `set_level` is the robust idiom). **The API surface: UNCHANGED** — no endpoint, envelope, or serializer moved (the guide stays 3.92.0). Backend 2923 → 2931 (+8: the re-seal log [3] + the docs census [3] + the scripts gate [2]) · web 1072 → 1075 (+3 the copy rows; the timeout is an annotation, not a test) · e2e unchanged at 86. Plan: `docs/REMEDIATION_PLAN_2026-12-13_P161.md` · session log: `docs/session_332.md`.

## [3.93.0] — 2026-12-12 — P160: The Honest-Gate Repair + the Pre-Auth MFA Read Hardening + the F5 Whole-Dollar Completion + the Filing Late Flag + the Box-Routing Characterization (the P159 lint debt + audit 1's L-03 SELECT residual + audit 1's L-05 residual + audit 2's I-04 + I-05; schema rung v1.2.44 POLICY-ONLY — the census UNCHANGED at 39/129/34)

**Leg A — the honest-gate repair (this sprint's own finding):** the P159 verification line claimed "ruff 0" while the tree carried **15 errors from that sprint's own additions** (7×E501 on the lockout-marker comments + E501/S603/S607 in the four P159 test files) — the session ran the closed-class mechanical selector and reported it as the bare `ruff check .` gate. All cleared (the marker comments re-wrapped verbatim under the 100-col limit; the test-tree per-file-ignores gains S603/S607 — the gate-running tests execute the repo's own gates BY DESIGN; the production subprocess shape still fails); the new suite `test_lint_gate_honesty_p160.py` pins BOTH invocations (the bare gate AND the mechanical selector) so the next verification line cannot overclaim again. **Leg B — audit 1's L-03 (the SELECT residual, the v1.2.44 POLICY-ONLY rung):** the four token-artifact SELECT policies (`totp_device` / `totp_recovery_code` / `webauthn_credential` / `webauthn_challenge`) retire the bare `current_org_id() IS NULL` branch — the owner conjunct `current_user_id() = user_id` is the ONLY admission (the UPDATE/INSERT halves closed at v1.2.36/F-07; the SELECT half was the live residual: the login path runs with BOTH GUCs empty, so the policy admitted EVERY row and the ORM filter was the only guard). The pre-auth seams gain the user-GUC set inside the read's own transaction (the `set_login_user_context` helper, the organisation-creation `set_config` precedent): the login gate's device read, the recovery-code fallback, the passwordless begin, the login begin. The ONE genuinely pre-identification read — the assertion finish's credential-id lookup, where the credential id IS the identity claim — rides the new `core.claim_webauthn_credential(TEXT)` SECURITY DEFINER function (the audit's own registered alternative: reads one row by the unique id, sets the transaction-local user GUC, revoked rows resolve for the caller's own typed refusal). The version-pin family re-pins in-step (65 tokens); the §13 ladder step lands; the P147 write-policy conjuncts untouched (pinned). **Leg C — audit 1's L-05 (the whole-dollar completion):** Boxes 9-12 join `_WHOLE_DOLLAR_BOXES` (IRAS's literal text: only Boxes 6 and 7 carry cents); Box 4's FILING figure is now the SUM of the truncated 1+2+3 (the myTax auto-sum identity — a 999.99+0.99+0.00 component set presents 999, never the truncated own-figure 1000); the cross-box containment **warnings** ride the P135 envelope (15-17 ⊂ Box 1, 9 ⊂ Box 5, 10-12 ⊂ Box 7 — additive disclosure, never a refusal: the IRAS forms permit legitimate edge cases the filer must attest; equality is the satisfied boundary). **Leg D — audit 2's I-04 (the filing late flag):** the derived `filing_late` boolean on BOTH GST serializers — pure instance arithmetic (the live clock against the stored `filing_due_date`, zero extra queries, the `days_until_due` precedent); TRUE exactly when unfiled AND past due; quiet on FILED/AMENDED (IRAS assesses the penalties — the flag only says "past due, unfiled"); the web deadline banner renders the OVERDUE badge in place of the day countdown. **Leg E — audit 2's I-05 (the box-routing characterization):** the fixture-backed walk over every `get_f5_box_amounts` routing branch (SR → 1/13/6; ZR/ES → 2·3/13; TX → 5/7; RS → 14/1/6 + 5/7; the residual pool never claims Box 7; the derived 4/8 identities) + the **OVR absence pin** (the catalogue carries no OVR row — the IRAS Simplified Payback Scheme for Retailers is retired; adding the code is a deliberate product decision, registered forward). **The register reconciled:** M-02 (audit 2) was already CLOSED by P151 (the v1.2.40 structured filing declaration — the JSONB column, the SHA-256 snapshot, the `{box, computed, filed, reason, filer, at}` overrides array); M-05 (audit 2) was already CLOSED by P152 (the shared parity fixture + both-side suites) — the P159 forward register's rows were stale; this sprint verified both at source and retired them. **The live finds:** the naive-quote-parity trap (the P158 description gate's regex pairs quotes across the whole file — a single odd-count apostrophe change in ANY comment desynchronizes it; the P160 policy comments restored the region's parity) and the P158 rung-locator convention (a suite's `s.find("-- v1.2.NN")` locator must keep ITS OWN rung's stable marker, never the newest — the in-step lesson recorded). Backend 2883 → 2923 (+40: the honesty gate [4] + the select-policy suite [9] + the whole-dollar suite [13] + the late flag [7] + the characterization [7]) · web 1070 → 1072 (+2 the banner rows) · e2e unchanged at 86. Plan: `docs/REMEDIATION_PLAN_2026-12-12_P160.md` · session log: `docs/session_330.md`.

## [3.92.0] — 2026-12-11 — P159: The ATOMIC_REQUESTS Typed-Error Commit Rule + the PAD Metric Reconciliation + the Root-Artefact Archive + the Passkey RP Boot Gate + the Reset-Token Concurrency Pin (audit 1's L-10 + I-01 + I-02 + audit 2's L-04 + audit 1's L-09 register row; NO schema change — v1.2.43 HOLDS, the census UNCHANGED at 39/129/34)

**Leg A — L-10 (the ATOMIC_REQUESTS typed-error commit rule):** the rule is now DOCUMENTED and GATED. `ATOMIC_REQUESTS=True` commits the request transaction on every handled `LedgerSGException` (the custom handler returns a normal `Response` — the lockout counters' intentional shape), so a service that writes then raises a typed refusal outside its own `transaction.atomic()` leaves partial state committed behind the 4xx. The rule lands in the PAD's Service Layer Supremacy section (BOTH copies) + DEPLOYMENT §12.7's classification region; the standing regression gate `scripts/atomic_error_lint_p159.py --check` walks every service module (a write at the function's depth-0 preceding a typed raise is a finding; `# atomic-commit-intent:` is the documented escape hatch); the seven lockout sites in `auth_service` carry the marker (the audit's own named intent); the suite proves the gate can fail (the synthetic violation) and that the live tree passes. **Leg B — I-01 (the PAD metric drift, date-stamped):** the PAD's Key Metrics row carried the P145-era **2,753** while its own Test Breakdown carried the P57-era **2,026** — two stale snapshots disagreeing with each other and with the manifest. Both PAD copies (AGENTS.md + Project_Architecture_Document.md) reconcile to the corpus manifest with the date-stamped correction block naming the retired values; the Engine line moves to PostgreSQL 17 (the dev-verified major, README's own badge); the relations row moves to 39 domain objects (38 tables + 1 view, the §4 census); the self-asserted perfect-score security line retires for the verifiable defense-in-depth claim (the p118 claims-registry doctrine). **Leg C — I-02 (the root-artefact archive):** 90 session reports/plans/prior-audit artefacts (`.md`/`.docx`/`.pdf`/`.json`) `git mv`-ed to `docs/archive/` (history-preserving) with the policy README; the root now carries exactly the live contract set (11 `.md` + config + the code dirs), gated by the whitelist census `test_root_artefact_census_p159.py` — a new tracked root artefact fails the suite with the archive-or-gate remedy. **Leg D — audit 2's L-04 (the passkey RP production boot gate, `ledgersg.E099`):** the sixth registered production check — the localhost RP id, the localhost-or-plain-http origin, and the split-brain pair (origin host ≠ RP id) each fail the production boot; a real pair boots clean; dev/test keep the documented defaults (the check never registers there; the audit's own "Documented; production sets its own knobs" posture, now asserted). **Leg E — L-09's register row (the concurrency pin):** the P145 conditional consume gains the concurrent-submission proof — the rowcount asymmetry (the first racer's conditional UPDATE matches 1, the second's identical UPDATE matches 0 — the WHERE clause arbitrates, the race cannot beat it), the loser-never-lands end-to-end pin, and the source comment pin. **The API surface: UNCHANGED** — the guide stays 3.91.0 (no endpoint moved; the E099 gate is deployment-facing). Backend 2847 → 2883 (+36: the rule suite [9] + the PAD-truth suite [9] + the root census [6] + the E099 suite [9] + the concurrency pins [3]) · web UNCHANGED at 1070 · e2e unchanged at 86. Plan: `docs/REMEDIATION_PLAN_2026-12-11_P159.md` · session log: `docs/session_328.md`.

## [3.91.0] — 2026-12-10 — P158: The Prescribed-Period Forward Anchor + the RS-AT Attributable-RC Code + the Buyer-Side Debit-Note Netting (audit 1's L-04 + L-07 + L-08; schema rung v1.2.43 DATA-ONLY + the FUNCTION-BODY refresh — the census UNCHANGED at 39/129/34)

**Leg A — L-04 (the anchor + the stamps, NO schema change):** the QUARTERLY generator anchors **FORWARD uniformly** — the P111 contract ("a period STARTS on the first month m (>= the start month) whose (m - offset) mod 3 == 0") is now THE contract for both branches: the pre-P158 calendar-aligned branch floored BACKWARD (`(m // 3) * 3`: a 10 Feb `start_date` generated a period beginning 1 Jan — BEFORE the request) while the offset branch ceiled forward; now both ceil (a 10 Feb start answers **Apr–Jun**, due 31 Jul; the at-anchor start is identity — the P111 pins hold byte-for-byte; MONTHLY unchanged). The recompute (`generate_f5`'s force path) now **clears the review stamps** on every regression to COMPUTED (`reviewed_at`/`reviewed_by_id` NULL — the stamps die with the status they certify, making the segregation gate's own comment literally true), and `amend_return`'s docstring gains the honest state-naming note (AMENDED is the amendment MARKER; the revised figures ride the F7 flow — `request_f7` accepts FILED or AMENDED). **Leg B — L-07 (the attributable-RC catalogue rung, DATA-ONLY):** the **RS-AT** system row — the IRAS e-Tax Guide "GST: Reverse Charge Tax on Imported Services" §4.1: imported services DIRECTLY attributable to the making of taxable supplies claim their input tax IN FULL. `is_claimable` TRUE + `is_residual_input_tax` FALSE + `is_reverse_charge` TRUE, Boxes 5/7 mapped; **RS itself is UNCHANGED** (the mixed-use fail-closed residual default — the audit's "Verified (conservative)" direction stands); the full 3-band rate history (9% from 2024 · 8% for 2023 · 7% for 2007-2022 — the P131 doctrine; the retrospective attribution resolves on historical documents); the §13 ladder rung is the guarded INSERT (the anti-join idempotence — proven live: the replay INSERT 0 0); the P123 catalogue spec gains the row; the version-pin family re-pins in-step (v1.2.42 → v1.2.43). **Leg C — L-08 (the buyer-side debit-note netting, the IRAS-confirmed domain):** the IRAS "Invoicing Customers" page (updated 2026-11-02, rendered and read): a debit note "is a document that you issue to a supplier from whom credit is due" and "must show the same details required for credit notes" — the BUYER's `PURCHASE_DEBIT_NOTE` records credit due FROM the supplier and nets like a credit note at all four seams: the Python twin's sign CASE, the SQL twin's purchase-side CASE arms (the three aggregations move PDN to the netting arm) + the Box-14 RC block's document-type sign (the pre-existing PCN-RC divergence between the two truths closes in the same arm), the GL posting (`is_credit_note` gains the type — the PDN posts the PCN's exact legs: Dr AP, Cr expense, Cr GST-input), and both subledger surfaces (the aged payables' `PAYABLE_TYPES` drops the PDN; the netting set becomes `("PURCHASE_CREDIT_NOTE", "PURCHASE_DEBIT_NOTE")` — the per-document `related_document_id` pairing, floored at 0, the P47 allocation doctrine; the orphan PDN neither nets nor counts). The SELLER's `SALES_DEBIT_NOTE` keeps the additive direction everywhere (the P11/C-1 sales-side doctrine untouched). The composition: a PDN against an RS-AT purchase nets the fully-claimable input tax back out of Box 7 — no special cases. **The live finds:** the workspace-recycle wipe (the sprint's first execution was lost uncommitted — the sandbox was re-anchored from `5019bd0d` and every finding re-validated at source before the GREEN edits; the persisted helper scripts encoded the SQL-twin flip + the pin re-pin verbatim); the aged-totals shape (the report's `totals.outstanding_total` is the service's own 4dp-string `_fmt` — never a Decimal); the P123 parametrize row (the CATALOGUE_SPEC addition grows the parity suite by one — the corpus math 2812 + 34 + 1); the twin-band Box-5 co-netting (a PCN's RS line nets Box 5 too — `f5_purchase_box 5` — the parity substrate's honest headline is 1000 - 200 - 300 = 500); the p91 §13-ladder gate (the newest rung must be documented in DEPLOYMENT §13 or the gate fails — closed in-step). Backend 2812 → 2847 (+34: the anchor suite [10] + the attributable-RC suite [13] + the debit-note suite [11]) · web 1070 UNCHANGED · e2e unchanged at 86. Plan: `docs/REMEDIATION_PLAN_2026-12-10_P158.md` · session log: `docs/session_326.md`.

## [3.90.0] — 2026-12-09 — P157: The Per-Org MFA Policy + the Reg-34 Org Classification (audit 1's M-12 + the P156 forward register's #2; NO schema rung — the core.organisation_setting key-value table's FIRST API consumers; the census HOLDS at 39/129/34)

**Leg A — the per-org MFA policy (audit 1's M-12, the register's top open item):** the audit's fix text — "Add an org setting `require_mfa_for_roles` enforced at login/refresh and at `can_file_gst` seams" — lands as the organisation policy surface + the four-seam enforcement fan-out. **The surface:** `GET /settings/policies/` (member-readable, the P21 list envelope) + `PUT /settings/policies/{key}/` (CanManageOrg, the per-key validator registry; typed refusals `unknown_policy_key` / `unknown_role` / `duplicate_role` / `invalid_policy_value`); the §11a DB audit trigger lands the evidence row on every write. **The knob:** `require_mfa_for_roles` → `{"roles": [...]}`, validated against the org's role catalogue (the P88 merged set); the save STAMPS the 14-day enrolment window (`app_user.mfa_enrolment_deadline`, the P150 grandfather shape) for every covered factor-less member whose deadline is NULL or past — the re-save rescue; an ACTIVE window is never moved (the never-weaken rule; the org-creation bootstrap stamp is respected — the capture walk's own live find). **The fan-out:** login (the typed 401 `mfa_enrolment_required` AFTER the password verdict — the P136 no-oracle doctrine; within-window passes) + refresh (the same consult on every rotation — a stale session cannot outlive the window) + the sensitive seams (`require_step_up`'s factor-less branch after the P150 privileged gate: the `MfaEnrolmentRequired` 403 with the enforcing orgs + roles + the enrolment remedy in `details`; the P150 precedence keeps its own shape for the privileged class) + the grant seam (granting a listed role to a factor-less member: the typed `mfa_required_for_role` — the P139 hard-gate copy class; the member enrolls FIRST, no deadlock). **The rescue runbook** rides the refusal message + the API guide (the enrolment endpoint is JWT-gated; the manager's re-save is the locked-out member's remedy). **Leg B — the reg-34 classification (the P156 register's #2, DISCLOSURE-ONLY):** the `gst_org_classification` key (`standard` | `regulation_34_business`) rides the same registry; the F5 apportionment workings gain the additive `org_classification` field (the fail-safe reader: a missing/corrupt row reads standard) and the `reg34_caveat` becomes the LIVE notice for the classified org; the computed figures NEVER move (the REVIEWED box-override path stays the remedy — the P156 decision holds). **The web half:** the Settings page's MfaPolicyCard (the roles as toggles seeded from the stored policy, the coverage badge, the save gated on can_manage_org) + the GstClassificationCard (the two-option pick, the reg-34 badge) + the login page's `mfa_enrolment_required` branch (the actionable notice with the rescue remedy, terminal for the form — the password_reset_required copy class) + the F5 apportionment card's live reg-34 note. **The live finds:** the roles-catalogue duplicate-name shape (the P88 merged set lists BOTH the global system seed and the org-scoped row under one name — the invite dropdown keys by role ID and tolerates the pair; the NAME-keyed policy card must dedupe, pinned by its suite); the bootstrap-window interaction (the org-creation grandfather already stamps the creator, so the capture's dogfood precheck pins the never-weaken answer `stamped_enrolment_windows: 0`); the e2e ad-hoc-run credential trap (the mobile-nav trio standalone fails on the P99 per-run pair contract — the 17's honest evidence is the e2e:full 86/86, where a skip would read 69). Backend 2765 → 2812 (+47: the policy fan-out [27] + the surface [15] + the classification disclosure [5]) · web 1057 → 1070 (+13: the two policy cards [9] + the login branch [2] + the apportionment note [2]) · e2e unchanged at 86. Plan: `docs/REMEDIATION_PLAN_2026-12-09_P157.md` · session log: `docs/session_324.md`.

## [3.89.0] — 2026-12-09 — P156: The Partial-Exemption Completion (audit 1's M-09: the reg-33/reg-35 basis + the reg 29(3) declaration + the longer-period adjustment proposal; schema v1.2.42, COLUMN-ONLY + a FUNCTION-ONLY rider — the census UNCHANGED at 39/129/34)

**Leg A — the reg-33/reg-35/incidental basis (M-09 (a)(b)(c)):** the standard method completes against the IRAS e-Tax Guide "GST: Partial Exemption and Input Tax Recovery" (9th ed., the statutory basis fetched and read this sprint — the refusal-to-invent doctrine). `gst.tax_code.is_reg33_exempt` (the seed's ES33/ESN33 split the compute finally consumes) + the return columns `exempt_reg33_supplies` / `exempt_incidental_supplies` / `reg35_test_satisfied`: `get_f5_box_amounts` aggregates the reg-33 exempt value alongside Box 3 (Box 3 keeps EVERY exempt supply); `generate_f5` runs the Regulation 35 Test (para 6.2: the NON-reg-33 exempt value ≤ 5% of the N1-excluded taxable + exempt total — the fn-4 basis) and takes the para 7.1(d) branch — satisfied → the reg-33 value rides the NUMERATOR; failed → the numerator is taxable alone; the operator's reg 29(3) SELF-ASSESSED incidental declaration leaves the DENOMINATOR in both branches (the formula's N2/N3, never the numerator). The declaration endpoint `POST /gst/returns/{id}/incidental-exempt/` (CanFileGST, `{value, reason ≥ 10 chars}`; typed refusals `return_filed_immutable` + `incidental_exceeds_exempt` — the bound is the NON-reg-33 pool per note N2; `value: 0` clears; the reason rides the row's notes and the DB trigger lands the evidence row; the recompute `?force=true` moves the ratio). The SQL twin `gst.compute_f5_return` mirrors the branch (the `p_incidental_exempt` param — the FUNCTION-ONLY rider DROPS the stale 3-arg overload, the CREATE-OR-REPLACE-signature trap) and the parity fixture gains the ES33 + declared-incidental cases. The detail's `apportionment` workings block now discloses the HONEST computed basis (`numerator_used`/`denominator_used` — replacing the never-matched box1+box2/box4 disclosure) + the split + the `provisional: true` label (para 8.2) + the reg-34 caveat (a reg-34 business overrides Box 7 via the REVIEWED path). **Leg B — the longer-period adjustment proposal (M-09 (d)+(e), the P153 F7-proposal template — a PURE READ):** `GET /gst/returns/{id}/lpa-proposal/` on the Apr-Jun quarterly F5 (the first return after the 1 Apr–31 Mar tax year, para 8.4) recomputes the year per para 8.9 over the stored quarterly workings — the annual Reg-35 test, the whole-percent annual rate, the year's recoverable vs the claimed total → the adjustment (`over`/`under`/`none`) with the para 8.10 remedy (adjust in Box 7 of THIS return via the box-override path, the P108 REVIEWED gate) + the De Minimis second determination (paras 8.7-8.8, the four-row verdict — DISCLOSURE ONLY). The test fixture IS the guide's own Appendix-3 worked example ($842.79 over-claim at the 86% annual rate). Typed refusals: `lpa_not_quarterly` / `lpa_not_first_period` / `lpa_no_prior_period`. **The web half:** the F5 apportionment card gains the reg-33 row, the declared-incidental line, the reg-35 verdict chip, the provisional note, and the LPA hint on the first-after-year-end return (quiet at zero — the plain-ES period renders the P109 shape unchanged). **The live finds:** the twin-overload trap (CREATE OR REPLACE with a different signature creates an OVERLOAD — the pre-P156 3-arg body would keep winning old-arity calls; the rung DROPs it and the §13 ladder carries the step); the N2 bound (the incidental deduction's pool is the NON-reg-33 exempt value — regulation 33 supplies are never deductible); the guide's own Appendix-3 numbers as the fixture (the 86.48→86% annual rate + the $842.79 — the statutory example, never an invented one). Backend 2734 → 2765 (+31: Leg A [20] + Leg B [11]) · web 1052 → 1057 (+5 the card suite) · e2e unchanged at 86. Plan: `docs/REMEDIATION_PLAN_2026-12-09_P156.md` · session log: `docs/session_322.md`.

## [3.88.0] — 2026-12-09 — P155: The GST-Registration Turnover Monitor + the Hard-Fail Default + the P87-Accept Gate (audit 2's M-07 + audit 1's L-06 + the register's item 8; NO schema rung — the DDL was already staged)

**Leg A — the turnover monitor (audit 2's M-07, the audit's "highest-value compliance automation for the platform's target segment"):** the `gst.threshold_snapshot` DDL (staged since the P124-P132 audit-coverage rungs — the table, the `UNIQUE(org_id, snapshot_date)`, the S$1M default, the NONE/WATCH/WARNING/CRITICAL vocabulary, its own audit trigger) finally gets its model + service + view pair + task: `compute_turnover` (the rolling 12-month Box 1 + Box 2 taxable turnover via the SAME audited F5 box compute the F7 proposal rides + the prospective 90-day run-rate annualised × 4, disclosed — never an invented projection) with the alert mapping per the DDL's own vocabulary (CRITICAL at retrospective ≥ 100% — the IRAS 30-day clock; WARNING at prospective ≥ 100%; WATCH at either ≥ 80%); `record_snapshot` (the upsert on the UNIQUE; the DB trigger lands the compliance-evidence audit row); the beat sweep `turnover-snapshot-sweep` (the monthly cadence, seeded via the seeder's 8th row — the idempotent upsert makes re-runs safe). The API: `GET /gst/turnover-status/` (any member — a pure read) + `POST /gst/turnover-snapshots/` (CanFileGST). The web: the GST F5 tab's turnover banner for monitored orgs at WATCH+ (the level chip, the pct, the IRAS copy — CRITICAL names the 30-day duty; NONE and registered orgs stay quiet). **Leg B — the hard-fail default (audit 1's L-06, the historical-rate half closed at P131):** `DEFAULT_GST_RATE` RETIRED — a rate-less line with no opt-in `default_rate` is refused with the typed `gst_rate_missing` naming the offending line with the remedy in the message; the preview contract becomes OPT-IN; the serializer's DRF `default=0.09` injector dies with it (the view's literal was dead code behind it); `"rate": 0` stays zero-rated, the code-resolved path unchanged. **The rider — the P87-accept verification gate:** `accept_membership` requires the verified email (the P154 claim gate's exact copy class — the invitation was addressed to an EMAIL; the account must prove control before consuming the membership); the refusal is non-destructive (stays pending); the already-accepted idempotence precedes the gate; the identity check still fires first. The web e2e members journey walks the verify step (the P154 claim-journey precedent). **The live finds:** the xdist per-worker-DB trap (an ad-hoc `-n 2` mints a schema-less `test_ledgersg_dev_gw1` and errors wholesale — `pytest -q` single-process is the documented invocation); the fresh-org tax-catalogue shape (ZR is `is_gst_charged=True` at rate 0 — a zero-rated supply IS a taxable supply at 0%; the Box-2 supply mapping is the contract, never the flag); the ACRA UEN format catch (the capture's first org create was refused — T/S+YY+2 letters+4 digits+letter is the "other entities" format); the mypy line-shift trap (a +4-line edit re-bases every pre-existing error's line number — the normalized-class diff, not the raw diff, is the regression truth); the corpus-bump ordering (the badge URL must be replaced before the plain-form sweep can find it, and the intro's per-suite split rides the same line). Backend 2703 → 2734 (+31: the monitor [15] + the hard-fail [10] + the accept gate [6]) · web 1047 → 1052 (+5 the banner suite) · e2e unchanged at 86 (the members accept journey walks the verification step).

## [3.87.0] — 2026-12-09 — P154: The Verification-Gated Claim + the Reviewer≠Filer Segregation Gate (audit 2's M-03 + audit 1's M-07; NO schema rung)

**Leg A — the email-verification claim gate (M-03):** the P89 email-token claim's identity binding no longer rests on an unverified identifier — `email_invitation_service.claim` refuses an unverified claimer with the typed `email_not_verified` (the verify remedy rides the message; the token+email dual requirement unchanged; the invitation NOT consumed). The second half: the `can_file_gst` role grant to an unverified member is refused with the same typed code (the statutory filing surface only — non-filing grants untouched). The web: the register page's verify-then-claim panel + the retry affordance (the journey: register → verify the emailed link → accept the still-outstanding invitation). **The register ledger's stale entry corrected:** audit 2's M-01 (the 40-bit recovery codes) was CLOSED at P145 — the P152/P153 forward registers carried it stale; this plan's validation ledger re-verified `token_hex(16)` at source. **Leg B — the reviewer≠filer segregation gate (audit 1's M-07):** `file_return` refuses the reviewer filing their own review in a multi-filer org with the typed `reviewer_filer_same` (the review control can no longer be self-approved); the single-filer org exception is explicit and documented; the gate fires only on the REVIEWED path. The web: the filing dialog's typed branch renders the actionable copy and stays open. **The rider — the myTax ADR:** `docs/ADR-P154-myTax-submission-integration.md` (audit 2's H-02 medium-term evaluation) — the IRAS Corppass-gateway submission family verified against the IRAS API Developer Portal; the integration DEFERRED with named reopen conditions. **The live finds:** the compactor's §11e trap (the P119 header-delete guard blocked the stray-entry reset path — the p53 probe's marker journeys were the first class to meet it; the surgical disable extends to both triggers); the react-query stale-cache trap (raw-API fixtures behind a live page need a forced reload before locator waits); the `[m` transport-eating display (the ANSI-escape class — the file was never corrupted). Backend 2685 → 2703 (+18) · web 1039 → 1047 (+8) · e2e unchanged at 86 (the P89 claim journey walks the verification step).

## [3.86.0] — 2026-12-09 — P153: The F7 Assistance View + the Breach-Corpus Gauge (audit 2's M-04 + M-06; NO schema rung)

**Leg A — the F7 assistance view (M-04):** `propose_f7_figures` — the explicitly-labelled DRAFT figures from the subledger: a DRAFT F7's source FILED return sided against the LIVE `get_f5_box_amounts` compute, per box (`filed` / `proposed` / `delta`; the operator-supplied class — Boxes 9-12, 15-17, 19, 21 — carries `null` proposed, never invented), via the new `GET /gst/returns/{id}/f7-proposal/` (a READ; the refusal-to-invent doctrine UNCHANGED). The confirm trail: filing an F7 lands the declaration's additive `f7_proposal` key (the M-02 delta-trail shape — `{source_return, source_filed_at, confirmed: [{box, source_filed, filed_value, delta}], at, by}`). The web: the F7 DRAFT row's "Proposed figures" dialog (the side-by-side with the delta chips + the compute action). **A live find fixed on the way: `POST /gst/returns/{id}/request-f7/` was DOCUMENTED in the API guide but UNROUTED** (the service seam existed, no view/URL — the unrouted-seam class) — the endpoint now exists (CanFileGST-gated). **Leg B — the breach-corpus gauge (M-06):** `corpus_status(purpose)` — `{loaded, corpus_entries}` (the booleans-and-integers-only unauthenticated hygiene) surfaced on BOTH health bodies' additive `breach_corpus` block (the P134 audit_emit precedent) + the boot-time `ledgersg.W097` WARNING system check (the E095/E096 convention's warning class — the boot NEVER fails, the availability doctrine; the off-state is visible at boot and on /api/v1/health/ forever). Backend 2672 → 2685 (+13) · web 1035 → 1039 (+4) · e2e unchanged at 86.

## [3.85.0] — 2026-12-09 — P152: The DNC-Check Evidence + the Preview↔Server Parity Batch (audit 2's H-03 + M-05; schema v1.2.41)

**Leg A — the DNC-check evidence (H-03):** `invoicing."contact".dnc_attestation` (JSONB) — the operator's statutory DNC-registry check made a system record (`{checked_at, source, ticket, checked_by}`); the REGISTRY channels (SMS, PHONE — the DNC Registry covers Singapore telephone numbers; EMAIL is not registry-checkable and keeps the consent + unsubscribe regime) require it FRESHLY (30 days) before the marketing clearance clears — the typed reasons gain `dnc_check_missing` / `dnc_check_stale`; the write path is the can_manage_org-gated `POST /invoicing/contacts/{id}/dnc-check/` with the `DNC_CHECK_RECORDED` audit row (the vocabulary rider on the action CHECK). The web: the data-subject dialog's attestation panel (the fresh/stale/missing chip + the record form). **Leg B — the preview↔server parity batch (M-05):** the shared contract fixture (`docs/parity_fixtures/gst_parity_p152.json` — 11 rows spanning the parity matrix, the expecteds derived from the server's own engine) + TWO suites reading the SAME file (the vitest preview batch + the pytest server batch) — a drift on either side fails its own suite; the constants pinned on both sides (the 9/109 tax fraction, the HALF_UP cent quantum). Backend 2650 → 2672 (+22) · web 1017 → 1035 (+18) · e2e unchanged at 86.

## [3.84.0] — 2026-12-09 — P151: The Structured Filing Declaration + the Filing Checklist UI (schema v1.2.40)

**Leg A** — audit 2's H-02 (the short-term fix) + M-02: `core.gst_return.filing_declaration` (JSONB) — the FILED record's own receipt, written once at the transition: the 21 boxes as filed, the computed snapshot with its SHA-256 (the tamper evidence, recomputable by anyone), the structured overrides array (`{box, computed, filed, reason, filer, at}` — M-02's own query surface), the myTax confirmation, and the amendments array (`amend_return` appends structured entries; the immutability trigger's amendment clause gains the column to its sanctioned set — FUNCTION-BODY rider, the census unchanged at 39/129/34). The pre-rung FILED rows stay NULL (the honest state; their amendments keep the notes-only trail). **Leg B** — the filing checklist UI (the H-02 phase-3): the P145 dialog's three-step checklist (transcribe → confirm → the receipt) + the FilingDeclarationCard on the FILED row's expanded panel (the myTax confirmation, the hash, the counts). Backend 2642 → 2650 (+8) · web 1013 → 1017 (+4) · e2e unchanged at 86.

## [3.83.0] — 2026-12-09 — P150: The Privileged-Seam MFA Enforcement + the Payment UX Panel (schema v1.2.39)

**Leg A** — audit 2's H-01, "the single largest residual authentication risk": the factor-less PRIVILEGED role-holder (the org-creation bootstrap Owner + the pre-P139 memberships) no longer passes the sensitive seams silently — `core.app_user.mfa_enrolment_deadline` (the 14-day grandfather, seeded by the rung for existing factor-less privileged members); the gate's factor-less path checks the privileged class (the seven CONTROL flags); the typed `mfa_enrolment_required` 403 carries the enrolment remedy; the unprivileged creation tier keeps the opt-in contract. **Leg B** — the payment UX panel (the P149 API's web surface): the FILED row's "Record payment" dialog (date/amount/reference — the amount defaults to the return's net GST), the Paid badge, the `usePayGSTReturn` mutation, the list's `paid_at`. Backend 2632 → 2642 (+10) · web 1009 → 1013 (+4) · e2e 85 → 86 (+1).

## [3.82.0] — 2026-12-09 — P149: The Payment Rung + the Sid-Bound Step-Up Window (schema v1.2.38, column-only, census unchanged at 39/129/34)

**Leg A** — the payment rung (audit 1's M-10, the P148 product call's registered completion): `gst.return` gains the settlement columns (`paid_at`/`payment_amount`/`payment_reference`); the service restores at the P148-dropped path under the `file_return` template (the row lock + the FILED/AMENDED gate + the one-shot gate + the positive-amount gate + the step-up seam + the lost-update-safe conditional write); the route family returns; the FILED-immutability trigger learns the payment arm (the second sanctioned post-filing mutation, one-shot at the DB level). **Leg B** — the sid-bound step-up window (audit 1's M-06b): the window is session-lineage-bound (the `sid` claim minted once per login, preserved by the refresh rotation, inherited by every access token); the gate matches the stamp AND the sid; the device-row stamp retired from the gate; a sid-less token fails closed; the four seams (filing, banking payments, the audit export, role grants) thread the sid. Backend 2615 → 2632 (+17).

## [3.81.0] — 2026-12-09 — P148: The SQL-Twin Alignment Rung v1.2.37 + the Pay-Stub Product Call

**F-06** — the SQL twin `gst.compute_f5_return` is aligned with the Python truth on six seams (the legacy fallback in every box sum, the positive status list, the P95 RC deemed-supply into Boxes 1/6, Box 13's mapped-lines join, Box 9 manual-only, the P145 RC-excluded apportionment/De Minimis basis) plus the recompute idempotence (the prior COMPUTED row is replaced; a FILED period still fails closed). A FUNCTION-BODY-ONLY rung — the census UNCHANGED at 39/129/34. **F-13** — the dead pay route dropped (the URL + the view + the serializer + the stub service method): a route that can never succeed is a lie in the API contract; the payment rung returns with a real implementation. Backend 2605 → 2615 (+10); web_unit + e2e unchanged.

## [3.80.0] — 2026-12-09 — P147: the Enrollment/Passkey Re-Auth Quartet + the MFA Write-Policy Rung

The deferred register's top items: **F-02** — all four MFA arming seams (the TOTP enroll + confirm, the WebAuthn register begin + finish) now require the password re-auth via the shared lockout-aware verifier (the deactivate mirror): a stolen access token can no longer read the raw TOTP secret, arm a factor, or plant a permanent passkey that survives a password rotation. The UI collects the password once per flow (the mfa-card + passkey-card re-auth dialogs); the API contract carries the new password field on the four endpoints. **F-07** — the schema rung **v1.2.36** (policy-expression-only, the census UNCHANGED at 39/129/34): the four MFA-table write-policy pairs gain the user-id conjunct, so an org-less user-less context can no longer write any user's MFA rows at the RLS layer. Plus the setup-script consolidation (the env-leg-* generation + the other-home setup_pg.sh removed; the idempotent setup_leg_* set survives). Backend 2587 → 2605 (+18); web_unit + e2e unchanged.

## [3.79.0] — 2026-12-09 — P146: the MFA-state atomicity sweep + the lifecycle session hygiene + the WebAuthn hardening + the negative-box filing gate + the whole-dollar filing surface

The post-P145 follow-up audit (`docs/Independent_Code_Review_Audit_Report_2026-12-09_3.md` — the deferred register validated at source, 11 confirmed / 3 refuted / 9 new) drove five code-only legs: **A** the MFA state machine's five non-atomic seams closed (the F() wrong-code increment, the rowcount-checked recovery-code consume, the conditional anti-replay pin — one TOTP code can no longer verify twice concurrently — the FOR-UPDATE device rows at verify/confirm/step-up); **B** the MFA lifecycle revokes every outstanding refresh token at all four arming/disarming events (the stolen-session eviction, the change_password posture); **C** the WebAuthn triplet (the kind-scoped challenge supersede + the typed cross-ceremony mismatch, the account-state gates re-run at the assertion finish, the three missing rate limits); **D** the typed `negative_box_value` filing refusal (IRAS accepts no negative value box — the carry-forward remedy; the tax boxes stay exempt for the s26 credit shape) + the override entry validation; **E** the whole-dollar filing surface's completion (Box 4 joins the truncation set, the filer-facing panel consumes `filing_amounts`, the 2dp list quantize). Backend 2552 → 2587 (+35); web_unit + e2e unchanged. The policy-expression rung (F-07) is forwarded with its full registration (the plan's own fallback clause).

## [P145] — 2026-12-09 — the filing-gate quartet + the lockout hardening (the two 2026-12-09 audits' High rows — code-only, v1.2.35 holds)

- **Audit 1's H-01:** the RC-EXCLUDED apportionment + De Minimis basis (IRAS Partial Exemption guide N1 — the RC value leaves the ratio's numerator AND denominator; Box 1 unchanged) + the P120 expectation rewrite to the IRAS-correct figures (55% / 247.50).
- **Audit 1's H-02:** the filing-gate triplet — FILEABLE_STATUSES drops DRAFT; the open-period refusal (timezone.localdate()); the stale-computation refusal (documents/journals written after computed_at) + the frontend confirmation dialog (the File button gated to COMPUTED/REVIEWED).
- **Audit 1's H-03 disclosure half:** the dialog discloses the myTax transcription boundary (LedgerSG does not submit to IRAS) + the optional acknowledgement rides filing_reference; the hook's honest copy.
- **Audit 1's H-04:** the WebAuthn counter-0 rule — the spec-correct guard ((counter > 0 or stored > 0) and counter <= stored); synced counter-0 passkeys no longer lock out.
- **Audit 1's M-03:** the shared verify_password_with_lockout at the four bypassing seams + @ratelimit on change_password_view AND webauthn_remove_view + the two new knobs (CHANGE_PASSWORD_RATELIMIT_USER / WEBAUTHN_REMOVE_RATELIMIT_USER).
- **Audit 1's L-01 + audit 2's M-01:** 128-bit recovery codes (token_hex(16)), hmac.compare_digest, the normalized recovery entry, the strict 6-digit RegexFields.
- **Audit 1's L-09:** the conditional reset-token consume (UPDATE ... WHERE used_at IS NULL, rowcount-checked).

## [P144] — 2026-12-09 — The Read-Only-Transaction Doctrine for Safe-Method Requests (audit 1's F-05 deeper half — the register's head; the PDF route's named closure; CODE-ONLY, NO schema change, v1.2.35 holds, the census UNCHANGED at 39/129/34)

The P143 plan's §4 register row 1 — the read-only-transaction
doctrine the audit's deeper half prescribes ("render PDFs in a
read-only view using SET with a short-lived transaction"; P134
closed the executable timeouts half). Backend 2515 → **2522** (+7
the doctrine suite `tests/security/test_read_only_transaction_
doctrine_p144.py`); web 1005 + e2e 85 UNCHANGED:

- **The doctrine** — every safe-method HTTP request (GET / HEAD /
  OPTIONS) now runs inside a `SET TRANSACTION READ ONLY`
  transaction at the `TenantContextMiddleware`'s C-03
  request-spanning seam: the FIRST statement inside each of the
  middleware's FOUR transaction sites (the unauthenticated
  org-scoped branch, the authenticated non-org-scoped branch, the
  no-org-id branch, the main org-scoped branch) marks the
  transaction read-only for safe methods. A GET can never write,
  never take a row lock, and is bounded by the P134 role timeouts
  (`statement_timeout` 30s + `idle_in_transaction_session_timeout`
  60s on `ledgersg_app`); write methods (POST / PUT / PATCH /
  DELETE) keep the read-write shape unchanged.
- **The PDF route** — the audit's named surface, a GET — is the
  doctrine's exhibit A: the read-gather + the template render +
  the WeasyPrint `write_pdf` all execute inside a provably
  read-only, time-bounded transaction (no PDF-route code changes:
  the doctrine closes the class at the middleware seam).
- **The doctrine's suite** (7 tests): the GET/POST read-only pair
  (the transaction's own `current_setting('transaction_read_only')`
  probe read from inside the middleware's get_response — `on` for
  GET, `off` for POST), the GET-shaped write's typed **25006
  read_only_sql_transaction** DB refusal (a `CREATE TEMP TABLE`
  attempt inside a GET request's transaction — the live-probe
  class, reproduced through the middleware), the POST
  write-completes pin (an ORM write inside a POST request
  succeeds — the write path is provably intact), the two
  auxiliary branches (the NULL-RLS unauthenticated GET + the
  non-org-scoped authenticated GET — the doctrine is uniform
  across every transaction the middleware opens), and the static
  four-call-site source gate (the byte-pin pattern — a fifth
  transaction site appearing without the branch, or one of the
  four dropping it, goes RED).
- **The live-probe design ground** (PG-17, probed before the
  design): `SET TRANSACTION READ ONLY` honors first-statement
  placement (a write is refused with "cannot execute CREATE TABLE
  in a read-only transaction"); `SET LOCAL` still lands inside a
  read-only transaction (the RLS GUC pair keeps working); inside
  a SAVEPOINT the read-only attribute scopes to the subtransaction
  only — the pytest shape: the middleware's atomic nests as a
  savepoint inside the TestCase transaction, so the doctrine
  reproduces faithfully under test while the outer test
  transaction stays read-write.
- **The write-shape census** (the doctrine's blast radius,
  validated at HEAD): no GET view in the tree writes — the
  audit-log CSV export is a read by its own doctrine
  (audit_log.py:142), the banking suggest-matches GET, the
  reporting/coa reads, and the PDPA GET trio are all reads; the
  auth namespace is not org-scoped and never opens a middleware
  transaction. The full 2522-test suite is the systematic
  backstop — and ZERO existing tests moved: the census found no
  GET-writing surface.
- **The verification matrix**: pytest **2522 ×2** (the +7 doctrine
  file; zero existing-test movement) · vitest **1005/1005** ·
  e2e:full **85/85 ×2** (the live GET-shaped journeys ride the
  read-only transaction unchanged) · tsc 0 · eslint 0/0 · ruff 0 ·
  mypy **683 = 683 ZERO growth** (the helper's cursor annotation
  fixed at the source) · rls_smoke **13/13 as ledgersg_app** (the
  GET-shaped probe steps ride the read-only transaction) · the
  Docker static gates (the doctrine is code-level — the contained
  backend carries it) · the env sweep zero drift (no new knobs) ·
  the mobile-nav probe (the verdict #106 re-run) · the schema
  v1.2.35 header/census pins UNCHANGED.

Plan: `docs/REMEDIATION_PLAN_2026-12-09_P144.md` · Session:
`docs/session_298.md` · Register forward: audit 1's I-03
cash-discount half (the product decision + the schema rung) · the
H-01 live half (the standing no-daemon/no-credentials constraint)
· the long-term register (the live Docker build proof, the IRAS
API filing).

## [P143] — 2026-12-09 — The Two Registered E2E Journeys (the passkey passwordless e2e journey — the register's head + the forced-reset e2e journey — the P141-registered dedicated-pair + corpus-minted shape; posture-only, NO schema change, v1.2.35 holds, the census UNCHANGED at 39/129/34)

The P142 plan's §4 register rows 1 + 5, both executed: the two e2e
journeys over ALREADY-LIVE surfaces (the P142 passwordless backend +
web legs; the P141 escalation + cure). Backend 2515 UNCHANGED, web
1005 UNCHANGED (the posture-only proof — zero production-code
changes); e2e 83 → **85** (+2):

- **A. The passwordless e2e journey** (`e2e/passwordless.spec.ts` —
  the register's head, the virtual-authenticator shape): the CDP
  virtual authenticator (the passkey.spec.ts options verbatim)
  carries the whole ceremony against the REAL backend verifier —
  the password login, the settings page's passkey add, the logout,
  then **the passwordless ceremony proper**: the login page with
  ONLY the email filled (the password field never touched — the
  possession proof is the only factor), the "Use a passkey
  instead" alternate submit → the email-only begin → the browser's
  assertion against the begin's allow-list → the finish's JWT pair
  → the honored-redirect landing (the P16/FE-M1 doctrine — the
  logout-from-settings journey carries ?redirect=/settings/ and
  the passwordless login honors it exactly as the plain and
  passkey logins do), then the P139 teardown doctrine (the
  password-re-auth'd passkey removal + the plain-login re-verify —
  every later spec's login stays single-factor).
- **B. The forced-reset e2e journey** (the P141 register's named
  shape at last executed — the dedicated pair + the corpus mint +
  the corpus-equipped backend restart): the e2e-full-runner's
  forced-reset legs mint a DEDICATED second per-run pair
  (`e2e-fr-…@ledgersg.sg`) whose email is the breach corpus's
  single sha256 line (`/tmp/ledgersg-e2e-breach-corpus.txt`),
  restart the daemonized backend with `BREACH_EMAIL_CORPUS_FILE`
  pointed at it (the env overrides the .env's empty knob —
  decouple reads os.environ first, verified live), register the
  pair, and RESTORE the plain corpus-off backend at teardown
  (removing the minted corpus file); a host whose backend was not
  started the daemonized-runserver way fails SOFT — no
  forced-reset env exported, the spec skips visibly (the
  green-by-default E2E_API_URL philosophy). The journey
  (`e2e/forced-reset.spec.ts`): the corpus-hit FIRST login
  COMPLETES (the P141 doctrine — the trio fires mid-login) → the
  SECOND login is refused with the typed `password_reset_required`
  (the escalation copy rendered verbatim, never masked as the
  generic wrong-password, the Forgot-password link beside it) →
  the CURE (the always-calm request → the log-channel token → the
  confirm with the new password) → the new-password login
  COMPLETES → the old password refused (the P141 semantics proven
  end-to-end through the real corpus screen, not a mocked refusal).
- **The runner-level detail**: the restart truncates the canonical
  `/tmp/backend.log` before the fresh daemon starts (the §7a OOM
  doctrine now rides the runner itself — every e2e:full run starts
  with a fresh backend log).

Plan: `docs/REMEDIATION_PLAN_2026-12-09_P143.md` · session log:
`docs/session_296.md` · the corpus manifest:
`scripts/status_manifest.json` (2515 / 1005 / 85 / badge **3605**).

## [P142] — 2026-12-09 — The Passkey Passwordless Login (the register's head) + the WebAuthn Login-Path Gate Repair (this session's live find) + the Orchestrator Colour-Constant Byte Pin (the display-mangling trap's closure; the schema rung v1.2.35, constraint-only, the census UNCHANGED at 39/129/34)

The register's head: the email-identified, password-free ceremony —
the email identifies the user, the passkey's possession proof
authenticates, the password is never involved. Plus this session's
own live find (the WebAuthn login-path gate bypass — proven live on
the dev stack) and the display-mangling trap's structural closure.
+29 backend tests, 2486 → **2515**; web 1000 → **1005** (+5 the login
page's passwordless alternate submit); e2e unchanged at **83**:

- **A. The passwordless login** (schema rung **v1.2.35**,
  constraint-only — `core.webauthn_challenge.kind`'s CHECK admits
  `'passwordless'`; the census UNCHANGED at 39 objects / 129
  policies / 34 covered tables): `begin_passwordless(email)` — the
  `login_user` gate family at the begin (the lockout gate first, the
  P141 forced-reset gate after; the no-enumeration synthesized
  options for unknown emails / inactive accounts / passkey-less
  users — the `request_password_reset` always-calm doctrine applied
  at the ceremony boundary); the finish's `"passwordless"` kind
  mints the JWT pair + the LOGIN audit row + the breach-screen
  rider; the endpoint `POST /api/v1/auth/webauthn/passwordless/begin/`
  (the login family's own ratelimit pair — no new knobs); the web
  login page's "Use a passkey instead" alternate submit.
- **B. The WebAuthn login-path gate repair** (this session's live
  find): `begin_login` re-verified the password through
  `authenticate()` DIRECTLY — never `login_user`'s gate family — so
  the P101 lockout and the P141 forced-reset escalation were
  BYPASSABLE through the direct `POST /auth/webauthn/login/begin/`
  path (proven live: the demo account locked for 9 minutes — the
  password login refuses `account_locked` while the direct webauthn
  begin passes the password verdict). The gates now ride
  `begin_login` + `screen_login` now fires at `finish_assertion`'s
  login mint (the calm rider at EVERY login-path session mint —
  the passkey two-factor path previously skipped it entirely).
- **C. The orchestrator colour-constant byte pin** (the
  display-mangling trap's structural closure): the planning walk's
  "P128 colour regression" was itself a DISPLAY artifact — the
  shell transport eats the literal styling sequences, so a displayed
  `RED='\033[0;31m'` reads as the bare-ESC "bug" (the P128 commit
  message's own bug claim was the same artifact — its patch carried
  only the banner hunks because nothing was wrong). The
  transport-safe probe proved the constants ALWAYS styled (the
  working tree, HEAD, the P128 commit, the P128 parent). The p110
  gate's new byte pin asserts the true on-disk bytes so the next
  agent checks the gate instead of investigating a phantom.

Schema: **v1.2.35** (the §P142 rung — constraint-only; the census
39/129/34 UNCHANGED). Plan: `docs/REMEDIATION_PLAN_2026-12-09_P142.md`.

## [P141] — 2026-12-09 — The Breach-Alert Forced-Reset Escalation + the Docker Census-Coherence Repair (the P140 plan's §4 register row 1 — the P138 screening's escalation half; the schema rung v1.2.34, column-only, the census UNCHANGED at 39/129/34)

The register's head — the P138 breach-corpus screening's escalation
half: the security-alert email + the `BREACH_ALERT` audit row + the
`breach_alerted_at` once-stamp existed; the forced password reset on
the next login did NOT. +23 backend tests, 2463 → **2486**; web 997 →
**1000** (+3 the login page's forced-reset branch); e2e unchanged at
**83**:

- **A. The escalation** (schema rung **v1.2.34**, column-only —
  `core.app_user.password_reset_required_at`): the alert trio now
  writes BOTH stamps — the once-stamp (the dedup, unchanged) + the
  forced-reset demand. `login_user` gains the typed gate: a flagged
  user with the CORRECT password is refused with
  **`password_reset_required`** (the calm copy routing to the
  forgot-password flow) — AFTER the password verdict (never an
  oracle; a wrong password still answers `invalid_credentials`; the
  lockout counter untouched — the password was right), BEFORE the
  `mfa_required`/`webauthn_required` gates (the password itself is
  the suspect credential — the session must never mint), and BEFORE
  the calm breach screen (a fresh-hit user's FIRST login completes —
  the trio fires mid-login and sets the flag — the NEXT login is
  refused: the register's own semantics). The clears: BOTH
  password-change paths (`confirm_password_reset` — the
  mailbox-proven path; `change_password` — the old-password-proven
  settings path); the operator unlock NEVER clears it (the
  orthogonality pin — `unlock_member_account` clears the lockout
  only; an operator must never silently dismiss a breach-alert
  escalation).
- **B. The web half**: the login page's `password_reset_required`
  branch renders the escalation copy — calm, actionable, pointing at
  the forgot-password link the page already carries; never masked as
  the generic wrong-password (the `account_locked` precedent).
- **C. The Docker census-coherence repair** (this session's own live
  find — a REAL container-path blocker): the contained stack's
  fail-closed census cluster sat TWO RUNGS STALE —
  `docker-initdb/02-test-db.sh`'s `EXPECTED` pair +
  `tests/check_docker_health.py`'s constants + the three static pins
  at p98/p104/p106, all at **37/123** while the p110 gate's own live
  `ON_ERROR_STOP` load had moved to **39/129** at P139 (the two
  clusters share no gate — exactly how the drift survived four green
  sprints). The consequence, proven statically: a fresh container
  first-boot of the current schema would **ABORT** in
  `verify_or_die` and the db container would crash-loop on a
  CORRECTLY-loaded database; a stack booted past that would read
  false-unhealthy from the orchestrator's `health` subcommand.
  Repaired (37/123 → 39/129, the self-test fakes in step) + the NEW
  **cross-cluster coherence gate**
  (`tests/security/test_docker_backend_stack_p141.py`): the
  health-check pair + the initdb pair must equal the p110 live-load
  census pair — the two-clusters drift class structurally closed.

Schema: **v1.2.34** (the §P141 rung — column-only; the census 39
objects / 129 policies / 34 covered tables UNCHANGED). Gates:
`tests/security/test_forced_reset_p141.py` (17) +
`tests/security/test_docker_backend_stack_p141.py` (6). Plan:
`docs/REMEDIATION_PLAN_2026-12-09_P141.md`.

## [P140] — 2026-12-09 — The MFA Posture Completion (the P139 plan's register rows 1 + 2 — the MFA e2e journey + the P136 MFA-trio ratelimit retrofit + the recovery-code login enablement; posture-only, NO schema change, v1.2.33 holds)

The P139 plan's register rows 1 + 2 — the posture rows that follow
the audit fix list's closure (H-02's three legs landed P136–P139):
+9 backend tests, 2454 → **2463**; web 987 → **997** (+10: the
e2e-totp helper suite — the RFC-6238 vectors pinned to pyotp's own
arithmetic — + the login recovery-code fallback enablement); e2e 82
→ **83** (the mfa spec's TOTP second-factor walk):

- **A. The P136 MFA-trio ratelimit retrofit** (the register's row
  2 — posture parity, the step-up view's own docstring's registered
  row): the four settings knobs
  (`MFA_ENROLL_RATELIMIT_IP`/`_USER` + `MFA_CONFIRM_RATELIMIT_USER`
  + `MFA_DEACTIVATE_RATELIMIT_USER`) + the four dotted-path callables
  + the three view decorators; the enroll pair **method-scoped to
  POST** (django-ratelimit's own `method` parameter — the shared
  GET+POST view's status read stays unlimited, every authenticated
  GET in the tree is unlimited, the P139 webauthn-list precedent).
  The retrofit's REAL gap: the deactivate's password re-auth calls
  `authenticate()` directly, **bypassing the P101 account-lockout
  gate entirely** — the per-user knob is that surface's own gate;
  the doctrine pin drives a wrong-password deactivate through the
  service seam and reads the account-lockout state unchanged (the
  login-path contrast pin in the same suite).
- **B. The recovery-code login enablement** (the planning walk's
  own find): the login `totp_code` input's `maxLength=6` +
  `pattern="[0-9]{6}"` physically blocked the backend's 10-char
  single-use recovery code — a user who lost the authenticator could
  not sign in through the web app even though the backend supported
  the fallback. The input now takes both (the 6-digit code or the
  recovery code, the copy updated), pinned by its own vitest case.
- **C. The MFA e2e journey** (the register's row 1 — the passkey
  spec's TOTP sibling, the FIRST factor never had one): the mfa spec
  walks the real lifecycle end-to-end — the enroll (the secret read
  from the UI, the code computed by `e2e/totp.ts` — the RFC-6238
  arithmetic on Node's own crypto, no new dependency, its vitest
  suite pinned to pyotp's own arithmetic, the backend verifier's own
  library) → the recovery-code reveal (8 single-use codes, the
  FIRST stashed) → the logout → the typed `mfa_required` → THE
  RECOVERY-CODE FALLBACK LOGIN (the stashed code delivered through
  the code field — the backend consumes the single-use row) → the
  anti-replay-safe NEXT-step totp login (the P136 suite's own
  deterministic trick — no clock-wait) → the password-re-auth'd
  disable teardown → the plain single-factor login re-verified (the
  substrate doctrine: the per-run pair ends MFA-free).

The gate matrix: backend **2463** ×2 · vitest **997/997** ·
e2e:full **83/83** · tsc 0 · eslint 0/0 · ruff 0 · mypy **683≤823
ZERO growth** · the corpus gate (the manifest bumped first: 2463 /
997 / 83 / badge 3543) · mobile-nav **17/17 (the verdict #102: NO
TailwindCSS v4 bug)** · the env sweep zero drift by construction
(the four knobs are settings literals, not config() reads); the
plan: `docs/REMEDIATION_PLAN_2026-12-09_P140.md`.

## [P139] — 2026-12-08 — The WebAuthn/Passkey Surface (audit 2's H-02's third leg — the browser-credential core + the assertion login/step-up factors + the privileged-role enforcement + the passkey e2e posture)

The audit fix list's LAST auth leg ("WebAuthn for approvers/admins")
— the browser-credential second factor beside the P136 TOTP and the
P137/P138 step-up window; +56 backend tests, 2398 → **2454**; web
973 → **987** (+14: the passkey card + the login passkey step + the
StepUpPrompt webauthn mode); e2e 81 → **82** (the passkey spec's
CDP virtual-authenticator journey); the ONE schema rung **v1.2.33**
— two tables + one column + two vocabulary words (the domain census
37 → **39** objects / 123 → **129** policies / 32 → **34** covered
tables):

- **A. The WebAuthn core** — the rung v1.2.33
  (`core.webauthn_credential` [the COSE public key — PUBLIC by
  design, never sealed; the sign_count monotonic counter — the
  clone-detection doctrine; the revoke residue] +
  `core.webauthn_challenge` [the Fernet-SEALED server challenge —
  single-use, 120s TTL, the registration/login/step_up kinds] +
  `core.app_user.mfa_step_up_at` [the user-level step-up stamp,
  written by BOTH factor paths] + the `MFA_PASSKEY_ADDED` /
  `MFA_PASSKEY_REMOVED` vocabulary words) + the `webauthn_service`
  (the register pair + the login/assertion pairs + the
  password-re-auth'd removal — the maintained `webauthn==3.0.1`
  verifier, no hand-rolled CBOR) + the seven `/auth/webauthn/`
  endpoints + the login factor (the typed `webauthn_required` 401 —
  AFTER the password verdict, never an oracle; a confirmed TOTP
  device WINS the precedence) + the step-up window via the passkey
  (the refusal's `details.factor` carries the factor — the prompt
  branches on it).
- **B. The privileged-role enforcement** — the seven control flags
  (manage-org / manage-users / approve / void / file / banking /
  export) form the privileged class; `change_member_role` refuses the
  typed `privileged_mfa_required` when the TARGET member holds no
  confirmed second factor (TOTP or passkey); the invitation bootstrap
  deliberately grandfathered.
- **C. The web half** — the settings Security-keys-&-passkeys card
  (the list + the add ceremony + the password-re-auth'd removal) +
  the login page's passkey step + the StepUpPrompt's webauthn mode +
  the api-client's webauthn endpoint family.
- **D. The e2e posture** — the CDP virtual-authenticator journey
  (register → logout → the typed `webauthn_required` → the assertion
  ceremony → the settings page) + the teardown doctrine (the
  credential removal restores the single-factor substrate for the
  later specs).
- **The gates** — `tests/security/test_webauthn_p139.py` (41) +
  `tests/security/test_privileged_role_enforcement_p139.py` (15) +
  the web trio + `e2e/passkey.spec.ts`; the plan:
  `docs/REMEDIATION_PLAN_2026-12-08_P139.md`.

## [P137/P138] — 2026-12-08 — The Per-Operation MFA Step-Up + the Breach-Corpus Screening (audit 2's H-02's second leg — the re-verification window + the four seam gates + the security-alert emails)

The P137 register re-executed (the sprint was planned in session
284 and executed to the e2e gate, but the sandbox reset before the
commit — the working tree was lost; P138/session 286 re-landed and
executed it whole; +48 backend tests, 2350 → **2398**; web 961 →
**973** — the shared StepUpPrompt component + the four mounts; e2e
81 unchanged; the ONE schema rung **v1.2.32** — columns +
vocabulary only, the domain census UNCHANGED at **37 / 123 / 32**):

- **A. The backend step-up core** — the schema rung v1.2.32
  (`core.totp_device.last_step_up_at` — the 5-minute window's stamp;
  `core.app_user.breach_alerted_at` — the alert once-stamp; the
  `MFA_STEP_UP` / `BREACH_ALERT` vocabulary words) + the
  `mfa_service.step_up` / `require_step_up` pair (riding the P136
  machinery verbatim — the shared lockout/anti-replay budget) + the
  typed `MfaStepUpRequired` **403** (deliberately never 401 — the
  api-client's refresh flow would swallow it; the refusal IS the
  disclosure: the details carry the TTL + the scope) + the POST
  `/auth/mfa/step-up/` endpoint (ratelimited through the
  `MFA_STEPUP_RATELIMIT_USER` knob) + the four seam gates:
  `file_return` (filing), `PaymentService.allocate` (payments), the
  audit-log CSV export (exports), `change_member_role` (role
  grants); the non-MFA actor byte-identical (the opt-in
  zero-regression pin, all four seams). The §P136 section gains the
  explicit app-role GRANTs for the two totp tables (the session-284
  live catch re-landed — a rung is self-contained regardless of
  the applying role; rls_smoke had caught the serving role 500ing
  at the login seam when the one-shot rung landed the tables
  without `ledgersg_app` privileges).
- **B. The breach-corpus screening + the security-alert emails** —
  the `breach_screening_service` (the HIBP-shape corpus readers —
  sha1-hex passwords / sha256-hex emails — with the mtime cache;
  unset or missing corpus = screening OFF, the availability
  doctrine: never a boot gate, never a login blocker) + the calm
  login screen (a corpus-hit user gets the one-time
  security-alert email — the once-stamp dedups; the screen's own
  failure NEVER breaks the login) + the daily
  `sweep_breach_corpus` beat task + the
  `BreachCorpusPasswordValidator` wired into
  `AUTH_PASSWORD_VALIDATORS` (the NIST-800-63B breached-password
  rejection at BOTH consumption sites — register + change-password)
  + the `core/email/breach_alert_email.txt` template + the two
  corpus knobs (`BREACH_PASSWORD_CORPUS_FILE` /
  `BREACH_EMAIL_CORPUS_FILE`, templated in `.env.example`).
- **C. The web half** — the shared `StepUpPrompt` component (the
  typed-403 surface: the scope copy, the 6-digit input, the verify
  POST, the cancel, the `invalid_totp` inline refusal) + the four
  mounts: the two payment forms (make/receive — the P134
  filed-period precedent mount points), the reports page's filing
  action, the audit-log card's export button (the card's own new
  Export CSV affordance), and the members card's role-change
  dialog.
- **D. The docs batch** — DEPLOYMENT §12.10 (the step-up + corpus
  runbook) + §13's v1.2.32 ladder rung + the P138 revision
  preamble; the API guide 3.71.0 (the P137 Addendum — the step-up
  endpoint + the four gates' 403 contract + the corpus posture);
  the manifest bump (2398 / 973 / 81 / badge **3452**) + the six
  pinned surfaces; the screenshots; the worklog + the session log.
  The gates: `tests/security/test_mfa_step_up_p137.py` +
  `tests/security/test_breach_screening_p137.py` (48 tests) + the
  web suites (12 tests).

## [P136] — 2026-12-08 — The MFA/TOTP Core (audit 2's H-02's first leg — the opt-in TOTP enrollment + the login second factor + the recovery-code set + the E098 secret envelope) (audit 2's H-02's first leg — the opt-in TOTP enrollment + the login second factor + the recovery-code set + the E098 secret envelope)

The P135 forward register's head (+48 backend tests, 2302 →
**2350**; web 950 → **961** — the login second-factor step + the
settings MFA card; e2e 81 unchanged; the ONE schema rung
**v1.2.31** — the first new TABLES since v1.2.10: `core.totp_device`
+ `core.totp_recovery_code` in the P133 token-artifact class: the
audit triggers + the `secret`/`code_hash` payload redaction ride
the rung; the domain-object census 35 → **37**, policies 117 →
**123**, covered tables 30 → **32**):

- **A. The backend TOTP core** — the opt-in lifecycle:
  `begin_enrollment` (a pending device row whose Fernet-sealed
  secret under `MFA_ENCRYPTION_KEY` — the E098 boot gate is the
  E097 mirror: invalid key / sealed-rows-no-key / rotation drift
  each fail the boot — is shown ONCE with the provisioning URI);
  `confirm_enrollment` (the 8 single-use recovery codes — raw shown
  ONCE, sha256 stored) + the `MFA_ENABLED`/`MFA_DISABLED`
  auth-shape audit rows; `verify_login_code` — the login gate
  AFTER the password verdict (the typed `mfa_required` 401 — never
  a password oracle; the device-scoped 5×/15-min lockout carrying
  the minutes; the RFC-6238 anti-replay timestep counter — a
  shoulder-surfed code is dead; the recovery-code fallback,
  consumed single-use); `deactivate` (the password re-auth — a
  stolen access token alone cannot strip the factor). The
  `LoginSerializer`'s optional `totp_code` + the three
  `/auth/mfa/` endpoints (status / confirm / deactivate) + the RLS
  owner-scope policies (the pre-auth login path reads through the
  org-NULL branch).
- **B. The web half** — the login page's second-factor step (the
  typed `mfa_required` branch reveals the code field; the resubmit
  carries `totp_code`; the `invalid_totp`/`mfa_locked` actionable
  copy — the P101 precedent: an actionable notice is never masked
  as a generic wrong-password; a plain 401 stays the no-leak copy)
  + the settings MFA card (the status row, the enroll flow with
  the `qrcode` SVG + the manual-entry secret, the confirm step,
  the recovery-code reveal ONCE with the warning, the password
  re-auth deactivate).

The plan: `docs/REMEDIATION_PLAN_2026-12-08_P136.md` · the session
log: `docs/session_283.md`. The matrix: backend **2350 ×2** ·
vitest **961/961** · tsc 0 · eslint 0/0 · ruff 0 · mypy 683≤823
(ZERO growth) · e2e:full **81/81 ×2** · rls_smoke 13/13 · corpus
badge **3392** · mobile-nav 17/17 (the NINETY-EIGHTH consecutive
verdict).

## [P135] — 2026-12-08 — The Warning-Envelope Propagation (audit 2's H-03's envelope legs + M-05's UI half + audit 1's I-03)

The P134 forward register's executable remainder (+10 backend tests,
2292 → **2302**; web 945 → **950** — the OriginMismatchWarning guard;
e2e 81 unchanged; **NO schema change** — read-time computed surfaces
only, v1.2.30 holds):

- **H-03's envelope legs (audit 2, High residual)** — the F5
  FX-fallback disclosure's API half: the GST detail serializer's
  statutory `warnings` list (the P108/E surface) gains the
  legacy-fallback entry when `legacy_fallback_rows > 0` — every API
  consumer (detail GET / generate-recompute POST — the audit's named
  "recompute-time hard warning" / file POST / review / pay envelopes)
  carries the count + the misstatement consequence + the two
  remedies; quiet at 0 (the P124 design pin); the FILED record's
  disclosure persists on every later read. The prior legs re-verified
  standing (P120 count+log, P124 web panel note, P125 REVIEWED gate
  + the from-COMPUTED test). + the filer-runbook note
  (DEPLOYMENT §12.8). +5 tests.
- **M-05's UI half (audit 2, Medium)** — the `OriginMismatchWarning`
  guard on the web Shell: an `http://` API base whose hostname
  differs from the page's renders the canonical-host guidance banner
  (the P127 dev host-split refresh-cookie quirk's operator-facing
  guard: `127.0.0.1` vs `localhost` are different sites — the port
  is irrelevant to SameSite). The http-guard: production https
  shapes never fire. Hydration-safe (`useSyncExternalStore`); the
  canonical-host pair documented (DEPLOYMENT §9's canonical-host
  paragraph + the `.env.example` note). +5 vitest tests.
- **I-03 (audit 1, Informational)** — the tax-invoice
  issuance-duty disclosure: the invoice detail serializer's new
  `warnings` surface discloses the IRAS 30-day issuance-duty breach
  (a >30-day lag between `approved_at` — the issuing act, P100/A18
  — and the tax point, the P108 fallback semantics); DISCLOSURE
  ONLY, never a block; quiet within 30 days + quiet unissued. The
  cash-discount display half registered forward honestly (no
  invoice-level cash-discount field exists in the data model — a
  product decision + schema rung, not fakeable). +5 tests.

The plan: `docs/REMEDIATION_PLAN_2026-12-08_P135.md` · the session
log: `docs/session_281.md`. The matrix: backend **2302 ×2** ·
vitest **950/950** · tsc 0 · eslint 0/0 · ruff 0 · mypy 683≤823 ·
e2e:full **81/81 ×2** · rls_smoke 13/13 · corpus badge **3333** ·
mobile-nav 17/17 (the NINETY-SIXTH consecutive verdict).

## [P134] — 2026-12-08 — The Request-Transaction Guardrails + the Filed-Period Blocking Semantics + the Audit-Emit Metrics Seam (audit 1's F-05 executable half + F-01 option (2) + audit 2's M-02 rider)

The P133 forward register's first three items, executed whole (+26
backend tests, 2266 → **2292**; web 939 → **945** — the two payment
forms' confirm-retry flows; e2e 81 unchanged; the F-05 leg rides the
ONE schema rung **v1.2.30** — role-level guards only, NO DDL on any
table; 35 domain objects / 117 policies UNCHANGED):

- **F-05's executable half (audit 1, Medium)** — the app-role DB
  timeouts rung: `ALTER ROLE ledgersg_app SET statement_timeout =
  '30s'` + `idle_in_transaction_session_timeout = '60s'` — the
  C-03 request-spanning transaction (the RLS doctrine the audit says
  to KEEP) is bounded by something now. The I/O census re-verified
  this sprint: SMTP/AP are already Celery-deferred
  (`transaction.on_commit`); the rung bounds every in-transaction
  statement. Plus the PDF-route time-budget tripwire — a 30s
  regression ceiling on `generate_pdf` (a WeasyPrint dependency
  regression trips it; an honest dev render never does). +7 tests.
- **F-01 option (2) (audit 1, Medium)** — the filed-period BLOCKING
  semantics: the unacknowledged crossing allocation answers the
  TYPED **409** `tax_point_filed_period_ack_required` whose refusal
  body IS the disclosure (the same filed-period payload the P130
  warning carries — the client renders the confirm dialog straight
  from the 409); the whole transaction rolls back (no allocation
  row, no recompute, no tax-point move). The acknowledged retry
  carries `acknowledge_filed_period: true` (the three serializer
  surfaces + the service gate + the audit row's `acknowledged: true`
  marker — the operator's F7-amendment duty explicit, the move never
  silent). **The create-path statutory-lock discovery** (pinned as
  the contract): the plan's "CREATE-path bypass hole" premise is
  FALSE at this tree — the payment's creation entry posts at
  `entry_date = payment_date` and `JournalService.create_entry`
  refuses every entry dated inside a FILED/AMENDED period, so the
  create-with-allocations crossing is refused one gate EARLIER (the
  whole create rolls back, no orphaned payment); the flag's
  create-path plumbing stays as defense-in-depth. The web
  confirm-retry on both payment forms (the `FiledPeriodConfirm`
  surface). +11 backend tests + 6 web tests.
- **M-02's rider (audit 2, Medium)** — the emit-metrics seam: the
  process-local counter registry (`common/audit_metrics.py`) +
  `emit()`'s three outcome legs (success / fail-open / critical) +
  the health endpoint's additive `audit_emit` block on BOTH bodies.
  The observability-outage trap honored by design: a DB-backed
  metric dies with the DB outage it measures — process-local
  counters + the health surface is the honest seam (the
  Docker-healthcheck / uptime-poller alarm convention: page on
  `emit_failed` growth, immediately on `emit_failed_critical`). +8
  tests.

The verification matrix: backend **2292 ×2** · vitest **945/945** ·
e2e:full **81/81 ×2** · rls_smoke 13/13 · ruff 0 · mypy 683≤823
(the +1: the new exception's status_code Literal assignment — the
same accepted error class as its ten siblings) · the corpus gate
green after the manifest bump (badge 3318) · the Docker static
gates green · the env sweep zero drift (no new key) · mobile-nav
17/17 — the NINETY-FOURTH consecutive verdict: NO TailwindCSS v4
bug. The plan:
`docs/REMEDIATION_PLAN_2026-12-08_P134.md`; the session log:
`docs/session_279.md`.

## [P133] — 2026-12-08 — The Audit-Coverage Close (30/34) + the CI + Demo-Image Hardening + the Override Surface Rider (audit 2's M-01's third rung + audit 1's F-08 + F-09 + audit 2's M-03's UI half)

The P132 forward register's first item, executed whole (+31 backend
tests, 2235 → **2266**; web 932 → **939** — the override card's 6 +
the dropdown row; e2e 81 unchanged; the M-01 leg rides the ONE schema
rung **v1.2.29** — triggers + the shared writer's CREATE OR REPLACE +
the search_path re-pin; 35 domain objects / 117 policies UNCHANGED):

- **M-01's third ladder rung (audit 2, Medium) — THE CLOSE** — the
  six transient security-artifact audit triggers
  (`core.email_invitation` — org-anchored; the org-less
  `core.password_reset_token` + `core.email_verification_token` —
  the name-guarded NULL anchor; `core.consent_record`;
  `core.pdpa_breach_log`; `gst.peppol_transmission_log`): the DB
  audit coverage **24 → 30 tables**. THE LADDER'S CLOSE: the four
  deliberate exclusions are named and pinned as the FINAL design
  posture — `audit.event_log` (the trail itself) + the non-UUID PK
  static catalogues `core.currency`, `coa.account_type`,
  `coa.account_sub_type`. The shared writer's `token_hash` REDACTION extension — the sha256 hex never
  rides a payload (the P132 app_user-password pattern extended to
  the token artifacts). The §17g search_path re-pin rides the rung
  (the P132 live-catch lesson institutionalized); the p110
  fresh-boot gate's ordering catch — the rung rides AFTER the P104
  end-of-file table blocks. +17 tests.
- **F-08 (audit 1, Low)** — "CI hardening gaps … no `permissions:`
  block; all actions pinned to mutable tags." The remedy, both
  legs: the workflow's top-level `permissions: contents: read` +
  ALL 16 `uses:` lines SHA-pinned to the live-resolved commits with
  the Dependabot-readable `# vN` comments (the resolved SHAs
  dereferenced live from the GitHub API this session). +6 tests.
- **F-09 (audit 1, Low)** — "Single-container (Hugging Face) image
  diverges from the documented hardened posture … published default
  DB password baked into the image; `trust` on local sockets; the
  password concatenated into SQL." The remedy, all four named legs:
  (a) the fail-closed `DB_PASSWORD` gate — unset/empty/historical
  default each refuse to start; (b) the `psql -v pw=…` +
  `:'pw'` placeholder quoting (the injection surface gone); (c) the
  `trust` scoping to the postgres OS user only; (d) the
  demo-only doctrine stated in the HF doc. Both the Dockerfile's
  inline copy and `docker/entrypoint.sh` carry the gate. +6 tests.
- **M-03's surface rider (audit 2, Medium)** — the UI half of the
  P131 seam: the web `PeriodLockOverrideCard` (the operator's
  GUC-pair contract surfaced — the ticket + the override, the
  calm-copy posture) + the audit-log-card's
  `PERIOD_LOCK_OVERRIDE` filter option (the dedicated evidence row
  now filterable like every other action) + the backend filter
  regression (the seam pinned, 2/2).

The gates: `tests/audit/test_trigger_coverage_p133.py` +
`tests/security/test_audit_override_filter_p133.py` +
`tests/security/test_ci_hardening_p133.py` +
`tests/security/test_demo_image_hardening_p133.py` + the web
`settings/__tests__/period-lock-override-card.test.tsx`. The plan:
`docs/REMEDIATION_PLAN_2026-12-08_P133.md`.

## [P132] — 2026-12-08 — The AP-Secret Rotation Runbook + the CSV Companion Disclosure + the Emit Classification Table + the Audit-Coverage Core/Gst Rung (audit 2's M-06 + M-07 + M-02 + M-01's second ladder rung)

The P131 forward register's first item, executed whole (+43 backend
tests, 2192 → **2235**; web 932 + e2e 81 unchanged; the M-01 leg
rides the ONE schema rung **v1.2.28** — triggers + the shared
writer's CREATE OR REPLACE + the search_path re-pin; 35 domain
objects / 117 policies UNCHANGED):

- **M-06 (audit 2, Medium)** — "Storecove AP secret envelope:
  rotation/scope runbook thin … painful rotation under pressure;
  confusing boot failure." The remedy, all three legs: (a) the
  DUAL-READ rotation window — `AP_ENCRYPTION_KEY_PREVIOUS`
  (decrypt-only): tokens sealed under the OLD key keep transmitting
  while rows re-seal under the new primary (seal always uses the
  primary — new writes rotate forward); (b) the `ledgersg.E097`
  production boot gate (the E095/E096 convention): an invalid key,
  sealed-rows-but-no-key, or a rotation-drift row each fail the boot
  — the confusing-first-transmission failure the audit named, now
  fail-fast; (c) the DEPLOYMENT §12.6 rotation runbook (key
  generation, the per-env separation rule, the four-step dual-read
  procedure, the failure modes). +14 tests.
- **M-07 (audit 2, Medium)** — "changed_fields gap absent from CSV
  export … CSV-based auditors inherit the silent gap. Fix: companion
  disclosure … keep CSV bytes stable." The export response carries
  the companion header `X-LedgerSG-Changed-Fields-From` (the host's
  cutoff; absent = full coverage) — the machine-readable companion a
  strict CSV consumer reads with `curl -D`; the CSV BODY stays
  byte-identical (the digest gate pins it across the cutoff). +4
  tests.
- **M-02 (audit 2, Medium)** — "App audit emit stays fail-open for
  non-critical rows … publish the classification table, default new
  security-adjacent emissions to critical=True, metric/alert on all
  emit failures." The four critical flips (the PDPA consent/erasure,
  breach-log, and email-invitation emissions ride `critical=True`
  with their emissions moved INSIDE their atomic blocks — the
  mutation and its audit row are atomic; the helper swallows are
  gone) + DEPLOYMENT §12.7, the published classification table (the
  18-site census, the classes, the default rule for NEW emissions)
  + the log-keyed alerting convention on the `"audit emission
  failed"` marker. +11 tests.
- **M-01's second ladder rung (audit 2, Medium)** — the six core/gst
  audit triggers (`app_user` — org-anchored NULL per the
  name-guarded org-less fallback, the password hash REDACTED from
  the payload while the change fact rides `changed_fields` —
  `exchange_rate`, `document_sequence`, `organisation_setting`,
  `threshold_snapshot`, `organisation_peppol_settings`): the DB
  audit coverage **18 → 24 tables**. `core.currency` is EXCLUDED by
  design (the CHAR(3) PK vs the `entity_id UUID NOT NULL` invariant
  — registered forward). The shared writer's CREATE OR REPLACE
  carries the §17g search_path pin inline — the LIVE CATCH: the
  rung's first application dropped the function's proconfig and the
  rls_conformance gate caught it. +14 tests.

The gates: `tests/audit/test_trigger_coverage_p132.py` +
`tests/security/test_ap_secret_rotation_p132.py` +
`tests/security/test_audit_log_export_companion_p132.py` +
`tests/audit/test_emit_classification_p132.py`. The plan:
`docs/REMEDIATION_PLAN_2026-12-08_P132.md`.

## [P131] — 2026-12-08 — The Historical Rate Bands + the Period-Lock Override Audit Seam + the Audit-Coverage Banking/Invoicing Rung (audit 1's F-06, audit 2's M-03 + M-01's first ladder rung)

The P130 forward register's first legs, all riding the ONE schema
rung **v1.2.27** (+58 backend tests, 2134 → **2192**; web 932 +
e2e 81 unchanged; 35 domain objects / 117 policies UNCHANGED — seed
DML + triggers + one CHECK re-ADD + one function CREATE + the
whitelist CREATE OR REPLACE):

- **F-06 (audit 1, Low)** — "Only `SR` and `TX` have 8 %/7 % rows.
  Other positive-rate codes (`BL`, `IM`, `DS`, `RC`, `TX-E`,
  `TX-RE`, …) are seeded at 9 % from 2024-01-01 only … back-dated
  entry or migration of 2023-or-earlier transactions using those
  codes is impossible." The six missing codes' bands land in BOTH
  eras (8 %: 2023; 7 %: 2007–2022), every row mirroring its code's
  current-row semantics (the IO/claim/RC flags, the F5 boxes, the
  P120 residual posture for RS) + the guarded idempotent §13 rung
  (the P109 WHERE NOT EXISTS anti-join pattern). A back-dated
  document on ANY positive-rate code now resolves a rate row in
  force on its document date. The gate:
  `tests/gst/test_historical_rate_bands_p131.py` (the P123 parity
  gate's extension — the 16-band census).
- **M-03 (audit 2, Medium)** — "Period-lock override GUC lacks a
  dedicated alerting seam … legitimate correction indistinguishable
  from misuse without voluntary record." The override is now an
  ATTRIBUTED, EVIDENCED path: the **ticket gate** (the
  `ledgersg.period_lock_override_ticket` GUC — an override without a
  non-empty ticket reference is REFUSED fail-closed; the operator
  contract is the GUC pair, documented in DEPLOYMENT §12.5) + the
  **evidence emission** (`audit.period_lock_override_evidence()`, the
  AFTER-trigger pair on journal.line/journal.entry: every write
  landing under the override emits a dedicated `PERIOD_LOCK_OVERRIDE`
  audit row — org-anchored on the journal entry via
  `append_event`'s newly-whitelisted `('journal','entry')`, the
  ticket + the write facts in `new_data`, atomic with the write).
  The vocabulary word lands via the P101c double-name drop-list
  re-ADD; the P121 gated-contract update follows the P101 precedent.
  **The live catch:** the evidence guard's bare `<> 'on'` comparison
  is NULL (not TRUE) when the GUC is unset — it fell through and
  emitted a bogus row on EVERY ordinary journal write; the NULL-safe
  `IS DISTINCT FROM` form is the fix, caught by this sprint's own
  full-suite run (the concurrency tests' committed rows) and pinned
  by the strengthened inertness row. The gate:
  `tests/security/test_period_lock_override_seam_p131.py`.
- **M-01's first ladder rung (audit 2, Medium)** — the four
  banking/invoicing audit triggers
  (`trg_audit_bank_account`, `trg_audit_bank_transaction`,
  `trg_audit_payment_allocation`, `trg_audit_document_attachment`)
  extend the DB audit coverage **14 → 18 tables** (the P126
  DROP+CREATE pattern on the shared `audit.log_change()`); the
  banking domain is fully covered now. The gate:
  `tests/audit/test_trigger_coverage_p131.py`.

Plan: [docs/REMEDIATION_PLAN_2026-12-08_P131.md](docs/REMEDIATION_PLAN_2026-12-08_P131.md) · Log: [docs/session_274.md](docs/session_274.md)

## [P130] — 2026-12-08 — The PDPA Hard-Erase Payments Pre-Check + the Tax-Point Filed-Period Typed Warning + the Rate-Limit Proxy Fail-Closed (audit 1's F-04 + F-01, audit 2's M-04)

The P129 forward register's first two legs plus the audit-2 rider
(+22 backend tests, 2112 → **2134**; +2 web tests, 930 → **932**;
NO schema change — the schema stays v1.2.26; e2e 81 holds):

- **F-04 (audit 1, Medium)** — "PDPA hard-erase checks documents and
  allocations, not payments … `contact.delete()` then raises Django's
  `RestrictedError` … the likely result is an HTTP 500 rather than the
  designed 409 … fails safe but is not fail-clean." The payments
  pre-check in `_hard_delete`: a `Payment.objects.filter(contact=…)`
  scan before the atomic delete — a payment still referencing the
  contact (an unallocated deposit, or a payment on a contact with no
  documents) now raises `RetentionFloorBlockedError(reason="payments")`
  with the payment count + dates + the SAME retention derivation
  (payments are financial records — the matrix's own "5 years after
  the year of transaction" rule, derived from the earliest payment).
  The view's 409 branch carries `blocked_reason="payments"` +
  `payment_count` + `payment_dates` + the payment-derived
  `retention_until` — the DPO sees exactly the blockers (fail-CLEAN,
  the opaque-500 era closed). The stale "journal entries SET_NULL"
  comment is corrected to the actual semantics (the entries survive
  with a plain `source_id` UUID — NO FK, the immutability doctrine).
- **F-01 (audit 1, Medium)** — "The only signal is a
  `logging.warning` — the API response and UI carry nothing." The
  typed warning: `_warn_tax_point_crosses_filed_return` now RETURNS
  the crossing GSTReturn (the logging.warning stays — the beat-log
  doctrine: log, don't block); the allocate response carries the
  additive `warnings` array (code `tax_point_crosses_filed_return` +
  the document + the moved-to date + the filed period), the audit row
  lands on the whitelisted live payment entity
  (`TAX_POINT_MOVE_INTO_FILED_PERIOD`, the org derivation's own ground
  truth — invoicing.document is not an emission-whitelisted table, and
  this leg is app-level: NO schema change), and the web
  `useAllocatePayment` fires the warning toast per warning entry (the
  payment UI surface the audit asked for). The move itself is NEVER
  blocked (the P108 doctrine pinned).
- **M-04 (audit 2, Medium)** — "Rate-limit IP from trusted-proxy
  header depends on proxy discipline … direct exposure or
  misconfigured trusted list lets clients dictate the key via
  X-Forwarded-For." The per-request TRUST GATE: the rightmost-XFF
  resolver honours the chain ONLY when the request's REMOTE_ADDR is in
  the new `TRUSTED_PROXIES` setting (anything else — or an empty
  list — keys on its own REMOTE_ADDR; a spoofed chain is ignored);
  production refuses to boot with `RATELIMIT_IP_META_KEY` set and the
  list empty (the spoofable-intent shape — the SECRET_KEY fail-fast
  precedent's form); the knob is templated in
  `apps/backend/.env.example` (the env sweep gate's own contract; the
  P101 resolver tests updated to the gated contract).

The verification matrix (all green): pytest **2134 ×2** · vitest
**932/932** · tsc 0 · eslint 0/0 · ruff 0 · mypy ratchet **682 ≤ 823**
(the count SHRANK 684 → 682 — the typed `RetentionFloorBlockedError`
signature retired the untyped-call class at the source) · e2e:full
**81/81 ×2** · rls_smoke 13/13 · corpus gate green (badge **3147**) ·
the Docker static gates 58/58 (the review round: the P93–P129 posture
intact, the P128 colour codes byte-verified) · the doc-truth gates ·
env sweep zero drift (the ONE deliberate new key: `TRUSTED_PROXIES`)
· mobile-nav 17/17 — the EIGHTY-SIXTH consecutive verdict: NO
TailwindCSS v4 bug.

Plan: `docs/REMEDIATION_PLAN_2026-12-08_P130.md` · session log:
`docs/session_273.md`.

## [P129] — 2026-12-08 — The Peppol Identity Single-Sourcing + the Full Tax-Invoice Completeness Gate (audit 2's H-01 code half + audit 1's F-03)

The P128 forward register's first item — the two strongest remaining
single-sprint legs (+13 backend tests, 2099 → **2112**; NO schema
change — the schema stays v1.2.26; the web tree untouched, vitest
930 + e2e 81 hold):

- **H-01's code half (audit 2, High)** — "Both generator and mapper
  pin `PROFILE_ID` as a server-side constant, while every checked-in
  caller fixture feeds `urn:peppol:pint:billing-1@sg-1` … documents
  can carry a PINT-SG CustomizationID beside a BIS ProfileID."
  `apps/peppol/peppol_profiles.py` is now the ONE shared constant
  (ProfileID `urn:peppol:bis:billing` + CustomizationID
  `urn:peppol:pint:billing-1@sg-1` — the values IRAS's e-Tax guide,
  IRAS's API spec, and IMDA's TX2 annex all pin; re-fetched live this
  session). Both services import it (the generator keeps its
  no-mapper-import posture — the shared module is a leaf constants
  file); the 9 fixture files' profile_id slots flipped from the
  CustomizationID value to the canonical ProfileID; the P129 identity
  suite gates the single-sourcing by IDENTITY plus the audit's
  prescribed XML-ELEMENT equality — PARSED assertions on
  `cbc:ProfileID`/`cbc:CustomizationID` text, both the Invoice and the
  CreditNote legs. The live sandbox `DELIVERED` receipt (H-01's live
  half) stays registered forward — it needs a daemon/network-equipped
  host with a route to a Peppol access point.
- **F-03 (audit 1, Medium)** — "No tax-invoice completeness check at
  approval … the PDF prints `address_line_1|default:""`, so a missing
  address renders silently as a blank line." The gate at
  `approve_document`: a GST-registered supplier's SALES_INVOICE whose
  total incl. GST exceeds **S$1,000** requires the customer's name AND
  address (IRAS "Invoicing Customers"; the simplified invoice, ≤
  S$1,000, is the carve-out) — the typed 400, INSIDE the atomic block
  and BEFORE the legal-number allocation (a refused document never
  consumes a serial), with the 1000.00/1000.01 boundary rows, the
  non-registered-org, credit-note, and whitespace-name rows. The
  canonical substrates (the bootstrap's demo contact POST+PATCH, the
  compactor's restored profile, the e2e marker contacts) now mint the
  address.
- **The Docker-stack review round** — the four deployment files
  re-reviewed against the P93–P128 posture: intact (the P128
  colour-code repair byte-verified; `bash -n` clean; all 58
  docker-named static gates green). No new defect; no live
  daemon-available proof (the standing sandbox constraint).

Plan: `docs/REMEDIATION_PLAN_2026-12-08_P129.md` · Session log:
`docs/session_272.md`.

## [P128] — 2026-12-08 — The HALF_UP Line-Rounding Alignment (audit 1's F-02/F-07)

"Server line rounding is banker's rounding (HALF_EVEN), the client and
GST engine use HALF_UP … A 1-cent difference between the preview the
user approves and the persisted tax invoice, plus a statutory base
(`line_amount`, hence GST and F5 Box 1/6) that depends on a rounding
mode the rest of the system doesn't use." P128 lands the alignment
(+7 backend tests, 2092 → **2099**; +6 web tests, 924 → **930**; NO
schema change — the app-level fix, schema stays v1.2.26):

- **The backend leg** — `DocumentService.add_line`'s three bare
  `.quantize()` sites (the 4dp discount, the 2dp line amount, the 2dp
  total) are explicitly `ROUND_HALF_UP`: the ambient decimal context's
  default was `HALF_EVEN`, so an exact-half amount with an even kept
  digit (the audit's own probe: 3 × 33.335 = 100.005) persisted
  `line_amount` **100.00** while `money()`, `calculate_line_gst` and
  the client preview all said **100.01**.
- **The client leg** — the web `gst-engine.ts` mirrors the server's
  exact arithmetic (discount 4dp HALF_UP → line 2dp HALF_UP → GST 2dp
  on that base): the preview the user approves IS the persisted tax
  invoice, to the cent, at every boundary.
- **The shared boundary table** — ONE table of boundary rows executed
  by BOTH suites (`tests/invariants/test_half_up_line_rounding_p128.py`
  + the engine's vitest block, row-for-row): the audit's discriminating
  rows (100.005 → 100.01) and the both-modes rows (33.335 → 33.34; the
  P5-era 90.00/8.10/98.10 pin) — the table-driven evidence the audit
  itself prescribed.
- **The trivial lows riding the sprint** — `money()`/`display_money()`
  drop the `float` their bodies reject (F-10 — the annotation now
  agrees with the NO-FLOATS runtime rule and mypy can catch float
  callers) · the tree's single eslint warning (the unused `expect` in
  `e2e/pdpa.spec.ts`, F-11) is gone — the PAD's "ESLint 0 errors / 0
  warnings (src+e2e)" register row is true again.
- **The docs leg** — audit 1's I-01 README Backend-row cell (the
  2069-vs-2092 stale count the corpus gate does not pin) re-bumped to
  the live count; the corpus surfaces (badge 3110, README/CLAUDE/PAD/
  DEPLOYMENT/sandbox-skill); the API guide's line-calculation
  semantics; both posters; the worklog + the session_270 log.

Plan: [docs/REMEDIATION_PLAN_2026-12-08_P128.md](docs/REMEDIATION_PLAN_2026-12-08_P128.md) ·
Session log: [docs/session_270.md](docs/session_270.md)

## [P127] — 2026-12-07 — The changed_fields Window Disclosure (audit 2's H-05)

"246 historical audit rows permanently lack field-level deltas …
Forward posture correct; UI crash fixed defensively. Fix by
disclosing the window in docs + UI banner and gating new rows." The
pre-P105 NULLs were backfilled to `'{}'` at P106 (unrecoverable) —
P127 lands the DISCLOSURE remedy (+7 backend tests, 2085 → **2092**;
+2 web tests, 922 → **924**; NO schema change — the app-level fix;
schema stays v1.2.26):

- **The host-level cutoff** — the `AUDIT_CHANGED_FIELDS_FROM` setting
  (an ISO-8601 instant, blank = unset = full coverage): each host pins
  its own P105/P106 deployment boundary; the dev sandbox pins
  `2026-12-06T00:00:00+00:00`.
- **The read surface** — `GET /api/v1/{org}/audit-log/` carries
  `field_level_deltas_from` in BOTH envelope shapes (the no-limit
  P24 back-compat shape AND the paginated one via `page_envelope`'s
  P26/BE-M4 additive `extra` hook — every other caller
  byte-identical). The CSV export stays byte-identical: a leading
  comment line would break strict CSV consumers, so the disclosure
  lives in the list envelope, the UI, and the docs.
- **The UI banner** — the settings Audit-trail card renders a
  disclosure note (`role="note"`) when the cutoff is non-null:
  "Events before <date> do not include field-level change details —
  change tracking shipped later, and the earlier rows were backfilled
  as empty." (PDPA access/correction + IRAS 5-year records.)
- **The gating pins** — every NEW event row carries a NON-NULL
  changed_fields (the writers' diff); a raw NULL insert is refused by
  the P106 NOT-NULL constraint (sealed by test); the app-level writer
  computes the diff.

The gates: tests/audit/test_changed_fields_disclosure_p127.py + the
card's banner tests. The plan:
docs/REMEDIATION_PLAN_2026-12-07_P127.md · the session log:
docs/session_269.md.

## [P126] — 2026-12-07 — The Audit-Coverage Extension (audit 1's M-03)

The DB audit triggers covered only 8 of 36 tables — chart-of-accounts
edits, tax-code edits, fiscal year/period state, memberships and roles
had NO audit row — and the app-level `AuditEventLog.emit` swallowed
every failure. P126 lands both M-03 halves (+16 backend tests, 2069 →
**2085**; schema **v1.2.26** — 35/117 unchanged, triggers only; the web
tree untouched — vitest 922 holds):

- **The trigger leg** — the six audit triggers the audit named
  (`coa.account`, `gst.tax_code`, `core.fiscal_year`,
  `core.fiscal_period`, `core.user_organisation`, `core.role`) ride
  the SAME generic SECURITY DEFINER `audit.log_change()` (no function
  change; the org-less fallback covers system rows; each re-added via
  DROP+CREATE — the P119 §13-ladder idempotence pattern). The DB
  coverage goes 8 → 14 tables: an auditor can now reconstruct who
  changed an account type, a tax rate, a period's state, a membership
  or a role.
- **The fail-closed leg** — `AuditEventLog.emit` gains
  `critical=True`: a security-relevant emission that cannot land is
  logged at ERROR and RE-RAISED, so the privileged mutation and its
  audit row are ATOMIC (a role change that cannot be audited does not
  happen — the audit's own "fail closed" remedy). The membership audit
  helper passes it for every privileged mutation; the fail-open
  default is unchanged for observability rows (auth/PDPA/breach/
  Peppol).

The blast radius honestly handled: the P96 membership-audit count
tests updated to the new +2 reality (the app emit + the trigger row —
complementary: the trigger gives the what, the app emit the actor);
the emission-whitelist vocabulary and the event_log action CHECK both
verified unchanged. The gates:
tests/audit/test_trigger_coverage_p126.py +
tests/audit/test_emit_fail_closed_p126.py. The plan:
docs/REMEDIATION_PLAN_2026-12-07_P126.md · the session log:
docs/session_268.md.

## [P125] — 2026-12-07 — The Fallback-Filing REVIEWED Gate + the SGD History Backfill (audit 2's H-02 final legs)

P120 made the F5 fallback loud (the count), P124 surfaced it (the
panel note) — but the filing path was unchanged: a return riding
legacy fallback rows could still be filed straight from COMPUTED with
no human review. P125 lands audit 2's H-02 remaining legs ("excluding
fallback rows or gating behind REVIEWED, adding a regression test,
and backfilling history") as two legs (+10 backend tests, 2059 →
**2069**; schema **v1.2.25** — 35/117 unchanged, data DML only; the
web tree untouched — vitest 922 holds):

- **The gate** — `return_service.file_return` refuses a plain filing
  of a return whose stored `legacy_fallback_rows > 0` unless the
  status is REVIEWED (the P108 house pattern: the review transition is
  the explicit human acknowledgment; box-override filings were
  already REVIEWED-gated; the count-0 normal path stays review-free).
  The gate is satisfiable two ways: review the return, or re-stamp the
  documents + recompute (the count shrinks to 0 and the plain path
  reopens).
- **The backfill** — the v1.2.25 §13-ladder rung stamps
  `base_line_amount`/`base_gst_amount`/`base_total_amount` for the
  unstamped lines on SGD documents (the provably-correct 1.0 rate —
  line_amount IS the SGD base; idempotent by construction). FX
  documents' unstamped lines are deliberately NOT stamped (the
  historical rate is unknowable post-hoc) — those rows stay governed
  by the count + the new gate, the honest conservative cut.

The gates: tests/gst/test_fallback_filing_gate_p125.py +
tests/gst/test_sgd_base_backfill_p125.py (the rung is executed against
fixture rows, extracted from the schema file by its anchor — the
drift pin). The dev DB is fully stamped (0 unstamped rows, verified
live) — the rung is the legacy-host remediation, exactly the audit's
"backfilling history" leg. The plan:
docs/REMEDIATION_PLAN_2026-12-07_P125.md · the session log:
docs/session_267.md.

## [P124] — 2026-12-07 — The F5-Panel FX-Fallback Note (the P120 Disclosure's Surface Half)

**Web-only** — audit 2's H-02 ("make the fallback loud (count +
surface)"): the count landed backend-side in P120 (the
`legacy_fallback_rows` column, the compute's count + the disclosure
log, the serializer field) but the F5 read surface never surfaced it.
The first web-source sprint since P120 lands the surface half (+2
vitest tests, 920 → **922**; the backend/schema UNTOUCHANGED —
pytest **2059** holds, schema v1.2.24 holds, 35/117 unchanged):
`GSTReturnDetail` gains the required `legacy_fallback_rows` field,
and the F5 boxes panel (the reports page's GST F5 tab → "View
boxes") renders a warning-class note when the count > 0 — the row
count, the audit's own consequence wording (the transaction-currency
fallback may misstate the SGD statutory boxes) and the action
(re-stamp the documents, then recompute) — quiet at 0 for the normal
stamped case. No e2e change: the trigger data (unstamped legacy rows)
cannot be produced through the API surface legally (the P82/P95
stamping covers every legal path — the audit's own note: only legacy
rows and out-of-band writers produce the shape). The plan:
docs/REMEDIATION_PLAN_2026-12-07_P124.md · the session log:
docs/session_266.md.

## [P123] — 2026-12-07 — The Tax-Code Catalogue (Audit 1's M-01)

**Schema [v1.2.24]** — audit 1's M-01: "Tax-code catalogue: gaps and
two sources of truth … ``IM`` exists only in the Python seed … ``ZP``,
``EP``, ``OP``, ``RS``, ``TX-RE``, ``TX-E`` exist only as system rows …
``ES`` differs … The reserved-code guard covers only the 8 Python
codes." All four fix legs, TDD RED-first (+28 backend tests, 2031 →
**2059**): (1) the SQL seed is the **single source** — the service's
module-level `IRAS_TAX_CODES` constant is retired;
`get_system_tax_codes()` reads the live current-band system rows, and
the reserved-code guard, the org-creation seed and the IRAS-info
accessor all read it (the guard now covers EVERY system code — an org
can no longer create a custom `RS`/`TX-RE` that shadows the system
row); (2) the seed INSERTs set `is_gst_charged` + `name` EXPLICITLY —
the audit's ES mismatch was one symptom of a systemic blind `DEFAULT
TRUE` that landed on **every** system row (the `?is_gst_charged=false`
API filter returned nothing; `name` was NULL everywhere) — plus an
idempotent per-code correction UPDATE for existing hosts (the §13
ladder rung; org-scoped copies untouched); (3) `IM` joins the system
catalogue (importers no longer depend on the org-creation seed);
(4) `DS` / `ES33` / `ESN33` / `ME` join as **vendor-verified**
additions (NetSuite's Singapore GST implementation of the IRAS list —
the IRAS primary page is not fetchable from this sandbox; **NG is NOT
added**: it does not exist in the sourced catalogue, matching the
audit's own "Assumed pending confirmation" caveat). The parity gate:
`tests/gst/test_tax_code_catalogue_parity_p123.py` — the literal
18-code catalogue spec (flags, F5 boxes, names) pinned against the
live DB. 35/117 UNCHANGED (seed DML only). The plan:
docs/REMEDIATION_PLAN_2026-12-07_P123.md · the session log:
docs/session_265.md.

## [P122] — 2026-12-07 — The Known Database-Role Password (Audit 1's M-05)

**Schema [v1.2.23]** — audit 1's M-05: "Known database-role password
shipped in the schema and compose defaults … A deployment that loads
the schema without rotating leaves the roles reachable by anyone who
can reach port 5432." All four legs, TDD RED-first (+12 backend tests,
2019 → **2031**): the §15 roles are created **NOLOGIN** — the
placeholder string is GONE from the schema file — and the passwords
arrive ONLY from the bootstrap seam (psql meta-variables:
`--set=app_password=…` / `--set=owner_password=…`; the Docker path:
`docker-initdb/03-app-role.sh` from the required
`POSTGRES_APP_PASSWORD`): absent variables leave the roles NOLOGIN —
the deployment is unreachable (fail-closed), never open with a known
password. `docker-compose.yml`'s POSTGRES_APP_PASSWORD is
`:?`-required (the DB side no longer falls back to the published one
while the API side requires the real one — the audit's exact drift).
The orchestrator (`backend_api_service_docker.sh`) mints a RANDOM app
password into `.docker.env` (the same /dev/urandom recipe as the other
secrets). And the **`ledgersg.E096` production boot guard** (the E095
precedent): a login probe with the placeholder as the configured
serving role — PostgreSQL cannot verify a SCRAM verifier in SQL
(`pg_authid` is superuser-only), so ATTEMPTING the known password IS
the check; a successful probe fails the boot. The DEV-PARITY sandbox
convention (the seven RLS/audit test files' connects + the P80 runbook
line) is intentional and gated — unchanged. 35/117 UNCHANGED (role DDL
only). The plan: docs/REMEDIATION_PLAN_2026-12-07_P122.md · the
session log: docs/session_264.md.

## [P121] — 2026-12-07 — The Period-Lock DB Trigger (Audit 2's H-04, the Registered P15 Hardening Item)

**Schema [v1.2.22]** — audit 2's H-04: "The GST period lock is
application code, not a database trigger — any writer that skips the
guard can back-post into a filed period." The service guard
(`assert_not_gst_locked`) covers the three posting paths; the new §11f
layer is the storage backstop: `core.enforce_gst_period_lock()` (a
BEFORE trigger function with the §11e privileged-bypass GUC seam —
`ledgersg.period_lock_override`, a session setting the application
layer never sets) + two trigger attachments — BEFORE INSERT OR UPDATE
on `journal.line` (every posting fact) and BEFORE INSERT OR UPDATE OF
`entry_date, org_id` on `journal.entry` (the earliest refusal — no
orphan headers — and the re-basing path). A FILED/AMENDED `gst.return`
covering the posting date refuses the write at the DB level
(`check_violation`) — the filed F5's statutory figures keep matching
its ledger basis. The direct-ORM back-post RED test failed first
(the audit's exact threat model); zero behavioral fallout across the
whole suite. Backend 2009 → **2019** (+10); vitest 920 and e2e 81
unchanged (zero web-source change). 35/117 UNCHANGED (one function +
two triggers). The plan:
docs/REMEDIATION_PLAN_2026-12-07_P121.md · the session log:
docs/session_263.md.

## [P120] — 2026-12-07 — The F5 Statutory-Correctness Completion: the Reverse-Charge Attribution + the FX-Fallback Disclosure

**Schema [v1.2.21]** — audit 1's H-01 (the roadmap's top remaining
item): the `RS` code claimed 100 % of reverse-charge input tax in F5
Box 7, but reverse charge applies only to partially-exempt filers —
the full code-claim overstated Box 7 and understated Box 8. The fix
(the audit's own wording): "Default RC input tax to not claimable
until attributed, and feed the residual part into the existing
standard-method apportionment" — the seed flips `is_claimable FALSE`
(fail-closed) + `is_residual_input_tax TRUE` (the idempotent P120
UPDATE re-seeds the system row AND every org-scoped RS copy), the RC
GST rides the P109 residual pool, and the standard method apportions
the claim. The audit's own example, pinned by test:
SR 5,500 + ES 4,500 + an RS service 5,000 → rate 70 % → **Box 7 =
315** (never the raw 450). The self-charge Boxes 14/1/6 are
unchanged. **Audit 2's H-02 / audit 1's L-02** — the FX-fallback
disclosure: `gst.return.legacy_fallback_rows` (one additive column)
— the count of unstamped rows read via the transaction-currency
COALESCE fallback, computed by the engine, stored at compute, WARNed
on the operator channel, surfaced in the detail serializer's
apportionment block. Disclosure only; the arithmetic unchanged.
Backend 1997 → **2009** (+12); vitest 920 and e2e 81 unchanged (zero
web-source change). 35/117 UNCHANGED (one data-level UPDATE + one
additive column). The plan:
docs/REMEDIATION_PLAN_2026-12-07_P120.md · the session log:
docs/session_262.md.

## [P119] — 2026-12-07 — The Statutory-Record DB-Immutability Layer + the Peppol-Identity Reconciliation + the Small-Fixes + the Docker Cloud-Ergonomics Batch

**Schema [v1.2.20]** — audit 1's H-02 (the roadmap's #1 item): a
FILED/AMENDED `gst.return` row is DB-immutable except the amendment
transition (FILED→AMENDED + the notes trail, byte-identical otherwise —
`to_jsonb` row-minus-keys) and refuses direct DELETEs (org-level FK
cascades pass via `pg_trigger_depth()` — verified live on PG 17:
direct depth 1, cascade depth ≥ 2); `journal.entry` headers refuse
direct deletes; posted document lines are frozen (the P82 FX
base-stamp trio stays the legitimate writer); the legal number is
frozen after approval (the DRAFT/SENT→APPROVED allocation transition
passes); `REVOKE DELETE ON gst.return, journal.entry FROM
ledgersg_app`; the gst.return audit trigger gains DELETE coverage.
**Audit 2's H-01** — the PINT-SG identity reconciled to the primary
sources (docs.peppol.eu/poac/sg/pint-sg/bis + IMDA's TX2 annex:
ProfileID `urn:peppol:bis:billing`, CustomizationID
`urn:peppol:pint:billing-1@sg-1`): the p34 fixture aligned + the
equality gate. **The small-fixes batch**: timezone.localdate() at the
overdue sweep + the PDPA retention floor (audit 1 L-01, frozen-clock
pinned); the members-view defensive 403 envelope over the two
production asserts (L-03); the lazy WeasyPrint import (M-06 — a
Pango-less host imports the service tree clean). **The Docker
cloud-ergonomics batch**: the orchestrator's `API_CONTAINER`/
`DB_CONTAINER` were referenced but never defined (the shell/version
entries died with "unbound variable" under `set -u` — fixed,
v2.7.0); the DB/Redis bind knobs join the P106 API pair; the health
check's `--json` output. Backend 1961 → **1997** (+36); vitest 920
and e2e 81 unchanged (zero web-source change). The plan:
docs/REMEDIATION_PLAN_2026-12-07_P119.md · the session log:
docs/session_261.md.

## [P118] — 2026-12-07 — The claims-registry drift gate + the CHANGELOG seed

- **The sprint (audit 2's M-06, the two safe legs):**
  `docs/CLAIMS_REGISTRY.md` — the machine-checked
  Complete-markers→proof map (10 compliance rows + 8 technical
  bullets + the status-headline claims, every proof path a live
  repo file) + this CHANGELOG (the sprint-notes landing surface)
  + the authoritative-sources precedence note (the registry's
  preamble: the live suites > the manifest > the registry > the
  audit reports > the plans; older docs are historical
  narrative).
- **The gate:** `apps/backend/tests/security/test_claims_registry_p118.py`
  (9 pins: the census — every README ✅ Complete row registered;
  every proof path exists; every named gate exists; the
  technical claims; the README link; the precedence note; the
  CHANGELOG contract).
- **The counts:** backend **1959** (1952 + 7… +9 pins) · web
  unit 920 · e2e 81 · **badge 2962** — schema v1.2.19
  unchanged; zero web-source changes; zero API changes.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P118.md](docs/REMEDIATION_PLAN_2026-12-07_P118.md)
  · the session log: [docs/session_260.md](docs/session_260.md)

## [P117] — 2026-12-07 — The token-theft runbook + the honest blast-radius mandate

- Audit 2's M-03 (the two executable doc legs):
  `docs/TOKEN_THEFT_RUNBOOK.md` (the triage table + the response
  ladder wired to the live P105 session-revocation endpoints +
  the detection surfaces + the tripwires) + the mandate reword
  (zero-JWT-exposure = zero exposure **at rest**; the honest
  ≤15-minute in-memory window vs the 7-day revocable refresh
  session stated at the claim sites). The 9-pin doc-truth suite;
  the endpoints live-verified.
- **The counts:** backend 1952 · web unit 920 · e2e 81 · badge
  2953 — schema v1.2.19 unchanged.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P117.md](docs/REMEDIATION_PLAN_2026-12-07_P117.md)
  · the session log: [docs/session_258.md](docs/session_258.md)

## [P116] — 2026-12-07 — The CI test-evidence artifact

- Audit 2's M-07 (the logs-attached leg): both CI test jobs now
  emit `--junitxml` + the teed console log under
  `set -o pipefail`, uploaded as `backend-test-report` /
  `frontend-test-report` with `if: always()`; the 8-pin gate
  suite pins the artifact shape + the zero-`continue-on-error`
  posture (the vacuous-PASS drift-breaker).
- **The counts:** backend 1943 · web unit 920 · e2e 81 · badge
  2944.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P116.md](docs/REMEDIATION_PLAN_2026-12-07_P116.md)

## [P115] — 2026-12-07 — The hermetic test posture

- Audit 2's L-06: every test helper spawns via `sys.executable`
  (the five `.venv/bin/python` spawn expressions replaced — any
  venv name / system / container Python works);
  `docs/TESTING.md`'s prerequisites truth-up; the doc-truth +
  drift-breaker pin suite.
- **The counts:** backend 1935 · web unit 920 · e2e 81.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P115.md](docs/REMEDIATION_PLAN_2026-12-07_P115.md)

## [P114] — 2026-12-07 — The PDPA erasure fail-closed gate

- Audit 2's M-04: `POST contacts/{id}/erase/` gains
  `mode=delete` — fail-closed (409 naming the blocking documents
  + the retention-until date derived from the matrix's own
  5-years-after-year-of-transaction rule); the
  anonymise-in-place default unchanged.
- **The counts:** backend 1926 · web unit 920 · e2e 81.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P114.md](docs/REMEDIATION_PLAN_2026-12-07_P114.md)

## [P113] — 2026-12-07 — The repo-wide query budget

- Audit 2's L-02: the top-10 org-scoped list endpoints each
  pinned to an absolute SELECT budget on a fixed substrate,
  SHRINK-ONLY (+1 headroom); the maiden measurement caught a
  live N+1 (accounts/ per-account child-existence SELECT — fixed
  by the correlated-EXISTS annotation).
- **The counts:** backend 1913 · web unit 920 · e2e 81.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P113.md](docs/REMEDIATION_PLAN_2026-12-07_P113.md)

## [P112] — 2026-12-07 — The typed-handler narrowing batch

- Audit 2's M-01: the auth error-text leak fixed (the refresh
  path's catches narrowed to `TokenError` with a fixed client
  message); the 44 unannotated broad excepts treated
  (typed/annotated); the tree-wide zero-unannotated gate.
- **The counts:** backend 1904 · web unit 920 · e2e 81.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P112.md](docs/REMEDIATION_PLAN_2026-12-07_P112.md)

## [P111] — 2026-12-07 — The prescribed-periods + F7/F8 + IGDS batch

- Audit 1's M-08: schema v1.2.19 — `gst_prescribed_offset_months`
  + `igds_approved` on `core.organisation`; the IGDS-aware Box
  18-21 CHECKs; the F7 request path (the concession thresholds +
  the 14-day window); the F8 final-return path (the
  last-registration segment + the $10,000 rule); the R2-M-02
  parallel-approval proof.
- **The counts:** backend 1895 · web unit 920 · e2e 81.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P111.md](docs/REMEDIATION_PLAN_2026-12-07_P111.md)

## [P110] — 2026-12-07 — The contained-stack reliability batch

- Schema v1.2.18: the P107 upgrade block's pdpa ALTER pair
  to_regclass-guarded (the fresh-Docker-volume boot abort,
  reproduced live); the live ON_ERROR_STOP fresh-boot gate; the
  compose marker-gated db healthcheck; the orchestrator v2.6.0
  (the TTY-agnostic exec seam — the AI-agent contract).
- **The counts:** backend 1881 · web unit 920 · e2e 81.
- The plan: [docs/REMEDIATION_PLAN_2026-12-07_P110.md](docs/REMEDIATION_PLAN_2026-12-07_P110.md)

---

*Earlier sprints (P0-P109): the per-sprint narrative lives in
the `docs/REMEDIATION_PLAN_*` / `docs/REMEDIATION_*` series and
the session logs — historical narrative per the precedence note
in `docs/CLAIMS_REGISTRY.md`; the headline chain is in the
README's milestones table.*
