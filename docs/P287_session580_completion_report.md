# P287 Completion Report — session 580: the archive's own durability (the two-phase purge + the P286 seam tails)

> **Status: DELIVERED.** Commit: this wave's commit on `main`.
> Plan: `docs/REMEDIATION_PLAN_2026-12-22_P287.md`. Inputs: the
> REGISTERED head row (R2-DB-03 / R6-M06 — the archive-purge
> transactional boundary, named P287's first candidate by P286 §3
> decision 7) + the standing self-audit mandate re-run over the
> P286 changeset. Every row re-validated at HEAD `4f7daedb` before
> planning. All gates green and measured.

## What was delivered

### Wave A — the two-phase purge (the REGISTERED head row closed)

The five failure windows of the pre-P287 `purge_return` (the final
archive file written INSIDE the delete transaction):

| Window | The pre-P287 failure | The P287 answer |
| --- | --- | --- |
| W1 — DB rollback after the file write | the final file survives, `retention_purge_archive_exists` blocks retry | the write is a STAGING sibling; the final name only ever appears at the post-commit publish — the retry is never blocked |
| W2 — disk-full mid-write | a truncated file at the FINAL name | the staged write is the only writer; a mid-write OSError leaves at most staging debris (reclaimed or named by `--verify`) |
| W3 — power loss after commit | the archive is page-cache only (no fsync anywhere) while the purge commits WAL-durable | the staging file is fsynced (file + directory) BEFORE the delete transaction starts; `--verify` completes an interrupted publish from the staging file |
| W4 — concurrent purges | both pass `target.exists()`; the second `write_bytes` OVERWRITES; a duplicate audit row lands | `FOR UPDATE` on the return row serializes (the loser's re-read finds the return gone → the typed `retention_purge_concurrent`); `os.link` is the atomic create-if-absent (equal digests idempotent, unequal typed refusal) |
| W5 — no reconciliation | one file + one audit row, no protocol | `retention_purge_admin --verify`: the CRITICAL audit rows ARE the manifest — missing/tampered is a nonzero CRITICAL naming every path; orphans/debris are named, never deleted |

The commit-time re-checks (the reports' "recheck holds and child
snapshot at commit"): the floor/hold/status re-checked on the locked
row, and the child snapshot re-serialized + digest-compared (a child
landing in the staging window refuses typed
`retention_purge_snapshot_changed` — never an incomplete archive).
The parent `FOR UPDATE` also blocks concurrent child INSERTs (the
FK's `FOR KEY SHARE` conflicts with it — the reports' "serialize on
the return" is stronger than it looks).

### Wave B — the P286 seam tails (the self-audit's finds)

- **B1**: the rung's NOT VALID landing is operator-visible (the
  orphan NOTICE prints on success; a `convalidated` companion probe
  reports the FK's validated state — live-proven on a scratch dirty
  volume).
- **B2/B3**: the dashboard's `unfiled_gst_liability` bounds to
  prior-period F5/F8 (the F7 correction's full-period Box 18 never
  masquerades; the current prescribed period's preview is the card's
  own Box 8 story — the same `current_prescribed_period` anchor).
- **B4**: the replay-revocation CRITICAL log says the savepoint truth.
- **B5**: the concurrent set-default-org flip's lost race is the
  typed 409 `default_org_flip_conflict` (the v1.2.98 partial unique
  index is the guard; the demotion loop locks in pk order;
  `select_for_update` rejected by design — the org-scoped UPDATE
  policy's USING would silently empty the lock set on the
  non-org-scoped route).
- **B6**: the stamper's fresh-boot bootstrap carries the schema's
  own posture (RLS + the role-guarded SELECT grant).
- **B7/B8**: the dead pair removed; the refusal copy covers both
  truths.

### Waves C/D — the web copy + the doc honesty

The card reads "Unfiled prior returns owed:"; the corpus re-pin's
unreached stale rows fixed across AGENTS/PAD/README/CLAUDE/
ledgersg_SKILL.md/DEPLOYMENT (including the p216 pin that had
codified the stale v1.2.84 alongside the CLAUDE row for 40+ waves —
the pin and the row drifted together, hiding the drift).

## The measured gates (all green)

| Gate | Result |
| --- | --- |
| backend pytest | **4897/4897** (4875 + 22; zero-skip, the canonical bare-`pytest` scope) |
| web vitest | **1389/1389** (169 files) |
| e2e | **86/86** (the 52nd consecutive mobile-nav no-Tailwind-v4-bug proof — 17/17 + the live drawer contract) |
| tsc / eslint / ruff ×3 | **0 / 0 / 0** (incl. `make lint-scripts`) |
| mypy | **0/0 product + 3428/3428 tests** (both pins hold) |
| schema | **v1.2.98 HOLDS** (no rung — the wave is service-level) |
| census | **48/158 HOLDS** (both DBs) |
| badge | **6372** |

## The register after P287

| Item | Disposition |
| --- | --- |
| S-L2 — the replay sweep's read-committed rotation race | REGISTERED (bounded by the TTL + the rotation-top fence; the fence row is the recovery record) |
| R1-LSG31-H05 — the populated-volume rehearsal | REGISTERED (rides the owner's z-mirror) |
| The tax-owner ruling family; FIN-01 netting; OPS-01 pagination; the bounded-batch row; the BCRS component disclosure | REGISTERED (unchanged) |
| z-mirror rebuild; Django 6.1; branch protection | The owner's / skipped per instruction |
| The dev-mirror posture family | Ignored by design |
