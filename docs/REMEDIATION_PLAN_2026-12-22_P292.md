# REMEDIATION PLAN — P292 (2026-12-22, session 589): the verdict's own evidence — the survivor's name + the fence's read-side parity

> The inputs: the standing self-audit mandate re-run over the P291
> changeset (commit `eabb24f3` — the report's own coherence wave),
> audited twice (a fresh-eyes subagent pass over each family + a
> personal source verification of every Medium/Low before planning —
> all confirmed at source line by line, and the headline family
> empirically reproduced against the real `verify_archives` walk).
> **2 Medium, 4 Low, 2 Info — zero Critical, zero High** (the P291
> core held: the typed bad-list guard exact and deterministic, the
> probe-failure split correctly ordered in both gates, the
> `reached_link` discriminator with no misrouting path in either
> direction, the dry-run NOTICE copy accurate, the health probe's
> whole-file read/UnicodeDecodeError/path-param mechanics clean).
> No new audit-report batch landed since the six 2026-12-21 reports
> (66 in `docs/AUDIT_INDEX.md` — stable, last re-pinned P286). The
> register's standing rows re-validated at HEAD `1bf6c515` (the P291
> diff touched only the retention/auth/rung/docker-health surfaces —
> the REGISTERED families elsewhere hold).

## §0 The validation pass (every row re-checked at HEAD before planning)

| # | The finding (the audit's own words) | Verified at source | Disposition |
| --- | --- | --- | --- |
| M-A (Medium, the merged family) | the one-report-one-verdict doctrine is INCOMPLETE — the arms whose verdict leaves the row's evidence ONLY in the staging sibling never speak for it, and the debris walk then names that sibling "a leftover staging file no manifest row needs … reclaim by hand" (factually false copy): (i) the ok-path's three sub-arms (`target.is_symlink()` → mismatched, the unreadable-final OSError → errors, `final_digest != digest` → mismatched) all `continue` BEFORE `_scan_staging_sibling` ever runs — a crash-left digest-good sibling is unspoken; (ii) the resumable arm's publish-conflict path (`reached_link` → `raise` → the per-row MISMATCHED catch) leaves `sibling_match` unlinked AND unspoken. EMPIRICALLY REPRODUCED: the c2 dangling-squat fixture answers `mismatched=[return_X.json]` AND `debris=[return_X.json.<uuid>.staging]` in ONE report — the operator is told to fix the final name (whose only recoverable content IS the sibling) and invited to hand-destroy that same sibling | `retention_service.py:1180-1199` (the three sub-arms) + `:1396` (the per-row MISMATCHED catch) + the reproduction run (both lists carry the evidence's two names) | **Wave A** |
| M-B (Medium) | the G-6 "unparseable banner" detail split is DEAD CODE — `value` is the stripped stdout of a `psql -tAc` count probe (a digit string, or psql error text), NEVER the literal `"unknown"`; the banner derivation is consumed at IMPORT TIME into the SQL constant (`P263_APPLY_PATH_STAMP_SQL` interpolates `_schema_banner_version()` at module scope), so an unparseable banner makes the P263 probe answer `"0"` and the operator still reads "expected '1', got '0' (a stale volume — reinit or re-run the schema)" — the exact misattribution the wave claims to kill. The same holds for the missing-file (OSError → "unknown") case | `check_docker_health.py:1092-1097` (the branch) vs `:338-343` (the import-time interpolation) | **Wave B** |
| L-A (Low) | the stamper's typed guard does not cover the OPERATOR-SUPPLIED version — `_version_tuple(version)` at the EARLIER/equality checks runs unguarded, and `version` comes straight from `--rung-version` argv (or `_header_version()`, whose failure is a bare `assert`): `python3 scripts/_stamp_schema_rung.py --rung-version v1.2.100` → `int("v1")` → the raw ValueError traceback Wave A claimed to close — and this seam is shared by every one of the 18 apply scripts that invoke the stamper by subprocess | `_stamp_schema_rung.py:232,240` (the unguarded parses) + `:262-268` (the argv read) + `:31-34` (`_header_version`'s assert) | **Wave C** |
| L-B (Low) | the logout-fence alignment is ONE-SIDED and the P291/C2 fence rows are DEAD ON ARRIVAL for the very twins they were written for: the rotation's fence READ (`:547 if sid:`), the successor's sid PROPAGATION (`:799 if sid:`), the replay sweep's fence WRITE (`:1147 if not sid or not user_id: return 0`), and the sessions console's lineage marker (`:1791 bool(sid and …)`) all still gate on FALSY — a presented refresh token with `sid=0`/`sid=""` gets its fence row written at logout (P291/C2) but the rotation NEVER READS it (the resurrection check skips), the sweep never writes its twin, and the console shows `lineage_revoked: false`. The comment's "one comparison shape, literally everywhere" is not yet true | `auth_service.py:547` + `:798-799` + `:1147` + `:1791` vs `:1056` (the aligned logout writer) | **Wave D** |
| L-C (Low) | a VISIBILITY regression: for the abstention shapes (the audit-outage, anchor-less, OSError, emit-side arms), the spoken-for sibling is now named NOWHERE in the printed report — the errors arm names only the TARGET path, `in_flight` does not carry it, `debris` is suppressed; the operator must infer the file exists and find it by listing the directory. The wave's own doctrine sentence ("the IN-FLIGHT naming keeps the file visible on every run") holds only for the possibly-live arms | `retention_service.py` (the abstention arms) + `retention_purge_admin.py:251-289` (the printed arms — no SURVIVOR line) | **Wave A** (the survivors key) |
| L-4 (Low) | `test_e4` is a vacuous source-grep (`assert "unparseable" in src`) that certifies copy PRESENCE, not behavior — it passes even though the branch is unreachable (M-B), masking the dead branch | `test_reports_own_coherence_p291.py:697-702` | **Wave B** (the behavioral test; the source pin stays by the c2/c3 convention) |
| Info-1 (Info) | the apply-gate's probe-failure copy says "the stamp is refused" — copied verbatim from the stamper where "the stamp" is correct; in the apply gate the DDL apply is what is refused (mild copy imprecision, the follow-up line disambiguates) | `apply_p288_rung.py:192-198` | **Wave E** (copy) |
| Info-2 (Info) | four `spoken_for` sites untested (the compensating anchor-less `:1232`, the compensating outage `:1256`, the publish OSError `:1357`, the reached_link generic `:1375`) — all verified correct by reading; the commit claimed the compensating arm's shapes were covered but b2/b3 exercise only the resumable twins | `retention_service.py` (the four sites) vs the b1/b2/b3 coverage | **Wave A** (the RED matrix carries the pins) |

**The clean seams (audited twice, no action)**: the typed bad-list
guard (exact — `_version_tuple` pure/deterministic, the re-scan uses
the identical predicate, no well-formed row can appear in `bad`); the
probe-failure split's ordering in both gates (`core_schema_absent`
requires `returncode == 0` before the new branch — verified identical
in both); the `reached_link` discriminator (the flag is written only
at init and immediately before `_publish_archive`; the emit block can
only fail pre-flip, the publish's typed conflict only post-flip — no
misrouting path in either direction); the dry-run NOTICE copy (the
command's own gate genuinely fires first); the health probe's
mechanics (whole-file read, the `path` param with no injection risk —
the return value strictly validated before interpolation); the logout
fence WRITE itself (`str(sid)` normalization, idempotent
`get_or_create`); the success-path non-suppression (a surviving
sibling after a PUBLISHED recovery is genuinely redundant — debris is
correct); cross-row `spoken_for` collisions (impossible — staging
names embed `uuid4().hex` per attempt); the access layer's
independent fail-closed on non-str sid.

**The register's standing rows (re-validated, unchanged)**: the
S-L2 residue (the advisory-lock provable closure — a design wave the
owner calls); the apply-rung family's pre-flight gate (p245–p287
siblings — P292's Wave C lands the stamper's OWN argv/header seam the
whole family shares; the family note stays for the remaining
siblings' own gates); the recovery-row unique-completes constraint
(needs a rung; the duplicate is benign); the populated-volume
rehearsal (the owner's z-mirror — NO rung to apply); the tax-owner
ruling family; FIN-01 netting; OPS-01 pagination; the bounded-batch
row; the BCRS component disclosure; the SB-I invariants; the
dev-mirror posture family (ignored by design); z-mirror (the owner's,
independent — act only on the owner's feedback); Django 6.1 (skipped
per instruction); the excluded dev/demo posture of the two Cloudflare
tunnel hosts (ignored by design — the z_sandbox dev settings stay).

**Considered and EXCLUDED (with rationale)**: the malformed-row
shape (a row whose `archive_path` is not absolute) never scans for
its sibling — the row itself is unusable (it cannot vouch for a path
it does not coherently name) and the malformed verdict already names
the row for hand repair; the debris verdict for a staging file whose
row is malformed is the walk's honest answer until the row is fixed
(the P287 never-chase doctrine). The pre-P291 e4 source pin stays
(the c2/c3 source-pin convention) — Wave B's behavioral test makes
the claim true without weakening the existing suite.

## §1 The remediation waves (executed in this order)

### Wave A — the verdict's own evidence + the survivor's name (M-A + L-C + Info-2; RED-first pytest)

Every arm whose verdict leaves the row's evidence ONLY (or chiefly)
in the staging sibling now SPEAKS for that sibling — and the report
NAMES the survivor instead of leaving it invisible.

- **A1 (the ok-path sub-arms)**: before each of the three
  `continue`s (`target.is_symlink()`, the unreadable-final OSError,
  `final_digest != digest`), scan
  `_scan_staging_sibling(target, str(digest))` — a digest-MATCHING
  sibling is the row's evidence copy: `spoken_for.add(name)` +
  `survivors.append(name)` (the debris walk defers; the report
  names). A sibling that does NOT match the row's digest stays
  unspoken (it is not this row's evidence — genuinely unattributed).
- **A2 (the publish-conflict path)**: the `else: raise` branch
  (reached_link=True — the publish's own typed conflict) adds
  `spoken_for.add(sibling_match.name)` +
  `survivors.append(sibling_match.name)` BEFORE the raise — the
  per-row MISMATCHED verdict keeps its target naming, the sibling
  stops being debris, and the survivor line names it.
- **A3 (the survivors key — L-C)**: `_VerifyReport` gains
  `survivors: list[str]` (the TypedDict is `total=False` — additive,
  no existing consumer breaks); EVERY abstention arm that promises
  "the staging sibling survives for the next --verify" (the
  compensating anchor-less + outage, the resumable anchor-less, the
  emit-side C1 arm, the OSError arm, both broad-except branches)
  appends its survivor's name alongside its `spoken_for.add`. The
  command prints the SURVIVOR line ("an arm's own verdict kept this
  file as the row's evidence — do NOT reclaim; re-run --verify after
  the named error clears") and the summary line carries the count.
  The return dedupes `sorted(set(survivors))`.
- **The RED matrix** (in the new
  `apps/backend/tests/security/test_the_verdicts_evidence_p292.py`):
  a1 — the dangling-squat publish-conflict (the P291 c2 fixture):
  the sibling NOT in debris AND in survivors (RED today: in debris,
  named nowhere); a2 — the digest-mismatch final with a digest-good
  sibling: same pair (RED); a3 — the symlinked final with a
  digest-good sibling: same pair (RED); a4 — the unreadable final
  (chmod 000) with a digest-good sibling: same pair (RED); a5 — the
  audit-outage abstention's survivor named in survivors (RED: the
  key does not exist); a6 — the anchor-less abstention's survivor
  named in survivors (RED); a7/a8 (controls, green throughout) — the
  genuinely unattributed aged sibling STILL debris (the b4
  doctrine); the publish-conflict STILL answers mismatched (the c2
  doctrine — the verdict stands, only the debris invitation dies);
  a9/a10/a11 (the Info-2 pins, green throughout) — the compensating
  anchor-less, the compensating outage, and the publish-OSError
  shapes each keep their survivor out of debris AND now named in
  survivors.

### Wave B — the health probe's honest diagnosis (M-B + L-4; RED-first pytest)

- **B1**: the failure branch consults a FRESH
  `_schema_banner_version()` derivation (the function the probe
  already owns — the `path` seam makes it testable) — when the
  failing probe is the banner-derived one (`P263_APPLY_PATH_STAMP_SQL`)
  and the fresh derivation answers `"unknown"`, the detail names the
  real cause ("the schema banner version is unparseable — the probe
  targeted 'unknown' and no such rung row exists; fix the schema
  file, not the volume"), never "a stale volume". Every other
  failure shape (a count mismatch with a healthy banner, a psql
  connection failure) keeps the existing copy.
- **B2 (the behavioral test, superseding L-4's vacuity)**: the RED
  test monkeypatches the module's `_schema_banner_version` to answer
  `"unknown"` and stubs the probe runner to answer `"0"` for the
  banner-derived probe — the CheckResult's detail must carry the
  unparseable diagnosis (RED today: "a stale volume"). The P291 e4
  source pin stays green untouched (the source still contains the
  word; the branch is now real).
- **Controls (green throughout)**: the healthy-banner count-mismatch
  keeps the stale-volume copy; the count-1 damaged-volume copy (the
  P291 d2 control) keeps its diagnosis.

### Wave C — the stamper's own argv seam (L-A; RED-first pytest)

- **C1**: the version input is validated ONCE at its source — after
  the `_header_version()` / `--rung-version` read, a
  `try: _version_tuple(version) except ValueError: raise
  SystemExit(...)` names the offending value (the same
  `[_stamp_schema_rung]` typed-refusal family, `from None`); the
  EARLIER/equality comparisons downstream are then provably safe.
- **C2**: `_header_version()`'s bare `assert` converts to the same
  typed SystemExit (an operator-facing script never answers a
  developer-shaped AssertionError traceback on a statutory record).
- **The RED matrix**: c1 — the stamper loaded via the importlib
  convention with `--rung-version v1.2.100` answers SystemExit
  naming the value (RED today: the raw ValueError); c2 — the
  stamper with an unparseable schema header (a monkeypatched SCHEMA
  path) answers the typed SystemExit (RED today: AssertionError);
  c3 (control, green) — a well-formed `--rung-version 1.2.98`
  against the v1.2.99 ledger still answers the ordered-history
  refusal (the EARLIER doctrine unchanged).

### Wave D — the fence's read-side parity (L-B; RED-first pytest)

P291/C2 wrote the fence rows; P292 makes them READABLE — the four
remaining falsy seams align to the `is not None` shape and the "one
comparison shape, literally everywhere" claim becomes true.

- **D1**: the rotation's fence read (`:547`) — `if sid:` →
  `if sid is not None:` — a presented `sid=0`/`sid=""` lineage now
  consults its fence row (`sid=str(sid)`, the fence's own
  convention); a MISSING sid (the key absent) keeps the stock
  semantics (the pre-rung shape — unchanged).
- **D2**: the replay sweep's fence write (`:1147`) —
  `if not sid or not user_id:` → `if sid is None or user_id is
  None:` — the sweep writes its fence row for the falsy twins like
  the logout writer already does.
- **D3**: the successor's sid propagation (`:798-799`) — a
  presented lineage stays presented (the successor carries the sid
  claim; the lineage chain never silently dies at a falsy twin).
- **D4**: the sessions console's lineage marker (`:1791`) —
  `sid is not None and str(sid) in revoked_sids`.
- **The RED matrix**: d1 — a refresh token minted with `sid=0`
  (the int twin) whose fence row exists: the rotation REFUSES
  (refresh_revoked) (RED today: the fence read skips, the rotation
  proceeds); d2 — the replay sweep with a `sid=0` payload writes its
  fence row (RED today: returns 0); d3 — the sessions console shows
  `lineage_revoked: true` for a `sid=0` session whose fence row
  exists (RED today: false); d4/d5 (controls, green throughout) — a
  token with NO sid claim keeps the stock rotation semantics (no
  fence read, no propagation); the P291 c3 logout fence row test
  stays green.

### Wave E — the copy tail (Info-1; the source-pin convention)

- **E1**: the apply-gate's probe-failure copy names what is actually
  refused — "the DDL apply is refused" (the stamper's own copy keeps
  "the stamp"; the two gates stop sharing a copy that is only true
  for one of them).
- **The RED matrix**: e1 — the behavioral/source pin per the P291
  d1 pattern (the copy names the DDL apply) (RED today: "the stamp").

### NO schema rung

v1.2.99 HOLDS — every fix is service/command/script level (the
P287/P290/P291 precedent: a rung with no DDL is noise). The census
HOLDS 48/158 on both DBs.

## §2 The gates (the measured proof)

- backend pytest: 4978 + the P292 matrix (the canonical bare-`pytest`
  scope, ZERO-SKIP);
- vitest 1389 (holds — no web surface change); e2e 86 (the canonical
  full runner, POST-CHANGE);
- tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3428/3428 (both pins,
  the product ratchet and the tests ratchet);
- schema v1.2.99 HOLDS; census 48/158 HOLDS;
- the p292 screenshot set (5 shots, PIL-verified, the localhost
  origin doctrine) + the drawer contract probe inside the capture
  (the 57th consecutive mobile-nav no-Tailwind-v4-bug proof executed
  pre-wave);
- the corpus re-pin: manifest, README, AGENTS/PAD/CLAUDE,
  ledgersg_SKILL.md, the poster, both docker lines, DEPLOYMENT, the
  API guide addendum, CHANGELOG, the dev-sandbox SKILL, this plan's
  session log, the completion report, the worklog.
