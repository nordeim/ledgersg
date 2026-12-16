# REMEDIATION PLAN — P233 — 2026-12-16 (session 471)

## The terminality-and-truth wave (the session's own audit: the EXPIRED tombstone's resurrection path + the F8 segment/race/lock hygiene + the trigger's literal-prefix hardening) + the unpinned-corpus re-aim (the six stale surfaces + the gate extension that kills the drift class)

The head: `486f036c` (the session-470 log commit on top of the P232
push `bd2253ed`; the code tree unchanged since P232). The environment
survived the recycle whole (PG 17.12 rootless with the v1.2.74 rung
on both live DBs — the evidence-append clause, the EXPIRED CHECK
widening, and the sole named FK verified present by this session's
own probes; Redis answering PING; the :8000/:8001/:3000 trio alive
and healthy). The baseline, re-verified BEFORE any change: **pytest
4061/4061 (8:10, zero failures — no live flake this session) ·
vitest 1314/1314 (160 files) · tsc 0 · eslint 0** · census 42/141
policies on both DBs · schema header v1.2.74 · the P232 gates 24/24
(inside the 4061).

## This session's own audit (the mandated fresh-eyes pass over the P232 changes)

Two read-only Explore legs (AUDIT-1: the F8/F7 statutory seam at
source — the create route's contract, the filing gate, the staleness
closure, the EXPIRED retirement, the trigger's append clause, the
middleware pin, with live DB probes; AUDIT-2: the corpus truth
across all ~30 status surfaces + the frontend mobile-nav/Tailwind v4
posture + the vitest/playwright configs) + the operator's own source
verification of every finding below. The three independent audit
reports
(`docs/Independent_Code_Review_Audit_Report_2026-12-16_{1,2,3}.md`)
re-validated against the tree: every finding they carry is either
FIXED by P227-P232, REGISTERED below, or in the IGNORED dev/demo
posture family (the owner's standing instruction — the z_sandbox
tunnel mirrors are intentional; untouched). The corpus truth holds
on every PINNED surface (the manifest, the badge, the AGENTS/PAD
status notes, the CHANGELOG head, the docker expect-rows, the
poster, the session log); the drift lives in the UNPINNED sub-rows
(the exact class the P213/P214 waves documented). The mobile-nav
verdict: the component, its three-tier defense (16 unit rows incl.
the real-tailwind-compile contract, 11 no-backend CI rows, 6 live
rows + navigation 6), and the Tailwind v4 posture (4.2.1, CSS-first,
no legacy config, the P23 translate-transition trap fixed and
pinned) are all CLEAN at source — one benign shadcn `dark:` scaffold
residue in `alert.tsx` (fixed dark theme, identical value; no visual
divergence). The findings — the validated material for this wave:

| # | Finding | Severity | Validation this session | Fix (row) |
|---|---------|----------|------------------------|-----------|
| Z1 | **The EXPIRED tombstone is RESURRECTABLE via the force-recompute seam (the retirement is not actually terminal).** `generate_f5`'s immutability gate refuses only FILED/AMENDED; an EXPIRED row falls to the force branch (`force_recalculate=true`) and the compute path writes `status = "COMPUTED"` — the tombstone un-dies. The P232 remedy chain itself advertises the path: the expired filing refusal says "compute the return first", the next refusal says "use force_recalculate". Two harms: (a) with a successor minted (the normal post-retirement state) the resurrecting UPDATE violates `uq_gst_return_f7_active` → unhandled IntegrityError → 500 (the crash class this wave family exists to close); (b) without one, the full un-death chain is walkable: force-compute → extend (COMPUTED is ACTIVE) → file — a request IRAS "deleted" files as a live correction, contradicting the tombstone doctrine the ADR documents | Medium (statutory integrity; the c4 docstring's "never a resurrection path" claim is only pinned at `file_return`) | CONFIRMED at source by AUDIT-1 + this session's read of the gate, the compute write, the constraint predicate, and the extension gate | B1 + the gate rows |
| Z2 | **`create-f8` 500s on the degenerate same-day segment.** The empty-segment clamp fires only on `segment_start > dereg` (strict); `gst_reg_date == gst_dereg_date` (no filed F5) or a last filed F5 ending `dereg − 1 day` derives `segment_start == dereg` → the insert hits `chk_return_dates` (`period_end > period_start`) → IntegrityError → 500. The settings surface refuses only `dereg < reg`, so the state is API-reachable; the P232 route makes it publicly reachable for the first time | Low (a 500 on an odd-but-reachable org state; full rollback, C-04-safe) | CONFIRMED at source by AUDIT-1 + this session's boundary walk of the derivation | B2 + the gate rows |
| Z3 | **The `create-f8` idempotence race: two concurrent POSTs → one 201, one 500.** The filter-then-create is not serialized; the second insert blocks on the first's uncommitted unique entry and raises (`uq_gst_return_f5_f8_period` is exactly the backstop — no corruption, a transient 500 under a deliberate double-submit) | Low | CONFIRMED at source by AUDIT-1 (Reasoned — concurrency not executed) | B3 + the gate rows |
| Z4 | **The staleness-closure TOCTOU: a concurrent `declare_final_return` can land a declaration the mutation never voids.** `_get_f8_for_declaration` is a plain read (no `select_for_update`); the void decision reads the stale in-memory declaration. A declaration committed between the read and the asset insert is never voided; `file_return`'s gate checks only non-NULL, so a contradictory declaration can reach FILED via deliberately interleaved requests (integrity-of-evidence, not an authorization break — the actor is the org's own CanFileGST member) | Low | CONFIRMED at source by AUDIT-1 (Reasoned) | B4 + the gate rows |
| Z5 | **The a6 viewer pin is not attributable to CanFileGST.** The P232 viewer fixture uses `force_authenticate` — no Bearer, no session → the tenant middleware takes the anonymous branch, `request.org_id` is never set, and `IsOrgMember` (listed before `CanFileGST`) denies → the 403 stands with `CanFileGST` REMOVED from the view. The file's own step-up rows already mint Bearers (the pattern at line 226) | Low (test-coverage gap; the production view does carry the permission — verified) | CONFIRMED at source by AUDIT-1 + this session's middleware-branch trace | B5 (the fixture re-point + a control row) |
| Z6 | **The trigger's "append-only" notes check is not literally append-only.** `NEW.notes LIKE (COALESCE(OLD.notes, '') \|\| '%')`: (a) a `%`/`_` inside OLD.notes (operator override text lands in notes at filing) acts as a wildcard, so a REWRITE of the historical region passes; (b) the NULL→text introduction is permitted (the service's own stamp shape — sanctioned by design, but the LIKE form documents it badly). The JSONB containment half is sound | Low (defense-in-depth: the writer is already a SQL-level actor; the FILED→AMENDED clause permits arbitrary notes anyway — P232 strictly narrowed the posture; this closes the residual escape) | CONFIRMED at source by AUDIT-1 + this session's read of the clause and the stamp shape | the v1.2.75 rung + the gate rows |
| Z7 | **The unpinned-corpus drift family (six surfaces).** README's breakdown table (Frontend "1242 passing (151 files", E2E "85 specs (15 + 70)"), README's exec block ("795 tests, 97 files", "38 backend-gated", "all 53 tests"), README's "Latest Milestone" heading (P110, 122 waves stale), DEPLOYMENT §9's vitest row ("845 tests (101 files"), the sandbox-setup SKILL's header ("4036 — the P231 count") + its P232 note ("4060/5460" — the pre-invariant figure), and the Hostinger SKILL's arithmetic line ("4016 passed + this 1 = 4061" — mangled; 4060+1). The pinned surfaces all hold; the README backend row's attribution is also one wave behind ("+19 the P230") | Low (docs truth — the exact unpinned-sub-row class the P213/P214 waves documented) | CONFIRMED at source by AUDIT-2 (surface-by-surface walk) + this session's spot re-reads | C1 (the re-aim) + C2 (the gate extension) |
| Z8 | **The version-cell lag:** AGENTS.md and PAD carry "Version: 3.99.49" (the P216 re-aim) while the CHANGELOG is at 3.99.65 → this wave lands 3.99.66. The API guide's own counter (3.99.37) is its documented convention (offset by design); CLAUDE's header is the self-declared N-3 drift-doctrine surface (points at the manifest — by design) | Low (docs truth) | CONFIRMED at source by AUDIT-2 | C1 (in-step) |
| Z9 | **`scripts/bump_status_corpus_p232.py` is internally inconsistent** — its constants say 4061/5461 but its docstring/notes/sweeps carry the pre-invariant 4060/5460 (the +1 p228 row was hand-corrected around the script). A historical artifact, but the next agent reading it inherits the confusion | Low (ops hygiene) | CONFIRMED at source by AUDIT-2 | C3 (the note-up) |
| Z10 | **The register re-validated at source this session:** M04's deeper pieces (the retained-asset exact-box compute into Boxes 1/6, the cross-cancellation-supplies inclusion — the outstanding-RETURNS gate exists; the outstanding-PAYMENTS piece rides M05's reconciliation), M05 (the payment reconciliation — append-only settlement allocations), M06 (the UEN claim-verification), M07 (the filing-governance defaults) + the standing rows (the branch-protection owner action, the UX/scope notes, the revoke_session rider, the tests-tree mypy pin, the daemon-equipped Docker run, Y17, Y18, the refresh straddle + mint-span residuals, the p186 load-sensitivity). The dev/demo posture family stays IGNORED per the owner's standing instruction | REGISTERED | Re-validated | stays REGISTERED |

## The fix (TDD-first — Leg A gates RED on the unfixed tree, then Leg B, then C/D)

Schema rung **v1.2.75** this wave (ONE piece; the census HOLDS at
42/141 — no tables, no policies): the immutability trigger's
evidence-append clause swaps the LIKE prefix test for the LITERAL
prefix test (`left(NEW.notes, length(COALESCE(OLD.notes,''))) IS NOT
DISTINCT FROM COALESCE(OLD.notes,'')` — a rewrite of the historical
region is refused whatever wildcard characters it contains; the
NULL→text introduction stays sanctioned, now by an explicit
zero-length-prefix argument instead of a `'%'` pattern). The three
bodies in step: the §11e section, the v1.2.75 rung section, and
`scripts/apply_p233_rung.py`.

### Leg A — the gate modules (RED first)

`tests/gst/test_expired_terminality_p233.py` (the Z1 family):

- **e1 (the resurrection refused):** an EXPIRED F7 (retired via the
  P232 flow) → `generate_f5` with `force_recalculate=True` → the
  typed immutable-status refusal naming 'EXPIRED'. RED (the row
  un-dies to COMPUTED today).
- **e2 (the plain path refused too):** the same row WITHOUT force →
  the same refusal (the gate covers both branches). RED (the force
  branch's message differs today — the non-forced refusal fires but
  names the force remedy).
- **e3 (the control — the doctrine's honest scope):** a REVIEWED F5
  force-recomputed → still succeeds (the pre-filing refresh
  contract, P14/C-2, unchanged). GREEN today and after.
- **e4 (the successor world stays consistent):** after e1's refusal,
  the period's successor F7 remains the ONLY ACTIVE F7 (the unique
  holds; the tombstone stays EXPIRED in the lister). GREEN (rides
  e1's fix — the assertion crashes on the unfixed tree only via e1).

`tests/gst/test_f8_segment_repairs_p233.py` (the Z2/Z3/Z4/Z6
family):

- **f1 (the degenerate segment refused typed):** a dereg-ready org
  with `gst_reg_date == gst_dereg_date` (no filed F5) → POST
  `create-f8/` → the typed 400 `f8_degenerate_segment` (the honest
  refusal: the one-day registration cannot form a prescribed
  accounting period). RED (the 500 fires today).
- **f2 (the one-day-remainder edge):** a filed F5 ending
  `dereg − 1 day` → the same typed refusal. RED (the 500 today).
- **f3 (the control — every legal segment still creates):** the
  normal segment (reg < dereg, no F5) → 201 (the P232 contract
  unchanged); the empty-segment clamp case (a filed F5 ending ON the
  dereg date) → 201 with the reused bounds (the P195 doctrine
  unchanged). GREEN today and after.
- **f4 (the race returns the winner):** the idempotence filter
  monkeypatched to miss (the lost-race simulation — the row exists,
  the filter returns None) → the service catches the unique
  violation, re-reads, and returns the EXISTING F8 (never a 500).
  RED (the IntegrityError propagates today).
- **f5 (the lock pin):** `_get_f8_for_declaration`'s queryset
  carries `select_for_update` (the source-level p18 doctrine — the
  TOCTOU closure; the void decision reads a LOCKED row). RED.
- **f6 (the trigger's literal prefix):** on the live test DB, an
  AMENDED row whose notes carry a `%` wildcard: the sanctioned
  append (notes grown by a suffix) PASSES the trigger; the REWRITE
  (the historical region altered — passes the old LIKE, fails the
  literal test) is REFUSED. RED (the rewrite passes today).
- **f7 (the NULL introduction stays sanctioned):** an AMENDED row
  with NULL notes receiving the stamp's fresh notes line → the
  trigger admits it (the service's own shape — the zero-length
  prefix). GREEN today and after.

`tests/gst/test_f8_creation_route_p232.py` (the Z5 repair, in the
P232 module itself — the fixture is the finding):

- **B5:** `_viewer_client` re-pointed to a Bearer-minted client (the
  file's own step-up pattern) + **a5b (the attributability
  control):** the same Bearer viewer CAN read the returns list
  (200 — `IsOrgMember` admits them; `request.org_id` is set) while
  `create-f8/` refuses 403 → the refusal is `CanFileGST`'s alone.
  RED (the control 403s today — the fixture never set org_id).

`tests/security/test_corpus_pins_p233.py` (the Z7 gate extension —
the drift class dies):

- **g1 (the README breakdown table):** the Backend/Frontend/E2E rows
  carry the manifest's counts (4061-family backend, 1314 web, 86 e2e
  15+71). RED (1242/151, 85/70 today).
- **g2 (the README exec block):** `npm test`'s parenthetical carries
  the manifest's web count + file count; the e2e lines carry 15/71/
  86. RED (795/97, 38, 53 today).
- **g3 (DEPLOYMENT §9's vitest row):** the row carries the manifest
  count. RED (845/101 today).
- **g4 (the sandbox-setup SKILL header):** the header carries the
  manifest's backend count. RED (4036 today).
- **g5 (the version cells):** AGENTS.md + PAD carry the CHANGELOG's
  current version (3.99.66). RED (3.99.49 today).

### Leg B — the implementation

- **B1 (Z1):** `generate_f5`'s immutable-status refusal widens to
  `("FILED", "AMENDED", "EXPIRED")` — the tombstone joins the
  statutory-record family; the message names the remedy honestly
  (the successor F7 is the live request; a fresh request is the
  operator's path after a retirement).
- **B2 (Z2):** `create_f8_final` refuses the degenerate segment
  typed (`f8_degenerate_segment`) after the clamp — when
  `segment_start >= gst_dereg_date` the derived period cannot
  satisfy `chk_return_dates`; the copy explains the two shapes (the
  same-day registration; the one-day remainder) and the operator's
  remedy.
- **B3 (Z3):** the create wraps in `try/except IntegrityError` →
  re-read → return the existing row (the lost race answers 201 with
  the winner's F8 — the idempotence contract extended to the
  concurrent world).
- **B4 (Z4):** `_get_f8_for_declaration` locks
  (`select_for_update`) — every declaration/schedule mutation and
  the declare flow read a LOCKED row (the file_return lock's own
  doctrine, one seam up).
- **B5 (Z5):** the viewer fixture re-point (Leg A's in-module row).
- **B6 (Z6):** the v1.2.75 rung — the literal prefix test in the
  three bodies + `scripts/apply_p233_rung.py`, applied to BOTH live
  DBs, fresh-install-proven on a scratch DB (the P232 probe
  doctrine).

### Leg C — the corpus re-aim + the docs (after the gates go GREEN)

- **C1:** the six drifted surfaces re-aimed (README breakdown rows +
  exec block + milestone heading; DEPLOYMENT §9 + §11 note; the
  setup-SKILL header + P232 note; the Hostinger arithmetic line; the
  AGENTS/PAD version cells) — via `scripts/bump_status_corpus_p233.py`
  (the P232 precedent), with the final counts from the live gates.
- **C2:** the p233 corpus-pins gate (Leg A's g1-g5) — the unpinned
  surfaces become pinned; the next count change without a matching
  surface edit FAILS the suite.
- **C3 (Z9):** the p232 bump script's stale figures noted-up (the
  historical-artifact annotation, not a rewrite — the script already
  ran; its docstring gains the 4061/5461 correction note).
- **C4:** `CHANGELOG.md` 3.99.66 entry; the API guide's new typed
  codes (`f8_degenerate_segment`, the expired immutability refusal)
  + its version bump; the poster's figures if the badge count
  moves; DEPLOYMENT §13's ladder row (v1.2.75); the setup-SKILL's
  session note; `worklog.md`; `docs/session_471.md`.
- **C5 (the deliverables):** the session-471 screenshot set (the 10
  canonical captures incl. the mobile-nav pair); the `.env.example`
  parity proof (this wave reads ZERO new env vars — the p215 seam
  family re-proven); the backend Docker set (the v1.2.75 rung probe
  in `tests/check_docker_health.py`, the compose/initdb/service
  scripts re-verified); the docker/ mirror surfaces' count bumps
  (README expect-rows, run script, z-sandbox SKILL, env addendum,
  refresh summary); README/AGENTS/CLAUDE's alternative-deployment
  pointers re-verified.

## The execution order

1. Leg A gates written → RED verified on the unfixed tree (the
   counts recorded).
2. Leg B implementation → the gates GREEN.
3. The v1.2.75 rung applied to both live DBs + the scratch-DB
   fresh-install proof.
4. The fallout run (the full pytest) → classification → the corpus
   bump (C1) → the final matrix: pytest x2, vitest, tsc, eslint,
   ruff, mypy, rls_smoke, e2e:full (the 24th consecutive mobile-nav
   proof), the p233 corpus gate.
5. Leg C docs + the deliverables → the worklog + the session log.
6. The commit + the push (the SSH wrapper, main only).

## The registered remainder (unchanged)

M04's deeper pieces (exact-box compute, cross-cancellation
supplies), M05 (payment reconciliation), M06 (UEN verification),
M07 (governance defaults) — each its own rung+ADR wave. The
dev/demo posture family stays IGNORED (the owner's standing
instruction).

## The execution record (appended post-completion — the P232 convention)

**RED verified:** 14 RED + 6 controls across the gate family on
the unfixed tree (e-family 3 RED + 1 control; f-family 6 RED + 4
controls; g-family 5 RED; the P232 module's a5b control GREEN
with the re-pointed fixture — the original fixture's tautology
proven by a5b's own pre-fix failure: the middleware denied the
PENDING member at the RLS seam).

**The rung:** applied + verified on BOTH live DBs
(`scripts/apply_p233_rung.py` — the literal-prefix clause
present, the LIKE form retired, both probes 1/0 on each DB);
fresh-install-proven on a scratch DB (FRESH LOAD OK — the census
141, the EXPIRED CHECK, the literal clause). The p228
identical-bodies constraint reshaped the rung mid-flight: the
P233 rung OWNS the re-application (the P232 rung's duplicate
body retired in-step as a pointer comment) — the two-definition
invariant holds.

**The fallout run (17 → 0):** 15 corpus-family (the bump +
three stragglers the gates themselves caught: the poster's meta
description, the CLAUDE database row, the poster's comma-form
stat note) + the p158 raw-scan (the new comments' possessive
apostrophes broke the RS-AT quote-pairing — the P232 lesson
re-applied, all added schema comments made possessive-free) +
the p160 lint (the ruff/format pass; the tests-tree mypy ratchet
held by writing the three gate modules mypy-clean).

**The substrate recovery's trio (three PRE-EXISTING latent
tooling defects, none P233 fallout — the full matrix's
consecutive e2e runs surfaced the residue, the canonical
recovery path then refused it):** (1) the GC's disable list
predated P119's `trg_journal_entry_no_delete` (widened in-step;
proven live — 28 accumulated probe orgs / 3787 rows / 11921
audit orphans collected); (2) the reset gate's profile checker
predated P129's address mint (aligned); (3) the reset's marker
mint predated P129's spec payloads (the E2E-P45-ORIGINAL marker
minted address-less — the credit-notes spec's reuse branch then
refused under the full tax-invoice gate; a fresh-host landmine —
the marker minting now mirrors the specs' payloads with an
idempotent restore). The full recovery re-proven end-to-end:
the dev-DB reload at v1.2.75 → migrate → bootstrap → **RESET
OK** (the canonical 12/0/0/1/4 world, probe set 0/0, 0 orphans).

**The final matrix:** pytest **4081/4081** · vitest 1314/1314 ·
tsc/eslint/ruff ×3 0 · mypy 0/0 + the tests-tree ratchet 3441 ·
e2e:full **86/86** (mobile-nav 17/17 — the 24th consecutive
proof) · rls_smoke 17/17 · census 42/141 · schema v1.2.75 ·
badge **5481** · the corpus pins green · the .env.example parity
holds (zero new env vars) · the API guide 3.99.38 · screenshots
**2794-2803**.
