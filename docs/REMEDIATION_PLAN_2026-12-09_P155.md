# REMEDIATION PLAN — P155 (2026-12-09, session 320)
## M-07 (audit 2) — the GST-registration turnover monitor + L-06 (audit 1) — the silent-default hard-fail + the P87-accept gate (the register's reasoned lane; NO schema rung: one model mapped to existing DDL + two service gates + web branch)

| Item | Value |
|---|---|
| Input | The P154 plan's §4 forward register + audit reports 1/2/3 + this session's fresh source validation below |
| Base | `ac594185` (the user's session-319 record; P154 landed at `f512da34`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking |
| Standing gate at base | pytest **2703** · vitest **1047/1047** (in flight at plan time, verified below) · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK (702/823) · e2e:full **86/86** · rls_smoke 13/13 · the corpus gate 4/4 (the manifest 2703/1047/86, badge **3836**) · mobile-nav **17/17** (verdict #113: no TailwindCSS v4 bug) · translate PASS · env sweep zero drift |

---

## 0. The validation ledger (this session's source-verified status — the register re-validated at `ac594185`)

**The environment note (a first):** the sandbox survived INTACT this cycle (PG 17 +
both DBs + the substrate at 7 orgs / 40 users, Redis, the venv, both dev servers —
the P153 health block live on :8000). The one casualty: the pytest test DB lost its
domain schema (a stale `test_ledgersg_dev` hit the `create_test_db` migrate path →
`InvalidSchemaName: schema "core" does not exist`) — cured per the sandbox skill §0.6
(DROP + CREATE + the raw `database_schema.sql` load, verified **39/129**; the load
never piped). A live lesson re-learned: **`pytest -q` single-process is the
documented invocation — an ad-hoc `-n 2` xdist run mints a per-worker
`test_ledgersg_dev_gw1` database that carries NO schema and errors wholesale**; the
stray worker DB was dropped and the single-process run reproduced the manifest
exactly (**2703 passed**, first run clean).

### The P154 forward register, re-validated at source this session

| ID | Sev | Status | The evidence (re-read at `ac594185`) |
|---|---|---|---|
| **M-07** (audit 2) — no GST-registration turnover monitor | Med | **OPEN — this sprint (Leg A)** | `gst.threshold_snapshot` DDL exists (schema:948-960 — `UNIQUE(org_id, snapshot_date)`, `threshold_amount NUMERIC(12,4) DEFAULT 1000000.0000`, `alert_level CHECK (NONE/WATCH/WARNING/CRITICAL)`) + its audit trigger `trg_audit_threshold_snapshot` (:2907) + the 24-table audit-coverage rung comment (:2866) — but NO Django model, NO service, NO view, NO task exists (file-level absence verified: no `ThresholdSnapshot` anywhere under `apps/`; the gst app holds only serializers/services/urls/views). The audit's own remedy: "rolling 12-month taxable-turnover monitor per org with notify-at-80% and alert-at-100% (+ audit row); retrospective + prospective views per IRAS rules." |
| **L-06** (audit 1) — `DEFAULT_GST_RATE` silent fallback | Low | **OPEN — the remaining half, this sprint (Leg B)** | The historical-rate half CLOSED at P131 (the effective-dated bands). The fallback half still live: `calculation_service.py:23` (`DEFAULT_GST_RATE = Decimal("0.09")`) + `:79-80` (`default_rate: Decimal = DEFAULT_GST_RATE` — a line dict with no `rate` key silently gets 9%) + `views.py:300` (the preview endpoint's own silent `data.get("default_rate", "0.09")`). The POSTING path is CLEAN (document_service:476 resolves the rate from the dated tax-code row — validated this session); the fallback is a PREVIEW-surface risk only. The audit's remedy: "remove the silent default". |
| **P87-accept-when-unverified** (the register's item 8 — reasoned, not the audit's named seam) | — | **OPEN — this sprint (the rider)** | `accept_membership` (membership_service:266) gates only the actor's identity (`membership.user_id != user.id → PermissionDenied`); `email_verified_at` is never consulted. The hole: the invitation was addressed to an EMAIL; a registrant who controls neither the mailbox nor a verified stamp can accept a membership meant for the email's real owner — no token needed (the P89 claim path at least demands the emailed token; the accept path demands nothing but the account). The P154 claim gate (`email_not_verified`, typed, remedy-in-message) is the exact template. |
| **M-09** (audit 1) — partial-exemption completion | Med | **FORWARD (§4)** | No `ES33`/reg-33 handling in `calculation_service`; unchanged. A statutory computation lane — its own sprint. |
| **M-12's remainder** — the per-org `require_mfa_for_roles` knob | Med | **FORWARD (§4)** | The global privileged-role enforcement landed (P150); the per-org setting needs a schema rung + settings surface + multi-seam enforcement. |
| **L-04** — quarterly anchor consistency | Low | **FORWARD (§4)** | The generator's anchoring unchanged since the audit. |
| **L-07/L-08** — the RC attribution seam; the debit-note sign | Low | **FORWARD (§4)** | Unchanged; L-08 needs an IRAS-form domain confirmation first. |
| **I-02** (both reports) — the docs index + pre-P100 archive | Info | **FORWARD (§4)** | The docs corpus is unchanged in size class (270+ files). |
| L-10/I-01 — the ATOMIC_REQUESTS doc rule; the metric reconciliation | Low/Info | **FORWARD (§4)** | Unchanged. |
| M-01 (audit 2) | Med | **CLOSED (P145)** — the corrected entry stands | `token_hex(16)` re-verified at source in the P154 session; the register stays corrected. |
| M-03 (audit 2) / M-07 (audit 1) | Med | **CLOSED (P154)** | The verification-gated claim + the reviewer≠filer segregation gate — landed at `f512da34`; the e2e claim journey walks the verify step. |

**The honest conclusion:** the two genuinely-open items that fit one NO-schema-rung
sprint are **M-07 (audit 2)** — the register's only remaining FEATURE lane with its
DDL already staged — and **L-06 (audit 1)** — the small typed-gate class the audit's
own remedy names. The P87-accept rider closes the M-03 reasoning loop at the one
remaining unverified-identity binding seam. They are this sprint's three lanes.

---

## 1. Leg A — the turnover monitor (audit 2's M-07; NO schema rung — the DDL exists)

1. **The model** (`apps/core/models/threshold_snapshot.py`): `ThresholdSnapshot(TenantModel)`
   mapped to the existing DDL — `managed = False`, `db_table = 'gst"."threshold_snapshot'`
   (the `gst"."return` precedent); org FK, snapshot_date, rolling_12m_revenue,
   threshold_amount, threshold_pct, alert_level, created_at. Registered in the
   models `__init__` (the census UNCHANGED at 39/129/34 — the table pre-exists).

2. **The service** (`apps/gst/services/turnover_monitor_service.py`):
   - `compute_turnover(org_id, as_of=None)` — the READ: the rolling 12-month taxable
     turnover via `GSTCalculationService.get_f5_box_amounts` over the trailing
     365-day window (Box 1 + Box 2 — standard-rated + zero-rated supplies, the IRAS
     taxable-turnover basis; the same audited compute the F7 proposal rides — one
     implementation, one truth); the PROSPECTIVE view: the trailing 90-day Box1+2
     × 4 (the annualized run rate); `threshold = Decimal("1000000")` (the DDL's own
     default — a named service constant, the P100 doctrine); the two pcts; the
     alert level per the DDL's own vocabulary: **CRITICAL** = retrospective ≥ 100%
     (the liability crossed on actual evidence — the IRAS 30-day clock), **WARNING**
     = prospective ≥ 100% (the expected-liability rule), **WATCH** = either ≥ 80%
     (the audit's notify band), **NONE** otherwise. Returns the plain dict —
     `{as_of, rolling_12m_taxable, prospective_annualized, threshold,
     retrospective_pct, prospective_pct, alert_level, monitored}` where `monitored =
     not org.gst_registered` (the DDL comment's own scope: the monitor targets
     non-GST-registered businesses).
   - `record_snapshot(org_id, as_of=None)` — the WRITE: upsert on
     `UNIQUE(org_id, snapshot_date)` (same-day re-record updates, never duplicates);
     the DB audit trigger (`trg_audit_threshold_snapshot`) lands the audit row the
     audit's remedy demands — no app-level emit needed.
   - `record_all_org_snapshots()` — the sweep for the beat task: every org with
     `gst_registered = False`; returns the recorded count for the beat log.

3. **The task** (`apps/gst/tasks.py` — the `apps.peppol.tasks` precedent, the
   domain-app tasks module): `@shared_task record_turnover_snapshots` → the sweep.
   Seeded monthly via `scripts/seed_beat_tasks.py` THE_TASKS (the `pdpa-token-purge`
   row pattern — 30 days, IntervalSchedule) — the "automated" half of the audit's
   remedy. Idempotent by the upsert; safe to re-run.

4. **The views** (`apps/gst/views.py` + `urls.py`):
   - `GET /api/v1/{org_id}/gst/turnover-status/` — the READ (IsOrgMember): the live
     compute + the latest snapshot row (the P144 read-only doctrine — a GET never
     writes).
   - `POST /api/v1/{org_id}/gst/turnover-snapshots/` — the RECORD (CanFileGST — the
     GST-surface convention): records today's snapshot, returns the row + the
     compute context.

5. **The web half**: the GST F5 tab gains the turnover banner (the
   `useGSTDeadlines` hook pattern — a `useTurnoverStatus` hook + the
   `endpoints.gst(orgId).turnoverStatus/…` keys): for `monitored` orgs at
   WATCH+ it renders the level chip + the pct + the IRAS copy ("compulsory
   registration within 30 days of exceeding S$1M" at ≥100%; "approaching the
   threshold" at WATCH); NONE and registered orgs render nothing (quiet surfaces).

6. **The tests (RED first)** — `tests/gst/test_turnover_monitor_p155.py`:
   (1) an in-window APPROVED 9% invoice feeds rolling_12m_taxable (the box basis);
   (2) an out-of-window document excluded; (3) a SALES_CREDIT_NOTE nets the window
   total (the sign convention); (4) the level matrix — NONE <80, WATCH at
   80/99, WARNING at prospective ≥100, CRITICAL at retrospective ≥100 (boundary
   rows at exactly 80.00/100.00); (5) the registered org reports `monitored:
   False` (compute still works — informational); (6) the upsert — two same-day
   records leave one row (UNIQUE honored, values updated); (7) the sweep records
   only unregistered orgs; (8) the audit trigger's row exists after a record
   (the +audit-row remedy half); the view pair: (9) the GET shape + permission
   (403 for the org-outsider); (10) the POST records + the CanFileGST gate.
   The vitest batch (the dialog-suite pattern): the banner renders at
   WATCH/CRITICAL with the pct + the IRAS copy; hidden at NONE; hidden for
   registered orgs.

## 2. Leg B — the silent-default hard-fail (audit 1's L-06; NO schema rung)

1. **The service gate** (`calculate_document_gst`): `default_rate: Decimal | None =
   None`. A line dict with NO explicit `rate` key AND `default_rate is None` → the
   typed `ValidationError(code="gst_rate_missing")` naming the offending line (id
   when present) with the remedy in the message (name a rate per line or pass an
   explicit `default_rate`). Lines WITH an explicit rate — including `"rate": 0`
   (zero-rated) — unchanged. An EXPLICIT `default_rate` keeps working (the
   documented pure-arithmetic-preview contract, now opt-in rather than silent).
   `DEFAULT_GST_RATE` the constant RETIRES (the audit's "remove the silent
   default" — nothing may reference it).
2. **The view** (`GSTCalculateDocumentView`): the silent `"0.09"` default dies —
   `default_rate` passes through as `None` when the client sends none; a
   code-less rate-less payload now surfaces the typed refusal at the API. The
   code-resolving path (a line with `tax_code_id` gets its server-side resolved
   rate) is untouched.
3. **The tests (RED first)** — `tests/gst/test_gst_rate_missing_p155.py`:
   (1) a rate-less code-less line + no default → the typed refusal (code +
   remedy + the line named); (2) an explicit `default_rate` passes (the opt-in
   contract); (3) per-line explicit rates pass with no default; (4) `"rate": 0`
   passes (the zero-rated pin); (5) the endpoint shape — the 400 body carries
   `gst_rate_missing`; (6) a code-resolved line with no explicit rate passes
   (the resolved-rate injection unchanged). The honest churn re-pins: the
   existing preview-suite fixtures that relied on the silent default get
   explicit rates (audit-reported at execution time; re-pinned per the P150
   conftest precedent).

## 3. The rider — the P87-accept gate (the register's item 8; the P154 claim gate's template)

1. **The gate** (`membership_service.accept_membership`): after the identity check,
   before the accept write — `user.email_verified_at is None` → the typed
   `ValidationError(code="email_not_verified")` whose message carries the verify
   remedy (the `POST /auth/verify-email/` resend + the emailed link — the P154
   claim gate's exact copy class). The membership is NOT consumed (stays pending —
   the same non-destructive refusal the claim gate lands).
2. **The tests (RED first)** — `tests/core/test_accept_verified_gate_p155.py`:
   (1) the unverified accepter refused (typed code + still pending + idempotent
   re-accept after verify passes); (2) the verified accepter passes (zero
   regression); (3) the already-accepted membership's idempotence unaffected
   (the early-return path precedes the gate); (4) the endpoint shape (the 400
   body carries the code). The e2e churn check: the invitations spec's accept
   journeys (if any accept without the verify walk) re-pinned per the P154
   claim-journey precedent.

## 4. Forward (registered, not executed)

1. **M-09** (audit 1) — the partial-exemption completion (reg-33 numerator / reg-35 / incidental deduction / the longer-period adjustment).
2. **M-12's remainder** — the per-org `require_mfa_for_roles` setting (a schema rung + the settings surface + login/refresh enforcement).
3. **L-04** — the quarterly anchor consistency.
4. **L-07/L-08** — the RC direct-attribution seam; the debit-note sign confirmation (the IRAS-form check first).
5. **I-02** — the docs index + the pre-P100 archive.
6. **L-10/I-01** — the ATOMIC_REQUESTS partial-write documentation rule; the metric reconciliation.
7. The turnover monitor's prospective refinement (operator-declared projections vs the run-rate annualization — a design call for a later sprint; the run-rate basis is disclosed in the API guide).

## 5. The verification matrix (the sprint's standing gate)

pytest green (2703 + ~14 the Leg A suite + ~6 the Leg B suite + ~4 the rider ≈ **2727**) · vitest green (1047 + ~4 the banner suite ≈ **1051**) · tsc 0 · eslint 0 · ruff 0 · mypy ratchet OK (702, never grown) · e2e:full 86/86 · rls_smoke 13/13 · the corpus gate 4/4 (the manifest + badge surfaces — computed by Python, never hand-typed) · mobile-nav 17/17 + translate PASS (verdict #114) · env sweep zero drift · the screenshots (session 320: the canonical 8 at **1664-1671** + the sprint's own surface **1672** the turnover banner at CRITICAL — a real compute over a real substrate) · the API guide **3.88.0** (the three new surfaces: the turnover-status/snapshots pair + the `gst_rate_missing` refusal + the accept gate) + the P155 addendum · both posters · the CHANGELOG 3.88.0 · the Docker batch (the in-step version pin; the census UNCHANGED 39/129/34) · the DEPLOYMENT §16 P155 row · the sandbox skill's §8 counts + the §8a lessons (the xdist per-worker-DB trap) · `docs/session_320.md` + the worklog entry.
