# LedgerSG — Comprehensive Developer Briefing

> **Single Source of Truth** for coding agents and human developers
> **Version**: 2.231.0
> **Last Updated**: 2026-12-30
> **Status**: P208 delivered 🟢 — CURRENT STATUS: see `CHANGELOG.md`'s top
> entry + `scripts/status_manifest.json` (the N-3 head-drift doctrine:
> those are the ONLY current-status surfaces; the counts in the
> historical notes below are wave-era records, superseded — at P201:
> pytest 3504 · vitest 1287 (155 files) · tsc 0 · eslint 0 · ruff ×2 0 ·
> mypy 0/0 + ≤4314 (tests) · rls_smoke 17/17 · e2e 92 · mobile-nav
> 17/17 at that wave — 19/19 on the current tree (the Playwright
> `mobile-nav` project) · badge 4877 · schema v1.2.58 · census 42/141). Historical —
> the P144 headline — THE READ-ONLY-
> TRANSACTION DOCTRINE for safe-method requests [audit 1's F-05 deeper
> half — the register's head, the PDF route's named closure; CODE-ONLY,
> NO schema change — v1.2.35 holds, the census UNCHANGED at 39/129/34;
> backend 2515 → **2522** (+7 the doctrine suite
> `tests/security/test_read_only_transaction_doctrine_p144.py`), web
> 1005 + e2e 85 UNCHANGED: every safe-method HTTP request (GET / HEAD /
> OPTIONS) now runs inside a SET TRANSACTION READ ONLY transaction at
> the middleware's C-03 request-spanning seam — the FIRST statement
> inside each of the middleware's FOUR transaction sites (the
> unauthenticated org-scoped branch, the authenticated non-org-scoped
> branch, the no-org-id branch, the main org-scoped branch) marks the
> transaction read-only for safe methods: a GET can never write, never
> take a row lock, and is bounded by the P134 role timeouts
> (statement_timeout 30s + idle_in_transaction_session_timeout 60s);
> write methods (POST / PUT / PATCH / DELETE) keep the read-write shape
> unchanged; the PDF route — the audit's named surface, a GET — is the
> doctrine's exhibit A: reads + the WeasyPrint render inside a provably
> read-only, time-bounded transaction; the doctrine's suite: the GET/POST
> read-only pair (the transaction's own `current_setting` probe from
> inside the middleware's get_response), the GET-shaped write's typed
> **25006 read_only_sql_transaction** DB refusal (the live-probe class),
> the POST write-completes pin, the two auxiliary branches, and the
> static four-call-site source gate; the live PG-17 probes pinned the
> mechanics: SET TRANSACTION READ ONLY honors first-statement placement,
> SET LOCAL still lands inside a read-only transaction (the RLS GUC pair
> keeps working), and inside a SAVEPOINT the read-only attribute scopes
> to the subtransaction (the pytest shape — the doctrine reproduces
> faithfully under test); the write-shape census: no GET view in the tree
> writes — the full 2522-test suite is the systematic backstop, and ZERO
> existing tests moved]). Prior — the P143 headline — THE TWO REGISTERED
> E2E JOURNEYS [posture-only — NO schema change, v1.2.35 holds, the
> census UNCHANGED at 39/129/34; backend 2515 + web 1005 UNCHANGED
> (the posture-only proof — zero production-code changes), e2e 83 →
> **85** (15 always + 70 backend-gated): THE PASSKEY PASSWORDLESS E2E
> JOURNEY — the register's head, the virtual-authenticator shape:
> the CDP virtual authenticator carries the whole ceremony through the
> real UI — the password login, the settings passkey add, the logout,
> then the email-ONLY "Use a passkey instead" alternate submit (the
> password field NEVER touched) → the email-only begin → the
> assertion → the finish's JWT pair → the honored-redirect landing →
> the P139 teardown doctrine's restore + THE FORCED-RESET E2E
> JOURNEY — the P141-registered dedicated-pair + corpus-minted shape
> at last executed: the e2e-full-runner's forced-reset legs (the
> dedicated pair, the one-line corpus mint, the corpus-equipped
> backend restart, the fail-soft contract, the teardown's
> plain-backend restore) + the journey (the corpus-hit FIRST login
> completes → the SECOND login's typed refusal with the escalation
> copy → the forgot-password cure → the new-password login → the old
> password refused — the P141 semantics proven end-to-end through the
> REAL corpus screen); the runner's restart truncates /tmp/backend.log
> before the fresh daemon (the §7a OOM doctrine rides the runner
> itself)]. Prior — the P142 headline — THE PASSKEY
PASSWORDLESS LOGIN [the register's head: the email-identified,
password-free ceremony riding the schema rung v1.2.35 CONSTRAINT-ONLY
(core.webauthn_challenge.kind's CHECK admits 'passwordless' — the
domain census UNCHANGED at 39/129/34): the no-enumeration
synthesized options + the login_user gate family at the begin + the
finish's login mint + the breach-screen rider] + THE WEBAUTHN
LOGIN-PATH GATE REPAIR [this session's own live find: begin_login
bypassed the P101 lockout and the P141 escalation through the direct
passkey two-factor path — proven live on the dev stack; the gates now
ride begin_login + screen_login fires at the finish's login mint] +
THE ORCHESTRATOR COLOUR-CONSTANT BYTE PIN [the display-mangling
trap's structural closure: the "P128 regression" was itself a display
artifact — the constants were always styled, verified transport-safe
against the P128 parent; the p110 gate's new byte pin asserts the
true on-disk bytes]. P141 was THE BREACH-ALERT
FORCED-RESET ESCALATION + THE DOCKER CENSUS-COHERENCE REPAIR
[the P140 plan's §4 register row 1 — the P138 breach-corpus screening's
escalation half, riding the schema rung **v1.2.34** column-only
(`core.app_user.password_reset_required_at` — the domain census
UNCHANGED at **39/129/34**): the alert trio (the security-alert email +
the `BREACH_ALERT` audit row + the `breach_alerted_at` once-stamp) now
ALSO stamps the forced-reset demand — a corpus-hit user's password is
presumed compromised (NIST 800-63B §5.1.1.2) and the login gate
refuses the flagged user with the typed `password_reset_required`
(AFTER the password verdict — never an oracle, the lockout counter
untouched; BEFORE the second-factor gates — the password itself is the
suspect credential; BEFORE the calm breach screen — a fresh-hit user's
FIRST login completes, the NEXT login is refused) until a password
change clears it: `confirm_password_reset` (the mailbox-proven path) or
`change_password` (the old-password-proven settings path); the
operator unlock never clears it (the orthogonality pin) + THE WEB
HALF: the login page's `password_reset_required` branch renders the
escalation copy routing to the forgot-password link, never masked as
the generic wrong-password + THE DOCKER LEG (this session's own live
find): the contained stack's fail-closed census cluster sat TWO RUNGS
STALE (`02-test-db.sh`'s `EXPECTED` pair + `check_docker_health.py`'s
constants + the p98/p104/p106 pins at 37/123 while the p110 gate's own
live ON_ERROR_STOP load moved to 39/129 at P139 — a fresh container
first-boot of the current schema would ABORT in `verify_or_die` and
crash-loop on a CORRECTLY-loaded database); repaired to 39/129 + the
NEW cross-cluster coherence gate (`test_docker_backend_stack_p141.py`)
closes the two-clusters drift class structurally; +23 backend tests →
**2486**, +3 web tests → **1000**, e2e unchanged at **83**]. Prior —
the P140 headline — THE MFA POSTURE
COMPLETION [the P139 plan's register rows 1 + 2, posture-only — NO
schema change, **v1.2.33 holds**: **THE MFA E2E JOURNEY** — the
register's row 1, the TOTP second-factor walk through the real UI
(`e2e/mfa.spec.ts`, backend-gated: enroll → the recovery-code reveal →
THE RECOVERY-CODE FALLBACK LOGIN → the anti-replay-safe totp login →
the password re-auth'd disable teardown — the passkey spec's TOTP
sibling, the FIRST factor never had one) riding `e2e/totp.ts` (the
RFC-6238 arithmetic on Node's own crypto — no new dependency — its
vitest suite pinned to pyotp's own arithmetic, the backend verifier's
own library) + **THE P136 MFA-TRIO RATELIMIT RETROFIT** — the
register's row 2, posture parity: the four settings knobs
(`MFA_ENROLL_RATELIMIT_IP/USER` + `MFA_CONFIRM_RATELIMIT_USER` +
`MFA_DEACTIVATE_RATELIMIT_USER`) + the four dotted-path callables +
the three view decorators, the enroll pair **method-scoped to POST**
(so the shared GET+POST view's status read stays unlimited — every
authenticated GET in the tree is unlimited, the P139 webauthn-list
precedent); the retrofit's REAL gap: the deactivate's password re-auth
calls `authenticate()` directly, **bypassing the P101 account-lockout
gate entirely** — the per-user knob is that surface's own gate (the
doctrine pin drives a wrong-password deactivate through the service
seam and reads the account-lockout state unchanged) + **THE
RECOVERY-CODE LOGIN ENABLEMENT** (the planning walk's own find: the
login `totp_code` input's `maxLength=6` physically blocked the
10-char single-use recovery code — a user who lost the authenticator
could not sign in through the web app even though the backend
supported the fallback — the input now takes both, pinned by its
vitest case); +9 backend tests → **2463**, +10 web tests → **997**,
e2e 82 → **83**]. Prior — the P139 headline — THE WEBAUTHN/PASSKEY
SURFACE [audit 2's H-02's THIRD leg — the audit fix list's LAST auth
leg, "WebAuthn for approvers/admins", riding the schema rung
**v1.2.33** — two tables + one column + two vocabulary words (the
census 37 → 39 objects / 123 → 129 policies / 32 → 34 covered
tables): `core.webauthn_credential` (the COSE public key — PUBLIC by
design, never sealed; the sign_count monotonic counter — the
clone-detection doctrine; the revoke residue) +
`core.webauthn_challenge` (the Fernet-SEALED server challenge —
single-use, 120s TTL, the registration/login/step_up kinds) +
`core.app_user.mfa_step_up_at` (the user-level step-up stamp,
written by BOTH factor paths) + the `MFA_PASSKEY_ADDED` /
`MFA_PASSKEY_REMOVED` vocabulary words; the `webauthn_service` —
the maintained `webauthn==3.0.1` verifier, never hand-rolled CBOR
— + the seven `/auth/webauthn/` endpoints + the login factor (the
typed **401** `webauthn_required` — AFTER the password verdict,
never an oracle; a confirmed TOTP device WINS the precedence) + the
step-up window via the passkey (the refusal's `details.factor`
drives the prompt's surface) + the **mandatory-privileged-role
enforcement** (the seven control flags — the grant-time gate
`privileged_mfa_required`: the member must ALREADY carry a
confirmed second factor; the invitation bootstrap deliberately
grandfathered); the web half — the Security-keys-&-passkeys card +
the login page's passkey step + the StepUpPrompt webauthn mode; the
e2e posture — the CDP virtual-authenticator journey (register →
logout → the typed refusal → the assertion ceremony → the teardown
restore); +56 backend tests → **2454**, +14 web tests → **987**,
e2e 81 → **82**]. Prior — the P137/P138 headline — THE
PER-OPERATION MFA STEP-UP + THE BREACH-CORPUS SCREENING [audit 2's
H-02's second leg — the P137 register re-executed: the sprint was
planned in session 284 and executed to the e2e gate, but the
sandbox reset before the commit; P138/session 286 re-landed and
executed it whole, riding the schema rung **v1.2.32** — columns +
vocabulary only, the domain census UNCHANGED at 37 objects / 123
policies / 32 covered tables: `core.totp_device.last_step_up_at`
(the 5-minute re-verification window's stamp — the GitHub-sudo
pattern riding the P136 TOTP core) + `core.app_user.breach_alerted_at`
(the breach-alert once-stamp) + the `MFA_STEP_UP` / `BREACH_ALERT`
vocabulary words; the four seam gates (an MFA-enabled actor without
a fresh window is refused the typed **403** `mfa_step_up_required`
at filing / payments / exports / role grants — the refusal IS the
disclosure: the details carry the TTL + the scope; the non-MFA
actor byte-identical, the opt-in zero-regression pin) + the POST
`/auth/mfa/step-up/` endpoint + the breach_screening_service (the
HIBP-shape corpus readers + the calm login screen + the daily sweep
beat task + the NIST-800-63B password validator at both
consumption sites) + the security-alert email + the §P136
app-role grants belt-and-braces; +48 backend tests → 2398, +12 web
tests → 973, e2e 81 unchanged]. Prior — the P136 headline — THE MFA/TOTP CORE
[audit 2's H-02's first leg — the opt-in TOTP enrollment + the login
second factor + the recovery-code set + the E098 secret envelope,
riding the schema rung **v1.2.31** — the first new TABLES since
v1.2.10: `core.totp_device` + `core.totp_recovery_code` in the P133
token-artifact class (the audit triggers + the `secret`/`code_hash`
payload redaction ride the rung); the domain-object census 35 → 37,
policies 117 → 123, covered tables 30 → 32; the lifecycle: the
enrollment (the Fernet-sealed secret under `MFA_ENCRYPTION_KEY` —
the E098 boot gate is the E097 mirror: invalid key /
sealed-rows-no-key / rotation drift — shown ONCE with the
provisioning URI + the QR), the confirm (the 8 single-use recovery
codes — raw shown ONCE, sha256 stored) + the MFA_ENABLED/MFA_DISABLED
audit rows, the login gate AFTER the password verdict (the typed
`mfa_required` 401 — never a password oracle; the device-scoped
5×/15-min lockout; the RFC-6238 anti-replay timestep counter; the
recovery-code fallback), the deactivate password re-auth (a stolen
access token alone cannot strip the factor); the login envelope's
optional `totp_code` + the three `/auth/mfa/` endpoints; the web
half — the login page's second-factor step + the settings MFA card;
+48 backend tests → 2350, +11 web tests → 961, e2e 81 unchanged]).
Prior — the P135 headline — THE
WARNING-ENVELOPE PROPAGATION [audit 2's H-03's envelope legs + M-05's
UI half + audit 1's I-03 — NO schema change (read-time computed
surfaces only, v1.2.30 holds): H-03's envelope legs — the GST detail
serializer's statutory warnings list gains the legacy-fallback hard
warning (every API consumer — detail GET / generate-recompute POST
(the audit's named "recompute-time hard warning") / file POST /
review / pay envelopes — carries the count + the misstatement
consequence + the two remedies; quiet at 0; the FILED record's
disclosure persists on every later read) + the filer-runbook note
(DEPLOYMENT §12.8); M-05's UI half — the OriginMismatchWarning guard
on the web Shell (the P127 dev host-split cookie quirk's
operator-facing guard: the http-guard — production https shapes
never fire; the canonical-host guidance banner; + the DEPLOYMENT §9
canonical-host paragraph + the .env.example note); I-03 — the
tax-invoice issuance-duty disclosure on the invoice detail
serializer's new warnings surface (the >30-day
approved_at-vs-tax-point lag discloses the IRAS 30-day issuance-duty
breach — DISCLOSURE ONLY, never a block; quiet within 30 days + quiet
unissued; the cash-discount half registered forward — no data-model
field exists, not fakeable); +10 backend tests → 2302, +5 web tests →
950 (the origin-mismatch guard), e2e 81 unchanged]). Prior — the
P134 headline — THE
REQUEST-TRANSACTION GUARDRAILS + THE FILED-PERIOD BLOCKING SEMANTICS +
THE AUDIT-EMIT METRICS SEAM [audit 1's F-05 executable half + F-01
option (2) + audit 2's M-02 rider, riding the ONE schema rung v1.2.30 —
role-level guards only, NO DDL on any table, 35/117 UNCHANGED: F-05's
executable half — the app-role DB timeouts rung (ALTER ROLE
ledgersg_app SET statement_timeout = '30s' +
idle_in_transaction_session_timeout = '60s' — the C-03
request-spanning transaction is bounded by something now; the I/O
census re-verified this sprint: SMTP/AP already Celery-deferred) + the
PDF-route time-budget tripwire (a 30s regression ceiling on
generate_pdf — a WeasyPrint dependency regression trips it, an honest
dev render never does); F-01 option (2) — the filed-period BLOCKING
semantics: the unacknowledged crossing allocation answers the TYPED
409 tax_point_filed_period_ack_required whose refusal body IS the
disclosure (the same filed-period payload the P130 warning carries);
the acknowledged retry carries acknowledge_filed_period: true (the
three serializer surfaces + the service gate + the audit row's
acknowledged: true marker — the operator's F7 duty explicit); the
CREATE path's statutory-lock discovery pinned (the period lock
refuses the whole create before the allocation leg — the plan's
bypass-hole premise false at this tree, the tests document the
anatomy); the web confirm-retry on both payment forms
(FiledPeriodConfirm — the refusal's own disclosure renders, the
acknowledged retry carries the flag); M-02's rider — the emit-metrics
seam: the process-local counter registry (common/audit_metrics.py) +
the emit() wiring + the health endpoint's audit_emit block on BOTH
bodies (the observability-outage trap honored: a DB-backed metric
dies with the DB outage it measures); +26 backend tests → 2292, +6 web
tests → 945 (the two payment forms' confirm-retry flows), e2e 81
unchanged]). Prior — the P133 headline — THE AUDIT-COVERAGE
CLOSE (30/34) + THE CI + DEMO-IMAGE HARDENING + THE OVERRIDE SURFACE
RIDER [audit 2's M-01's third ladder rung — THE CLOSE — + audit 1's
F-08 + F-09 + audit 2's M-03's surface rider, riding the ONE schema
rung v1.2.29: M-01's third rung — THE CLOSE — the six transient
security-artifact triggers (core.email_invitation — org-anchored;
core.password_reset_token + core.email_verification_token — the
name-guarded NULL anchor; core.consent_record; core.pdpa_breach_log;
gst.peppol_transmission_log) extend the DB audit coverage 24 → 30
tables, THE LADDER CLOSED at 30/34 with the four documented exclusions
(audit.event_log — the trail itself — + the non-UUID PK static
catalogues core.currency, coa.account_type, coa.account_sub_type)
named as the FINAL design posture; the audit.log_change token_hash
REDACTION extension — the sha256 hex never rides a payload; the §17g
search_path re-pin rides the rung (the P132 live-catch lesson
institutionalized); the p110 fresh-boot gate's ordering catch — the
rung rides AFTER the P104 end-of-file table blocks; F-08 — the CI
workflow's top-level permissions: contents: read + all 16 uses: lines
SHA-pinned to the live-resolved commits with the Dependabot-readable
# vN comments; F-09 — the demo image's fail-closed DB_PASSWORD gate
(unset/empty/historical default each refuse start) + the psql
-v pw=… :'pw' placeholder quoting + the trust scoped to the postgres
OS user + the HF doc's demo-only doctrine; M-03's surface rider — the
web PeriodLockOverrideCard + the audit-log-card PERIOD_LOCK_OVERRIDE
filter option + the backend filter regression seam; +31 backend
tests → 2266, web 932 → 939 (the card's 6 + the dropdown row), e2e
81 unchanged; schema v1.2.29 — 35/117 UNCHANGED (triggers + the
function CREATE OR REPLACE + the search_path re-pin)]). Prior — the
P132 headline — THE AP-SECRET ROTATION RUNBOOK + THE CSV COMPANION
DISCLOSURE + THE EMIT CLASSIFICATION TABLE + THE AUDIT-COVERAGE
CORE/GST RUNG [audit 2's
M-06 + M-07 + M-02 + M-01's second ladder rung, riding the ONE schema
rung v1.2.28: M-06 — the AP-secret envelope gains the dual-read
rotation window (AP_ENCRYPTION_KEY_PREVIOUS, decrypt-only: tokens
sealed under the OLD key keep transmitting while rows re-seal under
the new primary; seal always uses the primary) + the ledgersg.E097
production boot gate (an invalid key, sealed-rows-but-no-key, or an
incomplete rotation each fail the boot — the
confusing-first-transmission failure the audit named, now fail-fast;
the E095/E096 convention) + the DEPLOYMENT §12.6 rotation runbook
(key generation, the per-env separation rule, the four-step dual-read
procedure, the failure modes); M-07 — the audit-log CSV export
carries the companion RESPONSE HEADER X-LedgerSG-Changed-Fields-From
(the host's cutoff; absent = full coverage): the machine-readable
companion a strict CSV consumer reads with curl -D — the CSV BODY
stays byte-identical by design, the digest gate pins it; M-02 — the
four critical emit flips (the PDPA consent/erasure, breach-log, and
email-invitation emissions ride critical=True with their emissions
moved INSIDE their atomic blocks — the mutation and its audit row are
atomic) + DEPLOYMENT §12.7, the published emit classification table
(the 18-site census, the classes, the default rule for NEW emissions,
the log-keyed alerting convention on the "audit emission failed"
marker); M-01's second rung — the SIX core/gst audit triggers
(app_user — org-anchored NULL per the name-guarded org-less
fallback, the password hash REDACTED from the payload while the
change fact rides changed_fields — exchange_rate, document_sequence,
organisation_setting, threshold_snapshot, organisation_peppol_
settings): the DB audit coverage 18 → 24 tables; core.currency
excluded by design (the CHAR(3) PK vs the entity_id UUID NOT NULL
invariant — registered forward); the shared writer's CREATE OR
REPLACE carries the §17g search_path pin inline (the LIVE CATCH: the
rung's first application dropped the proconfig — the rls_conformance
gate caught it); +43 backend tests → 2235, web 932 + e2e 81
unchanged; schema v1.2.28 — 35/117 UNCHANGED (triggers + the function
CREATE OR REPLACE + the search_path re-pin)]). Prior — the P131
headline — THE HISTORICAL RATE
BANDS + THE PERIOD-LOCK OVERRIDE AUDIT SEAM + THE AUDIT-COVERAGE
BANKING/INVOICING RUNG [the P130 forward register's first legs, all
riding the ONE schema rung v1.2.27: audit 1's F-06 — every
positive-rate system code (the six that carried no history: DS, IM,
TX-E, BL, RS, TX-RE) now carries the 8% band (2023) and the 7% band
(2007–2022), each row mirroring its code's current-row semantics,
plus the guarded idempotent §13 rung — a back-dated document on ANY
positive-rate code now resolves a rate row in force on its document
date, pinned by the P123 parity gate's extension [the 16-band
census]; audit 2's M-03 — the period-lock override is now an
ATTRIBUTED, EVIDENCED path: the ticket GUC gate
(ledgersg.period_lock_override_ticket — an override without a
non-empty ticket is REFUSED fail-closed; the operator contract is the
GUC pair) + the audit.period_lock_override_evidence() AFTER-trigger
pair emitting the dedicated PERIOD_LOCK_OVERRIDE audit row per
override write, org-anchored on the journal entry through
append_event's newly-whitelisted ('journal','entry'), the vocabulary
word via the P101c re-ADD, the NULL-safe IS DISTINCT FROM guard (the
live catch — the bare <> 'on' comparison is NULL when the GUC is
unset and fell through, emitting a bogus row on every ordinary
journal write); audit 2's M-01's first ladder rung — the four
banking/invoicing audit triggers [bank_account, bank_transaction,
payment_allocation, document_attachment] extend the DB audit coverage
14 → 18 tables; +58 backend tests → 2192, web 932 + e2e 81 unchanged;
schema v1.2.27 — 35/117 UNCHANGED [seed DML + triggers + one CHECK
re-ADD + one function CREATE + the whitelist CREATE OR REPLACE]).
Prior — the P130 headline — THE PDPA HARD-ERASE PAYMENTS PRE-CHECK +
THE TAX-POINT FILED-PERIOD TYPED WARNING + THE RATE-LIMIT PROXY
FAIL-CLOSED [the P129 forward register's first two
legs + the audit-2 rider: audit 1's F-04 — a payment still referencing
the contact (an unallocated deposit, or a payment on a contact with no
documents) now raises the typed 409 with blocked_reason=payments + the
payment count/dates + the same 5-year derivation, BEFORE the atomic
delete — the RestrictedError-to-500 era closed, and the stale
"journal entries SET_NULL" comment corrected to the no-FK survival
truth; audit 1's F-01 — the filed-period crossing's typed warning:
the allocate response carries the additive warnings array
(tax_point_crosses_filed_return: the document, the moved-to date, the
filed period), the audit row lands on the whitelisted payment entity,
and the web useAllocatePayment fires the warning toast — the
logging-only era closed, the move itself never blocked; audit 2's M-04
— the TRUSTED_PROXIES per-request trust gate: the rightmost-XFF
resolver honours the chain ONLY when REMOTE_ADDR is in the list, and
production refuses to boot with the meta key set and the list empty
(the spoofable-intent shape); +22 backend tests -> 2134, +2 web ->
932, e2e 81 unchanged; NO schema change — v1.2.26 holds; the mypy
ratchet SHRANK 684 -> 682 — the typed RetentionFloorBlockedError
retired the untyped-call class at the source). Prior — the P129 headline — THE PEPPOL
IDENTITY SINGLE-SOURCING + THE FULL TAX-INVOICE COMPLETENESS GATE
[the P128 forward register's first item — the two strongest
remaining single-sprint legs of the 2026-12-08 audit register: audit
2's H-01 code half — apps/peppol/peppol_profiles.py is the ONE shared
constant module both the XML generator and the mapper import
(ProfileID urn:peppol:bis:billing + CustomizationID
urn:peppol:pint:billing-1@sg-1 — the values IRAS's e-Tax guide, IRAS's
API spec and IMDA's TX2 annex pin, re-fetched live this session; the
pre-P129 two-file duplication and the 9 fixtures' profile-slot
inconsistency are structurally gone, gated by the P129 identity
suite's PARSED-XML element assertions on both the Invoice and
CreditNote legs; the live sandbox DELIVERED receipt needs a
daemon/network-equipped host — registered forward) + audit 1's F-03 —
the approval gate: a GST-registered supplier's SALES_INVOICE whose
total incl. GST exceeds S$1,000 requires the customer's name AND
address (IRAS "Invoicing Customers"; the simplified invoice, ≤ S$1,000,
is the carve-out) — the typed 400 at approve_document, inside the
atomic block and BEFORE the legal-number allocation, with the
1000.00/1000.01 boundary rows; the canonical substrates now mint the
address; +13 backend tests -> 2112, web 930 + e2e 81 unchanged; NO
schema change — v1.2.26 holds. Prior — the P128 headline — THE
HALF_UP LINE-ROUNDING ALIGNMENT [audit 1's F-02/F-07 of the 2026-12-08
independent audits: "Server line rounding is banker's rounding
(HALF_EVEN), the client and GST engine use HALF_UP … A 1-cent
difference between the preview the user approves and the persisted tax
invoice, plus a statutory base (line_amount, hence GST and F5 Box 1/6)
that depends on a rounding mode the rest of the system doesn't use."
The remedy: add_line's three bare `.quantize()` sites (discount 4dp,
line 2dp, total 2dp) are now EXPLICITLY ROUND_HALF_UP — the ambient
context default was HALF_EVEN, so an exact-half amount with an even
kept digit (3 x 33.335 = 100.005) persisted 100.00 while the preview,
money() and calculate_line_gst all said 100.01 — and the web
gst-engine mirrors the server's 2-dp arithmetic (discount 4dp HALF_UP,
line 2dp, GST 2dp on the base) so the preview the user approves IS
the persisted tax invoice, pinned by ONE shared boundary table
executed by BOTH suites; +7 backend tests -> 2099, +6 web tests ->
930; the trivial lows ride the sprint: money()/display_money() drop
the float their bodies reject (audit 1's F-10) and the tree's single
eslint warning is gone (e2e/pdpa.spec.ts unused expect, audit 1's
F-11) — the PAD's "ESLint 0 errors / 0 warnings" register row is true
again. NO schema change — v1.2.26 holds. Prior — the P127 headline — THE
CHANGED_FIELDS WINDOW DISCLOSURE [audit 2's H-05, the register's last
single-sprint P1: "246 historical audit rows permanently lack
field-level deltas … Fix by disclosing the window in docs + UI banner
and gating new rows" — the remedy is DISCLOSURE, not data surgery: the
host-level `AUDIT_CHANGED_FIELDS_FROM` setting (an ISO-8601 cutoff,
blank = full coverage) pins the P105/P106 deployment boundary;
`GET /api/v1/{org}/audit-log/` carries `field_level_deltas_from` in
BOTH envelope shapes (the paginated one rides page_envelope's P26
additive `extra` hook — no other endpoint changes); the settings
card renders the disclosure banner when the cutoff is non-null; the
CSV export stays byte-identical (the disclosure lives in the list
envelope, the UI, and the docs — never in the CSV); the gating pins
seal P106's NOT-NULL posture ("gating new rows")]; backend **2092**
×2 · vitest **924** (+2 the banner tests) · e2e:full 81/81 ×2 ·
rls_smoke 13/13 · ruff 0 · mypy 684≤823 · mobile-nav 17/17 (the
EIGHTY-FIRST consecutive verdict). Prior — the P126 headline — THE
AUDIT-COVERAGE EXTENSION [audit 1's M-03: the six audit triggers —
coa.account, gst.tax_code, core.fiscal_year, core.fiscal_period,
core.user_organisation, core.role — extend the DB audit coverage
from 8 to 14 tables, riding the same generic SECURITY DEFINER
audit.log_change() [schema v1.2.26, 35/117 unchanged, triggers only;
each re-added via DROP+CREATE, the P119 §13-ladder idempotence
pattern]; PLUS the fail-closed leg — AuditEventLog.emit gains
critical=True: a security-relevant emission that cannot land is
logged at ERROR and re-raised, so the privileged mutation and its
audit row are ATOMIC (the membership audit helper passes it for every
privileged mutation; the fail-open default is unchanged for
observability rows); +16 backend tests → 2085]. Prior — the P125
headline — THE FALLBACK-FILING REVIEWED GATE + THE SGD HISTORY
BACKFILL [audit 2's
H-02 final legs: `file_return` refuses a plain filing of a return
whose `legacy_fallback_rows > 0` unless the status is REVIEWED — the
explicit human review transition is the gate's designed exit (the
P108 house pattern); the schema's v1.2.25 §13-ladder rung backfills
the unstamped lines on SGD documents with their provably-correct 1.0-
rate base amounts (line_amount IS the SGD base; idempotent by
construction) while FX documents' unstamped lines are deliberately
left (the historical rate is unknowable post-hoc — those rows stay
governed by the count + the gate, the honest conservative cut); +10
backend tests → 2069; the web tree untouched — vitest 922 holds];
backend **2069** ×2 · vitest **924** · e2e:full 81/81 ×2 · rls_smoke
13/13 · ruff 0 · mypy 684≤823 · mobile-nav 17/17 (the SEVENTY-SEVENTH
consecutive verdict). Prior — the P124 headline — THE F5-PANEL
FX-FALLBACK NOTE [audit 2's H-02 "count + surface" — the surface
half; the count landed backend-side in P120: the web GSTReturnDetail
gains the required legacy_fallback_rows field, and the F5 boxes panel
renders a warning-class note with the row count + the audit's own
consequence wording (the transaction-currency fallback may misstate
the SGD statutory boxes) + the re-stamp/recompute action when the
count > 0 — quiet at 0; +2 vitest tests → 922; the backend/schema
untouched — pytest 2059 holds, schema v1.2.24 holds]; backend
**2059** ×2 · vitest **922** · e2e:full 81/81 ×2 · rls_smoke 13/13 ·
ruff 0 · mypy 684≤823 · mobile-nav 17/17 (the SEVENTY-FIFTH
consecutive verdict). Prior — the P123 headline — THE TAX-CODE
CATALOGUE [audit 1's M-01, schema v1.2.24: the SQL seed is the SINGLE
source — the service's IRAS_TAX_CODES constant is retired;
get_system_tax_codes reads the live current-band system rows, and the
reserved-code guard, the org-creation seed and the IRAS-info accessor
all read it (the guard now covers EVERY system code — an org can no
longer create a custom RS / TX-RE that shadows the system row); the
seed INSERTs set is_gst_charged + name EXPLICITLY — the audit's ES
mismatch was one symptom of a systemic blind DEFAULT TRUE that
landed on EVERY system row (the ?is_gst_charged=false API filter
returned nothing; name was NULL everywhere) — plus the idempotent
per-code correction UPDATE for existing hosts (the §13 ladder rung);
IM joins the system catalogue; DS / ES33 / ESN33 / ME join as
VENDOR-VERIFIED additions (NetSuite's Singapore GST implementation of
the IRAS list — the IRAS primary page is not fetchable from this
sandbox; NG is NOT added: it does not exist in the sourced catalogue,
matching the audit's own "Assumed pending confirmation" caveat); the
parity gate tests/gst/test_tax_code_catalogue_parity_p123.py pins the
live DB against the literal 18-code catalogue spec]; backend **2059**
×2 · vitest 920 · e2e:full 81/81 ×2 · rls_smoke 13/13 · ruff 0 · mypy
684≤823 (the sprint REMOVED 11 findings) · mobile-nav 17/17 (the
SEVENTY-THIRD consecutive verdict). Prior — the P122 headline — THE
KNOWN-ROLE-PASSWORD HARDENING [audit 1's M-05, schema v1.2.23: the
§15 roles are created NOLOGIN — the published placeholder is GONE from
the schema file — and the passwords arrive ONLY from the bootstrap
seam (psql --set=app_password=… for a bare-metal host;
docker-initdb/03-app-role.sh from the required POSTGRES_APP_PASSWORD
in the contained stack): absent variables leave the roles NOLOGIN —
the deployment is unreachable (fail-closed), never open with a known
password; docker-compose.yml's POSTGRES_APP_PASSWORD is :?-required
(the DB side no longer falls back to the published one — the audit's
exact drift); the orchestrator mints a RANDOM app password into
.docker.env; and the ledgersg.E096 production boot guard (the E095
precedent) refuses to serve when the placeholder still authenticates
— PostgreSQL cannot verify a SCRAM verifier in SQL (pg_authid is
superuser-only), so ATTEMPTING the known password IS the check: a
successful login probe as the configured serving role fails the
boot; the DEV-PARITY sandbox convention (the seven RLS/audit test
files' connects + the P80 runbook line) is intentional, documented
and gated — unchanged]; backend **2059** ×2 · vitest 920 · e2e:full
81/81 ×2 (both first-run clean — the §7a lesson applied) · rls_smoke
13/13 · ruff 0 · mypy 695≤823 (zero findings on the sprint's lines) ·
mobile-nav 17/17 (the SEVENTY-FIRST consecutive verdict). Prior — the
P121 headline — THE PERIOD-LOCK
DB TRIGGER [audit 2's H-04, the registered P15 hardening item, schema
v1.2.22: the §11f storage backstop — core.enforce_gst_period_lock()
(a BEFORE trigger function with the §11e privileged-bypass GUC seam,
ledgersg.period_lock_override, a session setting the application layer
never sets) + two trigger attachments: BEFORE INSERT OR UPDATE on
journal.line (every posting fact) and BEFORE INSERT OR UPDATE OF
entry_date, org_id on journal.entry (the earliest refusal — no orphan
headers — and the re-basing path)] — a writer that skips the service
guard (a shell, a migration, a future service that forgets the guard)
can no longer back-post into a FILED/AMENDED period: the filed F5's
statutory figures keep matching its ledger basis; the direct-ORM
back-post RED test failed first (the audit's exact threat model);
zero behavioral fallout across the whole suite — the three guarded
service paths still raise their typed 409 first; 35/117 unchanged
[one function + two triggers]; backend **2059** ×2 · vitest 920 ·
e2e:full 81/81 ×2 (both first-run clean — the §7a lesson applied) ·
rls_smoke 13/13 · ruff 0 · mypy 695≤823 · mobile-nav 17/17 (the
SIXTY-NINTH consecutive verdict). Prior — the P120 headline — THE F5
STATUTORY-CORRECTNESS COMPLETION [audit 1's H-01, the roadmap's top
remaining item, schema v1.2.21: the RS reverse-charge attribution —
the seed flips is_claimable FALSE + is_residual_input_tax TRUE via
the idempotent P120 UPDATE (the system row AND every org-scoped RS
copy), the RC input tax is NEVER claimable by code and rides the
P109 residual pool, apportioned at compute by the standard method —
the audit's own example pinned: SR 5,517 + ES 4,500 + an RS service
5,000 → rate 70 % → Box 7 = 315, never the raw 450 (a partially-
exempt filer no longer under-declares Box 8); the self-charge Boxes
14/1/6 unchanged; + audit 2's H-02 / audit 1's L-02: the FX-fallback
disclosure — gst.return.legacy_fallback_rows (one additive column):
the count of unstamped rows read via the transaction-currency
COALESCE fallback, computed by the engine, stored at compute, WARNed
on the operator channel, surfaced in the detail serializer's
apportionment block — the silent FX-history misstatement risk is now
a visible figure (disclosure only; the arithmetic unchanged); 35/117
unchanged]; backend **2059** ×2 · vitest 920 · e2e:full 81/81 ×2
(both first-run clean — the §7a lesson applied) · rls_smoke 13/13 ·
ruff 0 · mypy 695≤823 · mobile-nav 17/17 (the SIXTY-SEVENTH
consecutive verdict). Prior — the P119 headline — THE
STATUTORY-RECORD DB-IMMUTABILITY LAYER + THE PEPPOL-IDENTITY
RECONCILIATION + THE SMALL-FIXES + THE DOCKER CLOUD-ERGONOMICS BATCH
[audit 1's H-02, the roadmap's #1 item, schema v1.2.20 — the §11e
guards: a FILED/AMENDED gst.return row is DB-immutable except the
amendment transition (FILED→AMENDED + the notes trail,
byte-identical otherwise — the to_jsonb row-minus-keys comparison)
and refuses direct DELETEs while org-level FK cascades pass (the
pg_trigger_depth seam, verified live on PG 17: direct depth 1,
cascade depth ≥ 2); journal.entry headers refuse direct deletes;
posted document lines are frozen (the P82 FX base-stamp trio stays
the legitimate writer); the legal number is frozen after approval
(the DRAFT/SENT→APPROVED allocation transition passes); the §15
pair: REVOKE DELETE ON gst.return, journal.entry FROM ledgersg_app
+ the gst.return audit trigger's DELETE coverage — no tables, no
columns, no policies: 35/117 unchanged; audit 2's H-01: the PINT-SG
identity reconciled to the primary sources (the OpenPeppol PINT-SG
rulebook + IMDA's TX2 annex — ProfileID urn:peppol:bis:billing,
CustomizationID urn:peppol:pint:billing-1@sg-1), the p34 fixture
aligned + the three-surface equality gate; audit 1's L-01:
timezone.localdate() at the overdue sweep + the PDPA retention
floor (the 00:00–08:00 SGT window, frozen-clock pinned); L-03: the
members-view defensive 403 envelope over the two production
asserts; M-06: the lazy WeasyPrint import (a Pango-less host
imports the service tree clean); the Docker cloud-ergonomics batch
— the orchestrator's API_CONTAINER/DB_CONTAINER were referenced but
NEVER DEFINED (the shell/version entries died with "unbound
variable" under set -u on every daemon-equipped host; bash -n
cannot see the class — fixed, v2.7.0, with the undefined-reference
census gate), the LEDGERSG_DOCKER_DB_BIND/REDIS_BIND knobs joining
the P106 API pair (loopback-only by default), the health check's
--json machine-readable output]; backend **2059** ×2 · vitest 920
· e2e:full 81/81 ×2 (both first-run clean — the §7a lesson
applied) · rls_smoke 13/13 · ruff 0 · mypy 690≤823 · mobile-nav
17/17 (the SIXTY-FIFTH consecutive verdict). Prior — the P118
headline — THE CLAIMS-REGISTRY DRIFT GATE + THE CHANGELOG SEED
[R2-M-06, the audit's own remedy: "extend drift gate to
Complete-markers→proof links; move sprint notes to CHANGELOG
links"]: (1)
docs/CLAIMS_REGISTRY.md — the machine-checked claim→proof map,
21 claim rows across the README's BOTH claims tables (§Compliance
Features 10 rows + §IRAS 2026 Compliance 7 rows + the technical
bullet subset + the status-headline claims), every proof path a
live repo file (the 11-file tests/peppol/ tree, the invariants
F5 suite, the axe-scanned e2e flows, the P105 audit gates…),
each row naming the gate that re-executes it; the preamble
carries the AUTHORITATIVE-SOURCES PRECEDENCE (the live suites >
the manifest > the registry > the audit reports [report 2 carries
the open-items authority] > the plans; older docs are historical
narrative) — the audit's "promote this report as authoritative"
leg landed lightweight; (2) CHANGELOG.md seeded P110→P118 — the
sprint-notes landing surface; (3) the 9-pin gate
(test_claims_registry_p118.py): the census — every ✅ Complete
row registered (the RED run caught the SECOND claims table live,
the exact overlapping-tables drift the audit names); every proof
path exists (a stale schema path caught + fixed); the README
claims section links the registry; backend **2059** ×2 · vitest
920 · e2e:full 81/81 ×2 (both first-run clean — the §7a lesson
applied: the log truncated BEFORE the run) · mobile-nav 17/17
(the SIXTY-THIRD consecutive verdict)]. Prior — the P117
headline — THE TOKEN-THEFT RUNBOOK + THE HONEST BLAST-RADIUS
MANDATE [R2-M-03, the audit's own remedy: "Reword mandate; add
token-theft runbook" — the CSP leg was already enforced (P97/A15
+ the P106 hardening, pinned); the two doc legs closed:
docs/TOKEN_THEFT_RUNBOOK.md (the triage table + the response
ladder wired to the live P105 endpoints) + the mandate reword
(the zero-JWT-exposure mandate is zero exposure AT REST); the
9-pin doc-truth suite; the endpoints live-verified (sessions 200 +
logout 200); backend **1952** ×2 · vitest 920 · e2e:full 81/81
×2 (after the honest OOM root-cause: the 150 MB unrotated
/tmp/backend.log — readBackendLog's readFileSync + 2×replace =
~450 MB/call — truncated, then 81/81 twice)]. Prior — the P116
headline — THE — the
P115 headline — THE HERMETIC TEST POSTURE — the
P114 headline — THE PDPA — the P113 headline — THE REPO-WIDE
QUERY BUDGET [R2-L-02, the audit's own remedy: "top-10
endpoint query-count smoke in CI with ratcheting budgets"]:
tests/performance/test_top_endpoint_query_budgets_p113.py — the
top-10 org-scoped list endpoints (mapped from the e2e suite's own
hit counts) each pinned to an absolute SELECT budget on a FIXED
substrate, SHRINK-ONLY with +1 headroom, each budget carrying its
measured provenance; the MAIDEN MEASUREMENT caught a live N+1 —
accounts/ issued a per-account child-existence SELECT through the
serializer's has_children method field [Account.objects.filter(
parent=obj).exists() per row — 18 SELECTs at 15 rows, scaling with
N]; FIXED by the correlated-EXISTS annotation in
AccountService.list_accounts [18 → 5 fixed; the response
byte-identical — all 99 COA tests + the full tree unchanged]; the
serializer reads the annotation first, keeping its per-row fallback
for non-annotated callers; backend **1914** ×2 · vitest 920 ·
e2e:full 81/81]. Prior — the P112 headline — THE TYPED-HANDLER
NARROWING BATCH [R2-M-01, the audits' largest open
hygiene item, re-validated finding-by-finding this session]: the auth
error-text leak FIXED [the refresh path's four catch sites narrowed
to SimpleJWT's TokenError; the client sees a FIXED message
("Invalid or expired refresh token." / "Refresh token has been
revoked." for the blacklist case) — the pre-P112 shape interpolated
{str(e)}: the library's own text ("Token is invalid", token-structure
hints) leaked into the API response body; the `from e` chain keeps
the root cause server-side]; the 44 unannotated broad excepts
TREATED [typed to the real failure domain where knowable — TokenError
at the token seams, etree's XMLSyntaxError/XMLSchemaParseError/
XSLTApplyError at the lxml seams, UnicodeDecodeError at the CSV
decode seam, DoesNotExist at the role seam — or annotated
`noqa: BLE001` with the WHY where the seam is genuinely
never-fail-the-caller: the auth audit/email/logout trio, the
membership + dashboard cache seams, the middleware's fail-secure
RLS/fail-open membership paths, the peppol FAILED/RETRY state
machine's terminal catches, the CSV row guards, the health probe,
the CSP report sink, the URLconf loader]; the f-string log
interpolation moved to the %s discipline; the tree-wide
ZERO-UNANNOTATED gate + the 44-freeze now standing
(tests/invariants/test_typed_handlers_p112.py, 9 tests RED-first);
backend **1904** ×2 · vitest 920 · e2e:full 81/81]. Prior — the P111
headline — THE PRESCRIBED-PERIODS + F7/F8 + IGDS BATCH [R1-M-08, the audits' open
statutory register, every basis re-verified against the PRIMARY IRAS
sources this session]: schema v1.2.19 — core.organisation gains
gst_prescribed_offset_months [SMALLINT NULL, CHECK 0-11 — the
IRAS-assigned prescribed accounting period anchor; NULL =
calendar-aligned, unchanged; the Dec–Feb registrant class the audit
named] + igds_approved [BOOLEAN NOT NULL DEFAULT FALSE, CHECK →
gst_registered — the Import GST Deferment Scheme approval]; the
gst.return CHECKs chk_box18_net/chk_box20_total become IGDS-aware
[the derived identity OR the all-zero blank — a NON-IGDS filer
leaves Boxes 18-21 blank: "The form GST F5 Return has fifteen boxes
that you must fill"]; create_return_periods anchors QUARTERLY on the
org's offset [MONTHLY stays calendar]; generate_f5 derives box18/20
ONLY for IGDS orgs; the F7 request path [a FILED period gains a
DRAFT F7 with the 14-day statutory issue window; the source figures
NOT copied — fail-closed; the error_disclosure block carries the
$3,000 net-error + 5%-of-Box-4 concession thresholds + the 5-year
window, DISCLOSURE ONLY]; the F8 final-return path [the
last-registration segment → gst_dereg_date, due 1 month after the
period end, the $10,000 assets-on-hand rule disclosed]; the R2-M-02
parallel-approval proof [4 concurrent approvals: unique, contiguous
legal numbers, journals balanced]; 35 backend tests RED-first
[1895 total]; backend **1895** ×2 · vitest 920 · e2e:full 81/81].
Prior — the P110 headline — THE [the user's own sprint
mandate — "a seamless containerized cloud deployment for all the
backend services"]: schema v1.2.18 — the fresh-boot ordering fix [the
P107 upgrade block's ALTER pair on core.pdpa_breach_log is now
to_regclass-GUARDED: the table is created in the P104 end-of-file
section, so the unguarded ALTERs were a FORWARD REFERENCE that
ABORTED a fresh Docker volume boot (the official postgres entrypoint
runs every initdb .sql through psql -v ON_ERROR_STOP=1 under
set -Eeo pipefail — reproduced live this session: exit 3 at the
ALTER, 30 of 35 objects, the initdb chain dead, the restart loop
then SKIPPING initdb: a silently-broken stack); fresh loads skip
with a NOTICE, existing hosts still get their ALTERs — 35 objects /
117 policies UNCHANGED]; the initdb chain FAIL-CLOSED [02-test-db.sh
VERIFIES the 35/117 pair on BOTH databases — a partial schema never
boots; 03-app-role.sh touches the completion marker]; the compose db
healthcheck gates on the MARKER (bare pg_isready answers on the
initdb temp server's socket mid-init — the first-boot crash-loop
race closed); the health check's database pair is env-driven
(POSTGRES_TEST_DB parity with 02-test-db.sh); the orchestrator
v2.6.0 [TTY-agnostic exec — db/manage/shell work without a TTY, the
AI-agent contract; the query one-shot; the update entry (ff-only
pull + rebuild + wait + the drift report); the version probe's
policy-count + schema-marker extensions; test mints .docker.env
first]; the LIVE ON_ERROR_STOP fresh-boot gate (real PG, the
entrypoint's own contract — the class can never return);
backend **1860** ×2 · vitest 920 · e2e:full 81/81]. Prior — the
P109 headline — THE PARTIAL-EXEMPTION APPORTIONMENT BATCH [audit 1's
M-02's real cut +
> the M-03 TX-RE split, the audits' biggest open statutory gap,
> re-verified against the IRAS e-Tax Guide "GST: Partial Exemption
> and Input Tax Recovery" (6th ed., fetched + text-extracted live)]:
> schema v1.2.17 — NO table/policy change [gst.tax_code gains
> is_residual_input_tax + the TX-RE system seed (Box 5 YES — the
> TX-E contrast; Box 7 never by code, fail-closed); gst.return gains
> the attribution block: residual_input_tax + apportionment_rate
> (the WHOLE percent, IRAS para 7.2) + apportioned_input_tax +
> de_minimis_satisfied (the reg-28 flag, disclosure only)]; the
> standard method (value of taxable supplies / value of total
> supplies) in BOTH F5 implementations [generate_f5 applies the rate
> to Box 7 under the row lock; the SQL twin re-installed with the
> same seams]; the detail serializer's apportionment block + the
> reg-28 warning + the reports-page F5 card; the GL invariant
> residual-aware [sumGL(1600) + apportioned == Box 7]; the date-line
> residue closed (the gst views' SGT-aligned local date) + the
> no-bare-today standing gate; backend **1846** ×2 · vitest 920 ·
> e2e:full 81/81]. Prior — the P108 headline — THE
> F5 STATUTORY-TRUTH BATCH [audit 1's M-04 + M-03 + audit 2's H-01
> seams b/c, the P107 forward register's own pairing]: schema
> v1.2.16 — NO table/policy change [invoicing.document gains
> tax_point_date, the IRAS earlier-of rule (invoice issuance or
> payment receipt, re-verified against the IRAS e-Tax Guide): the
> approval stamps the issue date, a pre-invoice deposit moves the
> point back to the payment date at allocation, and BOTH F5
> implementations (the Python service + the SQL twin) aggregate on
> COALESCE(tax_point_date, document_date)] + the TX-E Box 5
> exclusion [the seed's "Input Tax Denied" leaves Box 5 per the
> IRAS completing guide — disallowed-expense purchases do not
> belong there; the idempotent UPDATE carries live hosts] + the
> filing review gate [boxes payloads require the REVIEWED transition
> first — a typed 400 naming the review route; plain filings stay
> review-free] + the read surfaces [net_gst_de_minimis — the under-
> S$5 IRAS rule — + the apportionment warning when exempt supplies
> mix with reverse charge]; backend **1807** ×2 · vitest 916 ·
> e2e:full 79/79 · mobile-nav 17/17 — the FORTY-SIXTH consecutive
> sprint, no TailwindCSS v4 bug]. Prior — the P107 headline — THE
> BREACH-CLOCK + AUDIT-EXPORT + HYGIENE BATCH [audit 1's M-07 + the
> P105 forward register]: schema v1.2.15 — NO table/policy change
> [core.pdpa_breach_log gains the s26D notification-clock pair:
> assessed_notifiable_at + pdpc_due_at — the FIRST notifiable
> assessment stamps both (first-notifiable-wins: a re-assessment
> never extends the statutory window), pdpc_due_at is the END of the
> 3rd calendar day after the assessment day, SGT (PDPA s26D(1),
> re-verified against Singapore Statutes Online + the PDPC guide);
> every breach-log read surface carries the derived clock_status
> (NOT_RUNNING / NOTIFIED / OVERDUE / DUE_IN_N_DAYS — the
> calendar-day distance); the pdpa-breach-clock-sweep beat row
> alerts daily; the web breach card renders the clock chip] + the
> audit-log CSV export [GET /orgs/{org}/audit-log/export/ —
> can_manage_org-gated, the SHA-256 digest trailer, the typed
> export_too_large bound; no audit emission (the read doctrine)] +
> the bounded hygiene cut [zero print() in production code, pinned
> by the standing gate] + two audit claims closed as already-fixed
> with evidence [R2-H-04 part 2: the P95/A08 full-header freeze +
> no PATCH endpoint; R2-M-02: the UNIQUE backstop + the P96 8x25
> thread stress test]; backend **1807** ×2 · vitest 916 ·
> e2e:full 79/79 · mobile-nav 17/17 — the FORTY-SIXTH consecutive
> sprint, no TailwindCSS v4 bug]. Prior — the P106 headline — THE
> GL-TRUTH + PEPPOL-IDENTITY + AUDIT-DIFF + CLOUD-COMPLETION BATCH [the
> two 2026-12-06 independent audits' validated register]: NO schema
> table/policy change [v1.2.14 — the audit-trail diff batch: audit.
> append_event now computes the changed-field diff from its old/new
> payloads — the SECURITY DEFINER writer's INSERT omitted the column
> and the column had NO default, so every service-level emission landed
> changed_fields NULL (the P105 session counted 246 live rows) — and
> the column gains DEFAULT '{}' NOT NULL through the idempotent P106c
> block (35 objects / 117 policies UNCHANGED)] + the GL↔F5 posting
> truth [audit 1's H-01/H-02, Verified-by-execution: the journal
> posting splits the GST legs by tax-code claimability — RC lines post
> BOTH sides (Dr 1600 claimable / Dr expense non-claimable / Cr 2600
> the full RC self-charge) with AP NET-ONLY (the overseas supplier
> never charged the GST); blocked/denied input GST capitalises into
> the line's expense cost, never the 1600 asset; the standing
> GL↔F5 reconciliation invariant pins ∑GL(1600) == Box 7 · ∑GL(2600)
> == Box 6 · ∑GL(1600)−∑GL(2600) == −Box 8 · AP-net · Box 13 excludes
> RC purchases (audit 1's M-01 — a purchase is not revenue)] + the
> Peppol participant identity [audit 1's M-05, both defects: the
> operator-precedence discard fixed with the parenthesised derivation;
> the UEN fallback renders IMDA's 0195:SGUEN<UEN> form, re-verified
> against Peppol Directory/SAP this session; the generator's ProfileID
> is a server-side pin, never the caller's dict (audit 2's H-02 cheap
> half)] + the small hardening set [the CSP-report view's 8 KB body
> cap + the whitelisted log subset (L-01); the bodyless 204 on the
> org deactivate (L-02); the PDF heading map — the raw enum never
> renders on a statutory document (L-03); the journal serializer's
> EXACT balance contract aligned to the v1.2.7 DB boundary (audit 2's
> H-04 part 1)] + the Docker cloud completion [the api port binds
> loopback by default with the LEDGERSG_DOCKER_API_BIND cloud knob
> (L-04); LEDGERSG_API_URL drives seed/smoke/health so an off-host
> agent operates a cloud stack; the health check proves the
> ledgersg_app least-privilege posture IN-container + pins the
> 117-policy count] + the rotation soak [audit 2's H-06: the rotation
> chain is tracked end-to-end, the password-change bulk revoke kills
> every rotated session] + the F-0 env-coupling find [the documented
> 'blank = unset' RATELIMIT_IP_META_KEY contract now honoured by the
> settings — a fresh .env built from the example no longer trips the
> P101 default-keying gate]; backend **1748** ×2 · vitest 905 ·
> e2e:full 74/74 · mobile-nav 17/17 — the FORTY-FOURTH consecutive
> sprint, no TailwindCSS v4 bug].
>
> **The contained backend stack (the alternative deployment, P93-P98 +
> P104's completion + P106's cloud pair + P110's reliability batch +
> P223's audit-writer truth pair):** v2.13.0's health check now probes
> the merged-audit-vocabulary census (0 merged words, both databases —
> the missing-comma class) AND the append_event bogus-organisation
> refusal (LSG8-M09); docker-initdb/02-test-db.sh verifies the same
> pair at FIRST BOOT (both probes validated against the live v1.2.67
> stack).
> `cd apps/backend && ./backend_api_service_docker.sh up` boots db
> (PostgreSQL 17-trixie with BOTH dev databases through the initdb
> hooks — P179 moved the db image to the z-sandbox mirror's own
> live-verified 17-trixie digest, retiring the musl alpine base so the
> collation behaviour matches the dev sandbox and the mirror; a
> pre-P179 postgres:16-alpine volume must `reinit` or dump/restore —
> the 17 binaries refuse the 16 data directory) +
> redis + api + celery + beat — a fully-contained backend environment.
> **P339 (2026-12-31):** both Docker families re-validated statically (no
> daemon in the authoring sandbox); the contained stack's `test` lane
> inherits the suite's owner-credential seam (P339/A1) — the suite takes
> the `ledgersg` password from its own `settings.DATABASES`, never from
> an exported `PGPASSWORD`; the z-sandbox runner's header figures corrected.
> P145 (v2.9.0): the worker pair carries compose healthchecks (an
> UNHEALTHY celery/beat surfaces in the health check's --json), and
> `./backend_api_service_docker.sh onboard` is the one-command agent
> path (up + seed + smoke + health --json)
> P154 (v2.10.0): `./backend_api_service_docker.sh reset` is the
> post-experiment RESTORE — the canonical compactor executes INSIDE
> the api container (the repo-root scripts/ mounted read-only at
> /repo-scripts), so an agent's experiments return the demo book to
> the canonical 12-document substrate without a host venv
> an agent can drive with or without the frontend web app (frontend
> apps/web deliberately excluded; run it natively per DEPLOYMENT §9).
> **P336/F5 (2026-12-31):** the api/celery/beat trio runs the
> **`config.settings.service`** profile (the Docker/script API
> entrypoint: DEBUG off by the profile, the env-sourced `SECRET_KEY`
> consumed and gated — a weak key stops the api at boot and `up` prints
> the remedy; the anchor named the development profile before, which
> pinned DEBUG on and signed JWTs with a repo-public throwaway key
> regardless of the compose's knobs). `health` runs its own
> authenticated Redis `PING` and probes the test database's existence by
> name, and `tests/security/test_backend_docker_compose_truth_p336.py`
> pins the compose structure. Statically verified only (no Docker daemon
> in the authoring sandbox).
> **P166 + P167 — the z-dev-sandbox MIRROR (a SECOND Docker route)**:
> **P193 (the 2026-12-12 audit pair's deployment rows):** the z-mirror
> compose now plumbs the before-you-expose knobs (`TRUSTED_PROXIES`,
> the exact-origin `CORS_ALLOWED_ORIGINS`, the `WEBAUTHN_RP_ID`/`_ORIGIN`
> passkey identity pair, the health-detail `HEALTH_DETAIL_TOKEN` gate —
> both Docker stacks) and `docker/readme_cloudflare_tunnel_config.md`
> carries the hardening checklist (Cloudflare Access, edge HTTPS/HSTS,
> single-hostname topology, demo-credential rotation). See
> `docker/env_settings_explained.md`'s P193 addendum for the variable map.
> `docker/docker-compose-z-dev-sandbox.yml` reproduces the dev sandbox
> itself — FOUR services (PostgreSQL **17-trixie** [the sandbox's own
> Debian 13 generation — the db image AND the backend Dockerfile's
> base, digests live-verified] + Redis + the backend venv with the dev
> extras, code COPIED at image build + the web dev server on the
> sandbox's own Node 24), the full initdb chain with the
> both-databases verification
> (step 04) — an independent host runs the same suites and validates
> the same results, with or without the frontend: `cd docker && docker
> compose -f docker-compose-z-dev-sandbox.yml up --build --wait` (the
> four Z_SANDBOX_* secrets first — see docker/README.md; the
> static-validation honesty note applies).
> **P312 (the P311 register executed — the backend Docker family's
> in-step rows):** the first-boot + steady-state probes carry the
> statutory-evidence rung — docker-initdb/02-test-db.sh's
> `verify_p312_rung_or_die` (both gst.threshold_snapshot +
> banking.bank_transaction org FKs ON DELETE RESTRICT; a pre-v1.2.103
> volume aborts the first boot with the named posture — the FK-action
> move is census-blind) + tests/check_docker_health.py's
> `P312_RESTRICT_SQL` probe (expected 2, every health sweep). NEW:
> scripts/populated_upgrade_parity.py — the populated-upgrade parity
> drill (a populated volume at the PREVIOUS rung + the representative
> statutory rows upgrades through the applier chain to the fresh
> schema's shape; executed live this session: PARITY, exit 0) + the
> populated-upgrade-parity CI job (full-history checkout — the baseline
> ref extracts the previous rung's schema from git history;
> statically validated). The two Docker routes unchanged in shape: the
> contained backend stack (apps/backend/docker-compose.yml + the
> orchestrator — the agent-consumable backend WITHOUT the frontend,
> LEDGERSG_DOCKER_DB_BIND/_API_BIND deliberately opening the ports for
> cloud agents) and the z-dev-sandbox mirror
> (docker/docker-compose-z-dev-sandbox.yml).
> The orchestrator is at v2.27.0 (P267 — the F7 filing-window gate rides the service seam, no compose change; P266 — the E112 boot check rides the same manage.py check call; P263 — the initdb chain ARMS the apply-path stamp at first boot; P236 — the journal-invariant backstop rung joins the health contract: check_docker_health.py asserts the v1.2.77 trigger bodies [validate_balance's base-vs-transaction arm + the per-currency transaction arm, the enforce_period_date_window period backstop, the force_posting_txid INSERT force] on BOTH databases, mirrored at first boot through docker-initdb/02-test-db.sh — a stale volume surfaces UNHEALTHY naming scripts/apply_p236_rung.py; P243 added the five v1.2.82 rider probes to the health contract [the token_version epoch column, the settlement request_hash column + the uq_settlement_allocation_reverses partial unique index, the journal min-lines deferred trigger, the UEN sweeper's SKIP LOCKED body — all five asserted on BOTH databases; the census HOLDS 45/150 [P306: the cell corrected against the schema file's own rung comment — the P243 rung holds at 45/150, never 47/151]; a stale v1.2.82 volume surfaces UNHEALTHY naming scripts/apply_p243_rung.py]; P230 — the compose scripts mounts repaired to ../../scripts; P223 — the audit-writer truth pair; P179 — the PG 17 family alignment +
> the update entry's major-version warning; the P144 session re-reviewed the
> four deployment files against the P93-P141 posture — intact, the
> docker-named static gates green (77 at P179 — the in-step version
> pins moved with the banner), no new defect, and the P144
> read-only-transaction doctrine rides the contained backend
> code-level: every GET an agent drives against the published API
> executes inside a SET TRANSACTION READ ONLY transaction exactly
> as on the bare-metal path; P141 repaired the contained stack's
> fail-closed census cluster — the initdb EXPECTED pair + the health
> check's constants + their pins sat TWO RUNGS STALE at 37/123 while the
> live census sat at 39/129 since the P139 rung: a fresh container
> first-boot of the current schema would have ABORTED in verify_or_die
> on a CORRECTLY-loaded database — both moved to 39/129 and the new
> cross-cluster coherence gate `test_docker_backend_stack_p141.py`
> fails any future rung that moves the census without the container
> cluster; P130 re-reviewed the four deployment files against the P93–P129
> posture — intact, byte-verified, 58/58 static gates; P128 repaired its six truncated
> colour codes — every log line rendered escape junk on a daemon host,
> restored verbatim, byte-verified; the P129 review round re-verified
> the four deployment files' posture — intact, 58/58 static gates
> green, no new defect).
> The turnkey path: `up && seed && smoke` (a working, data-carrying
> API on :8000); the verification path (P104): `test` — the whole
> pytest suite contained in a throw-away api container
> (DB_NAME=test_ledgersg_dev + the superuser posture; no host venv) —
> and `shell` — the bash path into the running api container
> (TTY-AGNOSTIC since P110: a piped agent session runs cleanly;
> `query 'SQL'` is the zero-ceremony psql probe; `update` is the
> one-command upgrade — ff-only pull + rebuild + the drift report).
> P110's reliability batch: the first boot is FAIL-CLOSED (the initdb
> chain verifies the 35/117 pair on BOTH databases; the schema file
> is ON_ERROR_STOP-clean by its own live gate — the pre-P110 file
> carried a forward reference that aborted a fresh volume boot,
> reproduced live), and the db healthcheck waits for the init
> completion marker (the initdb temp-server race closed). The
> orchestrator's `version` subcommand is the stale-volume drift
> detector (P110: the live policy count + the schema-marker column
> join the probe). The cloud
> path (P106): LEDGERSG_DOCKER_API_BIND=0.0.0.0 publishes :8000
> off-host (TLS-fronted per DEPLOYMENT §12.2) and
> LEDGERSG_API_URL=http://<host>:8000 drives seed/smoke/health
> remotely. Prior —
> P105 (THE DPO-WEB-CONSOLE + AUDIT-LOG-READ + USER-SESSION-READ BATCH [the P104
> forward register]: NO schema change (v1.2.13 stays — 35 domain
> objects / 117 policies; all three surfaces read existing
> infrastructure) — the audit-log read surface lands as the FIRST
> reader of audit.event_log [audit_read_service.list_events: the
> org-scoped newest-first read (the -id deterministic total order), the
> action + entity_table filters, the explicit org filter —
> defense-in-depth alongside the §17 SELECT policy; NULL-org pre-auth
> rows excluded by construction] + GET /orgs/{org}/audit-log/
> [AuditLogListView — IsOrgMember + can_manage_org: the governance
> gate, the trail carries user emails / IPs / request paths — the
> manager-scoped read is the honest cut] with the P24 pagination
> contract [?limit=N&offset=M -> results/count/next/previous; limit
> absent = the unpaginated {results, count} envelope] + the
> AuditEventSerializer [the entity triple, the actor email,
> changed_fields, the request context, old/new data — the trail's
> substance] + the web Audit trail card [manager-gated, the filters,
> the pager, the immutability copy — corrections are reversals, never
> edits]; the schema §17 comment's "no user-facing read surface
> widens" note corrected in the same batch]; the user-session read
> surface [auth_service.list_sessions — the caller's OWN outstanding
> refresh tokens, only the not-yet-blacklisted rows, is_current marks
> the live refresh cookie's jti + revoke_session — blacklist exactly
> ONE token, idempotent-calm; the typed session_not_found 404 (the
> revoke is user-scoped by construction, a forged jti can only name
> one of the caller's own sessions) + the typed current_session_refused
> 400 (the logout endpoint owns the current-session flow — revoking it
> here would leave a dead cookie + a still-valid access token)] +
> GET /auth/sessions/ + DELETE /auth/sessions/{jti}/ [the
> auth-namespace precedent; the current marker derives from the
> browser's own HttpOnly refresh cookie the /api/v1/auth/ path already
> receives] + the web Sessions card [the current device marked, no
> revoke on the current row, the per-device sign-out confirm dialog];
> the DPO web console [the P104-B breach-log API's first web consumer
> — the Settings Data-breach log card: the records list with the
> class/status/significant-scale badges (the member read) + the log
> form + the s26B assess dialog gated on can_manage_org (the manager
> write); the honest scope copy: the platform records the operator's
> assessment, it does NOT detect breaches]); the sprint's own finding,
> fixed in-sprint [the trigger-written audit rows carry changed_fields
> NULL (246 live rows) — the audit card's first render crashed the
> settings page (the e2e proof); the defensive (row.changed_fields ??
> []) render + the null-fixture regression pin]; backend **1704** ×2 ·
> vitest 905 · e2e:full 74/74 · mobile-nav 17/17 — the FORTY-THIRD
> consecutive sprint, no TailwindCSS v4 bug].
>
> **The contained backend stack (the alternative deployment, P93-P98 +
> P104's completion):** `cd apps/backend && ./backend_api_service_docker.sh
> up` boots db (PostgreSQL 16 with BOTH dev databases through the initdb
> hooks) + redis + api + celery + beat — a fully-contained backend
> environment an agent can drive with or without the frontend web app
> (frontend apps/web deliberately excluded; run it natively per
> DEPLOYMENT §9). The turnkey path: `up && seed && smoke` (a working,
> data-carrying API on :8000); the verification path (P104): `test` —
> the whole pytest suite contained in a throw-away api container
> (DB_NAME=test_ledgersg_dev + the superuser posture; no host venv) —
> and `shell` — the interactive bash path into the running api
> container. The orchestrator's `version` subcommand is the
> stale-volume drift detector. Prior — P104 (THE ADMIN-UNLOCK + BREACH-LOG + RE-SEND + DOCKER-OPS BATCH: the PDPA s26 breach-notification log [core.pdpa_breach_log at schema v1.2.13 — the DPO-operator console POST/GET/PATCH /orgs/{org}/pdpa/breach-log/, the PDPA_BREACH_LOGGED/UPDATED audit words, the KEPT-either-way record]; the admin unlock console [unlock_member_account + POST /orgs/{org}/members/{membership}/unlock/ — the self-unlock REFUSED, the ACCOUNT_UNLOCKED audit word, the roster's user_locked fields, the members card's Locked badge]; the web re-send surface [the verify-email landing's honest always-calm inline re-send form]; the Docker ops completion [the orchestrator's test + shell subcommands + the check_docker_health.py 35-count pin]). Prior — P103 (THE IRAS-ACK
> RECONCILIATION + RETENTION COMPLETION + SCHEMA-HYGIENE BATCH [the
> audits' M-06/M-07/M-08 register]: schema v1.2.12 — the
> reconciliation set lands at every layer [the IRAS/MLR acknowledgment
> ingest POST /peppol/acks/ — the reference is peppol_message_id or
> iras_submission_id (both may ride one payload: the message id is the
> lookup, the IRAS reference the stamp; cross-wired pairs resolving to
> different logs are the typed ack_reference_conflict), ACCEPTED
> lands DELIVERED / REJECTED lands REJECTED, mlr_status +
> mlr_received_at + iras_submission_id stamped (the column's
> first-ever writer), idempotent-calm re-ingest (the same decision
> 200 with idempotent:true, no second audit row), the changed decision
> supersedes, the unknown reference the calm 404 ack_not_found; the
> exception queue GET /peppol/exception-queue/ — the live-derived
> three classes ACK_OVERDUE (DELIVERED un-acked past the 3-day SLA) /
> STUCK_TRANSMITTING (in-flight past 24h) / REJECTED_UNACTIONED, every
> entry with age_days, the reconciled row leaves; the
> sweep_ack_overdue beat task — the fifth seed peppol-ack-sla-sweep,
> the daily per-org SLA alert; the PEPPOL_ACK audit word on the
> transmission log's own org-bearing row (append_event's entity
> whitelist admits gst.peppol_transmission_log); the M-06 schema
> hygiene — the two dead duplicate policy DDL blocks removed (§12's
> organisation set superseded by §17's hardened form, §18's verbatim
> event_log repeat), the end-state on a fresh load IDENTICAL (34
> objects / 113 policies), the standing single-source drift gate
> test_schema_rls_generator_drift_p103.py (one CREATE POLICY per
> name+table, the §12 generator's list disjoint from the hand-written
> targets, every live org_id table enabled+forced+policed, the two
> action-CHECK word lists equal); the M-07 completion — the retention
> matrix's §2b platform-wide financial rows (the IRAS 5-year floor
> classes + the operator's reconciliation duty + the framework tables)
> + the hash-anchored subject-access export (the integrity block
> sha256 over the canonical subjects JSON, the digest anchored in the
> append-only DATA_EXPORT row, the public verify_subject_access_export
> helper) + the privacy card's digest line; the F-13 third-rail
> remainder re-registered (the operator's own decisions)]; backend
> **1642** ×2 · vitest 877 · e2e:full 74/74 · mobile-nav 17/17 — the
> forty-first consecutive sprint, no TailwindCSS v4 bug]. Prior — P102
> (THE PDPA BATCH [the audits' M-03]: schema v1.2.11 — the subject-rights surface
> lands at every layer [the consent records — one live MARKETING consent
> per (contact, purpose, channel), a fresh grant supersedes, a withdrawal
> stamps; the DNC marketing-clearance probe — cleared only with a live
> consent AND the do_not_contact flag unset, the typed reasons name the
> blocking gate; the subject-access export — POST /pdpa/subject-access/,
> always-calm, no enumeration, can_export_data-gated; the
> retention-floor-aware erasure — the PII redacted, the IRAS 5-year floor
> keeps uen/gst_reg/peppol_id and every anchored financial row, the
> DATA_ERASE audit row carries the field LIST never the values; the
> role-based PII masking — can_view_contact_pii on core.role (FALSE for
> the Viewer seed), common/masking.py, the masked-echo write guard; the
> retention matrix — docs/PDPA_RETENTION_MATRIX.md pinned by the new
> test_pdpa_doc_truth_p102.py gate + the first enforced purpose-expiry
> row, the daily pdpa-token-purge beat]; backend **1611** ×2 · vitest
> 875 · e2e:full 74/74 [the pdpa spec's 4 journeys] · mobile-nav 17/17
> — the fortieth consecutive sprint, no TailwindCSS v4 bug]. Prior — P101 (THE
> ACCOUNT-SECURITY BATCH [the audits' A14]: schema v1.2.10 — the
> password-reset + email-verification + account-lockout flows land at
> every layer [the always-calm reset request — the identical 200 for
> registered and unregistered emails, no user enumeration; the
> single-use 30-minute token delivered by email only; the confirm
> revokes every outstanding refresh token (H-05) and clears the
> lockout; the verification soft-flag — register mints, the confirm
> stamps email_verified_at, /me carries it, login unchanged; the
> lockout — five consecutive failures lock for fifteen minutes, the
> typed account_locked error; the audit vocabulary gains
> PASSWORD_RESET / EMAIL_VERIFIED / ACCOUNT_LOCKED; the rate-limit
> keying fix — the rightmost-XFF trusted-proxy resolver knob with the
> REMOTE_ADDR spoof-resistant default; the login page's "Forgot
> password?" link restored with the three new pages]; backend **1575**
> ×2 · vitest 865 · e2e:full 70/70 [the password-reset spec's 7
> journeys] · mobile-nav 17/17 — the thirty-ninth consecutive sprint,
> no TailwindCSS v4 bug]. Prior — P100 (THE
> NUMBER-AT-APPROVAL BATCH [the audits' A18]: schema v1.2.9 — the
> legal document number is allocated at APPROVAL for the six FISCAL
> types [a DRAFT carries a non-legal DRAFT-<hex12> reference,
> consuming nothing from the sequence — an abandoned draft can never
> gap the issued series; the approval transition allocates the legal
> number before the journal posting; QUOTES/PURCHASE ORDERS keep
> creation-time numbering; chk_document_number_allocation enforces the
> truth — type-aware, status-gated, SENT/VOID both histories; the
> allocator refuses a reference-carrying SENT row — money settles
> only against issued documents]; backend **1547**P ×2 · vitest 849 ·
> e2e:full 63/63 [the CN-pin blind spot corrected in the credit-notes spec] · mobile-nav 17/17 — the
> thirty-eighth consecutive sprint, no TailwindCSS v4 bug]. Prior —
> P99 (THE F5 COMPLETION BATCH [the audits' A11/L-04]: schema v1.2.8
> — the current IRAS F5
> form's Boxes 16-21 land as typed gst.return columns [the LVG pair
> 16/17, the DERIVED pair 18=box8 and 20=box18+box19, the manual
> deferred-import pair 19/21] with the status-gated CHECKs
> chk_box18_net/chk_box20_total beside the box4/box8 pair, the SQL
> function's INSERT writing the derived pair, the compute/filing
> contracts [generate_f5 WRITES box18/box20; file_return recomputes
> them after any box19 override; the four manual boxes join the H-12
> allow-list — derived boxes stay filer-unsettable], the serializer's
> all-21-boxes payload + the filing_amounts whole-dollar presentation
> [the IRAS F7-concession practice — non-tax value boxes drop cents
> toward zero at filing, tax boxes keep exact figures], and the web
> panel's full 21-box form; plus L-04 closed — the per-run E2E
> credentials [the runner mints a fresh email/password/UEN per run,
> bootstraps the substrate under it, and blacklists the refresh token
> at teardown; the specs' hardcoded demo fallback RETIRED through the
> e2e/creds.ts seam; e2e:full 63/63 under the per-run user]: backend
> **1547**P/0F/0S ×2 · vitest 849/849 · mobile-nav 17/17 — the
> THIRTY-SEVENTH consecutive sprint, no TailwindCSS v4 bug). Prior —
> P98 (THE GOLDEN-TEST BATCH [the audits' M-02/M-04]: the fiscal-close
> CONTRACT published
> and pinned [close posts NO journal — the flag-flip hard lock; the
> books carry forward, the trial balance identical across the
> boundary; the lock refuses entries in the closed year], and the
> FX-to-GL golden book [the AR/AP control nets to zero, 7500/8100
> carry exactly the realized difference, the bank carries the settled
> base, the whole trial balance ties in BASE currency] — and the RED
> run's THREE real defects, fixed: the recognition entry's balancing
> leg moved from the FX account ITSELF to the AR/AP CONTROL account
> [the P&L impact previously netted to zero, the residual stood on the
> control account]; `create_made` now recognizes FX [the MADE twin
> previously hardcoded fx_gain_loss=0.0000 — with the inverted sign:
> paying more base than booked is a LOSS]; and the trial-balance /
> account-balance reads switched to the schema's own base_debit /
> base_credit "for reporting" columns [an FX book's trial balance
> previously mixed transaction-currency amounts while labelled in the
> base currency; SGD-only books byte-identical]; the sprint's own
> mechanical opener closed the lint-mechanical RED at HEAD [the P97
> commit's import-sort miss]); and the DOCKER agent-ergonomics pass
> [the orchestrator's `seed` + `manage` subcommands — the turnkey
> `up && seed && smoke` agent path; the api service's OWN compose
> healthcheck so `up --wait` gates on the serving process answering;
> beat's redis dependency; the env-driven `POSTGRES_TEST_DB`; the
> health check's both-databases probe — pinned by the NEW standing
> gate tests/security/test_docker_backend_stack_p98.py]): backend
> **1547** · web 849 ·
> e2e:full 63/63 — the THIRTY-SIXTH consecutive sprint with
> mobile-nav 17/17 + translate, no TailwindCSS v4 bug). Prior — P97
> Remediated 🟢 (the P97 headline — THE EGRESS SEAM + THE
> REGISTERED FORMAT SWEEP: the AP-secret envelope [A15/H-02 — the
> per-org Access Point key is Fernet-sealed at write, unsealed at the
> egress moment; the legacy plaintext passthrough keeps existing rows
> transmitting] + the AP_URL_ALLOWLIST [the transmission egress
> contacts only the documented AP hosts — fail closed], the CSV
> import dedupe [H-03's remainder — the identity is
> account/date/amount/reference with the description fallback, every
> skipped duplicate reported], the CSP enforcing flip [A20 —
> production enforces the report-only directive set], and the
> registered `ruff format` sweep [its own mechanical commit:
> 220 files, format-check 213 -> 0, the suite re-run green]:
> backend **1511** · web 845 · e2e:full 63/63 — the THIRTY-FIFTH
> consecutive sprint with mobile-nav 17/17 + translate, no
> TailwindCSS v4 bug). Prior — P96 Remediated 🟢 (the P96 headline — THE HISTORICAL-RATE
> TRUTH + THE EXACT BALANCE + THE PRIVILEGE SEAM: the
> ``resolve_rate(code, date)`` seam [the dated tax-code row is the only
> rate source — the gst calculate endpoint resolves code-carrying lines
> server-side, fail-closed on mismatch/ineffective; audit A10/H-01],
> the EXACT journal balance [schema v1.2.7 — validate_balance's 0.0001
> tolerance is GONE; the FX conversion residue posts as an explicit
> rounding line on 6990 Rounding Difference; audit A17], the
> actor-hierarchy guards on the membership mutations [only an Owner
> assigns/revokes the Owner role, nobody assigns above their own rank;
> audit A09], the membership audit trail [every invite/accept/revoke/
> role-change lands in the immutable log — schema v1.2.7 whitelists
> core.user_organisation for the org derivation; audit A13], the
> per-line GST rate on the tax-invoice PDF [Reg 11; audit A16], the
> settings hygiene trio [base carries NO SECRET_KEY default; testing
> CORS is an explicit localhost list; the dev ALLOWED_HOSTS wildcard
> is gone — audits M-01/L-02/L-05], and the document-sequence
> concurrency proof [M-05]: backend **1496** · web 845 · e2e:full 63/63
> — the THIRTY-FOURTH consecutive sprint with mobile-nav 17/17 +
> translate, no TailwindCSS v4 bug). Prior — P95 Remediated 🟢 (the P94 headline — THE CONTAINED BACKEND
> STACK, COMPLETED: the celery serving pair joined [the beat scheduler —
> the DatabaseScheduler is PINNED by CELERY_BEAT_SCHEDULER in the
> settings and DEPLOYMENT §10 documents worker + beat as the serving
> pair; the P93 compose shipped the worker only, half the documented
> shape], the env anchor deduplication [the P93 api/celery env blocks
> were line-identical copies — x-backend-env now defines them ONCE,
> pinned statically: the raw service blocks carry no literal credential
> lines AND the parsed env resolves to the full contract], restart
> policies [restart: unless-stopped on every service — a crash or host
> reboot no longer leaves the stack down, a deliberate down still
> sticks], and the orchestrator's agent ergonomics [reinit — the down -v
> footgun made deliberate — and db — the psql exec the docs teach — and
> SMOKE_EMAIL/SMOKE_PASSWORD env-overridable credentials], on the
> SURVIVING-STACK re-entry [every P93 baseline number reproduced BEFORE
> any change: pytest 1418 x2 · vitest 845/845 · tsc 0 · eslint 0/0 ·
> ruff 0 tree-wide · mypy 596/823 · the p83 probe 9/9 · the env sweep
> zero-drift · mobile-nav 17/17 — no live product defect; NO Docker
> daemon in the sandbox — the P93 honesty continues]. The fixes (TDD
> RED-first — the NEW standing gate
> tests/security/test_docker_backend_stack_p94.py [5 tests]; the P93
> gate's service-set constant moves with the truth — the
> living-contract convention): the compose gains the beat service [the
> DatabaseScheduler inherited, never overridden], the x-backend-env
> anchor, restart: unless-stopped ×5; the health check sweeps
> ledgersg_beat [5 containers + the API HTTP check; the self-test's
> five-service fixtures]; the orchestrator v2.1.0 gains reinit/db +
> env-driven smoke credentials; the initdb bootstrap guards the schema
> file [the missing mount fails fast] and echoes the both-database
> landing. The orchestrator v2.1.0 agent path: up / health / smoke /
> db test_ledgersg_dev / reinit / down. The corpus manifest MOVES
> [backend 1423 → 1467, badge 2331 → 2375 — the P95 least-privilege
> stack gate's 6 tests + the audit-remediation suite (F5 base-currency,
> PINT-SG identity, RLS fail-closed, the superuser boot guard, the FX
> pair, journal-header immutability, the dereg guard);
> NOTE: the plan's 2328 figure was an arithmetic slip, the manifest's
> own badge_total computes 2331]. No API-surface change; no schema
> change [v1.2.5 stands]. The gate after the change: pytest
> 1467P/0F/0S x2 · vitest 845/845 · tsc 0 · eslint 0/0 · ruff 0
> tree-wide · mypy 596/823 · e2e:full 63/63 · mobile-nav 17/17 +
> translate [the THIRTY-FIRST consecutive sprint, NO TailwindCSS v4
> bug] · the corpus gate 4/4 · the P94 gate 5/5 · the P93 gate 5/5 ·
> the brief gate 4/4 · the schema-doc gate 4/4 · the p83 probe 9/9 ·
> the env sweep zero drift · npm audit 0 + pip-audit 0 · 8 screenshots
> (768-775) pixel-verified. The P95 register: the SECURITY DEFINER
> read functions [still honestly unmotivated — the ninth consecutive
> re-verification] + the standing F-13 remainder [lfs/archive/
> submodule — the third-rail class] + the live Docker build-and-boot
> proof on a daemon-equipped host.)
> **Status (prior)**: P93 Remediated 🟢 (the P93 headline — THE CONTAINED
> BACKEND STACK: the Docker path made whole per the user's
> containerization brief [PostgreSQL + BOTH dev databases + Redis + the
> API + celery, the frontend excluded, agent-facing orchestration], on
> the SURVIVING-STACK re-entry [every P92 baseline number reproduced
> BEFORE any change: pytest 1413 x2 · vitest 845/845 · e2e:full 63/63 ·
> tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy 596/823 · the p83 probe
> 9/9 · the env sweep zero-drift · mobile-nav 17/17 — no live product
> defect; NO Docker daemon in the sandbox, so the verification is the
> standing static/stack gate — the P11 honesty, updated]: the four
> Docker surfaces were one-quarter built — the compose provisioned ONE
> database [test_ledgersg_dev had nowhere to live, the P62
> both-databases doctrine broken on the container path],
> tests/check_docker_health.py was a 29-line single-service stub dying
> with a traceback without a daemon, backend_api_service_docker.sh
> [v1.0.0, 2026-02-27] managed a bare-metal /opt/venv service without
> invoking docker once, and the docs named the route but left it
> unusable end-to-end [AGENTS/CLAUDE with ZERO docker-compose
> mentions]). The fixes (TDD RED-first — the NEW standing gate
> tests/security/test_docker_backend_stack_p93.py [5 tests]): the
> compose mounts docker-initdb/02-test-db.sh [NEW] creating
> test_ledgersg_dev and loading the SAME database_schema.sql into it;
> the NEW .dockerignore keeps the build context clean; the health
> check is a FULL four-service sweep with the designed exit contract
> 0/1/2 [2 = daemonless SKIP, never a traceback] and a --self-test
> mode the gate asserts; the orchestrator is REWRITTEN to the compose
> wrapper it was named to be [v2.0.0: up/down/restart/status/logs/
> health/smoke/help — up runs `docker compose up -d --wait`, smoke
> adds the demo-credential login roundtrip]. THE CONTAINER PATH, for
> P334 (2026-12-30): the contained stack documents the v1.2.108 posture
> (reload guard, stale-volume remedy, framework-excluding census),
> `seed` reads the verify token from the api container log, `test` runs
> from the repo mount; the docker docs carry manifest-driven counts.
> Verified statically only (no Docker daemon in the P333 sandbox).
> agents: `cd apps/backend && ./backend_api_service_docker.sh up &&
> ./backend_api_service_docker.sh health && ./backend_api_service_
> docker.sh smoke` — then plain HTTP against :8000 (the API guide) or
> psql into ledgersg_db; the frontend runs natively per DEPLOYMENT §9.
> The corpus manifest MOVES [backend 1413 → 1418, badge 2321 → 2326].
> No API-surface change; no schema change [v1.2.5 stands]. The gate
> after the change: pytest 1418P/0F/0S x2 · vitest 845/845 · tsc 0 ·
> eslint 0/0 · ruff 0 tree-wide · mypy 596/823 · e2e:full 63/63 ·
> mobile-nav 17/17 + translate [the THIRTIETH consecutive sprint, NO
> TailwindCSS v4 bug] · the corpus gate 4/4 · the stack gate 5/5 · the
> brief gate 4/4 · the schema-doc gate 4/4 · the p83 probe 9/9 · the
> env sweep zero drift · npm audit 0 + pip-audit 0 · 8 screenshots
> (752-759) pixel-verified. The P94 register: the SECURITY DEFINER
> read functions [still honestly unmotivated — the eighth consecutive
> re-verification] + the standing F-13 remainder [lfs/archive/
> submodule — the third-rail class] + the live Docker build-and-boot
> proof on a daemon-equipped host.)
> **Status (prior)**: P92 Remediated 🟢 (the P92 headline — THE STALE-BRIEF
> MISLEADING-LANDING CLOSURE, the corpus gate's allowlist never covered
> the stale half of the class, found live on the SURVIVING-STACK
> re-entry [PG/Redis/both dev servers/venv/node_modules/chromium-1208
> all up, both databases at the full P91 state; every P91 baseline
> number reproduced BEFORE any change: pytest 1409 x2 · vitest 845/845
> · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy 596/823 · the p83
> probe 9/9 · the env sweep zero-drift · mobile-nav 17/17 — no live
> product defect]: the repo-root brief family presented March-2026
> state as CURRENT — AGENT_BRIEF.md [v2.4.0, 2026-03-15: "321 tests /
> 94 API endpoints / 714+ tests"], ACCOMPLISHMENTS.md [the same
> vintage: "Frontend v0.1.2 — 321 Tests / Database v1.0.3 — 30
> Tables"], apps/backend/BACKEND_STATUS.md [2026-02-25: "Phase 1 -
> Core Module (In Progress)"] — and the README's Documentation Map
> actively directed "Coding agents, AI assistants" and "Project
> managers, stakeholders" to them, the PAD directory tree labelling
> them "Progress Tracker"/"Developer Guidelines" with no historical
> marker: any agent landing there read numbers off by thousands [321
> vs 845 web tests; 714+ vs 2321; "Phase 1" vs P92-remediated]. The
> fix per the P64 mark-never-rewrite doctrine: dated ARCHIVED banners
> on all four files [the brief pair + the backend status + the
> never-executed AGENT_BRIEF_UPDATE_PLAN] each pointing at the live
> surfaces [CLAUDE.md + the README status table +
> scripts/status_manifest.json], history preserved verbatim — no other
> line changed — plus the README map rows/tree lines and the PAD tree
> annotated, all pinned by the NEW standing gate
> tests/security/test_no_misleading_briefs_p92.py [4 tests RED-first:
> the banners AND the map annotations — either half regressing fails
> the suite naming the drift]. The corpus manifest MOVES again
> [backend 1409 → 1413, badge 2317 → 2321 — the new gate's 4 tests;
> the six surfaces in the same commit]. No API-surface change; no
> schema change [v1.2.5 stands]. The gate after the change: pytest
> 1413P/0F/0S x2 · vitest 845/845 [unchanged] · tsc 0 · eslint 0/0 ·
> ruff 0 tree-wide · mypy 596/823 [the ratchet holds] · e2e:full
> 63/63 [unchanged] · mobile-nav 17/17 + translate re-proven
> POST-change [the TWENTY-NINTH consecutive sprint, NO TailwindCSS v4
> bug] · the corpus gate 4/4 · the brief gate 4/4 · the schema-doc
> gate 4/4 · the p83 probe 9/9 · the env sweep zero drift · npm audit
> 0 + pip-audit 0 · 8 screenshots (736-743) pixel-verified via the
> canonical pair. The P93 register: the SECURITY DEFINER read
> functions [still honestly unmotivated — re-verified for the SEVENTH
> consecutive sprint: every audit.event_log reference is an .emit
> writer; no endpoint reads the audit log; all membership reads are
> org-scoped RLS reads] + the standing F-13 remainder
> [lfs/archive/submodule — the third-rail class].)
> **Status (prior)**: P91 Remediated 🟢 (the P91 headline — THE SCHEMA-VERSION
> LADDER REPAIR, a genuine product-truth defect the last five sprints
> walked past, found live on the P91 session's FULL-WIPE rebuild: the P89
> sprint added the schema §20 block and stamped the changelog + banner
> v1.2.5 but never moved the P65 version-gate pin — so the schema file's
> header box stayed at "Version: 1.2.4", the version-gate test
> (test_schema_gates_p18.py) ASSERTED 1.2.4 itself [the gate was
> structurally preventing the header from catching up with the changelog
> — green while the ladder was broken], and DEPLOYMENT §13's upgrade
> ladder stopped at v1.2.4: a production host following §13 verbatim had
> NO documented path to the core.email_invitation table [the P89
> invitations feature would 500 on the first invite after upgrade]. The
> fix, TDD RED-first: the version-gate test rewritten to DERIVE the
> expected header version from the file's own changelog [the drift class
> made structurally impossible — the P82 fix-at-source precedent]; RED
> proven (header 1.2.4 vs changelog v1.2.5), the header fixed to 1.2.5,
> GREEN 7/7; §13's ladder gains the v1.2.4 → §20 (v1.2.5) row] + THE
> SCHEMA-DOC-TRUTH STANDING GATE [tests/security/test_no_schema_doc_drift_p91.py
> — 4 tests RED-first, the P84 corpus-truth doctrine applied to the
> schema-count class: DEPLOYMENT §4's verify comment pinned to the DERIVED
> fresh-load count [the prose said 31, the code-block comment said 30 —
> measured live: 31 on a schema-load-only host], §13's ladder pinned to
> the changelog's latest version, the sandbox runbook's §3 verify
> comments + §0 convention 6 pinned to the live counts [the stale
> 30-tables/99-policies pair → the measured 31 objects / 103 policies —
> the P89 §17b policy set had aged the 99 by one sprint], the policy
> count read LIVE from pg_policies] + the runbook's sequential-probe row
> extended with the translate probe [the P91 session's own live race
> observation: the mid-flight interpolation check FAILED under a
> concurrent pytest+vitest load, PASSED sequential with mid-flight 7 —
> the documented shape, one probe the row didn't name]. The environment:
> the FULL-WIPE rebuild (every layer from §2-§11: PG 17 via
> setup_pg_z.sh, roles + both databases + the schema [measured live: 31
> objects / 103 policies on a fresh v1.2.5 load], Redis 7.2.5 +PONG, the
> venv, node_modules, chromium-1208, both dev servers, the canonical
> bootstrap substrate); every P90 baseline number reproduced BEFORE any
> change (pytest 1405 x2 · vitest 845/845 · e2e:full 63/63 · tsc 0 ·
> eslint 0/0 · ruff 0 tree-wide · mypy 596/823 · the p83 probe 9/9 · the
> env sweep zero-drift) — no live product defect. No API-surface change;
> the schema change is truth-restoring only (the header now agrees with
> the changelog + banner; no SQL bytes moved). The corpus manifest MOVES
> this sprint (the first movement since P89): backend 1405 → 1409 [the
> new gate's 4 tests] · badge 2313 → 2317, the six surfaces moved in the
> same commit (the P84 doctrine at a suite-count change). The gate after
> the change: pytest 1409P/0F/0S x2 · vitest 845/845 [unchanged] · tsc 0
> · eslint 0/0 · ruff 0 tree-wide · mypy 596/823 [the ratchet holds] ·
> e2e:full 63/63 [unchanged] · mobile-nav 17/17 + translate re-proven
> POST-change [the TWENTY-EIGHTH consecutive sprint, NO TailwindCSS v4
> bug] · the corpus gate 4/4 [the manifest moved WITH the surfaces] ·
> the schema-doc gate 4/4 · the p83 probe 9/9 · the env sweep zero drift
> · npm audit 0 + pip-audit 0 · 8 screenshots (720-727) pixel-verified
> via the canonical pair. The P92 register: the SECURITY DEFINER read
> functions [still honestly unmotivated — re-verified for the SIXTH
> consecutive sprint: every audit.event_log reference is an .emit
> writer; no endpoint reads the audit log; all membership reads are
> org-scoped RLS reads] + the standing F-13 remainder
> [lfs/archive/submodule — the third-rail class].)
> **Status (prior)**: P90 Remediated 🟢 (the P90 headline — THE E2E
> ROW-SCOPING HARDENING + the dead-var/scaffold/docs-truth HYGIENE
> BATCH: the full-sprint audit's own four finds, all in the
> test/scaffold/docs trees, ZERO product-code changes — the honest shape
> for an audit that found the register honest. The e2e row-scoping
> defect class in e2e/email-invitations.spec.ts [the P89 session's own
> live full-run observation — 62/63 with the revoked-token spec failing
> order-dependently — reproduced deterministically this session with a
> seeded decoy invitation: the unscoped getByText(/no account yet/i)
> strict-mode collision ("resolved to 2 elements", one row per pending
> invitation — any leftover Emailed row from a failed earlier run trips
> it) + the first-row find((i) => i.id) grab that can withdraw the
> WRONG invitation (its own stays unrevoked, the claim goes green, the
> typed-error alert never appears); the fix, per the P74/P47
> run-stability doctrine made structural: every row assertion scoped to
> THIS invitation's row (table.getByRole("row", { name: RegExp(email)
> }), the withdraw CTA scoped to the row) + the API-side find keyed by
> the invitation's email (the serializer exposes it); GREEN proven with
> the decoy STILL PRESENT — 3/3, cruft-insensitivity live] + the
> dead-var closure [the P88/P89 e2e tree's 4 eslint warnings → 0:
> members.spec.ts orgId + its ownerToken cascade, context, memberToken;
> email-invitations.spec.ts emailField — the P69 no-dead-code doctrine's
> e2e-tree extension; behavior-freedom proven live (members.spec 4/4,
> eslint 0/0, tsc 0)] + the backend scaffold ruff drift [conftest.py
> I001 + manage.py W293 x2 → ruff 0 TREE-WIDE (3 findings → 0, all
> cosmetic --fix, the P30 whole-tree posture restored); inertness
> proven by the full pytest re-run] + the docs-truth batch [DEPLOYMENT
> §9's stale "795 vitest tests (97 files)" corrected to the live
> 845/101 (the corpus gate pins §7, not §9 — the blind spot noted, the
> count fixed, no new pin per the P84 doctrine); the sandbox runbook's
> §9 gains TWO rows: the NON-DESTRUCTIVE PG recovery (the P39-class
> half-alive pg/data — the recycle drops the empty housekeeping subdirs
> while BOTH live databases stay intact; recreate pg_notify/
> pg_logical/snapshots/… and restart — walked live this session, both
> DBs recovered at the full P89 state, zero data loss; §2's rm -rf is
> for the genuinely-stale cluster only) + the e2e row-scoping
> convention for future spec authors]. The environment: the
> SURVIVING-DATA recovery path (the recycle wiped the repo/venv/
> node_modules; PG data survived half-alive — recovered non-destructively
> per the new runbook row; Redis + the venv + node_modules +
> chromium-1208 rebuilt per DEPLOYMENT §2-§11; every P89 baseline
> reproduced BEFORE any change: pytest 1405 x2 · vitest 845/845 ·
> e2e:full 63/63 · tsc 0 · eslint 0E/4W · ruff 3 · mypy 596/823 · the
> p83 probe 9/9 · the env sweep zero-drift). No API-surface change; no
> schema change (v1.2.5 stands); NO suite-count change — the corpus
> manifest does not move (the P84 doctrine's exact no-change case:
> 1405 · 845 · 63 = 15+48 · badge 2313). The gate after the change:
> pytest 1405P/0F/0S x2 [unchanged — the scaffold fix inert] · vitest
> 845/845 [unchanged] · tsc 0 · eslint 0/0 [4 warnings → 0] · ruff 0
> tree-wide [3 → 0] · mypy 596/823 [the ratchet holds] · e2e:full 63/63
> [unchanged] · mobile-nav 17/17 + translate re-proven POST-change [the
> TWENTY-SEVENTH consecutive sprint, NO TailwindCSS v4 bug] · the
> corpus-truth gate 4/4 · the p83 probe 9/9 · the env sweep zero drift
> [no new keys — no code path reads a new env var] · npm audit 0 +
> pip-audit 0 · 8 screenshots (704-711) pixel-verified via the
> canonical pair. The P91 register: the SECURITY DEFINER read functions
> [still honestly unmotivated — re-verified for the FIFTH consecutive
> sprint: every audit.event_log reference is an .emit writer; no
> endpoint reads the audit log; all membership reads are org-scoped
> RLS reads] + the standing F-13 remainder [lfs/archive/submodule — the
> third-rail class].)
> **Status (prior)**: P89 Remediated 🟢 (the P89 headline — the EMAIL-TOKEN INVITATIONS
> for unregistered users [the P87 invite model's registered boundary, closed:
> an unregistered email invited to an organisation now receives a
> single-use claim link by email instead of the typed user_not_found
> rejection] + THE N+1 PERF BATCH [the P87 sweep's registered notes: the
> payment-void recompute, the dashboard cash-position, the invoicing
> status counts — all three closed at the service/view seam with
> RED-first query-count gates, the P29 doctrine]): the schema §20
> (database_schema.sql v1.2.5 — core.email_invitation [org_id, email
> lowercased, role_id, token_hash CHAR(64) UNIQUE — the sha256 of the
> single-use capability, the raw token DELIVERED BY EMAIL ONLY, never
> returned to the inviter; invited_by, invited_at, expires_at (+7
> days), accepted_at/accepted_by, revoked_at] + the partial unique
> index [ONE outstanding invitation per (org, email) while unclaimed +
> unrevoked — a claim or a withdraw frees the pair] + the §17b RLS
> policy set [the NULL-context SELECT branch for the auth-namespace
> claim read; org-scoped writes], applied idempotently to both live
> databases) + the model apps/core/models/email_invitation.py
> (managed=False, the unmanaged-mirror discipline; the schema
> conformance gate picks it up) + the service
> apps/core/services/email_invitation_service.py [invite_unregistered —
> the registered-email guard (the caller's dispatch contract), the
> outstanding-duplicate guard (typed invitation_already_sent), the
> email delivery (the console backend in dev — render_to_string +
> the claim link {INVITATION_WEB_URL}/register?email=…&token=…, the
> NEW env knob); claim — the hash lookup + the typed guards
> (invitation_not_found / invitation_revoked / invitation_expired /
> invitation_already_claimed / email_mismatch / already_member) — the
> security model: the claim requires BOTH the token (proof the email
> was received — registration carries no email verification, so
> email-match alone would be claimable by a squatter) AND the
> authenticated user's email matching the invitation's email (the
> identity binding — a leaked link cannot be claimed into a different
> account); the claim creates the UserOrganisation in the ACCEPTED
> state (the token IS the acceptance proof) carrying the P85
> invalidation seam at the grant site; withdraw — revoked_at, the
> inviter's affordance; list_outstanding] + the endpoints [POST
> /api/v1/{org_id}/members/ — THE DISPATCH: an existing user's email
> takes the P87 membership path byte-identical; an unregistered email
> takes the email-token path (201 with the discriminated payload —
> kind=email_invitation; the typed user_not_found code is retired by
> design); GET members/ — the roster envelope gains pending_invitations
> (additive; count stays the membership count); DELETE
> members/invitations/{id}/ — the withdraw surface
> (can_manage_users-gated); POST /api/v1/auth/email-invitations/claim/
> — the claimer's auth-namespace surface (the P87 accept-surface
> constraint: the claimer has no accepted membership yet)] + the N+1
> batch [payment_service.void_payment — the per-document allocation
> SUM replaced by ONE grouped aggregate AFTER the allocation delete
> (the P14/H-1 truth preserved); dashboard_service.calculate_cash_on_hand —
> the per-account 2-aggregate loop replaced by three org-wide
> aggregates (openings/received/made — the active-account + non-voided
> semantics byte-identical); invoicing DocumentSummaryView — the
> per-enum-value COUNT loops replaced by two grouped values()+annotate
> queries + the outstanding SUM pushed into aggregate() (the
> Python-side row-materialisation walk retired) + total_count derived
> from the grouped status counts] + the query-count gates
> tests/integration/test_n1_batch_query_counts_p89.py [3 gates,
> RED-first — the multiplication proven live on the base code: 4
> payment_allocation SELECTs on a 3-document void, 6 payment SELECTs on
> 3 bank accounts, 18 invoicing.document SELECTs on the summary; GREEN
> after the fixes: ≤2 / ≤2 / ≤5] + the frontend surface [the
> use-members.ts additions: EmailInvitationRow + the envelope's
> pending_invitations + useWithdrawInvitation + useClaimInvitation
> (the claim refreshes the org list — the P88 accept convention) + the
> invite's discriminated onSuccess toast; the api-client
> members.invitation + invitations.claim seams; the Members card's
> Emailed rows (the email, the role, the expiry, the No-account-yet
> name, the can_manage_users-gated Withdraw invitation flow with the
> confirm dialog); the register page's invite-link claim journey —
> /register?email=…&token=… prefills the email, the claim fires after
> the registration, the claimed org lands in the switcher, a typed
> claim failure surfaces inline + falls back to the org-creation route;
> the P10/L-7 Suspense boundary on the useSearchParams call] + the e2e
> e2e/email-invitations.spec.ts [3 backend-gated specs: the
> invite-unregistered row -> withdraw; the FULL claim journey — invite
> by API -> the token read from the DELIVERED email (the dev server's
> console-backend log, the real channel, quoted-printable-normalised) ->
> the link -> register -> claim -> the switcher lists the org -> the
> roster shows the ACTIVE member; the revoked-token path -> the typed
> error surfaces on the register page; the members.spec.ts
> typed-user_not_found test REPLACED by the dispatch contract]; the
> 27-test backend batch + 12-test frontend batch RED-first; backend
> 1376 -> 1405 [14 service + 13 endpoint - the retired P87 404 test],
> vitest 831 -> 845 [the hooks batch + the card batch + the
> register-claim batch + the endpoint rows], e2e 60 -> 63 [15 + 48];
> the gate: pytest 1405P x2 · vitest 845/845 (101 files) · tsc 0 ·
> eslint 0 · ruff 0 on touched files · mypy 596/823 [THE RATCHET SHRANK
> 630 -> 596 — the TenantModel.save **kwargs annotation at the source
> retired 30+ no-untyped-call findings tree-wide, the P82 fix-at-source
> precedent] · e2e:full 63/63 · mobile-nav 17/17 + translate re-proven
> POST-change [the TWENTY-SIXTH consecutive sprint, NO TailwindCSS v4
> bug] · the corpus-truth gate 4/4 [1405 · 845 · 63 = 15+48 · badge
> 2313] · the p83 probe 9/9 · the env sweep zero drift [one deliberate
> new pair: DEFAULT_FROM_EMAIL + INVITATION_WEB_URL, both templated] ·
> npm audit 0 + pip-audit 0. The P90 register: the SECURITY DEFINER
> read functions [still honestly unmotivated — no endpoint reads
> audit.event_log; all membership reads are org-scoped RLS reads; the
> P85 rationale holds] + the standing F-13 remainder
> [lfs/archive/submodule — the third-rail class].)
> **Status (prior)**: P88 Remediated 🟢 (the P88 headline — the MEMBERS-MANAGEMENT UI,
> the P87 register's first item: the P87 six endpoints' first frontend
> consumer, plus the ROLES LIST endpoint [the API seam the UI's
> role-dropdowns needed — no roles surface existed; the dev substrate
> carries 5 system roles + per-org Owners] and the TENANT CONTEXTVAR LEAK
> fix [the sprint's own live find: TenantContextMiddleware set
> _current_org_id and NEVER reset it — the contextvar leaked past the
> request into the executing context, and TenantModel.save() auto-fills
> org_id from it, so a tenant row saved with org unset after ANY
> org-scoped request inherited the PREVIOUS request's org — a
> cross-tenant corruption vector, first observed live as the P88
> system-role FK violation; fixed with the token/finally reset, pinned
> RED-first by tests/middleware/test_tenant_context_leak_p88.py]):
> apps/web/src/hooks/use-members.ts [useMembers / useRoles / useInviteMember
> / useChangeMemberRole / useRevokeMember — the org-scoped surface; and
> useMyInvitations / useAcceptInvitation — the auth-surface pair, the
> accept refreshing the org list so the switcher picks the org up] +
> the api-client endpoints seams [members/roles/invitations] +
> settings/components/members-card.tsx [the roster table with the
> Active/Pending state, the permission-gated invite form + role-change
> dialog + revoke confirm — can_manage_users gates every management
> control; the typed errors surface inline] + dashboard/components/
> invitations-card.tsx [the invited member's accept surface — a PENDING
> member cannot reach org-scoped routes, so the card renders on BOTH
> dashboard branches; accepting refreshes the org list] + the
> auth-provider fix [refreshOrganisations now selects the default/first
> org for an org-less user — the accept journey previously left
> currentOrg null] + apps/core/views/members.py RoleListView [GET
> /api/v1/{org_id}/roles/ — the org's own roles + the system roles,
> the {results, count} envelope] + the e2e members.spec.ts [the live
> round-trips: the roster, the typed user_not_found error, the
> invite->pending->withdraw self-cleaning round-trip, and the invited
> user's journey: the dashboard card -> accept -> the switcher lists
> the org -> the Viewer's read-only roster — register/invite/membership
> surfaces only, the p10 doctrine]; backend 1367 -> 1376 [6 roles-endpoint
> + 3 contextvar-leak tests], vitest 800 -> 831 [the use-members batch +
> the members-card + invitations-card + endpoint rows], e2e 56 -> 60
> [15 + 45]; the gate: pytest 1376P x2 · vitest 831/831 · tsc/eslint 0 ·
> ruff 0 on touched files · mypy 630/823 [the ratchet HELD — the new
> files typed clean] · mobile-nav 17/17 + translate re-proven
> POST-change [the TWENTY-FIFTH consecutive sprint, NO TailwindCSS v4
> bug] · the corpus-truth gate 4/4 [1376 · 831 · 60 = 15+45 · badge
> 2267] · 8 screenshots (672-679) pixel-verified via the canonical pair.
> The P89 register: the email-token invitations for unregistered users
> + the SECURITY DEFINER read functions [the SQL sprint] + the N+1
> perf batch [the sweep's registered notes] + the standing F-13
> remainder [lfs/archive/submodule — the third-rail class].)
> **Status (prior)**: P87 Remediated 🟢 (the P87 headline — the MEMBERSHIP-MANAGEMENT
> ENDPOINTS, the P86 deferred register's first item: the invite/accept/revoke/
> role-change surface, re-verified live this session [the P85 mutation-site
> census still held: the only production UserOrganisation writes were the
> org-creation create and the is_default update — the invalidation trio had
> ZERO real consumers, so the registered B-9 window (a revoked member keeping
> access up to the 300s cache TTL) could not be closed by construction]:
> apps/core/services/membership_service.py [invite_member — an existing
> user by email, a PENDING membership with invited_by recorded, the typed
> guards: user_not_found / already_member / role_not_in_org; accept_membership
> — only the invited member, idempotent; revoke_membership — the last-Owner
> guard, THE B-9 closer: the cached-True dies at the revoke site;
> change_member_role — the same guards, every mutation carrying the P85
> invalidate seam] + the six endpoints [the org-scoped members surface:
> GET roster incl. pending / POST invite / PATCH role / DELETE revoke —
> can_manage_users-gated, the NEW CanManageUsers permission class consuming
> the Role model's own flag; the member's own NON-org-scoped auth-surface
> pair: GET auth/invitations/ + POST auth/invitations/{id}/accept/ — the
> verified constraint: a PENDING member cannot reach org-scoped routes, so
> accept must live on the auth namespace] + the MembershipSerializer [the
> roster row with the invitation state]; the two audit finds that rode
> along: the UserOrganisation.is_active double-@property fix [any read was
> a TypeError, verified live; zero consumers pre-P87 — the new serializer
> consumes the fixed property] + the P86 BCRS toggle's aria-describedby
> hint wiring [the P86 plan's own spec, now GREEN: toHaveAccessibleDescription];
> the 34-test batch RED-first [the 17 service-contract tests + the 14
> endpoint tests incl. the live B-9 round-trip: invite -> accept -> the
> org-scoped gate admits -> revoke -> the next lookup is the DB's truth,
> + the 3 is_active property tests]; backend 1333 -> 1367, vitest 799 ->
> 800 [the hint-association spec], e2e 56/56 unchanged [no browser surface
> this sprint — the members UI is the registered P88 item]; the gate:
> pytest 1367P x2 · vitest 800/800 · tsc/eslint 0 · mypy 630/823 [the
> ratchet held — the new files typed clean, zero net growth] · mobile-nav
> 17/17 + translate re-proven POST-change [the TWENTY-FOURTH consecutive
> sprint, NO TailwindCSS v4 bug] · the corpus-truth gate 4/4 [1367 · 800 ·
> 56 = 15+41 · badge 2223]. The P88 register: the members-management UI
> + the email-token invitations for unregistered users + the SECURITY
> DEFINER read functions [the SQL sprint, now motivated by the membership
> surface] + the standing F-13 remainder [lfs/archive/submodule — the
> third-rail class].)
> **Status (prior)**: P86 Remediated 🟢 (the P86 headline — the BCRS UI AFFORDANCE
> pass, audit report 2's F-12 [re-verified live this session: the
> is_bcrs_deposit flag is fully supported API-side — the model, the
> serializers, the GST engine's statutory exemption, the F5 exclusion,
> the quote conversion, the Peppol mapping — and the form's plumbing
> reached the row [the schema default + calculateLineGST + the memo
> deps] but there was ZERO UI affordance: no toggle anywhere; the flag
> was only reachable by API clients]: the per-line BCRS deposit toggle
> in invoice-line-row.tsx [an accessible real checkbox + label + the
> GST-exempt hint; checking it drives the engine's existing exemption —
> the live preview drops the tax slice, 109.00 -> 100.00, reversible];
> the 4-test vitest batch RED-first [the accessible render, the
> unchecked default + normal GST, the checked exemption, the hint] +
> the 3-spec e2e file [the accessible render + the statutory exemption
> round-trip + the keyboard-operable Space toggle, all against the live
> stack]; vitest 795 -> 799, e2e 53 -> 56 [15 always + 41 backend-gated];
> the F-13 hygiene register's SAFE subset executed: the docker/ prune
> [the 13 numbered hugging_face_space_dockerfile_* variants deleted,
> grep-zero-references first — the real 5 kept] + the capture-script
> consolidation [112 per-session scripts pruned, the last 2 sprint pairs
> kept as templates + the ONE canonical arg-driven
> capture-screenshots-session.js / verify-screenshots-session.py pair —
> proven live by this sprint's own 640-647 captures]; F-11 verified
> already-fixed [the README Quick Start sequences role/DB creation —
> the audit's fix landed earlier]; the git-lfs / archive-branch /
> skills-submodule items REGISTERED as the standing remainder with the
> third-rail rationale [a history rewrite on a live public main]. The
> suite: backend 1333 unchanged [no backend byte], vitest 799/799,
> e2e:full 56/56, mobile-nav 17/17 + translate — the TWENTY-THIRD
> consecutive sprint, NO TailwindCSS v4 bug [re-proven POST-change].
> The P85 headline (the prior sprint, preserved): the MEMBERSHIP-CACHE
> INVALIDATION pass, audit report 2's F-07 cache seam [re-verified live
> this session: the tenant-context middleware cached POSITIVE membership
> 300s with NO invalidation surface anywhere — the registered B-9
> revocation window, a revoked member keeping access up to the TTL;
> verified: the only production UserOrganisation mutations are the
> org-creation create and the default-flag update; there is no
> invite/revoke/role-change surface yet — the audit's invalidation fix
> had nothing to hook]: the library seam common/membership_cache.py
> [verify_membership — the middleware's own dance lifted out, the
> positive-only caching preserved] + the invalidation trio [invalidate /
> invalidate_user / invalidate_org — RED-first: the 5-test batch pins
> the cached-True-survives-delete defect as the pre-fix behavior, then
> the fixed contract; the Redis SCAN walk is prefix-normalized against
> Django's :1: version+db key prefix — probed live] + the org-creation
> site carries the seam [a grant also invalidates — belt-and-braces] +
> the middleware delegates; the F-07 doc seam closed: the README
> multi-tenancy row scoped to its real semantics [RLS defends against
> app query bugs; the app role itself is trusted — the registered
> architectural limit]; the F-09 claim reworded: the PAD §5 wording
> now states the true invariant [no persistent token storage; the
> refresh token never handled by JS] instead of the overbroad "Browser
> JavaScript must NEVER have access to JWT tokens"; the pyproject
> classifier kept at 5 - Production/Stable [the honest one, the
> rationale documented]; the SECURITY DEFINER read functions stay
> registered for a later SQL sprint [building them now, with no revoke
> surface to defend against, is speculative surface area]. The suite
> 1328 → 1333 [+5]. The P84 headline (the prior sprint, preserved): the CORPUS-TRUTH pass,
> audit report 2's F-06 [re-verified across the corpus this session:
> the status bodies had drifted behind the headers — README 2,096 vs
> the live 2,176; the 1270/1279 backend rows vs the live 1,328; the
> 779/48 frontend row vs the live 795/53; the PAD 2,026 table vs the
> live 2,176]: the standing corpus-truth gate —
> tests/security/test_no_status_corpus_drift_p84.py (4 tests, RED
> while the surfaces were stale → GREEN after the corrections) +
> scripts/status_manifest.json (the single source: backend 1328 · web
> 795 · e2e 53 [15+38] · badge 2176) + scripts/status_block.py (the
> generator) — the six CURRENT-status surfaces + the README badge are
> PINNED to the manifest, so a future suite-count change without a
> manifest bump fails the suite: the "headers current, bodies stale"
> drift class is structurally impossible now. The sprint's LIVE FINDING
> (caught by the fresh-session baseline re-run, executed RED): the P83
> overdue-sweep test's date-line window defect — the fixtures used
> date.today() [server-local, UTC+8] while the task filters
> timezone.now().date() [UTC]; between 16:00 UTC and midnight UTC the
> two disagree, so the test's truth depended on the wall-clock hour —
> fixed by deriving every fixture date from the task's own clock; the
> full suite is date-line-independent now. The suite 1324 → 1328 [+4
> the gate's own]. The P83 headline (the prior sprint, preserved): the LIVE-E2E-IN-CI pass,
> audit report 2's F-05 [re-verified against ci.yml this session: the
> e2e job ran the no-backend subset only — 15P/38S — while the 53-spec
> live suite never ran on any push]: the new e2e-live CI lane owns the
> FULL live stack [PG 16 + Redis 7 service containers, the SQL-First
> schema into ledgersg_dev, the framework tables, the Django backend on
> :8000, the canonical bootstrap substrate, E2E_API_URL + --workers=1
> — the serial contract restated at the invocation], wired into the
> ci-summary needs so the lane gates the pipeline's overall status;
> guarded by scripts/p83-probe-ci-live-e2e.py [9/9, the p63/p72f3
> YAML-walk idiom]; the overdue-sweep unit batch closes F-10's residue
> [mark_overdue_documents_task itself had zero direct tests — 4 new
> tests: past-due flips OVERDUE, future-dated stays, DRAFT untouched,
> org iteration + the return shape]; the claim-precision fixes [the
> security badge scoped to the closed findings register, the WCAG
> bullet AA, the Quick Start's host-agnostic verification]; the suite
> 1320 → 1324 [+4, all RED-first]. The P82 headline (the prior
> sprint, preserved): the FX POSTING-BASIS
> pass, the P81 deferred register's first item [audit report 2's F-04,
> re-verified at every seam this session]: the orphaned core.exchange_rate
> table's FIRST consumer [apps/core/services/exchange_rate_service.py —
> SGD=1.0 by definition, the latest at-or-before row per the IRAS
> consistent-source doctrine, FAIL-CLOSED on a missing rate: a typed 400
> naming currency+date, never the silent 1.0 that mixed currencies in the
> trial balance]; post_invoice resolves the rate at the document date and
> stamps the document's exchange_rate + base_* totals + every line's
> base_* amounts; every journal line now carries currency/exchange_rate/
> base_debit/base_credit and the entry BALANCES IN BOTH DIMENSIONS; the
> payment seam recognizes the REALIZED difference [the AR leg settles at
> the invoice's booked base, the cash leg at the payment rate — the
> difference lands in fx_gain_loss + posts to the seeded 7500 FX Gain /
> 8100 FX Loss accounts; recognition only against POSTED documents — an
> unposted document has no booked basis, the P48 semantics preserved];
> SGD x SGD is byte-identical inertness; the suite 1306 → 1320 [+14];
> BONUS: typing the exception base constructors shrank the mypy ratchet
> 819 → 631 [a 192-error tree-wide shrink — the no-untyped-call class
> eliminated at its root]. The P81 story (the prior sprint, preserved):
> the STORECOVE
> CONTRACT-TRUTH pass, the execution vehicle for the two external audit
> reports: the adapter's invented payload [type/format/content/encoding +
> recipient/sender — none of it in Storecove's OpenAPI v2.0.1] rewritten
> to the real DocumentSubmission [documentType + base64 rawDocumentData +
> mandatory legalEntityId + routing.eIdentifiers + the retry-safe
> idempotencyGuid]; the premature DELIVERED-on-201 closed [TRANSMITTING
> after acceptance; DELIVERED only from a confirmed status check] + the
> never-scheduled polls seeded [scripts/seed_beat_tasks.py — three
> housekeeping PeriodicTasks, idempotent]; the credit-note type-truth at
> the AP boundary [CreditNote, not hardcoded Invoice]; the 404-auth
> misread closed; PLUS the audit report 1 items: TenantModel.save()'s
> org guard [confirmed-live: RelatedObjectDoesNotExist executed pre-fix]
> now reads the raw org_id column, the AuditEventLog model's
> on_delete=CASCADE aligned to the no-FK DDL truth [DO_NOTHING], the
> Contact.contact_type model default the DB CHECK demands [CUSTOMER];
> the suite 1286 → 1302 [+16]; the docs drift the audits verified
> corrected [badge 2150, WCAG AA, Quick Start sequenced, backend README
> v1.2.4/NUMERIC(19,4), classifier Production/Stable]; the audit-report
> verification register is the P81 report's annex — every R1/R2 finding
> dispositioned with evidence. **The P80 story (the prior sprint,
> preserved):** the CANONICAL-CONTACT
> BACKFILL pass: the RESET-OK line's own documented contract — "names the
> full canonical world … 4 contact(s)" — was broken on pre-e2e hosts [the
> three e2e marker contacts are minted by the specs' beforeAll; the reset
> gate asserted the set one-sidedly: strays rejected, missing markers
> ignored; executed RED: the fresh host printed "3 contact(s)"]; the fix
> is the markers' own doctrine — the reset gate find-or-creates the
> missing marker rows before counting [name + contact_type=CUSTOMER +
> is_customer; the DB's contact_contact_type_check forbids blank, the
> model's CharField does not — a live constraint the first draft hit],
> making the line byte-identical on every host state; e2e:full 53/53
> re-proven; the trilogy probes PASS; PLUS the session's deliverable:
> the sandbox-setup runbook skill file
> docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md [the
> validated rebuild path, Agent-Skills-spec compliant] pinned by the
> standing truth gate test_sandbox_runbook_truth_p80.py [5 tests: the
> DB name, the app-role password, LOG_DIR, the entry points, the
> suite-count floor — TDD-proven RED-first]; the suite 1281 → 1286;
> the web suite 795/795 unchanged [inertness]; the mobile-nav verdict
> holds for the SEVENTEENTH consecutive sprint — NO TailwindCSS v4 bug)
> **The P79 story (the prior sprint, preserved):** the DEAD-TEST-RUNNER
> pass: common/test_runner.py's SchemaTestRunner, wired by TEST_RUNNER in
> config/settings/testing.py and documented in AGENTS.md as a working
> "Alternative" to pytest, had ZERO live consumers [pytest never
> instantiates it — conftest's django_db_setup is `pass`] and was BROKEN
> BY CONSTRUCTION — it loaded the schema, then super() tried to re-create
> the same test DB: the DuplicateDatabase destroy prompt [executed RED:
> EOFError exit 1 on any real DB test], and a "yes" at the prompt
> DROPPED the §4-pre-initialised DB empty AFTER the runner's own load;
> the P71 dead-code class, missed by the P71 sweep; DELETED with its
> settings key + the AGENTS.md block, and pinned by the standing gate
> tests/security/test_no_dead_test_runner_p79.py [no runner subclass, no
> TEST_RUNNER assignment] — the suite 1279 → 1281 [+2 the gate], the
> mypy ratchet shrinks 823 → 822/823 [the runner carried 1 error]; zero
> production files touched — the web suite 795/795 x2 unchanged
> [inertness]; e2e:full 53/53; the mobile-nav verdict holds for the
> SIXTEENTH consecutive sprint — NO TailwindCSS v4 bug)
> **The P78 story (the prior sprint, preserved):** the AUDIT-ORPHAN
> pass: the GC's own TRIGGER-WRITTEN audit rows escaped every
> collection — the audit trail is written by DB triggers
> [audit.log_change() on 8 org-scoped tables], the Django collector
> plans its audit-row cascade BEFORE the triggers write the
> collection's own DELETE records, and the table carries no FK by
> design — so the escapees accumulated forever [executed RED: a fresh
> p52 universe's collection RAISED the orphan count 2005 → 2670; the
> measured standing pile: 4000 rows = 72% of the table], while the
> GC's docstring claimed "audit rows" collected — false in fact;
> the GC now SWEEPS every dead-org event_log row after its deletes
> [its own escapees + the accumulated pile; the demo org's canonical
> history untouched; GREEN: 4000 collected → 0, the demo org's 1045
> rows retained] + the gate ASSERTS zero audit orphans + the RESET OK
> line gained the "audit orphan(s) 0" segment + the --gate-only flag
> proves the FAIL path [planted orphan → exit 1 naming the problem;
> the sweep then heals it] + the p55 regex parses the new AND every
> historical shape [one word-order bug in the first draft caught by
> the probe itself — the TDD loop working as designed]; zero
> production files touched — backend 1279P/0S x2 + web 795/795 x2
> unchanged [the inertness proofs]; e2e:full 53/53 + the post-e2e
> reset leaving 0 orphans; the mobile-nav verdict holds for the
> FIFTEENTH consecutive sprint — NO TailwindCSS v4 bug; the CI
> pipeline green on 75ef0b08)
> **The P77 story (the prior sprint, preserved):** the CANONICAL-PROFILE
 the canonical contact's documented "truthful profile" [the bootstrap's P50 mint: uen 519234567K · gst_reg_number M9123456X · peppol_id 0195:519234567K · email billing@demotrading.example.sg · blank phone/address/postal] is now RESTORED by the compactor on every reset and ASSERTED by the gate — two minters had disagreed on the row [the bootstrap's mint vs the p11 e2e helper's unconditional PATCH of its own round-trip vector — the edit-dialog prefill surface under test, staying BY DESIGN], and the pre-P77 gate asserted the contact NAME SET only: executed RED — RESET OK printed while the row carried p11's uen T08LL1234A, false in fact on the profile surface; the fix rides the P75 "Demo Operating" precedent in the RESET layer: the restore is idempotent, the gate's VERIFY FAIL names the drifted fields, and the p11-mutate → reset-restore round trip is psql-verified; the reset heals what it can, the gate catches what it can't; zero production files touched — backend 1279P/0S x2 + web 795/795 x2 unchanged [the inertness proofs]; e2e:full 53/53 from the remediated reset + the post-e2e reset restoring the profile; the mobile-nav verdict holds for the FOURTEENTH consecutive sprint — NO TailwindCSS v4 bug; the CI pipeline green on all three P76-era pushes)
> **The P76 story (the prior sprint, preserved):** the E2E MINT-CONVENTION pass — the p10 e2e spec's self-serve register mint moved to the probe convention domain [GC-collectable by construction] + the GC's THIRD criterion for the accumulated pre-P76 universes [the e2e-p10- prefix + @ledgersg.sg pair — never the bare domain, the demo account's own; FOUR accumulated universes collected] + the canonical CONTACT world [the compactor collects stray "E2E"-prefixed contacts nothing references — RESTRICT-aware; the reset gate asserts the canonical four; executed RED: a stray contact survived every RESET OK uncounted] + the p55 regex tolerating every historical RESET-OK shape; RESET OK names the full canonical world: 12/0/0/1 bank account/4 contacts/1417.00; the backend tree untouched [1279P/0S x2] + the web source tree untouched [795/795 x2 — the one web diff is the e2e spec's mint address] — the inertness proofs; the mobile-nav verdict holds for the THIRTEENTH consecutive sprint — NO TailwindCSS v4 bug)
> **Status**: P76 Remediated 🟢 (the P76 headline — the E2E MINT-CONVENTION pass: the p10 e2e spec's self-serve register mint moved to the probe convention domain [e2e-p10-<stamp>@ledgersg.example.sg — GC-collectable by construction; the register endpoint has no domain restriction, the journey unchanged] + the GC's THIRD criterion for the accumulated pre-P76 universes [the e2e-p10- prefix + @ledgersg.sg pair — never the bare domain, the demo account's own; verified live: FOUR accumulated "E2E P10 Org" universes, each ~125 rows, stood through every reset while the line printed "probe set 0/0" — collected this session] + the canonical CONTACT world [the compactor collects stray "E2E"-prefixed contacts nothing references — RESTRICT-aware; the reset gate asserts the canonical four: the bootstrap's "Demo Trading Pte Ltd" + the three e2e markers; executed RED: a stray "E2E-STRAY" contact survived every RESET OK uncounted] + the p55 probe's RESET-OK regex tolerating every historical shape; RESET OK names the full canonical world: 12 documents · 0 payments · 0 bank transactions · 1 bank account(s) · 4 contact(s) · probe set 0/0 · aged 1417.00; the backend tree untouched [1279P/0S x2] + the web source tree untouched [795/795 x2 — the one web diff is the e2e spec's mint address] — the inertness proofs; the mobile-nav verdict holds for the THIRTEENTH consecutive sprint — NO TailwindCSS v4 bug; the CI pipeline green on all three P75-era pushes)
> **The P75 story (the prior sprint, preserved):** the SCRATCH-SUBSTRATE COMPLETENESS pass — the rls_smoke's GC-invisible mint domain closed [it now mints @ledgersg.example.sg; the GC also collects the accumulated pre-P75 universes via the rls_smoke_-prefix criterion] + the GC's delete order made explicit [payments -> bank accounts -> org cascade] + the canonical 'Demo Operating' bank account [the p47/p48 probes' bank-account dependency is documented canonical state] + the compactor's non-canonical bank-account collection + the reset gate's one-canonical-account assertion; the backend tree untouched [1279P/0S x2] + the web tree untouched [795/795 x2] — the inertness proofs; the mobile-nav verdict holds for the TWELFTH consecutive sprint — NO TailwindCSS v4 bug; the CI pipeline green on all three P74 pushes)
> **The P74 story and earlier (preserved):** see the sprint-patterns sections — the P75 detail is preserved in the README P75 milestone and docs/REMEDIATION_2026-12-01_P75_REPORT.md 🟢 (the P75 headline — the SCRATCH-SUBSTRATE COMPLETENESS pass: the rls_smoke's GC-invisible mint domain closed [it now mints @ledgersg.example.sg; the GC also collects the accumulated pre-P75 universes via the rls_smoke_-prefix criterion — verified live: an RLS Smoke Org survived every reset while the gate printed probe set 0/0] + the GC's delete order made explicit [payments -> bank accounts -> org cascade — the RESTRICT/PROTECT web, hit live: ProtectedError then RestrictedError on the first two attempts] + the canonical 'Demo Operating' bank account [the bootstrap's new step 3b mints it; the p47/p48 probes' bank-account dependency is documented canonical state, previously satisfied only by un-reset e2e mints — executed RED: both probes exit 1 on a bank-account-free substrate] + the compactor's non-canonical bank-account collection + the reset gate's one-canonical-account assertion [RESET OK names the full canonical world: 12 documents · 0 payments · 0 bank transactions · 1 bank account(s) · probe set 0/0 · aged 1417.00]; the backend tree untouched [1279P/0S x2] + the web tree untouched [795/795 x2] — the inertness proofs; the mobile-nav verdict holds for the TWELFTH consecutive sprint — NO TailwindCSS v4 bug; the CI pipeline green on all three P74 pushes)
> **The P74 story (the prior sprint, preserved):** the E2E RUN-STABILITY pass — the E2E RUN-STABILITY pass: the banking statement-import spec's substrate-state strict-mode flake closed [the bare role locator resolved to TWO "Import Statement" buttons on an empty-transactions substrate — the header CTA + the empty-state card's own button; scoped to the header CTA, GREEN on the same substrate + the full e2e:full 53/53 from a TRUE canonical reset] + the substrate compactor's bank-transaction collection gap closed [imported statements survived every RESET OK — the gate now asserts bank transactions = 0, the RESET OK line names the count, the p53/p55/p46 probes re-PASS]; the backend tree untouched [1279P/0S x2 — the inertness proof]; vitest 795/795 + tsc/eslint 0 unchanged; the mobile-nav verdict holds for the ELEVENTH consecutive sprint — NO TailwindCSS v4 bug; the CI pipeline green on all four post-P72 pushes)
> **The P73 story (the prior sprint, preserved):** the WEB DEAD-SURFACE pass — the WEB DEAD-SURFACE pass: the five create-next-app scaffold SVGs in apps/web/public/ [file.svg, globe.svg, next.svg, vercel.svg, window.svg — ZERO references anywhere in the tracked tree] deleted RED-first + the no-dead-public-assets standing gate src/__tests__/no-dead-public-assets.test.ts [the static-asset seam no prior gate walked: the P68/P69 gates walk src/, the P72 gate walks the backend manifest — RED the 5-file register -> GREEN 4/4; the public/ folder leaves the tree entirely, the build + prod-CSP 5/5 + e2e 53/53 all green without it]; the web manifest's own no-dead-dependencies standing gate src/__tests__/no-dead-dependencies.test.ts [the P69 hand-walk institutionalized — 39/39 alive, the convention map + the synthetic-manifest self-tests + a live injection drill: a fake dep flagged RED then reverted byte-identical]; the DEPLOYMENT §9 truth pass [the frontend-gates line had sat four sprints stale at 779/92 — brought to the measured 795/97]; vitest 786/786 (95 files) -> 795/795 (97 files) [+9 the two gates; two consecutive runs + the coverage ratchet exit 0]; the backend tree UNTOUCHED by the sprint [1279P/0S x2 unchanged — the inertness proof]; the CI pipeline GREEN and STABLE on all three post-P72 pushes, read live from the public GitHub API; the mobile-nav verdict holds for the TENTH consecutive sprint — NO TailwindCSS v4 bug [the 17/17 standalone audit incl. the v4 space-y trap check + the translate probe PASS + the e2e mobile-nav specs + the CI shape 15P/38S]; the schema drift re-check zero [99 policies]; npm audit 0 + --omit=dev 0 + pip-audit 0; the .env.example sweep holds)
> **The P72 story (the prior sprint, preserved):** the CI-HEALTH + DEAD-MANIFEST pass — the CI pipeline's own RED status closed (the e2e runner pinned ubuntu-24.04 + a bounded retry; the security-scan auditor swapped safety -> pip-audit — the safety self-defeating catch-22 retired) + THREE never-referenced production pins deleted RED-first + the no-dead-dependencies standing gate tests/security/test_no_dead_dependencies_p72.py (pydantic==2.12.5, structlog==25.5.0, argon2-cffi==25.1.0 — RED the register -> GREEN 9/9; the dev-chain closed: pre-commit retired, the explicit pyyaml==6.0.4 pin); the suite 1270P/0S -> 1279P/0S; the mypy ratchet 823/823 unchanged

---

## 📋 Table of Contents

1. [Executive Summary](#-executive-summary)
2. [Project Architecture](#-project-architecture)
3. [Backend Deep Dive](#-backend-deep-dive)
4. [Frontend Deep Dive](#-frontend-deep-dive)
5. [Database Architecture](#-database-architecture)
6. [IRAS Compliance & GST](#-iras-compliance--gst)
7. [Security Architecture](#-security-architecture)
8. [Testing Strategy](#-testing-strategy)
9. [Development Guidelines](#-development-guidelines)
10. [Troubleshooting](#-troubleshooting)

---

## 🎯 Executive Summary

**LedgerSG** is a production-grade, double-entry accounting platform purpose-built for Singapore SMBs. It transforms IRAS compliance from a burden into a seamless, automated experience while delivering a distinctive "Illuminated Carbon" neo-brutalist user interface.

### Current Status

| Component | Version | Status | Key Metrics |
|-----------|---------|--------|-------------|
| **Frontend** | v0.4.1 | ✅ Ready | 16 pages, 1565 unit + 96 e2e tests (22 always + 74 backend-gated; the live suite 96/96 green incl. the fresh-DB first-run proof — re-proven P26 with the self-stocked fodder spec + the P142 passwordless alternate submit (the login page's 'Use a passkey instead' path: the email-only begin, the no-enumeration decoys, the typed refusals' actionable copy, the API-less honest copy) + the P143 passwordless journey (the register's head: the CDP virtual-authenticator ceremony through the real UI — register → logout → the email-only alternate submit → the assertion → the honored-redirect landing → the teardown restore) + the P143 forced-reset journey (the P141-registered dedicated-pair + corpus-minted shape: the corpus-equipped backend restart → the corpus-hit first login completes → the typed refusal's escalation copy → the forgot-password cure → the new-password login) + the P40 credit-notes journey + the P41 converted-link journey + the P107 breach-clock chip walk + the P139 passkey journey + the P140 MFA/TOTP journey: the enroll → the recovery-code fallback login → the anti-replay-safe totp login → the password re-auth'd disable teardown), typecheck clean, whole-tree eslint 0 errors, axe-clean login flow, cross-reload session persistence, real invoices list/detail + ledger + settings pages, working void dialog + real error messages + PDF/InvoiceNow actions, real reports + quotes pages, organisation creation + full payment workflow + truthful dashboard (P5–P9), registration + contacts + the contact-picker invoice form + the GST F5 lifecycle + bank edit/deactivate + fiscal open + change password + InvoiceNow settings (P10), the truthful edit-dialog prefill + F5 box labels + dashboard GST/chart/prefix truth + permission-gated row actions + dev-only CSP unsafe (P11), the server-side paginated ledger (P24), the pagination a11y/truth hardening (P25), the frontend pagination wiring on every list surface (P26), the pagination state-machine truth (P27), the send-affordance truth (the email Send button's type + status gates + the type-true toast + the Quote-To label) (P42), the route-is-not-the-type truth (the response-derived document-detail branch) (P43), the visible-list-is-the-allocator truth (the receive-payment form's URL-prefill allocation guard) (P44), the follow-through truth (the credit-note creation UI — the Issue-credit-note CTA, the locked-contact form, the remaining-creditable display, and the additive related_document_id filter) (P45), the green-gate-over-a-broken-state truth (the e2e marker-reuse contract fixed + provable by its own probe; the marker lookups keyed on a field the documents list never returns) + the credit-line pre-copy (the opt-in Copy-lines button, the normalized mapping, the disabled-after-copy contract) (P46) |
| **Backend** | v1.0.0 | ✅ Suite Fully Green | 90+ endpoints, **6110 tests passing, 0 failed, 0 skipped** (the count's canonical statement lives in the header block above — the corpus-truth gate that pins every count line to the measured suite is the P84 registered item), HttpOnly refresh-cookie auth, real InvoiceNow + accounting truth (credit notes post reversed entries and net in F5 — P11/C-1), per-status transition permissions + active custom exception handler, real financial reports + aged AR/AP + quote lifecycle + the P9 banking/onboarding contracts (P5–P9), GST F5 review/amend + fiscal-period open + UEN 400s + the 429 rate-limit contract (P10), production settings that boot (builtin cache + LOG_DIR) + typed org-settings PATCH + UUID routing 404s + audit-trail context (P11); the exception-handler rollback + IRAS 2dp GST quantum + typed ImmutabilityError + InvoiceNow 404s + reversal atomicity + timezone-aware dates + copy-on-write settings (P13), the server-side list pagination on every core list surface (P24), the pagination contract hardening — the int8 offset cap + the offset-requires-limit 400s + the transactions test coverage (P25), the Peppol transmission-log pagination contract (P26), the SQL-level push-down for the service-driven lists (P28), the detail-view N+1 closure (P29), the B904 exception-chaining closure — 62 from-exc + 4 from-None, byte-identical responses, __cause__ gates (P31), the dead-code/shadow/suppress closure (the 3 dead service-seam bindings, the F402 status shadow, the journal renames, the SIM105 suppressions; production ruff 211 → 148) + the tests-tree residual closure (the conftest fixture placement + the mechanical remainder; tests 158 → 73) + the extended closed-class ratchet (P32), the currency-truth closure (P33), the credit-note Peppol truth (the full PINT-SG credit note + the type-aware validator dispatch + the three-namespace XSD restructure — the validation layer now real for both paths) + the ISO-4217 currency-input vocabulary (P34), the Peppol business-rule truth (the Schematron layer wired above the now-real XSD — the BR-SG-06 amount-currencyID consistency rule, the fail-closed load posture) + the transmission failure-path truth (the shape-tolerant error join — VALIDATION_ERROR with the real messages, never an INTERNAL_ERROR TypeError) (P35), the Peppol arithmetic truth (the BR-CO calculation rules wired into the Schematron layer with the per-line rounding-sound bound — a document whose totals disagree with its own lines no longer validates clean) + the tax-currency truth (the TaxCurrencyCode hardcode retired — omitted when equal) + the Percent truth (the Decimal-formatted rate) (P36), the credit-note reference truth (the BillingReference wiring + BR-SG-07 + the PDF presentation + the cbc:Note reason note) (P37), the credit-note InvoiceNow workflow gates + the Celery web-process wiring (P38), the emailed-PDF credit-note gates + the email presentation truth (P39) |
| **Database** | v1.2.105 | ✅ Complete | 7 schemas + token blacklist, RLS complete on every tenant table (§17 + §21), 47 domain tables + 1 view (158 policies — the P285 RLS purge rung + the P286 registered-rung family: the six auth-table DELETE REVOKEs, the one-default partial unique index, journal.entry's RESTRICT FK; the census gate 48/158 holds on both databases) + §15c framework tables (incl. the ENABLE_ADMIN opt-in set), NUMERIC(19,4) money |
| **Accounting** | v1.0.0 | ✅ Verified | 3/3 Workflows (void reversal restored 2026-11-21) |
| **Security** | v1.3.0 | ✅ P0 Hardened + P4 Cookie Auth + P7 API gates | Token rotation+blacklist, SECRET_KEY gate, ratelimit default-on (settings-driven login knobs), HttpOnly refresh cookie + `session_hint` evidence gate, per-status document permissions, manager-gated settings PATCHes |
| **API Contracts** | v1.3.0 | ✅ Standardized | {results, count} lists; auth contract aligned to tests 2026-11-21; error envelope {error:{code,message,details}} active in DRF (P7/F-19); the additive `?limit=&offset=` pagination with next/previous + total-count (P24) |

### Latest Milestone: P297 — The Mirror's Own Truth (the PR pair's verified verdicts + the fresh load's own posture) ✅ — 2026-12-23 (session 600)

The owner's z-mirror PR pair validated EMPIRICALLY — every claim tested, not just read (the plan: `docs/REMEDIATION_PLAN_2026-12-23_P297.md`). Wave A: the doc-truth tail — the PAD status-header badge cell's own drift (the P296 re-pin's half-updated line: counts flipped, badge left at 6565) fixed + the p233/g7 pin (the At-P badge token in BOTH PAD copies must equal the manifest — the LAST unpinned count surface killed at its source) + the Key Metrics header neutralized. Wave B: the mirror's own truth — PR-2's ALTER DEFAULT PRIVILEGES mechanism DISPROVEN by the fresh-load probe (the blanket GRANT ON ALL TABLES at ~5203 covers every existing table — zero tables missing SELECT on a fresh load; the observed mirror gap was its own volume's posture-restore over-revoke; the owner's grant kept, the ~20-tables follow-up dropped), PR-1's Category B root-caused to the api container's inherited DB_USER=ledgersg_app (the same file errors as the app role, passes 7/7 as the canonical superuser — the tenant_context fixture NOT adopted), Category C not reproducible at the pinned ruff (10/10); the verdicts appended to both PR docs + the procedure doc's pitfall rows re-classified — the code-fixable set is EMPTY, the green-matrix path is the FULL §8 invocation. Wave C: the compile engine's honest skip — the mirror's Category H closure (the guarded dynamic import degrades the engine-dependent assertions to a NAMED skip where the engine cannot load, never a file-level error; the vitest-4 API probes recorded; the per-it registration loop + the guard-shape pins + the rename drill the behavioral proof). A NO-RUNG wave — v1.2.101 HOLDS; the census HOLDS 48/158. Backend 5112 → 5113; vitest 1390 → 1392 (169 files holds); e2e holds 86 (the 64th consecutive mobile-nav no-Tailwind-v4-bug proof); badge 6588 → 6591.

### Prior Milestone: P296 — The Seam's Own Completeness (the named violation + the resolution chain's one convention) ✅ — 2026-12-23 (session 598)

The P295 changeset's standing self-audit (0 Critical + 0 High +
2 Medium + 5 Low, every finding personally verified at source) — a
NO-RUNG wave (v1.2.101 holds; the plan:
`docs/REMEDIATION_PLAN_2026-12-23_P296.md`). Wave A: the corpus
tail's own tail — the break-glass END-banner pin's incidental-pass
repair (the P295 re-pin flipped the head literal but left the tail
asserting v1.2.100, which passed incidentally through the tail
window) + the AGENTS 170→169 surviving site + the z-sandbox
skill's stale 5019. Wave B: the emit catch's own name — the P219
doctrine on both retention recovery arms: only the NAMED violation
(`uq_event_log_recovery_completes`, sqlstate 23505) is the
idempotent ok; every other integrity failure is the audit-outage
class (b1a–d + b2/b2b/b2c + b3/b3b/b3c, the narrowing invariant
pinned on both arms — a 23505 from a DIFFERENT constraint refuses
honestly). Wave C: the resolution chain's one convention (the
L-1b doctrine completed) — the dual-tolerant, is_file-validated
chain across every seam: the 12 loop-shape `_psql` members + the
4 `_resolve` members + the SHARED stamper + the 4 sandbox-join
members; a directory-shaped PG_BIN resolves the join, a directory
lacking psql ends in the typed refusal — never a phantom argv[0]
(live-verified: all 17 siblings + the stamper under both
conventions; p243's raw env-honour REGISTERED as the P243
portability contract, l2-pinned the other way). Wave D: the
test-quality tail — the tautological f3b re-aimed at the real
historical token + the extraction guard's typed refusal with its
first pins (d4/d4b).

The census HOLDS 48/158. Backend 5089 → 5112 (+23); vitest holds
1390; e2e holds 86 (the 62nd consecutive mobile-nav
no-TailwindCSS-v4-bug proof: 11/11 live + the compiled contract
inside the capture).

### Prior Milestone: P295 — The Tree's Own Writability (the read-only volume's fixture truth + the register's standing rows) ✅ — 2026-12-23 (session 596)

The P294 changeset's standing self-audit (1 High + 1 Medium + 3 Low)
+ the register's three admissible rows closed (the plan:
`docs/REMEDIATION_PLAN_2026-12-23_P295.md`). Wave A: the tree's own
writability — the H-1 find: the P294 whitenoise-closure session
fixture's unconditional mkdir would have errored EVERY test at setup
on the z-mirror's read-only /repo mount; the testing profile's
STATIC_ROOT rebinds to the host tempdir (pinned by w3). Wave B: the
warnings ratchet's own error arm — a partial-collection summary
("10 passed, 1 error") never measures a green 0 (the classifier
extracted + pinned b1a–b1g); the two stale correction-surface
numbers fixed. Wave C: the applier's own conventions — apply_p294's
_psql adopts the p286/p288 typed shape; the a2 poison test's
setup-side cleanup arm; the live re-check then surfaced the SHARED
stamper's PG_BIN convention clash (L-1b: directory vs binary path —
one invocation chain, two conventions), closed dual-tolerant at the
stamper + the p244-family's _resolve + the p253-family's _psql
(d2c/d2d). Wave D: the v1.2.101 recovery-completion rung — the
register's standing row since P289: the PARTIAL unique index
uq_event_log_recovery_completes on audit.event_log
((new_data ->> 'completes')) WHERE action =
'RETENTION_PURGE_RECOVERED' (the DB-level idempotency for the
retention-purge recovery row; the emit-side IntegrityError catch
converts the losing racer to the idempotent outcome; the b5g
blind-guard interleave pin; the 41 version-family pins re-pinned;
the test volume's 21-orphan residue cleaned + the payment FK
VALIDATED). Wave E: the logout route's own identity gate — the
register's standing row since P293: logout_user gains the
keyword-only caller_id; a foreign-credential presentation answers
the typed refresh_not_owned 401 BEFORE the blacklist and the fence
write, no side effects (e1–e1e). Wave F: the apply family's own
alignment — the register's standing row: scripts/_rung_pre_flight.py
(the p294 gate's verbatim extraction + the gated_databases loop
idiom); the 17 ungated siblings adopt it (live-verified: all 17
answer the typed exit 3 against the v1.2.101 volumes, DDL never
runs); the probe-failure honesty split lands in p278/p280/p281/p282
+ the p264/p265 finals; p253 gains its missing postcondition probe.
The census HOLDS 48/158. Backend 5036 → 5089; vitest holds 1390;
e2e holds 86 (the 60th consecutive mobile-nav
no-TailwindCSS-v4-bug proof: 11/11 live + the compiled contract
inside the capture).

### Prior Milestone: P294 — The Mirror's Own Isolation (the fixture's run-unique UEN + the v1.2.100 payment-retention rung) ✅ — 2026-12-23 (session 594)

The owner's z-mirror feedback (the post-P293 rebuild: census 48/158
+ health green + substrate seeded, the suites red with 3544
organisation_uen_key UniqueViolations on the hardcoded UEN 123456789A
+ 3 CSS-compile failures) drove the wave (the plan:
`docs/REMEDIATION_PLAN_2026-12-23_P294.md`). Wave A: the fixture's
own name — the unique_uen run-unique mint in the shared
test_organisation fixture + the test_api_endpoints twin + the p17
mutability assertion (the mirror's test-isolation prescription closed
at the code level). Wave B: the mirror's own config truths — the
runner header counts re-pinned 157→158 policies + 4292→5036, the
fresh-boot provenance rewrite now honestly reads mirror-initdb,
TEST_PG_HOST exported beside the loopback forwarder, the CSS-compile
test hardened to runtime module resolution + the node environment,
the playwright junit reporter joins the evidence contract. Wave C:
the refresh route's own gate (the P293 audit's F-1): the
non-canonical user_id claim refused TYPED at the route boundary
before any DB read; the bool-sid fold; the user_key one-shape
alignment; the stamper's --applied-by shape-check. Wave D: the
v1.2.100 payment-retention rung — banking.payment's org FK
CASCADE → RESTRICT (report 5's L-01 open half, the v1.2.98
journal.entry precedent; apply_p294_rung.py + the rc==3 trio
alignment p244/p249/p251). The census HOLDS 48/158. Backend
5019 → 5036; vitest 1389 → 1390; e2e 89 holds (the 59th consecutive
mobile-nav no-TailwindCSS-v4-bug proof: 11/11 live + the compiled
contract).

### Prior Milestone: P293 — The Seam's Own Completeness (the argv's dangling flag + the fence's own evidence) ✅ — 2026-12-22 (session 592)

The P292 changeset's standing self-audit closed (the plan:
`docs/REMEDIATION_PLAN_2026-12-22_P293.md`; 3 Medium, 9 Low, 8 Info
— zero Critical/High; the headline finds empirically reproduced: the
dangling-argv IndexError twice, the non-canonical version shapes
through the real guard, the twin-sibling debris split, the
falsy-user_id/long-sid crash shapes). Wave A: the dangling
`--rung-version`/`--applied-by` answered a RAW IndexError on a
statutory record (the P292/C comment claimed the argv read needed
no guard — true for values, false for a truncated command line),
and the "expected the N.N.N triplet" message was never enforced
(`1.2.99.1` compared greater and was stampable) — the `_argv_value`
typed refusal at the seam + the canonical-triplet enforcement.
Wave B: the sweep's fence-write test asserted only the count (the
fence ROW is now asserted), the successor-propagation seam pinned
(the chain: sid=0 rotates → the successor carries the sid → the
fence lands → the successor's rotation refuses), the unlawful
claim shapes (user_id ""/0, sid > VARCHAR(64)) skip honestly at
both writers (never the ValidationError/DataError 500s; the replay
still refused by the caller; the logout's blacklist untouched),
and the int-sid successor's resource-layer fate is DECLARED (the
access layer's isinstance fail-closed is the doctrine). Wave C:
every survivor entry carries the FULL PATH (the scope the other
arms print), the digest-good TWIN rides the survivor verdict
(never debris in the same report), the two unpinned survivor sites
+ the dedupe + the SURVIVOR print line pinned, and the copy
acknowledges the anchor-less shape. Wave D: a FAILED probe answers
its own failure copy (the P291 G-2 doctrine extended to the health
probes — never "a stale volume"), and the identity comparison
becomes `==`. Wave E: the apply gate's DDL-apply copy pin lands
(the plan's promised e1). NO schema rung — v1.2.99 holds, the
census 48/158 holds. Backend 4996 → 5019; vitest 1389
holds; e2e 89 holds (the 58th consecutive mobile-nav
no-TailwindCSS-v4-bug proof). The standing register gains the
step-up family's sid alignment (mfa/webauthn truthiness gates,
fail-closed) and the cross-user logout RLS shape (pre-existing,
fail-loud).

### Prior Milestone: P292 — The Verdict's Own Evidence (the survivor's name + the fence's read-side parity) ✅ — 2026-12-22 (session 590)

The P291 changeset's standing self-audit closed (the plan:
`docs/REMEDIATION_PLAN_2026-12-22_P292.md`; 2 Medium, 4 Low, 2 Info
— zero Critical/High; the headline family empirically reproduced
against the real verify walk): the verdict's own evidence (the arms
whose verdict leaves the row's evidence ONLY in the staging sibling
— the ok-path's symlink/unreadable/digest-mismatch sub-arms, the
publish-conflict's raise — never spoke for it, so the debris walk
named the row's ONLY recoverable evidence "reclaim by hand" in the
same report that said "the evidence must BE at the final name";
every such arm now scans for the digest-good sibling and speaks for
it) + the survivor's name (the NEW `survivors` report arm — the
abstention shapes' survivors were invisible pre-P292, named in no
report arm at all; the unattributed control KEEPS its debris
verdict); the health probe's honest diagnosis (the P291
"unparseable banner" detail was DEAD CODE — it compared a count
probe's digit output against the literal 'unknown'; the failure
branch now consults a FRESH banner derivation for the banner-derived
probe); the stamper's own argv seam (the operator-supplied
--rung-version answered a raw ValueError traceback — the typed
refusal now lands at _ordered_history_gate's boundary, every caller
covered); the fence's read-side parity (the P291/C2 logout fence
rows were DEAD ON ARRIVAL for the falsy twins they were written
for — the rotation's fence READ, the successor's sid propagation,
the replay sweep's fence WRITE, and the sessions console's lineage
marker all gated on falsy; all four align to `is not None`, a
MISSING sid keeps the stock semantics); the apply-gate's
probe-failure copy names the DDL apply. NO schema rung — v1.2.99
holds, the census 48/158 holds. Backend 4978 → 4996; vitest 1389
holds; e2e 89 holds.

### Prior Milestone: P291 — The Report's Own Coherence (the shared stamper's typed exit + the one-report-one-verdict doctrine) ✅ — 2026-12-22 (session 588)

The P290 changeset's standing self-audit closed (the plan:
`docs/REMEDIATION_PLAN_2026-12-22_P291.md`; 1 Medium, 4 Low, 11 Info
— zero Critical/High): the SHARED stamper's typed exit (the
malformed-version guard had landed in apply_p288_rung.py only —
`_stamp_schema_rung.py`'s `_ordered_history_gate`, the single writer
every apply script imports, still crashed raw ValueError on a
malformed ledger row; the mirrored guard lands + both exits name
ONLY the offending rows); one report, one verdict (the `spoken_for`
set — a sibling the manifest arms already named in-flight, or an
abstaining arm promised to "survive for the next --verify", is
never re-named "reclaim by hand" by the debris walk in the SAME
report; the grace-boundary race and the resumable arm's abstention
shapes both closed); the emit-side doctrine guard (an emit-side
ValidationError answers the errors arm, never a false tamper claim
— the `reached_link` discriminator) + the logout fence's `is not
None` alignment (the int-0 sid twin writes its SessionRevoke row);
the probe-failure's own honesty (a FAILED namespace probe names its
own failure in BOTH the apply gate and the stamper's twin — never
a verified damaged-volume diagnosis the probe never made); the
health probe's whole-file banner read (+ the UnicodeDecodeError
fail-closed arm) + the copy tails (the unparseable copy, the
dry-run NOTICE's layer naming). NO schema rung — v1.2.99 holds,
the census 48/158 holds. Backend 4960 → 4978; vitest 1389 holds;
e2e 89 holds.

### Prior Milestone: P290 — The Read's Own Honesty (the corrupt-final crash + the arms' liveness doctrine) ✅ — 2026-12-22 (session 586)

The P289 self-audit's finds closed (the plan:
`docs/REMEDIATION_PLAN_2026-12-22_P290.md`): the strict digest's
except SPLIT (only the read failure re-raises when strict — a
readable-but-corrupt final answers MISMATCHED, never a mid-walk
crash; the High lived in P289's own L-5 fix, empirically
reproduced); the arms' liveness doctrine (both the compensating
and the resumable arms consult the staging sibling's age — the
debris walk's own A7 grace — a LIVE purge's Phase-3 window never
lands a spurious RETENTION_PURGE_RECOVERED row; a young sibling
answers ok/in-flight, the completion rides the next `--verify`
after the grace window; empirically reproduced); the conflict
arm's doctrine (the publish's typed conflicts answer the
doctrinal MISMATCHED arm — the P288 a2a pin strengthens from the
vacuous substring to "1 mismatched"); the pre-flight parity (the
shared `_preflight_paths` helper + the dry run's no-dir
disclosure); the rung gate's hardening (VERBOSITY=verbose, the
damaged-held-volume refusal, the malformed-row typed exit); the
sid falsy alignment. NO schema rung — v1.2.99 holds, the census
48/158 holds. Backend 4943 → 4960; vitest 1389 holds; e2e 89 holds.

### Prior Milestone: P289 — The Reconciliation's Own Honesty (the unaudited-publish window's closure + the walk's doctrine gaps) ✅ — 2026-12-22 (session 584)

The P288 self-audit's finds in the recovery machinery's own seams closed (the
plan: `docs/REMEDIATION_PLAN_2026-12-22_P289.md`): the verify walk's ok arm
enforces the symlink doctrine (a digest-equal link at the final name answers
MISMATCHED, never ok); the unaudited-publish window is closed — the deferred
reclaim keeps the staging sibling past the commit and the compensating arm
completes the audit row on the NEXT `--verify` (every durable publish is
eventually audited; the racing-verify duplicate guard rides the same
transaction); the unreadable final answers UNVERIFIABLE, never a tamper
accusation without a read; the purge's own pre-flight (a dangling-symlink
squat refused BEFORE the destructive delete; the dry run a faithful
rehearsal via the new `preview_purge`); the unknown-age sibling classifies
IN-FLIGHT, never debris; the orphan comparison normalises both sides;
`apply_p288_rung.py` gains the pre-flight version gate (a newer-rung volume
is SKIPPED, exit 3 — never silently narrowed); the sid normalization (one
comparison shape in the replay sweep). NO schema rung — v1.2.99 holds, the
census 48/158 holds. Backend 4924 → 4943; vitest 1389 holds; e2e 89 holds.

The REGISTERED archive-purge transactional boundary (R2-DB-03/R6-M06) closed: the
staged durable export, the commit-time re-checks under the return row's FOR UPDATE,
the resumable post-commit publish, and the `retention_purge_admin --verify`
reconciliation protocol (the plan:
`docs/REMEDIATION_PLAN_2026-12-22_P287.md`; the prior milestone narratives are in
the `docs/P*_session*_completion_report.md` family — the canonical current counts
live in the header block above and `scripts/status_manifest.json`).

The header block above carries the canonical current state (P82's FX
posting-basis pass, the 1320-test suite, the 631/823 mypy ratchet);
this line had drifted to P40 (2026-11-29) — the audit report 2's F-06
finding, corrected P83 as the single-line fix (the standing
corpus-truth gate that pins EVERY count line is the registered P84
item). P83's own deliverable: the `e2e-live` CI lane — the full
53-spec live e2e suite (PG + Redis services, the SQL-First schema, the
Django backend, the bootstrap substrate, E2E_API_URL + --workers=1)
gating every push alongside the fast no-backend lane (audit report 2's
F-05, closed), the overdue-sweep unit batch (F-10's residue — the task
itself had zero direct tests), and the claim-precision fixes (the
security badge scoped to the closed findings register, the WCAG bullet
AA, the README Quick Start's host-agnostic verification).

Source: `docs/REMEDIATION_PLAN_2026-11-29_P40.md` (validated against the codebase before execution; every behavioural change TDD — RED first: 2 new specs [a backend pytest spec + a frontend vitest spec] + 1 new e2e spec; the 8 headline gates RED on the base tree for exactly the right reasons, the controls PASS on the base tree and stayed green). No database schema changes (v1.2.2 carries forward); every fix is serializer/component level.

| Fix | Impact |
|-----|--------|
| **FE-P40-H1 (the headline — the credit-note payment-state semantics, reproduced live at the browser layer)** | the detail page's payment-state block rendered "Amount Paid 0.00 / Amount Due **272.50**" with the due value in `text-alert` red on the demo CN-00001 — presenting the credit as a customer debt (the customer does not owe SGD 272.50; the value is the UNAPPLIED CREDIT that nets against the original invoice). Fixed: the credit-note branch carries its own vocabulary — **"Amount Applied" / "Amount Unapplied"** (the allocation engine's own words), the alert red dropped on the credit branch; the invoice path stays byte-identical (the pinned P6/F-11 contract). Pinned by the new vitest gates |
| **BE/FE-P40-H2 (the original-invoice reference on the operator surface)** | the detail serializer omitted `related_document` while the LIST serializer carries the bare id, the CREATE serializer accepts it (P14/H-4), and the customer-facing PDF has rendered the "Original Invoice" block since P37 (the IRAS requirement) — the operator could not see which invoice a credit note corrects without downloading the PDF. Fixed: the nested **`related_document` {id, document_number, issue_date}** (additive, invoice path serializes null) + `get_document`'s `select_related("related_document")` (the reference rides the detail SELECT — a credit-note detail costs the same bounded query set as an invoice detail, pinned by the query-parity gate) + the web detail page's linked **"Original INV-…"** badge. Pinned by 3 new backend gates |
| **FE-P40-H3 (the entry path — the NEW discovery)** | NO UI navigation path reached a credit note at all — the invoices list hardcoded `type=SALES_INVOICE` (the P9/C-2 filter), the quotes list sends its own filter, the banking allocation filters to invoices/bills: the credit-note detail page was a phantom surface reachable only by pasting its URL. Fixed: the invoices page carries a **type filter (Invoices / Credit notes, default Invoices — byte-identical default)** with the offset reset on change (the P27 state machine), type-aware heading/subtitle/placeholder/empty-state copy |
| **FE-P40-L1 (the void dialog's type-true noun)** | the void confirmation hardcoded "Void invoice {number}" on every variant (the live probe on CN-00001 read "Void invoice CN-00001?"; the QUOTE variant read "Void invoice QT-…?" too — the P39 costume class on the web). Fixed: the noun derives from the document type; the invoice-specific "paid invoices require a credit note instead" clause renders only on the invoice branch |
| **The P40 gate** | backend **1166P/0F/5S** (+7) · vitest **710/710 (86 files)** (+12) · tsc 0 · eslint **0E/0W** · live e2e **45/45** (+2 the credit-notes journey) · rls_smoke 13/13 · mobile-nav 17/17 (the forty-ninth settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contract re-verified (the browser journey through the type filter reaches CN-00001; the detail page carries the linked "Original INV-00001" + "Amount Unapplied" neutral; the void dialog reads "Void credit note CN-00001?"; the API detail response carries `related_document` with the real number) · 8 pixel-verified screenshots (272-279) |

### Previous Milestone: P39 Sprint — The Emailed-PDF Credit-Note Gates (The Workflow-Layer Unblocking + The Email Presentation Truth) ✅ — 2026-11-29 (session 76)

Source: `docs/REMEDIATION_PLAN_2026-11-29_P39.md` (validated against the codebase before execution — the gate-ordering analysis confirmed the status/recipient gates sit BEHIND the type gate, making them RED gates on the base tree; every behavioural change TDD — RED first: 1 new spec, 8 RED gates on the base tree + 5 designed controls). No database schema changes (v1.2.2 carries forward); no frontend component changes (the UI already rendered the Send affordance the backend refused — the exact P38 precedent).

| Fix | Impact |
|-----|--------|
| **BE-P39-H1 (the headline — the emailed-PDF credit-note gate, reproduced live at BOTH layers)** | the P38 deferred register had registered this widening with the rationale "the UI advertises NO email affordance for credit notes" — **that rationale was factually wrong** (a live browser probe on the demo CN-00001 found the plain Send button rendering ENABLED — `canSend` excludes quotes, not credit notes) while the backend refused every non-SALES_INVOICE with 400 (the P18/BE-L5 gate, calibrated pre-P37 when the PDF rendered the raw enum as the heading). The P37 pass made the credit-note PDF truthful (the CREDIT NOTE heading + the Original Invoice block), expiring the gate's own stated rationale. Fixed: the type gate widens to the emailable set **{SALES_INVOICE, SALES_CREDIT_NOTE}**; quotes + inbound PURCHASE_* types still refused. Verified live: `POST /documents/{CN-00001}/send/` → 200 `sent:true` with the eager console backend carrying the type-true email; the DRAFT/VOID/quote/no-recipient controls still 400; the browser Send button succeeds with the toast. Pinned by 8 NEW gates |
| **BE-P39-H2 (the email presentation truth — the sibling the widening makes mandatory in the same sprint)** | the email layer was invoice-hardcoded end to end — the subject `Invoice {number}`, the body "your invoice" / "Amount Due:", the response copy "Invoice email…". Widening the gate without this pass would have emailed a credit note mislabelled as an invoice (the P38 raw-type-in-a-costume lesson). Fixed: `DOCUMENT_TYPES` gains the central `email_noun` registry entry; the subject/body/response copy carry the document's own noun ("Credit note CN-00001 from …", "your credit note", "Total:"), byte-identical on the invoice path (the pinned contract); plus the guarded Due Date line (a PATCHed-to-NULL due_date emailed "Due Date: None" — the PDF template always guarded; the email never got the pass). Pinned by 5 NEW gates |
| **The P39 gate** | backend **1159P/0F/5S** (+13) · vitest **698/698 (85 files)** (web untouched) · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (the forty-seventh settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contract re-verified (the real demo credit note emails 200 with the type-true subject on the console backend; the browser toast renders) · 8 pixel-verified screenshots (264-271) |

### Previous Milestone: P38 Sprint — The Credit-Note InvoiceNow Gates (The Workflow-Layer Unblocking + The Celery Web-Process Wiring) ✅ — 2026-11-28 (session 74)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P38.md` (validated against the codebase before execution — the gate-ordering + fixture-impact analysis confirmed in source before the first edit; every behavioural change TDD — RED first: 2 new specs, 6 RED gates on the base tree + 6 designed controls). No database schema changes (v1.2.2 carries forward); no frontend component changes (the UI already rendered the affordance the backend refused).

| Fix | Impact |
|-----|--------|
| **BE-P38-H1 (the headline — the credit-note InvoiceNow gates, reproduced via live probe on the real demo credit note)** | the transmission pipeline has guaranteed the full credit-note truth since P37 (the mapper threads the BillingReference, the generator emits the PINT-SG CreditNote, BR-SG-07 pins the reference floor), but BOTH workflow entry points refused credit notes — `send_invoicenow`'s P9/C-3 type gate (calibrated pre-P34 when the credit-note path was hollow) and `approve_document`'s SALES_INVOICE-only auto-transmit condition — while the UI rendered the "Send via InvoiceNow" button on APPROVED credit notes (it always 400'd). Fixed: both gates widen to the outbound transmittable set **{SALES_INVOICE, SALES_CREDIT_NOTE}**; quotes + inbound PURCHASE_* types still refused (their UBL rendering would be an invoice-shaped misdelivery — the original P9/C-3 hazard). Verified live: `POST /documents/{CN-00001}/send-invoicenow/` → 200/QUEUED with a real transmission_log_id; the DRAFT + quote controls still 400 with their documented messages. Pinned by 9 NEW gates |
| **BE-P38-H2 (the Celery web-process wiring — discovered during the sprint's own live contract re-verification)** | `config/__init__.py` was empty — nothing in the backend tree imported `config.celery`, so in every WSGI process the `@shared_task`s bound to Celery's DEFAULT app (broker `amqp://localhost:5672` via kombu's fallback, eager off): the first REAL `queue_task` dispatch on a Peppol-configured org 500'd with Connection refused (reproduced live; the worker escaped only through `celery -A config`'s fallback search). Fixed: the canonical `from .celery import app as celery_app` import — every Django process loads the configured app (broker from `REDIS_URL`, eager under dev/testing). The pre-P38 masking explains the survival: the demo org carried no Peppol settings (every dispatch path returned early) and every test mocks `.delay` or uses `.apply()`. Pinned by 3 NEW config-level gates |
| **The P38 gate** | backend **1146P/0F/5S** (+12) · vitest **698/698 (85 files)** (web untouched) · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (the forty-fifth settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contract re-verified (the real demo credit note queues 200 with a pollable log row through the status surface) · 8 pixel-verified screenshots (256-263) |

### Previous Milestone: P37 Sprint — The Credit-Note Reference Truth (The BillingReference Wiring + The Reason Note + The PDF Presentation) ✅ — 2026-11-28 (session 72)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P37.md` (validated against the codebase before execution — the fixture-impact list bounded to exactly 4 mapped-data sites before the first edit; every behavioural change TDD — RED first: 3 new specs, 13 RED gates on the base tree + 7 designed controls). No database schema changes (v1.2.2 carries forward); no frontend component changes.

| Fix | Impact |
|-----|--------|
| **BE-P37-H1 (the headline — the original-invoice reference, reproduced via live probe)** | the DB layer REQUIRES `related_document_id` for every credit note (P14/H-4, quoting the IRAS rule "A credit note must show the number and date of the original tax invoice"); the IRAS InvoiceNow e-Tax Guide §11.6 says the business "should indicate the number and date of the original invoice… when submitting credit note data to IRAS"; the Peppol PINT credit-note syntax carries it as `cac:BillingReference/cac:InvoiceDocumentReference` (cbc:ID 1..1 + cbc:IssueDate 0..1) — but the emitted XML carried ZERO references and the PDF showed none. Fixed: the mapper's `_map_billing_reference` (the FK-gated IBG-03 shape); the generator's `_create_billing_reference` (the UBL position, before the supplier party); the CAC + CreditNote XSD declarations; **BR-SG-07** in the `.sch` (CreditNote-scoped presence floor — sound because the service layer enforces the FK unconditionally on both credit-note types); the PDF's "Original Invoice" block + the CREDIT NOTE heading (the raw enum retired) with the type-gated context entry (invoice PDFs keep their exact query count). Pinned by 16 NEW gates across the three specs |
| **BE-P37-L1 (the reason note — BR-111-GST-SG)** | the mapper dropped `notes` and the generator emitted no `cbc:Note` on either path. Fixed: the guarded `cbc:Note` emission on BOTH paths (at most one — the data model carries a single notes field; the XSDs mirror the emitter's truth) with byte-stability for notes-empty documents. Pinned by 4 NEW gates |
| **The P37 gate** | backend **1134P/0F/5S** (+20) · vitest **698/698 (85 files)** (web untouched) · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (the forty-third settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contracts re-verified (the real demo credit note carries the reference and validates clean; the reference-stripped control fails with BR-SG-07 named; the invoice bytes unchanged) · 8 pixel-verified screenshots (248-255) |

### Previous Milestone: P36 Sprint — The Peppol Arithmetic Truth (The BR-CO Calculation Rules + The Tax-Currency/Percent Truth) ✅ — 2026-11-28 (session 70)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P36.md` (validated against the codebase before execution — the rule-set prototype executed against the real generator output BEFORE any production edit: 39/39 probe scenarios as predicted, catching two XPath-1.0 traps pre-implementation [the `../../` path escaping the document root; the absent-element NaN]; every behavioural change TDD — RED first: 2 new specs, 16 RED gates on the base tree + 9 designed controls). No database schema changes (v1.2.2 carries forward); no frontend component changes.

| Fix | Impact |
|-----|--------|
| **BE-P36-H1 (the headline — the arithmetic truth gap, the registered P35-deferred axis, reproduced)** | no calculation rules in the business-rule layer: a real APPROVED invoice with `TaxInclusiveAmount` tampered +500 passed validation CLEAN; the same document with a line amount tripled passed CLEAN. Fixed: the six-rule BR-CO pattern in `PINT-UBL-validation.sch` — BR-CO-10 (Σ line net amounts == LineExtensionAmount), BR-CO-13 (TaxExclusive == LineExtension — the repo's no-allowance/charge form), BR-CO-15 (TaxInclusive == TaxExclusive + TaxAmount), BR-CO-16 (Payable == TaxInclusive − Prepaid), BR-CO-14 (TaxTotal == Σ subtotals — exact by the deposit exemption), BR-CO-17 (the per-subtotal rate math with the per-line-rounding-SOUND bound: \|tax − taxable×rate/100\| ≤ 0.005 × line count — the DB rounds GST per line to 2dp so a naive equality would false-reject 3 × 5.55 at 9% [1.50 vs 1.4985]). The XPath-1.0 precision conversation resolved: the 0.00005 quantization guard; `sum()` reads absent elements as 0. Pinned by 13 NEW gates (`apps/peppol/tests/test_schematron_arithmetic_rules_p36.py`) |
| **BE-P36-H2 (the tax-currency truth — a P33-class survivor)** | the mapper hardcoded `"tax_currency": "SGD"` — a USD document emitted TaxCurrencyCode=SGD beside DocumentCurrencyCode=USD and currencyID="USD" amounts (the exact P33 hazard class, masked by the P33 USD fixture itself carrying "SGD" — the default-value-fixture blind-spot class the P33 docstring names). Fixed: the mapper carries the document currency; the generator emits `TaxCurrencyCode` ONLY when it differs (the UBL semantic — the element exists to declare a DIFFERENT tax currency; minOccurs=0 verified on both root XSDs). Pinned by 5 NEW gates (`apps/peppol/tests/test_tax_currency_percent_truth_p36.py`) |
| **BE-P36-L1 (the Percent truth)** | `str(float(rate) × 100)` emitted "7.000000000000001" for the live 7% rate rows — a float artifact in a financial document's stated tax rate. Fixed: `_format_percent_text` (the Decimal path, tolerant of Decimal and float inputs, the `f` format spec avoiding normalize's 1E+2 trap). Pinned by 7 NEW gates (the same spec file) |
| **The P36 gate** | backend **1114P/0F/5S** (+25) · vitest **698/698 (85 files)** (web untouched) · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (the forty-first settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contracts re-verified (ALL 37 real demo documents validate clean with the arithmetic layer ON; the three tampered-total controls fail with the BR-CO rules named; the two deliberate byte changes verified: TaxCurrencyCode omitted, the Percent canonical form) · 8 pixel-verified screenshots (240-247) |

### Previous Milestone: P35 Sprint — The Peppol Business-Rule Truth (The Schematron Wiring + The Failure-Path Truth) ✅ — 2026-11-28 (session 68)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P35.md` (validated against the codebase before execution; every behavioural change TDD — RED first: 2 new specs, 14 RED gates on the base tree + 2 designed controls). No database schema changes (v1.2.2 carries forward — the `.sch` is an application artefact); no frontend component changes.

| Fix | Impact |
|-----|--------|
| **BE-P35-H1 (the headline — the Schematron business-rule truth, a triple defect, all reproduced)** | (a) `PINT-UBL-validation.sch` declared the WRONG XML namespace (`dml` — a typo of the ISO Schematron `dsdl`) AND an unsupported `queryBinding="xslt2"` (lxml ships only the XSLT 1.0 skeleton; an XSLT 2.0 binding needs Saxon) — the artefact had never been loadable by ANY ISO-Schematron implementation; (b) `_validate_schematron` was a never-called placeholder returning `[]` — `schematron_errors` was the constant empty list, and a USD document with ONE amount's `currencyID` tampered to SGD passed validation clean (the cross-element truth the XSD cannot express); (c) the one test on the axis was vacuous (`assert ... or True`). Fixed: the `.sch` rewritten (the true `dsdl` namespace + the `xslt` binding + the four UBL namespace bindings) with a five-rule deterministic XPath 1.0 set (the root type, `cbc:ID`/`cbc:IssueDate` presence, the `DocumentCurrencyCode` shape, the amount-currencyID consistency sweep [BR-SG-06 — the P33 truth pinned in the validation layer], at least one line); the layer wired into BOTH validate methods with the fail-closed load posture (the P9/S-3 contract mirrored); `is_valid` folds both error lists; the SVRL failed-asserts extracted as message+location dicts. Pinned by 10 NEW gates (`apps/peppol/tests/test_schematron_business_rules_p35.py`) + the strengthened formerly-vacuous spec |
| **BE-P35-H2 (the transmission failure-path truth)** | `"; ".join(errors)` on the REAL validator's dict shape raised `TypeError` — the outer `except` converted a `VALIDATION_ERROR` into an `INTERNAL_ERROR` carrying the Python error string, hiding the document's defect from the operator. The tests never saw it: they mock the validation service with STRING lists and never exercise `_execute_transmission` with a failing real-shape result. Fixed: the shape-tolerant formatter `_format_validation_error_messages` (dicts → message values, strings pass through, mixed tolerated). Pinned by 6 NEW gates (`apps/peppol/tests/test_transmission_failure_path_p35.py`: the REAL failure-path run with no validation mock asserting VALIDATION_ERROR + the real message text, the valid-document control, the formatter unit pins) |
| **The P35 gate** | backend **1089P/0F/5S** (+16) · vitest **698/698 (85 files)** (web untouched) · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (the thirty-ninth settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contracts re-verified (the invoice + credit-note XML on REAL demo documents validate clean with the business-rule layer ON — byte-stable; the tampered-currency control fails with BR-SG-06 named) · 8 DOM-verified screenshots (232-239) |

### Previous Milestone: P34 Sprint — The Credit-Note Peppol Truth (The Completeness + The Validator Wiring + The Three-Namespace XSD Restructure) + The ISO-4217 Currency-Input Truth ✅ — 2026-11-28 (session 66)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P34.md` (validated against the codebase before execution; every behavioural change TDD — RED first: 3 new specs, 15 RED gates on the base tree; the plan AMENDED mid-sprint when the TDD RED gate exposed the defect one level deeper). No database schema changes (v1.2.2 carries forward — the XSDs are application artefacts); no frontend component changes.

| Fix | Impact |
|-----|--------|
| **BE-P34-H1 (the headline — the credit-note Peppol truth, a triple defect, all reproduced)** | (a) `generate_credit_note_xml` emitted header-only UBL — the mapper's parties/totals/lines were all discarded; (b) the transmission service validated the CreditNote root against the INVOICE XSD (`validate_invoice_xml`) — a CreditNote can never pass it, so every real credit-note transmission was marked FAILED before reaching the access point; (c) the CreditNote XSD carried the Invoice-2 targetNamespace (a copy-paste artefact) and the InvoiceLine/InvoicedQuantity shape. Fixed: the full PINT-SG structure on the generator (parties, payment terms, tax total, monetary total, and the true UBL 2.1 `cac:CreditNoteLine`/`cbc:CreditedQuantity` lines with the P33 currency thread); the type-aware validator dispatch; the XSD corrected to the true CreditNote-2 contract. Pinned by 11 NEW gates (`apps/peppol/tests/test_credit_note_completeness_p34.py`: the structure sweep, the currencyID truth, the dedicated-validator acceptance, the InvoiceLine-rejection pin, the dispatch + its invoice control) |
| **BE-P34-H1(d) (the discovered depth — the TDD RED gate caught it)** | The generated INVOICE also failed its own XSD: the single-file XSDs declared the cbc/cac children as LOCAL elements in each root's target namespace and never declared the amount attributes (`currencyID`/`unitCode`/`schemeID`) at all — **the validation layer was decorative for BOTH paths** (every generated document failed validation; every real transmission would have been marked FAILED). Fixed at the root: both XSDs restructured into the true three-namespace UBL shape (NEW `ubl-CommonBasicComponents-2.xsd` + NEW `ubl-CommonAggregateComponents-2.xsd` + both root XSDs as ref-based sequencers). The generated invoice AND credit note now validate clean — verified live on real demo documents (is_valid=True, 0 errors) |
| **BE-P34-M1 (the ISO-4217 currency-input truth)** | The five currency input surfaces (org create/PATCH `base_currency`, bank-account create `currency`, payment receive/make `currency`) accepted any ~3-char string — a typo like "XYZ"/"SGE" (or a 2-char "US" on the create path) reached the database and propagated into the P33 currency-truth surfaces. Fixed: a NEW shared `common/currency.py` (the active-code allowlist — placeholders XXX/XTS and the supranational/metal units excluded, withdrawn codes absent; case-normalising) wired into all five validators. Pinned by 15 NEW gates (the org API 400s + normalization + the banking serializer 400s + the vocabulary module pins) |
| **The P34 gate** | backend **1073P/0F/5S** (+26) · vitest **698/698 (85 files)** (web untouched) · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (the thirty-seventh settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched) · the live contracts re-verified (the invoice + credit-note XML on real demo documents validate clean with SGD-only currencyIDs; the org PATCH garbage-currency 400s typed; the `usd`→`USD` live normalization; the three reports + account-balance currency byte-identical) · 8 DOM-verified screenshots (224-231) |

### Previous Milestone: P33 Sprint — The Currency-Truth Closure (The Peppol Amount currencyID Thread + The Reports/Account-Balance Denomination) ✅ — 2026-11-28 (session 64)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P33.md` (validated against the codebase before execution; every behavioural change TDD — RED first: 3 new specs, 8 RED gates). No schema changes (v1.2.2 carries forward); no frontend component changes (the web tree consumes whatever currency the backend sends).

| Fix | Impact |
|-----|--------|
| **BE-P33-H1 (the headline — the Peppol amount-currency truth)** | `XMLGeneratorService` hardcoded `currencyID="SGD"` on all 11 amount elements while the mapper flows the document's own currency into `DocumentCurrencyCode` — a USD/EUR-denominated document transmitted internally inconsistent UBL (a Peppol PINT-SG validation hazard on the InvoiceNow path). The existing generator tests only ever built SGD payloads — the fixture masked the hardcode (the P1/A-2 class). Fixed: `mapped_data["currency"]` threads through `_create_tax_total`/`_create_monetary_total`/`_create_invoice_line` (parameter, not instance state); byte-identical for SGD documents. Pinned by 6 NEW gates (`apps/peppol/tests/test_xml_currency_truth_p33.py`: the USD payload sweep proving zero SGD-claiming amount elements + the SGD-path control) |
| **BE-P33-M1 (the financial-reports denomination truth)** | The trial balance / P&L / balance sheet responses hardcoded `"currency": "SGD"` while the ledger they aggregate is denominated in the org's `base_currency` (the invoice PDF already rendered the truthful `{{ org.base_currency }}`). Fixed: the views read `org.base_currency` (one indexed-PK values_list per report request). Pinned by 3 NEW gates (`apps/reporting/tests/test_report_currency_truth_p33.py`: a USD-based org sees `"currency": "USD"` on all three reports) |
| **BE-P33-M2 (the account-balance currency truth)** | `AccountBalanceView` hardcoded `"currency": "SGD"` behind a literal `# TODO: Get from org settings` while the Account model carries its own `currency` field. Fixed: `account.currency` — the balance is the account's own balance. Pinned by 2 NEW gates (`tests/test_account_balance_currency_p33.py`: a USD account's balance carries USD + the SGD default-path control) |
| **The P33 gate** | backend **1047P/0F/5S** (+11) · vitest **698/698 (85 files)** (web untouched) · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (thirty-fifth settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · ruff production **148** / tests **73** (unchanged — no lint class touched; `make lint-mechanical` green) · the live contracts re-verified (the reports + account-balance currency byte-identical on the SGD substrate; the not-found 404 + the typed-400 allocation bodies byte-stable; the Peppol XML on a real demo document carries only its own currency) · 8 DOM-verified screenshots (216-223) |

### Previous Milestone: P32 Sprint — The Dead-Code & Shadow-Fragility Closure + The Tests-Tree Residual + The Extended Closed-Class Ratchet ✅ — 2026-11-28 (session 62)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P32.md` (validated against the codebase before execution; the one behavioural contract TDD — RED first). No schema changes (v1.2.2 carries forward); no frontend component changes (the web tree is untouched).

| Fix | Impact |
|-----|--------|
| **BE-P32-H1 (the headline — the dead-code & shadow-fragility closure)** | The 3 dead service-seam bindings retired (void's `reversal`, transition's `old_status`, approve's `fiscal_period` — each reviewed: genuinely dead, the side-effect calls stay), the F402 `status` shadow renamed (`status_value` — the live fragility in DocumentSummaryView.get), the journal renames (`l` → `line` ×2, `credits` → `credit_total` ×2), the SIM105 ×10 suppress conversions (urls ×7, reconciliation ×2, journal ×1 — byte-identical semantics), the B905/B017/B009/N806/N802/SIM108/SIM110/UP015 hardening (the B017 closure exposed a vacuously-passing test — the blind assert swallowed the db-blocker RuntimeError; the retry test finally proves the retry contract), the S608 per-file-ignores false-positive documentation + the E402 ×13 noqas. Production ruff **211 → 148** |
| **BE-P32-M2 (the tests-tree residual closure)** | The F811 ×26 fixture class closed architecturally: `payment_fixture` → `tests/integration/conftest.py` (pytest's own discovery; the 7 cross-module import blocks deleted; the `_receive` helper keeps its p14 home), pinned by the NEW no-import resolution spec (RED → GREEN). The mechanical remainder closed (F841 ×9, SIM117 ×8, C408 ×7, B007 ×6, E741 ×4, F821 ×2, SIM300 ×2, the rest ×1 each) + the S105/S106/S108 per-file-ignores contract. Tests ruff **158 → 73** (E501 ×73 only — the SIM105 conversion closed the tests-tree S110 with it; the honest baseline correction: the P31 report's 157 under-counted by the W605 this sprint closed) |
| **CFG-P32-M3 (the extended closed-class ratchet)** | `make lint-mechanical` + the CI step gate the P30/P31 set + 25 newly closed classes over production + tests; the per-file-ignores scope the test-tree allowances (a hardcoded password in PRODUCTION code still fails the gate) |
| **The P32 gate** | backend **1036P/0F/5S** (+2) · vitest **698/698 (85 files)** · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (thirty-third settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · the live contracts re-verified (the not-found 404 + the typed-400 allocation bodies byte-identical; the document-summary endpoint 200) · 8 DOM-verified screenshots (208-215) |

### Previous Milestone: P30 Sprint — The Ruff Mechanical Closure + The Fourth-Surface Walk Completion + The Mechanical-Class Lint Ratchet ✅ — 2026-11-28 (session 57)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P30.md` (validated against the codebase before execution; every behavioural change TDD — RED first). No schema changes (v1.2.2 carries forward); no frontend component changes (the web tree is untouched).

| Fix | Impact |
|-----|--------|
| **BE-P31-H1 (the headline — the B904 exception-chaining closure)** | The registered 66 raise-inside-except sites — the P30 report's own suggested next sprint — now chain explicitly: **62 `from exc`** (every lookup-miss translation, every IntegrityError race [the constraint name in the cause is diagnostic gold], the Django-password propagation, the value-parse translations, the Celery `self.retry` retries) and **4 `from None`** (`decimal_utils` ×3 + the CSV decode — the raised message already embeds the original error's own string, so the suppressed context is pure duplication). The response bytes are byte-identical (`__cause__`/`__suppress_context__` never touch the rendered HTTP bodies), pinned by 4 NEW gates (`tests/integration/test_exception_chaining_p31.py`: the service seam `__cause__` isinstance the DoesNotExist, the serializer seam `__cause__` the original ValueError, the Class-B `__suppress_context__`) + re-verified live (the not-found 404 body + the typed-400 allocation bodies byte-stable). Production ruff **277 → 211** |
| **BE-P31-M2 (the tests-tree mechanical extension)** | The P30 closure extended to `tests/`: W293 ×99, I001 ×56 (+4 re-sorts after the F401 edits), F401 ×66 — every one reviewed (models/stdlib/test-helpers only; no import-is-the-side-effect class; the full 1034-test suite proves it). Tests ruff **379 → 157**; the F811 ×26 / E501 ×73 / F841 ×9 residual stays registered (fixture side-effect care + the format axis) |
| **CFG-P31-M3 (the unified closed-class ratchet)** | `make lint-mechanical` + the CI step now gate `W291,W293,I001,F401,F403,F405,B904` over **production + tests** — one gate for every class this repo has closed. B904 joins the closed set (its fix is manual — the from-exc/from-None choice is semantic — but the ratchet only requires the count to stay 0) |
| **The P31 gate** | backend **1034P/0F/5S** (+4) · vitest **698/698 (85 files)** · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (thirty-first settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · the live contracts re-verified (the not-found 404 + the typed-400 allocation bodies byte-identical) · 8 DOM-verified screenshots (200-207) |
| **BE-P30-H1 (the headline — the ruff mechanical closure)** | The registered 928-finding production batch, mechanical classes closed **650 → 0**: W291/W293 whitespace ×378 (the 96 docstring-internal ones verified line-by-line before the unsafe-fix apply), I001 import order ×122, F401 unused imports ×121 across 51 files (none an `__init__.py`; spot-verified genuine — `os` in both settings modules, `CanManageCoA` in coa/views suggesting a permission check that did not exist, the placeholder urls' `path`), F403/F405 the Django split-settings star imports ×29 — documented via `[tool.ruff.lint.per-file-ignores]` (the pass-through contract: `from .base import *` must keep flowing every future base addition; an explicit-import conversion would silently drop them). The register's blind-`--fix` trap is defused — `ruff check --fix` is now SAFE on this tree. The 277 semantic findings stay honestly registered (B904 ×66, UP045/UP006/UP007/UP035 ×109, E501 ×39 + the `make format` axis at 80 files, F841 ×16, E402 ×12, …). One ride-along: the `contact_service` docstring `\d` escape (a pre-existing SyntaxWarning on every boot — now clean) |
| **BE-P30-M2 (the fourth-surface walk completion)** | `reconcile()`/`unreconcile()` returned the bank-transaction row from a plain `select_for_update()` fetch while the views serialised it with `BankTransactionSerializer` walking `bank_account.account_name` — one extra query per mutation response (the P29 class on the surface whose mutation responses ARE the serialising consumers — it has no detail GET). Fixed: the locked fetches chain `.select_related("bank_account")` (the FK is non-nullable — INNER JOIN + FOR UPDATE legal; the joined reference-row lock verified benign) — the payloads byte-identical, pinned by 2 NEW query-count gates (`tests/integration/test_reconcile_query_counts_p30.py`) + re-verified live with a reconcile round-trip on the demo substrate |
| **CFG-P30-M3 (the mechanical-class lint ratchet)** | `make lint-mechanical` + the same command as a CI step in the `backend-tests` job (ruff==0.15.2 already a dev dependency — zero extra install): the closed classes can never silently regress. `make lint` stays the FULL report (the 277 semantic findings — the registered batch) |
| **The gate** | backend **1030P/0F/5S** (+2) · vitest **698/698 (85 files)** · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (twenty-ninth settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · the live contracts re-verified (the bank-transactions envelope + the reconcile round-trip) · 8 DOM-verified screenshots (192-199) |

### Previous Milestone: P29 Sprint — The Detail-View N+1 Closure (The Detail Seams + The Per-Glob Ratchet + The Missing shared Tier) ✅ — 2026-11-28 (session 55)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P29.md` (validated against the codebase before execution; every behavioural change TDD — RED first). No schema changes (v1.2.2 carries forward); no frontend component changes (the web-tree delta is the coverage-ratchet config).

| Fix | Impact |
|-----|--------|
| **BE-H1 (the headline — the detail-view N+1 closure)** | The three detail seams fetched their row with a plain `.objects.get(...)` while the serializers walked the related FKs — the invoice/quote detail walked account + tax_code on EVERY line (a 5-line invoice paid 14 queries where 3 would do, across 8 serialising call sites incl. the PDF context), the journal entry detail walked account on every line (the registered "journal detail N+1"), the payment detail walked contact + bank_account. Fixed at the service seam: `get_document` selects the contact and prefetches the lines with account + tax_code in ONE joined SELECT; `get_entry` prefetches lines-with-account; `PaymentService.get` joins contact + bank_account — the payloads byte-identical (the contract suites green, the e2e 43/43, the detail contracts re-verified live). Pinned by 3 NEW query-count gates: a detail request issues a bounded, line-count-independent set of SELECTs — the RED runs proved the per-line walks |
| **CFG-M2 (the per-glob ratchet + the shared tier)** | The five per-glob coverage tiers still held their P20-measured values (the hooks branches floor sat 15 points below the measured 51.16 — the widest rubber stamp) — all raised at the measured floors (lib 73/54/78/75, hooks 55/47/51/55, app 75/65/73/76, components 83/76/69/84, providers 63/63/58/62), plus the NEW `src/shared/**` tier at 73/62/76/73 (the P20 tier set had missed the shared primitives — the same blind-spot class it closed for app+providers); `test:coverage` green at the raised floors |
| **The gate** | backend **1028P/0F/5S** (+3) · vitest **698/698 (85 files)** · coverage green at the RAISED per-glob ratchets · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (twenty-seventh settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · 8 DOM-verified screenshots (184-191) |

### Previous Milestone: P28 Sprint — The SQL-Level Push-Down (The Service-Driven Lists + The Honest Ratchet + The Dev-Tier Dependency Closure) ✅ — 2026-11-28 (session 53)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P28.md` (validated against the codebase before execution; every behavioural change TDD — RED first). No schema changes (v1.2.2 carries forward); no frontend component changes (the web-tree deltas are the coverage-ratchet config + the dev-tier dependency bump).

| Fix | Impact |
|-----|--------|
| **BE-H1 (the headline — the SQL-level push-down)** | The four service-driven list surfaces (contacts, documents [invoices AND quotes], payments, bank transactions) materialised the ENTIRE filtered set in Python on every request (`return list(queryset...)`) and the views Python-sliced + `len()`-counted — every 20-row page of an organisation with N documents fetched all N rows (the P24 envelope paged the RESPONSE, not the QUERY). Fixed: the services return lazy querysets; the views count via SQL COUNT(*) and page via SQL LIMIT/OFFSET — the envelope byte-identical (the P24 suite green, the e2e 43/43, the API contracts re-verified live). Pinned by 4 NEW query-level gates: a paginated request issues a LIMIT-bounded SELECT at the requested page size + a COUNT query — the RED runs proved the unbounded fetch |
| **CFG-M2 (the honest ratchet)** | The vitest coverage config still held the P20 whole-suite floor (71/60/68/71) while the measured floor had risen to 73.39/62.38/70.72/73.95 — the P21–P27 reports each recorded "the floor RAISED to <measured>" but never wrote it into the config (a ratchet nobody bumps is a rubber stamp). Raised to 73/62/70/73; `test:coverage` green at the raised floor |
| **DEP-M3 (the dependency closure)** | The 17 dev-tier npm-audit findings (7 high — undici via jsdom, vite via vitest/plugin-react, @typescript-eslint, minimatch, brace-expansion, js-yaml, flatted, picomatch, browserslist, semver, ignore, the @babel toolchain) — all verified dev-only (`--omit=dev` was already 0) — closed with in-range semver bumps only (the dry-run set reviewed before applying); `npm audit` now reports 0 across dev+prod; the full web matrix re-verified on the bumped tree |
| **The gate** | backend **1025P/0F/5S** (+4) · vitest **698/698 (85 files)** · coverage green at the RAISED ratchet · tsc 0 · eslint **0E/0W** · live e2e **43/43** · rls_smoke 13/13 · mobile-nav 17/17 (twenty-fifth settlement) · the `translate` probe re-PASS · npm audit **0** (dev+prod) · build:server green + prod-CSP 5/5 · 8 DOM-verified screenshots (176-183) |

### Previous Milestone: P27 Sprint — The Pagination State-Machine Truth (The Debounce Race + The Reset-Consistency Completion) ✅ — 2026-11-28 (session 52)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P27.md` (validated against the codebase before execution; every behavioural change TDD — RED first). No schema changes (v1.2.2 carries forward); **no backend changes at all** — the defect class is entirely frontend state-machine wiring.

| Fix | Impact |
|-----|--------|
| **FE-H1 (the headline — the debounce mount-run race, proven by trace)** | The P26 search-debounce effect's timer body called `setOffset(0)` unconditionally — including on the effect's MOUNT-run (~300ms after mount, doubled under React StrictMode in dev) — so a Next click landing inside that window was silently reverted to page 1: the offset snapped back, the queryKey returned to the page-1 cache entry, and TanStack served it from cache with no refetch and no feedback. The serial full-run e2e lost this race deterministically (42/43 three times — the documented 43/43 did not reproduce) while the isolated run passed it. Fixed: the page restart fires ONLY on a debounced VALUE CHANGE (the last-committed-value ref compared inside the timer callback — an event, never during render, so the react-hooks/refs contract holds); a real search change still restarts the paging (pinned by its own gate) |
| **FE-M3 (the org-switch reset, extended)** | The five P26-paginated surfaces carried no org-switch reset (the ledger got it in P25/FE-L3) — switching org mid-pagination dispatched the new org at the previous offset (a stale-offset fetch + a garbage cache entry per switch). Fixed with the render-time prev-state pattern on every surface, pinned per surface by real-hook transport-URL specs |
| **FE-M2 (the banking filter-change reset)** | The payments/transactions lists never restarted the paging on a filter change — a reader on page 2 of the narrowed set landed beyond the end. Fixed: the render-time reset on the filters-prop identity change (the parent holds the filters in useState; a stable module-level `NO_FILTERS` default keeps the identity compare safe when the prop is omitted) |
| **The gate** | backend **1021P/0F/5S** (unchanged) · vitest **698/698 (85 files)** (+12) · coverage green at the ratchet (whole-suite floor RAISED to 73.39/70.72/62.38/73.95) · tsc 0 · eslint **0E/0W** · live e2e **43/43 — deterministic** · rls_smoke 13/13 · mobile-nav 17/17 (twenty-third settlement) · prod-CSP 5/5 · **the fresh-DB proof: 43/43, 0 skipped, FIRST run** · 8 DOM-verified screenshots (168-175) |

### Previous Milestone: P26 Sprint — The Frontend Pagination Wiring + The Peppol Transmission-Log Contract ✅ — 2026-11-28 (session 50)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P26.md` (validated against the codebase before execution; every behavioural change TDD — RED first). No schema changes (v1.2.2 carries forward); no backend models touched.

| Fix | Impact |
|-----|--------|
| **FE-M1/M2/M3/L1 (the headline — the frontend pagination wiring)** | The invoices, contacts, payments, bank-transactions and quotes surfaces all loaded the **unbounded** set (every list page fetched its entire history in one response); the invoices search filtered client-side over only the fetched rows; the contacts hook discarded the envelope (`return response.results` — the count unavailable); the payments/transactions lists carried the P10/L-2 'Load more was doubly dead' confession. Fixed: every surface pages server-side at size 20 through the P24 contract with the shared `TablePagination`; the page identity lives in each hook's queryKey (`useInvoices`/`useContacts`/`usePayments`/`useBankTransactions` — the cache-paging trap pinned per hook); the invoices search migrated server-side (debounced 300ms); `useContacts` returns the envelope (the ContactPicker adapted to `data?.results`); the offset reset batches into the debounce tick / the filter click (never a separate effect — the double-render lesson) |
| **BE-M4 (the last unbounded backend list)** | `/peppol/transmission-log/` had no limit/offset, no `id` tiebreaker on `-transmitted_at` (the cross-page skip/dup hazard), and three separate COUNT queries for the status counters. Fixed: the standard `parse_limit_offset` + `page_envelope` (extended additively with `extra` for the counters — every existing caller byte-identical) + the `-transmitted_at, -id` ordering + one conditional-aggregation query; `limit` absent keeps `{results, count, pending, failed, completed}` byte-identical; the P25 typed-400 rules ride along |
| **E2E (the self-sufficiency)** | The new `P26/FE-P1` spec stocks its own fodder through the public API (count-driven: while the invoice count ≤ 20, create small DRAFT fodder — no journal lines, so the F5 boxes and dashboard stay untouched; idempotent). **Proof: fresh DB → one bootstrap → the FIRST e2e:full = 43/43, 0 skipped** — the P25 lesson applied at design time (no substrate dependence to document) |
| **The gate** | backend **1021P/0F/5S** (+12) · vitest **686/686 (80 files)** (+22) · coverage green at the ratchet (the whole-suite floor RAISED to 72.94/70.32/62.38/73.51 by the new suites) · tsc 0 · eslint **0E/0W** · live e2e **43/43** (incl. the fresh-DB first-run proof) · rls_smoke 13/13 · mobile-nav **17/17** (twenty-first settlement) · prod-CSP 5/5 · 8 DOM-verified screenshots (`160-167`, the paginated invoices page 1/page 2 the headline pair) |

### Previous Milestone: P25 Sprint — The Fresh-Substrate First-Run Truth + The Pagination Contract Hardening ✅ — 2026-11-28 (session 48)

Source: `docs/REMEDIATION_PLAN_2026-11-28_P25.md` (validated against the codebase before execution; every behavioural change TDD — RED first). No schema changes (v1.2.2 carries forward); no backend models touched.

| Fix | Impact |
|-----|--------|
| **E2E-M1 (the headline — the fresh-host first-run truth)** | The §9 bootstrap's step 4a/4b silently shipped broken (the line serializer has required `tax_code_id` since P14/M-4 — the POSTs failed behind `|| true` guards, printing "invoice OK ()" with an empty id) and the substrate never carried the volume the P24-era e2e contract needs (a fresh bootstrap posts 6 lines; the pagination spec needs > 20, the void spec a surviving voidable document). Fixed: the SR tax code on every substrate line with LOUD failures (exit 1) + **step 4c the fodder top-up** (count-driven: ≥ 36 ledger lines, ≥ 4 APPROVED invoices, idempotent). **Proof: fresh DB → one bootstrap → the FIRST e2e:full = 42/42, 0 skipped** |
| **BE-M2/L4 (the contract hardening)** | A validly-typed offset above the Postgres bigint bound was an untyped **500** on the ledger (DataError: bigint out of range) — now the typed 400 on every surface (`parse_int_param` gained `max_value`; `MAX_PAGE_OFFSET = 2^63−1`); `offset` without `limit` was silently ignored (the full set returned) — now the typed 400 (no existing consumer sends the shape; the API guide documents the rule) |
| **BE-M3 (the coverage gap)** | The transactions surface joined the P24 pagination test matrix (3 fixture bank transactions; the P24 commit message had claimed "the five service-driven surfaces" while the tests covered four) + the empty-string params and the full absolute `next` URL shape pinned |
| **FE-L1/L2/L3 (the truth/a11y hardening)** | The pagination buttons' accessible names contain their visible text (WCAG 2.5.3 — "Previous page"/"Next page"); a page beyond the end keeps its controls with the truthful "Showing 0–0 of N" (never a false "No journal entries yet"); the org-switch offset reset during render (the React prev-state pattern; empirically the old effect reset never fired a stale fetch on React 19 + TanStack 5.90 — the fix makes the guarantee explicit, pinned by a real-hook transport-URL spec) |
| **The gate** | backend **1039P/0F/5S** (+14) · vitest **664/664 (78 files)** (+4) · coverage green at the ratchet · tsc 0 · eslint **0E/0W** · live e2e **42/42** (incl. the fresh-DB first-run proof) · rls_smoke 13/13 · mobile-nav **17/17** (eighteenth settlement) · prod-CSP 5/5 · 8 DOM-verified screenshots (`152-159`, the fresh-substrate ledger page 1/page 2 the headline pair) |

### Previous Milestone: P24 Sprint — The Server-Side List Pagination (the Ledger Line Materialisation First Target) ✅ — 2026-11-27 (session 45)

Source: `docs/REMEDIATION_PLAN_2026-11-27_P24.md` (validated against the codebase before execution — every surface hand-audited; every change TDD — RED first). No schema changes (v1.2.2 carries forward); no backend models touched.

| Fix | Impact |
|-----|--------|
| **BE-M1 (the registered big-ticket deferral)** | The additive `?limit=N&offset=M` on the six core list surfaces — the general ledger (line-level, the SQL level: `queryset.count()` + the queryset slice), the entries, documents, contacts, payments and transactions lists (the envelope level). With `limit` absent the response stays byte-identical `{results, count}`; with it the envelope gains `next`/`previous` (absolute URLs carrying limit+offset+the caller's filters) and `count` reads as the **TOTAL** matching rows. Garbage limit/offset are typed 400s; the documented max is 1000 |
| **I1 (the ordering tiebreakers)** | Contacts (`name, id`), payments (`-payment_date, -created_at, -id`) and transactions (`-transaction_date, -created_at, -id`) gained the unique final tiebreaker — Postgres tie order is not stable across executions, so a paginated page boundary could skip or duplicate a tied row; pinned by the forced-tie test (two same-name contacts paginate without skip or dup) |
| **FE-M2/L1 (the ledger UI + the cache trap)** | The shared accessible `TablePagination` (nav landmark, polite live region "Showing x–y of z", boundary-disabled Previous/Next) wired into the ledger client at page size 20 + `useLedger` limit/offset forwarding with the **page identity in the queryKey** (the cache-paging trap: pages would otherwise serve each other's cache) + the live paging e2e (`P24/FE-P1` — Next advances to "Showing 21–36 of 36", Previous returns) |
| **The gate** | backend **995P/0F/5S** (+26) · vitest **660/660 (77 files)** (+18) · coverage green at the ratchet · tsc 0 · eslint **0E/0W** · live e2e **42/42** (+1) · rls_smoke 13/13 · mobile-nav **17/17** (sixteenth settlement) · prod-CSP 5/5 · 8 DOM-verified screenshots (`144-151`, the ledger page 1/page 2 the headline pair) |

### Previous Milestone: P23 Sprint — The Mobile-Nav Drawer Slide Truth + The Vitest Advisory Closure ✅ — 2026-11-27 (session 44)

Source: `docs/REMEDIATION_PLAN_2026-11-27_P23.md` (validated against the codebase before execution — the transition token compile-proven; every fix TDD — RED first). No schema changes (v1.2.2 carries forward); no backend code changes (the P21 suite re-verified 969P/0F/5S on a fresh clone).

| Fix | Impact |
|-----|--------|
| **FE-M1 (the named focus)** | The drawer's `transition-[transform,visibility]` omitted v4's standalone `translate` property — the 300ms slide never interpolated (compile proof: `.-translate-x-full → translate: var(…)`; live probe: `transitionProperty: "transform, visibility"` + `transform: none` — the budget was dead config). Fixed to `transition-[transform,translate,visibility]`; the live re-probe samples **16 intermediate translate values** mid-flight; the drawer now slides |
| **L1 (the animation-contract gate)** | The compiled-CSS gates the 13 prior mobile-nav settlements lacked: the `shell-drawer-transition.test.tsx` spec pins the transition token + positioning contract; the `P23/FE-M1` e2e spec asserts the computed `transition-property` in a real browser at 375px |
| **M2 (the advisory closure)** | `vitest` + `@vitest/coverage-v8` ^4.0.18 → **^4.1.12** (the fixed 4.x line, a minor bump inside the caret range) — **both critical advisories closed** (GHSA-82fw-gwwq-j7x9 + GHSA-qxg6-89mg-rqv8); `npm audit` 20 → 17 findings, **0 critical** (the 17 residual are dev-tier; the production set clean) |
| **The gate** | backend **969P/0F/5S** (re-verified) · vitest **642/642 (76 files)** · coverage green at the ratchet · tsc 0 · eslint **0E/0W** · live e2e **41/41** (+1) · rls_smoke 13/13 · mobile-nav **17/17** (fifteenth settlement — with the slide animating) · prod-CSP 5/5 · 8 DOM-verified screenshots (`136-143`, incl. the drawer captured mid-slide) |

### Previous Milestone: P21 Sprint — The List-Envelope Unification, the InvoiceNow Evidence Stamp, the Cache-Commit Truth & the Banking A11y Batch ✅ — 2026-11-27 (session 42)

Source: `docs/REMEDIATION_PLAN_2026-11-27_P21.md` (validated against the codebase before execution; every fix TDD — RED first). No schema changes (v1.2.2 carries forward).

| Fix | Impact |
|-----|--------|
| **BE-M6 (the envelope)** | Every LIST endpoint returns `{results, count}` — the 7 non-conforming sites unified (the orgs list, fiscal years, the bare-array `/auth/organisations/`, the journal trial balance + entry types, the IRAS tax-code info, the GST return-periods POST); reports keep `{data: {...}}` (lists → results, reports → data); the frontend + e2e + bootstrap migrated; the prerequisite for pagination; the VACUOUS RLS isolation assert fixed (read `.get("data", [])` against a `{results}` endpoint — always passed) |
| **BE-M1** | The bank-account default flag row-locked: `set_default` (org-wide sorted lock — two concurrent calls can no longer leave two defaults), `update`/`deactivate` (locked read + `update_fields` scoped saves — no more full-row clobbers of concurrent `opening_balance` edits) |
| **BE-M2 + M3** | The dashboard cache invalidated by `void_document` + manual journal entries (the P5/H-3 completion), and every mutation-path invalidation/deletion moved to `transaction.on_commit` (a delete inside the transaction re-seeds the stale value in the delete→commit window) |
| **BE-M4** | `invoicenow_sent_at` stamped on a DELIVERED Peppol transmission (stamp-once via the isnull filter) — the evidence column the void/unallocate "restore to SENT" branch reads was never written (dead code) |
| **BE-M5** | `ValidateBalanceView` typed 400s on malformed bodies (non-numeric debit/credit, dict/string `lines`) — was AttributeError/InvalidOperation 500s |
| **FE-H1/H2 + M1/M2/M4/M5** | The banking a11y batch: the Make-Payment Reference input's accessible name; the keyboard-reachable CSV import (`sr-only`, not display:none); the import dialog's unique ids (the co-mounted filters' duplicate `bank-account`); the loader live regions on every remaining surface; the payment-card keyboard contract; the reconcile selection's `aria-pressed` |
| **FE-M3 + L-batch** | The timezone class completion: `isoYearOf` (the GST year read lexically — the local-tz read queried the wrong year's returns) + `localTodayISO` (local calendar day, was UTC); the visible-label ContactPicker (`aria-labelledby`); the dead `accent-primary` token; the always-rendered `aria-controls` regions; playwright `video: retain-on-failure` |
| **The gate** | backend **969P/0F/5S** (+19) · vitest **641/641** (+14, 75 files) · tsc 0 · eslint 0 errors/0 warnings · coverage green at the ratchet · live e2e 40/40 · rls_smoke 13/13 · mobile-nav 17/17 (thirteenth settlement) · prod-CSP 5/5 |

### Previous Milestone: P20 Sprint — The void/transition Lock Completion, the CSV Transaction Poisoning, the E2E First-Run Truth & the Test-Config Ratchet ✅ — 2026-11-27 (session 40)

Source: `docs/REMEDIATION_PLAN_2026-11-27_P20.md` (validated against the codebase before execution; every fix TDD — RED first). No schema changes (v1.2.2 carries forward).

| Fix | Impact |
|-----|--------|
| **BE-H1/H3 + M1/M2** | The locking completion: `void()` locks its affected documents (sorted pre-lock — a concurrently-committed allocation no longer vanishes from `amount_paid`); `transition_status()` locks + re-validates post-lock + `update_fields` (no stale status/totals over a concurrent approval); `allocate()` pre-locks its documents in sorted order (the AB-BA class) |
| **BE-H2** | The CSV import savepoint + the `1E15` magnitude bound — one DB-level poison row (a NUMERIC(19,4) overflow) is a typed row error in `errors[]` while the surrounding rows import (previously an abort-everything untyped 500) |
| **BE-M5 + L-batch** | `create_entry()` invalidates the `account_balance` cache for the touched accounts (the 5-minute stale money read); the `Decimal` F821; the allocate positive guard; the unreconcile org filter |
| **FE-H1/H2 + M1/M4/M7 + L2/L3** | The invoice-form Notes/Terms accessible names; the named back links on /invoices/new + /quotes/new; the ContactPicker blur dismissal (the WAI-ARIA pattern, mousedown still wins); the gst-f5-chart valid ARIA row; `formatDateOnly` with `timeZone: "UTC"` (the date off-by-one for timezones behind UTC); the one-h1-per-page shell; the loading live regions |
| **CFG batch (the owner's named task)** | The coverage ratchet expanded (`src/app/**` + `src/providers/**` measured, per-glob floors, the whole-suite floor RAISED to 71/60/68/71, the `__tests__` helper excluded); playwright `retain-on-failure` traces + the en-SG/Asia-Singapore locale/timezone pins; `test:all` runs the coverage |
| **X-H1 + docs batch** | The e2e first-run truth (the banking helper is contact-self-sufficient + the one-command §9 bootstrap script — a fresh DB's first run is green); DEPLOYMENT §3 parametrized to `$PG_BASE`; the stale counts refreshed in DEPLOYMENT/AGENTS/PAD/ci.yml; the four wrong API-guide routes corrected; the backend `.env.example` decouple caveat |
| **The gate** | backend **950P/0F/5S** (+13) · vitest **627/627** (+8) · tsc 0 · eslint 0E/0W · coverage green at the RAISED ratchet · e2e 40P (first-run green) · rls_smoke 13/13 · mobile-nav 17/17 (eleventh settlement) · prod-CSP 5/5 |

### Previous Milestone: P19 Sprint — The remove_line Truth Gap, the Unallocate Deadlock, the Status-Task Context & the Coverage Floors ✅ — 2026-11-27 (session 38; the P18 header previously sat on this block's gate row — corrected P21)

Source: `docs/REMEDIATION_PLAN_2026-11-27_P18.md` (validated against the codebase before execution; every fix TDD — RED first). One additive schema section (§15c completion — v1.2.2).

| Fix | Impact |
|-----|--------|
| **BE-H1** | `generate_f5`/`review_return` locked (`select_for_update` + atomic, the `file_return` pattern) — a concurrent recompute could regress a FILED statutory record to COMPUTED while `filed_at` stayed populated (the P14/C-2 shape, reopened through a race) |
| **BE-M batch** | `unallocate`/`unreconcile` locked (sibling lock order); `convert_quote_to_invoice` locked (double-convert refused); `add_line` line-number race closed + typed 400; the credit-note cumulative cap locked; header/archived account posting refused at `create_entry` (the TB/ledger divergence closed); `archive_account` locked |
| **BE-M1/M7/L3** | The three remaining Peppol task bodies open the RLS tenant context (org passed explicitly); the production-only `on_commit` dispatch branch test-covered; deleted-org/document tasks classify terminal (no 3x60s retry-to-death) |
| **BE-L batch** | suggest-matches `<uuid>` converter (routing 404); the email status gate (APPROVED invoices only); the exchange-rate seam typed; the return-period UNIQUE race typed |
| **FE-H1 + M2/M3** | The contrast debt: the three `bg-success text-white` badges (1.33:1!) → `text-void` (15.27:1), the `bg-alert` trio likewise, `--color-text-muted` at AA — pinned by new pairing/ratio regression gates |
| **FE-M1/M4/L1/L3** | The nested-Escape fix (the org menu consumes the first Escape; the drawer keeps focus visible); the genuinely-shared `uenSchema` (the invoice customer field normalizes — lowercase UENs no longer false-rejected); `tw-animate-css` imported (the Radix animate utilities that silently compiled to nothing in v4 — a real Tailwind v4-class bug); `hasUnsavedChanges` reset on submit success |
| **Schema v1.2.2 (§15c)** | `django_session` + `django_admin_log` — the `ENABLE_ADMIN` opt-in no longer 500s on a schema-only host |
| **CFG batch** | The CI no-backend e2e job (the always-green 11); the hooks-tier coverage floor at the measured value; `@types/uuid` removed (uuid 13 ships its own types) |
| **Docs truth pass** | DEPLOYMENT.md (the §4 fresh-load count 30 — was 40, measured on a polluted test DB; the collectstatic step for the manifest-bound production storage, in the guide + systemd + Dockerfile; the PG_BASE parametrization; the v1.2.2 ladder rung; the §11 login/ canonical URL); README (stack-table versions, the Key-Files proxy row, Redis required, the Docker cross-reference, ENABLE_ADMIN, the P18 milestone); API guide (the org-PATCH URL fixed to the org-scoped root, the P18 addendum); AGENTS/CLAUDE/PAD/SKILL normalized; the Makefile canonical flags; both `.env.example`s gained ENABLE_ADMIN |
| **The gate** | backend 937P/0F/5S (+23) · vitest 619/619 (+18) · tsc 0 · eslint 0 errors/0 warnings · build:server green · CI + the no-backend e2e job |

### Previous Milestone: P17 Sprint — Concurrency Truth, the 400-Contract Sweep & the Celery Tenant Context ✅ — 2026-11-27 (session 34)

Source: `docs/REMEDIATION_PLAN_2026-11-27_P17.md` (validated against the codebase before execution; every fix TDD — RED first). No new DDL — every fix is application-layer; the one schema change is additive §15c (v1.2.1).

| Fix | Impact |
|-----|--------|
| **BE-H1** | Double journal-entry reversals refused (typed 400, `select_for_update` + re-check) — the second request now sees the reversed state post-lock |
| **BE-H2** | Double payment void refused under the row lock; single void unchanged |
| **BE-H3** | Celery tasks dispatched `on_commit` (never inside the request transaction) and the task bodies open the RLS tenant context (`common/tenant_context.py`) — real workers no longer run as unscoped superusers |
| **BE-M batch** | Typed GST box parsing (400s), bulk-allocation UUID field errors, UEN normalize-then-validate on org PATCH (case-dodge duplicates refused), tax-rate range, 6-dp exchange_rate, reconcile double-match 400, uuid route converters, `select_related` (O(1) list queries), negative-membership cache fix |
| **BE-L batch** | `/admin/` 404s outside DEBUG (settings-gate tested); the Django 6 `STORAGES` manifest migration (WhiteNoise compressed-manifest storage active) |
| **FE batch** | The `--color-success` token (14 dead class usages now compile); the unsaved-changes `beforeunload` guard; the org-selector Radix menu contract; the shared `uenSchema`; redirect-carry on refresh failure; four dead CSP origins dropped; the 6 lint errors cleared (0 errors, 5 parity warnings) |
| **The gate** | backend 882P/0F/5S (+22) · vitest 582/582 (+28) · tsc 0 · eslint 0 errors · build:server green · mobile-nav 17/17 · prod-CSP 5/5 · rls_smoke 13/13 · live e2e 40P |

### Previous Milestone: P16 Sprint — Production Truth (CSP Hydration, the Service-Path Middleware & the Deferred-Contract Sweep) ✅ — 2026-11-26 (session 32)

| Fix | Impact |
|-----|--------|
| **FE-C1 (Critical)** | The production CSP was `script-src 'self'` while every page shipped non-nonced inline bootstrap scripts — **the shipped production app could not hydrate**. Now nonce-based per-request via `src/proxy.ts` + `src/lib/csp.ts` (single source of truth; the app opts into dynamic rendering); gated by the new `scripts/prod-csp-smoke.js` (build standalone, boot, assert nonce + hydration + zero violations — the class the dev-mode suite structurally cannot cover) |
| **BE-H1** | `config/settings/service.py` (the Docker/script API entrypoint) rebuilt MIDDLEWARE from scratch and dropped TenantContextMiddleware + AuditContextMiddleware + CSP + WhiteNoise — every org endpoint would 403 for non-superusers with RLS seeing NULL. Now derived from base; a settings gate asserts the stack in every HTTP-serving module |
| **BE-H2** | The dedicated `POST /payments/{id}/allocate/` endpoint still demanded APPROVED-only (the P14 instalment fix missed the wire serializer) — PARTIALLY_PAID invoices 400'd. Now shares `ALLOCATABLE_STATUSES` |
| **FE-H1** | The dashboard query key was inverted (`["dashboard", orgId]`) — all 10 mutation→dashboard invalidations were silent no-ops. Now consumes `useDashboardMetrics` (orgId-first key) |
| **FE-H2** | Org creation dead-ended: `switchOrg` read the PRE-creation org list from a stale closure and silently skipped the selection. The new `selectOrgById` selects without list state |
| **FE-H3** | The frontend UEN regex rejected the ACRA other-entities form (LLPs like T08LL1234A) the backend accepts — now mirrors all three ACRA forms |
| **BE-M batch** | Payment-row `select_for_update` (TOCTOU); NaN/Infinity box-override rejection + `money()` non-finite guard; the line-total NUMERIC(19,4) bound; atomic create+allocate (no orphaned payments behind 400s); `discount_pct` forwarded on line-add; system tax-code rows read-only; file/amend row locks |
| **FE-M/L batch** | Open-redirect guard on `?redirect=`; the mobile drawer releases its scroll lock at the md breakpoint; `role="dialog"` + broadened focus trap; the e2e serial contract encoded in the Playwright config; the single-flight shared-FAILURE path pinned |
| **Docs truth pass** | Every stale count/version/claim in CLAUDE/README/PAD/SKILL/API guide/DEPLOYMENT corrected; the §17 upgrade note added for existing databases; 7 tracked log files + backup//plan/ debris untracked |

### Previous Milestone: P15 Sprint — Tree Repair, P14 Completion & the Runtime-Role Gate ✅ — 2026-11-26 (session 30)

| Fix | Impact |
|-----|--------|
| **Tree repair** | The interrupted session-29 committed its P14 work to wrong paths (the Payment model destroyed by a serializer overwrite — the backend could not boot); every stranded fix relocated to its canonical home, all P14 RED tests green |
| **C-2 + H-3** | FILED/AMENDED F5 returns are immutable (409, not even `force=true`); the GST period lock refuses back-posted approvals/journals/voids inside filed periods |
| **H-1..H-5** | Allocation cap (no negative amount_due), instalment statuses complete, linked+cap-checked credit notes (IRAS credit-note rule), the GST-registration guard |
| **H-6 + M-6a** | Schema v1.2.0 §17: RLS on all six remaining tenant tables (organisation, user_organisation, role, peppol_settings, tax_code, event_log — append-only); `audit.log_change` pins search_path |
| **C-1 + H-7** | Org creation sets the RLS context before seeding; the whole onboarding path verified LIVE as the non-superuser `ledgersg_app` (13/13 smoke steps; cross-org reads blocked; no-context reads fail closed) |
| **H-8 + H-9** | Django 6.0.11 (the P212 patch bump — the seven-CVE pip-audit register closed) / DRF 3.18.3 / lxml 6.1.3 / WeasyPrint 70 / Next 16.4.6 / zod 4.6.7 (zero known advisories, both production sets — re-proven pip-audit + npm audit at the P212 tree); the Docker path generates a strong per-boot key; service.py gates its key like production |
| **M-1/M-4/M-5/M-10/X-1/H-04b/H-05b** | Honest ACRA/IRAS validators (both M-form lengths; UEN-form GST numbers accepted); the line-item schema (400s); Viewer read-only; tax-code dedupe; XXE-hardened parser; NRIC PayNow masking + masked-echo rejection; F5 override evidence trail |
| **F-A + F-B** | The e2e bootstrap self-creates the F5 return; linked-CN + cap-headroom + real-UEN e2e contracts; single-flight token refresh (the rotation race killed sessions mid-suite) |

### Previous Milestone: P11 Sprint — Accounting Truth & Config Honesty ✅ — 2026-11-23 (session 23)

| Fix | Impact |
|-----|--------|
| **C-1** | Credit notes post REVERSED GL entries (previously invoice-direction — AR debited instead of credited) and NET in the F5 computation; quotes no longer count as supplies (H-3) |
| **C-2** | Production settings boot: the builtin Redis cache replaces the never-installed `django_redis`; `LOG_DIR` is an env knob; `DEBUG=true, DEBUG_TOOLBAR=false` no longer crashes dev (one gate — H-5) |
| **H-1 + M-3/M-4** | The contacts edit dialog prefills from the DETAIL endpoint — uen/peppol_id/address/gst_reg_number arrive with their stored values and a save persists them (previously an unconditional save ERASED them with a success toast); the search debounces |
| **H-2/H-4 + M-1/M-7/M-11/L-2** | The F5 boxes panel reads the real box keys (every box previously rendered "—"), the deadlines envelope and REVIEWED filter are truthful, the dashboard GST payable equals the F5 net GST (was hardcoded 0), the revenue chart takes raw values (was NaN on "SGD x.xx"), single currency prefixes |
| **M-2/M-5/M-6** | Bank-account PATCH without id → 404; the org-settings PATCH is typed (choice fields, clean 400s on garbage); garbage path UUIDs 404 at the routing layer (uuid converters) |
| **M-8** | The audit trigger reads the middleware's request context (ip/user-agent/path were NULL on every row); LOGIN/LOGOUT emission (in the CHECK vocabulary, never emitted) |
| **M-9..M-16 + H-6/H-7 + L-batch** | CI runs coverage + dead steps removed; devDependencies split; `.gitignore` covers `uv.lock`; the Docker path boots (pinned installs, gunicorn CMD, compose credentials, no at-boot migrate); CSP unsafe-* dev-only; root debris removed; `timezone.localdate()`; ledger reversals visible; UEN TOCTOU hardening; permission-gated row actions |

### Previous Milestone: P9 Sprint — Onboarding & Banking Truth ✅ — 2026-11-22 (session 18)

| Fix | Impact |
|-----|--------|
| **O-1** | Organisation creation ships at the route the dashboard's dead-end CTA targeted — a self-serve user could previously not use the product at all (registration creates no org; the CTA 404'd) |
| **B-1/B-2** | Statement import sends real multipart (`JSON.stringify(FormData)` sent `"{}"` — the import could never succeed); reconciliation match suggestions render (envelope + field mapping — the form always said "No matching payments found") |
| **B-3/B-3b** | Payment forms pick real contacts (the Customer field was a raw UUID text input) and settle invoices through inline allocations; the invoice detail's Record Payment deep-links into Banking prefilled |
| **B-4..B-6** | The bank-account dialog ships (the Add buttons were dead); payment Void + transaction Unreconcile give the P5/P6 correction engine its first UI |
| **C-1/C-2** | The quote-conversion envelope is pinned and read (the flat read routed to `/invoices/undefined` on every conversion); the invoices list shows invoices (quotes/bills no longer render as invoices) |
| **C-4** | Seeded accounts are filterable: the seed backfills `account_type` (the invoice form's dropdown was empty on fresh orgs) and the bank accounts are reachable via `is_bank` |
| **D-1..D-4** | The aged report honours its as-at date; the dashboard's invented GST boxes/trends are removed; the dead CTAs route to /reports |
| **C-3/B-7/S-1..S-4** | InvoiceNow transmits invoices only (an APPROVED quote could be delivered as a UBL Invoice — type gate + permission parity); tolerance/date NameError-500s are 400s; transport faults keep sessions; XSD fails closed; the stale root requirements.txt retired |

### Previous Milestone: P5 Sprint — Truth Restoration (Repo Hygiene, Real InvoiceNow, Accounting Integrity & Real Dashboard Data) ✅ — 2026-11-21 (session 11)

Built on the independent audit (`docs/ledgersg-audit-report.md`; every Critical/High re-verified in source):

| Fix | Impact |
|-----|--------|
| **C-1/C-3/H-9** | `.env`/`.env.local`/`.pyc`/`dist/`/`.bak` untracked (the P4 `git add -A` had re-committed the env files); CI DB password generated per run; `testing.py` reads `DB_*` from env |
| **C-2 + seam bug** | `send_invoicenow` creates a real transmission log + queues the task; `invoicenow-status` reports real rows; **the task passed a LOG id to `transmit_invoice(invoice_id)` — auto-transmit could never succeed**; cleanup never deletes DELIVERED/REJECTED (IRAS 5-year retention) |
| **H-1** | `allocate()` persists `document.amount_paid` — outstanding AR/AP and `amount_due` were permanently overstated (amount_paid never left 0) |
| **H-2** | payment `void()` posts a reversing journal entry (create_reversal, open-period date fallback) and releases allocations with document status restoration |
| **H-4** | control-account resolution is exact and fail-closed: AR 1200 / AP 2100 / GST input 1600 / GST output 2600 (the old `.first()` broad-match posted output tax to 2200 Accrued Expenses) |
| **H-5/H-6** | `add_line` stores the 2dp GST base as line_amount and a 2dp total; `create_entry` enumerates lines (duplicate dicts crashed the unique constraint) |
| **H-3/H-10** | dashboard cache invalidated by mutations (approve/void, payments, GST filing); alerts view computes real overdue/unreconciled/unpaid counts |
| **M-5/M-6/M-7** | GST registration seeds the control accounts (dead guard fixed); `update_organisation` allow-listed; dead sequence code removed |
| **C-5 (part 1)** | invoices list page renders real `useInvoices` data with truthful states; hook retyped to the real backend row shape |

### Previous Milestone: P4 Sprint — Cross-Reload Session Persistence & Suite Depth ✅ — 2026-11-21 (session 9)

Sessions now survive page reloads/new tabs/browser restarts, and the auth client can no longer be tricked into pointless refreshes:

| Fix | Impact |
|-----|--------|
| **E-1 backend** | `login/register` set the refresh token as an **HttpOnly cookie** (`Path=/api/v1/auth/`, SameSite=Lax, Secure=!DEBUG, 7d), `refresh` accepts body **or** cookie (rotation+blacklist identical, response re-sets the rotated cookie), `logout` blacklists whichever credential is present and expires the cookie, `change-password` expires it too (revoke-all); body flow unchanged for API clients (8 contract tests → 14 with the hint suite) |
| **E-1 frontend** | `fetchWithAuth` refreshes on a **cold 401** (no in-memory access token) and retries — the `&& accessToken` guard that dropped every reload is gone; the login body tokens stay unchanged |
| **E-1 refinement** | Evidence-gated refresh: a non-secret, JS-readable `session_hint` cookie (set alongside the refresh cookie; expired on logout/password-change/failed cookie-refresh) gates the client's refresh attempt — anonymous 401s (bad credentials) propagate to the caller instead of flooding the refresh rate limit and swallowing the login form's error behind a hard redirect (root-caused from the e2e run; 3 vitest + 6 pytest regression tests) |
| **E-5** | Session-persistence e2e spec: reload survival, post-reload client navigation, logout-kills-session (16 e2e total: 9 always + 7 gated); logout affordance added to the shell footer |
| **Rates** | Login limits became settings knobs (`LOGIN_RATELIMIT_IP/USER`; production defaults unchanged 10/min + 30/min; development 60/min for the e2e budget) via `config/ratelimits.py` dotted-path callables |
| **E-2/E-3/E-4** | Docs truth pass (README/PAD/CLAUDE/AGENTS/ledgersg_SKILL), root `.env.example` index, DEPLOYMENT.md cookie-flow + reload-persistence checklist |

### Previous Milestone: P3 Sprint — Monetary Capacity, Truthful Invoice Form & Suite Depth ✅ — 2026-11-21 (session 7)

Money now fits the business model (S$1M GST threshold), the New Invoice form actually creates documents, and both frontend suites gained real depth:

| Fix | Impact |
|-----|--------|
| **C-1/H-03** | All 47 monetary columns widened `NUMERIC(10,4)` → `NUMERIC(19,4)` (schema v1.1.0): the old width capped every value at S$999,999.9999 — **below the GST registration threshold** — so F5 Box 13 and ≥ S$1M lines/journal amounts overflowed (verified live). §16 ships the idempotent in-place migration (incl. the `amount_due` generated-column drop→widen→re-add sequence); the conformance gate now asserts numeric precision; `add_line` applies `discount_pct` server-side |
| **D-1** | New Invoice form submit was a TODO stub (`console.log` + mock UUID) with `useCreateInvoice` dead code — now wired: per-line posting-account select, pure contact+document payload adapter, error banner, server-authoritative recalculation |
| **D-2** | `useInvoicePDF` read the token from `localStorage` (zero-JWT-exposure violation AND `Bearer null` → 401 on every download) — now `api.blob()` shares the single fetch+refresh auth path |
| **D-3** | Tax-code dropdown + preview use the server rows in force on the document's date (`?effective_on=` wiring); backdated documents preview at the right rate; invalid server rates fail closed to 0, never 9% |
| **D-4/D-5** | Backend `.env.example` complete (15/15 settings-read vars incl. `ALLOWED_HOSTS`); e2e suite 6 → 13 tests (auth + invoice-form specs, `E2E_API_URL`-gated, `npm run test:e2e:full`); +25 vitest tests; fresh-host `docs/DEPLOYMENT.md` |

### Previous Milestone: P1 Sprint — Green Suite & Contract Truth ✅ — 2026-11-21 (session 3)

The 26 documented `test_api_endpoints.py` fixture failures were fixed and the suite went fully green (499P/0F/5S); the fixture pass unmasked and fixed three real endpoint bugs:

| Fix | Impact |
|-----|--------|
| **A-1** | Org fixture sets `UserOrganisation.accepted_at` — the tenant middleware requires accepted memberships (25 of the 26 failures were this one omission) |
| **A-2** | `DocumentSummaryView`: real `DOCUMENT_TYPES` vocabulary, enum-correct outstanding set (`PARTIALLY_PAID`, not `PAID_PARTIAL`), `total_incl` (not phantom `total`), Decimal-safe empty sums; same enum sweep in `deactivate_contact` |
| **A-3** | CoA trial balance aggregates `journal.line` — the schema has no `coa.account_balance` view |
| **A-4** | `ValidStatusTransitionsView` accepts the `org_id` kwarg its route passes |
| **A-6** | `pyproject.toml` declares `django-celery-beat==2.9.0` + `django-ratelimit` — clean-venv install + `manage.py check` now works end-to-end |
| **A-7/8/9** | `.env.example` for both apps; `.env` files gitignored + untracked; schema header v1.0.2 |

### Latest Milestone: P0 Remediation Sprint ✅ — 2026-11-21

All four Critical findings from the independent code audit were fixed test-first:

| Fix | Impact |
|-----|--------|
| **C-04** | `wrap_response` re-raises; journal posting inside the approve atomic block — no more partial commits |
| **C-02** | Void creates a real reversal entry; `void_reason` persisted; `PARTIALLY_PAID` voidable |
| **C-03** | RLS `SET LOCAL` executes inside a request-spanning transaction — tenant isolation actually applies under autocommit |
| **C-01/H-14** | GST F5 rebuilt on `invoicing.document*` with IRAS box convention; state machine `DRAFT→COMPUTED→REVIEWED→FILED→AMENDED` persists |
| **H-01** | Trial balance / account balance endpoints work (FK + `is_posted` fixes) |
| **H-05** | Refresh-token rotation + blacklist (schema §15b); logout and password-change revoke |
| **H-06/H-07** | Production SECRET_KEY gate; rate limiting default-on |
| **M-01** | Schema–model conformance gate in CI (`tests/invariants/test_schema_conformance.py`) — caught and fixed drifted `ExchangeRate`/`OrganisationSetting` models |

**Deferred:** H-02/H-03/H-04/H-08/H-10/H-11/H-13, M-02…M-16, L-*, I-* — full register in `docs/REMEDIATION_PLAN_2026-11-21.md` §4.

### Latest Milestone: API Contract Standardization & 500 Error Investigation ✅ COMPLETE (2026-03-15; superseded in part by the 2026-11-21 audit)
**Date**: 2026-03-15
**Status**: API contracts standardized, "500 error" myth debunked.

| Achievement | Impact |
|-----|--------|
| **API Contract Fix** | 9 endpoints standardized to {results, count} format |
| **8 Contract Tests** | New TDD test suite validates API contracts |
| **500 Error Investigation** | Debunked myth - no actual 500 errors exist |
| **Root Cause Found** | Test fixture issues cause 403s, not production bugs |

**Key Finding**: The "500 errors in journal/invoice endpoints" mentioned in documentation do NOT exist. What exists are:
- **403 Forbidden** errors caused by pytest fixture isolation issues  
- The production API works correctly (verified with direct testing)
- Tests using `auth_client` + `test_organisation` separately can fail due to RLS

**Critical Finding**: HttpOnly cookies break automation tool session persistence. **Solution**: Hybrid approach (API for auth/data, UI for verification only).

### Previous Milestone: SMB Workflow Hardening ✅ COMPLETE
**Date**: 2026-03-10
**Status**: 100% Double-Entry Accuracy Verified across Lakshmi's Kitchen (12mo) and ABC Trading.

| Fix / Alignment | Impact |
|-----|--------|
| **Ghost Column Fix** | Removed invalid timestamp/audit fields from Peppol models to match SQL exactly. |
| **Journal Filter Fix** | Eliminated incorrect `is_voided` reference in `JournalService` posting loop. |
| **Accounting Engine** | Ledger now reflects all transactions (Invoices → Approval → Payment). |
| **Reporting Accuracy**| Real-time SQL aggregations for P&L/BS verified with 100% precision. |
| **Test Results** | **789 unit tests** + **3 authoritative workflows** passing. |

---

## 🧪 Testing Strategy

### E2E Workflow Validation (Recommended Approach)

**Session persistence note (P4/E-1 + P13 correction)**: real-browser
automation (Playwright, full browser contexts) DOES carry the HttpOnly
refresh cookie across navigations and reloads — the green session-persistence
e2e specs prove it. The hybrid API approach below remains the right tool
for cookie-less CLI drivers (curl, agent-browser's request mode) and for
efficient bulk data setup.

**Hybrid Approach (cookie-less CLI drivers):**
```
┌─────────────────────────────────────────────────────────────┐
│  AUTHENTICATION (API)                                       │
│  • POST /api/v1/auth/login/                                 │
│  • Store access_token in memory                              │
│  • Skip HttpOnly cookie dependency                          │
└─────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┴───────────────┐
              ▼                               ▼
┌─────────────────────────┐         ┌─────────────────────────┐
│  DATA CREATION (API)    │         │  UI VERIFICATION        │
│  • Journal entries      │         │  • Dashboard views      │
│  • Contacts             │         │  • Screenshots          │
│  • Invoices             │         │  • Visual assertions    │
│  • Payments             │         │                         │
└─────────────────────────┘         └─────────────────────────┘
```

**Why cookie-less drivers need the hybrid approach:**
- Access token stored in JavaScript memory (not accessible to CLI drivers)
- Refresh token in HttpOnly cookie (not attachable by curl-style clients)
- Result: those drivers must re-login via the API and carry the bearer token

**Standardized Validation Workflow:**
1. **API Login**: Get tokens via `POST /api/v1/auth/login/`
2. **API Data Creation**: Create all test data via authenticated API calls
3. **UI Verification**: Use Playwright for screenshots and visual checks only
4. **API Cleanup**: Delete test data via API

**Tools by Use Case:**
- **Quick checks**: agent-browser (single page only)
- **Full E2E**: the Playwright live suite (`npm run test:e2e:full`)
- **Visual regression**: Playwright with hybrid approach
- **CI/CD**: Hybrid approach with headless Playwright

---

## 🎓 Lessons Learned (2026-03-14 Update)

### E2E Testing Lessons

1. **Session Persistence is Hard**: HttpOnly cookies designed for security break automation. JWT access tokens in JavaScript memory are ephemeral. **Solution**: API-first authentication, UI only for verification.

2. **API Contracts Must Be Explicit**: Frontend expected `{results, count}`, backend returned `[]`. This broke entire Banking module. **Solution**: Schema validation, integration tests, shared contracts.

3. **Hybrid Testing is Powerful**: API for data, UI for verification. Best of both worlds. More reliable than pure UI, more visual than pure API.

4. **Tool Selection Matters**: 
   - agent-browser: Quick manual checks only
   - Playwright: Full automation with hybrid approach
   - Pure UI: Fragile, avoid for complex workflows

5. **Documentation ≠ Reality**: Test counts differed from README. Schema counts differed from PAD. Always validate against actual code.

### Previous Lessons (2026-03-10)

1. **Model Inheritance Hygiene**: Inheritance in Django is a "greedy" operation. In a SQL-First project, inheriting from `TenantModel` blindly will inject `created_at` and `updated_at` fields into your SQL queries. If the DB schema doesn't have them, the request will fail with a `ProgrammingError`.
2. **Side-Effect Determinism**: Approval is the explicit gateway to the General Ledger. This ensures that financial integrity is maintained even if operational data (DRAFT invoices) is noisy.
3. **Conflict Resilience**: Recent fixes to align `JournalService` and `Peppol` models with the SQL schema reinforce the stability of previous Meridian (Workflow 3) remediations. No regressions or conflicts were introduced.
