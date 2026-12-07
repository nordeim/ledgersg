I'll continue this multi-stage task. Note the user now references `session_250.md`, `P113`, and `session_251.md` — upstream has progressed again. Let me set up my task plan and start.
Continuing the standing template — this time referencing `session_250.md` (my previous session's log), the P113 plan, and `session_251.md`. Let me check the workspace state and pull:
The environment survived again with processes running. Pulling and verifying state:
`session_251.md` is the committed log of my previous session (250/P113) — the pattern continues. HEAD `87274f2d` = P113 complete + the session-251 log. This session is the next standing sprint (**252 / P114**), and the stack is already healthy. Let me read the session log and kick off baselines:
The log confirms P113 complete. Kicking off baselines now (checking the test DB health first — it's been wiped between sessions twice before), then scoping the P114 register:
Mobile-nav **17/17 — the 54th consecutive verdict: NO TailwindCSS v4 bug**, tsc clean. Now scoping the P114 register — first checking whether a Docker daemon is available (the "live build proof" was registered forward pending one):
No Docker daemon — so the live build proof stays registered forward (it needs a daemon-equipped host; the static gates already prove the configs). Next candidate: **R1-M-06 — the PINT-SG official artefact vendoring**. Let me check the current state:
**pytest baseline run 1: 1914 passed (97.58s).** Starting run 2 while the vitest output is collected:
**Baselines: pytest 1914 ×2 (97.58s / 119.91s) · vitest 920/920 · tsc 0 · mobile-nav 17/17 (54th).** 

The P114 register is scoped. The R1-M-06 situation: the vendored `.sch` is the honest 13-assert locally-authored subset with a well-documented OUT-register, and the official artefacts need web sources I should verify rather than invent. The strongest candidate from the forward register is **MFA (R2-M-03)** — self-contained, high-value, fully testable offline. Let me validate it:
The strongest Open item is **R2-M-04 — the PDPA erasure fail-closed gate** (the audit's exact recommendation: 409 + retention-until date on blocked erase; anonymise-in-place alternative; RED-first tests). Let me validate the current behavior against the code:
The finding is validated precisely: the current design anonymises in place (sound under PDPA s25) but there is **no evidenced blocking rule and no retention-until derivation** — the DPO gets no transparency about when full deletion becomes lawful. The audit's remedy maps to: a hard-erase mode that fail-closes (409 + retention-until) for in-window documents, with the anonymise path as default. Let me check the Document date fields for the floor computation:
The matrix documents the floor precisely: "5 years after the year of transaction". Now checking the anchored-row FK shapes (what a past-floor hard delete must unwind):
I have the full FK graph nearly mapped. Let me check the remaining `on_delete` shapes (journal_entry links + document lines) — they determine the hard-delete order:
**Progress note — the P114 register is now fully validated.** The finding (R2-M-04, audit 2): the PDPA erasure anonymises in place (sound) but there is **no evidenced blocking rule and no retention-until derivation** — the DPO gets no answer to "when can I lawfully delete this customer's records entirely?". The current design's FK graph makes a naive hard-delete dangerous (`payment_allocation` RESTRICTs documents; journal entries SET_NULL), which is exactly why the audit asks for a **fail-closed gate** instead. Writing the P114 plan now:
Now the RED gate suite. First the P102 test helpers (to reuse the org/member/contact/invoice conventions):
I have all the helper shapes. Writing the RED gate suite now:
RED confirmed — 9 fail on the missing gate (the `mode` kwarg is ignored, no 409, no delete path). Two test-side issues to fix: the JournalEntry field names and the transmission-log test (4 passing include the compat pins — correct). Let me fix the test's model shapes:
Fixing the two test-side shapes (JournalEntry needs the full P48 field set; the entry needs a fiscal year):
**RED is clean**: 9 fail purely on the missing gate (`mode` ignored → 200 instead of 409, no `retention_until`, no delete path, `CREATE` instead of `DATA_DELETE`, 200 instead of 404), and the 4 passing are the correct compat pins (default-mode anonymise, viewer-403, and the two already-correct survivals). All test fixtures are now schema-valid. Implementing the service (A2):
Now the view (A3) — parse `mode`, map the exception to 409:
Progress — 6 passing now. Let me see the remaining 7:
The RLS architecture is clear: the middleware sets the org GUC inside the request-spanning transaction (my direct probe bypassed it — that's why rows "survived" there; RLS silently filtered the DELETE to 0 rows). The test failures are 500s inside the view. Let me get the actual first error from the view log:
**Found it.** The audit's org derivation requires a LIVE whitelisted entity row — but my `DATA_DELETE` emission fires AFTER `contact.delete()`, so `invoicing.contact` no longer exists → the function raises → the transaction aborts. The fix: use the **org_source anchor** (the documented post-delete shape — the org itself). But wait — `core.organisation` isn't whitelisted either. The correct anchor for a deleted contact: emit BEFORE the delete with the entity row still live (the P102 DATA_ERASE pattern), keeping the delete-after ordering:
**Found it — `DATA_DELETE` is not in the action CHECK constraint.** The DB allows `DELETE` (and `DATA_ERASE`), not `DATA_DELETE`. The audit emission fails, aborting the transaction. Fix: use the `DELETE` action (the constraint's own vocabulary — same as the unallocate precedent):
**The P114 gate suite: 13/13 GREEN.** Now the plan's A4 (the matrix row update), the plan correction (the transmission-log premise), and the full backend suite:
Now the full backend suite (run 1), and while it runs, the manifest + docs surfaces:
**66 failed + 10 errors — my service change broke existing tests.** The `erase_contact` return type changed from `Contact` to `dict`. Let me check:
The empty-UEN row is gone (my probe leftovers purged). But wait — the P114 test itself now creates a UNIQUE `uen` per org, so it can't collide. However the P47 failures were caused by the leftover — but there's still a latent issue: **any** org created without a UEN collides with another. That's the pre-existing test-suite convention (most suites run in rolled-back transactions, so they never collide; my probes committed). Re-running the suite:
**Full suite: 1927 passed** (1914 + 13 P114) — the 66 failures were my probe leftovers polluting the shared test DB (the documented signature), not the code change. Now run 2 + web gates + e2e:
While those run, the ruff finding (3 fixable) — let me check what it flagged:
All clean: ruff 0, 13/13, mypy ratchet 690/823 (was 682 — the new exception class added 8; the ratchet allows ≤823 so it holds, but let me check the mypy delta is just the new code):
The mypy errors are the file's pre-existing pattern (no new error classes from my lines). Now e2e:full + the remaining gates:
Web is up (the first probe raced the compile). Running e2e:full:
Run 2 (602 failed) raced my e2e:full run — the e2e globalSetup recreates the test DB (the documented recurring-wipe signature; this also explains the inter-session wipes). The remedy: never run pytest concurrently with e2e:full. Re-running now in a quiet environment:
**pytest 1927 ×2 confirmed (45.45s / 45.91s).** Now the remaining gates + screenshots:
All gates green — **static 57/57 · sweep zero drift · mobile-nav 17/17 (the 55th verdict, re-verified post-change)**. Now the screenshots:
Now the worklog + session log + commits + push:
Both commits in (`04ba9d86` feat + `55f5a35b` docs). Now the push via the SSH wrapper:
The session is complete — everything is done, verified, and pushed.

## Session 252 / P114 — Complete and Pushed

**Git:** `04ba9d86` (feat) + `55f5a35b` (docs) pushed via the SSH wrapper to `git@github.com:nordeim/ledgersg.git` main — remote verified @ `55f5a35b` == HEAD, working tree clean, operator key shredded.

### What I did

1. **Refresh & review** — Pulled `87274f2d` (P113 complete + the session-251 log); reviewed the core docs, session logs, P113 plan, and worklog. The workspace survived **with its processes** — the fourth consecutive session.

2. **Baselines reproduced before any change** — pytest 1914 ×2, vitest 920/920, tsc clean, **mobile-nav 17/17 (the 54th consecutive verdict: NO TailwindCSS v4 bug)**, rls_smoke 13/13.

3. **P114 sprint (TDD RED-first, 13 tests → 1927 backend)** — executed **R2-M-04**, the PDPA erasure fail-closed gate (the audit's exact remedy):
   - **`mode=anonymise`** (default): the P102 behavior byte-identical, now also reporting `retention_until` (the DPO's clock)
   - **`mode=delete`**: fail-closed — **409 + retention_until + blocked_by** while any anchored document is inside the IRAS "5 years after the year of transaction" floor; the payment-allocation RESTRICT hazard mapped to the same 409; only a fully past-floor contact is hard-deleted, with the append-only DELETE audit row as the surviving evidence trail

4. **Honest execution-time corrections** — the plan's transmission-log-survives premise was wrong at the DB level (`ON DELETE CASCADE` — validated against pg_constraint and pinned honestly); the audit action uses the constraint's own `DELETE` vocabulary; the emission rides the still-live contact (the P96 live-row doctrine).

5. **Two incidents root-caused live** — my direct-Django probes polluted the shared test DB (purged, re-ran green); and **the recurring test-DB wipe root-caused**: the e2e:full globalSetup recreates the test DB, so pytest and e2e:full must never run concurrently.

6. **Full matrix green** — pytest 1927 ×2 · vitest 920 · e2e:full 81/81 · rls_smoke 13/13 · corpus 4/4 (badge 2915→**2928**) · Docker gates 57/57 · env sweep zero drift · mobile-nav 17/17 re-verified post-change (the 55th verdict) · screenshots 1120-1127 pixel-verified.

7. **Docs batch** — P114 plan in docs/; the retention matrix's row-4 enforcement note; README/AGENTS/CLAUDE heads + row (v0.7.9, CLAUDE 2.111.0); DEPLOYMENT preamble; API guide 3.48.0 + P114 addendum; both posters; sandbox skill §8; `.env.example` P114 entry; worklog + session_252 log.

The report copy: [P114_SESSION_252_SUMMARY.md](/home/z/my-project/download/P114_SESSION_252_SUMMARY.md). The forward register for the next sprint (P115: the live Docker build proof, PINT-SG official artefacts, MFA/TOTP, hermetic posture) is registered in the plan and session log — send a follow-up message anytime to continue.
