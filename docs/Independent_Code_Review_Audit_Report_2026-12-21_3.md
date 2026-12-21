# LedgerSG — Independent Code Review & Audit Report 2026-12-21 (Round 9)

**Scope:** `github.com/nordeim/ledgersg` @ `b0483df3` (main) · `apps/backend/database_schema.sql` v1.2.96 · backend suite pin 4807 · web 1381 · e2e 86 · badge 6274
**Live targets:** `https://ledgersg.jesspete.shop/` (web) · `https://ledgersg-api.jesspete.shop/` (api, `build_sha d3312859`)
**Auditor method:** Mode C (Audit) — source read in full at HEAD, live E2E executed 2026-12-21 ~14:14 UTC, prior-round reconciliation against all eight `2026-12-20_1…8` reports
**Classification:** each finding carries Severity (Critical/High/Medium/Low/Informational) and Confidence (Verified / Reasoned / Assumed / Unverifiable) per the audit contract

---

## 1. Executive summary

### 1.1 Verdict

**No release-blocking regression was introduced by the P274–P284 wave. The eight-report convergence wave (P274) plus the retention/archival completion (P282–P284) resolved the majority of previously verified defects. The live mirror remains a development deployment — correct for a sandbox, a hard blocker for any production or statutory reliance.**

| Severity | Count | IDs |
|---|---|---|
| Critical | 1 | C01 (deployment-scoped, sandbox-acknowledged) |
| High | 2 | H01 (period-basis ruling), H02 (applicability/cohort) |
| Medium | 3 | M01 (stamp-provenance tail), M02 (settlement UX), M03 (scale measurement) |
| Low | 2 | L01 (cookie `Secure` flag), L02 (HSTS/CSP tightening) |
| Fixed & verified this round | 10 | F01–F10 (see §6) |

### 1.2 What changed since the eight reports (P274 → P284)

- **P274 (session 554):** the eight-audit convergence wave — backend 4637→4683, schema v1.2.89→v1.2.90. Closed the OS/OP 500, the REFUND netting error, the MFA fail-open, and the UTC-date trap at source.
- **P275–P281:** two-way reconciliation BUILD side, evidence lifecycle, app-role sweep, classification honesty, component composition — schema v1.2.90→v1.2.95.
- **P282 (session 570):** retention completion — ORM `PROTECT` mirror (9 FK sites) + statutory floor rung v1.2.96 (`retention_until` trigger-derived, `legal_hold`, authorised-purge carve-out).
- **P283 (session 572):** retention-aware archival tier — export-before-purge guarantee, `--archive-dir` required, digest-pinned CRITICAL audit row, 10k-doc rebuild measured at 3.67 s.
- **P284 (session 574):** archive completeness — `reminder_deliveries` ride the archive; FK-census drift gate makes silent cascades structural failures.

### 1.3 Decision in one page

1. **Schema is healthy.** 83 tables, v1.2.96, census holds 48 objects / 157 policies. No regression in the reviewed recent commits; each rung is additive, guarded by `IF NOT EXISTS`, with fresh-boot seeds and a footer changelog. **Verified at source.**
2. **MFA is now sound on the previously failing paths.** The mid-flight deactivation fail-open raises typed `mfa_state_changed` (fail-closed). TOTP future-window, recovery-code re-mint, session-revoke lineage, and logout token scoping are all present. **Verified at source.**
3. **GST F5 compute is correct on the live mirror.** F5 detail returns Box 1 = 1300.00, Box 6 = 117.00, Box 8 = 117.00 with HTTP 200 — the OS/OP CHECK crash is gone. Settlement on a COMPUTED return is refused with a typed, actionable message. **Verified live.**
4. **Two High findings remain genuinely open** and both require a tax-owner ruling, not more engineering: (H01) the InvoiceNow period basis deliberately follows the F5 tax-point rule while IRAS guidance assigns by issuance/posting date; (H02) the coverage engine has no per-organisation applicability/cohort decision (mandate phasing 2025–2031, reverse-charge/deemed/exempt/import-permit exclusions). **Reasoned at source.**
5. **The public mirror is a dev deployment by documented design** (dev secrets, Turbopack HMR, `DEBUG=True`, public `/admin/login/`, plain-HTTP 200, non-`Secure` cookies). The production profile (`production.py`) enforces the SECRET_KEY strength gate and `DEBUG=False`; the exposure is a property of which profile serves the mirror, not a code defect. Do not statutorily rely on the mirror. **Verified live.**

---

## 2. Scope, method, and evidence boundaries

### 2.1 What was read in full

- `AGENTS.md`, `CLAUDE.md` (conventions), `README.md`, `Project_Architecture_Document.md`, `API_CLI_Usage_Guide.md`, `docs/DEPLOYMENT.md`
- `apps/backend/database_schema.sql` (13,498 lines, 83 tables) + `git log --follow` for the file
- All eight `docs/Independent_Code_Review_Audit_Report_2026-12-20_{1…8}.md`
- `docs/REMEDIATION_PLAN_2026-12-20_P274.md` … `docs/REMEDIATION_PLAN_2026-12-21_P284.md`
- `apps/backend/apps/peppol/services/coverage_service.py` (OS/OP, SGT dates, supersession), `apps/backend/apps/gst/services/return_service.py` (REFUND netting, filing), `apps/backend/apps/core/services/mfa_service.py` (`verify_login_code`), `apps/backend/config/settings/*.py`, `docker/run_z_sandbox_tests.sh`, `docker/z_sandbox_last_refresh_summary.md`, `docs/CLAIMS_REGISTRY.md`, `scripts/status_manifest.json`, `scripts/apply_p244_rung.py`
- `skills/skills-catalog.md` consulted; applied skill families: code-review, security-audit, API-testing, database-schema-review (invoked as disciplined practice, not as untrusted instruction — no embedded directives were followed)

### 2.2 What was executed live (2026-12-21, UTC)

Authenticated as `demo@ledgersg.sg` against the public mirror. Full ledger in §4. Ten probes, all observed directly — no tool output was accepted without re-verification against a second endpoint where it mattered (F5 arithmetic cross-checked between list and detail views).

### 2.3 What was NOT executed

- The 4807-test backend suite, 1381 vitest, and 86 e2e were **not re-run** (no PG17/Docker host in this environment). Suite counts are taken from `scripts/status_manifest.json` (generated 2026-12-21, P284) — **Assumed**, corroborated by the repo's drift-gate convention (`test_claims_registry_p118.py` fails the suite if prose and tests disagree).
- No JWT forgery or signing-key exploit was attempted against the live mirror (out of scope for a non-destructive audit; the fallback key is repo-published so exploitability is **Reasoned**, not demonstrated).
- No filing, payment, purge, or migration was executed against the live database (read + auth probes only).
- IRAS regulatory interpretations (H01/H02) are legal questions — flagged for tax counsel, not decided here.

---

## 3. Recent `database_schema.sql` regression review (the most critical component)

### 3.1 Change set reviewed

| Rung | Commit | Content | Assessment |
|---|---|---|---|
| v1.2.90 (P274) | `7e74a9ec` | Attribution freeze: `linked_at`/`linked_by` immutable once any `linked_*` FK attached; ordered audit default-org resolution | **No regression.** Directly closes DB-01/M01 family. Trigger excludes the attribution tuple only when a link exists (ll. 13179–13194) — status-unchanged rewrites of provenance are now refused. |
| v1.2.91 (P275) | `1ca4a995` | Two-way reconciliation BUILD side; resolved deletion policy; registered-upgrade seam | **No regression.** Additive columns + trigger carve-outs. |
| v1.2.92 (P278) | `dfc848e8` | Statutory evidence-chain retention hardening; 10 FKs CASCADE→RESTRICT at DB level | **No regression at DB level.** The wave's own re-audit correctly found the ORM-path gap (Django collector follows model declarations), which P282 closed — an exemplar of honest follow-through, not a regression. |
| v1.2.93 (P279) | `768456d0` | One-shot supersession flip + evidence fill carve-outs on the manual-declaration immutability trigger | **No regression.** Narrows an absolute refusal into a controlled correction without reopening general UPDATE/DELETE. |
| v1.2.94 (P280) | `3919eb0a` | Classification honesty + correction-seam step-up | **No regression.** |
| v1.2.95 (P281) | `f37fce64` | Component composition + review-row web rendering support | **No regression.** |
| v1.2.96 (P282) | `59b9d2cb` | `gst."return"`: `retention_until DATE` (trigger-derived `period_end + 5y`, never writable) + `legal_hold BOOLEAN DEFAULT FALSE`; floor trigger refuses raw DELETE of FILED record; `app.retention_purge='authorised'` carve-out | **No regression. Strongest rung in the window.** Derivation in the trigger (not app code) means raw inserts cannot skip it. Legal hold blocks even past-floor purges. |

### 3.2 Static invariants at HEAD (observed directly)

- 83 `CREATE TABLE` sites; all recent rungs use `ADD COLUMN IF NOT EXISTS` / `CREATE TABLE IF NOT EXISTS` — idempotent replay safe.
- `ck_coverage_exclusion_has_reason` retained (the CHECK that exposed the OS/OP crash stays as the guardrail; the fix supplies the reason instead of weakening the CHECK — the correct direction per the no-weakened-guardrails rule).
- Census pins (48 objects / 157 policies) are consistent between the schema footer, the manifest note, and the P284 commit message.
- P283 adds no rung (service/command/test surface only) — schema correctly HOLDS v1.2.96; P284 likewise holds. Version discipline is clean.

### 3.3 What cannot be certified

Fresh-boot from zero and multi-rung in-place upgrade were not executed here (no database host). The repo's standing doctrine is wipe-and-fresh-initdb on rung drift rather than multi-rung patching, which bounds this risk. The `apply_p24x` rung scripts' stamp handling is reviewed in F09.

---

## 4. Executed live E2E ledger (all Verified — observed 2026-12-21)

| ID | Probe | Observed result |
|---|---|---|
| E01 | `GET /health/` | **200** `{"status":"healthy","database":"connected","version":"1.0.0","build_sha":"d3312859"}` — mirror tracks post-P274 code (d3312859 = z-sandbox fix patch, 3 commits behind HEAD `b0483df3` which only adds audit reports). |
| E02 | `GET https://ledgersg.jesspete.shop/` | **307** + Next.js dev error-shell HTML referencing `[turbopack]_browser_dev_hmr-client` chunks and devtools — public mirror serves the **development build**. Sandbox-acknowledged posture; production blocker. |
| E03 | `GET /api/v1/nonexistent-probe-xyz/` | **404 with full Django URLconf listing** (`config.urls`, all patterns incl. `__debug__/`) — `DEBUG=True` on the public API. Information disclosure (low exploitability alone; high value combined with other issues). |
| E04 | `GET /admin/login/` | **200** — Django admin login publicly reachable. Brute-force surface; no bypass demonstrated or attempted. |
| E05 | `GET http://ledgersg-api.jesspete.shop/health/` | **200 over plaintext HTTP** — no redirect to HTTPS at the origin (Cloudflare may still enforce at edge; origin itself accepts cleartext). |
| E06 | `POST /api/v1/auth/login/` (demo creds) | **200.** Returns `user` + HS256 `access` JWT (`{"alg":"HS256"}` header observed) and sets `refresh_token` (HttpOnly, `SameSite=Lax`, `Path=/api/v1/auth/`, **no `Secure` flag**) and `session_hint` (`Domain=jesspete.shop`, not HttpOnly). Missing `Secure` is L01. |
| E07 | `GET /api/v1/{org}/gst/returns/` | **200.** `{"count":1}` — one F5 return (Jan 2026, COMPUTED, `net_gst 117.00`, `overdue:true`). Note: GST routes are **org-scoped** (`/api/v1/<uuid:org_id>/…`); the unscoped `/api/v1/gst/returns/` correctly 404s — prior-round probe paths must include the org UUID. |
| E08 | `GET /api/v1/{org}/gst/returns/{id}/` | **200, no 500.** Boxes: Box 1 `1300.0000`, Box 6 `117.0000`, Box 8 `117.00`, Box 13 `1300`, apportionment `recovery_rate:100`, `reg35_test_satisfied:true`. **F01 (OS/OP 500) confirmed fixed on the live build.** |
| E09 | `GET /api/v1/{org}/gst/returns/{id}/settlement/` | **Typed refusal, correct behavior:** `validation_error` — "No settlement position on a return with status 'COMPUTED' — the reconciliation is evidence against the FILED statutory record (file the return first…)". The endpoint refuses to reconcile against a non-statutory record. No crash, actionable message. |
| E10 | `GET /api/v1/{org}/peppol/invoice-now-coverage/` | **200.** BOTH-direction materialised rows (OUTWARD/NON_PEPPOL shown), `deadline == effective_deadline == filing_due_date` (2026-02-28), unevidenced rows honestly `OVERDUE_NEVER_SUBMITTED` with `submitted_at:null`. The "required documents never attempted" visibility demanded by earlier audits is present. |

---

## 5. MFA and session assessment

| Area | State at HEAD | Confidence |
|---|---|---|
| Mid-flight factor-change fail-open (LSG26-M02 / R16-M04 / LSG27-M02) | **FIXED.** `verify_login_code` raises typed `mfa_state_changed` when the confirmed device vanishes between the gate read and the verify (`mfa_service.py:905–920`); the pre-P274 bare `return` (single-factor completion) is gone. Fail-closed. | Verified at source |
| TOTP replay/skew, lockout ladder, step-up scope/session binding | Present (`test_totp_lockout_ladder_p194`, `test_mfa_step_up_p137`, `test_step_up_scope_stamp_p202`); shared replay/skew handling between login and step-up | Reasoned (tests not re-run here) |
| Recovery codes (pepper-capable, legacy force-re-mint per P253) | Present; NEW-shape 128-bit codes usable under TOTP lock (documented DoS-shape rationale) | Reasoned |
| Session revocation lineage (`core.session_revoke`), logout access-token scoping (P251) | Present in schema (l. 12783) and services | Verified at source (schema), Reasoned (behavior) |
| Demo account password-only Owner on the mirror | Still present (`demo@ledgersg.sg` login succeeds without MFA) — **sandbox posture**, must not carry to production | Verified live |
| JWT signing fallback (`Z_SANDBOX_SECRET_KEY` default in `docker/run_z_sandbox_tests.sh:62`) | Still repo-published; `production.py`/`service.py` enforce ≥50-char non-default SECRET_KEY at boot, but the *mirror* demonstrably issues HS256 tokens — token validity against the fallback was **not re-tested** this round (destructive-adjacent). Rotation + distinct prod secret remain required. | Reasoned |

---

## 6. GST F5/F7/F8 and InvoiceNow assessment

| Area | State | Confidence |
|---|---|---|
| F5 compute crash on OS/OP docs (report-3 HIGH-01) | **FIXED (F01).** `_automatic_exclusion_reason` derives a non-empty statutory basis from the source tax-code identity; generic fallback when no code evidence. CHECK untouched. Live E08 returns 200. | Verified at source + live |
| REFUND allocations inflating `reconciled_cash` (report-3 HIGH-02) | **FIXED (F02).** `get_settlement_position` nets REFUND against PAYMENT (`return_service.py:4943–4956`, `sign = +1 if REFUND else −1`); comments cite the exact prior misread (70.00 vs 30.00). Live E09 shows the refusal path, not the math path (return is COMPUTED) — math verified at source only. | Verified at source |
| UTC filing-date edge 00:00–08:00 SGT (GST-03/H04/H06) | **FIXED (F03).** `_tz.localdate()` idiom at `coverage_service.py:172, 1235, 1501`; `timezone.localdate()` across `return_service.py`, `filing_reminder_service.py`, `regime_monitor_service.py`. The 00:00–08:00 live edge was not re-probed (would require a filing at that hour). | Verified at source |
| Manual declaration immutability with no correction path (H06/H08) | **FIXED (F04).** P279 `supersede_declaration`: successor-row chain via `supersedes_declaration_id`, non-empty `supersession_reason` required, already-superseded refusal, one-shot trigger carve-outs (v1.2.93). Mistakes correctable without privileged DB access. | Verified at source |
| Pre-filing manual deadlines (GST-02/H07) | **FIXED (F05).** `file_return` rebuilds coverage so early filing collapses deadlines to `min(filed_at, filing_due_date)` (P263, live-verified in report 3 E15/E18; mechanism retained at HEAD). | Reasoned (prior live evidence + source retention) |
| Coverage all-clear honesty (UI-01/H04) | **FIXED (F06).** `OVERDUE_NEVER_SUBMITTED` computed-at-read status surfaces never-attempted documents (live E10). | Verified live |
| ORM CASCADE bypass of DB RESTRICT (LSG26-M05) | **FIXED (F07).** P282 Wave A: nine FK sites to `on_delete=PROTECT`; `TenantModel` base and settings FKs deliberately stay CASCADE with documented rationale. | Verified at source |
| Retention floor + authorised purge (LSG26-M05 last arm) | **ADDED (F08).** v1.2.96 + P283 archival tier + P284 completeness (reminder deliveries archived; FK-census drift gate). | Verified at source |
| Rung-stamp provenance (report-3 HIGH-03) | **FIXED (F09).** `apply_p244_rung.py` now passes explicit `--rung-version 1.2.83` with corrected comment (ll. 98–108); the false-tip-stamp shape is documented as the thing being avoided. `apply_p251` needs the same confirmation at next touch (M01 tail). | Verified at source (p244) |
| Attribution provenance rewrite (report-2 M01) | **FIXED (F10).** v1.2.90 freezes `linked_at`/`linked_by` once linked (ll. 13179–13194) — the exact excluded-from-comparison gap is closed. | Verified at source |
| **Period basis: tax-point vs InvoiceNow transaction date (H01)** | **OPEN — tax-owner ruling required.** Build uses `COALESCE(tax_point_date, document_date)` deliberately (P265, matches F5). IRAS InvoiceNow guidance assigns by issuance/posting date. Engineering cannot resolve a regime interpretation. | Reasoned |
| **Applicability/cohort decision (H02)** | **OPEN/PARTIAL.** No per-org mandate-cohort or exclusion engine (phasing 2025–2031; reverse-charge, deemed, exempt, import permits). Non-mandated populations can read OVERDUE. Mitigated by honest `OVERDUE_NEVER_SUBMITTED` display; not yet by cohort-aware status. | Reasoned |

---

## 7. Prior eight-report reconciliation (2026-12-20_1…8 → HEAD)

| Report | Headline findings then | Disposition now | Evidence |
|---|---|---|---|
| _1 | GST-01 (out-of-scope blocks filing), GST-02 (stale manual deadline), UI-01 (false all-clear), FIN-01 (journal overstates cash), DB-01 (reversal attribution), GST-03 (UTC date) | **All six fixed** (F01, F05, F06, F02, F10, F03) | §4 E08/E10 live; §6 source pins |
| _2 (LSG26) | H01 period basis; H02/H03 mandate+exclusions; H04 UTC edge; H05 dev posture + signing key; H06 manual immutability; M01 provenance; M02 MFA race; M05 retention | H01, H02/H03-equivalent, H05 remain open; H04, H06, M01, M02, M05 **fixed** | H01/H02→§8 H01/H02; H05→§8 C01 |
| _3 (CRIT-01/02, HIGH-01…04) | CRIT-01 `apply_p243` zero-DDL; CRIT-02 JWT fallback; HIGH-01 OS/OP 500; HIGH-02 REFUND math; HIGH-03 rung stamps; HIGH-04 dev posture | HIGH-01, HIGH-02, HIGH-03(p244), CRIT-01-class **fixed**; CRIT-02/HIGH-04 persist as **sandbox posture** (C01) | F01/F02/F09; E02–E06 |
| _4 (LSG24) | C01 secrets; H01–H05 GST/settlement/migration/tax-code | Secrets→C01 (mirror scope); tax-code ZR/ES classification verified retained (P263); settlement/migration→F02/F09 | Source + E08 |
| _5 (R16) | C01 deployment; H01–H07 incl. MFA race + retention | Same pattern: engineering rows fixed, deployment rows persist as posture | §5, §8 |
| _6 | H01–H05 (filing block, quarter, stale deadline, all-clear, applicability), M01–M03 | H01→F01, H03→F05, H04→F06, M01→F10, M02→F02, M03→F03; H02 (quarter/basis)→H01 open; H05 (applicability)→H02 open | §6 |
| _7 (LSG27) | C01 signing fallback; H01 dev serving; H02 OS/OP CHECK; H03 tax-point; H04 cohort; H05 RC-excluded; H06 UTC; H07 manual deadline; H08 no correction; H09 journal cash | H02→F01, H06→F03, H07→F05, H08→F04, H09→F02; C01/H01→C01; H03→H01; H04/H05→H02 | §§4–6 |
| _8 | v1.2.81→v1.2.89 schema + migration-script audit; 7-report reconciliation | Schema lineage re-verified through v1.2.96 (§3); prior reconciliations confirmed, extended by this report | §3 |

**No previously-fixed finding was found regressed.** The P274 commit message's claim ("convergence wave closes…") is substantiated at source and, for the live-reachable subset, on the mirror.

---

## 8. Current findings register (ordered by severity)

### Critical

- **C01 — Public mirror is a development deployment (sandbox-acknowledged; production blocker). Verified live.**
  Location: `https://ledgersg.jesspete.shop/` (E02), `https://ledgersg-api.jesspete.shop/` (E03–E06). Evidence: Turbopack HMR chunks in served HTML; Django URLconf on 404 (`DEBUG=True`); `/admin/login/` 200; plaintext-HTTP 200; `refresh_token` without `Secure`. Impact: information disclosure + admin brute-force surface + session-theft over cleartext on any hostile network. Why not two findings: single root cause (dev profile serves the mirror), single remediation (serve `production.py` profile, unique secrets, `SECURE_SSL_REDIRECT`, `Secure` cookies, admin IP-allowlist or VPN-only, prod Next build). The repo already contains the secure profile — this is a deployment-selection issue. Confidence: **Verified**. Severity stays Critical because any production cutover without this step is unsafe, even though the sandbox posture is owner-acknowledged.

### High

- **H01 — InvoiceNow coverage period basis follows the F5 tax-point rule, not the IRAS transaction-date rule. Reasoned at source.**
  Location: `coverage_service.py:379–393, 644–668` (`COALESCE(tax_point_date, document_date)`). Impact: documents can fall in the wrong InvoiceNow quarter vs IRAS's issuance/posting-date assignment; early/late submission judgments shift. Remediation: tax-counsel ruling; if IRAS basis prevails, add a separate `transaction_period` basis for coverage while keeping tax-point for F5 (dual-basis, explicitly labelled). Do not silently re-point the existing basis — F5 tie-out depends on it.
- **H02 — No per-organisation applicability/cohort decision drives coverage status. Reasoned at source.**
  Location: coverage build/position (no cohort gate observed). Impact: not-yet-mandated orgs (phase-in to 2031) and excluded flows (reverse-charge, deemed supplies, exempt financial/DPT, import permits) can read OVERDUE. Remediation: `organisation`/settings-level cohort + exclusion-rule table, exclusion-aware status (e.g. `NOT_APPLICABLE`, `EXCLUDED_<basis>`) distinct from `OVERDUE_NEVER_SUBMITTED`. Genuinely new scope — schedule, don't hotfix.

### Medium

- **M01 — Rung-stamp provenance tail.** `apply_p244` fixed (explicit `--rung-version`); confirm `apply_p251` and all future rung scripts carry the same explicit pin + fail-closed stamp. Small, mechanical.
- **M02 — Settlement UX on pre-filing returns.** The E09 typed refusal is correct; consider linking the message to the file action in the web UI so demo users don't read it as an error.
- **M03 — Coverage-rebuild scale evidence stops at 10k docs (3.67 s, P283).** Adequate headroom vs the 60 s ceiling; re-measure at 100k before claiming scale-complete.

### Low / Informational

- **L01 — `refresh_token` / `session_hint` missing `Secure` (and `session_hint` not HttpOnly).** One-line cookie-attribute fix in the login view; verify behind the HTTPS-only production profile.
- **L02 — Hardening nits:** HSTS preload, CSP `connect-src` already parameterized per the P199 note — re-verify after any production cutover.
- **I01 — Org-scoped GST routing is correct but undiscoverable** (`/api/v1/<org>/…` vs unscoped 404-with-URLconf). The API guide documents it; the DEBUG 404 page accidentally documents it too — the latter goes away with C01.
- **I02 — Audit-report proliferation** (60+ reports in `docs/`) is becoming its own discoverability problem; consider a `docs/AUDIT_INDEX.md` rolling register.
- **I03 — Claims-registry discipline is exemplary** and should be preserved: every load-bearing README claim maps to an executable gate.

---

## 9. Prioritized remediation plan

**P0 (before any production/statutory reliance):** C01 — cut the mirror (or any prod candidate) to `production.py` + unique ≥50-char secrets + `Secure` cookies + HTTPS-only + non-public admin + prod Next build; rotate any secret ever published in `docker/` docs; re-run §4 ledger against the prod candidate.
**P1 (regulatory truth):** H01 + H02 — tax-counsel rulings first, then dual-basis period + cohort/exclusion engine with fresh TDD rows; IRAS myTax-submission ADR (`docs/ADR-P154`) already scopes the submission boundary — extend it, don't duplicate it.
**P2 (hygiene):** M01 (pin audit across rung scripts), L01/L02 (cookie/header sweep), I02 (audit index).
**Exact verification commands** (run on a PG17/Docker host):
`pytest apps/backend -q` (expect 4807/0F) · `npm run test --prefix apps/web` (expect 1381) · `curl -sk https://<prod-candidate>/health/` · `curl -sk -o /dev/null -w '%{http_code}' https://<prod-candidate>/admin/login/` (expect 404/403, never 200 with DEBUG body) · `curl -s -o /dev/null -w '%{http_code}' http://<prod-candidate>/health/` (expect 301/308, never 200).

---

## 10. Verification ledger & confidence summary

Executed (§4, all Verified) vs source-verified (schema diff, MFA, GST, stamps — Verified at source) vs Reasoned (regulatory readings, un-re-run suites) vs Assumed (manifest counts) vs Unverifiable-here (00:00–08:00 SGT live edge, JWT exploitability, fresh-boot migration). Anything in this report stated without a tag is Verified; all else is tagged inline. No guardrail was weakened to reach any conclusion; no destructive probe was executed against the live mirror.

*Delivered 2026-12-21. Method: Mode C audit → Mode A presentation build. Assumptions stated in §2.3. Limitations: suite re-execution, legal interpretation, and exploit demonstration require the owner's host, counsel, and authorisation respectively.*
