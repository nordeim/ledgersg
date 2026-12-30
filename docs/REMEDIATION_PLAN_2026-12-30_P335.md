# REMEDIATION_PLAN_2026-12-30 P335 — the P334 diff under fresh eyes + the P334 §3 standing register re-validated + the eight reports re-walked (session 675 — plan validated; waves A–D executed with TDD)

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (act only on
outcome/results feedback — none arrived: `docs/session_674.md` is a
transcript capture of session 673, no new findings); Django 6.1 the
standing skip; z_sandbox dev/demo warnings ignored BY DESIGN (`https://ledgersg.jesspete.shop`
/ `https://ledgersg-api.jesspete.shop` are the intentional dev/demo mirror
— do not change the z_sandbox dev env settings); `skills/` excluded from
code checking, testing, compilation.

**Register sources, all re-validated at source or by execution this
session (2026-12-30) against the P334 tree (`0f6a1843` + the owner's
`961d1165` session-log commit):**
- three INDEPENDENT fresh-eyes reviews of the P334 diff
  (`0a7ba673..0f6a1843`) — the backend half, the web half, and the
  standing-register + eight-reports half. **Every pivotal claim was
  re-verified by the orchestrator before entering this ledger; one
  headline claim did not survive (BE M-1 below, REFUTED by execution).**
- the EIGHT reports `2026-12-29_1..5` + `2026-12-28_2..4` re-walked row
  by row against P330–P334: every row FIXED at source, DEFERRED by a
  rule (schema rung / tax-owner / accounting-owner / owner action / the
  dev-demo posture), or OPEN (the eight OPEN rows are dispositioned
  below); four register entries were STALE and are corrected here.
- the environment persisted from session 673 (PG 17.12, Redis, the venv,
  both daemons — no rebuild needed); the pulled tree's doc-pin baseline
  **109/109**; the owner's mobile-navigation concern re-measured
  first-hand with a 13-viewport probe (320×568 … 1024×768): **129/129**
  checks (drawer below the header, fits the viewport, scrolls when
  overflowing, 10/10 destinations hit-testable, forward Tab trap holds,
  Escape returns focus to the toggle, body scroll restored); the live
  audit **17/17**. **No Tailwind v4 bug** (the standing proof).

## §0 Validation ledger (what was claimed vs what the tree shows)

| Row | Claim | Validated at source / by execution | Disposition |
|---|---|---|---|
| BE M-1 (reviewer headline) | the populated-database guard's `RAISE EXCEPTION` is not self-enforcing — without the caller's `ON_ERROR_STOP` psql continues into `DROP SCHEMA … CASCADE` | **REFUTED.** `database_schema.sql:69` — `\set ON_ERROR_STOP on` — sits in the file's own header, ahead of the guard (`:96-116`). Executed: a scratch database loaded, a sentinel planted, then `psql -v ledgersg_force_reload=0 -f database_schema.sql` with NO flag on the command line → exit **3**, `REFUSED` echoed, the sentinel + all five schemas + 27 rung-history rows survive. The static read missed line 69 | No code change. The P334 rehearsal's helper hard-coded `-v ON_ERROR_STOP=1` and so never exercised the header — re-aimed to the README load shape (**Wave A1**, characterisation) |
| BE M-2 | `test_g1d_the_view_passes_actor_id_and_sid` is vacuous — the fixture user carries no MFA device, so the POST answers 200 whether or not the view threads the actor | `test_f7_deadline_step_up_p334.py:119-136`; the gate at `return_service.py:3952` runs only `if actor_id is not None` | **Wave A2** — an MFA-enabled actor through the real token seam (`generate_tokens`, the sid rides) → 403 `mfa_step_up_required`, `details.scope == "filing"`, the due date unchanged (RED when the view hunk is reverted) |
| BE L-1 | `extend_f7_deadline` claims parity with filing but carries only the step-up half of the filing gate | the strict `REQUIRE_FILING_MFA` block is at `file_return` (`:2361`) and the two payment seams (`:4919`, `:5251`) — absent at `extend_f7_deadline` (`:3871`), `amend_return` (`:3450`), `request_f7` (`:3710`) | **Wave A3** for `extend_f7_deadline` (its own comment claims the parity). `amend_return` / `request_f7` parity is a P237 POSTURE ruling → **REGISTERED** (§3) |
| BE L-2 | `_count_reauth_failure` under-counts on the cold-key path: `cache.add`'s False (a racer created the key) is ignored and `count = 1` regardless | `auth_service.py:906-910` | **Wave A4** |
| BE L-3 | the re-auth lane is keyed by `user.pk`, so a stolen session can hold the 15-minute re-auth lock against the real user (MFA management, change-password) | `auth_service.py:882-883, 976-981` (code Verified; the scenario Reasoned) | **REGISTERED** — a design change (a sid-keyed lane with the pk fallback); strictly better than the pre-P334 account lock, bounded to 15 minutes, the email reset stays the exit |
| BE L-4 | (a) an unavailable cache 500s every re-auth seam (fail-closed); (b) a flush resets the lane; (c) a request in the sliver between the lock's embedded expiry and its TTL is refused with "Try again in 0 minutes" | (c) Verified at `:976-981`; (a)/(b) inherent to every cache-based limit in the repo (the rate limiter's own dependency) | **Wave A5** for (c) — gate on `_reauth_lock_minutes(user) > 0`; (a)/(b) **REGISTERED** |
| BE L-5 | `_config_bool` still crashes at import on a PADDED non-blank value (`" true"` — the shape `os.environ` carries from compose `environment:`/k8s secrets) | Executed: decouple raises `ValueError: Invalid truth value:  true`; `.env` files strip, `os.environ` does not | **Wave A6** — strip before the cast; padded rows added to the P334 file |
| BE L-6 | "ONE TYPED ENVELOPE" holds for `wrap_response` and the DRF handler only — 18 hand-rolled two-key `{"error": {"code", "message"}}` sites remain, all in `apps/core/views/auth.py`, including the views answering this wave's own `reauth_locked` / `enrolment_expired` | grep: 18 sites, no other file | **Wave A7** — every arm routes through `_typed_envelope` (an AST pin: no two-key literal remains under any view); the API guide's (6) made true |
| BE L-7 | the P159 lint resolves raise NAMES, not import bindings (an aliased typed raise is invisible) and degrades SILENTLY to a vacuous green when the ledger file is missing; separately `_is_write_call` sees only bare-expression writes (`x = Model.objects.create(...)` is never checked) | `atomic_error_lint_p159.py:65-67, 108-119`; the assigned-write blindness is pre-P334 | **Wave A8** for the ledger absence (fail loudly) and the alias resolution; the assigned-write blindness **REGISTERED** (§3) |
| BE L-8 | the P334 `stack_seed` trap swallows SIGTERM: `trap '…' EXIT INT TERM` without `exit` replaces the default terminate action | Executed with plain bash: the P334 shape ran on after the child and exited **0**; `trap '…' EXIT` alone terminated with **143**. A regression P334 introduced (it traded a leaked temp log for an ignored signal) | **Wave A9** — `trap 'rm -f "$api_log"' EXIT`; the pin extracts the script's own trap line into a 3-line bash harness, sends SIGTERM and asserts termination (RED on the P334 shape) |
| BE I-1 | three comments now state the opposite of the shipped code: `mfa_service.deactivate` ("increments the P101 counter"), the passkey remove ("trips the P101 lockout"), `common/views.py:18-20` ("`details` ONLY when…"); `auth.py:864` documents a two-key MFA status; the P334 `test_wrap_response…` docstring calls `disable_existing_loggers: True` the current profile | read at source | **Wave A10** — comment edits + a docstring pin |
| BE R-3 (r3 M-01 follow-through) | the populated-upgrade drill's docstring says "at P325, v1.2.106" and its chain comment lists 4 of the 6 appliers in `THE_CHAIN` | `scripts/populated_upgrade_parity.py:17-18, 52-58` vs `:60-67` | **Wave A11** — re-pin + a pin that the comment names every chain member |
| BE R-8 | the P334 F3 (`stack_test` apt-get abort) and F5 (`apply_p331_rung` marker guard) edits carry no direct pin | no test names the new literals | **Wave A12** — two source pins (F4 is A9's behavioural row) |
| r4 S-2 | "the rung-ledger checksum is the CURRENT file's hash for every row (nothing reads it)" | **STALE register text:** the behaviour is pinned as INTENTIONAL by `test_schema_rung_history_p244.py:160-171` (`test_a3_the_apply_path_stamps_the_live_hash`) | **REGISTERED as a design choice**, not a defect: a per-rung hash (`git show <rung-commit>:…`) means re-pinning a deliberate pin |
| r4 L-08 | "`gst.compute_f5_return` has no production caller and no parity pin" | **HALF STALE:** no production caller (Verified) but a 12-file parity family exists. Two real UNCOVERED drifts: the due-date twin (`database_schema.sql:2520` `p_period_end + INTERVAL '1 month'` → 30 Nov gives 30 Dec) vs Python's "last day of the following month" (`return_service.py:894-896` → 31 Dec, the IRAS convention); the RC block (`:2917-2926`) has no `document_type IN (…)` filter while Python restricts to six posting types (`calculation_service.py:292-299`) | **REGISTERED as v1.2.109 rung members** (function-body edits): the due-date twin + the RC posting-type filter |
| r4 L-11 / L-04 / L-05 / H-06 / M-06 / M-07 / M-08 | no-payment-required attestation; the `service` profile's eight missing boot checks; the per-org step-up window; the accounting-owner rows | re-validated present | **REGISTERED** (owner rulings / schema rung) |
| BE L-2 (P334 §3) | the cross-site guard refuses only the exact `cross-site` token — a `same-site` sibling origin (where SameSite cookies ARE sent) and a Fetch-Metadata-less browser pass | `_same_site.py:70-71` never reads `Origin`; CORS facts: the client calls with `credentials: "include"`, so every legitimate browser caller's Origin is the API's own host or in the CORS allowlist; the dev profile's allow-all posture stays untouched | **Wave B** — the narrow Origin arm (the owner asked for best recommendations on open decisions): refuse when `Origin` is present, `Sec-Fetch-Site` is not `same-origin`, and the origin is neither the request host nor CORS-allowed |
| WEB M-2 | the F7 deadline dialog is taller than every phone-landscape viewport, with no max-height or scroll | **Measured on the real stack:** 408px (448px at 568×320) tall, `overflow-y: visible`, centred by translate → at 568×320 the top 64px (the whole title bar incl. the close button) is off-screen; at 667×375 / 740×360 / 844×390 both ends clip | **Wave C1** — `max-h-[85dvh] overflow-y-auto` (the sibling dialogs' own pattern) + a rendered-class pin + the after-measurement + a screenshot |
| WEB M-1 | my own P334 rows: the F7 "enrolment flavour" test is vacuous (asserts the prompt is gone and no toast — true before the fix too); E3 (`amendStepUpPending` cleared on success) has no test | `f7-deadline-step-up-p334.test.tsx:159-174` | **Wave C2** — assert the persistent panel (`mfa-enrolment-required`); the amend success-then-403 row; cancel / non-MFA rows |
| WEB L-1 | the drawer's focus trap: the reverse wrap is a dead key whenever the org menu is closed — the selector matches the menu's `tabIndex={-1}` buttons inside the `hidden` container, so `last` is invisible | `shell.tsx:127-145` | **REFUTED.** The org menu precedes the Log out button in DOM order (the nav groups, then the org menu, then the footer with Log out), so the trap's `last` is the visible Log out button whether the menu is open or closed. **Executed in Chromium** (Pixel 5, 700×400, one organisation — no menu at all): Shift+Tab from the first focusable (the close toggle) landed on the Log out button. The claimed premise (the menu's hidden buttons come last) is false at source. Pinned by the e2e row "the focus trap's reverse wrap reaches the visible Log out control" so a future DOM reorder that *would* create the defect fails the suite. |
| WEB I-2 (P334 §3) | the drawer is `role="dialog" aria-modal="true"` but `<main>` and the header never get `inert`; in the 640–767px band the header's "New Invoice" is tappable above the overlay and navigates without closing the drawer | `shell.tsx:270-271, 476, 524` | **Wave C3** — `inert` on `<main>` and the header's non-toggle content while open (done; the close toggle stays live); vitest class/attribute pin + e2e |
| WEB L-2 | the extend/amend step-up lanes survive an org switch (the render-time reset clears only the pagination offset) | `reports-client.tsx:183-187` vs the lanes at `:264+` | **Wave C4** — a second render-time reset block after the lane declarations |
| WEB L-3 | the extend retry's `onSuccess` closes WHICHEVER dialog is open | `reports-client.tsx:273-277` | **Wave C4** — close only the matching `returnId` |
| WEB L-4 | a second 403 after verify re-renders a bare prompt; the backend's remedy copy never reaches the screen | `reports-client.tsx:278-284`, `step-up-prompt.tsx` | **Wave C4** — an optional `note` prop carrying the refusal's message |
| WEB L-10 (found by the wave's own mutation pass over L3) | each retry's `onSuccess` cleared the captured payload AND the note unconditionally: a prompt armed while an earlier retry was in flight lost its own payload, and its Verify became a silent no-op (both the extend and the amend lane) | **RED measured:** `expected 4 calls, got 3` on both lanes (`reports-lanes-p335.test.tsx` L5 / L5b). The P334 E3 "clear on success" itself is UNOBSERVABLE by construction — the mutation that drops it stays green (the prompt is closed at verify; every re-arm sets a fresh payload) | **Wave C4** — the success clears only ITS OWN payload (`cur === pending`); the note is never cleared there |
| WEB L-5 | the full Playwright matrix silently lost WebKit/Firefox drawer coverage (every matrix project now ignores the mobile-nav specs; only Mobile Chrome was a true duplicate) | `playwright.config.ts:142` | **Wave C5** — ignore only the duplicate project |
| WEB L-6 | on `mfa_state_changed` the code input unmounts and focus falls to `<body>`; `webauthn_locked` has no dedicated vitest | `login/page.tsx:154` | **Wave C6** — focus the password field; one vitest row |
| WEB L-7 | the lane card renders `<dt>/<dd>` outside any `<dl>`; the warning is unasserted | `filing-declaration-card.tsx:130-150` | **Wave C7** |
| WEB L-8 | no safe-area inset and no `dvh` fallback in the drawer (Assumed — no iOS run) | `shell.tsx:286` | **Wave C8, split:** the `vh` fallback **done** (`h-[calc(100vh-4rem)]` first, the `dvh` rule behind `supports-[height:100dvh]:`; class pin). The safe-area inset is **REGISTERED, not applied** — `env(safe-area-inset-bottom)` is `0` unless the page opts into `viewport-fit=cover`, which is a layout decision for every page (the fixed header and the sidebars too), and it cannot be measured here (no iOS run). Applying a no-op class would record a fix that fixes nothing. |
| WEB L-9 | the geometry spec covers 667×375 and 740×360 only; the 568×320 SE landscape passes my probe but has no pin | `mobile-nav-geometry-p334.spec.ts` | **Wave C9** — add 568×320 |
| WEB I-3 | two `scope="filing"` prompts with identical testids can coexist (filing + extend) | `reports-client.tsx:1084, 1976` | **REGISTERED** (the P137 pattern; verifying one opens the window both need) |

Checked and clean by the three reviews: every one of the seven
`reauth=True` call sites; the stale-enrolment revoke's lock and commit
path; the step-up gate's placement after the row lock; the `wrap_response`
arm (all 12 subclasses carry non-5xx statuses; no bare typed raise in
production); the psql guard's value set against PG's `ParseVariableBool`
(undefined / `0` / `false` / empty / padded all refuse); the lane's
account-row isolation; the mock-backed F7 payload capture (no stale
closure, no double submission, one toast per refusal); the drawer's
header/drawer geometry at every probed viewport.

## §1 The validated register → waves (execution order)

- **A (backend — the P334 follow-through):** A1 the P334 guard rehearsal
  exercises the file's own `ON_ERROR_STOP` header; A2 the HTTP-level
  step-up row for `extend-f7-deadline`; A3 the strict `REQUIRE_FILING_MFA`
  gate on `extend_f7_deadline`; A4 the cold-key race in the re-auth
  counter; A5 the "0 minutes" sliver; A6 `_config_bool` strips; A7 every
  `auth.py` typed refusal through `_typed_envelope`; A8 the lint fails
  loudly without its ledger and resolves import aliases; A9 the `stack_seed`
  trap (`EXIT` only) + the harness pin; A10 the stale docstrings; A11 the
  drill docstring; A12 the F3/F5 pins.
- **B (security — the named residual closed):** the narrow Origin arm on
  the four cookie-bearing sites.
- **C (web):** C1 the F7 dialog's max-height/scroll; C2 my vacuous rows
  made real; C3 the `inert` backdrop (the trap claim, WEB L-1, refuted
  by execution and pinned); C4 the extend lane's org-switch reset,
  matching close, second-403 note and the later-arm payload spared (L5); C5 the matrix ignore; C6 the
  login focus + `webauthn_locked` row; C7 the lane card's `<dl>`; C8 the
  `dvh` fallback (the safe-area inset registered); C9 the 568×320
  geometry row.
- **D (docs/Docker/corpus):** API guide 3.121.0 (the Origin-arm 403,
  `details` on the auth MFA endpoints, `filing_mfa_required` at
  extend-f7); DEPLOYMENT.md (§12.9b's blank-row semantics, the Origin
  arm's host/CORS rule, the fresh-host walk re-validated); the poster
  cells; the dev-sandbox skill §3c; the Docker backend files (A9) and the
  z-sandbox family re-verified statically; the manifest P335/session_675;
  the worklog + `session_675.md`; `p335_*` screenshots; `.env.example`
  sweep.

## §2 Execution status and gates

Executed 2026-12-30 (session 675), waves A–D in order, TDD throughout
(RED measured on the P334 tree, GREEN after the fix). Schema v1.2.108
HOLDS — no rung, no schema-file edit.

| Wave | Status | The RED evidence |
|---|---|---|
| A1 the rehearsal at the README load shape | DONE | characterisation: exit 3 with the sentinel + 27 rung rows surviving, `caller_stop` both ways |
| A2 the F7 step-up HTTP row (`g1e`) | DONE | the P334 `g1d` answered 200 with the view hunk reverted (vacuous); `g1e` → 403 `mfa_step_up_required`, `details.scope == "filing"` |
| A3 the strict gate on `extend_f7_deadline` (`g1f`) | DONE | mutation (gate removed) → RED |
| A4 the cold-key race | DONE | first written against the real cache it passed at RED — rewritten with a `_RacyCache` stub; mutation → RED |
| A5 the expired-lock sliver | DONE | mutation (the key's presence instead of the embedded expiry) → RED |
| A6 the padded boolean | DONE | mutation (no strip) → RED, 10 rows |
| A7 one typed envelope everywhere | DONE | mutation (a two-key literal returns) → RED (the AST pin); the HTTP row carries `details == {}` |
| A8 the lint's fatal ledger + alias resolution | DONE | mutation (aliases dropped) → RED |
| A9 the SIGTERM trap | DONE | measured on plain bash: the P334 shape exit 0 after the child, `EXIT` alone 143; the harness row RED on the P334 shape |
| A10–A12 the comment/docstring/ops pins | DONE | mutation (a corrected comment reverts; a chain member drops) → RED |
| B the Origin arm | DONE | 22 rows; mutations (the arm stops reading the header → 13 RED; allow-all no longer short-circuits → RED); probed live on the dev daemon |
| C1 the F7 dialog | DONE | measured on the real stack before (448px at 568×320, the title bar off-screen) / after (320px box, top 24 / bottom 296, scrollable); the class pin mutation → RED |
| C2 my vacuous P334 rows | DONE | the enrolment row now asserts the persistent panel (mutation-checked); the amend cycle's observable half pinned — the P334 E3 "clear on success" is UNOBSERVABLE by construction (the mutation that drops it stays green; recorded in the test header) |
| C3 the `inert` backdrop | DONE | mutation → RED; the trap claim (WEB L-1) REFUTED and pinned in e2e |
| C4 the step-up lanes (L2/L3/L4) | DONE | each mutation → RED |
| **L10 the later arm's payload (found by the mutation pass)** | DONE | RED "expected 4 calls, got 3" on both lanes, then GREEN; the pre-fix shape mutation → RED |
| C5 the matrix ignore | DONE | `PLAYWRIGHT_PROJECTS=all … --list`: the drawer specs under firefox / webkit / Mobile Safari / mobile-nav, not Mobile Chrome |
| C6 the login focus + `webauthn_locked` | DONE | both mutations → RED |
| C7 the lane card's `<dl>` | DONE | mutation → RED ("a `<dt>/<dd>` pair is only valid inside a `<dl>`") |
| C8 the `dvh` fallback | DONE | mutation → RED; the safe-area half REGISTERED (§3) |
| C9 the 568×320 geometry row | DONE | in the canonical run (mobile-nav 17) |
| D docs / Docker / corpus | DONE | see the gates below |

**The mutation pass:** every new row checked by breaking its fix and
expecting RED — 11/11 backend, 11/12 web (the one expected-green is the
unobservable E3 clear). It found one real defect the review missed
(WEB L-10) and one vacuous pin of my own (A4's first draft).

**Gates on the final tree:** pytest **5750/0/0** (521 s, the documented
zero-skip recipe — `PG_BIN` + `PGPASSWORD`; a bare-shell first run's
5740/3/7 was invocation environment, not code), vitest **1506/1506 (189
files)**, tsc **0**, eslint **0**, ruff ×3 **0**, mypy **0/0 + 3428/3428**,
the atomic-error lint clean (47 modules), e2e **92** through the
canonical runner (5.9 m, live), the mobile-nav live audit **17/17**, the
corpus-pin gates **99/99**, the Docker stack gates **48/48**, the env
sweep zero drift. Four screenshots under `docs/screenshots/p335_*`.

## §3 Standing rows (unchanged unless re-classified above)

- **The v1.2.109 rung (validated contents, its own wave):** the
  `ALTER DEFAULT PRIVILEGES` audit fix; the two `'STANDALONE-UPGRADE'`
  literals; the recovery-code regeneration member; **+ the two
  `gst.compute_f5_return` twin drifts (the due-date rule, the RC
  posting-type filter).**
- **P237 posture ruling:** `amend_return` and `request_f7` carry neither
  half of the filing gate's strict block — should the strict
  `REQUIRE_FILING_MFA` gate apply to amendments and F7 requests?
- **The re-auth lane's design residual (BE L-3):** a sid-keyed lane.
- **The P159 lint's assigned-write blindness** (`x = Model.objects.create(…)`).
- **Cache dependency of the re-auth lane (BE L-4 a/b).**
- **The drawer's safe-area inset (WEB L-8, the registered half):**
  `env(safe-area-inset-bottom)` is `0` unless the pages opt into
  `viewport-fit=cover` — a layout decision for every fixed/sticky
  surface (the header and both sidebars), and measurable only on a
  real iOS device. Not applied: a no-op class would record a fix that
  fixes nothing.
- r4 S-2 as a design choice; C-01 / C-02 / H-01 (owner-side);
  H-03 proper and report 5's H-05 (tax-owner); H-06, L-11, M-06/M-07/M-08
  (accounting-owner); L-04 (service-profile posture); L-05 (per-org
  step-up — schema); the pre-P330 coverage rebuild; M-03 branch
  protection; the Cloudflare beacon; pillow; the v1.2.89 history replay;
  WEB I-3 (coexisting filing prompts).
