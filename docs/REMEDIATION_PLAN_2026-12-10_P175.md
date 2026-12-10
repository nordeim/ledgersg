# REMEDIATION PLAN — P175 (2026-12-10, session 359)
## The filing step-up seam's web-half completion + the beat-sweep scope restoration + the retry re-arm family + the sid-less stamp pin

| Item | Value |
|---|---|
| Input | The owner's cycle prompt (full task chain). The P174 record closed the banking sid-seam twin and the beat-sweep RLS-discovery repair; the push landed (`919e36da`, verified on the remote). The owner's `86e30e77` "update session log" commit added `docs/session_358.md` (the raw P174 log; doc-only, verified by this session's `git pull`). This cycle's live re-validation of the two audit reports found a THIRD consecutive round of live defects the audits never named — this time in the WEB retry mechanics the last two sprints established as the pattern (the filing surface never received the P173 payload-capture/dialog-yield/re-arm treatment) and in the P174 repair's own blast radius (an accidental active-only narrowing of three sweeps, plus a line-wrapped doctrine-inverting docstring that evades its own gate) |
| Base | `86e30e77` (the owner's session_358 raw-log over the pushed P174 `919e36da`) |
| Doctrine | The P145–P174 audit-remediation doctrine: RED-first, typed error codes, the honest guard. The P173 pay-flow template (the dialog yields so its overlay never sits over the prompt's inputs; the verified retry re-fires the SAME payload with the captured state; a second typed 403 re-opens the prompt — the refusal IS the disclosure, never a silent dead end). The P174 "one defect class, every surface" extension (the pattern must reach every prompt-bearing surface, not just the one that found it). The pre-P174 sweep semantics (the org-iterating sweeps covered ALL orgs — a deactivation is an operational state, not a data freeze; statutory duties and retention survive it) |
| Standing gate at base | pytest **2963/2963** · vitest **1081/1081 (138 files)** (baseline re-run green) · e2e:full **86 (the P174 record — re-verified at close)** · tsc 0 · eslint 0E (3 documented warnings) · ruff 0 all three gates (bare + mechanical + the repo-root scripts profile) · mypy ratchet **0/0** · mobile-nav **17/17 (verdict #141: NO TailwindCSS v4 bug — the baseline re-run)** + translate PROBE PASS · rls_smoke **13/13** (the app-role server on :8001) · env sweep zero drift · corpus manifest badge **4130** |

---

## 0. The audit reports' validation (the cycle's mandated review)

Both independent audits (2026-12-09, at `12da3656`/P144-era) re-validated
finding-by-finding against the live tree at `86e30e77`, this session
(two parallel validation passes; every claim below re-verified in the
code by this session before planning):

- **Report 1** (MFA/GST): 25/29 closed with citable code (4/4 High;
  10/12 Medium — M-04 accepted-design oracle, M-06 scope-half, M-08
  residuals exactly as declared; 10/10 Low; I-01/I-02 closed, I-03
  mitigated by the corpus gates). The **five gated step-up scopes
  (payments, filing, gst_payment, exports, role_grants) are now
  structurally complete** — every service carries an `actor_sid` slot,
  every production caller threads `mfa_service.actor_sid(request)`;
  no sid-less seam remains (the P173/P174 repairs verified closed).
  The live defects this cycle are NOT in the backend sid family — they
  are in the web retry mechanics the last two sprints established.
- **Report 2** (infrastructure/RLS/beat): 15/20 closed (all three
  Highs; H-02 myTax ADR-deferred by design; I-04 partial — the late
  flag landed, the reminder flow forward). **The P174 repair verified
  landed correctly and completely**: the three v1.2.45 SECURITY
  DEFINER listers carry the §19 contract (search_path pinned, EXECUTE
  granted, static bodies — no injection surface); the six re-wired
  tasks keep their per-org `tenant_context` bodies; the live-DB
  app-role proof pins both the blindness and the seam. The residuals
  are in the repair's own blast radius (below).
- **Report 3** (2026-12-09_3): closed at HEAD per the P173 record —
  not re-opened by this cycle's probes.

**The validation's own live finds (this cycle's Legs A–E):**

- **NEW-A (MEDIUM, report 1's area): the filing step-up wiring never
  received the P173 treatment** — three defects on
  `reports-client.tsx`'s filing flow, the OLDEST step-up wiring
  (P137), the surface that inspired the pattern:
  1. **The verified retry drops `filing_reference`.** The first
     attempt sends `{returnId, filing_reference: reference ||
     undefined}` (`:896-899`); the 403 branch captures ONLY the id
     (`setFilingStepUpReturnId(filingConfirm.id)`, `:908`); the
     retry fires `fileReturn.mutate({ returnId: pending })` (`:228`)
     with NO `filing_reference`. An MFA-enabled filer who typed the
     myTax acknowledgement gets a FILED row with the reference
     silently dropped — statutory evidence loss on the MFA path only.
     (The P173 pay flow, the model, captures the full payload.)
  2. **The filing dialog does not yield on the 403.** The 403 branch
     (`:903-914`) never calls `setFilingConfirm(null)`; the Radix
     modal overlay stays open over the `StepUpPrompt` rendered in the
     card body (`:618-631`) — blocking its inputs. The pay branch
     yields (`setPaying(null)` at `:991`, its own comment: "the
     overlay must not sit over the prompt's inputs") — the exact
     defect class P173 fixed on the pay surface was never carried
     back to the filing surface that inspired it.
  3. **The verified retry does not re-arm the typed-403 branch** — no
     `onError` on the retry mutate; a second refusal (window expiry
     mid-retry) renders only the hook-level generic "Filing failed"
     toast (`use-reports.ts:374-381`) — the P174 "silent dead end"
     class. Plus **zero vitest coverage** for the filing prompt (the
     P173 rows cover only the pay flow).
- **NEW-B (LOW, report 2's area): the P174 lister's active-only
  default accidentally narrowed three sweeps to ACTIVE orgs.**
  Pre-P174, `mark_overdue_documents_task`,
  `cleanup_old_transmission_logs_task` (all-orgs path) and
  `sweep_ack_overude` iterated `Organisation.objects.iterator()` —
  ALL orgs, no `is_active` filter. Post-P174 they ride
  `core.list_organisation_ids()` whose `p_active_only` DEFAULTS to
  TRUE — a deactivated org's APPROVED documents are never marked
  OVERDUE, its stale non-final transmission logs are never cleaned
  (accumulate indefinitely), and its IRAS-ack SLA alerts are
  silenced. Undocumented (the schema COMMENT documents only the
  unregistered filter) and untested (the P174 proof seeds only an
  active org). The turnover monitor is unchanged (it always filtered
  active — its own filter rides the lister's second parameter).
- **NEW-C (LOW, report 2's area): the doctrine-inverting seed
  description survives, line-wrapped, in the seeder's module
  docstring — and the P174 test that claims to have removed it is
  evaded by the wrap.** `scripts/seed_beat_tasks.py:22-24` still
  reads "the 90-day DELIVERED-log\n cleanup"; the gate at
  `test_beat_rls_discovery_p174.py:480` asserts the SUBSTRING
  `"DELIVERED-log cleanup"` is absent — true only because a newline
  + 33 spaces sit between the words. The rung changelog's own text
  says the seed description "inverted the task's own retention
  doctrine"; the THE_TASKS copy was fixed, the module header was not.
- **NEW-D (LOW, report 1's area): the pay and role-grant verified
  retries don't re-arm the typed-403 branch.**
  `handlePayStepUpVerified` (`reports-client.tsx:187-193`) fires
  `payReturn.mutate(pending, {onSuccess})` with no onError → a second
  403 = the generic "Recording the payment failed" toast, the prompt
  never re-opens. `handleRoleStepUpVerified`
  (`members-card.tsx:141-155`) is try/finally with NO catch → a
  second 403 = an unhandled rejection (mutateAsync throws), the
  dialog state torn down, the generic toast the only feedback. The
  P174 "never the silent dead end" doctrine now holds on 3 of 5
  prompt-bearing surfaces.
- **NEW-E (LOW, report 1's area): five hooks lack the typed-403 toast
  skip the allocate hook got at P174.** On the FIRST typed 403 the
  component renders the StepUpPrompt AND the hook fires its generic
  failure toast alongside — the duplicate-noise class:
  `useReceivePayment`/`useMakePayment` (`use-banking.ts:278-284,
  320-326` — skip only the ack-409), `useFileGSTReturn`/
  `usePayGSTReturn` (`use-reports.ts:374-381, 405-412`), and
  `useChangeMemberRole` (`use-members.ts:211-218`). Only
  `useAllocatePayment` (`use-banking.ts:389-394`, the P174 fix)
  skips `mfa_step_up_required`.
- **The informational residuals (Leg E):** the WebAuthn step-up
  finish's sid-less stamp retains the previous `mfa_step_up_sid`
  (`webauthn_service.py:725-733` — a sid-less finish refreshes
  `mfa_step_up_at` while an old lineage's sid survives: TTL-extension
  semantics for the OLD sid's callers; the in-code comment even
  misattributes the sid-less permission to the login arm, which
  returns before the stamp write); `MfaStepUpRequired`/
  `MfaEnrolmentRequired` default details hardcode `ttl_seconds=300`
  and `scope="filing"` (`common/exceptions.py:183, 224`) — dead-but-
  diverging if the ADR-pinned TTL ever changes; the scope-list
  docstrings at `core/views/auth.py:788` and
  `step-up-prompt.tsx:16-17` omit `gst_payment` (the fifth scope);
  `require_step_up`'s docstring still claims the pre-P150 contract
  ("a factor-less actor passes silently — MFA is never forced on")
  while its body raises `MfaEnrolmentRequired` for privileged/
  policy-listed actors; the p18 cleanup test's first docstring
  retains the retired unscoped-refusal contract; DEPLOYMENT §13's
  v1.2.45 step does not pin the ROLE (a plain-owner-applied SECURITY
  DEFINER function is subject to FORCE RLS — the silent death P174
  repaired, reintroduced through the deployment seam); the schema
  banner still labels the database "COMPLETE POSTGRESQL 16".

**Out of scope this sprint (registered, honest):** the beat-row
auto-seeding in the compose initdb chain (NEW-7 — needs an api-entry
point hook, not a PG initdb script; registered forward), M-06's seam
extension (a product ADR each), M-08's GL sourcing + DB CHECK (a
schema rung), H-03's `filing_reference`-mandatory + "unconfirmed"
FILED display (product decisions), the myTax integration (ADR-P154),
audit 2's I-04 reminder flow (a NEW task + UI surface), the tests-tree
typing remainder, the seam-flavour enrolment-prompt rendering, the
p18 test-docstring family beyond the one named row.

## 1. Leg A — the filing step-up wiring's P173 treatment (TDD RED-first)

The fix mirrors the P173 pay-flow template exactly, on the filing
surface that inspired it:

- **The pending state captures the FULL payload**: the
  `filingStepUpReturnId: string | null` state becomes
  `filingStepUpPending: { returnId: string; filing_reference?:
  string } | null`; the 403 branch captures
  `{returnId: filingConfirm.id, filing_reference:
  filingConfirm.reference || undefined}`.
- **The 403 branch yields the dialog**: `setFilingConfirm(null)`
  before `setFilingStepUp(true)` — the overlay never sits over the
  prompt's inputs (the pay branch's own comment, carried back).
- **The verified retry re-arms the typed-403 branch**:
  `handleFilingStepUpVerified` re-fires `fileReturn.mutate(pending,
  { onSuccess, onError })` where the onError's typed-403 arm
  re-captures the pending payload, re-discloses the factor, and
  re-opens the prompt — a SECOND refusal re-opens it (never the
  silent dead end); every other error keeps the hook's toast surface.

TDD vitest RED (the `reports-page.test.tsx` P173 describe-block's own
shape, a new filing describe-block): (a) the typed 403 refusal
renders the step-up prompt with the filing scope copy AND the
confirmation dialog is closed (the yield); (b) the verified retry
re-fires the same file mutation with the captured payload INCLUDING
`filing_reference` (the statutory-evidence pin — the payload equality
assertion the P173 pay row carries); (c) a second typed 403 on the
retry re-opens the prompt (the re-arm); (d) cancel dismisses.

## 2. Leg B — the pay and role-grant retry re-arms (NEW-D)

- **Pay**: `handlePayStepUpVerified` gains the onError option whose
  typed-403 arm re-opens the pay prompt (pending stays captured; the
  factor re-disclosed) — the P174 banking-forms shape.
- **Role-grant**: `handleRoleStepUpVerified`'s try/finally gains a
  catch: the typed-403 arm re-opens the role prompt (the target/pick
  state STAYS — the retry remains possible; only the prompt re-arms);
  every other error keeps the hook's toast and the teardown.

TDD vitest RED: one row each — the pay row extends the P173
describe-block (a second typed 403 re-opens the prompt); the
role-grant row (the members-card test file's own mock shape) pins the
re-arm + the state retention.

## 3. Leg C — the typed-403 toast skips (NEW-E, five hooks)

One line each (the `useAllocatePayment` pattern, `use-banking.ts:389-
394`): `useReceivePayment` and `useMakePayment` gain the
`mfa_step_up_required` arm beside the existing ack-409 skip;
`useFileGSTReturn` and `usePayGSTReturn` gain the skip (the form
renders the prompt from the refusal — never a bare failure toast
alongside); `useChangeMemberRole` gains the skip (the members-card
renders the prompt).

TDD vitest RED: one row per hook family (2 banking + 2 reports + 1
members) — the typed 403 fires NO generic toast (the existing
skip-row shapes in the hooks' test files).

## 4. Leg D — the beat-sweep scope restoration + the doctrine residuals (NEW-B/C + the two docstring drifts)

- **NEW-B — restore the pre-P174 all-orgs semantics**: the three
  peppol call sites (`tasks.py:356` mark-overdue, `:429` cleanup
  all-orgs path, `:489` ack-SLA) pass `list_organisation_ids(FALSE)`
  explicitly — the all-orgs contract, deliberately restored (a
  deactivation is an operational state, not a data freeze: the
  document state machine, the retention hygiene and the statutory
  ack-SLA alert survive it). The turnover monitor's
  `list_organisation_ids(TRUE, TRUE)` keeps its own active+
  unregistered filter (unchanged). The function COMMENT gains the
  scope disclosure (active-only is the TURNOVER filter's own
  parameter, not the default contract of the peppol sweeps).
- **NEW-C — the seeder docstring + the wrap-proof gate**: the module
  docstring's "the 90-day DELIVERED-log
  cleanup" line reworded to the retention doctrine ("the 90-day
  stale non-final-log cleanup"); the P174 test's assertion hardened
  to a whitespace-normalised check (the wrap can never evade it
  again).
- **The two docstring drifts**: `require_step_up`'s opening
  paragraph amended to the P150/P157 contract (an UNPRIVILEGED
  factor-less actor passes; privileged/knob-listed actors get the
  typed enrolment refusal outside the window); the p18 cleanup test's
  first docstring reworded to the with-org contract only.

TDD RED (NEW-B): the functional rows — an `is_active=False` org
seeded with (a) an APPROVED document past its due date →
`mark_overdue_documents_task` still marks it OVERDUE (today: not);
(b) a 91-day-old PENDING transmission log → the cleanup still deletes
it (today: not); (c) a DELIVERED-but-un-acked transmission past the
3-day SLA → `sweep_ack_overdue` still alerts (today: not). Plus the
source pins: the three call sites carry `list_organisation_ids(FALSE)`
(never the bare default), and the lister's FALSE shape returns the
inactive org (the P174 two-connection row extended).

## 5. Leg E — the sid-less stamp pin + the informational residuals

- **The sid-less step-up stamp (N-4)**: the step-up arm of
  `finish_assertion` ALWAYS writes `mfa_step_up_sid` — `sid` or None
  (a sid-less finish clears any previous lineage; a fresh stamp never
  resurrects an old sid's window). The confused comment (which
  misattributes the sid-less permission to the login arm — that arm
  returns before the stamp write) corrected to the real contract.
  TDD RED: an existing sid-A lineage (fresh), then a sid-less step-up
  finish, then `require_step_up(user, scope, sid="A")` REFUSES (the
  lineage was not extended for the old sid — today it passes: the
  TTL refresh with the retained sid).
- **The default-details pin (N-5)**: the `MfaStepUpRequired`/
  `MfaEnrolmentRequired` default-dict comments pin ADR-P172 (the TTL
  is 300 s BY DOCTRINE — changing it is a new ADR, and every raise
  site passes explicit details; the defaults are the bare-raise
  backstop, kept in step with `mfa_service.MFA_STEP_UP_TTL_SECONDS`).
- **The scope-list docstrings (N-7)**: `core/views/auth.py:788` and
  `step-up-prompt.tsx:16-17` gain `gst_payment` (the fifth scope).
- **DEPLOYMENT §13 (NEW-5)**: the v1.2.45 ladder step gains the role
  line — rungs apply as the schema-loading SUPERUSER (or a BYPASSRLS
  role); a plain-owner-applied SECURITY DEFINER function is subject
  to FORCE RLS (the §19 family's shared exposure, now named).
- **The schema banner (NEW-6)**: "COMPLETE POSTGRESQL 16 DATABASE
  SCHEMA" → the honest floor label "16+" (the contained stack runs
  16-alpine deliberately; the sandbox and z-mirror run 17).

## 6. The vitest + playwright verification (the cycle's standing ask)

Both configs mature and green at base (re-verified this session:
vitest 1081/1081 — the baseline re-run, tsc 0, eslint 0E, mobile-nav
17/17 + translate PROBE PASS — **verdict #141: NO TailwindCSS v4
bug**). Legs A–C add the web rows (the filing block 4 + the pay
re-arm 1 + the role re-arm 1 + the five hook skips). No config change
is warranted (the standing conclusion since P142: the configs are the
mature shape).

## 7. The verification matrix (the sprint's standing gate)

pytest **2963 + the Leg D rows (3 functional + the lister FALSE
source/behaviour pins) + the Leg E sid-less row** (the corpus
manifest + the six pinned surfaces + the badge move IN THE SAME
COMMIT — the P84 doctrine) · vitest **1081 + the Leg A/B/C rows** ·
e2e:full **86** unchanged · tsc 0 · eslint 0E · ruff 0 (all three
gates) · mypy ratchet **0/0** · rls_smoke **13/13** · mobile-nav
**17/17 + verdict #141 re-verified POST-change** · translate PASS ·
env sweep zero drift (no new env keys) · corpus + census + Docker
gates green (the census UNCHANGED at 39/129/34 — NO schema rung this
sprint: the lister bodies change a COMMENT and the callers change
their arguments, not the DDL) · the screenshot set (the session_359
group, md5-unique, pixel-verified).

## 8. The deliverables batch (the cycle's own asks)

Screenshots under `docs/screenshots/` (the session_359 set) · the
`.env.example` trio re-verified against the sweep gate ·
`docs/DEPLOYMENT.md` — the §13 role line + the §16 P175 row ·
`API_CLI_Usage_Guide.md` — no surface change (a behavior REPAIR on
the web retry mechanics + the sweep scope restoration; the guide
stays 3.93.0 with the P175 addendum note) · the poster P175
alignment · the dev-sandbox SKILL §8 counts + the session's own
lessons (the §8a-* convention) · the Docker batch (both stacks'
static gates re-validated; the scope restoration rides the callers,
not the compose files) · `worklog.md` + `docs/session_359.md` (the
session number: the owner's `86e30e77` consumed 358 for the raw P174
log).

## 9. Forward (registered, not executed)

1. The tests-tree typing remainder (~4031: security 1358 ·
   integration 1085 · gst 454 · core 340 · the invariants tail 237).
2. M-06's seam extension (PDPA erasure/export, GST amend/F7,
   tax-code + bank writes — a product ADR each).
3. M-08's remaining legs (Box 13 GL sourcing + the DB CHECK — a
   schema rung).
4. Audit 1's H-03 deferred sub-items (mandatory `filing_reference`,
   the "unconfirmed" FILED display).
5. Audit 2's I-04 (the filing-due reminder flow — a NEW task + UI
   surface).
6. The seam-flavour enrolment-prompt rendering (the five-surface web
   batch).
7. The beat-row auto-seeding in the compose initdb chain (NEW-7 — an
   api-entrypoint hook, not a PG initdb script).
8. The standing product decisions (the OVR catalogue + myTax ADR
   reopen conditions — unchanged).
