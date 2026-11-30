# LedgerSG — Remediation Report P61: The Ratchet's Last False Green — The No-Mypy Interpreter + The Scripts Register to Zero

**Date executed:** 2026-11-30 (session 142) · **Report:** this file, written the same session
**Plan:** `docs/REMEDIATION_PLAN_2026-11-30_P61.md` (committed `611419dd`) · **Commits:** `611419dd` (the plan) → `d0226b88` (the ratchet fix + the scripts batch + the gate) → `0ac27730` (the N818 decision + the docs batch) → the final pushes (the screenshots + the logs)
**Base:** `a3365cab` (the user's session-log commit over the P60 pushes) · **Sandbox path:** the FULLY-RECYCLED fresh-host path (the THIRD complete loss since P49 — the repo, venv, node_modules, Redis gone; the PG data dir + the PG 17 binaries + the deb cache survived)

---

## 1. The executed fixes (all TDD, RED-first)

### P61-C1 (Critical — the headline): the mypy ratchet's no-mypy false green — proven by execution

Running the ratchet under an interpreter that cannot import mypy printed **"RATCHET OK — 0/859 errors"** and exited 0 (this session, first try, the system `/usr/bin/python3`):

```
$ /usr/bin/python3 scripts/mypy_ratchet.py     # /usr/bin/python3: No module named mypy
RATCHET OK — 0/859 errors (the shrink headroom: 859); the count may never grow
```

The mechanics: `subprocess.run([sys.executable, "-m", "mypy", ...])` with no mypy installed exits **rc=1** with "No module named mypy" on stderr and NOTHING on stdout. The P58-C2 fix taught the gate that `rc not in (0, 1)` is a crash — but rc=1 is exactly the missing-module shape. The gate counts ` error: ` lines on stdout (zero — there is no output), compares 0 <= 859, and declares victory over a run that never measured anything. This is the P58-C2 defect class ("a gate that would pass forever while measuring nothing") surviving one seam deeper — and the MORE LIKELY CI failure (a runner where the dev-extras install was skipped, a venv activated late, a `python3` that is a different interpreter than the one that owns mypy).

**The fix:** an rc=1 run with ZERO ` error: ` lines is a hard FAIL with the stderr surfaced — a real rc=1 from this strict config ALWAYS carries at least one finding (the pin itself is 859 of them), so a findings-free rc=1 is unambiguously the missing-module shape. Plus the latent NameError closed (the handler's `raise SystemExit(1) from exc` referenced an unbound `exc` — now `except FileNotFoundError as exc`; note that handler guards the truly-missing-binary shape, which the rc=1 guard cannot see).

**The proofs:** RED — the `/usr/bin/python3` probe exits 0 printing OK-at-0 on the base tree (proven this session). GREEN — the same command exits 1 with "RATCHET FAIL — mypy reported rc=1 with ZERO findings: this is the no-mypy shape..." and the stderr; the healthy venv run stays **859/859**. The ratchet's own probe (`scripts/p57-probe-mypy-gate.py`) gains **S4** (stage a no-mypy interpreter, run the ratchet under it, REQUIRE the loud failure) — the probe is now **4/4**.

### P61-M2 (Medium): the scripts-tree E501 register CLOSED — the ~27 genuine lines

The audit's split of the 144 scripts/ findings: 101 are the P59/P60 wrap scripts' own old/new data pairs (the long lines ARE the payloads); ~27 are genuine. Executed:

- The 27 hand-wrapped via `scripts/p61_wrap_e501_scripts.py` — exact-string pairs applied bottom-up. **The first attempt** (comma-boundary auto-wrapping) broke an f-string in `p58-probe-gate-truths.py` and was fully REVERTED — the lesson encoded in the script's docstring: wrap by exact string match, never by boundary heuristic.
- The three wrap scripts (`p59_wrap_e501.py`, `p60_wrap_e501_tests.py`, `p61_wrap_e501_scripts.py`) carry file-level `# ruff: noqa: E501` with the honest annotation: this file's business is long lines.
- The compactor's best-effort `client.close()` try/except/pass → `contextlib.suppress(Exception)` (S110+SIM105 closed; the unreachable-universe logging one level up unchanged).
- The p57 probe's placeholder-less f-string de-f'd — and an f-prefix RESTORED where the first edit wrongly dropped one (an interpolation bug in the `fail()` message; caught by re-reading the diff, not by the linter).

**Every touched script's own probe re-run green:** rls_smoke **13/13** · the p57 probe **4/4** (with S4) · the p58 probe **5/5** · `reset_substrate` **RESET OK** (canonical 12/0/aged 1417.00).

### P61-CFG: `make lint-scripts` gates the new classes

The selector grows from the mechanical closed set to include **E501, S110, SIM105, F541** — the scripts/ closed set is 0 AND GATED (verified `All checks passed!`). The remaining 12 findings (S603×8, E702×2, S108, S606) stay registered as intentional dev-tooling shapes: subprocess-without-shell-equals-true is CORRECT in these tools, the semicolons are the probes' shell one-liners, and the /tmp paths are the point.

### P61-M3: the N818 DECISION — keep `LedgerSGException`

The registered rename-churn deferral becomes a decision: the name is the project's public exception vocabulary (18 usages; every API-guide example that catches a domain error catches it). The rename is 18-file churn with zero behavioral value. Closed with the documented `# noqa: N818` on the class definition — **ruff production is now 0** (verified: `All checks passed!` on apps+common+config; the common suite 31/31; the full pytest **1199P/0F/5S** re-proven; mypy 859/859 unchanged).

## 2. The P61 gate (measured on the remediated tree)

pytest **1199P/0F/5S** · `make lint-mechanical` 0 · `make lint-scripts` 0 (now incl. E501/S110/SIM105/F541) · `make lint-mypy` **859/859** (venv) + the no-mypy FAIL-loud proof · ruff production **0** · ruff tests E501 **0** · vitest **786/786** (94 files) · tsc 0 · eslint 0 · **the no-backend CI-shape run: 15 passed / 38 skipped with the backend STOPPED** · e2e:full **53/53** · rls_smoke **13/13** · mobile-nav **17/17** + the translate probe PASS · `make substrate-reset` RESET OK (the canonical 12/0/aged 1417.00) · 8 screenshots (440-447) · the .env.example zero-drift re-verify (backend 18 keys = the 17 `config()` reads + `CORS_ALLOWED_ORIGINS` [read by base.py/production.py] + the documented `DJANGO_SETTINGS_MODULE`; web `NEXT_PUBLIC_API_URL` + `NEXT_OUTPUT_MODE`, both read by next.config.ts).

## 3. The screenshots

8 captures on the reset canonical substrate (`docs/screenshots/440-447_*_session142.png`): the credit-note canonical substrate, the invoices canonical set, the GST F5 computed, the aged-AR netted, the trial balance, the dashboard canonical mirror, the banking truthful-empty, and the open mobile nav (375px) — each with its truth markers verified in-pixel before capture.

## 4. The environment note (the THIRD full recycle)

The §3 repair path grew a lesson: the checkpoint process dies on the NESTED `pg_logical/snapshots` subdirectory — the runtime-subdir recreate list must include the nested set (`pg_logical/snapshots`, `pg_logical/mappings`). Redis 7.0.15's rootless rebuild needed THREE debs: `redis-server` (whose `redis-server` binary is a symlink into `redis-tools` — a broken symlink without it), `redis-tools`, and `liblzf1`. Both lessons are recorded in DEPLOYMENT's repair notes and the worklog.

## 5. What P61 deliberately did not do (the carry-forward)

- The S603/S606/E702/S108 dev-tooling shapes — intentional, annotated, registered.
- **INFO-48-1** (the persisted-recognition-state schema addition) + **INFO-48-2** (the currency-allocation model) — the standing schema/product decisions (their own migration-weight sprint).
- **The audit-log RLS `WITH CHECK (TRUE)` surface** — a DDL change, registered.
- The standing P21–P60 carry-forward register otherwise unchanged.

## 6. Confidence labels

- The no-mypy false green: **proven by execution** (the RED probe on the base tree; the loud failure post-fix; the healthy run unchanged).
- The scripts register: **proven by the ruff count** (0 on the gated classes) + every touched script's own probe re-run green.
- The N818 closure: **proven by the ruff count** (production 0) + the suite re-run.
- The CI-shape no-backend proof: **proven by execution** (the backend-stopped run, 15P/38S).
- The mobile-nav verdict: **proven live** (17/17 + translate PASS on the rebuilt stack).
