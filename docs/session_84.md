仓库已克隆到 `main` 分支。让我先建立任务计划，然后阅读核心文档。
Now let me read the core documentation. These files are large, so I'll read them strategically.
Now let me read the recent session logs and remediation documents.
Session 81 was added by a later commit — it's the user's own narrative of the P40 session. Now let me read the P40 plan and report.
I now have a solid understanding of the project state (post-P40). Let me update my todo and set up the environment — first checking the existing PG data and the setup scripts.
PG 数据在沙箱回收后得以保留，并带有已知的过期 `postmaster.pid`。让我阅读一下恢复文档和技能。
Now let me check the DEPLOYMENT.md recovery section and recover PostgreSQL.
The DEPLOYMENT.md §3 recovery path is documented for this exact scenario. Let me recover PostgreSQL.
The postgres role queries prompted for a password. Let me use the socket (trust auth) or set the password.
The domain table count is 38 — P40 documented 37. Let me investigate this discrepancy.
PG recovered with roles, databases, and schema intact (38 domain + 7 public tables — the surviving data dir from the P40 session). Now let me verify TCP auth and check the Redis setup.
PG is fully recovered. Now let me start Redis and provision the backend environment.
Redis is up (PONG on both loopbacks). Now provisioning the backend venv and web node_modules.
Playwright chromium is present. Now let me set up the backend `.env` and verify the Django check.
Backend check green (only the documented W001). Now running the backend baseline suite.
Backend baseline exact: **1166P/0F/5S** — matches the documented P40 state. Now the web static gates.
All static gates green. Now let me start the dev stack — checking the documented startup conventions first.
Now let me start the dev stack — both backends and the web dev server.
The backend process died — background processes don't survive between tool calls in this sandbox. Let me check the repo's daemonize conventions that previous sessions used.
The repo ships `scripts/daemonize.py` for exactly this. Let me start the stack with it.
Substrate verified (79 ledger lines, 13 approved invoices). Now running the live baseline gates — starting with the RLS smoke.
Playwright needs its matching browser build. Installing it.
Mobile-nav audit: **17/17** (the fiftieth settlement). Now the dedicated Tailwind v4 `translate` probe.
Let me check how the existing audit script logs in and adapt my probe.
**TRANSLATE PROBE PASS** — the slide interpolates mid-flight, `transitionProperty "transform, translate, visibility"`. No Tailwind v4 bug. Now the full live e2e suite.
e2e: **45/45**. Completing the baseline matrix — ruff, lint-mechanical, build + prod-CSP.
The complete baseline matrix reproduces the documented P40 state exactly. Now the audit phase — starting with the P40 slice (the recent changes).
The P40 slice is well-formed. Let me examine the current detail page state and sweep for sibling findings — starting with the Due-date header on credit notes.
The header renders "Due {date}" unconditionally. Let me check how the PDF (the P37 gold standard) guards it for credit notes.
The Due-date rendering is consistent between web and PDF (both show it; P40 settled NULL as unreachable). Now let me sweep the registered deferred candidates — starting with the quote detail's converted-invoice link.
A 500 on the documents list with `type=QUOTE` — potential finding. Let me investigate.
My probe used a wrong enum value — let me check the actual document type enum values.
No quotes in the substrate. Let me check the convert flow and create one to probe the quote detail live.
The quote→invoice link is persisted at convert. Let me now live-probe the quote detail candidate and sweep other surfaces in the browser.
No quotes in the substrate. Let me create one via the API, convert it, then probe the quote detail page live.
The quote detail response carries the converted-invoice reference. Now let me live-probe the quote detail web page.
Confirmed live — the quote detail has no converted-invoice link (only nav/CTA links). Let me now sweep the detail client for other type-dependent copy.
Let me check `canRecordPayment` and whether "Record Payment" renders on credit notes.
The backend `allocate()` doesn't gate on document type — that's the P8-registered allocation-model decision. But let me check what the FE banking receive-payment form does with a credit-note document prefill.
Let me check what the receive-payment form submits with the prefilled allocation — and live-test the Record Payment flow on a credit note.
The prefilled allocation submits invisibly. Let me live-probe the Record Payment flow from the credit-note detail page.
The hazard is confirmed live: the Record Payment CTA renders on credit notes and the prefill submits invisibly (the allocation list shows only invoices). Let me review the remaining P40 hunks and check the loading-state copy on quotes.
The type-filter implementation is solid. Let me now prove the backend accepts a CN allocation (executed evidence), then clean up.
Executed proof complete — the backend accepts the CN allocation (201), the CN wrongly flips to PAID while the original invoice stays un-netted, and the cleanup void restored the substrate exactly. Let me verify one more P40 area (the void reason message) and then compile findings.
Let me check the page metadata and other noun costumes in the same file, plus the org-guard line.
The audit findings are complete. Let me check the skills catalog for plan references, then write the P41 remediation plan.
Before writing the plan, let me validate the fix design against the existing specs (controls that must stay green).
All fix designs are validated against the codebase. Now writing the P41 remediation plan.
Plan saved. Now updating todos and starting Phase 1 — the RED spec (mirroring the P40 spec's harness conventions).
I have the harness conventions. Writing the P41 RED spec.
RED run: 4 failed / 12 passed — the exact designed classification. Let me verify each failure is for the right reason.
**RED confirmed** — 4 gates fail for exactly the right reasons, 12 controls green. Now Phase 2 — GREEN, the fixes.
Now the badge render — updating the stale comment and adding the converted badge to the header meta area.
Running the P41 spec — expecting GREEN.
GREEN — 16/16. Now the e2e additions. Let me check the self-stocking precedent first.
Now writing the e2e additions — the self-stocked converted-link journey and the credit-notes Record-Payment assertion.
Let me fix the quote-number extraction logic (wait for the QT heading first).
Now the additive assertion in the credit-notes journey.
Running tsc, then the two changed e2e specs against the live stack.
All 4 e2e green including the new P41 journey. Now Phase 3 — the full gate matrix.
e2e: **46/46**. Completing the remaining gates.
Full matrix green. Now the live contract re-verification.
Two of three verified. Let me find an outstanding invoice via the API for check (3).
All three live contracts verified. Now the `.env.example` truth sweep and the screenshots.
`.env.example`s truthful. Now the screenshots — following the session-79 capture conventions.
Now writing the session-82 capture script following the same conventions.
The 285 selector failed — let me check the Record Payment element's actual shape.
The Link has no aria-label — the accessible name is the inner text. Fixing the selectors.
Shot 284 duplicates 281's pixels (same CN detail surface). Replacing it with the dashboard per the plan's standing set.
All 8 captures OK. Now the pixel-verification script.
All pixel-verified. Now Phase 4 — the docs truth pass. Starting with the README.
README done. Now CLAUDE.md.
Now AGENTS.md — the header gate row and the P41 lesson.
Now the SKILL, PAD, DEPLOYMENT and ci.yml count updates.
Now the API guide review pass — validating its documented surfaces against the codebase.
The guide is well-aligned. Adding the P41 "no contract change" note per the guide's own convention.
The guide already documents the quote variant. Now the P41 report.
Now the session log and worklog entry.
All docs written. Now the final change-set review and placeholder scan before committing.
The change set is clean. Let me review the final code diff and do a last sanity run.
All green, 26 files staged. Now the three commits following the repo convention.
All 3 commits made, tree clean. Now the SSH wrapper push — reading the instructions first.
I have the runbook. Let me check the existing shim infrastructure and paramiko.
The shim and paramiko are ready. Materializing the operator key (never inside the repo).
Dry-run clean (`ec9c9e8f..02dafef8` fast-forward). Now the real push.
Push verified at `02dafef8` — remote `main` == local HEAD, tree clean, key shredded. Following the repo's post-push convention (the session_80 pattern), let me write the post-push narration log and push it.
The commit landed but the push timed out. Let me check whether it actually completed on the remote.
The push completed — remote `main` is at `87b5c467` == local HEAD (the timeout only killed the wrapper's tail). Cleaning up and syncing.
Everything is delivered and pushed. Finalizing the task list.
The **P41 sprint is delivered and pushed to `main`** — remote verified at `87b5c467`, working tree clean, operator key shredded.

## What shipped

**Environment** — PG 17 recovered via the documented §3 path (data survived the recycle; stale PID removed, WAL recovery, 0 data loss), Redis on both loopbacks, full stack daemonized, demo substrate re-bootstrapped + a new QT-00001 → INV-00031 audit fixture.

**Mobile-nav verdict (the named focus)** — **no TailwindCSS v4 bug**: 17/17 at the fiftieth and fifty-first settlements + the dedicated `translate` probe PASS both times (the slide interpolates mid-flight through `transitionProperty "transform, translate, visibility"`).

**The audit** (P40 slice verified clean; the fresh findings are the sibling affordances P40's widening exposed):
- **H1** — Record Payment CTA rendered on credit notes while the receive-payment form's allocation list shows only invoices: the CN prefill rode the submit *invisible*. Executed proof: the payment 201'd, CN-00001 flipped APPROVED→PAID while INV-00001 stayed un-netted. Fixed: the CTA is retired from credit notes (invoice path byte-identical); the backend model decision stays registered.
- **M2** — the quote detail's converted-invoice link (the P40 register's own deferred candidate): the linked **"Invoice INV-00031"** badge now navigates to the converted invoice.
- **L1** — the quote variant's noun costumes ("Loading quote…" / "…its quotes.").

**Gates** — backend 1166P/0F/5S (unchanged, FE-only sprint) · vitest 710→**726** · e2e 45→**46** · tsc 0 · eslint 0E/0W · ruff 148/73 · npm audit 0 · build + prod-CSP 5/5. All TDD: 4 RED gates + 12 controls → GREEN. 8 pixel-verified screenshots (280-287), `.env.example`s verified truthful, complete docs truth pass (README badge 1938, CLAUDE 2.42.0, AGENTS +2 lessons, API guide reviewed — no contract change).

Key files: [P41 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-11-29_P41.md) · [P41 report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-11-29_P41_REPORT.md) · [session log](/home/z/my-project/ledgersg/docs/session_82.md)

**Suggested next**: the credit-note creation UI (the registered product decision), the allocation-model decision (now the sole owner of the backend type question), or the standing register (UP batch, BR-CO-11/12/18).
