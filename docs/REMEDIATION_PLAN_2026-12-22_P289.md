# REMEDIATION PLAN — P289 (2026-12-22, session 584): the reconciliation's own honesty — the unaudited-publish window + the walk's doctrine gaps

> The inputs: the standing self-audit mandate re-run over the P288
> changeset (commit `386ad4e3` — the recovery machinery + the seam
> tails + S-L2's re-check), audited twice (a fresh-eyes subagent pass
> + a personal source verification of every Medium/Low before
> planning). No new audit-report batch landed since the six
> 2026-12-21 reports (66 in `docs/AUDIT_INDEX.md` — stable). The
> register's standing rows re-validated at HEAD `90d71986`.

## §0 The validation pass (every row re-checked at HEAD before planning)

| # | The finding (the audit's own words) | Verified at source | Disposition |
| --- | --- | --- | --- |
| M-1 | the verify walk's ok arm blesses a digest-equal SYMLINK at the final name — the exact layout `_publish_archive`'s own P288 guard rejects ("the evidence must BE at the final name, never merely reachable through a link someone else owns") | `retention_service.py:1004-1008` (`target.exists()` + digest, no `is_symlink`) vs `:673-677` (the guard) | **Wave A1** |
| M-2 | the recovery's emit→link ordering leaves an unaudited-publish window: `_publish_archive` unlinks the staging sibling INSIDE the atomic, so a link-then-commit-failure publishes durably with the emit rolled back — and the docstring's claim ("--verify re-reports the row; the staging sibling survives") is false on both counts; the errors-arm copy "no publish happened" is false for the post-link shapes | `:890-928` + `:689-690` + `:1032-1057` — the unlink precedes the commit; a commit failure erases the row while the final stays published; the next --verify answers ok | **Wave A2** |
| L-1 | two racing --verify runs (or a verify racing the purge's own Phase 3) each land a RETENTION_PURGE_RECOVERED row — no idempotency guard on the audit side | the manifest query reads only RETENTION_PURGE_APPLIED rows; nothing checks `new_data->>'completes'` | **Wave A3** |
| L-5 | an unreadable-but-present final digests to `""` → the "tamper or corruption" vocabulary — the errors arm P288 itself created for filesystem failures misses it | `_rederive_file_digest` folds OSError into `""` (`:630-653`); the ok arm routes the mismatch | **Wave A4** |
| L-3 | `purge_return`'s Phase-0 pre-check is symlink-blind — a DANGLING symlink passes `exists()`, the destructive delete commits, and the squat is discovered only at Phase 3 | `:763-770` — `final.exists()` follows links; the guard lives only in `_publish_archive` | **Wave B1** |
| L-4 | the --purge dry-run never previews the P288 archive-dir refusals (relative dir, occupied final) — a green dry run can be refused at commit | the dry-run arm prints static copy without any pre-flight (`retention_purge_admin.py:371-378`) | **Wave B2** |
| L-6 | a staging sibling whose mtime cannot be read is classified DEBRIS ("reclaim by hand") — unknown age is the possibly-live shape the A7 grace exists to protect | `:1076-1083` — `except OSError: age = grace + 1` defaults OLD | **Wave B3** |
| I-2 | the orphan walk compares un-normalized path strings — a differently-spelled --archive-dir yields false ORPHANs | `:997` + `:1062-1064` — raw `str()` comparison | **Wave B4** |
| L-2 | `apply_p288_rung.py` applies its DDL BEFORE the already-ahead check — re-running an old rung against a newer volume silently narrows the action vocabulary and exits 0 | `:105-150` DDL first, stamp exit-3 handled after | **Wave C1** |
| I-1 | the sweep compares the raw `sid` claim; the re-check compares the stringified form — a forged non-string sid shape is swept but not re-checked | `auth_service.py:1170` vs `:1202` + `_decode_lineage_sid` (`:1087`) | **Wave C2** |
| I-3 | the recovery audit row depends on the organisation row still living — undocumented in `_recover_archive` | `:917` + the audit trigger's org probe | **Wave C3** (copy) |
| I-4 | `--verify` is a mutating verb without `--commit` — disclosed in help but worth the explicit sentence | the command's headline convention says "dry-run by default" | **Wave C3** (copy) |

**The clean seams (audited, no action)**: the re-check loop's
bounded fixed-point (no livelock; own-transaction visibility; the
c1a/c1b/c1c proofs); the rowcount promote (pk-filtered, 0-row raise
unwinds the savepoint, b2a/b2b proofs); the typed boundary (argparse
UUID, the empty-sentinel, a6a–a6d proofs); the rung word-list parity
(all 10 CHECK sites byte-identical, programmatically verified);
SA-C1 itself (the committed/published split — pre-commit failures
reclaim, post-commit failures keep).

**The register's standing rows (re-validated, unchanged)**: the
S-L2 residue (a rotation committing after the final re-check pass —
the advisory-lock provable closure stays a design wave the owner can
call; the fence + the 15-minute TTL remain the guarantees); the
populated-volume rehearsal (the owner's z-mirror — the rung to
apply: `scripts/apply_p288_rung.py`); the tax-owner ruling family;
FIN-01 netting; OPS-01 pagination; the bounded-batch row; the BCRS
component disclosure; the SB-I invariants; the dev-mirror posture
family (ignored by design); z-mirror (the owner's); Django 6.1
(skipped per instruction).

## §1 The remediation waves (executed in this order)

### Wave A — the reconciliation's own honesty (M-1, M-2, L-1, L-5; RED-first pytest)

**A2 is the wave's core — the unaudited-publish window closure.**
The design (four moves, one doctrine):

1. **The deferred reclaim**: `_publish_archive` gains
   `defer_reclaim: bool = False`; the recovery path passes True —
   the staging sibling's unlink moves OUT of the atomic to the
   caller's post-commit (best-effort, never a report-changer). The
   purge path (Phase 3, already post-commit) keeps the current
   shape. A link-then-commit-failure now leaves the final published
   AND the sibling surviving — exactly the state the next --verify
   can reconcile.
2. **The compensating arm**: the verify walk's ok arm extends —
   `target exists + digest ok + THIS row's digest-equal staging
   sibling present` is the interrupted-recovery shape: complete the
   audit (the same RETENTION_PURGE_RECOVERED payload, idempotent —
   no row exists for this `completes` id) and reclaim the sibling;
   report the row `recovered` (the reconciliation finishes what the
   crash interrupted). A sibling present WITH the row already landed
   (a crash between the commit and the post-commit reclaim) just
   reclaims and answers `ok`. Every durable publish is eventually
   audited — the docstring's corrected claim.
3. **The honest error copy**: the resumable arm's caller splits its
   catch arms — `reached_link` (set after the emit, before the
   link) distinguishes the pre-link truth ("no publish happened;
   re-run after the audit writer recovers" — the a4b contract
   UNCHANGED) from the post-link UNKNOWN ("the link may have landed
   un-audited; the staging sibling survives for the next --verify").
4. **The idempotency guard (L-1 folds in)**: both the resumable arm
   and the compensating arm check for an existing
   RETENTION_PURGE_RECOVERED row with `new_data->>'completes' ==
   row.id` inside the same transaction before emitting — the link
   always runs (the evidence outranks the row), the emit only when
   unclaimed. The practical racing window collapses; the residual
   duplicate (both racers check before either commits) is documented
   benign.

**A1 — the ok arm's symlink doctrine**: `target.is_symlink()`
routes to the `mismatched` arm BEFORE the digest read — a link
someone else owns never verifies green (the `_publish_archive`
guard's own doctrine, now enforced at the reconciliation side too).
The compensating arm inherits the guard for free (it sits behind
the ok arm's checks).

**A4 — the unreadable final**: `_rederive_file_digest` gains
`strict: bool = False`; the ok arm (and the compensating arm) call
it strict — an `OSError` routes the row to the `errors` arm (the
filesystem-failure vocabulary: "unreadable — permissions or volume
failure"), never "tamper or corruption". The sibling scan keeps the
suppressing default (its "" contract is load-bearing: not-a-match
never crashes the scan).

**The RED matrix (new file
`apps/backend/tests/security/test_reconciliation_honesty_p289.py`)**:
- a1a: a digest-equal SYMLINK at the final name answers mismatched
  (never ok) — the walk's own doctrine
- a2a: the interrupted-recovery shape (final present + digest ok +
  the sibling surviving + NO recovery row) — --verify completes the
  audit row + reclaims the sibling + answers recovered
- a2b: the same shape WITH the row already landed — --verify
  reclaims the sibling and answers ok (idempotent, no duplicate row)
- a2c: the deferred reclaim — a successful recovery leaves NO
  staging sibling (the post-commit unlink ran)
- a2d: the link-then-commit-failure shape (the atomic's commit
  forced to fail after the link) — the sibling SURVIVES, the row is
  absent, the errors arm names the UNKNOWN publish state; the NEXT
  --verify completes it (a2a's shape — the two-run closure proof)
- a2e: the emit-failure shape keeps the a4b contract verbatim (no
  publish happened; UNVERIFIABLE; the sibling survives) — the split
  never regresses the P288 proof
- a3a: two racing verify calls over the same interrupted shape —
  exactly ONE RETENTION_PURGE_RECOVERED row lands (the guard)
- a4a: an unreadable final (chmod 000) answers errors (the
  filesystem-failure vocabulary), never mismatched

### Wave B — the purge's own pre-flight + the classification doctrine (L-3, L-4, L-6, I-2; RED-first pytest)

- **B1**: `purge_return`'s Phase-0 pre-check becomes
  `os.path.lexists(final)` — a DANGLING symlink (or a live one) is
  the squatted-name refusal BEFORE the destructive phase: the typed
  RETENTION-PURGE-ARCHIVE-EXISTS, wording covering both shapes. The
  RED proof: a dangling symlink at the final name refuses with the
  return row STILL PRESENT (the pre-P289 shape commits the delete
  first).
- **B2**: the dry-run arm rehearses the cheap pre-flights — the
  return-id parse, `_get_return` + `check_purge_eligible`, the
  absolute-dir check, `is_dir`, and `lexists(final)` — refusing
  typed where the commit would refuse, and printing the resolved
  target path beside the existing copy. A green dry run is a
  faithful rehearsal of the commit's refusal classes. The happy-path
  copy stays (the P282 pins hold).
- **B3**: the unknown-age classification flips conservative —
  `except OSError: age = 0` (the in-flight arm: unknown age is
  possibly-live, NEVER "reclaim by hand"). The comment carries the
  honesty ("the stat failure's age is UNOBSERVED — the conservative
  bin").
- **B4**: the orphan walk compares `os.path.realpath` on both sides
  (the seen-set stores realpaths; the candidates resolve before the
  comparison) — a differently-spelled --archive-dir no longer
  yields false ORPHANs. The purge-side canonicalization
  (`Path(archive_dir).resolve()`) is DECLINED: the manifest's stored
  path is the operator's own spelling (deterministic, absolute —
  the relative refusal already guards CWD-dependence) and the
  verify-side realpath comparison closes the mismatch class without
  touching the statutory record's shape (the existing str(target)
  pins hold).

### Wave C — the machinery pre-flight + the auth seam + the copy (L-2, I-1, I-3, I-4; RED-first pytest)

- **C1**: `apply_p288_rung.py` gains the pre-flight version gate —
  BEFORE the DDL, read `core.schema_rung_history` (the stamper's
  own `_ordered_history_gate` conventions: the 42P01 fresh-boot
  pass-through, the `_version_tuple` numeric comparison); a volume
  carrying a NEWER rung skips the DDL entirely and exits 3 (the
  typed already-ahead posture — an old rung re-run can never narrow
  a newer volume's action vocabulary). Same-version (1.2.99)
  re-runs stay idempotent (the gate proceeds; the DDL re-derives
  the identical word set; the stamp's own exit-3 handling rides).
  The family note (p245–p287 siblings carry the same shape) is
  REGISTERED — this wave fixes the P288 script the mirror runs
  next, the family follows if the owner calls it.
- **C2**: the sid normalization — `sid_s = str(sid)` minted once at
  the sweep's top; the initial loop compares
  `payload.get("sid") is not None and str(payload.get("sid")) ==
  sid_s`; the re-check compares `_decode_lineage_sid(...) ==
  sid_s`. One comparison shape everywhere; the forged non-string
  sid shape is re-checked like any other.
- **C3**: the copy honesty — the command's help gains the explicit
  sentence ("--verify COMPLETES interrupted publishes — a mutating
  reconciliation, never a read-only walk"); `_recover_archive`'s
  docstring notes the org-row dependency (the recovery audit row
  anchors on the living org — a hard-deleted org is the permanent
  errors-arm shape, never a silent skip) and carries the corrected
  two-run claim from A2.

### Wave D — the doc honesty (the standing surfaces)

- `docs/DEPLOYMENT.md` §12/§13: the --verify reconciliation note
  gains the compensating-completion sentence (a crash between the
  link and the commit is closed by the NEXT --verify).
- `API_CLI_Usage_Guide.md`: the P289 Addendum (the reconciliation
  arms' new vocabulary: the symlink refusal, the UNKNOWN publish
  state, the unreadable-final errors arm, the dry-run's faithful
  rehearsal, the rung script's pre-flight gate).
- The dev-sandbox SKILL's P289 session notes (the lessons: the
  quoted-printable log convention re-learned at the probe; the
  canonical `=3D` normalisation is the ONLY token extraction shape
  that works).

### Wave E — the corpus re-pin (the measured counts land everywhere)

The measured counts (backend 4924 + N new rows; vitest 1389 holds;
e2e 86 holds; badge 6399 + N) land in: the status manifest,
README (badge, standing gate, the P289 Latest Milestone, the Overall
row), AGENTS/PAD (status lines, Key Metrics, Test Breakdown,
expected-output blocks), CLAUDE (Backend row, milestone header),
ledgersg_SKILL.md, the poster's 8 surfaces, both docker lines (the
runner's expect-lines, docker/README, the z-summary's P289 upstream
row + the session pointer session_584, the z-sandbox SKILL's target
sentence), the hostinger skill's figure rows, DEPLOYMENT §7/§9, the
API guide, CHANGELOG 3.111.0, `docs/session_584.md`,
`docs/P289_session584_completion_report.md`, the worklog, and the
p289 screenshot set (5 PIL-verified shots, the drawer contract
probe inside the capture).

## §2 The gates after (the wave's own acceptance)

| Gate | The bar |
| --- | --- |
| backend pytest | 4924 + the new RED→GREEN rows, ZERO-SKIP, the canonical bare-`pytest` scope |
| web vitest | 1389/1389 holds (no web surface change) |
| e2e | 86/86 (the canonical full runner; the 54th mobile-nav proof already executed pre-wave) |
| tsc / eslint / ruff ×3 / mypy | 0 / 0 / 0 / 0-0 + both pins hold (3428) |
| schema | **v1.2.99 HOLDS — NO rung** (every fix is service/command/script level; the compensating arm reuses RETENTION_PURGE_RECOVERED) |
| census | 48/158 HOLDS both DBs |
| badge | 6399 + the new rows |

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **The M-2 shape — deferred reclaim + compensating arm, not
   link-first.** Link-first-then-emit has the identical unaudited
   window (the link is not transactional in either order) and LOSES
   the a4b contract (an audit outage would publish first). The
   emit-first order + the deferred reclaim + the compensating arm
   closes the window in TWO runs (the crash leaves the sibling; the
   next --verify completes the audit) — the same resumable shape
   the two-phase purge itself uses. Accepted: a single --verify run
   cannot audit its own commit failure — the reconciliation is
   eventually-audited, never transactionally-audited.
2. **The compensating arm reports `recovered`, not a new arm.** A
   new report arm (TypedDict + print + exit vocabulary) buys
   nothing the `recovered` word doesn't already say — the row WAS
   recovered, by the next run instead of this one. Declined: the
   new arm.
3. **B4's purge-side canonicalization DECLINED** (§1 Wave B) — the
   realpath comparison at the verify side closes the false-orphan
   class without touching the statutory record's stored shape.
4. **C1 scoped to apply_p288_rung.py** — the script the z-mirror
   runs next; the p245–p287 siblings keep their shape (REGISTERED
   as the family note; no such volume exists today — 1.2.99 is the
   tip).
5. **L-1's residual duplicate documented benign** — the guard
   collapses the practical window; the airtight closure needs a
   unique constraint on `new_data->>'completes'` (a partial
   expression index — a schema rung for a Low is declined this
   wave; the duplicate row is provenance noise, never a wrong
   publish).
6. **No schema rung** — nothing in this wave moves a schema object;
   the vocabulary already carries RETENTION_PURGE_RECOVERED. A rung
   with no DDL is noise (the P287 precedent).

## §4 The REGISTERED items after P289 (the re-validation ledger)

| Item | Disposition |
| --- | --- |
| The S-L2 residue (the advisory-lock provable closure) | REGISTERED (a design wave the owner calls; the fence + the TTL remain the guarantees) |
| The apply-rung family's pre-flight gate (p245–p287 siblings) | REGISTERED (the family note; P288's script fixed this wave) |
| The recovery-row unique-completes constraint (the airtight L-1 closure) | REGISTERED (needs a rung; the duplicate is benign) |
| The populated-volume rehearsal | The owner's z-mirror (the rung: `scripts/apply_p288_rung.py`) |
| The tax-owner ruling family; FIN-01 netting; OPS-01 pagination; the bounded-batch row; the BCRS component disclosure | REGISTERED (unchanged) |
| The SB-I info family | REGISTERED (invariants; no action) |
| z-mirror rebuild; Django 6.1; branch protection | The owner's / skipped per instruction |
| The dev-mirror posture family | Ignored by design |
