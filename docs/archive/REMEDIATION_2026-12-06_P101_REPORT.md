# LedgerSG Remediation Report P101 — The Account-Security Batch (A14)

**Date:** 2026-12-06 (session 223)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-06_P101.md` (validated against the codebase before execution)
**Scope:** audit A14 — the password-reset flow, the email-verification soft flag, the account lockout, and the rate-limit keying fix; DB-enforced (schema v1.2.9 → **v1.2.10**)

## 1. The validation (RED-first, every claim re-measured)

**A14 — CONFIRMED at every layer** (the audit's Medium/Verified-absence finding, re-verified
this session): no reset endpoint anywhere (the frontend itself registered the debt —
`login/page.tsx:167` P10/H-2's "removed truthfully… no reset endpoint exists"); no
verification state on `core.app_user`; no lockout columns; every auth rate limit keyed
bare `REMOTE_ADDR` with zero proxy story (grep: no `RATELIMIT_IP_META_KEY` anywhere —
django-ratelimit 4.1.0 consults it natively, verified in the installed source).

**The RED run** (the new `tests/security/test_account_security_p101.py`, 28 cases):
26 RED exactly as designed + **2 pre-green pins** (the safe default — an XFF header is
IGNORED while the knob is unset; the append_event non-vocabulary refusal, the 42501 pin).
The blast-radius measurement held exactly: the full-suite RED surface was ONLY the four
P91 schema-doc drift gates (the DEPLOYMENT §4 count, the §13 ladder, the runbook's
object/policy counts — the documented doc batch, the gate working as designed) — zero
code regressions; the measured pytest surfaces (one failed login per negative test, the
per-run e2e credentials) tripped no lockout.

**The honest finds during execution** (each fixed in-sprint, each with its own proof):
1. The **stale-routes dev server**: the first e2e run rendered the LOGIN page at
   `/forgot-password` — the day-old dev server (and its routes manifest) never picked up
   the new page directories; the restart made the routes live. (Added to the sandbox
   skill's troubleshooting row — the P99/P100 schema-reload class's route twin.)
2. The **auth-guard's public set**: the anonymous session check 401'd on the new pages
   and the provider's guard bounced the visitor to `/login?redirect=/forgot-password/`
   — closing the self-service recovery loop the batch exists to open. The three new
   pages joined the guard's public allowlist (`/login`, `/register` + now
   `/forgot-password`, `/reset-password`, `/verify-email`).
3. The **login page masked the lockout notice**: the 401 branch normalizes every message
   to "Invalid email or password" — a locked user would keep failing and stay locked.
   The branch now surfaces the backend's `account_locked` message verbatim (the remaining
   minutes); every other 401 keeps the no-leak copy.
4. The **trailing-slash href truth**: `next.config.ts` sets `trailingSlash: true`, so the
   rendered link href is `/forgot-password/` — the e2e pin moved to the canonical form
   (the vitest pin asserts the component's written prop; both truthful at their layer).
5. The **env sweep's honesty correction**: the first `.env.example` draft listed the
   three rate budgets as env knobs — the sweep's live measurement showed the LOGIN_RATELIMIT
   family are SETTINGS values (not config() reads); the correction: ONE new env knob
   (`RATELIMIT_IP_META_KEY`), the budgets documented as settings constants (22 config()
   reads, the sweep green).

## 2. The remediation (what landed)

1. **Schema v1.2.10** (`database_schema.sql`): `core.app_user` gains
   `failed_login_attempts` / `locked_until` / `email_verified_at` (+ the idempotent
   ALTER block); the two capability tables `core.password_reset_token` +
   `core.email_verification_token` (the P89 email_invitation shape: the sha256-hashed
   single-use token, `expires_at`/`used_at`/`revoked_at`, the one-live-token partial
   unique indexes, the §17-pattern auth-namespace RLS, no DELETE policy — records, not
   rows, are the lifecycle); the audit action vocabulary admits `PASSWORD_RESET` /
   `EMAIL_VERIFIED` / `ACCOUNT_LOCKED` (the event_log CHECK re-created with both legacy
   constraint names on the drop list — the pre-v1.2.10 database carries the
   engine-generated name) and `append_event`'s auth-shape gate admits the three on
   `core.app_user` (the P11 LOGIN/LOGOUT precedent). Header + changelog bumped; **both
   databases re-loaded from the file** (the full-wipe convention); the substrate
   re-bootstrapped green on v1.2.10.
2. **The service** (`auth_service.py`): the lockout gate in `login_user` (the atomic
   `F()`-increment, the threshold lock + the `ACCOUNT_LOCKED` audit row, the
   success/expiry window reset, the gate BEFORE the password check — a locked account
   refuses even the correct password); `request_password_reset` (always-calm; the
   registered active user gets the 30-minute single-use token by email ONLY — delivery
   failures logged and swallowed, a stranger's 200 and a delivery-failed 200 stay
   indistinguishable); `confirm_password_reset` (the typed token errors; the password
   policy WITH the user instance; `password_changed_at` stamped — a live column the
   pre-P101 `change_password` never wrote, swept in the same batch; **every outstanding
   refresh token revoked** — the H-05 doctrine; the lockout cleared; the `PASSWORD_RESET`
   audit row); the verify pair (register mints the first email — delivery never blocks
   registration; the confirm stamps `email_verified_at` + the audit row).
3. **The API surface** (4 new endpoints, ADDITIVE only): `POST /auth/password-reset/`
   (the always-calm request, no enumeration), `POST /auth/password-reset/confirm/`
   (the single-use confirm with the typed 400 family `token_not_found` / `token_revoked`
   / `token_used` / `token_expired` / `password_policy`), `POST /auth/verify-email/` +
   `POST /auth/verify-email/confirm/` (the calm re-send; nothing delivered for a
   stranger or a verified user). The `UserProfileSerializer` gains `email_verified`
   (register/login/me carry it — the soft-flag contract; login and
   register-returns-tokens are unchanged by design).
4. **The rate-limit keying fix**: `RATELIMIT_IP_META_KEY` is the documented env knob
   (default UNSET = REMOTE_ADDR, spoof-resistant — pinned by test); the trusted-proxy
   resolver `common/ratelimit.client_ip_from_trusted_proxy` takes the RIGHTMOST
   X-Forwarded-For entry (your own proxy's observation, never the client-supplied first
   element); the reverse-proxy decision is documented in DEPLOYMENT §12.2 (the one-hop
   shape, the unaccounted-hop warning). The three new endpoints' budgets are settings
   values (production 5/hour reset, 10/hour confirm, 5/hour verify; development raised
   for the e2e budget — the LOGIN_RATELIMIT doctrine).
5. **The web surface** (the registered P10/H-2 debt closed): the login page's "Forgot
   password?" link restored → the `/forgot-password` request page (the calm copy), the
   `/reset-password` confirm page (the emailed token from the query string, the
   12-char floor, the signed-out-everywhere copy), the `/verify-email` landing page
   (auto-confirm on landing, the typed failures surfaced). Sixteen new vitest cases
   (the pages' semantics + flows + the restored-link pins); the register-page pin-share
   moved to the new truth ("the link returns — P101 shipped the flow").
6. **The Docker four-piece** (the domain-object count moves with the schema):
   `tests/check_docker_health.py`'s `EXPECTED_DOMAIN_OBJECTS` 31 → **33** (the
   both-databases probe; the self-test seeds the new count), its P98 stack gate pin
   updated with it; the compose/initdb path loads `database_schema.sql` unchanged —
   v1.2.10 lands with it (config-level; the live build proof stays registered forward,
   still no Docker daemon in this sandbox).
7. **The e2e proof** (`e2e/password-reset.spec.ts`, 7 journeys): the login page's
   restored link (the canonical trailing-slash href), the always-calm copy for a
   stranger, **the full reset journey** (a throwaway user — never the per-run
   credentials: the request → the token read from the delivered email
   (`/tmp/backend.log` — the P89 e2e channel) → the confirm → **the browser login with
   the new password** → the old password refused at the form), the replay refusal
   (`token_used`), the one-live-token supersede contract, the verify-email journey
   (register → the log token → the confirm → `/me` `email_verified: true`), and the
   lockout journey (a fresh throwaway user, five wrong passwords → **the
   account-locked alert on the login form**).

## 3. The gate (POST-change, all green)

| Gate | Result |
| --- | --- |
| pytest | **1575P/0F/0S ×2** (1547 + 28 the account-security batch) |
| vitest | **865/865 (106 files)** (849 + 16 the P101 auth-page batch) |
| e2e:full | **70/70 under the per-run generated credentials** (63 + the password-reset spec's 7 journeys; the first run's 3 failures — the stale-routes server, the guard's public set, the masked lockout notice — each root-caused and fixed in-sprint; the re-run is the proof) |
| tsc / eslint | **0 / 0** (0 warnings) |
| `ruff check .` | **0 tree-wide** |
| `make lint-mechanical` / `make format-check` | **0 / 0** (366 files) |
| mypy ratchet | **604/823** (+9 measured — the serializers/auth.py additions follow the file's own untyped convention; the ratchet holds with 219 headroom) |
| mobile-nav + translate | **17/17 + PASS** — the THIRTY-NINTH consecutive sprint, **no TailwindCSS v4 bug** |
| rls_smoke | **13/13 as `ledgersg_app`** |
| corpus-truth | the manifest moved: backend **1547 → 1575**, web **849 → 865**, e2e **63 → 70**, badge **2459 → 2510**; the six status surfaces in the same batch |
| schema gates | the version header 1.2.9 → **1.2.10**; the DEPLOYMENT §13 ladder gains the v1.2.9 → v1.2.10 step (the P91 drift gate green); the DEPLOYMENT §4 + runbook counts 31/103 → **33/109** |
| env sweep | **zero drift** — ONE new knob (`RATELIMIT_IP_META_KEY`); the sweep re-executed live (22 backend config() reads + the web pair ⊆ the templates) |
| Docker static | `check_docker_health.py` EXPECTED_DOMAIN_OBJECTS 31 → 33 + the self-test + the P98 stack-gate pin; the four-piece set green |
| screenshots | the session block pixel-verified (the restored link, the request page, the confirm page, the lockout alert, the money shots + the standing set) |

## 4. The honest notes

- **The e2e first run (67/70) found three real integration defects the unit layers
  could not see** — the stale-routes dev server, the auth-guard's public-set omission,
  and the masked lockout notice. Each was root-caused (not worked around), fixed at its
  own layer (the dev-server restart convention, the guard's allowlist, the login page's
  401 branch), and the full suite's re-run is the proof (70/70). This is the same
  honest-recount class the P100 sprint recorded (the CN-pin blind spot) — the first
  live run IS the measurement.
- The lockout policy (5 failures / 15 minutes) and the token TTLs (30 min / 24 h) are
  service constants by design (the P100 numbering doctrine — domain rules, not knobs);
  the RATE budgets are settings values like the LOGIN family; only the IP keying is an
  env knob (a genuine deployment decision).
- The lockout journey's e2e uses a THROWAWAY registered user (never the per-run user
  and never `demo@ledgersg.sg`) — the suite's other specs keep their credentials; the
  wrong-password spec (demo, ONE failure) stays below the threshold by construction.
- The dev-server restart after new page directories (the route-manifest staleness) is
  now the runbook's documented row — the schema-reload-vs-server class's route twin.

## 5. The register forward

**M-03 (PDPA workstream — the next register item)**, M-06 (single-source DDL), M-07
(retention matrix), M-08 (IRAS ack reconciliation), F-13, MFA (long-term, per
AGENTS.md), the admin unlock console, the web settings re-send surface, and the live
Docker build-and-boot proof (still no daemon in this sandbox).
