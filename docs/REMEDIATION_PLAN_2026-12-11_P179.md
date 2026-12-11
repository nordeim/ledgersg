# REMEDIATION PLAN — P179 (2026-12-11, session 367)
## The two 2026-12-11 independent audit reports' remediation (four Highs closed at source: the passkey login bypass AUD-01, the session-scoped GUC leak AUD-02/H-04, the negative-box statutory repair H-01, the breach-alert fail-open H-05) + the P161 docs-index family-pattern repair (the cycle's live find — the gate is RED at base: the owner's new 2026-12-11 audit pair trips the hardcoded-2026-12-09 family pattern) + seven audit Mediums/Lows closed surgically

| Item | Value |
|---|---|
| Input | The owner's cycle prompt (refresh → docs → env → audit → mobile-nav → vitest/playwright verification → the two NEW 2026-12-11 audit reports validated → the remediation plan → TDD execution → screenshots → .env.example → the docs/Docker batch → worklog → commit + push). The P178 record landed four legs (`da67494f`); the owner then pushed the session_366 raw log (`17eba34e`), the TWO new independent audit reports (`b6b37ffb`, `3544ff9b` — dated 2026-12-11, audited at `17eba34e`), and a docker-docs refresh (`3eb9f614`: the z-sandbox mirror's LIVE 2026-12-11 re-run at 3022/1119/86 green, volumes wiped at schema v1.2.47 + pitfall #18). This cycle (P179) is the first to re-validate the NEW pair finding-by-finding at the live tree |
| Base | `3eb9f614` (HEAD at clone; the owner's docker-docs refresh over the audit-report pair) |
| Doctrine | The P145–P178 audit-remediation doctrine: RED-first, typed error codes, the honest guard. The P160 gate-honesty doctrine. The fail-closed doctrine (AGENTS.md §6 — the GUC leak class). The statutory-boundary doctrine (the refusal fires at the filing boundary; the compute path stays truthful). The IRAS primary-source doctrine (H-01's premise was re-verified against the official IRAS "Completing GST returns" page this session: "If a credit note or reversal results in a negative amount, enter a minus (-) sign before the figure. However, negative amounts are not allowed in Box 13" — the P146 premise "IRAS accepts no negative value box" was WRONG, and H-01 is therefore a REAL statutory defect, not an opinion) |
| Standing gate at base | pytest **3021 passed + 1 FAILED** (75.1 s — the ONE failure is the cycle's live find: `tests/security/test_docs_index_p161.py::test_no_historical_class_at_docs_top_level`, tripping on the owner's new audit pair) · vitest **1119/1119 (138 files)** (220 s) · tsc 0 · eslint 0E (3 documented warnings) · ruff: bare + `make lint-mechanical` + `make lint-scripts` ALL green (the P178 repair holds) · mypy ratchet **0/0** · rls_smoke **13/13** (the app-role server on :8001) · mobile-nav **17/17 — verdict #149: NO TailwindCSS v4 bug (this session's own PRE-change run)** + translate PROBE PASS · env sweep zero drift · the environment rebuilt from a fully-recycled sandbox (PG 17.12 rootless reinstalled via `docs/setup_pg_z.sh` + `setup_leg_pg.sh`, both DBs loaded at schema v1.2.47 with census 39/129 and the P178 CHECK family, Redis 7.2.5 rebuilt, venv + web legs reinstalled, substrate re-bootstrapped, both servers + the :8001 app-role server daemonized) |

---

## 0. The audit reports' validation (the cycle's mandated review)

Both **2026-12-11** reports re-validated finding-by-finding against the live tree at `3eb9f614`:

### Report 1 (MFA/GST focus — `Independent_Code_Review_Audit_Report_2026-12-11_1.md`)

| ID | Severity | Validation result | Disposition |
|---|---|---|---|
| AUD-01 | HIGH | **CONFIRMED by code read** (`auth_service.py:230` — the `not totp_code` guard makes the passkey enforcement depend on what the CLIENT chose to send; a passkey-only account + any non-empty `totp_code` falls through to `generate_tokens`) | **Leg B — FIX this cycle** |
| AUD-02 | MEDIUM | **CONFIRMED by code read** (`mfa_service.py:82,91` — both `set_config(..., false)` branches; the docstring itself cites the `true` house pattern) | **Leg C — FIX this cycle** (= report 2's H-04) |
| AUD-03 | MEDIUM | **CONFIRMED by code read** (the counter reset at `auth_service.py:179-181` precedes the second-factor gates; `_gate_locked` at `mfa_service.py:455` precedes the recovery fallback at :460 — a locked device refuses even a valid recovery code) | **Leg H — FIX the reachable half (the recovery-code escape hatch); the counter-reset design stays a documented design decision** |
| AUD-04 | MEDIUM | **CONFIRMED by code read** (`org_policy_service.py:53` — `ENROLMENT_ENDPOINT = "/api/v1/auth/mfa/enroll/"` is a 404; the real enrolment is `POST /api/v1/auth/mfa/`); 3 test pins found | **Leg I — FIX this cycle** (the URL + the pins; the enrolment-only token registers as a product decision) |
| AUD-05 | MEDIUM | **CONFIRMED by code read** (the staleness gate filters `issue_date` at `return_service.py:774-779` while the compute basis is `COALESCE(tax_point_date, document_date)` — `calculation_service.py:295`, schema :2158/2179/2200; `payment_service.py:787` moves `tax_point_date` back on allocation) | **Leg E — FIX this cycle** |
| AUD-06 | MEDIUM | Registered product decision (the Box-13 GL-sourcing leg — P178's forward-register head; = report 2's H-03) | **REGISTER** (needs the revenue-account COA flag; the OVR/myTax decision family) |
| AUD-07 | LOW | **CONFIRMED by code read** (`mfa_service.py:154` — `hmac.compare_digest(str, str)` raises `TypeError` on non-ASCII input) | **Leg D — FIX this cycle** |
| AUD-08 | LOW | Confirmed by read (deactivate requires only the password re-auth — the P147 designed control); requiring the factor itself to disable is a product decision | **REGISTER** |
| AUD-09 | LOW | **CONFIRMED by grep** (only `file_return` :713 and `pay_return` :1640 are step-up gated; `amend_return` :1063 carries `CanFileGST` only; DEPLOYMENT §12.10's seam list omits it) | **Leg J — FIX this cycle** (the fifth seam) |
| AUD-10 | LOW | **CONFIRMED by code read** (`return_service.py:946` — `filing_reference or ""` accepts blank at the service boundary; the serializer enforces, CLI/Celery callers bypass) | **Leg K — FIX this cycle** |
| AUD-11 | LOW | **CONFIRMED by code read** (`create_return_periods` — `for _ in range(periods)` + `continue` skips existing periods) | **Leg N — DOCUMENT the window semantics** (the ergonomic loop-until-N change risks breaking the idempotent-window contract; the docstring is the honest minimal fix) |
| AUD-12 | INFO | Confirmed (the box-table drift, the F7/F8 README contradiction, the 4,227-vs-4,110 PAD row, the PG-version variance) | **Docs batch — FIX the drift rows** |
| AUD-13 | INFO | The compliance-wording softening (product copy) | **REGISTER** (the claims-registry doctrine governs; the README badges are the product owner's copy) |
| AUD-14 | INFO | The PG ≥16 guard is advisory under default `psql` flags | **Docs batch — the ON_ERROR_STOP note in DEPLOYMENT §4** |

### Report 2 (comprehensive/regulatory — `Independent_Code_Review_Audit_Report_2026-12-11_2.md`)

| ID | Severity | Validation result | Disposition |
|---|---|---|---|
| H-01 | HIGH | **CONFIRMED — the IRAS premise re-verified from the official page this session** ("enter a minus (-) sign before the figure … negative amounts are not allowed in Box 13"): the P146 premise (refuse EVERY negative box) is statutory-wrong | **Leg F — FIX this cycle** (the hard refusal narrows to Box 13; the P146 test premise re-pinned) |
| H-02 | HIGH | **CONFIRMED — the IRAS premise re-verified** (the retrospective basis is CALENDAR-YEAR with a strict `>` S$1m threshold and a 1–30 Jan application window; the monitor uses rolling-365 + `>=` + trailing-90×4). The full statutory redesign (calendar-year basis + capital-asset exclusion + evidenced forecasts) changes the public response contract, the web surfaces and needs data-model decisions | **REGISTER as the next cycle's head** (a product ADR first; the capital-asset exclusion and the dated-forecast evidence need model decisions) |
| H-03 | HIGH | = AUD-06 (Box 13 GL sourcing) — registered product decision | **REGISTER** |
| H-04 | HIGH | = AUD-02 (the GUC leak) | **Leg C — FIX this cycle** |
| H-05 | HIGH | **CONFIRMED by code read** (`breach_screening_service.py:156-173` — email → audit → stamp: any earlier exception skips the stamp; `screen_login`'s catch-all then lets the login proceed) | **Leg G — FIX this cycle** (the stamps land FIRST; the notifications ride the calm doctrine) |
| M-01 | MEDIUM | The MFA audit-emit calm doctrine is a documented design decision; classifying security-state emissions as critical changes the availability contract | **REGISTER** (the residual-availability note) |
| M-02 | MEDIUM | The reseal-completion command (MFA key rotation) — an M-L runbook deliverable | **REGISTER** |
| M-03 | MEDIUM | The ceremony-serialization gap is real but Reasoned (the race outcome depends on DDL); locking the AppUser row changes the concurrent-ceremony contract | **REGISTER** (bundled with the M-02 rotation work) |
| M-04 | MEDIUM | **CONFIRMED by code read** (`filing_reminder_service.py:89-101` — the filter omits `accepted_at__isnull=False`) | **Leg L — FIX this cycle** |
| M-05 | MEDIUM | The same-day re-send is DOCUMENTED in the source docstring (the beat-log re-run semantics); the outbox is a product increment | **REGISTER** (the P176 family's registered increment) |
| M-06 | MEDIUM | **CONFIRMED by code read** (`calculation_service.py:179-183,418` — the summary quantizes omit the explicit rounding mode; the house convention is HALF_UP) | **Leg M — FIX this cycle** |
| M-07 | MEDIUM | The corpus reader is unbounded (perf; the corpus is OFF by default) | **REGISTER** |
| M-08 | MEDIUM | The F8 retained-asset workflow (product completeness) | **REGISTER** |
| L-01 | LOW | **CONFIRMED by code read** (the test's `date.today()` vs the service's `timezone.localdate()`) | **Leg N — FIX this cycle** (fixtures derive from the service clock) |
| L-02 | LOW | The MFA-roadmap prose contradiction | **Docs batch — FIX** |
| I-01/I-02 | INFO | The myTax boundary is ADR-governed (accepted); the totals are the manifest's own declaration — THIS cycle's executed matrix is the fresh independent evidence I-02 asks for | **Standing** |

**The validation's own live find (this cycle's Leg A):** the P161 docs-index gate is **RED at base** — `test_no_historical_class_at_docs_top_level` fails on the owner's new `Independent_Code_Review_Audit_Report_2026-12-11_1/2.md` because `FAMILY_PATTERNS` hardcodes the 2026-12-09 date trio while the corpus doctrine's own docstring says "the session/plan/**audit** families are appended per sprint". The gate's own failure message prescribes the remedy ("extend LIVE_DOCS/FAMILY_PATTERNS with the justification"). Confirmed by execution (the baseline pytest row above).

---

## 1. The legs (TDD RED-first; every behavioral change proves the failing test BEFORE the fix)

### Leg A — the live find: the P161 docs-index audit-family repair
- **RED** (already standing): the baseline failure — the 2026-12-11 pair trips the historical census.
- **GREEN**: `FAMILY_PATTERNS` gains the generalised dated audit-report pattern `^Independent_Code_Review_Audit_Report_\d{4}-\d{2}-\d{2}_\d\.md$` (the corpus doctrine's audit family — appended per sprint exactly like `session_*.md` and `REMEDIATION_PLAN_*.md`); the now-dead contradictory historical pattern is removed; `docs/README.md`'s audit section re-worded to name the convention (the dated audit family accumulates at top level; the pre-P161 pairs stay in `docs/archive/`).

### Leg B — AUD-01 (HIGH): the passkey login bypass
- **RED** (new): the R1 regression test through the real login API — a passkey-only account + password + `totp_code="000000"` must answer the typed `webauthn_required` 401 (today it mints tokens); plus the sibling-bypass row asserting `webauthn/login/begin` mints no tokens.
- **GREEN**: `auth_service.login_user()`'s else-branch — the passkey enforcement no longer depends on the client's payload: `if webauthn_service.has_live_credential(user.id): raise webauthn_required` (the `not totp_code` guard is removed).

### Leg C — AUD-02/H-04: the GUC scope repair
- **RED** (new): the R2 shape (`transaction=True`) — after the login request, `app.current_user_id` is empty/None on the pooled connection.
- **GREEN**: `set_login_user_context()`'s both branches move to `set_config(..., true)` (the transaction-scoped house pattern every other seam already uses).

### Leg D — AUD-07: the non-ASCII `totp_code` 500
- **RED** (new): the R3 shape — a correct password + `totp_code="é23456"` answers a typed 4xx (today: 500 `TypeError`).
- **GREEN**: `_matched_counter()` compares the encoded bytes (`hmac.compare_digest(a.encode(), b.encode())`) — the single seam covers login, step-up, and every caller.

### Leg E — AUD-05: the staleness gate's tax-point basis
- **RED** (new): compute a period's F5 → allocate an earlier-dated payment to a later-dated invoice (the IRAS earlier-of move sets `tax_point_date` into the period, `updated_at > computed_at`) → `file_return` must refuse `stale_computation` (today it files with understated Boxes 1/6).
- **GREEN**: the gate's document predicate moves to the computation's own basis — `Q(tax_point_date__range=...) | Q(tax_point_date__isnull=True, issue_date__range=...)`.

### Leg F — H-01 (HIGH statutory): the negative-box gate repair
- **RED** (new): parameterised rows — negative Boxes 1, 2, 3, 5 (a credit-note-heavy period) must FILE; negative Box 1 with negative Box 6 must FILE; negative Box 13 still refuses at the service boundary AND the DB CHECK (the v1.2.47 rung is already the correct statutory shape).
- **GREEN**: the entry gate and the filing-boundary gate refuse negatives on **Box 13 only** (`FILING_VALUE_BOX_FIELDS` narrows to the Box-13 set for the negative rule); the P146 test module's premise rows re-pinned to the IRAS-primary-source rule (the minus-sign allowance, Box 13's exception); the docs (AGENTS/PAD box model, API guide, DEPLOYMENT) updated in-step.

### Leg G — H-05: the breach-alert ordering
- **RED** (new): fault-inject the email delivery (and the audit emit) to raise during `_alert_user` — the `password_reset_required_at` stamp must still persist and the NEXT password login must refuse `password_reset_required`.
- **GREEN**: `_alert_user` writes the stamps FIRST (the security state never depends on notification delivery); the email + audit ride the calm doctrine (each failure logs a warning, never propagates).

### Leg H — AUD-03's reachable half: the recovery-code escape hatch under the device lock
- **RED** (new): a locked device (5 wrong TOTP codes) + a valid NEW-shape (128-bit, 32-hex) recovery code must authenticate (today: `mfa_locked` refuses the designed escape hatch — the DoS shape).
- **GREEN**: in `verify_login_code`, when the device is locked, the new-shape recovery fallback still runs (the 32-hex space is unguessable — the device lock exists to protect the 6-digit TOTP space; the legacy 10-char shape stays locked out).

### Leg I — AUD-04: the enrolment URL repair
- **RED** (new): the constant must match an existing route — a row asserting `ENROLMENT_ENDPOINT` resolves against the live URL table to `POST /api/v1/auth/mfa/`.
- **GREEN**: `ENROLMENT_ENDPOINT = "/api/v1/auth/mfa/"` + the three pins updated (the p150 backend row, the p157 backend row, the web `login-mfa-enrolment-p157.test.tsx` expectation) + DEPLOYMENT §12.9's remedy text.

### Leg J — AUD-09: the amend step-up seam (the fifth seam)
- **RED** (new): an MFA-enabled actor amending a FILED return without a fresh window must answer the typed step-up 403; with the window, the amendment proceeds.
- **GREEN**: `amend_return` gains `require_step_up(filer_id, scope="gst_amend", sid=actor_sid)` (the file/pay template) + the view threads `actor_sid` + DEPLOYMENT §12.10's seam list and the API guide's amend contract move in-step.

### Leg K — AUD-10: the `filing_reference` service boundary
- **RED** (new): `file_return(..., filing_reference="")` (and whitespace-only) refuses typed at the service boundary (today: `"" ` lands in `iras_confirmation`).
- **GREEN**: the service refuses the blank; the serializer's own pin (P176) stays.

### Leg L — M-04: the reminder recipient eligibility
- **RED** (new): a PENDING member holding a can-file role must NOT receive the milestone reminder; an ACCEPTED member does.
- **GREEN**: `_filing_capable_emails` adds `accepted_at__isnull=False`.

### Leg M — M-06: the summary quantize rounding
- **RED** (new): a raw 4dp exact-half line (e.g. `1.005`) summarises UP (HALF_UP, the house convention) — the current ambient-context quantize can floor it to `1.00`.
- **GREEN**: the summary quantizes at `calculation_service.py:179-183` and `:418` carry `rounding=ROUND_HALF_UP` explicitly.

### Leg N — L-01 + AUD-11: the reminder-test determinism + the window semantics note
- **RED** (new): a boundary pin — the test's fixture clock IS the service clock (`timezone.localdate()`), and the 15:59/16:01 UTC boundary rows hold.
- **GREEN**: the p176 test fixtures derive from `timezone.localdate()`; `create_return_periods`' docstring documents the window semantics (a re-run tops up to the requested count of NEW periods; existing periods are skipped, never duplicated).

---

## 2. The deliverables batch (the owner's mandated extras)

1. **Vitest + Playwright suites** — the configs (`apps/web/vitest.config.ts`, `apps/web/playwright.config.ts`) reviewed and verified aligned (both suites are wired, coverage-ratcheted, and part of the verification matrix; the vitest row count moves with this cycle's web change if any).
2. **Screenshots** — the 8 canonical surfaces + the session's own set, captured from the running remediated stack via the arg-driven pair (`scripts/capture-screenshots-session.js 367` + `scripts/verify-screenshots-session.py 367`), saved under `docs/screenshots/`.
3. **`.env.example`** — the trio re-verified by the zero-drift sweep gate (in-commit).
4. **DEPLOYMENT.md** — §4's ON_ERROR_STOP note (AUD-14), §12.9's corrected enrolment remedy (Leg I), §12.10's five-seam list (Leg J), §7's expected counts, §13/§16's P179 rows.
5. **API_CLI_Usage_Guide.md** — version 3.95.0 → 3.96.0 with the P179 addendum (the passkey-login refusal contract AUD-01, the amend step-up seam, the negative-box statutory change, the recovery-under-lock escape hatch, the enrolment URL correction, the staleness basis note).
6. **`docs/ledgersg_poster.html`** — re-aligned with the post-P179 counts and the remediated codebase.
7. **`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`** — §8's counts + the fresh-rebuild lessons from THIS session (the full-wipe recycle: all four legs rebuilt from zero, PG data included).
8. **Docker backend services** — `apps/backend/docker-compose.yml`, `docker-initdb/02-test-db.sh`, `backend_api_service_docker.sh`, `tests/check_docker_health.py` reviewed for the containerised-backend cloud-deployment path (the static gates stay the verifiable surface in a daemonless sandbox; recorded honestly).
9. **The `docker/` z-sandbox config set** — `docker-compose-z-dev-sandbox.yml`, `docker/README.md`, `z-sandbox-tests-execution_SKILL.md`, `run_z_sandbox_tests.sh` re-verified against the post-P179 manifest (the owner's 3eb9f614 live-refresh holds the 3022/1119/86 baseline; the count-parity gate + the corpus bump move them in-step with this cycle's new counts).
10. **The docs batch** — README/AGENTS/CLAUDE twins (the six status surfaces + the P179 note), `docs/README.md` (Leg A), CHANGELOG, the corpus bump script (`scripts/bump_status_corpus_p179.py`), worklog + `docs/session_367.md`.

## 3. Forward register (registered, not executed)

The tests-tree typing remainder (mypy tests — unchanged this cycle) · H-02's statutory redesign (the next cycle's head: calendar-year retrospective basis + strict threshold + the capital-asset exclusion + evidenced forecasts — a product ADR first) · H-03/AUD-06's GL-sourcing leg (the revenue-account flag; the OVR/myTax family) · M-01 (the audit-emit criticality decision) · M-02+M-03 (the rotation/reseal runbook + the ceremony serialization) · M-05 (the reminder outbox) · M-07 (the bounded corpus reader) · M-08 (the F8 retained-asset schedule) · AUD-08 (the deactivate factor requirement) · AUD-13 (the compliance-wording product copy) · the standing product decisions (OVR catalogue, myTax ADR-P154 reopen conditions).

## 4. The cycle's TODO list (execution order)

- [x] 0. Refresh (git clone at `3eb9f614`), core-docs review, the two audit reports read in full, the worklog/session_365/366 + the P178 plan reviewed
- [x] 0a. Environment rebuilt from the full-wipe recycle (PG → roles/DBs/schema v1.2.47 → Redis → venv → web → servers → substrate → :8001)
- [x] 0b. Baseline matrix: pytest 3021+1 RED (the live find) · vitest 1119 · tsc/eslint/ruff×3/mypy/sweep/rls_smoke/mobile-nav #149 all green
- [x] 0c. Both audit reports validated finding-by-finding (§0 above)
- [ ] Leg A — the docs-index family repair (RED standing → GREEN)
- [ ] Leg B — AUD-01 passkey bypass (RED 2 rows → GREEN)
- [ ] Leg C — AUD-02/H-04 GUC scope (RED 1 row → GREEN)
- [ ] Leg D — AUD-07 non-ASCII totp (RED 1 row → GREEN)
- [ ] Leg E — AUD-05 staleness basis (RED 1 row → GREEN)
- [ ] Leg F — H-01 negative-box statutory (RED ~6 rows → GREEN + the P146 premise re-pin)
- [ ] Leg G — H-05 breach ordering (RED 2 rows → GREEN)
- [ ] Leg H — AUD-03 recovery-under-lock (RED 1 row → GREEN)
- [ ] Leg I — AUD-04 enrolment URL (RED 1 row + 3 pin updates → GREEN)
- [ ] Leg J — AUD-09 amend step-up (RED 1 row → GREEN + view/doc wiring)
- [ ] Leg K — AUD-10 filing_reference boundary (RED 1 row → GREEN)
- [ ] Leg L — M-04 reminder recipients (RED 1 row → GREEN)
- [ ] Leg M — M-06 quantize rounding (RED 1 row → GREEN)
- [ ] Leg N — L-01/AUD-11 determinism + semantics (RED → GREEN)
- [ ] Full verification matrix ×2 (pytest ×2 consecutive, vitest ×2, e2e:full, tsc/eslint/ruff×3/mypy/rls_smoke/mobile-nav #150, env sweep, corpus/census/Docker gates)
- [ ] The deliverables batch (§2, items 1–10)
- [ ] worklog + session_367 + the corpus bump + the final commit + the SSH-wrapper push
