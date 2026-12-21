# REMEDIATION PLAN — P277 (2026-12-20, session 560): the app-role lane's full-family sweep + the rolling-sales card's display honesty

> **The register's two actionable rows.** The P276 completion report
> named "the app-role lane's BROADER extension (the full-family sweep
> beyond the four pinned families)" as the next wave's candidate; the
> re-audit of the eight reports found no new findings beyond the
> register — and report 7's LSG27-M09 has a display-honesty arm that
> is actionable without the statutory-monitor product ruling (the
> same split as P275's F7 display wave).

## §0 The inputs and the validation pass (this wave's own ledger)

| Input | Class | The validated disposition |
| --- | --- | --- |
| The standing register of P276 (`docs/P276_session558_completion_report.md` §"The register after P276", re-read in full) | Register | Every row re-validated THIS cycle: the **z-mirror rebuild** — the owner's (no feedback received) → stays REGISTERED. The **Django 6.1 upgrade** — the owner's instruction: skip → stays REGISTERED. The **app-role lane's broader extension** — **TAKEN (Wave A)**. The **rolling-quarter turnover basis** — the display-honesty arm is **TAKEN (Wave B)**; the statutory monitor itself (calendar-year + prospective bases — LSG27-M09's deeper product ask) stays REGISTERED (a tax-owner ruling). The **cohort/transaction-date ruling, the stored mixed-supply classification, the adjustment-posting workflow, the retention/cascade design, the IRAS-exception policy beyond F7, the coverage-rebuild batching at SCALE, the GitHub metadata rows** → stay REGISTERED. |
| The 8 independent audit reports (`2026-12-20_1..8`) | Re-audit | Re-validated against the P276 tree: every report-named OPEN/PARTIAL finding is remediated (P274's convergence + P275/P276's families) or REGISTERED. R3's mixed-currency monitor ask re-verified at source: the monitor sums the BASE-currency columns (`base_total_amount`/`base_total_gst`) — remediated. LSG27-M09's formula arm (the 366-day inclusive window, the document-totals basis, the no-prospective-evidence) remains REGISTERED (the statutory monitor ruling); its DISPLAY arm (the card's "GST Threshold" title + the compliance-green `SAFE`) is this wave's Wave B. |
| The P276 tree's own gates | Baseline | pytest 4717 / vitest 1372 / e2e 86 (the 41st consecutive mobile-nav proof) / tsc 0 / eslint 0/0 / ruff 0 / mypy holds 3428 / schema v1.2.91 / census 48/157 / badge 6175 — re-measured as this wave's baseline before any change. |

## §1 The remediation waves (executed in this order)

### Wave A — the app-role lane's full-family sweep (the register's own next-wave candidate)

- **A1 (RED first):** `apps/backend/tests/security/test_app_role_full_family_p277.py` — the structural matrix, rows: (a) **the census** — every table in the FORCE RLS family (the 41 tables with `org_id`-keyed policies across core/gst/journal/invoicing/banking) carries an active `rls_select` policy AND `relrowsecurity` (a dropped policy or a lost FORCE flag surfaces as a named row, never a silent regression); (b) **the grant matrix** — the APP role holds SELECT on every family table (the §15 grant sweep, catalog-based); (c) the family census COUNT is pinned (41 — a new tenant table without its policy refuses the count gate, forcing the registration).
- **A2 (RED first, the seeded extension):** the same module's seeded rows — the cross-tenant invisibility + the tenant-window visibility for **four more audit-critical families** (beyond P276's four): `gst.settlement_allocation`, `banking.bank_transaction`, `journal.entry`, `gst.peppol_transmission_log` — the OWNER connection seeds via the ORM, the APP connection probes (the P160/P174 two-connection convention; the module owns its committed-world cleanup, the P179 idiom).
- **A3 (GREEN):** the matrix module; the seeded families ride the existing fixtures where the models allow (settlement allocations via the P239 lane's own builders; bank transactions; journal entries via the house journal builder; the transmission log directly).

### Wave B — the rolling-sales card's display honesty (LSG27-M09's display arm)

- **B1 (RED first):** `apps/web/src/app/(dashboard)/dashboard/__tests__/rolling-sales-card-p277.test.tsx` — rows: (a) the card's title reads **"Rolling 12-month sales"** (never "GST Threshold" — the statutory-sounding name over a non-statutory formula); (b) the card carries the basis callout — `rolling_sales_non_statutory` — naming the IRAS test ("IRAS uses the calendar-year taxable-turnover test — this card is the rolling sales view, not the statutory monitor"); (c) the `SAFE` member renders the **information tone** (slate/muted, never the compliance green of the statutory family); (d) the WARNING/CRITICAL members keep their amber/red semantics unchanged; (e) the UNAVAILABLE member is unchanged.
- **B2 (GREEN):** the dashboard client's card block (the title, the status chip's tone map, the basis callout reading the P209 `gst_threshold_basis` key the backend already sends); the backend member stays UNCHANGED (the data honesty landed at P209 — this wave is the display's own honesty).
- **B3 (the doctrine note):** the statutory turnover monitor (calendar-year + prospective bases — LSG27-M09's deeper ask) stays REGISTERED: a tax-owner ruling on the IRAS basis this product exposes as "the registration test".

## §2 The P276 REGISTERED items — the re-validation ledger

| P276 REGISTERED item | This wave's disposition |
| --- | --- |
| z-mirror image rebuild | Still REGISTERED (the owner's; no feedback received). |
| Django 6.1 upgrade | Still REGISTERED (the owner's instruction: skip). |
| The app-role lane's broader extension | **TAKEN (Wave A)**. |
| The statutory turnover monitor (the rolling-quarter basis) | The display arm **TAKEN (Wave B)**; the monitor itself stays REGISTERED (the tax-owner ruling). |
| The cohort/transaction-date ruling; the stored mixed-supply classification; the adjustment-posting workflow; the retention/cascade design; the IRAS-exception policy beyond F7; the coverage-rebuild batching at SCALE; the GitHub metadata rows | Still REGISTERED. |

## §3 The open decisions (this wave's own calls, made per the mandate)

1. **The structural matrix is catalog-based (not row-seeded) for the long tail**: seeding rows in all 41 families would duplicate the ORM builders' own surface for marginal fence evidence — the catalog check (policy present + FORCE + grant) is the honest structural pin, while the SEEDED proof extends to the four audit-critical families where a fence break is consequential (money, allocations, the journal, the transmission trail).
2. **The census count is pinned at the measured 41**: a new tenant table without its policy must REFUSE the gate (the count forces the registration — the same doctrine as the corpus-truth gates).
3. **The `SAFE` member's tone is slate/muted (the information tier)**, matching the TIMING_UNKNOWN precedent — an honest unknown, never a compliance green; the utilization bar and the WARNING/CRITICAL arms keep their existing colors.
4. **No schema rung this wave**: the lane and the card are read/display-side (the schema holds v1.2.91).

## §4 The gates after (the wave's own acceptance)

pytest **4717 → ~4728** (the full-family module's ~11 rows: the census + grant matrix + the 4 seeded families' visibility/window rows) · vitest **1372 → ~1377** (the rolling-sales card module's ~5 rows) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds 3428 · schema HOLDS **v1.2.91** · census HOLDS 48/157 · the corpus re-pin rides the measured counts.
