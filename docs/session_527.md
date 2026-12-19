A new session begins. Surveying the recycled workspace and pulling upstream:
Upstream moved (`ece7fdeb` → `ae8e9ccf`). Restarting web + redis, then pulling:
The upstream commit is the owner's push of my own session-524 log — docs-only, no new audits, no code changes. This session's honest register is the **P259 plan's REGISTERED follow-ons**: (1) the apply-family's `_extraction_guard` adoption (the C1 defense family-wide); (2) the NEXT mirror refresh (standing — Docker unavailable). Checking both:
The survey is complete. Here's where things stand:

**This session's register** — the upstream pull was again docs-only (the owner's push of my session-524 log), so the wave is the **P259 plan's REGISTERED follow-on: family-wide `_extraction_guard` adoption**. My survey of all 18 apply scripts found:
- **7 marker-pair extractors** (p240, p241, p242, p244, p245, p249, p251) are insertion-class surfaces — all verified *clean* at this tree, but **un-guarded** (future rungs inserted inside their spans would ship silently)
- p228/p227-bodies use self-closing `$$;` function-body slices (immune by construction); p253 uses inline SQL (immune); p243 is guarded (P259)
- Docker remains unavailable → the NEXT mirror refresh stays standing

Now reading each of the 7 scripts' apply boundaries to design the adoption:
Plan saved. Now the Wave A RED module:
**p245's span is now clean and complete**: linkage ALTER → append-only fn → uniques → COMMENT → the CHECK → the seed → the notice — all inside, with the P258 composite unit standalone after. Now p241's re-fence (the own-separator pattern), then the guard wiring:
**A third real insertion-class contamination found**: p249's `append_event` block carries **16,172 chars of foreign DDL** (29 statements — the §20 breach-log/organisation riders) because its fence is "the next `\nCREATE`" instead of the function's own `$$;`. Fixing the fence + re-running the tests:
All 8 family spans now admit under the line-anchored discriminator. Updating the guard with the anchored regex (keeping the P259 synthetic-row contract intact — the synthetic spans in both test modules use column-0 headers):
**Wave A GREEN: 7/7** (both modules — the P259 rows and the P260 family rows). Now the live re-runs of the three remediated scripts on both databases (the schema relocation + the re-fences must re-apply cleanly):
All live re-runs green (p241, p245, p249 re-apply cleanly under the guard; p243 regression holds). The schema edit (the P258 relocation) needs the rung-ledger re-stamp — and the census/schema version gates must be verified:
Three certification suites launched in the background. While they run — the corpus re-pin to P260 (backend 4481+3=4484, badge 5910+3=5913):
Now the screenshots while the certification runs:
**Mobile-nav discipline verified live again at 375px** (`translate-x-0`, computed `translate: 0px`, visible — the Tailwind v4 fix holds). Capturing the desktop shots:
All 5 screenshots PIL-verified. Writing the logs while the certification finishes:
e2e finished — 85 passed but the count shows 85 not 86; checking whether one test skipped this run:
Two fixable issues from my edits: an E501 in p241 (line 86) and +4 mypy in the new test module. Fixing both:
All fixed: mypy ratchet back at 3432/3432, lint-scripts clean, the 13 gate rows green. Now the full backend re-run (the two failures were both my edit fallout — E501 + mypy — now fixed):
Both re-runs launched. The single e2e failure (a `locator.fill` timeout on the unit-price input — the input resolved and was visible/enabled but the fill never completed in 15s) matches the same dev-server hiccup class seen at P259 (test 16): the sibling bcrs tests 8/9 passed with the identical form-fill sequence in the same run. The retry will confirm.

While waiting — updating the worklog/session/completion-report entries to reflect the certification's final state (the mypy/E501 fix pass + the e2e retry):
**e2e re-run: 86/86 passed (exit 0)** — the bcrs fill-timeout confirmed as the dev-server hiccup class. But the backend re-run shows **1 failed, 4483 passed** — reading which:
All gates green (ruff bare + lint-scripts clean, mypy clean, the 13 gate rows). One final full-suite confirmation (third run — the previous run's only failure was the TC003, now fixed):
**FULL CERTIFICATION GREEN: backend 4484/4484 (exit 0)** · e2e 86/86 · vitest 1343/1343 · tsc/eslint 0 · mypy 3432/3432 + 0/0 · ruff + lint-scripts clean. Committing and pushing:
The shim was wiped again by the recycle (the same as P259). Recreating it (the documented paramiko recipe):
**P260 is complete and pushed.** Remote `main` verified at `f9053dc8` (== local HEAD), operator key shredded, working tree clean.

## Session summary — P260 (session 526), the family-wide extraction-guard adoption

**What this session was:** the upstream pull was the owner's push of my own session-524 log (docs-only, no new audits, no code). The wave was therefore the **P259 plan's REGISTERED follow-on**: the apply-family scripts' `_extraction_guard` adoption, executed family-wide ([REMEDIATION_PLAN_2026-12-19_P260.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-19_P260.md)).

**The survey:** all 18 apply scripts classified by SQL-source shape — 8 marker-pair extractors are the insertion-class surface (p240, p241, p242, p243, p244, p245, p249, p251); the signature-slice family (p227-bodies, p228) and inline-SQL family (p229-p239, p253) are immune by construction. All eight now consult the guard at their psql boundaries *before any database is touched*.

**The adoption's RED row found THREE real insertion-class contaminations** — the P259 survey's short-lookahead classifier had mis-called them prose:
1. **p242's whole block** rode inside p241's span → re-fenced to its own trailing separator + the era-pinned census re-aimed to the live 48/157;
2. **the §P258 composite-FK block** (my own P258 wave's placement) rode inside p245's span → relocated to a standalone position after p245's close, with the at-most-one CHECK (P245's own register) returned to p245's span before its seed;
3. **p249's append_event companion carried 16,172 chars of foreign DDL** (the §20 breach-log/organisation riders — 29 statements) → its fence changed from "the next top-level CREATE" to the function's own closing `$$;`.

**The guard refinement:** the header regex is now LINE-ANCHORED — real rung blocks open at column 0; prose mentions ride on indented continuation lines and are legal. The un-anchored P259 shape false-refused every span whose function bodies carry whitelisting prose mentions.

**Live proofs:** the re-fenced p241, relocated p245, and re-fenced p249 all re-apply green on both databases; the p243 regression holds; the rung ledger re-stamped `p260_insertion_class`; schema holds v1.2.87 (a block relocation only).

**The certification (all green after the fix passes):** backend **4484/4484** (run 3; runs 1-2's findings — the lint-scripts E501, the mypy +4, and the TC003 import-order — all my edit fallout, all fixed) · vitest **1343/1343** · e2e **86/86** on the full retry (the first run's single bcrs fill-timeout did not reproduce) · tsc/eslint **0** · mypy **3432/3432 + 0/0** · ruff clean (bare + lint-scripts) · badge **5913** · census holds 48/157 · mobile-nav discipline live-verified at 375px again (`translate-x-0`, computed `translate: 0px`) · 5 screenshots PIL-verified · `.env.example` sweep zero-drift.

**Committed & pushed:** `f9053dc8` on `main` — 37 files: the guarded scripts (7), the refined guard, the relocated schema, the 3-row test module, the plan/report/session logs, 5 screenshots, and the full corpus re-pin (manifest P260/4484/5913, CHANGELOG 3.99.93, version cells 3.99.93/2.167.0, poster, API guide P260 Addendum, sandbox skill P260 lessons, docker family 2.21.0, p110 arithmetic).

**The standing register:** the NEXT z-mirror refresh remains REGISTERED (Docker unavailable in the authoring sandbox); the dev/demo-posture family stays IGNORED per your standing instruction (the z_sandbox dev environment is unchanged).
