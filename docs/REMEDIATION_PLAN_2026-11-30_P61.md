# LedgerSG — Remediation Plan P61: The Ratchet's Last False Green — The No-Mypy Interpreter + The Scripts-Tree Mechanical Register

**Date:** 2026-11-30 (session 142)
**Prior:** `docs/REMEDIATION_PLAN_2026-11-30_P60.md` (executed through `b97a844f` + the user's `a3365cab` session-log commit)
**Audit scope:** the P60 artifacts themselves + the standing deferred register (the scripts/ non-mechanical findings, N818, INFO-48-1/48-2, the audit-log RLS surface) + the standing mobile-nav re-check.
**Baseline reproduced before any change (on the FULLY-RECYCLED fresh-host path — the THIRD complete loss since P49: the clone, venv, node_modules, Redis AND the repo were gone; the PG data dir + binaries + the deb cache survived, the data repaired via the §3 runtime-subdir recreate):** backend **1199P/0F/5S** · `make lint-mechanical` 0 · `make lint-scripts` 0 · `make lint-mypy` **859/859** · ruff production **1** (the registered N818) · ruff tests E501 **0** · vitest **786/786** (94 files) · tsc 0 · eslint 0 · mobile-nav **17/17** + translate PASS · rls_smoke **13/13**.

---

## 1. The findings (validated against the codebase this session)

### P61-C1 (Critical — the headline): the mypy ratchet's no-mypy false green — the P58-C2 seam's last sibling

**Proven by execution this session:** running the ratchet with an interpreter that CANNOT import mypy prints **"RATCHET OK — 0/859 errors"** and exits 0:

```
$ /usr/bin/python3 scripts/mypy_ratchet.py     # /usr/bin/python3: No module named mypy
RATCHET OK — 0/859 errors (the shrink headroom: 859); the count may never grow
```

The mechanics: `subprocess.run([sys.executable, "-m", "mypy", ...])` with no mypy installed exits **rc=1** with "No module named mypy" on stderr and NOTHING on stdout. The P58-C2 fix taught the gate that `rc not in (0, 1)` is a crash — but rc=1 is exactly the no-module shape too. The gate counts ` error: ` lines on stdout (zero — there is no output at all), compares 0 <= 859, and declares victory over a run that never measured anything.

This is the exact P58-C2 defect class ("a gate that would pass forever while measuring nothing") surviving one seam deeper: P58 caught the rc=2 crash, but the rc=1 missing-module shape is the MORE LIKELY CI failure (a runner where the dev extras install was skipped, a venv activated late, a `python3` that is a different interpreter than the one that owns mypy). The false-green is not theoretical: this session reproduced it on the first try with the system python.

**The latent NameError (same lines):** the `except FileNotFoundError:` handler ends with `raise SystemExit(1) from exc` — but the clause never binds `exc` (`except FileNotFoundError:` with no `as`). If that path ever DID execute, the handler would itself die `NameError: name 'exc' is not defined` — the failure message ("RATCHET FAIL — mypy is not importable...") would never print. Note `FileNotFoundError` cannot actually fire for `python -m` misses (that's rc=1, not an exception) — the handler guards the truly-missing-binary shape only.

**The fix (T1):** after the subprocess returns, when `rc == 1` require positive evidence mypy actually ran — a stdout that contains at least one ` error: ` line OR the run's own version/config markers; the cheap, robust check: **a rc=1 run with ZERO ` error: ` lines on stdout is a hard FAIL** (a real rc=1 from this strict config ALWAYS carries findings — the baseline itself is 859 of them), with the stderr surfaced. Plus bind `as exc` on the handler. RED: the `/usr/bin/python3` probe (proven this session — OK-at-0 today). GREEN: the same probe fails loud; the healthy venv run stays 859/859.

### P61-M2 (Medium): the scripts/ non-mechanical register — the genuine remainder

`ruff check ../../scripts --statistics` → 144 findings. The audit's split:

- **101 are the P59/P60 wrap scripts' OWN old/new string pairs** (`p59_wrap_e501.py` 67 + `p60_wrap_e501_tests.py` 34) — the long lines ARE the payloads (the pre-wrap source strings). These are data, not defects; the fix is per-file `E501` ignores via `# ruff: noqa: E501` at the top of the two wrap scripts (the honest annotation: this file's business is long lines), NOT line-wrapping the pairs (which would corrupt the wrap scripts' own match strings).
- **~27 genuine E501** across the operational scripts (rls_smoke 8, p58_red_c3 6, reset_substrate 4, gc_probe_orgs 3, compact_demo_substrate 3, p58-probe-gate-truths 2, p57-probe-mypy-gate 1) — wrap them (line-wrapping only, each script's own probe re-run green).
- **SIM105 + S110** (`compact_demo_substrate.py:349/351`) — the try/except/pass pair becomes `contextlib.suppress(Exception)` with the debug-log line preserved (the P59 S110 convention: root cause at debug).
- **F541** (`p57-probe-mypy-gate.py:138`) — the placeholder-less f-string loses its prefix.
- **S603/S606/E702/S108** — the intentional dev-tooling shapes (subprocess without shell-true is CORRECT in these tools; the semicolons are the probe's shell one-liners; /tmp paths are the point) — stay registered, not defects.

**The gate (T3):** `make lint-scripts` currently selects only the mechanical closed classes (F401/I001/etc.). The E501 closure (the ~27 + the 2 noqa'd wrap scripts) can now be gated: add E501 to the lint-scripts selector once the count is 0. The `# ruff: noqa` file-level annotations keep the wrap scripts honest without un-gating the rest.

### P61-M3 (Medium): the N818 decision — close it with the noqa-per-class, not the rename

`LedgerSGException` (17 usages + the class definition) is the registered rename-churn deferral. The honest P61 decision: **do NOT rename** (18-file churn in a sprint whose diff should stay scripts+tooling, and the name is the project's own public exception vocabulary — every API guide example catches it). Instead: a targeted `# noqa: N818` on the ONE class-definition line with the decision comment, which closes the finding at ruff level and documents WHY. The register entry graduates from "deferred" to "decided: keep the name".

### P61-M4 (Low): the standing register — unchanged, not this sprint's

INFO-48-1 (the persisted-recognition-state schema addition), INFO-48-2 (the currency-allocation model), the audit-log RLS `WITH CHECK (TRUE)` DDL surface — all are schema/product decisions that need their own sprint with DB-migration weight. Registered, untouched.

## 2. What this plan deliberately does NOT do

- **No N818 rename** (decided: keep `LedgerSGException`; the noqa documents it).
- **No schema changes** (v1.2.2 carries forward).
- **No production source changes** — the P61 diff is: the ratchet script (a gate tool), the scripts-tree polish, the two wrap-script annotations, and docs. The backend `apps/common/config` trees are untouched (pytest re-proves).
- **No CI workflow logic changes** — the lint-scripts selector grows a class that is already 0; the e2e/test steps are byte-stable.

## 3. The TDD contract per task

- **T1:** RED = `/usr/bin/python3 scripts/mypy_ratchet.py` exits 0 printing OK-at-0 (proven this session on the base tree); GREEN = the same command exits 1 with the no-mypy message surfaced; the healthy run (`make lint-mypy` in the venv) stays 859/859; the ratchet's own probe (`p57-probe-mypy-gate.py` S1/S2/S3) re-green + a NEW S4 for the no-mypy shape.
- **T2:** RED = ruff scripts E501 27 genuine (+101 data); GREEN = 0 with the two wrap scripts noqa'd; every touched operational script's own probe re-run green (rls 13/13, reset RESET OK, the p58 probe, the p57 probe, the GC dry-run, the compactor's verification).
- **T3:** RED = `make lint-scripts` does not select E501; GREEN = it does, and passes 0.
- **T4/T5:** every count re-measured from the tree this session; the screenshots on the reset canonical substrate.

## 4. The gate (post-change, the full matrix)

pytest 1199P/0F/5S · lint-mech 0 · lint-scripts 0 (now incl. E501) · lint-mypy 859/859 (venv) + the no-mypy FAIL-loud proof · ruff production 0 (N818 closed by the documented noqa) · ruff tests E501 0 · ruff scripts: the registered intentional set only (S603/S606/E702/S108 — annotated in the report) · vitest 786/786 · tsc 0 · eslint 0 · the no-backend playwright run 15P/38S · e2e:full 53/53 · rls 13/13 · mobile-nav 17/17 + translate PASS · substrate-reset RESET OK · screenshots (the new set).

## 5. The deliverables

The plan (this file) · the P61 report · the session-142 log · the worklog entry · the docs truth batch (README/CLAUDE/AGENTS/PAD/SKILL/ci.yml/DEPLOYMENT/API guide) · the screenshots · the commits + the SSH-wrapper push to main.
