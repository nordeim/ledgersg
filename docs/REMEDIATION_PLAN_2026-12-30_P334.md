# REMEDIATION_PLAN_2026-12-30 P334 — the P331–P333 diffs under fresh eyes + the eight 2026-12-28/29 reports' un-dispositioned rows + the P333 §3 standing register re-validated (session 673 — plan validated; waves A–H executed with TDD)

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (act only on
outcome/results feedback); Django 6.1 the standing skip; z_sandbox
dev/demo warnings ignored BY DESIGN — `https://ledgersg.jesspete.shop` /
`https://ledgersg-api.jesspete.shop` are the intentional dev/demo mirror
(do not change the z_sandbox dev env settings); `skills/` excluded from
code checking, testing, compilation.

**Register sources, all re-validated at source this session (2026-12-30)
against the P333 tree (`a4ca678e`, the P333 wave `0a7ba673` + the
owner's session log):**
- three INDEPENDENT fresh-eyes reviews of the P331–P333 diff
  (`388c7d2b..0a7ba673`) — the backend half, the web/ops half, and the
  standing-register half — every pivotal claim re-verified by the
  orchestrator at source or in a browser before entering this ledger;
- the EIGHT reports `2026-12-29_1..5` + `2026-12-28_2..4` walked
  finding-by-finding against the P319–P333 ledgers: every wave-executed
  row reads PRESENT at source (zero FIX-MISSING); the rows that appear
  in NO ledger are dispositioned here (§0 group "r4 un-ledgered");
- the environment rebuilt from the repo's own scripts (the dev-sandbox
  skill §1–§7 + §3a); the baseline on the UNMODIFIED tree measured
  pytest **5627/0/0** (524 s), the mobile-nav live audit **17/17**.

## §0 Validation ledger (what was claimed vs what the tree shows)

| Row | Claim | Validated at source / in browser | Disposition |
|---|---|---|---|
| BE M-1 (P332 follow-through) | the reload guard treats `ledgersg_force_reload=0` / `=false` as "force" | `database_schema.sql:89-96` tests `:{?var}` (DEFINED-only); psql 17 probe: the force branch is taken for `=1`, `=0` AND `=false`; the nested form (`\if :{?v}` → `\if :v`) forces only on `1`; the P332 rehearsal covers bare + `=1` only | **Wave A** — a compose default `${LEDGERSG_FORCE_RELOAD:-0}` would destroy a populated volume |
| BE M-2 (production posture) | a blank `REQUIRE_FILING_MFA=` defeats the production `default=True` | `.env.example:158` ships the key blank; the documented `sed … .env.example > .env` step reproduces it; decouple probe: blank → `False`, absent → `True`, `true` → `True`; `production.py:256` | **Wave B** — the documented deploy path silently disables filing MFA |
| BE L-1 (P333 C2 follow-through) | the fourth cookie-minting site (`webauthn_assertion_finish_view`) is unguarded | `auth.py:1212-1280` sets session cookies at `:1277`; `refuse_cross_site` is called only at `:154/:217/:268`; the `_same_site` docstring claims every cookie-bearing endpoint is guarded | **Wave C1** |
| BE L-2 (design residual) | `same-site` sibling origins and Fetch-Metadata-less browsers pass the guard | `_same_site.py:54-62` refuses the exact token `cross-site` only | **REGISTERED** — the narrow Origin arm recorded in §3 (a posture change; Correctness over a LOW residual) |
| BE L-3 (P159 follow-through) | the atomic-error lint is blind to `DuplicateResource` and seven other typed raises | `atomic_error_lint_p159.py:45-51` names six classes (four of them non-existent); `common/exceptions.py` declares twelve `LedgerSGException` subclasses — the P333 A1 defect (`raise DuplicateResource` after `.create()`) was never lintable. **Corrected in execution:** the widened lint's first live run then flagged `PaymentService.allocate` — a FALSE POSITIVE: the method is `@transaction.atomic()`-decorated (`payment_service.py:577`) and the lint's depth walk saw `with`-blocks only. The 310-line re-indent was reverted; the lint learned decorators (pinned both ways) and `test_allocate_atomic_p334.py` stands as a CHARACTERIZATION pin, not a RED→GREEN fix | **Wave F1** |
| BE I-1 | two envelope shapes for one exception; `wrap_response` ERROR-logs expected typed refusals | `common/views.py:46-96` — four classes short-circuit, every other typed refusal hits `logger.error(..., exc_info=True)` + re-raise; `details` omitted-when-empty vs the handler's always-present `{}` | **Wave F2** |
| WEB M-1 (owner's concern — the mobile navigation) | **NOT a Tailwind v4 bug.** The drawer cannot scroll and hides its own bottom on real phones; the header obscures the drawer's first focusable | In-browser (Playwright, the dev stack): phone landscape 667×375 and 740×360 — aside `scrollHeight` 481 inside a 360–375 px `h-screen` fixed box, `overflow-y: visible`: **Banking / Reports / Settings render below the aside's bottom and cannot be reached**; the `absolute bottom-0` footer covers a nav link; Pixel 5 portrait — `elementFromPoint` at the logo link's centre returns the HEADER (`shell.tsx:274` and `:461` share `z-50`; the header is later in DOM order) — WCAG 2.2 SC 2.4.11 Focus Not Obscured. The v4 trap sweep is CLEAN (the `translate` transition list `:290`, `@property` registration, every class token compiles) | **Wave E1** — `top-16 md:top-0` + `h-[calc(100dvh-4rem)] md:h-screen` + `flex flex-col overflow-y-auto` + a static `mt-auto` footer; a landscape e2e row + a logo-not-obscured row |
| WEB L-1 | `mfa_state_changed` leaves the login form on the code step | `login/page.tsx:147-150` sets the message, never `setMfaStep(false)`; the code input stays `required` | **Wave E2** |
| WEB I-1 | the amend step-up retry leaves `amendStepUpPending` set on success; the full-matrix Playwright projects duplicate the mobile-nav specs | `reports-client.tsx:309`; `playwright.config.ts:128-147` (only `chromium` ignores them) | **Wave E3/E4** |
| r4 L-02 (standing since P330) | five wrong re-auth passwords in one minute on ANY token-bearing seam lock the whole account (a stolen session can lock the user out) | one shared verifier `verify_password_with_lockout` (`auth_service.py:873-931`) increments `failed_login_attempts` for `mfa_service` ×3, `webauthn_service` ×3, `change_password` ×1; the per-minute decorators (5/min) sit above it; Redis is the cache in every profile | **Wave D1** — the token-bearing seams count in Redis (typed `reauth_locked`), the account counter stays the login counter; the P145 pins re-aimed |
| r4 L-06a/b (standing) | an abandoned enrolment stays "pending" forever; `GET /auth/mfa/` cannot say how many recovery codes remain | `mfa_service.py:708-735` confirms any live unconfirmed row with no age bound; `status()` `:871-879` returns two booleans | **Wave D2/D3** — no rung |
| r4 L-06c (standing) | recovery-code regeneration needs a new audit word | the vocabulary `chk_event_log_action` + the `append_event` whitelist carry no word; `action VARCHAR(30)` | **REGISTERED** — the v1.2.109 rung's third member |
| r4 L-09 (un-ledgered) | `extend_f7_deadline` is the only filing-adjacent seam without step-up | `return_service.py:3871`; `require_step_up` is called at filing `:2346`, amend `:3526`, gst_registration `:4342`, gst_payment `:4892/:5191` — never here | **Wave G1** |
| r4 L-13 (un-ledgered) | the web never renders the filing declaration's `apportionment_gl` / `supersession_reversal` skip lanes | `reports-client.tsx:2116` reads `filing_declaration`; no skip-lane render | **Wave E5** |
| r4 L-08 (un-ledgered) | the SQL twin `gst.compute_f5_return` has no production caller and no parity pin | no caller; no parity test | **REGISTERED** (a twin-parity suite or a reference-only pin — next wave; a parity test may surface a rung) |
| r4 L-11 (un-ledgered) | the pay seam cannot record "no payment required" (net GST < S$5) | `pay_return` refuses `payment_amount <= 0`; `NO_PAYMENT_REQUIRED` is a derived display state | **REGISTERED** (accounting-owner call) |
| 12-29_3 H-04 (un-ledgered) | four of the five P325 RESTRICT families carry no dynamic ORM-delete row | `test_statutory_fk_retention_p325.py:123` deletes only for break-glass | **Wave F7** |
| 12-29_4 §3.1 (un-ledgered) | `test_rung_v1_2_100_p294.py:246` leaves a temp directory | `tempfile.mkdtemp(prefix="p318-pathless-")` with no cleanup | **Wave F6** |
| OPS L-1/L-2 | `stack_test` swallows an `apt-get` failure; `stack_seed` leaks its temp log on Ctrl-C; `apply_p331_rung.py` dies with a raw `ValueError` on a missing marker | `backend_api_service_docker.sh:1020`, `:778-796`; `apply_p331_rung.py:68-70` (the P332 twin guards `:89`) | **Wave F3/F4/F5** |
| OPS L-3 (found by the wave's OWN full run) | an in-process `django.setup()` orphans every pre-existing logger for the rest of the session — every later root-handler (`caplog`) "not logged" assertion is vacuous, every "logged" one a full-run-only failure | the first full run failed this wave's F2 row alone-after-the-suite (it passed in isolation); a per-test trace of the logging state across all 5698 rows: at `tests/peppol/test_transmission_lifecycle_p81.py::TestBeatTaskSeeding::test_seed_script_is_idempotent` `common` and `common.views` flipped to `disabled` and stayed so for the remaining ~2850 tests — that test loads `scripts/seed_beat_tasks.py` in-process, its import-time `django.setup()` re-runs `dictConfig(LOGGING)` (`setup()` is idempotent for the app registry, never for logging), and the testing profile carried `disable_existing_loggers: True` (CPython `_handle_existing_loggers`; verified on this interpreter). The class P161 named "the full-run root cause" — its third reproduction, fixed then by a per-test flag clear; this is the fourth | **Wave F9** — the ROOT fix (the testing profile carries `False`), not a fourth per-test workaround; an order-proof pin rebuilds the hazard itself |
| INFO D1 | `ALTER DEFAULT PRIVILEGES IN SCHEMA audit GRANT SELECT, INSERT` still grants INSERT on FUTURE audit tables | `database_schema.sql:5265-5266` (P332 revoked the existing table only) | **REGISTERED** — the v1.2.109 rung's first member (`GRANT SELECT ON TABLES` + the live-volume twin; census-blind) |
| INFO S-3 | two fresh-boot ledger rows read `'STANDALONE-UPGRADE'` | `database_schema.sql:13535`, `:13657` | **REGISTERED** — rides the same rung |
| INFO S-2 | the rung-ledger checksum is the CURRENT file's hash for every row (nothing reads it) | `scripts/_stamp_schema_rung.py:424-458` | **REGISTERED** (engineering; next wave) |
| INFO | legacy rows with a NULL `computed_boxes_snapshot`: the reduction lane is unreachable — the fallback equals the filed figure, so there is nothing to reduce | `apportionment_service.py:282-301` | **CLOSED AS NO-DEFECT** (re-classified from P333's register) |
| DOC | P330 §0 mis-cites three report-4 IDs (root causes correct) | r4 uses H-04 / M-04 / M-05 for the rows P330 cites as `1/4/5 H-02`, `1/2/4/5 M-02`, `1/4/5 M-01` | **Wave H** (ledger precision) |
| ENV | `apps/web/AGENTS.md` is auto-generated by `next dev` and already ignored (`.gitignore:81`) | `git status` clean | no action |

Checked and clean by the three reviews: the apportionment `_allocate`
sum (exact across 19,186 random pools; every leg positive), the
`PURCHASE` posting-type tuple, the key denylists (every Fernet-accepted
encoding of the published literals is refused), the F7 date-expired
predicate (inclusive due date, one shared predicate), the period-create
atomic block, the coverage ordering key, the v1.2.107/v1.2.108 rung
idempotency, the MFA/AP hygiene bodies, the one-toast-per-refusal amend
contract (TanStack callback order read at source), the Playwright/vitest
configs, the shell/Docker static checks (`bash -n`, YAML load, AST).

## §1 The validated register → waves (execution order)

- **A (MEDIUM — data-safety):** the guard nests the value check
  (`\if :{?v}` → `\if :v`); RED: a real-PG rehearsal with
  `-v ledgersg_force_reload=0` over a populated scratch database is
  REFUSED and the sentinel survives. A fresh-load preamble change —
  no applier, no version move (v1.2.108 holds; the drill's never-trail
  check is untouched).
- **B (MEDIUM — production posture):** `production.py` reads
  `REQUIRE_FILING_MFA` empty-tolerant (blank/whitespace → the `True`
  default); RED: the production profile loaded with the key blank
  answers `True`. The template is left as-is (a `true` template value
  would flip the development profile).
- **C (LOW — the guard completed):** `refuse_cross_site` is the first
  statement of `webauthn_assertion_finish_view`; RED: 403
  `cross_site_request_refused` + no `Set-Cookie` on that route.
- **D (LOW — auth lifecycle):** D1 `verify_password_with_lockout(…,
  reauth=True)` on the six token-bearing MFA/WebAuthn seams +
  `change_password` — failures count in a Redis key (5 / 15 min) and
  answer the typed `reauth_locked`; the account counter and
  `begin_login` are untouched; the P145 pins re-aimed. D2 a pending
  enrolment older than 10 minutes is revoked on confirm with the typed
  `enrolment_expired`. D3 `status()` carries `recovery_codes_remaining`.
- **E (MEDIUM/LOW — web):** E1 the drawer geometry (above) + the two
  e2e rows; E2 `setMfaStep(false)` on `mfa_state_changed`; E3 the retry
  clears `amendStepUpPending`; E4 the full-matrix projects share the
  mobile-nav ignore; E5 the filed-return detail renders every non-null
  `skipped` lane as an `Alert`.
- **F (LOW — lint/ops/test hygiene):** F1 the P159 lint resolves the
  typed-raise names from `common.exceptions`; F2 `wrap_response`
  catches `LedgerSGException` once (no ERROR log for an expected
  refusal; `details` always present, the handler's shape); F3 the
  `stack_test` apt-get failure aborts; F4 `stack_seed` traps its temp
  log; F5 `apply_p331_rung.py` guards the marker lookups; F6 the p294
  temp dir is cleaned; F7 four ORM-delete sibling rows; F8 the F7
  inclusive-boundary pin + the same-site positive control; F9 (after the
  first full run) the testing profile stops orphaning the session's
  loggers — `disable_existing_loggers: False`, the root cause of P161's
  "full-run root cause" class, traced to its exact source this wave.
- **G (LOW — API contract):** `extend_f7_deadline` requires the
  `filing` step-up window (`mfa_step_up_required` 403 as every sibling
  seam); the web F7 deadline dialog rides `StepUpPrompt scope="filing"`.
- **H (docs/Docker/corpus):** the API guide 3.120.0 addendum (the
  `enrolment_expired` 400, `recovery_codes_remaining`, `reauth_locked`,
  the webauthn-finish 403, the F7-extension step-up); DEPLOYMENT.md
  re-walked; the poster cells; the dev-sandbox skill §3b (this
  session's nine lessons: the psql `\if` probe idiom, the nav-geometry
  probe, the bind-mount path note, the full-run-before-pinning rule, the
  logging-orphan trace); the Docker files re-verified
  statically (`bash -n`, YAML, the 367 artefact pins); the P330 §0 ID
  citations; the `_same_site` docstring; AUDIT_INDEX re-pinned P334;
  README/AGENTS/CLAUDE cells; the manifest P334/session_673; the
  worklog + `session_673.md`; `p334_*` screenshots; `.env.example`
  sweep.

## §2 Execution status and gates

Executed in session 673 with TDD (RED measured, then GREEN), in the
order A → B → C1 → D1 → D2/D3 → E1–E5 → F1–F8 → G1 → H, then — after
the first full run — F9 and the nine sibling re-aims (the attempt
history below).

**Test files landed** (RED measured on the P333 tree unless marked
characterization): A `test_schema_reload_guard_value_p334.py` (4 — a
real-PG rehearsal: `=0`/`=false` returned 0 and wiped the sentinel);
B `test_require_filing_mfa_blank_p334.py` (12 — the whitespace member
was a BOOT CRASH at `base.py` import); C1
`test_same_site_webauthn_finish_p334.py` (11); D1
`test_reauth_lockout_isolation_p334.py` (7 — after four wrong re-auth
passwords the account counter read 4) + three P145 pins re-aimed; D2/D3
`test_mfa_lifecycle_gaps_p334.py` (6); E1 `e2e/mobile-nav-geometry-p334.spec.ts`
(3 — RED 3/3: the drawer top read 0 under a 63px header) +
`e2e/mobile-nav-mocks.ts` (the lifted helpers); E2
`login-mfa-state-changed-step-reset-p334.test.tsx` (1); E5
`filing-declaration-lanes-p334.test.tsx` (4); F1
`test_atomic_lint_ledger_resolution_p334.py` (11) +
`test_allocate_atomic_p334.py` (2, characterization); F2
`test_wrap_response_typed_map_p334.py` (10 — RED: four subclasses hit
the ERROR arm; `details` absent) + the P333 A1-c pin re-aimed to the
guide's unified shape; F7/F8 `test_retention_siblings_boundary_p334.py`
(5, characterization); G1 `test_f7_deadline_step_up_p334.py` (4 — RED:
`unexpected keyword argument 'actor_id'`) +
`f7-deadline-step-up-p334.test.tsx` (3); F9
`test_logging_orphan_hazard_p334.py` (2 — RED measured on the
orphaning profile for BOTH rows; the first f9b RED was a path bug in
the test itself, caught because it still failed after the fix, and
re-measured). E3/E4/F3–F6 are code/test
hygiene gated by their existing suites. **The P334 rows total 71 + 2**
(`pytest --collect-only`: 5700 collected).

**Gates on the final tree** — pytest **5700/0/0** (the zero-skip suite;
+72), vitest **1493/1493 (186 files; +8)**, tsc **0**, eslint **0**
(run in two halves under a bounded heap — the sandbox's 8 GB is shared
with a 5 GB harness process; see the dev-sandbox skill §3b), ruff ×3
**0**, the mypy ratchets **0/0 (product) + 3428/3428 (tests)**, the
atomic-error lint clean (47 modules), e2e **89** through the canonical
runner (75 chromium + 14 mobile-nav), the mobile-nav live audit
**17/17**, the env sweep zero drift, the corpus-pin gates **99/99** (the fourteen manifest/AUDIT_INDEX readers, run standalone — every doc-pin suite green inside the 5700 full run).
The manifest P334/session_673; schema v1.2.108 HOLDS.

**Attempt history, honestly:** the first full pytest on the unmodified
tree measured 5627/0/0 (the environment proof). The first mypy-ratchet
pass after the code waves grew BOTH ratchets (one product `Any`-return,
31 test-tier annotations) — fixed to 0/0 + 3428/3428 before any
count was re-pinned. The first ruff pass carried 12 mechanical findings
(all this wave's). The first corpus-gate pass failed 18 surfaces
beyond the headline cells (the poster's plan pointer, the Hostinger
skill, the z-sandbox runner's expect lines, README's badge/E2E rows,
DEPLOYMENT §9, the web `.env.example` header) — each re-pinned; 99/99
then 99/99 (the fourteen manifest readers — the precise, re-runnable set). One `ruff --fix` substituted a non-existent exception
class for a blind-except noqa (caught by mypy). The `allocate` re-indent
was reverted after its test passed with AND without it (the lesson is
in the dev-sandbox skill §3b.6). Docker: no daemon in this sandbox —
the F3/F4/F5 edits and the z-sandbox family are verified statically
(`bash -n`, YAML load, the artefact pins); the owner runs them on the
mirror.

**The full-run story — the lesson of this wave:** the first full pytest
on the remediated tree measured **5688 passed / 10 failed**: nine
sibling pins that encoded the PRE-wave contracts (P237 e5 ×1 — the
settings text pin; P147 ×3 and P140's deactivate row — "the re-auth
failure increments `failed_login_attempts`", exactly what D1 moved to the
lane; P140's trio — the exact `status()` shape, now carrying
`recovery_codes_remaining`; P207 ×1 — the guide-head byte window; P160
×2 — an I001 this wave's post-ruff annotation pass introduced) and this
wave's OWN F2 row. And 5688 + 10 = **5698**, not the 5699 the manifest
had been pinned to — a miscount (71 P334 rows, not 72; the same-site file
has 10 rows, not 11). Every surface was corrected to the MEASURED value,
never the other way round; a second full run then caught the two cells a
blanket replace misses (the poster's comma-formatted note and the
Hostinger drill-row summand — the very fossil class that pin exists for).
The F2 row passed alone and failed in the suite: a per-test trace of the
logging state (a throwaway `pytest_runtest_teardown` plugin, never in the
repo) named the exact test that orphans the loggers — OPS L-3 above, the
fourth reproduction of P161's class — and the fix went to the root (F9),
not to a fourth per-test workaround. The `wrap_response` rows' capture is
order-proof now (a handler on the logger itself + a positive control, so
"no ERROR record" can never pass vacuously).

## §3 Standing rows (unchanged unless re-classified above)

- **The v1.2.109 rung (validated contents, its own wave):** the
  `ALTER DEFAULT PRIVILEGES` audit fix (`GRANT SELECT ON TABLES` + the
  live-volume twin + the `pg_default_acl` probe); the two
  `'STANDALONE-UPGRADE'` literals → `'fresh-boot'`; the
  recovery-code regeneration member (a new ≤30-char audit word joined
  to BOTH the CHECK vocabulary and the `append_event` whitelist — the
  P331 precedent — plus the service/endpoint under re-auth + step-up).
- C-01 / C-02 / H-01 (owner-side, the intentional dev-demo posture);
  H-03 proper and report 5's H-05 (tax-owner ruling); H-06's broader
  GL reconciliation and r4 L-11 (accounting-owner design); r4 L-04
  (`service` profile boot gates — a posture decision for the
  backend-Docker family: the eight production checks E095–E101 could
  move to a shared module both profiles register); r4 L-05 (per-user
  step-up window — a schema change); r4 S-2 (the ledger checksum);
  r4 L-08 (the SQL twin); the pre-P330 coverage rebuild (tax-owner);
  M-03 branch protection; the Cloudflare beacon; pillow; the v1.2.89
  history replay; the hooks-tier coverage pin never lowered; L-5
  rejected.
- **The cross-site guard's named residual (BE L-2):** the narrow Origin
  arm — refuse when `Origin` is present AND `Sec-Fetch-Site` is absent
  AND the origin is neither the request host nor CORS-allowed (allow-all
  deployments never refuse). Recorded for a posture wave; the
  `_same_site` docstring states the residual.
- WEB I-2: the hand-rolled modal does not mark the page behind it
  `inert` (WCAG 2.4.11's sibling; a Radix Dialog migration is the
  honest closure).
