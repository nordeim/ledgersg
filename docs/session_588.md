# Session 588 — P291: the report's own coherence — the shared stamper's typed exit + the one-report-one-verdict doctrine

> The plan: `docs/REMEDIATION_PLAN_2026-12-22_P291.md`. The input:
> the standing self-audit mandate re-run over the P290 changeset
> (commit `ea3d5c60` — the read's own honesty wave), audited
> twice (a fresh-eyes subagent pass over each family + a personal
> source verification of every Medium/Low before planning — the
> Medium and all four Lows confirmed at source line by line).
> **1 Medium, 4 Low, 11 Info — zero Critical, zero High** (the
> P290 core held: the except-split audited clean at all three call
> sites, the liveness doctrine calibrated at one constant, the
> ValidationError pass-through structurally safe by AST-verified
> per-row catch, the preflight parity complete, the health probe's
> dynamic derivation true). No new audit-report batch landed (the
> six 2026-12-21 reports stay the baseline, 66 in
> `docs/AUDIT_INDEX.md`). Every row re-validated at HEAD
> `2e00c07c` before planning.

## The environment + the mobile-nav proof (pre-wave)

The sandbox survived: PG 17 (both DBs at v1.2.99, census 48/158 —
the 47-tables-plus-one-view shape), Redis, the backend (:8000,
healthy) and the web dev server (:3000) all live. The **56th
consecutive** mobile-nav no-Tailwind-v4-bug proof executed
pre-wave: the 17/17 probe (`scripts/mobile-nav-audit.js`) + the
live drawer contract (`transition-property: transform, translate,
visibility`, 9 links in the open drawer at 375×812 — minted
through the API's register→confirm→login chain with the canonical
`=3D` normalisation).

## The self-audit's finds (the P290 wave's own seams)

1. **MEDIUM — the shared stamper's typed exit (G-1)**: the
   malformed-version typed guard had landed in
   `apply_p288_rung.py` only — `_stamp_schema_rung.py`'s
   `_ordered_history_gate` (the single writer EVERY apply script
   imports: p258…p286, ten-plus scripts + the standalone
   re-stamp) still crashed a raw `ValueError` on a malformed
   ledger row through `max(existing, key=_version_tuple)` — the
   exact untyped-traceback-on-a-statutory-record class P290/D3
   claimed to close.
2. **LOW — one report, one verdict (F-1)**: a sibling whose age
   sat at the grace boundary (young at the manifest arm's stat at
   T1, aged at the debris walk's re-stat at T2 — the walk's own
   tail) landed in BOTH `in_flight` ("do NOT reclaim it") AND
   `debris` ("reclaim by hand") in ONE report; the B4 dedup
   collapsed duplicates within `in_flight` only.
3. **LOW (the adjacent note, pre-P290 but the same family)**: the
   resumable arm's ABSTENTION shapes (the audit-outage errors arm,
   the anchor-less arm) left the sibling surviving BY DOCTRINE
   while the debris walk invited its hand destruction — the row's
   ONLY evidence with the final missing, one report contradicting
   itself.
4. **LOW — the probe-failure's own honesty (G-2, the family
   fix)**: a FAILED namespace probe (returncode ≠ 0) was reported
   as a VERIFIED damaged volume in BOTH the apply gate and the
   stamper's twin — the copy asserted what the probe never
   established (still fail-closed `refused`).
5. **LOW — the health probe's own parity (G-3 + G-4)**: the
   banner derivation read only the FIRST 4096 BYTES while its
   docstring claimed "the identical derivation" (a header past
   the cap answered `'unknown'` — a false-UNHEALTHY on a healthy
   volume), and a non-UTF-8 schema raised an unhandled
   `UnicodeDecodeError` AT IMPORT TIME instead of the documented
   `'unknown'` fallback.
6. **The Info family**: F-2 (the unbounded deferral under mtime
   refresh — documented in the helper's docstring), F-3 (the
   emit-side ValidationError future-drift guard — implemented),
   F-4 (the docstring nits), F-5 (the dry-run NOTICE's layer
   naming — implemented), F-6/G-5/G-8 (verified benign, no
   action), G-6 (the unparseable copy — implemented), G-7 (the
   per-row exit naming — implemented), G-9 (the logout fence's
   falsy gate — implemented), G-10 (the copy-test convention —
   no action).

## The waves (all TDD: 13 RED observed, then GREEN; 5 controls green throughout)

- **Wave A — the stamper's own typed exit (G-1 + G-7)**: the
  mirrored `try/except ValueError → SystemExit` lands in
  `_ordered_history_gate`; BOTH exits (the stamper's new one and
  the apply gate's existing one) iterate per-row and name ONLY
  the offending values — never the whole-ledger `{versions!r}`
  dump. The d3b pin keeps holding; the new pin adds the negative
  assertion (a well-formed sibling row is NOT named).
- **Wave B — one report, one verdict (F-1 + F-1a)**: the
  `spoken_for` set — the manifest arms' in_flight appends PLUS
  the abstention shapes' survivors (the compensating anchor-less
  + outage arms, the resumable anchor-less + OSError + both
  broad-except branches) — suppress the debris walk's naming
  (the earlier verdict wins within one report; the debris list
  carries only what NO arm spoke for). The docstrings tell the
  doctrine's own truth (F-2 + F-4).
- **Wave C — the emit-side doctrine guard + the logout fence
  (F-3 + G-9)**: the `reached_link` discriminator routes an
  emit-side ValidationError (the future-drift shape the
  AuditEventLog contract excludes today — the emit block runs
  BEFORE the flag flips) to the errors arm's no-publish copy,
  never the mismatched arm's false tamper claim; the publish's
  own typed conflicts keep raising to the per-row MISMATCHED arm
  (the control). The logout fence's `if sid and user_id:` aligns
  to `is not None` — the int-0 sid twin writes its
  `SessionRevoke` fence row (P290/D4's "one comparison shape,
  literally everywhere" completes at the last falsy seam).
- **Wave D — the probe-failure's own honesty (G-2, both
  gates)**: the namespace probe's failure arm splits from the
  damaged-volume arm in `apply_p288_rung.py` AND the stamper's
  twin — a failed probe answers its own refusal copy naming the
  stderr ("a failed probe is never permission to classify");
  the count ≥ 1 shape keeps the P285 f3b damaged-volume
  diagnosis (now only ever stated when the probe actually ran).
- **Wave E — the health probe's own parity + the copy tails
  (G-3 + G-4 + G-6 + F-5)**: the whole-file banner read (the
  4096-byte cap goes; the optional `path` parameter is the
  testability seam), `except (OSError, UnicodeDecodeError)` (the
  import-time traceback dies), the unparseable-banner copy names
  the real cause (never the "stale volume" misattribution), and
  the dry-run NOTICE names the layer the operator actually hits
  first (the command's own `--archive-dir` gate; the service's
  RETENTION-PURGE-ARCHIVE is the layer beneath) + the "stays
  green" comment scopes to the dir class.

## The gates (measured, all green)

- **pytest 4978/4978** (4960 + 18; ZERO-SKIP, the canonical
  bare-`pytest` scope) — the first full run's 3 corpus-pin
  stragglers (the poster/plan-name surfaces) triaged in-step by
  the corpus re-pin, the definitive re-run green.
- **vitest 1389/1389** (169 files — no web surface change) ·
  **tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3428/3428** (both
  ratchets hold).
- **schema v1.2.99 HOLDS** (NO rung — every fix is
  service/command/script level; the P287/P290 precedent) ·
  **census 48/158 HOLDS** (both DBs).
- **e2e 86/86** (the canonical full runner, POST-CHANGE against
  the restarted P291 backend).
- The 5-shot p291 screenshot set PIL-verified (login, dashboard,
  reports, mobile-dashboard, mobile-nav-open) with the drawer
  contract probe inside the capture — **the wave's own
  operational find, root-caused once and for all: the capture
  scripts must navigate via `localhost:3000`** (the same-site
  chain the cookie doctrine documents). At `127.0.0.1:3000` the
  SameSite=Lax refresh cookie from the cross-site login XHR is
  never stored, and the cold reload of a protected route (the
  /reports capture — the only full-page goto in the set) bounces
  to `/login?redirect=…`, landing a shot byte-identical to the
  login page (the p289/p290 reshoot class — md5 the pair, don't
  eyeball). The whole set now captures at the localhost origin.

## The corpus re-pin

The manifest (4978/1389/86, badge 6453, P291, session_588) +
README (badge, the standing gate, the P291 Latest Milestone
prepend, the Overall row, the expected-output head) + AGENTS/PAD
(the header status lines, the Test Coverage + Total Passing
rows, the expected-output heads) + CLAUDE (the milestone
prepend) + ledgersg_SKILL.md 2.75.0 + the poster's 9 surfaces +
both docker lines (the runner's expect-lines ×2, docker/README,
the z-summary's expect-lines + manifest rows + the P291 upstream
row + the session pointer, the z-sandbox SKILL's target
sentence) + the hostinger skill's figure rows + DEPLOYMENT (§7
expected, §12 the coherence sentence) + the API guide's P291
Addendum + Last Updated + CHANGELOG 3.113.0 + the dev-sandbox
SKILL's P291 session notes (the capture-origin doctrine, the
boundary-race fixture, the importlib + @dataclass trap) + this
session log + the completion report + the worklog. The
blind-count substitution was followed by the historical-block
restoration pass (the P290 milestone block keeps its OWN counts
— 4960/6435; the live cells alone re-aim).

## The register after P291

The S-L2 residue (a rotation committing after the final re-check
pass; the advisory-lock provable closure) stays REGISTERED — a
design wave the owner can call. The apply-rung family's
pre-flight gate (the p245–p287 siblings) stays REGISTERED —
P291's Waves A/D land the stamper-side typed exit and the
probe-failure honesty WITHIN the family; the family note stays
for the remaining siblings. The recovery-row unique-completes
constraint stays REGISTERED (needs a rung; the duplicate is
benign). The populated-volume rehearsal rides the owner's
z-mirror (NO rung to apply — the volumes stay at v1.2.99). The
tax-owner ruling family, FIN-01 netting, OPS-01 pagination, the
bounded-batch row, and the BCRS component disclosure stay
REGISTERED. The SB-I info family stays REGISTERED as
invariants. The dev-mirror posture family stays
ignored-by-design; z-mirror stays the owner's; Django 6.1 stays
skipped.
