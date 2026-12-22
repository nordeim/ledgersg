# P288 Completion Report — session 582: the recovery's own honesty (the post-commit staging survivor + the audited recovery + S-L2's re-check)

> **Status: DELIVERED.** Commit: this wave's commit on `main`.
> Plan: `docs/REMEDIATION_PLAN_2026-12-22_P288.md`. Inputs: the
> standing self-audit mandate re-run over the P287 changeset (which
> found a Critical/High family in the two-phase purge's own recovery
> machinery) + the REGISTERED S-L2 head row's near-closure. Every
> row re-validated at HEAD `65652aa1` before planning. All gates
> green and measured.

## What was delivered

### Wave A — the recovery machinery (the P287 self-audit's finds)

| Finding | The pre-P288 failure | The P288 answer |
| --- | --- | --- |
| SA-C1 (Critical) — the post-commit window | the `finally` unlinked the staging file whenever the publish failed — even after the COMMIT, when it was the only surviving copy of the purged evidence (disk-full at the link, a squatted final name, and the typed conflict all destroyed it) | the reclaim is bounded by the **COMMIT**: a post-commit publish failure KEEPS the staging sibling for `--verify`'s recovery arm; the typed conflict keeps it too and names it in the refusal |
| SA-H1 (High) — the walk's crash | the recovery's bare `os.link` crashed the whole reconciliation on a race or a dangling symlink (`FileExistsError`, mid-report) | the recovery routes through `_publish_archive` (EEXIST → digest-compare → idempotent-or-typed) + per-row `OSError` accumulation (the `errors` arm — the walk never aborts) + the symlink guard on the idempotent arm |
| SA-M1 — the manifest's paths | a relative `--archive-dir` baked a CWD-dependent path into the statutory record; a nonexistent scan dir was a false-green | the relative dir is refused typed at purge time; a relative manifest path is the malformed arm; the scan dir is validated |
| SA-M2 — the un-audited recovery | the recovery's only record was ephemeral stdout (the P126 doctrine violated) | every completed recovery lands a `RETENTION_PURGE_RECOVERED` CRITICAL row (the v1.2.99 rung); the emit and the publish ride ONE transaction — an audit outage prevents the publish, a publish failure rolls the emit back |
| SA-M3 — the statutory mode | the staged (and published) archive was `0o644` — world-readable statutory PII | `0o600` (the hardlinked final inherits it) |
| SA-L1 — the typed boundary | a malformed `--return` probed the filesystem with the raw input and crashed untyped (Django's `ValidationError`) | the UUID parses at argparse (the empty-default sentinel honoured); `_resolve_user` validates; the paths build only from the validated id |
| SA-L2a — the in-flight grace | a live purge's staging file was named "DEBRIS — reclaim by hand" | a sibling younger than 15 minutes is **IN-FLIGHT** ("a purge may be RUNNING — do NOT reclaim") |
| SA-I fold-ins | the malformed row ids missing from the exit message; the stale noqa; the NULL floor as an assert | all three fixed |

### Waves B/C — the seam tails' own tails + S-L2's near-closure

- **B1**: the v1.2.98 rung probe's wording is three-way — a probe
  failure is its own UNKNOWN state with the stderr printed, never
  the confirmed NOT VALID claim.
- **B2**: the set-default-org promote is rowcount-aware — a
  membership revoked mid-request answers the typed 409
  `membership_revoked_midrequest` (the demotions roll back with the
  refusal); the pre-P288 view answered a phantom 200 having written
  nothing. The p287 flip test's seam re-aimed in-step (the
  unique-index race now rides the update path).
- **C (the REGISTERED head row)**: the post-sweep re-check — a
  bounded fixed-point re-run of the not-blacklisted predicate inside
  the sweep's own atomic catches a successor committed after the
  sweep's SELECT (proven RED with a second-connection mint, the a2b
  precedent; the committed debris owned via the replica-role
  teardown). The window shrinks to [the final re-check pass → the
  outer commit]; the pass cap 3 stops a flood; the fence + the
  15-minute access-token TTL remain the guarantees; serializable
  isolation stays DECLINED and the advisory-lock alternative stays
  REGISTERED.

### The v1.2.99 rung — the alignment pass's own correction

The plan's first draft said "no rung"; the pre-execution alignment
pass caught the dependency — the audited recovery needs a NEW audit
action word, and the vocabulary is a schema CHECK. The rung landed:
`chk_event_log_action` re-derived with `RETENTION_PURGE_RECOVERED`
at EVERY action-CHECK site (the p103 all-sites-identical gate is
literal in the file); `scripts/apply_p288_rung.py` applied it to
both live DBs with fail-closed postconditions. The census HOLDS
48/158. Reusing `RETENTION_PURGE_APPLIED` was rejected (it would
double the manifest and muddy the one-purge-one-row invariant).

## The measured gates (all green)

| Gate | Result |
| --- | --- |
| backend pytest | **4924/4924** (4897 + 27; zero-skip, the canonical bare-`pytest` scope; the first run's 11 failures — the version-pin family, the p112 freeze +1, the lint Error-suffix, the mypy +1, the ladder row, the poster/z-sentence rows, the c2b fixture — all triaged and fixed in-step) |
| web vitest | **1389/1389** (169 files — no web surface change; the standing proof) |
| e2e | **86/86** (the 53rd consecutive mobile-nav no-Tailwind-v4-bug proof — 17/17 + the live drawer contract, executed pre-wave) |
| tsc / eslint / ruff ×3 | **0 / 0 / 0** (incl. `make lint-scripts`) |
| mypy | **0/0 product + 3428/3428 tests** (both pins hold) |
| schema | **v1.2.98 → v1.2.99** (the recovery-audit vocabulary rung) |
| census | **48/158 HOLDS** (both DBs) |
| badge | **6399** |

## The register after P288

| Item | Disposition |
| --- | --- |
| The S-L2 residue (a rotation committing after the final re-check pass; the advisory-lock provable closure) | REGISTERED (narrowed this wave; the fence + the TTL remain the guarantees) |
| R1-LSG31-H05 — the populated-volume rehearsal | REGISTERED (rides the owner's z-mirror; the rung to apply: `scripts/apply_p288_rung.py`) |
| The tax-owner ruling family; FIN-01 netting; OPS-01 pagination; the bounded-batch row; the BCRS component disclosure | REGISTERED (unchanged) |
| The SB-I info family (the bootstrap's SELECT-policy parity; the F5/F8 overlap invariant; the replay-revocation residual wording) | REGISTERED (invariants; no action) |
| z-mirror rebuild; Django 6.1; branch protection | The owner's / skipped per instruction |
| The dev-mirror posture family | Ignored by design |
