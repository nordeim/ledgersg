P88 sprint is confirmed complete (commit `0c24574b` pushed — members-management UI, corpus at pytest 1376 / vitest 831 / e2e 60 / badge 2267). The current message re-issues the sprint template with the review step pointing at P88's artifacts (session_196, P88 plan/report) plus session_197 — which doesn't exist yet. That means **this is the P89 sprint**. Let me set up the plan and verify state.
A new commit `649419af` came in via pull — it added `docs/session_197.md`. Let me read it immediately, since it defines what the current sprint state is.
session_197.md is the P88 sprint's user-committed transcript — P88 is fully done and pushed (`0c24574b` + transcript at `649419af`). **This session is the P89 sprint**; my session doc will be session_198.md. The P89 register: email-token invitations for unregistered users, SECURITY DEFINER read functions, the N+1 perf batch, and the standing F-13 remainder (third-rail).

Let me read the core docs and verify the environment fully.
Redis is up (+PONG). PG password auth failed — my extraction of the password may be off. Let me inspect the .env structure without printing the secret.
DB_USER is `ledgersg`, not `app`. Retrying with the right role:
The `ledgersg` role sees 7 tables in information_schema (privilege-filtered view) — 99 policies visible. The definitive check is the test suite itself. Let me quickly confirm superuser-level table count, then move to reading the core docs.
只有 7 张表 —— 相比预期的 24+ 核心表。让我调查一下。
Tables live in domain schemas (audit, banking, coa, core, gst, invoicing, journal) — the SQL-First design. Verifying counts:
PG is in the P88 state (99 RLS policies, domain schemas intact). All four services are alive. Environment verified — now the core docs review.
P88 artifacts fully internalized. Now the governing docs — CLAUDE.md header, AGENTS.md status block, worklog head:
Now I have the full P88 picture. Marking Phase 1/2 progress and digging into the P89 registered items — the email-token invitations, the SECURITY DEFINER functions, and the N+1 notes:
Now let me dig into the three P89 registered items in detail — SECURITY DEFINER origins, the N+1 notes from the P87 sweep, and the invitation surface design:
The N+1 notes are precisely located. Now let me understand the SECURITY DEFINER read-function item (F-07's long-term design) and study the three N+1 sites:
Found the payment-void recompute N+1 (per-document SUM). Now the dashboard cash-position and invoicing status counts:
All three N+1 sites verified in code. Now let me check F-07's exact design, the email backend convention, and whether any endpoint reads the audit log (the read-functions' motivating consumer):
No endpoint reads the audit log — the SECURITY DEFINER read functions stay honestly unmotivated (the repo's own P85-P88 doctrine). Now let me study the RLS schema for the membership tables to design the email-token invitation correctly:
现在让我研究一下 e2e 规范约定、注册接口，以及电子邮件发送约定，以进行邀请设计：
The claim-token needs a delivery channel the e2e can reach. Let me check how the dev servers log (daemonize convention) and the e2e/email test precedents:
The dev servers log to `/tmp/backend.log` (console EmailBackend → the e2e can read the real delivery channel). Now let me study the model conventions, the register surface, and the schema DDL discipline:
The conformance gate auto-picks-up every model — my new table must align. Now let me check the gate commands and kick off the baseline reproduction:
Kicking off the baseline pytest run in the background while I continue the audit:
While the suite runs, let me read the Tailwind v4 report and the skills catalog (the standing ask):
Now the skills catalog — the relevant skills for this sprint:
Let me check the P87/P88 endpoint tests' assertions to understand the blast radius of the envelope changes:
P87 tests assert key-level (not exact-envelope), so additive fields are safe. The `user_not_found` test becomes obsolete by design — its contract is replaced. Let me check pytest progress and read the corpus drift gate:
The background job was reaped between tool calls (the known host-class lesson — the runbook's daemonize doctrine). Let me relaunch pytest via the repo's double-fork daemonizer:
pytest 运行正常（PID 5698）。在它运行的同时，让我读完 `members-card` 的 handler 部分：
**Baseline pytest run 1: 1376 passed in 37.53s** — matches the P88 gate. Now the second stability run plus the web gates:
Vitest baseline: **831/831 (100 files)** ✓. Now the e2e:full run and pytest run 2 check:
mypy ratchet: **630/823 OK** ✓. Now the standing probes:
The claim flow must pass RLS on the auth surface — let me verify how the P87 accept works without org context:
The middleware skips auth-surface URLs (NULL org context). But the P87 accept UPDATE passes RLS — let me probe the actual RLS behavior live to understand it:
UPDATE succeeded under NULL context — let me see the LIVE policy and function definitions:
UPDATE passes despite NULL context — checking whether the app role has BYPASSRLS:
Key insight: the runtime DB user `ledgersg` is a superuser (RLS bypassed at runtime; the `ledgersg_app` role is the RLS-subject boundary — the F-07 documented limit). The claim flow's UPDATE works regardless. Let me check the e2e progress and the capture script convention:
The e2e is mid-run. I have the complete audit picture now — let me write the P89 remediation plan:
**基线 e2e:60/60 已完成** — 完整的 P88 基线矩阵已复现，零实时缺陷。现在开始执行 P89 计划，首先从 T1 开始（schema §20）。让我看看 schema 文件的末尾：
Now writing §20 — the email_invitation DDL:
§20 is in the schema. Now apply it to both live databases:
两个数据库都应用了 §20。现在来看 Django 模型 —— 让我先读取一下 UserOrganisation 模式模式：
Now T2 — RED-first. Let me check the P87 service test conventions:
Now writing the RED-first service contract tests:
Now the email template and the RED-first service test batch:
Now the RED-first service contract tests:
现在运行 RED 检查——服务模块尚不存在：
RED confirmed. Now implementing the service:
12/14 通过 —— fixture 名为 `mailoutbox`（而非 `django_mail_outbox`）。正在修复：
The link should carry the original-case email (a nicer prefill); fixing the service:
The template auto-escapes `&` in the plain-text email. Fixing with autoescape-off for the link:
**T2 GREEN — 14/14.** Now T3 — the endpoint tests (RED-first). Let me check the P87 endpoint test conventions:
RED confirmed (11 failed — routes don't exist). Now implementing the views, serializer, and URL wiring:
Adding the EmailInvitationSerializer:
Now the views — the dispatch, the envelope, the withdraw view, and the claim view:
Now appending the withdraw and claim views to members.py:
Now the URL wiring:
T3 GREEN — 13/13. Now replace the obsolete P87 `user_not_found` contract test:
Now T4 — the N+1 query-count gates (RED-first). Let me study the existing test fixtures for the three surfaces:
**RED confirmed with exact multiplication evidence (4 / 6 / 18 walks).** Now the three fixes:
Fix 2 — the dashboard cash-position:
Fix 3 — the DocumentSummaryView:
T4 GREEN — 3/3. Now the blast-radius re-runs:
All 120 blast-radius tests green (schema conformance picks up the new model cleanly). Now the frontend — T5 (api-client seams + hooks). First the api-client structure:
Now the RED vitest batch for the hooks. Let me read the existing test file tail to extend it:
Now appending the RED tests for the P89 hooks:
RED confirmed. Implementing the hooks:
T5 GREEN — 13/13. Now pin the endpoint rows in the api-client test:
Now T6 — the MembersCard. Reading its test file to extend:
Now the RED tests for the card's email-invitation surface:
RED confirmed. Let me make the date assertion deterministic, then implement the card:
Now implementing the MembersCard P89 changes:
Now the withdraw handler, the invitation rows in the table, and the withdraw dialog:
Now the withdraw dialog at the end of the card:
T6 GREEN — 16/16. Now T7 — the register page claim. Let me check next/navigation mock patterns:
RED confirmed. Now implementing the register page restructure:
T7 GREEN — 4/4. Now the full frontend gate check (tsc + eslint + full vitest):
TS 的 `in` 检查无法收窄 else 分支 —— 应使用显式的 type predicate 来替代：
The predicate insert never landed (the script aborted before writing). Adding it now:
The 6 failures are the pre-existing register-page tests — the restructure changed the surface. Let me adapt them:
Full vitest: **845/845 (101 files)**. Now restart the backend dev server (it predates the changes) and write the e2e spec:
The live dispatch works. Let me verify the email delivery landed in the log, then clean up the probe:
Live round-trip verified end-to-end. Now the e2e spec:
Now update the obsolete members.spec.ts test:
Two leftover "Emailed" rows from failed earlier runs — the substrate needs cleaning, and the assertion should be row-scoped. Let me clean the leftovers first:
Cleaned. Now fix the strict-mode assertions and re-run:
The console backend prints quoted-printable MIME (`=` → `=3D`, soft line breaks `=\n`). The token extractor must normalize:
The Python replacement failed on escaping. Using the Edit tool directly:
Something is eating `[m` in heredocs. Let me test and work around:
The shell itself eats `[m` in heredocs. Using the Edit tool instead (tool API, not shell):
The `[m` mangling happens in BOTH input and output transport. Let me verify the actual file bytes via a checksum-style probe:
The file is actually correct (display-only corruption). The quoted-printable fix is in place — re-running the e2e:
T8 GREEN — 3/3. Now the updated members.spec.ts:
All green. Now the full backend gate — pytest ×2:
The ratchet gate passes (634 ≤ 823) but grew by 4 — the repo discipline is zero net growth. Let me find the new findings and fix them:
The fix at source: annotate `TenantModel.save` (the untyped override makes every `.save()` call untyped) plus the missing return type:
**mypy ratchet: 597/823 — a SHRINK of 33** (the `save` annotation at source removed untyped-call findings tree-wide). Now ruff + the full e2e:
596/823 — even better. Now the full e2e:full run:
While e2e runs, the corpus bump. Updating the manifest first:
Corpus gate 4/4. Now the `.env.example` update with the new keys:
While e2e finishes, the docs batch. First the governing headers:
Writing the CLAUDE.md header update:
Now the PAD header and the SKILL project_state:
Now the AGENTS.md P89 status block:
While e2e continues, the API guide update:
Now DEPLOYMENT.md — the schema step and the §16 revision:
62/63 — the revoked-token spec failed only in the full run. Investigating:
Standalone passes — the full-run failure is order-dependent. Checking the register rate limit (the full run registers many users):
The `find((i) => i.id)` in my test grabs the FIRST pending invitation — not necessarily the right one. Checking the substrate and fixing the test:
The error-context artifact has the page snapshot — reading it:
The register itself may have failed in the full run. Counting register calls in the dev log:
Let me look at the actual claim requests in the backend log around the failing test:
The claim returned 400 in both runs. Let me compare the response byte sizes to identify which typed error it was:
Found it: on claim failure the form routes away immediately — the alert unmounts before the test (or a user) can see it. The product-correct fix: stay on the page with the error surfaced:
Now re-run the full e2e to verify 63/63:
While e2e runs, the posters. Let me find the count surfaces in both:
Now the sandbox-setup runbook skill:
The fixed spec now passes in the full run. Writing the P89 report while e2e finishes:
Writing session_198.md and the worklog entry:
While e2e runs, the substrate compactor (the pre-screenshot doctrine):
The compactor ran mid-e2e (I should have waited). Let me check the impact:
**e2e:full 63/63** — full gate matrix green. Re-running the full vitest after the register-form fix:
All gates green. Now the screenshots (session 198 → 688-695):
The e2e (which finished after the compactor) re-created documents. Re-compacting, then capturing:
All 8 pixel-verified. Final full gate runs before the commit:
Now the commit. Let me review the change set:
The root `.env.example` is an index doc — the backend template carries the new keys correctly. Now the commit:
Committed as `b1a05510`. Now the push via the SSH wrapper — reading the instructions first:
The wrapper + shim are present. Materializing the key and running the dry-run:
The key parses (ed25519) and the shim is on PATH. Dry-run:
The P89 sprint is complete and pushed. Summary of this session:

**Environment** — the surviving host (PG 17 + Redis + both dev servers stood through the recycle); every P88 baseline number reproduced before any change: pytest 1376 ×2 · vitest 831 · e2e:full 60/60 · mobile-nav 17/17 + translate — no live defect.

**Remediation (TDD RED-first)** — the [P89 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-04_P89.md) validated then executed: the **email-token invitations** for unregistered users (schema §20 `core.email_invitation` with the sha256 token-hash capability + partial unique index + §17b RLS policies, the claim service requiring **both the token and the email match**, the members POST dispatch retiring `user_not_found`, the Emailed roster rows, the register-page claim journey) + the **N+1 perf batch** (payment-void recompute, cash-position, summary counts — 4/6/18 query walks became ≤2/≤2/≤5 with RED-first gates).

**Gate**: pytest **1405 ×2** · vitest **845** · e2e:full **63/63** · **mypy ratchet SHRANK 630 → 596** (the `TenantModel.save` annotation at source) · mobile-nav 17/17 + translate — the 26th consecutive sprint, **no TailwindCSS v4 bug** · corpus gate 4/4 (**badge 2313**) · 8 screenshots (688-695) pixel-verified.

**Pushed** as `b1a05510` (remote-verified, keys shredded) with the [P89 report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-12-04_P89_REPORT.md), [session_198](/home/z/my-project/ledgersg/docs/session_198.md), [worklog](/home/z/my-project/ledgersg/worklog.md), the API guide 3.23.0 addendum, DEPLOYMENT §16, both posters, and the runbook's email-token e2e convention.

Next: the P90 register (SECURITY DEFINER read functions — still honestly unmotivated; F-13 remainder) is documented and ready.
