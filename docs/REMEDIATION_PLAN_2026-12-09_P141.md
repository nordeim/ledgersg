# Remediation Plan — P141: the breach-alert FORCED-RESET ESCALATION (the register's head) + the Docker census-coherence repair (the container stack's stale 37/123 pair)

> **Date:** 2026-12-09 · **Sprint:** P141 · **Session:** 292
> **Source register:** the two 2026-12-08 independent audits (committed
> `b8e097fc`, both auditing HEAD `314620ed` = the P127 tree;
> re-validated finding-by-finding in the P128 plan's §0 ledger and every
> P129–P140 plan since). This sprint executes **the P140 plan's §4
> register row 1** — the forced-reset escalation for breach-alert hits
> (the P138 breach-corpus screening's escalation half: the
> security-alert email + the BREACH_ALERT audit row + the
> `breach_alerted_at` once-stamp exist; the forced password reset on
> the next login does NOT — a corpus-hit user keeps signing in with the
> very password the corpus implicates, forever) — plus **this session's
> own live Docker find** (§B below): the contained backend stack's
> fail-closed census cluster is TWO RUNGS STALE — a fresh container
> first-boot of the current v1.2.33 schema would ABORT and crash-loop
> on a correctly-loaded database.
>
> - **The audit's finding (H-02, High — the context):** "one phished
>   password yields full filing/payment/export control; weakens the
>   PDPA s24 reasonable-protection story for privileged roles." The
>   MFA core is landed in full (TOTP P136, step-up P137, breach
>   screening P138, passkeys P139, the posture completion P140). The
>   residual this sprint closes is the screening's ESCALATION half —
>   the NIST 800-63B §5.1.1.2 doctrine: evidence of compromise demands
>   the credential's retirement, not just a notification email.
> - **This session's re-validation at HEAD `c7f98c57`:** the environment
>   was the FULL-SURVIVAL recycle shape (PG running with both databases
>   at v1.2.33 [the honest census 39/129 on both], Redis PONG, the
>   venv + node_modules + chromium-1208 intact, both dev servers alive
>   with the demo substrate [the login 200]) and the standing baselines
>   reproduced exactly before any change: backend **2463** · vitest
>   **997/997** · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy
>   **683/823 — zero growth** · the env sweep zero drift · e2e:full
>   **83/83** (the standing manifest, re-verified in full). The
>   escalation gap re-probed: `breach_screening_service._alert_user`
>   writes only the once-stamp (`breach_alerted_at` — the trio's dedup);
>   `login_user` carries no forced-reset gate between the password
>   verdict and the token mint; `confirm_password_reset` and
>   `change_password` clear lockout state but nothing else rides the
>   password-change paths. The Docker surfaces re-probed line-by-line
>   (the standing user requirement): `02-test-db.sh` line 34-35 pins
>   `EXPECTED_DOMAIN_OBJECTS=37` / `EXPECTED_POLICIES=123` — TWO rungs
>   stale (the P139 webauthn rung moved the live census to 39/129 and
>   updated the p110 gate's own live-load pins, but the container
>   cluster — the initdb fail-closed gate + the runtime health check +
>   the three static pins at p98/p104/p106 — was never crossed with it;
>   the two clusters have no shared gate, which is exactly how the
>   drift survived four green sprints).
>
> **The design doctrine:** both legs ride ONE schema rung **v1.2.34** —
> a single column, the domain census UNCHANGED (39 objects / 129
> policies / 34 covered tables; the P137 column-only precedent). The
> escalation follows the house typed-refusal family: the gate sits in
> `login_user` AFTER the password verdict and BEFORE the
> `mfa_required`/`webauthn_required` second-factor gates (the account
> is presumed compromised — the password itself is the suspect
> credential; the session must never mint) and BEFORE the breach
> screen (a fresh-hit user's first login completes — the trio fires
> and sets the flag mid-login — and the NEXT login is refused: the
> register's own "forced password reset on the next login" semantics).
> The refusal is calm, typed `password_reset_required`, never an
> account-lockout increment (the password was CORRECT), and its copy
> routes to the forgot-password flow (the login page's own link). The
> flag clears at BOTH password-change sites (`confirm_password_reset`
> — mailbox-proof + new password; `change_password` — old-password
> proof + new password); it deliberately survives `unlock_member_account`
> (the operator lockout unlock is a different posture — an operator
> must never silently dismiss a breach-alert escalation). The Docker
> leg is the honest repair of the container cluster + a NEW
> cross-cluster coherence gate so the class is structurally closed.

## 0. The validation ledger (this session's re-validation at HEAD `c7f98c57`)

| ID | Sev | Status | This session's re-validation |
|---|---|---|---|
| the register row 1 (the forced-reset escalation) | security-posture | OPEN — this sprint | `_alert_user` writes only `breach_alerted_at` (breach_screening_service.py:130-136 — grep re-executed); `login_user` has no gate between the password verdict (auth_service.py:174-176) and the MFA gates (:178-208); neither `confirm_password_reset` (:620-684) nor `change_password` (:345-386) carries any flag-clearing seam. The register's row is executable exactly as designed. |
| the container census cluster (this session's own find) | **Docker-path blocker** | OPEN — this sprint | `02-test-db.sh:34-35` pins 37/123; `check_docker_health.py:61,67` pins 37/123; the pins at `test_docker_backend_stack_p98.py:162`, `test_docker_backend_stack_p104.py:130-135`, `test_docker_cloud_stack_p106.py:137` pin the same stale pair — while `test_docker_backend_stack_p110.py:220-225` correctly pins the live ON_ERROR_STOP load at **39/129** (the P139 in-step). A fresh container first-boot of the current schema loads 39 objects → `verify_or_die` ABORTS (`exit 1`) → the db container crash-loops on a CORRECT schema; a booted-and-overridden stack would then read false-unhealthy from the orchestrator's `health` subcommand. Verified statically: no daemon in this sandbox (the standing constraint), so the boot-abort is proven by the p110 gate's own live-load numbers (39/129 at HEAD, this session) against the initdb's hardcoded pair (37/123) — a deterministic mismatch, not a judgement call. |
| the register's remaining rows 2–6 | — | FORWARD (unchanged) | The passkey passwordless login; the H-01 live half (the no-daemon constraint); audit 1's F-05 deeper half; the I-03 cash-discount half; the long-term register (the live Docker build proof, the IRAS API filing). |

## 1. The design (the legs, TDD RED-first)

### A. The forced-reset escalation (the backend + web legs, the v1.2.34 rung)

**A1 — the schema rung (§P141, columns only).**
`core.app_user.password_reset_required_at TIMESTAMPTZ` + the comment
("the breach-alert escalation stamp — NULL = no forced reset demanded;
non-NULL = every login is refused with the typed password_reset_required
until a password change clears it; written by the alert trio, cleared by
BOTH password-change paths"). The header bumps to v1.2.34; the §13
ladder's changelog tail gains the v1.2.34 row. No vocabulary words (the
BREACH_ALERT row already records the flag-setting moment; the existing
PASSWORD_RESET / the change-path's own word record the clears). No
tables, no policies — the census pins hold at 39/129/34.

**A2 — the model mirror.** `AppUser.password_reset_required_at`
(`null=True`, `db_column="password_reset_required_at"`, the help_text
doctrine) beside `breach_alerted_at`.

**A3 — the escalation stamp.** `_alert_user` writes BOTH stamps:
`breach_alerted_at` (the dedup — unchanged) +
`password_reset_required_at = timezone.now()` (the escalation). The
trio is now the escalation trio — the email + the audit row + the
once-stamp + the forced-reset demand.

**A4 — the login gate.** In `login_user`, after the success
failure-window reset and BEFORE the TOTP/WebAuthn factor gates:

```python
if user.password_reset_required_at is not None:
    raise ValidationError(PASSWORD_RESET_REQUIRED_MESSAGE,
                         code="password_reset_required")
```

The refusal does NOT touch `failed_login_attempts` (the password was
correct — the counter is the wrong-password meter, and the success
reset at :174-176 has already zeroed it). The typed 401 rides the
login view's existing ValidationError mapping verbatim (no view change).

**A5 — the clear sites.** `confirm_password_reset`:
`user.password_reset_required_at = None` joins the atomic save's
update_fields (beside the lockout clears — the reset is the
mailbox-proven password retirement). `change_password`: the same clear
(the old-password-proofed settings path — a flagged user with a live
session can self-clear through the settings form; the token
blacklisting both paths already perform covers the session hygiene).

**A6 — the tests (RED-first, backend).**
`tests/security/test_forced_reset_p141.py` (~11 tests): the rung pin
(the column in the SQL text + the header v1.2.34), the model pin, the
trio-escalation pin (screen_login with a corpus hit → BOTH stamps),
the sweep-escalation pin (sweep_corpus → the flag), the login-gate pin
(flagged + correct password → the typed refusal; the counter
untouched), the no-oracle pin (flagged + WRONG password →
invalid_credentials, never password_reset_required), the
unflagged-never-fires pin, the ordering pin (a flagged user with a
confirmed TOTP device and no code → password_reset_required, NOT
mfa_required), the reset-clears pin, the change-clears pin, the
operator-unlock orthogonality pin (unlock_member_account clears the
lockout only — the flag survives).

**A7 — the web branch (RED-first).**
The login page gains the `password_reset_required` branch (the typed
401 code renders the escalation copy — calm, actionable, pointing at
the forgot-password flow whose link the page already carries; NOT
masked as the generic wrong-password — the account_locked precedent).
`src/app/(auth)/login/__tests__/login-forced-reset.test.tsx` (~2
tests): the typed refusal renders the escalation copy; the plain 401
keeps the no-leak copy (the regression pin). No step-state (unlike
mfa_required, this is terminal for the form — the reset flow is the
only path forward).

### B. The Docker census-coherence repair (this session's live find)

**B1 — the constants move to the truth.** `02-test-db.sh`: 37 → 39 /
123 → 129 (+ the comment names the P139 webauthn rung and the P141
repair). `check_docker_health.py`: `EXPECTED_DOMAIN_OBJECTS = 39` /
`EXPECTED_POLICIES = 129` (+ the comment; the self-test fakes'
defaults move in step: the `b"37\n"` default → `b"39\n"`, the
policies default `"123"` → `"129"`; the drift-case fakes keep their
deliberately-wrong values). The orchestrator needs NO edit (its
VERSION probe greps the health check's own constants — fixing the
source fixes the probe).

**B2 — the stale pins move in step.**
`test_docker_backend_stack_p98.py:162` → 39; `test_docker_backend_stack_p104.py`
(the drift pin + the `b"37\n"` self-test assertion) → 39;
`test_docker_cloud_stack_p106.py:137` → 129.

**B3 — the NEW cross-cluster coherence gate.**
`tests/security/test_docker_backend_stack_p141.py`: the container
cluster's constants — the health check's pair, the initdb script's
pair — MUST equal the p110 gate's own live-load census pair (the
39/129 the fresh ON_ERROR_STOP load proves on every suite run) and
the schema file's actual header version. The two-clusters drift class
is structurally closed: the next schema rung that moves the census
fails the p141 gate unless the container cluster moves with it — the
exact gap that let this drift survive P136→P140.

### C. The documentation batch

The corpus manifest bumped FIRST (backend 2463+11 / web_unit 997+2 /
e2e 83 unchanged / the badge recomputed) + the six pinned surfaces +
the badge (the README badge + the intro + the suites rows; the AGENTS
head; CLAUDE 2.137.0; the PAD Test Coverage row; DEPLOYMENT's preamble
+ §7 expected-count) + the CHANGELOG P141 row + the API guide
**3.74.0** (the login endpoint's typed `password_reset_required` 401 —
the refusal family's newest member + the escalation semantics + the
clear paths) + both posters (the P141 row + the numbers) + the sandbox
skill §8 numbers + this session's recycle-shape note + the worklog
entry + the session_292 log + the screenshots (the session-292 capture
pair — the canonical 8 surfaces; the sprint's own surface [the login
escalation notice] captured as the extra pair member) + `.env.example`
re-verified against the codebase (the sweep green — no new knobs ride
this sprint; the file ships in the commit as the standing requirement)
+ the Docker documentation surfaces (README/AGENTS/CLAUDE — the
census-coherence repair note rides the standing Docker alternative
sections).

## 2. The work items (TDD, RED-first)

- **A —** the RED backend suite (`test_forced_reset_p141.py`) → the
  rung (the column + the header + the changelog tail) → the model →
  the escalation stamp → the login gate → the two clear sites → the
  in-step version pins (the 15 test files pinning v1.2.33) → GREEN ×2.
- **B —** the RED Docker cluster (the p141 coherence gate fails on the
  stale 37/123 first) → the constants + the self-test fakes + the
  three stale pins → GREEN (the static Docker gates re-run: p93/p94/
  p95/p98/p104/p106/p110 + the new p141).
- **A-web —** the RED vitest suite → the login branch → GREEN → the
  full vitest + tsc + eslint re-runs.
- **C —** the docs batch (the manifest FIRST) + the screenshots + the
  worklog + the session log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2463+11 = 2474**) · vitest **999/999** (997 + 2) ·
tsc 0 · eslint 0 errors / 0 warnings · ruff 0 tree-wide · mypy ratchet
**683≤823 — ZERO growth** · e2e:full **83/83** (unchanged count — the
suite re-run ×2 clean; the standing specs' logins stay single-factor —
the escalation never fires without a corpus hit, and the demo pair
never rides the corpus) · rls_smoke **13/13** · the corpus gate (the
manifest bumped FIRST) · the Docker static gates (the standing set +
the new p141 coherence gate — 59 docker-named tests) · the doc-truth
gates · the env sweep (zero drift — no new knobs) · the mobile-nav
probe (the verdict #103) · the translate probe · the screenshots
(pixel-verified) · **schema v1.2.34** (the header/census pins — the
column-only rung, the census 39/129/34 UNCHANGED, pinned by the
existing gates + the new p141 cross-pin).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **The passkey passwordless login** (the discoverable-credential
   flow — begin without email/password; a product decision away) —
   now the register's head.
2. **The H-01 live half** — the sandbox `DELIVERED` receipt (the
   standing no-daemon constraint).
3. **Audit 1's F-05 deeper half** — the read-only-transaction
   doctrine for the PDF route (architectural).
4. **Audit 1's I-03's cash-discount half** — the prompt-payment
   cash-discount display (the product decision + the schema rung).
5. **The forced-reset e2e journey** (a dedicated pair + a
   corpus-minted email + the backend restart — registered, not
   executed: the shared-pair corpus would flag the demo pair and
   every later spec's login would refuse; the dedicated-pair +
   pre-boot corpus shape is a runner-level change, deliberately out
   of this sprint's scope).
6. **The long-term register (unchanged):** the live Docker build
   proof (the no-daemon constraint, standing) · the IRAS API filing.
