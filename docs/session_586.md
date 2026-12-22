# Session 586 — P290: the read's own honesty — the corrupt-final crash + the arms' liveness doctrine

> The plan: `docs/REMEDIATION_PLAN_2026-12-22_P290.md`. The input:
> the standing self-audit mandate re-run over the P289 changeset
> (commit `b8894866` — the reconciliation honesty wave), audited
> twice (a fresh-eyes subagent pass + a personal source
> verification of every High/Medium/Low before planning — the High
> and the Medium both empirically confirmed, the High by the
> subagent's live probe, the Medium reproduced and the vacuous-pin
> find added by the personal pass). **1 High, 1 Medium, 3 Low,
> 5 Info — zero Critical** (the P289 core held: the deferred
> reclaim, the idempotency guard, the lexists pre-flight, the
> numeric tuple comparison all audited clean; the one High lived
> in P289's own L-5 fix). No new audit-report batch landed (the
> six 2026-12-21 reports stay the baseline, 66 in
> `docs/AUDIT_INDEX.md`). Every row re-validated at HEAD
> `270e42cc` before planning.

## The environment + the mobile-nav proof (pre-wave)

The sandbox survived: PG 17 (both DBs at v1.2.99, census 48/158 —
the 47-tables-plus-one-view shape), Redis, the backend (:8000,
healthy) and the web dev server (:3000) all live. The **55th
consecutive** mobile-nav no-Tailwind-v4-bug proof executed
pre-wave: the 17/17 probe (`scripts/mobile-nav-audit.js`) + the
live drawer contract (`transition-property: transform, translate,
visibility`, 9 links in the open drawer at 375×812 — minted
through the API's register→confirm→login chain with the canonical
`=3D` normalisation; the probe's own lesson this wave: the link
count selector is `aside a:visible` — the brand logo link rides
the same aside, a `nav a` selector finds only 8).

## The self-audit's finds (the P289 wave's own seams)

1. **HIGH — the strict digest re-raised more than it declared**:
   `_rederive_file_digest(strict=True)`'s except tuple covered
   `(OSError, ValueError, AttributeError)` while the docstring
   said "re-raises the OSError" — a readable-but-CORRUPT final
   (non-JSON garbage raised `JSONDecodeError`, valid-JSON-non-dict
   raised `AttributeError`) sailed past the ok arm's
   `except OSError`, past the per-row catches, past the command's
   `except LedgerSGException` — the whole `--verify` walk aborted
   mid-report with a raw traceback that did not even name the
   offending file. The canonical corruption shape (the mismatched
   arm's core use case) had regressed to an unattributed crash.
2. **MEDIUM — the arms had no liveness discriminator**: the
   compensating arm fired on any digest-equal surviving sibling
   (no mtime consultation) and the resumable arm on any
   digest-equal survivor — a LIVE purge's own Phase-3 window (the
   link landed, the unlink pending; empirically reproduced with a
   `_publish_archive` interleave) or the Phase-2-commit→Phase-3-
   link window presented exactly the interrupted-recovery shape,
   landing a spurious `RETENTION_PURGE_RECOVERED` CRITICAL row
   narrating an interruption that never happened — permanent
   statutory noise on the append-only trail.
3. **The personal pass's own find — the vacuous a2a pin**: the
   P288 dangling-symlink test asserted `"mismatch" in
   msg.lower()` — which matched the exit summary's "0 mismatched"
   LABEL while the row actually answered `1 unverifiable` (traced
   live this session). The docstring claimed "the row lands in
   mismatched"; the doctrinally correct arm for a squatted final
   name is MISMATCHED.
4. **LOW family** — the dry-run's "a green dry run means the
   commit's pre-flight would pass too" comment (false without
   `--archive-dir`); the preview/commit validator duplication
   (diverging order and copy — the parity-drift risk); the rung
   gate's dead `42P01` match (no `VERBOSITY=verbose`), the missing
   damaged-volume discriminator (the P285 f3b exhibit classified
   "fresh-boot"), the never-returned `"refused"` verdict, and the
   unhandled `ValueError` on a malformed ledger row.
5. **INFO family** — the IN-FLIGHT "is younger than" copy for the
   unstat-able shape; the UNKNOWN copy over-broad for the
   EEXIST-conflict shapes; the "(it never deletes)" literal
   falsity; the sid falsy asymmetry (an int-`0` twin); the
   test-matrix gaps (the corrupt-final row that would have caught
   the High; the a3a true-race pin; the a2b mock's `strict`
   fragility).

## The waves (all TDD: 16 RED observed, then GREEN; b5f the a3a control green throughout)

- **Wave A — the strict digest's own honesty (the High)**: the
  except SPLIT the docstring always claimed — `except OSError:
  if strict: raise` (the read failure → the errors arm) and
  `except (ValueError, AttributeError): return ""` ALWAYS (the
  corrupt-content class → the MISMATCHED verdict through the
  caller's comparison — the read succeeded, the content is wrong).
- **Wave B — the arms' liveness doctrine (the Medium)**: the new
  `_sibling_is_possibly_live` helper (the debris walk's own A7
  grace; an unstat-able sibling answers possibly-live — the B3
  conservative doctrine). The compensating arm: a young sibling →
  the row answers **ok** (the final IS published and digest-ok)
  + the sibling named in-flight + never touched. The resumable
  arm: a young sibling → publish nothing, emit nothing, the
  sibling named in-flight with the re-run instruction. The
  interrupted publish's completion/resume lands on the NEXT
  `--verify` after the grace window — the trade the A7 debris
  walk always made (a false-interrupted CRITICAL row is permanent
  noise; a delayed bookkeeping row is honest and self-healing).
  The `in_flight` list dedupes at the report assembly. The b5f
  row delivers the P289 plan's a3a true-race pin (the
  post-commit interleave: exactly ONE row).
- **Wave C — the conflict arm's doctrine + the copy honesty**:
  the resumable arm's `except ValidationError: raise` before the
  broad except — the publish's typed conflicts (the dangling-symlink
  squat, the EEXIST-different-content race) route to the per-row
  MISMATCHED arm (the emit path cannot raise ValidationError by
  the `AuditEventLog` contract); the P288 a2a pin STRENGTHENS to
  `"1 mismatched"`; the IN-FLIGHT copy covers the unknown-age
  shape; the help's "(it never deletes)" scopes to the evidence
  grain.
- **Wave D — the pre-flight parity + the machinery**: the dry
  run's no-dir DISCLOSURE line; the shared `_preflight_paths`
  helper (the preview and the commit answer the same typed
  refusals in the same order — parity by construction); the rung
  gate's four fixes (`VERBOSITY=verbose`, the namespace
  discriminator → `"refused"`, apply() owning the exit, the
  malformed-row typed exit naming the row); the sid falsy
  alignment (`is not None`).
- **The fixtures' own honesty**: the three retention test files'
  `_stage_sibling` helpers stamp the sibling past the grace (the
  honest crash-observed-after-the-window shape); the a2b race
  mock carries the `strict` kwarg; the a1a crash fixture ages its
  real staging file; a7a's live-purge sibling stages bare.
- **The Docker family's own find (the standing maintenance
  pass)**: `tests/check_docker_health.py`'s P263 apply-path-stamp
  probe pinned the literal `'1.2.96'` while the initdb arming
  block derives the version dynamically from the schema banner —
  every fresh volume booted at v1.2.97+ would have FAILED the
  health check on the environment. The probe now derives the same
  value the same way (the regex-validated banner triplet,
  fail-closed on a missing banner).

## The gates (measured, all green)

- **pytest 4960/4960** (4943 + 17; ZERO-SKIP, the canonical
  bare-`pytest` scope) — the first full run's 4 corpus-pin
  stragglers (the poster/plan-name/version-cell surfaces) triaged
  in-step by the corpus re-pin, the definitive re-run green.
- **vitest 1389/1389** (169 files — no web surface change; the
  first run's single flake re-run green in isolation and in the
  full suite).
- **tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3428/3428** (both
  pins hold).
- **schema v1.2.99 HOLDS** (NO rung — every fix is
  service/command/script level; the P287 precedent) · **census
  48/158 HOLDS** (both DBs).
- **e2e 86/86** (the canonical full runner, POST-CHANGE against
  the restarted P290 backend).
- The 5-shot p290 screenshot set PIL-verified (login, dashboard,
  reports, mobile-dashboard, mobile-nav-open) with the drawer
  contract probe inside the capture (the login shot is
  byte-identical to p289's — no web-surface change, the
  deterministic static page; verified non-blank).

## The corpus re-pin

The manifest (4960/1389/86, badge 6435, P290, session_586) + README
(badge, the standing gate, the P290 Latest Milestone, the Overall
row, the Backend Suite row, the docker-gate comment, the
expected-output head, the footer version cell) + AGENTS/PAD (the
header status lines, the Test Coverage + Total Passing rows, the
Backend rows, the expected-output heads, the Version cells
3.112.0) + CLAUDE (the Backend row, the milestone prepend) +
ledgersg_SKILL.md (the headline swap, 2.74.0) + the poster's 8
surfaces + both docker lines (the runner's expect-lines ×2,
docker/README, the z-summary's expect-lines + manifest rows + the
P290 upstream row, the z-sandbox SKILL's target sentence) + the
hostinger skill's figure rows + DEPLOYMENT (§7 expected, §12 the
grace sentence) + the API guide's P290 Addendum + Last Updated +
CHANGELOG 3.112.0 + the dev-sandbox SKILL's P290 session notes +
this session log + the completion report + the worklog.

## The register after P290

The S-L2 residue (a rotation committing after the final re-check
pass; the advisory-lock provable closure) stays REGISTERED — a
design wave the owner can call. The apply-rung family's pre-flight
gate (the p245–p287 siblings) stays REGISTERED (P288's script
hardened AGAIN this wave — the damaged-volume discriminator joins
the version gate). The recovery-row unique-completes constraint
stays REGISTERED (needs a rung; the duplicate is benign; the b5f
pin proves the practical guard collapses the racing window). The
populated-volume rehearsal rides the owner's z-mirror (NO rung to
apply — the volumes stay at v1.2.99). The tax-owner ruling
family, FIN-01 netting, OPS-01 pagination, the bounded-batch row,
and the BCRS component disclosure stay REGISTERED. The SB-I info
family stays REGISTERED as invariants. The dev-mirror posture
family stays ignored-by-design; z-mirror stays the owner's;
Django 6.1 stays skipped.
