# Session 584 — P289: the reconciliation's own honesty — the unaudited-publish window's closure + the walk's doctrine gaps

> The plan: `docs/REMEDIATION_PLAN_2026-12-22_P289.md`. The input:
> the standing self-audit mandate re-run over the P288 changeset
> (commit `386ad4e3` — the recovery machinery + the seam tails +
> S-L2's re-check), audited twice (a fresh-eyes subagent pass + a
> personal source verification of every Medium/Low before planning).
> **2 Medium, 6 Low, 4 Info — zero Critical/High** (the P288 core
> itself held: the committed/published split, the bounded re-check,
> the rowcount promote, the rung word parity all audited clean).
> No new audit-report batch landed (the six 2026-12-21 reports stay
> the baseline, 66 in `docs/AUDIT_INDEX.md`). Every row re-validated
> at HEAD `90d71986` before planning.

## The environment + the mobile-nav proof (pre-wave)

The sandbox survived: PG 17 (both DBs at v1.2.99, census 48/158),
Redis, the backend (:8000, healthy) and the web dev server (:3000)
all live. The **54th consecutive** mobile-nav no-Tailwind-v4-bug
proof executed pre-wave: the 17/17 probe
(`scripts/mobile-nav-audit.js`) + the live drawer contract
(`transition-property: transform, translate, visibility`, 9 links in
the open drawer at 375×812 — minted through the API's
register→verify→login chain; the probe's own lesson: the console
email backend's quoted-printable `=3D` token encoding needs the
canonical bootstrap-script normalisation, a raw grep finds a
truncated token).

## The self-audit's finds (the P288 wave's own seams)

1. **MEDIUM — the walk's symlink doctrine gap**: the verify walk's
   ok arm blessed a digest-equal SYMLINK at the final name — the
   exact layout `_publish_archive`'s own P288 guard rejects ("the
   evidence must BE at the final name, never merely reachable
   through a link someone else owns").
2. **MEDIUM — the unaudited-publish window**: `_publish_archive`
   unlinked the staging sibling INSIDE the recovery's atomic, so a
   link-then-commit-failure published durably with the
   `RETENTION_PURGE_RECOVERED` emit rolled back — and the
   docstring's claim ("--verify re-reports the row; the sibling
   survives") was false on both counts; the errors-arm copy "no
   publish happened" was false for the post-link shapes.
3. **LOW family** — the purge's Phase-0 symlink-blindness (a
   DANGLING symlink passed `exists()`, the delete committed, the
   squat discovered only at the publish); the dry run's unfaithful
   rehearsal (the P288 archive-dir refusals never previewed); the
   unknown-age debris classification ("reclaim by hand" for an
   UNOBSERVED mtime); the racing-verify duplicate recovery rows; the
   unreadable final accused of "tamper or corruption"; the orphan
   walk's un-normalized path comparison; the rung script's
   DDL-before-ahead-check (a newer volume silently narrowed, exit 0).
4. **INFO family** — the sid comparison's two shapes (raw vs
   stringified — a str-twin lineage of an int-sid replay slipped
   both loops); the recovery row's org dependency undocumented; the
   `--verify` mutating verb undisclosed in the help's headline.

## The waves (all TDD: 16 RED observed, then GREEN; 3 controls green throughout)

- **Wave A — the reconciliation's own honesty (the two Mediums)**:
  the ok arm's symlink guard (MISMATCHED, never ok); the
  **deferred reclaim** (`_publish_archive(defer_reclaim=True)` —
  the sibling's unlink moves past the commit) + the **compensating
  arm** (a digest-ok final with its surviving sibling + no recovery
  row is the interrupted shape — the NEXT `--verify` completes the
  audit row itself and reclaims; a row already landed just reclaims,
  answering ok) + the **honest error copy** (the `reached_link`
  split: pre-link failures keep the a4b "no publish happened" truth
  verbatim; post-link failures say the publish state is UNKNOWN) +
  the **idempotency guard** (both arms check
  `new_data->>'completes'` before emitting — the racing-verify
  duplicate window collapses; the residual both-check-before-
  either-commits duplicate is documented benign). L-5 folds in:
  `_rederive_file_digest(strict=True)` — an unreadable final
  answers the errors arm (UNVERIFIABLE), never a tamper accusation
  without a read.
- **Wave B — the purge's own pre-flight + the classification
  doctrine**: `os.path.lexists` at Phase 0 (a dangling symlink is
  the typed refusal BEFORE the destructive delete — the return row
  survives); the dry run's faithful rehearsal (the new
  service-level `preview_purge` runs the commit's own cheap
  validators; the p282 no-`--as-user` contract holds); the
  unknown-age flip (`except OSError: age = 0` — IN-FLIGHT, the
  conservative bin); the orphan comparison's realpath
  normalisation on both sides (the purge-side canonicalization
  DECLINED — the manifest's stored path is the operator's own
  spelling; the verify-side normalisation closes the class without
  touching the statutory record).
- **Wave C — the machinery pre-flight + the auth seam + the copy**:
  `apply_p288_rung.py`'s **pre-flight version gate** (the ledger is
  read BEFORE the DDL — a newer-rung volume is SKIPPED, exit 3, the
  typed no-op; same-version re-runs stay idempotent; the fresh-boot
  42P01 path proceeds; the numeric `_version_tuple` comparison
  '1.2.100' > '1.2.99', never the lexical text max); the sid
  normalization (`sid_s = str(sid)` — one comparison shape
  everywhere); the copy honesty (the help's MUTATING-reconciliation
  sentence; the emit's docstring notes the org-row dependency and
  the corrected two-run claim).

## The gates (measured, all green)

- **pytest 4943/4943** (4924 + 19; ZERO-SKIP, the canonical
  bare-`pytest` scope) — the first full run's stragglers triaged
  in-step (see the completion report).
- **vitest 1389/1389** (169 files — no web surface change; the
  standing suites re-run green as the proof).
- **tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3428/3428** (both
  pins hold — the new lanes land typed clean; the +1 straggler
  fixed at source, never re-pinned).
- **schema v1.2.99 HOLDS** (NO rung — every fix is
  service/command/script level; the compensating arm reuses
  RETENTION_PURGE_RECOVERED; a rung with no DDL is noise — the
  P287 precedent) · **census 48/158 HOLDS** (both DBs).
- **e2e 86/86** (the canonical full runner, POST-CHANGE against the
  remediated backend).
- The 5-shot p289 screenshot set PIL-verified (login, dashboard,
  reports, mobile-dashboard, mobile-nav-open) with the drawer
  contract probe inside the capture.

## The corpus re-pin

The manifest (4943/1389/86, badge 6418, P289, session_584) + README
(badge, the standing gate, the P289 Latest Milestone, the Overall
row, the expected-output lines, the orchestrator comment, the
footer) + AGENTS/PAD (the status lines, the expected-output blocks)
+ CLAUDE (the Backend row, the milestone header + body) +
ledgersg_SKILL.md (the headline swap, version 2.73.0) + the
poster's 8 surfaces + both docker lines (the runner's expect-lines,
docker/README, the z-summary's P289 upstream row + the labels, the
z-sandbox SKILL's target sentence) + the hostinger skill's figure
rows + DEPLOYMENT (§7 expected, §12 the reconciliation note, §13
holds) + the API guide's P289 Addendum + CHANGELOG 3.111.0 + the
dev-sandbox SKILL's P289 session notes + this session log + the
worklog + the completion report.

## The register after P289

The S-L2 residue (a rotation committing after the final re-check
pass; the advisory-lock provable closure) stays REGISTERED — a
design wave the owner can call. The apply-rung family's pre-flight
gate (the p245–p287 siblings) is REGISTERED as the family note
(P288's script fixed this wave — the script the mirror runs next).
The recovery-row unique-completes constraint (the airtight L-1
closure) is REGISTERED (needs a rung; the duplicate is benign). The
populated-volume rehearsal rides the owner's z-mirror. The
tax-owner ruling family, FIN-01 netting, OPS-01 pagination, the
bounded-batch row, and the BCRS component disclosure stay
REGISTERED. The SB-I info family stays REGISTERED as invariants.
The dev-mirror posture family stays ignored-by-design; z-mirror
stays the owner's; Django 6.1 stays skipped.
