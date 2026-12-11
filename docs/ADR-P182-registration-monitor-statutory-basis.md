# ADR-P182 — The registration monitor's statutory basis

- **Status:** Accepted (2026-12-11, the P182 cycle)
- **Deciders:** The owner + the P182 sprint (audit report 2's H-02 — the standing register's own head)
- **Context:** `docs/REMEDIATION_PLAN_2026-12-11_P182.md` · audit report 2, H-02 (Authority: the IRAS "Do I need to register for GST" page — the audit's own Verified citation; the rules re-cross-verified at P182 against the audit's citation set)
- **Supersedes:** The P155 monitor design's rolling-365/`>=`/trailing-×4 basis (the docstring's own vocabulary) — NOT the DDL contract (the `gst.threshold_snapshot` table, its CHECK vocabulary, its audit trigger all stand)

## The decision

The GST-registration turnover monitor (P155) moves from a rolling-window heuristic
to the statutory IRAS basis, exactly as audit report 2's H-02 demands. Four rules:

1. **The retrospective test is the completed calendar year, strictly `>`.** The
   statutory basis is the taxable turnover of the CALENDAR YEAR (1 Jan – 31 Dec)
   preceding the evaluation date — not a rolling 365-day window — and the trigger
   is turnover **more than** S$1,000,000 (exactly S$1m does not trigger). The
   application deadline is 30 days after the year's end: the CRITICAL alert
   carries the closing date **30 January** of the following year, and an
   evaluation date past it carries the overdue state (the liability does not
   lapse — the deadline is historical).

2. **Capital-asset sales are excluded from registration turnover.** A sales
   document line posted against a `FIXED_ASSET`-sub-typed GL account (the seeded
   COA vocabulary: 1510 Office Equipment, 1520 Furniture & Fittings, 1530
   Computer Equipment) is a capital-asset sale: IRAS excludes it from the
   registration turnover. It is **NOT** excluded from the F5 boxes — the
   return's own statute is different (GST remains due on a standard-rated
   capital-asset sale; the F5/F7 compute is untouched). The exclusion applies to
   the statutory calendar-year read and to the rolling run-rate alike (a one-off
   equipment sale must not inflate a run-rate either); credit notes against
   capital-asset lines net through the existing sign column. The excluded amount
   is disclosed in the payload (`capital_assets_excluded`), never silently
   dropped.

3. **The prospective test is the operator's own evidenced declaration.** IRAS's
   prospective liability arises when the operator can reasonably **expect**
   turnover to exceed S$1m in the next 12 months — an expectation that must be
   supported (the signed-contracts class of evidence). LedgerSG will not invent
   the expectation (the P155 refusal-to-invent doctrine): the trailing-90-day ×4
   annualisation is RETIRED from the WARNING band and survives only as disclosed
   run-rate information. The WARNING driver is the operator-declared forecast —
   a 12-month amount + a REQUIRED evidence basis + an effective window — declared
   through the P157 policy surface
   (`PUT /api/v1/{org_id}/settings/policies/gst_registration_forecast/`,
   CanManageOrg-gated, validator-checked, the §11a DB audit trigger landing the
   change row: the declaration itself is evidence, its trail is immutable). The
   trigger is strictly `>` S$1m and only while the evaluation date falls within
   the declaration's effective window.

4. **The rolling run-rate is informational only.** It drives the WATCH notify
   band (`>=` 80% — the audit's own notify-at-80% remedy, a courtesy
   notification, never a statutory determination) and nothing else. A mid-year
   rolling crossing without forecast evidence produces WATCH at most — the
   statutory levels (CRITICAL/WARNING) are evidence-based only.

## The level mapping (the DDL's own CHECK vocabulary, unchanged)

| Level | Driver | Basis |
|---|---|---|
| CRITICAL | `statutory_cy_taxable > S$1m` | the completed calendar year, capital-asset-excluded, strict `>` |
| WARNING | declared forecast `> S$1m`, effective | the operator's evidenced declaration |
| WATCH | rolling run-rate or forecast `>= 80%` | the notify band (inclusive) |
| NONE | otherwise | — |

## The data shape

- **Schema rung v1.2.48 (ADDITIVE-ONLY):** `gst.threshold_snapshot` gains
  `statutory_cy_revenue NUMERIC(12,4) NOT NULL DEFAULT 0` (the statutory basis
  amount) and `forecast_amount NUMERIC(12,4)` (nullable — the declaration that
  drove the level, NULL when none). No new tables, no new policies — the census
  holds at 129/39/34; `rolling_12m_revenue` keeps its true name (the run-rate);
  `threshold_pct` is redefined to the statutory calendar-year pct (its own
  column comment "the retrospective basis" stays TRUE — the calendar year IS
  the retrospective basis now).
- **The declared forecast** rides `core.organisation_setting` (the P157
  key-value seam) under `gst_registration_forecast`:
  `{"forecast_12m_amount", "basis" (REQUIRED, 8–200 chars — the evidence), "effective_from", "effective_to" (a window ≤ 366 days), "declared_at" (server-stamped)}`.

## Alternatives considered

- **Keep the rolling window, widen the trigger** — rejected: it bakes the wrong
  statute into a compliance surface; H-02 calls it "false statutory guidance in
  both directions".
- **A new append-only forecast table (schema rung with a new table + RLS +
  audit trigger)** — rejected this cycle: the §11a DB audit trigger on
  `core.organisation_setting` already lands the change row (the evidence
  trail), the P157 registry is the established declaration seam, and a new
  table is disproportionate to the surface. Re-open if declarations become
  high-volume or need row-level lifecycle.
- **Auto-deriving the prospective expectation from pipeline data (opportunity
  quotes annualised)** — rejected: the refusal-to-invent doctrine; the IRAS
  expectation is the operator's own evidenced statement.

## Out of scope (registered, not decided here)

- The reverse-charge and overseas-vendor registration regimes (the audit's
  "assess separately" note) — the monitor's target class is the domestic
  unregistered SMB; the regimes need their own ADR.
- Box 13's GL sourcing (H-03/AUD-06) — a separate statutory redesign with its
  own product surface; the forward register's #2.
