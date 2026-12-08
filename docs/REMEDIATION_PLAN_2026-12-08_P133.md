# Remediation Plan — P133: the audit-coverage transient security-artifact rung (the ladder's CLOSE) + the M-03 GST-UI override panel + the CI hardening + the demo-image hardening (audit 2's M-01's third rung + M-03's surface rider + audit 1's F-08 + F-09)

> **Date:** 2026-12-08 · **Sprint:** P133 · **Session:** 276
> **Source register:** the two 2026-12-08 independent audits (committed
> `b8e097fc`, both auditing HEAD `314620ed` = the P127 tree;
> re-validated finding-by-finding in the P128 plan's §0 ledger; the
> P130/P131/P132-relevant rows re-validated in those plans' §0 ledgers).
> This sprint executes the P132 forward register's first item **whole**
> — audit 2's **M-01's remaining rungs** (the third ladder rung + the
> core.currency PK-shape design call that CLOSES the ladder) — **plus**
> the register's named small legs: audit 2's **M-03's surface rider**
> (the GST-UI override panel) and audit 1's **F-08** (CI permissions +
> SHA pins) and **F-09** (the demo-image hardening):
>
> - **Audit 2's M-01 (Medium, the third ladder rung + the close).**
>   "DB audit coverage 14 of ~36 mutating tables … Fix: continue ladder
>   documents → journals → payments → banking, each with a RED-first
>   direct-SQL test." The P131 rung closed banking/invoicing (14 → 18);
>   the P132 rung closed core/gst (18 → 24). This rung covers the
>   **transient security-artifact tables** the P132 §4 register named
>   (email_invitation, password_reset_token, email_verification_token,
>   consent_record, pdpa_breach_log, peppol_transmission_log) — the
>   coverage goes **24 → 30 tables** — and then SETTLES the residual
>   design call: the four deliberate exclusions are named and pinned
>   (audit.event_log — the trail itself, recursion; core.currency — the
>   CHAR(3) PK static ISO-4217 catalogue; coa.account_type +
>   coa.account_sub_type — the SMALLINT PK static reference catalogues),
>   so the ladder is **CLOSED: 30 of 34 tables, the remainder
>   documented as the final design posture** (not a gap).
> - **Audit 2's M-03 (Medium, the surface rider).** "operator override
>   is session GUC … with no described alert/approval/audit row … Fix:
>   emit audit row + alert on override fire, require ticket reference,
>   surface in GST UI." The P131 leg shipped the ticket gate + the
>   PERIOD_LOCK_OVERRIDE evidence row; the remaining named half is the
>   **GST-UI surface** — a settings panel listing the recent override
>   rows with their tickets.
> - **Audit 1's F-08 (Low).** "CI hardening gaps … `grep permissions`
>   returns no match … All actions are pinned to mutable tags … Fix:
>   Add `permissions: { contents: read }` at the top; pin actions by
>   commit SHA with Dependabot for updates."
> - **Audit 1's F-09 (Low).** "Single-container (Hugging Face) image
>   diverges from the documented hardened posture … A published default
>   DB password is baked into the image, local sockets are `trust`, and
>   the password is concatenated into SQL … Fix: Require `DB_PASSWORD`
>   at start (fail if unset), use `psql -v` variables with `:'pw'`
>   quoting, scope `trust` to the postgres OS user, and state in the
>   image docs that it is demo-only."
>
> **Baseline reproduced before any change (this session — the sandbox
> survived the recycle: PG 17 + both DBs + the venv + node_modules +
> chromium; both dev servers up, the health endpoint green against the
> intact canonical substrate):** backend **2235** (57.20s) · vitest
> **932/932** (149.93s) · tsc **0** · eslint **0 errors / 0 warnings** ·
> ruff **0 tree-wide** · mypy ratchet **682≤823** · env sweep **zero
> drift** · mobile-nav **17/17 — the NINETY-FIRST consecutive verdict:
> NO TailwindCSS v4 bug**.

## 0. The validation ledger (this session's re-validation of the four P133 findings at the P132 tree)

Re-checked finding-by-finding at HEAD `a52c265a` (the P132 tree + the
user's session-log commit) before planning:

| ID | Sev | Status at P132 | This session's re-validation |
|---|---|---|---|
| audit 2 M-01 (rung 3 + the close) | Medium | OPEN — this sprint | The 24 covered tables re-censused live (`CREATE TRIGGER trg_audit` = 24; the P132 six all present). The register's named next-rung tables verified in the DDL: `core.email_invitation` (org_id ✓, `token_hash CHAR(64)` — the sha256 hex of the single-use token), `core.password_reset_token` (NO org_id — user-scoped, org-less like app_user; `token_hash`), `core.email_verification_token` (NO org_id; `token_hash`), `core.consent_record` (org_id ✓), `core.pdpa_breach_log` (org_id ✓), `gst.peppol_transmission_log` (org_id ✓, `request_hash` is a payload digest not a secret). **The precise table census (live, both DBs): 34 domain tables / 24 trigger-covered / 10 uncovered** — the uncovered set re-derived exactly: `audit.event_log` (the trail itself — the recursion exclusion, long-standing by design), `coa.account_type` + `coa.account_sub_type` (SMALLINT PKs — the same PK-shape class as currency; static reference catalogues seeded by the bootstrap), `core.currency` (CHAR(3) PK), and the six rung-3 targets. **The token_hash redaction gap is real:** `audit.log_change()`'s P132 redaction block guards only `TG_TABLE_NAME = 'app_user'` (schema-verified) — attaching the trigger to the three token tables as-is would persist each row's `token_hash` into the immutable trail (a NEW sensitive-artifact-at-rest surface the P97 envelope doctrine forbids — the same class the P132 app_user password redaction closed). The extension rides the same v1.2.29 rung. Confirmed. |
| audit 2 M-03 (surface rider) | Medium | PARTIALLY — the P131 seam; the UI half OPEN | The seam is real and live: `audit.period_lock_override_evidence()` emits the dedicated row (`action='PERIOD_LOCK_OVERRIDE'`, org-anchored on the journal entry, `new_data` carrying `ticket`/`entry_date`/`moved_from`/`override_guc` — schema-verified). **The UI surface does not exist:** the settings audit-log card's action-filter dropdown enumerates 26 actions and does NOT list PERIOD_LOCK_OVERRIDE (grep on the card: zero hits); no web surface anywhere reads the action (grep `PERIOD_LOCK_OVERRIDE` in `apps/web/src/`: zero hits). The API path exists today — `AuditLogListView` filters `?action=` (view-verified) and the hook exposes `new_data` (`AuditEventRow`, hook-verified) — so the surface is a web-side card on the existing endpoint. Confirmed. |
| audit 1 F-08 | Low | OPEN — this sprint | Re-verified at the tree: `.github/workflows/ci.yml` carries NO `permissions:` block at any level (grep: zero hits) and every `uses:` is a mutable tag (`actions/checkout@v4` ×4, `setup-python@v5` ×4, `setup-node@v4` ×3, `upload-artifact@v4` ×4 — 15 uses lines). The four tag→commit SHAs resolved live from the GitHub API this session (lightweight tags — the ref SHAs ARE the commit SHAs; checkout v4 verified by commit-lookup): checkout `11d5960a326750d5838078e36cf38b85af677262` · setup-python `a26af69be951a213d495a4c3e4e4022e16d87065` · setup-node `49933ea5288caeca8642d1e84afbd3f7d6820020` · upload-artifact `ea165f8d65b6e75b540449e92b4886f43607fa02`. Confirmed. |
| audit 1 F-09 | Low | OPEN — this sprint | Re-verified at the tree: `docker/Dockerfile:44` bakes `ENV DB_PASSWORD=ledgersg_secret_to_change`; L420 `local all all trust` (unscoped); L465 + `docker/entrypoint.sh:107` interpolate the password into `CREATE ROLE … PASSWORD '$DB_PASSWORD'` (shell-interpolated SQL); L536 `ALLOWED_HOSTS=…,0.0.0.0`; no demo-only statement in `docker/HF_docker_config.md` (grep "demo": the doc's own framing only). The audit's own scope note holds: limited by `listen_addresses = 'localhost'`. Confirmed. |
| the remaining register rows (F-01 option 2, F-05, M-05, H-01 live half, H-02, H-03, I-03) | — | unchanged from the P132 §4 register | Not re-litigated — the P128–P132 §0 ledgers hold; the forward register order stands. |

## 1. The design (the legs, TDD RED-first — Leg A rides schema v1.2.29; B/C/D are app/web/config-level)

### A. The audit-coverage transient security-artifact rung + the ladder's CLOSE (audit 2's M-01, the third rung)

**A1 — the log_change() token_hash redaction extension (the shared
writer, CREATE OR REPLACE).** The P132 redaction block extends from the
single `app_user` guard to the token-artifact class: for
`TG_TABLE_NAME IN ('email_invitation', 'password_reset_token',
'email_verification_token')` both `v_old_data` and `v_new_data` drop
the `token_hash` key — the single-use credential's hash never lands
in the immutable trail (the P97 envelope doctrine; the same class the
P132 password redaction closed), while the change FACT rides
`changed_fields` (computed on the FULL rows before the redaction — the
P132 ordering holds). `gst.peppol_transmission_log.request_hash` is a
payload digest, not a credential — unredacted by design (documented in
the rung comment).

**A2 — the six triggers.** `trg_audit_email_invitation`,
`trg_audit_password_reset_token`,
`trg_audit_email_verification_token`, `trg_audit_consent_record`,
`trg_audit_pdpa_breach_log`, `trg_audit_peppol_transmission_log` — each
`AFTER INSERT OR UPDATE OR DELETE` → `audit.log_change()` (the
P126/P131/P132 DROP+CREATE pattern, the §13-ladder idempotence). The
DB audit coverage goes **24 → 30 tables**: the invitation trail (the
privilege-grant artifact), the two token tables (org-less — the
name-guarded NULL anchor), the PDPA consent + breach artifacts (the
s26 compliance trail), the Peppol transmission log (the delivery
evidence). **The ladder's CLOSE:** the §11a comment block + the §13
rung name the four deliberate exclusions as the final design posture —
`audit.event_log` (the trail auditing itself would recurse — the
long-standing design exclusion), `core.currency` + `coa.account_type`
+ `coa.account_sub_type` (the non-UUID PK static catalogues whose
mutations are rare admin operations; the app-emit layer covers the
admin paths) — with the census row: **30 of 34 tables covered, the four
exclusions by design, the register CLOSED**.

**A3 — the tests.** `tests/audit/test_trigger_coverage_p133.py`
(the P132 file's conventions): the schema census (the six DROP+CREATE
pairs ship; the changelog names v1.2.29; the closed-ladder census
asserts 30 covered + the four exclusions by name); per-table RED-first
direct-ORM rows (a direct write lands the CREATE row; the UPDATE lands
the changed-field diff; the DELETE row survives as evidence); the org
attribution (the four org-scoped tables anchor the row's org; the two
token tables anchor NULL); **the token_hash redaction rows** (an
email_invitation UPDATE row's old/new data carries NO `token_hash`
key while `changed_fields` still records the token_hash-change fact —
the P132 password-redaction test shape); the peppol_transmission_log
row's `request_hash` rides UNREDACTED (the digest-not-credential pin).

### B. The M-03 surface rider — the GST-UI override panel (the P131 seam's UI half)

**B1 — the web card.** `PeriodLockOverrideCard` in the settings page
(the `audit-log-card.tsx` conventions, mounted for `can_manage_org`
holders): fetches `?action=PERIOD_LOCK_OVERRIDE` through the existing
`useAuditLog` hook, renders per row the **ticket** (`new_data.ticket`),
the entry date + the moved-from pair (`new_data.entry_date` /
`new_data.moved_from` — "moved 2026-11-30 → 2026-12-15" where the
pair exists), the actor + timestamp, and the empty state ("No
period-lock overrides — the periods hold"). The card copy explains the
operator contract (the GUC pair, the ticket requirement).

**B2 — the action-filter additive row.** The settings audit-log card's
action dropdown gains the `PERIOD_LOCK_OVERRIDE` option (the 27th) —
the auditor's ad-hoc path beside the dedicated card.

**B3 — the tests.** Web: `__tests__/period-lock-override-card.test.tsx`
(the audit-log-card test conventions — the mocked hook returns a
PERIOD_LOCK_OVERRIDE page carrying the ticket-bearing `new_data`; the
card renders ticket/date/moved-from; the ungated member sees NO card)
+ the audit-log-card test's dropdown row. Backend: a regression row in
the audit-coverage test asserting the list endpoint's `?action=`
filter path returns the override row (the seam the card rides — the
P105 view test conventions).

### C. The CI hardening (audit 1's F-08)

**C1 — the workflow.** `.github/workflows/ci.yml` gains the top-level
`permissions: { contents: read }` (the least-privilege default for
every job — none of the jobs writes) and every `uses:` line is
SHA-pinned to the commit SHAs resolved live this session:
`actions/checkout@11d5960a326750d5838078e36cf38b85af677262`,
`actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065`,
`actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020`,
`actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02`
(commented with the tag each SHA resolves — the Dependabot-readable
`# v4`/`# v5` trailing comment convention).

**C2 — the test.** `tests/security/test_ci_hardening_p133.py`
(the static-gate conventions): the yml parses; the top-level
permissions block carries exactly `contents: read`; EVERY `uses:` value
is a full-length 40-hex SHA pin (no mutable tag anywhere); the four
action names are the only actions used (the census row). A doc-truth
row in DEPLOYMENT notes the pinning convention (the update path:
Dependabot's version-comment updates).

### D. The demo-image hardening (audit 1's F-09)

**D1 — the entrypoint guard.** `docker/entrypoint.sh` fails closed at
start when `DB_PASSWORD` is unset, empty, or the baked default
`ledgersg_secret_to_change` (the typed exit with the remediation hint);
the two `CREATE ROLE` statements (Dockerfile L465 + entrypoint L107)
switch to `psql -v pw="$DB_PASSWORD"` with `:'pw'` placeholder quoting
(the shell-interpolation injection class closed).

**D2 — the trust scoping.** `docker/Dockerfile` L420: `local all all
trust` becomes `local all postgres trust` + `local all all
scram-sha-256` (the OS-user-scoped trust the audit named; the app
connections ride TCP with the password).

**D3 — the demo-only doctrine.** `docker/HF_docker_config.md` gains the
explicit demo-only statement (the image is the HF Space demo, NOT the
§15 hardened deployment posture — the production path is DEPLOYMENT's
own ladder); the Dockerfile's `DB_PASSWORD` ENV line drops the baked
default (unset by default; the entrypoint guard enforces the set
requirement).

**D4 — the tests.** `tests/security/test_demo_image_hardening_p133.py`
(the static-gate conventions): the entrypoint carries the fail-closed
guard on the three shapes (unset/empty/default); NO `CREATE ROLE` site
interpolates the password into the SQL text (the `:'pw'` placeholder
pin); the pg_hba trust line is scoped to `postgres`; the Dockerfile
carries no baked `DB_PASSWORD=` default; `HF_docker_config.md` carries
the demo-only statement.

### E. The Docker-stack review round + the docs + corpus batch

**E1 — the Docker-stack review (the standing ask).** The four
deployment files (`apps/backend/docker-compose.yml`,
`apps/backend/docker-initdb/02-test-db.sh`,
`apps/backend/backend_api_service_docker.sh`,
`apps/backend/tests/check_docker_health.py`) re-reviewed against the
P93–P132 posture; any genuine defect repaired with the in-step gate
pin updates (the schema-header pin inside the p110 gate moves to
v1.2.29). The live build-and-boot proof stays deferred (no Docker
daemon in this sandbox — the P11/P93 constraint, verified standing).

**E2 — the docs + corpus batch.** The P133 plan (this file) · the
CHANGELOG entry · the manifest bump (backend 2235 → 2235+N, web 932
unchanged, e2e 81 unchanged, badge recompute) + the corpus surfaces
(README badge/suites/Backend Suite row; CLAUDE Frontend row; PAD Test
Coverage row; DEPLOYMENT expected-count; the sandbox skill §8 numbers)
· the AGENTS/CLAUDE heads (CLAUDE 2.130.0) · DEPLOYMENT (the P133
revision preamble + **the §13 ladder rung v1.2.28 → v1.2.29** + the
M-01 ladder-CLOSED census note) · the API guide (the settings override
panel note — additive, no endpoint change) · both posters' counts · the
worklog + the session_276 log rewrite. The `.env.example` sweep
re-proves zero drift (NO new env key this sprint).

## 2. The work items (TDD, RED-first)

- **A —** the RED coverage suite → the GREEN token_hash redaction
  extension + the six triggers + the ladder-CLOSE census + the version
  bump (header + changelog + the in-step test pins + the p110 docker
  pin).
- **B —** the RED card/filter suite (web) + the backend filter
  regression row → the GREEN PeriodLockOverrideCard + the dropdown
  row.
- **C —** the RED CI static-gate suite → the GREEN permissions block +
  the four SHA pins + the doc note.
- **D —** the RED demo-image static-gate suite → the GREEN entrypoint
  guard + the psql -v quoting + the trust scoping + the demo-only
  docs.
- **E —** the Docker review round + the docs + corpus batch (manifest
  bumped FIRST) + the verification matrix + the screenshots (the
  session-276 pair) + the worklog + the session_276 log rewrite.

## 3. The verification gate (POST-change, the full table)

**The schema refresh mechanics (the §4 discipline):** the test DB
(`test_ledgersg_dev`, disposable) gets the v1.2.29 blocks via the
idempotent rung application; the live dev DB (`ledgersg_dev`) gets the
SAME rung (never the full file — the §13 ladder warning). Both
re-verified by the coverage tests themselves.

pytest full ×2 (**2235+N**) · vitest **932+M/932+M** (the web tree
gains the card suite) · tsc 0 · eslint 0 errors / 0 warnings · ruff 0
tree-wide · mypy ratchet ≤823 (app code changes this sprint: the card +
the test modules — the touched modules type clean) · **e2e:full 81/81
×2** (no API surface change; the `/tmp/backend.log` truncation before
each run, the §7a/§9 lesson — TRUNCATE, never rm) · rls_smoke 13/13 ·
the corpus gate (manifest bumped FIRST) · the Docker static gates (58
docker-named tests, the p110 pin at v1.2.29) · the doc-truth gates
(re-run AFTER the doc batch) · the env sweep (zero drift — no new key)
· the mobile-nav probe (the NINETY-SECOND verdict) · the screenshots
(pixel-verified) · **schema v1.2.29** (the header + the changelog +
the §13 ladder rung; 35 domain objects / 117 policies UNCHANGED —
triggers + the log_change CREATE OR REPLACE with the search_path pin
inline, the P132 lesson).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **Audit 1's F-01 option (2)** — the stronger blocking semantics on
   the filed-period crossing (a deliberate product call: the P130
   typed-warning posture vs the block).
2. **Audit 1's F-05** (the request-transaction I/O deferral —
   architectural) · **I-03** · the dev host-split cookie alignment
   (audit 2's M-05).
3. **The M-02 rider** — the emit-failure METRIC (the §12.7 note
   documents the log-keyed convention; a true metrics seam is a
   platform feature, registered, not faked).
4. **The H-01 live half** — the sandbox `DELIVERED` receipt: needs a
   daemon/network-equipped host (Storecove AP round-trip).
5. **The long-term register** (unchanged): audit 2's **H-02**
   MFA/TOTP/WebAuthn + step-up + breach-corpus screening · **H-03's**
   export-consumer propagation legs · the live Docker build proof ·
   IRAS API filing.
