Session 506 — the P249 wave. Refreshing and validating:
P248 stands. Grounding H03 — the heaviest REGISTERED row:
H03's shape grounded — the heaviest REGISTERED row (the InvoiceNow coverage ledger). Checking the current peppol app's state:
The models are minimal — the coverage ledger doesn't exist. Checking the source documents (sales + purchases) the ledger would read:
No purchase model — the ledger's purchase rows must come from manual declarations. Setting the plan:
The source models grounded. Checking the transmission log's link + the document_type vocabulary:
All pieces grounded. Writing the P249 plan:
Plan saved. Checking the peppol test conventions + the vocabularies:
The model has purchase types — the build can materialise both directions. Checking a service test's convention:
All grounded. Checking the invoice-creation convention, then writing the RED module:
RED confirmed. Writing the model + the service:
SQL-First (managed=False — the schema rung lives in database_schema.sql). Checking the rung convention:
The rung convention clear. Reading the v1.2.84 rung's full shape:
Writing the model, the service, and the schema rung:
The model landed. Writing the service:
Now the schema rung. Checking the RLS convention for the gst schema's tables:
Convention grounded. Writing the v1.2.85 schema rung:
Verifying the seed ledger's table name against the earlier rungs:
The seed matches. Checking the rung's apply path for the live dev DB:
Writing the P249 apply script:
The rung applied + stamped. Running the module:
The peppol conftest's fixtures are dead code — `tests/conftest.py` isn't an ancestor. Checking how DB-using peppol tests get their org:
The DB tests live under `tests/`. Moving my module there:
`test_organisation` is available now; the alias `test_org`/`test_contact` aren't. Fixing my module's fixtures:
5/7. The two failures:
The test's own dates were wrong (03-15 is past the 03-01 deadline). Fixing:
All 7 service rows GREEN. The API surface — checking the peppol views/urls convention:
The convention grounded. Writing the view + the urls + the view tests:
Now the url + the view tests:
The endpoint mounts at `/api/v1/{org_id}/peppol/invoice-now-coverage/`. Writing the view tests:
All GREEN (11 new tests). Running the schema/drift gates to see what re-pins:
Two doc gates to satisfy. Fixing the runbook count + the CHANGELOG rung:
The schema's own VERSION CHANGELOG needs the v1.2.85 row:
The DEPLOYMENT §13 ladder needs the v1.2.85 step:
All green. The README honest copy + the corpus re-pin:
The new count needs the full suite first. Launching the recert, then the doc ring while it runs:
The background cwd drifted — re-running with the cd inside:
While the recert runs — the API guide note + the records:
77 failures — a real regression. Triaging:
Likely the census pin (46 → 47) across many gates. Confirming:
The class is the version-cell/count family — the re-pin step (still pending) fixes all 77. Checking the census-pinned sites:
The standard re-pin fixes them. The bump script + the direct sweep:
Checking for stragglers, then the corpus-gate family:
One module passes alone — batching the family to isolate the collection issue:
The gates name their stale sites. Reading each:
Seven named sites. Fixing each:
The NUMERIC column census (my table added 2). Fixing all four sites surgically:
The gate reads `apps/backend/README.md` — the right file:
All gates green. The full re-cert + the remaining tail:
The tail records while the recert runs:
66 remain — triaging the residual class:
The root cause: the bare `date.today()` invariant. Checking the convention:
The per-rung census pins (46/151) need the current end-state. Enumerating all unique assertions:
The rung-bump surface — the per-rung test pins. Enumerating the files + pins:
The in-step re-pin convention is clear. Sweeping all 46 modules:
The service fix moved the patch target. Checking both failures:
r5's patch target. Fixing the test:
All green. The third full run:
Down to 23 — the last class:
My table needs RLS. Checking the recent rungs' RLS pattern:
The rung needs RLS + the audit trigger + the §19 whitelist entry. Writing the addition:
Re-applying the rung (idempotent) + re-stamping:
The rung's index isn't idempotent — fixing + re-applying:
The fix didn't land (wrong cwd). From the backend dir:
The policies landed. Re-pinning the census to 47/154 everywhere:
The grep hit a binary — redoing with proper filters:
Checking the bare "151 policies" mentions:
All green. The final full run:
26 again — triaging the residual class:
The per-rung policy pins + the audit-coverage count. Finding the exact shapes:
Lint clean. The sample re-run, then the final full:
Lint clean, the family green. The final full run:
Two rows: the p141 coherence pin + the mypy ratchet. Checking the mypy drift source:
My test files' 32 annotation errors. Fixing:
The regex was too fragile. Fixing by hand:
The patches compounded. Rewriting both modules cleanly:
mypy clean. The last 3 long lines:
All clean. The p141 coherence pin, then the final verification:
The final full run:
**4388/4388 exit 0** — the backend clean. e2e (the 49th proof):
While e2e runs — the completion report:
e2e exit 0. Verify + commit + push now:
86/86 — the 49th proof. Pushing:
## Session 506 — P249, the GST InvoiceNow coverage ledger (audit 1's LSG16-H03 High): complete, certified, and pushed

**Pushed to `main` @ `fcc551e7`** (remote-verified via the SSH wrapper) — one commit carrying the register's heaviest row.

### The wave (per [docs/REMEDIATION_PLAN_2026-12-18_P249.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-18_P249.md))

The audit's own remedy's first item — **the distinct GST InvoiceNow compliance ledger**: one row per covered document, **both directions** (supplies AND purchases), Peppol and non-Peppol, with the **earlier-of deadline** (the GST filing date vs the document's own due date — IRAS's rule), the submission evidence, the honest exclusions, and the **never-submitted coverage** the transmission-log exception queue cannot see:

1. **The model** — `gst.invoicenow_coverage_document` (schema rung **v1.2.85**, census 46/151 → **47/154**), with the full RLS posture (the P241 shape: enabled + forced + three org-scoped policies), the P133 audit trigger, and the §19 emission-whitelist registration. The status is **computed at the read**: a row without evidence past its deadline is OVERDUE_NEVER_SUBMITTED — never a silently stored green.
2. **The service** — `build_coverage_ledger` (the idempotent both-direction materialisation; the Peppol channel + the IRAS evidence ride the transmission log), `declare_document` (the manual purchases / non-Peppol evidence / exclusions, with typed refusals), `coverage_position` (the honest read: totals, the never-submitted gap, the **activation honesty** — `is_configured` is the AP presence, NOT the C5/IRAS activation).
3. **The API** — `GET/POST /api/v1/{org_id}/peppol/invoice-now-coverage/` (member-open read + the CanFileGST declaration). **11 TDD rows RED-first, all green.**
4. **The honest copy** — the README's rename: "Peppol B2B transmission + the coverage ledger" (the C5 activation named as the org's own setup, never claimed).

### The certification (all green)
- **Backend 4388/4388 (exit 0, zero skips)** — the sixth full run; the earlier runs exposed and closed the full re-pin surface (the naive-today invariant, ~35 prior-rung census/policy pins, the RLS/audit/whitelist registration, the lint/mypy gates)
- **e2e 86/86 — the 49th consecutive mobile-nav live proof** (all 11 mobile-nav rows) · vitest 1336/1336 · badge 5810 · ruff + mypy ratchet clean
- Six screenshots (2907-2912, verified) · `.env.example` zero-drift · the doc ring (CHANGELOG 3.99.82, the API guide 3.99.54, the poster's tiles, the z-refresh entry, the DEPLOYMENT §13 ladder)

The completion report: [P249_session506_completion_report.md](/home/z/my-project/download/P249_session506_completion_report.md).

### The register
**CLOSED**: the H03 coverage ledger's backend core. **REGISTERED**: the coverage ledger's **web surface** (the member panel — the P246-P248 family's own pattern: backend first, then the surface) and the logout access-token scoping design. **IGNORED**: the dev/demo-posture family per your standing instruction.

Send "continue" and the next session picks up the coverage web surface (the natural follow-on) or the logout scoping design.
