I'll continue the full workflow on the ledgersg repository. Let me start by checking the workspace state and refreshing it.
Repo cloned on main branch. Let me set up a task plan and start reviewing the core documents.
The repo is cloned and I can see its structure. Let me first check the key history documents mentioned in the task.
Session 78 is the narration log of the P39 sprint. Let me read session_77, the P39 plan and report, and check the recent commit contents.
Now let me read the P39 plan and report to understand the latest sprint's format and findings.
Now let me check the worklog tail and the current core doc states (versions/counts).
Now let me strategically review the core documents. First AGENTS.md header and structure.
Now let me check the existing PG installation state and the DEPLOYMENT.md recovery notes.
The PG data survived but with a stale `postmaster.pid` (unclean recycle). Let me read the DEPLOYMENT.md recovery section that documents this exact scenario.
Now let me recover PostgreSQL following the documented walkthrough.
Exactly the documented recycled-host scenario. Running the recovery per DEPLOYMENT.md §3:
PG recovered with roles and databases intact. Let me verify the schema state and app role password:
PG fully recovered (30 domain tables + 47 NUMERIC(19,4) + 7 public = 37 dev tables, matching the documented count). Now let me check Redis:
Now starting Redis with the documented working bind form (conf file with both loopbacks):
PG + Redis both up. Now provisioning the backend venv and web node_modules:
Backend check green (expected W001 only). Now the web tree:
Both test configs verified in place. Now let me run the backend baseline suite:
Backend baseline exact: 1159P/0F/5S. Now the web static gates:
All static gates green. Now let me start the dev stack. Checking the daemonize script conventions first:
Now starting the dev stack (backend :8000, RLS :8001, web :3000):
All three services up. Now bootstrap the demo substrate and run the live gates:
Mobile nav 17/17 (forty-eighth settlement). Now the dedicated Tailwind v4 `translate` probe:
Translate probe PASS — no Tailwind v4 bug. Now the full live e2e suite:
e2e 43/43. Completing the baseline matrix (lint, ruff, npm audit, build, CSP):
Complete baseline matrix reproduced exactly (all P39 gates hold). Now the audit phase — first verify the P39 slice in source:
P39 slice verified in source. Now the fresh audit sweep — starting with the P39 register's newly-registered candidate (the credit-note UI presentation semantics):
The payment-state block renders "Amount Paid / Amount Due" with no credit-note branch (line 240, 560-575), and the header renders `Due {formatDate(invoice.due_date)}` unconditionally (line 307). Let me check the serializer side and formatDate behavior:
The serializer detail omits `related_document_id` while the list serializer carries it — and the create path accepts it. Let me check `formatDate` with NULL due_date and the TS types:
The detail response omits `related_document_id` while the list carries it (the PDF has shown it since P37). Let me check the web TS types and the list page:
The list page is fine. Let me check how the PDF template (the P37 gold standard) labels due_date and the reference for credit notes:
The PDF guards Due Date and shows the Original Invoice block — the pattern the web detail page should mirror. Let me read the top of the detail client component to see the existing noun handling:
Now let me live-probe the NULL due_date header render — the suspected sibling of the P39/L1 email bug on the web surface:
Create coerces NULL to a default. Let me try the PATCH surface which the P39 plan noted accepts allow_null:
PATCH refuses null. Let me check the service layer's due_date defaulting to see if any create path can persist NULL:
NULL due_date is unreachable (service always defaults it) — not a finding. The two registered candidates stand. Let me check the detail seam's query-count pins (P29) before designing the serializer fix:
Now let me examine the existing vitest pins for the detail page and the email template noun pattern to mirror:
Let me do the live browser probe to reproduce both findings visually. First, check the agent-browser skill conventions:
Let me simplify — get IDs via curl and just navigate the browser:
The probe landed wrong — heading shows the login page logo. Let me check the screenshot to debug:
Login works (cookie-based session). The h1 I caught was the site logo — need to wait for the document number instead:
The hard goto loses the in-memory access token and the refresh flow needs client boot. Let me check how the e2e helpers handle this:
The capture script uses `localhost:3000` (cookie host matters). Let me fix the probe base URL:
Both findings reproduced live. Let me capture the precise DOM for the amount-due value styling and view the screenshot:
The DOM evidence is precise — `text-alert` red on "Amount Due 272.50" for a credit note. I also spotted a third candidate in source: the void dialog title hardcodes "Void invoice {document_number}". Let me reproduce it live:
Three findings reproduced live. Let me check the status-transition model for credit notes to finalize the design:
Now let me check the model FK name and the quotes-list CONVERTED convention to finalize the design:
The model FK is `related_document` (self-FK). Let me check FE test file naming conventions for per-sprint gates:
Let me check the invoices list filter to scope the FE noun derivation correctly:
Critical discovery — the invoices list hardcodes `type: "SALES_INVOICE"`. Let me check how credit notes are reachable in the UI (the banking allocation surface):
The allocation section also filters to invoices/bills. Let me verify whether ANY UI path surfaces credit notes:
A bigger dimension: the credit-note detail page is reachable ONLY by direct URL. Let me check whether the UI can even create credit notes:
No navigation path exists anywhere. Let me examine the invoices list filter UI to assess the minimal entry-path fix:
The invoices list has no filter dropdown — only search. My scope decision: include a minimal type filter (default byte-identical) so credit notes become reachable. Let me check existing list-page pins to keep them green:
The e2e pins are safe with the default unchanged. Let me check all `InvoiceDocumentDetailSerializer` consumers before designing the additive field:
Let me check the P27 offset-reset pattern in banking (filter-change discipline) to mirror in the type filter:
All design details confirmed. Let me check the p11 e2e spec's credit-note assertions for potential conflicts:
All conflicts checked. Now writing the P40 remediation plan:
Plan saved. Now **Phase 0: validate the plan against the codebase** — checking each view path that serializes a document:
The mutation paths hold instances (1 bounded extra query max — acceptable). Let me check the create_document credit-note validation rules for the spec fixture:
Let me read the P39 spec to mirror its conventions exactly:
Now writing the backend RED spec:
RED run has failures but some are fixture collisions, not the designed RED reasons. Let me inspect the actual failure messages:
RED reason #1 is correct (absent key), but I have three spec bugs to fix (my own assertion mistakes — controls must PASS on base). Fixing:
Controls now pass. One stray import to remove in the service-journey test:
Backend RED confirmed: 3 RED gates fail for exactly the right reasons, 4 controls pass. Now the frontend RED spec — first let me review the list page test setup conventions:
Let me check the detail page toolbar button labels for the void-dialog interaction:
Now writing the frontend RED spec:
The detail-page tests time out (not the right RED reasons — my harness setup is off). Let me read the working test's full mock setup:
My harness setup mirrors the working test but still times out. Let me debug what actually renders:
The page renders — my error: multiple "CN-000042" matches (the existing test uses `findAllByText`). Fixing all occurrences:
8 RED + 4 controls — correct classification. Let me verify the RED reasons are the right ones:
All 8 RED gates fail for exactly the right reasons. RED phase complete. Now **Phase 2 — GREEN**. First the serializer fix:
Now the query seam — `select_related("related_document")` in `get_document`:
The journey test needs the `test_fiscal_period` fixture (the P39 convention). Fixing:
Backend GREEN: 7/7. Now the frontend fixes — first the TS type in use-invoices.ts:
Now the detail client — the payment-state semantics, the Original badge, and the void-dialog noun:
MultiEdit is atomic — no edits applied. Let me apply them individually with the exact text:
There's duplication — let me inspect the current state of that section:
The earlier MultiEdit partially applied, leaving a duplicate block. Removing it:
Now let me check the header badge and payment-state block state, then finish the void dialog:
Let me also fix the reason-required message (same costume class in the dialog):
Now the type filter in the invoices list client (T8):
Now the search row — add the type select and offset-reset on filter change, and update the search placeholder:
Now run the FE P40 spec — expecting GREEN:
Three fixable issues — array matcher, the missing `variant="quote"` prop, and a regex mismatch. Fixing:
FE GREEN: 12/12. Now the e2e journey spec (T3):
Now run the full backend suite (expect 1159 + 7 = 1166):
vitest 710/710 (+12 exact), but tsc shows an error masked by the pipe. Let me get the real tsc result:
The generic loop over hooks breaks the type cast. Fix: mock each hook individually (the existing convention):
tsc 0, P40 spec 12/12. Now eslint and lint-mechanical:
One unused import to remove, and let me get the exact ruff counts:
Ruff 148/73 exact, eslint clean. Verify the P40 spec after the import fix:
All static gates green. Now restart both backends on the remediated code:
API contract verified — the reference now rides the detail response. Run the full live e2e suite:
Locator ambiguity — the h1 needs a level pin. Let me see the second failure too:
Two locator fixes needed — pin heading levels:
The row link includes the type chip text. Extract just the CN number:
The href carries a trailing slash. Fix the regex:
Test 2 races — it clicks Void before the detail page renders. Add the h1 wait before the Void click:
The dialog's aria-hidden marks the h1 inaccessible after opening. Read the number BEFORE clicking Void:
Both e2e tests pass. Now the full live e2e suite (expect 45) and remaining live gates:
Full live gate matrix green. Now the `.env.example` truth sweep on the touched files:
No env readers — `.env.example`s stay truthful. Now the screenshots. Let me review the session-76 capture script structure:
Now writing the session-79 capture script with the P40 feature surfaces:
All 8 captures OK. Now the pixel-verification script (session-76 convention):
All captures pixel-verified. Now **Phase 4 — the docs truth pass**. Let me check the README badge and status sections:
Now updating README — badge, counts, and the P40 milestone section:
Now update the status table rows and the Overall line:
Let me append the P40 milestone to the Frontend feature chain:
README done. Now CLAUDE.md — version bump, header status, and the P40 milestone block:
Now insert the P40 milestone block and fix the live suite count:
Now AGENTS.md — the header gate row and the P40 lesson:
Now ledgersg_SKILL.md and the PAD:
Add the P40 note to the PAD header chain and update the detail-serializer line:
Now DEPLOYMENT.md §7 expected counts and the API guide update:
Now the API guide. Check its version and detail-endpoint documentation:
Now ci.yml header counts:
Now the P40 remediation report and the session log:
Now the session log and worklog entry:
All docs written. Now the final change-set review and placeholder scan:
Change set is exactly the intended files (the 2 scan hits are pre-existing historical text). Let me do a final review of the code diff:
The diff is clean. Now the 3 commits (the repo's convention). First, check the P39 commit message style:
All 3 commits made, tree clean. Now the SSH wrapper push — reading the instructions first:
The wrapper needs the `--remote` override for ledgersg. Let me materialize the key, verify paramiko, and dry-run:
No OpenSSH binary — let me build the paramiko shim per Appendix A of the runbook:
Now let me extract the shim to a workspace bin dir (outside the repo, per rule 5):
Dry-run clean (`62dd4c28..a0e54fbf` fast-forward). Now the real push:
Push verified at `a0e54fbf`. Per the repo convention, the final step is the post-push narration log (session_80) + a final push:
The key was shredded after the first push — re-materializing for the final push:
All pushed and verified. Let me close out the task list:
The **P40 sprint is delivered and pushed to `main`** — remote verified at `44b8a2d9`, working tree clean, key shredded.

**What shipped** — the credit-note web presentation truth, all found live and fixed TDD:
- **Mobile nav verdict** (the named focus): **no TailwindCSS v4 bug** — 17/17 audit (48th/49th settlements) + `translate` probe PASS both before and after the changes
- **H1** the payment state now speaks credit vocabulary ("Amount Applied / Amount Unapplied", neutral styling — the invoice path byte-identical)
- **H2** the detail response carries the nested `related_document`; the web page renders the linked "Original INV-…" badge
- **H3** (new discovery) the invoices page gains a type filter — credit notes were previously unreachable in the UI (a phantom surface)
- **L1** the void dialog's type-true noun

**Gates**: backend 1159→**1166P/0F/5S** · vitest 698→**710** · e2e 43→**45** · full matrix green, ruff 148/73 unchanged. 8 pixel-verified screenshots (272-279), complete docs truth pass (README badge 1921, CLAUDE 2.41.0, API guide v3.13.0).

Key files: [P40 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-11-29_P40.md) · [P40 report](/home/z/my-project/ledgersg/docs/REMEDIATION_2026-11-29_P40_REPORT.md) · [session log](/home/z/my-project/ledgersg/docs/session_79.md)

**Suggested next**: the quote detail's converted-invoice link (the serializer now exposes the field for quotes too), or the standing register (UP batch, BR-CO-11/12/18).
