# REMEDIATION PLAN — P176 (2026-12-11, session 361)
## The filing-due reminder flow (I-04) + the beat-row auto-seed (NEW-7) + the 409-acknowledge retry completion + the filing-reference statutory pair (H-03 residuals)

| Item | Value |
|---|---|
| Input | The owner's cycle prompt (full task chain). The P175 record closed the filing step-up seam's web half, the beat-sweep inactive-org scope restoration and the sid-less stamp lineage pin; the push landed (`08a3d16b`, verified on the remote). The owner's `6e6b90f9` "update session log" commit added `docs/session_360.md` (the raw P175 log; doc-only, verified by this session's `git pull`). This cycle's live re-validation (the fourth consecutive audit-revalidation pass) confirmed every P175 claim landed — and found this cycle's own live find in the P175 repair's blast radius: the typed-403 toast skips (P175 Leg C) removed the ONLY feedback surface the 409-acknowledge retry path had, without adding the prompt handling the other retry paths got — a NEW silent dead end, the exact defect class P175 claimed to have eliminated. The forward register's two highest-value items (I-04 the filing-due reminder flow, NEW-7 the beat-row auto-seed) are this sprint's product legs |
| Base | `6e6b90f9` (the owner's session_360 raw-log over the pushed P175 `08a3d16b`) |
| Doctrine | The P145–P175 audit-remediation doctrine: RED-first, typed error codes, the honest guard. The P173/P174/P175 retry-mechanics pattern (the refusal IS the disclosure, never a silent dead end; every retry path handles the typed refusals it can meet). The P175 pattern-sweep doctrine (when a repair establishes a pattern, sweep every surface of that class — the 409-acknowledge retry is the surface the P175 sweep missed). The P174/P175 beat doctrine (SECURITY DEFINER discovery + per-org tenant_context bodies + all-orgs semantics: a deactivation is an operational state, not a data freeze; statutory duties survive it). The P81 seeder doctrine (idempotent beat rows, safe to re-run, safe in a bootstrap) |
| Standing gate at base | pytest **2969/2969** (two consecutive clean runs: 137 s and 81 s) · vitest **1092/1092 (138 files)** (foreground, 236 s) · e2e:full **86 nominal (the P174 record 85+1 skip stands as the code-level baseline; the P175 host-OOM SIGKILL is documented infrastructure noise)** · tsc 0 · eslint 0E (3 documented warnings) · ruff 0 all three gates · mypy ratchet **0/0** · mobile-nav **17/17 (verdict #143: NO TailwindCSS v4 bug — this session's own baseline re-run POST-pull)** + translate PROBE PASS · env sweep zero drift · corpus manifest badge **4147** · census **39/129/34 UNCHANGED** · live DBs verified at v1.2.45 with the P175 comment-only lister COMMENT applied |

---

## 0. The audit reports' validation (the cycle's mandated review)

Both independent audits (2026-12-09, at `12da3656`/P144-era) re-validated
finding-by-finding against the live tree at `6e6b90f9`, this session
(a full finding-by-finding validation pass; every claim re-verified in the
code before planning):

- **Report 1** (MFA/GST): **24 CLOSED · 4 PARTIAL (H-03, M-04, M-06,
  M-08) · 1 N-A/mitigated (I-03)** — the P175 record's "25/29" counted
  H-03 as closed-with-registered-sub-items; this validation confirms both
  H-03 sub-items are genuinely still absent from code (below, Leg D).
  M-04 is the accepted-design oracle (docstring now honest); M-06 is the
  scope-half (5 seams gated; PDPA/GST-amend/F7/tax-code/bank writes
  forward — a product ADR each); M-08's residuals forward (a schema rung).
- **Report 2** (infrastructure/RLS/beat): **15 CLOSED · 2 PARTIAL (H-02
  ADR-deferred by design, I-04) · 1 OPEN registered product decision
  (I-05) · 2 N-A (I-01, I-03)** — exactly reproduces the P175 record's
  tally. Every P175 leg verified landed (the full-payload filing retry,
  the FALSE scope restoration, the sid-less stamp pin, the toast skips).
- All seven forward-register items re-verified genuinely open, with
  code-level proof (the typing remainder re-measured by execution:
  `mypy tests` → 4035 errors / 273 files).

**The validation's own live find (this cycle's Leg A):**

- **F-1 (MEDIUM, the P175 blast radius): the 409-acknowledge retry is
  now a fully silent dead end on a mid-flow typed 403.** Both banking
  forms have a THIRD retry path the P173/P174/P175 sweeps never
  covered: `handleAcknowledge` (the typed-409 `FiledPeriodConfirm`
  acknowledge retry — `receive-payment-form.tsx:182-191`,
  `make-payment-form.tsx:176-184`). Its catch is bare
  (`catch { setIsSubmitting(false); }` — "Error is handled by the
  hook's onError"). If the step-up window (300 s TTL) expires while
  the operator reads the filed-period disclosure, the acknowledged
  retry hits the `PaymentService.allocate` gate FIRST
  (`payment_service.py:634` runs before the 409 check at `:817`) and
  returns the typed 403. The hook's `onError` now SKIPS the toast
  (the P175 Leg C fix — correct for the first-attempt path), and
  `handleAcknowledge` opens NO prompt → the confirm dialog simply
  disappears with zero feedback. Pre-P175 the generic
  "Failed to receive payment" toast fired here; the P175 skip removed
  it without adding the prompt handling the OTHER retry paths got —
  **P175 made this specific path worse**, the exact "silent dead end"
  class the sprint claimed to have eliminated (fail-closed, no data
  effect; a confusing no-op for the operator mid-statutory-period
  crossing).
- **F-2 (LOW, pre-existing since P134/P174): the step-up verified retry
  does not handle the typed 409.** `handleStepUpVerified`
  (`receive-payment-form.tsx:198-214`, `make-payment-form.tsx:191-207`)
  calls `submitPayment(false)`; its catch handles only
  `mfa_step_up_required`. A 409 `tax_point_filed_period_ack_required`
  on the retry (the window is fresh, the gate passes, the crossing
  check fires) falls through — and the hook's 409 skip
  (`use-banking.ts:278-283`/`:326-331`, P134) suppresses the toast →
  no `FiledPeriodConfirm`, no toast, no prompt. The operator must
  click Receive Payment again to get the confirm surface.
- **F-3 (LOW, the duplicate-feedback class in the same forms): the
  inline `isError` Alert co-renders with the StepUpPrompt.** P175
  suppressed the TOAST duplication for typed 403s, but both forms still
  render `{receivePayment.isError && <Alert variant="destructive">…}`
  (`receive-payment-form.tsx:252-259`, `make-payment-form.tsx:244-249`)
  — on the typed 403 the mutation state IS `isError`, so the generic
  failure Alert renders ALONGSIDE the StepUpPrompt (which is itself a
  destructive panel). Same class as the fixed "prompt AND generic
  failure toast fired together".
- **F-5 (INFORMATIONAL): the audit-log export swallows non-403
  errors** (`audit-log-card.tsx:80-89`): `handleExport`'s catch handles
  only the typed 403 (correctly re-opens the prompt); any other error
  (network, 500) is silently swallowed — no toast, no inline message.

**Out of scope this sprint (registered, honest):** F-4 (the
`list_organisation_ids` `p_active_only DEFAULT TRUE` footgun — a schema
rung; rides the M-08 rung candidate), M-06's seam extension (a product
ADR each), M-08's GL sourcing + DB CHECK (a schema rung), the myTax
integration (ADR-P154), the tests-tree typing remainder, the
seam-flavour enrolment-prompt rendering, F-7 (the sid-less WebAuthn
finish's 200-vs-typed-refusal asymmetry — the P175 clearing semantics
are strictly safer than the old TTL-extension; symmetry is a polish
item), F-6 (the enrolment-prompt batch).

## 1. Leg A — the 409-acknowledge retry completion (F-1/F-2/F-3, TDD RED-first)

The fix mirrors the P173/P174/P175 retry-mechanics pattern onto the
THIRD banking retry path, on both forms:

- **`handleAcknowledge` gains the typed-403 branch** (F-1): the bare
  catch becomes the `handleSubmit` shape — an
  `error instanceof ApiError && error.code === "mfa_step_up_required"`
  arm that sets the factor, re-opens the prompt (`setNeedStepUp(true)`),
  and keeps `ackDetails` torn down (the confirm surface already
  dismissed itself; the prompt is the disclosure). Every other error
  keeps the hook's toast surface.
- **`handleStepUpVerified` gains the typed-409 branch** (F-2): the
  retry's catch adds the `tax_point_filed_period_ack_required` arm
  (parse `error.details` via
  `taxPointFiledPeriodAckDetailsSchema` → `setAckDetails(parsed.data)`)
  — the verify-window is fresh, the gate passes, the crossing check
  can fire; the confirm surface renders without a second click.
- **The inline `isError` Alert gains the typed-code gate** (F-3): the
  Alert renders only when the mutation's error is NOT a typed
  `mfa_step_up_required` / `mfa_enrolment_required` /
  `tax_point_filed_period_ack_required` (the prompt and the confirm
  surface ARE the feedback for those codes — never a generic red
  panel alongside).

TDD vitest RED (the banking-forms test file's own mock shape): (a) the
acknowledge retry's typed 403 re-opens the step-up prompt (today: the
form sits silent — the RED row asserts the prompt renders); (b) the
verified retry's typed 409 renders the `FiledPeriodConfirm` surface
(today: nothing renders); (c) the inline failure Alert does NOT render
when the mutation error is a typed 403 with the prompt open (today: it
renders alongside); (d) the inline Alert DOES render for a generic
error (the honest guard — non-typed failures keep their surface);
(e) the mirror rows for the make-payment form.

## 2. Leg B — the filing-due reminder flow (audit 2's I-04, the highest-value forward item)

The registered gap: a filer has a late FLAG (P160) but nobody is ever
TOLD — "filing-due reminders (the registered I-04 forward item — no
reminder task exists yet)" (the master plan's own Celery row). The
fix, the house task pattern (the ack-SLA/breach-clock/turnover
precedents):

- **The service** (`apps/gst/services/filing_reminder_service.py`):
  `send_filing_due_reminders() -> dict[str, int]`. Discovery rides
  `core.list_organisation_ids(FALSE)` (the P174/P175 all-orgs
  semantics — a deactivated org's statutory filing duty survives its
  operational state; the NULL-GUC worker's own ORM iteration sees zero
  orgs). Per org, inside `tenant_context(str(org_id))`: the unfiled
  population (`status__in=["DRAFT","COMPUTED","REVIEWED"]` — the
  P11/M-11 visibility contract) whose `days_until_due` hits a
  MILESTONE day — **D-14 (fortnight warning), D-3 (final warning) and
  D-1-overdue (the first overdue day)** — the stateless dedup: a
  return is emailed at most three times, once per milestone, with NO
  stored stamp (the refusal-to-invent doctrine — IRAS assesses
  penalties; the reminder only says "due / past due, unfiled").
  Miss-risk disclosed honestly: a beat outage spanning a milestone day
  misses that day's email (the late flag and the dashboard banner
  remain the read surface; the sweep is the proactive half).
- **The recipients**: the org's filing-capable members —
  `UserOrganisation` rows with `role__can_file_gst=True` (the Owner
  role seeds the flag TRUE; the schema's own privileged-class
  predicate at `database_schema.sql:7109` uses the same flag).
- **The email** (`apps/core/templates/core/email/gst_filing_reminder_email.txt`):
  the house `EmailMessage` shape (DEFAULT_FROM_EMAIL; subject
  "LedgerSG: GST return for {period} is due {date}" / "…is past due");
  plain-text, no links (the operator logs in themselves — no magic
  links in reminder mail).
- **The task** (`apps/gst/tasks.py`): `send_filing_due_reminders`
  `@shared_task`, the service-owns-the-doctrine split (the P102
  precedent), counts returned for the beat log.
- **The beat row**: `THE_TASKS` gains `gst-filing-reminder-sweep`
  (daily, `apps.gst.tasks.send_filing_due_reminders`) — the seeder's
  own vocabulary (description names the three milestones + the
  all-orgs scope + the stateless dedup doctrine).

TDD RED (`tests/gst/test_filing_due_reminders_p176.py`): (a) a
D-14 milestone return sends exactly one email per filing-capable
member (locmem); (b) D-3 and first-overdue-day milestones send; (c) a
non-milestone day (D-13, D-2, second overdue day) sends NOTHING (the
stateless dedup pin); (d) FILED/AMENDED returns are excluded; (e) a
deactivated org's milestone return still sends (the all-orgs FALSE
pin); (f) an org with no filing-capable member sends no email but
still counts the return (log surface); (g) the dispatch pin — the
service's discovery calls `list_organisation_ids(FALSE)` (the P175
dispatch-spy row shape); (h) the seeder row exists (THE_TASKS contains
the name + the task path — the P81 row-gate shape); (i) the
milestone-set constant is exactly {14, 3, -1} (the doctrine pin).

## 3. Leg C — the beat-row auto-seeding in the container stack (NEW-7)

The registered gap: the compose initdb chain (01-schema → 02-test-db →
03-app-role) never seeds the 8 `PeriodicTask` rows — a fresh volume's
beat container runs the DatabaseScheduler on an EMPTY schedule (the
P174-repaired sweeps, the turnover monitor and now the reminder sweep
do not run at all until someone manually invokes
`scripts/seed_beat_tasks.py`, which no deployment step performs). The
fix (the forward register's own words — "an api-entrypoint hook, not a
PG initdb script"):

- **The compose api service** gains the seeder in its command
  (idempotent — safe on every boot, repairs missing rows anytime):
  `python manage.py check && python /scripts/seed_beat_tasks.py &&
  python manage.py runserver 0.0.0.0:8000`, with the repo `scripts/`
  tree mounted read-only (`../../scripts:/scripts:ro`) and
  `PYTHONPATH=/app` (the script resolves its backend tree from its own
  path; PYTHONPATH points that resolution at the container's /app
  tree — the same code, the same env, the same DB).
- **The beat container** runs the same seeder line before
  `celery -A config beat` (both halves self-heal; the seeder is
  idempotent by construction).
- **The static gates** pin it: the docker-stack test rows assert the
  `/scripts` mount, the PYTHONPATH env and the seeder line in BOTH
  commands (the compose-coherence class the P141 gate established);
  `check_docker_health.py` gains the beat-row probe (the count of
  seeded PeriodicTask rows ≥ 9 via the db container — the health
  contract now covers "the scheduler has something to schedule").

TDD RED (the docker static-gate file's own shape): the compose rows
(today: no seeder line — RED asserts it present in both services);
the health-check probe (self-test row: a stack with 0 beat rows is
UNHEALTHY).

## 4. Leg D — the filing-reference statutory pair (audit 1's H-03 residuals)

The two deferred sub-items, the evidence-backed statutory hardening
(product decision: IRAS e-filing ALWAYS yields an acknowledgement
reference — recording it is the evidence the P151 declaration
promised; the platform's own receipt card already tells the filer to
copy it):

- **`filing_reference` becomes REQUIRED at the API boundary**
  (`GSTReturnFileSerializer`: `required=True, allow_blank=False`):
  the file endpoint refuses a missing/blank reference with a 400
  naming the field. The SERVICE signature keeps
  `filing_reference: str | None = None` (internal/programmatic callers
  and the test corpus construct filings directly; the API boundary is
  the operator-facing contract where the statutory evidence bites).
  The web dialog's label drops "(optional)" and the submit refuses an
  empty reference (client-side validation first — the dialog's own
  input gate).
- **The "unconfirmed" FILED display**: a FILED return with an empty
  `iras_confirmation` (a legacy row, or a direct service-construction)
  shows an "unconfirmed" chip in the reports detail's filing block —
  the display never claims a fully-filed statutory record the evidence
  does not support. (The API boundary now refuses new empty
  references; the display covers the pre-existing rows.)

TDD RED: backend — the API row (POST /file/ without a reference → 400
validation naming `filing_reference`; today: accepted and filed);
vitest — the dialog row (empty reference refuses to submit; today: it
files with `undefined`) + the unconfirmed-chip row (a FILED detail
with empty `iras_confirmation` renders the chip; today: nothing).
The e2e filing specs already send references (`E2E-P108-GATE`,
`E2E-P150-PAY`) — no e2e change warranted.

## 5. Leg E — the audit-log export's generic error surface (F-5)

`handleExport`'s catch gains a generic arm: a non-typed error sets a
small inline failure message in the card (the export button's own
surface — no silent swallow, no toast spam). One vitest row: a
generic 500 surfaces the message (today: nothing).

## 6. The vitest + playwright verification (the cycle's standing ask)

Both configs mature and green at base (re-verified this session:
vitest 1092/1092 foreground — the baseline re-run, tsc 0, eslint 0E
(3 documented warnings), mobile-nav **17/17 + translate PROBE PASS —
verdict #143: NO TailwindCSS v4 bug**, this session's own audit-run
against the live dev server). No config change is warranted (the
standing conclusion since P142: the configs are the mature shape).
Legs A/D/E add the web rows; Legs B/C/D add the backend rows; the
e2e:full runner re-runs at close (the 86 nominal suite against the
live stack).

## 7. The verification matrix (the sprint's standing gate)

pytest **2969 + the Leg B rows (9) + the Leg C static rows (3) + the
Leg D API row (1)** (the corpus manifest + the six pinned surfaces +
the badge move IN THE SAME COMMIT — the P84 doctrine; ×2 consecutive
clean runs) · vitest **1092 + the Leg A rows (8) + the Leg D rows (2)
+ the Leg E row (1)** (foreground, ×2) · e2e:full **86** (the runner
against the live stack; the host-OOM SIGKILL class documented if it
strikes again — never green-by-luck) · tsc 0 · eslint 0E · ruff 0 all
three gates · mypy ratchet **0/0** · rls_smoke **13/13** · mobile-nav
**17/17 + verdict #143 re-verified POST-change** · env sweep zero
drift (no new env keys — the reminder task reads no new env) · corpus
+ census + Docker gates green (the census UNCHANGED at 39/129/34 — NO
schema rung this sprint: the reminder flow adds a Celery task + an
email template + a seeder row, not DDL) · the screenshot set (the
session_361 group, md5-unique, pixel-verified).

## 8. The deliverables batch (the cycle's own asks)

Screenshots under `docs/screenshots/` (the session_361 set) · the
`.env.example` trio re-verified against the sweep gate ·
`docs/DEPLOYMENT.md` — the beat auto-seed step (the §10/§16 P176 row)
· `API_CLI_Usage_Guide.md` — the filing endpoint's
`filing_reference` REQUIRED change (a REAL API surface change: the
guide gains the P176 addendum + the version bump) · the poster P176
alignment · the dev-sandbox SKILL §8 counts + the session's own
lessons (the §8a-* convention) · the Docker batch (the compose change
+ the health probe + the static gates re-validated) · the `docker/`
z-mirror re-verified in step · `worklog.md` + `docs/session_361.md`
(the session number: the owner's `6e6b90f9` consumed 360 for the raw
P175 log).

## 9. Forward (registered, not executed)

1. F-4 — the `list_organisation_ids` `p_active_only DEFAULT TRUE`
   footgun (flip the default or require the argument — a schema rung;
   the P174→P175 cycle is itself the proof the default is a footgun;
   rides the M-08 rung candidate).
2. The tests-tree typing remainder (~4035 by this session's
   re-measurement: security 1362 · integration 1085 · gst 450 · core
   340 · invariants 237).
3. M-06's seam extension (PDPA erasure/export, GST amend/F7,
   tax-code + bank writes — a product ADR each).
4. M-08's remaining legs (Box 13 GL sourcing + the DB CHECK — a
   schema rung).
5. The seam-flavour enrolment-prompt rendering (the five-surface web
   batch — the login-page branch is the template).
6. F-7 — the sid-less WebAuthn step-up finish's 200-vs-typed-refusal
   asymmetry with the TOTP arm (fail-closed either way; a polish row).
7. The reminder flow's own product increments (the per-return
   reminder PREFERENCES surface; a digest shape if volume warrants).
8. The standing product decisions (the OVR catalogue + myTax ADR-P154
   reopen conditions — unchanged).
