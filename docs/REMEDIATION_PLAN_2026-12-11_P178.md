# REMEDIATION PLAN — P178 (2026-12-11, session 365)
## The lint-scripts gate-honesty repair (the cycle's live find — the Makefile's own third ruff target is standing-RED) + the z-sandbox count re-pin (the mirror's expected totals, three sprints behind the manifest) + the M-08 DB-CHECK rung (schema v1.2.47 CONSTRAINT-ONLY — the FILED-record Box 13 non-negativity pin) + the F-7 WebAuthn step-up sid gate (the TOTP arm's own shape)

| Item | Value |
|---|---|
| Input | The owner's cycle prompt (the full task chain: refresh → docs → env → audit → mobile-nav → vitest/playwright verification → the two audit reports validated → the remediation plan → TDD execution → screenshots → .env.example → the docs/Docker batch → worklog → commit + push). The P177 record landed three legs (the reminder-recipient RLS repair, the enrolment-prompt five-surface batch, the lister-default footgun rung v1.2.46); the push landed (`77e1b0b6` + the owner's `8f78e8a3` raw-log `session_364.md`, doc-only, verified by this session's `git pull`). This cycle's live re-validation (the SIXTH consecutive audit-revalidation pass) confirmed every P177 leg landed in the code AND in both live DBs (v1.2.46, the `DEFAULT false` lister, the 9 beat rows, the demo substrate intact) — and found this cycle's own live find in the repo's OWN GATE SURFACE: the Makefile's `lint-scripts` target (the third ruff gate, the one its own comment calls "a gate nobody runs is a rubber stamp") is standing-RED with 49 E501 violations across 11 scripts, 44 of them already present at the P176 and P177 bases — the sessions' verification-matrix line "ruff 0 all three gates" ran a DIFFERENT command (the repo-root default profile, `ruff check scripts/`, whose default E4/E7/E9/F rule set does not include E501). The P160 gate-honesty suite pins the bare + mechanical gates but never the scripts gate — the exact honesty gap P160 itself was built to close |
| Base | `8f78e8a3` (the owner's session_364 raw-log over the pushed P177 `77e1b0b6`) |
| Doctrine | The P145–P177 audit-remediation doctrine: RED-first, typed error codes, the honest guard. The P160 gate-honesty doctrine (a gate that passes while the tree is dirty is not a gate — pin EVERY invocation the verification matrix names). The P149/P175 sid-lineage doctrine (the step-up window is session-bound; a sid-less actor is fail-closed — the TOTP arm refuses typed, the WebAuthn arm must match). The P146 no-negative-box doctrine (the refusal fires at the statutory boundary — the schema CHECK is the belt-and-braces pin of what the service already guarantees). The P158/P160/P174 version-pin family convention (the in-step repin rides the schema header bump). The P91 §13-ladder gate (the newest rung is documented + the family moves in step) |
| Standing gate at base | pytest **3000/3000** (two consecutive clean runs: 84.9 s and 85.3 s) · vitest **1118/1118 (138 files)** (foreground, 211 s) · **e2e:full 86/86 PASSED** (6.3 m, the live runner — the daemonized backend with the fresh /tmp/backend.log) · tsc 0 · eslint 0E (3 documented warnings) · ruff bare 0 + mechanical 0 (the Makefile's own two targets, via the backend venv) + root default profile 0 — **but `make lint-scripts` RED (49 violations — the live find)** · mypy ratchet **0/0** · rls_smoke **13/13** (the app-role server on :8001) · mobile-nav **17/17 (verdict #147: NO TailwindCSS v4 bug — this session's own baseline run, PRE-change)** + translate PROBE PASS · env sweep zero drift · corpus + census + Docker static gates green (20 rows; badge **4204**) · the repin `--check` in-step · the typing remainder re-measured (**4045/275, unchanged from P177**) |

---

## 0. The audit reports' validation (the cycle's mandated review)

Both independent audits (2026-12-09, at `12da3656`/P144-era) re-validated
finding-by-finding against the live tree at `8f78e8a3`, this session:

- **Report 1** (MFA/GST): **25 CLOSED** (re-verified live: H-03's
  statutory pair, the P146 negative-box entry+filing gates, the P106
  GL↔F5 reconciliation, the M-01 Box-13/RC fix — the PAD no longer
  carries the "= Box 4" row) · **3 PARTIAL** (M-04 the accepted-design
  oracle; M-06 the scope-half — five seams gated, the
  PDPA/GST-amend/F7/tax-code/bank-write seams forward as product ADRs;
  **M-08 the residuals — this sprint's Leg C closes the DB-CHECK leg**:
  the negative-override refusal landed at P146, the PAD row was
  corrected at P106, the GL sourcing stays a registered product
  decision [the revenue-account flag in the COA — the OVR/myTax
  decision family]) · 1 N-A (I-03).
- **Report 2** (infrastructure/RLS/beat): **16 CLOSED** (I-04
  re-verified closed at P177 — both RLS-bound reads inside the window,
  re-proven by this session's pytest run) · 1 PARTIAL (H-02
  ADR-deferred by design) · 1 OPEN registered product decision (I-05
  — the OVR/catalogue follow-up pass) · 2 N-A (I-01, I-03).
- The forward register re-verified: the typing remainder
  re-measured by execution (`mypy tests` → **4045 errors / 275
  files** — unchanged); M-06's seam extension, F-7 (**this sprint's
  Leg D**), the reminder increments and the standing product decisions
  all genuinely open.

**The validation's own live find (this cycle's Leg A):**

- **F-1 (MEDIUM, the repo's own gate surface — CONFIRMED BY EXECUTION):
  the Makefile's `lint-scripts` target is standing-RED — 49 E501
  violations across 11 repo scripts — and has been red since at least
  the P176 base (44 violations at `260304c3`, 44 at `4b780237`), while
  the P176/P177 verification matrices claimed "ruff 0 all three
  gates".** The divergence: the sessions' third gate was the
  repo-root default profile (`ruff check scripts/` — ruff's default
  E4/E7/E9/F rule set excludes E501, so it passes), NOT the Makefile's
  own `lint-scripts` target (whose closed-class selector INCLUDES
  E501 with the root pyproject's line-length=100). The 49 violations:
  the `bump_status_corpus_pNNN.py` family (P154→P177, 47 violations —
  the replace-pair corpus strings) + `e2e_endpoint_freq_p113.py:15`
  (the UUID-regex line) + `p173_postfix.py:66` (the import-block
  regex). P177's own `bump_status_corpus_p177.py` added 5 of them —
  the drift grows every sprint the corpus bumps. The Makefile's own
  comment ("a gate nobody runs is a rubber stamp") is the indictment;
  the P160 gate-honesty suite pins the bare + mechanical invocations
  but never the scripts gate. **The fix (Leg A): the missing pin —
  the P160 suite's own subprocess shape, a RED row that runs the
  lint-scripts selector on `../../scripts` — plus the honest repair
  (the P59 wrap-pair-data noqa convention for the bump family + the
  two wrapped regex lines).**
- **F-2 (MEDIUM, the z-sandbox count drift — verified by reading):
  `docker/run_z_sandbox_tests.sh` pins the mirror's expected totals at
  backend 2931 / web 1075 (five spots), and `docker/README.md` at
  2931/1075/86 (the "Expected suite totals" row) — three sprints
  behind the manifest (3000/1118/86, badge 4204); the README's
  provenance row even says "backend 2940 passed" (the session_349
  matrix, older still).** The z-sandbox's own purpose ("mirror the
  sandbox so the same test results can be validated independently")
  requires the expected totals to track the manifest — the mirror runs
  the SAME suites from the SAME mounted tree. No live mirror run has
  happened since the P175-era counts (this sandbox has no Docker
  daemon — the static gates + the coherence gate are the verifiable
  surface; the live re-run stays deferred to a Docker-capable host,
  recorded honestly). **The fix (Leg B): the drift-detector static
  gate (a RED row comparing the script's + README's expected totals
  against `scripts/status_manifest.json`) + the re-pin to the
  post-P178 manifest counts + the provenance note (the last LIVE
  mirror run stays dated 2026-12-10; the expected totals track the
  manifest).**
- **F-7 (LOW-MEDIUM, the registered forward item — the P175 finding,
  re-verified open): the WebAuthn step-up finish's sid-less arm
  answers 200 with a dead window while the TOTP arm refuses typed.**
  `mfa_service.step_up` (TOTP) refuses a factor-holding sid-less
  caller with the typed `step_up_sid_missing` ValidationError BEFORE
  any code check (fail-closed, no state burned — the P149/Leg B
  shape). `webauthn_service.finish_authentication`'s `step_up` arm
  (the P175 N-4 semantics) lets the sid-less finish COMPLETE: it
  consumes the challenge, writes `mfa_step_up_sid=None` (clearing the
  lineage — strictly safer than the old TTL-extension), and returns
  200 with `step_up_expires_at` — a window the gate can never honor
  (`require_step_up` demands sid equality; a NULL stamp_sid always
  refuses). The operator sees success, retries the operation, and
  gets the SAME 403 again — the loop's only exit is guessing. The
  client's StepUpPrompt surfaces the backend message via
  `refusalMessage` (the inline `step-up-error` surface), so the TOTP
  arm's remedy copy ("re-login to mint the session lineage") already
  renders when the code flows. **The fix (Leg D): the `step_up` arm
  gains the TOTP arm's own gate — a sid-less caller is refused with
  the typed `step_up_sid_missing` BEFORE the challenge consumption
  (the login/passwordless arms are unaffected — they mint their own
  session and never read the sid).**
- **M-08's DB-CHECK leg (the registered forward item — verified open):
  the schema has NO CHECK constraint pinning the statutory
  FILED/AMENDED record's Box 13 non-negativity** — the service gates
  (P146: the negative-override entry refusal + the filing-boundary
  refusal) are the only guards; a future service regression could
  file a negative Box 13 with nothing at the schema layer to stop it.
  The `gst.return` CHECK family already pins the derived-total
  invariants (`chk_box4_total`, `chk_box8_net`, `chk_box18_net`,
  `chk_box20_total` — all with the DRAFT exemption shape); the live
  DBs hold ZERO negative box13 rows (probed both). **The fix (Leg C):
  schema rung v1.2.47 CONSTRAINT-ONLY — `chk_box13_nonnegative:
  CHECK (status NOT IN ('FILED','AMENDED') OR box13_total_revenue >=
  0)`** (the FILED/AMENDED statuses are the statutory record — the
  exact boundary the P146 gate owns; DRAFT/COMPUTED/REVIEWED rows may
  legitimately carry a negative computed box13 that the filing
  boundary then refuses — the rung must not break the compute path).

**Out of scope this sprint (registered, honest):** the tests-tree
typing remainder (4045/275, unchanged); M-06's seam extension (a
product ADR each); M-08's GL-sourcing leg (the revenue-account flag —
the OVR/myTax product-decision family); the myTax integration
(ADR-P154); the reminder flow's own product increments; the standing
product decisions (the OVR catalogue + the myTax reopen conditions);
the z-sandbox LIVE re-run (no Docker daemon in this sandbox — the
static gates + the count re-pin are the verifiable surface).

## 1. Leg A — the lint-scripts gate-honesty repair (F-1, TDD RED-first)

The P160 doctrine extended to the third gate:

- **RED (the pin, in the P160 suite's own file class — a NEW file
  `tests/security/test_scripts_gate_honesty_p178.py`):** a subprocess
  row running the Makefile's exact lint-scripts invocation
  (`ruff check --select W291,...,E501,S110,SIM105,F541 ../../scripts`
  from `apps/backend`, the backend venv's own ruff binary) asserts
  exit 0 — TODAY IT FAILS (the 49 violations, the row's own error
  dump listing them). Plus the noqa-convention pin: the
  `bump_status_corpus_p*.py` family each carry the file-level
  `# ruff: noqa: E501` header (the P59 wrap-pair-data convention);
  the two stragglers' wrapped lines stay under 100 cols.
- **GREEN (the honest repair):**
  1. `scripts/bump_status_corpus_p{154,155,156,157,173,174,175,176,177}.py`
     (9 files): the file-level noqa header, the P59 convention's own
     comment shape ("this file's business is long lines: the wrap
     pairs carry the exact corpus replace-pair strings as data").
  2. `scripts/e2e_endpoint_freq_p113.py:15` and
     `scripts/p173_postfix.py:66`: the two regex lines wrap via
     adjacent string-literal concatenation (identical string value —
     the mechanically-safe fold).
- **The verification line gains the THIRD gate's honest name:** the
  sprint's matrix runs `make lint` + `make lint-mechanical` +
  `make lint-scripts` (the Makefile's own three targets, via the
  backend venv's PATH) — and the pin keeps them green forever.

## 2. Leg B — the z-sandbox count re-pin (F-2, TDD RED-first)

- **RED (the drift detector, `tests/security/test_z_sandbox_count_parity_p178.py`):**
  static rows that parse `docker/run_z_sandbox_tests.sh` (the
  "expect NNNN passed" log lines) and `docker/README.md` (the
  "Expected suite totals" row) and compare the parsed backend/web
  totals against `scripts/status_manifest.json`'s `backend` and
  `web_unit` — TODAY THEY MISMATCH (2931 vs 3000, 1075 vs 1118: the
  RED row's own diff). The e2e total (86) matches today but rides the
  same row.
- **GREEN (the re-pin):** `docker/run_z_sandbox_tests.sh`'s five
  count spots + `docker/README.md`'s "Expected suite totals" row move
  to the post-P178 manifest counts (backend 3000+Δ, web 1118+Δ — the
  exact numbers land with the corpus bump at close; the re-pin
  script computes them from the manifest, never hand-typed). The
  README's "Proven live (2026-12-10 … 2940 passed)" provenance row
  STAYS (it is the honest record of the last live mirror run) — it
  gains the clarifying note that the expected totals track the
  manifest (the static truth) while the provenance row records the
  live-run history.
- **The z-sandbox static gates re-run green** (the compose/Dockerfile
  shapes unchanged — only the count strings move).

## 3. Leg C — the M-08 DB-CHECK rung (F-3, schema v1.2.47 CONSTRAINT-ONLY, the census UNCHANGED)

- **The schema file** (`database_schema.sql`): the rung DDL block
  (above the VERSION CHANGELOG, the P174-functions' own placement) —
  the P104 DO-block idempotence precedent (PostgreSQL has no `ADD
  CONSTRAINT IF NOT EXISTS`; the `duplicate_object` handler is the
  idempotence): `DO $$ BEGIN ALTER TABLE gst.return ADD CONSTRAINT
  chk_box13_nonnegative CHECK (status NOT IN ('FILED','AMENDED') OR
  box13_total_revenue >= 0); EXCEPTION WHEN duplicate_object THEN
  NULL; END $$;` (CONSTRAINT-ONLY — the census counts tables/policies,
  a constraint adds neither, 39/129/34 HOLDS); the changelog row
  (v1.2.47 — the M-08 DB-CHECK leg, above the v1.2.46 row); the
  header bump 1.2.46 → 1.2.47.
- **The §13 ladder**: DEPLOYMENT §13 gains the v1.2.47 row (a v1.2.46
  host re-runs the ADD CONSTRAINT — idempotent; the §13 role rule
  rides: apply as the SUPERUSER). The rung applied live to BOTH DBs
  (verified: the constraint exists in `pg_constraint`, the zero-row
  pre-probe first — 0 negative FILED/AMENDED rows in both).
- **The version-pin family re-pin**: `scripts/p178_repin_version_family.py`
  (the P177 script's own shape — the rung-locator-skip rule, the
  historical-annotation rule) re-pins the family in-step; its
  `--check` mode gates the suite.
- **TDD RED** (`tests/security/test_box13_statutory_check_p178.py`):
  (a) the schema-source pin — the CHECK exists in the DDL with the
  FILED/AMENDED shape (today: absent — the gate fails on the current
  tree); (b) the live-DB pin — a direct INSERT of a FILED row with
  box13 < 0 raises IntegrityError (today: it inserts — the row pins
  the belt-and-braces seam); a DRAFT row with box13 < 0 still inserts
  (the compute-path guard — the P146 boundary doctrine: DRAFT/
  COMPUTED/REVIEWED carry the honest negative position the filing
  boundary refuses); (c) the inertness row — the existing P146
  service-gate rows re-run green (the service behavior unchanged);
  (d) the version family moves in step (the header + the changelog
  row); (e) the census UNCHANGED (39/129/34 — the constraint adds no
  table, no policy).

## 4. Leg D — the F-7 WebAuthn step-up sid gate (TDD RED-first)

- **RED (backend, `tests/security/test_webauthn_step_up_sid_gate_p178.py`):**
  (a) a `step_up`-kind finish whose caller carries NO sid raises the
  typed `ValidationError` with code `step_up_sid_missing` (today: it
  completes, consumes the challenge, clears the lineage, and returns
  the `step_up_expires_at` window — the row pins the refusal);
  (b) the challenge stays UNCONSUMED on the refusal (the TOTP arm's
  own shape — no state burned; today the sid-less finish burns it);
  (c) the inertness rows — the `login` and `passwordless` arms still
  complete sid-less (they mint their own session; the sid parameter
  is the step-up arm's own seam); the sid-CARRYING step-up finish
  still stamps the window (the P175 semantics hold);
  (d) the message carries the re-login remedy (the TOTP arm's own
  copy — the surface the web prompt renders via `refusalMessage`).
- **GREEN (the fix):** in `webauthn_service.finish_authentication`,
  after `_live_challenge` resolves the row and BEFORE the conditional
  consumption UPDATE: `if challenge_row.kind == "step_up" and not sid:
  raise ValidationError(<the TOTP arm's own message>, code=
  "step_up_sid_missing")` — the P149/Leg B fail-closed shape, the
  TOTP arm's own contract.
- **The web row (vitest, `step-up-prompt.test.tsx`):** the prompt's
  inline error surface renders the typed refusal message (the
  `refusalMessage` path — the surface exists; the row pins it against
  the new code's message).
- **The P175 row re-pins in-step (validated against the live tree):**
  `test_webauthn_p139.py`'s
  `test_a_sidless_finish_does_not_extend_a_sid_bound_lineage` pins
  the CURRENT contract (`finish.status_code == 200` + the sid-A
  lineage not extended) — Leg D changes that contract to the typed
  400 `step_up_sid_missing`. The row's discriminating assertion (the
  sid-A lineage is never extended by a sid-less finish) is PRESERVED
  and strengthened by the refusal; the row's status-code assertion
  re-pins to 400 + the typed code. This is a contract change on a
  registered polish row (F-7), not a deleted guard — the P175
  doctrine's own forward register sanctions it.

## 5. The vitest + playwright verification (the cycle's standing ask)

Both configs mature and green at base (re-verified this session:
vitest 1118/1118 foreground, 138 files; playwright 86/86 via the live
e2e:full runner, 6.3 m; tsc 0; eslint 0E; mobile-nav **17/17 +
translate PROBE PASS — verdict #147: NO TailwindCSS v4 bug** — this
session's own audit-run against the live dev server, PRE-change; the
POST-change re-verification lands at close). No config change is
warranted (the standing conclusion since P142 — re-verified with
this session's own runs). Leg D adds the web row; Legs A/C add the
backend rows; the e2e:full runner re-runs at close.

## 6. The verification matrix (the sprint's standing gate)

pytest **3000 + the Leg A rows (2-3) + the Leg B rows (2-3) + the
Leg C rows (4-5 + the repinned family) + the Leg D rows (3-4)** (the
corpus manifest + the six pinned surfaces + the badge move IN THE
SAME COMMIT — the P84 doctrine; ×2 consecutive clean runs) · vitest
**1118 + the Leg D row (+1)** (foreground, ×2) · e2e:full **86**
(the live runner) · tsc 0 · eslint 0E · **ruff: the Makefile's THREE
targets green — `make lint` + `make lint-mechanical` + `make
lint-scripts` (the honest third gate, via the backend venv)** · mypy
ratchet **0/0** · rls_smoke **13/13** · mobile-nav **17/17 + verdict
#148 re-verified POST-change** · env sweep zero drift (no new env
keys) · corpus + census + Docker gates green (badge 4204 → the
recomputed total; the census UNCHANGED at 39/129/34 — the rung is
CONSTRAINT-ONLY; the docker static gates + the cross-cluster
coherence + the repin `--check` + the NEW z-sandbox count-parity
gate all green) · the screenshot set (the session_365 group,
md5-unique, pixel-verified).

## 7. The deliverables batch (the cycle's own asks)

Screenshots under `docs/screenshots/` (the session_365 set — 9 pages,
2017-2025, the verifier script `scripts/verify-screenshots-p178.py`
+ `scripts/capture-screenshots-session365.js`) · the `.env.example`
trio re-verified against the sweep gate (zero drift expected — no
new keys) · `docs/DEPLOYMENT.md` — the §13 v1.2.47 rung row + the
§16 P178 row + the §7 expected counts · `API_CLI_Usage_Guide.md` —
the P178 addendum (**a REAL behavior change: the webauthn step-up
finish's sid-less arm moves 200 → the typed 400 `step_up_sid_missing`
refusal — the guide moves 3.94.0 → 3.95.0**) · the poster P178
alignment (the recomputed headline) · the dev-sandbox SKILL §8
counts + the session's own lessons (§8a-tredecies) · the z-sandbox
count re-pin (Leg B) + the `docker/README.md` version label · the
corpus bump script (`scripts/bump_status_corpus_p178.py`) · the repin
script (`scripts/p178_repin_version_family.py`) · `worklog.md` +
`docs/session_365.md` (the session number: the owner's `8f78e8a3`
consumed 364 for the raw P177 log).

## 8. Forward (registered, not executed)

1. The tests-tree typing remainder (**4045/275** — unchanged this
   sprint; the P170 milestone's next slice).
2. M-06's seam extension (PDPA erasure/export, GST amend/F7,
   tax-code + bank writes — a product ADR each).
3. M-08's GL-sourcing leg (Box 13 from revenue GL accounts — the
   revenue-account flag in the COA; the OVR/myTax decision family).
4. The reminder flow's own product increments (per-return
   preferences; a digest shape if volume warrants).
5. The z-sandbox LIVE re-run (the static gates + the count parity
   now green; the live run needs a Docker-capable host).
6. The standing product decisions (the OVR catalogue + myTax
   ADR-P154 reopen conditions — unchanged).
