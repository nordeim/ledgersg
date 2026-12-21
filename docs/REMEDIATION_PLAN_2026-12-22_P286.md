# REMEDIATION PLAN — P286 (2026-12-22, session 577): the ratchet's own teeth — the self-audit wave + the registered rung family (v1.2.98)

> **The inputs.** Two sources feed this wave. First, the owner's
> mandate: a rigorous code audit of the recent remediation waves
> themselves (P284/P285) "to establish baseline for the registered
> items in the next remediation wave" — the ratchet turning on its own
> teeth. Second, the residual register: the findings the six
> 2026-12-21 reports raised that P285 explicitly REGISTERED (its §4)
> or only half-landed, plus the doc-drift tails (R1-LSG31-M02 /
> R5-L-02). Every row was re-validated against the codebase at HEAD
> `4eb33762` before this plan was written; the validation ledger is
> §0. Per the owner's standing instructions (unchanged): the
> dev-mirror posture family stays **ignored by design**; the z-mirror
> rebuild stays the owner's; the Django 6.1 upgrade stays skipped; the
> tax-owner ruling family stays REGISTERED.

## §0 The validation pass (every row re-checked at head before planning)

| Finding (source) | The codebase truth at head | Disposition |
| --- | --- | --- |
| **S-A1 (self-audit, HIGH)** — the P285/C3 demotion loop sets `app.current_org_id` to each *prior* org and never restores it; everything after `_assign_owner_role` in `create_organisation`'s atomic runs under the WRONG org's RLS context — `_seed_tax_codes(org.id)` (line 195, after the loop at 411-418) INSERTs for the new org while the GUC points at the old one → `InsufficientPrivilege` under the serving role; the pytest lane connects as superuser (RLS inert) and is blind | **VERIFIED at source** — `organisation_service.py:406-418` (the loop, no restore), `:192-195` (the order: `_assign_owner_role` THEN `_seed_tax_codes`), `:164-168` (the GUC is set to the new org before the loop, clobbered by it); `rls_insert_tax_code WITH CHECK (org_id = core.current_org_id())` at the schema; the app-role lane does not cover second-org creation | **Wave A1** (the reorder + the app-role second-org lane) |
| **S-A2 (self-audit, Low)** — `POST /api/v1/auth/set-default-org/` (views/auth.py:414-457) never checks `is_active` — the C2 middleware chokepoint is bypassed by the one endpoint that mints the audit-attribution default | **VERIFIED at source** — the view resolves the membership and flips defaults with no `is_active` guard | **Wave A2** |
| **S-B1 (self-audit, MEDIUM)** — `_revoke_replayed_lineage` couples the protective revocation to audit-writer availability: `AuditEventLog.emit(..., critical=True)` re-raises inside the sweep's `transaction.atomic()` → an audit-writer outage rolls back the fence row + sweep and the exception escapes as a 500 (the view catches only `ValidationError`) — the family survives exactly when the operator cannot see why | **VERIFIED at source** — `auth_service.py:1102-1156` (emit inside the atomic), `audit_event_log.py:214-217` (emit re-raises), `views/auth.py:224` (the catch shape); the RED lane covers the happy path only | **Wave B1** (the availability decoupling) |
| **S-C1 (self-audit, MEDIUM)** — `_stamp_schema_rung.py:91` matches `"42P01" in proc.stderr`, but psql at default VERBOSITY prints `ERROR: relation ... does not exist` with NO SQLSTATE — the documented fresh-boot pass-through is dead (fail-closed, but the path is untested against real psql and cannot ever match) | **VERIFIED by construction** (psql documented behavior; the wave-C test will prove it live against the local server) | **Wave C1** |
| **S-C2 (self-audit, MEDIUM)** — `apply_p285_rung.py:241` treats ANY non-zero stamp exit as fatal, including exit 3 (the documented already-ahead warning that p279/p281/p282 honor with `returncode == 3` branches) — re-applying v1.2.97 on a newer ledger yields a false "STAMP FAILED (fatal)" | **VERIFIED at source** — the caller's stamp block has no exit-3 branch | **Wave C2** |
| **R3-M01 / R4-F-M06 tail (reports)** — `apply_p253_rung.py:41` still stamps `'1.2.87', 'manual'` inline instead of riding `_stamp_schema_rung.py` (the provenance tail the migration-machinery wave missed) | **VERIFIED at source** — the `SEED_SQL` block with `'manual'` | **Wave C3** |
| **R5-H-04 extension (report 5)** — six auth tables carry a DELETE grant for `ledgersg_app` but NO DELETE policy: `core.totp_device`, `core.totp_recovery_code`, `core.webauthn_credential`, `core.webauthn_challenge`, `core.password_reset_token`, `core.email_verification_token` | **VERIFIED LIVE** — the grant-vs-policy query returns exactly those six; NO production code path deletes them (tokens consume via `used_at`-shaped flags, devices via `revoked_at`; only superuser-lane test teardown deletes) | **Wave D1** (the REVOKE — see §3 decision 3) |
| **R4-F-M01 schema half (report 4)** — the one-default invariant is behavioural only (the C3 demotion); no partial unique index `UNIQUE (user_id) WHERE is_default` exists; a legacy multi-default row would still mint ambiguity | **VERIFIED LIVE** — dev DB: 5 memberships / 5 defaults / 0 duplicate users (the C3 demotion holds); the index is absent; the deterministic read at `auth_service.py:442-449` is documented belt-and-braces for legacy rows | **Wave D2** (the index, riding A1's reorder) |
| **R5-L-01 (report 5, REGISTERED)** — `journal.entry.org_id ... ON DELETE CASCADE` (schema line 1113) — inert today (the no-delete trigger) but the cascade reads as erasable-by-org-delete | **VERIFIED at source** — line 1113 carries CASCADE; `trg_journal_entry_no_delete` refuses deletes | **Wave D3** (RESTRICT, the registered rung arm) |
| **R5-L-03 (report 5, REGISTERED)** — the dashboard `gst_payable` card shows the CURRENT period's Box 8 (0.00 possible) while an overdue unfiled return carries a real liability — the label discloses the basis ("Current period liability (Box 8)") but the unfiled amount is invisible | **VERIFIED at source** — `dashboard_service.py:150` (current-period box8 only), `dashboard-client.tsx:206-221` (the card); GSTReturn carries `box18_net_gst_copy` + FILEABLE statuses (COMPUTED/REVIEWED are unfiled-computed) | **Wave E1** (the unfiled liability line) |
| **S-E2 (self-audit, Low)** — the B2 disclosure counters (`late_submitted` / `timing_unknown`) never reach the UI: the backend totals carry them (`coverage_service.py:1595-1650`) but `apps/web/src` has zero references | **VERIFIED** — grep finds no web reference; the dialog's totals type omits the fields | **Wave E2** |
| **R3-M02 (report 3)** — the pre-filing settlement refusal is typed and correct but reads as an error; the web UI should link it to the file action | **VERIFIED** — `settlement-dialog.tsx` surfaces the typed refusal with no path to the file action | **Wave E3** |
| **R4-F-L02 / R6-L01 (reports)** — the coverage POST paths (`peppol/views.py:440,632`) take raw `request.data` dicts — unknown keys pass silently, wrong types surface as late 500s | **VERIFIED at source** — both payload dict arms | **Wave F1** (the strict serializers) |
| **R1-LSG31-M02 / R5-L-02 tail (reports)** — doc drift: `docker/z-sandbox-tests-execution_SKILL.md:139` census gate expects `42 141` (live: **48 158**, measured this session); `:632` carries `4292 → 4431` narratives; `Project_Architecture_Document.md:854` says "45 domain objects (44 tables + 1 view)" (live: 47 tables + 1 view = 48) | **VERIFIED LIVE** — the SKILL's own framework-excluding query returns `48 158` on both databases | **Wave G1/G2** |
| **R3-I02 (report 3)** — 60+ audit reports with no register (discoverability) | **VERIFIED** — `ls docs/Independent_Code_Review*` counts 66 reports, no index | **Wave G3** |
| R2-DB-03 / R6-M06 — the archive-write vs DB-rollback divergence (staged durable export, resumable manifest, commit-time hold re-check) | Reasoned in both reports; the fix is a design-shaped change to the purge flow (an M–L effort with its own rehearsal needs) | **REGISTERED** (§3 decision 7) |
| The tax-owner ruling family; FIN-01 netting; OPS-01 pagination; the bounded-batch row; z-mirror rebuild; Django 6.1; branch protection; the dev-mirror posture family | Unchanged from the P285 §4 register — the owner's / skipped / measurement-backed | **REGISTERED / IGNORED** (unchanged) |

## §1 The remediation waves (executed in this order)

### Wave A — the org-creation correctness (the P285/C3 defect repairs; RED-first pytest)

- **A1 (the GUC restore + the order):** `_assign_owner_role` reorders to demote-then-create — the prior-default demotion loop runs FIRST (each row's UPDATE under its own org's RLS context), then the GUC is RESTORED to the new org (`set_config('app.current_org_id', org.id, true)`), then the membership is created with `is_default=True`. This is also D2's precondition (a unique index on the default cannot tolerate the create-then-demote order). The RED lane: an **app-role** second-org creation (a non-superuser connection per the p147 psycopg precedent) asserting the tax-code seed rows landed and the GUC reads the new org after the call — the lane that was structurally missing (the superuser blind spot).
- **A2 (the chokepoint's last bypass):** `set-default-org` refuses an inactive target org with the typed `organisation_inactive` (the C2 vocabulary); the claim never embeds a retired org.

### Wave B — the replay revocation's availability (backend; RED-first pytest)

- **B1:** `_revoke_replayed_lineage` decouples the sweep from the audit emit: the fence row + lineage sweep commit in their own atomic; the CRITICAL audit row lands AFTER the sweep in a second atomic whose failure is caught, logged at CRITICAL (the Python structured logger), and never rolls back the sweep or 500s the refresh — the replayer always gets the typed 401 and the family always dies, audit-writer outage or not (the §3 decision 2 doctrine). The RED lane: force the audit emit to raise (the audit-failure precedent), assert the 401 lands, the fence row survives, and the CRITICAL log fired.

### Wave C — the migration machinery's own tail (backend; RED-first pytest + live psql)

- **C1 (the dead detector):** `_stamp_schema_rung.py`'s fresh-boot detection matches what psql actually prints — set `VERBOSITY` so the SQLSTATE rides the message (or match the `does not exist` message text); the RED lane runs the stamper's detector against a REAL scratch database (create-ledger-less DB → fresh-boot pass-through; populated DB → the typed refusals) — no more source-pin-only tests for this gate.
- **C2 (the exit-3 contract):** `apply_p285_rung.py` honors the stamp's exit 3 (already-ahead) as the documented non-fatal outcome — the same branch shape as the p279/p281/p282 callers.
- **C3 (the p253 provenance):** `apply_p253_rung.py` routes its history stamp through `_stamp_schema_rung.py` (the `manual` inline seed dies; the tail of the R3-M01/R4-F-M06 family).

### Wave D — the schema rung v1.2.98 (the registered rung family)

- **D1 (the six REVOKEs):** `REVOKE DELETE ON core.totp_device, core.totp_recovery_code, core.webauthn_credential, core.webauthn_challenge, core.password_reset_token, core.email_verification_token FROM ledgersg_app` — the least-privilege answer to R5-H-04's extension (no code path deletes them; the append-only consumption posture is the design; superuser lanes are unaffected by grants). The RED lane: the grant-vs-policy census query asserts ZERO `ledgersg_app` DELETE grants without DELETE policies across the seven schemas.
- **D2 (the one-default invariant):** `CREATE UNIQUE INDEX uq_user_organisation_one_default ON core.user_organisation (user_id) WHERE is_default` — the invariant becomes structural (rides A1's reorder; legacy duplicates, if any surface at apply time, are adjudicated by the rung's preflight — demote-all-but-newest — before the index builds).
- **D3 (the registered RESTRICT):** `journal.entry.org_id` FK goes `ON DELETE CASCADE → ON DELETE RESTRICT` (R5-L-01's registered arm — the immutable GL can never read as org-delete-cascadable; the no-delete trigger stays belt-and-braces).
- **D4 (the rung + re-pin):** `scripts/apply_p285_rung.py`'s conventions → `scripts/apply_p286_rung.py` (v1.2.97 → v1.2.98, stamp-gated, fail-closed postconditions, fresh-load safe); schema file gains the same arms in their canonical sections; the census stays **48/158** (a REVOKE, an index, and an FK action change no `pg_policies` rows); the version pins move to v1.2.98.

### Wave E — the web surface (the registered web family; RED-first vitest)

- **E1 (the unfiled liability line):** the dashboard payload gains `unfiled_gst_liability` (sum of `box18_net_gst_copy` over the org's unfiled-computed returns — COMPUTED/REVIEWED statuses) with `_display` formatting; the GST Payable card renders the secondary line "Unfiled returns: SGD X" when > 0 (the audit's "show the unfiled computed amount separately" arm — the current-period Box 8 semantics stay, now standing beside their owed sibling instead of masquerading as the whole story).
- **E2 (the disclosure counters land):** the coverage dialog's totals type + badge row surface `late_submitted` / `timing_unknown` (the B2 honesty reaches the operator's eyes — the badge vocabulary follows the row badges' own colour doctrine).
- **E3 (the settlement refusal's path):** the pre-filing settlement refusal message links to the file action (the reports/reports-client file seam) — a typed refusal that reads as a next step, not a dead end.

### Wave F — the API boundary's own honesty (backend; RED-first pytest)

- **F1 (the strict serializers):** the two coverage POST paths (`declare_document`, `submit_manual_evidence`) ride strict DRF serializers: unknown keys refused, types validated, decimal/date bounds enforced — the raw-dict boundary (R4-F-L02/R6-L01) closes without touching the P279 manual-declaration doctrine.

### Wave G — the doc honesty (the drift tails)

- **G1:** `docker/z-sandbox-tests-execution_SKILL.md` — the census gate reads `48 158` (measured this session on both databases with the file's own query); the stale count narratives re-anchor to the manifest's current numbers.
- **G2:** `Project_Architecture_Document.md:854` — "48 domain objects (47 tables + 1 view)" (the measured census).
- **G3:** `docs/AUDIT_INDEX.md` — the rolling register of the 66 independent audit reports (date, wave, title, plan link, disposition) — R3-I02's discoverability answer.

## §2 The gates after (the wave's own acceptance)

pytest **4850 → ~4890+** (the new lanes: A1 app-role second-org, A2, B1 audit-outage, C1 live-stamper, C2/C3, D rung + census, E1 dashboard backend, F1 serializers; the exact count is the measured landing) · vitest **1384 → ~1390+** (E1/E2/E3 rows) · `tsc --noEmit` **0** · eslint 0 · ruff 0 · mypy holds **3428** (shrink-only) · schema **v1.2.97 → v1.2.98** (the D rung) · census **48/158 holds** (no policy-count delta) · e2e holds **86** (the 51st consecutive mobile-nav no-Tailwind-v4-bug proof) · the corpus re-pin rides the measured counts (manifest, README badge, CHANGELOG 3.108.0, the standing surfaces).

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **The demotion order is demote-then-create** (A1): the unique index (D2) cannot tolerate create-then-demote — the new default would collide with the undemoted prior inside the same transaction. The GUC restore lands after the loop so the tax-code seed (and everything later in the atomic) runs under the new org's context.
2. **The replay revocation survives an audit-writer outage** (B1): the sweep commits first; the audit row lands best-effort after, its failure CRITICAL-logged but never traded for the revocation. This is a documented, seam-scoped deviation from the P126 same-transaction doctrine — the reasoning: SimpleJWT's own blacklist already guarantees the 401; the sweep is the ADDED protection; refusing both to preserve a log row inverts the priority (a security control is not an availability sacrifice for an audit trail that can be reconstructed from the fence row itself).
3. **The six auth tables get REVOKE, not DELETE policies** (D1): no production path deletes them (tokens consume via flags; devices revoke softly); a DELETE policy would GRANT a capability nothing exercises. The least-privilege posture's own answer — the grant was the vestigial half.
4. **`journal.entry` RESTRICT is belt-and-braces** (D3): the no-delete trigger already refuses row deletes; the FK change closes the READ of the schema (an org hard-delete attempt with a ledger now refuses at the FK, not at a trigger one step later). The retention path is untouched (per-row, its own role + guards).
5. **The gst_payable card keeps its current-period semantics and GAINS its sibling** (E1): renaming alone would hide the basis the subtitle already discloses; the missing fact is the unfiled amount, so the unfiled amount is what lands.
6. **The strict serializers are additive refusals on the two coverage POST paths only** (F1): the rest of the Peppol surface keeps its shape; unknown-key refusal is the contract hardening the reports asked for, not a redesign.
7. **The archive-purge transactional boundary (R2-DB-03/R6-M06) stays REGISTERED**: the staged-export + resumable-manifest design needs its own rehearsal infrastructure (disk-full, concurrent-worker, audit-failure sims at the 10k scale) — an M–L effort that would crowd out this wave's seven smaller families; it is the FIRST candidate for P287.

## §4 The REGISTERED items after P286 (the re-validation ledger)

| Item | Disposition |
| --- | --- |
| The archive-purge transactional boundary (R2-DB-03 / R6-M06 — staged durable export, resumable manifest, commit-time hold re-check) | REGISTERED — **first candidate for P287** (§3 decision 7). |
| R1-LSG31-H05 — the populated-volume v1.2.89→v1.2.98 upgrade rehearsal + catalog diff | REGISTERED (rides the owner's z-mirror). |
| The tax-owner ruling family (InvoiceNow period basis; cohort/applicability; exclusion taxonomy; ME mapping; turnover monitor; IRAS-exception policy beyond F7) | Still REGISTERED (the owner's rulings). |
| FIN-01 settlement internal-transfer netting | REGISTERED (unchanged). |
| OPS-01 coverage pagination; the bounded-batch row | REGISTERED (measurement-backed, the P278 rule). |
| The BCRS deposit's component disclosure (the tax owner's visibility ruling) | REGISTERED (unchanged). |
| The GitHub branch-protection rows; the z-mirror rebuild; Django 6.1 | The owner's / skipped per instruction. |
| The dev-mirror posture family (published signing key, DEBUG, public admin, non-Secure cookies, TRUSTED_PROXIES, shared demo credentials) | Ignored by design (unchanged). |
