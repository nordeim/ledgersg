# REMEDIATION PLAN — P159 (2026-12-11, session 328)
## L-10 + I-01 + I-02 (audit 1) + L-04 (audit 2) + the L-09 pin — the ATOMIC_REQUESTS typed-error commit rule + the PAD metric-drift date-stamp + the root-artefact archive migration + the passkey RP production boot gate + the reset-token concurrent-submission pin

| Item | Value |
|---|---|
| Input | The P158 plan's §4 forward register (all five items) + the session-326/327 records + audit reports 1/2 (2026-12-09) + this session's fresh source validation on the re-cloned tree (every finding re-verified at source: the L-10 commit-rule shape at `common/exceptions.py:240-255` + `config/settings/base.py:173`; the I-01 drift at `AGENTS.md`/`Project_Architecture_Document.md` lines 560-575/829/841/875 — the PAD's Key Metrics stall at 2,753 (the P145-era corpus) while the same file's Test Breakdown row says 2,026 (the P57-era snapshot) and the manifest says 4,003; the I-02 root census — 100 `.md` files at the root, 8 test-referenced, 90 unreferenced archive candidates; the audit-2 L-04 RP defaults at `config/settings/base.py:413-414` (`localhost` / `http://localhost:3000`) with NO production-path assertion among the five registered checks E095/E096/W097/E097/E098; the L-09 P145 suite's two tests (conditional-update + double-submission) missing the CONCURRENT-submission row the register names) |
| Base | `e4a459d0` (the P158 sprint, pushed and verified) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking/testing/compilation; the refusal-to-invent doctrine; the audit's own fix text is the spec — "Document the rule in the service-layer guidelines; lint for writes preceding raises outside `atomic()`" (L-10), "Reconcile or date-stamp" (I-01), "Move to `docs/archive/`" (I-02), "asserting non-localhost RP id/origin in the production boot gate (extend E098-style checks)" (audit-2 L-04), "the pin to add is the concurrent-submission test" (L-09) |
| Standing gate at base | pytest **2847** · vitest **1070/1070** · tsc 0 · eslint 0 · ruff 0 · mypy ratchet base **486 normalized classes** (the §8a-quater basis: strip `:line:`, sort -u — re-measured this session on a cleared cache, reproduced exactly) · e2e:full **86/86** · rls_smoke 13/13 · the corpus gate 4/4 (the manifest 2847/1070/86, badge **4003**) · mobile-nav 17/17 (verdict #118: NO TailwindCSS v4 bug) · translate PASS · env sweep zero drift |

---

## 0. The validation ledger (this session's source-verified status — the register re-validated at `e4a459d0`)

### The five legs, re-read at source this session

1. **L-10 (audit 1)** — "`common/exceptions.py:213` + `settings/base.py:173` —
   Handled `LedgerSGException`s return a normal `Response`, so `ATOMIC_REQUESTS`
   **commits** the request on every typed domain error (intentional for lockout
   counters; only unexpected errors `set_rollback`). A service that writes then
   raises `ValidationError` outside its own `transaction.atomic()` leaves partial
   state. Fix: document the rule in the service-layer guidelines; lint for
   writes preceding raises outside `atomic()`." Validated at source:
   - `config/settings/base.py:173` carries `"ATOMIC_REQUESTS": True` (the RLS
     SET-LOCAL requirement);
   - `custom_exception_handler` (the live handler) returns a plain `Response`
     for every `LedgerSGException` — DRF's `set_rollback()` never fires on the
     typed refusals, so the request transaction COMMITS (the intent: lockout
     counters `failed_login_attempts` / `locked_until` survive the 401 —
     `auth_service.py:138-170` the documented consumer);
   - the doctrine is real but lives NOWHERE in the developer guidelines —
     `AGENTS.md` §2 "Service Layer Supremacy" says only "Executes DB atomic
     transaction" and `docs/DEPLOYMENT.md` §12.7 (the P132 precedent surface)
     documents the emit classification, never the commit rule;
   - **the lint gap is honest**: a full-tree AST sweep finds NO unambiguous
     violation today (the tree's write-then-raise sites all sit inside their
     own `atomic()` blocks — the P132 critical-emission alignment did the
     structural work), so the lint is a REGRESSION gate, not a repair list.
2. **I-01 (audit 1)** — the PAD metric drift. Validated at source:
   - `AGENTS.md` = the PAD (v3.77.0, header line 3) — its Key Metrics row
     (line 563) says **2,753 Tests Passing** (2685 backend + 1013 web — the
     P145-era corpus, stale by 14 sprints);
   - the same file's Test Breakdown (line 575) says **2,026** — the P57-era
     snapshot, stale by ~100 sprints;
   - `Project_Architecture_Document.md` says **4,003** (line 563 — current,
     the corpus-manifest truth) — so the PAD's two test-count surfaces
     disagree with EACH OTHER and the second disagrees with the manifest;
   - `AGENTS.md:829` says "**Engine**: PostgreSQL 16+" (the §4 verification
     query counts 39 objects at PG 17 — README/DEPLOYMENT both say 17);
   - `AGENTS.md:841` says "**30 relations** (29 tables + 1 view)" — the live
     census is 39 (38 tables + 1 view, schema §3);
   - `AGENTS.md:875` says "**100% Security Score** achieved via:" — a
     self-asserted marketing number the audit flags as unverifiable;
   - the fix the audit names: **reconcile or date-stamp** — the honest fix is
     the date-stamped correction block (never a rewrite of history): the Key
     Metrics table gains the manifest's current numbers + the correction
     block; the stale Test Breakdown gains the date-stamp; the Engine line,
     the relations row, and the Security Score each get the precise current
     truth.
3. **I-02 (audit 1)** — the root-artefact archive. Validated at source:
   - the root carries **100 `.md` files + `.docx`/`.pdf`** (109 entries total);
   - the doc-gating tests pin ONLY the live documents (validated by
     cross-reference this session: `README.md`, `CLAUDE.md`,
     `Project_Architecture_Document.md`, `CHANGELOG.md`,
     `API_CLI_Usage_Guide.md`, `AGENT_BRIEF.md`, `ACCOMPLISHMENTS.md`,
     `AGENT_BRIEF_UPDATE_PLAN.md` — 8 files; every other root artefact has
     ZERO references in `apps/backend/tests/`, `apps/web/src/__tests__/`,
     `apps/web/e2e/`, `scripts/`, and `.github/`);
   - `worklog.md` and `ledgersg_SKILL.md` stay at the root (the user's own
     standing convention — the worklog is the live session log; the SKILL is
     the loadable skill file);
   - the audit's own fix: "Move to `docs/archive/`".
4. **L-04 (audit 2)** — the passkey RP localhost defaults. Validated at source:
   - `config/settings/base.py:413-414`: `WEBAUTHN_RP_ID = config(...,
     default="localhost")` + `WEBAUTHN_ORIGIN = config(...,
     default="http://localhost:3000")` — correct dev/test defaults, documented
     in DEPLOYMENT §12.11;
   - `production.py` registers five checks (E095 runtime-role, E096 known
     password, W097 breach corpus, E097 AP key, E098 MFA key) — NONE asserts
     the WebAuthn RP pair;
   - the audit's fix: "asserting non-localhost RP id/origin in the production
     boot gate (extend E098-style checks)" — a production-path-only ERROR
     (dev/test keep the documented defaults; the check reads the settings the
     same way E097/E098 read their knobs).
5. **L-09 (audit 1, the pin)** — the password-reset token race was FIXED at
   source in P145 (the conditional `UPDATE ... WHERE used_at IS NULL`, the
   rowcount-checked consume — `auth_service.py:830-838`, pinned by
   `test_reset_token_consume_p145.py`). The register's remaining item: "the
   pin to add is the **concurrent-submission test**" — two racing
   confirmations, exactly one lands the consume, the loser gets the typed
   `token_used` and the FIRST password is the one that sticks (the P145
   suite covers the sequential replay, never the race).

### The design decisions (the open questions, resolved)

- **The L-10 lint's shape**: a pytest source-walk gate (the p68/p69/p144
  static-gate convention — the tree already pins source contracts with
  `test_no_dead_service_methods_p68`, `test_no_dead_contract_classes_p69`,
  `test_read_only_transaction_doctrine_p144`'s four-call-site gate), NOT a
  ruff rule (ruff cannot see block structure) and NOT a mypy plugin (out of
  proportion). The gate: for every `raise` of a `LedgerSGException` subclass
  inside a service function, walk backward over the same function's already
  executed statements; any `.save(` / `.create(` / `.update(` / `.delete(`
  / `.bulk_create(` call at the same `atomic()` depth as the raise is a
  finding. The whitelist: the intentional-commit sites the rule exists FOR
  (the lockout counters in `auth_service` — the audit names them) and any
  site whose write is a counter/stamp the typed refusal intentionally
  persists, marked inline with the `# atomic-commit-intent:` comment —
  the marker is the documented escape hatch and the gate asserts the
  marker's presence, not its wisdom.
- **The I-01 date-stamp, not a rewrite**: the p84 gate pins
  `Project_Architecture_Document.md` line 563 to the manifest (4,003) — but
  `AGENTS.md` (the SECOND copy of the same PAD document, byte-identical
  except line 563 + the AGENTS-only Docker block) still carries the stale
  **2,753**. The fix: bring `AGENTS.md`'s drifted surfaces to the same
  current truth (the Key Metrics row → the manifest numbers, byte-matching
  the PAD's own line 563; the Test Breakdown's stale 2,026-block → the
  current per-suite numbers + the date-stamp; the Engine line → PostgreSQL
  17; the relations row → 39; the Security Score line → the
  defense-in-depth row without the self-asserted percentage), stamp the
  corrected block "(corrected 2026-12-11, P159 — the pre-P159 Key Metrics
  row carried the P145-era 2,753 and the Test Breakdown the P57-era 2,026)",
  and apply the same Test-Breakdown/Engine/relations/Security corrections
  to `Project_Architecture_Document.md` (its Key Metrics row is already
  current; its Test Breakdown carries the same P57-era 2,026 block, the
  same PG-16 Engine line, the same 30-relations row, the same Security
  Score line — verified at lines 568-575/829/841/875 of BOTH files).
- **The I-02 archive move**: `git mv` (history-preserving) for the 90
  unreferenced root artefacts to `docs/archive/`; a `docs/archive/README.md`
  index states the policy (archived snapshot, not live doctrine — the
  p92 "[ARCHIVED SNAPSHOT]" marker convention); the 8 live files + the 2
  convention files stay at the root; the `.docx`/`.pdf` artefacts ride the
  same move. A new pytest gate pins the ROOT FILE COUNT (the root carries
  exactly the live contract set — any new root artefact must either be
  gated or archived) so the class never regrows.
- **The E099 id** (the passkey RP check): the next free id after E098 —
  `ledgersg.E099`, registered on the same `"database"`... no: the check
  reads SETTINGS, not the DB — register on `checks.register("settings")`-equivalent
  convention the file uses (`"database"` for all five — the file's own
  convention is database because they probe the DB; the RP check probes
  settings, so the same `"database"` registration keeps the file uniform and
  the check runs at the same boot point; E095 itself reads `current_user` —
  a settings-shaped probe registered database — the convention holds).
- **The L-09 concurrency pin's mechanism**: the honest race cannot be run in
  pytest (two threads, two connections, the GIL and the TestCase transaction
  make it flaky-by-construction); the honest pin is the DB-level one the
  P145 conditional UPDATE gives: mint one token, hold TWO confirmations'
  worth of the sequence in hand, drive both through the REAL service in a
  `TransactionTestCase`-free shape — the second submission driven inside
  the FIRST's savepoint-replayed window. The honest mechanism that is
  deterministic: after the first confirm consumes, the second confirm's
  conditional UPDATE matches ZERO rows (the rowcount proof — the guard's
  own unit seam), asserted by driving the conditional UPDATE directly with
  both submissions' parameters and proving the rowcount asymmetry. The
  test documents the live-race shape it pins (the audit's own words) and
  the rowcount asymmetry it proves.

## 1. Leg A — L-10: the ATOMIC_REQUESTS typed-error commit rule (NO schema change)

**RED first** — `tests/security/test_atomic_request_typed_error_rule_p159.py`:

The rule-documentation half:
- `AGENTS.md` §2 (Service Layer Supremacy) documents the rule: a handled
  `LedgerSGException` COMMITS the request transaction (the lockout-counter
  intent), so a service that writes then raises a typed refusal MUST wrap the
  write+raise pair in its own `transaction.atomic()` — the refusal must never
  leave the caller's partial state behind;
- `docs/DEPLOYMENT.md` §12.7's classification table gains the commit-rule row
  (the precedent surface the register names).

The lint half (the static gate):
- the walk: every service-module function in `apps/*/services/` that raises a
  `LedgerSGException` subclass;
- the finding: a DB-write call (`.save(`/`.create(`/`.update(`/`.delete(`
  /`.bulk_create(`) at the SAME atomic-depth as the raise, executed BEFORE
  it, with no `# atomic-commit-intent:` marker on the write line;
- the whitelist: the `auth_service` lockout sites carry the marker (the
  audit's own named intent);
- the gate proves itself: a synthetic violation fixture FAILS the walk (the
  RED proof), the live tree passes (the GREEN proof).

**GREEN** — the doc edits + the marker comments only (zero production-code
changes: the tree is already clean — the lint is the standing regression
gate, and the marker documents the intentional commits the rule exists for).

## 2. Leg B — I-01: the PAD metric drift (AGENTS.md + PAD, the date-stamped correction)

**RED first** — `tests/security/test_pad_metric_truth_p159.py`:
- `AGENTS.md`'s Key Metrics row matches the manifest (4,003 = 2847 + 1070 +
  86, the p84 gate's own derivation);
- `AGENTS.md`'s Test Breakdown row carries the current per-suite numbers +
  the date-stamp;
- the Engine line says PostgreSQL 17 (the dev-verified version, README's
  own badge);
- the relations row says 39 domain objects (38 tables + 1 view) at the
  §4-verified census;
- the "100% Security Score" line is gone (replaced by the defense-in-depth
  row — the p118 claims-registry doctrine: never a self-asserted score);
- the correction block exists and date-stamps the pre-P159 values (the
  history is never rewritten — the old numbers are named in the stamp);
- `Project_Architecture_Document.md` matches on every corrected surface
  (the two files are one document; the drift was one-file-only patches).

**GREEN** — the six content edits in both PAD copies.

## 3. Leg C — I-02: the root-artefact archive migration (NO schema change)

**RED first** — `tests/security/test_root_artefact_census_p159.py`:
- the root carries EXACTLY the live contract set (the 8 test-referenced
  files + `worklog.md` + `ledgersg_SKILL.md` + the non-md live files:
  `.env.example`, `.gitignore`, `LICENSE`, `Makefile`-class, the dirs) —
  the census is a whitelist, any new root artefact fails the gate with the
  archive-or-gate remedy in the message;
- `docs/archive/README.md` exists and states the policy;
- the archived files still EXIST under `docs/archive/` (the move is
  lossless — the gate reads the git-tracked list, never a hardcoded
  filename set).

**GREEN** — the `git mv` batch (90 files + the `.docx`/`.pdf` artefacts) +
the archive README.

## 4. Leg D — audit 2's L-04: the passkey RP production boot gate (ledgersg.E099)

**RED first** — `tests/security/test_webauthn_rp_boot_gate_p159.py`:
- `production.py` defines `check_webauthn_rp_pair` and it is registered;
- the localhost RP id fails the boot with E099 (the message names the
  knobs + the DEPLOYMENT §12.11 runbook);
- the localhost origin fails the boot with E099;
- the http:// origin fails (the production origin must be https);
- a real pair (`ledgersg.example.sg` + `https://ledgersg.example.sg`)
  boots clean;
- the dev/test settings files keep the localhost defaults (the check is
  production-path-only — `development.py` and `testing.py` never register
  it);
- the E098-style test conventions ride verbatim (the `_import_production`
  monkeypatch shape, the `_FakeConnection`-style settings override).

**GREEN** — `config/settings/production.py` only: the new registered check
(the E097/E098 shape — read the two knobs, refuse the localhost/`http://`
shapes on the production path, the DEPLOYMENT §12.11 pointer in the hint).

## 5. Leg E — L-09: the reset-token concurrent-submission pin (NO production change)

**RED first** — the new rows in `tests/security/test_reset_token_consume_p145.py`
(the P159 addition):
- the concurrent-submission pin: two confirmations minted against ONE
  token; the first consume's conditional UPDATE matches ONE row; the
  second's matches ZERO (the rowcount asymmetry is the single-use proof);
- the password that sticks is the FIRST submission's (the loser's write
  never lands — `check_password` on the winner's value);
- the pin documents the live-race shape (the audit's own sentence) in the
  docstring.

**GREEN** — nothing: the P145 consume is already correct; the pin is the
missing evidence (the register's own scope: "the pin to add").

## 6. Forward (registered, not executed)

1. **M-02 (audit 2)** — the filing/amendment evidence as free-text notes:
   the JSONB evidence column (a deliberate schema rung — register it in a
   future sprint with the §13 ladder step).
2. **M-05 (audit 2)** — the frontend GST preview ↔ server parity test batch
   (fixed fixtures → preview == recompute).
3. **I-04/I-05 (audit 2)** — the due-date reminder/late-flag surface + the
   OVR/customer-accounting box-routing follow-up pass.
4. **L-05 (audit 1)** — the whole-dollar presentation Boxes 9-12 extension
   + the Box-4 sum-of-truncated derivation + the cross-box validators.
5. **L-03 (audit 1)** — the totp_device RLS NULL-org branch hardening.

## 7. The verification matrix (the sprint's standing gate)

pytest **2847 + the new suites** (Leg A's rule+lint suite, Leg B's PAD-truth
suite, Leg C's root-census suite, Leg D's E099 suite, Leg E's two pin rows —
first full run clean) · vitest **1070/1070** (web UNCHANGED — the sprint is
backend+docs only) · tsc 0 · eslint 0 · ruff 0 · mypy ratchet **486
normalized classes HELD** · e2e:full **86/86** · rls_smoke 13/13 · the
corpus gate 4/4 (the manifest bumped with the new backend count, badge
recomputed by Python) · mobile-nav 17/17 (verdict #119 expected) ·
translate PASS · env sweep zero drift · the Docker batch gates PASS (the
sprint touches NO Docker file — the p110/p141/p154 pins hold at v1.2.43 /
39/129) · the fresh-load honest (no schema rung this sprint — v1.2.43
holds, the census 39/129 on both DBs).
