# REMEDIATION PLAN 2026-12-28 P323 — the box-lane NUMERIC(19,4) bound closure + the dialog family's decimal-gate module

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (no mirror
feedback landed this session — the only post-P322 commit was the
session-653 log itself; no action); Django 6.1 the standing skip (the
user's own instruction: focus on functionality/code-quality/correctness
via rigorous audit of the last remediation waves); z_sandbox dev/demo
warnings ignored by design (the intentional dev/demo mirror posture —
do not change the z_sandbox dev env settings); `skills/` excluded from
code checking, testing, compilation.

**Register sources, all validated at source this session (2026-12-28)
against the P322 tree (`91cf220f` + the session-653 log):**
- `docs/session_652.md` + `docs/session_653.md` re-read — P322 fully
  closed and pushed; the wave's own §3 next-wave pointer ("a fresh-eyes
  scan restarting from this session's own audit angles") is this plan;
- the 8 independent audit reports' §3 standing rows — re-read,
  unchanged, all owner-side or standing watches;
- the P322 plan's §3 standing rows re-read — unchanged;
- the live external check: the pillow CVE-2026-137940 fix release has
  STILL not shipped (PyPI's own JSON API today: latest release 13.0.0 —
  the L-06 watch row stands, verified live);
- this session's OWN fresh-eyes audit (the fifth pass, NEW angles the
  P320–P322 checklists did not carry — the systematic same-class sweep
  over EVERY numeric input surface that POSTs a bounded value: the
  dialog-family inventory diff'd against each lane's own backend
  gates, then LIVE-verified on the running stack twice) — the A row
  below is the wave's own find; the P322 changeset itself re-read at
  source (the dialog's gates, the helper, the test family — honest).

## §1 the validated register

**A (HIGH — this session's own find, LIVE-verified twice on the running
stack): the box-write lane's NUMERIC(19,4) bound riders in
`_validate_override_box_value`.** The P319-shared per-box tender gate
carries the allow-list + the Decimal parse + the finite pair — but NOT
the two bounds the column itself carries. The exact class P274 closed
for the coverage lane ("an oversized or over-precise value reached
PostgreSQL and answered DataError → 500") rides the review (and by
shared-helper, the file-time) box lane:
- **(a) the magnitude rider (the 500):** a box tender of `"1e15"` (16
  integer digits ≥ the column's 15-digit bound — every one of the 21
  box columns is NUMERIC(19,4), verified at the model) passes the parse
  gate (Decimal parses it) and the finite gate, reaches the DB UPDATE,
  and answers **HTTP 500 `internal_error`** (the un-caught DataError) —
  live-verified on the 2029-Q4 COMPUTED row this session;
- **(b) the precision rider (the SILENT round + the certified-vs-stored
  divergence):** a box tender of `"1.00001"` (5 decimal places > the
  column's 4) passes the same gates and PostgreSQL SILENTLY ROUNDS at
  the write (the re-read shows `box1=1.0000`) while the response body
  AND the notes' own delta trail echo the UN-ROUNDED figure
  (`reviewed=1.00001`) — the statutory record stores a different number
  than the reviewer certified, and the API's own response is
  inconsistent with its own persistence; the divergence further derives
  a **filing loop**: the operator re-tenders what they believe they
  certified (1.00001) → the P319 `reviewed_boxes_divergent` refusal
  fires (the stored 1.0000 diverges) → the remedy says "route the
  corrections through the review seam" → the re-review rounds again —
  the certified figures can never file;
- **the file lane's own posture (live-verified, the P319 gate order
  protects it):** a COMPUTED row + box overrides → the typed
  segregation refusal; a REVIEWED row + divergent boxes → the typed
  `reviewed_boxes_divergent` refusal — the box validation never fires
  on the file lane today, but the shared helper covers both call sites
  and the fix lands once, for both.

**Fix (Wave A, TDD RED-first):** `_validate_override_box_value` gains
the two gates the coverage service's `_amount` has carried since P274
(the same class, closed there first): the magnitude bound
(`abs(box_value) >= Decimal("1000000000000000")` → the typed
ValidationError — the plain-value P206 message convention) and the
precision bound (`-exponent > 4` → the typed refusal — the same
as-tuple exponent arithmetic the coverage service uses). The at-bound
value `999999999999999.9999` (15 integer digits + 4dp — exactly the
column's bound) stays legal — the control row.

**B (MEDIUM — the same-class sweep at the web tier: the dialog
family's decimal-gate closure).** The systematic inventory of every
`inputMode="decimal"` surface that POSTs a bounded value (6 members:
the invoice line rows are regex-gated `≤2dp/≤4dp` — clean; the
settlement dialog is display-only — clean; the rest below):
- **coverage-dialog (`net_amount`/`gst_amount`) — NO numeric gates at
  all** (verified at source: the submit gate checks only the
  ref/date/exclusion-reason) — a malformed "abc" rides the HTTP
  round-trip to the service's typed 400 `coverage_invalid_amount`, and
  the >4dp / ≥10^15 values ride likewise (the `_amount` gates:
  parse+finite+<10^15+≤4dp) — the P322 A-row class on the family's
  zero-gate member;
- **payment-dialog (`payment_amount`) — the positive refine only:**
  `Number("Infinity") > 0` PASSES the gate (the finite bound
  un-mirrored); "1.005" passes (>2dp un-mirrored — the DRF
  `DecimalField(max_digits=15, decimal_places=2)` precision bound);
  the ≥10^13 magnitude un-mirrored;
- **declare-final-dialog (`retained_assets_total_omv`) +
  retained-assets-dialog (`open_market_value`) — the ≥0/>0 refines
  only:** the finite + the `DecimalField(max_digits=19,
  decimal_places=4)` precision/magnitude bounds un-mirrored (the
  Infinity/precision riders ride the round-trip to the DRF typed 400s);
- **review-figures-dialog (the P322 exemplar) — extends its mirror
  with the NEW backend gates** (≤4dp + <10^15): the dialog family's
  newest member stays the exact mirror of its own API's now-complete
  gate set;
- **the shared `src/lib/decimal-gate.ts`:** `isParseableDecimal` (the
  P322 dialog-local helper PROMOTED to the shared module — one
  canonical seam for the family) + `decimalPlacesOf` +
  `integerDigitsOf` (the expanded-form counters — the exponent form
  "1e-5" expands exactly to "0.00001" → 5dp, the trailing zeros count
  the same way `Decimal.as_tuple().exponent` counts them, and the
  digit counts ride the STRING expansion, never the float —
  float64's 17-digit precision loss cannot misjudge the at-bound
  value 999999999999999.9999).

**C (recurring — the standing environmental rows, re-measured).** The
hooks-tier coverage ratchet: the pre-change measure on THIS session's
baseline tree + the post-change measure after A+B land — the pin stays
untouched (the environmental-drift posture: the drift row carried
honestly, never a lowered pin). The pillow L-06 watch re-checked live
this session: the fix release has STILL not shipped (PyPI latest
13.0.0) — the row stands. The canonical e2e full runner at Wave C
carries the **89th consecutive mobile-nav no-Tailwind-v4-bug proof**
(the live 11-point agent-browser cycle re-probed GREEN this session at
375×812: the open posture with 8 anchors, the aria-label flip, the
compiled `transition-property: transform, translate, visibility` —
the Tailwind-v4-safe shape, the Escape close, the backdrop click
close, the toggle X close, the link-navigation auto-close + path
navigation, the body lock/unlock on every cycle).

**D (the deliverables — the corpus re-pin).** The manifest
P323/session_654 (backend 5327 + the A-row family; vitest 1424 + the
B-row families; e2e 86 HOLDS — no new spec, the live walks + the
existing families carry the lane); CHANGELOG 3.144.0; the version cells
(AGENTS/PAD 3.144.0 + ledgersg_SKILL 2.97.0 + CLAUDE 2.207.0 + the
API guide 3.110.0's P323 addendum — **the API-VISIBLE change this
wave: the two new typed 400s on the review lane's box tender** (the
magnitude + the precision refusals — the guide's box-override
contract rows must carry them)); the poster's P323 family; the
README/AGENTS/CLAUDE/PAD/DEPLOYMENT count cells + expect-lines; the
docker family + the hostinger skill's figure rows + the dev-sandbox
skill's P323 lessons; 4 P323 screenshots (PIL-verified) under
docs/screenshots/ (the dialog's new bound-gate inline-error states
among them — the wave's own product surfaces); the `.env.example`
zero-drift sweep re-executed live at cutoff; worklog + session_654;
the commit + the push via the SSH wrapper.

**Gates re-established this session on the untouched tree (the
pre-change baseline):** pytest **5327/5327** (8:36, zero skips); the
mobile-nav live 11-point cycle green; vitest + tsc + eslint + ruff +
mypy at Wave C's definitive close-out (the P322 pins: 1424/1424 ·
0 · 0 · 0 · 0/0 + 3428/3428).

## §2 Execution order

1. **Wave A** — the backend bound closure (TDD): the RED pytest family
   first (the magnitude row: "1e15" → the typed 400; the precision
   row: "1.00001" → the typed 400; the at-bound control row
   999999999999999.9999 → passes; the existing parse/finite/Box-13
   rows re-run green) → the implementation (the two gates in
   `_validate_override_box_value`) → GREEN → the LIVE re-probe on the
   running stack (both probes answer the typed 400s; the row's
   reviewed state untouched).
2. **Wave B** — the web-tier closure (TDD): the shared
   `src/lib/decimal-gate.ts` module (its own unit family first) → the
   RED vitest families (the review-figures extension + the coverage
   dialog + the payment dialog + the declare-final + the
   retained-assets rows) → the implementations → GREEN → the LIVE walk
   through the real UI (the coverage dialog's malformed probe + the
   review-figures dialog's magnitude probe — the round-trip never
   fires).
3. **Wave C** — the definitive close-out: the full ratchet suite
   (pytest → vitest → tsc/eslint/ruff/mypy, SEQUENTIAL per the
   4.1GB-memory discipline), the e2e full runner (the 89th
   mobile-nav proof riding inside), the coverage pair, the corpus
   re-pin family, the 4 screenshots, the `.env.example` sweep, the
   worklog + session_654, the commit + the SSH-wrapper push.

## §3 Standing rows (unchanged)

z-mirror (owner-side — act only on the owner's feedback; none this
session), Django 6.1 (the standing skip), the C-01/C-02/C-03/H-01/
H-02/H-03 owner-side production blockers (the intentional dev/demo
mirror posture — the key-custody/history/runbook/InvoiceNow-cohort
families), M-04/r3's-M-05 (branch protection — owner-side GitHub
settings), L-02's demo-tenant hygiene (the live mirror's own data —
owner-side), L-03's Cloudflare beacon (deployment-side), **L-06 pillow
(the dependency watch — the fix release verified NOT shipped today:
PyPI's latest is 13.0.0; upgrade when 13.1.0 ships)**, the
`.env.example` zero-drift sweep at cutoff, the hooks-tier coverage pin
(NOT lowered — the environmental delta carried honestly at C).
