# REMEDIATION PLAN — P293 (2026-12-22, session 592): the seam's own completeness — the argv's dangling flag + the fence's own evidence

> The inputs: the standing self-audit mandate re-run over the
> P292 changeset (commit `84fdac8a` — the verdict's own evidence
> wave), audited twice (a fresh-eyes subagent pass over each family
> [survivors, health-probe/stamper/copy, fence] + a personal source
> verification of every Medium/Low before planning — all confirmed
> at source line by line, and the headline finds empirically
> reproduced: the dangling-argv IndexError twice, the non-canonical
> version shapes through the real guard, the twin-sibling debris
> split against the real walk, the falsy-user_id/long-sid crash
> shapes against the real sweep). **3 Medium, 9 Low, 8 Info — zero
> Critical, zero High** (the P292 core held: every evidence sibling
> spoken for and named, the fresh banner derivation real and
> behavioral, the guard-before-every-use ordering correct at source,
> the fence's int/str key parity clean at every DB boundary, the
> missing-sid stock semantics preserved at every seam, no new
> resurrection path — the alignment strictly tightened). No new
> audit-report batch landed (the six 2026-12-21 reports stay the
> baseline, 66 in `docs/AUDIT_INDEX.md`). Every row re-validated at
> HEAD `991f27b8` before planning.

## §0 The validation pass (every row re-checked at HEAD before planning)

| # | The finding (the audit's own words) | Verified at source | Disposition |
| --- | --- | --- | --- |
| M-A (Medium) | the argv seam's own completeness — the P292/C comment ("the argv/header read needs no guard of its own") is TRUE for malformed values but FALSE for a TRUNCATED command line: `sys.argv.index("--rung-version") + 1` (and the `--applied-by` twin) answers a RAW IndexError traceback on a statutory record — the exact untyped-traceback class the wave claimed closed. REPRODUCED twice: `--rung-version` (no value) → line 291 IndexError; `--applied-by` (no value) → line 281 IndexError | `_stamp_schema_rung.py:281,291` (the unguarded reads) + `:292-295` (the comment the finding falsifies) + the two reproduction runs | **Wave A** |
| M-B (Medium) | the sweep's fence-WRITE test never asserts the fence row — `test_d2_the_sweep_writes_the_zero_sid_fence` asserts only `_revoke_replayed_lineage(token) == 1` (the blacklist count); a regression that drops the `SessionRevoke.get_or_create` while keeping the outstanding sweep still returns 1 and passes — an evidence gap on a security seam the test's own name promises | `test_the_verdicts_evidence_p292.py:630-644` (the assertion) vs `auth_service.py:1184-1188` (the unasserted write) | **Wave B** |
| M-C (Medium) | the successor-propagation seam (P292/D3, "a presented lineage stays presented") has ZERO positive coverage — the d-series maps d1→rotation read, d2→sweep write, d3→console marker, d4→missing-sid control; no test rotates a falsy-sid token and asserts the successor carries the sid, and no chain test (successor → fence → successor's own rotation refused) | `auth_service.py:810-811` (the untested seam) vs the d-series inventory | **Wave B** |
| L-A (Low) | the guard's message says "expected the N.N.N triplet" but only int-parse failure is enforced — `1.2` (2-part), `1.2.99.1` (4-part — compares GREATER than the current rung and can be STAMPED), `-1.2.99`, `' 1. 2. 99'`, `1_0.2.99` (PEP-515), `+1.2.99`, `٩٩` (unicode digits) all PASS. REPRODUCED through the real `_version_tuple` | `_stamp_schema_rung.py:105-113` (the guard) vs `:56-60` (`_version_tuple`) + the reproduction matrix | **Wave A** |
| L-B (Low) | Wave E's promised e1 test was never delivered — the plan's RED matrix promised "e1 — the copy names the DDL apply (RED today: 'the stamp')"; no e-series exists; the copy change is unpinned (one refactor from silent regression) | the plan's §1 Wave E vs the test file's class inventory (a/b/c/d only) | **Wave E** |
| L-C (Low) | 2 of the 4 promised Info-2 pins are missing — the compensating emit-outage survivor (`:1311-1312`) and the broad-except reached_link survivor (`:1444-1446`) have no test; the survivors DEDUPE, the command's SURVIVOR line, and the summary count are also untested (verified by probe only) | the a-series inventory (a8/a9 cover the compensating anchor-less + publish-OSError only) vs the 11 `survivors.append` sites | **Wave C** |
| L-D (Low) | the SURVIVOR line prints a BARE BASENAME while every other arm prints full paths — `survivors` is populated from manifest rows whose targets can live in ANY directory (a multi-volume archive forces the operator to guess the volume), and the survivor is named even when no `--archive-dir` scopes the walk | `retention_purge_admin.py:290-300` (the print) + every `survivors.append(x.name)` site (basenames) vs `mismatched`/`missing`/`errors` (full paths) | **Wave C** |
| L-E (Low) | the fence writes' crash shapes — a present-but-garbage `user_id` (`""` → Django ValidationError, `0` → short-uuid FK coercion) reaches the DB at the sweep and answers an UNHANDLED 500; a sid whose `str()` exceeds VARCHAR(64) answers DataError 500 at the sweep AND the logout writer. Both signature-gated (the platform mints UUID user_ids and 32-hex sids only) and fail-loud — the typed-skip hardening closes the crash class without weakening any lawful write | `auth_service.py:1163` (the sweep guard) + `:1071-1075` (the logout writer) vs `session_revoke.py:62` (VARCHAR(64)) + the empirical repro (ValidationError + DataError) | **Wave B** |
| L-F (Low) | the int-sid successor is dead-on-arrival at the resource layer — the successor now propagates the RAW int sid, its access token always carries `tv`, and the access layer's `isinstance(sid, str)` fail-closed refuses it regardless of any fence row (pre-P292 the falsy gate DROPPED the sid and the successor worked). A behavior tightening the wave never declared. The platform mints str sids only (`generate_tokens` → `uuid4().hex`) — a raw int sid is a foreign mint; DECLARING + pinning the fail-closed control beats normalizing (which would silently legitimize foreign mints) | `auth_service.py:810-811` + `:815` (tv) vs `authentication.py:160-165` (the isinstance refusal) — empirically probed both directions | **Wave B** (the declaration + pin) |
| L-G (Low) | `sql is P263_APPLY_PATH_STAMP_SQL` — the IDENTITY comparison holds on every current path (the probes tuple holds direct references) but degrades SILENTLY under any future refactor that routes the SQL through a string operation; `==` is behaviorally identical today and refactor-proof | `check_docker_health.py:1100` vs `:1055-1072` (the tuple construction) | **Wave D** |
| L-H (Low) | the health probe's code≠0 shape keeps the "a stale volume — reinit or re-run the schema" MISATTRIBUTION — a failed probe (psql/connection error inside the container) is reported as a verified volume diagnosis; the P291 G-2 doctrine ("a failed probe is never permission to classify") landed in BOTH rung gates but was never extended to the health probe family | `check_docker_health.py:1088-1115` (the shared failure branch — no code≠0 arm) vs `apply_p288_rung.py:185-202` (the landed doctrine) | **Wave D** |
| L-I (Low) | the digest-good TWIN sibling — a second byte-identical staging attempt (a retry whose pre-commit unlink failed) is UNSCANNED by the single-match `_scan_staging_sibling`; the arm speaks for + names the FIRST twin while the identical second lands in `debris` ("reclaim by hand") in the same report. REPRODUCED against the real walk (two aged digest-matching siblings + an abstention → `survivors=[s1]`, `debris=[s2]`) | `_scan_staging_sibling` (the first-only return) + the debris walk + the reproduction | **Wave C** (the twin rides the survivor verdict) |
| Info-1 | the failed-reclaim sibling after a successful publish is unnamed + debris-classified — blessed by the P292 plan's clean-seams section (a surviving sibling after a PUBLISHED recovery is genuinely redundant; debris is honest) | `retention_service.py:1318-1323` + the probe | No action (the doctrine stands) |
| Info-2 | the ok-path sub-arms name a YOUNG sibling a survivor with no possibly-live gate (the resumable/compensating arms gate on `_sibling_is_possibly_live`) — deliberate: the manifest row proves the return already deleted, so no live purge of that return id can exist; the instruction is "do NOT reclaim", nothing touches the file | `:1209-1249` (the three sub-arms) | No action (documented asymmetry) |
| Info-3 | the b-series' fake answers `1` for all non-needle probes while `P275_CONTENT_IDENTITY_SQL` expects `"2"` — the tests pass only because the banner probe precedes P275 in the tuple; a reorder fails loudly on the wrong probe (fragility, not vacuousness). c1's `_psql_fake` is dead weight (the guard fires before any subprocess); the guard-before-DB-read ordering is source-verified but unpinned | `test_the_verdicts_evidence_p292.py:449-464` vs `:1067-1068` | Noted; Wave A's end-to-end argv pin covers the seam's own entry |
| Info-4 | the torn-state copy clause ("the probe targeted 'unknown'") can be technically stale if the schema file breaks between import and probe failure — the operative word ("unparseable") is always true; b1 asserts only the operative word | `check_docker_health.py:1101-1106` | No action (copy precision bounded) |
| Info-5 | the older apply trio (p244/p249/p251) treats the stamper's rc==3 (already-ahead) as a FATAL "STAMP FAILED" — fail-closed, benign; the newer convention answers the typed already-ahead no-op | `apply_p244_rung.py:109-111` + p249/p251 twins | REGISTERED (the apply-rung family note) |
| Info-6 | two sid truthiness gates survive OUTSIDE the fence family — `mfa_service.py:1027` (`if not sid:` — the step-up open, fail-closed `step_up_sid_missing`) and `webauthn_service.py:858` — doctrinally inconsistent with "one comparison shape" but both fail-closed and outside the fence's blast radius | both sites | REGISTERED (the step-up family's own alignment — an owner-callable wave) |
| Info-7 | the logout fence write can 500 on a cross-user refresh token under production RLS (the write's user_id comes from the refresh payload; the RLS GUC from the access-token caller) — fail-loud, present since P291, unchanged by P292 | `auth_service.py:1061-1075` vs `tenant_context.py` | REGISTERED (pre-existing) |
| Info-8 | the a4 unreadable-final fixture's `chmod(0o000)` assumes a non-root test runner — passes here (uid 1001) and CI; an environment fragility note | the fixture | No action |

**The clean seams (audited twice, no action)**: the survivors
return assembly (deduped `sorted(set(...))`, the key passed
unconditionally, `.get` handling absence); cross-row collision
impossibility (staging names embed `uuid4().hex` per attempt); the
scan call sites' digest types (the audit row's hex str; the scan
cannot crash the walk — every call sits inside the per-row try);
the print/count consistency (probed end-to-end through
`call_command`); the publish-conflict's pre-raise speech; the
P290/P291 spoken_for regression (the P292 diff is purely additive —
no `spoken_for` call removed or moved); the guard-before-every-use
ordering (`_version_tuple` uses are all downstream of the boundary
guard or the P291 ledger-row guard; `existing` rows are always
str); the operator/ledger guard coexistence (independent, both
typed); the 18 apply invocations' well-formed literals; the
SystemExit's clean subprocess propagation (exit 1, stderr message,
no traceback); no stale copy pins anywhere; the b-series'
behavioral quality (the needle matches exactly one probe; the
monkeypatch lands after `_load_script` so the constant embeds the
real banner); the fence's int/str key parity at every DB boundary;
the missing-sid stock semantics at every seam; no new resurrection
or false-revocation path (the alignment strictly widens checks).

**The register's standing rows (re-validated at HEAD, unchanged)**:
the S-L2 residue (the advisory-lock provable closure — a design
wave the owner calls); the apply-rung family's pre-flight gate
(p245–p287 siblings — P293's Wave A lands the argv/triplet seam the
whole family shares at the stamper; the family note stays for the
remaining siblings' own gates, now carrying Info-5's rc==3 trio);
the recovery-row unique-completes constraint (needs a rung; the
duplicate is benign); the populated-volume rehearsal (the owner's
z-mirror — NO rung to apply); the tax-owner ruling family; FIN-01
netting; OPS-01 pagination; the bounded-batch row; the BCRS
component disclosure; the SB-I invariants; the step-up family's
sid alignment (Info-6, new); the cross-user logout RLS shape
(Info-7, new); the dev-mirror posture family (ignored by design);
z-mirror (the owner's, independent — act only on the owner's
feedback); Django 6.1 (skipped per instruction).

**Considered and EXCLUDED (with rationale)**: normalizing the
successor's sid to `str(sid)` (would silently legitimize foreign
int-sid mints at the resource layer — the access layer's
`isinstance` fail-closed is the stronger doctrine; the platform
mints str sids only); stringifying-then-truncating an over-long sid
at the fence writes (NEVER truncate a lineage key — the skip is the
honest answer); chasing non-identical leftover staging files in the
debris walk (the P287 never-chase doctrine — only the
byte-identical twin of a named survivor rides the verdict); the
`--archive-dir` scoping of manifest-row survivors (the report keys
on the row's own target directory — the full path IS the scope);
enforcing canonical triplets on LEDGER rows (pre-existing data —
the P291 guard already refuses the unparseable; a non-canonical
but parseable historical row is the recovery-row register's own
question).

## §1 The remediation waves (executed in this order)

### Wave A — the argv seam's own completeness (M-A + L-A; RED-first pytest)

- **A1 (the dangling-flag guard)**: a `_argv_value(flag: str) ->
  str | None` helper — `None` when the flag is absent; the typed
  SystemExit (naming the flag, "requires a value") when the flag
  is present but DANGLLING (the index+1 read would IndexError);
  the value otherwise. Both reads (`--applied-by`, main's
  `--rung-version`) route through it — the IndexError class dies
  at the seam the P292/C comment wrongly closed. The comment now
  states the truth: the boundary guard validates the VALUE; the
  argv read validates the FLAG SHAPE.
- **A2 (the canonical-triplet enforcement)**: the boundary guard
  adds, after the `_version_tuple` try/except, the canonical-form
  check — exactly three dot-separated parts, each `[0-9]+`, no
  part with a leading zero unless it is exactly "0" (the ledger's
  own convention). The refusal message names the expected shape
  truthfully ("the canonical N.N.N triplet — three plain integer
  parts, no signs, underscores, unicode digits, or leading
  zeros"). The 2-part/4-part/negative/whitespace/underscore/plus/
  unicode/leading-zero shapes all REFUSE; the apply family's 18
  literals (all canonical) and the standalone header read
  (regex-validated) pass untouched.
- **The RED matrix**: a1/a2 — the dangling `--rung-version` and
  dangling `--applied-by`, driven END-TO-END through the real
  `main()` via subprocess (the argv seam itself, not just the
  gate function): exit non-zero, the typed message naming the
  flag on stderr, NO traceback (RED today: the raw IndexError);
  a3 — the non-canonical matrix (`1.2`, `1.2.99.1`, `-1.2.99`,
  `' 1. 2. 99'`, `1_0.2.99`, `+1.2.99`, `١.٢.٩٩`, `1.02.99`)
  answers the typed triplet refusal (RED today: the 4-part passes
  and even compares greater); a4 (control, green) — the canonical
  `1.2.98` against the v1.2.99 ledger keeps the ordered-history
  refusal (the P292 c3 doctrine unchanged); a5 (control, green) —
  the P292 c1/c2 pins stay green (the malformed `v1.2.100` and
  the unparseable header keep their typed exits).

### Wave B — the fence family's own evidence + hardening (M-B + M-C + L-E + L-F; RED-first pytest)

- **B1 (the d2 completion)**: the sweep test asserts the fence
  row ITSELF — `SessionRevoke.objects.get(user_id=…, sid="0",
  reason="REPLAY")` exists after the sweep (not just the count).
- **B2 (the propagation chain pin)**: a sid=0 token (no fence
  row) rotates → the successor's refresh AND access payloads carry
  `sid == 0`; the chain pin — write the fence row for `"0"`,
  rotate the SUCCESSOR → refused `refresh_revoked` (the lineage
  the propagation carried is the lineage the fence kills).
- **B3 (the int-sid declaration, L-F)**: the DECLARED fail-closed
  control — an access token carrying a raw int sid + `tv` answers
  the access layer's `AuthenticationFailed` regardless of any
  fence row (the platform mints str sids only; a raw int sid is a
  foreign mint and the resource layer's isinstance guard is the
  doctrine). Pinned as the declared behavior with the source
  comment.
- **B4 (the lawful-claim guard, L-E)**: a module-level
  `_fence_claim_is_lawful(sid, user_id) -> bool` — both not None,
  sid a scalar (`str`/`int`), `len(str(sid)) <= 64` (the column's
  own bound), and `user_id` of canonical UUID form
  (`str(uuid.UUID(str(user_id))) == str(user_id)` — kills `""`,
  `0`, and short forms while passing every real PK string). The
  SWEEP: an unlawful user_id → `return 0` (nothing lawful to
  write or sweep — the replay is still refused by the caller at
  both call sites); an unlawful-for-a-row sid (over-long) → the
  fence write is SKIPPED, the outstanding sweep still blacklists
  the matching siblings (more revocation, never less). The LOGOUT
  writer: the fence write runs only for lawful claims (the
  blacklist — the logout's own guarantee — is untouched; a DB
  failure on a LAWFUL row still fails loudly — the P251 honesty
  doctrine draws the line at claim lawfulness, not at write
  convenience).
- **The RED matrix**: b1 — the sweep with a signature-valid
  `user_id=""` payload returns 0 (RED today: the unhandled
  ValidationError); b2 — the sweep with a 100-char sid skips the
  fence row AND still blacklists the lineage's outstanding
  tokens (RED today: the DataError 500); b3 — the logout with a
  100-char sid blacklists + writes no row + does not 500 (RED
  today: the DataError 500); b4/b5 (controls, green throughout) —
  the lawful shapes keep writing (the P291 c3 logout row, the
  d1/d2/d3 fence rows); b6 — the d2 row assert (B1) and the
  propagation chain (B2) as above.

### Wave C — the survivor's own name (L-C + L-D + L-I + the copy tail; RED-first pytest)

- **C1 (the full-path survivor, L-D)**: every `survivors.append`
  site names `str(path)` (the full path — the same scope every
  other arm prints); the SURVIVOR line and the summary count
  unchanged in shape. The a-series assertions re-aim from
  basename membership to full-path membership (strictly
  stronger — the basename was a subset).
- **C2 (the twin suppression, L-I)**: the debris walk, before
  naming a leftover debris, checks the EVIDENCE TWIN — a leftover
  that shares a named survivor's final-name prefix (the staging
  suffix's uuid stripped) AND re-derives to the SAME digest is
  the same row's byte-identical evidence copy: it rides the
  survivor verdict (spoken for + named a survivor), never a
  debris invitation. A leftover with a DIFFERENT digest keeps its
  debris verdict (the control — the never-chase doctrine stands).
- **C3 (the missing pins, L-C)**: the compensating emit-outage
  survivor and the broad-except reached_link survivor gain their
  pins (the fixture shapes: a digest-ok final + a failing emit;
  a post-link commit failure); the survivors DEDUPE pin (two
  manifest rows, one sibling → one survivor name); the command's
  SURVIVOR line + summary count pinned through `call_command`
  stdout.
- **C4 (the copy tail)**: the SURVIVOR copy acknowledges the
  shape that never clears by re-running ("re-run --verify after
  the named error clears OR reconcile the manifest row (the
  anchor-less shape)"); the summary line reads
  `report["survivors"]` directly (the service passes the key
  unconditionally — the same indexing shape as every sibling
  arm).
- **The RED matrix**: c1 — the twin fixture (two aged
  digest-matching siblings + the anchor-less abstention): BOTH
  named survivors, debris EMPTY (RED today: the second twin is
  debris); c2 (control, green) — a second sibling with a
  DIFFERENT digest stays debris; c3/c4 — the two unpinned sites'
  survivors named (RED today: no such tests); c5 — the dedupe +
  the print line + the count (RED today: unpinned); c6 (control,
  green) — the unattributed aged sibling KEEPS its debris verdict
  (the a7 doctrine); the re-aimed a-series (full paths) green.

### Wave D — the probe's own honesty (L-G + L-H; RED-first pytest)

- **D1 (the comparison)**: `sql is P263_APPLY_PATH_STAMP_SQL` →
  `sql == P263_APPLY_PATH_STAMP_SQL` (identical today,
  refactor-proof).
- **D2 (the code≠0 split)**: the failure branch splits on
  `code != 0` FIRST — a failed probe answers its own copy ("the
  probe itself FAILED — the volume was never classified; fix the
  probe's connection, not the volume", naming the probe's
  output), the P291 G-2 doctrine extended to the health probe
  family. The count-mismatch shapes keep the existing arms (the
  unparseable-banner diagnosis; the stale-volume copy).
- **The RED matrix**: d1 — a probe that answers rc=1 (a stubbed
  failing runner) gets the probe-failure copy, NEVER "a stale
  volume" (RED today: the misattribution); d2/d3 (controls,
  green) — the healthy-banner count-mismatch keeps the
  stale-volume copy; the b1/b2 unparseable-banner diagnosis
  stays green.

### Wave E — the copy's own pin (L-B; the P291 d1 pattern)

- **E1**: the apply gate's refusal copy is pinned BEHAVIORALLY —
  the gate run against a dead psql (the P291 d1 connection-refused
  fixture shape) answers the copy that names the DDL apply (never
  "the stamp"); the stamper's own twin keeps "the stamp" (the
  existing pin).

### NO schema rung

v1.2.99 HOLDS — every fix is service/command/script level (the
P287/P290/P291/P292 precedent: a rung with no DDL is noise). The
census HOLDS 48/158 on both DBs.

## §2 The gates (the measured proof)

- backend pytest: 4996 + the P293 matrix (the canonical bare-`pytest`
  scope, ZERO-SKIP);
- vitest 1389 (holds — no web surface change); e2e 86 (the canonical
  full runner, POST-CHANGE);
- tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + 3428/3428 (both pins,
  the product ratchet and the tests ratchet);
- schema v1.2.99 HOLDS; census 48/158 HOLDS;
- the p293 screenshot set (5 shots, PIL-verified, the localhost
  origin doctrine) + the drawer contract probe inside the capture
  (the 58th consecutive mobile-nav no-Tailwind-v4-bug proof executed
  pre-wave);
- the corpus re-pin: manifest, README, AGENTS/PAD, CLAUDE,
  ledgersg_SKILL.md, the poster, both docker lines, DEPLOYMENT, the
  API guide addendum, CHANGELOG, TESTING.md, the dev-sandbox SKILL,
  this plan's session log, the completion report, the worklog.
