# P292 Completion Report — session 590: the verdict's own evidence (the survivor's name + the fence's read-side parity)

> **Status: DELIVERED.** Commit: this wave's commit on `main`.
> Plan: `docs/REMEDIATION_PLAN_2026-12-22_P292.md`. Inputs: the
> standing self-audit mandate re-run over the P291 changeset (which
> found the two Mediums — the unspoken evidence family and the dead
> diagnosis branch — plus the read-side fence gap and the argv
> seam), audited twice (a fresh-eyes subagent pass over each family
> + a personal source verification of every Medium/Low before
> planning — all confirmed at source line by line, the headline
> family empirically reproduced against the real verify walk).
> Every row re-validated at HEAD `1bf6c515` before planning. All
> gates green and measured.

## What was delivered

### Wave A — the verdict's own evidence + the survivor's name (M-A the Medium + L-C + Info-2)

| The pre-P292 failure | The P292 answer |
| --- | --- |
| the arms whose verdict leaves the row's evidence ONLY in the staging sibling never spoke for it — the ok-path's three sub-arms (`target.is_symlink()`, the unreadable-final OSError, `final_digest != digest`) all `continue` BEFORE the sibling scan, and the publish-conflict's `raise` left `sibling_match` unlinked AND unspoken — so the debris walk named the row's ONLY recoverable evidence "a leftover staging file no manifest row needs … reclaim by hand" in the SAME report that said "the evidence must BE at the final name" (empirically reproduced: the dangling-squat fixture answered `mismatched=[return_X.json]` AND `debris=[return_X.json.<uuid>.staging]` in ONE report) | every such arm scans `_scan_staging_sibling` for the digest-good sibling before its verdict, speaks for it (`spoken_for`), and NAMES it in the NEW `survivors` report arm (the `total=False` TypedDict's additive field — no existing consumer breaks); the command prints the SURVIVOR line + the summary count; the abstention shapes' survivors (invisible pre-P292 — named in no report arm at all) are listed too; the genuinely unattributed aged staging file KEEPS its debris verdict (the control) and the publish-conflict KEEPS its MISMATCHED verdict on the target (the control) — only the debris invitation for the evidence dies |

### Wave B — the health probe's honest diagnosis (M-B + L-4)

- The P291 "unparseable banner" detail split was DEAD CODE — `value`
  is a count probe's digit output, never the literal `"unknown"`;
  the banner is consumed at IMPORT TIME into the P263 SQL. The
  failure branch now consults a FRESH `_schema_banner_version()`
  derivation for the banner-derived probe's count-mismatch shape:
  "the schema banner version is unparseable — the probe targeted
  'unknown' and no such rung row exists; fix the schema file, not
  the volume" — never the "stale volume" misattribution on a
  host-side schema-file problem. The behavioral test (a
  monkeypatched banner + a per-SQL stubbed probe runner) makes the
  claim real; the P291 source pin stays green untouched.

### Wave C — the stamper's own argv seam (L-A)

- The operator-supplied `--rung-version` (e.g. `v1.2.100` →
  `int('v1')`) and the header read's bare `assert` answered raw
  ValueError/AssertionError tracebacks on a statutory record — at
  the seam every one of the 18 apply scripts shares. The typed
  refusal now lands at `_ordered_history_gate`'s function boundary
  (naming the offending value, `from None` — every caller covered)
  and `_header_version`'s assert converts to the same typed
  SystemExit family.

### Wave D — the fence's read-side parity (L-B)

- The P291/C2 logout fence rows were DEAD ON ARRIVAL for the falsy
  twins they were written for: the rotation's fence READ, the
  successor's sid PROPAGATION, the replay sweep's fence WRITE, and
  the sessions console's lineage marker all gated on falsy. All
  four align to `is not None`:
  - a refresh token minted with `sid=0` whose fence row exists is
    now REFUSED at rotation (`refresh_revoked`) — pre-P292 the
    fence read skipped and the resurrection succeeded (the
    security gap);
  - the sweep writes its fence-row twin for the falsy twins;
  - the console shows `lineage_revoked: true` for the revoked
    falsy lineage;
  - a token with NO sid claim (the key absent) keeps the stock
    semantics (the control — the alignment only changes PRESENTED
    falsy sids).

### Wave E — the copy tail (Info-1)

- The apply-gate's probe-failure copy names what THIS gate refuses
  — "the DDL apply is refused" (the stamper's own twin keeps "the
  stamp"; the verbatim copy was only true for one of the two
  gates).

### NO schema rung

v1.2.99 HOLDS — every fix is service/command/script level (the
P287/P290/P291 precedent: a rung with no DDL is noise). The census
HOLDS 48/158 on both DBs.

## The measured gates (all green)

| Gate | Result |
| --- | --- |
| backend pytest | **4996/4996** (4978 + 18: the verdict's evidence 4 [the dangling-squat sibling, the digest-mismatch sibling, the symlinked sibling, the unreadable sibling — each spoken for AND named, never debris], the survivors named 4 [the audit-outage survivor, the anchor-less survivor, the compensating anchor-less survivor, the publish-OSError survivor], the unattributed control 1 [STILL debris — the walk's own job], the health probe's honest diagnosis 2 [the unparseable-banner behavioral + the healthy-banner control], the stamper's argv seam 3 [the malformed --rung-version typed exit, the unparseable header, the well-formed earlier control], the fence's read-side parity 4 [the rotation's zero-sid fence read, the sweep's zero-sid write, the console's zero-sid marker, the missing-sid control]; ZERO-SKIP, the canonical bare-`pytest` scope) |
| web vitest | **1389/1389** (169 files — no web surface change; the standing proof) |
| e2e | **86/86** (the canonical full runner, POST-CHANGE; the **57th consecutive** mobile-nav no-Tailwind-v4-bug proof — 17/17 + the live drawer contract measuring the aside's own computed `transition-property: transform, translate, visibility`, executed pre-wave at the localhost origin) |
| tsc / eslint / ruff ×3 | **0 / 0 / 0** |
| mypy | **0/0 product + 3428/3428 tests** (both ratchets hold) |
| schema | **v1.2.99 HOLDS** (no rung) |
| census | **48/158 HOLDS** (both DBs, the canonical framework-excluding probe) |
| badge | **6471** |
| corpus gates | **23/23** (the p213/p228/p84/p159 families — after the full corpus re-pin) |
| screenshots | **5/5 PIL-verified** (all hashes unique, non-blank, the drawer contract probe inside the capture) |

## The register after P292

| Item | Disposition |
| --- | --- |
| The S-L2 residue (a rotation committing after the final re-check pass; the advisory-lock provable closure) | REGISTERED (a design wave the owner can call; the fence + the TTL remain the guarantees) |
| The apply-rung family's pre-flight gate (p245–p287 siblings) | REGISTERED (P292's Wave C lands the stamper's OWN argv/header seam the whole family shares; the family note stays for the remaining siblings' own gates) |
| The recovery-row unique-completes constraint (the airtight L-1 closure) | REGISTERED (needs a rung; the duplicate is benign) |
| The populated-volume rehearsal | The owner's z-mirror (NO rung to apply — the volumes stay at v1.2.99) |
| The tax-owner ruling family; FIN-01 netting; OPS-01 pagination; the bounded-batch row; the BCRS component disclosure | REGISTERED (unchanged) |
| The SB-I info family | REGISTERED (invariants; no action) |
| z-mirror rebuild; Django 6.1; branch protection | The owner's / skipped per instruction |
| The dev-mirror posture family | Ignored by design |
