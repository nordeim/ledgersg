# LedgerSG Remediation Plan P101 — The Account-Security Batch (A14: Password Reset, Email Verification, Account Lockout, the Rate-Limit Keying Fix)

**Date:** 2026-12-06 (session 223)
**Inputs:** the two independent audit reports (`..._1.md` §A14, `..._2.md` §M-class context) — the register item re-validated in code this session + the P100 report's forward register (§4)
**Prior:** P100 (`ad5570b3` + `487da6db` + `f3c0f326` + `1e09585d` + the session-222 log commit `6ebcd9ce`, pushed; the number-at-approval batch / A18, schema v1.2.9)
**Doctrine:** every finding re-verified in code BEFORE this plan was written; every fix lands RED-first; the SQL-First architecture (schema v1.2.9 → **v1.2.10** this sprint); `skills/` excluded from every gate.

## 0. The environment + the baseline (re-verified this session)

The surviving-stack re-entry (no recycle loss): PG 17 rootless on 5432, Redis on 6379,
the backend dev server on :8000 answering `/api/v1/health/`, the rls server on :8001, the
web dev server on :3000. The live DB carries the P100 state (`chk_document_number_allocation`
present; 7 orgs / the e2e-run residue rows). **Baseline BEFORE any change:** pytest
**1547P/0F/0S (42.4s — exactly the P100 recorded state)**. Local == origin/main at
`6ebcd9ce`, tree clean.

## 1. The audit validation (the register item, in code, TODAY)

**A14 (report 1, Medium/Verified-absence) — CONFIRMED at every layer this session:**

1. **No password-reset flow.** The auth surface is register/login/refresh/logout/me/
   change-password/organisations/set-default-org (`apps/core/urls/auth.py`) — no reset
   endpoint anywhere (grep tree-wide: zero hits outside docs). The frontend registers the
   debt itself: `login/page.tsx:167` — *"P10/H-2: 'Forgot password?' removed truthfully —
   no reset endpoint exists in the backend yet (registered debt: needs an email-delivery
   design decision)"* — and `register-page.test.tsx:150` pins the dead link's absence.
   The email-delivery design decision now exists: the P89 email-token precedent
   (`core.email_invitation` — the sha256-hashed single-use capability row, the raw token
   delivered by email ONLY, the console backend in dev, `/tmp/backend.log` read by the
   e2e specs).
2. **No email verification.** `core.app_user` (DDL `database_schema.sql:282`) carries
   no verification state; registration (`auth_service.register_user`) mints nothing; the
   P89 claim-contract comment itself concedes *"registration carries no email
   verification"*. The e-mail-invitation claim works around it with the token+email-match
   double proof.
3. **No account lockout.** `login_user` fails without counter or lock (no
   `failed_login_attempts` / `locked_until` columns); credential-stuffing resistance is
   the two ratelimit decorators alone.
4. **The rate-limit keying gap.** All auth endpoints key `key="ip"` → `REMOTE_ADDR`
   (`django_ratelimit 4.1.0._get_ip` verified in the installed package): no
   `RATELIMIT_IP_META_KEY` knob is exposed (grep: zero hits) — behind a reverse proxy
   every client shares ONE bucket (the audit's self-inflicted-lockout class), and the
   naive later fix (trusting the first XFF element) would be spoofable.

**The seam map (all read this session):** `views/auth.py` (the decorators + the
`_emit_auth_audit` LOGIN/LOGOUT seam), `serializers/auth.py` (Register/Login/
Change-Password shapes; `validate_password` reuse), `services/auth_service.py`
(`login_user`/`generate_tokens`/`_blacklist_all_user_tokens` — the H-05 revocation
helper the reset reuses), `services/email_invitation_service.py` (the `_hash_token`
sha256, `secrets.token_urlsafe(32)`, `_deliver_invitation_email` template+EmailMessage
pattern, the revoke/supersede lifecycle), `models/app_user.py` + `EmailInvitation`
(managed=False, `core"."` table mapping), `database_schema.sql` §email_invitation (the
idempotent `CREATE TABLE IF NOT EXISTS` + partial-unique-index + §17-pattern RLS block —
the DDL pattern this plan mirrors), `audit.append_event` (the auth shape is
**LOGIN/LOGOUT-only** on `core.app_user` — the vocabulary extension is required for the
new security events), the e2e runner (per-run credentials + the substrate bootstrap), and
`tests/integration/test_auth_api.py` + `tests/security/test_rate_limiting.py` (the test
conventions the RED file follows).

**Blast radius, measured BEFORE the change:** pytest — zero tests assert consecutive
failed logins (grep "Invalid email or password": zero test hits; each negative-login
test does ONE failure — no lock trips). e2e — `auth.spec.ts:51` does ONE wrong-password
attempt against `demo@ledgersg.sg` (below the threshold; the error alert assertion passes
under either the invalid-credentials or the locked error); the per-run credentials make
every other spec's user fresh. vitest — the register-page pin (above) moves from
"the link does not exist" to "the login page carries the link" (a pin-share, the
fixture's intent — truthfulness — unchanged); the fixtures mock their own `/me`
payloads (an ADDITIVE `email_verified` field breaks nothing).

## 2. The design (validated against every surface above)

**Scope — the four A14 remediations (MFA stays registered long-term, as AGENTS.md
already records; an admin unlock console and a web settings re-send surface register
forward with it):**

1. **Password reset (the self-service recovery the audit demands for a financial
   system).** Two endpoints on the auth namespace:
   `POST /api/v1/auth/password-reset/` (email → **always-calm 200** — no user
   enumeration; an existing user gets the token email, a stranger gets the same
   response) and `POST /api/v1/auth/password-reset/confirm/`
   (`{token, new_password}`). The token row `core.password_reset_token` mirrors the P89
   invitation exactly: sha256-hashed single-use capability, 30-minute TTL, one LIVE
   token per user (a fresh request revokes the outstanding one — the partial unique
   index backstops the race), the raw token delivered by email ONLY. The confirm: token
   validation (unused/unexpired/hash lookup) → `validate_password(new, user=user)` →
   `set_password` + `password_changed_at` (a live column today's `change_password`
   forgets to stamp — swept in the same batch) → mark used → **revoke every outstanding
   refresh token** (`_blacklist_all_user_tokens` — the H-05 doctrine: a reset after
   suspected compromise leaves no attacker session alive) → clear the lockout state →
   the `PASSWORD_RESET` audit row.
2. **Email verification (the soft-flag contract).** `core.email_verification_token`
   (same shape, 24h TTL) + two endpoints: `POST /api/v1/auth/verify-email/` (email →
   always-calm 200; the re-send surface) and `POST /api/v1/auth/verify-email/confirm/`
   (`{token}`). Registration auto-mints the first verification email (the register
   response shape is unchanged — ADDITIVE value only). The `UserProfileSerializer`
   gains `email_verified` (from the new `email_verified_at` column). **Soft by
   design:** login and register-returns-tokens are unchanged (the documented
   contract — an e2e-proven flow); the flag surfaces everywhere the user object
   renders. Email-delivery failures are LOGGED and never block register (availability
   doctrine) — and never leak existence (a stranger's 200 and a delivery-failed 200 are
   the same 200).
3. **Account lockout (credential-stuffing resistance beyond throttling).** Two columns
   on `core.app_user`: `failed_login_attempts INT NOT NULL DEFAULT 0`,
   `locked_until TIMESTAMPTZ`. The service gate in `login_user`: locked-and-unexpired →
   the typed `account_locked` error (the remaining minutes in the message); a failed
   authenticate → atomic counter increment (`F()` expressions — race-safe); the
   threshold (5 consecutive) → `locked_until = now + 15min` + the `ACCOUNT_LOCKED`
   audit row; a success or a lock-expiry → the counter resets to a fresh window. The
   constants live at the service seam (`LOCKOUT_THRESHOLD = 5`,
   `LOCKOUT_MINUTES = 15` — module constants, documented; not knobs: the domain rule,
   like the P100 numbering doctrine).
4. **The rate-limit keying fix.** `RATELIMIT_IP_META_KEY` is natively consulted by
   django-ratelimit 4.1.0 (verified in the installed source): the settings gains the
   env knob (default **unset = REMOTE_ADDR — the spoof-resistant default**), plus a
   documented trusted-proxy resolver (`common/ratelimit.py::client_ip_from_trusted_proxy`
   — the RIGHTMOST `X-Forwarded-For` entry, the one YOUR proxy observed, never the
   client-supplied first element) and the reverse-proxy guidance lands in DEPLOYMENT +
   `.env.example`. The three new endpoints carry their own knobs:
   `PASSWORD_RESET_RATELIMIT_IP` (5/h), `PASSWORD_RESET_CONFIRM_RATELIMIT_IP` (10/h),
   `VERIFY_EMAIL_RATELIMIT_IP` (5/h) — production defaults, development raised for the
   e2e budget (the LOGIN_RATELIMIT precedent).

**The DB enforcement (the repo's CHECK doctrine):** the audit vocabulary extends —
`audit.event_log`'s action CHECK gains `PASSWORD_RESET`, `EMAIL_VERIFIED`,
`ACCOUNT_LOCKED` (the P11 LOGIN/LOGOUT precedent, additive); `audit.append_event`'s
auth-shape gate admits the three on `core.app_user` (the acting user = the subject;
org from the default membership, NULL pre-org — the LOGIN/LOGOUT shape verbatim). The
new token tables carry no `org_id` (user-scoped capabilities), so the entity shape
stays untouched; their RLS follows the §17 email_invitation pattern (NULL-context
pre-position SELECT for the auth namespace; the write path is the app role's own
row — `user_id`-scoped policies).

**The serializer/API surface:** ADDITIVE only — new endpoints, new serializer fields;
no existing response shape changes.

## 3. The plan (TDD, RED-first)

### T1 — schema v1.2.10: the columns, the two token tables, the audit vocabulary

**The DDL (`database_schema.sql`):**
- `core.app_user` + 3 columns (`failed_login_attempts`, `locked_until`,
  `email_verified_at`) + the idempotent ALTER block (the P99/P100 convention: add
  columns IF NOT EXISTS).
- `core.password_reset_token` + `core.email_verification_token` (the P89 invitation
  shape: UUID pk, `user_id` FK CASCADE, `token_hash CHAR(64) UNIQUE`, `expires_at`,
  `used_at`, `revoked_at`, timestamps, the `trg_*_updated_at` trigger, the partial
  unique live-token index, the §17-pattern RLS block, the table COMMENT naming the
  A14 contract).
- The action CHECK re-created with the three new words (idempotent DROP +
  re-ADD with the extended list) + `append_event` CREATE OR REPLACE with the extended
  auth-shape gate (auth-shape actions: LOGIN, LOGOUT, PASSWORD_RESET, EMAIL_VERIFIED,
  ACCOUNT_LOCKED).
- The header Version → **1.2.10** + the VERSION CHANGELOG entry (the P18 gate derives
  the header — they must agree). **Both databases re-loaded from the file** (the
  full-wipe convention); `manage.py migrate` on dev; the substrate re-bootstrapped.

**RED tests (`tests/security/test_account_security_p101.py` + the schema pins):**
1. The reset contract: a token email carries the raw token; the confirm changes the
   password (old password refuses, the new one logs in); the used token refuses a
   replay; an expired token refuses; a stranger's token refuses.
2. The no-enumeration contract: the request endpoint answers the SAME 200 shape for a
   registered and an unregistered email.
3. The one-live-token doctrine: a second request revokes the first (the first token's
   confirm now refuses).
4. The session-revocation contract: after the confirm, the pre-reset refresh token is
   blacklisted (the H-05 pin).
5. The lockout contract: 4 failures → the 5th failure REFUSES (the typed
   `account_locked` error carries the minutes); a success resets the window; the lock
   expires (the frozen-clock pattern the repo's fixtures already use); the failed
   counter resets on lock expiry.
6. The verification contract: register emits the token email; the confirm sets
   `email_verified`; `/me` carries `email_verified`; a replayed verify token refuses.
7. The rate-limit keying: default settings key on REMOTE_ADDR (an XFF header is
   IGNORED — the spoof-resistant default); the trusted-proxy resolver takes the
   RIGHTMOST XFF entry (a spoofed first element ignored).
8. The schema shape: the three new actions in the CHECK, the two tables + their live
   indexes present on a fresh load, the append_event auth-shape accepts the three
   new actions on app_user and REFUSES a non-vocabulary action (the 42501 pin).

### T2 — the Python truth: the service seams

- `auth_service.py`: the lockout gate + the counter arithmetic in `login_user`; the
  four new service functions (`request_password_reset`, `confirm_password_reset`,
  `request_email_verification`, `confirm_email_verification` — each transactional,
  each with the P89 lifecycle discipline); `register_user` mints the first verification
  email (delivery logged, never blocking); `change_password` stamps
  `password_changed_at` (the gap found in the audit sweep).
- `common/ratelimit.py` (new): the trusted-proxy resolver. `config/settings/base.py`:
  `RATELIMIT_IP_META_KEY` + the three rate knobs; `development.py`: the raised budgets.
- The views + serializers + URLs (`password-reset/`, `password-reset/confirm/`,
  `verify-email/`, `verify-email/confirm/` — AllowAny + the ratelimit decorators, the
  calm-200 doctrine); `UserProfileSerializer.email_verified`.

### T3 — the web surface (the registered debt closed)

- `login/page.tsx`: the "Forgot password?" link restored (the P10/H-2 comment
  resolved) → `/forgot-password`.
- `/forgot-password` (the request form → the calm response copy) and `/reset-password`
  (`?token=` from the email link + the new-password form → confirm → the login
  redirect) — the login-page form idiom, the carbon-UI design language, WCAG-labelled
  inputs.
- vitest: the new pages' a11y/flow tests + the login-page link pin (the register-page
  pin-share is the truthful move of the same fixture's intent).
- e2e (`e2e/password-reset.spec.ts`, backend-gated like every live spec): the
  API-driven reset (token from `/tmp/backend.log` — the P89 e2e pattern) → the
  browser login with the new password (the money shot) → the old-password refusal →
  the single-use replay refusal → the lockout journey on a THROWAWAY registered user
  (never the per-run user — the suite's other specs keep working) → the verify-email
  journey (register → token → confirm → `/me` `email_verified` true).

### T4 — the live proof + the standing audits

- e2e:full under the per-run credentials (the new spec joins the 63; the count moves
  and the DEPLOYMENT §11 truth updates with it).
- mobile-nav 17/17 + the translate probe (the standing TailwindCSS-v4 watch — the
  thirty-NINTH consecutive sprint).
- The screenshots: the login page with the restored link, the forgot-password form,
  the reset-password confirm page, the post-reset dashboard (the recovery proven),
  the locked-account alert (the throwaway user), the standing dashboard/reports/
  banking/mobile-nav set.

## 4. The verification gate (POST-change, the full table)

pytest (full suite, ×2 — the corpus manifest moves **1547 → 1547+N**) · vitest
(849 → 849+M with the new page tests) · `ruff check .` 0 tree-wide ·
`make lint-mechanical` 0 · `make format-check` 0 · mypy ratchet 595 FLAT (or
measured-justified) · tsc 0 · eslint 0 · env sweep — the **three new knobs** land in
`.env.example` + the re-verification entry · mobile-nav 17/17 + translate · rls_smoke
13/13 as `ledgersg_app` · e2e:full (63 + the new spec) under the per-run credentials ·
the corpus manifest move + the six status surfaces · the schema gates (the v1.2.10
header + the changelog + the DEPLOYMENT §13 ladder row) · screenshots (the session
block, pixel-verified) · the Docker static gates re-run green (the P93/P94/P95/P98
set — the initdb path loads v1.2.10 with the schema file, config-level only).

## 5. The standing briefs

Docker: no compose/orchestrator change (the P98 turnkey stack stands; the new knobs
are env-level and the compose env-passes them or defaults hold — verified in the
batch, not assumed). Docs: the P101 report + session_223 + the worklog entry + the
README/AGENTS/CLAUDE status heads + the DEPLOYMENT ladder (v1.2.10) + the
reverse-proxy rate-limit guidance + the API guide 3.35.0 addendum (the four endpoints'
contracts: the always-calm semantics, the token TTLs, the lockout policy, the
`email_verified` field, the keying knob) + both posters' stat counters + the
dev-sandbox skill's numbers. `.env.example`: the three new rate knobs +
`RATELIMIT_IP_META_KEY` (default unset) + the P101 re-verification entry.

**Registered forward (deliberately not executed):** M-03 (PDPA workstream — the next
register item), M-06/M-07/M-08, F-13, MFA (long-term, per AGENTS.md), the admin
unlock console, the web settings re-send surface, the live Docker build proof (still
no daemon in this sandbox).
