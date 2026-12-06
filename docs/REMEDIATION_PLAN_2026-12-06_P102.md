# LedgerSG Remediation Plan P102 — The PDPA Batch (M-03: Consent Records + the DNC Seam, the Subject-Access Export, the Retention-Floor-Aware Erasure, the Role-Based PII Masking, the Retention Matrix + the Token Purge)

**Date:** 2026-12-06 (session 225)
**Inputs:** the two independent audit reports (`..._2.md` §M-03 — the register item re-validated in code this session; `..._1.md` §3/§5 context) — plus the P101 report's forward register (§5)
**Prior:** P101 (`aac80872` + `45e67a60` + the session-224 log commit `b29b7090`, pushed; the account-security batch / A14, schema v1.2.10)
**Doctrine:** every finding re-verified in code BEFORE this plan was written; every fix lands RED-first; the SQL-First architecture (schema v1.2.10 → **v1.2.11** this sprint); `skills/` excluded from every gate.

## 0. The environment + the baseline (re-verified this session)

The surviving-stack re-entry (no recycle loss): PG 17 rootless on 5432, Redis on 6379,
the backend dev server on :8000 answering `/api/v1/health/`, the rls server on :8001,
the web dev server on :3000. The live DB carries the P101 state
(`core.password_reset_token` + `core.email_verification_token` present; 7 orgs /
the e2e-run residue rows). **Baseline BEFORE any change:** pytest
**1575P/0F/0S (42.85s — exactly the P101 recorded state)**. Local == origin/main at
`b29b7090` (the pull brought in the post-P101 session-224 log commit), tree clean.

## 1. The audit validation (the register item, in code, TODAY)

**M-03 (report 2, Medium/Open-Reasoned: "No dedicated PDPA surface evidenced") —
CONFIRMED at every layer this session:**

1. **No consent/DNC records anywhere.** Repo-wide grep for
   consent/dnc/do-not-call/retention/erasure/data-portability across
   `apps/backend/apps`, `database_schema.sql`, and `apps/web/src`: zero domain hits
   (the only hits are the IRAS 5-year comments on `audit.event_log` and one
   peppol-task housekeeping sweep). The word "PDPA" appears in exactly ONE production
   file — the `bank_account.py` serializer's NRIC masking docstring.
2. **Contacts are the PII trove with no subject-rights surface.**
   `invoicing.contact` (DDL `database_schema.sql:1002-1049`) holds name,
   company_name, legal_name, uen, gst_reg_number, email, phone, fax, website, four
   address lines + city/state/postal, peppol_id, and free-text notes — and the only
   controls over it are CRUD and the §12 RLS tenant scoping. No subject-access
   export (an individual cannot obtain the data held about them), no correction-
   beyond-ordinary-CRUD report, no erasure/anonymisation surface.
3. **No masking policy beyond the single H-04b seam.** The NRIC PayNow mask
   (`apps/banking/serializers/bank_account.py:23-30`) is a file-local helper —
   no central masking module, no role-aware application, nothing for the contact
   surface: a Viewer (read-only reports role, every manage flag false) reads every
   customer's full email/phone/address today.
4. **No PII retention schedule.** `core.role` seeds carry `can_export_data`
   (used by zero PDPA surface — only reporting-adjacent tests set it); the
   P101 capability tables (`password_reset_token`, `email_verification_token`)
   retain every expired/revoked row forever (records-not-rows doctrine, but
   nothing ever sweeps them — retention limitation is unpinned); no matrix
   reconciles the PDPA retention-limitation duty against IRAS's 5-year floor
   (the schema's own comments state the floor: `database_schema.sql:100`,
   `:1596`, `:1642`, `:4050`).

**The seam map (all read this session):** `invoicing/contact` DDL + the §12 generic
tenant RLS loop (`database_schema.sql:2578-2622` — the VALUES list the new table
joins), the P101 token-table DDL block (`:4440-4530` — the style this plan
mirrors), `audit.event_log`'s action CHECK (`:1609-1617`, 17 words) and
`append_event`'s entity-shape whitelist (`:4266-4275` — the emission gate the
new entities join), `apps/core/models/contact.py` + `role.py` + the TenantModel
convention, `apps/invoicing/serializers.py` (the Contact list/detail/create/update
shapes), `apps/invoicing/views.py` (`require_permission` — the role-flag gate) +
`apps/invoicing/urls.py` (the contacts surface), `common/middleware/tenant_context.py`
(`_get_org_role` — the 13-flag dict the new flag joins), `apps/core/views/auth.py:325-340`
(the /me org-role flags), `apps/peppol/tasks.py` (the `@shared_task` + housekeeping
sweep pattern), `tests/conftest.py` (`create_test_contact`) +
`tests/test_viewer_gates_p14.py` (`_org_with_role` — the role-fixture pattern),
`tests/security/test_account_security_p101.py` (the RED-file doctrine this plan
follows), and the web seams (`use-contacts.ts`, the contacts page +
`contacts-client.tsx`, the settings card family, the vitest/playwright configs).

**Blast radius, measured BEFORE the change:**
- **Masking** — the Viewer contact reads: `test_viewer_gates_p14.py` asserts only
  403s on POST/DELETE (no read-shape pin to move); the e2e suite's Viewer flows are
  the members-roster + invitations surfaces (not contacts), and the per-run
  credentials are the substrate Owner (full PII — no e2e pin can break);
  `mobile-nav-ci.spec.ts:63` carries `contact_email: ""` (empty — unaffected).
- **The /me payload** — the role-flags dict gains ONE additive key
  (`can_view_contact_pii`); the frontend fixtures mock their own payloads
  (additive fields break nothing — the P101 `email_verified` precedent).
- **The role seeds** — `core.role` gains a column (ALTER IF NOT EXISTS + the seed
  INSERTs extended); the five system-role rows are re-seeded idempotently on every
  fresh load; the Viewer seed flips to FALSE — no test asserts the Viewer's
  contact-read shape today (verified above).
- **The contact envelope** — the consent summary + `do_not_call` are ADDITIVE
  serializer fields; the contact picker (invoice form) reads name/contact_type
  (unmasked by design — the mask covers email/phone/fax only).
- **The audit vocabulary** — four new action words (additive, the P101
  precedent); `append_event`'s whitelist gains two org-bearing entity tables —
  the non-vocabulary refusal (42501) stays pinned.
- **pytest** — no existing test creates consent records or asserts the contact
  email/phone read shape; the P91 schema-doc drift gates will surface the
  documented doc batch (the DEPLOYMENT §4 count 33 → 34 + the §13 ladder row +
  the runbook's counts) — the gate working as designed.

## 2. The design (validated against every surface above)

**Scope — the M-03 five (the audit's own fix list: "inventory, consent, DNC seam,
export/erase, role masking, retention matrix vs the 5-year IRAS floor"; the
DPO/policy/breach-notification organisational obligations stay operator-side —
documented in the matrix, not built as product):**

1. **Consent records (the consent-obligation seam).** `core.consent_record`
   (org-scoped, `contact_id` FK): `purpose` CHECK (MARKETING today —
   transactional purpose is statutory/by-contract, consent not required),
   `channel` CHECK (EMAIL/SMS/PHONE), `granted_at`, `source` (the capture
   channel), `withdrawn_at` + `withdrawn_reason`, one LIVE consent per
   (contact, purpose, channel) — a fresh grant supersedes (the P101
   one-live-token precedent, the partial unique index backstops the race).
   Endpoints: `POST /api/v1/{org}/contacts/{id}/consents/` (grant —
   can_manage_org), `GET .../consents/` (the live + history view — any org
   member), `POST .../consents/{consent_id}/withdraw/` (can_manage_org —
   withdrawal is a RECORD, never a row delete). The grant/withdraw emit the
   `CONSENT_GRANT` / `CONSENT_WITHDRAW` audit rows.
2. **The DNC clearance seam.** `invoicing.contact` gains `do_not_contact`
   BOOLEAN NOT NULL DEFAULT FALSE — wait, name it what it IS: the org's own
   suppression list. `marketing_clearance(contact, channel)` = a LIVE marketing
   consent for that channel AND NOT `do_not_contact`. Endpoint:
   `GET /api/v1/{org}/contacts/{id}/marketing-clearance/?channel=EMAIL|SMS|PHONE`
   → `{cleared: bool, reasons: [...]}` — the typed reasons
   (`consent_missing`, `do_not_contact`). The DNC Registry check itself is the
   operator's statutory duty (the SSO DNC registry) — the seam documents it and
   carries the org-side truth the check starts from; no external API is called
   (none exists in the product's egress allowlist — A15's doctrine).
3. **The subject-access export (the access + portability surface).**
   `POST /api/v1/{org}/pdpa/subject-access/` `{email}` (POST not GET — the
   identifier never lands in a URL or the audit `request_path`). Response: the
   individual's holdings — every contact matching the email (the full PII
   profile), their consent history, their document headers (number/type/dates/
   totals), their payment headers, and the audit rows referencing them —
   machine-readable JSON (the portability copy). ALWAYS-CALM: a stranger's
   email returns the SAME 200 with an empty subject set (no enumeration — the
   P101 doctrine). Gated on `can_export_data` (the role flag that finally gets
   its PDPA consumer). Emits the `DATA_EXPORT` audit row per matched contact.
4. **The retention-floor-aware erasure.** `POST /api/v1/{org}/contacts/{id}/erase/`
   (can_manage_org, ratelimited): the PII columns are REDACTED (email, phone,
   fax, website, the four address lines, city/state/postal, notes → NULL;
   name → `Anonymised <id8>`; company_name/legal_name → NULL), `is_active` →
   FALSE, consents withdrawn en bloc, `do_not_contact` stays (a suppression is
   itself retained — the suppression list's purpose). **The IRAS floor keeps
   what it must:** uen, gst_reg_number, peppol_id, credit-limit/AR-AP links,
   and every document/payment/journal row the contact anchors — the 5-year
   record-retention obligation overrides erasure for the accounting content
   (the matrix's reconciliation row). The `DATA_ERASE` audit row carries the
   redacted field LIST, never the values (an audit trail that re-stores the
   erased PII would defeat the erasure).
5. **Role-based PII masking (the H-04b class, generalised).**
   `common/masking.py` (the ONE module: `mask_nric` moved from the bank
   serializer, + `mask_email` [local-part first char + *** + domain] +
   `mask_phone` [first char + *** + last 3, the NRIC style]); `core.role` gains
   `can_view_contact_pii BOOLEAN NOT NULL DEFAULT TRUE` (seeds: Owner/Admin/
   Accountant/Bookkeeper TRUE, Viewer FALSE) — the middleware's role dict +
   the /me payload carry it (additive). The contact list/detail serializers
   mask email/phone/fax when the requesting member's role lacks the flag; the
   write paths (create/PATCH) REJECT values containing `*` (the masked echo —
   the H-04b doctrine, now enforced for contacts too).
6. **The retention matrix + the first enforced rows (the accountability
   artefact + the purge).** `docs/PDPA_RETENTION_MATRIX.md`: the PII inventory
   (every table holding personal data — its columns, purpose, legal basis),
   the retention/erasure schedule (the IRAS 5-year floor rows vs the
   purpose-expiry rows), the reconciliation of erasure requests against the
   floor, the DNC-registry operator duty, and the breach/DPO organisational
   obligations — pinned to the schema by a NEW standing gate
   (`tests/security/test_pdpa_doc_truth_p102.py`: every table the matrix names
   exists in `database_schema.sql`; the counts agree; the drift class is
   structurally impossible — the P84 corpus-truth doctrine). The first enforced
   purpose-expiry row: `purge_expired_pdpa_tokens` — the beat task sweeping
   `password_reset_token` + `email_verification_token` rows expired+used/revoked
   more than 30 days past (records-not-rows stays for LIVE rows; the sweep
   runs daily; unit-pinned).

**The DB enforcement (the repo's CHECK doctrine):** the audit vocabulary extends —
`action` CHECK gains `CONSENT_GRANT`, `CONSENT_WITHDRAW`, `DATA_EXPORT`,
`DATA_ERASE` (additive, the idempotent DROP + re-ADD with the extended list);
`append_event`'s entity-shape whitelist gains `('invoicing', 'contact')` and
`('core', 'consent_record')` — both org-bearing rows, the org derivation stays a
live whitelisted subject. The new table joins the §12 generic tenant RLS loop
(SELECT/INSERT/UPDATE/DELETE org-scoped); `consent_record` keeps NO delete policy
in the app layer (withdrawal stamps, never deletes — but the RLS loop grants
DELETE org-scoped like every tenant table; the service layer never uses it).

**The serializer/API surface:** ADDITIVE only — new endpoints, new fields
(`do_not_contact`, the consent summary on the contact envelope, the masked
reads for the pii-blind role); no existing response shape changes (the mask is
the one intentional change, and it is the remediation).

## 3. The plan (TDD, RED-first) — the ToDo list

### T1 — schema v1.2.11: the consent table, the two columns, the vocabulary

- [ ] `core.consent_record` DDL (the org-scoped shape: UUID pk, org_id FK
      CASCADE, contact_id FK CASCADE, purpose/channel CHECKs, granted_at,
      source, withdrawn_at, withdrawn_reason, timestamps, the
      `trg_consent_record_updated_at` trigger, the one-live-consent partial
      unique index, the §12 loop membership, the table COMMENT naming the M-03
      contract).
- [ ] `invoicing.contact` + `do_not_contact BOOLEAN NOT NULL DEFAULT FALSE` +
      the idempotent ALTER block (the P99/P100/P101 convention).
- [ ] `core.role` + `can_view_contact_pii BOOLEAN NOT NULL DEFAULT TRUE` + the
      ALTER block + the five seed INSERTs extended (Viewer FALSE).
- [ ] The action CHECK re-created with the four new words (idempotent DROP +
      re-ADD, both legacy constraint names on the drop list — the P101
      convention) + `append_event` CREATE OR REPLACE with the extended
      whitelist (`('invoicing','contact')`, `('core','consent_record')`).
- [ ] The header Version → **1.2.11** + the VERSION CHANGELOG entry (the P18
      gate derives the header — they must agree). **Both databases re-loaded
      from the file** (the full-wipe convention); the substrate re-bootstrapped.

### T1-RED — the contract file (`tests/security/test_pdpa_p102.py`)

- [ ] The consent contract: the grant creates the live record; a second grant
      supersedes (the first is revoked — the one-live-consent index); the
      withdraw stamps + the reason; the list shows live + history; the Viewer
      cannot grant/withdraw (can_manage_org) but CAN read; the grant/withdraw
      emit the audit rows (entity = the consent record).
- [ ] The DNC clearance contract: EMAIL cleared with a live consent; SMS
      blocked by `consent_missing`; any channel blocked by `do_not_contact`
      (the typed reasons in the response).
- [ ] The subject-access contract: the report carries the contact's PII fields,
      the consent history, the document + payment headers for a matching email;
      the `DATA_EXPORT` audit row lands; a stranger's email → the same calm
      200 with an empty set; the Viewer (can_export_data=false) → 403.
- [ ] The erasure contract: the PII columns are NULL + the name anonymised +
      is_active false + the consents withdrawn; the documents/payments survive
      with the anonymised row (the IRAS floor: uen/peppol_id retained); the
      audit row carries the field LIST not the values; a can_manage_org gate;
      the second erase → calm idempotent (or the typed already-erased).
- [ ] The masking contract: the Viewer's contact list/detail show masked
      email/phone (`j***@…` / `9***…` shapes) while the Accountant's show the
      full values; a masked echo through PATCH is REJECTED (the `*` guard);
      `mask_email`/`mask_phone`/`mask_nric` unit-pinned (the moved NRIC mask
      byte-identical — the bank serializer's tests stay green through the
      re-export).
- [ ] The retention purge: expired+used/revoked tokens older than 30 days are
      deleted; the LIVE ones survive; the task is idempotent (the beat wrapper).
- [ ] The schema shape: the four new action words in the CHECK; the two
      whitelist entries; `append_event` accepts `CONSENT_GRANT` on
      `core.consent_record` and `DATA_EXPORT` on `invoicing.contact` and still
      REFUSES a non-vocabulary action (the 42501 pin); the one-live-consent
      index present on a fresh load.

### T2 — the Python truth: the service seams

- [ ] `apps/core/services/pdpa_service.py` (the new service): grant_consent /
      withdraw_consent / list_consents / marketing_clearance /
      subject_access_export / erase_contact — each transactional, each with
      the typed-error discipline; the audit emissions at the service seam (the
      P96 doctrine).
- [ ] `apps/core/tasks.py` (the new task module):
      `purge_expired_pdpa_tokens` (`@shared_task`, the 30-day grace constant)
      + the beat registration (the peppol housekeeping pattern).
- [ ] `common/masking.py` + the bank serializer's `_mask_paynow_id`
      re-exported through it (the dedupe); the contact serializers' masked
      reads (the request role via the serializer context) + the write-path
      `*` guard.
- [ ] The views + serializers + URLs: the consent trio + the clearance probe
      + the subject-access export (`apps/core/urls/pdpa.py` mounted at the
      org root — `POST pdpa/subject-access/`) + the erase action on the
      contact detail; `require_permission` gates (can_manage_org /
      can_export_data) + the ratelimit decorators on the export + erase
      (the LOGIN_RATELIMIT settings doctrine — budgets as settings values).
- [ ] The middleware role dict + the /me payload gain `can_view_contact_pii`
      (additive); the Contact model's `do_not_contact`; the ConsentRecord
      model (unmanaged, the `"core"."consent_record"` mapping); Role's
      `can_view_contact_pii`.

### T3 — the web surface (the subject-rights UI)

- [ ] The contacts page: the consent state column (the live marketing-consent
      badge) + the edit dialog's "Data subject" section (the marketing-consent
      channel toggles — grant/withdraw — and the `do_not_contact` switch,
      can_manage_org-gated) + the erase confirm dialog (the anonymisation copy
      with the IRAS-floor disclosure — a two-step confirm).
- [ ] The Settings "Data & privacy" card: the subject-access export (the email
      input → the JSON download/preview) + the retention-matrix link + the
      can_export_data gating from the /me flags.
- [ ] vitest: the consent surface + the erase dialog + the export card + the
      masked-email/phone rendering (the pii-blind role) — the a11y/flow
      conventions of the P101 page batch.
- [ ] e2e (`e2e/pdpa.spec.ts`, backend-gated like every live spec): the
      consent grant → clearance probe round-trip, the export download for the
      per-run user's own contact, the erase journey (the throwaway contact —
      never the canonical four: the e2e mint doctrine), the masked read via
      the invited Viewer (the members spec's roles seam). The per-run Owner
      sees full PII; the Viewer probe uses the roles list seam
      (email-invitations.spec's `roles.results` pattern).

### T4 — the live proof + the standing audits

- [ ] e2e:full under the per-run credentials (the new spec joins the 70; the
      DEPLOYMENT §11 truth updates with the count).
- [ ] mobile-nav 17/17 + the translate probe (the standing TailwindCSS-v4
      watch — the FORTIETH consecutive sprint).
- [ ] The screenshots: the contacts page with the consent column, the data
      subject dialog, the erase confirm, the privacy card's export, the
      masked-Viewer read, + the standing dashboard/banking/mobile-nav set.
- [ ] The corpus manifest + the six status surfaces in the same batch; the
      schema gates (the v1.2.11 header + the changelog + the DEPLOYMENT §13
      ladder row + the §4 count 33 → 34); the P91 drift gates green after the
      doc batch.

## 4. The verification gate (POST-change, the full table)

pytest (full suite, ×2 — the corpus manifest moves **1575 → 1575+N**) · vitest
(865 → 865+M with the new web tests) · `ruff check .` 0 tree-wide ·
`make lint-mechanical` 0 · `make format-check` 0 · mypy ratchet 604/823 FLAT (or
measured-justified) · tsc 0 · eslint 0 · env sweep — the expected ZERO new
knobs (the consent TTLs/purge grace/policy are service constants; the budgets
are settings values — the honest measurement, the sweep re-executed live) ·
mobile-nav 17/17 + translate · rls_smoke 13/13 as `ledgersg_app` · e2e:full
(70 + the new spec) under the per-run credentials · the corpus manifest move +
the six status surfaces · the schema gates (the v1.2.11 header + the changelog +
the DEPLOYMENT §13 ladder row + the §4 fresh-load count 33 → 34) · screenshots
(the session block, pixel-verified) · the Docker static gates re-run green (the
P93/P94/P95/P98 set + the health probe's `EXPECTED_DOMAIN_OBJECTS` 33 → 34 +
the self-test + the p98 stack-gate pin) · the pdpa-doc gate (the new
matrix-truth test) green.

## 5. The standing briefs

Docker (the four-piece improvement this sprint): `check_docker_health.py`'s
`EXPECTED_DOMAIN_OBJECTS` 33 → **34** (the consent table) + the self-test seed
+ the P98 stack-gate pin; `docker-initdb/02-test-db.sh` echoes the loaded
SCHEMA VERSION (the header grep — `docker compose logs db` now names the
version the volume first booted on; the stale-volume class becomes
observable); `backend_api_service_docker.sh` gains the `version` subcommand
(the file's schema version + the stack's live/expected domain-object count +
the API health contract — the agent's what-am-I-running probe after a
`git pull`); the compose itself: NO change (the PDPA batch reads no new env
knobs — the P101 doctrine, verified in the batch).

Docs: the P102 plan + report + session_225 + the worklog entry; the
README/AGENTS/CLAUDE status heads carry the P102 entry (CLAUDE 2.99.0) + the
README P102 milestone; the DEPLOYMENT §13 ladder gains the v1.2.10 → v1.2.11
step + the §4 count 33 → 34 + the PDPA operator note (the DNC-registry duty +
the subject-rights runbook); the API guide 3.36.0 + the P102 addendum (the six
endpoints' contracts — the consent trio, the clearance probe, the
subject-access export, the erase); the NEW `docs/PDPA_RETENTION_MATRIX.md`
(the inventory + the matrix, linked from README/AGENTS/CLAUDE/DEPLOYMENT);
both posters' stat counters (ds1: the P102 history line; qw4: the badge/P102
counter); the dev-sandbox skill's readiness numbers post-P102. `.env.example`:
the P102 re-verification entry (the expected zero-knob sweep, honestly
measured).

**Registered forward (deliberately not executed):** M-06 (single-source DDL),
M-07 (the remaining matrix rows — the hash-anchored export evidence), M-08
(IRAS ack reconciliation), F-13, MFA (long-term, per AGENTS.md), the admin
unlock console, the web re-send surface, the breach-notification surface
(operator-runbook territory), and the live Docker build proof (still no daemon
in this sandbox).
