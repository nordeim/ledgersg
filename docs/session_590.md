# Session 590 — P292: the verdict's own evidence — the survivor's name + the fence's read-side parity

> The plan: `docs/REMEDIATION_PLAN_2026-12-22_P292.md`. The input:
> the standing self-audit mandate re-run over the P291 changeset
> (commit `eabb24f3` — the report's own coherence wave), audited
> twice (a fresh-eyes subagent pass over each family + a personal
> source verification of every Medium/Low before planning — all
> confirmed at source line by line, and the headline family
> empirically reproduced against the real `verify_archives` walk
> before any code changed). **2 Medium, 4 Low, 2 Info — zero
> Critical, zero High** (the P291 core held: the typed bad-list
> guard exact and deterministic, the probe-failure split correctly
> ordered in both gates, the `reached_link` discriminator with no
> misrouting path in either direction, the dry-run NOTICE copy
> accurate, the health probe's whole-file read/UnicodeDecodeError/
> path-param mechanics clean). No new audit-report batch landed (the
> six 2026-12-21 reports stay the baseline, 66 in
> `docs/AUDIT_INDEX.md`). Every row re-validated at HEAD `1bf6c515`
> before planning.

## The environment + the mobile-nav proof (pre-wave)

The sandbox survived: PG 17 (both DBs at v1.2.99, census 48/158 —
the canonical framework-excluding probe re-verified on both), Redis,
the backend (:8000 — restarted onto the P292 code before the e2e
and the captures) and the web dev server (:3000) all live. The
**57th consecutive** mobile-nav no-Tailwind-v4-bug proof executed
pre-wave: the 17/17 probe (`scripts/mobile-nav-audit.js`) + the live
drawer contract (the aside's own computed
`transition-property: transform, translate, visibility`, 9 links in
the open drawer at 375×812, minted through the API's
register→confirm→login chain). The probe's own re-derivation found
and fixed two latent convention traps: the verify URL is
`verify-email?token=…` (no slash) read from the QUOTED-PRINTABLE
console email output (normalise `=3D` and `=\n` on the WHOLE log
before grepping — a naive grep captures the `3D` prefix into the
token), and the confirm endpoint is `/verify-email/confirm/` (the
bare `/verify-email/` is the RESEND surface). The drawer contract
itself now measures the ASIDE's own computed transition (the
element the translate-x/invisible classes land on) — walking up
from a link stops at the link's own computed `"all"`, the CSS
INITIAL value every element carries when no transition is set, so
the walk-up shape can never distinguish a working drawer from a
bare link.

## The self-audit's finds (the P291 wave's own seams)

1. **MEDIUM — the verdict's own evidence (M-A, empirically
   reproduced)**: the one-report-one-verdict doctrine was
   INCOMPLETE — the arms whose verdict leaves the row's evidence
   ONLY in the staging sibling never spoke for it: the ok-path's
   three sub-arms (the symlinked final, the unreadable final, the
   digest-mismatch final — all `continue` BEFORE
   `_scan_staging_sibling` runs) and the resumable arm's
   publish-conflict path (the `else: raise` left `sibling_match`
   unlinked AND unspoken). The debris walk then named the row's ONLY
   recoverable evidence "a leftover staging file no manifest row
   needs … reclaim by hand" (factually false copy) in the SAME
   report that said "the evidence must BE at the final name" —
   reproduced live: the P291 c2 dangling-squat fixture answered
   `mismatched=[return_X.json]` AND
   `debris=[return_X.json.<uuid>.staging]` in one report.
2. **MEDIUM — the health probe's honest diagnosis (M-B)**: the P291
   G-6 "unparseable banner" detail split was DEAD CODE — `value` is
   the stripped stdout of a `psql -tAc` count probe (a digit
   string), NEVER the literal `"unknown"`; the banner derivation is
   consumed at IMPORT TIME into `P263_APPLY_PATH_STAMP_SQL`, so an
   unparseable banner made the probe answer `"0"` and the operator
   still read "a stale volume — reinit or re-run the schema" — the
   exact misattribution the P291 wave claimed to kill.
3. **LOW — the survivor's visibility (L-C)**: for the abstention
   shapes, the suppressed sibling was named NOWHERE in the printed
   report (the errors arm names only the target, `in_flight` does
   not carry it, `debris` is suppressed) — the operator had to
   infer the file exists and find it by listing the directory.
4. **LOW — the stamper's own argv seam (L-A)**: the operator-supplied
   `--rung-version` (and the header read's bare `assert`) answered
   raw ValueError/AssertionError tracebacks on a statutory record —
   the exact untyped-traceback class the P291/A1 ledger-row guard
   closes, at the seam all 18 apply scripts share.
5. **LOW — the fence's read-side parity (L-B)**: the P291/C2 logout
   fence rows were DEAD ON ARRIVAL for the very twins they were
   written for — the rotation's fence READ (`if sid:`), the
   successor's sid PROPAGATION (`if sid:`), the replay sweep's
   fence WRITE (`if not sid or not user_id: return 0`), and the
   sessions console's lineage marker (`bool(sid and …)`) all still
   gated on falsy: a presented refresh token with `sid=0`/`sid=""`
   got its fence row written at logout but the rotation NEVER read
   it (the resurrection check skipped — the security gap), the
   sweep never wrote its twin, the console showed
   `lineage_revoked: false`.
6. **The Info family**: L-4 (the P291 `test_e4` source-grep
   certified copy presence, not behavior — masking M-B), Info-1
   (the apply-gate's probe-failure copy says "the stamp is refused"
   where the DDL apply is what is refused), Info-2 (four untested
   `spoken_for` sites — the compensating anchor-less/outage, the
   publish OSError, the reached_link generic — all verified correct
   by reading, now pinned).

## The waves (all TDD: 14 RED observed, then GREEN; 4 controls green throughout)

- **Wave A — the verdict's own evidence + the survivor's name
  (M-A + L-C + Info-2)**: every arm whose verdict leaves the row's
  evidence in the staging sibling scans for the digest-good
  sibling (`_scan_staging_sibling`) before its `continue`/`raise`
  and speaks for it; the NEW `survivors` report key (the
  `total=False` TypedDict's additive field) names every kept file
  — the abstention arms' survivors AND the evidence siblings the
  mismatched/errors sub-arms scanned for; the command prints the
  SURVIVOR line + the summary count. The genuinely unattributed
  aged staging file KEEPS its debris verdict (the control), and
  the publish-conflict KEEPS its MISMATCHED verdict on the target
  (the control) — only the debris invitation for the evidence
  dies.
- **Wave B — the health probe's honest diagnosis (M-B + L-4)**: the
  failure branch consults a FRESH `_schema_banner_version()`
  derivation for the banner-derived probe's count-mismatch shape —
  "the schema banner version is unparseable — the probe targeted
  'unknown' and no such rung row exists; fix the schema file, not
  the volume"; every other failure shape keeps the stale-volume
  copy. The behavioral test (a monkeypatched banner + a per-SQL
  stubbed probe runner — the naive one-shape stub fails at the
  FIRST probe, never reaching the banner probe) makes the claim
  real; the P291 source pin stays green untouched.
- **Wave C — the stamper's own argv seam (L-A)**: the typed refusal
  lands at `_ordered_history_gate`'s function boundary (naming the
  offending value, `from None`) — every caller covered (main's
  argv read, the apply family's 18 subprocess invocations, direct
  calls); `_header_version`'s bare assert converts to the same
  typed SystemExit family.
- **Wave D — the fence's read-side parity (L-B)**: all four falsy
  seams align to `is not None` — the rotation's fence read now
  consults the fence row the logout wrote for the falsy twins
  (the resurrection is refused, `refresh_revoked`); the successor
  carries a presented falsy sid (the lineage chain never silently
  dies); the sweep writes its fence-row twin; the console's
  lineage marker shows the revoked lineage. A MISSING sid (the
  key absent) keeps the stock semantics (the control).
- **Wave E — the copy tail (Info-1)**: the apply-gate's
  probe-failure copy names the DDL apply (the stamper's own twin
  keeps "the stamp").

## The gates (measured, all green)

- **pytest 4996/4996** (4978 + 18; ZERO-SKIP, the canonical
  bare-`pytest` scope) — the first full run's 3 corpus-pin
  stragglers (the poster/README surfaces) triaged in-step by the
  corpus re-pin, the definitive re-run green.
- **vitest 1389/1389** (169 files — no web surface change) ·
  **tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3428/3428** (both
  ratchets hold; the product ratchet caught the TypedDict field
  addition's three findings at the boundary — the field, the
  return key, and the `.get` consumer).
- **schema v1.2.99 HOLDS** (NO rung — every fix is
  service/command/script level, the P287/P290/P291 precedent) ·
  **census 48/158 HOLDS** (both DBs, the canonical
  framework-excluding probe).
- **e2e 86/86** (the canonical full runner, POST-CHANGE against
  the restarted P292 backend).
- The 5-shot p292 screenshot set PIL-verified (login, dashboard,
  reports, mobile-dashboard, mobile-nav-open — all five hashes
  unique, non-blank, the reports shot a real reports page at
  54,120B vs the login's 23,193B) with the drawer contract probe
  inside the capture (aside `visibility: visible`,
  `transition-property: transform, translate, visibility`).

## The corpus re-pin

The manifest (4996/1389/86, badge 6471, P292, session_590) +
README (badge, the standing gate, the P292 Latest Milestone
prepend, the Overall row, the Backend Suite row's +18 narrative
prepend, the Test Suites intro, the expected-output head, the
:112 test-count row) + AGENTS/PAD (the header status lines, the
Test Coverage + Total Passing + Backend rows, the expected-output
head) + CLAUDE (the milestone prepend, the Backend row) +
ledgersg_SKILL.md 2.76.0 + the poster's 7 surfaces + both docker
lines (the runner's expect-lines ×2, docker/README, the z-summary's
expect-lines + manifest rows + the session pointer + the P292
upstream row, the z-sandbox SKILL's target sentence) + the
hostinger skill's figure rows (incl. the p110 arithmetic) +
DEPLOYMENT (§7 expected, §12 the verdict's-evidence sentence) +
the API guide's P292 Addendum + Last Updated + CHANGELOG 3.114.0 +
the dev-sandbox SKILL's P292 session notes (the token-extraction
doctrine, the drawer-probe measurement target, the TypedDict
total=False addition, the falsy-sid fixture's iat requirement, the
per-SQL probe stub) + this session log + the completion report +
the worklog. The corpus gates re-ran green (23/23 across the p213/
p228/p84/p159 families).

## The register after P292

The S-L2 residue (the advisory-lock provable closure) stays
REGISTERED — a design wave the owner can call. The apply-rung
family's pre-flight gate (the p245–p287 siblings) stays REGISTERED
— P292's Wave C lands the stamper's OWN argv/header seam the whole
family shares; the family note stays for the remaining siblings'
own gates. The recovery-row unique-completes constraint stays
REGISTERED (needs a rung; the duplicate is benign). The
populated-volume rehearsal rides the owner's z-mirror (NO rung to
apply — the volumes stay at v1.2.99). The tax-owner ruling family,
FIN-01 netting, OPS-01 pagination, the bounded-batch row, and the
BCRS component disclosure stay REGISTERED. The SB-I info family
stays REGISTERED as invariants. The dev-mirror posture family
stays ignored-by-design; z-mirror stays the owner's (act only on
the owner's feedback); Django 6.1 stays skipped per instruction.
