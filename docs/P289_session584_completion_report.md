# P289 Completion Report — session 584: the reconciliation's own honesty (the unaudited-publish window's closure + the walk's doctrine gaps)

> **Status: DELIVERED.** Commit: this wave's commit on `main`.
> Plan: `docs/REMEDIATION_PLAN_2026-12-22_P289.md`. Inputs: the
> standing self-audit mandate re-run over the P288 changeset (which
> found a two-Medium family in the recovery machinery's own seams),
> audited twice (a fresh-eyes subagent pass + a personal source
> verification of every Medium/Low before planning). Every row
> re-validated at HEAD `90d71986` before planning. All gates green
> and measured.

## What was delivered

### Wave A — the reconciliation's own honesty (the two Mediums)

| Finding | The pre-P289 failure | The P289 answer |
| --- | --- | --- |
| M-1 — the ok arm's symlink doctrine | the verify walk's ok arm blessed a digest-equal SYMLINK at the final name (`exists()` + the digest read THROUGH the link) — the exact layout `_publish_archive`'s own P288 guard rejects | `target.is_symlink()` routes to the mismatched arm BEFORE the digest read; the MISMATCHED copy names all three shapes (tamper, corruption, or a squatted symlink) |
| M-2 — the unaudited-publish window | `_publish_archive` unlinked the staging sibling INSIDE the recovery's atomic — a link-then-commit-failure published durably with the `RETENTION_PURGE_RECOVERED` emit rolled back; the docstring's two-run claim was false on both counts; the errors-arm copy said "no publish happened" for post-link failures where the link HAD landed | the **deferred reclaim** (the sibling's unlink moves past the commit) + the **compensating arm** (a digest-ok final with its surviving sibling + no recovery row is the interrupted shape — the NEXT `--verify` completes the audit row itself and reclaims; a row already landed just reclaims, answering ok) + the **honest error copy** (the `reached_link` split) — every durable publish is eventually audited |
| L-1 — the racing-verify duplicate | two concurrent `--verify` runs over the same interrupted shape each landed a `RETENTION_PURGE_RECOVERED` row | both the resumable and the compensating arms check `_recovery_row_claimed(row.id)` (`new_data->>'completes'`) inside the same transaction before emitting; the publish always runs (the evidence outranks the row); the residual both-check-before-either-commits duplicate is documented benign |
| L-5 — the unreadable final | a permission-walled final digested to `""` → the "tamper or corruption" vocabulary | `_rederive_file_digest(strict=True)` re-raises the OSError — the errors arm (UNVERIFIABLE: "a permissions wall or volume failure; never a tamper claim without a read"); the suppressing default stays load-bearing for the sibling scan |

### Wave B — the purge's own pre-flight + the classification doctrine

- **B1 (L-3)**: `os.path.lexists(final)` at Phase 0 — a DANGLING
  symlink (which answers False to `exists()`) is the typed
  `RETENTION-PURGE-ARCHIVE-EXISTS` refusal BEFORE the destructive
  delete; the pre-P289 shape committed the purge and only then
  refused at the publish, stranding the evidence on staging.
- **B2 (L-4)**: the dry run is a faithful rehearsal — the new
  service-level `preview_purge` runs the commit's own cheap
  pre-flight validators (the id parse, the eligibility floor, the
  absolute-dir check, `is_dir`, the occupied/dangling final name)
  and refuses typed where the commit would refuse; the happy-path
  copy and the no-`--as-user` contract stay (the p282 pins hold).
- **B3 (L-6)**: an unstat-able staging sibling classifies IN-FLIGHT
  (unknown age is the possibly-live shape — the conservative bin),
  never DEBRIS ("reclaim by hand" was the invitation to destroy
  possibly-live evidence).
- **B4 (I-2)**: the orphan walk compares realpaths on both sides —
  a differently-spelled `--archive-dir` (a `..` segment, a
  symlinked mount) is no longer a false ORPHAN. The purge-side
  canonicalization was DECLINED (§3 decision 3): the manifest's
  stored path is the operator's own spelling — deterministic,
  absolute — and the verify-side normalisation closes the class
  without touching the statutory record's shape.

### Wave C — the machinery pre-flight + the auth seam + the copy

- **C1 (L-2)**: `apply_p288_rung.py` gains the pre-flight version
  gate — the ledger is read BEFORE the DDL; a volume already
  carrying a NEWER rung is SKIPPED (exit 3, the typed already-ahead
  no-op; the all-skipped outcome exits 3 without stamping);
  same-version re-runs stay idempotent; the fresh-boot 42P01 path
  proceeds (the stamper's own conventions; the numeric
  `_version_tuple` comparison — '1.2.100' > '1.2.99' as tuples,
  never the lexical text max). The apply-family siblings
  (p245–p287) keep their shape — REGISTERED as the family note.
- **C2 (I-1)**: the sid normalization — `sid_s = str(sid)` minted
  once at the sweep's top; both loops compare the stringified form
  (the pre-P289 initial loop compared the raw claim while the
  re-check compared the stringified form — a str-twin lineage of an
  int-sid replay slipped both; the seam's own contract decodes the
  replayed token RAW, so the claim is whatever the token carries).
- **C3 (I-3/I-4)**: the copy honesty — the command's help discloses
  that `--verify` COMPLETES interrupted publishes ("a MUTATING
  reconciliation, never a read-only walk — it never deletes");
  `_emit_recovery_row`'s docstring notes the org-row dependency (a
  hard-deleted org is the permanent errors-arm shape) and carries
  the corrected two-run claim.

### NO schema rung

v1.2.99 HOLDS — every fix is service/command/script level; the
compensating arm reuses the existing `RETENTION_PURGE_RECOVERED`
word; a rung with no DDL is noise (the P287 precedent). The census
HOLDS 48/158 on both DBs.

## The measured gates (all green)

| Gate | Result |
| --- | --- |
| backend pytest | **4943/4943** (4924 + 19: the reconciliation honesty matrix 13 + the preflight/seams 6; ZERO-SKIP, the canonical bare-`pytest` scope) |
| web vitest | **1389/1389** (169 files — no web surface change; the standing proof) |
| e2e | **86/86** (the canonical full runner, POST-CHANGE; the 54th consecutive mobile-nav no-Tailwind-v4-bug proof — 17/17 + the live drawer contract, executed pre-wave) |
| tsc / eslint / ruff ×3 | **0 / 0 / 0** (incl. `make lint-scripts`) |
| mypy | **0/0 product + 3428/3428 tests** (both pins hold — the +1 straggler fixed at source, never re-pinned) |
| schema | **v1.2.99 HOLDS** (no rung) |
| census | **48/158 HOLDS** (both DBs) |
| badge | **6418** |

## The register after P289

| Item | Disposition |
| --- | --- |
| The S-L2 residue (a rotation committing after the final re-check pass; the advisory-lock provable closure) | REGISTERED (a design wave the owner can call; the fence + the TTL remain the guarantees) |
| The apply-rung family's pre-flight gate (p245–p287 siblings) | REGISTERED (the family note; P288's script fixed this wave) |
| The recovery-row unique-completes constraint (the airtight L-1 closure) | REGISTERED (needs a rung; the duplicate is benign) |
| The populated-volume rehearsal | The owner's z-mirror (the rung to apply if below: `scripts/apply_p288_rung.py` — now carrying its own pre-flight gate) |
| The tax-owner ruling family; FIN-01 netting; OPS-01 pagination; the bounded-batch row; the BCRS component disclosure | REGISTERED (unchanged) |
| The SB-I info family | REGISTERED (invariants; no action) |
| z-mirror rebuild; Django 6.1; branch protection | The owner's / skipped per instruction |
| The dev-mirror posture family | Ignored by design |
