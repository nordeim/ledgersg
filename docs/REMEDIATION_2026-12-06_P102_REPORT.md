# LedgerSG Remediation Report P102 — The PDPA Batch (M-03)

**Date:** 2026-12-06 (session 225 — the sprint executed across two assistant
sessions; the second recovered the interrupted state and closed the gate)
**Plan:** `docs/REMEDIATION_PLAN_2026-12-06_P102.md` (validated against the
codebase before execution — the audit finding re-verified at every layer)
**Scope:** audit report 2's M-03 — the consent records, the DNC clearance
seam, the subject-access export, the retention-floor-aware erasure, the
role-based PII masking, the retention matrix + the token purge; DB-enforced
(schema v1.2.10 → **v1.2.11**)

## 1. The validation (RED-first, every claim re-measured)

**M-03 — CONFIRMED at every layer** (the audit's finding, re-verified before
execution): the word "PDPA" appeared in exactly ONE production file
pre-sprint (the bank serializer's NRIC-masking docstring); no consent/DNC
records, no subject-access export, no masking policy, no retention schedule
while `invoicing.contact` holds names, emails, addresses, UENs — the
blast radius measured BEFORE the change (no existing test pins the contact
email/phone read shape; the e2e Viewer flows are members-surface, not
contacts; the per-run credentials are the substrate Owner).

**The RED run** (the new `tests/security/test_pdpa_p102.py`, 29 cases):
28 RED exactly as designed + **1 pre-green pin** (the 42501 vocabulary
refusal — a live consent row cannot be INSERTed through RLS, the §18
doctrine). The GREEN pass landed the DDL, the models, the service, the
serializers/views/URLs, the middleware flag, the tasks module, the masking
module — **29/29 GREEN**, then the full-suite regression surface was ONLY
the four P91 schema-doc drift gates (the documented doc batch) + the P81
beat-seed pin (the seeded set grows to 4) — zero code regressions.

## 2. The remediation (what landed)

1. **Schema v1.2.11** (`database_schema.sql`): `core.consent_record` (UUID
   pk, org-scoped, the partial unique live-consent index — one live row per
   (contact, purpose, channel); the §21 org-scoped RLS);
   `invoicing.contact.do_not_contact`; `core.role.can_view_contact_pii`
   (FALSE for the Viewer system seed); the audit vocabulary admits
   `CONSENT_GRANT` / `CONSENT_WITHDRAW` / `DATA_EXPORT` / `DATA_ERASE` on
   the two whitelisted entities; the §12 seeds extended; the §13 ladder row.
2. **The service + the endpoints** (`apps/core/services/pdpa_service.py`,
   `apps/core/views/pdpa.py`, `apps/core/serializers/pdpa.py`): the consent
   trio (grant / list / withdraw — can_manage_org-gated), the DNC clearance
   probe (any member; the typed reasons `consent_missing` /
   `do_not_contact`), the always-calm subject-access export
   (can_export_data-gated; POST never GET; a stranger's email returns the
   identical 200 with an empty subject set), the retention-floor-aware
   erasure (the PII redacted, the name anonymised, the IRAS 5-year floor
   keeps the UEN/GST/Peppol identifiers and every anchored financial row;
   the DATA_ERASE audit row carries the redacted field LIST, never the
   values).
3. **The masking** (`common/masking.py` + the invoicing serializers/views):
   the Viewer's contact list/detail reads show masked email/phone/fax
   (`p***@domain` / `9****567`); the write path rejects masked echoes
   (the H-04b doctrine).
4. **The retention matrix + the purge** (`docs/PDPA_RETENTION_MATRIX.md` +
   the NEW standing gate `tests/security/test_pdpa_doc_truth_p102.py` +
   `core.purge_expired_pdpa_tokens` + the daily `pdpa-token-purge` beat):
   the first enforced purpose-expiry row — capability-token rows expired
   more than 30 days past are purged (the P101 tables retained dead rows
   forever pre-P102).
5. **The web surface**: the contacts page's data-subject dialog (the
   consent channel toggles, the do-not-contact switch, the two-step
   erasure with the IRAS-floor disclosure), the Settings "Data & privacy"
   card (the subject-access export with the JSON download), the
   `do_not_contact` field in the contact type + the edit dialog.
6. **The Docker four-piece**: `check_docker_health.py`'s
   `EXPECTED_DOMAIN_OBJECTS` 33 → 34 (+ the self-test seed + the P98
   stack-gate pin), the `02-test-db.sh` version echo (the stale-volume
   drift detector), the orchestrator's `version` subcommand; the compose
   itself unchanged (the PDPA batch reads no new env knobs — the P101
   doctrine, verified by the live sweep).

## 3. The gate (POST-change, all green — closed by the second session)

- backend **1611P/0F/0S ×2** (1575 + 29 the PDPA batch + 7 the pdpa-doc
  truth gate) · vitest **875/875 (108 files)** · tsc 0 · eslint 0/0 ·
  ruff 0 tree-wide · `make lint-mechanical` 0 · `make format-check` 0 ·
  mypy ratchet **639/823** · **e2e:full 74/74 under the per-run generated
  credentials** (70 + the pdpa spec's 4 journeys) · mobile-nav 17/17 +
  translate (the FORTIETH consecutive sprint, no TailwindCSS v4 bug) ·
  rls_smoke 13/13 as `ledgersg_app` · the corpus-truth gate 4/4
  (**1611 · 875 · 74 · badge 2560**) · the env sweep zero drift · the
  schema gates (v1.2.11 header + changelog + the DEPLOYMENT §13 ladder row
  + the §4 count 33 → 34) · the screenshots **873-880** pixel-verified
  (the contacts page with the data-subject buttons, the dialog's consent
  channels, the erase confirm's IRAS-floor disclosure, the privacy card's
  export result, the Viewer's masked contact read, the standing
  dashboard/banking/mobile-nav set — DOM truths asserted per surface).

## 4. The honest notes (the interrupted-state recovery, each fixed + proven)

The first session was cut off mid-sprint (mid docs batch). The second
session's recovery re-measured everything rather than trusting the
interrupted claims — four real defects surfaced and were fixed in-sprint:

1. **The manifest miscount**: the interrupted session wrote `backend: 1604`
   (1575 + 29) — the +7 pdpa-doc truth gate was left out of the arithmetic;
   the live re-count is **1611**, the split `15+59=74` (the first draft
   carried 15+55), the badge 2560. The corpus-truth gate caught both
   (its designed job); the manifest + the six status surfaces were
   corrected together (the P84 doctrine).
2. **The RoleSerializer field gap — the e2e's catch**: the final pdpa e2e
   test failed 73/74 because the roles-list serializer (the roster's own
   data source) did not expose `can_view_contact_pii` — the pytest
   contract batch pinned the masking at the contact seam and the seeds at
   the schema seam, but no test read the flag through the roster surface
   the e2e reads it through. The serializer now carries the field; the
   p88 exact-shape pin updated in the same change (the drift-gate
   convention); the re-run 74/74.
3. **The ratelimit CBV seam — the live 500**: the consent-grant endpoint
   500'd on the live dev server while pytest was green — django-ratelimit's
   decorator wraps `_wrapped(request, *args)`, which the repo's own
   `@api_view` FUNCTION surfaces satisfy but the PDPA views are APIView
   METHODS (self first). The fix: the `is_ratelimited` call at the method
   seam (`_enforce_ip_ratelimit` — increment=True + the Ratelimited raise,
   the decorator's own block contract). All four endpoints then answered
   live.
4. **The interrupted session's mechanical residue**: two E501 lines + a
   black-format drift in `views/pdpa.py` (the 03:15 fix was written but
   the mechanical gates were never re-run before the cut-off); the
   re-run found them, the format applied, the suite re-proven 1611.
   The 03:01 vitest full-run's dead-export failure was the
   interrupted-midfix state (the hook's consumers landed minutes later) —
   the re-run is 875/875.

## 5. The register forward

M-06 (single-source DDL), M-07 (the remaining matrix rows — the
hash-anchored export evidence), M-08 (IRAS ack reconciliation), F-13, MFA
(long-term, per AGENTS.md), the admin unlock console, the web re-send
surface, the breach-notification surface (operator-runbook territory), and
the live Docker build proof (still no daemon in this sandbox).
