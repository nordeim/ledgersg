# LedgerSG — Remediation Report (P58 Sprint: The Gate's Own Truths — The Ratchet That Could Not Run + The Compactor's Orphaned Reversals)

**Date:** 2026-11-30 (session 136)
**Plan:** `docs/REMEDIATION_PLAN_2026-11-30_P58.md`
**Base commit:** `64f75c09` (main — post-P57 + the session-135 log + the P58 plan)

---

## 1. The Verification Ledger (executed evidence)

| # | The claim | The verification | Status |
|---|---|---|---|
| 1 | The environment: the FULLY-RECYCLED fresh-host path (the second complete loss since P49 — the PG data dir gone this time) | The §1-§11 path executed end-to-end: PG 17 rootless (setup_pg_z.sh), the roles + both databases, the schema load verified by the §4 queries (30 domain tables + 47 NUMERIC(19,4) columns exact), Redis 8.0.2 rootless (PONG), the venv + npm ci + chromium-1208, the daemonised :8000/:8001-as-`ledgersg_app`/:3000 stack, the §9 bootstrap, `make substrate-reset` → the canonical 12/0/1417.00 | Verified |
| 2 | The baseline reproduced exactly before any change | backend 1199P/0F/5S · vitest 783/783 (93 files) · e2e:full 49/49 ALONE · tsc 0 · eslint 0E/0W · lint-mechanical 0 · lint-mypy 860/860 · ruff 148/73 · rls 13/13 · mobile-nav 17/17 + translate PASS · npm audit 0 · the P46-P57 probes re-PASS | Verified |
| 3 | **C1 RED**: the ratchet crashed in the CI shape (no `.venv` mypy) | `p58-probe-gate-truths.py` S1 on the unfixed tree: FileNotFoundError traceback, 0/3 | Verified |
| 4 | **C1 GREEN**: the ratchet runs from any interpreter | S1 on the fixed tree: the venv mypy HIDDEN (renamed away) → the gate still runs and passes (`[sys.executable, "-m", "mypy"]`) | Verified |
| 5 | **C2 RED**: a crashed mypy was a false green | S2 on the unfixed tree: `RATCHET OK` printed with rc=0 despite the poisoned plugins line (the error on stderr, zero ` error: ` lines on stdout) | Verified |
| 6 | **C2 GREEN**: a crashed mypy now fails the gate | S2 on the fixed tree: `RATCHET FAIL — mypy itself crashed (rc=2)` + the stderr surfaced, exit 1. The crash shape itself proven live before the fix (mypy rc=2, stderr-only) | Verified |
| 7 | **S3 (L5)**: the corrupt-baseline guard | The unfixed tree: a raw ValueError traceback; the fixed tree: a clean one-line gate failure, exit 1 | Verified |
| 8 | **C3 RED**: the orphaned reversal survived the compaction | `p58_red_c3.py` on the unfixed tree: the p47-shaped drift (a real `create_received` with a partial allocation + a real `void`) → compact → **2 REVERSAL-source entries remained, exit 0** (the silent corruption) | Verified |
| 9 | **C3 GREEN**: the orphan-free compaction + no IntegrityError | The pointer-following closure + the two-phase JE delete (phase 1 `is_reversed=True`, phase 2 the rest) → **0 REVERSAL-source entries, 12 canonical JEs, clean exit** — the `chk_reversal_consistency` CHECK never fired | Verified |
| 10 | **M1 RED**: the old reset gate passed the orphaned book | The orphaned book (the OLD-closure simulation) → the pre-fix gate: `RESET OK` (the false pass) | Verified |
| 11 | **M1 GREEN**: the gate now asserts the journal | The same book: `[reset] VERIFY FAIL — 1 REVERSAL-source journal entries survive` + `14 journal entries survive (canonical 12)` → `RESET FAIL`. On the true canonical book: `RESET OK` (12/0/1417.00 with the JE + amount_paid assertions live) | Verified |
| 12 | **H1**: the docstring's canonical numbers | `12 documents, 1635.00 raw / 1417.00 netted` (was the phantom 13/2417.00) | Verified |
| 13 | **H2**: the survivors' amount_paid recompute | The affected-survivors set collected before the payment delete; `amount_paid`/`status` recomputed after (the PaymentService.void arithmetic — the P16/L2 ladder, InvoiceNow-evidence-aware); the reset gate's new no-stale-`amount_paid` assertion enforces it | Verified |
| 14 | **H3**: the Redis sweep hardening | The host/port derived from the parsed `REDIS_URL` + the local companion; `socket_timeout=2`; the clients closed in `finally`; the `account_balance:{account_id}` keys swept alongside the dashboard key (the live run: 103 keys swept per universe) | Verified |
| 15 | **M2 RED+GREEN**: the GC blast-radius guard | RED shape: a probe user invited into the demo org → the guard prints `BLAST-RADIUS REFUSED — org … has a NON-PROBE member (demo@ledgersg.sg)` + `GC ABORT`, exit 1, nothing deleted (the demo org's 12 documents/12 JEs intact); the isolated world GCs clean (exit 0) | Verified |
| 16 | **M3**: the shared org-resolution + the None-guard | Both tools resolve default-membership-first (matching the API's `my_organisations` ordering); a membership-less demo user is a VERIFY FAIL, not an AttributeError | Verified |
| 17 | **M5**: the ruff UP slice | `--select UP006,UP007,UP045 --fix` (93 fixed) + UP035 (12 rewrites) + the follow-on F401/I001 cleanup (21) → **production 148 → 42**; tests 73 unchanged; `make lint-mechanical` exit 0 | Verified |
| 18 | **The mypy pin held** | `make lint-mypy` → `RATCHET OK — 860/860` on the post-UP tree (the UP rewrites are typing-neutral for mypy's count — measured, not assumed) | Verified |
| 19 | **The full matrix on the remediated tree** | backend 1199P/0F/5S · vitest 783/783 (93 files) + the coverage ratchet · e2e:full 49/49 ALONE · tsc 0 · eslint 0E/0W · lint-mechanical 0 · lint-mypy 860/860 · ruff 42/73 · rls_smoke 13/13 as `ledgersg_app` · mobile-nav 17/17 + translate PASS · the P46-P57 probes re-PASS · **the P58 probe 5/5** · build:server + prod-CSP 5/5 · npm audit 0 · `make substrate-reset` exit 0 | Verified |
| 20 | **The mobile-nav + Tailwind v4 standing verdict** | `mobile-nav-audit.js` 17/17 (375/800/1280) + `translate-probe-session53.js` PASS (the slide interpolates through the standalone `translate` property; Escape closes) — **working as expected, no TailwindCSS v4 bug** (the eighty-fourth + eighty-fifth settlements) | Verified |
| 21 | **The `.env.example` pair** | Zero drift both sides (backend: every settings-read var listed; web: the 2 live vars + the documented reserved/E2E sections; the P58 surfaces read no new env vars) | Verified |
| 22 | **The API guide** | The line-508 typeahead path corrected (`/api/v1/{org_id}/accounts/search/`); validated with **NO version bump** — zero API surface changes this sprint | Verified |
| 23 | **The screenshots** | 8 DOM-truth-verified captures (416-423) on the reset canonical state; unique md5s; non-blank + color-rich (PIL-verified). Note: the trial-balance truths were re-pinned to the BALANCED state (the canonical book carries no bank row — the session-132-era truth matched a different book) | Verified |

## 2. What changed

**`scripts/mypy_ratchet.py`** (C1+C2+L1+L5+M4): the `sys.executable -m mypy` invocation (any interpreter — the CI shape included), the returncode check (rc=2 → hard FAIL with the stderr surfaced, never a false-green 0), the clean baseline-read guard, the honest failure output ("compare against the previous run"), the unused `re` import removed.

**`scripts/compact_demo_substrate.py`** (C3+H1+H2+H3+M3+L2+L3+L6): the pointer-following reversal closure (a collected original's reversal lives at `original.reversed_by`; the dead `reversal_of_entry` arm kept for forward compatibility), the two-phase JE delete around `chk_reversal_consistency`, the docstring's canonical numbers corrected, the affected-survivors `amount_paid`/`status` recompute, the derived-from-REDIS_URL sweep with `socket_timeout`/closed clients/the `account_balance` keys, the shared org-resolution helper (default-membership-first), the unused `BankTransaction` import removed, the dry-run print fixed (`total_incl`).

**`scripts/reset_substrate.py`** (M1+M3+H2's gate side): the journal-entry assertions (0 REVERSAL-source entries; exactly 12 JEs — one per canonical document; no canonical document with a non-zero `amount_paid`), the shared org-resolution + the None-guard (a membership-less demo user is a VERIFY FAIL).

**`scripts/gc_probe_orgs.py`** (M2+L4): `blast_radius_report()` (the shared-org check: every collected org entirely probe-membered; the posted-outside check: no collected user with a JE outside the set) aborting BEFORE any delete; the dead counters cleaned up; the two-phase delete counters merged into one honest number.

**The production tree (M5)**: 105 UP rewrites across `apps common config` (UP045×45, UP006×35, UP007×13, UP035×12) + 21 follow-on unused-import/sort fixes — **production ruff 148 → 42**; behavior-neutral (the full pytest suite re-proves the runtime; mypy held at 860).

**New artifacts:** `scripts/p58-probe-gate-truths.py` (the 5-step standing probe), `scripts/p58_red_c3.py` (the C3 RED/GREEN harness), `scripts/capture-screenshots-session136.js` (the 416-423 captures), 8 screenshots, the plan + this report + the session-136 log.

**Docs:** README (the P58 milestone + the Overall row P0–P58), CLAUDE 2.59.0, AGENTS (the header + the P58 lesson), SKILL 2.45.0, PAD 3.48.0, DEPLOYMENT (the P58 revision + §0 the production path in one page + the §12 backup/restore procedure), the API guide (the path fix, no bump), ci.yml (the ruff comment), the worklog.

## 3. The closure verdict

**The P57 gate now has teeth that bite in the environment it was born for, and the P53 compactor delivers the contract its own docstring promised.** The register's conversation moves from "the gate exists" (P57) to "the gate is gated" (P58): a ratchet that cannot run on the runner and cannot fail on a crash is not a gate — both halves closed by execution. The orphaned-reversal fix is the deeper truth of the sprint: the reset gate must assert what the compactor PROMISES — the old gate's document/payment/total assertions were structurally blind to the journal, which is exactly where the corruption lived. The ruff UP batch (the register's unblocked item) executed: production 148 → 42 with the mypy pin held at 860 — the two ratchets compose.

## 4. The counts

**0 Critical open** (3 found, 3 closed this sprint: C1 the interpreter path, C2 the exit-code false-green, C3 the orphaned reversals) · **0 High open** (3 found, 3 closed: H1 the docstring numbers, H2 the survivors' recompute, H3 the sweep hardening) · **5 Medium closed** (M1 the JE assertions, M2 the GC guards, M3 the org resolution, M4 the ratchet output, M5 the UP slice) · **the L-batch closed** (L1-L6, L10; L7-L9 registered) · **2 Low-docs closed** (the API guide path, the DEPLOYMENT §0 + backup/restore).

## 5. Remaining (the carry-forward register)

The ruff semantic remainder: **E501×37 production + S110×4 + N818×1** and the **tests/-tree E501×73** (the next mechanical sprint — pure line-wrapping under both ratchets) · **INFO-P58-1** `scripts/` sits outside both lint gates (ruff covers `apps common config tests`; mypy covers `apps common config`) — that is exactly why the L-batch survived; a follow-up may add `scripts` with its own measured pin · **INFO-P58-2** the per-file mypy baseline map (the better failure output) · **INFO-48-1** the persisted-recognition-state question (a schema addition) · **INFO-48-2** the currency-allocation model (a product decision) · the audit-log INSERT `WITH CHECK (TRUE)` forgery surface (a DDL change: org-scoped check or SECURITY DEFINER-only write) · the standing P21-P57 carry-forward unchanged (INFO-47-1, INFO-52-1, the loading-window submit race [not humanly reachable], the quote-email decision, the `unit_code` gap, the BillingReference declaration, BR-CO-11/12/18, the Storecove outbound call, the `/accounts/search/` limit-contract migration, the capped-default flip, BE-L3/L4 locking, the CSV errors[] strings, the dead-letter design, the UEN checksum, the NULL-context SELECT tradeoff, the H-05b models, the PaymentsTab prefill, the TanStack incompatibility, the membership-cache window, the P20-era FE-M2/M3 designs, the version-story reconciliation).

## 6. Confidence labels

**Verified** — every row of §1's ledger (executed on this session's fresh-host stack; the probe S1-S5 steps are the standing re-proof). **Reasoned** — the CI-runner behavior of the fixed ratchet (the local CI-shape simulation is faithful: no `.venv`, the system interpreter; the GitHub runner itself will exercise it on the next push). **Assumed** — nothing material.
