# LedgerSG — Remediation Report P86: The BCRS UI Affordance (F-12 Closed) + The Hygiene Register's Safe Subset (F-13) + F-11 Verified Already-Fixed

**Date executed:** 2026-12-03 (session 191/192) · **Base:** `c54bbb86` (main)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-03_P86.md` · **Session log:** `docs/session_192.md`
**The findings:** audit report 2's **F-12 (LOW, VERIFIED — invoice-form scope: BCRS has no UI affordance)** + **F-13 (LOW, VERIFIED: repo hygiene)** — re-verified live this session; **F-11 (Quick Start)** audited first and found **already fixed** (the README sequences role/DB creation before the schema load — the fix landed in an earlier sprint; this sprint records the verification).

## 1. The verified findings

### Finding A — BCRS had no UI affordance (F-12, the sprint's primary)

`is_bcrs_deposit` fully supported API-side (verified live: the model, the invoicing + gst serializers, the GST engine's statutory exemption, the F5 exclusion, the quote conversion, the Peppol XML mapping) and the form's plumbing reached the row (`schemas/invoice.ts:46`'s default + `calculateLineGST` + the row's memo deps) — but **zero BCRS references in the form or the row's rendered JSX**: the flag was only reachable by API clients (the CLI guide's own `-bcrs` flag).

### Finding B — repo hygiene (F-13)

Re-measured live: `docker/` held 13 numbered `hugging_face_space_dockerfile_*` experiment variants (grep-zero-references verified); 120 per-session capture script files (one pair per sprint since ~P17); 639 screenshots; size-pack 140 MiB.

## 2. The executed remediation (TDD RED-first)

- **T1 — the BCRS per-line toggle** (`invoice-line-row.tsx`): an accessible real checkbox + label + the GST-exempt hint in the tax-code column. Checking it drives the engine's **existing** exemption — the live preview drops the tax slice (109.00 → 100.00 at SR 9%), reversible. Zero engine/form changes (the plumbing was already wired). **RED-first**: 4 vitest tests (the accessible render, the unchecked default + normal GST, the checked exemption, the hint) — all 4 RED pre-fix, 8/8 GREEN post-fix (the 4 prior tests unchanged); a 3-spec e2e file (`e2e/bcrs-deposit-toggle.spec.ts`) against the live stack — the accessible render, the statutory exemption round-trip (109.00 → 100.00 → uncheck → 109.00), and the keyboard-operable Space toggle.
- **T2 — the docker/ prune**: the 13 zero-referenced variants deleted (grep-first, the P69 precedent); the real 5 kept (Dockerfile, entrypoint.sh, run_tests.sh, HF_docker_config.md, TROUBLESHOOT_HF_Space.md).
- **T3 — the capture-script consolidation**: 112 per-session scripts pruned; the last 2 sprint pairs (188/190) kept as templates; the canonical arg-driven pair (`scripts/capture-screenshots-session.js` + `verify-screenshots-session.py`) written and **proven live by this sprint's own captures**.

## 3. The gate (post-change, every number executed)

pytest **1333P/0F/0S ×2** (unchanged — no backend byte; the inertness proof) · vitest **799/799** (795 + the 4 toggle tests) · tsc 0 · eslint 0 · mypy 630/823 · **e2e:full 56/56** (53 + the 3 BCRS specs; 15 always + 41 backend-gated) · mobile-nav **17/17** + translate **PASS** — the TWENTY-THIRD consecutive sprint, NO TailwindCSS v4 bug (first-run + re-proven POST-change) · the corpus-truth gate **4/4** (the manifest + the six surfaces moved together: 1333 · 799 · 56 = 15+41 · badge **2188**) · the probes PASS · 8 screenshots (640-647) DOM-truth asserted + pixel-verified via the canonical script · the `.env.example` sweep holds (zero drift, eighteenth consecutive re-verification).

## 4. The deferred register (honest)

**The F-13 heavy remainder** — git-lfs migration, the archive branch, the skills submodule: registered NOT executed — each is a history-rewrite class on a live public main with 86+ pushed sprints (the third rail). **P87+**: the SECURITY DEFINER read functions (the SQL sprint), the invite/revoke endpoints (the product feature).
