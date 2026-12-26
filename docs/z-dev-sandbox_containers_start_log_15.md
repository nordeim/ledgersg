z_sandbox Mirror Rebuild + Complete Test Suites — Execution Report (P305/P306 cycle)

Summary Table

┌───────┬───────────────────────────────────────────────────────┬─────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│ Phase │ Gate                                                  │ Result                                                                                                          │
├───────┼───────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 0     │ State survey: HEAD c479d69c, tree clean, DNS resolves │ ✅ PASS                                                                                                         │
├───────┼───────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 1     │ Purge down -v (env + sudo -E)                         │ ✅ PASS — 0 containers, 0 volumes                                                                               │
├───────┼───────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 2     │ Rebuild + up -d --wait with tunnel trio               │ ✅ PASS — 4× healthy; API image fresh (040a7987), web byte-identical cached (no apps/web change — correct)      │
├───────┼───────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 3     │ Census + API health                                   │ ✅ PASS — 48/158 both DBs, healthy JSON                                                                         │
├───────┼───────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 3b    │ P305/A landed in /app                                 │ ✅ PASS — marker ×2, widened capture (\d+(?:\.\d+)*\.?) at line 837, old 3-group capture gone                   │
├───────┼───────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 4     │ §8a runbook                                           │ ✅ PASS — R1 forwarder (5432+6379), R4 shim (ruff 0.15.2), R2 manual move (gone from PATH + hardcoded path → 1) │
├───────┼───────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 5     │ Backend pytest ×2 (P51)                               │ ✅ PASS — run 1: 2F/5182P (the predicted class-O pair); run 2: 5184 / 0 / 0 — exact manifest match              │
├───────┼───────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 6     │ Web vitest                                            │ ✅ PASS — 1394 / 0 (169 files), 200s                                                                            │
├───────┼───────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 7     │ E2E                                                   │ ⏭️ SKIPPED — split-host posture (doc §10; CI e2e-live authoritative)                                            │
├───────┼───────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 8     │ Tunnel login                                          │ ✅ PASS — register → verify email → UI login → dashboard → reload stays authenticated                           │
├───────┼───────────────────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 9     │ Demo password                                         │ ✅ PASS — check_password('demo1234pass') = True                                                                 │
└───────┴───────────────────────────────────────────────────────┴─────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘

Key Details

- Backend 5184/0/0 — the P306 count, including the 41 new tests (test_e111_writer_header_p306.py +217, test_era_pre_flight_p306.py +392, test_e111_file_header_p304.py +77 extension).
  Class-O self-healed on the second consecutive run, exactly per the doc.
- The rebuild was necessary and correct: base.py's P305/A capture-side fix (the 4-part-header truncation escape) is baked at COPY . /app and is now confirmed live in the image.
- The web image being cache-identical was correct, not stale — P305/P306 touched zero apps/web files.
- Tunnel trio reapplied — NEXT_PUBLIC_API_URL, Z_SANDBOX_CORS_ORIGINS, Z_SANDBOX_SESSION_HINT_DOMAIN — login through https://ledgersg.jesspete.shop works, reload holds the session
  (auto-logout-fix contract).
- Demo user re-registered on the fresh volume (token extracted from core.email_outbox, verified via the confirm endpoint).

Current State

Stack running and healthy at P306 (c479d69c): 4 containers, census 48/158 both DBs, backend 5184, web 1394, tunnel login working, demo password demo1234pass verified. Schema v1.2.101 holds
(NO-RUNG waves) — no rung stamping was required.
