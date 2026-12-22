# REMEDIATION PLAN — P291 (2026-12-22, session 588): the report's own coherence — the shared stamper's typed exit + the one-report-one-verdict doctrine

> The inputs: the standing self-audit mandate re-run over the P290
> changeset (commit `ea3d5c60` — the read's own honesty wave),
> audited twice (a fresh-eyes subagent pass over each family + a
> personal source verification of every Medium/Low before planning —
> the Medium and all four Lows confirmed at source by the personal
> pass, line by line). **1 Medium, 4 Low, 11 Info — zero Critical,
> zero High** (the P290 core held: the except-split audited clean at
> all three call sites, the liveness doctrine calibrated at one
> constant, the ValidationError pass-through structurally safe by
> AST-verified per-row catch, the preflight parity complete, the
> health probe's dynamic derivation true). No new audit-report batch
> landed since the six 2026-12-21 reports (66 in
> `docs/AUDIT_INDEX.md` — stable, last re-pinned P286). The
> register's standing rows re-validated at HEAD `2e00c07c` (the P290
> diff touched only the retention/auth/rung/docker-health surfaces —
> the REGISTERED families elsewhere hold).

## §0 The validation pass (every row re-checked at HEAD before planning)

| # | The finding (the audit's own words) | Verified at source | Disposition |
| --- | --- | --- | --- |
| G-1 (Medium) | the malformed-version typed guard was added to the rung gate only; the stamper (the SHARED writer every apply script imports) still crashes raw — `_stamp_schema_rung.py:196`'s `latest = max(existing, key=_version_tuple)` has no try/except while `apply_p288_rung.py:202-214` answers the typed `SystemExit` naming the row. `_pre_flight_gate` exists in ONE file (`rg -l _pre_flight_gate scripts/*.py` → apply_p288_rung.py only); ten-plus older apply scripts (p258…p286) import the stamper directly and the standalone re-stamp (`main()`) hits the same line — a malformed ledger row (`1.2.99-beta`) still produces an unhandled `ValueError` traceback on a statutory record, the exact class P290/D3 claims to have closed | `scripts/_stamp_schema_rung.py:193-196` (the bare max) vs `scripts/apply_p288_rung.py:202-214` (the typed guard) + the importer census | **Wave A1** |
| F-1 (Low) | one sibling can land in BOTH `in_flight` AND `debris` in a single report: the manifest arms stat the sibling during the rows loop (`:1198`/`:1260` — young → `in_flight`), the debris walk re-stats it after (`:1357-1380` — aged → `debris`); an age in `[900s − walk_tail, 900s)` at the arm's stat crosses the boundary before the walk's stat. The B4 dedup (`:1394`) collapses duplicates WITHIN `in_flight` only — nothing removes the name from `debris`. The command then prints BOTH "do NOT reclaim it" (IN-FLIGHT) and "reclaim by hand" (DEBRIS) for the same file; in the resumable-young shape the sibling is the ONLY copy of the evidence | `retention_service.py:1184-1199` + `:1248-1260` (the arms' stats) vs `:1357-1380` (the walk's re-stat) vs `:1394` (the one-sided dedup) | **Wave B1** |
| F-1a (the adjacent note, pre-P290 but the same family) | the resumable arm's ABSTENTION shapes leave the sibling surviving BY DOCTRINE while the debris walk invites its destruction: the audit-outage errors arm (`:1312-1334` — "the staging sibling survives for the next --verify") and the anchor-less arm (`:1261-1265`) both abstain with the final MISSING and the sibling AGED (the young check at `:1248` fires first), and the debris walk then names the same file "no manifest row needs → reclaim by hand" — the manifest row's ONLY evidence, one report contradicting itself. Pre-P290 (both arms predate the wave) but exactly the F-1 class | `retention_service.py:1246-1265` + `:1312-1334` (the abstentions) vs the command's debris copy (`retention_purge_admin.py`'s "reclaim by hand" line) | **Wave B2** |
| G-2 (Low) | a FAILED namespace probe is reported as a VERIFIED damaged volume: `apply_p288_rung.py:179-191` — when the probe itself errors (returncode ≠ 0, e.g. a transient connection drop between the two subprocess calls), `core_schema_absent` is False and the print asserts "the core schema is present … a DAMAGED held volume" as fact. Still fail-closed `refused` (safe direction) but the copy misattributes a probe failure to the diagnosis. The stamper's own probe (`_stamp_schema_rung.py:124-185`) has the IDENTICAL conflation — the family fix lands in both | `apply_p288_rung.py:171-191` + `_stamp_schema_rung.py:117-185` | **Wave D** |
| G-3 (Low) | the health probe's banner derivation diverges in mechanism from the "identical derivation" its docstring claims: `check_docker_health.py:312` reads the FIRST 4096 BYTES (`handle.read(4096)`) while `02-test-db.sh` greps the whole file and the stamper reads `read_text()` — a header ever growing past 4096 bytes answers `"unknown"` → a false-UNHEALTHY on a healthy volume while initdb still arms correctly (fail-closed, but a false alarm) | `check_docker_health.py:295-321` vs `docker-initdb/02-test-db.sh:108` + `_stamp_schema_rung.py:32` | **Wave E1** |
| G-4 (Low) | fail-closed has a hole: `check_docker_health.py:314` catches `OSError` only — a non-UTF-8 first 4096 bytes raises `UnicodeDecodeError` (a `ValueError`, not an `OSError`) as an UNHANDLED TRACEBACK AT IMPORT TIME (the function's result is consumed at module level, `:329`), not the documented `"unknown"` fallback. Latent (the committed file is UTF-8) | `check_docker_health.py:309-321` + `:327-332` | **Wave E2** |
| F-2 (Info) | the compensating arm's audit completion defers UNBOUNDEDLY under mtime refresh (a touched sibling answers possibly-live forever; the owed `RETENTION_PURGE_RECOVERED` row never emits) — the conservative trade, consistent with the A7 doctrine's identical property, but the helper's docstring does not state it | `retention_service.py:1184-1199` + `:1053-1070` | **Wave B3** (docstring) |
| F-3 (Info) | the resumable arm's `except ValidationError: raise` relies on the "emit cannot raise ValidationError" contract being true FOREVER — if a future `AuditEventLog.emit` change raised it, an audit outage would misroute to the MISMATCHED arm: a false tamper claim, the exact doctrine violation P289/A4 fixed. The discriminator is already in the code: the emit block runs BEFORE `reached_link = True` (`:1285`), so `not reached_link` names the emit side provably | `retention_service.py:1275-1304` + the `AuditEventLog.emit` trace (`audit_event_log.py:142-218`) | **Wave C1** (the reached_link guard) |
| F-4 (Info) | doc nits: `:1058` names the A7 grace as the "orphan/debris" split (A7 governs the IN-FLIGHT/debris split; orphans have no grace); the in_flight docstrings (`:47-51`, `:1093`) say "younger than the grace window" but post-P290 the arms also carry the UNSTAT-ABLE conservative bin | `retention_service.py:1057-1058` + `:47-51` + `:1093` | **Wave B3** (docstrings) |
| F-5 (Info) | the dry-run disclosure names the service's refusal code (`RETENTION-PURGE-ARCHIVE`) while the operator actually hits the COMMAND's earlier gate (`:349-356` — the service layer is unreachable via the command when the gate fires first); the comment's "Without --archive-dir the dry run stays green" is imprecise (preview runs the id/eligibility validators BEFORE the no-dir early return — a bad id still raises) | `retention_purge_admin.py:405-413` + `:381-392` vs `retention_service.py:788-791` | **Wave E3** (copy) |
| F-6 (Info) | the in_flight dedup collapses same-basename siblings across directories — structurally impossible to lose a real row (the staging glob is row-scoped, one APPLIED row per return, two rows can never share a digest); identical evidence bytes, identical instruction | `retention_service.py:1394` | No action (verified benign) |
| G-5 (Info) | the `fullmatch` re-validation after a `[0-9.]+` capture group is unreachable-false — harmless belt-and-braces | `check_docker_health.py:319-320` | No action (defense-in-depth stays) |
| G-6 (Info) | the health probe's "unknown" path fails with "(a stale volume — reinit or re-run the schema)" — misattributing a banner-parse failure to a stale volume; the copy should name the real cause | `check_docker_health.py:1077-1083` | **Wave E3** (copy) |
| G-7 (Info) | the malformed-row exit names the WHOLE ledger list (`{versions!r}`), not the offending rows — the docstring's "naming the row" is satisfied loosely; a long ledger buries the value | `apply_p288_rung.py:209-214` | **Wave A2** (both exits iterate per-row) |
| G-8 (Info) | `-v VERBOSITY=verbose` on the namespace probe is inert (the probe decides on returncode/stdout) — mirrors the stamper's own convention; harmless consistency | `apply_p288_rung.py:174` | No action (family convention) |
| G-9 (Info) | the logout fence still gates on FALSY — `auth_service.py:1051` `if sid and user_id:` — a presented refresh token with `sid=0` or `sid=""` writes no `SessionRevoke` fence row at logout (the app mints real string lineage ids today, but P290/D4's "one comparison shape, literally everywhere" is not yet true at this seam; the int-0 twin is the exact class D4 aligned at the replay seam) | `auth_service.py:1041-1058` vs `:1085-1095` + `:1184-1187` | **Wave C2** (the `is not None` alignment) |
| G-10 (Info) | the two copy-honesty tests (c2/c3) are source-text pins by explicit convention; d4a pins the helper while p289's c2a covers the end-to-end doctrine — no vacuity | `test_reads_own_honesty_p290.py:641-704` | No action (convention-consistent) |

**The clean seams (audited twice, no action)**: the except-split at
all three `_rederive_file_digest` call sites (strict=False byte-
identical; `""` can never equal a 64-hex digest); the liveness
calibration (ONE constant, wall-clock on both sides, future-mtime →
negative age → possibly-live, unstat-able → the conservative bin);
the `_preflight_paths` parity (no validator independently implemented
anywhere; the one disclosed asymmetry is by design); the ValidationError
pass-through's structural safety (the `raise` at `:1304` sits inside
the try whose per-row `except ValidationError` at `:1342` catches it —
AST-verified; it cannot recreate the Wave-A crash class); the rung
gate's four namespace shapes + the exit-2/3 semantics + the
already-ahead ordering; the health probe's derivation parity (same
source file, equivalent regex, first-match banner — the stale-pin
claim real); the sid `is not None` alignment's correctness at the
replay seam; the new tests' non-vacuity (summary-count pins,
abstention pins, real interleaves, strict-mock probes); the three
`_stage_sibling` fixtures' honesty.

**The register's standing rows (re-validated, unchanged)**: the
S-L2 residue (the advisory-lock provable closure — a design wave the
owner calls); the apply-rung family's pre-flight gate (p245–p287
siblings — P291's Waves A/D land the stamper-side typed exit and the
probe-failure honesty WITHIN this family; the family note stays for
the remaining siblings); the recovery-row unique-completes constraint
(needs a rung; the duplicate is benign); the populated-volume
rehearsal (the owner's z-mirror — the rung:
`scripts/apply_p288_rung.py`); the tax-owner ruling family; FIN-01
netting; OPS-01 pagination; the bounded-batch row; the BCRS component
disclosure; the SB-I invariants; the dev-mirror posture family
(ignored by design); z-mirror (the owner's); Django 6.1 (skipped per
instruction).

## §1 The remediation waves (executed in this order)

### Wave A — the stamper's own typed exit (G-1, the Medium; RED-first pytest)

The shared writer gets the same typed refusal the rung gate already
answers — the guard is mirrored into `_ordered_history_gate` so every
importer (the ten-plus apply scripts + the standalone re-stamp) and
not just apply_p288_rung's own path closes the raw-ValueError class.

- **A1**: `_stamp_schema_rung.py`'s `_ordered_history_gate` wraps the
  `max(existing, key=_version_tuple)` in the mirrored
  `try/except ValueError → raise SystemExit(...)` — the same
  "MALFORMED version row" refusal, the `[stamp]` prefix, `from None`,
  never an unhandled traceback on a statutory record.
- **A2 (G-7)**: BOTH exits (the stamper's new one and the apply
  gate's existing one) iterate per-row and name ONLY the offending
  values — a well-formed ledger with one malformed row names that
  row, not the whole ledger dump. The d3b pin (`"1.2.99-beta" in
  str(...)`) keeps holding; the new pin adds the negative assertion
  (a well-formed sibling row is NOT named).
- **The RED matrix** (in the new
  `apps/backend/tests/security/test_reports_own_coherence_p291.py`):
  a1 — the stamper's gate with a malformed row answers `SystemExit`
  naming the value (RED today: the raw `ValueError`); a2 — the mixed
  ledger's exit names the malformed value WITHOUT the well-formed
  rows (RED today: `{versions!r}` dumps all).

### Wave B — one report, one verdict (F-1 + F-1a; RED-first pytest)

The debris walk defers to this run's own earlier verdicts — a file
the report ALREADY spoke for (in-flight, or an abstaining arm's
survivor) is never re-named "reclaim by hand" in the same report.

- **B1**: `spoken_for` — the set of sibling names the manifest arms
  already named: the compensating/resumable young branches' in_flight
  appends PLUS the resumable arm's abstention shapes (the audit-
  outage errors arm in BOTH reached_link branches, the anchor-less
  arm) add their `sibling_match.name`. The debris walk skips any
  leftover whose name is in the set (the earlier verdict wins within
  one report). The in_flight dedup stays as-is.
- **B2**: the abstention arms' entries are the F-1a closure — the
  audit-outage and anchor-less shapes' surviving siblings (the row's
  ONLY evidence with the final missing) stop being invited to hand
  destruction while their own errors line says "survives for the
  next --verify".
- **B3 (F-2 + F-4, docstrings)**: `_sibling_is_possibly_live`'s
  docstring states the unbounded-deferral property (a forever-young
  sibling is never reclaimed — the conservative trade, the A7
  doctrine's identical property); `:1058`'s "orphan/debris" misname
  corrects to the in-flight/debris split; the in_flight docstrings
  (`:47-51`, `:1093`) add the unstat-able conservative bin.
- **The RED matrix**: b1 — the boundary race (a monkeypatched time
  sequence: the manifest arm's liveness stat sees young, the walk's
  stat sees aged) answers exactly ONE list (in_flight; the name NOT
  in debris) — RED today (both); b2 — the audit-outage abstention
  (a mocked `_emit_recovery_row` raising RuntimeError) with an AGED
  sibling: the sibling NOT in debris — RED today (it is); b3 — the
  anchor-less shape's aged sibling NOT in debris — RED today; b4
  (control, green throughout) — a genuinely unattributed aged staging
  file is STILL named debris.

### Wave C — the emit-side doctrine guard + the logout fence (F-3 + G-9)

- **C1**: the resumable arm's `except ValidationError` gains the
  reached_link discriminator: `not reached_link` (the raise came from
  the emit block — the future-drift shape the AuditEventLog contract
  excludes today) answers the ERRORS arm's no-publish copy, never the
  mismatched verdict — an audit outage is never a tamper claim;
  `reached_link` (the publish's own typed conflict) keeps raising to
  the per-row MISMATCHED arm exactly as P290/C1 delivered.
- **C2**: the logout fence's `if sid and user_id:` aligns to
  `if sid is not None and user_id is not None:` — the int-0 and
  empty-string twins write their `SessionRevoke` fence rows like
  every other presented lineage (P290/D4's "one comparison shape"
  completes at the last falsy seam).
- **The RED matrix**: c1 — a mocked `_emit_recovery_row` raising
  ValidationError answers `1 errors` (NOT mismatched) — RED today
  (1 mismatched); c2 (control, green) — the dangling-symlink squat
  still answers `1 mismatched` (the a2a doctrine unchanged); c3 — a
  logout with a refresh token carrying `sid=0` writes the fence row
  (`sid="0"`) — RED today (no row).

### Wave D — the probe-failure's own honesty (G-2, the family fix; RED-first pytest)

Both gates split the probe-failure arm from the damaged-volume arm —
a failed probe is reported as a failed probe (its own refusal copy
naming the stderr), never as a verified damaged volume.

- **D1**: `apply_p288_rung.py` — the namespace probe's failure
  (returncode ≠ 0) answers its own copy ("the namespace probe
  FAILED (…stderr…) — the stamp is refused (fail-closed; a failed
  probe is never permission to classify)"); the count ≥ 1 shape
  keeps the DAMAGED-held-volume copy (the P285 f3b exhibit's
  diagnosis, now only ever stated when the probe actually ran).
- **D2**: `_stamp_schema_rung.py`'s twin gets the identical split
  (its own `[_stamp_schema_rung] REFUSED` copy).
- **The RED matrix**: d1 — the apply gate with a FAILING probe
  (returncode 1, "connection refused") answers refused with the
  probe-failure copy (NOT the damaged-volume copy) — RED today; d2
  (control, green) — the count-1 probe keeps the damaged-volume
  copy; d3/d4 — the stamper's twin pair (RED + control).

### Wave E — the health probe's own parity + the copy tails (G-3, G-4, G-6, F-5)

- **E1 (G-3)**: `_schema_banner_version` reads the WHOLE file
  (the stamper's own shape — the 4096-byte cap goes; the identical
  derivation the docstring claims becomes true at the mechanism
  level). The function gains an optional `path` parameter (the
  testability seam; the default keeps the computed schema path).
- **E2 (G-4)**: `except (OSError, UnicodeDecodeError): return
  "unknown"` — a non-UTF-8 schema file answers the documented
  fallback, never an import-time traceback.
- **E3 (G-6 + F-5, copy)**: the probe's failure copy splits — a
  banner-unparseable schema names the real cause ("the schema banner
  version is unparseable"), the stale-volume copy stays for the
  genuinely-mismatched counts; the dry-run NOTICE names the layer the
  operator actually hits (the command's own `--archive-dir` gate; the
  service's RETENTION-PURGE-ARCHIVE is the layer beneath) and the
  "stays green" comment scopes to the dir class (the id/eligibility
  validators still raise — the faithful rehearsal).
- **The RED matrix**: e1 — a non-UTF-8 schema file answers
  `"unknown"` (RED today: the UnicodeDecodeError); e2 — a banner
  past 4096 bytes is still derived (RED today: `"unknown"` under
  the cap); e3 — the two copy pins (the NOTICE's layer naming, the
  unparseable-banner copy) per the c2/c3 source-pin convention.

### NO schema rung

v1.2.99 HOLDS — every fix is service/command/script level (the
P287/P290 precedent: a rung with no DDL is noise). The census HOLDS
48/158 on both DBs.

## §2 The gates (the measured proof)

- backend pytest: 4960 + the P291 matrix (the canonical bare-`pytest`
  scope, ZERO-SKIP);
- vitest 1389 (holds — no web surface change); e2e 86 (the canonical
  full runner, POST-CHANGE);
- tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3428/3428 (both pins);
- schema v1.2.99 HOLDS; census 48/158 HOLDS;
- the p291 screenshot set (5 shots, PIL-verified) + the drawer
  contract probe inside the capture (the 56th consecutive mobile-nav
  proof executed pre-wave);
- the corpus re-pin: manifest, README, AGENTS/PAD/CLAUDE,
  ledgersg_SKILL.md, the poster, both docker lines, DEPLOYMENT, the
  API guide addendum, CHANGELOG, the dev-sandbox SKILL, this plan's
  session log, the completion report, the worklog.
