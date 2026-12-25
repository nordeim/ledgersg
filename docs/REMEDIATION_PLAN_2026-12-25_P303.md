# REMEDIATION PLAN — P303 (2026-12-25, session 612): the doctrine's true name + the census class's completion

The wave's shape: a **no-rung, doc-side wave** (v1.2.101 HOLDS; the
census HOLDS 48/158; every fix is doc/comment-level — the P302
precedent's mirror image: the fresh-eyes pass over the P302 changeset
found the CODE clean and the residue entirely on the prose/census
side). The inputs are TWO: the standing mandate's **P302 changeset
self-audit** (commit `eb7d3617` over the three channels — a fresh-eyes
subagent pass + a personal source verification of every finding + the
register re-validation) **and the owner's post-P302 mirror landing**
(owner commit `42c5931e` — `docs/session_611.md`, the z-mirror
tunnel-hang round: the Category R fix [next.config.ts
`allowedDevOrigins` + the tunnel host], the class-Q §18 sanity-check
fix, `docs/z_sandbox_mirror_latest_tests_summary.md`, the procedure
doc's Category R section — all validated at HEAD this session).

## §0 The validation pass (every row re-checked at HEAD before planning)

### The P302 changeset self-audit register (the fresh-eyes pass + personal source verification)

| ID | The finding | This session's validation at source | Disposition |
|---|---|---|---|
| **F1 the z-sandbox SKILL's P302 upstream brief carries the P301 changeset's description under the P302 label (the off-by-one-wave class)** | `docker/z-sandbox-tests-execution_SKILL.md:42-52` — the brief's label and target counts are P302's (5140/1394/86 at v1.2.101) while the descriptive parenthetical is the P301 changeset's content ("the mirror's arithmetic made honest — the P300 changeset self-audit … the runner expect-lines re-aim … the isascii doctrine alignment (+2 pins) … the second-residue redaction … the b3 prose honesty"); the P302 changeset's own content (the leading-zero clause, the prose honesty rows, the recipe census scoping) is unattributed | **Confirmed at source** (the parenthetical quoted against the P301 CHANGELOG entry's own wave descriptions — the label↔content mismatch is the same class the P302 Wave B closed on the same file's previous block) | **ACTIONABLE — Wave C** (the parenthetical re-aimed to the P302 changeset's actual content; this wave's re-pin re-aims the counts anyway) |
| **F2 DEPLOYMENT §4b's census expect-line is stale: `# 46 (45 product tables + the 1 domain view…)` while a fresh v1.2.101 load answers 48 — pre-existing, UNREGISTERED** | `docs/DEPLOYMENT.md:1020` — the expect comment's chain stops at the P242 re-baseline ("HOLDS 45 — an index adds no table") though the P244 ledger rung (`core.schema_rung_history`), the P249 coverage rung (`gst.invoicenow_coverage_document`), and the P251 logout-scoping rung (`core.session_revoke`, v1.2.86 — the census 47/154 → 48/157) each added a table since; the live dev DB answers **47 relations + 1 view (`audit.org_event_log`) = 48 objects** (re-measured this session); the sibling twin probe in the dev-sandbox SKILL (`:311`) already states the honest chain | **Confirmed at source + live** (the object-count chain re-derived personally: 39 at P139 → +P186/P189/P197/P239/P240/P241 = 45 → +P244 = 46 → +P249 = 47 → +P251 = 48; the tail tables enumerated in the live DB) | **ACTIONABLE — Wave B** (the expect comment re-derived honestly to 48 with the full rung chain; the §4 prose above it — "a fresh v1.2.33 load carries 38 domain tables + 1 view = 39" — re-aimed to the v1.2.101 shape) |
| **F3 DEPLOYMENT's census queries are UNFILTERED — the exact false-alarm class the P302 Wave C was closing, missed siblings, unregistered** | `docs/DEPLOYMENT.md:1019` (the §4b verification query) and `docs/DEPLOYMENT.md:2085` (the §12 backup/restore verification — the direct analog of the mirror procedure's restore site) — both carry the bare `information_schema.tables WHERE table_schema IN (…)` form; a pytest-touched volume answers **50** (the `core.auth_group`/`core.auth_group_permissions` residue, re-measured live this session) and the operator false-alarms "partial restore"; the registered TROUBLESHOOT_HF_SPACE siblings (`docker/TROUBLESHOOT_HF_SPACE.md:668`/`:692` — the retired HF-space surface's diagnostic + entrypoint TABLE_COUNT sites) carry the same unfiltered form | **Confirmed at source** (the naive form re-measured 50 on the touched test DB this session; the mirror's own §12 sibling was scoped at P302 — these DEPLOYMENT/HF_SPACE sites were the named remainder) | **ACTIONABLE — Wave B** (both DEPLOYMENT sites + the two HF_SPACE sites adopt the `AND table_name NOT LIKE 'auth\_%'` form with the residue comment — the P302 Wave C pattern) |
| **F4 the doctrine function's NAME is wrong across the wave's own prose: it is `_is_canonical_triplet`, not `_is_canonical_tuple`** | `scripts/_stamp_schema_rung.py:93` defines `_is_canonical_triplet` (used at `:188`); `rg _is_canonical_tuple scripts/` answers ZERO — the wrong name (born in the P301 comment) was propagated by the P302 changeset into ≥10 surfaces: `base.py:846` (the guard's own comment), the t5 module docstring (`:8`, `:15`-adjacent), the manifest note, CHANGELOG 3.124.0, the API guide (`:7626`/`:7635`/`:7655`), the P302 plan, session_610/session_611, the dev-sandbox SKILL (`:2877`), the commit message itself — the CLAUSE CONTENT is accurate everywhere (verified clause-for-clause by the audit and re-verified by the 14-shape equivalence probe) | **Confirmed at source** (the definition line quoted; every living occurrence enumerated) | **ACTIONABLE — Wave A** (the LIVING surfaces corrected: the guard's comment in `base.py`, the t5 module docstring, the API guide's three sites, the dev-sandbox SKILL's lesson row; the manifest note rides this wave's re-pin; the era-locked surfaces — session logs, CHANGELOG history entries, the P301/P302 plans, commit messages — stay immutable history, the correction documented in THIS wave's log/CHANGELOG entry) |
| **F5 the refresh summary's relabeled session-log row carries a duplicated clause — introduced by the P302 changeset itself** | `docker/z_sandbox_last_refresh_summary.md:84` — "docs/session_609.md is the owner's upload of the post-P301 audit narrative (the consolidation register's wave-3 re-validation section)" appears TWICE in the new row (once after "the prior manifest row read session_608 —" and again inside the session_608 parenthetical) — ironic given the same wave collapsed a duplicated block in the sibling SKILL file | **Confirmed at source** (the row quoted; the duplication visible verbatim) | **ACTIONABLE — Wave C** (the duplicated clause collapsed; the row's lineage chain stays) |
| F6 the file-side header read is looser than the doctrine (the regex `Version:\s+(\d+\.\d+\.\d+)` + the naive int parse would accept a leading-zero or Unicode-digit FILE header while ledger rows of the same shape are now malformed-skipped) | `apps/backend/config/settings/base.py:805-813` — the file-side read; the FILE is repo-controlled (the stamper gates the version through `_is_canonical_triplet` at stamp time — a malformed header requires a hand-edit past the gate); the check's threat model was always the DB-reachable ledger rows | Confirmed — the asymmetry real, the input surface repo-controlled | REGISTERED (the next doctrine pass's row — the F10 loose-`isdigit` class's sibling; no realistic consumer path) |
| F7 the mirror summary's own line "the next mirror cycle re-aims at 5139" is stale after P302 (5140) | `docs/z_sandbox_mirror_latest_tests_summary.md:56` — the owner's round log, written pre-P302-landing; the runner's expect-lines are at **5140** (three sites, re-verified) — the owner's next mirror run re-aims automatically through the manifest-driven runner | Confirmed (the runner's three sites read at the 5140 expectation; the maintenance law documented in the procedure doc) | REGISTERED (owner-side, era-locked round log; the informational note rides THIS wave's session log) |
| F8 the P302 claims not re-runnable inside the fresh-eyes pass (vitest/e2e/mobile-nav/warnings-ratchet/parity) | structurally sound — the P302 changeset contains no `apps/web` surface change so the web/e2e counts hold by construction; the pytest-side claims were re-verified in full (5140/5140) | Confirmed (the changeset's file list carries zero web files) | closed (this session's own baselines re-observed every lane green — §0 below) |

**The fresh-eyes pass's clean dimensions, recorded**: the guard
matches the doctrine clause-for-clause (the 14-shape equivalence
probe — including `'1.2.0101'`, `'1.02.99'`, `'0.0.0'`, `'1.2.'`,
the Unicode and sign/underscore shapes — identical verdicts on every
shape); the t5 pin genuinely RED on the pre-P302 tree (the extracted
function reproduced the `[]` false silent live) and non-tautological;
the full suite re-run **5140/5140** live; the b3 diff genuinely
comment-only (the file re-runs 9/9 green); the Wave C census sites
all five scoped with the residue comment; the Wave D re-pins
arithmetic-coherent (5139+1=5140; 5140+1394+86=6620) with the
runner's three expect-line sites at 5140; the tree-wide durable eyJ
sweep (`eyJ[A-Za-z0-9_.-]{20,}`) answers zero live literals; the 5
screenshots valid and md5-unique; no credential-shaped added lines.

### The owner's post-P302 landing (`42c5931e`) — validated at HEAD this session

| The owner's change | This session's validation | Disposition |
|---|---|---|
| **the Category R fix** — `apps/web/next.config.ts:50` `allowedDevOrigins: ["127.0.0.1", "ledgersg.jesspete.shop"]` (the tunnel-hang root cause: Next 16's dev-origin protection blocked the HMR handshake from the tunnel host → the app never hydrated) | the config read at HEAD; tsc + eslint both green over the web tree this session (the config change compiles clean); the fix is dev-only (production builds ignore `allowedDevOrigins`) | closed (owner-applied at source; the mirror's own verification carried in the round log) |
| **the class-Q §18 fix** — `docs/z_sandbox_sanity_check.py:190-214` the membership INSERT's conditional `is_default` (NOT EXISTS) + the narrowed `ON CONFLICT (user_id, org_id)` conflict target (the blanket DO NOTHING had swallowed the whole row against the partial unique `uq_user_organisation_one_default` on a bootstrap-substrate volume) | the SQL read at HEAD — the 5 placeholders map 1:1 to the 5 params; the partial-unique class no longer reachable; §18 now volume-state-agnostic (the owner's 10/10 re-verification) | closed (owner-applied at source) |
| **the round log + the procedure doc's Category R section** — session_611, the mirror test summary, the pitfall-table row R, the §13 categories-from-this-round section | read in full this session; the honest caveats row (F7) registered above; the runner/mirror-count coherence re-verified (the manifest-driven runner at 5140) | closed (owner-side; F7's informational note rides this wave's log) |

### The register re-validation (the standing rows, all HELD)

The owner-side immediate actions (the PAT + lineage revocations, the
git-history scrub decision, branch protection, the dev-mirror posture
family — ignored by design per the standing instruction, the z_sandbox
env settings unchanged); the tax-owner ruling family, FIN-01 netting,
OPS-01 pagination, BCRS, SB-I, S-L2, the step-up sid alignment, the
org-FK family, the p243 family's raw env-honour + the CON-M2
FROM-version residual, the parity gate's fixed scratch name +
hardcoded census ratchet + the D3 views-dimension latent (the named
trigger stands), A2 status-blind membership, the dropped VERBOSITY
belt, the CI-lane follow-ups, D1's ledger COMMENT row (rung-bound),
D2's mint family boundary, the t3 header coupling, the t1
equal-tuple tie rendering, the `.before` hygiene file (owner-bound to
the CON-C1 remediation), the loose `isdigit()` sites outside the
version family (no int() consumer), the pre-existing stale cells (the
N-3 doctrine class: the AGENTS/PAD Last-Updated cells, README's P293
milestone block, the poster's 41-vs-40 header cell), the
certification-copy phrasing note (immutable history), and the
wave-3 register's 14 open rows. Django 6.1 stays skipped (the standing
instruction). The z-mirror rebuild stays the owner's — the owner's
2026-12-25 round (session_611) completed at the P300 counts it
actually tested; **the next mirror cycle re-aims at 5140** (the
manifest-driven runner; NO rung to apply, v1.2.101 holds).

### The environment + the baseline gates (this session, all observed first-hand BEFORE any change)

The recycle kept the services alive for the third consecutive time:
rootless **PG 17.12** up (census re-observed **48/158 on BOTH
databases**), **Redis 7.2.5** up (+PONG), the backend **.venv** intact
(Django 6.0.11, Python 3.12.16), the web node_modules intact, both dev
servers live (the API health `healthy` + database `connected`). The
baseline gates: pytest **5140/5140** zero-skip (520s) · vitest
**1394/1394** (169 files, 300s) · e2e **86/86** (the canonical
`npm run test:e2e:full` minted-credentials runner — the definitive run
rides Wave D) · tsc 0 · eslint 0 · `npm audit` 0 (both modes) ·
`make lint` ×3 0 · `make lint-mypy` 0/0 + `lint-mypy-tests` 3428/3428
· `make warnings-ratchet` 0/0 · `make schema-parity` **PARITY ×11**
(the direct invocation with the PG env contract) · census 48/158 both
DBs.

## §1 The waves (every change validated against the codebase first)

### Wave A — the doctrine's true name (F4)

The wrong name `_is_canonical_tuple` → the real name
`_is_canonical_triplet` across the LIVING surfaces, no behavior
change anywhere: `apps/backend/config/settings/base.py:846` (the
guard's own comment), the t5 module docstring in
`apps/backend/tests/security/test_e111_rung_drift_p301.py` (2 sites),
`API_CLI_Usage_Guide.md` (`:7626`/`:7635`/`:7655` — the P301/P302
addendum prose),
`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md:2877` (the
partial-alignment lesson row). The manifest note rides this wave's
re-pin (the P303 note carries the true name). The era-locked surfaces
(session_608/610/611, CHANGELOG history entries, the P301/P302 plans,
commit messages) stay immutable history — the correction is
documented in THIS wave's session log and CHANGELOG entry (the
F5-class certification-copy doctrine). No test bytes change: the
suite count HOLDS 5140 (comment-only edits; the touched files
re-run green).

### Wave B — the census class's completion (F2 + F3 + the registered HF_SPACE sites)

- **`docs/DEPLOYMENT.md:1020`** — the §4b expect comment re-derived
  honestly: `# 48 (47 product tables + the 1 domain view — the
  object-count chain: 39 at the P139 WebAuthn rung → +reminder_delivery
  [P186] → +retained_asset [P189] → +email_outbox [P197] →
  +settlement_allocation [P239, the first new table since P197] →
  +uen_claim [P240] → +filing_break_glass [P241] → the P242
  re-baseline index rider HOLDS → +schema_rung_history [the P244
  ledger rung] → +invoicenow_coverage_document [the P249 coverage
  rung] → +session_revoke [the P251 logout-scoping rung, v1.2.86])`.
- **`docs/DEPLOYMENT.md:1019`** — the query adopts the auth_-excluding
  form (`AND table_name NOT LIKE 'auth\_%'`) + the residue comment
  (the P299 parity-gate scoping precedent — a pytest-touched volume
  carries `core.auth_group`/`core.auth_group_permissions` and reads
  50 unfiltered).
- **`docs/DEPLOYMENT.md` §4 prose (the "Verify (a fresh v1.2.33
  load…" block)** — re-aimed to the v1.2.101 shape (47 tables + the 1
  domain view `audit.org_event_log` = 48) with the framework-table
  truth corrected: django_*/token_blacklist_* land in `public` (not
  counted — the old prose's true half) while the auth_* family lands
  in **`core`** once `manage.py migrate` runs (the P62/P299 posture —
  the reason the filtered form below is the durable one).
- **`docs/DEPLOYMENT.md:2085`** — the §12 restore verification query
  adopts the same auth_-excluding form + residue comment.
- **`docker/TROUBLESHOOT_HF_SPACE.md:668`/`:692`** — the registered
  sibling sites (the diagnostic + the entrypoint TABLE_COUNT) adopt
  the same filtered form (the retired HF-space surface, the same
  class, the P302-registered remainder now adopted).

### Wave C — the prose honesty residue (F1 + F5)

- **F1** — `docker/z-sandbox-tests-execution_SKILL.md:42-52`: the
  P302 upstream brief's parenthetical re-aimed to the P302 changeset's
  ACTUAL content (the leading-zero clause joining the guard + the
  prose honesty rows + the recipe census scoping + the corpus re-pin),
  ending the label↔content off-by-one-wave lag.
- **F5** — `docker/z_sandbox_last_refresh_summary.md:84`: the
  duplicated "session_609 is the owner's upload…" clause collapsed to
  one; the lineage chain unchanged.

### Wave D — the standing deliverables (the owner's standing instruction set)

- The mobile-nav 11-point probe (the **70th consecutive**
  no-Tailwind-v4-bug proof, live at 375×812 through the real UI login
  on a freshly minted pair — the register + verify-email ceremony);
- the five-shot screenshot set under `docs/screenshots/`
  (PIL-verified, md5-unique; the login shot after cookies clear +
  reload);
- the `.env.example` sweep (zero drift re-observed — the root index +
  both app templates; the 44 settings reads);
- the vitest + playwright suites re-verified green via the established
  lanes (no config churn — the P295+ settled shape);
- the corpus re-pin AFTER the definitive runs — a HOLD wave: pytest
  **5140** (no new pins — the wave is doc-side), vitest **1394**, e2e
  **86**, badge **6620** HOLDS; the manifest note re-aimed to the P303
  narrative + `session_612`; the session-log row in the refresh
  summary re-aimed;
- the docs surfaces re-validated for alignment (DEPLOYMENT's quick
  path — the Wave B edits ARE the alignment; the API guide's P303
  Addendum; the poster's surfaces re-verified — no count change, the
  cells hold; the dev-sandbox skill's session record; the docker
  family's count rows; the backend Docker four-piece's surfaces);
- `worklog.md` + `docs/session_612.md` + the CHANGELOG 3.125.0 entry.

## §2 The gate matrix (the definitive runs)

pytest (bare, `--reuse-db --no-migrations`) — **5140/5140 zero-skip,
unchanged** (the wave adds no test bytes; the touched files re-run
green); vitest **1394** (no web surface change); e2e **86/86** (the
canonical full runner); `tsc --noEmit` 0; `eslint` 0; `npm audit` 0
(both modes); `make lint` ×3 0; `make lint-mypy` (0/0) + `make
lint-mypy-tests` (3428/3428) + `make warnings-ratchet` (0/0); census
**48/158 both DBs**; `make schema-parity` PARITY ×11 (the direct
invocation with the PG env contract); the durable credential sweep
`eyJ[A-Za-z0-9_.-]{20,}` tree-wide → zero live literals; screenshots
PIL-verified; the badge recomputed from the observed trio — **6620
HOLDS**.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The name correction is scoped to the LIVING surfaces only** —
   the era-locked history (session logs, CHANGELOG history, the old
   plans, commit messages) stays immutable per the F5-class
   certification-copy doctrine; the correction is documented in this
   wave's log/CHANGELOG entry instead.
2. **The DEPLOYMENT §4 prose is re-aimed, not merely the expect cell**
   — the "fresh v1.2.33 load = 39" prose and the half-stale
   framework-table claim are the SAME class as the stale expect line
   (the doc's own §4b belt-and-braces purpose demands the prose and
   the query agree); the historical rung narrative is preserved
   verbatim inside the re-aimed block.
3. **The HF_SPACE sites are adopted THIS wave** (the P302-registered
   remainder) — the census class closes completely in one pass
   instead of carrying a one-site remainder; the retired surface's
   sites are cheap to align and the risk is zero (doc-only).
4. **F6 (the file-side regex asymmetry) is REGISTERED, not fixed** —
   the file header is repo-controlled and stamper-gated; defending a
   hand-edit path is the speculative-surface class (the F10
   loose-`isdigit` sibling disposition).
5. **The corpus re-pin AFTER the definitive run** (the standing
   doctrine) — a HOLD wave (no new tests; the manifest note +
   session_log cells move; the counts and badge stay).
6. **The z-mirror stays the owner's** — the owner's session_611 round
   closed the mirror at the P300 counts; the next cycle re-aims at
   5140 through the manifest-driven runner (NO rung to apply).
