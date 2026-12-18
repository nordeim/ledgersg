# LedgerSG P249 — Session 506 Completion Report (2026-12-18)

**Status: COMPLETE — the full certification green.** backend pytest **4388/4388 (exit 0, zero skips)** · vitest **1336/1336** · e2e **86/86** (the 49th consecutive mobile-nav proof) · ruff clean · the mypy ratchet green · all corpus gates green · badge 5810 · `.env.example` zero-drift · **schema rung v1.2.85 applied + stamped on both databases**. **Committed & pushed: main** (remote-verified via the SSH wrapper).

## The wave (audit 1's LSG16-H03 High — the register's heaviest row, per [docs/REMEDIATION_PLAN_2026-12-18_P249.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-18_P249.md))

The distinct **GST InvoiceNow coverage ledger** — the audit's own remedy's first item ("a distinct GST InvoiceNow compliance ledger for sales and purchases, non-Peppol documents, exclusions, due dates, attempts, AP/IRAS evidence, and never-submitted coverage"):

1. **The model** (`gst.invoicenow_coverage_document` — schema rung v1.2.85, the census 46/151 → **47/154**): one row per covered document, BOTH directions (OUTWARD/INWARD), Peppol and NON_PEPPOL channels, the three document types, the supply types, the **earlier-of deadline** (the relevant GST filing date vs the document's own due date — IRAS's rule), the submission facts (submitted_at + evidence_ref), the honest exclusion_reason, the source-document link, the unique identity (org + period + direction + type + reference) — plus the full **RLS posture** (enabled + forced, three org-scoped policies, the P241 shape) and the **P133-class audit trigger** + the §19 emission-whitelist registration.
2. **The service** (`apps/peppol/services/coverage_service.py`): `build_coverage_ledger` (the idempotent materialisation of BOTH directions from the source documents — the Peppol channel + the IRAS evidence ride the transmission log's `iras_submission_id`), `declare_document` (the manual INWARD purchases / the non-Peppol OUTWARD evidence / the exclusions — the typed refusals `coverage_duplicate_document` / `coverage_period_filed`), `coverage_position` (the honest read: the computed-at-read statuses — a row without evidence past its deadline is **OVERDUE_NEVER_SUBMITTED**, the audit's "required documents never attempted" — the totals, the never-submitted gap, the **activation honesty**: `is_configured` is the AP presence, NOT the C5/IRAS activation).
3. **The API** (`GET/POST /api/v1/{org_id}/peppol/invoice-now-coverage/`): the member-open position read (the UEN-claim/break-glass doctrine) + the CanFileGST-gated declaration (the filer's own act).
4. **The honest copy**: the README's row renamed "Peppol B2B transmission (PINT-SG) + the GST InvoiceNow coverage ledger" — the C5/IRAS AP activation and SG Peppol Directory onboarding named as the organisation's own setup, never claimed (the H03 naming ask).
5. **TDD**: 11 rows RED-first, all green (the 7-row service module + the 4-row view module — the member read, the declaration, the typed duplicate refusal, the stranger 403).

Backend **4377 → 4388**; web holds 1336; e2e holds 86; badge 5799 → 5810. The re-pin family: the in-step census re-pins across ~35 prior-rung test modules (the header/banner 1.2.85, the census 47/154, the audit-coverage 41, the policy counts 154), the DEPLOYMENT §13 ladder step, the z-refresh P249 entry, the poster's tiles (the Domain objects 47, the policies 154, the NUMERIC census 65), the version cells 3.99.82.

## The certification state

- The backend full recert: **4388 passed, exit 0** (the sixth run — the earlier runs exposed the re-pin surface: the naive-today invariant [fixed: `timezone.localdate()`], the per-rung census/policy pins, the RLS conformance + the audit-trigger coverage + the §19 whitelist [all satisfied by the rung extension], the lint/mypy gates [the annotations on the new modules]).
- e2e: **86/86** — the 49th consecutive mobile-nav live proof.
- Six screenshots (2907-2912, verified non-blank); `.env.example` zero-drift (SWEEP OK).
- The doc ring: CHANGELOG 3.99.82, the API guide 3.99.54 (the coverage endpoints), the README's honest rename, the version cells, [session_506b_remediator_walk.md](/home/z/my-project/ledgersg/docs/session_506b_remediator_walk.md).

## Remaining (the next session's first items)

- The REGISTERED rows: **the coverage ledger's WEB surface** (the member panel — the settings/reports card reading the position; the P246-P248 family's own pattern: backend first, then the surface), **the logout access-token scoping design**.
- The docker/ z-mirror's in-container verification (the counts read 4388/1336/86, schema v1.2.85).

The register after the wave: **CLOSED** the H03 coverage ledger's backend core; **REGISTERED** the coverage web surface + the logout scoping; **IGNORED** the dev/demo-posture family per the owner's standing instruction (no z_sandbox env changes).
