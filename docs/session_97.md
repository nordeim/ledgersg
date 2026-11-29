Clone successful. HEAD is `1aeefff9` — P46 was delivered (plan/report/session-93/worklog). This cycle is **P47**. Let me examine the docs structure:
Now let me read the P46 plan, report, and check the session file pattern in git:
The pattern is confirmed: `session_93.md` = P46's polished log; `session_94.md` = P46's raw thoughts committed post-push. This sprint is **P47** (session 95). Let me read the worklog tail and check environment state:
PG data dir survived; no processes running. Let me check leftover tooling and repo install state:
Environment assessment: PG data survived, repo needs full provisioning (no venv/node_modules), daemonize.py survived. Now let me read the core docs. Starting with AGENTS.md (header + structure):
Let me scan the AGENTS.md lessons section headers and check the recent P46 lesson:
Now let me review the PAD and SKILL doc headers:
I now have the full picture: **P46 delivered** (backend 1171P/0F/5S, vitest 779/92 files, e2e 48/48, ruff 148/73). This sprint is **P47 (session 95)**. Now let me set up the environment. First the PG setup script and skill:
Now let me start PG recovery. First check the DEPLOYMENT Redis section and find redis artifacts:
Redis is gone (needs reinstall); PG recovery dirs recreated. Starting PG:
PG recovered with zero data loss (38 tables dev, 47 money cols, all 3 roles). Now Redis rootless install per DEPLOYMENT §5:
Redis 8.0.2 live (PONG). Now check backend env requirements and start the venv install:
Backend green (1 known W001). Now web node_modules:
Chromium 1208 installed. Now check the RLS smoke script's :8001 expectations and start the dev stack:
Now start the full dev stack daemonized. First web env, then the three servers:
Full stack up (:8000, :8001 RLS, :3000). Let me verify the web root and demo substrate survived:
The direct Django shell hit a search_path issue. Let me check the role's search_path and the actual table presence:
Something's off. Let me debug the actual table layout:
My query used the wrong table name — the schema is `invoicing.document` (singular). Verifying substrate with correct names:
Demo substrate intact (CN-00001→INV-00001, 67 invoices). Environment fully provisioned. Now reproducing the P46 baseline gates:
Backend exact: **1171P/0F/5S**. Now vitest:
tsc 0, eslint 0E/0W. Now the live e2e suite:
E2e **48/48 first-run green**. Now rls_smoke + mobile-nav + translate probe:
Translate probe PASS. Now the marker-reuse probe + lint gates:
Probe PASS — P46 fix holds. Now lint gates + npm audit:
Makefile needs the venv on PATH. Re-running correctly:
Ruff 148/73 exact, npm audit 0. Now build + prod-CSP smoke:
**Baseline fully reproduced — all gates exact** (1171P · 779 vitest · 48 e2e first-run green · 13/13 RLS · 17/17 mobile-nav + translate PASS · ruff 148/73 · audit 0 · build+CSP 5/5 · marker-reuse probe PASS). Now the audit phase — starting with the P46 diff surfaces:
quotes.spec.ts P46 fix is solid. Now the credit-note form's copy button surface:
The form is clean. Now the helper:
辅助工具清理完毕。现在开始实时演示 —— 全面走查 + 资金真值校验：
Walk clean (only the documented INFO-45-1 `/auth/me/` class; exit 0). Now the money-truths walk:
Money walk internally consistent (TB balanced 18,628.10; BS 16,731.50 = 1,381.50 + 15,350.00; Aged AR has NO duplicate marker rows — one row per marker contact). Now the P46 e2e block in credit-notes.spec:
P46 bootstrap is solid. Now the systemic sweep — other potential field-shape mismatches (the P46 class) across the web tree:
Checking the bank-transaction serializers actually return `reference` (the P46 class — verify row shapes):
Bank transaction + invoice detail serializers both return `reference` — the `.reference` sweep is clean. Now the P46 vitest spec review:
P46 slice audits clean (8-gate spec complete). Now the standing task — verify the test configs are current:
Configs verified current. Let me read the remaining P46 e2e block (the copy-lines test):
The P46 slice is fully audited and clean. Let me check the deferred register candidates — the P44 loading-window submit race:
The race is registered with strong rationale. Let me quantify the per-run substrate growth precisely — evidence for the INFO-46-2 class (what each e2e:full run adds to the dev DB):
`payments_today=41`, `invoices_e2e_today=69` — the substrate growth is much broader than the marker class. Let me check the pagination-fodder spec's reuse claims (the P46 lesson: intent comments are claims):
The fodder helper is count-driven idempotent — clean. Let me do the instruction-follow-through sweep on less-recently-audited surfaces (P45 lesson applied broadly):
The aged service carries the P8 registered netting question. Let me verify the actual consistency story — what approving a CN does to the ledger vs the aged/dashboard:
Confirmed: an approved CN posts Cr AR (reversed entry), but the aged AR + dashboard don't net CNs — the P8 registered decision. Let me check the dashboard service + allocation semantics to scope the netting model:
Let me quantify the standing cross-surface divergence (dashboard/aged AR vs the ledger-basis AR) on the live books:
Divergence partially attributed (CN 272.50 of 468.70). Let me check payment posting for unallocated payments:
Key discovery: unallocated RECEIVED payments post Cr AR for the full amount while no invoice is reduced. Let me check the registers for prior treatment:
Full decomposition reconciles exactly: ledger AR = aged AR − 272.50 (CN unapplied) − 207.10 (unallocated payments, 19×10.90). Let me check whether the unallocated-payment-to-AR posting is registered anywhere:
The unallocated-payment posting is an **unregistered finding**. Let me check the seeded CoA for a deposits/suspense account and the demo books' CN-00001 pairing:
`2510 Deposits Received` exists — the proper home. Now the allocation-later flow:
The allocate path posts no journal entry — the model is clear now. Let me check the JournalEntry linkage for the compat design:
JournalEntry carries source_type/source_id — the compat derivation is possible. Let me verify the org-creation CoA seeding includes 2510 for fresh orgs:
2510 is seeded for every org. Let me read the `_get_ar_account` resolver convention to mirror:
The design is converging. Let me check the existing gates that pin the current (non-netted) numbers:
Existing pytest fixtures lack CNs — netting is additive for them. Let me check the e2e specs for exact-number assertions on dashboard/aged:
One more critical path for M2 — the payment void reversal. Let me read it:
The M2 design touches 4 paths. Let me check the existing payment-posting gates that pin the current shape:
M2's derivation needs the payment→entry linkage. Let me verify source_id is set on payment entries:
The design is validated except `unallocate` and the creation tail. Let me read them:
All four M2 paths read; the design is fully validated. Now writing the P47 remediation plan:
P8 conventions clear. Writing T1 — the aged-netting RED gates:
The full suite ran green earlier with the same flags — checking the test DB state:
Even existing gates fail — the test DB state changed. Checking:
Root cause found: my first T1 run **without** `--reuse-db --no-migrations` triggered the P8-registered destructive-invocation hazard — pytest-django dropped and recreated `test_ledgersg_dev` empty. Recovering via the documented §4 fresh-load path:
Recovered (30 exact). Verify the suite is green again, then T1 RED:
**T1 RED verified** — 7 gates fail (netting absent), 1 control passes (VOID/DRAFT changes nothing in both models). Now T2. Reading the P6 posting test fixtures:
Conventions clear. Writing T2 — the deposit-posting RED gates:
Removing the scaffold placeholder class (has a syntax error):
**T2 RED verified** — 7 fail, 1 compat control passes. Checking failure reasons are correct (not fixture errors):
The gate fails on the defect itself (Cr AR 10.9000 posted unallocated). RED complete. Now GREEN — T3, the aged service netting:
T3 done. Now T4 — the dashboard netting:
T3+T4 in. Running T1 gates:
The test's own arithmetic was wrong — the fixture never creates CN-1 (my expected 907.50 assumed it). Fixing the test:
**T1 GREEN — 44 passed** (8 new + 36 regression). Now M2. Checking which service methods the payment views call:
Now implementing M2. First, reading `_resolve_control_account` to mirror the resolver:
Now the M2 implementation in payment_service.py:
Now the posting function itself — the allocation-aware split:
T5 done. Now T6 — the allocate clearing:
T6 done. Now T7 — the unallocate return entry and the void completion:
Now the void completion — reverse ALL the payment's entries:
All M2 changes in. Running T2 + the banking regression:
T8 alignment time — 43 failures to triage. Full list:
Gate (iv) hit the one-allocation-per-document rule — the second slice needs a second document. Checking the other 3 failures:
Three distinct diagnoses. Reading `create_reversal` to see the reversal linkage:
The reversal carries `reversed_by_id` on the original (no source_id). Fixing `_deposit_flows` direction (the MADE bug) + the 3 gate fixtures:
Now fixing the 3 gate fixtures:
**T2 GREEN — 8/8.** Now T8 — the existing-gate alignment. Getting the failure inventory:
Root cause of the alignment class: the fixtures' charts lack 2510/1410 (the seeded CoA always has them), so unallocated payments fail-closed on the deposit resolver. Checking the fixture charts:
The alignment class is clear: fixture charts lack 2510/1410. Adding them where the seeded CoA puts them — starting with the shared `gl_account` fixture chain (every payment test depends on it):
Now the P6 accounts fixture + the two exact-control gates:
The P6 `_approved_invoice` helper lacks a doc_type param — extending it (additive):
**All 87 banking tests pass.** Now the full backend suite to catch remaining alignment:
Remaining alignment is the same class in other suites. Diagnosing:
1175 pass now. Remaining 9+3 — full list and diagnosis:
`posted_by` is NOT NULL — the concurrency tests call allocate with `user_id=None`. Fixing all three new paths to fall back to the original poster:
The fixture's payments are unallocated and its bank GL rides account 1200 — the new model drops the AR line. Aligning the fixture to allocate at creation. First check `transition_status` doesn't post:
The invoice approvals post entries (+9 lines). The cleaner alignment: revert the fixture, update only the account-filtered count (16→14 — the payment's AR line moved to 2510; the 28-total stays):
p24 green (26 passed). Full suite re-check for the remaining set:
**Backend suite GREEN: 1187P/0F/5S** (1171 + 8 M1 gates + 8 M2 gates; all alignment complete). Now lint gates:
New code introduced 7 findings. Fixing them:
Discrepancy between baseline 148 and stashed-base 152 — verifying with a clean worktree:
Clean base = 148 ✓ (the stash run was polluted). Recounting the current tree:
+3 in sources, +4 from my new test files (they live inside the `apps` target). Listing them:
148 exact + lint-mechanical 0. Verifying tests-ruff + the suite still green:
**Backend matrix complete: 1187P · ruff 148/73 exact · lint-mechanical 0.** Now restart the backends on the remediated code and run the live gates:
48 total but 46 passed — 2 credit-notes tests listed. Investigating:
Root cause: **31 accumulated VOID CNs (one per e2e run — the P45 cap hygiene) filled page 1 of the credit-notes list**; the P40 journey's "first non-void row on page 1" assumption broke — a pre-existing substrate-coupled fragility, live-proven. The robust fix: self-sufficient search-based lookup. Checking the existing DRAFT CN first:
CN-00010 (DRAFT, Demo Trading, carries its original) — the find-or-create pattern handles fresh hosts too. Implementing the robust self-sufficient lookup:
Now the second P40 test (noun truth):
**E2e 48/48** (reused CN-00010 — zero new substrate). Now the remaining live gates:
**Full matrix green.** Now the live AR-reconciliation contract probe. Checking the probe conventions:
Aged netting verified live: **15,597.90 = 15,870.40 − 272.50 exactly**. Fixing the metrics path:
Mirrored surfaces agree (15,597.90 both). Fixing the TB path:
All core proofs pass. Diagnosing the cleanup void 400:
The direct void works — the probe's 400 needs the body. Updating the probe to print it and re-running (fresh payment):
The em-dash in the reason breaks Content-Length (chars vs bytes). Fixing:
**PROBE PASS — the AR-reconciliation contract verified live.** Now the screenshots. Reading the session-93 capture conventions:
Writing the session-95 capture script (328-335):
All 8 captures done. Now the pixel verification (the session-93 convention):
All pixel-verified. Now the `.env.example` zero-drift sweep:
**Zero drift both templates.** Now the docs truth pass. Starting with README:
Now the P47 milestone section:
Now CLAUDE.md, AGENTS.md, SKILL, PAD:
Now AGENTS.md — header truths + the P47 lesson:
Now DEPLOYMENT.md, the API guide, and ci.yml:
Now the worklog entry, session_95 log, and the P47 report:
Now the session_95.md log and the P47 report:
All docs written. Final verification pass — git status + the intended-files check:
All intended files. Final pre-commit verification:
All 3 commits made. Now the push via the SSH wrapper — reading the runbook:
The runbook is clear (needs the `--remote` override for ledgersg). Setting up the push — key materialization + ssh shim check:
Real `ssh` on PATH — no shim needed. Materializing the key and dry-running:
The transport redacted the BEGIN line — exactly the documented hazard the wrapper v3 tolerates (it restores the delimiter). Dry-run:
The shim exists at `/home/z/my-project/bin/ssh` (leftover) but isn't on PATH, and paramiko was wiped. Reinstalling:
Dry-run clean — fast-forward `1aeefff9..4cddb30b` ready. The real push:
**P47 pushed and verified** (`4cddb30 == local HEAD`, tree clean, key shredded). Per the repo convention (the P46 "update session log" follow-up commit), writing the raw session log for the next session's review:
**P47 sprint delivered and pushed to `main`** — the wrapper verified the remote at `1524783 == local HEAD`, the tree is clean, and the operator key is shredded.

**The verdicts you asked for:**
- **Mobile nav: working as expected, no TailwindCSS v4 bug** — 17/17 (the sixty-second + sixty-third settlements) + the dedicated `translate` probe PASS.
- **Vitest + Playwright suites: in place and current** — the configs drive **779 unit specs (92 files) + 48 e2e specs**, all live-green.

**The sprint (P47 — the AR-reconciliation truth):** the money walk's cross-surface gap decomposed exactly to two sources — **272.50** was the 39-sprint-registered credit-note netting decision (an approved CN posts `Cr AR` immediately while the aged/dashboard never netted it) and **207.10** was a fresh, unregistered posting defect (every unallocated payment posted its full amount `Cr AR` with no receivable reduced). Shipped via TDD: **per-document netting** (each approved CN's unapplied nets against its original invoice, the original's bucket, floored at 0, both sides symmetric) + **the deposit-based posting** (the unallocated remainder posts to 2510 Deposits Received / 1410 Deposits Paid; allocate-later clears, unallocate returns, void reverses the whole entry set — old-model payments keep their semantics by construction) + the mid-matrix e2e self-sufficiency fix. Final matrix: **backend 1171 → 1187P/0F/5S · vitest 779/779 · e2e 48/48 · rls 13/13 · ruff 148/73 exact · the AR-reconciliation probe PASS** (aged AR nets 15,870.40 − 272.50 = **15,597.90**, dashboard matches to the cent; an unallocated 12.34 posts bank +12.34 / 2510 −12.34 with **AR delta 0.00**).

Key deliverables: [P47 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-11-29_P47.md) · [P47 report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-11-29_P47_REPORT.md) · [session log](/home/z/my-project/ledgersg/docs/session_95.md) · [worklog](/home/z/my-project/ledgersg/worklog.md) · screenshots 328-335 in `docs/screenshots/` · both `.env.example`s verified zero-drift.

**Suggested next:** the legacy-unallocated residual (INFO-47-1 — shrinks as payments are allocated; a one-time reversal batch is the registered option), the accumulated-substrate reset (INFO-46-2), or the standing ruff UP batch (its mypy-gate precondition).
