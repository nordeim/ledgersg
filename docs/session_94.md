I'll continue the P46 cycle from where we are. First, let me set up the task plan and check the current workspace state.
Repo cloned successfully — main is current at `76029e01`, and P45 (credit-note creation UI) is complete. Now the current cycle is **P46**. Let me update the todo and read the core + P45 cycle docs.
Both files are large; I've absorbed the key status (pytest 1171P/0F/5S at P45). Now let me check which P45-cycle docs exist and read them.
Now reading the P45 plan, report, and worklog tail.
P45 picture is complete. Now the worklog tail and core doc headers for current truths.
Worklog confirms P45 as latest. Now let me verify the core doc versions and read the PostgreSQL setup script + relevant skills for environment provisioning.
Now let me consult the skills catalog and check how the backend connects to PG (env vars), plus what remains in the stale `pg/` dir.
The backend needs `ledgersg_dev` DB + `ledgersg` user + Redis. The stale `pg/` data dir survived under my-project (files kept), so the databases may still be there. Let me read the rootless-postgresql skill and DEPLOYMENT.md provisioning sections.
Now let me review DEPLOYMENT.md's fresh-host provisioning steps (which I'll also validate/update this cycle).
DEPLOYMENT.md steps are clear. Now let me provision the environment: start PostgreSQL (data dir survived the sandbox recycle — the documented recycled-host recovery path may apply), then check roles/DBs.
Exactly the documented P39 recycled-host recovery scenario (`pg_notify` lost). Applying the documented recovery block.
The psql hung. Let me check the log for what's happening (possibly WAL recovery in progress).
PG is up. The psql hung because TCP requires scram password. Retrying with `PGPASSWORD`.
Databases and roles survived intact. Verifying schema health, then Redis.
Schema verified (dev 38 with documented legacy extras, test 30 exact, money 47). Now installing Redis rootless per §5.
Redis 8.0.2 live (PONG). Now the backend venv and web node_modules installs (both long).
Backend green (1 known W001). Now web node_modules.
Chromium-1200 cached but the previous session used 1208 builds. Let me check the required browser build.
Chromium 1208 installed. Now wiring the env files and starting both servers.
Now starting the backend on :8000 and checking the demo substrate survived.
The backend process was killed when the command ended. Let me launch it fully detached with `setsid` so it survives across tool calls.
PG survived but redis died. Let me investigate the process-reaping behavior and restart redis properly.
Redis is actually alive (PID 1485) — the earlier check failed only due to missing `LD_LIBRARY_PATH`. The issue is just the Django dev server getting reaped. The repo has a `backend_api_service.sh` — let me check it.
The service script uses plain `nohup &` (same reaped approach). Let me write a proper double-fork daemonizer (the pattern pg_ctl and redis use, which survived).
Backend survives and the demo substrate is intact. Now the web dev server on :3000.
Web dev server live. Now let me check the RLS smoke script's requirements (it previously used a second backend instance on :8001).
The rls_smoke needs a second backend on :8001 running as `ledgersg_app`. Starting it with the documented dev-default password.
Environment fully provisioned. Now the baseline gate reproduction — starting with backend pytest.
Backend baseline exact: 1171P/0F/5S. Now vitest.
Now the live e2e gate (the longest).
E2E 47/47 exact. Now rls_smoke + mobile-nav + translate probe.
Mobile-nav 17/17 + translate probe PASS — the named focus settles clean. Now lint/ruff gates + npm audit + build.
**Baseline fully reproduced — all 13 gates exact.** Now the audit phase (Mode C). First, the P45 slice verification and the recent-changes sweep.
The P45 commit is the recent-changes focus. Let me audit its main surface — the new credit-note form (563 lines).
The form is solid. Now auditing the CTA block and — applying the P45 lesson (every instructional string promises a capability) — the CN detail's own affordances, since the form's warning says "void an existing credit note first".
The CTA gates correctly. Now the fresh-audit lead: the form's warning instructs "void an existing credit note first" — applying the P45 lesson, I need to verify the CN detail actually exposes a Void affordance.
`canVoid` covers CNs — the "void an existing credit note first" instruction has its follow-through. Now the second instructional string on the new form: the notes placeholder promises "shown on the credit note PDF". Let me verify the CN PDF actually renders notes.
CN PDF renders notes — both instructional strings on the new surface hold. Now the backend filter and helpers.
Backend filter clean. Now the helpers and the hook.
Helpers clean. Now the hook and the e2e additions.
The comment promises detail invalidation — let me verify the `[orgId, "invoices"]` prefix actually covers the detail query key.
Prefix invalidation covers the detail — comment accurate. Now the e2e additions.
E2E block as documented. Let me verify the backend cap's status treatment vs the client mirror (DRAFT inclusion), and check the InvoiceForm's sidebar pattern (the new form's comment claims the production form carries a "dead-preview class").
Two facts established: the backend cap excludes only VOID (client mirror matches exactly), and I found a **comment-truth defect** — the new form's comment claims the production InvoiceForm's preview is "DEAD... live-proven in the real browser", but the P45 session's own final verdict was that this was a **false alarm** (the probe's assertion string was wrong; the preview works in the browser). The comment asserts a retracted finding.

Now the live behavioral walk — re-running the full-walk and money-truths probes against the current tree.
Walk clean — only the documented INFO-45-1 class. Now the money-truths probe.
The money walk shows internal consistency, but I spot an "E2E-P46 Marker Contact" in the Aged AR — let me check where that marker comes from (the repo should be pure P45).
The marker contact was created at 05:37 UTC — before this session (08:05) — a trace from an earlier P46 attempt session that never committed. Let me see what journeys create such contacts.
A key pattern emerges — many APPROVED 1090.00 invoices, one per e2e run, suggesting the "create once, reuse across runs" marker logic may be re-creating. Let me check the reference markers on these invoices.
**Real finding** — the P45 e2e "create once, reuse across runs" marker logic duplicates on every run (11 copies now). Let me read the check-then-create code.
The check-then-create may never match if the list serializer doesn't return `reference`. Verifying against the live API.
**Root cause confirmed**: the documents list serializer doesn't return `reference` — the check-then-create never matches, so every e2e run creates a new APPROVED 1090.00 invoice (11 copies accumulated). Let me check what the list's `search` param covers, to pick the correct fix.
`search` covers only document_number. Let me check the sibling quotes journey's marker-reuse logic (the P44 pattern the P45 block copied) for the same defect class.
Same defect class in the quotes journey (6 duplicate quotes accumulated). This is a **systemic test-infrastructure finding**. Let me check the contacts endpoint's filtering vocabulary to design the fix.
Contacts support search + return `name` — the fix design is clear (dedicated marker contact + existing list filters). Notably, the lost session's "E2E-P46 Marker Contact" shows it independently started the same fix. Let me sweep all e2e specs for the full extent of the broken pattern.
All other journeys' lookups are field-valid — exactly two broken. Let me verify the `useInvoices` null-orgId guard and the filter param wiring (final P45-slice checks).
The P45 slice audits clean (null-orgId guarded, param wiring correct). My audit has converged on findings. Let me verify the detail-line shape for the pre-copy design (the registered suggested-next), then check the test configs (the standing task).
Detail lines carry everything needed. Now the standing test-suite task — verifying both configs in place and current.
Configs verified in place and current. One more sweep — p11's check-then-create helpers (the same reuse-contract class).
The audit has converged. Final checks for the fix design — the contacts POST contract (for the marker-contact find-or-create) and the void path's semantics.
Audit complete. Now let me study the P45 vitest spec's harness pattern to design the P46 spec consistently.
Let me check the P45 e2e block's remaining assertions to ensure the marker-contact change won't break them.
The e2e assertions are contact-generic — the marker-contact fix is safe. One design check for the copy helper — the tax codes enum and whether detail lines can carry null codes.
All design seams verified. Now writing the P46 remediation plan.
Plan saved. Now validating the remaining seams against the codebase: the `replace` API, the quotes journey test name (for the probe's grep), and the probe conventions.
The plan is fully validated against the codebase. Now Phase 1 — RED. First, the probe script conventions.
Conventions clear. Writing the T1 probe — the marker-reuse RED gate.
**T1 RED verified for exactly the right reasons** — both journeys green, yet the marker set grew by 1 invoice + 1 quote. Now T2: the pre-copy vitest spec. Let me study the P45 spec's test-body idioms first.
Let me check the GST engine's display format for the total assertions.
Display formats confirmed (`toFixed(2)` for the sidebar, `toLocaleString` for the context header). Writing the P46 spec.
Fixing a sloppy line I left in gate (i).
**T2 RED verified for exactly the right reasons** — 5 gates fail (helper absent, button absent), 2 controls pass (the safe-start design + the line-less guard). Now Phase 2 — GREEN. First the helper.
Now adding the helper to `invoice-submit.ts` (after `remainingCreditable`).
The helper needs the `InvoiceInput` type import. Checking and adding it.
Now T6 — the form's copy button. Applying the edits to `credit-note-form.tsx`.
Need a null-guard inside the handler (TS: `original` possibly undefined).
Now T7 — the comment-truth fix (the retracted dead-preview claim).
Now run the P46 spec — expecting GREEN.
Two real mapping issues surfaced: the detail's 4-decimal strings (`"1.0000"`) violate the form schema's 2-decimal quantity regex on verbatim copy — the helper must normalize through `Decimal.toString()` (which trims trailing zeros), and my spec's expectations need to match that contract. Fixing the helper first.
Now updating the spec's expectations to the normalized contract.
The price input re-formats the value. Let me check `InvoiceLineRow`'s price input.
The row's `MoneyInput` uses `decimalScale={4}` + `fixedDecimalScale` — display is always 4 decimals; the form state stays canonical. Fixing the spec's display expectations.
T2 GREEN — 7/7. Now regression-checking the sibling specs (P45 spec + related form specs).
无回归。现在进行 T4 —— 标记重用修复。让我检查一下 e2e 规范是如何创建联系人的（payload 结构）。
The p10 pattern confirms the shape. Applying the marker-reuse fix to `credit-notes.spec.ts`.
Now updating the create payload's contact reference in the same file.
Now let me check the remaining-creditable assertion in the P45 test (to ensure marker-invoice compatibility) before adding the T8 block.
The P45 assertions are value-generic — compatible. For the T8 block, I'll extract the marker bootstrap into a shared helper (the p11 `ensureDemoActivity` convention) so both tests stay self-sufficient without duplication. Reading the current bootstrap state.
Now restructuring: extracting the bootstrap into a shared helper + adding the P46 test. Doing this programmatically for precision.
The script failed before writing (file unchanged). Fixing the close marker indent.
A stray trailing `});` — my block included its own describe-close while the original remained. Removing the duplicate.
Union-narrowing issue — simplifying to a single clean signature (the whole original), and updating the form call site.
tsc 0, both specs green. Now the quotes journey's marker fix (T4 part 2).
Now fixing the quotes create payload's contact reference.
The browser's `MoneyInput` renders the thousands separator at 1000 ("1,000.0000") — jsdom's fixture was below 1000 so it never showed there. Fixing the assertion, then diagnosing quotes.
The P44 URL-prefill block at the end of the quotes test consumes the quote's CONTACT's outstanding invoices — the marker contact has none. Reading the block.
The P44 block needs the contact to carry an outstanding invoice. The self-sufficient fix: approve the converted invoice in the create path (the marker contact then owns its whole substrate). Checking the convert endpoint's response shape.
The converted invoice is born DRAFT — approving it in the create path makes the marker contact self-sufficient. Applying the fix.
Re-running both remediated journey files.
The reuse path found the stale DRAFT converted invoice from the earlier failed run — the approve must run on BOTH paths (self-healing). Restructuring to a path-independent ensure step.
Quotes green. Now the full credit-notes file, then the T1 probe GREEN verification.
**T1 GREEN verified** — the marker set did not grow; the journeys reused their existing markers exactly as designed. Now Phase 3 — the full gate matrix. Starting with the complete backend + web suites.
Backend 1171P unchanged, vitest 778/778 (92 files). Now checking the coverage ratchet invocation.
**Coverage ratchet RED** — my helper's fallback branches (the `??`/`||` guards) are uncovered, dropping the lib tier below its 78% floor. Per the repo's own rule (cover the new code, never lower the floor), I'll cover the fallbacks with a new spec gate.
I accidentally replaced gate (vii) — restoring it before the new gate (viii).
Gate (viii) passes an array but the helper takes the object form — wrapping it.
Coverage ratchet GREEN — 779/779. Continuing the matrix: tsc + eslint.
e2e:full **48/48**. Now the remaining live gates: rls_smoke, mobile-nav + translate, lint/ruff, audit, build + CSP.
**Full matrix green.** Now the pre-copy live contract probe (the executed-layer proof through the real browser).
All functional assertions pass — the console gate caught only the documented cold-reload 401 class (INFO-45-1, which the audit convention excludes). Fixing the probe's error filter to match the convention.
Live contract PASS. Now the screenshots — let me study the session-91 capture conventions first.
Writing the session-93 capture script (following the session-91 conventions exactly).
The 322 capture is pixel-identical to 321 (the disabled styling doesn't differ at rest) — the md5 check caught it. Restructuring 322 as the copy-then-reduce state (the feature's core flow, visually distinct).
All 8 captures DOM-verified + md5-unique. Now the pixel verification (the session-91 convention).
All pixel-verified. Now the `.env.example` zero-drift sweep.
Two template-only vars to verify (likely non-decouple readers). Checking.
CORS is a multiline `config()` read (my regex missed it) — both template-only vars are legitimate readers. Backend: zero drift. Now the web side.
Zero drift both templates. Now Phase 4 — the docs truth pass. Starting with the README (badge + status rows + P46 milestone).
Applying all README updates.
Now inserting the P46 milestone section.
README done. Now CLAUDE.md (2.46.0 → 2.47.0).
CLAUDE.md done. Now AGENTS.md (header + the P46 lesson).
The header edit landed; now just the vitest line (my earlier typo caused the mismatch).
Now adding the P46 lesson section to AGENTS.md.
Now ledgersg_SKILL.md (2.32.0 → 2.33.0).
One more count in SKILL (line 97: "all 46").
Now the PAD (3.35.0 → 3.36.0) — finding its count rows.
PAD done. Now DEPLOYMENT.md's revision note.
Now the API guide's version note (carries v3.14.0 — the no-contract-change note).
Heredoc quoting broke — writing it as a script file instead.
Now ci.yml's header counts.
Docs truth pass done. Now the worklog entry (prepended).
Now the session log (`docs/session_93.md`) and the P46 report.
All docs written. Final verification pass before committing.
One stale capture from the failed first run (`322_copy_button_disabled`) needs removal.
All 8 unique. Now the three-commit convention. First the code commit.
All three commits made, tree clean. Now the push via the SSH wrapper — reading the runbook and the wrapper first.
The runbook is clear (this repo needs the `--remote` override for ledgersg). Checking the existing shim and the wrapper's default remote.
The shim exists but paramiko (system-level) was wiped by the reset. Installing it, then materializing the key.
Key parses (ed25519). Dry-run with the wrapper (shim on PATH, `--remote` override for ledgersg).
Dry-run clean — fast-forward `76029e01..100356ef` ready. The real push.
**P46 sprint delivered and pushed to `main`** — the wrapper verified the remote at `100356e == local HEAD`, the tree is clean, and the operator key is shredded.

**The verdicts you asked for:**
- **Mobile nav: working as expected, no TailwindCSS v4 bug** — 17/17 (the sixtieth + sixty-first settlements) + the dedicated `translate` probe PASS, per the Tailwind-V4 report and the nextjs16-tailwind4/tailwind-patterns skills.
- **Vitest + Playwright suites: in place and current** — the configs drive **779 unit specs (92 files)** and **48 e2e specs**, all live-green.

**The sprint (P46 — the green-gate-over-a-broken-state truth):** the audit found that BOTH e2e marker-reuse lookups keyed on `reference`, a field the documents list never returns — so **every e2e run silently minted a new APPROVED 1,090.00 marker invoice + quote pair forever** (11 duplicates had accumulated), while all gates stayed green. Shipped via TDD: the re-keyed lookups (dedicated marker contact + the list's own documented filters), a **state probe** that proves reuse across two consecutive journey runs (RED on the base tree: +1/+1 growth), the **opt-in "Copy lines from {original}" button** (the P45 register's own suggested-next), and the comment-truth fix — final matrix **backend 1171P (zero backend files) · vitest 779/779 · live e2e 48/48 · rls 13/13 · coverage ratchet green (floor held by covering, never lowering)**.

Key deliverables: [P46 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-11-29_P46.md) · [P46 report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-11-29_P46_REPORT.md) · [session log](/home/z/my-project/ledgersg/docs/session_93.md) · [worklog](/home/z/my-project/ledgersg/worklog.md) · screenshots 320-327 in `docs/screenshots/` · both `.env.example`s verified zero-drift.

**Suggested next:** the credit-note allocation-model question (P8's register — now with the copy-lines UI to frame it), the accumulated-substrate reset option (INFO-46-2), or the standing ruff UP batch (its mypy-gate precondition).
