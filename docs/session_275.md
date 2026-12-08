The workspace exists. Let me refresh it with `git pull`.
Workspace refreshed at commit `d26f91d1` (P130 state + session_274 log). Now let me set up the task plan and review the core documentation.
Session 274 / P131 sprint confirmed. The prior sprint (P130) pushed `2005e98d`; the forward register's first candidate is audit 1's F-06 (historical rate bands, schema v1.2.27). Let me review the P130 plan and the core docs.
Now let me review the two independent audit reports (the P131 candidate source) and the worklog tail.
I have the full audit picture. Now let me review the core docs — heads/status sections first.
Now let me check the environment state — PG, Redis, backend, web servers.
The whole stack survived the recycle (PG 17, Redis, backend :8000, web :3000). Let me verify the backend works and check the DBs.
Backend login 200 — substrate intact, stack up. Now let me launch the baseline test suites (the standing convention: baselines BEFORE any change). First, the exact commands.
Baselines are running. While they run, let me validate the P131 candidate seams — F-06 (rate bands), M-03 (period-lock override), M-01 (audit ladder).
The F-06 seam is confirmed: only `SR` and `TX` carry historical 8%/7% bands. Let me check the schema version marker and the §13 ladder convention.
Now let me check baseline progress, then validate the M-03 seam (period-lock override).
pytest baseline: **2134 passed** — matches the P130 corpus state. Now the remaining gates while vitest runs.
The vitest run died (the known OOM-from-concurrency trap). Re-running it cleanly with nothing else heavy:
**mobile-nav: 17/17 — the 87th consecutive verdict: NO TailwindCSS v4 bug.** Let me check vitest and study the P121 period-lock test conventions for the M-03 leg.
Let me check the balance validation trigger attachments — it matters for the M-03 emission design.
The M-03 design is taking shape. Let me validate the remaining seams — the web audit-log action surface and the M-01 candidate tables.
The vitest run keeps dying silently. Let me run it in the foreground to see the failure.
vitest baseline: **932/932** — all baselines green. Let me check one more seam — how the org-creation seed handles tax codes (for F-06's org-scoped story).
The design is complete. Let me check the CHECK-constraint re-ADD pattern for the vocabulary change.
All seams validated. Now let me check the corpus surfaces — the status manifest and CHANGELOG conventions.
Now I have the complete picture. Let me write the P131 remediation plan (house format) — first checking all in-step version pins.
All pins mapped. Now writing the P131 remediation plan in the house format.
Plan saved. Now let me verify the existing historical-row shape in the live test DB before writing the RED suite.
Plan saved. Now executing **Leg A (F-06) RED-first** — writing the RED suite for the historical rate bands.
That edit introduced new cruft. Let me clean it properly:
Now let me also remove the unused Organisation import and run the RED suite:
The org fixture has no seeded tax codes. Fixing the truth-pin test to create the org-scoped row explicitly:
**RED confirmed: 16 failures.** Now the GREEN leg — editing the schema. First the seed blocks:
Seed blocks landed. Now the P131 upgrade-path rung for existing hosts — placed after the P125 block:
Now the M-03 schema edits. Edit 1 — the §11f ticket gate + evidence function:
One bug in my evidence function — `OLD` isn't defined on INSERT events. Fixing:
Also `NEW.entry_date` fails for line rows (no such column). Let me restructure the date handling cleanly:
Now Edit 2 — the M-01 four triggers after the P126 block:
Now Edit 3 — the inline CHECK vocabulary, and Edit 4 — the P101c re-ADD block:
Now Edit 5 — the append_event whitelist gains `('journal', 'entry')`:
Now Edit 6 — the guarded historical-bands rung for existing hosts, placed after the P125 block:
Now the version header bump and the changelog entry:
All schema edits landed. Now applying the v1.2.27 rung to both databases. First, locate the block boundaries:
The extraction over-captured (the append_event section ran to §21, pulling §20). Fixing the boundaries:
The rung file is coherent and idempotent. Applying to the test DB first:
Rung verified on test DB (16 bands, 6 triggers). Now the live dev DB:
Both DBs at v1.2.27. Now the Leg A GREEN check:
**Leg A GREEN: 40/40.** Now Legs B & C — first check the model fields for the coverage fixtures:
Now writing the Leg B (M-03) RED suite:
Now the Leg C (M-01) suite:
The Leg B suite requires the service docstring update. Let me update `period_lock.py`:
Now the RED demonstration for Legs B & C — temporarily reverting the v1.2.27 objects on the test DB:
**RED confirmed: 10 failures** — the missing-feature failures for both legs. Re-applying the rung for GREEN:
Let me debug the DELETE path directly with psql:
The raw SQL works. Let me debug via a minimal pytest:
Found it — Django nulls the instance `pk` after `delete()`. Fixing the test:
Two fixture truths to fix: `payment_allocation` needs explicit org, and the re-date is refused by the immutability layer (the override doesn't lift the P95 header freeze). Redesigning that test to pin the layered reality:
Now the re-date test redesign in the override seam file:
The DB error poisons the test transaction — needs the nested atomic wrapper (the P121 pattern):
All 58 green. Now the P121 contract update — the existing override test needs the ticket GUC:
Exactly the two expected contract changes. Updating the P121 test (the gated-contract precedent):
P121 green. Now the remaining in-step version pins across the tree:
All pins updated. Now check for tests that pin the whitelist or trigger census:
The whitelist tests use contains-assertions (safe). Now the full suite — the moment of truth for trigger-induced count shifts:
12 failures + 201 errors. Let me diagnose:
The doc-drift failure is expected (docs batch pending). But the RLS failures need investigation:
My earlier debug script corrupted the test DB's Django framework-table state (auth_permission empty, content-type ids restarted). Repairing:
The ContentType cache is stale. Clearing it before recreating:
Two schema copies exist (`core.django_*` + `public.django_*`) — a search-path ambiguity. Let me check the real state:
The FK points at the public copy which my truncate emptied. Repairing by mirroring the core copy into public:
The test DB is corrupted beyond surgical repair. The documented path for a disposable test DB is a fresh full-file load. Let me check the setup conventions:
Fresh load clean — the inline path produces exactly the rung state (16 bands, 18+2 triggers). Full suite again:
2190 passed — only 2 left. Let me check the bank-account audit test (the count shift from the new trigger):
The new trigger lands a second CREATE row (user=None) that `.first()` now picks. Updating the test to the double-coverage contract:
Bank suite green. The doc-drift failure resolves with the docs batch. Quality gates on the touched files:
Let me reproduce the leak deterministically — running P111 alone:
Reproduced! Let me see how these tests enable the GUC:
No config source. Let me verify the trigger's no-op path works correctly in a fresh session:
**ROOT CAUSE FOUND** — a live bug in my trigger: `current_setting(..., true) <> 'on'` is NULL (not TRUE) when the GUC is unset, so the guard falls through and **every** journal write emits an evidence row. Fixing with `IS DISTINCT FROM`:
Now regenerate the rung and re-apply to both DBs, plus clean the bogus rows:
The bug was real — caught by the suite. Let me strengthen the inertness pin to cover the NULL-GUC case explicitly:
**Full suite: 2191 passed** (2192 total; only the doc-drift gate pending the docs batch). Now Leg D — the Docker-stack review round:
Docker gates 58/58. Now Leg E — the docs + corpus batch. Manifest first (the P84 gate):
Now the docs batch. First let me check the session-log numbering convention:
The convention is clear — I rewrite `session_274.md` as my own log. Now the docs batch — manifest first:
Corpus gate green. Now the DEPLOYMENT.md §13 ladder rung + preamble:
Now the §13 ladder rung — the newest rung row at the top:
Doc gate green. Now the override-ticket operator note in DEPLOYMENT:
The note landed before §12.1 — wrong order. Fixing the placement:
Now the CHANGELOG entry:
Now the AGENTS.md and CLAUDE.md heads (the P131 headline):
Now the API guide update:
Now the posters:
Now the sandbox skill doc (§8 numbers + the P131 experience):
Now the worklog entry:
Now the session_274 log (the established rewrite pattern):
Now the second full-suite run (×2 convention) with all docs in place:
2192 ×2. Now restart the backend (the post-change convention) with the canonical log path:
I just deleted the live log (the known inode trap). Restarting the backend cleanly:
e2e progressing. While it runs, let me check the change set and the `.env.example` standing ask:
Change set complete. Let me monitor the e2e run:
The runner died again (the deterministic test-6 pattern). Let me diagnose:
The nohup launch was reaped at the tool-call boundary (the known §9 trap). Running e2e in the foreground:
**e2e run 1: 81/81.** Launching run 2:
e2e ×2: 81/81. Now rls_smoke + the post-change mobile-nav re-proof:
rls_smoke 13/13; mobile-nav 17/17 (the 88th verdict). Now the screenshots:
Screenshots pixel-verified. Final web gates + report copies:
All gates green. Now the final commit + push via the SSH wrapper. Reading the instructions first:
The runbook is clear. Checking the push infra and preparing the key:
Push infra intact. Materializing the operator key and dry-running:
Dry-run green. Now the final commit:
Push verified. Shredding the operator key per the runbook:
**Session 274 / P131 — Complete and Pushed.**

**Push: `8978075c` on `main`** (remote-verified via the SSH wrapper; operator key shredded; working tree clean).

**The remediation (TDD RED-first, +58 backend tests → 2192; web 932 + e2e 81 unchanged; schema v1.2.27 — 35 objects / 117 policies unchanged):**
- **Audit 1's F-06** — the historical rate bands: the six missing positive-rate codes (DS, IM, TX-E, BL, RS, TX-RE) now carry the 8% (2023) and 7% (2007–2022) bands, each mirroring its code's current-row semantics, plus the guarded idempotent §13 rung — a back-dated document on ANY positive-rate code now resolves its historical rate (+40 tests).
- **Audit 2's M-03** — the period-lock override audit seam: the ticket GUC gate (an unattributable override is refused fail-closed; the operator contract is the GUC pair, documented in the new DEPLOYMENT §12.5) + the dedicated `PERIOD_LOCK_OVERRIDE` evidence row on every override write, org-anchored on the journal entry (+11 tests). **A live bug caught mid-sprint:** the trigger guard's bare `<> 'on'` comparison is NULL when the GUC is unset — it silently emitted a bogus row on every ordinary journal write; fixed with the NULL-safe `IS DISTINCT FROM` and pinned by the strengthened inertness test.
- **Audit 2's M-01, first ladder rung** — four banking/invoicing audit triggers (bank_account, bank_transaction, payment_allocation, document_attachment): DB audit coverage 14 → 18 tables (+7 tests).

**Your mobile-nav question: 17/17 — the 88th consecutive verdict, NO TailwindCSS v4 bug** (re-proven post-change).

**Verification (all green):** pytest **2192 ×2** · vitest **932/932** · tsc 0 · eslint 0/0 · ruff 0 · mypy **682 ≤ 823** · e2e:full **81/81 ×2** · rls_smoke 13/13 · corpus badge **3205** · Docker static gates 58/58 · doc-truth gates green · env sweep zero drift · screenshots 1296–1303 pixel-verified.

**Docs batch:** the P131 plan, CHANGELOG, corpus surfaces, AGENTS/CLAUDE heads (2.128.0), DEPLOYMENT (preamble + §13 rung + the §12.5 operator note), API guide 3.65.0, both posters, sandbox skill (incl. two new troubleshooting rows from this session's live lessons), worklog, session log.

Deliverables: [REMEDIATION_PLAN_2026-12-08_P131.md](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-08_P131.md) · [P131_SESSION_274_SUMMARY.md](/home/z/my-project/download/P131_SESSION_274_SUMMARY.md)

**Next steps (P132 register):** audit 2's M-06 (AP-secret rotation runbook + boot check), M-07 (CSV companion disclosure), M-02 (emit classification table), M-01's remaining rungs — or whichever legs you prioritize. If you commit this transcript as your usual "update session log", the next session picks up cleanly.
