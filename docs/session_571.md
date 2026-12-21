Starting the P282 wave. Refreshing the workspace and centering on the handoff:
The owner pushed `docs/session_569.md` — merging and reading the handoff brief:
session_569 is my P281 narrative re-uploaded — the handoff is centered. Environment check + baseline, then scoping P282 from the register:
Environment intact (v1.2.95), baseline running. Scoping P282 — re-reading the register's oldest product row (the retention/cascade design) + the recent seams:
The register's oldest product row: **LSG26-M05** — the five-year retention vs cascade-delete conflict. Grounding the design — the actual FK forms + the deletion surfaces:
The P278 retention rung (v1.2.92) already flipped ten FKs to RESTRICT. Reading what remains of LSG26-M05's ask:
The P278 arm landed the FK flips; the ledger families' own retention policy remains the registered product decision. Now the re-audit pass on the P279–P281 seams — first the P279 supersession's position read:
The effective-set handling is consistent (P279 ✓). Setting the wave scope — the register's oldest standing row (LSG26-M05's remaining arm: the ledger families' retention policy) + the bounded-batch 10k measurement:
Grounding the design — the return model + the management command idiom:
The break-glass idiom is the template. One audit edge first: the models' `on_delete` — Django's collector bypasses DB RESTRICT if the model declares CASCADE:
**A REAL GAP FOUND** — the models still declare `on_delete=CASCADE` while the P278 rung flipped the DB FKs to RESTRICT: Django's collector follows the *model*, so every ORM-driven org delete cascades children in Python and the DB RESTRICT never fires — LSG26-M05's exact "privileged hard delete erases evidence" scenario, alive on the ORM path. This is the P282 headline. Checking the baseline, then the plan:
The RESTRICT idiom already exists in the models (the contact FK). Reading the two models' org FK forms:
The full picture: `TenantModel.org` (common/models.py:66) carries the ORM CASCADE for every tenant model — the P278 DB RESTRICT is bypassed on every Django-driven delete. The statutory models must redeclare PROTECT (the ten P278 FKs only — the non-statutory tenant families keep the org lifecycle). Writing the plan:
Plan written. Checking the baseline, then the Wave A RED lane:
The transmission's `document_id` is a raw UUID (no ORM FK — the DB RESTRICT covers it). Updating the todos + finding the P278 lane's fixture idiom:
The fixture shapes are grounded. Checking the allocation model's minimal form, then writing the lane:
All idioms grounded. Writing the Wave A RED lane:
**RED confirmed (7 failed / 3 passed)** — the cascade bypass is proven. Reading the TenantModel's org FK form for the override:
Applying the nine PROTECT flips:
The peppol sweep flipped all three org FKs — but the settings model's FK is not among the P278 ten. Checking the DB constraint to keep the mirror exact:
The settings FK is CASCADE at the DB level — my sweep over-flipped it. Reverting that one (the mirror must be exact):
9/10 — reading a2's failure:
The fake document UUID violates the FK — using a real document (the P281 fixture shape):
**Wave A GREEN — 10/10.** The baseline has run unusually long — checking its progress:
The baseline advances (65%). Writing the Wave B lane — first the existing trigger's carve-out idiom:
The GUC carve-out pattern is established. Writing the Wave B RED lane:
The b5 form is wrong (the assert inside the block) and the floor's design needs the FILED/DRAFT split (a draft is the app's own lifecycle; filed evidence demands the carve-out). Fixing the lane:
Writing the rung + the schema edits. First the base table form:
The status CHECK gives the honest split (DRAFT/COMPUTED/REVIEWED = the pre-filing lifecycle; FILED/AMENDED/EXPIRED = the statutory record). Reading the table's end for the column placement:
Applying the schema edits (the base columns + trigger + the rung block):
The base form carries the rung (the P281 precedent — no duplicate block). Now the model fields + the apply script:
Writing the rung apply script:
Checking the baseline, then applying the rung:
The baseline's 4 failures are the expected race class. The rung hit the P232 filed-immutability guard on my back-fill — reading its carve-out structure:
My retention trigger also breaks the guard's sanctioned comparisons on pre-rung rows (the stamp = a changed column). Reading the guard's remaining arms to place the P282 exclusions:
**A design collision found** — the existing filed guard already refuses FILED/AMENDED/EXPIRED deletes absolutely (the statutory record is permanent). The honest composition: the retention trigger owns only the stamp derivation; the deletion policy (the purge carve-out) joins its home — the guard. Restructuring:
Rewriting the apply script to match the restructure:
The rung is live on both DBs. Re-aiming the lane's refusal assertions to the guard's actual messages (the guard owns the deletion policy now):
The guard's message is right — the exception type maps to `ProgrammingError`, not `InternalError`. Re-aiming to the broad `DatabaseError` + fixing b2's fixture (a FILED period never changes — the re-derivation test rides a DRAFT):
**Wave B GREEN — 7/7.** Now Wave C — the authorised purge command. Reading the audit emit idiom:
Writing the retention service + the command + the lane:
Writing the Wave C lane:
All 9 fail — the operator user fixture doesn't exist. Reading one failure to confirm + fixing:
`close_old_connections()` kills the test's own connection. Checking the sibling command's convention:
Only mine has it — removing the call (the break-glass idiom doesn't):
The operator needs a real user — using the conftest's `test_user` fixture. Checking its email form:
The piecemeal patch missed sites. Reading the file's current state to fix properly:
Another design collision — the P239 allocation append-only guard refuses the purge's child delete. The authorised purge's session setting must carve out every statutory child guard. Finding them all:
The asset has no DELETE guard. Applying the purge carve-out to both child guards:
Extending the apply script to carry all three guard bodies:
The coverage guard closes with `$$ LANGUAGE plpgsql;` (not `$$;`). Fixing the extraction to handle both endings:
The service sets the carve-out too late — the children delete before it. Moving the setting to the head:
The purge works — the audit row needs the emission whitelist. Finding it:
The return is deleted before the emit — the audit must anchor on the surviving org (already whitelisted). Updating the service + the lane's assertions:
The action vocabulary is CHECK-pinned. Finding the list:
9 sites grown. Adding the CHECK's rung form to the apply script:
25/26 — c6's final noop call re-sets instead of re-releasing. Fixing:
All 26 P282 rows green. Fixing the lint + the mypy gate, then the full fallout run:
The mypy ratchet: +7 errors from my new files. Reading them:
Mypy holds 3428. The full final run is going — updating the todos while it runs:
The PROTECT fallout is real — 53 rows. Reading the full list + sampling the settlement class:
**The root cause found** — the schema file carries each guard's evolution as multiple `CREATE OR REPLACE` bodies (base + rung re-applies); a fresh load's final body is the LAST occurrence. My P282 edits landed on the FIRST (stale) bodies, and my apply script extracts the first — the live guards regressed. Moving the edits to the last bodies:
Checking whether the later bodies differ from the base (excluding my edits):
The last body is shorter — reading its context (it may be inside a conditional block):
The convention holds ("§11e carries the same body") — my edits must land on the LAST bodies too (the file's final live form), and the extraction must take the last occurrence. Applying the same P282 edits to the three last bodies:
Now the extraction takes the last body:
The stale-body regression is fixed (53/54). The remaining one:
A drift-gate pins an older rung script's embedded body against the schema's. Finding it:
The p235 script's embedded body must carry the same P282 arms. Updating it:
The metadata arm is missing from the p235 body too. Adding it:
The f8 pin holds. Checking the remaining singles:
The singles are real code-quality rows in my new code (naive `date.today()` + broad `except Exception`). Fixing:
The atomic-error lint: a `.delete()` precedes my post-delete raise. That check is dead code (the engine aborts the transaction itself) — removing it:
The hold updates on FILED rows refuse at the metadata arm. Probing the actual jsonb difference:
**Found it** — my last-body edit for the filed guard carried the DELETE arm but NOT the metadata arm (only the base got both). Adding it to the last body:
My own probe's residue again (its return survived — the PROTECT mirror proving itself). Cleaning + re-running:
All 26 green. Checking the remaining singles (the migration runner + the docker stack + the p91 ladder):
A syntax error in my schema edits breaks the fresh load. Finding it:
**Found it** — my anchor was the uq index's own ON-line (not the plain index I assumed): its header dangles. Repairing:
The partial index's WHERE clause dangles — the original had no semicolon before it. Repairing:
The load is clean. Dropping the probe DB + adding the DEPLOYMENT ladder row + re-running the affected modules:
All 27 pass. Checking the lint-gate row (the last non-corpus single), then the corpus re-pin:
All singles fixed. The corpus re-pin (4766 + 26 = 4792 expected; badge 6259):
The stamp is stale (my later schema repairs) + the z-skill sentence. Fixing both:
All 15 pass — 4792/4792 stands. The vitest hold + the e2e (restart the backend on the current code first):
**vitest holds 1381/1381.** Now the e2e (47th mobile-nav proof):
The cwd drifted for the e2e. Re-running from apps/web:
**e2e: 86/86 — the 47th consecutive mobile-nav proof!** All gates green. Capturing the screenshots:
The cwd dance again. Writing the script to an absolute path + running with an explicit cd:
All 5 screenshots valid. Writing the session docs + worklog:
Committing and pushing:
## P282 Complete — pushed to `main` on GitHub (`cd0da079..59b9d2cb`)

Continuing from session 569's handoff: the re-audit of the P278–P281 surfaces found the wave's headline itself — **the register's oldest standing row, LSG26-M05 (the ledger families' own retention policy), was unguarded on the ORM path**. **P282, "the retention policy's completion"** (the plan: [docs/REMEDIATION_PLAN_2026-12-21_P282.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-21_P282.md)) landed it in three waves (26 new backend rows + schema rung v1.2.96).

### The waves
- **Wave A — the ORM RESTRICT mirror (the re-audit's find):** the P278 DB rung (ten FKs CASCADE→RESTRICT) never fired on any Django-driven delete — `TenantModel.org` still declared CASCADE, and Django's collector follows the *model*, deleting children first in Python. Nine FK sites now declare `PROTECT` (the `TenantModel` base stays CASCADE for the non-statutory families — the exact mirror)
- **Wave B — the statutory floor (rung v1.2.95 → v1.2.96):** `gst."return"` gains `retention_until` (**derived** by the `trg_return_retention_stamp` trigger — period_end + 5 years, never a writable value) + `legal_hold`; the statutory guard gains the **authorised-purge arm** (the command's session setting, past floor, not held) + the **retention-metadata arm** — the design collision with the guard's absolute FILED/AMENDED permanence resolved in the guard itself
- **Wave C — the authorised purge path:** [retention_service.py](/home/z/my-project/ledgersg/apps/backend/apps/core/services/retention_service.py) + the `retention_purge_admin` command (the break-glass idiom: dry-run default, `--commit`, `--as-user` required, the CRITICAL audit row on the surviving org anchor, honest typed refusals) + the child guards' carve-outs + three `RETENTION_*` audit words at every action-CHECK site

### The hard finds (a genuinely difficult wave)
1. **The stale-guard-body regression:** the schema file carries each guard's evolution as multiple `CREATE OR REPLACE` bodies — my apply script's first-body extraction re-applied a stale guard, breaking 22 settlement rows; the fix takes the **last** body (the file's live form)
2. **The p235 drift pin** re-synced (the older script's embedded guard body must stay code-identical)
3. **The partial-index anchor:** my trigger insertion swallowed `uq_gst_return_f5_f8_period`'s WHERE clause — the fresh load broke; repaired, verified clean (0 errors on a scratch DB)
4. My own new code tripped the naive-today / broad-except / atomic-lint invariants — all fixed in place

### Measured gates (all green)
pytest **4792/4792** (4766 + 26; 0 failed, 0 skipped) · vitest **1381/1381** (168 files) · tsc 0 · eslint 0 · ruff 0 · mypy holds **3428** · schema **v1.2.96** · census holds **48/157** · **e2e:full 86/86 (6.4m) — the 47th consecutive mobile-nav no-Tailwind-v4-bug proof** · badge **6259**

### Docs & artifacts
[session_570.md](/home/z/my-project/ledgersg/docs/session_570.md) + [completion report](/home/z/my-project/ledgersg/docs/P282_session570_completion_report.md), CHANGELOG 3.104.0, the full corpus re-pin (AGENTS/CLAUDE/README/PAD/poster/TESTING/BACKEND_STATUS/DEPLOYMENT ladder v1.2.96/hostinger SKILL/docker family), the **API guide P282 Addendum** (the operator-shell purge), worklog, .env parity confirmed, and 5 screenshots ([login](/home/z/my-project/ledgersg/docs/screenshots/p282-login.png), dashboard, reports, mobile-dashboard, mobile-nav-open).

**Still REGISTERED**: the turnover monitor + cohort ruling (tax-owner rulings), the IRAS-exception policy beyond F7, the bounded-batch row (0.31s at 1k — the 10k measurement didn't fit this wave's fallout window), the normalized child-table alternative, the retention-aware archival tier, the GitHub branch-protection rows (the owner's repo-settings action), your z-mirror rebuild (a fresh initdb now lands v1.2.96 directly), and Django 6.1 (skipped per your instruction).
