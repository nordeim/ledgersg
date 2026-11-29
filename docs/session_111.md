I'll start by setting up a comprehensive plan for this large task, then work through it systematically.
Repo cloned successfully. Now let me get an overview of the structure and verify the key docs exist.
Naming convention confirmed (latest is P50). Now let me examine the codebase structure, then review the key documents.
Now let me review the key documents. Starting with the session logs and most recent state docs (all small):
Session 104-107 reviewed — this is the P50 sprint cycle (delivered and pushed). The repo follows a rigorous sprint convention: environment restore → baseline gates → audit → TDD RED probe → remediation plan → GREEN implementation → full matrix → screenshots → docs truth pass → 3 commits → SSH-wrapper push. My cycle will be **P51 (session 108)**. Now the P50 plan/report:
Now the core docs. These are large with "current truth" headers — I'll read the key sections:
Now let me review the deployment guide (critical for environment setup) and the PG setup script:
I now have the deployment path. Let me check what survived in this sandbox and start the environment rebuild (the long pole):
Fully reset sandbox — nothing survived except the Playwright 1200 cache (the pinned 1.58.2 needs 1208). This is the complete fresh-install path (§1→§11). Let me start the PG install in the background while I read the remaining docs:
The repo skills exist. Let me read the key skill files and the Tailwind validation report (mobile nav is a named focus):
PG install completed. Let me verify and set up the LedgerSG databases:
PG ready. Now create the LedgerSG roles/databases and load the schema:
Schema loaded (30 tables + 47 money columns — exact). Now start the long installs (venv + npm) in the background and set up Redis:
Redis is up. While installs run, let me set up the .env files and continue doc review:
Now the Tailwind v4 validation report and mobile-nav audit script (the named focus areas):
The Tailwind v4 trap log is clear (trap 4: space-y selector rewrite on the mobile nav is the classic hazard). Let me examine the mobile nav component and audit script:
The mobile nav is well-hardened (trap-4 clean, `translate` in the transition list per P23/FE-M1). Let me review the audit scripts:
npm install done. Let me check venv progress and install Playwright chromium:
While Playwright installs, let me review the vitest and playwright configs (a named task):
Both test configs are in place and mature. Now let me examine the audit targets — the P50-registered residual INFO-50-1 (the p11 helper's `postedInv` predicate) is the natural P51 focus. Let me find it:
The venv is installed. INFO-50-1 is clearly visible (line 145-150: the `postedInv` predicate checks only the `amount_paid` dimension, not the credited dimension). Let me verify the backend boots:
Backend check green (the 1 known W001). Let me check the daemonize script and start the stack:
Both backends healthy. The :8001 instance needs the RLS runtime role env override per §12.3 — let me check and fix:
Full stack is up. Now bootstrap the demo substrate on the fresh dev DB (the §9 one-command path):
Bootstrap clean. Now assert the substrate (§11 one-liner) and start the baseline backend suite in the background:
While pytest runs, let me start vitest and tsc in the background too:
tsc clean. Now the audit phase — let me examine the backend cap formula and the credit-notes e2e journey (the INFO-50-1 audit):
The backend cap counts **non-VOID CNs (including DRAFT)** against the original — the p11 predicate ignores this entirely. Let me check the credit-notes journey's DRAFT CN row (the reachability source):
Key finding: the backend cap counts **non-VOID (incl. DRAFT) CNs**, while the p11 helper's `postedInv` predicate ignores the credited dimension. Also the helper's unfiltered documents query fetches only the default page. Let me check the default page size:
Backend baseline: **1199P/0F/5S — exact P50 reproduction**. Let me check the documents list pagination:
Pagination is additive (no `limit` = full set) — so the helper's unfiltered query is safe. The INFO-50-1 credited-dimension gap is the confirmed finding. Let me continue the baseline gates:
rls 13/13, audit 0. The lint-mechanical needs the venv ruff on PATH:
Now the mobile-nav audit + translate probe (the session's named focus):
**Mobile nav: 17/17 PASS + translate probe PASS — no Tailwind v4 bug** (the seventieth settlement). Now the live e2e suite in the background:
While the suites run, let me study the p50 probe conventions for my P51 RED artifact:
Now let me audit the recent P50 changes in full — the remediated bootstrap script:
Vitest **779/779 (92 files)** — exact. Let me audit the banking spec's helper for the same credited-dimension class:
The banking helper is self-sufficient (fresh unique invoices — no cap exposure). The p11 helper is the one surface with the credited-dimension gap. Let me fully re-audit the P50 bootstrap script (the recent change):
The bootstrap is sound. Let me verify the list serializer carries `related_document_id` (needed for the P51 fix design):
List rows carry all fields the fix needs. Let me check e2e progress and read the rest of the p11 spec:
The p11 helper's F5 creation reads `createdBody.data[0]?.id` — but P50/M6 established the creation response is the LIST envelope `{message, count, results[]}`. Let me verify the actual shape:
Two audit findings confirmed — both in the p11 e2e helper:
1. **M1 (INFO-50-1)**: `postedInv` predicate ignores the credited dimension (non-VOID CNs) → 400 on credited-out substrates
2. **M2 (P50/M6's exact mask class)**: the F5 return-creation reads `.data[0]` but the response carries `.results[]` (P21/BE-M6 envelope) → TypeError crash on any fresh-DB helper run, masked today only because the bootstrap pre-creates the return

Let me check the e2e baseline and run the remaining gates:
Now let me write the P51 RED probe (the TDD artifact, following the p50 probe convention):
**e2e 48/48 baseline** — exact reproduction. Now the standing probes + coverage + build gates:
All probes PASS. Now the coverage ratchet + build + CSP gates (background), then the RED execution:
While the heavy gates run, let me sweep the docs for residual drift (the P51 doc class):
README current. Let me check the heavy gates status, then run the RED probe:
The coverage run is still going. Let me check the session-log commit convention while waiting:
Current SGT date is 2026-11-30 (same label as P50 — the plan will be `REMEDIATION_PLAN_2026-11-30_P51.md`, sprint session 108). Let me wait for the heavy gates, then execute RED:
**Full baseline matrix green — every gate an exact P50 reproduction.** Now the TDD RED execution:
**RED EXECUTED — 2/2 scenarios broken on the base tree for exactly the predicted reasons:**
- **S1**: exit 1, 0 APPROVED CNs — the helper's CN make() hit the cumulative-cap 400 on the credited-out invoice
- **S2**: exit 1 — the exact predicted `TypeError: Cannot read properties of undefined (reading '0')` at `createdBody.data[0]`

Now the remediation plan:
Plan saved. Now the GREEN implementation — the two edits to the p11 helper:
Both edits applied. Verify typecheck and run the GREEN probe:
`returnId` is inferred as `string` — my optional-chain widened it. Fix with the loud convention (assert then non-null, matching the e2e style):
Now the GREEN gate — the probe re-run on the remediated helper:
**PROBE PASS — 2/2 GREEN.** The TDD cycle is complete. Now the full gate matrix on the remediated tree — e2e:full first:
While those run, let me review the session-104 capture script conventions for my screenshots:
Now let me write the session-108 capture script (360-367):
Now the pixel-verification script:
While the suites run, let me locate the docs sections to update (README milestone + Overall row):
While suites run, let me start the docs truth pass — README first:
Now CLAUDE.md — version bump + status block:
The huge single-line status block is brittle to Edit (the session logs' own lesson). Let me use a line-based patch script instead:
CLAUDE.md patched. Now AGENTS.md — let me examine the header and lesson sites:
The lessons sections are newest-first. Let me extend the patch script for AGENTS.md:
CLAUDE.md was already patched — make the script idempotent:
Let me verify the E2E bullet edit didn't mangle the flow:
The insertion duplicated the original line. Let me fix the bullet cleanly:
Both suites finished. Let me check results and fix the bullet via Python:
**e2e shows 47 passed, not 48!** Let me investigate the failure:
The failure is in the quotes journey's receive-dialog prefill (a 15s timeout — the run took 5.1m vs the 3.7m baseline because vitest was running concurrently, hammering the CPU). My diff touches only `p11.spec.ts` — the quotes spec has its own helpers. Let me re-run the full suite cleanly with no concurrent load:
Same failure on a clean run — reproducible, not contention. Let me read the failing quotes spec to understand the dependency:
The failing assertion needs an INV row in the marker contact's open-documents list. Let me inspect the live state of the marker contact's invoices:
**INV-00022 is PAID** (due 0.00) — the receive dialog's outstanding-invoices list shows nothing for the marker contact. Something paid it between the baseline and green runs. Let me find what:
Let me find which payment settled INV-00022:
RCP-00006 (05:16, during the first green run) carries a **full allocation against INV-00022** — that's what flipped it PAID. Let me read the middle of the failing test to understand which flow allocates:
Let me compare the two failure sites precisely:
Let me examine run 1's actual failing assertion in detail:
Run 1 also failed at 355 — yet the payment that PAID INV-00022 was created mid-test. Let me check the audit trail to find the payment's source:
The payment has the P44 test's exact signature but WITH an allocation riding the submit. Let me check run 1's log for how many failures and their order:
Let me check the backend access log for the payment creation request at 05:16:00:
The payment WAS created by a Playwright browser mid-test. Let me see the request sequence right before it:
The payment was submitted by the test itself at 05:16:00 — so line 355 must have PASSED in run 1. Let me find run 1's actual failure site precisely:
Let me trace test 43's own requests in the backend log (the quote-detail fetch precedes the deep link):
The payment flow at 05:15:58 was a browser deep-link submit in the demo org. Let me pin down what run was live then:
A third scratch org appeared right after the probe finished — that's the e2e:full startup. Let me check what `test:e2e:full` actually runs:
The third org pattern suggests the p10 spec's own registration flow. Let me verify:
Let me anchor run 1's actual start time via the auth spec's 401 login:
The banking spec's helper uses `contacts.results[0]` — and the marker contact "E2E-P41-CONVERTED" sorts first alphabetically! Let me read the banking settle test:
All evidence points to the banking settle test clicking INV-00022's row. Let me verify whether the banking helper created its own invoice in run 1:
**ROOT CAUSE FOUND (a real latent defect, exposed by my 2-run methodology — not a regression from the p11 fix):**

1. The **banking settle test's row picker** clicks the FIRST /Approved/ row in the invoices list. INV-00022 (the quotes journey's converted marker invoice, issue_date **2026-11-30 SGT-stamped** by the convert flow) sorts ABOVE the banking helper's own fresh invoice (issue_date **2026-11-29 UTC-stamped**). On the SECOND suite run against the same substrate, banking settles INV-00022 → PAID.
2. The **quotes P44 block** then fails: the marker contact's only invoice is PAID, so the receive dialog shows no INV row (line 355).

Single-run verification (P49/P50's cold-start gate) could never see this — the same class as the P46 marker-reuse finding. This is **M3: the run-stability class**. Let me fix both seams — first the banking helper returns its own invoice:
Now pin the settle test's row to its own invoice via the list's search (the P40 precedent):
Also pin the settlement assertion to the own invoice:
Now the quotes journey's marker-substrate self-healing (the no-outstanding case):
Both M3 fixes in. Typecheck, then run e2e:full **twice consecutively** — the current substrate (INV-00022 PAID) is the exact broken state M3 must recover from:
Clean. Now the M3 GREEN gate — e2e:full run 1 (on the exact broken state), then run 2 (run-stability proof):
**Run 1: 48/48 — the broken substrate recovered.** Now run 2 (the consecutive run-stability proof):
**Two consecutive 48/48 runs — M3 proven.** Now re-run the P51 probe and check the P46 probe (the quotes journey changed):
Both probes PASS. Now update the plan to reflect M3 (the mid-sprint finding, the P50 precedent):
Now add the M3 finding to §1 and update the register/acceptance:
Plan updated. Now the remaining matrix — backend suite in background, live gates in sequence:
**Full matrix green on the remediated tree.** Now the screenshots (360-367):
All pixel-verified. Now the remaining docs — ledgersg_SKILL.md first:
Now the PAD:
Now DEPLOYMENT.md:
Now the API CLI Usage Guide (validate + addendum, no version bump):
Now check ci.yml and write the worklog entry:
Now the worklog entry (prepended per convention):
Now the P51 report:
Now the session_108 polished log:
Now the final pre-commit verification — intended-files check:
The file set is right — except `scripts/p51_patch.py` (a workspace tool, the P50 convention keeps those OUT of the repo). Let me also check the root `.env.example` (the user asked for a working one matching the codebase):
The root `.env.example` is a tracked, accurate index. Let me verify its web section and add the P51 verification note so it's included in the commit:
Now verify file modes (the P49 chmod lesson) and make the three commits:
All modes 644. Now the three commits (the repo convention):
Three commits made, tree clean. Now the push — let me read the SSH wrapper instructions:
The wrapper procedure is clear. Let me set up the push infrastructure (paramiko + shim):
Key verified. Now the dry-run (with the `--remote` override — the P48 lesson):
Dry-run clean — fast-forward `bbf66530..029fd65a` ready. The real push:
**Push verified** — remote main @ `029fd65a` == local HEAD. Now shred the operator key:
Push complete and clean. Now the post-push raw logs (session_109/110, the convention):
The key was shredded after the first push — re-materialize for the final log push:
Everything is complete and verified. Final todo update:
**P51 sprint (session 108) delivered and pushed to `main`** — remote verified at `ee3e41d3` == local HEAD, tree clean, all keys shredded.

## What was done

**Workspace & environment** — the sandbox was fully reset, so I re-cloned `nordeim/ledgersg` at `bbf66530` (P50 delivered) and walked the **complete fresh-install path live from zero**: rootless PG 17 via `docs/setup_pg_z.sh` + the rootless-postgresql skill, the `ledgersg` role + both databases + the v1.2.2 schema (30 tables / 47 money columns, exact), Redis, venv, node_modules, Playwright 1208, the daemonized stack (:8000, :8001 as `ledgersg_app`, :3000), and the §9 bootstrap. **Every baseline gate reproduced exactly**: 1199P/5S · 779/779 (92 files) · 48/48 e2e · 17/17 mobile-nav · 13/13 RLS · ruff 148/73 · CSP 5/5 · all probes PASS.

**The audit found 3 defects (all execution-proven, all fixed via TDD RED→GREEN):**
1. **M1 (INFO-50-1, closed)** — the p11 e2e helper's invoice pick ignored the *credited* dimension of the P14/H-4 cap (DRAFT credit notes count): a fully-credited invoice passed the predicate and the CN creation died `400 Cumulative credit (1362.50) exceeds (1090.00)`.
2. **M2 (P50/M6's mask class)** — the helper's F5 return-creation read `data[0]` off the P21 list envelope → `TypeError` crash on any fresh-DB run (masked for 30 sprints by the bootstrap's pre-creation).
3. **M3 (caught mid-sprint by my two-run methodology)** — the banking settle test's "first outstanding row" picker settled the quotes journey's SGT-dated marker invoice on every *second* suite run (the convert flow stamps `timezone.localdate()`, one day ahead in the 16:00–24:00 UTC window), breaking the quotes journey in the same run. Fixed: the picker pinned to its own invoice + the quotes marker-substrate self-healing. **Proof: two consecutive full-suite runs, 48/48 both** — a gate this repo had never exercised.

**The verdicts you asked for:**
- **Mobile nav: working as expected, NO TailwindCSS v4 bug** — 17/17 + the `translate` probe PASS (the 70th/71st settlements); the v4 trap sites (space-y, standalone translate, shadow scale) all carry their standing gates.
- **Vitest + Playwright: in place and current** — 779 unit specs (92 files) + 48 e2e through `vitest.config.ts`/`playwright.config.ts`, all green, coverage ratchet green, now run-stable.
- **`.env.example`: zero drift** — every var verified read by source; the root index got the P51 re-verification note and is in the commit.

**Full matrix on the remediated tree** (zero production source files in the diff): 1199P · 779/779 · 48/48 × 2 · 17/17 · 13/13 · 5/5 · ruff 148/73 · audit 0 · all P46–P51 probes PASS.

## Key deliverables (all in the repo, pushed)

- [REMEDIATION_PLAN_2026-11-30_P51.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-11-30_P51.md) + [REPORT](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-11-30_P51_REPORT.md) · [session_108 log](/home/z/my-project/ledgersg/docs/session_108.md) (+ raw logs 109/110) · [worklog.md](/home/z/my-project/ledgersg/worklog.md)
- Screenshots 360–367 in `docs/screenshots/` (DOM-truth + pixel-verified), the new standing gate `scripts/p51-probe-e2e-helper-contracts.js`
- [DEPLOYMENT.md](/home/z/my-project/ledgersg/docs/DEPLOYMENT.md) — the fresh-host guide re-verified end-to-end on the fully-reset sandbox (the P51 revision + the two-run gate); [API_CLI_Usage_Guide.md](/home/z/my-project/ledgersg/API_CLI_Usage_Guide.md) validated live with the P51 Addendum (no contract change, no version bump); README/CLAUDE 2.52.0/AGENTS/SKILL 2.38.0/PAD 3.41.0/ci.yml rolled forward.

4 commits on `main` (code → screenshots → docs → session logs), pushed via the SSH wrapper with the `--remote` override; the wrapper's post-push verification confirmed the remote ref, and the operator key was shredded (3-pass overwrite) after each use.
