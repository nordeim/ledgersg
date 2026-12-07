# Remediation Plan — P117: the token-theft runbook + the honest
# blast-radius mandate (R2-M-03's two legs)

> **Date:** 2026-12-07 · **Sprint:** P117 · **Session:** 258
> **Source register:** audit 2
> (`docs/Independent_Code_Review_Audit_Report_2026-12-06_2.md`),
> finding **M-03**, re-validated against the **P116-remediated**
> codebase BEFORE this plan was written (HEAD `983543c6`).
>
> **Baseline reproduced before any change:** backend **1943 ×2**
> (55.10s / 48.05s) · vitest **920/920** · tsc 0 · mobile-nav
> **17/17 — the 60th consecutive verdict: NO TailwindCSS v4
> bug** · the stack live (PG 17 :5432, Redis :6379 PONG, backend
> :8000 login 200, web :3000 307, test DB 37 domain tables). The
> workspace survived with its processes — the seventh consecutive
> session.

## 0. The validation ledger

### The finding (audit 2, M-03, verbatim)

> **M-03 — Medium — access token in JS memory (15-min XSS
> window) — scope the mandate.** Refresh-in-HttpOnly-cookie
> design is correct; access token is necessarily in memory. Zero
> `dangerouslySetInnerHTML`, retired `localStorage` JWT (Verified
> static). Docs should state refresh-vs-access blast radius
> honestly. · Impact: Overstated XSS immunity. · Recommendation:
> **"Reword mandate; add token-theft runbook; keep enforced CSP
> (+ Trusted Types/DOMPurify if HTML notes ever render)."** ·
> Confidence: Reasoned · **Status: Accepted risk**

### Re-validation against the P116 tree (this session) — the
### honest state, leg by leg

1. **The "keep enforced CSP" leg — ALREADY true and pinned.**
   The CSP is enforced (P97/A15 — the report-only row was stale)
   + the P106 report-endpoint hardening (the 8 KB cap + the
   whitelisted log subset), verified in README's security table.
   The Trusted-Types/DOMPurify sub-leg is conditional ("if HTML
   notes ever render") and no HTML rendering surface exists —
   zero `dangerouslySetInnerHTML` (the audit's own static
   verification). No action; the runbook will carry the
   tripwire note.

2. **The "reword mandate" leg — THE REAL GAP (doc leg).** The
   docs state the *design* everywhere (README:571 "the access
   token is in-memory ONLY (the zero-JWT-exposure mandate)",
   README:1092 the HttpOnly-cookie session design, the P56
   cold-reload note in the Architecture doc) but **no surface
   states the blast radius the audit asks for**: what an
   XSS-class compromise of the in-memory access token actually
   grants (≤15 min of API access, scoped to the org roles the
   token carries) versus what refresh-cookie theft grants (the
   7-day session — rotation-bound, revocable). The mandate's
   name ("zero-JWT-exposure") itself overstates: the exposure
   is zero *at rest* (no storage), not zero in flight. This is
   exactly the audit's "overstated XSS immunity" impact.

3. **The "token-theft runbook" leg — THE REAL GAP (doc leg).**
   No token-theft runbook exists. The grep for "runbook" finds
   only ops runbooks (the rootless-PG skill, the sandbox §9
   recovery rows). Yet the P105 session-revocation surface the
   runbook needs is fully built and pinned:
   `GET /api/v1/auth/sessions/` (the caller's own active
   sessions, `is_current` derived from the HttpOnly cookie's
   jti), `POST /api/v1/auth/sessions/<jti>/` (the single-session
   revoke), `POST /api/v1/auth/logout/` (revokes EVERY
   outstanding refresh token server-side — auth.py:275), the
   password-change revocation (auth.py:444), and the P105
   rotation `outstand()` contract. The runbook wires the
   documented incident procedure to these live endpoints.

**Also re-validated this session (the neighboring findings, so
the register stays honest):**

- **M-08 (prescribed periods / F7 / F8 / Boxes 18-21)** —
  closed by P111: the offset arithmetic
  (`gst_prescribed_offset_months`, return_service.py:122-161),
  the F7 request path (return_service.py:600+, the $3,000/5%
  concession thresholds + the 14-day issue window), the F8
  final-return path (return_service.py:665+, the last-registration
  segment + the $10,000 assets rule), the IGDS gate
  (serializers.py:310-342, the boxes block's applicability).
  All four legs verified in code this session. No action.
- **The forward register's non-executable items** — the live
  Docker build proof (no daemon in this sandbox), the PINT-SG
  official artefacts + live AP round-trip (external), the IRAS
  API filing (external), M-06's doc-corpus archival (the
  deliberate multi-sprint surface — README 435 KB / worklog
  614 KB / AGENTS 355 KB / CLAUDE 179 KB / 594 docs/ files).
  Registered forward.

## 1. The design

**A. The runbook (`docs/TOKEN_THEFT_RUNBOOK.md`, NEW).** The
operator-facing incident procedure for suspected token theft,
wired to the real endpoints:
- **The triage table**: which artifact was stolen (access
  token / refresh cookie / both / neither) × the blast radius
  (≤15 min org-scoped API access / the 7-day session / …) ×
  the immediate action.
- **The response ladder** (per artifact): access-token-only →
  wait-out + monitor (the 15-min expiry is the containment);
  refresh-cookie → logout-all (revokes every outstanding
  token) OR per-jti revoke via the sessions console; both →
  password change (revokes everything + resets
  `password_changed_at`); ongoing XSS suspicion → the CSP
  report endpoint's evidence (the P106 8 KB cap subset).
- **The detection surfaces**: the audit event log (LOGIN /
  LOGOUT / session emissions), the sessions console's
  `is_current` derivation, the CSP report sink.
- **The tripwires**: the Trusted-Types/DOMPurify condition —
  the day any HTML-notes rendering surface ships, the CSP leg
  gains the enforced directive (the audit's own conditional).

**B. The mandate reword (README + Architecture doc + the
sandbox skill).** The claim sites gain the honest blast-radius
statement: the zero-JWT-exposure mandate is zero-exposure *at
rest*; the in-memory access token carries a ≤15-minute
org-scoped window; the HttpOnly refresh cookie is the
longer-lived artifact and its theft is the response-ladder's
escalation trigger; the runbook is the operator's map. The
README's security table gains the row (M-03 — the honest
blast-radius statement + the runbook link).

**C. The gate pins (`tests/security/test_token_theft_runbook_p117.py`,
~6 tests).** The P102 doc-truth precedent applied to the
runbook + the reword:
- the runbook exists and names the four response actions with
  their live endpoint paths (sessions/, sessions/<jti>/,
  logout/, password change);
- the triage table's blast-radius rows carry the two numbers
  (the 15-minute access window, the 7-day session);
- the runbook's tripwire names the Trusted-Types condition;
- the README security table carries the M-03 row + the runbook
  link;
- the README/architecture claim sites state "at rest" (the
  honest scope) — the reword's exact word;
- the runbook's endpoint paths match the live urlconf (the
  auth.py routes — pinned against drift).

## 2. The work items (TDD, RED-first)

- **A1 —** `tests/security/test_token_theft_runbook_p117.py`
  (NEW, ~6 tests) — the RED pins.
- **A2 —** `docs/TOKEN_THEFT_RUNBOOK.md` (NEW) — the runbook.
- **A3 —** the mandate rewords: README (the security-table row
  + the claim-site notes), Architecture doc, the sandbox skill.
- **A4 —** the plan-validation pass (re-read the runbook
  against the live endpoints + the audit's recommendation).

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (1943+6) · vitest 920 · tsc 0 · eslint 0 · ruff 0
· mypy ratchet 690/823 · **e2e:full 81/81 via the runner** (NOT
concurrent with pytest) · rls_smoke 13/13 · the corpus gate
(manifest bumped FIRST) · the Docker static gates 51/51 · the
env sweep zero drift · the mobile-nav probe (the 61st verdict) ·
the screenshots (the canonical session-258 set) pixel-verified ·
the runbook's endpoint paths live-verified against the running
backend (curl the sessions surface with a minted token).

## 4. Registered forward (deliberately not executed)

The live Docker build-and-boot proof (daemon-equipped host) ·
the PINT-SG official artefact vendoring + the live AP
round-trip (R1-M-06) · **M-06 (the doc-corpus archival refactor
— the multi-sprint surface)** · the F7 annual-consolidation
mode* · the F8 straddling-supplies computation* · IRAS API
filing integration · F-13. (*The statutory F7/F8 *generation*
paths shipped in P111; the forward items are the extended
modes the audit's fix list mentioned as future work.)
