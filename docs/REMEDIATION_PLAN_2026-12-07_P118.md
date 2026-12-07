# Remediation Plan — P118: the claims-registry drift gate (M-06's
# extend-the-gate leg) + the CHANGELOG seed

> **Date:** 2026-12-07 · **Sprint:** P118 · **Session:** 260
> **Source register:** audit 2
> (`docs/Independent_Code_Review_Audit_Report_2026-12-06_2.md`),
> finding **M-06** ("~1.2 MB doc corpus outgrows its 6-surface
> drift gate"), re-validated against the **P117-remediated**
> codebase BEFORE this plan was written (HEAD `2f950bf9`).
>
> **Baseline reproduced before any change:** backend **1952 ×2**
> (58.03s / 49.30s) · vitest **920/920** · tsc 0 · mobile-nav
> **17/17 — the 62nd consecutive verdict: NO TailwindCSS v4
> bug** · the stack live (PG 17 :5432, Redis :6379 PONG, backend
> :8000 login 200, web :3000 307, test DB 37 domain tables,
> backend.log 15 MB — the P117 §7a lesson applied). The workspace
> survived with its processes — the eighth consecutive session.

## 0. The validation ledger

### The finding (audit 2, M-06, verbatim)

> **M-06 — Medium — ~1.2 MB doc corpus outgrows its 6-surface
> drift gate.** P84 gate pins counts on 6 surfaces — genuinely
> effective for that class. Behavioural claims (InvoiceNow ✅,
> WCAG AA, badge scope) rely on prose; 4+ overlapping audit
> reports compete for authority across ~100 status/remediation
> docs. · Impact: Stale-claim risk, slow onboarding, audit
> fatigue. · **Recommendation:** "Promote this report as
> authoritative; archive the rest; **extend drift gate to
> Complete-markers→proof links**; move sprint notes to CHANGELOG
> links." · Confidence: Verified · **Status: Open**

### Re-validation against the P117 tree (this session) — the
### honest state, leg by leg

1. **The corpus measurement — CONFIRMED, and grown.** The five
   surfaces now total **~1.64 MB** (README 427 KB · AGENTS
   347 KB · worklog 604 KB · CLAUDE 175 KB · Architecture 87
   KB), docs/ carries **598 files** (223 REMEDIATION-prefixed
   + 259 session logs + 133 AUDIT/REPORT-prefixed), and the
   README alone carries **607 ✅ markers** — the audit's
   "~1.2 MB / ~100 docs" has grown ~35% in the 15 sprints
   since.

2. **The load-bearing claim sites — CONFIRMED UN-PROVED (the
   real gap this sprint closes).** The README's claims tables
   (§Compliance Features — 10 "✅ Complete" rows; §Technical
   Features — 8 ✅ bullets) carry **zero proof links**: the
   Status column says "✅ Complete" with no pointer to the
   test file, suite or doc that proves it. Yet the proof
   surfaces EXIST and are green: the InvoiceNow claim's proof
   is the 11-file `tests/peppol/` tree + the e2e specs; the
   GST-F5 claim's is `tests/gst/`; the WCAG claim's is the
   P18 contrast-token gates + the axe-scanned e2e flows. The
   audit's exact phrase — "Behavioural claims … rely on prose"
   — is precisely true today.

3. **The count-pin class (P84) — already effective for its
   class** (the audit's own words), extended at P113/P116 — no
   action; the new gate COMPLEMENTS it by pinning the
   marker→proof mapping instead of the counts.

4. **The archival legs (promote-this-report-as-authoritative /
   archive-the-rest / move-sprint-notes-to-CHANGELOG) — the
   honest scoping decision.** The full archival refactor (223
   remediation reports + 259 session logs) is a
   **destabilizing multi-sprint surface** — exactly why every
   plan since P110 has registered it forward. This sprint
   executes the two legs that are safe, self-contained and
   immediately valuable: **the claims-registry gate** (leg 3:
   "extend drift gate to Complete-markers→proof links") and
   **the CHANGELOG seed** (leg 4's landing surface, so future
   sprint notes have the linked home the audit asks for). The
   corpus archival itself stays registered forward, now with
   its landing surface in place.

**Also re-validated this session (the neighboring findings, so
the register stays honest):** no Docker daemon (the live build
proof stays non-executable); PINT-SG official artefacts +
IRAS API filing stay external-service legs; M-08 remains closed
(P111/A-D).

## 1. The design

**A. The claims registry (`docs/CLAIMS_REGISTRY.md`, NEW).**
The machine-checkable map from every load-bearing ✅ Complete
marker in the README's claims tables to its proof surface:
- **The Compliance table's 10 rows** → each row's proof link
  (the test file path(s) or the e2e spec that pins it): SR/ZR
  invoicing + Tax Invoice label + GST reg no. → the invoicing
  + gst test trees; input-tax tracking + F5 auto-generation →
  `tests/gst/`; $1M threshold monitoring → its own test; GST
  F5 + BCRS + InvoiceNow/Peppol → `tests/peppol/` (11 files)
  + the e2e specs.
- **The Technical table's 8 ✅ bullets** → their proof links
  (double-entry integrity → the balance gates; NUMERIC(19,4)
  → the schema pins; real-time GST calc → the preview tests;
  immutable audit trail → `tests/audit/`; WCAG AA → the P18
  contrast gates + the axe-scanned flows; JWT security → the
  auth tree + TOKEN_THEFT_RUNBOOK.md; SQL-First schema → the
  doc-drift gate; the live stack → the e2e runner contract).
- **The registry's shape**: a table — `Claim marker | The
  proof link(s) | The gate that re-executes it`. The proof
  links are REPO PATHS (files that the new gate verifies
  EXIST), so the mapping cannot rot into prose.

**B. The drift gate (`tests/security/test_claims_registry_p118.py`,
~7 tests).** The P84 precedent extended to the marker class:
- every load-bearing "✅ Complete" row in the README's
  Compliance table appears in the registry (the census pin —
  a NEW claim row without a registry entry FAILS);
- every registry proof path EXISTS in the tree (a deleted
  test file breaks the registry loudly);
- every registry row's named gate file exists in the suite
  (the re-execution surface);
- the Technical bullets' registered subset (the WCAG + JWT +
  audit-trail + double-entry claims) carry proof links;
- the registry is linked from the README's claims tables
  (the onboarding path — the audit's "slow onboarding" leg);
- the CHANGELOG exists and its latest entry names the
  current sprint + the badge numbers;
- the authoritative-index note: the audit reports'
  precedence order is stated in the registry's preamble
  (leg 1's lightweight landing — "promote this report as
  authoritative" without the 223-file archival).

**C. The CHANGELOG seed (`CHANGELOG.md`, NEW).** The
Keep-a-Changelog-shaped landing surface for the sprint notes
(leg 4): the P118 entry first, the P110-P117 entries
back-filled from the plans' own one-line summaries, and the
pointer convention — future sprints append here instead of
growing the monolith heads. The README/AGENTS/CLAUDE heads
gain the one-line pointer to it.

## 2. The work items (TDD, RED-first)

- **A1 —** `tests/security/test_claims_registry_p118.py`
  (NEW, ~7 tests) — the RED pins.
- **A2 —** `docs/CLAIMS_REGISTRY.md` (NEW) — the registry.
- **A3 —** `CHANGELOG.md` (NEW) — the seed + the back-fill.
- **A4 —** the README claims tables gain the registry link +
  the heads gain the CHANGELOG pointer; the registry's
  preamble carries the precedence note.
- **A5 —** the plan-validation pass (re-read the registry
  against the live test trees — every proof path opened).

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (1952+7) · vitest 920 · tsc 0 · eslint 0 · ruff 0
· mypy ratchet 690/823 · **e2e:full 81/81 via the runner** (NOT
concurrent with pytest; truncate /tmp/backend.log first — the
§7a lesson) · rls_smoke 13/13 · the corpus gate (manifest
bumped FIRST) · the Docker static gates 51/51 · the env sweep
zero drift · the mobile-nav probe (the 63rd verdict) · the
screenshots (the canonical session-260 set) pixel-verified ·
every registry proof path verified to exist by the gate itself.

## 4. Registered forward (deliberately not executed)

The live Docker build-and-boot proof (daemon-equipped host) ·
the PINT-SG official artefact vendoring + the live AP
round-trip (R1-M-06) · **the M-06 corpus archival itself (the
223-report + 259-log restructure — the multi-sprint surface;
this sprint ships its landing surfaces: the registry + the
CHANGELOG)** · the MFA/TOTP surface · the F7
annual-consolidation mode · the F8 straddling-supplies
computation · IRAS API filing integration · F-13.
