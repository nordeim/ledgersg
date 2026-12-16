# REMEDIATION PLAN — P228 — 2026-12-16 (session 461)

## The P227-residuals wave — the legacy Box-13 OOS false-disclosure close (schema rung v1.2.71: the STORED OOS column) + the ladder-census hardening + the twin's RC dead terms + the consumer-surface trues (rounding, remedy phrase, the cache/today seam) + the corpus re-aim

The head: `2a5811fb` (the owner's session-460 log commit on top of the
P227 push `1fadac42`; the codebase unchanged since). The environment
was the FULL-SURVIVAL recycle shape (PG 17 with the v1.2.70 rung
applied and verified live — the txid seal body, the posting_txid
guard, the twin's OOS ordering, 141 policies, 0 PUBLIC-EXECUTE
definers on BOTH DBs; Redis, the venv, node_modules + chromium-1208,
the :8000/:8001/:3000 trio — the §1 survey + §8 readiness probe
alone, zero rebuild). The baseline re-verified BEFORE any change:
**pytest 3947/3947 · vitest 1314/1314 · tsc 0 · eslint 0 · ruff ×2 0
· rls_smoke 17/17 · mobile-nav 7/7 LIVE via the repo's own
e2e:full runner — the SIXTEENTH consecutive proof, NO TailwindCSS v4
bug** (the mobile navigation menu works as expected; the standing
verdict holds).

## This session's own audit (the mandated fresh-eyes pass over the recent changes)

Three read-only legs against the unfixed tree (the schema-rung
review, the Python-rows review, the register/Docker/corpus + the
three-report closure validation — every P227-closed row re-verified
present, the register items all confirmed still OPEN at source). The
dev/demo posture family stays IGNORED per the owner's standing
instruction (the z_sandbox tunnel mirrors are intentional;
untouched).

| # | Finding | Severity | Validation this session | Fix (row) |
|---|---|---|---|---|
| W1 | **The P227 derived OOS disclosure is FALSE on legacy pre-P183 rows** — the derivation `OOS = GL − basis − variance` assumes the P183 identity holds in stored data, but the v1.2.49 rung added `box13_document_basis`/`box13_gl_variance` as `NOT NULL DEFAULT 0` with NO backfill: a pre-P183 FILED row (box13 = the old document-sum, basis = 0, variance = 0) derives `OOS = box13` and renders "Box 13 includes {entire revenue} of out-of-scope supplies" — a false compliance disclosure on the filing-history surface. A legacy row and a legitimately-computed pure-OS row are stored-shape-IDENTICAL (basis 0 / variance 0), so no read-time heuristic can separate them — only the compute can know, and only if it persists what it already knows (the payload already carries `box13_out_of_scope`; `calculation_service.py:431` accumulates it) | Medium | CONFIRMED at source (`database_schema.sql:835-836` the DEFAULT-0 columns, no backfill statement anywhere in the v1.2.49 block; `serializers.py:674-686/:849-855` the derivation; the compute-vs-legacy shape-identity walked line by line). Display-only (no gate consumes the key); live sandbox rows are all post-P183 — the exposure is the DEPLOYMENT §13 in-place-upgrade path | Schema rung v1.2.71 (S1) + the model/compute/serializer rows (P1) + gates (G1) |
| W2 | **The P227 ladder-order gate's census row does not implement its documented guarantee** — the docstring promises "a NEW multi-definition that is not in this census fails the row", but the implementation builds the `multi` dict and then asserts only `seal_line_insert not in multi` + single-definition for the two touched functions; NOTHING fails for an unknown multi-definition. A live instance passes silently today: `gst.enforce_gst_period_overlap` is defined TWICE (the P193 block `:8122` + the P201 block `:8398` — code-identical modulo comments, the LAST definition IS the newer body, so no fresh-load bug) — a benign-but-unguarded doctrine violation; the next rung pair that reintroduces the S1 clobber shape on any OTHER function passes this gate silently | Medium | CONFIRMED at source (the census row read line by line; the independent duplicate scan run: `enforce_gst_period_overlap` ×2 is the ONLY surviving function multi-definition; the two bodies diffed — EMPTY modulo comments) | Gate hardening (G2) — the enumerated-family census that fails on any UNLISTED multi-definition (functions + trigger names) + the overlap-family last-is-newest pin |
| W3 | **The twin's RC dead terms — the V3 sweep class the P227 audit missed** — `(v_box1 - v_rc_value)` appears 5× in `compute_f5_return`'s partial-exemption apportionment block (`database_schema.sql:2419-2428`) while `v_rc_value` is still its `:= 0` initializer (its only assignment is the SELECT INTO at `:2581`); the terms are dead code. The result is CORRECT today only by symmetric staleness (v_box1 is also pre-RC there — RC joins Box 1 later at `:2595` — so the expression equals the RC-excluded basis the Python truth computes), but a future edit that moves only ONE of the two RC statements silently double-excludes or double-includes RC | Low | CONFIRMED at source (the five sites, the declaration, the single assignment, the later `v_box1 := v_box1 + v_rc_value` — the ordering walked; the numerical equivalence derived against `return_service.py:1230-1237` the Python N1-excluded basis) | Schema rung v1.2.71 (S2) — the dead `- v_rc_value` terms REMOVED (numerically identity-preserving: the terms are always 0 there; the intent — the RC-excluded basis — becomes explicit) + gate (G3) |
| W4 | **The OOS warning line rounds HALF_EVEN while the apportionment field rounds HALF_UP** — the review-note warning uses `f"{oos:.2f}"` (the decimal-context default = HALF_EVEN; `Decimal("10.1250")` → "10.12") while the apportionment block quantizes `ROUND_HALF_UP` (→ "10.13") — the two consumer surfaces can disagree on the last cent, drifting from the repo's own p187 money doctrine this very corpus pins | Low | CONFIRMED at source (`serializers.py:681` vs `:854`; the two roundings verified empirically on the `x.xx50` shape) | Python fix (P2) + gate (G4) — the warning quantizes HALF_UP; the p187 population re-pins in-step (its own instruction) |
| W5 | **The tax-code statutory-refusal remedy phrase re-risks the exact dead-end class V9 targeted** — "corrected by creating a NEW code entry under your own code string" (`tax_code_service.py:347-351`): an operator holding wrong-rate code "SRAB" who reads "your own code string" as "SRAB" hits the duplicate-code refusal (`create_tax_code` refuses a second row for the same (org, code) pair and every reserved system string) | Low | CONFIRMED at source (the message + both refusal guards read) | Python fix (P3) + gate (G5) — the phrase names "a NEW (non-reserved) code string" |
| W6 | **The dashboard cache is blind to the injected `today` anchor** — `_get_cache_key` returns `dashboard:{org_id}` regardless of the caller's `today` (`dashboard_service.py:39-41`): a cache HIT returns the wrong-anchor payload, and a compute under an injected anchor POISONS the 5-minute cache for the default-anchor caller. Production callers never pass `today`, so this is a latent seam-integrity hole — but the P227 testability seam silently does not work through the cached path (the p227 gate dodges it with `cache.clear()`) | Low | CONFIRMED at source (the key builder + the get/set sites read; the production callers verified — both omit `today`) | Python fix (P4) + gate (G6) — the anchor joins the cache key when provided |
| W7 | **Corpus drift on four public/doc surfaces** — the poster's stat-note still reads "**3,777** backend (pytest)" (the P215-era figure; the manifest says 3,947 and the tile above it says 5,347 — a self-contradicting public surface), the poster's foot-prov still cites "**P182**" (seven waves stale), the poster's top comment still reads "backend 3868 · badge 5253", and the README's frontend row still splits the e2e family "15 always-green no-backend + **66** backend-gated" (its own headline says 86; the manifest says 15/71) | Medium (a wrong public figure) | CONFIRMED at source (all four surfaces read; the manifest cross-checked) | Docs fix (D2) + gate widening (G7) — the corpus re-aim + the p213/p225-family pins widened to hold these surfaces |
| W8 | **Six Informational rows of the three 2026-12-16 reports fit NO disposition bucket** (P226/P227 closed, registered, or ignored every other row — this session's closure re-validation mapped all 55; these six were silently undistributed): R1 LSG9-I01 + R3 LSG9-I02 (verification-limit meta rows — substantively satisfied by the P226/P227 matrices, never formally dispositioned), R1 LSG9-I02 + R2 LSG10-I01 (the health build-provenance exposure — the P193 `HEALTH_DETAIL_TOKEN` knob already provides the named remedy; the observed open posture was the dev mirror), R3 LSG9-I01 (the myTax FILED-boundary disclosure — the report itself marks it verified/disclosed), R2 LSG10-I04 (the four RLS-absent reference tables' schema-wide §15 grants — a design-posture watch-item, nothing pins the grant shape) | Info | CONFIRMED by the full 55-row re-mapping this session | Dispositions recorded (D3): five no-action rows (meta/by-knob/already-satisfied) + **LSG10-I04 REGISTERED** (the column-grant tightening family — its own future row) |
| W9 | **Test debt, three rows** — (a) the p226 alert gate's key assertion is conditionally vacuous (`if gst_alert is not None:` — outside the 14-day window the row asserts nothing; `test_dashboard_period_truth_p226.py:189`); (b) the p227 core seam has NO behavioral rows (source-text pins only, unlike the p226 module seam's driven both-arms rows — a refactor that keeps the strings but breaks the behavior passes); (c) the p154 Docker gate's assert-message still reads "must read 2.13.0" while the assertion demands v2.14.0 | Low | CONFIRMED at source (all three sites read) | Gate rows (G8) — the date-deterministic alert assertion + the driven both-arms core-seam rows + the message re-aim |
| W10 | The p187 docstring says "the production quantize population is 79" while its own assert pins 80 (the P227 re-pin updated the assert, not the docstring) | Info | CONFIRMED at source | Fixed in-step with the W4 re-pin (D1) |

## The standing register after this wave (unchanged + one addition)

The four statutory redesigns (F7 supersession, **the F8 final-return
creation route**, payment reconciliation, UEN claim-verification) +
the filing-governance defaults + the GitHub branch-protection owner
action + V10 (the access-token TTL / `sid` revocation row, the
PR-23 four-eyes/privileged-MFA family) stay REGISTERED; **R2
LSG10-I04 joins the register** (the column-grant tightening family
for the four RLS-absent reference tables — `core.app_user`,
`core.currency`, `coa.account_type`, `coa.account_sub_type` — each
its own §15 grant-shape decision); the overdue-filing alert variant
(W-audit note: the alert family goes silent on/after the due date)
and the full `today` threading of the remaining dashboard surfaces
(the threshold status + the invoice-overdue count read their own
clock) are REGISTERED as UX/scope notes. The dev/demo posture family
stays IGNORED per the owner's standing instruction.

## The fix (TDD-first — Leg A gates RED on the unfixed tree, then Leg B)

### Schema rung v1.2.71 (the §13 ladder discipline: the edits land at the schema file, the changed function body re-applied to BOTH live DBs, the census HOLDS — a column addition and a function-body edit are not policies)

- **(S1) The STORED OOS column (W1):** `gst."return"` gains
  `box13_out_of_scope NUMERIC(19,4) NOT NULL DEFAULT 0` (the base
  table column + the idempotent rung ALTER for in-place hosts) — the
  compute's own OOS figure finally persists (the
  `legacy_fallback_rows`/P120 disclosure-column precedent). Legacy
  rows keep DEFAULT 0 → the disclosure reads the STORED truth and
  stays silent on rows whose OOS the system never computed (the
  false "entire revenue is out of scope" claim dies); computed rows
  disclose the true figure. The SQL twin's INSERT column list gains
  `box13_out_of_scope` (the variable is already computed there). NO
  new CHECK (the identity `variance = GL − basis − OOS` cannot be
  status-gated: the REVIEWED-gated box override legitimately breaks
  it — the operator's statutory escape hatch).
- **(S2) The RC dead terms (W3):** the five `(v_box1 - v_rc_value)`
  occurrences in the base `compute_f5_return` apportionment block
  lose the dead `- v_rc_value` (the variable is always 0 at that
  point — its only assignment is the later SELECT INTO; the
  expression's value is unchanged; the RC-excluded intent becomes
  explicit instead of accidental). A lesson comment pins the
  ordering invariant (RC joins Box 1 AFTER the apportionment reads
  its pre-RC value).
- **(S3) The version discipline:** the schema header + END banner
  bump v1.2.70 → v1.2.71; a v1.2.71 changelog block documents the
  wave; DEPLOYMENT §13 gains the ladder row (re-apply the changed
  `compute_f5_return` body on BOTH databases — the
  extract-and-apply twin precedent); the version-pin sweep re-aims
  the p-family pins. Census: HOLDS 42/141 (a column + a body edit
  are not policies).

### Python fixes

- **(P1) The OOS storage truth (W1):** the model gains
  `box13_out_of_scope` (DecimalField 19,4, default 0 — the
  `box13_document_basis` field's own shape); the compute persists it
  (`gst_return.box13_out_of_scope = Decimal(boxes["box13_out_of_scope"])`
  beside the P183 pair at `return_service.py:1176-1177`); the
  serializer's warning line AND the apportionment field read the
  STORED value (the derivation drops — no read-time arithmetic on
  rows whose provenance the reader cannot know); the
  `GSTReturnListSerializer` gains nothing (list rows stay lean).
- **(P2) The HALF_UP warning (W4):** the warning's `{oos:.2f}` f-string
  becomes a `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`
  display — the p187 population re-pins in-step (its own
  instruction; +1 site).
- **(P3) The remedy phrase (W5):** "under your own code string" →
  "under a NEW (non-reserved) code string" — the phrase names the
  path that actually works.
- **(P4) The cache/today seam (W6):** `_get_cache_key` gains the
  anchor — `dashboard:{org_id}` when `today` is None (the production
  key, byte-identical — every existing cached row stays valid), and
  `dashboard:{org_id}:{today.isoformat()}` when provided (the
  injected-anchor rows live in their own keyspace; the production
  cache is never poisoned by a test seam again).

### Docs/corpus fixes

- **(D1) The p187 docstring + re-pin (W10/W4):** the docstring's 79 →
  the honest new count; the assert re-pins with the +1 site.
- **(D2) The corpus re-aim (W7):** the poster stat-note 3,777 →
  3,947, the foot-prov P182 → P228, the top comment's figures; the
  README frontend row's gated split 66 → 71; the p213/p225-family
  gates widened to PIN these surfaces (the drift class dies);
  the badge/census figures ride the P228 bump script.
- **(D3) The six-row disposition record (W8):** this plan's W8 row
  IS the disposition (the five no-action rows + the LSG10-I04
  register addition); the CHANGELOG entry names them.

## The gate modules (Leg A — RED first, then GREEN)

1. `tests/gst/test_oos_stored_disclosure_p228.py` — (a) a computed
   pure-OS return persists `box13_out_of_scope` and the detail
   payload + review note carry it; (b) the LEGACY shape (a row with
   basis 0 / variance 0 / OOS-default 0 — the pre-P183 upgrade
   posture) discloses NO out-of-scope claim (the false-positive
   class dies); (c) the mixed shape (GL 110 / basis 100 / OOS 10)
   persists and discloses 10.00; (d) the twin writes the column (the
   p148-family SQL-twin parity row).
2. `tests/security/test_schema_ladder_census_p228.py` — (a) the
   ENUMERATED census: every function multi-definition must be in the
   allow-list `{gst.enforce_gst_period_overlap}` — an unlisted
   multi-definition FAILS (the docstring's promise, finally
   implemented); (b) the overlap family pin: its LAST file-order
   definition carries the newer (P201) body and the two bodies are
   code-identical modulo comments; (c) the trigger-name census: same
   allow-list discipline for trigger names defined 2+ times (the
   known two-table pairs pinned); (d) the seal stays
   single-definition (the p227 row, held).
3. `tests/invariants/test_twin_rc_exclusion_p228.py` — (a) the
   twin's apportionment block carries NO `v_box1 - v_rc_value` dead
   term (the source pin — the terms are gone); (b) an RC-business
   twin run nets the RC value OUT of the apportionment basis exactly
   as the Python truth does (the numerical parity row — an
   RC-carrying org's apportionment rate matches the Python compute);
   (c) the twin's INSERT writes `box13_out_of_scope`.
4. `tests/gst/test_oos_warning_rounding_p228.py` — the warning line
   on a stored `x.xx50` OOS figure reads the HALF_UP figure (10.13,
   not 10.12 — the p187 doctrine at the last consumer surface).
5. `tests/gst/test_tax_code_remedy_phrase_p228.py` — the
   statutory-refusal message names "a NEW (non-reserved) code
   string"; no "your own code string" ambiguity remains.
6. `tests/reporting/test_dashboard_cache_anchor_p228.py` — (a) a
   compute under an injected `today` caches under the
   anchor-suffixed key; (b) a subsequent default-anchor call MISSES
   (never served the poisoned row) and computes fresh; (c) the
   production key shape `dashboard:{org_id}` is byte-identical when
   `today` is None (the existing-cache compatibility row).
7. `tests/docs/test_corpus_pins_p228.py` — the poster stat-note
   reads 3,947; the foot-prov cites P228; the README frontend row
   splits 15/71; the manifest figures agree with the README table.
8. `tests/core/test_router_seam_behavior_p228.py` — the core seam's
   both arms DRIVEN (the p226 module-seam pattern): a poisoned
   `apps.core.urls` import re-raises outside the tolerant profile
   and logs+continues inside it (behavioral rows, not source-text
   pins); the p226 alert-gate vacuous guard tightened (the
   date-deterministic assertion — compute the expected in/out window
   from `last_ended_prescribed_period` and assert accordingly).

## The verification matrix (the wave's Definition of Done)

pytest (new total = 3947 + the P228 rows) · vitest 1314/1314 · tsc 0
· eslint 0 · ruff ×2 0 · rls_smoke 17/17 (re-proven after the twin
body change) · mobile-nav 7/7 live re-proof on the remediated tree
(the standing order) · the census HOLDS 42/141 on both live DBs ·
the changed `compute_f5_return` body re-applied to BOTH live DBs
(the extract-and-apply twin precedent) · **the fresh scratch load:
exit 0, census 42/141, 0 PUBLIC-EXECUTE definers, the seal body IS
the txid version, the guard present, AND the twin's INSERT carries
`box13_out_of_scope`** (the standing probe + the new column) · the
corpus family green (the badge/manifest re-aim via the p228 bump
script, badge 5347 → 5347+rows) · the screenshots set refreshed
under `docs/screenshots/` (the session-461 set) · the
`.env.example` zero-drift check · the docs batch (CHANGELOG, this
plan's execution record, session_461, worklog, the API guide note
[the stored-OOS semantics], the poster, DEPLOYMENT §13's ladder
row, the README/AGENTS/PAD/CLAUDE headers, the docker/ mirror
addendum) · commit + the SSH-wrapper push, main only.

## The decision register (the open questions, decided)

- **The stored column vs a marker/trust flag (W1):** a BOOLEAN
  "basis-sourced" marker would keep the derivation but gate it on a
  compute-written trust bit — the same column cost, but the reader
  would still DERIVE from an identity it cannot verify. The stored
  NUMERIC is the direct truth: the compute already accumulates the
  figure (the payload key exists), the serializer's read becomes a
  plain field read, the L4 override-absorption edge (a filed box13
  override shifting the derived figure) dissolves (the stored OOS
  is override-independent), and the display-only posture keeps the
  DEFAULT-0 legacy silence. One column, four problems closed.
- **Why not a CHECK on the identity:** `variance = GL − basis − OOS`
  cannot be status-gated — the REVIEWED-gated box override (the
  operator's statutory escape hatch) legitimately restates GL
  without restating basis/OOS, and a CHECK would refuse the FILED
  shape the API contract allows. The identity stays a compute-time
  invariant (the Python compute writes all three together — the
  P227 p108/p109 fixture-honesty posture), pinned by the twin-parity
  gate row, not a DB constraint.
- **The dead-term removal vs a comment pin (W3):** hoisting the RC
  SELECT INTO above the apportionment would be WRONG (double
  exclusion — v_box1 is pre-RC there); a comment-only pin leaves the
  misleading dead terms in the body. Removing the terms is
  numerically identity-preserving (they are always 0 at that point),
  makes the RC-excluded intent explicit, and kills the class. The
  body edit rides the same rung as S1 at zero extra discipline cost.
- **The overlap-family collapse vs the census pin (W2):** the P227
  precedent (the v1.2.68 block edit) removed a function definition
  because the LAST body was the WRONG one — a live bug. Here the
  last body IS the newer one and the two are code-identical: no bug,
  so the historical block stays untouched (the smaller edit) and the
  HARDENED census pins the family (last-is-newest + code-identical)
  — the next divergence fails a row instead of shipping silently.
- **The cache-key shape (W6):** a separate keyspace for injected
  anchors (rather than bypassing the cache) keeps the seam's caching
  behavior under test (the anchor row is served from ITS cache on a
  second call) while the production key stays byte-identical — no
  cache invalidation on deploy, no production behavior change.

---

## The execution record (session 461 — the plan validated, then executed)

**Leg A (the gates, RED first):** the eight gate modules written and
proven on the unfixed tree — 20 rows RED for the right reasons (the
stored-field rows failed on the missing model field; the legacy
false-claim row reproduced the '10000.00' derived OOS exactly; the
twin dead-term and INSERT-column source pins failed on the unfixed
schema; the rounding row caught the HALF_EVEN '10.12'; the phrase
rows caught the ambiguous wording; the cache rows caught the
poisoned production key; the four corpus pins caught the stale
figures) and 13 controls GREEN (the census guards, the ordering
invariant, the behavioral seam rows, the production-key
compatibility — the regression guards pinned).

**Leg B (the rung, v1.2.71):** the base-table column + the rung
ALTER + the changelog block + the version discipline landed; the
twin's INSERT column list gained box13_out_of_scope and the five
dead RC terms were removed with the ordering-invariant lesson
comment; BOTH live databases re-applied
(`scripts/apply_p228_rung.py` — the column + the body, the probes
green on both). The Python rows: the model field, the compute
persistence line, the serializer's two stored-value reads, the
HALF_UP warning quantize, the honest remedy phrase, and the
anchor-suffixed cache key.

**The mid-wave catches (the gates doing their job):** (1) the lesson
comment's apostrophe flipped the schema file's SQL literal-run
parity and broke the p158 RS-AT VARCHAR(150) row a thousand lines
away — the convention-14 lesson (no apostrophes in SQL comments)
and the comment reworded; (2) the rung's extract-and-apply regex
over-matched on the first attempt (the `$$;`-slice precedent
adopted); (3) the twin behavioral rows needed the
`test_fiscal_period` fixture (the journal posting requires an open
period); (4) the remedy-phrase regex needed the implicit
string-concatenation join.

**The fallout re-aimed in-step:** the version-pin sweep (37 test
files + the p107/p103 changelog-newest pins + the p110 newest-row
assert + the p183 header pin + the check_docker_health.py operator
instructions); the p187 quantize census re-pinned 80 → 81 with the
docstring fixed; the p227 disclosure gate's fixtures re-aimed to the
stored field (the module docstring carries the P228 note); the p207
guide-note window widened 12000 → 14000 (the measured convention —
the P215 note at 11796, the P214 note at 12639); the corpus bump
`scripts/bump_status_corpus_p228.py` (badge 5347 → 5380, backend
3947 → 3980, every pinned surface INCLUDING the four W7 surfaces);
the DEPLOYMENT §13 v1.2.71 ladder row; the poster (P228, v1.2.71,
tile 5,380, the stat-note/foot-prov/top-comment re-aimed); the
Hostinger skill figures (the p110 arithmetic comment re-aimed);
the docker/ mirror addendum; the CHANGELOG 3.99.61 + the API guide
3.99.33; the sandbox SKILL convention 14.

**The verification matrix, executed:** pytest **3980/3980** (3947 +
33, the honest arithmetic confirmed by the clean full run) · vitest
1314/1314 (the web tree untouched this wave) · tsc 0 · eslint 0 ·
ruff ×2 0 · rls_smoke 17/17 (the :8001 daemon restarted on the
current code, re-proven after the twin body change) · e2e **86/86**
via the repo's own e2e:full runner (the mobile-nav family the
SEVENTEENTH consecutive live proof, NO TailwindCSS v4 bug, on the
remediated tree) · the census HOLDS 42/141 on both live DBs · **the
fresh scratch load: exit 0, tables 42 / policies 141 / 0
PUBLIC-EXECUTE definers / the seal body IS the txid version / the
guard present / the OOS column present / the twin writes it / the
dead RC terms gone** (`scripts/p228_scratch_load_check.sh`) · the
`.env.example` zero-drift check: exact key parity on both
template/live pairs (the root file is the documentation index) ·
the session-461 screenshot set 2744-2753 (all 10 pixel-verified
non-blank and pairwise distinct — the flat reports frame was a
trial-balance duplicate, caught by the pixel check and dropped; the
reports slot rides the Balance Sheet tab).

**The standing register after this wave:** the four statutory
redesigns (F7 supersession, the F8 final-return creation route,
payment reconciliation, UEN claim-verification) + the
filing-governance defaults + the GitHub branch-protection owner
action + V10 (the access-token TTL / `sid` revocation row) +
**LSG10-I04 (the column-grant tightening family — the four
RLS-absent reference tables)** stay REGISTERED; the overdue-filing
alert variant and the full `today` threading of the remaining
dashboard surfaces are REGISTERED as UX/scope notes; the dev/demo
posture family stays IGNORED per the owner's standing instruction.
