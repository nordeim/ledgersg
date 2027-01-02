# Deployment Guide — LedgerSG

**Deploy the entire application (backend + frontend) on a freshly installed
host, starting from `git clone`.** LedgerSG ships as two applications over
one PostgreSQL database plus one Redis: a Django 6 REST API (`apps/backend`),
a Next.js 16 web app (`apps/web`), PostgreSQL 16+ with a hand-written SQL
schema (the source of truth — Django migrations are permanently disabled),
and Redis (the Django cache AND the Celery broker).
**This revision (2026-12-31, session 677 / P336 — the five new independent
reports validated + the P335 §3 standing register executed; plan:
`docs/REMEDIATION_PLAN_2026-12-31_P336.md`; schema rung unchanged in this
tree, v1.2.108)**: the authentication and MFA integrity family — adding a
passkey (or a TOTP device) to an account that already holds a confirmed
factor now needs a fresh step-up window stamped for scope `factor_add`
(typed **403** `mfa_step_up_required`, `details.scope=factor_add`); the
passkey sign-in entry points refuse a user with a CONFIRMED TOTP device
with the typed **401** `mfa_required` (the password+TOTP lane is the only
lane; the passwordless begin stays state-blind and refuses at the
finish); a logout that presents NO refresh credential now revokes the
CALLER's own session lineage (the access token's sid — later requests
with that access token answer 401 `access_revoked`, its refresh token
401 `refresh_revoked`); the organisation policy PUT carries the
`org_policy` step-up scope; the F7 request carries both halves of the
filing gate; the re-auth lockout lane is keyed per session lineage;
`mfa_unlock_totp_device --as-user` records the operator in the audit
row. **Deployment consequences:** the contained Docker stack's
api/celery/beat services run under the `config.settings.service`
profile (the Docker section below carries the consequences); the
canonical backend test invocation is `make test` from `apps/backend`
(5764+ tests — the per-app `apps/*/tests/` trees are collected by the
bare form); the detailed fresh-host walk in §2 now carries every
command with its expected result. Environment notes: none new — the
P333/P335 notes below still apply.

**This revision (2026-12-30, session 675 / P335 — the P334 follow-through
under fresh eyes + the narrow Origin arm; plan:
`docs/REMEDIATION_PLAN_2026-12-30_P335.md`; schema rung unchanged,
v1.2.108)**: the four cookie-bearing auth sites (login, refresh, logout,
the WebAuthn assertion finish) refuse a browser request whose `Origin`
is neither the API's own host nor CORS-allowed — the typed **403**
`cross_site_request_refused`, the same refusal the P333 `Sec-Fetch-Site`
arm answers (the two shapes it closed: a `same-site` sibling subdomain
and a browser without Fetch Metadata; §12.9b's "the Origin arm"
paragraph carries the rule). `REQUIRE_FILING_MFA=` blank (or padded —
`" true "`) means the profile default (production `true`, development
`false`); the strict gate now also covers the F7 deadline extension
(§12.9b). Every typed refusal from the auth and GST views carries
`details` (always present, `{}` when none). The re-auth lockout lane
no longer refuses a correct password in the sliver between a lock's
expiry and the cache's removal of its key. `backend_api_service_docker.sh`
stops its seed on SIGTERM (the trap was `EXIT`-only: a CI timeout could
not stop the seeding). The counts: pytest **6124** (+11), vitest
**1565** (+1, 195 files), `test:e2e:full` **96** (+2 in the `mobile-nav` project)..
Web tier (no deployment step changes): the F7 deadline dialog fits a
phone-landscape viewport; the drawer's page behind is `inert` while it
is open, its height carries a `vh` fallback behind the `dvh` rule; the
reports step-up lanes reset on an organisation switch. Environment
notes: none new — the P333 notes below still apply.

**This revision (2026-12-30, session 671 / P333 — the P330–P332 diffs under
fresh eyes + the un-dispositioned report-4 rows; plan:
`docs/REMEDIATION_PLAN_2026-12-30_P333.md`)**: the GST period-creation
loop is one atomic block (a refusal at period N rolls back every period;
the typed 409 carries its `details`); the apportionment allocation drops
zero-cent legs (a tiny-share account no longer refuses the whole GL
adjustment); the direct pool counts only posting purchase documents;
generating an F5 for a FILED/AMENDED return answers the documented typed
**409** `return_filed_immutable`; a date-expired F7 refuses compute/review
with `f7_request_expired`; the auth endpoints that set cookies refuse a
browser `Sec-Fetch-Site: cross-site` request with the typed **403**
`cross_site_request_refused` (API clients send no such header and are
unaffected; the split-host mirror is same-site); the production key
custody checks compare decoded key bytes (whitespace-padded published
literals are refused); the amend dialog surfaces every typed refusal; the
Playwright default run carries a `mobile-nav` project (Pixel 5) for the
drawer contract (86 tests unchanged). Environment notes from the rebuild:
the fresh-host quick path in §2 includes the `ledgersg_app` dev-parity
password line the direct-connection RLS tests need — do not skip it; set
`LOG_DIR` in `.env` to a directory you own when `/var/log/ledgersg` is not
writable (§8).

**This revision (2026-12-29, session 656 / P324 — the r5 audit
register executed: the filing-evidence integrity closure)**: THE
SCHEMA RUNG v1.2.105 adds the two evidence columns the closure rides
(``gst.return.computed_boxes_snapshot`` — the immutable full-21-box
compute-time snapshot persisted AT THE COMPUTE, and
``gst.return.review_evidence`` — the per-box review-stage override
records; both nullable, the census HOLDS 48/158, a fresh load carries
v1.2.105 directly). The filing declaration now builds its
``computed_snapshot`` from the COMPUTE'S OWN WORD (never the row the
review already overwrote — the r5 N-2 exhibit: the statutory evidence
recorded REVIEWED figures as "computed" and hashed the wrong baseline;
the legacy pre-rung lane discloses ``snapshot_source:
"row_at_filing"``), and the review-stage overrides ride the
declaration's ``overrides`` array with the reviewer/reason/at
evidence. The apportionment posting derives its journal amount from
the figure ACTUALLY FILED (filed Box 7 − directly-attributable input
tax, cent-quantised; P330: a NEGATIVE derivation — the filed Box 7
below the directly-attributable input tax — posts the CONTROLLED
REDUCTION, Cr 1600 / Dr the direct pool's expense accounts, so the
ledger's 1600 equals the FILED Box 7 on the F5 and the F7 paths
alike; the pre-P330 ``derived_negative`` skip left the ledger
claiming the full direct figure against a smaller statutory row —
the 2026-12-29 auditors' S$8.00 exhibit). The F7 supersession block relocated ABOVE the filing's own
save (the ``supersession_reversal`` evidence now PERSISTS — the r5
M-1 exhibit: the POST response showed the entry id, a later GET
returned none), the reversal is the typed result (the refusal
distinguishable from nothing-to-reverse — ``no_entry_to_reverse``
vs ``reversal_refused: <cause>`` — the r5 M-2), the org detail
PATCH's unknown-field gate is the typed 400 (the r5 M-3 — the
settings PATCH's own P223 shape on the detail lane), the org-PATCH
date fixtures are month-end (the r5 M-4 — the day-28 fixtures failed
on the 29th-31st), and Payment's org FK carries the ORM PROTECT
mirror (the r5 M-5 — the DDL said RESTRICT since v1.2.100). The
fresh-host step-by-step below is unchanged in shape (the §"Step-by-
step overview" steps 1–11); the backend expect-line reads v1.2.105.

**This revision (2026-12-27, session 632 / P312 — the P311 register
executed: the apportionment posting's honest lanes, THE RUNG v1.2.103
the statutory-evidence org-FK RESTRICT, the robustness truths + the
populated-upgrade parity drill)**: the filing seam's apportionment
posting now moves ABOVE the status save with the entry-date candidates
[today, period_end] (the early/out-of-order filing lanes post dated the
period end), rides its own savepoint, and every skip lane (degenerate
pool, no open fiscal period, posting error) is OPERATOR-VISIBLE in
``filing_declaration.apportionment_gl`` — never silently swallowed;
the amend seam mirrors the same disclosure honesty. THE SCHEMA RUNG
v1.2.103: ``gst.threshold_snapshot`` + ``banking.bank_transaction``
org FKs CASCADE → RESTRICT (an org with statutory rows refuses
deletion; the census HOLDS 48/158). The robustness truths: the restore
runbook's fail-closed rewrite (restore into FRESH names +
``ON_ERROR_STOP=1``, the switch only after verification), the port
seam (``TEST_PG_PORT`` — the 29-site port-literal family rides the
knob), the break-glass Textarea's visible label, the ``isascii``
digit hardening at the 4 sites, the parse-guard's ``UnicodeDecodeError``
arm, the empty/degraded dashboard's ``bills_overdue`` key parity, the
``_field_error_summary`` list-of-dicts branch, the coverage GET's
additive ``?limit=&offset=`` envelope, the audit-corpus literal scrub.
NEW: the populated-upgrade parity drill
(``scripts/populated_upgrade_parity.py`` — a populated v1.2.102 volume
upgrades through the COMPLETE applier chain (p311/p318/p324/p325 —
the P325/Wave A M-7 closure: the chain never again trails the schema
file's rungs, the never-trail invariant pinned by the drill family's
own a5 row) to the fresh current-header shape; the
standing CI mirror rides ``.github/workflows/ci.yml``'s
populated-upgrade-parity job). The fresh-host step-by-step below is
the §"Step-by-step overview" (steps 1–11) — unchanged in shape; the
backend expect-line reads v1.2.103.

**This revision (2026-12-09, session 296 / P143)** carries the TWO
REGISTERED E2E JOURNEYS (the P142 plan's §4 register rows 1 + 5 —
posture-only, NO schema change; **v1.2.35 holds**, the census UNCHANGED
at 39/129/34): **the passkey passwordless e2e journey** (the register's
head — `e2e/passwordless.spec.ts`: the CDP virtual-authenticator ceremony
through the real UI — the password login, the settings passkey add, the
logout, then the email-ONLY "Use a passkey instead" alternate submit (the
password field never touched — the possession proof is the only factor)
→ the assertion → the finish's JWT pair → the honored-redirect landing,
then the P139 teardown doctrine's passkey removal + the plain-login
re-verify) + **the forced-reset e2e journey** (the P141-registered
dedicated-pair + corpus-minted shape at last executed — the
e2e-full-runner's forced-reset legs: the DEDICATED per-run pair whose
email is the corpus's single sha256 line, the corpus-equipped backend
restart (`BREACH_EMAIL_CORPUS_FILE` — the env overrides the .env's
empty knob), the fail-soft restart contract, the teardown's plain-backend
restore; `e2e/forced-reset.spec.ts`: the corpus-hit FIRST login completes
(the trio fires mid-login) → the SECOND login's typed refusal with the
escalation copy → the forgot-password cure (the log-channel token → the
confirm → the new-password login) — the P141 semantics proven
end-to-end through the real corpus screen); e2e 83 → **85** (15 always +
70 backend-gated).

**This revision (2026-12-09, session 298 / P144)** carries the
READ-ONLY-TRANSACTION DOCTRINE for safe-method requests (audit 1's
F-05 deeper half — the PDF route's named closure; CODE-ONLY, the
schema rung v1.2.35 holds, the census UNCHANGED at 39/129/34):
every GET / HEAD / OPTIONS request now runs inside a `SET TRANSACTION
READ ONLY` transaction at the TenantContextMiddleware's C-03
request-spanning seam — the first statement inside each of the
middleware's four transaction sites (the unauthenticated org-scoped
branch, the authenticated non-org-scoped branch, the no-org-id
branch, the main org-scoped branch) marks the transaction read-only
for safe methods: a GET can never write, never take a row lock, and
is bounded by the P134 role timeouts (`statement_timeout` 30s +
`idle_in_transaction_session_timeout` 60s on `ledgersg_app`);
write methods (POST / PUT / PATCH / DELETE) keep the read-write shape
unchanged. The PDF route — the audit's named surface, a GET — is the
doctrine's exhibit A: reads + the WeasyPrint render inside a provably
read-only, time-bounded transaction. The doctrine applies IDENTICALLY
in the contained Docker stack (the middleware code is the same in the
container) and in the rls_smoke app-role serving path: the GET-shaped
probe steps ride the read-only transaction, the POST-shaped ones keep
read-write. The matrix: backend **2522 ×2** (+7 the doctrine suite,
zero existing tests moved — the write-shape census's proof) · vitest
**1009/1009** · e2e:full **85/85** · ruff 0 · mypy 683≤823 (ZERO
growth) · mobile-nav 17/17 (the verdict #106).

The prior revision (2026-12-09, session 296 / P143) carried the two
registered e2e journeys (the passkey passwordless journey + the
forced-reset journey); the matrix was: backend **2515 ×2 UNCHANGED**
(the posture-only proof) · vitest **1009/1009** · e2e:full **85/85** ·
ruff 0 · mypy 683≤823 (ZERO growth) · mobile-nav 17/17 (the verdict
#105).

**This revision (2026-12-09, session 294 / P142)** carries the passkey
PASSWORDLESS login (the register's head) + the WebAuthn login-path
gate repair + the orchestrator colour-constant byte pin (see §13's
newest rung **v1.2.35**, constraint-only — the census UNCHANGED at 39
objects / 129 policies / 34 covered tables): **the passwordless
begin** — `POST /api/v1/auth/webauthn/passwordless/begin/` takes the
email ONLY (a passkey holder gets the REAL assertion options; unknown
emails / inactive accounts / passkey-less users ALL get the SAME
synthesized 200 decoy — the no-enumeration doctrine; a locked account
answers the typed `account_locked`, a flagged account the typed
`password_reset_required`), the finish reuses the shared assertion
route (the challenge row's `kind="passwordless"` branch mints the JWT
pair + fires the breach-screen rider) + the web login page's "Use a
passkey instead" alternate submit + **the gate repair** (this
session's own live find: `begin_login` re-verified the password
through `authenticate()` DIRECTLY — never `login_user`'s gate family
— so the P101 lockout and the P141 forced-reset escalation were
BYPASSABLE through the direct passkey two-factor path, proven live on
the dev stack; the gates now ride `begin_login` + the breach-screen
rider now fires at `finish_assertion`'s login mint) + **the
colour-constant byte pin** (the display-mangling trap's structural
closure — the p110 gate's new test pins the six styled CSI
constants: the "P128 regression" was itself a display artifact, the
constants were always styled, verified transport-safe); +29 backend
tests → **2515**, +5 web tests → **1005**, e2e unchanged at **83**;
the matrix: backend **2515 ×2** · vitest **1009/1009** · e2e:full
**83/83** · ruff 0 · mypy 683≤823 (ZERO growth) · mobile-nav 17/17
(the verdict #104).

**This revision (2026-12-09, session 292 / P141)** carries the
breach-alert FORCED-RESET escalation (the P140 plan's §4 register row
1 — the P138 breach-corpus screening's escalation half; see §13's
newest rung **v1.2.34**, column-only — the census UNCHANGED at 39
objects / 129 policies / 34 covered tables): the alert trio (the
security-alert email + the `BREACH_ALERT` audit row + the
`breach_alerted_at` once-stamp) now ALSO stamps
`core.app_user.password_reset_required_at`, and `login_user` refuses
a flagged user with the typed **`password_reset_required`** (AFTER
the password verdict — never an oracle, the lockout counter
untouched; BEFORE the second-factor gates — the password itself is
the suspect credential; a fresh-hit user's FIRST login completes, the
NEXT is refused) until a password change clears it (the
mailbox-proven reset token path + the old-password-proven settings
path; the operator unlock NEVER clears it) + the web login page's
`password_reset_required` branch (the escalation copy routing to the
forgot-password link) + **the Docker census-coherence repair** (this
session's own live find, a REAL container-path blocker: the contained
stack's fail-closed census cluster — `docker-initdb/02-test-db.sh`'s
`EXPECTED` pair + `tests/check_docker_health.py`'s constants + the
p98/p104/p106 pins — sat TWO RUNGS STALE at 37/123 while the p110
gate's own live `ON_ERROR_STOP` load moved to 39/129 at P139; a
fresh container first-boot of the current schema would ABORT in
`verify_or_die` and crash-loop on a CORRECTLY-loaded database —
repaired to 39/129 + the new cross-cluster coherence gate
`test_docker_backend_stack_p141.py`); +23 backend tests → **2486**,
+3 web tests → **1000**, e2e unchanged at **83**; the matrix: backend
**2515** · vitest **1009/1009** · e2e:full **83/83** · ruff 0 · mypy
683≤823 (ZERO growth) · mobile-nav 17/17 (the verdict #103).

**This revision (2026-12-09, session 290 / P140)** carries the MFA
posture completion (the P139 plan's register rows 1 + 2, posture-only —
NO schema change, **v1.2.33 holds**): **the MFA e2e journey** (the
register's row 1 — `e2e/mfa.spec.ts`, the TOTP second-factor walk
through the real UI: the enroll → the recovery-code reveal → THE
RECOVERY-CODE FALLBACK LOGIN → the anti-replay-safe totp login → the
password-re-auth'd disable teardown; riding `e2e/totp.ts`, the
RFC-6238 arithmetic on Node's own crypto, its vitest suite pinned to
pyotp's own arithmetic) + **the P136 MFA-trio ratelimit retrofit** (the
register's row 2 — posture parity: the four settings knobs
`MFA_ENROLL_RATELIMIT_IP/USER` + `MFA_CONFIRM_RATELIMIT_USER` +
`MFA_DEACTIVATE_RATELIMIT_USER` + the four dotted-path callables +
the three view decorators, the enroll pair **method-scoped to POST**
so the shared GET+POST view's status read stays unlimited; the
retrofit's REAL gap: the deactivate's password re-auth calls
`authenticate()` directly, bypassing the P101 account-lockout gate
entirely — the per-user knob is that surface's own gate) + **the
recovery-code login enablement** (the planning walk's own find: the
login `totp_code` input's `maxLength=6` physically blocked the
10-char single-use recovery code — a user who lost the authenticator
could not sign in through the web app even though the backend
supported the fallback — the input now takes both); +9 backend
tests → 2463, +10 web tests → 997, e2e 82 → 83; the matrix: backend
**2463** · vitest **997/997** · e2e:full **83/83** · ruff 0 · mypy
683≤823 (ZERO growth) · mobile-nav 17/17 (the verdict #102).

**This revision (2026-12-08, session 288 / P139)** carries the
WebAuthn/passkey surface (audit 2's H-02's THIRD leg — the audit fix
list's LAST auth leg, "WebAuthn for approvers/admins"; see §13's newest
rung v1.2.33): the schema rung **v1.2.33** — two NEW tables in the P133
token-artifact class + one column + two vocabulary words (the domain
census 37 → 39 objects / 123 → 129 policies / 32 → 34 covered tables):
`core.webauthn_credential` (the COSE public key — PUBLIC by design,
never sealed; the sign_count monotonic counter — the clone-detection
doctrine; the revoke residue; one live row per credential id, many per
user) + `core.webauthn_challenge` (the Fernet-SEALED server challenge
under `MFA_ENCRYPTION_KEY` — single-use, the 120s TTL, the
registration/login/step_up kinds) + `core.app_user.mfa_step_up_at` (the
user-level step-up stamp — the P137 window opened by EITHER factor) +
the audit vocabulary's `MFA_PASSKEY_ADDED` / `MFA_PASSKEY_REMOVED`
words; the explicit app-role GRANTs for the two webauthn tables (the
self-contained-rung doctrine); the app-level legs: the `webauthn_service`
(the register pair + the login/assertion pairs + the password-re-auth'd
removal — the maintained `webauthn==3.0.1` verifier, never hand-rolled
CBOR) + the seven `/auth/webauthn/` endpoints + the login factor (a
passkey-only user gets the typed `webauthn_required` 401 — AFTER the
password verdict, no oracle; a confirmed TOTP device WINS the
precedence) + the step-up window via the passkey (the authenticated
assertion pair stamps the user row — the same 300s TTL) + the
**mandatory-privileged-role enforcement** (the seven control flags —
the grant-time gate `privileged_mfa_required`: the member must ALREADY
carry a confirmed second factor; the invitation bootstrap deliberately
grandfathered) + the **§12.11 passkey posture runbook**; the web half —
the settings page's Security-keys-&-passkeys card + the login page's
passkey step + the StepUpPrompt's webauthn mode (the refusal's
`details.factor` drives the surface) + the **e2e posture** (the CDP
virtual-authenticator journey — register → logout → the typed refusal →
the assertion ceremony → the teardown restore); +56 backend tests →
2454, +14 web tests → 987, e2e 81 → 82; the matrix: backend **2454 ×2**
· vitest **987/987** · e2e:full **82/82** · ruff 0 · mypy 683≤823
(ZERO growth) · mobile-nav 17/17 (the verdict #101).

**This revision (2026-12-08, session 283 / P136)** carries the
MFA/TOTP core (audit 2's H-02's first leg — the opt-in TOTP
enrollment + the login second factor + the recovery-code set + the
E098 secret envelope; see §13's newest rung v1.2.31): the schema
rung **v1.2.31** — the first new TABLES since v1.2.10
(`core.totp_device` + `core.totp_recovery_code`, the P133
token-artifact class: the audit triggers + the `secret`/`code_hash`
payload redaction ride the rung; the domain-object census 35 → 37,
policies 117 → 123, covered tables 30 → 32); the opt-in TOTP
lifecycle — the enrollment (a pending device row whose
Fernet-sealed secret [under `MFA_ENCRYPTION_KEY` — the E098 boot
gate is the E097 mirror: an invalid key, sealed-rows-with-no-key,
and rotation-drift each fail the boot] is shown ONCE with the
provisioning URI), the confirm (the 8 single-use recovery codes —
raw shown ONCE, sha256 stored) + the MFA_ENABLED/MFA_DISABLED audit
rows, the login gate AFTER the password verdict (the typed
`mfa_required` 401 — never a password oracle; the device-scoped
5×/15-min lockout; the RFC-6238 anti-replay timestep counter; the
recovery-code fallback), and the deactivate password re-auth (a
stolen access token alone cannot strip the factor); the login
envelope's optional `totp_code` + the three `/auth/mfa/` endpoints
(status / confirm / deactivate); the web half — the login page's
second-factor step + the settings MFA card (the QR + the
manual-entry secret + the recovery reveal + the password-re-auth
disable); the MFA enrollment runbook (§12.9) + the
`MFA_ENCRYPTION_KEY` rotation note; +48 backend tests → 2350, +11
web tests → 961, e2e 81 unchanged; the matrix: backend
**2350 ×2** · vitest **961/961** · e2e:full **81/81 ×2** · rls_smoke
13/13 · ruff 0 · mypy 683≤823 · mobile-nav 17/17 (the
NINETY-EIGHTH consecutive verdict).
**The prior revision (2026-12-08, session 281 / P135)** carries the
warning-envelope propagation (the P134 forward register's executable
remainder — see §13's unchanged v1.2.30): audit 2's H-03's envelope
legs — the F5 FX-fallback hard warning on every API consumer: the
detail serializer's statutory `warnings` list gains the
legacy-fallback entry, so the detail GET, the generate/recompute POST
(the audit's named "recompute-time hard warning"), the file POST, and
the review/pay envelopes ALL carry the count + the consequence + the
two remedies (re-stamp and recompute, or the REVIEWED transition
before filing) — the bare int and the logger line were the only
surfaces before; quiet at 0; the FILED record's disclosure persists
on every later read; + the filer-runbook note (§12.8); audit 2's
M-05's UI half — the `OriginMismatchWarning` guard on the web Shell:
an http:// API base whose hostname differs from the page's renders
the canonical-host guidance banner (the P127 dev host-split cookie
quirk's operator-facing guard; the http-guard: production https
shapes never fire); + the dev canonical-host runbook note (§9's
canonical-host paragraph); audit 1's I-03 — the tax-invoice
issuance-duty disclosure: the invoice detail serializer's new
`warnings` surface discloses the IRAS 30-day issuance-duty breach (a
>30-day lag between `approved_at` — the issuing act, P100/A18 — and
the tax point, the P108 fallback semantics); DISCLOSURE ONLY, never a
block; the cash-discount display half registered forward (no
invoice-level cash-discount field exists in the data model);
+10 backend tests → 2302, +5 web tests → 950, e2e 81 unchanged;
NO schema change (read-time computed surfaces only — v1.2.30 holds,
35 domain objects / 117 policies UNCHANGED); the matrix: backend
**2302 ×2** · vitest **950/950** · e2e:full **81/81 ×2** · rls_smoke
13/13 · ruff 0 · mypy 683≤823 · mobile-nav 17/17 (the NINETY-FIFTH
consecutive verdict).
**The prior revision (2026-12-08, session 279 / P134)** carries the
request-transaction guardrails + the filed-period blocking semantics +
the audit-emit metrics seam (the P133 forward register's first three
items, executed whole — see §13's newest rung): audit 1's F-05's
executable half — the app-role DB timeouts rung
(`ALTER ROLE ledgersg_app SET statement_timeout = '30s'` +
`idle_in_transaction_session_timeout = '60s'`, schema v1.2.30 — the
C-03 request-spanning transaction is bounded by something now; the
I/O census re-verified: SMTP/AP already Celery-deferred, the rung
bounds every in-transaction statement) + the PDF-route time-budget
tripwire (a 30s regression ceiling on `generate_pdf` — a WeasyPrint
dependency regression trips it, an honest dev render never does);
audit 1's F-01 option (2) — the filed-period BLOCKING semantics: the
unacknowledged crossing allocation now answers the TYPED 409
`tax_point_filed_period_ack_required` whose refusal body IS the
disclosure (the same filed-period payload the P130 warning carries —
the client renders the confirm dialog straight from the 409); the
acknowledged retry carries `acknowledge_filed_period: true` (the
three serializer surfaces + the service gate + the audit row's
`acknowledged: true` marker — the operator's F7 duty explicit, the
move never silent); the CREATE path's statutory-lock discovery pinned
(the period lock refuses the whole create before the allocation leg —
the plan's bypass-hole premise false at this tree, the tests document
the anatomy); the web confirm-retry on both payment forms; audit 2's
M-02's rider — the emit-metrics seam: the process-local counter
registry (`common/audit_metrics.py`) + the `emit()` wiring + the
health endpoint's `audit_emit` block on BOTH bodies (the
observability-outage trap honored: a DB-backed metric dies with the
DB outage it measures — process-local + the health surface is the
honest seam; the operator/poller alarms on `emit_failed` growth);
+26 backend tests → 2292, +6 web tests → 945, e2e 81 unchanged;
schema v1.2.30 (role-level guards only — NO DDL on any table, 35
domain objects / 117 policies UNCHANGED); the matrix: backend
**2292 ×2** · vitest **945/945** · e2e:full **81/81 ×2** · rls_smoke
13/13 · ruff 0 · mypy 683≤823 (the +1: the new exception's
status_code Literal assignment — the same accepted error class as its
ten siblings) · mobile-nav 17/17 (the NINETY-FOURTH consecutive
verdict).
**The prior revision (2026-12-08, session 276 / P133)** carries the
audit-coverage close + the CI + demo-image hardening + the override
surface rider (the P132 forward register's first item, executed whole
— see §13's newest rung): audit 2's M-01's third ladder rung — THE
CLOSE — the six transient security-artifact audit triggers
(email_invitation — org-anchored; the org-less password_reset_token +
email_verification_token — the name-guarded NULL anchor;
consent_record, pdpa_breach_log, peppol_transmission_log) extend the
DB audit coverage 24 → 30 tables, THE LADDER CLOSED at 30/34 with the
four documented exclusions (audit.event_log — the trail itself — +
the non-UUID PK static catalogues core.currency, coa.account_type,
coa.account_sub_type) named as the FINAL design posture; the shared
writer's token_hash REDACTION extension (the sha256 hex never rides a
payload — the consumption/expiry facts ride changed_fields); the §17g
search_path re-pin rides the rung (the P132 live-catch lesson
institutionalized); the p110 fresh-boot gate's ordering catch (the
rung rides after the P104 end-of-file table blocks); audit 1's F-08 —
the CI workflow's top-level `permissions: contents: read` + all 16
`uses:` lines SHA-pinned with the Dependabot-readable `# vN`
comments; audit 1's F-09 — the demo image's fail-closed `DB_PASSWORD`
gate (unset/empty/historical default each refuse start) + the
`psql -v` placeholder quoting + the `trust` scoped to the postgres OS
user + the demo-only doctrine in the HF doc; audit 2's M-03's surface
rider — the web PeriodLockOverrideCard + the audit-log-card
PERIOD_LOCK_OVERRIDE filter option + the backend filter regression;
+31 backend tests → 2266, web 939 + e2e 81 unchanged; schema v1.2.29
(triggers + the function CREATE OR REPLACE + the search_path re-pin —
35 domain objects / 117 policies UNCHANGED); the matrix: backend
**2266 ×2** · vitest **939/939** · e2e:full **81/81 ×2** · rls_smoke
13/13 · ruff 0 · mypy 682≤823 · mobile-nav 17/17 (the NINETY-SECOND
consecutive verdict).
**The prior revision (2026-12-08, session 275 / P132)** carries the
AP-secret rotation runbook + the CSV companion disclosure + the emit
classification table + the audit-coverage core/gst rung (the P131
forward register's first item, executed whole — see §13's newest
rung): audit 2's M-06 — the AP-secret envelope gains the DUAL-READ
rotation window (`AP_ENCRYPTION_KEY_PREVIOUS`, decrypt-only: tokens
sealed under the OLD key keep transmitting while rows re-seal under
the new primary) + the `ledgersg.E097` production boot gate (an
invalid key, sealed-rows-but-no-key, or an incomplete rotation each
fail the boot — see §12.6, the rotation runbook) + the §12.6
operator surface (key generation, the per-env separation rule, the
four-step dual-read procedure, the failure modes); audit 2's M-07 —
the audit-log CSV export carries the companion response header
`X-LedgerSG-Changed-Fields-From` (the host's changed_fields cutoff;
absent = full coverage — the machine-readable companion a strict CSV
consumer reads; the CSV body stays byte-identical, the digest gate
pins it); audit 2's M-02 — the four critical emit flips (the PDPA
consent/erasure, breach-log, and email-invitation emissions ride
`critical=True` with their emissions moved inside their atomic
blocks — the mutation and its audit row are atomic) + §12.7, the
published emit classification table (the 18-site census + the
default rule for NEW emissions + the log-keyed alerting convention
on the `"audit emission failed"` marker); audit 2's M-01's second
ladder rung — the SIX core/gst audit triggers (app_user —
org-anchored NULL, the password hash REDACTED from the payload while
the change fact rides changed_fields — exchange_rate,
document_sequence, organisation_setting, threshold_snapshot,
organisation_peppol_settings) extend the DB audit coverage 18 → 24
tables (core.currency excluded by design — the CHAR(3) PK shape);
the shared writer's CREATE OR REPLACE carries the §17g search_path
pin inline (the live catch: the rung's first application dropped the
proconfig — the rls_conformance gate caught it); +43 backend tests →
2235, web 932 + e2e 81 unchanged; schema v1.2.28 (triggers + the
function CREATE OR REPLACE + the search_path re-pin — 35 domain
objects / 117 policies UNCHANGED); the matrix: backend **2235 ×2** ·
vitest **932/932** · e2e:full **81/81 ×2** · rls_smoke 13/13 · ruff
0 · mypy 682≤823 · mobile-nav 17/17 (the EIGHTY-NINTH consecutive
verdict).
**The prior revision (2026-12-08, session 274 / P131)** carries the
historical rate bands + the period-lock override audit seam + the
audit-coverage banking/invoicing rung (the P130 forward register's
first legs, all riding the ONE schema rung v1.2.27 — see §13's newest
rung): audit 1's F-06 — every positive-rate system code (DS, IM,
TX-E, BL, RS, TX-RE — the six that carried no history) now carries
the 8% band (2023) and the 7% band (2007–2022), each row mirroring
its code's current-row semantics (the IO/claim/RC flags, the F5 boxes,
the P120 residual posture for RS), plus the guarded idempotent §13
rung — a back-dated document on ANY positive-rate code now resolves
a rate row in force on its document date (the P123 parity gate's
extension pins the census); audit 2's M-03 — the period-lock override
is now an ATTRIBUTED, EVIDENCED path: the operator contract is the
GUC PAIR (`SET ledgersg.period_lock_override = 'on'; SET
ledgersg.period_lock_override_ticket = '<ticket>'` — an override
without a ticket is REFUSED fail-closed), and every write landing
under the override emits a dedicated `PERIOD_LOCK_OVERRIDE`
audit.event_log row (org-anchored on the journal entry, the ticket +
the write facts in new_data) through the SECURITY DEFINER writer;
audit 2's M-01's first ladder rung — the four banking/invoicing
audit triggers (bank_account, bank_transaction, payment_allocation,
document_attachment) extend the DB audit coverage 14 → 18 tables;
+58 backend tests → 2192, web 932 + e2e 81 unchanged; schema
v1.2.27 (seed DML + triggers + one CHECK re-ADD + one function CREATE
+ the whitelist CREATE OR REPLACE — 35 domain objects / 117 policies
UNCHANGED); the matrix: backend **2192 ×2** · vitest **932/932** ·
e2e:full **81/81 ×2** · rls_smoke 13/13 · ruff 0 · mypy 682≤823 ·
mobile-nav 17/17 (the EIGHTY-EIGHTH consecutive verdict).
**The prior revision (2026-12-08, session 273 / P130)** carries the PDPA
hard-erase payments pre-check + the tax-point filed-period typed
warning + the rate-limit proxy fail-closed (the P129 forward register's
first two legs + the audit-2 rider): audit 1's F-04 — a payment still
referencing the contact (an unallocated deposit, or a payment on a
contact with no documents) now raises the TYPED 409 with
`blocked_reason="payments"` + the payment count/dates + the same
5-year derivation, BEFORE the atomic delete (the RestrictedError→500
era closed; the stale "journal entries SET_NULL" comment corrected to
the no-FK survival truth); audit 1's F-01 — the filed-period crossing's
typed warning: the allocate response carries the additive `warnings`
array + the audit row on the whitelisted payment entity + the web
warning toast (the logging-only era closed; the move itself never
blocked — the P108 doctrine); audit 2's M-04 — the
`TRUSTED_PROXIES` per-request trust gate (the rightmost-XFF resolver
honours the chain ONLY when the request's REMOTE_ADDR is in the list;
anything else keys on its own REMOTE_ADDR) + the production boot check
refusing `RATELIMIT_IP_META_KEY` with an empty list (see §12.2 below);
+22 backend tests → 2134, +2 web → 932, e2e 81 unchanged; NO schema
change — the schema stays v1.2.26; the matrix: backend **2134 ×2** ·
vitest **932/932** · e2e:full **81/81 ×2** · rls_smoke 13/13 · ruff 0 ·
mypy 682≤823 (the ratchet SHRUNK) · mobile-nav 17/17 (the
EIGHTY-SIXTH consecutive verdict).
**The prior revision (2026-12-08, session 272 / P129)** carries the Peppol
identity single-sourcing + the full tax-invoice completeness gate (the
two strongest remaining single-sprint legs of the 2026-12-08 audit
register): audit 2's H-01 code half — `apps/peppol/peppol_profiles.py`
is the ONE shared constant module both the XML generator and the
mapper import (ProfileID `urn:peppol:bis:billing` + CustomizationID
`urn:peppol:pint:billing-1@sg-1`, the values IRAS's own e-Tax guide +
API spec + IMDA's TX2 annex pin; the pre-P129 two-file duplication and
the 9 fixtures' profile-slot inconsistency are structurally gone,
gated by the P129 identity suite's PARSED-XML element assertions on
both the Invoice and CreditNote legs; the live sandbox DELIVERED
receipt needs a daemon/network-equipped host — registered forward) +
audit 1's F-03 — the approval gate: a GST-registered supplier's
SALES_INVOICE whose total incl. GST exceeds S$1,000 requires the
customer's name AND address (IRAS "Invoicing Customers": the
simplified invoice, ≤ S$1,000, is the carve-out) — the typed 400 at
`approve_document`, INSIDE the atomic block and BEFORE the legal-number
allocation (a refused document never consumes a serial), with the
1000.00/1000.01 boundary rows; the canonical substrates (the demo
contact, the e2e marker contacts) now mint the address; NO schema
change — the schema stays v1.2.26; +13 backend tests → 2112, web 930 +
e2e 81 unchanged. The matrix: backend **2112 ×2** · vitest
**930/930** · e2e:full **81/81 ×2** · rls_smoke 13/13 · ruff 0 ·
mypy 684≤823 · mobile-nav 17/17 (the EIGHTY-FOURTH consecutive
verdict).
**The prior revision (2026-12-08, session 270 / P128)** carried the
HALF_UP line-rounding alignment (audit 1's F-02/F-07: `add_line`'s
three bare `.quantize()` sites are EXPLICITLY `ROUND_HALF_UP` — the
ambient HALF_EVEN default diverged at the exact-half/even-kept
boundary; the web gst-engine mirrors the server's 2-dp arithmetic,
pinned by the shared boundary table; +7 backend tests → 2099, +6 web
tests → 930; the trivial lows F-10/F-11; NO schema change, v1.2.26
holds; the matrix: backend **2099 ×2** · vitest **930/930** ·
e2e:full **81/81 ×2** · rls_smoke 13/13 · ruff 0 · mypy 684≤823 ·
mobile-nav 17/17 (the EIGHTY-SECOND consecutive verdict)).
**The prior revision (2026-12-07, session 269 / P127)** carries the
changed_fields window disclosure (audit 2's H-05, the register's last
single-sprint P1: the host-level `AUDIT_CHANGED_FIELDS_FROM` setting +
`field_level_deltas_from` in both audit-log envelope shapes + the
settings card's disclosure banner + the gating pins; NO schema change
— the app-level fix, the schema stays v1.2.26; +7 backend tests →
2092, +2 web tests → 924) on top of the P126 batch; the matrix:
backend **2092 ×2** · vitest **924/924** · e2e:full **81/81 ×2** ·
rls_smoke 13/13 · ruff 0 · mypy 684≤823 · mobile-nav 17/17 (the
EIGHTY-FIRST consecutive verdict).
**Setting for hosts carrying pre-P105 data** — set
`AUDIT_CHANGED_FIELDS_FROM` to YOUR deployment's P105/P106 boundary
(the instant the changed_fields column went live): events before it
may carry an EMPTY `changed_fields`, and the audit-log API + the
settings card disclose the window (PDPA access/correction, IRAS
5-year records). A fresh host with no pre-P105 data leaves it blank.
**The prior revision (2026-12-07, session 268 / P126)** carries the
audit-coverage extension (audit 1's M-03: the six audit triggers —
COA, tax codes, fiscal year/period, memberships, roles — extend the DB
audit coverage from 8 to 14 tables, schema v1.2.26, 35/117 unchanged;
`AuditEventLog.emit`'s `critical=True` makes security-relevant
emissions atomic with the mutation; +16 backend tests → 2085; the §13
upgrade ladder documents the v1.2.25 → v1.2.26 step) on top of the
P125 batch; the matrix: backend **2085 ×2** · vitest **922/922** ·
e2e:full **81/81 ×2** · rls_smoke 13/13 · ruff 0 · mypy 684≤823 ·
mobile-nav 17/17 (the SEVENTY-NINTH consecutive verdict).
**The prior revision (2026-12-07, session 267 / P125)** carries the
fallback-filing REVIEWED gate + the v1.2.25 SGD base-amount backfill
rung (audit 2's H-02 final legs: file_return refuses a plain filing
of a fallback-riding return unless REVIEWED — the P108 house pattern;
the §13 ladder rung stamps the unstamped SGD lines' provably-correct
base amounts; FX rows deliberately left for the count+gate; +10
backend tests → 2069; the §13 upgrade ladder documents the v1.2.24 →
v1.2.25 step) on top of the P124 batch; the matrix: backend **2069
×2** · vitest **922/922** · e2e:full **81/81 ×2** · rls_smoke 13/13 ·
ruff 0 · mypy 684≤823 · mobile-nav 17/17 (the SEVENTY-SEVENTH
consecutive verdict).
**The prior revision (2026-12-07, session 266 / P124)** carries the
F5-panel FX-fallback note (audit 2's H-02 "count + surface" — the
surface half: the web `GSTReturnDetail` gains `legacy_fallback_rows`
and the F5 boxes panel renders the warning-class count note; web-only,
+2 vitest tests → 922) on top of the P123 batch; the matrix: backend
**2059 ×2** (untouched) · vitest **922/922** · e2e:full **81/81 ×2** ·
rls_smoke 13/13 · ruff 0 · mypy 684≤823 · mobile-nav 17/17 (the
SEVENTY-FIFTH consecutive verdict).
**The prior revision (2026-12-07, session 265 / P123)** carries the
tax-code catalogue (audit 1's M-01, schema **v1.2.24**: the SQL seed
is the single source — the service's IRAS_TAX_CODES constant retired;
the seed INSERTs set is_gst_charged + name explicitly + the
idempotent correction UPDATE; IM joins the system catalogue; DS /
ES33 / ESN33 / ME join as vendor-verified additions; the reserved
guard covers every system code) on top of the P122 batch; the matrix:
backend **2059 ×2** · vitest 920/920 · e2e:full **81/81 ×2** ·
rls_smoke 13/13 · ruff 0 · mypy 684≤823 (the sprint REMOVED 11
findings) · mobile-nav 17/17 (the SEVENTY-THIRD consecutive verdict).
**The prior revision (2026-12-07, session 264 / P122)** carries the
known-role-password hardening (audit 1's M-05, schema **v1.2.23**:
the §15 roles are created NOLOGIN with the placeholder GONE from the
schema file + the psql `--set=app_password=…` bootstrap seam;
POSTGRES_APP_PASSWORD is `:?`-required in the compose; the
orchestrator mints a RANDOM app password; the `ledgersg.E096`
production boot guard refuses the known placeholder) on top of the
P121 batch; the matrix: backend **2031 ×2** · vitest 920/920 ·
e2e:full **81/81 ×2** (both first-run clean — the §7a log lesson
applied) · rls_smoke 13/13 · ruff 0 · mypy 695≤823 (zero findings on
the sprint's lines) · mobile-nav 17/17 (the SEVENTY-FIRST consecutive
verdict).
**The prior revision (2026-12-07, session 263 / P121)** carries the
period-lock DB trigger (audit 2's H-04, the registered P15 hardening
item, schema **v1.2.22** — the new §11f: `core.enforce_gst_period_lock()`
+ two trigger attachments [journal.line BEFORE INSERT OR UPDATE;
journal.entry BEFORE INSERT OR UPDATE OF entry_date, org_id] — so a
writer that skips the service guard (a shell, a migration, a future
service) can no longer back-post into a FILED/AMENDED period; the
privileged override seam is the `ledgersg.period_lock_override` GUC
[the §11e bypass pattern — the application layer never sets it])
on top of the P120 batch; the matrix: backend **2019 ×2** · vitest
920/920 · e2e:full **81/81 ×2** (both first-run clean — the §7a log
lesson applied) · rls_smoke 13/13 · ruff 0 · mypy 695≤823 · mobile-nav
17/17 (the SIXTY-NINTH consecutive verdict).
**The prior revision (2026-12-07, session 262 / P120)** carries the F5
statutory-correctness completion (audit 1's H-01, the roadmap's top
remaining item, schema **v1.2.21** — the reverse-charge attribution:
the RS seed flips is_claimable FALSE + is_residual_input_tax TRUE via
the idempotent P120 UPDATE [the system row + every org-scoped RS
copy], so the RC input tax rides the P109 residual pool and the
standard method apportions the claim — the audit's own example
pinned: rate 70 % → Box 7 = 315, never the raw 450; the self-charge
Boxes 14/1/6 unchanged; + audit 2's H-02: the FX-fallback disclosure
— gst.return.legacy_fallback_rows, the count of unstamped rows read
via the transaction-currency fallback, stored at compute + WARNed +
surfaced by the detail serializer) on top of the P119 batch; the
matrix: backend **2009 ×2** · vitest 920/920 · e2e:full **81/81 ×2**
(both first-run clean — the §7a log lesson applied) · rls_smoke 13/13
· ruff 0 · mypy 695≤823 · mobile-nav 17/17 (the SIXTY-SEVENTH
consecutive verdict).
**The prior revision (2026-12-07, session 261 / P119)** carries the
statutory-record DB-immutability layer (audit 1's H-02, the roadmap's
#1 item, schema **v1.2.20** — the §11e guards: a FILED/AMENDED
gst.return row is DB-immutable except the amendment transition and
refuses direct deletes while org-cascades pass; journal.entry headers
refuse direct deletes; posted document lines are frozen (the FX
base-stamp trio stays the legitimate writer); the legal number is
frozen after approval; the serving role's DELETE on gst.return +
journal.entry is REVOKED) + the PINT-SG identity reconciliation (audit
2's H-01: the p34 fixture aligned to the primary-source ProfileID
urn:peppol:bis:billing + the equality gate) + the Singapore date-line
fixes (L-01: localdate at the overdue sweep + the PDPA retention
floor) + the members-view defensive 403 (L-03) + the lazy WeasyPrint
import (M-06) + the Docker cloud-ergonomics batch (the orchestrator's
unbound container-name constants fixed — v2.7.0; the DB/Redis bind
knobs; the health check's --json) on top of the P118 batch; the
matrix: backend **1997 ×2** · vitest 920/920 · e2e:full **81/81 ×2**
(both first-run clean — the §7a log lesson applied) · rls_smoke 13/13
· ruff 0 · mypy 690/823 · mobile-nav 17/17 (the SIXTY-FIFTH
consecutive verdict).
**The prior revision (2026-12-07, session 260 / P118)** carries the
claims-registry drift gate + the CHANGELOG seed (R2-M-06:
docs/CLAIMS_REGISTRY.md + CHANGELOG.md; NO schema change —
v1.2.19 stands) on top of the P117 batch; the matrix: backend
**1997 ×2** · vitest 920/920 · e2e:full **81/81 ×2** (both
first-run clean — the §7a log lesson applied) · mobile-nav
17/17 (the SIXTY-THIRD consecutive verdict).
**The prior revision (2026-12-07, session 258 / P117)** carries the
token-theft runbook + the honest blast-radius mandate (R2-M-03's
two doc legs: docs/TOKEN_THEFT_RUNBOOK.md + the claim-site
rewords; NO schema change — v1.2.19 stands) on top of the P116
batch; the matrix: backend **1952 ×2** · vitest 920/920 ·
e2e:full **81/81 ×2** · mobile-nav 17/17 (the SIXTY-FIRST
consecutive verdict).
**The prior revision (2026-12-07, session 256 / P116)** carries the
CI test-evidence artifact (M-07's logs-attached leg: both CI test
jobs emit junit + the teed console, uploaded if:always();
NO schema change — v1.2.19 stands) on top of the P115 batch; the
matrix: backend **1943 ×2** · vitest 920/920 · e2e:full
**81/81 ×2** · mobile-nav 17/17 (the FIFTY-NINTH consecutive
verdict).
**The prior revision (2026-12-07, session 254 / P115)** carries the
hermetic test posture (L-06: every test helper spawned via
sys.executable — the five .venv/bin/python spawn expressions
across the four docker-stack suites replaced; TESTING.md's
prerequisites truth-up; the doc-truth pin suite; NO schema change
— v1.2.19 stands) on top of the P114 batch; the matrix: backend
**1935 ×4** · vitest 920/920 · e2e:full **81/81** · mobile-nav
17/17 (the FIFTY-SEVENTH consecutive verdict).
**The prior revision (2026-12-07, session 252 / P114)** carries the PDPA
erasure fail-closed gate (R2-M-04: the erase endpoint's mode=delete
hard-erase request — 409 + retention_until while the IRAS floor
applies, the past-floor hard delete with the DELETE audit row as the
surviving evidence; NO schema change — v1.2.19 stands) on top of the
P113 batch; the matrix: backend **1927 ×2** · vitest 920/920 ·
e2e:full **81/81** · mobile-nav 17/17 (the FIFTY-FOURTH consecutive
verdict).
**The prior revision (2026-12-07, session 250 / P113)** carries the
repo-wide query budget (R2-L-02: the top-10 endpoint query-count
ratchet with SHRINK-ONLY budgets + the accounts/ has_children N+1
fix — 18 SELECTs → 5 fixed, response byte-identical; NO schema
change — v1.2.19 stands) on top of the P112 batch; the matrix:
backend **1914 ×2** · vitest 920/920 · e2e:full **81/81** ·
mobile-nav 17/17 (the FIFTY-THIRD consecutive verdict).
**The prior revision (2026-12-07, session 248 / P112)** carries the
typed-handler narrowing batch (R2-M-01: the auth error-text leak fix —
the refresh path answers a FIXED message; the 44 unannotated broad
excepts treated — typed or annotated-with-WHY; the zero-unannotated
tree gate; NO schema change — v1.2.19 stands) on top of the P111
batch; the matrix: backend **1904 ×2** · vitest 920/920 · e2e:full
**81/81** · mobile-nav 17/17 (the FIFTY-SECOND consecutive verdict).
**The prior revision (2026-12-07, session 246 / P111)** carries the
prescribed-periods + F7/F8 + IGDS batch (schema **v1.2.19**, R1-M-08:
the `gst_prescribed_offset_months` + `igds_approved` columns, the
IGDS-aware box18/20 CHECKs, the offset arithmetic in period creation,
the F7/F8 disclosure paths) on top of the P110 re-verification; the
matrix: backend **1895 ×2** · vitest 920/920 · e2e:full **81/81** ·
mobile-nav 17/17 (the FIFTY-FIRST consecutive verdict) · rls_smoke
13/13. **The prior revision (2026-12-07, session 244 / P110)** re-verified the
full §1–§11 matrix on a fresh full-wipe sandbox rebuild AND carried
the P110 contained-stack reliability batch: schema **v1.2.18** (the
fresh-boot forward-reference fix — the P107 upgrade block's ALTER
pair on `core.pdpa_breach_log` is now `to_regclass`-guarded; the
unguarded pair ABORTED a fresh Docker volume boot under the official
postgres entrypoint's `ON_ERROR_STOP` contract, reproduced live:
exit 3, 30/35 objects, the initdb chain dead), the fail-closed initdb
verification (both databases' 35/117 counts probed at first boot;
P141 repaired the probe's expected pair to the live census 39/129 and
added the cross-cluster coherence gate — the two-rung drift it fixed
would have aborted a fresh boot of the then-current schema),
the marker-gated compose db healthcheck (the initdb temp-server
race), the health check's env-driven `POSTGRES_TEST_DB` pair, and
the orchestrator **v2.6.0** (TTY-agnostic exec for non-interactive
agents, the `query` one-shot, the `update` entry, the extended
version drift probe). The verification matrix: backend **1860 ×2** ·
vitest 920/920 · e2e:full **81/81** · mobile-nav 17/17 (the FIFTIETH
consecutive verdict) · rls_smoke 13/13. **The prior revision
(2026-12-06, session 233 / P106)** was re-verified on
a FULL-WIPE fresh sandbox (the clone, the PG binaries + data dir,
Redis, the venv and node_modules were all taken by the recycle) — the
§1–§11 path ran end-to-end from nothing: the rootless PG 17 install
(`docs/setup_pg_z.sh`), the roles + BOTH databases + the v1.2.14
schema load (35 domain objects / 117 policies, exact), Redis 7.2.5
rootless, the venv + npm install + chromium-1208, the daemonised
stack (:8000 dev, :8001 as ledgersg_app, :3000 web), the §9
bootstrap substrate (login 200), and the full gate matrix (backend
1748 ×2 · vitest 905/905 · e2e:full 74/74 · rls_smoke 13/13 · the
P106 sprint — this revision carries the P109 re-verification: backend
1846 ×2 · vitest 920/920 · e2e:full 81/81 · schema v1.2.17 (the
apportionment block — the partial-exemption standard method) — the
counts live in scripts/status_manifest.json.
mobile-nav live walk). The P106 headline: the two 2026-12-06
independent audits' validated register — the GL↔F5 posting truth (RC
self-charges post both sides with AP net-only; blocked input tax
capitalises into cost), the Peppol 0195:SGUEN participant identity,
the audit-trail diff at the append_event source (schema v1.2.14), the
exact-balance serializer contract, and the Docker cloud pair
(`LEDGERSG_DOCKER_API_BIND` + `LEDGERSG_API_URL` — see the §12.4
contained-stack alternative). The prior revision preambles live in
§16 (the appendix at the end — the history is preserved verbatim;
the guide now leads the document).

---

## Step-by-step overview

> **The fast path for sandbox rebuilds:** if you are rebuilding a
> recycled dev sandbox (not deploying to a fresh production host), the
> condensed, deviation-proofed version of §2–§9 — with the three
> conventions that cost previous sessions real time (the
> `test_ledgersg_dev` DB name · the `ledgersg_app` /
> `CHANGE_ME_IN_PRODUCTION` password · the `LOG_DIR` default) and the
> troubleshooting table for every observed failure shape — is
> `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md` (written
> and validated end-to-end on a fully-wiped sandbox, P80). This
> document remains the authoritative full guide.

| Step | Section | What you end up with |
|---|---|---|
| 0 | §1 | Prerequisites checked |
| 1 | §2 | The repo cloned |
| 2 | §3 | PostgreSQL running on :5432, role + both databases created |
| 3 | §4 | The SQL schema loaded (BOTH databases) |
| 4 | §5 | Redis running on :6379 |
| 5 | §6 | Backend venv installed, `manage.py check` green |
| 6 | §7 | Backend verified: full pytest suite green |
| 7 | §8 | Backend serving on :8000 |
| 8 | §9 | Frontend installed and serving on :3000 |
| 9 | §10 | (Optional) Celery worker for async tasks |
| 10 | §11 | End-to-end verification checklist |
| 11 | §12 | Production notes (Gunicorn, secrets, cookies, backups) |
| — | §13 | Updating an existing deployment |
| — | §14 | Common issues |
| — | §15 | Pushing changes to this repository |

### §0 The production path in one page (P58/DOC-P58-L2)

Sections §1–§11 describe the **verified developer path** (the
`development` settings module, `runserver`, `npm run dev`). A production
operator follows the SAME step order with these changes — the guide is
one story, not two:

| Step | Developer path (§1–§11) | Production change |
|---|---|---|
| 1. Clone | `git clone https://github.com/nordeim/ledgersg.git` | identical |
| 2–3. PostgreSQL + schema | rootless PG under `$PG_BASE`, role `ledgersg` SUPERUSER for the schema load | any managed/system PostgreSQL 16+; load the schema with the SUPERUSER, then run the app as `ledgersg_app` (§12.3: rotate its password) |
| 4. Redis | rootless on :6379 | a managed/clustered Redis is fine — point `REDIS_URL` at it |
| 5–6. Backend install | `.venv` + `pip install -e ".[dev]"` + pytest | `pip install -e .` (no dev extras) — the suite is CI's job, not the prod host's |
| 7. Backend serving | `runserver` (development settings) | **`DJANGO_SETTINGS_MODULE=config.settings.production`**, `DEBUG=false`, a real `SECRET_KEY`, real `ALLOWED_HOSTS`, `REDIS_URL`, `CORS_ALLOWED_ORIGINS` in `apps/backend/.env`; serve with **gunicorn** on a local port (§12.1 unit) behind nginx (§12.2) |
| 8. Frontend | `npm run dev` on :3000 | **`npm run build:server`** (the ONLY supported build — standalone) then `npm start` / `node .next/standalone/server.js` (§12.1 web unit); set `NEXT_PUBLIC_API_URL` to the public API origin at BUILD time |
| 9. Celery | optional | run the worker + beat units (§10, §12.1) |
| 10. Verify | §11 checklist against localhost | the same curls against the public origin; the prod-CSP smoke (`scripts/prod-csp-smoke.js`) |
| 11. TLS | — | terminate TLS at nginx with certbot on BOTH server blocks (web :3000 proxy + API :8000 proxy — §12.2); `SECURE_SSL_REDIRECT` warnings apply |

One-page TL;DR: **clone → PG + schema → Redis → backend venv (prod
settings, gunicorn) → frontend `build:server` (standalone) → nginx + TLS
for both → systemd units → verify with the §11 curls.**


---

## 1. Prerequisites

- **Python 3.12+** with `venv` (on Debian/Ubuntu: `sudo apt-get install python3.12 python3.12-venv` — the bare `python3` may lack ensurepip). The canonical manifest is
  `apps/backend/pyproject.toml` (`pip install -e ".[dev]"`). The root
  `requirements.txt` is a stale second manifest — do not use it.
- **Node.js 20+** with npm. `apps/web/package-lock.json` is the lockfile.
- **A reachable PostgreSQL 16+**. The **rootless install in §3 is the
  documented and verified method** and needs no root. Any other PostgreSQL —
  system service, Docker, or a managed instance — works identically; the
  application only ever sees `DB_*` variables. The §3 script defaults its install prefix to the sandbox layout `/home/z/my-project/pg` — export `PG_BASE="$HOME/pg"` first on any other host (P18/DOC-M9; everything derives from it). One caveat: the schema file's
  DO blocks CREATE ROLEs, so the **loading role must be SUPERUSER** (the dev
  role `ledgersg` is created SUPERUSER for exactly this reason; the runtime
  application role is `ledgersg_app`, which the schema grants and RLS binds).
- **A reachable Redis 7.x or 8.x** on `:6379` (or set `REDIS_URL`; the 6.4.0 pin in pyproject is the Python client, not the server — both server majors are verified). Rootless
  method in §5.
- `git`, `curl`, and on Debian/Ubuntu `apt-get` (for the rootless
  PostgreSQL/Redis package extraction).
- Ports free: **3000** (web), **8000** (API), **5432** (PostgreSQL),
  **6379** (Redis).

## 2. Clone the repository

```bash
git clone https://github.com/nordeim/ledgersg.git
cd ledgersg
```

### The fresh-host quick path (§1–§11 condensed — validated 2026-12-15, session 451; re-validated end-to-end on a fully-wiped environment 2026-12-16, session 456/P226; re-walked verbatim on a fully-recycled sandbox 2026-12-18, session 500/P243; re-walked again on a fully-wiped-recycle sandbox 2026-12-19, session 518/P256 (the PG data dir did NOT survive that recycle — the FULL initdb path walked clean) — the fresh-boot proof of schema v1.2.82 (the five-report rung family rides the schema file itself: a fresh load carries v1.2.82 directly, the §13 apply scripts are for LIVE-database upgrades only; re-walked VERBATIM again on a fully-fresh sandbox 2026-12-19, session 532/P263 — every step green including the ledger-stamp arming (the p244 a3 gate's apply-path posture, the same arming the z-sandbox runner and the initdb chain now carry); the v1.2.88 PR-merge rung walked the same ladder live 2026-12-19, session 534/P264 — the schema re-apply over both databases + scripts/apply_p264_rung.py's idempotent re-run + the pre-flight queries all green on the standing environment); re-walked VERBATIM on a fully-recycled sandbox 2026-12-25, session 602/P298 — every step green (the census 48/158 on both databases at v1.2.101, the demo login 200 after the substrate bootstrap, the schema-parity make target green), the full quick path now carrying the make schema-parity verification step)))

Every step below is exactly the path this repo's own sandbox rebuild
walked (the `docs/setup_leg_*.sh` scripts ARE these steps, verbatim).
On a freshly installed Debian/Ubuntu host with the §1 prerequisites:

```bash
# 1) clone anywhere (the P13 doctrine: no absolute repo path)
git clone https://github.com/nordeim/ledgersg.git
cd ledgersg

# 2) PostgreSQL 17 rootless (§3's script does everything: installs the
#    binaries under $PG_BASE/root, initdb's $PG_BASE/data, starts on :5432)
export PG_BASE="$HOME/pg"                       # any prefix you own
bash docs/setup_pg_z.sh                         # ends: "[pg] ready …"

# 3) the roles + BOTH databases (the schema load MUST be SUPERUSER —
#    the DO blocks CREATE ROLE; the runtime role is ledgersg_app)
PGBIN="${PG_BASE}/root/usr/lib/postgresql/17/bin"
PGPASSWORD=postgres "$PGBIN/psql" -h 127.0.0.1 -U postgres -d postgres -c \
  "CREATE ROLE ledgersg WITH LOGIN PASSWORD 'ledgersg_secret_to_change' SUPERUSER;"
for db in ledgersg_dev test_ledgersg_dev; do
  PGPASSWORD=postgres "$PGBIN/psql" -h 127.0.0.1 -U postgres -d postgres -c \
    "CREATE DATABASE $db OWNER ledgersg;"
done

# 4) the SQL-First schema into BOTH databases (never run migrations)
PGPASSWORD=postgres "$PGBIN/psql" -h 127.0.0.1 -U postgres -d ledgersg_dev \
  -f apps/backend/database_schema.sql
PGPASSWORD=postgres "$PGBIN/psql" -h 127.0.0.1 -U postgres -d test_ledgersg_dev \
  -f apps/backend/database_schema.sql

# 5) the ledgersg_app role's login + the P134 statement budgets
PGPASSWORD=postgres "$PGBIN/psql" -h 127.0.0.1 -U postgres -d postgres -c \
  "ALTER ROLE ledgersg_app WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION';" \
  -c "ALTER ROLE ledgersg_app SET statement_timeout = '30s';" \
  -c "ALTER ROLE ledgersg_app SET idle_in_transaction_session_timeout = '60s';"

# 6) Redis (rootless, §5's exact build)
bash docs/setup_leg_redis.sh                    # ends: "redis PING -> +PONG"

# 7) the backend venv + the env file (the sed form is the validated
#    posture — .env.example's DB_HOST=localhost becomes 127.0.0.1 for
#    the TCP scram path; edit SECRET_KEY/DB_* per §2's tail)
cd apps/backend
sed -e 's/^DB_HOST=localhost/DB_HOST=127.0.0.1/' .env.example > .env
python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"
python3 ../../scripts/daemonize.py backend /tmp/backend.log \
  "$PWD" .venv/bin/python manage.py runserver 127.0.0.1:8000 --noreload

# 8) (folded into step 7 above — the daemonize form survives agent
#    tool-call reaping; the bare & form is for an interactive shell)

# 9) the demo substrate (the §9 steps 1–5, idempotent — the first
#    e2e:full run needs its data)
cd ../.. && bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000

# 10) the web app
cd apps/web && npm install && npx playwright install chromium
cp .env.example .env.local 2>/dev/null || true  # NEXT_PUBLIC_API_URL default is the dev posture
npm run dev &                                   # :3000

# 11) verify: http://127.0.0.1:8000/api/v1/health/ → {"status":"healthy"},
#     http://localhost:3000/login → the branded login page. The full
#     verification matrix (pytest --reuse-db --no-migrations · vitest ·
#     e2e:full) is §7/§11's own; the §1–§11 sections below carry the
#     detailed, annotated versions of each condensed step above.
#     P298/Wave H: `make schema-parity` (repo root) is the mechanical
#     fresh-vs-live catalog gate — a scratch DB loaded from the schema
#     file is diffed against the live test DB across 11 normalized
#     dimensions (the inline-vs-standalone rung duplication class
#     answers exit 1 there); run it once after any schema-file change.
```

The two Docker alternatives (§Optional: the contained backend stack —
db + redis + api + celery + beat, no frontend; and `docker/`'s z-dev-sandbox
mirror — all four services including the web dev server) are §Optional
and `docker/README.md`; each needs only `docker compose up --build --wait`
after the clone.

### The detailed fresh-host walk (P336 — every step, its command, its expected result; re-walked on a bare z.ai sandbox 2026-12-31, session 683/P339 — the five install legs in parallel, both databases loaded at 48/158, the framework migrate, both daemons and the substrate bootstrap every step green; the one correction of that walk is §7's credential note)
> **P340 re-walk (2027-01-01, session 685):** this exact path was walked again on a bare z.ai sandbox — PostgreSQL 17 rootless (`docs/setup_pg_z.sh`), Redis 7.2.5 + the backend venv + the web dependencies as three parallel background legs, both databases loaded at 48/158, the framework migrate, the beat seed, both daemons and the substrate bootstrap every step green. Two notes for Django 6.0: `transaction.non_atomic_requests` marks the view as `_non_atomic_requests` (a set of database aliases, no longer the per-method attribute), and a view that must answer during a database outage needs EVERY earlier transaction opener exempted too (the request wrapper AND `AuditContextMiddleware`) — `GET /api/v1/health/` is the worked example. Background legs launched with `&`/`nohup` from a shell that exits are killed with it on this sandbox — use the tool's own background mode.

> **P341 re-walk (2027-01-01, session 687):** the same path walked again on the recycled sandbox with one new finding. The substrate bootstrap needs a verification token that only a FRESH registration emits; for the long-lived demo identity (already verified) the register is calm and the resend is silent by design, so the script now tries the login first and skips the ceremony when it succeeds. To seed a SECOND canonical book alongside the first, bootstrap a fresh identity — `E2E_DEMO_EMAIL=… E2E_DEMO_PASSWORD=… E2E_DEMO_UEN=<a free UEN> bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000` (the canonical UEN is held by the first organisation; the ownership gate refuses a second registration of it) — and pass the same `E2E_DEMO_EMAIL`/`E2E_DEMO_PASSWORD` to the e2e run and the two audit harnesses.

> **P342 re-walk (2027-01-01, session 689):** the full reset path is green end-to-end for the first time — `apps/backend/.venv/bin/python scripts/reset_substrate.py --full` (the venv python: the GC leg imports Django through `sys.executable`) walks bootstrap → GC → compactor → VERIFY to `RESET OK — canonical 12 documents · 1 bank account · 4 contacts · 1 GST return · aged 1417.00`. Two P342 fixes made it close: the demo-org resolution skips soft-deleted organisations (the member list's own P263 convention), and the compactor collects GST-return residue (everything but the canonical 2026-01 F5). The loop is repeatable: a full e2e run, then the reset, back to canonical.

> **P343 re-walk (2027-01-01, session 691):** the reset loop is now exercised against FILED residue — the e2e run's filed return with payment evidence clears through the compactor's hardened deletion phase (the F8 retained-asset rows, the append-only settlement ledger and the FILED-return statutory guard, each surgically disabled inside the transaction and re-armed before commit). The loop holds: full e2e run → `reset_substrate.py --full` → `RESET OK` back to canonical.

> **P344 re-walk (2027-01-01, session 693):** the harness trio is complete — the browser probe joins the two Python harnesses as a validated, target-configurable script (`LEDGERSG_WEB_BASE=http://localhost:3000 LEDGERSG_API_HOST=127.0.0.1 E2E_DEMO_EMAIL=… E2E_DEMO_PASSWORD=… node apps/web/audit-browser-probe.mjs`; the loopback names are equivalent and the capture filters to `/api/` paths — the four `auth/me/` 401s on a clean journey are the expected session probes).

> **P345 re-walk (2027-01-01, session 695):** the complete verification matrix executed in one session on this path — pytest 6073, vitest 195 files / 1565 rows (`npx vitest run` from `apps/web`; the current major retired `--reporter=basic`), the e2e loop (run + reset back to canonical), both Python harnesses and the browser probe. Every figure the corpus pins is live-verified on the current tree.

The condensed block above is the same path; this is the annotated
version a new operator follows top to bottom on a bare Ubuntu 24.04 /
Debian 12 host with `sudo`. The port numbers are the documented
defaults (API 8000, web 3000, PostgreSQL 5432, Redis 6379) and are
otherwise arbitrary — keep `.env` / `.env.local` in lockstep if you
change them.

**Step 0 — prerequisites.**

```bash
sudo apt-get update
sudo apt-get install -y git curl build-essential python3.12 python3.12-venv \
                    ca-certificates xz-utils
python3 --version          # Python 3.12.x (the floor is requires-python >= 3.12)
# Node.js 20+ with npm (NodeSource or the distro's nodejs package):
node --version && npm --version
```

Expected: a Python 3.12 line and a Node `v20`+ line. If
`python3 -m venv` later fails with "ensurepip is not available", the
`python3.12-venv` package is the fix (§6).

**Step 1 — clone.**

```bash
git clone https://github.com/nordeim/ledgersg.git
cd ledgersg
git log --oneline -1      # the checkout's HEAD — record it (the build SHA)
```

**Step 2 — PostgreSQL 16/17.** Either install a system server
(`sudo apt-get install -y postgresql-16` on Ubuntu 24.04 / `postgresql`
on Debian 12) OR use the repo's rootless script, which downloads the
distro's `postgresql-17` packages and extracts them under a prefix you
own — no root:

```bash
export PG_BASE="$HOME/pg"                      # any prefix you own
bash docs/setup_pg_z.sh
# [pg] resolved major: 17
# [pg] ready: postgresql://postgres:postgres@127.0.0.1:5432/app_db
```

Expected: the two `[pg]` lines above (the `app_db` database is the
script's own contract — LedgerSG creates its own databases next).
With a system server instead, run the Step 3 commands as the
`postgres` superuser (`sudo -u postgres psql`) and skip the
`PGPASSWORD=postgres` prefix.

**Step 3 — the loading role and BOTH databases.** The schema file's
DO blocks `CREATE ROLE`, so the loading role must be SUPERUSER.

```bash
PGBIN="${PG_BASE}/root/usr/lib/postgresql/17/bin"
PSQL() { PGPASSWORD=postgres "$PGBIN/psql" -h 127.0.0.1 -U postgres "$@"; }
PSQL -d postgres -c "CREATE ROLE ledgersg WITH LOGIN PASSWORD 'ledgersg_secret_to_change' SUPERUSER;"
# CREATE ROLE
for db in ledgersg_dev test_ledgersg_dev; do
  PSQL -d postgres -c "CREATE DATABASE $db OWNER ledgersg;"; done
# CREATE DATABASE   (×2)
```

**Step 4 — load the SQL-First schema into BOTH databases** (never
run `manage.py migrate` — the Makefile targets refuse). `psql -v
ON_ERROR_STOP=1` is the documented posture; the schema header also
sets `\set ON_ERROR_STOP on` itself and REFUSES a populated database
(the P332 guard) — only ever load into a FRESH database:

```bash
for db in ledgersg_dev test_ledgersg_dev; do
  PSQL -d "$db" -v ON_ERROR_STOP=1 -f apps/backend/database_schema.sql; done
# ends with no ERROR: line; the version stamp reads 1.2.108
```

Verify the census on BOTH databases (v1.2.109 — 48 domain objects /
158 RLS policies):

```bash
for db in ledgersg_dev test_ledgersg_dev; do
  PSQL -d "$db" -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%';"
  PSQL -d "$db" -tAc "SELECT count(*) FROM pg_policies WHERE schemaname IN ('core','coa','gst','journal','invoicing','banking','audit');"
done
# 48 / 158 on each database
```

**Step 5 — the runtime role's login (§4b).** The schema provisions
`ledgersg_app` and `ledgersg_owner` as NOLOGIN; without this step the
first pytest run fails with 28 password-authentication failures.

```bash
PSQL -d postgres -c "ALTER ROLE ledgersg_app WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION';" \
                 -c "ALTER ROLE ledgersg_owner WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION';" \
                 -c "ALTER ROLE ledgersg_app SET statement_timeout = '30s';" \
                 -c "ALTER ROLE ledgersg_app SET idle_in_transaction_session_timeout = '60s';"
# ALTER ROLE  (×4) — roles are cluster-wide: BOTH databases are covered
```

`CHANGE_ME_IN_PRODUCTION` is the password `.env.example` documents for
development and the value the direct-connection RLS tests expect;
rotate it on any real deployment (§12.3).

**Step 6 — Redis.** The backend answers 500 `tenant_context_error` on
every org-scoped request without it. The repo's rootless script builds
7.2.5 from source under `~/redis`; a system `redis-server` is equally
fine:

```bash
bash docs/setup_leg_redis.sh        # ends: "redis PING -> +PONG" and REDIS_LEG_OK
# (or) sudo apt-get install -y redis-server && redis-cli ping   # PONG
```

**Step 7 — the backend venv and `.env`.**

```bash
cd apps/backend
sed -e 's/^DB_HOST=localhost/DB_HOST=127.0.0.1/' .env.example > .env   # TCP scram path (§3's script)
python3 -m venv .venv && .venv/bin/pip install --upgrade pip
.venv/bin/pip install -e ".[dev]"
.venv/bin/python -c "import django; print('django', django.__version__)"   # the pyproject pin
.venv/bin/python manage.py check        # System check identified no issues (1 known django_ratelimit W001)
```

(The root `requirements.txt` is a stale second manifest — never
install from it.) Edit `.env`: `SECRET_KEY` (a real value on any
non-dev profile), `DB_PASSWORD=ledgersg_secret_to_change` for
`DB_USER=ledgersg`, `REDIS_URL`, `CORS_ALLOWED_ORIGINS` (the web
origin), and on a system PostgreSQL that authenticates by socket
keep `DB_HOST=localhost`.

**Step 8 — the bootstrap/seed steps the backend expects.**

```bash
.venv/bin/python ../../scripts/seed_beat_tasks.py
# → [seed-beat] created: peppol-status-poll-sweep … (nine rows; "exists" on a re-run)
cd ../..
bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000   # AFTER Step 9 is serving
# (idempotent: the demo user + org + contact + invoice/credit note + an F5 compute)
```

The beat rows are what the Celery scheduler reads — without them
nothing is scheduled (§6b). The demo substrate is what the live e2e
suite and the §11 spot checks log in with; the contained Docker stack
seeds both itself.

**Step 9 — run the backend.** Development: `runserver` under the
`development` profile `.env.example` selects:

```bash
cd apps/backend
.venv/bin/python manage.py runserver 127.0.0.1:8000 --noreload
# Starting development server at http://127.0.0.1:8000/
```

Production: the `production` profile, static files collected first,
`LOG_DIR` writable, served by gunicorn behind nginx (§12.1, §12.2):

```bash
sudo mkdir -p /var/log/ledgersg && sudo chown $USER /var/log/ledgersg
DJANGO_SETTINGS_MODULE=config.settings.production .venv/bin/python manage.py collectstatic --noinput
DJANGO_SETTINGS_MODULE=config.settings.production \
  .venv/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 3
# [INFO] Listening at: http://127.0.0.1:8000
```

**Step 10 — the health check.**

```bash
curl -s http://127.0.0.1:8000/api/v1/health/ | python3 -m json.tool
# {"status": "healthy", "database": "connected", "version": "<pyproject version>",
#  "audit_emit": {...}, "breach_corpus": {...}}      (503 "unhealthy" when the DB is down)
curl -s http://127.0.0.1:8000/api/v1/organisations/   # 401 {"error": {"code": "not_authenticated", ...}}
```

**Step 11 — the frontend.**

```bash
cd apps/web
npm install                                   # added N packages
npx playwright install chromium               # (or --with-deps chromium on a bare host) — e2e only
cp .env.example .env.local                    # NEXT_PUBLIC_API_URL=http://localhost:8000 (dev default)
npm run dev                                   # - Local: http://localhost:3000
```

Production (the ONLY supported build is the standalone server build;
set `NEXT_PUBLIC_API_URL` to the public API origin BEFORE building):

```bash
npm run build:server && npm start             # node .next/standalone/server.js
node ../../scripts/prod-csp-smoke.js          # 5/5 checks
```

Open the dev app at `http://localhost:3000` against the API at
`http://localhost:8000` — the same hostname form on both (§9's
origin-mismatch rule).

**Step 12 — the canonical test invocations.**

```bash
# backend (from apps/backend; the bare form collects tests/ AND apps/*/tests/ + common/tests/):
make test                                     # = pytest --reuse-db --no-migrations; 5764+ passed, 0 failed
ruff check .                                  # 0 errors
ruff check --select E501,I001,W,N apps common config tests   # the long-line/import/warning gate
make lint-mypy && make lint-mypy-tests        # the two shrink-only ratchets
# frontend (from apps/web):
npm run lint                                  # 0 errors, 0 warnings
npx tsc --noEmit                              # no output = 0 errors
npx vitest run                                # all test files passed
npx playwright test                           # the no-backend subset; `npm run test:e2e:full` needs Steps 8–11
```

A bare `pytest` is byte-equivalent to `make test` (pytest.ini carries
the flags); the exact counts live in `scripts/status_manifest.json`.
After a schema-file change run `make schema-parity` (repo root) once.

**Step 13 — (optional) the Celery worker.** Development runs tasks
inline (`CELERY_ALWAYS_EAGER=true`); production and the contained
stack dispatch through the Redis broker — run the worker and beat
units (§10, §12.1) and the email-outbox drain cron (§6c).

**Step 14 — verify end to end** with the §11 checklist (the login
cookie pair, the `/dashboard` reload persistence, the API spot
checks). When something refuses, §14's table names the shape.

Nothing is read from the repo root `.env` — each app has its own audited
template (backend: 34 settings-read vars, all listed — ENABLE_ADMIN and
LOG_DIR included, the two MFA envelope keys [§12.9], the two
breach-corpus knobs [§12.10, screening OFF by default], and the
WebAuthn posture pair [§12.11 — WEBAUTHN_RP_ID + WEBAUTHN_ORIGIN:
production MUST set its own, the dev defaults are localhost]; web:
live vars + a clearly-marked reserved section):

```bash
cp apps/backend/.env.example apps/backend/.env
cp apps/web/.env.example    apps/web/.env.local
```

Edit `apps/backend/.env` now: set `SECRET_KEY` (the production settings
refuse to boot on the placeholder — H-06 gate), `ALLOWED_HOSTS`,
`CORS_ALLOWED_ORIGINS` (must include the web origin), and the `DB_*` values
matching §3. Edit `apps/web/.env.local`: `NEXT_PUBLIC_API_URL` pointing at
the backend (browser-facing; `http://localhost:8000` for dev) and
`NEXT_OUTPUT_MODE` (`standalone` for server mode — see §9).

## 3. Install PostgreSQL (rootless — the verified path)

`docs/setup_pg_z.sh` installs PostgreSQL without root (Debian/Ubuntu:
`apt-get download postgresql-17 …` extracted with `dpkg-deb -x` into a
user-owned prefix), initialises it on `:5432` loopback-only, and starts it:

```bash
bash docs/setup_pg_z.sh
# [pg] ready: postgresql://postgres:postgres@127.0.0.1:5432/app_db
```

The script's own database (`app_db`) belongs to a sibling repo's contract —
LedgerSG creates its own role and databases (run once; SUPERUSER is
required because the schema CREATEs ROLEs in DO blocks):

```bash
# PGBIN derives from PG_BASE (P18/DOC-M9 + P19/X-M4 — the hardcoded
# sandbox path broke the fresh-host story on any other prefix). NOTE
# (P20/X-L4): the resolved MAJOR is printed by setup_pg_z.sh ("[pg]
# resolved major: 17"); export PG_MAJOR to match it — the shell cannot
# see the script's internal variable, so the :-17 fallback below is a
# default, not a probe.
export PG_BASE="${PG_BASE:-/home/z/my-project/pg}"   # adjust to your host
export PG_MAJOR=17                                    # = the major §3 printed
PGBIN="${PG_BASE}/root/usr/lib/postgresql/${PG_MAJOR}/bin"
"$PGBIN/psql" -h 127.0.0.1 -U postgres -d postgres -c \
  "CREATE ROLE ledgersg WITH LOGIN PASSWORD 'ledgersg_secret_to_change' SUPERUSER;"
for db in ledgersg_dev test_ledgersg_dev; do
  "$PGBIN/psql" -h 127.0.0.1 -U postgres -d postgres -c "CREATE DATABASE $db OWNER ledgersg;"
done
```

(When prompted, the postgres role's password is `postgres`. On a system
PostgreSQL, use its superuser for these two commands instead.)

Lifecycle (P20/X-M1: every path below derives from `$PG_BASE` — the
hardcoded sandbox paths broke stop/status on any other prefix; the logs
live under `${PG_BASE}/log/`):

```bash
"$PGBIN/pg_ctl" -D "${PG_BASE}/data" status
# stop / restart: same command with "stop" / "restart"
```

**P39 troubleshooting — the recycled-host recovery (walked live,
session 76):** if the data directory SURVIVED an unclean shutdown (a
killed VM/container — `PG_VERSION` still present) but the server
refuses to start with `FATAL: could not open directory "pg_notify"`,
the EMPTY housekeeping subdirectories were lost (some sandboxes/backup
tools drop empty dirs). Recovery: recreate them and let WAL recovery
run — no `initdb`, no data loss:

```bash
cd "${PG_BASE}/data"
mkdir -p pg_commit_ts pg_dynshmem pg_notify pg_replslot pg_serial \
         pg_snapshots pg_stat pg_stat_tmp pg_tblspc pg_twophase \
         pg_logical/snapshots pg_logical/mappings
chmod 700 pg_commit_ts pg_dynshmem pg_notify pg_replslot pg_serial \
          pg_snapshots pg_stat pg_stat_tmp pg_tblspc pg_twophase
"$PGBIN/pg_ctl" -D "${PG_BASE}/data" -l "${PG_BASE}/log/postgres.log" \
    -w -t 30 -o "-p 5432" start
# the log shows "database system was not properly shut down; automatic
# recovery in progress" → "redo done" — then the roles/databases/schema
# survive intact (verify with §4's own queries)
```

**P63 troubleshooting — the partially-survived ROOT prefix (walked live,
session 146, both shapes the same morning):** a recycle can keep the
`pg/root` **binaries** (initdb present) while dropping parts of the
extracted **share** tree — then `bash docs/setup_pg_z.sh` (pre-P63 its
extraction guard checked only initdb) skipped the re-extraction and
`pg_ctl start` died:

```
FATAL:  could not open directory ".../pg/root/usr/share/postgresql/17/timezonesets":
        No such file or directory
HINT:  This may indicate an incomplete PostgreSQL installation...
```

The P63 fix makes the script's guard require BOTH sides (the initdb binary
AND the `usr/share/postgresql/<major>/timezonesets` sentinel), so
**re-running `bash docs/setup_pg_z.sh` now re-extracts the debs over the
partial tree and starts cleanly** (the extraction is idempotent; the deb
cache under `${PG_BASE}/deb` survives these recycles). The same session
also hit the P39 data-dir shape right after the WAL-recovered boot
(`pg_notify` missing) — the two shapes compose: re-run the script, then
apply the P39 mkdir repair above if the log still shows a missing
housekeeping subdirectory.

On another host, any PostgreSQL works — keep the `DB_*` values in
`apps/backend/.env` in lockstep. See `skills/rootless-postgresql/SKILL.md`
for the full runbook (the `skills/` folder is reference material, not part
of the build).

## 4. Load the SQL schema (SQL-First — never run migrations)

The schema is the source of truth; Django models are unmanaged mirrors
(`managed = False`, `MIGRATE = False`). Load it into **both** databases —
`test_ledgersg_dev` is what the pytest suite runs against (P62/BE-C1:
`config/settings/testing.py` reads `DB_NAME` from the environment only —
the default `test_ledgersg_dev` applies locally regardless of
`apps/backend/.env`; CI sets the same value explicitly. Pre-P62 the
documented dev `.env`'s `DB_NAME=ledgersg_dev` leaked through decouple's
AutoConfig walk and silently retargeted the local suite — and any
unflagged pytest invocation — at the DEV database):

```bash
cd apps/backend
export PGPASSWORD=ledgersg_secret_to_change
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev     -f database_schema.sql
psql -h 127.0.0.1 -U ledgersg -d test_ledgersg_dev -f database_schema.sql
```

> **P179 (audit report 1's AUD-14): run psql with `-v ON_ERROR_STOP=1`**
> (or `-1`) when loading the schema by hand. The schema's own PostgreSQL
> ≥ 16 guard raises inside a `DO` block — under default `psql` flags the
> tool reports the error and continues, so a pre-16 host loads EVERYTHING
> ELSE and appears to succeed (an advisory guard only when the caller
> doesn't stop). `ON_ERROR_STOP` turns the guard into the hard refusal it
> was designed to be:
> ```bash
> psql -v ON_ERROR_STOP=1 -h 127.0.0.1 -U ledgersg -d ledgersg_dev -f database_schema.sql
> ```
> The §4b verification census below is the belt-and-braces check either way.

**§4b The role-password bootstrap seam (P172 — the step the plain load
skips):** the schema's §15 provisions `ledgersg_app` / `ledgersg_owner`
as **NOLOGIN** (P122: the file ships no password — fail-closed). A bare
`psql -f` therefore leaves both roles unreachable, and the first pytest
run fails with **28 password-authentication failures** (the RLS,
MFA-RLS, audit-SECDEF, and timeout families — every suite that connects
as the serving role; the P206 session re-measured the signature at 28
rows — the family grew 22 → 28 through the p160/p174/p177 additions —
and re-proved the single-ALTER remedy live on a fresh host). Pass the passwords AT LOAD TIME, or ALTER them
after:

```bash
# the load-time seam (the schema's own §15 psql meta-variables):
LEDGERSG_APP_PASSWORD=… LEDGERSG_OWNER_PASSWORD=… \
  psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev \
       --set=app_password="$LEDGERSG_APP_PASSWORD" \
       --set=owner_password="$LEDGERSG_OWNER_PASSWORD" \
       -f database_schema.sql
# (repeat for test_ledgersg_dev — the suite's own DB)

# or the documented dev default, post-load (BOTH databases — the suite
# connects as ledgersg_app against test_ledgersg_dev):
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev     \
  -c "ALTER ROLE ledgersg_app WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION';" \
  -c "ALTER ROLE ledgersg_owner WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION';"
psql -h 127.0.0.1 -U ledgersg -d test_ledgersg_dev \
  -c "ALTER ROLE ledgersg_app WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION';" \
  -c "ALTER ROLE ledgersg_owner WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION';"
```

Verify (a fresh v1.2.105 load carries 47 domain tables + the 1 domain
view `audit.org_event_log` in the seven domain schemas this query
counts = 48 — the table chain: the P89 core.email_invitation, the
P101 password_reset_token / email_verification_token, the P102
core.consent_record and the P104 core.pdpa_breach_log are the
31st–34th tables; the P136 MFA/TOTP core rung (v1.2.31) adds
core.totp_device + core.totp_recovery_code as the 35th–36th tables
and carries the policy set to 123; the P137 step-up rung (v1.2.32)
adds NO table and NO policy — two columns on existing tables + two
vocabulary words only; the P139 WebAuthn rung (v1.2.33) adds
core.webauthn_credential + core.webauthn_challenge as the 37th–38th
tables and carries the policy set to 129 and the covered census to
34 — the count 39 at that era; then the post-P139 rung chain:
+gst.reminder_delivery (P186, v1.2.51), +gst.retained_asset (P189,
v1.2.52), +core.email_outbox (P197, v1.2.56),
+gst.settlement_allocation (P239, v1.2.78 — the FIRST new table
since P197), +core.uen_claim (P240, v1.2.79), +core.filing_break_glass
(P241, v1.2.80), the P242 re-baseline index rider HOLDS (an index
adds no table), +core.schema_rung_history (the P244 ledger rung),
+gst.invoicenow_coverage_document (the P249 coverage rung), and
+core.session_revoke (the P251 logout-scoping rung, v1.2.86 — the
census 47/154 → 48/157; every rung since P251 HOLDS 48)); the
token-blacklist (§15b) and Django framework tables (§15c) land in
`public` and are NOT counted here — but the auth_* family (§15c's
auth-app mirrors) lands in `core` once `manage.py migrate` runs
(the P62/P299 posture — the reason the verification query below
carries the auth_-excluding form: a pytest-touched volume's
`core.auth_group`/`core.auth_group_permissions` `--reuse-db` residue
reads 50 unfiltered and false-alarms "partial load"). The count is
48 on any schema-load-only host. The P106c block is idempotent —
re-running the whole file on a v1.2.13 host applies the append_event
diff contract in place (the documented §13 upgrade path):

```bash
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%';"
# 48 (47 product tables + the 1 domain view audit.org_event_log — the
# P91 gate derives this from the schema file; the §4 prose above states
# the same count and carries the full rung chain; the auth_-excluding
# form is the P299 parity-gate scoping precedent — a pytest-touched
# volume carries the core.auth_group/core.auth_group_permissions
# --reuse-db residue and the unfiltered form reads 50, false-alarming
# "partial load")
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*) FROM information_schema.columns WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND data_type='numeric' AND numeric_precision=19 AND numeric_scale=4;"
# 73 (the money columns at numeric(19,4) across the 48 objects —
# re-measured live at P303; the pre-rung-chain era count was 48)
# P65/BE-M1 — the audit-log write surface is FULLY closed (v1.2.4 §19:
# the SECURITY DEFINER writer audit.append_event is the ONLY INSERT path;
# there is NO INSERT policy — direct INSERT by any non-superuser role is
# denied. Pre-v1.2.4 the scoped policy still admitted two shapes, both
# proven live as ledgersg_app: the NULL-org noise row and the
# self-set-context org-attributed row):
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -tAc \
  "SELECT count(*) FROM pg_policies WHERE schemaname='audit' AND tablename='event_log' AND cmd='INSERT';"
# 0
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -tAc \
  "SELECT p.proconfig FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='audit' AND p.proname='append_event';"
# {"search_path=pg_catalog, audit, public}
```

**Existing database on schema ≤ v1.0.2?** Do not re-load. Apply the §16
in-place widening block at the end of `database_schema.sql` (monetary
columns 10,4 → 19,4; idempotent — it skips when nothing remains):

```bash
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -f - < <(sed -n '/^-- §16/,/^-- §17/p' database_schema.sql)
```

**Existing database on schema v1.1.0 (post-widening, pre-P15)?** Apply the
§17 RLS-completion block (idempotent DO blocks — safe to re-run):

```bash
cd apps/backend
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -f - < <(sed -n '/^-- §17/,/^-- ╚══/p' database_schema.sql)
# Verify: every tenant table has row-level security enabled
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -c \
  "SELECT n.nspname||'.'||c.relname FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('core','gst','audit','invoicing','banking','journal','coa') AND c.relkind='r' AND NOT c.relrowsecurity AND c.relname NOT IN ('app_user','currency','account_type','account_sub_type');"
# (expected: 0 rows — only the documented globals are un-scoped)
```

**Existing database on schema v1.2.0 (pre-P17)?** Apply the §15c block
(idempotent `CREATE TABLE IF NOT EXISTS` — safe even on databases that
already carry some of these tables):

```bash
cd apps/backend
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -f - < <(sed -n '/^-- §15c/,/^-- §16/p' database_schema.sql)
```

The §15c tables let the pytest suite run transactional test classes — the
teardown flush needs `django_session` / `django_admin_log` /
`django_content_type` (the P17 fresh-host gap: on a schema-only v1.2.0
database every transactional teardown errored out).

**Existing database on schema v1.2.2 (pre-P64)?** Apply the §18 audit-
INSERT-policy scoping block, then §19 (both idempotent; the standing
gates `apps/backend/tests/security/test_audit_log_insert_policy_p64.py`
and `test_audit_log_secdef_writers_p65.py` pin the shapes):

```bash
cd apps/backend
sed -n '/^-- §18  AUDIT INSERT POLICY SCOPING/,/^-- §19/p' database_schema.sql | grep -vE '^-- ' > /tmp/section18.sql
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev     -f /tmp/section18.sql
psql -h 127.0.0.1 -U ledgersg -d test_ledgersg_dev -f /tmp/section18.sql
```

**Existing database on schema v1.2.3 (pre-P65)?** Apply the §19
SECURITY-DEFINER-writer block (idempotent — CREATE OR REPLACE FUNCTION
+ DROP POLICY IF EXISTS; the emission layer calls it through
`AuditEventLog.emit`):

```bash
cd apps/backend
python3 - <<'PY'
src = open('database_schema.sql').read()
start = src.index('-- §19  AUDIT SECURITY-DEFINER WRITER')
end = src.index('-- VERSION CHANGELOG', start)
open('/tmp/section19.sql','w').write(src[start:end])
PY
psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev     -v ON_ERROR_STOP=1 -f /tmp/section19.sql
psql -h 127.0.0.1 -U ledgersg -d test_ledgersg_dev -v ON_ERROR_STOP=1 -f /tmp/section19.sql
```

**Never run `python manage.py makemigrations`** — schema changes are
hand-written DDL patches + version bump + model alignment, gated by
`tests/invariants/test_schema_conformance.py`.

## 5. Install Redis (rootless)

The backend 500s every org-scoped request with `tenant_context_error`
without Redis (the membership cache). Rootless install on Debian/Ubuntu:

```bash
mkdir -p ~/redis/deb ~/redis/root && cd ~/redis/deb
apt-get download redis-server redis-tools liblzf1
for f in *.deb; do dpkg-deb -x "$f" ~/redis/root/; done
export LD_LIBRARY_PATH=~/redis/root/usr/lib/x86_64-linux-gnu
~/redis/root/usr/bin/redis-server --daemonize yes --port 6379 \
  --dir ~/redis --save '' --appendonly no
~/redis/root/usr/bin/redis-cli -p 6379 ping   # PONG
```

(`liblzf1` is required by the extracted redis binaries. A system
`redis-server` or a managed Redis is equally fine — point `REDIS_URL` at it.)

### 6b. Seed the Peppol housekeeping beat tasks (P81 — once, after §6)

The repo's Celery beat uses django-celery-beat's DatabaseScheduler,
which schedules NOTHING until `PeriodicTask` rows exist. P81 ships the
documented seeder (idempotent — safe on every bootstrap):

```bash
cd apps/backend
.venv/bin/python ../../scripts/seed_beat_tasks.py
# → [seed-beat] created: peppol-status-poll-sweep    (every 15 min)
# → [seed-beat] created: peppol-transmission-cleanup (daily, the 90-day
#                                                     stale non-final-log sweep)
# → [seed-beat] created: peppol-overdue-sweep         (daily)
# → [seed-beat] created: pdpa-token-purge             (daily)
# → [seed-beat] created: peppol-ack-sla-sweep         (daily)
# → [seed-beat] created: pdpa-breach-clock-sweep      (daily)
# → [seed-beat] created: breach-corpus-sweep          (daily)
# → [seed-beat] created: turnover-snapshot-sweep      (every 30 days)
# → [seed-beat] created: gst-filing-reminder-sweep    (daily, P176/audit 2's I-04)
```

Without it: the delivery-status backstop poll never runs, the 90-day
stale non-final transmission-log cleanup never runs, no document
is ever MARKED overdue (the state machine's OVERDUE branch — the
pre-P81 gaps the external audit verified) and no filing-due
milestone reminder email is ever sent (the P176 gap, audit 2's I-04).
P174: every sweep's
DISCOVERY now rides the SECURITY DEFINER listers
(`core.list_organisation_ids` · `gst.list_inflight_transmission_
pairs` · `core.list_overdue_breach_org_ids` — schema rung v1.2.45),
so the rows a NULL-GUC celery worker could never see through the RLS
policies are dispatched anyway; the task bodies keep their per-org
tenant contexts. P176/NEW-7: the contained Docker stack seeds these
rows automatically at every boot (the compose api/beat entrypoint
hooks — the Docker route below); a source deployment runs this script
once manually (this section).

### 6c. The email-outbox dispatcher's cron contract (P198 — the P197 forward row's deployment seam)

The generic email outbox (P197, schema rung v1.2.56) writes a PENDING
`core.email_outbox` row in-transaction at every send site; the send
itself fires best-effort at queue time (a transport failure NEVER
fails the business request — the row stays PENDING). The DRAIN is the
management command (the command is the seam — no daemon shipped):

```bash
cd apps/backend
# 1. dry-run first (the operator's read-only walk):
.venv/bin/python manage.py dispatch_email_outbox
# → would dispatch N PENDING (M expired leases reclaimed), 0 failed

# 2. the real drain (the cron line — every 5-15 minutes):
.venv/bin/python manage.py dispatch_email_outbox --commit --batch-size 50
```

The cron/systemd-timer cadence: **once per 5–15 minutes**. The
semantics (P197's §1, re-documented here as the deployment contract):
claim-first (a row is claimed with a 15-minute lease — a crashed
worker's rows return to PENDING at expiry; a stamped row is never
re-claimed), `FOR UPDATE SKIP LOCKED` (two concurrent sweeps cannot
double-claim), the bounded retry (3 attempts → the terminal FAILED
with `last_error` — the operator's triage surface). The exit
criteria: a healthy drain reports zero PENDING rows; a growing PENDING
count with FAILED rows means the transport itself (the `EMAIL_BACKEND`
knob) needs attention. Dev keeps Django's console backend (the e2e
token channel); production sets the SMTP/SES backend via the standing
knob.

## 6. Backend install

```bash
cd apps/backend
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python manage.py check     # 0 errors (1 known django_ratelimit W001)
```

**P62/DOC-M2 — the venv prerequisite (hit live on the fourth-recycle fresh
host):** `python3 -m venv` needs `ensurepip`, which a bare Debian host does
not carry — the failure reads *"The virtual environment was not created
successfully because ensurepip is not available … apt install
python3-13-venv"*. Rootless hosts cannot `apt install`; the two verified
workarounds (both exercised 2026-11-30): create the venv from any
interpreter that carries pip's bootstrap (`/path/to/pip-carrying-python -m
venv .venv` — this sandbox's venv-python 3.12.16 worked; the project floor
is `requires-python = ">=3.12"`), or `uv venv .venv` + `uv pip install -e
".[dev]"`. Where root IS available, `apt install python3-venv` is the
canonical fix.

## 7. Backend verification (the suite must be green)

```bash
export DB_NAME=test_ledgersg_dev DB_USER=ledgersg DB_PASSWORD=ledgersg_secret_to_change \
       DB_HOST=127.0.0.1 DB_PORT=5432
pytest --reuse-db --no-migrations -q
# P339/A1: the suite carries its OWN owner credential — the drill gates and
# the rung stamper/applier scripts take `ledgersg`'s password from
# settings.DATABASES (the DB_PASSWORD above), never from an exported
# PGPASSWORD; `PG_BIN` may name the directory OR the psql binary. The
# pre-P339 dev-sandbox recipe exported the APP role's password as
# PGPASSWORD and failed 20 rows on a correctly built host.
# P336: the canonical invocation is `make test` from apps/backend — a
# bare `pytest` is byte-equivalent (pytest.ini's addopts carry the
# flags) and the bare form collects tests/ AND apps/*/tests/ +
# common/tests/ (a `tests`-scoped run misses the per-app trees).
# expected (post-2027-01-02 P351): 6124 passed, 0 failed, 0 skipped (the exact count lives in scripts/status_manifest.json; the historical ladder follows — the P335 figure was: 5750 passed, 0 failed, 0 skipped (the count MOVES to P335, +50 — the P334 follow-through family 14 [the racy re-auth counter, the expired-lock sliver, the typed-envelope AST pin, the lint's fatal ledger + import aliases, the SIGTERM trap harness, the comment pins] + the blank/padded REQUIRE_FILING_MFA rows 10 + the reload guard's caller ON_ERROR_STOP 2 + the F7 deadline's strict MFA gate 2 + the same-site Origin arm 22; the P334 rows, +73 — the reload guard's value check + the blank REQUIRE_FILING_MFA production default + the re-auth lockout lane + the mobile drawer geometry + the F7 deadline step-up + the date-expired F7 refusals + the unique coverage order + the same-site auth guard + the decoded-bytes key denylists + the recovery/drill/probe robustness; the P332 rows, +12 — the populated-database guard + the v1.2.108 posture rung + the P331 review follow-through; the prior note: the v1.2.107 audit auth-shape vocabulary rung + the WebAuthn/MFA hygiene family + the P330 follow-through + the container-lane audit-word mirror (+22 at P331); the five 2026-12-29 reports' validated register (+37 at P330); the step-up retry's enrolment lane) (+3 the P327 rows [the audit-index discoverability truth gate test_audit_index_truth_p327.py — the register's count line pinned to the docs glob count + the row bidirectionality + the last-re-pinned line; docs/AUDIT_INDEX.md regenerated 66 -> 87 reports] — the corpus pins re-aimed at the manifest's P327 cells) (+8 the P326 rows [the container-lane v1.2.106 parity mirror's text-pin family — the P325_RESTRICT steady-state probe + the verify_p325_rung_or_die initdb mirror + the orchestrator's 2.49.0 entry + the README note] — the corpus pins re-aimed at the manifest's P326 cells) (+19 the P325 rows [the populated-drill chain family 5 + the statutory-retention family 5 + the residual-acknowledgment family 5 + the computed-label family 4] — the corpus pins re-aimed at the manifest's P325 cells) (+24 the P324 rows [the v1.2.105 filing-evidence family 11 + the supersession persistence/typed reversal 5 + the org PATCH unknown-field gate 4 + the Payment PROTECT mirror 3 + the honest divergence message 2] — the M-4 month-end fixtures repair 10 existing rows in place; the corpus pins re-aimed at the manifest's P324 cells) (the P323 box-lane NUMERIC(19,4) bound closure adds the 5-row family — the magnitude + the precision typed 400 gates; the P321 review-figures UI closure adds NO backend rows — the web tier's closure (+6 vitest rows) + the live UI walk; the P320 evidence wave's audit + live walks carry over; +16 the P319 rows [the P318-registered register executed: the segregation refusal family 9 — the review seam's figures payload + the file-time reviewed_boxes_divergent refusal + the re-review loop; the parity drill's app-role battery + dimension breadth; the zero-basis apportionment warning; the F8 SR-rate derivation; the tv bool guard] +5 the corpus re-pin rows re-measured live)
# (+21 the P318 rows [the F7 supersession reversal 4 + the ORM RESTRICT mirrors 4 + the override-divergence disclosure 3 + the seed-chain pins 2 + the portability trio's own re-measures] — the historical ladder below keeps the wave arithmetic) (+27 the P310 rows [the gate's own scope completion: the AST gate's rule 5 (the bin FILE form outside a default position — the p294 or-arm, the register's own row, RED-observed at exactly the one live offender) + the seam-call fallback exemption (args[0] — the docstring-vs-code mismatch) + the env-read DSN-shape narrowing; the blind-spot containment pins (the f-string DSN inventory + the scripts/ PGHOST family's value-coherence); the multiplicity doctrine (the call-site pins carry expected counts — a single-site re-vert of the p224 pair answers RED); the empty-PGHOST ambient normalization; the Hostinger arithmetic fossil corrected + the arithmetic-coherence pin] +39 the P307 rows [the PR-4 seam family's completion: the shared helper tests/_pg_seams.py + the eleven files' runtime-site adoption; the seam-resolution pins +5; the DSN parity pins +6; the AST standing gate +2; the p295 d1c/d1d fresh-test-DB fixture; the substrate tools' own doctrine +12; the 13 era scripts' value-pins +14]
# (+41 the P306 rows [the E111 family's WRITER-side completion: the stamper's _header_version capture widened + the canonical refusal at the read boundary, +5 pins RED-first (t1-t4 + t5) + the F2 anchoring rider; the CON-M2 FROM-aware era gate: era_pre_flight_gate + era_gated_databases in scripts/_rung_pre_flight.py, the 13 pre-P244 era scripts gated before their DDL (the adoption trap honored — a genuine pre-ledger baseline NEVER refused; the wrong-baseline volume aborts BEFORE mutation; the ledger-bearing volume answers the typed exit-3 skip — the live drill observed on all 13), p241's own census allow-list widened to the p243 treatment, +36 tests (the verdict matrix + the 13-script source pins + the live exit-3 pin + the p241 allow-list pin)] (+1 the P297 row [the p233/g7 status-header badge pin — the PAD badge cell's own drift class killed at the manifest] [+23 the P293 rows [the argv seam's completeness 5 + the fence's own evidence + hardening 7 + the survivor's own name 8 + the probe's own honesty 2 + the apply-gate copy pin 1] [+18 the P292 rows [the verdict's evidence 4 (the dangling-squat sibling, the digest-mismatch sibling, the symlinked sibling, the unreadable sibling — each spoken for AND named a survivor, never debris) + the survivors named 4 (the audit-outage abstention's survivor, the anchor-less abstention's survivor, the compensating anchor-less survivor, the publish-OSError survivor — each visible in the new survivors report arm) + the unattributed control 1 (the genuinely unattributed aged sibling STILL debris) + the health probe's honest diagnosis 2 (the unparseable-banner behavioral detail + the healthy-banner stale-volume control) + the stamper's argv seam 3 (the malformed --rung-version typed exit naming the value, the unparseable header's typed exit, the well-formed earlier-version control) + the fence's read-side parity 4 (the rotation's zero-sid fence read (the resurrection refused), the replay sweep's zero-sid fence write, the sessions console's zero-sid lineage marker, the missing-sid stock-semantics control)] [+18 the P291 rows [the stamper's typed exit 2 (the malformed-row typed exit in the SHARED stamper + the per-row naming) + the one-report verdict 4 (the boundary race, the audit-outage survivor, the anchor-less survivor, the unattributed control) + the emit-side guard + the logout fence 3 (the drifted-emit errors arm, the publish-conflict control, the zero-sid fence row) + the probe-failure honesty 4 (the failed-probe copy + the damaged-volume control, both gates) + the health-probe parity + the copy 5 (the non-UTF-8 fallback, the past-4096 banner, the default-path control, the unparseable copy, the NOTICE's layer naming)] [+17 the P290 rows [the strict-digest honesty 2 (the readable non-JSON + the non-dict JSON finals answer MISMATCHED, never a mid-walk crash) + the liveness doctrine 6 (the live-Phase-3 race never recovers, the fresh-compensating ok + in-flight, the after-grace completion, the fresh-resumable in-flight, the after-grace resume, the racing-verify a3a interleave) + the conflict doctrine 2 (the dangling squat + the EEXIST-different-content race answer MISMATCHED) + the preflight/machinery 5 (the no-dir disclosure, the validator parity, the damaged-volume refusal, the malformed-row typed exit, the int-0 sid twin) + the copy honesty 2] [+19 the P289 rows [the reconciliation honesty matrix 13 (the symlink-doctrine arm, the compensating completion + its idempotency guard, the two-run closure of the link-then-commit-failure, the emit-failure control, the unreadable-final errors arm, the dangling-symlink pre-flight refusal, the dry-run's rehearsal 4, the unknown-age in-flight bin, the realpath orphans) + the preflight/seams 6 (the rung gate's source pin + its numeric tuple proof, the sid normalization + the cap control, the copy honesty 2)] [+27 the P288 rows [the recovery machinery matrix 19 (the committed/published split, the walk resilience, the manifest path integrity, the audited recovery, the 0600 mode, the typed boundary, the in-flight grace, the info fold-ins, the vocabulary rung) + the seam tails 4 (the probe's three-way wording, the rowcount-aware promote + its control) + the replay re-check 4 (the mid-sweep rotation caught, the capped flood, the quiet control, the log wording)] [+22 the P287 rows [the two-phase purge durability matrix 12 + the dashboard unfiled-basis 4 + the set-default-org flip 3 + the migration-machinery visibility 3] [+2 the P273 rows [the six-report convergence wave: the release-gate lane's tsc-0 restoration + the review banner + the effective deadline; the Peppol settings round-trip + the totals vocabulary + the BCRS deposit skip + the correction race + the ACTIVE filter; the replay family revocation + the deactivated-org reach + the default demotion; the archive's field census (archive_version 2); the v1.2.97 RLS purge rung; the migration machinery] [+2 the P273 rows [the coverage position-status module's 2: the open-return disclosure + the filed-return immutable-family row] [+7 the P272 rows [the coverage declare-null-honesty module's 7: the null-evidence/null-exclusion/OUT_OF_SCOPE-invariant/null-ref/null-counterparty arms + the absent-key equivalence control + the real-string control] [+7 the P271 rows [the coverage declared-totals module's 7: the declared/submitted/pending controls + the never-submitted doctrine row + the past-deadline arm + the exhaustive-vocabulary row + the orthogonality row] [+8 the P270 rows [the coverage stale-read module's 8: the amounts/date/filing-basis/type edit arms + the manual/left-the-set/aligned controls + the GET row] [+5 the P269 rows [the coverage-read identity module's 4 + the p159 corpus total-pin row] [+12 the P242 re-baseline rows [+38 the P241 sole-filer-break-glass rows [+25 the P240 claim-then-verify-UEN-lifecycle rows [+35 the P239 settlement-allocation-ledger rows [+11 the P238 M04-deeper auto-include rows [+29 the P237 register-execution rows [+25 the P236 DB-invariant-backstop-and-truth-surface rows (+10 the p216 truth-corpus + payment-evidence-bounds modules [the six 2026-12-14 round-10 audit reports validated at the live tree; their four actionable residuals: the truth-corpus drift family re-aimed at the manifest, the three !r repr-leak sites, the IGDS whole-dollar presentation tail, the payment-date upper bound]; (+13 the p215 host-adaptation env-seam modules [the host-adaptation env-seam merge wave — the Hostinger VPS change request CR-1…CR-4 (docs/changes_merge_request_with_justifications.md, the pending upstream decision Addendum 8 records) merged upstream as four default-parity env seams: CR-4 the playwright webServer.url readiness probe honours PLAYWRIGHT_BASE_URL (the baseURL line's own expression — a hardcoded loopback probe never reuses the running server on a host where the dev server is reachable at the env URL but not at loopback, the duplicate-dev-server .next corruption class); CR-2 the testing cache LOCATION honours TEST_REDIS_URL in the same file's own P62/BE-C1 DB_NAME doctrine (os.environ.get, invocation-env-only — the CR document's config() form measurably resolves an EMPTY .env row to '' instead of the default, the decouple empty-row trap the .env.example→.env copy flow would trip); CR-1 the development ALLOWED_HOSTS honours the env seam in the base profile's own Csv() idiom (base.py:97's exact cast, the P96 loopback-pair default posture preserved); CR-3 the five live-DB DSN test files (9 sites) honour TEST_PG_HOST via the concatenation form (the {db} placeholder + the literal 5432 port untouched; the literal VPS socket path merged NOWHERE — the never-merge guard row pins that): the standing gate tests/security/test_host_adaptation_env_seams_p215.py (13 rows — the seam rows + the default-parity controls + the env-honour subprocess proofs + the never-merge guard) pins every seam to the default-parity contract (env unset → byte-identical values, the canonical/CI/docker behaviour unchanged by construction); NO schema rung — v1.2.66 holds, the census HOLDS at 42/141; NO production behaviour change]; (+13 the p214 app-tier doc-truth modules [the app-tier doc-truth wave — the standing stale-live-figure sweep (the drift class P213's gate shut on the poster + Hostinger families) found the app-level operator docs: apps/backend/README.md (six stale rows — Python 3.13+ vs the pyproject's >=3.12 floor, the schema row v1.2.4 vs the header's v1.2.66, 130 NUMERIC(19,4) columns vs the live census 61, the dead pytest example path, make migrate presented as a runnable command while the target is the exit-1 SQL-First guard, the nonexistent /invoices/ endpoint row vs the real invoicing/documents/ route) + apps/backend/TESTING.md (ledgersg_test vs the settings' canonical test_ledgersg_dev, 'Migrations are applied' vs the --no-migrations doctrine, the tail 'Test Count: 51' vs the manifest's 3751) + apps/web/STARTUP_GUIDE.md (the foreign /home/project + /opt/venv absolute paths, the dead npm build/serve scripts, the reserved ENABLE_* flags presented as required) + apps/web/README.md (the create-next-app boilerplate — the P73 dead-surface class's last scaffold artifact): the standing gate tests/security/test_apptier_doc_truth_p214.py (13 rows — the python floor, the schema version, the numeric census, the pytest paths, the make commands + the guard, the endpoint resolution, the DB name, the migration doctrine, the tail count, the foreign paths, the npm scripts, the env block, the web README's project truth) pins the app-tier family to the live truth sources (the pyproject, the schema header, the test-DB census, the URL resolver, the Makefile, the settings' canonical DB name, the package.json scripts, the manifest); NO schema rung — v1.2.66 holds, the census HOLDS at 42/141]; (+9 the p213 unpinned-surface-truth modules [the unpinned-surface truth wave — the standing stale-live-figure sweep (the drift class P212's F-A closed on the docker family) found TWO more unpinned surface families: the poster's stat-tile family (the RLS-policies tile read 129 vs the live census 141, the domain-objects tile 39 vs 42, the no-JS/sr-only tests fallback 4,268 vs the manifest badge 5,142, the prov line 'sprint P178 · schema v1.2.47 · manifest 2026-12-11' + the top comment's v1.2.61 — two mutually-inconsistent stale schema versions vs the live v1.2.66, and the sprint tile + both plan links twelve waves stale at P178) + the Hostinger skill's live rows (the end-state 'backend venv (Django 6.0.10)' + the pip-install comment vs the pyproject's 6.0.11, the end-state figures pytest 3594/vitest 1312 + the §11 validated-tree manifest row + the p110 arithmetic vs the manifest's 3742/1314/86): the standing gate tests/security/test_unpinned_surface_truth_p213.py (9 rows — the census tiles + the tests fallback + the schema versions + the sprint surfaces + the Django rows + the figure rows + the p110 arithmetic) pins BOTH families to the live truth sources (the manifest, the schema header, the test-DB census, the pyproject pin, the docs/ plan register — the P84 corpus-truth doctrine extended to the surfaces the finite pinned set never covered); NO schema rung — v1.2.66 holds, the census HOLDS at 42/141]; (+3 the p212 dependency-security floor modules [the dependency-security wave — the standing pip-audit posture check re-run at the P211 tree surfaced SEVEN CVEs in exactly one package, django 6.0.10 (CVE-2026-132092 the range/in-lookup SQL-injection row, -132809 and -124827 the gis pair inert here, -127929 and -119642 the admin changelist pair inert in production, -115868 truncatechars_html, -125673 UpdateCacheMiddleware — every one fixed in the same-line 6.0.11 patch release): the pyproject bump django==6.0.10 to django==6.0.11 + the venv reinstall (pip-audit re-proven 0 known vulnerabilities; npm audit 0, prod + full) + the standing gate tests/security/test_dependency_security_floor_p212.py (the CVE floor row + the manifest-venv coherence row + the floor-constant self-check); NO schema rung — v1.2.66 holds, the census HOLDS at 42/141]; (+13 the p211 security-notification modules [the out-of-band security-notification wave — audit report 1's F-09 closed at last (the LOW row that waited on the owner's SMTP side through P207/P209/P210 — the AgentMail credentials arrived this session): the three notification kinds MFA_DEVICE_LOCKED (the TOTP lock + the passkey twin's lock), MFA_DISABLED (the disarm), RECOVERY_CODE_USED (the single-use consume, the body carrying the audit's own 'N codes left' count) — schema rung v1.2.66 CONSTRAINT-WIDENING ONLY (the census HOLDS at 42/141), the EmailOutbox KINDS registry widened in-step, the dispatch rides the P197 outbox seam (send_via_outbox — the availability doctrine: a delivery failure NEVER breaks the business request, the durable row stays PENDING for the drain); the notification service + the three plain-text templates + the four call sites (mfa_service's lock/disarm/consume + webauthn_service's twin lock); the production SMTP knobs (production.py reads the six config() rows — every default is Django's own, a host that sets nothing keeps the pre-P211 posture; the dev/service profiles stay console — the z_sandbox dev doctrine UNTOUCHED) + the .env.example rows + DEPLOYMENT §12.4's rewrite; the live AgentMail SMTP proof (scripts/p211_agentmail_smtp_probe.py — the SSL handshake + login + the three notification-shaped sends to the owner's own inbox + the IMAP arrival check all PASSED live, credentials env-only and shredded after)]; (+22 the p210 read-posture-unification modules [the read-posture unification wave — the external API authorization audit's six validated findings closed: the banking 403 plain-string family joins the P209 typed envelope (X-1 — the ten sites raise the typed permission_denied, the message text unchanged so the toast UX is byte-identical); the fiscal-year list read spill retired (X-2 — the class-level CanCreateJournals gated nothing but the GET; the read joins the sibling periods posture, member-open); the GST returns read gate (X-3 — the list/detail GETs member-open, the writes keep CanFileGST at the method level, the typed refusal); the global-role seed idempotence (X-4 — schema rung v1.2.64, the five guarded INSERTs, the census HOLDS at 42/141); the guide P196 register-to-login example gains the P197 verified-gate annotation (X-5); the contact DELETE joins the P106 bodyless-204 verb contract (X-6)]; (+28 the p209 envelope-unification modules [the envelope unification wave [F-08/R9-L1 — the JSON 404/500 fallback handlers for /api/ (every unknown sub-route and malformed-UUID path answers the typed envelope, never Django HTML) + the DRF-native envelope unification (every serializer 400 and detail-only 401-405-429 shape rides the ONE envelope; the field errors under details.field_errors) + the lock-cap operator unlock R9-L2 (the mfa_unlock_totp_device command, the reseal precedent's own shape, the audited MFA_DEVICE_OPERATOR_UNLOCK row — schema rung v1.2.63 FUNCTION + CONSTRAINT rider, the census HOLDS at 42/141) + the dashboard threshold rename R9-L8 (gst_threshold_amount becomes current_turnover; the alerts twin becomes gst_threshold_limit)]]; (+29 the p208 filing-seam-four-eyes modules [the filing-seam four-eyes wave [audit 2's R9-M2 — the org-level maker-checker toggle require_four_eyes_filing rides the P157 policy registry: knob ON, the filing seam REFUSES reviewer==filer REGARDLESS of the member census (the strict mode; the single-user org must add a second filing-capable member, or the org manager turns the policy off — the toggle IS the documented single-user fallback); knob off/absent keeps the P154 count-based gate]]; (+32 the p207 MFA-policy-resolver modules [the MFA-policy resolver wave [the 2026-12-13 audits' highest remaining finding closed: the org-policy MFA consult's core.organisation_setting read was RLS-invisible under the ledgersg_app role on the auth routes (the middleware sets only app.current_user_id there — the generic SELECT policy org_id = core.current_org_id() reads NULL — so the knob query returned 0 rows and the login/refresh gates passed a factor-less knob-listed member past the 14-day window: the fail-open R8-H3); the fix is the audit's own named shape — the SECURITY DEFINER resolver core.resolve_enforced_mfa_bindings (schema rung v1.2.62 FUNCTION ONLY, the census HOLDS at 42/141, the pinned search_path + STABLE, the RLS policy untouched); the resolver returns ONLY the caller's own binding rows (no cross-tenant disclosure)]]; (+21 the p206 file-seam-integrity modules [the file-seam integrity wave [the 2026-12-13 audits' four statutory-seam escapes closed TDD-first: the IGDS escape hatch — file_return now REFUSES a non-IGDS org's nonzero box19/box21 override with the typed igds_section_requires_approval the docs always claimed (three audits live-proved the leak; the blessing tests replaced by refusal rows; the IGDS-approved identity rows unchanged); pay_return PERSISTS the declared payment_date in paid_at (the org-timezone convention) and the DETAIL read carries the payment block + paid_at; the period-create IntegrityError swallow narrows to the exact-duplicate race (the trigger's GST-P201 refusal surfaces typed — never the silent 201/0-periods skip); the journal create surface is MANUAL-only (the source_type forge closed at the API boundary); the blank UEN stores NULL (the second UEN-less org registers — the distinct-NULL UNIQUE semantics); the return_already_filed message names the real request-f7 route and the invalid-box message renders the plain value (never the Python repr); NO schema rung — the census HOLDS at 42/141, the pins stay v1.2.61]]; (+15 the p205 contact-classification modules [the counterparty-classification wave [the P203 monitors' own input columns become OPERABLE, TDD-first: the contact write surfaces finally EXPOSE the model's classification flag — ContactCreateSerializer accepts is_gst_registered + gst_reg_number (the create/PATCH asymmetry closed) and ContactUpdateSerializer accepts is_gst_registered (the P201/R5-M2 silent-drop class: the monitors read c.is_gst_registered while no write surface declared it); the honest derivation (a non-empty gst_reg_number derives is_gst_registered=True when the flag is ABSENT from the payload — the number IS the registration evidence, the P201 contact_type mapping's own shape; an explicit flag always wins, the cancelled-registration edge stays operator-owned); the update path's country .upper() normalisation (the create path always uppercased — a lowercase PATCH silently de-classified the OVR belonging test c.country = 'SG'); the list row's additive is_gst_registered key; the web surfaces (the edit dialog's Country field + the GST-registered switch, the row's GST badge, the document detail's supply-class badge — the P204 form's read-side twin); NO schema rung — the columns exist since seed, the census HOLDS at 42/141]]; (+12 the p204 regime-evidence modules [the regime-evidence wave [the P203 forward register's snapshot rows, TDD-first: schema rung v1.2.61 ADD COLUMN ONLY x5 on gst.threshold_snapshot (registration_regime + rc_imported_services_value + ovr_b2c_remote_value + ovr_global_turnover_declared + regime_alert_level — the class evidence alongside the domestic reads; the census HOLDS at 42/141) + the record_snapshot regime dispatch (the RC CY imported read / the OVR B2C slice + the declared global; the domestic columns keep their meaning for every org — zero drift) + the two API snapshot bodies' five additive keys + the quote-to-invoice conversion's supply-class carry (a REMOTE_SERVICE quote converts REMOTE_SERVICE — the class-loss rider) + the rls_smoke self-contained verify channel (the daemon-family candidates + the tail-grep resend doctrine — the token_used false-FAIL closed)]]; (+30 the p203 RC/OVR regime modules [the ADR-P202 execution contract, TDD-first: schema rung v1.2.60 ADD COLUMN ONLY x2 — core.organisation.gst_registration_regime (the NONE/DOMESTIC/RC/OVR vocabulary, at most one class per org) + invoicing.document.supply_class (the STANDARD/IMPORTED_SERVICE/IMPORTED_LVG/REMOTE_SERVICE/LVG vocabulary — the two assessables' flags at the document grain; the census HOLDS at 42/141) + the regime monitors (compute_rc_liability — the purchase-side imported-classes read vs the S$1M 12-month threshold [IRAS e-Tax Guide GST: Reverse Charge 10th ed. section 10.1.1, cited-then-coded]; compute_ovr_liability — the sales-side B2C slice vs S$100K [the section 3.2 non-GST-registered SG-customer test] with the global figure ALWAYS operator-declared; compute_registration_liability — the regime-aware turnover-status dispatch) + the two declaration policy keys (rc_imported_services_forecast + ovr_global_turnover_declared — the P182 forecast shape verbatim) + the settings PATCH's step-up rider (the GST-critical subset) + the web registration-class card + the reports banner's regime-aware copy]]; (+33 the p202 standing-register modules [the scope-stamped step-up windows [schema rung v1.2.59 ADD COLUMN ONLY — core.app_user.mfa_step_up_scope, report 7's R5-I2: both factor arms accept the optional registry-validated scope; the gate's coverage rule — a window covers its OWN scope plus every NON-stamped scope, and the two crown jewels (filing/role_grants) demand a window stamped for themselves; a NULL stamp keeps the shared model for the ordinary seams and re-steps-up for the stamped pair — fail-closed, additive, non-breaking; the census HOLDS at 42/141] + the lock-ladder's atomic rung + the REAL TOTP cap [report 4's N-4 + report 7's race residue: the rung pick moves INTO the conditional UPDATE as the shared Case() on the row's own pre-update lock_count — one statement, atomic per-row, in BOTH factor arms; the 10th lock lands DEVICE_LOCK_CAP_WINDOW — the device lock no longer self-clears, the recovery-code path the only self-service exit, the cap copy's promise since P194 made TRUE; the passkey arm KEEPS the 24-hour wait at its cap — no recovery codes exist there, hard-locking would brick the account] + the hint-cookie Domain knob [SESSION_HINT_COOKIE_DOMAIN — docker/README row 20's registered closure option 2; unset keeps the host-only DX posture byte-identical, set = the JS-readable session_hint morsel carries Domain= so the split-host web origin can read the marker and the pre-flight refresh survives a reload; the delete clears under the same domain; the HttpOnly refresh token stays host-only] + the mypy tests TAIL's third slice [scripts/annotate_single_line_returns_p202.py — the single-line-signature class the P199/P200 annotators never owned: 1449 ' -> None' annotations across 232 files, the pin 4314 -> 3451, the count may never grow]]; (+53 the p201 audit-residual modules [the audits' one High closed (the IGDS file-seam gate — _derive_igds_boxes threaded through compute-initial, compute-final AND the ungated file_return seam; a non-IGDS org's FILED receipt no longer leaks the IGDS 18/20 pair; the REVIEWED box19 override meets the typed igds_section_requires_approval refusal, never a 500) + the F5↔FILED-F8 cross-type overlap guard (service + create-side + the v1.2.58 trigger rung — TRIGGER-BODY-ONLY, the census HOLDS at 42/141; F7s stay exempt per the P153 amendment contract, LIVE F8s stay re-derivable per the P196 doctrine) + the web safeRedirect guard (the backslash-blind open-redirect residual closed at all three login sites: new-URL origin-checked, backslash-refused) + the Low-cluster closes (the negative-rate typed refusal, the F8-shaped duplicate-window skip, the unknown-frequency echo-check refusal, the FORWARD monthly anchor per the P158 contract, the unified invalid_totp, the FILED-status amendment copy, the relative pagination links, the package-derived health version + the LEDGERSG_BUILD_SHA build-provenance knob, the as-filed receipt hash, the contact-role gate) + the backend Docker build-provenance batch (the compose build anchor + the Dockerfile ARG/ENV bake + the orchestrator's seamless checkout-SHA default + the health checker's fail-soft provenance parse)]; (+2 the p200 CORS-knob module [the mirror's live-verified residual closed — dev's CORS_ALLOW_ALL_ORIGINS now honors the explicit CORS_ALLOWED_ORIGINS knob: allow-all OFF when set, the DX default when unset]; (+3 the p199 mypy-tests-ratchet module [the two-tree convention UPGRADED to pinned-shrink-only — the tests-tree pin born at 4473 (4647 minus the fixture-typed annotator's first slice, 600 annotations across 65 files) and the count may never grow]; (+1 the docker-family schema-load census row [audit 1's AUD-14 COMPLETED, the register's last action row — the advisory PG-guard note: docker/run_tests.sh's psql schema load gains -v ON_ERROR_STOP=1 (the P179 wave's one missed edge — the docker/ family's own test-runner), the p110 Docker-gate family gains the class-pinning census row (a NEW edge script loading the schema unflagged fails a gate, not a review); the e2e:full 89/89 is the P190/P191 carried caveat's closure proof (the v3 boundary-wait ceremony code proves in the full suite); NO schema rung — the census HOLDS at 41/137/35; the API guide stays 3.99.1]; (+12 the P187 ambient-rounding invariant rows [audit 2's M-06 COMPLETED — the residual 60 production .quantize( sites now carry rounding=ROUND_HALF_UP explicitly; the exact-half tie-break at every read boundary is context-independent, pinned by the AST gate test_quantize_rounding_p187; NO schema rung — the census stays 40/133/35; NO API contract change — the guide stays 3.98.0];  (+12 the P186 filing-reminder outbox rows [audit 2's M-05, the standing register's head — the durable gst.reminder_delivery delivery-evidence row whose UNIQUE triple makes every sweep retry idempotent; schema rung v1.2.51 ADDITIVE-ONLY, the FIRST new table since P139 — the census 39/129/34 → 40/133/35; NO API contract change — the guide stays 3.98.0];  (+12 the P185 ceremony-serialization + reseal-completion rows [audit 2's M-03 + M-02, the standing register's head — every begin path takes the AppUser row FOR UPDATE inside ONE atomic block + the live-challenge partial-unique index (schema rung v1.2.50 INDEX-ONLY) + the NEW mfa_reseal_devices rotation-completion command; NO API contract change — the guide stays 3.98.0];  (+12 the P184 M-01 audit-criticality rows [audit 2's M-01, the standing register's head — the four MFA lifecycle emissions fail-closed critical + atomic: the mutation and its audit row commit together or not at all; the LOGIN/MFA_STEP_UP observability words stay fail-open — the residual-availability minute; NO schema rung, NO API contract change];  (+12 the P183 P&L-sourcing rows: the F5 Box-13's accounting-basis repair [audit 2's H-03 + audit 1's AUD-06, ADR-P183 — the GL journal read on REVENUE-typed accounts as the Box-13 basis, the document-sum disclosed + the variance WARNed, schema rung v1.2.49 ADDITIVE-ONLY];  (+19 the P182 statutory rows: the registration monitor's ADR-P182 redesign [audit 2's H-02, the standing register's head] — the completed calendar year strictly > S$1M + the 30-January window, the capital-asset exclusion, the operator-declared evidenced forecast, the rolling run-rate informational only; schema rung v1.2.48 ADDITIVE-ONLY; carries the P179 suites verbatim; (+12 the P154 suites: the email-verified claim gate [8] + the reviewer≠filer segregation gate [4]; carries the P145 filing-gate triplet + the P145 hardening batch verbatim; the ZERO-SKIP suite)
# (1575 + the PDPA batch's 29 + the pdpa-doc truth gate's 7; the corpus-truth gate pins the docs to scripts/status_manifest.json)
# — the ZERO-SKIP suite holds (P67 closed the last dead skip, the H-08
# vacuous deferral: a test whose whole body was a docstring + pytest.skip
# over a feature shipped in P5/C-2; its real body now runs + the 6-test
# no-vacuous-skips standing gate
# tests/security/test_no_vacuous_skips_p67.py [an AST walk: no test
# function may be a docstring + a sole unconditional pytest.skip call])
# (P71: +13 the no-dead-migrations standing gate
# tests/security/test_no_dead_migrations_p71.py [the SQL-First posture's
# own seam: no LOCAL app may ship a migrations/ directory, no LOCAL
# app-config may register a pre/post-migrate signal handler — the
# migration machinery is retired; the schema is THIS repo's
# database_schema.sql loaded in §4; the P70 report's suggested-next
# class, closed RED-first: the register (common/migrations/ + the
# pre-migrate wiring in common/apps.py) deleted with it]; the
# deletions remove zero tests; at P70 the count was 1257; the same
# sprint closed the pytest advisory PYSEC-2026-1845 in-range on the
# dev-group pin [9.0.2 -> 9.0.3 — the pip-audit walk's first finding,
# proven inert: the suite moved by the gate's own 13 tests only])
# (P70: +10 the no-dead-settings-keys standing gate
# tests/security/test_no_dead_contract_classes_p70_settings.py [a
# reference walk over the config/settings seam: no non-contract settings
# key may be zero-referenced — the 4-key dead register deleted with it
# {the scaffold-era decimal/financial trio + the no-op migrations flag}];
# the deletions remove zero tests; at P69 the count was 1247)
# (P69: +9 the no-dead-contract-classes standing gate
# tests/security/test_no_dead_contract_classes_p69.py [a reference walk
# over the serializer/permission/exception/model/flat-service/middleware
# seams: no contract-layer def may be zero-referenced — the 27-name
# register deleted with it, the P68 gate's flat-service-module hole
# closed]; the deletions remove zero tests [all 27 were never referenced
# by any test]; at P68 the count was 1238)
# (P68: +9 the no-dead-service-methods standing gate
# tests/security/test_no_dead_service_methods_p68.py [a reference walk:
# no service-layer def may be zero-referenced across the whole tree] −
# 7 the TestMoneyClass tests deleted WITH the dead `Money` class [the
# P0/L-06 residue — 8 zero-reference service methods, the class, the
# py-moneyed + next-themes never-imported deps, the never-rendered
# match-suggestions component]; at P67 the count was 1236)
# (+7 on P66: the 4 never-executing rate-limit/contract tests now run
#  [the register 5/hour + login 10/min 429s + the DRF user throttle 5/min,
#  the DRF import-time class-attribute binding fixed via the double
#  monkeypatch, the stale-skipped trial-balance contract] + the 6-test
#  no-dead-skips standing gate; at P66 the count was 1229/1 skipped —
#  that skip was the now-closed H-08 deferral)
# (+11 the P65 SECURITY-DEFINER-writer gates [the §19 definer path, the
#  closed direct-INSERT shapes, the guards] + the version-gate pin move
#  v1.2.3 -> v1.2.4; at P64 the count was 1207 = 1199 + the 7 audit-policy
#  gates + the version-gate split)
# (+7 the P64 audit-policy gates [the §18 scoped INSERT+SELECT policies,
#  the emission contract] + the version-gate split that moved the pin to
#  v1.2.3; the historical counts follow:)
# (+12 the P48 gates: the posting-basis truth — the creation-recognition
# double-post fixed [a payment created WITH partial allocations posts its
# allocated slice's AR/AP leg exactly once] + the FX-basis consistency
# [every posting leg in the base currency] + the unallocate recognition
# [the release path returns the creation-backed slice];
# +16 the P47 gates: the netting + the deposit-based posting)
# (+5 the P45 gates: the documents list's related_document_id filter —
#  the already-credited query the credit-note creation UI consumes;
#  unchanged by P41–P44 on the counts they carried — FE-only sprints,
#  the full suite re-run each)
# (the P40 gates: the original-invoice reference on the document detail
#  serializer + the bounded query seam; the P39 gates: the emailed-PDF
#  credit-note gates; the P38 gates: the credit-note InvoiceNow gates +
#  the Celery web-process wiring; the P37 gates: the credit-note
#  reference truth; the P24-era suite
#  was re-verified 969P on a fresh clone — the role `ledgersg_app` must
#  still carry the schema's dev default password
#  `CHANGE_ME_IN_PRODUCTION` for the RLS tests)
pytest tests/invariants -q    # 34 passed (conformance, capacity, balances,
                              # filed-return immutability, GST lock, RLS)
pytest tests/security -q      # 83 passed, 3 skipped (RLS, tokens, cookies,
                              # posture gates incl. the service-key gate)
```

<!-- P104 note: the §7 expected pytest totals sit in the corpus manifest
(scripts/status_manifest.json) — the closing gate of every sprint updates
it; the full-suite expected count is backend 1673+ (the P104 batch), see
§12's expected-output block. -->

(The `DB_NAME` export overrides `apps/backend/.env` — which points at the
dev database — so the runner targets the pre-initialised `test_ledgersg_dev`
instead of prompting to destroy `ledgersg_dev`. And note: `manage.py test` is
NOT this repo's runner — the custom SchemaTestRunner it would use targets
`DB_NAME` too; always drive the suite with pytest as above.)

**P62/BE-C1 — the export is now belt-and-braces, and a bare `pytest` is
safe.** Pre-P62, three seams cooperated to make an unflagged `pytest` destroy
the dev database on any host with `apps/backend/.env` present: (1) the
testing settings read `DB_NAME` through decouple, whose `AutoConfig` walk
stops at the dev `.env` (`DB_NAME=ledgersg_dev`), retargeting `TEST.NAME` at
the DEV database; (2) pytest-django's default (no `--reuse-db`) drops and
recreates `TEST.NAME` empty; (3) without `--no-migrations` it migrates the
empty shell (`django_migrations` + `django_content_type` into `core`, nothing
else — unmanaged models recreate nothing). Proven by execution twice on
2026-11-30 (`7 failed, 189 passed, 1022 errors`; `ledgersg_dev` at 2 tables;
every auth endpoint 500ing). The P62 fix closes all three at the root:
`config/settings/testing.py` reads `DB_NAME` from the **environment only**
(the `.env` walk cannot retarget the suite; the CI env-var contract is
honored identically — `DB_NAME: test_ledgersg_dev` in ci.yml), and
`pytest.ini`'s `addopts` carries `--reuse-db --no-migrations` (a bare
`pytest` is byte-equivalent to `make test`). The export above stays: it is
harmless, explicit, and matches CI's shape. After a schema change, force the
fresh-DB path explicitly with `pytest --create-db` (then re-check §4's
counts — the SQL-First contract). The standing probe:
`apps/backend/.venv/bin/python scripts/p62-probe-test-db-contract.py` (4/4
scenarios: the leak, the env-var override, the addopts guard, the
documented-flags controls).

## 8. Run the backend

Development:

```bash
python manage.py runserver 127.0.0.1:8000
curl http://127.0.0.1:8000/api/v1/health/
# {"status": "healthy", "database": "connected", "version": "1.0.0"}
```

Production serves with Gunicorn (the `production` settings module). Three
requirements: the **`LOG_DIR` directory must exist and be writable by
the service user** before the boot (the file handler logs there — see
`apps/backend/.env.example`), `SECRET_KEY` must be real (§12), and
**static files must be collected before the first boot** — production
uses WhiteNoise's `CompressedManifestStaticFilesStorage` (P17/BE-L4),
which requires the `staticfiles/` manifest; without `collectstatic`
every static URL 404s and HTML surfaces that reference `{% static %}`
(the browsable API, `/admin/` under `ENABLE_ADMIN`) raise
"Missing staticfiles manifest entry":

```bash
sudo mkdir -p /var/log/ledgersg && sudo chown $SERVICE_USER /var/log/ledgersg
# or set LOG_DIR in .env to a directory you own
# Collect static files (idempotent; safe to re-run after upgrades):
DJANGO_SETTINGS_MODULE=config.settings.production \
python manage.py collectstatic --noinput
DJANGO_SETTINGS_MODULE=config.settings.production \
gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 3
```

## 9. Frontend install and run

```bash
cd apps/web
npm install
npx playwright install chromium   # once per environment (e2e suites)
# (on a bare Debian/Ubuntu host: npx playwright install --with-deps chromium
#  installs the system libraries headless chromium needs)
```

Development server (hot reload; expects the backend on :8000):

```bash
npm run dev          # http://localhost:3000
```


**P135/M-05 — the canonical dev host pair (the origin-mismatch rule).**
Open the dev app at `http://localhost:3000` and let it call the API at
`http://localhost:8000` (the `NEXT_PUBLIC_API_URL` default). The pair
MUST share the hostname FORM: `127.0.0.1` and `localhost` are
DIFFERENT sites to a browser (the port is irrelevant to SameSite), so
opening the app at `http://127.0.0.1:3000` against a
`http://localhost:8000` API makes every API call cross-site — the
SameSite=Lax refresh cookie is dropped on XHR, the SPA survives on
its in-memory token alone, and a cold reload looks like a session
expiry (the P127 quirk). The `OriginMismatchWarning` guard (P135)
renders the canonical-host guidance banner on the Shell when the page
hostname differs from an `http://` API base's hostname — production
https shapes never fire it (web and API legitimately live on
different hosts there). (The e2e suite's `E2E_API_URL=http://127.0.0.1:8000` override in
`apps/web/.env.example` is unaffected: those are node-side
backend-direct calls, no browser cookie involved.)

Production server build (standalone — the ONLY supported build since
P10/M-12; the static-export mode was retired because API-driven detail
routes cannot prerender):

```bash
npm run build:server         # NEXT_OUTPUT_MODE=standalone + static copy
npm run start                # node .next/standalone/server.js
```

**P16/FE-C1 — the production-CSP smoke (run after every production build).**
The production CSP is per-request nonce-based (`src/proxy.ts` +
`src/lib/csp.ts`); the dev-mode test suite cannot cover the production
branch (dev CSP allows `unsafe-inline`). The smoke builds nothing itself —
it boots the standalone output on a scratch port and asserts the served
nonce, hydration and zero CSP violations:

```bash
# from the repo root, after `npm run build:server` in apps/web:
node scripts/prod-csp-smoke.js   # 5/5 checks (nonce, no unsafe-inline,
                                 # hydration, zero violations, shell renders)
```

Frontend gates (run before every push):

```bash
npm run typecheck           # 0 errors
npm test                    # 1565 vitest tests (195 files, on vitest 4.1.12;
                            #  post-2026-12-30 P335: +13 — the F7 dialog's viewport pin 1 + the drawer's inert/dvh rows 2 + the reports step-up lanes 6 [the amend cycle, the org-switch reset, the matching close, the second-403 note, the later-arm payload spared ×2] + the login focus/webauthn_locked rows 2 + the lane card's <dl> rows 2; the P334 family was +11 in 3 new files (186 files);
                            #  post-2026-12-28 P322: the review-figures bound-mirroring closure — +6 the P322 family [the malformed-decimal per-box gate, the emptied-field gate, the non-finite mirror, the >500-char reason cap, the maxlength attribute row, the unchanged-source control]; post-P321: the review-figures UI closure — +6 the P321 family [the ReviewFiguresDialog's pre-fill/gates/delta-payload/cancel + the review hook's two lanes]; post-P320 was +0 rows (the live walks); post-P319 was +17 the F7/F8 dialog + hook
                            #  families (the UI-flow closure: the Request F7
                            #  dialog, the deadline extension, the retained-assets
                            #  schedule, the declare-final declarations + the
                            #  accessible-name re-pins)
                            #  post-2026-12-20 P273: +10 the coverage-dialog + reports-page
                            #  post-2026-12-20 P273: +10 the coverage-dialog + reports-page
                            #  module's P273 rows [the full declaration
                            #  vocabulary — the exclusion/OUTWARD evidence/
                            #  document-type/period-bounds/GST-zero/filed-gate/
                            #  counterparty-fallback arms]; post-2026-12-04
                            #  P89: +14 the email-invitation
                            #  hooks/card/register-claim batches; post-P90:
                            #  the e2e row-scoping hardening keeps the count)
npm run test:coverage       # green at the honest measured-floor ratchet
npm run build:server        # the only build mode
npm run test:e2e            # green without a backend (gated specs skip)
```

The full live gate (`npm run test:e2e:full`) additionally needs the dev DB
bootstrapped with a demo user, organisation, contact and posted accounting
activity (the banking + P11 specs' dependency). P99/L-04: the script now
runs through the runner `apps/web/scripts/e2e-full-runner.mjs`, which MINTS
the per-run credentials — a random `e2e-<stamp>-<rand>@ledgersg.sg`
email, a random password, and a unique org UEN — bootstraps the §9
substrate under them (a fresh user + org + full data per run), runs the
suite serially, and BLACKLISTS the run's refresh token at teardown
(`POST /api/v1/auth/logout/`); the credential pair is never written
anywhere. The specs read the pair through the `e2e/creds.ts` seam — a
missing pair is a visible error, never a silent demo fallback (the
committed demo pair was retired in P99; export `E2E_DEMO_EMAIL` /
`E2E_DEMO_PASSWORD` ONLY when debugging a single spec against a known
account — the pre-P99 defaults `demo@ledgersg.sg` / `demo1234pass` were
already at the 12-char register floor; the pre-P19 8-char fallback could
never actually log in, X-P19-L2).
P143 adds the runner's FORCED-RESET legs (the P141-registered
dedicated-pair + corpus-minted shape): the runner additionally mints a
DEDICATED second pair (`e2e-fr-…@ledgersg.sg`) whose email is the
breach corpus's single sha256 line (`/tmp/ledgersg-e2e-breach-corpus.txt`),
restarts the daemonized backend with `BREACH_EMAIL_CORPUS_FILE` pointed
at it (the env overrides the `.env`'s empty knob — decouple reads
`os.environ` first), registers the pair, and RESTORES the plain
corpus-off backend at teardown (removing the minted corpus file). The
`e2e/forced-reset.spec.ts` journey runs ONLY when the legs armed —
on a host whose backend was not started the daemonized-runserver way
the legs fail soft and the spec skips visibly (the green-by-default
`E2E_API_URL` philosophy). The main pair, the demo pair, and every
throwaway stay OUTSIDE the corpus — their logins are unaffected.
Bootstrap through the public API (idempotent — reuse what exists), then run
the suite serially:

```bash
# The runner does all of it (mint -> bootstrap -> suite -> teardown):
cd apps/web && npm run test:e2e:full

# Manual single-spec debugging against the §9 demo user:
export E2E_API_URL=http://127.0.0.1:8000 E2E_DEMO_EMAIL=demo@ledgersg.sg \
       E2E_DEMO_PASSWORD=demo1234pass

# P20/X-H1: the ONE command bootstrap — scripts/bootstrap_demo_substrate_
# session40.sh performs §9 steps 1-5 below idempotently against the live
# stack (register/login, org, contact + profile PATCH, the invoice +
# linked credit note + approvals, the pagination fodder top-up, the F5
# compute). Run it once on a fresh database:
bash scripts/bootstrap_demo_substrate_session40.sh http://127.0.0.1:8000

# P55/E2E-P55-M1 — THE SINGLE COMMAND: from the repo root, after any
# drift (the e2e fodder, the probes' mints) or before any capture run:
#   make substrate-reset        # the GC -> the compactor -> the
#                               # VERIFICATION (exit 1 on any mismatch)
#   make substrate-reset-full   # the same, with the idempotent §9
#                               # bootstrap prepended (the fresh-DB
#                               # recovery path; a no-op reuse on a
#                               # healthy book)
# The standing gate scripts/p55-probe-substrate-reset.js pins the
# cycle (the deterministic drift via the p47 probe -> one command ->
# the canonical + zero; the full-path idempotence; the p53 probe's
# compacted-substrate journeys; the final reset). The two sibling
# tools (below) remain individually invocable.
#
# P74/E2E-P74-M2 — the reset's canonical world now includes the CASH
# side: the compactor collects the demo org's imported bank
# transactions (the statement-import e2e spec mints a row per run;
# pre-P74 they survived every reset while the gate printed RESET OK),
# the verification asserts bank transactions = 0, and the RESET OK
# line names it.
#
# P75/TOOLING-P75-M1+M2 — the scratch-substrate COMPLETENESS pass:
# (1) the canonical world now carries exactly ONE bank account — the
#     bootstrap's step 3b mints (create-or-reuse) the canonical "Demo
#     Operating" on the 1100 GL, the p47/p48 probes' bank-account
#     dependency is documented canonical state (pre-P75 it was
#     satisfied only by un-reset e2e mints), and the compactor
#     collects every NON-canonical account in the demo org;
# (2) the rls_smoke (§12.3) now mints under the probe convention
#     domain @ledgersg.example.sg, so its whole scratch universe is
#     GC-collectable (the pre-P75 @example.com mints accumulated
#     forever — verified live: an "RLS Smoke Org" survived every
#     reset); the GC also collects the accumulated pre-P75 universes
#     (the rls_smoke_-prefix criterion) and its delete order is now
#     explicit: payments -> bank accounts -> org cascade (the
#     RESTRICT/PROTECT web, hit live);
# (3) the RESET OK line names the full canonical world:
#   RESET OK — canonical 12 documents · 0 payments · 0 bank
#   transactions · 1 bank account(s) · probe set 0 users / 0 orgs ·
#   aged 1417.00
#
# P80/TOOLING-P80-M1 — the canonical-marker BACKFILL (the RESET-OK
#   line made deterministic on every host state): pre-P80 the reset
#   gate asserted the canonical contact set ONE-SIDEDLY (strays
#   rejected, missing markers ignored) — and since the three e2e
#   marker contacts ("E2E Picked Customer" [p10], "E2E-P41-CONVERTED"
#   [quotes], "E2E-P45-ORIGINAL" [credit notes]) are minted by the
#   e2e specs' own beforeAll, a host that never ran e2e (the §4→§7
#   sequence + bootstrap, NO e2e — a legitimate state) printed
#   RESET OK with "3 contact(s)" against the documented contract line
#   (4) — executed RED on the P80 session's own rebuilt host. The fix
#   is the markers' own doctrine: the reset gate find-or-creates the
#   missing marker rows BEFORE counting (name + contact_type=CUSTOMER
#   + is_customer — the API layer's own shape; the DB's
#   contact_contact_type_check forbids blank even though the model's
#   CharField does not), so the RESET OK line is byte-identical on
#   every host state and the specs' beforeAll REUSES the rows
#   (e2e:full 53/53 re-proven post-fix). The stray-contact, profile
#   and every other assertion is unchanged; the compactor's canonical
#   set already tolerates both states.
#
# P79/SEC — the dead-test-runner deletion (no §9 behavior change; the
#   note lives here because the §7 "manage.py test is NOT this repo's
#   runner" line is its contract): common/test_runner.py's
#   SchemaTestRunner + the TEST_RUNNER key in config/settings/testing.py
#   are DELETED. The runner had zero live consumers (pytest never
#   instantiates it — conftest's django_db_setup is `pass`) and was
#   broken by construction: it loaded the schema, then super() tried
#   to re-create the same test DB (the DuplicateDatabase destroy
#   prompt — EOFError under CI; a "yes" DROPPED the pre-initialised
#   DB empty after the load). The standing gate
#   tests/security/test_no_dead_test_runner_p79.py pins the closure
#   (no runner subclass under the backend tree, no TEST_RUNNER
#   assignment in any settings module). The §7 path is unchanged:
#   pytest with the §7 export block is the single runner.
#
# P78/TOOLING-P78-M1 — the audit-orphan pass:
# (1) the AUDIT TRAIL is written by DB TRIGGERS (audit.log_change()
#     on 8 org-scoped tables), not the ORM — and the GC's Django
#     collector plans its audit-row cascade from the rows that exist
#     BEFORE the deletes run, while the triggers write NEW rows (the
#     DELETE-action records of the collected rows themselves) DURING
#     the delete transaction, after the plan is fixed. Those fresh
#     rows escaped EVERY collection (the table carries no FK to
#     organisation by design — the append-only trail's independence)
#     and accumulated forever: measured on a worked host, 4000 rows
#     (72% of the table) referenced dead orgs, and the pre-P78 GC
#     was a net PRODUCER of orphans on every run. The GC now sweeps
#     every dead-org event_log row AFTER its deletes (both its own
#     escapees and the accumulated pre-P78 pile) and prints the
#     swept count; the demo org's own rows never match (its org
#     lives) — the canonical history is untouched;
# (2) the reset gate ASSERTS zero audit orphans (a VERIFY FAIL names
#     the count) and the RESET OK line gained the segment:
#   RESET OK — canonical 12 documents · 0 payments · 0 bank
#   transactions · 1 bank account(s) · 4 contact(s) · probe set 0
#   users / 0 orgs · audit orphan(s) 0 · aged 1417.00
#   (the p55 probe's regex parses this AND every historical shape);
# (3) the new --gate-only flag runs ONLY the verification block
#     (skipping the GC/compactor subprocesses) — the FAIL-path proof
#     tool: plant a drift, run it, see the gate refuse (no state is
#     mutated). A gate that can never fail is no gate.
#
# P77/TOOLING-P77-M1 — the canonical-profile pass:
# (1) the CANONICAL CONTACT PROFILE is now part of the reset's
#     contract: the bootstrap's documented "truthful profile" mint
#     (uen 519234567K · gst_reg_number M9123456X · peppol_id
#     0195:519234567K · email billing@demotrading.example.sg · blank
#     phone/address/postal) is RESTORED by the compactor on every
#     reset and ASSERTED by the gate. The p11 e2e helper
#     unconditionally PATCHes its own round-trip vector over the same
#     row on every run (the edit-dialog prefill surface under test —
#     the spec's PATCH stays BY DESIGN); pre-P77 the reset left p11's
#     values standing while the gate asserted the contact NAME SET
#     only — RESET OK printed while the row carried uen T08LL1234A
#     (verified live — false in fact on the profile surface);
# (2) the reset heals what it can and the gate catches what it can't:
#     a drifted profile is restored BEFORE the assertion runs, so
#     RESET OK implies the canonical profile (psql-verified through
#     the p11-mutate → reset-restore round trip).
#
# P76/TOOLING-P76-M1+M2 — the e2e mint-convention pass:
# (1) the p10 e2e spec's self-serve register mint now carries the
#     PROBE CONVENTION DOMAIN (e2e-p10-<stamp>@ledgersg.example.sg),
#     so every e2e:full run's scratch universe (user + org + COA +
#     sequences, ~125 rows) is GC-collectable by construction (the
#     register endpoint has no domain restriction — the journey is
#     unchanged). Pre-P76 it minted @ledgersg.sg (the DEMO user's
#     domain, invisible to the GC) and FOUR accumulated orgs stood
#     through every RESET OK while the line printed "probe set 0/0"
#     (verified live); the GC also gained the e2e-p10--prefix +
#     @ledgersg.sg pair as its THIRD criterion for those accumulated
#     universes (never the bare domain — a real user may hold it);
# (2) the canonical CONTACT world: the demo org carries exactly the
#     bootstrap's "Demo Trading Pte Ltd" + the e2e journeys' three
#     marker contacts (find-or-create, idempotent); the compactor
#     collects every other "E2E"-prefixed contact no document or
#     payment references (RESTRICT-aware), and the gate asserts the
#     set (pre-P76 a stray "E2E-STRAY" contact survived every RESET OK
#     uncounted — verified live);
# (3) the RESET OK line names the contact world too:
#   RESET OK — canonical 12 documents · 0 payments · 0 bank
#   transactions · 1 bank account(s) · 4 contact(s) · probe set
#   0 users / 0 orgs · aged 1417.00
#
# P54/E2E-P54-M1 — the probe-org GC: the standing-gate probes (p50/p51/
# p52) mint per-run scratch users+orgs (self-signed
# @ledgersg.example.sg); they accumulate — collect them with
# `apps/backend/.venv/bin/python scripts/gc_probe_orgs.py [--dry-run|
# --report]` (the signature-based, transaction-wrapped, idempotent
# reset; the standing gate scripts/p54-probe-probe-org-gc.js pins the
# mint → prove → collect cycle). The two substrate tools are siblings:
# the compactor resets the demo org's canonical story, the GC collects
# the probes' scratch state.
#
# P53/E2E-P53-M1 — the substrate-compaction contract: this script's §9
# bootstrap mints the CANONICAL story (INV-00001 + CN-00001, the "Demo
# substrate" descriptions) and the e2e journeys mint their fodder per run
# (self-signed with e2e-prefixed line descriptions). When the demo book's
# story needs resetting — before a demo, after a CI cycle — run the
# compactor: `apps/backend/.venv/bin/python
# scripts/compact_demo_substrate.py [--dry-run]` (the signature-based,
# FK-safe, idempotent reset; the canonical contract it restores: 12
# documents, 1417.00 netted outstanding, 0 payments; the standing gate
# scripts/p53-probe-substrate-compaction.js pins it). The suite is the
# load, the compactor is the reset.
#
# P52/E2E-P52-M1 — the full-set contract: this script's own pick queries
# are UNBOUNDED (the additive full-set mode — no `limit` param returns the
# COMPLETE filtered set). The P50-era `limit=100` bounds made the credited
# map a guard over a SUBSET of the state: beyond the bound the map missed
# the oldest credit notes, the pick overrated the headroom, and the CN
# creation 400ed (executed at the exact border: a 101-CN org's invoice
# passed the map's predicate at 218.00 of fake headroom → the 400 → exit
# 1 — the recovery contract broken on that state; the drift direction is
# the same class — a QUALIFYING invoice beyond the bound is missed and the
# fresh-invoice fallback mints per run). The p11 e2e helper's CN query and
# the p47/p48 probes' reads went unbounded in the same sprint (pinned by
# scripts/p52-probe-full-set-contract.js).
#
# P51/E2E-P51-M1+M2+M3 — the e2e helper speaks the same contracts: the
# p11 ensureDemoActivity pick is cap-aware in BOTH dimensions (amount_paid
# AND the non-VOID credited total — DRAFT credit notes count against the
# P14/H-4 cap) and its F5 return-creation id reads the LIST envelope's
# results[0] (the pre-P51 data[0] read THREW TypeError on any
# fresh-database run, masked since P21 only because this bootstrap
# pre-creates the return). The banking settle test's row picker is pinned
# to its own invoice and the quotes journey self-stocks its marker
# substrate — the suite is run-stable: two consecutive test:e2e:full runs
# on the same substrate stay 48/48 (proven by the standing gate
# scripts/p51-probe-e2e-helper-contracts.js + the two-run GREEN gate).
#
# P50/TOOLING-P50-M1..M6 — the bootstrap is now RECOVERY-COMPLETE: its
# guards speak the substrate contract on every re-run state (the step-4b
# guard counts APPROVED credit notes; the step-4a pick is cap-aware; the
# CN's contact derives from the picked invoice), every contract-bearing
# call fails LOUD (the invoice approve, the contact-profile PATCH — whose
# Peppol ID payload was never valid pre-P50, so the step-3 truthful
# profile never landed on any fresh host — the fodder create/approve, and
# the F5 compute, whose id extraction read the wrong envelope pre-P50 so
# the compute never ran). The recovery paths are pinned by the standing
# gate: node scripts/p50-probe-substrate-contract.js (3 scratch-org
# scenarios against the real script — all green).
#
# P49/TOOLING-P49-M1 — ASSERT the substrate after the bootstrap (the
# one-liner this checklist gained the hard way: the pre-P49 script's
# documents queries spoke `?document_type=`, a param the API does not
# read — the CN-count guard counted ALL documents, the CN-creation
# block was skipped entirely, and a fresh host's substrate silently
# shipped WITHOUT its APPROVED credit note, breaking the p11 e2e trio
# 45/48 on every cold start while accumulated databases stayed green.
# The script now speaks `?type=` and FAILS LOUD on a rejected CN
# creation — assert the state anyway; a success echo is not a success
# proof):
curl -s -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:8000/api/v1/$ORG_ID/invoicing/documents/?type=SALES_CREDIT_NOTE&status=APPROVED" \
  | python3 -c "import sys,json; r=json.load(sys.stdin)['results']; print('substrate CN:', r[0]['document_number'], r[0]['status']) if r else (_ for _ in ()).throw(SystemExit('FAIL: no APPROVED credit note — the substrate contract broke'))"

# The equivalent manual steps (what the script does):
# 1) register/login the demo user:  POST /api/v1/auth/register/
#    {"full_name":"Demo User","email":"demo@ledgersg.sg","password":"demo1234pass"}
#    (201 with tokens; 200 login if the user already exists)
# 2) create the demo org with the token:  POST /api/v1/organisations/
#    {"name":"Ledger Demo Pte Ltd","uen":"202612345D","entity_type":"PRIVATE_LIMITED",
#     "gst_registered":true,"gst_reg_number":"M9034567K","gst_reg_date":"2026-01-01",
#     "fy_start_month":1,"base_currency":"SGD"}   (seeds CoA + fiscal year + tax codes)
# 3) create a contact (the P11 contacts specs' prefill substrate):
#    POST /api/v1/{org}/invoicing/contacts/  {"name":"Demo Trading Pte Ltd", ...}
#    then PATCH the detail with a truthful profile
#    (uen, gst_reg_number, peppol_id — the edit dialog prefills from DETAIL)
# 4) post one invoice and one credit note (the C-1/F5 truth substrate):
#    POST /api/v1/{org}/invoicing/documents/  with  document_type SALES_INVOICE
#    and SALES_CREDIT_NOTE (a credit note additionally carries
#    "related_document_id": <the invoice's id> — the P11 linkage contract;
#    issue_date inside an open fiscal period; lines reference a REVENUE
#    account id AND the SR tax code id — P25/E2E-M1: the line serializer
#    has REQUIRED tax_code_id since P14/M-4; the pre-P25 script omitted
#    it, the POSTs failed silently and the substrate's own invoice never
#    landed on a fresh host), then
#    POST …/documents/{id}/approve/  for each (posts the journal entries —
#    the credit note's are direction-reversed, P11/C-1)
# 4c) the pagination fodder top-up (P25/E2E-M1): the script counts the
#    org's ledger lines (journal-entries/ledger/?limit=1 → count) and its
#    APPROVED invoices, and while lines < 36 or approved < 4 (max 12
#    iterations) creates + approves a small 50.00 SR fodder invoice —
#    guaranteeing the P24 pagination spec's documented "36+ lines" claim
#    and a durable voidable-document stock for the P7 void spec. The
#    loop re-queries the count each iteration and is idempotent (a
#    re-run at target creates nothing).
# 5) compute an F5 return:  POST /api/v1/{org}/gst/returns/
#    {"filing_frequency":"MONTHLY","start_date":"<month>-01","periods":1}
#    then POST /api/v1/{org}/gst/returns/{id}/?force=true
npm run test:e2e:full       # 96 specs: 22 always + 74 backend-gated
                           # (92/92 live-green on the FIRST run of a
                           # fresh DB — re-proven P26: the new invoices
                           # pagination spec stocks its own fodder
                           # through the public API; re-proven P335: the
                           # mobile-nav project grew by 3 — the 568×320
                           # landscape row, the reverse-wrap row, the
                           # inert-backdrop row; re-proven P49: the
                           # fixed bootstrap actually lands the APPROVED
                           # credit note on a cold start — the wiped →
                           # schema → bootstrap → first-run walk; the
                           # count re-aimed P234 — the p234 corpus-pins
                           # gate now pins this row to the manifest)
```

(P20/X-H1, the truth correction: the old parenthetical claimed "the p11
spec's `ensureDemoActivity` performs steps 3–5 idempotently itself — a
fresh DB self-bootstraps on the first run". That was FALSE —
`ensureDemoActivity` REQUIRES a contact (it PATCHes one, never creates
it), and the banking spec (alphabetically second) consumes
`contacts.results[0]` before any contact-creating spec runs — a fresh DB
was deterministically red on run 1, green on run 2. The P20 fix makes the
banking helper self-sufficient AND ships this script; the suite is now
green on the FIRST run of a fresh database.)

## 10. (Optional) Celery worker — async tasks

PDF generation, invoice email delivery and InvoiceNow transmission run as
Celery tasks. Development can run them inline (`CELERY_ALWAYS_EAGER=true`
is the dev default); otherwise start a worker:

```bash
cd apps/backend && source .venv/bin/activate
celery -A config worker -l info
```

(P38 note: `config/__init__.py` imports the Celery app — the canonical
Celery+Django wiring — so EVERY Django process (runserver, gunicorn, wsgi)
loads the configured app and `@shared_task` binds to it: the broker from
`REDIS_URL` and the eager flag from the settings. Pre-P38 the web process
silently used Celery's default app (amqp broker, eager off) and the first
real task dispatch from a request 500'd — if you ever remove that import,
the wiring spec `tests/peppol/test_celery_app_wiring_p38.py` fails first.)

## 11. End-to-end verification checklist

> **P83 note — the same checklist now runs in CI on every push:** the
> new `e2e-live` lane in `.github/workflows/ci.yml` reproduces this
> section's stack shape (services, schema, migrate, health wait,
> substrate) and runs the full 53-spec live e2e suite
> (`E2E_API_URL=http://127.0.0.1:8000 npx playwright test
> --workers=1`, from `apps/web`). The local walk below remains the
> operator's own verification of a fresh-host deployment.

```bash
# 1. Backend health
curl http://127.0.0.1:8000/api/v1/health/
# {"status": "healthy", "database": "connected", ...}

# 2. Frontend up
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:3000/login/  # 200 (the canonical URL —
# next.config.ts sets trailingSlash: true, so /login 308-redirects to /login/;
# curl without -L would print 308)

# 3. Login sets BOTH cookies (P4 flow) — refresh works via the cookie alone
curl -s -c /tmp/cj.txt -X POST http://127.0.0.1:8000/api/v1/auth/login/ \
  -H 'Content-Type: application/json' \
  -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}' -o /dev/null -w '%{http_code}\n'
# 200 — /tmp/cj.txt contains refresh_token (HttpOnly) + session_hint
curl -s -b /tmp/cj.txt -X POST http://127.0.0.1:8000/api/v1/auth/refresh/ \
  -H 'Content-Type: application/json' -d '{}' -o /dev/null -w '%{http_code}\n'
# 200 — the cookie alone refreshes (rotation re-sets it)

# 3b. Bearer token + the default org id for the API spot checks below
#     (JWT-only endpoints — the cookie jar is for the refresh flow only):
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/v1/auth/login/ \
  -H 'Content-Type: application/json' \
  -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['tokens']['access'])")
export ORG_ID=$(curl -s -H "Authorization: Bearer $TOKEN" \
  http://127.0.0.1:8000/api/v1/auth/organisations/ \
  | python3 -c "import sys,json; print(json.load(sys.stdin)['results'][0]['org']['id'])")
echo "org: $ORG_ID"

# 4. Browser: log in at http://localhost:3000, press F5 — you must stay on
#    /dashboard (the reload-persistence acceptance test, e2e/session.spec.ts)

# 5. P7 API-truth spot checks
#    - fiscal periods route (was 404 pre-P7):
curl -s -o /dev/null -w '%{http_code}\n' -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:8000/api/v1/$ORG_ID/fiscal-periods/"   # 200 (with auth)
#    - malformed query params are 400s, not 500s:
curl -s -o /dev/null -w '%{http_code}\n' -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:8000/api/v1/$ORG_ID/journal-entries/entries/?date_from=garbage"  # 400

# 6. P8 reporting-truth spot checks
#    - financial reports (the route is single-prefixed /reports/financial/):
curl -s -o /dev/null -w '%{http_code}\n' -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:8000/api/v1/$ORG_ID/reports/financial/?report_type=trial_balance&as_at_date=2026-12-31"  # 200
#    - aged receivables buckets:
curl -s -o /dev/null -w '%{http_code}\n' -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:8000/api/v1/$ORG_ID/reports/aged/?type=receivables"   # 200
#    - quotes list via the type filter key the backend reads:
curl -s -o /dev/null -w '%{http_code}\n' -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:8000/api/v1/$ORG_ID/invoicing/documents/?type=SALES_QUOTE"  # 200

# 7. Browser (P8): open /reports — the tabs (Trial Balance / P&L / Balance
#    Sheet / GST F5 / Aged AR-AP) render real statements (rows or an
#    explicit empty state); open /quotes — the list, New Quote form and
#    the quote detail (QUOTATION framing + Convert) are live.

# 8. P9 onboarding + banking spot checks
#    - the seeded bank accounts are filterable (children of the 1000 header):
curl -s -o /dev/null -w '%{http_code}\n' -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:8000/api/v1/$ORG_ID/accounts/?is_bank=true"        # 200 (results non-empty)
#    - the aged report honours its as-at date (docs issued after it are excluded)
#    - InvoiceNow refuses non-invoice types (a converted quote is APPROVED
#      but must not transmit as a UBL Invoice):
#      POST /invoicing/documents/{quote_id}/send-invoicenow/ -> 400 naming the type
#    - the bank-account create accepts null PayNow (the no-PayNow wire value):
#      POST /banking/bank-accounts/ with "paynow_type": null -> 201
#    - Browser (P9): /settings/organisations/new renders the create form
#      (the onboarding dead-end closer); /banking — the Add Account dialog
#      opens with bank-type GL options; Receive Payment picks contacts
#      through the searchable picker and lists the contact's open invoices
#      for allocation; the dashboard shows only real figures.

# 9. P10 self-serve + compliance spot checks
#    - duplicate organisation UEN is a clean 400 (was an IntegrityError 500):
#      POST /api/v1/organisations/ with an existing UEN -> 400 {"uen": [...]}
#    - a rate-limited request returns the 429 contract (not a raw 403):
#      burst past a limit -> 429 {"error":{"code":"rate_limit_exceeded",
#      "details":{"retry_after":60}}} with a Retry-After header
#      (P66: these live checks are now also pinned by EXECUTING tests —
#      tests/security/test_rate_limiting.py::TestAuthRateLimiting proves
#      the register 5/hour and login 10/min 429s against the cache
#      backend, running wherever Redis is live, CI's redis:7 included)
#    - the fiscal-period open endpoint (P10/M-8):
#      POST /api/v1/$ORG_ID/fiscal-periods/{period_id}/open/ -> 200 (manager)
#    - the GST F5 review route (P10/H-3):
#      POST /api/v1/$ORG_ID/gst/returns/{return_id}/review/ -> 200 (manager)
#    - Browser (P10): /register — a fresh visitor can self-serve (register →
#      org creation → dashboard; the anonymous 401 never bounces them);
#      /contacts — search, edit, deactivate; /invoices/new — the Customer
#      picker defaults to existing contacts (no contact row created);
#      /reports GST F5 tab — create periods, compute, review, file, amend +
#      the next-filing deadline banner; /settings — change password + the
#      InvoiceNow card + fiscal open/close; /banking Accounts — per-row Edit
#      + deactivate; Payments — per-payment allocation rows with a toggle.

# 10. P11 accounting-truth spot checks
#    - a credit note posts REVERSED journal lines (P11/C-1): after approving
#      one SALES_INVOICE and one SALES_CREDIT_NOTE, the ledger shows the
#      invoice's AR-debit/revenue-credit/gst-credit and the credit note's
#      AR-CREDIT/revenue-debit/gst-debit — mirror images:
#      GET /api/v1/$ORG_ID/journal-entries/entries/  (or /ledger in the UI)
#    - the F5 boxes net credit notes (P11/H-3): with a 2500.00 SR-9% invoice
#      and a 750.00 SR-9% credit note in the period, Box 1 = 1750.00 and
#      Box 6 output tax = 157.50 — the credit note NETS, never adds.
#    - the F5 boxes panel renders REAL values (P11/H-2): /reports → GST F5
#      tab → View boxes — monetary values, never the pre-P11 "—" row
#    - the dashboard GST payable is REAL (P11/H-4): equals the F5 net GST
#      (e.g. "SGD 315.00"), never the pre-P11 hardcoded 0.00; single
#      currency prefixes (no "S$ SGD …" doubling)
#    - the contacts edit round-trip tells the truth (P11/H-1 + M-4):
#      /contacts → Edit — the dialog PREFILLS uen / GST Registration No /
#      Peppol ID from the detail endpoint, and a save PERSISTS them (a
#      saved dialog never silently wipes those fields)
#    - garbage path UUIDs 404 at the routing layer (P11/M-6):
#      GET /api/v1/$ORG_ID/invoicing/documents/not-a-uuid/ -> 404 (not 500)
#    - the org settings PATCH accepts choice fields and 400s garbage
#      (P11/M-5): PATCH base_currency="garbage" -> 400; timezone="Asia/Singapore" -> 200
#    - garbage env combinations boot cleanly (P11/H-5):
#      DEBUG=true + DEBUG_TOOLBAR=false starts and serves (no ImportError)

# 11. P44 URL-surface guard spot check
#    - the banking receive-payment deep link only prefills allocations the
#      visible open-documents list carries: an invoice detail's Record
#      Payment CTA deep link opens /banking prefilled with the invoice's
#      row visibly carrying the amount; a CRAFTED deep link (or a stale
#      bookmark) carrying any other document id — a quote, a credit note,
#      a settled invoice, another contact's invoice — opens the form with
#      the contact picked but NO invisible allocation riding the submit
#      (the pre-P44 chain flipped an APPROVED quote PAID through an
#      allocation the user never saw; the AllocationSection guard prunes
#      what the visible list does not carry when the list's data arrives).
```

The full e2e run performs ~30 logins/refreshes. The dev settings budgets
(`LOGIN_RATELIMIT_IP` 60/min, `LOGIN_RATELIMIT_USER` 120/min,
`REFRESH_RATELIMIT_IP` 240/min — the P10 pass raised the per-user login
budget after the suite's tail tripped the base 30/min; P11 added
`REGISTER_RATELIMIT_IP` 120/hour after re-runs of the suite exhausted the
hardcoded 5/hour register literal) cover it; production keeps 10/min IP +
30/min user + 20/min refresh + 5/hour register. A rate-limited request now
returns the documented 429 `rate_limit_exceeded` contract (P10 — previously
a raw 403 "You do not have permission…", indistinguishable from an authz
failure). If a dev run fails only on login/refresh 429s, flush the dev cache
(`redis-cli -n 0 FLUSHDB`) or wait out the window.

## 12. Production notes

- **SECRET_KEY**: `config.settings.production` refuses the placeholder
  (H-06). Generate one:
  `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`.
- **LOG_DIR (P11/C-2)**: the production settings build the file-handler log
  path from `LOG_DIR` (default `/var/log/ledgersg`) with copy-on-write
  LOGGING — create the directory before boot (§8). A missing directory is
  the one documented production-boot crash of the P11 audit.
- **Cache backend**: production uses the **builtin
  `django.core.cache.backends.redis.RedisCache`** (P11/C-2 — production
  previously declared `django_redis`, a dependency production never
  installs, so every cache touch crashed the boot). The builtin backend is
  served by the same `REDIS_URL`.
- **CORS**: `CORS_ALLOWED_ORIGINS` must list the exact web origin(s)
  (scheme + host + port). The preflight path skips JWT (OPTIONS) via
  `CORSJWTAuthentication`.
- **Health-detail token (P193/L-2) + the rotation runbook (P202/Leg F)**:
  `HEALTH_DETAIL_TOKEN` set → the public `/api/v1/health/` body shrinks
  to status/connectivity/version and the detail blocks render only for
  requests carrying the matching `X-Health-Token` header (the
  in-network healthcheck's channel — `check_docker_health.py` sends
  it); unset → the full detail body (the dev/demo posture). **Rotation
  (zero-downtime, four steps — the detail endpoint fails CLOSED
  without the token, so the rotation window never widens access):**
  (1) mint the new value:
  `python -c "import secrets; print(secrets.token_urlsafe(24))"`;
  (2) deploy it to the API host's env (container/service restart) and
  to the healthcheck's config (`check_docker_health.py`'s env) — both
  sides in one change window; (3) verify:
  `curl -s -H "X-Health-Token: <new>" http://<api>/api/v1/health/`
  answers the detail body, and the same curl WITHOUT the header
  answers the public trio; (4) shred the old value from the
  operator's secret store (the audit note records the rotation date).
  A mismatched pair (the token rotated on one side only) degrades to
  the public trio on the healthcheck's reads — a loud,
  fail-closed mismatch, never a widened body.
- **RLS**: the runtime DB role is `ledgersg_app` (schema §15 grants; every
  table has `FORCE ROW LEVEL SECURITY` keyed on `app.current_org_id`).
  The dev role `ledgersg` is SUPERUSER only because the schema loader
  needs it — do not use it as the runtime role in production.
- **Rate limiting** is ON by default (`RATELIMIT_ENABLE=true`); login and
  refresh rates are settings knobs — production defaults 10/min per IP
  (login), 30/min per user, 20/min (refresh). Blocked requests return the
  429 `rate_limit_exceeded` contract with a `Retry-After` header (P10).
- **Session cookies (P4)**: the refresh cookie is `SameSite=Lax`, correct
  when web + API share a site. For a **cross-site production topology**
  (web on `app.example.com`, API on `api.example.com`), cookies must be
  `SameSite=None; Secure` — a one-line change in
  `apps/backend/apps/core/views/_refresh_cookie.py` plus HTTPS on both
  origins. The body-based refresh flow keeps working for API clients.
- **API error contract (P7)**: business errors return
  `{"error": {"code", "message", "details"}}` with the mapped status code
  (the custom exception handler is active and posture-gated); the web
  client surfaces `error.message` directly in toasts.
- **Money precision** is `NUMERIC(19,4)` — all Python money math goes
  through `common.decimal_utils.money()` (rejects floats).
- **Audit trail** (`audit.event_log`) is append-only with no UPDATE/DELETE
  grants to the application role (IRAS 5-year retention).
- **Retention purges are two-phase (P287, hardened P288)**: the
  operator shell `manage.py retention_purge_admin` STAGES the archive
  export durably (an fsynced `return_<id>.json.<uuid>.staging` sibling
  in the operator's `--archive-dir` — an ABSOLUTE path, P288: a
  relative dir is refused typed, the manifest must never carry a
  CWD-dependent path) BEFORE the delete transaction, re-checks the
  floor, the hold, the status AND the child snapshot under the return
  row's `FOR UPDATE` lock at commit time, and publishes the final
  `return_<id>.json` atomically AFTER the commit — a rolled-back purge
  never leaves the final file, so **a retry is never blocked** (a
  leftover staging sibling never blocks either), and a PUBLISH
  failure after the commit KEEPS the staging file (P288: it is the
  only surviving copy of the evidence — the recovery arm completes it;
  the published file is operator-only, mode 0600). The reconciliation
  protocol: `manage.py retention_purge_admin --verify [--archive-dir
  <dir>]` (the dir must exist — a typo'd path is refused typed, never
  a false-green) — an interrupted publish is completed from the
  staging file AND LANDS ITS OWN `RETENTION_PURGE_RECOVERED` CRITICAL
  audit row (P288, the v1.2.99 vocabulary rung: the recovery is an
  audited privileged mutation, the emit and the publish atomic
  together — an audit outage prevents the publish), a missing/tampered
  archive is a nonzero CRITICAL naming every affected path (the
  malformed row ids and the unverifiable rows join the exit message),
  orphan files and staging debris are named for hand reconciliation
  (never deleted), and a staging sibling younger than the 15-minute
  in-flight grace is named IN-FLIGHT ("a purge may be running — do
  NOT reclaim"). P289 hardens the reconciliation's own honesty: a
  symlink at the final name is NEVER verified ok (the mismatched arm
  — the evidence must BE at the named path, never reachable through
  a link someone else owns), an unreadable final is the UNVERIFIABLE
  filesystem-failure arm (never a "tamper or corruption" accusation
  without a read), and a crash between the recovery's link and its
  commit (the link landed, the audit row did not) is closed by the
  NEXT `--verify` itself — the compensating arm completes the audit
  row from the surviving staging sibling (the deferred reclaim keeps
  it), so every durable publish is eventually audited. P290 extends
  the liveness doctrine to the two recovery arms themselves: a
  staging sibling YOUNGER than the 15-minute grace (or whose age
  cannot be read) may be a LIVE purge's own Phase-3 evidence — the
  compensating arm answers `ok` (the final IS published and
  digest-ok) and the resumable arm publishes nothing, both naming
  the sibling IN-FLIGHT; the interrupted publish's audit completion
  or resume lands on the NEXT `--verify` after the grace window (a
  false "interrupted" CRITICAL row on the append-only trail is
  permanent statutory noise — the grace trade the debris walk's A7
  always made). A readable-but-corrupt final (non-JSON, or
  valid-JSON-non-dict) answers the MISMATCHED verdict (the read
  succeeded, the content is wrong — never a mid-walk crash), and a
  typed publish conflict (a squatted final name, an EEXIST with
  different content) answers MISMATCHED too. P291 makes the report
  itself coherent: a sibling the report already spoke for (IN-FLIGHT,
  or an abstaining arm's "survives for the next --verify") is never
  re-named "reclaim by hand" by the debris walk in the SAME report —
  the debris list carries only what no manifest arm spoke for (the
  grace-boundary race and the abstention shapes both closed). P292
  completes the doctrine with the verdict's own evidence: the arms
  whose verdict leaves the row's evidence ONLY in the staging
  sibling (the symlinked/unreadable/digest-mismatch final, the
  publish-conflict's squatted final) speak for that sibling too —
  never a "reclaim by hand" debris invitation for the evidence the
  SAME report's own remedy needs — and the `survivors` report arm
  names every file a verdict kept (the abstention shapes' survivors
  are visible, not inferable). P293 completes the naming: every
  SURVIVOR entry carries the FULL PATH (the scope the other arms
  print — a multi-volume archive never forces a volume guess), and a
  digest-good TWIN of a named survivor (a retry's byte-identical
  leftover) rides the survivor verdict — never a debris invitation
  in the same report. Run `--verify`
  after any purge that crashed, and as a periodic integrity sweep of
  the archive volume.
- **Backups**: standard `pg_dump` of the database is sufficient (schema +
  data + RLS policies all live in SQL). The P58/DOC-P58-L2 procedure:

  ```bash
  # 1. BACKUP (all schemas, roles NOT included — keep the role grants in
  #    your host provisioning; the app role's password is env state):
  PGPASSWORD='<superuser-or-ledgersg-password>' \
    pg_dump -h 127.0.0.1 -U ledgersg -Fc -f ledgersg_$(date +%F).dump ledgersg_dev

  # 2. VERIFY the backup is restorable (a backup untested is a hope):
  PGPASSWORD=postgres pg_restore -h 127.0.0.1 -U postgres -c -d ledgersg_restore_test \
    --no-owner --role=ledgersg ledgersg_$(date +%F).dump   # into a scratch db

  # 3. RESTORE on the new host (fresh db, schema NOT pre-loaded — the
  #    dump carries it):
  PGPASSWORD=postgres pg_restore -h 127.0.0.1 -U postgres -d ledgersg_dev \
    --no-owner --role=ledgersg ledgersg_$(date +%F).dump

  # 4. VERIFY the restored world (the §4 queries + the RLS check):
  psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -tAc \
    "SELECT count(*) FROM information_schema.tables WHERE table_schema IN ('core','coa','gst','journal','invoicing','banking','audit') AND table_name NOT LIKE 'auth\_%' AND table_name NOT LIKE 'django\_%' AND table_name NOT LIKE 'token\_%';"
  # 48 — and the §17 RLS 0-rows check (the framework-table-excluding
  # form — the §4b doctrine: a pytest-touched source volume's
  # core.auth_group/core.auth_group_permissions residue reads 50
  # unfiltered and false-alarms "partial restore" — the P299 scoping
  # precedent; P330: a MIGRATED dev database also carries the eleven
  # core.django_*/token_blacklist_* framework tables, which read 59
  # under the auth_-only filter — exclude all three families)
  ```

  Automate step 1 with a cron/systemd-timer (e.g. daily 02:00, keep 30
  days); the audit schema's 5-year retention requirement means the
  backup window must cover it.

### 12.1 Process management (systemd)

Nothing in this repo ships process units; a bare `runserver`/`npm start`
dies with its terminal. On a fresh host use systemd units (templates —
adjust users/paths):

```ini
# /etc/systemd/system/ledgersg-backend.service
[Unit]
Description=LedgerSG API (gunicorn)
After=network.target postgresql.service redis.service

[Service]
User=ledgersg
WorkingDirectory=/opt/ledgersg/apps/backend
EnvironmentFile=/opt/ledgersg/apps/backend/.env
# The manifest storage needs staticfiles/ present before every boot
# (idempotent; P18/DOC-M1 — mirrors the §8 manual step):
ExecStartPre=/opt/ledgersg/apps/backend/.venv/bin/python manage.py collectstatic --noinput
ExecStart=/opt/ledgersg/apps/backend/.venv/bin/gunicorn config.wsgi:application \
    --bind 127.0.0.1:8000 --workers 3 --timeout 60
Restart=always

[Install]
WantedBy=multi-user.target
```

```ini
# /etc/systemd/system/ledgersg-web.service
[Unit]
Description=LedgerSG web (Next.js standalone)
After=network.target ledgersg-backend.service

[Service]
User=ledgersg
WorkingDirectory=/opt/ledgersg/apps/web
Environment=NODE_ENV=production PORT=3000
EnvironmentFile=/opt/ledgersg/apps/web/.env.local
ExecStart=/usr/bin/node .next/standalone/server.js
Restart=always

[Install]
WantedBy=multi-user.target
```

Plus a Celery unit (`celery -A config worker`) if asynchronous InvoiceNow
transmission is used. Enable with `systemctl enable --now <unit>`.

### 12.2 Reverse proxy and TLS (nginx)

`config.settings.production` forces `SECURE_SSL_REDIRECT=True`, HSTS and
`SECURE_PROXY_SSL_HEADER` — the API MUST sit behind a TLS-terminating
proxy or it redirect-loops. Minimal nginx shape:

```nginx
server {
    listen 443 ssl http2;
    server_name api.ledgersg.sg;           # your API host
    ssl_certificate     /etc/letsencrypt/live/api.ledgersg.sg/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.ledgersg.sg/privkey.pem;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto https;   # SECURE_PROXY_SSL_HEADER
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
# a twin server block proxies 127.0.0.1:3000 for the web host
```

Issue certificates with certbot (`certbot --nginx -d api.ledgersg.sg`).
Port 80 should redirect to 443 (Django also redirects at the app layer).

**Reverse-proxy rate limiting (P101/A14 — the ip keying decision).**
Every auth rate limit (login, register, refresh, and the P101
account-security endpoints) keys `key="ip"`, which django-ratelimit
resolves through `RATELIMIT_IP_META_KEY`:

- **The default (unset) is the safe posture**: the key is `REMOTE_ADDR` —
  the address your proxy connects FROM, i.e. one bucket for every client
  behind the proxy. A client-supplied `X-Forwarded-For` header is IGNORED
  (spoof-resistant — pinned by
  `tests/security/test_account_security_p101.py`). The cost: behind the
  nginx shape above, all clients share one login bucket (the audit's
  self-inflicted-lockout class) — raise the budgets or accept the shared
  throttle.
- **Behind EXACTLY ONE trusted proxy**, set the resolver to the RIGHTMOST
  XFF entry — the address YOUR proxy observed and appended, never the
  client-supplied leading entries (a spoofing client controls only those),
  AND name the proxy in `TRUSTED_PROXIES` (P130/audit-2 M-04: the
  per-request trust gate — the chain is honoured ONLY when the request's
  `REMOTE_ADDR` is in the list; anything else keys on its own
  `REMOTE_ADDR`, so a directly-exposed host's forged XFF is inert):

  ```bash
  # apps/backend/.env
  RATELIMIT_IP_META_KEY=common.ratelimit.client_ip_from_trusted_proxy
  TRUSTED_PROXIES=10.0.0.1   # the address YOUR requests arrive from
  ```

  The production settings REFUSE TO BOOT with the meta key set and
  `TRUSTED_PROXIES` empty (the spoofable-intent shape — you meant proxy
  keying but never said which proxy to trust). With both set, each real
  client gets its own bucket (and a spoofed `X-Forwarded-For: 9.9.9.9`
  cannot shift it — the rightmost entry is your own proxy's observation).
  Do NOT set it with more than one proxy
  hop unaccounted for: the rightmost entry would then be a middle proxy's
  address, not the client's — each unaccounted hop must be peeled from
  the right (`X-Forwarded-For` appends rightward; with N trusted hops
  take the Nth-from-right entry — adjust the resolver in
  `common/ratelimit.py` to your chain, or collapse to one hop).

### 12.3 The runtime DB role's password

`database_schema.sql` creates `ledgersg_app` with the placeholder password
`CHANGE_ME_IN_PRODUCTION`. Before production traffic:

```bash
"$PGBIN/psql" -h 127.0.0.1 -U postgres -d <your-production-db> \
    -c "ALTER ROLE ledgersg_app PASSWORD '<a-real-secret>';"
```

then set `DB_USER=ledgersg_app` + that password in the backend `.env`
(the dev role `ledgersg` keeps its SUPERUSER for schema loads only).

**Verify the runtime role before traffic** (P14/C-1 + H-7 — the whole gate
previously ran as SUPERUSER, which bypasses RLS). Start a second backend
as the app role and walk the full onboarding path:

```bash
cd apps/backend && source .venv/bin/activate
DB_NAME=ledgersg_dev DB_USER=ledgersg_app DB_PASSWORD=<a-real-secret> \
DB_HOST=127.0.0.1 DB_PORT=5432 DJANGO_SETTINGS_MODULE=config.settings.development \
python manage.py runserver 127.0.0.1:8001 --noreload &
python ../../scripts/rls_smoke.py --base http://127.0.0.1:8001
# expected: "13/13 steps green as ledgersg_app" — register → create org
# (201 — the C-1 regression) → contact → invoice → approve (journal posts
# under RLS) → bank account → payment+allocation → F5 compute
#
# P75/TOOLING-P75-M1 — the smoke mints its scratch user under the probe
# convention domain (@ledgersg.example.sg), so the whole run universe
# (user, org, contact, bank account) is collected by
# `make substrate-reset`'s GC step (pre-P75 it minted @example.com —
# invisible to the GC and accumulating forever on a dev host).
#
# P64/BE-M1 — while you are on the app role, close the loop on the audit
# policy too: the smoke's own login audit rows + the §18 scoped policies.
# A live login through the :8001 instance must land its LOGIN audit row
# (the emission sets the tenant context — pre-P64 the row silently never
# landed under the app role):
#   curl -s -X POST http://127.0.0.1:8001/api/v1/auth/login/ \
#     -H 'Content-Type: application/json' \
#     -d '{"email":"demo@ledgersg.sg","password":"demo1234pass"}'
#   psql -h 127.0.0.1 -U ledgersg -d ledgersg_dev -tAc \
#     "SELECT org_id IS NOT NULL FROM audit.event_log WHERE action='LOGIN'
#      ORDER BY id DESC LIMIT 1;"   # t (a row, carrying its org)
#
# P65/BE-M1 — the closure went further: direct INSERT into audit.event_log
# is policy-denied for the runtime role entirely (NO INSERT policy, v1.2.4
# §19) and the emission lands through the SECURITY DEFINER writer
# audit.append_event (the org derived from the audited subject). The same
# live-login check above still proves the production-shaped path; while
# you are there, prove the closed surfaces (both REJECTED with
# "row-level security"):
#   PGPASSWORD=CHANGE_ME_IN_PRODUCTION psql -h 127.0.0.1 -U ledgersg_app \
#     -d ledgersg_dev -c "INSERT INTO audit.event_log (org_id, action,
#     entity_schema, entity_table, entity_id) VALUES (NULL, 'CREATE',
#     'core', 'app_user', gen_random_uuid());"
#   PGPASSWORD=CHANGE_ME_IN_PRODUCTION psql -h 127.0.0.1 -U ledgersg_app \
#     -d ledgersg_dev -c "BEGIN; SELECT set_config('app.current_org_id',
#     '<any-org-uuid>', true); INSERT INTO audit.event_log (org_id, action,
#     entity_schema, entity_table, entity_id) VALUES ('<any-org-uuid>',
#     'CREATE', 'core', 'app_user', gen_random_uuid()); ROLLBACK;"
```

### 12.4 Email (SMTP)

P211 wired the production SMTP knobs: `config/settings/production.py`
reads the six `config()` rows below, and every default is Django's own —
a host that sets **nothing** keeps the pre-P211 posture byte-identically
(the smtp backend against `localhost:25`, no credentials, no SSL).

```bash
# apps/backend/.env (production host) — the worked example: the
# agent-grade SMTP providers (AgentMail shape):
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.agentmail.to
EMAIL_PORT=465
EMAIL_USE_SSL=true
EMAIL_HOST_USER=<the provider inbox address>
EMAIL_HOST_PASSWORD=<the provider's API key>
```

The transport behind them is the **P197 email outbox** (`core.email_outbox`):
every outbound email — the verification/reset/invitation/breach/filing-reminder
kinds and, since P211, the **out-of-band security notifications** (the
TOTP/passkey device lock, the MFA disable, the recovery-code use with the
"N codes left" count) — is queued as a durable row and dispatched
best-effort at the send site; a transport failure never fails the business
request (the row stays PENDING). Wire the drain cron (§6c) and the whole
outbound surface retries itself. Invoice email delivery remains a Celery
task. Never commit a live SMTP credential — `.env.example` documents the
knobs with empty values only.

### 12.5 The period-lock override (maintenance corrections — P131/M-03)

The §11f DB trigger refuses every write that would re-base the ledger
inside a FILED/AMENDED GST period (the storage backstop behind the
service guard). The documented operator path for a legitimate
correction (a voluntary-disclosure re-post, an onboarding back-fill)
is the **override GUC pair** — a session-level setting the application
layer NEVER sets:

```sql
-- as the maintenance role (psql), inside ONE session:
SET ledgersg.period_lock_override = 'on';
SET ledgersg.period_lock_override_ticket = '<your ticket reference>';
-- ...the correction writes (every one is recorded, see below)...
SET ledgersg.period_lock_override = 'off';
RESET ledgersg.period_lock_override_ticket;
```

Two hard rules (schema v1.2.27, audit 2's M-03):

1. **The ticket is REQUIRED** — an override session without a
   non-empty `ledgersg.period_lock_override_ticket` is REFUSED
   (`GST-locked: the period-lock override requires a ticket reference`).
   An unattributable override never reaches the ledger: use the
   ticket/case reference for the correction (an IRAS VDP case number,
   a support ticket, an onboarding task id).
2. **Every override write is RECORDED** — each journal row written
   under the override lands a dedicated `PERIOD_LOCK_OVERRIDE` row in
   the audit trail (org-anchored, the ticket + the write facts in
   `new_data`), visible org-scoped in the audit-log API/UI. The
   evidence is atomic with the write — a rolled-back correction leaves
   no evidence rows, a committed one leaves its full record. The
   override does NOT lift the P95 header freeze (journal headers stay
   immutable — corrections go through reversal entries, not re-dating).

### 12.6 The Access-Point secret envelope — the rotation runbook (P132/M-06)

The per-org Access Point credential (`gst.organisation_peppol_settings.
access_point_api_key`) is stored sealed — a Fernet token under the
`enc:` prefix, keyed by `AP_ENCRYPTION_KEY` (never a repo literal; the
dev/testing profiles set labelled throwaway keys). The envelope is
fail-closed at use (`seal` refuses without the key; `unseal` raises the
typed `ap_credential_undecryptable` rather than hand back garbage),
and — since P132 — the BOOT fail-closes the broken postures through the
`ledgersg.E097` system check (`manage.py check`, the compose container's
own pre-runserver gate):

| Boot shape | Boot result |
|---|---|
| Key set but not a valid Fernet key | **E097** — the envelope is misconfigured |
| Sealed rows exist + key empty | **E097** — the deployment holds credentials it cannot unseal |
| A sealed row NEITHER key decrypts | **E097** — an incomplete rotation surfaces at boot, not at the first send |
| No sealed rows + no key | clean (Peppol unused — `seal` still fails closed at use) |
| Database unreachable/uninitialized | no finding (the app's own connection fails the boot there) |

**Generating a key** (one per environment — NEVER reuse a key across
dev/staging/production; the per-env separation the audit asked for):

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

**Rotating the key (the dual-read window):**

1. Generate the new key (above) and set the PAIR in the environment:
   `AP_ENCRYPTION_KEY=<new>`, `AP_ENCRYPTION_KEY_PREVIOUS=<old>`.
   The previous key is **decrypt-only**: tokens sealed under the OLD
   key keep transmitting; every new `seal` uses the new primary —
   new writes rotate forward.
2. Boot (or re-run `manage.py check`): the E097 probe walks every
   sealed row and verifies one of the two keys decrypts it — a green
   boot proves the window is open.
3. **Re-seal the rows**: re-save each Peppol-configured organisation's
   Access-Point settings through the application (settings → Peppol →
   re-enter or re-save the API key) — the model save re-seals with the
   current primary. There is no other supported path: the credential
   is never written through raw SQL.
4. Once every row re-seals (the E097 probe is the proof — a re-run
   with `AP_ENCRYPTION_KEY_PREVIOUS` unset must stay green), remove the
   previous key from the environment. Rotation complete.

The failure modes: a missing key with sealed rows, an invalid key, or
an incomplete rotation each fail the boot with `ledgersg.E097` above;
at use time, `ap_encryption_key_missing` / `ap_encryption_key_invalid`
/ `ap_credential_undecryptable` are the typed errors. The gates:
`apps/backend/tests/security/test_ap_secret_rotation_p132.py`.

### 12.7 The audit emit classification (P132/M-02 — the published census)

`AuditEventLog.emit(critical=...)` carries the fail-open/fail-closed
split for the app-level audit emissions (the DB-trigger layer — 24
tables at v1.2.28 — is fail-closed by construction: the trigger and
the row are one transaction). The classification of every call site:

| Site | Emits | Class | A failed emission |
|---|---|---|---|
| `membership_service` (invite / accept / role change / removal) | `user_organisation` rows | **CRITICAL** (P126) | re-raises → the caller's transaction rolls back |
| `pdpa_service` (consent grant/withdraw, subject-access, erasure) | `contact` / `consent_record` rows | **CRITICAL** (P132) | re-raises → the atomic block rolls the mutation back |
| `breach_log_service` (log / assess) | `pdpa_breach_log` rows | **CRITICAL** (P132) | re-raises → the breach record does not land |
| `email_invitation_service` (the invite + the claim) | `email_invitation` + `user_organisation` rows | **CRITICAL** (P132) | re-raises → the invite/claim rolls back |
| `apps/core/views/auth.py` + `auth_service` (LOGIN/LOGOUT/REGISTER + the security words) | `app_user` rows | observability | logged, swallowed — a failed login audit must never break the login |
| `bank_account_service` / `reconciliation_service` / `payment_service` | `bank_account` / `bank_transaction` / `payment` / `payment_allocation` rows | observability | logged, swallowed — the P131 DB triggers cover the tables; the app row is the trail copy |
| `acknowledgement_service` | `peppol_transmission_log` rows | observability | logged, swallowed — the state change persists; the trail row is the copy |

**The default rule for NEW emissions:** any emission on a
privilege-granting, destructive, or compliance-mandated mutation starts
`critical=True`; observability emissions stay fail-open. When in
doubt, classify BEFORE shipping — the table above is the register.

**The typed-refusal commit rule (P159, audit 1's L-10):** a handled
`LedgerSGException` COMMITS the request transaction — the custom
exception handler returns a normal `Response`, so `ATOMIC_REQUESTS` never
rolls the typed refusals back (the intentional class: the lockout
counters — the failed-attempt stamp must survive the 401). A service
that writes and then raises a typed refusal outside its own
`transaction.atomic()` therefore leaves the caller's partial state
committed behind the 4xx. The obligation: wrap the write+raise pair in
its own `transaction.atomic()`, or mark the write line with
`# atomic-commit-intent: <why>` (the documented escape hatch for the
intentional commits). The standing regression gate:
`python3 scripts/atomic_error_lint_p159.py --check` (the
`tests/security/test_atomic_request_typed_error_rule_p159.py` suite pins
it: the synthetic violation fails the walk, the live tree passes).

**The alerting convention (the audit's "metric/alert" leg — the P134
metrics seam):** the health endpoint (`/api/v1/health/`) carries the
additive `audit_emit` block — the process-local counters
(`{"emit_total": N, "emit_failed": M, "emit_failed_critical": K}`,
`common/audit_metrics.py`) wired into `emit()`'s three outcome legs
(success / fail-open / critical). The DESIGN (the
observability-outage trap): the counters are PROCESS-LOCAL, never
DB-backed — a DB-backed metric dies with the DB outage it measures,
and emit failures cluster exactly when the writer is down; both the
healthy AND the unhealthy health bodies carry the block (the counts
are meaningful precisely when the DB is down). The operator /
Docker-healthcheck / uptime-poller alarm convention: page on
`emit_failed` growth > 0, page IMMEDIATELY on any
`emit_failed_critical` growth (a critical failure already rolled a
privileged mutation back — the log-keyed ERROR marker carries the
cause). The structured log markers remain the CAUSE surface ("audit
emission failed" at ERROR/WARNING per the P132 doctrine); the health
block is the COUNT surface — a log ingest keyed on the marker stays
the second alarm path.


### 12.8 The F5 legacy-fallback count — the filer runbook (P135 / audit 2's H-03)

A GST return computed over **legacy unstamped document lines** carries
`legacy_fallback_rows > 0`: some contributing document lines have no
stamped SGD base amount (`base_line_amount` NULL/0 with a non-zero line
amount — pre-P82 rows or direct-created history), so the F5 computation
reads them through the transaction-currency COALESCE fallback. For FX
documents that means the SGD statutory boxes may be **misstated** (the
row contributes its transaction-currency figure, not an SGD one).

**Where the count surfaces (every consumer, P120→P135):**

- the return row itself (`gst.return.legacy_fallback_rows`) + the
  detail API (the bare int rides the apportionment block);
- the API **`warnings` list on every return envelope** (P135 — the
  generate/recompute POST is the audit's named "recompute-time hard
  warning"; the detail GET, the file POST, the review and pay
  envelopes all carry it; the FILED record keeps it on every later
  read);
- the compute log (`[f5-compute] … legacy fallback row(s)` at
  WARNING) and the DB audit trail (the trigger rows);
- the web F5 boxes panel's warning-class note (P124).

**The two remedies (the runbook):**

1. **Re-stamp and recompute (the clean fix):** stamp the SGD base
   amounts on the affected document lines (a back-dated document
   resolves its correct base; the v1.2.25 rung already stamped the
   provably-correct SGD lines — only genuinely-FX history remains),
   then re-run the generate/recompute — the count shrinks to 0 and
   the plain (review-free) filing path reopens.
2. **Review and file (the acknowledgment):** the filing gate REFUSES
   a plain filing while the count is non-zero (`file_return` demands
   the REVIEWED transition — P125). Run
   `POST /gst/returns/{id}/review/`, then file. The REVIEWED
   transition is the operator's acknowledgment that the SGD boxes
   were eyeballed against the fallback disclosure.

Never file a fallback-riding return blind: the count is the
disclosure, the warning is the instruction.

## Optional: the Docker route (the contained backend stack — P93–P98 + P104 + P106's cloud pair)

**P336/D4 — the service profile now registers the eight production boot
gates.** `config.settings/boot_gates.py` holds the gates once (the runtime
DB role `ledgersg.E095`, the known-password refusal `E096`, the
breach-corpus knobs `W097` — a warning, the AP and MFA envelope keys
`E097`/`E098`, the WebAuthn RP pair `E099`, the recovery pepper `E100`,
the schema presence `E101`); `config.settings.production` and
`config.settings.service` both import it, so the api container's
`manage.py check && runserver` command runs every gate production runs,
and the profile defaults `REQUIRE_FILING_MFA=true` (the explicit
`REQUIRE_FILING_MFA=false` opt-out stays — §12.9b). Two things follow for
THIS stack: (1) it already connects as `ledgersg_app` with an
orchestrator-minted password, so E095/E096 pass; the two empty
breach-corpus knobs print `W097` warnings on every boot (non-fatal);
(2) the stack is loopback-bound with no browser caller by design, so the
anchor declares its passkey posture explicitly —
`WEBAUTHN_CONTAINED_LOOPBACK: "${LEDGERSG_DOCKER_WEBAUTHN_CONTAINED_LOOPBACK:-1}"`
— and E099's two dev-default refusals answer a visible `ledgersg.W099`
warning instead of refusing the boot (a split pair stays the Error).
An operator who publishes the api to a browser sets
`LEDGERSG_DOCKER_WEBAUTHN_CONTAINED_LOOPBACK=0` and the real
`WEBAUTHN_RP_ID` / `WEBAUTHN_ORIGIN` pair (§12.11) through a compose
override file; the gate is then the full Error again. **P337 — the
orchestrator refuses that combination the other way round:** a
non-loopback `LEDGERSG_DOCKER_API_BIND` (e.g. `0.0.0.0`, a LAN address)
while the flag is not *explicitly* off (`0`/`false`/`no`/`off`; unset or
blank is the default-on posture) stops `up` — and `onboard`, `reinit`,
`update` — with exit 1 BEFORE any container starts, naming the §12.11
pair and the flag. The loopback-only default (`127.0.0.1`, `localhost`,
`::1`, or an unset bind) is untouched
(`tests/security/test_docker_published_api_webauthn_p337.py`). The
declaration is the service profile's knob alone — production never binds
it, so the variable is inert there (`tests/security/test_service_profile_boot_gates_p336.py`).

**P336/F5 — the contained services run the `config.settings.service`
profile.** The `x-backend-env` anchor sets
`DJANGO_SETTINGS_MODULE: config.settings.service` for the api, celery
and beat services alike (pinned by
`tests/security/test_backend_docker_compose_truth_p336.py`). The
consequences an operator must know:

- **Celery tasks go through the Redis broker.** The service profile
  inherits base and never sets `CELERY_TASK_ALWAYS_EAGER` — PDF
  generation, invoice email delivery and InvoiceNow transmission are
  DISPATCHED, not run inline. The `celery` and `beat` containers are
  therefore required members of the serving pair (not optional as in
  a dev `runserver`): stop them and async work silently queues.
- **CORS is not allow-all.** The profile follows base — the explicit
  `CORS_ALLOWED_ORIGINS` list, allow-all OFF — so the cross-site
  guard's Origin arm binds for browser callers: any browser origin
  must be listed in `CORS_ALLOWED_ORIGINS`. Header-less API clients
  (curl, SDKs, agents) are unaffected.
- **Production-default rate limits apply.** The development profile's
  relaxed login/refresh/register budgets do not apply; base's budgets
  do (login 10/min IP, 30/min user, refresh 20/min, register 5/hour).
  A load probe that bursts past them sees the typed 429.
- **A weak `SECRET_KEY` is refused at boot.** The service profile
  consumes the env `SECRET_KEY` and refuses a value under 50
  characters or one carrying a known weak prefix
  (`ImproperlyConfigured`) — the orchestrator's `up` mints a random
  one into the git-ignored `.docker.env`; `up` without it fails fast.
- **DEBUG is off by the profile**, `/admin/` is not mounted, and the
  console email backend stays (verification tokens ride
  `docker logs api`). A DEBUG container is a deliberate
  `DJANGO_SETTINGS_MODULE` override through a compose override file.

**`apps/web` is not part of this stack** — it is the backend only
(db + redis + api + celery + beat); run the frontend natively per §9
or front the published `:8000` with your own web deployment. The
`docker/` z-dev-sandbox compose
(`docker/docker-compose-z-dev-sandbox.yml`) is the four-service dev
MIRROR (web dev server included) — see `docker/README.md` for it.


`apps/backend/Dockerfile` + `apps/backend/docker-compose.yml` +
`apps/backend/backend_api_service_docker.sh` ship the CONTAINED backend

> **P263 additions:** (1) the initdb chain (`docker-initdb/02-test-db.sh`)
> ARMS the rung-history stamp on both databases at FIRST BOOT (the
> schema file's sha256 under the current version — the apply-path
> posture the pytest suite's p244 a3 gate reads; a plain initdb load
> seeds only the fresh-boot row, so the container-run suite would
> hit the gate's environmental failure); `tests/check_docker_health.py`
> probes the armed stamp at steady state. (2) For an EXISTING held
> volume predating the P258 composite-FK swap,
> `scripts/apply_p258_rung.py` ships the missing transition (parent
> uniques → the orphan pre-check → the single→composite FK swap →
> the 3/0 postcondition → the rung stamp; idempotent re-run safe) —
> and the whole apply family is now fail-closed (the era-aware p243
> census, the rung-versioned stamps, the catalog-joined p249 parity
> probe, the p253 stop-on-first-failure).
environment — PostgreSQL (BOTH dev databases: `ledgersg_dev` AND
`test_ledgersg_dev`, the P62 both-databases doctrine; the SQL-First
schema loads via the initdb hook), Redis, the Django API and the FULL
celery serving pair (worker + beat — P94 completed the pair; the
DatabaseScheduler is pinned by `CELERY_BEAT_SCHEDULER` and inherited,
never overridden; the scheduler's OWN tables — the `django_celery_beat`
set — are provisioned by schema v1.2.6 §15c: the P94 beat container
crash-looped on a fresh volume without them) — with the frontend
`apps/web` deliberately excluded (run it natively per §9). **P95 made it
the least-privilege stack** (the 2026-12-05 independent audit A05): the
api/celery/beat services connect as the **application role
`ledgersg_app`** (§15 — never the `POSTGRES_USER` superuser, for whom
every FORCE ROW LEVEL SECURITY policy is inert; the contained stack is
the RLS-proving environment), the infrastructure ports (5432/6379) bind
**loopback only**, Redis **requires authentication**, `DEBUG` defaults
to off and `SECRET_KEY` is env-REQUIRED (the compose carries NO
credential literal), and every image is **digest-pinned** (L-01). The
orchestration script is the agent-facing entry:

```bash
cd apps/backend                            # the compose file lives here, not at the repo root
./backend_api_service_docker.sh onboard    # P145 (v2.9.0): the ONE-command agent path — up + seed + smoke + health --json
                                            #   (a fresh cloud host reaches a verified, seeded backend in a single call)
./backend_api_service_docker.sh up         # boots + waits for the healthchecks (mints git-ignored .docker.env first — P95;
                                            #   the api's OWN compose healthcheck gates the wait on /api/v1/health/ — P98;
                                            #   P145: the celery worker answers `inspect ping` and beat carries its pidfile
                                            #   probe — an UNHEALTHY worker now surfaces in `health --json`, not just as
                                            #   a "running" container)
./backend_api_service_docker.sh seed       # seeds the canonical demo substrate through the published API (P98 — idempotent HTTP,
                                            #   no host-side venv needed; honours E2E_DEMO_EMAIL/E2E_DEMO_PASSWORD)
./backend_api_service_docker.sh reset     # P154 (v2.10.0): the canonical-book RESTORE — the compactor executes
                                            #   INSIDE the api container (the repo-root scripts/ mounted read-only at
                                            #   /repo-scripts; no host venv needed) — an agent's post-experiment rows
                                            #   return the demo book to the canonical 12-document substrate
./backend_api_service_docker.sh smoke      # health 200 + a login roundtrip (SMOKE_EMAIL/SMOKE_PASSWORD override the demo credentials)
./backend_api_service_docker.sh health     # all five services + BOTH databases (exit 0 healthy / 1 unhealthy / 2 skipped — no daemon)
./backend_api_service_docker.sh logs api 100
./backend_api_service_docker.sh status     # compose ps + health
./backend_api_service_docker.sh db test_ledgersg_dev   # psql into the container (default: ledgersg_dev)
./backend_api_service_docker.sh manage 'showmigrations --list'   # any manage.py command INSIDE the api container (P98)
./backend_api_service_docker.sh query 'SELECT count(*) FROM core.app_user'   # ONE psql statement, printed —
                                            #   the zero-ceremony probe, no TTY needed (P110)
./backend_api_service_docker.sh query -d test_ledgersg_dev 'SELECT count(*) FROM pg_policies'
./backend_api_service_docker.sh update     # the one-command upgrade: git pull --ff-only + rebuild + up --wait +
                                            #   the drift report (volumes KEPT; a schema change rides the §13 ladder — P110)
./backend_api_service_docker.sh reinit     # DESTROY the volumes + re-provision from the schema (deliberate, named)
./backend_api_service_docker.sh down       # volumes kept (re-provision is: reinit)
```

**TTY note (P110):** `db`/`manage`/`shell` pass `-it` only when a
terminal is attached — an AI agent piping commands (or a CI lane)
runs all three cleanly without one. The pre-P110 unconditional
`docker exec -it` refused every non-interactive caller with "the
input device is not a TTY".

**First boot is fail-closed (P110):** the initdb chain VERIFIES what
it loaded — `02-test-db.sh` probes the 42-object/141-policy pair on
BOTH databases and aborts the boot on a mismatch (a partial schema
never silently serves); `03-app-role.sh` (the last init step) touches
the completion marker the `db` healthcheck waits for, so `up --wait`
cannot mark the database healthy mid-initialization (the official
entrypoint runs the whole init chain on a temporary socket-only
server that answers `pg_isready` DURING init — the pre-P110 healthcheck
could fire early and the api crash-looped against the half-provisioned
database). The schema file itself is `ON_ERROR_STOP`-clean: the P110
live gate loads it into a scratch database with the entrypoint's own
contract on every suite run (`tests/security/test_docker_backend_stack_p110.py`)
— the forward-reference class (a statement referencing a table created
later in the file) can never return.

**The turnkey AI-agent path (P98):** `up && seed && smoke` — a
fully-working, data-carrying API on `:8000` that an agent (or the web
frontend) can drive with or without any host-side tooling.

**The cloud path (P106):** the stack is now a seamless CLOUD deployment
for every backend service:

```bash
# ON THE CLOUD HOST (a fresh VM with docker + a git clone):
cd apps/backend
# P337: a published bind MUST carry the passkey flag off — the orchestrator
# refuses LEDGERSG_DOCKER_API_BIND=0.0.0.0 without it (exit 1, nothing
# started); the real WEBAUTHN_RP_ID / WEBAUTHN_ORIGIN pair (§12.11) rides
# a compose override file.
LEDGERSG_DOCKER_API_BIND=0.0.0.0 LEDGERSG_DOCKER_WEBAUTHN_CONTAINED_LOOPBACK=0 \
    ./backend_api_service_docker.sh up
./backend_api_service_docker.sh seed && ./backend_api_service_docker.sh smoke
# → the api publishes :8000 on every interface; front it with TLS/reverse
#   proxy per §12.2 — the published port itself is plain HTTP.
#
# P119: the db + redis ports publish the same deliberate way when the
# cloud host's AI agents operate the backend services DIRECTLY (psql as
# ledgersg_app over the network, authenticated redis):
#   LEDGERSG_DOCKER_DB_BIND=0.0.0.0 LEDGERSG_DOCKER_REDIS_BIND=0.0.0.0 \
#       ./backend_api_service_docker.sh up
# → each knob is a DELIBERATE per-service exposure (the default is
#   127.0.0.1 loopback-only, the least-privilege posture); the db
#   carries the schema's CHANGE_ME password unless rotated (§12.3),
#   redis its requirepass (.docker.env).
#
# The machine-readable health probe (the AI-agent contract):
./backend_api_service_docker.sh health --json
# → one JSON object: the per-check rows + the exit code (0/1/2 — the
#   same contract as the human output; daemonless hosts answer the
#   all-skipped payload, never a traceback).

# FROM ANY OTHER MACHINE (the off-host agent/operator):
LEDGERSG_API_URL=http://<cloud-host>:8000 ./backend_api_service_docker.sh smoke
LEDGERSG_API_URL=http://<cloud-host>:8000 ./backend_api_service_docker.sh seed
LEDGERSG_API_URL=http://<cloud-host>:8000 ./backend_api_service_docker.sh health
# → the agent-facing commands drive the PUBLISHED endpoint — operate the
#   remote stack without editing the script.
```

The P106 additions the stack proves about itself: the health check's
both-databases probe pins the **policy count (117)** beside the domain
objects (35), and a NEW in-container probe proves the **least-privilege
serving posture** (the `ledgersg_app` role connects; `rolsuper` is
false, so FORCE RLS applies to every query the serving containers
issue); `02-test-db.sh` echoes the policy count with the schema
version (the stale-volume drift pair). The `test`/`shell` verification
entries (P104) and the `version` drift detector (P102) are unchanged.

Every service carries `restart: unless-stopped` (P94) — a crash or a
host reboot no longer leaves the stack down; a deliberate `down` sticks.
The backend env is defined ONCE via the `x-backend-env` YAML anchor
(P94) — the api/celery/beat blocks cannot drift apart (the P94 stack
gate pins both the deduplication and the resolved contract). The anchor
carries NO credential literal (P95): every secret is env-sourced, and
`up`/`reinit` MINT them into a **git-ignored `.docker.env`**
(`LEDGERSG_DOCKER_SECRET_KEY` — a random JWT-signing key;
`LEDGERSG_DOCKER_DB_PASSWORD` — the superuser bootstrap password;
`REDIS_PASSWORD`; `LEDGERSG_DOCKER_APP_PASSWORD` — the serving role's
password, defaulting to the schema's documented parity value so the 13
RLS tests connect unchanged; delete the file and re-run `up` to rotate;
`LEDGERSG_DOCKER_MFA_ENCRYPTION_KEY` + `LEDGERSG_DOCKER_MFA_RECOVERY_PEPPER`
— the P351 enrolment keys: the contained stack's MFA enrolment was
fail-closed without them (`begin_enrollment`'s seal dies on the empty
Fernet key; the P350 serving-posture mint gate refuses an un-peppered
confirm). A pre-P351 `.docker.env` gains both on the next orchestrator
run through the idempotent `ensure_mfa_env_rows` append — no `reinit`,
no volume loss — and the enforcement chain is airtight at boot (compose
refuses unset/empty; `ledgersg.E098` refuses a set-but-invalid Fernet
key; `ledgersg.E100` refuses a weak pepper)).

- **Both dev databases**: the first boot loads `database_schema.sql` into
  `ledgersg_dev` (the initdb hook) and then `docker-initdb/02-test-db.sh`
  creates `test_ledgersg_dev` and loads the SAME schema file into it — the
  pytest suite runs inside the container path unchanged
  (`DB_NAME=test_ledgersg_dev`; §6 step 4). Like every initdb script, this
  runs only on an EMPTY data volume — re-provisioning after a schema change
  requires `down -v`.
- **The health check** (`tests/check_docker_health.py`, the `health`
  subcommand): db + redis + api + celery containers AND the API's own
  `/api/v1/health/` over HTTP — and, since P98, the BOTH-DATABASES probe
  (inside the db container: `ledgersg_dev` AND `test_ledgersg_dev` each
  carry the 33 SQL-First domain objects — a broken initdb chain surfaces
  as an unhealthy stack instead of at the first pytest run). Exit 0 healthy
  · 1 unhealthy · **2 SKIPPED (no docker SDK/daemon — a designed skip,
  never a traceback)**; the `--self-test` mode runs the pure logic
  anywhere (the P93/P98 stack gates assert it). The api service ALSO
  carries its own compose healthcheck (P98) — `up --wait` gates on the
  serving process answering `/api/v1/health/`, not merely on the
  container running — and beat waits on the redis broker like the worker.
- **The agent interaction path**: `up` → `seed` → `health && smoke` → then plain
  HTTP against `http://127.0.0.1:8000/api/v1/` (see
  `API_CLI_Usage_Guide.md`), `manage 'shell'` for a Django shell inside the
  container (P98), or direct `psql` into the `ledgersg_db`
  container (`docker exec -it ledgersg_db psql -U ledgersg -d ledgersg_dev`).
- **The serving role model (P95)**: the api/celery/beat services connect
  as `ledgersg_app` (the §15 least-privilege role; `docker-initdb/03-app-role.sh`
  sets its password from `POSTGRES_APP_PASSWORD` on first boot) — the
  superuser only bootstraps (the initdb hook) and psql-wraps (`db`).
  The §12.3 production rotation path is unchanged.
- **The digest pins (P95)**: `postgres:17-trixie` (the P179 17-family
  alignment — the same live-verified manifest digest the `docker/`
  z-sandbox mirror pins; a pre-P179 `postgres:16-alpine` volume must
  `reinit` or dump/restore across the majors: the 17 binaries refuse
  the 16 data directory), `redis:7-alpine` and
  the Dockerfile's `python:3.12-slim` base are pinned by sha256 digest —
  a floating tag republished under the same name cannot change the
  stack's content.

**Validated statically, not built in this environment** — no Docker
daemon exists in the authoring sandbox (the P11 precedent). The
verification is the standing stack gates
(`tests/security/test_docker_backend_stack_p93.py` + `…_p94.py` +
`…_p95.py`: the service set, the both-database bootstrap, the
app-role serving switch, the loopback-only ports, the authenticated
Redis, the env-driven secrets, the digest pins, the beat tables, the
Dockerfile/.dockerignore contracts, the health check's self-test, the
orchestrator's compose wrapping + `bash -n`), plus the
compose/Dockerfile contract linting P11 established. Building and
booting the image on a Docker host remains the registered follow-up
(P95's addition: `./backend_api_service_docker.sh up && health && smoke`
against the five-service stack). The §1–§9 native path above is the
fully verified one.

### 12.9 The MFA/TOTP enrollment runbook + the E098 key rotation (P136 / audit 2's H-02)

### 12.9b REQUIRE_FILING_MFA — the filing-governance secure default (P237 / M07)

The **PRODUCTION profile defaults `REQUIRE_FILING_MFA=true`**: a
privileged (role-control-flag-holding) filer with NO enrolled second
factor is refused at the filing seam with the typed 400
`filing_mfa_required` (the enrolment route in the details) — even
inside the 14-day enrolment-grace window. Statutory filing waits for
the factor. The dev/testing profiles keep the base default `false`
(the P150 grandfather doctrine the bootstrap journey rides). Set
`REQUIRE_FILING_MFA=false` in the environment only on a deployment
that accepts the documented risk; the sole-filer break-glass record
(the single-member org's explicit, expiring, audited exception)
remains REGISTERED — its own schema-rung wave. The factor-holding
filer is unaffected on every profile (the fresh scope-stamped,
sid-bound step-up window governs — §12.9's own doctrine).

**What a blank or padded row means (P334/P335).** `REQUIRE_FILING_MFA=`
(blank — an `.env` template left as shipped) means the PROFILE default:
`true` under production, `false` under development/testing. Only an
explicit false-ish value (`false`, `0`, `no`, `off`, case-insensitive)
is the opt-out; a padded or quoted value (`" true "`) parses as `true`
(P335 — it used to fall to the default). There is no restart-time
warning for the blank row: the default IS the secure answer in
production.

**The gate covers the F7 deadline extension too (P335).** Under
`REQUIRE_FILING_MFA` the factor-less privileged filer is refused at
`POST /api/v1/{org_id}/gst/returns/{id}/extend-f7-deadline/` with the
same typed 400 `filing_mfa_required` — a statutory deadline move is a
filing act. The step-up window (the typed 403 `mfa_step_up_required` for
an MFA-enrolled actor, P334) still runs first.

**The Origin arm (P335 — the cross-site guard's second half).** The
P333 guard refused only the exact `Sec-Fetch-Site: cross-site` token on
the three cookie-minting sites (P334 added the assertion finish). Two
shapes passed it: a `same-site` SIBLING subdomain (`evil.example.shop`
→ `api.example.shop` — the shape in which SameSite cookies ARE sent)
and a browser without Fetch Metadata (Safari before 16.4 — a cross-site
form POST carrying the cookie). The arm: on those four sites, a request
that is not `same-origin` and carries an `Origin` must be the API's own
host or CORS-allowed, else the typed 403 `cross_site_request_refused`
before any serializer, credential or cookie work. **The CORS verdict is
django-cors-headers' own `conf` singleton**, so the guard and the
middleware cannot disagree: `CORS_ALLOW_ALL_ORIGINS=True` never refuses;
otherwise the explicit `CORS_ALLOWED_ORIGINS` list is compared as
scheme + netloc EXACTLY (a case-mismatched entry is refused — library
parity), then `CORS_ALLOWED_ORIGIN_REGEXES`. **Deployment consequence:**
the browser caller's origin (`https://ledgersg.example` → the API at
`https://api.example`) must already be in `CORS_ALLOWED_ORIGINS` — if it
is not, the CORS middleware was already refusing its non-simple reads;
the split-host mirror (`ledgersg.jesspete.shop` →
`ledgersg-api.jesspete.shop`) is `same-site` AND a listed origin, so it
passes both arms. An opaque `Origin: null` (a sandboxed iframe) is
refused. Header-less API clients (curl, the CLI, Celery) send no
`Origin` and are untouched. If a legitimate browser integration is
ever refused, the fix is the CORS allowlist — never a wider guard.

### 12.9c MFA_RECOVERY_PEPPER — the recovery-digest server pepper + the E100 boot gate (P254 / LSG18-L06b)

The recovery-code digests are **HMAC-SHA-256 under a server pepper**
(`MFA_RECOVERY_PEPPER`, 32+ random chars — `openssl rand -base64 32`):
with the pepper set, the mint writes peppered digests (a leaked
`code_hash` column alone cannot be brute-forced offline — the pepper
is not in the database) and the consume probes BOTH forms — the
**dual-read migration window**: rows minted before the pepper (the
plain sha256 shape) keep consuming, so enabling the pepper never
bricks a holder mid-login (the E097/E098 rotation precedent). The
production boot gate is **`ledgersg.E100`** (the seventh registered
check, the E098 mirror): a deployment holding outstanding
recovery-code rows with NO pepper refuses the production boot, and a
too-weak pepper (< 32 chars) refuses it too. No rows + no pepper is
clean (MFA unused — the platform runs). The dev/testing profiles keep
the empty default (the z_sandbox dev doctrine). Retiring the
dual-read window (after the last pre-pepper row is consumed or
revoked) is an operator decision — keep the pepper set either way
(the mint depends on it); the window itself needs no code change.

MFA is **opt-in, per-account**: a user enables TOTP from the web
Settings page (the "Two-factor authentication" card) or the API
(`POST /api/v1/auth/mfa/` → the base32 secret + the provisioning URI,
shown ONCE — the stored row is Fernet-sealed under
`MFA_ENCRYPTION_KEY`), confirms with a current authenticator code
(`POST /api/v1/auth/mfa/confirm/` → the 8 single-use recovery codes,
shown ONCE — sha256 hashes persist), and from then on sign-in needs
`totp_code` (the login answers the typed `mfa_required` 401 without
one; a recovery code substitutes when the authenticator is not at
hand — single-use). Disabling requires the **password re-auth**
(`POST /api/v1/auth/mfa/deactivate/` — a stolen access token alone
cannot strip the factor). A wrong code answers `invalid_totp`; five
consecutive wrong codes lock the DEVICE for 15 minutes
(`mfa_locked`, carrying the minutes — the account itself stays
login-able with the correct code after the lock expires).

The operator duties:

1. **`MFA_ENCRYPTION_KEY` is a production secret** (a Fernet key,
   `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`).
   The production boot gate **`ledgersg.E098`** fails the boot on: an
   invalid key when set, sealed device rows with an empty key, or
   rotation drift (rows un-sealable under the key pair) — mirror of the
   E097 `AP_ENCRYPTION_KEY` gate (§12.6's pattern).
2. **Key rotation** (the §12.6 AP pattern + the P185 reseal
   completion): set `MFA_ENCRYPTION_KEY` to the NEW key and
   `MFA_ENCRYPTION_KEY_PREVIOUS` to the OLD key (the dual-read
   decrypt-only window), then run the bounded batch reseal —
   `python manage.py mfa_reseal_devices` first (the DRY-RUN default:
   reports the would-reseal / already-on-the-primary / failed counts
   and changes NOTHING), then `python manage.py mfa_reseal_devices
   --commit` (re-seals every live TOTP row under the PRIMARY: bounded
   batches of `--batch-size`, `--sleep` between batches,
   verify-before-write, resumable — a killed run's mixed state is
   completed by a re-run; a second run reports `already on the
   primary` rows and re-seals nothing). The run is FAIL-CLOSED: a row
   unsealable under the key pair is reported by id (never the secret),
   the healthy rows still re-seal, and the command exits non-zero.
   After the window, unset the PREVIOUS key — the E098 drift probe is
   the completion check (audit 2's M-02: the pre-P185 "re-seal lazily
   as users re-verify" story never completed for dormant users — the
   batch command is the completion mechanism).
3. **Device lockouts** (5 wrong codes / the escalating ladder: 15
   minutes → 1 hour → 24 hours → at the 10th lock the
   never-clearing 100-year cap) are per-device. The self-service
   exits: wait out the ladder window, or sign in with a recovery
   code. **The operator unlock (P209 / audit 2's R9-L2 — the owner
   who lost the recovery codes): `python manage.py
   mfa_unlock_totp_device --user <email-or-uuid>`** — the DRY-RUN
   default reports the device's ladder state and changes nothing;
   `--commit` clears `locked_until`/`lock_count`/`failed_attempts`
   (the next wrong code starts at rung #1 — the unlock is the
   RECOVERY, not a window shave) and lands the audited
   `MFA_DEVICE_OPERATOR_UNLOCK` row (the auth shape: entity
   `app_user`, the acting user's id — the row's `new_data` carries
   the account email + the cleared triple, never a secret). An
   unknown user exits non-zero; a user with no live device (or a
   revoked row) reports honestly and touches nothing. There is
   deliberately NO HTTP unlock surface — an attacker-reachable
   unlock endpoint is the opposite of the lock's purpose; the
   operator shell is the recovery channel (the gates:
   `tests/security/test_mfa_operator_unlock_p209.py`).
4. **Audit**: every enable/disable lands the `MFA_ENABLED` /
   `MFA_DISABLED` auth-shape rows on the trail; the totp tables' own
   trigger rows redact `secret` / `code_hash` from every payload.

### 12.10 The per-operation step-up + the breach-corpus posture (P137 / audit 2's H-02, the second leg)

The six sensitive seams answer the typed **403
`mfa_step_up_required`** to an MFA-enabled actor without a fresh
verification window — filing a GST return, **amending a filed return
(P179 / audit report 1's AUD-09: the fifth seam — the FILED→AMENDED
transition is irreversible, exactly the class the filing's own seam
guards)**, allocating a payment, the audit-log CSV export, a membership
role change, and **disabling MFA itself (P190 / audit report 1's
AUD-08: the sixth seam — the disarm is the one operation that strips
the very factor every other seam leans on, and a hijacked session plus
the password must not reach it; the password re-auth stays first [the
lockout counter moves on a wrong password whatever the window state],
then the factor-holding caller must ALSO hold the window [the ceremony
is the factor-possession proof]; the mfa-card UI renders the same
StepUpPrompt and re-fires; the privileged "unless another factor
remains" clause is satisfied by design — one factor per user, and the
window proves possession of the one being disabled)**. The refusal's own
body IS the disclosure (`{"ttl_seconds": 300, "scope": ...}`) — the
web's `StepUpPrompt` renders straight from it, the operator enters a
current authenticator code, POSTs
`/api/v1/auth/mfa/step-up/` (ratelimited at
`MFA_STEPUP_RATELIMIT_USER`, default 5/minute per user-or-IP), and
re-fires the original operation unchanged within the 5-minute window.

Operator notes:

1. **MFA stays opt-in**: an actor WITHOUT a confirmed device is
   untouched at every seam (the zero-regression contract, pinned by
   test) — the mandatory enforcement for privileged roles is the
   WebAuthn sprint's register (audit's own roadmap).
2. **The window semantics**: a fresh authenticator code stamps
   `core.totp_device.last_step_up_at`; every gate reads the stamp
   (`now - stamp <= 300s` passes; one second past refuses). A wrong
   step-up code increments the device's shared lockout counter (5
   wrong codes / 15 minutes — one failure budget, one doctrine with
   the login path).
3. **The breach-corpus posture** — screening is OFF by default: both
   `BREACH_PASSWORD_CORPUS_FILE` and `BREACH_EMAIL_CORPUS_FILE`
   default to empty (never a boot gate, never a login blocker — the
   availability doctrine). An operator with HIBP-style exports sets
   both knobs to the corpus files' paths:
   - the password corpus is **sha1-hex per line** (the HIBP export
     shape); a corpus-hit password is refused at registration AND at
     password-change (the `BreachCorpusPasswordValidator`, wired into
     `AUTH_PASSWORD_VALIDATORS`);
   - the email corpus is **sha256-hex of the trimmed-lowercased
     address per line**; a corpus-hit user logging in receives the
     one-time security-alert email (the once-stamp
     `core.app_user.breach_alerted_at` is the dedup), and the daily
     `sweep_breach_corpus` beat task catches up users who have not
     logged in since (seeded as `breach-corpus-sweep` by
     `scripts/seed_beat_tasks.py`).
4. **The corpus files are read-only inputs**: mount them (or their
   directory) read-only in the container/systemd unit; the readers
   cache by mtime — a refreshed corpus file takes effect on the next
   request without a restart. Comments (`#`) and blank lines are
   tolerated.
5. **Audit**: every step-up verification lands the `MFA_STEP_UP`
   auth-shape row; every delivered alert lands `BREACH_ALERT`.

### 12.11 The WebAuthn/passkey posture + the privileged-role doctrine (P139 / audit 2's H-02, the third leg)

The browser-credential second factor: a user with a registered passkey
signs in with password + the browser's WebAuthn ceremony (the typed
**401 `webauthn_required`** — the `mfa_required` mirror: AFTER the
password verdict, never an oracle), and the step-up window opens by
EITHER factor (the refusal's `details.factor` tells the client which
surface to render — the code input or the passkey button).

Operator notes:

1. **The posture knobs** (production MUST set both — dev/test default
   to `localhost:3000`):
   - `WEBAUTHN_RP_ID` — the passkey's scope (e.g.
     `app.ledgersg.example`); the browser only offers credentials
     bound to it;
   - `WEBAUTHN_ORIGIN` — the ceremony's clientData origin (e.g.
     `https://app.ledgersg.example`), pinned by the verifier.
   A mismatched pair refuses the ceremony typed
   (`webauthn_verification_failed`) — never a boot gate (no secret
   involved).
2. **The challenge lifecycle**: the server challenge ships in the
   same Fernet envelope as the TOTP secret (`MFA_ENCRYPTION_KEY`,
   §12.9) — single-use, 120s TTL, one outstanding per user (a fresh
   begin supersedes the predecessor of ANY kind).
3. **The login flow for a passkey user**: POST
   `/api/v1/auth/webauthn/login/begin/` with `{email, password}` (the
   password verdict first; ratelimited through
   `WEBAUTHN_RATELIMIT_IP`/`_USER`) → the assertion options JSON →
   the browser's `navigator.credentials.get` → POST
   `/api/v1/auth/webauthn/assertion/finish/` → the JWT pair + the
   session cookies (the login_view's own response shape).
4. **The privileged-role doctrine**: a member escalated into the
   privileged class (the seven control flags — manage-org /
   manage-users / approve / void / file / banking / export) must
   ALREADY carry a confirmed second factor (TOTP or passkey) — the
   typed `privileged_mfa_required` refusal at the role-grant seam.
   The invitation bootstrap is deliberately grandfathered (a
   brand-new user cannot have a second factor yet).
5. **The removal**: the passkey's removal (DELETE
   `/api/v1/auth/webauthn/<credential_id>/`) requires the password
   re-auth — a stolen access token alone cannot strip the factor
   (the TOTP deactivate's own mirror).
6. **Audit**: every registration lands the `MFA_PASSKEY_ADDED`
   auth-shape row; every removal lands `MFA_PASSKEY_REMOVED`; the
   webauthn step-up lands the same `MFA_STEP_UP` row as the totp
   path.

## 13. Updating an existing deployment

> **P244 — the rung ledger**: every apply script stamps
> `core.schema_rung_history` (the version + the live schema-file
> SHA-256 + the provenance); the `ledgersg.E111` system check
> compares the ledger's newest rung against the schema file's
> header at every boot/`manage.py check` — a drifted host answers
> the WARNING naming the apply script to run. The fresh-boot load
> seeds the row itself (the `FRESH-BOOT` checksum sentinel).

> **P266 — the object-set census gate (`ledgersg.E112`)**: beside the
> rung-ledger check, every boot additionally counts the domain
> schemas' tables and the RLS policies against the tree's census
> (48/157 at the P266 tree) — a host whose object set drifted (a
> manually-dropped table or policy) answers a WARNING naming the
> drift and the apply-path remedy (a drifted object set is a
> remediation posture, never a boot error; the census constants
> re-pin in-step on every census-moving schema rung).

> **P273 — the coverage declaration's UI-arm vocabulary honesty (an
> API behaviour row, no deployment change)**: the coverage position
> read's `return` block gains the ADDITIVE `status` member — the
> return's own lifecycle status, disclosed so the declaration form can
> gate on the immutable family (FILED/AMENDED/EXPIRED) the POST
> refuses with `coverage_period_filed` BEFORE the operator types
> (pre-P273 the operator filled the whole form and learned the refusal
> only at submit). The web CoverageDialog's declaration form gains
> the POST's own full vocabulary — the direction
> (INWARD/OUTWARD)/document-type (INVOICE/CREDIT_NOTE/DEBIT_NOTE)/
> supply-type (STANDARD_RATED/ZERO_RATED/EXEMPT/OUT_OF_SCOPE) selects,
> the exclusion reason required when OUT_OF_SCOPE (the A06 invariant's
> client-side mirror), the period-bounded date input, and the
> counterparty honest fallback (empty sends null — the backend's
> "Unknown counterparty"). The POST's own contract is UNCHANGED —
> every refusal family stands exactly as before. Operators upgrading
> from a pre-P273 host: no schema rung, no env knob, no migration —
> the additive read key and the web form ride the usual
> `git pull` + rebuild.

> **P272 — the coverage declaration write seam's evidence honesty (an
> API behaviour row, no deployment change)**: a JSON `null` in any of
> the InvoiceNow coverage declaration POST's five optional string
> fields (`document_ref`, `counterparty_name`, `counterparty_uen`,
> `evidence_ref`, `exclusion_reason`) now takes the ABSENT key's
> semantics — the pre-P272 `str(None)` coercion stored the literal
> string "None", which fabricated statutory evidence (an
> `evidence_ref: null` row read SUBMITTED), fabricated an exclusion
> (`exclusion_reason: null` read EXCLUDED and bypassed the OUT_OF_SCOPE
> reason requirement), and keyed rows on the ref "None". Now a null
> evidence reference stores NULL and the row reads DECLARED (the
> operator-assertion doctrine); the two typed refusals
> (`coverage_document_ref_required` on a null ref,
> `coverage_exclusion_reason_required` on an OUT_OF_SCOPE null reason)
> fire honestly. The web CoverageDialog's declaration form stops
> manufacturing the synthetic `DECLARED-{ref}` evidence string: it
> gains the operator's own document-date input (the pre-P272 form
> hardcoded today, which the P256 period-membership check refused for
> every past-period return) and an OPTIONAL IRAS submission-reference
> input — a declaration without a reference is the honest DECLARED
> status. Operators upgrading from a pre-P272 host: no schema rung,
> no env knob — the change is write-validation/UI-side only.

> **P271 — the coverage totals' status-vocabulary honesty (an API
> behaviour row, no deployment change)**: the InvoiceNow coverage GET's
> `totals` object gains the additive `declared` key — the count of rows
> whose `submitted_at` is set but whose `evidence_ref` is null (the
> P263 operator-assertion doctrine: a declaration of intent, never a
> statutory submission). Pre-P271 such a row fell into NO bucket and
> the totals read an all-zero dict over a covered document — the web
> dialog's green all-clear was FALSE over it. Now the five disjoint
> buckets (submitted + declared + pending + overdue + excluded) count
> every row exactly once; `never_submitted` keeps its never-ATTEMPTED
> semantics (PENDING + OVERDUE only). The web dialog renders the
> DECLARED badge + a styled chip, and its gap callout fires over both
> unevidenced populations (never-attempted AND declared-but-
> unevidenced). Operators upgrading from a pre-P271 host: no schema
> rung, no env knob — the change is read-side only.

> **P270 — the coverage reads' content honesty (an API behaviour row,
> no deployment change)**: the InvoiceNow coverage GET gains the NEW
> additive `stale_source_rows` key — the count of source-linked
> ledger rows whose materialised content no longer matches what the
> build would materialise from the source document's current content
> (the amounts, the document date, the return's filing-due basis,
> the document type — the drift that previously read a clean
> all-clear over stale rows; manual declarations are never stale by
> design, and the attempt-dependent channel/evidence fields are
> never compared). `activation.ledger_stale` now fires on ANY of
> the three figures (missing OR extra OR stale). The build itself
> is unchanged: a rebuild (the F5 compute seam) refreshes the rows.
> Operators upgrading from a pre-P270 host: no schema rung, no env
> knob — the change is read-side only.

> **P269 — the coverage missing read's identity honesty (an API
> behaviour row, no deployment change)**: the InvoiceNow coverage
> GET's `missing_source_rows` membership is now identity-exact — the
> (direction, ledger type, document ref) triple of the coverage
> ledger's own unique constraint, never the bare ref (the database
> enforces source-document uniqueness only per org + document type
> + number, so two documents of different types legitimately share
> a number; the pre-P269 read let one identity's row satisfy
> another's — the cross-type and cross-direction false-clean arms).
> A manual declaration occupying a document's exact identity triple
> still covers it (the preservation doctrine, unchanged).
> Operators upgrading from a pre-P269 host: no schema rung, no env
> knob — the change is read-side only.

> **P268 — the coverage staleness GET's basis + the additive extras
> key (an API behaviour row, no deployment change)**: the InvoiceNow
> coverage GET's `missing_source_rows` membership now follows the
> ledger build's own tax-point basis (the IRAS earlier-of rule; the
> pre-P268 read filtered `issue_date` alone — false-stale and
> false-clean reads), and the NEW additive `extra_source_rows` key
> reports the over-complete side (rows whose source document was
> deleted, voided, or basis-moved out; manual declarations never
> extras). `activation.ledger_stale` fires on either side. Operators
> upgrading from a pre-P268 host: no schema rung, no env knob — the
> change is read-side only.

> **P267 — the F7 filing-seam window gate (an API behaviour row, no
> deployment change)**: `POST /api/v1/{org_id}/gst/returns/{id}/file/`
> on an F7 whose source period's five-year correction window has
> closed now refuses the typed 400 `f7_correction_window_expired`
> (the same calendar-anniversary rule `amend_return` and
> `request_f7` carry — audit report 11's GST-04, "check both limits
> at submission"). Operators upgrading from a pre-P267 host: no
> schema rung, no env knob, no migration step — the gate is
> service-side; an F7 requested inside the window that has since
> passed its fifth anniversary is a statutory refusal (IRAS would
> refuse the correction), never a data-loss event. The corpus-claim
> honesty gate (the p233 family's g6 row) joins the suite's posture
> the same wave.

> **P266 — the operator's warning gates**: the backend test suite
> runs three shrink-only ratchets — `make -C apps/backend lint-mypy`
> (product type errors, pin 0) · `make -C apps/backend
> lint-mypy-tests` (the tests-tree pin) · and the NEW `make -C
> apps/backend warnings-ratchet` (the third-party warning count over
> the census family set, pinned shrink-only in
> `scripts/.warnings_baseline` — the naive-datetime fixture family
> the P266 wave swept is gone; the count may never grow).

> **P332 guard (mechanical, since v1.2.108):** the schema file now REFUSES to load over a database that already carries the LedgerSG schemas — the load aborts BEFORE the `DROP SCHEMA` block (`LEDGERSG: REFUSED …`, psql exit 3 under `ON_ERROR_STOP`) and nothing is touched. Pass `-v ledgersg_force_reload=1` only for a deliberate, data-destroying reload. Every documented load path in this guide targets a freshly created database and is unaffected; the §16/§17/§15c section re-grants are `sed`-extracted and never execute the file head.

> **⚠ NEVER re-run `psql -f database_schema.sql` against a LIVE
> database.** The file's §1 fresh-load path begins with
> `DROP SCHEMA IF EXISTS … CASCADE` ×7 (lines 78-84) — it is the
> FRESH-INSTALL file; applying it to `ledgersg_dev` (or any host with
> data) destroys every schema and every row. Upgrading a live host =
> the versioned RUNGS below (the idempotent blocks the schema's §13
> ladder section carries), nothing else. The full-file load is only
> for a fresh `test_ledgersg_dev` (disposable, re-seeded by the test
> suite) or a brand-new database (session 268's live lesson: an
> accidental full-file reload of the dev DB wiped the demo substrate;
> it was re-bootstrapped via
> `scripts/bootstrap_demo_substrate_session40.sh` and re-verified).

```bash
git pull
cd apps/backend && source .venv/bin/activate && pip install -e ".[dev]"
# schema changed? apply the versioned section from database_schema.sql (§4)
# to BOTH ledgersg_dev and test_ledgersg_dev — never re-load over live data
#   ≤ v1.0.2 → apply §16 (the NUMERIC(19,4) widening)
#   v1.1.0   → apply §17 (the RLS completion, v1.2.0)
#   v1.2.0   → apply §15c (the Django framework tables, v1.2.1)
#   v1.2.1   → apply the §15c v1.2.2 completion (django_session +
#              django_admin_log — only needed if you plan to enable
#              /admin/ via ENABLE_ADMIN; the API never touches them)
#   v1.2.2   → apply §18 (the scoped audit INSERT + SELECT policies,
#              v1.2.3 — the WITH CHECK (TRUE) forgery surface closed;
#              idempotent DROP+CREATE, see §4's verification query), then §19
#   v1.2.3   → apply §19 (the SECURITY DEFINER writer + the INSERT policy
#              drop, v1.2.4 — the full write-surface closure; the emission
#              layer calls audit.append_event through AuditEventLog.emit)
#   v1.2.4   → apply §20 (the email-token invitations, v1.2.5 —
#              core.email_invitation + the partial unique index + the
#              §17b RLS policy set; idempotent — safe to re-run on any
#              post-§17 host; P91 closed the ladder row the P89 sprint
#              never added)
#   v1.2.5   → apply v1.2.6 (P95 — the least-privilege set: the §15c
#              django_celery_beat tables [the beat container's
#              DatabaseScheduler reads them at boot], the §17
#              membership-based tenant-root SELECT policies [A04 —
#              deploy the middleware with it: the early user context;
#              schema + code ship together], the §11c full-header
#              immutability + the reversal-pair transition [A08], and
#              core.organisation.gst_dereg_date [A12] — every block is
#              idempotent; the policies are DROP+CREATE)
#   v1.2.6   → apply v1.2.7 (P96 — the exact-balance/audit-trail set:
#              journal.validate_balance's tolerance is GONE [A17 —
#              v_diff <> 0 raises; deploy create_entry with it: the
#              6990 FX rounding line ships in the same release; schema +
#              code ship together] and audit.append_event's emission
#              whitelist gains core.user_organisation +
#              core.email_invitation [A13 — the membership audit trail;
#              both are CREATE OR REPLACE, safe to re-run])
#   v1.2.7   → apply v1.2.8 (P99/A11 — the F5 Boxes 16-21 set: the six
#              gst.return columns [box16-21: the LVG pair, the derived
#              18/20 pair, the deferred-import pair] land via the
#              idempotent ALTER block, then the two status-gated CHECKs
#              chk_box18_net / chk_box20_total [DROP CONSTRAINT IF EXISTS
#              + ADD — safe to re-run; existing COMPUTED/FILED rows
#              whose box8 they disagree with are recomputed by the
#              service layer at their next transition, FILED rows are
#              the statutory record and are never rewritten] and the
#              gst.compute_f5_return INSERT writes the derived pair —
#              deploy the service layer with it: generate_f5 /
#              file_return write box18/box20 in the same release;
#              schema + code ship together)
#   v1.2.8   → apply v1.2.9 (P100/A18 — the number-at-approval set: the
#              ALTER block first renumbers legacy DRAFT fiscal rows to
#              their non-legal DRAFT-<hex12> references [their old
#              creation-time numbers were never legally issued — no
#              journal, no email PDF, no Peppol behind APPROVED; SENT
#              rows are left untouched — both SENT histories are lawful],
#              then adds chk_document_number_allocation [type-aware,
#              status-gated — DROP CONSTRAINT IF EXISTS + ADD, safe to
#              re-run]: a fiscal DRAFT must carry its reference, an
#              APPROVED/settled row must carry its legal number, SENT and
#              VOID accept either history; the sequence counters are NOT
#              rewound — historical gaps stay explainable as pre-v1.2.9
#              legacy — deploy the service layer with it:
#              create_document mints the reference, approve_document /
#              transition_status allocate the legal number before the
#              journal posting, and the payment allocator refuses a
#              reference-carrying SENT row [money settles only against
#              issued documents] in the same release; schema + code ship
#              together)
#   v1.2.9   → apply v1.2.10 (P101/A14 — the account-security set: the
#              three core.app_user columns land via the idempotent
#              ADD COLUMN IF NOT EXISTS block [failed_login_attempts,
#              locked_until, email_verified_at], the two capability
#              tables core.password_reset_token +
#              core.email_verification_token arrive CREATE IF NOT
#              EXISTS with their one-live-token partial unique indexes
#              and auth-namespace RLS, and the audit action vocabulary
#              gains PASSWORD_RESET / EMAIL_VERIFIED / ACCOUNT_LOCKED
#              [the event_log CHECK re-created with both legacy names on
#              the drop list — event_log_action_check AND
#              chk_event_log_action — the pre-v1.2.10 database carries
#              the engine-generated name; CREATE OR REPLACE append_event
#              admits the three on the auth shape] — deploy the service
#              layer with it: the lockout gate in login_user, the
#              reset/verify flows in auth_service, the four
#              /auth/password-reset/ + /auth/verify-email/ endpoints, and
#              the check_docker_health.py domain-object count moves 31 →
#              33 in the same release; schema + code ship together)
#   v1.2.10  → apply v1.2.11 (P102/M-03 — the PDPA set: the consent
#              table core.consent_record arrives CREATE IF NOT EXISTS
#              with the one-live-consent partial unique index
#              uq_consent_record_live [a fresh grant supersedes; a
#              withdrawal stamps] + the four org-scoped §21 RLS
#              policies; invoicing.contact gains do_not_contact and
#              core.role gains can_view_contact_pii [both idempotent
#              ADD COLUMN IF NOT EXISTS — the Viewer system seed flips
#              to FALSE: re-apply the §14a seed INSERT or UPDATE the
#              row]; the audit action vocabulary gains CONSENT_GRANT /
#              CONSENT_WITHDRAW / DATA_EXPORT / DATA_ERASE [the same
#              double-name drop-list re-ADD pattern] and
#              append_event's entity whitelist admits ('core',
#              'consent_record') + ('invoicing', 'contact'); the
#              SECURITY DEFINER core.purge_expired_pdpa_tokens is
#              granted to ledgersg_app — deploy the service layer with
#              it: the pdpa_service seam [the consent lifecycle, the
#              clearance probe, the subject-access export, the
#              retention-floor-aware erasure], the contact serializers'
#              masking + the masked-echo guard, and the
#              check_docker_health.py domain-object count moves 33 →
#              34 in the same release; schema + code ship together)
#   v1.2.11  → apply v1.2.12 (P103/M-06+M-07+M-08 — the reconciliation
#              set: NO new tables [the domain-object count stays 34,
#              check_docker_health.py unchanged]; the audit action
#              vocabulary gains PEPPOL_ACK [the same double-name
#              drop-list re-ADD pattern — the accumulated list now
#              carries the P103 word] and append_event's entity
#              whitelist admits ('gst', 'peppol_transmission_log')
#              [CREATE OR REPLACE append_event — the log's own
#              org-bearing row is the PEPPOL_ACK emission's org
#              source]; the §12 generator's dead organisation block +
#              §18's verbatim event_log repeat are REMOVED [pure DDL
#              hygiene — the end-state on a fresh load is IDENTICAL:
#              34 objects / 113 policies]; deploy the service layer
#              with it: the acknowledgement_service seam [the IRAS/MLR
#              ack ingest POST /peppol/acks/ + the exception queue GET
#              /peppol/exception-queue/], the sweep_ack_overdue beat
#              task [the fifth seed — re-run scripts/seed_beat_tasks.py
#              to add peppol-ack-sla-sweep], and the subject-access
#              export's integrity block [the SHA-256 digest anchored in
#              the DATA_EXPORT audit row]; schema + code ship together)
#   v1.2.12  → apply v1.2.13 (P104/A+B — the admin-unlock + breach-log
#              batch: the audit action vocabulary gains
#              ACCOUNT_UNLOCKED [the core.app_user auth shape, the P101
#              re-ADD pattern] + PDPA_BREACH_LOGGED/PDPA_BREACH_UPDATED
#              [on the breach row itself]; append_event's entity
#              whitelist admits ('core', 'pdpa_breach_log'); the ONE new
#              table core.pdpa_breach_log [the s26 record surface: the
#              discovery clock, the five s26A classes, the
#              significant-scale affected_count, the three-outcome s26B
#              assessment, the two duty stamps, the OPEN/ASSESSED/CLOSED
#              lifecycle; §17b-pattern RLS — the domain-object count
#              moves 34 → 35, the policy count 113 → 117, and
#              check_docker_health.py's EXPECTED_DOMAIN_OBJECTS moves
#              with it]; deploy the service layer with it: the
#              unlock_member_account seam [POST /orgs/{org}/members/
#              {membership}/unlock/ — the P101 lockout's operator
#              recourse] + the breach_log_service seam [POST /orgs/{org}/
#              pdpa/breach-log/ + GET + PATCH — the DPO-operator console]
#              + the roster's user_locked/user_locked_until fields;
#              schema + code ship together)
#   v1.2.13  → apply v1.2.14 (P106 — the audit-trail diff batch: NO new
#              tables, NO new policies [the counts stay 35 objects /
#              117 policies; check_docker_health.py's
#              EXPECTED_DOMAIN_OBJECTS unchanged — the P106 probe ADDS
#              the 117-policy pin and the app-role posture check]; the
#              append_event re-definition computes the changed-field
#              diff from its old/new payloads [CREATE OR REPLACE]; the
#              P106c block backfills changed_fields NULL → '{}' then
#              sets DEFAULT '{}' + NOT NULL [every statement idempotent —
#              the whole-file re-run is the documented path]; deploy
#              the service layer with it: the journal posting split
#              [RC lines post both GST sides with AP net-only; blocked
#              input tax capitalises into the expense cost — the
#              GL↔F5 reconciliation invariant], the F5 Box 13 RC
#              exclusion, the Peppol SGUEN participant-ID derivation,
#              and the journal serializer's EXACT balance contract;
#              schema + code ship together)
#   v1.2.14  → apply v1.2.15 (P107 — the breach-clock batch: NO new
#              tables, NO new policies [the counts stay 35 objects /
#              117 policies — check_docker_health.py's pins
#              unchanged]; core.pdpa_breach_log gains two nullable
#              columns — assessed_notifiable_at + pdpc_due_at [the
#              s26D(1) statutory deadline: notify the PDPC no later
#              than 3 calendar days after the assessment day; the
#              first-notifiable-wins stamp] through the P107
#              idempotent block [ADD COLUMN IF NOT EXISTS ×2 — a
#              re-run is a no-op]; deploy the service layer with it:
#              the breach_log_service clock stamp + the
#              clock_status read surface [NOT_RUNNING / NOTIFIED /
#              OVERDUE / DUE_IN_N_DAYS] + the pdpa-breach-clock-sweep
#              beat row + the audit-log CSV export [GET /orgs/{org}/
#              audit-log/export/ — the SHA-256-anchored governance
#              pack]; schema + code ship together)
#   v1.2.15  → apply v1.2.16 (P108 — the F5 statutory-truth batch: NO
#              new tables, NO new policies [the counts stay 35
#              objects / 117 policies — check_docker_health.py's pins
#              unchanged]; invoicing.document gains the nullable
#              tax_point_date [the IRAS earlier-of rule: invoice
#              issuance or payment receipt, whichever is EARLIER —
#              stamped at the issue date on approval; a pre-invoice
#              deposit payment moves it back to the payment date at
#              allocation; every F5 read aggregates on
#              COALESCE(tax_point_date, document_date) — the Python
#              get_f5_box_amounts AND the SQL function
#              gst.compute_f5_return both switch, CREATE OR REPLACE
#              re-installs the twin] through the P108 idempotent
#              block [ADD COLUMN IF NOT EXISTS + the UPDATE — both
#              no-ops on a re-run]; the TX-E seed's f5_purchase_box
#              drops 5 → NULL [IRAS: disallowed-expense purchases do
#              NOT enter Box 5 — the same UPDATE carries the fix to
#              existing hosts]; deploy the service layer with it: the
#              approve stamp + the allocate move + the serializer
#              surfaces [tax_point_date on the document detail,
#              net_gst_de_minimis + warnings on the F5 detail] + the
#              filing review gate [boxes payloads require the
#              REVIEWED transition first]; schema + code ship
#              together)
#   v1.2.16  → apply v1.2.17 (P109 — the partial-exemption
#              apportionment batch: NO new tables, NO new policies
#              [the counts stay 35 objects / 117 policies —
#              check_docker_health.py's pins unchanged]; gst.tax_code
#              gains is_residual_input_tax [the TX-RE split: residual
#              / mixed-use input tax, apportioned never claimed by
#              code] + the TX-RE SYSTEM seed row [org_id NULL —
#              Box 5 YES, Box 7 never by code; the guarded INSERT's
#              WHERE NOT EXISTS is the idempotence: NULL org_id rows
#              are distinct in PostgreSQL, so the UNIQUE constraint
#              cannot catch a duplicate]; gst.return gains the
#              attribution block [residual_input_tax,
#              apportionment_rate — the WHOLE percent per IRAS
#              e-Tax Guide "GST: Partial Exemption and Input Tax
#              Recovery" para 7.2, bounded 0..100 by
#              chk_apportionment_rate — apportioned_input_tax,
#              de_minimis_satisfied — the reg 28 flag, disclosure
#              only] through the P109 idempotent block [ADD COLUMN
#              IF NOT EXISTS ×5 + the guarded INSERT + the DO-block
#              constraint re-add — all no-ops on a re-run]; deploy
#              the service layer with it: the standard method in
#              BOTH F5 implementations [generate_f5 applies the
#              rate to Box 7 under the row lock;
#              gst.compute_f5_return re-installed CREATE OR REPLACE
#              carries the same seams — two truths, one basis] + the
#              detail serializer's apportionment block + the reg-28
#              warning + the reports-page F5 card; schema + code
#              ship together)
#   v1.2.17  → apply v1.2.18 (P110 — the fresh-boot ordering fix: NO
#              new tables, NO new policies, NO new columns [the
#              counts stay 35 objects / 117 policies — every pin
#              unchanged]; the P107 upgrade block's ALTER pair on
#              core.pdpa_breach_log is now to_regclass-GUARDED — the
#              table is created in the P104 end-of-file section, so
#              the unguarded ALTERs were a FORWARD REFERENCE that
#              aborted a fresh load under the Docker entrypoint's
#              ON_ERROR_STOP contract [reproduced live: exit 3 at
#              the ALTER, 30 of 35 objects, the initdb chain dead];
#              a fresh load skips the guarded block with a NOTICE
#              [the inline CREATE carries the pair], an existing
#              host re-running the block still gets its ALTERs — the
#              END-STATE IS IDENTICAL, an existing v1.2.17 host
#              needs NO action; the fix exists so a FRESH Docker
#              volume boots; schema + code ship together with the
#              P110 initdb/compose/orchestrator batch)
#   v1.2.18  → apply v1.2.19 (P111 — the prescribed-periods + F7/F8
#              + IGDS batch, R1-M-08: core.organisation gains
#              gst_prescribed_offset_months [SMALLINT NULL, CHECK
#              0-11 — the IRAS-assigned quarter anchor; NULL =
#              calendar-aligned, unchanged] + igds_approved [BOOLEAN
#              NOT NULL DEFAULT FALSE, CHECK igds_approved →
#              gst_registered]; the gst.return CHECKs chk_box18_net /
#              chk_box20_total become IGDS-aware [the derived
#              identity OR the all-zero blank — a NON-IGDS filer
#              leaves Boxes 18-21 blank, the fifteen-box general-filer
#              shape]; NO new tables, NO new policies [35/117
#              unchanged]; deploy the service layer with it:
#              create_return_periods' offset arithmetic [schema +
#              code ship together], generate_f5's IGDS gate, the F7
#              request path + the F8 final-return path + their
#              disclosure blocks)
#   v1.2.26  → apply v1.2.27 (P131 — the historical rate bands +
#              the period-lock override seam + the audit-coverage
#              banking/invoicing rung [audit 1's F-06 + audit 2's
#              M-03 + M-01's first ladder rung]: the six missing
#              positive-rate codes' historical bands [DS, IM, TX-E,
#              BL, RS, TX-RE — the 8% era 2023-01-01→2023-12-31 and
#              the 7% era 2007-07-01→2022-12-31, every row mirroring
#              its code's current-row semantics, through the guarded
#              INSERT…SELECT WHERE NOT EXISTS rung — the P109
#              idempotence pattern, a re-run is a no-op] land in BOTH
#              databases [a back-dated document on any positive-rate
#              code now resolves its historical rate — the P123
#              parity gate's extension pins the 16-band census];
#              the override's ticket gate + evidence pair:
#              core.enforce_gst_period_lock's override branch
#              requires the non-empty
#              ledgersg.period_lock_override_ticket GUC [an
#              unattributable override is refused fail-closed — the
#              operator contract is now the GUC PAIR], and the new
#              audit.period_lock_override_evidence() AFTER-trigger
#              pair on journal.line/journal.entry emits a dedicated
#              PERIOD_LOCK_OVERRIDE audit row for every override
#              write [org-anchored on the journal entry via
#              append_event's newly-whitelisted ('journal','entry');
#              the event_log action vocabulary gains the word via the
#              P101c double-name drop-list re-ADD; the NULL-safe IS
#              DISTINCT FROM guard — a bare <> 'on' comparison is NULL
#              when the GUC is unset and fell through, emitting a
#              bogus row on every ordinary journal write, caught live
#              by this sprint's own test matrix]; the four
#              banking/invoicing audit triggers [trg_audit_
#              bank_account / bank_transaction / payment_allocation /
#              document_attachment — DROP+CREATE, the P126 pattern]
#              extend the DB audit coverage 14 → 18 tables; NO new
#              tables, NO new policies [35/117 unchanged — seed DML +
#              triggers + one CHECK re-ADD + one function CREATE +
#              the whitelist CREATE OR REPLACE]; the gates:
#              tests/gst/test_historical_rate_bands_p131.py +
#              tests/security/test_period_lock_override_seam_p131.py
#              + tests/audit/test_trigger_coverage_p131.py)
#   v1.2.27  → apply v1.2.28 (P132 — the AP-secret rotation runbook +
#              the CSV companion disclosure + the emit classification
#              table + the audit-coverage core/gst rung [audit 2's
#              M-06 + M-07 + M-02 + M-01's second ladder rung]: the
#              SIX new audit triggers [trg_audit_app_user /
#              exchange_rate / document_sequence / organisation_setting
#              / threshold_snapshot / organisation_peppol_settings —
#              DROP+CREATE, the P126/P131 pattern] extend the DB audit
#              coverage 18 → 24 tables; the shared writer
#              audit.log_change() is CREATE OR REPLACE'd with TWO
#              extensions: the org-less fallback is NAME-GUARDED [only
#              core.organisation anchors its own id; every other
#              org-less table anchors NULL — app_user rows land with
#              org_id NULL, the pre-org LOGIN shape] and the app_user
#              payload is REDACTED [to_jsonb - 'password': the change
#              FACT rides changed_fields, the hash never lands in the
#              immutable trail; core.currency is EXCLUDED by design —
#              its CHAR(3) PK vs the entity_id UUID NOT NULL invariant
#              needs a deliberate design call, registered forward];
#              the §17g search_path PIN rides with the rung [the
#              re-created function keeps the M-6a pin — ALTER
#              FUNCTION … SET search_path, idempotent]; NO new tables,
#              NO new policies [35/117 unchanged — triggers + the
#              function CREATE OR REPLACE]; the app-level legs ship
#              with the same deploy: common/ap_crypto.py's dual-read
#              [AP_ENCRYPTION_KEY_PREVIOUS, the rotation window —
#              DEPLOYMENT §12.6] + the ledgersg.E097 boot gate in
#              production.py + the audit-log CSV export's companion
#              header [X-LedgerSG-Changed-Fields-From — the CSV body
#              stays byte-identical] + the four critical emit flips
#              [the PDPA / breach-log / email-invitation emissions —
#              the mutation and its audit row are atomic; DEPLOYMENT
#              §12.7 is the published emit classification]; the gates:
#              tests/audit/test_trigger_coverage_p132.py +
#              tests/security/test_ap_secret_rotation_p132.py +
#              tests/security/test_audit_log_export_companion_p132.py
#              + tests/audit/test_emit_classification_p132.py)
#   v1.2.31  → apply v1.2.32 (P137/P138 — the per-operation MFA
#              step-up + the breach-corpus screening [audit 2's H-02's
#              second leg, part 1; the P137 sprint planned in session
#              284, its tree lost to the sandbox reset, re-landed and
#              executed by session 286/P138]: columns + vocabulary
#              ONLY — the domain census is UNCHANGED at 37 objects /
#              123 policies / 32 covered tables; core.totp_device
#              gains last_step_up_at [the 5-minute re-verification
#              window's stamp — the GitHub-sudo pattern riding the
#              P136 TOTP core; set by the step-up verify, read by the
#              four seam gates: file_return / PaymentService.allocate /
#              the audit-log CSV export / change_member_role] +
#              core.app_user gains breach_alerted_at [the breach-alert
#              once-stamp — the login-path screen's dedup] + the audit
#              vocabulary's MFA_STEP_UP / BREACH_ALERT words [the
#              CHECK list + the append_event IN-list + the re-ADD
#              ladder; the applied rung re-creates append_event with
#              the extended gate] + the §P136 section's explicit
#              app-role GRANTs for the two totp tables [the session-284
#              live catch re-landed: a rung is self-contained
#              regardless of the applying role — rls_smoke caught the
#              serving role 500ing at the login seam when the one-shot
#              rung had landed the tables without ledgersg_app
#              privileges]; the app-level legs ship with the same
#              deploy: the mfa_service step_up / require_step_up pair +
#              the typed MfaStepUpRequired 403 [the refusal IS the
#              disclosure — details carry the TTL + the scope] + the
#              POST /auth/mfa/step-up/ endpoint [ratelimited through
#              the MFA_STEPUP_RATELIMIT_USER knob] + the four seam
#              gates + the breach_screening_service [the HIBP-shape
#              corpus readers + the mtime cache + the calm login
#              screen + the daily sweep_breach_corpus beat task] + the
#              BreachCorpusPasswordValidator [wired at
#              AUTH_PASSWORD_VALIDATORS position 5 — the
#              NIST-800-63B rejection at BOTH consumption sites] + the
#              security-alert email + the two corpus knobs
#              BREACH_PASSWORD_CORPUS_FILE / BREACH_EMAIL_CORPUS_FILE
#              [unset/missing = screening OFF — the availability
#              doctrine, DEPLOYMENT §12.10]; the rung's one-shot
#              application script is deliberately uncommitted [the
#              P133 convention]; the gates:
#              tests/security/test_mfa_step_up_p137.py +
#              tests/security/test_breach_screening_p137.py)
#   v1.2.30  → apply v1.2.31 (P136 — the MFA/TOTP core [audit 2's
#              H-02's first leg]: the TWO new tables —
#              core.totp_device + core.totp_recovery_code [the first
#              new TABLES since v1.2.10's token pair; the P133
#              token-artifact class: trg_audit_totp_device +
#              trg_audit_totp_recovery_code ride the rung, and the
#              shared writer's redaction list gains the two tables —
#              secret / code_hash, the Fernet envelope and the
#              hashes never land in the trail] + the §17-pattern RLS
#              [enable + force + the password_reset_token policy
#              shape] + the audit vocabulary's MFA_ENABLED /
#              MFA_DISABLED words [the CHECK list + the append_event
#              IN-list + the existing-DB re-ADD ladder blocks]; the
#              domain-object census 35 → 37, policies 117 → 123, the
#              covered-table census 30 → 32; the app-level legs ship
#              with the same deploy: common/mfa_crypto.py [the E097
#              mirror — seal/unseal under MFA_ENCRYPTION_KEY with the
#              MFA_ENCRYPTION_KEY_PREVIOUS dual-read rotation window]
#              + the ledgersg.E098 boot gate in production.py [an
#              invalid key, sealed-rows-with-no-key, and
#              rotation-drift each fail the boot] + the mfa_service
#              lifecycle + the login gate + the three /auth/mfa/
#              endpoints + the login serializer's optional totp_code;
#              the gates: tests/security/test_mfa_totp_p136.py + the
#              census pin updates in tests/audit/test_trigger_
#              coverage_p133.py + tests/security/test_breach_clock_
#              p107.py + tests/security/test_docker_backend_stack_
#              p110.py + tests/check_docker_health.py)
#   v1.2.29  → apply v1.2.30 (P134 — the request-transaction
#              guardrails [audit 1's F-05 executable half]: the TWO
#              role-level guards — ALTER ROLE ledgersg_app SET
#              statement_timeout = '30s'; ALTER ROLE ledgersg_app SET
#              idle_in_transaction_session_timeout = '60s' [the
#              rung rides at the schema file's end-of-file ladder
#              position, AFTER the P133 transient-trigger blocks — the
#              p110 fresh-boot ordering gate; the ALTER references NO
#              table and the role exists from the §15 grants block;
#              role-level SETs are connection defaults for the app
#              role ONLY — the dev `ledgersg` superuser and the test
#              suite are untouched]; the app-level legs ship with the
#              same deploy: the typed 409 refusal + the
#              acknowledge_filed_period flag [audit 1's F-01 option
#              (2) — common/exceptions.py::TaxPointFiledPeriodAckRequired
#              + the service gate + the three serializer surfaces +
#              the acknowledged audit marker] + the emit-metrics seam
#              [audit 2's M-02 rider — common/audit_metrics.py + the
#              emit wiring + the health endpoint's audit_emit block];
#              NO new tables, NO new policies [35/117 unchanged —
#              role-level guards only]; the gates:
#              tests/security/test_app_role_timeouts_p134.py +
#              tests/performance/test_pdf_route_time_budget_p134.py +
#              tests/banking/test_filed_period_ack_p134.py +
#              tests/core/test_audit_emit_metrics_p134.py)
#   v1.2.28  → apply v1.2.29 (P133 — the audit-coverage transient
#              security-artifact rung + the M-03 surface rider + the
#              CI hardening + the demo-image hardening [audit 2's
#              M-01's third ladder rung — THE LADDER'S CLOSE + M-03's
#              UI half + audit 1's F-08 + F-09]: the SIX new audit
#              triggers [trg_audit_email_invitation /
#              password_reset_token / email_verification_token /
#              consent_record / pdpa_breach_log /
#              peppol_transmission_log — DROP+CREATE, the
#              P126/P131/P132 pattern, riding AFTER the P104
#              end-of-file table blocks: the p110 fresh-boot
#              ordering gate caught the first placement live] extend
#              the DB audit coverage 24 → 30 tables; the shared
#              writer audit.log_change() is CREATE OR REPLACE'd with
#              the token_hash REDACTION [the three token-artifact
#              tables' payload pair drops the sha256 hex — the P97
#              envelope doctrine; the consumption/expiry FACTS ride
#              changed_fields; peppol_transmission_log.request_hash
#              is a payload DIGEST, not a credential — unredacted by
#              design]; THE LADDER'S CLOSE: the four deliberate
#              exclusions are named and pinned as the final design
#              posture [audit.event_log — the trail itself; core.
#              currency / coa.account_type / coa.account_sub_type —
#              the non-UUID PK static catalogues] — 30 of 34 domain
#              tables, the register CLOSED; NO new tables, NO new
#              policies [35/117 unchanged — triggers + the function
#              CREATE OR REPLACE + the inline search_path re-pin];
#              the app-level legs ship with the same deploy: the
#              settings page's PeriodLockOverrideCard + the
#              audit-log-card filter option [audit 2's M-03's UI
#              half — the PERIOD_LOCK_OVERRIDE evidence rows with
#              their tickets] + the CI workflow's permissions +
#              SHA pins [audit 1's F-08] + the demo image's
#              fail-closed DB_PASSWORD gate + psql -v quoting +
#              postgres-scoped trust [audit 1's F-09]; the gates:
#              tests/audit/test_trigger_coverage_p133.py +
#              tests/security/test_audit_override_filter_p133.py +
#              tests/security/test_ci_hardening_p133.py +
#              tests/security/test_demo_image_hardening_p133.py)
#   v1.2.25  → apply v1.2.26 (P126 — the audit-coverage extension
#              [audit 1's M-03]: the six audit triggers [coa.account,
#              gst.tax_code, core.fiscal_year, core.fiscal_period,
#              core.user_organisation, core.role] extend the DB audit
#              coverage from 8 to 14 tables — the same generic
#              SECURITY DEFINER audit.log_change(), each re-added via
#              DROP+CREATE [the §13 idempotence pattern]; PLUS the
#              service-side leg: AuditEventLog.emit gains
#              critical=True — a security-relevant emission that
#              cannot land is logged at ERROR and re-raised, so the
#              privileged mutation and its audit row are ATOMIC [the
#              membership audit helper passes it for every privileged
#              mutation]; NO new tables, NO new policies [35/117
#              unchanged — triggers only]; the gates:
#              tests/audit/test_trigger_coverage_p126.py +
#              tests/audit/test_emit_fail_closed_p126.py)
#   v1.2.24  → apply v1.2.25 (P125 — the SGD base-amount backfill
#              [audit 2's H-02 "backfilling history" leg]: the §13
#              ladder rung stamps base_line_amount / base_gst_amount /
#              base_total_amount for the unstamped lines on SGD
#              documents [the provably-correct 1.0 rate — line_amount
#              IS the SGD base; idempotent by construction — a
#              stamped row no longer matches the WHERE]; FX
#              documents' unstamped lines are deliberately NOT
#              stamped [the historical rate is unknowable post-hoc —
#              those rows stay governed by the legacy_fallback_rows
#              count + the P125 REVIEWED filing gate in
#              return_service.file_return]; NO new tables, NO new
#              policies [35/117 unchanged — data DML only]; the
#              gates: tests/gst/test_fallback_filing_gate_p125.py +
#              tests/gst/test_sgd_base_backfill_p125.py)
#   v1.2.23  → apply v1.2.24 (P123 — the tax-code catalogue
#              [audit 1's M-01]: the SQL seed becomes the SINGLE
#              source — the service's IRAS_TAX_CODES constant is
#              retired (get_system_tax_codes reads the system rows; the
#              reserved-code guard, the org-creation seed and the
#              IRAS-info accessor all read it); the seed INSERTs set
#              is_gst_charged + name EXPLICITLY (the blind DEFAULT
#              TRUE had landed on every system row and name was NULL
#              everywhere) + the idempotent per-code correction UPDATE
#              repairs existing hosts [a v1.2.23 host re-runs the
#              file; org-scoped copies untouched]; IM joins the system
#              catalogue; DS / ES33 / ESN33 / ME join as
#              vendor-verified additions [NetSuite's Singapore GST
#              implementation of the IRAS list; NG does not exist in
#              the sourced catalogue — NOT added, the audit's own
#              "Assumed pending confirmation" caveat holds]; the
#              parity gate tests/gst/test_tax_code_catalogue_parity_
#              p123.py pins the live DB against the literal 18-code
#              catalogue spec; 35/117 unchanged [seed DML only])
#   v1.2.22  → apply v1.2.23 (P122 — the known-role-password hardening
#              [audit 1's M-05]: the §15 block is UNCHANGED for existing
#              hosts (IF NOT EXISTS skips; no forced rotation — the
#              E096 boot guard is what catches an unrotated
#              production); the change ships in the schema file's §15
#              [NOLOGIN role creation + the psql --set=app_password=…
#              bootstrap seam], docker-compose.yml [POSTGRES_APP_
#              PASSWORD is now :?-required], backend_api_service_
#              docker.sh [the orchestrator mints a RANDOM app password
#              into .docker.env], and config/settings/production.py
#              [the ledgersg.E096 boot guard: a login probe with the
#              known placeholder fails the boot]; a FRESH bare-metal
#              host must pass the passwords at schema load: psql
#              --set=app_password=… --set=owner_password=… -f
#              database_schema.sql [absent variables leave the roles
#              NOLOGIN — fail-closed]; 35/117 unchanged [role DDL
#              only])
#   v1.2.21  → apply v1.2.22 (P121 — the period-lock DB trigger [audit
#              2's H-04, the registered P15 hardening item]: re-run the
#              idempotent §11f block in database_schema.sql on BOTH
#              databases — CREATE OR REPLACE FUNCTION
#              core.enforce_gst_period_lock() + the two DROP TRIGGER IF
#              EXISTS / CREATE TRIGGER attachments [journal.line BEFORE
#              INSERT OR UPDATE; journal.entry BEFORE INSERT OR UPDATE
#              OF entry_date, org_id] — so a writer that skips the
#              service guard can no longer back-post into a
#              FILED/AMENDED period; the privileged override seam is
#              the session GUC ledgersg.period_lock_override='on' [the
#              application layer never sets it]; ONE function + TWO
#              triggers, NO new tables/policies [35/117 unchanged];
#              deploy with the same release: the schema + the service
#              docstring land together)
#   v1.2.20  → apply v1.2.21 (P120 — the reverse-charge attribution
#              [audit 1 H-01] + the FX-fallback disclosure [audit 2
#              H-02]: re-run the idempotent P120 UPDATE block —
#              UPDATE gst.tax_code SET is_claimable = FALSE,
#              is_residual_input_tax = TRUE WHERE code = 'RS' AND
#              (is_claimable = TRUE OR is_residual_input_tax = FALSE)
#              — on BOTH databases [it re-seeds the system row AND
#              every org-scoped RS copy: the RC input tax is NEVER
#              claimable by code, it rides the P109 residual pool and
#              the standard method apportions the claim; the
#              self-charge Boxes 14/1/6 are UNCHANGED], then the
#              single idempotent ALTER — ALTER TABLE gst.return ADD
#              COLUMN IF NOT EXISTS legacy_fallback_rows INTEGER NOT
#              NULL DEFAULT 0 [the count of unstamped rows read via
#              the transaction-currency fallback, surfaced by the
#              detail serializer; disclosure only]; ONE new column,
#              NO new tables, NO new policies [35/117 unchanged];
#              deploy the service layer with it: the engine's
#              legacy_fallback_rows count + generate_f5's WARNING +
#              the serializer field ship in the same release — schema
#              + code together)
#   v1.2.19  → apply v1.2.20 (P119 — the statutory-record
#              DB-immutability layer, audit 1 H-02: re-run the §11e
#              block [idempotent — CREATE OR REPLACE + DROP TRIGGER
#              IF EXISTS] on BOTH databases, then the §15 REVOKE pair
#              [REVOKE DELETE ON gst.return, journal.entry FROM
#              ledgersg_app]; the four guards: gst.return FILED/
#              AMENDED rows are immutable except the amendment
#              transition [FILED→AMENDED + notes] and refuse direct
#              DELETEs [org-cascades pass via pg_trigger_depth],
#              journal.entry headers refuse direct deletes, posted
#              document lines are frozen [the FX base-stamp trio is
#              the exempted legitimate writer], the legal number is
#              frozen after approval [the DRAFT/SENT→APPROVED
#              allocation transition passes], and the gst.return
#              audit trigger gains DELETE coverage; NO new tables,
#              NO new columns, NO new policies [35/117 unchanged];
#              no code ships with it — the guards are backstops for
#              guards the service layer already carries)
cd ../web && npm install
npm run build:server       # cold build for production
node ../../scripts/prod-csp-smoke.js   # P16: the CSP/hydration smoke gate
# restart gunicorn / node / celery
```
#   v1.2.32  → apply v1.2.33 (P139 — the WebAuthn/passkey surface
#              [audit 2's H-02's third leg — the audit fix list's LAST
#              auth leg, "WebAuthn for approvers/admins"]: two NEW
#              tables + one column + two vocabulary words — the domain
#              census 37 -> 39 objects / 123 -> 129 policies / 32 ->
#              34 covered tables: core.webauthn_credential [the COSE
#              public key — PUBLIC by design, never sealed; the
#              sign_count monotonic counter — the clone-detection
#              doctrine; the revoke residue; one live row per
#              credential id, many per user] + core.webauthn_challenge
#              [the Fernet-SEALED server challenge under
#              MFA_ENCRYPTION_KEY — single-use, the 120s TTL, the
#              registration/login/step_up kinds; a fresh begin
#              supersedes the predecessor] + core.app_user.mfa_step_up_at
#              [the user-level step-up stamp — the P137 window opened
#              by EITHER factor; the totp device-row stamp kept] + the
#              audit vocabulary's MFA_PASSKEY_ADDED /
#              MFA_PASSKEY_REMOVED words [the CHECK list + the
#              append_event IN-list + the re-ADD ladders; the applied
#              rung re-creates log_change with the webauthn redaction +
#              append_event with the extended gate] + the explicit
#              app-role GRANTs for the two webauthn tables [the
#              self-contained-rung doctrine]; the app-level legs ship
#              with the same deploy: the webauthn_service [the register
#              pair + the login/assertion pairs + the password-re-auth'd
#              removal — the webauthn 3.0.1 verifier, never hand-rolled
#              CBOR] + the seven /auth/webauthn/ endpoints + the login
#              factor [a passkey-only user gets the typed
#              webauthn_required 401 — AFTER the password verdict, no
#              oracle; a confirmed TOTP device WINS the precedence] +
#              the step-up window via the passkey [the authenticated
#              assertion pair stamps the user row] + the mandatory
#              privileged-role enforcement [the seven control flags —
#              the privileged grant needs the target's confirmed
#              second factor; the typed privileged_mfa_required]; the
#              gates: tests/security/test_webauthn_p139.py +
#              tests/security/test_privileged_role_enforcement_p139.py)
#   v1.2.33  → apply v1.2.34 (P141 — the breach-alert FORCED-RESET
#              escalation [the P140 plan's §4 register row 1 — the
#              P138 breach-corpus screening's escalation half]:
#              COLUMN ONLY — the domain census is UNCHANGED at 39
#              objects / 129 policies / 34 covered tables: apply the
#              single idempotent ALTER — ALTER TABLE core.app_user
#              ADD COLUMN IF NOT EXISTS password_reset_required_at
#              TIMESTAMPTZ [+ its COMMENT] on BOTH databases; the
#              escalation stamp's semantics: NULL = no forced reset
#              demanded; non-NULL = every login is refused with the
#              typed password_reset_required until a password change
#              clears it [written by the breach-screening alert trio
#              — the login screen AND the daily sweep; cleared by
#              BOTH password-change paths — the reset token + the
#              settings change; NEVER by the operator unlock]; the
#              app-level legs ship with the same deploy: the login
#              gate in auth_service.login_user [AFTER the password
#              verdict — never an oracle, the lockout counter
#              untouched; BEFORE the second-factor gates — the
#              password itself is the suspect credential] + the two
#              clear sites [confirm_password_reset +
#              change_password] + the web login page's
#              password_reset_required branch [the escalation copy
#              routing to the forgot-password link] + THE DOCKER
#              CENSUS-COHERENCE REPAIR [this session's own live find:
#              docker-initdb/02-test-db.sh's fail-closed EXPECTED
#              pair + tests/check_docker_health.py's constants sat
#              TWO RUNGS STALE at 37/123 while the live census moved
#              to 39/129 at P139 — a fresh container first-boot of
#              the current schema would ABORT in verify_or_die and
#              crash-loop on a CORRECTLY-loaded database; both
#              repaired to 39/129 + the new cross-cluster coherence
#              gate test_docker_backend_stack_p141.py closes the
#              drift class structurally]; the gates:
#              tests/security/test_forced_reset_p141.py +
#              tests/security/test_docker_backend_stack_p141.py)
#   v1.2.34  → apply v1.2.35 (P142 — the passkey PASSWORDLESS login
#              [the register's head]: CONSTRAINT ONLY — the domain
#              census is UNCHANGED at 39 objects / 129 policies / 34
#              covered tables: apply the idempotent constraint swap
#              on BOTH databases — ALTER TABLE
#              core.webauthn_challenge DROP CONSTRAINT IF EXISTS
#              webauthn_challenge_kind_check; ALTER TABLE
#              core.webauthn_challenge ADD CONSTRAINT
#              webauthn_challenge_kind_check CHECK (kind IN
#              ('registration', 'login', 'step_up',
#              'passwordless')) [the challenge row's newest kind —
#              minted by begin_passwordless, consumed by the shared
#              finish's login mint]; the app-level legs ship with
#              the same deploy: the passwordless begin endpoint
#              [POST /api/v1/auth/webauthn/passwordless/begin/ —
#              email only, the no-enumeration synthesized options for
#              unknown emails / inactive accounts / passkey-less
#              users, the login_user gate family at the begin] + the
#              WEBAUTHN LOGIN-PATH GATE REPAIR [this session's own
#              live find: begin_login re-verified the password
#              through authenticate() DIRECTLY — never login_user's
#              gate family — so the P101 lockout and the P141
#              forced-reset escalation were BYPASSABLE through the
#              direct passkey two-factor path; the gates now ride
#              begin_login + the breach-screen rider now fires at
#              finish_assertion's login mint] + the web login page's
#              "Use a passkey instead" alternate submit; the gates:
#              tests/security/test_passwordless_login_p142.py +
#              tests/security/test_webauthn_login_gates_p142.py)

#   v1.2.35  → apply v1.2.36 (P147 — the MFA write-policy rung
#              [audit report _3's F-07]: POLICY-EXPRESSION ONLY —
#              the domain census is UNCHANGED at 39 objects / 129
#              policies / 34 covered tables: on BOTH databases run
#              the eight ALTER POLICY statements (totp_device,
#              totp_recovery_code, webauthn_credential,
#              webauthn_challenge — INSERT + UPDATE each) gaining
#              "AND core.current_user_id() = user_id" on the write
#              half [the idempotent ladder rung is in
#              database_schema.sql before the VERSION CHANGELOG];
#              the app-level leg ships with the same deploy: the
#              P147 enrollment/passkey re-auth quartet [the four
#              arming seams require the password re-auth — the
#              shared lockout-aware verifier, the deactivate
#              mirror])

#   v1.2.36  → apply v1.2.37 (P148 — the SQL-twin alignment rung
#              [audit report _3's F-06]): FUNCTION-BODY ONLY — the
#              census is UNCHANGED at 39 objects / 129 policies / 34
#              covered tables: re-run gst.compute_f5_return's CREATE
#              OR REPLACE from database_schema.sql on BOTH databases
#              (the whole function body is idempotent). The aligned
#              seams: the legacy fallback, the positive status list,
#              the P95 RC deemed-supply into Boxes 1/6, Box 13's
#              mapped-lines join, Box 9 manual-only, the P145
#              RC-excluded apportionment basis, and the recompute
#              idempotence (the prior COMPUTED row is replaced).
#   v1.2.37  → apply v1.2.38 (P149 — the payment + sid-bound step-up
#              rung [COLUMN-ONLY, the census UNCHANGED at 39 objects /
#              129 policies / 34 covered tables]): ALTER TABLE
#              gst.return ADD COLUMN IF NOT EXISTS (paid_at TIMESTAMPTZ,
#              payment_amount NUMERIC(19,4), payment_reference
#              VARCHAR(100)) + ALTER TABLE core.app_user ADD COLUMN
#              IF NOT EXISTS mfa_step_up_sid VARCHAR(32) — both
#              idempotent (run once on each host's postgres database);
#              then re-run the trigger function
#              gst.prevent_filed_return_mutation's CREATE OR REPLACE
#              (the payment arm: the one-shot settlement write is the
#              second sanctioned post-filing mutation). Leg A: the
#              payment evidence on the FILED statutory record
#              (one-shot; the lifecycle status never mutated by a
#              payment). Leg B: the step-up window is
#              session-lineage-bound (the sid claim, minted per login,
#              preserved by rotation) — the device-row stamp retired
#              from the gate; sid-less tokens fail closed.
#   v1.2.38  → apply v1.2.39 (P150 — the privileged-seam MFA
#              enforcement rung [audit 2's H-01; COLUMN-ONLY, the
#              census UNCHANGED at 39 objects / 129 policies / 34
#              covered tables]): ALTER TABLE core.app_user ADD COLUMN
#              IF NOT EXISTS mfa_enrolment_deadline TIMESTAMPTZ;
#              then run the rung's grandfather UPDATE (every
#              factor-less privileged member — the seven CONTROL
#              flags — gets the 14-day enrolment window stamped from
#              the upgrade moment; the enrolled and the unprivileged
#              are untouched). Both statements are idempotent (run
#              once on each host's postgres database). The semantics:
#              the factor-less privileged actor no longer passes the
#              sensitive seams silently — within the 14-day window
#              the seams pass (the countdown), past it the typed
#              mfa_enrolment_required 403 carries the enrolment
#              remedy; the unprivileged creation tier keeps the
#              opt-in contract; the step-up-with-factor path (the
#              P149 sid-bound window) is UNCHANGED.
#   v1.2.39  → apply v1.2.40 (P151 — the structured filing declaration
#              rung [audit 2's H-02 short-term + M-02; COLUMN-ONLY +
#              the FUNCTION-BODY rider, the census UNCHANGED at 39
#              objects / 129 policies / 34 covered tables]):
#              ALTER TABLE gst."return" ADD COLUMN IF NOT EXISTS
#              filing_declaration JSONB; then re-apply the
#              prevent_filed_return_mutation trigger function (the
#              schema file's CREATE OR REPLACE — the amendment clause
#              gains filing_declaration to its sanctioned set). Both
#              statements are idempotent (run once on each host's
#              postgres database). The semantics: the FILED transition
#              now writes the structured declaration (the 21 boxes as
#              filed, the computed snapshot with its SHA-256, the
#              overrides/amendments arrays, the myTax confirmation);
#              the pre-rung FILED rows stay NULL (the honest state —
#              their amendments keep the notes-only trail).
#   v1.2.40  → apply v1.2.41 (P152 — the DNC-check evidence rung
#              [audit 2's H-03; COLUMN-ONLY + a CONSTRAINT rider, the
#              census UNCHANGED at 39 objects / 129 policies / 34
#              covered tables]): ALTER TABLE invoicing."contact"
#              ADD COLUMN IF NOT EXISTS dnc_attestation JSONB; then
#              re-apply the audit.event_log action CHECK (the
#              drop+re-add form — the vocabulary gains the
#              DNC_CHECK_RECORDED word; see the v1.2.41 rung section
#              for the full word list). Both statements are
#              idempotent (run once on each host's postgres
#              database). The semantics: the REGISTRY channels (SMS,
#              PHONE — the DNC Registry covers Singapore telephone
#              numbers; EMAIL is not registry-checkable and keeps the
#              consent + unsubscribe regime) require a FRESH
#              dnc_attestation (30 days) before the marketing
#              clearance clears; the write path is the
#              can_manage_org-gated POST /invoicing/contacts/{id}/
#              dnc-check/ with a P96 audit row.
#   v1.2.41  → apply v1.2.42 (P156 — the partial-exemption completion
#              rung [audit 1's M-09; COLUMN-ONLY + a FUNCTION-ONLY
#              rider, the census UNCHANGED at 39 objects / 129
#              policies / 34 covered tables]):
#              ALTER TABLE gst.tax_code ADD COLUMN IF NOT EXISTS
#              is_reg33_exempt BOOLEAN NOT NULL DEFAULT FALSE;
#              ALTER TABLE gst."return" ADD COLUMN IF NOT EXISTS
#              exempt_reg33_supplies NUMERIC(19,4) NOT NULL DEFAULT 0;
#              ALTER TABLE gst."return" ADD COLUMN IF NOT EXISTS
#              exempt_incidental_supplies NUMERIC(19,4) NOT NULL DEFAULT 0;
#              ALTER TABLE gst."return" ADD COLUMN IF NOT EXISTS
#              reg35_test_satisfied BOOLEAN NOT NULL DEFAULT FALSE;
#              UPDATE gst.tax_code SET is_reg33_exempt = TRUE WHERE
#              code = 'ES33' (the idempotent seed mark); then
#              re-apply the SQL twin
#              (gst.compute_f5_return — CREATE OR REPLACE with the
#              new p_incidental_exempt parameter) and DROP the stale
#              3-arg overload: DROP FUNCTION IF EXISTS
#              gst.compute_f5_return(UUID, DATE, DATE) — a CREATE OR
#              REPLACE with a DIFFERENT signature creates an OVERLOAD
#              and the pre-P156 body would keep winning old-arity
#              calls. All statements are idempotent (run once on
#              each host's postgres database). The semantics: the
#              reg-33 exempt value rides the apportionment NUMERATOR
#              when the Regulation 35 Test passes (IRAS guide paras
#              4.1-4.2 + 7.1(d)(i)); the operator's reg 29(3)
#              self-assessed incidental declaration (CanFileGST-gated
#              POST /gst/returns/{id}/incidental-exempt/) leaves the
#              DENOMINATOR; the longer-period adjustment proposal
#              (GET /gst/returns/{id}/lpa-proposal/) recomputes the
#              tax year per paras 8.9-8.10.
#   v1.2.46  → apply v1.2.47 (P178 — the Box 13 statutory CHECK rung
#              [audit 1's M-08 residual leg; CONSTRAINT-ONLY, the
#              census UNCHANGED at 39 objects / 129 policies / 34
#              covered tables]): re-run the schema file's P178 DO-
#              block (idempotent — PostgreSQL has no ADD CONSTRAINT
#              IF NOT EXISTS; the duplicate_object handler is the
#              idempotence, the P104 precedent) —
#              gst.return gains chk_box13_nonnegative: CHECK
#              (status NOT IN ('FILED','AMENDED') OR
#              box13_total_revenue >= 0). The FILED/AMENDED record is
#              the statutory record of what was transcribed to myTax
#              (IRAS accepts no negative Box 13); the P146 service
#              gates already refuse the negative position at the
#              statutory boundary — the CHECK is the belt-and-braces
#              pin (a future service regression, a migrations drift,
#              or a manual psql session cannot file a negative Box
#              13). DRAFT/COMPUTED/REVIEWED rows keep the honest
#              negative computed position the filing boundary refuses
#              (the compute path is untouched). Probe before applying
#              (both live DBs verified: ZERO negative box13 rows).
#              Apply as the schema-loading SUPERUSER (the §13 role
#              rule).
#   v1.2.47  → apply v1.2.48 (P182 — the registration monitor's
#              statutory-basis rung [audit 2's H-02, ADR-P182;
#              ADDITIVE-ONLY, the census UNCHANGED at 39 objects /
#              129 policies / 34 covered tables]): re-run the
#              idempotent ALTER on BOTH databases — ALTER TABLE
#              gst.threshold_snapshot ADD COLUMN IF NOT EXISTS
#              statutory_cy_revenue NUMERIC(12,4) NOT NULL DEFAULT 0,
#              ADD COLUMN IF NOT EXISTS forecast_amount NUMERIC(12,4
#              — the two statutory-evidence columns: the completed
#              calendar-year taxable turnover basis (capital-asset
#              sales excluded, the strict > S$1M IRAS retrospective
#              test, the CRITICAL driver) and the operator-declared
#              evidenced forecast that drove the WARNING level (NULL
#              when none; the declaration itself rides the P157
#              policy key gst_registration_forecast in
#              core.organisation_setting). The service layer
#              (turnover_monitor_service + the org_policy_service
#              forecast key + the views) ships in the same release —
#              schema + code together. The gates:
#              tests/gst/test_turnover_monitor_statutory_p182.py.
#   v1.2.48  → apply v1.2.49 (P183 — the F5 Box-13 P&L-sourcing rung
#              [audit 2's H-03 + audit 1's AUD-06, ADR-P183;
#              ADDITIVE-ONLY, the census UNCHANGED at 39 objects /
#              129 policies / 34 covered tables]): re-run the
#              idempotent ALTER on BOTH databases — ALTER TABLE
#              gst."return" ADD COLUMN IF NOT EXISTS
#              box13_document_basis NUMERIC(19,4) NOT NULL DEFAULT 0,
#              ADD COLUMN IF NOT EXISTS box13_gl_variance
#              NUMERIC(19,4) NOT NULL DEFAULT 0 — the two disclosed
#              reconciliation columns (the pre-P183 document-sum basis
#              + the GL-figure variance; a non-zero variance WARNs
#              through the P120 legacy_fallback_rows pattern). Box
#              13's own figure moves to the P&L basis (the GL journal
#              read on REVENUE-typed accounts, base_credit -
#              base_debit, entry_date within the F5 window — the IRAS
#              exclusions ride the COA: the type-7 OTHER_INCOME family
#              and the asset/liability families never feed it); the
#              supply-side boxes (1-8, 14) are UNCHANGED. Also re-run
#              the schema file's gst.compute_f5_return CREATE OR
#              REPLACE block (the twin's Box-13 read + the two new
#              INSERT columns) — the service layer + the twin ship in
#              the same release, schema + code together. The gates:
#              tests/gst/test_box13_gl_sourcing_p183.py.
#   v1.2.50  → apply v1.2.51 (P186 — the filing-reminder outbox rung
#   v1.2.56  → apply v1.2.57 (P198 — the passkey-arm probe-ladder rung
#              [the M-2 twin, P194's own forward row: "the
#              webauthn_required login-gate oracle (the M-2 twin on
#              the passkey arm — registered here, out of that wave's
#              scope)"; ADD COLUMN ONLY — the census HOLDS at
#              42/141]): re-run the idempotent P198 block from the
#              schema file on BOTH databases — three ALTER TABLE
#              core.webauthn_credential ADD COLUMN IF NOT EXISTS
#              (failed_attempts INTEGER NOT NULL DEFAULT 0,
#              locked_until TIMESTAMPTZ, lock_count INTEGER NOT NULL
#              DEFAULT 0 — the v1.2.54 totp_device ladder columns
#              mirrored verbatim) + the three COMMENT ON COLUMN
#              rows. The service layer (the probe charge + the
#              all-locked typed webauthn_locked gate + the finish's
#              presented-credential gate + the success reset + the
#              reports-page pagination consumer half) ships in the
#              same release — schema + code together. NO new policy,
#              NO trigger change, NO index. The gates:
#              tests/security/test_webauthn_probe_ladder_rung_p198.py.
#   v1.2.58  → apply v1.2.59 (P202 — the scope-stamped step-up-window
#              rung [report 7's R5-I2, the P201 forward register's
#              first actionable row; ADD COLUMN ONLY — the census
#              HOLDS at 42/141, the v1.2.54/v1.2.57 precedents]):
#              re-run the idempotent P202 block from the schema file
#              on BOTH databases — ALTER TABLE core.app_user ADD
#              COLUMN IF NOT EXISTS mfa_step_up_scope VARCHAR(32) +
#              the COMMENT ON COLUMN row. The window key gains its
#              third member: the scope the ceremony was opened FOR.
#              Both factor arms (the TOTP confirm + the webauthn
#              step-up finish) accept the optional registry-
#              validated scope; the gate's coverage rule — a window
#              covers its OWN scope plus every NON-stamped scope, and
#              the two crown jewels (filing / role_grants) demand a
#              window stamped for themselves. A NULL stamp (a
#              pre-change row, an unstamped ceremony) keeps the
#              shared model for ordinary scopes and re-steps-up for
#              the stamped pair — fail-closed, additive,
#              non-breaking. The gates:
#              tests/security/test_step_up_scope_stamp_p202.py.
#   v1.2.59  → apply v1.2.60 (P203 — the RC/OVR regime rung [the
#              ADR-P202 execution contract; ADD COLUMN ONLY ×2 — the
#              census HOLDS at 42/141, the ADD-COLUMN precedents]):
#              re-run the idempotent P203 block from the schema file
#              on BOTH databases — ALTER TABLE core.organisation ADD
#              COLUMN IF NOT EXISTS gst_registration_regime
#              VARCHAR(16) NOT NULL DEFAULT 'NONE' + the CHECK
#              (organisation_gst_registration_regime_check) + the
#              COMMENT, and ALTER TABLE invoicing.document ADD COLUMN
#              IF NOT EXISTS supply_class VARCHAR(16) NOT NULL
#              DEFAULT 'STANDARD' + the CHECK
#              (invoice_document_supply_class_check) + the COMMENT.
#              The organisation gains the registration-regime
#              vocabulary (NONE/DOMESTIC/RC/OVR — the ADR §2's own
#              four words) and the document gains the supply-class
#              vocabulary (STANDARD/IMPORTED_SERVICE/IMPORTED_LVG/
#              REMOTE_SERVICE/LVG — the two assessables' flags at the
#              document grain). The gates:
#              tests/core/test_regime_vocabularies_p203.py +
#              tests/gst/test_rc_ovr_regime_p203.py.
#   v1.2.69  → apply v1.2.70 (P227 — the fresh-eyes-audit rung
#              [this session's own findings, validated at source + on
#              the live DBs; FUNCTION-BODY ONLY — no new tables/
#              columns/constraints/policies, the census HOLDS at
#              42/141]): on BOTH databases re-apply the §11c
#              journal.prevent_mutation body (CREATE OR REPLACE — the
#              posting_txid immutability arm: a NON-NULL posting_txid
#              may never change, closing the app-role re-stamp hole
#              that defeated the v1.2.69 seal; the NULL-allowance arm
#              keeps the fresh-load backfill legal) + the
#              gst.compute_f5_return body (CREATE OR REPLACE — the
#              OOS SELECT INTO moved ABOVE the variance assignment:
#              the pre-v1.2.70 order computed the variance while
#              v_box13_out_of_scope was still 0, dead code that read
#              OOS revenue as UNEXPLAINED; the tc.is_output filter
#              drops from the OOS sum — the Python document-side
#              definition is the one truth). The third arm is
#              FILE-ORDER ONLY (no database action): the v1.2.68
#              rung block's seal_line_insert + trigger DDL removed —
#              on the newest-first changelog ladder a fresh
#              top-to-bottom load executed the older clock body LAST
#              and silently clobbered the v1.2.69 txid seal (the
#              CRITICAL fresh-load find, reproduced on a scratch
#              load; the canonical definition lives in the v1.2.69
#              block alone). The gates:
#              tests/security/test_schema_ladder_order_p227.py +
#              tests/security/test_posting_txid_immutability_p227.py
#              + the p148 twin rows (the pin flip + the pure-OS +
#              mis-coded rows).
#   v1.2.82  → apply v1.2.82 (P242 — the re-baseline index rider
#              [the register-closure epoch's fresh-eyes audit:
#              docs/Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md
#              §2 RB1, proven by execution; ADR-P242:
#              docs/REMEDIATION_PLAN_2026-12-17_P242.md]: the ONE
#              LIVE RECORD invariant's own DB backstop — the partial
#              unique index uq_filing_break_glass_one_active ON
#              core.filing_break_glass (org_id) WHERE status =
#              'ACTIVE' (the audit's live probe landed TWO ACTIVE
#              rows for one org on the unfixed tree; the genuine
#              create-race now converts to the typed
#              break_glass_already_active, never a 500; the
#              EXPIRED flip and the REVOKED cancellation leave the
#              predicate — the P241 re-emergency journey
#              byte-unchanged). The census HOLDS 45/150 — an index
#              adds NEITHER a table NOR a policy (the first
#              census-HOLD rung with an object change since P204).
#              The canonical body + the re-application: the §P242
#              rung section, scripts/apply_p242_rung.py. The gates:
#              tests/core/test_break_glass_backstop_p242.py +
#              tests/security/test_breach_flag_cutoff_p242.py (the
#              rider's family + the RB2 breach-flag cutoff rows —
#              the seventh lifecycle event; the service-side fix
#              rides the same wave).
#   v1.2.80  → apply v1.2.80 (P241 — the sole-filer break-glass
#              record rung [M07-deeper, the register's next row:
#              LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09, the
#              four reports' filing-governance finding;
#              ADR-P241]: the NEW core.filing_break_glass (the
#              EXPLICIT, time-limited, expiring, audited,
#              operator-reviewed emergency grant — reason required,
#              status ACTIVE/EXPIRED/REVOKED, the 7-day window, the
#              independent-review stamps) + the NEW
#              core.expire_stale_filing_break_glass() ORG-SCOPED
#              SECURITY DEFINER sweeper (the P144 read-only
#              doctrine: the GET position read computes the
#              effective state and writes nothing; EXECUTE for the
#              app role alone) + THREE org-scoped §17b policies
#              (SELECT/INSERT/UPDATE — NO DELETE, immutable
#              emergency evidence) + the audit vocabulary's FOUR
#              lifecycle words (FILING_BREAK_GLASS_CREATED / _USED /
#              _REVIEWED / _REVOKED at every action-CHECK site) +
#              the append_event whitelist's
#              ('core','filing_break_glass') — the census MOVES
#              44/147 → 45/150 (the register's third object move).
#              The canonical bodies + the rung re-application:
#              the §P241 rung section, scripts/apply_p241_rung.py.
#              The gates:
#              tests/core/test_filing_break_glass_p241.py
#              + the p103/p207 in-step pins + the corpus repin
#              scripts/p241_repin_corpus.py.
#   v1.2.81  → apply v1.2.81 (P242 — the re-baseline index rider:
#              the uq_filing_break_glass_one_active partial unique
#              index. The canonical bodies + the apply path:
#              scripts/apply_p242_rung.py.
#   v1.2.82  → apply v1.2.82 (P243 — the five-report validation
#              riders: the token_version epoch column, the settlement
#              request_hash + the reversal index, the UEN sweeper's
#              SKIP LOCKED, the journal min-lines trigger. The apply
#              path: scripts/apply_p243_rung.py (env-parameterized).
#   v1.2.87  → apply v1.2.87 (P253 — the TOTP future-window availability
#              rung: ADD COLUMN ONLY — core.totp_device.skipped_window_start,
#              the ONE-SHOT availability exception's state; the census HOLDS
#              48/157. The apply path: scripts/apply_p253_rung.py
#              (env-parameterized, idempotent).
#   v1.2.88  → apply v1.2.88 (P264 — the PR-merge rung: §P264a the coverage
#              provenance — gst.invoicenow_coverage_document.is_manual + the
#              backfill + the ck_coverage_exclusion_has_reason + the
#              ck_coverage_gst_only_standard CHECKs + the
#              coverage_guard_manual_evidence immutability trigger; §P264b
#              the bank import identity — the two partial unique indexes
#              uq_bank_txn_external_identity + uq_bank_txn_reference_identity
#              (two namespaces, org_id included). The census HOLDS 48/157.
#              The apply path: scripts/apply_p264_rung.py (env-parameterized,
#              idempotent — the pre-flight queries + the postcondition
#              probes + the rung-versioned stamp).
#   v1.2.91  → apply v1.2.91 (P275 — the BUILD-side rung: the coverage
#              row's persisted content identity — gst.invoicenow_coverage_document
#              gains content_checksum CHAR(16) + build_version VARCHAR(12)
#              (ADD COLUMN IF NOT EXISTS, idempotent on held volumes) and the
#              manual-evidence ONE-SHOT upgrade carve-out rewrites
#              gst.coverage_guard_manual_evidence (a manual row's
#   v1.2.103 → apply v1.2.103 (P310 — the apportionment provenance rung,
#              docs/REMEDIATION_PLAN_2026-12-26_P310.md §1 Wave C:
#              journal.entry.source_type's CHECK gains
#              'GST_APPORTIONMENT' (the 15th value) — the honest
#              provenance for the filing seam's statutory adjustment
#              entry (the F5 apportionment grows Box 7 with no GL
#              counterpart, report 4/5's H-02/H-03 row, r4 verified
#              live: ledger 180 vs Box 7 264.60 — the apportioned
#              residual never re-classed in the GL; the filing seam
#              now posts Dr 1600 / Cr the residual pool's expense
#              accounts pro-rata, largest-remainder to the exact
#              total; the amendment seam posts its reversal). The
#              CHECK move changes neither object nor policy count —
#              the census HOLDS 48/158 (the p294/p295 precedent).
#   v1.2.105 → apply v1.2.105 (P324 — the filing-evidence integrity
#              rung, docs/REMEDIATION_PLAN_2026-12-29_P324.md §1 Wave A:
#              the 2026-12-28 audit report 5's N-2 —
#              gst."return".computed_boxes_snapshot JSONB (the immutable
#              full-21-box compute-time snapshot) +
#              gst."return".review_evidence JSONB (the per-box
#              review-stage override records), both nullable ADD COLUMN
#              IF NOT EXISTS. NULL = a pre-rung row (the declaration's
#              row-at-filing fallback + the snapshot_source disclosure
#              — the P151 NULL-declaration tolerance doctrine). The
#              census HOLDS 48/158. The apply path: the schema file's
#              inline forms (a fresh load carries the columns + the
#              seed row directly) or scripts/apply_p324_rung.py (the
#              P325/Wave A live-volume applier — the extraction-guarded
#              ADD COLUMN pair + the postconditions on both columns +
#              the ledger stamp; landed after the populated-upgrade
#              drill DRIFTED live — the rung had shipped without an
#              applier, so the applier-chain replay missed the columns
#              a populated volume's P324 code writes).
#   v1.2.109 → apply v1.2.109 (P336 — the five-reports rung,
#              docs/REMEDIATION_PLAN_2026-12-31_P336.md §1 Wave C: the outbox
#              kind CHECK widening (MFA_ENABLED / MFA_PASSKEY_ADDED), the audit
#              schema's default-privilege INSERT REVOKE, the FILED→AMENDED
#              append-only arm on gst.prevent_filed_return_mutation, the
#              live-first core.claim_webauthn_credential, the compute-snapshot
#              immutability trigger, the 1.2.90/1.2.91 ledger labels.
#              Census-blind — the census HOLDS 48/158. The apply path: a fresh
#              load (the rung block at the file's end) or
#              scripts/apply_p336_rung.py (the live-volume applier — the shared
#              pre-flight gate per database, the block extracted from the schema
#              file at run time, the ledger stamp through _stamp_schema_rung.py).
#   v1.2.108 → apply v1.2.108 (P332 — the posture rung,
#              docs/REMEDIATION_PLAN_2026-12-30_P332.md §1 B: the 2026-12-29
#              audit report 4's S-1 + S-5 — core.organisation.chk_igds_evidence
#              (shipped NOT VALID by the P221 grandfathering) is VALIDATED and
#              the dead table-level INSERT grant of ledgersg_app on
#              audit.event_log is REVOKED (both writers are SECURITY DEFINER).
#              Census-blind — the census HOLDS 48/158. The apply path: the
#              schema file's own §13 DO block (a fresh load) or
#              scripts/apply_p332_rung.py (the live-volume applier — the
#              idempotent VALIDATE + REVOKE + the two postconditions + the
#              ledger stamp). The same revision lands the schema file's
#              populated-database GUARD at its head (r4's S-4): a load over a
#              database that already carries the LedgerSG schemas REFUSES
#              unless -v ledgersg_force_reload=1 — see the NEVER note below).
#   v1.2.107 → apply v1.2.107 (P331 — the audit auth-shape vocabulary rung,
#              docs/REMEDIATION_PLAN_2026-12-30_P331.md §1 A: the 2026-12-29
#              audit report 4's L-06 — audit.append_event's OWN core.app_user
#              whitelist lagged the chk_event_log_action CHECK vocabulary, so
#              the MFA consume path's RECOVERY_CODE_USED emission was refused
#              42501 and dropped on the fail-open leg; the rung re-creates the
#              function with the word joined (a FUNCTION-BODY move — census
#              HOLDS 48/158). The apply path: the schema file itself (a fresh
#              load) or scripts/apply_p331_rung.py (the live-volume applier —
#              it extracts the schema file's LAST append_event definition
#              verbatim, the p274 single-source doctrine, + the prosrc
#              postcondition + the ledger stamp); the drill chain ends at it).
#   v1.2.106 → apply v1.2.106 (P325 — the statutory-retention rung,
#              docs/REMEDIATION_PLAN_2026-12-29_P325.md §1 Wave C: the
#              2026-12-28 audit report 5's L-4 classification — the
#              FIVE statutory-evidence org FKs move CASCADE → RESTRICT
#              (core.consent_record, core.pdpa_breach_log,
#              core.filing_break_glass, core.uen_claim,
#              gst.reminder_delivery — the PDPA consent evidence, the
#              breach log, the break-glass audit trail, the UEN claim
#              evidence, the statutory reminder delivery log), each
#              with the ORM PROTECT mirror (the collector never
#              deletes the evidence rows); the thirteen
#              cascade-intended config/workspace tables keep the
#              cascade by the documented classification (the
#              downstream NO ACTION web — journal lines → accounts,
#              journal entries → fiscal periods — already refuses the
#              deletion for any org with history). Five FK-action
#              moves are census-blind — the census HOLDS 48/158. The
#              apply path: the schema file's inline DO block (a fresh
#              load) or scripts/apply_p325_rung.py (the live-volume
#              applier — the five idempotent FK moves + the
#              postconditions + the ledger stamp).
#   v1.2.104 → apply v1.2.104 (P318 — the fresh-boot ledger-seed rung,
#              docs/REMEDIATION_PLAN_2026-12-27_P318.md §1 D: the
#              2026-12-27 audit report 3's L-01 — the block commented
#              "the v1.2.102 fresh-boot seed" INSERTed 1.2.103, so a
#              fresh boot's rung ledger skipped the 1.2.102 row
#              entirely while an upgraded volume carried it. The rung
#              inserts the 1.2.102 FRESH-BOOT row in its own
#              convention block ahead of the 1.2.103 row + the
#              1.2.104 FRESH-BOOT row (the file's OWN header rung
#              lands with the sentinel checksum — the convention). A
#              seed-row insert moves neither the object nor the
#              policy count — the census HOLDS 48/158. The apply
#              path: the schema file's inline forms (the fresh load;
#              the seed rows are ON CONFLICT DO NOTHING — idempotent
#              on held volumes) or the stamper's re-run.
#              The apply path: scripts/apply_p310_rung.py (both DBs;
#              era-gated with the pre-flight — a volume whose ledger
#              already carries the rung answers the typed no-op) or
#              the schema file's inline forms (the fresh load).
#   v1.2.101 → apply v1.2.101 (P295 — the recovery-completion rung,
#              docs/REMEDIATION_PLAN_2026-12-23_P295.md §1 Wave D:
#              the PARTIAL unique index uq_event_log_recovery_completes
#              on audit.event_log ((new_data ->> 'completes')) WHERE
#              action = 'RETENTION_PURGE_RECOVERED' — the DB-level
#              idempotency for the retention-purge recovery row (the
#              register's standing row since P289: the check-then-emit
#              guard's both-racers-check-before-either-commits
#              residual, closed at the DB layer; the emit side catches
#              the unique violation as the already-claimed idempotent
#              outcome). The census HOLDS 48/158. The apply path:
#              scripts/apply_p295_rung.py (both DBs; the rung counts
#              existing duplicates first — zero creates the index,
#              more answers the duplicate-evidence NOTICE and skips:
#              never deletes a statutory audit row to land a
#              constraint) or the schema file's inline forms (the
#              fresh load).
#   v1.2.100 → apply v1.2.100 (P294 — the payment-retention rung,
#              docs/REMEDIATION_PLAN_2026-12-23_P294.md §1 Wave D:
#              banking.payment's org FK CASCADE → RESTRICT — report 5's
#              L-01 OPEN half (the journal.entry twin went RESTRICT at
#              v1.2.98; the statutory payment record never reads as
#              org-delete-cascadable; no code path deletes orgs). The
#              census HOLDS 48/158. The apply path:
#              scripts/apply_p294_rung.py (both DBs; the DO block drops
#              whatever org FK the volume carries and re-adds RESTRICT,
#              with the orphan NOT VALID fallback — never deletes a
#              statutory row to land the constraint) or the schema
#              file's inline forms (the fresh load).
#   v1.2.99  → apply v1.2.99 (P288 — the recovery-audit rung,
#              docs/REMEDIATION_PLAN_2026-12-22_P288.md §1 Wave A9:
#              audit.event_log's chk_event_log_action CHECK re-derives
#              with RETENTION_PURGE_RECOVERED — the --verify recovery
#              arm's own action word. The P287 two-phase purge's
#              resumable-publish recovery completed archives with NO
#              audit row (the P126 doctrine violated); every completed
#              recovery now lands its own CRITICAL audit row (the emit
#              and the filesystem publish ride ONE transaction — an
#              audit outage prevents the publish, a publish failure
#              rolls the emit back). The census HOLDS 48/158 (a
#              CHECK-constraint word moves no table, no policy). The
#              apply path: scripts/apply_p288_rung.py (both DBs) or
#              the schema file's inline forms (the fresh load).
#   v1.2.98  → apply v1.2.98 (P286 — the registered rung family,
#              docs/REMEDIATION_PLAN_2026-12-22_P286.md: the six
#              auth-table DELETE REVOKEs — core.totp_device,
#              totp_recovery_code, webauthn_credential,
#              webauthn_challenge, password_reset_token,
#              email_verification_token (the least-privilege answer to
#              report 5's H-04 extension — no code path deletes them;
#              tokens consume via used-shaped flags, devices revoke
#              softly); the one-default partial unique index
#              uq_user_organisation_one_default (user_id) WHERE
#              is_default (report 4's F-M01 schema half — the P285/C3
#              demotion made structural; a held volume's legacy
#              multi-default rows are adjudicated all-but-newest before
#              the index builds); journal.entry's org FK CASCADE →
#              RESTRICT (report 5's registered L-01 — the immutable GL
#              never reads as org-delete-cascadable; a dirty volume's
#              orphaned rows fall back to NOT VALID — forward-enforced,
#              never deleted to make a constraint land). The census
#              HOLDS 48/158. The apply path:
#              scripts/apply_p286_rung.py (both DBs) or the schema
#              file's inline forms (the fresh load).
#   v1.2.97  → apply v1.2.97 (P285 — the RLS purge rung, reports 5's
#              M-01/M-02 + 6's H03: the coverage DELETE policy
#              rls_delete_invoicenow_coverage (the app role's rebuild
#              sweep becomes REAL under FORCE RLS; a manual declaration
#              stays append-only to the serving role); the three
#              AUTHORISED-PURGE guards gain the ledgersg_retention role
#              gate alongside the app.retention_purge GUC (settable by
#              any session; the role is the operator's own) + the
#              floor/hold checks on every child guard + the SGT civil
#              date basis (never now()::date); the ledgersg_retention
#              operator role is provisioned with narrow DELETE grants
#              on the retention families. The census MOVES 48/157 →
#              48/158 (one DELETE policy). The apply path:
#              scripts/apply_p285_rung.py (both DBs) or the schema
#              file's inline forms (the fresh load).
#   v1.2.96  → apply v1.2.96 (P282 — the retention-floor rung,
#              LSG26-M05's ledger-families arm: gst."return" gains
#              retention_until DATE (DERIVED by the
#              trg_return_retention_stamp trigger — period_end + 5
#              years, never writable) + legal_hold BOOLEAN (the
#              owner's hold); the statutory guard gains the
#              AUTHORISED-PURGE arm (past the floor, not held, the
#              purge command's session setting) + the retention-
#              METADATA arm; the allocation/coverage child guards
#              gain the purge carve-out; the audit action vocabulary
#              grows the three RETENTION_* words at every CHECK
#              site). The census HOLDS 48/157. The apply path:
#              scripts/apply_p282_rung.py (both DBs) or the schema
#              file's inline forms (the fresh load).
#   v1.2.95  → apply v1.2.95 (P281 — the component-composition
#              rung: the coverage document gains the eight per-family
#              amount columns component_{sr,zr,es,os}_{net,gst}
#              NUMERIC(19,4) NULL — the composition preserved for the
#              operator's resolution; the unified identity scan
#              writes them through the build's own desired/diff
#              machinery). The census HOLDS 48/157. The apply path:
#              scripts/apply_p281_rung.py (both DBs) or the schema
#              file's inline forms (the fresh load).
#   v1.2.94  → apply v1.2.94 (P280 — the review-marker rung: the
#              classification honesty, report 2's LSG26-M03 — the
#              coverage supply_type column widens VARCHAR(16)→(24)
#              and its CHECK admits MIXED_REVIEW_REQUIRED +
#              UNKNOWN_REVIEW_REQUIRED (the build's honest verdict
#              for 2+ component families / absent evidence);
#              ck_coverage_gst_only_standard admits MIXED as a
#              GST-carrying class). The census HOLDS 48/157. The
#              apply path: scripts/apply_p280_rung.py (both DBs) or
#              the schema file's inline forms (the fresh load).
#   v1.2.93  → apply v1.2.93 (P279 — the supersession rung: the
#              manual coverage declaration's controlled correction —
#              declaration_status ACTIVE|SUPERSEDED + the
#              supersedes_declaration_id chain + the reason/at/by
#              columns; the P264 unique key narrows to ACTIVE rows
#              (the partial unique index); the manual-evidence
#              guard's THIRD carve-out — the one-shot supersession
#              flip, every other column frozen; the position reads
#              use only the effective successor). The census HOLDS
#              48/157. The apply path:
#              scripts/apply_p279_rung.py (both DBs, the pre-flight +
#              the stamp) or the schema file's inline columns + the
#              partial-unique statement (the plain fresh-load for a
#              new host).
#   v1.2.92  → apply v1.2.92 (P278 — the retention rung: TEN FKs flip
#              ON DELETE CASCADE → ON DELETE RESTRICT on the statutory
#              evidence chain — gst."return"(org_id),
#              invoicing.document(org_id), the transmission log's
#              org_id+document_id, retained_asset's org_id+return_id,
#              settlement_allocation's org_id+return_id, the coverage
#              document's org_id+gst_return_id — an org with live
#              statutory records refuses deletion, the IRAS five-year
#              retention doctrine). The census HOLDS 48/157 (a
#              constraint DROP/ADD moves no table, no policy). The
#              apply path: scripts/apply_p278_rung.py (both DBs, the
#              pre-flight + the stamp) or the §P278a standalone block
#              in the schema file's tail (psql -f on the RUNG v1.2.92
#              section, or the plain fresh-load for a new host).
#              evidence_ref/submitted_at may fill from NULL exactly once; the
#              DELETE arm narrows to MANUAL rows — the build's own deletion
#              policy owns the source-linked rows). The census HOLDS 48/157.
#              The apply path: the schema file's tail carries the rung's
#              standalone block (psql -f on the RUNG v1.2.92 section, or the
#              plain fresh-load for a new host).
#   v1.2.90  → apply v1.2.90 (P274 — the attribution-freeze rung:
#              TRIGGER-BODY-ONLY — the allocation trigger's fast path freezes
#              the attribution tuple (linked_at/linked_by immutable once ANY
#              linked_* FK is attached) and audit.append_event's default-org
#              resolution gains ORDER BY accepted_at DESC, created_at DESC.
#              The census HOLDS 48/157. The apply path: P294/D4 correction —
#              the schema file's standalone §13 block re-applies ONLY
#              gst.enforce_allocation_append_only; the audit.append_event
#              ORDER BY repair rides scripts/apply_p274_rung.py (the §P274b
#              arm extracts the schema file's final append_event body and
#              re-applies it to held volumes, with the _VERIFY_ORDERED
#              postcondition). Run the apply script for the full v1.2.90
#              posture; the standalone block alone leaves the divergent
#              append_event writer in place.
#   v1.2.89  → apply v1.2.89 (P265 — the standing-register rung:
#              TRIGGER-BODY-ONLY — the allocation linkage re-pointing
#              guard: the P245 carve-out narrows to ATTACH-ONCE (each
#              linked_* column may fill from NULL exactly once and never
#              re-point or unlink). The census HOLDS 48/157. The apply
#              path: scripts/apply_p265_rung.py (env-parameterized,
#              idempotent — the postcondition body probe + the
#              rung-versioned stamp).
#   v1.2.86  → apply v1.2.86 (P251 — the logout access-token scoping
#              rung: the NEW core.session_revoke table, the sid-keyed
#              lineage revocation — the resource layer's typed 401
#              access_revoked beside the P243 tv epoch, the rotation's
#              cross-artifact fence, the sessions console's honesty;
#              the census MOVES 47/154 → 48/157. The apply path:
#              scripts/apply_p251_rung.py.)
#   v1.2.85  → apply v1.2.85 (P249 — the GST InvoiceNow coverage
#              ledger rung: the NEW gst.invoicenow_coverage_document
#              compliance ledger — BOTH directions, Peppol and
#              non-Peppol, the earlier-of deadline, the
#              computed-at-read status, the never-submitted
#              coverage; the census MOVES 46/151 → 47/154 (one
#              new gst table + its three RLS policies). The apply
#              path: scripts/apply_p249_rung.py.)
#   v1.2.84  → apply v1.2.84 (P245 — the settlement cash/GL
#              linkage rung: the linked-evidence column family on
#              gst.settlement_allocation + the at-most-one CHECK +
#              the three duplicate-reuse partial uniques + the
#              append-only trigger's linkage carve-out; the census
#              HOLDS 46/151. The apply path:
#              scripts/apply_p245_rung.py.)
#   v1.2.83  → apply v1.2.83 (P244 — the schema-rung ledger rung:
#              the NEW core.schema_rung_history migration ledger +
#              the E111 boot check; the census MOVES 45/150 → 46/151
#              (the NEW ledger table + its SELECT policy).
#              The apply path: scripts/apply_p244_rung.py (env-
#              parameterized, stamps the ledger row).
#   v1.2.79  → apply v1.2.79 (P240 — the claim-then-verify UEN
#              lifecycle rung [M06-deeper, the register's next row:
#              LSG11-M04 / LSG13-M04 / LSG14-M04 / LSG15-M08, the
#              four reports' global-UEN-uniqueness finding;
#              ADR-P240]: the NEW core.uen_claim (the reservation
#              lifecycle's own evidence trail — status PENDING/
#              VERIFIED/EXPIRED/RELEASED/TRANSFERRED, the expires_at
#              time-limited window, the supersedes_claim_id transfer
#              chain) + the NEW core.release_expired_uen_claims()
#              SECURITY DEFINER sweeper (the lazy expiry release —
#              the reservation IS the org row's uen, so the UNIQUE
#              and the neutral duplicate gate keep protecting by
#              construction) + the one-time deactivated-org sweep
#              (LSG11-M04's own live evidence) + THREE org-scoped
#              §17b policies (SELECT/INSERT/UPDATE — NO DELETE,
#              immutable lifecycle evidence) + the audit
#              vocabulary's THREE lifecycle words (UEN_CLAIM_
#              VERIFIED / UEN_CLAIM_TRANSFERRED / UEN_CLAIM_RELEASED
#              at every action-CHECK site) + the append_event
#              whitelist's ('core','uen_claim') — the census MOVES
#              43/144 → 44/147 (the register's second object move).
#              The canonical bodies + the rung re-application:
#              the §P240 rung section, scripts/apply_p240_rung.py.
#              The gates:
#              tests/core/test_uen_claim_lifecycle_p240.py
#              + the p103/p207 in-step pins + the corpus repin
#              [scripts/p240_repin_corpus.py]).
#   v1.2.78  → apply v1.2.78 (P239 — the settlement-allocation
#              ledger rung [M05-deeper, the register's recommended
#              next row: LSG11-M08 / LSG13-M02 / LSG14-M05 /
#              LSG15-M06, the four reports' one-shot pay seam;
#              ADR-P239]: the NEW append-only
#              gst.settlement_allocation (the idempotency UNIQUE
#              (return_id, idempotency_key) — the duplicate-retry
#              contract; PAYMENT/REFUND directions, POSTED/REVERSED
#              statuses, the reverses_allocation_id
#              controlled-correction link) + the NEW
#              gst.enforce_allocation_append_only trigger (DELETE
#              never applies; UPDATE is the POSTED→REVERSED flip
#              ONLY; the correction INSERT needs a POSTED same-return
#              target) + THREE org-scoped §17b policies (SELECT/
#              INSERT/UPDATE — NO DELETE, append-only) — the census
#              MOVES 42/141 → 43/144 (the first object move since
#              P197). The canonical bodies + the rung re-application:
#              the §P239 rung section, scripts/apply_p239_rung.py.
#              The gates:
#              tests/gst/test_settlement_allocation_ledger_p239.py
#              + the p103/p207 in-step pins + the corpus repin
#              [scripts/p239_repin_corpus.py]).
#   v1.2.77  → apply v1.2.77 (P236 — the journal-invariant backstop
#              rung [the four 2026-12-17 independent audit reports
#              reconciled + the session-477 fresh-eyes pass, validated
#              at source + live DB]: journal.validate_balance gains
#              the per-line base-vs-transaction consistency arm (base
#              = round(transaction x rate, 4)) + the per-currency
#              transaction-balance arm for non-base currencies (the
#              base group is exempt — the P96 FX rounding line is
#              one-sided there BY DESIGN); the NEW
#              journal.enforce_period_date_window BEFORE INSERT OR
#              UPDATE trigger ties entry_date to the fiscal period's
#              window; the NEW journal.force_posting_txid BEFORE
#              INSERT trigger coerces the posting lineage (the
#              backfill sentinel 0 becomes backfill-only); the END
#              banner re-pins + the ON_ERROR_STOP header lands. The
#              canonical bodies + the rung re-application stay
#              code-identical (§10d/§10d-ext-a/§10d-ext-b, the P235
#              rung section, scripts/apply_p236_rung.py); the census
#              HOLDS 42/141 — trigger bodies move no count. The
#              gates: tests/security/test_journal_db_invariants_p236.py
#              + tests/invariants/test_reporting_base_basis_p236.py +
#              the p228 ladder-census rows).
#   v1.2.76  → apply v1.2.76 (P235 — the tombstone-backstop rung
#              [the session-475 fresh-eyes audit over the P234
#              changes, validated at source + live DB]: the §11e
#              immutability trigger's EXPIRED terminality — the
#              DELETE arm's guard widens with the tombstone's own
#              message + the NEW UPDATE arm refuses
#              OLD.status = 'EXPIRED' outright (the retired row
#              never recomputes, never extends, never files, never
#              declares, never pays; the retirement write itself is
#              untouched — the guard reads OLD; the successor mint
#              is an INSERT). The three bodies in step (§11e, the
#              P235 rung section, scripts/apply_p235_rung.py);
#              the census HOLDS 42/141 — a trigger body moves no
#              count. The gates:
#              tests/security/test_tombstone_backstop_p235.py +
#              tests/gst/test_tombstone_seams_p235.py).
#   v1.2.75  → NO RUNG (P234 — the remedy-truth and env-parity
#              wave [the session-473 fresh-eyes audit over
#              the P233 changes]: service-copy + catch-
#              narrowing + env-seam wiring + the pin/docs
#              family — the schema file and BOTH databases
#              stay at v1.2.75; the census HOLDS 42/141).
#   v1.2.74  → apply v1.2.75 (P233 — the terminality-and-truth
#              rung [the session-471 fresh-eyes audit over the
#              P232 changes, validated at source; the trigger's
#              evidence-append clause hardens from the LIKE
#              prefix test to the LITERAL prefix test, the
#              census HOLDS at 42/141]): on BOTH databases
#              run the idempotent rung (the §11e immutability
#              trigger's AMENDED-row evidence clause — a
#              wildcard character inside the historical notes
#              can no longer admit a rewrite of the append-
#              only evidence trail; the NULL-to-text
#              introduction stays sanctioned as the zero-
#              length prefix — the service stamp's own
#              zero-notes shape). The standing tool:
#              scripts/apply_p233_rung.py (the apply_p232
#              precedent; the verify pass prints "the literal-
#              prefix clause present, the LIKE form retired"
#              on each database). The gates: tests/gst/
#              test_expired_terminality_p233.py (4 rows) +
#              tests/gst/test_f8_segment_repairs_p233.py
#              (10 rows).
#   v1.2.73  → apply v1.2.74 (P232 — the F8-creation-route rung [the
#              register's head statutory item LSG9-M04 + the
#              P231-regression repairs, validated at source session
#              469; the trigger's evidence-append clause + the status
#              widening + the FK dedup, the census HOLDS at 42/141;
#              the design record:
#              docs/ADR-P232-F8-creation-route.md]): on BOTH
#              databases run the idempotent rung (the §11e
#              immutability trigger gains its THIRD sanctioned write
#              — the APPEND-ONLY AMENDED-row evidence clause [the
#              amend-then-F7 lifecycle's filing died as an unhandled
#              500 post-P231]; gst."return".status gains 'EXPIRED'
#              [the F7 request tombstone — the CHECK widening]; the
#              auto-named inline FK on source_return_id is dropped if
#              a pre-P232 fresh load created it [the named
#              fk_gst_return_source_return is the sole constraint]).
#              The standing tool: scripts/apply_p232_rung.py (the
#              apply_p231 precedent; the verify pass prints
#              "evidence-append clause, widened CHECK, sole named FK"
#              on each database). The gates: tests/gst/
#              test_f8_creation_route_p232.py (13 rows) +
#              tests/gst/test_f7_repairs_p232.py (11 rows).
#   v1.2.72  → apply v1.2.73 (P231 — the F7-supersession rung [the
#              register's first statutory redesign; LSG9-M03,
#              validated at source session 467; THREE ADDITIVE
#              COLUMNS + ONE CONSTRAINT SWAP, the census HOLDS at
#              42/141; the design record:
#              docs/ADR-P231-F7-supersession.md]): on BOTH
#              databases run the idempotent rung
#              (gst."return" gains source_return_id UUID +
#              requested_at TIMESTAMPTZ + revision_no INTEGER — the
#              F7 amendment-request lifecycle's lineage triple; the
#              table-level UNIQUE(org_id, return_type,
#              period_start, period_end) is DROPPED and replaced by
#              the two partial uniques: uq_gst_return_f5_f8_period
#              [the old F5/F8 semantics exactly] +
#              uq_gst_return_f7_active [ONE ACTIVE F7 per period,
#              unlimited historical — the successive-supersession
#              contract]; the guarded FK fk_gst_return_source_return).
#              The standing tool: scripts/apply_p231_rung.py (the
#              apply_p229 precedent; the verify pass prints
#              "3 columns, 2 partial uniques, 0 old constraint" on
#              each database). The gates: tests/gst/
#              test_f7_supersession_p231.py (15 rows) +
#              tests/security/test_seam_hardening_p231.py (4 rows).
#   v1.2.71  → apply v1.2.72 (P229 — the register-retirement rung [the
#              session 463 findings X1/X2, validated at source + on
#              the live DBs; ONE ADDITIVE COLUMN + GRANT EDITS, the
#              census HOLDS at 42/141]): on BOTH databases run the
#              idempotent ALTER (core.app_user gains
#              access_revoked_before TIMESTAMPTZ NOT NULL DEFAULT
#              '1970-01-01 00:00:00+00' — the resource-layer
#              revocation cutoff; the four security-lifecycle events
#              [the MFA arm/disarm, the password change, the
#              email-token reset] now kill the outstanding ACCESS
#              tokens too, not just the refresh rotation;
#              CORSJWTAuthentication.get_user refuses a token whose
#              iat names a second strictly before the stamp whole
#              second [floored — a same-second mint survives, the
#              sub-second residual; the 401 code access_revoked]) +
#              the four §15 REVOKEs (no DELETE on core.app_user — no
#              runtime delete path exists; core.currency /
#              coa.account_type / coa.account_sub_type read-only to
#              ledgersg_app). The standing tool:
#              scripts/apply_p229_rung.py (the apply_p228 precedent).
#              The gates: tests/security/
#              test_access_revocation_p229.py (12 rows) +
#              tests/security/test_reference_table_grants_p229.py
#              (6 rows).
#   v1.2.70  → apply v1.2.71 (P228 — the P227-residuals rung [the
#              session 461 fresh-eyes findings, validated at source +
#              on the live DBs; ONE ADDITIVE COLUMN + FUNCTION-BODY
#              EDITS, the census HOLDS at 42/141]): on BOTH
#              databases run the idempotent ALTER (gst."return"
#              gains box13_out_of_scope NUMERIC(19,4) NOT NULL
#              DEFAULT 0 — the STORED out-of-scope figure; the P227
#              read-time derivation was FALSE on legacy pre-P183
#              rows [the v1.2.49 rung added the basis/variance pair
#              as DEFAULT 0 with no backfill, so a legacy row derived
#              its ENTIRE revenue as out-of-scope, and the legacy/
#              computed-pure-OS shapes are stored-identical]) + the
#              re-apply of the gst.compute_f5_return body (CREATE OR
#              REPLACE — the INSERT column list gains
#              box13_out_of_scope, and the five dead apportionment
#              subtractions of v_rc_value from the pre-RC v_box1 are
#              REMOVED [the variable is always 0 at that point — the
#              RC deemed-supply joins Box 1 AFTER the apportionment
#              block; numerically identity-preserving, pinned by the
#              p148 rate-50 row]). The standing tool:
#              scripts/apply_p228_rung.py (the extract-and-apply
#              twin precedent). The gates:
#              tests/gst/test_oos_stored_disclosure_p228.py +
#              tests/invariants/test_twin_rc_exclusion_p228.py +
#              tests/security/test_schema_ladder_census_p228.py.
#   v1.2.68  → apply v1.2.69 (P226 — the P224-doctrine-completion rung
#              [the 2026-12-16 reports 1+2: LSG9-M01/LSG9-M02 +
#              LSG10-M02/LSG10-M03, validated live by report 2 and at
#              source; ADDITIVE + data-inert — the census HOLDS at
#              42/141; constraints, columns, triggers and privileges
#              are not policies]): on BOTH databases run the v1.2.69
#              block from the schema file — core.fiscal_year UNIQUE
#              (id, org_id) + journal.entry composite FK
#              (fiscal_year_id, org_id) [the N1 cross-tenant-year
#              probe], core.fiscal_period UNIQUE (id, fiscal_year_id) +
#              journal.entry composite FK (fiscal_period_id,
#              fiscal_year_id) [the N2 wrong-year-pairing probe], the
#              journal.entry.posting_txid column (BIGINT NOT NULL
#              DEFAULT txid_current(); legacy rows backfill the
#              sentinel 0 — never appendable) + the REWRITTEN
#              journal.seal_line_insert (the same-transaction lineage:
#              a line may only join an entry whose posting_txid EQUALS
#              txid_current() — the N4 interleaving + the N5
#              future-posted_at probes refused by IDENTITY), and the
#              definer EXECUTE hygiene (REVOKE FROM PUBLIC + explicit
#              GRANT TO ledgersg_app on the seven SECURITY DEFINER
#              functions — audit.append_event NEVER carried the app
#              grant: the revoke-alone would have broken the
#              app-role audit writer); then re-apply the SQL twin
#              gst.compute_f5_return (CREATE OR REPLACE — the
#              box13_out_of_scope known-reconciling-item basis). The
#              gates: tests/security/test_journal_year_tenancy_seal_p226.py
#              + tests/security/test_definer_privileges_p226.py.
#   v1.2.67  → apply v1.2.68 (P224 — the journal-line tenancy/
#              immutability INSERT rung [report 5's LSG8-M01,
#              validated live session 452; ADDITIVE — three composite
#              UNIQUE keys + three composite FKs + one BEFORE INSERT
#              trigger; the census HOLDS at 42/141 — constraints and
#              triggers are not policies]): on BOTH databases run the
#              v1.2.69 block from the schema file — journal.entry
#              UNIQUE (id, org_id) + coa.account UNIQUE (id, org_id)
#              + core.fiscal_period UNIQUE (id, org_id), then the
#              three composite FKs NOT VALID → VALIDATE
#              (fk_line_entry_org, fk_line_account_org,
#              fk_entry_fiscal_period_org — the audit's T8c/T12/T13
#              probes closed), then CREATE OR REPLACE FUNCTION
#              journal.seal_line_insert + the
#              trg_journal_line_insert_seal BEFORE INSERT trigger
#              (the T11 append-after-posting probe closed: a line may
#              only join an entry in the entry's own posting
#              transaction). The gates:
#              tests/invariants/test_journal_insert_seal_p224.py.
#   v1.2.66  → apply v1.2.67 (P221 — the IGDS evidence-model rung
#              [report 3 A3-M05 / report 2 M-03 / the register LSG-04,
#              held since P217; ADD COLUMN ONLY x3 + one CHECK — the
#              census HOLDS at 42/141]): on BOTH databases run the
#              v1.2.67 block from the schema file — ALTER TABLE
#              core.organisation ADD COLUMN igds_approval_reference
#              VARCHAR(100) + igds_approval_date DATE +
#              igds_attestation_text VARCHAR(500), then ADD CONSTRAINT
#              chk_igds_evidence (NOT VALID — the existing rows are
#              grandfathered) + the audit.append_event whitelist gains
#              ('core', 'organisation') with the org-anchor
#              special-case + the chk_event_log_action vocabulary gains
#              IGDS_APPROVAL_DECLARED / IGDS_APPROVAL_WITHDRAWN (all
#              six re-apply sites re-applied). The write surface: the
#              settings PATCH requires the approval reference + a
#              not-future date when the flag flips ON. The gates:
#              tests/core/test_igds_evidence_p221.py.
#   v1.2.65  → apply v1.2.66 (P220 — the MFA resolver binding +
#              EXECUTE-hygiene rung [report 4's LSG-L02, the row held
#              REGISTERED since P216; FUNCTION ONLY — the census HOLDS
#              at 42/141]): on BOTH databases run the v1.2.66 block
#              from the schema file — CREATE OR REPLACE FUNCTION
#              core.resolve_enforced_mfa_bindings (the WHERE gains the
#              GUC-binding arm: a non-NULL app.current_user_id that
#              MISMATCHES the argument answers the EMPTY set, never an
#              error; a NULL GUC keeps the argument path — the
#              trusted-caller contract) + REVOKE EXECUTE ON FUNCTION
#              core.resolve_enforced_mfa_bindings(UUID) FROM PUBLIC;
#              GRANT EXECUTE ... TO ledgersg_app (the blanket §15
#              grant left PUBLIC's default execute riding under it).
#              The comment's re-worded truth rides the CREATE OR
#              REPLACE. The gates:
#              tests/security/test_mfa_resolver_execute_binding_p220.py.
#   v1.2.64  → apply v1.2.66 (P211 — the out-of-band security-
#              notification rung [audit report 1's F-09, the LOW row
#              that waited on the owner's SMTP side; CONSTRAINT-
#              WIDENING ONLY — the census HOLDS at 42/141]): on BOTH
#              databases run the v1.2.66 block from the schema file —
#              ALTER TABLE core.email_outbox DROP CONSTRAINT IF EXISTS
#              email_outbox_kind_check; ALTER TABLE core.email_outbox
#              ADD CONSTRAINT email_outbox_kind_check CHECK (kind IN
#              (... the six prior kinds plus MFA_DEVICE_LOCKED,
#              MFA_DISABLED, RECOVERY_CODE_USED)) — the three
#              notification kinds the security-notification seam
#              queues (the TOTP/passkey device lock, the disarm, the
#              recovery-code consume with the "N codes left" count).
#              The dispatch rides the P197 outbox (send_via_outbox —
#              the availability doctrine; the dispatch_email_outbox
#              drain). The gates:
#              tests/core/test_security_notifications_p211.py.
#   v1.2.63  → apply v1.2.64 (P210 — the global-role seed-idempotence
#              rung [the external API authorization audit's finding 4,
#              validated live on the audit's own substrate: two
#              identical NULL-org Owner rows seeded 11 minutes apart;
#              DATA-SEED ONLY — the census HOLDS at 42/141, NOTHING
#              applies to an existing DB]): the §14a system-roles seed
#              becomes the GUARDED form (each of the five global-role
#              INSERTs carries WHERE NOT EXISTS (SELECT 1 FROM
#              core.role WHERE org_id IS NULL AND name = ...) so a
#              re-run of the seed block is a no-op instead of
#              silently appending a second Owner/Admin/Accountant/
#              Bookkeeper/Viewer row — Postgres UNIQUE(org, name)
#              treats NULL orgs as DISTINCT). For an existing host
#              there is NO migration to run (the guards live in the
#              file the fresh loads read; existing substrates
#              carrying pre-P210 duplicate global rows keep them —
#              de-duplication is data surgery, never a schema rung).
#              The gates: tests/security/test_role_seed_idempotence_
#              p210.py.
#   v1.2.62  → apply v1.2.63 (P209 — the operator-unlock audit word
#              rung [audit 2's R9-L2, the P208 forward register's
#              standing row; FUNCTION rider + CONSTRAINT rider — the
#              census HOLDS at 42/141]): on BOTH databases re-run the
#              idempotent P209 blocks from the schema file — (1) the
#              full CREATE OR REPLACE FUNCTION audit.append_event (the
#              auth-shape action vocabulary gains the word
#              MFA_DEVICE_OPERATOR_UNLOCK — the mfa_unlock_totp_device
#              management command's committed unlock lands its audit
#              row on the auth shape: entity app_user, entity_id = the
#              acting user; the device row is user-scoped, never
#              org-bearing, so the append_event whitelist never takes
#              totp_device as an org source) and (2) the
#              drop-and-re-add ALTER pair for chk_event_log_action
#              (the CHECK constraint re-derives with the word — the
#              P194 drop+re-add form). The gates:
#              tests/security/test_mfa_operator_unlock_p209.py.
#   v1.2.61  → apply v1.2.62 (P207 — the MFA-policy resolver rung
#              [audit 4's R8-H3, the 2026-12-13 reports' highest
#              remaining finding; FUNCTION ONLY — the census HOLDS at
#              42/141, the P134 role-rung precedent]): re-run the
#              idempotent P207 block from the schema file on BOTH
#              databases — the one CREATE OR REPLACE FUNCTION
#              core.resolve_enforced_mfa_bindings(p_user_id UUID)
#              (SECURITY DEFINER, STABLE, the pinned search_path — the
#              audit.append_event M-6a discipline; owned by the
#              schema-loading superuser) + the COMMENT. The org-policy
#              MFA consult (enforced_mfa_bindings) rides the resolver —
#              under the ledgersg_app role on the auth routes the
#              RLS-invisible organisation_setting read is closed (the
#              fail-open: a factor-less knob-listed member past the
#              14-day window passed the login/refresh gates). The
#              resolver returns ONLY the caller's own binding rows (no
#              cross-tenant disclosure; the RLS policy untouched).
#              The gates: tests/security/test_mfa_policy_resolver_p207.py.
#   v1.2.60  → apply v1.2.61 (P204 — the regime-evidence rung [the P203
#              forward register's snapshot row, the P182 evidence-table
#              pattern extended to the P203 class monitors; ADD COLUMN
#              ONLY ×5 — the census HOLDS at 42/141, the ADD-COLUMN
#              precedents]): re-run the idempotent P204 block from the
#              schema file on BOTH databases — ALTER TABLE
#              gst.threshold_snapshot ADD COLUMN IF NOT EXISTS ×5
#              (registration_regime VARCHAR(16) NOT NULL DEFAULT
#              'NONE' + the CHECK; rc_imported_services_value
#              NUMERIC(12,4) NOT NULL DEFAULT 0; ovr_b2c_remote_value
#              NUMERIC(12,4) NOT NULL DEFAULT 0;
#              ovr_global_turnover_declared NUMERIC(12,4) NULL;
#              regime_alert_level VARCHAR(20) NOT NULL DEFAULT 'NONE'
#              + the CHECK) + the five COMMENTs. The monthly evidence
#              row gains the class figures for the org's own regime
#              (the DOMESTIC columns keep their meaning for every org;
#              the existing alert_level keeps the domestic monitor's
#              word — zero drift for every existing reader). The
#              gates: tests/gst/test_regime_snapshots_p204.py.
#   v1.2.57  → apply v1.2.58 (P201 — the F5↔FILED-F8 cross-type overlap
#              rung [audits 2026-12-12_6 LSG-M-02 / _3 N-5 / _4 N-3's
#              family: the project's own P196 control filed an F5 over
#              a FILED F8 cleanly — the Feb–Apr segment was already
#              declared in the statutory F8 and the F5 double-declared
#              the same supplies; TRIGGER-BODY-ONLY — the census HOLDS
#              at 42/141]): re-run the idempotent P201 block from the
#              schema file on BOTH databases — the one
#              CREATE OR REPLACE FUNCTION gst.enforce_gst_period_overlap
#              (the sibling predicate extends across types: an F5
#              candidate refuses against F5 siblings of any status AND
#              against FILED/AMENDED F8 siblings; F7s stay exempt — the
#              P153 amendment contract; a LIVE F8 still re-derives —
#              the P196 doctrine). The service-side pair
#              (_refuse_overlapping_filed_p193 + the create-side
#              predicate) carries the same cross-type arm, so the
#              trigger stays the direct-SQL/race backstop it has been
#              since v1.2.53. The v1.2.53 comment's extension claim is
#              corrected in passing (the §1 block loads btree_gist).
#              The gates: tests/gst/test_f5_f8_overlap_guard_p201.py.
#   v1.2.55  → apply v1.2.56 (P197 — the generic email-outbox rung
#              [the standing register's own "generic-email-outbox
#              dispatcher" row, executed with the verified-email
#              gates wave; ADD TABLE ONLY — the census moves
#              41/137/36 → 42/141/37 — one table, its four §17b
#              policies, its P133-class trigger]): re-run the
#              idempotent P197 block from the schema file on BOTH
#              databases — CREATE TABLE IF NOT EXISTS core.email_outbox
#              (the durable TRANSPORT evidence for every outbound
#              email: the kind vocabulary VERIFICATION_EMAIL /
#              PASSWORD_RESET / INVITATION / BREACH_ALERT /
#              FILING_REMINDER / INVOICE, the PENDING → claim/lease →
#              SENT lifecycle, the bounded retry with the terminal
#              FAILED) + the two dispatch/recipient indexes + the
#              updated_at trigger + the RLS enable/force DO-block +
#              the four org-scoped policies (the P101b auth-namespace
#              OR-arm folded in — org_id NULL is the honest pre-org
#              shape for the auth kinds) + the P133-class audit
#              trigger + the ledgersg_app GRANT. The service layer
#              (the queue/dispatch seam + the six send-site
#              re-aims + the verified-email gates) ships in the same
#              release — schema + code together. NO new vocabulary
#              word — the trigger's own lifecycle rows are the
#              delivery evidence. The gates:
#              tests/core/test_email_outbox_rung_p197.py.
#   v1.2.54  → apply v1.2.55 (P195 — the F8 retained-asset conjunct
#              rung, report 2's H-06: ADD COLUMN ONLY — re-run the
#              idempotent ALTER on BOTH databases — ALTER TABLE
#              gst.retained_asset ADD COLUMN IF NOT EXISTS
#              acquired_as_going_concern BOOLEAN NOT NULL DEFAULT
#              FALSE (the INCOMING going-concern fact — assets
#              obtained as part of a business transferred as a going
#              concern from a GST-registered person — JOINING
#              input_tax_claimed in the $10,000 open-market-value
#              test; distinct from the outgoing
#              going_concern_transfer exception flag; the MES/A3PL
#              deemed-claimed class rides input_tax_claimed itself).
#              The service layer (the conjunct threshold sums + the
#              declaration's threshold_class_sum key + the
#              model/serializer fields) ships in the same release —
#              schema + code together; the census HOLDS at 41/137/35.
#              The gates:
#              tests/gst/test_f8_going_concern_acquisition_p195.py.
#   v1.2.53  → apply v1.2.54 (P194 — the TOTP escalating-lock ladder
#              rung, report 1's M-3: ADD COLUMN ONLY — re-run the
#              idempotent ALTER on BOTH databases — ALTER TABLE
#              core.totp_device ADD COLUMN IF NOT EXISTS lock_count
#              integer NOT NULL DEFAULT 0 (the cumulative lock ledger
#              the escalating window keys on: lock #1 15 min, #2
#              60 min, #3+ the 24-hour cap; at lock_count >= 10 the
#              typed mfa_locked carries the recovery-code remedy
#              copy — the escape hatch resets the ladder). The
#              service layer (mfa_service's ladder + the
#              MFA_DEVICE_LOCKED audit emission + the model field)
#              ships in the same release — schema + code together;
#              the census HOLDS at 41/137/35. The gates:
#              tests/security/test_totp_lockout_ladder_p194.py.
#   v1.2.52  → apply v1.2.53 (P193 — the F5 period-overlap rung, report
#              1's H-1 / report 2's H-02: TRIGGER-ONLY — extract the
#              v1.2.53 block (from the 'P193. The F5 period-overlap
#              rung' marker to the CREATE TRIGGER line) and psql -f it
#              on BOTH databases (CREATE OR REPLACE FUNCTION
#              gst.enforce_gst_period_overlap + the DROP/CREATE trigger
#              attachment; the census HOLDS at 41/137/35). ALSO re-run
#              the schema file's gst.compute_f5_return CREATE OR
#              REPLACE block (the twin's v_igds predicate — report 2's
#              H-03: the IGDS pair-gating in BOTH implementations
#              ships in the same release, schema + code together).
#              The gates: tests/gst/test_period_overlap_p193.py +
#              tests/gst/test_igds_pair_gating_p193.py.
#   v1.2.51  → apply v1.2.52 (P189 — the retained-asset schedule rung:
#              the CREATE TABLE IF NOT EXISTS gst.retained_asset block +
#              its §17b four policies + the trg_retained_asset triggers +
#              the ADD COLUMN retained_asset_declaration — extract the
#              v1.2.52 block (from the 'P189. The retained-asset schedule
#              rung' marker to the GRANT line) and psql -f it)
#              [audit 2's M-05; ADDITIVE-ONLY, the FIRST new table
#              since P139: the census moves 39/129/34 → 40/133/35]):
#              run the schema file's §P186 block on BOTH databases
#              (idempotent: CREATE TABLE IF NOT EXISTS
#              gst.reminder_delivery + the §17b DROP+CREATE policy
#              set + the DROP+CREATE trigger + the explicit grant) —
#              the durable delivery-evidence row whose UNIQUE
#              (return_id, milestone_day, recipient_email) makes every
#              sweep retry idempotent (a same-day re-run or a
#              post-failure retry dedupes what was already delivered;
#              the claim-first order + the 15-minute lease recover
#              crashed workers; a stamped row is never re-claimed).
#              The REMINDER_SENT vocabulary word joins every
#              action-CHECK site (the P152 DNC precedent) and the
#              append_event entity whitelist gains the org-bearing
#              ('gst','reminder_delivery') pair — re-run the schema
#              file's append_event CREATE OR REPLACE block with the
#              rung. The service claim seam + the ReminderDelivery
#              model mirror ship in the same release, schema + code
#              together. The gates: tests/gst/
#              test_reminder_outbox_p186.py.
#   v1.2.49  → apply v1.2.50 (P185 — the ceremony-serialization rung
#              [audit 2's M-03; INDEX-ONLY, the census UNCHANGED at
#              39 objects / 129 policies / 34 covered tables]): re-run
#              the idempotent index block on BOTH databases — CREATE
#              UNIQUE INDEX IF NOT EXISTS
#              uq_webauthn_challenge_live_kind ON
#              core.webauthn_challenge(user_id, kind) WHERE
#              consumed_at IS NULL — the live-challenge DDL backstop
#              (ONE unconsumed challenge row per user+kind; the begin
#              paths' new per-user FOR UPDATE lock is the service
#              seam, this index is the backstop for any future begin
#              that skips it — the IntegrityError answers as the
#              typed webauthn_challenge_conflict). NOTE: a host with
#              pre-P185 duplicate unconsumed (user, kind) pairs must
#              resolve them first (the SELECT ... GROUP BY 1, 2
#              HAVING count(*) > 1 probe + the supersede UPDATE —
#              the schema file's rung comment documents the recovery);
#              a fresh load carries no such rows. The begin-path
#              locks + the mfa_reseal_devices command (audit 2's
#              M-02) ship in the same release, schema + code together.
#              The gates: tests/security/
#              test_mfa_ceremony_serialization_p185.py.
#   v1.2.45  → apply v1.2.46 (P177 — the lister-default footgun rung
#              [the F-4 forward item, four cycles of proof;
#              FUNCTION-ONLY, the census UNCHANGED at 39 objects /
#              129 policies / 34 covered tables]): re-run the schema
#              file's core.list_organisation_ids CREATE OR REPLACE
#              block (idempotent) — p_active_only now defaults FALSE:
#              the all-orgs statutory semantics is the default (the
#              SAFE failure direction: a forgotten argument
#              over-includes a deactivated org's sweep, never the
#              silently-dead statutory alert the P174 cycle found);
#              active-only becomes the explicit opt-in (the turnover
#              monitor already passes TRUE, TRUE; every call site in
#              the tree passes its argument explicitly — the flip
#              changes no call site's behaviour). Apply as the
#              schema-loading SUPERUSER (the §13 role rule — the
#              P175 doctrine).
#   v1.2.44  → apply v1.2.45 (P174 — the beat-sweep RLS-discovery rung
#              [the audit re-validation's live find; FUNCTION-ONLY, the
#              census UNCHANGED at 39 objects / 129 policies / 34
#              covered tables]): re-run the schema file's P174a block —
#              the three SECURITY DEFINER discovery functions
#              (core.list_organisation_ids(BOOLEAN, BOOLEAN) ·
#              gst.list_inflight_transmission_pairs() ·
#              core.list_overdue_breach_org_ids(), each with the pinned
#              search_path + the COMMENT + the ledgersg_app EXECUTE
#              grant; CREATE OR REPLACE, idempotent). Without them the
#              six RLS-blind beat sweeps see zero rows under the
#              app-role serving shape (the statutory s26D alert, the
#              ack-SLA alert, the OVERDUE marking, the Peppol
#              status-poll backstop, the turnover snapshots and the
#              transmission-cleanup row all silently never ran).
#              P175 (the §13 role rule, named for the §19 family):
#              apply rungs as the schema-loading SUPERUSER (or a
#              BYPASSRLS role) — a plain table owner applying a
#              SECURITY DEFINER function on FORCE-RLS tables produces
#              a lister that itself sees ZERO rows (the exact silent
#              death the rung repaired, reintroduced through the
#              deployment seam); the documented paths (§0 fresh
#              installs, the dev/test ladders) all use the
#              superuser already.
#   v1.2.43  → apply v1.2.44 (P160 — the pre-auth MFA read hardening
#              rung [audit 1's L-03's SELECT residual; POLICY-ONLY,
#              the census UNCHANGED at 39 objects / 129 policies / 34
#              covered tables]): re-run the schema file's four
#              rls_select_* CREATE POLICY blocks for the token-artifact
#              class (totp_device, totp_recovery_code,
#              webauthn_credential, webauthn_challenge — DROP POLICY
#              IF EXISTS + CREATE POLICY, each now the owner conjunct
#              `current_user_id() = user_id` alone; the bare
#              `current_org_id() IS NULL` branch is retired) + the
#              new core.claim_webauthn_credential(TEXT) SECURITY
#              DEFINER function (the assertion finish's credential-id
#              claim — reads one row by the unique id, sets the
#              transaction-local user GUC, the app-role EXECUTE grant).
#              All statements are idempotent (run once on each host's
#              postgres database).
#   v1.2.42  → apply v1.2.43 (P158 — the attributable-RC catalogue
#              rung [audit 1's L-07 + the L-08 twin rider; DATA-ONLY +
#              the FUNCTION-BODY refresh, the census UNCHANGED at 39
#              objects / 129 policies / 34 covered tables]): re-run
#              the schema file's v1.2.43 guarded INSERT (the RS-AT
#              system row: "Reverse Charge — Attributable",
#              is_claimable TRUE + is_residual_input_tax FALSE +
#              is_reverse_charge TRUE, Boxes 5/7 — the IRAS e-Tax
#              Guide "GST: Reverse Charge Tax on Imported Services"
#              §4.1 direct attribution, the input tax claims in full)
#              + the P131 historical-band ladder block (the RS-AT
#              8%/7% rows — the retrospective attribution resolves on
#              historical dates; the WHERE NOT EXISTS anti-join is the
#              idempotence); then re-apply the SQL twin
#              (gst.compute_f5_return — CREATE OR REPLACE with the
#              UNCHANGED 4-arg signature, no overload trap: the
#              purchase-side CASE arms net the buyer's
#              PURCHASE_DEBIT_NOTE — the IRAS "Invoicing Customers"
#              confirmation: a debit note is issued "to a supplier
#              from whom credit is due" — and the Box-14 RC block
#              gains the document-type sign, closing the pre-existing
#              PCN-RC divergence between the two truths). All
#              statements are idempotent (run once on each host's
#              postgres database). The semantics: a directly
#              attributable RC purchase claims its input tax in Box 7
#              in full (RS keeps the P120 fail-closed residual default
#              for the mixed-use pool); the buyer's PDN nets Boxes
#              5/7/14/1/6, posts the PCN's exact GL legs (Dr AP, Cr
#              expense, Cr GST-input) and nets both subledger surfaces
#              (the aged payables + the dashboard outstanding); the
#              SELLER's SALES_DEBIT_NOTE keeps the additive direction.


Then re-run the §7/§11 checklists; the invariant gates
(`pytest tests/invariants -q`) are the fastest signal that schema, models
and code still agree.

## 14. Common issues

| Symptom | Cause | Fix |
|---|---|---|
| `relation "core.app_user" does not exist` | Schema not loaded into the DB the app points at | §4 `psql -f database_schema.sql` into BOTH databases |
| 500 `tenant_context_error` on every org URL | Redis down (membership cache) | Start Redis on :6379 (§5); read the middleware log line |
| `numeric field overflow` on a ≥ S$1M amount | Database still on schema ≤ v1.0.2 (10,4 columns) | Apply the §16 widening block (§4) |
| `ModuleNotFoundError: django_celery_beat` in a fresh venv | Installing from the root `requirements.txt` | Install from `pyproject.toml`: `pip install -e ".[dev]"` |
| 403 on EVERY org-scoped URL | `UserOrganisation.accepted_at` is NULL (pending invitation) | Accept the membership (or set `accepted_at`) |
| Endpoint 404 that "exists" in a urls.py | Route defined in the shadowed `apps/core/urls.py` module | Register in the `apps/core/urls/` PACKAGE (P7/F-4) |
| In-view permission errors surface as 500 | Custom exception handler not active | Check `EXCEPTION_HANDLER` (not `DEFAULT_EXCEPTION_HANDLER`) in REST_FRAMEWORK (P7/F-19) |
| Dashboard "Loading..." stuck in production build | Missing static files in standalone output | `npm run build:server` (auto-copies `.next/static`) |
| Login silently does nothing | Password shorter than 12 chars — the native `minLength` on the register/change-password forms blocks the submit (the backend floor since the P10 audit: `AUTH_PASSWORD_VALIDATORS` `min_length: 12`) | Use a 12+ character password |
| e2e `Executable doesn't exist` | Declared browsers not installed | `npx playwright install chromium` |
| e2e full-run login/refresh 429s | Dev rate window spent | Dev budgets 60/120/240 per min (login IP / login user / refresh); flush the dev Redis cache or wait |
| e2e full-run register 429 (spec stuck on /register) | Repeated full-suite runs exhausted the 5/hour register budget (P11 turned it into the `REGISTER_RATELIMIT_IP` knob) | Development raises it to 120/hour — restart the backend after a settings change; or flush the dev cache |
| Second organisation without a UEN → 500 | `core.organisation.uen` is VARCHAR UNIQUE — two blank (`''`) UENs collide at the DB (multiple NULLs would not); the P10 serializer guard skips blanks, so the DB constraint itself fires | Known deferred debt (needs the null-vs-blank schema decision); give the org a UEN for now |
| GST computed at the wrong rate | Document date outside the code's effective window | Pass `document_date` inside the row's window (P2 contract) |
| `psql ... liblzf.so.1: cannot open shared object file` | Redis extraction missing liblzf | `apt-get download liblzf1` + extract (§5) |
| 28 password-authentication failures on the first pytest run | The schema provisions `ledgersg_app` / `ledgersg_owner` NOLOGIN; a plain load leaves them unreachable | Step 5 / §4b: `ALTER ROLE ledgersg_app WITH LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION'` (both roles) |
| `LEDGERSG: REFUSED — this database already carries the LedgerSG schemas` | The P332 populated-database guard: the schema opens with `DROP SCHEMA ... CASCADE` | Load into a FRESH database; `-v ledgersg_force_reload=1` only for a deliberate, data-destroying reload |
| `FATAL: could not open directory ".../timezonesets"` at `pg_ctl start` | A recycle kept the PG binaries but dropped part of the extracted share tree (P63) | Re-run `bash docs/setup_pg_z.sh` (the guard re-extracts); the P39 `pg_notify` mkdir repair in §3 for the data-dir shape |
| `The virtual environment was not created successfully because ensurepip is not available` | A bare host without `python3-venv` (P62) | `sudo apt-get install python3.12-venv`, or create the venv from any pip-carrying Python (`<python> -m venv .venv`), or `uv venv` |
| `api` container exits with `ImproperlyConfigured: SECRET_KEY must be a strong (>=50 char) value in service mode` | The service profile refuses a weak/short signing key (P336/F5) | Let `./backend_api_service_docker.sh up` mint `.docker.env`; never pass a short or `django-insecure-` key |
| Contained stack: PDFs / emails / InvoiceNow transmissions never happen | The service profile dispatches to the Redis broker and the `celery`/`beat` containers are stopped or crash-looping | `./backend_api_service_docker.sh health` — worker answers `inspect ping`, beat carries its pidfile; bring the pair up |
| Browser caller of the contained API gets 403 `cross_site_request_refused` | The service profile is not CORS allow-all; the web origin is not listed | Add the web origin to `CORS_ALLOWED_ORIGINS` for the api/celery/beat services |
| Adding a passkey or TOTP device answers 403 `mfa_step_up_required` with `details.scope=factor_add` | P336: an actor who already holds a confirmed factor needs a fresh step-up window for `factor_add` | Open it: `POST /api/v1/auth/mfa/step-up/` `{"code": "...", "scope": "factor_add"}` or the passkey ceremony at `/auth/webauthn/assertion/begin/` + `/finish/` with the scope, then re-send |
| `POST /auth/webauthn/login/begin/` answers 401 `mfa_required` for a passkey holder | P336: the account also holds a CONFIRMED TOTP device — the password+TOTP lane is the only lane | Sign in with password + `totp_code` at `/api/v1/auth/login/` |
| After a logout, the old access token answers 401 `access_revoked` | P336: a logout with NO refresh credential revokes the CALLER's own session lineage (the access token's sid) | Expected — sign in again; the response body is unchanged (`Logged out successfully`) |
| A stolen session's wrong-password lockout no longer blocks the real user | P336: the re-auth lockout lane (`reauth_locked`, 5 wrong passwords / 15 min) is keyed per session lineage | Expected — the user's other sessions keep the re-auth seam reachable; the locked lineage waits out the window |
| `psql: error: connection to server at "127.0.0.1" failed: ... password authentication failed` for user "postgres" | The rootless script's TCP listener requires scram; the password is `postgres` | Prefix `PGPASSWORD=postgres`, or connect through the data-dir socket (`-h "$PG_BASE/data"`, trust auth) |

## 15. Pushing changes to this repository

GitHub Actions CI (`.github/workflows/ci.yml`) runs the backend suite
against a schema-initialized PostgreSQL 16 service container and the
frontend typecheck/test/build — the DB password is generated per run
(no credential is committed; `config/settings/testing.py` reads `DB_*`
from the environment) plus the always-green no-backend e2e subset
(P18/CFG-L1 — the webServer self-boots the frontend; chromium only).
Still run the local §7/§11 gates and the LIVE e2e suite (`npm run
test:e2e:full`) before pushing: CI cannot run the backend-gated 29
specs (they mutate shared backend state). Commit to `main` (no feature branches), then
push with the SSH wrapper so the deploy key never touches the tree:

```bash
# key -> a 0600 file OUTSIDE the repo (e.g. /tmp/deploy.key)
python3 docs/ssh_git_wrapper_v3.py --key-file /tmp/deploy.key \
  --remote git@github.com:nordeim/ledgersg.git
```

**The `--remote` override is mandatory** (the wrapper's default remote
points at a different repo). The wrapper verifies the remote ref equals
local HEAD after the push and shreds its temp key copy; shred your key file
afterwards. Full instructions:
`docs/how-to-git-push-using-ssh-wrapper_SKILL.md` (for sandboxes without
an OpenSSH binary it also documents the paramiko `ssh` shim to put on
PATH). `.gitignore` rejects `.env`, `.env.local`, `*.key`.



## 16. Revision history (appendix — moved to the end by P64/DOC-M1)
**P209 (2026-12-14) — the envelope unification wave: the P208 forward register's named head closed TDD-first (the minute in `docs/REMEDIATION_PLAN_2026-12-14_P209.md` §1):** schema rung **v1.2.63** (FUNCTION rider + CONSTRAINT rider — the auth-shape action vocabulary gains the word `MFA_DEVICE_OPERATOR_UNLOCK` [the `mfa_unlock_totp_device` command's committed unlock lands its audit row on the auth shape: entity `app_user`, entity_id = the acting user — the device row is user-scoped, never org-bearing]; the `chk_event_log_action` CHECK re-derives with the word, the P194 drop+re-add form; **the census HOLDS at 42/141**; the version pins sweep v1.2.62 → v1.2.63 across the 36 gate files, the P204 in-step convention — the §13 upgrade ladder documents the BOTH-DBs application), the API guide moves **3.99.15 → 3.99.16**. **Leg A — R9-L1's production half (the JSON 404/500 handlers):** every unknown `/api/` sub-route, namespace typo, and malformed-UUID path segment answers the typed JSON envelope (`not_found` / `internal_error`) — never Django's HTML page; non-API paths keep the default HTML behaviour; the z_sandbox dev profile's DEBUG=True technical page stays IGNORED per the owner's standing instruction (the R9-H2 rider). **Leg B — F-08 (the DRF-native envelope unification, "every consumer surfaces at once"):** one seam in `custom_exception_handler` — after the DRF fallback every non-envelope body wraps: the serializer 400s become `validation_error` with the field dict whole under `details.field_errors` and the message carrying the web-parity "field: msg" summary (the toast UX unchanged); the detail-only shapes map through the typed `_DRF_NATIVE_CODE_MAP` (`not_authenticated`/`authentication_failed`/`permission_denied`/`not_found`/`method_not_allowed`/`parse_error`/`not_acceptable`/`unsupported_media_type`/`rate_limit_exceeded`). The consumer sweep: the corpus' 400-path field asserts moved in-step (the honest fallout measured by the post-GREEN full matrix at exactly 15 failures, each closed in-step); the web `api-client.ts` reads `error.details.field_errors`; the vitest rows updated + two new contract rows; the guide's unified-envelope contract section. **Leg C — R9-L2 (the lock-cap operator unlock):** the NEW `mfa_unlock_totp_device` command (the reseal precedent's contract — dry-run default, `--commit`, one account, the full ladder reset, zero-secret logging, the audited row) + the §12.9 recovery runbook rewritten honestly; NO HTTP unlock surface. **Leg D — R9-L8 (the dashboard threshold rename):** the dashboard's `gst_threshold_amount` → `current_turnover`; the alerts endpoint's twin misnomer → `gst_threshold_limit`; the status/utilization/limit trio unchanged; the web sweep (schema + render + mocks). **The riders:** F-11 (the FILED self-attestation copy in the guide), F-12 (the step-up scope threading — closed by P202, the closure documented). R9-L6 stays parked (ACRA-conditional, the P16 doctrine); F-09 stays the owner's side. The matrix: pytest **3704** (+28 the P209 modules: the JSON-404 family 8 + the envelope unification 9 + the operator unlock 7 + the dashboard rename 4) · vitest **1314** (+2 the unified-envelope contract rows) · tsc 0 · eslint 0E/0W · ruff ×2 0 + the bare gate · mypy ratchet 0/0 (product) + the tests pin HOLDS at **3441** (the P209 modules fully typed) · e2e:full **86** (the mobile-nav 17/17 — no TailwindCSS v4 bug, the standing verdict re-proven) · the corpus badge **5104** (the ten surfaces; the dev-posture family stays IGNORED per the owner's standing instruction).

**P208 (2026-12-14) — the filing-seam four-eyes wave: the P207 forward register's named head closed TDD-first (the minute in `docs/REMEDIATION_PLAN_2026-12-14_P208.md` §1):** **NO schema rung** (the census HOLDS at 42 objects / 141 policies on both DBs; the version pins stay v1.2.62 — every leg is application-level), the API guide moves **3.99.14 → 3.99.15**. **The head (audit 2's R9-M2, the forward register's own named head): the org-level maker-checker toggle.** The audit's live evidence: the same Owner moved a return COMPUTED -> REVIEWED -> FILED within one second (reviewer == filer, MFA disabled, no step-up asked) — the P154 segregation gate fires only at >=2 filing-capable members, and the P150 grandfather window passes factor-less privileged actors for 14 days. The fix, the audit's own named shape (b): the organisation policy key `require_four_eyes_filing` (body `{"enabled": true}`) riding the P157 registry (the validator + the registry row + the CanManageOrg-gated PUT upsert + the member-readable list) — and `file_return`'s strict arm: knob ON, reviewer==filer REFUSES regardless of the member census (the typed `reviewer_filer_same`, the message naming the toggle's own remedy — add a second filing-capable member, or the org manager turns the policy off: the toggle IS the documented single-user fallback). Knob off/absent: the P154 count-based gate unchanged (zero regression, pinned). The docs half (c): the API guide's step-up-on-filing claims now state the 14-day grandfather window next to the claim itself. The audit's part (a) — shortening the P150 window — deliberately NOT taken (the repo's documented onboarding tolerance; an owner policy decision). **The manual-journal control-account guard (audit 2's R9-M1, the account-class half — the source_type forge was P206's half):** `JournalService.create_entry` refuses MANUAL lines on `is_system OR is_control` accounts (1200 AR / 2100 AP / the 1600-2600 GST input/output family / the retained-earnings class) with the typed `system_control_account` naming the offending account + the sanctioned paths — the schema's own `coa.account.is_control` column comment ("Control accounts (AR, AP) receive postings only from sub-ledger documents, not manual journals") finally enforced at the API; the REVERSAL flow (the §11c-verified correction path) and every system posting word stay exempt. The fixture alignment: `tests/conftest.py::test_accounts` now mirrors the real seed's flags (pre-P208 it stamped `is_system=True` on EVERY account — the divergence); the in-step corpus sweep moved the affected MANUAL-entry fixtures off the system accounts (the intent of every touched test preserved; 20 files swept). **The frequency-transition control (audit 4's R8-L2):** the settings PATCH refuses a `gst_filing_frequency` change while live (DRAFT/COMPUTED/REVIEWED) returns exist — the typed field error names the live count + the controlled path (close/file the live returns first, then change the frequency; the calendar regenerates). The caller's OWN frequency word alone fires the census — the P207 IGDS monthly FORCE (the statutory obligation riding the approval) bypasses by construction (the check runs before the force injection). **The Box-13 variance gate + the BCRS deposit guard (audit 1's F-06):** (a) filing a COMPUTED return whose `box13_gl_variance` is nonzero refuses with the typed `box13_variance_review_required` — the compute's own warning ("review the reconciliation before filing") is finally a gate; the REVIEWED transition IS the attestation (a REVIEWED return still files); a zero-variance COMPUTED return still files directly; (b) an invoice line with `is_bcrs_deposit: true` on a REVENUE/OTHER_INCOME account refuses at the line serializer (a deposit is a liability movement, never revenue — the audit's own live repro posted a S$200 deposit to 4000 Sales Revenue and filed straight from COMPUTED with the overstatement). The in-step cross-family updates: the p145 stale-computation designed exit + the p156 filed-record immutability row now ride the REVIEWED attestation (the variance gate's own doctrine). The matrix: pytest **3676** (+29 the P208 modules: the four-eyes toggle 11 + the control-account guard 6 + the frequency transition 5 + the variance gate/BCRS guard 7) · vitest **1312** (no web-code change this wave) · tsc 0 · eslint 0E/0W · ruff ×2 0 + the bare gate · mypy ratchet 0/0 (product) + the tests pin HOLDS at **3441** (the P208 modules fully typed) · e2e:full **86** (the mobile-nav 17/17 — no TailwindCSS v4 bug, the standing verdict re-proven) · the corpus badge **5074** (`scripts/bump_status_corpus_p208.py` — the ten surfaces; the P207 narrative off-by-one corrected in-step: 3646/+31 -> the measured 3647/+32 the numeric fields always carried; the dev-posture family — the tunnel, the demo credentials, DEBUG — stays IGNORED per the owner's standing instruction).

**P207 (2026-12-14) — the MFA-policy resolver wave: the 2026-12-13 audits' highest remaining finding closed TDD-first (the minute in `docs/REMEDIATION_PLAN_2026-12-14_P207.md` §1):** schema rung **v1.2.62 FUNCTION ONLY** (`core.resolve_enforced_mfa_bindings(p_user_id UUID)` — the SECURITY DEFINER resolver the audit's own fix names: the org-policy MFA consult's `core.organisation_setting` read was RLS-invisible under the `ledgersg_app` role on the auth routes [the middleware sets only `app.current_user_id` there — the generic SELECT policy `org_id = core.current_org_id()` reads NULL → 0 rows → `bindings` empty → a factor-less knob-listed member past the 14-day window passed the login/refresh gates: the fail-open R8-H3]; the resolver returns ONLY the caller's own binding rows [the exact triple the refusal's own disclosure always carried — no cross-tenant disclosure; a foreign consult returns nothing], pinned search_path + STABLE [the `audit.append_event` M-6a discipline], owned by the schema-loading superuser [the §19 doctrine]; **the RLS policy is untouched** — the audit's "do not weaken" row; **the census HOLDS at 42/141** [a function lives in `pg_proc` — the P134 role-rung precedent], the version pins sweep v1.2.61 → v1.2.62 across the 33 gate files [the P204 in-step convention]), the API guide moves **3.99.13 → 3.99.14**. **The IGDS onboarding seam (R1-F-02 — the P206 file-seam refusal message's own promised remedy):** `PATCH /{org_id}/settings/` accepts `igds_approved` (under the `gst_settings` step-up scope — the tax-registration shape); the approval REQUIRES GST registration (the typed 400 mirrors `chk_igds_requires_gst`), FORCES `gst_filing_frequency=MONTHLY` (IRAS: IGDS-approved businesses file monthly — both fields in `updated_fields`), and a non-monthly frequency payload while IGDS stands REFUSES with the field error (the monthly obligation is hard); the settings GET envelope carries `igds_approved`; the org payload (`OrganisationSerializer`) gains `igds_approved` + `gst_filing_frequency` (F-02's exposure row + F-07's visibility row). **The registration-date bound (R1-F-07's date half):** the org-create and settings-PATCH paths refuse a `gst_reg_date` more than 30 days in the future (the audit's own `2099-01-01` repro) with the typed field error; the near-future tolerance passes; past dates unchanged. **The API-guide route sweep (R2-R9-L5) + the doc-test:** the dead `/generate/` family and fifteen other dead route families corrected to the real registered routes (the auth `password-reset` pair, the auth `refresh` route, the `banking/`- and `invoicing/`-prefixed families, the member role-change PATCH seam, the `audit-log` read); the incidental-exempt message now names the real force-recompute POST (the R9-L4 class's second instance — `apps/gst/views.py`); the standing gate `tests/test_api_guide_routes_p207.py` greps every documented absolute route against the live URL registry so the drift cannot recur. **The rider:** the mypy tests tree measured 3442 at this tree (PRE-EXISTING drift — one over the P203-era pin; measured by stashing the whole change set: both trees identical) — the honest one-row shrink (`test_mfa_totp_p136.py`'s enrolment head annotated) returns the tree to the pin WITHOUT raising it. The matrix: pytest **3647** (+32 the P207 modules: the resolver 12 + the IGDS write surface 10 + the reg-date bound 5 + the guide doc-test 5) · vitest **1312** (no web-code change this wave) · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet 0/0 (product) + the tests pin HOLDS at **3441** · e2e:full **86** (the mobile-nav 17/17 — no TailwindCSS v4 bug, the standing verdict re-proven) · the corpus badge (**5045**, `scripts/bump_status_corpus_p207.py`; the dev-posture family — the tunnel, the demo credentials, DEBUG — stays IGNORED per the owner's standing instruction). The app-role HTTP regression (the audit's own named row — a non-privileged listed role + the expired window, login AND refresh) is the live `:8001` `DB_USER=ledgersg_app` proof this session.

**P206 (2026-12-14) — the file-seam integrity wave: the 2026-12-13 audits' four statutory-seam escapes closed TDD-first (the minute in `docs/REMEDIATION_PLAN_2026-12-14_P206.md` §1):** **NO schema rung** (the census HOLDS at 42 objects / 141 policies on both DBs; the version pins stay v1.2.61), the API guide moves **3.99.12 → 3.99.13**. **The head (three audits corroborated — R1-F-01 / R2-R9-L3 / R4-R8-M1): the IGDS escape hatch CLOSES.** `file_return`'s non-IGDS arm re-applied the identity pair (`box18 = box8`, `box20 = 18 + 19`) for a REVIEWED nonzero box19 override — a fifteen-box filer's immutable receipt carried the IGDS-only section — while the repo's own docs claimed a typed `igds_section_requires_approval` refusal that existed NOWHERE in code (three independent greps: 0 hits). The fix: the typed refusal the docs promise (a nonzero Box 19 OR Box 21 on a non-IGDS org files refuses with `igds_section_requires_approval`, naming the operator's remedies — Box 9 for the MES figures, the IGDS approval seam); the blessing test `test_non_igds_box19_override_keeps_the_p99_capture` REPLACED by the refusal row; the p99 module's capture row re-aimed to the IGDS-approved org + the non-IGDS refusal row; the IGDS-approved identity rows UNCHANGED. **The payment evidence pair (R4's R8-M2 + R8-L1):** `pay_return` PERSISTS the declared `payment_date` in `paid_at` (the org-timezone convention — midnight Singapore of the declared date; the pre-P206 shape discarded the field and stamped the write instant), `updated_at` stays the write clock; `GSTReturnDetailSerializer` gains the `payment` SerializerMethodField carrier + the `paid_at` Meta row (the DETAIL read finally carries the triple the `get_payment` method computed). **The period-creation swallow (R4's R8-M3):** the `except IntegrityError: continue` NARROWS to the exact-duplicate race (the UNIQUE's 23505 class PLUS the trigger-path exact-window F5 sibling — the trigger raises BEFORE the INSERT, so the unique race actually surfaces as the trigger's 23514: the p19 savepoint doctrine's own measured truth); every OTHER violation re-raises through the typed mapping (`overlapping_period` for the trigger's GST-P201 signature — the exact-window-over-FILED-F8 class; `period_create_refused` with the constraint's message otherwise) — never again the silent `201 Created 0 return periods`. **The journal forge (R2's R9-M1, the API half):** `JournalEntryCreateSerializer.source_type` restricts to MANUAL alone — the twelve system vocabularies are refused with the field error naming the services' own channel; the system vocabulary stays the services' own (the control-account half is registered forward). **The UEN normalisation (R1's F-03):** a BLANK UEN stores NULL on both the create and update paths (PG UNIQUE treats NULLs distinct — the second UEN-less org registers; the pre-P206 shape collided on the empty STRING and read the twice-false "UEN already exists" message); the model mirror's `uen` gains `null=True` (the DDL column was always nullable — the alignment, not a schema change). **The rider pair (R2's R9-L4 + R9-L7):** the `return_already_filed` message names the real `request-f7/` route (the underscore form 404s live); the invalid-box-value message renders the plain value (never the Python `Decimal('…')` repr). The matrix: pytest **3615** (+21 the P206 modules: the IGDS refusal 5 + the payment evidence 4 + the period-creation integrity 3 + the journal source guard 3 + the UEN normalisation 3 + the rider pair 2 + the p99 refusal row 1; the P201 blessing row replaced by its refusal twin — net 0) · vitest **1312** (160 files, no web-code change this wave) · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet 0/0 (product) + the tests pin HOLDS at 3441 (the P206 modules are fully typed) · e2e:full **86** (the mobile-nav 17/17 — no TailwindCSS v4 bug, the standing verdict re-proven) · the corpus badge **5013** (`scripts/bump_status_corpus_p206.py`; the dev-posture family — the tunnel, the demo credentials, DEBUG — stays IGNORED per the owner's standing instruction). The fresh-sandbox §15 lesson (this session's own find): a plain `psql -f database_schema.sql` load leaves `ledgersg_app`'s password UNSET (the §15 block provisions the role through the psql VARIABLE `:'app_password'` — only a `-v` invocation or the explicit `ALTER ROLE` sets it); the first baseline's EXACT-28-RLS-family-failure signature IS this cause — restore the documented `CHANGE_ME_IN_PRODUCTION` default, re-apply the grants + the statutory REVOKEs, re-run.

**P205 (2026-12-13) — the counterparty-classification wave: the P203 monitors' own input columns become OPERABLE, TDD-first (the classification minute in `docs/REMEDIATION_PLAN_2026-12-13_P205.md` §1):** **NO schema rung** — both columns exist since seed (`contact.is_gst_registered BOOLEAN NOT NULL DEFAULT FALSE`, `country CHAR(2) NOT NULL DEFAULT 'SG'`, no CHECKs to add — the census HOLDS at 42/141, the version pins stay v1.2.61), the API guide moves **3.99.11 → 3.99.12**. **The seam (this session's own validated find):** the P203 regime monitors read the contact's own columns — `compute_rc_liability`'s counterparty test (`c.is_gst_registered = FALSE`) and `compute_ovr_liability`'s §3.2 B2C test (`c.country = 'SG' AND c.is_gst_registered = FALSE`) — but NO write surface exposed the classification flag: the create serializer declared neither `is_gst_registered` nor `gst_reg_number` (the create/PATCH asymmetry — the PATCH accepted the number since P11/M-4), and the update serializer accepted the number but never the flag (DRF silently drops undeclared keys), so a GST-registered B2B customer created through the API carried the model default FALSE forever — its REMOTE_SERVICE sales inflated the OVR B2C slice with no surface to correct it (the P201/R5-M2 silent-drop class). **The fix (the P201 `contact_type` precedent's own shape):** both write surfaces finally EXPOSE the columns (additive, absent keys keep every documented default — zero drift for pre-P205 clients), with the honest derivation — a non-empty `gst_reg_number` derives `is_gst_registered=true` when the flag is ABSENT from the payload (the number IS the registration evidence; an EXPLICIT flag always wins — the cancelled-registration edge stays operator-owned; a cleared number derives nothing). **The country normalisation (both paths):** `update_contact` now uppercases `country` exactly like `create_contact` always did — a lowercase PATCH `{"country": "sg"}` previously persisted `'sg'` raw and the OVR belonging test (`c.country = 'SG'`) missed the contact SILENTLY (the single-writer seam — the service normalises, every caller benefits). **The list row's additive key:** `GET /{org_id}/invoicing/contacts/` rows now carry `is_gst_registered` (the detail read always carried it). **The web surfaces:** the contacts edit dialog gains the Country field + the GST-registered switch (prefilled from the DETAIL payload — the P11/H-1 doctrine; both ride the save PATCH), the contact row renders the GST-registered badge, and the invoice detail renders the supply-class badge for the non-STANDARD classes (REMOTE_SERVICE/LVG — the P204 form's own display words; STANDARD renders nothing, the ordinary supply is the default — zero clutter). **The mypy tests TAIL:** the honest probe re-measures EMPTY at this tree (`classes: {}` across 0 files) — NO annotation leg, the pin HOLDS at 3441 (the refused classes stay refused; the shrink-slice doctrine continues only if an honest predicate is found). The matrix: pytest **3594** (+15 the `test_contact_regime_classification_p205.py` module: the serializer rows + the derivation rows + the normalisation row + the two monitor-effect rows — an OVR org's B2C slice drops to zero when its contact is PATCHed registered through the API, the RC assessable's identical twin) · vitest **1312** (160 files; +6: the contact-classification module + the supply-class badge module) · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet 0/0 · mypy tests pin ≤ 3441 (measured 3441) · rls_smoke **17/17 LIVE as ledgersg_app in DISCOVERY mode** · e2e:full **86** POST-change (the mobile-nav 17/17 — no TailwindCSS v4 bug, the standing verdict re-proven) · the corpus badge **4992** (`scripts/bump_status_corpus_p205.py`; the dev-posture family — the tunnel, the demo credentials, DEBUG — stays IGNORED per the owner's standing instruction).

**P204 (2026-12-13) — the regime-evidence wave: the P203 forward register's actionable rows closed TDD-first (the classification minute in `docs/REMEDIATION_PLAN_2026-12-13_P204.md` §1):** schema rung **v1.2.61 ADD COLUMN ONLY ×5** on `gst.threshold_snapshot` (`registration_regime VARCHAR(16) NOT NULL DEFAULT 'NONE'` + the four-word CHECK [the P203 org vocabulary at snapshot] · `rc_imported_services_value NUMERIC(12,4) NOT NULL DEFAULT 0` [the RC monitor's completed-CY imported read] · `ovr_b2c_remote_value NUMERIC(12,4) NOT NULL DEFAULT 0` [the OVR monitor's trailing-12-month B2C slice] · `ovr_global_turnover_declared NUMERIC(12,4) NULL` [the operator's declaration — the refusal-to-invent doctrine] · `regime_alert_level VARCHAR(20) NOT NULL DEFAULT 'NONE'` + the ladder CHECK [the class monitor's word]; **the census HOLDS at 42/141** — the ADD-COLUMN precedents; a live host applies the §13 idempotent ALTERs + CHECKs + COMMENTs on BOTH databases), the API guide moves **3.99.10 → 3.99.11**. **The snapshot dispatch (`record_snapshot`, the P182 service):** the evidence row now records the class figures for the org's own regime — an RC org's row carries the CY imported read + the RC ladder word; an OVR org's row carries the B2C slice + the declared global (NULL when none) + the conjunctive ladder word; a NONE org's row carries the defaults — while the DOMESTIC columns keep their meaning for EVERY org (the domestic registration question stays live for RC/OVR orgs too — an RC org exceeding S$1M LOCAL taxable turnover still must ordinarily register; the existing `alert_level` keeps the domestic monitor's word — zero drift for every existing reader). The monthly beat sweep threads the dispatch unchanged (the SECURITY DEFINER lister + the tenant-context windows verbatim). **The two API snapshot bodies gain the five additive keys** (`latest_snapshot` on `GET /{org_id}/gst/turnover-status/` + the POST response's `snapshot` body — the 3.99.11 additive contract). **The conversion-loss rider:** `convert_quote_to_invoice` threads the quote's `supply_class` (a REMOTE_SERVICE quote converts to a REMOTE_SERVICE invoice; previously the class was silently lost at conversion and the OVR B2C read missed the correction's twin — the same doctrine as the credit-note's same-contact rule). **The web supply-class surfaces:** the invoice form (invoice + quote share the component) gains the label-associated select over the SALES-side words (STANDARD/REMOTE_SERVICE/LVG — the imported words stay the purchase-side API's own channel; the default keeps every pre-existing flow byte-identical), the credit-note create inherits the ORIGINAL's class (a REMOTE_SERVICE correction nets the B2C slice; a legacy null-class original falls back STANDARD), the vitest rows pin all three. **The escaped residual (Leg 0, reproduced live twice):** `scripts/rls_smoke.py`'s verify-email channel becomes SELF-CONTAINED — the discovery candidates gain the daemonized-runserver family names (`/tmp/daemon-8001.log`, `/tmp/daemon-8000.log` — the :8001 smoke was grepping the :8000 canonical log, the P198 foreign-channel class recurred), and the verify step marks the channel's byte size, POSTs the always-calm resend, then greps only the appended TAIL in a bounded retry (the calm register mints NOTHING — the old grep-the-last-token heuristic re-used a CONSUMED token whenever the log carried prior runs' tokens, the `token_used` false-FAIL the fresh-log rotation workaround papered over in sessions 410 AND 411). **The measurement-truth fix (the P203 visitor doctrine's sibling):** the committed probe's `literal-default` classification predicate was a COINCIDENCE match (`len(blockers) == literal_fixable`) — a def holding an unknown param WITHOUT a literal default counted as a candidate whenever the remaining blockers happened to equal the fixable count; repaired at the root (`scripts/probe_mypy_tail_p202.py` — the honest classes: a def whose only unannotated params carry literal defaults is the literal-default class; the annotator's own doctrine refuses any def holding an unknown param), the honest tail re-measures EMPTY (`classes: {}`), the pin **HOLDS at 3441** (the three mislabeled rows are the refused class — annotating them would have been a type GUESS, the doctrine's own refusal). **The in-step re-aim wave:** the version-family sweep (`scripts/bump_version_pins_p204.py` — the gate modules re-aimed to v1.2.61). The matrix: pytest · vitest · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet 0/0 · mypy tests pin ≤ 3441 (measured 3441) · rls_smoke **17/17 LIVE as ledgersg_app in DISCOVERY mode, no log rotation** · e2e:full POST-change (the mobile-nav 17/17 — no TailwindCSS v4 bug, the standing verdict re-proven) · the corpus badge (`scripts/bump_status_corpus_p204.py`; the dev-posture family — the tunnel, the demo credentials, DEBUG — stays IGNORED per the owner's standing instruction).
**P203 (2026-12-13) — the RC/OVR regime wave: the ADR-P202 execution contract implemented TDD-first (the classification minute in `docs/REMEDIATION_PLAN_2026-12-13_P203.md` §1):** schema rung **v1.2.60 ADD COLUMN ONLY ×2** (`core.organisation.gst_registration_regime VARCHAR(16) NOT NULL DEFAULT 'NONE'` + the four-word CHECK [NONE/DOMESTIC/RC/OVR — the ADR §2's own vocabulary, at most ONE class per org in this first cut] + `invoicing.document.supply_class VARCHAR(16) NOT NULL DEFAULT 'STANDARD'` + the five-word CHECK [the imported classes mark the purchase-side RC assessable; the remote/LVG classes the sales-side OVR B2C slice]; **the census HOLDS at 42/141** — the ADD-COLUMN precedents; a live host applies the §13 idempotent ALTERs + CHECKs + COMMENTs on BOTH databases), the API guide moves **3.99.9 → 3.99.10**. **The box-mapping gate (the ADR's implementation-time prerequisite, VERIFIED):** the IRAS e-Tax Guide *GST: Reverse Charge* (10th ed.) §11.1.1 — the RC value renders in Box 1/Box 5/Box 14, the self-accounted output tax in Box 6, the claimable input tax in Box 7, the unpaid-invoice recovery in Box 7 + Box 11 (§11.2) — the F5 compute ALREADY renders `is_reverse_charge` rows in exactly this shape (P95/A02), so the rung moves NO box arithmetic; the regime only changes WHAT feeds the boxes. **The regime monitors (`apps/gst/services/regime_monitor_service.py`, the P182 conventions):** `compute_rc_liability` — the purchase-side imported-classes read (the counterparty NOT SG-GST-registered — the ADR §2's own test), the calendar-year retrospective (§10.1.1(a): the imported services + LVG within the RC scope strictly > S$1M in a 12-month period) + the rolling-12m disclosure + the operator-declared prospective (the policy key `rc_imported_services_forecast`, the FORECAST_KEY shape verbatim); `compute_ovr_liability` — the sales-side B2C slice (the §3.2 non-GST-registered SG-customer test) against S$100K with the global figure ALWAYS the operator's declaration (the key `ovr_global_turnover_declared` — the platform never invents the number it cannot see; the CRITICAL crossing is CONJUNCTIVE); `compute_registration_liability` — the regime-aware dispatch (a NONE/DOMESTIC org answers today's domestic body byte-identical + the one `registration_regime` key; RC/OVR answer their own class bodies). **The step-up rider (the P194/M-08 doctrine):** `gst_registration_regime` joins `_GST_CRITICAL_SETTINGS` — the settings PATCH demands the fresh window (scope `gst_settings`) like its GST siblings. **The web:** the settings page's NEW registration-class card (the four-word pick + save through the typed settings PATCH; the typed 403 renders its own StepUpPrompt), the reports banner's regime-aware copy (the banner names the org's OWN class and renders THAT class's monitor — the P199 boundary collapses into the real surface), the org hook's additive `gst_registration_regime` field. **The mypy tests fourth slice:** `scripts/annotate_literal_defaults_p203.py` — the literal-default param class under the house doctrine (the committed probe's SCOPE-AWARE body visitor repaired in-step: the old `probe.visit(node)` shape dispatched straight to the nested-def early-return and never visited the OUTER def's own body — the always-True mis-measurement this wave found live and fixed at the root); the honest slice measures 22 insertions, the pin **3451 → 3441** (a live host's operator gate runs `make -C apps/backend lint-mypy-tests` — pin ≤ 3441). **The escaped residual (Leg 0):** `scripts/bump_status_corpus_p202.py` joins the wrap-pair family's file-level `# ruff: noqa: E501` header (the script landed after session 409's background matrix had passed its scripts-gate rows — the two standing-RED gate-honesty rows close). **The in-step re-aim wave:** the version-family sweep (`scripts/bump_version_pins_p203.py` — the gate modules re-aimed to v1.2.60). The matrix: pytest · vitest · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet 0/0 · mypy tests pin ≤ 3441 (measured 3441) · rls_smoke **17/17 LIVE as ledgersg_app** · e2e:full POST-change (the mobile-nav 17/17 — no TailwindCSS v4 bug, the standing verdict re-proven) · the corpus badge (`scripts/bump_status_corpus_p203.py`; the dev-posture family — the tunnel, the demo credentials, DEBUG — stays IGNORED per the owner's standing instruction).

**P202 (2026-12-13) — the standing-register wave: the P201 forward register's actionable rows, TDD-first (the classification minute in `docs/REMEDIATION_PLAN_2026-12-13_P202.md` §1):** schema rung **v1.2.59 ADD COLUMN ONLY** (`core.app_user.mfa_step_up_scope VARCHAR(32)` — the scope-stamped step-up window, report 7's R5-I2; **the census HOLDS at 42/141** — the v1.2.54/v1.2.57 ADD-COLUMN precedents; a live host applies the §13 idempotent ALTER + COMMENT on BOTH databases), the API guide moves **3.99.8 → 3.99.9**. **The scope-stamped windows:** both factor arms (the TOTP confirm + the webauthn step-up finish) accept the optional registry-validated `scope` (the 403's own disclosure; an unregistered word answers the typed 400 `invalid_step_up_scope`); the gate's coverage rule — a window covers its OWN scope plus every NON-stamped scope, and the two crown jewels (`filing`/`role_grants`) DEMAND a window stamped for themselves (one fresh code no longer opens every gated seam at once; a NULL stamp keeps the shared model for ordinary seams and re-steps-up for the stamped pair — fail-closed, additive, non-breaking); the web `StepUpPrompt` threads its scope into both ceremony POSTs. **The lock-ladder's atomic rung + the REAL TOTP cap:** the rung pick moves INTO the conditional UPDATE as the shared `Case()` on the row's own pre-update `lock_count` (report 7's two-concurrent-crossings race residue — closed in BOTH factor arms; the separate `values_list` read is gone), and the 10th cumulative lock lands `DEVICE_LOCK_CAP_WINDOW` (~100 years — the device lock never self-clears; the recovery-code path is the only self-service exit; the cap copy drops the minutes, the promise since P194 made TRUE); the passkey arm KEEPS the 24-hour wait at its cap (no recovery codes exist there — the asymmetry IS the design). **The hint-cookie Domain knob:** `SESSION_HINT_COOKIE_DOMAIN` (docker/README row 20's registered closure, option 2 — unset keeps the host-only DX posture byte-identical; set = the JS-readable `session_hint` morsel carries `Domain=` so the split-host web origin's JS reads the marker and the pre-flight refresh survives a reload; only the HINT moves — the HttpOnly refresh token stays host-only; the z-sandbox passthrough is `Z_SANDBOX_SESSION_HINT_DOMAIN`). **The mypy tests third slice:** `scripts/annotate_single_line_returns_p202.py` — the single-line-signature class the P199/P200 annotators never owned; 1,449 `-> None` annotations across 232 files, the pin **4314 → 3451** (a live host's operator gate runs `make -C apps/backend lint-mypy-tests` — pin ≤ 3451). **The RC/OVR ADR (the register's named deliverable):** `docs/ADR-P202-RC-OVR-regime.md` — the design contract for the P203+ implementation (the box-mapping verification gate registered; cited-then-coded, never invented). **The rotation runbook:** §12's health-detail token four-step zero-downtime rotation procedure. **The P16 rider:** the UEN row re-verified live (ACRA publishes the format only — the 2026 sources re-checked; the row stays conditional). **The in-step re-aim wave:** the version-family sweep (`scripts/bump_version_pins_p202.py` — 21 gate modules re-aimed to v1.2.59) + the 4 corpus re-aims (the p149/p137/p150 window-priming rows). The matrix: pytest **3537/3537** (+33) · vitest **1287/1287** (155 files; the step-up-prompt rows re-aimed STRONGER) · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet 0/0 · mypy tests pin ≤ 3451 (measured 3451) · rls_smoke **17/17 LIVE as ledgersg_app** · e2e:full **89/89 POST-change** (the mobile-nav 17/17 — no TailwindCSS v4 bug, the standing verdict re-proven) · the corpus badge 4877 → **4910** (`scripts/bump_status_corpus_p202.py`; the dev-posture family — the tunnel, the demo credentials, DEBUG — stays IGNORED per the owner's standing instruction).
**P201 (2026-12-13) — the audit-residual wave: the five 2026-12-12 independent audits' validated residuals, TDD-first (the classification minute in `docs/REMEDIATION_PLAN_2026-12-13_P201.md` §1):** schema rung **v1.2.58 TRIGGER-BODY-ONLY** (`gst.enforce_gst_period_overlap`'s sibling predicate extends ACROSS TYPES — an F5 candidate refuses against F5 siblings of any status AND against FILED/AMENDED **F8** siblings; **the census HOLDS at 42/141** — a function body moves neither the object nor the policy count; a live host applies the §13 idempotent `CREATE OR REPLACE FUNCTION` block on BOTH databases), the API guide moves **3.99.7 → 3.99.8** (FIVE REAL behavior changes: the unified TOTP refusal word **`invalid_totp`** — the confirm arm's `invalid_totp_code` retires, the per-endpoint field names stay their contracts; the contact create EXPOSES `contact_type` [CUSTOMER/SUPPLIER/BOTH, case-insensitive, normalized to the DB CHECK's UPPERCASE vocabulary, the flags derived, unknown words refused]; the document ROLE GATE [`contact_not_supplier` on PURCHASE_* / `contact_not_customer` on SALES_*]; RELATIVE pagination `next`/`previous` [the serving Host no longer bakes into the cursor]; the typed `gst_rate_negative` refusal] + the rung's typed 409 + the health provenance [the version derives from the INSTALLED package + the ADDITIVE `build_sha` key when `LEDGERSG_BUILD_SHA` is injected] + the `return_already_filed` FILED/AMENDED copy + the `filing_frequency_conflict` unknown-frequency refusal + the FORWARD monthly anchor). **The audits' one High (the IGDS file-seam gate):** `file_return`'s 18/20 re-derivation ran UNCONDITIONALLY — a non-IGDS org's FILED receipt leaked the IGDS Boxes 18/20; `_derive_igds_boxes` (the one `igds_approved` read under the existing lock, the identity arm for IGDS, the zero arm for the general filer) now threads through compute-initial, compute-final AND the file seam; the P99/A11 REVIEWED `box19` override capture SURVIVES through the identity arm (the typed `igds_section_requires_approval` refusal, never a 500). **The web safe-redirect guard:** the three login sites' `startsWith("/")` checks were backslash-blind (`/\evil.com` normalizes same-origin) — the shared `safeRedirect` (new-URL origin-checked, backslash-refused) adopts at all three. **The backend Docker build-provenance batch:** the compose `x-backend-build` anchor (the shared build config + the `LEDGERSG_DOCKER_BUILD_SHA` → Dockerfile ARG forward — deliberately NOT re-declared in the runtime anchor, an empty re-declaration would clobber the image's ENV bake), the Dockerfile's `ARG`/`ENV` bake, the orchestrator's seamless default (`compose_cmd` exports the checkout's HEAD SHA on every invocation — a persisted `.docker.env` SHA would go stale after a git pull; the `version` probe surfaces the checkout + the LIVE image's version/build_sha pair — the stale-image drift detector), and the health checker's fail-soft `_provenance_suffix` parse (an HTML body is never a provenance claim). **The env knob:** `LEDGERSG_BUILD_SHA` (additive — absent knob, absent key; templated in `.env.example`, zero-drift re-verified). **The dep pins:** `django-ratelimit==4.1.0` + `requests==2.34.2` (the mirror-validated versions). **The in-step re-aim wave:** 26 test files + the docker coherence chain (the v1.2.58 header pair + the P196 control's stronger forward contract + the p99 box19-capture pin + the p158/p111 FORWARD-anchor pins + the p26 peppol pagination pin + the p151 as-filed hash pin + the mfa-card mock unify). The matrix: pytest **3504/3504** (+53) · vitest **1287/1287** (155 files, +8) · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet 0/0 · mypy tests pin ≤ 4314 (measured 4312) · rls_smoke **17/17 LIVE as ledgersg_app** · e2e:full **89/89 POST-change** (the mobile-nav 17/17 — no TailwindCSS v4 bug, the standing verdict re-proven) · the corpus badge 4816 → **4877** (`scripts/bump_status_corpus_p201.py`; the dev-posture family — the tunnel, the demo credentials, DEBUG — stays IGNORED per the owner's standing instruction).
**P200 (2026-12-12) — the mirror-residual wave (the classification minute in `docs/REMEDIATION_PLAN_2026-12-12_P200.md` §1):** NO schema rung (the census HOLDS at 42/141); NO API contract change (the guide stays 3.99.7); NO new env knobs. **The CORS knob binds in dev:** `CORS_ALLOW_ALL_ORIGINS = not config("CORS_ALLOWED_ORIGINS", default="")` in `config/settings/development.py` — the operator's explicit knob (env var or the `.env` line) turns allow-all OFF and the explicit list binds; unset keeps the DX default; live-proven (the allowed origin reflected exactly, the attacker origin refused — no CORS header). **The register-flip guard:** the mirror's third app bug (fixed in `e0bd9436`) gains its native vitest row — proven red on revert, green on restore. **The mypy tests second slice:** the annotator's `--rewrap` extension (the E501 class, one-param-per-line at the def's indent) — 159 annotations across 45 files, the pin 4473 → 4314; a live host's operator gate runs `make -C apps/backend lint-mypy-tests` (pin ≤ 4314). Backend 3449 → 3451; web 1278 → 1279 (154 files); e2e 89; badge 4813 → 4816.
**P199 (2026-12-12) — the standing-register wave (the classification minute in `docs/REMEDIATION_PLAN_2026-12-12_P199.md` §1):** NO schema rung — the census HOLDS at 42/141 (v1.2.57 stays); NO API contract change (the guide stays 3.99.7); NO new env knobs (`.env.example` re-verified zero-drift). **The hooks-tier thin siblings:** `use-policies` + `use-toast` gained their FIRST test modules (9 + 11 rows) and `use-reports` its pagination/detail/create/F7 rows (+7) — the P183 register's own named list; the module's own TDD find fixed the stamped-window singular copy ("a enrolment window" → "a fresh enrolment window"). **The mypy tests ratchet is BORN:** `scripts/mypy_ratchet.py --tests` + the pin `scripts/.mypy_tests_baseline` (the birth measure **4647 → 4473** — the fixture-typed annotator's first slice, the conftest's own return types, never `Any`; 600 annotations across 65 files; the E501/re-wrap class stays in the register's tail) + the Makefile `lint-mypy-tests` gate — the two-tree convention upgraded from "excluded" to "PINNED, shrink-only": a live host's operator gate runs BOTH `make -C apps/backend lint-mypy` (product, pin 0) and `make -C apps/backend lint-mypy-tests` (tests, pin ≤ 4473). **The RC/OVR regime disclosure:** the turnover banner names the monitor's target class (the domestic unregistered business — the reverse-charge and overseas vendor registration regimes assess separately; the ADR-P182 out-of-scope note made user-visible; copy-only). **The cycle's live find (the sandbox-rebuild lesson):** the SKILL §3's blanket app-role grant block run AFTER the schema load silently DEFEATS the §15 statutory REVOKEs (`REVOKE DELETE ON gst.return/journal.entry FROM ledgersg_app`, `REVOKE UPDATE, DELETE ON audit.event_log`) — the fresh-rebuild first run failed exactly one p119 row until the REVOKEs were re-applied; the SKILL §3 carries the re-REVOKE rider (grant, then re-REVOKE the statutory set).
**P198 (2026-12-12) — the probe-ladder wave (the classification minute in `docs/REMEDIATION_PLAN_2026-12-12_P198.md` §1):** schema rung **v1.2.57 ADD COLUMN ONLY** (`core.webauthn_credential` gains the three v1.2.54 `totp_device` ladder columns verbatim — `failed_attempts`/`locked_until`/`lock_count`; **the census HOLDS at 42/141**; NO new policy, NO trigger change, NO index; a live host applies the §13 idempotent ALTERs on both databases), the API guide moves **3.99.6 → 3.99.7**. **The M-2 twin (P194's own registered forward row):** the passkey arm's no-ceremony `webauthn_required` probe CHARGES the user's whole live credential set (the F() + conditional-UPDATE lock — the P146/F-01a doctrine; the escalating 15 min → 1 h → 24 h window keyed on the cumulative `lock_count`, the shared `mfa_service` constants); the all-locked probe answers the NEW typed `webauthn_locked` (the minutes-carrying `mfa_locked` mirror — at the cap rung the honest WAIT copy, never the recovery-code hatch the passkey arm does not have); the assertion finish gates the PRESENTED locked credential (an unlocked SIBLING still finishes — the multi-device recovery path); a successful assertion resets the whole live set's ladder; the account lockout counter stays untouched (the password was right — the standing doctrine). **L-02-r2's consumer half:** the web reports page adopts the paginated returns list (the `useGSTReturns` page params + the shared `TablePagination` — the contacts mirror; the year change batches the restart into the same event, the org switch rides the render-time reset). **The outbox forward row's deployment seam:** §6c's dispatcher cron contract (the command is the seam — the 5–15-min cadence, the `--commit` gate, the lease/retry semantics). **The live find:** `rls_smoke.py`'s default log discovery is now family-aware (the targeted base's own log family wins — the :8000 canonical log's active DEBUG writes always won the naive mtime max; the SKILL's canonical `/tmp/rls_backend.log` joins the candidates). **The matrix:** pytest **3446/3446** (7:21; +15 exactly — 6 rung + 9 charge, first-pass arithmetic match) · vitest **1250/1250** (152 files; +5) · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet 0/0 · rls_smoke **17/17 LIVE as ledgersg_app** · e2e:full **89/89 POST-change** · the corpus badge follows the manifest (see `scripts/status_manifest.json`; backend 3431 → 3446, web 1245 → 1250, badge 4762 → 4782); mobile-nav 17/17 — no TailwindCSS v4 bug.
**P197 (2026-12-12) — the outbox wave (the classification minute in `docs/REMEDIATION_PLAN_2026-12-12_P197.md` §1):** schema rung **v1.2.56 ADD TABLE ONLY** (`core.email_outbox` — the durable TRANSPORT evidence for every outbound email; the census **41/137/35 → 42/141/36**; the p133 covered-table pin 36 → 37; a live host applies the §13 idempotent block on both databases), the API guide moves **3.99.5 → 3.99.6**. **The generic email outbox (the P128-era standing register row):** `queue_email()` writes the PENDING row in-transaction; the send sites dispatch-at-queue-time best-effort (a send failure NEVER fails the business request); the management command `manage.py dispatch_email_outbox [--commit] [--batch-size N]` (the P185 precedent, dry-run by default) drains PENDING + reclaims expired 15-minute leases, bounded retries → the terminal FAILED, two concurrent sweeps cannot double-claim (FOR UPDATE SKIP LOCKED); the six send sites routed (verification, password-reset, invitation, breach-alert, filing-reminder — its own P186 dedup triple stays the BUSINESS evidence — and the invoice multi-part keeps its own send + the queue routing row); the transport is UNCHANGED (the console backend in dev — the e2e token channel byte-identical); NO new env knobs. **The verified-email gates (report 1's L-1-r1's full closure, forward-registered in P196 §3):** the login ceremony answers the SAME state-blind 401 for an unverified account with the CORRECT password that a wrong password answers (the M-04/P142 doctrine; the lockout counter untouched; the calm re-mint guarded to once per 15 minutes) — the register→login chain enumeration oracle DIES; the refresh answers the typed `email_verification_required` WITHOUT blacklisting (the verify confirm restores rotation); the webauthn finishes gate after the assertion proof; `POST /organisations/` refuses the typed `email_not_verified` BEFORE any seed (the P154 shape — nothing partial); the web register journey retires the auto-login chain (register → the emailed link → sign in). **The matrix:** pytest **3431/3431** (6:21; +42 the four modules; the first pass 3429+2 — the stale p104/p98 docker pin pair re-aimed + re-proven) · vitest **1245/1245** (151 files) · tsc 0 · eslint 0E/0W · ruff ×2 0 · mypy ratchet 0/0 · rls_smoke **17/17 LIVE as ledgersg_app** (the register → verify-email → login chain the split wrote, proven against the running :8001; the token read normalizes the console backend's quoted-printable `=3D`/`=\n` wraps) · e2e:full **89/89 POST-change** · the corpus badge follows the manifest (see `scripts/status_manifest.json`; backend 3389 → 3431, web 1244 → 1245, badge 4719 → 4762); mobile-nav 17/17 — no TailwindCSS v4 bug.
**P196 (2026-12-12) — the 2026-12-12 audit pair's listing/UX wave (the classification minute in `docs/REMEDIATION_PLAN_2026-12-12_P196.md` §1):** NO schema rung (every leg is code/copy — the census HOLDS at 41/137/35; the §13 v1.2.55 rung row stands as landed in P195), the API guide moves **3.99.4 → 3.99.5**. **The paginated returns list (report 2's L-02-r2):** `GET /{org_id}/gst/returns/` joins the P24/BE-M1 additive pagination contract — `?limit=N&offset=M` answers `{results, count(TOTAL), next, previous}` with the deterministic `-period_start, id` order; without `limit` the response stays byte-identical `{results, count}`; the request is SQL-bounded (the P28 pushdown family's fifth surface). **The calm register (report 1's L-1-r1):** `POST /auth/register/` answers the SAME 201 `{message}` body for a fresh address (the account is created) and a taken one (nothing happens — the enumeration oracle is dead); NO tokens mint at register (the login ceremony is the only minting step); the web completes register → the automatic login with the credentials just chosen (the user-visible journey unchanged); the register→login chain oracle is documented residual (bounded by the 5/hour/IP rate limit + the account-creation trail) — the full closure is the verified-email gate, forward-registered with the outbox wave. **The tax-code row truth (report 1's L-3-r1):** the LIST rows gain the additive `is_current` (the window covers today, never the filter's echo) + `effective_to`; the default list keeps the full rate history (the P14/M-10 band-dedup); `?effective_on=` stays the as-of affordance. **The format-only UEN disclosure (report 1's L-7-r1):** ACRA publishes no checksum (re-verified live) — the refusal copy + the web org-creation helper disclose the scope ("format validation only — the check letter is not verified"); the audit's own arbitrary-check-letter examples stay ACCEPTED, pinned by test. **The F8-segment re-derivation (the P195-registered edge):** an F5 filed inside a live F8's window re-derives the F8's `period_start` under the F8's row lock (a REVIEWED F8 re-enters COMPUTED, stamps cleared; the degenerate tail reuses the F5's own bounds — the creation clamp mirrored; FILED/AMENDED F8s never touched). **The matrix:** the corpus badge follows the manifest (see `scripts/status_manifest.json`); mobile-nav 17/17 — no TailwindCSS v4 bug.
**P195 (2026-12-12) — the 2026-12-12 audit pair's F8 statutory wave (the classification minute in `docs/REMEDIATION_PLAN_2026-12-12_P195.md` §1):** schema rung **v1.2.55 ADD COLUMN ONLY** (`gst.retained_asset.acquired_as_going_concern boolean NOT NULL DEFAULT FALSE` — the census HOLDS at 41/137/35; a live host applies the §13 idempotent ALTER on both databases), the API guide moves **3.99.3 → 3.99.4**. **The retained-asset conjunct (report 2's H-06):** the $10,000 test's class is the CONJUNCT — `input_tax_claimed OR acquired_as_going_concern` (IRAS "Cancelling GST Registration": "assets on which input tax has been claimed; and any assets which were obtained by you as part of the business assets transferred to you as a going concern") — at the checklist's threshold sum, `declare_final_return`'s cross-check (the declared total must equal the conjunct sum), and the declaration JSONB's additive `threshold_class_sum` key; the MES/A3PL deemed-claimed class rides `input_tax_claimed` itself; NO historical inference (pre-rung rows read FALSE). **The bounded segment + the due date (report 2's M-07):** the F8's segment derives from FILED/AMENDED periods bounded by the deregistration date (a future-dated DRAFT can no longer move it past the end); the typed `outstanding_returns_unfiled` refusal at creation AND finalization (the IRAS "File all outstanding GST returns" order); the due date ONE CALENDAR MONTH after the period end preserving the day, month-length clamped (14 Nov → 14 Dec — the disclosure block's own "1 month after" copy finally holds). **The review invalidation (report 2's M-10):** every schedule/declaration mutation on a REVIEWED F8 returns the row to COMPUTED with the reviewer stamps cleared (the P158 precedent — the stamps die with the status they certify); the FILED record stays immutable. **The checklist truth (report 2's L-01):** the `box1_box6_routed` item requires BOTH boxes with the 9% reconciliation observation + the override-reason rider (never_blocks_filing unchanged). **The matrix:** the corpus badge follows the manifest (see `scripts/status_manifest.json`); mobile-nav 17/17 — no TailwindCSS v4 bug.
**P194 (2026-12-12) — the 2026-12-12 audit pair's auth/session wave (the classification minute in `docs/REMEDIATION_PLAN_2026-12-12_P194.md` §1):** schema rung **v1.2.54 ADD COLUMN ONLY** (`core.totp_device.lock_count integer NOT NULL DEFAULT 0` — the cumulative lock ledger; the census HOLDS at 41/137/35), the API guide moves **3.99.2 → 3.99.3**. **The auth/session head (report 2's H-05):** the header-gated refresh-body split — the four token-minting surfaces render `tokens.refresh` in the JSON body ONLY for the explicit API-client header `X-LedgerSG-API-Client: v1` (the browser envelope carries `access` + `access_expires` only; the cookie serves rotation); the refresh + logout views honour the body `refresh` field only with the same header (a live host's API clients add the header; the browser contract is unchanged). **The forced-reset re-check (report 2's M-05):** a flagged user's refresh BLACKLISTS the presented token and answers the typed 401 `password_reset_required` (the audit's revoke-then-refuse). **The state-blind passwordless begin (report 2's M-04):** locked/flagged/inactive/passkey-less/unknown emails answer the same begin shape; the gates fire at the assertion finish. **The guarded WebAuthn pre-check (report 2's M-09):** malformed `authenticatorData` (invalid base64 / undersized / oversized) answers the typed 400 `webauthn_verification_failed`, never a 500. **The step-up scope registry (report 2's M-08):** `require_step_up` validates scope membership (fail-closed on drift) + FIVE new gates — `passkey_removal`, `org_deactivation`, `gst_registration`, the conditional `gst_settings` subset, `bank_details` (the P150 tier doctrine binds each; the frontend wires the shared StepUpPrompt on the passkey card, the GST surfaces and the bank-account edit). **The TOTP escalating ladder (report 1's M-3):** lock #1 15 min → #2 60 min → #3+ the 24-hour cap on the cumulative `lock_count`; at ≥ 10 the `mfa_locked` answer carries the recovery-code remedy copy; each lock emits `MFA_DEVICE_LOCKED`; a valid code or a recovery code resets the ladder. **The honest `mfa_required` posture (report 1's M-2):** the doc surfaces move to the truthful wording (the challenge FOLLOWS a correct password — the second factor bounds the attacker) + the no-code response joins the device-scoped 5-strike counter (the oracle's budget joins the ladder; the two-request login's success resets it). **The matrix:** the corpus badge follows the manifest (see `scripts/status_manifest.json`); mobile-nav 17/17 — no TailwindCSS v4 bug.

**P193 (2026-12-12) — the 2026-12-12 audit pair's statutory data-integrity wave (the classification minute in `docs/REMEDIATION_PLAN_2026-12-12_P193.md` §1):** schema rung **v1.2.53 TRIGGER-ONLY** (the census HOLDS at 41/137/35), the API guide moves **3.99.1 → 3.99.2**. **The statutory head (report 1's H-1 + report 2's H-02):** the F5 period-overlap trio — the frequency binding (`create_return_periods` derives the frequency from `core.organisation.gst_filing_frequency`; a conflicting body answers the typed 400 `filing_frequency_conflict`), the overlap refusal (a partially-overlapping create answers the typed 409 `overlapping_period` naming the conflict; exact duplicates stay the idempotent skip's jurisdiction), the filed gates (`generate_f5`/`file_return` refuse the typed 409 `overlapping_filed_period` when the window overlaps a FILED/AMENDED sibling — F5-vs-F5 only, the F7 exemption holds), and the DB backstop `gst.enforce_gst_period_overlap()` (the org-row FOR UPDATE serialisation; a live host applies the rung block per §13). **The IGDS pair (report 2's H-03):** the apportionment block re-derives Boxes 18/20 only for IGDS orgs + the SQL twin `gst.compute_f5_return` gains the `v_igds` predicate (the same §13 rung's FUNCTION-BODY rider — re-apply the function after the trigger block). **The frontend pair:** `method="post"` on the three credential forms (report 2's H-01 — the no-JS password-into-URL leak) + the eslint trio (0E/0W). **The service repairs:** `ObjectDoesNotExist` → the typed 404 envelope in the central handler (report 1's M-1 — every unguarded `.get()` site inherits it), the config-derived `access_expires` (L-5/M-06), the derived `filed_late`/`days_late` on the FILED/AMENDED surface (M-4), the true generation route in the file-refusal remedy text (L-4). **The health gate (L-2):** `HEALTH_DETAIL_TOKEN` — UNSET keeps the full detail body (the Docker healthcheck + readiness contracts hold); SET shrinks the public body to status/connectivity/version with the in-network `X-Health-Token` channel (the knob is templated in `apps/backend/.env.example`; both compose stacks + `check_docker_health.py` send it). **The matrix:** the corpus badge follows the manifest (see `scripts/status_manifest.json`); mobile-nav 17/17 — no TailwindCSS v4 bug.
**P192 (2026-12-11) — the advisory PG-guard note (audit 1's AUD-14 COMPLETED, the register's LAST action row — the 2026-12-11 audit pair's action rows are now ALL closed; the classification minute in `docs/REMEDIATION_PLAN_2026-12-11_P192.md` §1):** NO schema rung (the census HOLDS at 41/137/35), the API guide stays **3.99.1**. **The one-flag wave:** `docker/run_tests.sh`'s schema load gains `-v ON_ERROR_STOP=1` (the P179 wave's one missed edge — the `docker/` family's own test-runner; the guard becomes the hard refusal it was designed to be). **The class pin:** the p110 Docker-gate family's new census row — every `psql` load of `database_schema.sql` in the `docker/` family's scripts carries the flag (a NEW edge script loading unflagged fails a gate, not a review). **The e2e closure:** the P190/P191 carried caveat PROVED this cycle — e2e:full **89/89** with the v3 boundary-wait ceremony code (the mfa journey's disable leg through the step-up gate; the 27 P191-cycle failures were the one-root cascade). The matrix: pytest 3200 · vitest 1237 · tsc 0 / eslint 0E · ruff ×2 0 · mypy 0/0 · rls_smoke 13/13 · mobile-nav #170 17/17 (no TailwindCSS v4 bug) · the corpus badge 4523.
**P191 (2026-12-11) — the compliance-wording product copy (audit 1's AUD-13 COMPLETED, the standing register's head — the classification minute in `docs/REMEDIATION_PLAN_2026-12-11_P191.md` §1):** NO schema rung (the census HOLDS at 41/137/35 — the wave is copy + gate code), the API guide stays **3.99.1** (copy-only). **The neutral wording:** the label surfaces carry "IRAS F5-Ready" (the README tagline, the layout title, the not-found echo, the shell footer); the layout description carries the audit's own sentence ("Prepares IRAS GST F5 figures (submission on myTax)"); the README badges say what the platform does ("IRAS F5 Preparation") and what the register does ("audit findings triaged" — the P183–P191 waves are a living triage); the § header → "IRAS F5 Preparation"; the poster's meta count follows the manifest (the drift find). **The citations stay:** Reg 11, the 5-year floor, the statutory basis, the partial-exemption — the platform implements what the regulation says; the ASSERTION is banned, never the CITATION. **The gate:** `test_claims_wording_p191.py` (12 rows — the banned-phrase census across the root docs + the web src + the backend apps + the badge block, the required-wording rows [the myTax truth PINNED], the poster-count pin, the over-scrub guard); the p118 claims-registry gate stays 9/9. **The live finds:** the root-census dir-branch (the node_modules build-state find — the tracked-content doctrine now applies to dirs), the p190-script splice residue repaired (the SKILL §8 + DEPLOYMENT §7 lines). The matrix: pytest 3199 · vitest 1237 · tsc 0 / eslint 0E · ruff ×2 0 · mypy 0/0 · rls_smoke 13/13 · mobile-nav #169 17/17 · e2e:full 89/89 (the P190 caveat CLOSED) · the corpus badge 4522.
**P190 (2026-12-11) — the MFA-deactivation step-up gate (audit 1's AUD-08 COMPLETED, the standing register's head — the classification minute in `docs/REMEDIATION_PLAN_2026-12-11_P190.md` §1):** NO schema rung (the census HOLDS at 41/137/35 — the gate is service+view+UI code), and the API guide moves **3.99.0 → 3.99.1** (the deactivate row joins the six-seam step-up family — §12.10's own list is the doc surface). **The service:** `deactivate(user, password, sid)` — the `require_step_up(scope="mfa_deactivate")` gate between the device read and the P184 atomic tail; the password gate stays FIRST (the P145 lockout counter), the factor-less caller keeps `mfa_not_enabled`; the privileged clause satisfied BY DESIGN (one factor per user — the window IS the possession proof). **The view:** `actor_sid(request)` threads the caller's token lineage; the 403 family propagates intact. **The UI:** the mfa-card joins the StepUpPrompt family (the 403 branch + the re-fire + the cancel — 3 vitest rows; the web corpus 1234 → 1237). **The in-step re-aim:** the p136/p184/p146 doctrine rows (7) + the p136 view row's both-arms contract. The gates: `test_mfa_deactivate_step_up_p190.py` (14 rows, RED 13/1 → GREEN 14/14). The matrix: pytest 3187 ×2 · vitest 1237 · tsc 0 / eslint 0E · ruff ×3 0 · mypy 0/0 · rls_smoke 13/13 · mobile-nav #168 17/17 · e2e:full 89/89 · the corpus badge 4510.
**P189 (2026-12-11) — the F8 retained-asset schedule (audit 2's M-08 COMPLETED, the standing register's head — the classification minute in `docs/REMEDIATION_PLAN_2026-12-11_P189.md` §1):** ONE schema rung (**v1.2.51 → v1.2.52, ADDITIVE-ONLY** — `gst.retained_asset` [the OMV + the `input_tax_claimed` historical fact + the `going_concern_transfer` flag, UNIQUE(return_id, description), §17b four-policy RLS, the P133-class audit trigger, the explicit app-role grant] + `gst."return".retained_asset_declaration` [JSONB, the P151 NULL-is-honest shape]; the census **40/133/35 → 41/137/35** — apply the rung per §13's new v1.2.52 step: extract the block from the "P189. The retained-asset schedule rung" marker to the GRANT line and `psql -f` it), and the API guide moves **3.98.0 → 3.99.0** (three NEW endpoints: POST/DELETE `/gst/returns/{id}/retained-assets/…` + POST `/gst/returns/{id}/declare-final/`; two NEW F8-detail keys + the declaration echo — every existing contract unchanged). **The service surface:** `add_retained_asset` / `remove_retained_asset` (the org-scope + F8-only + DRAFT/REVIEWED gates via the shared `_get_f8_for_declaration` seam; the IntegrityError surfaces as the typed `retained_asset_duplicate`) + `declare_final_return` (the three explicit declarations with the cross-checks: the stated total vs the claimed-class sum with BOTH numbers in the refusal, the none-requires-empty refusal, the going-concern uniformity refusal, the FILED immutability refusal) + `build_final_return_checklist` (the five-row READ surface, `never_blocks_filing: True` — the reg-28/P111 doctrine: never a file_return gate). **The platform never computes the output tax** — Box 1/6 stays the operator's own overrides (the P111 doctrine; the audit's own confidence note). The gates: `test_retained_asset_schedule_p189.py` (16 rows, RED 16/16 → GREEN). The in-step re-pin wave: 26 test files + the Docker coherence chain (`check_docker_health.py` 41/137 + `02-test-db.sh` 41/137) + the doc census surfaces (§4's verify comment, §13's ladder, the SKILL §3/§6 counts). The gates: pytest 3173 ×2 · vitest 1234 · tsc 0 / eslint 0E · ruff ×3 0 · mypy 0/0 · rls_smoke 13/13 · mobile-nav #166 17/17 · e2e:full 89/89 · the corpus badge 4493.
**P188 (2026-12-11) — the bounded corpus reader (audit 2's M-07 COMPLETED, the standing register's head — the classification minute in `docs/REMEDIATION_PLAN_2026-12-11_P188.md` §1):** NO schema rung (the census stays 40/133/35), NO API contract change (the guide stays 3.98.0). **The fix:** `breach_screening_service.py`'s reader is fully streaming — `_probe_corpus` (the line-by-line membership walk, O(1) memory, no set; malformed/partial lines never hits, valid digests still are) + `_count_corpus` (the metadata-only gauge walk; the P153 `{loaded, corpus_entries}` health shape UNCHANGED) + `_over_ceiling` (the NEW `BREACH_CORPUS_MAX_BYTES` knob, default 256 MiB, 0 = unbounded: over → screening OFF loudly — the availability doctrine: never a boot gate, never a login blocker). The P137-era mtime cache (`_CORPUS_CACHE` + its per-mtime frozenset) is DELETED — its value was amortising the set-build that no longer exists; its cost was the O(N) memory the audit named. The knob is templated in `.env.example`. **The gates:** `test_bounded_corpus_reader_p188.py` — 15 rows (RED 5/10 → GREEN 15/15), including the RSS row (a ~1 MiB corpus probes with the RSS high-water delta under 4 MiB). **The mid-cycle finds:** the p188 bump script's §7b splice (a syntax error the scripts-lint gate caught — the README expected-output row is now the script's own surface) + the logger-orphan interaction (a sibling test's `dictConfig(disable_existing_loggers=True)` orphans `ledgersg.security` mid-suite; the ceiling row now probes the module's own `logger` reference — the p103 house idiom). The gates: pytest 3157 ×2 · vitest 1234 · tsc 0 / eslint 0E · ruff ×3 0 · mypy 0/0 · rls_smoke 13/13 · mobile-nav #164 17/17 · e2e:full 89/89 · the corpus badge 4489.
**P187 (2026-12-11) — the ambient-rounding completion (audit 2's M-06 COMPLETED, the standing register's head — the classification minute in `docs/REMEDIATION_PLAN_2026-12-11_P187.md` §1):** NO schema rung (the census stays 40/133/35), NO API contract change (the guide stays 3.98.0 — presentation-only). **The fix:** the residual **60 production `.quantize(` sites across 10 files** now carry `rounding=ROUND_HALF_UP` explicitly — the serializers' presentation surfaces (20), the partial-exemption report blocks (18), decimal_utils' own arithmetic helpers (10: sum_money/multiply_money/divide_money/calculate_percentage/extract_gst_from_inclusive), turnover_monitor's display blocks (4), gst views (3), and the payment/aged/invoicing/invoice-line/tax-code seams (6). The exact-half tie-break at every read boundary is now independent of the caller's thread context (the live probe: `Decimal("1.005").quantize(Decimal("0.01"))` answered `1.00` under the ambient default — the audit's exact scenario; a deliberately-polluted ROUND_HALF_EVEN context is the boundary row's control). **The new AST gate:** `tests/invariants/test_quantize_rounding_p187.py` — 12 rows pinning "every production quantize names its rounding mode" (tests/ excluded: a test may legitimately assert floor behaviour under the default context; the deliberate ROUND_DOWN truncation class stays explicit and admitted; the measured 74-call production population pinned). **The public contract answer (the audit's second ask):** public line nets ARE 2dp statutory bases at every read surface (the P146/F-14 doctrine — the raw 4dp storage figure never leaks; the presentation quantize IS the boundary). RED-first at `853b87b4`: 4 failed / 8 passed → 12/12. **The cycle's own live find:** the root `.pytest_cache` artefact (a root-level pytest invocation — collecting the excluded `skills/` tree — created it, and the P186 `git add -A` tracked it); repaired (untracked, removed, `.gitignore` gains `.pytest_cache/`) and the lesson pinned in the sandbox SKILL §8: **run pytest from `apps/backend/` only**. The gates: pytest 3142 ×2 · vitest 1234 · tsc 0 / eslint 0E · ruff ×3 0 · mypy 0/0 · rls_smoke 13/13 · mobile-nav #162 17/17 (no TailwindCSS v4 bug) · e2e:full 89/89 · the corpus badge 4462.
**P186 (2026-12-11) — the filing-reminder delivery outbox (audit 2's M-05, the standing register's head — the classification minute in `docs/REMEDIATION_PLAN_2026-12-11_P186.md` §1):** ONE schema rung (**v1.2.50 → v1.2.51, ADDITIVE-ONLY, the FIRST new table since P139** — `gst.reminder_delivery`: the census moves **39/129/34 → 40/133/35**), NO API contract change (the guide stays 3.98.0 — the sweep's return dict gains the `deduped`/`failed` beat-log keys only, additive; the beat task seam is byte-identical). **The outbox contract:** every send is CLAIMED against the durable row whose UNIQUE `(return_id, milestone_day, recipient_email)` is the audit's own dedup triple — claim-first (the INSERT's IntegrityError arm IS the ON CONFLICT DO NOTHING, savepoint-wrapped so a caller's ambient transaction survives the refusal), send, then stamp `sent_at`; the 15-minute claim lease (`claim_expires_at`) re-takes a crashed worker's expired unstamped claim, a stamped row is NEVER re-claimed (the evidence is final); the milestone key is the SET MEMBER (14 / 3 / -1), never the calendar date. **The partial-failure shape (the audit's org-A/org-B scenario):** the per-recipient claim→send→stamp loop isolates orgs — A's stamped evidence survives B's send failure, the retry re-enters and B re-claims while A dedupes (NEVER re-sent). The §17b four-policy RLS set, the P133-class audit trigger (`trg_audit_reminder_delivery`), the explicit app-role grant, the `REMINDER_SENT` vocabulary word at all five action-CHECK sites (the P152 DNC precedent), and the `('gst','reminder_delivery')` entity-whitelist pair (the P96/P104 live-row doctrine) land with the table. The gates: `tests/gst/test_reminder_outbox_p186.py` (12 rows — the two idempotence rows [a same-day rerun sends nothing; a later-day rerun dedupes the same milestone], the two partial-failure rows [the audit's own scenario: B's failure leaves A stamped; the retry delivers B and dedupes A], the two claim-semantics rows [the live lease holds; the expired lease re-claims; the stamped row is final], the two evidence rows [the sent_at stamp + the DB trigger row; the five-site vocabulary pin], the two schema rows [the 40/133 census; the UNIQUE's live refusal], the two regression rows [the unstaffed org still warns; the task seam unchanged]; RED-first at `78368d06`: 11 failed / 1 passed).
**P185 (2026-12-11) — the ceremony serialization + the reseal completion (audit 2's M-03 + M-02, the standing register's head — the classification minute in `docs/REMEDIATION_PLAN_2026-12-11_P185.md` §1):** ONE schema rung (**v1.2.49 → v1.2.50, INDEX-ONLY**: `core.webauthn_challenge` gains the partial-unique index `uq_webauthn_challenge_live_kind` — ONE unconsumed challenge row per (user, kind); the census UNCHANGED at 39 objects / 129 policies / 34 covered tables), NO API contract change (the guide stays 3.98.0 — both repairs are service-internal; the two new typed refusals `mfa_enrolment_conflict` / `webauthn_challenge_conflict` ride the existing error envelope). **M-03 (the begin-ceremony serialization):** every begin path — `begin_enrollment` (TOTP) + `_mint_challenge`'s four WebAuthn callers (registration / login / passwordless / step_up) — takes the AppUser row FOR UPDATE inside ONE `transaction.atomic()` block FIRST (the P146 per-device doctrine lifted to the user row: the account itself is the serialization point), then the supersede/mint runs inside the SAME block; the webauthn supersede now consumes ALL unconsumed same-kind rows (an expired-but-unconsumed row is already dead — the TTL is its own lifecycle; consuming it keeps the index predicate IMMUTABLE: NOW() cannot ride an index predicate — the rung's live design note). Two parallel begins can no longer interleave read/revoke/create or supersede/mint sequences around each other; the loser answers the typed conflict refusal (the `uq_totp_device_live` / the new `uq_webauthn_challenge_live_kind` DDL backstops catch any future begin that skips the lock — never an uncontrolled IntegrityError 500, the audit's own "uncontrolled failure" note closed). **M-02 (the reseal completion):** the NEW `python manage.py mfa_reseal_devices` batch command — dry-run by default (`--commit` writes), bounded (`--batch-size`, `--sleep`), resumable (each row's write is its own committed atomic unit; a killed run's mixed state is completed by a re-run), verify-before-write (the candidate envelope round-trips under the PRIMARY before the stored row is replaced), fail-closed accounting (an unsealable row is reported by id — never the secret — the healthy rows still re-seal, the command exits non-zero), zero secret logging; the §12.9 rotation runbook's "re-seal lazily as users re-verify" sentence is replaced by the command's dry-run/commit/resume procedure (the completion mechanism the lazy story never was — dormant users' rows complete too; the E098 drift probe stays the completion check). The gates: `tests/security/test_mfa_ceremony_serialization_p185.py` (12 rows — the two supersede observables, the two typed-conflict refusals [the DDL backstops], the four reseal rows [dry-run inert / commit reseals / idempotent no-op / the unknown-key failure reported], the two source-gate rows [the lock-before-mint order + the no-secret-logging walk], the two single-ceremony happy paths; RED-first at `c6f6a056`: 7 failed / 5 passed).
**P184 (2026-12-11) — the MFA lifecycle audit criticality (audit 2's M-01, the standing register's head — the classification minute in `docs/REMEDIATION_PLAN_2026-12-11_P184.md` §1):** NO schema rung (**v1.2.49 holds; the census UNCHANGED at 39 objects / 129 policies / 34 covered tables**), NO API contract change (the guide stays 3.98.0 — the emission contract is service-internal, the four lifecycle endpoints' request/response shapes are byte-identical). The repair: the four state-mutating audit emissions — `MFA_ENABLED` (arming TOTP), `MFA_DISABLED` (the disarm), `MFA_PASSKEY_ADDED` (planting a credential), `MFA_PASSKEY_REMOVED` (stripping a credential) — become `critical=True` (the P126 `AuditEventLog.emit` fail-closed mechanism: the emit re-raises after logging at ERROR, the caller's transaction rolls back) and each lifecycle method wraps its mutation tail in ONE `transaction.atomic()` block: a lifecycle change that cannot be audited does not happen (the P126 membership model, made self-sufficient — the ambient ATOMIC_REQUESTS transaction still covers the view path). The two observability words — `LOGIN`, `MFA_STEP_UP` — stay fail-open per the audit's own residual-availability arm, minuted in the plan (a degraded audit writer must never refuse a legitimate login or step-up); both helpers (`mfa_service._emit_mfa_audit`, `webauthn_service._emit_audit`) gain the `critical: bool = False` kwarg — the critical leg emits without the blanket swallow, the default leg keeps the loud-swallow contract exactly. `finish_registration`'s emission MOVES INSIDE the method's existing atomic block (the credential write + the conditional challenge consumption + the emission as one unit); `confirm_enrollment`'s failure-accounting paths (the wrong-code lockout counter) stay OUTSIDE the block on purpose — the lockout ledger survives the typed refusals. The gates: `tests/security/test_mfa_emit_criticality_p184.py` (12 rows — the four classification rows [the critical kwarg per lifecycle action], the four rollback rows [surgical fault-injection, the state asserted unchanged], the two fail-open pins [the residual-availability minute], the two happy paths [critical is not fragile]; RED-first at `16c35dbe`: 8 failed / 4 passed). The verification: pytest **3106/3106 ×2** · vitest **1234/1234** (150 files) · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff ×3 gates (the new bump script passes the scripts gate) · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav 17/17 — verdict #156 POST-change: NO TailwindCSS v4 bug · e2e:full 89/89 (6.3 m) · the corpus/census/Docker/docs-index/env static gates green post-bump · the session-379 screenshots 8/8 (slots 2136–2143). The corpus batch: backend 3094 → **3106** (+12), web 1234 unchanged, e2e 89 unchanged, the badge 4414 → **4426**, moved by `scripts/bump_status_corpus_p184.py`.

**P183 (2026-12-11) — the F5 Box-13 P&L sourcing (audit 2's H-03 + audit 1's AUD-06/M-08, the standing register's head, ADR-P183-governed — `docs/ADR-P183-box13-pl-sourcing.md`) + the corpus/doc alignment batch:** schema rung **v1.2.49 ADDITIVE-ONLY** (gst."return" gains `box13_document_basis NUMERIC(19,4) NOT NULL DEFAULT 0` + `box13_gl_variance NUMERIC(19,4) NOT NULL DEFAULT 0` — the disclosed reconciliation pair persisting through the review/file lifecycle, the P120 legacy_fallback_rows precedent; the census UNCHANGED at 39 objects / 129 policies / 34 covered tables: no new tables, no new policies; the idempotent `ADD COLUMN IF NOT EXISTS` ALTER on BOTH databases — the §13 ladder row above). The statutory basis: Box 13 = the period's P&L operating revenue — the GL journal read on REVENUE-typed accounts (`coa.account_type.code = 'REVENUE'`, the seeded 4000/4117/4200/4300 family via the FK with the VARCHAR fallback), netted `base_credit - base_debit` (the SGD base columns), the entry date within the F5 window. The IRAS exclusions ride the COA (the type-7 OTHER_INCOME family — grants, disposal gains — and the liability family never feed it; journal-only revenue IS included — the P&L truth the document-sum can never see); the pre-P183 document-sum survives as the DISCLOSED reconciliation basis + the variance (a non-zero variance WARNs through the P120 pattern: the service log + the serializer warnings array + the F5 panel's note); the supply-side boxes (1-8, 14) are UNCHANGED — one return, two statutes; the negative-box rule unchanged (Box 13 stays the only non-negative box). The SQL twin `gst.compute_f5_return` re-created in-step (the GL read for v_box13 + the two INSERT columns — one implementation basis, one truth). The API surface: a REAL contract change (the guide moves 3.97.0 → 3.98.0) — the F5 detail payload's box13 value redefined to the P&L basis + the two disclosed keys + the warnings row. The web half: the F5 panel's Box-13 reconciliation note (both figures + the divergence class + the REVIEWED attestation remedy; quiet at zero) + the Box-13 label repair ("Total value of supplies" → "Total value of revenue") — 2 vitest rows. The gates: `tests/gst/test_box13_gl_sourcing_p183.py` (12 rows — the posted operating-revenue tie, the journal-only revenue inclusion, the grant/agency-receipt/disposal exclusions, the capital-asset document line's GL-basis exclusion + the document-basis carry + the variance, the credit-note netting, the posted USD sale's SGD base, the mixed-book payload, the supply-boxes-unchanged pin, the SQL-twin agreement, the DDL gate) + the premise updates in-step (the p160 characterization rows → the document-basis key; the f5_tieout fixture posts through the production path; the twin-alignment p148's _sale posts + the out-of-scope row flips to the honest P&L premise; the p95 FX row → the document-basis key). The verification: pytest 3094/3094 ×2 · vitest 1234/1234 + the coverage gate exit 0 (the floors UNCHANGED) · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff ×3 gates (the new repin + bump scripts pass the scripts gate) · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav 17/17 — verdict #155 POST-change: NO TailwindCSS v4 bug · the translate probe PASS · e2e:full 89/89 (6.2 m) · the corpus/census/Docker/docs-index/env static gates green post-bump · the session-377 screenshots 8/8 pixel-verified (2120–2127). The corpus batch: backend 3082 → 3094, web 1232 → 1234, the badge 4400 → 4414, moved by `scripts/bump_status_corpus_p183.py`; the version-pin family re-pinned by `scripts/p183_repin_version_family.py` (96 tokens).

**P182 (2026-12-11) — the registration monitor's statutory-basis redesign (audit 2's H-02, the standing register's head, ADR-P182-governed — `docs/ADR-P182-registration-monitor-statutory-basis.md`) + the corpus/doc alignment batch:** schema rung **v1.2.48 ADDITIVE-ONLY** (gst.threshold_snapshot gains `statutory_cy_revenue NUMERIC(12,4) NOT NULL DEFAULT 0` + `forecast_amount NUMERIC(12,4)` nullable — the census UNCHANGED at 39 objects / 129 policies / 34 covered tables: no new tables, no new policies; the idempotent `ADD COLUMN IF NOT EXISTS` ALTER on BOTH databases — the §13 ladder row above). The statutory basis: the CRITICAL driver is the completed CALENDAR YEAR's taxable turnover (1 Jan – 31 Dec preceding the evaluation date) strictly `> S$1,000,000` — exactly S$1m never triggers; the alert carries the application deadline (30 January of the following year — IRAS's 30-days-after-year-end window) and the overdue state; the capital-asset exclusion rides the existing COA (sales lines posted to FIXED_ASSET-sub-typed GL accounts are excluded from the registration turnover and from the run-rate — disclosed via `capital_assets_excluded`, NEVER from the F5 boxes: one sale, two statutes); the WARNING driver is the operator's DECLARED evidenced forecast (the P157 policy key `gst_registration_forecast` — PUT `/api/v1/{org_id}/settings/policies/gst_registration_forecast/`, CanManageOrg-gated, validator-checked: the amount is money, the evidence basis is REQUIRED 8–200 chars, the window ordered and ≤ 366 days, `declared_at` server-stamped, the §11a DB audit trigger lands the change row); the rolling-365 window + the trailing-90-day ×4 annualisation are INFORMATIONAL ONLY since P182 (the WATCH notify band's `>=` 80% drivers — a mid-year rolling crossing without a declared forecast is WATCH at most, never a statutory level). The API surface: a REAL contract change (the guide moves 3.96.0 → 3.97.0) — the turnover-status payload gains the statutory keys (`statutory_basis`, `basis_year`, `statutory_cy_taxable`, `capital_assets_excluded`, `rolling_pct`, `forecast`, `application_deadline`, `overdue`) and the two pct keys are REDEFINED (`retrospective_pct` = the statutory calendar-year pct; `prospective_pct` = the declared-forecast pct); the latest-snapshot row carries the two new columns; the policy surface gains the third key. The web half: the reports page's turnover banner's statutory copy (the calendar-year CRITICAL headline + the deadline + the overdue state; the declared-forecast WARNING copy with the operator's own evidence basis riding the copy; the run-rate WATCH band) — 6 vitest rows replacing 5. The gates: `tests/gst/test_turnover_monitor_statutory_p182.py` (19 rows — the exactly-S$1m boundary, the one-cent crossing + the deadline + the overdue state, the year-boundary basis flip, the capital-asset-only crossing + the mixed case + the run-rate exclusion + the F5-boxes still carrying the sale, the mid-year rolling crossing never firing the statutory bands, the declared-forecast WARNING at zero trailing sales, the expired forecast, the exactly-at-threshold forecast, the validator's four typed refusals, the snapshot upsert writing the two new columns, the DDL gate, the view pair) + the p155 module's premise rows flipped in-step (the supersession note). The verification: pytest 3082/3082 ×2 · vitest 1232/1232 + the coverage gate exit 0 (the floors UNCHANGED — the hooks tier holds its P181 repair at 72.64/61.2/70/72.34) · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff ×3 gates (the new repin + bump scripts pass the scripts gate) · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav 17/17 — verdict #154 POST-change: NO TailwindCSS v4 bug · the translate probe PASS (7 mid-flight samples) · e2e:full 89/89 (6.1 m) · the corpus/census/Docker/docs-index/env static gates green post-bump · the session-375 screenshots 8/8 pixel-verified (2104–2111). The corpus batch: backend 3063 → 3082, web 1231 → 1232, the badge 4380 → 4400, moved by `scripts/bump_status_corpus_p182.py`; the version-pin family re-pinned by `scripts/p182_repin_version_family.py` (93 tokens; the P178 suite's own rung locator preserved — the locator-skip rule's one live catch this cycle).
**P181 (2026-12-11) — the hooks-tier fragility repair (the P180 register's own next-dilution head) + the use-accounts trailing-? edge repair + the corpus/doc alignment batch:** NO backend change, NO schema change (v1.2.47 HOLDS, the census UNCHANGED at 39/129/34), NO API contract change (the guide stays 3.96.0 with the P181 no-contract-change addendum). The cycle's live find (F-3, confirmed by execution at the pulled HEAD `d5435e1c`): the hooks tier passed FRAGILE — measured 59.29/53.05/51.33/59.29 against the floors 58/51/49/57 (margins of 1.29/2.05/2.33/2.29 points) — with six dilution sources at 0% (use-accounts, use-audit-log, use-fiscal, use-pdpa, use-peppol, use-sessions; 626 lines of real production surfaces: the chart-of-accounts picker feed, the governance trail read, the fiscal open/close console, the PDPA subject-rights surface, the InvoiceNow settings card, the account-security sessions console). The repair is TIER TESTS, the floors UNCHANGED (the P180 contract verbatim): six new suites, 42 rows (use-accounts 7 — the filters→querystring building + the enabled gate + useRevenueAccounts' composed filter; use-audit-log 5 — the P24 envelope + the filter insertion order; use-fiscal 9 — the three mutations through the shared seam + both invalidation keys + the onError arms with the fallback; use-pdpa 14 — the consent lifecycle + the DNC probe + the erasure + the subject-access export + the breach console; use-peppol 5 — the settings card + both invalidations + the onError fallbacks; use-sessions 2 — the console read + the jti revoke). The in-step edge repair (RED-first, the tier test's own find): `useAccounts(orgId, {})` appended a lone trailing `?` — the build now yields the BARE list URL when no defined entries exist (the defined-filter URLs byte-identical; no production consumer passes an empty filter). The gate: the coverage gate GREEN with the floors UNCHANGED — the hooks tier 59.29 → 72.64 statements / 53.05 → 61.21 branches / 51.33 → 70.00 functions, the six sources at ~100%, the lib/providers tiers hold their P180 gains, the file count 144 → 150. The corpus batch: web 1189 → 1231 (+42), the badge 4338 → 4380, the z-sandbox expected totals in-step, the sandbox SKILL §8 + the poster + CLAUDE/PAD/AGENTS twins moved by `scripts/bump_status_corpus_p181.py`. The verification: vitest 1231/1231 (150 files, the coverage run) · the coverage gate exit 0 · pytest 3063/3063 ×2 · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff ×3 gates · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav 17/17 — verdict #153 POST-change: NO TailwindCSS v4 bug · the translate probe PASS (7 mid-flight samples) · e2e:full 89/89 (6.0 m) · the corpus/census/Docker/docs-index/env static gates green post-bump · the session-373 screenshots 9/9 pixel-verified (2044–2052).

**P180 (2026-12-11) — the frontend coverage-ratchet standing-red repair (the F-2 register head, confirmed by execution) + the corpus/doc alignment batch:** NO backend change, NO schema change (v1.2.47 HOLDS, the census UNCHANGED at 39/129/34), NO API contract change (the guide stays 3.96.0 with the P180 no-contract-change addendum). The cycle's live find: `vitest run --coverage` was STANDING-RED — the src/lib per-glob floor (statements 68.04 < 75, branches 73.86 < 80) and all four src/providers floors (60/56/51.92/59.4 vs 63/63/58/62) sat above the measured 138-file surface because the thresholds were last re-measured at the P65-era 94-file surface; the four dilution sources were real production surfaces with zero or near-zero tests (webauthn.ts 3.3% — the passkey ceremony seam; utils.ts 7.1%; providers/index.tsx 0%; api-client.ts 68.7% with the endpoints factories + the queryClient callbacks uncovered; auth-provider.tsx 60.6%). The repair is TIER TESTS, the floors UNCHANGED (the F-2 record's own decision contract honoured — the P65 floor(measured) convention exists for a changed-surface re-measurement, never a dilution lowering; the P68 downward precedent is file-deletion only): five new suites + the sixth leg (the webauthn ceremony seam 18 rows; the utils primitives 17; the endpoints completion 11 — the six never-called factory families + the banking tail, every URL pinned; the queryClient callbacks 11 — the 401/403 retry carve-out, the retryDelay cap, the onError split; the providers index 3 — the composition root; the auth-provider completion 10 — login's totp_code branching, the logout teardown both ways, hasPermission, the useAuth throw, the switchOrg no-op, the refreshOrganisations recovery) — the coverage gate GREEN: src/lib 68.04 → 90.37 statements / 73.86 → 93.96 branches, src/providers 60 → 95.45, the whole-suite floor holds, the web file count 138 → 144. The corpus batch: web 1119 → 1189 (+70), the badge 4268 → 4338, the z-sandbox expected totals in-step; the README's Frontend Unit Tests row repaired from the stale P140-era 1000/122-file counts (the AUD-12 doc-drift class — the row the corpus gates never pinned). The verification: vitest 1189/1189 ×2 (the plain run + the coverage run) · the coverage gate exit 0 · pytest 3063/3063 (backend unchanged) · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff ×3 gates · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav 17/17 — verdict #152: NO TailwindCSS v4 bug · the translate probe PASS (7 mid-flight samples) · e2e:full 89/89 · the corpus/census/Docker static gates green post-bump.

**P179 (2026-12-11) — the two 2026-12-11 independent audit reports' remediation (four Highs closed at source + nine Mediums/Lows) + the P161 docs-index family repair (the cycle's live find):** schema rung **v1.2.47 HOLDS** (NO schema change this cycle — every fix is service/test-level; the census UNCHANGED at 39/129/34). The cycle's live find (the SEVENTH consecutive audit-revalidation find, MEDIUM — confirmed by execution at the base): the P161 docs-index gate was RED — the owner's new 2026-12-11 audit pair tripped the historical-class census because `FAMILY_PATTERNS` hardcoded the 2026-12-09 date trio (the corpus doctrine's own docstring says "the session/plan/**audit** families are appended per sprint"); the dated audit-report family now generalises (`Independent_Code_Review_Audit_Report_<date>_<N>.md`), the contradictory historical pattern is gone, and `docs/README.md` names the convention. The audit reports' remediation (each leg RED-first): **AUD-01/HIGH (the audit's executed R1)** — the passkey login bypass: a passkey-only account + password + any non-empty `totp_code` minted a full token pair (the `not totp_code` conjunct made the enforcement depend on the client's payload); the conjunct is gone, pinned by the R1 row + the sibling-bypass row. **AUD-02/H-04 (HIGH per report 2, the executed R2)** — `set_login_user_context` set the user GUC at SESSION scope (`set_config(..., false)`): the value survived the request on the pooled connection and leaked the previous user's id into the owner-conjunct RLS policies; both branches move to `true` (the transaction-scoped house pattern), pinned by the R2 leak row + the completed-login half. **H-01/HIGH (statutory, the IRAS primary source re-verified)** — the negative-box gate was over-broad: the IRAS "Completing GST returns" guidance permits the minus sign everywhere EXCEPT Box 13, while the P146 gate refused every negative VALUE box; the hard refusal narrows to `NON_NEGATIVE_BOX_FIELDS = {box13_total_revenue}` (the v1.2.47 DB rung's exact boundary), every other box files negative (the credit-note shape), and the P146 module is re-pinned in-step. **H-05/HIGH** — the breach-alert forced-reset failed OPEN on SMTP/audit outages (email → audit → stamp: an earlier exception skipped the stamp while the calm catch-all let the login proceed); `_alert_user`'s stamps land FIRST (the state-before-notifications rule), the email + audit ride the calm doctrine (the broad-except freeze moves 50 → 52 in-step, the documented class). Plus seven Mediums/Lows: **AUD-05** the staleness gate reads the computation's own COALESCE(tax_point_date, document_date) basis (the payment-allocation tax-point move into the period refuses the filing); **AUD-07** the non-ASCII `totp_code` compares as BYTES (the typed invalid_totp, never a TypeError 500 — the R3 row); **AUD-03's reachable half** the NEW-shape 128-bit recovery codes pass a locked device (the escape hatch; the 6-digit TOTP space stays guarded); **AUD-04** the enrolment remedy points at the LIVE route `POST /api/v1/auth/mfa/` (the 404 `/mfa/enroll/` gone; the three pins re-pinned); **AUD-09** the amend seam is the FIFTH step-up seam (§12.10 in-step); **AUD-10** a provided-but-blank `filing_reference` refuses typed at the service boundary; **M-04 + L-01** the reminder recipients carry the accepted-membership conjunct + the fixtures derive from the service clock; **M-06** the summary quantizes name their HALF_UP mode. The API surface: REAL behavior changes (the passkey-login refusal contract, the amend step-up 403, the negative-box statutory change, the recovery-under-lock escape hatch — the guide moves 3.95.0 → 3.96.0). Registered (the plan's forward register): H-02's statutory redesign (the next cycle's head — a product ADR first), H-03/AUD-06's Box-13 GL sourcing, M-01/M-02/M-03/M-05/M-07/M-08, AUD-08/AUD-13. Expected suites: **3063 backend (+41)** · 1119 web unit (unchanged) · 86 e2e — badge 4268.


**P178 (2026-12-11) — the lint-scripts gate-honesty repair + the z-sandbox count re-pin + the M-08 Box 13 statutory CHECK rung + the F-7 WebAuthn step-up sid gate:** schema rung **v1.2.47 CONSTRAINT-ONLY** (the census UNCHANGED at 39/129/34; a v1.2.46 host re-runs the P178 DO-block — §13, idempotent via the duplicate_object handler, as the schema-loading SUPERUSER). The cycle's audit-revalidation live find (the SIXTH consecutive, MEDIUM — confirmed by execution, the repo's own GATE surface): the Makefile's `lint-scripts` target (the third ruff gate, the one whose own comment says "a gate nobody runs is a rubber stamp") was standing-RED with 49 E501 violations across 11 repo scripts — 44 already present at the P176/P177 bases — while the P176/P177 verification matrices claimed "ruff 0 all three gates" (the sessions' third gate was the repo-root DEFAULT profile, `ruff check scripts/`, whose E4/E7/E9/F rule set excludes E501; the P160 gate-honesty suite pinned the bare + mechanical invocations but never the scripts gate). The fix: the missing pin (the P160 suite's own subprocess shape — `tests/security/test_scripts_gate_honesty_p178.py` runs the Makefile's exact selector on `../../scripts`) + the honest repair (the P59 wrap-pair-data noqa convention extended to the `bump_status_corpus_p*.py` family + the two wrapped regex stragglers + the I001/SIM105/B904 residue) — `make lint-scripts` is green and pinned forever. The z-sandbox count re-pin: `docker/run_z_sandbox_tests.sh` + `docker/README.md` pinned the mirror's expected totals at 2931/1075 (three sprints stale vs the manifest 3000/1118; the README's provenance row even carried the older 2940) — the new count-parity gate (`tests/security/test_z_sandbox_count_parity_p178.py`) pins the runner's expect-lines + the README's Expected-suite-totals row to `scripts/status_manifest.json` (the mirror runs the SAME suites from the SAME tree — the manifest IS the honest expectation; the last LIVE mirror run stays dated 2026-12-10 as history). The M-08 DB-CHECK leg (audit 1's registered residual): `gst.return` gains `chk_box13_nonnegative CHECK (status NOT IN ('FILED','AMENDED') OR box13_total_revenue >= 0)` — the FILED/AMENDED record is the statutory record of what was transcribed to myTax (IRAS accepts no negative Box 13); the P146 service gates already refuse the negative position at the filing boundary, the CHECK is the belt-and-braces pin (8 RED rows: the schema-source pins, the live-DB insert refusals, the DRAFT compute-path guard, the version family). The F-7 closure (the registered P175 polish row): the WebAuthn step-up finish's sid-less arm mirrors the TOTP arm — the typed `step_up_sid_missing` refusal BEFORE the challenge consumption (never a 200 whose window the gate cannot honor; 4 RED rows + the P175 row re-pinned in-step; 1 vitest row pinning the prompt's inline refusal surface). The API surface: a REAL behavior change (the webauthn step-up finish's sid-less arm 200 → the typed 400 `step_up_sid_missing` — the guide moves 3.94.0 → 3.95.0). Expected suites: **3022 backend (+22)** · 1119 web unit (+1) · 86 e2e — badge 4227.

**P177 (2026-12-11) — the reminder-recipient RLS repair + the enrolment-prompt five-surface batch + the lister-default footgun rung:** schema rung **v1.2.46 FUNCTION-ONLY** (the census UNCHANGED at 39/129/34; a v1.2.45 host re-runs the `core.list_organisation_ids` CREATE OR REPLACE — §13, idempotent, as the schema-loading SUPERUSER). The cycle's audit-revalidation live find (the FIFTH consecutive, HIGH — confirmed by execution, the P176 blast radius): the P176 filing-due reminder flow's recipient query ran OUTSIDE the per-org `tenant_context` window — `set_config(..., true)` is transaction-scoped, the GUC reverts on commit, and the `core.user_organisation` SELECT policy admits ZERO rows under the NULL-GUC app-role worker: under the contained stack's `DB_USER=ledgersg_app` every org answered "no filing-capable member" and the sweep sent NOTHING (the I-04 flow dead-on-arrival in the containerized deployment; dev/pytest never see it — the superuser bypasses RLS, the P174 blind spot). The fix: both RLS-bound reads ride the SAME tenant window (the breach-clock sweep's own shape; the recipient read stays lazy); the template's dead `user_name` becomes the honest `Hello,` (4 RED rows: the two-connection blindness+seam pair, the source-order gate, the greeting). The registered forward item #5 executed whole: the `mfa_enrolment_required` typed refusal gets its persistent `EnrolmentRequiredPanel` on the five step-up surfaces (receive/make payment, file/pay return, the audit-log export, the members role-change — the login-page P157 copy class, no code input for a member with no factor), and the five hooks' toast skips gain the enrolment code (the panel IS the feedback; 11 vitest rows). The registered forward item #1 (F-4) closed by the rung: `list_organisation_ids`' `p_active_only` DEFAULT flips TRUE → FALSE — the all-orgs statutory semantics is the default and the SAFE failure direction (a forgotten argument over-includes a deactivated org's sweep, never a silently-dead statutory alert); every call site passes its argument explicitly (behaviour-identical, the inertness pin; the turnover monitor keeps `TRUE, TRUE`); the version-pin family re-pinned in-step (79 tokens); the P174 live-DB pair re-pinned to the new bare-call contract (5 RED rows). NO API surface change (the guide stays 3.94.0 with the P177 addendum). Expected suites: **3000 backend (+9)** · 1118 web unit (+11) · 86 e2e — badge 4204.

**P176 (2026-12-11) — the filing-due reminder flow + the beat-row auto-seed + the 409-acknowledge retry completion + the filing-reference statutory pair:** NO schema rung — **v1.2.45 HOLDS** (the census UNCHANGED at 39/129/34; the reminder flow is a Celery task + an email template + a seeder row + compose command lines, never DDL; the live dev DB seeded to the nine rows). Audit 2's I-04 CLOSED: the filing-due reminder flow — `apps/gst/services/filing_reminder_service.py` + the `apps.gst.tasks.send_filing_due_reminders` task + the daily `gst-filing-reminder-sweep` beat row + the plain-text template; discovery rides `core.list_organisation_ids(FALSE)` (the all-orgs semantics — a deactivated org's statutory duty survives), the population is the unfiled statuses whose `days_until_due` hits a MILESTONE day (D-14/D-3/first-overdue — the STATELESS dedup, no stored stamp; a beat outage spanning a milestone day misses that day's email, disclosed), the recipients are the `role__can_file_gst` members (12 RED rows). NEW-7 CLOSED: the compose api/beat entrypoint hooks run the idempotent seeder before serving — a fresh volume's DatabaseScheduler otherwise schedules NOTHING (the initdb chain provisions the tables, never the rows); `check_docker_health.py` gains the beat-row probe (≥ 9 enabled rows; 6 static-gate rows + the self-test). The cycle's audit-revalidation live find (the P175 blast radius, Medium): the banking 409-acknowledge retry's bare catch + the P175 toast skip left the confirm dialog disappearing with ZERO feedback on a mid-flow typed 403 — the exact silent-dead-end class P175 claimed to have eliminated; both forms gain the typed-403 acknowledge re-arm, the typed-409 verified-retry surface, and the inline Alert's typed-code gate (8 vitest rows). Audit 1's H-03 residuals CLOSED: `filing_reference` is REQUIRED at the API boundary (a 400 naming the field — the myTax acknowledgement is the statutory evidence the P151 declaration promised; the service seam keeps `str | None` for programmatic callers), the dialog's label drops "(optional)" and gates a blank reference client-side, and the FILED receipt renders an "unconfirmed" chip when `iras_confirmation` is empty (4 backend + 5 vitest rows; the e2e specs already send references). The audit-log export's generic-error surface (F-5, +2 vitest rows). The API surface: a REAL contract change (the guide moves 3.93.0 → 3.94.0). Expected suites: **2991 backend (+22)** · 1107 web unit (+15) · 86 e2e — badge 4184.

**P175 (2026-12-10) — the filing step-up seam's web-half completion + the beat-sweep inactive-org scope restoration + the sid-less stamp lineage pin:** NO schema rung — **v1.2.45 HOLDS** (the census UNCHANGED at 39/129/34; the lister COMMENT's scope disclosure and the banner's honest "16+" floor label are the only schema-file touches — comment-only, no DDL change, applied live to both DBs). The cycle's audit re-validation found the THIRD consecutive round of live defects the audits never named, this time in the WEB retry mechanics the last two sprints established: the filing step-up wiring (the OLDEST surface, P137) never received the P173 treatment — the verified retry DROPPED `filing_reference` (statutory evidence loss on the MFA path), the confirmation dialog never yielded on the 403 (the overlay sat over the prompt's inputs), and the retry had no typed-403 re-arm (the silent dead end); the fix mirrors the P173 template (the pending state captures the full payload, the dialog yields, the retry re-arms — 4 vitest rows). The pay and role-grant retries gain the same re-arm (+2 rows); five hooks gain the typed-403 toast skip the allocate hook got at P174 (receive/make payment, file/pay GST return, change role — +5 rows). The P174 repair's own blast radius: the lister's `p_active_only=TRUE` default had accidentally narrowed three sweeps to ACTIVE orgs — the peppol call sites now pass FALSE explicitly (the pre-P174 all-orgs semantics restored: a deactivation is an operational state, not a data freeze; +5 rows incl. the dispatch-spy pins and the live-DB FALSE pair). The WebAuthn sid-less step-up finish now clears the previous lineage instead of extending its TTL (+1 row). The doctrine residuals: the seeder's line-wrapped "DELIVERED-log cleanup" docstring (which evaded its own substring gate — now whitespace-normalised), the require_step_up/p18 docstring drifts, the §13 role rule (rungs apply as the SUPERUSER or a BYPASSRLS role — a plain-owner-applied SECURITY DEFINER lister is FORCE-RLS-subject), the fifth scope (gst_payment) in the scope-list docstrings. Expected suites: **2969 backend (+6 the P175 rows)** · 1092 web unit (+11) · 86 e2e (the day's runs: 84 + 1 documented skip + 1 host-global-OOM SIGKILL — zero assertion failures; the code-level baseline stands) — badge 4147.

**P174 (2026-12-10) — the banking sid-seam twin + the beat-sweep RLS-discovery repair:** schema rung **v1.2.45 FUNCTION-ONLY** (the census UNCHANGED at 39/129/34; a v1.2.44 host re-runs the P174a block — §13). The cycle's audit re-validation found TWO live defects no audit ever named: (1) the banking `create_received_with_allocations`/`create_made_with_allocations` path called the sid-gated `PaymentService.allocate` with NO `actor_sid` (the exact P173 defect class — every MFA-enabled actor was refused 403 when creating a payment WITH allocations; the web's only allocation UX rides that path); the repair mirrors the P173 template (the service threads `actor_sid` + the views source `mfa_service.actor_sid(request)` + the forms' verified retry re-opens the prompt on a second typed 403, never a silent dead end). (2) Six of the eight seeded beat tasks were RLS-blind under the documented `ledgersg_app` serving role — their discovery queries return ZERO rows on a NULL-GUC worker, so the statutory s26D breach-clock alert, the IRAS-ack SLA alert, the OVERDUE marking, the Peppol status-poll backstop, the M-07 turnover snapshots and the transmission-cleanup row (a guaranteed daily no-op whose seed description inverted the retention doctrine) all silently never ran; the fix is the §19 purge precedent: three SECURITY DEFINER discovery listers + the five tasks re-wired onto them (the bodies keep their per-org tenant contexts; the doctrine-contradicting worker comment corrected; the pytest superuser connection was the blind spot — the app-role live-DB proof pins the blindness AND the seam). The pointer residuals: the ADR-P172 citation (b) corrected, the §6b beat sample refreshed to the 8-row shape, the master plan's email-reminders line registered forward, the MfaEnrolmentRequired docstring amended to the honest contract, the useAllocatePayment hook's typed-403 skip. Expected suites: **2963 backend (+17 the P174 rows)** · 1081 web unit (+3) · 86 e2e — badge 4130.

**P173 (2026-12-10) — the gst_payment sid-seam repair + the TTL-ADR completion + the invariants typing slice:** NO schema change — **v1.2.44 HOLDS** (the census UNCHANGED at 39/129/34; a v1.2.44 host needs nothing). The cycle's audit re-validation found a live defect no audit ever named: `pay_return` never threaded the step-up `actor_sid` (its own template `file_return` does), so every MFA-ENABLED caller was refused at the gst_payment seam — fail-closed, but the happy path was unreachable (the P149 sid-lineage doctrine, half-delivered). The repair: the service threads `actor_sid` + the view sources it from the verified token + the web pay flow renders the StepUpPrompt on the typed 403 and re-fires the verified retry (the P137 banking-forms doctrine). Audit 2's L-01 fully closed (the TTL constants' in-code pointers at the ADR + the docs index/census registration + the ADR's own citation corrected). The invariants typing slice: the family's top-8 files (536 → 237 raw, the family suite 222/222 green). Expected suites: **2946 backend (+6 the P173 rows)** · 1078 web unit · 86 e2e — badge 4110.

**P172 (2026-12-10) — the audit-residual closure + the P171 recovery slice:** NO schema change — **v1.2.44 HOLDS** (the census UNCHANGED at 39/129/34; a v1.2.44 host needs nothing). Audit 1's **M-01 closed**: the passwordless passkey ceremony demands user verification (`user_verification=required` at the begin + the UV-flag pre-check + the library's own `require_user_verification` backstop at the finish; the login/step-up kinds keep their own factors) — the finding the P161 register's mis-sweep conflated with audit 2's M-01. Audit 1's **L-02 residuals closed**: the library exception text stays server-side (logged) at both finishes, and the challenge consumption is conditional (`consumed_at__isnull=True` + the rowcount witness — a lost race surfaces as the typed `webauthn_challenge_consumed` and rolls the paired credential write back inside one `transaction.atomic()`, the P159 rule enforced live by its own gate). The doc batch: the §4b role-password bootstrap seam (the 22-failure first-run trap this session hit and closed), the PAD/AGENTS Box 13 row's honest rewording (M-08's residual leg), the TTL doctrine ADR (`docs/ADR-P172-TTL-doctrine.md`, audit 2's L-01), the P171-loss validation (the top-level tests/ tree re-measured at the exact pre-P171 4399) + its Leg A re-run (conftest + middleware + performance + check_docker_health, 65 raw → 0). Expected suites: **2940 backend (+9 the P172 rows)** · 1075 web unit · 86 e2e — badge 4101.

**P170 (2026-12-20) — the product-code mypy-0 MILESTONE:** NO schema change — **v1.2.44 HOLDS** (the census UNCHANGED at 39/129/34). The non-test remainder (98 raw, 39 files) fully typed; the full-tree ratchet re-pinned raw 98 → **0**. Two honest-behavior lessons: the P10 void contract (`user_id=None` raises cleanly AT the caller — the unions restored, the Any bridge at the stub gap) + the paynow columns' live nullability (the model's `null=True` alignment; `makemigrations --check` clean).

**P169 (2026-12-20) — the core/common non-test remainder:** NO schema change — **v1.2.44 HOLDS** (the census UNCHANGED at 39/129/34). Six files fully typed (66 raw: the exceptions base class's honest `status_code: int` + the two dead ignores removed; the tenant middleware's Callable/AppUser surfaces + the dynamic-attr Any local; `AppUserManager`'s generic parameterization; the breach service's boundary coercions; the pdpa serializers' override 1d + the auth validate surfaces; the pdpa service's report dicts + the erase unions); the mypy ratchet re-pinned raw 162 -> 98. One regression caught and reverted live (the JWT `user_id` int-coercion vs the UUID pk — the RLS suite + the base-run control).

**P168 (2026-12-19) — the invoicing mypy-0 closeout + the banking serializers family:** NO schema change — **v1.2.44 HOLDS** (the census UNCHANGED at 39/129/34). invoicing is the FOURTH fully-typed app (15 raw: the repo's first typed test directory + the celery override-1b extension + the payload-boundary UUID coercion); banking's serializer family fully typed (46 raw: the generics + the DRF method surfaces' true shapes); the mypy ratchet re-pinned raw 216 -> 162.

**P167 (2026-12-18) — the invoicing/views typing sprint + the mirror's trixie re-base:** NO schema change — **v1.2.44 HOLDS** (the census UNCHANGED at 39/129/34). invoicing/views.py fully typed (the str→UUID truth: 36 params — zero `str:` converters in its URL table) + the gst service's LineGstResult TypedDict; the mypy ratchet re-pinned raw 251 -> 216. The docker/ mirror re-based on **postgres:17-trixie** (the db image AND the backend Dockerfile's base — digests live-verified via the Docker Hub API) + node:24-slim (the sandbox's own v24.23.0); see `docker/README.md`.

**P166 (2026-12-17) — the core/views-tail typing sprint + the z-sandbox mirror:** NO schema change — **v1.2.44 HOLDS** (the census UNCHANGED at 39/129/34; a v1.2.44 host needs nothing). The core/views tail fully typed (pdpa/organisations/members/audit_log/fiscal + the peppol same-family rows + the audit_read_service chain) — the mypy ratchet re-pinned raw 314 -> 251, normalized 281 -> 262. NEW: the `docker/` z-dev-sandbox mirror — a second, fully-contained compose (PG17 + Redis + backend venv + web) with the code and both schemas baked at build; see `docker/README.md` (the static-validation honesty note applies).

**P165 (2026-12-16) — the auth-surface typing sprint:** NO schema change — **v1.2.44 HOLDS** (the census UNCHANGED at 39/129/34; a v1.2.44 host needs nothing). The auth surface fully typed (auth.py + _refresh_cookie.py + auth_service.py + the AppUser manager at its source) — the mypy ratchet re-pinned raw 353 -> 314, the §8a-quater normalized 304 -> 281. Backend 2931 · web 1075 · e2e 89 all unchanged.

**P164 (2026-12-15) — the serializers typing slice:** NO schema change — **v1.2.44 HOLDS** (the census UNCHANGED at 39/129/34; a v1.2.44 host needs nothing). Four serializer files fully typed (invoicing/journal/gst/organisation — 44 parameterized class heads + the per-site defs) — the mypy ratchet re-pinned raw 440 -> 353, the §8a-quater normalized 327 -> 304. Backend 2931 · web 1075 · e2e 89 all unchanged.

**P163 (2026-12-14) — the services-layer typing slice:** NO schema change — **v1.2.44 HOLDS** (the census UNCHANGED at 39/129/34; a v1.2.44 host needs nothing). Six services files fully typed (document/transmission/payment/calculation/return/dashboard) + the peppol XML family + tenant_context — the mypy ratchet re-pinned raw 534 -> 440, the §8a-quater normalized 412 -> 327. The new canonical poster `docs/ledgersg_poster.html` aligned to the P162 truth + the 375px overflow fixed. Backend 2931 · web 1075 · e2e 89 all unchanged (an annotation is not a behavior change).

**P162 (2026-12-14) — the typing shrink sprint:** NO schema change — **v1.2.44 HOLDS** (the census UNCHANGED at 39/129/34; a v1.2.44 host needs nothing). The five views files (banking/gst/coa/journal/reporting) fully typed — 69 normalized classes -> 0 — + core/permissions typed, via the AST annotation pass (64 `request: Request` defs), the UUID coercions at the service-call boundary, the parsed-name shape for every re-binding, and the honest actor-id helper. The mypy ratchet re-pinned: raw 823 -> 534, the §8a-quater normalized 486 -> 412. Backend 2931 · web 1075 · e2e 89 all unchanged (an annotation is not a behavior change).

**P161 (2026-12-13) — the small-finishes sprint:** NO schema change — **v1.2.44 HOLDS** (the census UNCHANGED at 39/129/34; a v1.2.44 host needs nothing). Audit 2's L-02: the login MFA step's validity-window copy (the ~90 s sentence + the single-use recovery rider). Audit 2's L-05: the seal re-seal debug log (the idempotent branch's observable; the return UNCHANGED). Audit 1's I-02 second half: 234 historical docs git-mv-ed to `docs/archive/` + `docs/README.md` (the live-contract index) + the census gate. The P61 register closed: the repo-root `scripts/` tree now carries the default-profile ruff gate (the new root `pyproject.toml`'s scoped E402 probe allowance; the F401/E401/E702 classes fixed). The dead-exports 30 s timeout allowance (the load-flake repair). Expected suites: 2931 backend · 1075 web unit · 86 e2e.

**P160 (2026-12-12) — the honest-gate repair + the pre-auth MFA read hardening + the F5 whole-dollar completion + the filing late flag + the box-routing characterization:** schema rung **v1.2.44** (POLICY-ONLY — the census UNCHANGED at 39/129/34; a v1.2.43 host applies the §13 ladder's v1.2.44 step: re-run the four `rls_select_*` CREATE POLICY blocks for the token-artifact class + the `core.claim_webauthn_credential(TEXT)` function + its EXECUTE grant, all idempotent). The P159 lint debt: the 15 errors from that sprint's own additions cleared, both ruff invocations pinned at 0 (the new honesty gate). Audit 1's L-03 SELECT residual: the four token-artifact SELECT policies retire the bare NULL-org branch (the owner conjunct alone); the pre-auth seams set the user GUC inside the read's own transaction; the assertion finish's credential-id claim rides the SECURITY DEFINER function. Audit 1's L-05 residual: Boxes 9-12 whole-dollar + Box-4-as-the-sum-of-truncated-components + the cross-box containment warnings on the P135 envelope. Audit 2's I-04: the derived `filing_late` flag on both GST serializers + the web OVERDUE badge. Audit 2's I-05: the box-routing characterization + the OVR absence pin. Expected suites: 2923 backend · 1072 web unit · 86 e2e.

**P159 (2026-12-11) — the ATOMIC_REQUESTS typed-error commit rule + the PAD metric reconciliation + the root-artefact archive + the passkey RP production boot gate + the reset-token concurrency pin:** NO schema change — **v1.2.43 HOLDS** (a v1.2.43 host needs nothing; the census UNCHANGED at 39/129/34). Audit 1's L-10: the typed-refusal commit rule documented (the PAD's Service Layer Supremacy + §12.7) + the standing `scripts/atomic_error_lint_p159.py --check` gate + the `# atomic-commit-intent:` markers on the seven lockout sites. Audit 1's I-01: both PAD copies reconcile to the corpus manifest (Key Metrics / Test Breakdown / the PostgreSQL-17 Engine line / the 39-object relations row / the retired security-score line), date-stamped. Audit 1's I-02: the 90 root artefacts archived to `docs/archive/` + the whitelist root census gate. Audit 2's L-04: the **`ledgersg.E099`** production boot check — a deployment must set `WEBAUTHN_RP_ID` (a registrable host) + `WEBAUTHN_ORIGIN` (https, matching the RP host) or the boot fails; dev/test keep the localhost defaults. Audit 1's L-09's register row: the reset-token concurrent-submission pins. Expected suites: 2883 backend · 1070 web unit · 86 e2e.

<!-- The revision preambles accumulated at the top of the document from
     P46 to P63 — 437 lines of history a reader had to wade through
     before "Step-by-step overview". P64 moved them here VERBATIM;
     nothing was deleted. New revision notes prepend to this appendix
     (newest first, the same order they accumulated in).

**P158 (2026-12-10) — the prescribed-period forward anchor + the RS-AT attributable-RC code + the buyer-side debit-note netting:** schema rung **v1.2.43** (DATA-ONLY + the FUNCTION-BODY refresh — the census UNCHANGED at 39/129/34; a v1.2.42 host applies the §13 ladder's v1.2.43 step: the RS-AT guarded INSERT + the P131 band block re-run + the SQL twin's CREATE OR REPLACE, all idempotent). Audit 1's L-04: the QUARTERLY generator anchors FORWARD uniformly (the P111 contract for BOTH branches — a mid-quarter `start_date` answers the next anchor at-or-after it, never a period that predates the request; the at-anchor/MONTHLY shapes unchanged) + the recompute clears the stale REVIEWED stamps (`reviewed_at`/`reviewed_by_id` NULL on every regression to COMPUTED) + the `amend_return` state-naming docstring (AMENDED is the marker; the revised figures ride the F7 flow). Audit 1's L-07: the **RS-AT** system catalogue row — the IRAS "Reverse Charge Tax on Imported Services" §4.1 direct attribution (imported services directly attributable to taxable supplies claim their input tax IN FULL; `is_claimable` TRUE, never the residual pool; `RS` keeps the P120 fail-closed mixed-use default) with the full 9%/8%/7% band history. Audit 1's L-08 (the IRAS "Invoicing Customers" domain confirmation): the buyer's `PURCHASE_DEBIT_NOTE` nets like a credit note at all four seams — the F5 boxes (the Python + SQL twin, one basis: Boxes 5/7 and the RC feed 14/1/6; the pre-existing PCN-RC divergence between the two truths closes), the GL posting (the PCN's exact legs: Dr AP, Cr expense, Cr GST-input), and both subledger surfaces (the aged payables + the dashboard outstanding — the per-document `related_document_id` pairing, floored at 0; the orphan PDN neither nets nor counts); the seller's `SALES_DEBIT_NOTE` keeps the additive direction. Expected suites: 2847 backend (the §7 gate) · 1070 web unit · 86 e2e.

**P157 (2026-12-09) — the per-org MFA policy + the reg-34 org classification:** NO schema rung (the `core.organisation_setting` key-value table — staged at the original schema §3j — gets its FIRST API consumers; the census HOLDS at 39/129/34; a host on v1.2.42 is current — re-run no ladder step). The organisation policy surface (`GET /api/v1/{org_id}/settings/policies/` member-readable + `PUT /api/v1/{org_id}/settings/policies/{key}/` CanManageOrg-gated, the per-key validator registry; the §11a DB audit trigger lands the evidence row on every write) + audit 1's M-12 knob `require_mfa_for_roles` enforced at the four seams the audit names (login + refresh: the typed `mfa_enrolment_required` 401 after the password verdict, within the P150 14-day enrolment window the policy save stamps for covered factor-less members — the re-save rescue; the sensitive seams: the `MfaEnrolmentRequired` 403 with the enforcing orgs/roles in the details; the role-grant seam: the typed `mfa_required_for_role` — enroll first, no deadlock) + the reg-34 classification rider (`gst_org_classification`: the apportionment workings' LIVE notice + the additive `org_classification` field — DISCLOSURE-ONLY, the computed figures never move). Expected suites: 2812 backend (the §7 gate) · 1070 web unit · 86 e2e.

**P156 (2026-12-09) — the partial-exemption completion:** schema rung
**v1.2.42** (COLUMN-ONLY + a FUNCTION-ONLY rider — the domain census
UNCHANGED at 39 objects / 129 policies / 34 covered tables; audit 1's
M-09, the standard method completed against the IRAS e-Tax Guide
"GST: Partial Exemption and Input Tax Recovery" (9th ed.)). The
columns: `gst.tax_code.is_reg33_exempt` (the seed's ES33/ESN33 split
the compute now consumes — the reg-33 exempt value rides the
apportionment NUMERATOR when the Regulation 35 Test passes, paras
4.1-4.2 + 7.1(d)(i)) + `gst."return".exempt_reg33_supplies` /
`exempt_incidental_supplies` / `reg35_test_satisfied`. The compute:
`get_f5_box_amounts` aggregates the reg-33 split alongside Box 3;
`generate_f5` runs the Reg-35 Test (para 6.2, the fn-4 N1-excluded
basis) and takes the para 7.1(d) branch; the operator's reg 29(3)
SELF-ASSESSED incidental declaration (para 9) leaves the DENOMINATOR
in both branches (N2/N3). The endpoints: `POST /api/v1/{org_id}/gst/
returns/{id}/incidental-exempt/` (CanFileGST, `{value, reason}`,
typed `incidental_exceeds_exempt` / `return_filed_immutable`; the
recompute `?force=true` moves the ratio) + `GET /api/v1/{org_id}/gst/
returns/{id}/lpa-proposal/` (any member — a PURE READ, the P153
F7-proposal template: the paras 8.9-8.10 longer-period adjustment
proposal over the tax year's stored quarterly workings, the De Minimis
second determination per paras 8.7-8.8 — DISCLOSURE ONLY; typed
`lpa_not_quarterly` / `lpa_not_first_period` / `lpa_no_prior_period`).
The workings' honest-basis disclosure (`numerator_used` /
`denominator_used` + the split + the para-8.2 `provisional: true`
label + the reg-34 caveat) rides the detail's `apportionment` block.
The web: the F5 apportionment card's reg-33 row + reg-35 chip +
incidental line + provisional note + LPA hint. The FUNCTION-ONLY
rider: the SQL twin `gst.compute_f5_return` gains the
`p_incidental_exempt` parameter and the §13 ladder DROPS the stale
3-arg overload (`DROP FUNCTION IF EXISTS gst.compute_f5_return(UUID,
DATE, DATE)`) — a CREATE OR REPLACE with a different signature would
create an OVERLOAD and the pre-P156 body would keep winning old-arity
calls. The gates: `tests/gst/test_partial_exemption_completion_p156.py`
(20) + `tests/gst/test_lpa_proposal_p156.py` (11) + the card suite
(5). Backend 2734 → 2765 · web 1052 → 1057 · e2e 89 UNCHANGED.

**P155 (2026-12-09) — the turnover monitor + the hard-fail default + the
accept gate:** NO schema rung (v1.2.41 holds, the census UNCHANGED at
39/129/34 — the `gst.threshold_snapshot` DDL was staged since the
P124-P132 audit-coverage rungs; this sprint's model is a `managed=False`
mirror). The monitor (audit 2's M-07): `compute_turnover` — the rolling
12-month Box 1 + Box 2 taxable turnover (the SAME audited F5 box compute,
trailing 365-day window) + the prospective 90-day run-rate annualised × 4
(disclosed), the alert mapping per the DDL's own vocabulary
(CRITICAL/WARNING/WATCH/NONE), `monitored` false for a GST-registered
org; `record_snapshot` — the upsert on `UNIQUE(org_id, snapshot_date)`
(the DB trigger lands the audit row); the beat sweep
`turnover-snapshot-sweep` (the seeder's 8th row, 30-day interval, active
unregistered orgs only). The endpoints: `GET /api/v1/{org_id}/gst/
turnover-status/` (any member — a pure read) + `POST /api/v1/{org_id}/
gst/turnover-snapshots/` (CanFileGST). The web banner: the GST F5 tab's
level chip + pct + the IRAS copy for monitored orgs at WATCH+. The
hard-fail (audit 1's L-06): `DEFAULT_GST_RATE` RETIRED — a rate-less
line with no opt-in `default_rate` is the typed `gst_rate_missing`
naming the offending line; the serializer's DRF `default=0.09` injector
died with it; the P96 preview pin re-pinned to the opt-in contract. The
rider: `accept_membership` requires the verified email (the typed
`email_not_verified`, non-destructive; the e2e members journey walks
the verify step). §7's expected count 2703 → 2734; the corpus-truth
manifest badge 3836 → 3872. The capture lessons: the ZR catalogue shape
(is_gst_charged=True at rate 0 — the Box-2 supply mapping is the
contract) and the ACRA UEN format for throwaway org fixtures.

**P154 (2026-12-09) — the verification-gated claim + the segregation gate:**
NO schema rung (v1.2.41 holds, the census UNCHANGED at 39/129/34). The
two service gates: `email_invitation_service.claim` requires the
claimer's `email_verified_at` (the typed `email_not_verified`; the
verify remedy in the message; the invitation NOT consumed) + the
`can_file_gst` role grant refuses the unverified member (the same typed
code); `file_return` refuses the reviewer filing their own review in a
multi-filer org (the typed `reviewer_filer_same`; the single-filer org
exception explicit). The web halves: the register page's
verify-then-claim panel + the retry affordance; the filing dialog's
segregation branch. The rider: `docs/ADR-P154-myTax-submission-integration.md`
(audit 2's H-02 medium-term evaluation — the IRAS Corppass-gateway
family verified against the IRAS API Developer Portal; the integration
DEFERRED with named reopen conditions). §7's expected count 2685 →
2703; the corpus-truth manifest badge 3810 → 3836. The dev-substrate
compactor learned the P119 §11e header-delete guard (the stray-entry
class — the surgical disable now covers BOTH journal immutability
triggers and re-arms both before commit).

**P98 (2026-12-06) — the golden-test batch + the Docker agent
ergonomics.** No schema change (v1.2.7 carries forward). Code: the
fiscal-close CONTRACT pinned (M-02 — close posts NO journal, the
flag-flip hard lock; the books carry forward), the FX-to-GL golden
book (M-04) with its THREE fixes — the recognition entry's balancing
leg now restores the AR/AP CONTROL account (the P&L impact previously
netted to zero), `create_made` recognizes FX (the MADE twin previously
hardcoded `fx_gain_loss=0.0000`), and the trial-balance /
account-balance reads now sum the schema's `base_debit`/`base_credit`
"for reporting" columns (an FX book's trial balance previously mixed
transaction currencies while labelled in the base currency — SGD-only
books are byte-identical). Docker: the orchestrator's `seed` +
`manage` subcommands (the turnkey `up && seed && smoke` agent path),
the api service's own compose healthcheck, beat's redis dependency,
the env-driven `POSTGRES_TEST_DB`, and the health check's
both-databases probe. The §7 expected count is **1526**.

**P97 (2026-12-05) — the egress seam + the registered format
sweep.** No schema change (v1.2.7 carries forward). Code: the
AP-secret envelope + the AP URL allow-list (A15/H-02 — set
`AP_ENCRYPTION_KEY` [a Fernet key: `python -c "from
cryptography.fernet import Fernet;
print(Fernet.generate_key().decode())"`] and, optionally,
`AP_URL_ALLOWLIST` in the environment; `.env.example` documents both),
the CSV import dedupe + the duplicates report (H-03), the CSP
enforcing flip for production (A20), and the `ruff format` sweep as
its own mechanical commit. The §7 expected count is **1511**.

**P96 (2026-12-05) — the historical-rate truth + the exact balance +
the privilege seam.** Schema **v1.2.7**: `journal.validate_balance` goes
EXACT (A17 — the 0.0001 tolerance is gone; deploy `create_entry` with
it: the 6990 FX rounding line ships in the same release) and
`audit.append_event`'s emission whitelist gains
`core.user_organisation` + `core.email_invitation` (A13 — the
membership audit trail). Code: the `resolve_rate(code, date)` seam
(A10/H-01 — the dated tax-code row is the only rate source), the
actor-hierarchy guards (A09), the PDF per-line rate (A16), the
settings hygiene trio (M-01/L-02/L-05 — base carries NO SECRET_KEY
default; the fresh-host §1–§11 path is otherwise unchanged and was
re-walked on a surviving-environment restart this session). The §7
expected count is **1496**.

**P95 (2026-12-05) — the least-privilege stack + the statutory-currency
truth.** The Docker route (§12) now serves as `ledgersg_app` (A05:
loopback-only 5432/6379, authenticated Redis, env-driven
DEBUG/SECRET_KEY — the orchestrator's `up` mints a git-ignored
`.docker.env`; digest-pinned images), and schema **v1.2.6** provisions
the `django_celery_beat` tables the P94 beat container needs (§15c —
it crash-looped without them). §4's schema version is v1.2.6 (the §13
ladder documents the v1.2.5 → v1.2.6 step: the beat tables, the
membership-based tenant-root policies [deploy with the middleware's
early user context — schema + code ship together], the §11c full-header
immutability, `gst_dereg_date`). The §7 expected count is **1467**. The
§1–§11 fresh-host path is otherwise unchanged and was re-walked
end-to-end on a fully rebuilt sandbox this session.
 -->


This revision
(2026-12-04, session 195/196 / P88) was verified on the
SURVIVING-environment path — the §2–§9 stack (PG 17, Redis, both dev
servers, the venv, node_modules) still stood after the sandbox recycle
and every P87 baseline number reproduced exactly before any change
(pytest 1367 · vitest 800 · e2e:full 56/56 · mobile-nav 17/17 +
translate · mypy 630 · the p83 probe 9/9 · the env sweep zero-drift),
so the guide's own verification loop ran unchanged. The P88 sprint (the
P87 register's first item): the members-management UI — the P87 six
endpoints' first frontend consumer (the Settings Members card with the
roster + the can_manage_users-gated invite/role-change/revoke controls;
the dashboard InvitationsCard — the invited member's accept surface)
+ the NEW roles list endpoint (GET /api/v1/{org_id}/roles/ — the UI's
dropdown data source) + the sprint's live find: the tenant contextvar
leak (TenantContextMiddleware set _current_org_id and never reset it;
TenantModel.save() auto-fills org_id from the contextvar — a tenant
row saved with org unset after ANY org-scoped request inherited the
PREVIOUS request's org, a cross-tenant corruption vector; fixed with
the token/finally reset) + the auth-provider fix (refreshOrganisations
selects the default/first org for an org-less user — the
accept-invitation journey previously left currentOrg null). This
document's own §7 expected-output comment is one of the
corpus-truth gate's six pinned surfaces (moved with the manifest this
sprint, per the P84 doctrine: 1376 · 831 · 60 · badge 2267). The gate
after the change: backend **1376P/0F/0S ×2** (1367 + the 9-test P88
batch) · vitest **831/831** (800 + the members-UI batch) · tsc 0 ·
eslint 0 · mypy 630/823 (the ratchet held — the new files typed
clean) · **e2e:full 60/60** (56 + the 4-spec members round-trips) ·
mobile-nav 17/17 + translate (re-proven POST-change — the TWENTY-FIFTH
consecutive sprint, no TailwindCSS v4 bug) · the corpus gate 4/4 · the
probes PASS · 8 screenshots (672-679) pixel-verified · npm audit 0 +
pip-audit 0. The P89 register: the email-token invitations for
unregistered users + the SECURITY DEFINER read functions + the N+1
perf batch + the standing F-13 remainder.

This revision
(2026-12-04, session 197/198 / P89) was verified on the surviving-host
path (the whole stack stood through the recycle; every P88 baseline
number reproduced exactly before any change — pytest 1376 ×2 · vitest
831 · e2e:full 60/60 · mobile-nav 17/17 + translate · mypy 630 · the
p83 probe 9/9 · the env sweep zero-drift). The P89 sprint (the register
item): the EMAIL-TOKEN INVITATIONS for unregistered users — the schema
§20 (v1.2.5): core.email_invitation [the sha256 token-hash capability
row, the +7-day expiry, the partial unique index (ONE outstanding
invitation per (org, email)), the §17b RLS policy set] applied to both
live databases idempotently; the service
(apps/core/services/email_invitation_service.py: invite_unregistered /
claim / withdraw / list_outstanding — the claim requires BOTH the
token AND the authenticated user's email match, and creates the
ACCEPTED membership carrying the P85 invalidation seam); the endpoints
(the members POST DISPATCH — an existing user's email takes the P87
membership path byte-identical, an unregistered email takes the
email-token path [the typed user_not_found code is retired by design];
the roster envelope's pending_invitations; the withdraw DELETE
members/invitations/{id}/; the claim POST auth/email-invitations/
claim/); the two NEW env knobs (DEFAULT_FROM_EMAIL +
INVITATION_WEB_URL — the transactional sender + the claim link's web
origin; both templated in .env.example). PLUS the N+1 perf batch (the
P87 sweep's registered notes, RED-first query-count gates): the
payment-void recompute (one grouped allocation aggregate), the dashboard
cash-position (three org-wide aggregates), the invoicing status counts
(grouped values()+annotate + the DB-side outstanding Sum) — 4/6/18
documented walks became ≤2/≤2/≤5 with byte-identical responses. The
fresh-host walk's §2-§11 path is unchanged except the schema version
(v1.2.5 — the §20 block is idempotent; a v1.2.4 host applies §20 in
place) and the two new env knobs (both defaulted; the console email
backend needs no SMTP in dev — production wires real SMTP per §10).
The gate after the change: backend **1405P/0F/0S ×2** (1376 + the
30-test P89 batch — the retired P87 404 test) · vitest **845/845**
(831 + the hooks/card/register-claim batches) · tsc 0 · eslint 0 ·
mypy **596/823 (the ratchet SHRANK 630 → 596 — the
TenantModel.save **kwargs annotation at the source retired 30+
no-untyped-call findings tree-wide)** · **e2e:full 63/63** (60 + the
3-spec email-invitations round-trips — the claim journey reads the
token from the DELIVERED email, the dev server's console-backend log) ·
mobile-nav 17/17 + translate (re-proven POST-change — the
TWENTY-SIXTH consecutive sprint, no TailwindCSS v4 bug) · the corpus
gate 4/4 (1405 · 845 · 63 · badge 2313 — this document's own §7
expected-output comment is one of the pinned surfaces, moved with the
manifest per the P84 doctrine) · the probes PASS · 8 screenshots
(688-695) pixel-verified · npm audit 0 + pip-audit 0. The P90 register:
the SECURITY DEFINER read functions (still honestly unmotivated — no
endpoint reads audit.event_log) + the standing F-13 remainder.

This revision
(2026-12-04, session 199/200 / P90) was verified on the
SURVIVING-DATA recovery path — the sandbox recycle wiped the repo tree,
the venv and node_modules but the PG data directory survived in the
P39-class half-alive shape (the empty housekeeping subdirs lost:
`pg_notify`/`pg_logical/snapshots`/…); the non-destructive repair
(recreate the missing EMPTY dirs, restart, let WAL recovery finish)
recovered BOTH live databases intact — `ledgersg_dev` at the full P89
state (45 tables / 103 policies, the Django framework tables included)
and `test_ledgersg_dev` (39 tables), zero data loss, no schema reload
needed — and the §2-§11 stack (Redis rebuilt from source, the venv,
node_modules, chromium-1208) stood back up per this guide's own walk.
Every P89 baseline number reproduced exactly BEFORE any change (pytest
1405 ×2 · vitest 845 · e2e:full 63/63 · tsc 0 · eslint 0 errors ·
mypy 596 · the p83 probe 9/9 · the env sweep zero-drift). The P90
sprint (the full-sprint audit's own four finds — all in the
test/scaffold/docs trees, ZERO product-code changes, the honest shape
for the audit's findings): the e2e ROW-SCOPING hardening
(`e2e/email-invitations.spec.ts` — the P89 session's own live
observation, reproduced deterministically this session with a seeded
decoy invitation: the unscoped `getByText(/no account yet/i)`
strict-mode violation + the first-row `find((i) => i.id)` grab that can
withdraw the WRONG invitation; every assertion now scoped to THIS
invitation's row, the withdraw keyed by the invitation's `email` —
cruft-insensitivity proven live with the decoy present, the P74
doctrine) + the dead-var closure (the P88/P89 e2e tree's 4 eslint
warnings → 0: `orgId`+`ownerToken` cascade, `context`, `memberToken`,
`emailField`) + the backend scaffold ruff drift (conftest.py I001 +
manage.py W293 ×2 → tree-wide 0, purely cosmetic) + the docs-truth
batch (this §9's stale `795 vitest tests (97 files)` corrected to the
live 845/101; the sandbox runbook's §9 gains the non-destructive
recovery row). No API-surface change; no schema change (v1.2.5 stands);
no suite-count change — the corpus manifest does NOT move (1405 · 845 ·
63 · badge 2313, the P84 doctrine's exact no-change case). The gate
after the change: backend **1405P/0F/0S ×2** (unchanged — the scaffold
fix proven inert) · vitest **845/845** (unchanged) · tsc 0 ·
**eslint 0/0 (4 warnings → 0)** · **ruff 0 tree-wide (3 → 0)** · mypy
596/823 (the ratchet holds) · **e2e:full 63/63** (unchanged) ·
mobile-nav 17/17 + translate (re-proven POST-change — the
TWENTY-SEVENTH consecutive sprint, no TailwindCSS v4 bug) · the corpus
gate 4/4 · the p83 probe 9/9 · the env sweep zero drift · npm audit 0
+ pip-audit 0 · 8 screenshots (704-711) pixel-verified via the
canonical pair. The P91 register: the SECURITY DEFINER read functions
(still honestly unmotivated — re-verified again this session) + the
standing F-13 remainder (lfs/archive/submodule — the third-rail class).

This revision
(2026-12-04, session 201/202 / P91) was verified on a FULL-WIPE host
(every layer rebuilt per §2-§11 — PG 17 via docs/setup_pg_z.sh, the
roles + both databases + the SQL-First schema [measured live: 31
objects / 103 policies in the seven domain schemas on a fresh v1.2.5
load, exactly what §4's prose states], Redis 7.2.5 from source +PONG,
the venv, node_modules, chromium-1208, both dev servers, the canonical
bootstrap substrate) and every P90 baseline number reproduced BEFORE
any change (pytest 1405 ×2 · vitest 845/845 · e2e:full 63/63 · tsc 0 ·
eslint 0/0 · ruff 0 tree-wide · mypy 596/823 · the p83 probe 9/9 · the
env sweep zero-drift) — no live product defect. The P91 sprint (the
SCHEMA-VERSION LADDER REPAIR — the P89 sprint added §20 and stamped
the changelog + banner v1.2.5 but never moved the P65 version-gate
pin, so the header box stayed at "Version: 1.2.4", the pin test
asserted 1.2.4 itself, and §13's upgrade ladder stopped at v1.2.4: a
production host following §13 verbatim had NO documented path to the
email_invitation table): the version-gate test rewritten to DERIVE the
expected header version from the schema file's own changelog (the
drift class made structurally impossible — RED first, the header
fixed to 1.2.5, GREEN) + §13's ladder gains the v1.2.4 → §20 (v1.2.5)
row + §4's verify comment corrected to the true fresh-load count (31
— the prose already said 31, the code-block comment said 30) + the
sandbox runbook's stale 30-tables/99-policies pair corrected to the
live 31-objects/103-policies + the runbook's sequential-probe row
extended with the translate probe (the P91 session's own live race
observation) + the NEW standing gate
`tests/security/test_no_schema_doc_drift_p91.py` (4 tests, RED-first:
the schema-count surfaces pinned to DERIVED numbers — the table/view
counts from the schema file's own CREATE statements, the policy count
from the live pg_policies, the ladder row from the changelog's latest
version — the P84 corpus-truth doctrine applied to the schema-count
class). The corpus manifest MOVES this sprint (the first movement
since P89): backend 1405 → **1409** (the new gate's 4 tests), badge
2313 → **2317**, the six surfaces moved in the same commit per the
P84 doctrine. No API-surface change; the schema change is
truth-restoring only (the header now agrees with the changelog +
banner; no SQL bytes changed). The gate after the change: backend
**1409P/0F/0S ×2** · vitest **845/845** (unchanged) · tsc 0 · eslint
0/0 · ruff 0 tree-wide · mypy 596/823 (the ratchet holds) ·
**e2e:full 63/63** (unchanged) · mobile-nav 17/17 + translate
re-proven POST-change (the TWENTY-EIGHTH consecutive sprint, no
TailwindCSS v4 bug) · the corpus gate 4/4 (the manifest moved WITH
the surfaces) · the schema-doc gate 4/4 · the p83 probe 9/9 · the env
sweep zero drift · npm audit 0 + pip-audit 0 · 8 screenshots (720-727)
pixel-verified via the canonical pair. The P92 register: the SECURITY
DEFINER read functions (still honestly unmotivated — the sixth
consecutive re-verification) + the standing F-13 remainder
(lfs/archive/submodule — the third-rail class).

This revision
(2026-12-04, session 207/208 / P94) was verified on the SURVIVING-STACK
path (PG/Redis/both dev servers up, both databases at the full P93
state; every P93 baseline number reproduced BEFORE any change: pytest
1418 ×2 · vitest 845/845 · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy
596/823 · the p83 probe 9/9 · the env sweep zero-drift · mobile-nav
17/17 — no live product defect; NO Docker daemon in the sandbox — the
P93 honesty continues). The P94 sprint (THE CONTAINED BACKEND STACK,
COMPLETED — the improvement brief over the P93 Docker surfaces): the
P93 stack shipped HALF the documented celery serving pair (the worker
only, while CELERY_BEAT_SCHEDULER pins the DatabaseScheduler and §10
documents worker + beat), duplicated the env blocks line-identically,
carried no restart policies, and the orchestrator taught three
workflows it could not command. The fixes (TDD RED-first — the NEW
standing gate `tests/security/test_docker_backend_stack_p94.py`, 5
tests; the P93 gate's service-set constant moves with the truth — the
living-contract convention): the compose gains the beat service (the
DatabaseScheduler inherited, never overridden), the `x-backend-env`
anchor (pinned statically: no literal credential lines in the service
blocks; the parsed env resolves to the full contract for
api/celery/beat), `restart: unless-stopped` on all five services; the
health check sweeps ledgersg_beat (5 containers + the API HTTP check;
the five-service self-test fixtures); the orchestrator v2.1.0 gains
reinit (down -v + up --wait), db (the psql exec), and
SMOKE_EMAIL/SMOKE_PASSWORD env overrides; the initdb bootstrap guards
the schema file and echoes the both-database landing. The corpus
manifest MOVES (backend 1418 → **1423**, badge 2326 → **2331** — the
P94 gate's 5 tests; the plan's 2328 figure was an arithmetic slip, the
manifest's own badge_total computes 2331; the six surfaces in the same
commit). No API-surface change; no schema change (v1.2.5 stands). The
gate after the change: pytest **1423P/0F/0S ×2** · vitest **845/845**
[unchanged] · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy 596/823 [the
ratchet holds] · **e2e:full 63/63** [unchanged] · mobile-nav 17/17 +
translate re-proven POST-change (the THIRTY-FIRST consecutive sprint,
no TailwindCSS v4 bug) · the corpus gate 4/4 · the P94 gate 5/5 · the
P93 gate 5/5 · the brief gate 4/4 · the schema-doc gate 4/4 · the
runbook truth gate 5/5 · the p83 probe 9/9 · the env sweep zero drift ·
npm audit 0 + pip-audit 0 · 8 screenshots (768-775) pixel-verified via
the canonical pair. The P95 register: the SECURITY DEFINER read
functions (still honestly unmotivated — the ninth consecutive
re-verification) + the standing F-13 remainder (lfs/archive/submodule —
the third-rail class) + the live Docker build-and-boot proof on a
daemon-equipped host (the static/stack-gate verification is the current
ceiling).

This revision
(2026-12-04, session 205/206 / P93) was verified on the SURVIVING-STACK
path (PG/Redis/both dev servers up, both databases at the full P92
state; every P92 baseline number reproduced BEFORE any change: pytest
1413 ×2 · vitest 845/845 · e2e:full 63/63 · tsc 0 · eslint 0/0 · ruff 0
tree-wide · mypy 596/823 · the p83 probe 9/9 · the env sweep
zero-drift · mobile-nav 17/17 — no live product defect). The P93
sprint (THE CONTAINED BACKEND STACK — the Docker path made whole, per
the user's containerization brief; no Docker daemon in the authoring
sandbox, so the verification is the standing static/stack gate — the
P11 honesty, updated): the four Docker surfaces were one-quarter built
— docker-compose.yml provisioned ONE database (the pytest suite's
test_ledgersg_dev had nowhere to live, the P62 both-databases doctrine
broken on the container path), tests/check_docker_health.py was a
29-line single-service stub that died with a traceback without a
daemon, backend_api_service_docker.sh (v1.0.0, 2026-02-27) managed a
BARE-METAL /opt/venv service without invoking docker once, and the
docs named the route but left it unusable end-to-end (DEPLOYMENT's
four-line block; README still offering the HF kitchen-sink as
first-class; AGENTS/CLAUDE with ZERO docker-compose mentions). The
fixes (TDD RED-first — the NEW standing gate
`tests/security/test_docker_backend_stack_p93.py`, 5 tests): the
compose mounts `docker-initdb/02-test-db.sh` (NEW) which creates
test_ledgersg_dev when absent and loads the SAME database_schema.sql
into it; the NEW `.dockerignore` keeps the build context free of the
venv/caches/secrets; the health check is a FULL four-service sweep (db
+ redis + api + celery containers AND the API's /api/v1/health/ over
HTTP) with the designed exit contract 0/1/2 (2 = daemonless SKIP,
never a traceback) and a `--self-test` mode (pure logic against a fake
docker client) the gate asserts; the orchestrator is REWRITTEN to the
compose wrapper it was named to be (v2.0.0: up/down/restart/status/
logs/health/smoke/help — `up` runs `docker compose up -d --wait`,
`health` delegates to the health check, `smoke` adds the demo-
credential login roundtrip; exit 2 daemonless, no /opt/venv/nohup
mechanisms). The docs: this block expanded to the full walkthrough,
README's Docker section rewritten (the contained path first, the HF
artifact demoted to its honest status), AGENTS/CLAUDE carry the path.
The corpus manifest MOVES (backend 1413 → **1418**, badge 2321 →
**2326** — the stack gate's 5 tests; the six surfaces in the same
commit). No API-surface change; no schema change (v1.2.5 stands). The
gate after the change: pytest **1418P/0F/0S ×2** · vitest **845/845**
[unchanged] · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy 596/823
[the ratchet holds] · **e2e:full 63/63** [unchanged] · mobile-nav
17/17 + translate re-proven POST-change (the THIRTIETH consecutive
sprint, no TailwindCSS v4 bug) · the corpus gate 4/4 · the stack gate
5/5 · the brief gate 4/4 · the schema-doc gate 4/4 · the runbook truth
gate 5/5 · the p83 probe 9/9 · the env sweep zero drift · npm audit 0
+ pip-audit 0 · 8 screenshots (752-759) pixel-verified via the
canonical pair. The P94 register: the SECURITY DEFINER read functions
(still honestly unmotivated — the eighth consecutive re-verification)
+ the standing F-13 remainder (lfs/archive/submodule — the third-rail
class) + the live Docker build-and-boot proof on a daemon-equipped
host (the stack gate's static verification is the current ceiling).

This revision
(2026-12-04, session 203/204 / P92) was verified on the SURVIVING-STACK
path (the whole environment came back up intact — PG/Redis/both dev
servers/venv/node_modules/chromium-1208, both databases at the full P91
state [39 objects / 103 policies on the schema-loaded test DB] — and
every P91 baseline number reproduced BEFORE any change: pytest 1409 ×2
· vitest 845/845 · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy
596/823 · the p83 probe 9/9 · the env sweep zero-drift · mobile-nav
17/17 — no live product defect). The P92 sprint (THE STALE-BRIEF
MISLEADING-LANDING CLOSURE — the corpus gate's allowlist never covered
the stale half of the class): the repo-root brief family presented
March-2026 state as CURRENT — AGENT_BRIEF.md (v2.4.0, 2026-03-15:
"321 tests / 94 API endpoints / 714+ tests"), ACCOMPLISHMENTS.md (the
same vintage: "Frontend v0.1.2 — 321 Tests / Database v1.0.3 — 30
Tables"), apps/backend/BACKEND_STATUS.md (2026-02-25: "Phase 1 - Core
Module (In Progress)") — and the README's Documentation Map actively
directed "Coding agents, AI assistants" and "Project managers,
stakeholders" to them, while the PAD directory tree labelled them
"Progress Tracker"/"Developer Guidelines" with no historical marker:
any agent landing there read numbers off by thousands (321 vs 845 web
tests; 714+ vs 2321; "Phase 1" vs P92-remediated). The fix per the P64
mark-never-rewrite doctrine: dated ARCHIVED banners on all four files
(the brief pair + the backend status + the never-executed
AGENT_BRIEF_UPDATE_PLAN) each pointing at the live surfaces
(CLAUDE.md + the README status table + scripts/status_manifest.json),
history preserved verbatim — no other line changed — plus the README
map rows/tree lines and the PAD tree annotated "(historical snapshot
(2026-03)" / "(ARCHIVED 2026-03)", all pinned by the NEW standing gate
`tests/security/test_no_misleading_briefs_p92.py` (4 tests RED-first:
the banners AND the map annotations — either half regressing fails the
suite naming the drift; the P84 doctrine's other half closed). The
corpus manifest MOVES again (backend 1409 → **1413**, badge 2317 →
**2321** — the new gate's 4 tests; the six surfaces in the same
commit). No API-surface change; no schema change (v1.2.5 stands). The
gate after the change: backend **1413P/0F/0S ×2** · vitest **845/845**
[unchanged] · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy 596/823
[the ratchet holds] · **e2e:full 63/63** [unchanged] · mobile-nav
17/17 + translate re-proven POST-change (the TWENTY-NINTH consecutive
sprint, no TailwindCSS v4 bug) · the corpus gate 4/4 · the brief gate
4/4 · the schema-doc gate 4/4 · the p83 probe 9/9 · the env sweep zero
drift · npm audit 0 + pip-audit 0 · 8 screenshots (736-743)
pixel-verified via the canonical pair. The P93 register: the SECURITY
DEFINER read functions (still honestly unmotivated — the seventh
consecutive re-verification) + the standing F-13 remainder
(lfs/archive/submodule — the third-rail class).

This revision
(2026-12-04, session 193/194 / P87) was verified on a FULLY-REBUILT
host — the environment this guide's own §2–§9 walk describes, executed
verbatim (git clone → rootless PG 17 via docs/setup_pg_z.sh → the role +
BOTH databases → the SQL-First schema [30 tables · 99 policies, zero
errors] → Redis built from source [PONG] → the backend venv → the web
node_modules + the matching chromium-1208 → both dev servers → the
canonical substrate), so the guide itself is re-validated end-to-end on
a fresh host every rebuild. The P87 sprint (the P86 deferred register's
first item): the membership-management endpoints — the org-scoped
members surface (GET roster / POST invite / PATCH role / DELETE revoke,
`can_manage_users`-gated) + the member's own non-org-scoped
auth-surface invitations pair (GET my pending / POST accept — the
verified constraint: a PENDING member cannot reach org-scoped routes),
every mutation carrying the P85 invalidation seam — the B-9 window (a
revoked member keeping access up to the 300s cache TTL) now closes AT
the revoke site. Plus the two audit finds that rode along: the
`UserOrganisation.is_active` double-`@property` fix (any read was a
TypeError; zero consumers pre-P87 — the new MembershipSerializer
consumes it) and the P86 BCRS toggle's `aria-describedby` hint wiring.
This document's own §7 expected-output comment is one of the
corpus-truth gate's six pinned surfaces (moved with the manifest this
sprint, per the P84 doctrine: 1367 · 800 · 56 · badge 2223). The gate
after the change: backend **1367P/0F/0S ×2** (1333 + the 34-test P87
batch) · vitest **800/800** (799 + the hint-association spec) ·
tsc 0 · eslint 0 · mypy 630/823 (the ratchet held — the new files typed
clean) · **e2e:full 56/56** · mobile-nav 17/17 + translate (re-proven
POST-change — the twenty-fourth consecutive sprint, NO TailwindCSS v4
bug) · the probes PASS · 8 screenshots (656-663) pixel-verified via the
canonical script.


This revision
(2026-12-03, session 191/192 / P86) was verified on a SURVIVED host
again (the repo, PG 17 with its data, Redis, the venv, node_modules +
chromium-1208 all intact; the stack up: backend :8000 health 200, web
:3000). The P86 sprint (audit report 2's F-12 — the BCRS UI affordance —
plus the F-13 hygiene register's safe subset): the per-line BCRS deposit
toggle in the invoice form (an accessible checkbox driving the GST
engine's existing statutory exemption, live-previewed and reversible; the
form now sends is_bcrs_deposit the way API clients always could), the
docker/ prune (13 zero-referenced HuggingFace dockerfile variants deleted;
the real 5 kept), and the capture-script consolidation (112 per-session
scripts pruned; the canonical arg-driven
scripts/capture-screenshots-session.js pair is the new convention — the
screenshots in this repo's docs/screenshots/ from 640 on are its output).
This document's own §7 expected-output comment is one of the
corpus-truth gate's six pinned surfaces (moved with the manifest this
sprint, per the P84 doctrine). The gate after the change: backend
**1333P/0F/0S** (unchanged — no backend byte) · vitest **799/799** ·
tsc 0 · eslint 0 · mypy 630/823 · **e2e:full 56/56** · mobile-nav 17/17
+ translate · the probes PASS · 8 screenshots (640-647) pixel-verified
via the canonical script.


This revision
(2026-12-03, session 189/190 / P85) was verified on a SURVIVED host
again (the repo, PG 17 with its data, Redis, the venv, node_modules +
chromium-1208 all intact; the stack up: backend :8000 health 200, web
:3000). The P85 sprint (audit report 2's F-07 cache seam + the
F-08/09 claim-precision remainder): the membership-cache library seam
`common/membership_cache.py` (verify_membership — the middleware's own
dance lifted out, positive-only caching preserved) + the invalidation
trio (invalidate / invalidate_user / invalidate_org — the registered
B-9 revocation window closed by construction; the Redis SCAN walk
prefix-normalized against Django's `:1:` version+db key prefix), the
middleware delegating, the org-creation site carrying the seam, the
README/PAD claims scoped to their real semantics (the multi-tenancy row:
RLS defends against app query bugs; the §5 JWT invariant stated
precisely — no persistent token storage, refresh never handled by JS).
This document's own §7 expected-output comment is one of the
corpus-truth gate's six pinned surfaces (moved with the manifest this
sprint, per the P84 doctrine). The gate after the change: backend
**1333P/0F/0S** · vitest 795/795 (inertness) · tsc 0 · eslint 0 ·
mypy 631/823 · e2e:full 53/53 · mobile-nav 17/17 + translate · the
probes PASS · 8 screenshots (632-639) pixel-verified.


This revision
(2026-12-03, session 187/188 / P84) was verified on a SURVIVED host
(the repo, PG 17 with its data, Redis, the venv, node_modules +
chromium-1208 all intact; the stack up: backend :8000 health 200, web
:3000 — the §1–§11 path stood already-verified from the P83 rebuild,
and the §7 suite run this session re-proved it: pytest
**1328P/0F/0S** [the fresh-session baseline first caught the P83
overdue-sweep test's date-line window defect — date.today() is
server-local UTC+8, the sweep filters timezone.now().date() UTC, and
between 16:00 UTC and midnight UTC they disagree; fixed by deriving
every fixture date from the task's own clock; the full-suite re-run is
the exact context where the defect first surfaced] · vitest 795/795 ·
tsc 0 · eslint 0 · mypy 631/823 · e2e:full 53/53 · mobile-nav 17/17 +
the translate probe PASS — the TWENTY-FIRST consecutive sprint, NO
TailwindCSS v4 bug · the .env.example sweep holds). The P84 sprint
itself (audit report 2's F-06, closed): the standing corpus-truth gate
`tests/security/test_no_status_corpus_drift_p84.py` (4 tests, RED
while the six status surfaces carried 2,096/1270/1279/779-48/2,026 →
GREEN after the corrections) + `scripts/status_manifest.json` (the
single source: backend 1328 · web 795 · e2e 53 = 15+38 · badge 2176) +
`scripts/status_block.py` (the generator) — this document's own §7
expected-output comment is one of the six pinned surfaces; the §16
revision history below carries its era's numbers verbatim by doctrine.
The gate after the change: backend **1328P/0F/0S** · vitest 795/795
(inertness) · tsc 0 · eslint 0 · mypy 631/823 · e2e:full 53/53 ·
mobile-nav 17/17 + translate · the probes PASS · 8 screenshots
(624-631) pixel-verified.


This revision
(2026-12-03, session 185/186 / P83) was verified on a FULLY-REBUILT
host (the sandbox recycle took the repo — re-cloned; PG 17 rootless
re-installed via §3's own script with the §3 role/DB steps re-walked
[30 tables · 99 policies into BOTH databases, zero errors]; Redis
rebuilt from source [PONG]; the venv + node_modules + chromium-1208
reinstalled; the §6–§9 dev stack up [backend :8000 health 200, web
:3000]; the canonical substrate bootstrapped) and every P82 baseline
number reproduced exactly BEFORE any change — ZERO matrix drift
(backend 1320P ×2 · vitest 795/795 ×2 · tsc 0 · eslint 0 · mypy
631/823 · e2e:full 53/53 · the p47/p48/p53/p54/p55/p58/p62/p63/p72f3
probes PASS · mobile-nav 17/17 + the translate probe PASS — the
TWENTIETH consecutive sprint, NO TailwindCSS v4 bug · the
.env.example sweep holds). The P83 sprint itself is CI + test
infrastructure (audit report 2's F-05, closed): the new **e2e-live CI
lane** in `.github/workflows/ci.yml` — the full 53-spec live suite
against a REAL stack on every push (PG 16 + Redis 7 service containers,
the SQL-First schema into `ledgersg_dev`, the framework-table migrate,
the Django backend on :8000 with a health-endpoint readiness wait, the
canonical bootstrap substrate, `E2E_API_URL` at the test-step env +
`--workers=1`) — wired into the `ci-summary` needs so the lane gates
the pipeline's overall status; the no-backend subset job stays the fast
lane. Guarded by `scripts/p83-probe-ci-live-e2e.py` (9/9, the
p63/p72f3 REAL-YAML-walk idiom). The F-10 residue closed: the
overdue-marking sweep (`mark_overdue_documents_task`) — shipped P81,
seeded by `scripts/seed_beat_tasks.py` — had ZERO direct tests; the
P83 batch (4 tests) pins its own contract. The claim-precision doc
register: the security badge scoped to the closed findings register,
the WCAG bullet AA, the Quick Start's host-agnostic verification, the
roadmap E2E/CI-CD items checked off, the CLAUDE.md status-table +
Latest-Milestone drift. The gate after the change: backend
**1324P/0F/0S** (1320 + 4) · vitest 795/795 (inertness) · tsc 0 ·
eslint 0 · mypy 631/823 · e2e:full 53/53 · mobile-nav 17/17 +
translate · the probes PASS (the new p83 among them). The §1–§11 path
itself was re-walked as part of the rebuild (the validation), and the
CI lane's own steps (the .env-from-template preparation, the migrate,
the health wait, the substrate bootstrap) were validated against the
same live stack.


This revision
(2026-12-03, session 179 / P80) was verified on a FULLY-WIPED host
(the recycle took the repo, the PG data, Redis, the venv, node_modules,
the ssh shim and paramiko; only the PG deb cache, the extracted PG root
and chromium-1200 survived — the third full rebuild in five sessions)
and every P79 baseline number reproduced exactly BEFORE any change —
ZERO matrix drift (backend 1281P/0S ×2 · vitest 795/795 (97 files) ×2
· tsc 0 · eslint 0 · mypy 822/823 · build:server green + the prod-CSP
smoke 5/5 · the CI shape 15P/38S · rls_smoke 13/13 · mobile-nav 17/17
+ the translate probe PASS — the SEVENTEENTH consecutive sprint · the
p47/p48/p53/p54/p55/p58/p62/p63/p72f3 probes PASS · npm audit 0 +
--omit=dev 0 + pip-audit 0 · the .env.example sweep holds). The
rebuild itself took ZERO detours (the P79-era deviations — the DB
name, the app-role password, the LOG_DIR override — avoided by
following the documented conventions), which became the session's
deliverable: the validated rebuild sequence is now the runbook
`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md` (the
Agent-Skills-spec-compliant fast path for sandbox rebuilds: the §0
conventions, the recycle-survival survey, PG/Redis/venv/chromium, the
readiness gate, the troubleshooting table), pinned to the codebase by
the standing truth gate
`tests/security/test_sandbox_runbook_truth_p80.py` (5 tests: the
test-DB name, the app-role password line, LOG_DIR, every named entry
point, the suite-count floor — TDD-proven: the §0 line broken →
RED → restored → GREEN). The sprint's finding was on the RESET-OK
contract surface (the session's own §7-order reset ran BEFORE any
e2e): the line's documented contract ("names the full canonical
world … 4 contact(s)") was broken on pre-e2e hosts — the three e2e
marker contacts are minted by the specs' own beforeAll, and the
reset gate asserted the set one-sidedly (strays rejected, missing
markers ignored), so the fresh host printed RESET OK with "3
contact(s)" (executed RED). The P80 fix: the reset gate
find-or-creates the missing canonical marker rows before counting
(the markers' own doctrine — name + contact_type=CUSTOMER +
is_customer; the DB's contact_contact_type_check forbids blank, the
model's CharField does not — a live constraint the first draft hit),
making the RESET OK line byte-identical on every host state; the
specs' beforeAll reuses the rows (e2e:full 53/53 re-proven post-fix;
the p53/p54/p55 trilogy PASS; idempotence proven over repeated
resets). The suite moves 1281 → 1286 (+5 the truth gate's tests);
ruff 0; the web suite 795/795 unchanged (the inertness proof); no
schema change, no API-surface change, no web source change, no new
env var.

This revision
(2026-12-02, session 177 / P79) was verified on a REBUILT host (the
sandbox recycled mid-session: repo gone, PG data in the P39
partial-survival shape, Redis/venv/node_modules gone — chromium + the
PG deb cache survived; the full documented recovery re-walked: §3
roles/databases, §4 schema into BOTH DBs [30 tables · 99 policies],
§5 Redis built from source, §6 the venv, the web node_modules + the
matching chromium; the stack up, the substrate bootstrapped canonical)
and every P78 baseline number reproduced exactly BEFORE any change —
ZERO matrix drift (backend 1279P/0S ×2 · vitest 795/795 (97 files) ×2
· tsc 0 · eslint 0 · mypy 823/823 · build:server green + the prod-CSP
smoke 5/5 · the CI shape 15P/38S · rls_smoke 13/13 · mobile-nav 17/17
+ the translate probe PASS — the SIXTEENTH consecutive sprint · the
p47/p48/p53/p54/p55/p58/p62/p63/p72f3 probes PASS · npm audit 0 +
--omit=dev 0 + pip-audit 0 · the .env.example sweep holds). The
sprint's finding was on the TEST-INFRASTRUCTURE surface (the recovery
walk itself — the session re-derived the §4/§7 bootstrap and then
audited the ALTERNATIVE path the docs promise): common/test_runner.py's
SchemaTestRunner, wired by TEST_RUNNER in config/settings/testing.py
and documented in AGENTS.md as a working "Alternative" to pytest, had
ZERO live consumers (pytest never instantiates it — conftest's
django_db_setup is `pass`) and was BROKEN BY CONSTRUCTION — it loaded
the schema, then super() tried to re-create the same test DB (the
DuplicateDatabase destroy prompt — executed RED: EOFError exit 1 on
any real DB test; a "yes" at the prompt DROPPED the §4-pre-initialised
DB empty AFTER the runner's own load). The P71 dead-code class (the
scaffold-era pretense that PRESENTS as schema behavior), missed by the
P71 sweep. The P79 remediation is the pure-removal + gate pattern:
the runner file + the TEST_RUNNER key + the AGENTS.md "Alternative"
block deleted (no replacement runner — pytest is the single path, per
§7); the standing gate
tests/security/test_no_dead_test_runner_p79.py (the P71 AST-walk
shape: no LOCAL module may subclass Django's test runners, no
settings module may assign TEST_RUNNER) pins the closure — the suite
moves 1279 → 1281 (+2 the gate's own tests); the mypy ratchet shrinks
823 → 822/823 (the runner carried 1 error; the never-grows rule
holds with +1 headroom). The §4 fresh-host path itself was validated
by the recovery walk (the session's three detours — a wrongly-named
test DB, a custom app-role password vs the documented
CHANGE_ME_IN_PRODUCTION default [the DEPLOYMENT.md:440 note], a
LOG_DIR override vs the documented default — were deviations FROM
the docs, repaired BY the docs: the validation).

This revision
(2026-12-02, session 176 / P78) was verified on a SURVIVED host (the
first non-recycled host in four sessions: PG running with its data
intact [30 tables · 99 policies], Redis PONG, the venv + node_modules
+ chromium intact, the stack up, the substrate canonical) and every
P77 baseline number reproduced exactly BEFORE any change — ZERO
matrix drift (backend 1279P/0S ×2 · vitest 795/795 (97 files) ×2 ·
tsc 0 · eslint 0 · mypy 823/823 · build:server green + the prod-CSP
smoke 5/5 · the CI shape 15P/38S · rls_smoke 13/13 · mobile-nav 17/17
+ the translate probe PASS — the FIFTEENTH consecutive sprint · the
p46 [two-run contract]/p47/p48/p53/p54/p55/p58/p62/p63/p72f3 probes
PASS · npm audit 0 + --omit=dev 0 + pip-audit 0 · the .env.example
sweep holds · the CI pipeline GREEN live on 75ef0b08). The sprint's
finding was on the AUDIT TRAIL's collection contract (the P77
report's carry-forward, examined at the collected-orgs level): the
GC's own TRIGGER-WRITTEN audit rows escape every collection — the
audit trail is written by DB triggers (audit.log_change()), the
Django collector plans its audit-row cascade BEFORE the triggers
write the collection's own DELETE records, and the table carries no
FK by design — so the escapees accumulated forever (executed RED: a
fresh p52 universe's collection RAISED the orphan count 2005 → 2670;
measured standing pile: 4000 rows = 72% of the table), while the
GC's docstring claimed "audit rows" collected — false in fact. The
P78 remediation is the AUDIT-ORPHAN pass — no schema change, no
backend source change, no web source change, no e2e spec change:
(1) the GC gained the post-delete SWEEP (every dead-org event_log
row — its own escapees + the accumulated pre-P78 pile; the demo
org's own canonical history untouched; the post-state prints the
swept count — GREEN: 4000 collected → 0 orphans, the demo org's
1045 rows retained); (2) the reset gate ASSERTS zero audit orphans
(a VERIFY FAIL names the count) + the RESET OK line gained the
"audit orphan(s) 0" segment (the P74/P75/P76/P77 output-contract
convention); (3) the new --gate-only flag runs only the verification
block — the FAIL-path proof tool (planted orphan → exit 1 naming the
problem; the full reset's sweep then heals it — the reset heals what
it can, the gate catches what it can't); (4) the p55 probe's regex
gained the optional segment (parsing every historical shape — one
word-order bug in the first draft caught and fixed by the probe
itself, the TDD loop working as designed). The user-orphan class
measured ZERO (no separate sweep warranted); the bank-account
field-level and org-settings surfaces carry no mutator (no finding —
the theoretical-only class, documented as examined).

This revision
(2026-12-02, session 174 / P77) was verified on a FULL-RECYCLE fresh
host (the sandbox wiped the repo + PG's data dir [the documented
partial-survival class: pg_notify missing under a surviving PG_VERSION
— the installer's idempotence guard fooled; wiped + re-initdb'd via
docs/setup_pg_z.sh] + Redis + the venv + node_modules; the repo
re-cloned at f8cddeb, the ledgersg role + both databases re-created +
database_schema.sql re-loaded [§4's counts exact: 30 tables · 99
policies], Redis re-installed rootless, the backend venv re-created
via the pip-carrying python3.12 + .env from the template [the
documented two-convention alignment: the role's password set to the
scripts' ledgersg_secret_to_change AND the backend given its .env so
both agree], node_modules + chromium re-installed, the substrate
bootstrapped + reset to canonical) and every P76 baseline number
reproduced exactly BEFORE any change (backend 1279P/0S ×2 · vitest
795/795 (97 files) ×2 · tsc 0 · eslint 0 · mypy 823/823 · build:server
green + the prod-CSP smoke 5/5 · the CI shape 15P/38S · rls_smoke
13/13 · mobile-nav 17/17 + the translate probe PASS — the FOURTEENTH
consecutive sprint · the p46 [two-run contract]/p47/p48/p53/p54/p55/
p58/p62/p63/p72f3 probes PASS · npm audit 0 + --omit=dev 0 + pip-audit
0 · the .env.example sweep holds · the CI pipeline GREEN live on all
three P76-era pushes [6378f979/4912216d/f8cddeb — the actions-page
read]) — ZERO matrix drift; the sprint's finding was on the
CANONICAL-CONTACT PROFILE surface (the P76-M2 follow-on, one level
deeper: the gate asserted the contact NAME SET — but never the FIELDS
on the canonical row). The P77 remediation is the CANONICAL-PROFILE
pass — no behavior change, no API-surface change, no schema change,
no backend source change, no web source change, no e2e spec change:
(1) TWO MINTERS DISAGREED on the canonical contact's profile — the
bootstrap's documented "truthful profile" (P50/TOOLING-P50-M4+M5: uen
519234567K · gst_reg_number M9123456X · peppol_id 0195:519234567K)
vs the p11 e2e helper's UNCONDITIONAL PATCH of its own round-trip
vector over the same row (uen T08LL1234A et al — executed RED: RESET
OK printed while the row carried p11's values); (2) the fix rides the
P75 "Demo Operating" precedent in the RESET layer (the spec's PATCH
is the surface under test and stays BY DESIGN): the compactor
RESTORES the bootstrap's mint on every reset (idempotent; the
non-minted fields phone/address_line_1/postal_code reset to blank,
the bootstrap's own shape) + the gate ASSERTS the canonical profile
(a VERIFY FAIL names the drifted fields); the round trip is
psql-verified (p11 mutates → the reset restores → RESET OK); the
reset heals what it can, the gate catches what it can't. The RESET OK
contract is unchanged in shape (12/0/0/1 bank account/the canonical
contact set/probe set 0/0/1417.00) — but its "canonical world" claim
is now true in fact on the profile surface too.

This revision
(2026-12-01, session 172 / P76) was verified on a SURVIVED host at
audit time (the sandbox kept the repo at eb4070e6 + PG running with
both databases + all four roles + the §4-exact schema, Redis, the
venv, node_modules, chromium, and the live stack — the first
fully-survived verification; the substrate reset to canonical ran
BEFORE any audit line; a mid-session recycle then re-cloned the repo
and the sprint was re-executed deterministically with the same
findings — every number below re-measured on the re-built host) and
every P75 baseline number reproduced exactly BEFORE any change
(backend 1279P/0S ×2 · vitest 795/795 (97 files) ×2 · tsc 0 · eslint 0
· the coverage ratchet exit 0 · build:server green + the prod-CSP
smoke 5/5 · e2e:full 53/53 from a TRUE canonical reset · the CI shape
15P/38S · rls_smoke 13/13 · mobile-nav 17/17 + the translate probe
PASS — the THIRTEENTH consecutive sprint · mypy 823/823 · npm audit 0
+ pip-audit 0 · the .env.example sweep holds · the schema drift zero
[99 policies]) — ZERO matrix drift; the sprint's finding was on the
E2E MINT surface (the audit seam this sprint, the session-170
"suggested next"). The P76 remediation is the E2E MINT-CONVENTION
pass — no behavior change, no API-surface change, no schema change,
no backend source change, no web source change (the one web diff is
an e2e SPEC file's mint address + comment): (1) the p10 e2e spec's
register mint moved to the probe convention domain (e2e-p10-<stamp>@
ledgersg.example.sg — GC-collectable by construction; the register
endpoint has no domain restriction, the journey unchanged) + the GC
gained the e2e-p10--prefix + @ledgersg.sg pair as its THIRD criterion
for the FOUR accumulated pre-P76 universes (verified live: they stood
through every RESET OK while the line printed "probe set 0/0" —
collected this session); (2) the canonical CONTACT world: the
compactor collects every other "E2E"-prefixed contact nothing
references (RESTRICT-aware) + the reset gate asserts the set + the
RESET OK line names it (4 contact(s)); the p55 probe's RESET-OK regex
tolerates every historical shape. The RESET OK contract:
RESET OK — canonical 12 documents · 0 payments · 0 bank transactions ·
1 bank account(s) · 4 contact(s) · probe set 0 users / 0 orgs ·
aged 1417.00.

This revision
(2026-12-01, session 170 / P75) was verified on a FULL-RECYCLE fresh
host (the sandbox wiped to download/ + upload/ only: the repo
re-cloned at b2b62f96, the PG binaries survived but the data dir was
partially wiped — the documented partial-survival class, re-initdb'd
via docs/setup_pg_z.sh; the ledgersg role + both databases re-created +
database_schema.sql re-loaded [§4's counts re-verified exact], Redis
re-installed rootless, the backend venv re-created, node_modules +
playwright chromium re-installed) — so the §1–§11 path ran end-to-end
from nothing AGAIN, the fifth full-recycle verification of the guide's
own story, and every P74 baseline number reproduced exactly BEFORE any
change (backend 1279P/0S ×2 · vitest 795/795 (97 files) · tsc 0 ·
eslint 0 · the coverage ratchet exit 0 · build:server green + the
prod-CSP smoke 5/5 · e2e:full 53/53 from a TRUE canonical reset · the
CI shape 15P/38S · rls_smoke 13/13 · mobile-nav 17/17 + the translate
probe PASS — the TWELFTH consecutive sprint · mypy 823/823 · npm audit
0 + pip-audit 0 · the .env.example sweep holds) — ZERO matrix drift;
the sprint's findings were all on the SUBSTRATE-TOOLING surface (the
audit seam this sprint). The P75 remediation is the SCRATCH-SUBSTRATE
COMPLETENESS pass — no behavior change, no API-surface change, no
schema change, no backend source change, no web source change: (1) the
rls_smoke's mint moved to the probe convention domain + the GC gained
the rls_smoke_-prefix criterion for the accumulated pre-P75 universes
+ the GC's delete order is now explicit (payments -> bank accounts ->
org cascade — the RESTRICT/PROTECT web, hit live on the first
collection attempt); (2) the bootstrap's NEW step 3b mints the
canonical "Demo Operating" bank account (the p47/p48 probes'
bank-account dependency is DOCUMENTED CANONICAL STATE, previously
satisfied only by un-reset e2e mints — executed RED: both probes exit
1 on a bank-account-free substrate) + the compactor collects every
non-canonical bank account + the reset gate asserts exactly one
canonical account; (3) the reset's probe-set query gained the same
union as the GC (the "probe set 0/0" claim true in fact). The proofs:
the GC collected the standing rls_smoke universe (165 rows incl.
cascades), p47/p48 GREEN on the canonical state, e2e:full 53/53 from
the remediated reset with the post-run reset returning exactly the
canonical world (RESET OK — 12 documents · 0 payments · 0 bank
transactions · 1 bank account(s) · probe set 0/0 · aged 1417.00), the
p53/p55/p46 probes PASS, the backend suite 1279P/0S unchanged ×2 + the
web suite 795/795 unchanged ×2 (the inertness proofs — the sprint
touches no production file). The CI pipeline GREEN on all three P74
pushes (verified live from GitHub's actions page — the P74 closure
read completed this session).

This revision
(2026-12-01, session 168 / P74) was verified on a FULL-RECYCLE fresh
host (the sandbox was wiped to download/ + upload/ only: the repo
re-cloned at 20304685, rootless PG 17 re-installed via
docs/setup_pg_z.sh, the ledgersg role + both databases re-created +
database_schema.sql re-loaded [§4's counts re-verified exact: 30
domain tables · 47 NUMERIC(19,4) · 0 audit INSERT policies], Redis
re-installed rootless, the backend venv re-created, node_modules +
playwright chromium re-installed) — so the §1–§11 path ran end-to-end
from nothing AGAIN, the fourth full-recycle verification of the
guide's own story, and every P73 baseline number reproduced exactly
BEFORE any change (backend 1279P/0S ×2 · vitest 795/795 (97 files) ·
tsc 0 · eslint 0 · the coverage ratchet exit 0 · build:server green +
the prod-CSP smoke 5/5 · the CI shape 15P/38S · rls_smoke 13/13 ·
mobile-nav 17/17 + the translate probe PASS — the ELEVENTH
consecutive sprint · mypy 823/823 · npm audit 0 + pip-audit 0 · the
schema drift re-check zero · the .env.example sweep holds) — with ONE
drift, the sprint's own finding: the e2e:full run failed 52/53 on
the freshly-reset substrate (the banking statement-import spec's
strict-mode violation — its bare role locator resolves to TWO "Import
Statement" buttons whenever the transactions list is empty: the
section-header CTA + the empty-state card's own button). The P74
remediation is E2E RUN-STABILITY — no behavior change, no
API-surface change, no schema change, no backend source change: the
spec's click scoped to the header CTA (the "Bank Transactions"
heading region — one button on EVERY substrate state), and — the
second finding the sprint's own screenshot capture surfaced — the
substrate compactor's BANK-TRANSACTION collection gap closed (the
pre-P74 compactor collected documents/payments/journal entries but
never banking.bank_transaction, so imported statements survived every
`make substrate-reset` while the gate printed RESET OK; the
verification now asserts bank transactions = 0 and the RESET OK line
names the count — §9's P74 note). The proofs: the remediated spec
green on the SAME empty substrate (the RED run's state), the FULL
e2e:full 53/53 from a TRUE canonical reset (the M1+M2 interaction),
the p53/p55/p46 probes PASS, lint-scripts 0, the backend suite
1279P/0S unchanged ×2 (the inertness proof — the sprint touches no
backend file). The CI pipeline GREEN on all four post-P72 pushes
(read live from the public GitHub API).

This revision
(2026-12-01, session 166 / P73) was verified on a FULL-RECYCLE fresh
host (the deepest class — the sandbox was wiped to `download/` +
`upload/` only: the repo re-cloned at `19e730fe`, rootless PG 17
re-installed via `docs/setup_pg_z.sh`, the `ledgersg` role + both
databases re-created + `database_schema.sql` re-loaded [§4's counts
re-verified exact: 30 domain tables · 47 NUMERIC(19,4) columns · 0
audit INSERT policies], Redis re-installed rootless, the backend venv
re-created, node_modules + playwright chromium-1208 re-installed) — so
the §1–§11 path ran end-to-end from nothing AGAIN, the third
full-recycle verification of the guide's own story, and every P72
baseline number reproduced exactly BEFORE any change (backend 1279P/0S
×2 · vitest 786/786 (95 files) · e2e:full 53/53 · the CI shape
15P/38S · rls_smoke 13/13 · mobile-nav 17/17 + the translate probe
PASS — the TENTH consecutive sprint · mypy 823/823 · npm audit 0 +
pip-audit 0 · the schema drift re-check zero · the `.env.example`
sweep holds). The P73 findings + remediation: the five create-next-app
scaffold SVGs in `apps/web/public/` (zero references repo-wide — the
web-side scaffold-artifact register, the P70/P71 class) deleted
RED-first + the NEW no-dead-public-assets standing gate
`apps/web/src/__tests__/no-dead-public-assets.test.ts` (RED the
5-file register → GREEN 4/4; the public/ folder leaves the tree — the
build + prod-CSP 5/5 + e2e 53/53 all green without it); the web
manifest's own no-dead-dependencies standing gate
`apps/web/src/__tests__/no-dead-dependencies.test.ts` (the P69
hand-walk institutionalized — 39/39 alive, the machinery proven by the
synthetic-manifest self-tests + a live injection drill: a fake dep
flagged, then reverted byte-identical); and this guide's own §9 truth
pass (the frontend-gates line had sat four sprints stale at 779/92 —
the live count 786/95 at the sprint's start, 795/97 after the gates).
The backend tree is UNTOUCHED by the sprint (the suite 1279P/0S
unchanged ×2). The CI pipeline GREEN and STABLE on all three post-P72
pushes (read live from the public GitHub API).

This revision
(2026-12-01, session 164 / P72) was verified on a FULL-SURVIVAL recycle
(the repo git-pulled; PG 17 with both databases, Redis, the backend
venv, node_modules + playwright chromium all survived; the substrate
reset to canonical and every P71 baseline number reproduced exactly
BEFORE any change — ZERO matrix drift). The P72 remediation is
CI-HEALTH + MANIFEST DELETION — no behavior change, no API-surface
change, no schema change (the §19 v1.2.4 surface is untouched; this
guide's §1–§15 flow is byte-identical): the CI pipeline's own RED
status closed (the first sprint to walk the pipeline's live state —
the last three pushes all failed: the e2e job's Playwright-chromium
install step exits 1 on the drifting ubuntu-latest image while the
same pinned @playwright/test 1.58.2 + its chromium build run green in
the dev sandbox — the runner pinned to ubuntu-24.04 + one bounded
install retry; the security-scan job's `safety check` can never pass
again [safety 3.8.1 itself requires filelock<4.0 while its own DB
flags every filelock >=3.20.4 — proven live on the exact CI-shaped
tree, exit 64, 14 findings] — the gating auditor swapped safety ->
pip-audit, the PyPA auditor over the authoritative PyPI advisory DB, 0
findings verified live — the P71 report's own suggested-next,
institutionalized as the CI step; the stale 1199 header count brought
to the live number), and THREE never-referenced production pins
deleted RED-first (the P68 py-moneyed class, now with its own gate
tests/security/test_no_dead_dependencies_p72.py — RED the 3-pin
register -> GREEN 9/9): pydantic==2.12.5 (zero references repo-wide;
the pin carried the live safety-DB advisory SFTY-20261109-23230),
structlog==25.5.0 (the never-wired "Structured logging" pretense),
argon2-cffi==25.1.0 (the hasher never selected — the security-shaped
capability protecting nothing) + the dev-chain close (pre-commit
retired — no .pre-commit-config.yaml exists; its only living function
was transitively supplying PyYAML to the p63 wiring probe — now the
explicit pyyaml==6.0.4 dev pin; the virtualenv->python-discovery->
filelock chain's 13 safety-DB advisories leave the manifest tree). The
suite 1270P/0S -> 1279P/0S (+9 the gate; the deletions remove zero
tests; two consecutive runs on the venv re-created from the cleaned
manifest); the mypy ratchet 823/823 unchanged; the mobile-nav verdict
holds for the NINTH consecutive sprint — NO TailwindCSS v4 bug.
§7's expected count is the only step-level edit (1270 -> 1279 with the
P72 genealogy). The post-push follow-up loop closed the security-scan
job's pip-audit step at its ROOT CAUSE (three pushes' runs read live:
the audit ran on the runner's SYSTEM python — pip-audit's environment
mode audits every installed distribution, and the ubuntu image bakes
its own pip/setuptools/wheel there [all image-era versions carry live
advisories; the repo's own tree audits 0, re-proven on both python
3.12 and 3.13] — so the gate failed on packages the repo never asked
for): the job now runs actions/setup-python@v5 with 3.12 + the runner
pinned to ubuntu-24.04 + the install AND audit routed through a fresh
.audit-venv (the audited scope is exactly the project tree + the
pinned tooling), guarded RED-first by
scripts/p72f3-probe-ci-audit-scope.py (5/5; the ci.yml version
comment 1.2.7).

This revision
(2026-12-01, session 162 / P71) was verified on a FULL-RECYCLE fresh
host (the sandbox was wiped to download/ + upload/ only — the repo
re-cloned, rootless PG 17 re-installed via docs/setup_pg_z.sh, the
ledgersg role + both databases re-created with database_schema.sql
re-loaded, Redis re-installed rootless, the backend venv re-created,
node_modules + playwright chromium re-installed, the substrate
bootstrapped + reset to canonical [make substrate-reset --full → RESET
OK, 12/0/1417.00] and every P70 baseline number reproduced exactly
BEFORE any change — ZERO matrix drift this sprint). The P71 remediation
is DEPENDENCY-HEALTH + DELETION — no behavior change, no API-surface
change, no schema change (the §19 v1.2.4 surface is untouched; this
guide's §1–§15 flow is byte-identical): the pytest advisory
PYSEC-2026-1845 (CVE-2026-57845, CVSS 6.8 — the /tmp/pytest-of-{user}
local-access pattern; a dev-group dependency, never shipped) closed
in-range on the pinned dev dependency (pyproject.toml pytest==9.0.2 →
9.0.3, the patched release in the same 9.0.x line — the pip-audit walk's
first finding, its RED→GREEN proof pip-audit 2 findings → 0, the
inertness proof the full suite ×2), and the dead MIGRATION surface
deleted (the P70 report's own suggested-next class): common/migrations/
— the tree's last migrations directory, never executed by ANY documented
flow (this guide's §4 loads the schema via psql; pytest runs
--no-migrations) — plus the pre_migrate signal handler + wiring in
common/apps.py (the scaffold-era schema-creation pretense; its SQL
carried GRANT USAGE ... TO PUBLIC grants the RLS design never makes) +
the NEW no-dead-migrations standing gate
tests/security/test_no_dead_migrations_p71.py (RED the register → GREEN
13/13); the URL/route-table seam walked + closed EMPTY with evidence
(scripts/p71-probe-url-table.py — 85/85 routes enumerated; the names are
the deliberate documentation convention, zero reverse() consumers by
design). The suite 1257P/0S → 1270P/0S (+13 the gate; the deletions
remove zero tests; two consecutive runs); the mypy ratchet re-pinned
DOWNWARD 825 → 823 (the dead register carried 2 errors); the mobile-nav
verdict holds for the EIGHTH consecutive sprint — NO TailwindCSS v4 bug.
§7's expected count is the only step-level edit (1257 → 1270 with the
P71 genealogy).

This revision
(2026-12-01, session 160 / P70) was verified on a FULL-SURVIVAL-recycle
sandbox (the repo, PG, Redis, the venv, node_modules and the daemonised
dev stack [web :3000 + both backends] all survived; the substrate was
reset to canonical and every P69 baseline number reproduced exactly
BEFORE any change — with two matrix drifts themselves the sprint's
findings: the shipped P69 gate file carried an E501 line over the
tests-tree floor, and a new cross-spawn critical advisory had landed on
the dev-only eslint chain). The P70 remediation is GATE-HEALTH + DELETION
— no behavior change, no API-surface change, no schema change (the §19
v1.2.4 surface is untouched; this guide's §1–§15 flow is byte-identical):
the dead SETTINGS tier closed (the P69 report's own suggested-next seam —
four zero-reader module-level assignments in config/settings deleted
[the scaffold-era decimal/financial trio MONEY_PRECISION /
DISPLAY_PRECISION / DEFAULT_CURRENCY, and the no-op MIGRATE flag whose
real mechanism was always the pytest.ini --no-migrations addopt], the
pytest.ini narrative corrected with it), the P69 gate file's E501 line
wrapped to the floor (the standing ruff tests E501 gate repaired: 1 →
0), and the cross-spawn critical advisory closed in-range
(package-lock 7.0.6 → 7.1.2 via npm audit fix — the patched release
inside eslint's semver spec, no override forcing, no engine-floor
conflict; prod exposure was verified 0 via npm audit --omit=dev both
before and after). One new standing gate pins the settings tier:
tests/security/test_no_dead_contract_classes_p70_settings.py (a
reference walk over config/settings with the Django/Celery/CORS/
ratelimit/DRF contract keys the skip set — RED the 4-key register →
GREEN 0). The suite moves 1247P/0S → 1257P/0S (+10 the gate; the
deletions remove zero tests); vitest 786/786 and e2e 53/53 unchanged
(the dev-dep bump proven inert); the schema-vs-live drift re-check
zero drift; npm audit 0 (repaired). §7's expected count updated with
the P70 genealogy.

This revision
(2026-12-01, session 158 / P69) was verified on a FULL-SURVIVAL-recycle
sandbox (the repo, PG, Redis, the venv, node_modules and the daemonised
dev stack [web :3000 + both backends] all survived; the substrate was
reset to canonical and every P68 baseline number reproduced exactly
BEFORE any change). The P69 remediation is DELETION-ONLY — no behavior
change of any kind, no API-surface change, no schema change (the §19
v1.2.4 surface is untouched; this deployment guide's §1–§15 flow is
byte-identical): the sprint closed the dead CONTRACT layer the P68
gate never walked — 27 zero-reference defs deleted (12 never-routed
DRF serializer classes + the TrialBalanceEntrySerializer cascade, 4
never-applied permission classes [security-shaped capability protecting
nothing], 4 never-raised exception classes, 6 dead model members [the
abstract SequenceModel no concrete model inherits, the model methods/
properties no consumer calls, the system-role definitions dict
duplicated inline by the live role-creation path], the flat-service
method in the single apps/coa/services.py module the P68 gate's
directory-only glob never walked, and the never-read contextvar getter
+ its dead store). Two new standing gates pin the class:
tests/security/test_no_dead_contract_classes_p69.py (backend, the
whole-tree reference walk over the contract seams, the P68 gate's
flat-module hole closed) and apps/web/src/__tests__/dead-exports.test.ts
(web, the symbol tier under the file tier: no fully-dead exported
symbol — 28 web dead exports deleted incl. the cascades). The suite
moves 1238P/0S → 1247P/0S (+9 the backend gate; the deletions remove
zero tests — none of the 27 was ever referenced by any test); vitest
783 → 786 (+3 the web gate; two consecutive runs); the mypy ratchet
re-pinned DOWNWARD 849 → 825 (the shrink-only ratchet's documented
convention); the schema-vs-live drift re-check re-run (99 RLS policies
+ the full pg_dump surface, identical — zero drift). §7's expected
count updated with the P69 genealogy.

This revision
(2026-12-01, session 156 / P68) was verified on a FULL-SURVIVAL-recycle
sandbox (the repo, PG, Redis, the venv, node_modules and the :3000 web
server survived; only the two daemonised backends were re-daemonised;
the substrate was reset to canonical and every P67 baseline number
reproduced exactly BEFORE any change). The P68 remediation is
DELETION-ONLY — no behavior change of any kind, no API-surface change,
no schema change (the §19 v1.2.4 surface is untouched; this deployment
guide's §1–§15 flow is byte-identical): the sprint closed the P0
audit's L-06 register, dead code standing since 2026-11-21 — 8
zero-reference service methods (GSTCalculationService.calculate_tax_
inclusive_gst + validate_gst_precision, GSTReturnService.get_f5_json,
TaxCodeService.validate_tax_code_for_invoice + get_current_gst_rate,
the three private TransmissionService _get_*_service helpers), the
test-only `Money` class in common/decimal_utils.py (+ its 7 tests),
the never-imported `py-moneyed==3.0` dependency (pyproject.toml), the
never-imported `next-themes` dependency (apps/web), and the
never-rendered `match-suggestions.tsx` component (+ its test). Two new
standing gates pin the class: tests/security/test_no_dead_service_
methods_p68.py (backend, a whole-tree reference walk) and
apps/web/src/__tests__/orphan-graph.test.ts (web, an import-graph
reachability walk from the Next.js entry surface, dynamic imports
resolved). The suite moves 1236P/0S → 1238P/0S (−7 Money tests +9 the
backend gate); vitest 786 → 783 (−6 the component's tests +3 the web
gate); the mypy ratchet re-pinned DOWNWARD 859 → 849 (the deletions
shrink the count — the shrink-only ratchet's documented convention);
the vitest src/app/** coverage floor re-measured at the shrunk surface
(lines 77 → 76, statements 76 → 75: the dead component's test-exercised
lines left the tier's denominator). A fresh schema-vs-live drift check
(scratch DB loaded from database_schema.sql, all 99 RLS policies + the
full pg_dump surface compared byte-identical) was added to the audit
register as evidence the SQL-First contract holds.


This revision
(2026-12-01, session 154 / P67) was verified on a FULL-SURVIVAL-recycle
sandbox (the lightest class ever: the repo, PG, Redis, the venv,
node_modules AND the entire daemonised stack [:8000, :8001, :3000] all
survived — nothing needed re-daemonisation; the substrate was reset to
canonical and every P66 baseline number reproduced exactly BEFORE any
change). The P67 remediation is TEST-LAYER ONLY — no production code,
no schema change (the §19 v1.2.4 surface is untouched; this deployment
guide's §1–§15 flow is byte-identical): the suite's LAST remaining skip
— the registered H-08 send_invoicenow deferral — was a VACUOUS test
(a docstring plus a sole unconditional `pytest.skip`, zero assertions)
over functionality shipped the same day the deferral was registered
(P5/C-2 wired the real transmission pipeline: the PeppolTransmissionLog
row + the Celery task + the real log id). The test body is now written
to its documented contract (queue the real task, return the real log
id, the log row at PENDING) and the suite moves 1229P/1S → **1236P/0S
— the ZERO-SKIP suite** (§7 updated). The new standing gate
`tests/security/test_no_vacuous_skips_p67.py` pins the class-level
lesson: no test function may be a docstring + a sole unconditional
`pytest.skip(...)` call (a test that can never assert anything — the
sanctioned shapes, proven by the gate's own self-tests, are skipif, the
conditional runtime skip with assertions after the guard, and a runtime
skip in a body that also pins contract). The read-side audit-log review
(the register's suggested next) concluded this session with live
evidence: a self-set tenant context as `ledgersg_app` exposes any
org's rows (audit/documents/journal alike) — the caller-settable-GUC
ground truth every tenant table's SELECT policy carries; registered as
the reviewed architectural limit (no API endpoint reads audit.event_log
— re-verified; a DB-layer closure would need per-table SECURITY
DEFINER read functions, a migration-weight change with no current
consumer). No API/frontend/schema/config changes. The §1–§15 path and
all commands in this guide are unchanged.


This revision
(2026-12-01, session 152 / P66) was verified on a SHALLOW-recycle
sandbox (the repo, PG, Redis, the venv, node_modules and even the :3000
web server all SURVIVED; only the two daemonised backends died and were
re-daemonised). The P66 remediation is TEST-LAYER ONLY — no production
code, no schema change (the §19 v1.2.4 surface is untouched; this
deployment guide's §1–§15 flow is byte-identical): the four
never-executing tests (three rate-limit security tests + one
stale-skipped contract test, all dead-skipped since their writing) now
run and pass — the suite count moves 1219P/5S → **1229P/1S** (§7
updated; the only remaining skip is the registered H-08 deferral), and
the new standing gate `tests/security/test_no_dead_skips_p66.py`
pins the class-level lesson (no unconditional `@pytest.mark.skip` may
land again — the sanctioned shapes are `skipif` and the runtime
`pytest.skip(...)`). The rate-limit live checks in the P10 spot-check
block (§9) are now pinned by executing tests
(`tests/security/test_rate_limiting.py::TestAuthRateLimiting` +
`TestGlobalThrottling` — the register 5/hour and login 10/min 429s and
the DRF user throttle 5/minute, all executing wherever the cache
backend is live, including CI's redis:7 service). Every P65 baseline
number reproduced exactly before any change, and the full gate matrix
re-measured green after (the screenshots 480–487 re-captured on the
reset canonical substrate).

This revision
(2026-12-01, session 150 / P65) was re-verified on a SHALLOW-recycle
sandbox — the lightest class since P49: the repo, the PG binaries + data
dir + socket, Redis, the backend venv AND node_modules all SURVIVED the
recycle; only the daemonised stack died, and the §1–§11 path shrank to
the stack re-daemonisation + the substrate reset — every P64 baseline
number reproduced exactly before any change (pytest 1207P/5S · p62 5/5 ·
p63 4/4 · the lint gates 0 · mypy 859/859 · vitest 786/786 at the P64
ratchet · tsc/eslint 0 · build + prod-CSP 5/5 · e2e:full 53/53 ·
CI-shape 15P/38S · rls 13/13 · mobile-nav 17/17 + translate PASS ·
RESET OK 12/0/1417.00). The P65 headline: the audit-log write surface
FULLY closed — two app-role-reachable shapes remained open under the
§18 scoped policy (both proven live: the NULL-org noise forgery, row id
716; the set_config context-setting bypass), and the §19 closure
(schema v1.2.4) makes audit.append_event (SECURITY DEFINER, the
log_change search_path discipline) the ONLY INSERT path: the org is
DERIVED from a live whitelisted subject row — the entity itself, or the
bank_account/payment anchor for the import-batch and post-delete shapes
— never a caller-supplied parameter, never the tenant context; the
INSERT policy is DROPPED (direct INSERT denied for every non-superuser
shape); the emission layer migrates to AuditEventLog.emit (the 11 ORM
sites; _emit_auth_audit sheds the P64 SET LOCAL machinery). The new
standing gate tests/security/test_audit_log_secdef_writers_p65.py
(11 scenarios) + the P64 gate's now-inverted scenarios updated in place.
§4's verification queries now expect NO INSERT policy + the pinned
append_event proconfig; §13's ladder gains the v1.2.3 → §19 line; §7's
expected count moves to 1219; §12.3 gains the two REJECTED-forgery live
checks. The vitest per-glob coverage tiers raised at the engine-measured
floor (lib/hooks/app — the P64 register's json-aggregation follow-up).

This revision
(2026-11-30, session 136 / P58) was re-verified on a FULLY-RECYCLED fresh
sandbox — the recycle lost the clone, the venv, node_modules, Redis AND
the PG binaries AND the PG data directory this time (the SECOND complete
loss since P49), so the guide's §1–§11 path ran end-to-end from nothing:
the PG 17 install + roles/databases + schema load (30 domain tables + 47
NUMERIC(19,4) columns), Redis 8.0.2 rootless, the venv (django 6.0.10) +
npm ci + chromium-1208, the daemonised stack (:8000, :8001 as
`ledgersg_app`, :3000), the §9 bootstrap, `make substrate-reset` → the
canonical 12/0/aged 1417.00 — every documented count reproduced exactly.
The P58 headlines: the gate's own truths (the mypy ratchet now runs from
ANY interpreter — `sys.executable -m mypy` — so the CI step can actually
run on the GitHub runner, and a crashed mypy is a hard FAIL instead of a
false-green 0; `make lint-mypy` exit 0 at 860 — the pin P59 later shrank
honestly to **859** via the invoicing/tasks.py `list[str]` params; P61
closed the seam's last sibling: an interpreter with NO mypy prints
"RATCHET OK — 0/859" because `python -m mypy` exits rc=1 with zero
stdout — the fix makes the rc=1-with-zero-findings shape a hard FAIL,
provable by scripts/p57-probe-mypy-gate.py S4) + the
compactor's
reversal-partner contract delivered (the pointer-following closure + the
two-phase JE delete around `chk_reversal_consistency` + the reset gate's
new journal-entry assertions) + the GC's blast-radius guards + the ruff
UP slice (production 148 → 42). NEW in this revision: the §0 production
path in one page (the dev-vs-prod step table an operator previously had
to derive by merging §1–§11 with §12) and the §12 backup/restore
procedure (the tested pg_dump/pg_restore/verify sequence). The prior
revision (2026-11-30, session 132 / P57) was re-verified on a FULLY-RESET sandbox
— the recycle lost the clone, the venv, node_modules, Redis AND the PG
binaries, but the PG data directory SURVIVED and was REPAIRED (the new
§3 sub-path: 12 emptyable runtime subdirectories recreated
[pg_notify, pg_serial, pg_snapshots, pg_twophase, pg_stat,
pg_stat_tmp, pg_replslot, pg_logical/snapshots, pg_logical/mappings,
pg_tblspc, pg_commit_ts, pg_dynshmem, the pg_multixact pair], the stale
postmaster.pid removed, `pg_ctl start` → the WAL replay clean — the
databases, the roles AND the demo substrate intact), then Redis
reinstalled rootless per §5, the venv + node_modules + chromium-1208
rebuilt, the stack up, the substrate reset. The P57 headlines: the mypy
ratchet (the register's standing precondition — the shrink-only pin at
860 [P59: 859] over the production scope, `make lint-mypy` + the CI
step) and the
compactor's cross-universe dashboard-cache sweep (the invalidation now
lands in BOTH dev Redis dbs — the settings default db 1 and the
runserver convention db 0 — so the post-compaction mirror holds). The
prior revision (2026-11-30, session 128 / P56) was re-verified on a RECOVERED sandbox
again (the recycle kept everything; the stack answered before any
rebuild), then the P56 headline landed — the cold-reload silence (the
registered INFO-45-1, closed eleven sprints after its registration):
the web client now PRE-REFRESHES on a cold reload when the session_hint
cookie says a session exists but the in-memory access token is gone
(the token is never persisted — the zero-JWT-exposure mandate), so the
boot's first authenticated call carries a fresh token instead of eating
a 401 (measured: 2 noisy 401s per dev boot → 0; 38 requests → 35). The
first production frontend change since P44 — exactly one file
(apps/web/src/lib/api-client.ts); the frontend suite 783/783 (93 files
— the count moved for the first time since P49) and the live e2e 49/49
(the new "the cold reload is silent" test). The prior revision
(2026-11-30, session 124 / P55) was re-verified on a RECOVERED sandbox
again (the recycle kept everything; the stack answered before any
rebuild) and then — the P55 headline — the substrate-reset entry point
landed: the repo's FIRST root `Makefile` (`make substrate-reset` /
`make substrate-reset-full`) + `scripts/reset_substrate.py` compose the
trilogy (the GC → the compactor → the VERIFICATION — the canonical 12
with exact numbers, 0 payments, raw 1635.00 / netted 1417.00, the probe
set at 0; exit 1 on any mismatch; `--full` prepends the idempotent
§9 bootstrap, a no-op reuse on a healthy book). The standing gate
`scripts/p55-probe-substrate-reset.js` pins the cycle. The full gate
matrix re-executed on the reset substrate (the e2e run ALONE — the
serial-order lesson): 1199P/0F/5S (unchanged — zero production source
files in the diff), 779/779 (92 files), e2e 48/48, rls 13/13,
mobile-nav 17/17 + the `translate` probe PASS, ruff 148/73, prod-CSP
5/5, and the P46-P54 probes all re-PASS. The prior revision
(2026-11-30, session 120 / P54) was re-verified on a RECOVERED sandbox
again (the recycle kept everything; the stack answered before any
rebuild) and then — the P54 headline — the probe-org GC landed: the
p50/p51/p52 standing-gate probes mint per-run scratch users+orgs
(self-signed @ledgersg.example.sg), measured on the base tree at 33
users / 33 orgs / 1234 documents / 300 journal entries (67% of the
DB's users); `scripts/gc_probe_orgs.py` collects them (the
signature-based, transaction-wrapped, idempotent reset, speaking the
DB's own guards: the PROTECT web [memberships → roles → orgs → users],
chk_reversal_consistency [the two-phase JE delete], and the
line-immutability trigger [bypassed surgically inside the atomic
block, re-armed before commit]). The standing gate
`scripts/p54-probe-probe-org-gc.js` pins the mint → prove → collect
cycle. The full gate matrix re-executed on the GC'd DB: 1199P/0F/5S
(unchanged — zero production source files in the diff), 779/779 (92
files), e2e 48/48, rls 13/13, mobile-nav 17/17 + the `translate` probe
PASS, ruff 148/73, prod-CSP 5/5, and the P46-P53 probes all re-PASS.
The prior revision (2026-11-30, session 116 / P53) was re-verified on a RECOVERED sandbox
again (the recycle kept everything — the PG data directory AND its
processes, Redis, the venv, node_modules; the stack answered before any
rebuild) and then — the P53 headline — the substrate-compaction contract
landed: the demo book's canonical story is a NAMED, RESTORABLE state
(12 documents — the §9 bootstrap's INV-00001 + CN-00001 + the aged
seed's INV-00002..00011; 1417.00 netted outstanding; 0 payments), and
`scripts/compact_demo_substrate.py` restores it (the signature-based,
FK-safe, idempotent reset — every e2e journey's document carries an
e2e-prefixed line description, the canonical rows carry the bootstrap's
"Demo substrate" descriptions; the ledger's line-immutability trigger
is surgically bypassed ONLY inside the tool's atomic block and re-armed
before commit; the org's dashboard cache is invalidated post-delete).
The standing gate `scripts/p53-probe-substrate-compaction.js` pins the
canonical contract + the idempotence + the marker journeys'
self-healing on the compacted substrate (the REAL credit-notes +
quotes specs re-run green), and the full live gate ran 48/48 on the
compacted substrate (the fresh-substrate first-run proof). The full
gate matrix re-executed: 1199P/0F/5S (unchanged — zero production
source files in the diff), 779/779 (92 files), rls 13/13, mobile-nav
17/17 + the `translate` probe PASS, ruff 148/73, prod-CSP 5/5, and the
P46-P52 probes all re-PASS. The prior revision (2026-11-30, session 112 / P52) was re-verified on a RECOVERED sandbox
(the recycle kept EVERYTHING — the PG data directory AND its running
processes, Redis, the venv, node_modules; the stack on :8000/:8001/
:3000 answered before any rebuild, the substrate verified — the
strongest form of the §3 recovery proof is the one that never has to
run) and then — the P52 headline — the full-set contract landed: every
contract-bearing pick now sees the COMPLETE state, never a bounded
subset (execution-proven by the new standing gate
`scripts/p52-probe-full-set-contract.js`: the p11 e2e helper's
credit-note query and THIS script's own two pick queries dropped their
P51/P50-era `limit=200`/`limit=100` bounds — a bounded fetch is a guard
over a SUBSET of the state, and beyond the bound the credited maps
missed the oldest rows, the picks overrated the headroom, and the
cumulative-cap 400 returned through the limit; executed: a 210-CN org
and a 101-CN border case both broken on the base tree, both green on
the unbounded queries — the additive full-set mode, no `limit` param,
the COMPLETE filtered set). The full gate matrix re-executed on the
remediated tree: backend 1199P/0F/5S (unchanged — zero production
source files in the diff), vitest 779/779 (92 files), live e2e 48/48,
rls_smoke 13/13, mobile-nav 17/17 + the `translate` probe PASS, ruff
148/73 exact, prod-CSP 5/5, and the P46/P47/P48/P50/P51 probes all
re-PASS. The prior revision (2026-11-30, session 108 / P51) was re-verified on a FULLY-RESET sandbox
(the recycle lost everything — PG, Redis, the venvs, the clone; the
complete fresh-install path from §1 was walked live from zero: the
rootless PG 17 install via `docs/setup_pg_z.sh`, the LedgerSG role +
both databases + the v1.2.2 schema loaded into BOTH (30 domain tables +
47 numeric(19,4) money columns, exact), Redis 8 rootless, the venv +
node_modules + Playwright chromium 1208, the daemonised stack (:8000,
:8001 as `ledgersg_app`, :3000), the §9 bootstrap run clean end to end,
the substrate asserted) and then — the P51 headline — the e2e suite was
run TWICE CONSECUTIVELY on the same substrate, 48/48 both runs: the
run-stability proof. The P51 sprint completed the e2e-helper contracts
(the p11 `ensureDemoActivity` helper now speaks the contracts the
P49/P50 sprints taught the bootstrap script, execution-proven by the
new standing gate `scripts/p51-probe-e2e-helper-contracts.js`: the
invoice pick subtracts each candidate's non-VOID credited total — DRAFT
credit notes count against the P14/H-4 cumulative cap — and the F5
return-creation id rides the P21/BE-M6 LIST envelope's `results[0]`
where the pre-P51 helper read `data[0]` and THREW on any fresh-database
run); the sprint's own two-run methodology ALSO caught a latent
run-stability defect no single-run gate can see: the banking settle
test's first-outstanding-row picker settled the quotes journey's
SGT-dated converted marker invoice on the second run (the convert flow
stamps `timezone.localdate()` — one day ahead of the UTC-stamped helper
invoice in the 16:00-24:00 UTC window, so it sorts first by
`-issue_date`) and broke the quotes journey's P44 block in the same
run; fixed by pinning the banking row to its own helper invoice + the
quotes marker-substrate no-outstanding self-healing. The full gate
matrix re-executed on the remediated tree: backend 1199P/0F/5S
(unchanged — zero production source files in the diff), vitest
779/779 (92 files), live e2e 48/48 × 2 consecutive, rls_smoke 13/13,
mobile-nav 17/17 + the `translate` probe PASS, ruff 148/73 exact,
prod-CSP 5/5, and the P46/P47/P48/P50 probes all re-PASS. The prior
revision (2026-11-30, session 104 / P50) was re-verified on a RECOVERED sandbox
(the PG data directory SURVIVED the recycle — the §3 recycled-host
recovery block below was walked live: the stale postmaster.pid removed,
WAL recovery ran, the roles + both databases + the v1.2.2 schema
intact; Redis + the venv + node_modules re-provisioned) and then
re-walked the COLD-START path end to end a SECOND time (the dev
database wiped → the schema reloaded → the FIXED bootstrap, every
step's echo a proven state → the substrate asserted → `npm run
test:e2e:full` **48/48 first-run**). That re-walk shipped the P50
headline — the substrate-contract completion: the bootstrap's guards
now speak the substrate contract on EVERY re-run state, not just the
fresh host. The step-4b guard counts **APPROVED** credit notes (never
"any row" — pre-P50 a VOID-only-CN org re-ran the script to a GREEN
"reused" echo while zero APPROVED credit notes existed), the step-4a
pick is **cap-aware** (`total_incl − Σ non-VOID credit-note totals ≥
218.00` — the P14/H-4 cumulative cap; pre-P50 the newest-invoice pick
could die on the cap while an older invoice carried the headroom), and
the CN's contact derives from the picked invoice's own row (the
same-contact rule). The loud-failure completion caught two latent
defects the old masks had hidden for good — the contact-profile
PATCH's Peppol ID was never valid (the §9 step-3 truthful profile
never landed on any fresh host; now `0195:<UEN>`), and the F5
return-creation id extraction read the wrong envelope (the §9 step-5
compute never ran; the return stayed DRAFT forever; now
`results[0].id` + a COMPUTED assertion). The recovery paths are
PROVABLE: `node scripts/p50-probe-substrate-contract.js` builds three
scratch-org recovery states and runs the real bootstrap against each —
3/3 green on the remediated script (all 3 broken on the base tree).
The full gate matrix re-executed on the remediated tree: backend
**1199P/0F/5S (unchanged — zero production source files in the
diff)**, vitest **779/779 (92 files)**, live e2e **48/48 first-run on
the re-bootstrapped substrate**, rls_smoke 13/13, mobile-nav 17/17 +
the `translate` probe PASS, ruff 148/73 exact, prod-CSP 5/5, and the
P46/P47/P48 probes all re-PASS (the P47 probe with its timezone-window
fix — a probe comparing server surfaces must compute time the way the
server does). The prior revision
(2026-11-29, session 101 / P49) was re-verified on a FULLY REBUILT
sandbox (the recycle lost EVERYTHING — the PG data directory included,
so this session walked the complete fresh-install path from §1: the
rootless PG 17 install, the schema load into both databases, Redis
8.0.2, the venv + node_modules + Playwright 1208, the daemonised
stack) and then — the P49 headline — re-walked the COLD-START path a
second time end to end (the dev database wiped → the v1.2.2 schema
reloaded → the demo-substrate bootstrap → the substrate asserted →
`npm run test:e2e:full` **48/48 first-run**). That cold start exposed
and closed a substrate-contract break the accumulated databases had
masked for 25+ sessions: the bootstrap script's documents queries
spoke `?document_type=` — a filter param the documents API does not
read (the view reads `type`; see the API guide) — so the CN-count
guard counted ALL documents, the CN-creation block was skipped
entirely (its success echo masking the skip), and a fresh host's demo
substrate shipped WITHOUT its APPROVED credit note (the p11 e2e trio
failed 45/48 on every cold start). Fixed this sprint: the 4 script
sites speak `?type=`, the CN creation/approve FAIL LOUD (a rejection
prints the body and exits 1), the p11 e2e helper derives the CN's
contact from its original invoice (the same-contact rule), and §11
below gains the one-line substrate assertion every fresh host should
run. The full gate matrix re-executed on the remediated tree: backend
**1199P/0F/5S (unchanged — zero production source files in the
diff)**, vitest **779/779 (92 files)**, live e2e **48/48 first-run on
the re-bootstrapped substrate**, rls_smoke 13/13, mobile-nav 17/17 +
the `translate` probe PASS, ruff 148/73 exact, prod-CSP 5/5, and the
P46/P47/P48 probes all re-PASS. The prior revision
(2026-11-29, session 98 / P48) was re-verified on a REBUILT sandbox (the
recycle lost the processes; the DATA survived): PG 17 recovered through the
documented recycled-host recovery block below (the `pg_notify` housekeeping
directories recreated, the stale postmaster.pid removed, WAL recovery ran,
NO data loss — the roles, both databases, the v1.2.2 schema [38 dev tables /
47 money columns], and the demo substrate intact), Redis 8.0.2 reinstalled
rootless, the venv + node_modules + Playwright 1208 re-provisioned per
§6/§9, and the full gate matrix re-executed on the remediated tree: backend
**1199P/0F/5S (+12 the P48 posting-basis gates — the creation-recognition
double-post, the FX basis, the unallocate recognition)**, vitest **779/779
(92 files)**, live e2e **48/48**, rls_smoke 13/13, mobile-nav 17/17 + the
`translate` probe PASS, ruff 148/73 exact, prod-CSP 5/5, and the P48 live
contract verified through the real API (`scripts/p48-probe-posting-basis.js`
PASS — a partial-allocation-at-creation payment posts its allocated slice's
AR leg exactly once: AR −20.00, bank +50.00, 2510 −30.00, the void restores
every account). The prior revision
(2026-11-29, session 93 / P46) was re-verified on a REBUILT sandbox (the
recycle lost the processes; the DATA survived): PG 17 recovered through the
documented recycled-host recovery block below (the `pg_notify` housekeeping
directories recreated, WAL recovery ran, NO data loss — the roles, both
databases, and the v1.2.2 schema intact: 30 domain tables + 47 numeric(19,4)
columns in `test_ledgersg_dev`), Redis 8.0.2 reinstalled rootless, the venv
+ node_modules + Playwright 1208 re-provisioned per §6/§9, and the full
gate matrix re-executed on the remediated tree: backend **1171P/0F/5S
(unchanged — zero backend files in the P46 diff)**, vitest **779/779
(92 files)**, live e2e **48/48**, rls_smoke 13/13, mobile-nav 17/17 + the
`translate` probe PASS, ruff 148/73 exact, prod-CSP 5/5, and the P46 live
contracts verified through the real browser (the copy-lines button
pre-fills the editor from a real APPROVED invoice with the total exact and
the equality boundary holding; the marker-reuse probe proving two
consecutive journey runs mint no duplicate markers). The prior revision
(2026-11-29, session 91 / P45) was re-verified on a sandbox whose full
stack SURVIVED the session recycle (PG 17 with the RLS connections,
Redis, both backend instances, the web dev server, the venvs — the
deepest continuity yet; the §1–§9 path stands as re-walked live by the
session-89 revision below, with the P45 gate matrix re-executed on the
remediated tree: backend 1187P/0F/5S (+16 the P47 netting + deposit-posting gates; carries the P45 +5), vitest
771/771 (91 files), live e2e 47/47, rls_smoke 13/13, mobile-nav 17/17 +
the `translate` probe PASS, ruff 148/73 exact, prod-CSP 5/5, and the
P45 live contract verified through the real browser — a credit note
created through the new form against a real APPROVED invoice with the
money truth exact through the API). The prior revision
(2026-11-29, session 89 / P44) was re-verified on a FULLY-RESET sandbox
(no PG, no Redis, no venvs — nothing survived): the §1–§9 fresh-host path
walked live from zero (rootless PG 17 installed via `docs/setup_pg_z.sh`,
the LedgerSG role + both databases + the v1.2.2 schema created per §3/§4
— 30 domain tables + 47 numeric(19,4) columns in BOTH databases, exact;
Redis 8.0.2 rootless per §5; the venv + node_modules + Playwright 1208
builds provisioned per §6/§9; the demo substrate bootstrapped via the
§9 one-command script), then the full gate matrix on the remediated
tree reproduced exactly: backend 1166P/0F/5S (unchanged — an FE-only
sprint), vitest 761/761 (90 files, +8 the P44 gates), tsc 0, eslint
0E/0W, live e2e 46/46 (the quotes journey gains the P44 URL-prefill
guard block), rls_smoke 13/13 as `ledgersg_app` (the :8001 instance per
§12.3), mobile-nav 17/17 + the `translate` probe PASS (the fifty-sixth +
fifty-seventh settlements), `make lint-mechanical` exit 0, ruff 148/73
exact, npm audit 0, build:server green + the prod-CSP smoke 5/5, the
coverage ratchet green, and the P44 live contract re-verified through
the browser (the crafted banking deep link `/banking/?receive=1&contact=…
&document={quoteId}&amount=…` records the payment while the quote stays
APPROVED with amount_paid 0.0000 and the newest payment carries NO
allocations — the pre-fix probe on the same URL flipped the quote PAID;
the invoice detail's Record Payment CTA still prefills the visible
allocation input — the §9 deep-link UX unchanged). The prior revision
(2026-11-29, session 87 / P43) was re-verified on a RECYCLED sandbox
whose processes died but whose data survived — the §3 recovery path
walked live AGAIN (the stale `postmaster.pid` removed, the missing
empty housekeeping subdirectories recreated, WAL recovery completed — no
re-initdb, no data loss, the roles/databases/v1.2.2 schema intact at 38
domain + 7 public dev tables), fresh Redis per §5 (rebound to both
loopbacks), the venv + node_modules re-provisioned (the recycled
`~/.cache/ms-playwright` again carried only the 1200 builds — `npx
playwright install chromium` re-provisioned the pinned 1.58.2's 1208
builds), then the full gate matrix on the remediated tree reproduced
exactly: backend 1166P/0F/5S (unchanged — an FE-only sprint), vitest
753/753 (89 files, +14 the P43 gates), tsc 0, eslint 0E/0W, live e2e
46/46 (the converted-link journey gains the wrong-route block),
rls_smoke 13/13 as `ledgersg_app` (the :8001 instance per §12.3),
mobile-nav 17/17 + the `translate` probe PASS (the fifty-fourth +
fifty-fifth settlements), `make lint-mechanical` exit 0, ruff 148/73
exact, npm audit 0, build:server green + the prod-CSP smoke 5/5, and
the P43 live contracts re-verified through the browser (the quote
under `/invoices/{id}` renders QUOTATION framing with the Send button
DISABLED, InvoiceNow/Record Payment absent, "Quote To" + the converted
badge rendering; the invoice under `/quotes/{id}` renders INVOICE
framing with no Convert — the wrong route self-corrects to the
document's own truth).
The prior revision (2026-11-29, session 85 / P42) was re-verified on a
RECYCLED sandbox
whose processes died but whose data survived — the §3 recovery path
walked live AGAIN (the stale `postmaster.pid` removed, the missing
empty housekeeping subdirectories recreated, WAL recovery completed — no
re-initdb, no data loss, the roles/databases/v1.2.2 schema intact at 38
domain + 7 public dev tables), fresh Redis per §5 (rebound to both
loopbacks), the venv + node_modules re-provisioned (note: on a recycled
`~/.cache/ms-playwright`, re-run `npx playwright install chromium` — the
pinned 1.58.2 needs its matching build), then the full gate matrix on
the remediated tree reproduced exactly: backend 1166P/0F/5S (unchanged —
an FE-only sprint), vitest 739/739 (88 files, +13 the P42 gates), tsc 0,
eslint 0E/0W, live e2e 46/46 (the converted-link journey gains the
Send-disabled assertion), rls_smoke 13/13 as `ledgersg_app` (the :8001
instance per §12.3), mobile-nav 17/17 + the `translate` probe PASS (the
fifty-second + fifty-third settlements), `make lint-mechanical` exit 0,
ruff 148/73 exact, npm audit 0, build:server green + the prod-CSP smoke
5/5, and the P42 live contracts re-verified through the browser (the
APPROVED quote's Send button renders DISABLED; the APPROVED invoice +
credit note KEEP theirs enabled; the toast renders the response's
type-true "queued for sending" copy).
The prior revision (2026-11-29, session 76 / P39) was re-verified on a
RECYCLED sandbox
whose processes died but whose data survived — the §3 recovery path
walked live (a rootless PG whose unclean shutdown had lost the EMPTY
housekeeping subdirectories [pg_notify, pg_stat, pg_replslot, …]:
recreate the missing empty dirs + WAL recovery runs + no re-initdb, no
data loss, the roles/databases/schema intact at 37 dev tables) + fresh
Redis per §5 (rebound to both loopbacks) + the venv + node_modules
re-provisioned, then the full gate matrix reproduced exactly. The
prior revision (2026-11-28, session 74 / P38) was verified **PROVISIONED FROM SCRATCH
through this guide's own steps §1–§9** (the sandbox recycle had wiped the
environment completely: fresh rootless PG 17 via §3's script, the ledgersg
role + both databases + the v1.2.2 schema load, fresh Redis 8 per §5, the
venv per §6, the §7 suite green **1146P/0F/5S (+12 the P38 gates: the
credit-note InvoiceNow gates + the Celery web-process wiring — the
canonical `config/__init__.py` app import the guide's own §10 worker
command depends on)**, the §9 web tree + `npm install` + the substrate
bootstrap script run — every step walked and re-verified on a fresh
host), then the live gates on the provisioned stack: e2e 46/46 ·
rls_smoke 13/13 as `ledgersg_app` (the :8001 instance per §12.3) ·
mobile-nav 17/17 + the translate probe PASS (the forty-eighth settlement)
· `make lint-mechanical` green (the closed ruff classes at 0 across the
whole tree) · `make lint-scripts` green (P59: the closed classes over the repo's
scripts/ tree; P61: the set grows to E501+S110+SIM105+F541 — the
scripts register is 0 AND gated; the wrap scripts carry file-level
`# ruff: noqa: E501`, their long lines ARE the wrap-pair data) ·
ruff E501 0 across the whole tree (P59 production 37 + P60 tests 76 +
P61 scripts 27) · the no-backend e2e subset 15
passed / 38 skipped (P59: the mobile-nav contract now gates every push)
· build:server + the prod-CSP smoke 5/5 · the credit-note
InvoiceNow contract live-verified (the real demo credit note queues
200/QUEUED with a pollable transmission log). The prior revision
(session 72 / P37) re-verified the guide against the then-current
codebase on the standing environment. The prior
revision (session 66 / P34 — the re-verification, unchanged in
substance
(2026-11-28, session 64 / P33) **provisioned from scratch through this
guide's own steps §1–§9** (the sandbox recycle had wiped the
environment: fresh rootless PG 17 via §3's script, the ledgersg role +
both databases + the schema load, fresh Redis 8 per §5, the venv per
§6, the §7 suite green 1047P/0F/5S (+11 the currency-truth gates), the
§9 web tree + the bootstrap script run — every step walked and
re-verified; rootless PG 17 + Redis per §3/§5 — the
cluster RECOVERED this session after the sandbox recycle damaged the
data directory's empty structural subdirectories; the databases, all
schemas and the three roles survived intact, backend
1036P/0F/5S (+2 — the P32 conftest fixture-resolution gates), the
closed ruff classes at 0 across the WHOLE tree (the P30 production
closure + the P31 B904/tests-tree extension + the P32 dead-code/shadow/
suppress set — `make lint-mechanical` / the CI step),
vitest 726/726
(85 files, on vitest 4.1.12 — the P23 advisory closure; the P28
dependency closure: npm audit 0 across dev+prod), typecheck 0 errors,
whole-tree eslint 0 errors / 0 warnings, build:server green, the
production-CSP smoke 5/5, live e2e 46P/0F/0S (46 specs), the runtime-role
smoke 13/13 as `ledgersg_app`, the mobile-nav probe 17/17 — the
thirty-third consecutive settlement, P32 (the dedicated `translate`
probe re-PASS: 7 mid-flight samples); the session-62 headline: the
dead-code & shadow-fragility closure + the tests-tree residual (the
F811 fixture class closed architecturally via the integration conftest
placement — see `docs/REMEDIATION_2026-11-28_P32_REPORT.md`) +
the tests-tree mechanical extension (221 findings closed) + the unified
closed-class ratchet; the session-57 headline: the ruff
mechanical closure (650 production findings closed — the mechanical
classes pinned at 0 by `make lint-mechanical` + the CI step; `ruff
check --fix` now SAFE) + the fourth-surface walk completion (the
reconcile/unreconcile responses JOIN bank_account — byte-identical
payloads — see `docs/REMEDIATION_2026-11-28_P30_REPORT.md`); the
session-55
headline: the SQL-level push-down (the four service-driven lists —
contacts, documents, payments, bank transactions — now fetch only the
requested page via SQL LIMIT/OFFSET and count via SQL COUNT(*), the
envelope byte-identical — see `docs/REMEDIATION_2026-11-28_P28_REPORT.md`); the
session-52 headline: the pagination state-machine truth (the debounce
race + the org-switch and filter-change offset resets on every list
surface — see `docs/REMEDIATION_2026-11-28_P27_REPORT.md`); the
session-50 headline: the frontend pagination wiring (every list surface
— invoices, contacts, payments, bank-transactions, quotes — pages
server-side at size 20 through the shared control) + the Peppol
transmission-log pagination contract (the last unbounded backend
list — see `docs/REMEDIATION_2026-11-28_P26_REPORT.md`) —
carrying the P17 concurrency truth forward (double-reversal / double-void /
double-reconcile refused under row locks; the 400-contract sweep; the Celery
tenant context; the `/admin/` gate; the `STORAGES` manifest migration) and
adding the P18 batch: the statutory-record locks on generate/review F5, the
unallocate/unreconcile/convert/credit-cap row locks, the header/archived
account posting gate, the remaining three Peppol task bodies under the RLS
tenant context, the on-commit dispatch coverage, the §15c completion
(admin opt-in tables) — on schema **v1.2.2** (v1.2.1 + django_session +
django_admin_log for the ENABLE_ADMIN opt-in; the API itself never touches
them).

Verified truths this guide is built on: the schema file
`apps/backend/database_schema.sql` (v1.2.2) CREATEs ROLEs inside DO blocks
so the loader must connect as a SUPERUSER; the backend suite requires
`--reuse-db --no-migrations` against a pre-initialised `test_ledgersg_dev`;
Redis on `:6379` is a hard prerequisite even for dev (the tenant middleware
membership cache); the web app reads exactly `NEXT_PUBLIC_API_URL` and
`NEXT_OUTPUT_MODE` (P2/B-4 audit; `BACKEND_URL` is reserved — P7/F-13);
money is `NUMERIC(19,4)` (§16 of the schema carries the in-place widening
migration for databases created on ≤ v1.0.2).

> **P346 re-walk (2027-01-02, session 697):** the fresh-host path was executed end to end on a recycled sandbox with no PostgreSQL, Redis or venv present. (1) `PG_BASE=/tmp/pg17 bash docs/setup_pg_z.sh` → rootless PostgreSQL 17.12 on 127.0.0.1:5432 with `pg_trgm` present (the bundled `pgserver` wheel is NOT sufficient — it lacks the contrib extension the schema requires at line 120). (2) The §3 recipe as `postgres`: `CREATE ROLE ledgersg LOGIN PASSWORD 'ledgersg_secret_to_change' SUPERUSER;`, `CREATE DATABASE ledgersg_dev OWNER ledgersg;`, `CREATE DATABASE test_ledgersg_dev OWNER ledgersg;`, then `psql -h 127.0.0.1 -U ledgersg -d <db> -v ON_ERROR_STOP=1 -f database_schema.sql` for both databases — rc 0, 0 errors, census 48/158 on each. (3) **The app role's LOGIN arm is required:** `ALTER ROLE ledgersg_app LOGIN PASSWORD 'CHANGE_ME_IN_PRODUCTION';` — the schema provisions the role NOLOGIN, and without the LOGIN arm 19 real-PostgreSQL drill rows fail with `role "ledgersg_app" is not permitted to log in` (observed: 20 failed / 4434 passed on the first run). (4) `bash docs/setup_leg_redis.sh`, `docs/setup_leg_venv.sh` and `docs/setup_leg_web.sh` in parallel (Redis 7.2.5 built from source at /home/z/redis/root/usr/bin/redis-server; the venv with `pip install -e ".[dev]"`; `npm install`). (5) `cp .env.example .env` with `DB_HOST=127.0.0.1`. (6) The suite with the gate knobs exported: `SECRET_KEY`, `DB_NAME=test_ledgersg_dev DB_USER=ledgersg DB_PASSWORD=ledgersg_secret_to_change DB_HOST=127.0.0.1 DJANGO_SETTINGS_MODULE=config.settings.testing PG_BIN=<prefix>/root/usr/lib/postgresql/17/bin/psql PGPASSWORD=ledgersg_secret_to_change REDIS_URL=redis://localhost:6379/1 TEST_REDIS_URL=redis://localhost:6379/1` → `pytest -q -p no:cacheprovider`. The final figures live in docs/session_697.md. The z-sandbox Docker families were NOT changed this wave (no Docker daemon in the authoring sandbox).