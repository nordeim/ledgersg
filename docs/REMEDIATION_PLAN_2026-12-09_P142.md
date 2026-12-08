# Remediation Plan — P142: the PASSKEY PASSWORDLESS LOGIN (the register's head) + the WebAuthn login-path gate repair (this session's live find) + the orchestrator colour-constant BYTE PIN (the display-mangling trap's structural closure)

> **Date:** 2026-12-09 · **Sprint:** P142 · **Session:** 294
> **Source register:** the two 2026-12-08 independent audits (committed
> `b8e097fc`, both auditing HEAD `314620ed` = the P127 tree;
> re-validated finding-by-finding in every P128–P141 plan's §0 ledger —
> both audits' own fix lists are CLOSED). This sprint executes **the
> P141 plan's §4 register row 1** — the passkey passwordless login
> (the P138/P139 MFA arc's product head: a user with a live passkey
> signs in with the passkey alone — the email identifies, the
> possession proof authenticates, the password is never involved) —
> plus **two live finds of this session's own audit walk**:
>
> 1. **The WebAuthn login-path gate bypass (§B):**
>    `webauthn_service.begin_login` re-verifies the password through
>    `authenticate()` DIRECTLY — never through `login_user`'s gate
>    family — so the P101 lockout and the P141 forced-reset escalation
>    are BYPASSABLE through the direct
>    `POST /api/v1/auth/webauthn/login/begin/` path: a LOCKED or
>    breach-flagged account with the correct password and a live
>    passkey mints a full session. Proven live this session on the dev
>    stack (the deterministic probe: the demo account locked for 9
>    minutes — the password login refuses `account_locked` while the
>    direct webauthn begin passes the password verdict and proceeds to
>    the no-credential check; the `password_reset_required_at` flag
>    probes identically). Additionally the WebAuthn login path never
>    runs the P138 breach screen (`screen_login` is called ONLY at
>    `auth_service.login_user` — the password path; the passkey
>    two-factor path's session mint at `finish_assertion` skips the
>    calm rider entirely).
> 2. **The display-mangling trap (§C — investigated, found to be a
>    PHANTOM, closed with a byte pin):** the planning walk's
>    "orchestrator colour-constant regression" (the six constants
>    "still `RED='\033'` — the P128 fix never landed") was itself a
>    DISPLAY artifact — the shell tool's transport EATS the literal
>    `[0;31m` sequences, so a bare display of the styled constant
>    `RED='\033[0;31m'` reads as the bare-ESC "bug" (the sandbox
>    skill's own §9 lesson). The transport-safe probe (byte-counting,
>    never printing the constants) proved the constants were ALWAYS
>    styled — at the working tree, HEAD, the P128 commit, AND the P128
>    parent; the P128 commit's own "colour-code repair" was a repair
>    of a bug that never existed (its 3-hunk patch is consistent with
>    nothing having been wrong). The REAL defect the trap exposes: no
>    gate pinned the bytes, so TWO sessions (P128 and this one) each
>    burned an investigation on a mangled display. §C lands the byte
>    pin (the trap class's structural closure) instead of a repair.
>
> - **This session's re-validation at HEAD `39bb5f19`:** the
>   environment was the RECOVERED-DATA rebuild (the session-288 shape:
>   the PG data directory survived the recycle with BOTH databases at
>   v1.2.34 — the honest census 39/129 on both — and was recovered
>   through the §9 housekeeping-dir repair; Redis 7.2.5, the backend
>   venv and node_modules were rebuilt from source; both dev servers
>   re-daemonized; the demo substrate survived intact — the login
>   200). The standing baselines reproduced EXACTLY before any change:
>   backend **2486** · vitest **1000/1000** · tsc 0 · eslint 0/0 · ruff
>   0 tree-wide · mypy **683/823 — zero growth** · the env sweep zero
>   drift · the mobile-nav probe **17/17 (verdict #104: NO TailwindCSS
>   v4 bug)** · the translate probe PASS (sequential). The register's
>   head re-probed at HEAD: `begin_login` requires email+password
>   (webauthn_service.py:254-278) and no passwordless begin exists;
>   the login page's passkey surface is the `webauthn_required`
>   second-factor step only (page.tsx:95-206).
>
> **The design doctrine:** leg A rides NO schema rung (the
> `webauthn_challenge.kind` text column gains the value
> `"passwordless"` — a column VALUE, not a column change; **v1.2.34
> holds, the census UNCHANGED at 39/129/34**). The no-enumeration
> doctrine at the unauthenticated begin: an unknown email, an inactive
> account, or a known email with no live passkey ALL answer the SAME
> synthesized 200 options payload (a fresh random challenge, a single
> dummy allow-credential descriptor, NO challenge row minted) —
> indistinguishable from a real single-passkey user's answer; the
> browser simply fails to find the passkey and the ceremony dies
> client-side (the `request_password_reset` always-calm precedent).
> A LOCKED or P141-FLAGGED account answers the TYPED refusal
> (`account_locked` / `password_reset_required`) — the login_user
> precedent's own trade: the actionable copy for the legitimate user
> outweighs the enumeration residual (the lock screen already names
> the minutes; the escalation copy already routes to the reset flow).
> Legs B and C are pure posture repairs on existing seams.

## 0. The validation ledger (this session's re-validation at HEAD `39bb5f19`)

| ID | Sev | Status | This session's re-validation |
|---|---|---|---|
| the register row 1 (the passkey passwordless login) | product head | OPEN — this sprint | `begin_login` (webauthn_service.py:254-278) requires email+password; no passwordless begin exists anywhere in the service/urls/views tree (grep: zero `passwordless` hits in apps/backend). The login page carries only the `webauthn_required` second-factor step. The register's row is executable as designed. |
| the WebAuthn login-path gate bypass (this session's find #1) | **High (posture)** | OPEN — this sprint | `begin_login` calls `authenticate()` directly (webauthn_service.py:262) — Django's ModelBackend never checks `locked_until` (the lockout lives in `login_user`'s own logic, auth_service.py:126-135). No `locked_until`, no `password_reset_required_at`, no `screen_login` anywhere on the begin/finish path (grep: `screen_login` has exactly ONE caller — auth_service.py:226). Live proof this session: the demo account locked 9 minutes → the password login answers `account_locked` while `POST /auth/webauthn/login/begin/` with the CORRECT password proceeds past the verdict to the no-credential check (would mint a session for a passkey holder); the P141 flag probes identically. The UI flow never exposes the bypass (the login page only reaches the passkey step through `login_user`'s own `webauthn_required` raise — which the gates precede) — but the API contract is the security boundary, and it is open. |
| the display-mangling trap (this session's find #2 — a PHANTOM, closed with a byte pin) | **process defect, not a code defect** | OPEN — this sprint | The planning walk's probes (grep + a python regex probe through the Bash tool) both displayed `RED='\033'` — the transport ate `[0;31m`. The transport-safe probe (git blobs compared in-process, only booleans printed) proved all six constants styled at every revision since before P128. The real gap: NO gate pins the bytes — the trap class stays open for every future agent. §C lands the pin. |
| the register's remaining rows 2–6 | — | FORWARD (unchanged) | The H-01 live half (the no-daemon constraint); audit 1's F-05 deeper half; the I-03 cash-discount half; the forced-reset e2e journey; the long-term register (the live Docker build proof, the IRAS API filing). |

## 1. The design (the legs, TDD RED-first)

### A. The passkey passwordless login (the backend + web legs, NO schema rung)

**A1 — the service: `begin_passwordless(email)`.** The email-identified,
password-free ceremony (the maximally-compatible shape — the allow-list
approach serves BOTH discoverable and non-discoverable credentials;
an email-less discoverable-only flow would require the challenge row's
user FK to become nullable AND would exclude security-key users —
the register's own "product decision" resolved here):

- The user lookup (`email.lower()`, active — the `request_password_reset`
  shape).
- **The gate order (mirroring `login_user`'s own order, minus the
  password verdict):**
  1. `locked_until > now` → the typed `account_locked` (with the
     minutes copy); a stale lock resets the counter (the login_user
     shape verbatim).
  2. `password_reset_required_at is not None` → the typed
     `password_reset_required` (the P141 conservative doctrine: a
     flagged account mints no session on ANY factor path until the
     suspect password is retired — the passkey path must not bypass
     the escalation).
  3. No user / inactive / no live credential → **the synthesized
     options** (a fresh random 32-byte challenge, ONE dummy
     allow-credential descriptor, NO challenge row minted) — the
     uniform 200, byte-shape-indistinguishable from a single-passkey
     user's real answer (the no-enumeration doctrine).
  4. The gates pass → mint the challenge row `kind="passwordless"` +
     the assertion options with the user's live credentials as the
     allow-list.

**A2 — the finish: the `"passwordless"` branch.** `finish_assertion`'s
kind dispatch: `kind in ("login", "passwordless")` → the same mint path
(the LOGIN audit row + `screen_login(user)` (§B's rider — the calm
breach screen now fires at EVERY login-path session mint) +
`generate_tokens` + the login_view response shape). The challenge's
kind is the branch — the finish needs no other change.

**A3 — the endpoint.** `POST /api/v1/auth/webauthn/passwordless/begin/`
(AllowAny; the ratelimit pair `webauthn_login_ip` +
`webauthn_login_user` — the login family's OWN knobs, no new env
keys). The serializer: `PasswordlessBeginSerializer` (email only).
The typed refusal mapping: `account_locked` → 401;
`password_reset_required` → 401; the synthesized/real options → 200.

**A4 — the web branch (RED-first).** The login page gains the
"Sign in with a passkey" alternate submit path — a secondary button
beneath the Sign In button (the email field is shared; the password
field is bypassed): on click → `webAuthnAvailable()` pre-check (the
no-API copy) → POST the passwordless begin with `{email}` →
`getPasskeyAssertion` → POST the assertion finish → `completeLogin` →
the same redirect contract. The typed failures render the calm
actionable copy (`account_locked` / `password_reset_required` — the
same doctrine as `handleSubmit`; the browser-ceremony failures get the
generic retry copy).

**A5 — the tests (RED-first).**
`tests/security/test_passwordless_login_p142.py` (~12 tests): the
no-enumeration trio (unknown email / inactive / no-credential each
answer the SAME synthesized 200 shape with NO challenge row minted);
the locked pin (the typed 401 with the minutes copy); the stale-lock
reset pin; the P141-conservation pin (the flagged user's begin is
refused typed — no session on any path); the happy path (a real
credential → the row minted `kind="passwordless"` + the allow-list);
the finish branch (the passwordless kind mints the JWT pair + the
LOGIN audit row + the screen rider); the URL/route pin; the ratelimit
decorator pin (the standing static shape); the serializer pin (email
only — the password field is REJECTED); the challenge-supersede pin
(a fresh begin supersedes the live predecessor row).

`src/app/(auth)/login/__tests__/login-passwordless.test.tsx` (~4
tests): the button renders beside Sign In; the flow posts
passwordless-begin → assertion-finish with the shared email (the
mocked api + ceremony); the `account_locked` typed copy renders the
backend message (never masked); the webAuthnAvailable()-false case
renders the no-API copy.

### B. The WebAuthn login-path gate repair (this session's live find #1)

**B1 — `begin_login` gains the gate family** (the same seams as A1 —
before the challenge mint):
1. The locked gate (typed `account_locked`; the stale-lock reset).
2. The P141 forced-reset gate (typed `password_reset_required`).
The password verdict (`authenticate()`) stays; `is_active` already
refuses. The no-credential check stays LAST (a locked passkey-less
user sees `account_locked`, not `webauthn_no_credential` — the
login_user ordering: the lockout gate precedes everything).

**B2 — `finish_assertion`'s login branch gains the breach rider.**
`screen_login(user)` before `generate_tokens` (the login_user
placement verbatim — the calm rider fires at EVERY login-path session
mint: the password path, the passkey two-factor path, and the new
passwordless path; its own failure never surfaces — the availability
doctrine).

**B3 — the tests (RED-first).**
`tests/security/test_webauthn_login_gates_p142.py` (~7 tests): the
locked pin (locked + correct password + a live credential → the begin
refuses `account_locked`, no challenge minted); the lockout-ordering
pin (locked + WRONG password → `account_locked`, not
`invalid_credentials` — the login_user order); the P141 pin (the
flagged user's begin refuses typed); the stale-lock pin; the
finish-fires-the-screen pin (a corpus-hit user's login branch runs
`screen_login` — the P138 fixture shape); the no-credential-ordering
pin for the locked passkey-less user; the existing-happy-path
zero-regression pin (the unlocked unflagged begin is byte-identical).

### C. The orchestrator colour-constant BYTE PIN (the display-mangling trap's structural closure)

**C0 the truth (this session's transport-safe verification):** the six
constants on disk are and always were the styled CSI shape (verified
against the working tree, the HEAD blob, the P128 commit, and its
parent, all six styled at every revision; the probe counts bytes and
prints only booleans, so the transport can never mangle its output).
The "regression" the planning walk found, and that the P128 commit
message itself claims to have repaired, was a DISPLAY artifact: the
shell tool's transport eats the literal styling sequences, so every
displayed copy of the line reads as the bare-ESC "bug". No repair is
needed; the file is correct; the orchestrator version stays 2.8.0.

**C1 the byte pin (the real closure):** the p110 gate (the
orchestrator's own standing gate family) gains
`test_the_colour_constants_carry_styling_sequences` — the six
constants must each match the styled CSI shape, with the docstring
naming the trap ("if this reads as the bare-ESC shape, suspect the
DISPLAY transport, not the file"). This is the pin that would have
saved BOTH the P128 session's phantom repair and this session's
phantom investigation: the gate reads the file from disk
(transport-safe), so the next agent who sees a mangled display checks
the gate instead of investigating a phantom.

### D. The documentation batch

The corpus manifest bumped FIRST (backend 2486+N / web 1000+M / e2e 83
unchanged / the badge recomputed) + the six pinned surfaces + the
badge; the CHANGELOG P142 row; the API guide **3.75.0** (the
passwordless begin endpoint + the typed refusal family + the curl
journey; the webauthn login begin's gate semantics documented); both
posters (the P142 row + the numbers); the sandbox skill §8 numbers +
this session's recovered-data rebuild note; the AGENTS/CLAUDE heads;
the `.env.example` re-verified (the sweep zero drift — no new knobs;
the file ships in the commit as the standing requirement); the Docker
documentation surfaces (README/AGENTS/CLAUDE — the 2.9.0 colour repair
note rides the standing Docker alternative sections); the worklog
entry + the session log; the screenshots (the session-294 capture
pair + the sprint's own surface).

## 2. The work items (TDD, RED-first)

- **A —** the RED passwordless suite → the service seam → the
  serializer → the view + the URL → GREEN.
- **B —** the RED gate-repair suite (the locked/flagged pins on
  `begin_login` + the finish's screen pin) → the gates + the rider →
  GREEN.
- **C —** the RED colour pin (the p110 gate) → the Python file-patch
  → the 2.9.0 bump → GREEN.
- **A-web —** the RED vitest suite → the login page's button + flow →
  GREEN → the full vitest + tsc + eslint re-runs.
- **D —** the docs batch (the manifest FIRST) + the screenshots + the
  worklog + the session log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2486 + ~19** — the passwordless batch + the gate
batch + the colour pin) · vitest **1004/1004** (1000 + 4) · tsc 0 ·
eslint 0 errors / 0 warnings · ruff 0 tree-wide · mypy ratchet
**683 ≤ 823 — ZERO growth** · e2e:full **83/83** (the standing
specs' logins stay password-path — the passwordless surface adds no
e2e this sprint; the virtual-authenticator e2e journey is REGISTERED
§4) · rls_smoke **13/13** · the corpus gate (the manifest bumped
FIRST) · the Docker static gates (the standing set + the new colour
pin — p93/p94/p95/p98/p104/p106/p110/p141) · the doc-truth gates ·
the env sweep (zero drift — no new knobs) · the mobile-nav probe (the
verdict #105) · the translate probe · the screenshots
(pixel-verified) · **schema v1.2.34 UNCHANGED** (the header/census
pins — no rung this sprint; the kind VALUE is not a schema change).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **The passwordless e2e journey** (the virtual-authenticator shape
   — Playwright's CDP WebAuthn machinery; a runner-level capability
   change, deliberately out of this sprint's scope).
2. **The H-01 live half** — the sandbox `DELIVERED` receipt (the
   standing no-daemon constraint).
3. **Audit 1's F-05 deeper half** — the read-only-transaction
   doctrine for the PDF route (architectural).
4. **Audit 1's I-03's cash-discount half** — the prompt-payment
   cash-discount display (the product decision + the schema rung).
5. **The forced-reset e2e journey** (the dedicated-pair +
   corpus-minted shape, registered P141).
6. **The long-term register (unchanged):** the live Docker build
   proof (the no-daemon constraint, standing) · the IRAS API filing.
