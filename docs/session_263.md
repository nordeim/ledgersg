I'll start by establishing the workspace state, then work through the plan methodically.
Starting session 262 / P120 — the next standing sprint. Let me establish the workspace state first (did the sandbox survive with its processes?), then pull the user's `session_262.md` commit.
The workspace survived with all processes (PG running, backend 200, web 307, log 15 MB — under the OOM threshold). Setting up the new sprint's plan and pulling.
The pull brought the user's commits: `docs/P119_SESSION_261_SUMMARY.md` (97 lines) and `docs/session_262.md` (28 lines). Reading the new session log.
`session_262.md` is the narrative log of my completed session 261/P119 — this session is **262 / P120**, the next standing sprint. The forward register's top item: the RS reverse-charge attribution (audit-1 H-01) + the FX-fallback disclosure (audit-2 H-02). Kicking off baselines now.
Mobile-nav: **17/17 — the 66th consecutive verdict: NO TailwindCSS v4 bug**. TSC 0. Now validating the P120 seams — the F5 engine's residual/apportionment machinery and the FX fallback.
The engine's residual machinery is exactly the seam for the RS fix. Now the seed column order, the return-level apportionment, and the TX-RE precedent.
The apportionment machinery is confirmed (`box7 += apportioned` at compute). Now the remaining seams: the org-creation tax-code seed, the F5 response surface, and the baseline result.
**Baseline: pytest 1997 (56.70s)** — matches P119. The RS surface lives in BOTH the Python `IRAS_TAX_CODES` dict and the SQL catalogue (audit-1 M-01's two truths). Reading both shapes.
The Python org-seed lacks RS entirely (SQL-only surface — contained). One more seam: the F5 compute/calculate response surface for the FX-fallback disclosure leg.
The seam map is complete. Writing the P120 plan now — the F5 statutory-correctness completion (audit-1 H-01 RS attribution + audit-2 H-02 FX-fallback disclosure).
Plan saved. Let me study the P109 apportionment test's fixture shape (the exact model for the RS residual test).
The fixture model is complete. Writing both RED suites now.
Now running the RS RED suite (expecting the schema pins and behavioral assertions to fail on the live old-shaped catalogue).
RED confirmed: 6 failures on exactly the audit's gaps. Now checking the blast radius — how existing RC tests create their RS rows.
The p106/GOLDEN tests hand-set their RS flags — unaffected by the seed-only fix (the engine handles both shapes; the fix is the catalogue). Applying the schema edits now.
The A-leg is **GREEN: 7/7** — the audit's own example lands exactly (Box 7 = 315 at 70%). Now the B-leg (FX-fallback disclosure) — checking the compute endpoint's response surface first.
The compute view returns a model-backed serializer — the honest persistent surface is a `legacy_fallback_rows` column on `gst.return` (35/117 unchanged — columns don't count). Writing the B-leg RED suite.
RED confirmed on all 5 gaps. Now implementing the B-leg — the column, model field, engine count, generate_f5 storage + WARNING, serializer.
Implementing the whole B-leg in one batch.
The quantize comprehension hits the int count — excluding it from the money formatting.
The field rides the nested apportionment block — fixing the test to read it there.
**Both P120 suites GREEN: 12/12.** Now the blast-radius arbiter — the full suite.
Exactly the expected 7: the six version pins + the §13 ladder gate — zero behavioral fallout. Applying the in-step pin bumps + the v1.2.21 ladder rung.
**FULL SUITE GREEN: 2009 passed** (1997 + 12). Now the verification matrix — pytest run 2 in the background, ruff/mypy/rls_smoke/env sweep in the foreground.
Ruff 0, rls_smoke 13/13, env sweep zero drift. Mypy grew 690 → 695 — checking whether my new code added the 5 findings.
Pytest run 2 finished. Checking it, then vitest + the e2e ×2 with the §7a log truncation.
**pytest 2009 ×2 · vitest 920/920 · e2e 81/81 (first run, clean).** Run 2 now with the §7a log truncation.
**e2e:full 81/81 ×2** (both first-run clean) — the full matrix is green. Now the corpus manifest bump (2009 / badge 3010) + the six surfaces.
Corpus gate green. Now the README backend milestone row (v0.8.5 + the P120 entry) and the screenshots.
Screenshots 1200-1207 pixel-verified. Now the full docs batch in one pass.
All gates green. Now the worklog entry + session_262 final log, then the commit + push.
Now the final commit and push — checking status first, then committing and pushing via the SSH wrapper.
**PUSH SUCCEEDED — remote verified: `main @ 4e88277 == local HEAD`** (clean fast-forward, both key copies shredded). The P120 sprint is complete.
The Session 262 / P120 sprint is complete and pushed. Final report:

## Session 262 / P120 — the F5 statutory-correctness completion — pushed to `main` @ `4e88277d`

**Push:** a clean fast-forward `4b54d6cb..4e88277d` via the SSH wrapper (remote verified `refs/heads/main @ 4e88277 == local HEAD`; both key copies — mine and the wrapper's temp file — shredded). The workspace survived with all processes this session (the ninth consecutive one), so no rebuild was needed.

**The audits' two remaining F5 statutory items, remediated TDD RED-first (+12 backend tests, 1997 → 2009):**

- **Audit 1 H-01 (the roadmap's top remaining item) — the RS reverse-charge attribution (schema v1.2.21).** The `RS` seed claimed 100 % of reverse-charge input tax in Box 7, but reverse charge applies only to partially-exempt filers — the full code-claim overstated Box 7 and under-declared Box 8. The fix is the audit's own wording: `is_claimable` flips FALSE (fail-closed) via the seed + an idempotent P120 UPDATE that re-seeds the system row **and every org-scoped RS copy**; the RC input tax rides the existing P109 residual pool and the standard method apportions the claim. **The audit's own example, pinned exactly:** SR 5,500 + ES 4,500 + an RS service 5,000 → rate 70 % → **Box 7 = 315, never the raw 450**. The self-charge Boxes 14/1/6 are unchanged, and the p106/GOLDEN suites were verified unaffected (they hand-set their flags — a seed-only fix).
- **Audit 2 H-02 / Audit 1 L-02 — the FX-fallback disclosure.** `gst.return.legacy_fallback_rows` (one additive column): the count of unstamped rows silently read via the transaction-currency COALESCE fallback — computed by the engine, stored at compute, WARNed on the operator channel, and surfaced in the detail serializer's apportionment block. The silent FX-history misstatement risk is now a visible figure (disclosure only; the arithmetic unchanged).
- The RED→GREEN cycle was genuine: the RS suite failed RED on exactly 6 gaps + the FX suite on 5; the blast radius after GREEN was exactly the 7 derived-version pins + the §13 ladder gate (zero behavioral fallout), all resolved in-step with the DEPLOYMENT §13 v1.2.21 rung.

**Your mobile-nav question:** working as expected — **17/17, the 67th consecutive verdict: NO TailwindCSS v4 bug** (the repo's v4 setup is CSS-first and clean; the historical "bug" was correct CSS per the validation report).

**Verification matrix (all green):** pytest **2009 ×2** (50.17s / 56.97s) · vitest **920/920** (zero web-source change) · tsc 0 · eslint 0 errors · ruff **0 tree-wide** · mypy 695≤823 (no finding on the sprint's lines) · **e2e:full 81/81 ×2** (both first-run clean) · rls_smoke **13/13 as `ledgersg_app`** · corpus gate 4/4 (manifest 2009 / badge 3010) · Docker static gates · env sweep zero drift · screenshots **1200-1207** pixel-verified · schema gates: **v1.2.21** with 35/117 unchanged.

**Docs batch:** the plan, CHANGELOG, the manifest + six surfaces, README row (v0.8.5), AGENTS/CLAUDE heads (CLAUDE 2.117.0), DEPLOYMENT (P120 preamble + §13 rung), API guide 3.54.0, both posters, the sandbox skill §8, the `.env.example` P120 re-verification entry, the worklog, and the session_262 log.

Report copies: [P120_SESSION_262_SUMMARY.md](/home/z/my-project/download/P120_SESSION_262_SUMMARY.md) · [REMEDIATION_PLAN_2026-12-07_P120.md](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-07_P120.md). The remediated codebase lives at https://github.com/nordeim/ledgersg (main @ `4e88277d`).
