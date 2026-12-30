# Session 675 — 2026-12-30 (P335)

The environment persisted from session 673 (PG 17.12, Redis, the venv,
both daemons) — nothing was rebuilt; the first act was to confirm that
(`ss -ltnp`, the health probe, the live mobile-nav audit 17/17) and to
re-measure the owner's mobile-navigation concern first-hand with a
13-viewport probe (320×568 … 1024×768): 129/129 checks, drawer below the
header, fits the viewport, scrolls when overflowing, every destination
hit-testable, the forward trap holding, Escape returning focus to the
toggle. **No Tailwind v4 bug** — the standing proof, again.

Three independent fresh-eyes reviews of the P334 diff (`0a7ba673..0f6a1843`
— backend, web, standing-register + the eight reports) ran in parallel,
and every pivotal claim was re-verified by the orchestrator at source or
by execution before it entered the plan's §0 ledger. Two headline claims
did NOT survive: "the populated-database guard is not self-enforcing"
(the schema file's own header carries `\set ON_ERROR_STOP on` at line 69 —
a scratch-database rehearsal with no command-line flag exited 3 and the
sentinel survived) and "the drawer's reverse focus wrap is a dead key"
(the org menu precedes Log out in DOM order; Chromium Shift+Tab landed on
the visible Log out button). Both verdicts are pinned — the rehearsal at
the README load shape, the reverse wrap as an e2e row — so a later change
that WOULD create either defect fails the suite. The eight 2026-12-28/29
reports were re-walked row by row against P330–P334: every wave-executed
row PRESENT, four register entries STALE and corrected (r4 S-2 is an
intentional design choice; r4 L-08 half stale, its two real drifts join
the v1.2.109 rung).

Waves A–D executed with TDD (plan: `docs/REMEDIATION_PLAN_2026-12-30_P335.md`):

**A — the P334 follow-through (backend).** Four defects in my own P334
work: the `g1d` HTTP row was vacuous (the fixture user carried no MFA
device, so the POST answered 200 either way — now an MFA-enabled actor
through the real token seam → 403); the re-auth counter ignored
`cache.add`'s False (a racer's tally reset to one — now add-then-incr);
a whitespace-padded `REQUIRE_FILING_MFA=" true "` crashed the boot at
import (`_config_bool` strips); the `stack_seed` trap `EXIT INT TERM`
without `exit` swallowed SIGTERM (measured: the seed ran on and exited 0;
`EXIT` alone terminates 143 — the pin extracts the script's own trap
line into a three-line harness and sends the signal). Plus: the strict
`REQUIRE_FILING_MFA` gate reaches `extend_f7_deadline` (its own comment
claimed the parity it did not carry); the expired-lock sliver (between a
lock's embedded expiry and the cache's removal of its key a CORRECT
password was refused with "Try again in 0 minutes"); one typed envelope
everywhere (the 18 hand-rolled two-key sites in `auth.py` + the GST
cash-evidence arm; `details` ALWAYS present; an AST pin over every view
module); the P159 lint fails loudly without its ledger and resolves import
aliases; four comments that stated the opposite of the shipped code.

**B — the named residual closed.** The cross-site guard reads `Origin` on
the four cookie-bearing sites: a request that is not `same-origin` must
carry the API's own host or a CORS-allowed origin, else the typed 403
`cross_site_request_refused` before any serializer, credential or cookie
work. Closes the `same-site` SIBLING subdomain shape (where SameSite
cookies ARE sent) and the no-Fetch-Metadata browser (Safari before 16.4).
The CORS verdict is django-cors-headers' own `conf` singleton — the guard
and the middleware cannot disagree. 22 rows; probed live on the dev
daemon (a sibling origin → 403; the listed dev origin → the view's own
401 with `details: {}`).

**C — web.** The F7 deadline dialog was taller than every phone-landscape
viewport (measured on the real stack: 448px at 568×320, the whole title
bar above the viewport) → `max-h-[85dvh] overflow-y-auto`; the drawer's
page behind is `inert` while it is open and its height carries a `vh`
fallback behind the `dvh` rule (the safe-area inset REGISTERED — a no-op
without `viewport-fit=cover`); the reports step-up lanes reset on an org
switch, the extend retry's success closes only its own dialog, a second
403 carries the backend's remedy copy; the Playwright matrix's P334
ignore had silently dropped WebKit/Firefox/Mobile Safari drawer coverage
(only Mobile Chrome is a true duplicate); the login form returns focus to
the password field after `mfa_state_changed`; the lane card's `<dt>/<dd>`
sit in a `<dl>`.

The mutation pass was the real teacher this time. Every new row was
checked by breaking its fix and expecting RED — 11/11 backend and 11/12
web killed. The web pass found a REAL defect the review had missed: each
retry's `onSuccess` cleared the captured payload and the note
unconditionally, so a prompt armed while an earlier retry was in flight
lost its own payload and its Verify became a silent no-op (RED measured:
"expected 4 calls, got 3" on both lanes — fixed, `cur === pending`). And
one mutation stayed GREEN by construction: the P334 "clear on success"
is unobservable (the prompt is closed at verify; every re-arm sets a
fresh payload) — recorded in the test's header, not pretended. The pass
also bit its author: the first script asserted its second anchor's count
after applying its first replacement and died before the `finally`
restore, leaving a half-mutated JSX file in the tree (caught by the next
test run, restored, the script made atomic).

Gates on the final tree: pytest 5750/0/0 (521 s, the documented zero-skip
recipe — `PG_BIN` + `PGPASSWORD`; a first run from a bare shell measured
5740/3/7, every failure and skip an invocation-environment artefact, none
a code defect), vitest 1506/1506 (189 files), tsc 0, eslint 0, ruff ×3 0,
mypy 0/0 + 3428/3428, the atomic lint clean (47 modules), e2e 92 through
the canonical runner (5.9 m, live), the mobile-nav live audit 17/17, the
corpus gates 99/99, the Docker stack gates 48/48, the env sweep zero
drift. Four screenshots under `docs/screenshots/p335_*` (the F7 dialog at
667×375 and 568×320 after the fix; the drawer over an inert page on Pixel
5; the drawer scrolled to its footer at 568×320). `.env.example` already
matched and ships unchanged in the commit. The Docker edits (the
orchestrator 2.53.0, the compose's Origin-arm note) are verified
statically — no Docker daemon in this sandbox; the z-mirror rebuild stays
with the owner (the `docker/` family's expected targets roll to
5750 / 1506 / 92). Django 6.1 untouched as instructed; the z_sandbox
dev/demo settings untouched.

Registered: the drawer's safe-area inset (an iOS run + a
`viewport-fit=cover` decision); `amend_return` / `request_f7` parity with
the strict filing-MFA gate (a P237 posture ruling); the re-auth lane's
sid-keyed design; the lane's cache dependency; the P159 lint's
assigned-write blindness; two `scope="filing"` prompts coexisting. The
v1.2.109 rung's contents carry over unchanged. The AgentMail credentials
were not used; the SSH key lived in a 0600 file under /tmp for the push
only and was shredded after.
