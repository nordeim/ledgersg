# REMEDIATION PLAN 2026-12-29 P327 — the audit-index discoverability closure (the register's own 21-report drift, the P286/G3 row executed) + the file-hook's duplicate-feedback residual (the two in-dialog refusal codes that still toast)

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (no mirror
feedback landed; act only on outcome/results feedback); Django 6.1 the
standing skip (the user's own instruction: focus on functionality/
code-quality/correctness/robustness via rigorous audit of the last
remediation waves); z_sandbox dev/demo warnings ignored BY DESIGN —
`https://ledgersg.jesspete.shop` / `https://ledgersg-api.jesspete.shop`
are the intentional dev/demo mirror (do not change the z_sandbox dev
env settings); `skills/` excluded from code checking, testing,
compilation.

**Register sources, all re-validated at source this session (2026-12-29)
against the P326 tree (`e1c9ded2` + `5846a3a8`, the pushed HEAD):**
- the eight requested independent audit reports
  (`2026-12-28_1.md` … `_5.md` + `2026-12-27_{1,2,4}.md`) re-read in
  full and their findings deduplicated against the current tree: every
  category-(d) row CLOSED at source — the five 2026-12-28 reports' own
  headline rows at P324/P325 (N-1 the apportionment GL posting derived
  from the FILED figure; N-2 the persisted compute-time snapshot;
  M-1 the F7 supersession persistence; M-2 the typed reversal result;
  M-3 the org PATCH unknown-field 400; M-4 the monthrange fixtures;
  M-5 the Payment ORM PROTECT mirror; M-7 the populated-upgrade chain;
  L-01 the decimal-gate exponent branch; L-1 the divergence remedy
  copy; L-2 the venv-portable ruff paths; L-3 the residual
  acknowledgment; L-4 the five-FK RESTRICT rung v1.2.106) and the
  three 2026-12-27 reports' rows closed by P318–P321 (the ORM PROTECT
  mirrors, the checkSession race, the portability trio, the parity
  drill battery); the remaining audit rows are the standing classes —
  C-01/C-02/C-03/H-01 owner-side/deployment-side (the intentional
  dev/demo mirror posture — ignored per the owner's instruction),
  H-02/H-03 registered for their own waves (tax-advice dependent),
  M-4/M-6 owner-side (GitHub settings), L-06 the pillow watch
  (re-checked live THIS session: PyPI latest stays 13.0.0 — the fix
  STILL not shipped), the coverage-limit claims the suite itself
  answers;
- the P326 plan's §3 standing rows re-read — unchanged;
- the fresh-eyes audit on the P325/P326 seams (the user's own
  instruction): the P326 web lane (the residual-acknowledgment
  dialog + hook + the typed-400 in-dialog handler + the step-up
  capture) re-read at source, the P326 container-lane family (the
  P325_RESTRICT probe + the verify_p325_rung_or_die mirror + the
  orchestrator's 2.49.0 entry) re-read at source, the P325 service
  gate + declaration attestation + serializer lane re-read, the
  AUDIT_INDEX checked against the docs/ glob (the Wave A row below),
  the mobile-nav live probe re-run (17/17 — `scripts/mobile-nav-audit.js`
  on the running stack, the compiled v4-safe shape confirmed), the
  baseline matrix measured GREEN on the untouched tree (pytest
  5383/0/0 · vitest 1459/1459 (178 files) · tsc 0 · eslint 0 — the
  P326 manifest counts reproduced exactly) — TWO new finds (§1 A and
  §1 B).

## §1 the validated register

### A (MEDIUM — this session's fresh-eyes find 1: the audit-report register's own discoverability drift — the P286/G3 row "re-run it when a new report batch lands" never re-run)

Validated at source: `docs/AUDIT_INDEX.md` carries **66 reports · last
re-pinned 2026-12-22 (P286)** while the docs/ tree now holds **87**
matching `Independent_Code_Review_Audit_Report_<date>_<seq>.md` files —
five report batches landed since the last re-pin (2026-12-23 ×7 → the
P294–P297 family; 2026-12-26 ×5 → the P306–P310 family; 2026-12-27 ×4
→ the P311–P318 family; 2026-12-28 ×5 → the P319–P326 family; the
2026-12-25 plans consumed the standing mandate, no reports landed that
day). The register the P286/G3 row was built for — "each row: the
report's date + sequence, its focus line, the remediation wave family
that consumed it" — silently misses 21 reports, including the FIVE
2026-12-28 reports that drove the P324/P325 remediations themselves.
`scripts/build_audit_index.py`'s PLAN_MAP hardcodes only the dates
through 2026-12-22, so a plain re-run would emit the 87 rows but leave
every post-12-22 row's "Consumed by" cell EMPTY (the "predates the
plan-map records" convention would mislabel waves the worklog itself
records).

**Fix (the builder's own documented re-run, plus the two coherence
guards):**
- `scripts/build_audit_index.py` — PLAN_MAP gains the four new date
  families (12-23 → P294–P297, 12-26 → P306–P310, 12-27 → P311–P318,
  12-28 → P319–P326, each naming the consuming plan family per the
  worklog's own records); the header's "last re-pinned" line
  re-aimed at P327/2026-12-29;
- the index regenerated (66 → 87 rows);
- the RED-first standing truth gate
  `tests/security/test_audit_index_truth_p327.py`: (a) the index's
  own count line equals the number of report files the docs/ glob
  finds (the consolidation artifacts — the three
  `2026-12-23_consolidated*` files the builder's regex already skips —
  excluded from the glob exactly as the builder excludes them);
  (b) every report file's date+seq pair has a row (and every row maps
  a file); (c) the "last re-pinned" line carries P327. RED on the
  stale 66-row index before the rebuild, GREEN after.

### B (MEDIUM — this session's fresh-eyes find 2: the file hook's duplicate-feedback residual — the two in-dialog refusal codes that still fire the generic toast)

Validated at source: `useFileGSTReturn`'s hook-level `onError` skips
exactly the two MFA codes (`mfa_step_up_required` the P175 row,
`mfa_enrolment_required` the P177 row — both with the doctrine comment
"never a failure toast firing alongside it") but the filing
confirmation dialog's OWN typed refusal codes are NOT in the skip list:
- `residual_input_tax_unacknowledged` (the P326/L-3 typed 400 — the
  in-dialog residual alert + the dialog-stays-open posture is the
  whole point of the P326 wave; the belt-and-braces server lane at
  `reports-client.tsx:1542`);
- `reviewer_filer_same` (the P154 typed 400 — the in-dialog
  segregation disclosure at `reports-client.tsx:1552`, whose own test
  header says "instead of the generic failure toast").

On a real round trip (the server-side race — a stale detail cache on
the zero-basis state, or the reviewer==filer state which is not rare:
every single-member org that reviews its own figures then files),
TanStack fires the hook-level `onError` AND the mutate-callsite
`onError` — the filer gets the generic "Filing failed" toast carrying
the full ~50-word refusal message ALONGSIDE the in-dialog alert
rendering the same remedy. The P175/P177 duplicate-feedback doctrine
polices exactly this class on this very hook (the MFA codes are already
skipped); the P154/P326 rows were simply never added to the skip list.
The dialog-level tests mock the hook entirely (the mock's `mutate`
captures the callsite handler), so the duplicate was invisible to the
family — the hook-level rows are the missing pin.

**Fix (the P175/P177 skip-list convention extended to the filing
dialog's own refusal codes):**
- `useFileGSTReturn`'s `onError` gains the two skips:
  `residual_input_tax_unacknowledged` (the P326 in-dialog residual
  alert IS the feedback) and `reviewer_filer_same` (the P154 in-dialog
  segregation disclosure IS the feedback);
- the RED-first vitest rows (the P175/P177 test idiom in
  `hooks/__tests__/use-reports.test.tsx` — mutate → isError → the toast
  NOT called with "Filing failed") for both codes before the edit.

### The standing riders

The corpus re-pin (the manifest P327/session_659 — the counts move by
the wave's own families: backend +3 the audit-index truth gate,
vitest +2 the duplicate-feedback rows); the CHANGELOG 3.148.0 + the
version cells (AGENTS/PAD 3.148.0, ledgersg_SKILL 2.101.0, CLAUDE
2.211.0) + the API guide's P327 addendum (THE API-VISIBLE change:
none — the skip is web-tier feedback routing, the file endpoint's
contract unchanged; the p207 window measured in-step) + the poster's
P327 family; the 4 P327 screenshots under `docs/screenshots/`; the
`.env.example` zero-drift sweep; the DEPLOYMENT lane (§13 carries no
new applier — no schema rung this wave; §7's expected-output comment +
§9's vitest line re-aimed); the docker/ z-sandbox family's wave-label
refresh; the dev-sandbox skill's P327 lessons; the worklog + this
plan's own closure; the commit + the SSH-wrapper push to main.

## §2 Execution order

1. **Wave A (the audit-index closure)** — RED gate first (the truth
   family fails on the 66-row stale index), then the PLAN_MAP dates +
   the regeneration + the header line.
2. **Wave B (the duplicate-feedback skip)** — RED vitest rows (the
   two toast-not-called rows fail on the current hook), then the two
   skips in `useFileGSTReturn`'s onError.
3. **The gates** — the full pytest definitive run (the canonical bare
   invocation, the PATH/psql knob carried for the drill family), the
   vitest full suite (FOREGROUND — the OOM lesson), tsc + eslint,
   ruff ×3, the mypy ratchets, the e2e full runner (the canonical
   `test:e2e:full`, the mobile-nav proof riding inside — the 93rd
   consecutive), the populated-upgrade drill (PARITY), the
   `env_example_sweep.py` zero-drift run, `npm audit`.
4. **The riders** — the screenshots (the dev server live: the login,
   the dashboard, the reports/F5 surface, the mobile-nav open), the
   docs (the API guide's addendum + the poster's P327 family + the
   README/AGENTS/CLAUDE/PAD count cells + the docker-family wave
   labels + the dev-sandbox skill's lessons), the worklog entry, the
   CHANGELOG row, the manifest, the session_659 log, the commit, the
   SSH-wrapper push.

## §3 Standing rows (unchanged)

- z-mirror 镜像重建 — owner-side; act only on feedback.
- Django 6.1 — the standing skip (the user's instruction).
- C-01/C-02/C-03/H-01 — owner-side/deployment-side (the intentionally
  dev/demo mirror posture per the user's instruction; the git-history
  credential incident + the restore runbook rehearsal are owner-side
  containment actions).
- H-02/H-03 (InvoiceNow transaction-date seam + the mandate cohort/
  exclusion taxonomy) — registered for their own waves (tax-advice
  dependent).
- M-6 (branch protection) — owner-side (GitHub settings).
- L-06 pillow (CVE-2026-137940) — the fix release still not shipped
  (PyPI latest stays 13.0.0, re-verified this session); upgrade when
  13.1.0 ships.
- The hooks-tier coverage pin — never lowered.
- L-5 (demo-password claim) — rejected as not-reproducing at P324;
  unchanged.
