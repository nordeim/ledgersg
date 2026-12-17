# REMEDIATION PLAN — P242 — 2026-12-17 (session 498)

## The re-baseline audit wave (the register's closure epoch: the four reports' register EMPTY → the fresh-eyes re-baseline of the remediated tree, the two validated code-level rows landed in-wave)

The head: `9686e630` (the owner-side commit of the
session_497.md narrative; my own P241 wave sits at `d1f0da1c`). The
review set (the core docs + session_494 through 497 + the P240/P241
plans + CHANGELOG + worklog) re-validated against the codebase — every
documented status row confirmed (badge 5682, AGENTS 3.99.74, CLAUDE
2.161.0, PAD 3.99.74, census **45/150**, schema v1.2.80, the manifest
pins backend 4280 / web_unit 1316 / badge_total 5682). **The last wave
validated BEFORE any change** — the full matrix re-run on this exact
tree this session: the census probe **45/150 on BOTH live DBs** · both
backend daemons PROVEN current (the P241 route answering the typed
not_authenticated 401 on :8000 and :8001) · pytest **4280/4280**
(523.7s, the canonical bare invocation) · vitest 1316/1316 · tsc 0 ·
eslint 0 · ruff ×3 0 · mypy 0/0 + the tests ratchet 3432/3432 ·
rls_smoke 17/17 as ledgersg_app on :8001 (the explicit
`--backend-log /tmp/daemon-rls_backend.log` channel — the auto-discovery
picks the wrong log after a daemon restart, the session-497 lesson
re-caught) · the env sweep SWEEP OK (46/47/0 + 1/2/0) · the Docker
health self-test PASS · **e2e:full 86/86 (6.5m — the 41st consecutive
mobile-nav live proof inside, NO TailwindCSS v4 bug)**.

## The scope decision (the previous session's own recommendation, executed)

The P241 wave closed the four reports' schema-rung register — every
deeper row landed its own rung (M04-deeper P238, M05-deeper P239,
M06-deeper P240, M07-deeper P241). The session-497 record's closing
recommendation: "given the remaining register is empty, the next wave
could be a fresh independent audit to re-baseline the codebase." This
wave IS that re-baseline — executed by the remediation agent as a
fresh-eyes Mode C pass over the **never-externally-audited surface**
(the P236–P241 era: schema v1.2.77–v1.2.80, the settlement ledger, the
UEN claim lifecycle, the break-glass record, the strict filing
profile — none of it existed when the four 2026-12-17 reports gathered
their evidence against v1.2.76) + the prior-resolution matrix re-run
(every row of the four reports re-dispositioned on the current tree)
+ the regression assessment (the removed-lines scan of the four
rungs) + the live probes (definer census, RLS posture, the fresh-boot
load, the direct-SQL invariant probes) + the dependency health
(`npm audit` 0, `pip check` clean).

The full record rides beside this plan:
`docs/Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md` (honestly
labelled — the remediation agent's own re-baseline, NOT a substitute
for an external independent audit; a fresh external round remains the
owner's option).

**The audit's outcome: TWO validated code-level rows, both landed
in-wave (TDD-first).** Everything else: dispositions (CLOSED /
IGNORED / BY DESIGN / REGISTERED) — zero orphans, the audit-report's
§5 carries every disposition with its evidence.

## ADR-P242 — the two rows (the decision record)

### Row 1 (RB1, Medium — NEW this audit, proven by execution): the break-glass one-live-record invariant has NO DB backstop

The §P241 rung's own table comment asserts "One live record per org"
— but the DDL never enforces it: `core.filing_break_glass` carries
NO partial unique index, and the only guard is the service's
`exists()` gate inside `create_break_glass`. The audit's live probe
(a rolled-back direct-SQL double-INSERT against
`test_ledgersg_dev`) proved **two ACTIVE rows for one org land
clean** — the exact V2/V3 class (a service-level invariant without
its DB backstop, against the repo's own P234/P235 "service gates +
DB backstop" doctrine). The race window: two concurrent
`create_break_glass` calls both pass `exists()`, both INSERT, both
commit — and then the position read reports one while `exists()`
refuses a fresh emergency (the invariant's failure is silent), and
the filing gate's `active_break_glass` picks one by ordering alone.

**The fix (the v1.2.81 index rider — the census HOLDS at 45/150, an
index adds neither a table nor a policy):**

1. The rung block (§P242, after the §P241 header — the newest-first
   ladder): `CREATE UNIQUE INDEX IF NOT EXISTS
   uq_filing_break_glass_one_active ON core.filing_break_glass
   (org_id) WHERE status = 'ACTIVE';` + the banner pair re-pin
   (v1.2.80 → v1.2.81, top AND end — the V7 lesson).
2. The service catch: the genuine race converts the unique
   violation to the typed `break_glass_already_active` refusal (the
   doctrine: a race never surfaces as a 500) — the catch at the
   `FilingBreakGlass.objects.create` seam, the IDempotence/calm
   precedents (`logout_user`'s TokenError domain).
3. Applied to both live DBs (`scripts/apply_p242_rung.py` — the
   apply_p241 precedent: the block extracted from the schema file
   itself, idempotent), the census re-probe expecting **45/150**.

### Row 2 (RB2, Medium — the standing register's Y18 row, re-validated live and CLOSED this wave): the breach-flag residual — a flagged user's pre-flag access token rides its TTL

The P194 doctrine documented the residual: the flag-set (the
`_alert_user` trio) stamps `breach_alerted_at` +
`password_reset_required_at` but NOT the `access_revoked_before`
cutoff; the refresh path blacklists the PRESENTED refresh token, but
"the already-minted short access token lives out its life." The
cutoff tool landed in P229/P230 for the SIX security-lifecycle
events (TOTP arm/disarm, passkey arm/remove, password change,
email-token reset) — the breach flag IS the seventh event of the
same class: a corpus-hit user's credential is PRESUMED COMPROMISED
(NIST 800-63B §5.1.1.2 — the service's own docstring). The audit's
live probe (a scratch probe user, the flag pair stamped exactly as
`screen_login` would, the pre-flag access token replayed at
`GET /api/v1/auth/me/`) answered **200** on the unfixed tree — the
finding confirmed by execution.

**The fix (service-layer only — the column has existed since P229):**

1. The flag's atomic stamp write (`_alert_user`) gains the cutoff:
   `access_revoked_before` stamps in the SAME
   `save(update_fields=[...])` — the P179 fail-closed ordering is
   untouched (the stamps land FIRST, the email/audit ride the calm
   doctrine after).
2. The placement semantics are already correct BY CONSTRUCTION:
   `login_user` runs `screen_login` BEFORE `generate_tokens` — the
   discovery login's fresh mint post-dates the stamp's second and
   SURVIVES (the P137 availability doctrine: the in-flight login is
   never broken), while every OTHER device's pre-flag access token
   dies at the next request with the typed 401 `access_revoked` (the
   P229 floor + strict-`<` semantics). The daily sweep's flag (no
   login in flight) kills every outstanding pre-flag token.
3. The retire-password flow is unchanged: the password change is
   itself one of the six cutoff events — the post-change fresh
   login rides the fresh mint, and the P141 next-login refusal (the
   typed `password_reset_required`) keeps PRECEDING the unverified
   gate.

### The dispositions (the audit's §5 — zero orphans)

The four reports' schema-rung register: **ALL LANDED** (P238–P241,
re-verified live this session). Report 1's §5 OPEN rows:
settlement → CLOSED (P239), UEN → CLOSED (P240), filing
governance → CLOSED (P237/P241), token TTL → CLOSED (P229/P230),
health provenance → CLOSED (P236 B8), `chk_box18/20` → BY DESIGN
(V15), the dev/demo-posture family (13 findings) → **IGNORED per
the owner's standing instruction**. Y17 (the e2e passkey cascade
teardown — structural, documented; 41 consecutive green runs)
stays REGISTERED. The UX/scope notes stay REGISTERED with the
narrowed state recorded (the D+1 overdue milestone exists —
`REMINDER_MILESTONE_DAYS` {14, 3, −1}; the D+2+ cadence is the
owner's scope decision). The regression assessment: CLEAN — the
four rungs' removed lines are reformat-class only (the vocabulary
block rewrites; every removed token re-verified present). The
definer census: **10 SECURITY DEFINER functions, 0 with PUBLIC
EXECUTE**; the three new tables' RLS posture: enabled AND forced.
The P144 f-string sweeper invocation (the read-only-transaction
workaround): Informational, documented, type-guaranteed (S608 not
flagged) — no action.

## The TDD legs (RED first — the two modules)

**Module A — `tests/core/test_break_glass_backstop_p242.py`:**
- a1: the rung row — the schema file carries the §P242 index block
  and the banner pair reads v1.2.81 (top AND end — the V7 lesson).
- a2: the DB row — the partial unique index exists on the live test
  DB with the `status = 'ACTIVE'` predicate (pg_indexes probe).
- a3: the invariant row (the P239 a2 live shape) — a second
  double-ACTIVE `FilingBreakGlass.objects.create` for one org
  REFUSES with IntegrityError (the DB backstop; RED on the unfixed
  tree where both rows land).
- a4: the service catch row — the genuine race's failure mode
  (the unique violation at the create seam) converts to the typed
  `break_glass_already_active`, never a raw IntegrityError.
- z-controls: the P241 floor rows stay green (the create's honesty
  gates unchanged — the knob, the census, the reason; the
  compute-only read unchanged; the operator review/revoke
  unchanged); the census HOLD row (45/150 after the rider — an
  index adds neither a table nor a policy).

**Module B — `tests/security/test_breach_flag_cutoff_p242.py`**
(the P179 fixture convention — the tmp-path corpus + the digest):
- b1: the stamp row — `screen_login` on a corpus-hit user stamps
  the cutoff in the SAME atomic write (`access_revoked_before` not
  NULL; RED on the unfixed tree).
- b2: the refusal row — a pre-flag access token is refused at the
  resource layer with the typed 401 `access_revoked` (the P229
  get_user gate; RED on the unfixed tree where it authenticates).
- b3: the discovery-login control — the corpus-hit user's FIRST
  login answers 200 with working tokens (the trio fires mid-login,
  the mint post-dates the stamp; the P137/P141/P143 journey rides
  untouched — the honest control that must stay green).
- b4: the once-stamp dedup control — the second `screen_login`
  returns before `_alert_user` (the dedup) and never re-stamps the
  cutoff.
- b5: the sweep row — `sweep_corpus` stamps the trio + the cutoff
  on a corpus-hit user (no login in flight; every pre-flag token
  dies at the next request).
- z-controls: the P141 next-login refusal (the typed
  `password_reset_required`) unchanged; the retire-password flow
  (the change-password cutoff event itself) clears the flag and the
  fresh login rides the fresh mint.

### Leg D — the matrix + the corpus + the docs

The full matrix on the remediated tree (both backend daemons
RESTARTED first, then PROVEN current — the census **45/150 both
DBs** — an index adds neither a table nor a policy, the first
census-HOLD rung since P204 with an OBJECT change; the fresh-boot
ON_ERROR_STOP proof re-run against the scratch DB): pytest (the
expected corpus-pin family — the VERSION-ERA pins move, the census
pins HOLD — re-pinned in-step, then green) · vitest 1316 · tsc 0 ·
eslint 0 · ruff ×3 0 · mypy 0/0 + the tests ratchet (the new
modules fully annotated) · rls_smoke 17/17 · e2e:full 86/86 (the
42nd consecutive mobile-nav live proof) · the env sweep (46/47/0 +
1/2/0 — no new keys this wave) · the Docker health self-test (the
constants HOLD 45/150) · the live census probe 45/150 on BOTH live
DBs (`scripts/apply_p242_rung.py` — idempotent) · the corpus
re-pin (`scripts/p242_repin_corpus.py` — the version-era pin
family, the p186 convention) + the corpus bump
(`scripts/bump_status_corpus_p242.py`): backend 4280 → 4280+N, the
badge re-aims, every corpus-truth surface follows (AGENTS/PAD/CLAUDE
headers + the Test-Coverage rows + the breakdown tables, the README
badge + Backend-Suite + Database rows, the API guide 3.99.47
PREPENDED to the preserved version ladder + the p207 head assertions,
the poster, TESTING.md, DEPLOYMENT §7 + the §4 verify comment + the
§13 ladder's v1.2.81 row, the docker runner expect-lines +
docker/README, the z-summary addendum + the session pointer, the
z-sandbox SKILL, the dev-sandbox SKILL — the p91 convention6 gate;
CHANGELOG 3.99.75) · the screenshots on the remediated :3000/:8000
pair under `docs/screenshots/` (the session-498 set) · the worklog
(Session 498 prepended) + `docs/session_498.md` + this plan + the
audit report.

## The acceptance evidence

The one-live-record invariant is a DB GUARANTEE (the second
double-ACTIVE insert refuses at the DB level — the live probe that
landed two rows on the unfixed tree now refuses; the race converts
to the typed `break_glass_already_active`, never a 500) · the
break-glass lifecycle rows stay green (the create gates, the
compute-only read, the operator review/revoke — the P241 module
byte-untouched semantics) · the census HOLDS 45/150 (the index adds
neither a table nor a policy — verified on both live DBs after the
rider) · a flagged user's pre-flag access token answers the typed
401 `access_revoked` (the live probe that answered 200 on the
unfixed tree) · the corpus-hit discovery login rides untouched (the
trio fires mid-login, the fresh mint post-dates the stamp — b3) ·
the once-stamp dedup holds (b4) · the P141 next-login refusal and
the retire-password flow unchanged (z) · the six P229/P230
lifecycle events unchanged (their own suites) · the register after
this wave: the audit's two rows CLOSED; Y17 + the UX/scope notes +
the branch-protection owner action stay REGISTERED; the
dev/demo-posture family stays IGNORED per the owner's standing
instruction.
