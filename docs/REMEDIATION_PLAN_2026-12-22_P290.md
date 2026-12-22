# REMEDIATION PLAN — P290 (2026-12-22, session 586): the read's own honesty — the corrupt-final crash + the arms' liveness doctrine

> The inputs: the standing self-audit mandate re-run over the P289
> changeset (commit `b8894866` — the reconciliation honesty wave),
> audited twice (a fresh-eyes subagent pass + a personal source
> verification of every High/Medium/Low before planning — the High
> and the Medium both empirically confirmed, the High by the
> subagent's live probe, the Medium reproduced and the vacuous-pin
> find added by the personal pass). No new audit-report batch landed
> since the six 2026-12-21 reports (66 in `docs/AUDIT_INDEX.md` —
> stable, last re-pinned P286). The register's standing rows
> re-validated at HEAD `270e42cc` (the P289 diff touched only the
> retention/auth/rung surfaces — the REGISTERED families elsewhere
> hold).

## §0 The validation pass (every row re-checked at HEAD before planning)

| # | The finding (the audit's own words) | Verified at source | Disposition |
| --- | --- | --- | --- |
| F-1 (High) | `_rederive_file_digest(strict=True)` re-raises `ValueError`/`AttributeError` too — the docstring says "re-raises the OSError" but the except tuple is `(OSError, ValueError, AttributeError)`; a readable-but-CORRUPT final (non-JSON garbage, or valid-JSON-non-dict) raises `JSONDecodeError`/`AttributeError` past the ok arm's `except OSError`, past the per-row `except ValidationError/OSError`, past the command's `except LedgerSGException` — the whole `--verify` walk aborts mid-report with a raw traceback that does not even name the offending file. The canonical corruption shape (a readable, garbage final — the mismatched arm's core use case) regressed from a precise pre-P289 `MISMATCHED` to an unattributed crash | `retention_service.py:658-661` (the re-raise tuple) vs `:1146-1148` (the ok arm catches only OSError) vs `:1280-1285` (the per-row catches) + the subagent's live probe (a purged final overwritten with `"tampered - not json at all"` → `json.decoder.JSONDecodeError` aborts the command) | **Wave A1** |
| F-2 (Medium) | the compensating arm has NO liveness discriminator — the trigger is purely structural (final digest-ok + the digest-equal staging sibling present); a LIVE purge's own Phase-3 window (`os.link` landed, the unlink not yet) presents exactly this shape to a concurrent `--verify` → a spurious `RETENTION_PURGE_RECOVERED` CRITICAL row narrating an interruption that never happened + the false `RECOVERED` report line. The resumable arm has the SAME hole one phase earlier (the Phase-2-commit→Phase-3-link window: the final missing + the sibling present → the arm auto-publishes + emits the false-interrupted row). The debris walk's own A7 grace exists for exactly this class — the two verify arms never consult it | `retention_service.py:1155-1163` (the compensating trigger — no mtime check) + `:1209-1211` (the resumable trigger) vs `:1295-1318` (the grace lives only in the debris walk) + the subagent's monkeypatched `_fsync_dir` interleave (the racing verify printed RECOVERED for a purge that was never interrupted) | **Wave B** |
| F-2a (the personal pass's own find) | the P288 `a2a` dangling-symlink test's assertion is VACUOUS — `assert "mismatch" in msg.lower()` matches the exit summary's "0 mismatched" LABEL; the traced verdict is actually `1 unverifiable` (the errors arm with the UNKNOWN copy). The test's docstring claims "the row lands in mismatched" — the docstring-vs-behavior drift; the doctrinally correct arm for a squatted final name is MISMATCHED (the ok arm's own a1a doctrine: the evidence must BE at the final name) | traced live this session (the fixture re-run → "RETENTION-PURGE-VERIFY: 0 missing · 0 mismatched · 0 malformed · 1 unverifiable"); the routing: the resumable arm's `_publish_archive` EEXIST→symlink→`ValidationError` is swallowed by the arm's broad `except Exception` (reached_link=True) → the UNKNOWN copy | **Wave C1** (the pass-through + the strengthened pin) |
| F-3 (Low) | the dry-run comment overclaims — "a green dry run means the commit's pre-flight would pass too" is FALSE without `--archive-dir`: `preview_purge` returns `None` early (green — pinned by `test_b2d`) while the commit refuses (`RETENTION-PURGE-ARCHIVE` required); the dry run then prints "would … write the archive to the --archive-dir … pass --commit to apply" | `retention_purge_admin.py:377-384` (the comment) + `retention_service.py:734-735` (the early None) vs `:799-805` (the commit's required refusal) | **Wave D2** |
| F-4 (Low) | `preview_purge` duplicates the commit's validators with diverging ORDER (id/eligibility first vs the commit's dir-shape first) and diverging COPY (the RELATIVE message framed "the manifest must carry…" — the commit's context, not the dry run's) — parity guarded only per-class by separate tests; a future refusal class added to one path silently drifts | `retention_service.py:715-763` vs `:799-850` | **Wave D1** (the shared helper) |
| F-5 (Low) | the rung gate diverges from the "stamper's own conventions" it claims: (a) the psql call lacks `-v VERBOSITY=verbose` so the literal `42P01` match is DEAD at default verbosity (the exact trap the stamper's own P286/C1 comment documents); (b) no namespace discriminator — the stamper refuses a DAMAGED held volume (core schema present, ledger dropped — the P285 f3b exhibit) while the apply gate classifies it "fresh-boot" and runs the DDL; (c) the docstring's fourth verdict `"refused"` is NEVER returned (the code raises SystemExit inside the gate); (d) a malformed ledger row (`"1.2.99-beta"`, `"v1.2.99"`) raises an unhandled `ValueError` traceback from `max(versions, key=_version_tuple)` | `scripts/apply_p288_rung.py:135-161` vs `scripts/_stamp_schema_rung.py:93-126` (the stamper's VERBOSITY + the pg_namespace probe) | **Wave D3** |
| F-6 (Info) | the IN-FLIGHT print asserts an unobserved fact — "is younger than the grace window" for the UN-STATTABLE sibling (the service honestly classifies unknown-age; the command's copy lies about which bin) | `retention_purge_admin.py:267-276` vs `retention_service.py:1306-1314` | **Wave C2** (copy) |
| F-7 (Info) | the resumable arm's "publish state is UNKNOWN" copy is over-broad for the EEXIST-conflict shapes — a `ValidationError` from `_publish_archive` (the dangling-symlink squat, the different-content race) means OUR link PROVABLY did not land and the atomic rolled the emit back; the honest verdict is MISMATCHED (the final name is occupied by other content), never UNKNOWN | `retention_service.py:1236-1272` (reached_link set before the publish; the broad except swallows the ValidationError) | **Wave C1** (folds into F-2a) |
| F-8 (Info) | the help's "(it never deletes)" is false at the letter — both the resumable and the compensating arms unlink staging siblings (redundant hard links to a published inode; honest at the evidence grain, false to a literalist) | `retention_purge_admin.py:120-123` vs `:1199-1200` + `:1277-1278` | **Wave C3** (copy) |
| F-9 (Info) | the sid pair's residual asymmetry — `_decode_lineage_sid` filters FALSY (`str(sid) if sid else None`) while the initial loop guards `is not None`: an int-`0` twin of a string-`"0"` lineage is swept by the initial loop but not re-checked | `auth_service.py:1087` vs `:1140-1145` | **Wave D4** (the `is not None` alignment) |
| F-10 (Info) | the test-matrix gaps: no corrupt-but-readable-final test (the gap that let F-1 through — a4a covers only the chmod-000 OSError); the plan's a3a true-race pin was delivered sequentially (a2b) not as an interleave; the P288 a2b race-mock's single-positional signature TypeErrors on any future ok-arm reuse (the P289 `strict=True` call) | `test_reconciliation_honesty_p289.py` (13 rows) + `test_retention_purge_recovery_p288.py:281-320` | **Waves A/B** (the RED matrix closes each) |

**The clean seams (audited twice, no action)**: the deferred
reclaim's failure modes (`suppress(OSError)` + `missing_ok` —
self-healing through the next verify); `_recovery_row_claimed`'s
mechanics (the int-id JSONB match, the READ COMMITTED guarantee,
the documented-benign both-check-before-either-commits residual);
the compensating arm's transactional shape (the emit's own atomic,
the org-anchor guard, the broad-except audit-outage catch); the
`lexists` Phase-0 refusal (every legitimate shape held); the
ok-arm symlink guard; the realpath orphan comparison (the seen-set
populated before the per-row body); the unknown-age conservative
bin at the SERVICE level; the resumable arm's a4b pre-link truth;
the apply script's ordering + exit-3 semantics + the numeric
tuple comparison itself; the sid normalization's core claim; the
p112 broad-except freeze bump.

**The register's standing rows (re-validated, unchanged)**: the
S-L2 residue (the advisory-lock provable closure — a design wave
the owner calls); the apply-rung family's pre-flight gate
(p245–p287 siblings); the recovery-row unique-completes constraint
(needs a rung; the duplicate is benign); the populated-volume
rehearsal (the owner's z-mirror — the rung: `scripts/
apply_p288_rung.py`); the tax-owner ruling family; FIN-01 netting;
OPS-01 pagination; the bounded-batch row; the BCRS component
disclosure; the SB-I invariants; the dev-mirror posture family
(ignored by design); z-mirror (the owner's); Django 6.1 (skipped
per instruction).

## §1 The remediation waves (executed in this order)

### Wave A — the strict digest's own honesty (F-1, the High; RED-first pytest)

The fix is the except SPLIT the docstring always claimed: only the
READ failure re-raises when strict; the parse/shape failures fold
to `""` in every mode — a readable-but-corrupt final is the
MISMATCHED arm's own shape (the read SUCCEEDED, the content is
wrong — the tamper/corruption accusation the mismatched
vocabulary exists to make).

- **A1**: `_rederive_file_digest`'s except becomes two arms —
  `except OSError: if strict: raise; return ""` (the permissions
  wall / volume failure — the errors arm) and
  `except (ValueError, AttributeError): return ""` ALWAYS (the
  non-JSON garbage, the non-dict JSON — digest `""` → the
  mismatched arm through the existing comparison). The docstring
  states the split in so many words. The suppressing default stays
  load-bearing for the sibling scan.
- **The RED matrix** (in
  `apps/backend/tests/security/test_reconciliation_honesty_p289.py`'s
  family): a1b — a readable NON-JSON final answers `1 mismatched`
  (the walk completes, the exit message names the path, never a
  raw `JSONDecodeError`); a1c — a valid-JSON-but-non-dict final
  answers `1 mismatched`; the a4a control (the chmod-000 OSError →
  errors) re-runs green unchanged.

### Wave B — the arms' liveness doctrine (F-2 + the resumable twin; RED-first pytest)

The doctrine: **the verify arms never touch a possibly-live
purge's evidence** — the same sentence the debris walk's A7 grace
already enforces. Both arms consult the sibling's age before
firing; the crash shape is the OLD sibling (the operator re-runs
after the grace), the live shape is the YOUNG one (the purge's own
Phase 3 owns the publish and the unlink).

- **B1**: the helper `_sibling_is_possibly_live(path) -> bool` —
  `age < _STAGING_IN_FLIGHT_GRACE_SECONDS`, and an UN-STATABLE
  sibling answers True (unknown age is the conservative possibly-
  live bin — the B3 doctrine, one shape everywhere).
- **B2 (the compensating arm)**: a young `lingering` sibling →
  the row answers **ok** (the final IS there and digest-ok — the
  evidence verdict is true) + the sibling's name joins `in_flight`
  (the pending-completion visibility: the audit row is owed, the
  NEXT `--verify` after the grace completes it) + the sibling is
  left untouched. An old sibling → the current compensation.
- **B3 (the resumable arm)**: a young `sibling_match` → the row
  publishes NOTHING, emits NOTHING — the sibling's name joins
  `in_flight` (the purge may be RUNNING; its own Phase 3 owns the
  publish); the row answers no arm (the re-run after the grace
  resolves it either way). An old sibling → the current resume.
- **B4**: the `in_flight` list dedupes at the report assembly
  (sorted set — the debris walk can name the same sibling file);
  the summary line and the NOTICE copy stay.
- **B5 (the fixtures' honesty)**: both test files' `_stage_sibling`
  helpers stamp the sibling OLD (`now - grace - 60`) — every
  existing crash-shape fixture becomes the honest
  crash-observed-after-the-grace shape; the P288 a2b race-mock
  gains the `strict` kwarg (the F-10 fragility — the P289 ok-arm
  call shape).
- **The RED matrix**: b5a — the live-Phase-3 race (the monkeypatched
  `_fsync_dir` interleave, the subagent's technique): a purge
  mid-Phase-3 + a concurrent verify → the verify answers ok, ZERO
  `RETENTION_PURGE_RECOVERED` rows land, the purge completes and
  reclaims its own sibling; b5b — the fresh-sibling interrupted
  shape (the compensating side): the immediate verify answers ok +
  the sibling named in-flight (the completion pending); b5c — the
  after-grace verify completes the audit row (the two-run closure
  WITH the grace — the utime forward); b5d — the fresh-sibling
  resumable shape: the immediate verify answers in-flight, no
  publish, no row; b5e — the after-grace verify resumes (the
  publish + the row); b5f — the a3a true-race pin (the nested-verify
  interleave inside the monkeypatched emit: two racing verifies over
  the same interrupted shape → exactly ONE row); the backdated
  a2a/a2b/a2d/a2e/a4a/a4b/a2b-race pins re-run green.

### Wave C — the conflict arm's doctrine + the copy honesty (F-2a/F-7, F-6, F-8; RED-first pytest)

- **C1**: the resumable arm gains `except ValidationError: raise`
  BEFORE the broad `except Exception` — the typed conflict (the
  dangling-symlink squat at the final name, the EEXIST-with-
  different-content race) routes to the per-row `except
  ValidationError` → the MISMATCHED arm (the doctrinal verdict: the
  evidence must BE at the final name, never a link someone else
  owns; the atomic already rolled the emit back; the sibling
  survives). The emit path cannot raise `ValidationError` (the
  `AuditEventLog.emit` contract: None-or-re-raise of writer errors),
  so the pass-through is the publish's own conflicts only. The P288
  a2a pin STRENGTHENS from the vacuous `"mismatch" in msg.lower()`
  to `"1 mismatched"` — the docstring's claim becomes true.
- **C2 (F-6)**: the IN-FLIGHT copy — "is inside the grace window —
  a purge may be RUNNING (or the sibling's age is UNREADABLE — the
  conservative bin); do NOT reclaim it".
- **C3 (F-8)**: the help's parenthetical — "(it never deletes
  evidence — orphans and debris are only named; a staging sibling
  is reclaimed only after its publish is audited)".
- **The RED matrix**: c1a — the dangling-squat + digest-equal
  sibling answers `1 mismatched` (RED against the current
  `1 unverifiable`); c1b — the EEXIST-different-content race (the
  planted-landing mock, the a2b technique with UNEQUAL content)
  answers `1 mismatched` + the sibling survives.

### Wave D — the pre-flight parity + the machinery (F-3, F-4, F-5, F-9; RED-first pytest)

- **D1 (F-4)**: the shared `_preflight_paths(archive_dir, ret)`
  helper — the absolute check, the is_dir check, the `final`
  construction, the `lexists` squat refusal — called by BOTH
  `preview_purge` and `purge_return` (parity by construction; the
  commit's statutory message text wins; the preview's early
  no-dir green return and the commit's required-dir refusal stay
  at their own tops — the p282 contracts hold).
- **D2 (F-3)**: the dry-run arm — when `--archive-dir` is absent,
  the explicit line "the commit will refuse without --archive-dir
  (RETENTION-PURGE-ARCHIVE — the export-before-purge guarantee is
  structural)"; the comment scopes to "a green dry run WITH
  --archive-dir means the commit's pre-flight would pass too".
- **D3 (F-5)**: the rung gate's four fixes — (a) `-v
  VERBOSITY=verbose` on the ledger read (the `42P01` match goes
  LIVE — the stamper's own P286/C1 fix); (b) the namespace
  discriminator (the undefined-relation case probes
  `pg_namespace` for `core`: absent → the genuine fresh-boot;
  present → the DAMAGED held volume → `"refused"`); (c) the gate
  RETURNS `"refused"` and `apply()` owns the typed exit (the
  docstring's fourth verdict becomes true); (d) the version-parse
  wrap (a malformed row → the typed exit NAMING the row, never a
  raw `ValueError` traceback).
- **D4 (F-9)**: `_decode_lineage_sid`'s filter aligns to
  `is not None` — the int-`0` twin re-checks like the initial loop
  (one comparison shape, now literally everywhere).
- **The RED matrix**: d1a — the no-dir dry run names the commit's
  refusal (the copy line); d1b — the validator parity (a bad-id +
  relative-dir input: the preview and the commit answer the SAME
  typed code for the shared classes); d3a — the damaged-volume
  shape (the monkeypatched psql: the 42P01 ledger read + the
  present core namespace → `refused`, exit 1 — never fresh-boot);
  d3b — the malformed version row (`1.2.99-beta` → the typed exit
  naming the row); d4a — the int-`0` sid twin: `_decode_lineage_sid`
  answers `"0"` and the re-check catches what the initial loop
  swept.

### Wave E — the doc honesty + the corpus re-pin (the standing surfaces)

- `docs/DEPLOYMENT.md` §12: the reconciliation note gains the
  grace sentence (the arms defer to a possibly-live purge; an
  interrupted publish's audit completion rides the next `--verify`
  after the 15-minute grace).
- `API_CLI_Usage_Guide.md`: the P290 Addendum (the corrupt-final
  MISMATCHED verdict; the in-flight manifest rows + the re-run
  instruction; the conflict arm's MISMATCHED routing; the dry-run's
  no-dir line; the rung gate's damaged-volume refusal).
- The corpus re-pin: the measured counts land everywhere (the
  manifest, README badge + milestone, AGENTS/PAD status lines +
  expected-output blocks, CLAUDE, ledgersg_SKILL.md, the poster,
  both docker lines, DEPLOYMENT §7, CHANGELOG 3.112.0, the session
  log, the completion report, the worklog) + the p290 screenshot
  set.

## §2 The gates after (the wave's own acceptance)

| Gate | The bar |
| --- | --- |
| backend pytest | 4943 + the new RED→GREEN rows, ZERO-SKIP, the canonical bare-`pytest` scope |
| web vitest | 1389/1389 holds (no web surface change) |
| e2e | 86/86 (the canonical full runner; the 55th mobile-nav proof already executed pre-wave) |
| tsc / eslint / ruff ×3 / mypy | 0 / 0 / 0 / 0-0 + both pins hold (3428) |
| schema | **v1.2.99 HOLDS — NO rung** (every fix is service/command/script level; the P287 precedent) |
| census | 48/158 HOLDS both DBs |
| badge | 6418 + the new rows |

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **The grace trade (B2/B3)**: an immediate post-crash `--verify`
   no longer completes the audit row — the completion rides the
   next verify after the 15-minute grace. Accepted: a false
   "interrupted" CRITICAL row on the append-only audit trail is
   PERMANENT statutory noise (it cannot be deleted); a delayed
   bookkeeping row is honest, self-healing, and operator-visible
   (the in-flight NOTICE names the sibling and the re-run
   instruction). The A7 debris-walk precedent made the identical
   trade for the identical window.
2. **The in-flight reuse, not a new arm** (the P289 decision-2
   precedent): the manifest-row pending state rides the existing
   `in_flight` list (deduped) — the summary line and the NOTICE
   copy already say exactly what the operator must know.
3. **C1's pass-through is safe by contract**: `AuditEventLog.emit`
   never raises `ValidationError` (None-or-re-raise of writer
   errors — IntegrityError/RuntimeError/OSError classes), so the
   `except ValidationError: raise` routes only the publish's own
   typed conflicts to the doctrinal MISMATCHED arm.
4. **The a2a pin strengthens** from the vacuous substring to
   `"1 mismatched"` — the P288 docstring's claim was aspirational;
   the behavior was UNVERIFIABLE (the personal trace); the wave
   makes the docstring true rather than weakening the pin.
5. **D1 keeps the preview's no-dir green** (the p282 no-as-user +
   no-dir contract): the parity is for the SHARED refusal classes;
   the required-dir refusal stays the commit's own and the dry run
   DISCLOSES it (D2) — the rehearsal is faithful by construction
   for everything the two paths share.
6. **No schema rung** — nothing in this wave moves a schema
   object; the vocabulary already carries every word used (the
   P287 precedent: a rung with no DDL is noise).

## §4 The REGISTERED items after P290 (the re-validation ledger)

| Item | Disposition |
| --- | --- |
| The S-L2 residue (the advisory-lock provable closure) | REGISTERED (a design wave the owner calls; the fence + the TTL remain the guarantees) |
| The apply-rung family's pre-flight gate (p245–p287 siblings) | REGISTERED (the family note; P288's script hardened again this wave) |
| The recovery-row unique-completes constraint (the airtight L-1 closure) | REGISTERED (needs a rung; the duplicate is benign; the b5f pin proves the practical guard) |
| The populated-volume rehearsal | The owner's z-mirror (the rung: `scripts/apply_p288_rung.py`) |
| The tax-owner ruling family; FIN-01 netting; OPS-01 pagination; the bounded-batch row; the BCRS component disclosure | REGISTERED (unchanged) |
| The SB-I info family | REGISTERED (invariants; no action) |
| z-mirror rebuild; Django 6.1; branch protection | The owner's / skipped per instruction |
| The dev-mirror posture family | Ignored by design |
