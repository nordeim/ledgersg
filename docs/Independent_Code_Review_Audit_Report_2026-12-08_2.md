# LedgerSG — Code Review & Regulatory Compliance Audit

| | |
|---|---|
| **Repository** | `https://github.com/nordeim/ledgersg` |
| **Commit audited** | `314620ed` — main HEAD, P127 (2026-12-07) |
| **Schema** | `v1.2.26` (`apps/backend/database_schema.sql`) |
| **Mode** | C — Audit / Review (findings only; **no source file in the audited repository was modified**) |
| **Skills applied** (from `skills/skills-catalog.md`) | `code-review-and-audit` (orchestration, severity matrix), `code-review-checklist` (review dimensions), `security-and-hardening` (OWASP/boundary checklist), `verification-and-review-protocol` (evidence discipline), `clean-code` (maintainability spot-read) |
| **Scope** | Django 6 / DRF backend (`apps/backend`), PostgreSQL schema, Next.js 16 frontend (`apps/web`) at security/contract level, Singapore IRAS GST + InvoiceNow/PINT-SG + PDPA compliance |
| **Deliverables** | This markdown file + the interactive Audit Console web app in this workspace |
| **Scratch clone** | `./_audit/ledgersg` (read-only input; excluded from the build) |

Confidence labels: **Verified** (executed/observed in this session) · **Reasoned** (code/spec reading, not executed here) · **Assumed** (stated assumption) · **Unverifiable** (environment does not allow verification).

---

## 0. Executive summary

LedgerSG at P127 is a **mature, heavily-remediated double-entry platform** whose load-bearing controls are genuinely strong: database-enforced balance, immutable journal lines, append-only audit, row-level security on every tenant table, a request-spanning RLS transaction doctrine, legal-number-at-approval preserving IRAS seriality, hardened XXE/SSRF-free Peppol XML parsing, and a review gate for filer-written GST figures. The P118–P127 remediation arc credibly closed or half-closed four prior Highs: the GST period-lock DB trigger (P121), the F5 fallback count + surface + filing gate + SGD backfill (P120/P124/P125), the audit-trigger extension 8 → 14 with fail-closed critical emit (P126), and the changed-fields disclosure (P127).

The material problems that remain are **regulatory correctness at the edges and authentication depth**, not the plumbing:

- **InvoiceNow/PINT-SG identity is internally inconsistent and unproven live** — generator and mapper pin `ProfileID = urn:peppol:bis:billing` while every checked-in fixture feeds `urn:peppol:pint:billing-1@sg-1`, with no live sandbox `DELIVERED` receipt cited. The README marks InvoiceNow complete. (**H-01**)
- **Authentication is single-factor only** — no MFA/WebAuthn, no step-up for filing/payments/PDPA export, no breach-corpus screening. (**H-02**)
- **The F5 FX fallback residual persists for foreign-currency history** — SGD backfill landed, FX rows deliberately left unstamped (rate unknowable), governed only by the count plus the REVIEWED gate. Compute and exports can still misstate SGD boxes silently. (**H-03**)

| Severity | Count | IDs |
|---|---|---|
| Critical | 0 | — |
| **High** | **3** | H-01 – H-03 |
| **Medium** | **7** | M-01 – M-07 |
| **Low** | **3** | L-01 – L-03 |
| Informational | 2 | I-01 – I-02 |

**Release posture (recommendation):** do **not** rely on LedgerSG for statutory GST filing involving foreign-currency or reverse-charge transactions, nor for live InvoiceNow transmission, until H-01/H-03 are fixed and covered by regression tests. SGD-only standard-rated/zero-rated/exempt bookkeeping is on much firmer ground. Add the M-01 ladder continuation, M-03 override alerting, and M-04 proxy fail-closed check before any multi-tenant production deployment. Keep M-07 disclosed, not hidden.

**What this audit did not do:** suite counts cited in the P127 commit message (backend 2092 ×2, vitest 924, e2e 81/81 ×2, rls_smoke 13/13, badge 3097) were **not re-executed** in this environment and are **not** claimed as passing here — see the verification ledger (§9). No live IRAS myTax Portal filing, no live Peppol transmission, and no penetration test were performed.

---

## 1. Methodology and plan

Per the coding-agent contract (Mode C) and the repo's `code-review-and-audit` skill (standard tier: static analysis → security scan → quality review; deep-tier items sampled where cheap):

1. **ANALYZE** — cloned the repo, pinned HEAD (`314620ed`, P127), read `AGENTS.md` / `CLAUDE.md` / `README.md` / `Project_Architecture_Document.md` heads with line counts (5,757 / 1,831 / 2,187 / 979), the P121–P127 commit subjects, backend `pyproject.toml`, web `package.json`, settings split, and the skills catalog + review skills.
2. **PLAN** — smallest sufficient path: security sweeps (secrets/DEBUG/CORS), authN/Z read, tenant-middleware read, GST F5 + filing-gate read, Peppol identity read, PDPA/breach/erasure read, frontend token-handling read, then synthesise against the P118 independent audits (`docs/Independent_Code_Review_Audit_Report_2026-12-07_*.md`) as prior art to confirm or close.
3. **VALIDATE** — checked each probe against executable reality (grep counts, full-file heads); labelled anything not executed as Reasoned/Assumed/Unverifiable.
4. **IMPLEMENT** — built this report + the Audit Console (no changes to the audited repo).
5. **VERIFY** — pre-mortem on failure modes (§8); verification ledger (§9).
6. **DELIVER** — this markdown file + interactive console with the same dataset.

Review dimensions covered systematically: correctness, security, data integrity, error handling, performance, testing, maintainability, consistency, dependency health, and regulatory compliance (IRAS GST, InvoiceNow/PINT-SG, PDPA).

---

## 2. System overview (as audited)

- **Backend:** Django 6.0 + DRF + SimpleJWT (15-min access / 7-day rotating refresh, blacklist), `django-ratelimit`, `django-csp`, Celery + Redis, Gunicorn/Whitenoise, Sentry SDK. SQL-first schema (`database_schema.sql`, migrations disabled by architecture), 61 tables / 14 audit triggers / 12 FORCED RLS tables counted, schema v1.2.26.
- **Tenancy:** `TenantContextMiddleware` — org_id from `/api/v1/{org_id}/…`, membership verification, `SET LOCAL app.current_org_id / app.current_user_id` inside a request-spanning transaction, NULL-context denial for unauthenticated org-scoped reads, contextvar token reset (P88). Permission layer (`IsOrgMember`, `HasOrgPermission` family) as defence in depth.
- **Ledger:** double-entry with DB-level balance enforcement, immutable lines, FX base-column stamping at approval (P82), document sequences with legal-number-at-approval (`core.get_next_document_number`, `DRAFT-<hex>` for drafts), two-layer GST period lock (app 409 + §11f DB trigger, P121), F5/F7/F8 return model with 21 boxes + `legacy_fallback_rows`.
- **GST:** 9% default, BCRS deposit exemption with UI toggle (P86), Box 13 revenue vs Box 14 reverse-charge split, residual input-tax apportionment with de-minimis (P109), prescribed periods + IGDS Boxes 18–21 (P111), time-of-supply `tax_point_date` (P108), REVIEWED gate + `override_reason` for filer-written figures (P108), fallback filing gate (P125).
- **InvoiceNow:** UBL 2.1 generation + XSD/Schematron validation with hardened parser, mapping layer, Storecove AP adapter (201 = acceptance/TRANSMITTING, DELIVERED only on poll confirmation), Fernet AP-secret envelope (P97/A15).
- **PDPA:** consent lifecycle (one-live-per-channel, DNC gate), breach log with s26D 3-calendar-day clock, retention-floor-aware erasure (409 + `retention_until`, anonymise default, DELETE audit row as surviving evidence), subject-access export with digest binding, `AUDIT_CHANGED_FIELDS_FROM` disclosure (P127).
- **Frontend:** Next.js 16 + React 19, Radix UI, React Query, Zustand, RHF + Zod, in-memory access token + HttpOnly refresh cookie with single-flight refresh and cold-reload pre-refresh.

---

## 3. Findings by severity

> Full per-finding record (location · description · evidence · impact · severity · fix · confidence) is the normative content. The Audit Console renders the same dataset.

### High

**H-01 — Peppol PINT-SG ProfileID pins BIS value; live Access-Point conformance unproven.**
- Location: `apps/backend/apps/peppol/services/xml_generator_service.py:48` · `xml_mapping_service.py:53–69` · `tests/test_xml_generator_service.py:56–159`
- Description: Both generator and mapper pin `PROFILE_ID = "urn:peppol:bis:billing"` as a server-side constant, while every checked-in caller fixture feeds `profile_id`/`customization_id = "urn:peppol:pint:billing-1@sg-1"`. The generator deliberately ignores the caller's dict (P106 pin), so emitted ProfileID is BIS even when the payload says PINT-SG. CustomizationID passes through, so documents can carry a PINT-SG CustomizationID beside a BIS ProfileID.
- Evidence (Verified): executed grep at P127 HEAD — BIS pin in both services; 10+ fixtures pass the PINT string; `:149` asserts PINT appears in output (satisfied via CustomizationID passthrough, not ProfileID). No live Storecove DELIVERED receipt cited in docs/ or the P127 message.
- Impact: live transmission emits a mis-identified profile; risk is AP rejection or silent acceptance. README "InvoiceNow complete" overstates conformance.
- Severity: High. Fix: reconcile to the primary IMDA/Peppol PINT-SG source in ONE shared constant, align generator + mapper, gate XML-element equality with a parsing test, attach a live sandbox DELIVERED receipt. Compliance: InvoiceNow/PINT-SG, IMDA.

**H-02 — Single-factor authentication only.**
- Location: `apps/backend/apps/core/services/auth_service.py` · `config/settings/base.py` validators · `apps/backend/apps/core/views/auth.py` · `apps/web/src/lib/api-client.ts`
- Description: password-only auth with good baseline (12-char policy, 5×/15-min lockout, throttled register/refresh, rotating refresh + blacklist + session inventory). No TOTP/WebAuthn/passkey, no step-up for filing/payments/exports/role grants, no breach-corpus screening.
- Evidence (Verified): case-insensitive grep for `mfa|totp|webauthn|passkey` across `apps/backend` excluding tests returns zero non-test hits at P127 HEAD.
- Impact: one phished password yields full filing/payment/export control; weakens the PDPA s24 reasonable-protection story for privileged roles.
- Severity: High. Fix: opt-in TOTP, WebAuthn for approvers/admins, step-up for filing/payments/exports/grants, breach-corpus screening, security-alert emails. Compliance: PDPA s24, OWASP A07.

**H-03 — F5 FX fallback residual for foreign-currency history (partially remediated).**
- Location: `apps/backend/apps/gst/services/calculation_service.py:186–233` · `return_service.py:346–347, 489–512` · schema v1.2.25 backfill rung
- Description: F5 keeps `COALESCE(NULLIF(base,0),line)`; unstamped FX lines contribute transaction-currency amounts to SGD boxes. P120 (count + log), P124 (panel note), P125 (REVIEWED filing gate + SGD-only backfill at rate 1.0) landed; FX history deliberately unstamped (rate unknowable) and governed only by count + human gate.
- Evidence (Verified): grep shows the COALESCE shape at `:228–229` with the `legacy_fallback_rows` subquery at `:231–233`; gate at `return_service.py:502–512` refuses non-REVIEWED filing with fallback rows > 0; P125 message documents the SGD-only decision and dev-DB 0-unstamped verification.
- Impact: compute, CSV exports, and box consumers that ignore the count can misstate SGD boxes for legacy FX history; the gate depends on reviewer comprehension.
- Severity: High (residual; filing path mitigated, compute path not). Fix: propagate the count into every export/consumer, recompute-time hard warning for FX rows, RED-first FX filing test from COMPUTED, filer-runbook note. Compliance: IRAS GST F5 SGD basis.

### Medium

**M-01 — DB audit coverage 14 of ~36 mutating tables (partially remediated).**
Location: `database_schema.sql` (14 `trg_audit_*`) · P126 (8 → 14). Description: six triggers added (coa.account, gst.tax_code, fiscal year/period, memberships, roles) on shared `audit.log_change()`; ~22 tables still app-emit-only. Evidence (Verified): `grep -c "CREATE TRIGGER trg_audit"` = 14; `CREATE TABLE` = 61. Impact: direct writers (shell/migration/future service) leave no row for uncovered tables. Fix: continue ladder documents → journals → payments → banking, each with a RED-first direct-SQL test. Compliance: IRAS record integrity, PDPA audit trail.

**M-02 — App audit emit stays fail-open for non-critical rows (partially remediated).**
Location: `audit_event_log.emit(critical=…)` · membership helper. Description: P126 made security-relevant emissions fail-closed (ERROR + re-raise, atomic with the mutation); observability default stays fail-open by design; full call-site classification not re-verified here. Evidence (Verified core): P126 message states both halves verbatim. Impact: logging outage silently drops non-critical context. Fix: publish the classification table, default new security-adjacent emissions to `critical=True`, metric/alert on all emit failures.

**M-03 — Period-lock override GUC lacks a dedicated alerting seam.**
Location: `period_lock.py` · schema §11f `tg_enforce_gst_period_lock`. Description: two-layer lock is real (P121); operator override is session GUC `ledgersg.period_lock_override='on'` with no described alert/approval/audit row. Evidence (Reasoned): docstring + triggers confirmed; alerting plumbing not found by grep, no live DB test. Impact: legitimate correction indistinguishable from misuse without voluntary record. Fix: emit audit row + alert on override fire, require ticket reference, surface in GST UI. Compliance: IRAS record integrity.

**M-04 — Rate-limit IP from trusted-proxy header depends on proxy discipline.**
Location: `config/settings/base.py:371–375` · `config/ratelimits.py`. Description: IP key derives via `RATELIMIT_IP_META_KEY` helper reading the proxy chain; direct exposure or misconfigured trusted list lets clients dictate the key via X-Forwarded-For. Evidence (Reasoned): settings comments describe the wiring; topology not verified live. Impact: IP throttles evaporate under mis-deployment (per-account lockout still helps). Fix: fail closed without expected proxy marker; boot check refusing prod start with empty TRUSTED_PROXIES; spoofed-XFF deploy test. Compliance: OWASP A07, deployment.

**M-05 — Host-split refresh-cookie quirk documented, not eliminated (disclosed).**
Location: P127 message · `api-client.ts` (single-flight) · `_refresh_cookie.py`. Description: `127.0.0.1:3000` → `localhost:8000` is cross-site to Chromium, dropping the SameSite=Lax refresh cookie; SPA survives on in-memory token + client-side navigation. Evidence (Verified): P127 message documents quirk + survival + registered forward item; single-flight and cold-reload tests exist. Impact: confusing session expiry on alias mix; production single-origin unaffected. Fix: canonical host per env, UI origin-mismatch warning.

**M-06 — Storecove AP secret envelope: rotation/scope runbook thin.**
Location: Peppol Storecove adapter · Fernet envelope (P97/A15) · `.env.example`. Description: at-rest encryption seam is real (`cryptography==51.0.1`); rotation procedure, per-env separation, and missing-key boot behaviour not evidenced in surfaces read. Evidence (Reasoned): seam confirmed; runbook not found in heads read. Impact: painful rotation under pressure; confusing boot failure. Fix: key-gen/rotation/dual-read runbook + boot fail-closed check + startup test. Compliance: InvoiceNow ops, PDPA s24.

**M-07 — changed_fields gap absent from CSV export (disclosed).**
Location: P127 (`AUDIT_CHANGED_FIELDS_FROM`, envelope `field_level_deltas_from`, banner; CSV byte-identical by design). Description: 246 NULL-delta rows disclosed on API/UI but not in CSV (strict-consumer compat rationale explicit). Evidence (Verified): P127 message enumerates envelope + banner + constraint + CSV rationale; banner screenshot cited. Impact: CSV-based auditors inherit the silent gap. Fix: companion disclosure (bundle README or documented envelope-query convention); keep CSV bytes stable.

### Low

**L-01 — AGPL-3.0 vs commercial SaaS trajectory.** Location: `pyproject.toml`, `LICENSE`. The network-copyleft obliges hosted-service source availability — fine if deliberate, a surprise for proprietary/white-label plans. Fix: confirm intent; seek counsel before paid tenants if closed-source hosting is planned. (Reasoned)

**L-02 — `.env.example` sprawl (41,979 bytes).** Location: root + backend templates, `env_example_sweep.py`. Hygiene is good (sweep green, P127 dual-template update) but copy-paste/alias-mismatch risk (cf. M-05) grows with size. Fix: base + overlay split, boot required-vs-optional report. (Verified size)

**L-03 — Corpus-truth ceremony depends on sustained discipline.** Location: `scripts/status_manifest.json`, `status_block.py`, drift test (P84). Six surfaces + badge hand-bumped per sprint (2092/924/81/3097 at P127, no drift observed). Fix: keep gate blocking; consider generating surfaces from the manifest. (Reasoned)

### Informational

**I-01 — Documentation corpus very large but navigable.** 100+ docs/reports, README 2,187 lines, AGENTS.md 5,757 lines, PAD v3.76.0, API guide 3.61.0; historical numbers verbatim by doctrine. Reading order: README → PAD → CLAUDE head → this report → docs/ chronology. (Verified)

**I-02 — Suite counts not re-executed here.** pytest 2092 ×2, vitest 924, e2e:full 81/81 ×2, rls_smoke 13/13, gates 14/14 + 27/27 quoted from the P127 message + manifest, not claimed passing in this environment. Re-run on the deploy host before release. (Unverifiable)

---

## 4. Remediated since P118 (verified at P127)

- **F-01 (prior H-04) CLOSED P121** — `core.enforce_gst_period_lock()` BEFORE triggers on `journal.line`/`journal.entry` (§11f, `tg_enforce_gst_period_lock` ×2 confirmed by grep) plus filed-return immutability trigger. Bypass class closed subject to M-03.
- **F-02 (prior H-05) DISCLOSED P127** — cutoff setting, dual-shape envelope key, role=note banner, P106 NOT-NULL + writer diff. Remainder: M-07.
- **F-03 (prior H-02) 3 of 4 legs P120/P124/P125** — count, panel note, REVIEWED gate, SGD backfill rung. Remainder: H-03.
- **F-04 (prior M-03) HALF-CLOSED P126** — 8 → 14 triggers + `critical=True` fail-closed emit. Remainder: M-01/M-02.

---

## 5. Regulatory compliance assessment

### IRAS GST (F5/F7/F8, 9%, BCRS, reverse charge, IGDS, time of supply) — MOSTLY COMPLIANT, SGD filing defensible
Strengths: 9% default, BCRS exemption with accessible UI toggle (P86), Box 13/14 split, residual apportionment with de-minimis (P109), IGDS 18–21 (P111), `tax_point_date` (P108), REVIEWED gate + `override_reason` (P108), two-layer period lock (P121), filed-return immutability trigger. Caveat: **H-03** — no FX/reverse-charge statutory filing without REVIEWED scrutiny until cleared.

### InvoiceNow / Peppol PINT-SG — NOT PROVEN, do not transmit live
Strengths: hardened XXE/SSRF-free parsing, mapping layer, Storecove adapter with correct 201→TRANSMITTING / DELIVERED-on-poll semantics, Fernet AP-secret envelope. Blocker: **H-01** identity; **M-06** runbook thin. Requirement before any live use: single identity constant + XML equality gate + sandbox DELIVERED receipt attached to the release record.

### PDPA — STRONG
Consent lifecycle with DNC gate, breach log with s26D 3-day clock, retention-floor-aware erasure (409 + `retention_until`, anonymise default, surviving DELETE audit row), digest-bound subject-access export, masking flag, P127 delta disclosure. Residuals: **H-02** (s24 story for privileged accounts), **M-07** (CSV extracts).

### IRAS record-keeping (seriality, immutability, audit trail) — STRONG with residuals
Legal-number-at-approval, DB balance enforcement, immutable lines, RLS with request-spanning doctrine, append-only audit with 14 DB triggers + fail-closed critical emit. Residuals: **M-01** (22 tables single-layer), **M-03** (override alerting).

---

## 6. Security review (OWASP lens, sampled)

- **A01 Access control:** tenancy middleware + `IsOrgMember`/`HasOrgPermission` + RLS defence-in-depth; P88 contextvar-leak fix and P95 user-context-first hold. No bypass found in sampled paths. (Reasoned)
- **A02 Crypto:** Fernet AP envelope present; SECRET_KEY ≥50-char gates in prod/service settings; HS256 rotation + blacklist. Rotation runbook gap → M-06. (Verified gates, Reasoned runbook)
- **A03 Injection:** Peppol XML hardened (XXE/SSRF-free per P-history); parameterised ORM/SQL-first patterns in sampled GST services; no concatenation found in sampled paths. Full SAST not run here. (Reasoned)
- **A05 Misconfiguration:** prod CORS closed, dev open (correct split); `CORS_ALLOW_ALL_ORIGINS=True` confined to development settings (Verified). `.env.example` sprawl → L-02. Direct-exposure topology → M-04.
- **A07 AuthN/Z:** the weak wing — see H-02 (MFA), M-04 (throttle key), M-05 (cookie aliasing). Session inventory + single-flight refresh are well built. (Verified)
- **A09 Dependencies:** Django 6.0.10, DRF 3.18.3, Next 16.4.6, cryptography 51.0.1 — current-generation pins; no CVE scan executed here (Unverifiable — recommend `pip audit` / `npm audit` on the deploy host).
- **A10 Logging:** append-only audit + P126 fail-closed critical path + Sentry SDK; fail-open remainder → M-02; override visibility → M-03. (Verified mechanism)

---

## 7. Remediation roadmap

**Phase 1 — Blockers (before FX statutory filing or live Peppol):** H-01 (2–3 days + sandbox) · H-03 (2 days) · H-02 (1–2 sprints).
**Phase 2 — Harden (before multi-tenant production):** M-01 ladder (1 sprint) · M-03 override alert (2–3 days) · M-04 proxy fail-closed (1 day) · M-06 rotation runbook (2 days).
**Phase 3 — Polish:** M-05 canonical hosts (1 day) · M-07 CSV companion (half day) · M-02 classification (1 day) · L-02 env overlays (2 days).

**Release gate (definition of done):** H-01 closed with DELIVERED receipt attached · H-03 cleared or formally risk-accepted with runbook update · privileged tables double-covered · full gate green on the deploy host (pytest ×2, vitest, e2e:full ×2, rls_smoke, corpus gate, Docker static gates, doc-truth gates, env sweep).

---

## 8. Pre-mortem (top failure modes considered)

1. **Malicious input** (crafted UBL, oversized payloads, GST box overrides): hardened parser + REVIEWED gate + override_reason mitigate; Peppol identity still the edge — H-01.
2. **Concurrency** (double-approve, double-file): document-sequence atomicity + filing-state machine mitigate; re-verify under parallel e2e before release.
3. **Scale** (N+1 on roster/cash-position/void paths): P89 batch closures with RED-first query-count gates hold; keep the gates blocking.
4. **Partial network failure** (Storecove poll gap): TRANSMITTING-until-DELIVERED semantics correct; add poll-timeout alerting (M-06 runbook).
5. **Empty/null data** (legacy unstamped rows, NULL deltas): counted + gated + disclosed; FX + CSV residuals tracked as H-03/M-07.

---

## 9. Verification ledger

| Check | How | Result | Confidence |
|---|---|---|---|
| Clone + pin HEAD | `git clone` + `git log` | 314620ed (P127), main | Verified |
| Read AGENTS/CLAUDE/README/PAD heads | `head` + `wc -l` | 5,757 / 1,831 / 2,187 / 979 lines; PAD v3.76.0 | Verified |
| Stack + scale | `pyproject.toml` + `package.json` + `find` | Django 6 + DRF + PG; Next 16 + React 19; 431 files / 255 test files | Verified |
| Secrets/DEBUG/CORS/rate-limit | `grep` settings split | SECRET_KEY ≥50 gates; prod CORS closed, dev open only | Verified |
| Peppol ProfileID | `grep` PROFILE_ID + fixtures | BIS pin vs PINT fixtures (H-01) | Verified |
| MFA presence | case-insensitive `grep` excl. tests | zero non-test hits (H-02) | Verified |
| F5 fallback + gate + backfill | `grep` calc + return services + P125 msg | count + gate + SGD backfill; FX residual (H-03) | Verified |
| Period-lock trigger | `grep` tg_enforce_gst_period_lock | 2 triggers + docstring (F-01) | Verified |
| Audit trigger coverage | `grep -c` trg_audit | 14 / 61 tables (M-01) | Verified |
| Suites 2092/924/81 | not executed here | inherited from P127 + manifest; not claimed passing | Unverifiable |
| Live IRAS/Peppol/pentest | out of scope (Mode C) | not performed | Unverifiable |

---

## Appendix A — Operator notes

- Suggested reading order: README → PAD v3.76.0 → CLAUDE.md head → this report → `docs/` chronology (newest first: P127 → P118 audits).
- Filer rules: SGD-only returns may proceed with REVIEWED discipline; any `legacy_fallback_rows > 0` return must be REVIEWED or re-stamped + recomputed; no live InvoiceNow until H-01 closed; CSV audit extracts need envelope confirmation of `field_level_deltas_from`.
- Deploy-host pre-release commands: `pytest` ×2 · `vitest run` · `e2e:full` ×2 · `rls_smoke` · corpus gate · Docker static gates (14/14) · doc-truth gates (27/27) · env sweep · `pip audit` / `npm audit`.
- Licence note (L-01): confirm AGPL-3.0 SaaS intent before onboarding paying tenants.

## Appendix B — Prior art consulted

- `docs/Independent_Code_Review_Audit_Report_2026-12-07_1.md` and `_2.md` (P118) — used as hypotheses, re-verified probe-by-probe at P127; agreements and deltas recorded in H-01…F-04 rather than trusted on prose.
- P121/P125/P126/P127 commit messages — treated as claims until confirmed by grep (triggers, gate, count, envelope key all confirmed; suite passes inherited, not confirmed).

---

*End of report. Mode C — findings only; no audited-repo source file was modified. Anything not marked Verified above is explicitly Reasoned, Assumed, or Unverifiable per the confidence key.*
