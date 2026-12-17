# Session 490 — P238: the M04-deeper compute wave (the F8 auto-include compute + the cross-cancellation straddle family, ADR-P238), 4182/5584 (2026-12-17)

## The task (the owner's instruction: "proceed with the next items in your last remediation plan as your next wave after validating the correctness of the last wave")

The workspace refreshed via `git pull` — the remote stood at `ad70c746`
(the owner-side commit of the session_489.md narrative; my own P237
push sits at `fe1f69b3`). The review set (the core docs + session_487
through 489 + the P236/P237 plans + CHANGELOG + worklog) re-validated
against the codebase — every documented status row confirmed (badge
5573, AGENTS 3.99.70, CLAUDE 2.157.0, PAD 3.99.70, census 42/141,
schema v1.2.77, the manifest pins backend 4171 / web_unit 1316 /
badge_total 5573). The environment inherited alive (PG 17 rootless
accepting on 5432, Redis on :6379, the `:8000` backend `/health/` 200,
the `:3000` web pair, the `:8001` ledgersg_app RLS server `/health/`
200).

## The last wave validated BEFORE any change

The five P237 legs re-confirmed at source (the W11 two-placement
`f7_request_expired` gate at 1867/1897, the M04
`retained_asset_boxes_incomplete` gate at 1754, the M05
`settlement_amount_mismatch`/`nothing_payable` pair at 3812/3825, the
M06 neutral copy with the old oracle copy only in historical comments,
the M07 `REQUIRE_FILING_MFA` base-False/production-True pair + the
gate at 1781/1791 + `filing_actor_is_factorless_privileged` at
mfa_service:900) and the matrix re-run on the pulled tree: **pytest
4171/4171 (527s) · vitest 1316/1316 · tsc 0 · eslint 0 · ruff ×3 0 ·
mypy 0/0 + 3432/3432 · rls_smoke 17/17 · the env sweep SWEEP OK (44
config() reads / 45 template keys / missing 0) · the live-DB probe
ALL GREEN on both DBs (census HOLDS 42/141, the three v1.2.77 trigger
probes + the statutory REVOKEs)** — the P237 session's own e2e:full
86/86 stands for the interim; this wave's final e2e re-proves both
waves on the one tree.

## The scope decision (the register's own doctrine)

The P237 register's remainder names four deeper rows: M04-deeper (the
auto-include compute + the straddle family), M05-deeper (the
allocation ledger), M06-deeper (the claim-then-verify lifecycle),
M07-deeper (the sole-filer break-glass record) — each registered "its
own rung+ADR wave", the last three explicitly schema-rung waves. One
wave cannot honestly land three schema rungs; this wave executes the
register's next row — the non-schema redesign — COMPLETELY: ADR-P238
(the compute-seam decision record), the auto-include, the straddle
family, the read-surface honesty, the full matrix. The three
schema-rung rows stay REGISTERED (M05-deeper the allocation ledger is
the recommended next wave). The dev/demo-posture family stays IGNORED
per the owner's standing instruction.

## ADR-P238 (the compute seam)

At the `generate_f5` seam, an F8 whose qualifying claimed-or-acquired
conjunct OMV (the P195/H-06 class) EXCEEDS S$10,000 with neither the
going-concern exception nor the explicit-none declaration standing
derives the deemed supply into the statutory boxes itself: Box 1 +=
the OMV, Box 6 += the cents-quantized ROUND_HALF_UP 9% output tax,
Boxes 4/8 re-derived (the chk identities), the 18/20 pair re-run
through the shared IGDS gate. Placement sits AFTER the apportionment
(the reg-28/para-7.2 bases stay on the trading-period figures — the
deemed supply rides Boxes 1/6 directly per the IRAS box rule). The
P189 schedule contract's P111 freeze ("the platform never computes
the output tax on the schedule") is retired for the qualifying class
alone — the RetainedAsset model docstring re-aimed in-step. What does
NOT change: the P237 file-time gate (the override path's backstop),
the operator's box-override surface (over-statement files), the
exception/explicit-none paths, the FILED/AMENDED immutability, the
segment re-derivation (windows only), the SQL twin (creates its own
F5 rows; never serves the F8 journey).

## The leg (TDD, RED-first; 11 rows + the checklist honesty pair)

- **The RED measurement**: 8 rows failed on the unfixed tree (a1 the
  audit case, a2 the straddle, a3 the idempotent recompute, a5b the
  mixed history, a6 the journey, a7a the FILED immutability — the
  P237 gate blocked the very journey pre-fix, the honest RED, a7b the
  exception-after-compute drop, c1 the checklist honesty) against 3
  passing controls (a4 the threshold boundary + the unclaimed class,
  a5 the exception path, c2 the fresh-draft copy).
- **The GREEN**: the `generate_f5` auto-include block (the same
  conjunct derivation, threshold, exception skips, and cents
  quantization as the P237 gate — one doctrine, two seams) + the
  checklist's non-filed branch split (a COMPUTED/REVIEWED row whose
  schedule routes reads the compute's routing detail with both
  figures; the fresh-DRAFT copy and the FILED-only done-flag
  unchanged). The operator's journey simplifies: compute → review →
  file WITHOUT the manual box-override payload.

## The matrix (the honest full re-run on the remediated tree)

**pytest 4182/4182** (the first full run surfaced the expected
corpus-pin family — the poster schema/sprint surfaces, the p228
poster-foot pin, the p187 quantize population 82 → 84 re-pinned
in-step [the compute seam's deemed-supply tax + the checklist's
routed detail figure, both cents-quantized ROUND_HALF_UP]; the second
run surfaced the six corpus-truth rows the bump's first sweep missed
[the AGENTS/PAD Key-Metrics + backend-table + total rows, the README
Backend-Suite row, the poster meta] — all re-aimed, the third run
green, zero failures) · **vitest 1316/1316** (161 files) · **tsc 0 ·
eslint 0** · **ruff ×3 0** · **mypy product 0/0 + the tests ratchet
3432/3432** (the 11 new rows fully annotated — the module adds zero
ratchet rows) · **rls_smoke 17/17** on the RESTARTED `:8001` server
(both backend daemons rebuilt on the remediated tree first — the
inherited `--noreload` servers ran pre-P238 code; the
`scripts/daemonize.py` canonical restart for `:8000`, the app-role
env form for `:8001`) · **e2e:full 86/86** (the 35th consecutive
mobile-nav live proof, NO TailwindCSS v4 bug — the family rides the
full runner; the standalone run without the runner's per-run minted
credentials fails at creds.ts:28 by design) · the `.env.example`
sweep **SWEEP OK** (44/45/0 + 1/2/0 — zero drift, no new keys this
wave) · the Docker health self-test **PASS** (the designed
daemonless SKIP posture) · the live-DB probe **ALL GREEN on both
DBs** (census HOLDS 42/141 — NO schema rung, v1.2.77 holds).

## The corpus bump + the docs

`scripts/bump_status_corpus_p238.py`: backend 4171 → **4182**, web
holds **1316**, e2e holds **86**, badge **5584**; the manifest
re-aimed (wave P238, session_490). The surfaces re-aimed: AGENTS
3.99.71 (+ the Key-Metrics row + the backend table row + the total
row), PAD 3.99.71 (the same three), CLAUDE 2.158.0 (+ the backend
row), the README (badge + Backend Suite row + expected-output
comment), the API guide **3.99.43** (the auto-include statement
PREPENDED to the preserved version ladder — the p207 window HOLDS at
36000: the P215 note measured at byte 34011, the P214 note at 34854,
both inside; the newest-head assertions extended with the 3.99.43 +
P238 + ADR-P238 rows), the poster (counts + stat-note + meta + the
plan links + the foot prov), the runner expect-lines (4182/1316/86),
the z-summary (the P238 addendum + the session pointer), the
z-sandbox SKILL target sentence, the dev-sandbox SKILL header, the
Hostinger skill figures + the p110 arithmetic (4181 + 1 = 4182),
TESTING.md tail, DEPLOYMENT §7's expected-output comment, the
docker/README expect line. CHANGELOG gains the 3.99.71 entry.

**The screenshots**: `docs/screenshots/2841-2846` — the login, the
dashboard Command Center, the reports trial-balance tab, the GST F5
tab (the auto-include wave's own surface), the settings organisation
card, the nav — captured on the remediated `:3000`/`:8000` pair (the
session-489 single-context lesson: login → wait for /dashboard →
in-page navigation; all six verified non-blank with distinct hashes).

## The register after this wave

M05-deeper (the append-only settlement-allocation ledger —
full/partial/over/refund states, idempotency keys, controlled
corrections; a schema-rung wave — the recommended next), M06-deeper
(the claim-then-verify UEN lifecycle — time-limited reservations,
audited dispute/transfer, verified ownership; a schema-rung wave),
M07-deeper (the sole-filer break-glass record — explicit, time-
limited, expiring, audited, independently reviewed; a schema-rung
wave, the payment-seam MFA question rides the same ADR) remain
REGISTERED — each its own rung+ADR wave. The dev/demo-posture family
stays IGNORED per the owner's standing instruction.

## The delivery

`worklog.md` (Session 490 prepended) + this log + the plan + the
test module + the service/checklist/model changes + the bump script +
the corpus re-aims; the commit on **main**; the push via the SSH
wrapper (`docs/ssh_git_wrapper_v3.py` — the paramiko shim on PATH,
the operator key deployed outside the repo, dry-run then push, remote
verified, key shredded after use). No new branch, as instructed.
