All phases complete. Here is the full execution report:

────────────────────────────────────────────────────────────────────────────────

z_sandbox Mirror Rebuild + Complete Test Suites — Execution Report

Summary Table

┌───────┬──────────────────────────────────┬───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┬───────────┐
│ Phase │ Step                             │ Gate                                                                                                                              │ Result    │
├───────┼──────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────┤
│ 0     │ Inspect current state            │ git clean, containers up, DNS resolves                                                                                            │ ✅ PASS   │
├───────┼──────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────┤
│ 1     │ Purge containers/network/volumes │ down -v complete                                                                                                                  │ ✅ PASS   │
├───────┼──────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────┤
│ 2     │ Rebuild + start with tunnel trio │ 4 containers healthy, images rebuilt from current checkout                                                                        │ ✅ PASS   │
├───────┼──────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────┤
│ 3     │ Census + health verification     │ 48/158 both DBs, API {"status":"healthy"}                                                                                         │ ✅ PASS   │
├───────┼──────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────┤
│ 4     │ §8a environment-repair runbook   │ R1 forwarder listening, R4 .venv shim (ruff 0.15.2), R2 manual move (psql gone from PATH, hardcoded path returns 1)               │ ✅ PASS   │
├───────┼──────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────┤
│ 5     │ Backend pytest (unprivileged)    │ 5140 passed / 0 failed / 0 skipped (2nd consecutive run, P51 discipline; class O self-healed)                                     │ ✅ PASS   │
├───────┼──────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────┤
│ 6     │ Web vitest                       │ 1394 passed / 0 failed (169 files)                                                                                                │ ✅ PASS   │
├───────┼──────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────┤
│ 7     │ E2E Playwright                   │ ⏭️ SKIPPED — doc §10: split-host tunnel posture invalidates browser e2e (session-hint cookie scoped to .jesspete.shop, unreadable │ ⏭️        │
│       │                                  │ from localhost)                                                                                                                   │ SKIPPED   │
├───────┼──────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────┤
│ 8     │ Tunnel login via agent-browser   │ Login → dashboard renders → Ctrl+R reload stays authenticated                                                                     │ ✅ PASS   │
├───────┼──────────────────────────────────┼───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┼───────────┤
│ 9     │ Demo password verification       │ demo1234pass → check_password() = True on live row                                                                                │ ✅ PASS   │
└───────┴──────────────────────────────────┴───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┴───────────┘

Key Details

Backend: First run on the fresh volume produced 2 class-O failures (test_rung_v1_2_101_p295::d1c/d1d — predicted by the doc as expected on a volume's first-ever run). Second consecutive
run per P51 discipline: 5140/0/0, matching the manifest exactly.

Web: 1394/0/0 across 169 files in 277s — matches manifest exactly.

Tunnel: agent-browser navigated to https://ledgersg.jesspete.shop/login, logged in as demo@ledgersg.sg / demo1234pass, dashboard rendered with full navigation (Dashboard, Invoices, Quotes,
Contacts, Ledger, Banking, Reports, Settings), Ctrl+R reload stayed authenticated (auto-logout fix contract holds).

Demo user: Had to be registered via the API (fresh volume, no pre-seeded substrate). Email verified via /api/v1/auth/verify-email/confirm/. Password verified via Django check_password on
the live row.

E2E Disposition

Per the procedure doc's §10 addendum, e2e is not run against this deployment because the tunnel trio (NEXT_PUBLIC_API_URL=https://ledgersg-api.jesspete.shop, session_hint
Domain=.jesspete.shop) makes the browser e2e lane invalid — the session-hint cookie is scoped to .jesspete.shop and unreadable from localhost:3000/8000, so every reload bounces to /login
by design. The CI e2e-live lane remains the authoritative gate for e2e. If you need e2e executed against this mirror, the stack would need to be torn down and rebuilt in plain loopback
posture (without the tunnel trio), then re-rebuilt with the tunnel trio for Phase 8.

Current State

The z_sandbox stack is running and healthy with all fixes applied:
- 4 containers: z_sandbox_db, z_sandbox_redis, z_sandbox_api, z_sandbox_web (all healthy)
- Census: 48/158 on both ledgersg_dev and test_ledgersg_dev
- Backend: 5140/0/0 ✅
- Web: 1394/0/0 ✅
- Tunnel login: verified working ✅
- Demo password: demo1234pass ✅

The stack is left running (per the procedure doc's USAGE note: "The stack is left RUNNING (plain configuration) when the script ends").
