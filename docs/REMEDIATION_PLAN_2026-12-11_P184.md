# REMEDIATION PLAN — P184 (2026-12-11, session 379)

## M-01's MFA lifecycle audit criticality — the four security-state emissions move to fail-closed atomic (the audit pair's standing register's own head: audit 2 §4's M-01 "MFA lifecycle events can commit without their curated audit event" + the mandated re-validation batch (the audit pair's landed P183 state, the mobile-nav verdict, the vitest/playwright config review, the owner's `16c35dbe` session-log update against the static gates) — NO schema rung (v1.2.49 holds; the census 39/129/34 holds), NO API contract change (the guide stays 3.98.0 — a service-internal emission contract, invisible to the API surface)

| Item | Value |
|---|---|
| Input | The owner's continuation cycle (refresh → docs → env → audit → mobile-nav → the vitest/playwright config review → the audit pair's standing register → the remediation plan → TDD execution → screenshots → .env.example → the docs/Docker batch → worklog → commit + push). The workspace re-cloned to `16c35dbe` (the owner's session-log update carrying `docs/session_378.md` — the raw handover log over the pushed P183 state `18e9a75d`) after a full sandbox recycle wiped the repo checkout (the seed re-clone convention) |
| Base | `16c35dbe` (HEAD at clone; the session-378 handover commit over the pushed P183 state) |
| Doctrine | The P10/M-13 honest-ratchet doctrine and the P65/CFG-M1 floor(measured) convention. The P126 fail-closed precedent: `AuditEventLog.emit(..., critical=True)` re-raises after logging at ERROR — the caller's transaction rolls back, so the privileged mutation and its audit row are ATOMIC; the default stays fail-open (an observability row must never break the operation it observes). The P126 membership model (`membership_service._emit_membership_audit`, `critical=True` on every privileged membership mutation). The P146 doctrine: all four MFA lifecycle events are already security events (session revoke, FOR UPDATE serialisation) — this cycle closes the audit leg |
| Standing gate at base | The environment rebuilt after the recycle (the four legs: PG 17.12 rootless :5432 — the cluster SURVIVED with both databases at the v1.2.49 rung (the box13 pair verified in information_schema, 129 policies), only the empty housekeeping subdirs needed recreation (the P39 shape's cheaper fix, minuted in the sandbox SKILL); Redis :6379 PONG; the venv + node_modules + chromium-1208 rebuilt; the backend :8000 healthy (the demo substrate survived — login 200); web :3000 up (307)). The static gates + the mobile-nav verdict + the full matrix re-run green at base before the change (this session's re-validation batch, §0) |
| The decision (the open question this cycle answers) | **THE FOUR STATE-MUTATING EMISSIONS BECOME CRITICAL AND ATOMIC; THE OBSERVABILITY WORDS STAY FAIL-OPEN (the residual-availability minute).** The audit's own remedy text: "Classify security-state emissions as critical and atomic, or explicitly minute a residual-availability decision." P184 takes the FIRST arm for the four lifecycle words — `MFA_ENABLED` (arming TOTP), `MFA_DISABLED` (disarming TOTP), `MFA_PASSKEY_ADDED` (planting a credential), `MFA_PASSKEY_REMOVED` (stripping a credential): each becomes `critical=True` and each lifecycle method wraps mutation + emission in `transaction.atomic()` (the P126 membership shape made self-sufficient — the ambient ATOMIC_REQUESTS transaction still covers the view path; the explicit block makes the service atomic for EVERY caller). The SECOND arm is minuted for the observability words: `LOGIN` and `MFA_STEP_UP` stay fail-open (the P126 default — a login observability row must never refuse a legitimate login; the emission-whitelist vocabulary keeps its residual-availability posture, minuted here per the audit's own alternative). The metrics seam rides the existing counters (`emit_failed_critical` on the critical leg) |

---

## 0. The mandated review batch (this cycle's re-validation at `16c35dbe`)

1. **The audit pair's standing state** — the two 2026-12-11 reports' actionable waves: P179 (AUD-01/02/05/07 + H-01/H-04/H-05), P182 (H-02), P183 (H-03/AUD-06) landed. The register's head is M-01 (audit 2 §4, wave 2's own order — integrity and notification reliability — precedes wave 3's M-07/M-08 in the audit's own numbering; the register note in the P183 plan and the session-378 handover both hold it).
2. **The vitest + playwright configs** — reviewed at the pulled HEAD (`apps/web/vitest.config.ts`, `apps/web/playwright.config.ts`): both wired; the coverage ratchet's floors (whole-suite 74/63/71/74; the per-glob tiers) UNCHANGED this cycle — the cycle's work is backend-only, no frontend surface moves.
3. **The mobile navigation menu** — the verdict runner (`scripts/mobile-nav-audit.js`) + the translate probe: the verdict re-run this session on the rebuilt stack (the report `docs/Tailwind-V4-Validation-Report.md` + the `nextjs16-tailwind4`/`tailwind-patterns` skills stand; no TailwindCSS v4 bug — the standing #155 verdict).
4. **The owner's `16c35dbe` batch** — the session-378 handover log; the static gates re-run green at it (the docs-index census, the count-parity gate at 3094/1234/86, the corpus manifest agreement).
5. **The `.env.example` trio** — re-verified by the sweep gate inside the verification matrix (this cycle adds NO env surface; zero drift expected at the 31 backend + 1 web reads).

**The cycle's live find (M-01, validated at source):** both MFA audit helpers blanket-swallow every exception — `mfa_service.py:124` `_emit_mfa_audit` (try/except Exception: log warning — the `MFA_ENABLED`/`MFA_DISABLED` emissions) and `webauthn_service.py:101` `_emit_audit` (the same shape — the `MFA_PASSKEY_ADDED`/`MFA_PASSKEY_REMOVED`/`MFA_STEP_UP` emissions). The `critical=True` fail-closed mechanism ALREADY EXISTS in `AuditEventLog.emit` (the P126 repair, `audit_event_log.py:100` + the re-raise at `:186`) — the membership service uses it for every privileged membership mutation; the MFA family never adopted it. Four defect surfaces confirmed by code read: (1) `confirm_enrollment` (`mfa_service.py:391`) can arm MFA with `MFA_ENABLED` silently lost; (2) `deactivate` (`:430`) can disarm with `MFA_DISABLED` lost; (3) `finish_registration` (`webauthn_service.py:331` — the emission sits OUTSIDE the method's existing atomic block) can plant a credential with `MFA_PASSKEY_ADDED` lost; (4) `remove_credential` (`:810`) can strip a factor with `MFA_PASSKEY_REMOVED` lost. The DB triggers may still capture row changes on the underlying tables (the finding does not claim every trace disappears) — the curated, queryable, entity-anchored audit row is what can vanish.

---

## 1. The classification minute (the decision record, minuted FIRST)

### The four lifecycle words → critical + atomic

- **`MFA_ENABLED`** — arming a second factor is a security-state change: the account's authentication posture itself moves. An unauditable arming is a broken arming: the confirm (device `confirmed_at`, the 8 recovery-code rows, the token blacklist) and its audit row commit together or not at all.
- **`MFA_DISABLED`** — the disarm symmetry (the P146 doctrine: a factor change is a security event in BOTH directions): the revoke (`revoked_at`, the recovery-set revoke, the token blacklist) and `MFA_DISABLED` are atomic.
- **`MFA_PASSKEY_ADDED`** — planting a credential is an arming (the P146 session-revoke doctrine already treats it so): the credential row + the challenge consumption + the emission land inside the method's ONE atomic block (the emission MOVES INTO the existing block — the pre-P184 shape had it outside, a lost-consumption race could still commit the credential behind the typed refusal's rollback).
- **`MFA_PASSKEY_REMOVED`** — the disarm symmetry for the passkey path: the revoke and the emission are atomic.

### The observability words → fail-open (the residual-availability minute)

- **`LOGIN` / `MFA_STEP_UP`** — observation rows on an operation whose OWN success is the product's purpose: a degraded audit writer must never refuse a legitimate login or step-up (the P126 default's own doctrine — "an observability row must never break the operation it observes"). The audit's alternative arm ("explicitly minute a residual-availability decision") is exercised HERE, in writing, for exactly these two words in both helpers' non-critical legs.

### The alternatives considered are minuted

- (a) The all-critical variant (every MFA-family emission critical, LOGIN included) REJECTED: a login refused because the audit writer is degraded is an availability defect the audit itself does not ask for — the report's own remedy text offers the residual-availability minute for exactly this class.
- (b) The enqueue-and-retry variant (a durable outbox) REJECTED for this cycle: M-05 (the reminder outbox) is the register's own standing item for the notification family; an audit outbox adds a new table (a census change) for a failure mode the critical leg already makes impossible for the four lifecycle words — the atomic commit IS the retry boundary (the operator re-runs the lifecycle action; the typed refusal carries the failure).
- (c) The trigger-only variant (rely on the DB triggers' own rows) REJECTED: the triggers capture row shapes, not the curated entity-anchored event vocabulary the audit surface and its emission whitelist (§16 of the schema) are built on — the curated row is the product surface.

---

## 2. The legs (TDD — the RED evidence is the new module's rows run against the CURRENT services; every leg's GREEN is the module's measured rows)

### Leg A — the two helpers gain the critical kwarg

- `mfa_service._emit_mfa_audit(user, action, *, critical: bool = False)`: the critical leg emits with `critical=True` WITHOUT the blanket swallow (the emit's own re-raise propagates to the caller's atomic block); the non-critical leg keeps the swallow exactly (the `LOGIN`/`MFA_STEP_UP` residual-availability posture).
- `webauthn_service._emit_audit(user, action, *, critical: bool = False)`: the same shape.

### Leg B — the four lifecycle methods (the atomic wrap + the critical emission)

- `confirm_enrollment`: the whole confirm (the FOR UPDATE device read through the recovery-code mint, the token blacklist, the emission) runs inside ONE `transaction.atomic()` block; the emission becomes `_emit_mfa_audit(user, "MFA_ENABLED", critical=True)`.
- `deactivate`: the revoke + the recovery-set revoke + the emission inside ONE `transaction.atomic()` block; `_emit_mfa_audit(user, "MFA_DISABLED", critical=True)`.
- `finish_registration`: the emission MOVES INSIDE the method's existing `transaction.atomic()` block (the credential create + the conditional challenge consumption + the emission as one unit); `_emit_audit(user, "MFA_PASSKEY_ADDED", critical=True)`.
- `remove_credential`: the revoke + the emission inside ONE `transaction.atomic()` block; `_emit_audit(user, "MFA_PASSKEY_REMOVED", critical=True)`.
- NO signature changes, NO view changes, NO API surface changes (the views' try/except ValidationError shape is untouched — the critical re-raise is an internal-error 500 under the view's ATOMIC_REQUESTS rollback, the correct posture for an atomicity failure).

### Leg C — the test module (TDD-first, the P126 precedent's exact shape)

**NEW `apps/backend/tests/security/test_mfa_emit_criticality_p184.py`** — 12 rows:

1. **4 classification rows** — mock `AuditEventLog.emit`, run each lifecycle, assert the call's `critical` kwarg is `True` for `MFA_ENABLED` / `MFA_DISABLED` / `MFA_PASSKEY_ADDED` / `MFA_PASSKEY_REMOVED` (the P126 classification-row shape).
2. **4 rollback rows** — surgical fault-injection (`emit` side_effect raising ONLY for the target action), each asserting the typed raise AND the unchanged state: `confirmed_at` still null + no recovery-code rows (the arming rolled back); `revoked_at` still null (the disarm rolled back); no credential row (the passkey planting rolled back); `revoked_at` still null on the credential row (the passkey strip rolled back).
3. **2 fail-open pins** — the helper-level residual-availability minute: `_emit_mfa_audit(user, "LOGIN")` and `_emit_audit(user, "MFA_STEP_UP")` with the writer faulted swallow (no raise) — the observability posture pinned by test.
4. **2 happy-path rows** — the writer up: the confirm lands its `MFA_ENABLED` row (the recovery codes minted with it) and the passkey removal lands its `MFA_PASSKEY_REMOVED` row (critical is not fragile).

Expected at base: **8 RED / 4 PASS** → after Legs A+B: **12/12**. The backend corpus 3094 → **3106** (+12), the badge 4414 → **4426** (web 1234 and e2e 86 UNCHANGED — a backend-only cycle).

## 3. The deliverables batch (the owner's mandated extras)

1. **Vitest + Playwright suites/configs** — re-verified aligned (zero threshold changes; no frontend surface moves this cycle); the full matrix re-run on the remediated tree (vitest 1234, e2e:full 86/86).
2. **Screenshots** — the canonical 8-page set for the session (`node scripts/capture-screenshots-session.js 379` + `python scripts/verify-screenshots-session.py 379`), the session-derived block **2136–2143** under `docs/screenshots/` (the capture script's own formula: 640 + (379−192)×8; the previous pair 2120–2127 was session 377).
3. **`.env.example`** — the trio re-verified by the zero-drift sweep gate (`scripts/env_example_sweep.py`; this cycle adds no env surface).
4. **`docs/DEPLOYMENT.md`** — §7's expected pytest count moves 3094 → 3106 in-step; the §16 P184 row (no rung — the release table's code-only row); the fresh-host step-by-step guide re-verified on this session's own rebuild.
5. **`API_CLI_Usage_Guide.md`** — UNCHANGED at 3.98.0 (no API contract change; the emission contract is service-internal) + the P184 addendum note in the change-log family.
6. **`docs/ledgersg_poster.html`** — the badge total re-aligned (4414 → 4426) by the bump script.
7. **`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`** — §8's counts + this session's own env lessons (the full-wipe recycle shape: the repo re-clone, the three legs, the housekeeping-dir restoration fix that kept the cluster's data).
8. **The backend Docker four files + the `docker/` z-sandbox family** — re-verified green by the static gates (the expected-totals rows move in-step with the measured counts; the schema pin stays v1.2.49 — no rung this cycle).
9. **The docs batch** — README (the badge + the Backend Suite row), CLAUDE/PAD/AGENTS twins (the badge total), CHANGELOG 3.99.17, the corpus bump script (`scripts/bump_status_corpus_p184.py`), the manifest, worklog + `docs/session_379.md`.

## 4. Forward register (registered, not executed)

M-02+M-03 (the rotation/reseal runbook + the ceremony serialization) · M-05 (the reminder outbox) · M-06 (the 4dp summary rounding context) · M-07 (the bounded corpus reader) · M-08 (the F8 retained-asset schedule + the Box-13 entity rules) · AUD-08 (the deactivate factor requirement) · AUD-13 (the compliance-wording product copy) · the mypy tests remainder · the reverse-charge/overseas-vendor registration regimes (the P182 ADR's own out-of-scope note) · the hooks-tier thin siblings (use-reports 51.42%, use-policies 62.96%, use-toast 53.84%).

## 5. The cycle's TODO list (execution order)

- [x] 0. Refresh (the re-clone to `16c35dbe` after the full-wipe recycle), the mandated doc reviews (session_378, the P183 plan, the worklog, the audit pair's register)
- [x] 0a. Environment rebuilt + verified (PG 17.12 at the v1.2.49 rung with the demo substrate intact · Redis PONG · the venv + node_modules + chromium-1208 rebuilt · backend :8000 healthy · web :3000 up)
- [x] 0b. The baseline: M-01 validated at source (both helpers' blanket swallow; the four emission sites; the P126 mechanism + the membership model)
- [x] 0c. The mobile-nav verdict + the translate probe (by execution, on the rebuilt stack)
- [x] 0d. The static gates at base (the docs-index + count-parity + corpus + census + runbook families, the Docker static family, the health self-test PASS)
- [x] 1. The classification minute (§1) — this document
- [x] 2. Leg C first (TDD): the module written, the RED evidence measured (8 RED / 4 PASS at base)
- [x] 3. Legs A+B: the helpers' critical kwarg + the four atomic wraps + the critical emissions
- [x] 4. The GREEN: the module 12/12; the affected-suite re-run (the audit + security families)
- [x] 5. The gate proof: pytest ×2 measured (3106) · vitest 1234 · tsc/eslint · ruff ×3 · mypy · rls_smoke · mobile-nav verdict POST-change · e2e:full 86/86 · the static gates + the corpus/parity/docs-index/env families
- [x] 6. The deliverables batch (§3, items 1–9)
- [x] 7. worklog + session_379 + the corpus bump + the final commit + the SSH-wrapper push (main only, the key destroyed after)
