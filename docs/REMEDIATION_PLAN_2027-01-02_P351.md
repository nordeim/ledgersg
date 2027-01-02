# REMEDIATION PLAN — P351 (session 707, 2027-01-02): the contained-stack MFA enrolment wave

The owner's `docs/session_706.md` is the verbatim capture of the P350 completion —
no new code, no new reports, no new rulings. The register's owner-ruling rows are
unchanged. This wave's work comes from the standing instruction's own lens: **a
rigorous audit of the recent waves' changes** (P349/P350) — and this time the
audit's find is in MY OWN P336/D4 deliverable, not the register.

## 1. The validation ledger (Wave A — the fresh audit)

| Row | Verdict |
|---|---|
| The P349 guards (the rotation's is_active re-check + blacklist; the finish's re-check) | **Verified sound** — the forced-reset arm's own doctrine, the fail-closed blacklist guards; the diffs re-read in full |
| The P350 mfa_service changes (the confirm rowcount honour; the pepper gate at both mint tops; the three settings literals) | **Verified sound** — the placements match the plan; the inertness controls hold (the P350 gate's rows 3-4) |
| MFAA-08 (source-regex concurrency gates) | **BY DESIGN** — the deterministic-repro doctrine (P146's house pattern; executed parallelism is flake-prone; the register keeps it Informational) |
| MFAA-09 (the `deactivate` docstring's "ONE factor per user") | **CONFIRMED INACCURATE** — `begin_registration` carries no anti-coexistence guard (the P147 password re-auth + the factor-add step-up only), so a confirmed-TOTP user CAN hold a live passkey; the uq_totp_device_live index constrains TOTP rows only. The BEHAVIOR is the stricter posture (the step-up demand holds regardless); only the doc's justification is false. **Closed this wave (B5).** |
| MFAA-10 / MFAA-11 | **REGISTERED** (informational — the password-holder griefing vector; the fail-open audit emission legs — both the documented availability doctrine) |
| **The fresh find — the contained backend stack's MFA enrolment is fail-closed by construction** | **CONFIRMED** — `docker-compose.yml`'s backend-env sets NEITHER `MFA_ENCRYPTION_KEY` NOR `MFA_RECOVERY_PEPPER`: `begin_enrollment` dies at `seal()` (the typed envelope error — `_fernet()` fails closed on an empty key), and since P350 the service profile's `MFA_RECOVERY_PEPPER_REQUIRED=True` would refuse `confirm_enrollment` with `mfa_recovery_pepper_required`. The stack that promises agent-interactive MFA has NEVER been able to complete a single enrolment. The E098/E100 boot gates never caught it: both are rows-present windows — a fresh database has no sealed rows, so boot passes and the FIRST enrolment dies. **Closed this wave (B1–B4).** |
| The z-sandbox family (the mirror) | The same two keys are absent from `docker/z-dev-sandbox.env` — **REGISTERED mirror-side** (the F-06 env-omission family; the standing exclusion applies — the owner's rebuild decision, never touched here) |
| The standing loop (the mirror) | **Verified green**: zero-filing 20/20 exit 0; the live harness 46/1/47 (the one failure the registered F-05 row); the browser probe 8/8 zero page errors; the mobile nav 12/12 — no Tailwind v4 bug, the fourteenth consecutive sprint |

## 2. The waves

**Wave B — the fixes (TDD, RED first):**

- **B1 — the orchestrator's mint** (`backend_api_service_docker.sh`):
  `ensure_docker_env` mints `LEDGERSG_DOCKER_MFA_ENCRYPTION_KEY` (a
  Fernet-shaped key: urlsafe-b64 of exactly 32 random bytes, padding kept — the
  `cryptography` library's own validation demands it) and
  `LEDGERSG_DOCKER_MFA_RECOVERY_PEPPER` (48 random chars, the SECRET_KEY recipe)
  on a fresh `.docker.env`, and **idempotently appends** the pair to an existing
  file that lacks them (the pre-existing deployments — none of which can hold
  sealed rows, since the seal itself was impossible — gain the keys without a
  `reinit`).
- **B2 — the compose rows** (`docker-compose.yml`'s backend-env anchor): both
  keys join the env as `${VAR:?…}` REQUIRED rows (the SECRET_KEY shape), with
  the enforcement-chain comment: compose refuses unset/empty, E098 refuses a
  set-but-invalid Fernet key at boot, E100 refuses a weak pepper at boot — the
  chain is airtight without a new health probe (the surgical lesson).
- **B3 — the gate** (`tests/security/test_mfa_enrolment_truth_p351.py`, ~8
  rows): the compose rows present and required-shaped; the orchestrator's fresh
  mint lines; the idempotent append block; **the live Fernet proof** (execute
  the recipe, validate with the venv's `cryptography`); the pepper recipe's
  32+ shape; the boot-chain source pins (E098's set-key format check, E100's
  strength check); and the MFAA-09 docstring rows (the inaccurate claim gone;
  the coexistence truth present).
- **B4 — MFAA-09's docstring fix** (`mfa_service.py`'s `deactivate`): the
  corrected truth — factors CAN coexist (a confirmed-TOTP user may hold a live
  passkey); the P190 privileged clause is satisfied not by "no second factor
  can remain" but by the step-up window's possession proof, and where a passkey
  remains the account KEEPS a second factor through the disarm — the demand
  never weakens. Comment-only; the behavior (the stricter posture) is
  untouched.

**Wave C — corpus re-pin + documents + delivery:** the manifest to P351 /
session_707 / the observed figures (backend 6116 → 6116+N, the gate's rows;
badge moves with it; web 1565 / e2e 96 hold); the surfaces the gates name
(the `grep -E` lesson applied — no BRE sweeps); the CHANGELOG 3.172.0 head;
`docs/session_707.md`; the `worklog.md` entry; the dev-sandbox skill addendum;
the `.env.example` zero-drift check; the docker/README + env_settings_explained
notes for the backend family's two new env rows; the local-stack screenshot
set; the commit + push + email.

## 3. ToDo

| # | Item | Status |
|---|---|---|
| 1 | Wave A — the fresh audit | DONE (§1) |
| 2 | B3 — the gate, RED first | DONE (7 RED / 1 chain-pin GREEN) |
| 3 | B1 + B2 + B4 — the fixes, GREEN | DONE (8/8; the regression sweep 89 passed; ruff/mypy/ratchet clean) |
| 4 | The full backend suite + the web gates + the corpus battery | DONE (6119/4/1 of 6124; the battery 130/130; vitest 195/1565 ratchet green; tsc/eslint 0) |
| 5 | Wave C — the re-pin, the documents, the screenshots, the commit + push + email | DONE |
| 6 | F-05; GSTA-01 (relabel ruling); GSTA-02/03/06/07; F-04/GSTA-04/05/08; MFAA-05 (ruling); MFAA-08/10/11 (by-design informational); F-06…F-12 (+ the z-sandbox env's two MFA keys — the mirror rebuild's checklist); the v1.2.110 family (MFAA-07's proposal annexed); M-01b; a live Docker boot | REGISTERED — owner rulings (unchanged) |

## 4. Gates recorded this wave

In `docs/session_707.md`: the backend zero-skip run, the vitest run with the
coverage ratchet, the mirror standing loop, the mobile-nav 12/12, the corpus
battery after the re-pin.
