# Session 312 — P151: The Structured Filing Declaration + the Filing Checklist UI

**Date:** 2026-12-09 · **Base:** `e476c358` (the user's session-311 record; P150 landed at `402e71c0`)
**Inputs:** the P150 plan's §3 forward register (the #1 lane) + audit report 2; the user's standing cycle (no new directive)
**Deliverable plan:** `docs/REMEDIATION_PLAN_2026-12-09_P151.md`

## 1. What this session was

The standing cycle: refresh (the user's `e476c358` carried `docs/session_311.md` — the record of my session-310/P150 work), baselines exact (pytest 2642, vitest 1013, mobile-nav 17/17 — verdict #110: no TailwindCSS v4 bug, translate PASS), then the register's #1 lane as P151 — **H-02 (the short-term fix) + M-02**, the structured filing declaration, closing both with one JSONB rung plus the H-02 phase-3 checklist UI. The schema rung **v1.2.40** (COLUMN-ONLY + a FUNCTION-BODY rider: the census unchanged at 39/129/34).

## 2. The two legs (TDD RED-first)

- **Leg A — the structured filing declaration (H-02 short-term + M-02):** `gst."return".filing_declaration` (JSONB), written once at the FILED transition: the 21 boxes as filed, the computed snapshot (pre-override) with its SHA-256 (the tamper evidence — recomputable by anyone from the declaration's own snapshot), the structured overrides array (`{box, computed, filed, reason, filer, at}` — M-02's own query surface for "all filings with Box 6 overrides > $X"), the myTax confirmation, and the amendments array (`amend_return` appends `{reason, filer, at, previous_status}`). The notes line is retained (display); the declaration is the receipt. The 8-test suite (the plain write, the hash verification, the structured overrides, the amendment append, the pre-rung fallback, the serializer surface, the rung pins).
- **Leg B — the filing checklist UI (the H-02 phase-3):** the P145 filing-confirmation dialog gains the three-step checklist — **transcribe** (the figures into the myTax Portal), **confirm** (the acknowledgement recorded here), **receipt** (the filed record keeps the computed-snapshot hash — the tamper evidence) — and the `FilingDeclarationCard` on the FILED row's expanded panel (the myTax confirmation, the truncated hash with the full value in the title, the override/amendment counts, the verification recipe). The 4-test vitest suite (the card's receipt render, the recipe disclosure, the quiet-when-null, the dialog's checklist).

## 3. The live finds + the notes

- **The immutability trigger again (the P149 lesson's mirror):** the `prevent_filed_return_mutation` trigger blocked the declaration write on the amendment transition — the amendment clause's sanctioned set gains `filing_declaration` (the FUNCTION-BODY rider; the structured amendments array rides the amendment's own write). The census stays 39/129/34.
- **The review gate's fixture shape:** the override-filing test must pass the REVIEWED transition first (the P108 gate — filer-written figures need review); the plain-filing tests ride COMPUTED.
- **The pre-rung row's honest simulation:** a direct `.update(filing_declaration=None)` on a FILED row violates the immutability trigger itself — the legacy-row test creates the pre-rung shape at INSERT (status FILED, no declaration) instead.
- **The P145 test-mock law (recurring):** the client-render test must mirror the P145 file's `useAuth` shape (`currentOrg` + `hasPermission`), not the raw membership form.
- **The disabled-File-button demo shape:** the demo book's first rows are DRAFT (the disabled shape) — the capture picks an enabled button.
- **The cwd drift:** the sandbox's working directory moves between the repo root / apps/backend / apps/web — every command now carries an explicit `cd` or absolute path.

## 4. The verification matrix

pytest **2650** (2642 + 8; ruff 0; mypy ratchet OK — 686/823, the +2 the new service code) · vitest **1017/1017** (1013 + 4) · tsc 0 · eslint 0 · e2e:full **86/86** (unchanged — the payment flow's fixture now writes a declaration; no new spec) · rls_smoke **13/13** (the restarted servers on the new code) · the corpus gate 4/4 (the manifest 2650/1017/86, badge **3753**) · the mobile-nav 17/17 (verdict #110: NO TailwindCSS v4 bug) · translate PASS · the screenshots (session 312: the canonical 8 at **1600-1607** + the sprint's own surface **1608** the filing checklist dialog) · the API guide **3.84.0** + the P151 addendum (the declaration block + the SHA-256 verification recipe) · both posters · the CHANGELOG 3.84.0 · the DEPLOYMENT §13 v1.2.40 ladder row · `docs/session_312.md` + the worklog entry. `.env.example` unchanged (no new config knobs).

## 5. The forward register (P152 candidates)

The P151 plan's §3: **H-03** (DNC parity CI) · **M-04** (F7 assist) · **M-05** (parity CI) · **M-06** (the corpus gauge); the myTax integration ADR (the H-02 medium-term); M-03 (the email-verification gate on invitation claims).
