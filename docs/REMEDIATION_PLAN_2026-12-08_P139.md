# Remediation Plan — P139: the WebAuthn/passkey surface for approvers/admins (audit 2's H-02's third leg — the browser-credential core + the assertion login/step-up factors + the privileged-role enforcement + the passkey e2e posture)

> **Date:** 2026-12-08 · **Sprint:** P139 · **Session:** 288
> **Source register:** the two 2026-12-08 independent audits (committed
> `b8e097fc`, both auditing HEAD `314620ed` = the P127 tree;
> re-validated finding-by-finding in the P128 plan's §0 ledger and every
> P129–P138 plan since). This sprint executes the **P138 plan's §4
> register row 1** — the audit's own fix list's LAST auth leg ("opt-in
> TOTP, **WebAuthn for approvers/admins**, step-up …, breach-corpus
> screening, security-alert emails" — the first/second/third/fourth legs
> landed P136/P137/P138). The prior session (287) had planned this
> sprint, de-risked both core feasibilities, written the RED suites and
> started the GREEN phase — the sandbox recycled before the commit and
> the tree was lost; this plan is the re-derived design, re-validated at
> this session's HEAD `38789658`.
>
> - **The audit's finding (H-02, High):** "password-only auth with good
>   baseline (12-char policy, 5×/15-min lockout, throttled
>   register/refresh, rotating refresh + blacklist + session
>   inventory). No TOTP/WebAuthn/passkey …" Impact: "one phished
>   password yields full filing/payment/export control; weakens the
>   PDPA s24 reasonable-protection story **for privileged roles**."
>   Compliance: PDPA s24, OWASP A07.
> - **This session's re-validation at HEAD `38789658`:** the baseline
>   matrix reproduced after the environment rebuild (backend **2398** ·
>   vitest **973** · e2e:full **81/81** — the standing manifest).
>   The P139 surface re-probed: zero `webauthn` hits tree-wide (grep
>   re-executed), the `pyproject.toml` carries no webauthn pin, the
>   four seam gates re-read in full (`file_return` / `allocate` / the
>   audit-log export / `change_member_role` — all riding the P137
>   `require_step_up`), the P136 TOTP core re-read in full
>   (`mfa_service` / `mfa_crypto` / `TotpDevice` / the LoginSerializer
>   `totp_code` rider / the login_view typed-401 branch). Both core
>   feasibilities re-probed live this session: the **software
>   authenticator** (ES256, the `none` attestation, the
>   `webauthn` 3.0.1 verifier — registration + assertion both pass)
>   and the **Playwright CDP virtual authenticator** (chromium-1208,
>   `WebAuthn.addVirtualAuthenticator` — `PublicKeyCredential`
>   available at the login page). Confirmed: the sprint is executable
>   exactly as planned.
>
> **The design doctrine:** the passkey rides the P136/P137 machinery —
> the Fernet envelope (`mfa_crypto.seal` — the challenge is a server
> secret), the token-artifact class (audit triggers + the writer's
> redaction + the §17/§20 RLS shape), the typed-refusal contract (the
> P134/P136 pattern), and the login gate's post-password placement (no
> oracle). WebAuthn is the SECOND factor alongside TOTP (factor
> precedence: a confirmed TOTP device wins — the P136 behavior is
> byte-identical; a passkey-only user gets the typed
> `webauthn_required`). The step-up window opens by EITHER factor
> (the window stamp moves to the user row — `core.app_user.mfa_step_up_at`,
> written by both paths; the P137 totp device-row stamp stays, written
> by the totp path for back-compat). The privileged-role enforcement
> is the grant-time gate: `change_member_role` refuses to grant a
> privileged role to a member with NO confirmed second factor (TOTP or
> passkey) — the typed `privileged_mfa_required`; the invitation
> bootstrap is deliberately grandfathered (a brand-new user cannot have
> a second factor yet — the escalation seam is where the doctrine
> bites). One schema rung: **v1.2.33** (two tables +
> `core.app_user.mfa_step_up_at` + the vocabulary's two new words —
> `MFA_PASSKEY_ADDED` / `MFA_PASSKEY_REMOVED`; domain census 37 → 39
> objects / 123 → 129 policies / 32 → 34 covered tables).

## 0. The validation ledger (this session's re-validation at HEAD `38789658`)

| ID | Sev | Status | This session's re-validation |
|---|---|---|---|
| audit 2 H-02 (the WebAuthn/passkey leg) | High | OPEN — this sprint | Zero webauthn surfaces (grep re-executed: zero `webauthn\|passkey` hits outside docs/skills). The P136/P137 machinery the passkey rides re-read in full. Both feasibility probes pass live (the software authenticator against `webauthn` 3.0.1's real verifier; the CDP virtual authenticator under chromium-1208). Confirmed executable. |
| the privileged-role half of H-02 ("WebAuthn **for approvers/admins**") | High | OPEN — this sprint | `change_member_role` re-read (membership_service.py:343): hierarchy guards only — no second-factor gate on the TARGET. The Role flag set re-read (role.py): the privileged flags are `can_manage_org / can_manage_users / can_approve_invoices / can_void_invoices / can_file_gst / can_manage_banking / can_export_data`. Confirmed executable. |
| the register's rows 2–8 | — | FORWARD (unchanged) | The MFA e2e journey, the P136 trio's ratelimit retrofit, the forced-reset escalation, the H-01 live half, the F-05 read-only half, the I-03 cash-discount half — the P138 plan's §4 register carries them verbatim. |

## 1. The design (the legs, TDD RED-first)

### A. The backend WebAuthn core (the credential + the challenge + the login/step-up factors)

**A1 — the schema rung v1.2.33.** Two new tables in the P133
token-artifact class + one column + two vocabulary words:

- `core.webauthn_credential`: `user_id` FK, `credential_id TEXT UNIQUE`
  (b64url — unique among live rows), `public_key TEXT` (the COSE key,
  b64url — public by design, never sealed), `sign_count BIGINT NOT NULL
  DEFAULT 0` (the clone-detection monotonic counter), `transports
  TEXT` (the comma list), `last_used_at TIMESTAMPTZ`, `revoked_at
  TIMESTAMPTZ` (the residue doctrine), `created_at/updated_at`. The
  §17 RLS shape of `totp_device` (owner-SELECT; auth-namespace
  INSERT/UPDATE; no DELETE policy — residue), the audit trigger, the
  writer's redaction (the `public_key` + `credential_id` never ride
  the immutable trail), the explicit §P136-style app-role GRANT
  (belt-and-braces — the live catch of session 284, never repeated).
- `core.webauthn_challenge`: `user_id` FK, `challenge TEXT NOT NULL`
  (Fernet-SEALED — `mfa_crypto.seal`, a server secret), `kind
  CHECK ('registration','login','step_up')`, `expires_at TIMESTAMPTZ
  NOT NULL`, `consumed_at TIMESTAMPTZ` (single-use), `created_at`.
  RLS + trigger + redaction (`challenge` never rides the trail) +
  app-role GRANT. A consume sweep: a finish consumes the row; stale
  rows are residue (the TTL is 120s — `WEBAUTHN_CHALLENGE_TTL_SECONDS`,
  a domain-rule constant like the P137 TTL).
- `ALTER TABLE core.app_user ADD COLUMN IF NOT EXISTS mfa_step_up_at
  TIMESTAMPTZ` — the user-level step-up stamp (written by BOTH factor
  paths; read by `require_step_up`). The P137 device-row stamp stays
  written by the totp path (back-compat for the P137 pins).
- The re-ADD ladder gains `MFA_PASSKEY_ADDED` / `MFA_PASSKEY_REMOVED`.
- The changelog row + the header Version → 1.2.33 + the §13 ladder row
  in DEPLOYMENT.md.

**A2 — the model + the service.** `WebauthnCredential` +
`WebauthnChallenge` (`managed = False` mirrors, the TotpDevice
comment style). The service `webauthn_service.py`:

- `begin_registration(user)` → `generate_registration_options(rp_id,
  user_name, user_id)` (the `webauthn` 3.0.1 API — the
  probe-verified shape); the challenge is SEALED into a
  kind='registration' row (TTL 120s, any predecessor rows for the
  user+kind consumed); the response carries the options JSON for
  `navigator.credentials.create`.
- `finish_registration(user, credential_payload)` →
  `verify_registration_response` (expected_challenge = the unsealed
  row's, expected_rp_id/origin from settings) → the credential row +
  the `MFA_PASSKEY_ADDED` audit row (auth-shape on core.app_user).
  Duplicate credential_id → typed refusal (`webauthn_credential_exists`).
- `begin_login(email, password)` — the post-password-verdict challenge
  mint (the P136 login-gate placement: AFTER the password check, the
  typed `invalid_credentials` on a mismatch — no oracle); only a user
  with a live passkey gets a challenge row (kind='login'). The
  response: the assertion options JSON (the challenge + the
  allowCredentials list).
- `begin_step_up(user)` — the authenticated variant (kind='step_up').
- `finish_assertion(payload)` → find the credential row by the
  payload's `id` (revoked → typed `webauthn_credential_revoked`);
  find the user's UNCONSUMED, UNEXPIRED challenge row matching the
  kind being finished (expired → typed `webauthn_challenge_expired`;
  missing → `webauthn_challenge_required`); verify the
  clientDataJSON's challenge against the unsealed row;
  `verify_authentication_response` (expected_rp_id/origin; the
  sign-count monotonic check — a non-increasing counter → typed
  `webauthn_sign_count_stale`, the clone-detection doctrine);
  consume the row; stamp `last_used_at` + the sign count.
  - kind='login' → mint the JWT pair + the session cookies (the
    login_view response shape — the same `generate_tokens` seam).
  - kind='step_up' → stamp `app_user.mfa_step_up_at` (the window —
    the same 300s TTL) + the `MFA_STEP_UP` audit row; the response
    carries `step_up_expires_at` (the mfa_step_up_view shape).
- `remove_credential(user, credential_id, password)` — the password
  re-auth (the deactivate mirror: a stolen token cannot strip the
  factor) → revoke the row + the `MFA_PASSKEY_REMOVED` audit row.
- `list_credentials(user)` — the live rows (id/created/last_used/
  transports).

**A3 — the login gate factor precedence.** `auth_service.login_user`
gains the webauthn branch AFTER the TOTP branch: a confirmed TotpDevice
wins (the P136 path byte-identical — pinned by the P136 suite
re-run); no totp + a live passkey → the typed `webauthn_required`
401 (the mfa_required mirror — never an oracle: the password verdict
happened first). No factor → the login is byte-identical (the opt-in
zero-regression pin).

**A4 — the step-up window via the passkey.** The
`require_step_up` gate reads the USER-level stamp
(`app_user.mfa_step_up_at` — max of it and the device-row stamp for
the totp path) when the actor has ANY confirmed second factor (totp
device OR live passkey). The totp `step_up()` stamps BOTH the device
row (the P137 artifact) and the user row; the webauthn path stamps
the user row. The gate's refusal (MfaStepUpRequired) gains
`factor: "totp" | "webauthn"` in the details (the prompt branches on
it — the refusal IS the disclosure).

**A5 — the endpoints + the ratelimits + the settings knobs.**
Auth-namespace URLs:

- `GET /api/v1/auth/webauthn/` (auth'd) — the live credential list.
- `POST /api/v1/auth/webauthn/register/begin|finish/` (auth'd).
- `POST /api/v1/auth/webauthn/login/begin/` (AllowAny — `{email,
  password}`; per-IP + per-user ratelimit knobs mirroring the login
  pair's).
- `POST /api/v1/auth/webauthn/assertion/begin/` (auth'd — the
  step-up factor's challenge).
- `POST /api/v1/auth/webauthn/assertion/finish/` (AllowAny — the
  assertion payload; the challenge row's kind decides login-tokens
  vs the step-up window).
- `DELETE /api/v1/auth/webauthn/<credential_id>/` (auth'd — the
  password re-auth body).

Settings knobs: `WEBAUTHN_RP_ID` (default `"localhost"`),
`WEBAUTHN_ORIGIN` (default `"http://localhost:3000"` — the dev/test
defaults; production sets its own — the DEPLOYMENT note),
`WEBAUTHN_RATELIMIT_IP`/`_USER` (5/min-class defaults, development
raises for the e2e budget). The pyproject pin: `webauthn==3.0.1` (the
maintained duvet-webauthn library — no hand-rolled CBOR; the
audit-comment convention) + its `cbor2` transitive (the software
authenticator helper rides it in the tests).

### B. The mandatory-privileged-role enforcement (the grant-time gate)

`membership_service.change_member_role` gains the gate beside the
P137 actor step-up gate: the new role is **privileged** (any of the
seven control flags: `can_manage_org / can_manage_users /
can_approve_invoices / can_void_invoices / can_file_gst /
can_manage_banking / can_export_data` — the audit's
"approvers/admins" + the owner class) AND the TARGET member has NO
confirmed second factor (no confirmed TotpDevice, no live
WebauthnCredential) → the typed `privileged_mfa_required` ("the
target must enable two-factor authentication first — the approvers
and admins doctrine"). A non-privileged grant (e.g. the Accountant)
is untouched (zero regression — the e2e invitation specs use
non-privileged roles; the demo substrate is grandfathered at
login). The `Role.is_privileged` property (the flag set, one place)
+ the gate + the refusal copy land together.

### C. The web half (the passkey card + the login step + the prompt's webauthn mode)

- **The api-client seam:** the endpoint map + the b64url helpers +
  the typed `WebauthnOptions`/`WebauthnAssertion` shapes
  (`register/begin` POST → options; `navigator.credentials.create`
  → the finish body; the login/assertion pair; the DELETE).
- **The MfaCard's passkey section:** "Security keys & passkeys" —
  the live credential list, the "Add passkey" button → begin →
  `navigator.credentials.create({publicKey: options})` → finish →
  the list refresh; the per-row remove (the password dialog — the
  TOTP disable's own shape). The unavailable-API copy
  (`navigator.credentials` absent — the jsdom fallback).
- **The login page's webauthn step:** the typed `webauthn_required`
  branch → the passkey step (the email + password stay in state —
  the begin posts them; the "Use your passkey" button runs
  begin → `navigator.credentials.get` → finish → the same redirect
  the plain login takes). The ceremony's refusals render inline
  (`webauthn_challenge_expired` / the connection error copy).
- **The StepUpPrompt's webauthn mode:** the refusal's
  `details.factor === "webauthn"` → the "Use your passkey" button →
  the assertion pair (the authenticated begin + the finish) →
  `onVerified()` — the host re-fires the mutation unchanged (the
  P138 contract).

### D. The e2e posture + the documentation batch

- **The passkey spec** (`e2e/passkey.spec.ts`, backend-gated by
  `E2E_API_URL`): the CDP `WebAuthn.addVirtualAuthenticator` (the
  probe-verified options — ctap2/internal/resident-key/UV) + the
  full journey — the demo login → the settings page → the MfaCard's
  passkey section → add passkey (the REAL browser ceremony) →
  logout → the password login takes the typed `webauthn_required`
  branch → the passkey ceremony → the dashboard. The teardown: the
  password re-auth'd DELETE of the credential (the substrate restore
  — the plain login re-verified; the session-286 screenshot
  doctrine: the demo substrate must end the spec MFA-free).
- **The docs batch:** the corpus manifest bump FIRST (backend
  2398+N / web 973+M / e2e 81+1 / the badge) + the pinned surfaces
  (README badge + the Frontend row / AGENTS + CLAUDE heads /
  CHANGELOG / DEPLOYMENT §13 ladder row v1.2.33 + the §12.11
  passkey runbook + the knobs) / API_CLI_Usage_Guide.md (the
  webauthn endpoint family + the webauthn_required contract + the
  privileged_mfa_required refusal — the version-line bump) / both
  posters / the sandbox skill (§8 numbers) / the `.env.example`
  (the four new knobs) / the screenshots (the passkey card + the
  login passkey step + the standing set) / the worklog + the
  session log (session_288.md).

## 2. The work items (TDD, RED-first)

- **A —** the dependency install + the pyproject pin → the
  software-authenticator test helper (`tests/security/
  software_authenticator.py` — the probe's ES256 machinery,
  parameterized) → the RED core suite
  (`tests/security/test_webauthn_p139.py`, ~34 tests: the rung
  pins, the registration journey, the login factor, the assertion
  finish, the sign-count anti-replay, the challenge TTL/consumption,
  the removal password-gate, the zero-regression pins, the RLS/
  redaction pins, the env sweep keys) → the rung v1.2.33 (both
  databases + the one-shot apply script, uncommitted per
  convention) → the models + the service + the endpoints + the
  login branch + the step-up stamp migration → the suite GREEN.
- **B —** the RED enforcement suite
  (`tests/security/test_privileged_role_enforcement_p139.py`,
  ~10 tests: the privileged grant refused for the MFA-less target;
  the totp-enabled target passes; the passkey-enabled target
  passes; the non-privileged grant untouched; the actor step-up
  gate still fires; the copy's doctrine) → the `Role.is_privileged`
  + the gate → GREEN.
- **C —** the RED web pair (the login webauthn step suite + the
  passkey card suite + the StepUpPrompt webauthn-mode branch) →
  the api-client seam + the card + the login branch + the prompt
  mode → GREEN.
- **D —** the passkey e2e spec (backend-gated) + the docs + corpus
  batch (manifest bumped FIRST) + the verification matrix + the
  screenshots + the worklog + the session log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2398+N**) · vitest **973+M/973+M** · tsc 0 ·
eslint 0 errors / 0 warnings · ruff 0 tree-wide · mypy ratchet
**683≤823 — ZERO growth** (the touched modules type clean; the new
test modules typed) · e2e:full **81+N** (the passkey spec rides the
gated set — its credential teardown restores the substrate; the
suite re-run ×2 clean) · rls_smoke **13/13** · the corpus gate (the
manifest bumped FIRST) · the Docker static gates (the version pins
at v1.2.33) · the doc-truth gates (re-run AFTER the doc batch) ·
the env sweep (the four new keys — all templated, zero drift) ·
the mobile-nav probe (the verdict #101) · the screenshots
(pixel-verified) · **schema v1.2.33** (the two tables + the column +
the two words — the census 37 → 39 objects / 123 → 129 policies /
34 covered tables, all pinned) · the app-role GRANTs pin (the
fresh-load assertion — the session-284 lesson, never repeated).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **The MFA e2e journey** (the playwright second-factor walk for the
   TOTP path — the register's row 2, unchanged).
2. **The P136 MFA-trio ratelimit retrofit** (status/confirm/
   deactivate — posture parity; unchanged).
3. **The forced-reset escalation** for breach-alert hits (unchanged).
4. **The passkey passwordless login** (the discoverable-credential
   flow — begin without email/password; a product decision away).
5. **The H-01 live half** — the sandbox `DELIVERED` receipt (the
   standing no-daemon constraint).
6. **Audit 1's F-05 deeper half** — the read-only-transaction
   doctrine for the PDF route (architectural).
7. **Audit 1's I-03's cash-discount half** — the prompt-payment
   cash-discount display (the product decision + the schema rung).
8. **The long-term register (unchanged):** the live Docker build
   proof (the no-daemon constraint, standing) · the IRAS API filing.
