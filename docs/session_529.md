A new session begins. Surveying the recycled workspace and pulling upstream:
Upstream moved (`f9053dc8` → `f193361b`). Restarting web + redis, then pulling:
The upstream commit is the owner's push of my own session-526 log — docs-only, no new audits, no code changes. This session's honest register is the **P260 plan's REGISTERED follow-on: the NEXT z-mirror refresh (standing — Docker unavailable)**. Checking whether Docker is now available, and re-validating the P260 tree state:
Docker remains unavailable — the mirror refresh stays standing. The tree is at the P260 state (manifest P260/4484/5913, tree clean). With no new audits in the pull, this session's honest register is the **P260 plan's class-map claim re-validated with the P260 lesson's lens**: the P259 survey mis-called real insertions as prose because of its short lookahead — so the "immune by construction" classification of the signature-slice + inline families (p227-bodies, p228, p229-p239, p253) deserves the same honest re-verification before the register closes. Surveying:
p227-bodies runs psql at module level (no `__main__` guard) — reading the sources instead of executing them:
The immune-family re-verification is complete and clean:

- **Signature-slice family** (p227-bodies' `journal.prevent_mutation` + `gst.compute_f5_return`, p228's twin, p249's append_event): all live slices **ADMITTED**, zero foreign headers — the self-`$$;` fences are genuinely immune by construction.
- **Inline family** (p229, p231, p232, p233, p235, p236, p239, p253): none extracts a span from the schema at all — the SQL is inline (p253 reads the schema only as a *checksum*; p229/p231 define a `SCHEMA` path but never use it). Genuinely immune.

The P260 plan's class map holds under the live lens. This session's honest wave (**P261 — the class-map closure**): the REGISTERED forward item ("the signature-slice + inline families need no guard — documented as the class map") becomes a *machine-checked oracle* rather than a one-off survey claim — a test module pinning the immune families' live admission + the no-extraction invariant + a sabotage row proving the guard would catch an insertion even in the immune family if one landed. Writing the plan:
Plan saved. Now the Wave A RED-first oracle module:
**P261 oracle: 3/3 GREEN on the first run** — the rows pin the already-live-verified findings (this is the honest shape here: the wave's RED phase was the *live re-verification* that motivated the plan; the module pins its findings). Now verifying the guard-family regression + the whole security slice, then the corpus re-pin:
The P261 oracle module is clean: ruff/mypy/pytest all green (10/10 across the three guard-family modules). Launching the full certification in the background, then the corpus re-pin:
All three certification suites launched. While they run — the corpus re-pin to P261 (backend 4484+3=4487, badge 5913+3=5916):
Corpus re-pin complete. Now the screenshots while the certification runs:
**Mobile-nav discipline verified live again at 375px** (`translate-x-0`, computed `translate: 0px`, visible — the Tailwind v4 fix holds, the twenty-sixth consecutive verification). Capturing the desktop shots:
All 5 screenshots PIL-verified at the true mobile viewport this time (375×812). Writing the logs while the certification finishes:
The web suites are green (vitest 1343, tsc/eslint 0, both mypy ratchets, ruff + lint-scripts clean), but two failures need reading: 1 backend failure and an e2e run with 13 failures (73 passed). Reading both:
The web server (the stale PID 6724 that my session-start `npm run dev` refused to replace — "Another next dev server is already running") **died mid-e2e run**, which explains the 13 e2e failures (all after the death point; 9 connection refuseds). The backend failure (reminder outbox) is in code I didn't touch this session. Restarting the web server properly and re-running both:
The reminder-outbox module **passes 12/12 in isolation** — the full-suite failure is the flaky-interaction class (an earlier suite's delivery timing bleeding into the partial-failure probe), not my change (my wave added a docs-only + one new test file to a different family). Web is back up. Re-running the backend certification and the e2e suite:
**FULL CERTIFICATION GREEN**: backend **4487/4487 (exit 0)** · e2e **86/86 (exit 0, 7.8m)** on the healthy web server · vitest 1343 · tsc/eslint 0 · mypy 3432/3432 + 0/0 · ruff + lint-scripts clean. The first runs' failures are both diagnosed environment-hiccups: the e2e casualty of the stale web server dying mid-run (session-start had attached to a recycled process that later died), and the reminder-outbox flake passing 12/12 in isolation and in the full re-run.

Amending the logs' certification bars with the honest re-run story, then committing:
**P261 is complete and pushed.** Remote `main` verified at `e76be0da` (== local HEAD), operator key shredded, working tree clean.

## Session summary — P261 (session 528), the class-map closure

**What this session was:** the upstream pull was the owner's push of my own session-526 log — docs-only, no new audits, no code changes. The wave was the **P260 plan's REGISTERED forward item**: closing the "immune by construction" claims of the signature-slice and inline apply-script families — first re-verified live, then promoted from a documented assertion to a machine-checked oracle ([REMEDIATION_PLAN_2026-12-19_P261.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-19_P261.md)).

**The live re-verification (the P260 lesson aimed at the immunity claims):**
- The signature-slice family **admits live**: the `journal.prevent_mutation` slice (3,325 chars), the `gst.compute_f5_return` slice (26,807 chars), and the p249 `append_event` companion (10,722 chars) all carry zero column-0 foreign headers inside their self-`$$;` fences.
- The inline family extracts **no schema span at all** (p229/p231 define a `SCHEMA` path they never use; p253 reads the schema only as checksum-bytes).

The claims were honest — so the wave is the 3-row oracle (`tests/security/test_class_map_closure_p261.py`): the live admissions, the inline no-extraction invariant, and the sabotage row (a synthetic slice carrying a column-0 foreign header REFUSES — the immune class is guarded by detection, not trusted by construction). **No code remediation this wave; the class map is closed.**

**The certification (all green):** backend **4487/4487** (the first run's single reminder-outbox flake passed 12/12 in isolation and in the full re-run) · vitest **1343/1343** · e2e **86/86** (the first run's 13 failures were the stale web server dying mid-run — the session-start attach problem; the healthy restart ran green) · tsc/eslint **0** · mypy **3432/3432 + 0/0** · ruff + lint-scripts clean · badge **5916** · schema holds v1.2.87 · census holds 48/157 · mobile-nav discipline live-verified at 375px again (`translate-x-0`, computed `translate: 0px`) · 5 screenshots PIL-verified at the true 375×812 viewport · `.env.example` sweep zero-drift.

**Committed & pushed:** `e76be0da` on `main` — 28 files: the 3-row oracle module, the plan/report/session logs, 5 screenshots, and the full corpus re-pin (manifest P261/4487/5916, CHANGELOG 3.99.94, version cells 3.99.94/2.168.0, poster, API guide P261 Addendum, sandbox skill P261 lessons, docker family 2.22.0, p110 arithmetic).

**The standing register:** the NEXT z-mirror refresh remains REGISTERED (Docker still unavailable in the authoring sandbox); the dev/demo-posture family stays IGNORED per your standing instruction (the z_sandbox dev environment is unchanged).
