# Session 592 — P293: the seam's own completeness — the argv's dangling flag + the fence's own evidence

> The plan: `docs/REMEDIATION_PLAN_2026-12-22_P293.md`. The input:
> the standing self-audit mandate re-run over the P292 changeset
> (commit `84fdac8a` — the verdict's own evidence wave), audited
> twice (a fresh-eyes subagent pass over each family [survivors,
> health-probe/stamper/copy, fence] + a personal source
> verification of every Medium/Low before planning — all confirmed
> at source line by line, and the headline finds empirically
> reproduced: the dangling-argv IndexError twice, the non-canonical
> version shapes through the real guard, the twin-sibling debris
> split against the real walk, the falsy-user_id/long-sid crash
> shapes against the real sweep). **3 Medium, 9 Low, 8 Info — zero
> Critical, zero High** (the P292 core held: every evidence sibling
> spoken for and named, the fresh banner derivation real and
> behavioral, the guard-before-every-use ordering correct at
> source, the fence's int/str key parity clean at every DB
> boundary, the missing-sid stock semantics preserved, no new
> resurrection path — the alignment strictly tightened). No new
> audit-report batch landed (the six 2026-12-21 reports stay the
> baseline, 66 in `docs/AUDIT_INDEX.md`). Every row re-validated at
> HEAD `991f27b8` before planning.

## The environment + the mobile-nav proof (pre-wave)

The sandbox survived: PG 17 (both DBs at v1.2.99, census 48/158 —
the canonical framework-excluding probe re-verified on both), Redis,
the backend (:8000 — restarted onto the P293 code before the e2e
and the captures) and the web dev server (:3000) all live. The
**58th consecutive** mobile-nav no-Tailwind-v4-bug proof executed
pre-wave: the 17/17 probe (`scripts/mobile-nav-audit.js`) + the
live drawer contract (the aside's own computed
`transition-property: transform, translate, visibility`, 9 links in
the open drawer at 375×812, through the demo login at the localhost
origin — the P291 capture-origin doctrine and the P292
measurement-target doctrine re-used verbatim).

## The self-audit's finds (the P292 wave's own seams)

1. **MEDIUM — the argv seam's own completeness (M-A, reproduced
   twice)**: the P292/C comment "the argv/header read needs no
   guard of its own" was TRUE for malformed values but FALSE for a
   truncated command line — `sys.argv.index("--rung-version") + 1`
   (and the `--applied-by` twin) answered a RAW IndexError
   traceback on a statutory record, the exact untyped-traceback
   class the wave claimed closed.
2. **MEDIUM — the fence family's own evidence (M-B + M-C)**: the
   sweep's fence-write test (`test_d2`) asserted only the blacklist
   count — a regression dropping the `SessionRevoke.get_or_create`
   passed; and the successor-propagation seam (P292/D3, "a
   presented lineage stays presented") had ZERO positive coverage —
   no test rotates a falsy-sid token and asserts the successor
   carries the sid, and no chain test.
3. **MEDIUM-adjacent Low family (L-A, reproduced)**: the guard's
   "expected the N.N.N triplet" message was never ENFORCED —
   `1.2.99.1` (4-part) compared GREATER than the current rung and
   was stampable; `1.2`, `-1.2.99`, `' 1. 2. 99'`, `1_0.2.99`,
   `+1.2.99`, `١.٢.٩٩`, `1.02.99` all passed the int-parse-only
   guard.
4. **LOW — the fence writes' crash shapes (L-E, reproduced)**: a
   signature-valid `user_id=""` payload reached the DB at the sweep
   and answered an unhandled ValidationError 500; a sid whose
   `str()` exceeded VARCHAR(64) answered DataError 500 at the sweep
   AND the logout writer.
5. **LOW — the int-sid successor's undeclared tightening (L-F)**:
   the successor now propagates the RAW int sid, and the access
   layer's `isinstance(str)` fail-closed refuses it at the resource
   layer regardless of any fence row — pre-P292 the falsy gate
   DROPPED the sid and the successor worked.
6. **LOW — the survivor's own name (L-D + L-I + L-C)**: the
   SURVIVOR line printed a BARE BASENAME while every other arm
   prints full paths (a multi-volume archive forced a volume
   guess); a digest-good TWIN sibling of a named survivor (a
   retry's byte-identical leftover — reproduced: `survivors=[s1]`,
   `debris=[s2]` in one report) landed in debris; and 2 of the 4
   promised Info-2 pins (the compensating emit-outage survivor, the
   broad-except reached_link survivor) plus the dedupe and the
   command's SURVIVOR line were never tested.
7. **LOW — the probe's own honesty (L-G + L-H)**: a FAILED probe
   (code ≠ 0) was reported as "a stale volume — reinit or re-run
   the schema" — the P291 G-2 doctrine landed in BOTH rung gates
   but never the health probe family; and `sql is
   P263_APPLY_PATH_STAMP_SQL` degraded silently under refactor.
8. **LOW — the unpinned copy (L-B)**: the apply gate's "the DDL
   apply is refused" copy (P292/E1) shipped unpinned — the plan's
   promised e1 test never existed.

## The waves (all TDD: 14 RED observed, then GREEN; 9 controls green throughout)

- **Wave A — the argv seam's own completeness (M-A + L-A)**: the
  `_argv_value` helper answers the typed refusal naming the flag
  for a DANGLING `--rung-version`/`--applied-by` (the IndexError
  class dies at the seam); the canonical-triplet enforcement
  (`_is_canonical_triplet`: exactly three plain ASCII integer
  parts, no leading zeros unless the part is "0") makes the
  refusal's message TRUE — the apply family's 18 literals and the
  regex-validated header read pass untouched. The a-series drives
  the argv seam END-TO-END through real subprocess (the typed exit,
  no traceback).
- **Wave B — the fence family's own evidence + hardening (M-B +
  M-C + L-E + L-F)**: the d2 test asserts the fence ROW (sid "0",
  reason REPLAY); the propagation chain is pinned (sid=0 rotates →
  the successor carries the sid → the fence row lands → the
  successor's own rotation refuses `refresh_revoked`); the
  `_canonical_uuid` round-trip check + `_fence_sid_is_rowable`
  lawful-claim gates skip honestly at both writers (an unusable
  user_id → return 0 — the replay still refused by the caller; an
  over-long sid → the fence row skipped, the outstanding sweep
  still blacklists — more revocation, never less; the logout's
  blacklist untouched; NEVER truncated — a lineage key is never
  mangled); the int-sid successor's resource-layer fate is DECLARED
  and pinned (the isinstance fail-closed IS the doctrine).
- **Wave C — the survivor's own name (L-C + L-D + L-I)**: every
  `survivors` entry carries the FULL PATH (the scope the other arms
  print; the P292 a-series re-aimed to the strictly-stronger
  full-path membership); the debris walk's `_evidence_twin_of`
  check makes an AGED leftover that shares a named survivor's
  final-name prefix AND re-derives to the SAME digest ride the
  survivor verdict (a different-digest leftover keeps debris — the
  never-chase doctrine stands); the two unpinned sites, the dedupe,
  and the command's SURVIVOR line + summary count gain their pins;
  the copy acknowledges the anchor-less shape and the summary line
  reads the key directly.
- **Wave D — the probe's own honesty (L-G + L-H)**: the failure
  branch splits on code ≠ 0 FIRST (the probe-failure copy names the
  real cause — never "a stale volume"), the healthy-banner
  count-mismatch keeps the stale-volume copy, the unparseable-banner
  diagnosis stands, and the identity comparison becomes `==`.
- **Wave E — the copy's own pin (L-B)**: the apply gate's
  DDL-apply copy pinned behaviorally (the P291 d1 connection-refused
  fixture shape).

## The gates (measured, all green)

- **pytest 5019/5019** (4996 + 23; ZERO-SKIP, the canonical
  bare-`pytest` scope; the first full run's 5 corpus-pin stragglers
  [the lint pair + the poster family] triaged in-step — the SIM102
  compound-condition fold + the import-order fix + the poster
  re-pin — the definitive re-run green).
- **vitest 1389/1389** (169 files — no web surface change) ·
  **tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3428/3428** (both
  ratchets hold; the product ratchet caught the FK-lookup type at
  the `user_key` seam — the helper returns the UUID OBJECT, never
  the string).
- **schema v1.2.99 HOLDS** (NO rung — every fix is
  service/command/script level, the P287–P292 precedent) ·
  **census 48/158 HOLDS** (both DBs, the canonical
  framework-excluding probe).
- **e2e 86/86** (the canonical full runner `npm run
  test:e2e:full` — POST-CHANGE against the restarted P293 backend;
  the plain `E2E_API_URL=… npx playwright test` invocation fails
  every gated spec with "E2E_DEMO_EMAIL is not set" — the
  credentials-minting runner is the canonical form, the lesson
  pinned in the dev-sandbox SKILL notes).
- The 5-shot p293 screenshot set PIL-verified (login, dashboard,
  reports, mobile-dashboard, mobile-nav-open — all five hashes
  unique, non-blank, the reports shot a real reports page) with the
  drawer contract probe inside the capture (aside `visibility:
  visible`, `transition-property: transform, translate, visibility`).

## The corpus re-pin

The manifest (5019/1389/86, badge 6494, P293, session_592) +
README (badge, the standing gate, the P293 Latest Milestone
prepend, the Overall row, the Backend Suite row's +23 narrative
prepend, the expected-output head, the Backend component row, the
footer's version cell) + AGENTS/PAD (the header status lines, the
Test Coverage + Total Passing + Backend rows, the expected-output
heads, the Version cells 3.115.0) + CLAUDE (the milestone prepend,
the Backend row) + ledgersg_SKILL.md 2.77.0 + the poster's 8
surfaces (incl. the stat-note's backend figure + the register-line
label) + both docker lines (the runner's expect-lines ×2,
docker/README, the z-summary's expect-lines + manifest rows + the
session pointer + the P293 upstream row, the z-sandbox SKILL's
target sentence + the brief-chain relabel) + the hostinger skill's
figure rows (incl. the p110 arithmetic 4706+1) + DEPLOYMENT (§7
expected, §12 the full-path + twin sentence) + the API guide's P293
Addendum + Last Updated + CHANGELOG 3.115.0 + TESTING.md's
manifest-pinned tail count + the dev-sandbox SKILL's P293 session
notes (the canonical census-probe shape, the argv-seam test class,
the round-trip UUID check, the sweep-test evidence doctrine, the
e2e:full runner lesson, the twin-sibling fixture, the SIM102 fold)
+ this session log + the completion report + the worklog. The
corpus gates re-ran green (56/56 across the p213/p228/p233/p159/
p216/p214 families).

## The register after P293

The S-L2 residue (the advisory-lock provable closure) stays
REGISTERED — a design wave the owner can call. The apply-rung
family's pre-flight gate (the p245–p287 siblings) stays REGISTERED
— P293's Wave A lands the argv/triplet seam the whole family
shares at the stamper; the family note now carries the rc==3 fatal
trio (p244/p249/p251 — the older apply scripts treat the
already-ahead no-op as fatal, fail-closed and benign). The
recovery-row unique-completes constraint stays REGISTERED (needs a
rung; the duplicate is benign). NEW REGISTERED rows: the step-up
family's sid alignment (`mfa_service.py:1027` + 
`webauthn_service.py:858` — truthiness gates, fail-closed
direction, outside the fence family) and the cross-user logout RLS
shape (pre-existing since P291, fail-loud). The populated-volume
rehearsal rides the owner's z-mirror (NO rung to apply — the
volumes stay at v1.2.99). The tax-owner ruling family, FIN-01
netting, OPS-01 pagination, the bounded-batch row, and the BCRS
component disclosure stay REGISTERED. The SB-I info family stays
REGISTERED as invariants. The dev-mirror posture family stays
ignored-by-design; z-mirror stays the owner's (act only on the
owner's feedback); Django 6.1 stays skipped per instruction.
