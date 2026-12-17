# Session 488 — P237: the register-execution wave (M04–M07 + W11 at the audit-recommended minimum), 4171/5573 (2026-12-17)

## The task (the owner's instruction: "Proceed with M04–M07 + W11 items in your last plan")

The workspace refreshed via `git pull` — the remote stood at `afbe58be`
(my own session-487 push; no owner-side commit had landed). The review
set (the core docs + session_485 through 487 + the P235/P236 plans +
CHANGELOG + worklog) re-validated against the codebase — every status
row confirmed (badge 5544, AGENTS 3.99.69, CLAUDE 2.156.0, PAD 5,544,
census 42/141, schema v1.2.77, orchestrator v2.16.0). The environment
inherited alive (PG 17 rootless, Redis, the `:8000` backend, the
`:3000` web pair, the `:8001` ledgersg_app RLS server — all healthy).

The wave's own scope decision, recorded in the plan
(`docs/REMEDIATION_PLAN_2026-12-17_P237.md`): the standing register's
own doctrine holds that each registered row is "its own rung+ADR
wave" — five statutory redesigns do not land honestly in one session.
This wave executes each item's **audit-recommended minimum** (the
floor the reports themselves name) and re-registers the deeper
redesigns with precise scope notes. NO schema rung — all five legs
are service-layer typed gates + one settings flag; **schema v1.2.77
holds, census 42/141 holds on both live DBs**.

## The five legs (all TDD, RED-first)

- **Leg A — W11 (the stale-DRAFT-F7 gate order)**: the
  `f7_request_expired` gate moved ahead of the generic "compute the
  return first" raise (after the FILED/AMENDED and EXPIRED branches,
  for every unfiled status) + the fileable-status half kept at the
  original spot. RED measured (the stale DRAFT F7 answered the
  code-less generic refusal); the first GREEN placement (inside the
  status block only) was caught by the leg's own P231-b1 regression
  control — a COMPUTED stale F7 briefly filed — and the two-placement
  form landed. 3 rows + the F7 family regression (39 passed).
- **Leg B — M04 (the F8 retained-asset exact-box gate,
  `retained_asset_boxes_incomplete`)**: after
  `retained_assets_undeclared`, the qualifying claimed-or-acquired
  conjunct sum derived from the schedule; above S$10,000 (no
  going-concern exception, no explicit-none) Box 1 must carry ≥ the
  OMV and Box 6 ≥ the 9% output tax quantized to cents ROUND_HALF_UP
  (the reports' own S$900.00 on S$10,000.01). RED measured on the
  audit's executed case; the gate reads the EFFECTIVE as-filed
  figures (a tendered reviewed override wins — the first cut read
  the pre-override row and the b2/b3 controls caught it). 9 rows +
  the F8 family regression (68 passed).
- **Leg C — M05 (the settlement reconciliation floor,
  `settlement_amount_mismatch` / `nothing_payable`)**: `pay_return`
  reconciles the tendered amount to the FILED Box-8 liability (== Box
  18 above DRAFT, the identity the UI dialog defaults to); a
  mismatch refuses with both numbers, a zero/refund-position row
  refuses `nothing_payable`. RED measured on the reports' executed
  S$0.01-vs-liability case; the corpus's exact-900 fixtures and the
  e2e dialog-default flow byte-identical. 6 rows + the payment
  family regression (36 passed).
- **Leg D — M06 (the neutral duplicate-UEN copy)**: the
  existence-oracle disclosure ("An organisation with this UEN already
  exists.") retired on all three sites (the serializer guard + the
  create service's and the PATCH view's IntegrityError fallbacks) —
  one neutral copy ("verified entity ownership is required"); the
  duplicate protection unchanged. 5 rows (the file-pin row
  normalizes the source so line-wrapped strings stay pin-able) + the
  UEN family regression (24 passed).
- **Leg E — M07 (the `REQUIRE_FILING_MFA` production default,
  `filing_mfa_required`)**: base default False (the P150 grandfather
  doctrine the e2e-pinned bootstrap journey rides), production
  override True (a factor-less privileged filer refuses even inside
  the enrolment grace); the gate after `require_step_up` via the new
  public `filing_actor_is_factorless_privileged` read in
  mfa_service; `REQUIRE_FILING_MFA=` added to
  `apps/backend/.env.example`. 6 rows (Leg E's RED was satisfied by
  construction — the flag must exist before `override_settings` can
  carry it; the e4 control pins the pre-change default-off path
  byte-identical). Four-eyes default-on-at-two-filers: VERIFIED-HELD
  (the P154 count-based gate already enforces it).

## The matrix (the honest full re-run on the remediated tree)

**pytest 4171/4171** (4165 + 6 re-pinned: the first full run
surfaced the expected corpus-pin family — the poster sprint
surfaces, the p187 quantize population 81 → 82 re-pinned in-step
[the M04 gate's one production `.quantize` site], the p228
poster-foot pin, and the P232 b4 fixture re-pinned to the
routed-boxes contract; the second full run green, zero failures) ·
**vitest 1316/1316** · **tsc 0 · eslint 0** · **ruff ×3 0** · **mypy
product 0/0 + the tests ratchet 3432/3432** (the 29 new rows
annotated in-step — the first ratchet read caught 32 missing
annotations, all closed before the final read) · **rls_smoke 17/17**
on the RESTARTED `:8001` server — the inherited daemons ran
`--noreload` pre-P237 code, so BOTH were rebuilt on the remediated
tree before the proof and before the e2e (the honest live proof
rides the remediated code) · **e2e:full 86/86** (6.2m — the mobile-nav
family's live proof rides inside; the **34th consecutive live proof,
NO TailwindCSS v4 bug**; the P150 grandfathered-owner filing journey
byte-identical under the dev-profile default) · the `.env.example`
sweep **SWEEP OK** (44 config() reads / 45 template keys / missing 0
— the new key rides) · the Docker health **self-test PASS** · the
live-DB probe **ALL GREEN on both DBs** (census HOLDS 42/141 — no
rung).

## The corpus bump + the docs

`scripts/bump_status_corpus_p237.py` + the extended sweep: backend
4142 → **4171**, web holds **1316**, e2e holds **86**, badge
**5573**; the manifest re-aimed (wave P237, session_488). The
surfaces re-aimed: AGENTS 3.99.70 (+ the corpus rows), CLAUDE
2.157.0 (+ the backend table row), PAD 3.99.70 (+ the coverage
rows), the README (badge + Backend Suite row + expected-output
comment), the API guide **3.99.42** (the P237 statement PREPENDED to
the version-ladder register — the first cut replaced the 33KB
register line and the p207 window gate caught it; the ladder restored
byte-identical, the window widened 32000 → 36000 in-step, the
newest-head assertion re-aimed), the poster (counts + sprint + the
stat-note + the meta description), the runner expect-lines
(4171/1316/86), the z-summary (the P237 addendum + the session
pointer), the z-sandbox SKILL (the target sentence), the dev-sandbox
SKILL (the header count), the Hostinger skill (the end-state figures
+ the p110 arithmetic), TESTING.md (the tail count), DEPLOYMENT.md
(§7's expected-output comment + the NEW §12.9b — the
REQUIRE_FILING_MFA runbook). CHANGELOG gains the 3.99.70 entry.

**The screenshots**: `docs/screenshots/2835-2840` — the login, the
dashboard Command Center, the reports trial-balance tab, the GST F5
returns tab (the M05-adjacent surface), the settings organisation
card (the M06-adjacent surface), the nav — captured on the
remediated `:3000`/`:8000` pair.

## The register after this wave

M04's deeper pieces (the auto-include compute + the
cross-cancellation straddle family), M05's allocation ledger
(partial/over/refund states, idempotency keys, controlled
corrections), M06's claim-then-verify lifecycle, and M07's
sole-filer break-glass record remain REGISTERED — each its own
rung+ADR wave. The dev/demo-posture family stays IGNORED per the
owner's standing instruction.

## The delivery

`worklog.md` (Session 488 prepended) + this log + the plan + the
five test modules + the service/settings/docs changes; the commit on
**main**; the push via the SSH wrapper (`docs/ssh_git_wrapper_v3.py`
— the paramiko shim on PATH, operator key deployed outside the
repo, dry-run then push, remote verified, key shredded after use).
No new branch, as instructed.
