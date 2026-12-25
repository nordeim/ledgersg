# REMEDIATION PLAN — P305 (2026-12-25, session 616): the capture-side's own doctrine + the mirror's own arithmetic

The wave's shape: a **small-counts wave** (backend 5142 → 5143; the E111
family's capture-side completion — the regex sees the FULL dotted token)
over the standing mandate's two inputs: the **P304 changeset self-audit**
over commit `eafca915` (the three channels — a fresh-eyes subagent pass +
a personal source verification of every finding + the register
re-validation) **and the owner's post-P304 landing** (owner commits
`ad1d6625` + `9c9257da` — `docs/session_615.md`, the register's
wave-5 re-validation §15, the consolidated-report summary, the
z-dev-sandbox start log 14, and the **z-mirror rebuild log** — the
mirror-round feedback this wave acts on).

## §0 The validation pass (every row re-checked at HEAD before planning)

### The environment (recovered from a FULL workspace reset — the fifth recycle's first full rebuild)

The recycle this time wiped the repo, the venv, node_modules, AND Redis
(the PG data dir alone survived, partially — its empty subdirectories
`pg_notify/pg_tblspc/pg_logical/{snapshots,mappings}` had to be re-created
before `pg_ctl` would start; the databases, roles, and the demo substrate
all survived intact). The rebuild: `setup_pg_z.sh`'s recovery shape +
`setup_leg_redis.sh` (Redis 7.2.5 from source, PING → +PONG) +
`setup_leg_venv.sh` (Django 6.0.11, pytest 9.0.3) + `setup_leg_web.sh`
(npm install + chromium-1208 matching @playwright/test 1.58.2) + the
`.env` contract (DB_HOST=127.0.0.1, LOG_DIR left at the documented
default) + `manage.py migrate` + both dev servers (API health `healthy`
+ database `connected`; login 200 — the demo substrate survived; the web
dev server answering 307 on `/`). **The census re-observed 48/158 on BOTH
databases BEFORE any change** (the canonical 7-schema filtered form) — the
P304 baseline intact.

### The P304 changeset self-audit register (the fresh-eyes pass + personal source verification)

| ID | The finding | This session's validation at source | Disposition |
|---|---|---|---|
| **F1 the 4-part header TRUNCATION escape (the capture-side's own false-silent)** | the header regex `Version:\s+(\d+\.\d+\.\d+)` at `base.py:822-823` captures a PREFIX of a longer dotted header: a hand-edited `Version: 1.2.101.1` truncates to `1.2.101`, passes the P304 guard clause-for-clause, equates a canonical ledger, and answers the silent `[]` — the exact false-silent class the P304 docstring claims closed (`base.py:806-810`); a 2-part `Version: 1.2` answers the None-silent the same way; neither shape is pinned | **REPRODUCED LIVE on the check function itself** (the session's own probe: the 4-part header over a canonical ledger → `[]`; the 2-part header → `[]`; the pure-regex evidence: the current pattern captures `'1.2.101'` from `'1.2.101.1'`) | **ACTIONABLE — Wave A** (the capture sees the full dotted-digit run: `(\d+(?:\.\d+)*\.?)` — the guard's `len(parts) == 3` clause becomes MEANINGFUL for the first time on this surface (the fresh-eyes F5 note: it was tautological under the 3-group capture); the 4-part shape answers the SAME malformed-header warning arm, naming the raw full header; the canonical `1.2.101` capture is byte-identical — no live-boot change) |
| **F2 the t6/t7 pins never assert the arm's identity** | the pins assert `len(verdict) == 1` + message substrings but never `verdict[0].id == "ledgersg.E111"` nor the `Warning` level — a re-id'd or level-changed arm would still pass | **Confirmed at source** (the pin file read end-to-end) | **ACTIONABLE — rides Wave A** (both pins gain the id + isinstance assertions; ~4 lines) |
| **F3 t7 lacks the Nd value-naming assertion (asymmetric with t6)** | t6 pins `"1.2.0101" in msg`; t7 asserts only `"canonical"` — the code DOES render the raw Nd header (`{file_version!r}`) but no pin proves it | **Confirmed at source** | **ACTIONABLE — rides Wave A** (t7 gains the Nd-naming assertion, one line) |
| **F4 the manifest's byte-format drift** | `scripts/status_manifest.json` re-pinned at P304 with 1-space indentation (the parent commit's file: 2-space — `git show eafca915^` answers) and NO trailing newline; functionally harmless (the p235 pin reads it via `json.loads`) but the byte format is now inconsistent with its own history | **Confirmed at source** (both forms read; the diff tail carries `\ No newline at end of file`) | **ACTIONABLE — Wave B** (this wave's re-pin restores the 2-space indent + the trailing newline) |
| **F5 the guard's regex-redundant clauses (deliberate symmetry)** | `len(file_parts) == 3` was tautological and `isdigit()` near-tautological under the 3-group capture; the EFFECTIVE guard was isascii + no-leading-zero — a defensible defense-in-depth mirror of the ledger-side guard | **Confirmed** (the clause analysis verified) | **CLOSED BY WAVE A** (the broadened capture makes `len == 3` carry real weight — the redundancy note dissolves; the docstring records the capture-side completion) |
| **F6 the dev-sandbox SKILL's ladder is only LOCALLY newest-first** | the P298+ rung is correct (P304 → P303 → …) but the global ladder remains non-monotonic: the P293 block (12-22) sits ABOVE the P304 block (12-25) and P231–P236 ascend at the ladder's bottom — pre-existing, outside the P304 claim's scope | **Confirmed at source** (the region read) | **REGISTERED** (the era-locked region; a global reorder is churn — the two pre-existing segments get the one-line era annotation this wave only if the ladder's own convention demands it; otherwise the standing row) |
| **F7 the Hostinger arithmetic row's range label lags by its own convention** | `ledgersg-hostinger-vps-deployment_SKILL.md:562` reads `P245→P303` while the count 5142 already includes the P304 pins (and will include this wave's t8) | **Confirmed at source** | **ACTIONABLE — rides Wave B's re-pin** (the label re-aims to `P245→P305` — the count-bearing label moves with the count) |
| F8 the cross-register F-label collision (two different "F6" rows in one CHANGELOG entry) | provenance-scoped everywhere; a label-space nit | Confirmed (the two sites read) | REGISTERED (informational; the future registers disambiguate by wave) |

**The fresh-eyes pass's clean dimensions, recorded**: the Wave A behavior
change matches the diff exactly (both pinned shapes rejected, the
canonical header passes, zero behavior change for the real repo header —
the live `database_schema.sql:6` `1.2.101` verified against the actual
file); t6/t7 are genuine behavioral pins (no tautology — the verdict is
produced by the check, the mocks are inputs only); the mock targets
correct (the `pathlib.Path.read_text` class patch intercepts the
function's `_Path` alias; the `django.db.connection` module patch is
picked up by the call-time import); the family slice 7/7 real; the corpus
counts consistent at HEAD across all 17 named surfaces (manifest
5142/1394/86/6622, runner ×3, README badge URL, AGENTS/PAD/CLAUDE rows,
CHANGELOG 3.126.0, poster, docker family, TESTING.md, refresh summary,
z-sandbox SKILL brief, Hostinger rows, ledgersg_SKILL 2.80.0); the
DEPLOYMENT three-duplicated-clause collapse verified byte-level; the
mypy_tests 3428 cell explainable (the ratchet counts errors in the tests
tree — a clean new file doesn't grow it).

### The owner's post-P304 landing (validated at HEAD this session)

| The owner's change | This session's validation | Disposition |
|---|---|---|
| **`docs/session_615.md`** — the P304 session's continuation narrative | read in full; the narrative's claims match the P304 changeset and the standing surfaces | closed (owner-side) |
| **the register's wave-5 §15** — the re-validation evidence log (the loop protocol's third mode: the register's first PRE-COMMIT catch; the name doctrine reaching the register's own prose — §8 row 27; the E111 family COMPLETED verdict; the M8/H5 closure verdicts; the mirror's health probes) | read in full; the §15 probes re-observed where cheap (the eyJ sweep tree-wide → zero live literals — the three matches are the detection-pattern documentation strings; the census 48/158 both DBs; the §15.2 literals re-counted: 27 credential-value occurrences (across 25 lines) over 5 value classes in the committed rebuild log — the pre-commit catch now a committed pattern-growth) | closed (owner-side; the §15.2 disposition rides this wave's Wave B) |
| **`docs/archive/z_sandbox_last_rebuild_log.md`** — the z-mirror rebuild round's terminal log (287 lines): the `--no-cache` rebuild captured P304's base.py change cleanly (the `P304/A` marker present ×2, the old naive parse gone); backend pytest **5142/0/0** (the second consecutive run, the P51 discipline); vitest **1394/0/0** (169 files); census 48/158 both DBs; the tunnel login green (register + verify-email + login + authenticated reload); the demo password verified via `check_password`; e2e skipped per the split-host tunnel posture (the CI e2e-live lane authoritative) | read in full; the counts match the P304 manifest exactly — **the mirror's own arithmetic validates the wave: the z-mirror re-aim row CLOSES with the feedback received** (the mirror rebuild at 5142 = the manifest's 5142; no rung to apply — v1.2.101 holds everywhere); the 27 literal credential occurrences (the register's §15.2 pre-commit catch, committed as-is by the owner) dispositioned by THIS wave's Wave B per the archive-tier doctrine | **the feedback ACTED ON**: the mirror row closes; the §15.2 redaction rides Wave B |
| **`docs/Independent_Code_Review_Audit_Report_2026-12-23_consolidated_report_summary.md`** + **`docs/z-dev-sandbox_containers_start_log_14.md`** — the register's wave-4 session summary + the earlier mirror rebuild round's start log (5140-era) | read in full; the start log 14 carries ZERO credential literals (the cleaner convention — supporting evidence for the §15.2 disposition) | closed (owner-side) |

### The register re-validation (the standing rows, all HELD)

The owner-side immediate actions (the revocation family, branch
protection — the eleventh consecutive round posture assumed HELD unless
probed; the git-history scrub decision; the dev-mirror posture family
ignored by design; the z_sandbox env settings unchanged); the tax-owner
ruling family, FIN-01 netting, OPS-01 pagination, BCRS, SB-I, S-L2, the
step-up sid alignment, the org-FK family, the p243 family's raw
env-honour, the parity gate's fixed scratch name + hardcoded census
ratchet + the D3 views-dimension latent, A2 status-blind membership, the
dropped VERBOSITY belt, the CI-lane follow-ups, D1's ledger COMMENT row
(rung-bound), D2's mint family boundary, the t3 header coupling, the
certification-copy phrasing note, the pre-existing stale cells (the N-3
doctrine class), the loose `isdigit()` sites, the `.before` hygiene file
(owner-bound to CON-C1), Django 6.1 (the standing skip), z-mirror (the
owner's — **the rebuild feedback received this round: all counts match;
the row closes**).

### The CON-M2 FROM-version residual — RE-VALIDATED this session (the standing outstanding row)

The P304-registered row re-validated at source per the standing
instruction ("check for any outstanding items in the most recent
remediation plan; if yes, re-validate them before including"):

- the inventory: **13** scripts (`apply_p227_bodies.py` +
  `apply_p228–p243` ×12) still lack `_rung_pre_flight` (the register's
  P298-era "15 of 33" is now 13 — P299/Wave D brought p288/p294 into the
  shared gate);
- the ordering confirmed at source in `apply_p243_rung.py`: the extraction
  guard → the PGPASSWORD env check → **the DDL lands (`:147-154`) → the
  census probe (`:155-182`)** → the backstop probes — a wrong-baseline
  database still receives the DDL before the census aborts (mitigated:
  the era-aware allow-list, the extraction guard, `ON_ERROR_STOP=1`);
- **THE DESIGN TRAP (found by this session's re-validation)**: adopting
  the shared `_rung_pre_flight` verbatim into the pre-P244 scripts would
  REFUSE genuine pre-v1.2.82 baselines — the gate classifies "the core
  schema present + the rung ledger table absent" as a DAMAGED held
  volume → `refused` → exit 1 — breaking the exact .81 upgrade path those
  scripts exist to serve (the P263-era regression class the
  era-aware allow-list was built to avoid). The correct shape is a
  FROM-aware variant: a pre-.82 volume (no ledger table) must PROCEED
  with its census FROM-pair pre-checked BEFORE the DDL; a post-.82
  volume answers already-ahead / refused per the shared gate's verdicts.

**Disposition**: REGISTERED for a dedicated doctrine-class pass (P306's
candidate row) — the re-ordering is 13 scripts' worth of design-bearing
change, NOT a mechanical adoption, and NOT a rider on this wave's
capture fix (the P304 decision-#2 principle: one doctrine row per wave,
each with its own fresh-eyes audit). The design trap documented here is
the constraint the next pass must honor.

### The environment + the baseline gates (all observed first-hand BEFORE any change)

PG 17.12 up (census **48/158 both DBs**), Redis 7.2.5 up (PING +PONG),
the backend venv (Django 6.0.11), the web node_modules + chromium-1208,
both dev servers live (API health `healthy`; login 200 — the substrate
survived; web 307 on `/`). Baseline gates launched: pytest
5142/5142 (expected — in flight at planning time; the definitive rides
§2) · vitest 1394 (in flight) · the e2e 86 lane deferred to Wave C (the
canonical runner) · tsc/eslint/ruff/mypy/ratchet lanes ride the wave's
gate matrix.

## §1 The waves (every change validated against the codebase first)

### Wave A — the capture-side's own doctrine (the fresh-eyes F1 row + the F2/F3 hardening)

The finding (reproduced live on the check function): the header regex
`Version:\s+(\d+\.\d+\.\d+)` captures a PREFIX — a hand-edited
`Version: 1.2.101.1` truncates to `1.2.101`, passes the P304 guard
clause-for-clause, and equates a canonical ledger → the FALSE SILENT
`[]`; a 2-part `Version: 1.2` answers the None-silent the same way.

The fix (the capture-side completion — the family's sixth surface): the
regex captures the FULL dotted-digit run — `Version:\s+(\d+(?:\.\d+)*\.?)`
— so the guard's `len(file_parts) == 3` clause becomes MEANINGFUL for the
first time on this surface (it was tautological under the 3-group
capture): a 4-part header answers the SAME malformed-header warning arm
(id `ledgersg.E111`), naming the raw full header `'1.2.101.1'`; a 2-part
header answers it too (the None-silent closed as a bonus shape); the
trailing-dot shape (`1.2.101.`) captures the dot → the empty 4th part →
the warning (the guard's `isdigit()` rejects the empty string). The
canonical shapes unchanged: `1.2.101` captures byte-identically →
silent `[]` — no live-boot change (the real repo header verified against
the actual file; the t1 pin + the live boot check re-observe it).

**TDD (RED-first)**: `tests/security/test_e111_file_header_p304.py`
gains **t8** — the 4-part header `Version: 1.2.101.1` (mocked read) over
a canonical ledger `('1.2.101',)` answers the malformed-header warning
naming `'1.2.101.1'`, never the truncated equated silent `[]` (RED on
the pre-fix tree: the session's own probe reproduced the `[]`). The
F2/F3 hardening rides the same file: t6/t7 gain `verdict[0].id ==
"ledgersg.E111"` (+ the `Warning`-level isinstance check); t7 gains the
Nd value-naming assertion (the raw `١٠١` renders in the message). Backend
**5142 → 5143**.

### Wave B — the mirror's own arithmetic + the audit's own honesty

- **The §15.2 redaction (the register's pre-commit catch, now committed —
  the CON-C3 archive-tier doctrine extended to its newest member)**: the
  committed `docs/archive/z_sandbox_last_rebuild_log.md` carries 27
  literal credential-value occurrences (across 25 lines) over 5 classes — the
  Z_SANDBOX fallback SECRET_KEY ×4 (the C1 fallback default, published in
  26 locations), the REDIS dev default ×7 (published in 20), the DB dev
  password ×8, `CHANGE_ME_IN_PRODUCTION` ×4, the demo password ×4 — all
  already-published dev defaults, NO new credential value (the register's
  own equality classification), but the pattern-growth at HEAD (the C1
  family's 27th location). Redacted to the P301-class marker with the
  dev-default distinction: `[REDACTED-DEV-DEFAULT-P305 — the published
  repo dev default; never a live credential — no revocation owed]`. The
  sibling evidence: the same-day start log 14 carries zero such literals
  (the cleaner convention). The 12 command-echo lines keep their
  `export Z_SANDBOX_…="[marker]"` shape — the transcript's structure
  preserved, the values marked.
- **F4 — the manifest's byte format restored**: the re-pin rewrites the
  manifest with the 2-space indentation + the trailing newline (the
  parent-commit form; the drift noted by the fresh-eyes).
- **F7 — the Hostinger arithmetic row's range label re-aimed**:
  `P245→P303` → `P245→P305` (the count-bearing label moves with the
  count — the wave's own re-pin doctrine).
- The F6 ladder annotation: the dev-sandbox SKILL's two pre-existing
  non-monotonic segments (the P293 block above the P304 block; the
  ascending P231–P236 tail) get the one-line era note if the ladder's own
  convention calls for it — else the row stays REGISTERED (the honest
  scope call, recorded either way).

### Wave C — the standing deliverables (the owner's standing instruction set)

- The mobile-nav 11-point probe (the **72nd consecutive**
  no-Tailwind-v4-bug proof, live at 375×812 through the real UI login on
  a freshly minted pair — the register + verify-email ceremony with the
  outbox-INSERT token extraction);
- the five-shot screenshot set under `docs/screenshots/` (PIL-verified,
  md5-unique; the login shot after cookies clear + reload);
- the `.env.example` sweep (zero drift re-observed — the 48 backend
  settings reads; the web's keys; the root index);
- the vitest + playwright suites re-verified green via the established
  lanes (no config churn — the P295+ settled shape);
- the corpus re-pin AFTER the definitive runs — a COUNT-CHANGING wave:
  pytest **5143**, vitest **1394**, e2e **86**, badge
  **5143+1394+86 = 6623**; the manifest note re-aimed to the P305
  narrative + `session_616`; the runner expect-lines 5142 → 5143 (×3
  sites — the p178 parity law); the version cells 3.126.0 → 3.127.0; the
  orchestration script 2.45.0; ledgersg_SKILL 2.81.0; the API guide's
  P305 Addendum; the dev-sandbox SKILL's P305 session notes (at the
  ladder's top); the poster's count cells + the sprint label; the docker
  family's count rows; the Hostinger rows (the F7 label); the PAD's Test
  Coverage rows; the CLAUDE backend row;
- `worklog.md` + `docs/session_616.md` + the CHANGELOG 3.127.0 entry.

## §2 The gate matrix (the definitive runs)

pytest (bare, `--reuse-db --no-migrations`) — **5143/5143 zero-skip**
(5142 + the t8 pin, RED-first; the hardened t6/t7 re-run green);
vitest **1394** (no web surface change); e2e **86/86** (the canonical
full runner); `tsc --noEmit` 0; `eslint` 0; `npm audit` 0 (both modes);
`make lint` ×3 0; `make lint-mypy` (0/0) + `make lint-mypy-tests`
(3428/3428) + `make warnings-ratchet` (0/0); census **48/158 both DBs**
(no rung — v1.2.101 HOLDS); `make schema-parity` PARITY ×11 (the direct
invocation with the PG env contract); the durable credential sweep
`eyJ[A-Za-z0-9_.-]{20,}` tree-wide → zero live literals; the Z_SANDBOX
literal sweep over the archive tier → zero surviving values (the §15.2
marker verified ×25); screenshots PIL-verified; the badge recomputed
from the observed trio — **6623**.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The fresh-eyes F1 row is FIXED this wave, not registered** — the
   doctrine pass's disposition: the fix is a one-line regex broadening +
   the one RED-first pin + the two-pins' hardening; the family's own
   never-false-silent doctrine (the docstring's own promise) demands the
   capture see the full token; the F5 note (the tautological `len == 3`
   clause) dissolves with the fix — the guard finally carries its full
   weight on this surface.
2. **The CON-M2 FROM-version residual stays REGISTERED (P306's
   candidate row)** — the re-validation found the design trap (the
   naive shared-gate adoption would refuse genuine .81 baselines); the
   correct FROM-aware shape is a design-bearing pass over 13 scripts,
   NOT a rider on this wave. The trap is documented in §0 as the
   constraint the next pass must honor.
3. **The z-mirror row CLOSES on the received feedback** — the rebuild
   log validated P304 end-to-end (5142/1394/48-158, the P304/A marker in
   the container, the tunnel login green); the next mirror cycle re-aims
   at 5143 through the manifest-driven runner (the §15.2 disposition
   redaction rides Wave B so the NEXT mirror log lands cleaner).
4. **The §15.2 redaction follows the archive-tier doctrine** — the
   committed rebuild log's 25 literal values (all published dev
   defaults, no new credential) redacted at HEAD per the P301 marker
   pattern (27 values across 25 lines — the line count was the register's
   own 25; the value count is 27); history is the owner's scrub decision
   (the standing revocation family); the pattern-growth stops at HEAD.
5. **The corpus re-pin AFTER the definitive run** (the standing
   doctrine) — a count-changing wave: the runner expect-lines and every
   count cell move WITH the manifest (the p178 parity law), AFTER the
   definitive 5143 observation.
6. **Django 6.1 stays skipped** (the standing instruction); the
   AgentMail credentials stay staged by design; the dev/demo env
   warnings stay ignored by design (the testing/demo posture).
