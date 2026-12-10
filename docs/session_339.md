The standing prompt now references `docs/session_337.md` — the owner has committed a new session record, so this cycle is **P164**. Refreshing the workspace:
The pull brought `docs/session_337.md` — the owner's new record over my pushed P163 (`25a17fcf`). This cycle is **P164**. Reading it completely:
`session_337.md` is the owner's saved copy of my P163 record — this cycle is **P164**, the next iteration. The P163 forward register names the next rows: the **serializers slice** (invoicing 7 · journal 6) + `core/views/auth.py` 14 (its own sprint — the MFA surface's blast radius). Environment check + baselines first:
**Environment fully survived** — PG, Redis, both servers, census 39/129. Launching the full baselines in the background + scoping the P164 slice:
The census confirms the register's rows exactly: **auth.py 14** (its own sprint — the MFA surface), and the **serializers slice**: invoicing 7 · journal 6 · gst 4 · organisation 5 = 22. Scoping the serializers' classes at source:
85 raw classes across the four files. The dominant family is **generic-Serializer type-args** (25 `Serializer` + 19 `ModelSerializer` = 44 of 85) — this is a genuinely mechanical pass: the DRF serializers need their generic parameter, e.g. `ModelSerializer[InvoiceDocument]` or the outbound-claim shape. Reading the def sites + a sample of each family to size the honest work:
Mobile-nav **17/17 (verdict #128: NO TailwindCSS v4 bug)** + ruff clean. While the suites finish, validating the plan's key claim at a real site — what parameter DRF's `Serializer`/`ModelSerializer` generics actually take (the 44-class mechanical family):
**The key discovery**: mypy (via `djangorestframework-stubs`) sees `Serializer[T]` — a single `_IN` (instance-type) parameter. So the mechanical fix is `class ContactListSerializer(serializers.ModelSerializer[Contact])`. But there's a **live warning to fix first**: the pyproject has unused override sections (`apps.gst.tasks`, `apps.peppol.tasks`, `debug_toolbar`, `lxml`, `weasyprint`) — the P163 additions made some prior sections redundant. That's a config smell to fix in this sprint. Now checking the stubs' expected `ModelSerializer` parameter:
The "unused sections" warning was an artifact of my `-c` one-liner probes (they only analyze the string, so those modules never match) — the full ratchet run uses every section. No pyproject work needed. Now checking the codebase's own established convention for typed serializers (files that are already mypy-clean):
**The convention already exists**: `ModelSerializer[TheModel]` + `Serializer[dict[str, Any]]` — established in the core serializers (the auth + organisation files' typed classes). The mechanical pass is fully validated. Checking the pytest baseline, then writing the plan:
**Full baseline matrix reproduced exactly**: pytest **2931** first-run clean · vitest **1075/1075** (138 files) · mobile-nav **17/17 (verdict #128)** · ruff 0 both gates. Writing the P164 plan:
The plan is saved. Executing **Leg A** (invoicing/serializers.py) — the type-arg pass via AST (exact, position-aware — the P162 lesson about regex fragility):
All 14 heads parameterized (the 6 Meta'd ModelSerializers got their models; the 8 plain Serializers got `dict[str, Any]`; the 2 without Meta would have failed the assert — checking the result):
**Leg A: invoicing/serializers mypy-0.** Running the invoicing suite, then Legs B+C+D (same mechanical pass):
**566/566 green.** Now Legs B+C+D — the same AST pass on the three files:
**The root cause found**: `OrganisationSettingsSerializer` is now `Serializer[dict[str, Any]]`, so `self.instance` is typed `dict[str, Any] | None` — but at runtime the view passes an **Organisation instance**. The honest generic parameter for this class is `Organisation` (the instance type), not `dict[str, Any]`:
Confirmed — the view passes `org`. Fixing the generic parameter (and checking the same trap in the other two files):
**Leg D (organisation): mypy-0.** Now Leg B (journal) + Leg C (gst) — the remaining sites:
**Leg B (journal): mypy-0.** Now Leg C (gst):
**All four legs mypy-0.** The family suites + the full count:
**583/583 family-green · normalized 327 → 304.** But the raw count 1260 vs 440 — the count is a `common`-inclusion artifact (my `apps common` probe widened the path set; the ratchet's own basis is `apps` only). Verifying against the ratchet's exact invocation:
**The ratchet's honest verdict: raw 440 → 353** (the `1260` was my widened probe including `common/` — the ratchet itself pins `apps` only). Re-pinning at 353:
**Ratchet re-pinned: raw 353 · normalized 304** (the −87 shrink). Now the full verification matrix — launching everything in the background + the mobile-nav verdict:
**mobile-nav 17/17 (verdict #129: NO TailwindCSS v4 bug) · tsc 0.** While the suites run — the remaining gates (rls_smoke, translate, env sweep, corpus/census/Docker) + the docs batch:
**rls_smoke 13/13 · translate PASS · env sweep zero drift.** Now the corpus + census + Docker gates, and the docs batch while the suites finish:
**All 38 gates green.** Now the docs batch (CHANGELOG, DEPLOYMENT, skill §8) while the suites finish:
Now session_338.md + the screenshots while the suites finish:
**All 9 screenshots verified** (md5-unique, non-blank). The pytest is still mid-run — waiting for it + the vitest, then the e2e:
**pytest 2931/2931 first-run clean · vitest 1075/1075.** Now the e2e:full (the last gate), launched in the background while I check the poster's P163-alignment:
The poster still carries the P162 figures — this cycle's standing ask is to align it to the P163/P164 truth. The headline figures (2931/1075/86/4092, census) are unchanged; the sprint-level claims need the update (P162 → P164, the ratchet line 534/412 → 353/304, the plan links, the dates):
The head comment doesn't carry the P162 sprint line (my memory drifted). Applying the edits with the correct anchors:
That residue is the intentional range line ("P162-P164"). The poster is fully P164-aligned. Verifying the claims mechanically + the mobile render:
**The poster: 9/9 claims PASS, zero overflow at 375px.** Waiting for the e2e to finish (the last gate):
**e2e:full 86/86 — the complete matrix is green.** Final steps: the `.env.example` confirm, the commit, the push:
The change-set is clean: 4 serializer files + 6 docs + the baseline + the plan + 9 screenshots + the AST script. Committing and pushing:
**Committed: `a7f96333`, tree clean.** Now the SSH wrapper push — key staging, dry-run, real push, shred, verify:
The file is missing the END marker — the heredoc consumed it (`AQI=` ended the base64 but the final `-----END...` line never landed). Checking the key's real last line and rewriting the file completely:
**Dry-run OK** (7 lines, both markers — the wrapper shredded its temp copy as designed). Now the real push:
The P164 sprint is complete and pushed. Full summary:

## P164 delivered — commit `a7f96333` pushed to `main` (remote verified)

**The third dedicated typing sprint** — the P163 forward register's row 1: the serializers slice. The pull brought the owner's session-337 record (their saved copy of my P163 log); the environment survived intact (census 39/129), and the baseline matrix reproduced exactly (pytest 2931 first-run, vitest 1075/1075, mobile-nav verdict #128, ruff 0, tsc 0).

**The sprint.** The four files' 22 normalized classes (85 raw) were dominated by one mechanical family — the generic-Serializer parameters (44 raw). The convention was verified **live at planning time**: `djangorestframework-stubs` sees `Serializer[_IN]` / `ModelSerializer[_MT]`, and the core serializers already carry the parameterized heads. A saved AST script (`scripts/serializer_typeargs_p164.py`) parameterized all 44 class heads exactly (the P162 lesson: AST, never regex): invoicing 14 · journal 6 · gst 14 · organisation 10.

**The per-site tails:** `_masked_or_true` typed at its def (one signature killing the 5-site call chain — the P102/M-03 PII read rule), the DRF validate contracts, the **honest money defaults** (journal's `DecimalField(default=0)` → `Decimal("0")` — the int was the lie), the tax-point getter's honest `date | None`, `get_source_document`'s honest `dict | None`, and both `validate_base_currency` sites (the count-2 catch).

**The live find — the instance-param trap:** the mechanical pass gave `OrganisationSettingsSerializer` `Serializer[dict[str, Any]]`, which typed `self.instance` as a dict — but the view passes an Organisation *instance*. `_IN` is the instance type DRF wraps, not the attrs shape; the honest `Serializer[Organisation]` resolved the instance-merged GST reads cleanly.

**The shrink, both bases:** raw **440 → 353** (re-pinned, `RATCHET OK`) and normalized **327 → 304**. (A widened probe reading 1260 was diagnosed as the ratchet's `apps`-only basis — documented so it can't be mistaken for a regression.)

**The poster** was aligned to the P164 truth (the sprint-range line: raw 823→353 / normalized 486→304; the plan links; the ratchet terminal line) — 9/9 mechanical claims PASS, zero overflow at 375px.

**Verification matrix (all green):** pytest **2931/2931** first-run clean (family suites first: 566/566, 583/583) · vitest **1075/1075** · e2e:full **86/86** · tsc/eslint 0 · ruff 0 both gates · rls_smoke 13/13 · translate PASS · env sweep zero drift · mobile-nav **17/17 (verdict #129: NO TailwindCSS v4 bug)** · corpus + census + Docker gates 38/38 (badge 4092 unchanged). The API surface is unchanged (the guide stays 3.92.0).

**Deliverables**: the plan ([REMEDIATION_PLAN_2026-12-15_P164.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-15_P164.md)) · CHANGELOG 3.97.0 · DEPLOYMENT §16 row (no schema change — v1.2.44 holds) · the skill §8 line (both bases + the lessons) · worklog + [session_338.md](/home/z/my-project/ledgersg/docs/session_338.md) · 9 screenshots (1790–1798, md5-unique) · `.env.example` verified (zero drift).

**The push**: dry-run confirmed (after fixing a heredoc that clipped the key's END marker), the wrapper synced `origin/main` → `a7f9633` and the remote ref matches local HEAD exactly; the key is shredded. The forward register's next rows: **core/views/auth.py 14** (its own sprint — the MFA surface's blast radius), the core/views tail, and the test-file remainder.
