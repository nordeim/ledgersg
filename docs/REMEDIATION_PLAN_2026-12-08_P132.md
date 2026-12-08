# Remediation Plan — P132: the AP-secret rotation runbook + the CSV companion disclosure + the emit classification table + the audit-coverage core/gst rung (audit 2's M-06 + M-07 + M-02 + M-01's second rung)

> **Date:** 2026-12-08 · **Sprint:** P132 · **Session:** 275
> **Source register:** the two 2026-12-08 independent audits (committed
> `b8e097fc`, both auditing HEAD `314620ed` = the P127 tree;
> re-validated finding-by-finding in the P128 plan's §0 ledger; the
> P130/P131-relevant rows re-validated in the P130/P131 plans' §0
> ledgers). This sprint executes the P131 forward register's first
> item **whole** — audit 2's M-06 + M-07 + M-02 (the three
> medium-grade register items that each fit one sprint leg) **plus
> M-01's second ladder rung** — the M-01 leg rides the ONE schema
> rung **v1.2.28**:
>
> - **Audit 2's M-06 (Medium).** "Storecove AP secret envelope:
>   rotation/scope runbook thin … rotation procedure, per-env
>   separation, and missing-key boot behaviour not evidenced in
>   surfaces read … Impact: painful rotation under pressure;
>   confusing boot failure. Fix: key-gen/rotation/dual-read runbook
>   + boot fail-closed check + startup test."
> - **Audit 2's M-07 (Medium).** "changed_fields gap absent from CSV
>   export (disclosed) … 246 NULL-delta rows disclosed on API/UI but
>   not in CSV (strict-consumer compat rationale explicit) … Impact:
>   CSV-based auditors inherit the silent gap. Fix: companion
>   disclosure (bundle README or documented envelope-query
>   convention); keep CSV bytes stable."
> - **Audit 2's M-02 (Medium).** "App audit emit stays fail-open for
>   non-critical rows (partially remediated) … full call-site
>   classification not re-verified here … Fix: publish the
>   classification table, default new security-adjacent emissions to
>   `critical=True`, metric/alert on all emit failures."
> - **Audit 2's M-01 (Medium, the second ladder rung).** "DB audit
>   coverage 14 of ~36 mutating tables … Fix: continue ladder
>   documents → journals → payments → banking, each with a RED-first
>   direct-SQL test." The P131 rung closed banking/invoicing (14 →
>   18). This rung: the core-domain tables the register named
>   (app_user, exchange_rate, document_sequence, organisation_
>   setting) + the gst-domain remainder (threshold_snapshot,
>   organisation_peppol_settings) — the coverage goes **18 → 24
>   tables**.
>
> **Baseline reproduced before any change (this session — the sandbox
> survived the recycle: PG 17 + both DBs + the venv + node_modules +
> chromium; both dev servers up, the health endpoint green against
> the intact canonical substrate):** backend **2192** (55.15s) ·
> vitest **932/932** (151.27s) · tsc **0** · eslint **0 errors / 0
> warnings** · ruff **0 tree-wide** · mypy ratchet **682≤823** · env
> sweep **zero drift** · mobile-nav **17/17 — the EIGHTY-NINTH
> consecutive verdict: NO TailwindCSS v4 bug**.

## 0. The validation ledger (this session's re-validation of the four P132 findings at the P131 tree)

Re-checked finding-by-finding at HEAD `241c7534` (the P131 tree +
the user's session-log commits) before planning:

| ID | Sev | Status at P131 | This session's re-validation |
|---|---|---|---|
| audit 2 M-06 | Medium | OPEN — this sprint | `common/ap_crypto.py` (the P97 envelope) is real and fail-closed AT USE: `seal()` refuses without `AP_ENCRYPTION_KEY`; `unseal()` raises the typed `ap_credential_undecryptable` on a rotated key (grep-verified, L26–72). The credential lives on `gst.organisation_peppol_settings.access_point_api_key` (sealed at every model save; `transmission_service.py:413` unseals at send). **The three named gaps are all real:** (1) NO rotation runbook anywhere in `docs/` (grep: "rotation" surfaces only the TOKEN_THEFT/refresh-token docs — nothing on the AP envelope); (2) NO boot check — `config/settings/production.py` registers E095 (super-role), E096 (placeholder password), the P130 TRUSTED_PROXIES import-time gate — grep for AP_ENCRYPTION there: ZERO hits; a production host with sealed rows and a missing/wrong key boots GREEN and fails confusingly at the first transmission; (3) NO dual-read — `unseal()` tries exactly one key, so a rotation bricks every sealed row until each is re-saved (the typed error's own message says "a rotated key needs re-sealing" — with no documented path to do it). Confirmed. |
| audit 2 M-07 | Medium | OPEN — this sprint | `apps/core/views/audit_log.py` — the P127 disclosure lives in the API envelopes (`field_level_deltas_from`, L74–84) and the settings-card banner; the CSV export (L128–188) carries **no companion disclosure of any shape**: no header, no comment line, no response header (grep on the export view for the cutoff: zero hits outside the list view's own comment, L70–73, which records the byte-identical rationale). The gap the audit names is exactly live: a CSV consumer downloads the bundle and has no machine-readable signal that rows before the cutoff carry NULL deltas. Confirmed. |
| audit 2 M-02 | Medium | OPEN — this sprint | The emit census re-run (grep `AuditEventLog.emit(` in apps/ + common/, tests excluded): **18 call sites** across 10 files. Exactly ONE passes `critical=True` (membership_service.py:182, the P126 leg). The security-adjacent sites that fail-open today: `pdpa_service._emit_pdpa_audit` (L641–649 — wraps emit in its own `except: log` swallow, so even a critical=True would be swallowed), `breach_log_service._emit_breach_audit` (L60–95, same swallow), `email_invitation_service` ×2 (L194 CREATE email_invitation + L283 CREATE user_organisation on claim — direct calls, no swallow, both privilege-granting). All `_emit_pdpa_audit` call sites sit inside `with transaction.atomic():` blocks (L117/135, L163/167, L408/418, L529/530) and `log_breach` wraps its create+emit in one atomic block — the critical flip is transaction-safe. No classification table exists in any doc (grep: no surface enumerates the 18 sites). Confirmed. |
| audit 2 M-01 (rung 2) | Medium | OPEN — this sprint (the second rung) | The 18 covered tables (grep `CREATE TRIGGER trg_audit`): organisation, document, document_line, journal entry/line, gst return, payment, contact, account, tax_code, fiscal year/period, user_organisation, role, bank_account, bank_transaction, payment_allocation, document_attachment. The register's named next-rung tables verified in the DDL: `core.app_user` (L302 — NO org_id), `core.exchange_rate` (L506 — org_id ✓), `core.document_sequence` (L531 — org_id ✓), `core.organisation_setting` (L560 — org_id ✓), `gst.threshold_snapshot` (L941 — org_id ✓), `gst.organisation_peppol_settings` (L1470 — org_id ✓). **One shape finding:** `core.currency` (L488) carries NO org_id AND its PK is `code CHAR(3)`, not a UUID — `audit.log_change()` reads `NEW.id` (undefined_column → the function ERRORS on currency) and `audit.event_log.entity_id` is `UUID NOT NULL` (schema-verified) — currency is EXCLUDED from this rung (registered forward with the PK-shape rationale; a static ISO-4217 catalogue whose mutations are rare admin ops). **Two log_change() extensions the rung needs:** (1) the org-less fallback (`v_org_id := NEW.id` on undefined_column, schema L2516–2520) is CORRECT only for `core.organisation` (the row IS the org) — attaching the trigger to `core.app_user` would land the USER's id in the org_id column (a wrong org anchor, not a NULL); (2) `to_jsonb(NEW)` on app_user would persist the **Django password hash** into the immutable audit row — a NEW sensitive-data-at-rest surface the P97 envelope doctrine forbids. Both extensions ride the same v1.2.28 rung. Confirmed. |
| the remaining register rows (F-01 option 2, F-05/F-08/F-09, M-05, H-01 live half, H-02, H-03) | — | unchanged from the P131 §4 register | Not re-litigated — the P128–P131 §0 ledgers hold; the forward register order stands. |

## 1. The design (the legs, TDD RED-first — Leg A rides schema v1.2.28; B/C/D are app-level)

### A. The audit-coverage core/gst rung (audit 2's M-01, the second ladder rung)

**A1 — the log_change() extensions (the shared writer, CREATE OR
REPLACE).** Two surgical changes inside `audit.log_change()`:
1. **The org-less fallback fix** — the undefined_column branch
   becomes `IF TG_TABLE_NAME = 'organisation' THEN v_org_id :=
   NEW.id ELSE v_org_id := NULL END IF`. The organisation trigger's
   behaviour is byte-identical (the row IS the org — the existing
   special case, now guarded by name); every OTHER org-less table
   (app_user, and any future global) anchors `org_id = NULL` —
   the honest shape the schema's own comment already sanctions for
   pre-org LOGIN rows (§audit.event_log, P11/M-8). The org-scoped
   tables never reach the branch (NEW.org_id resolves).
2. **The app_user redaction** — for `TG_TABLE_NAME = 'app_user'`,
   both `v_old_data` and `v_new_data` drop the `password` key
   (`to_jsonb(NEW) - 'password'`): the FACT of a password change
   stays auditable (`changed_fields` still lists `password`; the
   docstring-level doctrine "the hash is never an audit payload"),
   but the hash itself never lands in the immutable trail. The
   security-state columns the P101/P104 seam tracks
   (`failed_login_attempts`, `locked_until`, `email_verified_at`)
   ride the row unredacted — they are the auditable facts.

**A2 — the six triggers.** `trg_audit_app_user`,
`trg_audit_exchange_rate`, `trg_audit_document_sequence`,
`trg_audit_organisation_setting`, `trg_audit_threshold_snapshot`,
`trg_audit_organisation_peppol_settings` — each `AFTER INSERT OR
UPDATE OR DELETE` → `audit.log_change()` (the P126/P131 DROP+CREATE
pattern, the §13-ladder idempotence). The DB audit coverage goes
**18 → 24 tables**: app_user (the auth-identity mutations — the
direct-SQL class the audit named), the FX globals, the numbering
sequence, the org settings, the GST threshold snapshots, the Peppol
credentials row. `core.currency` is EXCLUDED and registered forward
(non-UUID PK vs `entity_id UUID NOT NULL` — a deliberate design
decision, not a gap; the static ISO-4217 catalogue).

**A3 — the tests.** `tests/audit/test_trigger_coverage_p132.py`
(the P131 file's conventions): the schema census (the six
DROP+CREATE pairs ship; the changelog names v1.2.28); per-table
RED-first direct-ORM rows (a direct write lands the CREATE row; the
UPDATE lands the changed-field diff; the DELETE row survives as
evidence); the org attribution (the five org-scoped tables anchor
the row's org; **app_user anchors NULL** — the A1 fallback pin);
**the redaction rows** (an app_user UPDATE row's old/new data
carries NO `password` key, while `changed_fields` still records the
password-change fact); the log_change extension pins (the
organisation trigger's org anchor is UNCHANGED — the
byte-identical regression row).

### B. The AP-secret rotation runbook + the boot fail-closed check (audit 2's M-06)

**B1 — the dual-read knob.** `AP_ENCRYPTION_KEY_PREVIOUS` (base.py,
default empty; the env template gains the key — the sweep gate's
contract). `common/ap_crypto.py`: `seal()` stays primary-only (new
writes rotate forward); `unseal()` tries the primary, then on
`InvalidToken` the previous key (the rotation window: old rows keep
transmitting); the typed `ap_credential_undecryptable` fires only
when BOTH keys fail. The docstring carries the rotation procedure.

**B2 — the boot fail-closed system check.**
`config/settings/production.py` gains `check_ap_encryption_key`
(`@checks.register("database")`, the E095/E096 convention — the
compose container's own pre-runserver gate):
- the key set but NOT a valid Fernet key → `ledgersg.E097` (the
  envelope is misconfigured — every seal would raise at use);
- the DB census finds sealed rows (`gst.organisation_peppol_settings
  WHERE access_point_api_key LIKE 'enc:%'`) and the key is empty →
  `ledgersg.E097` (the deployment holds credentials it cannot
  unseal — the confusing-first-transmission failure the audit named,
  now a fail-fast boot error);
- a sealed row that NEITHER key decrypts → `ledgersg.E097` (the
  rotation-drift catch: an incomplete rotation surfaces at boot,
  not at the first send);
- no sealed rows + no key → clean (Peppol unused — the platform
  runs; `seal()` still fails closed at use, the P97 doctrine).

**B3 — the runbook.** `docs/DEPLOYMENT.md` §12.6 "The Access-Point
secret envelope (rotation runbook — P132/M-06)": key generation
(the Fernet one-liner), the per-env separation rule (never reuse a
key across environments — the testing/dev throwaways are already
labelled), the four-step rotation procedure (generate → set the
KEY/PREVIOUS pair → boot green (the B2 check probes decryption) →
re-seal the rows (re-save each org's Peppol settings through the
app — the model save seals with the primary) → unset PREVIOUS), and
the failure modes (the E097 shapes + the runtime typed errors).

**B4 — the tests.**
`tests/security/test_ap_secret_rotation_p132.py` (the P95 fake-cursor
conventions + the P130 boot-check import conventions):
- the RED rows — `unseal` under a rotated key WITHOUT the previous
  key raises the typed error; the boot check (import-time shapes via
  `_import_production`) currently absent;
- the dual-read rows — the previous key unseals the old token; the
  new key seals (the primary-only rule); both-stale raises the typed
  error;
- the boot rows — invalid key → E097; sealed rows + empty key →
  E097; sealed rows + the working pair → clean; no rows + no key →
  clean; the unreachable-DB shape degrades exactly as E095 does (no
  silent swallow);
- the env-template row (`AP_ENCRYPTION_KEY_PREVIOUS` templated —
  the sweep contract) + the runbook doc-truth row (§12.6 exists,
  names the knob pair and the four steps — the P117 pin convention).

### C. The CSV companion disclosure (audit 2's M-07)

**C1 — the response-header companion.** `AuditLogExportView` sets
`X-LedgerSG-Changed-Fields-From: <ISO cutoff>` on the export
response when the host-level `AUDIT_CHANGED_FIELDS_FROM` is set;
absent (or empty) = full coverage. The header is the machine-
readable companion: a strict CSV consumer reads it with `curl -D`,
no CSV byte moves (the byte-stability rationale the P127 comment
records stays intact — the digest gate proves it).

**C2 — the docs.** The API guide (3.65.0 → 3.66.0) documents the
envelope-query convention: the export response carries the cutoff
header; the API envelope carries `field_level_deltas_from`; the CSV
body stays byte-stable by design. DEPLOYMENT §12 gains a
one-paragraph note (the CSV consumer's disclosure path).

**C3 — the tests.**
`tests/core/test_audit_log_export_companion_p132.py` (the P107
file's conventions): the RED row (the header is currently absent);
the present row (cutoff set → the header carries it); the absent
row (unset → no header); **the byte-stability row** (the digest of
the CSV body with the cutoff set == the digest with it unset — the
audit's own "keep CSV bytes stable" pinned as an executable gate).

### D. The emit classification table + the critical flips (audit 2's M-02)

**D1 — the critical flips (four sites).** The security-adjacent
emissions flip to `critical=True` (the P126 membership precedent —
the mutation and its audit row become atomic):
- `pdpa_service._emit_pdpa_audit` → `critical=True` AND the swallow
  wrapper drops (the helper re-raises; every call site is inside an
  atomic block — verified in §0) — the PDPA hard-erase/consent
  events are compliance-critical (an un-audited erase is exactly the
  accountability gap the s24 story forbids);
- `breach_log_service._emit_breach_audit` → same shape (the breach
  log row and its audit row atomic);
- `email_invitation_service` ×2 → `critical=True` (the invitation
  issue and the claim's membership row are privilege grants — the
  same class the P126 membership leg classified).
The observability sites stay fail-open BY DESIGN and are documented
as such: the auth LOGIN/LOGOUT/REGISTER emissions (a failed login
audit must never break the login — the `_emit_auth_audit` contract
the docstrings already carry), the banking emissions (the P131 DB
triggers cover those tables — the app row is observability on top),
the Peppol ACK emission (the state change persists; the trail row
is the copy).

**D2 — the classification table.** `docs/DEPLOYMENT.md` §12.7 "The
audit emit classification (P132/M-02)": the full 23-site census
(18 + the P131 override-evidence trigger pair counted separately) —
per site: the file, the action/entity, the class
(CRITICAL/observability), and the failure semantics (re-raise +
rollback vs log-and-continue). The default rule: any NEW emission
on a privilege-granting, destructive, or compliance-mandated
mutation starts `critical=True`; observability defaults stay
fail-open.

**D3 — the alerting convention.** No metrics seam exists in the
tree — the honest implementation is the documented log-keyed
convention (the §12.7 closing note): alert on the structured log
marker `"audit emission failed"` (ERROR = a critical emission
rolled a mutation back; WARNING = an observability row was dropped)
— the operator's grep/ingest pattern, documented where the operator
reads it.

**D4 — the tests.**
`tests/audit/test_emit_classification_p132.py`: the RED rows (the
four flips — each currently fail-open: a monkeypatched emit failure
is swallowed/survives; after the flip it re-raises and the caller's
atomic block rolls back — the P126 `test_emit_fail_closed_p126.py`
conventions); the doc-truth row (§12.7 exists; the table carries the
critical/observability classes; the alerting note names the log
marker — the P117 pin convention).

### E. The Docker-stack review round + the docs + corpus batch

**E1 — the Docker-stack review (the standing ask).** The four
deployment files (`apps/backend/docker-compose.yml`,
`apps/backend/docker-initdb/02-test-db.sh`,
`apps/backend/backend_api_service_docker.sh`,
`apps/backend/tests/check_docker_health.py`) re-reviewed against
the P93–P131 posture; any genuine defect repaired with the in-step
gate pin updates (the schema-header pin inside the p110 gate moves
to v1.2.28). The live build-and-boot proof stays deferred (no
Docker daemon in this sandbox — the P11/P93 constraint, verified
standing).

**E2 — the docs + corpus batch.** The P132 plan (this file) · the
CHANGELOG entry · the manifest bump (backend 2192 → 2192+N, web
932 unchanged, e2e 81 unchanged, badge recompute) + the corpus
surfaces (README badge/suites/Backend Suite row; CLAUDE Frontend
row; PAD Test Coverage row; DEPLOYMENT expected-count; the sandbox
skill §8 numbers) · the AGENTS/CLAUDE heads (CLAUDE 2.129.0) ·
DEPLOYMENT (the P132 revision preamble + **the §13 ladder rung
v1.2.27 → v1.2.28** + the §12.6 AP-secret rotation runbook + the
§12.7 emit classification) · the API guide 3.66.0 (the export's
companion header note — the envelope is additive; no endpoint
changes) · both posters' counts · the worklog + the session_275 log
rewrite. The `.env.example` sweep re-proves zero drift (the ONE new
env key this sprint: `AP_ENCRYPTION_KEY_PREVIOUS`).

## 2. The work items (TDD, RED-first)

- **A —** the RED coverage suite → the GREEN log_change extensions
  + the six triggers + the version bump (header + changelog + the
  7 in-step test pins + the p110 docker pin).
- **B —** the RED rotation/boot suite → the GREEN dual-read knob +
  the E097 boot check + the runbook §12.6 + the env-template key.
- **C —** the RED companion-header suite → the GREEN export header
  + the API-guide note.
- **D —** the RED classification suite → the GREEN four critical
  flips + the §12.7 table + the alerting note.
- **E —** the Docker review round + the docs + corpus batch
  (manifest bumped FIRST) + the verification matrix + the
  screenshots (the session-275 pair) + the worklog + the
  session_275 log rewrite.

## 3. The verification gate (POST-change, the full table)

**The schema refresh mechanics (the §4 discipline):** the test DB
(`test_ledgersg_dev`, disposable) gets the v1.2.28 blocks via the
idempotent rung application; the live dev DB (`ledgersg_dev`) gets
the SAME rung (never the full file — the §13 ladder warning). Both
re-verified by the coverage tests themselves.

pytest full ×2 (**2192+N**) · vitest **932/932** (the web tree is
untouched this sprint) · tsc 0 · eslint 0 errors / 0 warnings ·
ruff 0 tree-wide · mypy ratchet ≤823 (app code changes this sprint:
ap_crypto + the view/service files — the touched modules type
clean) · **e2e:full 81/81 ×2** (no API surface change; the
`/tmp/backend.log` truncation before each run, the §7a lesson) ·
rls_smoke 13/13 · the corpus gate (manifest bumped FIRST) · the
Docker static gates (the 58 docker-named tests, the p110 pin at
v1.2.28) · the doc-truth gates (re-run AFTER the doc batch) · the
env sweep (`AP_ENCRYPTION_KEY_PREVIOUS` templated — zero drift
otherwise) · the mobile-nav probe (the NINETIETH verdict) · the
screenshots (pixel-verified) · **schema v1.2.28** (the header + the
changelog + the §13 ladder rung; 35 domain objects / 117 policies
UNCHANGED — DML + triggers + the log_change CREATE OR REPLACE).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **Audit 2's M-01's remaining rungs** — the residual mutating
   tables: the transient security artifacts (`core.email_
   invitation`, `core.password_reset_token`,
   `core.email_verification_token`, `core.consent_record`,
   `core.pdpa_breach_log`, `gst.peppol_transmission_log`) and the
   `core.currency` PK-shape decision (the non-UUID PK vs the
   entity_id invariant — needs a deliberate design call, not a
   rung).
2. **Audit 1's F-01 option (2)** — the stronger blocking semantics ·
   **F-05** (the request-transaction I/O deferral — architectural)
   · **F-08** (CI permissions + SHA pins) · **F-09** (the
   demo-image hardening) · **I-03** · the dev host-split cookie
   alignment (audit 2's M-05).
3. **The M-03 surface rider** — the GST-UI-facing override query
   surface (a settings/GST panel listing the recent override rows
   with their tickets — the audit trail already carries the rows;
   the dedicated panel is presentation).
4. **The M-02 rider** — the emit-failure METRIC (the §12.7 note
   documents the log-keyed convention; a true metrics seam is a
   platform feature, registered, not faked).
5. **The H-01 live half** — the sandbox `DELIVERED` receipt: needs
   a daemon/network-equipped host (Storecove AP round-trip).
6. **The long-term register** (unchanged): audit 2's **H-02**
   MFA/TOTP/WebAuthn + step-up + breach-corpus screening · **H-03's**
   export-consumer propagation legs · the live Docker build proof ·
   IRAS API filing.
