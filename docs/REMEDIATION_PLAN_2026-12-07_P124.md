# Remediation Plan — P124: the F5-panel FX-fallback note (the P120 disclosure's surface half)

> **Date:** 2026-12-07 · **Sprint:** P124 · **Session:** 266
> **Source register:** audit 2's H-02 / audit 1's L-02, landed
> backend-side in P120; the forward register's top item since P122
> ("the F5-panel UI note for the fallback count" —
> docs/REMEDIATION_PLAN_2026-12-07_P123.md §4, the last open piece of
> the P120 story). Re-validated against the **P123-remediated**
> codebase (HEAD `2d1826cd`, schema v1.2.24) BEFORE this plan was
> written.
>
> **Baseline reproduced before any change:** backend **2059** (run 1,
> 58.08s; the ×2 confirmation rides the post-change gate) · tsc 0 ·
> mobile-nav **17/17 — the SEVENTY-FOURTH consecutive verdict: NO
> TailwindCSS v4 bug** · the stack survived with its processes (the
> THIRTEENTH consecutive session: PG 17 :5432, backend :8000 health
> 200, web :3000).

## 0. The validation ledger

**The seam (verified live, all four legs):**

1. **The problem (audit 2's H-02 wording):** `get_f5_box_amounts`
   reads `SUM(COALESCE(NULLIF(dl.base_line_amount, 0), dl.line_amount))`
   — unstamped (pre-P82 or direct-created) rows silently fall back to
   the TRANSACTION-currency column with no signal to the filer; for
   an FX document that misstates every SGD box. The audit's fix: "make
   the fallback loud (count + surface)".
2. **The count half — SHIPPED in P120:** the compute counts the
   fallback rows (`legacy_fallback_rows`), persists them on
   `gst.return` (schema lines 825 + 5082), logs the disclosure
   (`[f5-compute] N legacy fallback row(s) … the SGD statutory boxes
   may be misstated`), and the serializer exposes the field
   (`gst/serializers.py:450`).
3. **The surface half — STILL MISSING (this sprint):** the web F5
   panel (`F5BoxesPanel` in reports-client.tsx) renders the P108/E
   warning banners, the P108/D de-minimis note and the P109/D
   apportionment card — but NOT the fallback count. The typed client's
   `GSTReturnDetail` (`hooks/use-reports.ts:166`) has
   `net_gst_de_minimis` + `warnings` + `apportionment` but no
   `legacy_fallback_rows`: the filer who expands "View boxes" sees the
   misstatable numbers with no note. The first web-source sprint
   since P120 lands it.

## 1. The design (web-only; schema v1.2.24 UNCHANGED)

- **The typed client:** `GSTReturnDetail` gains
  `legacy_fallback_rows: number` (the backend always sends it — the
  field is required, not optional). The three existing test mock
  payloads in reports-page.test.tsx gain the field in-step (0/3 per
  the scenario).
- **The panel:** after the de-minimis note, before the apportionment
  card, a warning-class note (the P108/E banner pattern — border +
  bg tint + `text-warning`) rendered ONLY when the count > 0:
  `data-testid="f5-fallback-note"`, carrying the count and the
  audit's own consequence wording (transaction-currency fallback may
  misstate the SGD statutory boxes) + the action (re-issue/stamp the
  documents, then recompute). Zero fallback rows → no note (the
  panel stays clean for the normal case).
- **The tests (TDD RED-first):** a new vitest case in
  reports-page.test.tsx — the payload with `legacy_fallback_rows: 3`
  renders the note with the count + the consequence text; a payload
  with 0 renders NO note. RED first (the field + the note do not
  exist), then the two edits, then GREEN.
- **No e2e change:** the note's trigger data (unstamped legacy rows)
  cannot be produced through the API surface legally (the P82/P95
  stamping covers every legal path — the audit's own note: only
  legacy rows and out-of-band writers produce the shape), so the e2e
  count stays 81 and the vitest suite carries the disclosure. The
  backend is untouched: no pytest change (2059 holds), no schema
  rung (v1.2.24 holds), 35/117 unchanged.

## 2. The work items (TDD, RED-first)

- **A1 —** the RED test (reports-page.test.tsx: the note renders
  with the count; no note at 0).
- **A2 —** the two web edits (the `GSTReturnDetail` field + the
  panel note), the in-step mock updates.
- **A3 —** the docs: DEPLOYMENT (the P124 preamble), CHANGELOG, the
  manifest + the six surfaces, README (v0.8.9 + the web row), the
  AGENTS/CLAUDE heads (CLAUDE 2.121.0), the API guide (3.58.0 — the
  documented `legacy_fallback_rows` field now surfaced in the web
  panel too), both posters, the sandbox skill §8 numbers, the
  `.env.example` P124 entry (no new variable — re-verified), the
  worklog, the session_266 log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2059** — backend untouched) · vitest **921+** (the
new case + the in-steps) · tsc 0 · eslint 0 errors · ruff 0
tree-wide · mypy ratchet ≤684 (no backend change) · **e2e:full
81/81 ×2** (truncate /tmp/backend.log first) · rls_smoke 13/13 · the
corpus gate (manifest bumped FIRST) · the Docker static gates · the
env sweep · the mobile-nav probe (the SEVENTY-FIFTH verdict) · the
screenshots (the session-266 set — including the reports GST F5
panel) · the schema gates (v1.2.24 header unchanged — no rung this
sprint).

## 4. Registered forward (deliberately not executed)

The fallback-row exclusion/gating legs (data remediation) · H-03
MFA/TOTP + step-up (the long-term register) · M-02 the
BDR/Tourist-Refund disclosure decision · M-03 the audit-coverage
extension (audit 1's next roadmap Medium) · M-04 the superadmin
central helper · the stamp-before-status reorder (the §11e
full-freeze enabler) · the M-06/L-06 doc archival · H-05 the
changed_fields window disclosure (audit 2's remaining P1) · audit-2
M-04/M-05/M-07 · F-13 · the IRAS primary-source re-verification of
the catalogue (when the sandbox can reach IRAS) · the live Docker
build proof · the live InvoiceNow AP round-trip · IRAS API filing.
