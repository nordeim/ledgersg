# REMEDIATION PLAN — P177 (2026-12-11, session 363)
## The reminder-recipient RLS repair (the cycle's live find) + the enrolment-prompt five-surface batch (forward item 5) + the lister-default footgun rung (F-4, schema v1.2.46 FUNCTION-ONLY)

| Item | Value |
|---|---|
| Input | The owner's cycle prompt (the full task chain). The P176 record landed five legs (the 409-acknowledge retry matrix, the filing-due reminder flow, the beat-row auto-seed, the filing-reference statutory pair, the export error surface); the push landed (`260304c3`, verified). The owner's `4b780237` "update session log" commit added `docs/session_362.md` (the raw P176 log; doc-only, verified by this session's `git pull`). This cycle's live re-validation (the FIFTH consecutive audit-revalidation pass) confirmed every P176 leg landed in the code — and found this cycle's own live find in the P176 reminder flow's own body: the recipient query runs OUTSIDE the `tenant_context` window, so under the documented `DB_USER=ledgersg_app` serving role (the compose stack — "the RLS-proving environment") the sweep finds ZERO filing-capable members for every org and sends NOTHING — the I-04 flow is dead-on-arrival in the contained deployment, the exact P174 RLS-blindness class, proven by execution (the two-connection probe: 0 recipients with no GUC vs 1 with the GUC set). The two highest-value forward-register items (the enrolment-prompt five-surface batch; the `list_organisation_ids` `p_active_only DEFAULT TRUE` footgun) are this sprint's remaining legs |
| Base | `4b780237` (the owner's session_362 raw-log over the pushed P176 `260304c3`) |
| Doctrine | The P145–P176 audit-remediation doctrine: RED-first, typed error codes, the honest guard. The P174 RLS doctrine (a NULL-GUC worker sees ZERO tenant rows — every RLS-bound read in a task body rides the per-org `tenant_context` window; the breach-clock sweep's own shape is the template). The P173–P176 retry-mechanics pattern (the refusal IS the disclosure, never a silent dead end; when a feedback surface is suppressed, the surface that REPLACES it must actually render — the P176 Alert-gate comment claims a prompt exists for `mfa_enrolment_required` that no dashboard surface renders). The P158/P160 version-pin family convention (the in-step repin rides the schema header bump). The P91 §13-ladder gate (the newest rung is documented + the family moves in step) |
| Standing gate at base | pytest **2991/2991** (two consecutive clean runs: 122 s and 104 s) · vitest **1107/1107 (138 files)** (foreground, 203 s) · tsc 0 · eslint 0E (3 documented warnings) · ruff 0 all three gates (bare + the mechanical selector + the repo-root scripts profile) · mypy ratchet **0/0** · rls_smoke **13/13** (the app-role server on :8001) · mobile-nav **17/17 (verdict #145: NO TailwindCSS v4 bug — this session's own baseline re-run POST-pull)** + translate PROBE PASS · env sweep zero drift · corpus manifest badge **4184** · census **39/129/34 UNCHANGED** · live DBs at v1.2.45 with the NINE beat rows seeded (verified live) |

---

## 0. The audit reports' validation (the cycle's mandated review)

Both independent audits (2026-12-09, at `12da3656`/P144-era) re-validated
finding-by-finding against the live tree at `4b780237`, this session:

- **Report 1** (MFA/GST): **25 CLOSED** (H-03's statutory pair landed at
  P176 — the serializer boundary `required=True, allow_blank=False`, the
  dialog's required gate, the unconfirmed chip, all re-verified in the
  live tree) · **3 PARTIAL** (M-04 the accepted-design oracle — the
  docstring stays honest; M-06 the scope-half — five seams gated, the
  PDPA/GST-amend/F7/tax-code/bank-write seams forward as product ADRs;
  M-08 the residuals — Box 13 still document-derived, no GL sourcing,
  no DB CHECK, verified open) · 1 N-A (I-03).
- **Report 2** (infrastructure/RLS/beat): **16 CLOSED · 1 re-opened to
  PARTIAL (I-04)** · 1 PARTIAL (H-02 ADR-deferred by design) · 1 OPEN
  registered product decision (I-05) · 2 N-A (I-01, I-03). I-04's P176
  closure is honest in dev/pytest (the superuser deployment shape) but
  INCOMPLETE in the app-role deployment shape — this cycle's live find
  (Leg A below) re-opens it to PARTIAL; Leg A re-closes it.
- The forward register re-verified: the typing remainder re-measured by
  execution (`mypy tests` → **4045 errors / 275 files**, grew with the
  P176 suites); M-06's seam extension, M-08's rung candidate, F-7, the
  reminder increments and the standing product decisions all genuinely
  open.

**The validation's own live find (this cycle's Leg A):**

- **F-1 (HIGH, the P176 blast radius — CONFIRMED BY EXECUTION): the
  filing-due reminder flow's recipient query is RLS-blind under the
  app-role serving role — the I-04 flow is dead-on-arrival in the
  contained stack.** `filing_reminder_service.send_filing_due_reminders`
  queries the milestone returns INSIDE the `with tenant_context(str(org_id))`
  window but calls `_filing_capable_emails(org_id)` (a
  `UserOrganisation` join query) OUTSIDE it
  (`filing_reminder_service.py:169`): `set_config(..., true)` is
  transaction-scoped, so the GUC reverts when the with-block commits,
  and the `core.user_organisation` SELECT policy
  (`org_id = core.current_org_id() OR user_id = core.current_user_id()`)
  admits ZERO rows under the NULL GUC pair. Under the compose stack's
  `DB_USER=ledgersg_app`, every org answers "no filing-capable member"
  — the sweep logs the unstaffed-milestone warning and sends NOTHING,
  every day, forever. Dev/pytest never see this (the superuser
  connection bypasses RLS — the exact P174 blind spot). Probe
  (execution, the two-connection shape): app-role with no GUC → **0
  recipients**; the same query inside the tenant window → **1
  recipient**. The sibling sweeps (the breach-clock, the ack-SLA) keep
  ALL their RLS-bound reads inside the window — the P176 service
  diverged from the house pattern it cited.
- **F-2 (MEDIUM, the registered forward item — the P176 Alert-gate
  comment states a surface that does not exist): the
  `mfa_enrolment_required` refusal has no persistent surface on any
  step-up-gated dashboard surface.** The five surfaces (receive
  payment, make payment, file/pay GST return, audit-log export, role
  grants) handle `mfa_step_up_required` (the prompt) but none renders
  anything for `mfa_enrolment_required`: the P176 Leg A Alert gate
  suppresses the inline Alert for that code with the comment "the
  prompt and the confirm surface ARE the feedback for those codes" —
  but no enrolment prompt renders anywhere except the LOGIN page (the
  P157 branch: the enrolment-window story + the manager-rescue
  remedy). Today the only feedback is the transient generic failure
  toast (the hooks' skips cover `mfa_step_up_required` only). A
  device-less actor under a mandatory-policy org gets a vanishing
  toast whose copy may not even carry the enrolment story. The fix
  renders the enrolment-required panel on the five surfaces (the
  login-page copy class) + the hooks' toast skips gain the enrolment
  code (the panel IS the feedback — the P175/P176 duplicate-feedback
  doctrine).
- **F-4 (the registered footgun, four cycles of proof): the
  `core.list_organisation_ids` `p_active_only BOOLEAN DEFAULT TRUE`
  default.** P174 introduced the lister with the active-only default;
  P175 discovered the default had silently narrowed three statutory
  sweeps and restored the explicit FALSE; P176's new service had to
  remember FALSE — three consecutive cycles of proof that the default
  is a trap. The fix (this sprint's schema rung v1.2.46, FUNCTION-ONLY):
  flip the default to FALSE (the all-orgs statutory semantics — a
  deactivation is an operational state, not a data freeze), making
  active-only the explicit opt-in (the turnover monitor already passes
  `TRUE, TRUE` explicitly). Over-inclusion (an extra reminder to a
  deactivated org) is the safe failure direction; under-inclusion (a
  statutory alert silently not firing) is the exact death the P174
  cycle found.
- **F-5 (LOW): the reminder template's dead `user_name` variable.**
  `gst_filing_reminder_email.txt` greets `{{ user_name|default:"there" }}`
  but the service never passes `user_name` (the delivery is ONE email
  to MANY recipients — a per-user greeting is structurally impossible).
  The greeting always renders "Hello there" — a dead variable and a
  slightly dishonest copy. Fold into Leg A.

**Out of scope this sprint (registered, honest):** the tests-tree
typing remainder (4045 by this session's re-measurement), M-06's seam
extension (a product ADR each), M-08's GL sourcing + DB CHECK (the
schema rung family), the myTax integration (ADR-P154), F-7 (the
sid-less WebAuthn finish's asymmetry — a polish row), the reminder
flow's own product increments (per-return preferences; a digest
shape), the standing product decisions (the OVR catalogue + the myTax
reopen conditions).

## 1. Leg A — the reminder-recipient RLS repair (F-1, TDD RED-first)

The fix mirrors the breach-clock sweep's own shape (ALL RLS-bound
reads inside the per-org window):

- **`send_filing_due_reminders` re-structures its loop**: both reads —
  `_milestone_returns(org_id)` AND `_filing_capable_emails(org_id)` —
  ride the SAME `with tenant_context(str(org_id)):` block (the
  recipient read stays lazy: only queried when a milestone return
  exists, preserving the short-circuit). The email delivery itself
  keeps running outside the window (the in-memory objects carry
  everything the template reads; email is not an RLS surface).
- **The template greeting** (F-5): the dead `{{ user_name|default:"there" }}`
  becomes the honest `Hello,` (one email to many recipients — no
  per-user greeting is possible; the copy never claims one).

TDD RED (`tests/gst/test_reminder_rls_p177.py` — the P160/P174
two-connection shape + the source-order gate):

1. **The live-DB blindness pin**: via the OWNER connection, seed an
   org + a filing-capable member (`role.can_file_gst=TRUE`, active
   user, email set); as `ledgersg_app` with NO GUC (the worker's
   resting state — the exact post-`tenant_context`-commit state), the
   recipient SQL (the ORM's own join shape) returns ZERO rows (today:
   proven; the row pins it).
2. **The seam pin**: the SAME query inside the tenant window
   (`set_config('app.current_org_id', ...)` in a transaction) returns
   the member — the window is the seam, pinned.
3. **The source-order gate** (the honest discriminating pin under the
   superuser connection — the P174 dispatch-spy doctrine): the service
   source's `_filing_capable_emails(` call site must sit INSIDE the
   `with tenant_context(` block (a mechanical line-indentation +
   ordering check on `send_filing_due_reminders`'s own source); the
   pre-P177 shape (the call at loop-body indent, after the
   `if not milestone_returns: continue` guard) fails the gate.
4. **The greeting row**: the rendered email body greets `Hello,`
   (today: `Hello there,` via the dead default).
5. **The inertness proof**: the twelve P176 rows re-run green
   (behaviour unchanged under the superuser connection — the
   two-connection shape is the discriminating proof, the superuser
   rows pin the contract).

## 2. Leg B — the enrolment-prompt five-surface batch (F-2, TDD RED-first)

The registered forward item #5, executed whole ("the login-page branch
is the template"). A shared panel component —
`apps/web/src/app/(dashboard)/_components/enrolment-required-panel.tsx`
— rendered by the five step-up-gated surfaces when the typed 403
`mfa_enrolment_required` refusal fires:

- **The panel** (the login-page P157 copy class, the persistent
  surface): the enrolment-window story (the org requires a second
  factor for this role — enable it from Settings within the enrolment
  window) + the manager-rescue remedy (past the window, ask an
  organisation manager to re-save the MFA policy to re-issue it) + the
  backend's own refusal message when present + a Close affordance.
  `role="alert"`, `data-testid="mfa-enrolment-required"`.
- **The five hosts** (the state + the render + the typed arm in every
  catch that can meet the code):
  1. `receive-payment-form.tsx` (the first attempt + the acknowledge
     retry — the P176 pattern: every retry path handles the typed
     refusals it can meet);
  2. `make-payment-form.tsx` (the same pair, mirrored);
  3. `reports-client.tsx` (the file and pay first-attempt `onError`s —
     the prompt surfaces already carry the step-up state; the panel
     joins them);
  4. `audit-log-card.tsx` (`handleExport`'s catch — the enrolment arm
     beside the existing typed-403 arm);
  5. `members-card.tsx` (the role-grant catches — the two typed-403
     arms at lines 122/156).
- **The hooks' toast skips gain the enrolment code** (the panel IS the
  feedback — the P175/P176 duplicate-feedback doctrine): the
  receive/make-payment hooks, the file/pay hooks (use-reports), the
  change-role hook (use-members) — each skip gains
  `error.code === "mfa_enrolment_required"` beside the existing
  `mfa_step_up_required` skip.
- **The inline Alert gates** (the banking forms, P176 Leg A): already
  suppress the Alert for the enrolment code — with the panel
  rendering, the comment becomes TRUE (the panel IS the feedback).

TDD vitest RED (the five hosts' own test-file shapes): per surface —
(a) the enrolment refusal renders the panel with the enrolment-window
copy (today: only the transient toast; the row asserts the panel
renders + the manager-rescue copy is present); (b) the generic failure
keeps its surface (the honest guard — a non-typed error keeps the
toast/Alert, never the panel); the banking mirror rows (the
acknowledge retry renders the panel); the panel dismisses (Close
clears it); the toast-skip rows (the hooks no longer fire the generic
toast for the enrolment code — today they do).

## 3. Leg C — the lister-default footgun rung (F-4, schema v1.2.46 FUNCTION-ONLY, the census UNCHANGED)

The fix: `core.list_organisation_ids`'s `p_active_only` default flips
TRUE → FALSE. The all-orgs statutory semantics becomes the default
(the safe failure direction — over-inclusion); active-only becomes the
explicit opt-in (the turnover monitor already passes `TRUE, TRUE`).

- **The schema file** (`database_schema.sql`): the §P174a block's
  `CREATE OR REPLACE FUNCTION core.list_organisation_ids` gains
  `p_active_only BOOLEAN DEFAULT FALSE`; the function COMMENT gains
  the P177 doctrine (the three-cycle proof; the safe failure
  direction); the v1.2.46 changelog row; the header version bump
  1.2.45 → 1.2.46. The three call sites in the tree (the peppol trio
  `FALSE`, the turnover `(TRUE, TRUE)`, the reminder `FALSE`) are
  behaviour-identical under the flip — all pass their argument
  explicitly; no call site relies on the old default.
- **The §13 ladder**: DEPLOYMENT §13 gains the v1.2.46 row (a
  v1.2.45 host re-runs the CREATE OR REPLACE — idempotent; the §13
  role rule rides: apply as the SUPERUSER or a BYPASSRLS role). The
  rung applied live to BOTH DBs (ledgersg_dev + test_ledgersg_dev) via
  the superuser connection, verified by execution.
- **The version-pin family** (the P158/P160/P174 convention):
  `scripts/p177_repin_version_family.py` (the P174 script's own shape —
  the rung-locator-skip rule, the historical-annotation rule) re-pins
  the live pin family in-step; its `--check` mode gates the suite.
- **The live pin rows move in-step** (the P91 §13-ladder gate family):
  the repinned suites re-run green.

TDD RED (`tests/security/test_lister_default_rung_p177.py` + the
repinned family): (a) the schema-source pin — the function's DEFAULT
is FALSE (today: TRUE — the gate fails on the current tree); (b) the
live-DB bare-call row: a DEACTIVATED org appears under the BARE call
`SELECT * FROM core.list_organisation_ids()` (today: it does not —
the default filters it); the active org still appears (the control);
(c) the turnover monitor's explicit `(TRUE, TRUE)` still filters
deactivated orgs (the opt-in semantics pin — the live-DB row); (d) the
version family moves in step (the header + the changelog row); (e) the
comment carries the P177 doctrine (the footgun's honest record).

## 4. The vitest + playwright verification (the cycle's standing ask)

Both configs mature and green at base (re-verified this session:
vitest 1107/1107 foreground, tsc 0, eslint 0E, mobile-nav **17/17 +
translate PROBE PASS — verdict #145: NO TailwindCSS v4 bug** — this
session's own audit-run against the live dev server, PRE-change; the
POST-change re-verification lands at close). No config change is
warranted (the standing conclusion since P142). Leg B adds the web
rows; Legs A/C add the backend rows; the e2e:full runner re-runs at
close (the 86-spec suite against the live stack, the daemonized
backend log at /tmp/backend.log — the P176 lesson).

## 5. The verification matrix (the sprint's standing gate)

pytest **2991 + the Leg A rows (4-5) + the Leg C rows (4-5 + the
repinned family)** (the corpus manifest + the six pinned surfaces +
the badge move IN THE SAME COMMIT — the P84 doctrine; ×2 consecutive
clean runs) · vitest **1107 + the Leg B rows (~12-14)** (foreground,
×2) · e2e:full **86** (the live runner; the email-dependent journeys
need the daemonized backend's fresh log) · tsc 0 · eslint 0E · ruff 0
all three gates · mypy ratchet **0/0** · rls_smoke **13/13** ·
mobile-nav **17/17 + verdict #146 re-verified POST-change** · env
sweep zero drift (no new env keys — the panel reads no env; the rung
changes no env) · corpus + census + Docker gates green (badge 4184 →
the recomputed total; the census UNCHANGED at 39/129/34 — the rung is
FUNCTION-ONLY, never table DDL; the docker EXPECTED pair unchanged) ·
the screenshot set (the session_363 group, md5-unique, pixel-verified).

## 6. The deliverables batch (the cycle's own asks)

Screenshots under `docs/screenshots/` (the session_363 set — 9 pages,
the verifier script `scripts/verify-screenshots-p177.py`) · the
`.env.example` trio re-verified against the sweep gate (zero drift
expected — no new keys) · `docs/DEPLOYMENT.md` — the §13 v1.2.46 rung
row + the §16 P177 row + the §7 expected counts ·
`API_CLI_Usage_Guide.md` — the P177 addendum (NO surface change: the
sprint repairs deployment posture + web feedback surfaces; the guide
stays 3.94.0) · the poster P177 alignment (the recomputed headline) ·
the dev-sandbox SKILL §8 counts + the session's own lessons
(§8a-duodecies) · the Docker batch (the rung's schema-file touch rides
the existing fresh-load path; the static gates re-validated) · the
`docker/` z-mirror re-verified in step (the schema file is copied at
build — a rebuild picks the rung up; the z-sandbox's live DB ladder
note) · the corpus bump script (`scripts/bump_status_corpus_p177.py`)
· `worklog.md` + `docs/session_363.md` (the session number: the
owner's `4b780237` consumed 362 for the raw P176 log).

## 7. Forward (registered, not executed)

1. The tests-tree typing remainder (**4045** by this session's
   re-measurement: security 1362 · integration 1085 · gst 450 · core
   340 · invariants 237 — grown with the P176 suites).
2. M-06's seam extension (PDPA erasure/export, GST amend/F7,
   tax-code + bank writes — a product ADR each).
3. M-08's remaining legs (Box 13 GL sourcing + the DB CHECK — a
   schema rung; the F-4 footgun is now closed, the M-08 rung
   candidate carries the remaining legs).
4. F-7 — the sid-less WebAuthn step-up finish's 200-vs-typed-refusal
   asymmetry with the TOTP arm (fail-closed either way; a polish row).
5. The reminder flow's own product increments (per-return preferences;
   a digest shape if volume warrants).
6. The standing product decisions (the OVR catalogue + myTax
   ADR-P154 reopen conditions — unchanged).
