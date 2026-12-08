# Remediation Plan — P136: the MFA/TOTP core (audit 2's H-02's first leg — opt-in TOTP enrollment + the login second factor + the recovery-code set + the E098 secret envelope)

> **Date:** 2026-12-08 · **Sprint:** P136 · **Session:** 283
> **Source register:** the two 2026-12-08 independent audits (committed
> `b8e097fc`, both auditing HEAD `314620ed` = the P127 tree;
> re-validated finding-by-finding in the P128 plan's §0 ledger; the
> P129–P135-relevant rows re-validated in those plans' §0 ledgers).
> This sprint executes the P135 forward register's head: audit 2's
> **H-02 — the single-factor-authentication High** — its first leg,
> the one the audit's own fix list names first: **opt-in TOTP**.
> Per the audit's own roadmap H-02 is "1–2 sprints"; this sprint is
> the first: the TOTP core. The WebAuthn/passkey half for
> approvers/admins, the per-operation step-up (filing/payments/
> exports/grants), the breach-corpus screening, and the
> security-alert emails ride the SECOND sprint (the forward
> register's head after this one).
>
> - **The audit's finding (H-02, High):** "password-only auth with
>   good baseline (12-char policy, 5×/15-min lockout, throttled
>   register/refresh, rotating refresh + blacklist + session
>   inventory). No TOTP/WebAuthn/passkey, no step-up for
>   filing/payments/exports/role grants, no breach-corpus screening."
>   Impact: "one phished password yields full filing/payment/export
>   control; weakens the PDPA s24 reasonable-protection story for
>   privileged roles." Compliance: PDPA s24, OWASP A07.
> - **This session's re-validation at HEAD `f06ceb2f` (the P135
>   tree):** the audit's own evidence probe re-executed —
>   case-insensitive grep for `mfa|totp|webauthn|passkey` across
>   `apps/backend/apps|config` excluding tests: **zero non-test
>   hits** (re-verified this session). The login seam
>   (`auth_service.login_user`) verified: password + the 5×/15-min
>   lockout gate, nothing else. The `LoginSerializer` verified:
>   `email` + `password` only. No second-factor surface exists at
>   any seam. Confirmed standing.
>
> **The design doctrine (this sprint):** MFA is OPT-IN (the audit's
> own fix word — "opt-in TOTP"), user-scoped (not role-gated in this
> sprint — the privileged-role enforcement is the step-up sprint),
> and fail-closed on its own envelope (the secret at rest is sealed
> under a Fernet key with a production boot gate — the P97/P132 AP
> envelope doctrine applied to the MFA secret). One schema rung:
> **v1.2.31** (the first new TABLES since v1.2.10's token pair —
> `core.totp_device` + `core.totp_recovery_code`, both in the
> P133 token-artifact class: audit triggers + the payload
> redaction ride the rung).

## 0. The validation ledger (this session's re-validation at the P135 tree)

Re-checked finding-by-finding at HEAD `f06ceb2f` (the P135 tree + the
session-log commit) before planning:

| ID | Sev | Status at P135 | This session's re-validation |
|---|---|---|---|
| audit 2 H-02 (the TOTP leg) | High | OPEN — this sprint | **Zero MFA/TOTP surfaces** (the audit's grep probe re-executed: zero non-test hits). The login seam re-read in full: `login_user` (auth_service.py:91-165 — password + lockout only), `LoginSerializer` (email+password), `login_view` (the typed 401 envelope). The account-security consoles re-read: no MFA surface on the settings page (the card census: sessions/change-password/fiscal/invoicenow/members/period-lock-override/privacy/audit-log/breach-log — no MFA card). The audit-trail vocabulary census re-read: the CHECK list (schema:1695) carries no MFA word. The envelope precedent re-read: `common/ap_crypto.py` (the P97/P132 Fernet envelope + the E097 gate) — the exact mirror for the TOTP secret. `pyotp` 2.12.4 installable (the vetted RFC-6238 library; no hand-rolled HMAC). Confirmed: the TOTP leg is executable this sprint. |
| audit 2 H-02 (WebAuthn + step-up legs) | High | FORWARD — the second sprint | The audit's fix names WebAuthn "for approvers/admins" + step-up for filing/payments/exports/grants + breach-corpus screening + security-alert emails. Per the audit's own roadmap ("1–2 sprints") these are the SECOND sprint: WebAuthn needs the browser-credential surface + its own e2e posture; step-up touches the filing/payments/export seams (each its own typed gate). Registered forward — not rushed into the TOTP sprint (auth is the most sensitive surface; each leg gets its own plan-sized care). |
| H-01 live half | High | FORWARD (stays) | The code half stands (P119/P129); the LIVE half needs a daemon/network-equipped host with live Storecove AP credentials — not executable in this sandbox (the standing constraint). |
| audit 1 F-05 deeper half | Medium | FORWARD (stays) | The read-only-transaction doctrine for the PDF route — architectural (the P134 §4 standing row). |
| audit 1 I-03's cash-discount half | Informational | FORWARD (stays) | The prompt-payment cash-discount display needs the product decision + a schema rung (the P135 §4 standing row). |

**The baseline reproduced BEFORE any change (this session — the
sandbox survived with all four services up: PG 5432, Redis 6379,
backend :8000 health 200, web :3000; the v1.2.30 schema + both
databases intact):** backend **2302 ×2** (62.97s the clean rerun —
one dashboard-cache timing test flaked ONLY under the concurrent
mobile-nav/mypy CPU contention, isolated rerun 15/15 clean) ·
vitest **950/950** (159.14s) · tsc **0** · eslint **0 errors / 0
warnings** · ruff **0 tree-wide** · mypy ratchet **683≤823**
(`scripts/mypy_ratchet.py` — the canonical invocation) · env sweep
**zero drift** (backend 25 reads / 26 keys, web 1/2) · mobile-nav
**17/17 — the NINETY-SEVENTH consecutive verdict: NO TailwindCSS v4
bug**.

## 1. The design (the legs, TDD RED-first)

### A. The backend TOTP core (the schema rung v1.2.31 + the service + the login gate)

**A1 — the schema rung (v1.2.31, the first new tables since
v1.2.10).** `core.totp_device` — the one-device-per-user capability
row (the P101 token-artifact shape, adapted): `user_id` (FK
CASCADE), `secret` (the Fernet envelope `enc:<token>` — NEVER
plaintext; sealed through `common/mfa_crypto.py` under
`MFA_ENCRYPTION_KEY`), `confirmed_at` (NULL = a pending
enrollment), `revoked_at` (the residue doctrine — no DELETE), the
anti-replay `last_used_at` + `last_used_counter BIGINT` (the RFC-6238
timestep of the last SUCCESSFUL verify — a code from a ≤ counter is
refused), the device lockout pair `failed_attempts INTEGER` +
`locked_until TIMESTAMPTZ` (5 wrong codes → 15 minutes — the P101
account-lockout mirror, DEVICE-scoped: the account itself stays
login-able with the correct code after the device lock expires),
`created_at/updated_at`. The partial unique index
`uq_totp_device_live ON (user_id) WHERE revoked_at IS NULL` — one
live device per user, pending or confirmed. `core.totp_recovery_code`
— the 8-row set minted at activation: `device_id` + `user_id` (the
user-scoped lookup seam) FKs, `code_hash CHAR(64)` UNIQUE (sha256 of
the raw code — the P101 hash-only doctrine: the raw code is shown
ONCE in the confirm response), `used_at` (single-use),
`revoked_at` (the deactivation kills the set), timestamps. Both
tables: §17-pattern RLS (enable + force) + §20 policies in the
exact password_reset_token shape (SELECT:
`core.current_org_id() IS NULL OR core.current_user_id() = user_id`
— the pre-auth login path reads through the org-NULL branch; INSERT/
UPDATE: `core.current_org_id() IS NULL`; no DELETE — the residue
doctrine). Both carry `trg_audit_totp_device` +
`trg_audit_totp_recovery_code` (the P133 token-artifact class —
AFTER INSERT OR UPDATE OR DELETE via the shared writer). The shared
writer's redaction list gains the two tables (`secret` on the
device — the Fernet envelope never lands in the trail;
`code_hash` on the recovery rows). The audit vocabulary gains
`MFA_ENABLED` + `MFA_DISABLED` (the CHECK list + the
`append_event` auth-shape IN-list + the existing-DB re-ADD ladder
blocks). The census consequences, pinned honestly: domain objects
**35 → 37**, policies **117 → 123** (3 per table), the covered-table
census **30 → 32** (both new tables carry their trigger), the
in-sprint test-contract updates ride the rung (the P131/P123/P107/
P110/check_docker_health 35/117 pins + the P133 `covered == 30`
pin move to 37/123 + 32 with the P136 note — the P134 precedent
for doctrine-changing sprints).

**A2 — the crypto envelope + the boot gate.**
`common/mfa_crypto.py` — the `common/ap_crypto.py` mirror (the P97/
P132 doctrine applied to the TOTP secret): `seal`/`unseal` under
`MFA_ENCRYPTION_KEY` with the `MFA_ENCRYPTION_KEY_PREVIOUS`
decrypt-only rotation window (dual-read), the `enc:` prefix, the
typed missing/invalid errors (fail closed — a secret is never
stored unsealed). Settings: `base.py` reads both keys
(`config("MFA_ENCRYPTION_KEY", default="")`); development.py +
testing.py set labelled throwaway Fernet keys (the AP precedent);
production.py gains the **`ledgersg.E098` boot gate** — the E097
mirror: (1) an invalid key when set, (2) sealed device rows with
no key, (3) rotation drift (rows un-sealable under the pair). The
`.env.example` gains both keys (comment-documented) — the sweep
re-counts and stays zero-drift.

**A3 — the service.** `apps/core/services/mfa_service.py`:
`begin_enrollment(user)` → refuses when an active device stands
(typed `mfa_already_enabled` — deactivate first; MFA is never
silently replaced), revokes any pending predecessor (one live row),
seals a fresh `pyotp.random_base32()` secret, returns the
provisioning URI + the base32 secret (shown ONCE;
`pyotp.TOTP(secret).provisioning_uri(name=user.email,
issuer_name="LedgerSG")`). `confirm_enrollment(user, code)` → the
pending row verifies the code (the device row's own lockout rides
the wrong-code path), marks `confirmed_at`, mints the 8 recovery
codes (raw shown ONCE), emits the `MFA_ENABLED` audit row (the
auth shape on core.app_user — the P101 precedent). A second
confirm on the confirmed row → typed `mfa_already_enabled`.
`deactivate(user, password)` → the password re-auth (a stolen
access token alone cannot silently strip the factor), the wrong
password → typed `invalid_credentials`; the correct one revokes
the device + the recovery set, emits `MFA_DISABLED`.
`verify_login_code(user, code)` → the CONFIRMED device: the
device-lock gate first (typed `mfa_locked` carrying the minutes),
the TOTP verify (`valid_window=1` — the clock-skew allowance), the
anti-replay counter check, the lockout counter reset on success +
`last_used_*` stamping; a wrong code increments `failed_attempts`
(at the 5th: `locked_until` + the counter stays). The recovery-code
fallback: a code that is not a valid TOTP is checked against the
un-used, un-revoked recovery rows for the user (sha256 equality);
a match consumes the row (single-use) and passes.

**A4 — the login gate.** `login_user(email, password,
totp_code=None)`: AFTER the password succeeds (the mfa_required
refusal never leaks the password verdict — no oracle), the user
with a confirmed device: no code → the typed
`ValidationError(code="mfa_required")` (the login view's 401
envelope — the web branches on the code and re-submits with the
factor); a wrong code → `invalid_totp`; a locked device →
`mfa_locked` (minutes); a recovery code → consumed + success. The
`LoginSerializer` gains the optional `totp_code` (write-only). A
user without a confirmed device is UNCHANGED (opt-in — zero
regression surface; the whole existing auth suite pins this).

**A5 — the views + urls.** `/api/v1/auth/mfa/` GET (the status:
`{enabled, pending}` — zero extra queries, the row read the
service already needs) · POST (begin enrollment — authenticated,
ratelimited by the standing user key) · `/mfa/confirm/` POST (the
code) · `/mfa/deactivate/` POST (the password). AllowAny is NOT
used — all three surfaces need the access token (the login
second factor is the login/ endpoint's rider, not a new
unauthenticated surface). The auth-shape audit rows ride the
P101 `_emit_auth_audit` seam.

**A6 — the tests (RED first).**
`tests/security/test_mfa_totp_p136.py` (the P101 fixture shapes):
RED — (1) the login of an MFA-enabled user without a code answers
the typed `mfa_required` 401 (today: the serializer field + gate do
not exist); (2) the login with the correct code passes (tokens
returned); (3) a wrong code answers `invalid_totp` AND the device
counter increments; (4) five wrong codes lock the device
(`mfa_locked` + minutes; the correct code also refused while
locked); (5) the same code replayed within the window is refused
(the anti-replay counter); (6) the enrollment envelope: begin →
provisioning URI + secret; the stored secret is `enc:`-sealed
(at-rest pin); (7) the confirm with a wrong code fails typed; the
confirm with the right code activates + returns the 8 recovery
codes; (8) a recovery code consumed at login works ONCE (the
replay refused); (9) deactivate with the wrong password refused
typed; with the right password the device + codes die + the login
needs no code again; (10) an already-enabled user's begin is
refused `mfa_already_enabled`; (11) the non-MFA user's login is
byte-identical (the opt-in zero-regression pin); (12) the
MFA_ENABLED/MFA_DISABLED audit rows land (the auth shape); the
trigger rows land on the totp tables (the direct-SQL census); the
redaction pin — no `secret`/`code_hash` in any trail payload;
(13) the E098 gate's three failure modes (invalid key / sealed
rows + no key / rotation drift); (14) the schema pins: the
v1.2.31 changelog + the two triggers in the file + the census 32
+ 37/123; (15) the RLS owner-scope (the device row readable only
by its owner through the tenant context; the pre-auth branch).

### B. The web half (the login second step + the settings MFA card)

**B1 — the login page's second step.** The typed `mfa_required`
401 code branches the form: the code field appears (email +
password retained — the resubmit carries `totp_code`); the error
copy for `invalid_totp` / `mfa_locked` is the actionable text
(the locked message carries the minutes — the P101 account_locked
copy precedent: an actionable notice is never masked as a generic
failure). The api-client's login payload gains the optional
`totp_code`; the auth-provider's `login(email, password,
totpCode?)` passes it through (the seam is the ONE call site —
the login page).

**B2 — the settings MFA card.** `mfa-card.tsx` (the settings
components census): the status row (enabled or not), the enroll
flow (the secret + the provisioning URI shown with the QR — the
`qrcode` package's SVG rendering; manual-entry fallback copy),
the confirm step (the 6-digit code), the recovery-code reveal
(ONCE — with the copy warning), the deactivate flow (the
password re-auth field). The card mounts in the settings page
(the sessions-card sibling position — the account-security
console's natural home).

**B3 — the tests (RED first).** The vitest suite: the login page
(a `mfa_required` error renders the code field; the resubmit
carries the code; `invalid_totp` renders the actionable copy; a
plain 401 stays the no-leak copy) + the MFA card (the disabled
status + the begin button; the enrollment envelope renders the
secret; the confirm passes the code; the recovery reveal shows
once; the deactivate requires the password; the enabled status's
deactivate path).

### C. The docs + corpus batch

The corpus manifest bump FIRST (backend 2302+N / web 950+M / the
badge) + the seven pinned surfaces · DEPLOYMENT (the P136 revision
preamble + the MFA enrollment runbook — §12's ops area + the
E098/MFA_ENCRYPTION_KEY rotation note) · API_CLI_Usage_Guide.md
(the four `/auth/mfa/` endpoints + the login envelope's
`totp_code`/`mfa_required` semantics + the recovery-code
contract — the version-line note) · CHANGELOG · AGENTS/CLAUDE/
README headers · both posters · the sandbox skill §8 numbers ·
the `.env.example` (the two new keys) · the worklog + the
session_283 log.

## 2. The work items (TDD, RED-first)

- **A —** the RED MFA suite (~35 tests) → the schema rung v1.2.31
  (both databases + the census/pin updates) → mfa_crypto + the
  models + the service + the login gate + the serializers/views/
  urls + the E098 gate + the settings keys → the suite GREEN.
- **B —** the RED web pair (the login step + the card) → the
  components + the api-client/auth-provider seams → GREEN.
- **C —** the docs + corpus batch (manifest bumped FIRST) + the
  verification matrix + the screenshots + the worklog + the
  session_283 log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2302+N**) · vitest **950+M/950+M** · tsc 0 ·
eslint 0 errors / 0 warnings · ruff 0 tree-wide · mypy ratchet
**683≤823 — ZERO growth** (the touched modules type clean; the new
test modules typed) · e2e:full **81/81 ×2** (unchanged — no e2e
spec this sprint; the journey registered forward with its
DB-reset care) · rls_smoke **13/13** · the corpus gate (manifest
bumped FIRST) · the Docker static gates (p110/check_docker_health
pins at v1.2.31 + 37/123 + the rung) · the doc-truth gates
(re-run AFTER the doc batch) · the env sweep (the two new keys —
both templated, zero drift) · the mobile-nav probe (the
NINETY-EIGHTH verdict) · the screenshots (pixel-verified) ·
**schema v1.2.31** (37 domain objects / 123 policies / the census
32 — all pinned).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **H-02's second sprint — the WebAuthn/passkey half for
   approvers/admins + the per-operation step-up** (filing/payments/
   exports/role grants — each a typed gate at its own seam) + the
   breach-corpus screening + the security-alert emails: the audit's
   own fix list, one plan-sized sprint.
2. **The MFA e2e journey** (the playwright second-factor walk): the
   e2e runner's dev-DB reset dance needs MFA-aware isolation (an
   MFA-enabled e2e user would gate every subsequent spec's login) —
   its own spec with its own fixture care, not slipped in.
3. **The H-01 live half** — the sandbox `DELIVERED` receipt: needs a
   daemon/network-equipped host with live Storecove AP credentials
   (the code half closed P119/P129; the standing constraint).
4. **Audit 1's F-05 deeper half** — the read-only-transaction
   doctrine for the PDF route (architectural; the P134 §4 row).
5. **Audit 1's I-03's cash-discount half** — the prompt-payment
   cash-discount display (the product decision + the schema rung).
6. **The long-term register (unchanged):** the live Docker build
   proof (the no-daemon constraint, standing) · the IRAS API
   filing.
