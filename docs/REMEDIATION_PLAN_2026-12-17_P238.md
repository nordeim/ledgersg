# REMEDIATION PLAN — P238 — 2026-12-17 (session 490)

## The register's next row executed: M04-deeper — the F8 auto-include compute + the cross-cancellation straddle family (the owner's instruction: "proceed with the next items in your last remediation plan as your next wave")

The head: `ad70c746` (the owner-side commit of the session_489.md
narrative; my own P237 register-execution wave sits at `fe1f69b3`).
The review set (the core docs + session_487 through 489 + the
P236/P237 plans + CHANGELOG + worklog) re-validated against the
codebase — every documented status row confirmed (badge 5573, AGENTS
3.99.70, CLAUDE 2.157.0, PAD 3.99.70, census 42/141, schema v1.2.77,
orchestrator v2.16.0, the manifest pins backend 4171 / web_unit 1316 /
badge_total 5573). The environment inherited alive (PG 17 rootless
accepting on 5432, Redis on :6379, the `:8000` backend `/health/` 200,
the `:3000` web pair, the `:8001` ledgersg_app RLS server `/health/`
200). **The last wave validated BEFORE any change**: the five P237
legs re-confirmed at source (the W11 two-placement `f7_request_expired`
gate at 1867/1897, the M04 `retained_asset_boxes_incomplete` gate at
1754, the M05 `settlement_amount_mismatch`/`nothing_payable` pair at
3812/3825, the M06 neutral copy with the old oracle copy only in
historical comments, the M07 `REQUIRE_FILING_MFA` base-False/
production-True pair + the gate at 1781/1791 +
`filing_actor_is_factorless_privileged` at mfa_service:900) and the
matrix re-run on the pulled tree: **pytest 4171/4171 (527s) · vitest
1316/1316 · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 ·
rls_smoke 17/17 · the env sweep SWEEP OK · the live-DB probe ALL
GREEN on both DBs (census HOLDS 42/141)** — the e2e:full rides the
final matrix below (the P237 session's own 86/86 stands for the
interim; this wave's final run re-proves both waves on one tree).

## The scope decision (the register's own doctrine)

The P237 register's remainder names four deeper rows: M04-deeper (the
auto-include compute + the straddle family), M05-deeper (the
allocation ledger), M06-deeper (the claim-then-verify lifecycle),
M07-deeper (the sole-filer break-glass record). Each is registered
"its own rung+ADR wave" — and the last three are **schema-rung
waves** (new tables, new census counts, the v1.2.78 migration ladder).
One wave cannot honestly land three schema rungs; the register's next
row — M04-deeper — is the non-schema redesign, and this wave executes
it COMPLETELY: the compute-seam ADR (below), the auto-include, the
straddle family, the read-surface honesty, the full matrix. The three
schema-rung rows stay REGISTERED (each its own future wave; M05-deeper
the allocation ledger is the recommended next). The dev/demo-posture
family stays IGNORED per the owner's standing instruction.

## ADR-P238 — the F8 compute seam (the decision record)

**Context.** The P189 schedule contract (the RetainedAsset model's
own docstring) froze the P111 disclosure doctrine: "the platform
never computes the output tax on the schedule … the supply is a
document the operator issues via the existing Box 1/6 override
surface." LSG13-M01/LSG15-M05 (both "Verified live and at source")
proved the doctrine's cost: a qualifying claimed-or-acquired OMV
above S$10,000 files with Boxes 1/6 both zero — a locally FILED
statutory record omitting the deemed supply and its output tax. P237
(Leg B) landed the reports' own floor at file time
(`retained_asset_boxes_incomplete`, the MISSING/UNDERSTATED refusal);
the auto-include stayed REGISTERED.

**Decision.** At the `generate_f5` compute seam, for an F8 row whose
qualifying claimed-or-acquired conjunct sum (the schedule rows where
`input_tax_claimed OR acquired_as_going_concern`, the P195/H-06
class) EXCEEDS S$10,000 with neither the going-concern exception nor
the explicit-none declaration standing, the compute derives the deemed
supply into the statutory boxes itself:

- Box 1 += the qualifying OMV (the IRAS box rule: "the asset value
  must be reported in Box 1");
- Box 6 += the output tax quantized to cents ROUND_HALF_UP (the
  filing-presentation precision — the reports' own S$900.00 on the
  S$10,000.01 case);
- Box 4 re-derived (box1 + box2 + box3 — the `chk_box4_total`
  identity), Box 8 re-derived (box6 − box7 — the `chk_box8_net`
  identity), the 18/20 pair re-derived via the shared
  `_derive_igds_boxes` helper (the IGDS-gated shapes).

**Placement.** AFTER the partial-exemption apportionment block, at
the status mutation's eve: the apportionment, the De Minimis test,
and the residual pool stay on the TRADING-period basis (the deemed
supply at cancellation rides Boxes 1/6 directly per the IRAS box
rule; it does not inflate the reg-28/para-7.2 bases). The
double-count question is closed by construction: every recompute
re-reads the base boxes fresh from `get_f5_box_amounts` (the
documents' own figures — the retained-asset schedule is never a
document source) and re-adds the deemed supply exactly once.

**What does NOT change.** The P237 file-time gate stays (the backstop
for the REVIEWED-override path — a tendered override below the
computed deemed supply still refuses); the operator's box-override
surface stays (over-statement files, the audit's own words); the
going-concern exception and explicit-none paths stay; the FILED/
AMENDED immutability stays (the existing status gates refuse every
recompute); `_rederive_f8_segment_if_stale` never touches boxes (the
segment window only — the operator recomputes after the boundary
moves); the SQL twin `gst.compute_f5_return` stays untouched (it
creates its own F5 rows and never serves the F8 journey — the F8's
boxes come from the service seam alone). The RetainedAsset model
docstring's P111 freeze is re-aimed to the ADR-P238 doctrine (the
qualifying class computes; the schedule's non-qualifying rows and the
operator's own figures never do).

## The findings (re-validated at source this session)

| # | Finding | Severity | Validation this session | Fix (row) |
|---|---|---|---|---|
| M04-deeper | **The auto-include compute + the straddle family** (LSG13-M01's recommended fix, first half: "At compute/file time, derive the qualifying claimed-or-acquired OMV … Either automatically include it in Boxes 1/6 or require exact reviewed overrides" — P237 landed the file-time half; the compute half is this wave) | Medium (statutory reporting correctness — the audit's acceptance evidence: "S$10,000/S$10,000.01, claimed/unclaimed, going-concern, mixed-history, and straddling-supply cases produce exact Boxes 1/6") | CONFIRMED at source: `generate_f5` has NO F8 branch — the boxes come from `get_f5_box_amounts` over the segment window (the documents) and the retained-asset schedule never enters the compute; the corpus has NO test that computes an F8 with a qualifying schedule (the P237 family's `_computed` helper sets the status directly; the p189/p195 families read the checklist or file refusal fixtures) — the auto-include is additive | Leg A |

## The ToDo list (one leg, TDD, RED-first)

### Leg A — the auto-include compute + the straddle family

- [ ] RED: `tests/gst/test_f8_auto_include_compute_p238.py` — the
  compute rows (all against `generate_f5` on the real F8 journey):
  - a1 THE RED ROW: create → claim one asset OMV S$10,000.01 →
    declare → compute → Box 1 carries the OMV, Box 6 the S$900.00
    output tax, Box 4/Box 8 the re-derived identities (today: the
    boxes stay at the documents' figures — the deemed supply never
    lands).
  - a2 the straddle row (LSG13-M01's "straddling-supply cases
    produce exact Boxes 1/6"): the final segment carries ACTUAL
    standard-rated supplies (a seeded segment-dated invoice) BESIDE
    the deemed supply — Box 1 = the segment supplies + the OMV, Box 6
    = the segment GST + the quantized deemed tax (the two supply
    classes coexist without double-count or loss).
  - a3 the idempotent recompute: force_recalculate on the COMPUTED
    row → byte-identical figures (the base re-derives fresh, the
    deemed supply re-adds once).
  - a4 the threshold boundary: conjunct sum exactly S$10,000.00 → NO
    auto-include (the "exceeds" doctrine, the P195/P237 pin's own
    threshold); the unclaimed-only schedule → NO auto-include (the
    never-claimed class stays outside).
  - a5 the exception paths: the going-concern exception declared → NO
    auto-include; the explicit-none declaration → NO auto-include;
    the mixed history (claimed + unclaimed + acquired-as-going-concern
    rows) → the conjunct sum rides the deemed supply alone.
  - a6 the journey row: compute (auto-include) → review → file
    WITHOUT overrides → FILED carrying the routed boxes (the P237
    gate passes naturally — the operator's journey simplification,
    the audit's own remedy shape).
  - a7 the immutability controls: FILED refuses recompute (the
    existing statutory gate); the declaration AFTER the compute
    (exception lands post-compute) → the recompute drops the deemed
    supply (the flags re-read every compute).
- [ ] The checklist honesty row (the read surface): a COMPUTED F8
  whose boxes carry the deemed supply reads the auto-include detail
  (the compute routed it — verify at review), never the stale
  "route … at filing" copy; the fresh-DRAFT copy unchanged (the p189
  pin).
- [ ] GREEN: the `generate_f5` auto-include block per ADR-P238 (the
  shared qualifying derivation, the cents-quantized tax, the 4/8
  re-derivation, the `_derive_igds_boxes` re-run) + the checklist
  branch + the RetainedAsset docstring re-aim.

### The matrix + delivery

- [ ] Full gate re-run: pytest (4171 + the new rows) · vitest 1316 ·
  tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3432/3432 + the new
  tests' annotations · rls_smoke 17/17 · e2e:full 86/86 (the 35th
  consecutive mobile-nav live proof) · the env sweep · the Docker
  health self-test.
- [ ] The live-DB probe re-run (census 42/141 both DBs — no rung).
- [ ] Docs: CHANGELOG 3.99.71 · the corpus bump (backend 4171 →
  4171+N, badge re-aimed) · the manifest · the README badge row ·
  AGENTS/CLAUDE/PAD headers · the API guide (the auto-include row —
  the F8 compute now derives the deemed supply) · the poster counts.
- [ ] Screenshots: the remediated dev server (the F8/GST surfaces),
  numbered past the P237 set (2841+).
- [ ] worklog (Session 490 prepended) + `docs/session_490.md` ·
  commit on main · the SSH-wrapper push.

## The execution record (appended post-completion — the P235 convention)

**Executed 2026-12-17, session 490** (the log:
`docs/session_490.md`). The leg landed RED-first exactly as designed
(the RED measurement: 8 rows failed on the unfixed tree — a1 the
audit case, a2 the straddle, a3 the idempotent recompute, a5b the
mixed history, a6 the journey, a7a the FILED immutability [the P237
gate blocked the very journey pre-fix — the honest RED], a7b the
exception-after-compute drop, c1 the checklist honesty — against 3
passing controls: a4 the threshold boundary + the unclaimed class,
a5 the exception path, c2 the fresh-draft copy):

- **Leg A (M04-deeper)**: the `generate_f5` auto-include block per
  ADR-P238 (after the apportionment, before the COMPUTED mutation —
  the same conjunct derivation, the same EXCEEDS threshold, the same
  exception/none skips, the same cents-quantized ROUND_HALF_UP output
  tax as the P237 gate; Boxes 4/8 re-derived; the 18/20 pair re-run
  via `_derive_igds_boxes`) + the checklist's non-filed branch split
  (a COMPUTED/REVIEWED row whose schedule routes reads the compute's
  routing detail with both figures; the fresh-DRAFT copy and the
  FILED-only done-flag unchanged) + the RetainedAsset docstring
  re-aimed to the ADR-P238 doctrine. 11 rows, zero failures.

**The matrix** (the honest full re-run; both backend daemons
RESTARTED on the remediated tree first — the inherited `--noreload`
servers ran pre-P238 code): pytest **4182/4182** (the first full run
surfaced the expected corpus-pin family — the poster
schema/sprint/foot surfaces and the p187 quantize population 82 → 84
re-pinned in-step [the compute seam's deemed-supply tax + the
checklist's routed detail figure, both cents-quantized ROUND_HALF_UP];
the second run surfaced the six corpus-truth rows the bump's first
sweep missed — the AGENTS/PAD Key-Metrics + backend-table + total
rows, the README Backend-Suite row, the poster meta — all re-aimed;
the third run green, zero failures) · vitest **1316/1316** · tsc 0 ·
eslint 0 · ruff ×3 0 · mypy product 0/0 + the tests ratchet
**3432/3432** (the module fully annotated — zero ratchet rows added)
· rls_smoke **17/17** on the restarted `:8001` · **e2e:full 86/86**
(6.2m — the **35th consecutive mobile-nav live proof, NO TailwindCSS
v4 bug**) · the env sweep **SWEEP OK** (44/45/0 + 1/2/0 — zero
drift, no new keys) · the Docker health self-test PASS · the live-DB
probe **ALL GREEN on both DBs** (census HOLDS 42/141 — no rung).

**The corpus bump**: `scripts/bump_status_corpus_p238.py` — backend
4171 → **4182**, web holds **1316**, e2e holds **86**, badge
**5584**; every corpus-truth surface re-aimed (AGENTS 3.99.71, CLAUDE
2.158.0, PAD 3.99.71, the README badge + Backend Suite row, the API
guide **3.99.43** — the auto-include statement PREPENDED to the
preserved ladder, the p207 window HOLDS at 36000 [the P215 note at
byte 34011, the P214 note at 34854 — both inside], the newest-head
assertions extended, the poster counts + stat-note + meta, the runner
expect-lines, the z-summary addendum + session pointer, the z-sandbox
SKILL target sentence, the dev-sandbox SKILL header, the Hostinger
figures + the p110 arithmetic, TESTING.md tail, DEPLOYMENT §7, the
docker/README expect line). CHANGELOG gains the 3.99.71 entry.

**The screenshots**: `docs/screenshots/2841-2846` (the login, the
dashboard Command Center, the reports trial-balance tab, the GST F5
tab — the wave's own surface, the settings organisation card, the
nav) — captured on the remediated `:3000`/`:8000` pair, all six
verified non-blank with distinct hashes.

**NO schema rung** — v1.2.77 holds; the census HOLDS 42/141 on both
live DBs. The register's schema-rung rows (M05-deeper the allocation
ledger [the recommended next wave], M06-deeper the claim-then-verify
lifecycle, M07-deeper the sole-filer break-glass record) remain
REGISTERED — each its own rung+ADR wave.
