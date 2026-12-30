# REMEDIATION_PLAN_2026-12-30 P331 — the P330 diff under fresh eyes + the 2026-12-29 reports' residual code rows (the audit vocabulary's dead word `RECOVERY_CODE_USED`, the WebAuthn/MFA hygiene family, the P330 follow-through)

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (no mirror
feedback landed; act only on outcome/results feedback); Django 6.1 the
standing skip; z_sandbox dev/demo warnings ignored BY DESIGN —
`https://ledgersg.jesspete.shop` / `https://ledgersg-api.jesspete.shop`
are the intentional dev/demo mirror (do not change the z_sandbox dev
env settings); `skills/` excluded from code checking, testing,
compilation.

**Register sources, all re-validated at source this session (2026-12-30)
against the P330 tree (`388c7d2b` + the owner's `00b3e465`, which
carries only `docs/session_666.md` — the owner's verbatim record of the
P330 completion; NO new independent audit reports landed):**
- the five `2026-12-29` reports re-validated against the P330 tree —
  every row P330 closed reads CLOSED at source (H-02, the RS exclusion,
  the BCRS basis, the bounded read, the drill, the decimal gate, the
  child-FK parity, the runbook + script); the standing rows unchanged;
- **this session's fresh-eyes audit over the P330 diff** (the P176
  doctrine: the previous sprint's diff is the next sprint's audit
  input) — two follow-through finds (§1 C), both this session's own;
- the residual code-level rows of report 4 (`_4.md` §4.1/§2.6) that
  need no tax or accounting ruling — three validated (§1 A/B), one
  NOT reproducing (the step-up alert role — the shared `Alert`
  primitive already carries `role="alert"`), the rest registered (§3);
- the environment: the full-survival shape (PG, Redis, both dev
  servers, the ssh shim, the chromium build all alive) — the readiness
  probes + the mobile-nav live probe **17/17** sufficed.

## §0 Validation ledger

| Row | Claim | Validated at source | Disposition |
|---|---|---|---|
| P330/E2 follow-through | `PaymentAllocation.org` gained an explicit `related_name="payment_allocation_set"` | the inherited `TenantModel` name was `paymentallocation_set`; no consumer exists today — a silent reverse-relation rename | **Wave C1** |
| P330/B1 follow-through | `_supply_type` evaluates `doc.lines.all()` three times | both the build and the stale read prefetch `lines__tax_code` — cache-served, no N+1; a tidiness row | **Wave C2** |
| r4 L-06 | `RECOVERY_CODE_USED` is never emitted | the schema CHECK vocabulary carries the word (13 mentions); `_consume_recovery_code` sends the out-of-band notice but NO audit row. **Grown live:** `audit.append_event`'s OWN `core.app_user` auth-shape whitelist lagged the CHECK — a service-layer emission is refused 42501 and dropped fail-open (the RED row's finding) | **Wave A — the v1.2.107 rung** |
| r4 I-01 | a non-string `transports` entry raises `TypeError` | `webauthn_service.py:507` `cast("list[str]", …)` then `",".join(transports)` — a number in the client JSON reaches the join | **Wave B1** |
| r4 I-01 | `mfa_secret_undecryptable` text reaches the client | `common/mfa_crypto.py:119-125` names `MFA_ENCRYPTION_KEY`/`_PREVIOUS` and the runbook section in the user-facing 400 | **Wave B2** |
| r4 I-01 | the recovery-code input caps at `maxLength={32}` | the 128-bit code is 32 hex chars; the backend normalises dashes/spaces (the "grouped entry" doctrine) — a grouped entry is truncated by the input | **Wave B3** |
| r4 I-01 | step-up error text lacks `role="alert"` | `step-up-prompt.tsx:204` renders inside the shared `Alert`, which carries `role="alert"` (`ui/alert.tsx:27`) | NOT REPRODUCING — pin |
| r4 S-5 | `ledgersg_app` retains a dead `INSERT` grant on `audit.event_log` | the emit rides the SECURITY DEFINER path; the direct insert is RLS-refused; the §15 grant posture (`SELECT, INSERT`) is documented in `test_app_role_lane_p276` c6 | REGISTERED — a v1.2.107 rung (with S-1 `VALIDATE CONSTRAINT chk_igds_evidence`) for its own wave |

## §1 the validated register

### A (MEDIUM — the audit vocabulary's dead word: `RECOVERY_CODE_USED`)

A burned recovery code is a security event the schema's own vocabulary
names and the application never records — the consume path emits the
out-of-band notice only. **Fix (as executed — grown live):** the
service-layer emission on the default (non-critical) leg is only half
the fix: `audit.append_event`'s `core.app_user` branch carries its OWN
auth-shape action whitelist (`LOGIN … MFA_DEVICE_OPERATOR_UNLOCK`) that
lagged the `chk_event_log_action` CHECK, so the emission was refused
42501 and dropped on the fail-open leg (the RED row stayed RED after
the emit landed). The honest fix is the **v1.2.107 rung** — the
function re-created with the word joined (a FUNCTION-BODY move, the
census HOLDS 48/158; the p240/p241/p249/p274 precedent), the schema
header/banners/changelog/seed moved together, `scripts/apply_p331_rung.py`
(the p274 verbatim-extraction doctrine) applied + stamped on both live
databases, the drill chain extended (never-trail), the container-lane
mirror (health probe + initdb refusal + orchestrator 2.50.0), and the
LIVE-whitelist guard pinned (every `_emit_mfa_audit` action must sit in
the definer's list). RED: a consume leaves no row → GREEN (13 rows).

### B (LOW/MEDIUM — the WebAuthn/MFA hygiene family)

- **B1** the `transports` list is filtered to its string members before
  the join — a malformed client payload never 500s the registration
  (the transports are advisory metadata).
- **B2** the `mfa_secret_undecryptable` refusal carries a generic
  user-facing message; the operator detail (the key names, the runbook
  section) moves to the server log. The typed `code` is unchanged; the
  two text pins re-aim at the code.
- **B3** the recovery-code input accepts a grouped entry
  (`maxLength` raised past the 32 hex chars + separators).

### C (LOW — the P330 follow-through)

- **C1** `PaymentAllocation.org` keeps the inherited reverse accessor
  (`paymentallocation_set`) — the PROTECT mirror with no relation
  rename.
- **C2** `_supply_type` evaluates the line set once (the source showed FOUR reads — the component, RC, BCRS and aggregate-RC arms — the plan had counted three); `_component_amounts` accepts a pre-evaluated list.

## §2 Execution order

A → B → C, then the gates (pytest, vitest, tsc, eslint, ruff ×3, the
mypy ratchets, e2e, the drill, rls_smoke, the env sweep, npm audit),
the screenshots, the corpus re-pin (manifest P331/session_667,
CHANGELOG 3.152.0, the version cells, the poster, every count surface,
the docker family), the worklog, the session_667 log, the commit, the
SSH-wrapper push.

## §3 Standing rows (unchanged unless re-classified above)

- C-01 (the dev-mirror signing root + the runner fallback) / C-02 /
  H-01 — owner-side / the intentional dev-demo posture.
- H-03 proper (the InvoiceNow transaction-date clock + cohorts) and
  report 5's H-05 (the effective-dated F5/F7 form-version model;
  report 1's I-05) — tax-owner ruling; H-06's broader GL
  reconciliation — accounting-owner design.
- r4's L-02 (re-auth failures count toward the account lock), L-03
  (the SameSite-only refresh/login CSRF posture), L-05 (the per-user
  step-up window across organisations), L-04 (the `service` profile's
  MFA boot gates — a posture decision for the backend-Docker family),
  and L-06's enrolment-expiry / recovery-regeneration members —
  design rows for their own waves.
- r4's S-1…S-5 — the v1.2.107 rung candidate (S-5 the dead
  `audit.event_log` INSERT grant; S-1 the `chk_igds_evidence`
  VALIDATE; S-2 the rung-ledger checksum semantics).
- M-03 branch protection; L-02 Cloudflare beacon; L-03 pillow
  (13.0.0 stays latest); the full v1.2.89 history replay (registered
  CI follow-up); the hooks-tier coverage pin never lowered; L-5
  rejected.
