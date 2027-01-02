> **Version**: 3.131.0 (the P345 sprint — the full-matrix verification wave; prior: the P344 sprint — the probe-completion and hardening wave; prior: the P343 sprint — the actor-seam and dependents wave; prior: the P342 sprint — the reset-path closure wave; prior: the P341 sprint — the date-rollover wave; prior: the P340 sprint — the audit-register closure wave; prior: the P339 sprint — the P338-code audit wave + the six reports' un-dispositioned rows + the baseline's own find [ADR: `docs/REMEDIATION_PLAN_2026-12-31_P339.md`; SCHEMA RUNG UNCHANGED — v1.2.109 holds]): API-VISIBLE changes: (1) THE PAY SEAM'S LEGACY BRIDGE COUNTS ONLY POSTED SEAM-KEY ROWS — `POST /api/v1/{org_id}/gst/returns/{return_id}/pay/` on an already-paid return whose standing `pay-seam:<id>` allocation row is REVERSED now adds the legacy stamp amount to the settlement summary's payment total exactly as if no seam row existed (the pre-P339 bridge treated ANY seam-key row as the payment's record and stamped the return paid while the POSTED ledger contributed zero — the audit's F8, a pre-existing edge); (2) THE TWO MFA OPERATOR COMMANDS WORK UNDER THE RUNTIME ROLE — `manage.py mfa_reseal_devices` and `manage.py mfa_unlock_totp_device <email-or-uuid>` now run their reads AND writes under a per-user RLS context (`common.tenant_context.user_context`): under `ledgersg_app` the reseal previously reported `live devices: 0` and exited 0 (the 2026-12-31_1 report's MFA-03) — the dry-run default, `--commit`, `--as-user` and every reported outcome are unchanged; a role that bypasses RLS keeps the one-query path; (3) NO HTTP ROUTE, STATUS CODE, REQUEST OR RESPONSE SHAPE CHANGED — the typed-envelope contract and every documented example are byte-identical.
> **Version**: 3.124.0 (the P338 sprint — the P337-code audit wave + the no-rung register [ADR: `docs/REMEDIATION_PLAN_2026-12-31_P338.md`; SCHEMA RUNG UNCHANGED — v1.2.109 holds]): API-VISIBLE changes: (1) THE DEPRECATED PAYMENT-CREATE REFUSAL IS TYPED — `POST /api/v1/{org_id}/banking/payments/` (the deprecated create) now answers the typed envelope `{"error": {"code": "payment_create_deprecated", "message": "Use /payments/receive/ or /payments/make/ to create payments.", "details": {"hint": "POST to /payments/receive/ for customer payments, /payments/make/ for supplier payments."}}}` at 400 (the message is byte-identical; the hint moved into `details`). (2) THE ENTRY-VALIDATION REPORT'S ERROR IS TYPED — `POST /api/v1/{org_id}/journal-entries/entries/validate/` keeps `{"valid": false, ...}` but `error` is now the typed shape `{"code": "entry_needs_two_lines", "message": "Entry must have at least 2 lines", "details": {}}` (additive; nothing read the plain string). The prior version entries follow.
> **Version**: 3.123.0 (the P337 sprint — the baseline-truth wave: the P336 residue closed, the P336 code audited fresh and its validated findings fixed [ADR: `docs/REMEDIATION_PLAN_2026-12-31_P337.md`; SCHEMA RUNG UNCHANGED — v1.2.109 holds]): API-VISIBLE changes: (1) THE RECOVERY-CODE REGENERATION HAS A UI — the MFA settings card's `Regenerate recovery codes` action drives `POST /api/v1/auth/mfa/regenerate-recovery-codes/` through the shared step-up prompt (scope `recovery_codes`); the eight new codes are shown once with copy/download. (2) LOGOUT WITH A REFRESH CREDENTIAL ALSO FENCES THE CALLER'S OWN LINEAGE — a logout carrying lineage A's refresh token now revokes lineage B's access-token session too when the call arrives on B's access token (both lineages answer 401 afterwards). (3) A RE-REGISTERED PASSKEY RESETS ITS LOCK LADDER — a removed-then-re-enrolled credential signs in immediately instead of inheriting the old lock window. (4) THE PAY SEAM SWALLOWS ONLY THE DUPLICATE — a non-unique integrity error at the settlement allocation propagates instead of being suppressed. (5) THE BANKING CSV REFUSAL IS TYPED — the missing-CSV refusal carries the typed envelope with code `csv_file_required` (400). (6) THE PASSKEY-ADDED AND MFA-ENABLED EMAILS SAY WHAT THE CODE DOES (a TOTP holder's passkey sign-in still requires the authenticator; a blacklist revokes every session including the arming one). The prior version entries follow.
> **Version**: 3.122.0 (the P336 sprint — the five new independent reports validated + the baseline's own finds [ADR: `docs/REMEDIATION_PLAN_2026-12-31_P336.md`; SCHEMA RUNG v1.2.108 → v1.2.109 — the outbox kind CHECK widening, the audit default-privilege REVOKE, the FILED→AMENDED append-only arm, the live-first credential claim, the compute-snapshot immutability trigger; the live-volume applier is `scripts/apply_p336_rung.py`; census HOLDS 48/158]): API-VISIBLE changes: (1) THE PASSKEY SIGN-IN OF A TOTP-ENROLLED USER IS REFUSED (`401 mfa_required` at `/auth/webauthn/login/begin/` and at the assertion finish; the passwordless begin stays state-blind). (2) ADDING A FACTOR TO A FACTOR-HOLDING ACCOUNT NEEDS A `factor_add` STEP-UP WINDOW (`403 mfa_step_up_required`, `details.scope = "factor_add"`) — the passkey register begin/finish AND the TOTP enrolment/confirm seams; a factor-less actor enrols on the password re-auth as before. (3) `PUT /api/v1/{org_id}/settings/policies/{key}/` requires an `org_policy` step-up window for a factor-holding actor (403 `mfa_step_up_required`); a factor-less privileged actor past the enrolment window gets 403 `mfa_enrolment_required`. (4) `POST /api/v1/auth/logout/` WITH NO REFRESH CREDENTIAL revokes the caller's own session lineage (the access token's sid): that access token then gets `401 access_revoked`, the lineage's refresh token `401 refresh_revoked`; the response body is unchanged. (5) `POST /api/v1/{org_id}/gst/returns/{id}/request-f7/` requires a `filing` step-up window for a factor-holding actor (403 `mfa_step_up_required`, `details.scope = "filing"`); under `REQUIRE_FILING_MFA` a factor-less privileged actor gets `400 filing_mfa_required` at request-f7 AND at amend. (6) THE RE-AUTH LOCKOUT IS PER SESSION LINEAGE — five wrong re-auth passwords lock the CALLING session's lane for 15 minutes (`400 reauth_locked`); the user's other sessions are untouched. (7) `python manage.py mfa_unlock_totp_device --user <email|uuid> --commit [--as-user <operator>]` records the operator in the audit row's `new_data` (`actor`, `actor_user_id`, `actor_email`; `unattributed` without the flag). (8) Re-registering a removed passkey revives its row (one row per credential). The prior version entries follow.
> **Version**: 3.121.0 (the P335 sprint — the P334 follow-through under fresh eyes + the narrow Origin arm on the cross-site guard [ADR: `docs/REMEDIATION_PLAN_2026-12-30_P335.md`; SCHEMA RUNG UNCHANGED — v1.2.108 holds (no schema-file edit)]): API-VISIBLE changes: (1) THE CROSS-SITE GUARD READS `Origin` — the four cookie-bearing sites (`POST /api/v1/auth/login/`, `/auth/refresh/`, `/auth/logout/`, `/auth/webauthn/assertion/finish/`) now answer the typed 403 `cross_site_request_refused` to any browser request that is NOT `Sec-Fetch-Site: same-origin` unless its `Origin` is the API's own host or CORS-allowed — `CORS_ALLOW_ALL_ORIGINS` never refuses; otherwise the explicit `CORS_ALLOWED_ORIGINS` list compared as scheme + netloc, or `CORS_ALLOWED_ORIGIN_REGEXES` (django-cors-headers' own `conf` singleton, so the guard and the middleware cannot disagree). This closes the `same-site` SIBLING subdomain shape (`evil.jesspete.shop` → `ledgersg-api.jesspete.shop` — the shape in which SameSite cookies ARE sent) and the no-Fetch-Metadata browser (Safari before 16.4 — a cross-site form POST carrying the cookie); an opaque `Origin: null` is refused; a header-less API client is untouched; the legitimate browser client (it calls with `credentials: "include"`) is by construction the API's own host, the allowlist, or allow-all. The refusal runs before any serializer, credential or cookie work and mints nothing. (2) THE STRICT FILING-MFA GATE REACHES THE F7 DEADLINE EXTENSION — under `REQUIRE_FILING_MFA` a factor-less PRIVILEGED actor is refused at `POST /api/v1/{org_id}/gst/returns/{id}/extend-f7-deadline/` with the typed 400 `filing_mfa_required` (the `file/` seam's own gate — the message names the F7 deadline move; the P334 step-up 403 for an MFA-enrolled actor is unchanged): the extension no longer carries only the step-up half of the filing gate. (3) ONE TYPED ENVELOPE EVERYWHERE — the 18 hand-rolled refusals in the auth views (the MFA enable/confirm/deactivate, step-up and passkey register/remove seams) and the GST cash-evidence refusal render through the same envelope as the wrapped views: `details` is ALWAYS present (`{}` when none); no code, message or status changes. (4) THE RE-AUTH LANE'S EXPIRED-LOCK SLIVER — between a re-auth lock's expiry and the cache's removal of its key a CORRECT password was refused with "Try again in 0 minutes"; an expired lock is now no lock, and the lane's cold-key race no longer under-counts a failure. (5) A WHITESPACE-PADDED BOOLEAN FLAG PARSES — `REQUIRE_FILING_MFA=" true "` (an `.env` editor's padding) now reads `true` instead of falling to the profile default; the blank-row semantics of 3.120.0 (8) are unchanged; no API shape change. No other endpoint, status code or shape changes. The web tier's rows are UI-only (the F7 deadline dialog fits a phone-landscape viewport; the drawer's `inert` backdrop and `dvh` fallback; the reports step-up lanes reset on an org switch and a second 403 after verify carries the backend's remedy copy; the login form returns focus to the password field after `mfa_state_changed`). The prior version entries follow.
> **Version**: 3.120.0 (the P334 sprint — the P331–P333 diffs under fresh eyes + the eight 2026-12-28/29 reports' un-dispositioned rows [ADR: `docs/REMEDIATION_PLAN_2026-12-30_P334.md`; SCHEMA RUNG UNCHANGED — v1.2.108 holds (the populated-database guard's VALUE check is a fresh-load preamble edit, no applier)]): API-VISIBLE changes: (1) THE F7 DEADLINE EXTENSION DEMANDS THE FILING STEP-UP WINDOW — `POST /api/v1/{org_id}/gst/returns/{id}/extend-f7-deadline/` now refuses an MFA-enrolled actor without a fresh `filing` window with the typed 403 `mfa_step_up_required` (`details.scope = "filing"`, `details.factor`) exactly as `file/`, `amend/`, the GST-registration and payment seams do; the non-MFA actor is untouched; `POST /api/v1/auth/mfa/step-up/` with `scope: "filing"` opens the window and the retry succeeds. (2) THE RE-AUTH LOCKOUT IS A LANE, NOT THE ACCOUNT — the seven token-bearing password re-auth seams (`POST .../auth/mfa/`, `/auth/mfa/confirm/`, `/auth/mfa/deactivate/`, the passkey register begin/finish and remove, `POST .../auth/change-password/`) count five consecutive wrong passwords into a 15-minute RE-AUTH lock answering the typed 400 `reauth_locked` ("Too many incorrect password attempts. Try again in N minutes."); `failed_login_attempts` / `locked_until` and the `ACCOUNT_LOCKED` audit row are the LOGIN ceremony's alone — a wrong re-auth password no longer locks the account; the account lock is still honoured at every seam (`account_locked`). (3) AN ABANDONED ENROLMENT EXPIRES — a pending TOTP enrolment older than 10 minutes is revoked on `POST .../auth/mfa/confirm/` with the typed 400 `enrolment_expired` (the caller starts again); `GET .../auth/mfa/` reports `pending: false` for a stale row on its own. (4) `GET .../auth/mfa/` carries the additive `recovery_codes_remaining` (the unused, unrevoked count; 8 on enablement, 0 without MFA). (5) THE WEBAUTHN ASSERTION FINISH JOINS THE CROSS-SITE GUARD — `POST .../auth/webauthn/assertion/finish/` answers the typed 403 `cross_site_request_refused` to a browser `Sec-Fetch-Site: cross-site` request before the payload is read (the P333 C2 contract on its fourth cookie-minting site; header-less API clients unaffected). (6) ONE TYPED ENVELOPE — every typed refusal rendered by the wrapped views carries `details` always (`{}` when none — the unified P209 shape the handler already emitted; the P333 wrapper omitted the key when empty); no other status code or shape changes. (7) THE TYPED ENVELOPE ON THE WRAPPED VIEWS IS LOGGED AS EXPECTED — a 403/409 from a wrapped view no longer emits a server ERROR with a traceback. (8) THE PRODUCTION FILING-MFA DEFAULT SURVIVES A BLANK `.env` ROW — `REQUIRE_FILING_MFA=` (blank) now means the production default (`true`); an explicit `false`/`0`/`no`/`off` remains the opt-out (the development profile's `false` default is unchanged). (9) THE P332 RELOAD GUARD READS THE FLAG'S VALUE — `psql -v ledgersg_force_reload=0` (or `=false`) is now REFUSED like a bare load over a populated database; only a truthy value (`1`/`true`/`yes`/`on`) is the deliberate reload. The prior version entries follow.
> **Version**: 3.119.0 (the P333 sprint — the P330–P332 diffs under fresh eyes + the report-4 residual rows: the typed 409 `return_filed_immutable`, the date-expired F7 compute/review refusals, the period-create atomic block with `details` on the 409, the cross-site auth guard `cross_site_request_refused` [403], the zero-cent apportionment leg fix, the amend-lane feedback and the `mfa_state_changed` login copy [ADR: `docs/REMEDIATION_PLAN_2026-12-30_P333.md`; SCHEMA RUNG UNCHANGED — v1.2.108 holds])
> **Version**: 3.118.0 (the P331 sprint — the audit auth-shape vocabulary rung + the WebAuthn/MFA hygiene family + the P330 follow-through [ADR: `docs/REMEDIATION_PLAN_2026-12-30_P331.md`; SCHEMA RUNG v1.2.106 → v1.2.107 — `audit.append_event` re-created with `RECOVERY_CODE_USED` joined to its `core.app_user` auth-shape whitelist (a FUNCTION-BODY move; the census HOLDS 48/158; the live-volume applier is `scripts/apply_p331_rung.py`); the 2026-12-29 audit report 4's L-06 + I-01 code rows]: API-VISIBLE changes: (1) THE MFA RECOVERY-CODE AUDIT ROW — a burned recovery code (`POST /api/auth/login/` with a recovery code in the `totp_code` field, the P136 lane) now lands a `RECOVERY_CODE_USED` row in `audit.event_log` (the default non-critical emission leg; the CHECK vocabulary carried the word since the MFA rungs while the SECURITY DEFINER writer's own whitelist lagged it — the pre-P331 consume left NO evidence); (2) THE UNDECRYPTABLE-SECRET BODIES ARE GENERIC — `mfa_secret_undecryptable` (the login TOTP step) and `ap_credential_undecryptable` (the InvoiceNow transmission lane) keep their typed `code` but the message no longer names the envelope keys or the runbook section (`The stored MFA secret cannot be decrypted — contact your administrator.` / `The stored AP credential cannot be decrypted — contact your administrator.`); the operator detail (the key names, DEPLOYMENT §12.9 / §12.6) is on the server log at ERROR — clients branch on the `code`, never on the text; (3) THE WEBAUTHN REGISTRATION FINISH NEVER 500s ON MALFORMED `transports` — `POST .../webauthn/register/finish/` keeps the string members of the advisory transports list only (a number or a null in the client JSON raised `TypeError` after a successful attestation verification on the pre-P331 tree); the `transports` column lands `usb,hybrid`-shaped or NULL; (4) THE RECOVERY-CODE INPUT ACCEPTS A GROUPED ENTRY — the web login's code field caps at 64 characters (the 32-hex code plus its spaces/dashes; the API normalises both, unchanged). NO other endpoint, status code, or envelope shape changes this wave. P332 addendum (no API-visible change — the version holds): schema rung v1.2.108 validates `core.organisation.chk_igds_evidence` and revokes the app role's dead table-level INSERT grant on `audit.event_log` (the SECURITY DEFINER writer is unchanged, so every audit emission behaves exactly as before); the schema FILE now refuses to load over a database that already carries the LedgerSG schemas unless `-v ledgersg_force_reload=1` is passed (an operator-side guard — API clients are unaffected).

> **Version**: 3.117.0 (the P330 sprint — the five 2026-12-29 independent audit reports' validated register [ADR: `docs/REMEDIATION_PLAN_2026-12-30_P330.md`; NO schema change this wave — v1.2.106 holds; the census HOLDS 48/158]: API-VISIBLE changes: (1) THE BELOW-DIRECT BOX-7 REDUCTION — when the filed Box 7 falls BELOW the directly-attributable input tax, `POST .../gst/returns/{id}/file/` now posts the CONTROLLED REDUCTION (Cr 1600 / Dr the direct pool's expense accounts) instead of the `derived_negative` skip; `filing_declaration.apportionment_gl` carries `posted: true`, `direction: "reduction"` and `derived` (e.g. `"-8.00"`) — the ledger's 1600 equals the FILED Box 7 on the F5 and the F7 paths alike (the typed `degenerate_direct_pool` skip replaces the old skip word). (2) THE INVOICENOW COVERAGE REVERSE-CHARGE EXCLUSION — a reverse-charge bill (`is_reverse_charge` tax code) builds an `OUT_OF_SCOPE` row with the IRAS exclusion basis (never `STANDARD_RATED`/overdue); its `gst_amount` is `0` per the ledger's own CHECK. (3) THE BCRS AMOUNT BASIS — `net_amount` excludes refundable BCRS deposit lines. (4) THE BOUNDED DEFAULT READ — `GET .../peppol/invoice-now-coverage/` without `limit` over a period larger than 200 rows now returns the first 200 WITH the `pagination` envelope (`count` = the whole period; `limit` 200); within 200 rows the unpaginated shape is byte-identical; `totals` are always whole-period. (5) THE AMEND STEP-UP — the `gst_amend` window the amend seam demands is now driven from the web; the API contract (`mfa_step_up_required` 403 with `details.scope = "gst_amend"`) is unchanged. (6) PASSWORD CHANGE / RESET / ADMIN UNLOCK now also clear the passkey set's probe lock.)

> **Version**: 3.116.0 (the P329 sprint — the step-up retry's enrolment lane [ADR: `docs/REMEDIATION_PLAN_2026-12-29_P329.md`; NO schema change this wave — v1.2.106 holds; NO API-visible change this wave]: the closure is web-tier FEEDBACK ROUTING — the MFA step-up retry path (the verified re-fire after `mfa_step_up_required`) now renders the persistent enrolment-required panel for the `mfa_enrolment_required` refusal on BOTH the file and the pay retries (the branch the banking retry handlers already carried — "every retry path handles the typed refusals it can meet"); previously the retry meeting that typed 403 had no feedback surface at all — the hook-level P177 skip had removed the toast, and the panel state the first-submit dialog branch sets never runs on the retry path. The API contract itself is byte-identical to 3.115.0. The prior version entries follow.)

> **Version**: 3.115.0 (the P328 sprint — the settlement link lane's duplicate-feedback closure + the file step-up retry's feedback lane [ADR: `docs/REMEDIATION_PLAN_2026-12-29_P328.md`; NO schema change this wave — v1.2.106 holds; NO API-visible change this wave]: both closures are web-tier FEEDBACK ROUTING — (1) `useLinkCashEvidence`'s hook-level toast no longer fires alongside the SettlementDialog's own typed-refusal alert (the dialog's `REFUSAL_COPY` surface renders every non-null code — mapped or fallback; a code-less ApiError and a transport fault keep the toast, the dialog renders nothing for them), and (2) the MFA step-up retry path (the verified re-fire after `mfa_step_up_required`) now toasts the filing refusal's own message at the callsite for `reviewer_filer_same`/`residual_input_tax_unacknowledged` — the backend's gate ordering (the step-up gate before the segregation gate) means those codes can surface FIRST at the retry, where the filing dialog is closed. The API contract itself is byte-identical to 3.114.0. The prior version entries follow.)

> **Version**: 3.114.0 (the P327 sprint — the audit-index discoverability closure + the file-hook's duplicate-feedback residual [ADR: `docs/REMEDIATION_PLAN_2026-12-29_P327.md`; NO schema change this wave — v1.2.106 holds; NO API-visible change this wave]: the wave's two closures live on the REGISTER and the WEB-FEEDBACK lanes — (1) the independent-audit-report discoverability register (`docs/AUDIT_INDEX.md`, the P286/G3 row) re-pinned 66 → 87 reports after five landed batches (`scripts/build_audit_index.py`'s PLAN_MAP carries the consuming-wave family for every batch; the new standing truth gate `tests/security/test_audit_index_truth_p327.py` pins the register's count line to the docs/ glob — a future batch landing without the re-run fails the suite), and (2) the web file lane's feedback routing: the filing dialog's two in-dialog typed refusal codes (`residual_input_tax_unacknowledged` — the P326 residual alert; `reviewer_filer_same` — the P154 segregation disclosure) no longer ALSO fire the hook-level generic "Filing failed" toast (the P175/P177 duplicate-feedback doctrine extended) — the API contract itself is byte-identical to 3.113.0. The prior version entries follow.)

> **Version**: 3.113.0 (the P326 sprint — the container-lane v1.2.106 parity mirror + the web file lane's residual-acknowledgment affordance [ADR: `docs/REMEDIATION_PLAN_2026-12-29_P326.md`; NO schema change this wave — v1.2.106 holds; NO API-visible change this wave]: the wave's two closures live on the CONTAINER and the WEB lanes — (1) the backend-Docker 4-file family's rung-verification ladder carried the v1.2.106 statutory-retention rung's probes (`tests/check_docker_health.py`'s `P325_RESTRICT` steady-state probe over the five statutory-evidence org FKs + `docker-initdb/02-test-db.sh`'s `verify_p325_rung_or_die` first-boot mirror + the orchestrator's 2.49.0 entry — a stale pre-v1.2.106 volume surfaces UNHEALTHY instead of silently carrying the CASCADE org FKs), and (2) the FILING lane's zero-basis residual acknowledgment now has its UI half: the web filing dialog renders the acknowledgment checkbox exactly on the zero-basis state and sends the same `residual_acknowledged` boolean the P325 entry below documents — the API contract itself is byte-identical to 3.112.0. The prior version entries follow.)
 [ADR: `docs/REMEDIATION_PLAN_2026-12-29_P325.md`; SCHEMA RUNG v1.2.106 — the five statutory-evidence org FKs RESTRICT; the census HOLDS 48/158]: TWO API-VISIBLE changes, both on the FILING lane: (1) THE RESIDUAL ACKNOWLEDGMENT (request-body additive + one typed 400): the file endpoint's request body now carries the optional boolean `residual_acknowledged` (default `false`) — a return in the ZERO-BASIS state (`residual_input_tax > 0` AND `apportionment_rate is null` — the serializer's own warning pair) filed WITHOUT the flag answers the typed 400 `{"error_code": "residual_input_tax_unacknowledged", "message": "Residual input tax S$… has no attribution basis this period …"}` (the filer's remedies in the message: acknowledge the un-attributed residual, apply a tax-approved longer-period rate via the box override with workings, or let the residual wait for a period with supplies — the never-silent-filing doctrine, the r5 audit's L-3); WITH the flag the filing proceeds and the filed declaration carries the attestation record `{"residual_acknowledged": true, "residual_acknowledged_by": "<filer uuid>", "residual_acknowledged_at": "<iso8601>"}` (who decided, on record). (2) THE FILE-TIME COMPUTED-LABEL RE-SOURCING (response-body semantic fix): the `filing_declaration.overrides` array's FILE-TIME record's `"computed"` key and the notes' override trail's `computed=` value now read the PERSISTED compute-time snapshot (the same baseline `computed_snapshot` builds from — the r5 N-2 label-consistency residual: the pre-fix record carried the REVIEWED figure under the "computed" word for a confirming tender on a reviewed row; the legacy pre-v1.2.105 rows keep the row-at-filing word, the only word they have); the `override_divergence` block's own "reviewed" fields stay the in-row REVIEWED figures by design (the P318/C contract — the labels there are honest).

> **Version**: 3.111.0 (the P324 sprint — the filing-evidence integrity closure [ADR: `docs/REMEDIATION_PLAN_2026-12-29_P324.md`; SCHEMA RUNG v1.2.105 — the two evidence columns `gst.return.computed_boxes_snapshot` + `gst.return.review_evidence`, both nullable JSONB; the census HOLDS 48/158]: THREE API-VISIBLE changes + two message-shape changes, all on the FILING lane + the org detail PATCH: (1) THE DECLARATION'S EVIDENCE KEYS (response-body additive, the filed GET/re-POST of a FILED row): the filing declaration now carries `snapshot_source` — `"computed_boxes_snapshot"` (the default: the `computed_snapshot` built from the immutable compute-time snapshot persisted AT THE COMPUTE, schema v1.2.105's first column — the r5 N-2 exhibit: the declaration previously recorded REVIEWED figures as "computed", hashing the wrong baseline) or `"row_at_failing"`— spelled exactly `"row_at_filing"` (the legacy pre-rung row's honest fallback — no compute-time snapshot exists; never a fabricated source) — and the `overrides` array now includes the REVIEW-STAGE records (each carrying `{"box", "computed", "filed", "reason", "filer", "at", "stage": "review", "reviewer"}` — the r5 audit's demanded shape: a review override IS an override; the pre-fix array was `[]` though an override happened). (2) THE APPORTIONMENT GL'S TYPED SKIP `derived_negative` — the filing seam's posting derives its journal amount from the figure ACTUALLY FILED (filed Box 7 − directly-attributable input tax, cent-quantised HALF_UP): a review override of Box 7 BELOW the directly-attributable figure now answers `filing_declaration.apportionment_gl = {"posted": false, "skip_reason": "derived_negative", "at": ...}` (the filing itself still files — the never-block doctrine; the operator posts the manual journal), and an override BETWEEN the directly-attributable and computed figures posts EXACTLY the derived partial (the ledger's 1600 equals the FILED Box 7 after every filing — the r5 N-1 exhibit: the pre-fix posting debited the stale computed figure while the statutory row filed the reviewer's figure). (3) THE ORG DETAIL PATCH'S UNKNOWN-FIELD 400 — `PATCH /api/v1/{org_id}/` carrying a key outside the declared allowlist (the r5 M-3 live exhibit: `gst_filing_frequency`, `gst_dereg_date`) now answers the TYPED 400 `{"gst_dereg_date": ["Unsupported field on the organisation detail PATCH — this endpoint does not write it (the settings/registration surfaces own their own fields); nothing in this payload was written."]}` — the whole payload refused, never the silent 200 + drop (the settings PATCH's own P223 shape, on the detail lane). (4) THE F7 SUPERSESSION REVERSAL'S PERSISTED EVIDENCE + TYPED SKIPS (response shape): `filing_declaration.supersession_reversal` now PERSISTS on the FILED row (the pre-fix block lived only in the POST response's in-memory dict — a later GET returned none; the r5 M-1) and its `skip_reason` is the typed word — `no_entry_to_reverse` (nothing to reverse), `reversal_refused: <verbatim cause>` (both date candidates refused — the r5 M-2: the pre-fix blanket `no_apportionment_entry` masked the refusal), or `reversal_error`. (5) THE DIVERGENCE REFUSAL'S HONEST REMEDY COPY — the `reviewed_boxes_divergent` 400 message no longer names the review endpoint (a dead path for the REVIEWED row it fires on — review_return refuses non-COMPUTED rows; the r5 L-1); the message now names the two honest remedies: the confirming tender (file the matching figures) or the force-recompute loop (the generation seam with force_recalculate regresses the row to COMPUTED, the fresh figures review again). The API observables beyond these: none — no new endpoint, no envelope-shape change beyond the additive declaration keys, no status-code change beyond the PATCH's 400; the M-4 fixture + ORM PROTECT closures are test/infra-only (invisible at the API).
> **Version**: 3.110.0 (the P323 sprint — the box-lane NUMERIC(19,4) bound closure + the dialog family's decimal-gate module [ADR: `docs/REMEDIATION_PLAN_2026-12-28_P323.md`; NO schema rung — the census HOLDS 48/158 at v1.2.104; the gates mirror the EXISTING column bounds, never a schema change]: TWO API-VISIBLE changes, both on the review-figures box tender (the 3.106.0 addendum's payload lane): (1) THE MAGNITUDE REFUSAL — a box value whose absolute magnitude reaches 10^15 (16 integer digits — over the NUMERIC(19,4) column's own 15-integer-digit head) now answers the TYPED 400 `validation_error`, message `Invalid value for '<box_name>': <value> — box values must be less than 10^15 (the column's own NUMERIC(19,4) magnitude bound).` — the pre-fix shape rode the parse+finite gates and reached the DB UPDATE, answering the UNTYPED HTTP 500 `internal_error` (the un-caught DataError; live-verified pre-fix on a COMPUTED row: `box1_std_rated_supplies: "1e15"` → 500). The refusal covers BOTH write lanes (the review seam's figures write + the file-time confirming tender — the shared `_validate_override_box_value`); the at-bound value `999999999999999.9999` (15 integer digits + 4dp, exactly the column's head) stays LEGAL. (2) THE PRECISION REFUSAL — a box value carrying more than 4 decimal places now answers the TYPED 400, message `Invalid value for '<box_name>': <value> — box values carry at most 4 decimal places (the column's own NUMERIC(19,4) precision bound).` — the pre-fix shape SILENTLY ROUNDED at the write (live-verified pre-fix: `box1_std_rated_supplies: "1.00001"` → the DB stored 1.0000) while the response body + the notes' own delta trail echoed the UN-ROUNDED value — the certified-vs-stored divergence on a statutory record, and the divergence derived a FILING LOOP (the operator re-tenders what they believe they certified → the P319 `reviewed_boxes_divergent` refusal fires against the stored rounded value → the remedy says route through the review seam → the re-review rounds again — the certified figures could never file); the typed refusal closes the loop at the boundary. Both refusals follow the plain-value message convention (P206) and the same as-tuple exponent arithmetic the coverage service's `_amount` gate has carried since P274 (the same class, closed there first). Plus the operator-invisible web-tier closure (API-neutral): the shared `src/lib/decimal-gate.ts` module (`isParseableDecimal` + `decimalPlacesOf` + `significantDecimalPlacesOf` + `integerDigitsOf` — the client-side mirror family) now backs FIVE dialogs' input gates (the review-figures exemplar extended with the two new bounds; the coverage dialog's net/gst amounts — previously NO numeric gate at all; the payment dialog's finite/2dp/10^13 mirrors; the declare-final + retained-assets dialogs' finite/4dp/10^15 mirrors) — every malformed/over-precise/oversized tender now answers the INLINE error + the disabled submit instead of riding the HTTP round-trip to these very typed 400s. The LIVE full-stack re-probe verified both refusals on the running stack (the two probes answered the typed 400s; the row's status untouched), and the LIVE UI walk verified the inline gates through the REAL dialogs (the magnitude probe into the real Certify-figures dialog rendered the per-box inline error + the submit stayed disabled — the round-trip NEVER fired; the coverage dialog's malformed probe the same). The API observables beyond the two: none — no endpoint, envelope-shape or status-code change anywhere else; the file-time divergence gate order re-verified live (the COMPUTED+boxes segregation refusal + the REVIEWED+divergent refusal still precede the box validation on that lane — the P319 doctrine, unbroken).)
> **Version**: 3.109.0 (the P322 sprint — the review-figures dialog's bound-mirroring closure [ADR: `docs/REMEDIATION_PLAN_2026-12-28_P322.md`; NO schema rung — the census HOLDS 48/158 at v1.2.104; NO backend code change]: ZERO API-visible changes — the wave's closure is a WEB-TIER INPUT-GATE closure: the P321 "Certify figures" dialog (the 3.108.0 addendum's UI lane) is now the only reports-page dialog family member that mirrors the backend's own input bounds CLIENT-SIDE too — the 17 box inputs carry the Decimal-parseable/finite gate (the `isParseableDecimal` helper, the exact mirror of the review API's own `_validate_override_box_value` parse+finite pair — a malformed "abc"/"50.00.00"/emptied value now answers the inline per-box error and the disabled submit instead of riding the HTTP round-trip to the typed 400 `Invalid value for 'box6_output_tax': abc`), and the override_reason textarea carries the 500-char cap (the serializer's `CharField(max_length=500)` mirrored by the HTML `maxLength` + the state-level belt-and-braces gate). The LIVE full-stack UI walk re-verified the lane end-to-end through the REAL dialog: the malformed probe (typing "abc" into Box 6 rendered the inline error + the submit stayed disabled — the round-trip NEVER fired), then the corrected value (50.00) + the evidence reason submitted through the running stack — the row flipped COMPUTED -> REVIEWED, the detail echoed box6=50.0000 + the server-derived box8=50.0000, the notes carried the computed-vs-reviewed delta. The API observables: none — no endpoint, envelope or status-code change anywhere this wave; the backend's own gates were already fail-closed and their messages plain (the closure mirrors them client-side, the same gates the three P319/D dialogs carry in their zod schemas); the walkthrough exercised existing documented contracts only.)
> **Version**: 3.108.0 (the P321 sprint — the review-figures UI closure [ADR: `docs/REMEDIATION_PLAN_2026-12-28_P321.md`; NO schema rung — the census HOLDS 48/158 at v1.2.104; NO backend code change]: ZERO API-visible changes — the P319 review-figures payload (`POST /api/v1/{org_id}/gst/returns/{id}/review/` with the optional `{boxes, override_reason}` body, documented in the 3.106.0 addendum) is now reachable from the WEB APP: the new "Certify figures" dialog on a COMPUTED row pre-fills the 17 overridable boxes with the row's current values, submits ONLY the changed boxes (the delta-certification payload) + the >=10-char evidence reason; the review hook's plain one-click lane is byte-identical. The LIVE full-stack UI walk verified the lane end-to-end: the real dialog submitted the certified Box 6 (50.00) — the row flipped COMPUTED -> REVIEWED, the detail echoed box6=50.0000 + the server-derived box8=50.0000 (the non-IGDS 18/20 pair correctly blanked), the notes carried the computed-vs-reviewed delta; the negative probe answered the typed `reviewed_boxes_divergent` refusal on a divergent file-time tender (HTTP 400, the review-seam remedy named — the P319 contract verified live through the UI lane); the plain filing filed EXACTLY what the reviewer saw (FILED, box6=50.0000). The API observables: none — no endpoint, envelope or status-code change anywhere this wave; the walkthrough exercised existing documented contracts only.)
> **Version**: 3.107.0 (the P320 sprint — the evidence wave [ADR: `docs/REMEDIATION_PLAN_2026-12-28_P320.md`; NO schema rung — the census HOLDS 48/158 at v1.2.104; NO code change]: ZERO consumer-visible changes — the four F7/F8 seams shipped in 3.106.0 were re-verified at source AND now walked LIVE end-to-end against the running stack, which is what a green vitest family alone cannot prove: (1) `POST /api/v1/{org_id}/gst/returns/{id}/extend-f7-deadline/` — walked live on a FILED F5 → F7 substrate: the request answered 201, the extension 200, and the disclosure echoed on the detail read (the new_deadline + the correspondence reason + the 14-day statutory window); (2) the F8 retained-assets schedule — `POST /api/v1/{org_id}/gst/returns/{id}/retained-assets/` answered 201 on the add, `DELETE .../retained-assets/{asset_id}/` answered 200 on the delete, the schedule count verified before/after (the F8 carrier itself created live: 201, DRAFT 2026-04-01..04-15); (3) `POST /api/v1/{org_id}/gst/returns/{id}/declare-final/` — the three statutory declarations POSTed live (all three flags), the declaration block echoed on the detail read, and the typed negative probe answered the refusal `retained_asset_total_mismatch` on a deliberately divergent declaration — the refusal channel verified live, not only in the vitest family. The four endpoints' contracts are byte-identical to the 3.106.0 addendum's documentation — the walks verified THIS guide against the live stack; nothing changed. Plus the wave's audit verdict, for the record: the fresh-eyes audit of the P318+P319 changes found NO defect at source — the review seam's validation parity (the shared per-box helper, the derived-identity re-derivation), the file-time refusal's gate order (stale → P108 → the P319 refusal → P125 → apply), the zero-basis warning's twin surfaces, the SR-rate derivation's effective-dating (org-scoped nulls_last + latest effective_from), the tv bool guard, the drill battery's 11 dimensions + the app-role count==0 assertion, the four dialogs' zod schemas against the serializers' field names/bounds, the five URL builders against the URLconf routes. The API observables beyond the walks: none — no endpoint, envelope or status-code change anywhere this wave.)
> **Version**: 3.106.0 (the P319 sprint — the four 2026-12-27 audit reports' carried register, the P318-registered rows executed [ADR: `docs/REMEDIATION_PLAN_2026-12-28_P319.md`; NO schema rung — the census HOLDS 48/158 at v1.2.104]: FOUR consumer-visible changes: (1) THE REVIEW SEAM'S FIGURES PAYLOAD — `POST /api/v1/{org_id}/gst/returns/{return_id}/review/` now accepts the OPTIONAL body `{"boxes": {"box1_std_rated_supplies": "1200.00", ...}, "override_reason": "..."}` — the REVIEWER certifies the FINAL box figures under the review transaction (the store-overrides-pre-review leg of the segregation shape): the same per-box validation the file lane carries (the H-12 allow-list, the Decimal parse, the finite gate, the Box-13 IRAS single exception), an `override_reason` of at least 10 characters REQUIRED when boxes are present, the four derived identities (box4/box8/box13/box18) re-derived under the review's own write, and the pre-apply computed snapshot riding the row's delta trail; a plain review (no body) is byte-identical to the pre-P319 shape; (2) THE FILE-TIME DIVERGENCE REFUSAL — `POST /api/v1/{org_id}/gst/returns/{return_id}/file/` with `boxes` on a COMPUTED (never-reviewed) return now REFUSES with the typed 400 `reviewed_boxes_divergent`, message "The return was reviewed with different figures — the figures actually filed must be the figures the reviewer saw (...): route the corrections through the review seam (POST /gst/returns/{id}/review/ carries the final box figures — the reviewer certifies them), or force-recompute the corrected books and review them again; a confirming tender that matches the reviewed figures still files." — the pre-P319 shape let the filer write figures the reviewer never saw; the REVIEWED-status lane with boxes is byte-identical to the pre-P319 shape (the P318 `override_divergence` disclosure block continues to fire there); (3) THE ZERO-BASIS APPORTIONMENT WARNING — the return detail read's `warnings` list gains the no-attribution-basis row when `residual_input_tax > 0` and `apportionment_rate is None` ("Residual input tax S$X has NO attribution basis this period (no supplies — nothing was apportioned into Box 2). The operator must decide: a tax-approved longer-period rate may be claimable via the box override with workings ... never silently treat 'no basis' as 0% recovery.") + the matching compute-time log line — the pre-P319 compute silently reported rate=None; (4) THE F8 RETAINED-ASSET RATE DERIVATION — the F8 deemed-tax computation (the qualifying retained assets' output tax) now DERIVES the rate from the org's SR tax code in force at the return's tax point (the seeded rate history 0.07/0.08/0.09 reads `TaxCodeService.get_tax_code_by_code(org, "SR", as_of=period_end)`), falling back to the 9% literal ONLY when no SR code is in force — the pre-P319 shape hard-coded 9% regardless of the org's actual rate history. Plus the UI closures (operator-visible, API-neutral): the four backend seams that previously had NO frontend caller (`request-f7`, `extend-f7-deadline`, `retained-assets` + row, `declare-final`) now have full UI flows (the reports page's row actions + dialogs); the FILED row gains "Request F7", the F7 row gains "Extend deadline", the F8 row gains the retained-asset schedule + "Declare final". Plus the operator-invisible: the tv bool guard (a signed token with `tv: true` — bool is an int subclass, `int(True)` = 1 — now answers the typed 401 `access_revoked` instead of reading as epoch 1), the parity drill's app-role battery + two-dimension breadth (the drill now exercises the RLS app-role probes it always advertised), and the accessibility batch (the org switcher + breach-log accessible names carry their visible text per WCAG 2.5.3; the card-title primitive renders h2 — the h1→h3 heading-order skip closed). The API observables beyond the four: none — no other endpoint, envelope or status-code change anywhere.)
> **Version**: 3.105.0 (the P318 sprint — the four 2026-12-27 independent audit reports' register [ADR: `docs/REMEDIATION_PLAN_2026-12-27_P318.md`; THE RUNG: v1.2.103 → v1.2.104 — the census HOLDS 48/158; a seed-row insert is census-blind]: TWO consumer-visible changes: (1) THE F7 SUPERSESSION'S OWN REVERSAL — filing an F7 that supersedes a filed return now reverses the SOURCE return's apportionment journal INSIDE the same filing transaction (the pre-fix shape double-posted: the ledger's GST-Input carried both the source's and the F7's adjustment entries — the filed boxes were correct, the general ledger was not); the F7's filing declaration gains the ADDITIVE `supersession_reversal` block: `{"posted": true, "entry_id": ..., "entry_date": ...}` when the source's entry reversed, `{"posted": false, "skip_reason": "no_apportionment_entry" | "reversal_error"}` on the skip lanes (the F7's own filing proceeds on every lane — the statutory act never blocks); (2) THE OVERRIDE-DIVERGENCE DISCLOSURE — filing a REVIEWED return WITH `boxes` overrides now adds the ADDITIVE `override_divergence` block to the filing declaration: `{"diverged": bool, "changed_boxes": [{box, reviewed, filed}], "reviewed_by", "reviewed_at", "filed_by", "note"}` — the operator-visible trail on the segregation gap (the reviewer's acknowledgment covered the REVIEWED figures; the block discloses which figures actually filed). Plus the operator-invisible: the ORM retention mirrors (`ThresholdSnapshot`/`BankTransaction`/`JournalEntry` org FKs CASCADE → PROTECT — the ORM path now refuses what the DB's ON DELETE RESTRICT always refused), the v1.2.104 rung (the 1.2.102 fresh-boot seed row), and the portability trio (the parity drill's PGBIN_PSQL precedence, the d2c sanitized PATH tempdir, the DSN loader's TEST_PG_PORT pop). The API observables beyond the two: none — no other endpoint, envelope or status-code change anywhere.) (the P312 sprint — the P311 register executed [THE RUNG: v1.2.102 → v1.2.103; the census HOLDS 48/158 — the FK-action move is census-blind; ADR: `docs/REMEDIATION_PLAN_2026-12-27_P312.md`]: FOUR consumer-visible changes: (1) THE APPORTIONMENT POSTING'S HONEST LANES — filing a return whose `apportioned_input_tax > 0` posts the adjustment journal on the candidates `[today, period_end]` (an early or out-of-order filing whose today is GST-locked posts dated the period END — the lane previously silently skipped) and the filing declaration gains the ADDITIVE `apportionment_gl` block: `{"posted": true, "entry_date": ..., "entry_id": ...}` on the happy path, `{"posted": false, "skip_reason": "degenerate_pool" | "no_open_fiscal_period" | "posting_error"}` on every skip lane — the GL note is operator-visible in the receipt, never a silent Box-7-without-GL; the amend seam mirrors the same disclosure in the amendments trail's `apportionment_reversal` member; (2) THE COVERAGE GET PAGINATION — the coverage position read (GET ``{org_id}/peppol/invoice-now-coverage``) gains the ADDITIVE `?limit=&offset=` knobs (absent the knobs the response is byte-identical; with `limit` the `rows` list slices and the payload gains the ADDITIVE `pagination` block `{count, limit, offset, next, previous}` — the unbounded rows read the 2026-12-23 audit family's M-04/M3/CON-M3 row); (3) THE DEGRADED DASHBOARD KEY PARITY — the empty/degraded dashboard payloads carry `bills_overdue: 0` (the three shapes now carry key parity with the healthy payload — the web zod schema requires the key); (4) THE NESTED VALIDATION-MESSAGE LEAF WALK — the 400 envelope's `message` field walks the list-of-dicts shape to the first leaf (a `{"lines": [{"unit_price": ["msg"]}]}` body now answers `"lines[0].unit_price: <msg>"` instead of the generic "Validation failed"). Plus the operator-invisible: THE RUNG v1.2.103 (the `gst.threshold_snapshot` + `banking.bank_transaction` org FKs CASCADE → RESTRICT — an org with statutory evidence rows now REFUSES deletion at the DB level), the port seam (`TEST_PG_PORT` for the test tree), the isascii digit hardening (Arabic-Indic digits now refuse at the UEN/LEI/account-code inputs with the same typed 400s), and the break-glass reason field's visible label. The API observables beyond the four: none — no other endpoint, envelope or status-code change anywhere.)

> **Version**: 3.100.7 (the P310 sprint — the five 2026-12-26 audit reports' repo-side convergence [THE RUNG: v1.2.101 → v1.2.102; the census HOLDS 48/158 — the CHECK move is census-blind; ADR-P310: `docs/REMEDIATION_PLAN_2026-12-26_P310.md`]: SEVEN consumer-visible changes: (1) THE REQUIRED-CLAIMS DOCTRINE — every authenticated endpoint now REFUSES an access token whose payload carries NO `tv` (the security epoch) or NO `sid` (the session-lineage id) with the TYPED 401 `access_revoked`, message "Session token missing required claims; sign in again." — the platform mint has stamped BOTH claims on every login since P243/P251, so the only tokens the refusal can hit are pre-rung mints past their hour TTL or foreign coins; a correct consumer that logs in through `/api/v1/auth/login/` (or refreshes through `/api/v1/auth/refresh/`) is byte-identical — every minted token carries the pair; (2) THE BANK ACCOUNT BALANCE TRUTH — `GET /api/v1/{org_id}/banking/bank-accounts/` (list and detail) gains the ADDITIVE read-only `current_balance` (the GL account's live balance: the journal-line `base_debit − base_credit` sum on the account, the same source the ledger page reads — cents-quantized ROUND_HALF_UP); the headline figure the web Banking card shows becomes `current_balance` with the `opening_balance` labelled "Opening"; (3) THE APPORTIONMENT'S GL COUNTERPART — filing a return whose `apportioned_input_tax > 0` (`POST /api/v1/{org_id}/gst/returns/{return_id}/file/`) now posts ONE statutory adjustment journal entry (`source_type = 'GST_APPORTIONMENT'`, `source_id` = the return id, narration "GST apportionment adjustment for return <period>"): Dr GST-Input (1600) the apportioned total / Cr each expense account that carried the period's capitalized residual pool, pro-rata by the account's share, largest-remainder so the credits sum EXACTLY; the amendment seam posts the full reversal (every leg flipped) — the ledger's 1600 movements now reconcile to Box 7 BY CONSTRUCTION (the standing invariant, previously violated by exactly the apportioned amount); (4) THE DASHBOARD OVERDUE SPLIT — the dashboard payload's `overdue` count becomes SALES-INVOICE-only (the receivables card's own framing) and the payload gains the ADDITIVE `bills_overdue` (PURCHASE_INVOICE); the compliance alert's message names its population honestly ("N sales invoice(s) overdue for payment"); (5) THE FULL-TAX-INVOICE SUPPLIER-ADDRESS ARM — `POST /api/v1/{org_id}/invoicing/documents/{document_id}/approve/` on a GST-registered org SALES_INVOICE whose total incl. GST exceeds **S$1,000** now ALSO refuses with the typed 400 `validation_error` when the ORG'S own `address_line_1` is blank ("…requires the supplier's address — set it in Settings before approving.") — the P129 gate previously checked the CUSTOMER's name/address only; IRAS "Invoicing Customers" requires BOTH sides; the refusal lands INSIDE the atomic block BEFORE the legal-number allocation (a refused document never consumes a serial); (6) THE VALIDATION-ENVELOPE FLATTENING — every 400 validation envelope's `message` field and `details.field_errors` values are now PLAIN STRINGS (the error path walks to the leaf; DRF `ErrorDetail(...)` reprs never reach the response body — the nested-dict-first body that previously answered `"{'0': {'account_id': [ErrorDetail(...)]}}"`-shaped repr leaks now answers `"lines[0].unit_price: A valid number is required."`-shaped messages); (7) THE PDF UEN CONDITIONAL — the tax-invoice and quote PDFs no longer print "UEN: None" when the org carries no UEN (the line renders only when set); plus the operator-invisible: the internal bank-to-bank transfer netting (a transfer's two cash legs net to zero — internal movements are never counted as cash paid to IRAS in the F5 evidence model) and the N+1 hoist in the cash-magnitude query (one query per return). The API observables beyond the seven: none — no other endpoint, envelope or status-code change anywhere.)

> **Version**: 3.100.6 (the P273 sprint — the coverage declaration's UI-arm vocabulary honesty: the position read's `return` block gains the ADDITIVE `status` member [the filed-period pre-disclosure — the declaration form gates on the immutable family FILED/AMENDED/EXPIRED before the operator types]; the CoverageDialog's form gains the direction/document-type/supply-type selects + the required exclusion reason + the period-bounded date input — the POST's own full declaration vocabulary, reachable from the only UI write path at last). No endpoint, envelope, or status code changed beyond the additive read key.

> **Version**: 3.99.55 (the P250 sprint — the GST InvoiceNow coverage ledger's web surface: the CoverageDialog on the reports page — the returns table's Coverage row action opens the per-return position [the badges, the never-submitted gap callout, the activation honesty verbatim, the ledger rows with the earlier-of deadlines, the INWARD declaration with the typed refusals inline]).

> **Version**: 3.99.54 (the P249 sprint — the GST InvoiceNow coverage ledger: `GET/POST /api/v1/{org_id}/peppol/invoice-now-coverage/` — the member-open position read [the honest activation note: `is_configured` is the AP presence, NOT the C5/IRAS activation] + the filer-gated declaration [CanFileGST; the typed refusals `coverage_duplicate_document` / `coverage_period_filed`]).

> **Version**: 3.99.53 (the P248 sprint — the break-glass record web surface: the settings card + the File refusal's sole-filer flavour link; no API shape changed this wave — the GET/POST /{org_id}/filing-break-glass/ contract stands.)

> **Version**: 3.99.52 (the P247 sprint — the UEN claim position web surface: the settings page now shows the claim lifecycle; no API shape changed this wave — the GET /{org_id}/uen-claim/ read stands.)

> **Version**: 3.99.51 (the P246 sprint — the settlement-ledger web surface: the reports page's Settlement action now surfaces the position read (with the P245 cash arm) + the link-cash flow in the web UI; no API shape changed this wave — the 3.99.50 endpoints stand.)

> **Version**: 3.99.50 (the P245 sprint — the settlement cash/GL linkage wave [v1.2.83 → v1.2.84, the census HOLDS 46/151; ADR-P245: `docs/REMEDIATION_PLAN_2026-12-18_P245.md`]: the new `POST /api/v1/{org_id}/gst/returns/{return_id}/allocations/{allocation_id}/link-cash/` seam and the settlement position read's cash arm — `cash_state` (DECLARED_SETTLED / PARTIAL_CASH_LINKED / CASH_RECONCILED) beside the declared `state`, with `linked_sum`, `unlinked_amount`, and the bank-side `unmatched_cash` figure. The typed refusals: `cash_evidence_one_only` (400), `allocation_reversed` (400), `cash_evidence_org_mismatch` (404), `cash_evidence_currency_mismatch` (400), and `cash_evidence_already_linked` (409) — an identical re-link returns the row unchanged, the P243 replay doctrine.)

> **Version**: 3.99.49 (the P244 sprint — the schema-rung ledger wave [THE RUNG: v1.2.82 → v1.2.83, the census MOVES 45/150 → 46/151; ADR-P244: `docs/REMEDIATION_PLAN_2026-12-18_P244.md`]: TWO consumer-visible changes: (1) THE F7 CORRECTION WINDOW — the amendment flow REFUSES a FILED return more than five years past its period close with the typed 400 `f7_correction_window_expired` (the boundary day accepts); (2) THE BOOT-TIME RUNG REPORT — the Django system-check registry gains `ledgersg.E111` (the schema-rung drift gate): a ledger trailing the tree's schema file answers the compatibility WARNING naming the apply script.)

> **Version**: 3.99.48 (the P243 sprint — the five-report validation wave [THE FIVE-RIDER RUNG: v1.2.81 → v1.2.82; the census HOLDS 45/150 — two columns, one partial unique index, one function body, one deferred trigger; ADR-P243: `docs/REMEDIATION_PLAN_2026-12-18_P243.md`; the five external reports: `docs/Independent_Code_Review_Audit_Report_2026-12-18_{1..5}.md`, every row validated and dispositioned — the dev/demo-posture family IGNORED per the owner's standing instruction]: EIGHT consumer-visible changes, all landing from the five 2026-12-18 external audit reports' validated rows: (1) THE SETTLEMENT FINGERPRINT — `POST /api/v1/{org_id}/gst/returns/{return_id}/allocations/` with a REUSED idempotency key but a CHANGED payload (amount, date, reference, type, or reversal target) now answers the typed 409 `idempotency_payload_mismatch` instead of the stale row's 201 (the identical replay still answers the original row — the duplicate-retry contract byte-unchanged; pre-rung rows answer unchanged); (2) THE REVERSAL RACE — a concurrent second correction of one POSTED allocation answers the typed `allocation_already_reversed` (the new partial unique index `uq_settlement_allocation_reverses` is the DB backstop — two REFUND rows against one target can no longer both commit); (3) THE UEN STATUTORY GATE — the org policy key `require_verified_uen_filing` (the P157 registry, default OFF): knob ON, the filing seam and the Peppol pre-dispatch refuse a PENDING / effectively-EXPIRED UEN claim with the typed `uen_claim_unverified` (VERIFIED and LEGACY orgs proceed; knob OFF keeps the demo/sandbox posture); (4) THE RECEIPT DISCLOSURE — the GST return detail carries the additive `uen_claim_status` (the statutory artifact records the identity's verification state, knob-independent); (5) THE DEADLINE SURFACE — `GET /api/v1/{org_id}/gst/returns/deadlines/` now includes OVERDUE unfiled returns (the pre-fix `>= today` bound hid them silently — the penalty-bearing state is exactly the one the banner must not hide), each row carries the additive `overdue` flag, and the envelope carries the additive `missing_periods` disclosure (the expected periods derived from `gst_filing_frequency` + `gst_reg_date` with no return row); (6) THE STRICT REPORT PARAMS — `GET /api/v1/{org_id}/reports/financial/` answers the typed 400 `unknown_query_param` for an unknown query-param NAME (a mistyped `?report=balance-sheet` previously returned the default profit-and-loss — a plausible-but-wrong statutory report); (7) THE STORECOVE CONFIG TRUTH — a Storecove org without `access_point_legal_entity_id` reads `is_configured: false` and the pre-dispatch refusal NAMES the missing field (the AP's own mandatory legalEntityId, checked BEFORE any XML generation); (8) THE TOKEN EPOCH — access and refresh tokens now carry a `tv` claim exact-matched against the user's security epoch: a token minted before ANY security-lifecycle event (the password change, the MFA arm/disarm, the passkey arm/remove, the email-token reset, the breach flag) dies at its NEXT request — the same-second residual of the previous cutoff comparison is closed by construction (tokens minted AFTER the event — the breach-corpus discovery login's own fresh mint — survive unchanged).)

> **Version**: 3.99.47 (the P242 sprint — the re-baseline audit wave [THE INDEX RIDER: v1.2.80 → v1.2.81; the census HOLDS 45/150 — an index adds neither a table nor a policy, the first census-HOLD rung with an object change since P204; ADR-P242: `docs/REMEDIATION_PLAN_2026-12-17_P242.md`; the audit record: `docs/Codebase_Rebaseline_Audit_Report_2026-12-17_P242.md`]: NO new API route — the wave lands the register-closure epoch's fresh-eyes re-baseline over the never-externally-audited P236–P241 era and its two execution-proven Medium rows: (1) RB1 — the one-live-record invariant's own DB backstop: the partial unique index `uq_filing_break_glass_one_active (org_id) WHERE status = 'ACTIVE'` on `core.filing_break_glass` (the audit's live probe landed TWO ACTIVE rows on the unfixed tree; the genuine create-race now converts to the same typed `break_glass_already_active` refusal the gate answers — never a 500; EXPIRED/REVOKED rows never block a fresh emergency: the P241 journey byte-unchanged); (2) RB2 — the Y18 breach-flag residual closed: the seventh security-lifecycle event — `_alert_user` now stamps the P229 `access_revoked_before` cutoff in the flag's atomic write, so a corpus-hit (presumed-compromised) user's OTHER devices answer the typed 401 `access_revoked` at their next request (the discovery login survives by construction: `login_user` screens BEFORE the mint); the P141 `password_reset_required` next-login refusal and the retire-password flow unchanged. The register after this wave: RB1/RB2 CLOSED — Y17 + the UX/scope notes + the branch-protection owner action stay REGISTERED; the dev/demo-posture family stays IGNORED per the owner's standing instruction.)
> **Version**: 3.99.46 (the P241 sprint — the M07-deeper sole-filer break-glass record wave [THE SCHEMA RUNG: v1.2.79 → v1.2.80; the census MOVES 44/147 → 45/150 — the NEW `core.filing_break_glass` emergency-grant table (its three org-scoped §17b policies, NO DELETE: immutable evidence) + the org-scoped `core.expire_stale_filing_break_glass()` SECURITY DEFINER sweeper; ADR-P241: `docs/REMEDIATION_PLAN_2026-12-17_P241.md`]: the four audit reports' recommended fix (LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09: "require an explicit time-limited sole-filer break-glass record with expiry and independent review") landing: (1) `GET /api/v1/{org_id}/filing-break-glass/` — the member-open posture read (the P210 read doctrine: `IsOrgMember`, no step-up): the envelope `{"filing_break_glass": {record_id, record_status, reason, created_by, expires_at, days_remaining, reviewed_by, reviewed_at, review_note, revoked_at, window_days}}` — `record_status` is the honest state machine: `NONE` (no record) · `ACTIVE` (the time-limited grant: `days_remaining` + `expires_at` + the reason disclosed; `window_days` is the `FILING_BREAK_GLASS_WINDOW_DAYS` setting, default 7 — deliberately shorter than every 14-day grace in the repo) · `EXPIRED` (the effective state — the P144 read-only doctrine: the GET's transaction is `SET TRANSACTION READ ONLY`, so the read COMPUTES a stale ACTIVE record's expiry and writes nothing; the materialising sweep runs at the write seams) · `REVOKED` (the operator's terminal cancellation); (2) `POST /api/v1/{org_id}/filing-break-glass/` — the EXPLICIT act (`CanFileGST` + the "filing" step-up window — the P194 central policy reuses the filing family's own scope; one 5-minute window covers create-the-record and file-the-return): body `{"reason": "..."}` with the typed refusals `break_glass_not_required` (strict four-eyes is off — no gate to break), `break_glass_second_filer_available` (the second filing-capable member IS the remedy), `break_glass_already_active` (one live grant at a time), `break_glass_reason_required` (the deliberate act's own words); the 201 carries the position envelope; (3) the filing-gate carve-out (the SOLE-FILER shape ALONE: the `require_four_eyes_filing` knob ON + reviewer == filer + the filing-capable census < 2, re-read at filing time): an ACTIVE record lets the filing PROCEED and the filing emits its critical `FILING_BREAK_GLASS_USED` audit row naming the statutory return; without a record the typed `reviewer_filer_same` refusal now names the break-glass seam — the count gate (knob OFF, ≥2 filers) and every MFA refusal are NEVER break-glass-able (the record substitutes no credential); (4) the payment-seam MFA answer (the register's own question, answered YES): under `REQUIRE_FILING_MFA` (production ON, dev/testing keep the P150 grandfather doctrine) BOTH `gst_payment` seams — `POST .../pay/` and `POST .../allocations/` — refuse a factor-less PRIVILEGED actor with the typed `payment_mfa_required` (money evidence waits for the factor, exactly like the return itself; the filing seam keeps its own `filing_mfa_required`); (5) the operator shell (`manage.py filing_break_glass_admin` — the `mfa_unlock_totp_device` / `uen_claim_admin` convention; NO HTTP surface for the privileged actions, the org has no second reviewer BY CONSTRUCTION): `--review --record <uuid> --note <text> --as-user <operator> [--commit]` stamps the INDEPENDENT review (`reviewed_by`/`reviewed_at`/`review_note` — metadata, never a status; an ACTIVE record stays usable within its window) and `--revoke --record <uuid> [--reason] --as-user <operator> [--commit]` kills the grant going forward (terminal; the operator review/revocation emit their critical `FILING_BREAK_GLASS_REVIEWED` / `FILING_BREAK_GLASS_REVOKED` audit rows); dry-run by default, `--commit` lands the write; (6) the P240 rider (the same seam class, caught live by this wave's probe): the `GET /api/v1/{org_id}/uen-claim/` position read now COMPUTES a stale PENDING claim's effective `EXPIRED` state and writes nothing (the pre-P241 read carried the sweeper unconditionally — inside a read-only GET with a stale claim standing, the sweeper's UPDATE refused: the latent 500, closed; the materialising sweep + the uen release keep running at the P240 write seams — the duplicate gate, the create/PATCH seams, the operator shell).
>
> **Version**: 3.99.45 (the P240 sprint — the M06-deeper claim-then-verify UEN lifecycle wave [THE SCHEMA RUNG: v1.2.78 → v1.2.79; the census MOVES 43/144 → 44/147 — the NEW `core.uen_claim` lifecycle table (its three org-scoped §17b policies, NO DELETE: immutable evidence) + the `core.release_expired_uen_claims()` SECURITY DEFINER sweeper; ADR-P240: `docs/REMEDIATION_PLAN_2026-12-17_P240.md`]: the four audit reports' recommended fix (LSG11-M04 / LSG13-M04 / LSG14-M04 / LSG15-M08: "Introduce claim-then-verify ownership, neutral unauthenticated errors, time-limited reservations, and audited dispute/transfer handling. Preserve duplicate protection without making it an existence oracle.") landing: (1) `GET /api/v1/{org_id}/uen-claim/` — the member-open position read (the P210 read doctrine: `IsOrgMember`, no step-up): the envelope `{"uen_claim": {claim_id, claim_status, uen, claim_uen, entity_name, claimed_at, expires_at, days_remaining, evidence_reference, verified_at, released_at, window_days, legacy_reservation}}` — `claim_status` is the honest state machine: `NONE` (no UEN, no claims) · `LEGACY` (a pre-rung holding — the org's uen stands, no claim row exists, never re-released) · `PENDING` (the time-limited reservation: unverified, the window counting down — `days_remaining` + `expires_at` disclosed) · `VERIFIED` (the operator-evidenced standing reservation — `evidence_reference` + `verified_at` disclosed) · `EXPIRED` / `RELEASED` / `TRANSFERRED` (the terminal releases — the evidence retained, the reservation gone); (2) the CREATE seam (`POST /api/v1/organisations/` with a `uen`) now CLAIMS the reservation: a PENDING `core.uen_claim` row lands in the same transaction with the 14-day window (the `UEN_CLAIM_WINDOW_DAYS` setting); the create's wire contract is UNCHANGED (the same 201, the same neutral duplicate refusal — the P237 copy holds); (3) the RESERVATION IS TIME-LIMITED: an unverified (PENDING) claim past its window EXPIRES — the lazy sweeper releases the org row's `uen` back to the pool and the legitimate entity re-claims it WITHOUT database edits (the audit's own acceptance line); a VERIFIED claim never expires; (4) the PATCH seam (`PATCH /api/v1/{org_id}/settings/` with a `uen` change) relinquishes the old claim (RELEASED) and lands a fresh PENDING claim for the new UEN; a `uen` clear is the same relinquish; (5) the DEACTIVATION seam (`DELETE /api/v1/{org_id}/` — the step-up-gated soft delete) RELEASES the org's live claim and returns the reservation to the pool (LSG11-M04's own line: "Release the UEN on org deactivation"); (6) the operator lifecycle actions (verify / transfer / release) ride the MANAGEMENT SHELL — `manage.py uen_claim_admin --verify --claim <uuid> --evidence <ref> --as-user <operator> [--commit]` (PENDING → VERIFIED with the evidence; dry-run by default) · `--transfer --uen <uen> --to-org <uuid> --evidence <ref> [--commit]` (the audited dispute/transfer: the holding claim → TRANSFERRED with its org's reservation released; the target org's successor claim → VERIFIED with the evidence and the `supersedes_claim_id` chain) · `--release --claim <uuid> [--reason <text>] [--commit]` (the explicit release) — every committed action emits its critical `UEN_CLAIM_VERIFIED` / `UEN_CLAIM_TRANSFERRED` / `UEN_CLAIM_RELEASED` audit row (the P126 doctrine); there is deliberately NO HTTP surface for the privileged lifecycle actions (the mfa_unlock_totp_device convention — the operator shell IS the recovery channel); the P237 floor stays green: the neutral duplicate copy and the DB UNIQUE protection are unchanged (a live PENDING/VERIFIED claim or a LEGACY holding still refuses with the same neutral copy — the oracle stays shut))
> **Version**: 3.99.44 (the P239 sprint — the M05-deeper settlement-allocation ledger wave [THE SCHEMA RUNG: v1.2.77 → v1.2.78; the census MOVES 42/141 → 43/144 — the NEW append-only `gst.settlement_allocation` (its three org-scoped §17b policies, NO DELETE: append-only) + the `gst.enforce_allocation_append_only` trigger; the first new table since P197; ADR-P239: `docs/REMEDIATION_PLAN_2026-12-17_P239.md`]: FOUR consumer-visible changes, the four audit reports' recommended fix (LSG11-M08 / LSG13-M02 / LSG14-M05 / LSG15-M06: "append-only settlement allocations with full/partial/over/refund states, idempotency keys, liability/cash reconciliation, and controlled corrections, kept separate from the statutory amounts") landing at last: (1) `POST /api/v1/{org_id}/gst/returns/{return_id}/allocations/` — record ONE settlement allocation against the FILED Box-8 liability: `{"allocation_type": "PAYMENT"|"REFUND", "amount": "500.00", "payment_date": "YYYY-MM-DD", "payment_reference": "...", "idempotency_key": "<caller-chosen unique-per-return key>"}` → 201 with the row (`status: "POSTED"`); a PAYMENT records money paid TO IRAS (partial, full or OVER — the position reconciles to the cent); a REFUND records money FROM IRAS against the overpaid credit or the refund position and REFUSES beyond it (the typed 400 `refund_exceeds_credit` carrying both numbers); the idempotency contract — a retried POST with the same key answers the SAME row (201 both times, ONE contribution; the DB UNIQUE is the concurrent backstop); the MFA-enabled caller needs the fresh step-up window (scope `gst_payment`, the pay seam's own — the P149/P173 lineage doctrine); (2) the controlled CORRECTION rides the same route with `"reverses_allocation_id": "<the mistaken row's id>"` — the replacement (same type, the true figures) lands POSTED and the target flips to REVERSED in the same transaction: its evidence is RETAINED (immutable — the ledger never rewrites figures, DELETE never applies), its contribution drops to zero, and the position re-reads to the cent; the gates: the target must be a POSTED ledger row on the same return (the typed 400 `allocation_not_correctable`; the pay seam's own row is the statutory one-shot evidence — its correction path is the amendment flow), the type must match (the typed 400 `correction_type_mismatch`), and the correction retry under the same idempotency key is idempotent; (3) `GET /api/v1/{org_id}/gst/returns/{return_id}/settlement/` — the liability/cash reconciliation read (member-open, the P210 read doctrine): `{"settlement": {"liability" (the FILED Box 8), "payments_total", "refunds_total", "allocated", "outstanding", "credit", "refund_outstanding", "state", "sub_sgbfive_disregard", "legacy_payment_evidence", "allocations": [the immutable rows]}}` — the states: `OUTSTANDING` → `PARTIAL` → `SETTLED` → `OVERPAID` (with the credit figure) beside `NOTHING_PAYABLE` / `REFUND_PENDING` / `REFUND_PARTIAL` / `REFUND_RECEIVED`, with the IRAS sub-S$5 disregard at the boundary (iras.gov.sg "Completing GST returns": a net GST payable or refundable below S$5 needs no payment or refund and is not carried forward — the states `NO_PAYMENT_REQUIRED` and `NO_REFUND_MADE` carry it, and `sub_sgbfive_disregard: true` discloses it); a pre-rung P149 stamp (a return paid before the ledger existed) contributes IMPLICITLY and is disclosed under `legacy_payment_evidence` — never a double count; (4) the one-shot `POST .../pay/` contract is UNCHANGED (the exact-liability full-settlement seam, the P237 `settlement_amount_mismatch` / `nothing_payable` refusals, the P206 declared-date stamps) and now ALSO appends its own ledger row in the same transaction (key `pay-seam:{return_id}`) so the two surfaces never diverge — with ONE new typed refusal: on a return whose ledger already holds POSTED allocation rows the pay seam answers the typed 400 `already_settled_via_allocations` (the stamps would double-count the same money; record further evidence on the allocations route or reverse the standing rows through the correction flow first).
> **Version**: 3.99.43 (the P238 sprint — the M04-deeper compute wave [NO schema rung; v1.2.77 holds; the census HOLDS at 42/141]: THREE consumer-visible changes: (1) the F8 auto-include compute (ADR-P238) — `POST /api/v1/{org_id}/gst/returns/{return_id}/` (the generate/ recompute route, `?force=true` included) on an F8 whose qualifying claimed-or-acquired retained-asset OMV exceeds S$10,000 (neither the going-concern exception nor the explicit-none declaration standing) now derives the deemed supply into the computed boxes itself: Box 1 += the qualifying OMV, Box 6 += the 9% output tax quantized to cents ROUND_HALF_UP, Boxes 4/8 re-derived, the 18/20 pair re-run — so the filing journey simplifies to compute → review → file WITHOUT the manual box-override payload (the P237 `retained_asset_boxes_incomplete` file gate stays as the override path's backstop: a tendered override below the computed deemed supply still refuses; over-statement still files); the going-concern exception, the explicit-none declaration, the exactly-S$10,000.00 boundary (the EXCEEDS doctrine), and the never-claimed/never-acquired class are all unchanged, and a forced recompute is idempotent (every recompute re-reads the base boxes fresh from the documents and re-adds the deemed supply exactly once — the segment's own trading supplies and the deemed supply coexist in the same boxes without double-count or loss, the straddle guarantee); (2) the final-return checklist read — `GET /api/v1/{org_id}/gst/returns/{return_id}/` on a COMPUTED F8 whose schedule routes now answers the box1_box6_routed item's detail with the compute's routing figures ("the compute routed the deemed supply into the boxes — Box 1 carries the qualifying OMV … Box 6 the 9% output tax …"), never the stale "route … at filing" manual-override copy (the routed done-flag stays FILED-only — the evidence doctrine); (3) the RetainedAsset model contract re-aimed to the ADR-P238 doctrine (the P111 "the platform never computes the output tax on the schedule" freeze retired for the qualifying class alone — the operator's own figures and the non-qualifying rows never compute). Operator-side: the standing register's remaining rows — the settlement allocation ledger, the UEN claim-then-verify lifecycle, the sole-filer break-glass record — remain REGISTERED (each its own schema-rung wave).) — the version ladder (each sprint PREPENDS its statement, the register's own convention): 3.99.42 (the P237 sprint — the register-execution wave [NO schema rung; v1.2.77 holds; the census HOLDS at 42/141]: FIVE consumer-visible changes: (1) the stale-DRAFT-F7 gate order — `POST /api/v1/{org_id}/gst/returns/{id}/file/` on a DRAFT F7 past its 14-day window now answers the typed 400 `f7_request_expired` (previously the generic code-less "compute the return first" refusal sent the operator to compute a request IRAS had already deleted); (2) the F8 retained-asset exact-box gate — filing an F8 whose qualifying claimed-or-acquired retained-asset OMV exceeds S$10,000 (no going-concern exception, no explicit-none declaration) with Box 1 and/or Box 6 missing or understated answers the typed 400 `retained_asset_boxes_incomplete` carrying the qualifying OMV and the 9% output tax (route the deemed supply via Box 1 with the GST in Box 6 — over-statement stays fileable, the period's own supplies ride the same boxes); (3) the settlement reconciliation floor — `POST /api/v1/{org_id}/gst/returns/{id}/pay/` now reconciles the tendered amount to the FILED liability (Box 8 net GST): a mismatch answers the typed 400 `settlement_amount_mismatch` (both numbers in the refusal), and a zero-liability or refund-position (negative Box 8) return answers the typed 400 `nothing_payable` (payment evidence records money paid TO IRAS; the refund flows IRAS-side) — record the EXACT filed liability (the UI payment dialog's default amount); (4) the neutral duplicate-UEN copy — an organisation create or PATCH carrying a taken UEN answers the NEUTRAL field error ("This UEN cannot be registered here — verified entity ownership is required..."): the pre-P237 message ("An organisation with this UEN already exists.") was an existence oracle any caller could probe; the duplicate PROTECTION is unchanged (the 400 + the DB UNIQUE constraint); (5) the filing MFA strict profile — deployments running `REQUIRE_FILING_MFA=true` (the PRODUCTION profile's own default; the dev/testing profiles keep the 14-day enrolment-grace grandfather doctrine) refuse a factor-less privileged filer at the filing seam with the typed 400 `filing_mfa_required` (the enrolment route in the details); the factor-holding filer is untouched (the fresh step-up window governs). Operator-side: the standing register's deeper rows — the settlement allocation ledger, the UEN claim-then-verify lifecycle, the sole-filer break-glass record, the F8 auto-include compute — remain REGISTERED (their own waves).) — the version ladder (each sprint PREPENDS its statement, the register's own convention): 3.99.41 (the P236 sprint — the DB-invariant backstop and truth-surface wave [schema rung v1.2.77 — the journal trio's DB backstops; the census HOLDS at 42/141]: THREE consumer-visible changes: (1) `PATCH /api/v1/{org_id}/gst/tax-codes/{id}/` goes STRICT — the statutory family (`code`, `f5_supply_box`, `f5_purchase_box`, `f5_tax_box`, `is_gst_charged`, `effective_from`, `effective_to`, `is_input`, `is_output`) is now DECLARED on the update serializer as typed pass-through fields, so a PATCH carrying a statutory field the pre-P236 serializer silently dropped answers the typed 400 `statutory_field_immutable` (previously 200 with the field dropped and `updated_at` bumped on nothing); an identical-value statutory resubmission still passes (the P226 no-op rule unchanged) and an ALL-no-op PATCH (identical editable values only) no longer writes at all — `updated_at` stays put; `name`/`description`/`is_active` remain editable; (2) the financial reports' aggregation basis is the BASE-currency columns — `GET /api/v1/{org_id}/reports/financial/?report_type=profit_loss` and `?report_type=balance_sheet` (the line items AND the section totals) plus `GET /api/v1/{org_id}/accounts/{account_id}/balance/` now aggregate `base_debit`/`base_credit` (the P98/M-04 convention the trial balance already carried): an FX book (rate ≠ 1) now reports the true base figures under the base-currency label (a USD 100.00 line at rate 1.35 answers SGD 135.00, never the 100.00 transaction figure the pre-P236 surfaces published); SGD-only books are byte-identical (rate 1 ⇒ base == transaction per line); (3) `GET /api/v1/health/` — when `LEDGERSG_BUILD_SHA` is injected, the UNGATED public body's `build_sha` carries the 8-char short form (the unauthenticated surface stops publishing the full 40-char commit identity); the detail-gated body (the matching `X-Health-Token` header) keeps the FULL SHA. Operator-side (no API response change): the journal trio's DB backstops land as the v1.2.77 trigger-body rung — `journal.validate_balance` gains the per-(entry, currency) transaction-column arm (a one-sided TRANSACTION-currency line pair with zeroed base columns — the audit reports' live repro — is refused at COMMIT with the typed UNBALANCED message naming the currency), the NEW `journal.enforce_period_date_window` BEFORE INSERT OR UPDATE trigger refuses an entry dated outside its fiscal period's [start_date, end_date] window (the service layer always gated this — the DB backstop is the belt-and-braces), the NEW `journal.force_posting_txid` BEFORE INSERT trigger coerces any client-supplied `posting_txid` to `txid_current()` (the forged-lineage class dies at INSERT); the schema file gains the `\set ON_ERROR_STOP on` header (a plain `psql -f` load now stops at the PG ≥ 16 guard's refusal instead of continuing past it) with both version banners re-pinned at v1.2.77; the frontend login form renders the `mfa_locked` lockout notice on the COLD form too (previously the mfaStep gate masked it behind the generic invalid-credentials copy); pinned shut by the P236 gate family (16 gate rows + 9 controls across 5 new modules). Prior — > **Version**: 3.99.40 (the P235 sprint — the tombstone-backstop and ratchet-truth wave: THREE consumer-visible changes [schema rung v1.2.76 — the trigger-body rung; the census holds]: (1) the EXPIRED tombstone's DB-level terminality — schema-level (the §11e immutability trigger's DELETE arm widens with the tombstone's own message + the NEW UPDATE arm refuses `OLD.status = 'EXPIRED'` outright: the retired row never recomputes, never extends, never files, never declares, never pays; the retirement write itself is untouched — the guard reads OLD; not reachable through the API's service layer, which refuses EXPIRED at every seam post-P233/P234); (2) `POST /api/v1/{org_id}/gst/returns/{return_id}/pay/` on an EXPIRED row answers the NEW typed 400 `return_expired_unpayable` whose copy names the period's FILED/AMENDED statutory record as the pay seam and the successor F7 once it files (the previous copy advertised "file the return first" — a dead end on a tombstone row: `file_return` refuses EXPIRED with `return_expired_unfileable` post-P234); the generic non-FILED refusal's URL gains the `/api/v1/{org_id}` prefix every other seam message carries; (3) `POST /api/v1/{org_id}/gst/returns/{return_id}/incidental-exempt/` on an EXPIRED row answers the NEW typed 400 `return_expired_undeclarable` BEFORE the pool check (the previous window admitted EXPIRED — a computed-then-expired F7 with a live box3-minus-reg33 pool took the reg 29(3) write, the terminality violation; the pool copy's "Declare after computing" is itself a dead path on a tombstone); the P234 EXPIRED copies widen to name the "FILED/AMENDED record" (`request_f7` accepts both sources). Operator-side (no API response change): the tests-tree mypy ratchet's +123 drift closed — the pin re-pins DOWNWARD 3441 → 3432 and the ratchet joins the suite as a standing pytest row; pinned shut by the P235 gate family (17 rows across 4 modules)). Prior — > **Version**: 3.99.39 (the P234 sprint — the remedy-truth and env-parity wave: THREE consumer-visible changes [NO schema rung — v1.2.75 holds, the census holds]: (1) the EXPIRED tombstone's refusals name the HONEST remedy at both seams — `POST /api/v1/{org_id}/gst/returns/{return_id}/` (the compute/generate seam, `force_recalculate` included) on an EXPIRED row answers the NEW typed 400 `return_expired_immutable` whose copy names the successor F7 as the period's live request and the fresh-request path on the FILED source (the previous copy advertised "Use the amendment flow" — a dead end on a tombstone row: `request_f7` refuses non-FILED/AMENDED sources); `POST /api/v1/{org_id}/gst/returns/{return_id}/file/` on an EXPIRED row answers the NEW typed 400 `return_expired_unfileable` with the same honest remedy copy (the previous generic branch advertised "compute the return first" — a path that dead-ends at the compute seam's immutable refusal post-P233); the FILED/AMENDED contracts at both seams ride unchanged; (2) `POST /api/v1/{org_id}/gst/returns/create-f8/` narrows its concurrent-race catch to the DDL's own violation — a NON-unique integrity failure on the insert (a CHECK/NOT-NULL/FK class) now answers the NEW typed 400 `f8_create_refused` carrying the constraint's own name, never a wrong 201 "race won" (the unique-race class — SQLSTATE 23505 on `uq_gst_return_f5_f8_period` — still answers 201 with the winner's row, the P233 contract unchanged); (3) the retained-asset schedule/declaration window widens to the tombstone — a mutation on an EXPIRED-status F8 answers the standing typed `return_filed_immutable` refusal (previously the window admitted EXPIRED; no production seam mints an EXPIRED F8 — the retirement is F7-only — so the change is defense-in-depth). Operator-side (no API response change): the `WEBAUTHN_RATELIMIT_IP`/`_USER` pair becomes a live env knob (default-parity — env unset: byte-identical budgets); pinned shut by the P234 gate family (19 rows across 4 modules)). Prior — > **Version**: 3.99.38 (the P233 sprint — the terminality-and-truth wave: THREE consumer-visible changes [schema rung v1.2.75 — trigger-body only, the census holds]: (1) `POST /api/v1/{org_id}/gst/returns/create-f8/` answers the NEW typed 400 `f8_degenerate_segment` when the derived final segment is degenerate — a same-day registration (`gst_reg_date == gst_dereg_date`) or a last FILED F5 ending the day before the deregistration date (a one-day final period is not a prescribed accounting period; previously an unhandled 500); the route's idempotence now extends to the CONCURRENT world (a simultaneous double-POST answers 201 with the winner's row for both); (2) the F7 request lifecycle's EXPIRED tombstone is now TERMINAL at every seam: `POST /api/v1/{org_id}/gst/returns/{return_id}/` (the compute/generate seam, `force_recalculate` included) refuses an EXPIRED row with the immutable-statutory-record refusal naming the status — the force-recompute resurrection path (force → COMPUTED → extend → file) is closed; the successor F7 is the period's live request; (3) schema-level: the §11e immutability trigger's evidence-append clause hardens from the LIKE prefix test to the LITERAL prefix test (`left() IS NOT DISTINCT FROM` — a wildcard character inside the historical notes can no longer admit a rewrite of the append-only evidence trail; the NULL→text introduction stays sanctioned as the stamp's own zero-notes shape) — not reachable through the API's service layer; pinned shut by the P233 gate family (20 rows across 2 modules + 5 corpus-pin rows)). Prior — > **Version**: 3.99.37 (the P232 sprint — the F8-creation-route wave: FIVE consumer-visible changes [schema rung v1.2.74]: (1) the NEW endpoint `POST /api/v1/{org_id}/gst/returns/create-f8/` — the F8 final return's public creation, the deregistration journey's own statutory step (previously the service seam was externally unreachable): an EMPTY request body (the segment derives from the org's own filing record — the day after the last FILED F5's period end through `gst_dereg_date`, the registration-start fallback), the `CanFileGST` permission, the `gst_registration` step-up scope (the org toggle and the final return's creation share the ONE ceremony — the P218 scope-stamping doctrine), the typed refusals surfaced verbatim (`gst_dereg_date` unset; `outstanding_returns_unfiled`), idempotent over the period (a second POST returns the same F8); (2) the filing-completeness gate: `POST /api/v1/{org_id}/gst/returns/{return_id}/file/` on an F8 whose retained-asset declaration is unresolved answers the typed 400 `retained_assets_undeclared` — declare the explicit zero, the going-concern exception, or the schedule's stated total first (the declaration is now REQUIRED at filing; the checklist itself stays a read surface); (3) the declaration staleness closure: a schedule mutation (`POST …/retained-assets/` or `DELETE …/retained-assets/{asset_id}/`) VOIDS any standing declaration — the certification dies with the evidence it certified; the re-declare (`declare-final/`) is the remedy before filing; (4) the P231-regression repairs on the F7 lifecycle: filing an F7 whose source is already AMENDED (the amend-then-F7 flow) succeeds — the supersession evidence lands with the honest `previous_status: "AMENDED"` (previously an unhandled 500); a re-request after the 14-day window closes retires the expired request (the row's status reads `EXPIRED` — a new tombstone status, the revision history preserved) and mints the SUCCESSOR with a fresh window; `POST …/extend-f7-deadline/` refuses a PAST `new_deadline` with the typed 400 `invalid_deadline` (a future-but-shortening date is the officer's own direction and stands); (5) schema-level: the §11e immutability trigger's THIRD sanctioned write (the AMENDED-row append-only evidence), the status CHECK widens with `EXPIRED`, and fresh installs land ONE named FK on `source_return_id` (`fk_gst_return_source_return`, `ON DELETE SET NULL` — the CREATE TABLE's inline REFERENCES is gone) — pinned shut by the P232 gate family (24 rows)). Prior — > **Version**: 3.99.36 (the P231 sprint — the F7-supersession wave: FIVE consumer-visible changes, all on the F7 amendment-request lifecycle [schema rung v1.2.73]: (1) `POST /api/v1/{org_id}/gst/returns/{return_id}/request-f7/` now mints a SUCCESSOR F7 when the period's previous F7 is terminal (FILED/AMENDED) — a second request after the first F7 filed returns a NEW DRAFT (a distinct `id`, `revision_no` 2, the source = the just-filed F7), never the terminal UUID's reuse; while an ACTIVE draft exists the request stays idempotent (the same draft returns); a request naming a record that is NOT the period's latest filing answers the typed 400 `stale_f7_source` (the lineage tracks myTax's latest F5/F7/F8 — request against the period's current filed record); (2) every GST return DETAIL read gains the read-only lineage triple — `source_return_id` (the FILED record this F7 corrects; null on pre-rung rows), `requested_at` (the request clock's anchor), `revision_no` (the period's F7 amendment sequence, 1-based); (3) the IRAS 14-day request window is now enforced at filing: `POST /api/v1/{org_id}/gst/returns/{return_id}/file/` on an F7 whose `filing_due_date` is before today answers the typed 400 `f7_request_expired` (filing ON the due date passes — day 14 files, day 15 refuses; F5/F8 statutory due dates are unaffected — a late F5 keeps its late-evidence path); the IRAS officer's different deadline is its own seam — the NEW endpoint `POST /api/v1/{org_id}/gst/returns/{return_id}/extend-f7-deadline/` (body `{"new_deadline": "YYYY-MM-DD", "reason": "…"}`, the correspondence evidence ≥10 chars; the filing permission; ACTIVE F7s only — a terminal row answers the typed 400 `f7_not_active`) records the extension BEFORE filing and the previous deadline + reason land in the notes; (4) filing an F7 now marks its SOURCE return AMENDED in the same transaction — the source's detail read shows `status: "AMENDED"`, the notes line, and the `filing_declaration.amendments` entry naming the F7 (`superseded_by_f7` + `f7_revision`); (5) the F7 proposal (`GET /api/v1/{org_id}/gst/returns/{return_id}/f7-proposal/`) and the filing's confirm trail now source the F7's OWN `source_return_id` first — the F8→F7 lineage proposes against the F8's figures (previously the typed "No FILED (or AMENDED) F5 exists" refusal), and the legacy fallback (pre-rung rows) resolves the period's latest filed return of ANY type. No other endpoint, envelope, or field changes; schema-level: the `gst.return` unique constraint is SPLIT (`uq_gst_return_f5_f8_period` keeps the old F5/F8 one-per-period semantics exactly; `uq_gst_return_f7_active` allows one ACTIVE F7 per period with unlimited historical) — pinned shut by the P231 gate family (19 rows)). Prior — > **Version**: 3.99.35 (the P230 sprint — the seam-completion wave: THREE consumer-visible changes, all tightening the SAME post-event contract P229 introduced: (1) the `401` `access_revoked` now applies to **EVERY authenticated endpoint**, not just the auth namespace — the twelve business view modules (COA accounts, banking, journal entries, Peppol, GST, invoicing/contacts, reports, the audit log, PDPA, organisations, members, fiscal) previously rode stock SimpleJWT and accepted a pre-cutoff access token until its TTL (60 min dev / 15 min prod); after any of the six security-lifecycle events (TOTP MFA enable/disable, passkey add/remove, password change, email-token password reset) the next request on ANY endpoint answers `401` `{"error": {"code": "error", "message": "Session revoked by a security event; sign in again.", "details": {"code": "access_revoked"}}}` — the remedy is the re-login, everywhere; (2) the token-refresh rotation (`POST /api/v1/auth/refresh/`) now refuses a refresh token minted strictly before the event's whole second with the same typed `access_revoked` refusal (a same-second mint survives — the JWT `iat` claim carries whole seconds; a straddling rotation can no longer resurrect a killed lineage beyond the sub-second residual); (3) a signed token with an out-of-range `iat` claim (e.g. a huge negative integer — PyJWT already rejects non-integer and future `iat` at decode) answers the same typed `401` instead of an unhandled 500. No endpoint, envelope, or field changes beyond this widened 401 surface; the per-session `DELETE /api/v1/auth/sessions/{jti}/` rider keeps its TTL-riding shape (REGISTERED).). Prior — > **Version**: 3.99.34 (the P229 sprint — the register-retirement wave: ONE behavioural change [schema rung v1.2.72 — ONE ADDITIVE COLUMN + GRANT EDITS]: the four security-lifecycle events that already revoke every outstanding refresh token — `POST /api/v1/auth/mfa/` confirm (the TOTP arm), the MFA disable, `POST /api/v1/auth/change-password/`, and the email-token password reset — now ALSO kill the acting sessions' outstanding ACCESS tokens at the resource layer (the standing register's V10 / R3 LSG9-L01, "the smallest next candidate"): `core.app_user.access_revoked_before` is stamped by the shared seam and `CORSJWTAuthentication` refuses an access token whose `iat` names a second strictly before the stamp's whole second. Client contract: after any of the four events the next request answers `401` `{"error": {"code": "error", "message": "Session revoked by a security event; sign in again.", "details": {"code": "access_revoked"}}}` — the remedy is the re-login; a token minted in a LATER second than the stamp lives (a same-second mint survives — the JWT `iat` claim carries whole seconds; the residual window shrinks from the access TTL to under one second); a missing `iat` claim is refused outright. No endpoint, envelope or field change beyond this post-event 401; the per-session `DELETE /api/v1/auth/sessions/{jti}/` rider keeps its current TTL-riding shape (REGISTERED). Schema-level: the four §15 REVOKEs (no DELETE on `core.app_user`; `core.currency` / `coa.account_type` / `coa.account_sub_type` read-only to the app role) — not reachable through the API; pinned shut by the P229 gate family (18 rows across 2 modules)). Prior — > **Version**: 3.99.33 (the P228 sprint — the P227-residuals wave: THREE consumer-visible changes [schema rung v1.2.71 — ONE ADDITIVE COLUMN + function-body edits]: (1) the F5 return DETAIL read's `apportionment` block `box13_out_of_scope` now reads the STORED compute truth — the compute persists its own OOS accumulation on the row (schema v1.2.71) instead of the read-time derivation (`box13_total_revenue − box13_document_basis − box13_gl_variance`); a legacy pre-P183 row (the basis/variance pair landed as DEFAULT 0 with no backfill) now reads `"0.00"` and carries NO out-of-scope warning — previously the derivation claimed the row's ENTIRE revenue as out-of-scope on the in-place-upgrade path; computed rows carry the true figure identically; (2) the Box-13 OOS warning line's figure now rounds HALF_UP (matching the apportionment field — the two surfaces can no longer disagree on the last cent of an x.xx50 figure); (3) the tax-code statutory-refusal message's remedy phrase now reads "under a NEW (non-reserved) code string" (message-only — the blocked same-string reading retired); schema-level: `gst."return".box13_out_of_scope NUMERIC(19,4) NOT NULL DEFAULT 0` (additive; legacy rows keep the DEFAULT 0 — the never-computed posture) + the SQL twin's INSERT persists the column + the twin's five dead apportionment RC subtractions removed (numerically identity-preserving) — not reachable through the API's service layer; pinned shut by the P228 gate family (33 rows across 8 modules)]). Prior — > **Version**: 3.99.32 (the P227 sprint — the fresh-eyes-audit wave: FIVE consumer-visible changes [schema rung v1.2.70 — FUNCTION-BODY ONLY]: (1) the F5 return DETAIL read's `apportionment` block gains the additive `box13_out_of_scope` disclosure — DERIVED from the stored identity (`box13_total_revenue − box13_document_basis − `box13_gl_variance`), the figure that EXPLAINS a quiet variance (GL 110 / basis 100 / variance 0.00 → OOS 10.00); a non-zero OOS also gains its own `warnings` line ("Box 13 includes X of out-of-scope supplies… a known reconciling item… no review action required") — the filer finally sees WHY the variance is quiet; (2) `PATCH /api/v1/{org_id}/settings/` now REFUSES `gst_filing_frequency: "semi_annual"` with the choice 400 naming the allowed values (MONTHLY/QUARTERLY — the frequencies IRAS assigns and the system serves end-to-end; pre-existing legacy rows keep the P201 typed-conflict doctrine); (3) the dashboard's "GST Filing Approaching" compliance alert now keys off the LAST ENDED period's due date — the filing ACTUALLY upcoming (a monthly filer sees the 14-day warning before the previous month's month-end due date; the alert was previously mathematically unreachable); the `current_gst_period` card keeps the in-progress window; (4) the tax-code statutory-refusal + system-row messages re-aimed to honest remedies (no more advertising the blocked new-effective-dated-row and shadow-code paths); (5) schema-level: the journal insert seal is now single-definition (the fresh-load clobber class closed — every fresh deployment lands the txid seal) and `journal.entry.posting_txid` is immutable (a re-stamp refused by the guard) — not reachable through the API's service layer; pinned shut by the P227 gate family (36 rows) + the Docker-initdb/health seal-body probes]). Prior — > **Version**: 3.99.31 (the P226 sprint — the 2026-12-16 three-report wave: SIX consumer-visible changes, all typed refusals or additive disclosures [schema rung v1.2.69]: (1) `PATCH /api/v1/{org_id}/gst/tax-codes/{id}/` now REFUSES a statutory VALUE-CHANGE on an org-owned row — `rate`, `f5_supply_box`, `f5_purchase_box`, `f5_tax_box`, `is_gst_charged`, `effective_from`, `effective_to`, `is_input`, `is_output` answer the typed 400 `statutory_field_immutable` (an identical-value resubmission stays 200; `name`/`description`/`is_active` remain editable; the 0..1 range gate still fires first — IRAS rates change by effective-dated rows, never by mutation); (2) `POST /api/v1/organisations/` now REFUSES unknown payload keys with the typed 400 field error naming them + the remedy (previously accepted-then-dropped — `gst_filing_frequency` returned 201 while the org silently defaulted QUARTERLY); (3) the F5 compute's `payment` block: the nested `payment.paid_at` renders the org-zone DATE ("2026-12-10") — the declared `payment_date` carried home verbatim, never the raw UTC instant of the stamp (the audit's live off-by-one: "2026-12-09T16:00:00+00:00"); the top-level `paid_at` keeps the aware-timestamp shape; the already-recorded message prints the org-zone date; (4) the F5 compute payload gains the additive `box13_out_of_scope` disclosure (the out-of-scope document-sum — the KNOWN reconciling item; `box13_gl_variance` now reads the UNEXPLAINED divergence `gl − basis − out_of_scope`, so an out-of-scope-only period no longer trips the `box13_variance_review_required` gate); (5) the dashboard's `current_gst_period` + the deadline alert derive from the org's OWN `gst_filing_frequency` + `gst_prescribed_offset_months` (MONTHLY filers get the calendar month; staggered-quarter registrants their own window; the due date is always the LAST day of the following month — never day 30); (6) schema-level: the journal entry's fiscal-year linkage is tenant-safe + period/year-consistent and the insert seal proves same-transaction lineage (a direct-SQL append in a different transaction is refused by identity) — not reachable through the API's service layer, which posts entry+lines atomically; pinned shut by the P226 gate family (32 rows) + the P224 gate's fresh-DB fix]). Prior — > **Version**: 3.99.30 (the P223 sprint — the report-5/report-6 actionable-follow-ups wave: TWO settings-surface behavioural changes + one journal-input bound: (1) `PATCH /api/v1/{org_id}/settings/` now REFUSES unknown payload keys with the typed 400 field error naming them (previously the 200 false-success with `updated_fields: []` — the silent drop retired); (2) the same PATCH enforces the statutory chronology `gst_dereg_date >= gst_reg_date` (a dereg-before-registration date is the typed 400); (3) the IGDS evidence rules extend to evidence-only writes — on an approved org a PATCH carrying only `igds_approval_date` (future or NULL) or blanking the reference answers the 400 the flip-on gate always carried; (4) `igds_verification` reads "declared" only on an approved org and "none" otherwise at every read surface (the settings GET, the org payload, the audit payload); (5) the journal line pair carries `min_value=0` — a negative debit/credit answers the typed 400 validation error, never the 500; pinned shut by tests/core/test_p223_audit_followups.py (15 rows); no schema rung — v1.2.67 holds]). Prior — > **Version**: 3.99.29 (the P222 sprint — the missing-comma regression-gate wave: an internal-quality wave [the API surface UNCHANGED]; the external mirror-refresh finding's regression gate landed — tests/security/test_audit_vocab_live_census_p222.py, 11 rows; the six latent vocabulary-comma sites closed at source; no schema rung — v1.2.67 holds]). Prior — > **Version**: 3.99.28 (the P221 sprint — the IGDS evidence-model wave: an ADDITIVE settings-surface change [no removal, no rename — the `PATCH /api/v1/{org_id}/settings/` IGDS approval now requires its evidence: `igds_approval_reference` + a not-future `igds_approval_date` when `igds_approved` flips to true (400 field errors otherwise — the Comptroller-approval evidence IRAS demands); the un-approval clears the triple; every IGDS read (the settings GET, the org payload) gains `igds_verification: "declared"` + the evidence read-back keys (the declaration labelled declared-not-IRAS-verified); the toggle emits the typed critical audit rows IGDS_APPROVAL_DECLARED / IGDS_APPROVAL_WITHDRAWN; pinned shut by tests/core/test_igds_evidence_p221.py (13 rows); schema rung v1.2.67]). Prior — > **Version**: 3.99.27 (the P220 sprint — the MFA resolver EXECUTE-hygiene + argument-binding wave: the API SURFACE IS UNCHANGED [no endpoint, envelope, status-code or field change — the wave is a schema rung only, v1.2.66: the internal MFA-policy resolver `core.resolve_enforced_mfa_bindings` now binds its argument to the login GUC `app.current_user_id` (a mismatch answers the empty set; a NULL GUC keeps the trusted-caller path) + the REVOKE-from-PUBLIC EXECUTE pair; every auth-route consult already passes the authenticated actor's own id, so no caller's behaviour moves; pinned shut by tests/security/test_mfa_resolver_execute_binding_p220.py (8 rows)]). Prior — > **Version**: 3.99.26 (the P219 sprint — the retained-asset integrity-truth wave: ONE error-category change [the F8 retained-asset declaration's non-duplicate integrity failures now surface the honest typed `retained_asset_refused` refusal carrying the constraint's own text in the message, instead of the misleading `retained_asset_duplicate` "already on the schedule" remedy — the named UNIQUE(return_id, description) violation keeps the standing duplicate refusal unchanged; pinned shut by tests/gst/test_retained_asset_integrity_truth_p219.py (5 rows)]). Prior — > **Version**: 3.99.25 (the P218 sprint — the step-up scope-stamping + unlock-audit-atomicity wave: ONE BEHAVIOURAL change [a step-up window now covers ONLY its own scope — the whole twelve-scope registry is stamped, so a window opened for one seam (say the F5 filing) no longer satisfies another (the GST payment, the disarm, the passkey removal, the org deactivation) within the TTL; every sensitive operation re-ceremonies for its own scope; the ceremony payloads' optional `scope` field is the threading mechanism the web client already carries; the typed 403 `mfa_step_up_required` envelope is unchanged — only its frequency for cross-scope reuse changes] + the operator-unlock `mfa_unlock_totp_device --commit` now lands its reset + audit row atomically (an unlock that cannot be audited does not happen) — pinned shut by tests/security/test_step_up_stamping_unlock_audit_p218.py (9 rows)]. Prior — > **Version**: 3.99.24 (the P217 sprint — the invoicing-truth + settings-surface wave: THREE API-contract changes [the invoicing documents summary envelope gains `total_outstanding_ar` + `total_outstanding_ap` — the legacy `total_outstanding` is now the AR netted figure (CNs net, payables separate, `overdue_count` counts the AR invoice family only); the organisation settings PATCH accepts `gst_dereg_date` (the F8 final return's own dependency — GST-critical step-up-gated, set-requires-GST-registered) + the settings GET carries it; a credit note against an unapproved (DRAFT/SENT) original now answers the typed 400 refusal; the manual journal on the equity class (3000/3200) now posts while GST/controls/retained-earnings still refuse; an organisation integrity violation that is NOT the UEN unique constraint now answers the typed `integrity_refused` error naming the constraint — pinned shut by tests/invoicing/test_summary_journal_org_truth_p217.py (16 rows)]. Prior — > **Version**: 3.99.23 (the P216 sprint — the truth-corpus + payment-evidence-bounds wave: ONE API-contract change [a future-dated `payment_date` on POST /gst/returns/{id}/pay/ now answers the typed 400 `future_dated_payment` — the settlement evidence records what already happened; the serializer bound + the pay_return parity seam carry it]; the IGDS filing-amounts presentation tail [Boxes 18/19/20 join the whole-dollar set — IRAS: only Boxes 6 and 7 carry cents; the exact figures stay in `boxes`]; three operator-message repr-leak sites moved to the plain rendering; the truth-corpus surfaces re-aimed [AGENTS/PAD headers, PAD rows, CLAUDE rows, README roadmap] — pinned shut by tests/security/test_truth_corpus_payment_bounds_p216.py (14 rows)]. Prior — > **Version**: 3.99.22 (the P215 sprint — the host-adaptation env-seam merge wave: the API SURFACE IS UNCHANGED [no endpoint, envelope, status-code or field change — the wave is the Hostinger VPS change request CR-1…CR-4 merged upstream as four default-parity env seams: the Playwright `webServer.url` readiness probe honours `PLAYWRIGHT_BASE_URL`, the testing cache `LOCATION` honours `TEST_REDIS_URL` (the invocation-env-only P62 doctrine), the development `ALLOWED_HOSTS` honours the env in the base profile's `Csv()` idiom, and the five live-DB DSN test files honour `TEST_PG_HOST` (9 sites, the literal VPS socket path merged NOWHERE); env unset on the canonical/CI/docker hosts → byte-identical behaviour by construction; pinned shut by tests/security/test_host_adaptation_env_seams_p215.py (13 rows); no production byte moved]. Prior — > **Version**: 3.99.21 (the P214 sprint — the app-tier doc-truth wave: the API SURFACE IS UNCHANGED [no endpoint, envelope, status-code or field change — the wave is docs + a standing gate only: the backend README + the TESTING guide + the web STARTUP_GUIDE/README pair re-aimed at the live pyproject/schema-header/DB-census/URL-resolver/Makefile/package.json truth sources, pinned shut by tests/security/test_apptier_doc_truth_p214.py (13 rows); no production byte moved]. Prior — > **Version**: 3.99.20 (the P213 sprint — the unpinned-surface truth wave— the unpinned-surface truth wave: the API SURFACE IS UNCHANGED [no endpoint, envelope, status-code or field change — the wave is docs + a standing gate only: the poster's stat-tile family + the Hostinger skill's live rows re-aimed at the live census/manifest/schema-header/plan-register, pinned shut by tests/security/test_unpinned_surface_truth_p213.py (9 rows); no production byte moved]. Prior — 3.99.19 (the P212 sprint — the dependency-security wave: the API SURFACE IS UNCHANGED [no endpoint, envelope, status-code or field change — the wave is the Django 6.0.10 → 6.0.11 patch bump closing the seven-CVE pip-audit register (CVE-2026-132092, the `range`/`in`-lookup SQL-injection row, plus the gis/admin/cache/template-filter six — all fixed in the same-line 6.0.11 patch release) + the `tests/security/test_dependency_security_floor_p212.py` standing gate (+3 backend tests: the CVE floor row, the manifest↔venv coherence row, the floor-constant self-check); an operator-side dependency event, never an API response change; pip-audit + npm audit re-proven 0 vulnerabilities at the bumped tree]. Prior — the P211 sprint — the out-of-band security-notification wave: the API SURFACE IS UNCHANGED [no endpoint, envelope, status-code or field change — the wave is the F-09 register row's closure: the security events the MFA section documents (the device lock, the MFA disable, the recovery-code use) now also queue an out-of-band notification email through the internal email outbox — an operator-side observable, never an API response change; the production SMTP knobs ride the host's environment; the schema rung v1.2.66 widens an internal CHECK constraint — no API-visible object]. Prior — the P210 sprint — the read-posture unification wave: the external API authorization audit's six validated findings closed: (1) the banking 403 typed-envelope family [X-1 — the ten plain-string sites now raise the typed `permission_denied` envelope, the message text unchanged; the LAST plain-string 403 in the API]; (2) the fiscal-year list read [X-2 — `GET /{org_id}/fiscal-years/` is member-open (the read-only Viewer reads the fiscal calendar — the class-level `CanCreateJournals` spill retired)]; (3) the GST returns read [X-3 — `GET /{org_id}/gst/returns/` and the detail GET are member-open (the sibling F7/LPA/deadlines/turnover posture), every write keeps `CanFileGST` at the method level]; (4) the global-role seed idempotence [X-4 — schema rung v1.2.64: the §14a seed's five guarded INSERTs; a re-run of the seed block is a no-op]; (5) the register→login example annotation [X-5 — the P196 example now states the P197 gate: a fresh unverified account's login answers the state-blind 401 until the emailed link is confirmed]; (6) the contact DELETE verb [X-6 — `DELETE /{org_id}/invoicing/contacts/{contact_id}/` answers the bodyless 204 per the P106 doctrine, RFC 9110 §9.3.5])
DOCTRINE for safe-method requests [audit 1's F-05 deeper half — the
PDF route's named closure; CODE-ONLY middleware seam, zero API
contract changes; the API surface is UNCHANGED from 3.76.0: the same
endpoints, the same typed-refusal families, the same envelope
shapes] — the one API-visible semantics change is INVISIBLE to every
correct consumer: GET / HEAD / OPTIONS requests now execute inside
a SET TRANSACTION READ ONLY transaction, so a GET request can never
write and never take a row lock; no current API consumer can
observe the change because no GET endpoint in the tree writes —
the only new observable is a hypothetical future bug class: a
GET-shaped write surfaces as the PostgreSQL typed 25006
read_only_sql_transaction refusal, never a silent write. Prior —
the P143 sprint is the TWO REGISTERED E2E
JOURNEYS [posture-only — zero API changes; the API surface is
UNCHANGED from 3.75.0: the same endpoints, the same typed-refusal
families, the same envelope shapes; the sprint's observables are
e2e-layer: the `e2e/passwordless.spec.ts` journey proves the 3.75.0
passwordless begin + the assertion finish through the real browser
ceremony (the CDP virtual authenticator), and the
`e2e/forced-reset.spec.ts` journey proves the P141 escalation +
cure through a corpus-equipped backend — the runner's
`BREACH_EMAIL_CORPUS_FILE` restart arms the corpus for the
dedicated pair alone; see the P143 Addendum at the tail for the
curl-level reproduction of both journeys). Prior — the P142 sprint
is the passkey passwordless
login [the register's head] + the WebAuthn login-path gate repair
[this session's live find]; the schema rung v1.2.35, constraint-only
— core.webauthn_challenge.kind's CHECK admits 'passwordless']. The
API observables: (a) THE PASSWORDLESS BEGIN —
`POST /api/v1/auth/webauthn/passwordless/begin/` takes the email
ONLY (no password ever): a passkey holder gets the REAL assertion
options (mint the browser ceremony against them, then the SAME
`POST /api/v1/auth/webauthn/assertion/finish/` mints the JWT pair);
unknown emails, inactive accounts, and passkey-less users ALL get
the SAME synthesized 200 decoy shape (a random challenge + one dummy
allow-credential, NO challenge row — the no-enumeration doctrine:
the ceremony simply fails client-side; never distinguishes account
existence); a LOCKED account answers the typed 401 `account_locked`
and a breach-FLAGGED account answers the typed 401
`password_reset_required` (the P141 conservative doctrine — a
flagged account mints no session on ANY factor path). (b) THE GATE
REPAIR — the two-factor `POST /api/v1/auth/webauthn/login/begin/`
now carries the `login_user` gate family: a LOCKED passkey holder
with the CORRECT password answers the typed `account_locked` 401
(previously the begin passed the verdict and minted a challenge —
the P101 lockout and the P141 escalation were bypassable through
the direct path, proven live), and the finish's login mint now
fires the breach-screen rider (a corpus-hit passkey login writes the
alert trio at the mint — the calm rider never blocks it). Prior —
the P141 sprint is the breach-alert
forced-reset escalation [the P140 plan's §4 register row 1 — the
P138 breach-corpus screening's escalation half; the schema rung
v1.2.34, column-only]). The API observables: (a) A breach-flagged
user's login now answers the TYPED 401
`password_reset_required` — `POST /api/v1/auth/login/` with the
CORRECT password still returns
`{"error": {"code": "password_reset_required", "message": "Your
email address appeared in a known data breach and a password reset
is required before you can sign in. …"}}` and NO tokens (the flag
is set by the breach-screening alert trio — the email + the audit
row + the once-stamp — the FIRST corpus-hit login completes and
the alert fires mid-login; every login AFTER that is refused until
the password changes). The gate sits AFTER the password verdict
(never an oracle — a WRONG password still answers
`invalid_credentials`) and BEFORE the second-factor gates (a
flagged user with a confirmed TOTP device gets
`password_reset_required`, not `mfa_required`). The cure is the
existing reset flow: `POST /api/v1/auth/password-reset/` → the
emailed single-use token → `POST /api/v1/auth/password-reset/confirm/`
(the mailbox-proven retirement — clears the flag) or the
authenticated `POST /api/v1/auth/change-password/` (the
old-password-proven settings path — also clears it). The operator
unlock never clears it (a different posture by design). Prior —
the P140 sprint is the MFA posture completion
[the P139 plan's register rows 1 + 2, posture-only — NO schema
change, v1.2.33 holds]. The API observables: (a) the P136 MFA trio
gains its ratelimit budgets — `POST /api/v1/auth/mfa/` (the
enrollment begin) carries the per-IP + per-user knobs
(`MFA_ENROLL_RATELIMIT_IP`/`_USER`, 10/min + 5/min), `POST
/api/v1/auth/mfa/confirm/` the per-user knob
(`MFA_CONFIRM_RATELIMIT_USER`, 10/min — defense in depth over the
device-scoped 5×/15-min lockout), and `POST
/api/v1/auth/mfa/deactivate/` the per-user knob
(`MFA_DEACTIVATE_RATELIMIT_USER`, 5/min — the surface's REAL gate:
its password re-auth calls authenticate() directly, bypassing the
P101 account-lockout state); the status `GET` stays unlimited (the
enroll decorators are method-scoped to POST). Sustained abuse of
any of the three now answers the standard **429** envelope. (b) The
login `totp_code` field now accepts BOTH the 6-digit code AND the
10-char single-use recovery code through the API's own clients —
the web login UI's input was widened to match (the pre-P140
`maxLength=6` physically blocked the fallback code). Prior — the
P139 sprint is the WebAuthn/passkey surface
[audit 2's H-02's THIRD leg — the audit fix list's LAST auth leg,
"WebAuthn for approvers/admins"; schema rung v1.2.33]. The API
observables: (a) SEVEN new endpoints — the passkey family under
`/api/v1/auth/webauthn/`: `GET` (the live credential list),
`POST register/begin|finish/` (the enrollment pair — the options
JSON for `navigator.credentials.create`, then the attestation
payload), `POST login/begin/` (`{email, password}` — the password
verdict first; the assertion options), `POST assertion/begin|finish/`
(the step-up factor's pair; the finish branches on the challenge's
kind — login mints the JWT pair, step_up opens the window), and
`DELETE /api/v1/auth/webauthn/<credential_id>/` (the password
re-auth'd removal). (b) A passkey-only user's password login answers
the TYPED 401 `webauthn_required` (the `mfa_required` mirror — AFTER
the password verdict, never an oracle; a confirmed TOTP device WINS
the precedence; the resubmit is the browser ceremony, not a code).
P198: every no-ceremony probe CHARGES the whole live credential set —
5 probes lock (the escalating ladder, the typed `webauthn_locked`
differential); see the P198 addendum. (c) The step-up refusal's `details` now carry `factor: "totp" |
"webauthn"` — the client renders the code input or the passkey
ceremony on it. (d) The privileged-role doctrine: the membership
role-change path refuses the TYPED 400 `privileged_mfa_required`
when the TARGET member holds no confirmed second factor (TOTP or
passkey) and the new role carries any of the seven control flags
(manage-org / manage-users / approve / void / file / banking /
export). See the P139 Addendum for the curl journeys). Prior — the
P137/P138 sprint is the per-operation MFA
step-up + the breach-corpus screening [audit 2's H-02's second leg;
schema rung v1.2.32]. The API observables: (a) ONE new endpoint —
`POST /api/v1/auth/mfa/step-up/` (`{"totp_code": "123456"}` → 200
`{"step_up_expires_at": "…"}` — a fresh authenticator code opens the
5-minute re-verification window; ratelimited at 5/minute per
user-or-IP). (b) The FOUR sensitive seams now answer the TYPED 403
`mfa_step_up_required` to an MFA-enabled actor without a fresh
window — `POST /api/v1/{org}/gst/returns/{return_id}/file/`
(filing), the payment allocation flow (payments), `GET
/api/v1/{org}/audit-log/export/` (exports), and the membership
role-change path (role grants). The refusal's own body IS the
disclosure: `{"error": {"code": "mfa_step_up_required", "message":
…, "details": {"ttl_seconds": 300, "scope": "<filing|payments|
exports|role_grants>"}}}` — a CLI/agent verifies via the step-up
endpoint and re-fires the original request UNCHANGED within the
window. Actors WITHOUT a confirmed device are byte-identical
(opt-in, zero regression). **The grandfather window (R9-M2's docs
claim, stated next to the step-up claim itself):** a PRIVILEGED
factor-less actor (a role holding any of the seven CONTROL flags)
passes the sensitive seams — including filing — inside the 14-day
`mfa_enrolment_deadline` bootstrap window stamped at account/role
grant; past the window the typed 403 `mfa_enrolment_required`
answers instead (the P150 tier doctrine). The org-level
`require_mfa_for_roles` knob (P157) and the four-eyes
`require_four_eyes_filing` toggle (P208) are the org's own
enforcement levers on exactly this class. (c) The breach-corpus screening is
fail-open by posture (the availability doctrine): the
`BREACH_PASSWORD_CORPUS_FILE` / `BREACH_EMAIL_CORPUS_FILE` knobs
default to empty (screening OFF — never a boot gate, never a login
blocker); with a corpus set, a corpus-hit password is refused at
register/change-password and a corpus-hit user receives the
one-time security-alert email at login. See the P137 Addendum for
the curl journeys). Prior — the P136 sprint is the MFA/TOTP core [audit
2's H-02's first leg; schema rung v1.2.31]. The API observables:
(a) `POST /api/v1/auth/login/` gains the optional `totp_code`
(write-only) — a user with a confirmed TOTP device who logs in
WITHOUT a code answers the TYPED 401 `mfa_required` (the response
body carries `{"error": {"code": "mfa_required", "message": …}}`
— the password verdict is NEVER leaked by the refusal; the resubmit
carries `totp_code`); a wrong code answers `invalid_totp`; a
locked device answers `mfa_locked` (carrying the minutes); a
recovery code substitutes (single-use). Users WITHOUT a device are
byte-identical (opt-in). (b) THREE new endpoints — `GET
/api/v1/auth/mfa/` (the status: `{enabled, pending}`), `POST
/api/v1/auth/mfa/` (the enrollment: `{secret,
provisioning_uri}` — shown ONCE, the stored row is Fernet-sealed
under `MFA_ENCRYPTION_KEY`), `POST /api/v1/auth/mfa/confirm/`
(`{code}` → the 8 single-use `recovery_codes`, shown ONCE), and
`POST /api/v1/auth/mfa/deactivate/` (`{password}` — the re-auth). `POST /api/v1/auth/mfa/regenerate-recovery-codes/` (no body — the `recovery_codes` step-up window, 403 `step_up_required` without it; P336/C6: revokes every live recovery code, mints eight new ones and audits the regeneration; rate-limited 5/min per user).
See the P136 Addendum for the curl journeys). Prior — the P135
sprint is the warning-envelope
propagation [audit 2's H-03's envelope legs + M-05's UI half + audit
1's I-03; NO schema change — read-time computed surfaces only,
v1.2.30 holds]. The API observables: (a) `POST
/api/v1/{org}/gst/returns/{return_id}/?force=true` — the
recompute envelope's `warnings` list now carries the
legacy-fallback hard warning whenever `legacy_fallback_rows > 0`
(the audit's named "recompute-time hard warning"): `"{N} legacy
fallback row(s) in this period — unstamped document lines read via
the transaction-currency fallback; the SGD statutory boxes may be
misstated. Re-stamp the documents and recompute, or pass the
REVIEWED transition before filing …"` — the SAME entry rides every
return envelope (`GET …/{return_id}/` detail, `POST …/file/`,
`POST …/review/`): a CLI agent reading the count off
the apportionment block now has the actionable instruction inline;
quiet at 0 (the normal stamped case adds nothing); the FILED
fallback-riding return keeps the entry on every later read (the
disclosure persists); (b) `GET/POST
/api/v1/{org}/invoicing/documents/{document_id}/…` — the invoice
detail payload (the detail GET, and the approve POST's
`InvoiceDocumentDetailSerializer` payload on both
`POST …/approve/` and `POST …/status/` with APPROVED) gains the
additive `warnings` array (empty in the normal case): an issued
document whose `approved_at` lags its tax point by MORE than 30 days
carries the IRAS tax-invoice issuance-duty disclosure ("IRAS GST
requires a tax invoice to be issued within 30 days of the time of
supply; the duty is already breached at issuance …") — DISCLOSURE
ONLY, never a block; quiet within 30 days and quiet for unissued
drafts. NO other endpoint, request or response shape changes
anywhere]. Prior — the P134 sprint is the filed-period blocking
semantics + the health audit_emit observability [audit 1's F-01 option
(2) + audit 2's M-02 rider; ONE schema rung v1.2.30 that touches NO
table — role-level guards only]. The API observables: (a) `POST
/api/v1/{org}/banking/payments/{payment_id}/allocate/` — a payment
allocation that would move a supply's tax point into an
already-FILED/AMENDED GST period (the earlier-of rule, a pre-invoice
deposit landing inside a filed return) now REFUSES with the TYPED
**409** `tax_point_filed_period_ack_required` whose `error.details`
carry the full disclosure (document_id, document_number,
tax_point_moved_to, filed_period {period_start, period_end, status,
return_type}) — the refusal IS the disclosure; the allocation and its
recompute roll back whole (nothing lands). Retry with the explicit
acknowledgement `{"acknowledge_filed_period": true, "allocations":
[...]}` in the SAME request body: the move then lands, the response
carries the P130 `warnings` array, and the audit row carries
`acknowledged: true` (the operator's F7-amendment duty made explicit —
a CLI agent surfaces the filed period from the 409 details and lets
the human decide). The flag is optional on every other request (the
no-crossing world never requires it — byte-identical responses);
(b) `POST /api/v1/{org}/banking/payments/receive/` + `make/` accept
the same optional `acknowledge_filed_period` in their payloads —
NOTING the create-with-allocations crossing is ALREADY refused one
gate earlier by the statutory period lock (a payment dated inside a
FILED period answers the typed 400 `validation_error` "GST-locked"
BEFORE any allocation leg — the create rolls back whole, no orphaned
payment; the crossing-specific 409 from the create path is
defense-in-depth plumbing, unreachable at today's tree); (c) `GET
/api/v1/health/` — both the 200 and the 503 bodies now carry the
additive `audit_emit` block `{"emit_total": N, "emit_failed": M,
"emit_failed_critical": K}` (process-local counters; the counts are
meaningful exactly when the DB is down — poll `emit_failed` growth >
0 as the emit-failure alarm). NO other endpoint, request or response
shape changes anywhere]. Prior — the P133 sprint is the audit-coverage close +
the CI + demo-image hardening + the override surface rider [audit 2's
M-01's third ladder rung — THE CLOSE — + audit 1's F-08 + F-09 +
audit 2's M-03's UI half; NO endpoint, request or response shape
change anywhere; the only API observable: the audit-log's
`entity_table` values gain the six newly-triggered transient
security-artifact tables — `email_invitation`,
`password_reset_token`, `email_verification_token`, `consent_record`,
`pdpa_breach_log`, `peppol_transmission_log` — whose direct writes
now land CREATE/UPDATE/DELETE rows through the same
`audit.log_change()` trigger (the `?entity_table=` filter accepts
the new values; the org-less token rows anchor `org_id: null` —
the name-guarded fallback — and their payloads carry NO `token_hash`
key: the artifact FACTS ride `changed_fields`, the sha256 hex is
redacted); the web settings surface gains the PeriodLockOverrideCard
+ the audit-log action dropdown's PERIOD_LOCK_OVERRIDE option —
frontend only, the `?action=PERIOD_LOCK_OVERRIDE` filter itself
already shipped in P131]. Prior — the P132 sprint is the AP-secret rotation runbook +
the CSV companion disclosure + the emit classification table + the
audit-coverage core/gst rung [audit 2's M-06 + M-07 + M-02 + M-01's
second ladder rung, riding the ONE schema rung v1.2.28 — NO endpoint,
request or response shape change anywhere; the only observables:
(a) `GET /api/v1/{org}/audit-log/export/` — the CSV export — now
carries the companion RESPONSE HEADER `X-LedgerSG-Changed-Fields-From`
(the host's `AUDIT_CHANGED_FIELDS_FROM` ISO-8601 instant; absent =
full coverage, no NULL-delta window): a strict CSV consumer reads it
with `curl -D` and knows rows dated before the cutoff may carry EMPTY
`changed_fields` — the P127 envelope disclosure, now with its
machine-readable CSV companion; the CSV BODY stays byte-identical by
design [the digest gate pins it]; (b) the audit-log's `entity_table`
values gain the six newly-triggered tables — `app_user`,
`exchange_rate`, `document_sequence`, `organisation_setting`,
`threshold_snapshot`, `organisation_peppol_settings` — whose direct
writes now land CREATE/UPDATE/DELETE rows through the same
`audit.log_change()` trigger (the `?entity_table=` filter accepts
the new values; the app_user rows anchor `org_id: null` — the
org-less auth shape — and their payloads carry NO password key: the
change FACT rides `changed_fields`, the hash is redacted); (c) the
security-adjacent app emissions (PDPA consent/erasure, the breach
log, the email invitations + their claim memberships) are now
CRITICAL — a mutation whose audit row cannot land rolls back
[fail-closed — the P126 membership doctrine extended]; the
observability emissions stay fail-open (documented in DEPLOYMENT
§12.7, the emit classification table); (d) the deployment surface:
the `AP_ENCRYPTION_KEY_PREVIOUS` dual-read rotation knob + the
`ledgersg.E097` boot gate (DEPLOYMENT §12.6 — boot-time only, no API
change)]. Prior — the P131 sprint is the historical rate bands +
the period-lock override audit seam + the audit-coverage
banking/invoicing rung [the P130 forward register's first legs, all
riding the ONE schema rung v1.2.27 — NO endpoint, request or response
shape change anywhere; the only observables: (a) the audit-trail
vocabulary gains the `PERIOD_LOCK_OVERRIDE` action word —
`GET /api/v1/{org}/audit-log/` can now carry rows for it (every
journal write made under the DB-override GUC pair lands its
dedicated, ticket-attributed evidence row, org-scoped like every
other row; `?action=PERIOD_LOCK_OVERRIDE` filters them); (b) the
audit-log's `entity_table` values gain the four newly-triggered
tables — `bank_account`, `bank_transaction`, `payment_allocation`,
`document_attachment` — whose direct writes now land CREATE/UPDATE/DELETE
rows through the same `audit.log_change()` trigger (the `?entity_table=`
filter accepts the new values); (c) the tax-code catalogue's historical
band rows (the six missing codes' 8%/7% eras) are visible through the
existing tax-code reads' effective-window semantics — a back-dated
document on ANY positive-rate code now resolves its historical rate].
Prior — the P130 sprint is the PDPA hard-erase payments (a) audit 1's F-04 — `POST
/api/v1/{org_id}/invoicing/contacts/{contact_id}/erase/` with
`{"mode": "delete"}` on a contact a PAYMENT still references (an
unallocated deposit, or a payment on a contact with no documents) now
returns the TYPED **409** with `blocked_reason: "payments"` +
`payment_count` + `payment_dates` + the payment-derived
`retention_until` — the same "5 years after the year of transaction"
derivation, from the earliest payment. Pre-P130 the payment FK
(`banking.payment.contact_id`, NO ACTION at the DDL) made
`contact.delete()` raise Django's `RestrictedError` — an opaque 500.
The docs-side stale "journal entries SET_NULL" comment is corrected:
the entries survive with a plain `source_id` UUID (no FK, the
immutability doctrine). (b) audit 1's F-01 — `POST
/api/v1/{org_id}/banking/payments/{payment_id}/allocate/` now carries a
typed `warnings` array in its response when the earlier-of rule moved
a document's tax point into an already-FILED/AMENDED return's period:
`[{code: "tax_point_crosses_filed_return", message, document_id,
document_number, tax_point_moved_to, filed_period: {period_start,
period_end, status, return_type}}]` — the supply now feeds NO filable
return; the IRAS remedy is the F7 amendment flow. The ADDITIVE key:
a no-warning envelope is byte-identical (old consumers ignore it).
An `audit.event_log` row lands on the payment entity (operation
`TAX_POINT_MOVE_INTO_FILED_PERIOD`); the move itself is NEVER blocked
(the P108 doctrine). (c) audit 2's M-04 — the new `TRUSTED_PROXIES`
env knob: the rightmost-XFF rate-limit resolver honours
`X-Forwarded-For` ONLY when the request's `REMOTE_ADDR` is in the
list; anything else keys on its own REMOTE_ADDR; production refuses to
boot with `RATELIMIT_IP_META_KEY` set and the list empty. NO endpoint,
envelope or status-code change anywhere else — the only new
observables are the erase 409's payments reason and the allocate
response's additive warnings key. Prior — the P129 sprint is the Peppol identity single-sourcing + the full tax-invoice completeness gate [the two strongest remaining single-sprint legs of the 2026-12-08 audit register]: (a) audit 2's H-01 code half — `apps/peppol/peppol_profiles.py` is the ONE shared constant module both the XML generator and the mapper import [ProfileID `urn:peppol:bis:billing` + CustomizationID `urn:peppol:pint:billing-1@sg-1`, the values IRAS e-Tax guide + API spec + IMDA TX2 annex pin; the two-file duplication is structurally gone, gated by PARSED-XML element assertions on both the Invoice and CreditNote legs; no envelope change — the Peppol surfaces are byte-identical]; (b) audit 1's F-03 — the approval gate: `POST /api/v1/{org_id}/invoicing/documents/{id}/approve/` on a GST-registered org SALES_INVOICE whose total incl. GST exceeds **S$1,000** now REFUSES with the typed 400 `validation_error` when the customer contact lacks a name or an address line — IRAS “Invoicing Customers”: a FULL tax invoice must carry the customer name AND address; the simplified invoice (no customer details) is allowed only ≤ S$1,000, so at-or-below the boundary the approval is unchanged. The refusal lands INSIDE the atomic block and BEFORE the legal-number allocation — a refused document never consumes a serial. NO endpoint, envelope or status-code change anywhere else — the only new observable is the 400 class on the over-threshold address-less approval. Prior — the P128 sprint is the HALF_UP line-rounding alignment [audit 1's F-02/F-07 of the 2026-12-08 independent audits]: `POST /api/v1/{org_id}/invoicing/documents/{id}/lines/` (add_line) and the create-with-lines path now quantize EVERY monetary site explicitly ROUND_HALF_UP — the discount at 4dp, the `line_amount` (the statutory base, hence GST and F5 Box 1/6) at 2dp, the total at 2dp. Pre-P128 the bare `.quantize()` rode the ambient decimal context's default (HALF_EVEN — banker's rounding), so an exact-half amount with an even kept digit (3 × 33.335 = 100.005) persisted `line_amount` **100.00** while `money()`, `calculate_line_gst` and the client preview all said **100.01** — a statutory base that depended on a rounding mode the rest of the system does not use. The shared boundary table (backend `tests/invariants/test_half_up_line_rounding_p128.py` + the web engine's vitest block) pins the aligned contract row-for-row; the web gst-engine now mirrors the server's 2-dp arithmetic so the preview the user approves IS the persisted tax invoice. NO endpoint, envelope or status-code change anywhere — the only observable delta is the VALUE at the exact-half/even-kept boundary class (e.g. 100.005 → 100.01, was 100.00; non-boundary inputs are byte-identical). Prior — the P127 sprint is the changed_fields window disclosure [audit 2's H-05]: `GET /api/v1/{org}/audit-log/` — the governance read surface — now carries `field_level_deltas_from` in BOTH envelope shapes: the no-limit `{results, count, field_level_deltas_from}` AND the paginated `{results, count, next, previous, field_level_deltas_from}`. The value is the host's `AUDIT_CHANGED_FIELDS_FROM` setting (an ISO-8601 instant — the deployment's P105/P106 boundary) or `null` (full coverage, no disclosure). Semantics: events with `created_at` before the cutoff may carry an EMPTY `changed_fields` — the change-tracking column shipped at P105 and the earlier rows were backfilled as empty at P106 — so an auditor reading that window cannot distinguish "no fields changed" from "not tracked then" (PDPA access/correction, IRAS 5-year records). The CSV export (`audit-log/export/`) is byte-identical — the disclosure lives in the list envelope, the UI banner, and the docs. No request changes. Prior — the P126 sprint — the audit-coverage extension [audit 1's M-03]: the audit trail now covers SIX more tables server-side — `coa.account`, `gst.tax_code`, `core.fiscal_year`, `core.fiscal_period`, `core.user_organisation`, `core.role` — every write lands an `audit.event_log` row through the same `audit.log_change()` trigger, so `GET /api/v1/{org_id}/audit-log/` returns CREATE/UPDATE/DELETE rows for account edits, tax-code edits, period closes, membership grants/changes/removals and role edits [the entity_table filter gains the six values]; PLUS `AuditEventLog.emit`'s `critical=True` — privileged membership mutations whose audit row cannot land now FAIL with a 500 instead of silently proceeding [the mutation and its audit row are atomic]; the API envelope is UNCHANGED — the coverage is what grew). Prior — the P125 sprint — the fallback-filing REVIEWED gate [audit 2's H-02 final legs]: `POST /gst/returns/{id}/file/` now refuses with a 400 when the return's `legacy_fallback_rows > 0` and its status is not REVIEWED — the message names the count, the misstatement consequence and both exits (the review endpoint, or re-stamp + recompute); a REVIEWED return files unchanged; the count-0 normal path is review-free as before; plus the v1.2.25 schema rung that backfills the unstamped SGD lines' base amounts — the API envelope is UNCHANGED). Prior — the P124 sprint — the F5-panel FX-fallback note [audit 2's H-02 "count + surface" — the surface half]: the web F5 panel now surfaces the P120 `legacy_fallback_rows` count — a warning-class note with the row count + the misstatement consequence + the re-stamp/recompute action when the count > 0; the API surface itself is UNCHANGED [the field was already documented: `GET …/gst/returns/{id}/` carries `legacy_fallback_rows`]; no endpoint, envelope or status-code change). Prior — the P123 sprint — the tax-code catalogue [audit 1's M-01, schema v1.2.24]: `GET …/gst/tax-codes/iras-info/` now covers all 18 current system codes through the single source instead of the retired constant's 8 [SR/ZR/ES/OS/TX/IM/BL/NA + ZP/EP/OP/RS/TX-RE/TX-E/NA + the new DS/ES33/ESN33/ME]; the `?is_gst_charged=false` filter now WORKS — pre-P123 every system row carried the blind DEFAULT TRUE, so the filter returned nothing [the exempt / out-of-scope codes ES/OS/EP/OP/NA/ES33/ESN33/ME are now distinguishable]; creating a custom code that shadows ANY system code is refused with the '…is reserved.' validation error — the pre-P123 guard covered only 8 codes, so a custom RS/TX-RE/ZP was possible; no endpoint shape, envelope or status-code change anywhere). Prior — the P122 sprint — the known-role-password hardening [audit 1's M-05, schema v1.2.23]: the §15 roles are created NOLOGIN with the placeholder GONE from the schema file; the passwords arrive from the bootstrap seam [psql --set=app_password=… for a bare-metal host; the required POSTGRES_APP_PASSWORD in the contained stack]; the ledgersg.E096 production boot guard refuses the known placeholder — boot-time only, NO endpoint, envelope or status-code change anywhere; the dev sandbox's parity password is unchanged). Prior — the P121 sprint — the period-lock DB trigger [schema v1.2.22, the new §11f]: the period lock is now enforced at the STORAGE layer as well — a FILED/AMENDED period refuses journal postings at the DB level [a check_violation]; the three guarded service paths are UNCHANGED and still raise their typed 409 BEFORE any write, so NO endpoint, envelope or status-code change anywhere — the DB trigger is the backstop for writers that bypass the service layer). Prior — the P120 sprint — the F5 statutory-correctness completion [schema v1.2.21]: the RS reverse-charge attribution — the RC input tax is never claimable by code; it rides the residual pool and the standard method apportions the claim, so a partially-exempt filer's COMPUTED F5 can show a SMALLER Box 7 than before for periods containing reverse-charge purchases [the correct IRAS treatment]; + the F5 detail response's apportionment block gains legacy_fallback_rows [the count of unstamped rows read via the transaction-currency fallback — disclosure only]; NO endpoint, envelope or status-code change anywhere). Prior — the P119 sprint — the statutory-record DB-immutability layer [schema v1.2.20 — a BACKSTOP layer behind guards the service layer already carried: a FILED gst.return row is DB-immutable except the amendment transition; journal.entry headers refuse direct deletes; posted document lines + the legal number are frozen; ledgersg_app's DELETE on gst.return/journal.entry is REVOKED] + the PINT-SG identity reconciliation [the p34 fixture's ProfileID aligned to the primary-source pair — no endpoint change] + the Singapore date-line fixes [timezone.localdate() at the overdue sweep + the PDPA retention floor — behavior aligned to the Singapore calendar date] + the members-view defensive 403 [a branch unreachable through the API surface — the IsAuthenticated gate upstream] + the lazy WeasyPrint import [no API change] + the Docker cloud-ergonomics batch [the orchestrator's unbound-variable fix, the DB/Redis bind knobs, the health check's --json — deployment-surface only]. ZERO consumer-visible API change: every endpoint, envelope and status code is byte-identical). Prior — the P118 sprint — is the claims-registry drift gate + the CHANGELOG seed [a docs-truth sprint with ZERO consumer-visible API change]. Prior — the P117 sprint — see the P117 note — is the token-theft runbook + the honest blast-radius mandate [a docs-truth sprint with ZERO consumer-visible API change — every endpoint, envelope and status code is byte-identical; the sprint's surface is docs/TOKEN_THEFT_RUNBOOK.md, whose response ladder documents the EXISTING P105 session-revocation endpoints with live-verified paths]). Prior — the P116 sprint — see the P116 note — is the CI test-evidence artifact [M-07's logs-attached leg: a CI-infrastructure sprint with ZERO consumer-visible API change — every endpoint, envelope and status code is byte-identical; the sprint's surface is the release-evidence record: the CI test jobs' junit + console artifacts]. Prior — the P115 sprint — see the P115 note — is the hermetic test posture [L-06: a test-infrastructure sprint with ZERO consumer-visible API change — every endpoint, envelope and status code is byte-identical; the sprint's surface is the suite's own hermeticity: sys.executable spawn sites + TESTING.md prerequisites]. Prior — the P114 sprint — see the P114 Addendum — is the PDPA erasure fail-closed gate [R2-M-04: the erase endpoint gains mode=delete — 409 + retention_until + blocked_by while the IRAS floor applies; the past-floor hard delete; the default anonymise path now also reports retention_until]. Prior — the P113 sprint — see the P113 Addendum — is the repo-wide query budget [R2-L-02: a new top-10 endpoint query-count ratchet guards the list endpoints; the accounts/ has_children N+1 FIXED — 18 SELECTs → 5 fixed, response byte-identical; NO endpoint, envelope or status-code change anywhere]. Prior — the P112 sprint — see the P112 Addendum — is the typed-handler narrowing batch [R2-M-01: the auth error-text leak FIXED — the refresh endpoint's error responses now carry the FIXED messages "Invalid or expired refresh token." (malformed/expired) and "Refresh token has been revoked." (blacklisted); the pre-P112 shape leaked SimpleJWT's own text into the response body; NO endpoint, envelope or status-code change — the only observable delta is the error message text on the refresh path]. Prior — the P111 sprint — see the P111 Addendum — lands the prescribed-periods + F7/F8 + IGDS batch [R1-M-08, schema v1.2.19: core.organisation gains gst_prescribed_offset_months (SMALLINT NULL, CHECK 0-11 — the IRAS-assigned prescribed accounting period anchor; NULL = calendar-aligned, unchanged) + igds_approved (BOOLEAN NOT NULL DEFAULT FALSE, CHECK → gst_registered — the Import GST Deferment Scheme approval); the F5's Boxes 18-21 are the IGDS section (the e-Tax Guide's Appendix D): generate_f5 derives box18/box20 ONLY for IGDS orgs and the detail response's boxes block carries igds_section (applicable/not_applicable); create_return_periods honours the org's offset (QUARTERLY anchors on the IRAS assignment — the Dec–Feb class modelled; MONTHLY stays calendar); NEW ENDPOINTS/PATHS: POST /gst/returns/{id}/request-f7/ (the F7 error-disclosure request: a FILED period gains a DRAFT F7 with the 14-day statutory issue window, the source figures NOT copied — fail-closed; the detail response's error_disclosure block carries the $3,000 net-error + 5%-of-Box-4 concession thresholds + the 5-year correction window, DISCLOSURE ONLY) and GSTReturnService.create_f8_final (the F8 final return: the last-registration segment → gst_dereg_date, due 1 month after the period end, the $10,000 assets-on-hand rule disclosed in final_return_disclosure — never computed); NO new tables or policies [35 objects / 117 policies unchanged]; the R2-M-02 parallel-approval proof joins the suite]. Prior — the P110 sprint — see the P110 Addendum — is DEPLOYMENT-SURFACE only: NO API endpoint, request or response shape changes [the contained-backend-stack reliability batch: schema v1.2.18 — the P107 upgrade block's ALTER pair on core.pdpa_breach_log is to_regclass-GUARDED, closing a FORWARD REFERENCE that ABORTED a fresh Docker volume boot under the official postgres entrypoint's ON_ERROR_STOP contract (reproduced live: exit 3, 30/35 objects, the initdb chain dead); the initdb chain is FAIL-CLOSED (02-test-db.sh verifies the 35-object/117-policy pair on BOTH databases); the compose db healthcheck waits for the init completion marker (the temp-server race); the health check's database pair is env-driven (POSTGRES_TEST_DB — 02-test-db.sh parity); the orchestrator v2.6.0 gains TTY-AGNOSTIC exec (db/manage/shell without a TTY — the AI-agent contract), the query one-shot psql probe, the update entry (ff-only pull + rebuild + the drift report) and the extended version drift probe (the live policy count + the schema-marker column)]. The API contract is UNCHANGED — every endpoint, error shape and pagination envelope behaves identically at v1.2.18. Prior — the P109 sprint — see the P109 Addendum — lands the partial-exemption apportionment batch [schema v1.2.17: gst.tax_code gains is_residual_input_tax + the TX-RE SYSTEM seed row (Box 5 YES — the TX-E contrast; Box 7 never by code, fail-closed — the claim is the standard method's job); gst.return gains the attribution block — residual_input_tax, apportionment_rate (the WHOLE percent per the IRAS e-Tax Guide "GST: Partial Exemption and Input Tax Recovery" para 7.2, bounded 0..100), apportioned_input_tax, de_minimis_satisfied (the reg-28 flag — exempt supplies within an average of $40,000 a month AND 5% of taxable+exempt supplies; disclosure only, never an auto-claim); the F5 compute (generate_f5) applies the standard method — Box 7 GAINS the apportioned residual (taxable supplies / total supplies, the whole percent), Box 8 and the 18/20 pair recompute after the addition; the F5 detail responses gain the apportionment block {residual_input_tax, taxable_supplies, total_supplies, recovery_rate, apportioned_input_tax, de_minimis_satisfied} + the reg-28 De Minimis warning; the apportionment mixing warning is rewritten (the residual leg IS modelled now — the directly-exempt attribution stays the override path)]. NO new tables or policies [35 objects / 117 policies unchanged]. Prior — the P108 sprint — see the P108 Addendum — lands the F5 statutory-truth batch [schema v1.2.16: invoicing.document gains tax_point_date — the IRAS earlier-of time-of-supply rule (invoice issuance or payment receipt; stamped at approval, moved back to a pre-invoice payment's date at allocation); BOTH F5 computations (the Python service + the SQL twin gst.compute_f5_return) aggregate on COALESCE(tax_point_date, document_date); the TX-E seed drops its Box 5 mapping (IRAS: disallowed-expense purchases do not belong in Box 5) with the idempotent UPDATE for existing hosts; the FILING CONTRACT CHANGE — filing with box overrides now requires the REVIEWED status first (POST /gst/returns/{id}/review/), a typed 400 otherwise (audit 2's H-01 seam c: filer-written figures need the human gate; plain filings of computed figures are unchanged); the F5 detail responses gain net_gst_de_minimis (the IRAS under-S$5 rule) + warnings (the apportionment note when exempt supplies mix with reverse charge); the invoice detail response gains tax_point_date (read-only, the issue_date fallback)]. NO new tables or policies [35 objects / 117 policies unchanged]. Prior — the P107 sprint — see the P107 Addendum — lands the s26D breach notification clock [schema v1.2.15: core.pdpa_breach_log gains the assessed_notifiable_at + pdpc_due_at pair — the first notifiable assessment stamps both, first-notifiable-wins, a re-assessment never extends the statutory window; pdpc_due_at is the END of the 3rd calendar day after the assessment day, SGT; every breach-log read surface carries the derived clock_status: NOT_RUNNING / NOTIFIED / OVERDUE / DUE_IN_N_DAYS] + the audit-log CSV export [GET /api/v1/{org_id}/audit-log/export/ — can_manage_org-gated, the same action/entity_table filters, RFC 4180 CSV with the row-count + SHA-256-digest trailer, the typed 400 export_too_large bound at 10,000 rows] + the hygiene cut [zero print() in production code, pinned]. NO new tables or policies [35 objects / 117 policies unchanged]. Prior — the P106 sprint — see the P106 Addendum — is behavioral at the POSTING + identity + audit-truth seams: the GST GL posting contract changes for reverse-charge and non-claimable purchases [an RC purchase now posts BOTH GST sides — Dr GST Input (claimable) / Cr GST Output (the full self-charge) — and AP is credited NET ONLY: the overseas supplier never charged the GST; blocked/denied input GST capitalises into the line's EXPENSE cost, never the GST-Input asset — the GL now reconciles to the F5 by construction, pinned by the standing invariant ∑GL(1600) == Box 7 · ∑GL(2600) == Box 6 · ∑GL(1600)−∑GL(2600) == −Box 8; F5 Box 13 stops including reverse-charged purchases (a purchase is not revenue)]; the Peppol participant ID derives IMDA's 0195:SGUEN<UEN> form with the explicit-ID-wins precedence [an org with an explicit peppol_participant_id and an empty UEN previously derived null — the endpoint silently dropped]; the audit event log's changed_fields is now computed by the append_event writer itself [schema v1.2.14: every emission lands a non-null diff; single-sided payloads land [] — the GET /audit-log/ responses' changed_fields is always an array now]; the org deactivate DELETE returns a BODYLESS 204 [previously a JSON body with 204 — RFC 9110 §9.3.5]; the journal-entry create validation is EXACT-balance [the 0.0001 tolerance is retired — an imbalance the DB would reject now fails validation with the same typed 400]). The Docker orchestrator gains the cloud pair (LEDGERSG_DOCKER_API_BIND + LEDGERSG_API_URL — the orchestrator-level knobs, not Django settings). Prior — the P105 sprint — see the P105 Addendum — is behavioral at the governance-read + session surfaces: THREE new read surfaces land, the first API readers of two existing write-only vaults — GET /api/v1/{org_id}/audit-log/ is the audit-trail read surface (can_manage_org-gated: IsOrgMember + the role flag; the FIRST reader of audit.event_log, the org-scoped newest-first read [-id deterministic order] with the P24 pagination contract [?limit=N&offset=M -> {results, count, next, previous}; limit absent = the unpaginated {results, count} envelope] and the ?action= + ?entity_table= filters; every row carries the action, the entity triple [schema/table/id], the actor's email, changed_fields, ip_address, user_agent, request_path, created_at + old_data/new_data — the trail's substance for the org-governance surface; NULL-org pre-auth rows are excluded by construction [the org filter]); GET /api/v1/auth/sessions/ is the user-session read surface (IsAuthenticated, self-scoped: the caller's OWN outstanding refresh tokens, only the not-yet-blacklisted rows, each {jti, created_at, expires_at, is_current} — the current marker derives from the browser's own HttpOnly refresh cookie the /api/v1/auth/ path already receives; no other user's token ever lists); DELETE /api/v1/auth/sessions/{jti}/ is the single-session revoke (blacklist exactly ONE outstanding token, idempotent-calm; the typed 404 session_not_found when the jti is not the caller's own row [user-scoped by construction — a forged jti can only name one of the caller's own sessions] and the typed 400 current_session_refused when the jti IS the caller's live refresh cookie [the logout endpoint owns that flow — revoking the current session here would leave a dead cookie + a still-valid access token in the caller's browser]). NO schema change (v1.2.13 stays: 35 domain objects / 117 policies — all three surfaces read existing infrastructure [the §17 SELECT policy; the token_blacklist app; the P104 breach-log API]). The P104 breach-log console gains its first WEB consumer (the Settings Data-breach log card: the records list + the log form + the s26B assess dialog — no API change). Prior — The P104 sprint — see the P104 Addendum — is behavioral at the account-security + PDPA-seam + roster surfaces: the P104 sprint — see the P104 Addendum — is behavioral at the account-security + PDPA-seam + roster surfaces: THREE new endpoints land — POST /api/v1/{org_id}/members/{membership_id}/unlock/ is the admin unlock console (can_manage_users-gated; the P101 lockout's operator recourse: clears the target's locked_until + resets failed_login_attempts [a LIVE or EXPIRED lock clears either way — idempotent-calm]; emits the ACCOUNT_UNLOCKED audit row on the core.app_user auth shape; the SELF-unlock is REFUSED with the typed 400 self_unlock_refused — the lockout is the credential-stuffing defense, a self-unlock through an authenticated session is a lower bar than the login gate; the response carries {user_email, was_locked, user_locked, user_locked_until}); the roster's MembershipSerializer GAINS the read-only user_locked / user_locked_until fields (the unlock affordance is state-derived, never decorative). POST /api/v1/{org_id}/pdpa/breach-log/ is the PDPA s26 record surface's log entry point + GET the same path is the org-scoped newest-first list (can_manage_org-gated write, any member reads) {"discovered_at": "iso-timestamp", "breach_class": "UNAUTHORISED_ACCESS|UNAUTHORISED_DISCLOSURE|LOSS|ALTERATION|DESTRUCTION", "affected_count": ">= 0 (the >= 500 significant-scale PDPC test)", "description": "what happened, minimised", "containment_action": "optional"} — the record mints OPEN + the PDPA_BREACH_LOGGED audit row. PATCH /api/v1/{org_id}/pdpa/breach-log/{id}/ is the s26B assessment (can_manage_org-gated) {"assessment_outcome": "NOT_NOTIFIABLE|NOTIFIABLE_PDPC|NOTIFIABLE_PDPC_INDIVIDUALS", "pdpc_notified_at": "optional stamp", "individuals_notified_at": "optional stamp"} — the status moves to ASSESSED, a CHANGED outcome supersedes and re-audits PDPA_BREACH_UPDATED; the record is KEPT either way (the assessment record survives a not-notifiable conclusion). The verify-email RE-SEND surface POST /api/v1/auth/verify-email/ (P101's always-calm contract, now with its first web consumer — the landing page's failed-state inline form, the false "request one from your profile" affordance retired). The audit vocabulary GAINS ACCOUNT_UNLOCKED + PDPA_BREACH_LOGGED + PDPA_BREACH_UPDATED; the entity whitelist GAINS ('core', 'pdpa_breach_log').
> **Last Updated**: 2026-12-27 (P316 — the P315 register's self-audit [see the P315 Addendum's honesty row]: the amend reversal's override pair now DISARMS at the seam's block end — the SET LOCAL scope leak closed; no new endpoints, no envelope changes; schema v1.2.103)
> **Status**: Production Ready ✅ (SEC-001/002/003, E2E Testing Complete, API Contracts Fixed)

---

## P262 Addendum — the per-org isolation made real (2026-12-19, session 530)

**No endpoint contract change.** This wave fixed the filing-reminder sweep's internal resilience (the beat-side task's own behavior — a failing org's send is now counted in the return's `failed` key and the sweep continues; the sweep never raises mid-loop; the next run's lease re-claims the failed org's unstamped rows). The service-level contracts of the **P258-P261 Addenda** stand unchanged.

## P261 Addendum — the class-map closure (2026-12-19, session 528)

**No endpoint contract change.** This wave closed the P260 plan's REGISTERED forward item: the signature-slice and inline apply-script families' "immune by construction" claims are now a machine-checked oracle (3 test rows). The service-level contracts of the **P258/P259/P260 Addenda** stand unchanged.

## P260 Addendum — the family-wide extraction-guard adoption (2026-12-19, session 526)

**No endpoint contract change.** This wave hardens the schema-rung apply tooling family-wide: every
marker-pair extractor script (p240-p251) consults the shared `scripts/_extraction_guard.py` before any
database is touched. The adoption surfaced three real insertion-class contaminations (p242 inside
p241's span; the §P258 composite block inside p245's span; p249's append_event companion carrying
16KB of foreign DDL) — all re-fenced/relocated. The service-level contracts of the **P258/P259
Addenda** stand unchanged.

## P259 Addendum — the p243 insertion fix (2026-12-19, session 524)

**No endpoint contract change.** This wave hardens the schema-rung apply tooling only:
the p243 extraction script's END fence is the block's own trailing separator (four foreign
rungs — P244/P245/the P258 composite-FK block — had drifted inside the old P236-header
span); the shared `scripts/_extraction_guard.py` refuses any extraction span carrying a
foreign rung header before any database is touched; and the era-pinned census assertion
reads the live pair. The service-level contracts of the **P258 Addendum** stand unchanged
(the org-scoped settlement evidence FKs; the migration-runner assurance seams).

## P258 Addendum — the REGISTERED families' wave (2026-12-19, session 522)

**A — the settlement evidence boundary (the `POST /gst/returns/{id}/settlement-allocations/`
family).** The three evidence columns (`linked_payment_id`,
`linked_bank_transaction_id`, `linked_journal_entry_id`) are now **org-scoped composite
FKs** at the database boundary — an allocation can only link cash evidence belonging to
the SAME organisation (the cross-tenant link refuses at the SQL layer with the
composite-FK violation, mirroring the service layer's own org-match refusal). The
service-level error shapes and the response envelope are unchanged.

**B — the migration-runner assurance (no endpoint contract change).** The schema-rung
apply tooling gained three assurance seams (the P249 rung applies the
`audit.append_event` replacement so an upgraded database's function carries the
InvoiceNow coverage whitelist member; the rung-stamp ledger refuses an earlier-version
stamp — the ordered-history gate; the rung script compares the routine's normalized
definition before stamping). No API surface changes; the deployment runbooks carry the
operational shape.

**C — the MFA, coverage, F7 and settlement behavior contracts** stand as the P257
Addendum records them (the one ±1-step TOTP tolerance; the statutory deadline pair; the
calendar-anniversary window shared by amendment and request; the race-fallback
fingerprint).

## P298 Addendum — the quarterly missing-periods disclosure (2026-12-25, session 602)

The seven-report audit corpus (`docs/Independent_Code_Review_Audit_Report_2026-12-23_{1..7}.md`)
converged on ONE consumer-visible product bug (report `_6`'s R3-M01 — the only NEW product-code
finding of the batch, validated at source and reproduced standalone by the report's own
execution): `GET /api/v1/{org_id}/gst/returns/deadlines/`'s additive `missing_periods`
disclosure (the P243 arm) walked the cursor MONTHLY — `period_end` was always the last day of
the cursor's OWN month, so a QUARTERLY filer's rows read one-month spans (`2026-01-01 →
2026-01-31`) labelled `QUARTERLY` while the same org's real return covers `2026-01-01 →
2026-03-31`; the walk also listed the not-yet-ended quarter as "missing", and a non-January
registration's first months were silently dropped (the 1/4/7/10 anchor). The P298 fix:

- **The QUARTERLY rows span real quarters**: `period_start → period_end` covers exactly three
  months (`2026-01-01 → 2026-03-31` for a January registrant; the MONTHLY cadence is
  byte-unchanged — one-month spans).
- **The cycle anchors on the registration month**: a `2026-02-01` QUARTERLY registrant's
  first period is `2026-02-01 → 2026-04-30` (February and March are never silently dropped
  from the disclosure). NOTE: IRAS assigns the staggered quarterly cycle per registration —
  the registration-month anchor is the least-assumption default; the org model carries no
  assigned-cycle field today (the tax-owner ruling family's registered open row).
- **A not-yet-ended period is never "missing"** — honestly applied to BOTH frequencies: only
  periods with `period_end < today` are disclosed (the pre-fix walk listed the in-progress
  quarter/month as a skipped statutory return — the penalty-warning surface's false
  positive).
- **The bulk read**: the existing rows are fetched in one query (the pre-fix per-period
  `.exists()` N+1 dies).

The envelope's shape is otherwise byte-unchanged (`rows`, `upcoming_deadlines`,
`missing_periods[] {period_start, period_end, filing_frequency}`); the standing `overdue`
flag and the P243 semantics hold. The wave's other consumer-visible touchpoints:
`apps/web`'s dependency tree moved `es-toolkit` ≥ 1.53.1 and `parse5` ≥ 8.1.1 (the two
high-severity `npm audit` advisories — GHSA-mc5p-3gj7-h877 / GHSA-wp8c-jm64-5g84 — both
transitive, closed by the lockfile), and the banking dialogs' Radix `Missing Description`
warning class is closed (`aria-describedby={undefined}` — the description-less form
dialogs declare themselves).

## P299 Addendum — the disclosure joins the org's own prescribed grid (2026-12-25, session 604)

The standing self-audit of the P298 changeset found the P298 fix's one wrong claim (the
P299 plan's headline, `docs/REMEDIATION_PLAN_2026-12-25_P299.md`): the P298 Addendum's
NOTE above said "the org model carries no assigned-cycle field today" — **it does**:
`Organisation.gst_prescribed_offset_months` (P111/v1.2.19) is the IRAS-assigned
prescribed accounting period offset (`NULL` = calendar-aligned periods, `0-11` = the
registrant's quarter anchor month − 1), and the product's own period machinery anchors on
it (`create_return_periods`, `current_prescribed_period`,
`last_ended_prescribed_period` — `(m − offset) mod 3 == 0`). The P298 registration-month
anchor walked a grid the create path never generates for any org whose registration month
is not itself an anchor month. The P299 correction, consumer-visible:

- **The QUARTERLY cycle anchors on the org's own prescribed grid** — the
  `gst_prescribed_offset_months` field: a `NULL` offset (the default) walks the CALENDAR
  grid (Jan→Mar, Apr→Jun, Jul→Sep, Oct→Dec), so a `2026-02-01` registrant with no offset
  owes its first period `2026-04-01 → 2026-06-30` (February and March are NOT prescribed
  periods for a calendar-aligned org — the P298 addendum's `2026-02-01 → 2026-04-30`
  first period was the bug shape); an org with `gst_prescribed_offset_months = 1` walks
  the Feb/May/Aug/Nov grid (a `2026-01-15` registrant owes `2026-02-01 → 2026-04-30`
  first — the first offset-grid anchor at-or-after the registration month).
- **The MONTHLY first period joins the create path's forward anchor** — a day-1
  registration owes the registration month; a mid-month registration owes the FOLLOWING
  month (a `2026-01-15` monthly registrant's first period is February — January was
  never a prescribed period for a mid-month registrant).
- **The disclosure's grid equals the create path's grid** — pinned by the create-grid
  parity test (`create_return_periods` from the registration date, then the disclosure
  names nothing missing; deleting one created row discloses exactly that period). A
  return row whose `period_start` is on the org's own grid always credits; the
  in-progress exclusion (`period_end < today`) and the one-bulk-query read are
  unchanged from P298.

The envelope's shape is unchanged (`missing_periods[] {period_start, period_end,
filing_frequency}` — the VALUES now ride the org's own prescribed grid). The standing
tax-owner row that remains: the staggered-cycle ASSIGNMENT for orgs whose offset is
`NULL` but whose real-world cycle is staggered is a data-entry fact (the settings PATCH
surface), not a model gap — the org model now carries exactly the IRAS-assigned offset
field the statutory family always designed.

## P294 Addendum — the mirror's own isolation (2026-12-23, session 594)

The owner's z-mirror feedback (the post-P293 rebuild: census 48/158 +
health green + substrate seeded, the suites red with 3544
organisation_uen_key UniqueViolations on the hardcoded UEN 123456789A
+ 3 CSS-compile failures) drove the wave (the plan:
`docs/REMEDIATION_PLAN_2026-12-23_P294.md`) — the operator-visible
changes:

- **The refresh route refuses a non-canonical user_id claim TYPED**
  (the P293 audit's F-1): a signature-valid refresh token whose
  `user_id` is not a canonical UUID answers the typed refusal at the
  route boundary — BEFORE any DB read (never the ValidationError
  500); the bool-sid fold and the user_key one-shape alignment ride
  the same seam.
- **The v1.2.100 payment-retention rung** (report 5's L-01 open
  half, the v1.2.98 journal.entry precedent): banking.payment's org
  FK goes CASCADE → RESTRICT — a statutory payment record never
  reads as org-delete-cascadable (no code path deletes orgs). Apply
  path: `scripts/apply_p294_rung.py` (both DBs; the rc==3 trio
  alignment p244/p249/p251) or the schema file's inline forms (the
  fresh load). The census HOLDS 48/158.
- **Test isolation closes at the fixture** (Wave A): the shared
  test_organisation fixture mints a run-unique UEN — no test relies
  on a hardcoded UEN again (the 3544 UniqueViolation class); no API
  surface changed.

## P293 Addendum — the seam's own completeness (2026-12-22, session 592)

The P292 self-audit's finds — the operator-visible changes (the
plan: `docs/REMEDIATION_PLAN_2026-12-22_P293.md`):

- **The survivors are named as FULL PATHS** (L-D, the `--verify`
  output): every SURVIVOR line carries the file's full path — the
  same scope the MISMATCHED/MISSING/UNVERIFIABLE arms print; a
  multi-volume archive never forces the operator to guess the
  volume. A digest-good TWIN of a named survivor (a retry's
  byte-identical leftover) rides the survivor verdict too — never a
  DEBRIS invitation in the same report (L-I); a different-digest
  staging file KEEPS its DEBRIS verdict.
- **The replay/logout seam never answers a 500 on unusable claims**
  (L-E): a signature-valid token whose `user_id` claim is not a
  canonical UUID (or whose sid exceeds the fence column's 64
  characters) writes no fence row — the replay is still refused and
  the logout still blacklists (the honest skip, never the
  ValidationError/DataError traceback). The sid is NEVER truncated:
  a lineage key is never mangled. P295 completes the seam's
  identity half: `POST /api/v1/auth/logout/` with ANOTHER user's
  refresh token answers the typed 401 `refresh_not_owned` (the
  standard `{error: {code, message}}` envelope) BEFORE any write —
  no fence row, no blacklist, no audit row (a possessor must not
  DoS the victim's lineage); the caller's OWN token logs out
  unchanged (200).
- **The rung tooling's typed refusals complete** (M-A + L-A): a
  dangling `--rung-version` / `--applied-by` (a flag with no value)
  answers the typed refusal naming the flag — never a raw
  IndexError — and the version must be the CANONICAL N.N.N triplet
  (three plain integers; the 4-part typo, negative, underscore,
  plus-sign, unicode-digit and leading-zero shapes are all refused
  typed).
- **The Docker health probe's failed-probe copy** (L-H): a probe
  that itself fails (a psql/connection error inside the container)
  is reported as the probe's own failure — the volume was never
  classified — never as "a stale volume".

## P292 Addendum — the verdict's own evidence (2026-12-22, session 590)

The P291 self-audit's finds — the operator-visible changes (the
plan: `docs/REMEDIATION_PLAN_2026-12-22_P292.md`):

- **The survivors are named** (M-A + L-C, the `--verify` output):
  the arms whose verdict leaves the row's evidence in the staging
  sibling (the symlinked/unreadable/digest-mismatch final, the
  publish-conflict's squatted final) now answer with a SURVIVOR line
  naming the kept-evidence file — never a DEBRIS "reclaim by hand"
  invitation for the copy the same report's own remedy needs, and
  never an invisible survivor (the abstention shapes' kept files are
  listed, not inferred). The genuinely unattributed aged staging
  file KEEPS its DEBRIS verdict (the control).
- **The lineage fence is readable for every presented sid** (L-B):
  a refresh token carrying a falsy-but-present `sid` (`0`, `""`) is
  refused at rotation when its lineage was revoked (the fence row
  the logout writes is now READ — pre-P292 the check skipped falsy
  sids and the revocation resurrected); a token with NO sid claim
  keeps the stock semantics.
- **The rung tooling's typed refusals widen** (L-A): a malformed
  `--rung-version` (or an unparseable schema banner) answers the
  typed refusal naming the value — never a raw traceback on a
  statutory record.

## P291 Addendum — the report's own coherence (2026-12-22, session 588)

The P290 self-audit's finds — the operator-visible changes (the
plan: `docs/REMEDIATION_PLAN_2026-12-22_P291.md`):

- **One report, one verdict** (F-1/F-1a, the `--verify` output's
  own coherence): a staging sibling the report ALREADY spoke for
  is never re-named "reclaim by hand" in the SAME report. Two
  shapes closed: a sibling whose age sat at the grace boundary
  (young at the manifest arm's stat, aged at the debris walk's
  re-stat — the arms said IN-FLIGHT while the walk said DEBRIS for
  the same file), and the resumable arm's abstention shapes (the
  audit-outage UNVERIFIABLE row, the anchor-less row) whose
  surviving sibling — the row's ONLY evidence with the final
  missing — was invited to hand destruction by the same report
  that promised it survival. The `spoken_for` set makes the
  manifest arms' own words win within one report; the debris list
  carries only what NO arm spoke for.
- **The rung family's typed exits** (G-1, the Medium): a
  malformed ledger row answers the typed refusal in the SHARED
  stamper too (`_stamp_schema_rung.py` — every apply script's
  imported writer + the standalone re-stamp), never a raw
  ValueError traceback; both exits name ONLY the offending rows.
- **The probe-failure's own honesty** (G-2): a FAILED namespace
  probe in either rung gate answers its own refusal copy naming
  the stderr — never the DAMAGED-held-volume diagnosis the probe
  never ran to make (still fail-closed `refused`).
- **The health probe + the copy tails**: the Docker health
  check's banner derivation reads the whole schema file (the
  4096-byte cap could answer 'unknown' — a false-UNHEALTHY on a
  healthy volume); the dry-run NOTICE names the layer the
  operator actually hits first (the command's own --archive-dir
  gate; the service's RETENTION-PURGE-ARCHIVE is the layer
  beneath).
- **No endpoint change** — the auth fence alignment (the int-0
  sid twin writes its logout fence row) and the emit-side
  doctrine guard are internal doctrine; the API surface is
  byte-identical.

## P290 Addendum — the read's own honesty + the arms' liveness doctrine (2026-12-22, session 586)

The P289 self-audit's finds — the operator-visible changes (the
plan: `docs/REMEDIATION_PLAN_2026-12-22_P290.md`):

- **The corrupt-final crash is closed** (F-1, the High): a
  readable-but-CORRUPT final archive (non-JSON garbage, or
  valid-JSON-non-dict) previously crashed the whole `--verify` walk
  mid-report with a raw `JSONDecodeError`/`AttributeError` traceback
  that did not even name the offending file. The strict digest now
  re-raises ONLY the read failure (`OSError` → the UNVERIFIABLE
  errors arm); the parse/shape failures fold to the empty digest →
  the **MISMATCHED** verdict (the read succeeded, the content is
  wrong — the tamper/corruption accusation that arm exists to make).
- **The arms' liveness doctrine** (F-2, the Medium): the
  compensating and resumable arms now consult the staging sibling's
  age (the same 15-minute in-flight grace the debris walk always
  used) before firing. A **young** (or unstat-able) sibling may be a
  LIVE purge's own Phase-3 evidence — the compensating arm answers
  **ok** (the final IS published and digest-ok) and the resumable
  arm publishes nothing; both name the sibling **IN-FLIGHT** with
  the re-run instruction. The interrupted publish's audit completion
  or resume lands on the NEXT `--verify` after the grace window — a
  false "interrupted" `RETENTION_PURGE_RECOVERED` CRITICAL row on
  the append-only audit trail is permanent statutory noise, never
  worth the 15-minute head start.
- **The typed publish conflict answers MISMATCHED** (the a2a drift):
  a squatted final name (a dangling symlink) or an EEXIST with
  different content during the recovery publish now routes to the
  doctrinal **MISMATCHED** arm (the evidence must BE at the final
  name) — the pre-P290 shape answered the UNKNOWN-copy errors arm,
  and the P288 test's own pin matched the "0 mismatched" summary
  label vacuously.
- **The dry run's no-dir disclosure** (F-3): a green dry run without
  `--archive-dir` now prints the explicit line that the commit will
  refuse without the destination (`RETENTION-PURGE-ARCHIVE`) — the
  rehearsal was never faithful for that class.
- **The validator parity is structural** (F-4): the dry run and the
  commit share the ONE `_preflight_paths` helper (the absolute /
  is-dir / occupied-name refusals fire identically in both paths —
  same codes, same order; the id parse and the eligibility floor
  precede the path checks in both).
- **The rung script's gate hardens** (F-5): `apply_p288_rung.py`'s
  pre-flight reads the ledger with `VERBOSITY=verbose` (the live
  SQLSTATE match), REFUSES a damaged held volume (the core schema
  present with the ledger dropped — the P285 f3b exhibit, the
  stamper's own discriminator; never "fresh-boot"), and answers the
  typed exit naming the row on a malformed version row (never a raw
  `ValueError` traceback).
- **The sid falsy alignment** (F-9): an int-`0` sid lineage twin is
  re-checked like any other (one comparison shape, literally
  everywhere).

## P289 Addendum — the reconciliation's own honesty (2026-12-22, session 584)

The P288 self-audit's finds in the recovery machinery's own seams —
the operator-visible changes:

- **The `--verify` walk's symlink doctrine** (M-1): a digest-equal
  **symlink** at the final archive name now answers **MISMATCHED**
  (nonzero), never ok — the walk enforces the same doctrine
  `_publish_archive` declares ("the evidence must BE at the final
  name, never merely reachable through a link someone else owns").
  The MISMATCHED copy names the three shapes: tamper, corruption, or
  a squatted symlink.
- **The unaudited-publish window is closed** (M-2): a crash between
  the recovery's link and its commit (the link landed, the
  `RETENTION_PURGE_RECOVERED` row did not) used to leave a durable
  publish with no audit row — and the docstring claimed otherwise.
  The staging sibling's reclaim is now DEFERRED past the commit, and
  the **NEXT `--verify` completes the audit itself** (the
  compensating arm: the surviving sibling + the missing row → the
  row lands, the sibling reclaims, the report says RECOVERED). Every
  durable publish is eventually audited.
- **The racing-verify guard** (L-1): two concurrent `--verify` runs
  over the same interrupted shape land exactly ONE
  `RETENTION_PURGE_RECOVERED` row (the idempotency guard on
  `new_data->>'completes'`); the filesystem publish stays
  idempotent.
- **The unreadable final** (L-5): a final archive that exists but
  cannot be READ (a permissions wall, a volume failure) answers
  **UNVERIFIABLE** (the filesystem-failure arm) — never a "tamper or
  corruption" accusation without a successful read.
- **The purge's own pre-flight** (L-3): a **dangling symlink** at
  the final name is now refused typed
  (`RETENTION-PURGE-ARCHIVE-EXISTS`) BEFORE the destructive delete —
  the pre-P289 shape committed the purge and only then refused at
  the publish, stranding the evidence on staging.
- **The dry run is a faithful rehearsal** (L-4): `--purge` without
  `--commit` now runs the commit's own cheap pre-flight validators
  (the id parse, the eligibility floor, the absolute/existing dir
  checks, the occupied/dangling final name) and refuses typed where
  the commit would refuse — a green dry run means the commit's
  pre-flight passes too. The happy-path copy (and the no-`--as-user`
  contract) is unchanged.
- **The unknown-age sibling** (L-6): a staging sibling whose mtime
  cannot be read is named **IN-FLIGHT** (the conservative bin — a
  live purge's evidence may be the very file), never DEBRIS ("do
  NOT reclaim" is the honest posture for an UNOBSERVED age).
- **The orphan comparison normalises** (I-2): the same archive
  directory spelled differently (`..` segments, symlinked mounts)
  no longer yields false ORPHAN verdicts — both sides compare
  realpaths.
- **The rung script's pre-flight gate** (L-2):
  `scripts/apply_p288_rung.py` now reads the schema ledger BEFORE
  its DDL — a volume already carrying a NEWER rung is SKIPPED
  (exit 3, the typed already-ahead no-op), never silently
  narrowed to the older action vocabulary.
- **NO endpoint, envelope or status-code change anywhere** — every
  HTTP surface is byte-identical; the changes are the operator
  shell (`retention_purge_admin`), the reconciliation protocol's
  own honesty, and the apply-script machinery.

## P288 Addendum — the recovery's own honesty (2026-12-22, session 582)

The recovery-machinery wave's consumer- and operator-visible changes:

- **The retention recovery is audited and crash-honest** (`manage.py retention_purge_admin --verify`): a completed recovery now lands its own **`RETENTION_PURGE_RECOVERED`** CRITICAL audit row (the v1.2.99 vocabulary rung — `new_data` carries `return_id`, `archive_path`, `archive_sha256`, `recovered_from` = the staging sibling's name, and `completes` = the original purge row's id; the emit and the filesystem publish ride ONE transaction — an audit outage prevents the publish, a publish failure rolls the emit back). A publish failure AFTER the purge's commit (disk-full at the link, a squatted final name) now KEEPS the staging file — it is the only surviving copy of the statutory evidence, and `--verify` completes it (the pre-P288 `finally` destroyed it). The recovery race (a concurrent verify landing the same final name) resolves idempotently through the digest compare; a symlink squatting the final name is the mismatched arm, never a crash.
- **The manifest's path rules**: `--purge --archive-dir` now REQUIRES an absolute path (the typed `retention_purge_archive_relative` refusal — a relative dir baked a CWD-dependent path into the statutory record); `--verify` flags a relative manifest path as malformed (never chased against the working directory) and refuses a nonexistent `--archive-dir` typed (never a false-green "0 orphans"). The nonzero exit message now names the malformed row ids and the unverifiable rows alongside the missing/mismatched paths.
- **The published archive is operator-only** (mode `0600` — the staged file's mode rides the hard link) and a staging sibling younger than the 15-minute in-flight grace is named **IN-FLIGHT** ("a purge may be running — do NOT reclaim"), never debris.
- **`POST /api/v1/auth/set-default-org/`** — a membership revoked while the request was in flight now answers the typed **409** `{"code": "membership_revoked_midrequest", "message": "This organisation membership was revoked while the request was in flight — refresh and retry"}` (previously a phantom 200 "Default organisation updated" that wrote nothing — the demotions roll back with the refusal). The healthy flip and the `default_org_flip_conflict` race shape are unchanged.
- **Refresh-token replay revocation gains the post-sweep re-check** (the registered S-L2 row's near-closure): a rotation committing a successor AFTER the sweep's first read is now blacklisted by a bounded fixed-point re-check inside the same atomic (pass cap 3 — a token flood cannot spin it). The `SessionRevoke` fence and the 15-minute access-token TTL remain the guarantees; a rotation committing after the final re-check pass stays the documented registered residue.

## P287 Addendum — the archive's own durability (2026-12-22, session 580)

The registered archive-purge wave's consumer-visible changes:

- **`GET /api/v1/{orgId}/reports/dashboard/metrics/`** — the `unfiled_gst_liability` members (P286) narrow to their honest basis: the sum of Box 18 over **prior-period F5/F8 returns** in `COMPUTED`/`REVIEWED` only. An unfiled **F7 correction** now contributes **zero** (its full-period Box 18 would overstate beside the FILED base return — the correction's delta accounting belongs to the amendment flow's own disclosures), and a COMPUTED return for the **current prescribed period** is excluded (it is the card's own `gst_payable` Box 8 story, never a second presentation). The web card's copy now reads "Unfiled prior returns owed:" — the basis is honest at the operator's eyes.
- **`POST /api/v1/auth/set-default-org/`** — a concurrent flip that loses the one-default race now returns the typed **409** `{"code": "default_org_flip_conflict", "message": "Another default-organisation change just landed for this account — retry the request"}` (previously an untyped 500); the refusal copy for an inactive/invisible target now covers both truths ("deactivated or not visible to your account"). No DB write path changed — the v1.2.98 partial unique index remains the guard.
- **The retention operator shell (`manage.py retention_purge_admin`) is two-phase** (the REGISTERED R2-DB-03/R6-M06 head row): the purge's archive export is now STAGED durably (fsynced, unique `.staging` sibling) BEFORE the delete transaction, the delete transaction re-checks eligibility and the child snapshot under the return row's `FOR UPDATE` lock (a typed `retention_purge_snapshot_changed` refusal if the evidence moved in the window), and the archive publishes atomically (`os.link`) AFTER the commit — a rolled-back purge never leaves the final file, so **a retry is never blocked**. The new **`--verify [--archive-dir <dir>]`** subcommand reconciles the `RETENTION_PURGE_APPLIED` audit rows (the manifest) against the filesystem: an interrupted publish is auto-completed from the staging file, a missing/tampered archive is a nonzero CRITICAL naming every affected path, orphan files and staging debris are named (never deleted).
- The v1.2.98 rung machinery now prints its own NOTICE lines (the orphan count behind a `NOT VALID` FK landing) and reports the FK's validated state in its summary — a dirty volume is never indistinguishable from a clean one.

## P286 Addendum — the ratchet's own teeth (2026-12-22, session 577)

The registered-rung wave's API-consumer-visible changes:

- **The coverage POST boundaries are strict** (the declare / manual-evidence / supersede family): an UNKNOWN KEY in the JSON body now refuses with the typed 400 `{"code": "coverage_unknown_field", ...}` (previously a typo — `documentdate` for `document_date` — was silently dropped and the DEFAULT applied, creating wrong evidence with a 201); a non-scalar value in any field refuses with `{"code": "coverage_invalid_field_type", ...}` (previously a dict reached the service's `str()` coercion and was STORED as its literal repr). The declared vocabulary: `direction`, `channel`, `document_type`, `document_ref`, `document_date`, `counterparty_name`, `counterparty_uen`, `supply_type`, `net_amount`, `gst_amount`, `evidence_ref`, `submitted_at`, `exclusion_reason` (+ `supersession_reason` on the supersede route; the evidence route takes the five-key subset). Every existing valid payload is unaffected.
- **`GET /api/v1/{orgId}/reports/dashboard/metrics/`** gains two additive members: `unfiled_gst_liability` (4dp) + `unfiled_gst_liability_display` (2dp) — the sum of Box 18 over the org's unfiled-computed returns (status `COMPUTED`/`REVIEWED`); the filed family, drafts and F7 tombstones contribute nothing. The card's own `gst_payable` semantics (the CURRENT period's Box 8) are unchanged — the sibling line answers "what is owed on returns not yet filed".
- **`POST /api/v1/auth/set-default-org/`** refuses an inactive target organisation with the typed 403 `{"code": "organisation_inactive", ...}` (the C2 chokepoint's last bypass — the default is the audit-attribution org), and the flip now actually LANDS under the serving role (the pre-P286 org-scoped RLS policies silently no-op'd both the demotion and the promotion on this non-org-scoped route).
- **Refresh-token replay revocation survives an audit-writer outage** — the replayed lineage dies (the typed 401 + the fence row + the sweep) even when the audit row cannot be written; the outage is CRITICAL-logged, never a 500.

## P285 Addendum — the evidence's own honesty (2026-12-22, session 576)

The six-report convergence wave's API-consumer-visible changes:

- **`GET /api/v1/{org_id}/peppol/settings/`** now returns the non-secret access-point pair `access_point_url` + `access_point_legal_entity_id` (`null` when unset) alongside the existing members — a client that GETs the settings, edits an unrelated field, and PATCHes back NO LONGER wipes the stored AP credentials (previously the read omitted them and the write's absent keys cleared them). The secret fields stay write-only as before.
- **`GET /api/v1/{org_id}/peppol/invoice-now-coverage/`** — the totals' `submitted` bucket now counts every evidenced submission: `LATE_SUBMITTED` and `TIMING_UNKNOWN` rows are inside `submitted` (an evidenced submission is a submission), and two additive disclosure counters `late_submitted` + `timing_unknown` carry the distinction (the banner never reads "on time" over a late row; the row badges already carry the status). The primary buckets remain exhaustive: `sum(submitted + declared + pending + overdue + excluded) == len(rows)` over any collection.
- **Build-side classification:** a document whose only non-SR lines are BCRS deposit lines (`is_bcrs_deposit`) classifies `STANDARD_RATED` (the F5 engine's own GST-exempt pass-through exclusion, now mirrored at the coverage seam) — never `MIXED_REVIEW_REQUIRED`.
- **`POST /api/v1/{org_id}/peppol/invoice-now-coverage/{declaration_id}/supersede/`** — a concurrent double-POST now returns the typed `coverage_already_superseded` 400 (previously the second request could surface a 500 from the DB trigger); the correction's audit row is written at `critical=True`.
- **Manual-evidence + source-document accounting** reads only `declaration_status='ACTIVE'` declarations (the chain's live head): a SUPERSEDED declaration no longer satisfies a source document's coverage requirement nor shadows it in the unmaterialised count.
- **Session integrity:** presenting a rotated-away (blacklisted) refresh token at `/api/v1/auth/refresh/` is now treated as REPLAY — the entire session family is revoked (every outstanding token of the `sid` lineage, a CRITICAL audit row) before the 401. Consumer contract: after any refresh-token replay, the newest refresh token is ALSO refused; the client must re-authenticate.
- **Org-scoped mutations** (`POST/PATCH/PUT/DELETE` under `/api/v1/{org_id}/...`) on a deactivated organisation (`is_active=false`) now refuse with the typed 403 `{"code": "organisation_inactive", ...}` at the middleware chokepoint (previously only list reads filtered the org out — mutations reached the DB). The default-org claim in `GET /api/v1/auth/me/` never embeds an inactive organisation.
- **The retention archive envelope** (`retention_purge_admin --archive-dir`) bumps to `archive_version: 2` — the serialized return now carries every statutory field (Boxes 9–17, 19, 21, the filing declaration with its 21-box snapshot + digest, the retained-asset declaration, the amendment lineage, the review/file/pay stamps, the IRAS confirmation fields) and the coverage/allocation children carry their evidence (submission stamps, the supersession chain, the reversal state). Existing v1 archives remain readable (completeness-unknown, never silently relabelled).

## P284 Addendum — the archive's completeness (2026-12-21, session 574)

The archive now serializes EVERY FK child of the purged return — the coverage documents, the settlement allocations, the retained assets, AND the filing-reminder delivery rows (`reminder_deliveries`: the milestone day, the recipient, the claim-lease pair, the sent-at evidence stamp). The purge's children-first delete is exhaustive by construction; the FK census drift-gate holds the doctrine (every FK into `gst."return"` is archived, RESTRICT, or the amendment lineage). The `--archive-dir` help documents the stale-archive recovery: if the purge's transaction rolls back after the file write, the retry's never-overwritten refusal names the recovery (remove the stale file, re-run).

## P283 Addendum — the export-before-purge guarantee (2026-12-21, session 572)

The purge now requires `--archive-dir <dir>` (STRUCTURAL — no archive, no purge): the evidence is serialized to `return_<id>.json` in the named directory BEFORE the deletes — the canonical JSON (the PDPA export convention) + the SHA-256 digest recorded in the CRITICAL audit row (the receiver re-derives the digest by stripping the `archived_at`/`archived_by` envelope keys from the file's JSON and hashing the canonical remainder). The dir must exist (the purge never creates trees); a prior file at the target path is never overwritten. The full form: `python manage.py retention_purge_admin --purge --return <uuid> --archive-dir <dir> --as-user <op> --commit`.

## P282 Addendum — the retention policy's completion (2026-12-21, session 570)

The retention surfaces are operator-shell only (NO HTTP surface — the break-glass family's doctrine): `python manage.py retention_purge_admin --list` inventories the purge-eligible returns (FILED/AMENDED, past the five-year floor, not on legal hold); `--purge --return <uuid> --as-user <op> --commit` performs the single-return authorised purge (children-first, the CRITICAL audit row); `--hold [--release] --return <uuid> --as-user <op> --commit` toggles the legal hold. Every return row now carries the derived `retention_until` (period_end + 5 years — the IRAS record-keeping doctrine; the GET surfaces expose it read-only) and the `legal_hold` flag; a FILED/AMENDED return's hard deletion is refused at the engine level outside the authorised path — the ORM's `PROTECT` mirror (Wave A) makes `org.delete()`/`ret.delete()` raise `ProtectedError` while statutory children live.

## P281 Addendum — the component composition (2026-12-21, session 568)

The P280 review markers now carry their evidence: `GET invoice-now-coverage/`'s rows gain the **`components`** member — the per-family composition list (`[{"family": "SR", "net": "100.0000", "gst": "9.0000"}, {"family": "ZR", ...}]`), derived from the document's own line evidence (the same identity-driven scan that classifies the document; the aggregate GST is the SR component's own evidence when no line carries it). A `MIXED_REVIEW_REQUIRED` row carries two or more components; an `UNKNOWN_REVIEW_REQUIRED` row carries an empty list (no evidence — that IS the verdict); a manual declaration row carries an empty list too (the composition is a build artifact, never declared). The member is additive — older clients that ignore it are unaffected, and the web's coverage dialog renders it on review rows (the operator's own resolution evidence).

## P280 Addendum — the classification honesty + the correction's step-up (2026-12-21, session 566)

Two consumer-visible changes this wave (the plan: `docs/REMEDIATION_PLAN_2026-12-20_P280.md`; report 2's LSG26-M03 + the P279 register's rider):

**1. The coverage position's review markers.** The document-level supply classification no longer invents certainty. A document whose lines carry **two or more component families** (e.g. a standard-rated line beside a zero-rated export line — even when the aggregate GST is positive) reads `MIXED_REVIEW_REQUIRED`; a document with **no usable line evidence** (and no identity class) reads `UNKNOWN_REVIEW_REQUIRED` — never a confident `ZERO_RATED` assertion. In `GET invoice-now-coverage/`:

- the rows' `submission_status` reads `REVIEW_REQUIRED` for both markers;
- the totals carry the dedicated `review_required` counter — the review rows are **excluded from the compliant/overdue denominators** (`submitted`/`pending`/`overdue`/`never_submitted`) until the source document's line evidence is corrected (the rebuild re-classifies on the next build; the manual-declaration vocabulary keeps its four real classes — the markers are the build's verdict, never declared).

**2. The supersede route's step-up.** `POST invoice-now-coverage/{id}/supersede/` now demands a fresh, sid-bound step-up window stamped for its own **`coverage_correction`** scope (the deliberate statutory acts' family — the same class as filing/amendment). A stale, absent or foreign-scope window answers the typed `MfaStepUpRequired` 403 (the details carry the TTL + the scope + the factor — the client renders the TOTP prompt or the passkey ceremony on it); a fresh window lets the correction transaction land (the successor + the audited terminal flip + the VOID audit row, all-or-nothing). The scope joined BOTH registry frozensets — the P218 equality gate holds.

## P279 Addendum — the manual declaration's controlled supersession (2026-12-21, session 564)

**The consumer-visible change this wave** (the plan:
`docs/REMEDIATION_PLAN_2026-12-20_P279.md`; report 2's LSG26-H06):
the manual coverage declaration finally has a **controlled correction
route** — the wrong date/counterparty/amount/evidence no longer sits
permanently operative.

**The new route:**

```http
POST /api/v1/{org_id}/peppol/invoice-now-coverage/{declaration_id}/supersede/
Content-Type: application/json

{
  "direction": "OUTWARD", "channel": "NON_PEPPOL",
  "document_type": "INVOICE", "document_ref": "INV-2026-0115",
  "document_date": "2026-01-15",
  "counterparty_name": "Corrected Trading Co",
  "supply_type": "STANDARD_RATED",
  "net_amount": "100.0000", "gst_amount": "9.0000",
  "supersession_reason": "wrong counterparty — the IRAS filing was prepared against the corrected name"
}
```

The body is the **successor's full corrected content** (the same
validation as the declare route — the same bounded fields, the same
typed refusals) plus the mandatory `supersession_reason`. The
response carries the successor's id, the chain link, and the
terminal status of the original. The `CanFileGST` permission applies
(the declare family's own posture).

**The semantics:** the immutable original keeps its evidence (the
chain survives the five-year retention — the P278 rung's doctrine);
the successor row carries the correction and owns the identity; the
original's terminal state moves ACTIVE → SUPERSEDED (once); the
**VOID audit row** (the original's identity + the reason + the
successor) lands in the same transaction — a correction that cannot
be audited does not happen. The coverage position reads use only the
effective successor; the superseded chain never counts.

**The typed refusals** (`{error:{code,message}}`, the house
envelope): `coverage_already_superseded` (400 — the chain is
terminal; supersede the SUCCESSOR instead), `coverage_not_a_manual_declaration`
(400 — the source-linked rows are the build's own; correct the
source document, then rebuild), `coverage_supersession_reason_required`
(400), and a cross-org declaration id answers **404** exactly like a
miss (the tenant isolation). A successor that fails validation rolls
the whole correction back — the original stays ACTIVE (no
half-flip).

**The read side:** `GET invoice-now-coverage/` filters to the
effective rows (`declaration_status='ACTIVE'`); the superseded chain
stays queryable for the evidence retention, never counts toward the
position, and never blocks the successor's key.

## P278 Addendum — the retention hardening + the rebuild measurement (2026-12-21, session 562)

**The consumer-visible changes this wave** (the plan:
`docs/REMEDIATION_PLAN_2026-12-20_P278.md`):

1. **The statutory evidence chain refuses cascade deletion (report 2's
   LSG26-M05, schema rung v1.2.92).** Ten FKs flip `ON DELETE CASCADE` →
   `ON DELETE RESTRICT` on the statutory families (the return, the
   document, the transmission log, the retained assets, the settlement
   allocations, the coverage documents). An organisation with live
   statutory records now REFUSES deletion at the engine level — the
   IRAS five-year retention doctrine. **The API surface is unchanged**
   (no endpoint offered org deletion with statutory records anyway);
   the hardening closes the owner-level cascade risk the report
   named. Cessation keeps its honest path: the archived organisation
   (`is_active=False`), whose records stay readable.

2. **The coverage rebuild's scale is now measured, not reasoned
   (report 1's OPS-01).** The 1,000-document period's full
   `build_coverage_ledger` walk lands at **0.31s (3,232 docs/s)** in
   the benchmark suite (`tests/perf/test_coverage_rebuild_scale_p278.py`).
   No API change; the assurance floor is the measurement itself.

## P277 Addendum — the full-family lane + the rolling-sales display (2026-12-21, session 560)

**The consumer-visible changes this wave** (the plan:
`docs/REMEDIATION_PLAN_2026-12-20_P277.md`):

1. **The dashboard's threshold card is renamed and disclosed** (report
   7's LSG27-M09 display arm). The card formerly labelled "GST
   Threshold" now names itself **"Rolling 12-month sales"** and carries
   the basis callout: a non-statutory rolling-sales view — IRAS uses
   the calendar-year taxable-turnover test for the registration
   decision. The `SAFE` member renders the information tone. **The
   API surface is unchanged** (the P209 `gst_threshold_basis` key
   already discloses the basis; this wave is the display's own
   honesty).

2. **The app-role pytest lane's full-family sweep (test infrastructure,
   no API change).** The suite now pins the 41-table FORCE RLS census
   (a new tenant table without its policy refuses the gate), the
   SELECT-scope policy + grant + GUC-keyed shape matrix, and the
   seeded four more audit-critical families probed as `ledgersg_app`.
   The consumer contract is unchanged; the assurance floor is higher.

## P276 Addendum — the evidence lifecycle's completion (2026-12-21, session 558)

**The consumer-visible changes this wave** (the plan:
`docs/REMEDIATION_PLAN_2026-12-20_P276.md`):

1. **The evidence upgrade endpoint now has a UI twin.** The coverage
   dialog's DECLARED rows carry the inline **Add evidence**
   disclosure (the same payload contract the P275 Addendum's `POST
   /api/v1/{org_id}/peppol/invoice-now-coverage/evidence/` defines —
   the `submitted_at` is OPTIONAL in the UI: an omitted timestamp
   honestly reads `TIMING_UNKNOWN`, never a fabricated "now").

2. **The coverage position's computed status gains two members (the
   timeliness dimensions, report 7's LSG27-M04).** The `rows[].submission_status`
   member can now read:
   - **`LATE_SUBMITTED`** — the evidence reference exists AND the
     submitted-at timestamp falls on a civil date AFTER the row's
     projected effective deadline (the Singapore civil-date basis);
   - **`TIMING_UNKNOWN`** — the evidence reference exists but no
     submitted-at timestamp was recorded (the honest unknown).
   A disclosure vocabulary, never a gate: the F5 filing gate reads
   the evidence's PRESENCE, never its timeliness. The prior states
   (`SUBMITTED`, `DECLARED`, `PENDING`, `OVERDUE_NEVER_SUBMITTED`,
   `EXCLUDED`) are unchanged.

3. **The app-role pytest lane (test-infrastructure, no API change).**
   The suite now sweeps the pre-auth RLS fence matrix as
   `ledgersg_app` (the RLS-subject role the deployment actually
   serves under) — the cross-tenant invisibility of the RLS-critical
   families, the tenant window, and the §15 grant boundaries. The
   consumer contract is unchanged; the assurance floor is higher.

## P275 Addendum — the two-way reconciliation model's BUILD side (2026-12-20, session 556)

**The consumer-visible changes this wave** (the plan:
`docs/REMEDIATION_PLAN_2026-12-20_P275.md` — the registered model's
landing wave):

1. **The manual-evidence UPGRADE endpoint (NEW).**
   `POST /api/v1/{org_id}/peppol/invoice-now-coverage/evidence/` —
   a DECLARED manual row (declared without its evidence reference)
   gains its IRAS submission evidence exactly ONCE. The payload:
   `direction` (INWARD/OUTWARD), `document_type`
   (INVOICE/CREDIT_NOTE/DEBIT_NOTE), `document_ref`,
   `evidence_ref` (required, ≤ 100 chars) and the optional
   `submitted_at` (ISO datetime). The typed refusals mirror the
   declaration endpoint's own family:
   **`coverage_evidence_already_submitted`** (the one-shot
   doctrine — an evidenced row never re-points), **`coverage_period_filed`**
   (the immutable family), **`coverage_not_a_manual_declaration`**
   (a source-linked row's evidence is the transmission's, never an
   upgrade), **`coverage_document_not_found`**, and the bounded-field
   family. POST-only by design (never PATCH): the append-only
   doctrine's own shape — a new submission event, never an edit.
   The response carries the upgraded row's `evidence_ref` +
   `submitted_at` + `status: "SUBMITTED"` (the position read
   derives SUBMITTED for the upgraded row).

2. **The F7 window disclosure (ADDITIVE read key).**
   `GET /api/v1/{org_id}/gst/returns/deadlines/`: every serialized
   return row now carries **`f7_window_closed`** — `true` only for
   a REQUESTED F7 whose five-year correction window closed during
   the 14-day request lifetime (the `filing_due_date` still
   displays, but the file seam refuses it; the disclosure is
   computed from the same `_f7_correction_window_close` helper the
   file/amend/request seams enforce). The member is `false` for
   every F5 and every open-window row.

3. **The coverage ledger's build behaviour (contract notes, no
   API change).** The GET payload is UNCHANGED. Internally the
   materialisation now persists a `content_checksum` +
   `build_version` on every row (the staleness read's cached fast
   path — the field comparison stays the authority), issues a
   CONSTANT number of write statements regardless of the
   document count (a steady-state rebuild writes nothing at all),
   and DELETES a source-linked row whose source left the period
   basis at the next rebuild (the ledger mirrors the return at
   build time; the between-builds drift window keeps its
   `extra_source_rows` disclosure role). MANUAL rows are never
   touched by the build (the append-only doctrine).

## P274 Addendum — the eight independent audits' convergence wave (2026-12-20, session 554)

**The consumer-visible changes this wave** (the plan:
`docs/REMEDIATION_PLAN_2026-12-20_P274.md` — the eight reports
`docs/Independent_Code_Review_Audit_Report_2026-12-20_{1..8}.md`
validated at source, every finding):

1. **An approved OS/OP document no longer HTTP-500s the F5 compute.**
   the F5 compute/filing seams (`POST /api/v1/{org_id}/gst/returns/`
   over the period, and `POST .../gst/returns/{id}/file/`) over a
   period carrying an approved out-of-scope invoice
   previously crashed with `internal_error` (the v1.2.88
   `ck_coverage_exclusion_has_reason` CHECK refused the AUTOMATIC
   build's reason-less OUT_OF_SCOPE row — verified live by four of
   the eight reports). The build now derives the statutory exclusion
   basis from the document's own tax-code identity (e.g. *"Out-of-
   scope supply — source tax code OS (auto-classified; no InvoiceNow
   submission required)"*); the CHECK stands untouched; a MANUAL
   declaration's own reason is never overwritten. The code-family
   dispatch also follows the code's own identity: `NA` classifies
   OUT_OF_SCOPE (previously misread EXEMPT) and `ME` classifies
   ZERO_RATED.

2. **The coverage deadlines derive from the Singapore civil date.**
   A return filed at 2026-12-21 00:04 SGT (2026-12-20 16:04 UTC) now
   collapses the earlier-of deadline to the **21st** — the pre-P274
   UTC `.date()` truncation read the prior day and marked every
   unsubmitted row OVERDUE on the filing day itself. The position
   read's rows also gain the ADDITIVE **`effective_deadline`** member
   (a MANUAL row's stored `deadline` stays its immutable
   declaration-time record; the projection carries the return's own
   earlier-of arm once filed — `min(civil-filed-date,
   filing_due_date)`) and the status comparison rides the projected
   value, so an early filing no longer understates a manual row's
   overdue posture.

3. **The settlement position's cash figures are liability-SIGNED and
   the journal arm is MEASURED.** `GET .../gst/returns/{id}/`
   settlement position: `linked_sum` and `reconciled_cash` now net
   REFUND allocations against PAYMENTs on a positive liability (the
   mirror on a refund position) — the pre-P274 shape summed every
   allocation positively (a 72.00 liability with PAYMENT allocations
   30+20 and a REFUND 20 linked read `reconciled_cash: 70.00`
   instead of 30.00). A linked journal entry contributes its
   MEASURED bank/cash GL leg (posted, unreversed, base-currency,
   direction-matching), capped at `min(allocation, eligible cash)` —
   a non-cash journal is an attestation, never reconciled cash. Two
   new link-time typed refusals join `link_cash_evidence`:
   **`cash_evidence_journal_no_cash_leg`** (a journal with no
   bank/cash GL line) and **`cash_evidence_journal_reversed`** (a
   reversed entry), and the bank-transaction arm now enforces the
   base-currency rule at link time
   (**`cash_evidence_currency_mismatch`** — the payment arm's own).

4. **The MFA login gate fails CLOSED on a mid-flight factor change.**
   A password-verified login whose confirmed device vanishes between
   the gate's read and the verify (a concurrent deactivation racing
   the login) now answers the typed **`mfa_state_changed`** refusal
   ("start the sign-in again") — the pre-P274 shape completed the
   login single-factor.

5. **The dashboard payload's degraded state is parseable.** The web
   schema now carries `UNAVAILABLE` (the threshold status the
   degraded shape emits), `dashboard_state`, `gst_threshold_basis`
   and `degraded_reason`; the client renders its own retry banner —
   a failed computation is never zero-shaped figures. The revenue
   figures aggregate the BASE-currency pair (`base_total_amount −
   base_total_gst`) — a multi-currency period no longer sums mixed
   document currencies. An OVERDUE unfiled return raises a HIGH
   alert (the pre-P274 `days_remaining > 0` bound hid the
   penalty-bearing state entirely).

6. **The coverage position's reconciliation keys reach the web type.**
   `GET .../peppol/invoice-now-coverage/` has returned
   `missing_source_rows`/`extra_source_rows`/`stale_source_rows` and
   `activation.ledger_stale` since P268–P270 — the web dialog now
   consumes them: the green all-clear is gated on the COMPLETE ledger
   and a discrepancy banner renders first (a stale or incomplete
   ledger never reads "every covered document carries its
   evidence").

7. **Schema rung v1.2.90** (the census HOLDS 48 tables / 157
   policies): `gst.enforce_allocation_append_only` freezes the
   attribution tuple — once any `linked_*` FK is attached,
   `linked_at`/`linked_by` are immutable (writable only WITH the
   first attachment); `audit.append_event`'s default-org resolution
   is ordered (`ORDER BY accepted_at DESC, created_at DESC`) beside
   the service-level demotion (a user carries at most one default
   org). The migration tooling's fences are fail-closed: the p243
   extractor actually extracts the DDL (the pre-P274 fence shipped a
   comments-only span), the p244/p251 rungs stamp their OWN versions
   fatally, the history gate refuses on every error but the
   documented fresh-boot shape, and the fresh-boot ledger posture is
   a first-class apply path (the mirror's initdb load is its own
   application — the `fresh-boot` provenance stays truthful).

## P273 Addendum — the coverage declaration's UI-arm vocabulary honesty (2026-12-20, session 552)

**ONE consumer-visible addition this wave** (the plan:
`docs/REMEDIATION_PLAN_2026-12-20_P273.md`):

1. **The position read's `return` block gains the ADDITIVE `status`
   member.**
   `GET /api/v1/{org_id}/peppol/invoice-now-coverage/?return_id={id}`:
   the `return` object now carries **`status`** beside
   `id`/`period_start`/`period_end`/`filing_due_date` — the return's
   own lifecycle status (`DRAFT`/`COMPUTED`/`REVIEWED`/`FILED`/
   `AMENDED`/`EXPIRED`). Pre-P273 the write seam's UI arm could not
   know the period was in the immutable family (FILED/AMENDED/
   EXPIRED — the family the POST refuses with `coverage_period_filed`),
   so an operator filled the whole declaration form and learned the
   refusal only at submit. The web CoverageDialog now gates the
   declaration form on the disclosed status (the honest note carries
   the refusal's own vocabulary) — the typed refusal remains the
   backend's own guard; the disclosure is additive, never a bypass.
   The POST's own contract is UNCHANGED. The web declaration form
   also gains the POST's full vocabulary — the direction
   (INWARD/OUTWARD), document type (INVOICE/CREDIT_NOTE/DEBIT_NOTE),
   and supply type (STANDARD_RATED/ZERO_RATED/EXEMPT/OUT_OF_SCOPE)
   selects, the required exclusion reason (the A06 invariant's
   client-side mirror), the period-bounded date input (`min`/`max`
   from the return block), and the counterparty honest fallback
   (empty sends `null` — the P272 null-honesty arm's "Unknown
   counterparty"). No endpoint, envelope, or status code changed
   beyond the additive read key.

## P272 Addendum — the coverage declaration write seam's evidence honesty (2026-12-20, session 550)

**ONE consumer-visible correction this wave** (the plan:
`docs/REMEDIATION_PLAN_2026-12-20_P272.md`):

1. **A JSON `null` in any of the five optional string fields of
   `POST /api/v1/{org_id}/peppol/invoice-now-coverage/` now takes the
   ABSENT key's semantics.** The five `_bounded` fields
   (`document_ref`, `counterparty_name`, `counterparty_uen`,
   `evidence_ref`, `exclusion_reason`) previously ran
   `str(payload.get(field))` — an explicit JSON `null` VALUE became the
   LITERAL STRING `"None"`, which is truthy: `evidence_ref: null`
   stored `"None"` and the row read **SUBMITTED** (fabricated statutory
   evidence — the P263 doctrine's vocabulary bypassed);
   `exclusion_reason: null` stored `"None"` and a STANDARD_RATED row
   read **EXCLUDED** (a fabricated exclusion), while the P264/A06
   invariant "an OUT_OF_SCOPE exclusion requires a non-empty reason"
   was bypassed by the same truthy string; `document_ref: null` keyed a
   row on the ref `"None"`. Now: `evidence_ref: null` stores NULL and
   the row reads **DECLARED** (the operator-assertion doctrine, the
   P271 totals vocabulary); `exclusion_reason: null` stores NULL and
   the row reads per its own status; `counterparty_name: null` takes
   the honest `"Unknown counterparty"` fallback; `counterparty_uen:
   null` stores NULL; `document_ref: null` answers the typed 400
   `coverage_document_ref_required` (a null ref is an absent ref);
   OUT_OF_SCOPE with a null reason answers the typed 400
   `coverage_exclusion_reason_required` (the invariant restored). The
   absent-key behavior is UNCHANGED — null and absent now take the
   SAME semantics. A real evidence string still reads SUBMITTED (the
   statutory path unchanged). The web CoverageDialog's declaration
   form stops manufacturing the synthetic `DECLARED-{ref}` evidence
   string: it now sends the operator's own document date (a required
   input — the pre-P272 form hardcoded today, which the P256
   period-membership check refused for every past-period return) and
   the IRAS submission reference ONLY when the operator has one (an
   optional input; a declaration without a reference is the honest
   DECLARED status). No endpoint, envelope, or status code changed
   beyond the null-semantics correction and the two typed refusals
   that now fire honestly.

## P271 Addendum — the coverage totals' status-vocabulary honesty (2026-12-20, session 548)

**ONE consumer-visible addition this wave** (the plan:
`docs/REMEDIATION_PLAN_2026-12-20_P271.md`):

1. **The totals gain the `declared` member — the P263 vocabulary's
   fifth status joins the P249-born aggregation.**
   `GET /api/v1/{org_id}/peppol/invoice-now-coverage/?return_id={id}`: the
   `totals` object now carries **`declared`** beside
   `submitted`/`pending`/`overdue`/`excluded`/`never_submitted` — the count of
   rows whose `submitted_at` is set but whose `evidence_ref` is null (the
   P263 doctrine: an operator's declaration of intent, never a statutory
   submission). Pre-P271 such a row fell into NO bucket: the five keys
   predate the P263 split, so a DECLARED row read an ALL-ZERO totals dict
   while the rows array carried it — invisible to every badge, to the
   web dialog's gap callout, and to the green all-clear ("Every covered
   document carries its submission evidence or an honest exclusion"
   was FALSE over it — it carries neither). Now the five DISJOINT buckets
   (submitted + declared + pending + overdue + excluded) count every
   row exactly once, and `never_submitted` KEEPS its P249 r5 semantics
   (PENDING + OVERDUE only — the never-ATTEMPTED doctrine: a declaration
   IS an attempt assertion, never the "required documents never attempted"
   gap IRAS asks about). The web CoverageDialog renders the DECLARED badge
   and a styled status chip, and its gap callout fires over BOTH
   unevidenced populations (never-attempted AND declared-but-unevidenced,
   the honest split named in the callout). No endpoint, envelope, or
   status code changed beyond the additive totals key; the three
   staleness figures and `activation.ledger_stale` are untouched by a
   DECLARED row (the two read families stay orthogonal).
2. **No other consumer-visible change.** The wave's second leg is the
   standing deliverables batch (screenshots, .env.example zero-drift, the
   Docker/config series re-aimed) — the registered-models register carries
   forward (the two-way model's build-side decisions stay REGISTERED).

## P270 Addendum — the coverage reads' content honesty (2026-12-20, session 546)

**ONE consumer-visible addition this wave** (the plan:
`docs/REMEDIATION_PLAN_2026-12-20_P270.md`):

1. **The NEW additive `stale_source_rows` key** — the content arm of the
   coverage read family.
   `GET /api/v1/{org_id}/peppol/invoice-now-coverage/?return_id={id}`: beside
   `missing_source_rows` (the identity grain, P269) and `extra_source_rows`
   (the left-the-set side, P268), the GET now reports **`stale_source_rows`** —
   the count of source-linked ledger rows whose materialised content no longer
   matches what the build would materialise from the source document's CURRENT
   content. The comparison basis is the build's own materialisation (the
   identity triple + the stable content fields: the document date, the
   counterparty pair, the supply type, the net/gst amounts, the deadline);
   the attempt-dependent fields (channel, evidence) are never compared, and
   manual declarations are never stale (their content is the operator's own
   assertion — the preservation doctrine, unchanged). The pre-P270 GET read a
   clean all-clear over drifted content: after the build, a source document's
   amounts edit left the row carrying the stale net/gst with
   `missing_source_rows=0, extra_source_rows=0`. The reachable drift arms: the
   amounts, the issue date, the return's filing-due basis (the deadline's
   statutory pair), and the document type. `activation.ledger_stale` now fires
   on ANY of the three figures (missing OR extra OR stale — the either-of-three
   activation). No endpoint, envelope, or status code changed beyond the
   additive key.
2. **No other consumer-visible change.** The wave's second leg is the standing
   deliverables batch (screenshots, .env.example zero-drift, the Docker/config
   series re-aimed) — the registered-models register carries forward (the
   two-way model's build-side decisions stay REGISTERED).

## P269 Addendum — the coverage missing read's identity honesty (2026-12-20, session 544)

**ONE consumer-visible correction this wave** (the plan:
`docs/REMEDIATION_PLAN_2026-12-20_P269.md`):

1. **The `missing_source_rows` figure's membership is identity-exact.**
   `GET /api/v1/{org_id}/peppol/invoice-now-coverage/?return_id={id}`: the
   `missing_source_rows` count now audits the ledger row's OWN identity — the
   (direction, ledger type, document ref) triple of the coverage ledger's unique
   constraint — never the bare ref. The database enforces source-document
   uniqueness only per `(org, document_type, document_number)`, so two documents
   of DIFFERENT types legitimately share a number; the pre-P269 membership let
   one identity's row satisfy another's (a built invoice's ref hid a missing
   credit note carrying the same number — the cross-type arm; an OUTWARD manual
   declaration hid a missing INWARD purchase — the cross-direction arm: both read
   FALSE-CLEAN). A manual declaration occupying a document's EXACT identity
   triple still covers it (the preservation doctrine, unchanged). The
   `extra_source_rows` figure and the `activation.ledger_stale` either-side
   activation are unchanged; no endpoint, envelope, or status code changed
   beyond the corrected figure.
2. **No other consumer-visible change.** The wave's second leg is the
   registered-models baseline (the four code-side REGISTERED rows mapped at
   source — the full two-way reconciliation model, the per-org applicability
   cohort, the adjustment-posting workflow, the retention/cascade design) plus
   the standing deliverables batch (screenshots, .env.example zero-drift, the
   Docker/config series re-aimed).

## P268 Addendum — the coverage staleness read's basis and its two-way honesty (2026-12-20, session 542)

**ONE consumer-visible additive change this wave** (the plan:
`docs/REMEDIATION_PLAN_2026-12-20_P268.md`):

1. **The coverage staleness GET reads the build's own basis + reports the over-complete side.**
   `GET /api/v1/{org_id}/peppol/invoice-now-coverage/?return_id={id}`: the `missing_source_rows`
   membership now follows the ledger build's OWN tax-point basis (the IRAS earlier-of rule —
   `tax_point_date` in the period, or tax-point-NULL + `issue_date`; the pre-P268 read filtered
   `issue_date` alone, so a tax-point-moved-out document read FALSE-STALE on a freshly-built
   ledger and a moved-in one read FALSE-CLEAN — the N-08 read-side twin). The NEW additive key
   **`extra_source_rows`** (audit report 12's LSG23-M03 read slice) reports the over-complete
   side: source-linked ledger rows whose source document was deleted (the SET NULL FK), voided,
   or basis-moved out of the period — rows the one-sided read never saw. Manual declarations
   (`is_manual`) are never extras by design. `activation.ledger_stale` now fires on EITHER side
   non-zero. No other endpoint, envelope, or status code changed; the build's semantics are
   untouched (the full two-way reconciliation model stays REGISTERED).
2. **No other consumer-visible change.** The wave's second leg is the standing deliverables
   batch (screenshots, .env.example zero-drift, the Docker/config series re-aimed).

## P267 Addendum — the filing-seam window and the corpus-claim honesty (2026-12-20, session 540)

**ONE consumer-visible contract change this wave** (the plan:
`docs/REMEDIATION_PLAN_2026-12-20_P267.md`):

1. **The F7 filing seam now gates on the five-year correction window** (audit
   report 11's GST-04, "check both limits at submission"). `POST /api/v1/{org_id}/gst/returns/{id}/file/`
   on an **F7** whose source period's fifth anniversary has passed now refuses
   with the typed 400 `f7_correction_window_expired` (the boundary day itself
   still accepts — the inclusive-boundary doctrine). Previously only the two
   CREATION seams (`amend_return`, `request_f7`) gated on the window: an F7
   requested inside the window could sit COMPUTED while the anniversary passed,
   and the filing was accepted — the internal workflow implying an ordinary
   correction was still timely when IRAS would refuse it. The refusal message
   names the period close, the window close, and the statutory basis. F7-ONLY
   by construction: an ordinary late F5 still files with its `filed_late`
   disclosure family (F5/F8 statutory due dates are not correction windows),
   and the 14-day `extend-f7-deadline` seam moves only the request's own
   lifetime, never the statutory horizon (both limits are enforced at the seam
   independently — an expired request keeps its own `f7_request_expired`).
   The documented-IRAS-exception policy beyond the statutory horizon stays
   the tax-owner's registered decision (no exception seam is invented).
2. **No other endpoint, envelope or status code changed.** The wave's second
   leg is the corpus-claim honesty gate (the p233 family's new row: the
   CHANGELOG head's prose claim about CLAUDE.md's version, when present, must
   equal the file — the P266 "CLAUDE 2.174.0" claim was corrected to the
   commit's actual 2.173.0 bump) plus the standing deliverables batch
   (screenshots, .env.example zero-drift, the Docker/config series re-aimed).

## P266 Addendum — the test-hygiene closure (2026-12-20, session 538)

**No consumer-visible API contract changed this wave.** The P266 wave (the plan:
`docs/REMEDIATION_PLAN_2026-12-20_P266.md`) is the test-hygiene closure — every
surface it moves is test- or operator-side:

1. **The boot-check family gains `ledgersg.E112`** (the object-set census gate,
   WARNING-level): E101 proves the seven domain schemas exist and E111 proves the
   schema-rung ledger's version; E112 additionally proves the OBJECT SET — a
   database carrying a drifted table or policy count over the domain schemas
   answers a boot warning naming the drift and the apply-path remedy (a drifted
   object set is a remediation posture, never a boot error; an unreachable
   database stays silent per the E096 precedent).
2. **The suite's warnings posture** (operator-visible in CI/pytest output): the
   naive-datetime fixture family — 80% of the suite's warnings — is swept to the
   aware idioms (the same `timezone.now()`/`localdate()` clock production runs),
   and the new `make warnings-ratchet` gate pins the third-party warning count
   shrink-only over the census family set (`scripts/.warnings_baseline`).
3. **The vitest suite is act()-warning-clean** (the p198 residual closed with the
   deterministic-settle redesign — a web-test concern, noted for operators running
   `npm run test` who previously saw the 25-strong stderr family).
4. **The Django 6.1 upgrade re-check ran again** (django-celery-beat 2.9.0 still
   pins `Django<6.1` on the 2026-12-20 index) — the runtime holds 6.0.11 with the
   django-stubs 6.0.9 alignment; the pyproject comment carries the full blocker
   analysis for the wave that re-opens it.
5. **The mobile navigation re-proven at the true 375×812 viewport** (the 31st
   consecutive `transition-property: transform, translate, visibility` proof — the
   Tailwind v4 translate family intact).

## P265 Addendum — the standing-register closure (2026-12-20, session 536)

Five consumer-visible changes (the plan: `docs/REMEDIATION_PLAN_2026-12-20_P265.md`;
the standing registers of P263/P264 re-validated at source against the
post-P264 tree before admission):

**(1) The InvoiceNow coverage ledger's period membership moves to the
return's own tax-point basis (N-08).** `build_coverage_ledger` — the
engine behind `GET /api/v1/{org_id}/peppol/invoice-now-coverage/` —
now gates the period's source documents on
`COALESCE(tax_point_date, document_date)` (the IRAS earlier-of basis),
the SAME basis the F5 boxes compute on. A document issued before the
period whose payment moved its tax point into it now appears in the
ledger (it was missing — the coverage read understated); a document
issued in the period whose tax point sits in another period no longer
does (it was overcounting). The response shape is unchanged; the
membership set is the return's own.

**(2) The settlement allocation's cash-evidence linkage is
ATTACH-ONCE at the database.** The `link_cash_evidence` seam's
contract is unchanged (the typed `cash_evidence_already_linked`
refusal was already there); the DB trigger now enforces the same
doctrine directly — a `linked_*` column may fill from NULL exactly
once and never re-point or unlink (schema v1.2.89; the correction row
— REVERSED + replacement — remains the sole remedy). Operators
writing raw SQL against `gst.settlement_allocation` meet the typed
trigger refusal naming the doctrine.

**(3) The framework posture.** Django holds 6.0.11 — the 6.1.4 bump
was attempted in this wave and is BLOCKED UPSTREAM
(django-celery-beat 2.9.0, the latest release, pins `Django<6.1`; the
pin set must stay solvable for fresh installs — the block is
documented in `pyproject.toml` with the re-open conditions).
django-stubs aligns to the runtime (5.2.9 → 6.0.9, the 6.0 line —
was a version-line mismatch); the mypy tests ratchet shrinks 3432 →
3430.

**(4) The migration-runner honesty closes its last member.**
`scripts/apply_p245_rung.py`'s stamp failure is now FATAL (never
warning-then-done) and the stamp names the rung's own version
(`--rung-version 1.2.84`) — the fail-open class the audits named is
gone family-wide.

**(5) The web test-suite hygiene.** The vitest setup sets
`IS_REACT_ACT_ENVIRONMENT` (the React 19 + RTL 16 + vitest 4
contract) and the genuine act()-warning classes are eliminated
across the affected suites; the operator-facing behavior is
unchanged.

The schema moves v1.2.88 → **v1.2.89** (TRIGGER-BODY-ONLY — the
census HOLDS 48/157); the badge moves 6002 → **6011** (backend 4573 →
4582 · web 1343 · e2e 86).

## P264 Addendum — the PR1 + PR-2/PR3 validated merge (2026-12-19, session 534)

Seven consumer-visible changes (the plan: `docs/REMEDIATION_PLAN_2026-12-19_P264.md`;
every finding of the three independent PR documents re-validated at source
against the post-P263 tree before the fixes landed):

**(1) The coverage declaration's typed-refusal family widens.** The
duplicate-declaration race (two concurrent identical POSTs) now answers the
SAME typed `coverage_duplicate_document` the pre-check answers — never an
IntegrityError 500. Over-long values refuse typed at the column limits:
`coverage_document_ref_too_long` (50), `coverage_counterparty_name_too_long`
(200), `coverage_counterparty_uen_too_long` (20), `coverage_evidence_ref_too_long`
(100). The promised invariants land:
`coverage_exclusion_reason_required` (an OUT_OF_SCOPE declaration requires
its reason), `coverage_gst_not_allowed` (only a standard-rated supply carries
GST), `coverage_amount_sign_mismatch` (net and GST carry the same sign — a
credit note legitimately negatives both), and
`coverage_submitted_at_naive` (the submitted_at must carry a timezone
offset, e.g. `2026-12-19T10:00:00+08:00`).

**(2) The coverage channel identity is attempt-based.** A document with a
FAILED, REJECTED, PENDING or TRANSMITTING Peppol attempt now reads
`channel: "PEPPOL"` (it WAS sent via Peppol) with `evidence_ref: null` —
the statutory evidence still rides DELIVERED attempts only. The pre-P264
shape read those documents as NON_PEPPOL, understating coverage and hiding
failed submissions.

**(3) `POST /banking/bank-transactions/{id}/reconcile/` requires the EXACT
amount.** The S$1.00 tolerance is gone: a one-cent difference answers
`ValidationError` pointing at `suggest_matches()` (the tolerant candidate
surface — unchanged) and the explicit adjustment posting for bank charges,
rounding or FX differences. `POST .../suggest-matches/` is unchanged.

**(4) The CSV statement import's identity is `external_id > reference >
description`.** The bank's own external identifier — previously collected
and stored but ignored by the dedupe — is now the strongest identity (two
namespaces, never COALESCE'd: an external_id equal to another row's
reference is NOT a duplicate). Concurrent imports of the same statement
adjudicate on the v1.2.88 rung's two partial unique indexes; the loser is
REPORTED in the response's `duplicates[]` array (the same contract as the
pre-check duplicate).

**(5) The coverage ledger's manual declarations are immutable.** A
manually-declared row (the POST `/peppol/invoice-now-coverage/`
declaration path) now carries `is_manual: true` internally and OWNS its
identity: the F5 source build never overwrites it (the pre-P264 shape
overwrote every field except evidence_ref on each recompute), and the
DB-level guard trigger refuses its UPDATE/DELETE outright (append-only
evidence). Source-derived rows refresh exactly as before.

**(6) The supply classification reads the LINE's own rate snapshot.** A
historical line charged at 8% under a code whose CURRENT rate reads 0% (or
9%) now classifies at its own rate — a re-rated code no longer reclassifies
a historical document.

**(7) The production API profile is JSON-only.** The browsable API's HTML
surface no longer ships to production deployments (`Accept: text/html` on a
production API answers 406 — the JSON renderer is the only one registered);
development keeps it. The custom DB backend no longer executes DDL at
request time under any circumstances.

*Corrected rows (the P264 honesty pass):* none this wave — the P262/P263
addenda's rows all hold (the filed-rows re-materialisation, the one-TOTP
policy, the migration parity-before-stamp were re-verified by this wave's
gates).

## P263 Addendum — the audit-reports-11–15 remediation (2026-12-19, session 532)

Six consumer-visible changes (the plan: `docs/REMEDIATION_PLAN_2026-12-19_P263.md`;
every finding of the five new independent audit reports re-validated at source
before the fixes landed):

**(1) The settlement read carries its cash arm at last.**
`GET /api/v1/{org_id}/gst/returns/{return_id}/settlement/` now serializes the
six cash-reconciliation fields the P245/P256 service computed and the view
dropped: `cash_state` (`UNPAID` | `PARTIAL_CASH_LINKED` | `CASH_RECONCILED`),
`linked_sum`, `unlinked_amount`, `unmatched_cash`, `cash_shortfall` and
`reconciled_cash`, and every allocation row carries its evidence ids
(`linked_payment_id`, `linked_bank_transaction_id`, `linked_journal_entry_id`,
`linked_at`). The cash arithmetic admits evidence by DIRECTION, void state and
currency: a PAYMENT allocation expects an outgoing movement (a bank debit —
negative — or a MADE payment); a REFUND expects an incoming credit; wrong-
direction, voided or mismatched-currency evidence contributes ZERO (never a
negative reconciliation), the magnitude is capped by the allocation and the
excess surfaces as `unmatched_cash`.

**(2) The InvoiceNow supply classification + deadline pair + evidence states.**
`supply_type` dispatches on the tax code's own identity: a pure zero-rated
export (ZR/ZP/ME — charged at a zero rate) reads `ZERO_RATED` (the pre-P263
shape read every ZR document `EXEMPT`); the ES family reads `EXEMPT`; OS/OP
reads `OUT_OF_SCOPE`; mixed documents carry their strongest reportable
component. The deadline is the IRAS pair — the earlier of the return's actual
filing date and its filing due date; PRE-FILING the stored deadline is the
filing due date itself (a customer payment term is not an arm of the rule),
and `POST .../file/` re-materialises the period's coverage rows in the filing
transaction (an early filing collapses the deadlines immediately). The
computed `submission_status` distinguishes evidence: a row with
`evidence_ref` reads `SUBMITTED`; a row with only a `submitted_at` timestamp
reads `DECLARED` (an operator's declaration of intent, never a statutory
submission).

**(3) The coverage boundary contract.** `?return_id=` parses as a UUID at the
boundary: a malformed value answers the typed 400
`coverage_invalid_return_id` (never the old HTTP 500); an unknown-but-valid
return answers the 404 `not_found` family. The manual-declaration channel
vocabulary is the ledger's own: `PEPPOL` | `NON_PEPPOL` (the previously
accepted `OTHER` always died at the database CHECK — it now refuses typed
`coverage_invalid_channel`).

**(4) The Peppol AP onboarding PATCH is a real write.**
`PATCH /api/v1/{org_id}/peppol/settings/` accepts `access_point_url`
(HTTPS-only — the credential carrier), `access_point_api_key` (write-only,
never rendered; sealed at rest) and `access_point_legal_entity_id` (the
Storecove numeric legalEntityId contract). The pre-P263 serializer dropped
these keys silently (`updated_fields: []`).

**(5) The organisation list filters deactivated orgs.**
`GET /api/v1/organisations/` returns active organisations only by default;
`?include_inactive=true` keeps the audit trail reachable for the manager who
asks for it.

**(6) The dashboard's degraded state.** A failed dashboard computation
returns `dashboard_state: "degraded"` with `gst_threshold_status:
"UNAVAILABLE"` and an explicit `degraded_reason` — never a healthy-looking
zero (and never `SAFE`). The healthy read carries `dashboard_state: "ok"` and
`gst_threshold_basis: "rolling_sales_non_statutory"` (the honest label: the
threshold read is the rolling-12-month sales trend, not the IRAS statutory
taxable-turnover determination).

**Corrected rows (the P263 honesty pass):** the P257 addendum's "pre-filing
deadline is the document date's own arm" is SUPERSEDED by (2) above; the F5
compute seam is no longer the only rebuild site (the filing seam rebuilds
too); the TOTP policy is now genuinely ONE policy (the step-up arm shares the
login arm's replay decision).

## P257 Addendum — the REGISTERED families' wave (2026-12-19, session 520)

**A — the coverage deadline's statutory pair (the `GET /peppol/invoice-now-coverage/`
read + the ledger rows).** The submission deadline is now the IRAS rule the
audits demanded: the earlier of the return's **actual filing date** and its
**filing due date**. Pre-filing, a declaration's deadline is the honest estimate
(the document date's own arm); once the return files, the period's rows
re-materialise on the F5 compute seam and carry the statutory pair — a
declaration dated 2026-11-15 on a return filed 2026-11-15 (due 2027-01-31)
now stores 2026-11-15 as the deadline for the statutory reason, not the doc-date
reason. The response shapes otherwise stand as the P256 Addendum records them.

**B — the F7 correction window's calendar anniversary.** `amend_return` and
`request_f7` now gate on the SAME shared calendar rule: the five-year window
closes on the period close's **calendar anniversary** (a period ending
31 Dec 2023 → 31 Dec 2028 — the IRAS e-tax guide's own worked example), not the
pre-P257 1825 elapsed days (which closed 29 Dec 2028 — two days early). A
29-Feb period close normalises to 28 Feb in the anniversary year. The typed
`f7_correction_window_expired` refusal is unchanged; `request_f7` gains it
(the pre-P257 request path carried no window gate at all). **P267 closes the
family's third seam**: `file_return` now gates on the same window for F7
filings (an F7 requested inside the window that sits COMPUTED past its
fifth anniversary now refuses the filing with the same typed
`f7_correction_window_expired` — "check both limits at submission", audit
report 11's GST-04; the boundary day accepts; the 14-day extension seam
never moves this horizon).

**C — the settlement race fallback's fingerprint.** A concurrent duplicate
`idempotency_key` insert that loses the race now answers the SAME typed
`idempotency_payload_mismatch` (400) the normal replay path carries when the
retried payload differs from the raced row's recorded request — never the
winner's row as a silent replay.

**D — the coverage ledger's `supply_type`.** The automatic build's
classification is a document-level read now: a document whose lines all carry
exempt (non-GST-charged) tax codes reads `EXEMPT` (the pre-P257 shape collapsed
every zero-tax document to `ZERO_RATED`); the OVR `supply_class` family reads
`ZERO_RATED`; a taxed document reads `STANDARD_RATED`; a zero-tax document
with no line evidence keeps the honest `ZERO_RATED` fallback.

**E — the MFA clock-tolerance policy (the documented row).** One tolerance
policy governs every TOTP arm — enrollment confirm, login, and the
per-operation step-up all verify through the shared ±1-step (±30 s) window.
There is no stricter step-up tolerance; a code accepted at login is accepted
at step-up under the same clock. Drift beyond ±30 s answers the typed
`invalid_totp` (wait for the next window, or use a recovery code).

## P256 Addendum — the 2026-12-19 audit cohort's five waves (2026-12-19, session 518)

**A — `POST .../allocations/{allocation_id}/link-cash/` no longer answers 500.** The route's URL
converters deliver `uuid.UUID` objects; the view re-wrapped them and every well-formed call crashed
(`500 internal_error` — live-proven before the fix). The re-wrap is gone and `return_id` now rides the
service call (the allocation lookup is scoped to the return named in the URL — a wrong-return call
answers a typed 400/404, never a silent success). The refusal family otherwise stands exactly as
the 3.99.50 note records it.

**B — `POST /api/v1/auth/refresh/` under the RLS-serving role.** The SessionRevoke fence read now
runs with the transaction-local `app.current_user_id` set from the verified token — under
`ledgersg_app` the FORCE RLS policy previously hid every revocation row, letting a logged-out
lineage's sibling refresh token mint a fresh pair (the audits' resurrection). The refusal codes are
unchanged: `refresh_revoked` (401) for the revoked lineage; the stock messages otherwise.

**C — the coverage surfaces.** `GET /peppol/invoice-now-coverage/` now reports staleness honestly:
`missing_source_rows` (the count of the period's covered source documents with no ledger row) and
`activation.ledger_stale` — a period is never presented as a clean all-clear before its rows are
materialised (the F5 compute builds them). **P268 closes the read's two honesty gaps: the
`missing_source_rows` membership is the BUILD'S OWN basis (the tax-point earlier-of rule —
`tax_point_date` in the period, or tax-point-NULL + `issue_date`; the pre-P268 read filtered
`issue_date` alone, so a tax-point-moved-out document read false-stale on a freshly-built ledger
and a moved-in one read false-clean), and the NEW additive `extra_source_rows` key reports the
OVER-COMPLETE side (source-linked rows whose document was deleted, voided, or basis-moved out —
the one-sided read never saw them; manual declarations are never extras by design). Either side
non-zero activates `ledger_stale`. P269 makes the missing read's membership IDENTITY-EXACT (the
(direction, ledger type, ref) triple — two documents of different types legitimately share a
number, so the pre-P269 bare-ref membership let one identity's row satisfy another's). **P270
adds the CONTENT arm: the NEW additive `stale_source_rows` key reports source-linked rows whose
materialised content no longer matches what the build would materialise from the source's
current content (the amounts, the document date, the return's filing-due basis, the type — the
drift that previously read a clean all-clear); manual declarations are never stale by design,
and any of the three figures non-zero activates `ledger_stale`.** **P271 widens the
TOTALS to the full status vocabulary: the additive `declared` key counts the rows
whose `submitted_at` is set but whose `evidence_ref` is null (the P263 operator-
assertion doctrine) — pre-P271 such a row fell into NO bucket and read an all-zero
totals dict over a covered document; `never_submitted` keeps its never-ATTEMPTED
semantics (PENDING + OVERDUE only).** `POST` gains strict typed validation: malformed
`document_date` / `submitted_at` / amounts / `channel` / `supply_type` answer typed 400s (the house
`{"error": {"code": ..., "message": ...}}` envelope — the pre-fix `{detail, code}` envelope is
retired), a `document_date` outside the return's window answers
`coverage_document_outside_period`, and FILED/AMENDED/EXPIRED periods all refuse the declaration
(the immutable family, not FILED alone).

**D — the settlement position's cash arm.** `cash_state` now derives from the EVIDENCE amounts:
`reconciled_cash` and `cash_shortfall` are new fields, a filed return with no cash evidence reads
`UNPAID` (never `DECLARED_SETTLED`), and `PARTIAL_CASH_LINKED` fires on the evidence-amount truth
(a S$1 payment linked to a S$5 allocation is a partial, not a reconcile).

**E — the dashboard's revenue figures.** `query_revenue_mtd` and the threshold monitor's
`current_turnover` now net approved credit notes and count OVERDUE invoices — the three surfaces
(ytd/mtd/threshold) agree on the same population.

## P255 Addendum — the coverage read restored + the z-mirror validation (2026-12-19, session 512)

**I-1 — the InvoiceNow coverage read (behavior-RESTORING, not shape-moving).** The P249 `GET
/peppol/invoice-now-coverage/` position read carried a latent runtime bug caught by the owner's P254
z-mirror refresh: `coverage_position` called the `is_configured` **@property** with parens, raising
`TypeError` for every organisation holding a Peppol settings row (the read broke for exactly the
configured orgs it serves). Fixed at source by the owner (`7a1223e2`), validated live and pinned by the
P255 regression module this wave. **No request/response shape moved** — the endpoint's contract is
unchanged; the `ap_configured` field now reads truthfully for configured orgs.

**I-2 — the typing tail.** The three P249 view helpers regained their annotations
(`get_permissions` → the house `Sequence[_SupportsHasPermission]` shape; `_get_org` → `Organisation`;
`_get_return` → `GSTReturn`); zero behavior change, the product mypy ratchet back to 0/0.

No other endpoint changes this wave.

---

## P254 Addendum — the recovery-digest server pepper (2026-12-18, session 511)

**I-1 — `MFA_RECOVERY_PEPPER` (the recovery-code storage hardening, report _4's LSG18-L06b).** With the pepper set, the
recovery-code digests are **HMAC-SHA-256 under the server pepper** (not the unsalted sha256): a leaked `code_hash` column
alone can no longer be brute-forced offline — the pepper lives in the environment, never in the database. The login consume
probes BOTH digest forms (the **dual-read migration window**, the E097/E098 rotation precedent), so recovery codes minted
before the pepper was enabled keep working; new codes mint peppered. **No request/response shape moved** — the login
fallback, the single-use consume, the lockout ladder, and the P253 force-re-mint (the legacy 10-char sibling revocation)
are all unchanged; the force-re-mint is digest-form-agnostic (it rides the mint time).

**I-2 — the production posture.** The production boot gate `ledgersg.E100` refuses a deployment holding outstanding
recovery-code rows with no pepper (and a pepper shorter than 32 chars). Dev/testing environments keep the empty default —
recovery digests there stay the plain sha256 (the z_sandbox dev doctrine). Operators: see `docs/DEPLOYMENT.md` §12.9c.

No other endpoint changes this wave.

---

## P253 Addendum — the MFA availability + legacy recovery-code posture (2026-12-18, session 510)

**I-1 — the TOTP future-skew availability fix (schema rung v1.2.87).** A login/step-up code accepted from the +1
(future-skew) window no longer refuses the holder's CURRENT-window code for the window's remainder: the acceptance records
the skipped window (the one-shot `skipped_window_start` state), the current window's code verifies exactly once in that
window, and the +1 code's own replay is still refused with the typed `invalid_totp` (the anti-replay contract
byte-unchanged). No request/response shape moved — the typed refusal vocabulary, the lockout ladder, and the recovery-code
fallback are all unchanged.

**I-2 — the legacy recovery-code force-re-mint.** The pre-P145 10-character recovery codes still CONSUME (the holder is
never bricked mid-login), but a consumed legacy row now revokes its outstanding legacy siblings in the same request —
after a legacy recovery-code use, the account's remaining legacy codes are revoked and the holder re-mints fresh codes at
the next arming/settings visit. The current 128-bit codes keep the standing semantics (no sibling revocation).

No other endpoint changes this wave.

---

## P252 Addendum — the idempotency status-prose alignment (2026-12-18, session 509)

**I-1 — the settlement fingerprint's refusal status, named honestly.** The P243 addendum's row (1) below described the
changed-payload idempotency refusal as "the typed 409 `idempotency_payload_mismatch`" — that was the P243 plan's own
prose drift, now corrected: the refusal raises `ValidationError` and answers **HTTP 400** with the envelope
`{"error": {"code": "idempotency_payload_mismatch", "message": ...}}` (the typed code is the machine-readable
contract; the status prose now names the real 400). Request/response shapes are otherwise byte-identical — the
identical-replay contract (the same key + the same payload answers the ORIGINAL row) is unchanged, pre-rung NULL-hash
rows answer unchanged. NO other endpoint changes this wave. The TRUE 409 family is unaffected and stays 409:
`overlapping_period` / `overlapping_filed_period` / `allocation_already_reversed` (DuplicateResource) and the PDPA
retention-floor refusal (a literal 409 Response).

---

## P251 Addendum — the logout access-token scoping + the UEN pre-dispatch gate + the strict calculate serializer (2026-12-18, session 508)

**L-1 — `POST /auth/logout/` now scopes the lineage's ACCESS tokens too (the register's last design row; schema v1.2.86).** The
logout blacklists the presented refresh token AND writes ONE `core.session_revoke` row for the session lineage (the `sid`
claim — minted per login, preserved by the refresh rotation). The resource layer refuses that lineage's access tokens with
the SAME typed 401 `access_revoked` (the re-login remedy text) — the access token no longer rides its ≤15-minute/60-minute
TTL after a logout. **The scoping is per-lineage, never global**: the caller's OTHER devices (a different login = a different
sid) are untouched — logout-everywhere stays the password-change rung. The rotation refuses a revoked-lineage refresh token
with the typed 401 `refresh_revoked` (the cross-artifact fence: a retained successor cannot resurrect a logged-out lineage).
`GET /auth/sessions/` gains two additive fields per row: `sid` (the lineage id) and `lineage_revoked` (true when the row's
lineage is logged out — the outstanding successors of a dead lineage show the honest state). Request/response shapes are
otherwise byte-identical.

**L-2 — the UEN VERIFIED gate on the Peppol pre-dispatch (the P243 ADR-4 transmission half).** When the org-level
`require_verified_uen_filing` policy is ON, `POST /api/v1/{org_id}/invoicing/documents/{id}/send-invoicenow/` (and the approve-time auto-transmit path) REFUSES with the typed 400 `uen_claim_unverified` when the org's UEN claim posture reads PENDING or effectively
EXPIRED — BEFORE any transmission-log row is created (a refused attempt leaves no transmission evidence). VERIFIED and
LEGACY claims proceed; the policy OFF (the default) keeps the prior posture. The remedy copy names both exits: verify the
claim (`uen_claim_admin --verify`) or turn the policy off.

**L-3 — the strict calculate serializer (the unknown-input family).** `POST /api/v1/{org_id}/gst/calculate/` now REFUSES
unknown body-field NAMES with the typed 400 naming the offending key and the accepted set
(`amount`, `tax_code`, `tax_code_id`, `document_date`, `rate`, `is_bcrs_deposit`) — previously DRF silently dropped unknown
keys and computed a plausible-but-wrong statutory answer (the audit's `is_inclusive` probe). The known-field contract is
byte-identical.

---

## 2026-11-23 Live Re-Verification (P12)

Every documented contract below was re-exercised against the running stack
(post-P11 remediation) before this update:

| Contract | Result |
|:---|:---|
| `POST /api/v1/auth/login/` → `{tokens: {access, refresh}}` | ✅ Verified (live curl) |
| All 9 documented list endpoints → `{results, count}` envelope | ✅ Verified — 9/9 return HTTP 200 with the paginated object (banking×3, contacts, documents, tax-codes, returns, accounts, journal entries); **P24**: the six core list surfaces additionally accept `?limit=&offset=` (the pagination contract — see the P24 Addendum) |
| Journal mount: `/journal/entries/` 404 vs `/journal-entries/entries/` 200 | ✅ Verified (both directions) |
| `POST /documents/{id}/approve/` → posts the GL journal | ✅ Verified (P11 live gate); **credit notes post REVERSED entries** — AR credit, revenue/GST debit (P11/C-1 fix) |
| F5 computation | ✅ Net of credit notes, posted-types only (P11/H-3) — quotes no longer pollute Box 1 |
| Dashboard metrics | ✅ `GET /api/v1/{orgId}/reports/dashboard/metrics/` (the H-4 surface; `gst_payable` non-zero on real data) |
| Org context for CLI flows | ✅ `GET /api/v1/auth/organisations/` returns the membership list — take `results[i].org.id`; **P21/BE-M6**: this route now speaks the unified `{results, count}` envelope (it was the one bare array) |

### Historical Test Metrics (post-P11/P12 — superseded by post-P16 below)

| Suite | Count | Status |
|:---|:---|:---|
| Backend Tests | 750 passed, 5 skipped, 0 failed (755 collected) | ✅ 100% of registered |
| Frontend vitest | 530 passed (518 P12 + 12 P13) | ✅ |
| Frontend e2e | 11 always-green + 29 backend-gated; 40/40 live under `test:e2e:full` | ✅ |

### 2026-11-24 P13 verification addendum

The P13 backend sprint changed no documented request/response contract;
the behavioral deltas verified live this session:

| Contract | P13 delta |
|:---|:---|
| `POST /gst/calculate/` (and every line-GST path) | Sub-cent bases now round to IRAS 2 decimal places: `100.05 × 0.09 → gst_amount "9.00"` (was the 3-dp `"9.005"`) — verified live via curl |
| `POST /documents/{id}/send-invoicenow/` + `GET /documents/{id}/invoicenow-status/` | A missing document now returns the typed `404 {"error":{"code":"not_found"}}` envelope (was a raw 500) |
| Any unhandled server error | Still the `500 {"error":{"code":"internal_error"}}` envelope, but the request transaction now ROLLS BACK (no partial writes) |
| Health endpoints | The 503 body carries a generic message (no raw DB error strings) |

### 2026-11-26 P14/P15 verification addendum

The P14/P15 sprints changed several request/response contracts (all
exercised live against the running stack this session):

| Contract | P14/P15 delta |
|:---|:---|
| `POST /gst/returns/{id}/?force=true` | A **FILED/AMENDED** return is refused with a typed 409 (the statutory record is immutable — corrections go through `/amend/`); pre-P14 `force=true` silently recomputed it and regressed the status |
| `POST /documents/{id}/approve/`, `void`, `POST /journal-entries/entries/`, payment void | A 409 "GST-locked" refusal when the document/journal date falls inside a period whose F5 return is FILED/AMENDED (the ledger basis of the filed figures cannot change by back-posting) |
| `POST /banking/payments/receive/` | Allocations are capped at the document's outstanding balance (400 with the outstanding figure in the message; was: negative `amount_due`); allocation-eligible statuses are APPROVED, SENT, PARTIALLY_PAID, OVERDUE (instalment cycles now complete) |
| `POST /invoicing/documents/` | `lines` is REQUIRED (min 1) with a real line schema — `account_id` UUID, `quantity` > 0 ≤ 10^6, `unit_price` ≥ 0 < 10^13, `discount_pct` ∈ [0,100]; a missing `lines` key is a 400 (was a KeyError 500). `*_CREDIT_NOTE` documents REQUIRE `related_document_id` (same contact, same direction, cumulative credit ≤ the original total incl. GST — the IRAS credit-note rule) |
| `POST /organisations/` + `POST /api/v1/{org_id}/gst/` (register) | UEN must match an ACRA format (8 digits+letter / 9 digits+letter / T|S+YY+2letters+4digits+letter); GST numbers accept the M-form (M+7 or 8 digits+check letter) **or** a valid UEN (the old `startswith("M")` rejected valid UEN-form numbers and accepted garbage). **P196: format validation only** — ACRA publishes no checksum, so the check letter is never verified against official records (the refusal copy + the org-creation helper disclose it) |
| `POST /gst/returns/{id}/file/` | Box overrides REQUIRE `override_reason` (≥ 10 chars); the reason + computed-vs-filed deltas persist into the return's `notes`. **P176: `filing_reference` is REQUIRED** — the myTax acknowledgement is the statutory evidence (a missing/blank value is a 400 naming the field; the service seam keeps the programmatic `str | None` default) |
| `GET /banking/bank-accounts/` | NRIC-type `paynow_id` values are MASKED on read (`S*****67D`); writes reject values containing `*` (PDPA) |
| Viewer-role members | Contact create/patch/delete and document send now 403 (read-only role) |
| `GET /gst/tax-codes/` | Deduped per (code, effective_from, effective_to) — org bands shadow identical system bands; rate history intact. **P196:** each row carries the additive `is_current` (the window covers today) + `effective_to`; `?effective_on=` remains the as-of filter |
| Runtime DB role | The full onboarding path (register → org → contact → invoice → approve → payment → F5) runs as the non-superuser `ledgersg_app` role under RLS — verified by `scripts/rls_smoke.py` (13/13 steps; org creation was a 500 pre-P14) |
| Frontend api-client | Concurrent 401s share ONE refresh call (single-flight) — sessions no longer die mid-suite on the rotation race |

**Test metrics (post-P15)**: backend **834 passed / 0 failed / 5
skipped** · frontend vitest **532/532** · e2e 11 always-green + 29
backend-gated, **40/40 live** under `test:e2e:full`.

### 2026-11-26 P16 verification addendum

The P16 sprint (session 32) changed several request/response contracts
(all exercised live against the running stack):

| Contract | P16 delta |
|:---|:---|
| `POST /banking/payments/{id}/allocate/` | The dedicated allocate endpoint now accepts instalments: allocation-eligible statuses are APPROVED, SENT, PARTIALLY_PAID, OVERDUE (the wire serializer still demanded APPROVED-only — the P14 fix had missed it) |
| `POST /banking/payments/receive/` + `/make/` | Payment creation + allocations are ONE transaction — an allocation failure no longer leaves an orphaned payment + journal entry behind a 400 |
| `POST /gst/returns/{id}/file/` (box overrides) | NaN/Infinity values are refused (400) — a non-finite value could previously be FILED into the statutory record |
| `POST /invoicing/documents/` (lines) | The line TOTAL (quantity × unit_price) is bounded to the NUMERIC(19,4) capacity — in-bounds fields whose product overflowed were a 500 |
| `POST /invoicing/documents/{id}/lines/` | `discount_pct` is now forwarded (the same payload previously produced a discounted line via create and an undiscounted line via line-add) |
| `PATCH /gst/tax-codes/{id}/` (system rows) | System (global) tax-code rows are read-only through the API (a typed 400; previously the RLS policy turned the edit into an unhandled 500) |
| `POST /organisations/` (uen) | The UEN/GST number is stored NORMALIZED (trimmed + upper) — a lowercase tail previously dodged the case-sensitive UNIQUE pre-check |
| Bank statement import (`/banking/bank-transactions/import/`) | Non-UTF-8 (latin-1) statements actually import (the fallback previously re-read a consumed stream and silently imported 0 rows) |
| Payment audit trail | The `trg_audit_payment` trigger is the single audit source for payment rows (the manual duplicate writes were removed); ALLOCATE/UNALLOCATE events remain app-level (payment_allocation has no trigger) |
| Status restoration | Releasing the last allocation of an InvoiceNow-transmitted document restores SENT (not a blanket APPROVED); the payment-void reversal date is Asia/Singapore localdate |
| Frontend (login) | The `?redirect=` parameter only honours same-app paths (open-redirect closed) |
| Frontend (org creation) | The new organisation is SELECTED immediately (the stale-closure fix) — no more "No Organisation Selected" dead-end |
| Frontend (UEN) | All three ACRA formats validate (LLP/society T/S-forms included — previously rejected) |

**Historical test metrics (post-P16 — superseded by post-P21 below)**: backend **860 passed / 0 failed / 5
skipped** (865 collected; invariants 34, security 76+3 skipped) · frontend
vitest **554/554** (64 files) · e2e 11 always-green + 29 backend-gated,
**40/40 live** under `test:e2e:full` · the production-CSP smoke **5/5** ·
the runtime-role smoke **13/13**.

### Endpoints added to this guide's coverage (P16)

| Endpoint | Contract |
|:---|:---|
| `POST /api/v1/{org_id}/banking/payments/make/` | Pay a supplier (contact + bank account + amount + optional allocations) — the twin of `/receive/` |
| `POST /api/v1/{org_id}/banking/bank-transactions/import/` | Multipart CSV statement import (utf-8 or latin-1); returns `{imported, skipped, errors}` |
| `GET /api/v1/{org_id}/gst/returns/deadlines/` | The filing-deadline envelope (current + upcoming periods) |
| `GET /api/v1/{org_id}/journal-entries/ledger/` | The flat line-level ledger (one row per journal line — the line-level table's source) |

### 2026-11-27 P17 verification addendum

The P17 sprint (session 34) closed the money-mutation concurrency races and
the 400-contract gaps (all pinned by `tests/integration/test_concurrency_
contracts_p17.py` + `tests/integration/test_api_contract_p17.py` +
`tests/integration/test_journal_workflow.py` for the double-reversal):

| Contract | P17 delta |
|:---|:---|
| `POST /journal-entries/entries/{id}/reverse/` | A **second reversal of the same entry is refused (400)** — the row is locked for the whole reversal and re-checked (`select_for_update`); pre-P17 two sequential (or concurrent) reversals posted the swap-side lines twice, misstating every account 2x while the trial balance stayed balanced |
| `POST /banking/payments/{id}/void/` | A **second void is refused (400)** — the payment row is locked and `is_voided` re-checked post-lock (the TOCTOU window is closed); the single void still posts the reversal GL entry |
| `POST /banking/bank-transactions/{id}/reconcile/` | Reconciling the **same payment twice is refused (400)**; the payment and transaction rows are locked for the match. The two routes now use `<uuid:transaction_id>` converters — a malformed id is a **404 at the routing layer** (was a UUID() 500) |
| `POST /gst/returns/{id}/file/` (box overrides) | Box values are **type-checked before parsing** — `null`, objects, and non-numeric strings are a 400 field error (was a TypeError 500); NaN/Infinity stay 400 (P16) |
| `POST /banking/payments/{id}/allocate/` (bulk) | A non-UUID `document_id` ("abc") is a **400 field error** (was an unhandled UUID 500); valid UUIDs unchanged |
| `PATCH /api/v1/{org_id}/` (uen) | The UEN is **normalized (trim + upper) then validated** on update — lowercase/whitespace input is accepted and stored normalized; an invalid ACRA form is a 400; the case-dodge UNIQUE collision (update "abc123d" against existing "ABC123D") is refused. **URL: the org-scoped root** (`PATCH /api/v1/{org_id}/` — `PATCH /api/v1/organisations/{id}/` 404s; `POST /api/v1/organisations/` remains the create route) |
| `PATCH /gst/tax-codes/{id}/` (rate) | The rate is range-checked on update — 9 (a percent) and negative values are 400; `0.09` unchanged. **P226:** a statutory VALUE-CHANGE (rate, the F5 box mappings, is_gst_charged, the effective window, the input/output flags) answers the typed 400 `statutory_field_immutable` — write-once; an identical-value resubmission stays 200; `name`/`description`/`is_active` remain editable. **P236:** the statutory family (`code` included) is DECLARED on the update serializer — a PATCH carrying a statutory field the old serializer silently dropped (200, field gone, `updated_at` bumped) now answers the same typed 400 `statutory_field_immutable`; an ALL-no-op PATCH (identical editable values) no longer writes — `updated_at` stays put |
| `POST /banking/payments/receive/` (exchange_rate) | FX rates round-trip at their wire precision — a 6-dp rate (0.876543) is stored and used exactly (the money() quantize no longer truncates it to 4 dp); monetary amounts stay 4-dp |
| InvoiceNow/PDF/email tasks | Dispatched **on commit** — a rolled-back transaction no longer queues phantom tasks; a real Celery worker runs the task inside the tenant RLS context (`app.current_org_id` SET LOCAL — `common/tenant_context.py`). Eager mode (dev default) is bit-identical |
| `GET /admin/` | **404 under non-DEBUG settings** (the URL is no longer mounted in production/service settings — settings-gate tested) |
| List endpoints (`payments`, `documents`, `transactions`) | `select_related` on the FK joins — the N+1 is gone (query-count gated); response shapes unchanged |

**Historical test metrics (post-P17 — superseded by post-P21 below)**: backend **882 passed / 0 failed / 5
skipped** (887 collected; invariants 34, security 78+3 skipped) · frontend
vitest **582/582** (69 files) · e2e 11 always-green + 29 backend-gated,
**40/40 live** under `test:e2e:full` · the production-CSP smoke **5/5** ·
the runtime-role smoke **13/13** · the mobile-nav probe **17/17**.

### 2026-11-27 P18 verification addendum

The P18 sprint (session 36) closed the statutory-record TOCTOU, the
residual concurrency seams, and the task-contract gaps (all pinned by
`tests/integration/test_concurrency_contracts_p18.py` +
`test_celery_tenant_context_p18.py` + `test_api_contract_p18.py` +
`tests/security/test_schema_gates_p18.py`):

| Contract | P18 delta |
|:---|:---|
| `POST /gst/returns/{id}/?force=true` (recompute) + `POST /gst/returns/{id}/review/` | The return row is **locked for the whole recompute/review** (`select_for_update` inside an atomic block, the `file_return` pattern) — a recompute can no longer interleave with a filing and regress a FILED statutory record to COMPUTED while `filed_at` stays populated. (P20/X-M5 erratum: the P18 addendum originally documented a nonexistent `POST /gst/returns/{id}/generate/` route — the recompute has always been the force-recompute POST the P14 row documents.) |
| `POST /banking/bank-transactions/{id}/unreconcile/` | The transaction→payment lock order matches its siblings — `amount_paid`/status recomputes and the reconcile-flag writes are serialized against `allocate()`/`reconcile()`. (P20/X-M6 erratum: the P18 addendum originally documented a `POST /banking/payments/allocations/{id}/` unallocate route — no such HTTP route exists; `unallocate` is a SERVICE-level operation with no view. The documented contract is unreconcile only.) |
| `POST /invoicing/quotes/convert/` (the quote id in the request body: `{"quote_id": "<uuid>"}`) | The quote row is **locked with a post-lock status re-check** — two concurrent converts no longer create two invoices from one quote. (P20/X-M7 erratum: the P18 addendum originally documented `POST /invoicing/quotes/{id}/convert/` — the route is body-parameterised, no path id.) |
| `POST /invoicing/documents/{id}/lines/` (add_line) | The document row is locked for the line-number read+insert; a residual `uq_docline_doc_lineno` race surfaces as a **typed 400** ("the document changed while the line was being added — reload and retry"), never an IntegrityError 500 |
| Credit notes (`POST /invoicing/documents/` with `related_document_id`) | The ORIGINAL document row is locked for the cumulative-cap check, and the check runs inside the create transaction — racing credit notes can no longer jointly exceed the original total |
| `POST /journal-entries/entries/` (manual entries) | Lines posting to a **header** account or an **archived** (`is_active=false`) account are refused with a typed 400 — the trial balance (which filters active accounts) can no longer diverge from the ledger |
| `GET /banking/bank-transactions/{id}/suggest-matches/` | Malformed transaction ids are a **routing 404** (the `<uuid:transaction_id>` converter — the same contract as reconcile/unreconcile) |
| `POST /invoicing/documents/{id}/send/` (email) | Only **APPROVED (or settled)** documents in the emailable set **{SALES_INVOICE, SALES_CREDIT_NOTE}** can be emailed (P39) — the emailed PDF is a rendered TAX INVOICE or CREDIT NOTE (the same gate set `send_invoicenow` carries); VOID/DRAFT/quotes/inbound types are a 400; the email subject/body/response copy carry the document's own noun ("Invoice INV-…" / "Credit note CN-…"), byte-identical on the invoice path |
| Peppol task contracts | `retry_failed_transmission_task` / `check_transmission_status_task` take the **org_id argument** (the RLS-scoped log row cannot be read to learn it) and open the RLS tenant context; `cleanup_old_transmission_logs_task` runs per-org (`org_id` argument) or refuses loudly without one; a deleted org/document mid-task is a **terminal** result, not a 3x60s retry cycle |
| `create_return_periods` | The UNIQUE(org, type, period) race is typed — the loser skips cleanly (never an IntegrityError 500) |
| Service seam (`_validated_exchange_rate`) | A garbage rate from a direct (non-DRF) caller is a typed 400, not an InvalidOperation 500 |

**Current test metrics (post-P21)**: backend **969 passed / 0 failed / 5
skipped** (974 collected; invariants 34, security 83+3 skipped) ·
frontend vitest **641/641** (75 files) · e2e 11 always-green + 29
backend-gated, **40/40 live** under `test:e2e:full` · the
production-CSP smoke **5/5** · the runtime-role smoke **13/13** · the
mobile-nav probe **17/17**.

---

## P48 Addendum — the posted-entry-set corrections (2026-11-29, session 98)

The payment endpoints' request/response shapes are UNCHANGED this sprint. The
POSTED LEDGER behind `POST /api/v1/{org_id}/banking/payments/receive/` +
`/make/` (and the later `POST /api/v1/{org_id}/banking/payments/{payment_id}/allocate/`)
is corrected on two paths — consumers reading the journal-entries ledger
surfaces carry the corrected amounts:

| Path | The pre-P48 posting | The corrected posting |
|:---|:---|:---|
| A payment created WITH partial allocations (the inline `allocations` on the create payload) | The allocated slice's AR/AP leg posted TWICE — once in the creation entry, once as a spurious clearing from the follow-on allocate() call (AR overstated by the allocated total; 2510 understated by the same) | The allocated slice's AR/AP leg posts exactly ONCE (the creation entry); the remainder posts to 2510/1410; no clearing for the create payload's own allocations |
| A payment at `exchange_rate != 1` with allocations | The AR/AP leg posted the PAYMENT-CURRENCY allocated total against the base-currency bank line; the clearing/return bounds min'd across the two bases | Every posting leg is in the BASE currency (the `base_allocated_amount` formula: allocated × rate) |

Verified live on the remediated stack (`scripts/p48-probe-posting-basis.js`
PASS): a 50.00 payment with 20.00 allocated at creation posts AR −20.00
exactly once, bank +50.00, 2510 −30.00; the document's `amount_paid` carries
the same 20.00 slice; the void reverses the whole entry set. The documented
allocation caps + eligible statuses + typed 400s are unchanged and were
re-verified live. The unallocate service seam (no HTTP surface rides it
today) now returns the creation-recognized slice — an invariant-level fix
gated by the P48 pytest suite (the release-path entry identity: the payment's
AR/AP recognition must equal its allocations' base total).

## P87 Addendum — the membership-management endpoints (2026-12-04, session 193/194)

**The P87 sprint is an API-surface change: six new endpoints** — the
register's own first item (the invite/revoke product feature), and the
first REAL consumers of the P85 membership-cache invalidation seam
(`common/membership_cache.py`): every membership mutation now carries
`invalidate()` — the B-9 window (a revoked member keeping access up to
the 300s cache TTL) closes AT the revoke site.

### Endpoints added to this guide's coverage (P87)

| Endpoint | Contract |
|:---|:---|
| `GET /api/v1/{org_id}/members/` | The org's membership roster — accepted members first, then pending, by email; the `{results, count}` envelope; each row: `id`, `user_email`, `user_full_name`, the nested `role` object, `is_default`, `invited_at`, `invited_by`, `accepted_at`, `is_active` (False while the invitation is pending), `created_at`. Any accepted member may list. |
| `POST /api/v1/{org_id}/members/` | **Invite** — body `{"email": "...", "role_id": "..."}`; the registered-email path creates a PENDING membership (`accepted_at: null`, `invited_by` recorded); the unregistered-email path (the P89 dispatch) creates an email-token invitation. Typed errors: 404 `user_not_found`, 409 `already_member`/`invitation_already_sent`, 400 `role_not_in_org`; **P96: 400 `role_hierarchy`** — only an Owner may grant the Owner role, and nobody may assign a role above their own rank (audit A09). Requires `can_manage_users`. |
| `PATCH /api/v1/{org_id}/members/{membership_id}/` | **Role change** — body `{"role_id": "..."}`; the same role guards (400 `role_not_in_org`, 400 `last_owner`); **P96: 400 `role_hierarchy`** — nobody changes a member who outranks them, nobody assigns above their own rank, only an Owner touches the Owner role (audit A09). Requires `can_manage_users`. |
| `DELETE /api/v1/{org_id}/members/{membership_id}/` | **Revoke** (or withdraw a pending invitation) — 204; the last accepted Owner cannot be revoked (400 `last_owner`); **P96: 400 `role_hierarchy`** — nobody revokes a member who outranks them, only an Owner revokes an Owner (audit A09); the membership's cache key dies at the revoke site (the B-9 closer). Requires `can_manage_users`. |
| `GET /api/v1/auth/invitations/` | MY pending invitations (`accepted_at IS NULL`, the caller's own rows only) — `[{id, org: {id, name, legal_name}, role: {id, name}, invited_at, invited_by}]` in the `{results, count}` envelope. NON-org-scoped by the verified constraint: a pending member cannot reach org-scoped routes. |
| `POST /api/v1/auth/invitations/{membership_id}/accept/` | The invited member accepts their own invitation — 200 with the membership echo; idempotent (an already-accepted membership returns 200 as-is); another user's invitation → 404 (the lookup is scoped to the caller). |

### The contract notes

1. **The accept surface is non-org-scoped** (a design constraint verified
   live): org-scoped routes require ACCEPTED membership (the tenant
   middleware's `verify_membership` gate filters `accepted_at`), so a
   PENDING member can never reach an org-scoped URL — accept lives on
   `/api/v1/auth/invitations/`, and after accepting, the same user
   passes the org-scoped gate.
2. **The permission gate is `can_manage_users`** — the Role model's own
   flag, consumed for the first time by the new `CanManageUsers` DRF
   permission class (the Owner role carries it; a plain member gets 403
   on invite/patch/delete).
3. **The last-Owner guard**: revoking or re-rolling the LAST accepted
   Owner of an org is a typed 400 (`last_owner`) — an org can never
   strand itself ownerless.
4. **The round-trip** (pinned by the P87 endpoint batch,
   `tests/core/test_membership_endpoints_p87.py`): invite → the invitee
   lists their pending invitation → accept → `verify_membership` is
   True → the org-scoped gate admits them → revoke → the next
   membership lookup is the DB's truth (False).

### The CLI journey (curl)

```bash
# 1. invite an existing user as a member
curl -s -X POST http://localhost:8000/api/v1/$ORG_ID/members/ \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"email": "newmember@example.com", "role_id": "'"$ROLE_ID"'"}'
# → 201 {id, user_email, accepted_at: null, is_active: false, ...}

# 2. the invitee (their OWN token) accepts
curl -s -X POST http://localhost:8000/api/v1/auth/invitations/$MEMBERSHIP_ID/accept/ \
  -H "Authorization: Bearer $INVITEE_TOKEN"
# → 200 {message: "Invitation accepted", membership: {...}}

# 3. an admin revokes (the B-9 closer — the cached True dies here)
curl -s -X DELETE http://localhost:8000/api/v1/$ORG_ID/members/$MEMBERSHIP_ID/ \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# → 204; the next org-scoped call by the revoked user is denied
```

**The P87 finding that rode along** (verified live, fixed in the same
sprint): the `UserOrganisation.is_active` property carried a doubled
`@property` decorator — any read raised `TypeError`. Zero consumers
existed pre-P87 (dead code); the new MembershipSerializer consumes the
fixed property.

## P88 Addendum — the roles list endpoint + the members-management UI (2026-12-04, session 195/196)

**The P88 sprint is an API-surface change (one new endpoint) + the P87
surface's first frontend consumers.** The new endpoint feeds the
members UI's role dropdowns; the UI closes the loop the P87 endpoints
opened (the invite/revoke product feature is finally reachable by a
human through the web app, not just curl).

### Endpoint added to this guide's coverage (P88)

| Endpoint | Contract |
|:---|:---|
| `GET /api/v1/{org_id}/roles/` | The merged role list — the org's OWN roles PLUS the system roles (`org_id IS NULL`), ordered by name, the `{results, count}` envelope; each row is the full `RoleSerializer` shape (`id`, `name`, `description`, the eleven `can_*` permission flags, `is_system`, timestamps). Readable by ANY accepted member (the roster posture — visibility is not admin-gated; the management gating stays on the mutations). The scoping mirrors the P87 invite guard: `org=org OR org__isnull=True`. |

### The frontend surfaces that consume the P87+P88 APIs (the web app)

1. **Settings → Members card** (`/settings`): the roster table (email,
   name, role, Active/Pending state); the invite form (email + the role
   dropdown fed by `GET .../roles/`, the typed backend errors surfaced
   inline — `user_not_found` / `already_member` / `role_not_in_org` /
   `last_owner`); the per-row role-change dialog; the revoke/withdraw
   confirm. Every management control is gated on `can_manage_users`
   (the same flag the backend's `CanManageUsers` class consumes).
2. **Dashboard → Pending invitations card**: the invited member's
   accept surface (a PENDING member cannot reach org-scoped routes, so
   their invitation arrives on the dashboard); accepting refreshes the
   org list — the new org appears in the switcher without a reload.

### The CLI journey (curl) — the roles list

```bash
# the merged role list (any accepted member's token)
curl -s http://localhost:8000/api/v1/$ORG_ID/roles/   -H "Authorization: Bearer $TOKEN"
# → {"results": [{id, name: "Owner", can_manage_users: true, ...},
#                {id, name: "Viewer", is_system: true, ...}], "count": 2}
```

**The P88 live find that rode along** (verified live, fixed in the same
sprint): the tenant middleware set its `_current_org_id` contextvar and
never reset it — the value leaked past the request into the executing
context, and `TenantModel.save()` auto-fills `org_id` from it, so a
tenant row saved with org unset after ANY org-scoped request inherited
the PREVIOUS request's org (a cross-tenant corruption vector, first
observed as this sprint's system-role FK violation). Fixed with the
token/finally contextvar reset; pinned RED-first by
`tests/middleware/test_tenant_context_leak_p88.py`.


## P89 Addendum — the email-token invitations for unregistered users (2026-12-04, session 197/198)

**The P89 sprint is an API-surface change** (the invite dispatch's
contract replacement + two new surfaces). The P87 invite model's
documented boundary is closed: inviting an email that has NO LedgerSG
account no longer returns the typed `user_not_found` rejection — it
creates a single-use, email-delivered invitation instead.

### Endpoints added / changed in this guide's coverage (P89)

| Endpoint | Contract |
|:---|:---|
| `POST /api/v1/{org_id}/members/` (CHANGED) | The dispatch: an EXISTING user's email invites the P87 membership path byte-identical (the pending-membership 201, unchanged); an UNREGISTERED email creates the email-token invitation — `201 {kind: "email_invitation", email, role: {…}, invited_by, invited_at, expires_at}` (the raw token is NEVER in any response: it is delivered by email only). New typed errors: `invitation_already_sent` (409, a duplicate outstanding invitation). `user_not_found` is retired by design. |
| `GET /api/v1/{org_id}/members/` (ADDITIVE) | The roster envelope gains `pending_invitations`: the org's outstanding email-token invitations (`{id, email, role: {…}, invited_at, invited_by, expires_at}`) — additive; `count` still counts memberships. |
| `DELETE /api/v1/{org_id}/members/invitations/{id}/` (NEW) | Withdraw an outstanding email invitation (`can_manage_users`-gated; 204). A claimed or already-withdrawn invitation is a typed 404. The delivered link stops working immediately. |
| `POST /api/v1/auth/email-invitations/claim/` (NEW) | The recipient claims their invitation: `{"token": "…"}` (the token from the delivered email). The claim requires BOTH the token AND the authenticated user's email matching the invitation's email (the identity binding — a leaked link cannot be claimed into a different account). Creates the ACCEPTED membership (the token IS the acceptance proof); `200 {message, membership: {org, role, accepted_at}}`. Typed errors: `invitation_not_found` (404) / `invitation_revoked` / `invitation_expired` (400) / `invitation_already_claimed` (409) / `email_mismatch` (403) / `email_not_verified` (400, P154 — the claimer's account email must be verified first: `POST /auth/verify-email/` then the emailed link, then claim; the invitation is NOT consumed by the refusal). |

### The contract notes (P89)

- The claim surface lives on the AUTH namespace (`/api/v1/auth/...`) by
  the P87 constraint: the claimer has no accepted membership yet, so an
  org-scoped URL is unreachable for them.
- The invitation email (console backend in dev; production wires real
  SMTP per DEPLOYMENT.md) carries the single-use link
  `{INVITATION_WEB_URL}/register?email=…&token=…` with a 7-day expiry.
- One outstanding invitation per `(org, email)` — after a claim or a
  withdraw, a fresh invitation may be sent.
- The web surfaces: the Settings Members card renders the outstanding
  invitations as **Emailed** rows (with the withdraw affordance); the
  register page (`/register?email=…&token=…`) performs the claim after
  the account is created.

### The CLI journey (curl) — the email-token invitation

```bash
# 1. invite an UNREGISTERED email (the dispatch)
curl -s -X POST http://localhost:8000/api/v1/$ORG_ID/members/ \
  -H "Authorization: Bearer $ADMIN_TOKEN" -H "Content-Type: application/json" \
  -d '{"email": "new.colleague@example.com", "role_id": "$VIEWER_ROLE_ID"}'
# → 201 {"kind": "email_invitation", "email": "new.colleague@example.com",
#         "role": {...}, "expires_at": "2026-12-11T..."}   ← NO token here

# (the email with the single-use link lands in new.colleague@example.com's inbox)

# 2. the recipient registers via the web link (or any registration), then claims
curl -s -X POST http://localhost:8000/api/v1/auth/email-invitations/claim/ \
  -H "Authorization: Bearer $RECIPIENT_TOKEN" -H "Content-Type: application/json" \
  -d '{"token": "the-token-from-the-email"}'
# → 200 {message, membership: {org, role, accepted_at}}

# 3. an admin withdraws the outstanding invitation (before it is claimed)
curl -s -X DELETE http://localhost:8000/api/v1/$ORG_ID/members/invitations/$INVITATION_ID/ \
  -H "Authorization: Bearer $ADMIN_TOKEN"
# → 204; the delivered link stops working
```

## P90 Addendum — no API-surface change; the e2e row-scoping hardening sprint (2026-12-04, session 199/200)

**The P90 sprint is NOT an API-surface change** (the honest statement —
the sprint's four finds were all in the test/scaffold/docs trees; no
endpoint, serializer, schema, or env-knob moved; the corpus manifest
does not move either: 1405 · 845 · 63 = 15+48 · badge 2313). What the
sprint DID change touches this guide's consumers in exactly one place:
the e2e spec family's row-locating discipline, now a documented
convention for any agent writing new specs against this API.

### The contract note (P90) — row-scoped assertions for list-shaped responses

The roster (`GET /api/v1/{org_id}/members/`) renders one row per
membership PLUS one row per pending invitation; any spec that asserts
on "the row for my test's entity" must scope the locator to the row
carrying that entity's own identity — never a bare table-wide
single-match (`getByText(/…/)` collides under strict mode the moment a
leftover row exists), never `.first()` (suppression, not resolution),
and never a first-element API-side grab (`find((i) => i.id)` — the
P89 session's own order-dependent full-run failure: with any other
pending invitation present, the spec withdrew the WRONG invitation).
The pattern:

```
# scope the row by the entity's own field (the serializer exposes it —
# pending_invitations[] carries email, id, role, expires_at, …):
const row = table.getByRole("row", { name: new RegExp(escapedEmail, "i") });
await expect(row.getByText(/no account yet/i)).toBeVisible();
# and key API-side finds by the same field:
const id = body.pending_invitations.find((i) => i.email === myEmail)?.id;
```

Reproduced deterministically at P90 with a seeded decoy invitation
(the strict-mode `resolved to 2 elements` failure), fixed GREEN with
the decoy still present — the P74/P47 run-stability doctrine, made
structural.

## P94 Addendum — no API-surface change; the contained stack completed (2026-12-04, session 207/208)

**The P94 sprint is NOT an API-surface change** (the honest statement —
no endpoint, serializer, response byte, or env knob moved). What the
sprint improved is the CONTAINER PATH to this guide's API:

1. **The serving pair completed**: the beat scheduler joins the
   contained stack (worker + beat — the documented deployment shape;
   the DatabaseScheduler inherited from `CELERY_BEAT_SCHEDULER`). The
   API's endpoints are unchanged; the queue's scheduling now actually
   runs inside the container path.
2. **The agent loop gains two commands**: `reinit` (the down -v
   re-provision footgun made deliberate) and `db [database]` (psql
   into ledgersg_db — inspect the data behind any endpoint in this
   guide directly).
3. **The smoke credentials are env-overridable**:
   `SMOKE_EMAIL`/`SMOKE_PASSWORD` override the canonical demo
   credentials for a seeded container substrate — the login journey in
   this guide works unchanged, whichever credentials the container was
   seeded with.
4. **The base URL note stands**: the container path publishes :8000
   exactly like the native dev path — no port or prefix translation is
   needed.

## P93 Addendum — no API-surface change; the contained Docker backend stack (2026-12-04, session 205/206)

**The P93 sprint is NOT an API-surface change** (the honest statement —
no endpoint, serializer, response byte, or env knob moved). What the
sprint built is the CONTAINER PATH to this guide's API:

1. **The contained backend stack** (`apps/backend/docker-compose.yml` +
   the v2.0.0 `backend_api_service_docker.sh`): PostgreSQL (BOTH dev
   databases), Redis, the API and celery in one `up`. The API serves
   the SAME endpoints at the SAME paths on the published :8000 — every
   journey in this guide works unchanged against
   `http://127.0.0.1:8000/api/v1/` once the stack is up.
2. **The verification loop for agents**:
   `./backend_api_service_docker.sh up` → `health` (exit 0/1/2) →
   `smoke` (health + the demo-credential login roundtrip) → then this
   guide's curls as-is.
3. **The base URL note**: the container path publishes :8000 exactly
   like the native dev path — no port or prefix translation is needed;
   the `E2E_API_URL`/`NEXT_PUBLIC_API_URL` knobs are untouched.

## P92 Addendum — no API-surface change; the stale-brief archive sprint (2026-12-04, session 203/204)

**The P92 sprint is NOT an API-surface change** (the honest statement —
no endpoint, serializer, response byte, or env knob moved). What the
sprint repaired is the NAVIGATION truth this guide's readers depend on:

1. **The repo-root brief family is archived.** `AGENT_BRIEF.md`,
   `ACCOMPLISHMENTS.md`, `apps/backend/BACKEND_STATUS.md` and
   `AGENT_BRIEF_UPDATE_PLAN.md` now carry dated ARCHIVED banners
   pointing at the live surfaces (CLAUDE.md, the README status table,
   `scripts/status_manifest.json`). Their March-2026 numbers ("321
   tests", "94 API endpoints", "714+ tests") are historical — the live
   corpus is backend 1413 · web 845 · e2e 63 (badge 2321), pinned by
   the corpus gate and the NEW brief gate
   (`tests/security/test_no_misleading_briefs_p92.py`).
2. **The README Documentation Map + the PAD directory tree annotate the
   brief family** as historical snapshots, so an agent or stakeholder
   following the README's navigation can no longer land on stale
   numbers believing them current.
3. **The API journeys in this guide are unchanged byte-for-byte** —
   the archive touches no endpoint, no request shape, no env knob.

## P91 Addendum — no API-surface change; the schema-version ladder repair (2026-12-04, session 201/202)

**The P91 sprint is NOT an API-surface change** (the honest statement —
no endpoint, serializer, response byte, or env knob moved). What the
sprint repaired is the SCHEMA-VERSION truth the API's own deployment
path depends on:

1. **The schema file's header now says v1.2.5** — the P89 §20 block had
   stamped the changelog + banner v1.2.5 but left the header box (and
   the P65 version-gate pin) at v1.2.4. The version-gate test now
   DERIVES the expected header version from the changelog, so a schema
   sprint that moves one surface without the others fails the suite.
   **No SQL bytes changed** — a host that loaded the schema before P91
   carries the identical database.
2. **DEPLOYMENT §13's upgrade ladder gained the `v1.2.4 → apply §20
   (v1.2.5)` row** — the step a production host needs to create
   `core.email_invitation` before the members POST dispatch can take
   the email-token path. If you administer a deployment: after
   `git pull`, follow §13 verbatim — the ladder now reaches the current
   schema version.
3. **The schema-count verification numbers are pinned by a standing
   gate** (`tests/security/test_no_schema_doc_drift_p91.py`) to the
   live values: 31 objects (30 product tables + 1 view) / 103 policies
   on a fresh v1.2.5 load. If YOUR host's counts differ, the load hit
   the wrong database or a stale schema — re-run the §4 load.

The CLI journeys in this guide are unchanged byte-for-byte; the corpus
manifest moved (backend 1405 → 1409, badge 2313 → 2317 — the new
gate's own tests), which does not affect any documented request or
response shape.

## P86 Addendum — no API-surface change; the BCRS-UI sprint (2026-12-03, session 191/192)

**The P86 sprint closed audit report 2's F-12 — a frontend-side sprint. No
endpoint, serializer, or response byte changed.** What the sprint delivered:

1. **The BCRS per-line toggle** (`invoice-line-row.tsx`): the UI affordance
   for the flag this guide's own CLI flag (`-bcrs` / `is_bcrs_deposit`)
   already sets. An accessible checkbox per invoice line; checking it marks
   the line as a construction-security deposit and drives the GST engine's
   existing statutory exemption in the live preview. The API contract is
   UNCHANGED — the form now simply sends `is_bcrs_deposit: true` on the
   lines the user marked (previously only API clients could).
2. **The repo hygiene safe subset**: `docker/`'s 13 zero-referenced
   HuggingFace dockerfile variants pruned; the 112 per-session capture
   scripts consolidated into one canonical arg-driven pair.

**The API-consumer path**: nothing observable changed at any endpoint. The
CLI examples in this guide remain byte-accurate. The e2e lane moves
53 → 56 (+ the BCRS toggle specs, backend-gated); the web unit suite
795 → 799.

## P85 Addendum — no API-surface change; the membership-cache sprint (2026-12-03, session 189/190)

**The P85 sprint closed audit report 2's F-07 cache seam — a
middleware-internals + docs-truth sprint. No endpoint, serializer, or
response byte changed.** What the sprint delivered:

1. **The membership-cache seam**
   (`common/membership_cache.py`): the tenant-context middleware's
   inline membership cache (POSITIVE lookups, 300s TTL, no
   invalidation — the registered B-9 revocation window) is now a
   typed library with the invalidation surfaces: `invalidate(user,
   org)` for a single revoke, `invalidate_user(user)` for a user-wide
   sweep, `invalidate_org(org)` for an org-wide sweep. The middleware
   delegates; the org-creation service carries the seam. Future
   membership-management endpoints (invite accept / revoke / role
   change) call the trio — the revocation window closes by
   construction.
2. **The claims scoped** (F-07/08/09's doc seams): the README
   multi-tenancy row [RLS defends against app query bugs; the app role
   is trusted], the PAD §5 JWT invariant [no persistent token storage;
   refresh never handled by JS], the classifier rationale.

**The API-consumer path**: nothing observable changed at any endpoint.
The 403 `unauthorized_org_access` shape, the auth flow, and every
response byte are unchanged; the only behavioral difference is the
revocation window (internal). The backend suite moves 1328 → 1333
(+5 the seam's own contract); the web suite 795/795 unchanged.

## P84 Addendum — no API-surface change; the corpus-truth sprint (2026-12-03, session 187/188)

**The P84 sprint closed audit report 2's F-06 (systemic documentation
drift) — a docs-truth + test-stability sprint. No endpoint, serializer,
middleware, or response byte changed.** What the sprint delivered:

1. **The standing corpus-truth gate**
   (`tests/security/test_no_status_corpus_drift_p84.py`, 4 tests): every
   CURRENT-status surface in the governing docs (the README test-suite
   intro, backend row, expected-output comment and badge; the CLAUDE
   frontend row; the PAD Test Coverage row; DEPLOYMENT §7's comment) is
   PINNED to `scripts/status_manifest.json` (backend 1328 · web 795 ·
   e2e 53 = 15 always + 38 gated · badge 2176) — a future suite-count
   change without a manifest bump now FAILS the suite. The historical
   changelog lines carry their era's numbers verbatim by doctrine.
2. **The date-line test-stability fix** (found live by the fresh-session
   baseline re-run): the P83 overdue-sweep test's fixtures used
   `date.today()` (server-local, UTC+8) while the sweep filters
   `timezone.now().date()` (UTC) — between 16:00 UTC and midnight UTC
   the two disagree, so the test's truth depended on the wall-clock
   hour. Every fixture date now derives from the task's own clock
   (`_today()`); the suite is date-line-independent at any hour.

**The API-consumer path**: nothing observable changed at any endpoint.
The backend suite moves 1324 → 1328 (+4 the gate's own); the web suite
795/795 unchanged. The live re-verification this session (the survived
host): login 200 → health 200 → the full gate matrix green.

## P83 Addendum — no API-surface change; the live-e2e-in-CI sprint (2026-12-03, session 185/186)

**The P83 sprint closed audit report 2's F-05 (CI never runs the live e2e
suite) — a CI-workflow and test-infrastructure sprint. No endpoint,
serializer, middleware, or response byte changed.** What the sprint
delivered:

1. **The `e2e-live` CI lane** (`.github/workflows/ci.yml`): the full
   53-spec live suite now gates every push — PG 16 + Redis 7 service
   containers, the SQL-First schema into `ledgersg_dev`, the
   framework-table migrate, the Django backend on `:8000`, the canonical
   bootstrap substrate, `E2E_API_URL` + `--workers=1` — wired into the
   `ci-summary` needs so the lane gates the pipeline's overall status.
   The no-backend subset job stays the fast lane. Guarded by
   `scripts/p83-probe-ci-live-e2e.py` (9/9, the p63/p72f3 REAL-YAML-walk
   idiom).
2. **The overdue-sweep unit batch** (`tests/peppol/test_overdue_sweep_p83.py`,
   4 tests): `mark_overdue_documents_task`'s own contract — a past-due
   APPROVED document flips to OVERDUE, a future-dated one stays APPROVED,
   a DRAFT is untouched, the sweep iterates every org, the return shape
   is `{"marked": n}`. The task existed since P81 (the F-10 closure) but
   had zero direct tests.
3. **The claim-precision doc register**: the security badge scoped to
   the closed findings register, the WCAG bullet AA, the Quick Start's
   host-agnostic verification, the roadmap E2E/CI-CD items checked off,
   the CLAUDE.md status-table + Latest-Milestone drift corrected.

**The API-consumer path**: nothing observable changed at any endpoint.
The backend suite moves 1320 → 1324 (+4); the web suite 795/795
unchanged. The live re-verification this session (the fully-rebuilt
host): login 200 → health 200 → the full gate matrix green.

## P82 Addendum — the FX posting basis made truthful (2026-12-03, session 182)

**The P82 sprint closed audit report 2's F-04 (foreign-currency
documents posting unconverted). No REST endpoint, serializer, or
middleware byte changed.** What changed at the money seams:

1. **Rate resolution**: `core.exchange_rate` now has its first service
   consumer. A foreign-currency document posted without a resolvable
   rate for its document date raises a typed **400** naming the
   currency and date (`No exchange rate found for EUR on or before
   2026-12-01 — seed a rate row (core.exchange_rate) for this
   organisation...`). Seed rates per org via the
   `core.exchange_rate` table (`1 foreign unit = X SGD`, the
   at-or-before resolution per the IRAS consistent-source doctrine).
2. **The posting basis**: an approved foreign-currency document now
   stamps its `exchange_rate` + `base_*` totals (document and line
   level) and posts journal lines carrying
   `currency/exchange_rate/base_debit/base_credit` — the trial
   balance no longer mixes currencies (entries balance in both
   dimensions).
3. **Realized FX on settlement**: allocating a foreign-currency
   payment against a posted foreign-currency invoice recognizes the
   rate difference into `payment.fx_gain_loss` and posts it to the
   seeded FX accounts (7500 Foreign Exchange Gain / 8100 Foreign
   Exchange Loss). The cash leg settles at the payment's rate (the
   bank's actual rate); the AR/AP leg settles at the invoice's booked
   rate. SGD flows are byte-identical to before.

**The API-consumer path**: request/response shapes are unchanged; the
new 400 (missing rate) is the only new observable behaviour, and only
for foreign-currency postings without a seeded rate. The backend suite
moves 1306 → 1320 (+14); the web suite 795/795 unchanged.

## P81 Addendum — the Peppol transmission contract made truthful (2026-12-03, session 181)

**The P81 sprint (the execution vehicle for the two external audit
reports) changed the InvoiceNow transmission behavior — no REST
endpoint, serializer, or middleware byte changed.** What changed at
the Peppol seam:

1. **The Storecove payload is the real DocumentSubmission contract**
   (the pre-P81 payload was an invented shape that would have 400/422'd
   at the AP): `document.documentType` (type-aware — a credit note is
   declared `CreditNote`), `document.rawDocumentData.document` (the UBL
   XML, base64-encoded), the mandatory `legalEntityId` (from the new
   per-org `gst.organisation_peppol_settings.access_point_legal_entity_id`
   column), `routing.eIdentifiers` (the scheme parsed from the full
   peppol participant id, not hardcoded), and the retry-safe
   `idempotencyGuid` (a Celery retry resubmits the same guid — the AP
   returns 422 duplicate instead of double-delivering).
2. **The transmission lifecycle is truthful**: an AP 201 acceptance
   writes the log **TRANSMITTING** (not DELIVERED — the pre-P81
   premature-DELIVERED); DELIVERED is reachable only through a
   confirmed delivery-status check. The status poll is dispatched +60s
   after every acceptance and swept every 15 minutes by the seeded
   housekeeping beat task (`scripts/seed_beat_tasks.py` — run once
   after bootstrap; idempotent).
3. **The auth probe is honest**: a 404 at the AP endpoint is no longer
   reported as "authenticated" (a misconfigured base URL is now visible).
4. **The document state machine's OVERDUE branch has a producer** (the
   daily seeded sweep; previously unreachable — computed only at the
   dashboard layer).

**The API-consumer path**: the REST surface (endpoints, request/response
shapes, auth, pagination) is byte-identical — the backend suite moves
1286 → 1302 (+16, the P81 gates); the web suite 795/795 unchanged; the
mypy ratchet holds.

## P80 Addendum — no API-surface change; the canonical-marker-backfill sprint (2026-12-03, session 179)

**The P80 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is on the tooling/docs side: (1) the
substrate-reset gate (`scripts/reset_substrate.py`) now find-or-creates
the three canonical e2e marker contacts before counting them — the
markers' own doctrine — so the `RESET OK` line prints the documented
`4 contact(s)` deterministically on EVERY host state (pre-P80, a host
that never ran e2e printed `3 contact(s)` against the line's own
documented contract); the e2e specs' `beforeAll` reuses the rows
unchanged; (2) the sandbox-setup runbook skill file
(`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`) + its
standing truth gate
(`apps/backend/tests/security/test_sandbox_runbook_truth_p80.py`)
joined the corpus. The API-consumer path is byte-identical: the backend
suite moves 1281 → 1286 (+5 the gate's own tests); the web suite
795/795 unchanged; the mypy ratchet holds at 822/823.

**The live re-validation this session (the fully-wiped, rebuilt host):**
`POST /api/v1/auth/login/` → 200 after the substrate bootstrap; e2e:full
53/53; the deterministic RESET OK line (12 documents · 0 payments · 0
bank transactions · 1 bank account(s) · 4 contact(s) · probe set 0/0 ·
audit orphan(s) 0 · aged 1417.00) proven on BOTH host states (pre-e2e
and post-e2e); rls_smoke 13/13 as `ledgersg_app`.

## P79 Addendum — no API-surface change; the dead-test-runner sprint (2026-12-02, session 177)

**The P79 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is entirely on the TEST-INFRASTRUCTURE
side: the scaffold-era `common/test_runner.py` `SchemaTestRunner` (zero
live consumers, broken by construction — the DuplicateDatabase destroy
prompt on any real `manage.py test` run, executed RED with an `EOFError`
exit 1) plus its `TEST_RUNNER` wiring in `config/settings/testing.py`
and its "Alternative" documentation block in `AGENTS.md` were deleted,
and a standing gate (`tests/security/test_no_dead_test_runner_p79.py`)
pins the closure. The API-consumer path is byte-identical: pytest
remains the single test runner; the backend suite moves 1279 → 1281
(+2 the gate's own tests); the web suite 795/795 unchanged; the mypy
ratchet shrinks 823 → 822/823 (the deleted runner carried 1 error).

**The live re-validation this session (the rebuilt host, the stack
up):** `POST /api/v1/auth/login/` → 200 with the token pair after the
substrate bootstrap; the substrate reset to canonical
(`RESET OK — canonical 12 documents · 0 payments · 0 bank transactions
· 1 bank account(s) · 4 contact(s) · probe set 0 users / 0 orgs ·
audit orphan(s) 0 · aged 1417.00`); the full e2e matrix 53/53 from
that reset; rls_smoke 13/13 as `ledgersg_app`.

## P78 Addendum — no API-surface change; the audit-orphan sprint (2026-12-02, session 176)

**The P78 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is entirely on the SUBSTRATE-TOOLING
side: the demo substrate's GC now SWEEPS the audit trail's
trigger-written orphan rows (every `audit.event_log` row referencing a
dead organisation — the GC's own DELETE records escaped every
collection until now; measured standing pile: 4000 rows = 72% of the
table), the reset gate ASSERTS zero audit orphans, and the RESET OK
line gained the `audit orphan(s) 0` segment. The audit TRAIL itself
(the API surface this guide documents for audit reads) is unchanged:
the append-only design, the trigger-written rows, and the 5-year IRAS
retention contract all stand; the sweep removes only rows whose org no
longer exists (scratch-universe residue, not history). Zero backend
source files + zero web source files + zero e2e spec files in the diff
— the backend suite 1279P/0S unchanged ×2 and the web suite 795/795
unchanged ×2 (the inertness proofs).

**The live re-validation this session (the survived host, the stack
up):** `POST /api/v1/auth/login/` → 200 with the token pair,
`GET /api/v1/auth/organisations/` → count 1, and the substrate reset
to canonical through the REMEDIATED reset (the output contract with
the new segment: `RESET OK — canonical 12 documents · 0 payments · 0
bank transactions · 1 bank account(s) · 4 contact(s) · probe set 0
users / 0 orgs · audit orphan(s) 0 · aged 1417.00`) and the standing
surfaces re-verified through the full e2e matrix (53/53 from the
remediated reset).

## P77 Addendum — no API-surface change; the canonical-profile sprint (2026-12-02, session 174)

**The P77 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is entirely on the
SUBSTRATE-TOOLING side: the demo substrate's reset now RESTORES the
canonical contact's documented "truthful profile" (the bootstrap's
P50 mint: uen 519234567K · gst_reg_number M9123456X · peppol_id
0195:519234567K · email billing@demotrading.example.sg · blank
phone/address/postal) and the reset gate ASSERTS it (a VERIFY FAIL
names the drifted fields). The p11 e2e helper's unconditional PATCH
of its own round-trip vector over the same row stays BY DESIGN (the
edit-dialog prefill surface under test — see the P50 Addendum's
Peppol-id history for the payload contract); pre-P77 the reset left
p11's values standing on the canonical row while RESET OK printed
(executed RED). Zero backend source files + zero web source files +
zero e2e spec files in the diff — the backend suite 1279P/0S unchanged
×2 and the web suite 795/795 unchanged ×2 (the inertness proofs).

**The live re-validation this session (the full-recycle fresh host,
the stack up):** `POST /api/v1/auth/login/` → 200 with the token pair,
`GET /api/v1/auth/organisations/` → count 1, and — the P77 surface —
`GET /api/v1/{org_id}/invoicing/contacts/` carries the canonical set
with "Demo Trading Pte Ltd" at the bootstrap's documented profile;
the p11-mutate → reset-restore round trip is psql-verified through
the same public PATCH contract this guide documents (`PATCH
/api/v1/{org_id}/invoicing/contacts/{contact_id}/` — the documented
Peppol 0195:UEN scheme on both the bootstrap's and the spec's valid
vectors). The substrate was reset to canonical through the REMEDIATED
reset (the output contract unchanged in shape: `RESET OK — canonical
12 documents · 0 payments · 0 bank transactions · 1 bank account(s) ·
4 contact(s) · probe set 0 users / 0 orgs · aged 1417.00` — now with
the canonical profile restored and asserted behind it) and the
standing surfaces re-verified through the full e2e matrix (53/53 from
the remediated reset).

## P76 Addendum — no API-surface change; the e2e mint-convention sprint (2026-12-01, session 172)

**The P76 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is entirely on the
E2E-SPEC + SUBSTRATE-TOOLING side: the p10 e2e spec's self-serve
register mint moved to the probe convention domain
(e2e-p10-<stamp>@ledgersg.example.sg — every e2e:full run's scratch
universe is now GC-collectable by construction; the register endpoint
itself is unchanged: `EmailField` + uniqueness, no domain
restriction), the GC gained the `e2e-p10-`-prefix + `@ledgersg.sg`
pair as its THIRD criterion (the four accumulated pre-P76 universes
collected this session), and the canonical CONTACT world is now
asserted (the compactor collects stray "E2E"-prefixed contacts
nothing references; the reset gate asserts the canonical set of four).
Zero backend source files + zero web source files in the diff (the
one web-tree diff is the e2e SPEC file's mint address) — the backend
suite 1279P/0S unchanged ×2 and the web suite 795/795 unchanged ×2
(the inertness proofs).

**The live re-validation this session (the re-built host, the stack
up):** `POST /api/v1/auth/login/` → 200 with the token pair,
`GET /api/v1/auth/organisations/` → count 1, and — the P76 surface —
`GET /api/v1/{org_id}/invoicing/contacts/` carries exactly the
canonical four (the bootstrap's "Demo Trading Pte Ltd" + the three e2e
marker contacts; a stray "E2E-STRAY" minted for the RED proof was
collected by the remediated reset). The substrate was reset to
canonical through the REMEDIATED reset (the new output contract:
`RESET OK — 12 documents · 0 payments · 0 bank transactions · 1 bank
account(s) · 4 contact(s) · probe set 0 users / 0 orgs · aged
1417.00`) and the standing surfaces re-verified through the full e2e
matrix (53/53 from the remediated reset) + the p46/p47/p48/p53/p54/p55
probes.

## P75 Addendum — no API-surface change; the scratch-substrate completeness sprint (2026-12-01, session 170)

**The P75 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is entirely on the
SUBSTRATE-TOOLING side (`scripts/` only): the rls_smoke's mint moved
to the probe convention domain (@ledgersg.example.sg — its scratch
universe is now GC-collectable; the pre-P75 @example.com universes are
collected by the GC's new prefix criterion), the GC's delete order is
explicit (payments → bank accounts → org cascade), the bootstrap's NEW
step 3b mints the canonical "Demo Operating" bank account
(create-or-reuse), and the compactor collects every non-canonical bank
account in the demo org. Zero backend source files + zero web source
files in the diff — the backend suite 1279P/0S unchanged ×2 and the
web suite 795/795 unchanged ×2 (the inertness proofs).

**The live re-validation this session (the full-recycle fresh host):**
`POST /api/v1/auth/login/` → 200 with the token pair,
`GET /api/v1/auth/organisations/` → count 1, and — the P75 surface —
`GET /api/v1/{org_id}/banking/bank-accounts/?is_active=true` carries
the canonical "Demo Operating" account (the p47/p48 probes'
documented dependency; pre-P75 the probes ran on un-reset e2e mints).
The substrate was reset to canonical through the REMEDIATED reset
(the new output contract: `RESET OK — 12 documents · 0 payments · 0
bank transactions · 1 bank account(s) · probe set 0 users / 0 orgs ·
aged 1417.00`) and the standing surfaces re-verified through the full
e2e matrix (53/53 from the remediated reset) + the p46/p47/p48/p53/p55
probes.

## P74 Addendum — no API-surface change; the e2e run-stability sprint (2026-12-01, session 168)

**The P74 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is entirely on the E2E-SPEC +
SUBSTRATE-TOOLING side: the banking statement-import spec's click
scoped to the section-header CTA (the strict-mode locator resolved to
TWO "Import Statement" buttons on an empty-transactions substrate —
the header CTA + the empty-state card's own button; the twin-button UI
is intentional and documented by three unit-test suites) and the
substrate compactor's bank-transaction collection gap closed (the
compactor + the reset gate + the p55 probe's output regex — all
`scripts/`, all dev-tooling). Zero backend source files in the diff —
the backend suite 1279P/0S unchanged (two consecutive runs, the
inertness proof).

**The live re-validation this session (the full-recycle fresh host):**
`POST /api/v1/auth/login/` → 200 with the token pair,
`GET /api/v1/auth/organisations/` → count 1, the documents list → 24
rows post-bootstrap, the aged + trial-balance reports → 200, the
contacts envelope → 3 — the documented contracts. The substrate was
reset to canonical through the REMEDIATED reset (the new output
contract: `RESET OK — 12 documents · 0 payments · 0 bank transactions ·
probe set 0 users / 0 orgs · aged 1417.00`) and the standing surfaces
re-verified through the full e2e matrix (53/53 from the true canonical
reset) + the p53/p55/p46 probes.

## P73 Addendum — no API-surface change; the web dead-surface sprint (2026-12-01, session 166)

**The P73 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is entirely on the WEB ASSET + GATE
side: the five create-next-app scaffold SVGs deleted from
`apps/web/public/` (zero references repo-wide — the static-asset seam no
prior gate walked; the `public/` folder leaves the tree), the NEW
no-dead-public-assets + no-dead-dependencies web standing gates
(`apps/web/src/__tests__/`), and the DEPLOYMENT §9 truth pass. Zero
backend source files in the diff — the backend suite 1279P/0S unchanged
(two consecutive runs, the inertness proof).

**The live re-validation this session (the full-recycle fresh host):**
`POST /api/v1/auth/login/` → 200 with the token pair (byte-identical
envelope), `GET /api/v1/auth/organisations/` → count 1 — the documented
contract. The substrate was reset to canonical (`RESET OK — 12
documents · 0 payments · aged 1417.00`) and the standing surfaces
re-verified through the full e2e matrix (53/53) + the p46 marker-reuse
probe (the journeys reuse their markers across runs).

## P72 Addendum — no API-surface change; the CI-health + dead-manifest deletion sprint (2026-12-01, session 164)

**The P72 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is CI-HEALTH + DELETION: the CI
pipeline's own RED status closed (the e2e job's Playwright-chromium
install step had failed on the drifting `ubuntu-latest` image across
the last three pushes — the runner is now pinned to `ubuntu-24.04` with
one bounded install retry; the security-scan job's `safety check` —
self-defeating: safety 3.8.1 itself requires `filelock<4.0` while its
own DB flags every filelock >=3.20.4 — is replaced by **`pip-audit`** as
the gating auditor, the PyPA auditor over the authoritative PyPI
advisory database), and three never-referenced production pins deleted
from `pyproject.toml` (`pydantic==2.12.5`, `structlog==25.5.0`,
`argon2-cffi==25.1.0` — zero imports, zero settings references, zero
references anywhere in the tracked tree: none of them was ever imported
by any endpoint, serializer, or service) plus the dev-chain close
(`pre-commit` retired — no `.pre-commit-config.yaml` exists; the
`pyyaml==6.0.4` dev pin made explicit for the p63 wiring probe).

Every surface this guide documents is byte-stable through the
remediation (re-validated live this session on the reset canonical
substrate): login 200 → organisations count 1 (Ledger Demo Pte Ltd) →
documents count 12 → aged AR outstanding 1417.0000 → dashboard
outstanding_receivables SGD 1,417.00 → contacts count 4 → payments
count 0 — identical to the P71 addendum's walk.

## P71 Addendum — no API-surface change; the dependency-health + dead-migration-surface deletion sprint (2026-12-01, session 162)

**The P71 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is DEPENDENCY-HEALTH + DELETION: the
pytest advisory PYSEC-2026-1845 (CVE-2026-57845, a local-access
`/tmp/pytest-of-{user}` pattern; CVSS 6.8) closed in-range on the
dev-group pin (`pyproject.toml` `pytest==9.0.2 → 9.0.3`, the patched
release in the same 9.0.x line — the pip-audit walk's first finding,
its RED→GREEN proof pip-audit 2 findings → 0; a devDependency never
shipped in the production image), and the dead migration surface
deleted: `common/migrations/` — the tree's last migrations directory
(its `0001_create_schemas.py` never executed by any documented flow —
this guide's environment bootstraps via `psql -f database_schema.sql`
and the pytest path runs `--no-migrations`; its SQL carried `GRANT
USAGE ... TO PUBLIC` grants the RLS design never makes) plus the
`pre_migrate` signal handler + wiring in `common/apps.py` (the event
never fires — migrations are never run). **No HTTP surface this guide
documents existed through any deleted item** (nothing ever imported or
executed the register — zero references repo-wide, verified live). For
CLI operators nothing changes. One new standing gate pins the
migration surface (the walk
`tests/security/test_no_dead_migrations_p71.py` — no LOCAL app may
ship a `migrations/` directory; no LOCAL app-config may register a
pre/post-migrate handler). This guide's surfaces were re-validated
live this session (the login → organisations → documents list → aged AR
→ dashboard metrics → contacts → payments walk, byte-stable against
the documented contracts).

## P70 Addendum — no API-surface change; the gate-health + dead-settings deletion sprint (2026-12-01, session 160)

**The P70 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is GATE-HEALTH + DELETION: four
zero-reader settings assignments deleted from `config/settings` (the
scaffold-era decimal/financial trio `MONEY_PRECISION` /
`DISPLAY_PRECISION` / `DEFAULT_CURRENCY` — never read by any code, the
live precision handling is the documented `money()` convention and the
per-document currency carried since the P33 currency-truth closure; and
the no-op `MIGRATE` flag in the testing settings — never read by any
code or framework, the real test-path migrations block has always been
the pytest.ini `--no-migrations` addopt), the P69 gate file's over-long
line wrapped to the tests-tree E501 floor (the standing gate repaired,
not suppressed), and the cross-spawn dev-dependency patch bump
(7.0.6 → 7.1.2, the patched release inside eslint's existing semver
range — a devDependency chain with zero production-bundle exposure,
verified via `npm audit --omit=dev` → 0 both before and after). **No
HTTP surface this guide documents existed through any deleted item**
(the settings keys were read by nothing; the dependency bump is
dev-tooling only). For CLI operators nothing changes. One new standing
gate pins the settings tier (the reference walk
`tests/security/test_no_dead_contract_classes_p70_settings.py` — no
non-contract settings key may be zero-referenced). This guide's
surfaces were re-validated live this session (the login → organisations
→ documents list → aged AR → dashboard metrics → contacts → payments
walk, byte-stable against the documented contracts).

## P69 Addendum — no API-surface change; the dead-contract-layer deletion sprint (2026-12-01, session 158)

**The P69 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is DELETION-ONLY — the dead contract
layer the P68 gate never walked: 27 zero-reference defs deleted (12
never-routed DRF serializer classes + the TrialBalanceEntrySerializer
cascade, 4 never-applied permission classes, 4 never-raised exception
classes, 6 dead model members — the abstract `SequenceModel` no concrete
model inherits, `AppUser.get_organisations`, `Role.get_system_roles`,
the `is_locked`/`is_pending`/`gst_filing_periods_per_year` properties,
`InvoiceDocument.generate_sequence` — the flat-service
`AccountService.get_account_by_code`, and the never-read
`get_current_user_id` contextvar getter + its dead store), plus the 28
fully-dead web exported symbols. **None of the deleted serializer
classes was ever routed to a view** (the trial-balance/aged/dashboard
responses this guide documents are built by the live serializers and
the services' dict returns — the deleted wrappers were never in the
HTTP path), and the deleted permission classes were never applied by
any view (the live `permission_classes` wiring is unchanged on every
documented endpoint), so no HTTP surface this guide documents existed
through any deleted item. For CLI operators nothing changes. Two new
standing gates pin the class (the backend contract-seam reference walk
`tests/security/test_no_dead_contract_classes_p69.py` — which also
closes the P68 gate's flat-service-module hole — and the web
symbol-tier walk `src/__tests__/dead-exports.test.ts`). This guide's
surfaces were re-validated live this session (the login → organisations
→ documents list → aged AR → dashboard metrics → contacts → payments
walk, byte-stable against the documented contracts).

## P68 Addendum — no API-surface change; the dead-seam deletion sprint (2026-12-01, session 156)

**The P68 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is DELETION-ONLY — the P0 audit's
L-06 dead-code register closed: 8 zero-reference service-layer methods
(GSTCalculationService.calculate_tax_inclusive_gst +
validate_gst_precision, GSTReturnService.get_f5_json,
TaxCodeService.validate_tax_code_for_invoice + get_current_gst_rate,
the three private TransmissionService _get_*_service helpers), the
test-only `Money` class in common/decimal_utils.py, the never-imported
`py-moneyed==3.0` backend dependency, the never-imported `next-themes`
web dependency, and the never-rendered `match-suggestions.tsx` banking
component. **None of the deleted service methods was ever routed to a
view** (get_f5_json was the P0 L-06 item itself — API-shaped, never
served; the live GST paths speak calculate_line_gst /
calculate_document_gst, the Quick Reference Card pair unchanged), so no
HTTP surface this guide documents existed through them. For CLI
operators nothing changes. Two new standing gates pin the class (the
backend whole-tree reference walk
`tests/security/test_no_dead_service_methods_p68.py` + the web
import-graph reachability walk `src/__tests__/orphan-graph.test.ts`).
This guide's surfaces were re-validated live this session (the login →
organisations → documents list → aged AR → dashboard metrics walk,
byte-stable against the documented contracts).

## P67 Addendum — no API-surface change; the last-dead-skip remediation sprint (2026-12-01, session 154)

**The P67 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is TEST-LAYER ONLY: the suite's last
remaining skip — the registered H-08 send_invoicenow deferral — was a
VACUOUS test (a docstring plus a sole unconditional `pytest.skip`,
zero assertions) whose premise ("send_invoicenow returns fabricated
success until wired to TransmissionService") had been stale since
P5/C-2 wired the real transmission pipeline the same day the deferral
was registered. The test body is now written to this guide's own
documented contract and executes on every run: **the send-invoicenow
queueing behavior (`POST /api/v1/{org_id}/invoicing/documents/{document_id}/send-invoicenow/`
→ the real Celery task queued · the response's `transmission_log_id`
belongs to a real `PeppolTransmissionLog` row at `status: "PENDING"` ·
`"status": "QUEUED"`) is now pinned by an executing test**
(`tests/integration/test_invoice_operations.py::test_invoicenow_queuing`).
For CLI operators nothing changes — the send-invoicenow section of this
guide described the real behavior all along (re-validated live this
session by the probe that preceded the fix).

## P66 Addendum — no API-surface change; the dead-rate-limit-matrix remediation sprint (2026-12-01, session 152)

**The P66 sprint touched no endpoint, request/response contract, auth
flow, or schema.** The remediation is TEST-LAYER ONLY: the four
never-executing tests (the three rate-limit security tests + the
stale-skipped trial-balance contract test — all dead-skipped since
their writing) now run and pass. For CLI operators the behavioral
truth worth recording: **the rate-limit 429 contracts this guide
documents are now pinned by executing tests** — the register 5/hour
(`POST /api/v1/auth/register/` burst past 5 → 429) and the login
10/min-per-IP (`POST /api/v1/auth/login/` burst past 10 → 429) 429s are
proven by `tests/security/test_rate_limiting.py::TestAuthRateLimiting`
wherever the cache backend is live (the sandbox Redis and CI's redis:7
service both run them), and the DRF user-throttle shape
(`throttle_user` counters in the shared cache) is proven by
`TestGlobalThrottling`. One operational note for anyone running the
suite twice inside an hour: the rate-limit counters persist in Redis
with TTL = the window (the register window is 5/hour → 3600s); the
tests isolate themselves by flushing the `*ratelimit*` / `*throttle*`
keys first — a manual double-run without that flush would see the
second run's early requests 429.

**Re-validated live this session (the shallow-recycle host):** the
health endpoint (`{"status": "healthy", "database": "connected",
"version": "1.0.0"}`), the login envelope (`{user, tokens}`), the
429 contract shape (`{"error":{"code": "rate_limit_exceeded", ...}}`
with the Retry-After header — the P10 handler, re-proven by the now-
executing tests). The trial-balance endpoint's `{results, count}`
envelope — the previously-stale-skipped contract test — now executes
on every run.

## P65 Addendum — no API-surface change; the audit-log SECURITY DEFINER writer sprint (2026-12-01, session 150)

**The P65 sprint touched no endpoint, request/response contract, or auth
flow.** The runtime diff is the database layer (the schema v1.2.4 §19
block — `audit.append_event`, a SECURITY DEFINER function with the
org DERIVED from the audited subject, is now the ONLY INSERT path for
`audit.event_log`; the INSERT policy is DROPPED, so direct INSERT by any
non-superuser role is denied — closing the two shapes the §18 scoping
left reachable: the NULL-org noise forgery and the set_config
context-setting bypass, both proven live as `ledgersg_app`), the emission
layer's migration to the `AuditEventLog.emit` helper (the 11 ORM sites
drop their org_id argument; `_emit_auth_audit` sheds the P64 SET LOCAL
machinery — invisible to API consumers), the new standing pytest gate,
and the vitest per-glob coverage-tier bump. Every API surface documented
here is byte-stable; CLI consumers (curl, the scripts) are unaffected.

**Re-validated live this session (the shallow-recycle host, the §4 schema
at v1.2.4 + §19 applied in place):** the health endpoint
(`{"status": "healthy", "database": "connected", "version": "1.0.0"}`),
the login envelope (`{user, tokens}`), and the LOGIN audit row
still lands with its org on the :8001 app-role instance — now through
the definer path (the emission's org is derived from the user's default
membership inside `audit.append_event`). No endpoint reads
`audit.event_log` (verified at P64 and unchanged) — the closure is
DB-layer only.

## P64 Addendum — no API-surface change; the audit-policy scoping sprint (2026-12-01, session 148)

**The P64 sprint touched no endpoint, request/response contract, or auth
flow.** The runtime diff is the database layer (the schema v1.2.3 §18
block — `audit.event_log`'s INSERT policy is now org-scoped, closing the
`WITH CHECK (TRUE)` forgery surface where the runtime role could
fabricate audit rows for ANY org, plus the SELECT policy's NULL branch),
one auth-view internal (the `_emit_auth_audit` helper sets the tenant
context around its LOGIN/LOGOUT insert — invisible to API consumers),
the new standing pytest gate, and the vitest coverage ratchet bump.
Every API surface documented here is byte-stable; CLI consumers (curl,
the scripts) are unaffected.

**Re-validated live this session (the sixth-recycle fresh host, the §4
schema load at v1.2.3):** the health endpoint
(`{"status": "healthy", "database": "connected", "version": "1.0.0"}`),
the login envelope (`{user, tokens}` — the documented response shape),
the organisations LIST envelope (`{results, count}` — the P21/BE-M6
envelope the p11 helper reads), the documents `?type=` filter (the P49
filter key — the envelope is the same LIST shape; `count` reflects the
canonical substrate), the malformed-`date_from` 400, and the
`not-a-uuid` path 404. One behavioral note worth recording: **the
LOGIN/LOGOUT audit rows now actually land in production-shaped runs**
(pre-P64 the ORM's `INSERT ... RETURNING` read was rejected by the
SELECT policy under the `ledgersg_app` role and the emission's
try/except silently swallowed it — proven live this session on the :8001
app-role instance: a login's audit row now carries its org; pre-fix the
same insert never landed).

## P63 Addendum — no API-surface change; the CI-wiring + installer sprint (2026-11-30, session 146)

**The P63 sprint touched no endpoint, request/response contract, or auth
flow.** The runtime diff is one CI workflow step (the `backend-tests` job
now executes the P62 test-DB contract probe after the install step — it
needs no database), the workflow's version comment (1.2.5), the setup
script's one-condition extraction guard (`docs/setup_pg_z.sh` — the
share-side sentinel), the p62 probe's dead-line cleanup, the new wiring
probe (`scripts/p63-probe-gate-wiring.py`), and docs. Every API surface
documented here is byte-stable; CLI consumers (curl, the scripts) are
unaffected. The one consumer-visible truth worth recording: **CI now
executes the test-DB contract probe on every push** — the gate that
guards the `pytest` invocation shape every CLI example in this guide
shells out to actually runs where it matters.

## P62 Addendum — no API-surface change; the test-runner contract sprint (2026-11-30, session 144)

**The P62 sprint touched no endpoint, request/response contract, or auth
flow.** The runtime diff is the test-only settings block
(`config/settings/testing.py` — `DB_NAME` now reads from the environment
only, so the documented dev `apps/backend/.env` can no longer retarget the
suite at the dev database: pre-P62, a bare `pytest` on a `.env`-present
host dropped the dev database and migrated an empty shell — proven by
execution twice), `pytest.ini` (`addopts` now carries the canonical
`--reuse-db --no-migrations` — a bare `pytest` is byte-equivalent to
`make test`; `--create-db` is the fresh-DB path), the new probe
(`scripts/p62-probe-test-db-contract.py`), and docs. Every API surface
documented here is byte-stable; CLI consumers (curl, the scripts) are
unaffected. The one consumer-visible truth worth recording: **every
documented CLI example in this guide that shells out to `pytest` keeps
working unchanged** — the flags the examples pass explicitly are now also
the pytest.ini defaults (harmless duplication), and the suite's target
database is `test_ledgersg_dev` wherever it runs (locally and in CI —
the documented contract, now uniformly true).

## P61 Addendum — no API-surface change; the gate-tooling sprint (2026-11-30, session 142)

**The P61 sprint touched no endpoint, request/response contract, or auth
flow.** The diff is the mypy ratchet's no-mypy false-green fix (a gate
tool), the scripts-tree lint register (the wrap scripts + the two probes),
the `make lint-scripts` class set, and ONE documented `# noqa: N818` line
in `common/exceptions.py` — the DECISION to keep the `LedgerSGException`
name (it is this guide's own vocabulary: every example that catches a
domain error catches `LedgerSGException`; the 18-usage rename would churn
the guide for zero behavioral value). Every API surface documented here
is byte-stable; CLI consumers (curl, the scripts) are unaffected.

## P59 + P60 Addendum — no API-surface change; the CI blind spot + the truth-completion (2026-11-30, sessions 138/140)

**Neither the P59 nor the P60 sprint touched any endpoint, request/
response contract, or auth flow.** P59's changes are test-tree + tooling
(the no-backend `e2e/mobile-nav-ci.spec.ts` — route-mocked auth, not a
backend change; the vitest compiled-CSS companion; `make lint-scripts`;
the E501 line-wraps; the S110 debug-log polish — the fail-closed
postures unchanged, pytest 1199P/5S). P60's are one frontend test-file
line (the unused `@ts-expect-error` deletion), tests-tree line-wrapping,
and docs. Every API surface documented here is byte-stable; CLI
consumers (curl, the scripts) are unaffected. The one consumer-visible
truth worth recording: **the CI e2e set now runs the mobile-nav contract
on every push** (15 no-backend tests; the live `e2e:full` is 53 specs) —
nothing about the API changed, but the regression net is wider.

## P57 Addendum — no API-surface change; the typing gate + the tooling-side cache fix (2026-11-30, session 132)

**The P57 sprint touched no endpoint, no request/response contract, and
no auth flow.** The mypy ratchet gates the backend's own source (the
config/ annotations are signature-only — the runtime re-proven by the
full pytest suite); the compactor's cross-universe cache sweep is
ops-tooling (the invalidation now lands in both dev Redis dbs so the
substrate-reset's mirror contract holds deterministically). Every API
surface documented here is byte-stable; CLI consumers (curl, the
scripts) are unaffected.

## P56 Addendum — no API-surface change; the cold-reload silence is web-client boot mechanics (2026-11-30, session 128)

**The P56 sprint touched no backend application code and no
request/response contract.** The fix (the registered INFO-45-1, closed
eleven sprints after its registration) lives entirely in the web
client: `fetchWithAuth` now PRE-REFRESHES when the `session_hint`
cookie says a session exists but the in-memory access token is gone
(every cold reload — the token is never persisted). The wire sequence
changes from `GET /auth/me/ → 401 → POST /auth/refresh/ → GET /auth/me/
(Bearer)` to `POST /auth/refresh/ → GET /auth/me/ (Bearer)` — the same
endpoints, the same shapes, one fewer round trip, no 401. The
dead-session path keeps exactly one refresh POST (the
`sessionKnownDead` flag), and a failed pre-refresh still fires the
request so the login/register endpoints never bounce a re-login. Every
API surface documented here is byte-stable; CLI consumers (curl, the
scripts) are unaffected — their token flows were always explicit.

## P55 Addendum — no API-surface change; the substrate-reset entry point speaks the ORM, not the API (2026-11-30, session 124)

**The P55 sprint touched no backend application code and no
request/response contract.** The entry point's deliverables (the repo's
first root `Makefile` + `scripts/reset_substrate.py` + the standing
gate `scripts/p55-probe-substrate-reset.js`) are DB-level tooling: the
reset bootstraps Django and speaks the ORM for its verification step,
subprocesses the GC and the compactor (each self-bootstrapping), and —
on the `--full` path only — runs the session-40 bootstrap, which itself
uses only the documented public endpoints this guide covers
(register-or-login, organisations, contacts, documents). Every API
surface documented here is byte-stable. Zero production source files
in the diff.

## P54 Addendum — no API-surface change; the probe-org GC speaks the ORM, not the API (2026-11-30, session 120)

**The P54 sprint touched no backend application code and no
request/response contract.** The probe-org GC sprint's deliverables
(`scripts/gc_probe_orgs.py` + the standing gate
`scripts/p54-probe-probe-org-gc.js`) are DB-level tooling: the GC
bootstraps Django and speaks the ORM (the signature-based collection of
every `@ledgersg.example.sg` mint, their orgs, and everything
org-scoped beneath them, in the FK-safe order the DB's own guards
dictate: memberships → roles → orgs → users, the JEs in two phases for
`chk_reversal_consistency`, the line-immutability trigger bypassed
surgically inside the atomic block and re-armed before commit). Every
API surface this guide documents is byte-stable. Zero production source
files in the diff.

## P53 Addendum — no API-surface change; the compactor speaks the ORM, not the API (2026-11-30, session 116)

**The P53 sprint touched no backend application code and no request/response
contract.** The substrate-compaction sprint's deliverables
(`scripts/compact_demo_substrate.py` + the standing gate
`scripts/p53-probe-substrate-compaction.js`) are DB-level tooling: the
compactor bootstraps Django and speaks the ORM (the FK-safe delete order:
payments → documents → journal entries, the ledger's line-immutability
trigger surgically bypassed inside its atomic block and re-armed before
commit, the dashboard cache invalidated post-delete). Every API surface
this guide documents is byte-stable; the demo-substrate state the CLI
examples see changes only in that the demo book can now be reset to its
canonical story (12 documents / 1417.00 netted outstanding / 0 payments)
on demand. Zero production source files in the diff.

## P52 Addendum — no API-surface change; the guide re-validated live; the additive full-set mode pinned at the tooling seams (2026-11-30, session 112)

**The P52 sprint touched no backend application code and no request/response
contract.** The change: the tooling clients' bounded list requests
(`?limit=200`/`?limit=100` on the documents list) became the additive
FULL-SET mode (no `limit` param — the COMPLETE filtered set, the documented
back-compat shape this guide's pagination contract has carried since P24).
The documents-list endpoints are byte-stable: a request WITH `limit` still
returns the bounded page; a request WITHOUT it still returns the complete
filtered set — the fix only changed which mode the p11 e2e helper, the
demo-substrate bootstrap, and the p47/p48 standing probes request, because
their credited-map picks speak a claim about the COMPLETE state (a bounded
fetch is a guard over a subset of the state — the P51/M1 cumulative-cap
400 returned through the limit on a 210-CN scratch org; the exact-border
101-CN case broke the bootstrap's own recovery contract with exit 1). The
standing gate `scripts/p52-probe-full-set-contract.js` pins both recovery
states (2/2 green); zero production source files in the diff.

## P51 Addendum — no API-surface change; the guide re-validated live; the e2e-helper surfaces pinned (2026-11-30, session 108)

**The P51 sprint touched no backend application code and no request/response
contract.** The changes: the p11 e2e helper's substrate pick and F5-creation
extraction now speak the documented contracts (the invoice pick subtracts
each candidate row's non-VOID credited total — read from the documents
list's own documented row fields via `?type=SALES_CREDIT_NOTE&limit=200`,
grouping `related_document_id` + `status` + `total_incl`; the F5
return-creation id rides the LIST envelope's `results[0]` — the documented
P21/BE-M6 shape `{"message", "count", "results[]"}`, verified live), and the
e2e layer gained run-stability (the banking settle test's row picker pinned
to its own invoice through the invoices list's documented server-side
search; the quotes journey self-stocks its marker substrate when nothing
outstanding remains). Every API endpoint byte-stable; zero production
source files in the diff; the standing gate
`scripts/p51-probe-e2e-helper-contracts.js` runs the REAL p11 spec against
two scratch-org states (2/2 green) and the two-consecutive-run GREEN gate
(48/48 × 2) proves the suite's cross-run contracts.

## P50 Addendum — no API-surface change; the guide re-validated live; the substrate-tooling surfaces the remediated bootstrap consumes, pinned (2026-11-30, session 104)

**The P50 sprint touched no backend application code and no request/response
contract.** The changes: the demo-substrate bootstrap script's guards now
speak the substrate contract on every re-run state (the step-4b guard counts
APPROVED credit notes via `?type=SALES_CREDIT_NOTE&status=APPROVED`; the
step-4a pick is cap-aware over the list rows' own `total_incl` /
`contact_id` / `related_document_id` fields; the CN's contact derives from
the picked invoice's row), two latent payload defects in the script were
fixed (the contact-profile PATCH's Peppol ID — an invalid scheme the
validator has always refused; the F5 return-creation id extraction — the
LIST envelope's `results[0].id`, never a top-level `id`), and the P47
probe's timezone-window flaw was fixed. Every contract below carries
forward unchanged from v3.16.0.

The surfaces the remediated bootstrap consumes, re-validated live this
session (all documented, all byte-stable):

```bash
# 1. The APPROVED-CN guard query — the EXACT pair DEPLOYMENT §11's
#    assertion uses (the filter pair is additive; each param also
#    filters alone):
curl -s -H "Authorization: Bearer $TOKEN" \
  "$API/api/v1/$ORG_ID/invoicing/documents/?type=SALES_CREDIT_NOTE&status=APPROVED"
# → {results: [...APPROVED credit notes only...], count: N}

# 2. The cap-aware pick's inputs — the list rows carry the fields the
#    P14/H-4 cumulative cap arithmetic needs (total_incl,
#    related_document_id, contact_id — all documented list fields):
curl -s -H "Authorization: Bearer $TOKEN" \
  "$API/api/v1/$ORG_ID/invoicing/documents/?type=SALES_INVOICE&status=APPROVED&limit=100"
# → rows with total_incl / amount_paid / contact_id / related_document_id

# 3. The already-credited query per candidate (the P45 filter — the
#    backend's cap counts NON-VOID credit notes against the original):
curl -s -H "Authorization: Bearer $TOKEN" \
  "$API/api/v1/$ORG_ID/invoicing/documents/?type=SALES_CREDIT_NOTE&related_document_id=<invoice_uuid>"
# → the credit notes correcting that invoice (filter VOID rows out of
#   the cap arithmetic yourself — the backend does)

# 4. The contact PATCH's Peppol ID format — the schemes are
#    0195/0088/0060/9901 (scheme:identifier, identifier >= 3 chars);
#    an invalid scheme is the documented 400 (the pre-P50 bootstrap
#    payload "019234:..." was a TOOLING defect, never a contract gap):
#    PATCH /api/v1/{org_id}/invoicing/contacts/{id}/
#    {"peppol_id": "0195:<UEN>"}  → 200

# 5. The GST return-creation response is the LIST ENVELOPE — a CLI
#    operator reads results[0].id, never a top-level id (the pre-P50
#    bootstrap read d.get("id") and always got nothing):
#    POST /api/v1/{org_id}/gst/returns/  →
#    {message, count, results: [{id, return_type, status: "DRAFT", ...}]}
#    POST /api/v1/{org_id}/gst/returns/{id}/?force=true  →
#    {id, ..., status: "COMPUTED", net_gst, ...}
```

## P49 Addendum — no API-surface change; the guide re-validated live; the documents-list `?type=` filter contract pinned both ways (2026-11-29, session 101)

**The P49 sprint touched no backend application code and no request/response
contract.** The changes: the demo-substrate bootstrap script's 4 documents
queries now speak the documented `?type=` filter param (the pre-P49 script
queried `?document_type=` — a param the documents view does not read — so its
CN-count guard counted ALL documents and its CN-creation block never ran on a
fresh host; the tooling fix + the loud-failure hardening + the p11 e2e
helper's contact derivation are test-infrastructure-level). Every contract
below carries forward unchanged from v3.16.0.

The `?type=` filter contract, validated live BOTH ways on the remediated
stack (the exact distinction the pre-P49 bootstrap broke on):

```bash
# The DOCUMENTED filter param (the documents view reads query_params.get("type")):
curl -s -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:8000/api/v1/$ORG_ID/invoicing/documents/?type=SALES_CREDIT_NOTE&status=APPROVED"
# → {results: [the APPROVED credit notes only], count: N}   (filters — the contract)

# The UNDOCUMENTED form (silently ignored — NOT an error, NOT a filter):
curl -s -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:8000/api/v1/$ORG_ID/invoicing/documents/?document_type=SALES_CREDIT_NOTE"
# → {results: [ALL documents regardless of type], count: <the whole org's documents>}
```

CLI operators scripting against this API: use `?type=` (with `status`,
`contact_id`, `related_document_id`, `date_from`, `date_to`, `search`,
`limit`, `offset` — the documented filter set). An unknown query param is
silently ignored — a filter that "works" in a browser URL bar and returns
unfiltered data is the exact silent-contract-break class the P49 sprint
closed in the repo's own tooling.

Current gate truth (re-verified on a fully rebuilt sandbox + a
wiped-and-rebootstrapped dev database, session 101): backend **1199 passed /
0 failed / 5 skipped** · frontend **779 vitest + 48 e2e (48/48 live,
first-run on the fresh substrate)** · typecheck 0 · eslint 0E/0W ·
`npm audit` 0 · the P46 marker-reuse + P47 AR-reconciliation + P48
posting-basis probes all re-PASS on the re-bootstrapped books.

## P24 Addendum — the server-side list pagination contract (2026-11-27, session 45)

**The contract change (additive — the default behaviour is unchanged):** every
core list surface now accepts `?limit=N&offset=M` query params. With `limit`
ABSENT, the response stays exactly `{results, count}` as documented in the P21
addendum (every existing recipe below keeps working byte-identically). With
`limit` PRESENT, the envelope gains `next` / `previous` and `count` reads as
the TOTAL matching rows:

```json
{
  "results": [ /* the N rows of this page */ ],
  "count": 1234,           /* the TOTAL matching rows (not the page size) */
  "next": "/api/v1/{org}/journal-entries/ledger/?limit=50&offset=100",
  "previous": null           /* null on the first page; a RELATIVE path otherwise (P201 — no authority in the envelope) */
}
```

The paginated surfaces (the six core lists):

| Route | Notes |
|:---|:---|
| `GET /api/v1/{org_id}/journal-entries/ledger/` | the line-level ledger — paginated at the SQL level (`LIMIT`/`OFFSET` pushed into the query; `count` via `COUNT()`) |
| `GET /api/v1/{org_id}/journal-entries/entries/` | the entries list |

> **P206 (audit 2026-12-13 report 2's R9-M1) — the journal create surface is MANUAL-only.** `POST /api/v1/{org_id}/journal-entries/entries/` accepts `"source_type": "MANUAL"` alone; the twelve system vocabularies (SALES_INVOICE, PURCHASE_INVOICE, the credit notes, PAYMENT_RECEIVED/MADE, BANK_FEE, FX_REVALUATION, YEAR_END, OPENING_BALANCE, REVERSAL) are refused with a field error naming the services' own channel — the invoice/posting services write their source_type internally with their own provenance, never through a client payload (a client-posted SALES_INVOICE-typed entry forged system provenance and could move the GST control accounts without a Box 6 movement). The `source_id` field stays optional-but-meaningless for MANUAL entries (the MANUAL row's own provenance is the narration + the actor).
| `GET /api/v1/{org_id}/invoicing/documents/` | invoices / quotes / credit notes; **P45:** the additive `?related_document_id={uuid}` filter (the already-credited query — which credit notes correct THIS original; composes with `type`/`contact_id`; garbage is the typed 400; absent → byte-identical) |
| `GET /api/v1/{org_id}/invoicing/contacts/` | contacts |
| `GET /api/v1/{org_id}/banking/payments/` | payments |
| `GET /api/v1/{org_id}/banking/bank-transactions/` | imported bank transactions |

**Rules (typed, tested):**

- `limit` must be an integer in **[1, 1000]** — anything else (garbage, 0,
  negative, > 1000) is a **400** error envelope naming the param (the P7/F-11
  convention; a caller's paging bug surfaces rather than silently clamping).
- `offset` must be a non-negative integer — garbage or negative is a 400.
- `next` is present only while `offset + limit < count` (null on the last
  page and beyond); `previous` is present whenever `offset > 0` (clamped to
  offset 0). Both URLs are absolute and **carry the caller's filter params
  unchanged** (paging inside a filtered set does not widen it).
- `offset` beyond the end returns an empty `results` page with the true
  `count` and a valid `previous`.
- The orders are deterministic total orders (the ledger by
  `-entry_date, -entry_number, line_number`; contacts by `name, id`; payments
  by `-payment_date, -created_at, -id`) — page boundaries cannot skip or
  duplicate a tied row.

**CLI recipes:**

```bash
# Page through the general ledger 50 rows at a time
curl -s -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:8000/api/v1/$ORG/journal-entries/ledger/?limit=50&offset=0"
# -> {"results": [...50 rows...], "count": 1234, "next": "...offset=50", "previous": null}

# Follow the envelope's own URL (jq extracts it verbatim)
curl -s -H "Authorization: Bearer $TOKEN" "$(curl -s -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:8000/api/v1/$ORG/journal-entries/ledger/?limit=50&offset=0" \
  | jq -r '.next')"

# The last partial page: 36 rows at limit 20 -> page 2 = rows 21-36, next=null
curl -s -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:8000/api/v1/$ORG/journal-entries/ledger/?limit=20&offset=20"

# Filters survive into next/previous (page inside the filtered set)
curl -s -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:8000/api/v1/$ORG/journal-entries/ledger/?limit=5&date_from=2026-01-01"

# A typed 400 names the param
curl -s -H "Authorization: Bearer $TOKEN" \
  "http://127.0.0.1:8000/api/v1/$ORG/journal-entries/ledger/?limit=0"
# -> 400 {"error": {"code": "validation_error", "message": "Invalid 'limit' — must be between 1 and 1000, got '0'."}}
```

The general-ledger web UI consumes this contract at page size 20 (the shared
TablePagination control). Gate truth at P24 (session 45): backend **995
passed / 0 failed / 5 skipped** (the +26 are the pagination contract gates) ·
frontend **660 vitest + 42 e2e** (42/42 live) · the production dependency set
clean at 0 advisories. See `docs/REMEDIATION_2026-11-27_P24_REPORT.md`.

## P25 Addendum — the pagination-contract hardening (2026-11-28, session 48)

**Two request-semantics tightenings on the P24 pagination contract** (both
typed 400s, both pinned by `tests/integration/test_pagination_p25.py`):

1. **`offset` now REQUIRES `limit`.** A well-formed `offset` without a
   `limit` used to be silently ignored (the response returned the FULL
   unpaginated set with the offset unused) — a caller that dropped `limit`
   mid-paging got no signal. It is now the typed 400 (explicit beats
   silent — the module's own convention; no existing consumer sends the
   shape):

   ```bash
   curl -s -H "Authorization: Bearer $TOKEN" \
     "http://127.0.0.1:8000/api/v1/$ORG/journal-entries/ledger/?offset=50"
   # -> 400 {"error": {"code": "validation_error",
   #         "message": "Invalid 'offset' — 'limit' is required when 'offset' is present ..."}}
   ```

2. **`offset` is capped at the Postgres bigint bound (2^63 − 1).** A
   validly-typed but astronomically large offset used to reach the SQL
   layer and detonate as an untyped **500** on the ledger
   (`DataError: bigint out of range`). It is now the typed 400 on every
   paginated surface; `offset=9223372036854775807` itself remains valid
   (an empty page with a live `previous`):

   ```bash
   curl -s -H "Authorization: Bearer $TOKEN" \
     "http://127.0.0.1:8000/api/v1/$ORG/journal-entries/ledger/?limit=10&offset=99999999999999999999"
   # -> 400 {"error": {"code": "validation_error",
   #         "message": "Invalid 'offset' — must be <= 9223372036854775807, got 99999999999999999999."}}
   ```

Everything else in the P24 addendum above is unchanged (the unpaginated
`{results, count}` default stays byte-identical; `?limit=&offset=` empty
strings behave as absent).

**One documented divergence (not a change):** the account typeahead
`GET /api/v1/{org_id}/accounts/search/?q=…&limit=N` keeps its OWN
legacy `limit` semantics (a result CAP, not a page: default 10, no upper
bound, no offset, no next/previous) — it predates the P24 contract and
serves autocomplete, not paging. Do not follow the P24 recipes there; the
migration to the unified contract is registered for the search-surface
work. (P58/DOC-P58-L1: the path was corrected — the mount is
`/api/v1/{org_id}/accounts/search/` [config/urls.py mounts apps.coa.urls
at `accounts/`, and apps/coa/urls.py's `search/`], with NO `coa/`
prefix.)

Current gate truth (session 48): backend **1009 passed / 0 failed / 5
skipped** (the +14 are the hardening gates) · frontend **664 vitest + 42
e2e** (42/42 live INCLUDING the fresh-DB first-run proof) · the production
dependency set clean at 0 advisories. See
`docs/REMEDIATION_2026-11-28_P25_REPORT.md`.

## P26 Addendum — the Peppol transmission-log pagination (2026-11-28, session 50)

**The last unbounded backend list joins the P24 pagination contract.**
`GET /api/v1/{org_id}/peppol/transmission-log/` now accepts
`?limit=&offset=` with exactly the P24/P25 semantics (typed 400s on
garbage, the offset-requires-limit rule, the int8 cap), gains the
`-transmitted_at, -id` deterministic order (the tiebreaker — a paginated
boundary can no longer skip or duplicate tied rows), and computes its
three status counters in one query:

```bash
# The paginated mode — next/previous + the TOTAL count + the counters:
curl -s -H "Authorization: Bearer $TOKEN"   "http://127.0.0.1:8000/api/v1/$ORG/peppol/transmission-log/?limit=2"
# -> {"results": [ …2 rows… ], "count": 5,
#     "next": "http://…/transmission-log/?limit=2&offset=2",
#     "previous": null,
#     "pending": 2, "failed": 1, "completed": 2}

# No limit — the envelope stays BYTE-IDENTICAL to the pre-P26 shape:
curl -s -H "Authorization: Bearer $TOKEN"   "http://127.0.0.1:8000/api/v1/$ORG/peppol/transmission-log/"
# -> {"results": [ …all rows… ], "count": N,
#     "pending": P, "failed": F, "completed": C}   # no next/previous keys
```

Notes for CLI consumers: the counters count the FILTERED set when
`?status=` is supplied (the pre-P26 semantics, now pinned by test); the
`?status=` filter survives paging (the `next`/`previous` URLs carry it);
pinned by `tests/integration/test_peppol_pagination_p26.py` (12 gates —
the forced-tie walk, the counters in both modes, the P25 400 rules on
this surface).

**Frontend consumers (no API change, documented for completeness):** the
web app's invoices, contacts, payments, bank-transactions and quotes
pages now page server-side at page size 20 through this contract with
the shared TablePagination control; the invoices list search now goes
server-side through `GET …/invoicing/documents/?type=SALES_INVOICE&search=…`.

Current gate truth (session 50): backend **1021 passed / 0 failed / 5
skipped** (the +12 are the transmission-log gates) · frontend **686
vitest + 43 e2e** (43/43 live INCLUDING the fresh-DB first-run proof —
the new invoices-pagination spec stocks its own fodder) · the production
dependency set clean at 0 advisories. See
`docs/REMEDIATION_2026-11-28_P26_REPORT.md`.

## P23 Addendum — no API-surface change; the gates re-verified (2026-11-27, session 44)

**The P23 sprint touched no backend application code and no request/response
contract.** The changes: the frontend drawer's transition token
(`transition-[transform,translate,visibility]` — presentation-only), one
vitest spec + one e2e spec (test-tier), and the vitest devDependency bump
(^4.0.18 → ^4.1.12, tooling-only). Every contract below carries forward
unchanged from P21.

Current gate truth (re-verified on a fresh clone, session 44): backend
**969 passed / 0 failed / 5 skipped** · frontend **642 vitest + 41 e2e**
(41/41 live) · typecheck 0 · eslint 0E/0W · `npm audit` **0 critical** (the
17 residual findings are dev-tier; the production dependency set is clean).
The environment lesson for CLI operators: the `ledgersg_app` role carries
the schema's dev default password `CHANGE_ME_IN_PRODUCTION` — the RLS tests
rely on it (see `docs/REMEDIATION_2026-11-27_P23_REPORT.md`).

## P21 Addendum — the list-envelope unification (2026-11-27, session 42)

**The contract change:** every LIST endpoint now returns
`{results, count}`. Single-report payloads (`/reports/financial/`
trial-balance / profit-loss / balance-sheet, dashboard metrics) keep
their `{data: {...}}` shape — the convention is *lists → results,
reports → data*.

Seven routes changed shape in P21 (all previously `{data, count}` or a
bare array):

| Route | Old shape | New shape |
|:---|:---|:---|
| `GET /api/v1/auth/organisations/` | bare array `[...]` | `{results: [...], count}` |
| `GET /api/v1/organisations/` | `{data, count}` | `{results, count}` |
| `GET /api/v1/{org_id}/fiscal-years/` | `{data, count}` | `{results, count}` |
| `GET /api/v1/{org_id}/journal-entries/trial-balance/` | `{data, count, totals, as_of_date}` | `{results, count, totals, as_of_date}` |
| `GET /api/v1/{org_id}/journal-entries/entries/types/` | `{data, count}` | `{results, count}` |
| `GET /api/v1/{org_id}/gst/tax-codes/iras-info/` | `{data, count}` (results carries the keyed map) | `{results, count}` |
| `POST /api/v1/{org_id}/gst/returns/` (create periods) | `{message, count, data}` | `{message, count, results}` |

CLI recipes that read `.data` or indexed the bare array must read
`.results` (the e2e helpers + the bootstrap script were migrated in the
same commit). Every other list endpoint already spoke `{results, count}`.

**Also in P21** (behaviour, not shape): `invoicenow_sent_at` is now
stamped on a DELIVERED Peppol transmission (the void/unallocate restore
reads it); the dashboard + balance caches invalidate on COMMIT
(`transaction.on_commit`) after voids / manual journal entries /
postings; `POST /journal-entries/entries/validate/` returns a typed 400
envelope (not a 500) on malformed bodies; the bank-account default flag
is row-locked (concurrent `set_default` calls serialize).

---

## 🎉 Recent Milestone: API Contract Standardization & 500 Error Investigation ✅ COMPLETE (2026-03-15)

### Summary

1. **API Contract Standardization**: 9 endpoints now return standardized `{results, count}` format
2. **500 Error Investigation**: Debunked myth - production API works correctly (verified with direct testing)

### Key Knowledge & Fixes (2026-03-15)

| Category | Finding / Issue | Resolution / Knowledge |
|:---|:---|:---|
| **API Contract** | Backend returned arrays `[]`, frontend expected `{results, count}`. | **FIXED**: 9 list views updated to return paginated format. |
| **500 Error Myth** | Documentation claimed "500 errors in journal/invoice" | **DEBUNKED**: Production API works correctly - 403s from test fixtures only |
| **Test Fixture Issue** | 67 tests fail with "User not authorized" | pytest isolation issue, not production bug |
| **Session Persistence** | HttpOnly cookies break automation tools. | **SOLUTION**: Hybrid API + UI approach. |

### Test Metrics (as of 2026-03-15 — superseded by the 2026-11-23 block above)

| Suite | Count | Status |
|:---|:---|:---|
| Backend Tests | 468 collected, 393 passing | ✅ 84% (historical) |
| Frontend Tests | 321 passing | ✅ 100% (historical) |
| API Contract Tests | 8 passing | ✅ 100% |

### Previous Milestone: SMB Workflow Hardening ✅ COMPLETE (2026-03-10)

Successfully completed full E2E validation for **Lakshmi's Kitchen** (12-month Corporate Cycle) and **ABC Trading** (Sole Prop Smoke Test). This involved hardening the `JournalService` posting engine and ensuring models match the `database_schema.sql` exactly.

### Key Knowledge & Fixes (Workflow 1 & 2)

| Category | Finding / Issue | Resolution / Knowledge |
|:---|:---|:---|
| **Ghost Columns** | Model inheritance adding `created_at` to tables without them. | Switched `Peppol` models to inherit from `models.Model` to match SQL exactly. |
| **Logic Filter** | `is_voided` filter in `JournalService` caused 500 errors. | Removed invalid filter; posting engine now handles lines via the document's approved state. |
| **Side Effects** | Payments alone don't show revenue. | **MANDATORY**: You MUST call `/approve/` on an invoice to trigger the Revenue/AR journal entries. |

---

## Troubleshooting (Updated)

### "ProgrammingError: column organisation_peppol_settings.created_at does not exist"
**Status**: ✅ **FIXED** (2026-03-10)
**Cause**: The model was incorrectly inheriting from a base class that adds timestamp fields not present in the SQL schema.
**Solution**: Ensure models match `database_schema.sql` exactly.

### "FieldError: Cannot resolve keyword 'is_voided' into field"
**Status**: ✅ **FIXED** (2026-03-10)
**Cause**: Service layer code was trying to filter by a field that doesn't exist in the database table.
**Solution**: Refined `JournalService` to query lines directly via the parent document.

### API Contract Mismatch: List Endpoints Return Arrays
**Status**: ✅ **FIXED** (2026-03-14)
**Cause**: Backend list views returned `serializer.data` (array), but frontend expected `{results, count}` (paginated object).
**Impact**: Banking page completely broken with `TypeError: Cannot read properties of undefined (reading 'map')`
**Solution**: Updated 9 list views to return paginated format:
- ✅ `BankAccountListView` → `GET /api/v1/{orgId}/banking/bank-accounts/`
- ✅ `PaymentListView` → `GET /api/v1/{orgId}/banking/payments/`
- ✅ `BankTransactionListView` → `GET /api/v1/{orgId}/banking/bank-transactions/`
- ✅ `ContactListView` → `GET /api/v1/{orgId}/invoicing/contacts/`
- ✅ `InvoiceDocumentListView` → `GET /api/v1/{orgId}/invoicing/documents/`
- ✅ `TaxCodeListView` → `GET /api/v1/{orgId}/gst/tax-codes/`
- ✅ `GSTReturnListView` → `GET /api/v1/{orgId}/gst/returns/`
- ✅ `AccountListView` → `GET /api/v1/{orgId}/accounts/`
- ✅ `JournalEntryListView` → `GET /api/v1/{orgId}/journal-entries/entries/`

**Response Format** (all list endpoints now):
```json
{
  "results": [...],
  "count": 42
}
```

### Session Not Persisting in E2E Tests
**Status**: ✅ **RESOLVED FOR PLAYWRIGHT** (2026-11-23)
**Cause**: HttpOnly refresh cookies are invisible to JS-based automation drivers.
**Resolution**: the Playwright e2e suite authenticates through the UI and the
browser context carries the HttpOnly cookie session across reloads and
client-side navigation (P4/E-1 — the `session.spec.ts` specs assert the
reload-persistence contract and run green under `test:e2e:full`). For
pure-CLI drivers without a cookie jar, the hybrid API approach below still
applies:
```bash
# 1. Authenticate via API (the X-LedgerSG-API-Client header selects
#    the API envelope — the body carries the refresh token [P194])
curl -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -H "X-LedgerSG-API-Client: v1" \
  -d '{"email": "user@example.sg", "password": "password"}'
# Returns: {"tokens": {"access": "...", "refresh": "...", "access_expires": ...}}
# (header-less: the browser envelope — access + access_expires only,
#  the refresh rides the HttpOnly cookie)

# 2. Use access token for all API calls
curl -H "Authorization: Bearer $ACCESS_TOKEN" \
  http://localhost:8000/api/v1/{orgId}/banking/bank-accounts/

# 3. Use UI only for screenshots/visual verification
# (Playwright with hybrid approach)
```

### Journal Entries Endpoint URL
**Status**: ⚠️ **CLARIFIED** (2026-03-14)
**Issue**: `/api/v1/{orgId}/journal/entries/` returns 404
**Actual URL**: `/api/v1/{orgId}/journal-entries/entries/`
**Cause**: Root URL config mounts journal URLs at `journal-entries/` not `journal/`:
```python
# config/urls.py
org_scoped_urlpatterns.append(path("journal-entries/", include("apps.journal.urls")))
```
**Correct CLI**:
```bash
# ❌ Incorrect
curl http://localhost:8000/api/v1/{orgId}/journal/entries/

# ✅ Correct
curl http://localhost:8000/api/v1/{orgId}/journal-entries/entries/
```

---

## CLI Examples

### 1. Approve an Invoice (Mandatory for GL)
```bash
curl -X POST "http://localhost:8000/api/v1/{orgId}/invoicing/documents/{id}/approve/" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

**P11/C-1 direction truth**: approving a **credit note** posts the journal
REVERSED — the AR line is a CREDIT (customer receivable shrinks), the revenue
and GST lines are DEBITS. Approving an invoice posts the normal direction.

**P129/F-03 gate**: on a GST-registered org, approving a SALES_INVOICE
whose total incl. GST exceeds S$1,000 requires the customer contact to
carry a name and an address line — otherwise the 400 `validation_error`
("A full tax invoice (total incl. GST above S$1,000) requires the
customer's address…") and NO legal number is consumed. Fix the contact
first (`PATCH /api/v1/{org_id}/invoicing/contacts/{id}/` with
`address_line_1`), then re-approve. At-or-below S$1,000 the simplified
invoice needs no customer details — the approval is unchanged.

### 2. Verify Ledger Posting
```bash
# Check if journal entries were created
curl -X GET "http://localhost:8000/api/v1/{orgId}/journal-entries/entries/" \
  -H "Authorization: Bearer $ACCESS_TOKEN" | jq '.results'
```

### 3. Dashboard Metrics (the H-4 surface)
```bash
curl "http://localhost:8000/api/v1/{orgId}/reports/dashboard/metrics/" \
  -H "Authorization: Bearer $ACCESS_TOKEN"
# gst_payable is computed from document lines (non-zero on real data)
```

---

## P19 Addendum (2026-11-27, session 38)

**Route-contract completion (BE-M7):** the five remaining `<str:…>`
path segments are now `<uuid:…>` — `fiscal-years/{year_id}/close/`,
`fiscal-periods/{period_id}/close/` and `/open/`, `accounts/{account_id}/`
and `accounts/{account_id}/balance/`. A malformed UUID on these routes
is a **404 at the routing layer** (identical to every sibling route;
previously an untyped 500).

**The bank-statement import caps (X-M2):** `POST
/api/v1/{orgId}/banking/bank-transactions/import/` (multipart: the CSV
file + `bank_account_id` as form fields — the account is NOT a path
segment; P20/X-M4 erratum: the P19 addendum originally documented a
nonexistent `bank-accounts/{accountId}/import-csv/` route, contradicting
the P16 row above) now refuses with a typed 400 before any row
processing when the upload is over **5 MB** or carries more than
**10,000 rows** ("split the export and import it in parts"). At-limit
files import exactly as before — and since P20 one DB-level poison row
(a NUMERIC(19,4) overflow amount) is a **typed row error in the
`errors[]` array** while the surrounding rows import (never an
abort-everything 500).

**The document-line seam (BE-H1):** `DELETE
/api/v1/{orgId}/invoicing/documents/{documentId}/lines/{lineId}/` is
now lock-protected (and actually functional — pre-P19 the service
filtered by a non-existent field and 500'd on every call). Removal is
refused with a 400-class validation error unless the document is
DRAFT, the same contract as `add_line`.

**The journal tolerance (BE-D1):** the create-serializer balance gate
is now `0.0001` (the service and DB-trigger boundary) — a 0.0002..0.001
imbalance is rejected at the serializer with the same error shape as
the service, and the detail serializer's `totals.balanced` flag uses
the same boundary.

---

**End of Guide**

## P33 Addendum — the currency-truth contract (2026-11-28, session 64)

**The contract change (byte-identical on the SGD default; truthful for
every other denomination):** three `currency` fields stopped hardcoding
`"SGD"` and now carry what the data says. Consumers that parse these
fields should treat them as data — never assume SGD.

| Surface | Pre-P33 | Post-P33 |
|:---|:---|:---|
| `GET /api/v1/{org_id}/reports/financial/?report_type=trial_balance` | `"currency": "SGD"` (hardcoded) | `"currency": <the org's base_currency>` |
| `GET /api/v1/{org_id}/reports/financial/?report_type=profit_loss` | `"currency": "SGD"` (hardcoded) | `"currency": <the org's base_currency>` |
| `GET /api/v1/{org_id}/reports/financial/?report_type=balance_sheet` | `"currency": "SGD"` (hardcoded) | `"currency": <the org's base_currency>` |
| `GET /api/v1/{org_id}/accounts/{account_id}/balance/` | `"currency": "SGD"` (hardcoded behind a TODO) | `"currency": <the account's own currency field>` |
| The InvoiceNow UBL (`POST /documents/{id}/send-invoicenow/`) | every amount element carried `currencyID="SGD"` (hardcoded) | every amount element's `currencyID` carries the document's currency (`DocumentCurrencyCode` and the amounts now agree) |

Notes for CLI operators:

- `base_currency` is the org's CHAR(3) ledger denomination (default
  `SGD`, settable at org creation and via the typed settings PATCH) —
  the three financial reports aggregate that ledger.
- The account's balance endpoint returns the ACCOUNT's own currency
  (the `coa.account.currency` column, default `SGD`) — for the rare
  mixed-denomination chart this is the honest per-account answer.
- `TaxCurrencyCode` in the Peppol UBL intentionally STAYS `SGD` — IRAS
  GST is accounted in SGD regardless of the document currency (the
  statutory posture, not an oversight).
- On an SGD-default org (the demo substrate) every one of these bytes
  is unchanged — the P33 verification re-ran the live contracts and
  confirmed byte-identity on the SGD paths.

## P34 Addendum — the credit-note Peppol structure + the ISO-4217 currency-input contract (2026-11-28, session 66)

**Two contract-visible changes (byte-identical on the SGD default; no
existing consumer breaks):**

### 1. The credit-note InvoiceNow XML now carries the full PINT-SG structure

`POST /api/v1/{org_id}/invoicing/documents/{document_id}/send-invoicenow/` on a
`SALES_CREDIT_NOTE` previously transmitted header-only UBL (no parties,
no amounts, no lines) — and the transmission was marked FAILED before
reaching the access point (the CreditNote root was validated against the
Invoice XSD, which it can never pass). Post-P34:

- The credit-note UBL carries the full structure:
  `cac:AccountingSupplierParty`, `cac:AccountingCustomerParty`,
  `cac:PaymentTerms`, `cac:TaxTotal`, `cac:LegalMonetaryTotal` and the
  true UBL 2.1 line — `cac:CreditNoteLine` with `cbc:CreditedQuantity`
  (never `InvoiceLine`/`InvoicedQuantity` inside a credit note).
- Every amount element's `currencyID` carries the document's currency
  (the P33 truth, threaded through the credit-note path too).
- The validator dispatches by document type: a credit note is validated
  against the CreditNote XSD (`ubl-CreditNote.xsd`, target namespace
  `CreditNote-2`), an invoice against the Invoice XSD.
- The generated invoice AND credit note both validate clean against
  their schemas (verified live on real demo documents — pre-P34 the
  validation layer rejected every generated document, both types).

### 2. Currency inputs accept only active ISO-4217 codes (the typed 400)

| Surface | Pre-P34 | Post-P34 |
|:---|:---|:---|
| `POST /api/v1/organisations/` — `base_currency` | any string <= 3 chars (even 2-char "US") | an active ISO-4217 code (3 letters; case-insensitive, normalised to upper case) or the typed 400 field error |
| `PATCH /api/v1/{org_id}/` — `base_currency` | any 3-char string ("XYZ"/"SGE" accepted) | an active ISO-4217 code or the typed 400 field error |
| `POST /api/v1/{org_id}/banking/bank-accounts/` — `currency` | any 3-char string | an active ISO-4217 code or the typed 400 field error |
| `POST /api/v1/{org_id}/banking/payments/receive/` — `currency` | any 3-char string | an active ISO-4217 code or the typed 400 field error |
| `POST /api/v1/{org_id}/banking/payments/make/` — `currency` | any 3-char string | an active ISO-4217 code or the typed 400 field error |

The 400 body is the standard DRF field-error shape:

```json
{"base_currency": ["base_currency must be an active ISO-4217 currency code (e.g. SGD, USD, EUR)."]}
```

Notes for CLI operators:

- A lower-case valid code is ACCEPTED and stored upper-cased
  (`"usd"` -> `"USD"`) — the normalisation is part of the contract.
- The allowlist (`common/currency.py`) covers the ACTIVE ISO-4217
  national currencies; the placeholder codes (`XXX` no-currency, `XTS`
  testing) and the supranational/precious-metal units (`XDR`, `XAU`,
  `XAG`, `XPD`, `XPT`) are deliberately excluded, as are withdrawn
  codes (`HRK`, `ANG`, `ZWL`, `SLL`, `VEF`).
- The bank-account UPDATE path does not accept `currency` (unchanged);
  the document currency is a database default, not an API input
  (unchanged).
- On an SGD-default org every rendered byte is unchanged — the P34
  verification re-ran the live contracts and confirmed byte-identity on
  the SGD paths (the invoice XML, the three reports, the account
  balance).

## P40 Addendum — the credit-note web presentation contract: the original-invoice reference on the document detail response (2026-11-29, session 79)

ONE contract-visible surface, additive everywhere (the invoice detail
response is unchanged except for the new key, which carries `null`):

1. **`GET /api/v1/{org_id}/invoicing/documents/{document_id}/` now
   carries a nested `related_document` object** — the original invoice
   a credit note corrects (and, on a quote, the converted invoice):
   ```json
   {
     "id": "<uuid>",
     "document_number": "INV-00001",
     "issue_date": "2026-01-01",
     ...every existing field unchanged...,
     "related_document": {"id": "<uuid>", "document_number": "INV-00001", "issue_date": "2026-01-01"}
   }
   ```
   A document with no reference (a plain invoice, an unconverted quote)
   serializes `"related_document": null` — never an error, never a
   partial object. Pre-P40 the key was absent: the operator's web
   detail page could not show which invoice a credit note corrects
   (the customer-facing PDF has rendered the "Original Invoice" block
   since P37; the list row carries the bare `related_document_id`).
   The reference rides the detail SELECT (`select_related`) — a
   credit-note detail costs the same bounded query set as an invoice
   detail (pinned by a query-parity gate; no extra round trip).

   CLI operators building credit-note tooling on the detail response
   should read `related_document.document_number` as the IRAS-required
   original-invoice number (the same pair the PDF prints: the number +
   the issue date).

## P39 Addendum — the emailed-PDF credit-note contract: the widened send-email type gate + the type-aware email copy (2026-11-29, session 76)

Three contract-visible surfaces on the email workflow path (the status
and recipient gates, and every refusal EXCEPT the credit-note type
refusal are unchanged; the invoice path — response copy, subject, body —
is byte-identical to the P38 contract, pinned):

1. **`POST /api/v1/{org_id}/invoicing/documents/{document_id}/send/`
   now accepts `SALES_CREDIT_NOTE`.** An APPROVED credit note whose
   contact carries an email (or whose body supplies `to`) returns the
   invoice's contract with the type-true copy:
   ```json
   {
     "document_id": "<uuid>",
     "sent": true,
     "recipients": ["ap@demotrading.sg"],
     "sent_at": "2026-11-29T03:38:28.336322+00:00",
     "message": "Credit note email has been queued for sending."
   }
   ```
   The generated email carries the document's own noun — the subject
   `"Credit note CN-00001 from {org}"` (the invoice subject stays
   `"Invoice INV-… from {org}"` byte-identical), the body "Please find
   attached your credit note …" with "Total:" (not "Amount Due:"), and
   the attachment is the P37 credit-note PDF (the CREDIT NOTE heading +
   the Original Invoice block — the IRAS presentation). Pre-P39:
   `400 {"error":{"code":"validation_error","message":"Cannot email
   document. Document type is 'SALES_CREDIT_NOTE'. Only SALES_INVOICE
   documents can be emailed as tax invoices."}}` — while the web UI's
   plain Send button rendered enabled on APPROVED credit notes with a
   contact email and always failed with it.

2. **The refusal set is UNCHANGED** (each still a typed 400 naming the
   reason): `SALES_QUOTE` and every `PURCHASE_*` type still fail the
   type gate ("Cannot email document. Document type is '<TYPE>'. Only
   SALES_INVOICE and SALES_CREDIT_NOTE documents can be emailed." —
   the message now names both accepted types); a DRAFT/VOID credit
   note still fails the status gate naming APPROVED; a contact without
   an email and no explicit `to` still fails the recipient gate.

3. **The email body's Due Date line is guarded (a NULL-render fix on
   both paths).** A document PATCHed to `due_date: null` emails no
   "Due Date:" line at all — pre-P39 the body read "Due Date: None"
   (the schema column is nullable; the PDF template always guarded).

## P38 Addendum — the credit-note InvoiceNow contract: the widened send-invoicenow type gate + the auto-transmit on approval (2026-11-28, session 74)

Two contract-visible surfaces on the InvoiceNow workflow path (the
validation contract, the transmission log contract, and every refusal
EXCEPT the credit-note type refusal are unchanged; the credit-note XML
emission is byte-identical to the P37 emission):

1. **`POST /api/v1/{org_id}/invoicing/documents/{document_id}/send-invoicenow/`
   now accepts `SALES_CREDIT_NOTE`.** An APPROVED credit note whose
   contact carries a `peppol_id`, on an org configured for Peppol
   (`GET …/peppol/settings/` → `is_configured: true`), returns exactly
   the invoice's contract:
   ```json
   {
     "document_id": "<uuid>",
     "status": "QUEUED",
     "message_id": null,
     "transmission_log_id": "<uuid>",
     "task_id": "<uuid>",
     "queued_at": "2026-11-28T14:15:10.672502+00:00",
     "message": "Invoice queued for InvoiceNow transmission"
   }
   ```
   Poll `GET …/documents/{document_id}/invoicenow-status/` exactly as for
   an invoice (`{"status": "PENDING"|"TRANSMITTING"|"FAILED"|…, "logs":
   [...]}`). The transmitted XML is the PINT-SG CreditNote carrying the
   BillingReference (P37) — a receiver can finally match the credit note
   to the invoice it corrects, the IRAS InvoiceNow e-Tax Guide §11.6
   expectation. Pre-P38: `400 {"error":{"code":"validation_error",
   "message":"Cannot send via InvoiceNow. Document type is
   'SALES_CREDIT_NOTE'. Only SALES_INVOICE documents can be
   transmitted."}}` — while the web UI's Send-via-InvoiceNow button
   rendered on credit-note detail pages and always failed with it.

2. **The approval auto-transmit now fires for both outbound types.**
   `POST …/documents/{document_id}/approve/` on a credit note under an
   org whose Peppol settings carry `auto_transmit: true` (and whose
   contact carries a `peppol_id`) creates the same PENDING
   transmission log an invoice approval creates. Invoices behave
   identically to before (byte-identical workflow).

**The refusal set is UNCHANGED** (each still a typed 400 naming the
reason): `SALES_QUOTE` and every `PURCHASE_*` type still fail the type
gate ("Cannot send via InvoiceNow. Document type is '<TYPE>'. Only
SALES_INVOICE and SALES_CREDIT_NOTE documents can be transmitted." — the
message now names both accepted types); a DRAFT still fails the status
gate naming APPROVED; a contact without a Peppol ID still fails the
recipient gate; an unconfigured org still fails the configuration gate
naming the access point.

3. **The Celery web-process wiring (a deployment contract, not a
   request contract).** `config/__init__.py` now imports the Celery app
   (the canonical Celery+Django wiring), so every Django process —
   runserver, gunicorn, wsgi — loads the configured app: the broker from
   `REDIS_URL` and `CELERY_ALWAYS_EAGER` from the settings. Pre-P38 the
   web process silently used Celery's DEFAULT app (amqp broker, eager
   off): the first `send-invoicenow` on a Peppol-configured org 500'd
   with a kombu Connection-refused through the pyamqp transport. If a
   deployment sees that traceback again, check that import first — the
   config-level spec `tests/peppol/test_celery_app_wiring_p38.py`
   pins it.

## P37 Addendum — the credit-note reference contract: the BillingReference emission + BR-SG-07 + the cbc:Note reason note (2026-11-28, session 72)

Three additive contract surfaces, all on the credit-note path (the
invoice path is byte-identical to the P36 emission — verified live):

1. **The emitted credit-note UBL carries the original-invoice reference.**
   Every credit note generated for transmission (or validation) now emits
   the IBG-03 group:
   ```xml
   <cac:BillingReference>
     <cac:InvoiceDocumentReference>
       <cbc:ID>INV-00001</cbc:ID>
       <cbc:IssueDate>2026-01-01</cbc:IssueDate>
     </cac:InvoiceDocumentReference>
   </cac:BillingReference>
   ```
   The `cbc:ID` is the ORIGINAL invoice's `document_number` (BT-25 /
   IBT-025); the `cbc:IssueDate` is its issue date (IBT-026, omitted when
   the original carries none). The group sits before the parties (the UBL
   2.1 element order). Consumers matching credit notes to invoices should
   read `cac:BillingReference/cac:InvoiceDocumentReference/cbc:ID`.

2. **BR-SG-07 in the validation verdict.** The validation that gates
   `POST /api/v1/{org_id}/invoicing/documents/{document_id}/send-invoicenow/` (and
   the validate endpoints) now requires every CreditNote root to carry the
   reference: a reference-less credit note is `is_valid: false` with
   `"BR-SG-07: A CreditNote must carry the original invoice reference
   (cac:BillingReference/cac:InvoiceDocumentReference/cbc:ID)"` in
   `schematron_errors` and the transmission refused with
   `error_code: "VALIDATION_ERROR"`. Invoice roots are unaffected (the
   rule is CreditNote-scoped).

3. **The guarded `cbc:Note` emission (both paths).** A document whose
   `notes` field is non-empty now emits `<cbc:Note>{notes}</cbc:Note>`
   (at most one — the data model carries a single notes field) on the
   invoice AND credit-note paths. Notes-empty documents emit nothing
   (byte-stability). This is the surface the Peppol PINT-SG rule
   BR-111-GST-SG reads (a taxable credit note should carry a reason
   note) — populate `notes` on credit-note creation to satisfy it.

The credit-note PDF (`GET /api/v1/{org_id}/invoicing/documents/{document_id}/pdf/`)
renders the "Original Invoice" block (number · date) in the info section
and titles the document "CREDIT NOTE" (the raw `SALES_CREDIT_NOTE` enum
is retired). Invoice PDFs are unchanged.

## P36 Addendum — the arithmetic-validation contract: the BR-CO calculation rules + the tax-currency/Percent emitted-byte truth (2026-11-28, session 70)

The validation that gates `POST /api/v1/{org_id}/invoicing/documents/{document_id}/send-invoicenow/`
now runs a THIRD layer above the XSD (structure) and the P35 rules (currency
consistency, presence floors): the **BR-CO calculation rules** — the
arithmetic truths a real Peppol access point checks.

**What is now checked (all six rules, both document paths):**

| Rule | The check |
|---|---|
| BR-CO-10 | Σ line `LineExtensionAmount` == the document `LineExtensionAmount` |
| BR-CO-13 | `TaxExclusiveAmount` == `LineExtensionAmount` (the repo's no-allowance/charge form) |
| BR-CO-15 | `TaxInclusiveAmount` == `TaxExclusiveAmount` + `TaxTotal/TaxAmount` |
| BR-CO-16 | `PayableAmount` == `TaxInclusiveAmount` − `PrepaidAmount` |
| BR-CO-14 | `TaxTotal/TaxAmount` == Σ `TaxSubtotal/TaxAmount` |
| BR-CO-17 | each `TaxSubtotal`: `TaxAmount` == `TaxableAmount` × `Percent` / 100, within the per-line rounding allowance (±0.005 × line count — GST is rounded per line to 2dp) |

**The failure contract (unchanged shape, new content):** a document that
violates any rule is `is_valid: false` with the failing rule(s) in
`schematron_errors` (message + location), and the transmission records
`error_code: "VALIDATION_ERROR"` with the rule messages joined — the
operator sees the document's arithmetic defect, not a framework error.

**Two deliberate emitted-byte changes in the InvoiceNow UBL:**

1. `cbc:TaxCurrencyCode` is OMITTED when the tax currency equals the
   document currency (the UBL semantic: the element exists to declare a
   DIFFERENT tax currency). LedgerSG computes tax in the document
   currency, so the element never appears on standard documents. This
   supersedes the P33 note's "TaxCurrencyCode stays SGD by design" — the
   pre-P36 behaviour declared SGD on a USD document whose tax amounts
   carried `currencyID="USD"` (internally inconsistent UBL).
2. `cbc:Percent` carries the canonical Decimal form (`"9"`, `"7"`,
   `"8.75"`, `"0"`); the pre-P36 float formatting emitted
   `"7.000000000000001"` for the 7% rate rows.

**Verified live on the demo substrate:** all real demo documents (invoice
AND credit note) validate clean with the arithmetic layer ON; the three
tampered-total controls (TaxInclusive +500, a line amount ×3, a subtotal
tax ×2) each fail with the expected BR-CO rules named.

## P35 Addendum — the validation-contract truth: the Schematron business-rule layer + the VALIDATION_ERROR failure contract (2026-11-28, session 68)

**Two contract-visible changes (byte-identical on clean documents; a
document that violates a business rule is now refused — the intended
posture, previously impossible because the layer was decorative):**

### 1. The InvoiceNow validation verdict folds the business-rule layer

The validation that gates the transmission path (Step 3 of
`_execute_transmission`) now runs a Schematron business-rule check ABOVE
the XSD structural check. Both layers run on every candidate document:

| Rule | What it enforces |
|:---|:---|
| BR-SG-01 | The root element is an Invoice or a CreditNote |
| BR-SG-02 / BR-SG-03 | The document carries `cbc:ID` and `cbc:IssueDate` |
| BR-SG-04 | `cbc:DocumentCurrencyCode` is an uppercase 3-letter code (the ISO-4217 shape; the VOCABULARY check lives at the input surfaces — the P34 contract) |
| BR-SG-06 | **Every amount element's `currencyID` equals the document's `DocumentCurrencyCode`** — the cross-element consistency a structural XSD cannot express (a USD document claiming an SGD amount is internally inconsistent UBL and is refused) |
| BR-SG-05 | The document carries at least one line |

The rules live in `apps/peppol/schemas/PINT-UBL-validation.sch` (the true
ISO Schematron `dsdl` namespace, the `xslt` query binding, deterministic
XPath 1.0). The failed rules surface in the validator result as
`schematron_errors` — a list of `{"message": ..., "location": ...}`
dicts carrying the rule ID and text. `is_valid` is true only when BOTH
`schema_errors` and `schematron_errors` are empty. A `.sch` that fails
to load reports an error and refuses the document (the fail-closed
posture, mirroring the XSD load-failure contract).

### 2. The transmission failure contract: VALIDATION_ERROR with the real messages

`POST /api/v1/{org_id}/invoicing/documents/{document_id}/send-invoicenow/` on an
invalid document: the transmission log records `status` from the mapped
`VALIDATION_ERROR` (typically FAILED), `error_code: "VALIDATION_ERROR"`,
and `error_message` = the REAL schema/schematron messages joined with
`; `. Pre-P35 the message join raised `TypeError` on the real error
shape and the log recorded `INTERNAL_ERROR` carrying the Python error
string — an operator saw the framework's crash, not the document's
defect.

Notes for CLI operators:

- On clean documents every rendered byte is unchanged — the P35
  verification re-ran the live contracts on the SGD demo substrate and
  confirmed both document types validate clean with the business-rule
  layer ON (the invoice XML from a real APPROVED document:
  `is_valid=True`, 0 schema errors, 0 schematron errors).
- The arithmetic rules (sum of line net amounts, payable = tax-inclusive
  − prepaid) are deliberately NOT in this rule set — honest XPath 1.0
  arithmetic over NUMERIC(19,4) decimal strings needs its own careful
  specification; they stay registered, not faked.


---

## P95 Addendum (2026-12-05) — the statutory-currency truth

**No new or changed endpoints.** Two behavior corrections a caller must know:

1. **GST F5 box amounts are SGD (the organisation base currency)** — the
   F5 computation aggregates the SGD base columns (`base_line_amount` /
   `base_gst_amount`, stamped at approval) for foreign-currency
   documents (audit A01: pre-P95 the boxes mixed the document currency —
   a USD invoice's Box 1 was its USD amount).
2. **Reverse-charge purchases feed Boxes 1/6/14** — an RS-coded
   purchase's net value now enters Box 1 and Box 14, and its GST enters
   Box 6 and (when entitled) Box 7 (IRAS: the Box 14 value is included
   in Box 1) — pre-P95 it fed Boxes 5/7/14 only.

The PINT-SG XML identity also moved (ProfileID
`urn:peppol:bis:billing`; the Singapore tax categories
SR/ZR/ESN33/OS/SRRC… — audit A03), and the invoice PDF for a
foreign-currency document shows the document-currency total, the SGD GST
and the exchange rate (A06).

## P96 Addendum (2026-12-05) — the historical-rate truth + the privilege seam

Two behavioral corrections a caller must know (the endpoint set, the
shapes and the env knobs are otherwise UNCHANGED):

1. **The membership mutations carry the actor-hierarchy guard (audit
   A09).** `POST /members/`, `PATCH /members/{id}/` and
   `DELETE /members/{id}/` (and the email-invitation grant) enforce the
   rank contract: only an Owner may assign or revoke the Owner role;
   nobody may assign a role above their own rank; nobody may change or
   revoke a member who outranks them. The typed error is
   `400 {"error":{"code":"role_hierarchy","message":…}}`. The
   last-Owner guard (`last_owner`) is unchanged.
2. **The document GST calculate endpoint resolves the rate server-side
   (audit A10 / report-2 H-01).** `POST /api/v1/{org_id}/gst/calculate/document/`
   accepts the ADDITIVE optional `issue_date` (top level, default
   today) and per-line `tax_code_id`: a code-carrying line's rate comes
   from the tax-code row in force on that date — never the silent 9%
   default. A client-sent per-line `rate` that disagrees with the
   resolved rate → `400 rate_mismatch`; a code not in force on the
   date → `400 tax_code_not_effective`. Lines without a code keep the
   explicit-rate/default-rate contract (pure-arithmetic previews).

Every membership mutation (invite/accept/revoke/role-change, and the
email-invitation grant/claim) now lands in the immutable
`audit.event_log` — invisible to callers; the compliance surface.
Re-validated against the live stack: pytest 1496 · vitest 845 ·
e2e:full 63/63.


## P97 Addendum (2026-12-05) — the egress seam + the registered format sweep

One behavioral correction a caller must know (the endpoint set, the
shapes and the env knobs are otherwise UNCHANGED):

1. **The banking CSV import reports its duplicates** —
   `POST /api/v1/{org_id}/banking/bank-transactions/import/`'s response
   envelope gains the ADDITIVE `duplicates` array (the first 20
   skipped-duplicate rows, `Row N: duplicate of transaction <id> …`).
   The row identity is `(account, date, amount, reference)` — the
   bank's own reference — with the description fallback for
   reference-less exports (the pre-P97 description key wrongly
   skipped same-day same-amount rows with DISTINCT references and
   wrongly imported re-exports with edited narratives).

The Peppol changes are operator-facing only: the AP-secret envelope
(`AP_ENCRYPTION_KEY` — a Fernet key; the stored
`access_point_api_key` is sealed at write, unsealed at the egress
moment; legacy plaintext rows keep transmitting) and the egress
allow-list (`AP_URL_ALLOWLIST` — the transmission egress only ever
contacts the documented Access Point hosts, fail closed). The CSP
enforcing flip (A20) is a production-headers posture. Re-validated
against the live stack: pytest 1511 · vitest 845 · e2e:full 63/63.

## P98 Addendum (2026-12-06) — the golden-test batch + the Docker agent ergonomics

The P98 sprint is behavioral at the FX/reporting seams (the endpoint
set and the env knobs are UNCHANGED); callers reading FX books must
know two truths:

1. **The realized FX difference now actually lands in the P&L.** The
   recognition entry's balancing leg restores the AR/AP CONTROL
   account (the pre-P98 shape posted it on the FX account itself —
   `Dr 7500 x / Cr 7500 x` — so the P&L impact netted to zero and the
   control account carried the residual as a phantom credit/debit).
   After a foreign-currency settlement: the AR/AP control nets to
   zero, `7500 Foreign Exchange Gain` / `8100 Foreign Exchange Loss`
   carries exactly the realized difference, and `payment.fx_gain_loss`
   is the same value (positive = gain — for a MADE payment the sign is
   booked_base − payment_base: paying more base than booked is a LOSS).
2. **`PAYMENT_MADE` now recognizes FX like its RECEIVED twin** — a
   made payment's `fx_gain_loss` was hardcoded `0.0000` pre-P98; the
   recognition entry posts on the AP side symmetrically.
3. **The trial balance and the account balances are now aggregated in
   the ORGANISATION BASE CURRENCY** (the schema's own
   `base_debit`/`base_credit` "for reporting" columns — pre-P98 the
   sums read the transaction-currency `debit`/`credit` columns, so an
   FX book's trial balance mixed USD amounts with SGD amounts while
   the report was labelled in the base currency). SGD-only books are
   byte-identical (rate 1 ⇒ base == transaction per line). The
   fiscal-close contract is published and pinned: close posts NO
   journal — a flag-flip hard lock; the books carry their balances
   forward.
4. **The Docker contained stack gains the agent ergonomics**
   (`backend_api_service_docker.sh` v2.3.0): `seed` (the canonical
   demo substrate through the published API) + `manage CMD` (any
   manage.py command inside the api container) — the turnkey
   `up && seed && smoke` path; the api service's own compose
   healthcheck gates `up --wait`; the health check now asserts BOTH
   dev databases carry the 31 SQL-First domain objects.

Re-validated against the live stack: pytest 1526 · vitest 845 ·
e2e:full 63/63 · mobile-nav 17/17 + translate (the thirty-sixth
consecutive sprint, no TailwindCSS v4 bug) · rls_smoke 13/13.

## P102 Addendum (2026-12-06) — the PDPA batch: consent records, the DNC clearance seam, the subject-access export, the erasure, the role masking

**Scope:** the 2026-12-05 audit report 2's M-03 ("No dedicated PDPA surface evidenced") — no consent/DNC records, no subject-access export, no masking policy, no retention schedule, while contacts hold names, emails, addresses, UENs. Closed by the P102 batch (schema v1.2.11, `core.consent_record` + the `do_not_contact` + `can_view_contact_pii` columns). Full contract: `docs/PDPA_RETENTION_MATRIX.md` (the inventory + the retention/erasure schedule + the operator's DNC/DPO duties).

### 1. The consent lifecycle (the consent-obligation seam)

```bash
# grant (can_manage_org) — one live consent per (contact, purpose, channel);
# a fresh grant supersedes the live predecessor
POST /api/v1/{org_id}/invoicing/contacts/{contact_id}/consents/
{"purpose": "MARKETING", "channel": "EMAIL", "source": "web-form"}
→ 201 {"id": "…", "purpose": "MARKETING", "channel": "EMAIL",
       "granted_at": "…", "source": "web-form",
       "withdrawn_at": null, "withdrawn_reason": "",
       "superseded_at": null, "is_live": true}

# the history (any org member) — live first, then closed
GET /api/v1/{org_id}/invoicing/contacts/{contact_id}/consents/
→ 200 {"results": […], "count": N}

# withdraw (can_manage_org) — a record, never a delete
POST /api/v1/{org_id}/invoicing/contacts/{contact_id}/consents/{consent_id}/withdraw/
{"reason": "customer called to opt out"}
→ 200 (the row with withdrawn_at stamped)
```

Typed errors: the unsupported purpose/channel → 400 (`unsupported consent purpose/channel`); the missing row → 404.

### 2. The DNC clearance probe

```bash
GET /api/v1/{org_id}/invoicing/contacts/{contact_id}/marketing-clearance/?channel=SMS
→ 200 {"contact_id": "…", "channel": "SMS", "cleared": false,
       "reasons": ["consent_missing"],
       "consent_granted": false, "do_not_contact": false}
```

The two-source gate: a live MARKETING consent for the channel AND the contact's `do_not_contact` flag unset. The Singapore DNC Registry consultation itself is the operator's statutory duty (documented in the matrix); this seam carries the org-side truth the check starts from.

### 3. The subject-access export (the access + portability surface)

```bash
POST /api/v1/{org_id}/pdpa/subject-access/
{"email": "the.person@example.com"}
→ 200 {"email": "…", "generated_at": "…", "count": 1,
       "subjects": [{"contact": {…the full PII profile…},
                     "consents": […], "documents": […], "payments": […]}]}
```

POST never GET (the identifier never lands in a URL or the audit `request_path`); `can_export_data`-gated; ALWAYS-CALM (a stranger's email → the same 200 with `count: 0` and an empty `subjects` array — no enumeration). Each matched contact emits one `DATA_EXPORT` audit row.

### 4. The retention-floor-aware erasure

```bash
POST /api/v1/{org_id}/invoicing/contacts/{contact_id}/erase/
{}
→ 200 {"message": "Contact PII redacted …", "contact": {"id": "…",
        "name": "Anonymised 681c4ff2", "is_active": false}}
```

The IRAS 5-year floor keeps `uen`, `gst_reg_number`, `peppol_id` and every anchored financial row; the `DATA_ERASE` audit row carries the redacted field LIST, never the values; idempotent-calm on re-erase (one audit row, never two).

### 5. The role-based PII masking

The Viewer system role (and any custom role with `can_view_contact_pii: false`) reads MASKED contact email/phone/fax on the list AND the detail: `"a***@example.com"`, `"9****567"`. The write path rejects values containing `*` (the masked-echo guard — a masked read echoed back through PATCH is a 400 naming the field).

### 6. The retention purge (the first enforced matrix row)

The daily `pdpa-token-purge` beat task deletes `password_reset_token` + `email_verification_token` rows expired more than 30 days past (the SECURITY DEFINER `core.purge_expired_pdpa_tokens` is the only DELETE path — the runtime role never deletes capability rows directly).


## P101 Addendum (2026-12-06) — the account-security batch: password reset, email verification, account lockout, the rate-limit keying fix

The P101 sprint is behavioral at the AUTH seam (four new endpoints on
the auth namespace, one ADDITIVE user-object field, one new typed login
error — every existing payload shape is unchanged). Four caller-visible
truths:

1. **The reset request is always-calm.**
   `POST /api/v1/auth/password-reset/` with `{"email": "..."}` answers
   the IDENTICAL 200 —
   `{"message": "If that email is registered, a password reset link
   has been sent"}` — for a registered and an unregistered address
   alike (no user enumeration). A registered, ACTIVE user gets the
   single-use 30-minute token by email (the raw token exists ONLY in
   the delivered email — never in any API payload; the console backend
   in dev prints it to the server log, the locmem outbox under pytest).
   A FRESH request revokes the outstanding predecessor: one live token
   per user (the predecessor's confirm then answers the typed 400
   `token_revoked`).
2. **The reset confirm is the full recovery.**
   `POST /api/v1/auth/password-reset/confirm/` with
   `{"token": "...", "new_password": "..."}` (the same 12-character
   floor and validator set as registration): the confirm changes the
   password, stamps `password_changed_at`, **revokes every outstanding
   refresh token for the user** (the H-05 doctrine — every browser
   session and API token dies with the old credential), and clears any
   account lockout. The typed 400 codes: `token_not_found`,
   `token_revoked` (superseded), `token_used` (replay),
   `token_expired` (past the 30-minute window), `password_policy`
   (the validator suite, including the user-similarity validators).
3. **The email-verification soft flag.**
   Registration mints the first verification email (the register
   response is unchanged); `POST /api/v1/auth/verify-email/` with
   `{"email": "..."}` is the calm re-send (nothing is delivered for a
   stranger or an already-verified address); `POST
   /api/v1/auth/verify-email/confirm/` with `{"token": "..."}` stamps
   `email_verified_at` (a single-use 24-hour token; the same typed 400
   family on failure). The user object — the register/login responses
   and `/auth/me/` — carries the ADDITIVE `email_verified` boolean.
   Login is unchanged BY DESIGN, and — since P196 — the calm register
   mints no tokens at all (the login ceremony is the minting step; the
   soft-flag contract; the flag surfaces for consumers that read it).
4. **The lockout and the keying.** The login endpoint's typed error
   vocabulary gains `account_locked`: five consecutive failed logins
   lock the account for fifteen minutes (the message carries the
   remaining minutes — e.g. "Account locked. Try again in 15
   minutes."); a locked account refuses even the CORRECT password; a
   success or a lock expiry resets the window; the `ACCOUNT_LOCKED`,
   `PASSWORD_RESET` and `EMAIL_VERIFIED` rows land in the immutable
   audit trail. The rate limits: `PASSWORD_RESET_RATELIMIT_IP` (5/hour
   production), `PASSWORD_RESET_CONFIRM_RATELIMIT_IP` (10/hour),
   `VERIFY_EMAIL_RATELIMIT_IP` (5/hour) — the same settings-knob
   family as the login limits; and the ip KEYING is now
   deployment-configurable (`RATELIMIT_IP_META_KEY` — set it to
   `common.ratelimit.client_ip_from_trusted_proxy` behind exactly one
   trusted reverse proxy; the default stays REMOTE_ADDR, the
   spoof-resistant posture — a client-supplied X-Forwarded-For is
   ignored).

The e2e proof lives in `apps/web/e2e/password-reset.spec.ts` (the
token read from the dev-server console log — the real delivery channel
— the browser login with the new password, the replay refusal, the
lockout alert); the pytest contract in
`tests/security/test_account_security_p101.py` (28 cases).

---

## P100 Addendum (2026-12-06) — the number-at-approval batch: the legal number lands at APPROVED

The P100 sprint is behavioral at the documents seam (the endpoint set,
the payload SHAPES and the env knobs are UNCHANGED — `document_number`
is the same field with new VALUE semantics). Four caller-visible
truths:

1. **A DRAFT fiscal document carries a non-legal reference.**
   `POST /api/v1/{org_id}/invoicing/documents/` for the six FISCAL
   types (SALES_INVOICE, SALES_CREDIT_NOTE, SALES_DEBIT_NOTE,
   PURCHASE_INVOICE, PURCHASE_CREDIT_NOTE, PURCHASE_DEBIT_NOTE)
   returns `document_number` = `DRAFT-<hex12>` (e.g.
   `DRAFT-8f3a2b1c4d5e`) and consumes NOTHING from the legal
   sequence — an abandoned draft can never leave a gap in the issued
   series (IRAS: tax invoices serially numbered, gaps explainable;
   voids-after-issue retain their numbers, as before).
2. **The approval allocates the legal number.**
   `POST /api/v1/{org_id}/invoicing/documents/{id}/approve/` (and
   the generic status transition to APPROVED) allocates the next
   number from the sequence (`INV-00001` …) inside the same
   transaction, BEFORE the journal posting — the entry narration
   carries the legal number. The response's `document_number` is
   the legal number from approval on; APPROVED/settled documents
   always carry it.
3. **Quotes and purchase orders keep creation-time numbering.**
   A SALES_QUOTE arrives as `QT-00001` at creation (its number is
   the customer-facing identifier by design; no IRAS seriality duty
   attaches to a quotation); the quote→invoice conversion creates a
   DRAFT invoice carrying its reference until the user approves it,
   and the invoice's `reference` field carries `Quote QT-…`.
4. **The payment allocator refuses an unissued SENT document.** A
   SENT row still carrying its reference (the pre-approval
   DRAFT→SENT path) is refused with the typed 400 "not yet issued"
   — money settles only against issued documents (the pre-P100
   world held this by construction; every SENT then carried its
   creation-time number).

Re-validated against the live stack: pytest 1547 · vitest 849 ·
e2e:full 63/63 · mobile-nav 17/17 + translate (the thirty-eighth
consecutive sprint, no TailwindCSS v4 bug) · rls_smoke 13/13.

## P99 Addendum (2026-12-06) — the F5 completion batch: the 21-box form + the whole-dollar filing presentation

The P99 sprint is behavioral at the gst-returns seam (the endpoint set
and the env knobs are UNCHANGED). Three caller-visible truths:

1. **The F5 detail payload carries all 21 boxes of the current IRAS
   F5 form.** `GET /api/v1/{org_id}/gst/returns/{id}/` → `boxes`
   gains six ADDITIVE keys: `box16_lvg_marketplace` (the value of
   imported low-value goods supplied as a redeliverer /
   electronic-marketplace operator on behalf of third-party
   suppliers), `box17_lvg_own_supply` (the filer's own imported LVG
   supplies), `box18_net_gst_copy` (net GST per Box 8 — DERIVED),
   `box19_deferred_import_gst` (deferred import GST payable),
   `box20_total_tax` (Box 18 + Box 19, the total tax — DERIVED), and
   `box21_imports_under_scheme` (the value of goods imported under
   the scheme). Compute writes the derived pair; the four manual boxes
   stay 0 until captured at filing.

2. **The `file` endpoint's box allow-list gains the four manual
   boxes.** `POST /api/v1/{org_id}/gst/returns/{id}/file/` with
   `boxes: {box16_..., box17_..., box19_..., box21_...}` + the
   mandatory `override_reason` (the A11 evidence capture) files them;
   `box20` follows the filed `box19` (the derived pair is recomputed
   server-side after the overrides — exactly the box4/box8 doctrine).
   A filer-supplied `box18`/`box20` is refused (400 invalid box name
   — derived boxes are never filer-settable).

3. **The detail payload additionally carries `filing_amounts` — the
   whole-dollar FILING presentation.** IRAS filing practice: the
   non-tax VALUE boxes (1, 2, 3, 4, 5, 9, 10, 11, 12, 13, 14, 15,
   16, 17, 21) are filed in whole dollars — cents dropped toward
   zero, never rounded — while the tax boxes (6, 7) keep their exact
   figures (IRAS's literal text: only Boxes 6 and 7 carry cents).
   `boxes` keeps the exact subledger figures; `filing_amounts` is
   what the filer transcribes onto the myTax form (e.g. a stored
   1234.56 → `"1234"`; 0.99 → `"0"`). Box 4's filing figure is the
   SUM of the truncated Boxes 1+2+3 (the myTax auto-sum identity —
   the form derives Box 4 from the entered whole-dollar components,
   so the presentation matches what myTax itself will show). The
   detail + list payloads also carry `filing_late` (a derived
   boolean: TRUE exactly when the return is unfiled AND past its
   filing_due_date — the disclosure flag; IRAS assesses the
   penalties themselves), and the statutory `warnings` list gains the
   cross-box containment entries (15/16/17 vs Box 1, 9 vs Box 5,
   10/11/12 vs Box 7) when a component exceeds its container —
   disclosure, never a filing refusal; verify the figures or attest
   the override with workings in the reason.

The DB enforces the derived identities above DRAFT (chk_box18_net:
box18 = box8; chk_box20_total: box20 = box18 + box19) — the same
status-gated discipline box4/box8 have carried since the schema's
first release. Schema v1.2.8; e2e credential knob: the
`test:e2e:full` runner now mints per-run credentials (L-04) — the
E2E_DEMO_* trio is documented in the web template.

Re-validated against the live stack: pytest 1536 · vitest 849 ·
e2e:full 63/63 (under the per-run generated credentials) ·
mobile-nav 17/17 (the thirty-seventh consecutive sprint, no
TailwindCSS v4 bug) · rls_smoke 13/13.

## P103 Addendum (2026-12-06) — the IRAS-ack reconciliation + the hash-anchored export

**Scope:** the 2026-12-05 audit report 2's M-08 ("IRAS acknowledgment
reconciliation not evidenced") + M-07's remainder (the platform-wide
matrix rows + "hash-anchored exports") + M-06's DDL hygiene — closed by
the P103 batch (schema v1.2.12: the `PEPPOL_ACK` audit word + the
entity-whitelist entry + the dead-DDL removal — NO new tables).

### POST /api/v1/{org_id}/peppol/acks/ — the IRAS/MLR acknowledgment ingest

The operator's AP relay (or an agent driving the API) posts the
acknowledgment; the transmission log reconciles. Manager-gated
(`can_manage_org` — the Peppol settings PATCH precedent); typed
serializer.

```bash
# by the AP message id, with the IRAS reference riding the payload
curl -s -X POST "http://localhost:8000/api/v1/$ORG/peppol/acks/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"peppol_message_id": "<uuid>", "decision": "ACCEPTED",
       "iras_submission_id": "IRAS-REF-0001"}'

# by the IRAS reference alone
curl -s -X POST "http://localhost:8000/api/v1/$ORG/peppol/acks/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"iras_submission_id": "IRAS-REF-0002", "decision": "REJECTED",
       "reason": "schema violation in UBL line 4"}'
```

- **The reference contract:** exactly one LOOKUP key required —
  `peppol_message_id` or `iras_submission_id`; both may ride one
  payload (the message id is the lookup, the IRAS reference the
  stamp). Cross-wired pairs resolving to DIFFERENT transmissions →
  the typed 400 `ack_reference_conflict`. Neither → 400.
- **The decisions:** `ACCEPTED` → the log lands `DELIVERED` (a
  TRANSMITTING row included); `REJECTED` → `REJECTED`. The stamps:
  `mlr_status` (the decision, or the provided MLR status
  vocabulary), `mlr_received_at`, `response_at`, and
  `iras_submission_id` (the column's first-ever writer).
- **Idempotent-calm:** re-posting the same decision + reference
  returns the same 200 with `"idempotent": true` — the original
  `mlr_received_at` unchanged, NO second `PEPPOL_ACK` audit row. A
  CHANGED decision supersedes (a second audit row).
- **The calm unknown:** a reference matching nothing → the 404
  `{"error": {"code": "ack_not_found"}}` (no enumeration of what was
  transmitted).
- **The audit row:** `PEPPOL_ACK` on `gst.peppol_transmission_log`
  (the log's own org-bearing row is the org source — the append-only
  5-year trail carries the decision + the IRAS reference + the reason).

### GET /api/v1/{org_id}/peppol/exception-queue/ — the unreconciled set

Any org member. Live-derived (no state column): the three classes —
`ACK_OVERDUE` (DELIVERED, no ack row, older than the 3-day SLA),
`STUCK_TRANSMITTING` (TRANSMITTING older than 24h),
`REJECTED_UNACTIONED` (an AP-level reject with no ack row). Every
entry carries `age_days`; the floors ride the envelope; the
reconciled row (an ack ingested) leaves the queue. The
`peppol-ack-sla-sweep` beat task (the FIFTH seed) counts the overdue
class per org daily and logs the SLA alert.

```bash
curl -s "http://localhost:8000/api/v1/$ORG/peppol/exception-queue/" \
  -H "Authorization: Bearer $TOKEN"
# {"results": [...], "count": 3, "ack_sla_days": 3,
#  "stuck_transmitting_hours": 24,
#  "classes": {"ACK_OVERDUE": 1, "STUCK_TRANSMITTING": 1,
#              "REJECTED_UNACTIONED": 1}}
```

### The subject-access export's integrity block (M-07b)

`POST /api/v1/{org_id}/pdpa/subject-access/` now returns the
ADDITIVE `integrity` block — the SHA-256 digest of the canonical JSON
of the `subjects` list (sorted keys, compact separators). The same
digest is anchored in the append-only `DATA_EXPORT` audit row: a
later dispute re-derives it from the payload
(`SubjectAccessService.verify_subject_access_export(subjects,
digest)`) and compares with the trail's anchor. The stranger's
export digests its empty list — the always-calm shape holds. The
web PrivacyCard renders the digest line.

### The M-06 schema hygiene (operator-visible truth)

`database_schema.sql` v1.2.12: the two dead duplicate policy DDL
blocks are REMOVED (§12's organisation special-case — superseded by
§17's hardened set on every load; §18's verbatim event_log repeat).
A fresh load lands the IDENTICAL end-state (34 domain objects / 113
policies — the upgrade ladder's v1.2.11 → v1.2.12 row documents the
in-place path). The standing single-source drift gate
(`tests/security/test_schema_rls_generator_drift_p103.py`) pins: one
`CREATE POLICY` per (name, table), the §12 generator's list disjoint
from the hand-written targets, every live `org_id` table
RLS-enabled+forced+policed, and the two action-CHECK word lists
equal.

## P104 Addendum (2026-12-06) — the admin unlock console + the PDPA s26 breach-log + the web re-send surface

**Scope:** the P103 forward register's items — the admin unlock
console (the P101 lockout's operator recourse), the
breach-notification surface (audit report 2's PDPA-03 "breach
readiness" remainder; the PDPA s26 record surface), and the web
re-send surface (the verify-email landing's false affordance
retired) — closed by the P104 batch (schema v1.2.13: the
`core.pdpa_breach_log` table + the `ACCOUNT_UNLOCKED` /
`PDPA_BREACH_LOGGED` / `PDPA_BREACH_UPDATED` audit words + the
entity-whitelist entry).

### POST /api/v1/{org_id}/members/{membership_id}/unlock/ — the admin unlock console

The operator's recourse for a locked-out member (five wrong
passwords lock an account for fifteen minutes — the P101 gate;
before P104 the ONLY unlock path was the expiry). Manager-gated
(`can_manage_users`); the actor may not unlock THEMSELVES (the
lockout is the credential-stuffing defense — a self-unlock through
an authenticated session is a lower bar than the login gate).

```bash
curl -s -X POST "http://localhost:8000/api/v1/$ORG/members/$MEMBERSHIP_ID/unlock/" \
  -H "Authorization: Bearer $TOKEN"

# 200 {"user_email": "locked@company.sg", "was_locked": true,
#      "user_locked": false, "user_locked_until": null}
# 403 permission_denied (a Viewer)
# 404 not_found (a foreign org's membership id)
# 400 self_unlock_refused (the manager's own account)
```

The `ACCOUNT_UNLOCKED` audit row lands on the core.app_user auth
shape. The roster's `MembershipSerializer` now carries the read-only
`user_locked` / `user_locked_until` fields — the web members card
renders the Locked badge + the honest Unlock confirm dialog from
that state (the affordance is state-derived, never decorative).

### POST /api/v1/{org_id}/pdpa/breach-log/ + GET — the PDPA s26 record surface

The DPO-operator console: a suspected data breach is logged OPEN at
discovery (the s26A classes + the significant-scale count). The
platform records the operator's assessment — it does NOT detect
breaches (the honest scope; the detection class is a tenant-side
process). Write `can_manage_org`-gated; the list is any member.

```bash
# log a suspected breach (the discovery clock is the operator's own)
curl -s -X POST "http://localhost:8000/api/v1/$ORG/pdpa/breach-log/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"discovered_at": "2026-12-01T09:30:00Z",
       "breach_class": "UNAUTHORISED_DISCLOSURE",
       "affected_count": 4,
       "description": "Misdirected monthly statement envelope.",
       "containment_action": "Recalled; recipient confirmed destruction."}'

# the org-scoped newest-first list (any member)
curl -s "http://localhost:8000/api/v1/$ORG/pdpa/breach-log/" \
  -H "Authorization: Bearer $TOKEN"
# {"results": [...], "count": 1} — every row carries is_significant_scale
# (the >= 500 PDPC test on affected_count)
```

### PATCH /api/v1/{org_id}/pdpa/breach-log/{id}/ — the s26B assessment

The assessment stamps the outcome + the two notification-duty
stamps; a CHANGED outcome supersedes and re-audits (the P103
ack-ingest doctrine); the record is KEPT either way (the assessment
record survives a not-notifiable conclusion — PDPA's own
record-keeping duty).

```bash
curl -s -X PATCH "http://localhost:8000/api/v1/$ORG/pdpa/breach-log/$ID/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"assessment_outcome": "NOTIFIABLE_PDPC",
       "pdpc_notified_at": "2026-12-02T10:00:00Z"}'
# 200 — status moves OPEN -> ASSESSED; PDPA_BREACH_UPDATED re-audited
```

### The web re-send surface (no new endpoint — the first web consumer)

`POST /api/v1/auth/verify-email/` (the P101 always-calm contract)
gains its first web consumer: the verify-email landing page's
failed state (a dead/expired link) now carries the inline re-send
form — the email input + the Re-send button render the identical
200 copy whether or not the address is registered. The prior copy
("Sign in and request one from your profile") was a FALSE
affordance — the profile surface has no such control.

## P106 Addendum (2026-12-06) — the GL-truth posting contract + the Peppol identity + the audit diff

**Scope:** the two 2026-12-06 independent audits' validated register —
audit 1's H-01/H-02/M-01 (the GL↔F5 posting truth, Verified by the
audit's own execution) + M-05 (the Peppol participant identity), audit
2's H-05 (the audit-trail diff) + H-04 part 1 (the serializer's exact
balance) + L-01/L-02 hardening + the H-06 rotation soak. Schema
v1.2.14 (the audit-trail diff batch — NO new tables or policies: 35
objects / 117 policies unchanged).

### The GST posting contract (RC + non-claimable purchases) — behavioral

The approval of a purchase document now posts through the claimability
split. For a line whose tax code `is_reverse_charge` (the `RS` seed):

```
Dr  expense (the net)            1000.00
Dr  1600  GST Input (claimable)    90.00
Cr  2600  GST Output (RC)          90.00   ← the self-charge, BOTH sides
Cr  2100  AP (NET only)          1000.00   ← the supplier never charged the GST
```

For a line whose tax code is non-claimable (`BL`, `TX-E`):

```
Dr  expense (net + the blocked GST)   109.00   ← the GST is a COST
Cr  2100  AP                          109.00
(no 1600 line — blocked input tax is not a receivable from IRAS)
```

The GL↔F5 reconciliation is now a standing invariant:
`∑GL(1600) == Box 7` · `∑GL(2600) == Box 6` ·
`∑GL(1600) − ∑GL(2600) == −Box 8` · AP is net for RC documents ·
F5 Box 13 excludes reverse-charged purchases (a purchase is not
revenue). Purchase credit notes keep the reversal symmetry. Sales
documents are unchanged. Already-posted pre-P106 documents are
historical entries (immutable by doctrine — the correction class for
them is a reversal, per the platform's own rule).

### The Peppol participant identity — behavioral

`_map_supplier`'s derivation is `org.peppol_participant_id or
(f"0195:SGUEN{org.uen}" if org.uen else None)`:

- an org with an explicit `peppol_participant_id` now keeps it even
  when `uen` is empty (the pre-P106 precedence dropped it — a null
  endpoint on every generated invoice for exactly those orgs);
- the UEN fallback renders IMDA's Singapore form `0195:SGUEN<UEN>`
  (e.g. `0195:SGUEN201912345A`; the unprefixed `0195:<UEN>` is not an
  addressable endpoint).

The XML generator's `ProfileID` is a server-side constant
(`urn:peppol:bis:billing`) — a hand-built `mapped_data` payload can no
longer downgrade the document to a non-PINT profile.

### The audit-trail diff — schema v1.2.14

`audit.append_event` (the SECURITY DEFINER writer behind
`AuditEventLog.emit`) computes `changed_fields` from its old/new
payloads — keys whose values differ; single-sided payloads land `[]`.
The column is `NOT NULL DEFAULT '{}'`. The practical contract for
`GET /api/v1/{org_id}/audit-log/` consumers: **`changed_fields` is
always an array** (the P105 defensive `?? []` render remains as
defence-in-depth, but the data no longer carries NULL rows).

### The hardening pair

- `DELETE /api/v1/{org_id}/` (the org deactivate) returns a bodyless
  `204` — the pre-P106 response carried a JSON body with a 204 status
  (RFC 9110 §9.3.5 forbids it; clients and proxies may drop or choke).
- The journal-entry create validation is EXACT-balance: an entry whose
  debits and credits differ at all (the pre-P106 tolerance waved up to
  0.0001) now fails validation with the same typed 400 the service
  layer produces — never a 500-class COMMIT failure.
- The CSP report endpoint (`POST /api/v1/security/csp-report/`)
  enforces an 8 KB body cap and logs a whitelisted field subset
  (`document-uri`, `violated-directive`, `effective-directive`,
  `blocked-uri`, `status-code`) — never the raw payload. The response
  stays the calm 204 on every path.

### The Docker cloud pair (orchestrator-level, not Django settings)

```
LEDGERSG_DOCKER_API_BIND=0.0.0.0 ./backend_api_service_docker.sh up
LEDGERSG_API_URL=http://<cloud-host>:8000 ./backend_api_service_docker.sh seed|smoke|health
```

The api port binds loopback by default (audit 1's L-04); the
`LEDGERSG_API_URL` knob drives the agent-facing commands against a
remote stack.

## P105 Addendum (2026-12-06) — the audit-log read + the user-session surfaces + the DPO web console

**Scope:** the P104 forward register's items — the DPO web console
for the breach log (the P104-B API's first web consumer — no new
endpoint), the audit-log read surface (the FIRST reader of
`audit.event_log`), and the user-session read surface (the
"where am I signed in" console) — closed by the P105 batch. NO
schema change (v1.2.13 stays: 35 domain objects / 117 policies); all
three read surfaces consume existing infrastructure.

### GET /api/v1/{org_id}/audit-log/ — the audit-trail read surface

The governance console: the org's immutable event trail (append-only
— corrections are reversals, never edits). `can_manage_org`-gated
(the trail carries user emails, IP addresses, request paths — the
manager-scoped read is the honest cut); the P24 pagination contract
rides the view; the filters are `?action=` and `?entity_table=`.

```bash
# the newest-first page (limit absent = the full {results, count} set)
curl -s "http://localhost:8000/api/v1/$ORG/audit-log/?limit=10&offset=0" \
  -H "Authorization: Bearer $TOKEN"
# {"results": [{"id": 42, "action": "APPROVE",
#               "entity_schema": "invoicing", "entity_table": "document",
#               "entity_id": "...", "actor_email": "ops@company.sg",
#               "changed_fields": ["status", "total"],
#               "ip_address": "...", "user_agent": "...",
#               "request_path": "...", "old_data": {...}, "new_data": {...},
#               "created_at": "..."}],
#  "count": 12, "next": "...?limit=10&offset=10", "previous": null}
# 403 permission_denied (a member without can_manage_org)

# filtered to one action / one entity table
curl -s "http://localhost:8000/api/v1/$ORG/audit-log/?action=VOID&entity_table=document" \
  -H "Authorization: Bearer $TOKEN"
```

The scoping truths: another org's rows never reach the response (the
service-level org filter — defense-in-depth alongside the §17 SELECT
policy that already scopes org reads); NULL-org pre-auth rows (the
pre-org LOGIN/LOGOUT emissions) are excluded by construction. The
schema's own §17 comment ("no API endpoint reads audit.event_log —
verified") is corrected in the same batch — the first reader has
arrived.

### GET /api/v1/auth/sessions/ — the user-session read surface

The caller's OWN active sessions (self-scoped by construction — no
other user's token ever lists): the outstanding refresh tokens, only
the not-yet-blacklisted rows.

```bash
curl -s "http://localhost:8000/api/v1/auth/sessions/" \
  -H "Authorization: Bearer $TOKEN"
# {"results": [{"jti": "...", "created_at": "...", "expires_at": "...",
#               "is_current": true},
#              {"jti": "...", "created_at": "...", "expires_at": "...",
#               "is_current": false}],
#  "count": 2}
```

The `is_current` marker derives from the browser's own HttpOnly
refresh cookie (the `/api/v1/auth/` path the cookie's contract
already serves — the frontend never touches the token); an API-client
request without the cookie marks nothing current.

### DELETE /api/v1/auth/sessions/{jti}/ — the single-session revoke

The stale-device sign-out: blacklist exactly ONE outstanding refresh
token (idempotent-calm — the blacklist is a get-or-create).

```bash
curl -s -X DELETE "http://localhost:8000/api/v1/auth/sessions/$JTI/" \
  -H "Authorization: Bearer $TOKEN"
# 200 {"message": "Session signed out", "jti": "..."}
# 404 session_not_found (the jti is not one of the caller's own rows —
#     the revoke is user-scoped by construction)
# 400 current_session_refused (the jti IS the caller's live refresh
#     cookie — the logout endpoint owns that flow; revoking the current
#     session here would leave a dead cookie + a still-valid access
#     token in the caller's browser)
```

### The DPO web console (no new endpoint — the first web consumer)

The P104-B breach-log API (`POST/GET /orgs/{org}/pdpa/breach-log/` +
`PATCH .../breach-log/{id}/`) gains its first WEB consumer: the
Settings "Data-breach log" card (the records list with the class /
status / significant-scale badges — the member read; the log form +
the s26B assess dialog gated on `can_manage_org` — the manager write,
the backend's own gate). The honest scope copy rides the card: the
platform records the operator's assessment — it does not detect
breaches; the record is KEPT either way.

## P107 Addendum (2026-12-06) — the s26D breach notification clock + the audit-log export

**Scope:** audit 1's M-07 (the PDPA breach log has no notification
clock — the module's most time-critical duty) + the P105 forward
register's "audit-log export/digest surface" + the bounded hygiene cut
(audit 2's M-01: the two production prints). Schema **v1.2.15** (the
breach-clock pair — NO new tables or policies: 35 objects / 117
policies unchanged).

### The s26D notification clock — schema v1.2.15 + behavioral

The statutory basis (re-verified against Singapore Statutes Online
s26D(1) + the PDPC "Guide on Managing and Notifying Data Breaches"):
notify the PDPC **as soon as practicable and in any case no later than
3 calendar days after the day the organisation makes the assessment
that the breach is notifiable**.

`core.pdpa_breach_log` gains two nullable TIMESTAMPTZ columns:

- `assessed_notifiable_at` — the moment the FIRST notifiable
  assessment landed (**first-notifiable-wins**: a re-assessment cannot
  extend the statutory window — the clock is not gameable; a
  NOT_NOTIFIABLE outcome stamps neither);
- `pdpc_due_at` — the deadline: the **END of the 3rd calendar day**
  after the assessment day, SGT calendar semantics (an assessment at
  23:00 SGT Monday is due by 23:59:59 SGT Thursday — "3 calendar days"
  counts days, not 72 hours).

The breach-log read surfaces (`GET /orgs/{org}/pdpa/breach-log/` and
the PATCH response) carry the pair plus a derived `clock_status`:

```
NOT_RUNNING   — no notifiable assessment has landed (an OPEN record,
                or a NOT_NOTIFIABLE conclusion — no statutory window)
NOTIFIED      — pdpc_notified_at is set: the duty is met
OVERDUE       — past the deadline, unnotified (the s26 breach the
                clock exists to prevent)
DUE_IN_N_DAYS — the window is running; N is the CALENDAR-day distance
                (the due date minus today, SGT — an assessment made
                now reads DUE_IN_3_DAYS)
```

The daily `pdpa-breach-clock-sweep` beat row (seeded by
`scripts/seed_beat_tasks.py`, the ack-sla-sweep precedent) logs a
per-org warning for every notifiable-unnotified-OVERDUE record — the
proactive alert so the operator does not need to poll the console to
learn a duty has already lapsed.

```bash
# the assessment starts the clock (the response carries the pair + the
# derived status):
curl -X PATCH "$API/api/v1/$ORG/pdpa/breach-log/$BREACH_ID/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"assessment_outcome": "NOTIFIABLE_PDPC"}'
# 200 {..., "assessed_notifiable_at": "2026-12-06T13:11:23Z",
#        "pdpc_due_at": "2026-12-09T15:59:59Z",
#        "clock_status": "DUE_IN_3_DAYS", "status": "ASSESSED", ...}

# a re-assessment never moves the stamps (first-notifiable-wins) — the
# pair on the row above stays; a NOT_NOTIFIABLE re-assessment leaves
# them too (the historical record is KEPT either way).
```

### The audit-log CSV export — new endpoint

`GET /api/v1/{org_id}/audit-log/export/` — the governance export (the
DPO's investigation pack): the same gate as the list view
(IsOrgMember + `can_manage_org`) and the same `?action=` /
`?entity_table=` filters, rendered as RFC 4180 CSV with the attachment
disposition. The trailer carries the tamper-evidence anchor (the P102
subject-access doctrine): the row count + the SHA-256 digest of the
canonical body (the header + data rows, newline-joined, UTF-8) — an
export is verifiable against a later re-run.

Bounded: beyond 10,000 matching rows the export refuses with the typed
400 `export_too_large` (narrow the filters, or page the read surface).
The export is a read: no audit emission of its own.

**The companion header (P132/M-07):** when the host's
`AUDIT_CHANGED_FIELDS_FROM` is set, the export response carries
`X-LedgerSG-Changed-Fields-From: <ISO-8601 instant>` — the
machine-readable companion to the list envelope's
`field_level_deltas_from`: rows with `created_at` before the cutoff
may carry an EMPTY `changed_fields` (the P105/P106 window). An absent
header = full coverage (no window). The CSV body stays byte-identical
BY DESIGN — the disclosure is the header, never the body (the digest
trailer is unchanged by the cutoff, pinned by the P132 gate).

```bash
curl -D headers.txt "$API/api/v1/$ORG/audit-log/export/?action=APPROVE" \
  -H "Authorization: Bearer $TOKEN" -o trail.csv
# 200 text/csv:
#   id,action,entity_schema,entity_table,entity_id,actor_email,changed_fields,...
#   <the filtered rows, newest-first [-id]>
#   # rows: 42
#   # digest: <sha256 hex — the tamper-evidence anchor>
# headers.txt carries (when the host cutoff is set):
#   X-LedgerSG-Changed-Fields-From: 2027-01-01T00:00:00+00:00
```

### The hygiene cut — no API change

The two production `print()` calls (the AP adapter's docstring
example + the Celery debug task) became `logger` calls — the tree
keeps zero `print()` in production code, pinned by a standing gate.
The 44 unannotated broad excepts stay (the sampled sites are the
documented fail-closed/fail-open/typed-re-raise patterns — the audit's
own verdict: none is a defect); the narrowing batch stays registered
forward.


## P141 Addendum (2026-12-09) — the breach-alert forced-reset escalation (the P140 plan's §4 register row 1)

**The refusal** — a breach-flagged user's login (the flag is set by
the breach-screening alert trio — the email + the `BREACH_ALERT`
audit row + the once-stamp — the FIRST corpus-hit login completes
and the alert fires mid-login; every login AFTER that is refused
until the password changes):

```bash
curl -s -X POST "$BASE/api/v1/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"email": "breach-hit@example.sg", "password": "…"}'
# 401 {"error": {"code": "password_reset_required",
#      "message": "Your email address appeared in a known data breach
#      and a password reset is required before you can sign in. Use the
#      Forgot password link to receive a reset email, then sign in with
#      your new password."}}
#    NO tokens are minted (the session must never mint — the password
#    itself is the suspect credential). A WRONG password still answers
#    the plain invalid_credentials (the gate sits AFTER the password
#    verdict — never an oracle); a flagged user with a confirmed TOTP
#    device sees password_reset_required BEFORE mfa_required (the
#    ordering doctrine); the account-lockout counter is untouched (the
#    password was correct).
```

**The cure** — the existing reset flow (both paths clear the flag;
the operator unlock deliberately NEVER does — an operator must not
silently dismiss a breach-alert escalation):

```bash
# the mailbox-proven path:
curl -s -X POST "$BASE/api/v1/auth/password-reset/" \
  -H "Content-Type: application/json" -d '{"email": "breach-hit@example.sg"}'
# 200 {"message": "…"} (the always-calm no-enumeration 200; the
#      single-use 30-minute token goes to the mailbox)
curl -s -X POST "$BASE/api/v1/auth/password-reset/confirm/" \
  -H "Content-Type: application/json" \
  -d '{"token": "…", "new_password": "…"}'
# 200 — the flag clears, every outstanding refresh token is revoked
#      (the H-05 doctrine), the PASSWORD_RESET audit row lands;
#      the NEXT login succeeds with the new password

# the old-password-proven path (a flagged user with a live session):
curl -s -X POST "$BASE/api/v1/auth/change-password/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"current_password": "…", "new_password": "…"}'
# 200 — the flag clears too (the settings path's own cure)
```

The schema rung **v1.2.34** is column-only
(`core.app_user.password_reset_required_at`); the domain census is
UNCHANGED (39 objects / 129 policies / 34 covered tables). The web
login page renders the same escalation copy with its forgot-password
link. The full contract lives in
`tests/security/test_forced_reset_p141.py`.


## P143 Addendum (2026-12-09) — the two registered e2e journeys (posture-only; NO API-surface change)

The sprint's observables are e2e-layer: the API surface is UNCHANGED
from 3.75.0 (the same endpoints, the same typed-refusal families, the
same envelope shapes). The two new journeys and their curl-level
reproduction:

**The passwordless journey** (`e2e/passwordless.spec.ts` — the register's
head, the CDP virtual-authenticator shape) — the 3.75.0 endpoints proven
through the real browser ceremony. The curl skeleton (a headless
ceremony needs a WebAuthn-capable client — the e2e layer's CDP virtual
authenticator is that client):

```bash
# the password login first (the per-run pair):
curl -s -X POST "$BASE/api/v1/auth/login/" -H "Content-Type: application/json"   -d '{"email": "e2e-…@ledgersg.sg", "password": "…"}'
# 200 → then the settings passkey add (P142 Addendum's register pair),
#       then the logout — then the passwordless ceremony itself:
curl -s -X POST "$BASE/api/v1/auth/webauthn/passwordless/begin/" -H "Content-Type: application/json" -d '{"email": "e2e-…@ledgersg.sg"}'
# 200 {"public_key": {…}} — the REAL allow-list (the browser's
#      navigator.credentials.get answers against it; the finish below
#      mints the JWT pair — the password was NEVER involved)
curl -s -X POST "$BASE/api/v1/auth/webauthn/assertion/finish/" -H "Content-Type: application/json" -d '{"id": "…", "rawId": "…", …}'
# 200 {"user": {…}, "tokens": {…}} — the P142 finish branch verbatim
```

**The forced-reset journey** (`e2e/forced-reset.spec.ts` — the
P141-registered dedicated-pair + corpus-minted shape) — the corpus
arming and the cure, curl-level (the runner does the arming for the
e2e; an operator reproduces it the same way):

```bash
# the corpus arming (the runner's own legs): mint the dedicated pair,
# write the ONE-line corpus (the sha256 of the email — the service's
# own derivation), restart the backend with the knob, register:
echo -n "e2e-fr-…@ledgersg.sg" | tr -d '\n' | tr '[:upper:]' '[:lower:]' | sha256sum | cut -d' ' -f1 > /tmp/ledgersg-e2e-breach-corpus.txt
# then restart the backend with BREACH_EMAIL_CORPUS_FILE=/tmp/ledgersg-e2e-breach-corpus.txt
# (the env overrides the .env's empty knob) and register the pair.

# the FIRST login COMPLETES (the trio fires mid-login — the P141 doctrine):
curl -s -X POST "$BASE/api/v1/auth/login/" -H "Content-Type: application/json"   -d '{"email": "e2e-fr-…@ledgersg.sg", "password": "…"}'
# 200 {"user": {…}, "tokens": {…}} — AND the alert trio fired:
#      the BREACH_ALERT audit row + breach_alerted_at +
#      password_reset_required_at are stamped on the user

# the SECOND login is refused with the typed escalation:
curl -s -X POST "$BASE/api/v1/auth/login/" -H "Content-Type: application/json"   -d '{"email": "e2e-fr-…@ledgersg.sg", "password": "…"}'
# 401 {"error": {"code": "password_reset_required", "message": "Your email address appeared in a known data breach and a password reset is required before you can sign in. …"}}

# the cure (the P141 semantics): request → the email token (the console
# backend's log channel) → the confirm with the new password:
curl -s -X POST "$BASE/api/v1/auth/password-reset/" -H "Content-Type: application/json" -d '{"email": "e2e-fr-…@ledgersg.sg"}'
# 200 (the always-calm shape); the token: the delivered email in the
# dev server's log; then:
curl -s -X POST "$BASE/api/v1/auth/password-reset/confirm/" -H "Content-Type: application/json"   -d '{"token": "…", "new_password": "P143-…x"}'
# 200 → the flag cleared; the NEW-password login now completes; the
#      old password is refused (the changed credential, not a bypassed flag)
```

## P142 Addendum (2026-12-09) — the passkey passwordless login (the register's head)

**The passwordless begin** — the email identifies, the possession proof
authenticates, the password is NEVER involved:

```bash
curl -s -X POST "$BASE/api/v1/auth/webauthn/passwordless/begin/"   -H "Content-Type: application/json"   -d '{"email": "…"}'
# 200 {"public_key": {"challenge": "…", "allowCredentials": [{"id": "…", …}], …}}
#      — a REAL begin for a passkey holder (the challenge row is minted
#        kind="passwordless"; the browser ceremony runs against these
#        options, then the SAME assertion/finish mints the JWT pair)
#      — the SAME 200 shape (a random challenge + ONE dummy
#        allow-credential, NO challenge row) for unknown emails,
#        inactive accounts, and passkey-less users — the
#        no-enumeration decoy: the ceremony fails client-side,
#        nothing distinguishes account existence
# 401 {"error": {"code": "account_locked", "message": "Account locked. Try again in N minutes."}}
# 401 {"error": {"code": "password_reset_required", "…"}} — the P141 doctrine on every factor path
```

**The finish** — the shared assertion route (the challenge row's kind
decides the branch):

```bash
curl -s -X POST "$BASE/api/v1/auth/webauthn/assertion/finish/"   -H "Content-Type: application/json"   -H "X-LedgerSG-API-Client: v1"   -d '{"id": "…", "rawId": "…", "type": "public-key", "response": {"clientDataJSON": "…", "authenticatorData": "…", "signature": "…", "userHandle": "…"}}'
# 200 {"user": {…}, "tokens": {"access": "…", "refresh": "…", …}}
#      — the login branch's own shape (+ the session cookies + the
#        LOGIN audit row + the breach-screen rider at the mint);
#        the header selects the API envelope (P194 — a browser shape
#        carries access + access_expires only, the cookie serves rotation)
```

**The gate repair** — the two-factor login begin now carries the
`login_user` gate family (this session's live find — the direct path
previously bypassed the P101 lockout and the P141 escalation):

```bash
curl -s -X POST "$BASE/api/v1/auth/webauthn/login/begin/"   -H "Content-Type: application/json"   -d '{"email": "…", "password": "…"}'
# 401 {"error": {"code": "account_locked", …}}   — a locked passkey
#      holder with the CORRECT password (previously minted a challenge)
# 401 {"error": {"code": "password_reset_required", …}}   — a flagged
#      user (previously minted a challenge; the escalation now holds
#      on the two-factor path too)
# 200 {"public_key": …}   — the unlocked, unflagged shape unchanged
```

## P139 Addendum (2026-12-08) — the WebAuthn/passkey surface (audit 2's H-02's third leg)

**The enrollment** (authenticated) — the register pair:

```bash
TOKEN="eyJ…"   # a normal login token
# the begin: the options JSON feeds navigator.credentials.create
curl -s -X POST "$BASE/api/v1/auth/webauthn/register/begin/"   -H "Authorization: Bearer $TOKEN"
# 200 {"public_key": {"challenge": "…b64url…", "rp": {"id": "localhost", …},
#      "user": {"id": "…", "name": "user@…"}, "pubKeyCredParams": […], …}}
# the finish: the browser ceremony's resolution (the b64url payload)
curl -s -X POST "$BASE/api/v1/auth/webauthn/register/finish/"   -H "Content-Type: application/json"   -H "Authorization: Bearer $TOKEN"   -d '{"id": "…", "rawId": "…", "type": "public-key", "response": {"clientDataJSON": "…", "attestationObject": "…", "transports": ["internal"]}}'
# 200 {"credential": {"id": "…"}}   — the row lands + the MFA_PASSKEY_ADDED audit row
# 400 {"error": {"code": "webauthn_challenge_expired", …}}  — a stale begin (>120s)
# 400 {"error": {"code": "webauthn_credential_exists", …}}  — the passkey is already registered
```

**The login factor** — a passkey-only user's password login:

```bash
curl -s -X POST "$BASE/api/v1/auth/login/"   -H "Content-Type: application/json"   -d '{"email": "…", "password": "…"}'
# 401 {"error": {"code": "webauthn_required", "message": "This account
#      signs in with a passkey — the browser-credential ceremony is
#      required to complete the sign-in."}}   — the password verdict
#      ALREADY happened (never an oracle); the CLI-equivalent client
#      runs the ceremony:
curl -s -X POST "$BASE/api/v1/auth/webauthn/login/begin/"   -H "Content-Type: application/json"   -d '{"email": "…", "password": "…"}'
# 200 {"public_key": {"challenge": "…", "allowCredentials": […], …}}
#      (401 invalid_credentials on a wrong password — the verdict first)
curl -s -X POST "$BASE/api/v1/auth/webauthn/assertion/finish/"   -H "Content-Type: application/json"   -H "X-LedgerSG-API-Client: v1"   -d '{"id": "…", "rawId": "…", "type": "public-key", "response": {"clientDataJSON": "…", "authenticatorData": "…", "signature": "…", "userHandle": "…"}}'
# 200 {"user": {...}, "tokens": {"access": "…", "refresh": "…", …}}   — the
#      login_view's own response shape (+ the session cookies; the
#      X-LedgerSG-API-Client header selects the API envelope — P194)
# 400 webauthn_sign_count_stale — a non-increasing counter (the clone shape)
# 400 webauthn_credential_revoked — the passkey was removed
```

**The step-up factor** (authenticated) — the assertion pair opens the
same 5-minute window the totp code does:

```bash
curl -s -X POST "$BASE/api/v1/auth/webauthn/assertion/begin/"   -H "Authorization: Bearer $TOKEN"
# 200 {"public_key": {"challenge": "…", "allowCredentials": […]}}
# … the browser ceremony … then the SAME assertion/finish (the row's
# kind is step_up):
# 200 {"step_up_expires_at": "…"}   — the four gated seams proceed within it
```

**The removal** — the password re-auth (a stolen access token alone
cannot strip the factor):

```bash
curl -s -X DELETE "$BASE/api/v1/auth/webauthn/<credential_id>/"   -H "Content-Type: application/json"   -H "Authorization: Bearer $TOKEN"   -d '{"password": "…"}'
# 200 {"message": "Passkey removed"}   — + the MFA_PASSKEY_REMOVED audit row
# 400 {"error": {"code": "invalid_credentials", …}} — the re-auth failed
```

**The privileged-role doctrine** — the grant-time gate (a CLI-visible
refusal):

```bash
curl -s -X POST "$BASE/api/v1/$ORG/members/<membership_id>/role/"   -H "Authorization: Bearer $TOKEN"   -H "Content-Type: application/json"   -d '{"role_id": "<a privileged role id>"}'
# 400 {"error": {"code": "privileged_mfa_required", "message": "The member
#      must enable two-factor authentication (an authenticator app or a
#      passkey) before being granted the 'Admin' role — the
#      approvers/admins doctrine."}}
```

**The posture knobs** (the operator's environment — dev/testing
default to localhost): `WEBAUTHN_RP_ID` (the passkey's scope) +
`WEBAUTHN_ORIGIN` (the ceremony's pinned origin) + the
`WEBAUTHN_RATELIMIT_IP`/`_USER` pair (the login begin's budget). A
mismatched pair refuses the ceremony typed — never a boot gate (see
DEPLOYMENT §12.11).


## P137 Addendum (2026-12-08) — the per-operation MFA step-up + the breach-corpus screening (audit 2's H-02's second leg)

**The step-up endpoint** — `POST /api/v1/auth/mfa/step-up/`
(authenticated; ratelimited 5/minute per user-or-IP):

```bash
TOKEN="eyJ…"   # a normal login token
curl -s -X POST "$BASE/api/v1/auth/mfa/step-up/"   -H "Content-Type: application/json"   -H "Authorization: Bearer $TOKEN"   -d '{"totp_code": "123456", "scope": "filing"}'
# 200 {"step_up_expires_at": "2026-12-08T12:34:56.789+08:00"}
#      — the 5-minute re-verification window is OPEN: every sensitive
#      seam within it proceeds.
# 400 {"error": {"code": "invalid_totp", …}} — a wrong/spent code (the
#      shared device counter increments; five wrong codes lock the
#      device for 15 minutes: "mfa_locked" — the escalating ladder
#      15 min → 1 h → 24 h; at the 10th cumulative lock the device lock
#      NO LONGER SELF-CLEARS and the copy names the recovery-code
#      escape, the only self-service exit)
# 400 {"error": {"code": "invalid_step_up_scope", …}} — the optional
#      `scope` names an unregistered seam (pass the scope the 403's
#      own details disclosed, or omit it)
# 400 {"error": {"code": "mfa_not_enabled", …}} — the caller has no
#      confirmed device (you cannot step up without the factor)
```

**The scope-stamped windows (P202 — the two crown jewels demand
their OWN stamp).** The optional `scope` names the seam the ceremony
is being opened FOR (the 403's own `details.scope`); the window it
stamps covers THAT scope plus every ordinary seam. **`filing` and
`role_grants` demand a window stamped for THEMSELVES** — one fresh
code no longer opens the statutory filing path and the role-grant
path at once (report 7's R5-I2 closure): a window opened without a
scope (or stamped for another scope) answers the SAME 403
`mfa_step_up_required` for the two stamped seams, and the client
re-verifies with `scope` set. Ordinary seams (`payments`, `exports`,
`gst_settings`, `bank_details`, …) keep the shared model — any fresh
window covers them, exactly as before. The WebAuthn step-up finish
(`POST /auth/webauthn/assertion/finish/`) accepts the same optional
`scope` beside the assertion payload, with the same typed
`invalid_step_up_scope` refusal.

**The four gated seams** — an MFA-enabled actor WITHOUT a fresh
window answers the typed 403 (the refusal IS the disclosure — the
`details` carry the window TTL + the seam's scope; the operator/agent
verifies via the step-up endpoint and re-fires the SAME request
unchanged):

```bash
# 1. FILING — POST /api/v1/{org}/gst/returns/{return_id}/file/
#    (P176: filing_reference is REQUIRED — the serializer validates
#    it BEFORE the step-up gate fires; carry it on every attempt;
#    P202: filing is a STAMPED scope — verify with "scope": "filing")
curl -s -X POST "$BASE/api/v1/$ORG/gst/returns/$RETURN_ID/file/"   -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"filing_reference": "MTX-2026-000123"}'
# 403 {"error": {"code": "mfa_step_up_required",
#      "message": "This action needs a fresh two-factor code — …",
#      "details": {"ttl_seconds": 300, "scope": "filing"}}}

# 2. PAYMENTS — the allocation path (POST /payments/ + allocations,
#    or POST /payments/{id}/allocate/): scope "payments"
# 3. EXPORTS — GET /api/v1/{org}/audit-log/export/: scope "exports"
# 4. ROLE GRANTS — the membership role-change path: scope "role_grants"
#    (P202: STAMPED — verify with "scope": "role_grants"; a filing-
#    stamped window does NOT cover it, and vice versa)

# the verified re-fire (byte-identical request, the window is open —
# P202: the crown-jewel scopes carry their own stamp on the verify):
curl -s -X POST "$BASE/api/v1/auth/mfa/step-up/"   -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json"   -d '{"totp_code": "654321", "scope": "filing"}'        # → 200
curl -s -X POST "$BASE/api/v1/$ORG/gst/returns/$RETURN_ID/file/"   -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"filing_reference": "MTX-2026-000123"}'
# → the normal 200 filing envelope
```

Actors WITHOUT a confirmed device are byte-identical at every seam
(opt-in, zero regression — the mandatory enforcement for privileged
roles is the WebAuthn sprint's register).

**The breach-corpus posture** (an operator note, not an API change):
with `BREACH_PASSWORD_CORPUS_FILE` set (sha1-hex per line, the HIBP
export shape), a corpus-hit password is refused at
`POST /api/v1/auth/register/` and at change-password with the
standard Django validation error; with `BREACH_EMAIL_CORPUS_FILE`
set (sha256-hex per line), a corpus-hit user receives the one-time
security-alert email at login. Both knobs default to empty —
screening OFF (never a boot gate, never a login blocker; the
`Docker`/systemd operator mounts the corpus files read-only —
DEPLOYMENT §12.10).

## P136 Addendum (2026-12-08) — the MFA/TOTP core (audit 2's H-02's first leg)

**The login second factor** — `POST /api/v1/auth/login/` gains the
optional `totp_code` (write-only). A user with a confirmed TOTP
device who logs in without a code answers the TYPED 401
`mfa_required` (P194, report 1's M-2 — the honest posture: the
challenge FOLLOWS a correct password; the second factor then bounds
the attacker. The two-request shape is the intended universal UX
(the login page branches on the code and resubmits) and the
NIST 800-63B-accepted industry behaviour. The no-code response joins
the device-scoped 5-strike counter — repeated no-code probes arm the
same escalating lock ladder as wrong codes):

```bash
curl -s -X POST "$BASE/api/v1/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.sg", "password": "…"}'
# 401 {"error": {"code": "mfa_required",
#      "message": "Multi-factor authentication is enabled on this
#      account — a two-factor code is required to sign in
#      (resubmit with totp_code)."}}

curl -s -X POST "$BASE/api/v1/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.sg", "password": "…", "totp_code": "123456"}'
# 200 → the normal token pair envelope (a RECOVERY code substitutes
#      for the 6-digit code — single-use, consumed on success)
```

A wrong code answers the typed 401 `invalid_totp`; five consecutive
wrong codes lock the DEVICE for 15 minutes (`mfa_locked`, carrying
the minutes — the account itself stays login-able with the correct
code after the lock expires; a same-code replay within the timestep
window is refused — the anti-replay counter). A user WITHOUT a
confirmed device is byte-identical (opt-in, zero regression).

**The enrollment + lifecycle** — three authenticated endpoints
(`IsAuthenticated`; the login second factor is the login endpoint's
rider, not a new unauthenticated surface):

```bash
# the status — {enabled, pending}
curl -s "$BASE/api/v1/auth/mfa/" -H "Authorization: Bearer $TOKEN"

# begin enrollment — the secret + the provisioning URI, shown ONCE
# (the stored row is Fernet-sealed under MFA_ENCRYPTION_KEY)
curl -s -X POST "$BASE/api/v1/auth/mfa/" \
  -H "Authorization: Bearer $TOKEN"
# 200 {"secret": "<base32>", "provisioning_uri": "otpauth://totp/…"}
#    an already-ENABLED user is refused the typed 400
#    mfa_already_enabled (deactivate first — never silently replaced)

# confirm — a current 6-digit code activates the device
curl -s -X POST "$BASE/api/v1/auth/mfa/confirm/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"code": "123456"}'
# 200 {"recovery_codes": ["aa11bb22cc", … × 8]} — shown ONCE
#    (sha256 hashes persist; a wrong code is the typed 400
#    invalid_totp — the unified word, the same as the login/step-up
#    arms [P201] — and increments the device counter)

# deactivate — the PASSWORD re-auth (a stolen access token alone
# cannot strip the factor)
curl -s -X POST "$BASE/api/v1/auth/mfa/deactivate/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"password": "…"}'
# 200 {"message": "Multi-factor authentication disabled"}
#    a wrong password is the typed 400 invalid_credentials
```

**P140 (2026-12-09) — the trio's ratelimit budgets**: the three
POSTs now carry settings-driven budgets (the auth namespace's posture
parity — the login pair / register / refresh / password-reset /
verify-email / PDPA / webauthn / step-up precedents): the begin
`10/minute` per-IP + `5/minute` per-user
(`MFA_ENROLL_RATELIMIT_IP`/`_USER` — method-scoped to POST, the
status GET stays unlimited), the confirm `10/minute` per-user
(`MFA_CONFIRM_RATELIMIT_USER` — defense in depth over the
device-scoped lockout), the deactivate `5/minute` per-user
(`MFA_DEACTIVATE_RATELIMIT_USER` — the surface's REAL gate: its
password re-auth calls `authenticate()` directly and never touches
the P101 account-lockout state, so the knob is the only budget on
the password-grinding vector). Sustained abuse answers the standard
429 envelope.

The audit rows: `MFA_ENABLED` / `MFA_DISABLED` land the auth-shape
on the trail; the totp tables' own trigger rows redact `secret` /
`code_hash` from every payload. The production boot gate
**`ledgersg.E098`** refuses: an invalid `MFA_ENCRYPTION_KEY` when
set, sealed device rows with an empty key, and rotation drift (rows
un-sealable under the `MFA_ENCRYPTION_KEY` /
`MFA_ENCRYPTION_KEY_PREVIOUS` pair) — the E097 mirror. The operator
runbook is DEPLOYMENT §12.9.

## P135 Addendum (2026-12-08) — the warning-envelope propagation

**`POST /api/v1/{org}/gst/returns/{return_id}/?force=true`** — audit
2's H-03's envelope legs, the F5 FX-fallback disclosure's API half.
The generate/recompute envelope's statutory `warnings` list now
carries the legacy-fallback hard warning whenever
`legacy_fallback_rows > 0` (the audit's named "recompute-time hard
warning"):

```bash
curl -s -X POST "$BASE/api/v1/$ORG/gst/returns/$RETURN_ID/?force=true" \
  -H "Authorization: Bearer $TOKEN"
# 200 — the envelope's warnings list (alongside the boxes) carries:
# {"warnings": [
#   "1 legacy fallback row(s) in this period — unstamped document
#    lines read via the transaction-currency fallback; the SGD
#    statutory boxes may be misstated. Re-stamp the documents and
#    recompute, or pass the REVIEWED transition before filing
#    (filing with a non-zero count requires it) — never file the
#    bare figure blind."],
#  "boxes": {...}, "apportionment": {"legacy_fallback_rows": 1, ...}, ...}
```

The SAME entry rides EVERY return envelope — the detail `GET
…/{return_id}/`, the `POST …/file/` body's `return` block, the
`POST …/review/` and `POST …/pay/` responses: a CLI agent that only
reads the generate envelope or only the detail GET now has the
actionable instruction inline (previously the count was a bare int
inside the apportionment block and the warning a log line only).
Quiet at 0 — a fully-stamped period's `warnings` list stays empty
(or carries only the unrelated statutory notes: the
partially-exempt / reg-28 entries). The FILED fallback-riding
return KEEPS the entry on every later read (the disclosure
persists on the statutory record). The filing gate itself is
unchanged (P125: `legacy_fallback_rows > 0` requires the REVIEWED
transition before any filing) — the filer runbook:
`docs/DEPLOYMENT.md` §12.8.

**`GET /api/v1/{org}/invoicing/documents/{document_id}/`** (and the
approve POSTs' payloads) — audit 1's I-03, the tax-invoice
issuance-duty disclosure. The invoice detail payload gains the
additive `warnings` array (empty in the normal case):

```bash
curl -s "$BASE/api/v1/$ORG/invoicing/documents/$DOC_ID/" \
  -H "Authorization: Bearer $TOKEN"
# 200 — an invoice issued >30 days after its tax point carries:
# {"warnings": [
#   "This tax invoice was issued 46 days after its time of supply —
#    IRAS GST requires a tax invoice to be issued within 30 days of
#    the time of supply. The duty is already breached at issuance;
#    this disclosure stands for the audit trail (the timestamps ride
#    the approved_at/tax_point_date fields)."],
#  "approved_at": "...", "tax_point_date": "...", ...}
```

The predicate: `approved_at` (the issuing act — the approval is
where the legal number lands, P100/A18) lags the tax point
(`tax_point_date`, falling back to `issue_date` — the P108
earlier-of semantics) by more than 30 days. DISCLOSURE ONLY — never
a block (the duty is already breached when the predicate fires);
quiet within 30 days and quiet for unissued drafts. The same array
rides the `POST …/approve/` and `POST …/status/` (APPROVED)
responses' document payloads.

## P134 Addendum (2026-12-08) — the filed-period blocking semantics + the health audit_emit observability

**`POST /api/v1/{org}/banking/payments/{payment_id}/allocate/`** —
audit 1's F-01 option (2), the P130 warning's stronger sibling. When
the earlier-of rule would move a supply's tax point into an
already-FILED/AMENDED GST period (a pre-invoice deposit landing
inside a filed return — the P130 crossing world), the allocation now
REFUSES instead of silently moving:

```bash
curl -s -X POST "$BASE/api/v1/$ORG/banking/payments/$PAYMENT_ID/allocate/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"allocations": [{"document_id": "$DOC_ID", "allocated_amount": "109.00"}]}'
# 409 — the refusal IS the disclosure:
# {"error": {"code": "tax_point_filed_period_ack_required",
#            "message": "This allocation moves the document's tax point into an
#                        already-filed GST period — re-send with
#                        acknowledge_filed_period = true to confirm the
#                        amendment-flow (F7) duty.",
#            "details": {"document_id": "...", "document_number": "INV-000041",
#                        "tax_point_moved_to": "2024-01-05",
#                        "filed_period": {"period_start": "2024-01-01",
#                                          "period_end": "2024-01-31",
#                                          "status": "FILED",
#                                          "return_type": "F5"}}}}
# ROLLBACK PIN: nothing landed — no allocation row, no amount_paid
# recompute, no tax-point move (the whole allocate transaction rolled
# back; GET the payment's detail to confirm $PAYMENT_ID unchanged).
```

The acknowledged retry — the SAME body plus the explicit flag; a CLI
agent surfaces the 409's `details` to the human and lets them decide:

```bash
curl -s -X POST "$BASE/api/v1/$ORG/banking/payments/$PAYMENT_ID/allocate/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"acknowledge_filed_period": true,
#       "allocations": [{"document_id": "$DOC_ID", "allocated_amount": "109.00"}]}'
# 200 — the move landed + the P130 warnings envelope rides the response:
# {"id": "...", ..., "warnings": [{"code": "tax_point_crosses_filed_return",
#   "message": "...the IRAS remedy is the amendment flow (F7).",
#   "document_number": "INV-000041", "tax_point_moved_to": "2024-01-05",
#   "filed_period": {...}}]}
# The audit row for the move carries "acknowledged": true (the trail
# distinguishes the acknowledged move from a silent one).
```

The optional `acknowledge_filed_period` flag is also accepted by
`POST /payments/receive/` and `POST /payments/make/` (the
create-with-allocations paths) — with the practical note that a
payment dated INSIDE a filed period is refused one gate earlier by
the statutory period lock (the typed 400 `validation_error`
"GST-locked", the whole create rolled back, no orphaned payment);
the create-path 409 plumbing is defense-in-depth, unreachable at
today's tree.

**`GET /api/v1/health/`** — audit 2's M-02 rider, the emit
observability:

```bash
curl -s "$BASE/api/v1/health/"
# 200 {"status": "healthy", "database": "connected", "version": "1.0.0",
#       "audit_emit": {"emit_total": 128, "emit_failed": 0,
#                      "emit_failed_critical": 0}}
# the 503 body carries the SAME audit_emit block (the counters are
# process-local — they are meaningful exactly when the DB is down):
# {"status": "unhealthy", ..., "audit_emit": {...}}
```

The operator convention: alarm on `emit_failed` growth > 0 (a silent
fail-open audit drop became a number); page immediately on any
`emit_failed_critical` growth (a critical emission already rolled a
privileged mutation back — check the ERROR "audit emission failed"
log marker for the cause).

## P114 Addendum (2026-12-07) — the PDPA erasure fail-closed gate

**`POST /api/v1/{org}/invoicing/contacts/{id}/erase/`** gains the
`mode` body parameter (audit 2's M-04 remedy):

- `{"mode": "anonymise"}` — **the default; the long-standing
  behavior** (PII redacted, identifiers + financial rows retained,
  200). The response now also carries `"retention_until"` — the
  date full deletion becomes lawful (null when no documents anchor
  the contact).
- `{"mode": "delete"}` — **the hard-erase request, fail-closed**:
  while ANY anchored document is inside the IRAS floor ("5 years
  after the year of transaction", the `tax_point_date` basis), the
  response is **409** with `retention_until`, `blocked_by`
  (each blocking document's number, date, and its own
  retention-until) and `"alternative": "anonymise"`. A contact with
  surviving payment allocations is 409 with
  `blocked_reason: "payment_allocations"` + `allocation_count` (the
  payment trail can never be hard-deleted). **A contact a PAYMENT
  still references — an unallocated deposit, or a payment on a
  contact with no documents — is 409 with `blocked_reason:
  "payments"` + `payment_count` + `payment_dates` + the
  payment-derived `retention_until`** (P130/audit 1's F-04: the same
  5-year derivation from the earliest payment; pre-P130 this shape
  was an opaque 500 — the payment FK's `RestrictedError`). Only a
  fully past-floor, payment-free contact is hard-deleted (200,
  `"deleted": true`; the
  journal entries survive; the append-only DELETE audit row is the
  evidence trail; a repeat call is 404 — the row is gone).
- An unknown mode value is a 400 validation error.

```bash
# the clock, without deleting anything:
curl -s -X POST "$API/api/v1/$ORG/invoicing/contacts/$CONTACT/erase/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"mode": "anonymise"}' | jq '{retention_until}'
# → {"retention_until": "2031-12-31"}

# the hard-erase request (blocked while in-window):
curl -s -X POST "$API/api/v1/$ORG/invoicing/contacts/$CONTACT/erase/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"mode": "delete"}' | jq '{retention_until, blocked_by}'
# → 409 {"retention_until": "2031-12-31", "blocked_by": [...], ...}

# the unallocated-deposit shape (P130/F-04 — the typed 409, was the 500):
curl -s -X POST "$API/api/v1/$ORG/invoicing/contacts/$CONTACT/erase/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"mode": "delete"}' | jq '{blocked_reason, payment_count, payment_dates, retention_until}'
# → 409 {"blocked_reason": "payments", "payment_count": 1,
#        "payment_dates": ["2018-06-10"], "retention_until": "2023-12-31"}
```

## P113 Addendum (2026-12-07) — the repo-wide query budget

**A new standing gate guards the list endpoints' query budgets**
(R2-L-02, the audit's own remedy): `tests/performance/
test_top_endpoint_query_budgets_p113.py` pins the top-10 org-scoped
list endpoints — documents, contacts, gst/returns, accounts,
gst/tax-codes, members, roles, banking/bank-accounts, fiscal-years,
pdpa/breach-log — to absolute SELECT budgets on a fixed substrate
(SHRINK-ONLY: a regression fails CI naming the endpoint and both
numbers). **No API change for consumers**: the one observable
improvement is speed — `GET /api/v1/{org}/accounts/` no longer
issues a child-existence query per account row (18 SELECTs at 15
accounts → 5 fixed); the response body, including `has_children`, is
byte-identical.

## P112 Addendum (2026-12-07) — the typed-handler narrowing batch

**The refresh endpoint's error text is now fixed** (R2-M-01's real
defect): `POST /api/v1/auth/refresh/` answers
`"Invalid or expired refresh token."` for malformed/expired tokens and
`"Refresh token has been revoked."` for blacklisted ones — never
SimpleJWT's own text (`"Token is invalid"`, structure hints). No
endpoint, envelope, or status code changed; scripts asserting the old
leaked text (never a documented contract) must update.

**The signal-hygiene sweep** (no API change): the 44 unannotated broad
excepts in the backend are now either typed to the real failure domain
(SimpleJWT `TokenError`, lxml's `XMLSyntaxError`/`XMLSchemaParseError`/
`XSLTApplyError`, `UnicodeDecodeError`, `DoesNotExist`) or carry
`# noqa: BLE001` with their WHY where the seam is genuinely
never-fail-the-caller. The tree-wide gate
(`tests/invariants/test_typed_handlers_p112.py`) enforces ZERO
unannotated broad excepts in `apps/` + `common/` + `config/` and
freezes the annotated set at 44 (shrink-only).

## P111 Addendum (2026-12-07) — the prescribed-periods + F7/F8 + IGDS batch

**The F5's IGDS section is now gated (R1-M-08).** IRAS's completing
guide: "The form GST F5 Return has fifteen boxes that you must fill" —
Boxes 18-21 belong to **Import GST Deferment Scheme (IGDS)** filers
(the e-Tax Guide's Appendix D). A non-IGDS organisation's COMPUTED
return now leaves 18/19/20/21 at zero and the detail response carries
`boxes.igds_section: "not_applicable"`; an `igds_approved` organisation
gets the derived pair (18 = Box 8, 20 = 18 + 19). The REVIEWED-gated
box override is unchanged for the IGDS-approved filer. P206 (audits
2026-12-13 R1-F-01/R2-R9-L3/R4-R8-M1): a NON-IGDS organisation's
REVIEWED override of a NONZERO Box 19 or Box 21 is now REFUSED with
the typed 400 `igds_section_requires_approval` — the pre-P206 escape
hatch filed the IGDS-only pair into the fifteen-box filer's immutable
receipt (three audits live-proved the leak; the repo's own docs had
claimed this exact refusal). The MES figures belong to Box 9 (the
operator's channel); the IGDS section opens only on Comptroller
approval (`igds_approved`).

**Prescribed accounting periods.** `core.organisation` gains
`gst_prescribed_offset_months` (0-11, NULL = calendar): QUARTERLY
period creation anchors on the IRAS-assigned cycle (offset 11 models
the Dec–Feb registrant; offset 1 the Feb–Apr). The due date stays
"1 month after the period end" (the IRAS rule).

**The F7 path (error disclosure).**
`POST /api/v1/{org_id}/gst/returns/{return_id}/request-f7/` with
`{"reason": "..."}` (>= 1 char, the evidence trail): a FILED (or
AMENDED) period gains a DRAFT **F7** return — same period bounds, due
**14 days** from the request (the IRAS issue window). The source
figures are NOT copied: an F7 carries the REVISED figures the operator
computes (the IRAS F7 calculator); the platform refuses to invent them.
The F7 detail response carries `error_disclosure`:
`net_gst_error_threshold` ("3000.00"), `other_box_error_threshold`
("5% of Box 4"), `correction_window_ends` (period_end + 5 years), the
`verdict` string, and `never_blocks_filing: true` — **disclosure only**
(the reg-28 doctrine). Idempotent: a second request returns the
existing DRAFT F7.

**The F8 path (final return).** `GSTReturnService.create_f8_final`
(shell/manage path; requires `gst_dereg_date` on the org — a typed 400
names the setting otherwise): the final return covers the
last-registration segment (the day after the last F5 period's end →
`gst_dereg_date`), due 1 month after the period end. The detail
response carries `final_return_disclosure` with the assets-on-hand
rule (output tax on retained assets whose input tax was claimed when
total open market value exceeds **$10,000**; a going-concern transfer
to a GST-registered person is exempt) and the 30-day application
window — disclosure only; the asset supply is a document the operator
issues (Box 1 + Box 6).

**Parallel approvals proven (R2-M-02).** 4 concurrent
`approve_document` calls on distinct drafts: unique, contiguous legal
numbers, journals balanced — the missing audit test, now standing.

## P110 Addendum (2026-12-07) — the contained-backend-stack reliability batch (deployment-surface only)

**No API contract changes.** The P110 sprint fixes the deployment
surface the API runs on; every endpoint, request/response shape, error
contract and pagination envelope is unchanged. The batch matters to API
consumers in exactly one way: **a fresh containerized deployment of the
backend now boots.**

- **The defect (reproduced live):** `database_schema.sql`'s P107
  upgrade block ALTERed `core.pdpa_breach_log` before the table's own
  CREATE (the P104 end-of-file convention) — a forward reference. The
  official postgres Docker entrypoint runs every initdb `.sql` through
  `psql -v ON_ERROR_STOP=1` under `set -Eeo pipefail`, so a fresh
  volume boot ABORTED at the ALTER (exit 3, 30 of 35 domain objects,
  the initdb chain dead, the restart loop then skipping initdb: a
  silently-broken stack behind a "healthy" pg_isready). Tolerant load
  paths (plain `psql -f`) masked it for every prior session.
- **The fix (schema v1.2.18):** the ALTER pair is `to_regclass`-guarded
  in a DO block — fresh loads skip with a NOTICE (the inline CREATE
  carries the pair), existing hosts still get their ALTERs. **35 domain
  objects / 117 policies UNCHANGED; no data migration needed.**
- **For the operator driving the API from a container:**
  `./backend_api_service_docker.sh` (v2.6.0) — `db`/`manage`/`shell`
  now work WITHOUT a terminal (the pre-P110 unconditional
  `docker exec -it` refused every piped/agent session with "the input
  device is not a TTY"); `query 'SELECT ...'` runs ONE psql statement
  and prints the rows (no TTY, no session; `-d <db>` retargets);
  `update` is the one-command upgrade (ff-only `git pull` + rebuild +
  `up -d --wait` + the drift report — the data volumes are KEPT);
  `version` reports the live policy count and the schema-marker column
  alongside the object count.
- **The standing verification:** the suite now carries a LIVE
  `ON_ERROR_STOP` fresh-boot load gate
  (`tests/security/test_docker_backend_stack_p110.py`) — the schema
  file is loaded into a scratch database with the entrypoint's own
  contract on every CI run; the forward-reference class can never
  return silently.

## P109 Addendum (2026-12-07) — the partial-exemption apportionment batch

**Scope:** audit 1's M-02's real cut (the audits' biggest open
statutory gap: no input-tax apportionment for partially-exempt
businesses) + the M-03 TX-RE split ("rename/split into TX-RE
residual, Box 5, apportioned") + the date-line residue (audit 2's
M-05). Schema **v1.2.17** (one column + a system seed row + four
return columns — NO new tables or policies: 35 objects / 117
policies unchanged).

### The statutory basis (re-verified live against the IRAS e-Tax
### Guide "GST: Partial Exemption and Input Tax Recovery")

- **Residual input tax** (para 2.4): "input tax that cannot be
  directly identified as incurred in the making of either taxable or
  exempt supplies" — it "has to be apportioned" (input-tax
  apportionment).
- **The standard method** (para 7.1): apportion the residual by
  **(Value of taxable supplies / Value of total supplies)**.
- **The whole percent** (para 7.2): the ratio "must be rounded off to
  the nearest whole number" — the guide's own worked examples: 95%;
  86.48% → 86%.
- **The De Minimis rule** (reg 28, para 3.2): the total value of
  exempt supplies does not exceed **an average of $40,000 a month**
  AND **5% of the total taxable and exempt supplies** → all input tax
  may be claimable (reg 26/27 disallowed still excluded; the
  longer-period test of para 8 applies at year end).

### The TX-RE tax code (the residual class)

`gst.tax_code` gains `is_residual_input_tax`. The schema seeds
**TX-RE — "Residual Input Tax (Apportioned)"** as a SYSTEM row
(`org_id NULL`, visible to every org through the org-or-NULL
resolution; the org-creation seed deliberately stays at its 8 core
codes — partially-exempt filers opt in by using the code):

```json
{
  "code": "TX-RE",
  "rate": "0.0900",
  "is_input": true,
  "is_claimable": false,
  "is_residual_input_tax": true,
  "f5_purchase_box": 5,
  "f5_tax_box": 7
}
```

**Semantics:** a TX-RE purchase counts in **Box 5** (the
partially-exempt filers' reporting class — the TX-E contrast, P108)
but NEVER claims Box 7 by code (`is_claimable = FALSE`, fail-closed);
the claim is the standard method's job, computed at the return.

### The compute contract (generate_f5 — both truths, one basis)

`POST /api/v1/{org_id}/gst/returns/{id}/?force=true` — the computed
return now carries the stored workings (the audit's "attribution
table" ask, on the return row):

- `residual_input_tax` — the period's residual-code GST pool (the
  raw two-truths figure; credit notes net by the sign column);
- `apportionment_rate` — **the whole percent** (NULL when the period
  has no supplies: no attribution basis — fail-closed);
- `apportioned_input_tax` — `residual × rate/100`, the 2-dp money
  quantum;
- `de_minimis_satisfied` — the reg-28 flag;
- **Box 7 = the claimable GST + the apportioned residual** (Box 8 and
  the 18/20 derived pair recompute after the addition — the DB CHECKs
  pin the identities);
- the SQL twin `gst.compute_f5_return` carries the same seams (two
  truths, one basis).

The GL side: the P106 posting split capitalises a residual code's GST
into the expense cost (fail-closed) — the reconciliation invariant is
residual-aware: `∑GL(1600) + apportioned == Box 7`; the operator
books the input-tax adjustment journal to move the claimable portion
(the IRAS annual-adjustment practice — corrections flow through a
later period's Box 7).

**Worked example** (the e2e fixture): SR 1,000 + 90; ES 650; TX-RE
100 + 9 → taxable 1,000 / total 1,650 → 60.6% → rate **61**;
apportioned **9.00 × 61% = 5.49**; Box 7 = 5.49; Box 5 = 100.00;
Box 8 = 84.51.

### The F5 detail read surface

`GET /api/v1/{org_id}/gst/returns/{id}/` — the detail response gains
the `apportionment` block (instance arithmetic, zero extra queries):

```json
{
  "apportionment": {
    "residual_input_tax": "9.00",
    "taxable_supplies": "1000.00",
    "total_supplies": "1650.00",
    "recovery_rate": 61,
    "apportioned_input_tax": "5.49",
    "de_minimis_satisfied": false
  },
  "warnings": [
    "De Minimis rule (IRAS reg 28) satisfied — all input tax may be claimable ..."
  ]
}
```

The `warnings` list gains the **reg-28 note** when
`de_minimis_satisfied` is set — the rule DISCLOSES, never auto-claims
(the longer-period test and the reg 26/27 exclusions are operator
determinations; the box-override path — with the P108 REVIEWED gate —
is the filing remedy). The P108 mixing warning (exempt + reverse
charge in one period) is rewritten for the new reality: the residual
leg IS apportioned now; the directly-exempt attribution leg stays the
override path. The reports page renders the apportionment card
(`f5-apportionment-card`) with the rate, the pool and the claim.

### The date-line residue (audit 2's M-05)

The GST calculate view's `issue_date` default moved from the bare
`date.today()` to the SGT-aligned `timezone.localdate()` — inside the
00:00–08:00 SGT window the bare date resolved the wrong
effective-rate boundary. Pinned by the no-bare-today standing gate
(production code may never call `date.today()` / `datetime.now()` /
`datetime.utcnow()`).

## P108 Addendum (2026-12-06) — the F5 statutory-truth batch

**Scope:** audit 1's M-04 (time of supply — no tax-point concept, F5
aggregated on the document date) + audit 1's M-03 (TX-E reports in
Box 5) + audit 2's H-01 seams (b) and (c) (the period basis + the
manual-box review gate) + the de-minimis disclosure (audit 1's I-02).
Schema **v1.2.16** (one nullable column + a data-level seed fix — NO
new tables or policies: 35 objects / 117 policies unchanged).

### The tax-point basis (schema v1.2.16 + behavioral)

The statutory basis (re-verified against the IRAS e-Tax Guide
"GST: Time of Supply Rules"): a supply is treated as made at the
**earlier of invoice issuance or payment receipt** — a deposit
received before the invoice pulls the supply (and its output tax)
into the RECEIPT period.

- `POST /orgs/{org}/invoicing/documents/{id}/approve/` stamps
  `tax_point_date = issue_date` (the issuance act — the default tax
  point).
- `POST /orgs/{org}/banking/payments/{id}/allocate/` moves a SALES
  document's tax point back to the payment date when the payment
  predates it (the deposit half of the rule; PURCHASE-side documents
  never move — the rule is an output-tax timing concept). The move
  never blocks cash settlement; a move crossing a FILED return's
  period is logged (the amendment flow is the remedy — the F7
  disclosure).
- **Both F5 computations** (`POST /orgs/{org}/gst/returns/{id}/` and
  the SQL function `gst.compute_f5_return`) aggregate on
  `COALESCE(tax_point_date, document_date)` — NULL tax points
  (pre-P108 rows, unapproved drafts) keep the document-date basis.

The invoice detail response (`GET
/orgs/{org}/invoicing/documents/{id}/`) gains read-only
`tax_point_date` (the issue-date fallback applies).

```bash
# the approved invoice carries its statutory tax point:
curl -s "$API/api/v1/$ORG/invoicing/documents/$DOC_ID/" \
  -H "Authorization: Bearer $TOKEN"
# 200 {..., "issue_date": "2026-01-10",
#        "tax_point_date": "2026-01-10", ...}
# a deposit-funded invoice reads e.g. "tax_point_date": "2025-12-15"
# (payment received before issue — the receipt period owns Box 1/6).
```

### The TX-E Box 5 exclusion

The seeded `TX-E` ("Input Tax Denied") drops its `f5_purchase_box`
mapping (`5 → NULL`, the idempotent `UPDATE` in the P108 block):
IRAS's completing guide — disallowed-expense purchases do NOT belong
in Box 5. A `TX-E` purchase line now feeds NO box (it never claimed
Box 7 — `is_claimable = FALSE`; the blocked GST capitalises into the
expense cost per the P106 posting contract). The TX-RE residual
split (partially-exempt filers who DO report residual expenses in
Box 5) stays registered forward with the apportionment table.

### The filing contract change — box overrides require REVIEWED

**BREAKING for override filers** (audit 2's H-01 seam c — the
mis-stated-return seam): `POST /orgs/{org}/gst/returns/{id}/file/`
with a `boxes` payload now requires the return's status to be
**REVIEWED** (the human gate the transition already provides) — a
typed 400 otherwise. Plain filings of the computed figures (no
`boxes`) are unchanged, and the P14 evidence contract (the ≥10-char
`override_reason` + the computed-vs-filed delta trail in `notes`)
carries through unchanged.

```bash
# the gate (a COMPUTED return refuses filer-written figures):
curl -X POST "$API/api/v1/$ORG/gst/returns/$RETURN_ID/file/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"filing_reference": "IRAS-F5", "boxes": {"box11_bad_debt_relief": "10.00"},
        "override_reason": "Bad-debt relief schedule BD-7 attached"}'
# 400 {"error": {"code": "validation_error", "message": "Cannot file
#        return with status 'COMPUTED' and box overrides — filer-written
#        figures require the review gate first (POST
#        /gst/returns/{id}/review/ transitions the return to REVIEWED;
#        plain filings of the computed figures need no review)."}}

# the review transition, then the same filing succeeds:
curl -X POST "$API/api/v1/$ORG/gst/returns/$RETURN_ID/review/" \
  -H "Authorization: Bearer $TOKEN" -d '{}'
# 200 {"message": "GST return reviewed", ...}
curl -X POST "$API/api/v1/$ORG/gst/returns/$RETURN_ID/file/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"filing_reference": "IRAS-F5", "boxes": {"box11_bad_debt_relief": "10.00"},
        "override_reason": "Bad-debt relief schedule BD-7 attached"}'
# 200 {"message": "GST return filed successfully", ...}
```

### The F5 read surface's statutory notes

The F5 detail response (`GET /orgs/{org}/gst/returns/{id}/` and the
compute POST's response) gains two fields:

- `net_gst_de_minimis` (bool) — IRAS: net GST payable/refundable
  under S$5 is not collected or refunded, and is not carried forward
  (the $5 boundary itself is collected — "less than $5"). The flag
  tells the filer why nothing is due.
- `warnings` (string[]) — the statutory warnings. The apportionment
  note fires when exempt supplies (box 3) and reverse charge (box 14)
  are both present in the period — the partially-exempt population
  whose Box 7 requires input-tax apportionment (not modelled; the
  box override with workings is the recourse).

```bash
curl -s "$API/api/v1/$ORG/gst/returns/$RETURN_ID/" \
  -H "Authorization: Bearer $TOKEN"
# 200 {..., "net_gst_de_minimis": false,
#        "warnings": ["Exempt supplies and reverse charge are both
#        present this period — Box 7 requires input-tax apportionment
#        for partially-exempt businesses, which the platform does not
#        model. ..."], "boxes": {...}, ...}
```

The reports page renders both (the amber warning banner + the blue
de-minimis note on the F5 boxes panel).

---

## P144 Addendum — the read-only-transaction doctrine for safe-method requests (2026-12-09, session 298)

The P144 sprint closed audit 1's F-05 deeper half (the read-only
half; P134 closed the executable timeouts half). The doctrine:

- **Every GET / HEAD / OPTIONS request** now executes inside a
  `SET TRANSACTION READ ONLY` transaction — the middleware's C-03
  request-spanning transaction is marked read-only as its first
  statement. A GET can never write, never take a row lock, and is
  bounded by the P134 role timeouts.
- **Every POST / PUT / PATCH / DELETE request** keeps the
  read-write transaction exactly as before.

**What an API consumer sees: nothing.** No GET endpoint in the
tree writes (the audit-log CSV export, the banking reads, the
reporting/coa reads, the PDPA GET trio are all reads), so every
correct consumer's behavior is byte-identical. The doctrine's
value is the failure-loud guarantee:

```bash
# a hypothetical future bug — a view that writes inside a GET
# handler — now fails at the DB level, never silently:
curl -s "$API/api/v1/$ORG/invoicing/documents/$DOC_ID/pdf/" \
  -H "Authorization: Bearer $TOKEN"
# 200 — the PDF GET renders inside the provably read-only,
# time-bounded transaction (the audit's named exhibit)
```

The refusal class a future GET-shaped write would surface is the
PostgreSQL typed `25006 read_only_sql_transaction` error — the
same class the doctrine's own suite pins
(`tests/security/test_read_only_transaction_doctrine_p144.py`:
the GET/POST read-only pair, the GET-shaped write's DB refusal,
the POST write-completes pin, the auxiliary branches, and the
static four-call-site source gate).

## P158 Addendum — the prescribed-period forward anchor + the RS-AT attributable-RC code + the buyer-side debit-note netting (audit 1's L-04/L-07/L-08)

**The prescribed-period anchor contract** — `POST /api/v1/{org_id}/gst/returns/` (body `{filing_frequency, start_date, periods}`): the QUARTERLY generator now anchors **FORWARD uniformly** — the first generated period starts on the first anchor month AT-OR-AFTER `start_date`, for calendar-aligned orgs (`gst_prescribed_offset_months` NULL) exactly as for offset orgs (the P111 contract, now the one contract for both branches). The pre-P158 calendar branch floored BACKWARD (a 10 Feb `start_date` generated a period beginning 1 Jan — BEFORE the request — while the same start with an offset anchored forward); now `start_date: "2026-02-10"` answers the **Apr–Jun** quarter (due 31 Jul), never a period predating the request. The at-anchor start is identity under both shapes (Jan → Jan–Mar, the P111 pins hold) and MONTHLY is unchanged (IRAS assigns monthly filers calendar months).

**The review-stamp regression cleanup** — `POST /gst/returns/{id}/?force=true`: the recompute regresses a REVIEWED return to COMPUTED and now CLEARS the stale review stamps — `reviewed_at`/`reviewed_by_id` are NULL after any recompute (the stamps die with the status they certify; a row that never carried them stays NULL — the clear never invents). The segregation gate's own doctrine ("a COMPUTED return carries no reviewer stamps") is now literally true: re-review (`POST /gst/returns/{id}/review/`) is the only path that (re)stamps.

**The `RS-AT` attributable-RC tax code** (schema v1.2.43, DATA-ONLY — the census UNCHANGED at 39 objects / 129 policies): the system catalogue's new row, visible in `GET /api/v1/{org_id}/gst/tax-codes/` (the system rows ride every org's list). The IRAS e-Tax Guide "GST: Reverse Charge Tax on Imported Services" §4.1: imported services DIRECTLY attributable to the making of taxable supplies claim their input tax IN FULL — an RS-AT-coded purchase line enters Box 5, claims Box 7 in full (`is_claimable` TRUE), and self-charges Boxes 14/1/6 exactly like RS; it NEVER rides the residual pool (`is_residual_input_tax` FALSE). `RS` itself is UNCHANGED (the mixed-use fail-closed residual default — the audit's "Verified (conservative)" direction stands): only directly-attributable lines move to RS-AT. The full 3-band rate history ships (9% from 2024 · 8% for 2023 · 7% for 2007-2022 — the retrospective attribution resolves on historical documents, the P131 doctrine). Orgs opt in by use (the TX-RE precedent — the org-creation seed keeps its 8 core codes).

**The buyer-side debit-note netting** — the `PURCHASE_DEBIT_NOTE` document type changes semantics platform-wide (audit 1's L-08, the IRAS "Invoicing Customers" confirmation: a debit note "is a document that you issue to a supplier from whom credit is due" and "must show the same details required for credit notes"): the buyer's PDN now NETS like a credit note —

- the **F5 boxes** (the compute + the SQL twin, one basis): a PDN's lines net Boxes 5 and 7 (the audit's named boxes) and its reverse-charge lines net Boxes 14/1/6;
- the **GL posting** (P11/C-1's purchase half): a posted PDN posts the PCN's exact legs — Dr AP (the liability nets), Cr expense, Cr GST-input — never the invoice-direction legs;
- the **subledger** (the aged payables + the dashboard's outstanding payables, the mirrored-surfaces contract): the PDN left the face-value payable set and joins the netting set — its unapplied amount nets against ITS original bill (the `related_document_id` pairing, the P47 allocation doctrine, floored at 0; an orphan PDN with no pairing neither nets nor counts as its own payable row);
- the SELLER's `SALES_DEBIT_NOTE` keeps the additive direction everywhere (it increases what the customer owes — the sales-side doctrine is untouched).

The composing guidance: a PDN correcting an RS-AT purchase nets the fully-claimable input tax back out of Box 7 — the two P158 changes ride the same document without special cases.

```bash
# the prescribed periods from a mid-quarter start — the FIRST period is Apr–Jun, never the Jan–Mar that predates the request
curl -s -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"filing_frequency": "QUARTERLY", "start_date": "2026-02-10", "periods": 2}' \
  "$API/api/v1/$ORG/gst/returns/"
# → results[0].period_start == "2026-04-01" (the forward anchor, both branches)

# the force recompute clears the review stamps (a re-review is required before filing)
curl -s -X POST -H "Authorization: Bearer $TOKEN" \
  "$API/api/v1/$ORG/gst/returns/$RET/?force=true"
# → status COMPUTED · reviewed_at null · reviewed_by null

# the attributable-RC code in the org's catalogue (the system row)
curl -s -H "Authorization: Bearer $TOKEN" \
  "$API/api/v1/$ORG/gst/tax-codes/?search=RS-AT" | jq '.results[0]'
# → is_claimable true · is_reverse_charge true · is_residual_input_tax false · f5_purchase_box 5 · f5_tax_box 7

# the purchase debit note correcting a bill — issue_date inside the period, related_document_id names the bill
curl -s -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"document_type": "PURCHASE_DEBIT_NOTE", "contact_id": "'"$SUPPLIER"'", "issue_date": "2026-06-20",
       "due_date": "2026-07-20", "related_document_id": "'"$BILL"'",
       "lines": [{"account_id": "'"$EXPENSE"'", "description": "shortfall returned", "quantity": 1,
                  "unit_price": "200.00", "tax_code_id": "'"$TX"'"}]}' \
  "$API/api/v1/$ORG/invoicing/documents/"
# the aged payables: 1,090.00 − 218.00 → 872.00 netted (type=payables)
curl -s -H "Authorization: Bearer $TOKEN" \
  "$API/api/v1/$ORG/reports/aged/?type=payables&as_at=2026-12-09" | jq '.totals'
```

## P210 Addendum — the read-posture unification (the external API authorization audit's six findings: the banking 403 envelope · the fiscal-year read · the GST returns read · the seed idempotence · the register→login annotation · the contact DELETE verb)

**X-1 — the banking 403 rides the typed envelope (the audit's finding 1).** The banking family was the LAST plain-string 403 in the API: `POST /{org_id}/banking/payments/receive/` (and the make/void/allocate paths), the bank-account create/patch/delete trio, the statement import, and the reconcile/unreconcile pair answered `{"error": "You do not have permission to manage payments."}` for a Viewer. All ten sites now answer the P209 unified envelope: **403 `{"error": {"code": "permission_denied", "message": "You do not have permission to manage payments.", "details": {}}}`** — the message text is byte-identical (the toast UX unchanged); only the shape joins the contract. A member WITH `can_manage_banking` is unaffected (the gate still passes them to the serializer).

**X-2 — the fiscal-year list read is member-open (the audit's finding 2).** `GET /api/v1/{org_id}/fiscal-years/` previously carried a class-level `CanCreateJournals` gate — a Viewer (read-only) got a 403 on a pure read while the sibling `GET /{org_id}/fiscal-periods/` was member-open. The view is GET-only (the class-level write gate gated nothing but the read); the read is now **member-open** — every accepted member reads the org's fiscal calendar. The write surfaces (the period/year CLOSE endpoints) keep their `can_manage_org` gates unchanged.

**X-3 — the GST returns reads are member-open (the audit's finding 3).** `GET /{org_id}/gst/returns/` (the list — the P196 paginated envelope unchanged) and `GET /{org_id}/gst/returns/{return_id}/` (the detail) previously carried a class-level `CanFileGST` gate — a read-only Viewer could see `gst_payable` on the dashboard but not the returns surface (the audit's own flag). Both GETs are now **member-open**, matching the four sibling GST reads that were already member-open (the F7/LPA proposals, the deadlines, the turnover status). Every WRITE keeps the `CanFileGST` gate — the create path (`POST /gst/returns/`), the F5 recompute (`POST /gst/returns/{id}/`), file, review, request-f7, amend, incidental-exempt, retained-assets, declare-final, and the turnover snapshots — now enforced at the METHOD level with the typed 403 `permission_denied`.

**X-4 — the global-role seed is idempotent (the audit's finding 4; schema rung v1.2.64).** The schema file's §14a system-role seed (Owner/Admin/Accountant/Bookkeeper/Viewer — the global `org IS NULL` rows) is now the guarded `INSERT … WHERE NOT EXISTS` form: re-running the seed block (the re-bootstrap class) is a no-op. The audit's live substrate had two identical NULL-org Owner rows (Postgres UNIQUE(org, name) cannot dedupe NULL-org rows) — the class of defect is closed for every fresh load; existing substrates keep any pre-P210 duplicates (de-duplication is data surgery, not a schema rung — the p210 gate `tests/security/test_role_seed_idempotence_p210.py` proves the five rows exist exactly once on a fresh load).

**X-5 — the register→login example states the verification step (the audit's finding 5).** The P196 §2 example (register → login → 200) now carries the annotation: **a fresh unverified account's login answers the state-blind 401 `invalid_credentials` — with the CORRECT password — until the emailed link is confirmed** (`POST /api/v1/auth/verify-email/confirm/` with the single-use token). Scripted harnesses MUST insert the confirm between register and login; the `# 200` envelope in the example is the response AFTER the verification step.

**X-6 — the contact DELETE answers a bodyless 204 (the audit's finding 6; the P106 verb doctrine).** `DELETE /api/v1/{org_id}/invoicing/contacts/{contact_id}/` (the soft-deactivate) now answers **204 with no body** — the same verb contract as the org deactivate (P106) and the member revoke. The soft-deactivation itself is unchanged (the row's deactivated stamp lands behind the 204); the Viewer 403 gate is unchanged.

## P209 Addendum — the unified error envelope (F-08/R9-L1) + the JSON 404/500 handlers · the operator unlock (R9-L2) · the dashboard rename (R9-L8)

**The unified error envelope (F-08 — every error answers the ONE contract).** Every error response now carries `{"error": {"code", "message", "details"}}` — the pre-P209 corpus answered the typed domain refusals in the envelope but the DRF-native shapes went bare: serializer validation was `{"field": ["msg"]}` or `{"non_field_errors": ["msg"]}`, the detail-only shapes were `{"detail": "..."}`. All of them now ride the envelope:

- a serializer 400 answers `{"error": {"code": "validation_error", "message": "field: first message", "details": {"field_errors": {"field": ["msgs"], ...}}}}` — the original field dict lives whole under `details.field_errors` (the programmatic surface), the message carries the same "field: msg" summary the web client rendered before (the toast UX is unchanged);
- the detail-only shapes map through the typed code table with DRF's own message: unauthenticated **401 `not_authenticated`** ("Authentication credentials were not provided."), a DRF permission failure **403 `permission_denied`**, DRF's own not-found **404 `not_found`**, the wrong method **405 `method_not_allowed`** ('Method "PATCH" not allowed.'), malformed JSON **400 `parse_error`**, the DRF throttle **429 `rate_limit_exceeded`** (the wait rides `details`);
- the typed domain refusals (the LedgerSGException family) are unchanged — they always were the envelope; a 200 success body never gains an `error` key.

**The JSON 404/500 fallback handlers (R9-L1's production half).** An unknown `/api/` sub-route, a namespace typo, or a malformed-UUID path segment (the `<uuid:org_id>` converter miss) answers the typed envelope — `{"error": {"code": "not_found", "message": "Resource not found", "details": {}}}` with an `application/json` content type — never Django's HTML page. The same holds for the Django-level 500 net on `/api/` paths (`internal_error`). Paths outside `/api/` keep Django's default HTML behaviour. (The DEBUG=True technical page in the z_sandbox dev profile is the R9-H2 dev-profile rider — deliberately untouched.)

**The lock-cap operator unlock (R9-L2 — the recovery runbook).** The 10th consecutive TOTP lockout writes the never-clearing 100-year cap window; the self-service exits are a recovery code or a successful login. For an operator with a locked-out owner (the recovery codes lost), the recovery channel is the operator shell:

```bash
# dry-run first (the report only):
python manage.py mfa_unlock_totp_device --user owner@example.sg
# the write (the full ladder reset + the audited row):
python manage.py mfa_unlock_totp_device --user owner@example.sg --commit
# P336/A8: add --as-user <operator email|uuid> to record the OPERATOR in the
# audit row's new_data (actor "operator" + actor_user_id + actor_email);
# without the flag the row is marked actor "unattributed" — it never
# implies the unlocked account acted. The subject stays the unlocked account.
```

The command accepts an email or a UUID; `--commit` clears `locked_until`/`lock_count`/`failed_attempts` (the next wrong code starts at ladder rung #1 — the unlock is the RECOVERY, not a window shave) and lands the audited `MFA_DEVICE_OPERATOR_UNLOCK` row through `audit.append_event` (the auth shape: entity `app_user`, the acting user's id; `new_data` carries the account email + the cleared triple — never a secret). Dry-run is the default; an unknown user exits nonzero (the typo'd email never silently no-ops); a user with no live device (or a revoked row) reports honestly and touches nothing. There is deliberately NO HTTP unlock surface — an attacker-reachable unlock endpoint is the opposite of the lock's purpose.

**The dashboard threshold rename (R9-L8).** The dashboard metrics body's `gst_threshold_amount` key is now **`current_turnover`** (the rolling 12-month taxable turnover that value always carried — the key's old name suggested a threshold); `gst_threshold_status` / `gst_threshold_utilization` (the integer percent) / `gst_threshold_limit` are unchanged. The compliance-alerts endpoint's `gst_threshold_amount` key (which carried a DIFFERENT value — the limit itself) is now **`gst_threshold_limit`**. The same key no longer carries two meanings on two endpoints.

**The FILED self-attestation copy (F-11).** Filing a GST return records it as FILED with the `filing_reference` you supply — the app computes `filed_late`/`days_late` and the outstanding balance, but the submission to IRAS myTax Portal is the operator's own out-of-band duty (ADR-P154): FILED here means "recorded as filed", not "accepted by IRAS". No late-penalty estimate is computed.

## P208 Addendum — the four-eyes filing toggle (R9-M2) + the filing-seam gates (R9-M1's account half · R8-L2 · F-06)

**The `require_four_eyes_filing` key** — body `{"enabled": true | false}`, the same P157 registry surface (`PUT /api/v1/{org_id}/settings/policies/require_four_eyes_filing/`, CanManageOrg-gated; the member-readable list carries it; a non-dict payload or a non-bool `enabled` is the typed 400 **`invalid_policy_value`**): the org-level maker-checker toggle. When **ON**, the filing seam REFUSES `reviewer == filer` REGARDLESS of the member census — the strict four-eyes mode (audit 2's live evidence: the same Owner moved COMPUTED → REVIEWED → FILED within one second on a single-member org; the P154 count-based gate never fired because it needs ≥2 filing-capable members). The refusal is the typed 403 **`reviewer_filer_same`** whose message names the knob's own remedy: add a second filing-capable member, or the org manager turns the policy off — the toggle IS the documented single-user fallback. When **OFF** (or never set), the P154 count-based segregation gate keeps its own doctrine (≥2 filing-capable members → reviewer≠filer enforced; a single-filer org self-files — the documented exception). The gate fires only on the REVIEWED path (a COMPUTED return carries no reviewer stamps).

**The manual-journal control-account guard (R9-M1's account-class half)** — `POST /api/v1/{org_id}/journal-entries/entries/` now refuses a MANUAL line posted to an `is_system` or `is_control` account (1200 AR, 2100 AP, the 1600/2600 GST input/output family, the retained-earnings class) with the typed 400 **`system_control_account`** naming the offending account: these accounts are subledger- and system-managed (the schema's own `coa.account.is_control` doctrine) — a manual line to 2600 moves the GL GST liability with no Box 6 movement (the silent GL-to-F5 reconciliation break the audit proved). Post to an operating account, or use the sanctioned document flows. The REVERSAL flow (the §11c-verified correction path) is exempt.

**The frequency-transition control (R8-L2)** — `PATCH /{org_id}/settings/` refuses a `gst_filing_frequency` change (MONTHLY ↔ QUARTERLY) while live (DRAFT/COMPUTED/REVIEWED) returns exist, with the typed field error naming the live count and the controlled path (close or file the live returns first — the amendment flow is the correction path — then change the frequency; the calendar regenerates cleanly). The IGDS approval's statutory MONTHLY force (P207) bypasses the census by construction — the obligation rides the approval, not a calendar preference.

**The Box-13 variance gate + the BCRS deposit guard (F-06)** — (a) filing a COMPUTED return whose `box13_gl_variance` is nonzero now refuses with the typed 403 **`box13_variance_review_required`**: the compute's own warning ("review the reconciliation before filing") is finally a gate — pass the REVIEWED transition (the review IS the attestation) or recompute after reconciling the GL; a zero-variance COMPUTED return and a REVIEWED return still file directly. (b) An invoice line with `is_bcrs_deposit: true` posted to a REVENUE or OTHER_INCOME account refuses at the line serializer with the typed field error — a deposit is a liability movement, never revenue (posting it to 4000 overstates Box 13 by the pass-through deposit); post the deposit to the deposits liability family (e.g. 2510).

```bash
# the four-eyes toggle ON
curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"enabled": true}' \
  "$API/api/v1/$ORG/settings/policies/require_four_eyes_filing/"

# the policy list carries it (member-readable)
curl -s -H "Authorization: Bearer $TOKEN" \
  "$API/api/v1/$ORG/settings/policies/"
```

## P157 Addendum — the per-org MFA policy (audit 1's M-12) + the reg-34 org classification

**The organisation policy surface** — the FIRST API consumer of `core.organisation_setting` (the §3j key-value table; the §11a DB audit trigger lands the evidence row on every write):

- **`GET /api/v1/{org_id}/settings/policies/`** — member-readable (the roster posture: visibility is not admin-gated): the P21 list envelope `{results: [{setting_key, setting_value, updated_at}], count}`.
- **`PUT /api/v1/{org_id}/settings/policies/{key}/`** — `CanManageOrg`-gated (the P7/F-10 settings doctrine). The body IS the policy value. The validator registry answers per key; an unknown key is the typed 400 **`unknown_policy_key`**. The 200 envelope: `{setting_key, setting_value, description, updated_at, stamped_enrolment_windows}`.

**The `require_mfa_for_roles` key** — body `{"roles": ["Owner", "Admin", ...]}`: the org's own MFA policy (audit 1's M-12: "MFA is optional everywhere; no organisation policy can require it for privileged roles"). Validation: each name must exist in the org's role catalogue (`unknown_role`, naming the offender; the catalogue check mirrors `GET /roles/` — the global system seeds + the org's own rows), duplicates refuse (**`duplicate_role`**), a non-object payload refuses (**`invalid_policy_value`**); `{"roles": []}` is the knob-OFF shape (accepted). The save **stamps a 14-day enrolment window** (`app_user.mfa_enrolment_deadline` — the P150 grandfather shape) for every ACCEPTED member holding a listed role who has not enrolled a second factor, when their deadline is NULL or past (the **rescue**: a locked-out member's org manager re-saves the policy — a fresh window); an ACTIVE window is never moved (the never-weaken rule). The response's `stamped_enrolment_windows` is the count.

**The enforcement fan-out** (the four seams M-12 names):

1. **Login** (`POST /auth/login/`): a FACTOR-LESS member holding a listed role in a knob-on org is refused with the typed 401 **`mfa_enrolment_required`** — AFTER the password verdict (the P136 no-oracle doctrine: a wrong password still answers `invalid_credentials`), BEFORE the tokens are minted — unless the 14-day window is ACTIVE. The message names the enforcing orgs + roles and the enrolment remedy. Enrolled members are unaffected (the `mfa_required`/`webauthn_required` branches own them).
2. **Refresh** (`POST /auth/refresh/`): the same consult on every rotation — a past-window listed member's refresh refuses with the same typed 401 (a stale session cannot outlive the window through the refresh path).
3. **The sensitive seams** (filing / payments / exports / role grants — `require_step_up`'s factor-less branch): a past-window listed actor is refused with the `MfaEnrolmentRequired` 403 whose `details` carry the `orgs` (each `{name, role}`) + the `enrolment` endpoint + the remaining `deadline`; within-window the seam passes (the P150 countdown). The P150 privileged gate keeps precedence for the privileged class (its refusal shape carries no `orgs` key).
4. **The role grant** (`POST /api/v1/{org_id}/members/{membership_id}/` role change): granting a knob-listed role in a knob-on org to a member with NO confirmed second factor refuses with **`mfa_required_for_role`** (the `privileged_mfa_required` copy class: the member enrolls FIRST — they can still sign in, they hold no listed role yet — THEN receives the grant; no deadlock).

**The rescue runbook** (the enrolment endpoints are JWT-gated, so a past-window factor-less member cannot self-enroll): the org manager re-saves the MFA policy — `PUT /settings/policies/require_mfa_for_roles/` — which re-stamps a fresh 14-day window for every covered member whose deadline is NULL or past; the member signs in within the window and enrolls via `POST /auth/mfa/enroll/`.

**The `gst_org_classification` key** — body `{"classification": "standard" | "regulation_34_business"}` (the P156 forward register's #2; anything else refuses **`invalid_classification`**): the reg-34 org classification. **DISCLOSURE-ONLY** (the P156 decision holds): the GST return detail's `apportionment` block gains the additive **`org_classification`** field (`"standard"` when unset; a corrupt row also reads standard — the fail-safe), and `reg34_caveat` becomes the LIVE notice for the classified org ("This organisation is classified as a regulation 34 business — the regulation-33 numerator treatment does not apply; override Box 7 through the REVIEWED box-override path instead"). The computed figures NEVER move with the classification — the REVIEWED box-override path stays the reg-34 remedy.

```bash
# the policy list (member-readable)
curl -s -H "Authorization: Bearer $TOKEN" \
  "$API/api/v1/$ORG/settings/policies/"

# the MFA knob: require MFA for the Owner + Accountant roles
curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"roles": ["Owner", "Accountant"]}' \
  "$API/api/v1/$ORG/settings/policies/require_mfa_for_roles/"

# the classification: declare the org a regulation 34 business
curl -s -X PUT -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"classification": "regulation_34_business"}' \
  "$API/api/v1/$ORG/settings/policies/gst_org_classification/"
```

## P156 Addendum — the partial-exemption completion (audit 1's M-09: the reg-33/reg-35 basis + the reg 29(3) declaration + the longer-period adjustment proposal)

**The completed apportionment workings** (the GST return detail's `apportionment` block — every consumer's read): the standard method now computes the IRAS Partial Exemption guide's FULL shape, and the block discloses the basis it actually used. `reg35_test_satisfied` — the Regulation 35 Test verdict (para 6.2: the period's NON-regulation-33 exempt supplies do not exceed 5% of the taxable + exempt total, the fn-4 N1-excluded basis). When satisfied, the regulation-33 exempt value (`exempt_reg33_supplies` — the ES33-coded portion of Box 3; the P123 catalogue split the compute now consumes) rides the apportionment NUMERATOR per para 7.1(d)(i); when failed, the numerator is the taxable figure alone (para 7.1(d)(ii)). The block now carries the honest computed basis: `numerator_used` + `denominator_used` (replacing the never-matched `taxable_supplies = box1+box2` / `total_supplies = box4` disclosure — `taxable_supplies` is now the P145 N1-excluded taxable, `total_supplies` the denominator actually used), the split (`exempt_reg33_supplies`, `exempt_non_reg33_supplies`, `exempt_incidental_supplies`), `provisional: true` (para 8.2 — every period's claim is only provisionally allowed until the longer-period adjustment), and the `reg34_caveat` (the reg-33 numerator applies only to non-regulation-34 businesses — banks, insurers, pawnbrokers override Box 7 through the REVIEWED path instead). `compute_apportionment`'s own contract is UNCHANGED (the whole-percent half-up + the fail-closed `total <= 0` rule).

**The reg 29(3) incidental-exempt declaration** — `POST /api/v1/{org_id}/gst/returns/{return_id}/incidental-exempt/` (CanFileGST — the GST-surface convention), body `{"value": "5000.00", "reason": "one incidental let of a storage unit, not a separate business (para 9.1)"}`. The operator SELF-ASSESSES the conditions (para 9: a predominantly-taxable business, not a separate business, ≤ 4 occurrences, minimal resources — the reason carries the facts; para 9.3: no Comptroller approval within the conditions) and the declared value leaves the apportionment DENOMINATOR (the formula's N2/N3 — never the numerator) in both reg-35 branches. The 200 envelope carries the recompute instruction + the full return detail (the reason rides the row's notes; the `trg_audit_gst_return` DB trigger lands the evidence row). Typed refusals: **`return_filed_immutable`** (a FILED/AMENDED statutory record — the declaration must precede the filing) and **`incidental_exceeds_exempt`** (the value exceeds the period's NON-reg-33 exempt pool — Box 3 − the reg-33 figure; note N2: regulation 33 exempt supplies are never deductible, and a zero pool means there is nothing to deduct). `"value": "0"` clears the declaration (the idempotent undo). A declared value moves the ratio only after the recompute — `POST /gst/returns/{id}/?force=true` (the message says so).

**The longer-period adjustment proposal (the LPA)** — `GET /api/v1/{org_id}/gst/returns/{return_id}/lpa-proposal/` (any org member — a PURE READ on the P153 F7-proposal template: nothing is written). For the Apr-Jun quarterly F5 — the first return after the tax year (1 Apr–31 Mar, para 8.4) — the proposal recomputes the year per para 8.9 with the SAME method over the stored quarterly workings (the statutory record): each quarter's N1-excluded taxable, exempt, the reg-33 split, the declared incidental value, the residual pool, and the provisional claim; the annual Regulation 35 Test re-runs per para 6.3; the whole-percent annual rate yields the year's recoverable; the **adjustment** is the claimed total minus the recoverable (`direction: "over"` — deduct; `"under"` — add; `"none"`), with the para 8.10 remedy spelled out (adjust in Box 7 of THIS return through the box-override path with a reason — the P108 REVIEWED gate, never automatic). The `de_minimis_second_determination` block carries the paras 8.7-8.8 four-row verdict (`annual_satisfied`, the per-quarter flags, `verdict: no_adjustment | claim_back | adjustment_required`, the remedy) — DISCLOSURE ONLY, the same doctrine as the quarterly De Minimis. The response rides `longer_period {start, end}`, `quarters[]`, `annual {taxable, exempt, exempt_reg33, non_reg33_exempt, reg35_satisfied, numerator, denominator, rate, residual_total, recoverable}`, `claimed_total`, `adjustment {direction, amount, remedy}`, and the `provisional_note`. Typed refusals: **`lpa_not_quarterly`** (a monthly/annual period is not the LPA surface), **`lpa_not_first_period`** (not the Apr-Jun quarter — the adjustment rides the first F5 after the year), **`lpa_no_prior_period`** (the year holds no computed F5 to recompute).

**CLI example — the year-end walk:**
```bash
# 1. the Apr-Jun quarter's LPA proposal (a pure read)
curl -s -H "Authorization: Bearer $TOKEN" \
  "$API/api/v1/$ORG/gst/returns/$Q4_ID/lpa-proposal/"
# → 200 {return_id, longer_period: {start: "2026-04-01", end: "2027-03-31"},
#        quarters: [{period, status, taxable_n1, exempt, exempt_reg33,
#                    exempt_incidental, residual, claimed}, …],
#        annual: {…, rate: 86, recoverable: "38473.60"},
#        claimed_total: "39316.39",
#        adjustment: {direction: "over", amount: "842.79",
#                     remedy: "… deduct it from Box 7 of THIS return …"},
#        de_minimis_second_determination: {…},
#        provisional_note: "…"}   # the guide's own Appendix-3 shape

# 2. (optional) the quarter's own reg 29(3) declaration, before the compute
curl -s -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"value": "5000.00", "reason": "one incidental let (para 9.1)"}' \
  "$API/api/v1/$ORG/gst/returns/$Q_ID/incidental-exempt/"
# → 200 {message: "… recompute the return (POST /gst/returns/{id}/?force=true) …",
#        return: {…apportionment: {…, reg35_test_satisfied: true,
#                exempt_incidental_supplies: "5000.00", provisional: true, …}…}}
```

## P201 Addendum — the audit-residual wave (the five 2026-12-12 audits' validated residuals: the unified TOTP word, `contact_type`, the document role gate, the relative page links, the negative-rate refusal + the F5↔FILED-F8 cross-type guard, the IGDS file-seam gate, the FILED-status copy, the health provenance)

### 1. The unified TOTP refusal word (audit _7's R5-L5)

The same failure — a wrong or spent two-factor code — answered two
codes: the confirm arm (`POST /auth/mfa/confirm/`) said
`invalid_totp_code`, the login (`POST /auth/login/` with
`totp_code`) and step-up (`POST /auth/mfa/step-up/`) arms said
`invalid_totp`. P201 unifies to **`invalid_totp`** everywhere:

```bash
curl -s -X POST "$BASE/api/v1/auth/mfa/confirm/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"code": "000000", "password": "..."}'
# 400 {"error": {"code": "invalid_totp", "message": "Invalid two-factor code."}}
```

The per-endpoint request FIELD names stay their own contracts
(`code` on confirm, `totp_code` on login/step-up) — only the refusal
CODE unified. Any client matching `invalid_totp_code` on the confirm
arm should match `invalid_totp` (one word, one truth).

### 2. `contact_type` on the contact create (audit _7's R5-M2)

`POST /{org_id}/contacts/` now accepts **`contact_type`** — the
model's own classification column (the web app's contacts hook has
always sent it; DRF silently dropped it). The vocabulary:
`CUSTOMER` / `SUPPLIER` / `BOTH` (case-insensitive on entry,
normalized to the DB CHECK's UPPERCASE values). The word DERIVES the
`is_customer` / `is_supplier` flags; an unknown word is a field
error; absent keeps the documented customer-only default.

```bash
curl -s -X POST "$BASE/api/v1/{org_id}/invoicing/contacts/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name": "Acme Pte Ltd", "contact_type": "supplier"}'
# 201 — is_customer=false, is_supplier=true (the derived flags)

curl -s -X POST "$BASE/api/v1/{org_id}/invoicing/contacts/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name": "Bad", "contact_type": "vendor-partner"}'
# 400 {"contact_type": ["'vendor-partner' is not a valid contact type — choose CUSTOMER, SUPPLIER, or BOTH."]}
```

### 3. The document ROLE GATE (audit _7's R5-M2's other half)

The document create (`POST /{org_id}/invoicing/documents/`) now
refuses a contact whose flags do not match the document family:

- a **PURCHASE_*** document on a customer-only contact -> the typed
  400 **`contact_not_supplier`**;
- a **SALES_*** document on a supplier-only contact -> the typed
  400 **`contact_not_customer`**.

Both refusals name the remedy (set the flag on the contact, or pick
the right one). A BOTH contact keeps working for both families.

### 4. RELATIVE pagination page links (audits _5 R5-I1 / _6's family)

Every paginated envelope's `next` / `previous` are now **relative
paths** — `/api/v1/...?limit=&offset=` — carrying the caller's
filters verbatim. The pre-P201 absolute URL baked the serving
`Host` into the cursor (the audit's live `http://localhost/...`
leak on the tunnelled mirror); a relative link resolves against
whatever origin the client already uses. Clients that parsed the
absolute URL should switch to resolving the path against their own
base URL.

### 5. The negative GST rate refusal (audits _3 N-2 / _5 R5-L2 / _7 R3-N2)

The line/document calculation seam answers the typed 400
**`gst_rate_negative`** for a rate below zero — a data fault (a
minus-sign slip, a mis-seeded code row), never a silent zero-rated
compute. `rate = 0` stays the honest zero-rated shape; positive rates
compute unchanged (the cent-level HALF_UP pins hold).

### 6. The F5↔FILED-F8 cross-type overlap guard (audits _6 LSG-M-02 / _3 N-5; schema rung v1.2.58)

An F5 whose window overlaps a **FILED/AMENDED F8** now refuses
exactly like an F5-vs-F5 overlap — the typed 409
`overlapping_filed_period` naming the F8, at create
(`overlapping_period`), generate, and file; the direct-SQL trigger
refuses the same shape (`check_violation`). F7s stay exempt (the
amendment contract); a LIVE (DRAFT/COMPUTED/REVIEWED) F8 still
re-derives at the F5's filing (the P196 doctrine). Schema rung
**v1.2.58 TRIGGER-BODY-ONLY** (`CREATE OR REPLACE FUNCTION
gst.enforce_gst_period_overlap` — the census HOLDS at 42/141);
a live host applies the §13 idempotent block on both databases.

### 7. The IGDS file-seam gate (audits _4 N-1 / _5 R5-H1 / _7 R5-H1 — behavior-internal)

`file_return` no longer re-derives Boxes 18/20 unconditionally: a
non-IGDS org's FILED receipt keeps the IGDS section at zero (the
compute seams' `igds_approved` gate now rides the filing seam too).
The P99/A11 REVIEWED `box19` override capture SURVIVES through the
identity arm (18 = Box 8, 20 = 18 + 19 — the only DB-legal shape
for a filed box19). No API contract change on the happy path.

### 8. The FILED-status re-file refusal + the unknown-frequency refusal (audits _7 R5-L4 / _5 R5-L3)

- Filing an already-FILED/AMENDED return answers the typed 400
  **`return_already_filed`** naming the F7 amendment flow (the
  "compute the return first" copy now belongs to the DRAFT shape
  only).
- An org `gst_filing_frequency` outside MONTHLY/QUARTERLY answers
  the typed 400 **`filing_frequency_conflict`** naming the org's own
  value (the operator's remedy is the settings PATCH). The monthly
  create's mid-month start now anchors FORWARD to the next month's
  day 1 (the P158 contract — one answer for both branches).

### 9. The health provenance (audits _5 R5-I4 / _6 LSG-L-01)

`GET /api/v1/health/` and the API root derive `version` from the
installed package (pyproject's single source — never a hardcoded
literal). The health body gains the ADDITIVE **`build_sha`** key
when the CI/image build injects the new env knob
`LEDGERSG_BUILD_SHA`; unset (the local/dev default) the key stays
absent.

## P205 Addendum — the counterparty-classification wave (the P203 monitors' input columns become operable)

The session's own validated seam, implemented TDD-first
(`docs/REMEDIATION_PLAN_2026-12-13_P205.md`). The P203 regime monitors
read the contact's own columns — `compute_rc_liability`'s counterparty
test (`c.is_gst_registered = FALSE`) and `compute_ovr_liability`'s
§3.2 B2C test (`c.country = 'SG' AND c.is_gst_registered = FALSE`) —
but NO write surface exposed the classification flag: the create
serializer declared neither `is_gst_registered` nor `gst_reg_number`
(the PATCH accepted the number since P11/M-4), and the update
serializer accepted the number but never the flag, so a GST-registered
B2B customer created through the API carried the model default FALSE
forever — its REMOTE_SERVICE sales inflated the OVR B2C slice with no
surface to correct it (the P201/R5-M2 silent-drop class). This wave
exposes both columns on both write paths, additively, with the honest
derivation.

### 1. The create surface accepts the classification pair

```bash
# a number-on-file B2B customer, creatable in ONE step now (previously
# the create accepted neither key — the number needed a second PATCH)
curl -X POST "$API/api/v1/$ORG/invoicing/contacts/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{
        "name": "B2B Customer Pte Ltd",
        "contact_type": "CUSTOMER",
        "country": "SG",
        "gst_reg_number": "M12345678X",
        "is_gst_registered": true
      }'
# 201 → the detail read carries BOTH keys; the derivation below applies
# when the flag is omitted.
```

**The derivation rule (both write paths):** a non-empty `gst_reg_number`
derives `is_gst_registered=true` when the flag is ABSENT from the
payload — the number IS the registration evidence (the P201
`contact_type` mapping's own shape). An EXPLICIT flag always wins: the
cancelled-registration edge (a number on file with the counterparty
deregistered) stays operator-owned — `"is_gst_registered": false`
alongside a number is accepted and respected. A CLEARED number
(`""`) derives nothing (a cleared number does not deregister the
counterparty). Absent keys keep every documented default (zero drift
for pre-P205 clients).

### 2. The PATCH surface flips the classification

```bash
# the operator's correction — the OVR B2C slice's own input column
curl -X PATCH "$API/api/v1/$ORG/invoicing/contacts/$CONTACT_ID/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"is_gst_registered": true}'
# 200 → the registered counterparty drops OUT of the OVR §3.2 B2C slice
# and the RC counterparty test on the next monitor read.

# the number alone derives the flip (the evidence-first shape)
curl -X PATCH "$API/api/v1/$ORG/invoicing/contacts/$CONTACT_ID/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"gst_reg_number": "M11223344Y"}'
# 200 → is_gst_registered is now true (derived; the flag was absent).
```

### 3. The country normalisation (both paths)

`PATCH {"country": "sg"}` now persists `'SG'` — the update path
matches the create path's own `.upper()` (a lowercase PATCH previously
persisted raw and the OVR belonging test `c.country = 'SG'` missed the
contact silently; the service normalises at the single-writer seam, so
every caller benefits).

### 4. The list row's additive key

`GET /{org_id}/invoicing/contacts/` rows now carry `is_gst_registered`
(the list serializer's additive Meta row — the detail read always
carried it; the web row renders the GST-registered badge from it).
Every pre-existing reader is unaffected: the key is additive, the
shape otherwise unchanged.

**No schema change** — both columns exist since seed
(`contact.is_gst_registered BOOLEAN NOT NULL DEFAULT FALSE`,
`country CHAR(2) NOT NULL DEFAULT 'SG'`); the census HOLDS at 42/141.
**No new env rows** — the wave reads existing columns only.

## P204 Addendum — the regime-evidence wave (the RC/OVR snapshot rows on the P182 evidence table, the quote→invoice conversion's class carry, the web supply-class surfaces)

The P203 forward register's own named rows, implemented TDD-first
(`docs/REMEDIATION_PLAN_2026-12-13_P204.md`). The monitors earned their
evidence trail: the P182 pattern (`gst.threshold_snapshot` + the
same-day upsert + the unregistered-only monthly beat over the SECURITY
DEFINER lister) now records the P203 class monitors' figures alongside
the domestic reads — ADDITIVELY, with zero drift for every existing
reader.

### 1. The snapshot's regime evidence (schema rung v1.2.61, ADD COLUMN ONLY ×5)

```bash
# the monthly evidence row — POST records (idempotent same-day),
# the body now carries the class evidence for the org's own regime
curl -s -X POST "$BASE/api/v1/$ORG/gst/turnover-snapshots/" \
  -H "Authorization: Bearer $TOKEN"
# … "snapshot": { … "registration_regime": "RC",
#     "rc_imported_services_value": "1200000.0000",
#     "ovr_b2c_remote_value": "0.0000",
#     "ovr_global_turnover_declared": null,
#     "regime_alert_level": "CRITICAL", … }

# the turnover-status read carries the same five keys on latest_snapshot
curl -s "$BASE/api/v1/$ORG/gst/turnover-status/" \
  -H "Authorization: Bearer $TOKEN"
# … "latest_snapshot": { … the five regime keys … }
```

The five keys: `registration_regime` (the org's word at snapshot —
NONE / DOMESTIC / RC / OVR), `rc_imported_services_value` (the RC
monitor's completed-CY imported-services + LVG read — 0 when the org
is not RC), `ovr_b2c_remote_value` (the OVR monitor's trailing-12-month
B2C slice — 0 when the org is not OVR), `ovr_global_turnover_declared`
(the operator's own declaration — NULL when none: the platform never
computes the number it cannot see), `regime_alert_level` (the class
monitor's ladder word — NONE / WATCH / WARNING / CRITICAL, 'NONE' when
no class monitor runs).

The zero-drift contract: the EXISTING columns keep their domestic
meaning for EVERY org — the domestic registration question stays live
for RC/OVR orgs too (an RC org exceeding S$1M LOCAL taxable turnover
still must ordinarily register), and the existing `alert_level` keeps
the DOMESTIC monitor's word. A NONE org's snapshot row answers all
five keys at their defaults ('NONE' / 0 / 0 / null / 'NONE').

### 2. The quote→invoice conversion carries the quote's class

```bash
curl -s -X POST "$BASE/api/v1/$ORG/invoicing/quotes/convert/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"quote_id": "…"}'
# 200 — the created invoice's supply_class REFLECTS the quote's
#       (a REMOTE_SERVICE quote converts to a REMOTE_SERVICE invoice;
#        a STANDARD quote converts as the ordinary supply — the default
#        every pre-rung quote already answered)
```

The integrity carry: previously the conversion create passed NO class
and a REMOTE_SERVICE quote silently became a STANDARD invoice — the
OVR B2C read missed the correction's twin. The conversion now threads
the quote's own word (the same doctrine as the credit-note's
same-contact rule — the corrected/converted supply stays assessable).

### 3. The web supply-class surfaces (client-side)

The invoice form (invoice + quote share the component) gains a
label-associated select over the SALES-side words only
(`STANDARD` / `REMOTE_SERVICE` / `LVG` — the imported words stay the
purchase-side API's own channel, documented above in the P203
Addendum §2). The credit-note create INHERITS the original's class (a
REMOTE_SERVICE original's correction carries REMOTE_SERVICE, so the
monitor's CREDIT_NOTE sign nets the B2C slice down); a legacy original
with no class falls back STANDARD. No API change — the create contract
has accepted `supply_class` since 3.99.10.

## P203 Addendum — the RC/OVR regime wave (the ADR-P202 execution contract: the registration-regime vocabulary, the supply-class vocabulary, the regime-aware turnover-status dispatch, the two declaration policy keys)

The design contract: `docs/ADR-P202-RC-OVR-regime.md` — the RC and OVR
regimes are SEPARATE registration classes on the organisation, never
flavours of the domestic S$1M registration the P182 monitor assesses.
The statutory basis is cited-then-coded (never invented): IRAS e-Tax
Guide *GST: Reverse Charge* (10th ed.) §10.1.1 — the imported services
and LVG within the scope of reverse charge exceed **S$1M in a
12-month period** (the retrospective basis sums the calendar year 1
Jan - 31 Dec; the prospective basis is the operator's own expectation
§10.1.1(b)); the OVR remote-services guide §2.1 — the supplier
belonging outside Singapore registers when its **global turnover
exceeds S$1M** AND its **B2C supplies of remote services/LVG to
customers belonging in Singapore exceed S$100K** (B2C is §3.2
verbatim: "a non-GST registered customer, which includes non-GST
registered individuals and businesses").

### 1. The registration-regime vocabulary (schema rung v1.2.60, ADD COLUMN ONLY x2)

```bash
# the settings PATCH carries the class (a ChoiceField over the four
# words; the regime is GST-CRITICAL — the PATCH demands a fresh
# step-up window, scope "gst_settings", exactly like gst_registered)
curl -s -X PATCH "$BASE/api/v1/$ORG/settings/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"gst_registration_regime": "RC"}'
# 200 — the org detail now discloses gst_registration_regime
# 400 — a fifth word answers the ChoiceField error (never the DB's
#       IntegrityError 500)

# the org detail reads the class back
curl -s "$BASE/api/v1/$ORG/" -H "Authorization: Bearer $TOKEN"
# … "gst_registration_regime": "RC" …
```

The four words: `NONE` (the default — today's posture, the domestic
S$1M question), `DOMESTIC` (the explicit domestic class), `RC` (the
imported-services reverse-charge regime), `OVR` (the overseas vendor
B2C regime). An organisation holds AT MOST ONE class in this first
cut (the ADR's own YAGNI rider — the multi-regime tail is registered
forward).

### 2. The supply-class vocabulary on the document

```bash
curl -s -X POST "$BASE/api/v1/$ORG/documents/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"document_type": "PURCHASE_INVOICE", "contact_id": "…",
       "issue_date": "2026-06-15", "lines": […],
       "supply_class": "IMPORTED_SERVICE"}'
# 201 — the document detail carries supply_class
# omitting supply_class keeps the default "STANDARD" (byte-identical
# to the pre-P203 create — additive, non-breaking)
```

The five words: `STANDARD` (the ordinary supply), `IMPORTED_SERVICE`
+ `IMPORTED_LVG` (the purchase-side RC assessable — the imported
document class whose counterparty carries NO SG GST registration),
`REMOTE_SERVICE` + `LVG` (the sales-side OVR B2C slice — the supplies
to the §3.2 non-GST-registered SG-customer). A sixth word answers the
ChoiceField error.

### 3. The regime-aware turnover-status dispatch

```bash
curl -s "$BASE/api/v1/$ORG/gst/turnover-status/" \
  -H "Authorization: Bearer $TOKEN"
# NONE/DOMESTIC: today's domestic body + the ONE new key
#   "registration_regime": "NONE"  (additive-first — every existing
#   key holds unchanged)
# RC: the class body — imported_services_cy, imported_services_rolling_12m,
#   threshold "1000000", retrospective_pct/rolling_pct/prospective_pct,
#   declared_forecast, alert_level (the P182 four-level vocabulary)
# OVR: the class body — b2c_remote_lvg_12m, declared_global_turnover,
#   threshold "100000", global_threshold "1000000", b2c_pct, global_pct,
#   alert_level
```

The RC ladder: CRITICAL at the calendar-year imported-services value
strictly > S$1M (§10.1.1(a)); WARNING at the declared forecast
strictly > S$1M within its effective window (§10.1.1(b)); WATCH at
the 80% band (the rolling run-rate or the forecast); NONE otherwise.
The OVR ladder is CONJUNCTIVE: CRITICAL only when the computed
trailing-12-month B2C slice strictly > S$100K AND the DECLARED global
turnover strictly > S$1M — the platform never invents the global
figure it cannot see (the refusal-to-invent doctrine); the undeclared
slice crossing stays WATCH.

### 4. The two declaration policy keys (the P182 forecast shape verbatim)

```bash
# the RC prospective declaration (the §10.1.1(b) imported-services
# expectation)
curl -s -X PUT "$BASE/api/v1/$ORG/settings/policies/rc_imported_services_forecast/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"forecast_12m_amount": "1500000.00",
       "basis": "signed supplier contracts for 2027 dated 2026-11-30",
       "effective_from": "2026-12-01", "effective_to": "2027-11-30"}'

# the OVR global-turnover declaration (the §2.1 first condition's
# number — the one the platform can never see)
curl -s -X PUT "$BASE/api/v1/$ORG/settings/policies/ovr_global_turnover_declared/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"global_turnover_12m": "2000000.00",
       "basis": "audited global management accounts FY2026",
       "effective_from": "2026-01-01", "effective_to": "2026-12-31"}'
```

Both ride the FORECAST_KEY validator verbatim: the amount is money,
the evidence basis is REQUIRED (8-200 chars — the platform never
invents the expectation), the window is ordered and at most 366 days.
An unknown word still answers the typed `unknown_policy_key`; the
known-keys list now names the five registered keys.

### 5. The F5 box mapping (the ADR's implementation-time gate — VERIFIED, cited)

The RC self-accounting's F5 render (IRAS e-Tax Guide *GST: Reverse
Charge*, 10th ed., §11.1.1): the imported-services/LVG value renders
in **Box 1, Box 5 and Box 14**; the self-accounted output tax in
**Box 6**; the claimable input tax in **Box 7**; the unpaid-invoice
recovery adjustments in **Box 7 + Box 11** (§11.2). The F5 compute
ALREADY renders `is_reverse_charge` rows in exactly this shape
(P95/A02) — the regime only changes WHAT feeds the boxes (the
operator's tax codes + the supply-class flags), never the boxes'
arithmetic.

## P198 Addendum — the probe-ladder wave (the passkey arm's `webauthn_required` probe joins the 5-strike ladder + the reports page's web-side pagination adoption)

### 1. The charged probe (P194's own registered M-2 twin — the honest throttle on the passkey arm)

The standing row P194 forward-registered: "the `webauthn_required`
login-gate oracle (the M-2 twin on the passkey arm)". The P194 answer
charged the TOTP arm's no-code probe with the device-scoped 5-strike
ladder (the `mfa_required` probe + the wrong codes share
`DEVICE_LOCKOUT_THRESHOLD = 5`; a success resets the window); the
passkey branch raised with NO charge. P198 mirrors the same doctrine
on the passkey arm — schema rung **v1.2.57 ADD COLUMN ONLY**
(`core.webauthn_credential` gains `failed_attempts` / `locked_until` /
`lock_count` — the v1.2.54 `totp_device` columns verbatim; the census
HOLDS at 42/141).

**The API contract:**

- `POST /auth/login/` with a CORRECT password on a passkey-holding
  (TOTP-less) account STILL answers the typed 401 `webauthn_required`
  — the response is byte-identical for the unlocked set — but every
  such no-ceremony probe now CHARGES the user's WHOLE live credential
  set (one probe budget regardless of the registered-device count,
  the single-budget mirror of the one-TOTP-device arm).
- The 5th probe LOCKS the set: `failed_attempts` consumes, the
  cumulative `lock_count` increments, and the window escalates off
  the ladder — lock #1 15 minutes, #2 60 minutes, #3+ 24 hours (the
  shared `mfa_service` constants — a future window change moves both
  factor arms together).
- While NO unlocked live credential remains, the password login
  answers the NEW typed 401 **`webauthn_locked`** carrying the
  minutes:

```bash
curl -s -X POST "$BASE/api/v1/auth/login/" -H "Content-Type: application/json" \
  -d '{"email": "…", "password": "…"}'
# 401 {"error": {"code": "webauthn_locked",
#      "message": "Passkey sign-in is locked. Try again in 14 minutes."}}
#      — at the cap rung (lock_count >= 10) the copy names the honest
#      WAIT remedy: "… try again in ≈ N minutes (the wait is the
#      remedy on this factor; a passkey-only account carries no
#      recovery codes)." — NEVER a recovery-code hatch: the recovery
#      codes are the TOTP enrolment's own rows; a passkey-only user
#      has none (the honest difference from mfa_locked's copy).
```

- The assertion finish (`POST /auth/webauthn/assertion/finish/`) gates
  the PRESENTED locked credential the same way (the
  `verify_login_code` mirror): a locked passkey answers the typed
  400 `webauthn_locked` BEFORE the challenge is consumed. **An
  unlocked SIBLING credential still finishes** — the multi-device
  recovery path: a locked first device never blocks the second
  device's ceremony (the probe answers `webauthn_required` while any
  unlocked sibling exists, and the browser picks the credential it
  holds).
- A SUCCESSFUL assertion resets the user's whole live set's ladder
  (`failed_attempts` + `locked_until` + `lock_count` all clear — the
  legitimate holder is back; the two-request login never feels the
  charge it paid at the password form).
- The **account lockout counter stays untouched** (the password was
  right — `failed_login_attempts` never moves; the standing doctrine
  since P194/M-2).
- The lock evidence rides the standing `MFA_DEVICE_LOCKED` audit
  word (the auth-shape vocabulary row, v1.2.54). P211/F-09: the lock
  ALSO queues the out-of-band notification email (`MFA_DEVICE_LOCKED`
  outbox kind — the unlock window's minutes and the recovery-code
  escape in the body; the MFA disable and the recovery-code use carry
  their own notices, the latter with the "N codes left" count).

**The honest posture note (the M-2 wording, mirrored):**
`webauthn_required` after a correct password CONFIRMS the password
validity — the challenge-after-password shape is the intended
two-request UX (NIST 800-63B accepts it), and the passkey factor then
bounds the attacker. P198's charge makes the PROBE BUDGET finite: 5
confirmations per window, the window escalating — the same rate
budget the TOTP arm has carried since P194.

### 2. The reports page's web-side pagination (L-02-r2's consumer half — client-side only)

The P196 envelope contract is UNCHANGED (`GET /{org_id}/gst/returns/`
with `?limit=N&offset=M` answers `{results, count, next, previous}`).
The WEB reports page now consumes it: the GST F5 tab's returns table
renders 20 rows per page with the shared pager ("Showing x–y of z",
the boundary-disabled Previous/Next). No API call shapes change for
CLI clients; a year change restarts the paging at the first page.

## P197 Addendum — the outbox wave (the generic email outbox + the verified-email gates)

### 1. The verified-email login gate (report 1's L-1-r1's full closure — the state-blind 401)

The login ceremony now refuses an UNVERIFIED account. The refusal is
STATE-BLIND (the M-04/P142 doctrine): a CORRECT password on an
unverified account answers the SAME generic 401 a WRONG password
answers — never a typed refusal (a typed `email_verification_required`
at login would re-open the register→login chain enumeration oracle
P196 documented as residual; the oracle dies HERE):

```bash
# a fresh account (registered 30 seconds ago, link unclicked) + the
# CORRECT password — byte-identical to the wrong-password answer
curl -s -X POST "$BASE/api/v1/auth/login/" -H "Content-Type: application/json" \
  -d '{"email": "fresh@example.com", "password": "the-exact-password-just-chosen"}'
# 401 {"error": {"code": "invalid_credentials", "message": "…"}} — the SAME
#      body a taken address answers; the lockout counter is NOT touched
#      (the password was right), and the verification email re-mints
#      calmly (at most once per 15 minutes — a login flood can never
#      become an email flood)

# after the emailed link is confirmed — the P101 single-use confirm
curl -s -X POST "$BASE/api/v1/auth/verify-email/confirm/" -H "Content-Type: application/json" \
  -d '{"token": "<the emailed single-use token>"}'
# 200 — the SAME login above now answers the full P194 envelope
```

The register's response copy names the step (the calm body is
unchanged in shape): `201 {"message": "Registration received. If this
address is new, an account is ready — verify the link we emailed you,
then sign in."}`. The ceremony is register → the emailed link → sign
in; the web auth-provider RETIRED the register→auto-login chain (an
auto-login now always 401s by design — the honest post-register state
is the "check your email" screen).

### 2. The typed refresh re-check (NO blacklist)

An unverified user's refresh answers the TYPED 401
`email_verification_required` (the refresh token identifies the
caller — no enumeration surface, so the typed shape is safe here,
unlike the state-blind login gate). The presented token is NOT
blacklisted — the unverified token is PREMATURE, not compromised (the
M-05 blacklist is the retire-password doctrine); after the verify
confirm the SAME refresh token rotates again:

```bash
curl -s -X POST "$BASE/api/v1/auth/refresh/" -H "Content-Type: application/json" \
  -d '{"refresh": "<an-unverified-account-token>"}'
# 401 {"error": {"code": "email_verification_required", "message": "…"}}
# — the token itself stays live; the verify confirm restores rotation
```

The WebAuthn login/passwordless FINISHES gate the same state-blind
way (the refusal fires after the assertion proof; the begin endpoints
stay byte-identical — the M-04 state-blind set already covered the
unverified state).

### 3. The org-creation gate (the P154 shape — typed, the caller is authenticated)

`POST /api/v1/organisations/` refuses an unverified creator with the
typed 400 BEFORE any seed — no org, no chart of accounts, no fiscal
year, no membership, nothing partial:

```bash
curl -s -X POST "$BASE/api/v1/organisations/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"name": "Acme Pte Ltd", "uen": "53012345A"}'
# 400 {"error": {"code": "email_not_verified",
#        "message": "Your email address is not verified yet. Verify the
#                    link we emailed you, then create your organisation."}}
# — a verified creator's POST is unchanged (org + seeds + role)
```

**P206 (audit 2026-12-13 report 1's F-03) — the blank-UEN normalisation.**
A `POST /organisations/` (or the org PATCH) with a BLANK `uen` (empty
string or whitespace) stores NULL — PostgreSQL's UNIQUE treats NULLs as
distinct, so a SECOND UEN-less organisation registers cleanly (the
pre-P206 shape stored the empty STRING, which collided on the UNIQUE
constraint and read the twice-false "An organisation with this UEN
already exists" message for a caller who filed no UEN at all). A REAL
duplicate UEN still refuses (P237: with the NEUTRAL copy — "This UEN
cannot be registered here — verified entity ownership is required";
the pre-P237 "already exists" message was an existence oracle); a
UEN-carrying org is byte-identical.

### 4. The generic email outbox + the dispatcher command (the operational seam)

Every outbound email (verification, password reset, invitation, breach
alert, filing reminder, invoice) now lands a durable TRANSPORT row —
`core.email_outbox` (schema rung v1.2.56; the P186
`gst.reminder_delivery` dedup triple stays the reminder flow's own
BUSINESS evidence). The send sites queue + dispatch best-effort (a
send failure NEVER fails the business request); the sweep is the
management command (the P185 `mfa_reseal_devices` precedent —
dry-run by default):

```bash
cd apps/backend
.venv/bin/python manage.py dispatch_email_outbox
# [email-outbox] dry-run: 3 PENDING row(s) in this namespace set —
#                      pass --commit to dispatch
.venv/bin/python manage.py dispatch_email_outbox --commit --batch-size 100
# claims PENDING + expired-lease rows (15-min lease, retry cap 3 →
# terminal FAILED), sends via EMAIL_BACKEND, stamps sent_at; two
# concurrent sweeps cannot double-claim (FOR UPDATE SKIP LOCKED)
```

The transport is UNCHANGED in dev (Django's console backend — the
token channel for tests/e2e keeps working byte-identically). NO new
env knobs; a production SMTP/SES swap rides the standing
`EMAIL_BACKEND` setting, and the sweep wires to cron/beat on the host.

## P196 Addendum — the 2026-12-12 audit pair's listing/UX wave

### 1. The paginated returns list (report 2's L-02-r2 COMPLETED)

`GET /api/v1/{org_id}/gst/returns/` joins the P24/BE-M1 additive pagination
contract (the contacts/documents/payments/bank-transactions doctrine):

```bash
# the back-compat shape — no `limit` — stays byte-identical
curl -s "$BASE/api/v1/$ORG/gst/returns/" -H "Authorization: Bearer $TOKEN"
# 200 {"results": [ …every row, newest period_start first… ], "count": N}

# the paginated shape — count is the SQL TOTAL, next/previous the page URLs
curl -s "$BASE/api/v1/$ORG/gst/returns/?limit=2&offset=2&status=DRAFT" \
  -H "Authorization: Bearer $TOKEN"
# 200 {"results": [ …the 2-row page… ], "count": <the DRAFt TOTAL>,
#      "next": "…/gst/returns/?limit=2&offset=4&status=DRAFT", "previous": "…offset=0…"}
```

The order is the deterministic total order `-period_start, id` (the `id`
tiebreak — Postgres tie order is unstable across executions, and a page
boundary must never skip or duplicate a row). Garbage `limit`/`offset`
ride the standing typed 400s (`limit` ∈ [1, 1000]; `offset` requires
`limit`); the caller's `status`/`year` filters survive in the page URLs
(paging within a filtered set never widens it). The request is
SQL-bounded (the P28 pushdown family's fifth surface).

### 2. The calm, enumeration-blind register (report 1's L-1-r1 COMPLETED)

`POST /api/v1/auth/register/` answers the SAME body for every
well-formed request:

```bash
curl -s -X POST "$BASE/api/v1/auth/register/" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.sg", "password": "…", "full_name": "…"}'
# 201 {"message": "Registration received. If this address is new, an
#      account is ready — sign in to continue."}
```

A fresh address creates the account behind that body (unverified — the
P101 verification email still mints calmly); an already-registered
address answers the SAME 201 and NOTHING happens (no account, no
mutation, no delivery — the enumeration oracle is dead). **No tokens are
minted at register** — the response carries no `user`, no `tokens`, no
session cookie (the pre-P196 envelope answered only for a fresh address,
which was itself the oracle). The ceremony is register → login:

> **P210/X-5 annotation (the external API authorization audit's finding
> 5 — the trap its own first harness run fell into): the login below
> answers 401 `invalid_credentials` for a FRESH account until the
> emailed verification link is confirmed.** The P197 verified-email gate
> (§1 of the P197 Addendum, which supersedes this example's original
> register→login→200 walk) makes the fresh-account login STATE-BLIND —
> the CORRECT password on an unverified account answers the same generic
> 401 a WRONG password answers, and the lockout counter is NOT touched.
> The ceremony is register → **the emailed link confirm** → login; the
> `# 200` envelope below is the response AFTER the verification step
> (`POST /api/v1/auth/verify-email/confirm/` with the single-use
> token). Scripted harnesses MUST insert the confirm between register
> and login or every fresh-account probe will read as "wrong password /
> account lost".

```bash
curl -s -X POST "$BASE/api/v1/auth/login/" \
  -H "Content-Type: application/json" -H "X-LedgerSG-API-Client: v1" \
  -d '{"email": "user@example.sg", "password": "…"}'
# 200 {user, tokens: {access, refresh, access_expires}} — the mint ceremony
```

The web's own ceremony completes the same way (register → the automatic
login with the credentials just chosen — the user-visible journey is
unchanged). The honest residual, documented: a register→login chain still
distinguishes free addresses (the login succeeds) from taken ones —
inherent without a verified-email gate, bounded by the register rate
limit (5/hour/IP) and the account-creation trail every free-address probe
leaves behind. The full closure — verified email before org
creation/login usability — is forward-registered with the outbox wave.

### 3. The tax-code LIST row truth (report 1's L-3-r1 COMPLETED)

`GET /{org_id}/gst/tax-codes/` rows gain the ADDITIVE keys **`is_current`**
(true when the row's window covers TODAY — regardless of any
`effective_on` filter; a 2023 row returned by an as-of list honestly reads
false) and **`effective_to`** (the window's other bound, `null` for
open-ended rows). The default list keeps the full rate history per code
(newest `effective_from` first, the P14/M-10 band-dedup); `?effective_on=`
stays the picker's as-of affordance (one thing, one name — the audit's
`?as_of=` is already shipped as `effective_on`).

### 4. The format-only UEN disclosure (report 1's L-7-r1 COMPLETED)

ACRA publishes no checksum algorithm for the UEN's check letter, so
format validation can never verify it — the posture is minuted (P16) and
now DISCLOSED at every surface: the org-creation/PATCH refusal copy names
the scope ("Format validation only — the check letter is not verified
against official records"), and the web org-creation helper says the
same beside the field. The audit's own arbitrary-check-letter examples
(`202412345K`, `M90012345X`) remain ACCEPTED — pinned by test so no
future wave tightens into an invented checksum.

### 5. The F8-segment re-derivation (the P195-registered edge COMPLETED)

The F8's segment follows the FILED record: when an F5 whose `period_end`
falls inside a live (DRAFT/COMPUTED/REVIEWED) F8's window is FILED after
the F8's creation, the F8's `period_start` re-derives to the day after
that F5's period end, in the same transaction, under the F8's row lock
(a REVIEWED F8 re-enters COMPUTED with the reviewer stamps cleared —
re-review before filing; the notes land the timestamped evidence line;
FILED/AMENDED F8s are never touched). The degenerate tail (the F5 ends
ON the deregistration date) reuses the F5's own `period_start` — the
creation clamp mirrored.

## P195 Addendum — the 2026-12-12 audit pair's F8 statutory wave

### 1. The acquired-as-going-concern class in the $10,000 test (report 2's H-06 COMPLETED — schema rung v1.2.55)

`POST /api/v1/{org_id}/gst/returns/{return_id}/retained-assets/` gains the
optional body field **`acquired_as_going_concern`** (boolean, default
`false`): TRUE when the asset was obtained as part of the business assets
transferred to the registrant as a going concern from a GST-registered
person. The $10,000 retained-asset output-tax test now scopes to the
**CONJUNCT class** — `input_tax_claimed OR acquired_as_going_concern`
(IRAS "Cancelling GST Registration": "assets on which input tax has been
claimed; and any assets which were obtained by you as part of the
business assets transferred to you as a going concern"). The never-claimed,
never-acquired rows stay on the schedule but outside the test. The
declared-total cross-check (`retained_asset_total_mismatch`) compares
against the CONJUNCT sum, and the declaration JSONB gains the additive
`threshold_class_sum` key beside `claimed_class_sum`. The MES/A3PL
deemed-claimed representation rides `input_tax_claimed` itself (unchanged).

### 2. The bounded final segment + the outstanding-returns refusal + the calendar-month due date (report 2's M-07 COMPLETED)

The F8's creation (`create_f8_final`) derives its period from the last
**FILED/AMENDED** F5 bounded by the deregistration date — a future-dated
DRAFT can no longer move the final segment past the registration's end.
Creation now answers the typed **`outstanding_returns_unfiled`** refusal
when unfiled F5s (DRAFT/COMPUTED/REVIEWED whose `period_end <=` the
deregistration date) remain — file them first (the IRAS order: "File all
outstanding GST returns"); the segment then derives from the newly-FILED
boundary. The SAME refusal fires at **`POST /gst/returns/{id}/file/`** on
an F8 while outstanding returns remain (the finalization gate; an F5's own
filing is untouched). The F8's `filing_due_date` is now **one calendar
month after the period end, the day preserved, month-length clamped** (a
period ending 14 Nov is due 14 Dec; 31 Jan → 28 Feb) — the IRAS rule
"within one month from the end of the prescribed accounting period
stated on the return"; the disclosure block's `application_window` copy
already said "1 month after the period" and now holds.

### 3. The review invalidation on schedule/declaration mutation (report 2's M-10 COMPLETED)

The three F8 evidence surfaces (`retained-assets/` POST + DELETE,
`declare-final/`) remain available on a REVIEWED F8 — but every mutation
now **returns the row to COMPUTED and clears `reviewed_at`/`reviewed_by_id`**
(the P158 precedent: the review stamps die with the status they certify).
Re-review before filing (`POST /gst/returns/{id}/review/` re-opens); the
segregation-of-duties and override gates re-engage on the fresh stamps.
The FILED/AMENDED F8 stays immutable (unchanged).

### 4. The box1_box6_routed checklist truth (report 2's L-01-r2 COMPLETED)

The `final_return_checklist`'s `box1_box6_routed` item now reads `done: true`
only when **BOTH** Box 1 and Box 6 carry figures on the FILED record; a
Box-1-only shape names Box 6 as the missing figure (the output tax is
unrecorded — the pre-fix item claimed complete). The detail carries the
reconciliation observation: the filed figures beside the 9% standard-rate
computation, with the override-reason trail named for divergent
(mixed-rate) histories. `never_blocks_filing` is unchanged — the checklist
stays the operator's pre-flight view.

## P194 Addendum — the 2026-12-12 audit pair's auth/session wave

### 1. The header-gated refresh-body split (report 2's H-05 COMPLETED — the wave's head)

**P196 in-step re-aim:** the register site RETIRED from this mint set —
the calm, enumeration-blind register (see the P196 addendum §2) answers
a uniform 201 `{message}` with NO tokens in either channel; the mint
surfaces are now THREE (login, refresh, the webauthn login finish).

The token-minting surfaces (`POST /auth/login/`,
`POST /auth/refresh/`, the webauthn login finish) render their JSON
envelope by CHANNEL:

* **the browser envelope** (no special header) carries `tokens: {access,
  access_expires}` ONLY — the refresh secret never renders in a
  browser-readable body; the refresh channel is the HttpOnly cookie;
* **the API-client envelope** — the request carries
  `X-LedgerSG-API-Client: v1` — keeps the full
  `tokens: {access, refresh, access_expires}` (the CLI/script contract:
  add the header on every token-minting or body-refresh curl).

```bash
curl -s -X POST "$BASE/api/v1/auth/login/" \
  -H "Content-Type: application/json" \
  -H "X-LedgerSG-API-Client: v1" \
  -d '{"email": "user@example.sg", "password": "…"}'
# 200 {"tokens": {"access": "…", "refresh": "…", "access_expires": …},
#      "user": {…}}      ← the API-client shape (add the header)

curl -s -X POST "$BASE/api/v1/auth/login/" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.sg", "password": "…"}'
# 200 {"tokens": {"access": "…", "access_expires": …}, "user": {…}}
#     ^ no `refresh` key — the browser shape; the cookie channel serves rotation
```

The INPUT contract moves with it: `POST /auth/refresh/` and
`POST /auth/logout/` honour the body `refresh` field ONLY for the same
`X-LedgerSG-API-Client: v1` header — a browser is the cookie channel by
contract (a header-less body refresh falls to the cookie; with no cookie
it answers the standing 401 "no refresh token").

### 2. The forced-reset re-check at refresh (report 2's M-05 COMPLETED)

A user flagged `password_reset_required` mid-session: the login path
already refused them; the refresh path used to keep rotating the
pre-flag session anyway. The refresh now re-checks the flag — the
presented token is BLACKLISTED and the typed 401 `password_reset_required`
answers (never the successor). The already-minted short access token
lives out its minutes; the lineage dies at the next refresh.

### 3. The passwordless begin answers account-state-blind (report 2's M-04 COMPLETED)

`POST /auth/webauthn/passwordless/begin/` no longer discloses account
state: a locked, reset-flagged, inactive, passkey-less or unknown email
answers the SAME shape as a valid one (the live challenge + allow-list
for a live passkey; the synthesized decoy otherwise). The lockout and
forced-reset gates fire at the ASSERTION FINISH — after the passkey
proof identifies the caller (`account_locked` / `password_reset_required`
on the typed 400 family).

### 4. Malformed WebAuthn payloads never 500 (report 2's M-09 COMPLETED)

The assertion finish's authenticatorData pre-read is guarded: invalid
base64, empty/undersized (< 37 bytes) or oversized (> 64 KB) payloads
answer the typed 400 `webauthn_verification_failed` — the same code the
library's own failure path uses (one code for the whole malformed-input
family, never a 500).

### 5. The step-up scope census — five new gates (report 2's M-08 COMPLETED)

The per-operation step-up family grows the central scope registry
(`require_step_up` validates membership — an unregistered scope is a
fail-closed internal error, drift cannot silently ungat). The NEW
gated surfaces, each answering the typed 403 `mfa_step_up_required`
with its own `details.scope`:

| Surface | scope |
| --- | --- |
| the passkey removal (`DELETE /auth/webauthn/credentials/{id}/`) — now the TOTP disarm's own parity | `passkey_removal` |
| the organisation deactivation (`DELETE /api/v1/{org_id}/`) | `org_deactivation` |
| the GST registration toggle (post/delete) | `gst_registration` |
| the GST-critical settings subset (PATCH touching `gst_registered`, `gst_reg_number`, `gst_reg_date`, `gst_scheme`, `gst_filing_frequency`) | `gst_settings` |
| the bank-account PATCH | `bank_details` |

The standing five (filing / payments / gst_payment / exports / role_grants
/ mfa_deactivate) are unchanged; a profile-only settings PATCH stays
ungated. The P150 tier doctrine binds every gate: factor-less
UNPRIVILEGED actors pass; a PRIVILEGED factor-less actor inside the
14-day bootstrap window passes; past it the enrolment refusal answers.

### 6. The TOTP escalating lock ladder (report 1's M-3 COMPLETED; schema rung v1.2.54 ADD COLUMN ONLY)

The wrong-code lock no longer self-clears into a fresh 5-strike window
every 15 minutes: the cumulative `lock_count` escalates the window —
lock #1 15 minutes, #2 60 minutes, #3+ the 24-hour cap; at
`lock_count ≥ 10` the typed `mfa_locked` answer carries the
recovery-code remedy copy (the escape hatch — a recovery code (or a
valid code) resets the whole ladder). Each lock emits the
`MFA_DEVICE_LOCKED` audit row. The `mfa_required` no-code response joins
the same device-scoped counter (report 1's M-2 — the honest posture in
the P136 addendum above: repeated correct-password-no-code probes arm
the identical ladder).

## P193 Addendum — the 2026-12-12 audit pair's statutory wave

### 1. The F5 period-overlap trio (report 1's H-1 + report 2's H-02)

IRAS assigns ONE accounting-period pattern per registrant. The pre-P193 service guarded only the
exact `(org, return_type, period_start, period_end)` tuple, so an org could hold overlapping F5
windows and re-declare the same supplies (report 2's live proof: a quarterly F5 accepted over a
FILED January monthly, recomputing the same S$750).

**`POST /api/v1/{org_id}/gst/returns/` — the frequency binding.** The org's own
`gst_filing_frequency` is THE pattern. A request body whose `filing_frequency` conflicts with it
answers the typed 400:

```json
{"error": {"code": "filing_frequency_conflict",
           "message": "The organisation's own GST filing frequency is 'monthly' — IRAS assigns one accounting-period pattern per registrant; a 'QUARTERLY' calendar cannot be mixed with it.",
           "details": {"org_filing_frequency": "monthly", "requested_frequency": "QUARTERLY"}}}
```

A body matching the org's pattern behaves exactly as before (the echo-check contract). `start_date`
stays operator-owned.

**`POST /api/v1/{org_id}/gst/returns/` — the overlap refusal.** A create whose derived window
PARTIALLY overlaps an existing F5 of the org answers the typed 409:

```json
{"error": {"code": "overlapping_period",
           "message": "An F5 already covers 2026-11-15 to 2027-01-14 — the requested window 2027-01-01 to 2027-03-31 overlaps it. One accounting-period pattern per registrant: the same supplies can never be declared in two F5 returns.",
           "details": {"conflicting_return_id": "<uuid>", "conflicting_period_start": "2026-11-15",
                       "conflicting_period_end": "2027-01-14",
                       "requested_period_start": "2027-01-01", "requested_period_end": "2027-03-31"}}}
```

Exact-duplicate windows keep the P179 idempotent-skip contract (re-runs create nothing, refuse no
one). Boundary adjacency (a 30 Sep end + a 1 Oct start) is NOT overlap.

**`POST /api/v1/{org_id}/gst/returns/{id}/` (generate) and `.../file/` — the filed gates.** When
the return's window overlaps an already FILED/AMENDED F5 of the org, both seams refuse the typed
409 `overlapping_filed_period` (details: `filed_return_id`, `filed_period_start`,
`filed_period_end`, `filed_status`). F7s are EXEMPT by design — an amendment shares the amended
return's window; F8s are their own type. The DB trigger `gst.enforce_gst_period_overlap()`
(schema rung v1.2.53) is the direct-SQL backstop behind all three service gates.

### 2. The IGDS pair-gating (report 2's H-03)

A NON-IGDS organisation's F5 leaves the IGDS section blank — `box18_net_gst_copy` and
`box20_total_tax` stay 0 even under residual apportionment (the pre-P193 apportionment block
restored 18 = Box 8 unconditionally; the SQL twin had no IGDS predicate at all). An
IGDS-approved org keeps the P99/A11 derived pair: 18 = the FINAL Box 8 (post-apportionment),
20 = 18 + 19. The read-side `igds_section` disclosure (`not_applicable` for the general filer)
is unchanged.

### 3. Ghost IDs on write endpoints answer the typed 404 (report 1's M-1)

A well-formed but non-existent UUID on a write endpoint (documents approve/void, gst returns recompute/
file/review, payments, bank writes, journal reversal, …) now answers the SAME envelope as a
guarded 404 — never the bare 500 the pre-P193 handler produced:

```json
{"error": {"code": "not_found", "message": "Resource not found", "details": {}}}
```

The two serializer-guarded endpoints keep their designed typed refusals (`payment-allocate` and
`bank-tx-reconcile` answer a 400 "Payment not found in this organisation." at field validation).

### 4. `access_expires` reports the configured lifetime (report 1's L-5 / report 2's M-06)

`register`, `login` and the WebAuthn/passwordless login paths now report the token's OWN
lifetime: `tokens.access_expires ≈ now + SIMPLE_JWT['ACCESS_TOKEN_LIFETIME']` — identical to the
refresh path's shape. The pre-P193 mint paths hard-coded 15 minutes, so every non-base profile
(development's 60-minute override, any production tune) showed a lifetime the JWT never carried.

### 5. The FILED/AMENDED lateness evidence (report 1's M-4)

The return detail and list payloads gain the additive derived keys `filed_late` (bool) and
`days_late` (int) on FILED/AMENDED returns — derived from the stored `filed_at` vs
`filing_due_date` (0 for an on-time filing, an unfiled return, or a return with no due date;
an early filing clamps to 0). The standing `filing_late` (unfiled AND past due) contract is
UNCHANGED — the P160 banner keeps rendering until the return is filed, and from the filing on,
the lateness evidence is durable.

### 6. The remedy-text repair (report 1's L-4)

The never-computed file refusal and the stale-computation refusal now name the REAL generation
route — `POST /api/v1/{org_id}/gst/returns/{id}/` (add `?force=true` for the stale recompute).
The pre-P193 text advised the non-existent `/generate/` route.

### 7. Deployment surface — the health-detail gate (report 1's L-2)

`GET /api/v1/health/` unchanged by default (the full body with `audit_emit` + `breach_corpus`).
A deployment that sets `HEALTH_DETAIL_TOKEN` shrinks the PUBLIC body to
`{"status", "database", "version"}`; the detail blocks render only for the matching
`X-Health-Token` header (the in-network Docker probes send it). The knob is templated in
`apps/backend/.env.example`.

## P190 Addendum — the MFA-deactivate step-up gate (the seam family's newest member)

**The change (audit 1's AUD-08 COMPLETED — the classification minute in
`docs/REMEDIATION_PLAN_2026-12-11_P190.md` §1):** the MFA disarm joins the
five existing sensitive seams (filing / payments / gst_payment / exports /
role grants). The disable call is now a two-gate ceremony:

1. **The password re-auth** (unchanged — P145): a wrong password answers
   the typed `invalid_credentials` 400 and increments the lockout counter.
2. **The step-up window** (NEW — P190): a factor-holding caller must ALSO
   hold a fresh 5-minute window bound to the caller's session lineage.

```http
POST /api/v1/auth/mfa/deactivate/  {"password": "..."}   → 403 mfa_step_up_required
POST /api/v1/auth/mfa/step-up/     {"totp_code": "..."}  → 200 (the window opens)
POST /api/v1/auth/mfa/deactivate/  {"password": "..."}   → 200 (the disarm proceeds)
```

The refusal's `details` carry `{scope: "mfa_deactivate", ttl_seconds: 300,
factor: "totp"}` — the same envelope the other seams answer; the client
renders the ceremony on it. The window is bound to the token's `sid`
claim (the P149 doctrine): a stale window (>300s) or a wrong-lineage
window refuses the same typed 403 — the re-login mints a fresh lineage.
The CLI operator's recipe: step-up, then disable, both in the same token
session. **The privileged doctrine note:** the audit's "block disable for
privileged members unless another factor remains" is satisfied BY DESIGN —
the platform's MFA model is ONE factor per user, and the window itself is
the factor-possession proof for the one factor being disabled.

## P189 Addendum — the F8 retained-asset schedule (NEW endpoints + new response keys)

**The change (audit 2's M-08 COMPLETED — the classification minute in
`docs/REMEDIATION_PLAN_2026-12-11_P189.md` §1):** the F8 final return
gains the retained-asset schedule the disclosure only ever named. The
platform still never computes the output tax (the P111 disclosure
doctrine: the supply is a document the operator files via the existing
Box 1/6 override surface) — the schedule + the declarations are the
operator's own statutory inventory, captured as evidence.

### The P232 route (LSG9-M04 — the public creation)

`POST /api/v1/{org_id}/gst/returns/create-f8/` — the F8 final return's
**public creation**, the deregistration journey's own statutory step
(P232; the service seam was previously externally unreachable). An
**EMPTY request body**: the statutory segment derives from the org's
own filing record (the day after the last FILED F5's period end through
`gst_dereg_date`; the registration-start fallback when no F5 was ever
filed). The permission is `CanFileGST`; the step-up scope is
`gst_registration` (the org toggle's OWN ceremony — the deregistration
and the final return's creation share the one window). The typed
refusals: `gst_dereg_date` unset (set it via the settings PATCH first);
`outstanding_returns_unfiled` (file the outstanding F5s first); the
MFA-enabled actor without a fresh window answers the typed 403
`mfa_step_up_required`; **P233: `f8_degenerate_segment`** — the
derived segment is degenerate (a same-day registration
`gst_reg_date == gst_dereg_date`, or the last FILED F5 ending the day
before the deregistration date — a one-day final period is not a
prescribed accounting period; correct the dates or the last return's
period). **Idempotent** over the period: a second POST returns the
same F8 — and P233 extends the idempotence to the concurrent world
(a simultaneous double-POST answers 201 with the WINNER's row for
both, never a transient 500); **P234: `f8_create_refused`** — a
NON-unique integrity failure on the insert (a CHECK/NOT-NULL/FK
class, never the unique race) answers this typed refusal carrying
the constraint's own name, never a wrong 201. The response is the F8 detail serializer
(201).

### The NEW endpoints (CanFileGST; F8-only; DRAFT/REVIEWED only — a FILED F8 is immutable)

| Method | Path | Body | Purpose |
|---|---|---|---|
| POST | `/api/v1/{org_id}/gst/returns/{return_id}/retained-assets/` | `{description, open_market_value, input_tax_claimed, going_concern_transfer?, acquired_as_going_concern?, source_document_ref?}` | one retained-asset row (the OMV, the historical input-tax fact, the OUTGOING going-concern exception flag, the INCOMING acquired-as-going-concern class); the typed `retained_asset_duplicate` refusal on a repeat description |
| DELETE | `/api/v1/{org_id}/gst/returns/{return_id}/retained-assets/{asset_id}/` | — | remove one row (the typed 404 names the row) |
| POST | `/api/v1/{org_id}/gst/returns/{return_id}/declare-final/` | `{retained_assets_total_omv, retained_assets_none, going_concern_exception}` | the three explicit declarations; the cross-checks are typed refusals carrying both numbers (`retained_asset_total_mismatch`, `retained_assets_none_mismatch`, `going_concern_mismatch`, `return_filed_immutable`) |

### The NEW response keys (the F8 detail serializer)

- `retained_asset_schedule` — the rows (`id, description, open_market_value, input_tax_claimed, going_concern_transfer, acquired_as_going_concern, source_document_ref`);
- `final_return_checklist` — the five-row READ surface (`schedule_entered / total_declared / omv_threshold_tested / going_concern_declared / box1_box6_routed`, each `{item, done, detail}`) with `never_blocks_filing: true` — the checklist ROWS stay the operator's pre-flight read; **P232: the DECLARATION itself now gates the filing** (`file` on an undeclared F8 answers the typed 400 `retained_assets_undeclared`; a schedule mutation voids a standing declaration — re-declare before filing); P237 adds the EXACT-BOX gate — a declared F8 whose qualifying claimed-or-acquired OMV exceeds S$10,000 (no going-concern exception, no explicit-none) files only with Box 1 carrying at least the OMV and Box 6 at least the 9% output tax (cents): the typed 400 `retained_asset_boxes_incomplete` carries both numbers; over-statement stays fileable (the period's own supplies ride the same boxes);
- `final_return_disclosure` gains the declaration echo: `declared_total_omv`, `none_declared`, `going_concern_exception_declared`.

### The semantics the CLI operator must know

- The $10,000 output-tax test scopes to the **CLAIMED-OR-ACQUIRED
  class** — `input_tax_claimed OR acquired_as_going_concern`
  (IRAS "Cancelling GST Registration": "assets on which input tax
  has been claimed; and any assets which were obtained by you as
  part of the business assets transferred to you as a going concern")
  — the never-claimed, never-acquired rows stay on the schedule but
  outside the declared total (the "mixed input-tax histories" shape;
  the MES/A3PL deemed-claimed representation rides
  `input_tax_claimed` itself);
- The going-concern exception is **whole-business**: every schedule row
  must be transfer-flagged or the exception declaration is refused;
- The declared total must EQUAL the schedule's claimed-or-acquired
  (conjunct-class) sum —
  both numbers ride the typed refusal message; every mutation on a
  REVIEWED F8 returns the row to COMPUTED and clears the reviewer
  stamps (re-review before filing);
- The `omv_threshold_tested` checklist item names the basis (the
  declared total when present, else the schedule sum) and the routing
  (Box 1 for the value, Box 6 for the GST — the operator's own override
  at filing).

## P188 Addendum — the bounded corpus reader (NO API surface change)

**The change (audit 2's M-07 COMPLETED — the classification minute in
`docs/REMEDIATION_PLAN_2026-12-11_P188.md` §1):** the breach-corpus
screening reader is fully streaming — the login-path password/email
probes walk the corpus file line-by-line against the ONE digest (no
set is ever built; the P137-era mtime cache is retired with the set
it held). **The NEW knob `BREACH_CORPUS_MAX_BYTES`** (default 256 MiB,
0 = unbounded) is the resource ceiling: a corpus over it reads as
screening-OFF — the availability doctrine (never a boot gate, never a
login blocker) — with a loud `logger.error`. **The health payload is
UNCHANGED:** `GET /health/`'s `breach_corpus` block keeps the exact
P153 shape `{loaded: bool, corpus_entries: int}` — the gauge now
counts lines metadata-only (health traffic can never force a large
load), but the numbers are the same honest counts. **No endpoint
changes; no request or response contract moves.** CLI operators see
nothing new; the corpus files remain drop-in HIBP exports (no
sortedness precondition, no index format — malformed lines are
simply never hits).

## P187 Addendum — the ambient-rounding completion (NO API surface change)

**The change (audit 2's M-06 COMPLETED — the classification minute in
`docs/REMEDIATION_PLAN_2026-12-11_P187.md` §1):** the residual 60
production `.quantize(` sites across 10 files now carry
`rounding=ROUND_HALF_UP` explicitly — the serializers' presentation
surfaces, the partial-exemption report blocks, decimal_utils' own
arithmetic helpers, turnover_monitor's display blocks, and the
payment/aged/invoicing/invoice-line/tax-code seams. The exact-half
tie-break at every read boundary is now independent of the caller's
thread context: a raw 4dp storage figure of `1.005` presents as
`"1.01"` (HALF_UP, the house convention) where the pre-P187 bare
quantize could floor it to `"1.00"` under an ambient ROUND_HALF_EVEN
context — the audit's exact scenario.

**No endpoint changes; no serializer field changes; no request or
response contract moves; the stored 4dp figures are untouched.** The
ONLY observable move: a read surface handed a raw exact-half 4dp
figure (a figure the ordinary invoice-creation path rarely produces —
its bases are pre-rounded 2dp) now answers the HALF_UP presentation
the project's own convention prescribes. CLI operators see nothing
new; the new AST gate (`tests/invariants/test_quantize_rounding_p187.py`)
pins the class: every production quantize names its rounding mode.

## P186 Addendum — the filing-reminder delivery outbox (NO API surface change)

**The change (audit 2's M-05, the standing register's head — the
classification minute in `docs/REMEDIATION_PLAN_2026-12-11_P186.md`
§1):** the daily filing-due reminder sweep (the `gst-filing-reminder-sweep`
Celery beat task — an INTERNAL surface, no endpoint) becomes
idempotent through the durable delivery-evidence row
`gst.reminder_delivery`: every send is claimed against the row's
UNIQUE `(return_id, milestone_day, recipient_email)` triple (the
audit's own dedup key) — claim-first, send, then stamp `sent_at`. A
same-day re-run or a post-failure retry now DEDUPES what was already
delivered (the pre-P186 sweep re-sent every earlier success — the
audit's finding); the 15-minute claim lease recovers crashed workers;
a stamped row is never re-claimed. The task's return dict (the beat
log's own surface, never an API payload) gains the additive keys
`deduped` and `failed` beside the existing `orgs`/`reminded`.

**No endpoint changes; no serializer changes; no request/response
contract moves.** Schema rung v1.2.51 ADDITIVE-ONLY (the first new
table since P139 — the census 39/129/34 → 40/133/35); the
`REMINDER_SENT` audit vocabulary word and the `('gst',
'reminder_delivery')` emission whitelist pair are service-internal.
CLI operators see nothing new except the beat log's two additive
counters and the idempotent re-run semantics (re-firing the task is
now safe by design).

## P185 Addendum — the ceremony serialization + the reseal completion (NO API surface change)

**The change (audit 2's M-03 + M-02, the standing register's head — the
classification minute in `docs/REMEDIATION_PLAN_2026-12-11_P185.md` §1):**
every MFA/WebAuthn begin endpoint — `POST /auth/mfa/` (the TOTP enrollment
begin), `POST /auth/webauthn/register/begin/`, `POST
/auth/webauthn/login/begin/`, `POST /auth/webauthn/passwordless/begin/`
(the email-only passkey begin), `POST /auth/webauthn/assertion/begin/`
(the step-up begin) — now serialises its ceremony per user: the AppUser
row is taken FOR UPDATE inside ONE `transaction.atomic()` block FIRST
(the P146 per-device doctrine lifted to the user row), then the
supersede/mint runs inside the SAME block. The webauthn supersede now
consumes ALL unconsumed same-kind challenge rows (an
expired-but-unconsumed row is already dead — the TTL is its own
lifecycle; consuming it keeps the v1.2.50 partial-unique index's
predicate IMMUTABLE). Two parallel begins (the double-tab race) can no
longer interleave supersede/mint sequences around each other; the loser
answers the NEW typed refusal `webauthn_challenge_conflict` (409-class
shape inside the existing error envelope) or `mfa_enrolment_conflict`
on the TOTP side — never an uncontrolled IntegrityError 500, and never
a silently-dead first ceremony (the audit's own "uncontrolled failure"
note closed). **The response shapes are byte-identical** for the
single-ceremony case every client actually drives: the lock adds no
observable latency contract, no field moves, no status changes.

**The second leg (audit 2's M-02 — the reseal completion, an operator
surface, NOT an endpoint):** the NEW `python manage.py
mfa_reseal_devices` batch command completes the MFA key-rotation
lifecycle the §12.9 runbook documented as "re-seal lazily as users
re-verify" (a completion that never came for dormant users). Dry-run by
default (`--commit` writes; `--batch-size` / `--sleep` bound it;
resumable — each row's write is its own committed atomic unit;
verify-before-write; fail-closed accounting with zero secret logging).
No endpoint changes; no serializer changes; the E098 drift probe stays
the completion check.

## P184 Addendum — the MFA lifecycle audit criticality (NO API surface change)

**The change (audit 2's M-01, the standing register's head — the classification
minute in `docs/REMEDIATION_PLAN_2026-12-11_P184.md` §1):** the four MFA
lifecycle audit emissions — `MFA_ENABLED`, `MFA_DISABLED`,
`MFA_PASSKEY_ADDED`, `MFA_PASSKEY_REMOVED` — become fail-closed critical +
atomic (the P126 `AuditEventLog.emit` mechanism inside each lifecycle
method's `transaction.atomic()` block: a lifecycle change that cannot be
audited does not happen). The `LOGIN` / `MFA_STEP_UP` observability words
stay fail-open (the audit's own residual-availability arm, minuted).

**API impact: NONE.** The four lifecycle endpoints — `POST
/api/v1/auth/mfa/confirm/`, `POST /api/v1/auth/mfa/deactivate/`, `POST
/api/v1/auth/webauthn/register/finish/`, the passkey removal `DELETE
/api/v1/auth/webauthn/<credential_id>/` — keep byte-identical request and
response shapes on the happy path and the typed-refusal paths. The one
observable difference is the failure mode an operator would have to care
about: if the audit writer is degraded, a lifecycle call that WOULD have
silently succeeded now fails with an internal-error 500 (the request
transaction rolls back — the arming/disarm and its audit row commit
together or not at all). The remedy for that 500 is operational, not
client-side: restore the audit writer, then re-run the lifecycle call.

## P183 Addendum — the F5 Box-13 P&L basis (a REAL response-contract change on the F5 return-detail family + the disclosed reconciliation keys)

**The change (audit 2's H-03 + audit 1's AUD-06, the standing register's head,
ADR-P183-governed — `docs/ADR-P183-box13-pl-sourcing.md`):** the F5 return's Box 13
(REvenue) moves from the GST-mapped sales-document aggregation to the accounting
basis IRAS defines for it — the period's operating revenue per the books:

- **the statutory figure** — `box13_total_revenue` is now the GL journal read:
  journal lines posted to REVENUE-typed accounts (`coa.account_type.code =
  'REVENUE'` — the seeded 4000 Sales Revenue / 4100 Service Revenue / 4200 Other
  Operating Revenue / 4300 Discount Allowed family), netted `base_credit -
  base_debit` (the SGD base columns — the return is in SGD), the entry date within
  the F5 period window;
- **the IRAS exclusions ride the COA** — grants, disposal gains and interest (the
  type-7 OTHER_INCOME family) and receipts collected on behalf of others (the
  liability family) never feed it; journal-only revenue (manual journals crediting
  revenue accounts — accruals, year-end adjustments) IS included — the P&L truth
  the document-sum can never see;
- **the supply-side boxes (1–8, 14) are UNCHANGED** — one return, two statutes:
  the supply boxes keep the document-line basis (the tax-code routing, the
  tax-point window, the status filters); the negative-box rule is unchanged (Box
  13 is the only non-negative box — the P179 rule).

**GET /api/v1/{org_id}/gst/returns/{id}/ (and every envelope carrying the F5
detail)** — the response's NEW keys (additive, always sent):

| Key | Type | Meaning |
|---|---|---|
| `box13_document_basis` | string | the pre-P183 document-sum basis (the sales-side supply-box aggregation) — the disclosed reconciliation figure |
| `box13_gl_variance` | string | `box13_total_revenue - box13_document_basis` (2-dp money) — the disclosed divergence; `"0.00"` is the normal tied case |

The REDEFINED key: the `boxes.box13_total_revenue` value (and the
`filing_amounts` whole-dollar presentation of it) is now the **P&L operating
revenue** (was: the document-sum). The `warnings` array gains a row when the
variance is non-zero:

```
Box 13 (1250.00) is the P&L revenue basis and diverges from the
document-sum basis (1000.00) by 250.00 — review the reconciliation
(journal-only revenue, non-revenue document lines, or period-window
differences) before filing; pass the REVIEWED transition to attest the
figures.
```

**The divergence sources the filer reviews** (all legitimate, disclosed by the
variance): journal-only revenue (the GL carries an accrual no document backs);
document lines posted to non-REVENUE accounts (the capital-asset class — in the
document basis, excluded from the GL basis); the tax-point vs entry-date window
difference (a backdated tax point lands the document in the F5 window while its
journal posted at the document date); void reversals landing in a later period.

## P182 Addendum — the registration monitor's statutory basis (a REAL response-contract change on the turnover-status family + the third policy key)

**The change (audit 2's H-02, the standing register's head, ADR-P182-governed):** the
GST-registration turnover monitor's LEVEL DRIVERS move to the IRAS statutory basis.
The four-level vocabulary (the DDL's own CHECK — NONE / WATCH / WARNING / CRITICAL) is
UNCHANGED; the drivers are:

- **CRITICAL** — the completed CALENDAR YEAR's taxable turnover (1 Jan – 31 Dec
  preceding the evaluation date, capital-asset sales excluded) strictly `>` S$1M —
  exactly S$1,000,000.00 NEVER triggers (IRAS's "more than"). The payload carries
  `application_deadline` (30 January of the following year — IRAS's 30-days-after-
  year-end application window) and `overdue` (true when the evaluation date is past
  the deadline — the liability does not lapse, the deadline is historical).
- **WARNING** — the operator's DECLARED evidenced forecast strictly `>` S$1M, read
  through the P157 policy key `gst_registration_forecast` (below) and effective only
  within its declared window. The platform NEVER invents the expectation (the
  refusal-to-invent doctrine): the trailing-90-day ×4 annualisation is RETIRED from
  the WARNING band and survives as `prospective_annualized` — disclosed information
  only.
- **WATCH** — the rolling run-rate OR the declared forecast `>=` 80% (the audit's
  own notify band — a courtesy notification, never a statutory determination).
- **NONE** otherwise.

**GET /api/v1/{org_id}/gst/turnover-status/ (any org member — a pure read)** — the
response body's NEW keys (additive):

| Key | Type | Meaning |
|---|---|---|
| `statutory_basis` | string | the disclosed basis description (the calendar year + the strict test + the 30-January window) |
| `basis_year` | int | the completed calendar year the statutory read covers (e.g. 2025 when evaluating 2026) |
| `statutory_cy_taxable` | string | the completed-CY taxable turnover (Box 1 + Box 2 basis, capital-asset-excluded) — the CRITICAL driver |
| `capital_assets_excluded` | string | the CY window's capital-asset sales amount (the exclusion is DISCLOSED, never silently dropped) |
| `rolling_pct` | string | the rolling run-rate's pct of the threshold (the WATCH band's own driver) |
| `forecast` | object \| null | `{amount, pct, basis, declared_at, effective_from, effective_to}` — the effective declared forecast, null when none |
| `application_deadline` | string \| null | `YYYY-MM-DD` — the 30-January application window's closing date, present at CRITICAL only |
| `overdue` | bool | true when the evaluation date is past the application deadline |

The REDEFINED keys (same names, new semantics — a breaking-within-major change,
shipped with the web half in the same release): `retrospective_pct` is now the
**statutory calendar-year pct** (was: the rolling-window pct); `prospective_pct` is
now the **declared-forecast pct** (`"0.00"` when no forecast is effective; was: the
trailing ×4 annualisation pct). The KEPT keys: `rolling_12m_taxable` (now
capital-asset-excluded — the informational run-rate), `prospective_annualized` +
`prospective_basis` (the disclosed trailing run-rate — INFORMATIONAL ONLY since
P182), `threshold`, `monitored`, `alert_level`, `as_of`. The `latest_snapshot` row
gains `statutory_cy_revenue` + `forecast_amount` (null when none).

**PUT /api/v1/{org_id}/settings/policies/gst_registration_forecast/**
(CanManageOrg — the P157 policy surface's THIRD registered key): the operator's own
prospective registration declaration. The body IS the declaration value:

```json
{
  "forecast_12m_amount": "1500000.00",
  "basis": "signed contracts dated 2025-11-30 (copy on file)",
  "effective_from": "2026-01-01",
  "effective_to": "2026-12-31"
}
```

The validator's typed refusals (400): `invalid_forecast_amount` (the amount must be
a positive money value), `invalid_forecast_basis` (the evidence description is
REQUIRED — 8–200 chars; the platform never invents the expectation),
`invalid_forecast_window` (the dates must be ISO and ORDERED, the span at most a
366-day expectation window). The server stamps `declared_at` (UTC now) into the
stored value; the §11a DB audit trigger on `core.organisation_setting` lands the
change row (the declaration itself is evidence, its trail is immutable). The
response is the P157 policy envelope: `{setting_key, setting_value, description,
updated_at, stamped_enrolment_windows}`.

**POST /api/v1/{org_id}/gst/turnover-snapshots/ (CanFileGST)** — unchanged in
shape; the snapshot row in the envelope gains `statutory_cy_revenue` +
`forecast_amount` (the v1.2.48 rung's two columns; `rolling_12m_revenue` keeps its
own true name — the informational run-rate; `threshold_pct` is redefined to the
statutory calendar-year pct).

**What did NOT change:** every other endpoint's contract, every typed-refusal
family, every status code — the F5/F7 compute itself (a capital-asset sale still
rides Box 1/Box 6 on the GST return — one sale, two statutes), the F8/F5 filing
surfaces, the auth/MFA surfaces, the reminder surfaces. The mobile-nav web surface
is untouched by this sprint (verdict #154: 17/17, no TailwindCSS v4 bug).

## P181 Addendum — no API-surface change; the hooks-tier fragility repair

**Zero contract changes this sprint.** The P181 cycle repaired the
frontend's own test coverage (the hooks tier passed at 1.29–2.33-point
margins over its floors with six 0%-covered hooks — use-accounts,
use-audit-log, use-fiscal, use-pdpa, use-peppol, use-sessions — real
production surfaces: the chart-of-accounts picker feed, the governance
trail read, the fiscal open/close console, the PDPA subject-rights
surface, the InvoiceNow settings card, the account-security sessions
console), not the API. Every endpoint's request/response contract,
every typed refusal and every status code is UNCHANGED from the P180
addendum below — the guide's version stays 3.96.0.

The API-relevant surface that DID move: the six hooks' URL contracts are
now TESTED (42 rows pinning every URL string — the org-scoped accounts
list + its filter querystring, the audit-log's P24 envelope + its param
insertion order, the fiscal years/periods/open/close/close-year routes,
the PDPA contact sub-resources + the breach-log trio, the peppol
settings route, the auth-namespace sessions + revoke routes — against
the backend's URL table). A future URL regression in those families now
fails a unit row before it can fail a page. One real edge repaired
RED-first: `useAccounts(orgId, {})` appended a lone trailing `?` to
the accounts list URL (harmless server-side, a different cache/URL
surface than the no-filter read); the build now yields the bare list
URL when no defined filter entries exist — the defined-filter URLs are
byte-identical.

The corpus: web 1189 -> 1231 (+42 rows across six new test files; the
file count 144 -> 150); the backend suite is UNCHANGED at 3063.

## P180 Addendum — no API-surface change; the frontend coverage-ratchet standing-red repair (the F-2 register head)

**Zero contract changes this sprint.** The P180 cycle repaired the
frontend's own test infrastructure (the F-2 standing-red: the
vitest --coverage per-glob floors sat above the measured surface
because four production files carried zero or near-zero tests — the
WebAuthn ceremony seam, the shared UI primitives, the Providers
composition root, and the api-client's endpoint factories), not the
API. Every endpoint's request/response contract, every typed refusal
and every status code is UNCHANGED from the P179 addendum above — the
guide's version stays 3.96.0.

The API-relevant surface that DID move: the api-client's own endpoint
factories are now TESTED (eleven rows pinning every URL string in the
six never-called factory families + the banking transaction tail
against the backend's URL table — the alignment convention the
endpoints family established). A future URL regression in those
families now fails a unit row before it can fail a page.

The corpus: web 1119 -> 1189 (+70 rows across six new test files; the
file count 138 -> 144); the backend suite is UNCHANGED at 3063.

## P179 Addendum — the two 2026-12-11 audit reports' remediation: the passkey login refusal contract + the amend step-up seam (the fifth) + the Box-13-only negative rule + the recovery-under-lock escape hatch

**Four REAL behavior changes this sprint** (each the remediation of a
reproduced or primary-source-verified audit finding):

- **`POST /api/v1/auth/login/` — the passkey factor now refuses
  password-only logins whatever the payload carries.** The pre-P179
  gate fired `webauthn_required` only when `totp_code` was ABSENT
  (`if not totp_code and has_live_credential(...)`) — so a passkey-only
  account submitting the correct password plus ANY non-empty junk
  `totp_code` ("000000") fell through and minted a full token pair
  (audit report 1's AUD-01, HIGH — the audit's executed R1). The
  enforcement no longer depends on what the client chose to send: a
  passkey-holding user without a confirmed TOTP device gets the typed
  401 `webauthn_required` unconditionally; the passkey ceremony
  (`POST /auth/webauthn/login/begin/` → finish) is the only password
  path for that population. The confirmed-TOTP population is
  unaffected (the precedence row).

- **`POST /api/v1/{org}/gst/returns/{id}/amend/` is now the FIFTH
  step-up seam (audit report 1's AUD-09).** The FILED→AMENDED
  transition is irreversible (only the F7 disclosure follows) —
  exactly the class the filing's own seam guards. An MFA-enabled
  caller without a fresh 5-minute step-up window now answers the
  typed 403 `mfa_step_up_required` (scope `gst_amend`); the CLI
  recipe is the filing's own: `POST /auth/mfa/step-up/` with a
  current authenticator code, then re-fire the amend unchanged.
  Non-MFA actors are untouched.

- **`POST /api/v1/{org}/gst/returns/{id}/file/` — the negative-box
  refusal narrows to BOX 13 alone (audit report 2's H-01, the IRAS
  primary source re-verified: "If a credit note or reversal results
  in a negative amount, enter a minus (-) sign before the figure.
  However, negative amounts are not allowed in Box 13 (Revenue)").**
  The pre-P179 gate refused EVERY negative value box — a valid
  credit-note-heavy period could not be filed as computed. Now every
  box except Box 13 files negative (the minus-sign allowance, with
  the override evidence trail where figures diverge from the
  computed subledger); negative Box 13 still refuses with the typed
  `negative_box_value` at both the entry (a negative override) and
  the filing boundary (the DB CHECK `chk_box13_nonnegative` mirrors
  it on FILED/AMENDED rows — schema v1.2.47, UNCHANGED this sprint).

- **`POST /api/v1/auth/login/` — a NEW-shape recovery code
  authenticates while the TOTP device is locked (audit report 1's
  AUD-03's reachable half).** The device lock (5 wrong codes → 15
  minutes) used to refuse even a valid recovery code — the designed
  escape hatch was blocked by the lock itself (the DoS shape: an
  attacker who knows the password keeps the victim out
  indefinitely). The 128-bit (32-hex) recovery codes now pass the
  locked device (that space is unguessable — the lock guards the
  6-digit TOTP space); everything else under the lock still answers
  the typed `mfa_locked`. The step-up arm keeps the full lock.

**Behavior-internal (no API surface):** the pre-auth user GUC is set
at transaction scope (`set_config(..., true)` — audit 1's AUD-02 =
audit 2's H-04: the pooled connection no longer carries the previous
user's id after the request); a non-ASCII `totp_code` answers the
typed `invalid_totp` 401 instead of a 500 (AUD-07); the filing
staleness gate reads the computation's own
`COALESCE(tax_point_date, document_date)` basis (AUD-05 — a payment
allocation moving a later-dated invoice's tax point INTO the period
refuses the filing: recompute first); a provided-but-blank
`filing_reference` refuses typed at the service boundary (AUD-10);
the breach-alert forced-reset stamp persists even when the email or
audit emit fails (audit 2's H-05 — the state lands before the
notifications); the MFA enrolment remedy points at the LIVE route
`POST /api/v1/auth/mfa/` (AUD-04 — the 404 `/mfa/enroll/` is gone
from every message and 403 body); the reminder emails target
accepted members only (audit 2's M-04); and the document-preview
summary quantizes at the explicit HALF_UP mode (audit 2's M-06).

The login serializer, the WebAuthn ceremony endpoints, the F5 box
payload shapes, and every other consumer-visible contract are
unchanged.

## P178 Addendum — the WebAuthn step-up sid gate (the F-7 closure) + the lint-scripts gate repair + the z-sandbox count parity + the Box 13 statutory CHECK rung

**One endpoint's behavior changed this sprint** — a refusal where a
dead window used to be granted:

- **`POST /api/v1/auth/webauthn/assertion/finish/` (the step_up
  kind): a caller whose access token carries NO `sid` claim is now
  refused with the typed 400 `step_up_sid_missing`** — the TOTP
  step-up arm's own contract, carried to the passkey arm. The
  pre-P178 shape let the sid-less finish complete and answer 200
  with `{"step_up_expires_at": "..."}` — a window the gate could
  never honor (`require_step_up` binds the window to the session
  lineage: the stamp's sid must equal the caller's sid; a sid-less
  finish wrote `mfa_step_up_sid = NULL`, so every later gated
  operation re-refused). The operator saw success, retried the
  sensitive operation, and hit the SAME 403 with no exit but
  guessing. The refusal fires BEFORE the challenge is consumed (the
  ceremony survives the re-login) and its message carries the
  remedy: re-login to mint the session lineage, then step up. The
  `login` and `passwordless` assertion kinds are UNAFFECTED (they
  mint their own session; the sid parameter is the step-up arm's
  own seam). The CLI recipe: on the typed
  `step_up_sid_missing`, re-login (the fresh token carries the sid)
  and re-run the step-up begin → finish pair.

- **Schema rung v1.2.47 (CONSTRAINT-ONLY):** `gst.return` gains
  `chk_box13_nonnegative CHECK (status NOT IN ('FILED','AMENDED')
  OR box13_total_revenue >= 0)` — the statutory FILED/AMENDED
  record's Box 13 non-negativity, the belt-and-braces pin of the
  P146 filing gate (IRAS accepts no negative Box 13; a negative
  computed position stays legal on DRAFT/COMPUTED/REVIEWED rows —
  the filing boundary refuses it with the typed
  `negative_box_value` refusal, unchanged). No API surface; a
  v1.2.46 host re-runs the DO-block (DEPLOYMENT §13).

- **The repo's own gate honesty (no API surface):** the Makefile's
  third ruff gate (`make lint-scripts`) is green and pinned (the
  standing-RED 49-violation state the P176/P177 "ruff 0 all three
  gates" claims never saw — the sessions' third gate was the
  repo-root default profile, which excludes E501); and the z-sandbox
  mirror's expected suite totals now track
  `scripts/status_manifest.json` (the count-parity gate) instead of
  drifting three sprints behind.

## P177 Addendum — the reminder-recipient RLS repair + the enrolment-panel surfaces (NO API surface change)

**No request or response contract changed this sprint** — the P177
repairs are deployment posture + web feedback surfaces. Two operator
visible behaviours change, both documented honestly:

- **The filing-due reminder flow now actually DELIVERS in the
  contained (Docker) deployment.** The P176 service queried the
  reminder recipients (the filing-capable members) OUTSIDE the
  per-org tenant window — under the stack's `ledgersg_app` serving
  role the RLS SELECT policy on `core.user_organisation` admits ZERO
  rows with the NULL GUC pair, so every org answered "no
  filing-capable member" and the daily sweep sent NOTHING (the
  reminder contract in the P176 addendum was honest in dev/pytest —
  the superuser bypasses RLS — but dead-on-arrival in the container
  stack). Both RLS-bound reads now ride the same `tenant_context`
  window; the reminder emails (D-14/D-3/first-overdue) reach the
  filing-capable members in every deployment shape. The reminder
  email's greeting is the honest `Hello,` (one email to many
  recipients — no per-user personalisation).

- **The typed 403 `mfa_enrolment_required` refusal (the per-org MFA
  policy's enrolment gate — see the P157 addendum) now renders a
  PERSISTENT panel on the five step-up-gated web surfaces** (receive
  payment, make payment, file/pay a GST return, the audit-log CSV
  export, the membership role change): the enrolment-window story +
  the manager-rescue remedy. The API contract of the refusal is
  UNCHANGED (the 403 envelope with the code + message); CLI callers
  see no difference — the panel is the web consumer's honest
  rendering of the same typed refusal.

- **Schema rung v1.2.46 (FUNCTION-ONLY):** `core.list_organisation_ids`'
  `p_active_only` DEFAULT flips TRUE → FALSE (the all-orgs statutory
  semantics is the default — the safe failure direction; active-only
  is the explicit opt-in). No API surface; a v1.2.45 host re-runs the
  CREATE OR REPLACE (DEPLOYMENT §13).

## P176 Addendum — the filing_reference requirement + the filing-due reminder flow (H-03 residual + I-04)

**BREAKING for reference-less filers** (audit 1's H-03 residual):
`POST /api/v1/{org}/gst/returns/{id}/file/` now REQUIRES
`filing_reference` (the myTax acknowledgement). IRAS e-filing always
yields an acknowledgement reference — recording it is the statutory
evidence the P151 declaration promised (the receipt card's own copy
tells the filer to copy it). A missing or blank value is a standard
DRF 400 naming the field (validated BEFORE the step-up gate, so the
typed 403 fires only on a payload that already carries the evidence):

```bash
curl -s -X POST "$BASE/api/v1/$ORG/gst/returns/$RETURN_ID/file/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{}'
# 400 {"error": {"code": "validation_error",
#      "message": "…", "details": {"filing_reference":
#      ["This field is required."]}}}

curl -s -X POST "$BASE/api/v1/$ORG/gst/returns/$RETURN_ID/file/" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"filing_reference": "MTX-2026-000123"}'
# → 200 {"message": "GST return filed successfully", …}
```

The SERVICE seam keeps `filing_reference: str | None` (internal and
programmatic callers construct filings directly; the API boundary is
the operator-facing contract). A FILED record whose `iras_confirmation`
is empty (a legacy row or a direct service construction) now shows an
"unconfirmed" chip on the web receipt — the display never claims a
fully-filed statutory record the evidence does not support.

**The filing-due reminder flow** (audit 2's I-04 — NO new endpoint, a
Celery task + a beat row): the daily `gst-filing-reminder-sweep`
emails the org's filing-capable members (`role.can_file_gst` — the
Owner role seeds the flag TRUE) when an unfiled return
(DRAFT/COMPUTED/REVIEWED) hits a MILESTONE day: D-14 (fortnight
warning), D-3 (final warning), or the first overdue day — at most
three emails per return, NO stored stamp (the stateless dedup; a beat
outage spanning a milestone day misses that day's email — the late
flag and the dashboard banner remain the read surface). The sweep
covers ALL orgs including deactivated ones (a deactivation is an
operational state, not a data freeze — the statutory duty survives
it). The subject names the period and the due date; the body is plain
text with no links (the operator logs in themselves). The contained
Docker stack seeds the beat rows automatically at every boot (the
compose api/beat entrypoint hooks); a source deployment runs
`scripts/seed_beat_tasks.py` once (DEPLOYMENT §6b — now nine rows).

## P172 Addendum — the passwordless UV demand + the race-typed challenge consumption (M-01 + L-02)

**The passwordless options now demand user verification** (audit 1's M-01): the `POST /auth/webauthn/passwordless/begin/` response's `public_key.userVerification` reads **`"required"`** (was the library default `"preferred"`) — the browser prompts for PIN/biometric at the ceremony, and possession alone no longer mints a session. The login kind (the password is the knowledge factor) and the step-up kind (the session is already authenticated) keep UV optional — their options are unchanged. The finish enforces the demand twice: the typed **400 `webauthn_user_verification_missing`** ("This passwordless login requires user verification (PIN or biometric) — the device did not verify you.") fires on an assertion whose authenticatorData UV flag is clear, and the library's own `require_user_verification` backstop re-checks it.

**The challenge consumption is race-typed** (audit 1's L-02): a concurrent replay that wins the consume between the read and the write now surfaces as the typed **400 `webauthn_challenge_consumed`** ("This challenge has already been used — restart the login.") at BOTH finishes (registration + assertion) — the silent double-consume is gone, and the paired credential/counter write rolls back inside the same atomic block (no partial state behind the refusal). The library's internal exception text no longer rides the client message — the verification-failure family now answers the generic "The passkey assertion could not be verified." / "The passkey registration could not be verified." with the detail logged server-side.

## P155 Addendum — the turnover monitor + the hard-fail default + the accept gate (M-07 + L-06 + the register's item 8)

**The turnover monitor (audit 2's M-07 — the only remaining FEATURE lane with its DDL already staged):** `GET /api/v1/{org_id}/gst/turnover-status/` (any org member — a pure read) answers the GST-registration question for a NOT-yet-registered org: the rolling 12-month taxable turnover (Box 1 + Box 2 — standard-rated + zero-rated supplies, the IRAS taxable-turnover basis; the SAME audited F5 box compute, over the trailing 365-day window), the prospective view (the trailing 90-day turnover annualised × 4 — a disclosed run-rate basis, never an invented projection), both pcts against the S$1M compulsory-registration threshold, and the alert level per the DDL's own vocabulary: `CRITICAL` (retrospective ≥ 100% — the liability crossed on actual evidence; IRAS requires registration within 30 days), `WARNING` (prospective ≥ 100% — the expected-liability rule), `WATCH` (either ≥ 80% — the notify band), `NONE` otherwise. `monitored` is `false` for a GST-registered org (the answered question — the banner stays quiet). The row `latest_snapshot` (the most recent recorded snapshot or null) rides the same payload.

**The record twin:** `POST /api/v1/{org_id}/gst/turnover-snapshots/` (CanFileGST) records TODAY's snapshot — the upsert on `UNIQUE(org_id, snapshot_date)` (a same-day re-record updates, never duplicates); the DB trigger `trg_audit_threshold_snapshot` lands the compliance-evidence audit row. The envelope carries the persisted row + the live compute. The monthly cadence is the beat task `turnover-snapshot-sweep` (seeded by `scripts/seed_beat_tasks.py`, 30-day interval) — every ACTIVE unregistered org, idempotent via the upsert.

**The hard-fail default (audit 1's L-06 — "remove the silent default"):** `POST /api/v1/{org_id}/gst/calculate/document/` no longer silently applies a 9% rate. A line with NO explicit `rate` when the payload carries NO `default_rate` is refused with the typed **400 `gst_rate_missing`** — the message names the offending line (its id when present, its 1-based position otherwise) and the remedy (name a rate per line — `"rate": "0"` for zero-rated supplies — or pass an explicit `default_rate`). The pure-arithmetic preview contract survives as OPT-IN: an explicit `default_rate` keeps working; per-line explicit rates are unchanged; a line naming its `tax_code_id` still gets its server-side resolved rate (the resolution precedes the gate). The `DEFAULT_GST_RATE` service constant is RETIRED — nothing may reference a silent 9%.

**The P87-accept verification gate (the register's item 8 — the P154 claim gate's reasoning loop closed at the last unverified-identity binding seam):** `POST /api/v1/auth/invitations/{membership_id}/accept/` now requires the accepter's verified email — an unverified accepter receives the typed **400 `email_not_verified`** whose message carries the verify remedy (`POST /auth/verify-email/` re-sends the single-use link → follow it → accept again). The invitation was addressed to an EMAIL; the account must prove control of it before consuming the membership. The refusal is non-destructive (the membership stays pending); the already-accepted idempotence path is unchanged (an accepted member's re-accept returns normally — the early return precedes the gate); the identity check (only the invited member) still fires first.

## P154 Addendum — the verification-gated claim + the segregation gate (M-03 + audit 1's M-07)

**The invitation claim now requires the verified email** (`POST /api/v1/auth/email-invitations/claim/`): the P89 token+email dual requirement is UNCHANGED, but the claimer's account email must carry `email_verified_at` — an unverified claimer receives the typed **400 `email_not_verified`** whose message carries the remedy (`POST /auth/verify-email/` → the emailed single-use link → claim again). The refusal does NOT consume the invitation (it stays outstanding until claimed or withdrawn). The register page's invite-link journey renders the verify-then-claim panel with the retry affordance (web-only).

**The GST-filing role grant requires the verified email too:** `PATCH /api/v1/{org_id}/members/{membership_id}/ (the change-member-role seam)` (the change-member-role seam) refuses with the same typed `email_not_verified` when the NEW role carries `can_file_gst` and the member's email is unverified. Non-filing grants are untouched (only the statutory filing surface is gated). The claim gate and this grant gate are audit 2's M-03 closed at both seams.

**The reviewer≠filer segregation gate** (`POST /api/v1/{org_id}/gst/returns/{return_id}/file/`): a REVIEWED return whose `reviewed_by` IS the filing member is refused with the typed **400 `reviewer_filer_same`** when the organisation has ≥ 2 accepted members holding filing-capable roles — the review control the audit trail advertises can no longer be self-approved. The single-filer organisation exception is explicit: a one-person org self-files (no second filer exists to demand); the exception is this documented policy, not a silent pass. The gate fires only on the REVIEWED path (a COMPUTED return carries no reviewer stamps — the P108 override gate owns the filer-written-figures class). The web filing dialog renders the refusal's actionable copy and stays open.

**The myTax submission ADR** (`docs/ADR-P154-myTax-submission-integration.md`): the medium-term evaluation of audit 2's H-02, recorded — the IRAS Corppass-gateway submission APIs exist (`POST /submitF5F8ReturnCorpPass` & family, verified against the IRAS API Developer Portal), the integration is DEFERRED with named reopen conditions (the developer-portal subscription, the Corppass entity-authorisation UX, the credential-custody design, the sandbox story). The record-then-transcribe posture and its disclosures are unchanged and must not be altered while the ADR stands.

## P153 Addendum — the F7 assistance view + the breach-corpus gauge (M-04 + M-06)

**The F7 proposal (the assistance view):** `GET /api/v1/{org_id}/gst/returns/{f7_id}/f7-proposal/` (any org member) — for a DRAFT F7 whose period has a FILED (or AMENDED) F5: the 21 boxes sided `{filed, proposed, delta}` (the filed side from the source row; the proposed from the LIVE subledger compute — the subledger NOW, not a copy), `draft: true` + `never_applied_automatically: true`. The operator-supplied class (Boxes 9-12, 15-17, 19, 21) carries `null` proposed — filed with evidence, never invented. **The refusal-to-invent doctrine is UNCHANGED: the proposal is a read.**

**The F7 request is now REAL:** `POST /api/v1/{org_id}/gst/returns/{return_id}/request-f7/` was documented but unrouted (the service seam existed, no HTTP surface) — it now exists (CanFileGST-gated), idempotent as before.

**The confirm trail:** filing an F7 lands the filing declaration's additive `f7_proposal` key: `{source_return, source_filed_at, confirmed: [{box, source_filed, filed_value, delta}], at, by}` — the M-02 delta-trail shape for the correction vehicle.

**The breach-corpus gauge (M-06):** `GET /api/v1/health/` now carries `breach_corpus: {password: {loaded, corpus_entries}, email: {...}}` on BOTH bodies (the additive P134 precedent; booleans + integers only). The boot-time `ledgersg.W097` WARNING fires when the corpus knobs are empty in production — the boot never fails (the availability doctrine: fail-open at request time stays), but the silent-off state is visible at boot and on the health endpoint forever.

## P152 Addendum — the DNC-check evidence + the parity batch (H-03 + M-05)

**The marketing clearance's new fields** (`GET /invoicing/contacts/{id}/marketing-clearance/?channel=`): `attestation_required` (true for the REGISTRY channels — SMS, PHONE; false for EMAIL: the DNC Registry does not cover email addresses) and `dnc_attestation` (the evidence block when one exists: `{source, ticket, checked_at, age_days}`). A SMS/PHONE clearance now refuses with the typed reason `dnc_check_missing` (no record) or `dnc_check_stale` (older than 30 days) — the statutory check is a system control, not an operator's unverified duty.

**The record path** (CLI): `POST /invoicing/contacts/{id}/dnc-check/` with `{"source": "DNC_REGISTRY", "ticket": "<the operator's ticket>"}` (can_manage_org-gated, ratelimited) — writes the attestation + the `DNC_CHECK_RECORDED` audit row; the clearance's next probe clears (a fresh consent permitting).

**The parity batch (the shared contract):** `docs/parity_fixtures/gst_parity_p152.json` — 11 fixture rows (the half-up probe, the BCRS deposit, the historical 8% rate, the fractional-quantity boundary, …) whose expected figures derive from the server's engine; the web preview batch (`gst-parity.p152.test.ts`) and the server batch (`test_gst_parity_p152.py`) read the SAME file — the preview the user approves is the persisted tax invoice, to the cent, by gate and not by discipline.

## P151 Addendum — the structured filing declaration (H-02 + M-02)

**The detail's new `filing_declaration` block** (read-only, on every return filed from v1.2.40): the receipt the statutory record now carries — `filer` / `filed_at` (who and when), `boxes` (the 21 boxes exactly as filed), `computed_snapshot` (the 21 boxes as the subledger computed them, pre-override) with `snapshot_sha256` (the SHA-256 over the snapshot's canonical JSON, sorted keys — recompute it to prove the record), `overrides[]` (each box that diverged: `{box, computed, filed, reason, filer, at}` — the query surface for "all filings with Box 6 overrides > $X"), `filing_reference` (the myTax confirmation), and `amendments[]` (each `{reason, filer, at, previous_status}` — `amend_return` appends here). The free-text `notes` line is retained for display. Pre-v1.2.40 filings return `null` for the block (the honest state — no declaration exists; their amendments keep the notes-only trail).

**The verification recipe** (CLI): fetch the detail, take `filing_declaration.computed_snapshot` + `snapshot_sha256`, and run `python -c "import hashlib, json, sys; snap = json.load(open('snapshot.json')); print(hashlib.sha256(json.dumps(snap, sort_keys=True).encode()).hexdigest())"` — the hash must match. Disputes now resolve to receipts, not screenshots.

**Web-only**: the filing dialog's three-step checklist (transcribe → confirm → the receipt disclosure) and the FILED row's declaration card (the confirmation, the hash, the counts).

## P150 Addendum — the privileged-seam MFA enforcement (H-01) + the payment UX

**The enrolment enforcement (consumer-visible for API actors holding privileged roles):** a factor-less actor whose roles carry any of the seven CONTROL flags (`can_manage_org`/`can_manage_users`/`can_approve_invoices`/`can_void_invoices`/`can_file_gst`/`can_manage_banking`/`can_export_data`) now faces the typed **403 `mfa_enrolment_required`** at the four sensitive seams (filing, banking payments, the audit export, role grants) — a phished password no longer files GST or moves money single-factor. The 14-day enrolment window: within it the seams pass (the countdown — `details.deadline` when a window exists); past it the refusal carries the enrolment remedy (`details.enrolment` → the setup endpoints). Tokens minted before the upgrade: the window is seeded by the v1.2.39 rung from the upgrade moment — a privileged API actor who keeps deferring enrolment will start receiving the refusal 14 days after the upgrade. The enrolled (the step-up path) and the unprivileged creation tier are UNCHANGED.

**The payment UX (web-only):** the reports page's FILED row now offers "Record payment" (the dialog defaults the amount to the return's net GST; the reference is mandatory — the GIRO/myTax advice number) and shows the Paid badge once settled — the first web surface for the P149 payment API. The list endpoint's rows now carry `paid_at` (null = unpaid).

## P149 Addendum — the pay route RESTORED with real semantics + the sid-bound step-up window

**`POST /api/v1/{org_id}/gst/returns/{return_id}/pay/` is BACK** (the P148 removal reversed the honest way — the columns shipped): the settlement evidence on the FILED statutory record. The contract: `{"payment_date": "YYYY-MM-DD", "payment_amount": "900.00", "payment_reference": "GIRO-2026-01"}` → the three stamps land on the return (`paid_at`/`payment_amount`/`payment_reference`, surfaced in the detail's `payment` block). The gates: only a FILED/AMENDED return is payable (the typed 409 with the remedy); one payment per return (the second is the typed 409 — the amendment path is the remedy); the amount must be positive; P237 — the amount must RECONCILE to the FILED liability (Box 8 net GST): a mismatch answers the typed 400 `settlement_amount_mismatch` (both numbers in the refusal) and a zero-liability/refund-position row answers the typed 400 `nothing_payable` (record the EXACT filed liability — the dialog's default amount); an MFA-enabled caller needs the fresh step-up window (scope `gst_payment`) — P173 repaired the seam's sid binding (the window is lineage-bound: the step-up must be minted from the SAME token lineage as the pay call, per the P149 sid doctrine; before P173 the seam dropped the sid claim and refused every MFA-enabled caller). The payment NEVER mutates the lifecycle status — the FILED row stays the statutory record (the immutability trigger's second sanctioned arm). P206 (audit 2026-12-13 report 4's R8-M2/L1): `paid_at` now PERSISTS the DECLARED `payment_date` (the org-timezone convention — midnight Singapore of the declared date; the pre-P206 shape discarded the field and stamped the write instant), `updated_at` stays the write clock, and the DETAIL read (`GET /{org}/gst/returns/{return_id}/`) carries the `payment` block (the amount/reference/date triple) + `paid_at` alongside the LIST row — the unpaid detail renders the quiet null triple.

**The sid-bound step-up window (consumer-visible for MFA flows):** the step-up window is now bound to the SESSION LINEAGE — the `sid` claim minted at login and preserved across token refreshes. A step-up performed in one session does NOT open the window for another session of the same user (the P148-era user-wide window was the audit's finding). Practical consequences: (1) the step-up and the gated call must ride the SAME session (the same client — a fresh login mid-flow closes the window); (2) a token refresh mid-window is safe (the sid survives rotation); (3) tokens minted before the upgrade carry no sid and fail closed at every step-up gate — re-login.

## P148 Addendum — the pay route removed (API-breaking, deliberate)

**`POST /api/v1/orgs/{org}/gst/returns/{return_id}/pay/` is GONE** (a 404 now). The route was an honest stub — the service refused unconditionally ("gst.return has no payment columns") — so a route that could never succeed is removed from the contract rather than left lying in the OpenAPI surface. The payment rung (the payment columns + the gateway seam) returns at this path with a real implementation. No other endpoint changed; the return envelopes' statutory-warning entries ride the detail/file/review surfaces as before (the pay envelope no longer exists).

**The SQL-twin alignment (transparent to API consumers):** `gst.compute_f5_return` (the operator/migration seam, no production caller) is aligned with the Python truth — the RC deemed-supply in Boxes 1/6, Box 13's mapped-lines join, Box 9 manual-only, the RC-excluded apportionment basis, the legacy fallback, and the recompute idempotence (schema v1.2.37, function-body only, the census unchanged at 39/129/34).

## P147 Addendum — the enrollment/passkey re-auth (API-breaking, deliberate)

**The four MFA arming endpoints now require the caller's password** (the P145 shared lockout-aware verifier — the deactivate/remove mirror). A stolen access token can no longer read the TOTP secret, arm a factor, or plant a passkey:

- `POST /api/v1/auth/mfa/` (the enroll) — the body is now `{"password": "..."}` (the `MFAEnrollSerializer`); a missing password is the field-level 400, a wrong one the typed `invalid_credentials` envelope (the P101 lockout accounting rides it).
- `POST /api/v1/auth/mfa/confirm/` — the body is now `{"code": "123456", "password": "..."}` (both required).
- `POST /api/v1/auth/webauthn/register/begin/` — the body is now `{"password": "..."}`.
- `POST /api/v1/auth/webauthn/register/finish/` — the password rides ALONGSIDE the credential payload (`{...credential, "password": "..."}`); the attestation shape itself is unchanged.

The GET `POST /auth/mfa/` status read, the step-up, the login/logout, and every disarm surface (which already required the password) are unchanged. The web app's settings dialogs collect the password once per flow.

**The RLS layer (v1.2.36, transparent to API consumers):** the MFA tables' write policies now require the user-id conjunct — an org-less, user-less connection can no longer write MFA rows at the database layer.

## P146 Addendum — the MFA hardening + the GST filing-boundary deltas (API-consumer-visible)

**MFA (the TOTP path):**
- **Arming/disarming MFA now revokes every outstanding refresh token** (the confirm, the deactivate, the passkey register-finish, the passkey removal). A consumer holding a refresh token at the moment its user arms a second factor sees the next rotation refused (`token_blacklisted`, 401) — re-login. The access token's 15-minute TTL rides out.
- The device lockout/anti-replay accounting is atomic under concurrency (no API shape change; the typed `mfa_locked` / `invalid_totp` refusals are unchanged).

**WebAuthn:**
- A challenge minted for one ceremony is no longer consumable by another: the typed **`webauthn_challenge_mismatch`** refusal (400) when the live row belongs to a different `kind` (`registration` vs `login`/`passwordless`/`step_up`). An unrelated begin no longer kills an in-flight ceremony.
- The assertion finish re-runs the account-state gates: a locked or breach-flagged account now refuses at the finish (`account_locked` / `password_reset_required`, 401) even when the challenge minted before the state changed.
- The assertion finish + both registration endpoints carry the rate limits (`429` on the budget; the registration pair defaults 10/min IP, 30/min user).

**GST filing:**
- **`negative_box_value` (400)** — a refusal at `POST /gst/returns/{id}/file/` when any VALUE box (1/2/3/4/5/9/10/11/12/13/14/15/16/17/19/21 — supply, revenue, relief) is net negative: IRAS accepts no negative value box on the F5; the remedy is the carry-forward. The TAX boxes (Box 6 output tax, Box 7 input tax) are exempt (the s26 credit shape). The same typed refusal fires at ENTRY on a negative file-time box override.
- The detail serializer's `filing_amounts` block (unchanged shape since P99) now includes **Box 4** in the whole-dollar truncation, and the web app's filer-facing panel renders it (the exact subledger cents stay in `boxes`).

The P145 filing-gate triplet, the recovery-code shape, and every other consumer-visible contract are unchanged.

## P145 Addendum — the filing-gate contract (API-consumer-visible)

- `POST /gst/returns/{id}/file/` now refuses with a typed 400 in three new
  shapes: (1) filing from `DRAFT` (compute first — the never-computed shell
  class is closed); (2) filing while the period is open
  (`timezone.localdate() <= period_end`); (3) filing a stale computation (a
  document or journal entry dated in the period was written after
  `computed_at` — recompute first). `FILEABLE_STATUSES` is now exactly
  `{COMPUTED, REVIEWED}`.
- `POST /auth/change-password/` and `DELETE /auth/webauthn/<id>/` are
  rate-limited per user (5/minute; dev 60/minute) and their password
  verdicts ride the shared lockout accounting (five wrong attempts lock
  the account — the P101 posture at every password-verified seam).
- Passkey assertions from counter-0 authenticators (synced platform
  passkeys) now verify per the WebAuthn spec rule; counting authenticators
  keep the clone refusal.
- Recovery codes minted from new enrolments are 128-bit (32 hex chars);
  entry is case/space/dash-insensitive; the TOTP code fields are the
  strict 6-digit shape.

## P303 Addendum — the doctrine's true name + the census class's completion (2026-12-25, session 612)

The P303 wave (`docs/REMEDIATION_PLAN_2026-12-25_P303.md`) was a pure DOC-SIDE
wave over the P302 changeset self-audit's findings — two operator-visible notes:

- **The E111 doctrine's reference name is corrected.** The family's canonical
  doctrine function is `_is_canonical_triplet` (`scripts/_stamp_schema_rung.py:93`)
  — the P301/P302 prose (including this guide's two prior addendums, now
  corrected in place) had called it `_is_canonical_tuple`, a name that does not
  exist anywhere in the source. The clause content of every prior statement was
  accurate (the isascii + isdigit + no-leading-zero shape, verified
  clause-for-clause); only the reference drifted. Nothing behavioral changed —
  the guard's verdicts are unchanged (the P303-era "byte-identical" wording was
  itself an overstatement of the same class this entry polices: the wave did
  re-word the guard's own comment, the t5 module docstring, and the p234 pin's
  verb alternation — comment/prose bytes, zero behavior bytes; qualified at
  P304).
- **DEPLOYMENT §4b's fresh-host verification census is re-derived live.** The
  table-census expect is now `48` (47 product tables + the 1 domain view
  `audit.org_event_log`; the rung chain: +`core.schema_rung_history` [P244],
  +`gst.invoicenow_coverage_document` [P249], +`core.session_revoke` [P251,
  v1.2.86 — the census 47/154 → 48/157]) and the money-column expect is now
  `73` (the numeric(19,4) columns across the 48 objects — re-measured on both
  databases; the pre-rung-chain era count was 48). Both queries adopt the
  `auth_`-excluding form (`AND table_name NOT LIKE 'auth\_%'`): a
  pytest-touched volume carries `core.auth_group`/`core.auth_group_permissions`
  residue and the unfiltered form reads 50, false-alarming "partial load". The
  same scoping rides the §12 restore verification and the
  TROUBLESHOOT_HF_SPACE diagnostic sites — the census class closes completely.
  An operator walking §4b on a fresh v1.2.101 host should expect **48** on the
  first query, **73** on the second, `0` audit INSERT policies, and the
  `{"search_path=pg_catalog, audit, public}` proconfig — all four verified
  live this wave.

## P319 Addendum — the P318-registered rows executed (2026-12-28, session 646)

The wave's consumer-visible surface (the four numbered changes in the
version cell above), with the exact shapes:

- **The review seam's figures payload** — `POST
  /api/v1/{org_id}/gst/returns/{return_id}/review/` with the optional
  body `{"boxes": {...}, "override_reason": "..."}`: the box keys are
  the F5 box-field names (`box1_std_rated_supplies` ... 
  `box21_imports_under_scheme` — the H-12 allow-list; an unknown key
  answers the typed 400 before the row lock), each value passes the
  same per-box tender validation the file lane carries (the Decimal
  parse with the plain-value message, the finite gate, the
  negative-Box-13 IRAS single exception), and `override_reason` ≥ 10
  characters is REQUIRED when boxes are present (the evidence trail —
  "Reviewing with revised box figures requires an override_reason (at
  least 10 characters)..."). The derived identities (box4/box8/box13/
  box18) re-derive under the review's own write; the DB CHECKs enforce
  them at the UPDATE. The successful response is the plain review's
  own `{"message": "GST return reviewed", "return": {...}}` — the
  REVIEWED row now carries the figures the reviewer certified. A
  plain review (no body, or an empty boxes dict) is byte-identical to
  the pre-P319 shape.
- **The file-time divergence refusal** — `POST
  /api/v1/{org_id}/gst/returns/{return_id}/file/` with `boxes` on a
  COMPUTED (never-reviewed) return answers the typed 400
  `reviewed_boxes_divergent` (message: "The return was reviewed with
  different figures — the figures actually filed must be the figures
  the reviewer saw (box1_... diverge). Route the corrections through
  the review seam (POST /gst/returns/{id}/review/ carries the final
  box figures — the reviewer certifies them), or force-recompute the
  corrected books and review them again; a confirming tender that
  matches the reviewed figures still files."). The REVIEWED-status
  lane with boxes is byte-identical to the pre-P319 shape — the P318
  `override_divergence` disclosure block continues to fire there.
- **The zero-basis apportionment warning** — the return detail read's
  `warnings` list gains the no-attribution-basis row when
  `residual_input_tax > 0` AND `apportionment_rate is None` (the
  compute's own zero-basis lane: residual input tax, no supplies,
  nothing apportioned into Box 7): "Residual input tax S$X has NO
  attribution basis this period (no supplies — nothing was apportioned
  into Box 2). The operator must decide: a tax-approved longer-period
  rate may be claimable via the box override with workings (the same
  evidence-trail lane), or the residual waits for a period with
  supplies — never silently treat 'no basis' as 0% recovery." The
  compute logs the same disclosure at `[f5-compute]` log level WARN.
- **The F8 retained-asset rate derivation** — the F8 deemed-tax
  computation (the qualifying retained assets' output tax,
  `POST .../retained-assets/` row validation and the
  declare-final figures) now DERIVES the rate from the org's SR tax
  code in force at the return's tax point (the seeded rate history
  0.07/0.08/0.09; a consumer that never seeded a custom SR rate sees
  byte-identical figures on the seeded 9% current era) — the 9%
  literal survives only as the no-code-in-force fallback, disclosed in
  the test family.
- **The F7/F8 UI closures (API-neutral)** — the four backend seams that
  previously carried NO frontend caller now have full UI flows on the
  reports page: the FILED row's "Request F7" action opens the reason
  dialog (the ≥1-char evidence trail; the POST lands the F7 DRAFT with
  the 14-day window), the F7 row gains "Extend deadline"
  (`new_deadline` + the correspondence reason), and the F8 row gains
  the retained-assets schedule dialog (list/create/delete) plus
  "Declare final" (the three explicit statutory declarations the
  service cross-checks). The CLI consumer contract is unchanged — the
  same four endpoints the P189/P231/P232 documented shapes carry.

## P312 Addendum — the P311 register executed (2026-12-27, session 632)

The wave's consumer-visible surface (the four numbered changes in the
version cell above), with the exact shapes:

- **The apportionment GL disclosure** — the filing receipt's
  `filing_declaration.apportionment_gl` member: on the happy path
  `{"posted": true, "entry_date": "<iso>", "entry_id": "<uuid>", "at":
  "<iso>"}`; on every skip lane `{"posted": false, "skip_reason":
  "degenerate_pool" | "no_open_fiscal_period" | "posting_error", "at":
  "<iso>"}`. A consumer displaying the filing receipt may surface the
  skip reason to the operator (the GL note the module always promised).
- **The coverage GET's additive pagination** — the knobs follow the
  P26/BE-M4 contract: absent, the response is byte-identical to the
  pre-rung shape; with `?limit=N[&offset=M]`, the `rows` array is the
  slice and the ADDITIVE `pagination` block carries
  `{count, limit, offset, next, previous}`.
- **The degraded dashboard's key parity** — the empty/degraded payloads
  (the dashboard read on an org with no data / a degraded
  cache) carry `bills_overdue: 0` (previously only the healthy payload
  did — the web zod schema requires the key on every shape).
- **The nested validation-message leaf walk** — the 400 envelope's
  `message` for a list-field's per-line dict body now names the first
  leaf (the `lines[0].unit_price: <msg>` shape) instead of the generic
  "Validation failed".

The operator-invisible truths carried in the same wave: THE RUNG
v1.2.103 (the statutory-evidence org-FK RESTRICT pair), the port seam
(`TEST_PG_PORT`), the isascii digit hardening, the restore runbook's
fail-closed rewrite, and the populated-upgrade parity drill
(`scripts/populated_upgrade_parity.py`).

## P310 Addendum — the five 2026-12-26 audit reports' repo-side convergence (2026-12-26, session 630)

The five new independent audit reports (`Independent_Code_Review_
Audit_Report_2026-12-26_{1..5}.md`, commits `bbef4e52` → `5bfd09d5`)
deduplicate to one root-cause set — every repo-side row re-verified at
source this session before the plan. Schema rung **v1.2.102** (the
`journal.entry.source_type` CHECK gains `'GST_APPORTIONMENT'` — the
15th value; census HOLDS 48/158: a CHECK move is census-blind).

- **The required-claims doctrine (report 4/5's r4/r5 H-01)**: an
  access token without `tv`/`sid` answered 200 on every authenticated
  endpoint — the epoch + lineage revocation gates only fired when the
  claims EXISTED (`if tv is not None:`). Both gates are now
  unconditional: a claimless token answers the TYPED 401
  `access_revoked` ("Session token missing required claims; sign in
  again."). The platform mint has stamped both claims on every login
  since P243/P251 — a CLI agent that logs in or refreshes normally
  cannot observe the change.
- **The bank-account balance truth (H-03 r4 / H-07 r5)**: the
  `current_balance` field (additive, read-only) is the GL-derived live
  balance — `base_debit − base_credit` over the account's journal
  lines. The pre-P310 Banking card headlined the OPENING balance.
- **The apportionment GL counterpart (H-02 r4 / H-03 r5)**: the F5
  compute's `apportioned_input_tax` grew Box 7 with NO journal — the
  residual pool was capitalized into expense at posting and never
  re-classed. The filing seam now posts the statutory adjustment entry
  (Dr 1600 / Cr the residual pool's expense accounts pro-rata,
  largest-remainder to the exact total; idempotent per
  `(source_type, source_id)`), and the amendment seam posts the
  reversal. The ledger↔F5 reconciliation is pinned by the standing
  gate (`tests/security/test_gl_f5_reconciliation_p310.py`: the
  ledger's 1600 movements == Box 7, the 2600 movements == Box 6).
- **The production key-custody denylist (C-01 repo-side)**: the
  E097 boot gate's `_KNOWN_DEFAULT_KEYS` now carries the published
  literal family (the runner's 63-char `Z_SANDBOX_SECRET_KEY`
  fallback + the dev-profile throwaways) — a public-repo reader can
  no longer boot the production profile on any key they can read.
  The z_sandbox dev/demo environment itself is untouched by design.
- **The overdue split (M-03 r4 / M-02 r5)**: the dashboard's
  `overdue` is sales-invoice-only; `bills_overdue` is the additive
  payables pair; the compliance alert names its population.
- **The cash-evidence netting (M-05 r4 / M-03 r5)**: a bank-to-bank
  transfer's two legs net to zero in `_journal_cash_magnitude`
  (internal movements are not cash paid to IRAS); the bank-account
  set hoists out of the allocation loop (one query per return).
- **The document truths (M-01 r4/r5 + M-02 r4 + L-01/L-02)**: the
  PDF UEN conditional; the full-tax-invoice supplier-address arm
  (org `address_line_1` required over S$1,000, typed 400, before
  the serial allocation); the validation envelope's ErrorDetail
  flattening (plain-string messages, never reprs).
- The corpus re-pin (the schema rung + the P310 plan links across
  every surface) is operator-invisible.

## P309 Addendum — the gate's own scope completion (2026-12-26, session 627)

The P308 register's blind-spot rows implemented at their measured shapes (the
fresh-eyes convergence over the P308 changeset — 7 findings, every
load-bearing one re-verified at source). **No endpoint change; no API surface
change.** The operator-invisible code sides:

- **The AST standing gate's rule 5 (the bin FILE form)**: a string constant
  under the sandbox psql bin dir (`…/17/bin/psql` — the binary FILE literal)
  is DB-reach OUTSIDE a default position — the p294 `or`-arm was the single
  live offender (RED observed at exactly that one row before the fix); the
  `or`-arm now rides `psql_binary()` (unset knobs → the same sandbox psql
  FILE byte-identical; the knob precedence widens to the family's own:
  PGBIN_PSQL → PG_BIN dual-tolerant → PATH → fallback).
- **The exemption's own doctrine**: the seam-call fallback argument
  (`args[0]` for `pg_test_host`/`psql_binary`/`require_psql`) is the
  sanctioned exemption the docstring always claimed — while the env-read
  exemption NARROWS (a DSN-shaped default is no longer swallowed; zero live
  instances).
- **The blind-spot containment pins**: the tests tree's f-string DSN
  inventory is pinned to EXACTLY the sanctioned set (a new f-string
  `host=` construction site answers RED — invisible to the gate's
  constant rules until seamed or justified) and the scripts/ tree's
  29-site PGHOST fallback family is pinned to the canonical loopback
  `127.0.0.1` (the app's own defaults, byte-uniform — the gate's scope
  stays the tests tree by the PR-4's own design).
- **The pin family's own strength**: the call-site pins carry expected
  counts (a single-site re-vert of the byte-identical p224 pair answers
  RED — the multiplicity doctrine); the empty-PGHOST ambient normalization
  on the three machinery `_env()` dicts (a present-but-EMPTY `PGHOST`
  normalizes to the seam value — the spawn lane never sees the libpq
  socket-dir silent retarget).
- **The Hostinger arithmetic fossil corrected + pinned** (the VPS runbook
  lane's drill row: `5232 passed + this 1 = 5233/5233` — the summand
  re-derives with every wave, now pinned to the manifest).
- The corpus re-pin (backend 5233 → 5238, badge 6713 → 6718) is
  operator-invisible.

## P308 Addendum — the seam family's own completeness (2026-12-26, session 624)

The fresh-eyes convergence wave over the P307 changeset (the standing
mandate's channel-1 audit — 13 findings, every load-bearing one
re-verified at source). **No endpoint change; no API surface change.**
The operator-invisible code sides:

- **The env-dict lane**: the p285/p286/p287 migration-machinery test
  files' `_env()` PGHOST defaults ride `pg_test_host()` — with
  `TEST_PG_HOST` exported, the era/stamper scripts the machinery
  SPAWNS dial the same host the direct psql argv already dials (the
  split-brain closed). The AST standing gate gains rule 4 (the
  env-dict host default) + the parse guard.
- **The posture robustness**: the p215 loader-hygiene pin holds under
  the EXPORT posture (docker `stack_test`, the z-mirror runner) —
  the ambient `TEST_PG_HOST` restored is the loader WORKING, never a
  leak; the empty-knob doctrine (an exported-EMPTY host knob
  normalizes to the fallback, never the libpq socket-dir silent
  retarget); `require_psql`'s file-shaped default guard.
- **The pre-existing straggler**: `tests/test_db_conn.py`'s `load_env`
  is leak-free (the F2a class — the `.env` rows return as an overlay,
  the process env never mutated; the exported env wins, the `.env`
  row second, the decouple precedence) + the failure paths answer
  `pytest.fail` (never `sys.exit` — a mid-test exit kills the whole
  session). The diagnostic stays app-lane (DB_HOST) by role.
- The corpus re-pin (backend 5223 → 5233, badge 6703 → 6713) and
  the count-label corrections (+6/+14, the +39 total was exact) are
  operator-invisible.

## P307 Addendum — the seam's own completion + the host's own doctrine (2026-12-26, session 621)

The P307 wave (`docs/REMEDIATION_PLAN_2026-12-26_P307.md`) is the
PR-4 merge wave — a test-infrastructure and deployment-portability
sprint with **ZERO consumer-visible API change**: every endpoint,
envelope, and status code is byte-identical. The operator-visible
notes:

- **The test-invocation seam family completed.** The eleven test
  files that still hardcoded the author-sandbox loopback (DSN
  `host=localhost`/`host=127.0.0.1` literals, subprocess `"-h",
  "127.0.0.1"` argv, and the sandbox psql bin path) now resolve
  through the shared `tests/_pg_seams.py` helper — the `TEST_PG_HOST`,
  `PGBIN_PSQL`, and `PG_BIN` knobs the p215 seam already documents.
  A host whose PostgreSQL is reached off-loopback (the Unix-socket
  CageFS class, the Docker service-name class) now runs the whole
  backend suite by EXPORTING THE SEAM VARIABLES ONLY — no file
  patching, no per-file host editing (the VPS runbook's §6
  hand-patch table is RETIRED at PR-4; the contained backend stack's
  `test` entry exports `TEST_PG_HOST=db` + `PGHOST=db` itself). A
  standing AST gate (`test_no_unseamed_host_literals_pr4.py`) keeps
  any future DB-reach literal out of the tests tree.
- **The fresh-test-DB trap closed.** The p295 d1c/d1d recovery-index
  probes now take the conftest's own `test_organisation` fixture — a
  freshly recreated test database's FIRST full suite run is green
  straight away (previously exactly those 2 rows depended on prior
  run residue under `--reuse-db`).
- **The substrate tools resolve their environment exactly as the live
  app.** `scripts/reset_substrate.py`, `compact_demo_substrate.py`,
  and `gc_probe_orgs.py` no longer `setdefault` their own `DB_*`
  defaults before `django.setup()` — the development settings'
  decouple resolution (`.env` first-class, an exported OS env var
  still winning) is the one source; the compactor's Redis sweep reads
  the CONFIGURED universe (the settings' `CACHES` LOCATION first, the
  raw env second, the loopback default last) instead of the raw env
  lane alone.
- The corpus re-pin (backend 5184 → 5223, badge 6664 → 6703) and
  the two riders (the setup script's Default-file guard probe; the
  era scripts' constants value-pins) are operator-invisible.

## P306 Addendum — the writer's own doctrine + the era's own gate (2026-12-26, session 618)

The P306 wave (`docs/REMEDIATION_PLAN_2026-12-26_P306.md`) closed two
doctrine rows — one operator-visible note each:

- **The STAMPER's header read joined the E111 family.** The P305 wave
  widened the CHECK's capture; the WRITER still captured a PREFIX:
  `scripts/_stamp_schema_rung.py`'s `_header_version()` read
  `Version:\s+(\d+\.\d+\.\d+)` — a hand-edited 4-part file header
  `'1.2.101.1'` truncated to the canonical `'1.2.101'`, PASSED
  `_is_canonical_triplet` (the truncated prefix IS canonical), and the
  ledger row was stamped with the phantom value (the fresh-eyes audit of
  the P305 changeset found it — the writer-side twin of the exact class
  P305 declared complete). The capture now sees the SAME full
  dotted-digit run and the read boundary answers the typed refusal
  naming the raw value for every non-canonical shape (4-part,
  trailing-dot, 2-part, Nd, leading-zero); the canonical capture is
  byte-identical (+5 RED-first pins: t1 the 4-part refusal, t2 the
  trailing-dot, t3 the canonical control, t4 the live file's
  single-canonical-site census — the F2 anchoring rider, t5 the loose
  shapes).
- **The 13 pre-P244 era apply scripts gained a FROM-aware pre-flight
  gate** (`scripts/_rung_pre_flight.py`'s new
  `era_pre_flight_gate`/`era_gated_databases` — the CON-M2
  FROM-version residual's closure, the P305-registered doctrine-class
  row). The era scripts (`apply_p227_bodies.py` + `apply_p228`–`p243`,
  rungs v1.2.70–v1.2.82) previously re-ran their DDL unconditionally
  and checked a POST-apply census allow-list — a wrong-baseline volume
  received the DDL BEFORE the census aborted. The FROM-aware gate:
  a ledger-bearing volume answers the typed already-ahead skip (any
  ledger-bearing volume is ≥ v1.2.83 > any era rung; the live drill
  observed the typed exit 3 on all 13 scripts against the current
  tree); a pre-ledger volume (core schema present + the ledger absent —
  the exact state the shared gate REFUSES as damaged, the P305-documented
  adoption trap) proceeds with its census FROM-pair pre-checked BEFORE
  the DDL — a genuine pre-.83 baseline is never refused, and a
  wrong-baseline volume now aborts before mutation. `apply_p241_rung`'s
  own census allow-list widened to the p243 treatment
  ({"45/150","48/157","48/158"}; +36 tests). No API surface, endpoint,
  or serializer changed.

The wave's other surfaces are operator-invisible: the corpus re-pin
(backend 5143 → 5184, badge 6623 → 6664), the F3/F4 doc-precision
riders (the mobile-nav 11/11 label re-aim on the status lines; the
P305 CHANGELOG entry's trailing-dot mechanism clause corrected
in-step), and the 7-cell census-drift correction family
(DEPLOYMENT/AGENTS/CLAUDE — the "47/151" cells re-aimed to the schema
file's own rung-comment chain).

## P305 Addendum — the capture-side's own doctrine (2026-12-25, session 616)

The P305 wave (`docs/REMEDIATION_PLAN_2026-12-25_P305.md`) completed the E111
family's capture side — one operator-visible note:

- **The boot check's file-side header capture now sees the FULL dotted-digit
  run.** The P304 file-side guard was doctrine-aligned, but its REGEX
  (`Version:\s+(\d+\.\d+\.\d+)`) captured only a 3-group PREFIX: a
  hand-edited 4-part header `'1.2.101.1'` truncated to `'1.2.101'`, passed
  the guard clause-for-clause, and equated a canonical ledger — answering the
  false-silent `[]` (reproduced live on the check function by the wave's own
  probe before the fix; the fresh-eyes audit of the P304 changeset found it).
  The widened capture (`\d+(?:\.\d+)*\.?`) hands the guard the whole
  token, so the `len(parts) == 3` clause finally carries the verdict: a
  4-part header answers the malformed-header WARNING naming the raw full
  header; a 2-part header (`'1.2'`) answers it too (the old None-silent); a
  trailing-dot shape lands in the warning via its empty 4th part. The clean
  path is byte-identical — a canonical `'1.2.101'` header over a canonical
  ledger still answers silent (re-observed live by the boot check; +1
  RED-first pin t8 + the t6/t7 hardening: the arm's id/level and the Nd
  value-naming now pinned; backend 5142 → 5143). No API surface, endpoint,
  or serializer changed. The wave's other surfaces are operator-invisible:
  the committed z-mirror rebuild log's 27 published dev-default values
  redacted per the archive-tier marker doctrine (the register's §15.2
  pre-commit catch dispositioned; the mirror's own arithmetic validated the
  P304 tree end-to-end at 5142/1394/48-158 — the z-mirror re-aim row closed
  on the received feedback), and the CON-M2 FROM-version residual
  re-validated and registered (13 pre-P244 apply scripts, the
  DDL-before-census ordering; the naive shared-gate adoption trap named —
  the next doctrine-class pass's row).

## P304 Addendum — the file-side's own doctrine (2026-12-25, session 614)

The P304 wave (`docs/REMEDIATION_PLAN_2026-12-25_P304.md`) completed the E111
family's doctrine alignment on its last unaligned surface — one
operator-visible note:

- **The boot check's file-side header read now guards a malformed schema-file
  header the same way the ledger-side guard rejects malformed rows.** The check
  (`ledgersg.E111`) parses the schema file's `Version:` header through the
  family's canonical triplet doctrine (three ASCII-digit parts, no leading
  zeros): a header hand-edited to a leading-zero (`'1.2.0101'`) or
  Arabic-Indic (`'1.2.١٠١'`) shape — both previously parsed numeric-equal to
  `(1, 2, 101)` and equated a canonical ledger, answering the false-silent
  `[]` — now answers a WARNING naming the non-canonical header and the
  hand-edit-past-the-stamper's-gate path it surfaces, with the re-stamp remedy
  in its hint. The clean path is unchanged: a canonical header over a
  canonical ledger still answers silent (re-observed live by the boot check
  at v1.2.101). No API surface, endpoint, or serializer changed — the wave's
  only behavioral surface is the check-registry warning arm (+2 RED-first
  pins in `tests/security/test_e111_file_header_p304.py`; backend
  5140 → 5142). The P303-era "byte-identical" wording in the prior addendum
  was itself qualified this wave (see the P303 entry above) — the guard's
  verdicts unchanged then, the comment/prose bytes not.

## P302 Addendum — the guard's own completion (2026-12-25, session 610)

The P302 wave (`docs/REMEDIATION_PLAN_2026-12-25_P302.md`) closed the P301
alignment's own gap and actioned the wave-3 register's census-scoping feedback —
two operator-visible notes:

- **The E111 parse guard now matches the stamper's canonical doctrine
  clause-for-clause.** The P301 `isascii() and isdigit()` alignment was partial:
  `_is_canonical_triplet` (the doctrine function's real name — the P301/P302
  prose had called it `_is_canonical_tuple`; corrected at P303) ALSO rejects a
  part of length > 1 that starts with `0`.
  A DB-reachable row `'1.2.0101'` still passed the P301 guard, parsed
  `int('0101')` → 101, and the tuple (1, 2, 101) EQUATED the file header
  v1.2.101 — the check answered `[]` and masked drift (the same false-silent
  class the Arabic-Indic shape carried). The leading-zero clause joins the
  guard verbatim; a leading-zero row is now a MALFORMED row, skipped
  boot-safely, and a ledger holding ONLY that shape answers the honest "none
  (no readable rung rows)" warning (pinned by the t5 pin, RED-first). The
  operator takeaway: only well-formed ASCII triplets WITHOUT leading zeros
  count as rung rows — the full `_is_canonical_triplet` contract.
- **The mirror procedure's census queries adopt the auth_-excluding form.** The
  restore recipe's step-3 verification and the rebuild/post-restore census sites
  in `docs/z_sandbox_mirror_deployment_and_test_execution_procedure.md` now
  filter `table_name NOT LIKE 'auth\_%'`: a volume touched by the pytest
  `--reuse-db` runner carries `core.auth_group`/
  `core.auth_group_permissions` residue and the unfiltered form reads 50 vs the
  expected 48 — a false "partial restore" alarm (verified live: 50 unfiltered
  vs 48 filtered on the touched test DB). An operator re-verifying a
  pytest-touched volume should expect 48 domain objects on BOTH the filtered
  probe and the recipe's step-3.

## P301 Addendum — the mirror's arithmetic made honest (2026-12-25, session 608)

The P301 wave (`docs/REMEDIATION_PLAN_2026-12-25_P301.md`) closed the owner's
2026-12-25 z-mirror rebuild round's repo-side residue and hardened the E111 parse
guard — two operator-visible notes:

- **The boot check's malformed-row class widened to the stamper's own canonical
  doctrine.** The ledger-side parse now guards with `part.isascii() and
  part.isdigit()` (the `_is_canonical_triplet` shape — the doctrine function's
  real name; the P301/P302 prose had called it `_is_canonical_tuple`, corrected
  at P303): a `core.schema_rung_history`
  version row written with unicode digit shapes — a superscript `'1.2.²'` (crashed
  the check registry on the pre-P301 tree) or an Arabic-Indic `'1.2.١٠١'` (parsed
  numeric-equal and masked drift with a false silent) — is now a MALFORMED row,
  skipped boot-safely exactly like the `NULL`/`'1.2.x'`/`bytes` shapes. The
  operator takeaway is unchanged: only well-formed ASCII triplets count as rung
  rows; anything else leaves the honest warning posture.
- **The z-sandbox runner's expected counts track the manifest again.** The
  mirror-rebuild round's commit had reverted `docker/run_z_sandbox_tests.sh`'s
  backend expect-lines to the P299-tree count off the HEAD manifest (the p178
  count-parity gate red); the three lines re-joined
  `scripts/status_manifest.json` (backend 5139 at P301) while the owner's
  unprivileged pytest invocation repairs stay untouched. An operator running the
  mirror suite should expect the manifest's counts — never a hand-copied number.

## P300 Addendum — the boot gate's own arithmetic (2026-12-25, session 606)

The standing self-audit of the P299 changeset found the boot gate's own missed family
member (the P300 plan's headline, `docs/REMEDIATION_PLAN_2026-12-25_P300.md`): the
`manage.py check` rung-drift gate (`ledgersg.E111`) computed the ledger's newest rung
with `SELECT max(version)` — the VARCHAR **lexical** max. A volume that had received
ALL rungs (both `1.2.99` and `1.2.100`/`1.2.101` rows in `core.schema_rung_history`)
answered `'1.2.99'` lexically (`'9' > '1'` at the patch position), so the check
**false-fired** "the schema rung ledger trails the schema file" on every fully-runged
database since v1.2.100 landed — observed live on both dev databases at P300. The
repair joins the stamper's own `_version_tuple` doctrine (the numeric-tuple
comparison), operator-visible:

- **A fully-runged volume boots SILENT** — `manage.py check` answers no E111 when the
  ledger's numeric-newest rung equals the schema file's header version (the false
  warning on aligned volumes is gone).
- **A truly-trailed volume names the TRUE newest rung** — the held-volume warning now
  renders the numeric max (e.g. `1.2.100`), never the lexically-taller non-newest row
  (`1.2.99`) that a mixed history also carries. The hint (the apply script or the
  schema-file reload) is unchanged.
- **An empty or unparseable ledger keeps the warning posture** (a file at the current
  rung over an empty ledger IS drift — the message says "no readable rung rows");
  malformed rows are skipped boot-safely, never a crash of the check registry.

The wave's other surfaces are operator-invisible at the API/CLI layer: the CON-C3
archive-tier JWT redactions (docs-only; revocation and the git-history scrub remain
owner-side actions), the b3 clock re-anchor (a test-internal pin), and the
schema-parity gate's exit-precedence doc (a script-contract clarification: a failed
scratch-drop keeps answering exit 2 alongside any drift verdict).


## P313 + P314 Addendum — the P312/P313 registers' self-audits (2026-12-27, sessions 634/636)

THREE consumer-visible refinements to the P312 Addendum's own four (the
apportionment/seams' honesty hardening — same endpoints, tighter
disclosures; no new endpoints, no envelope changes beyond the note
below):

1. **THE APPORTIONMENT SKIP REASON'S VERBATIM FORMAT** — the filing
   lane's skip disclosure `apportionment_gl.skip_reason` (and the amend
   seam's `apportionment_reversal.skip_reason`) now answers
   `posting_refused: <the verbatim refusal cause>` when a candidate
   date is refused (previously the mislabeled `no_open_fiscal_period`
   — the label asserted a false cause for GST-locked and
   no-control-account refusals alike; the degenerate pool keeps its
   own `degenerate_pool` label).
2. **THE AMEND REVERSAL'S LOCK EXEMPTION** — amending a return whose
   period covers today (the early-filed amend class) now POSTS the
   apportionment reversal journal (the return's own covering window
   never blocks its own statutory reversal; every OTHER covering row
   still refuses the date with the 409-grade lock error).
3. **THE COVERAGE PAGE LINKS' RELATIVE SHAPE** — the coverage GET's
   `pagination.next`/`previous` are relative URLs
   (`/api/v1/...?limit=&offset=...`) or `null` — never absolute
   (the serving Host is no longer baked into the links; the P201
   family doctrine every other paginated endpoint owns).

The operator-invisible: the populated-upgrade drill's own truth (the
baseline resolution, the asserted population, the FK-verified refusal
probe), the rung applier's refused-never-stamps verdict, the CI lane's
psql install. The API observables beyond the three: none.


## P315 Addendum — the P314 register's self-audit (2026-12-27, session 638)

TWO consumer-visible refinements (the amend seam's honesty hardening —
same endpoints; no new endpoints, no envelope changes):

1. **THE AMEND REVERSAL'S §11e OVERRIDE PATH** — amending a return
   whose `apportioned_input_tax > 0` now posts the reversal journal
   through the DB layer's period-lock override pair
   (`ledgersg.period_lock_override` + the ticket
   `amend:<return_id>:<reason>`): the reversal INSERT is carried past
   `core.enforce_gst_period_lock` (the P314 app-layer exemption alone
   was defeated at the trigger — `check_violation`), and every
   override emits a dedicated `PERIOD_LOCK_OVERRIDE` audit row (the
   P131 attribution doctrine: the ticket + the write facts — a
   legitimate correction distinguishable by record).
2. **THE SUCCESS LANE'S DISCLOSURE** — the amendments trail's last
   record now carries `apportionment_reversal:
   {"posted": true, "entry_id": ..., "entry_date": ...}` when the
   reversal posts (previously only the SKIP lanes disclosed — the
   happy path was silent, violating the every-lane operator-visible
   doctrine).

The operator-invisible: the drill probe's verbose error verbosity
(the literal SQLSTATE 23503), the applier's per-DB REFUSED verdict to
stderr, the mypy ratchet's closure. The API observables beyond the
two: none.


### The P316 honesty row (2026-12-27, session 640 — operator-visible)

The P315 Addendum's override path has one refinement: the pair is now
DISARMED at the seam's block end (`set_config(..., 'off', true)` +
the ticket cleared). The override's scope is the reversal's own
savepoint only — never the remainder of the request transaction (the
SET LOCAL semantics outlive a savepoint release; the explicit disarm
is the tight invariant). The PERIOD_LOCK_OVERRIDE evidence rows are
unchanged: exactly the reversal's own writes, attributed to the
amend ticket.

## P333 addendum — the typed contracts this wave added or changed (2026-12-30, session 671)

| Endpoint | Change | Contract |
|---|---|---|
| `POST /api/v1/{org_id}/gst/returns/` | the whole period list is ONE atomic unit | an overlap or frequency refusal at any slot rolls back every slot of the request: the body carries `error.details` (e.g. `conflicting_return_id`) on the typed 409 / 400, and NO `gst.return` row is created |
| `POST /api/v1/{org_id}/gst/returns/{id}/` (generate/recompute) | FILED / AMENDED refusal is now the typed **409** | `{"error": {"code": "return_filed_immutable", "message": "…"}}` (was an untyped 400 `validation_error`); the EXPIRED tombstone keeps its 400 `return_expired_immutable` |
| `POST /api/v1/{org_id}/gst/returns/{id}/` and `…/review/` | a date-expired F7 request (past `filing_due_date`, not yet tombstoned) | 400 `f7_request_expired` at compute AND review — the same code `file/` already answers |
| `POST /api/v1/auth/login/`, `POST /api/v1/auth/refresh/`, `POST /api/v1/auth/logout/` | browser cross-site requests are refused | a request whose `Sec-Fetch-Site` header is `cross-site` answers 403 `{"error": {"code": "cross_site_request_refused", "message": "…"}}` and sets no cookie; `same-site` / `same-origin` / header-less API clients are unaffected (the split-host mirror `ledgersg.jesspete.shop` → `ledgersg-api.jesspete.shop` is same-site) |
| `GET /api/v1/{org_id}/peppol/invoice-now-coverage/` | pagination order | rows order by `deadline`, `document_ref`, `direction`, `document_type`, `id` — a stable, non-repeating order across pages |

Apportionment posting (no API shape change): a purchase account whose pro-rata share rounds to 0.00 no longer produces a zero leg, so the GL adjustment is never refused for a tiny-share account (account 1600 equals the filed Box 7); the direct pool counts only `PURCHASE_INVOICE` / `PURCHASE_CREDIT_NOTE` / `PURCHASE_DEBIT_NOTE` lines.

## P335 addendum — the typed contracts this wave added or changed (2026-12-30, session 675)

The P334 follow-through under fresh eyes + the narrow Origin arm (plan:
`docs/REMEDIATION_PLAN_2026-12-30_P335.md`; schema rung unchanged,
v1.2.108).

| Endpoint | Change | Contract |
|---|---|---|
| `POST /api/v1/auth/login/`, `POST /api/v1/auth/refresh/`, `POST /api/v1/auth/logout/`, `POST /api/v1/auth/webauthn/assertion/finish/` | the cross-site guard reads `Origin` (the P333 `Sec-Fetch-Site` arm is unchanged) | a request that is not `Sec-Fetch-Site: same-origin` and carries an `Origin` must be the API's own host (`Origin`'s netloc equals `request.get_host()`) or CORS-allowed — allow-all never refuses; otherwise the explicit list (scheme + netloc, exactly as django-cors-headers compares it) or the regexes. Anything else answers **403** `{"error": {"code": "cross_site_request_refused", "message": "…", "details": {}}}` before the payload is read and sets no cookie. Refused shapes the P333 arm let through: `Sec-Fetch-Site: same-site` + `Origin: https://sibling.<registrable-domain>` (a cookie IS sent on this shape), no `Sec-Fetch-Site` at all + a foreign `Origin` (the pre-16.4 Safari form POST), `Origin: null` (a sandboxed iframe), a case-mismatched allowlist entry (library parity: the comparison is exact). Header-less API clients are untouched; the dev/e2e pair (`http://localhost:3000` → `:8000`) is `same-site` + a listed origin and reaches the view's own 401. |
| `POST /api/v1/{org_id}/gst/returns/{id}/extend-f7-deadline/` | the strict `REQUIRE_FILING_MFA` gate (parity with `file/`) | under `REQUIRE_FILING_MFA` a factor-less PRIVILEGED actor (a role-control-flag holder with no confirmed second factor — inside the enrolment grace too) is refused with the typed **400** `{"error": {"code": "filing_mfa_required", "message": "Multi-factor authentication is required before moving a statutory F7 deadline — …", "details": {}}}`; the row is unchanged. The P334 contract for an MFA-enrolled actor (the typed 403 `mfa_step_up_required`, `details.scope = "filing"`) is unchanged and runs first. The dev/testing profiles keep the `false` default; the production default is `true`, a blank `.env` row means the profile default, and a padded value (`" true "`) parses. |
| the auth views' typed refusals — `POST /api/v1/auth/mfa/`, `/auth/mfa/confirm/`, `/auth/mfa/deactivate/`, `/auth/mfa/step-up/`, `/auth/webauthn/register/begin/`, `/auth/webauthn/register/finish/`, `/auth/webauthn/` (remove), `POST /api/v1/auth/change-password/` | one envelope everywhere | every refusal these views render now carries `details` ALWAYS (`{}` when the refusal has none — the P334 shape the wrapped views already emitted; the 18 hand-rolled arms omitted the key when empty). No code, message or status changes. |
| the seven password re-auth seams (above) | the lane's expired-lock sliver | a re-auth lock whose key outlives its expiry by a few ms (or under app-host clock skew) is no lock: a correct password is accepted instead of the typed 400 `reauth_locked` "Try again in 0 minutes." A wrong password on a cold lane counts (the racer's tally is no longer reset). No copy or code changes otherwise. |
| `POST /api/v1/{org_id}/gst/returns/{return_id}/allocations/{allocation_id}/link-cash/` | envelope only | the typed refusal renders through the shared envelope (`details` always present); no code, message or status change. |

Web tier (no API shape change): the F7 deadline dialog fits a
phone-landscape viewport (`max-h-[85dvh]` + scroll); the drawer's page
behind is `inert` while it is open and its height carries a `vh`
fallback behind the `dvh` rule; the reports step-up lanes reset on an
organisation switch, the extend retry's success closes only its own
dialog, and a second 403 after Verify carries the backend's remedy copy
in the prompt (the UI-only half of the step-up retry — the API's 403
body is unchanged); the login form returns focus to the password field
after `mfa_state_changed`. The Playwright default run is **92** specs
(75 chromium + 17 in the `mobile-nav` project); the full matrix
(`PLAYWRIGHT_PROJECTS=all`) now runs the drawer specs in Firefox, WebKit
and Mobile Safari as well (only Mobile Chrome — the same engine at the
same device as `mobile-nav` — ignores them).


## P340 addendum (2027-01-01) — the audit-register closure wave

Consumer-visible changes (each landed test-first; the typed envelopes are unchanged in shape):

- **Member invite and revoke now sit behind the `role_grants` step-up gate** (`POST /api/v1/{org_id}/members/`, `DELETE /api/v1/{org_id}/members/{membership_id}/`). An MFA-enabled actor without a fresh session-bound window answers the typed `403 mfa_step_up_required` (`details.scope = "role_grants"`) — the same contract `PATCH …/members/{id}/` (the role change) has always carried. A factor-less actor is untouched.
- **Payment creation without allocations and payment void now sit behind the `payments` step-up gate** (`POST …/banking/payments/receive/`, `POST …/banking/payments/make/` with an empty `allocations` list, `POST …/banking/payments/{payment_id}/void/`): the typed `403 mfa_step_up_required` (`details.scope = "payments"`) for a factor-holding, window-less actor. `allocate` already carried the gate.
- **A new organisation's first fiscal year now contains the creation date.** Previously a December (or June, April …) `fy_start_month` created on an earlier month seeded a year that lay entirely in the future and the organisation could not post anything dated today. The non-calendar label keeps its shape (`FY2026-2027` for a December year containing January 2027).
- **`GET /api/v1/health/` answers the documented `503` JSON (status `unhealthy`, database `disconnected`, the `audit_emit` block) when the database is down** — under `ATOMIC_REQUESTS` it used to surface a `500 internal_error` envelope instead.
- **`mfa/confirm/` and recovery-code regeneration no longer depend on a request transaction** for their row locks (no consumer-visible change over HTTP).
- The live-audit harness `apps/web/audit_live_api.py` now pages the fiscal-period list and files the most recent *closed* period; `LEDGERSG_API_BASE` redirects it to any stack.


## P341 addendum (2027-01-01) — the date-rollover wave

No endpoint, envelope or status code changed in this wave. The consumer-relevant notes:

- **Filing into a still-open or future period stays the typed `400 validation_error`** ("cannot file a return whose period is still open …"). The e2e suite's two filing specs now pick a period that has actually ENDED (the latest fiscal year with an ended November; an ended month of the run year) and skip with an explicit reason when a freshly seeded book has none — a January run on a new book reports those two rows as skipped, not failed.
- **The demo-substrate bootstrap (`scripts/bootstrap_demo_substrate_session40.sh`) is now idempotent for the STANDING demo identity.** A re-run against a live stack whose demo address is already verified used to die at the token step ("no verification token … register + resend both silent", or "rejected twice" when a spent token still sat in the log) although the login would have succeeded; a successful login is now accepted as the proof and the ceremony is skipped. A fresh identity still registers → confirms from the backend log → logs in exactly as before.
- The two live-audit harnesses (`apps/web/audit_live_api.py`, `apps/web/audit_zero_filing.py`) read the identity's original default organisation from the access token's `default_org_id` claim and restore it on cleanup; `LEDGERSG_API_BASE`, `E2E_DEMO_EMAIL` and `E2E_DEMO_PASSWORD` point them at any stack.


## P342 addendum (2027-01-01) — the reset-path closure wave

No endpoint, envelope or status code changed in this wave. The consumer-relevant notes:

- **`POST /api/v1/{org_id}/gst/returns/` answers the calm no-op `{"message": "Created 0 return periods", "count": 0, "results": []}` when a return for the requested period already exists** — unchanged behaviour, now documented because the e2e estate met it: a spec that assumes its quiet month is free fails on the second run against a book carrying residue. The demo-substrate compactor now collects GST-return residue (everything but the canonical bootstrap F5), so a reset returns the book to exactly one return.
- **The demo-org resolution convention is restored to the member list's own**: `resolve_org` (the compactor and the reset's VERIFY) skips soft-deleted organisations exactly as `GET /api/v1/organisations/` has since P263 — a demo account whose default membership points at a deactivated organisation no longer resets a dead book.


## P343 addendum (2027-01-01) — the actor-seam and dependents wave

No endpoint, envelope or status code changed in this wave. The consumer-relevant notes:

- **The membership services' `actor` seam is now keyword-only and required at the service layer** (`invite_member` / `revoke_membership` / `change_member_role`). No HTTP behaviour changes — the API's own views have always passed the actor — but any future non-HTTP caller (a management command, a script) that omits it now fails loudly instead of silently skipping the step-up gate and the role-hierarchy guard.
- The demo-substrate compactor's stray-return deletion is hardened for FILED residue (a third PROTECT dependent — the F8 retained-asset rows — plus the append-only settlement ledger and the FILED-return statutory guards, each cleared inside the tool's surgical in-transaction trigger-disable doctrine). A reset book returns to exactly the canonical bootstrap F5.


## P344 addendum (2027-01-01) — the probe-completion and hardening wave

No endpoint, envelope or status code changed in this wave. The notes:

- The browser-probe harness (`apps/web/audit-browser-probe.mjs`) is validated end-to-end: a mobile-viewport login journey with page-error, console-error and API-response capture. Against a local stack it answers 8/8 with zero page errors; its API-capture window now treats the loopback names (`localhost` / `127.0.0.1` / `[::1]`) as the same stack and filters to `/api/` paths. The four `GET /api/v1/auth/me/` 401s it records on a clean journey are the app's expected pre-login and post-logout session probes.


## P345 addendum (2027-01-01) — the full-matrix verification wave

No endpoint, envelope or status code changed in this wave. The note:

- The complete verification matrix was executed in one session on the current tree: the backend suite (6116 rows), the web unit suite (195 files / 1565 rows — executed live for the first time in several waves; the corpus figure holds), the e2e suite (96 rows), both Python audit harnesses and the browser probe. No consumer-visible behaviour changed; the matrix is the baseline the registered rulings stand on.

## P346 Addendum — the tax-code statutory flags (2027-01-02, session 697)

`GET /api/v1/{org_id}/gst/tax-codes/` rows and `GET /api/v1/{org_id}/gst/tax-codes/{tax_code_id}/` now carry two additive boolean fields that the F5 engine and the InvoiceNow coverage ledger already dispatch on:

- `is_reverse_charge` — TRUE for the `RS` / `RS-AT` family (reverse charge on imported services); a reverse-charge line is a statutory InvoiceNow exclusion and is excluded from the apportionment numerator/denominator.
- `is_residual_input_tax` — TRUE for `TX-RE` and the non-claimable `RS` rows (the residual input-tax pool that rides the apportionment recovery rate).

Every existing key is unchanged. The live-audit harness `apps/web/audit_live_api.py` now reads the coverage row status under its real key `submission_status` and exits 1 when any row fails, so a CI lane or the z-sandbox runner can gate on its exit code.

## P347 Addendum — the statutory flags' first frontend consumer + the harness exit contracts (2027-01-02, session 699)

The two additive tax-code flags P346 exposed now have their first frontend consumer: the invoice form's line row renders the statutory nature of the selected code — an `RS` line shows "Reverse charge — the recipient self-assesses GST" and a residual code (the `TX-RE` family) shows "Residual input tax — rides the apportionment recovery", each wired to the tax select through `aria-describedby` (the P86 BCRS hint's pattern). The preview arithmetic is unchanged (the resolved rate still drives it); the hints are observability. No endpoint, envelope or status code changed this wave.

Both standalone audit harnesses now gate on their exit codes: `apps/web/audit_live_api.py` (since P346) and `apps/web/audit_zero_filing.py` (P347) exit 1 when any row fails and exit 2 with a typed message when the `E2E_DEMO_EMAIL`/`E2E_DEMO_PASSWORD` pair is absent — a CI lane can gate on either.
