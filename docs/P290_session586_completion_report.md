# P290 Completion Report — session 586: the read's own honesty (the corrupt-final crash + the arms' liveness doctrine)

> **Status: DELIVERED.** Commit: this wave's commit on `main`.
> Plan: `docs/REMEDIATION_PLAN_2026-12-22_P290.md`. Inputs: the
> standing self-audit mandate re-run over the P289 changeset
> (which found a High inside P289's own L-5 fix and a Medium in
> the arms' liveness), audited twice (a fresh-eyes subagent pass +
> a personal source verification of every High/Medium/Low before
> planning — both the High and the Medium empirically confirmed,
> the vacuous-pin find added by the personal pass). Every row
> re-validated at HEAD `270e42cc` before planning. All gates green
> and measured.

## What was delivered

### Wave A — the strict digest's own honesty (F-1, the High)

| The pre-P290 failure | The P290 answer |
| --- | --- |
| a readable-but-CORRUPT final (non-JSON garbage, or valid-JSON-non-dict) crashed the whole `--verify` walk mid-report — `_rederive_file_digest(strict=True)` re-raised `ValueError`/`AttributeError` too (the docstring said only the OSError), past the ok arm's `except OSError`, past the per-row catches, past the command's `except LedgerSGException` — an unattributed `JSONDecodeError` traceback, the file never named | the except SPLIT the docstring always claimed: `except OSError: if strict: raise` (the read failure — the errors arm's own class) and `except (ValueError, AttributeError): return ""` ALWAYS (the corrupt-content class folds to the empty digest → the MISMATCHED verdict through the caller's comparison — the read succeeded, the content is wrong) |

### Wave B — the arms' liveness doctrine (F-2, the Medium)

- **The compensating arm**: a young (or unstat-able) surviving
  sibling may be a LIVE purge's own Phase-3 evidence — the arm
  answers **ok** (the final IS published and digest-ok — the
  evidence verdict is true), names the sibling **IN-FLIGHT**, and
  never touches it; the audit completion rides the NEXT
  `--verify` after the grace window.
- **The resumable arm**: a young sibling + a missing final → the
  purge may be RUNNING — the arm publishes nothing, emits
  nothing, names the sibling IN-FLIGHT with the re-run
  instruction; the next `--verify` after the grace either finds
  the published final (ok) or resumes the crash shape.
- **The helper**: `_sibling_is_possibly_live` (the debris walk's
  own A7 grace; an unstat-able sibling answers possibly-live — the
  B3 conservative doctrine, one shape everywhere); the
  `in_flight` report list dedupes at the assembly.
- **The b5f row**: the P289 plan's a3a true-race pin delivered —
  a verify racing the landed row's post-commit window answers ok
  and reclaims, exactly ONE `RETENTION_PURGE_RECOVERED` row (the
  practical window collapses; the both-check-before-either-commits
  residual stays documented benign).

### Wave C — the conflict arm's doctrine + the copy honesty (F-2a/F-7, F-6, F-8)

- **C1**: the resumable arm's `except ValidationError: raise`
  (before the broad except) routes the publish's typed conflicts
  — the dangling-symlink squat, the EEXIST-different-content race
  — to the per-row **MISMATCHED** arm (the doctrinal verdict: the
  evidence must BE at the final name; the atomic already rolled
  the emit back; the emit path cannot raise ValidationError by
  the `AuditEventLog` contract). The P288 a2a pin STRENGTHENS
  from the vacuous `"mismatch" in msg.lower()` (it matched the
  "0 mismatched" summary label while the row answered
  UNVERIFIABLE — traced live this session) to `"1 mismatched"`.
- **C2**: the IN-FLIGHT copy — "is inside the grace window — a
  purge may be RUNNING (or the sibling's age is UNREADABLE — the
  conservative bin); do NOT reclaim it — re-run --verify after
  the window if the row persists".
- **C3**: the help's parenthetical — "(it never deletes evidence
  — orphans and debris are only named; a staging sibling is
  reclaimed only after its publish is audited)".

### Wave D — the pre-flight parity + the machinery (F-3, F-4, F-5, F-9)

- **D1 (F-4)**: the shared `_preflight_paths(archive_dir, ret)`
  helper — the absolute / is-dir / occupied-name refusals fire
  identically in the dry run and the commit (parity by
  construction; the commit's statutory message text wins).
- **D2 (F-3)**: the no-dir dry run prints the explicit disclosure
  ("the commit will refuse without --archive-dir
  (RETENTION-PURGE-ARCHIVE…)"); the comment scopes to "a green
  dry run WITH --archive-dir".
- **D3 (F-5)**: the rung gate's four fixes — `VERBOSITY=verbose`
  on the ledger read (the `42P01` match goes LIVE — the stamper's
  own P286/C1 fix); the namespace discriminator (the core schema
  present with the ledger dropped = a DAMAGED held volume →
  `"refused"`, never fresh-boot); the gate RETURNS `"refused"`
  and apply() owns the typed exit (the docstring's fourth verdict
  becomes true); the malformed-version row answers the typed exit
  NAMING the row (never a raw `ValueError` traceback).
- **D4 (F-9)**: `_decode_lineage_sid`'s filter aligns to
  `is not None` — the int-`0` sid twin re-checks like the initial
  sweep (one comparison shape, literally everywhere).

### The fixtures' own honesty + the Docker family's find

- The three retention test files' `_stage_sibling` helpers stamp
  the sibling PAST the grace (the honest
  crash-observed-after-the-window shape); the P288 a2b race-mock
  carries the `strict` kwarg (the P289 ok-arm call shape); the
  a1a crash fixture ages its real Phase-1 staging file; a7a's
  live-purge sibling stages bare.
- **The standing Docker maintenance pass found real drift**:
  `tests/check_docker_health.py`'s P263 apply-path-stamp probe
  pinned the literal `'1.2.96'` while the initdb arming block
  derives the version dynamically from the schema banner — every
  fresh volume booted at v1.2.97+ would have FAILED the health
  check on the environment. The probe now derives the same value
  the same way (the regex-validated banner triplet, fail-closed
  on a missing banner). The rest of the backend Docker family
  verified coherent: the census constants (48/158 — the census
  holds), the digest-pinned compose images, the orchestrator's
  dynamic expectations.

### NO schema rung

v1.2.99 HOLDS — every fix is service/command/script level (the
P287 precedent: a rung with no DDL is noise). The census HOLDS
48/158 on both DBs.

## The measured gates (all green)

| Gate | Result |
| --- | --- |
| backend pytest | **4960/4960** (4943 + 17: the strict-digest honesty 2, the liveness doctrine 6, the conflict doctrine 2, the preflight/machinery 5, the copy honesty 2; ZERO-SKIP, the canonical bare-`pytest` scope) |
| web vitest | **1389/1389** (169 files — no web surface change; the standing proof) |
| e2e | **86/86** (the canonical full runner, POST-CHANGE; the **55th consecutive** mobile-nav no-Tailwind-v4-bug proof — 17/17 + the live drawer contract, executed pre-wave) |
| tsc / eslint / ruff ×3 | **0 / 0 / 0** (incl. `make lint-scripts`) |
| mypy | **0/0 product + 3428/3428 tests** (both pins hold) |
| schema | **v1.2.99 HOLDS** (no rung) |
| census | **48/158 HOLDS** (both DBs) |
| badge | **6435** |

## The register after P290

| Item | Disposition |
| --- | --- |
| The S-L2 residue (a rotation committing after the final re-check pass; the advisory-lock provable closure) | REGISTERED (a design wave the owner can call; the fence + the TTL remain the guarantees) |
| The apply-rung family's pre-flight gate (p245–p287 siblings) | REGISTERED (the family note; P288's script hardened again this wave — the damaged-volume discriminator joins the version gate) |
| The recovery-row unique-completes constraint (the airtight L-1 closure) | REGISTERED (needs a rung; the duplicate is benign; the b5f pin proves the practical guard) |
| The populated-volume rehearsal | The owner's z-mirror (NO rung to apply — the volumes stay at v1.2.99) |
| The tax-owner ruling family; FIN-01 netting; OPS-01 pagination; the bounded-batch row; the BCRS component disclosure | REGISTERED (unchanged) |
| The SB-I info family | REGISTERED (invariants; no action) |
| z-mirror rebuild; Django 6.1; branch protection | The owner's / skipped per instruction |
| The dev-mirror posture family | Ignored by design |
