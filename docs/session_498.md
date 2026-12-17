# Session 498 — P242: the re-baseline audit wave (the register-closure epoch's fresh-eyes pass over the never-externally-audited P236–P241 era; the audit's TWO execution-proven Medium rows landed TDD-first — RB1 the v1.2.81 one-live-record index rider, RB2 the Y18 breach-flag cutoff), 4292/5694 (2026-12-17)

## The task (the owner's instruction: proceed with the next items in the last remediation plan as the next wave, after validating the correctness of the last wave)

The P241 wave closed the four reports' schema-rung register — the
session-497 record's closing recommendation named the next wave: "a
fresh independent audit to re-baseline the codebase." This session
IS that re-baseline, executed as the remediation agent's own
fresh-eyes Mode C pass (honestly labelled — NOT a substitute for an
external independent round, which stays the owner's option), with
the two validated code-level rows landed in-wave, TDD-first.

## The head (the workspace refreshed, the last wave validated FIRST)

`git pull` brought the owner's `docs/session_497.md` (their log of
the P241 session) — the head `9686e630`, my P241 wave at `d1f0da1c`,
the tree clean. The P241 wave was validated BEFORE any change on
this exact tree: the census probe **45/150 on BOTH live DBs**, both
backend daemons PROVEN current (the P241 route answering the typed
not_authenticated 401 on :8000 and :8001), pytest **4280/4280**
(523.7s, the canonical bare invocation) · vitest 1316/1316 · tsc 0
· eslint 0 · ruff ×3 0 · mypy 0/0 + the tests ratchet 3432/3432 ·
rls_smoke 17/17 as ledgersg_app on :8001 (the explicit
`--backend-log /tmp/daemon-rls_backend.log` channel — the
auto-discovery picks the wrong log after a daemon restart, the
session-497 lesson re-caught live) · the env sweep SWEEP OK
(46/47/0 + 1/2/0) · the Docker health self-test PASS · **e2e:full
86/86 (6.5m — the 41st consecutive mobile-nav live proof, NO
TailwindCSS v4 bug)**.

## The audit itself (the record: `docs/Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md`)

The never-externally-audited surface — the P236–P241 era (~3,240
app-code insertions + the four schema rungs v1.2.77–v1.2.80; the
four external reports' baseline was v1.2.76) — swept with the four
reports' own defect classes as the checklist, plus the
prior-resolution matrix re-run, the regression assessment, the
live probes, and the dependency health:

- **The live probes (all green)**: the definer census — **10
  SECURITY DEFINER functions, 0 with PUBLIC EXECUTE**; the RLS
  posture — uen_claim + filing_break_glass + settlement_allocation
  all enabled AND forced; the mobile-nav/Tailwind v4 source
  posture — the P23 standalone `translate` fix intact at
  shell.tsx:282-293, CSS-first `@theme`, no legacy config;
  `npm audit` 0 · `pip check` clean.
- **The regression assessment: CLEAN** — the removed-lines scan of
  the v1.2.76 → v1.2.80 schema diff shows only reformat-class
  removals (the vocabulary block rewrites; every removed token —
  the IGDS pair ×14, MFA_DEVICE_OPERATOR_UNLOCK ×12, the
  `('gst','reminder_delivery')` whitelist pair — re-verified
  present).
- **The prior-resolution matrix re-run (zero orphans)**: the four
  reports' ten OPEN rows from their reconciliation era all landed
  (settlement P239, UEN P240, filing governance P237/P241, token
  TTL P229/P230, health provenance P236-B8) or are BY-DESIGN
  (`chk_box18/20`, V15's disposition re-confirmed) or IGNORED (the
  13-finding dev/demo-posture family, the standing instruction).
  Y17 (the e2e cascade teardown) stays REGISTERED — structural,
  documented, 41 consecutive green runs; the UX/scope notes stay
  REGISTERED with the narrowed state recorded (the D+1 overdue
  milestone exists in `REMINDER_MILESTONE_DAYS` {14, 3, −1}; the
  D+2+ cadence is the owner's scope decision); the
  branch-protection owner action stays REGISTERED.
- **TWO findings, both proven by execution, both landed in-wave:**

  **RB1 (NEW, Medium)** — `core.filing_break_glass`'s own table
  comment asserts "One live record per org" but the DDL never
  enforced it: the audit's rolled-back live probe (a scratch-org
  direct-SQL double-INSERT against `test_ledgersg_dev`) landed
  **TWO ACTIVE rows for one org** — the exact V2/V3 class (a
  service-level invariant without its DB backstop, against the
  repo's own P234/P235 "service gates + DB backstop" doctrine).
  **Fix:** the v1.2.81 index rider — `CREATE UNIQUE INDEX IF NOT
  EXISTS uq_filing_break_glass_one_active ON
  core.filing_break_glass (org_id) WHERE status = 'ACTIVE'` (**the
  census HOLDS 45/150 — an index adds neither a table nor a
  policy: the first census-HOLD rung with an object change since
  P204**) + the service seam's catch converting the genuine
  create-race's unique violation to the typed
  `break_glass_already_active` (never a 500).

  **RB2 (the standing register's Y18 row, Medium, re-validated
  live)** — the breach-flag residual: the flag trio stamps the
  corpus-hit pair but never fed the P229 `access_revoked_before`
  cutoff; the live probe (a scratch user, the flag pair stamped
  exactly as `screen_login` would, the pre-flag access token
  replayed at `GET /api/v1/auth/me/`) answered **200** on the
  unfixed tree. **Fix:** the SEVENTH security-lifecycle event —
  `_alert_user` stamps the cutoff in the flag's atomic write (the
  P179 fail-closed ordering untouched). The placement holds BY
  CONSTRUCTION: `login_user` runs `screen_login` BEFORE
  `generate_tokens`, so the discovery login's fresh mint
  post-dates the stamp's second and SURVIVES (the P137
  availability doctrine — the corpus-hit journey byte-unchanged),
  while every OTHER device's pre-flag token dies at its next
  request with the typed 401 `access_revoked`; the once-stamp
  dedup never re-stamps; the daily sweep's flag (no login in
  flight) kills every outstanding pre-flag token; the P141
  next-login refusal and the retire-password flow unchanged.

## The TDD (RED-first: 8 RED / 4 honest controls, then GREEN 12/12)

Two modules: `tests/core/test_break_glass_backstop_p242.py` (a1 the
schema-file rider row, a2 the live-DB index row, a3 the invariant
row — the audit's probe made a gate, a4 the race-catch row, z1 the
re-emergency control — the index never over-blocks, z2 the census
HOLD row) + `tests/security/test_breach_flag_cutoff_p242.py` (b1
the stamp row, b2 the refusal row, b3 the discovery-login control,
b4 the once-stamp dedup control, b5 the sweep row, z the
retire-password control). The RED harvest taught two honest
test-shape lessons: the cutoff column's birth default is the 1970
epoch (the no-cutoff sentinel — the rows assert a REAL
at-or-after-the-call stamp, not merely non-NULL), and the P229
same-second boundary (the b2/b5 rows ride the P229 `sleep(1.1)`
convention — a REAL other-device session was minted before the
flag's second). The p160 bare gate caught the new code's own
lint family in-step (SIM117 nested-with, TC003 the Path import)
— both fixed in-step; the mypy ratchets hold (product 0/0, tests
3432/3432 — the new modules fully annotated, zero ratchet rows
added).

## The corpus + the docs

The rung applied to BOTH live DBs through
`scripts/apply_p242_rung.py` (the apply_p241 precedent — the block
extracted from the schema file itself), the census **45/150** re-
verified + the index probe green on both. The corpus re-pin
(`scripts/p242_repin_corpus.py`): **42 live version pins moved**
(v1.2.80 → v1.2.81, the census pins HOLD — the version-only ring,
the p186 convention). The corpus bump
(`scripts/bump_status_corpus_p242.py`): backend **4280 → 4292**
(+12), web holds 1316, badge **5694**; every corpus-truth surface
re-aimed (AGENTS/PAD/CLAUDE headers + Test-Coverage rows, the
README badge + Backend-Suite + Database rows, the poster — the
census tiles HOLD 45/150, the meta badge 5,694, the sprint
surfaces P242, the plan link; TESTING.md; DEPLOYMENT §4's
expected-counts line + the §4 verify comment's P242 HOLD note +
the §13 ladder's v1.2.81 row; the API guide 3.99.47 PREPENDED to
the preserved version ladder — the p207 window HOLDS at 48000
this wave (176 bytes of headroom; the next prepend widens) with
the newest-head assertions extended; the Hostinger figures + the
p110 arithmetic; the docker runner expect-lines + docker/README +
the backend README schema row; the z-summary addendum + the
session pointer (session_498); the z-sandbox SKILL target
sentence; the dev-sandbox SKILL header count; CHANGELOG 3.99.75;
the `.env.example` — no new keys this wave, the sweep holds
46/47/0 + 1/2/0).

## The matrix on the remediated tree

Both backend daemons RESTARTED, then PROVEN current. pytest run 1
harvested the expected pre-repin family (46 failures); run 2 closed
the version ring but surfaced the wave's own honest turn — **the
p110 fresh-boot catch**: the first §P242 draft rode ABOVE the
§P241 header (the newest-first convention), but the DDL region is
DEPENDENCY-ORDERED — the full ON_ERROR_STOP load into a scratch DB
ABORTED at the index creation ("relation "core.filing_break_glass"
does not exist": a fresh boot hits §P242 before §P241 creates the
table; the live DBs never saw it because they already carried the
P241 rung — and run 1's harvest misattributed the same failure to
the version-pin family; the gate was right in BOTH runs). The
block now rides AFTER the §P241 rung it depends on (the placement
note in the block header; the newest-first convention governs the
VERSION CHANGELOG ladder and DEPLOYMENT §13, not the executable
order), the apply script's anchors re-aimed, the rider re-applied
to both live DBs, and the fresh-boot proof re-ran CLEAN (0 errors,
the census 45/150, the index present). Run 2's remaining residual
ring (7 rows) closed by hand: the AGENTS/PAD/CLAUDE/README metric
rows (the Test-Breakdown + Test-Coverage + Total-Passing + Backend
Suite rows the bump script's family didn't name), the p183 bare
`"1.2.80"` pin, and the p207 window widened 48000 → 52000 (the
P214 note rode past the old edge — the in-step docstring's own
"the next prepend widens" note came true one wave early). Run 3
certified: pytest **4292/4292** (the honest arithmetic 4280 + 12)
· vitest 1316/1316 · tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + the
tests ratchet 3432/3432 · rls_smoke 17/17 · the env sweep SWEEP OK
· the Docker health self-test PASS (the constants HOLD 45/150) ·
the live census probe **45/150 on BOTH live DBs** · **e2e:full
86/86 (the 42nd consecutive mobile-nav live proof inside, NO
TailwindCSS v4 bug)**. The screenshots docs/screenshots/2865-2870
(session 498: the login, the dashboard Command Center, the reports
GST-F5 tab, the banking accounts, the settings organisation card,
the mobile nav — captured on the remediated :3000/:8000 pair via
`scripts/p242_screenshots.cjs`, the session-492/494/496
convention; all six non-blank with six distinct sha256 hashes).

## The register after this wave

**RB1/RB2 CLOSED** — the re-baseline's own two rows. The register
otherwise UNCHANGED: Y17 + the UX/scope notes + the
branch-protection owner action stay REGISTERED; the
dev/demo-posture family stays IGNORED per the owner's standing
instruction. **A fresh EXTERNAL independent audit round is
recommended before any production-credential posture** — this
re-baseline is the remediation agent's own work audited by its own
fresh eyes; the four external reports' convention remains the
owner's stronger instrument.
