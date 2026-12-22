# P291 Completion Report — session 588: the report's own coherence (the shared stamper's typed exit + the one-report-one-verdict doctrine)

> **Status: DELIVERED.** Commit: this wave's commit on `main`.
> Plan: `docs/REMEDIATION_PLAN_2026-12-22_P291.md`. Inputs: the
> standing self-audit mandate re-run over the P290 changeset
> (which found a Medium in the rung family's shared stamper and
> the report-coherence Lows in the verify walk), audited twice
> (a fresh-eyes subagent pass over each family + a personal
> source verification of every Medium/Low before planning — all
> confirmed at source line by line). Every row re-validated at
> HEAD `2e00c07c` before planning. All gates green and measured.

## What was delivered

### Wave A — the stamper's own typed exit (G-1, the Medium + G-7)

| The pre-P291 failure | The P291 answer |
| --- | --- |
| the malformed-version typed guard lived in `apply_p288_rung.py` only — `_stamp_schema_rung.py`'s `_ordered_history_gate` (the single writer EVERY apply script imports: the ten-plus p258…p286 scripts + the standalone re-stamp) still crashed a raw `ValueError` on a malformed ledger row through `max(existing, key=_version_tuple)` — the exact untyped-traceback-on-a-statutory-record class P290/D3 claimed to close | the mirrored `try/except ValueError → SystemExit` lands in the stamper — and BOTH exits (the stamper's new one + the apply gate's existing one) iterate per-row and name ONLY the offending values (a NULL row prints as an empty line and is dropped above — a NULL can never be ahead); never again the whole-ledger `{versions!r}` dump |

### Wave B — one report, one verdict (F-1 + F-1a)

- **The `spoken_for` set**: a sibling the report ALREADY spoke
  for is never re-named "reclaim by hand" by the debris walk in
  the SAME report. Covered shapes: the compensating/resumable
  young branches' in_flight appends, the resumable arm's
  abstention shapes (the audit-outage errors arm in both
  reached_link branches, the anchor-less arm, the OSError
  post-link arm), and the compensating arm's own anchor-less +
  outage shapes — every arm that promises "the staging sibling
  survives for the next --verify" now speaks for its survivor.
- **The boundary race (F-1)**: a sibling whose age sat at the
  grace boundary (young at the manifest arm's stat, aged at the
  debris walk's re-stat — the walk's own tail) answered BOTH
  "do NOT reclaim it" (IN-FLIGHT) and "reclaim by hand" (DEBRIS)
  in one report — the earlier verdict now wins within one
  report.
- **The abstention shapes (F-1a, pre-P290 but the same family)**:
  the resumable arm's abstention left the row's ONLY evidence
  (the final missing) invited to hand destruction by the same
  report that promised it survival — both abstention arms now
  protect their survivor; the genuinely unattributed aged
  staging file keeps its debris verdict (the control).
- **The docstrings' own truth (F-2 + F-4)**: the helper's
  unbounded-deferral property under mtime refresh (the
  conservative trade, the A7 doctrine's identical property);
  the A7 split named correctly (in-flight/debris, not
  orphan/debris); the unstat-able conservative bin stated
  everywhere the in_flight list is described.

### Wave C — the emit-side doctrine guard + the logout fence (F-3 + G-9)

- **C1**: the resumable arm's `except ValidationError` gains the
  `reached_link` discriminator — the emit block runs BEFORE the
  flag flips, so a ValidationError from THAT side (the
  future-drift shape the AuditEventLog contract excludes today:
  params built before the try, only `cursor.execute` +
  `_increment` inside, the broad except re-raising the writer's
  own exception) is an audit OUTAGE: the errors arm's
  no-publish copy, never the mismatched arm's false tamper
  claim. The publish's own typed conflicts (the link provably
  did not land) keep raising to the per-row MISMATCHED arm
  exactly as P290/C1 delivered (the control).
- **C2**: the logout fence's `if sid and user_id:` aligns to
  `if sid is not None and user_id is not None:` — the int-0 and
  empty-string sid twins write their `SessionRevoke` fence rows
  like every other presented lineage (P290/D4's "one comparison
  shape, literally everywhere" completes at the last falsy
  seam).

### Wave D — the probe-failure's own honesty (G-2, the family fix)

Both gates (`apply_p288_rung.py` + `_stamp_schema_rung.py`'s
twin) split the namespace probe's failure arm from the
damaged-volume arm: a FAILED probe (returncode ≠ 0) answers its
own refusal copy naming the stderr — "the stamp is refused
(fail-closed; a failed probe is never permission to classify)" —
never the "the core schema is present … a DAMAGED held volume"
diagnosis the probe never ran to make. The count ≥ 1 shape keeps
the P285 f3b exhibit's damaged-volume copy (the P286/C1
discriminator unchanged — the control).

### Wave E — the health probe's own parity + the copy tails (G-3, G-4, G-6, F-5)

- **E1 (G-3)**: `_schema_banner_version` reads the WHOLE file
  (the stamper's own shape — the 4096-byte cap answered
  `'unknown'` for a header the initdb grep still found, a
  false-UNHEALTHY on a healthy volume); the optional `path`
  parameter is the testability seam (the default keeps the
  computed schema path).
- **E2 (G-4)**: `except (OSError, UnicodeDecodeError): return
  "unknown"` — a non-UTF-8 schema file answers the documented
  fallback, never an import-time traceback (the value is
  consumed at module level).
- **E3 (G-6 + F-5, copy)**: the probe's failure copy names the
  real cause ("the schema banner version is unparseable — the
  probe derived 'unknown'", never the "stale volume"
  misattribution); the dry-run NOTICE names the layer the
  operator actually hits first (the command's own
  `--archive-dir` gate; the service's RETENTION-PURGE-ARCHIVE
  is the layer beneath) and the "stays green" comment scopes to
  the dir class (the id/eligibility validators still refuse —
  the faithful rehearsal).

### NO schema rung

v1.2.99 HOLDS — every fix is service/command/script level (the
P287/P290 precedent: a rung with no DDL is noise). The census
HOLDS 48/158 on both DBs.

## The measured gates (all green)

| Gate | Result |
| --- | --- |
| backend pytest | **4978/4978** (4960 + 18: the stamper's typed exit 2, the one-report verdict 4 [the boundary race, the audit-outage survivor, the anchor-less survivor, the unattributed control], the emit-side guard + the logout fence 3 [the drifted-emit errors arm, the publish-conflict control, the zero-sid fence row], the probe-failure honesty 4 [the failed-probe copy + the damaged-volume control, both gates], the health-probe parity + the copy 5; ZERO-SKIP, the canonical bare-`pytest` scope) |
| web vitest | **1389/1389** (169 files — no web surface change; the standing proof) |
| e2e | **86/86** (the canonical full runner, POST-CHANGE; the **56th consecutive** mobile-nav no-Tailwind-v4-bug proof — 17/17 + the live drawer contract, executed pre-wave) |
| tsc / eslint / ruff ×3 | **0 / 0 / 0** |
| mypy | **0/0 product + 3428/3428 tests** (both ratchets hold) |
| schema | **v1.2.99 HOLDS** (no rung) |
| census | **48/158 HOLDS** (both DBs) |
| badge | **6453** |

## The register after P291

| Item | Disposition |
| --- | --- |
| The S-L2 residue (a rotation committing after the final re-check pass; the advisory-lock provable closure) | REGISTERED (a design wave the owner can call; the fence + the TTL remain the guarantees) |
| The apply-rung family's pre-flight gate (p245–p287 siblings) | REGISTERED (the family note stays for the remaining siblings; P291's Waves A/D land the stamper-side typed exit and the probe-failure honesty WITHIN the family) |
| The recovery-row unique-completes constraint (the airtight L-1 closure) | REGISTERED (needs a rung; the duplicate is benign) |
| The populated-volume rehearsal | The owner's z-mirror (NO rung to apply — the volumes stay at v1.2.99) |
| The tax-owner ruling family; FIN-01 netting; OPS-01 pagination; the bounded-batch row; the BCRS component disclosure | REGISTERED (unchanged) |
| The SB-I info family | REGISTERED (invariants; no action) |
| z-mirror rebuild; Django 6.1; branch protection | The owner's / skipped per instruction |
| The dev-mirror posture family | Ignored by design |
