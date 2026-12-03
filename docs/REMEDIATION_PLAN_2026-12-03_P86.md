# LedgerSG — Remediation Plan P86: The BCRS Per-Line UI Affordance (F-12) + The Repo-Hygiene Register (F-13, the safe subset)

**Date:** 2026-12-03 (session 191/192)
**Prior:** `docs/REMEDIATION_PLAN_2026-12-03_P85.md` (executed at `e4203fd7`, pushed; the user's `c54bbb86` added session_191 — the P85 transcript)
**Inputs validated this session:** the P85 deferred register's P86 item — audit report 2's **F-12 (LOW, VERIFIED — invoice-form scope): BCRS has no UI affordance** + **F-13 (LOW, VERIFIED): repo hygiene / contributor friction** — re-verified against the live tree this session. F-11 (Quick Start) was audited first and found **already fixed** (the README now sequences role/DB creation before the schema load and links DEPLOYMENT §3–§4 + the sandbox runbook) — the audit's fix landed in an earlier sprint; this plan records the verification, no work needed.

## 1. The findings (verified live, this session)

### Finding A — BCRS has no UI affordance (F-12, the sprint's primary)

- **Backend: fully supported API-side** (verified live): `invoice_line.is_bcrs_deposit` (the model), the serializers (invoicing + gst), the GST engine (`calculation_service.py` — a BCRS deposit line is GST-exempt by law), the F5 exclusion, the quote conversion, the Peppol XML mapping.
- **Frontend: the plumbing exists, the affordance does not.** `shared/schemas/invoice.ts:46` (`is_bcrs_deposit: z.boolean().default(false)`), `invoice-line-row.tsx` (the memo passes it to `calculateLineGST` and lists it in the deps) — but **no toggle anywhere**: zero BCRS references in `invoice-form.tsx`, zero in the row's rendered JSX. A user cannot mark a line as a BCRS deposit from the UI; the flag is only ever set by API clients (the CLI guide's `-bcrs` flag).
- The audit's fix: *"per-line BCRS toggle (S$0.10 deposit, GST-exempt) + vitest/e2e gates."*

### Finding B — repo hygiene (F-13, the safe subset)

The audit's numbers re-measured live this session: `docker/` holds **13 HuggingFace dockerfile MD variants** + 4 real files (Dockerfile, entrypoint.sh, HF_docker_config.md, TROUBLESHOOT_HF_Space.md); **97 root `*.md`**; **639 screenshots** (docs/screenshots); **122 session/capture scripts**; size-pack 140 MiB. The audit's fix set: archive branch for history docs, git-lfs for screenshots, skills catalog as a submodule, prune docker/ experiments.

**The scope decision (this plan's own, documented):**
- **SAFE this sprint:** prune `docker/`'s 13 numbered `hugging_face_space_dockerfile_{2,3,...}.md` experiment variants (they are a March-era iteration chain, none referenced by any build path — the Dockerfile is the real one); retire the obviously-obsolete per-session capture scripts beyond a kept tail.
- **DELIBERATELY NOT done this sprint (registered):** git-lfs migration for the screenshots (a **history rewrite** — `git lfs migrate` rewrites every commit hash; the repo is a live public main with 85+ pushed sprints, and the audit's own F-13 fix phrasing "archive branch for history docs" touches the same third rail); the skills-submodule split (the user's own prompt treats `skills/` as repo content with the repo's `skills-catalog.md` referenced by path); the archive branch for the 97 root `.md` (same history-rewrite class). These stay registered as the standing F-13 remainder with the third-rail rationale — the audit's LOW-severity items do not justify a hash-rewrite on a live repo.

## 2. The plan (TDD, RED-first)

### T1 — the BCRS per-line toggle (F-12's fix, RED-first)

- **The UI**: a per-line checkbox in `invoice-line-row.tsx` — labeled "BCRS deposit" (title/hint: "Mark this line as a Building and Construction Industry Security of Payment deposit — S$0.10, GST-exempt"), wired to the form's `lines.{index}.is_bcrs_deposit` via the row's existing `register`/`setValue` plumbing. When checked: the row's computed GST goes to `0.0000` (the engine's existing exemption — `calculateLineGST` already honors the flag), and the tax-code select shows the deposit treatment. Accessible: a real `<input type="checkbox">` with a `<label>`, keyboard-operable, `aria-describedby` the hint.
- **The e2e gate** (`apps/web/e2e/` — a NEW spec, the audit's own prescription): create an invoice with one normal line (GST computed) + one BCRS line (the toggle checked) → assert the BCRS line's GST is 0 and the normal line's GST is unchanged; submit → the created document's line carries `is_bcrs_deposit: true` (the API round-trip, already supported).
- **The vitest gate**: the row's existing test file (`invoice-line-row.test.tsx`) gains the toggle cases — render with `is_bcrs_deposit: false` → the checkbox is unchecked; set it → the memo's GST computes exempt; the form submit carries the flag. The existing `calculateLineGST` unit tests already pin the engine's BCRS math (P34-era); the UI gate is the missing layer.
- **The Tailwind v4 discipline** (the standing ask): the toggle uses the repo's established token classes only (`transition-[transform,translate,visibility]`-era discipline for any motion; none needed for a checkbox) — and the mobile-nav audit + translate probe re-run POST-change (the twenty-third consecutive verdict).

### T2 — the docker/ experiment prune (F-13's safe subset)

- Delete the 13 `hugging_face_space_dockerfile_{2..14}.md`-style numbered variants + the 11 March-era `dockerfile_*.md`/`dockerfile.md` variants (verified: none referenced by `docker/Dockerfile`, `entrypoint.sh`, the build paths, or any doc's current instructions — the DEPLOYMENT path uses `docker/Dockerfile`).
- **The gate**: a grep-based reference check BEFORE deletion (the P69 dead-dependency precedent: zero references = safe), then the tree-wide suite (the deletion removes zero tests by construction — markdown artifacts).
- The kept set: `Dockerfile`, `entrypoint.sh`, `HF_docker_config.md`, `TROUBLESHOOT_HF_Space.md` (the real HuggingFace deployment surface, referenced by the HF-space deploy path).

### T3 — the capture-script consolidation (F-13's second safe subset)

- `scripts/` holds 122 session/capture scripts (one pair per sprint since ~P17: `capture-screenshots-session{N}.js` + `verify-screenshots-session{N}.py`). The pattern is now stable (the 188/190 pair are templates); consolidate: delete the per-session scripts older than the last kept tail (keep the last 2 sprint pairs + the generator template), and add ONE canonical `scripts/capture-screenshots-session.js` that takes the session number as an argument (the templates differ only in the number/name constants).
- **The gate**: the canonical script is used for THIS sprint's captures (session-192, 640-647) — proving it works; the deleted scripts are referenced by no doc's current path (grep first — the DEPLOYMENT/session docs reference the pattern, not the specific old files).

### T4 — the full gate matrix (post-change)

pytest 1333 (unchanged — no backend byte) · vitest 795 + the new toggle tests · tsc 0 · eslint 0 · **e2e:full 53 + the new BCRS spec** · mobile-nav 17/17 + translate (the twenty-third verdict) · the corpus-truth gate (the counts move → manifest + six surfaces WITH the same commit) · the probes · screenshots (session-192, 640-647, the canonical script) · the docs batch + `.env.example` sweep.

## 3. What this plan deliberately does NOT do (the honest scope)

- **The git-lfs / archive-branch / submodule items** (F-13's heavy fixes): history-rewrite class on a live public main — registered as the standing remainder with the rationale, not executed (see Finding B's scope decision).
- **The invite/revoke endpoints** (the product feature): P87+'s register.
- **The SECURITY DEFINER read functions**: the later SQL sprint (P85's documented deferral — unchanged).

## 4. The validation record (pre-execution, this session)

- The baseline matrix reproduced on the untouched tree: pytest **1333/1333** · mobile-nav **17/17** + translate **PASS** (first-run) · mypy **630/823 ratchet OK** · the p83 probe **9/9** · vitest/tsc/eslint re-run in-flight.
- F-11 verified already-fixed (the README Quick Start read in full this session).
- F-12 verified live: zero BCRS references in `invoice-form.tsx`; the row's plumbing (schema default + `calculateLineGST` + memo deps) confirmed at `invoice-line-row.tsx:85,94` and `schemas/invoice.ts:46`; the backend surface census (6 files: model, invoicing serializer, gst serializer, calculation service, peppol XML mapping, gst views).
- F-13 re-measured live: docker/ 18 entries (13 numbered variants + the real 4 + 1 stray), 97 root `.md`, 639 screenshots, 122 session/capture scripts, size-pack 140.13 MiB.
- The e2e lane + vitest configs verified wired (the p83 probe 9/9 — the F-05 lane gate).
