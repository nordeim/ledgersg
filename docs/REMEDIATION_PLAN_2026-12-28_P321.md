# REMEDIATION PLAN 2026-12-28 P321 — the review-figures UI closure (the P319 capability's own web lane) + the third fresh-eyes audit

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (no new mirror
feedback landed this session — the only post-P320 commit was the
session-649 log itself; no action); Django 6.1 the standing skip (the
user's own instruction: focus on functionality/code-quality/correctness
via rigorous audit of the last remediation waves); z_sandbox dev/demo
warnings ignored by design (the intentional dev/demo mirror posture —
do not change the z_sandbox dev env settings); `skills/` excluded from
code checking, testing, compilation.

**Register sources, all validated at source this session (2026-12-28)
against the P320 tree (`1f93497c` — P320's own `22d4d227` + the
session-649 log):**
- the 8 independent audit reports (the 4×2026-12-27 + the 4×2026-12-26
  family) — every actionable row was closed by P318/P319 and re-verified
  by P320's row-by-row pass; this session's re-validation found NO new
  report and NO re-opened row;
- the P320 plan's §3 standing rows re-read — unchanged, all owner-side
  (z-mirror, the production blockers, branch protection, the Cloudflare
  beacon) or the standing watches;
- the live external check: the pillow CVE-2026-137940 fix release has
  STILL not shipped (PyPI's own JSON API today: latest release 13.0.0 —
  the L-06 watch row stands, verified live);
- this session's OWN fresh-eyes audit of the P318+P319 code (the third
  pass, NEW angles the P320 checklist did not carry) — the A row below
  is the wave's own find; the backend seams themselves re-verified clean
  (the D verdict).

## §1 the validated register

**A (MEDIUM — this session's own find: the P319 review-figures capability
is API-only — the r3-M-03 class, this time on the P319 seam itself).**
The P319 headline capability (the REVIEWER certifies the FINAL figures
at the review transition — `POST /gst/returns/{id}/review/` with the
optional `{boxes, override_reason}` body, the
`GSTReturnReviewSerializer`) has NO lane in the web app:
`useReviewGSTReturn` (the P10/H-3 wiring, pre-P319) posts `{}` — the
one-click plain review, nothing else. The UI's own statutory surfaces
reference the capability the web app cannot perform: the regulation-34
note instructs "override Box 7 through the reviewed box-override path"
(reports-client.tsx:1998-2000), and the LPA hint instructs "adjust the
difference in Box 7 via the box override with a reason" (2013-2018) —
both remedies are API-only today. The P319/D wave closed exactly this
class for the four F7/F8 seams ("four backend seams with no frontend
caller gain the full UI flows"); the review-figures lane is the same
class on the old seam's NEW capability. **Fix (Wave A, TDD
RED-first):**
- the `ReviewFiguresDialog` (`reports/review-figures-dialog.tsx`, the
  P319/D dialog family's own shape): the 17 overridable boxes
  (OVERRIDABLE_BOX_FIELDS — the value boxes + the manual sections, the
  derived 4/8/18/20 excluded as server-derived) pre-filled with the
  row's CURRENT values from the detail (`useGSTReturn` — the same
  query F5BoxesPanel rides); the operator edits only the boxes that
  need correction; the payload carries ONLY the changed boxes (the
  delta-certification semantics — the same snapshot-delta trail the
  backend records) + `override_reason` ≥ 10 chars (the mirrored gate);
  submit disabled until ≥ 1 changed box AND the reason gate passes;
- the `useReviewGSTReturn` extension: the mutation accepts the existing
  plain `string` (the one-click review, byte-identical — the P10
  callers unchanged) OR `{returnId, boxes?, override_reason?}`;
- the row action: "Certify figures" beside the one-click Review on
  COMPUTED rows (the reports page's F5 rows);
- the vitest family (the dialog's gates + the payload's changed-only
  shape + the hook's two lanes) + the LIVE full-stack UI walk (the
  P320 LIVE-WALK lesson class — the walk drives the REAL dialog, not
  the API: a throwaway COMPUTED row → the dialog submits the corrected
  figure → the row flips REVIEWED → the detail echoes the reviewer's
  figure → the plain filing files EXACTLY what the reviewer saw → the
  negative probe: a divergent file-time tender answers the typed
  `reviewed_boxes_divergent` refusal live → the substrate reverted).

**B (recurring — the standing environmental rows, re-measured).** The
hooks-tier coverage ratchet: the pre-change measure on THIS session's
baseline tree (the P320-era tree, unchanged code) + the post-change
measure after the A row lands — the pin stays untouched (the P320-era
environmental-drift posture: the drift row carried honestly, never a
lowered pin). The pillow L-06 watch re-checked live this session: the
fix release (13.1.0) has STILL not shipped (PyPI latest 13.0.0) — the
row stands.

**C (the deliverables — the corpus re-pin).** The manifest
P321/session_650 (backend 5327 HOLDS — the A row is a web-tier closure,
the backend seam's own family already pins the payload; vitest 1412 +
the A-row family; e2e 86 HOLDS — no new spec, the live walk + the
existing API-level e2e coverage carry the lane); CHANGELOG 3.142.0; the
version cells (AGENTS/PAD 3.142.0 + ledgersg_SKILL 2.95.0 + CLAUDE
2.205.0 + the API guide 3.108.0's P321 addendum — the UI-reachability
closure, ZERO API-visible changes); the poster's P321 family; the
README/AGENTS/CLAUDE/PAD/DEPLOYMENT/TESTING/docker-family count cells +
expect-lines; the dev-sandbox skill's P321 lessons; 4 P321 screenshots
(PIL-verified) under docs/screenshots/ (the review-figures dialog among
them — the wave's own product surface); the `.env.example` zero-drift
sweep re-executed live at cutoff; worklog + session_650; the commit +
the push via the SSH wrapper.

**D (the audit verdict — the backend VERIFIED CLEAN again, the third
pass on NEW angles).** This session's fresh-eyes audit of the P318 +
P319 code found the register row A (a web-tier reachability gap — NOT a
backend defect; the backend seam's own behavior was verified clean by
P320's exhaustive checklist and re-verified on the new angles this
session):
- the lock-ordering sweep (a NEW angle — P320 verified the gate ORDER,
  never the LOCK order): every GST-return lane (generate_f5, review,
  file, amend, the F7 request, the F8 re-derivation, the
  supersession block, the settlement) takes exactly ONE row lock —
  `GSTReturn.objects.select_for_update()`; the create lane locks the
  Organisation row first (the overlap serialization point, with the
  trigger's FOR UPDATE mirroring the same direction org → returns);
  NO lane locks the Organisation after locking a return row — no
  org↔return lock cycle exists (verified by reading every
  select_for_update site in return_service.py);
- the re-pinned e2e specs' assertion honesty (a NEW angle):
  f5-statutory-notes.spec.ts + reports.spec.ts read at source — the
  review-gate probe (COMPUTED + boxes → the typed 400 naming review),
  the confirming-tender walk (review-with-figures → file the same
  figures → FILED), the payment-dialog journey — every assertion
  matches the P319 posture at source;
- the P318/P319 test families' honesty (a NEW angle — the
  test-honesty class): the segregation family's 9 rows (each row's
  docstring matches its assertions — the refusal's typed code + the
  named box, the reviewer-figures lane's box6/box10 + the re-derived
  box8, the confirming no-op, the re-review loop's stamp-clearing, the
  plain control, the four validation rows), the supersession family's 4
  rows (the ledger equality, the never-triple-post, the disclosure
  block, the skip lane), the drill battery's 3 pins (the
  source-pin convention);
- the vitest +17 rows' mock class (a NEW angle): the hooks family mocks
  the endpoint builders (the class the P320 LIVE-WALK lesson names) —
  the contract risk is ALREADY closed by the P320 live walks + the
  e2e's API-level coverage; the dialogs' families test the component
  contracts (the gates + the payload shapes) honestly;
- the endpoint-coverage sweep (a NEW angle): every gst URLconf route
  carries an api-client builder with a UI consumer except the
  documented hint-only lanes (lpa-proposal + incidental-exempt — the
  P156-era product posture, their remedies now becoming reachable via
  the A row's dialog).

**Gates re-established this session on the untouched tree (the
pre-change baseline):** vitest **1412/1412** (172 files); tsc **0**;
eslint **0**; ruff **0**; the mypy ratchets **0/0 (product) +
3428/3428 (tests)**; the pillow watch re-checked live; the definitive
pytest suite in flight at plan time (the 5327 expected, the canonical
PG_BIN binary-path seam set).

## §2 Execution order

1. **Wave A** — the review-figures UI closure (TDD): the RED vitest
   family first (the dialog + the hook's two lanes), then the
   implementation (the dialog + the hook extension + the row action),
   then the full vitest re-run (GREEN), then the LIVE full-stack UI
   walk + the negative probe + the substrate revert.
2. **Wave B** — the coverage pair (the pre-change measure already
   running on the baseline tree; the post-change measure after A) +
   the canonical e2e full runner (the 87th consecutive mobile-nav
   no-Tailwind-v4-bug proof).
3. **Wave C** — the deliverables: the 4 screenshots (the dialog among
   them), the corpus re-pin (manifest/CHANGELOG/version cells/API
   guide addendum/poster/count cells + expect-lines), the
   `.env.example` sweep at cutoff, the definitive close-out suites,
   worklog + session_650, the commit + the push via the SSH wrapper.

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
(NOT lowered — the environmental delta carried honestly at B).
