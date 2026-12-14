# Session 418 — the P209 envelope-unification wave (2026-12-14)

The owner's continuation session: the workspace refreshed from the
remote (`c246b5f9` — the remote had advanced with `session_417.md`
[the prior continuation's log] and the hostinger VPS agent readme),
the environment survived intact (PG 17 rootless, Redis, the backend
:8000 healthy, the web :3000 live, the venv [Python 3.12.16 /
Django 6.0.10], the vitest/playwright configs, the mobile-nav
contract specs). The four 2026-12-13 audit reports' remaining rows
were taken from the P208 §2 forward register, cross-validated at
THIS tree, and the remediation executed TDD-first — the full RED
measured **23 failed / 6 passed** across the four modules before any
fix. The baseline was re-proven BEFORE any change: pytest
**3676/3676** (the P208 matrix reproduced exactly, zero flakes).

## The four legs

- **Leg A — R9-L1's production half (the JSON 404/500 handlers):**
  `handler404` + `handler500` registered in the ROOT urlconf — every
  unknown `/api/` sub-route, namespace typo, and malformed-UUID path
  segment answers the typed `{"error":{code,message,details}}`
  envelope (never Django's HTML page); non-API paths keep the default
  HTML passthrough. The z_sandbox dev profile's DEBUG=True technical
  page stays IGNORED per the owner's standing instruction (the
  R9-H2 rider — the handlers fire at DEBUG=False, the
  production/testing posture, proven in the matrix).
- **Leg B — F-08 (the DRF-native envelope unification):** one seam in
  `custom_exception_handler` — after the DRF fallback every
  non-envelope body wraps. The serializer 400s become
  `validation_error` with the field dict whole under
  `details.field_errors` and the message carrying the web-parity
  "field: msg" summary (the toast UX byte-identical); the
  detail-only shapes (401/403/404/405/parse/throttle) map through the
  typed `_DRF_NATIVE_CODE_MAP`. The consumer sweep: the corpus'
  400-path field asserts moved in-step — the honest fallout measured
  by the post-GREEN full matrix at EXACTLY 15 failures (10 envelope
  rows + the action-vocabulary single-source gate + the lint gates +
  the DEPLOYMENT §13 ladder row), each closed in-step; the web
  `api-client.ts` reads `error.details.field_errors`; the vitest rows
  updated + 2 new contract rows; the API guide's unified-envelope
  contract section.
- **Leg C — R9-L2 (the lock-cap operator unlock):** the NEW
  `mfa_unlock_totp_device` management command (the reseal
  precedent's contract: dry-run default, `--commit`, one account, the
  full ladder reset, zero-secret logging, the audited
  `MFA_DEVICE_OPERATOR_UNLOCK` row on the auth shape) + the
  recovery-path runbook (DEPLOYMENT §12.9 rewritten honestly). Schema
  rung **v1.2.63** (FUNCTION rider + CONSTRAINT rider — the
  auth-shape action vocabulary gains the word at ALL six list sites,
  the p103 single-source gate; applied idempotently to BOTH local
  DBs; the census HOLDS at 42/141). NO HTTP unlock surface (the
  operator shell is the recovery channel the audit itself names).
- **Leg D — R9-L8 (the dashboard threshold rename):**
  `gst_threshold_amount` → `current_turnover` on the dashboard (the
  rolling 12-month turnover it always carried); the alerts
  endpoint's twin misnomer (which carried the LIMIT under the
  amount's name) → `gst_threshold_limit`; the status/utilization/
  limit trio unchanged; the web sweep (the zod schema, the render
  line, the vitest mock, the e2e mock).

**The riders:** F-11 (the FILED self-attestation copy in the guide);
F-12 (the step-up scope threading — closed by P202's stamp, the
closure documented). R9-L6 stays parked (ACRA-conditional, the P16
doctrine); F-09 stays the owner's side.

## The live lessons (the sandbox SKILL's 8a-decies section)

1. An apostrophe inside a SQL comment ("report 2's R9-L2") shifts the
   p158 literal-run regex across the whole file — the failure
   signature is REMOTE from the edit site (the rung at line 8414,
   the broken gate reading line 4090). Write possessives without the
   apostrophe in `database_schema.sql` comments.
2. A user-scoped entity (totp_device) can never be an org-source for
   `audit.append_event` — the auth shape (entity `app_user`,
   entity_id = the acting user) is the only emission path; a new
   action word needs the function IN-list + the table-DDL CHECK +
   every re-add rider (six sites at this tree).
3. `AuditEventLog.emit`'s fail-open swallow poisons the caller's
   transaction on SQL failure — the next statement dies with
   "current transaction is aborted" while the command completes
   cleanly. Probe emission outcomes by the return value (None = the
   row did not land).
4. The envelope fallout measured at exactly 15 rows where the grep
   feared 60 files — the matrix IS the blast radius, never the grep.

## The matrix (this session's own runs)

pytest **3704/3704** (+28) · vitest **1314/1314** (160 files, +2) ·
tsc 0 · eslint 0E/0W · ruff ×2 0 + the bare gate · mypy ratchet 0/0
(product) + **the tests pin HOLDS at 3441/3441** (the P209 modules
fully typed) · rls_smoke **17/17 as ledgersg_app** (the :8001 daemon
restarted onto the remediated tree) · e2e:full **86/86** (the
canonical runner — the mobile-nav 17/17 family inside, the standing
TailwindCSS v4 verdict re-proven: **no v4 bug at this tree**) · the
docker backend-stack gates 39/39 · the corpus-drift gate 4/4 · the
badge **5074 → 5104** (`scripts/bump_status_corpus_p209.py` — the
ten surfaces + the README expected-comment) · `.env.example`
zero-drift (38 keys, no new env rows) · the census **42/141 BOTH
DBs** · the live-envelope proofs on the restarted :8000 (the
401/405/serializer-400 envelopes).

The screenshots: **2339–2343** (the login page, the unified-envelope
error surfaced in the login UI, the dashboard carrying the renamed
`current_turnover` render, the 375px mobile-nav drawer CLOSED + OPEN
pair).

## Next

The P210 register: R9-L6 (ACRA-conditional), F-09 (the owner's
SMTP side), R9-M2's part (a) (the owner policy decision), the
dev-posture family + the demo-credential literals (the owner
decisions), the next audit's findings as the owner directs — the
four 2026-12-13 audit reports' actionable code-level rows are
otherwise CLOSED at this tree.
