# Session 667 — P331 (2026-12-30)

**The wave**: the P330 diff under fresh eyes (the P176 doctrine — the
previous sprint's diff is the next sprint's audit input) plus the
2026-12-29 audit report 4's residual code rows. The headline grew live:
the audit vocabulary's "dead word" `RECOVERY_CODE_USED` was dead for a
deeper reason than the plan's validation saw — the SECURITY DEFINER
writer's OWN whitelist lagged the CHECK vocabulary — so Wave A became
the **v1.2.107 rung**.

## The environment (the full-survival shape)

The sandbox survived intact: PG (both databases, the v1.2.106 ledger),
Redis, the venv, node_modules, both dev servers, the ssh shim and the
chromium build were all alive at session start — the readiness probes
and the mobile-nav live probe (17/17) sufficed. `git pull` brought the
owner's `00b3e465` (only `docs/session_666.md` — the owner's verbatim
record of the P330 completion). NO new independent audit reports landed.

## The register (§0 of `docs/REMEDIATION_PLAN_2026-12-30_P331.md`)

The five 2026-12-29 reports re-validated against the P330 tree — every
row P330 closed reads CLOSED at source. Taken this wave: report 4's L-06
(`RECOVERY_CODE_USED`), I-01's three code rows (the WebAuthn
`transports`, the undecryptable-secret bodies, the recovery-code input
cap), and two P330 follow-through finds of this session's own (the
`PaymentAllocation.org` reverse accessor, `_supply_type`'s repeated
line-set reads). NOT reproducing: the step-up alert `role` (the shared
`Alert` primitive already carries `role="alert"`). The standing rows
unchanged (z-mirror owner-side; Django 6.1 the standing skip; the
z_sandbox dev/demo posture by design; r4's S-1…S-5 registered for a
later rung; L-02…L-06's design members; M-03; the Cloudflare beacon;
pillow; the v1.2.89 history replay).

## A — the audit auth-shape vocabulary rung v1.2.107 (MEDIUM, grown live)

RED first: `test_recovery_code_audit_p331.py::a1` (a consume leaves no
row) measured RED; the service-layer `_emit_mfa_audit(user,
"RECOVERY_CODE_USED")` was added on the default non-critical leg — and
the row STAYED RED, with no "audit emission failed" warning in the
captured output. The first hypothesis (the login GUC / the audit SELECT
policy hiding the row) was wrong; the source settled it:
`audit.append_event`'s `core.app_user` branch carries its OWN
auth-shape action whitelist (`LOGIN … MFA_DEVICE_OPERATOR_UNLOCK`) that
lagged `chk_event_log_action` (which has carried `RECOVERY_CODE_USED`
since the MFA rungs) — the definer refused the emission with 42501 and
the fail-open leg dropped it. A service-only "fix" would have logged a
failure on every burned recovery code.

The honest fix is the rung (the p240/p241/p249/p274 precedent — a
vocabulary extension is a function-body rung): the schema header (line
6), the §1 banner, the §13 RUNG banner + its arm comment, the changelog
row and the fresh-boot ledger seed moved to v1.2.107 together with the
function body (the word joined to the whitelist and its refusal message);
`scripts/apply_p331_rung.py` extracts the schema file's LAST definition
verbatim (the p274 single-source doctrine), rides the shared pre-flight
gate, verifies `prosrc` carries the word and stamps through
`_stamp_schema_rung.py --rung-version`; applied + stamped on BOTH live
databases (the test DB is `--reuse-db` — it does not pick the function
up by itself). `THE_CHAIN` ends at `apply_p331_rung.py` (the
never-trail invariant; the drill answered PARITY with the applier
replaying over the populated v1.2.102 scratch volume). The ~45
header/changelog/ledger pins re-aimed in-step (the E111 ledger fixtures
carry the 1.2.107 row; `apps/backend/README.md`'s schema row). The
container-lane mirror (the P324/P326 class): `check_docker_health.py`'s
`P331_AUDIT_WORD` steady-state probe, `02-test-db.sh`'s
`verify_p331_rung_or_die` first-boot refusal (a stale pre-v1.2.107
volume aborts the boot rather than silently dropping the emission), the
orchestrator's 2.50.0 entry, the README container note (the P326 note
test re-aimed). The guard the finding deserves: a5 pins that every
`_emit_mfa_audit` action sits in the LIVE definer's list. 13 rows.

## B — the WebAuthn/MFA hygiene family (LOW/MEDIUM)

**B1** the advisory `transports` list: a number or a null raised
`TypeError` AFTER a successful attestation verification (py_webauthn
3.0.1's parser passes a malformed list through — proven in-step), and a
bare string split per character (`u,s,b`) — the string members only; 3
rows. **B2** the `mfa_secret_undecryptable` / `ap_credential_undecryptable`
refusals named the envelope KEYS and the runbook section in the
user-facing 400 — generic bodies, the typed codes unchanged, the
operator detail on the server log at ERROR; 2 rows over both envelopes
(the p132 text pins hold — the generic text still says "cannot be
decrypted"). **B3** the login code input's `maxLength={32}` truncated a
GROUPED recovery code (the backend normalises spaces/dashes) — the cap
is 64; 1 vitest row.

## C — the P330 follow-through (LOW)

`PaymentAllocation.org`'s explicit `related_name="payment_allocation_set"`
was a silent reverse-relation rename (the inherited `TenantModel` name is
`paymentallocation_set`; the journal_line/invoice_line siblings kept the
inherited name) — restored. `coverage_service._supply_type` evaluated
`doc.lines.all()` FOUR times (the plan had counted three; the source
showed the aggregate RC arm too) — evaluated once and handed to every
arm, `_component_amounts` accepts a pre-evaluated list (the direct
callers' contract unchanged). 4 rows.

## Gates

Gates re-established: pytest **5445/0/0** (586s), vitest **1475/1475 (181 files)**, tsc **0**, eslint **0**, ruff ×3 **0**, the mypy ratchets **0/0 (product) + 3428/3428 (tests)**, e2e **86** (6.2m, the canonical full runner against the restarted servers), the populated-upgrade drill **PARITY** (the p331 applier replayed over the populated v1.2.102 scratch volume), rls_smoke **17/17**, the env sweep **zero drift**, npm audit **0**, the mobile-nav live audit **17/17** (the compiled `translate: 0px` / `visibility: visible` read live at 390×844 — no Tailwind v4 bug). The first post-wave corpus selection measured four pin failures — the backend README schema row, the poster stat-note, the p207 head window (90000 → 93000), and the b2 `caplog` row under a selection-wide logging config — every one a correct detection, every one fixed at source.

## The corpus re-pin

The manifest P331/session_667 — 5445 (MOVES, +22) / 1475 (+1; 181 files)
/ 86 / 7006; schema v1.2.106 → v1.2.107, the census 48/158; CHANGELOG
3.152.0; AGENTS/PAD 3.152.0; ledgersg_SKILL 2.105.0; CLAUDE 2.215.0;
the API guide 3.118.0 (four API-visible changes; the p207 head window
90000 → 93000, the P214 note measured at byte 90700); the audit index
re-pinned (92 reports, P331); the README (badge, rows, the container
note → the orchestrator v2.50.0, the standing gate's badge corrected
from the stale 6928); DEPLOYMENT (the v1.2.107 rung-family entry, the
counts); TESTING; the hostinger arithmetic; the docker family (README
totals, the runner, the z-sandbox skill "moves the target to 5445 /
1475 / 86 at v1.2.107", the refresh summary's wave label + the
next-refresh brief, `env_settings_explained` P285–P331); the poster
(P331 plan links, figures, schema v1.2.107); the dev-sandbox skill's
P331 in-step lessons (the definer's own whitelist; a vocabulary
extension is a rung; a selection-wide logging config can silence a
logger a test asserts on). Screenshots:
`docs/screenshots/p331_{login_desktop,dashboard_desktop,reports_f5_desktop,mobile_nav_open}.png`.
