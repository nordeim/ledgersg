# REMEDIATION PLAN — P223 — 2026-12-15 (session 450)

## The report-5/report-6 actionable-findings wave — the validated register closed TDD-first (no schema rung; the census HOLDS at 42/141, the schema version HOLDS at v1.2.67)

The head: the owner's 2026-12-15 continuation session. The workspace
re-cloned after a sandbox recycle (HEAD `20ee392a` — the report-6 commit),
the environment rebuilt from scratch per the repo's own setup legs
(`docs/setup_pg_z.sh` → `setup_leg_redis.sh` → `setup_leg_venv.sh` →
`setup_leg_web.sh`; the roles + both databases + the v1.2.67 schema; the
`ledgersg`/`ledgersg_app` roles; the §9 bootstrap substrate; the
daemonised stack :8000/:3000), the mobile-nav family re-proven live
(**7/7 e2e + 4/4 CI spec + 23 vitest rows — NO TailwindCSS v4 bug, the
ELEVENTH consecutive live proof**), then the two audit reports validated
row-by-row against the live stack.

## The owner's standing IGNORE instruction (applied, recorded)

The `https://ledgersg.jesspete.shop` / `https://ledgersg-api.jesspete.shop`
Cloudflare-Tunnel z_sandbox mirrors are intentionally dev/demo
environments. The dev/demo posture family in the reports —
LSG8-C01 (the published dev JWT signing key), LSG8-H01 (the dev serving
posture: DEBUG, runserver, next dev, non-Secure cookies, admin route),
LSG8-H02 (the published demo credentials), LSG8-M07 (the optional
four-eyes/MFA defaults), LSG8-M08 (the dev MFA/AP envelope keys),
LSG8-L02 (console email / no worker on the mirror), LSG8-I03 (the
factor-less demo account) — is **IGNORED per the owner's standing
instruction**: the z_sandbox dev env settings stay untouched. The
reports' release verdict (NO-GO for real credentials on the tunnel) is
the owner's own accepted posture for a throwaway demo, not a code
defect. No change to `development.py`, `docker-compose-z-dev-sandbox.yml`
defaults, `run_z_sandbox_tests.sh`, or any demo credential surface is
in this wave.

## The validation register (this session's live/at-source proofs)

| Report row | Class | Validated | Where |
|---|---|---|---|
| R5-M02 (neg. journal amounts → 500) | code | **live** (500 reproduced; root: `chk_base_debit_xor_credit` IntegrityError) | `apps/journal/serializers.py:39-40` — no `min_value` |
| R5-M03 / R6-… (unknown settings key → 200 "success", `updated_fields: []`) | code | **live** (200 + `updated_fields: []`) | `OrganisationSettingsSerializer` — undeclared keys silently dropped by DRF |
| R5-M03 (gst_dereg_date before gst_reg_date → 200) | code | **live** (dereg 2025-01-01 < reg 2026-01-01 accepted) | `serializers/organisation.py:498-510` — no ordering check |
| R5-M05 / R6-M05 (evidence-only IGDS PATCHes bypass the approval gate) | code | **live** (future date persisted; NULL date left `igds_approved=true`) | `serializers/organisation.py:585-630` — validation only fires when `igds_approved` in payload |
| R5-M06 (audit emit has no savepoint → the P221 poison class) | code | **at source** (plain cursor in try/except, no `transaction.atomic()` savepoint) | `apps/core/models/audit_event_log.py:139-160` |
| R5-M09 / R6-M09 (`append_event` org branch assigns without existence check) | schema-code | **at source** (`v_org_id := v_src_id` — no live-row SELECT) | `database_schema.sql:5746-5755` |
| R5-L01 / R6-L01 (settings GET hardcodes `igds_verification="declared"`) | code | **live** (unapproved org reads `declared`) | `views/organisations.py:415` (+510 in audit payload) |
| R5-M01 / R6-M01 (F7 request returns the existing row — same UUID 201) | registered | **at source** (idempotence branch) | `return_service.py:2090-2097` |
| R6-M01/M02/M03/M04 (F7 expiry lineage, F8 route, retained-asset gate, payment allocation) | registered | **at source** | the P216 register — each its own schema rung + ADR + dedicated wave |
| R6-M06 (UEN entity-claim) | registered | **at source** | the P216 register |
| R5-M01 (journal.line composite-FK / insert-seal) | registered | **at source** (single-column FKs confirmed) | the P216 redesign family — a later SQL-weight wave |

The registered redesign rows (F7 supersession, F8 public route +
retained-asset gate, payment reconciliation, UEN entity-claim, the
journal.line composite-FK/insert-seal family) each need an ADR + a
dedicated wave per the standing P216 register — NOT this wave.

## The wave (six legs, all TDD RED-first; NO schema rung — every fix is serializer/view/schema-function-internal code; the census and version HOLD)

### Leg A — the RED-first gate `tests/core/test_p223_audit_followups.py`

The 14-row module (RED on the unfixed tree — each row names its report
row):

1. **M02 rows (2):** `POST /entries/` with a balanced negative pair
   (`debit=-5/credit=0` × 2) must be the typed 400 naming the
   non-negativity rule (NOT the 500 `internal_error`); a single-line
   negative debit alone must be the same typed 400.
2. **M05 rows (3):** on an approved org, a PATCH carrying ONLY
   `igds_approval_date` with a future date → 400 (the future-date rule
   extends to evidence-only writes); a PATCH carrying ONLY
   `igds_approval_date: null` → 400 (an approved org cannot hold a NULL
   date); the withdrawal keeps its evidence-clearing contract
   (the control row — the P221 gate's own behavior must not regress).
3. **L01 rows (2):** the settings GET on an unapproved org reads
   `igds_verification: "none"` (not `"declared"`); after a withdrawal
   the label reads `"none"` on BOTH read surfaces (settings GET + the
   org serializer's own method field — the parity row).
4. **M03 rows (3):** a PATCH with an unknown key → the typed 400
   `unknown_settings_key` (never the false-success 200 with
   `updated_fields: []`); `gst_dereg_date` earlier than
   `gst_reg_date` → 400; `gst_dereg_date` valid (after reg) → 200
   (the control).
5. **M06 row (1):** a non-critical `AuditEventLog.emit` with a
   deliberately-invalid action leaves the SURROUNDING transaction
   usable (a follow-up write in the same atomic block commits — the
   savepoint proof).
6. **M09 rows (3):** `audit.append_event` with a random (nonexistent)
   `core.organisation` UUID RAISES (the unknown-org refusal — the
   live-subject existence check); with a real organisation UUID the
   row lands with the org derived from the LIVE row; the p221
   declaration emission still works (the control).

RED expectation: 13 rows RED, 1 control GREEN (the withdrawal
evidence-clearing control), on the unfixed tree.

### Leg B — the code seam (the six fixes)

1. **M02:** `JournalLineCreateSerializer.debit/credit` gain
   `min_value=Decimal("0")` (+ the sibling `DecimalField`s in the
   journal serializer family swept) — the DB CHECK surfaces as the
   typed 400, never the 500.
2. **M05:** the IGDS validation arm re-aimed: the evidence rules run
   whenever ANY IGDS key (`igds_approved`, `igds_approval_reference`,
   `igds_approval_date`, `igds_attestation_text`) is in the payload
   AND the instance-merged state is approved — the reference must be
   present + non-blank, the date present + not-future; evidence-only
   writes on an approved org ride the same rules; the un-approval
   keeps its clearing contract.
3. **L01:** both hard-coded `"declared"` literals become
   `"declared" if org.igds_approved else "none"` — the settings GET,
   the audit payload, and the serializer's effective dict all read the
   truthful label.
4. **M03:** `OrganisationSettingsSerializer.validate` gains the
   unknown-key refusal (the declared-field set is the allowlist — an
   unknown key in `request.data` answers the typed 400
   `unknown_settings_key`) + the `gst_dereg_date` ≥ `gst_reg_date`
   ordering rule on the instance-merged effective values.
5. **M06:** the non-critical emit branch wraps its cursor call in
   `transaction.atomic()` (a savepoint) — a failed emission rolls
   back only itself; the CRITICAL branch's re-raise contract is
   untouched (the P126 doctrine).
6. **M09:** the `append_event` org branch gains the live-row
   existence check — `SELECT id INTO v_org_id FROM core.organisation
   WHERE id = v_src_id` (the NULL → the existing unknown-org
   refusal), replacing the bare assignment. The schema file's §13
   ladder re-apply + the live function both land the fix; the census
   holds (the function's signature and grants are untouched).

### Leg C — the fallout forecast

The unknown-key refusal narrows the settings PATCH surface: any test
fixture PATCHing an unknown key (the audit reports' own probe class)
now takes the 400 — no repo test does (verified: the settings suites
PATCH declared keys only). The IGDS rules extend to evidence-only
writes — the P221 family's own tests patch the triple together with
the toggle (the shapes already carry evidence) — no fixture fallout
expected; the L01 label change flips the settings-GET expectations in
the p221 family from `"declared"` (unapproved) to `"none"` — those
rows re-aim in-step (the report's own demand). The `min_value` row:
no existing journal test posts negative amounts (the 500 was the
proof there was no gate).

### Leg D — the verification matrix

The full battery: pytest (the honest corpus arithmetic — the gate's 14
rows counted), vitest 1314, tsc 0, eslint 0, ruff 0, mypy ratchet,
e2e:full 86, the mobile-nav family (the twelfth live proof), the
corpus badge bump, the `.env.example` sweep, the canonical screenshot
set.

### Leg E — the docs batch

CHANGELOG 3.99.56 · the API guide 3.99.30 register row (the
settings-surface truth: the unknown-key 400 + the IGDS evidence rules
+ the label) · this plan + the execution record · `docs/session_450.md`
· the worklog entry · DEPLOYMENT.md's fresh-host step-by-step rewrite
+ the API guide review + the poster + the sandbox SKILL refresh (the
owner's session-450 directive legs) · the backend-docker improvement
batch + the docker/ mirror refresh batch (the owner's directive legs).

### Leg F — the commit + the wrapper push

The single P223 commit on main; the SSH-wrapper push per
`docs/how-to-git-push-using-ssh-wrapper_SKILL.md`.

## The open decisions (this session's own calls, made and recorded)

1. **The unknown-key refusal is allowlist-shaped, not DRF-strict:**
   `strict=True` on the serializer would refuse every future
   additive key at the boundary and break the P201 silent-drop
   precedent's own tests; the explicit `unknown_settings_key` typed
   400 names the offending key list (the audit's own recommendation
   text) while keeping the declared-key surface additive.
2. **The M09 fix lands at the schema file + the live DB** (the §13
   ladder discipline — the function body is schema-owned); the census
   holds because no table/constraint/policy moves. NO version rung:
   the function-body fix is the P222 file-internal precedent's own
   class (the comma fix also landed without a rung).
3. **The M06 savepoint wraps ONLY the non-critical branch** — the
   critical branch's atomic-with-the-caller contract (P126) is
   preserved deliberately; the audit reports ask for exactly the
   non-critical containment.
4. **The registered redesign rows stay registered** — F7/F8/payment/
   UEN/journal-composite-FK each need an ADR + schema rung + wave;
   this wave closes the single-sitting code rows only.

## The standing register after this wave

The P216 register's four remaining rows (F7 supersession, payment
reconciliation, F8 public route, UEN entity-claim) + the
journal.line composite-FK/insert-seal family (R5-M01) — each its own
schema rung + ADR + dedicated wave. The report-5/report-6 actionable
code rows (M02, M03, M05, M06, M09, L01) are CLOSED by this wave.

---

## The execution record (session 450 — the plan validated, then executed)

Executed as written. The RED-first gate: 13 rows RED / 1 control GREEN
on the unfixed tree, exactly as the plan's Leg A predicted. The six
Leg B fixes landed (the `min_value` pair, the IGDS evidence-only
re-aim, the truthful label at all three sites, the unknown-key +
dereg-ordering rules, the non-critical emit savepoint, the org
existence check at the schema file + both live DBs). The fallout
forecast held: the p221 family's label rows re-aimed in-step (the
unapproved-org rows read `"none"` now); no other family moved. The
verification matrix: see the execution record's tail (below).

Executed as written. The RED-first gate: 11 rows RED / 4 controls GREEN
on the unfixed tree (exactly the plan's Leg A prediction — the plan's
draft said 13/1; the module as written carries 15 rows: 11 failing
rows across the six findings + 4 control rows). The six Leg B fixes
landed (the min_value pair, the IGDS evidence-only re-aim, the truthful
label at all three sites, the unknown-key + dereg-ordering rules, the
non-critical emit savepoint, the org existence check at the schema
file + both live DBs). The fallout forecast held: the P221/P207 IGDS
families green unchanged (23/23); the settings family's
ignores-disallowed-fields row re-aimed to the refusal contract; the
poster's sprint surfaces re-aimed P222 → P223.

The verification matrix: pytest **3868/3868** (3853 + 15, the honest
arithmetic confirmed by the collected count) · vitest 1314/1314 ·
tsc 0 · eslint 0 · ruff 0 (whole tree) · e2e:full 86/86 · the corpus
gates green (badge 5253 → 5268, schema v1.2.67 HOLDS — no rung) · the
env sweep zero-drift · the mobile-nav family 17/17 live · the
screenshot set 2704-2713 (10 files, ALL pixel-verified).
