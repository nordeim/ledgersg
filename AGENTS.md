LedgerSG Project Status — Comprehensive Summary
Executive Overview
LedgerSG is a production-grade, double-entry accounting platform purpose-built for Singapore SMBs with IRAS 2026 compliance. The platform has undergone significant development across multiple phases, achieving enterprise-grade security, comprehensive test coverage, and a complete banking UI.
---
Current Status (2026-12-09 — P144 remediated; see the sprint-patterns
sections at the bottom of this file for P0-P100 and the README status
table for the live numbers. P144 was THE READ-ONLY-TRANSACTION DOCTRINE
FOR SAFE-METHOD REQUESTS [audit 1's F-05 deeper half — the register's
head, the PDF route's named closure; CODE-ONLY, NO schema change —
v1.2.35 holds, the census UNCHANGED at 39 objects / 129 policies /
34 covered tables; backend 2515 → 2522 (+7 the doctrine suite
tests/security/test_read_only_transaction_doctrine_p144.py), web 1005
+ e2e 85 UNCHANGED: every safe-method HTTP request (GET / HEAD /
OPTIONS) now runs inside a SET TRANSACTION READ ONLY transaction at
the TenantContextMiddleware's C-03 request-spanning seam — the FIRST
statement inside each of the middleware's FOUR transaction sites
(the unauthenticated org-scoped branch, the authenticated
non-org-scoped branch, the no-org-id branch, the main org-scoped
branch) marks the transaction read-only for safe methods: a GET can
never write, never take a row lock, and is bounded by the P134 role
timeouts (statement_timeout 30s + idle_in_transaction_session_timeout
60s on ledgersg_app); write methods (POST / PUT / PATCH / DELETE)
keep the read-write shape unchanged; the PDF route — the audit's
named surface, a GET — is the doctrine's exhibit A: the read-gather
+ the template render + the WeasyPrint write_pdf all execute inside
a provably read-only, time-bounded transaction (no PDF-route code
changes — the doctrine closes the class at the middleware seam, the
audit's own fix text: "render PDFs in a read-only view using SET with
a short-lived transaction"); the doctrine's suite: the GET/POST
read-only pair (the transaction's own current_setting probe read
from inside the middleware's get_response), the GET-shaped write's
typed 25006 read_only_sql_transaction DB refusal (the live-probe
class reproduced through the middleware), the POST write-completes
pin, the two auxiliary branches (the NULL-RLS unauthenticated GET +
the non-org-scoped authenticated GET — the doctrine is uniform
across every transaction the middleware opens), and the static
four-call-site source gate (the byte-pin pattern); the live PG-17
probes pinned the design ground: SET TRANSACTION READ ONLY honors
first-statement placement, SET LOCAL still lands inside a read-only
transaction (the RLS GUC pair keeps working), and inside a SAVEPOINT
the read-only attribute scopes to the subtransaction only (the
pytest shape — the doctrine reproduces faithfully under test while
the outer test transaction stays read-write); the write-shape
census validated at HEAD: no GET view in the tree writes (the
audit-log CSV export is a read by its own doctrine — audit_log.py:142;
the banking suggest-matches GET, the reporting/coa reads, the PDPA
GET trio are all reads; the auth namespace is not org-scoped and
never opens a middleware transaction) — the full 2522-test suite is
the systematic backstop and ZERO existing tests moved: the census
found no GET-writing surface]. P143 was THE TWO REGISTERED E2E JOURNEYS
[the P142 plan's §4 register rows 1 + 5, posture-only — NO schema
change, v1.2.35 holds, the census UNCHANGED at 39/129/34: THE PASSKEY
PASSWORDLESS E2E JOURNEY — the register's head, the
virtual-authenticator shape: the CDP virtual authenticator carries the
whole ceremony through the real UI — the password login, the settings
passkey add, the logout, then the email-ONLY "Use a passkey instead"
alternate submit (the password field NEVER touched — the possession
proof is the only factor) → the email-only begin → the browser's
assertion against the allow-list → the finish's JWT pair → the
honored-redirect landing (the P16/FE-M1 doctrine: the
logout-from-settings journey carries ?redirect=/settings/ and the
passwordless login honors it exactly as the plain and passkey logins
do) → the P139 teardown doctrine's password-re-auth'd passkey removal
+ the plain-login re-verify (every later spec's login stays
single-factor) + THE FORCED-RESET E2E JOURNEY — the P141-registered
dedicated-pair + corpus-minted shape at last executed: the
e2e-full-runner's forced-reset legs mint a DEDICATED second per-run
pair (e2e-fr-…@ledgersg.sg) whose email is the breach corpus's single
sha256 line (/tmp/ledgersg-e2e-breach-corpus.txt), restart the
daemonized backend corpus-equipped (BREACH_EMAIL_CORPUS_FILE — the
env overrides the .env's empty knob), register the pair, and RESTORE
the plain corpus-off backend at teardown (removing the minted corpus
file; a host whose backend was not started the daemonized-runserver
way fails SOFT — the spec skips visibly); the journey: the corpus-hit
FIRST login COMPLETES (the P141 doctrine — the trio fires mid-login)
→ the SECOND login refused with the typed password_reset_required
(escalation copy verbatim, never the generic wrong-password mask) →
the forgot-password cure (the log-channel token → the confirm) → the
new-password login completes → the old password refused (the P141
semantics proven end-to-end through the REAL corpus screen); the
runner's restart also truncates /tmp/backend.log before the fresh
daemon (the §7a OOM doctrine now rides the runner itself); backend
2515 + web 1005 UNCHANGED (the posture-only proof — zero
production-code changes), e2e 83 → 85 (15 always + 70 backend-gated)].
P142 was THE PASSKEY PASSWORDLESS LOGIN +
THE WEBAUTHN LOGIN-PATH GATE REPAIR + THE ORCHESTRATOR COLOUR-CONSTANT
BYTE PIN [the register's head + this session's own live find + the
display-mangling trap's structural closure, riding the schema rung
v1.2.35 CONSTRAINT-ONLY (core.webauthn_challenge.kind's CHECK admits
'passwordless' — the domain census UNCHANGED at 39 objects / 129
policies / 34 covered tables): the email-identified, password-free
ceremony — the email identifies, the passkey's possession proof
authenticates, the password is never involved; the no-enumeration
synthesized options (unknown emails / inactive accounts / passkey-less
users ALL answer the SAME 200 decoy shape, no challenge row minted —
the request_password_reset always-calm doctrine applied at the ceremony
boundary); the login_user gate family at the begin (the lockout gate
+ the P141 forced-reset gate); the finish's passwordless kind mints the
JWT pair + the LOGIN audit row + the breach-screen rider; + THE LIVE
FIND: begin_login re-verified the password through authenticate()
DIRECTLY — never login_user's gate family — so the P101 lockout and
the P141 forced-reset escalation were BYPASSABLE through the direct
passkey two-factor path (proven live on the dev stack: the locked demo
account's password login refuses account_locked while the direct
webauthn begin passes the verdict); the gates now ride begin_login +
screen_login now fires at finish_assertion's login mint (the calm
rider at EVERY login-path session mint) + THE DISPLAY-MANGLING
TRAP'S CLOSURE: the planning walk's "P128 colour regression" was
itself a display artifact (the shell transport eats the literal
styling sequences — the constants were always styled, verified
transport-safe against the P128 parent); the p110 gate's new byte pin
asserts the true on-disk bytes so a mangled display checks the gate
instead of investigating a phantom. P141 was THE BREACH-ALERT FORCED-RESET
ESCALATION + THE DOCKER CENSUS-COHERENCE REPAIR [the P140 plan's §4
register row 1 — the P138 breach-corpus screening's escalation half,
riding the schema rung v1.2.34 COLUMN-ONLY (core.app_user.
password_reset_required_at — the domain census UNCHANGED at 39
objects / 129 policies / 34 covered tables, the P137 column-only
precedent): the alert trio (the security-alert email + the BREACH_ALERT
audit row + the breach_alerted_at once-stamp) now ALSO stamps the
forced-reset demand — a corpus-hit user's password is presumed
compromised (NIST 800-63B §5.1.1.2 — evidence of compromise demands
the credential's retirement, not just a notification email), and
login_user refuses the flagged user with the typed
password_reset_required (AFTER the password verdict — never an
oracle, the lockout counter untouched; BEFORE the second-factor gates
— the password itself is the suspect credential, the session must
never mint; BEFORE the calm breach screen — a fresh-hit user's FIRST
login completes, the trio fires mid-login, the NEXT login is refused:
the register's own "forced password reset on the next login"
semantics) until a password change clears it: confirm_password_reset
(the mailbox-proven path) or change_password (the old-password-proven
settings path); the operator unlock NEVER clears it (the orthogonality
pin — unlock_member_account clears the lockout only). The web half:
the login page's password_reset_required branch renders the escalation
copy routing to the forgot-password link (the account_locked
precedent: never masked as the generic wrong-password). THE DOCKER LEG
— this session's own live find, a REAL container-path blocker: the
contained stack's fail-closed census cluster sat TWO RUNGS STALE
(docker-initdb/02-test-db.sh's EXPECTED pair + tests/
check_docker_health.py's constants + the three static pins at
p98/p104/p106, all at 37/123 while the p110 gate's own live
ON_ERROR_STOP load moved to 39/129 at P139 — the two clusters share
no gate, which is exactly how the drift survived four green sprints);
a fresh container first-boot of the current schema would ABORT in
verify_or_die and the db container would crash-loop on a
CORRECTLY-loaded database, and a booted stack would read
false-unhealthy from the orchestrator's health subcommand. Repaired
(37/123 → 39/129 + the self-test fakes in step) + the NEW
cross-cluster coherence gate (test_docker_backend_stack_p141.py:
the health-check pair + the initdb pair must equal the p110 live-load
census pair — the drift class structurally closed). +23 backend
tests → 2486, +3 web tests → 1000, e2e unchanged at 83]. P140 was
THE MFA POSTURE COMPLETION
[the P139 plan's register rows 1 + 2, posture-only — NO schema
change, v1.2.33 holds: THE MFA E2E JOURNEY — the register's row 1,
the TOTP second-factor walk through the real UI (e2e/mfa.spec.ts,
backend-gated: the enroll → the recovery-code reveal → THE
RECOVERY-CODE FALLBACK LOGIN → the anti-replay-safe totp login →
the password-re-auth'd disable teardown — the passkey spec's TOTP
sibling, the FIRST factor never had one) riding e2e/totp.ts (the
RFC-6238 arithmetic on Node's own crypto, its vitest suite pinned
to pyotp's own arithmetic — the backend verifier's own library) +
THE P136 MFA-TRIO RATELIMIT RETROFIT — the register's row 2, posture
parity: the four settings knobs (MFA_ENROLL_RATELIMIT_IP/USER +
MFA_CONFIRM_RATELIMIT_USER + MFA_DEACTIVATE_RATELIMIT_USER) + the
four dotted-path callables + the three view decorators, the enroll
pair method-scoped to POST (the shared GET+POST view's status read
stays unlimited — every authenticated GET in the tree is unlimited,
the P139 webauthn-list precedent); the retrofit's REAL gap: the
deactivate's password re-auth calls authenticate() directly,
BYPASSING the P101 account-lockout gate entirely — the per-user
knob is that surface's own gate + THE RECOVERY-CODE LOGIN
ENABLEMENT (the planning walk's own find: the login totp_code
input's maxLength=6 physically blocked the 10-char single-use
recovery code — a user who lost the authenticator could not sign
in through the web app even though the backend supported the
fallback — the input now takes both); +9 backend tests → 2463,
+10 web tests → 997, e2e 82 → 83]. P139 was THE WEBAUTHN/PASSKEY
SURFACE [audit 2's H-02's THIRD leg — the audit fix list's LAST auth
leg, "WebAuthn for approvers/admins", riding the schema rung
v1.2.33 — two tables + one column + two vocabulary words (the
census 37 → 39 objects / 123 → 129 policies / 32 → 34 covered):
core.webauthn_credential [the COSE public key — public by design,
never sealed; the sign_count
monotonic counter — the clone-detection doctrine; the revoke residue]
+ core.webauthn_challenge [the Fernet-SEALED server challenge —
single-use, 120s TTL, the registration/login/step_up kinds] +
core.app_user.mfa_step_up_at [the user-level step-up stamp, written by
BOTH factor paths] + the MFA_PASSKEY_ADDED/MFA_PASSKEY_REMOVED
vocabulary words; the webauthn_service (the maintained
webauthn==3.0.1 verifier — no hand-rolled CBOR) + the seven
/auth/webauthn/ endpoints + the login factor (the typed
webauthn_required 401 — AFTER the password verdict, never an oracle;
a confirmed TOTP device WINS the precedence) + the step-up window via
the passkey (the refusal's details.factor drives the prompt) + the
MANDATORY-PRIVILEGED-ROLE ENFORCEMENT (the seven control flags —
the grant-time gate privileged_mfa_required: the target member must
ALREADY carry a confirmed second factor; the invitation bootstrap
deliberately grandfathered); the web half — the Security-keys-&-passkeys
card + the login page's passkey step + the StepUpPrompt webauthn mode;
the e2e posture — the CDP virtual-authenticator journey (register →
logout → the typed refusal → the assertion ceremony → the teardown
restore); +56 backend tests → 2454, +14 web tests → 987, e2e 81 → 82].
P137/P138 was THE PER-OPERATION MFA
STEP-UP + THE BREACH-CORPUS SCREENING [audit 2's H-02's second leg —
the P137 register re-executed whole by session 286/P138 after the
session-284 tree was lost to the sandbox reset, riding the schema
rung v1.2.32 — columns + vocabulary only, the census UNCHANGED at
37/123/32: the 5-minute step-up window (the typed 403
mfa_step_up_required at the four seams — filing / payments /
exports / role grants — the refusal IS the disclosure) + the POST
/auth/mfa/step-up/ endpoint + the breach-corpus screening (the
HIBP-shape readers + the calm login screen + the daily sweep + the
NIST-800-63B validator at both consumption sites) + the
security-alert email + the §P136 app-role grants belt-and-braces;
+48 backend tests → 2398, +12 web tests → 973, e2e 81 unchanged].
P136 was THE MFA/TOTP CORE [audit 2's H-02's
first leg — the opt-in TOTP enrollment + the login second factor + the
recovery-code set + the E098 secret envelope, riding the schema rung
v1.2.31 — the first new TABLES since v1.2.10 (core.totp_device +
core.totp_recovery_code in the P133 token-artifact class: the audit
triggers + the secret/code_hash payload redaction ride the rung; the
domain-object census 35 → 37, policies 117 → 123, covered tables
30 → 32): the enrollment (the Fernet-sealed secret under
MFA_ENCRYPTION_KEY — the E098 boot gate is the E097 mirror: invalid
key / sealed-rows-no-key / rotation drift — shown ONCE with the
provisioning URI + the web QR), the confirm (the 8 single-use recovery
codes — raw shown ONCE, sha256 stored) + the MFA_ENABLED/MFA_DISABLED
audit rows, the login gate AFTER the password verdict (the typed
mfa_required 401 — never a password oracle; the device-scoped
5×/15-min lockout; the RFC-6238 anti-replay timestep counter; the
recovery-code fallback), the deactivate password re-auth (a stolen
access token alone cannot strip the factor); the LoginSerializer's
optional totp_code + the three /auth/mfa/ endpoints; the web half —
the login page's second-factor step + the settings MFA card; +48
backend tests -> 2350, +11 web tests -> 961, e2e 81 unchanged]. P135
was THE WARNING-ENVELOPE PROPAGATION [audit 2's H-03's envelope legs + M-05's UI half + audit 1's I-03 —
NO schema change (read-time computed surfaces only, v1.2.30 holds):
H-03's envelope legs — the GST detail serializer's statutory warnings
list gains the legacy-fallback hard warning (every API consumer —
detail GET / generate-recompute POST (the audit's named
"recompute-time hard warning") / file POST / review / pay envelopes —
carries the count + the misstatement consequence + the two remedies;
quiet at 0; the FILED record's disclosure persists on every later
read) + the filer-runbook note (DEPLOYMENT §12.8); M-05's UI half —
the OriginMismatchWarning guard on the web Shell (the P127 dev
host-split cookie quirk's operator-facing guard: the http-guard —
production https shapes never fire; the canonical-host guidance
banner; + the DEPLOYMENT §9 canonical-host paragraph + the
.env.example note); I-03 — the tax-invoice issuance-duty disclosure
on the invoice detail serializer's new warnings surface (the >30-day
approved_at-vs-tax-point lag discloses the IRAS 30-day issuance-duty
breach — DISCLOSURE ONLY, never a block; quiet within 30 days + quiet
unissued; the cash-discount half registered forward — no data-model
field exists, not fakeable); +10 backend tests -> 2302, web 945 -> 950
(the origin-mismatch guard), e2e 81 unchanged]. P134 was THE REQUEST-TRANSACTION
GUARDRAILS + THE FILED-PERIOD BLOCKING SEMANTICS + THE AUDIT-EMIT
METRICS SEAM [audit 1's F-05 executable half + F-01 option (2) +
audit 2's M-02 rider, riding the ONE schema rung v1.2.30 — role-level
guards only, NO DDL on any table, 35/117 UNCHANGED: F-05's executable
half — the app-role DB timeouts rung (ALTER ROLE ledgersg_app SET
statement_timeout = '30s' + idle_in_transaction_session_timeout =
'60s' — the C-03 request-spanning transaction is bounded by something
now) + the PDF-route time-budget tripwire; F-01 option (2) — the
filed-period BLOCKING semantics: the unacknowledged crossing answers
the TYPED 409 tax_point_filed_period_ack_required whose refusal body
IS the disclosure; the acknowledged retry carries
acknowledge_filed_period: true (three serializer surfaces + the
service gate + the acknowledged audit marker); the CREATE path's
statutory-lock discovery pinned (the period lock refuses the whole
create before the allocation leg — the bypass premise false at this
tree); the web confirm-retry on both payment forms; M-02's rider —
the emit-metrics seam: the process-local counter registry + the emit
wiring + the health endpoint's audit_emit block on BOTH bodies (the
observability-outage trap honored); +26 backend tests -> 2292, web
939 -> 945 (the two payment forms' confirm-retry flows), e2e 81
unchanged]. P133 was THE AUDIT-COVERAGE CLOSE (30/34)
+ THE CI + DEMO-IMAGE HARDENING + THE OVERRIDE SURFACE RIDER [audit
2's M-01's third ladder rung — THE CLOSE — + audit 1's F-08 + F-09 +
audit 2's M-03's surface rider, all riding the ONE schema rung
v1.2.29 — M-01's third rung: the six transient security-artifact
audit triggers (core.email_invitation — org-anchored; the org-less
password_reset_token + email_verification_token — the name-guarded
NULL anchor; core.consent_record; core.pdpa_breach_log;
gst.peppol_transmission_log) extend the DB audit coverage 24 -> 30
tables — THE LADDER'S CLOSE: the four deliberate exclusions (audit.event_log
— the trail itself — + the non-UUID PK static catalogues core.currency,
coa.account_type, coa.account_sub_type) are the FINAL design posture;
the audit.log_change token_hash REDACTION extension
(the sha256 hex never rides a payload); the §17g search_path re-pin
rides the rung (the P132 live-catch lesson institutionalized); the
p110 fresh-boot gate's ordering catch (the rung rides AFTER the P104
end-of-file table blocks); F-08: the CI workflow's top-level
permissions: contents: read + all 16 uses: lines SHA-pinned with the
Dependabot-readable # vN comments; F-09: the demo image's fail-closed
DB_PASSWORD gate (unset/empty/historical default each refuse start) +
the psql -v pw=… :'pw' placeholder quoting + the trust scoped to the
postgres OS user + the HF doc's demo-only doctrine; M-03's surface
rider: the web PeriodLockOverrideCard + the audit-log-card
PERIOD_LOCK_OVERRIDE filter option + the backend filter regression
seam; +31 backend tests -> 2266, web 932 -> 939 (the card's 6 + the
dropdown row) + e2e 81 unchanged; schema v1.2.29 — 35/117 UNCHANGED
(triggers + the function CREATE OR REPLACE + the search_path
re-pin)]. Prior — P132 was THE AP-SECRET ROTATION RUNBOOK +
THE CSV COMPANION DISCLOSURE + THE EMIT CLASSIFICATION TABLE + THE
AUDIT-COVERAGE CORE/GST RUNG [audit 2's M-06 + M-07 + M-02 + M-01's
second ladder rung, all riding the ONE schema rung v1.2.28 — M-06:
the AP-secret envelope's dual-read rotation window
(AP_ENCRYPTION_KEY_PREVIOUS, decrypt-only — old-key tokens keep
transmitting while rows re-seal under the new primary) + the
ledgersg.E097 production boot gate (invalid key / sealed-rows-no-key
/ rotation-drift each fail the boot) + the DEPLOYMENT §12.6 rotation
runbook; M-07: the audit-log CSV export's companion response header
X-LedgerSG-Changed-Fields-From (absent = full coverage; the CSV body
stays byte-identical — the digest gate pins it); M-02: the four
critical emit flips (PDPA / breach-log / email-invitation emissions
ride critical=True inside their atomic blocks — the mutation and its
audit row are atomic) + the §12.7 published emit classification table
+ the log-keyed alerting convention; M-01's second rung: the six
core/gst audit triggers (app_user with the password REDACTED from
the payload and org_id NULL — the name-guarded org-less fallback —
exchange_rate, document_sequence, organisation_setting,
threshold_snapshot, organisation_peppol_settings) — the DB audit
coverage 18 → 24 tables, core.currency excluded by design (the
CHAR(3) PK shape); the shared writer's CREATE OR REPLACE carries the
§17g search_path pin inline (the live catch: the rung's first
application dropped the proconfig — the rls_conformance gate caught
it); +43 backend tests -> 2235, web 932 + e2e 81 unchanged; schema
v1.2.28 — 35/117 UNCHANGED (triggers + the function CREATE OR
REPLACE + the search_path re-pin)]. Prior — P131 was THE HISTORICAL RATE BANDS + THE
PERIOD-LOCK OVERRIDE AUDIT SEAM + THE AUDIT-COVERAGE BANKING/INVOICING
RUNG [the P130 forward register's first legs, all riding the ONE
schema rung v1.2.27 — audit 1's F-06: the six missing positive-rate
codes' 8%/7% historical bands (DS, IM, TX-E, BL, RS, TX-RE — every
row mirroring its code's current-row semantics, the P120 residual
posture for RS included) + the guarded idempotent rung (the P109
WHERE NOT EXISTS anti-join) + the parity gate extending the P123
catalogue — a back-dated document on ANY positive-rate code now
resolves its historical rate; audit 2's M-03: the override is now an
ATTRIBUTED, EVIDENCED path — the ticket GUC gate (an override without
a non-empty ledgersg.period_lock_override_ticket is REFUSED
fail-closed; the operator contract is the GUC pair) + the
audit.period_lock_override_evidence() AFTER-trigger pair emitting the
dedicated PERIOD_LOCK_OVERRIDE row per override write (org-anchored
on the journal entry via the whitelist's new ('journal','entry')
entry; the vocabulary word via the P101c re-ADD; the NULL-safe IS
DISTINCT FROM guard — the live catch: a bare <> 'on' comparison is
NULL when the GUC is unset and fell through, emitting a bogus row on
every ordinary journal write, caught by this sprint's own full-suite
run); audit 2's M-01's first ladder rung: the four banking/invoicing
audit triggers (bank_account, bank_transaction, payment_allocation,
document_attachment) extend the DB audit coverage 14 -> 18 tables;
+58 backend tests -> 2192, web 932 + e2e 81 unchanged; schema
v1.2.27 — 35/117 UNCHANGED (seed DML + triggers + one CHECK re-ADD +
one function CREATE + the whitelist CREATE OR REPLACE)]. Prior — P130 was THE PDPA HARD-ERASE PAYMENTS
PRE-CHECK + THE TAX-POINT FILED-PERIOD TYPED WARNING + THE RATE-LIMIT
PROXY FAIL-CLOSED [the P129 forward register's first two legs + the
audit-2 rider — audit 1's F-04: the payments pre-check in
_hard_delete raises the typed 409 with the payment count/dates + the
same 5-year derivation, the RestrictedError-to-500 era closed, the
stale SET_NULL comment corrected; audit 1's F-01: the filed-period
crossing's typed warning — the allocate response's warnings array +
the audit row on the whitelisted payment entity + the web warning
toast, the logging-only era closed, the move never blocked; audit 2's
M-04: the TRUSTED_PROXIES per-request trust gate + the production
boot check refusing the meta key with an empty list; +22 backend tests
-> 2134, +2 web -> 932, e2e 81 unchanged; NO schema change — v1.2.26
holds; the mypy ratchet shrunk 684 -> 682]. Prior — P129 was THE
PEPPOL IDENTITY
SINGLE-SOURCING + THE FULL TAX-INVOICE COMPLETENESS GATE [the P128
forward register's first item — the two strongest remaining
single-sprint legs of the 2026-12-08 audit register: audit 2's H-01
code half — apps/peppol/peppol_profiles.py is the ONE shared constant
module both the XML generator and the mapper import (ProfileID
urn:peppol:bis:billing + CustomizationID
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
address; backend 2112 x2 (+13) · vitest 930 · e2e:full 81/81 x2 ·
rls_smoke 13/13 · ruff 0 · mypy 684<=823 · mobile-nav 17/17 — the
EIGHTY-FOURTH consecutive sprint, no TailwindCSS v4 bug. NO schema
change — v1.2.26 holds.]
Current Status (2026-12-08 — P128 remediated; see the sprint-patterns
sections at the bottom of this file for P0-P100 and the README status
table for the live numbers. P128 was THE HALF_UP LINE-ROUNDING
ALIGNMENT [audit 1's F-02/F-07 of the two 2026-12-08 independent
audits: add_line's three bare .quantize() sites rode the ambient
context's HALF_EVEN default — an exact-half amount with an even kept
digit (3 x 33.335 = 100.005) persisted line_amount 100.00 while the
client preview, money() and calculate_line_gst all said 100.01, a
statutory base (line_amount, hence GST and F5 Box 1/6) depending on
a rounding mode the rest of the system does not use. The fix: the
three sites are explicitly ROUND_HALF_UP + the web gst-engine mirrors
the server's 2-dp arithmetic, pinned by ONE shared boundary table
executed by BOTH suites — the preview IS the persisted invoice;
+the trivial lows F-10 (money()/display_money() drop the float their
bodies reject) and F-11 (the tree's single eslint warning, the
unused expect in e2e/pdpa.spec.ts, removed)]; backend 2099 x2 (+7) ·
vitest 930 (+6) · e2e:full 81/81 x2 · rls_smoke 13/13 · ruff 0 ·
mypy 684<=823 · mobile-nav 17/17 — the EIGHTY-SECOND consecutive
sprint, no TailwindCSS v4 bug.
P127 was THE CHANGED_FIELDS WINDOW DISCLOSURE [audit 2's H-05 of the
2026-12-07 audits; see below] — backend 2092 x2, vitest 924, e2e:full
81/81 x2, rls_smoke 13/13, ruff 0, mypy 684<=823, mobile-nav 17/17
— the EIGHTY-FIRST consecutive sprint, no TailwindCSS v4 bug.
Current Status (2026-12-07 — P127 remediated; see the sprint-patterns
sections at the bottom of this file for P0-P100 and the README status
table for the live numbers. P127 was THE CHANGED_FIELDS WINDOW
DISCLOSURE [audit 2's H-05, the register's last single-sprint P1: the
host-level AUDIT_CHANGED_FIELDS_FROM setting (the P105/P106
deployment boundary, blank = full coverage) + field_level_deltas_from
in both audit-log envelope shapes + the settings card's disclosure
banner + the gating pins sealing P106's NOT-NULL posture; backend
2092 x2 (+7) · vitest 924 (+2) · e2e:full 81/81 x2 · rls_smoke
13/13 · ruff 0 · mypy 684<=823 · mobile-nav 17/17 — the EIGHTY-FIRST
consecutive sprint, no TailwindCSS v4 bug.
P126 was THE AUDIT-COVERAGE EXTENSION
[audit 1's M-03: the six audit triggers — coa.account, gst.tax_code,
core.fiscal_year, core.fiscal_period, core.user_organisation,
core.role — extend the DB audit coverage from 8 to 14 tables (schema
v1.2.26, 35/117 unchanged, triggers only); AuditEventLog.emit's
critical=True makes security-relevant emissions atomic with the
mutation (the membership audit helper passes it for every privileged
mutation; the fail-open default unchanged for observability rows)];
backend 2085 x2 (+16) · vitest 922 · e2e:full 81/81 x2 · rls_smoke
13/13 · ruff 0 · mypy 684<=823 · mobile-nav 17/17 — the SEVENTY-NINTH
consecutive sprint, no TailwindCSS v4 bug.
P125 was THE FALLBACK-FILING REVIEWED GATE + THE SGD HISTORY BACKFILL [audit 2's H-02 final legs: file_return
refuses a plain filing of a return whose legacy_fallback_rows > 0
unless REVIEWED — the P108 house pattern; the v1.2.25 §13-ladder rung
stamps the unstamped SGD lines' provably-correct base amounts — FX
rows deliberately left for the count+gate]; backend 2069 x2 (+10) ·
vitest 922 · e2e:full 81/81 x2 · rls_smoke 13/13 · ruff 0 · mypy
684<=823 · mobile-nav 17/17 — the SEVENTY-SEVENTH consecutive sprint,
no TailwindCSS v4 bug.
P124 was THE F5-PANEL FX-FALLBACK NOTE
[audit 2's H-02 "count + surface" — the surface half; the count
landed backend-side in P120: the web GSTReturnDetail gains
legacy_fallback_rows; the F5 boxes panel (the reports page's GST F5
tab → "View boxes") renders a warning-class note with the row count +
the misstatement consequence + the re-stamp/recompute action when the
count > 0 — quiet at 0; web-only, the backend/schema untouched];
backend 2059 x2 (untouched) · vitest 922 · e2e:full 81/81 x2 ·
rls_smoke 13/13 · ruff 0 · mypy 684<=823 · mobile-nav 17/17 — the
SEVENTY-FIFTH consecutive sprint, no TailwindCSS v4 bug.
P123 was THE TAX-CODE CATALOGUE [audit 1's
M-01, schema v1.2.24: the SQL seed is the SINGLE source — the
service's IRAS_TAX_CODES constant is retired (get_system_tax_codes
reads the live current-band system rows; the reserved-code guard, the
org-creation seed and the IRAS-info accessor all read it); the seed
INSERTs set is_gst_charged + name EXPLICITLY (the audit's ES mismatch
was one symptom of a systemic blind DEFAULT TRUE that landed on every
system row; name was NULL everywhere) + the idempotent correction
UPDATE for existing hosts; IM joins the system catalogue; DS / ES33 /
ESN33 / ME join as vendor-verified additions (NG is NOT added — it
does not exist in the sourced catalogue, the audit's own 'Assumed
pending confirmation' caveat holds); the 18-code parity gate
tests/gst/test_tax_code_catalogue_parity_p123.py pins the live DB
against the literal catalogue spec]; backend 2059 x2 · vitest 920 ·
e2e:full 81/81 x2 · rls_smoke 13/13 · ruff 0 · mypy 684<=823 (the
sprint REMOVED 11 findings) · mobile-nav 17/17 — the SEVENTY-THIRD
consecutive sprint, no TailwindCSS v4 bug.
P122 was THE KNOWN-ROLE-PASSWORD
HARDENING [audit 1's M-05, schema v1.2.23: the §15 roles are created
NOLOGIN — the published placeholder is GONE from the schema file —
and the passwords arrive ONLY from the bootstrap seam (psql
--set=app_password=…; docker-initdb/03-app-role.sh from the required
POSTGRES_APP_PASSWORD): absent variables leave the roles NOLOGIN
(fail-closed); docker-compose.yml's POSTGRES_APP_PASSWORD is
:?-required; the orchestrator mints a RANDOM app password into
.docker.env; and the ledgersg.E096 production boot guard (the E095
precedent) refuses to serve when the placeholder still authenticates
— a login probe is the operational test of 'rolpassword matches the
placeholder' (pg_authid is superuser-only); the dev-parity sandbox
convention is documented and gated (P80), unchanged]; backend 2031
x2 · vitest 920 · e2e:full 81/81 x2 (both first-run clean — the §7a
log lesson applied) · rls_smoke 13/13 · ruff 0 · mypy 695<=823
(zero findings on the sprint's lines) · mobile-nav 17/17 — the
SEVENTY-FIRST consecutive sprint, no TailwindCSS v4 bug.
P121 was THE PERIOD-LOCK DB TRIGGER
[audit 2's H-04, the registered P15 hardening item, schema v1.2.22:
the §11f storage backstop — core.enforce_gst_period_lock() + two
trigger attachments (journal.line BEFORE INSERT OR UPDATE; journal.entry
BEFORE INSERT OR UPDATE OF entry_date, org_id) — so a writer that
skips the service guard (a shell, a migration, a future service) can
no longer back-post into a FILED/AMENDED period: the filed F5's
statutory figures keep matching its ledger basis; the privileged
override seam is the ledgersg.period_lock_override GUC (the §11e
bypass pattern — the application layer never sets it); zero
behavioral fallout — the three guarded service paths still raise
their typed 409 first]; backend 2019 x2 · vitest 920 · e2e:full
81/81 x2 (both first-run clean — the §7a log lesson applied) ·
rls_smoke 13/13 · ruff 0 · mypy 695<=823 · mobile-nav 17/17 — the
SIXTY-NINTH consecutive sprint, no TailwindCSS v4 bug.
P120 was THE F5 STATUTORY-CORRECTNESS
COMPLETION [audit 1's H-01, the roadmap's top remaining item, schema
v1.2.21: the RS reverse-charge attribution — the seed flips
is_claimable FALSE + is_residual_input_tax TRUE via the idempotent
P120 UPDATE (the system row + every org-scoped RS copy), the RC input
tax rides the P109 residual pool and the standard method apportions
the claim — the audit's own example pinned: rate 70% -> Box 7 = 315,
never the raw 450; the self-charge Boxes 14/1/6 unchanged; + audit 2's
H-02: the FX-fallback disclosure — gst.return.legacy_fallback_rows,
the count of unstamped rows read via the transaction-currency
fallback, stored + WARNed + surfaced; disclosure only]; backend 2009
x2 · vitest 920 · e2e:full 81/81 x2 (both first-run clean — the §7a
log lesson applied) · rls_smoke 13/13 · ruff 0 · mypy 695<=823 ·
mobile-nav 17/17 — the SIXTY-SEVENTH consecutive sprint, no
TailwindCSS v4 bug.
P119 was THE STATUTORY-RECORD
DB-IMMUTABILITY LAYER + THE PEPPOL-IDENTITY RECONCILIATION + THE
SMALL-FIXES + THE DOCKER CLOUD-ERGONOMICS BATCH [audit 1's H-02, the
roadmap's #1 item, schema v1.2.20: a FILED/AMENDED gst.return row is
DB-immutable except the amendment transition and refuses direct
deletes while org-cascades pass (the pg_trigger_depth seam);
journal.entry headers refuse direct deletes; posted document lines
are frozen (the FX base-stamp trio stays the legitimate writer); the
legal number is frozen after approval; the serving role's DELETE on
gst.return + journal.entry is REVOKED; audit 2's H-01: the p34
fixture's ProfileID aligned to the primary-source pair
(docs.peppol.eu/poac/sg/pint-sg/bis + IMDA's TX2 annex) + the
equality gate; audit 1's L-01: timezone.localdate() at the overdue
sweep + the PDPA retention floor; L-03: the members-view defensive
403 envelope; M-06: the lazy WeasyPrint import; the Docker batch: the
orchestrator's API_CONTAINER/DB_CONTAINER were referenced but never
defined — the shell/version entries died with "unbound variable"
under set -u on every daemon host (fixed, v2.7.0) + the DB/Redis
bind knobs + the health check's --json]; backend 1997 x2 · vitest
920 · e2e:full 81/81 x2 (both first-run clean — the §7a log lesson
applied) · rls_smoke 13/13 · ruff 0 · mypy 690<=823 · mobile-nav
17/17 — the SIXTY-FIFTH consecutive sprint, no TailwindCSS v4 bug.
P118 was THE CLAIMS-REGISTRY DRIFT GATE +
THE CHANGELOG SEED [R2-M-06: docs/CLAIMS_REGISTRY.md — the
Complete-markers→proof map, 21 rows across BOTH README claims tables,
every proof path a live repo file, the authoritative-sources
precedence note; CHANGELOG.md seeded P110-P118; the 9-pin census gate
— the RED run caught the second claims table live]; backend 1961 x2 ·
vitest 920 · e2e:full 81/81 x2 (both first-run clean — the §7a log
lesson applied) · mobile-nav 17/17 — the SIXTY-THIRD consecutive
sprint, no TailwindCSS v4 bug.
P117 was THE TOKEN-THEFT RUNBOOK + THE HONEST BLAST-RADIUS MANDATE [R2-M-03's two executable doc legs:
docs/TOKEN_THEFT_RUNBOOK.md (the triage table + the response ladder
wired to the live P105 session-revocation endpoints + the tripwires)
+ the mandate reword (zero-JWT-exposure = zero exposure AT REST; the
15-minute in-memory window vs the 7-day revocable refresh session
stated at the claim sites); the 9-pin doc-truth suite; the runbook's
endpoints live-verified]; backend 1952 x2 · vitest 920 · e2e:full
81/81 x2 (after the honest OOM root-cause: the 150 MB unrotated
/tmp/backend.log) · mobile-nav 17/17 — the SIXTY-FIRST consecutive
sprint, no TailwindCSS v4 bug.
P116 was THE CI TEST-EVIDENCE ARTIFACT
[M-07's logs-attached leg, the audit's own remedy — "Fail-closed
runner; P104 contained test path in CI with logs attached to
releases"; the fail-closed + contained legs were ALREADY true and
are now PINNED; the real gap closed: both CI test jobs (backend
pytest + frontend vitest) emit --junitxml + the teed console log
under set -o pipefail, uploaded as backend-test-report /
frontend-test-report with if: always() — release-time confidence
provable from the artifact record]; 8 RED-first pins
(tests/security/test_ci_evidence_p116.py); backend 1943 x2 ·
vitest 920 · e2e:full 81/81 x2 · mobile-nav 17/17 — the
FIFTY-NINTH consecutive sprint, no TailwindCSS v4 bug.
P115 was THE HERMETIC TEST POSTURE
[L-06, the audit's own remedy — "skip-with-reason when the
interpreter/service is absent, or document prerequisites in
TESTING.md"]: every test helper now spawns via sys.executable —
the five .venv/bin/python spawn expressions across the four
docker-stack suites (p93/p94/p98/p110) replaced (any venv name,
a system or a container Python works; the fresh-clone
FileNotFoundError seam is gone); TESTING.md's prerequisites
truth-up (Redis's run-vs-skip doctrine, the native-PG path, the
no-Pango note, the --self-test exit-2 contract); 8 RED-first
pin tests (tests/security/test_hermetic_posture_p115.py);
backend 1935 x4 · vitest 920 · e2e:full 81/81 · mobile-nav 17/17
— the FIFTY-SEVENTH consecutive sprint, no TailwindCSS v4 bug.
P114 was THE PDPA ERASURE FAIL-CLOSED
GATE [R2-M-04, the audit's exact remedy — "409 + retention-until
date on blocked erase; anonymise-in-place alternative; RED-first
tests"]: the erase endpoint's mode=delete hard-erase request
fail-closes while any anchored document is inside the IRAS
"5 years after the year of transaction" floor (409 + retention_until
+ the blocking documents; the allocation RESTRICT hazard mapped the
same way); a fully past-floor contact is hard-deleted with the
append-only DELETE audit row as the surviving evidence (the emission
rides the still-live contact per the P96 live-row doctrine; the
action name is the event_log CHECK's own 'DELETE' vocabulary);
mode=anonymise stays the default (the P102 behavior byte-identical,
now also reporting retention_until); 13 RED-first tests
(tests/security/test_pdpa_erasure_gate_p114.py); backend 1927 x2 ·
vitest 920 · e2e:full 81/81 · mobile-nav 17/17 — the FIFTY-FOURTH
consecutive sprint, no TailwindCSS v4 bug. P113 was THE REPO-WIDE
QUERY BUDGET
[R2-L-02, the audit's own remedy — "top-10 endpoint query-count
smoke in CI with ratcheting budgets"]: the top-10 org-scoped list
endpoints (mapped from the e2e suite's own hit counts: documents 62
· contacts 46 · returns 32 · accounts 24 · tax-codes 18 · members 16
· breach-log 14 · roles · bank-accounts · fiscal-years) each pinned
to an absolute SELECT budget on a FIXED substrate
(tests/performance/test_top_endpoint_query_budgets_p113.py, 10
tests, SHRINK-ONLY, +1 headroom, measured provenance per budget);
the MAIDEN MEASUREMENT caught a live N+1 — accounts/ issued a
per-account child-existence SELECT through the serializer's
has_children method field (18 SELECTs at 15 rows, scaling with N) —
FIXED by the correlated-EXISTS annotation in
AccountService.list_accounts (18 → 5 fixed, response byte-identical,
all 99 COA tests + the full tree unchanged); backend 1914 x2 ·
vitest 920 · e2e:full 81/81 · mobile-nav 17/17 — the FIFTY-THIRD
consecutive sprint, no TailwindCSS v4 bug. P112 was THE
TYPED-HANDLER NARROWING BATCH
[R2-M-01, the audits' largest open hygiene item, re-validated
finding-by-finding this session]: the auth error-text leak FIXED [the
refresh path's four catch sites narrowed to SimpleJWT's TokenError
with a FIXED client message ("Invalid or expired refresh token." /
"Refresh token has been revoked." for the blacklist case) — the
pre-P112 shape interpolated {str(e)}: the library's own text leaked
into the API response body]; the 44 unannotated broad excepts
TREATED [typed to the real failure domain where knowable — TokenError
at the token seams, etree's XMLSyntaxError/XMLSchemaParseError/
XSLTApplyError at the lxml seams, UnicodeDecodeError at the CSV
decode seam, DoesNotExist at the role seam — or annotated
noqa: BLE001 with the WHY where the seam is genuinely
never-fail-the-caller: the auth audit/email/logout trio, the
membership + dashboard cache seams, the middleware's fail-secure
RLS/fail-open membership paths, the peppol FAILED/RETRY state
machine's terminal catches, the CSV row guards, the health probe,
the CSP report sink, the URLconf loader]; the f-string log
interpolation moved to the %s discipline; the tree-wide
ZERO-UNANNOTATED gate + the 44-freeze standing; backend 1904 x2 ·
vitest 920 · e2e:full 81/81 · mobile-nav 17/17 — the FIFTY-SECOND
consecutive sprint, no TailwindCSS v4 bug. P111 was THE
PRESCRIBED-PERIODS + F7/F8 + IGDS BATCH [R1-M-08, the audits' open
statutory register, every basis re-verified against the PRIMARY IRAS
sources this session — the F7
page ("Correcting Errors Made in GST Return": the $3,000 net-error +
5%-of-Box-4 concession, the 5-year window, the 14-day issue window),
the F8 page ("Cancelling GST Registration": the 1-month due rule, the
$10,000 assets-on-hand rule, the 30-day application window), the
due-dates page (special periods mid-month; "changing periods requires
a written IRAS request"), the IGDS e-Tax Guide's Appendix D (Boxes
18-21 = the IGDS section)]: schema v1.2.19 — core.organisation gains
gst_prescribed_offset_months + igds_approved [NO table/policy change:
35 objects / 117 policies UNCHANGED]; the box18/20 CHECKs IGDS-aware;
create_return_periods' offset arithmetic [the Dec–Feb class modelled;
MONTHLY stays calendar]; generate_f5's IGDS gate [a non-IGDS filer
leaves Boxes 18-21 blank — the fifteen-box general-filer shape]; the
F7 request path + the error_disclosure block [disclosure only]; the
F8 final-return path + the assets disclosure [disclosure only]; the
R2-M-02 parallel-approval proof [4 concurrent approvals — unique,
contiguous legal numbers: the missing M-02 test, GREEN on the
unchanged tree as predicted]; backend 1895 x2 · vitest 920 ·
e2e:full 81/81 · mobile-nav 17/17 — the FIFTY-FIRST consecutive
sprint, no TailwindCSS v4 bug. P110 was THE CONTAINED-BACKEND-STACK
RELIABILITY BATCH [the user's own sprint mandate — "a seamless
containerized cloud deployment for all the backend services that AI
agents can interact with"]: the fresh-boot ordering fix [schema
v1.2.18: the P107 upgrade block's ALTER pair on core.pdpa_breach_log
is now to_regclass-GUARDED — the table is created in the P104
end-of-file section, so the unguarded ALTERs were a FORWARD REFERENCE
that ABORTED a fresh Docker volume boot (the official postgres
entrypoint runs every initdb .sql through psql -v ON_ERROR_STOP=1
under set -Eeo pipefail; reproduced live this session: exit 3 at the
ALTER, 30 of 35 objects, the initdb chain dead — the static gates
never caught it because this sandbox class has no Docker daemon);
fresh loads skip with a NOTICE, existing hosts still get their
ALTERs — 35 objects / 117 policies UNCHANGED]; the LIVE
ON_ERROR_STOP fresh-boot gate [real PG, the entrypoint's own
contract — the forward-reference class can never return]; the
initdb chain FAIL-CLOSED [02-test-db.sh VERIFIES the 35/117 pair on
BOTH databases; 03-app-role.sh touches the completion marker]; the
compose db healthcheck gates on the MARKER [bare pg_isready answers
on the initdb temp server's socket mid-init — the first-boot
crash-loop race closed]; the health check's database pair is
env-driven [POSTGRES_TEST_DB parity with 02-test-db.sh]; the
orchestrator v2.6.0 [the TTY-agnostic exec seam — db/manage/shell
work without a TTY, the AI-agent contract; the query one-shot psql
probe; the update entry (ff-only pull + rebuild + wait + the drift
report); the version probe's policy-count + schema-marker
extensions; test mints .docker.env first]; backend 1860 x2 · vitest
920 · e2e:full 81/81 · mobile-nav 17/17 — the FIFTIETH consecutive
sprint, no TailwindCSS v4 bug. P109 was THE PARTIAL-EXEMPTION
APPORTIONMENT BATCH [audit 1's M-02's real cut + the M-03 TX-RE
split, the audits' biggest open statutory gap, re-verified against
the IRAS e-Tax Guide "GST: Partial Exemption and Input Tax Recovery"
(6th ed.)]: schema v1.2.17 — gst.tax_code gains
is_residual_input_tax + the TX-RE system seed (Box 5 YES, Box 7
never by code); gst.return gains the attribution block
(residual_input_tax, apportionment_rate — the WHOLE percent,
apportioned_input_tax, de_minimis_satisfied); the standard method in
BOTH F5 implementations; the GL invariant residual-aware; backend
1846 x2 · vitest 920 · e2e:full 81/81. P108 was THE F5
STATUTORY-TRUTH BATCH [audit 1's M-04 + M-03 + audit 2's H-01
seams b/c, the P107 forward
register's own pairing]: the IRAS time-of-supply basis [schema
v1.2.16: invoicing.document gains tax_point_date — the earlier-of
rule (invoice issuance or payment receipt, re-verified this session
against the IRAS e-Tax Guide "GST: Time of Supply Rules"); the
approval stamps the issue date; a pre-invoice deposit payment moves
the point back to the payment date at allocation (the receipt period
owns the output tax — the move never blocks cash settlement; a
FILED-period crossing is logged with the amendment-flow remedy);
BOTH F5 implementations (the Python get_f5_box_amounts + the SQL
twin gst.compute_f5_return) aggregate on COALESCE(tax_point_date,
document_date) — NULL rows keep the document_date basis, the honest
history]; the TX-E Box 5 exclusion [audit 1's M-03: the seed's
"Input Tax Denied" code drops f5_purchase_box 5 → NULL — IRAS's
completing guide: disallowed-expense purchases do NOT belong in Box
5; the idempotent UPDATE carries the fix to existing hosts; the
TX-RE residual split stays forward with the apportionment table];
the filing review gate [audit 2's H-01 seam c: filing with a boxes
payload — filer-WRITTEN figures, computed-box divergences or the
manual-only 9-12/15-21 fills — requires the REVIEWED transition
first, a typed 400 naming the review route; plain filings of the
computed figures stay review-free]; the read surfaces [the
de-minimis flag — net GST under S$5 is not collected/refunded, the
IRAS completing-guide rule re-verified this session — + the
apportionment warning when exempt supplies mix with reverse charge
(the partially-exempt population, audit 1's M-02 minimum cut)]; the
statutory bases re-verified live this session against iras.gov.sg
(the time-of-supply e-Tax Guide, the completing guide's de-minimis
+ Box 5 rules); NO table or policy change [35 objects / 117
policies UNCHANGED]; backend 1807 x2 · vitest 916 · e2e:full 79/79 ·
mobile-nav 17/17 — the FORTY-SIXTH consecutive sprint, no TailwindCSS
v4 bug. P107 was THE BREACH-CLOCK + AUDIT-EXPORT +
HYGIENE BATCH [audit 1's M-07 + the P105 forward register]: the PDPA
s26D breach-notification clock [the module's most time-critical duty —
the console could record the s26B assessment but could NOT warn the
DPO the statutory window was running out; schema v1.2.15: core.
pdpa_breach_log gains the assessed_notifiable_at + pdpc_due_at pair —
the FIRST notifiable assessment stamps both (first-notifiable-wins: a
re-assessment never extends the statutory window, the clock is not
gameable); pdpc_due_at is the END of the 3rd calendar day after the
assessment day, SGT calendar semantics (PDPA s26D(1), re-verified this
session against Singapore Statutes Online + the PDPC breach guide);
every breach-log read surface carries the derived clock_status
(NOT_RUNNING / NOTIFIED / OVERDUE / DUE_IN_N_DAYS — the calendar-day
distance, never the raw remaining hours); the daily
pdpa-breach-clock-sweep beat row logs the per-org overdue alert; the
web breach card renders the clock chip (the red OVERDUE alert, the
amber due-tomorrow, the green NOTIFIED)] + the audit-log CSV export
[the P105 forward register's export/digest surface: GET /orgs/{org}/
audit-log/export/ — can_manage_org-gated, the same action/
entity_table filters, RFC 4180 CSV with the row-count + SHA-256-digest
trailer (the P102 hash-anchored doctrine — an export is verifiable
against a later re-run); the typed 400 export_too_large bound at
10,000 rows; no audit emission of its own (the read doctrine)] + the
bounded hygiene cut [audit 2's M-01: the two production print() calls
became logger calls, pinned by the no-print standing gate; the 44
unannotated broad excepts stay — the sampled sites are the documented
fail-closed/fail-open/typed-re-raise patterns, the audit's own verdict
"none is a defect"] + the two audit claims CLOSED AS ALREADY-FIXED
with evidence [R2-H-04 part 2 (the posted-header freeze): the P95/A08
trigger pins the FULL header + 5 pin tests + NO PATCH endpoint
exists; R2-M-02 (the number-allocation backstop): uq_doc_org_type_
number UNIQUE + the FOR UPDATE allocator + the P96 8x25 thread stress
test + the P100 pins]; NO table or policy change [35 objects / 117
policies UNCHANGED]; backend 1807 x2 · vitest 916 · e2e:full 79/79 ·
mobile-nav 17/17 — the FORTY-FIFTH consecutive sprint, no TailwindCSS
v4 bug. P106 was THE GL-TRUTH + PEPPOL-IDENTITY +
AUDIT-DIFF + CLOUD-COMPLETION BATCH [the two 2026-12-06 independent
audits' validated register]: the GL↔F5 posting truth [audit 1's
H-01/H-02, both Verified-by-execution in the audit's own probe and
confirmed by code read this session — the journal posting splits the
GST legs by tax-code claimability: RC lines post BOTH sides (Dr 1600
claimable / Dr expense non-claimable / Cr 2600 the full RC
self-charge) with AP NET-ONLY (the overseas supplier never charged
the GST — the pre-P106 posting credited the supplier 1,090 for a
1,000 net purchase and posted NOTHING to GST Output while F5 Box 6
carried the 90); blocked/denied input GST (BL/TX-E) capitalises into
the line's expense cost, never the 1600 asset (the pre-P106 posting
claimed it back from IRAS); F5 Box 13 stops feeding reverse-charged
PURCHASES (a purchase is not revenue — audit 1's M-01); the standing
GL↔F5 reconciliation invariant (tests/invariants/
test_gl_f5_reconciliation_p106.py — the audit's Appendix-A probe made
permanent: ∑GL(1600) == Box 7 · ∑GL(2600) == Box 6 ·
∑GL(1600)−∑GL(2600) == −Box 8 · AP-net · the blocked GST lands in the
expense)] + the Peppol participant identity [audit 1's M-05, both
defects: the operator-precedence discard (an explicit participant ID
with an empty UEN derived None — the ID silently dropped) fixed with
the parenthesised derivation; the UEN fallback renders IMDA's
0195:SGUEN<UEN> form (re-verified against Peppol Directory/SAP guides
this session); the reference sites (schema comment, adapter/contact
docstrings) aligned; the generator's ProfileID is a server-side pin,
never the caller's dict — audit 2's H-02 cheap half] + the audit-trail
diff completion [audit 2's H-05, root-caused this session: the SQL
trigger ALWAYS computed the diff; the NULL rows came from
audit.append_event — the SECURITY DEFINER writer every
service-level emission rides — whose INSERT omitted changed_fields
entirely (and the column carried no default): schema v1.2.14 — the
writer computes the diff from its old/new payloads (the trigger's own
semantics; single-sided payloads land '{}'), the column gains DEFAULT
'{}' NOT NULL through the idempotent P106c block (backfill + ALTERs),
the NULL class is structurally impossible; NO table/policy change —
35 objects / 117 policies UNCHANGED] + the small hardening set [the
CSP-report view's 8 KB body cap + the whitelisted log subset, never
the raw attacker payload (L-01); the bodyless 204 on the org
deactivate — RFC 9110 (L-02); the PDF heading map — TAX INVOICE / TAX
CREDIT NOTE / TAX DEBIT NOTE, the raw enum never renders (L-03); the
journal serializer's EXACT balance contract aligned to the v1.2.7
DB boundary — the 0.0001 tolerance waved a subquantum imbalance into
a 500-class COMMIT failure (audit 2's H-04 part 1); the posted-header
freeze registered forward] + the rotation soak [audit 2's H-06: the
rotation chain is tracked end-to-end, the password-change bulk revoke
kills every rotated session, revoke-during-rotation is precise] + the
F-0 session find [the documented 'blank = unset' RATELIMIT_IP_META_KEY
contract now honoured by base.py (or None) — a fresh .env built from
.env.example through the sandbox skill's own documented path no longer
trips the P101 default-keying gate] + the Docker cloud completion
[audit 1's L-04 + the operator's cloud register: the api port binds
loopback by default with the LEDGERSG_DOCKER_API_BIND cloud knob;
LEDGERSG_API_URL drives seed/smoke/health (an off-host agent operates
a cloud stack); check_docker_health.py proves the ledgersg_app
least-privilege posture IN-container (rolsuper=false, FORCE RLS
applies) + pins the 117-policy count beside the 35 objects;
02-test-db.sh echoes the policy count (the drift pair); the
orchestrator is v2.5.0]. The audits' REFUTED register (validated this
session): audit 2's H-03 [the P95/A05 superuser boot guard
ledgersg.E095 EXISTS at production.py:189-229], audit 2's M-04 [the
P102 erase-floor test already pins the anonymise-in-place contract],
audit 2's L-01 [the backend .env.example is sweep-verified complete].
Backend **1748** tests passing (0 failed, 0 skipped), vitest **905**,
e2e:full **74/74**, mobile-nav 17/17 — the FORTY-FOURTH consecutive
sprint, no TailwindCSS v4 bug.

**The contained backend stack (the alternative deployment, P93-P98 +
P104's completion + P106's cloud pair + P110's reliability batch +
P141's container-cluster repair — the census pair 37/123 → 39/129 across 02-test-db.sh + check_docker_health.py + the p98/p104/p106 pins + the new cross-cluster coherence gate (a fresh container first-boot of the current schema would have ABORTED on a correctly-loaded database); P128's orchestrator repair — v2.8.0, the six truncated colour codes (the P144 session re-reviewed the four deployment files against the P93-P141 posture: intact, the 66 docker-named static gates green, no new defect — and the P144 read-only-transaction doctrine rides the contained backend code-level: every GET an agent drives against the published API executes inside a SET TRANSACTION READ ONLY transaction exactly as on the bare-metal path; P130's own re-review: intact, 58/58 static gates)
restored so log output renders cleanly; P129 re-reviewed the four
deployment files — compose, 02-test-db, the orchestrator, the health
check — against the P93-P128 posture: intact, byte-verified, all 58
docker-named static gates green, no new defect):**
`cd apps/backend && ./backend_api_service_docker.sh up` boots db
(PostgreSQL 16 with BOTH dev databases through the initdb hooks) +
redis + api + celery + beat — a fully-contained backend environment
an agent can drive with or without the frontend web app (frontend
apps/web deliberately excluded; run it natively per DEPLOYMENT §9).
The turnkey path: `up && seed && smoke` (a working, data-carrying API
on :8000); the verification path (P104): `test` — the whole pytest
suite contained in a throw-away api container
(DB_NAME=test_ledgersg_dev + the superuser posture; no host venv) —
and `shell` — the interactive bash (TTY-AGNOSTIC since P110: a piped
agent session runs cleanly; `query 'SQL'` is the zero-ceremony psql
probe, and `update` is the one-command upgrade — ff-only pull +
rebuild + the drift report). P110's reliability batch: the first boot
is FAIL-CLOSED (the initdb chain verifies the 35/117 pair on BOTH
databases; the schema file is ON_ERROR_STOP-clean by its own live
gate — the pre-P110 file carried a forward reference that aborted a
fresh volume boot, reproduced live), and the db healthcheck waits for
the init completion marker (the initdb temp-server race closed)
path into the running api container. The orchestrator's `version`
subcommand is the stale-volume drift detector. The cloud path
(P106): LEDGERSG_DOCKER_API_BIND=0.0.0.0 publishes :8000 off-host
(TLS-fronted per DEPLOYMENT §12.2) and
LEDGERSG_API_URL=http://<host>:8000 drives seed/smoke/health
remotely. Prior —
P105 was THE DPO-WEB-CONSOLE + AUDIT-LOG-READ + USER-SESSION-READ BATCH [the P104
forward register]: the audit-log read
surface — the FIRST reader of audit.event_log (audit_read_service.
list_events [the org-scoped newest-first read, the -id deterministic
total order, the action + entity_table filters, the explicit org
filter — defense-in-depth alongside the §17 SELECT policy; NULL-org
pre-auth rows excluded by construction] + GET /orgs/{org}/audit-log/
[AuditLogListView — IsOrgMember + can_manage_org, the governance gate:
the trail carries user emails / IPs / request paths] with the P24
pagination contract [?limit=N&offset=M -> results/count/next/previous;
limit absent = the unpaginated envelope] + the AuditEventSerializer
[the entity triple, the actor email, changed_fields, the request
context, old/new data — the trail's substance] + the web Audit trail
card [manager-gated, the filters, the pager, the immutability copy]
+ the schema §17 comment's "no user-facing read surface" note
corrected in the same batch); the user-session read surface —
auth_service.list_sessions (the caller's OWN outstanding refresh
tokens, only the not-yet-blacklisted rows, is_current marks the live
refresh cookie's jti) + revoke_session (blacklist exactly ONE token,
idempotent-calm; the typed session_not_found 404 — the revoke is
user-scoped by construction, a forged jti can only name one of the
caller's own sessions; the typed current_session_refused 400 — the
logout endpoint owns the current-session flow) + GET /auth/sessions/ +
DELETE /auth/sessions/{jti}/ (the auth-namespace precedent; the
current marker derives from the browser's own HttpOnly refresh cookie
the /api/v1/auth/ path already receives) + the web Sessions card (the
current device marked, no revoke on the current row, the per-device
sign-out confirm dialog); the DPO web console — the P104-B
breach-log API's first web consumer (the Settings Data-breach log
card: the records list with the class/status/significant-scale
badges — the member read + the log form + the s26B assess dialog
gated on can_manage_org — the manager write; the honest scope copy:
the platform records the operator's assessment, it does NOT detect
breaches); NO schema change (v1.2.13 stays — 35 domain objects / 117
policies; all three surfaces read existing infrastructure). The
sprint's TWO own findings, fixed in-sprint: the trigger-written audit
rows carry changed_fields NULL (246 live rows) — the audit card's first
render crashed the settings page (the e2e proof; the defensive
(row.changed_fields ?? []) render + the null-fixture regression pin); and
refresh_access_token's rotation minted a BARE untracked successor (the
simplejwt canonical rotation's own outstand() step was missing) — the
sessions surface could not see the live rotated token AND
_blacklist_all_user_tokens (the password-change bulk revoke, H-05)
missed an active rotated session entirely; fixed at the source with
outstand(), RED-first pinned.
Backend **1704** tests passing (0 failed, 0 skipped), vitest **905**,
e2e:full **74/74**, mobile-nav 17/17 — the FORTY-THIRD consecutive
sprint, no TailwindCSS v4 bug.

**The contained backend stack (the alternative deployment, P93-P98 +
P104's completion):** `cd apps/backend && ./backend_api_service_docker.sh
up` boots db (PostgreSQL 16 with BOTH dev databases through the initdb
hooks) + redis + api + celery + beat — a fully-contained backend
environment an agent can drive with or without the frontend web app
(frontend apps/web deliberately excluded; run it natively per
DEPLOYMENT §9). The turnkey path: `up && seed && smoke` (a working,
data-carrying API on :8000); the verification path (P104): `test` — the
whole pytest suite contained in a throw-away api container (DB_NAME=
test_ledgersg_dev + the superuser posture; no host venv) — and `shell` —
the interactive bash path into the running api container. The
orchestrator's `version` subcommand is the stale-volume drift detector.
Prior —
P104 was THE ADMIN-UNLOCK + BREACH-LOG + RE-SEND + DOCKER-OPS BATCH [the P103 forward register]: the PDPA s26 breach-notification log (core.pdpa_breach_log at schema v1.2.13 — the discovery clock, the five s26A classes, the significant-scale affected_count, the three-outcome s26B assessment, the KEPT-either-way record; the PDPA_BREACH_LOGGED/UPDATED audit words; the DPO-operator console POST/GET/PATCH /orgs/{org}/pdpa/breach-log/); the admin unlock console (unlock_member_account + POST /orgs/{org}/members/{membership}/unlock/ [can_manage_users-gated, the ACCOUNT_UNLOCKED audit word, the self-unlock REFUSED] + the roster's user_locked/user_locked_until fields + the members card's Locked badge); the web re-send surface (the verify-email landing's honest always-calm inline re-send form); the Docker ops completion (the orchestrator's test + shell subcommands + the check_docker_health.py 35-count pin).
P103 was THE IRAS-ACK RECONCILIATION + RETENTION-COMPLETION +
SCHEMA-HYGIENE BATCH [the audits' M-06/M-07/M-08 register]: the IRAS/MLR acknowledgment ingest (POST /peppol/acks/ — the
typed references, the idempotent-calm re-ingest, the calm 404, the
manager gate) + the exception queue (GET /peppol/exception-queue/ — the
live-derived ACK_OVERDUE / STUCK_TRANSMITTING / REJECTED_UNACTIONED
classes with ages) + the sweep_ack_overdue beat task (the FIFTH seed,
peppol-ack-sla-sweep — the daily SLA alert) + the PEPPOL_ACK audit word
on the transmission log's own org-bearing row; the M-06 schema hygiene
(the two dead duplicate policy DDL blocks REMOVED — §12's organisation
set superseded by §17's hardened form, §18's verbatim event_log repeat —
the fresh-load end-state IDENTICAL at 34 objects / 113 policies; the
standing single-source drift gate test_schema_rls_generator_drift_p103.py:
one CREATE POLICY per name+table, the §12 generator's list disjoint from
the hand-written targets, every live org_id table enabled+forced+policed,
the two action-CHECK word lists equal); the M-07 completion (the
retention matrix's §2b platform-wide financial rows — the IRAS 5-year
floor classes + the operator's ack-SLA reconciliation duty — + the
hash-anchored subject-access export: the integrity block sha256 over the
canonical subjects JSON, the digest anchored in the append-only
DATA_EXPORT row, the public verify_subject_access_export; the privacy
card's digest line); F-13 re-registered (the operator's own decisions).
Backend **1642** tests passing (0 failed, 0 skipped), vitest **877**,
e2e:full **74/74**, mobile-nav 17/17 — the FORTY-FIRST consecutive
sprint, no TailwindCSS v4 bug. Prior — P102 was THE PDPA BATCH — the audits' M-03
register item, TDD RED-first [schema v1.2.11: the subject-rights
surface lands at every layer — core.consent_record (one live MARKETING
consent per (contact, purpose, channel); a fresh grant supersedes, a
withdrawal stamps — records, not rows, are the lifecycle), the
marketing-clearance DNC probe (cleared ONLY with a live consent AND the
contact's do_not_contact flag unset; the typed reasons name the
blocking gate), POST /pdpa/subject-access/ (the ALWAYS-CALM export —
the same 200 for a stranger's email, no enumeration; POST never GET so
the identifier never lands in a URL; can_export_data-gated — the role
flag's first PDPA consumer), POST /contacts/{id}/erase/ (the
retention-floor-aware erasure — the PII redacted + name → Anonymised
<id8> + the consents withdrawn en bloc, while the IRAS 5-year floor
KEEPS uen/gst_reg_number/peppol_id and every anchored document/payment/
journal row; the DATA_ERASE audit row carries the redacted field LIST,
never the values), the role-based PII masking (core.role gains
can_view_contact_pii — FALSE for the Viewer system seed: the read-only
reports role reads masked email/phone/fax via common/masking.py, and
the write path rejects masked echoes — the H-04b doctrine), the
retention matrix (docs/PDPA_RETENTION_MATRIX.md — the inventory + the
retention/erasure schedule + the operator's DNC/DPO duties, pinned to
the schema by the NEW standing gate test_pdpa_doc_truth_p102.py) and
the first enforced purpose-expiry row (core.purge_expired_pdpa_tokens —
the SECURITY DEFINER purge + the daily pdpa-token-purge beat task; the
P101 token rows retained dead rows forever)]: backend **1611**P/0F/0S
×2 · vitest 875/875 (865 + 10 the P102 web batch) · e2e:full 74/74 (70 + the pdpa spec's 4
journeys — the consent + clearance round-trip, the subject-access
export + the calm stranger, the retention-floor erasure, the Viewer
masking flag) · mobile-nav 17/17 + translate — the FORTIETH
consecutive sprint, no TailwindCSS v4 bug. Prior — P101 (THE
ACCOUNT-SECURITY BATCH — the audits' A14 register item, TDD RED-first
[schema v1.2.10: the
password-reset + email-verification + account-lockout flows land at
every layer — POST /auth/password-reset/ is ALWAYS-CALM (the identical
200 for registered and unregistered emails — no user enumeration), the
single-use 30-minute token delivered by email ONLY (the P89 sha256-hash
capability-row pattern; a fresh request revokes the outstanding
predecessor — one live token per user), the confirm changes the
password + stamps password_changed_at + REVOKES every outstanding
refresh token (the H-05 doctrine) + clears the lockout state; the
email-verification soft-flag contract (register mints the first email,
the confirm stamps core.app_user.email_verified_at, /me carries
email_verified — login and register-returns-tokens unchanged); the
account lockout (five consecutive failures lock for fifteen minutes —
the typed account_locked error; a success or a lock expiry resets the
window); the audit vocabulary gains PASSWORD_RESET / EMAIL_VERIFIED /
ACCOUNT_LOCKED on the append_event auth shape; the rate-limit keying
fix — RATELIMIT_IP_META_KEY documented with the rightmost-XFF
trusted-proxy resolver, the default stays REMOTE_ADDR
(spoof-resistant); the login page's "Forgot password?" link RESTORED
(P10/H-2's registered debt) with the /forgot-password + /reset-password
+ /verify-email pages]: backend **1575**P/0F/0S ×2 · vitest 865/865
(849 + 16 the P101 auth-page batch) · e2e:full 70/70 (63 + the
password-reset spec's 7 journeys — the link, the calm copy, the full
reset round-trip through the browser login, the replay refusal, the
supersede contract, the verify-email journey, the lockout alert) ·
mobile-nav 17/17 + translate — the THIRTY-NINTH consecutive sprint, no
TailwindCSS v4 bug. Prior — P100 (THE NUMBER-AT-APPROVAL BATCH —
the audits' A18 register item, TDD RED-first [schema v1.2.9: the legal
document number is allocated at APPROVAL for the six FISCAL types —
pre-P100 create_document consumed a legal sequence number for a DRAFT
row, an abandoned draft leaving a permanent unexplainable gap in the
issued series; now a DRAFT carries a non-legal DRAFT-<hex12> reference
derived from its own id (consuming NOTHING from the sequence), the
approval transition allocates the legal number under the row lock
BEFORE the journal posting (the entry narration carries it), QUOTES/
PURCHASE ORDERS keep creation-time numbering (the customer-facing
identifier by design), chk_document_number_allocation enforces the
truth (type-aware, status-gated — SENT/VOID accept both histories),
and the payment allocator refuses a reference-carrying SENT row (the
H-1 class: money settles only against issued documents)]: backend
**1547**P/0F/0S ×2 · vitest 849/849 (unchanged — zero web-code
changes) · ruff 0 tree-wide · `make lint-mechanical` 0 · `make
format-check` 0 · mypy ratchet 595/823 flat · e2e:full 63/63 under the
per-run credentials [the INV/QT pins held as predicted; the missed
CN-pin class corrected in the credit-notes spec] · mobile-nav 17/17 +
translate — the THIRTY-EIGHTH consecutive sprint, no TailwindCSS v4
bug). Prior — P99 (THE F5 COMPLETION BATCH — the audits' A11/L-04
register, TDD RED-first [schema v1.2.8: the current IRAS F5 form's
Boxes 16-21 land as typed gst.return columns — the LVG
pair (16 the redeliverer/marketplace value, 17 the own-supply value),
the DERIVED pair (18 = box8 restated, 20 = box18 + box19), and the
manual deferred-import pair (19/21) — plus the status-gated CHECKs
chk_box18_net/chk_box20_total beside the box4/box8 pair, the SQL
function's INSERT extended to write the derived pair, the
compute/filing contracts (generate_f5 WRITES box18/box20, file_return
recomputes them after any box19 override, the four manual boxes join
the H-12 allow-list), the serializer's all-21-boxes payload + the
filing_amounts whole-dollar presentation (the IRAS F7-concession
practice — non-tax value boxes drop cents toward zero at filing), and
the web panel's full 21-box form; and the L-04 per-run E2E
CREDENTIALS — the runner mints a fresh email/password/UEN per run,
bootstraps the substrate under it, and blacklists the refresh token at
teardown, the specs' hardcoded demo fallback RETIRED through the
e2e/creds.ts seam]: backend **1547**P/0F/0S ×2 · vitest 849/849 ·
ruff 0 tree-wide · `make lint-mechanical` 0 · `make format-check` 0 ·
mypy ratchet 595/823 flat · mobile-nav 17/17 +
translate — the THIRTY-SEVENTH consecutive sprint, no TailwindCSS v4
bug). Prior — P98 (THE GOLDEN-TEST BATCH — the audits'
M-02/M-04 register, TDD RED-first [the fiscal-close CONTRACT published
and pinned — close posts NO journal, the flag-flip hard lock, the books
carry forward, the trial balance identical across the boundary; the
FX-to-GL golden book — the AR/AP control nets to zero, 7500/8100 carry
exactly the realized difference, the whole trial balance ties in BASE
currency; the RED run exposed THREE real defects, all fixed — the
recognition entry's balancing leg moved from the FX account ITSELF to
the AR/AP CONTROL account (the P&L impact previously netted to zero),
create_made now recognizes FX (the MADE twin previously hardcoded
fx_gain_loss=0.0000, with the inverted sign — paying more base than
booked is a LOSS), and the trial-balance/account-balance reads switched
to the schema's own base_debit/base_credit "for reporting" columns (an
FX book's trial balance previously mixed transaction currencies while
labelled in the base currency); the sprint's own mechanical opener
closed the lint-mechanical RED at HEAD — the P97 semantic commit's
import-sort miss; and the DOCKER agent-ergonomics pass — the
orchestrator's `seed` + `manage` subcommands (the turnkey
`up && seed && smoke` agent path — a fully-working, data-carrying
API with no host-side venv), the api service's OWN compose
healthcheck (`up --wait` gates on the serving process answering
/api/v1/health/), beat's redis dependency, the env-driven
POSTGRES_TEST_DB, and the health check's both-databases probe (both
dev databases carry the 31 SQL-First domain objects — pinned by the
NEW standing gate tests/security/test_docker_backend_stack_p98.py)]: backend
**1526**P/0F/0S ×2 · vitest 845/845 · ruff 0 tree-wide · mypy
ratchet 595/823 flat · mobile-nav 17/17 +
translate — the THIRTY-SIXTH consecutive sprint, no TailwindCSS v4
bug). Prior — P97 (THE EGRESS SEAM + THE REGISTERED
FORMAT SWEEP — the 2026-12-05 audits' remaining findings, TDD
RED-first [the registered `ruff format` sweep landed as its OWN
mechanical commit `b0314e10` — 220 files, `make format-check` 213 ->
0, the full suite re-run green proving neutrality; backend
**1511**P/0F/0S ×2 · vitest 845/845 · ruff 0 tree-wide · mypy
ratchet 595/823 flat · `make format-check` 0 · mobile-nav 17/17 +
translate — the THIRTY-FIFTH consecutive sprint, no TailwindCSS v4
bug]: the AP-secret ENVELOPE (A15/H-02 — access_point_api_key is
SEALED at every write via a Fernet envelope [enc:-prefixed, the
legacy plaintext passthrough], UNSEALED at the egress moment; the
cryptography pin joins the dependency convention map) + the
AP_URL_ALLOWLIST (the transmission egress only ever contacts the
documented Access Point hosts — fail closed, the SSRF surface shut),
the CSV import DEDUPE (H-03's remainder — the row identity is
[account, date, amount, REFERENCE] with the description fallback
for reference-less exports; every skipped duplicate is REPORTED,
never silently absorbed), and the CSP ENFORCING flip (A20 — the
production profile enforces the same directive set base ships
report-only). P96 was THE HISTORICAL-RATE TRUTH + THE
EXACT BALANCE + THE PRIVILEGE SEAM — the 2026-12-05 independent
audits' registered-forward findings, TDD RED-first [backend
**1496**P/0F/0S ×2 · vitest 845/845 · tsc 0 · eslint 0/0 · ruff 0
tree-wide · mypy ratchet 597/823 flat · mobile-nav 17/17 + translate —
the THIRTY-FOURTH consecutive sprint, no TailwindCSS v4 bug]: the
``resolve_rate(code, date)`` seam (A10/H-01 — the dated tax-code row is
the ONLY rate source; the gst calculate endpoint resolves
code-carrying lines server-side, a client rate disagreeing with the
resolution is 400 rate_mismatch, an out-of-force code is 400
tax_code_not_effective; the credit-note cap estimator routes through
the same seam), the EXACT journal balance (A17 — schema v1.2.7 drops
validate_balance's 0.0001 tolerance; the FX conversion residue posts
as an explicit rounding line on 6990 Rounding Difference; the
deliberately-unbalanced entry the old tolerance waved through now
raises), the actor-hierarchy guards (A09 — only an Owner assigns or
revokes the Owner role; nobody assigns above their own rank; nobody
changes a member who outranks them), the membership audit trail
(A13 — invite/accept/revoke/role-change land in the immutable log via
the SECURITY DEFINER writer; schema v1.2.7 whitelists
core.user_organisation + core.email_invitation for the org
derivation), the per-line GST rate on the tax-invoice PDF (A16 —
``SR (9%)`` / ``ZR (0%)``, Reg 11 mixed-rate evidence), the settings
hygiene trio (M-01/L-02/L-05 — base carries NO SECRET_KEY default, the
testing CORS is an explicit localhost list, the dev ALLOWED_HOSTS
wildcard is gone), and the document-sequence concurrency proof (M-05
— 8 threads x 25 allocations, 200 unique contiguous numbers). P95 was THE LEAST-PRIVILEGE STACK + THE
STATUTORY-CURRENCY TRUTH — the 2026-12-05 independent audits' validated
findings, TDD RED-first [the P95 gate RED 5/5 → GREEN; backend
**1467**P/0F/0S ×2 · vitest 845/845 · tsc 0 · eslint 0/0 · ruff 0 ·
mypy 596/823 · mobile-nav 17/17 + translate — the THIRTY-SECOND
consecutive sprint, no TailwindCSS v4 bug]: the contained stack serves
as `ledgersg_app` (A05 — FORCE RLS is live inside the container path;
loopback-only 5432/6379, authenticated Redis, env-driven
DEBUG/SECRET_KEY [the orchestrator mints a git-ignored `.docker.env`],
digest-pinned images [L-01]); schema **v1.2.6** provisions the
`django_celery_beat` tables (the P94 beat container crash-looped without
them — this session's own finding), the membership-based tenant-root
SELECT policies (A04 — the NULL-context read-all branch is GONE; the
middleware sets `app.current_user_id` early), the full journal-header
immutability (A08 — the reversal pair may only transition through the
entry's OWN reversal [the reversal_of linkage, now written]), and
`gst_dereg_date` (A12 — the dead guard is live); the F5 boxes aggregate
the SGD base columns (A01) with the RC Box-1/Box-6 contract (A02); the
PINT-SG identity is repaired (A03: ProfileID + the Singapore tax
categories, fail-closed) and the FX pair landed (A07 the 6-dp rate; A06
the FX PDF). The production superuser boot guard (A05's code half,
`check_runtime_db_role`) refuses a superuser/BYPASSRLS runtime role.
The corpus manifest moved (backend **1423 → 1467**, badge
**2331 → 2375**). The P96 register: the RC GL postings, the historical
`resolve_rate(code, date)` seam (A10/H-01), F5 Boxes 9–12/15/16–21,
AP-secret encryption + the SSRF allow-list (A15/H-02), the audit-trail
breadth (A13), account security (A14), the exact-balance + FX rounding
line (A17), number allocation (A18), CSP enforcement (A20), the
CSV-dedupe remainder (H-03's half), M-01…M-08, L-02/L-04/L-05, the
SECURITY DEFINER read functions (the tenth sweep — still honestly
unmotivated), the F-13 third rail, and the live Docker build-and-boot
proof on a daemon-equipped host.)

---
Current Status (2026-12-04 — P94 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P93 and the README status table for the
live numbers. P94 was THE CONTAINED BACKEND STACK, COMPLETED — the
improvement brief over the P93 Docker surfaces, on the SURVIVING-STACK
re-entry (every P93 baseline number reproduced BEFORE any change — pytest
1418 x2 · vitest 845/845 · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy
596/823 · the p83 probe 9/9 · the env sweep zero-drift · mobile-nav
17/17 — no live product defect; NO Docker daemon in the sandbox — the
P93 honesty continues): (1) the compose shipped HALF the documented
celery serving pair — the worker only — while CELERY_BEAT_SCHEDULER
pins the DatabaseScheduler and DEPLOYMENT §10 documents worker + beat;
(2) the api/celery env blocks were line-identical duplicates; (3) no
restart policy on any service; (4) the orchestrator taught three
workflows it could not command (the down -v re-provision footgun, the
psql-into-the-container path, and hardcoded smoke credentials). The
fixes (TDD RED-first — the NEW standing gate
tests/security/test_docker_backend_stack_p94.py, 5 tests; the P93
gate's service-set constant moves with the truth — the living-contract
convention): the compose gains the beat service (the DatabaseScheduler
inherited, never overridden — the gate forbids a --scheduler override),
the x-backend-env anchor (pinned statically: the raw service blocks
carry no literal credential lines AND the parsed env resolves to the
full contract for api/celery/beat), restart: unless-stopped on all five
services; the health check sweeps ledgersg_beat (5 containers + the
API HTTP check; the five-service self-test fixtures); the orchestrator
v2.1.0 gains reinit (down -v + up --wait — the footgun made deliberate)
and db (the psql exec into ledgersg_db, database argument) and
SMOKE_EMAIL/SMOKE_PASSWORD env overrides with the canonical defaults;
the initdb bootstrap guards the schema file (the missing mount fails
fast) and echoes the both-database landing. The agent path: up / health
/ smoke / db test_ledgersg_dev / reinit / down. The corpus manifest
MOVES (backend 1418 → 1423, badge 2326 → 2331 — the P94 gate's 5 tests;
the plan's 2328 was an arithmetic slip, the manifest computes 2331; the
six surfaces in the same commit). No API-surface change; no schema
change (v1.2.5 stands). The gate: pytest 1423P/0F/0S x2 · vitest
845/845 [unchanged] · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy
596/823 [the ratchet holds] · e2e:full 63/63 [unchanged] · mobile-nav
17/17 + translate re-proven POST-change [the THIRTY-FIRST consecutive
sprint, NO TailwindCSS v4 bug] · the corpus gate 4/4 · the P94 gate
5/5 · the P93 gate 5/5 · the brief gate 4/4 · the schema-doc gate 4/4 ·
the runbook truth gate 5/5 · the p83 probe 9/9 · the env sweep zero
drift · npm audit 0 + pip-audit 0 · 8 screenshots (768-775)
pixel-verified via the canonical pair. The P95 register: the SECURITY
DEFINER read functions [still honestly unmotivated — the ninth
consecutive re-verification] + the standing F-13 remainder
[lfs/archive/submodule — the third-rail class] + the live Docker
build-and-boot proof on a daemon-equipped host.

Current Status (2026-12-04 — P93 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P92 and the README status table for the
live numbers. P93 was THE CONTAINED BACKEND STACK — the Docker path made
whole per the user's containerization brief (PostgreSQL + BOTH dev
databases + Redis + the API + celery, the frontend apps/web excluded,
agent-facing orchestration), on the SURVIVING-STACK re-entry (every P92
baseline number reproduced BEFORE any change — pytest 1413 x2 · vitest
845/845 · e2e:full 63/63 · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy
596/823 · the p83 probe 9/9 · the env sweep zero-drift · mobile-nav
17/17 — no live product defect; NO Docker daemon in the sandbox, so the
verification is the standing static/stack gate — the P11 honesty,
updated): the four Docker surfaces were one-quarter built —
docker-compose.yml provisioned ONE database (test_ledgersg_dev had
nowhere to live, the P62 both-databases doctrine broken on the container
path), tests/check_docker_health.py was a 29-line single-service stub
dying with a traceback without a daemon, backend_api_service_docker.sh
(v1.0.0, 2026-02-27) managed a BARE-METAL /opt/venv service without
invoking docker once, and the docs named the route but left it unusable
end-to-end (AGENTS/CLAUDE with ZERO docker-compose mentions). The fixes
(TDD RED-first — the NEW standing gate
tests/security/test_docker_backend_stack_p93.py, 5 tests): the compose
mounts docker-initdb/02-test-db.sh (NEW) creating test_ledgersg_dev and
loading the SAME database_schema.sql into it; the NEW .dockerignore
keeps the build context clean; the health check is a FULL four-service
sweep with the designed exit contract 0/1/2 (2 = daemonless SKIP, never
a traceback) and a --self-test mode the gate asserts; the orchestrator
is REWRITTEN to the compose wrapper it was named to be (v2.0.0:
up/down/restart/status/logs/health/smoke/help). THE CONTAINER PATH, for
agents: `cd apps/backend && ./backend_api_service_docker.sh up &&
./backend_api_service_docker.sh onboard        # P145: up + seed + smoke + health --json in ONE call
        ./backend_api_service_docker.sh health && ./backend_api_service_docker.sh
smoke` — then plain HTTP against :8000 (API_CLI_Usage_Guide.md) or psql
into ledgersg_db; the frontend runs natively per DEPLOYMENT §9. The
corpus manifest MOVES (backend 1413 → 1418, badge 2321 → 2326 — the
stack gate's 5 tests; the six surfaces in the same commit). No
API-surface change; no schema change (v1.2.5 stands). The gate: pytest
1418P/0F/0S x2 · vitest 845/845 [unchanged] · tsc 0 · eslint 0/0 · ruff
0 tree-wide · mypy 596/823 [the ratchet holds] · e2e:full 63/63
[unchanged] · mobile-nav 17/17 + translate re-proven POST-change [the
THIRTIETH consecutive sprint, NO TailwindCSS v4 bug] · the corpus gate
4/4 · the stack gate 5/5 · the brief gate 4/4 · the schema-doc gate 4/4
· the runbook truth gate 5/5 · the p83 probe 9/9 · the env sweep zero
drift · npm audit 0 + pip-audit 0 · 8 screenshots (752-759)
pixel-verified via the canonical pair. The P94 register: the SECURITY
DEFINER read functions [still honestly unmotivated — the eighth
consecutive re-verification: no endpoint reads audit.event_log; all
membership reads are org-scoped RLS reads] + the standing F-13
remainder [lfs/archive/submodule — the third-rail class] + the live
Docker build-and-boot proof on a daemon-equipped host.

Current Status (2026-12-04 — P92 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P91 and the README status table for the
live numbers. P92 was THE STALE-BRIEF MISLEADING-LANDING CLOSURE — the
corpus gate's allowlist never covered the stale half of the class, found
live on the SURVIVING-STACK re-entry (PG/Redis/both dev servers/venv/
node_modules/chromium-1208 all up, both databases at the full P91 state;
every P91 baseline number reproduced BEFORE any change — pytest 1409 x2 ·
vitest 845/845 · e2e:full 63/63 · tsc 0 · eslint 0/0 · ruff 0 tree-wide ·
mypy 596/823 · the p83 probe 9/9 · the env sweep zero-drift · mobile-nav
17/17 — no live product defect): the repo-root brief family presented
March-2026 state as CURRENT — AGENT_BRIEF.md (v2.4.0, 2026-03-15: "321
tests / 94 API endpoints / 714+ tests"), ACCOMPLISHMENTS.md (the same
vintage: "Frontend v0.1.2 — 321 Tests / Database v1.0.3 — 30 Tables"),
apps/backend/BACKEND_STATUS.md (2026-02-25: "Phase 1 - Core Module (In
Progress)") — and the README's Documentation Map actively directed
"Coding agents, AI assistants" and "Project managers, stakeholders" to
them, the PAD directory tree labelling them "Progress Tracker"/
"Developer Guidelines" with no historical marker: any agent landing
there read numbers off by thousands (321 vs 845 web tests; 714+ vs 2321;
"Phase 1" vs P92-remediated). The fix per the P64 mark-never-rewrite
doctrine: dated ARCHIVED banners on all four files (the brief pair + the
backend status + the never-executed AGENT_BRIEF_UPDATE_PLAN) each
pointing at the live surfaces (CLAUDE.md + the README status table +
scripts/status_manifest.json), history preserved verbatim — no other
line changed — plus the README map rows/tree lines and the PAD tree
annotated "(historical snapshot (2026-03)" / "(ARCHIVED 2026-03)", all
pinned by the NEW standing gate tests/security/test_no_misleading_briefs_p92.py
(4 tests RED-first: the banners AND the map annotations — either half
regressing fails the suite naming the drift). The corpus manifest MOVES
again (backend 1409 → 1413, badge 2317 → 2321 — the new gate's 4 tests;
the six surfaces in the same commit). No API-surface change; no schema
change (v1.2.5 stands). The gate: pytest 1413P/0F/0S x2 · vitest
845/845 [unchanged] · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy
596/823 [the ratchet holds] · e2e:full 63/63 [unchanged] · mobile-nav
17/17 + translate re-proven POST-change [the TWENTY-NINTH consecutive
sprint, NO TailwindCSS v4 bug] · the corpus gate 4/4 · the brief gate
4/4 · the schema-doc gate 4/4 · the runbook truth gate 5/5 · the p83
probe 9/9 · the env sweep zero drift · npm audit 0 + pip-audit 0 · 8
screenshots (736-743) pixel-verified via the canonical pair. The P93
register: the SECURITY DEFINER read functions [still honestly
unmotivated — re-verified for the SEVENTH consecutive sprint: no
endpoint reads audit.event_log; all membership reads are org-scoped
RLS reads; the P85 rationale holds] + the standing F-13 remainder
[lfs/archive/submodule — the third-rail class].

Current Status (2026-12-04 — P91 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P90 and the README status table for the
live numbers. P91 was THE SCHEMA-VERSION LADDER REPAIR — a genuine
product-truth defect the last five sprints walked past, found live on the
session's FULL-WIPE rebuild: the P89 sprint added the schema §20 block and
stamped the changelog + banner v1.2.5 but never moved the P65 version-gate
pin, so the schema file's header box stayed at "Version: 1.2.4", the
version-gate test asserted 1.2.4 itself (the gate was structurally
preventing the header from catching up with the changelog — the suite
green while the ladder was broken), and DEPLOYMENT §13's upgrade ladder
stopped at v1.2.4: a production host following §13 verbatim had NO
documented path to the core.email_invitation table. The fix, TDD
RED-first: the version-gate test rewritten to DERIVE the expected header
version from the file's own changelog (the drift class made structurally
impossible); RED proven, the header fixed to 1.2.5, GREEN 7/7; §13's
ladder gains the v1.2.4 → §20 (v1.2.5) row. PLUS the schema-doc-truth
standing gate (tests/security/test_no_schema_doc_drift_p91.py — 4 tests
RED-first, the P84 corpus-truth doctrine applied to the schema-count
class: DEPLOYMENT §4's verify comment pinned to the DERIVED fresh-load
count [the prose said 31, the comment said 30; measured live: 31], §13's
ladder pinned to the changelog's latest version, the sandbox runbook's §3
comments + §0 convention 6 pinned to the live counts [the stale
30-tables/99-policies pair → the measured 31 objects / 103 policies], the
policy count read LIVE from pg_policies) + the runbook's sequential-probe
row extended with the translate probe (the session's own live race
observation: FAIL under a concurrent suite load, PASS sequential — the
documented shape, one probe the row didn't name). The environment: the
FULL-WIPE rebuild (every layer from DEPLOYMENT §2-§11: PG 17 via
setup_pg_z.sh, roles + both databases + the schema [measured live: 31
objects / 103 policies on a fresh v1.2.5 load], Redis 7.2.5 from source,
the venv, node_modules, chromium-1208, both dev servers, the canonical
bootstrap substrate); every P90 baseline number reproduced BEFORE any
change (pytest 1405 ×2 · vitest 845/845 · e2e:full 63/63 · tsc 0 ·
eslint 0/0 · ruff 0 tree-wide · mypy 596/823 · the p83 probe 9/9 · the
env sweep zero-drift) — no live product defect. No API-surface change;
the schema change is truth-restoring only (no SQL bytes moved). The
corpus manifest MOVES this sprint (the first movement since P89): backend
1405 → 1409 (the new gate's 4 tests), badge 2313 → 2317, the six surfaces
moved in the same commit (the P84 doctrine at a suite-count change). The
gate: pytest 1409P/0F/0S ×2 · vitest 845/845 [unchanged] · tsc 0 ·
eslint 0/0 · ruff 0 tree-wide · mypy 596/823 [the ratchet holds] ·
e2e:full 63/63 [unchanged] · mobile-nav 17/17 + translate re-proven
POST-change [the TWENTY-EIGHTH consecutive sprint, NO TailwindCSS v4
bug] · the corpus gate 4/4 [the manifest moved WITH the surfaces] · the
schema-doc gate 4/4 · the p83 probe 9/9 · the env sweep zero drift ·
npm audit 0 + pip-audit 0 · 8 screenshots (720-727) pixel-verified via
the canonical pair. The P92 register: the SECURITY DEFINER read
functions [still honestly unmotivated — re-verified for the SIXTH
consecutive sprint: no endpoint reads audit.event_log; all membership
reads are org-scoped RLS reads; the P85 rationale holds] + the standing
F-13 remainder [lfs/archive/submodule — the third-rail class].

Current Status (2026-12-04 — P90 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P89 and the README status table for the
live numbers. P90 was THE E2E ROW-SCOPING HARDENING + the HYGIENE BATCH —
the full-sprint audit's own four finds, all in the test/scaffold/docs
trees, ZERO product-code changes: the e2e row-scoping defect class in
email-invitations.spec.ts [the P89 session's own live full-run
observation — the revoked-token spec failing order-dependently at
62/63 — reproduced DETERMINISTICALLY this session with a seeded decoy
invitation: the unscoped getByText(/no account yet/i) strict-mode
collision (one row per pending invitation; any leftover Emailed row
from a failed earlier run trips it) + the first-row find((i) => i.id)
grab that can withdraw the WRONG invitation; the fix — every assertion
scoped to the row carrying the test's OWN email + the withdraw keyed
by the invitation's email; GREEN proven with the decoy STILL present,
the P74/P47 run-stability doctrine made structural] + the dead-var
closure [the P88/P89 e2e tree's 4 eslint warnings → 0 — members.spec's
orgId + the ownerToken cascade, context, memberToken;
email-invitations' emailField; the P69 no-dead-code doctrine's e2e
extension, behavior-freedom proven live] + the backend scaffold ruff
drift [conftest.py I001 + manage.py W293 ×2 → ruff 0 TREE-WIDE, all
cosmetic, inertness proven by the full pytest re-run] + the docs-truth
batch [DEPLOYMENT §9's stale vitest count corrected to the live
845/101; the sandbox runbook's §9 gains the NON-DESTRUCTIVE PG
recovery row — the P39-class half-alive pg/data with both databases
fully intact, recreated-empty-dirs + restart, walked live this session
with zero data loss — and the e2e row-scoping convention row for
future spec authors]. The environment: the SURVIVING-DATA recovery
path — the recycle kept the PG data (recovered non-destructively,
both DBs at the full P89 state: 45 tables/103 policies dev, 39 test)
while wiping the repo/venv/node_modules; the stack rebuilt per
DEPLOYMENT §2-§11 and every P89 baseline number reproduced BEFORE any
change (pytest 1405 ×2 · vitest 845 · e2e:full 63/63 · tsc 0 ·
eslint 0E/4W · mypy 596 · the p83 probe 9/9 · the env sweep
zero-drift) — no live defect. No API-surface change; no schema change
(v1.2.5 stands); NO suite-count change — the corpus manifest does not
move (1405 · 845 · 63 = 15+48 · badge 2313, the P84 doctrine's exact
no-change case). The gate: pytest 1405P/0F/0S ×2 [unchanged] · vitest
845/845 [unchanged] · tsc 0 · eslint 0/0 [4W → 0] · ruff 0 tree-wide
[3 → 0] · mypy 596/823 [the ratchet holds] · e2e:full 63/63
[unchanged] · mobile-nav 17/17 + translate re-proven POST-change [the
TWENTY-SEVENTH consecutive sprint, NO TailwindCSS v4 bug] · the
corpus-truth gate 4/4 · the p83 probe 9/9 · the env sweep zero drift ·
npm audit 0 + pip-audit 0 · 8 screenshots (704-711) pixel-verified
via the canonical pair. The P91 register: the SECURITY DEFINER read
functions [still honestly unmotivated — re-verified for the FIFTH
consecutive sprint: no endpoint reads audit.event_log; all membership
reads are org-scoped RLS reads; the P85 rationale holds] + the
standing F-13 remainder [lfs/archive/submodule — the third-rail
class].

Current Status (2026-12-04 — P89 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P88 and the README status table for the
live numbers. P89 was the EMAIL-TOKEN INVITATIONS pass (the P87 invite
model's registered boundary, closed: an unregistered email invited to an
organisation now receives a single-use claim link by email — the sha256
token-hash capability row, a 7-day expiry, the claim on the auth
namespace requiring BOTH the token AND the authenticated user's email
match, creating the ACCEPTED membership with the P85 invalidation seam;
the members POST dispatch: an existing user's email takes the P87
membership path byte-identical, an unregistered email takes the
email-token path — the typed user_not_found code retired by design)
PLUS THE N+1 PERF BATCH (the P87 sweep's registered notes: the
payment-void recompute [one grouped allocation aggregate, never one SUM
per document], the dashboard cash-position [three org-wide aggregates,
never two per bank account], the invoicing status counts [grouped
values()+annotate counts + the DB-side outstanding Sum — 18 document
SELECTs became ≤5]; each pinned by a RED-first query-count gate). The
schema: database_schema.sql §20 v1.2.5 — core.email_invitation + the
partial unique index (ONE outstanding invitation per (org, email)) +
the §17b RLS policy set, applied idempotently to both live databases.
The frontend: the Members card's Emailed rows with the gated Withdraw
flow + the register page's invite-link claim journey (/register?email=…
&token=… — the claim fires after registration; a typed failure surfaces
inline + falls back to the org-creation route). The e2e:
email-invitations.spec.ts (3 backend-gated specs incl. the FULL claim
journey — the token read from the DELIVERED email, the dev server's
console-backend log, the real channel). The gate: backend 1376 -> 1405P
x2 (14 service + 13 endpoint tests — the retired P87 404 test), vitest
800 -> 845/845 [101 files], e2e 60 -> 63 [15 + 48], tsc 0, eslint 0,
ruff 0 on touched files, mypy 596/823 [THE RATCHET SHRANK 630 -> 596 —
the TenantModel.save **kwargs annotation at the source retired 30+
no-untyped-call findings tree-wide, the P82 fix-at-source precedent],
mobile-nav 17/17 + translate re-proven POST-change [the TWENTY-SIXTH
consecutive sprint, NO TailwindCSS v4 bug], the corpus-truth gate 4/4
[1405 · 845 · 63 · badge 2313], the p83 probe 9/9, the env sweep zero
drift [two deliberate new keys: DEFAULT_FROM_EMAIL + INVITATION_WEB_URL,
both templated], npm audit 0 + pip-audit 0. The P90 register: the
SECURITY DEFINER read functions [still honestly unmotivated — no
endpoint reads audit.event_log; all membership reads are org-scoped RLS
reads; the P85 rationale holds] + the standing F-13 remainder
[lfs/archive/submodule — the third-rail class].

Current Status (2026-12-04 — P88 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P87 and the README status table for the
live numbers. P88 was the MEMBERS-MANAGEMENT UI pass — the P87
register's first item, the P87 six endpoints' first frontend consumer,
plus the roles list endpoint (the API seam the UI's role dropdowns
needed — no roles surface existed) and THE SPRINT'S LIVE FIND: the
tenant contextvar leak (TenantContextMiddleware set _current_org_id
and never reset it; TenantModel.save() auto-fills org_id from the
contextvar — a tenant row saved with org unset after ANY org-scoped
request inherited the PREVIOUS request's org, a cross-tenant
corruption vector, first observed live as the P88 system-role FK
violation; fixed with the token/finally reset, RED-first pinned by
tests/middleware/test_tenant_context_leak_p88.py). The frontend
surface: apps/web/src/hooks/use-members.ts (useMembers / useRoles /
useInviteMember / useChangeMemberRole / useRevokeMember + the
auth-surface pair useMyInvitations / useAcceptInvitation — the accept
refreshes the org list so the switcher picks the org up) + the
api-client members/roles/invitations endpoint seams + the Settings
Members card (settings/components/members-card.tsx — the roster
table with Active/Pending states; the can_manage_users-gated invite
form with the typed errors inline [user_not_found / already_member /
role_not_in_org], the role-change dialog, the revoke/withdraw confirm)
+ the dashboard InvitationsCard (dashboard/components/
invitations-card.tsx — the invited member's accept surface on BOTH
dashboard branches; a PENDING member cannot reach org-scoped routes)
+ the auth-provider fix (refreshOrganisations selects the
default/first org for an org-less user — the accept journey
previously left currentOrg null). The backend surface: the RoleListView
(GET /api/v1/{org_id}/roles/ — the org's own roles + the system
roles, the {results, count} envelope) + the contextvar-leak fix. The
e2e members.spec.ts (4 live round-trips: the roster, the typed
user_not_found error, the invite->pending->withdraw self-cleaning
round-trip, and the invited user's journey — the dashboard card ->
accept -> the switcher lists the org -> the Viewer's read-only
roster; register/invite/membership surfaces only, the p10 doctrine).
The gate: backend 1367 -> 1376P/0F/0S x2, vitest 800 -> 831/831
[100 files], e2e 56 -> 60 [15 always + 45 backend-gated], tsc 0,
eslint 0, ruff 0 on touched files, mypy 630/823 [the ratchet HELD —
the new files typed clean, zero net growth], mobile-nav 17/17 +
translate re-proven POST-change [the TWENTY-FIFTH consecutive sprint,
NO TailwindCSS v4 bug], the corpus-truth gate 4/4 [1376 · 831 · 60
= 15+45 · badge 2267], the p83 probe 9/9, the env sweep zero drift,
npm audit 0 + pip-audit 0, 8 screenshots (672-679) pixel-verified
via the canonical pair. The P89 register: the email-token
invitations for unregistered users + the SECURITY DEFINER read
functions [the SQL sprint] + the N+1 perf batch [the sweep's
registered notes] + the standing F-13 remainder [lfs/archive/
submodule — the third-rail class].

Current Status (2026-12-04 — P87 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P86 and the README status table for the
live numbers. P87 was the MEMBERSHIP-MANAGEMENT ENDPOINTS pass — the P86
deferred register's first item, re-verified live this session [the P85
mutation-site census still held: the only production UserOrganisation
writes were the org-creation create and the is_default flag update —
the invalidation trio had ZERO real consumers, so the registered B-9
window (a revoked member keeping access up to the 300s cache TTL)
could not be closed by construction: no revoke surface existed]: the
service seam apps/core/services/membership_service.py [invite_member —
an existing user by email, a PENDING membership with invited_by
recorded, the typed guards user_not_found/already_member/
role_not_in_org; accept_membership — only the invited member,
idempotent; revoke_membership — the last-Owner guard, THE B-9 closer:
the cached-True dies at the revoke site; change_member_role — the
same guards; EVERY mutation carries the P85 invalidate seam] + the
six endpoints [the org-scoped members surface: GET roster incl.
pending / POST invite / PATCH role / DELETE revoke — can_manage_users
gated via the NEW CanManageUsers permission class, the Role model's
own flag finally consumed; the member's own NON-org-scoped auth-surface
pair: GET api/v1/auth/invitations/ + POST auth/invitations/{id}/
accept/ — the verified design constraint: a PENDING member cannot
reach org-scoped routes, so accept must live on the auth namespace] +
the MembershipSerializer; the two audit finds that rode along (both
Verified live this session): the UserOrganisation.is_active doubled
@property [any read raised TypeError; zero consumers pre-P87 — dead
code on exactly this sprint's surface; the new serializer consumes the
fixed property] + the P86 BCRS toggle's aria-describedby hint wiring
[the P86 plan's own spec, now GREEN]. The sprint ran on a FULLY-REBUILT
host (git clone → rootless PG 17 via setup_pg_z.sh → role + BOTH
databases → the SQL-First schema [30 tables · 99 policies, zero errors]
→ Redis built from source [PONG] → the venv → node_modules +
chromium-1208 → both dev servers → the canonical substrate) with the
full P86 baseline reproduced BEFORE any change [pytest 1333/1333 ·
vitest 799/799 · tsc/eslint 0 · e2e:full 56/56 · mobile-nav 17/17 +
translate PASS first-run · mypy 630/823 · the p83 probe 9/9 · the env
sweep zero-drift — no live defect]. The 34-test batch RED-first [17
service-contract + 14 endpoint incl. the live B-9 round-trip: invite →
accept → the org-scoped gate ADMITS the member → revoke → the next
lookup is the DB's truth + 3 is_active property tests]. The gate:
backend 1333P → 1367P/0F/0S ×2 · vitest 799 → 800/800 [the
hint-association spec] · tsc 0 · eslint 0 · mypy 630/823 [the ratchet
HELD — the new files typed clean, zero net growth; the QuerySet/serializer
generics typed] · e2e:full 56/56 unchanged [no browser surface this
sprint — the members UI is the registered P88 item] · mobile-nav 17/17
+ translate [re-proven POST-change — the TWENTY-FOURTH consecutive
sprint, NO TailwindCSS v4 bug] · the corpus-truth gate 4/4 [the manifest
+ the six surfaces moved together: 1367 · 800 · 56 = 15+41 · badge
2223] · the probes PASS · 8 screenshots (656-663) pixel-verified via
the canonical script · the .env.example sweep holds [zero drift — no
new env vars]. The P88 register: the members-management UI [the
frontend surface] + the email-token invitations for unregistered
users + the SECURITY DEFINER read functions [the SQL sprint — now
motivated by the membership surface] + the standing F-13 remainder
[lfs/archive/submodule — the third-rail class].)

Current Status (2026-12-03 — P86 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P85 and the README status table for the
live numbers. P86 was the BCRS UI AFFORDANCE pass — audit report 2's F-12 +
the F-13 hygiene register's safe subset, re-verified live this session
[F-12: is_bcrs_deposit fully supported API-side [the model, the
serializers, the GST engine's statutory exemption, the F5 exclusion, the
quote conversion, the Peppol mapping] and the plumbing reached the row
[the schema default + calculateLineGST + the memo deps] but ZERO UI
affordance — the flag only reachable by API clients; F-11 audited first
and found already-fixed [the README Quick Start sequences role/DB
creation before the schema load]; F-13 re-measured: docker/'s 13
numbered HF dockerfile variants, 112 per-session capture scripts]. The
sprint ran on the SURVIVED host (the repo, PG 17 with data, Redis, the
venv, node_modules + chromium-1208 all intact; the stack up: backend 200
· web 307) with the full P85 baseline reproduced BEFORE any change
[pytest 1333/1333 · vitest 795/795 · tsc/eslint 0 · mypy 630/823 ·
mobile-nav 17/17 + translate PASS first-run · the p83 probe 9/9 — no
live defect; the twenty-third consecutive no-Tailwind-bug verdict
held]. The executed remediation (TDD RED-first): (1) the per-line BCRS
deposit toggle [invoice-line-row.tsx — an accessible real checkbox +
label + the GST-exempt hint in the tax-code column; checking it drives
the engine's EXISTING exemption — the live preview drops the tax slice
(109.00 -> 100.00 at SR 9%), reversible; zero engine/form changes —
the plumbing was already wired]; (2) the 4-test vitest batch RED-first
[the accessible render, the unchecked default + normal GST, the checked
exemption, the hint] + the 3-spec e2e file [the accessible render +
the statutory exemption round-trip + the keyboard-operable Space
toggle — all against the live stack, the invoices.spec.ts navigation
doctrine]; (3) the docker/ prune [the 13 numbered
hugging_face_space_dockerfile_* variants deleted — grep-zero-references
first, the real 5 kept: Dockerfile, entrypoint.sh, run_tests.sh,
HF_docker_config.md, TROUBLESHOOT_HF_Space.md]; (4) the capture-script
consolidation [112 per-session scripts pruned; the last 2 sprint pairs
kept as templates; the ONE canonical arg-driven
scripts/capture-screenshots-session.js +
scripts/verify-screenshots-session.py pair — proven live by this
sprint's own 640-647 set, DOM-truth asserted + pixel-verified]; (5)
the git-lfs / archive-branch / skills-submodule items REGISTERED as
the standing F-13 remainder with the third-rail rationale [a history
rewrite on a live public main with 86+ pushed sprints — not executed].
The gate: backend 1333P/0F/0S unchanged [no backend byte] · vitest
799/799 [795 + the 4 toggle tests] · tsc 0 · eslint 0 · mypy 630/823 ·
e2e:full 56/56 [53 + the 3 BCRS specs] · mobile-nav 17/17 + translate
[re-proven POST-change — the TWENTY-THIRD consecutive sprint, NO
TailwindCSS v4 bug] · the corpus-truth gate 4/4 [the manifest +
the six surfaces moved together: 1333 · 799 · 56 = 15+41 · badge
2188] · 8 screenshots (640-647) pixel-verified · the .env.example
sweep holds [eighteenth consecutive]. The P87 register: the SECURITY
DEFINER read functions [the SQL sprint] + the invite/revoke endpoints
[the product feature] + the standing F-13 remainder [lfs/archive/
submodule — the third-rail class].)
Current Status (2026-12-03 — P85 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P84 and the README status table for the
live numbers. P85 was the MEMBERSHIP-CACHE INVALIDATION pass — audit
report 2's F-07 cache seam, re-verified live this session [the
tenant-context middleware cached POSITIVE membership 300s with NO
invalidation surface anywhere in the tree — the registered B-9
revocation window: a revoked member keeping access up to the TTL;
the mutation-site census: the only production UserOrganisation writes
are the org-creation create and the default-flag update — there is
no invite/revoke/role-change surface yet, which is exactly why the
finding sat registered]. The sprint ran on the SURVIVED host (the
repo, PG 17 with data, Redis, the venv, node_modules + chromium-1208
all intact; the stack up: backend 200 · web 307) with the full P84
baseline reproduced BEFORE any change [pytest 1328/1328 · vitest
795/795 · tsc/eslint 0 · mypy 631/823 · mobile-nav 17/17 + translate
PASS first-run · the p83 probe 9/9 — no live defect this time; the
twenty-second consecutive no-Tailwind-bug sprint held]. The executed
remediation (TDD RED-first): (1) the library seam
common/membership_cache.py [verify_membership — the middleware's own
cache dance lifted out, the P17 positive-only caching preserved;
verify: the fail-open-on-Redis-down doctrine] + the invalidation trio
[invalidate / invalidate_user / invalidate_org — the 5-test RED-first
batch pins the cached-True-survives-delete window as the pre-fix
behavior then the fixed contract; the Redis SCAN walk is
prefix-normalized against Django's :1: version+db key prefix, probed
live: the raw client sits at cache._cache.get_client(key, write=True)
and scan_iter is the non-blocking walk]; (2) the middleware delegates
to the seam [byte-equal behavior; its inline cache dance and the
unused cache import retired]; (3) the org-creation site carries the
seam [a grant also invalidates — belt-and-braces, every future
membership mutation copies the line]; (4) the F-07 doc seam closed
[the README multi-tenancy row scoped: RLS defends against app query
bugs, the app role itself is trusted — the registered architectural
limit]; (5) the F-09 claim reworded [the PAD §5 wording now states
the true invariant — no persistent token storage; the refresh token
never handled by JS — instead of the overbroad NEVER-access wording];
the classifier kept at 5 - Production/Stable with the rationale
documented; the SECURITY DEFINER read functions stay registered for a
later SQL sprint [no revoke surface to defend against yet — building
them now is speculative surface area]. The gate: pytest 1333P/0F/0S
[1328 + the batch's 5] · vitest 795/795 (inertness) · tsc/eslint/ruff
0 · mypy 631/823 · e2e:full 53/53 · mobile-nav 17/17 + translate ·
the probes PASS · the corpus-truth gate 4/4 [the manifest + the six
surfaces moved together — the P84 doctrine enforced by its own gate]
· 8 screenshots (632-639) pixel-verified · npm audit 0 + pip-audit 0
· the .env.example sweep holds. The P86 register: the BCRS UI
affordance + the Quick Start/archive/LFS/skills-submodule hygiene
[F-11/12/13]; the SECURITY DEFINER read functions ride a later SQL
sprint.)
Current Status (2026-12-03 — P84 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P83 and the README status table for the
live numbers. P84 was the CORPUS-TRUTH pass — audit report 2's F-06
[re-verified across the corpus this session: the status bodies had
drifted behind the headers — README 2,096 vs the live 2,176; the
1270/1279 backend rows vs the live 1,328; the 779/48 frontend row vs
the live 795/53; the PAD 2,026 table vs the live 2,176]. The sprint
ran on the SURVIVED host (the repo, PG 17 with its data [30-table
fresh-load shape + the documented test-runtime accumulation], Redis,
the venv, node_modules + chromium-1208 all intact; the stack up:
backend 200 · web 307) and the fresh-session baseline re-run caught a
REAL DEFECT before any change was made: the P83 overdue-sweep test
FAILED (1 failed, 1323 passed) — the date-line window bug [the
fixtures used date.today() — server-local UTC+8 — while the task
filters timezone.now().date() — UTC; between 16:00 UTC and midnight
UTC the two disagree, so the test's truth depended on the wall-clock
hour; it passed at P83 time only because that run happened inside the
agreement window]. Fixed: every fixture date now derives from _today()
— timezone.now().date(), the task's own clock — the suite is
date-line-independent at any hour. The executed remediation (RED-first
where the target was the drift): (1) the standing corpus-truth gate
[tests/security/test_no_status_corpus_drift_p84.py — 4 tests: the
six-surface walk + the manifest self-consistency + the stale-marker
guard + the generator render; RED while the surfaces carried 2,096/
1270/1279/779-48/2,026 → GREEN after the corrections]; (2) the single
source [scripts/status_manifest.json — backend 1328 · web 795 · e2e
53 = 15+38 · badge 2176] + the generator [scripts/status_block.py];
(3) the six status surfaces corrected [the README test-suite intro +
backend row + frontend-unit row + expected-output comment + badge, the
CLAUDE frontend row, the PAD Test Coverage row, DEPLOYMENT §7's
comment — the historical changelog lines carry their era's numbers
VERBATIM by doctrine, deliberately outside the walk]. The gate: pytest
1328P/0F/0S (1324 + the gate's own 4; the date-line fix re-proven
inside the FULL suite run — the exact context where the defect first
surfaced) · vitest 795/795 (inertness — zero web source change) ·
tsc/eslint/ruff 0 · mypy 631/823 · e2e:full 53/53 · mobile-nav 17/17 +
translate — the TWENTY-FIRST consecutive sprint, NO TailwindCSS v4
bug · the p47/p48/p53/p54/p55/p58/p62/p63/p72f3/p83/p84 probes PASS ·
8 screenshots (624-631) pixel-verified · npm audit 0 + pip-audit 0 ·
the .env.example sweep holds. The P85 register: the membership-cache
invalidation + the RLS trust-boundary claim rewording + the SECURITY
DEFINER read functions [F-07/08/09]; P86: the BCRS UI affordance + the
Quick Start/archive/LFS hygiene [F-11/12/13].)
Current Status (2026-12-03 — P83 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P82 and the README status table for the
live numbers. P83 was the LIVE-E2E-IN-CI pass — audit report 2's F-05
[re-verified against ci.yml this session: the e2e job ran the no-backend
subset only — 15P/38S — while the 53-spec live suite never ran on any
push; an API<->UI contract regression would ship GREEN from CI]. The
sprint ran on a fully-rebuilt host (the repo re-cloned; PG 17 rootless
re-installed via docs/setup_pg_z.sh — 30 tables · 99 policies into BOTH
DBs, zero errors; Redis rebuilt from source [PONG]; the venv +
node_modules + chromium-1208 reinstalled; the dev stack up: backend 200
· web 307) and every P82 baseline number reproduced exactly BEFORE any
change (pytest 1320 · vitest 795/795 · tsc/eslint 0 · mypy 631/823 ·
e2e:full 53/53 · mobile-nav 17/17 + the translate probe PASS — the
TWENTIETH consecutive sprint, NO TailwindCSS v4 bug). The executed
remediation (all RED-first): (1) the e2e-live CI lane [PG 16 + Redis 7
service containers — the backend-tests job's own shape; the SQL-First
schema into ledgersg_dev; the framework-table migrate; the Django
backend on :8000 with a health-endpoint readiness wait; the canonical
bootstrap substrate; E2E_API_URL at the step env + --workers=1 — the
serial contract restated at the invocation; wired into the ci-summary
needs so the lane gates the pipeline's overall status; the no-backend
subset stays the fast lane — the audit's own instruction]; (2) the
standing probe [scripts/p83-probe-ci-live-e2e.py — 9/9, the p63/p72f3
REAL-YAML-walk idiom: services, schema, migrate, backend, substrate,
E2E_API_URL, workers, the summary lane]; (3) the F-10 residue
[mark_overdue_documents_task itself had ZERO direct tests — 4 new tests:
past-due APPROVED flips OVERDUE, future-dated stays, DRAFT untouched,
the org iteration + the {"marked": n} return shape]; (4) the
claim-precision register [the security badge scoped to the closed
findings register, the WCAG bullet AA, the Quick Start's host-agnostic
verification, the roadmap E2E/CI-CD items checked off, the CLAUDE.md
status-table + Latest-Milestone drift]. The gate: pytest 1324P/0F/0S ·
vitest 795/795 (inertness — zero web source change) · tsc/eslint/ruff 0
· mypy 631/823 · e2e:full 53/53 · mobile-nav 17/17 + translate · the
p47/p48/p53/p54/p55/p58/p62/p63/p72f3/p83 probes PASS · 8 screenshots
(616-623) pixel-verified · npm audit 0 + pip-audit 0 · the .env.example
sweep holds. The P84 register: the corpus-truth standing gate [every
test-count line/badge pinned to the measured suite — the generated
status block injected into all 8 docs]; P85: the membership-cache
invalidation + claim precision remainder; P86: the BCRS UI affordance
+ the Quick Start/archive/LFS hygiene.)
Current Status (2026-12-03 — P82 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P81 and the README status table for the
live numbers. P82 was the FX POSTING-BASIS pass — the P81 deferred
register's first item [audit report 2's F-04, re-verified at every seam
this session: journal lines carried no currency/rate/base columns; the
document/line base_* columns defaulted 0 and were never written; the
core.exchange_rate table had ZERO service consumers; payments hardcoded
fx_gain_loss=0]. The sprint ran on the recycled host (the repo, Redis,
the venv, chromium-1208 and paramiko taken; PG's deb cache + root +
data survived but the data was the stale foreign-lineage shape — wiped
+ re-initdb'd per the P63 doctrine) — and every P81 baseline number
reproduced exactly BEFORE any change (1306P x2 · 795/795 x2 · tsc/
eslint 0 · mypy 819/823 · mobile-nav 17/17 + translate — the
NINETEENTH consecutive sprint · NO TailwindCSS v4 bug). The executed
remediation (all TDD RED-first, +14 tests): (1) the rate-resolution
service [apps/core/services/exchange_rate_service.py — the rate
table's FIRST consumer: SGD=1.0 by definition, the latest
at-or-before row per the IRAS consistent-source doctrine, org-scoped,
FAIL-CLOSED: a missing rate raises a typed ValidationError naming the
currency and date — never the silent 1.0 that mixed currencies in the
TB]; (2) the document seam [post_invoice resolves the rate at the
document date, stamps the document's exchange_rate + base_subtotal/
base_total_gst/base_total_amount + every line's base_* amounts, and
threads currency+rate through all six posting-line shapes]; (3) the
create_entry seam [optional per-line currency/exchange_rate — absent
defaults SGD/1.0, every pre-P82 caller byte-compatible; base_debit/
base_credit = money(amount x rate); the entry BALANCES IN BOTH
DIMENSIONS — the double-entry invariant now verified in the base
basis too]; (4) the payment seam [the realized difference: the AR leg
settles at the invoice's BOOKED base, the cash leg at the payment
rate — the difference lands in fx_gain_loss + posts to the seeded
7500 FX Gain / 8100 FX Loss accounts (resolved by code, fail-closed
if the chart lacks them); recognition runs ONLY against POSTED
documents — an unposted document has no booked basis (the P48 test
suite's semantics preserved, 26/26 GREEN); SGD x SGD is byte-identical
inertness]. BONUS (found by the mypy ratchet): typing the exception
base's constructors eliminated the no-untyped-call class tree-wide —
the ratchet SHRANK 819 → 631 (a 192-error shrink). The gate:
pytest 1320P/0F/0S x2 · vitest 795/795 x2 (inertness — zero web
source change) · tsc/eslint/ruff 0 · mypy 631/823 · build:server
green + prod-CSP 5/5 · e2e:full 53/53 + the deterministic RESET OK ·
the p47/p48/p53/p54/p55/p58/p62/p63 probes PASS · mobile-nav 17/17 +
translate — the NINETEENTH consecutive sprint, NO TailwindCSS v4 bug
(re-proven POST-change) · 8 screenshots (608-615) pixel-verified ·
npm audit 0 + pip-audit 0 · the .env.example sweep holds. Period-end
revaluation of open FX positions remains the roadmap item (the plan's
documented non-goal).)

Current Status (2026-12-03 — P81 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P80 and the README status table for the
live numbers. P81 was the STORECOVE CONTRACT-TRUTH pass — the execution
vehicle for the two external audit reports the user added this session
(docs/AUDIT_REPORT_LEDGERSG_2026-12-03_1.md and _2.md; every finding
verified against the source before execution — the verification register
is the P81 report's annex). The sprint ran on the recycled host (the
repo, Redis, the venv, node_modules, chromium-1208 and paramiko taken;
the PG deb cache + extracted root + the ssh shim survived; the PG data
was the stale pg_notify-missing shape — wiped + re-initdb'd per the P63
doctrine) — and every P80 baseline number reproduced exactly BEFORE any
change (1286P/0S x2 · 795/795 x2 · tsc/eslint 0 · mypy 822/823 ·
mobile-nav 17/17 + translate — the EIGHTEENTH consecutive sprint ·
NO TailwindCSS v4 bug). The executed findings: (1) the Storecove
adapter's payload was an INVENTED contract (type/format/content/
encoding + recipient/sender — none of it in Storecove's OpenAPI
v2.0.1 DocumentSubmission) — rewritten to the real shape
[documentType type-aware, base64 rawDocumentData, the mandatory
legalEntityId threaded from a new settings column
access_point_legal_entity_id, routing.eIdentifiers parsed from the full
peppol_id, the retry-safe idempotencyGuid] — 11 contract tests RED
against the old shape, GREEN on the rewrite; (2) the premature
DELIVERED-on-201 closed [TRANSMITTING after AP acceptance; DELIVERED
only from a confirmed status check] + the never-scheduled polls seeded
[the service dispatches check_transmission_status_task +60s after
every acceptance; scripts/seed_beat_tasks.py idempotently seeds the
three housekeeping PeriodicTasks — the status-poll sweep, the 90-day
cleanup, the OVERDUE marker (the F-10 dead state-machine branch's
producer — two new tasks)]; (3) the 404-as-auth misread closed
(F-15); (4) the audit report 1's H-01 — CONFIRMED-LIVE this session
(a Contact saved with a current-org context raised
RelatedObjectDoesNotExist — executed RED) — TenantModel.save() now
guards on the raw org_id column; (5) the AuditEventLog model's
on_delete=CASCADE aligned to the no-FK DDL truth (DO_NOTHING) +
the Contact.contact_type model default the DB CHECK demands
(CUSTOMER — the P80 live IntegrityError's last unguarded path). The
docs drift the audits verified, corrected: the README badge (2150 =
1302+795+53, the measured P81 counts), the WCAG badge (AA — the
token-verified level), the security badge scoped, the Quick Start
sequenced through §3/§4 + the runbook pointer, the backend README
(schema v1.2.4 + NUMERIC(19,4)), the pyproject classifier
(Production/Stable), the BCRS wording (API-side), the roadmap tick.
The deferred findings (recorded honestly in the plan §1): F-04 FX
posting → P82; F-05 live e2e in CI → P83; F-06's standing
corpus-truth gate → P84; F-07/F-08's engineering halves + F-10's
remaining bits → P85; F-11/12/13 hygiene → P86. The suite moves
1286 → 1302 (+16); the web suite 795/795 unchanged is the inertness
proof; the mobile-nav verdict holds for the EIGHTEENTH consecutive
sprint — NO TailwindCSS v4 bug (re-proven POST-change).)

Current Status (2026-12-03 — P80 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P79 and the README status table for the
live numbers. P80 was the CANONICAL-CONTACT BACKFILL pass + the
sandbox-runbook deliverable. The sprint ran on a FULLY-WIPED host —
the recycle took the repo, the PG data, Redis, the venv, node_modules,
the ssh shim and paramiko (only the PG deb cache, the extracted PG
root and chromium-1200 survived; the third full rebuild in five
sessions) — and the rebuild took ZERO detours (the P79-era deviations
avoided by following the documented conventions), every P79 baseline
number reproduced exactly BEFORE any change: ZERO drift (backend
1281P/0S x2 · vitest 795/795 x2 · tsc/eslint 0 · mypy 822/823 ·
build + prod-CSP 5/5 · the CI shape 15P/38S · rls_smoke 13/13 ·
mobile-nav 17/17 + translate PASS — the SEVENTEENTH consecutive
sprint · all standing probes PASS · audits 0). The finding: the
RESET-OK line's documented contract ("names the full canonical world
… 4 contact(s)") was broken on pre-e2e hosts — the three e2e marker
contacts are minted by the specs' own beforeAll and the reset gate
asserted the set one-sidedly (strays rejected, missing markers
ignored), so the fresh host printed "3 contact(s)" (executed RED on
the session's own rebuilt host, running the documented §7 order —
reset BEFORE any e2e). The fix: the reset gate find-or-creates the
missing canonical marker rows before counting (the markers' own
doctrine: name + contact_type=CUSTOMER + is_customer — the DB's
contact_contact_type_check forbids blank even though the model's
CharField does not, a live constraint the first draft hit), making
the RESET OK line byte-identical on every host state; the specs'
beforeAll reuses the rows (e2e:full 53/53 re-proven; the p53/p54/p55
trilogy PASS; idempotence proven). The deliverable: the validated
rebuild sequence is now the runbook skill file
docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md (the §0
conventions, the recycle-survival survey, PG/Redis/venv/chromium, the
.env files, the dev servers + the substrate bootstrap, the readiness
gate, the troubleshooting table) — pinned to the codebase by the
standing truth gate tests/security/test_sandbox_runbook_truth_p80.py
(5 tests: the test-DB name, the app-role password line, LOG_DIR,
every named entry point, the suite-count floor — TDD-proven: the §0
line broken → RED → restored → GREEN). The suite moves 1281 → 1286
(+5); the web suite 795/795 unchanged (the inertness proof); ruff 0;
no schema change, no API-surface change, no web source change, no new
env var. The examined-but-no-finding surfaces, honestly: the p53 S2
transient did NOT reproduce under three structured attempts
(unreproducible; recorded in the runbook's §0 as the
probe/suite-overlap rule); the management-command seam closed EMPTY
(zero custom commands); the skills-catalog seam internally consistent
(343+7+22+9=381 — and the runbook lives in docs/, not skills/). The
standing verdicts: mobile-nav 17/17 + translate PASS — the
SEVENTEENTH consecutive sprint, NO TailwindCSS v4 bug (re-proven
POST-change); the vitest + playwright suites present + CI-wired (the
ninth confirmation).)

Current Status (2026-12-02 — P79 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P78 and the README status table for the
live numbers. P79 was the DEAD-TEST-RUNNER pass. The sprint ran on a
REBUILT host — the sandbox recycled mid-session (the repo, the PG data
[P39 partial-survival shape], Redis, the venv and node_modules all gone;
chromium + the PG deb cache survived) and the full documented §3-§7
recovery was re-walked (schema into BOTH DBs [30 tables · 99 policies],
Redis built from source, the venv + node_modules + the matching chromium
reinstalled, the stack up, the substrate bootstrapped canonical) — every
P78 baseline number reproduced exactly BEFORE any change: ZERO drift
(backend 1279P/0S x2 · vitest 795/795 x2 · tsc/eslint 0 · mypy 823/823 ·
build + prod-CSP 5/5 · the CI shape 15P/38S · rls_smoke 13/13 ·
mobile-nav 17/17 + translate PASS — the SIXTEENTH consecutive sprint ·
all standing probes PASS · audits 0). The finding + remediation: the
TEST-INFRASTRUCTURE surface (audited via the recovery walk itself —
the session re-derived the §4/§7 bootstrap, then examined the
ALTERNATIVE path the corpus promises): common/test_runner.py's
SchemaTestRunner, wired by TEST_RUNNER in config/settings/testing.py
and documented in AGENTS.md's test section as a working "Alternative"
to pytest, had ZERO live consumers (pytest never instantiates it —
conftest's django_db_setup is `pass`; CI never invokes manage.py test)
and was BROKEN BY CONSTRUCTION: its setup_databases loaded the schema,
THEN super() tried to re-create the same test database — the
DuplicateDatabase destroy prompt (executed RED: EOFError exit 1 on any
real DB test), and a "yes" at the prompt DROPPED the
§4-pre-initialised DB empty AFTER the runner's own load (the
load-then-drop ordering wrong by construction). The P71 dead-code
class, missed by the P71 sweep. The fix: the pure-removal + gate
pattern — the runner file + the TEST_RUNNER key + the AGENTS.md
"Alternative" block deleted (no replacement runner built; pytest is
the single documented path, per DEPLOYMENT §7), and the standing gate
tests/security/test_no_dead_test_runner_p79.py (the P71 AST-walk
shape) pins the closure: no LOCAL module may subclass Django's test
runners, no settings module may assign TEST_RUNNER. The suite 1279 →
1281 (+2 the gate's tests); the mypy ratchet shrinks 823 → 822/823
(the runner carried 1 error — the never-grows rule holds with +1
headroom). The §4 fresh-host path itself was validated by the recovery
walk (the session's three detours — a wrongly-named test DB, a custom
app-role password vs the documented CHANGE_ME_IN_PRODUCTION default,
a LOG_DIR override vs the documented default — were deviations FROM
the docs, repaired BY the docs: the validation). The standing
verdicts: mobile-nav 17/17 + translate PASS — the SIXTEENTH
consecutive sprint, NO TailwindCSS v4 bug (re-proven POST-change);
the vitest + playwright suites present + CI-wired (no gap, the eighth
confirmation); the web suite 795/795 UNCHANGED x2 — the inertness
proof; e2e:full 53/53 from the canonical reset.)

Current Status (2026-12-02 — P78 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P77 and the README status table for the
live numbers. P78 was the AUDIT-ORPHAN pass. The sprint ran on a SURVIVED
host (the first non-recycled host in four sessions: PG running with its
data intact [30 tables · 99 policies], Redis PONG, the venv +
node_modules + chromium intact, the stack up, the substrate canonical)
and every P77 baseline number reproduced exactly BEFORE any change —
ZERO matrix drift. The finding + remediation: the GC's own
TRIGGER-WRITTEN audit rows escaped every collection — the audit trail
is written by DB triggers (audit.log_change() on 8 org-scoped
tables), the Django collector plans its audit-row cascade BEFORE the
triggers write the collection's own DELETE records, and the table
carries no FK by design (the append-only trail's independence) — so
the escapees accumulated forever (executed RED: a fresh p52
universe's collection RAISED the orphan count 2005 → 2670; the
measured standing pile: 4000 rows = 72% of the table), while the
GC's docstring claimed "audit rows" collected — false in fact. The
fix (all tooling-layer): the GC's post-delete SWEEP (every dead-org
event_log row — its own escapees + the accumulated pile; the demo
org's canonical history untouched; GREEN: 4000 collected → 0, the
demo org's 1045 rows retained) + the gate's zero-orphan ASSERTION +
the RESET OK "audit orphan(s) 0" segment + the --gate-only FAIL-path
proof flag (planted orphan → exit 1 naming the problem; the sweep
then heals it — the reset heals what it can, the gate catches what
it can't) + the p55 regex parsing the new AND every historical shape
(one word-order bug in the first draft caught by the probe itself).
The examined-but-no-finding surfaces: the user-orphan class ZERO;
the bank-account field-level and org-settings surfaces carry no
mutator. The standing verdicts: mobile-nav 17/17 + translate PASS —
the FIFTEENTH consecutive sprint, NO TailwindCSS v4 bug (re-proven
POST-change); the vitest + playwright suites present + CI-wired (no
gap, the seventh confirmation); the CI pipeline GREEN on 75ef0b08
(actions-page read); backend 1279P/0S UNCHANGED x2 + web 795/795
UNCHANGED x2 — the inertness proofs; e2e:full 53/53 from the
remediated canonical reset + the post-e2e reset leaving 0 audit
orphans.)

Current Status (2026-12-02 — P77 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P76 and the README status table for the
live numbers. P77 was the CANONICAL-PROFILE pass. The sprint ran on a
FULL-RECYCLE fresh host (the repo re-cloned at f8cddeb; PG re-initdb'd
after the documented partial-survival class — pg_notify missing under a
surviving PG_VERSION; the ledgersg role + both databases + the schema
re-created [§4's counts exact: 30 tables · 99 policies]; Redis
re-installed rootless; the venv + node_modules + chromium rebuilt; the
substrate bootstrapped + reset to canonical) and every P76 baseline
number reproduced exactly BEFORE any change — ZERO matrix drift. The
finding + remediation: TWO MINTERS DISAGREED on the canonical
contact's profile — the bootstrap's documented "truthful profile"
(P50: uen 519234567K · gst_reg_number M9123456X · peppol_id
0195:519234567K · email billing@demotrading.example.sg) vs the p11
e2e helper's UNCONDITIONAL PATCH of its own round-trip vector over
the same row (uen T08LL1234A et al — the edit-dialog prefill surface
under test, staying BY DESIGN). The pre-P77 reset gate asserted the
contact NAME SET only: executed RED — RESET OK printed (exit 0) while
the canonical row carried p11's mutated profile, the "canonical
world" claim false in fact on the profile surface. The fix rides the
P75 "Demo Operating" precedent in the RESET layer: the compactor
RESTORES the bootstrap's mint on every reset (idempotent; the
non-minted phone/address/postal fields reset to blank, the
bootstrap's own shape) + the gate ASSERTS the canonical profile (a
VERIFY FAIL names the drifted fields). GREEN: the p11-mutate →
reset-restore round trip psql-verified; a hand-mutated profile is
healed by the restore before the assertion runs — the reset heals
what it can, the gate catches what it can't. The standing verdicts:
mobile-nav 17/17 + translate PASS — the FOURTEENTH consecutive
sprint, NO TailwindCSS v4 bug (re-proven POST-change); the vitest +
playwright suites present + CI-wired (no gap, the sixth
confirmation); the CI pipeline GREEN on all three P76-era pushes
(actions-page read); backend 1279P/0S UNCHANGED x2 + web 795/795
UNCHANGED x2 — the inertness proofs; e2e:full 53/53 from the
remediated canonical reset + the post-e2e reset restoring the
canonical profile.)

Current Status (2026-12-01 — P76 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P75 and the README status table for the
live numbers. P76 was the E2E MINT-CONVENTION pass. The audit ran on a
survived host (the sandbox kept the repo at eb4070e6 + PG running with
both databases + all four roles + the §4-exact schema [30 tables · 47
NUMERIC(19,4)], Redis, the venv, node_modules, chromium, and the live
stack on :8000/:3000 — the first fully-survived verification); a
mid-session recycle re-cloned the repo and the sprint was re-executed
deterministically with the same findings, every gate re-measured on
the re-built host. Every P75 baseline number reproduced exactly BEFORE
any change — ZERO matrix drift. The findings + remediation:
(1) P76-M1 — the p10 e2e spec's self-serve register mint was INVISIBLE
to the GC (it minted e2e-p10-<stamp>@ledgersg.sg — the DEMO user's
domain — while the GC collects only @ledgersg.example.sg +
rls_smoke_*@example.com; verified live: FOUR accumulated "E2E P10
Org" universes, each ~125 rows, stood through every
make substrate-reset while the RESET OK line printed "probe set 0
users / 0 orgs" — false in fact). Fixed on both faces: the spec's
mint now carries the probe convention domain (GC-collectable by
construction; the register endpoint has no domain restriction — the
journey unchanged) + the GC gained a THIRD criterion for the
accumulated universes (the e2e-p10- prefix + @ledgersg.sg pair — never
the bare domain, the demo account's own). GREEN: all four universes
collected; the remediated spec's fresh mint collected by the post-e2e
reset. (2) P76-M2 — the canonical CONTACT world: the reset gate never
looked at invoicing.contact and the compactor had no contact
collection (executed RED: a stray "E2E-STRAY" contact survived every
RESET OK uncounted). The fix: the compactor collects every
"E2E"-prefixed contact no document or payment references
(RESTRICT-aware) + the gate asserts the canonical four (the
bootstrap's "Demo Trading Pte Ltd" + the three e2e markers) + the
RESET OK line names the count (4 contact(s)); the p55 probe's regex
tolerates every historical shape. (3) the standing verdicts:
mobile-nav 17/17 + translate PASS — the THIRTEENTH consecutive
sprint, NO TailwindCSS v4 bug (re-proven POST-change); the vitest +
playwright suites present + CI-wired (no gap, the fifth confirmation);
the CI pipeline GREEN on all three P75-era pushes (actions-page
read); the .env.example sweep holds (re-executed live); npm audit 0 +
pip-audit 0; the schema drift zero (99 policies); backend 1279P/0S
UNCHANGED x2 + web 795/795 UNCHANGED x2 — the inertness proofs;
e2e:full 53/53 from the remediated canonical reset.)

Current Status (2026-12-01 — P75 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P74 and the README status table for the
live numbers. P75 was the SCRATCH-SUBSTRATE COMPLETENESS pass, run on a
FULL-RECYCLE fresh host (the sandbox wiped to download/ + upload/ only:
the repo re-cloned at b2b62f96, the PG binaries survived but the data
dir was partially wiped — the documented partial-survival class,
re-initdb'd via docs/setup_pg_z.sh; the ledgersg role + both databases
re-created + database_schema.sql re-loaded, Redis re-installed rootless,
the venv + node_modules + playwright chromium re-created, the substrate
bootstrapped + reset to canonical) and every P74 baseline number
reproduced exactly BEFORE any change — ZERO matrix drift; the findings
were all on the substrate-tooling surface. The findings + remediation:
(1) P75-M1 — the rls_smoke's scratch universe was INVISIBLE to the GC
(it minted rls_smoke_<hex>@example.com while the GC collects only
@ledgersg.example.sg; verified live: an "RLS Smoke Org" survived every
make substrate-reset forever while the RESET OK line printed "probe
set 0 users / 0 orgs" — false in fact). Fixed on both faces: the
rls_smoke now mints under the probe convention domain + the GC gained
a second criterion for the accumulated pre-P75 universes (the
rls_smoke_ prefix + @example.com domain pair — never the bare domain,
which a real user may legitimately hold). The fix also surfaced and
closed a GC delete-order bug: the first collection attempt hit
ProtectedError (BankAccount's PROTECT gl_account FK), the second
RestrictedError (Payment's RESTRICT bank_account FK) — the docstring
always promised "payments before contacts, bank accounts before
accounts" but the code never did it; the order is now explicit
(payments -> bank accounts -> org cascade). GREEN: the standing
universe collected (165 rows incl. cascades, post-state 0/0); the
fresh post-fix mint collected cleanly too. (2) P75-M2 — the p47/p48
probes' bank-account dependency (bankAccounts.results[0].id, no
existence check) was satisfied only by un-reset e2e mints; the
canonical book carried NO bank account (executed RED: both probes
exit 1 on a bank-account-free canonical substrate). The fix: the
bootstrap's NEW step 3b mints (create-or-reuse) the canonical "Demo
Operating" account on the 1100 GL + the compactor collects every
non-canonical bank account in the demo org + the reset gate asserts
exactly ONE canonical account. GREEN: p47/p48 PASS on the canonical
state; e2e:full 53/53 from the remediated reset with the post-run
reset returning exactly the canonical world (RESET OK — canonical 12
documents · 0 payments · 0 bank transactions · 1 bank account(s) ·
probe set 0 users / 0 orgs · aged 1417.00). (3) P75-M3 — the reset
gate's probe-set query gained the same union as the GC (the "probe set
0/0" claim true in fact). The proofs: backend 1279P/0S UNCHANGED x2 +
vitest 795/795 (97 files) UNCHANGED x2 (the inertness proofs — the
sprint touches no production file), tsc/eslint 0, the coverage ratchet
exit 0, build:server green + the prod-CSP smoke 5/5, the CI shape
15P/38S, rls_smoke 13/13 (on the new mint domain), the
p46/p47/p48/p53/p55 probes PASS, lint-mech 0 + lint-scripts 0, mypy
823/823, the mobile-nav verdict holds for the TWELFTH consecutive
sprint — NO TailwindCSS v4 bug (re-proven POST-change), the CI
pipeline GREEN on all three P74 pushes (read live from GitHub's
actions page — the P74 closure read completed), npm audit 0 +
pip-audit 0, the .env.example sweep holds.)

Current Status (2026-12-01 — P74 remediated; see the sprint-patterns sections
at the bottom of this file for P0-P73 and the README status table for the
live numbers. P74 was the E2E RUN-STABILITY pass, run on a FULL-RECYCLE
fresh host (the sandbox wiped to download/ + upload/ only: the repo
re-cloned at 20304685, rootless PG 17 re-installed via docs/setup_pg_z.sh,
both databases re-created with database_schema.sql re-loaded, Redis
re-installed rootless, the venv + node_modules + playwright chromium
re-created, the substrate bootstrapped + reset to canonical — RESET OK
12/0/1417.00 — and every P73 baseline number reproduced exactly BEFORE any
change, ONE drift: the sprint's own finding). The remediation: the banking
statement-import e2e spec's strict-mode locator was substrate-state-
UNSTABLE — its bare role locator resolves to TWO "Import Statement"
buttons whenever the transactions list is empty (the section-header CTA +
the empty-state card's own button, the intentional twin-button UI three
unit-test suites document); executed live as e2e:full 52/53 on the
freshly-reset canonical substrate (the strict-mode violation + its DOM
snapshot; every prior live run sat on an already-populated list — the
P51 run-stability class). The fix: the click scoped to the header CTA
(the "Bank Transactions" heading region — one button on EVERY substrate
state; never .first()), GREEN on the SAME substrate + the full e2e:full
53/53. The second finding (surfaced by the sprint's own screenshot
capture): the substrate compactor never collected BANK TRANSACTIONS —
imported statements survived every make substrate-reset while the gate
printed RESET OK (verified live: 2 rows through a RESET OK; the P58
journal-blindness class, now on the cash side). Fixed RED-first: the
reset gate's verification asserts bank transactions = 0 + the RESET OK
line names the count (RESET OK 12/0/0-bank-transactions/1417.00); the
compactor collects + deletes the org's imported statements; the p55
probe's output regex parses both shapes. The proofs: the p53/p55/p46
probes PASS, lint-scripts 0, the backend suite 1279P/0S UNCHANGED x2
(the inertness proof — the sprint touches no backend file), vitest
795/795 + tsc/eslint 0 unchanged, the mobile-nav verdict holds for the
ELEVENTH consecutive sprint — NO TailwindCSS v4 bug, the CI pipeline
GREEN on all four post-P72 pushes, the schema drift re-check zero, the
.env.example sweep holds, npm audit 0 + pip-audit 0.)

Current Status (2026-12-01 — P73 remediated; see the sprint-patterns sections
at the bottom of this file for P0–P72 and the README status table for the
live numbers. P73 was the WEB DEAD-SURFACE pass, run on a FULL-RECYCLE
fresh host (the sandbox was wiped to download/ + upload/ only: the repo
re-cloned, rootless PG 17 re-installed via docs/setup_pg_z.sh, both
databases re-created with database_schema.sql re-loaded, Redis re-installed
rootless, the venv + node_modules + playwright chromium re-created, the
substrate bootstrapped + reset to canonical — RESET OK 12/0/1417.00 — and
every P72 baseline number reproduced exactly BEFORE any change, ZERO matrix
drift). The remediation: the FIVE create-next-app scaffold SVGs in
apps/web/public/ (file.svg, globe.svg, next.svg, vercel.svg, window.svg —
zero references anywhere in the tracked tree: no src import, no JSX, no CSS
url(), no e2e reference, no config entry, no docs mention; the app's real
icon ships at src/app/favicon.ico, the App Router convention) deleted
RED-first + the NEW no-dead-public-assets standing gate
apps/web/src/__tests__/no-dead-public-assets.test.ts (the static-asset
seam no prior gate walked — the P68/P69 gates walk src/, the P72 gate
walks the backend manifest; RED the 5-file register -> GREEN 4/4; the
public/ folder leaves the tree entirely — the build + the prod-CSP smoke
5/5 + e2e:full 53/53 all green without it) + the web manifest's own
no-dead-dependencies standing gate
apps/web/src/__tests__/no-dead-dependencies.test.ts (the P69 hand-walk
institutionalized: 39/39 alive this session, the convention map + the
synthetic-manifest self-tests + a live injection drill — a fake dep
flagged RED, then reverted byte-identical) + the DEPLOYMENT §9 truth pass
(the frontend-gates line had sat four sprints stale at 779/92 — brought
to the measured 795/97 after the gates). The suite: backend 1279P/0S
UNCHANGED x2 (the sprint touches no backend file — the inertness proof);
vitest 786/786 (95 files) -> 795/795 (97 files) (+9 the two gates, two
consecutive runs + the coverage ratchet exit 0); the mypy ratchet 823/823
unchanged; the mobile-nav verdict holds for the TENTH consecutive sprint
— NO TailwindCSS v4 bug (the 17/17 standalone audit incl. the v4 space-y
trap check + the translate probe PASS + the e2e mobile-nav specs + the CI
shape 15P/38S); the CI pipeline GREEN and STABLE on all three post-P72
pushes (read live from the public GitHub API — the P72 closure holding);
the schema drift re-check zero (99 policies); the .env.example sweep
holds; npm audit 0 + --omit=dev 0 + pip-audit 0.)

Current Status (2026-12-01 — P72 remediated; see the sprint-patterns sections
at the bottom of this file for P0–P71 and the README status table for the
live numbers. P72 was the CI-HEALTH + DEAD-MANIFEST pass, run on a
FULL-SURVIVAL recycle (the repo git-pulled; PG 17 with both databases,
Redis, the venv, node_modules + playwright chromium all survived; the
substrate reset to canonical and every P71 baseline number reproduced
exactly BEFORE any change — ZERO matrix drift). The remediation: the CI
pipeline's own RED status closed — the FIRST sprint to walk the
pipeline's live state (the last three pushes ALL carried failed
LedgerSG Enterprise CI runs, read live from the public GitHub API): the
e2e job's Playwright-chromium install step exits 1 on the drifting
ubuntu-latest image (the runner now pinned to ubuntu-24.04 + one
bounded install retry; the same pinned @playwright/test 1.58.2 + its
chromium build download and run green in the dev sandbox — e2e 53/53),
and the security-scan job's safety check can NEVER pass again (safety
3.8.1 itself requires filelock<4.0 while its own DB flags every
filelock >=3.20.4 — the self-defeating catch-22, proven live on the
exact CI-shaped tree: exit 64, 14 findings in 2 packages — the gating
auditor is now pip-audit, the PyPA auditor over the authoritative PyPI
advisory DB, 0 findings verified live; the P71 report's
suggested-next institutionalized as the CI step). Plus THREE
never-referenced production pins deleted RED-first + the NEW
no-dead-dependencies standing gate
tests/security/test_no_dead_dependencies_p72.py (the manifest surface:
no production pin may be zero-referenced — the register deleted with
it: pydantic==2.12.5 [zero references repo-wide; the pin carried the
live safety-DB advisory SFTY-20261029-23230], structlog==25.5.0 [the
never-wired "Structured logging" pretense], argon2-cffi==25.1.0 [the
hasher never selected — the security-shaped capability protecting
nothing]) + the dev-chain close (pre-commit retired — no
.pre-commit-config.yaml exists anywhere; its only living function was
transitively supplying PyYAML to the p63 wiring probe — now the
explicit pyyaml==6.0.4 dev pin; the filelock chain's 13 safety-DB
advisories leave the manifest tree). A finding raised AND RETRACTED
within the session: the CI trigger LOOKED byte-corrupted ('branches:
ain]' in every tool read — grep, cat -A, even a Python repr) until the
hex dump proved the on-disk bytes are literally 'branches: [main]' —
the two-character eat lives in the agent-tooling DISPLAY layer; the
P10 comment's "display artifact, not file corruption" conclusion
CONFIRMED with hex-level evidence; the trigger untouched. The suite
1270P/0S -> 1279P/0S (+9 the gate, the deletions remove zero tests,
two consecutive runs on the venv re-created from the cleaned
manifest); the mypy ratchet 823/823; the mobile-nav verdict holds for
the NINTH consecutive sprint — NO TailwindCSS v4 bug; the schema drift
re-check zero; the .env.example sweep holds; the outdated-package
register formally swept [18 pip + 14 npm top-level entries — deliberate
conservatism, each its own decision].)

Current Status (2026-12-01 — P71 remediated; see the sprint-patterns sections
at the bottom of this file for P0–P70 and the README status table for the
live numbers. P71 was the DEPENDENCY-HEALTH + DEAD-MIGRATION-SURFACE pass,
run on a FULL-RECYCLE fresh host — the sandbox was wiped to download/ +
upload/ only: the repo re-cloned, rootless PG 17 re-installed via
docs/setup_pg_z.sh, both databases re-created with database_schema.sql
re-loaded, Redis re-installed rootless, the venv + node_modules +
playwright chromium re-created, the substrate bootstrapped + reset to
canonical (RESET OK 12/0/1417.00) — and every P70 baseline number
reproduced exactly BEFORE any change, ZERO matrix drift this sprint. The
remediation: the pytest advisory PYSEC-2026-1845 [CVE-2026-57845,
CVSS 6.8 — the /tmp/pytest-of-{user} local-access pattern; a dev-group
pin, never shipped in production] closed in-range [pyproject.toml
pytest==9.0.2 → 9.0.3, the patched release in the same 9.0.x line —
the pip-audit walk's FIRST finding, its audit lane opened this sprint
as the Python-side analog of the P70 npm-audit walk; RED 2 findings →
GREEN 0; the inertness proof the suite ×2], and the dead MIGRATION
surface deleted (the P70 report's own suggested-next class):
common/migrations/ — the tree's last migrations directory (its
0001_create_schemas.py never executed by any documented flow, its SQL
carrying GRANT USAGE TO PUBLIC — a posture-inconsistent artifact; the
0009_fiscal_period_label.sql orphan duplicating columns already in the
shipped schema) + the pre_migrate signal handler + wiring in
common/apps.py (the scaffold-era schema-creation pretense — the event
never fires) + the NEW no-dead-migrations standing gate
tests/security/test_no_dead_migrations_p71.py (RED the register →
GREEN 13/13). The URL/route-table seam walked + closed EMPTY with
evidence (scripts/p71-probe-url-table.py: 85/85 routes; the names are
the deliberate documentation convention, zero reverse() consumers by
design). The suite 1257P/0S → 1270P/0S (+13 the gate, two consecutive
runs); the mypy ratchet re-pinned DOWNWARD 825 → 823; the mobile-nav
verdict holds for the EIGHTH consecutive sprint — NO TailwindCSS v4
bug; npm audit 0 + pip-audit 0; the schema drift re-check zero.)

Current Status (2026-12-01 — P70 remediated; see the sprint-patterns sections
at the bottom of this file for P0–P69 and the README status table for the
live numbers. P70 was the GATE-HEALTH pass — the standing matrix's own
drift closed, run on a FULL-SURVIVAL recycle (the repo, PG, Redis, the
venv, node_modules AND the daemonised dev stack [:3000 + both backends]
all survived; the substrate reset to canonical and every P69 baseline
number reproduced exactly BEFORE any change — with two matrix drifts
themselves the sprint's findings: the shipped P69 gate file carried an
E501 line over the tests-tree floor, and a new cross-spawn critical
advisory had landed on the dev-only eslint chain). The remediation: the
E501 line wrapped (the ruff gate repaired RED 1 → GREEN 0, not
suppressed; the P69 gate re-run 9/9 unchanged), the cross-spawn
advisory closed IN-RANGE (npm audit fix: 7.0.6 → 7.1.2, the patched
release inside eslint's semver spec — no override forcing, no
engine-floor conflict; prod exposure verified 0 via npm audit
--omit=dev; the bump proven inert: eslint 0 · tsc 0 · vitest 786/786 ·
build + prod-CSP 5/5 · e2e 53/53), and the dead SETTINGS tier closed
(the P69 report's own suggested-next seam): four zero-reader keys
deleted (the scaffold-era MONEY_PRECISION/DISPLAY_PRECISION/
DEFAULT_CURRENCY trio + the no-op MIGRATE flag whose real mechanism was
always the pytest.ini --no-migrations addopt; the misleading
pytest.ini narrative corrected with it) + the NEW settings-tier
standing gate tests/security/test_no_dead_contract_classes_p70_settings.py
(the reference walk over config/settings with the framework-contract
skip set — RED the 4-key register → GREEN 0; the walk caught the 3
scaffold-era keys the session's first hand-probe had missed in its
truncated output — the gate's walk is the authoritative register, the
P69 lesson again). The suite 1247P/0S → 1257P/0S (+10 the gate, two
consecutive runs); the mypy ratchet 825/825; the mobile-nav verdict
holds for the SEVENTH consecutive sprint — NO TailwindCSS v4 bug
(17/17 + the translate probe + e2e 53/53 + the CI shape 15P/38S); the
e2e fixture surface closed EMPTY with evidence; the schema-vs-live
drift re-check zero drift; npm audit 0.)

Current Status (2026-12-01 — P69 remediated; see the sprint-patterns sections
at the bottom of this file for P0–P68 and the README status table for the
live numbers. P69 closed the DEAD CONTRACT LAYER — the seams the P68 gate
never walked, run on a FULL-SURVIVAL recycle (the repo, PG, Redis, the
venv, node_modules AND the daemonised dev stack [:3000 + both backends]
all survived; the substrate reset to canonical and every P68 baseline
number reproduced exactly BEFORE any change). M1 (the headline, every
deletion PROVEN DEAD by the session's own live reference sweeps): 27
zero-reference defs on the contract seams — 12 never-routed DRF
serializer classes (GSTCalculationResponseSerializer,
DocumentGSTSummarySerializer, F5BoxDataSerializer, DocumentSummarySerializer,
JournalEntryUpdateSerializer, the two same-named TrialBalanceSerializers
[journal + coa] + the TrialBalanceEntrySerializer cascade,
AccountBalanceSerializer, EntryTypeSerializer, AccountHierarchySerializer,
AccountTypeSerializer, TokenResponseSerializer), 4 never-applied
permission classes (CanManageUsers, CanManageCoA, CanExportData, ReadOnly
— security-shaped capability protecting nothing), 4 never-raised
exception classes (UnbalancedEntryError, PeriodClosedError,
GSTCalculationError, InsufficientFunds), 6 dead model members (the
abstract SequenceModel no concrete model inherits, AppUser.get_organisations,
Role.get_system_roles — its OWNER/MANAGER/VIEWER dict duplicated inline
by the live _assign_owner_role, FiscalPeriod.is_locked,
UserOrganisation.is_pending, Organisation.gst_filing_periods_per_year,
the InvoiceDocument.generate_sequence cascade), the flat-service
AccountService.get_account_by_code (in apps/coa/services.py — the
single-file service module the P68 gate's directory-only glob never
walked: the seam hole), and the never-read get_current_user_id
contextvar getter + its dead store. Two NEW standing gates pin the
class, both RED-first: tests/security/test_no_dead_contract_classes_p69.py
(the whole-tree reference walk over the serializer/permission/exception/
model/flat-service/middleware seams — RED the 27-name register → GREEN
0; the convention skips grow by the DRF get_*/validate_* naming
dispatch, the Django manager convention and the DRF permission pair,
each verified live) and src/__tests__/dead-exports.test.ts (the web
SYMBOL tier under the P68 file tier — no fully-dead exported symbol;
RED 24 findings → GREEN 0; the Next.js convention exports — metadata
et al — the explicit skip set). M2 (the web mirror): 28 fully-dead
exported symbols deleted (the runtime helpers formatNumber/truncateText/
sleep/formatBankAccountName/formatTransactionAmount/Date/formatPaymentAmount/
getPaymentMethodDisplay, the never-called factories, the dead type
aliases, SkeletonStat/SkeletonList, the format.ts pair + the barrel
re-export + the PaymentMethod/bankTransactionInputSchema cascades);
the 64 export-only symbols (the shadcn vendored surface + the hooks'
file-local interfaces) are the kept convention. The suite 1238P/0S →
1247P/0S (+9 the backend gate — the deletions remove zero tests); vitest
783 → 786 (+3 the web gate, two consecutive runs); the mypy ratchet
re-pinned DOWNWARD 849 → 825. M2: the standing audits re-walked — the
mobile-nav verdict holds for the SIXTH consecutive sprint (NO TailwindCSS
v4 bug: 17/17 + the translate probe PASS + e2e 53/53 + the CI-shape
15P/38S), the vitest/playwright suites validated present and CI-wired
(no gap), the schema-vs-live drift re-check re-run (99 RLS policies +
the full pg_dump surface, identical), npm audit 0, the p46 marker-reuse
probe re-PASS. M3: the corpus truth pass (the README badge 2086 = 1247
+ 786 + 53 recomputed honestly, DEPLOYMENT §7/§16, the API guide P69
addendum [no API-surface change — the deleted serializers were never
routed; the guide's surfaces re-validated live], the .env.example P69
zero-drift entry, the screenshots 504–511). The remediation is
DELETION-ONLY — no behavior change, no API-surface change, no schema
change (the §19 v1.2.4 surface is untouched). The prior sprint's story
follows. P68 closed the DEAD SEAM — the P0 audit's L-06 register
("Delete; one money type only"), 47 sprints standing, on BOTH stacks, run on
a FULL-SURVIVAL recycle (the repo, PG, Redis, the venv, node_modules and
the :3000 web server survived; only the two daemonised backends were
re-daemonised; the substrate reset to canonical and every P67 baseline
number reproduced exactly BEFORE any change). M1 (the headline, every
deletion PROVEN DEAD by the session's own live reference sweeps): 8
zero-reference service-layer methods
(GSTCalculationService.calculate_tax_inclusive_gst +
validate_gst_precision, GSTReturnService.get_f5_json — the P0 L-06 item
itself, de-phantomed in P0 and kept dead ever since,
TaxCodeService.validate_tax_code_for_invoice + get_current_gst_rate, the
three private TransmissionService _get_*_service helpers), the test-only
Money class in common/decimal_utils.py (+ its 7 tests), the never-imported
py-moneyed==3.0 backend dependency (pyproject.toml), the never-imported
next-themes web dependency (apps/web), and the never-rendered
match-suggestions.tsx banking component (+ its test — its only importer
was its own test file; no backend payment-match endpoint exists). Two NEW
standing gates pin the class, both RED-first:
tests/security/test_no_dead_service_methods_p68.py (a whole-tree reference
walk: no service-layer def may be zero-referenced — RED 8 findings →
GREEN 0) and apps/web/src/__tests__/orphan-graph.test.ts (an import-graph
reachability walk from the Next.js entry surface, dynamic imports
resolved — RED 1 finding → GREEN 0). The suite 1236P/0S → 1238P/0S
(−7 the Money tests +9 the backend gate), two consecutive runs; vitest
786 → 783 (−6 the component's tests +3 the web gate); the mypy ratchet
re-pinned DOWNWARD 859 → 849 (the shrink-only ratchet's documented
convention); the coverage src/app/** floor re-measured at the shrunk
surface (77→76 lines, 76→75 statements — the dead component's
test-exercised lines left the tier's denominator, floor(measured)). M2:
the standing audits re-walked — the mobile-nav verdict holds for the
FIFTH consecutive sprint (NO TailwindCSS v4 bug: 17/17 + the translate
probe PASS + e2e:full 53/53 + the CI-shape 15P/38S), the vitest/playwright
suites validated present and CI-wired (no gap), the schema-vs-live drift
check NEW this session (a scratch DB loaded from the shipped
database_schema.sql: all 99 RLS policies byte-identical + the full
pg_dump schema-only surfaces identical — the SQL-First contract holds),
the tautology + web-vacuous sweeps 0 findings, npm audit 0, the p46
marker-reuse probe re-PASS. M3: the corpus truth pass (the README badge
2074 = 1238 + 783 + 53 recomputed honestly + the Test Suite Breakdown
brought to the live numbers, DEPLOYMENT §7/§16, the API guide P68
addendum [no API-surface change — none of the deleted methods was ever
routed], the .env.example P68 zero-drift entry, the screenshots 496–503).
The remediation is DELETION-ONLY — no behavior change of any kind, no
schema change; the §19 v1.2.4 surface is untouched. The prior sprint's
story follows. P67 closed the LAST dead skip and moved the suite to ZERO
SKIPS — run on a FULL-SURVIVAL recycle (the lightest class ever: the
repo, PG, Redis, the venv, node_modules AND the entire daemonised stack
[:8000, :8001, :3000] all survived; the substrate was reset to canonical
and every P66 baseline number reproduced exactly BEFORE any change). M1
(the headline, proven live): the suite's only remaining skip — the
registered H-08 send_invoicenow deferral — was a VACUOUS test (a
docstring plus a sole unconditional pytest.skip, ZERO assertions) over
functionality shipped in P5/C-2 the same day the deferral was registered
(the real PeppolTransmissionLog row + the Celery task + the real log id).
The test body is now written to its documented contract (queue the real
task · return the real transmission log id · the log row at PENDING) and
the standing gate tests/security/test_no_vacuous_skips_p67.py (an AST
walk: no test function may be a docstring + a sole unconditional
pytest.skip call; the sanctioned shapes proven tolerated by the gate's
own self-tests) pins the class — RED 1-finding → GREEN 6/6; the suite
1229P/1S → 1236P/0S, two consecutive runs. M2: the audit-log read-side
review concluded with live evidence (a self-set tenant context as
ledgersg_app exposes any org's rows — the caller-settable-GUC ground
truth every tenant table carries; registered as the reviewed
architectural limit). M3: the corpus truth pass (DEPLOYMENT §7/§16, the
API guide P67 addendum, the .env.example P67 entry, the screenshots
488–495). No production code, no schema change — the remediation is
test-layer only. The prior sprint's story follows. P66 closed the dead
rate-limit security matrix — run on a
SHALLOW recycle: the repo, PG [binaries + data + socket], Redis, the
venv, node_modules AND the :3000 web server all survived; only the two
daemonised backends died and were re-daemonised, and every P65 baseline
number reproduced exactly BEFORE any change. M1 (the headline, every
defect PROVEN LIVE): the suite's "5 skipped" hid 4 dead tests — the
register 5/hour and login 10/min rate-limit tests (hard-skipped
"Requires Redis" while Redis is the testing cache backend itself AND
the CI redis:7 service; both PASS once actually run); the DRF
banking-throttle test (never-runnable as written: a nonexistent URL, a
pre-constraint-era BankAccount payload, and the never-could-pass root
cause — DRF binds BOTH throttle_classes [views.py:111] and THROTTLE_RATES
[throttling.py] as IMPORT-TIME class attributes, so
override_settings[REST_FRAMEWORK] can never rebind them; the fix
monkeypatches BOTH + flushes the counters [the rate-limit keys persist in
the shared Redis db1 with TTL = the window — measured 3586s for the
register 5/hour key]); and a STALE skip on the trial-balance contract
test (its documented coa.account_balance view dependency was retired in
P0/A-3; passes unchanged). The standing gate tests/security/
test_no_dead_skips_p66.py (an AST walk: no unconditional
@pytest.mark.skip may land again; skipif + runtime pytest.skip are the
sanctioned shapes) — RED 4-finding → GREEN 6/6, CI-wired the day it is
born; the suite moves 1219P/5S → 1229P/1S, two consecutive runs. M2:
the registered auth-provider-session flake closed (the waitFor calls
moved to the file's own {timeout: 3000} convention). M3: the corpus
truth pass (DEPLOYMENT §7/§9/§16, the API guide P66 addendum, the
.env.example P66 zero-drift entry, the screenshots 480–487 re-captured
on the reset canonical substrate). No production code, no schema change
— the remediation is test-layer only; the §19 v1.2.4 surface is
untouched. The prior sprint's story follows. P65 closed the audit-log
write surface FULLY (the schema v1.2.4 §19 SECURITY DEFINER writer — run
on a SHALLOW recycle: the repo, PG [binaries + data + socket], Redis,
the venv and node_modules all survived; the stack re-daemonised and
every P64 baseline number reproduced exactly BEFORE any change). M1: two app-role-reachable shapes
remained open under the §18 scoping, both PROVEN LIVE — the NULL-org
noise forgery (a direct INSERT with arbitrary action/entity/payload
landed as row id 716) and the context-setting bypass (set_config +
a matching INSERT satisfied the §18 policy's own scoped branch — the
ground truth the policy compares against is caller-controllable); the
fix: audit.append_event (SECURITY DEFINER, the log_change search_path
discipline) is the ONLY INSERT path, the org DERIVED from a live
whitelisted subject row (the entity itself; or the bank_account/payment
anchor for the import-batch and post-delete shapes; or the acting user's
default membership for the LOGIN/LOGOUT auth shape) — never a
caller-supplied parameter, never the tenant context; the INSERT policy
is DROPPED (direct INSERT denied for every non-superuser shape); the
emission layer migrates to AuditEventLog.emit (the 11 ORM sites drop
their org_id argument; _emit_auth_audit sheds the P64 SET LOCAL
machinery); the standing gate tests/security/
test_audit_log_secdef_writers_p65.py (RED 9/11 → GREEN 11/11,
CI-wired the day it is born) + the P64 gate's inverted scenarios
strengthened in place. M2: the vitest per-glob coverage tiers raised at
the engine-measured floor (lib/hooks/app — the registered
json-aggregation follow-up). M3: the corpus truth pass (DEPLOYMENT §4/
§7/§12.3/§13/§16, the API guide addendum, the .env.example P65 entry).
The prior sprint's story follows (P64 closed the audit-log INSERT
forgery surface — run on the
SIXTH recycle (the DEEPEST class since P49: the repo, the venv,
node_modules, Redis AND the PG binaries + data dir were all taken; the
§1–§11 fresh-host path ran end-to-end from nothing and every P63
baseline number reproduced exactly BEFORE any change). M1: the
audit.event_log INSERT policy was WITH CHECK (TRUE) — the runtime role
ledgersg_app could fabricate audit rows for ANY org, PROVEN LIVE this
session (a forged foreign-org row landed as id 322); the second face:
the ORM's INSERT ... RETURNING read is governed by the SELECT policy,
so the pre-org LOGIN/LOGOUT row never landed in production under the
app role (silently swallowed; the suite ran as the superuser and never
saw it); the fix: schema v1.2.3 §18 (the scoped INSERT + SELECT
policies preserving the two legitimate shapes) + the _emit_auth_audit
tenant-context fix + the standing pytest gate
tests/security/test_audit_log_insert_policy_p64.py (RED 4/7 → GREEN
7/7 — CI-wired the day it is born) + the live proofs (the forged insert
now REJECTED as ledgersg_app; a live login on :8001 lands its LOGIN row
with the org; rls_smoke 13/13 re-run). M2: the vitest whole-suite
coverage ratchet bumped at the session-measured floor (73/62/70/73 →
74/63/71/74) + DEPLOYMENT restructured (the 437-line revision preamble
moved to the §16 appendix — the step-by-step guide now leads). The
prior sprint's story follows (P63 closed the gates that never ran in CI
+ the installer's partial-survival hole — run on the FIFTH recycle (a SHALLOWER
class: only the repo was taken; the PG data dir + root + the deb cache
SURVIVED — the §3 data-dir repair [pg_notify] + the fixed script's
re-extraction restored the stack without any initdb; every P62 baseline
number reproduced exactly BEFORE any change). M1: the P62 probe
[the test-DB contract pin] was referenced by ci.yml's version comment
and DEPLOYMENT §7 but executed by NO CI job — the exact P59 class (a
gate that exists, is documented as standing, and gates nothing on any
push; verified by YAML walk: 8 backend-tests steps, none run it); the
fix: the backend-tests job RUNS it after the install step (no database
needed — S1 stages its own .env) + the new wiring probe
scripts/p63-probe-gate-wiring.py (RED 1/4 → GREEN 4/4) + the probe's
dead double-set cleaned. M2: docs/setup_pg_z.sh's extraction guard
checked only the initdb BINARY — a partially-survived pg/root (initdb
present, share gone) skipped the idempotent re-extraction and died at
pg_ctl start ("FATAL: could not open directory .../timezonesets" —
proven live this session, 16:06:52); the fix: the guard requires BOTH
sides (the initdb binary AND the timezonesets share sentinel), GREEN by
staged simulation (sentinel aside → the script re-extracts → ready →
stop/start cycle green); DEPLOYMENT §3 gains the partial-root recovery
note. P62 closed the bare-pytest dev-DB destruction — proven by
execution TWICE on the fourth-recycle fresh host (the deepest: the repo,
venv, node_modules, Redis AND the PG data dir + binaries + deb cache
all gone; every P61 baseline number reproduced exactly BEFORE any
change): a bare `pytest` (no flags) on any host with
apps/backend/.env present — three seams: decouple's AutoConfig walk
leaked the dev .env's DB_NAME=ledgersg_dev into the testing settings'
TEST.NAME; pytest-django's default create_test_db dropped + recreated
the DEV database empty; without --no-migrations it migrated a 2-table
shell (django_migrations + django_content_type into core) — 7F/189P/
1022E, every auth endpoint 500ing. The fix: config/settings/testing.py
reads DB_NAME from the ENVIRONMENT only (the CI env-var contract
honored identically) + pytest.ini addopts carry --reuse-db
--no-migrations (bare pytest == make test); the probe
scripts/p62-probe-test-db-contract.py RED → 5/5 GREEN; a bare targeted
run now leaves the dev DB untouched (38 tables + the substrate before =
after) and the suite runs against test_ledgersg_dev — the documented
contract, now true locally and in CI. The local suite had silently run
against ledgersg_dev through the same leak for 60+ sessions (green only
because the dev DB carries the same schema). P59 closed the mobile-nav CI blind spot — the no-backend
route-mocked e2e spec (15 no-backend tests now gate every push; the live
e2e:full 53/53; the standalone audit 17/17 + translate PASS) + the vitest
compiled-CSS companion (the real Tailwind 4.2.1 compile() engine asserting
transition-property: transform,translate,visibility) + make lint-scripts
(scripts/ joins the lint gates) + the E501 production batch 37→0 + the
S110 polish 4→0 + the mypy shrink 860→859 (honestly re-pinned). P60
caught P59's own shipped tsc regression (the unused @ts-expect-error —
TS2578, deleted), wrote the missing P59 report, closed the tests-tree
E501 register (76→0 — ruff E501 is 0 across the WHOLE tree), and
completed the docs truth pass. P61 closed the ratchet's no-mypy false
green (an interpreter with NO mypy printed "RATCHET OK — 0/859" — the
rc=1-with-zero-findings shape is now a hard FAIL, the probe's S4) +
the scripts E501 register to 0 + lint-scripts gating E501/S110 + the
N818 decision (keep the name, documented noqa — ruff production 0).
P62 closed the bare-pytest dev-DB destruction (the .env DB_NAME leak
into the testing settings + the guard that lived only in the Makefile:
testing.py reads DB_NAME from the ENVIRONMENT only; pytest.ini addopts
carry --reuse-db --no-migrations; the probe
scripts/p62-probe-test-db-contract.py 5/5; DEPLOYMENT §6's venv
prerequisite documented).
The live gate baseline: pytest 1199P/5S (against test_ledgersg_dev —
the documented contract, true locally and in CI post-P62) ·
vitest 786/786 · tsc 0 · eslint 0 · lint-mech 0 · lint-scripts 0 ·
lint-mypy 859/859 · ruff production 0 (the N818 decision) · e2e
no-backend 15P/38S · e2e:full 53/53 · rls_smoke 13/13 — and the
P63 layer now runs in CI: the backend-tests job executes the p62
probe (5/5, the test-DB contract) + the p63 wiring probe (4/4,
pinned by scripts/p63-probe-gate-wiring.py — the gates that must
RUN, not just exist). The detailed
sections between this header and the P0-patterns appendix are HISTORICAL
— written 2026-03-08; treat their counts as superseded.)

Current truth (all gates executed and green, session 136 / P58 —
the FULLY-RECYCLED fresh-host path walked end-to-end from NOTHING
[the SECOND complete loss since P49: the clone, the venv,
node_modules, Redis, the PG binaries AND the PG data directory
were all gone — PG 17 install, roles/databases, the schema load
(30 domain tables + 47 NUMERIC(19,4)), Redis 8.0.2 rootless, the
venv (django 6.0.10), npm ci, chromium-1208, the daemonised
:8000/:8001-as-ledgersg_app/:3000 stack, the §9 bootstrap, the
substrate reset to the canonical 12/0/1417.00]. THE P58 LESSON:
the gate itself must be gated — a ratchet that cannot run on the
runner (the hardcoded .venv/bin/mypy path crashed the CI step it
was born for) and cannot fail on a crash (a crashed mypy counted
as "0 errors" — RATCHET OK, a false green forever) is not a gate;
and the reset gate must assert what the compactor PROMISES (the
journal-entry assertions caught the orphaned REVERSAL entries the
old gate was structurally blind to). THREE criticals closed:
C1 the ratchet's sys.executable -m mypy (runs from ANY
interpreter); C2 the returncode check (rc=2 -> hard FAIL with the
stderr surfaced) + the clean baseline-read guard; C3 the
compactor's reversal-partner contract DELIVERED (the
pointer-following closure [a collected original's reversal lives
at original.reversed_by — reversal_of_entry is never populated
anywhere] + the two-phase JE delete around
chk_reversal_consistency [the GC's proven dance: the Django
collector's SET_NULL phase runs BEFORE the delete phase of the
same batch, so a single batch with both sides of a reversal pair
violates the check] — RED: 2 orphaned REVERSAL entries survived
a clean exit 0; GREEN: 0 orphans, 12 canonical JEs). The Highs:
H1 the compactor docstring's canonical numbers corrected
(12/1635.00/1417.00); H2 the surviving documents'
amount_paid/status recomputed after the payment delete (the
PaymentService.void arithmetic); H3 the Redis sweep hardened (the
derived-from-REDIS_URL host, socket_timeout=2, closed clients,
the account_balance keys swept alongside the dashboard key). The
Mediums: M1 the reset gate's JE assertions; M2 the GC's
blast-radius guards (a shared-org probe user or a posted-outside
JE ABORTS the run before anything is deleted); M3 one shared
org-resolution convention (default-membership-first, matching
the API) + the None-guard; M5 the ruff UP slice executed
(production 148 -> 42; UP fully cleared; the mypy pin HELD at
860 — the rewrites are typing-neutral, measured not assumed).
The P58 probe 5/5 (S1 the CI shape, S2 the crashed-mypy FAIL,
S3 the corrupt-baseline FAIL, S4 the orphan-free compaction +
the journal-asserting gate, S5 the GC guard). Full matrix exact:
1199P · 783/783 + the coverage ratchet · 49/49 e2e ALONE · ruff
42/73 · lint-mech 0 · lint-mypy 860 · rls 13/13 · mobile-nav
17/17 + translate PASS · CSP 5/5 · the P46-P57 probes re-PASS ·
.env.example zero-drift) —
carries forward the P57 gate truths (session 132 —
the FULLY-RESET host path walked live: the sandbox lost the
clone, the venv, node_modules, Redis AND the PG binaries, but
the PG DATA directory survived — repaired (12 emptyable
runtime subdirectories recreated, the stale postmaster.pid
removed, the WAL replay clean: the databases, the roles AND
the demo substrate intact), Redis reinstalled rootless per
DEPLOYMENT §5, the venv + node_modules + chromium-1208
rebuilt, the stack up, the substrate reset to the canonical
12/0/1417.00. TWO findings: (1) the mypy gate — the register's
standing precondition closed with a real artifact (measured
1894 full-tree / 898 production-scope; the shrink-only
ratchet scripts/mypy_ratchet.py pinning 898 -> 860 after the
config/ slice [the urls.py/ratelimits.py/celery.py
annotations + the documented pyproject suppressions: the
un-stubbed imports, the split-settings star-import contract,
celery's untyped decorators]; make lint-mypy + the ci.yml
step; the probe 3/3 — S2 the regression-catch proven by
execution: an injected type error flips the gate, the cleanup
restores it); (2) the E2E-P57-M2 discovery — the compactor's
dashboard-cache invalidation was a cross-universe no-op (the
CACHES default db 1 vs the dev stack's runserver REDIS_URL
db 0): the p53's post-compaction mirror read a stale
drift-era entry (deterministic on the fresh-empty-Redis
host, 3 reproductions — the earlier sessions' passes were
TTL timing luck); fixed by the compactor's raw
cross-universe sweep (the :1:dashboard:{org} key in BOTH db
0 and db 1); the serial probe sequence green end-to-end.
Full matrix exact: 1199P · 783/783 + the coverage ratchet ·
49/49 e2e ALONE · ruff 148/73 · lint-mech 0 · lint-mypy 860
· rls 13/13 · mobile-nav 17/17 + translate PASS · CSP 5/5 ·
the P46-P56 probes re-PASS · the P57 probe 3/3 ·
.env.example zero-drift) —
carries forward the P56 cold-reload-silence truth (session 128 —
the cold-reload silence: the registered INFO-45-1, closed eleven
sprints after its registration. The FIRST production src/ change
since P44, exactly one file (src/lib/api-client.ts): when the
session_hint evidence exists but the in-memory access token is
gone (every cold reload — the token is NEVER persisted, the
zero-JWT-exposure mandate), fetchWithAuth PRE-REFRESHES first
instead of firing the request anonymous and eating the 401 —
MEASURED before the fix: 2 noisy 401s on /auth/me/ per StrictMode
double-mounted boot; after: 0 noisy 401s, 35 requests where 38,
one round trip saved per 401. A failed pre-refresh sets the
sessionKnownDead flag (reset by setAccessToken AND clearAuth —
module-level auth state is cross-test state) so the 401 recovery
takes the failure path without a second refresh POST (exactly one
attempt per dead-session reload); the request still fires so the
login/register surfaces never bounce a re-login. The counts moved
for the first time since P49: vitest 779 -> 783 (92 -> 93 files:
the new api-client-cold-reload-prerefresh.test.ts, 4 scenarios) +
the two mechanism-pinned specs re-pinned (3 calls -> 2); e2e
48 -> 49 (the new 'the cold reload is silent' test in
session.spec.ts). The standing gate
scripts/p56-probe-cold-reload-silence.js: S1 the silence (0 noisy
401s + the session survives), S2 the anonymous-reload guard
(post-logout: zero refresh POSTs — keeps the fix from
over-reaching into the P4/E-1 flood). Full matrix exact: 1199P ·
783/783 · 49/49 · ruff 148/73 · rls 13/13 · mobile-nav 17/17 +
translate PASS · CSP 5/5 · the P46-P55 probes re-PASS ·
.env.example zero-drift) —
carries forward the P55 substrate-reset truth (session 124 —
the substrate-reset entry point; ZERO production source files in
the diff [the changes are the repo's FIRST root Makefile, the new
reset script, the new probe, the capture/verify scripts, and the
docs]; the standing gate scripts/p55-probe-substrate-reset.js: S1
drifts the demo book deterministically (the p47 probe) then asserts
one command — `make substrate-reset` — takes the world to the
canonical contract (exactly 12 documents with the exact numbers,
CN-00001 APPROVED, 0 payments, raw 1635.00 / netted 1417.00) + the
probe set at 0; S2 asserts `make substrate-reset-full` (the
idempotent bootstrap prepended — a no-op reuse on a healthy book)
converges to the SAME contract, then the p53 probe's
compacted-substrate journeys green on the reset state, then the
final reset leaving the delivered canonical world. The composition
is a GATE: scripts/reset_substrate.py verifies the contract it
resets to (exit 1 on any mismatch) — the registered INFO-54-1,
closed one sprint after its registration; the substrate trilogy
composed: the compactor [P53] + the GC [P54] + the bootstrap
[--full] -> one gated command). A contract-shape discovery of the
first GREEN execution: the p46 marker-reuse probe's no-growth
contract is NOT the functional proof of a reset state (it requires
existing markers, which the reset just compacted away) — the p53
probe is. Full matrix exact: 1199P · 779/779 · ruff 148/73 · rls
13/13 · mobile-nav 17/17 + translate PASS · CSP 5/5 · the P46-P54
probes re-PASS · the P55 probe 2/2 · .env.example zero-drift) —
carries forward the P54 probe-org-GC truth (session 120 —
the probe-org GC; ZERO production source files in the diff [the
changes are the new GC script, the new probe, the capture/verify
scripts, and the docs]; the standing gate
scripts/p54-probe-probe-org-gc.js: S1 measures the probe set (the
GC's --report), runs the REAL scripts/gc_probe_orgs.py (the
signature-based collection — every @ledgersg.example.sg mint,
their orgs, and everything org-scoped beneath them, 15597 rows on
the first collection), then asserts 0 users / 0 orgs / 0 documents
+ the idempotence + the demo org's canonical 12 rows intact (the
login, INV-00001..00011 + CN-00001, the aged report answering);
S2 re-runs the REAL p52 probe (the biggest scratch-org minter: the
210-CN and 101-CN orgs + the p11 spec x2) on the GC'd DB — green;
run twice, the second run collecting the first run's fresh mints
2/2/346 — the mint->prove->collect cycle pinned). The measured
accumulation on the base tree: 33 probe users / 33 probe orgs /
1234 documents / 300 journal entries (67% of the DB's users) — the
registered INFO-53-1, closed one sprint after its registration.
The GC speaks two DB-guard truths the execution surfaced: the
PROTECT web (UserOrganisation.role + Role.org — the order is
memberships -> roles -> orgs -> users) and chk_reversal_consistency
(is_reversed=true must keep reversed_by — the JEs fall in two
phases, the is_reversed=true sources first); the line-immutability
trigger bypassed surgically inside the atomic block and re-armed
before commit, the P53 convention. Full matrix exact: 1199P ·
779/779 · ruff 148/73 · rls 13/13 · mobile-nav 17/17 + translate
PASS · CSP 5/5 · the P46-P53 probes re-PASS · the P54 probe 2/2 ·
.env.example zero-drift) — carries forward the P53 substrate-
compaction truth (session 116 —
the substrate-compaction contract; ZERO production source files in the diff
[the changes are the new compactor script, the new probe, the capture/verify
scripts, and the docs]; the standing gate
scripts/p53-probe-substrate-compaction.js measures the drift, runs the REAL
compactor (scripts/compact_demo_substrate.py — the signature-based,
FK-safe, idempotent reset: every e2e journey's document carries an
e2e-prefixed line description, the canonical rows carry the bootstrap's
'Demo substrate' descriptions; the ledger's line-immutability trigger
bypassed surgically inside the atomic block and re-armed before commit;
the dashboard cache invalidated post-delete), then asserts the canonical
contract — 12 documents (INV-00001..00011 + CN-00001), 1635.00 raw /
1417.00 netted outstanding with the aged report AND the dashboard
mirroring it, 0 payments, CN-00001 APPROVED 218.00 — plus the idempotence
(a second run deletes 0) — and S2 runs the REAL credit-notes + quotes
specs on the compacted substrate (the self-healing proof: both journeys
re-create their markers and pass). The drift measured on the base tree:
45 documents / 2823.10 raw / 26 payments — the drift GREW live during the
audit (the e2e baseline minting its per-run rows), the registered
INFO-46-2 closed after 7 sprints. Full matrix exact: 1199P · 779/779 ·
ruff 148/73 · rls 13/13 · mobile-nav 17/17 + translate PASS · CSP 5/5 ·
the P46-P52 probes re-PASS · the P53 probe 2/2 · .env.example zero-drift)
— carries forward the P52 full-set contract truth (session 112 —
the full-set contract; ZERO production source files in the diff
[the changes are the e2e helper's CN query, the bootstrap script's
two pick queries, the p47/p48 probes' reads, the p52 probe, and the
docs]; the standing gate scripts/p52-probe-full-set-contract.js
builds two scratch-org states — a 210-CN org whose oldest invoice's
credits sit beyond the helper's 200 bound, and a 101-CN org whose
border-credited invoice passes the script's bounded map at exactly
218.00 of fake headroom — and runs the REAL p11 spec and the REAL
bootstrap script against each: both broken on the base tree (the
cumulative-cap 400 returning THROUGH the limit; the script's exit 1),
both green on the unbounded queries [the additive full-set mode — no
`limit` param returns the COMPLETE filtered set, the same shape the
helper's own documents query has spoken since P11]. Full matrix
exact: 1199P · 779/779 · ruff 148/73 · rls 13/13 · mobile-nav 17/17 +
translate PASS · CSP 5/5 · the P46/P47/P48/P50/P51 probes re-PASS ·
the P52 probe 2/2 · .env.example zero-drift) — carries forward the
P51 e2e-helper contract truth (session 108 —
the e2e-helper contract completion; ZERO production source files in the
diff [the changes are the p11 e2e helper + the p51 probe + the docs];
the standing gate scripts/p51-probe-e2e-helper-contracts.js builds two
scratch-org states and runs the REAL p11 spec against each — both
broken on the base tree for distinct named reasons, both green on the
remediated helper: the postedInv pick subtracts each candidate
invoice's non-VOID credited total [DRAFT credit notes count against
the P14/H-4 cumulative cap's headroom — executed: a fully-credited
1090.00 invoice passed the amount_paid-only predicate and the helper's
272.50 CN creation died 400 "Cumulative credit (1362.50) exceeds the
original invoice total (1090.00)"; the P50/M2 cap-aware pick mirrored
into the helper, with the same fresh-invoice fallback — the registered
INFO-50-1 closed]; the F5 return-creation id rides the P21/BE-M6 LIST
envelope's results[0] [the pre-P51 extraction read data[0] — a key the
response never carried — and THREW TypeError on any fresh-database
run, masked since P21 only because the §9 bootstrap pre-creates the
return before the suite runs; the P50/M6 mask class closed at its last
known sibling, now loud: a 201 without a usable id fails the helper,
never silently skips the compute]. The GREEN gate: the probe 2/2 PASS
+ e2e:full 48/48 on the standing substrate. Full matrix exact: 1199P ·
779/779 · ruff 148/73 · rls 13/13 · mobile-nav 17/17 + translate PASS
· CSP 5/5 · the P46/P47/P48/P50 probes re-PASS · .env.example
zero-drift) — carries forward the P50 substrate-contract truth
(session 104 —
the substrate-contract completion; ZERO production source files in the
diff [the changes are the substrate tooling + the p50 probe + the p47
probe fix + the docs]; the standing gate scripts/p50-probe-substrate-
contract.js builds three scratch-org recovery states and runs the REAL
bootstrap against each — all 3 broken on the base tree for distinct
named reasons, all 3 green on the remediated script: the step-4b guard
counts APPROVED credit notes, never "any row" [executed: a VOID-only-CN
org re-ran to a GREEN "reused: 1 existing" echo with ZERO APPROVED CNs];
the step-4a pick is cap-aware [total_incl − Σ non-VOID CN total_incl ≥
218.00 — executed: the newest-invoice pick died on the cumulative cap
while an older invoice carried the headroom; the registered INFO-49-1
closed]; the CN's contact derives from the picked invoice's own
contact_id [the E2E-P49-M2 fix mirrored; executed: the same-contact
400]. The M4 loud-failure completion caught TWO latent defects on its
first executed run: the contact-profile PATCH's Peppol ID was NEVER
valid [019234 → 0195:519234567K — the §9 step-3 truthful profile never
landed on any fresh host] and the F5 return-creation id extraction read
the wrong envelope [the LIST envelope — the §9 step-5 compute never
ran; now results[0].id + the COMPUTED assertion]. M7: the P47 probe's
UTC `today` lagged the server's org-local date (TIME_ZONE Asia/
Singapore) in the 16:00-24:00 UTC window [executed: the probe failed by
exactly the org-local-dated converted invoice's 10.90; the probe now
computes the SGT date]. The GREEN gate: the dev DB wiped → schema →
FIXED bootstrap [every echo a proven state] → substrate asserted
[CN-00001 APPROVED 218.00 · the truthful profile landed · F5 COMPUTED]
→ e2e:full 48/48 first-run + the probe 3/3. Full matrix exact: 1199P ·
779/779 · ruff 148/73 · rls 13/13 · mobile-nav 17/17 + translate PASS ·
CSP 5/5 · the P46/P47/P48 probes re-PASS · .env.example zero-drift) —
carries forward the P49 fresh-host substrate truth (session 101; ZERO
production source files in the diff [the fixes are the substrate
tooling + the e2e helper + the docs]): the bootstrap script's documents queries spoke a filter param
the API does not read — `?document_type=` where the documents view
reads `type` (the API guide's documented contract, spoken correctly
by every web client and every other e2e spec) — so on a fresh host
the step-4b CN_COUNT guard counted ALL documents (13 ≠ 0), the
CN-creation block was skipped entirely (its "credit note OK" echo
masking the skip), and the demo substrate shipped WITHOUT its
APPROVED credit note; the p11 e2e trio then failed 45/48 and the
documented "48/48 first-run green" baseline was NOT reproducible
from a cold start while every accumulated-substrate run stayed green
(the INFO-46-2 mask, 25+ sessions); the step-4a reuse query could
also hand back a QUOTE as the CN's original (the list orders by
-issue_date). Fixed: the 4 sites speak `?type=` + the CN
creation/approve fail LOUD (the P25 convention) + the p11
ensureDemoActivity helper derives the CN's contact from its original
invoice's own contact_id (the P14/H-4 same-contact rule — executed:
400 "The credit note contact must match the original invoice's
contact."). The GREEN gate is the cold-start path re-walked end to
end: the dev DB wiped → the v1.2.2 schema reloaded → the FIXED
bootstrap → the substrate asserted through the API (?type=
SALES_CREDIT_NOTE&status=APPROVED → CN-00001 APPROVED 218.00 — the
one-liner DEPLOYMENT §11 now documents) → e2e:full 48/48 first-run
on the re-bootstrapped substrate; carries the P48 state forward —
the backend gains the P48 posting-basis gates; the frontend
unchanged — zero FE source files in the diff):
- Backend: pytest 1199 passed / 0 failed / 5 skipped
  (+12: the P48 gates — the posting-basis truth: the creation-recognition
  double-post fixed [a payment created WITH partial allocations posts its
  allocated slice's AR/AP leg exactly ONCE — the create-payload
  allocations' leg is posted at creation, and the follow-on allocate()
  call inside create_*_with_allocations no longer posts a spurious
  clearing for the same slice — execution-proven on the base tree: a
  100.00 payment with 40.00 allocated posted 2 entries, AR net −80.00
  (should be −40.00), 2510 net +20.00 (should be +60.00), silently, on
  the receive/make-payment forms' own inline-allocation path] + the
  FX-basis consistency [every posting leg in the BASE currency: the
  initial-allocated total, the allocate clearing bound, and the
  unallocate released slice all convert through the
  PaymentAllocation.base_allocated_amount formula — at exchange_rate != 1
  the pre-P48 code posted cross-currency amounts] + the unallocate
  recognition [the release path returns the creation-backed slice —
  the return bound derives from the entry identity R + S = base_amount,
  never a clearing-flow-only min; the old-model shape keeps returning 0
  — the P47 compat contract preserved];
  +16: the P47 gates — the credit-note netting in the aged AR/AP + the
  dashboard's outstanding figures [the P8 allocation-model decision
  shipped as per-document netting: each approved CN's unapplied nets
  against ITS original invoice, the original's own bucket, floored at
  0, as-at-bounded, both sides symmetric] + the deposit-based payment
  posting [an unallocated payment's remainder posts to 2510 Deposits
  Received / 1410 Deposits Paid, never the AR/AP control account; the
  allocate-later clearing + the unallocate/void reversal completion,
  backward-compatible by derivation];
  +5: the P45 gates — the documents list's related_document_id filter,
  the already-credited query the credit-note creation UI consumes —
  additive, byte-identical when the param is absent; unchanged by
  P41–P44 on the counts they carried: the FE-only sprints re-ran the
  full suite each;
  +7: the P40 gates — the credit-note web presentation truth: the
  original-invoice reference on the document detail serializer + the
  bounded query seam; +13: the P39 gates — the emailed-PDF credit-note
  gates: the workflow-layer unblocking + the email presentation truth;
  +12: the P38 gates — the credit-note InvoiceNow gates + the Celery
  web-process wiring)
- Backend lint: the closed ruff classes at **0** across the WHOLE tree
  (the P30 production closure + the P31 extension + the P32 set:
  W291/W293 whitespace, I001 import order, F401 unused imports,
  F403/F405 the settings star imports, B904 exception chaining, the
  dead-code/shadow/name/suppress classes — production 277 → 211 → 148,
  tests 379 → 158 → 73 [the honest re-measured baseline; the P31
  report's 157 under-counted by the W605 the P32 sprint closed];
  `make lint-mechanical` + the CI step gate the extended class set
  over production + tests — unchanged by P35/P36: no lint class touched)
- Frontend: vitest 779/779 (92 files, on vitest 4.1.12 — the P23
  advisory closure; unchanged by P47 [zero FE source files — the P40
  e2e journeys gained their own self-sufficient non-void credit-note
  row: a find-or-create DRAFT CN pinned through the list's search,
  robust against the 31 accumulated VOID rows that had filled page 1];
  +8: the P46 gates — the green-gate-over-a-broken-state
  truth + the credit-line pre-copy: the copyOriginalLines helper's mapping
  + fallback gates (the fallback gate holds the coverage ratchet's
  lib-tier floor — the helper's ??/|| branches covered by their own
  direct gate, never the floor lowered) + the opt-in Copy-lines button's
  form gates (populates / live total / disabled-after-copy / the
  line-less guard / the empty-start control);
  +10: the P45 gates — the follow-through truth:
  the credit-note creation UI (the payload/arithmetic/form spec + the
  hook-coverage gates: the Issue-credit-note CTA, the locked-contact
  form, the remaining-creditable display, the useCreateCreditNote
  toast/invalidation contract); +8: the P44 gates — the visible-list-is-the-
  allocator truth: the receive-payment form's URL ?document= prefill
  guard — the AllocationSection prunes allocations its own visible
  open-documents list does not carry; +14: the P43 gates — the
  route-is-not-the-type truth: the document detail's quote branch
  derives from the response's document_type, not the route variant;
  +13: the P42 gates — the send-affordance truth: the email-button
  gate + the toast noun + the Quote-To costume; +16: the P41 gates —
  the Record Payment gate + the converted-invoice link + the nouns),
  coverage green at the RAISED per-glob ratchets
  (the P29 honest-ratchet completion: lib 73/54/78/75, hooks
  55/47/51/55 [the branches floor sat 15 points below the measured
  51.16], app 75/65/73/76, components 83/76/69/84, providers
  63/63/58/62, plus the NEW src/shared tier 73/62/76/73 — the P20
  tier set had missed the shared primitives), tsc --noEmit 0 errors,
  whole-tree eslint **0 errors / 0 warnings**,
  npm audit **0 across dev+prod** (the web tree untouched by P35/P36)
- P34 headline: the credit-note Peppol truth — a TRIPLE defect, all
  reproduced (generate_credit_note_xml emitted header-only UBL while
  the mapper supplies parties/totals/lines for every document type;
  the transmission service validated the CreditNote root against the
  INVOICE XSD, which a CreditNote can never pass — every real
  credit-note transmission was doomed to FAILED; the CreditNote XSD
  carried the Invoice-2 targetNamespace copy-paste artefact) PLUS the
  mid-sprint discovery the TDD RED gate caught: the generated INVOICE
  also failed its own XSD — the single-file XSDs declared the cbc/cac
  children as LOCAL elements in each root's target namespace and never
  declared the amount attributes (currencyID/unitCode/schemeID) at
  all, so the validation layer was DECORATIVE for both paths. Both
  XSDs restructured into the true three-namespace UBL shape (NEW
  ubl-CommonBasicComponents-2.xsd + NEW
  ubl-CommonAggregateComponents-2.xsd + both root XSDs as ref-based
  sequencers); the generated invoice AND credit note now validate
  clean (is_valid=True, 0 errors — verified live on real demo
  documents). Plus the ISO-4217 currency-input truth: the shared
  common/currency.py active-code allowlist on the five input surfaces
  (org create/PATCH base_currency, bank-account create currency,
  payment receive/make currency — a typo like "XYZ"/"SGE" or a
  2-char "US" on the create path is now the typed 400 field
  error; a lower-case "usd" normalizes to "USD")
- P33 headline: the currency-truth closure — the Peppol amount
  currencyID thread (XMLGeneratorService hardcoded currencyID="SGD"
  on all 11 amount elements while the mapper flows the document's own
  currency into DocumentCurrencyCode — a USD/EUR invoice transmitted
  internally inconsistent UBL; the existing tests only ever built SGD
  payloads, the fixture masked the hardcode), the financial-reports
  denomination (the three report views now read org.base_currency,
  not a hardcoded SGD — the invoice PDF already rendered the truthful
  value), and the account-balance currency (the account's own
  currency field, retiring the literal TODO). Byte-identical on the
  SGD substrate; truthful for every other denomination
- P32 headline: the dead-code & shadow-fragility closure + the
  tests-tree residual — the 3 dead service-seam bindings retired
  (void's never-read `reversal`, transition's `old_status`, approve's
  guard-query `fiscal_period`), the F402 `status` shadow renamed in
  DocumentSummaryView, the journal E741/A001 renames, the SIM105 ×10
  suppress conversions, the B017 tightening that exposed a
  vacuously-passing retry test (the blind assert swallowed the
  db-blocker RuntimeError), the S608/E402 documented suppressions;
  the F811 fixture class closed architecturally (payment_fixture →
  tests/integration/conftest.py, the 7 cross-module import blocks
  deleted, a NEW no-import resolution spec pinning the contract);
  production ruff 211 → 148, tests 158 → 73; the extended closed-class
  ratchet (+25 classes) in `make lint-mechanical` + CI
- P30 headline: the ruff mechanical closure — the registered
  928-finding production batch's mechanical classes closed 650 → 0
  (whitespace ×378, import order ×122, unused imports ×121 across 51
  files, the Django split-settings star imports ×29 documented via
  per-file-ignores — the pass-through contract); the register's
  blind-`--fix` trap defused. Plus the fourth-surface walk completion:
  reconcile()/unreconcile() responses now JOIN bank_account instead of
  walking it (the locked fetches chain select_related; byte-identical
  payloads, pinned by query-count gates + the live round-trip); and
  the mechanical-class lint ratchet (`make lint-mechanical` + the CI
  step — a gate nobody runs is a rubber stamp)
- P29 headline: the detail-view N+1 closure — the three detail seams
  (document detail, journal entry detail, payment detail) fetched
  their row with a plain `.objects.get(...)` while the serializers
  walked the related FKs: the invoice/quote detail walked account +
  tax_code on EVERY line (a 5-line invoice paid 14 queries where 3
  would do, across 8 serialising call sites incl. the PDF context),
  the journal entry detail walked account on every line (the
  registered "journal detail N+1"), the payment detail walked
  contact + bank_account. Fixed at the service seam (the same seam
  as the P28 list push-down): the contact rides the document SELECT,
  the lines arrive in ONE joined SELECT carrying account + tax_code,
  the payment joins its related rows — the payloads byte-identical,
  pinned by 3 NEW query-count gates (a detail request issues a
  bounded, line-count-independent set of SELECTs; the RED runs
  proved the per-line walks)
- P28 headline: the SQL-level push-down — the four service-driven
  list surfaces (contacts, documents [invoices AND quotes], payments,
  bank transactions) materialised the ENTIRE filtered set in Python
  on every request (`return list(queryset...)`) and the views
  Python-sliced + `len()`-counted, so every 20-row page of an org
  with N documents fetched all N rows (the P24 envelope paged the
  RESPONSE, not the QUERY). Fixed: the services return lazy
  querysets; the views count via SQL COUNT(*) and page via SQL
  LIMIT/OFFSET — the envelope byte-identical, pinned by 4 new
  query-level gates (a paginated request issues a LIMIT-bounded
  SELECT at the requested page size + a COUNT query; the RED runs
  proved the unbounded fetch)
- P27 headline: the pagination state-machine truth — the P26
  search-debounce effect's MOUNT-run called setOffset(0)
  unconditionally, so a Next click inside the ~600ms window (doubled
  under StrictMode) silently reverted to the cached page 1 (no
  refetch, no feedback — the click lost; the serial full-run e2e lost
  the race deterministically at 42/43 while isolation passed it;
  proven by trace: the click dispatched, the offset=20 request
  answered 200, then the UI back at page 1 with NO third request —
  the cache-served revert signature). Fixed: the page restart fires
  ONLY on a debounced VALUE CHANGE (the last-committed-value ref
  compared inside the timer callback); the org-switch offset reset
  extended to all five P26 surfaces (the P25/FE-L3 render-time
  pattern); the banking filter-change offset reset (the filters-prop
  identity compare + a stable NO_FILTERS default) — all pinned by
  real-hook transport-URL specs. PROVEN: fresh DB → one bootstrap →
  the FIRST e2e:full = 43/43, 0 skipped, deterministic
- P26 headline: the frontend pagination wiring + the Peppol transmission-log contract (see the Previous Milestones in README.md — every remaining list surface server-side paged at size 20; the invoices search migrated server-side; useContacts returns the envelope; the Peppol log joined the ?limit=&offset= contract)
- P25 headline: the fresh-substrate first-run truth + the pagination
  contract hardening — the §9 bootstrap's invoice/credit-note steps had
  been silently broken since P14/M-4 made tax_code_id required (the
  POSTs failed behind `|| true` guards, printing "invoice OK ()" with
  an empty id); a fresh host reproduced the documented 42/42 as
  40P/1F/1S. Fixed: the SR tax code on every substrate line (failures
  LOUD) + the step-4c fodder top-up (≥ 36 ledger lines, ≥ 4 APPROVED
  invoices, idempotent). PROVEN: fresh DB → one bootstrap → the FIRST
  e2e:full = 42/42, 0 skipped. Plus the int8 offset cap (a >2^63−1
  offset was an untyped 500), offset-requires-limit (was silently
  ignored), the WCAG 2.5.3 pagination labels, the beyond-end page
  keeping its controls, the render-time org-switch reset
- P24 headline: the server-side list pagination — the additive
  `?limit=&offset=` contract on the six core list surfaces (the
  general ledger at the SQL level: count() + the queryset slice; the
  entries, documents, contacts, payments and transactions lists at
  the envelope level); with `limit` absent the response stays
  byte-identical {results, count} (every existing consumer keeps
  working); with it the envelope gains next/previous (absolute URLs
  carrying limit+offset+the caller's filters) and count reads as the
  TOTAL matching rows; garbage limit/offset are typed 400s; the
  ordering tiebreakers (contacts name,id; payments/transactions with
  the id final key) close the cross-page skip/dup hazard; the shared
  accessible TablePagination control + the useLedger page identity
  in the queryKey (the cache-paging trap) drive the general-ledger
  UI at page size 20
- P23 headline: the mobile-nav drawer-slide transition truth (the
  one real Tailwind v4 bug the 13 prior functional settlements missed:
  v4 animates translate-x-* through the STANDALONE `translate` CSS
  property and the drawer's transition list omitted it — the 300ms
  slide never interpolated; fixed to
  `transition-[transform,translate,visibility]` and pinned by its own
  compiled-CSS gates) + the vitest critical-advisory closure
  (^4.0.18 → ^4.1.12; both criticals closed, 0 critical remaining,
  the 17 residual findings all dev-tier)
- P21 headline: the list-envelope unification ({results, count} on
  EVERY list surface incl. the former bare-array /auth/organisations/ —
  the prerequisite for pagination; the vacuous RLS isolation assert
  fixed with it), the InvoiceNow invoicenow_sent_at evidence stamp (the
  restore-to-SENT branch was dead code), the on-commit cache truth (the
  dashboard + balance invalidations wait for the commit; void_document
  + manual entries invalidate the dashboard too), the bank-account
  default-flag locks, the ValidateBalance typed-400 body, the banking
  a11y batch (the Reference name, the keyboard-reachable CSV import,
  the loader live regions, the payment-card keyboard contract, the
  reconcile aria-pressed), the timezone-safe date helpers
- E2E: 48 specs (11 always-green + 37 backend-gated); live run 48P/0F/0S
green INCLUDING the fresh-DB first-run proof (re-proven session 101 /
P49 and session 104 / P50: drop + recreate the dev DB → one §9
bootstrap run → the FIRST test:e2e:full = 48/48, 0 skipped — the P49
fixed bootstrap lands the APPROVED credit note on a cold start, and the
P50 guards speak the contract on every re-run state — the probe
scripts/p50-probe-substrate-contract.js pins the recovery paths;
session 108 / P51: the e2e helper's own cap/envelope contracts are now
pinned too — scripts/p51-probe-e2e-helper-contracts.js runs the REAL
p11 spec against two scratch-org states; session 112 / P52: every
contract-bearing pick speaks the full-set contract — the credited maps
read the COMPLETE filtered set, pinned by
scripts/p52-probe-full-set-contract.js against the beyond-the-bound
states; session 116 / P53: the substrate-compaction contract — the
demo book's canonical story is a named, restorable state, pinned by
scripts/p53-probe-substrate-compaction.js + the compactor
scripts/compact_demo_substrate.py (the e2e-signature-based reset; the
marker journeys' self-healing proven ON the compacted substrate by the
probe's S2 — the REAL credit-notes + quotes specs re-run green);
session 120 / P54: the probe-org GC — the scratch substrate's own
compaction, pinned by scripts/p54-probe-probe-org-gc.js +
scripts/gc_probe_orgs.py (the @ledgersg.example.sg signature
collection; the p52 probe re-run green on the GC'd DB by the probe's
S2, then its fresh mints collected by the next run — the
mint->prove->collect cycle);
session 124 / P55: the substrate-reset entry point — one gated command
composing the trilogy (the GC -> the compactor -> the verification),
pinned by scripts/p55-probe-substrate-reset.js + scripts/
reset_substrate.py + the repo's first root Makefile [`make
substrate-reset` / `make substrate-reset-full`, the latter idempotent
over its own recovery]; the functional proof by contract shape: the
p53 probe's compacted-substrate journeys, NOT the p46 no-growth
probe; session 128 / P56: the cold-reload silence — the
pre-flight-refresh boot pinned by scripts/p56-probe-cold-reload-
silence.js [S1 a live session's reload: 0 noisy 401s + the session
survives; S2 the post-logout anonymous reload: 0 refresh POSTs — the
no-overreach guard], src/lib/api-client.ts's evidence-gated
pre-refresh + the sessionKnownDead flag [reset by setAccessToken AND
clearAuth], the new unit spec + the new e2e test [the counts:
vitest 783, e2e 49]; session 132 / P57: the mypy ratchet + the
compactor's cross-universe sweep pinned by scripts/p57-probe-mypy-
gate.py [S1 the ratchet passes at the pin (898 -> 860); S2 the
regression-catch proven by execution (an injected type error flips
the gate, the cleanup restores it); S3 the config/ slice stands]
+ the p53's post-compaction mirror [dashboard SGD 1,417.00 = the
aged 1417.00 — deterministic after the compactor's raw sweep of the
:1:dashboard:{org} key in BOTH dev Redis dbs])
at design time; P26 +2 the credit-notes journey, P41 +1 the
converted-link journey — both self-stocked through the public API);
CI runs the always-green 11
  (P18/CFG-L1)
- Production-CSP smoke (P16/FE-C1): 5/5 — nonce served, hydration
  happened, zero violations (the gate class the dev suite cannot cover)
- Runtime-role smoke: 13/13 steps green as ledgersg_app (C-1/H-7)
- Mobile-nav live probe: 17/17 at 375/800/1280 — the navigation works,
  the functional contract green (the sixteenth settlement, session 45 /
  P24 — the live agent-browser probe this session re-sampled the slide
  mid-flight at translate: -40.963% and read the computed
  transitionProperty "transform, translate, visibility"); the ONE real
  v4-class animation bug (the drawer's transition
  list omitting the standalone `translate` property — the slide never
  interpolated) was found by the P23 compile proof and FIXED with its
  own compiled-CSS gates (the tailwindcss-animate family that silently
  compiled to nothing in v4 was the P18 fix)
- Coverage: green at the ratchet (whole-suite + src/lib + src/hooks
  per-glob floors, the hooks tier added P18/CFG-L2); build:server green;
  schema v1.2.2 (§17 RLS complete + §15c framework tables incl. the
  ENABLE_ADMIN opt-in set)
- npm audit / pip-audit: zero known advisories on the production sets
- P18 headline: the statutory-record locks (generate_f5/review_return
  join file_return under the row lock), the concurrency completion
  (unallocate/unreconcile/convert/credit-cap/add_line + the
  header/archived posting gate), the Celery coverage completion (the
  three remaining Peppol task bodies under the RLS tenant context +
  the on-commit dispatch covered + terminal classification), the email
  status gate, the contrast debt (bg-success/bg-alert/text-muted at AA
  + pairing gates), tw-animate-css, the genuinely-shared uenSchema, the
  nested-Escape fix
- P17 headline: the concurrency guards (double-reversal / double-void /
  double-reconcile refused under row locks), the Celery tenant context
  (on-commit dispatch + worker-side RLS), the 400-contract sweep, the
  admin/STORAGES settings gates, the `--color-success` token, the
  unsaved-changes guard, the org-selector Radix menu contract, the
  shared UEN schema, lint-error zero
---
Major Completed Work
1. Authentication Flow Remediation (Defense-in-Depth) ✅ COMPLETE
Problem: Dashboard showed "No Organisation Selected" instead of redirecting unauthenticated users.
Solution: Implemented three-layer defense-in-depth authentication:
┌─────────────────────────────────────────────────────────────────┐
│ LAYER 1: AuthProvider (Client-Side)                            │
│ - checkSession() on mount                                      │
│ - Calls /api/v1/auth/me/                                        │
│ - 401 → Redirect to /login                                      │
│ - Preserves destination via ?redirect= parameter                │
└─────────────────────────────────────────────────────────────────┘
│ ▼
┌─────────────────────────────────────────────────────────────────┐
│ LAYER 2: DashboardLayout Guard (Client-Side)                   │
│ - Checks isAuthenticated state                                  │
│ - false → Redirect to /login                                    │
│ - false → Return null (prevents flash of protected content)     │
│ - true → Render <Shell>{children}</Shell>                       │
└─────────────────────────────────────────────────────────────────┘
│ ▼
┌─────────────────────────────────────────────────────────────────┐
│ LAYER 3: Backend API (Server-Side)                             │
│ - CORSJWTAuthentication middleware                              │
│ - JWT token validation                                          │
│ - 401 for invalid/missing tokens                                │
│ - TenantContextMiddleware sets RLS session variables            │
└─────────────────────────────────────────────────────────────────┘
Key Fixes:
- Backend response structure: Nested organisation structure, UUID serialization as strings
- Users without organisations: Dashboard shows "No Organisation Selected" with "Create Organisation" button
- 10/10 E2E authentication tests passing
---
2. CORS Authentication Fix ✅ COMPLETE
Problem: Dashboard hung at "Loading..." because CORS preflight requests were rejected with 401.
Root Cause: DRF's JWTAuthentication executes BEFORE permission checks, rejecting OPTIONS requests without auth tokens.
Solution: Created CORSJWTAuthentication class:
class CORSJWTAuthentication(JWTAuthentication):
    def authenticate(self, request: Request):
        if request.method == "OPTIONS":
            return None  # Allow CORS middleware to handle
        return super().authenticate(request)
---
### 3. SEC-003: Content Security Policy Implementation ✅ COMPLETE
**Problem**: Backend had no CSP headers (XSS vulnerability).
**Solution**: Implemented django-csp v4.0 with strict directives:
- `default-src 'none'`
- `script-src 'self'`
- `frame-ancestors 'none'`
- Report-only mode for safe rollout
- CSP violation monitoring at `/api/v1/security/csp-report/`
**Result**: 15 TDD tests passing, **100% Security Score achieved**
---
4. SEC-002: Rate Limiting Remediation ✅ COMPLETE
Implemented django-ratelimit on authentication endpoints:
- Registration: 5/hour
- Login: 10/minute
- Refresh: 20/minute
- Banking: 100/minute
---
5. SEC-001: Banking Module Remediation ✅ COMPLETE
Replaced all stub implementations with validated endpoints (55 TDD tests):
- BankAccountService, PaymentService, ReconciliationService
- 13 validated banking endpoints
- Multi-currency payment support with FX gain/loss tracking
---
6. Banking UI Phase 5.5 ✅ COMPLETE
All three tabs fully implemented with TDD:
- Bank Accounts Tab: Full CRUD, PayNow display, balances
- Payments Tab: PaymentCard, PaymentList, PaymentFilters, ReceivePaymentForm
- Bank Transactions Tab: Full reconciliation workflow with CSV import
73 TDD tests total (Phase 5.4: 16 + Phase 5.5: 50 + Phase 3: 7)
---
7. Dashboard Service Field Remediation ✅ COMPLETE
- 21 TDD tests passing (100% coverage)
- Real data integration: GST liability, revenue MTD/YTD, outstanding amounts, cash position
- Redis caching implemented (5-minute TTL)
---
8. Dynamic Organization Context ✅ COMPLETE
- Removed hardcoded DEFAULT_ORG_ID
- JWT token claims include default_org_id and default_org_name
- New endpoint: POST /api/v1/auth/set-default-org/
- Organization selector UI in sidebar
---
Technical Architecture
Frontend Stack
- Next.js 16.4.6 (App Router) + React 19.2
- Tailwind CSS 4.0 + Shadcn/Radix UI
- Zustand (UI State) + TanStack Query (Server State)
- Hybrid rendering: Server Components for data fetching, Client Components for interactivity
Backend Stack
- Django 6.0.10 + Django REST Framework 3.18.3
- Service Layer Pattern (views are thin controllers)
- Celery 5.4+ with Redis 7+ for async tasks
- WeasyPrint 68.1 for PDF generation
Database Architecture (SQL-First)
- PostgreSQL 16+ with 7 domain schemas
- NUMERIC(19,4) for monetary values, NUMERIC(12,6) for FX rates (NO FLOATS;
  widened from NUMERIC(10,4) in the P3 sprint — see the conformance gate)
- Row-Level Security (RLS) via session variables
- Unmanaged Django models (managed = False)
---
Critical Development Patterns
SQL-First Design
- Schema is the source of truth (database_schema.sql)
- NEVER run python manage.py makemigrations
- Test database must be manually initialized:
export PGPASSWORD=ledgersg_secret_to_change
dropdb -h localhost -U ledgersg test_ledgersg_dev || true
createdb -h localhost -U ledgersg test_ledgersg_dev
psql -h localhost -U ledgersg -d test_ledgersg_dev -f database_schema.sql
pytest --reuse-db --no-migrations
Financial Integrity
- Use common.decimal_utils.money() for all currency operations
- Double-entry enforced at database level
- Posted journal entries are immutable
Testing (TDD Methodology)
- RED → GREEN → REFACTOR cycle
- Backend: pytest with --reuse-db --no-migrations
- Frontend: Vitest + React Testing Library
- Use userEvent.setup() for Radix UI components (NOT fireEvent)
---
Lessons Learned
1. DRF Authentication Order: Authentication executes BEFORE permissions - cannot use permission classes alone for CORS bypass
2. django-csp v4.0 Breaking Change: Uses dict-based CONTENT_SECURITY_POLICY config, not individual CSP_* settings
3. TanStack Query v5: Mutations use isPending instead of isLoading
4. Radix UI Testing: fireEvent.click doesn't trigger state changes - use userEvent
5. UUID Serialization: Backend must convert UUIDs to strings for JSON responses
6. Nested Response Structures: Frontend expects { id, org: {...}, role: {...} } format
---
Security Posture
Domain
Authentication & Session
Authorization & Access Control
Multi-Tenancy & RLS
Input Validation
XSS Prevention (CSP)
SQL Injection Prevention
CSRF Protection
Rate Limiting
---
## Known Issues & Recommendations
### Immediate Priority
- [ ] Add retry logic and fallback UI for dashboard API failures
- [ ] Expand frontend test coverage for hooks and forms (SEC-004)
- [ ] Automate DB initialization in CI/CD
### Short-Term
- [ ] Implement actual Peppol transmission log (currently stub)
- [ ] PII encryption at rest (SEC-005)
- [ ] Mobile optimization for dashboard
### Long-Term
- [ ] InvoiceNow: Finalize Peppol XML transmission
- [ ] Redis caching for dashboard (5-minute TTL)
- [ ] 2FA/MFA support
---
Test Credentials
User Type
With Org
Without Org
---
File Structure
apps/
├── backend/           # Django 6.0.10
│   ├── apps/          # core, coa, gst, journal, invoicing, banking, peppol, reporting
│   ├── common/        # BaseModel, TenantModel, decimal_utils
│   ├── config/        # settings, celery, urls
│   └── tests/         # integration, security, TDD
│
└── web/               # Next.js 16.4.6
    ├── src/
    │   ├── app/       # App Router pages
    │   ├── components/
    │   ├── hooks/
    │   ├── lib/
    │   └── providers/
    └── public/
---
## Next Agent Guidance
1. **Always validate against codebase** before making changes
2. **Follow TDD**: Write failing tests first
3. **Respect SQL-First**: Never use Django migrations
4. **Use Shadcn/Radix**: Don't rebuild UI components
5. **Check AGENTS.md**: Contains detailed troubleshooting and patterns
6. **Run linting**: `npm run lint` and `pytest --reuse-db --no-migrations`
---
Summary: The LedgerSG platform is production-ready with comprehensive test coverage, enterprise-grade security (100% score), and complete banking UI. The authentication system now implements defense-in-depth with three independent layers. All major security findings have been remediated. The codebase follows SQL-first design, service layer patterns, and WCAG AAA accessibility standards.

# LedgerSG Autonomous Agent Briefing Document

**Version:** 1.7.0
**Classification:** CONFIDENTIAL — Internal Development Use
**Date:** 2026-03-08
**Subject:** Comprehensive Project Architecture, Standards, and Operational Directives

**Recent Updates:**
- ✅ **Authentication Remediation Complete**: 5-phase defense-in-depth implementation (10/10 tests passing)
- ✅ **Layer 1**: AuthProvider redirects unauthenticated users to /login
- ✅ **Layer 2**: DashboardLayout guard prevents unauthorized access (no flash)
- ✅ **Layer 3**: Backend JWT validation on all protected endpoints
- ✅ **Backend Response Fix**: Nested organisation structure, UUID serialization
- ✅ **Test Coverage**: E2E authentication tests (login, refresh, security)
- ✅ **Phase 3 Complete**: Bank Transactions Tab Integration (7/7 integration tests passing, 100%)
- ✅ **Placeholder Replaced**: Full BankTransactionsTab implementation with all Gap 4 components
- ✅ **TDD Methodology**: RED → GREEN → REFACTOR cycle for all integration tests
- ✅ **Blockers Solved**: Async tab switching with userEvent, missing hook mocks, multiple button collision
- ✅ **Test Updates**: page.test.tsx fixed with proper useBankTransactions mocks (16/16 tests passing)
- ✅ **Total Frontend Tests**: 305 tests across 22 test files
- ✅ Total API endpoints: 83, Total tests: 548+

---

## 1. Executive Summary

**LedgerSG** is a production-grade, double-entry accounting platform purpose-built for Singapore Small and Medium Businesses (SMBs). Its primary mission is to transform IRAS 2026 compliance from a regulatory burden into a seamless, automated experience. The platform combines enterprise-grade financial integrity with a distinctive "Illuminated Carbon" neo-brutalist user interface.

**Current Status:** ✅ **Production Ready**
- **Frontend:** v0.3.6 (Next.js 16.4.6, 16 pages, 75 test files, **641 tests passing**)
- **Backend:** v0.6.6 (Django 6.0.10, 90+ API endpoints, **969 tests passing, 0 failed**)
- **Database:** v1.2.2 (PostgreSQL 16+, 7 schemas, 29 domain tables + 1 view + §15c framework tables, RLS complete on every tenant table §17)
- **Dashboard:** v1.0.0 (Real Data Integration, 36 TDD tests, 100% coverage)
- **Integration Gaps:** Phase 3 Complete (GAP-3: 20 tests, GAP-4: 13 tests)
- **Banking UI:** Phase 5.5 Complete (73 TDD tests, all tabs live)
- **Security Posture:** P0–P21 remediated; remaining P1/P2 items tracked in the deferred register (see the README Security Posture table)

As an autonomous coding agent, your objective is to maintain this high standard of architectural maturity while executing Pull Requests (PRs). You must operate under the **Meticulous Approach**: Analyze → Plan → Validate → Implement → Verify → Deliver. Surface-level assumptions are prohibited; every change must be grounded in deep technical reasoning.

---

## 2. System Architecture & Technology Stack

The project utilizes a decoupled, service-oriented architecture designed for security, scalability, and regulatory compliance.

### 2.1 Frontend Architecture
- **Framework:** Next.js 16.4.6 (App Router) with React 19.2.
- **Styling:** Tailwind CSS 4.0 + Shadcn/Radix UI primitives.
- **State Management:** Zustand (UI State) + TanStack Query (Server State).
- **Rendering Strategy:** Hybrid. Critical data paths use **Server Components** to ensure zero JWT exposure to client-side JavaScript. Interactive elements (charts, forms) are isolated Client Components.
- **Build Modes:**
  - `standalone`: the ONLY supported mode (`npm run build:server` + `npm start`) — P10/M-12 retired the static export (it cannot support API-driven detail routes).
  - `export`: experiments only; NO build script ships for it.
- **Design Philosophy:** "Illuminated Carbon" Neo-Brutalist. Reject generic templates. Use whitespace as a structural element. Ensure WCAG AAA compliance.

### 2.2 Backend Architecture
- **Framework:** Django 6.0.10 with Django REST Framework (DRF) 3.18.3.
- **Pattern:** **Service Layer Pattern**. Views are thin controllers; ALL business logic resides in `services/` modules.
- **Task Queue:** Celery 5.4+ with Redis 7+ for async tasks (PDF generation, Email delivery).
- **PDF Engine:** WeasyPrint 68.1 for IRAS-compliant document generation.
- **Directory Structure:**
```text
apps/backend/
├── apps/ (core, coa, gst, journal, invoicing, banking, reporting)
├── common/ (BaseModel, TenantModel, decimal_utils)
├── config/ (settings, celery, urls)
└── tests/ (integration, security, TDD)
```

### 2.3 Database Architecture (SQL-First)
- **Engine:** PostgreSQL 16+.
- **Schema:** 7 Domain-Specific Schemas (`core`, `coa`, `gst`, `journal`, `invoicing`, `banking`, `audit`).
- **Precision:** `NUMERIC(19,4)` for monetary values, `NUMERIC(12,6)` for FX rates. **Floats are strictly prohibited.** (Widened from `NUMERIC(10,4)` in the P3 sprint — the old cap could not represent amounts above S$999,999.9999.)
- **Multi-Tenancy:** **Row-Level Security (RLS)** enforced via session variables (`app.current_org_id`).
- **Model Strategy:** **Unmanaged Models** (`managed = False`). The SQL schema (`database_schema.sql`) is the source of truth. Django models map to existing tables; Django migrations are disabled.

---

## 3. Core Development Principles

### 3.1 SQL-First Design
The database schema is the single source of truth. Django models must strictly align with DDL-defined columns.
- **Constraint:** Never run `python manage.py makemigrations`. Schema changes require manual SQL patches followed by model alignment.
- **Testing:** Standard Django test runners fail because they attempt to create tables. You must manually initialize the test database using `database_schema.sql` before running pytest.
- **Alignment:** All 22 Django models are currently aligned with SQL v1.0.2. Any new field requires a SQL patch first.

### 3.2 Security-First Authentication

**Defense-in-Depth Architecture:**

The authentication system implements three independent layers to ensure robust security:

```
┌─────────────────────────────────────────────────────────────────┐
│ LAYER 1: AuthProvider (Client-Side)                            │
│ - checkSession() on mount                                      │
│ - Calls /api/v1/auth/me/                                       │
│ - 401 → Redirect to /login                                     │
│ - Preserves destination via ?redirect= parameter               │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│ LAYER 2: DashboardLayout Guard (Client-Side)                   │
│ - Checks isAuthenticated state                                 │
│ - false → Redirect to /login                                   │
│ - false → Return null (prevents flash of protected content)    │
│ - true → Render <Shell>{children}</Shell>                      │
└─────────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│ LAYER 3: Backend API (Server-Side)                             │
│ - CORSJWTAuthentication middleware                             │
│ - JWT token validation                                         │
│ - 401 for invalid/missing tokens                               │
│ - TenantContextMiddleware sets RLS session variables           │
└─────────────────────────────────────────────────────────────────┘
```

**Key Principles:**
- **JWT Strategy:** 15-minute Access Token + 7-day Refresh Token
- **Storage:** Refresh tokens in **HttpOnly Cookies**. Access tokens in server memory (SSR)
- **Exposure:** **Zero JWT exposure** to browser JavaScript
- **No Flash:** Layer 2 returns `null` if not authenticated, preventing flash of protected content
- **Users Without Organisations:** Dashboard shows "No Organisation Selected" with "Create Organisation" button linking to `/settings/organisations/new`

**Test Coverage:**
- 10/10 E2E authentication tests passing
- Tests cover: redirect flow, login, organisations fetch, users without orgs, token refresh, rate limiting, JWT exposure

**Common Troubleshooting:**
- **403 Forbidden:** Check `UserOrganisation.accepted_at` is set (Middleware requirement)
- **Redirect Loops:** AuthProvider checks current path before redirecting
- **UUID Serialization:** Backend returns UUIDs as strings to avoid JSON serialization errors

### 3.3 Financial Integrity
- **Decimal Precision:** Use `common.decimal_utils.money()` for all currency operations. This utility rejects floats and quantizes to 4 decimal places.
- **Double-Entry:** Enforced via database constraints and `JournalService`. Debits must equal credits.
- **Immutability:** Posted journal entries (`JournalEntry`) are immutable. Corrections require reversing entries, not updates.
- **Audit Trail:** `audit.event_log` table captures immutable before/after values for all critical changes (5-year retention).

### 3.4 Anti-Generic UI Design
- **Library Discipline:** Use Shadcn/Radix primitives. Do not rebuild modals or dropdowns from scratch.
- **Aesthetic:** Reject "safe" defaults (Inter/Roboto). Use bespoke typography and asymmetry where intentional.
- **States:** Handle loading, error, empty, and success states explicitly. Show loading indicators ONLY when no data exists.

---

## 4. Testing Strategy & Quality Assurance

LedgerSG employs Test-Driven Development (TDD) for critical business logic.

### 4.1 Backend Testing Workflow
Standard Django test workflows are incompatible due to unmanaged models.
**Mandatory Workflow:**
1. **Initialize DB:**
```bash
export PGPASSWORD=ledgersg_secret_to_change
dropdb -h localhost -U ledgersg test_ledgersg_dev || true
createdb -h localhost -U ledgersg test_ledgersg_dev
psql -h localhost -U ledgersg -d test_ledgersg_dev -f database_schema.sql
```
2. **Run Tests:**
```bash
source /opt/venv/bin/activate
cd apps/backend
pytest --reuse-db --no-migrations
```
- **Coverage:** 233+ tests passing across 16 test files. Focus on Service Layer logic and API endpoint contracts.
- **Dashboard TDD:** 21 test-driven tests (service + view).
- **Integration Gaps:** 33 new tests (GAP-3: 20 tests, GAP-4: 13 tests), 100% passing.
- **Banking UI:** 73 TDD tests (Phase 5.4: 16 + Phase 5.5: 50 + Phase 3: 7), 100% passing.
- **Fixtures:** Must comply with SQL constraints (e.g., `TaxCode` requires `is_input=TRUE` or `is_output=TRUE`).

### 4.2 Frontend Testing Workflow
- **Runner:** Vitest + React Testing Library.
- **Command:** `npm test` (runs in `apps/web`).
- **Coverage:** 114 tests passing across 5 test files. GST Engine has 100% coverage (critical for IRAS compliance).
- **Test Files:** gst-engine.test.ts, api-client-endpoints.test.ts, button.test.tsx, input.test.tsx, badge.test.tsx
- **E2E:** Playwright used for navigation and accessibility scans.

### 4.3 Quality Assurance Checklist
Before submitting any PR, verify:
- [ ] Solution meets all stated requirements.
- [ ] Code follows language-specific best practices (TypeScript strict mode, Django service layer).
- [ ] Comprehensive testing implemented (TDD for backend logic).
- [ ] Security considerations addressed (RLS, Input Validation, No Floats).
- [ ] Documentation updated (README, CLAUDE.md, AGENT_BRIEF.md).
- [ ] Platform-specific requirements met (Docker, Env vars).
- [ ] Edge cases considered (Empty states, Network failures).
- [ ] Long-term maintenance evaluated.

---

## 5. Security & Compliance Posture

### 5.1 IRAS 2026 Compliance
- **GST:** Standard-rated (9%), Zero-rated, Exempt, and Out-of-Scope codes implemented.
- **F5 Returns:** Auto-generation logic ready (`gst.compute_f5_return`).
- **InvoiceNow:** Peppol transmission architecture ready (XML generation pending final logic).
- **BCRS:** Bank Cash Register System deposits exempted from GST calculations.

### 5.2 Vulnerability Management
Recent Security Audit (2026-03-07) scored **100%**. All critical findings remediated:
- ~~**SEC-001 (HIGH):** Banking module stubs return unvalidated input.~~ ✅ **REMEDIATED** (2026-03-02)
- ~~**SEC-002 (MEDIUM):** No rate limiting on authentication.~~ ✅ **REMEDIATED** (2026-03-02)
- ~~**SEC-003 (MEDIUM):** Content Security Policy (CSP) not configured.~~ ✅ **REMEDIATED** (2026-03-07)
- **SEC-004 (MEDIUM):** Frontend test coverage minimal outside GST engine. **Status:** In Progress (305/305 tests passing)
- **SEC-005 (LOW):** PII encryption at rest not implemented. **Status:** Future Enhancement

### 5.3 Data Protection
- **Passwords:** Django hashing (128 char).
- **PII:** GST numbers and bank accounts currently unencrypted at rest. **Recommendation:** Implement field-level encryption for sensitive PII.
- **SQL Injection:** Protected via parameterized queries and ORM. No string concatenation in SQL.

---

## 6. Operational Guidelines

### 6.1 Environment Configuration
- **Backend:** Requires `.env` with `SECRET_KEY`, `DATABASE_URL`, `REDIS_URL`.
- **Frontend:** Requires `.env.local` with `NEXT_PUBLIC_API_URL=http://localhost:8000` and `NEXT_OUTPUT_MODE=standalone`.
- **Docker:** Multi-service container available (`docker/Dockerfile`). Exposes ports 3000 (FE), 8000 (BE), 5432 (DB), 6379 (Redis).

### 6.2 Common Troubleshooting
- **Dashboard "Loading..." Stuck:** Caused by missing static files in standalone build. **Fix:** Run `npm run build:server` (auto-copies static files).
- **403 Forbidden on API:** Check `UserOrganisation.accepted_at` is set (Middleware requirement).
- **Model Schema Mismatch:** `ProgrammingError: column X does not exist`. **Fix:** Align Django model fields with `database_schema.sql`.
- **Circular Dependencies:** SQL FKs must be added via `ALTER TABLE` at the end of the schema script.
- **URL Registration 404:** Added view to `urls.py` but getting 404. **Fix:** Check `config/urls.py` to see which URL config is actually imported (e.g., `apps/core/urls/__init__.py` vs `apps/core/urls.py`).
- **Radix Tabs Not Activating in Tests:** `fireEvent.click` doesn't trigger state. **Fix:** Use `const user = userEvent.setup(); await user.click(tab)`.
- **"Found Multiple Elements" in Tests:** Multiple elements match selector. **Fix:** Use `findAllByRole()` and check array length.
- **Hook Returns Undefined:** Missing mock in test. **Fix:** Add `vi.mocked(hooks.useXxx).mockReturnValue({...})`.

#### CSP-Specific Troubleshooting (SEC-003)
- **CSP Headers Not Appearing:** Tests failing with no CSP headers in response. **Fix:** Check django-csp version (v4.0+ uses dict-based config). Use `CONTENT_SECURITY_POLICY_REPORT_ONLY = {"DIRECTIVES": {...}}` instead of individual `CSP_*` settings.
- **CSP Report Endpoint Returns 401:** Browser sends CSP reports without auth tokens. **Fix:** Add `@permission_classes([AllowAny])` decorator to the report view.
- **report-uri Missing from CSP Header:** Test expects `report-uri` directive but it's not in header. **Fix:** Explicitly add `"report-uri": ["/api/v1/security/csp-report/"]` to DIRECTIVES dict.
- **django-csp Module Not Found:** `ImportError: No module named 'csp.middleware'`. **Fix:** Add `'csp'` to `INSTALLED_APPS` in `settings/base.py`.
- **CSP Breaks Django Admin:** Admin pages not loading properly with CSP. **Fix:** Use report-only mode first, monitor violations, then consider adding `'unsafe-inline'` to `script-src` if needed for admin-only usage.
- **Tests Passing Locally But Failing in CI:** CSP configuration differences between environments. **Fix:** Ensure `CONTENT_SECURITY_POLICY_REPORT_ONLY` is set in both `base.py` and `testing.py` settings.

#### Backend Test Execution (SQL-First Architecture)

**Issue:** `ProgrammingError: relation "core.app_user" does not exist`

**Cause:** Django models use `managed = False`. Test database must be pre-initialized with SQL schema.

**Solution:**
```bash
# Initialize test database (ONE-TIME setup)
export PGPASSWORD=ledgersg_secret_to_change
dropdb -h localhost -U ledgersg test_ledgersg_dev || true
createdb -h localhost -U ledgersg test_ledgersg_dev
psql -h localhost -U ledgersg -d test_ledgersg_dev -f apps/backend/database_schema.sql

# Run tests (the flags live in pytest.ini addopts post-P62 — a bare
# `pytest` is byte-equivalent to `make test`; keep passing them
# explicitly for intent, and use `pytest --create-db` after a schema
# change for the fresh-DB path)
source /opt/venv/bin/activate
pytest --reuse-db --no-migrations

# For specific test files
pytest --reuse-db --no-migrations apps/core/tests/test_csp_headers.py
```

**Why these flags are required:**
- `--reuse-db`: Don't recreate database (use pre-initialized DB with schema already loaded)
- `--no-migrations`: Skip Django migrations (schema already loaded via `database_schema.sql`)

**P79 note — there is NO alternative runner.** Pre-P79 this section pointed
at the custom test runner configured in `testing.py`
(`TEST_RUNNER = "common.test_runner.SchemaTestRunner"`) as an "Alternative" —
that runner had zero live consumers and was broken by construction (its
`setup_databases` loaded the schema, then `super()` tried to re-create the
same database: the `DuplicateDatabase` prompt — `EOFError` under CI — on any
real DB test, and a "yes" at the prompt DROPPED the pre-initialised test DB
empty after the load). P79 deleted the module, the settings key and this
block; `manage.py test` is not this repo's runner (DEPLOYMENT §7) — pytest
with the flags above is the single documented path, pinned by the standing
gate `tests/security/test_no_dead_test_runner_p79.py`.

#### Frontend Test Troubleshooting (TanStack Query v5)

**Issue:** Mutation loading state tests failing

**Cause:** TanStack Query v5 renamed `isLoading` to `isPending` for mutations

**Solution:**
```typescript
// Before (v4 or deprecated)
mockUseMutation.mockReturnValue({
  mutateAsync: vi.fn(),
  isLoading: true, // ❌ Wrong for v5 mutations
});

// After (v5)
mockUseMutation.mockReturnValue({
  mutateAsync: vi.fn(),
  isPending: true, // ✅ Correct for v5 mutations
});
```

**Note:** `isLoading` is still used for query hooks, but `isPending` should be used for mutation hooks in TanStack Query v5.

### 6.3 Deployment Modes
- **Development:** `npm run dev` (Frontend) + `python manage.py runserver` (Backend).
- **Production:** `npm run build:server` + `npm run start` (Frontend) + Gunicorn (Backend).
- **Static:** `npm run build` + `npm run serve` (No API integration).

---

## 7. Autonomous Agent Directives

As an autonomous agent working on PRs, you must adhere to the following operational protocols:

### 7.1 Request Analysis & Planning
- **Deep Understanding:** Do not accept surface-level requirements. Identify implicit needs (e.g., if asked to add a field, consider RLS, Audit Log, and Serializer implications).
- **Solution Exploration:** Validate assumptions against the `AGENTS.md` knowledge base. If a pattern contradicts the SQL-First architecture, reject it.
- **Risk Assessment:** Identify impacts on Multi-tenancy (RLS) and Financial Integrity (Decimal Precision).

### 7.2 Implementation Standards
- **Backend:** 
  - Logic goes in `services/`, not views.
  - Use `transaction.atomic()` for write operations.
  - Use `money()` utility for all currency values.
  - Respect `managed = False` on models.
- **Frontend:** 
  - Prefer Server Components for data fetching.
  - Use Shadcn primitives; do not custom-build UI components unless necessary.
  - Ensure WCAG AAA accessibility.
- **Database:** 
  - Never use floats.
  - Always filter by `org_id` or rely on RLS session variables.

### 7.3 Validation & Verification
- **Testing:** Write failing tests first (TDD) for backend logic. Ensure frontend tests pass (`npm test`).
- **Security:** Verify no JWT leakage to client. Check input validation on all endpoints (especially Banking).
- **Documentation:** Update relevant markdown files (`README.md`, `ACCOMPLISHMENTS.md`) with change details.

### 7.4 Communication & Delivery
- **Transparency:** Document trade-offs. If a security compromise is made for speed, flag it explicitly.
- **Handoff:** Provide clear usage instructions and migration steps (SQL patches).
- **Lessons Learned:** Record challenges encountered during implementation for future reference.

#### Frontend Testing Lessons (Phase 3)
- **Radix UI Async Behavior**: `fireEvent.click` doesn't trigger Radix UI state changes. Always use `userEvent.setup()` and `await user.click(tab)` for tab switching.
- **Comprehensive Hook Mocking**: Missing `useBankTransactions` mock caused cascading failures. Audit all hooks used by component tree.
- **Multiple Element Handling**: When multiple buttons have same text (e.g., "Import Statement"), use `findAllByRole` and check array length instead of `findByRole`.
- **Component State Awareness**: TransactionList renders `transactions-empty` when `count=0` and `transactions-list` when `count>0`. Understand conditional renders before writing assertions.

#### CSP Implementation Lessons (SEC-003)
- **django-csp v4.0 Breaking Change**: Configuration changed from individual `CSP_*` settings to dict-based `CONTENT_SECURITY_POLICY`. Always check package version before implementation.
- **Report Endpoint Authentication**: CSP reports are sent by browsers without auth tokens. Use `@permission_classes([AllowAny])` for the report endpoint.
- **Middleware Order Matters**: CSPMiddleware must be placed after SecurityMiddleware but before response-generating middleware.
- **Report-Uri Manual Addition**: django-csp doesn't auto-append report-uri from settings; must be explicitly added to DIRECTIVES dict.
- **Report-Only Mode First**: Always deploy CSP in report-only mode to monitor violations before enforcement.

#### Validation & Test Fix Lessons (2026-03-07)
- **TanStack Query v5 API Change**: Mutations use `isPending` instead of `isLoading`. Check library version before writing test mocks.
- **SQL-First Test Workflow**: Test database must be pre-initialized with schema. Use `--reuse-db --no-migrations` flags.
- **Documentation Audit**: Cross-reference claims against actual codebase quarterly. Journal Service was marked "deferred" but already complete.
- **Button Text Matching**: Use flexible matchers (`findByText`, `getAllByRole`) when button text includes dynamic content (e.g., "Reconciling...").
- **Test Database Initialization**: One-time setup required before running backend tests. Automated via `database_schema.sql` import.

### 7.5 Prohibited Actions
- **NO** Django migrations (`makemigrations`).
- **NO** Float arithmetic for money.
- **NO** Client-side JWT storage (localStorage).
- **NO** Generic Bootstrap-style layouts.
- **NO** Skipping test initialization steps for backend.

---


## 8. Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER REQUEST                             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 1: AuthProvider (Phase 1)                                │
│  - checkSession() on mount                                       │
│  - Calls /api/v1/auth/me/                                        │
│  - 401 → Redirect to /login                                      │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 2: DashboardLayout Guard (Phase 3)                       │
│  - Check isAuthenticated                                         │
│  - false → Redirect to /login                                    │
│  - false → Return null (no flash)                                │
│  - true → Render <Shell>{children}</Shell>                       │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 3: Backend API (Existing)                                 │
│  - CORSJWTAuthentication                                         │
│  - JWT token validation                                          │
│  - 401 for invalid/missing tokens                                │
└─────────────────────────────────────────────────────────────────┘
```

---

## 9. Future Roadmap & Priorities

### 9.1 Immediate (High Priority)
- ✅ **Banking Module:** Replace stubs in `banking/views.py` with validated logic (SEC-001). **COMPLETE** (2026-03-02)
- ✅ **Organization Context:** Replace hardcoded `DEFAULT_ORG_ID` with dynamic user context. **COMPLETE** (2026-03-03)
- ✅ **Integration Gaps:** Validate GAP-3 (Peppol) and GAP-4 (Org Settings) endpoints. **COMPLETE** (2026-03-04)
- ✅ **Bank Transactions Tab:** Implement full reconciliation UI with TDD. **COMPLETE** (2026-03-06)
- ✅ **Content Security Policy:** Implement CSP headers on backend (SEC-003). **COMPLETE** (2026-03-07)
- **Error Handling:** Add retry logic and fallback UI for dashboard API failures.

### 9.2 Short-Term (Medium Priority)
- ✅ **Rate Limiting:** Implement `django-ratelimit` on auth endpoints (SEC-002). **COMPLETE** (2026-03-02)
- ✅ **CSP Headers:** Configure Content Security Policy (SEC-003). **COMPLETE** (2026-03-07)
- **Frontend Tests:** Expand coverage for hooks and forms (SEC-004).
- **CI/CD:** Automate manual DB initialization workflow in GitHub Actions.
- **Peppol Enhancement:** Implement actual transmission log (currently stub).

### 9.3 Long-Term (Low Priority)
- **InvoiceNow:** Finalize Peppol XML transmission logic.
- **PII Encryption:** Encrypt sensitive data at rest.
- **Mobile Optimization:** Responsive refinements for dashboard.
- **Redis Caching:** Add caching for dashboard data (5-minute TTL).

---

## 10. Conclusion

LedgerSG represents a mature, security-conscious platform balancing regulatory compliance with modern engineering practices. The **SQL-First** design ensures data integrity, while the **Service Layer** ensures maintainability. 

Your role is to protect this integrity. Every line of code you commit must uphold the **Meticulous Approach**. Do not rush. Validate deeply. Ensure that every feature not only works but is secure, compliant, and aesthetically aligned with the "Illuminated Carbon" vision.

---

Added a comprehensive Troubleshooting section to API_CLI_Usage_Guide.md covering:
- UUID Formatting: Django URL converter already provides UUID objects, don't double-convert
- Decimal Precision: Strings with 4 decimals required, helper function included
- CORS Errors: Backend handles OPTIONS without auth via CORSJWTAuthentication
- 403 Forbidden: Check org_id, RLS context, and membership status
- 500 Errors: Exception logging via wrap_response decorator

# Documentation Created ✅
- UUID_PATTERNS_GUIDE.md - Comprehensive guide covering:
  - Django URL converter behavior
  - Common mistakes and fixes
  - Safe conversion patterns
  - Testing and migration checklist
  - Error message explanations
Files Modified
File
tests/integration/test_auth_api.py
apps/coa/views.py
UUID_PATTERNS_GUIDE.md
Key Lessons
1. Django URL converters automatically convert <uuid:org_id> to UUID objects
2. Don't double-convert - calling UUID() on a UUID object fails
3. Query params still need conversion: UUID(request.query_params.get("id"))
4. LSP errors are type checker warnings, not runtime errors
Testing Commands
# Verify RLS tests
pytest tests/middleware/test_rls_context.py -v --reuse-db --no-migrations

## 2026-11-21 P0 Remediation — New Patterns & Lessons

### Transaction-Scoped RLS (C-03 pattern — CRITICAL for any middleware touching session variables)
`SET LOCAL` is transaction-scoped. Under `ATOMIC_REQUESTS`, the request transaction opens
strictly INSIDE the view, after middleware runs. Any middleware that needs session variables
(RLS or audit) must open `transaction.atomic()` itself and call `get_response()` inside it —
Django's `make_view_atomic` then nests as a savepoint. Verified by
`tests/security/test_rls_transaction_isolation.py` (TransactionTestCase = production semantics;
pytest-django's wrapping transactions MASK this failure mode in TestCase tests).

### wrap_response Contract (C-04)
Typed exceptions (ValidationError/ResourceNotFound/DuplicateResource) map to 400/404/409.
UNEXPECTED exceptions must PROPAGATE — converting them to a 500 Response inside
ATOMIC_REQUESTS commits partial multi-step financial state. The rollback is worth more than
a pretty error body.

### Void = Reversal Entry (C-02)
`DocumentService.void_document()` persists `void_reason` (DB CHECK `chk_void_reason`),
uses enum-correct voidable statuses (`PARTIALLY_PAID`, never `PAID_PARTIAL`), and calls the
SINGLE `_reverse_journal_entry` which delegates to `JournalService.void_document_entry()`.
`create_reversal` must set `is_reversed = True` together with `reversed_by` (CHECK
`chk_reversal_consistency`), and the reversal date must fall in an OPEN fiscal period.

### GST F5 Box Convention (C-01 — matches schema CHECKs and IRAS)
Box 1/2/3 = supplies (net), Box 4 = 1+2+3, Box 5 = total taxable purchases,
Box 6 = output tax, Box 7 = input tax claimable (only `is_claimable` codes),
Box 8 = 6 − 7, Box 13 = revenue, Box 14 = reverse charge.
Drive ALL box placement from `gst.tax_code.f5_supply_box/f5_purchase_box/f5_tax_box` —
never from literal tax-code strings. Statuses: DRAFT, COMPUTED, REVIEWED, FILED, AMENDED.

### Schema–Model Conformance Gate (M-01)
`tests/invariants/test_schema_conformance.py` introspects `information_schema.columns` and
fails on any model/table drift. SQL-First means the model is a hand-maintained mirror —
this gate is what catches the next drift before production does. Run it after ANY model edit.

### Document Status/Type Vocabulary (M-08)
`doc_status` enum: DRAFT, APPROVED, SENT, PARTIALLY_PAID, PAID, OVERDUE, VOID.
`doc_type` enum: SALES_INVOICE, SALES_CREDIT_NOTE, …, SALES_QUOTE. Never invent literals
(`PAID_PARTIAL`, `INVOICE`) — they raise `invalid input value for enum` / CHECK violations.

### Test Environment Prerequisites
Redis on :6379 is REQUIRED for the suite (middleware membership cache + audit context use
the configured cache). Without it every org-scoped request test fails with
`tenant_context_error` 500s. PG on :5432 with schema v1.0.2 (includes token_blacklist tables §15b).

### Refresh-Token Lifecycle (H-05)
`refresh_access_token()` rotates and blacklists; `logout_user()` blacklists;
`change_password()` revokes ALL outstanding tokens. The blacklist tables are hand-written DDL
in `database_schema.sql` §15b (SQL-First; the simplejwt app's migrations are never run).

## 2026-11-21 P1 Sprint — New Patterns & Lessons (session 3)

### The Fixture Contract: `accepted_at` is Mandatory (A-1)
`TenantContextMiddleware._verify_org_membership` filters on
`accepted_at__isnull=False` — an org membership without `accepted_at` is treated as a
pending invitation and every org-scoped request 403s. ANY test fixture that creates
`UserOrganisation` must set `accepted_at=timezone.now()`. The root `tests/conftest.py`
fixture does this correctly; `tests/test_api_endpoints.py` had shadowed it with a local
copy that omitted it — 25 of the 26 "documented fixture debt" failures were that single
omission. Prefer consuming the root conftest fixtures over redefining them locally.

### Fixture Debt Masks Real Bugs (A-2/A-3/A-4)
Fixing the fixture gate immediately exposed three production defects that had been
hiding behind the 403s: `DocumentSummaryView` (phantom `DOCUMENT_TYPE_CHOICES`,
invalid `PAID_PARTIAL` enum literal, phantom `total` attribute, int/Decimal `.quantize()`
crash on empty sums), CoA `get_trial_balance` (LEFT JOIN on the non-existent
`coa.account_balance` view), and `ValidStatusTransitionsView` (missing `org_id` kwarg).
Lesson: never let a known-failing test population sit — red suites hide real defects.

### Enum Vocabulary Sweep (M-08 discipline)
`PAID_PARTIAL` (invalid) vs `PARTIALLY_PAID` (valid `doc_status` value) appeared in
THREE places (`invoicing/views.py` twice, `contact_service.py` once). When an invalid
literal is found, sweep the whole app for the same string — the same copy-paste mistake
travels in groups. `entity_type` has its own CHECK vocabulary too
(`PRIVATE_LIMITED`, not `pte_ltd`).

### Packaging Completeness (A-6)
Settings-imported packages MUST be declared in `pyproject.toml` (the canonical
manifest): `django_celery_beat` and `django_ratelimit` were imported by INSTALLED_APPS
but undeclared, so the documented `pip install -e ".[dev]"` + `manage.py check` path
failed in a clean venv. Note: `django-celery-beat` 2.8.1 pins Django<6 (downgrades the
venv); 2.9.0 supports Django 6. The root `requirements.txt` is a stale second manifest
(pyproject is canonical — do not add dependencies there).

### Trial Balance Aggregation Pattern (A-3)
There is no `coa.account_balance` view in the schema. Any balance aggregation must
go to `journal.line` joined to `journal.entry` (see `AccountService.get_account_balance`
and the rewritten `get_trial_balance`). The optional `fiscal_year_id` filter maps to
`journal.entry.fiscal_year_id`.

### Env File Hygiene (A-7/A-8)
`.env` and `.env.local` are gitignored; `.env.example` files (backend + web) are the
canonical dev templates and must list every variable the code actually reads. When
adding a `config(...)` call to settings, update `apps/backend/.env.example` in the
same commit.

## 2026-11-21 P2 Sprint — New Patterns & Lessons (session 5)

### Rate Resolution Must Be Date-Aware (H-04/B-3)
`gst.tax_code` stores rate HISTORY as sibling rows (`effective_from`/`effective_to`;
SR: 0.07 → 2022-12-31, 0.08 → 2023, 0.09 → 2024-01-01). Any lookup by code MUST
resolve the row in force on a date: `TaxCodeService.get_tax_code_by_code(org_id,
code, as_of=None)` (org-scoped rows shadow system rows, latest `effective_from`
wins, NULL `effective_to` = open-ended). An unordered `.first()` silently returns
the 2007 row (7%) — verified live before the fix. `add_line` fails closed with a
`ValidationError` when the passed tax code is not effective on
`document.issue_date` (the model field behind the `document_date` column).
F5 returns still resolve at computation date — the period-cut semantics decision
is registered debt (ties into H-02).

### Fail Closed on Compliance Calculations (B-3)
The GST calculate endpoint used to fall back to `Decimal("0.09")` when a code was
unknown — a wrong-rate answer on a compliance endpoint. Unknown or not-in-force
codes now raise `ResourceNotFound` → 404. Rule: on money/tax paths, an explicit
error beats a plausible default. The endpoint accepts `tax_code` (canonical) +
`document_date`; the legacy `tax_code_id` field always held a CODE (never a UUID)
and is kept as a deprecated string alias.

### Phantom-Kwarg View Bugs (B-7)
`TaxCodeListCreateView.post` passed `box_mapping=...` into
`TaxCode.objects.create` — a field that exists on neither the serializer nor the
model — so EVERY custom tax-code create 500'd with `TypeError`. The path was
triple-broken (the calculate view's code branch also crashed on `UUID(org_id)`
re-wrapping and an `UnboundLocalError` on `Decimal`). Lesson: endpoints whose
only tests exercise the "other" branch (rate, not code) rot invisibly — the
tax-code branch had zero coverage while the suite was green. When adding a
serializer field, check the view actually forwards model fields (f5_* now persist).

### Playwright: Green by Default (B-1)
Never declare browser projects the environment does not have — `npm run
test:e2e` failed on 24/30 tests with `Executable doesn't exist` before any
assertion ran. Config now runs chromium only by default; the full 5-project
matrix opts in via `PLAYWRIGHT_PROJECTS=all` (needs `npx playwright install`).
Mobile viewport coverage stays via `setViewportSize` in the responsive tests.
Reporters: `list` + `html` with `open: "never"`.

### Axe Scans Must Wait for Auth Redirects (B-2)
`/` → `/dashboard` → auth guard → `/login` is a redirect CHAIN; scanning right
after `page.goto("/")` can capture the guard's null shell (no landmarks) and
flake. The a11y test now awaits `expect(page).toHaveURL(/\/login/)` before
`.analyze()`. Login page semantics: `<main>` landmark, exactly one `<h1>` (the
brand — `CardTitle` renders `<h3>`, use an explicit h1), and
`text-text-secondary` (#A0A0A0, 7.2:1) instead of `text-text-muted` (#666666,
3.3:1) for small text on carbon backgrounds.

### Runtime-Green Is Not Type-Green (B-5)
Vitest injects `describe`/`beforeEach` at runtime, so 321 passing tests coexisted
with 25 `tsc` errors (jest-style `jest.Mock` typings, un-imported `beforeEach`,
fixture objects missing required schema fields). `npm run typecheck` is now a
first-class gate and `test:all` chains vitest → tsc → playwright. Fixture typing:
use the schema's input-side type (`z.input`, e.g. `BankAccountInputParams`) when
testing zod defaults; construct full payloads when calling mutations typed with
`z.infer` output types.

## 2026-11-21 P3 Sprint — New Patterns & Lessons (session 7)

### Capacity Ceilings Are Schema-Level Contracts (C-1/H-03)
NUMERIC(10,4) capped every monetary value at S$999,999.9999 — below the S$1M
GST registration threshold, the product's own target market could not file an
F5 return. Lesson: for a financial schema, the INTEGER DIGITS of the money
type are a business-model decision, not a formatting detail. The conformance
gate now asserts DecimalField max_digits/decimal_places against
information_schema numeric_precision/numeric_scale — it caught the
pre-existing JournalLine.exchange_rate over-declaration (model said 19,6;
column is 12,6) on its first run. Schema is truth: align the model DOWN, and
never trust a model that over-declares.

### Generated Columns Block Their Inputs' Migration (§16)
`ALTER TABLE invoicing.document ALTER COLUMN total_amount TYPE …` fails with
`cannot alter type of a column used by a generated column` because amount_due
is GENERATED ALWAYS AS (total_amount - amount_paid) STORED. The migration
sequence is drop generated → alter inputs → re-add generated with the identical
expression — verified inside a transaction and rolled back BEFORE writing the
migration. Ship the in-place block with an idempotent guard (count remaining
10,4 columns; skip when zero) so re-runs are no-ops.

### Dead Hooks Signal Unfinished Wiring (D-1)
`useCreateInvoice` was fully implemented and 100% dead — zero importers — while
the form's onSubmit was a console.log stub. When a hook exists with no caller,
grep for its intended caller before writing a new one; the "TODO: Milestone 4"
comment in the form was the only pointer. The fix pattern: a PURE payload
adapter (`lib/invoice-submit.ts`, unit-testable without React) that maps form
state to the backend contract and drops computed preview fields (the server
recalculates authoritatively; the local invoice_number is display-only —
document_sequence owns numbering).

### One Auth Path for Everything (D-2)
The PDF hook built its own fetch with `localStorage.getItem("accessToken")` —
a second token reader that violated the zero-JWT-exposure mandate and was
broken anyway (the token lives in the api-client's module memory; storage was
never written → `Bearer null`). Refactor: extract fetchWithAuth (fetch +
401-refresh-retry) and build BOTH the JSON helpers and api.blob() on it. Any
new transport that needs auth goes through the client, never around it.

### Backend-Dependent E2E: Gate, Don't Break (D-5)
The default `npm run test:e2e` must stay green on a fresh clone with no
backend — specs that need one read E2E_API_URL and `test.skip(!apiUrl, reason)`
(philosophy inherited from PLAYWRIGHT_PROJECTS=all). `npm run test:e2e:full`
sets it. Sessions are memory-only (backend returns tokens in the body, sets no
cookie), so authed specs must walk the REAL user path with client-side
navigations only: UI login → dashboard → sidebar Link → page — a page.goto
after login drops the session. Native form validation is real in headless
chromium: an 8-char minLength silently blocks a short-password submit (no
event fires, no error shows) — check input constraints before debugging
"nothing happens". And the login rate limit (10/min per IP) accumulates across
dev iterations: flush the Redis cache when a full e2e run fails only on login.

### Radix Selects in jsdom Need Pointer-Capture Mocks
`target.hasPointerCapture is not a function` aborts Select option rendering
mid-interaction and masks real assertions. The setup now polyfills
hasPointerCapture/setPointerCapture/releasePointerCapture/scrollIntoView on
Element.prototype. Clicking options still races jsdom pointer-events — drive
selection via keyboard (`{ArrowDown}{Enter}`) in component tests, and prefer
`findAllByText` (Radix renders the selected label in the trigger AND the list).

## 2026-11-21 P4 Sprint — New Patterns & Lessons (session 9)

### The Three-Link Defect Chain (E-1)
"Sessions don't survive reloads" was three independent, mutually-compensating
defects: (1) the backend returned the token pair in the body and set NO
cookie — while the api-client header comment claimed "HttpOnly cookie" had
existed all along; (2) the frontend discarded the refresh token (login stored
access only); (3) `fetchWithAuth` gated the refresh on `&& accessToken`, so
even with a cookie backend the cold-reload retry could never fire. Lesson: a
comment describing nonexistent behavior is a defect detector — audit every
comment claim against the code it describes; and when a symptom spans
layers, hunt ALL links before fixing one (fixing link 3 alone would have
changed nothing). Acceptance test: a full `page.reload()` that stays on
`/dashboard` — not a passing unit test, the real browser event
(`e2e/session.spec.ts`).

### Evidence-Gated Refresh (E-1 refinement)
Refreshing on EVERY 401 — the "obvious" first fix — turned an anonymous
failure (bad login credentials) into a pointless refresh POST: it flooded
the refresh endpoint's rate limit (20/min per IP, structurally exceeded by
the e2e suite) AND the refresh-failure path (`window.location.href =
"/login"`) swallowed the login form's own error behind a hard redirect. The
e2e run caught what the unit tests blessed. Correct design: attempt the
refresh ONLY with evidence a session exists — an in-memory access token OR
the backend's non-secret, JS-readable `session_hint` marker cookie
(deliberately NOT HttpOnly, path=/; the HttpOnly refresh token stays
invisible to JavaScript). Dead evidence must be expired server-side (failed
cookie-refresh, logout, password change) or the browser keeps retrying a
dead session on every boot. Lesson: an auth client's 401 handler is a
state machine, not a reflex — write the anonymous-state test before the
expiry test.

### Settings-Driven Rate Knobs (rates)
django-ratelimit resolves `rate="module.callable"` dotted paths lazily per
request — decorator literals are NOT the only option. Production defaults
moved to `LOGIN_RATELIMIT_IP/USER` (identical 10/min + 30/min); only the
development settings raise the IP budget (60/min) because `test:e2e:full`
legitimately issues ~11 logins per run. The guardrail was never weakened —
only the local budget moved. Lesson: when a test suite structurally exceeds
a rate limit, make the limit a settings knob and document WHY the dev
value differs; never silence or disable the guard.

### Long-Lived Dev Servers in a Reaped Sandbox
The sandbox reaper kills detached background servers BETWEEN tool
invocations (silently — logs end mid-request with no traceback). Symptom:
a server that answered a health probe inside one command is gone by the
next. Countermeasure: run the whole e2e/screenshot session inside ONE
invocation — start backend + wait for readiness, let playwright's
`webServer` own the frontend, run, tear down in a trap. Also beware the
stale-survivor inverse: a `--noreload` dev server from a previous session
can still hold the port and serve OLD code (cookies missing, features
absent) — check `ss -ltnp` for the PID's start time and restart on
config/code drift before debugging the app.

### jsdom Cookie State Leaks Between Tests
`document.cookie` persists across tests within a vitest file — a hint
cookie set for one test silently flips the evidence gate for later
anonymous-state tests. Set the marker inside the test (or its beforeEach)
and CLEAR it in an afterEach with an expired-dated deletion — same hygiene
as token state, one tier lower in the stack.

## Session 11 Lessons (2026-11-21 — P5 Truth Restoration)

### Untracked Is Not Safe: git add -A Re-Tracks Ignored Files
The P1 sprint `git rm --cached`'d the env files; the P4 sprint's
`git add -A` re-committed them because a MODIFIED file that is already
tracked gets staged regardless of .gitignore (ignore rules only apply to
untracked files). The audit caught it. Countermeasures: (a) after any
`git add -A`, run `git ls-files | rg '\.env|\.pyc|dist/|\.bak'` as a gate;
(b) `git stash` + `stash pop` silently UNSTAGES staged deletions of
still-on-disk files (pop without --index restores everything to the
worktree) — re-stage and re-verify before committing; (c) commit
mechanical untracks in the SAME command block that stages them.

### ID-Type Seam Bugs Hide Between Layers
`transmit_peppol_invoice_task(log_id, org_id)` called
`transmit_invoice(invoice_id, ...)` — both UUIDs, both strings, no type
error, no test: the auto-transmit path could NEVER succeed and left the
pre-created log PENDING forever. When two layers exchange opaque ids,
each side must name its parameters for the ROW it means
(`transmission_log_id` vs `invoice_id`) and the seam method should
re-fetch the row it owns. Unit tests that mock the service and assert
`assert_called_once_with(log_id, org_id)` merely encode the bug — test
the SEAM's observable effect (the log row's final status), not the mock's
call shape.

### Compliance Paths Fail Closed — Including GL Resolution
Broad `.first()` over `Q(account_type="ASSET")` posted output tax to
2200 Accrued Expenses and could land AR on a header account. The fix
(exact code → name → sub-type, ValidationError otherwise) follows the
P2 lesson #17 (never guess a rate) generalized to accounts. The test
fixture itself carried the wrong account map (2200 named "GST Output
Tax") — when a domain constant is wrong in code, sweep the FIXTURES too.

### Fixtures Can Mask Generated-Column Semantics
`transmitted_at` is `auto_now_add` — a test that passes an explicit value
on create() gets it silently discarded (the row stamps NOW). Use
`queryset.update()` to bypass auto timestamps when you need historical
times. Same class as the phantom-attribute anti-pattern: what the ORM
accepts and what the DB does are different contracts.

### Cache Invalidation Is Part of the Mutation Contract
A 5-minute dashboard cache with an `invalidate_dashboard_cache` method
that has ZERO production call sites is a stale-data bug dressed as a
feature. Every mutation service that changes dashboard-visible state now
calls the invalidator (local import, exception-guarded so a cache hiccup
can never fail the mutation). When you add a cache, grep for the
invalidation call sites in the same commit.

## 2026-11-22 P7 Sprint — New Patterns & Lessons (session 14)

### The Wrong Settings Key Is a Silent Dead Integration (F-19)
`REST_FRAMEWORK["DEFAULT_EXCEPTION_HANDLER"]` is not a DRF setting — the key is
`EXCEPTION_HANDLER` (not namespaced under DEFAULT_*). The custom exception
handler therefore NEVER ran: every LedgerSGException that wrap_response
re-raises (UnauthorizedOrgAccess, GST calculation, Peppol transmission)
surfaced as an unhandled 500 instead of its mapped status code. The tell: an
in-view permission raise produced 500s while middleware-raised ones produced
403s. Gate integrations by their resolved value, not the settings dict
(`tests/security/test_settings_gates.py::test_custom_exception_handler_is_active`).

### Permission Literals Come From the Gated Vocabulary (F-2)
The status-transition view checked `elif new_status == "VOIDED"` — the enum
value is VOID — so the CanVoidInvoices branch was dead code and ANY org member
could void ANY document through `/status/`, bypassing the guarded `/void/`
endpoint. Fix pattern: `ChoiceField(choices=Model.STATUS_CHOICES)` (wrong
literals become 400s) + a per-target-status permission map + payment-derived
statuses (PAID/PARTIALLY_PAID) refused outright on generic endpoints — the
allocation service owns them.

### Advertised Serializer Fields Must Survive Receipt (F-3)
The org-create serializer declared `address` — the Organisation model has no
such field — so POSTing it (a field the API itself advertised) crashed with a
TypeError 500. The PATCH twin was the P6/F-10 fix; always sweep BOTH paths of
a serializer pair.

### Error Envelopes Are Contracts (F-7)
The api-client read `errorData.message || errorData.detail` — the backend
envelope is `{"error": {"code", "message", "details"}}` and DRF field errors
are `{"field": ["msg"]}`. Neither key existed, so every business-rule failure
surfaced as "Request failed: Bad Request" — which is exactly what hid the
always-broken Void button (F-1: the page sent `reason: ""` and every void
400'd). Parse the real shape and test the parser against both shapes.

### Shadowed URL Modules Keep 404-ing Routes Alive (F-4)
`apps/core/urls.py` (module) is shadowed by `apps/core/urls/` (package) — the
three fiscal routes lived only in the dead module, so the frontend's calls
404'd. The same class bit set-default-org in P2 (NEW-3). When a route 404s,
check WHICH urls file actually resolves before adding routes to the wrong one.

### Dead Hooks: Wire or Delete, Never Leave Both (F-13)
`useInvoicePDF` and `useSendInvoiceNow`/`useInvoiceNowStatus` sat fully
implemented with zero importers beside REAL backends (P3/D-2, P5/C-2) — now
wired as actions on the invoice detail page. The mock-era edit route and the
stale `lib/server/api-client.ts` were deleted truthfully (the edit route would
have created a duplicate contact + invoice if reached by URL). Every sprint:
grep zero-importer hooks and decide wire-vs-delete explicitly.

### Query Params Are Untrusted Input Too (F-11)
Malformed `date_from`/UUID/int query params raised raw ValueError/
InvalidOperation -> 500 at every audited list endpoint, and banking's
tolerance probe silently DEFAULTED garbage via a bare `except:`. Shared
helpers (`common.query_params.parse_*_param`) map them to clean 400s with the
param name in the message.

## 2026-11-22 P8 Sprint — New Patterns & Lessons (session 16)

### Copy a Permission Pattern Only After Listing the View's Verbs (G-1)
The P7/F-10 `get_permissions()` pattern (gate PATCH, keep GET member-
readable) was applied to `GSTRegistrationView` — which has no PATCH: its
mutations are POST/DELETE. Class-level `CanManageOrg` was removed, and any
member could register/deregister the org for GST. Before transplanting a
hardening pattern, enumerate the target view's mutating verbs.

### The Advertised Map and the Enforced Set Must Be One Contract (G-3)
`STATUS_TRANSITIONS` (served to clients) advertised DRAFT/PAID/OVERDUE→VOID
while `void_document` accepted only APPROVED/SENT/PARTIALLY_PAID. An
OVERDUE invoice could be voided through NO endpoint; DRAFT/PAID users saw
a Void button that always 400'd. The accepted set now equals the
advertised one, PAID is refused with credit-note guidance, and payment
allocations must be released before any void (no orphaned allocation rows).

### A Serializer Field Is a Promise (G-6)
`InvoiceSendSerializer` validated `cc`/`bcc`/`message` while the email
task received only `to` — the frontend actively sent `message` and it was
silently dropped. Fields either deliver end-to-end or leave the contract.

### The Schema Seed Is the Source of Truth for Sequences (Q-3)
Python-hardcoded prefixes (QUO, PINV) drifted from the seeded
`core.document_sequence` (QT-, BILL-). Align Python to the schema; issued
numbers are stored values and unaffected.

### Phantom-Field Assignment Fails Silently (Q-1)
`quote.converted_to_id = invoice.id` set a transient attribute that
`save()` discarded — the conversion link never reached the DB. Persist
through the real FK (`related_document`) and regression-test via
`refresh_from_db`.

### Report Aggregates Need Every Account (R-4)
P&L/BS aggregate via `account_type_ref__code`, but `create_account` never
set the FK — an org's own revenue account was invisible to its statements.
New accounts link the coarse FK through `GROUP_TO_COARSE_TYPE` (the
groups' `category` field is too coarse: COS's category is EXPENSE).

## 2026-11-22 P9 Sprint — New Patterns & Lessons (session 18)

### The Wire Contract Lives in Three Places (B-4 follow-up)
The bank-account dialog's unit test passed, the zod schema validated, and
the live POST still 400'd: the payload sent `paynow_type: null` and the
ModelSerializer rejected null while the DB column is nullable (the CHECK
allows NULL or UEN/MOBILE/NRIC — "" violates it). Pin the exact payload
in the unit test AND keep a live e2e that posts it; "null vs omitted vs
empty" is decided by the schema, not by the serializer's default.

### A Structural List Default Can Hide Filtered Rows (C-4 follow-up)
`list_accounts` defaulted to top-level-only (`parent__isnull=True`) even
with an `account_type` query — and the seeded bank accounts are CHILDREN
of the 1000 header, so the dialog's GL picker was empty while every test
passed (fixtures were top-level). When a filter narrows by type or flag,
lift the structural default; test against the SEEDED shape.

### Writer Specs Need Serial Execution (the live gate)
`fullyParallel: true` raced the banking workflow's three chained tests
against each other and against the reader specs on one shared dev DB.
Chains get `test.describe.configure({ mode: "serial" })`; runs that
mutate shared state get `--workers=1`. Overlay dialogs collide with the
page behind them in strict mode — scope locators to the overlay.

### Locator Semantics (the small print)
`get_by_role(name)` matches substrings, but "Add Account" is NOT a
substring of "Add Bank Account" — either-branch locators need a regex
alternation. And the payment sequence emitted `RCP-` where the seed table
suggested `REC-` for PAYMENT_RECEIVED: assert on values read from the
system, never on prefixes assumed from config.

### Orphaned Dev Servers Serve Stale Code (the debugging trap)
Killing the npm wrapper leaves `next-server` holding port 3000; a stale
Django runserver kept serving the pre-fix serializer while the "fix
didn't work" was being debugged. Teardown pkills the process tree, and
the first debugging step for a failed fix is verifying the port serves
the changed code.

### The e2e Phase Is a Finding Source, Not Just a Gate
Three production defects surfaced only in the live runs: the null-PayNow
contract break (mocked tests passed), the deep-link tab default
(PaymentsTab reads params it never sees — the tab never mounted), and the
is_bank children invisibility. Budget for e2e iterations; treat each
failure as a lead-verify-then-fix cycle, not as flake.

## 2026-11-23 P10 Sprint — New Patterns & Lessons (session 20)

### A Mount-Time Session Check Must Know Which Pages Are Public (H-2 follow-up)
The auth-provider's `checkSession` runs on every page, including public
ones — and treated the anonymous 401 an unauthenticated visitor gets from
/auth/me like session expiry: clearAuth + redirect to /login. The
registration form only ever worked by winning that race (the e2e click
landed mid-navigation, "element detached"). Redirect guards need the
public-route exemption list as explicit as the loop guard (/login) already
was.

### A Rate-Limit Block Must Not Masquerade As An Authorization Failure (LG-2)
django-ratelimit's `Ratelimited` is a bare `PermissionDenied` subclass; on
a DRF view it fell through the fallback handler as 403 "You do not have
permission to perform this action." Clients cannot distinguish throttling
from authz — and the frontend api-client treats 403 as an auth failure and
bounces to /login mid-spec. Map it in `custom_exception_handler` to the
documented 429 contract (code, retry_after, Retry-After header). When you
raise a rate budget, remember EVERY knob: the login IP budget was raised in
P4 and the refresh IP budget in P6, but the per-user login budget was
missed and blocked the grown suite's tail.

### Settings Modules Must Copy-On-Write Their Base Structures (LG-4)
`development.py` did `INSTALLED_APPS += [...]` and `MIDDLEWARE.insert(...)` —
in-place mutations of the module-level lists `from .base import *` shares.
Importing development.py into ANY process running other settings (a test
asserting its knobs) injected debug_toolbar into the live app registry
mid-run and crashed middleware loading — a 79-test cascade that looked like
everything and was one file. The file already documented the rule for
REST_FRAMEWORK ("Copy-on-write: never mutate the shared base dict") — the
rule applies to every shared structure.

### Serializer-Guarded Endpoints Need The Guard On Every Path (LG-5)
`core.organisation.uen` is UNIQUE at the DB level, but only the CREATE
serializer validated it — the detail PATCH is a raw request.data allowlist
(no serializer at all) and the settings PATCH passes no instance. A taken
UEN was an IntegrityError 500 on all three paths. When a constraint guard
exists, enumerate every writer path (including raw allowlists) and share
the check (`ensure_uen_available(uen, exclude_org=…)`).

### Verify Raw Bytes Before Declaring Corruption (M-11 correction)
The "corrupted CI trigger" (`branches: ain]`) was a tool-DISPLAY artifact:
the output layer eats the byte sequence `[m` when rendering text. The file
on disk was always intact (`od -c` ground truth at both commits). Before
acting on "corruption" seen through a tool, check the raw bytes; and when a
finding turns out to be an artifact, correct the record explicitly (the
corrective commit) rather than leaving the false history in place.

### e2e Specs Must Not Depend On Fixture Names From Other Eras (LG-6)
The banking statement spec filtered on "Marina" — a P9-era fixture name
that silently depended on the dev-DB bootstrap's customer naming; it broke
the moment P10's bootstrap named a customer differently. Specs against a
persistent dev DB must generate run-unique data (timestamps in
descriptions/references) and assert on values read from the system, and
duplicate-looking headings (a shell breadcrumb h2 next to each page's h1)
belong to ONE heading per page — demote the decorative one to aria-hidden.

## 2026-11-23 P12 Sprint — New Patterns & Lessons (session 25)

### A "Suspicious" Computed Style Gets A Rule Trace Before A Bug Claim
The mobile-nav toggle read `display:flex` while wearing `md:hidden` +
`inline-flex` — looks like a Tailwind v4 cascade defect. The matched-rule
trace (walk `document.styleSheets`, keep rules whose selector the element
matches and that set `display`) showed only `.inline-flex` and the
media-gated `.md\:hidden` — and `display:flex` is the CORRECT CSS
blockification of an inline-level child of a flex container (the header).
Trace the cascade before claiming a framework bug; also verify the setup
class first (this repo: `@import "tailwindcss"` + `@theme`, no legacy
config — the #1 v4 failure mode).

### An Open Mobile Menu Owes The Overlay Contract (A-1)
The §9.4 mandatory set (skills/nextjs16-tailwind4): Escape closes, focus
traps inside, body scroll locks, focus returns to the trigger. The shipped
floor: a document keydown listener mounted while open (Escape + Tab wrap
handling), a `useEffect` on the open flag locking `body.style.overflow`
with cleanup, a prev-state ref returning focus to the toggle, and focus
moved into the sidebar on open. Every behavior shipped with its failing
test first (6 RED → 7 GREEN) plus gated e2e specs — the live re-verification
confirmed all four behaviors in the real browser.

### Lint Parity On Touched Files Silently Drifts The Whole Tree (A-3)
The documented register said "47 no-explicit-any findings"; the truthful
whole-tree state was 79 (36 any + 30 unused-vars + 13 react-hooks-v7
classes). Parity checks on touched files catch NEW debt but hide ACCUMULATED
debt — measure the full count every sprint, clear the mechanical classes
(30 unused imports/vars, a dead `mounted` gate, a `catch (error)` with an
unused binding, an in-render tooltip component definition, a type-only
const object), and re-register the honest remainder (45 post-P12).

### Playwright Accessible-Name Matching Is Substring (A-2 spec lesson)
`getByRole('link', { name: 'Ledger' })` resolved to TWO elements — the
Ledger nav link AND the logo ("L LEDGERSG" contains "LEDGER") — and the
strict-mode violation read exactly like an app bug (click "did nothing").
Scope to the landmark and use `exact: true` when a nav item's name is a
substring of another element's accessible name; the error context yaml
names both matches — read it before diagnosing the app.

## 2026-11-23 P11 Sprint — New Patterns & Lessons (session 23)

### A Document-Type Branch In The Posting Engine Must Be Verified PER TYPE (C-1)
`post_invoice` served SALES_INVOICE and SALES_CREDIT_NOTE identically — a
credit note DEBITED the customer's AR instead of crediting it, and the F5
computation counted quotes as supplies while ignoring credit notes. The
books overstated receivables and GST on every credit note since the posting
engine shipped. TDD direction assertions belong PER document type (every
journal line's debit/credit side), and statutory computation must net the
contra documents. The live gate proved it at the ledger level: invoice
AR-debit 2725.00 vs credit note AR-CREDIT 817.50, F5 Box 1 = 3500.00 with
credit notes netting.

### An Edit Dialog Prefills From The Payload Its Save Writes (H-1 + M-3/M-4)
The contacts dialog prefilled from the LIST row's serializer — uen,
peppol_id, gst_reg_number and address rendered BLANK, and an unconditional
eight-field save erased the stored values with a success toast (Peppol ID
loss breaks InvoiceNow). The dialog now prefills from the DETAIL endpoint
(the payload the PATCH actually accepts), `gst_reg_number` is a DECLARED
serializer field (undeclared fields are silently dropped by DRF — the save
reported success and persisted nothing), and the search debounces. The
regression test round-trips: open → prefill assertions → save → API re-read.

### Panel Keys Must Match The Backend Contract Byte-For-Before (H-2 + M-1)
The F5 boxes panel read idealized `box1` keys while the serializer sends
`box1_std_rated_supplies` — every box rendered "—" because the lookup
matched nothing. Key lists get PASTED from a real API response, never
written from memory, and the live e2e asserts a monetary value renders
(catches the whole class). Same class: the deadlines endpoint's envelope
and the REVIEWED deadline filter — contract tests on BOTH sides of a wire.

### One Knob Per Behavior; Production Imports Only What Production Installs (C-2 + H-5)
Two crashes from the same disease: production's CACHES declared
`django_redis` (a dev extra never in the production dependency set — the
first cache touch crashed the boot) while debug_toolbar had TWO gates
(INSTALLED_APPS keyed on DEBUG_TOOLBAR, urls.py on DEBUG — the unreachable
quadrant DEBUG=true+DEBUG_TOOLBAR=false raised ImportError). Production
settings are now booted by a settings-gate test that imports the module
and round-trips the cache; every behavior has exactly one gate.

### Silence Assertions Scope To The Actor; e2e Fixtures Self-Create (live gate)
The failed-login audit test asserted NO LOGIN rows anywhere — the live
gate's legitimate demo-user logins into the SHARED dev DB broke it (scope
to the test's user, matching the positive test). The register throttle's
hardcoded 5/hour literal 429'd the self-serve e2e spec on the 6th full-suite
re-run — the P4/P6 knob pattern (settings knob + dev budget + posture gate)
applies to EVERY throttle. The banking payment spec consumed its own
fixture (the previous run settled the invoice) — specs that consume their
fixture create their own via idempotent ensure* helpers.

### Compute From The Raw Value, Never The Display String (H-4 + M-7 + L-2)
The dashboard chart fed `parseFloat("SGD 315.00")` → NaN → 0 while the GST
payable card was hardcoded to 0.00 — and six sites rendered "S$ SGD x.xx"
double prefixes. The API ships both the raw value and a `*_display`
string; anything that COMPUTES reads the raw one (the GST payable is
re-sourced from the F5 computation — single statutory truth), and the DOM
renders single-prefix display strings.

## 2026-11-24 P13 Sprint — New Patterns & Lessons (session 27)

### The DRF Exception Handler Is Inside The Transaction (B-1 — the C-04 closure)
`wrap_response`'s careful re-raise was nullified ONE LAYER UP: the custom
DRF exception handler's 500 fallback returned a normal `Response`, DRF's
dispatch accepted it, and Django's ATOMIC_REQUESTS wrapper saw a
"successful" request → partial writes COMMITTED. Fix: `transaction.set_rollback(True)`
before returning the 500 envelope (guarded by `in_atomic_block`). Lesson:
a typed-exception contract must be audited at EVERY layer the exception
can be caught — the handler is the last catch before the transaction
boundary, and it is inside the request transaction.

### Rounding Quantum Bugs Hide Behind Round Fixtures (B-2)
`Decimal(f"0.{('0' * rounding)}1")` built `0.001` for rounding=2 — one
decimal place too fine — yet every existing GST test passed because the
fixtures used round amounts (100.00 × 0.09 = 9.000 at BOTH quanta).
`Decimal(1).scaleb(-rounding)` is the correct unit. Lesson: statutory
rounding gates need SUB-UNIT fixtures (100.05, 100.06) or they verify
nothing; the same applies to tolerance gates (see B-13: the service
tolerance 0.001 vs the DB trigger's 0.0001 — test at the boundary).

### Value-Masked Mutation: Settings Copy-On-Write Gates Must Assert Identity (B-7)
The first B-7 test compared VALUES (base's DB name before/after importing
development) and PASSED — a `.env` file resolved both sides to the same
string, masking the shared-dict mutation. Assert OBJECT IDENTITY
(`dev.DATABASES is not base.DATABASES` and the inner dicts too): value
comparisons can be masked by config resolution; identity cannot.

### Middleware Headers Override next.config Headers (H-1 — the silent CSP defeat)
Next.js applies `next.config.ts headers()` and then the middleware sets
its own on the response — for the same header key, MIDDLEWARE WINS. The
repo shipped two definitions; the looser one (unconditional
`'unsafe-eval' 'unsafe-inline'`, Vercel origins) silently defeated the
P11/M-15 env-aware hardening in production while every unit test passed
(the table was correct — the SERVED header wasn't). Fix: ONE source of
truth (delete the middleware; port its unique headers into
`next.config.ts`); gate the header table with a unit test that stubs
NODE_ENV, and verify the SERVED headers live. Deleting the middleware
also retired the Next 16 middleware→proxy deprecation warning.

### Off-Canvas ≠ Unfocusable (H-2 — the inverse P12 lesson)
P12 hardened the OPEN menu; the audit then found the CLOSED drawer
still keyboard-focusable — `transform` moves an element off-screen but
NOT out of the tab order or the a11y tree (~10 invisible focusables
before the header at 375px; WCAG 2.4.3/2.4.7). Fix:
`invisible md:visible` on the closed state plus
`transition-[transform,visibility]` (visibility is discretely-animatable:
closing stays visible through the slide-out, opening flips visible
immediately). Lesson: test BOTH states of every overlay; and a nice
proof artifact — a role locator CANNOT resolve the hidden link (a11y
tree exclusion), so the e2e spec switched to a CSS locator for the
closed-state assertion.

### Z-Index Stacking Is A Layout Fact jsdom Cannot See (M-1)
The overlay (z-40) painted ABOVE the header (z-30): the X toggle was
blurred and unclickable while the menu was open, and NO unit test could
catch it (jsdom has no layout/hit-testing) — only the overlay's own
onClick-close masked it. Fix: header z-50 (DOM order after the aside
paints it above z-40) + an e2e hit-target assertion
(`document.elementFromPoint` at the toggle's center resolves to the
toggle's button). Lesson: pointer-target bugs need real-browser
elementFromPoint probes; add one for every z-index fix.

### Mutation Retries Are Double-Submission Hazards (M-3)
`mutations: { retry: 1 }` re-fires failed POSTs — including 4xx on
non-idempotent payment endpoints. A network timeout after the server
processed a payment re-sends it. Fix: `retry: 0` for mutations (React
Query's default); idempotency keys belong on the backend if retry-on-
mutation is ever needed.

### Per-Glob Coverage Thresholds Make Tier Claims Enforceable (M-4)
The vitest header claimed "lib/gst-engine.ts: 100%" but nothing enforced
it, and the whole-suite ratchet averaged over 57 excluded files. Vitest 4
glob-keyed thresholds (`"src/lib/**": {…}` at the measured floor) turn
the tier claim into a gate. Lesson: set the glob ratchet at the MEASURED
floor (never aspirational), then bump.

### The Lint Debt Parity Lesson, Applied To A Debt Class (W-3)
P12 measured whole-tree drift (79 vs the documented 47); P13 cleared the
remaining 36 `no-explicit-any` — 35 were copy-paste test-cast debt
fixable with the `as unknown as ReturnType<typeof hook>` pattern already
proven in-file, and exactly ONE was production code needing the real
type. Lesson: classify a debt class before fixing it — most of a debt
class is usually mechanical, and the mechanical fix pattern often already
exists in the same file.

### Environment Lesson: Daemonized Dev Stack Survives Tool-Call Boundaries
The sandbox kills descendant processes at tool-call end, but TRUE daemons
(pg_ctl, redis --daemonize) survive. A ~60-line double-fork daemonizer
(os.fork + setsid + fork + exec with stdio to a log) gives `runserver`
and `next dev` the same survival — the one-call constraint of earlier
sessions no longer forces servers+audit into a single call. Next dev
needs a manual restart for next.config.ts changes (HMR covers source
only).


## 2026-11-26 P15 Sprint — New Patterns & Lessons (session 30)

### A Partially-Committed Sprint Is a Tree-Corruption Vector (R-0)
The interrupted session-29 committed its P14 work to wrong paths: the real
Payment MODEL file was overwritten with the payment SERIALIZER (a circular
import killed `manage.py check`), while the C-1/C-2/H-05b fixes sat
stranded at `apps/backend/` root where no import could reach them. Lesson:
when a session is interrupted mid-commit, the NEXT session must first
verify the tree boots before building anything on it — `manage.py check`
is the cheapest possible corruption probe, and `git show <commit>~1:<path>`
is the ground truth for what a file should contain. Repair = restore the
destroyed file from the parent commit + relocate the stranded fixes (diff
first — port the FIX BLOCKS into the canonical files, do not adopt
wholesale rewrites that diverged from canonical).

### Never-Run RED Suites Carry Their Own Bugs (R-0.7)
The P14 test files had never executed (the backend could not boot). Five
test-side defects surfaced only at first run: a DRF-vs-LedgerSG
ValidationError import mismatch, a fixture that created a duplicate fiscal
year (UNIQUE violation), approve-path tests that skipped the state
machine, posting fixtures without document lines, and a cursor-spy that
reursed when Django used the cursor outside a with-block. Lesson: a RED
suite written blind is a HYPOTHESIS batch — diagnose every failure as
either a genuine implementation gap (write the fix) or a test-side bug
(fix the test), and never treat the batch as uniformly correct.

### RLS Completion Must Account for the Pre-Context Reads (§17c)
Enabling RLS on `core.role` with org-scoped-only SELECT broke EVERY
org-scoped request: the middleware attaches `request.org_role` BEFORE the
org context is set — the role row vanished behind the policy and every
permission gate saw an empty role. Lesson: enumerate every pre-context
read path (login, org-list, the membership+role attach) before choosing
policy predicates; NULL-context SELECT on the membership/role tables is
the documented tradeoff (the app-layer membership checks remain the gate).

### lxml Parser Flags Are Write-Only (X-1)
`etree.XMLParser(resolve_entities=False, ...)` accepts the flags but the
parser object exposes NONE of them for reading — a config gate that
asserts `parser.resolve_entities is False` fails on a missing attribute.
Ship the policy as a module-level constant the parser is built from and
gate THAT (single source of truth).

### The M-Form GST Number Has Two Documented Lengths (M-1)
The OECD TIN guide specifies ASGD = ANNNNNNNC (9 chars — M + 7 digits +
check letter), while real IRAS-issued numbers on company documents are
M + 8 digits + check letter (10 chars, e.g. M90356174N). Accept both
(`^M\d{7,8}[A-Z]$`); inventing a checksum remains the registered P16
decision. Lesson: when authoritative sources disagree on a format's
length, accept the union unless one form is provably dead — a validator
that rejects real numbers is worse than one that accepts both.

### npm audit fix --omit=dev PRunes the Dev Tree (H-8 follow-up)
Running `npm audit fix --omit=dev` removed vitest/playwright from
node_modules (the flag filters what gets INSTALLED, not just what gets
AUDITED). The fix: run the audit fix, then a plain `npm install` to
restore devDependencies — verify with the dev bins before running gates.

### A Dup-Definition Serializer Is the F811 Tell (M-4)
Adding a "new" InvoiceLineCreateSerializer without checking for an
existing one created a silent shadow (the second definition wins — the
P5/A-6 anti-pattern in class form). The lint warning (F811) caught it
before it shipped a behavior change to the line-add endpoint. Lesson:
grep for the class name before defining a serializer; lint parity on
touched files is a functional gate, not a style gate.


## 2026-11-26 P16 Sprint — New Patterns & Lessons (session 32)

### A Static Production CSP Can Kill Hydration Silently (FE-C1 — the Critical)
The production branch shipped `script-src 'self'` while EVERY prerendered
page carried non-nonced inline bootstrap scripts (`<script id="_R_">`, the
`self.__next_f.push(...)` flight payloads) — browsers blocked them and the
shipped production app was inert server HTML. No test could catch it: the
whole suite runs against `next dev` (whose CSP allows unsafe-inline), so
the production CSP branch had ZERO coverage. Lessons: (a) a security
posture that breaks the app in the untested mode needs a smoke test IN
that mode — `scripts/prod-csp-smoke.js` builds standalone, boots it and
asserts nonce + hydration + zero violations; (b) the nonce mechanism
requires DYNAMIC rendering (the root layout opts into force-dynamic — the
per-request cost is a thin shell for a login-gated dashboard); (c) keep
the CSP in ONE place (proxy.ts + lib/csp.ts) — the P13/H-1 override trap
applies to any second source.

### A From-Scratch Middleware List Is a Drift Bomb (BE-H1)
`config/settings/service.py` rebuilt MIDDLEWARE by hand "for performance"
and silently dropped TenantContextMiddleware + AuditContextMiddleware +
CSP + WhiteNoise — the Docker/script API path would have served every
org-scoped request with no org context (403s, RLS NULL) and no audit
attribution. Derive from base (`MIDDLEWARE = list(base.MIDDLEWARE)`) and
gate EVERY HTTP-serving settings module on the four entries (a
parametrised settings-gate test).

### The Fix That Missed Its Wire Twin (BE-H2)
The P14 instalment fix landed in the SERVICE and the embedded-path
serializer, but the dedicated `POST /payments/{id}/allocate/` endpoint's
own serializer kept the stale APPROVED-only literal — the contract tests
called the service directly and never exercised the wire. When fixing a
contract, enumerate every entry point that enforces it (service,
embedded serializer, dedicated serializer, view) — and test through the
wire, not just the service.

### Query-Key Conventions Are Type Systems (FE-H1)
The dashboard page keyed its query `["dashboard", orgId]` while every
mutation invalidated `[orgId, "dashboard"]` — TanStack prefix matching
requires the key to START with the prefix, so all 10 invalidations were
silent no-ops. The correct hook existed the whole time with zero
importers. Lesson: assert the key convention at the consumption site (a
render test that reads the QueryCache), and grep for zero-importer hooks
that already encode the right contract.

### Closures Capture The List They Were Built With (FE-H2)
`useCreateOrganisation.onSuccess` ran `refreshOrganisations()` then
`switchOrg(org.id)` — but the `switchOrg` in the closure held the
PRE-creation organisations list (empty for a fresh registrant), so the
lookup guard silently skipped the selection AND the persist. State
updates do not rebind variables in already-running closures. Lesson:
mutation callbacks that depend on post-mutation state need an API that
takes the id directly (selectOrgById), not one that re-reads state.

### The Frontend Must Not Be Stricter Than The Backend (FE-H3)
The frontend UEN regex accepted only 2 of the 3 ACRA formats while the
backend validator accepted all three — an LLP customer failed invoice
validation for a number the backend itself considers valid. Mirror the
backend's vocabulary in the shared frontend schema, and delete dead
duplicates of validators (a second `isValidUEN` carried the same wrong
regex with zero importers).

### money() Must Reject Non-Finite (BE-M2)
`Decimal("NaN")` parses cleanly and `quantize()` propagates NaN without
raising — a NaN box override could be FILED into the statutory record
through the `{k: Decimal(str(v))}` parse. Every decimal seam needs an
`is_finite()` gate (and the gate belongs in `money()` itself, plus at the
parse sites that bypass it).

### Small Honesty Fixes Ride Together (the L-batch)
The payment-void reversal date is `timezone.localdate()` (UTC dates
diverge 00:00–07:59 SGT); releasing an InvoiceNow-sent document's last
allocation restores SENT (evidence-based, not blanket APPROVED — the
email-only residual is registered); the CSV latin-1 fallback must read
bytes ONCE (a re-read of a consumed stream returns b"" and "successfully"
imports 0 rows); a docstring that overstates wiring (period_lock) is a
defect in the next auditor's model of the system — fix it in the same
commit as the truth.


## 2026-11-27 P21 Sprint — New Patterns & Lessons (session 42)

### The Bare Array Was The Envelope Debt In Miniature
`/auth/organisations/` returned a raw JSON array while every sibling
list spoke `{results, count}` — the frontend org-selector, the e2e
helpers, and the bootstrap script each carried their own dual-shape
fallback. Unifying to `{results, count}` (reports keep `{data: {...}}`:
*lists → results, reports → data*) deleted three fallbacks and made the
pagination prerequisite real. Lesson: an envelope inconsistency
multiplies consumers that must "handle both" — each fallback is a small
lie that survives the unification and then becomes dead code.

### on_commit Is The Only Honest Cache-Invalidation Point
Deleting a cache key INSIDE the open transaction re-seeds the stale
value in the delete→commit window (a concurrent read re-populates from
the still-pre-commit DB; the value then survives to TTL).
`transaction.on_commit` is the correct hook — and it fires immediately
in autocommit contexts, so non-transactional callers keep working. The
pytest probe: `django_capture_on_commit_callbacks(execute=False)` +
assert the spy was NOT called inside the block, then execute the
captured callbacks and assert it fired. (Gotcha the first probe hit:
the `patch` context must WRAP the capture — exiting the with-block
undoes the spy before the callbacks execute.)

### A Dead Evidence Column Is A Dead Branch
`invoicenow_sent_at` existed in the schema and model, was read by the
void/unallocate restore ("SENT" if stamped else "APPROVED") — and was
written by NOTHING. The branch was untestable dead code. Stamping it
on the DELIVERED transmission (one `.update()` with an `isnull=True`
filter — stamp-once, no status write) resurrected the designed behavior
without touching the transition map.

### The Vacuous-Assert Trap, Envelope Edition
`test_rls_isolation.py` read `response.data.get("data", [])` against
the accounts list — which returns `{results}`. The fallback produced
`[]` and the "other org's account is not visible" assertion ALWAYS
passed, even if isolation broke. When an envelope changes, grep the
tests for the OLD key with a default — a `.get(old_key, default)`
assert is a test that verifies nothing.

### Keyboard Reachability: sr-only, Not display:none
The CSV import's `<input type="file" className="hidden">` removed the
input from the tab order AND the a11y tree — the visible label was the
only affordance and it wasn't focusable. `sr-only` keeps the input
focusable + labelled (Enter/Space opens the picker natively) while the
label's click target still works. The e2e masked the bug
(`setInputFiles` bypasses the UI) — a DOM-attribute probe
(className + label association) is the honest unit contract.


## 2026-11-27 P23 Sprint — New Patterns & Lessons (session 44)

### A Functional Contract Can Hide A Dead Animation
Thirteen consecutive mobile-nav settlements asserted the functional
contract (state, visibility, focus, scroll-lock, overlay, Escape) — all
green, and all blind to the drawer's 300ms slide never interpolating:
Tailwind v4 animates `translate-x-*` through the STANDALONE `translate`
CSS property, and the drawer's `transition-[transform,visibility]`
omitted it (the same Trap 5(b) family as the P18 animate-in bug — the
utility compiles, the consumer just never references it). The probe
gap: nobody asserted the property the engine actually animates. Lesson:
an animation contract needs its own gate — pin the compiled
`transition-property` token in a unit test AND the computed
`transitionProperty` in a real browser (the e2e spec), or a future
class edit silently re-drops the property with every suite green. The
compile proof (`npx @tailwindcss/cli`) is the one-command ground truth
for "does this utility compile to what I think it compiles to".

### The dev-tier advisory that IS worth a controlled bump
`npm audit` reported 2 criticals in vitest 4.0.18 — dev-tier, so the
P22B decision was defer-everything. But the fix release (4.1.12) sat
inside the existing caret range (a minor bump), and the full gate
matrix was runnable in-session: probe the bump `--no-save`, run the
whole suite, then commit the pin only if green. That closed both
criticals with re-verified evidence — the distinction that matters is
NOT dev-tier vs production, it's "fix available inside the declared
range + gates runnable" vs "needs major bumps". The remaining 17
findings (typescript-eslint/vite/undici chains) are the second kind —
still deferred, now with the boundary drawn.

### The Role Password Is Test-Visible Environment State
Running `ALTER ROLE ledgersg_app PASSWORD …` for an rls_smoke setup
broke two RLS tests on the next pytest run — the tests hardcode the
schema's documented dev default (`CHANGE_ME_IN_PRODUCTION`) exactly as
the schema comments promise. The failure looked like a code
regression (it appeared right after a code change elsewhere) but was
pure environment state. Lesson: on a red suite, FIRST inventory what
environment state changed since the last green run; role passwords and
other DB-level state are invisible to `git status`. And when a probe
changes role state, restore it before the next gate run.

## 2026-11-27 P24 Sprint — New Patterns & Lessons (session 45)

### The Page Identity Must Live In The queryKey
Adding `offset` to a paginated fetch WITHOUT adding it to the TanStack
queryKey makes every page resolve the FIRST page's cache — the table
silently shows the wrong rows with no error anywhere (the exact
silent-wrong-data class). The behavioral pin: render two different
offsets under one QueryClient and assert BOTH URLs were fetched and the
page-2 data differs from page-1. Query-key conventions are type
systems (the P16/FE-H1 lesson, now with a second concrete instance).

### An Additive Envelope Beats A Flipped Default
Pagination could have shipped as a capped DEFAULT (every list capped at
N rows) — one line per view. It would also have changed the contract
for every existing consumer at once: the e2e specs, the bootstrap
script, rls_smoke, five frontend hooks. The additive shape — `limit`
absent → the response byte-identical `{results, count}`; `limit`
present → `{results, count, next, previous}` with count as the TOTAL —
cost one extra branch per view and broke nothing (the full matrix
re-ran green, zero consumer changes). Flip the default only after
every consumer passes an explicit limit.

### Pagination Requires A Deterministic Total Order
`order_by("name")` (contacts) and `order_by(-payment_date, -created_at)`
(payments) carry no unique final key — Postgres tie order is not stable
across EXECUTIONS, so a page boundary can skip or duplicate a tied row
(two same-name contacts, two same-instant payments). Every paginated
surface needs a total order: the schema's UNIQUE keys already carry
the ledger/entries/documents (`(org_id, entry_number)` + line_number;
`(org_id, document_number)`); the tiebreaker fix appends `id`. The
pin: create two same-name rows, page limit=1 across the set, assert
no skip and no duplicate.

### A Settings String Can Point At A Class Nobody Runs
`config/settings/base.py` declared `DEFAULT_PAGINATION_CLASS:
"common.pagination.StandardPagination"` — a module the repo never had.
It survived every boot because DRF's pagination check short-circuits
on `PAGE_SIZE`... until `PAGE_SIZE: 50` also appeared, making the check
import the class path at every system check. The latent crash surfaced
only when a real `common/pagination.py` landed WITHOUT the class (the
first restart after the edit). Lesson: string-referenced settings are
load-bearing contracts — when you CREATE a module a settings path
points at, grep the settings for its name first, and boot the server
after module surgery, not just the test suite (pytest never ran the
check).

### Restart The --noreload Backends After Backend Code Changes
The dev servers run with `--noreload` (the daemonize pattern) — code
changes do NOT reach them. The live-probe/e2e loop will silently test
yesterday's code (the first pagination e2e run failed against the
old backend that ignored `limit`). After any backend edit: restart
both instances (:8000 + the :8001 RLS one) before a live gate.

## 2026-11-28 P25 Sprint — New Patterns & Lessons (session 48)

### A Spec's Substrate Claim Is A Contract — Pin It In The Bootstrap
The P24 ledger e2e spec documented "the demo substrate posts 36+ journal
lines (the §9 bootstrap)" — but that claim only held on a DB whose
volume had ACCUMULATED across prior sessions' e2e runs; a fresh host
bootstrapped 6 lines and the spec failed (40P/1F/1S vs the documented
42/42). Worse, the bootstrap's own invoice/credit-note steps had been
silently broken since P14/M-4 made `tax_code_id` required — the POSTs
failed behind `|| true` guards and printed "invoice OK ()" with an
empty id, masked for months by the specs being self-sufficient. Lesson:
when a spec depends on substrate volume or shape, the bootstrap is part
of the contract — a `test.skip` that silently passes on a thin
substrate hides the dependency until a volume-hungry spec exposes it.
And a bootstrap step that can fail MUST fail loudly (print the response
body, exit 1) — an idempotency guard that reuses what exists is not
evidence that creation ever worked. The proof belongs in the sprint:
drop the DB, run the bootstrap ONCE, run the suite FIRST-run, count the
skips.

### Parse The Range, Not Just The Type
`parse_int_param` validated that an offset was a well-formed
non-negative integer — but `?offset=99999999999999999999` parses fine
and detonates at the SQL layer (`DataError: bigint out of range` → an
untyped 500 on the ledger, while the Python-sliced envelope views
quietly returned an empty page). A "garbage param" is anything the
STORE cannot round-trip, not just what the parser cannot read: a
bigint-backed param needs the int8 bound at the parse layer. The
`min_value`/`max_value` pair is now symmetric (the upper mirror landed
a sprint after the lower — asymmetries in validation helpers are where
the next 500 lives).

### Silent-Ignore Is A Contract Hole Too
A well-formed `offset` without a `limit` was parsed, then discarded —
every view returned the FULL unpaginated set with the offset unused,
while `?offset=abc` correctly 400'd. The module's own philosophy
("explicit beats silent clamping") was contradicted by its own code
path. When a parameter is meaningless without its pair, say so with
the typed 400 — but verify the blast radius first: grep every consumer
(e2e, bootstrap, smoke scripts, hooks) for the orphan shape before
making it an error, and document the rule in the API guide with a
version bump.

### Test The Observable Transport, Not The Mocked Hook
The org-switch offset-reset test could not be written against a module
mock of `useLedger` — a React render that is DISCARDED still calls the
mock synchronously, so the mock records calls that never commit a
fetch. The honest pin mocks only the api-client TRANSPORT and runs the
real TanStack hook under a real QueryClient: the recorded URLs are
exactly what hit the network. Bonus finding: the "stale fetch" the fix
targeted never actually fired on React 19 + TanStack 5.90 (notifyManager
batching suppresses it — the old useEffect code was accidentally safe).
Empiricism downgraded the finding from "bug" to "hardening" — and the
render-time reset (the React prev-state pattern) makes the guarantee
explicit instead of timing-emergent. Write the real-hook test BEFORE
concluding a timing-interior bug exists.

## 2026-11-28 P30 Sprint — New Patterns & Lessons (session 57)

### A Star Import Can Be A Contract — Suppress With Rationale, Never Convert
The Django split-settings idiom (`from .base import *` in
development/production/testing.py) is a PASS-THROUGH CONTRACT: the star
is the mechanism that flows every base setting — and every FUTURE base
addition — into the derived modules. Ruff's F403/F405 flags it, and the
"clean" fix (explicit imports) would silently DROP future base
additions: the exact drift class this repo registers as a lesson. The
honest fix is `[tool.ruff.lint.per-file-ignores]` with the rationale in
a comment at the config — ONE documented place, not 29 scattered
noqa sites. When a linter flags an idiom, ask what the idiom is FOR
before removing it; the flag describes the mechanism, not the intent.

### The Hidden-Fix Tier Deserves Line-Level Review
Ruff's safe/unsafe fix split earned its keep on the whitespace batch:
378 W291/W293 findings, of which 96 were "hidden" (unsafe) because
they sat INSIDE docstrings — where whitespace is string content, not
code style. The batch applied the safe 282 first, then reviewed the
hidden 96 line-by-line (`git diff` + the docstring-context check)
before the `--unsafe-fixes` apply. Blind-fixing the whole class would
have rewritten string bytes sight-unseen. The rule: `--fix` for the
safe tier, `git diff` review for the hidden tier, and never
`--unsafe-fixes` as a first move on a class you haven't sampled.

### An Edit Tool Can Break A Makefile — Verify Tab-Sensitive Formats Byte-Level
A mid-sprint Makefile edit came back with every recipe tab normalised
to spaces (make: "missing separator") — the edit layer's display
form silently replaced the byte that make's grammar requires. The same
class as the P10 "corrupted YAML" scare: verify surprising failures
byte-level (`cat -A`) BEFORE remediating, and for tab-sensitive formats
(Makefiles, some YAML) apply edits through a scripted write that
asserts the byte survived. Also: a make target name cannot contain a
colon (`lint:mechanical` parses as a target pattern) — hyphenate.

## 2026-11-28 P29 Sprint — New Patterns & Lessons (session 55)

### A Detail Page Costs One Detail Per Line — Audit The Get-Seam, Not Just The Lists
The P28 sprint closed the LIST-surface cost class and the audit
stopped there — the DETAIL surfaces carried the same disease at a
different seam: three `get_*` service methods returned a plain
`.objects.get(...)` while the serializers walked FKs per line (the
invoice detail paid 2 queries per line; a 5-line detail = 14 queries).
The tell: any serializer field with `source="fk.field"` is a walk
UNLESS the queryset that produced the row carried the
select_related/prefetch_related. The sweep is mechanical — grep the
serializers for nested `source=` access, then check the service get
the view called. The fix belongs at the SERVICE seam (uniform, one
test per service, every serialising consumer benefits incl. the PDF
context), never per-view: per-view optimisation is how the drift class
re-enters. And pin it with the query-count gate, not the response —
the bytes are identical at any query count, which is exactly why no
existing test could see the cost.

### The Per-Row Walk Hides Behind A Correct Response — Count Queries By Table Anchor
The detail N+1 was invisible to every contract test because each
per-line walk returns the RIGHT bytes. The pin that bites:
`CaptureQueriesContext` + a table anchor (`coa"."account`), asserting
an upper bound INDEPENDENT of the line count. Two design notes from
the RED runs: (a) with select_related the JOIN puts the anchor table
INSIDE the main query, so "queries touching the anchor" counts 1 both
before (the walk) and after (the join) for FIXED related rows — the
distinguishable assertion for those is that the MAIN query carries
the JOIN (read the SQL, don't just count); (b) for per-LINE walks the
count IS the signal (3 lines → 3 walks on the base code, 1 joined
fetch after). Pick the assertion shape by whether the walk multiplies
per row or is a fixed extra.

### A Tier Set Is A Blind-Spot Generator — Re-Enumerate The Source Tree When Tiering
The P20 sprint added per-glob coverage tiers for lib/hooks/app/
components/providers and MISSED src/shared — the shared
money-formatting primitives sat gated only by the whole-suite floor
for nine sprints. The same sprint pattern repeated at the TIER level:
once a tier set exists, new directories are born outside it silently.
The lesson: whenever a tiered gate ships, enumerate the ACTUAL source
tree against the tier set in the same commit (a two-line `ls src/`
diff), and re-check it whenever a new src/ subtree lands. A tier
nobody adds is a tier nobody gates.

## 2026-11-28 P28 Sprint — New Patterns & Lessons (session 53)

### A Paginated Response Is Not A Paginated Query — Pin The SQL, Not Just The Envelope
The P24 sprint shipped the `?limit=&offset=` envelope and called the
lists paginated — but four of the surfaces fetched the ENTIRE filtered
set into Python and sliced the list in the view (`len()` for the
count). The response was correct at every size; the cost was quadratic
in org size and invisible to every envelope-level test (the bytes are
identical whether you fetch 20 rows or 20,000). The gate that pins it
is `CaptureQueriesContext`: assert the SELECT carries the REQUESTED
`LIMIT n` and that a `COUNT(*)` ran. Correctness tests pin the
contract; query-level tests pin the cost. When a fix's value is
performance, its regression test must read the query log — an
envelope assertion cannot fail on a full-table fetch.

### A Ratchet Nobody Bumps Is A Rubber Stamp
Seven consecutive sprint reports (P21–P27) each recorded "the coverage
floor RAISED to <measured value>" — and the config still held the P20
thresholds. The gate passed every time (it sat 2+ points below the
truth), so nothing forced the discrepancy to surface. The lesson: a
ratchet's value is the WRITE, not the read — the sprint that raises
the measured floor must also raise the configured floor in the same
commit, or the mechanism silently degrades into a pass-through. Audit
the ratchet whenever a report claims a raise: `grep` the config for
the claimed numbers.

### Verify The Dev/Prod Split Before A Dependency Sprint
"17 findings, 7 high" sounds like an incident; the split (`npm audit
--omit=dev` → 0) says none of them can touch production. The dry-run
then showed every fix was an in-range semver bump. Three checks
(dev-only paths, the dry-run diff, the full gate matrix after) turned
a scary audit into a 10-minute mechanical closure with zero risk
transfer. Run all three before any dependency work; never `--force`
when the in-range set already resolves.

## 2026-11-28 P27 Sprint — New Patterns & Lessons (session 52)

### A Page Reset Belongs To The VALUE CHANGE, Never The Timer
The P26 "batch the reset into the debounce tick" lesson was half right:
it fixed the double-fire but put `setOffset(0)` in the timer BODY —
which runs on the effect's MOUNT-run too (search never changed; the
reset fires anyway ~300ms after mount, doubled under React StrictMode).
A user paginating inside that window had the click silently reverted to
the cached page 1 — no refetch, no feedback. The lesson: a state reset
that means "the input VALUE changed" must be gated on the value actually
changing (compare against the last committed value — inside the timer
callback, an event, never during render where the react-hooks/refs rule
forbids ref access). The mount-run of any keyed effect is a render you
did not ask for; anything unconditional in it runs against a user who
has not acted.

### A Race Proven By Trace Is A Bug Even When Isolation Passes
The full-run e2e failed 3× at the same assertion while the isolated
re-run passed — the lazy read is "flaky, retry". The Playwright trace
settled it in minutes: the click WAS dispatched, the page-2 request
fired and answered 200, then the failure snapshot showed the page back
at "Showing 1–20" with NO third network request — the cache-served
revert signature. When a test passes in isolation and fails in the full
run: pull the trace, read the network log, and diff what the UI shows
against what the transport saw. "Flaky" is a hypothesis, not a
diagnosis.

### A Module Mock Cannot Observe A Cache-Served Revert
The P26 page tests mock the list hook — and a mocked hook cannot exhibit
cache behaviour. When the defect IS the cache (a queryKey reverting to
a cached entry), only the REAL hook under a REAL QueryClient shows it,
and only the rendered page-math summary (not URL counting) catches the
revert (no refetch happens — that is the bug). The real-hook
transport-mock pattern (the P25 ledger-org-switch spec) is the right
tool for state-machine contracts; the module-mock pattern remains right
for render-shape contracts. Pick the mock by what the defect touches.

### The Absent-Prop Default Needs A Stable Identity
`filters = {}` in a destructured default creates a FRESH object every
render — harmless until a render-time identity compare keys on it, at
which point it is an infinite re-render loop ("Too many re-renders",
found by the existing suite the moment the reset landed). The fix is a
module-level `NO_FILTERS = {}` constant as the default value. Any
component that compares a prop by identity must give that prop's
absent-case default a stable, shared identity.

## 2026-11-28 P26 Sprint — New Patterns & Lessons (session 50)

### The Page Identity Lives In The QueryKey — Every Paginated Hook, Not Just The Ledger
The P24 cache-paging trap (a page change resolving the previous page
from cache) was fixed on `useLedger` and then NOT carried to the next
surfaces — the invoices/contacts/payments/transactions hooks all gained
page params this sprint, and each one needed the SAME pin: `limit`/
`offset` ride the query string AND the queryKey (two pages = two cache
entries). The trap is per-hook, not per-app: any hook that pages without
the key identity silently serves stale pages the moment a second
consumer pages the same list. The corollary: the pin is a test, not a
comment — the "two renders, two fetches" spec (only the transport
mocked) proves the key identity better than any code review.

### An Offset Reset In Its Own Effect Double-Fires The Query
Resetting the page offset in a `useEffect` keyed on the debounced search
double-counted the hook call: React may render once more before bailing
out of a same-value setState that originates in an effect, and each
render calls the (mocked) hook again — the "one search per burst" test
caught it ('acme' fired twice). The fix batches the reset INTO the state
transition that causes it: the debounce timeout sets both
`setDebouncedSearch(v)` and `setOffset(0)` in one tick (one render), and
the filter buttons reset the offset in their own click handler. A state
reset that accompanies another state change belongs in the same
setState call site, never in a watching effect.

### A Self-Sufficient Spec Beats A Substrate Claim
The P25 lesson (a spec's substrate claim must be pinned in the
bootstrap) has a stronger form: make the spec stock its own
preconditions through the public API. The P26 invoices-pagination spec
counts the org's invoices and creates small DRAFT fodder only while
count ≤ 20 — idempotent across runs, zero journal lines (the F5 boxes
and dashboard stay untouched), and no bootstrap contract to drift. The
fresh-DB proof then verifies the SELF-SUFFICIENCY rather than a
documented dependency. Reserve bootstrap-pinned substrate for shapes
the specs cannot create themselves (posted journal history, fiscal
periods); prefer self-stocking for volume.

### Return The Envelope From List Hooks — Unwrapping Is A Data Lie
`useContacts` returned `response.results` — the count, next and previous
were discarded at the hook boundary, so no consumer could ever render a
truthful total, and pagination was structurally impossible (the page
would have had to re-fetch outside the hook). When a backend contract
carries an envelope, the hook returns the envelope; consumers unwrap at
the point of use (`data?.results ?? []`). The breaking-change cost was
bounded because a consumer sweep preceded the change (exactly two
callers); an un-enumerated hook-shape change is where regressions hide.

### An Implicit __context__ Is Not A Chain — Make The Translation Explicit
B904's 66 sites all "worked" — Python's implicit `__context__` captured
the original exception inside every except block. But implicit context
renders as "During handling of the above exception, another exception
occurred" — the wording of an ACCIDENT, not a translation — and it is
an implementation detail of WHERE the raise sits: any refactor that
moves the raise out of the except block silently drops the chain. The
P31 contract: `from exc` by default (the cause preserved as `__cause__`,
stable across refactors, the constraint name visible in race
translations), `from None` ONLY where the raised message already embeds
the original error's own string (`f"...: {e}"` — the suppressed context
is pure duplication). The response bytes never change — the pinning
lives at the exception object level (`__cause__` isinstance /
`__suppress_context__`), a truth no HTTP-contract test can see.

### A Tests-Tree F401 Sweep Must Check The Import-Is-The-Side-Effect Class
Extending the P30 mechanical closure from production to tests/ was not
a blind re-run: test files import for SIDE EFFECTS more often than
production modules (fixture registration via import, conftest helpers,
settings patching). The P31 review enumerated every one of the 66
tests-tree F401s by name — all models/stdlib/test-helpers, zero
factory-or-registration modules — so the safe `--fix` was justified,
and the full 1034-test suite (not a sample) proved it. The lesson
generalises the P30 __init__.py re-export review: before autofixing
F401 in ANY new tree, classify the imported names by whether the
import itself is the behaviour; when in doubt, the suite is the
arbiter, not the linter.

### An Incomplete Builtin-Shadow Rename Binds To The Builtin — Silently
The P32 A001 rename (`credits` → `credit_total` in journal_service's
trial balance) was applied to the local bindings but one dict VALUE
still read `str(credits)`. No NameError fired — `credits` resolved to
Python's BUILTIN easter-egg object (the `credits()` about-text), whose
str() landed in the API payload and blew the downstream Decimal()
parse with ConversionSyntax. The rename of a builtin-shadowing name
must be COMPLETE (grep every use in the function, not just the
bindings ruff flagged), and the failure mode is a DATA corruption
disguised as a parse error, never a crash at the rename site. The
full suite — not the linter's clean bill — is the arbiter; the three
trial-balance tests caught it within one run.

### A Cross-Module Fixture Import Is A Missing Conftest — Close It Architecturally
The 26 F811s were all one pattern: `payment_fixture` defined in a
sibling test module, imported by 7 files purely so pytest could
resolve it, with every consuming test's PARAMETER then shadowing the
import. The suppression temptation (26 noqas) would have hidden the
real defect — the fixture's availability depended on an implementation
detail of another test file. The conftest placement is pytest's own
resolution model: the fixture moved verbatim to
tests/integration/conftest.py, the 7 import blocks were DELETED (simpler
files), and a NEW spec pins the contract by using the fixture with NO
import — RED on the base tree (fixture not found), GREEN after the
move. When a lint class traces back to a workaround for missing
infrastructure, fix the infrastructure; the findings close as a side
effect.

## 2026-11-28 P33 Sprint — New Patterns & Lessons (session 64)

### A Fixture At The Default Value Masks A Hardcode At The Same Value
The Peppol generator hardcoded `currencyID="SGD"` on all 11 amount
elements while the mapper correctly flowed the document's own currency
into `DocumentCurrencyCode` — and every existing generator test built
its payload with `"currency": "SGD"`. The suite was green, the fixture
was truthful FOR THE DEFAULT, and the defect was invisible: a
USD-denominated invoice would have transmitted UBL whose header said
USD and whose every amount said SGD. The same class as P1/A-2
(fixture debt masks real bugs), sharpened: when a seam has a DEFAULT
value, write at least one spec whose fixture sits at a NON-default
value — the default-valued fixture can never distinguish "the code
reads the value" from "the code hardcodes the default". The P33 specs
pair the non-default probe (USD) with the default-path control (SGD)
so the byte-stability claim is pinned too.

### A Money-Denominated Response Owes Its Currency The Same Truth As Its Amounts
Three surfaces returned real, computed amounts beside a hardcoded
`"currency": "SGD"` (the financial reports ×3, the account balance —
the latter behind a literal TODO). The pattern generalises the P5
dashboard-truth class: any response carrying a monetary amount carries
an IMPLIED denomination, and a hardcoded one is a lie that only
non-default data exposes (a USD-based org's trial balance claimed
SGD). The audit sweep that finds them is mechanical — grep every
`"SGD"`/currency literal outside defaults/validators and ask, per
site, "what does the DATA say?" The Peppol mapper's
`tax_currency: "SGD"` survives that question (IRAS GST is accounted in
SGD regardless of the document currency — the statutory posture);
the amount-level currencyIDs did not.

## 2026-11-28 P34 Sprint — New Patterns & Lessons (session 66)

### Three Stacked Blind Spots On One Path Hide Each Other's Silence
The credit-note Peppol path had THREE tests touching it, and all three
were structurally incapable of seeing the defect: the generator test
only asserted the method EXISTS (`hasattr(XMLGeneratorService,
"generate_credit_note_xml")`), the validation test deliberately did not
assert `is_valid` (its own comment said "validation may have schema
errors but service works"), and the transmission tests MOCKED the
validation service entirely. Individually each looks defensible — an
existence test, a tolerant test, a mocked unit test. Stacked on the one
path they form a complete blind spot: the hollow generator, the wrong
validator wiring and the broken XSD namespace were all invisible. The
lesson: when auditing a path, list EVERY test that touches it and ask
per test "what would this test see if the path were COMPLETELY
broken?" — if the answer is "nothing", the path has no tests, whatever
the count says. The P34 fix strengthens all three layers (the
existence test's file now carries the full-structure + acceptance
gates; the tolerant test now asserts `is_valid=True` with a
lines-carrying fixture; the dispatch is pinned at the seam).

### A Validator The Suite Never Satisfies Is Decorative — Prove It Accepts Its Own Producer
The deeper P34 discovery: the generated INVOICE also failed its own
XSD — the custom single-file schemas declared the cbc/cac children as
LOCAL elements in each root's target namespace (the generator
correctly emits them in the real cbc/cac namespaces) and never
declared the amount attributes at all. No test ever validated the
generator's actual output, so the layer passed CI while rejecting
everything it was supposed to accept — on the real transmission path
every document would have been marked FAILED before reaching the
access point. The lesson generalises the P33 fixture lesson: for every
validator, keep ONE gate that feeds it its own producer's real output
and asserts acceptance (`test_X_validator_accepts_generated_Y`). A
validator only ever seeing hand-built fixtures (or nothing) is a
rubber stamp; the producer-validator round-trip gate is the cheap
permanent proof that the two ends of the seam agree.

### A Validation Stack Is Only As Truthful As Its Topmost WIRED Layer
The P35 finding, one layer above the P34 one: the Schematron
business-rule layer had been decorative end to end — the `.sch`
artefact declared the wrong XML namespace (a `dml` typo of `dsdl`:
unparseable by ANY ISO-Schematron implementation) and an unsupported
`queryBinding="xslt2"` (lxml ships only the XSLT 1.0 skeleton); the
`_validate_schematron` placeholder was never CALLED by either validate
method (`schematron_errors` was a constant `[]` in every result); and
the one test on the axis was `assert hasattr(...) or True` — vacuous
by construction. The suite was green while a USD document carrying
one SGD-claiming amount validated clean: the P34 work made the XSD
layer real, but the layer ABOVE it (the cross-element truths a
structural schema cannot express) was still nothing. The lesson: when
a validation stack has multiple layers (XSD → Schematron → code-list
checks), verify EACH layer's wiring separately — a real bottom layer
plus a decorative top layer still overstates what was checked. The
cheap probe: hand-craft a document that passes the bottom layer but
violates the top layer's strongest rule, and assert the verdict is
False. If it validates clean, the top layer is wired to nothing. The
P35 fix wires the layer (the five-rule deterministic XPath 1.0 set,
the fail-closed load posture, `is_valid` folding both error lists)
and pins exactly that probe (`test_tampered_currency_id_fails_the_business_rules`).

### Join Consumer Shapes, Don't Assume The Mock's Shape At The Seam
The P35 second finding: `_execute_transmission`'s failure message
was built with `"; ".join(errors)` — the transmission TESTS mocked
the validation service with a list of STRINGS, so the join worked in
the suite; the REAL validator returns a list of DICTS, so the join
raised TypeError the first time a real schema-invalid document hit
the path, and the outer `except` rewrote the intended VALIDATION_ERROR
into an INTERNAL_ERROR carrying the Python error string. The defect
class: a seam where the mock's data shape and the real collaborator's
shape diverge — the suite proves the mock's shape joinable, never the
real one. The lesson: at every seam that formats/serialises a
collaborator's return, keep ONE test that runs the REAL collaborator
through the seam (mock the INPUT, not the collaborator, when the
collaborator is the thing under test), and make the formatter
defensive about shape (dicts → their message values, strings pass
through) — the join should never be the thing that crashes.

### Construction-Truth Is Not Checked-Truth: Validate What The Constructor Guarantees
The P36 headline: the generator computes every total from the DB's
NUMERIC(19,4) Decimals (total_excl = Σ line amounts, gst_total = Σ line
GST, total_incl = total_excl + gst_total, payable = total_incl −
amount_paid), so the arithmetic invariants held BY CONSTRUCTION in every
emitted document — and precisely because they always held, no layer
checked them: the XSD checks structure, the P35 rules check currency
consistency, but a document whose TaxInclusiveAmount was tampered +500
(or whose line amounts were corrupted in transit) validated CLEAN. The
defect class: construction-truth masquerading as validation-truth —
"the numbers are right because we compute them right" leaves the
pipeline blind to everything that happens AFTER construction (a bug in
a future refactor, a tampered payload, a corrupted store). The lesson:
for every invariant the constructor guarantees, decide DELIBERATELY
whether the validation layer re-checks it — the re-check is cheap (the
same values, re-derived from the document itself) and it is the layer
a real counterpart (here: a Peppol access point's EN 16931 BR-CO rules)
adds on top. And when the invariant involves ROUNDING (per-line 2dp
GST), the validation rule must use the SOUND bound — the accumulated
per-line rounding slack (0.005 × line count), never a fixed epsilon
(false-rejects legitimate documents) and never naive equality
(false-rejects the constructor's own output). The P36 fix pins exactly
this: the six-rule BR-CO pattern with the per-line rounding-sound bound,
proven by the tampered-total probes failing with the rules named while
ALL 37 real demo documents pass clean.

### The Currency Sweep Is Not Done Until Every Currency-Bearing Element Is Swept
The P36 second finding: the mapper hardcoded "tax_currency": "SGD" —
a USD document emitted TaxCurrencyCode=SGD beside DocumentCurrencyCode=USD
and currencyID="USD" amounts. P33 swept the AMOUNT elements (11 hardcode
sites) and fixed them; the tax-currency element sat one field over,
outside the sweep's named scope, and — the recurring kicker — the P33
USD test fixture ITSELF carried "SGD" (the default-value-fixture blind
spot the P33 docstring names). The lesson: a truth sweep named after a
class of elements (amounts) must enumerate EVERY element in the same
semantic family (any currency-bearing header), not just the class the
original bug report named — the fixture should be built from the
honest mapper output (or its divergence pinned), so the fixture cannot
mask the very class it tests. The cheap probe: for every hardcoded
3-letter currency literal in the transmission path, grep it and ask
"what does this become on a non-SGD document?" — P36 found exactly one
answer that was still "SGD".

### A Data-Layer Guarantee Is Not A Presentation-Layer Truth
The P37 headline: the service layer has refused a credit note without
related_document_id since P14 — the IRAS rule quoted in its own
docstring ("A credit note must show the number and date of the original
tax invoice") — yet the transmitted XML named no invoice (the live
probe on the real demo credit note measured 0 BillingReference elements,
0 occurrences of the original number) and the PDF showed none. The
defect class: a guarantee enforced at the data layer silently masquer-
ading as a guarantee the DOCUMENT carries — the FK exists, the
validation passes, the receiver cannot match the credit note to the
invoice it corrects. The lesson: for every required relationship the
schema/service enforces, walk the FULL presentation path and ask "where
does this surface?" — every emitted artefact (the XML, the PDF, the
API response) either carries it or there is a gap; and the validation
layer can pin it (BR-SG-07 is sound exactly BECAUSE the service layer
enforces the FK — the rule can never false-reject a document this
system creates). The corollary: when a surface renders a document type,
check the TYPE's own labelling (the raw "SALES_CREDIT_NOTE" enum
leaking as the PDF heading was the same bug wearing a costume).

## 2026-11-28 P38 Sprint — New Patterns & Lessons (session 74)

### A Gate Calibrated When A Path Was Broken Must Be Revisited When The Path Is Fixed
The P38 headline: the send-invoicenow type gate (P9/C-3) refused every
non-SALES_INVOICE document — calibrated when "the transmission path maps
anything non-credit-note to UBL Invoice" (its own test docstring), i.e.
when the credit-note pipeline was HOLLOW. P34 then fixed the pipeline
(the type-aware generator + validator dispatch), P35 added the business
rules, P36 the arithmetic, P37 the reference truth — four sprints of
building a first-class credit-note transmission path that NO workflow
entry point could reach: send_invoicenow refused the type (400), the
approval auto-transmit only fired for invoices, and the UI rendered the
"Send via InvoiceNow" button on APPROVED credit notes (a button that
always 400'd — the advertised-workflow hazard). The defect class: a
guard whose rationale was TRUE at birth, silently outliving the
condition that justified it — and the guard never gets re-audited
because the pipeline tests all pass (they test the layers the guard
blocks, never the guard's own reachability). The lesson: every gate
that cites a defect as its rationale ("the mapping layer renders X as
Y") carries an implicit EXPIRY — when the cited defect is fixed, sweep
for the gates it justified. The cheap probe the P38 audit used: for
every workflow-refusal message, paste it into the UI affordance and ask
"does a surface advertise what this gate refuses?" (the answer here was
the credit-note detail page's own button). The corollary: gates that
must NEVER expire (the quote refusal — a quote rendered as a tax
invoice is wrong regardless of pipeline maturity) are the ones whose
rationale names the TYPE's semantics, not the pipeline's current state;
both classes of gate should say which they are.

### The Celery App That Never Loads In The Web Process (And The Tests That Cannot See It)
The P38 second finding, discovered by the sprint's own live contract
re-verification: `config/__init__.py` was empty — nothing in the backend
tree imported `config.celery`, so in every WSGI process the
`@shared_task`s bound to Celery's DEFAULT app (broker amqp://localhost
via kombu's fallback, eager off). The first REAL `queue_task` dispatch
on a Peppol-configured org 500'd with Connection refused — the pyamqp
transport in the traceback naming the wrong broker outright. The
defect class: process-dependent wiring — the worker found the app
through `celery -A config`'s fallback search (`config.celery.app`), the
web process never did, and the test suite could not tell the
difference because every dispatch-shaped test mocks `.delay` (the mock
erases the app) or uses `.apply()` (eager by definition — the app never
consulted). The masking had two layers: the demo org carried no Peppol
settings (every dispatch path returned early), and the eager-mode
contract the docs describe was true only in processes that had loaded
the app. The lesson: a framework whose canonical wiring lives in the
project package's `__init__` (`from .celery import app as celery_app`)
should have a config-level gate asserting THE PACKAGE IMPORT wires the
app (`celery.current_app.main == "<the-app>"` + the broker + the eager
flag) — the assertion costs three lines, needs no broker, and would
have failed on every host since the file was left empty; and when a
dispatch path is first exercised, exercise it LIVE against a
configured org before calling it delivered (the plan's Phase 3 live
contract re-verification is where this one surfaced — exactly what
that step is for).

## 2026-11-29 P39 Sprint — New Patterns & Lessons (session 76)

### A Deferral's Rationale Is A Claim About The Codebase — Re-Audit It Before Trusting It
The P39 headline: the P38 deferred register had registered "the emailed-PDF
gate for credit notes" with the rationale "deferred because the UI
advertises NO email affordance for credit notes (no broken promise —
unlike the InvoiceNow button of H1)". That rationale was factually
wrong — one browser probe on the demo credit note found the plain Send
button rendering ENABLED (canSend gates on !isQuote + !isDraft +
!isVoid + contact.email — it excludes QUOTES, not credit notes), and
one API probe found the 400. The defect class: a deferral is not a
neutral "later" — its rationale is a factual assertion about the
codebase ("no UI affordance exists"), written by an auditor who checked
one affordance (the InvoiceNow button, the sprint's focus) and assumed
the rest. The sibling affordance on the same page was never probed.
The lesson: when a deferred register item's rationale names a
NEGATIVE ("no affordance", "unreachable", "no consumer"), re-verify the
negative with the cheapest possible probe BEFORE building the next
sprint on it — a deferral rationale that has gone stale silently
converts a "nice-to-have widening" into a standing broken promise.
The corollary: when a sprint widens one gate on a surface, sweep the
SAME surface's sibling gates and sibling affordances in the same pass
(the P38 sweep checked the InvoiceNow button; the P39 sweep of the
email button found the register's own error). And the second corollary:
register rationales should cite WHERE they checked ("the detail page
renders no Send-via-InvoiceNow for X" cites a probe; "no affordance"
cites an assumption).

### The Gate-Ordering Truth: Assertions Behind A Gate Are RED On The Base Tree
The P39 TDD design step surfaced a subtlety worth naming: send_email's
gates fire in order (type → status → recipients), so a test asserting
"DRAFT credit notes are refused NAMING THE STATUS" is RED on the base
tree — not because the status gate is broken, but because the TYPE gate
fires first and its refusal message names the type. The failure output
looks like a message mismatch, not a gate defect. The lesson: when
writing gate-widening specs, run the gate-ordering analysis FIRST (the
P38 plan's own step) and classify each assertion: does it test a gate
the type gate SITS IN FRONT OF? If yes, it is a RED gate on the base
tree (it will only pass once the type gate opens), NOT a control —
mixing the two mislabels the evidence and can hide a genuinely broken
downstream gate behind an expected-RED. The controls are only the
assertions whose gates fire INDEPENDENTLY of the widened one.

## 2026-11-29 P40 Sprint — New Patterns & Lessons (session 79)

### A Surface That No Path Reaches Is A Phantom Surface
The P39 deferred register registered the credit-note UI presentation
semantics as "presentation semantics only, no broken promise" — the
framing assumed operators could reach the credit-note detail page and
merely saw imperfect labels on it. This session's audit found the
deeper truth: NO UI navigation path reached a credit note AT ALL. The
invoices list hardcoded `type=SALES_INVOICE` (the P9/C-2 filter,
correct for its original purpose), the quotes list sends its own
filter, the banking allocation filters to invoices/bills — the
credit-note detail page existed only at a URL nobody could navigate
to, a phantom surface. The lesson: when a register item says
"presentation semantics only", check whether any path reaches the
surface at all before ranking its severity — a truthful page nobody
can find is more broken than an imperfect page everyone can. The
corollary: a type filter that locks a list to ONE document type is a
product decision that silently deletes every other document class
from the UI; when the backend fully supports a class (create, approve,
PDF, email, transmit — P37 through P39 built exactly that for credit
notes), the list surface owes it an entry path. And the second
corollary: the fix for a phantom surface is additive by construction —
a type filter defaulting to the historical lockout keeps every
existing pin green (the default view byte-identical) while opening
the door.

### The Payment State Is A Type-Dependent Vocabulary, Not A Universal One
The credit-note payment-state finding repeated the P39 email-noun
pattern in a new medium: the detail page rendered "Amount Paid /
Amount Due" with the due value in alert red for a document class the
money direction runs BACKWARDS on. A credit note's amount_paid is the
APPLIED credit and its amount_due is the UNAPPLIED remainder — the
same DB columns carrying different domain meanings per document type.
The lesson: financial presentation vocabulary (labels + urgency
styling) must branch on the document type wherever the money
direction does — the invoice path's "Amount Due" red communicates
owed money; on a credit note the identical styling communicates the
exact opposite. The vocabulary source is the domain's own engine
(the allocation service's "allocated"/"outstanding"), not invented
UI words. And the corollary: when widening a serializer for a
reference the presentation layer needs, ship the nested object (the
number + the date the PDF's own IRAS contract names), not the bare
FK — the web detail page cannot render "Original INV-00001" from a
UUID without a second fetch.

## 2026-11-29 P41 Sprint — New Patterns & Lessons (session 82)

### An Affordance Nobody Could Reach Is Audited Only When Someone Reaches It
The P41 headline: the Record Payment CTA had excluded quotes but never
credit notes since the P9/B-3b sprint that built it — and for most of its
life the bug was UNREACHABLE (the credit-note detail page was a phantom
surface until P40 opened the type filter; nobody could click a button on
a page nobody could visit). P40's widening was correct, but it silently
PROMOTED every affordance on the newly-reachable surface from dead code to
live contract: the CTA met real users for the first time wearing an
invoice workflow on a credit-note page — the deep-link prefill carried a
CN allocation the receive-payment form's own allocation list could never
display (it queries type=SALES_INVOICE), so the entry rode the submit
INVISIBLE, and the executed probe proved the chain end to end (the
payment 201'd, the credit note flipped to PAID while the original
invoice stayed un-netted). The lesson: when a sprint opens a surface (an
entry path, a type filter, a permission widening), sweep the surface's
OWN toolbar affordances in the same pass — every button on a
newly-reachable page is a new contract, and the sibling gates the
original sprint forgot (quotes vs credit notes, the recurring
type-vocabulary trap) are exactly where the promoted surface fails. The
cheap probe: for every CTA on a newly-reachable surface, paste the
document type into the workflow the CTA launches and ask "what does THIS
type's journey through that workflow look like?" — here the answer was
an allocation the form never shows.

### The Backend's Model Decision Owns The Gate The UI Cannot Foreclose
The P41 design step: the obvious "complete" fix was a hard type gate in
allocate() refusing non-invoice documents — but the P8 register owns the
credit-note allocation-model decision (a future refund model may
legitimately allocate against credit notes), and a UI-truth sprint has no
business foreclosing a registered product decision. The resolution: the
UI gate (canRecordPayment excludes credit notes) closes 100% of the
UI-reachable paths to the hazard — the deep-link prefill was the ONLY
producer of credit-note allocations in the UI — while the API keeps its
current behavior and the register keeps its decision. The lesson: when a
hazard has a UI affordance layer and a backend model layer, fix the
layer the hazard actually flows through and leave the model decision to
its owner; a gate that forecloses a registered decision is a regression
wearing a fix's costume.

## 2026-11-29 P42 Sprint — New Patterns & Lessons (session 85)

### A Plan's Inline Code Quote Is A Claim, Not Evidence
The P42 headline: the email Send button had rendered ENABLED on every
quote since the P7 sprint that wrote it — while the P39 backend gate
refuses every SALES_QUOTE with a 400 — and the register never caught it
because the P39 PLAN quoted the canSend line WITH a `!isQuote` that
never existed in the source (a transcription error), then reasoned from
the quote: "canSend excludes quotes, not credit notes." The false belief
survived three sprints because the P39 probe only fired the credit-note
dimension — the dimension the (wrongly quoted) line seemed to leave
open. The convert flow made it worse silently: conversion sets the
quote's status to APPROVED (the enum has no CONVERTED value), so every
quote the P41 e2e journey self-stocked carried the enabled
guaranteed-to-400 button. The lesson: when a plan quotes a line of code
as the rationale for NOT probing something, re-read the actual line
before trusting the register — an inline quote is a claim about the
source, and claims get re-verified. The cheap probe this class always
deserves: paste each document type into every toolbar button's backend
workflow and read what comes back.

### The Sibling Button Gets The Same Gate Discipline The Original Got
The P42 audit step: the P8/G-8 sprint fixed canSendInvoiceNow by
tightening it to the backend's exact contract (status === "APPROVED")
— but its EMAIL sibling three buttons over kept the loose
!isDraft && !isVoid gate for 33 sprints, enabled on statuses the
backend refuses (SENT/OVERDUE) and types it refuses (quotes). The
lesson: when a sprint tightens one affordance's gate to a backend
contract, sweep the SIBLING affordances that hit the SAME contract in
the same pass — the backend has one gate; the UI should not carry two
buttons with two different opinions of it. The status set mirrors the
backend exactly (no looser, no tighter): a looser set re-creates the
guaranteed-400; a tighter one forecloses a channel the backend
deliberately opened (PARTIALLY_PAID/PAID are emailable).

## 2026-11-29 P43 Sprint — New Patterns & Lessons (session 87)

### The Route Is Not The Type — The Response Owns Every Data-Bearing Branch
The P43 headline: the document detail's quote branch derived from the
ROUTE variant prop (the P8-era derivation) while its P40 sibling
isCreditNote derived from the response's own document_type — and the
asymmetry re-opened every gate the last three sprints had closed, at
once, through the URL: a quote pasted under /invoices/{id} rendered
INVOICE framing with the Send button ENABLED (the P42 gate — the click
400s), Send-via-InvoiceNow visible (the P38 gate), and the Record
Payment deep-link carrying the QUOTE id — the live probe walked the
P41 invisible-allocation chain end to end (the payment 201'd, the
quote flipped PAID while its converted invoice stayed un-netted). The
mirror direction rendered a DRAFT invoice under /quotes/{id} as a
QUOTATION with a Convert button whose click was a guaranteed 400. The
lesson: when a page serves a type-agnostic resource, every
data-bearing branch derives from the response's own truth — the
route is a navigation hint the user controls via the URL bar, and a
gate keyed on it is a gate keyed on user input. The corollary: when a
newer sprint establishes a derivation pattern (P40's
derive-from-the-response), sweep the codebase for the OLDER siblings
still reading the route/prop — the pre-discipline branches are
exactly where the pattern's hazard class lives on. And the pre-load
exception is real: before the response arrives (loading, guards,
error states) the route noun is the ONLY truth available — the
costume stays route-keyed there by design; the seam is the query
result, not the mount.

## 2026-11-30 P63 Sprint — New Patterns & Lessons (session 146)

### A Gate That Never Runs Anywhere Is Not A Standing Gate — And Installers Must See Both Sides Of Their Own Tree

The P63 findings, both from the session's own live recovery: (a) the
P62 probe — born as "the standing probe" per its own report and
DEPLOYMENT §7, referenced in ci.yml's version comment — was executed
by NO CI job. The exact P59 class one more time: a gate that exists,
is documented as standing, and gates nothing on any push. The
lesson: **"standing" means WIRED — a new gate artifact ships with
its CI step in the same sprint, and the wiring itself gets a probe**
(scripts/p63-probe-gate-wiring.py — a REAL YAML walk, not a grep:
some step's `run` must execute the probe; a comment is not a step).
(b) docs/setup_pg_z.sh's idempotence guard checked only the initdb
BINARY — the fifth recycle kept initdb but dropped the share tree, so
the script skipped the re-extraction and died at server start with a
FATAL pointing at "an incomplete PostgreSQL installation" without
saying what to do. The lesson: **an idempotent installer's skip-guard
must cover the whole surface the later steps depend on, not just the
first binary they invoke** — the guard now requires the share
sentinel too (the exact directory whose loss produced the FATAL), and
the recovery is simply: re-run the script (the extraction is
idempotent). Both fixes GREEN by staged simulation — the wiring by
the probe's RED→GREEN, the installer by moving the sentinel aside and
watching the fixed script re-extract and reach "[pg] ready". The
session also walked BOTH documented recovery shapes back-to-back (the
§3 data-dir repair for pg_notify, then the partial-root shape) — the
two compose; DEPLOYMENT §3 now says so.

## 2026-11-30 P62 Sprint — New Patterns & Lessons (session 144)

### The Guard Must Live Where The Footgun Fires — And Config Reads Have A Directory Walk

The P62 headline: a bare `pytest` (no flags) on any host with
`apps/backend/.env` present DESTROYED the dev database — proven by
execution twice on the fourth-recycle fresh host. Three seams
cooperated: (1) decouple's `AutoConfig` walks up from
`config/settings/` and stops at the FIRST `.env` — the documented dev
file's `DB_NAME=ledgersg_dev` leaked into `config/settings/
testing.py`'s `TEST.NAME`, so pytest-django's target database WAS the
dev database; (2) pytest-django's default (no `--reuse-db`) is
`create_test_db` — DROP DATABASE + recreate empty; (3) without
`--no-migrations` it migrated the empty shell (django_migrations +
django_content_type into `core` — unmanaged models recreate nothing).
The suite had ALSO been silently running against ledgersg_dev for 60+
sessions through seam (1) alone — green only because the dev DB
carries the same schema; the DOCUMENTED contract ("test_ledgersg_dev
is what the pytest suite runs against") was CI-true, locally false.

The lessons: (a) **a config reader with an upward directory walk is a
lateral channel between settings modules** — a variable read "with a
default" in one module inherits whatever the walk finds, silently
retargeting every consumer of that default; a settings module whose
contract is a SPECIFIC database (testing) must read that variable from
the environment ONLY (`os.environ.get`), never from the walk.
(b) **the guard must live where the footgun fires** — "always use
these flags" in prose + a Makefile target does not stop a bare
`pytest`; the canonical flags now live in `pytest.ini` `addopts`
(bare == make test) and the fresh-DB path is the explicit
`--create-db`. (c) **reproduce the documented path before trusting
your own baseline instincts** — the session's first red run was
attributed to a concurrent substrate reset before the real cause (the
invocation itself) was isolated; two hypotheses, then the settings
resolution probe settled it (`{'NAME': 'ledgersg_dev', ...}`). The
probe (`scripts/p62-probe-test-db-contract.py`, 4 scenarios, RED →
5/5) pins the contract; DEPLOYMENT §6 gained the ensurepip venv
prerequisite (the other fresh-host gap hit this session).

## 2026-11-30 P57 Sprint — New Patterns & Lessons (session 132)

### A Gate That Cannot Fail Is Not a Gate

The register carried "the mypy-gate conversation" for 20+ sprints while
the tooling sat installed and configured. The conversation resolved
only when someone RAN it, MEASURED the mass (1894 full-tree / 898
production-scope), and turned it into a policy: a shrink-only ratchet
with a pinned count and a CI step. Three lessons from the build:

1. **Prove the gate fails before trusting it passes.** The probe's S2
   injects a deliberate type error and asserts the ratchet EXITS 1
   naming the growth, then removes it and asserts the pass returns.
   A gate verified only by its green state is a rubber stamp — the
   first proof of any ratchet is its teeth, not its smile.

2. **A cache invalidation must name the reader's universe, not the
   writer's.** The compactor's dashboard-cache delete ran through the
   Django cache of ITS OWN process (the settings' default Redis db 1)
   while the server cached in db 0 (the runserver's REDIS_URL
   convention) — a cross-universe no-op that the recovered hosts
   masked for ten sprints by TTL timing luck. The fresh-empty-Redis
   host exposed it deterministically. The fix sweeps BOTH universes
   with the raw key. The class: any cross-process invalidation must
   be verified against the READER's connection, not assumed from the
   writer's.

3. **The fresh host is the audit's best friend.** A fully-recycled
   sandbox (empty caches, empty Redis, repaired-but-surviving data)
   is a state the standing gates have never seen — and latent
   timing-dependent defects surface exactly there. The recovered-host
   path verifies persistence; the fresh-host path verifies
   cold-start correctness. Both belong in the rotation.

## 2026-11-30 P56 Sprint — New Patterns & Lessons (session 128)

### Ask Before You Fire: The Evidence-Gated Pre-Emptive Refresh

The registered INFO-45-1 sat in the register for eleven sprints as
"console noise — the documented design". The honest closure came from
asking a different question: **not "how do we silence the 401?" but
"why does the client fire a request it already knows it cannot
authenticate?"** The client KNOWS (the session_hint cookie says a
session exists; the in-memory token is absent) that the request will
401 — firing it anyway to discover what it already knows is the
defect, and the noise is only its symptom. Fix the cause: **refresh
FIRST, then fire.**

Three lessons from the build:

1. **A reactive fallback is not a boot strategy.** The 401-then-refresh
   design was correct for the mid-flight expiry (the token going stale
   mid-session — unknowable in advance), and it was silently carrying
   the boot case too (the cold reload — fully knowable in advance).
   Distinguish the two: the knowable case gets a proactive path; the
   unknowable one keeps the reactive one. Both share the same
   single-flight refresh.

2. **A failure flag must describe the session, not the request.** The
   sessionKnownDead flag (a failed pre-refresh → the 401 path skips a
   second refresh POST) resets in setAccessToken AND clearAuth — the
   two "the session state changed" calls. The first version reset only
   in setAccessToken and the unit suite caught the leak: a prior
   spec's dead-session flag poisoned the next spec's cold-reload
   pre-refresh. Module-level auth state is cross-test state — its
   reset points must match the state's own lifecycle, or the suite
   becomes a flaky lottery.

3. **The guard scenario belongs in the probe from day one.** S2 of the
   probe (the post-logout anonymous reload fires ZERO refresh POSTs)
   passes on the base tree by design — it exists to keep the FIX from
   over-reaching (a pre-refresh without the evidence gate would flood
   the refresh endpoint's rate limit — the exact P4/E-1 concern the
   original refinement solved). Every proactive path needs its
   "prove you did not overreach" twin.

## 2026-11-30 P55 Sprint — New Patterns & Lessons (session 124)

### The Composition Entry Point Is Itself A Gate — And The Full Path Must Be Idempotent Over Its Own Recovery

The P53 compactor and the P54 GC closed the substrate story's two
layers; one sprint later the register's own line (INFO-54-1) named
the gap: **three tools (the compactor, the GC, the session-40
bootstrap), three invocations, and no single command that takes the
whole substrate to the canonical world AND verifies it did.** A
half-run — the GC without the compactor, or vice versa — left the
world half-reset and nothing failed.

Three lessons from the build:

1. **The reset is a gate, not just an action.** The composition's
   last step is a VERIFICATION via the ORM: exactly 12 documents with
   the exact numbers, CN-00001 APPROVED, 0 payments, the arithmetic
   raw 1635.00 / netted 1417.00, the probe set at 0 — exit 1 on any
   mismatch. A composition that only *runs* its siblings inherits
   their failure modes; a composition that *verifies the contract it
   resets to* fails loudly when the world is not what it claims.

2. **`--full` must be idempotent over its own recovery.** The full
   path prepends the session-40 bootstrap — which is itself
   register-or-login, reuse-or-create — so on a healthy book it is a
   no-op reuse and the full path converges to the same canonical
   contract. The probe asserts exactly this (the full reset on the
   healthy book: the SAME contract), because a recovery path that
   only works from a destroyed state is a recovery path nobody can
   test cheaply.

3. **Pick the functional proof by its CONTRACT SHAPE, not its
   proximity.** The first GREEN execution failed S2's functional
   proof because I reached for the p46 marker-reuse probe — whose
   no-growth contract REQUIRES existing markers — right after a reset
   that had compacted them away: the journeys' self-healing mint read
   as growth and the probe failed. The right proof was the p53 probe
   (its S2 is *the marker-journeys-on-the-compacted-substrate gate*).
   Lesson: when composing gates, ask what state each gate's contract
   assumes; the proof of a reset state is a gate whose contract is
   *journeys-green-on-a-reset-state*, not a gate whose contract is
   *nothing-grew*.

## 2026-11-30 P54 Sprint — New Patterns & Lessons (session 120)

### The Probes That Mint Scratch State To Prove Contracts Must Name Their Mint's Signature — And The Collector Must Speak The DB's Own Guards

The P53 sprint closed the demo book's drift (INFO-46-2); one sprint
later the SAME class surfaced at the second layer: the p50/p51/p52
standing-gate probes mint fresh users + orgs per run to prove their
contracts, and that scratch state accumulates forever — measured on
the base tree: **33 probe users + 33 probe orgs (67% of the DB's
users), carrying 1234 documents, 300 journal entries, 38 contacts**,
every one self-signed `p5?-probe-<tag>-<Date.now()>@ledgersg.example.sg`
(the orgs "P50/P51/P52 Probe s? Pte Ltd"). The registered INFO-53-1,
closed one sprint after its registration.

Three lessons from the build:

1. **The mint's signature is the collection contract.** The probes'
   email domain announces the mint exactly as the e2e journeys' line
   descriptions announce theirs (the P53 lesson applied at the second
   layer). The GC deletes by `*@ledgersg.example.sg` — no row-by-row
   allowlist, forward-compatible (a future p55 probe keeping the
   convention is collected automatically), and visible when it fails.

2. **A whole-org delete is NOT a bigger compactor — it meets DIFFERENT
   guards.** The demo-org compactor learned the line-immutability
   trigger; the org-level GC met two more, both only discoverable by
   execution: (a) the PROTECT web — `UserOrganisation.role` and
   `Role.org` are PROTECT, so an org cannot fall while a role
   references it and a role cannot fall while a membership references
   it: the order is memberships -> roles -> orgs -> users; (b)
   `chk_reversal_consistency` (an entry with `is_reversed = true` must
   keep `reversed_by`) — the Django collector's SET_NULL phase runs
   BEFORE its delete phase, so a single JE batch containing both sides
   of a reversal pair nulls the source's `reversed_by` mid-flight and
   violates the check. The fix: the JEs fall in TWO phases — the
   `is_reversed=true` sources first (while their partners still stand,
   the collector's updates only null the partners' `reversal_of`,
   harmless), then the rest.

3. **Prove the cycle, not just the tool.** The GC's standing gate runs
   TWICE: the first run collects the accumulation and re-runs the REAL
   p52 probe (the biggest minter) on the collected DB — green, minting
   2 fresh orgs; the second run then measures 2/2/346 and collects
   them. Mint -> prove -> collect: the gate pins the cycle, not a
   one-shot cleanup.

## 2026-11-30 P53 Sprint — New Patterns & Lessons (session 116)

### A Demo Book That Drifts With Every CI Run Is A Story Nobody Wrote — The Canonical Contract Must Be A Named, Restorable State

The register carried the accumulated-substrate question since P46 (7
sprints): the e2e journeys mint their fodder per run (fresh-unique rows,
the run-stability contract), the drift is honest load — and the demo
book's STORY (the aged-AR total, the cash position, the payments list)
drifts forever. The P53 measurement: 43 documents at the audit's start
(45 by the RED — the drift grew LIVE while the e2e baseline ran, the
defect's own evidence), 26 of them fodder, 24 payments (every payment a
journey/probe mint), and a netted outstanding of 2642.10 = 1417.00
canonical + 1188.10 fodder — the arithmetic closes EXACTLY, which is
the point: the drift is measurable, therefore nameable, therefore
restorable.

Three lessons from the build:

1. **The signature is self-documenting.** Every e2e journey's document
   carries a line description starting with "e2e"/"E2E" ("e2e P45
   correction — returned goods", "E2E payment-settlement invoice") while
   the canonical rows carry the bootstrap's "Demo substrate"
   descriptions — the fodder ANNOUNCES itself. The compactor deletes by
   that signature, not by a row-by-row allowlist (which would rot with
   every re-numbering), and future journeys that keep the convention are
   compacted automatically; one that stops signing falls out VISIBLE
   (the probe's zero-e2e-rows assertion).

2. **A maintenance tool must speak the DB's own guards.** The GREEN
   execution hit the ledger's line-immutability trigger
   (trg_journal_line_immutable: "Journal lines cannot be deleted. Create
   a reversal entry instead." — the PRODUCT invariant for posted books).
   The compactor does NOT route around it: it disables that one guard
   surgically INSIDE its atomic block and re-arms it before commit (a
   failure anywhere rolls the guard back to armed) — and it invalidates
   the dashboard cache the same way the API mutations do, because the
   ORM deletes bypass the API-layer invalidation (the first GREEN run
   left the dashboard showing the pre-compaction 2642.10 while the aged
   report said 1417.00 — a split mirror, caught by the probe).

3. **The canonical arithmetic must be derived from the LIVE contract,
   not from first principles.** The first plan draft said 13 documents
   and 2417.00 outstanding — both wrong: the quote is fodder (the P41
   journey re-creates it), and the CN's credit nets at the REPORT layer
   (the aged report's and the dashboard's own rule), not on the
   invoice's amount_due. The corrected contract — 12 documents, 1635.00
   raw / 1417.00 netted — came from the executed probe, and the probe's
   assertions now PIN it. Write the contract from the system's
   behavior, then make the tool restore exactly that.

The reset tool and the load: the suite re-mints its fodder by design
(fresh-unique rows are the run-stability contract); the compactor runs
when the story needs resetting (before a demo, after a CI cycle). The
probe pins BOTH: the canonical state post-compaction AND the journeys'
self-healing on it.

## 2026-11-30 P52 Sprint — New Patterns & Lessons (session 112)

### A Bounded Fetch Is A Guard Over A Subset Of The State — The P50 Superset-Guard Lesson's Mirror Image

The P50 sprint taught that a guard counting a SUPERSET of the contract's
predicate is a green echo over a broken state (any-row vs APPROVED-row).
The P52 sprint found the mirror image: a fetch returning a SUBSET of the
contract's state is a pick that decides blind — the credited map behind
the P51 cap-aware pick spoke `limit=200`, the bootstrap's P50 pick spoke
`limit=100`, and in both cases the rows BEYOND the bound are exactly
where the defect hides: the map understates the credits, the pick
overstates the headroom, and the cumulative-cap 400 returns through the
limit — executed on a 210-CN scratch org (the helper) and a 101-CN
scratch org at the exact border (the script, exit 1 — its own recovery
contract broken on that state). The drift direction is the same class:
a QUALIFYING row beyond the bound is missed as surely as a credited-out
one, and the fresh-invoice fallback mints per run (the P46 class).

The general lesson: when a fix lands at one seam, AUDIT THE INGREDIENT
LISTS of the fix itself — the P51 sprint's cap-aware pick was correct
arithmetic over a bounded input; the P52 sprint's probe had to BUILD the
state 10 rows past the bound to meet the defect. A bound is a silent
predicate about the world ("there will never be more than N rows") that
nobody wrote down; the additive full-set mode (no `limit` param — the
COMPLETE filtered set) is the API's own documented answer, and the pick's
ingredient contract IS the full set. The sibling seams (the p47/p48
probes' reads — one computes its aged-AR EXPECTATION over a bounded
list) carried the same defect invisibly: a probe that verifies over a
subset can pass green over a broken state.

The second lesson: the row-bounded intents are NOT defects —
`payments/?limit=1` (the newest payment, deliberately) and the ledger
count read (`limit=1`, the envelope's COUNT) speak row-bounded INTENTS;
the state-bounded picks were the class. Audit the seam's CONTRACT, not
its shape.

## 2026-11-30 P51 Sprint — New Patterns & Lessons (session 108)

### Audit The Siblings Of Every Fixed Seam — An Envelope Change Breaks Every Consumer That Read The Old Shape, And The Last Known Sibling Is Where The Defect Hides

The P50 sprint caught the bootstrap script reading `d.get("id")` off
the F5 return-creation LIST envelope (TOOLING-P50-M6 — the §9 step-5
compute never ran on any fresh host); the P51 sprint found the SAME
envelope drift sitting in the p11 e2e helper — reading
`createdBody.data[0]`, a key the response has not carried since the
P21/BE-M6 list-envelope unification, and worse than the script's
silently-empty variant: `data[0]` on an undefined key THROWS
(TypeError), crashing the helper on any fresh-database run. The mask:
the full e2e flow always runs the §9 bootstrap first (which pre-creates
the return), so the helper's own creation branch — the exact scenario
it was WRITTEN for, per its own P14-era comment — never executed in the
standard flow; a masked branch is a defect you have not met yet (the
P50 lesson, now proven twice).

The general lesson: when a fix lands at one seam (the bootstrap's
extraction, P50/M6), AUDIT THE SIBLINGS of that seam before closing the
sprint — every other consumer of the same response shape (the e2e
helper read the same 201; the P49 sprint had already fixed the helper's
contact derivation, so the helper was a KNOWN sibling surface). The
P51 sprint was exactly that audit: the registered INFO-50-1 (the
helper's cap-unaware pick, the P50/M2 sibling) and the envelope drift
(the P50/M6 sibling) closed together by one standing probe that runs
the REAL spec — the probe convention extended from "run the real
script" (P50) to "run the real spec with scratch credentials" (P51):
the helper reads E2E_DEMO_EMAIL/E2E_DEMO_PASSWORD, so a scratch user
isolates the state without touching the demo substrate.

The third lesson: a predicate that speaks a DIFFERENT contract than the
enforcement layer is a latent 400 — the helper's `postedInv` predicate
checked `total_incl - amount_paid >= cnGross` while the backend's
cumulative cap sums the non-VOID credit notes against the original
(DRAFT included). The P50 sprint taught the formula to the bootstrap
script; the helper kept its own older formula for three more sessions
because the standing substrate never produced the divergence state —
only the probe's scratch org did (a fully-credited invoice + no
APPROVED CN anywhere). Execution beats reading: the state the predicate
mishandles must be BUILT and RUN, not reasoned about.

## 2026-11-30 P50 Sprint — New Patterns & Lessons (session 104)

### The Guard Must Speak The Contract — A Guard Counting A Superset Of The Contract's Predicate Is A Green Echo Over A Broken State, And A Recovery Path Is Only Proven By Executing The State It Recovers From

The P49 sprint fixed the bootstrap's filter PARAM; the P50 sprint found
the same mask class in the bootstrap's guard PREDICATE: the step-4b
CN_COUNT guard counted ANY credit note (`?type=SALES_CREDIT_NOTE` with
no status filter) while the substrate contract — DEPLOYMENT §11's own
assertion — is "an APPROVED credit note exists". Executed: an org whose
only credit note was VOID (the state a voided substrate CN or an
interrupted create-approve window leaves) re-ran the script to a GREEN
"credit note OK (reused: 1 existing)" echo while ZERO APPROVED credit
notes existed. The lesson generalizes the P49 one: a guard that counts
a SUPERSET of the contract's predicate (any-row vs APPROVED-row) is a
green echo over a broken state — the guard must query EXACTLY the
contract's predicate, and a non-numeric count (a failed or malformed
response collapsing to an empty string) must be LOUD, because an empty
string satisfies every "else" branch.

The second lesson: the reuse branches of an idempotent tooling script
are its RECOVERY PATHS, and a recovery path is only proven by executing
the state it recovers from. The fresh-host walk (the P49 GREEN gate)
proves the creation path; it says nothing about the re-run states —
the voided-CN org, the interrupted create-approve window, the
small-newest-invoice substrate, the another-contact's-invoice
substrate. The standing gate scripts/p50-probe-substrate-contract.js
builds each state on a scratch org through the public API and runs the
REAL script against it — 3 scenarios, each broken on the base tree for
a distinct named reason, each green on the remediated script. A
substrate tool's contract is "the data exists after this runs" — on
EVERY state the tool can be run against, not just the virgin one.

The third lesson: loud-failure hardening PAYS FOR ITSELF ON THE FIRST
RUN. Making the bootstrap's four remaining masked calls
(`> /dev/null || true`) loud caught TWO latent defects the masks had
hidden for good, in the very first executed run: the contact-profile
PATCH's Peppol ID was never valid (the scheme 019234 is not one of
0195/0088/0060/9901 — the §9 step-3 "truthful profile" never landed on
ANY fresh host, and the p11 contacts spec never noticed because it
PATCHes its own valid values over the same contact), and the F5
return-creation id extraction read `d.get("id")` off the LIST envelope
`{message, count, results[]}` — always empty, so the §9 step-5 compute
NEVER ran (the return stayed DRAFT forever; no spec depended on it, so
nothing failed). A masked failure is not a tolerated failure — it is a
defect you have not met yet; the P25 convention (capture the response,
exit 1) should cover every contract-bearing call in a substrate tool,
and the two catches prove why.

The fourth lesson: server-local time is part of the contract. The P47
probe's UTC `today` lagged the server's org-local date (TIME_ZONE
Asia/Singapore, USE_TZ=true — the dashboard and the convert flow both
run on `timezone.localdate()`) in the 16:00-24:00 UTC window: a
converted invoice stamped 2026-11-30 org-local while UTC was 11-29
16:45 split the probe's arithmetic across two dates — the aged
report's as-at contract (correctly) excluded the row the probe's
unbounded sum included, and the probe failed by exactly the converted
invoice's 10.90. Every prior probe run (P47-P49) executed before 16:00
UTC, where the two dates coincide — a timezone-window flaw that only
fires in one-third of the day. A probe that compares two server
surfaces must compute time the way the SERVER does, not the way the
probe's own machine does.

## 2026-11-29 P49 Sprint — New Patterns & Lessons (session 101)

### The Substrate-Contract Lesson — Tooling Must Speak The API's Documented Param Names, A Success Echo Is Not A Success Proof, And Only A Cold-Start Re-Walk Proves A Fresh-Host Contract
The P49 headline: the demo-substrate bootstrap script queried the
documents API with `?document_type=` — a param the view does not read
(it reads `type`; the API guide documents `?type=`; every web client
and every other e2e spec already spoke it). Silently ignored, the
break had two faces: the CN_COUNT guard counted ALL documents (13 ≠ 0
on a fresh host) so the CN-creation block was SKIPPED ENTIRELY — its
"credit note OK" echo masking the skip — and the invoice-reuse query
could hand back a QUOTE as the CN's original. The demo substrate
shipped without its APPROVED credit note on every cold start, the p11
e2e trio failed 45/48, and the documented "48/48 first-run green"
baseline was NOT reproducible from a fresh host — while every
accumulated-substrate run stayed green, for 25+ sessions (the
INFO-46-2 mask; the P25 fodder comment in the same script documents
the identical class). The lessons: (1) tooling that queries an API
must use the API's DOCUMENTED param names — an unknown query param is
silently ignored, and a guard that counts on a filter that never
applied counts the wrong thing forever; (2) a success ECHO is not a
success PROOF — assert the state (the substrate now carries the
`?type=SALES_CREDIT_NOTE&status=APPROVED` assertion in DEPLOYMENT
§11, and the CN creation fails LOUD per the P25 convention: a
`> /dev/null || true` mask on a step whose whole job is "the data
exists after this runs" is a silent-contract-break machine; (3) only
a COLD-START re-walk proves a fresh-host contract — a baseline
"reproduced" on an accumulated substrate proves nothing about the
documented path a fresh host walks (the wipe → schema → bootstrap →
e2e:full sequence is now this sprint's GREEN gate); (4) an e2e helper
that REUSES substrate it does not control must derive its invariants
from that substrate's own rows (the CN's contact comes from the
original invoice's contact_id, never from an arbitrary list head) —
the P40/P47 self-sufficiency precedent restated; (5) when a
whole-tree sweep finds your script is the SINGLE outlier on a param
convention, the script is wrong, not the convention.

## 2026-11-29 P48 Sprint — New Patterns & Lessons (session 98)

### The Recognition Seam — Never Post Twice What One Entry Already Recognized, And Never Let A Composable Seam Forget Which Slice It Already Posted
The P48 headline: the P47 deposit-posting sprint introduced THREE
entry-level defects that every report-level gate stayed green through —
a payment created WITH partial allocations posted its allocated
slice's AR leg TWICE (once in the creation entry, once as a spurious
clearing from the follow-on allocate() call inside
create_*_with_allocations; 100.00 with 40.00 allocated → AR −80.00,
2510 +20.00), the FX paths mixed the payment-currency and base-currency
bases in the posting legs and both min() bounds (USD 1,000.00 @ 1.35
with 600.00 allocated → AR −1,200.00 — nonsense), and the release
path's return bound counted only the clearing flow so releasing an
initial allocation left the AR leg credited with no allocation backing
it. The lessons: (1) when a seam COMPOSES two steps that each post —
create posts the payload's allocations' leg, then calls the allocator
— the caller must tell the callee which slice is already recognized
(the `initial=True` flag): a bound computed from the deposit standing
alone cannot see another entry's recognition; (2) one basis per thread
— the subledger's own stored base values
(PaymentAllocation.base_allocated_amount) are the single source every
posting amount must derive from, never a payment-currency total min'd
against a base standing; (3) the unallocate return bound derives from
the ENTRY IDENTITY (R + S = base_amount — every payment entry posts
its AR/AP leg or its deposit leg against the bank leg), not from
re-walking one flow; (4) the gate class that let all three through:
a gate that asserts only the CREATION entry cannot see what the
follow-on calls post — the P48 gates assert the totals across ALL the
payment's entries (the source_id join + the reversals); (5) reproduce
by execution BEFORE the plan — both defects were found by running the
suspect path through the real service on the base tree (scratch probes,
then the probes' scenarios became the RED gates).

## 2026-11-29 P47 Sprint — New Patterns & Lessons (session 95)

### The Control-Account-Vs-Subledger Truth — The Ledger Basis And The Report Surfaces Must Reconcile, And The Fix Lands Where The Semantics Live
The P47 headline: an approved credit note posts Cr AR immediately
(the ledger basis nets it), while the aged AR/AP and the dashboard's
outstanding counted the invoice's outstanding only — the control
account and the per-invoice subledger permanently disagreed by every
approved CN's unapplied amount, and the demo books carried the
decomposition arithmetic openly (aged 15,870.40 vs ledger 15,390.80 =
272.50 CN + 207.10 unallocated payments). The lesson: when two surfaces
disagree, DECOMPOSE the divergence to its sources before designing the
fix — the two sources had different owners (a 39-sprint-registered
report-model decision and an unregistered posting defect), and the
decomposition is what made both visible. The corollaries: net at the
REPORT seam what the ledger already nets (the aged + dashboard net
identically — the mirrored-surfaces contract), but post at the SOURCE
what the reports cannot represent (an unallocated payment is a customer
ADVANCE — the textbook home is the deposit liability the seeded CoA
already carries, 2510/1410, never the AR/AP control account; a
report-side mask would have hidden the posting defect forever); a
"needs an allocation model decision" register entry is a FINDING with a
design question attached, not a reason to stop auditing the surface
(the per-document model — each CN nets against ITS original, the
pairing the schema has carried since P14 — was derivable all along);
and the compat derivation (the deposit balance read from the payment's
own linked entries) makes the posting change safe by construction — an
old-model payment derives balance 0 and keeps its old semantics
without a migration. The second lesson: an e2e journey's row lookup
that assumes page 1 carries what it needs is a SUBSTRATE-COUPLED
fragility — 31 accumulated VOID credit notes (one per run, the P45
journey's own cap hygiene) silently filled page 1; the self-sufficient
form pins the journey's own row through a deterministic lookup (a
find-or-create DRAFT row + the list's search — robust against any
accumulation, created once and reused).

## 2026-11-29 P46 Sprint — New Patterns & Lessons (session 93)

### The Green-Gate-Over-A-Broken-State Truth — A Reuse Contract Spans Runs; No Single-Run Assertion Can Verify It
The P46 headline: both e2e marker-reuse lookups (the P41 quotes
journey + the P45 credit-notes journey) keyed on `reference` — a field
the documents-list rows NEVER return — so the check-then-create never
matched and EVERY `test:e2e:full` run minted a new APPROVED 1,090.00
marker invoice + a converted-quote pair forever (11 duplicate invoices
+ 12 duplicate quotes accumulated, the demo substrate's money truths
drifting ~1,100.00 per run). The gates stayed GREEN the whole time:
each run is self-sufficient, so no single-run assertion can see a
contract that spans RUNS. The lesson: a state contract (reuse,
check-then-create, "created once") is only verifiable by a STATE probe
across executions — count the markers, run the real journey again,
count again; assert the delta is zero. The corollaries: key every
lookup on fields the endpoint ACTUALLY returns (verify the row shape
against the serializer, never against the payload you sent — the list
never echoes `reference`); a documented intent comment ("created once,
reused across runs") is a CLAIM the state must be audited against, not
a fact; and a dedicated marker CONTACT scopes the fixture determinism
away from the demo substrate's own rows (its first APPROVED invoice IS
the marker — no field-shape games needed). And the second lesson this
sprint: a retracted finding must not survive as a comment's
"live-proven" claim — when a probe's false alarm is resolved, sweep
the code for the assertion the false alarm wrote
(the dead-preview comment asserted a retraction as truth).

## 2026-11-29 P45 Sprint — New Patterns & Lessons (session 91)

### The Follow-Through Truth — An Instruction A UI Gives Must Have An In-App Producer
The P45 headline: the invoice detail's void dialog tells every
paid-invoice user "paid invoices require a credit note instead" (the
P8/G-3 remediation posture — a paid invoice is remedied with a credit
note, not a void) — but NO UI surface created one. The backend's POST
contract was real, locked, and tested (P14/H-4 same-contact +
P18/BE-M2/M6 the cumulative cap under the original's row lock); the
UI's producer set was empty. The user read the app's own guidance and
had no in-app path to act on it. The lesson: an instruction a UI
gives is a PROMISE about a capability — audit every instructional
string against the surfaces that can fulfill it ("requires X instead"
implies a producer for X; a dead instruction is a lie with a button's
authority behind it). The corollaries: the feature's own registered
"product decision" framing can hide a workflow DEAD-END (the register
carried "the credit-note creation UI — its own product decision" for
33 sprints while the void dialog's promise went unfulfilled); and the
form that fulfills such a promise derives its identity from the
object it acts ON (the contact LOCKED to the original's — a picker
would invite the guaranteed 400 the backend's same-contact rule
throws), never from a free choice the backend will refuse.

## 2026-11-29 P44 Sprint — New Patterns & Lessons (session 89)

### The Visible List Is The Allocator — State Seeded From The URL Must Not Ride A Submit Through A Surface That Never Displayed It
The P44 headline: the banking receive-payment deep link
(?receive=1&contact=…&document={id}&amount=…) seeded an allocation
straight into the form's state, bypassing the ONLY surface through
which a user can see or edit allocations — the AllocationSection's
visible rows (the chosen contact's outstanding SALES_INVOICEs). The
live probe (the direct URL surface, the last reachable producer after
the P41 CTA retirement and the P43 route fix closed their own): a
crafted link carrying an APPROVED quote id flipped the quote PAID
(amount_paid 10.9000) while its converted invoice stayed un-netted —
through an allocation invisible in a list rendering 12 INV rows and
0 QT rows. The lesson: when a URL param seeds component state that
later rides a payload, the state must flow through — or be validated
against — the SAME visible surface the user edits; an allocation the
form's own list does not show is a lie the submit will execute
anyway. The corollary: the guard belongs at the seam that OWNS the
truth (the AllocationSection owns the open-documents query — the
PaymentsTab has no query to validate against, and the backend
question stays its own registered decision): prune what the visible
list does not carry, at the moment the list's data arrives. One seam
then covers every producer class — the non-invoice ids, the
non-outstanding ids, the cross-contact stale allocations — for every
consuming form (receive AND make share the section). And the
positive case is the guard's own control: the valid outstanding-
invoice prefill (the P9/B-3b deep-link UX) must survive untouched —
the existing banking e2e journey pins it, and the new spec's control
gates assert it.
