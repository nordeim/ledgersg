# REMEDIATION PLAN — P174 (2026-12-10, session 357)
## The banking create-with-allocations sid-seam twin + the beat-sweep RLS-discovery repair + the pointer residuals

| Item | Value |
|---|---|
| Input | The owner's cycle prompt (full task chain). The P173 record closed the gst_payment sid seam, audit 2's L-01 residuals and the invariants typing slice; the push landed (`c171b3da`, verified on the remote). The owner's `574cf96b`/`d2b09625` "update session log" commits then added `docs/session_356.md` (the raw P173 log), `docker/z-sandbox-tests-execution_SKILL.md` and the `z-dev-sandbox_containers_start_log.md` update (doc-only; verified by this session's `git pull`). This cycle's live re-validation of the two audit reports found TWO NEW defects the audits never named: the banking create-with-allocations step-up seam threads no sid (the exact P173 defect class, on the banking path), and six of the eight seeded beat tasks are RLS-blind under the documented app-role deployment (their discovery queries return zero rows) |
| Base | `d2b09625` (the owner's session_356 raw-log + z-sandbox-skill upload over the pushed P173 `c171b3da`) |
| Doctrine | The P145–P173 audit-remediation doctrine: RED-first, typed error codes, the honest guard; the P149 sid-lineage doctrine (a window the caller can never bind is a broken seam, not a closed one); the P17/BE-H3 worker-context doctrine (a worker querying tenant rows without `tenant_context` sees NOTHING — the sweeps' discovery must not depend on it); the §19 SECURITY DEFINER precedent (`purge_expired_pdpa_tokens`: owned by the schema owner, RLS-exempt by ownership, `SET search_path` pinned, EXECUTE granted to the runtime role) |
| Standing gate at base | pytest **2946/2946** · vitest **1078/1078 (138 files)** · e2e:full **86 (85 passed + 1 documented fail-soft skip, the P173 record)** · tsc 0 · eslint 0E (3 pre-existing warnings) · ruff 0 (bare + mechanical + the repo-root scripts profile — all three re-run green this session) · mypy ratchet **0/0** · mobile-nav **17/17 (the baseline re-run, verdict #140: NO TailwindCSS v4 bug)** + translate PROBE PASS · env sweep zero drift · corpus manifest badge **4110** |

---

## 0. The audit reports' validation (the cycle's mandated review)

Both independent audits (2026-12-09, at `12da3656`/P144-era) re-validated
finding-by-finding against the live tree at `d2b09625`, this session
(two parallel validation passes; every claim below re-verified in the
code by this session before planning):

- **Report 1** (MFA/GST): the P173 plan's §0 closure claims are
  ACCURATE — 4/4 High closed (H-03's two sub-decisions ADR-P154-
  registered), 10/12 Medium closed (M-06/M-08 partial exactly as
  declared: the ungated-seam census — PDPA erase/export, GST amend/F7,
  tax-code + bank writes — and the Box-13 GL sourcing/DB CHECK
  residuals), 10/10 Low closed, I-01 closed. The five gated step-up
  scopes (payments-allocate, filing, gst_payment, exports, role
  grants), the sid lineage, the 300 s/120 s TTLs + their ADR
  registration, and the WebAuthn/TOTP ceremonies all verified sound.
- **Report 2**: 15/20 findings genuinely closed with citable code
  (all three Highs; 6/7 Mediums; all five Lows — including the P173
  L-01 residuals, all three re-verified landed); M-07 is PARTIAL live
  (the beat leg — see NEW-B below); I-04 PARTIAL (the late flag
  landed, no reminder flow — registered forward); I-01/I-03
  process/informational items.
- **The validation's own live finds (this cycle's Legs A and B):**
  - **NEW-A (HIGH, report 1's area):** the banking
    `create_received_with_allocations` / `create_made_with_allocations`
    path calls the sid-gated `PaymentService.allocate` WITHOUT
    `actor_sid` (and without a parameter slot to pass one) —
    `payment_service.py:1019-1049` — while the dedicated
    `PaymentAllocateView` threads `actor_sid=mfa_service.actor_sid(request)`
    (`views.py:397-406`). The P149 gate (`mfa_service.py:698-712`)
    requires `sid is not None and stamp_sid == sid`, so **every
    MFA-enabled actor creating a payment WITH allocations is always
    refused 403 `mfa_step_up_required`** — the exact P173 defect
    class, on the web's only allocation UX (the AllocationSection rides
    both create forms). The web's verified retry then fails the same
    way and the form's `catch` closes the prompt (the hook's generic
    failure toast is the only feedback). Fail-closed, never a security
    hole; the happy path unreachable by construction.
  - **NEW-B (HIGH, report 2's area):** six of the eight seeded beat
    tasks are RLS-blind under the documented serving role
    (`DB_USER=ledgersg_app`, the compose anchor; "the contained stack
    is the RLS-proving environment"). Their DISCOVERY queries run
    outside any `tenant_context`, and every tenant-table SELECT policy
    is `USING (org_id = core.current_org_id())` with the GUC NULL on
    a worker — the repo's own doctrine (`tenant_context.py`'s header:
    "a worker querying tenant rows sees NOTHING"): dead under the app
    role, alive only under the pytest superuser connection (the
    blind spot): `sweep_transmitting_logs_task` (peppol/tasks.py:309,
    discovery on `PeppolTransmissionLog` — and the in-code comment at
    :318-320 claims the exact opposite of the doctrine),
    `mark_overdue_documents_task` (:340, `Organisation.objects.iterator()`
    — the org SELECT policy admits zero rows without context),
    `sweep_ack_overdue` (:440, same iterator), `sweep_breach_clocks`
    (core/tasks.py:76, discovery on `PdpaBreachLog`), and
    `record_all_org_snapshots` (turnover_monitor_service.py:199, the
    org list + NO per-org context for the snapshot body). Alive:
    `purge_expired_pdpa_tokens` (SECURITY DEFINER) and
    `sweep_breach_corpus` (`core.app_user` carries no RLS). The
    statutory s26D breach-clock alert, the IRAS-ack SLA alert, the
    OVERDUE marking, the Peppol status-poll backstop and the M-07
    turnover snapshots all silently never run in the deployment shape
    that proves RLS.
  - **NEW-C (MEDIUM):** the seeded `peppol-transmission-cleanup` beat
    row invokes `cleanup_old_transmission_logs_task` with NO
    org_id — the task's own unscoped-call path refuses loudly
    (WARNING + 0, tasks.py:403-410) — so the daily row is a
    guaranteed no-op, and its seed description ("the 90-day
    DELIVERED-log cleanup") inverts the task's own retention doctrine
    (DELIVERED/REJECTED logs are NEVER deleted).
  - **The Low residuals (Leg C):** ADR-P172's second citation still
    names `tests/security/test_mfa_step_up_p137.py` for the
    challenge-TTL rows — the 120 s pins live in
    `tests/security/test_webauthn_p139.py` (verified: the
    `_expired_challenge` arms); DEPLOYMENT §6b's beat sample shows 3
    of the 8 seeded rows; `MASTER_EXECUTION_PLAN.md:65` still
    promises "email reminders" (no reminder task exists — I-04's
    registered forward); `common/exceptions.py:148-159`'s
    `MfaEnrolmentRequired` docstring promises a client enrolment
    prompt "straight from the refusal" — the web renders
    `mfa_enrolment_required` only at the login page (the P157 login
    gate 401 flavour), never at the seam 403 flavour (the message
    carries the remedy — honest, the docstring is not);
    `useAllocatePayment` (use-banking.ts:338) — the sid-correct
    dedicated allocate endpoint's own hook — has no
    `mfa_step_up_required` branch (the P137 doctrine shape) and no
    live consumer.
- **Report 3** (2026-12-09_3): closed at HEAD per the P173 record
  (the F-01…F-14 register — not re-opened by this cycle's probes).

**Out of scope this sprint (registered, honest):** M-06's seam
extension (a product ADR each), M-08's GL sourcing + DB CHECK (a
schema rung — this sprint's rung is spent on NEW-B), H-03's
`filing_reference`-mandatory + "unconfirmed" FILED display (product
decisions), the myTax integration (ADR-P154), audit 2's I-04
reminder flow (a NEW task + UI surface — bigger than this sprint),
the tests-tree typing remainder, the seam-flavour enrolment-prompt
rendering (Leg C amends the docstring honestly; the web branch stays
registered).

## 1. Leg A — the banking create-with-allocations sid seam (TDD RED-first)

The fix mirrors the P173 gst_payment repair exactly (the
`file_return`/`pay_return` template, now on the banking twin):

- **Service**: `create_received_with_allocations` and
  `create_made_with_allocations` gain `actor_sid: str | None = None`
  (the slot after `user_id`) and thread it into the internal
  `PaymentService.allocate(..., actor_sid=actor_sid)` call.
- **Views**: `ReceivePaymentView.post` and `MakePaymentView.post`
  pass `actor_sid=mfa_service.actor_sid(request)` (the
  `PaymentAllocateView` precedent — `views.py:397-406`).
- **Web**: the two payment forms' `handleStepUpVerified` retry
  (`make-payment-form.tsx` / `receive-payment-form.tsx`) currently
  ends `catch { setIsSubmitting(false); }` — a second typed 403 (an
  expired window mid-retry) closes the prompt with no seam feedback.
  The retry's catch re-arms the typed-403 branch: a second
  `mfa_step_up_required` re-opens the prompt (the refusal IS the
  disclosure — the P137 doctrine, never a silent dead end); every
  other error keeps the hook's toast surface.

TDD: RED — (a) the service-level rows: an MFA-confirmed actor with a
FRESH sid-bound stamp CAN create received-with-allocations AND
made-with-allocations (today: refused — the defect; one row each);
(b) the foreign-lineage arm: a stamp bound to a different sid still
refuses at the create path (the fail-closed contract, pinned
alongside); (c) the view-level row: `POST /banking/{org}/payments/receive/`
with a sid-bearing token + a fresh stamp + allocations succeeds 201
(today: 403); (d) the source pin: the service signature carries
`actor_sid`. Web RED: the retry that meets a second typed 403
re-renders the prompt (both forms) — the existing suite's shape
(`make-payment-form.test.tsx:292-312`).

## 2. Leg B — the beat-sweep RLS discovery repair (schema rung v1.2.45, FUNCTION-ONLY, the census UNCHANGED at 39/129/34)

The §19 precedent (the purge pattern — `SET search_path` pinned,
EXECUTE granted to `ledgersg_app`, owned by the schema owner): three
discovery functions, then the five dead tasks re-wired to them (each
keeps its per-org `tenant_context` body — the discovery is the only
RLS-blind step):

- **`core.list_organisation_ids(p_active_only BOOLEAN DEFAULT TRUE,
  p_unregistered_only BOOLEAN DEFAULT FALSE) RETURNS SETOF UUID`** —
  the org lister. `mark_overdue_documents_task`,
  `sweep_ack_overdue` and `record_all_org_snapshots` iterate it
  (the turnover sweep passes `p_unregistered_only => TRUE` — its own
  filter, which the caller cannot apply: it cannot see orgs).
- **`peppol.list_inflight_transmission_pairs() RETURNS
  TABLE(peppol_message_id TEXT, org_id UUID)`** — the TRANSMITTING
  pairs with a known AP message id (`sweep_transmitting_logs_task`'s
  discovery, the 200-pair cap kept in the Python).
- **`core.list_overdue_breach_org_ids() RETURNS SETOF UUID`** — the
  orgs holding a NOTIFIABLE outcome, unnotified, past the statutory
  clock (`sweep_breach_clocks`' discovery).
- **The task re-wiring**: each discovery swaps its ORM query for the
  function call (`connection.cursor()` + the pinned `search_path`
  discipline the raw-SQL seams already carry); the bodies keep their
  per-org `tenant_context` loops. `record_all_org_snapshots` gains
  the per-org context around `record_snapshot` (its raw F5 read and
  its snapshot INSERT are RLS-bound). The WRONG comment at
  `peppol/tasks.py:318-320` is corrected to the doctrine it
  contradicts. `cleanup_old_transmission_logs_task` (NEW-C): the
  unscoped call becomes the all-orgs sweep (iterate the lister, run
  the per-org body under `tenant_context` — the beat row becomes
  functional; the per-org `org_id=...` dispatch keeps its targeted
  shape; the docstring + the seed description corrected to the
  retention doctrine: only non-final logs, never DELIVERED/REJECTED).
- **The version family re-pin**: the header `Version: 1.2.45` + the
  changelog row + the in-step pin-family re-pin (the P160
  `p160_repin_version_family.py` convention, re-run for 1.2.44 →
  1.2.45).

TDD: RED — the honest app-role pins (the `p134` fresh-connection
pattern: `psycopg.connect(user="ledgersg_app",
password="CHANGE_ME_IN_PRODUCTION")`): (a) as the app role with NULL
GUCs, the DIRECT queries (`SELECT id FROM core.organisation`,
`SELECT ... FROM peppol.peppol_transmission_log WHERE
status='TRANSMITTING'`, the breach-log discovery) return ZERO rows on
seeded fixtures (the blindness, pinned — the exact production
failure) while the three discovery functions return the seeded rows
(the seam, opened); (b) the schema pins: the three functions carry
`SECURITY DEFINER` + the pinned `search_path` + the EXECUTE grants;
the rung is idempotent (`CREATE OR REPLACE` + `DROP ... IF EXISTS`
never needed for functions); (c) the functional rows: under the
superuser connection the re-wired tasks still dispatch/mark/record
(the existing `test_overdue_sweep_p83.py` family + the turnover
suite must stay green — the superuser sees the same rows the
functions return); (d) the task source pins: each re-wired task
calls its discovery function (never the bare ORM discovery); the
corrected comment + the corrected seed description pinned.

## 3. Leg C — the pointer/contract residuals (the Lows)

- **ADR-P172's citation (b)**: `tests/security/test_mfa_step_up_p137.py`
  → `tests/security/test_webauthn_p139.py` (the challenge-TTL rows'
  real home — verified this session).
- **DEPLOYMENT §6b**: the beat sample refreshed to the 8-row shape
  (the seeder's own output).
- **`MASTER_EXECUTION_PLAN.md:65`**: the "email reminders" line
  marked as I-04's registered forward item (the honest shape).
- **`common/exceptions.py` `MfaEnrolmentRequired` docstring**: the
  "the client renders the enrolment prompt straight from the refusal"
  promise amended to the truth (the message carries the remedy; the
  LOGIN page renders the enrolment branch — the P157 gate's 401
  flavour; the seam 403 flavour surfaces the message through the
  standard error surface). The seam-prompt rendering stays registered
  forward (a five-surface web batch of its own).
- **`useAllocatePayment`**: the hook's `onError` gains the
  `mfa_step_up_required` typed branch (the P137 shape — a consumer
  gets the prompt contract, never a bare toast) + a vitest row.

## 4. The vitest + playwright verification (the cycle's standing ask)

Both configs mature and green at base (re-verified this session:
vitest 1078/1078, tsc 0, eslint 0E, mobile-nav 17/17 + translate
PROBE PASS — **verdict #140: NO TailwindCSS v4 bug**, re-verified
POST-change). Leg A adds the two forms' retry rows; Leg C adds the
allocate-hook row. No config change is warranted (the standing
conclusion since P142: the configs are the mature shape).

## 5. The verification matrix (the sprint's standing gate)

pytest **2946 + the Leg A rows + the Leg B rows** (the corpus
manifest + the six pinned surfaces + the badge move IN THE SAME
COMMIT — the P84 doctrine; the schema version pins move in-step —
the P160 convention) · vitest **1078 + the Leg A web rows + the Leg C
row** · e2e:full **86** unchanged · tsc 0 · eslint 0E · ruff 0 (all
three gates) · mypy ratchet **0/0** (the touched service/tasks files
already typed — the annotations stay honest) · rls_smoke **13/13** ·
mobile-nav **17/17 + verdict #140 re-verified POST-change** ·
translate PASS · env sweep zero drift (no new env keys — the
discovery functions need none) · corpus + census + Docker gates
green (the census UNCHANGED at 39/129/34 — the rung is
FUNCTION-ONLY; the z-sandbox mirror + the contained stack both load
the schema file and inherit the rung at build; the static Docker
gates re-validated) · the screenshot set (the session_357 group) ·
**schema rung v1.2.45 FUNCTION-ONLY** — the ladder row + the §13
re-run note.

## 6. The deliverables batch (the cycle's own asks)

Screenshots under `docs/screenshots/` (the session_357 set, md5-unique,
pixel-verified) · the `.env.example` trio re-verified against the
sweep gate · `docs/DEPLOYMENT.md` — the §6b beat sample refresh + the
§16 P174 row + the v1.2.45 ladder note · `API_CLI_Usage_Guide.md` —
no surface change (the create endpoints' 403-flavour contract became
ACTUALLY deliverable for MFA callers, the P173 note's own shape; a
version row moves only if the drift gate demands it) · the poster
(`docs/ledgersg_poster.html`) P174 alignment · the dev-sandbox SKILL
§8 counts + the session's own lessons (the §8a-quarterlies
convention) · the Docker batch (both stacks' static gates
re-validated; the beat-discovery repair rides the schema file both
stacks load — no compose change warranted) · `worklog.md` +
`docs/session_357.md` (the session number: the owner's `d2b09625`
consumed 356 for the raw P173 log).

## 7. Forward (registered, not executed)

1. **The tests-tree typing remainder** (the live count ~4031:
   security 1358 · integration 1085 · gst 454 · core 340 · the
   invariants tail 237 — the P173 register, unchanged this sprint:
   Legs A+B carry the capacity).
2. **M-06's seam extension** (PDPA erasure/export, GST amend/F7,
   tax-code + bank writes — a product ADR each; register when opened).
3. **M-08's remaining legs** (Box 13 GL sourcing + the DB CHECK — a
   schema rung).
4. **Audit 1's H-03 deferred sub-items** (mandatory `filing_reference`,
   the "unconfirmed" FILED display).
5. **Audit 2's I-04** (the filing-due reminder flow — a NEW task +
   UI surface).
6. **The seam-flavour enrolment-prompt rendering** (Leg C amends the
   docstring; the five-surface web batch stays forward).
7. The standing product decisions (the OVR catalogue + myTax ADR
   reopen conditions — unchanged).
