# P112 — Session 248 Final Report (pushed to main @ fe9fd4dd)

## What was delivered

**P112: The Typed-Handler Narrowing Batch** (R2-M-01 — the audits' largest open hygiene item), executed TDD RED-first (9 backend tests), pushed as 2 commits (`1a8b52cf` feat + `fe9fd4dd` docs) via the SSH wrapper to `git@github.com:nordeim/ledgersg.git` (remote verified @ fe9fd4dd == HEAD, working tree clean, operator key shredded).

### The real defect found and fixed
**The auth error-text leak.** `refresh_access_token` caught bare `Exception` at four sites and re-raised `ValidationError(f"Invalid refresh token: {str(e)}")` — SimpleJWT's own text ("Token is invalid", token-structure hints) leaked into the API response body. Now:
- The token seams catch the typed `TokenError` with a FIXED client message: `"Invalid or expired refresh token."` (malformed/expired) and `"Refresh token has been revoked."` (blacklisted — the constructor's `check_blacklist` raises `TokenError` itself, so the handler distinguishes it by reason)
- The `from e` chain keeps the root cause in the server log only

### The sweep (44 unannotated broad excepts → 0 unannotated)
Per the audit's own triage, every site got exactly one treatment:
- **TYPED** where the failure domain is knowable: `TokenError` (auth seams), lxml's `XMLSyntaxError`/`XMLSchemaParseError`/`XSLTApplyError` (XSD/Schematron seams ×6), `UnicodeDecodeError` (CSV decode), `UserOrganisation.DoesNotExist` (middleware role)
- **ANNOTATED** `# noqa: BLE001 — <the why>` where genuinely never-fail-the-caller: the auth audit/email/logout trio, the membership + dashboard cache seams, the middleware's fail-secure/fail-open paths, the peppol FAILED/RETRY terminal catches, the CSV row guards, the health probe, the CSP sink, the URLconf loader
- The f-string log interpolation → the `%s` discipline on every touched site
- **The standing gate**: zero unannotated `except Exception` in apps/+common/+config/, the annotated set frozen at 44 (shrink-only)

### Mid-session incident (recovered live)
The test DB `test_ledgersg_dev` was found WIPED (zero domain schemas + a malformed `django_content_type`) — the sandbox skill's §-table documents this exact signature (line 328). Recovered per the documented remedy: `DROP TABLE public.django_content_type CASCADE` + the schema reload (35 objects / 117 policies, 0 errors, verified live). The dev DB was untouched; full suites re-ran green after.

### Verification matrix (all green)
backend **1904 ×2** (45.79s/88.39s) · vitest **920/920** · tsc 0 · eslint 0 errors (1 pre-existing warning) · ruff 0 · mypy 682≤ratchet · **e2e:full 81/81** (5.1m — the leak fix's only observable delta breaks nothing) · rls_smoke 13/13 · corpus 4/4 (badge 2896→**2905**) · Docker static gates 57/57 · env sweep zero drift · **mobile-nav 17/17 — the 52nd consecutive verdict: NO TailwindCSS v4 bug** (re-verified post-change) · screenshots **1088-1095 pixel-verified**.

### Docs batch
P112 plan; README/AGENTS/CLAUDE heads (CLAUDE 2.109.0) + README row (v0.7.7, 1904); DEPLOYMENT revision preamble; API guide 3.46.0 + P112 addendum (the FIXED error messages called out for script authors); both posters; sandbox skill §8; .env.example P112 entry (zero drift); worklog + session_248 log.

### Forward register (P113 candidates)
Live Docker build-and-boot proof · PINT-SG official artefacts + live AP round-trip (R1-M-06) · MFA (R2-M-03) · repo-wide query budget (R2-L-02) · L-06 hermetic posture · PAD/doc-corpus archival · P109 apportionment residuals · F7 annual consolidation · F8 straddling supplies.

Key artifacts: docs/REMEDIATION_PLAN_2026-12-07_P112.md · docs/session_248.md · worklog.md · docs/screenshots/1088-1095_session248.png · apps/backend/tests/invariants/test_typed_handlers_p112.py
