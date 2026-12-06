The workspace already shows P100 commits. Let me check what's actually in the repo now, and whether the referenced docs exist.
P100 is already committed and pushed locally (up to `1e09585d`), and `session_222.md` doesn't exist yet — so this is the **P101 sprint** that will produce it. Let me set up the todo plan and then read all the referenced docs.
`git pull` brought in a new commit `6ebcd9ce` adding `docs/session_222.md`. Let me read the P100/P101-state docs now.
P100 (A18 number-at-approval) is complete and pushed. This session is the **P101 sprint**. Let me read the P100 plan/report and worklog tail to get the forward register.
P100 closed; the forward register reads **A14 (account security), M-03 (PDPA), M-06/07/08, F-13**. Let me read the P100 plan (for structure), the worklog tail, and the audit-report entries for the forward items.
Now let me pull the register items' full descriptions from the two independent audit reports (A14, M-03, M-06/07/08, F-13).
The register is clear. **A14 (account security)** is the top forward item. Let me now verify the core docs' status surfaces (P100 alignment), then bring the environment up.
Core docs are aligned at P100 (badge 2459 / backend 1547 / vitest 849 / e2e 63). Now let me bring up the environment (the sandbox recycle likely killed the daemons).
The whole stack survived the recycle: PG :5432, Redis :6379, backend :8000, rls server :8001, web :3000. Let me verify health, schema version, and the substrate.
Stack verified: 7 orgs, 79 docs, A18 CHECK live. Now let me reproduce the pytest baseline (1547 expected).
Baseline reproduced exactly: **1547 passed**. Now the audit phase — validating A14 (account security) in code today. Let me map the auth surface.
A14's absence confirmed at the views layer. Let me check the ratelimit settings + how the `ip` key is resolved, and the auth service + serializers.
No `RATELIMIT_IP_META_KEY`/proxy config anywhere — A14 confirmed at settings layer. Now the service + model + email infra.
There's an existing P89 email-token mechanism (`claim_email_invitation_view`) — infrastructure I can reuse. Let me study it and find the schema file.
The P89 email-token pattern (hash-stored, email-delivered, single-use, TTL) is the exact seam to mirror. Let me now check the audit-event vocabulary, app_user/email_invitation DDL, and the email delivery mechanism.
All backend patterns mapped. Now let me gauge the web auth surface (login page structure) and the e2e email-reading pattern, then check the e2e/vitest blast-radius surface for lockout.
Let me check the pytest blast-radius surface for lockout (consecutive failed-login tests) and the existing P89 test conventions.
The login page itself registers the debt: *"P10/H-2: 'Forgot password?' removed truthfully — no reset endpoint exists in the backend yet"*. This sprint closes it. Let me check the login tests for pins on that absence.
The full audit picture is complete. Let me verify django-ratelimit's IP keying mechanics in the installed package (for the A14 keying fix), then check the register e2e + the tests/conftest for user factories.
All patterns confirmed. Let me check the e2e runner + conftest fixtures briefly, then write the P101 plan.
The audit is complete. Now let me write the P101 remediation plan (mirroring the P100 plan structure).
Plan saved. Now TDD execution — RED first. Let me study the P100 RED-file conventions and the EmailInvitation model/RLS block to mirror.
Now let me check the conftest fixtures and P89 endpoint-test conventions before writing the RED file.
pytest-django auto-sets locmem — the outbox pattern works natively. Let me check the typed-error convention, then write the RED file.
Now writing the RED test file — the P101 contract batch.
Let me clean up a few sloppy lines in the RED file before running it.
Now let me run the RED file to capture the failing state.
RED achieved: 26 failed, 2 passed. Let me confirm the 2 pre-green are the designed pins (the safe default + the vocabulary refusal).
The pre-green pins are exactly as designed. Now GREEN — starting with the DDL. Let me check the event_log CHECK name and the app_user area for the edit anchors.
No RLS on app_user — the lockout column updates need no policy work. Now the DDL edits.
Now the event_log action CHECK extension and the append_event auth-shape gate:
Now the append_event auth-shape gate extension and its vocabulary ALTER path:
Now the P101 DDL block — the two token tables + the vocabulary ALTER path — before the VERSION CHANGELOG:
DDL done. Now the models — AppUser fields + the two token models.
Now the two token models (mirroring the EmailInvitation file structure):
Models done. Now the service layer. Let me first read the invitation email template to mirror.
Now the service layer — extending `auth_service.py`:
Now the change_password stamp fix and the new service functions:
Now appending the new P101 service functions at the end of auth_service.py:
Service done. Now the serializers, views, and URL wiring:
Now the views — appending the four new endpoints to auth.py:
Now wire the imports in the views file and the URLs:
Now the settings — finding the `config.ratelimits` module the dotted-path loader resolves:
Now the base + development settings entries:
Now the development settings raised budgets and the trusted-proxy resolver:
Now the trusted-proxy resolver module (`common/ratelimit.py`):
Backend code complete. Now reload the TEST database from the v1.2.10 file (the full-wipe convention):
Schema v1.2.10 loaded clean. Now the GREEN run:
24/26 green. Two small fixes: the decouple cast turning None into "None", and my outbox helper returning the first (stale) email instead of the latest:
**28/28 GREEN.** Now the full-suite regression — where the blast radius surfaces:
Only the 4 P91 schema-doc drift gates failed (the documented doc batch: DEPLOYMENT ladder + counts + sandbox skill) — zero code regressions. Let me read exactly what they check:
The 2 extras are Django legacy residue (`core.auth_group*`) — the derived truth is **33 objects / 109 policies**. Let me update DEPLOYMENT + the sandbox skill:
Now updating DEPLOYMENT §4 counts + §13 ladder row (and the "oney" typo):
The Docker health probe hardcodes `EXPECTED_DOMAIN_OBJECTS = 31` — a real four-piece update needed (31 → 33). Let me update it:
Now the sandbox runbook counts:
Now the §13 ladder row (v1.2.9 → v1.2.10) + the typo fix:
The typo is fixed. Now update the p98 docker-stack test pin (31 → 33):
**Full suite GREEN: 1575 passed** (1547 + 28). Now the mechanical gates:
Applying the mechanical fixes (import order, TYPE_CHECKING, S105 noquas, loop var, InsufficientPrivilege):
The ratchet passes (604/823, +9 measured — the additions follow the files' existing conventions). Re-verify the suite after the mechanical sweep, then move to the web surface:
Django wraps the psycopg error — fixing the pin to Django's ProgrammingError with a match:
Backend complete (1575 green). Now the web surface. Let me study the register form pattern + api-client:
Now building the web surface. First the endpoints + the login link restoration:
Now the login page link restoration:
Now the three new pages — forgot-password (request), reset-password (confirm), verify-email (auto-confirm):
Now the reset-password confirm page:
Now the verify-email page (auto-confirm on landing):
Now the vitest tests. Let me check the login a11y test conventions first:
Now run the new web tests + tsc/eslint:
Two fixes: my mock hoisting (use `vi.hoisted`) and the register-page pin-share. First the hoisting:
Now the register-page pin-share — updating the P10/H-2 pin to the restored truth:
All 35 auth tests green. Now the full web gates (vitest + tsc + eslint):
vitest **865/865**, tsc 0, eslint clean. Now the e2e spec — let me study the email-invitations spec's log-reading pattern:
Now writing the e2e spec (the P101 live proof):
Now the dev-DB reload to v1.2.10 + dev-server restart with the new code:
Substrate green on v1.2.10. Quick live probe of the new endpoints before the full e2e:
Live contract confirmed (calm 200 + delivery). Now launching the full e2e suite (daemonized per the P99 lesson), and doing the docs batch while it runs:
While e2e runs, the docs batch. First the corpus manifest + drift gate:
Now updating the manifest + all six status surfaces (1575 / 865 / 70 / 2510):
Now the status heads — AGENTS.md, CLAUDE.md, and the README milestone. Let me check the e2e progress meanwhile:
The e2e run died with its tool call (the known P99 lesson) — the repo has a daemonize pattern for exactly this. Let me find it:
e2e daemonized and running. While it runs, the AGENTS.md head entry:
Now the CLAUDE.md head and the README milestone section:
Now the API guide 3.35.0 + the P101 addendum:
Now the `.env.example` — let me check its current tail + the e2e progress:
Now the root .env.example index update + the P101 entry, then run the sweep:
The sweep reveals a truth: the rate budgets are SETTINGS-only values (like LOGIN_RATELIMIT — not env knobs); only `RATELIMIT_IP_META_KEY` is a real config() read. Let me correct both templates:
Env sweep green. Checking e2e progress, then the posters + sandbox skill:
I referenced a DEPLOYMENT §"Reverse-proxy rate limiting" — must write it now. Let me find the right anchor:
The run is at my new spec with one failure. Let me check the detail while it continues:
67/70 — two of my new spec's tests failed. Let me reproduce them individually to see the errors:
The heading assertion was wrong (CardDescription is a `<p>`, not a heading). Let me check failure 2:
The login page masks the locked message (its 401 branch normalizes to "Invalid email or password"). The lock notice is user-actionable and must surface. Let me check ApiError's shape then fix the page:
Now fix the spec's heading assertion (the description is a paragraph, not a heading):
`trailingSlash: true` is configured — `/forgot-password/` is the canonical href. Fixing the e2e assertion:
The stale dev server (up since Dec05) hasn't registered the new routes. Restarting the web dev server:
The page renders fine — the submit must be failing. Let me probe the submit flow directly:
The auth guard treats my new pages as protected (redirects to /login). They must join the public-route allowlist in the auth provider:
The guard fix works — calm copy renders. Full spec re-run:
7/7. Now the full web gates after the web-code changes (vitest + tsc + eslint):
Clean. Now the final full e2e:full proof run + the remaining gates in parallel:
Mobile-nav 17/17 + translate PASS (39th consecutive sprint). Now rls_smoke — restart the :8001 app-role server first:
rls_smoke 13/13. Now the pytest second run while e2e continues:
pytest ×2 green. Checking e2e progress, then writing the P101 report:
44/70 and green so far. Writing session_223.md + the worklog entry while it finishes:
Now the worklog entry:
**e2e:full 70/70** with verified teardown. Now the build + CSP gates, then the corpus/drift gates:
The build catches leftover two-arg callers of the renamed helper. Fixing:
The param removal was behavior-neutral, but let me re-prove the spec in its final bytes:
Now the corpus/drift/docker gates after the docs batch:
All gates green. Now the screenshots — let me find the prior capture script convention:
Now writing the session-223 capture script (the A14 money shots):
All 9 captured. Now pixel verification:
All 9 pixel-verified. Let me check the AGENTS.md bottom sprint-pattern section for the P101 entry:
The AGENTS convention is prepend-only — done. Now the closing full pytest + the changeset review:
The changeset is complete (52 files) and the closing gate is green. Building the commit batches — commit 1, the code batch:
Commit 1 landed (`aac80872`). Now commit 2 — the documentation batch:
Both commits landed. Now the SSH push — let me re-read the documented wrapper procedure:
No ssh binary — I need the paramiko shim from the skill's Appendix A. Let me read it:
Now writing the operator key and running the wrapper dry-run:
Dry-run authenticated (`6ebcd9ce..45e67a60`). Now the real push:
Pushed and verified. Now the key destruction + sync verification:
The P101 sprint is complete and pushed. Final state verification:
**P101 — the Account-Security Batch (A14) — is complete, pushed, and verified.** Local == remote at `45e67a60`, tree clean, `main` only, operator key shredded after the verified push.

**What landed** (TDD RED-first: 26 RED + 2 pre-green pins → 28 GREEN, schema **v1.2.10**):

1. **Password reset** — the always-calm request (identical 200 for registered/unregistered emails — no enumeration), single-use 30-minute email-delivered token (the P89 sha256 pattern), and a confirm that revokes every outstanding refresh token (H-05) and clears the lockout.
2. **Email verification** — the soft-flag contract (register mints, confirm stamps `email_verified_at`, `/me` carries it; login unchanged).
3. **Account lockout** — 5 consecutive failures → 15 minutes (typed `account_locked` error); success/expiry resets the window.
4. **Rate-limit keying fix** — `RATELIMIT_IP_META_KEY` knob + the rightmost-XFF trusted-proxy resolver; default stays REMOTE_ADDR (spoof-resistant).
5. **The web debt closed** — the login page's "Forgot password?" link restored + `/forgot-password`, `/reset-password`, `/verify-email` pages.

**Gate matrix (all green):** pytest **1575 ×2** · vitest **865/865** · e2e:full **70/70** under per-run credentials · mobile-nav **17/17** + translate (39th consecutive sprint, no TailwindCSS v4 bug) · ruff/mechanical/format 0 · mypy 604/823 · rls_smoke 13/13 · build+CSP 5/5 · badge **2510**. The e2e first run (67/70) surfaced three real integration defects — the stale-routes dev server, the auth-guard's public set, the masked lockout notice — each root-caused and fixed in-sprint; the re-run is the proof.

Key deliverables: [P101 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-06_P101.md) · [P101 report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-12-06_P101_REPORT.md) · [session_223](/home/z/my-project/ledgersg/docs/session_223.md) · [worklog](/home/z/my-project/ledgersg/worklog.md)

**Registered forward:** M-03 (PDPA — the next register item), M-06/M-07/M-08, F-13, MFA (long-term), the admin unlock console, the web re-send surface, and the live Docker build proof (still no daemon in this sandbox).
