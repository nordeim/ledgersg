The workspace refreshed — the remote's new commit `1d352a91` preserves my session-441 log as `docs/session_442.md`. Reading it:
The session-442 log confirms the pattern — my own session-441 log preserved. The code tree is byte-identical to the pushed P218 state (`207fddc5`). Now this session's execution. First, the environment check (the sandbox may have been recycled):
**Status update — the third-order audit verdict.** I swept the two families the four reports' residual rows point at, across every catch-site at source:

- **The P126 criticality family: CLEAN.** Every privileged-mutation emission (membership, factor changes, the P218 unlock) already rides `critical=True`; the remaining non-critical sites are observability rows (login/logout, bank-account CRUD, Peppol acks) — exactly the fail-open doctrine the P126 contract prescribes for non-privileged rows.
- **The P206/LSG-L04 IntegrityError-narrowing family: one genuine residual.** The organisation, period-create, webauthn, MFA, and auth catches are all narrowed to their named constraint/SQLSTATE. But `return_service.py:2658` (the F8 retained-asset declaration) maps **every** `IntegrityError` to "already on the schedule… duplicate description" — an unrelated CHECK/FK violation there would wear the misleading duplicate remedy. This is precisely the LSG-L04 class the reports name, surviving in a sibling the earlier waves never reached.

The P216-registered redesigns (F7 supersession, payment reconciliation, F8 public route, IGDS evidence, UEN entity-claim) remain deliberately deferred per the standing register — schema rungs, their own waves. So P219 is one tight row: narrow the retained-asset catch to `SQLSTATE 23505 + uq_retained_asset_description` and re-raise everything else through the honest typed refusal. Writing the plan:
Now writing the RED-first gate module:
**RED confirmed: 4 bug rows fail** (the two truth rows, the source pin, the helper contract) **and the duplicate-contract control passes** — exactly the plan's Leg A expectation. Now Leg B — the code-seam edit:
**Key finding:** the ORM's migration-created constraint is `retained_asset_return_id_description_key`, while the DDL file names `uq_retained_asset_description` — the test DB (built by migrations) and the canonical schema name differ. The filter must accept BOTH names (the belt-and-braces the org seam uses with its `("", "organisation_uen_key")` pair):
**GREEN: 5/5.** The gate passes with the dual-name filter. Now the fallout check (the retained-asset family + the gst suite):
Ruff clean, gate 5/5. Now the full battery:
While those run (~8 min), the corpus bump script:
Corpus gates 22/22 after the bump. Now the docs batch while the battery finishes:
**vitest 1314/1314 (160 files) — green.** Battery still running (~65%). Waiting for it to finish:
**Root cause found — and it's mine, from the probe.** The sandbox skill's own trouble table documents exactly this signature: a debugging script calling `DiscoverRunner().setup_databases()` on the shared test DB leaves the framework tables inconsistent (content-type ids re-sequenced, permissions empty) — my `/tmp/probe_real.py` (the first live-probe attempt, which died mid-migrate on "relation auth_group already exists") caused precisely that. The documented remedy: drop and recreate the test DB, then reload the schema. Fixing it now:
**Test DB healed — all 246 previously-failing rows now green.** The full battery re-run is the arbiter:
Now the scripts-lint failures (my bump script's unused import + the p186 reminder flake):
p186 is 12/12 standalone — the battery failure was the delivery-timing flake. All 4 residuals resolved. Final battery re-run to seal it:
**pytest 3821/3821 exit 0** — the confirmation battery is fully green (the earlier single failure was the invoice-void timing flake, standalone-proven green twice). Now the e2e:full re-run on the remediated tree:
**e2e:full 86/86 on the remediated tree.** Full matrix green: pytest 3821/3821 · vitest 1314/1314 · e2e 86/86. Now screenshots + env sweep, then the commit:
All done. The P219 wave shipped: commit `a5c1444` pushed to `main`, remote ref verified equal to local HEAD, operator key shredded, working tree clean and in sync with origin.

## Session 443 / P219 — summary

**Workspace refresh:** pulled the remote's `1d352a91` — your session-441 log preserved as `docs/session_442.md` (reviewed; the code tree was byte-identical to the pushed P218 state). Environment verified alive (all four services).

**Mobile-nav verdict (your standing concern): re-proven live for the seventh consecutive session — 17/17 (mobile-nav + navigation families) under per-run credentials, including the Tailwind v4 `translate` compiled-contract row and the axe scan. NO TailwindCSS v4 bug.**

**Third-order audit (the class sweeps):**
- The **P126 criticality family: CLEAN** — every privileged-mutation audit emission already rides `critical=True`; the remaining non-critical sites are observability rows by doctrine. Recorded in the plan so no future session re-derives it.
- The **IntegrityError-narrowing family: one genuine residual** — the F8 retained-asset declaration's catch mapped every violation to the misleading "already on the schedule" duplicate remedy. This was the **last actionable code-level residual the four 2026-12-15 reports carry**.

**The P219 fix (TDD, 5-row gate: 4 RED / 1 control → 5/5 GREEN):** the catch now narrows to `SQLSTATE 23505` + the constraint-name pair (the DDL's `uq_retained_asset_description` / the migration's `retained_asset_return_id_description_key` — the live probe surfaced that the two databases name the same declared UNIQUE differently); every other violation surfaces the honest typed `retained_asset_refused` refusal. Zero fallout.

**One incident, honestly reported and healed:** my first live-probe script used a `DiscoverRunner`-shaped runner that half-migrated the shared test DB — the sandbox skill's own trouble table documents this exact signature (P131). Healed per the documented remedy: drop/recreate the test DB, full schema reload, framework migrate. Two in-step gate repairs also landed: the api-guide sweep-note row's head window widened 4000→5000 (the P218/P219 register rows grew the header past the old window) and the bump script's unused import.

**Final matrix:** pytest **3821/3821** · vitest **1314/1314** · e2e:full **86/86** · ruff 0 · corpus gates green · no schema rung (v1.2.65, census 42/141) · badge now 5,222 across all corpus surfaces.

**Docs + artifacts:** CHANGELOG 3.99.52 · API guide 3.99.26 register row · [P219 remediation plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-15_P219.md) with execution record · [session_443.md](/home/z/my-project/ledgersg/docs/session_443.md) · worklog · sandbox-skill P219 notes (including the dual-constraint-name lesson) · poster re-aimed · screenshot set 2648–2655 all pixel-verified · `.env.example` sweep zero-drift.

**The standing register going forward:** the next wave's material is the P216 register's schema rungs (F7 supersession, payment reconciliation, F8 public route, IGDS evidence, UEN entity-claim + the LSG-L02 EXECUTE-hygiene row) — there are no more actionable code-level residuals in the four audit reports.
