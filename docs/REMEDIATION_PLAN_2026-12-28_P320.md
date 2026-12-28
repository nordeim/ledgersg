# REMEDIATION PLAN 2026-12-28 P320 — the P318/P319 fresh-eyes audit + the three un-walked flows' live closure

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (no new mirror
feedback landed this session — the only post-P319 commit was the session-647
log itself; no action); Django 6.1 the standing skip (the user's own
instruction: focus on functionality/code-quality/correctness via rigorous
audit of the last remediation waves); z_sandbox dev/demo warnings ignored by
design (the intentional dev/demo mirror posture — do not change the
z_sandbox dev env settings); `skills/` excluded from code checking, testing,
compilation.

**Register sources, all validated at source this session (2026-12-28)
against the P319 tree (`cb70bf89` — P319's own `ac3aca02` + the
session-647 log):**
- the 8 independent audit reports (the 4×2026-12-27 + the 4×2026-12-26
  family) re-validated row-by-row against the CURRENT tree — every P318
  and P319 fix re-verified in place, plus this session's spot
  re-verifications of the older waves' fixes (r5's H-07 the banking
  current_balance headline at banking-client.tsx:255-264, r5's M-02 the
  AR-only overdue census at invoicing/views.py:618-625, r3's H-01 the
  supersession reversal's three-outcome disclosure at
  return_service.py:3045-3112);
- the P319 plan's §3 standing rows re-read — unchanged, all owner-side;
- this session's OWN fresh-eyes audit of the P318+P319 changes (the
  "rigorous audit of the recent waves" the instruction demands) — §1's
  D row carries the full verdict table;
- the live external check: the pillow CVE-2026-137940 fix release has
  STILL not shipped (PyPI's own JSON API today: latest release 13.0.0 —
  the L-06 watch row stands, verified live).

## §1 the validated register

**A (MEDIUM — this session's own find: the live-verification gap on the
P319/D flows).** The P319/D wave landed the four F7/F8 UI flows
(request-f7, extend-f7-deadline, retained-assets, declare-final) with
full vitest families and one live walk — the F7 request through the real
UI (201, session 646). The OTHER THREE flows were never live-walked
through the real stack: their vitest mocks cannot catch a live contract
mismatch (the mock never hits the real URL or the real serializer), and
session 646's live pass covered only the F7 request. This session's
audit statically re-verified the contracts (the api-client URL builders
match apps/gst/urls.py's five routes byte-for-byte; the four dialog
schemas match the four serializers' field names/bounds) — but static
parity is not live evidence. **Fix (Wave A, evidence-first):** walk all
three flows live through the HTTP API against the running dev backend —
a FILED F5 → request-f7 → extend-f7-deadline (the 200 + the disclosure
echo), and an F8 → retained-assets add + delete + declare-final (the
201s + the schedule/declaration echoes) — with each response recorded
as the wave's evidence; the three dialogs' own UI rendering is captured
in the P320 screenshots (the UI half of the evidence). If any walk
surfaces a real defect, it becomes this wave's TDD row (RED → GREEN);
if all three walk green, the walk is the registered verification
closure.

**B (MEDIUM — the P319-registered environmental row, re-measured).**
The hooks-tier coverage ratchet: this sandbox measured pre 75.18 / post
76.39 (+1.2) last session — BOTH below the 80 pin, i.e. the pre-change
tree also fails the tier here (an environment-class delta, not a
regression; the pin was NOT lowered and the CI gate was reasoned not to
run the coverage tier). The honest ledger requires a fresh measurement
on THIS session's tree (the P319 code now the pre-change baseline for
P320): re-measure the hooks tier, record pre/post, keep the pin
untouched, and re-state the environmental posture.

**C (the deliverables — the corpus re-pin).** The manifest P320 +
session_648; CHANGELOG 3.141.0; the version cells (AGENTS/PAD 3.141.0 +
ledgersg_SKILL 2.94.0 + CLAUDE 2.204.0 + the API guide's P320
addendum — the three live-walked flows' evidence rows); the poster's
P320 family; the README/AGENTS/CLAUDE/PAD/DEPLOYMENT/TESTING/
docker-family count cells + expect-lines; the dev-sandbox skill's P320
lessons (the live-walk class); 4 P320 screenshots (PIL-verified) under
docs/screenshots/; the `.env.example` zero-drift sweep re-executed
live at cutoff; worklog + session_648; the commit + the push via the
SSH wrapper.

**D (the audit verdict — VERIFIED CLEAN, the baseline statement for the
next wave's register).** This session's fresh-eyes audit of the P318 +
P319 changes found NO defect. The evidence (every seam read at source
this session, every gate executed):
- the review seam (`review_return` + `GSTReturnReviewSerializer`): the
  early box-name allow-list lane before the row lock; the ≥10-char
  override_reason gate with boxes; the computed snapshot taken BEFORE
  the reviewer's figures apply; the shared `_validate_override_box_value`
  helper (the H-12 allow-list, the P206 plain-value parse message, the
  finite gate, the Box-13 negative gate) lifted from the file lane
  byte-identically; the derived-identity parity (box4/box8 re-derive +
  `_derive_igds_boxes`'s 18/20 pair — the SAME four the file lane
  recomputes at 2619-2633); the IGDS refusal and the negative gate
  mirrored; the evidence trail (notes) with the computed-vs-reviewed
  deltas;
- the file-time refusal (`reviewed_boxes_divergent`): the gate ORDER
  verified at source (stale-computation gate → the P108 review gate →
  the P319 divergence refusal → the P125 legacy-fallback gate → the
  apply loop — the refusal only judges REVIEWED rows' tenders);
  Decimal VALUE-equality (never representation); unparseable tenders
  deferred to the apply loop's own parse refusal; the refusal message
  names the review-seam remedy;
- the zero-basis warning: the serializer's condition
  (residual > 0 AND rate is None) equals the compute-time log's —
  same disclosure at both surfaces;
- the SR-rate derivation (`_sr_rate_at`): `get_tax_code_by_code`'s
  resolution verified (org-scoped rows win over system rows via
  nulls_last ordering, latest effective_from within the effective
  window — the correct effective-dating semantics; the 9% literal
  survives only as the no-code fallback);
- the tv bool guard: `isinstance(tv, bool)` refused typed BEFORE the
  int() coercion;
- the drill battery: the 11 dimensions' normalisation queries read at
  source; the table_grants GROUP BY on explicit columns; the app-role
  probe asserts count==0 on both volumes with the APP_ROLE_PASSWORD
  knob; PARITY's own exit contract unchanged;
- the frontend: the four dialogs' zod schemas match the four backend
  serializers' field names/bounds (F7 reason ≥1/≤500; deadline
  new_deadline+reason ≥10/≤500; retained-asset description ≤200 +
  OMV>0 + the flags; declare-final's three-field shape); the five URL
  builders match the five URLconf routes; the row-action gates (F7
  request on FILED, deadline on non-EXPIRED F7s, F8 flows on
  non-terminal statuses); the detail refetch wiring (the [orgId, "gst"]
  invalidation prefix);
- the same-class sweep (the audit's own diligence): `amend_return`
  takes NO boxes (the amendment marker — revised figures ride the F7
  flow, which files under the same P319 gates); the F7 proposal lane
  is a PURE READ (the operator applies figures through the box-override
  path — the P108 REVIEWED gate); `retained_asset_declaration` is a
  JSONField (the serializer's dict read is safe);
- the older rows re-spot-verified: r5's H-07 and M-02 (the banking
  headline and the AR-only overdue census), r3's H-01 (the
  supersession reversal's posted/no-entry/error disclosure trio).
**Gates re-established this session on the untouched tree:** pytest
**5327/0/0** (the definitive suite, PGBIN_PSQL seam set, 554s); vitest
**1412/1412** (172 files); tsc **0**; eslint **0**; ruff **0**; the
mypy ratchets **0/0 (product) + 3428/3428 (tests)**; the `.env.example`
sweep **zero drift** (backend 47/48, web 1/2 — every code-read variable
in its template); e2e in flight at plan time (the canonical full runner
— the 86 expected, the 86th consecutive mobile-nav no-Tailwind-v4-bug
proof riding inside).

## §2 Execution order

1. **Wave A** — the three un-walked flows' live full-stack walk (A):
   the substrate build (a FILED F5 → F7 + an F8) via the service/API,
   then extend-f7-deadline, retained-assets add/delete, declare-final
   through the HTTP API with the responses recorded; any defect
   becomes the wave's TDD row.
2. **Wave B** — the hooks-tier coverage re-measure (B) + the
   deliverables (C): the 4 screenshots (the dialogs rendered among
   them), the corpus re-pin (manifest/CHANGELOG/version cells/API
   guide addendum/poster/count cells), the `.env.example` sweep at
   cutoff.
3. **Wave C** — the full-gate close-out (the e2e definitive count +
   any re-runs), worklog + session_648, the commit + the push via the
   SSH wrapper.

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
`.env.example` zero-drift sweep at cutoff (re-executed live — zero
drift holds), the hooks-tier coverage pin (NOT lowered — the
environmental delta carried honestly at B).
