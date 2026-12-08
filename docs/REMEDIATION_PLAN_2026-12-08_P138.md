# Remediation Plan — P138: the P137 register re-executed (the per-operation MFA step-up + the breach-corpus screening + the security-alert emails) + the P136 app-role grants belt-and-braces + the session's documentation/deployment deliverables

> **Date:** 2026-12-08 · **Sprint:** P138 · **Session:** 286
> **Source register:** the two 2026-12-08 independent audits (committed
> `b8e097fc`, both auditing HEAD `314620ed` = the P127 tree;
> re-validated finding-by-finding in the P128 plan's §0 ledger and every
> P129–P136 plan since). This sprint re-executes **the P137 plan
> (`docs/REMEDIATION_PLAN_2026-12-08_P137.md`) whole** — the P137 sprint
> was planned in session 284 and executed to the e2e round-1 gate, but the
> sandbox was reset before the commit: the working tree was lost and only
> the plan + the session logs were pushed (`d0bd55e1`). The design below
> is the P137 plan's design, re-validated at this session's HEAD.
>
> - **The audit's finding (H-02, High):** "password-only auth with good
>   baseline (12-char policy, 5×/15-min lockout, throttled
>   register/refresh, rotating refresh + blacklist + session
>   inventory). No TOTP/WebAuthn/passkey, no step-up for
>   filing/payments/exports/role grants, no breach-corpus screening."
>   Impact: "one phished password yields full filing/payment/export
>   control; weakens the PDPA s24 reasonable-protection story for
>   privileged roles." Compliance: PDPA s24, OWASP A07.
> - **This session's re-validation at HEAD `d0bd55e1` (the P136 tree +
>   the two doc commits):** the P136 TOTP core stands (the baseline
>   reproduced: backend **2350 ×1** (63.42s) · vitest **961/961** ·
>   e2e:full **81/81 first-run clean** · tsc/eslint/ruff 0 · mypy
>   **683≤823** · env sweep zero drift · mobile-nav **17/17 — verdict
>   #99: NO TailwindCSS v4 bug** · rls_smoke **13/13 as ledgersg_app**).
>   The P137 surface re-probed: **zero `step_up` hits tree-wide** (grep
>   re-executed), **zero breach-corpus surfaces** (grep re-executed; the
>   four stock Django validators at base.py:179–193 re-read), the four
>   seams re-read in full — `file_return` (return_service.py:409 — the
>   review/override gates, no second-factor check anywhere),
>   `PaymentService.allocate` (payment_service.py:572 — the P134 ack
>   flag the only gate), the audit-log CSV export (audit_log.py:128 —
>   permission gate only), `change_member_role` (membership_service.py:343
>   — hierarchy gates only). The P136 machinery the step-up rides
>   re-read in full (`mfa_service.py` — `_gate_locked` /
>   `_matched_counter` / `_record_success` / `_record_wrong_code` /
>   `_emit_mfa_audit`; `common/mfa_crypto.py`; `TotpDevice`). Confirmed:
>   the P137 register is executable exactly as planned.
>
> **The live catch this session (folded into this sprint, belt-and-braces):**
> the session-284 walk hit a live rls_smoke failure — the §P136 rung
> created `core.totp_device` / `core.totp_recovery_code` without explicit
> app-role GRANTs (a fresh full-file load is covered by §15's `ALTER
> DEFAULT PRIVILEGES` — proven live this session on a scratch DB — but a
> rung applied to a live database by a one-shot script can land the tables
> without `ledgersg_app` privileges, and the serving role then 500s at the
> login seam). The session-284 fix — explicit GRANTs in the rung section —
> was lost with the tree. This sprint lands it: the §P136 section gains
> the explicit per-table GRANTs (the self-contained-rung doctrine — a rung
> never depends on the creator role's default privileges), plus a test pin
> that asserts the two tables carry the app-role grants after a fresh
> load.

**The design doctrine (from the P137 plan, unchanged):** the step-up
rides the P136 TOTP core — a **5-minute re-verification window** (the
GitHub-sudo / Google-re-auth pattern: a fresh authenticator code opens a
short window; each sensitive op within the window proceeds) stamped on
the device row. MFA stays **opt-in and user-scoped**: an actor WITHOUT a
confirmed device is untouched at every seam (zero regression, pinned by
test) — the mandatory-privileged-role enforcement is the WebAuthn
sprint's register. The breach screening is **fail-open honest** (the
availability doctrine): a corpus file that is unset or missing means
screening is off (disclosed in the plan + the DEPLOYMENT runbook) —
never a boot gate, never a login blocker; the alert email + the audit
row are the observability, the once-stamp on `core.app_user` is the
dedup. One schema rung: **v1.2.32** (two ALTER-column adds + the audit
vocabulary's two new words — `MFA_STEP_UP` + `BREACH_ALERT` — riding the
P102c re-ADD ladder; the domain-object census is UNCHANGED: 37 objects /
123 policies / 32 covered tables, columns only).

## 0. The validation ledger (this session's re-validation at HEAD `d0bd55e1`)

Re-checked finding-by-finding before planning. The audit arcs'
remaining open rows:

| ID | Sev | Status | This session's re-validation |
|---|---|---|---|
| audit 2 H-02 (the step-up + breach-corpus + alert-email legs) | High | OPEN — this sprint (the P137 register re-executed) | Zero step-up surfaces (grep re-executed: zero `step_up\|step-up\|last_step_up` hits). The four seams re-read in full — no second-factor check at any. Zero breach-corpus surfaces; the four stock Django password validators re-read (no breached-password validator). The email seam verified (`_deliver_reset_email` + the locmem outbox under pytest). Confirmed executable. |
| audit 2 H-02 (the WebAuthn/passkey leg) | High | FORWARD | Needs the browser-credential surface + its own e2e posture (the virtual-authenticator CDP story) + its own schema class — one plan-sized sprint, registered forward (the P136 doctrine: each leg its own care). |
| audit 2 H-02 rider (the MFA e2e journey) | Medium | FORWARD | The playwright second-factor walk needs the e2e runner's dev-DB reset dance to be MFA-aware — its own spec with its own fixture care, not slipped in. |
| audit 2 H-01 live half | High | FORWARD (stays) | The code half stands (P119/P129); the LIVE half needs a daemon/network-equipped host with live Storecove AP credentials — not executable in this sandbox (the standing constraint). |
| audit 1 F-05 deeper half | Medium | FORWARD (stays) | The read-only-transaction doctrine for the PDF route — architectural (the P134 §4 standing row). |
| audit 1 I-03's cash-discount half | Informational | FORWARD (stays) | The prompt-payment cash-discount display needs the product decision + a schema rung (the P135 §4 standing row). |
| **NEW — the §P136 rung's missing explicit app-role grants** | Medium (belt-and-braces) | **OPEN — this sprint** | A fresh full-file load covers the totp tables through §15's `ALTER DEFAULT PRIVILEGES` (proven on a scratch DB this session: 8 grant rows). But a rung applied to a LIVE database can land the tables without `ledgersg_app` privileges (the session-284 live catch; its fix was lost with the tree). The §P136 section gains the explicit per-table GRANTs — the self-contained-rung doctrine — plus a fresh-load test pin. |

**The baseline reproduced BEFORE any change (this session — the full-wipe
rebuild walked per the sandbox skill, all four services up: PG 5432,
Redis 6379, backend :8000 health 200, web :3000; both databases loaded
at v1.2.31, the demo substrate bootstrapped):** backend **2350 ×1**
(63.42s — after the §0-convention environment fixes: the app-role
password bootstrap + the test-DB reload that restores the §15 REVOKEs a
blanket GRANT had overridden) · vitest **961/961** (117 files) · tsc 0 ·
eslint 0 errors / 0 warnings · ruff 0 tree-wide · mypy ratchet 683≤823 ·
env sweep zero drift (backend 27 reads / 28 keys; web 1/2) · mobile-nav
17/17 (verdict #99) · e2e:full **81/81 first-run clean** · rls_smoke
13/13 as ledgersg_app.

## 1. The design (the legs, TDD RED-first — the P137 plan's design)

### A. The backend step-up core (the window + the endpoint + the four gates)

**A1 — the schema rung (v1.2.32, columns + vocabulary only).**
`ALTER TABLE core.totp_device ADD COLUMN IF NOT EXISTS last_step_up_at
TIMESTAMPTZ` + the COMMENT — the step-up window's stamp (NULL = no
window open; set by the step-up verify, read by every gate).
`ALTER TABLE core.app_user ADD COLUMN IF NOT EXISTS breach_alerted_at
TIMESTAMPTZ` + the COMMENT — the breach-alert once-stamp (NULL = the
user has not yet been alerted for the current corpus). The audit
vocabulary gains `MFA_STEP_UP` + `BREACH_ALERT` (the CHECK list + the
`append_event` auth-shape IN-list + the P102c-style re-ADD ladder
block — both words are auth-shape on core.app_user). The census
consequences, pinned honestly: **UNCHANGED** — 37 domain objects / 123
policies / 32 covered tables (columns only, no new tables). The Django
models gain the two fields (`TotpDevice.last_step_up_at` +
`AppUser.breach_alerted_at`, both `managed = False`). The
Django-to-schema step pins move v1.2.31 → v1.2.32. **The §P136 section
gains the explicit per-table GRANTs** (this sprint's belt-and-braces
live-catch fix): `GRANT SELECT, INSERT, UPDATE, DELETE ON
core.totp_device, core.totp_recovery_code TO ledgersg_app;` — a rung
must be self-contained regardless of the applying role.

**A2 — the service.** `mfa_service.step_up(user, code) → dict`:
requires the CONFIRMED device (typed `mfa_not_enabled` — you cannot
step up without the factor); rides the existing machinery verbatim —
`_gate_locked` (the device lockout), `_matched_counter` (the ±1-step
skew window), the anti-replay counter check, `_record_success` — and
additionally stamps `last_step_up_at = now`, emits the `MFA_STEP_UP`
audit row (the `_emit_mfa_audit` seam), returns `{"step_up_expires_at":
<iso>}`. A wrong code rides the device lockout counter exactly as the
login path (5 wrong → 15-minute lock — one shared failure budget, one
doctrine). `require_step_up(user_id, scope) → None`: the gate helper —
a confirmed device whose `last_step_up_at` is NULL or older than
`MFA_STEP_UP_TTL_SECONDS` (300, the domain constant — the P100
numbering doctrine: the window is a domain rule, not a knob) raises
the new typed `MfaStepUpRequired`; no confirmed device → return
silently (the opt-in zero-regression surface). The TTL boundary:
`now - last_step_up_at <= ttl` passes; one second past refuses.

**A3 — the typed exception.** `common/exceptions.py` gains
`MfaStepUpRequired(LedgerSGException)` — `status_code = 403` (an
AUTHENTICATED caller needing re-verification — deliberately NOT 401,
which the web api-client's refresh flow would swallow; the P134 409
precedent: the typed envelope is the retry contract), `default_code =
"mfa_step_up_required"`, the refusal IS the disclosure:
`details = {"ttl_seconds": 300, "scope": "<filing|payments|exports|
role_grants>"}` — a client renders the step-up prompt straight from
the 403 body and re-fires the op after the verify.

**A4 — the endpoint.** `POST /api/v1/auth/mfa/step-up/` body
`{"totp_code": "123456"}` → 200 `{"step_up_expires_at": "…"}`; the
typed `mfa_not_enabled` / `invalid_totp` / `mfa_locked` refusals ride
the P136 view pattern. Ratelimited: `@ratelimit(key="user_or_ip",
rate="config.ratelimits.mfa_stepup_user", block=True)` — the knob
`MFA_STEPUP_RATELIMIT_USER` (base default `5/minute`, dev raised) —
the one NEW surface gets the gate at birth. The serializer:
`MFAStepUpSerializer` (totp_code, the write-only 6-digit shape of the
login serializer's).

**A5 — the four seam gates (the audit's own list).**
1. **FILING** — `GSTReturnService.file_return`: `require_step_up(
   filed_by_id, scope="filing")` at the top of the atomic block (after
   the status/review/fallback gates, BEFORE the FILED mutation — the
   actor is `filed_by_id`).
2. **PAYMENTS** — `PaymentService.allocate`: `require_step_up(user_id,
   scope="payments")` when `user_id` is not None, before the allocation
   mutation (the P134 ack gate keeps its own precedence — the step-up
   check precedes it: an unverified actor never reaches the ack decision).
3. **EXPORTS** — `AuditLogExportView.get`: `require_step_up(
   request.user.id, scope="exports")` after `require_permission` (the
   CSV export is the audit's named export surface — the org's whole
   trail walks out).
4. **ROLE GRANTS** — `change_member_role`: `require_step_up(actor.id,
   scope="role_grants")` before the role mutation (the audit's "role
   grants" — any membership role change by an MFA-enabled actor; the
   hierarchy guards keep their own precedence).
Each gate: the MFA-enabled actor without a fresh window → the typed 403;
after `step_up` → the op proceeds byte-identically; the non-MFA actor
→ the op is UNCHANGED (the zero-regression pin, all four seams).

**A6 — the tests (RED first).**
`tests/security/test_mfa_step_up_p137.py`: (1) the endpoint: an
MFA-enabled user's step-up with a fresh code → 200 + the stamp + the
`MFA_STEP_UP` audit row; (2) a wrong code → `invalid_totp` + the
device counter increments; (3) the anti-replay: the login's code
replayed as the step-up code → refused; (4) a locked device →
`mfa_locked`; (5) the non-MFA user → `mfa_not_enabled`; (6) the
ratelimit knob's presence + the decorator wiring (the base.py pin);
(7–10) the four seams: the MFA actor refused typed 403 with the scope
in details; after step_up the op passes; the non-MFA actor unchanged
(the byte-identical pin); (11) the window boundary: a 4-minute-old
stamp passes, a 6-minute-old stamp refuses (the TTL pin); (12) the
schema rung: the v1.2.32 changelog + the two columns in the file + the
two vocabulary words + the census UNCHANGED at 37/123/32; (13) the
live-DB pins: the two columns exist in both databases; (14) the audit
shape: the MFA_STEP_UP row is auth-shape on core.app_user; (15) **the
§P136 grants pin: a fresh-load assertion that `core.totp_device` +
`core.totp_recovery_code` carry the `ledgersg_app` grants in the schema
file's §P136 section** (this sprint's belt-and-braces).

### B. The breach-corpus screening + the security-alert emails

**B1 — the service.** `apps/core/services/breach_screening_service.py`
— the corpus seam: `is_breached_password(password) → bool` (sha1-hex
per line, the HIBP export shape, against `BREACH_PASSWORD_CORPUS_FILE`;
comments + blank lines tolerated), `is_breached_email(email) → bool`
(sha256-hex of the trimmed-lowercased email per line, against
`BREACH_EMAIL_CORPUS_FILE`) — both read the corpus through a small
mtime-cached reader (a corpus file is read once per mtime generation,
not per call); unset knob or missing file → `False` (screening off, the
disclosed posture — NEVER a boot gate or a login blocker: the
availability doctrine). `screen_login(user)` — the login-path screen:
`is_breached_email(user.email)` AND `user.breach_alerted_at IS NULL` →
deliver the security-alert email + emit the `BREACH_ALERT` audit row
(auth shape) + stamp `breach_alerted_at` — wrapped in the calm
doctrine (an email failure logs, never blocks the login; the screen's
own failure is swallowed the same way — the login response is
identical either way). The sweep: `sweep_breach_corpus()` — the beat
task (`apps/core/tasks.py`, the `sweep_breach_clocks` precedent): for
every user not yet alerted whose email hits the corpus → the same
alert trio; the once-stamp dedups; the missing-corpus posture returns
`{"screened": 0}` quietly. The corpus knobs:
`BREACH_PASSWORD_CORPUS_FILE` / `BREACH_EMAIL_CORPUS_FILE` (default ""
— screening off; dev sets the repo's `data/` sample pair as the
demonstrated posture; `.env.example` gains both, comment-documented).

**B2 — the password validator.** `apps/core/validators.py` —
`BreachCorpusPasswordValidator` (the Django `validate_password` hook,
wired into `AUTH_PASSWORD_VALIDATORS` at position 5): a password whose
sha1 hits the corpus → the Django `ValidationError` ("This password
appears in a known data breach…"). The corpus unset/missing → skip
silently (the same availability doctrine). This closes the
NIST-800-63B breached-password rejection at BOTH consumption sites
(the register serializer's `validate_password` + the change-password
path's) with ONE validator.

**B3 — the email.** `core/email/breach_alert_email.txt` (the
`_deliver_reset_email` pattern: the plain-text body, the DEFAULT_FROM
sender, the console backend in dev / the real backend in production
per DEPLOYMENT) — the copy: the disclosure (the address appeared in a
third-party breach corpus), the remedy (change the password now — the
reset link's `/forgot-password` path), the no-click hygiene note. The
deliver: `_deliver_breach_alert_email(user)` inside the service.

**B4 — the tests (RED first).**
`tests/security/test_breach_screening_p137.py`: (1) the password
validator: a corpus-hit password refused at registration AND at
password-change (both consumption sites); (2) a non-hit password
passes with the same corpus; (3) the unset/missing corpus → both
validators skip (the availability pin); (4) the email screen: a
corpus-hit user logging in → the security-alert email in the outbox +
the `BREACH_ALERT` audit row + the once-stamp; (5) the second login →
NO second email (the once-stamp dedup); (6) the email delivery
failure → the login still succeeds (the calm pin); (7) the sweep: a
new corpus entry + the sweep task → the alert for the not-yet-alerted
user, nothing for the already-alerted one; (8) the sweep with no
corpus → the quiet zero; (9) the corpus reader: comments/blank lines
tolerated, the mtime cache (the file re-read after a rewrite); (10)
the schema pins: the column + the vocabulary word + the live-DB
column.

### C. The web half (the shared step-up prompt + the four mounts)

**C1 — the api-client seam.** `endpoints.auth.mfaStepUp` + the typed
method; the 403 branch is already carried by `ApiError.code` (the P134
seam — nothing new at the transport).

**C2 — the shared component.**
`src/app/(dashboard)/_components/step-up-prompt.tsx`: the typed-403
surface — the Alert + the actionable copy ("This action needs a fresh
two-factor code — the window is 5 minutes"), the 6-digit input (the
`one-time-code` autocomplete, the P136 login-step styling), the Verify
button (POST step-up → `onVerified()` → the host re-fires its
mutation), the Cancel; the `invalid_totp` / `mfa_locked` refusals
render inline (the `refusalMessage` seam).

**C3 — the four mounts.** The two payment forms (make/receive — the
P134 filed-period precedent mount points: the mutation's `onError`
branches on `code === "mfa_step_up_required"` → the prompt state; the
`onVerified` re-fires the same mutation), the reports page's file
action (`useFileGSTReturn.mutate`'s error branch), the settings
audit-log card's export button, the members card's role-change dialog.
The non-MFA actor sees NOTHING (the 403 never fires server-side).

**C4 — the tests (RED first).** The component suite (the prompt renders
from a typed 403-shaped rejection; the verify posts the code + fires
`onVerified`; the cancel dismisses; the `invalid_totp` inline copy;
the busy state) + one branch test per mount (the payment form's
`mfa_step_up_required` rejection renders the prompt; the verified
retry re-fires the mutation) — the established RTL/mock shapes of the
banking forms' suites.

### D. The documentation + corpus batch + the session deliverables

The corpus manifest bump FIRST (backend 2350+N / web 961+M / the
badge) + the seven pinned surfaces · DEPLOYMENT (the P138 revision
preamble + **§12.10 the step-up runbook** [the window semantics + the
four gated ops + the operator's corpus-posture note] + §13's v1.2.32
ladder rung + **the §0-to-§16 full step-by-step rewrite** [the fresh
host walk: clone → PG → Redis → venv → web → verify — the user-mandated
deployment guide]) · API_CLI_Usage_Guide.md (the step-up endpoint +
the four gates' 403 contract + the breach-screening ops note — the
version-line bump) · CHANGELOG · AGENTS/CLAUDE/README heads · both
posters · the sandbox skill (§8's numbers + this session's
environment-rebuild notes) · the `.env.example` (the two corpus knobs +
the ratelimit knob) · the screenshots (the 8 standing surfaces + the
sprint's own — the settings MFA card, a step-up surface) · the worklog
+ the session log. The Docker backend contained-stack improvement
pass (docker-compose.yml's corpus-knob passthrough +
`docker-initdb/02-test-db.sh` + `backend_api_service_docker.sh` +
`tests/check_docker_health.py` — the seamless containerized backend
the user mandated; the four static Docker gates re-run green).

## 2. The work items (TDD, RED-first)

- **A —** the RED step-up suite (~15 tests) → the schema rung v1.2.32
  (both databases + the pins + the §P136 grants belt-and-braces) → the
  model fields + the exception + the service pair (step_up /
  require_step_up) + the endpoint + the ratelimit + the four seam
  gates → the suite GREEN.
- **B —** the RED breach-screening suite (~10 tests) → the service +
  the validator + the email template + the login hook + the beat task
  + the seed row → the suite GREEN.
- **C —** the RED web pair (the prompt component + the four mounts) →
  the component + the api-client seam + the mounts → GREEN.
- **D —** the docs + corpus batch (manifest bumped FIRST) + the
  verification matrix + the screenshots + the Docker improvement pass
  + the DEPLOYMENT step-by-step rewrite + the worklog + the session
  log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2350+N**) · vitest **961+M/961+M** · tsc 0 · eslint
0 errors / 0 warnings · ruff 0 tree-wide · mypy ratchet **683≤823 —
ZERO growth** (the touched modules type clean; the new test modules
typed) · e2e:full **81/81 ×2** (unchanged — no e2e spec this sprint;
the MFA e2e journey stays its own registered-forward row with its
DB-reset care) · rls_smoke **13/13** · the corpus gate (manifest bumped
FIRST) · the Docker static gates (the version pins at v1.2.32) · the
doc-truth gates (re-run AFTER the doc batch) · the env sweep (the
three new keys — all templated, zero drift) · the mobile-nav probe
(the HUNDREDTH verdict) · the screenshots (pixel-verified) ·
**schema v1.2.32** (the two columns + the two words — the census
UNCHANGED at 37/123/32, all pinned) · the §P136 grants pin (the
fresh-load assertion).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **H-02's third sprint — the WebAuthn/passkey half** for
   approvers/admins (the browser-credential surface + its own e2e
   posture [the virtual-authenticator CDP story] + the
   privileged-role enforcement): the audit's own fix list's last
   auth leg, one plan-sized sprint.
2. **The MFA e2e journey** (the playwright second-factor walk): the
   e2e runner's dev-DB reset dance needs MFA-aware isolation — its own
   spec with its own fixture care, not slipped in.
3. **The P136 MFA-trio ratelimit retrofit** (status/confirm/deactivate
   — posture parity with the step-up endpoint; their brute-force
   surface is already covered by the device-scoped lockout).
4. **The forced-reset escalation** for breach-alert hits (the
   once-alerted user is advised, not forced — the NIST forced-reset
   flag + its login refusal is a product decision away).
5. **The H-01 live half** — the sandbox `DELIVERED` receipt: needs a
   daemon/network-equipped host with live Storecove AP credentials
   (the code half closed P119/P129; the standing constraint).
6. **Audit 1's F-05 deeper half** — the read-only-transaction doctrine
   for the PDF route (architectural; the P134 §4 row).
7. **Audit 1's I-03's cash-discount half** — the prompt-payment
   cash-discount display (the product decision + the schema rung).
8. **The long-term register (unchanged):** the live Docker build proof
   (the no-daemon constraint, standing) · the IRAS API filing.
