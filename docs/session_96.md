# Session 96 — the raw process log of session 95 (P47)

I'll run the P47 cycle. First the task plan, then the workspace refresh.

Workspace was reset — fresh clone from GitHub. HEAD is 1aeefff9 (the session-94 log) — P46 delivered at 100356ef, so this cycle is P47 (session 95). Reading the core docs.

AGENTS/CLAUDE/README/PAD/SKILL absorbed — the P46 state: backend 1171P/0F/5S, vitest 779/92 files, e2e 48/48, ruff 148/73, CLAUDE 2.47.0, PAD 3.36.0, SKILL 2.33.0, README badge 1998. Now session_93 (the P46 polished log) + session_94 (the P46 raw log) + the P46 plan/report + the worklog tail — confirming the P46 delivery story and the suggested-next register.

Environment: the PG data dir survived the recycle but no processes run. Applying the documented P39 recycled-host recovery (housekeeping dirs + stale postmaster.pid + WAL recovery) — zero data loss verified (38 dev tables, 47 money columns, the roles). Redis was fully gone — reinstalling rootless per DEPLOYMENT §5 (PONG). The backend venv + web node_modules + Playwright chromium 1208 re-provisioned; both backends (:8000, :8001 RLS as ledgersg_app) + the web dev server (:3000) daemonised via scripts/daemonize.py.

Baseline reproduction: backend 1171P/0F/5S · vitest 779/779 · tsc 0 · eslint 0E/0W · e2e:full 48/48 first-run green · rls 13/13 · mobile-nav 17/17 (the sixty-second settlement) + translate probe PASS — the named focus settled clean · lint-mechanical 0 · ruff 148/73 · npm audit 0 · build+CSP 5/5 · the P46 marker-reuse probe PASS.

The audit: the P46 diff surfaces re-read clean (both journey fixes, the helper, the form, the spec, the e2e block). The `.reference` field-shape sweep across the whole web tree — every remaining reader is field-valid. The full walk + the money walk: clean, internally consistent — but the CROSS-SURFACE gap is the lead: aged AR 15,870.40 vs the TB's ledger AR 15,390.80 = 479.60. Decomposing: 272.50 (CN-00001, APPROVED, unapplied, correcting INV-00001 — the aged/dashboard never net credit notes while an approved CN posts Cr AR immediately: the P8 allocation-model decision, registered 39 sprints) + 207.10 (19 × 10.90 unallocated RECEIVED payments — the posting puts the FULL amount Cr AR at creation while no receivable is reduced, and allocate-later posts no clearing: a fresh finding, unregistered until now).

The plan: REMEDIATION_PLAN_2026-11-29_P47.md — ship BOTH (the netting + the deposit-based posting) + the docs. The allocation-model decision made on the record: per-document netting (each approved CN's unapplied nets against ITS original invoice — the P14/H-4 pairing — in the original's bucket, floored at 0, as-at-bounded, both sides symmetric).

TDD RED: the aged-netting spec (8 gates) + the deposit-posting spec (8 gates) — 15 RED for the right reasons, 1 control green (the fully-allocated compat case). One test-DB incident mid-RED: my first pytest run WITHOUT --reuse-db --no-migrations dropped the schema-loaded test_ledgersg_dev (the P8-registered destructive-invocation hazard — I stepped on it myself). Recovered via the documented §4 fresh-load path (drop + recreate + psql -f database_schema.sql → 30 exact).

GREEN: aged_service._netting_map + the per-invoice floor; dashboard_service._netted_outstanding mirroring it. The posting: the allocation-aware split (2510 Deposits Received / 1410 Deposits Paid — the seeded-for-every-org accounts, fail-closed resolvers), the allocate-later clearing (source_id-linked), the unallocate return, the void whole-entry-set reversal, the _deposit_flows derivation (an old-model payment derives 0 → keeps its old semantics by construction).

The alignment sweep: 43 failures after GREEN — the fixture charts lack 2510/1410 (the root conftest + 6 files gain them), the P6 exact-control gates' payments carry allocations (the pinned AR/AP-leg case stays as asserted), the p24 ledger gate's filtered count 16→14 (the AR credit lines moved to 2510), and the NOT-NULL poster falls back to the payment's own entry poster when callers pass user_id=None. Suite: 1187P/0F/5S. Ruff found 7 self-introduced findings (2 annotations + 1 unused import + 4 in my new test file) — all fixed, back to 148/73 exact.

The mid-matrix discovery: the first full e2e run on the remediated tree failed 2 P40 credit-notes gates — 31 accumulated VOID credit notes (one per e2e run, the P45 journey's own cap hygiene) filled page 1 and the row lookup found nothing. The fix: find-or-create a DRAFT credit note through the API (never against the P45 marker whose cap arithmetic the journeys pin) pinned through the list's SEARCH — robust against any accumulation. E2E then 48/48.

The full matrix green. The live contract: scripts/p47-probe-ar-reconciliation.js PASS — the aged AR nets 15,870.40 − 272.50 = 15,597.90; the dashboard matches to the cent; an unallocated 12.34 payment posts bank +12.34 / 2510 −12.34 with AR net delta 0.00; the void restores every account.

The screenshots (328-335): the aged AR netted, the dashboard's mirrored outstanding, the trial balance, the receive-payment dialog, the payments list, the invoices list, the credit-notes list with the journey's DRAFT row, the mobile nav open — all DOM-truth + md5-unique + pixel-verified.

The .env.example sweep: zero drift both templates (P47 reads no environment variable). The docs truth pass: README (badge 2014, the P47 milestone, the rows), CLAUDE 2.48.0, AGENTS (the header + the P47 lesson), SKILL 2.34.0, PAD 3.37.0, DEPLOYMENT (§7 counts 1187), the API guide v3.15.0 (the semantic response-value change), ci.yml, the worklog + the session-95 log + the P47 report.

Three commits (the convention): the code, the screenshots, the docs. The push via the SSH wrapper: the key arrived with the BEGIN line redacted by the transport (the runbook's own documented hazard — the wrapper restored it); the paramiko shim at /home/z/my-project/bin needed paramiko reinstalled; dry-run clean then the real push — the wrapper verified the remote at 4cddb30 == local HEAD, the tree clean, the operator key shredded.

**P47 sprint delivered and pushed to main.** The verdicts: mobile nav working as expected, no TailwindCSS v4 bug (17/17 + the translate probe PASS, the sixty-second + sixty-third settlements); the vitest + playwright configs in place and current (779 specs + 48 e2e, all green). The headline: the control account and the per-invoice subledger finally reconcile — the aged AR nets the approved credit notes (the P8 decision shipped as per-document netting), the unallocated payment's remainder posts to the deposit accounts, and the live probe proves both ends to end.

**Suggested next:** the legacy-unallocated residual (INFO-47-1 — the 207.10 shrinks as each payment is allocated; a one-time reversal batch is the registered option), the accumulated-substrate reset option (INFO-46-2 — the VOID-CN accumulation now robust against, but still growing one per run), or the standing ruff UP batch (its mypy-gate precondition).
