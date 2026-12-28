# REMEDIATION PLAN 2026-12-28 P322 — the review-figures dialog's bound-mirroring closure (the two un-mirrored input gates) + the fourth fresh-eyes audit

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (no new mirror
feedback landed this session — the only post-P321 commit was the
session-651 log itself; no action); Django 6.1 the standing skip (the
user's own instruction: focus on functionality/code-quality/correctness
via rigorous audit of the last remediation waves); z_sandbox dev/demo
warnings ignored by design (the intentional dev/demo mirror posture —
do not change the z_sandbox dev env settings); `skills/` excluded from
code checking, testing, compilation.

**Register sources, all validated at source this session (2026-12-28)
against the P321 tree (`86da2c69` — P321's own `5838c47a` + the
session-651 log):**
- the 8 independent audit reports (the 4×2026-12-27 + the 4×2026-12-26
  family) — every actionable row was closed by P318/P319, re-verified
  by P320's row-by-row pass, and the standing §3 posture re-read this
  session (P321's §3 == P320's §3 — unchanged); this session's
  re-validation found NO new report and NO re-opened row;
- the P321 plan's §3 standing rows re-read — unchanged, all owner-side
  (z-mirror, the production blockers, branch protection, the Cloudflare
  beacon) or the standing watches;
- the live external check: the pillow CVE-2026-137940 fix release has
  STILL not shipped (PyPI's own JSON API today: latest release 13.0.0 —
  the L-06 watch row stands, verified live);
- this session's OWN fresh-eyes audit of the P321 code (the fourth
  pass, NEW angles the P320/P321 checklists did not carry — the P321
  changeset itself at source, the mobile-nav live DOM-verified
  interaction cycle, the 17-box frontend/backend parity diff, the
  query-invalidation prefix, the stale-row status-gate probe) — the A
  row below is the wave's own find; the backend seams themselves
  re-verified clean (the D verdict).

## §1 the validated register

**A (MEDIUM — this session's own find: the P321 dialog's own
bound-mirroring gap — the dialog family's zod convention not followed
on two bounds).** The `ReviewFiguresDialog` (the P321 wave's own
product surface) is the only member of the reports-page dialog family
that does NOT mirror the backend's input bounds client-side. The three
P319/D dialogs all mirror via their zod schemas — `f7-request-dialog`
carries `reason: z.string().min(1).max(500, "The reason is at most 500
characters")`, `f7-deadline-dialog` carries `min(10) / max(500)`,
`declare-final-dialog` carries `.refine((v) => Number(v) >= 0, "The
total must be non-negative")`, and `retained-assets-dialog` carries
`.refine((v) => Number(v) > 0)` + `max(200)/max(120)`. The P321 dialog
(the newest family member) carries ONLY the ≥10-char reason gate; the
other two bounds ride a full HTTP round-trip before the backend's typed
refusal surfaces in the error toast:
- **(a) the 17 box inputs carry NO Decimal-parseable/finite gate** — a
  malformed value ("abc", "50.00.00", an emptied field) passes the
  dialog's own changed-box gate and the POST round-trips to the
  backend's typed 400 (`Invalid value for 'box6_output_tax': abc` —
  the `_validate_override_box_value` parse/finite gates, verified at
  source: Decimal refuses "abc"/"50.00.00"/"" but PARSES "inf"/"nan"
  (caught by the finite gate) and tolerates whitespace/scientific
  notation);
- **(b) the override_reason textarea carries NO 500-char cap** — the
  backend `GSTReturnReviewSerializer.override_reason` is
  `CharField(max_length=500)`; an over-cap reason round-trips to the
  400 "Ensure this field has at most 500 characters" before the
  operator learns the bound (the placeholder never discloses it).

**Fix (Wave A, TDD RED-first):**
- the RED family rows (the dialog's existing vitest family extended):
  the malformed-decimal row (typing "abc" into a box → the inline
  per-box error + the submit STAYS disabled), the emptied-field row
  (clearing a box → the inline error + the disabled submit), the
  >500-char reason row (the inline error + the disabled submit), plus
  the existing four rows re-run green (the pre-fill/gates/delta-payload/
  cancel contract unchanged);
- the implementation (the dialog's own inline-gate architecture stays
  — the surgical extension, never a zod refactor): a
  `isParseableDecimal(value)` helper (`value.trim() !== "" &&
  Number.isFinite(Number(value))` — the exact mirror of the backend's
  parse+finite pair); the per-box inline error (`The box value must be
  a finite decimal number — the same gate the review API carries`,
  rendered under the offending box only); the reason cap (the textarea
  gains `maxLength={500}` — the HTML-level hard cap mirroring the
  serializer bound — plus the inline error message for the
  paste-truncated edge the hard cap makes unreachable is NOT needed;
  the maxLength makes the over-cap state structurally impossible);
  the submit gate extends to `changedCount > 0 && reasonPasses &&
  noInvalidBox && !isPending`;
- the LIVE walk (the P320 LIVE-WALK lesson class — the walk drives the
  REAL dialog): the malformed-value probe (typing "abc" into the real
  dialog's Box 6 → the inline error renders + the submit stays
  disabled — the round-trip NEVER fires); then the corrected value +
  the reason → the submit → the row flips REVIEWED → the detail echoes
  the certified figure (the green path re-proven live through the
  real stack).

**B (recurring — the standing environmental rows, re-measured).** The
hooks-tier coverage ratchet: the pre-change measure on THIS session's
baseline tree (the P321-era tree, unchanged code) + the post-change
measure after the A row lands — the pin stays untouched (the
P320-era environmental-drift posture: the drift row carried honestly,
never a lowered pin). The pillow L-06 watch re-checked live this
session: the fix release (13.1.0) has STILL not shipped (PyPI latest
13.0.0) — the row stands.

**C (the deliverables — the corpus re-pin).** The manifest
P322/session_652 (backend 5327 HOLDS — the A row is a web-tier gate
closure, the backend seam's own family already pins the bounds; vitest
1418 + the A-row family; e2e 86 HOLDS — no new spec, the live walk +
the existing families carry the lane); CHANGELOG 3.143.0; the version
cells (AGENTS/PAD 3.143.0 + ledgersg_SKILL 2.96.0 + CLAUDE 2.206.0 +
the API guide 3.109.0's P322 addendum — ZERO API-visible changes, the
UI-gate closure row); the poster's P322 family; the README/AGENTS/
CLAUDE/PAD/DEPLOYMENT/TESTING/docker-family count cells + expect-lines;
the dev-sandbox skill's P322 lessons; 4 P322 screenshots (PIL-verified)
under docs/screenshots/ (the dialog's inline-error state among them —
the wave's own product surface); the `.env.example` zero-drift sweep
re-executed live at cutoff; worklog + session_652; the commit + the
push via the SSH wrapper.

**D (the audit verdict — the backend VERIFIED CLEAN again, the fourth
pass on NEW angles).** This session's fresh-eyes audit of the P321
code (the changeset read at source, every seam verified) found the
register row A (a web-tier bound-mirroring gap — NOT a backend
defect; the backend's own gates are fail-closed and their messages
plain — the P206 class):
- the mobile-nav live DOM-verified proof (the standing check, this
  session through the REAL UI at 375×812): the full interaction cycle
  green — the toggle's aria-label flip (Open ↔ Close navigation), the
  drawer DOM class carrying the `transition-[transform,translate,
  visibility]` arbitrary-value token, the COMPUTED
  `transition-property` answering exactly `transform, translate,
  visibility` (the Tailwind v4-safe compiled shape — never the
  dead-config standalone-class trap), the closed posture
  (`-translate-x-full` + `invisible`, computed visibility hidden),
  the 8 visible anchors when open, the body overflow lock/unlock,
  Escape closing, the backdrop click closing, the toggle-close, the
  link-navigation auto-close (Reports link → the drawer closes + the
  path navigates) — NO Tailwind v4 bug (the agent-browser live
  verification this session; the canonical e2e full runner carries
  the 88th consecutive proof at Wave B);
- the 17-box frontend/backend parity diff: the dialog's
  OVERRIDABLE_BOXES list vs the backend's OVERRIDABLE_BOX_FIELDS
  frozenset — a 17/17 set-diff match, zero drift;
- the query-invalidation prefix: the certify mutation's
  `[orgId, "gst"]` invalidation prefix-matches the detail query's
  `[orgId, "gst", "return", returnId]` key (the certified figures
  refetch after the review);
- the stale-row status gate: a review-with-boxes tendered on a row
  that flipped past COMPUTED between the dialog's open and the submit
  answers the backend's typed refusal (`Cannot review return with
  status '…'` — the status gate inside the row lock, verified at
  source) — fail-closed at both tiers;
- the two-lane hook re-read at source: the plain string lane posts
  `{}` byte-identically (the P10 one-click callers unchanged), the
  payload lane carries `{boxes, override_reason}`, the toast and the
  error lane discriminated honestly;
- the P321 vitest families' honesty: the dialog family mocks
  `useGSTReturn` scoped to the detail lane; the hook family mocks the
  `api.post` + the endpoint builder and asserts BOTH lanes' payloads
  — the contract risk closed by the live walks;
- the file-side posture re-verified (the P321 doctrine): the filing
  dialog is the P145 transcription-workflow shape (the plain filing
  files exactly what the reviewer saw — the file-time box tender is
  the documented API-level confirming lane, never a UI gap).

**Gates re-established this session on the untouched tree (the
pre-change baseline):** vitest **1418/1418** (174 files); tsc **0**;
eslint **0**; ruff **0**; the mypy ratchets **0/0 (product) +
3428/3428 (tests)**; the pillow watch re-checked live; the definitive
pytest suite in flight at plan time (the 5327 expected, the canonical
PG_BIN binary-path seam set).

## §2 Execution order

1. **Wave A** — the bound-mirroring closure (TDD): the RED vitest
   family first (the three new gate rows), then the implementation
   (the parseable-decimal helper + the per-box inline errors + the
   reason maxLength), then the full vitest re-run (GREEN), then the
   LIVE walk (the malformed-value probe + the valid certify through
   the real dialog).
2. **Wave B** — the coverage pair (the pre-change measure on the
   baseline tree; the post-change measure after A) + the canonical
   e2e full runner (the 88th consecutive mobile-nav no-Tailwind-v4-bug
   proof riding inside).
3. **Wave C** — the deliverables: the 4 screenshots (the dialog's
   inline-error state among them), the corpus re-pin
   (manifest/CHANGELOG/version cells/API guide addendum/poster/count
   cells + expect-lines), the `.env.example` sweep at cutoff, the
   definitive close-out suites, worklog + session_652, the commit +
   the push via the SSH wrapper.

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
