# REMEDIATION PLAN — P243 — 2026-12-18 (session 500)

## The five-report validation wave (the 2026-12-18 external audit round validated against the codebase; the validated code-level rows landed TDD-first; the dev/demo-posture family IGNORED per the owner's standing instruction)

The head: `7fba05c5` (the owner's landing of the five
`Independent_Code_Review_Audit_Report_2026-12-18_{1..5}.md`
reports — the external round the session-498 record itself
recommended before any production-credential posture). The five
reports' baseline: schema v1.2.81, pytest 4292 · vitest 1316 ·
e2e 86 · census 45/150 — the P242 state, re-validated FIRST on
this environment before any change (the standing doctrine):

- the census probe **45/150 on BOTH live DBs** (44 base tables +
  1 view / 150 policies — the P242 rider's census-HOLD verified);
  the P242 index `uq_filing_break_glass_one_active` present; both
  banners v1.2.81.
- **pytest 4292/4292** (493.1s, the canonical bare invocation
  `apps/backend && .venv/bin/python -m pytest -q`).
- **vitest 1316/1316** (161 files) · **tsc 0** · **eslint 0**.
- **ruff ×3 0** (lint-mechanical + lint-scripts + the bare default
  profile) · **mypy 0/0 + the tests ratchet 3432/3432**.
- **rls_smoke 17/17** as `ledgersg_app` on :8001 (the explicit
  `--backend-log /tmp/daemon-rls_backend.log` channel).
- the env sweep **SWEEP OK** (46/47/0 + 1/2/0) · the Docker
  health self-test **PASS** · the mobile-nav audit **17/17** ·
  the `translate` probe **PASS** (no TailwindCSS v4 bug — the
  source posture: the P23 standalone `translate` fix intact,
  CSS-first `@theme`, no legacy config).
- **e2e:full 86/86** (the 43rd consecutive mobile-nav live proof
  inside, NO TailwindCSS v4 bug).

## The five reports, validated row by row (the disposition register)

Every row of the five reports re-validated against the current
tree. Naming note (report 4's own L03): reports `_18_2` and
`_18_3` both number their findings `LSG17-*` with DIFFERENT
content, and `_18_4`/`_18_5` both use `LSG18-*` — this plan cites
rows as `<report>#<id>` (e.g. `_18_1#M07`) to stay unambiguous.

### IGNORED — the dev/demo-posture family (the owner's standing instruction: the `ledgersg.jesspete.shop` / `ledgersg-api.jesspete.shop` pair is intentionally deployed as a testing/dev/demo environment — do NOT change the z_sandbox dev env settings)

- **C01** (all five reports): the published dev signing-key
  fallback in `docker/run_z_sandbox_tests.sh` + the compose
  `x-dev-env` — the z_sandbox mirror's own config. IGNORED.
- **H01** (all five): internet-facing dev serving, DEBUG,
  plaintext HTTP, `/admin/`, non-Secure cookies — the dev
  profile. IGNORED.
- **H02** (all five): the deterministic shared demo Owner —
  demo credentials. IGNORED.
- **M09/M07/M10** (`_18_1#M09`, `_18_2#M09`, `_18_3#M07`,
  `_18_4`—, `_18_5#M10`): the fixed dev MFA/AP envelope keys in
  `development.py` — the dev profile's own posture. IGNORED.
- `_18_4#M02` (login IP throttling "does not engage"): the
  limiter IS proven live (`_18_3`'s E39: 65 concurrent bad logins
  → 60×401 + 5×429 at the dev 60/min budget); the 14-attempt
  no-429 observation rides the dev budget itself. IGNORED as
  dev posture (production keeps 10/min; the P130 fail-closed
  proxy check landed long ago).
- `_18_2#I02` / `_18_4#H02-arm`: the `ZZ-AUDIT-*` demo-data
  residue — synthetic demo data on the demo mirror. IGNORED.

### FALSE POSITIVE (validated against source — the by-design analysis of `_18_3#I02` / `_18_5#I02` is correct)

- **`_18_2#M10`** (zeroed Box 18/19/20 on a live FILED return):
  the live return belongs to a NON-IGDS org (`igds_verification:
  none`), and `_derive_igds_boxes` (P201's one-gate, verified at
  `return_service.py:107`) deliberately writes the all-zero
  blank for non-IGDS filers — the pre-P201 shape derived
  `box18 = box8` UNCONDITIONALLY at the file seam and the P201
  wave removed exactly that leak ("a non-IGDS org's zeroed pair
  re-leaked at the statutory boundary"). The CHECK escape clause
  is the documented IRAS fifteen-box form doctrine (P111). BY
  DESIGN — no action; the disposition recorded here.

### LANDED THIS WAVE (the validated code-level rows — see ADR-P243)

1. **The same-second cutoff residual + the refresh mint-span
   race** (`_18_1#M01/M02`, `_18_2#M01/M02`, `_18_3#M01`,
   `_18_4`-carried, `_18_5#M01/M02`) — the `token_version` epoch.
2. **The settlement idempotency payload blindness**
   (`_18_1#M04`, `_18_2#M04`, `_18_3#M02-arm2`, `_18_4#M05-arm`,
   `_18_5#M04` — LIVE-VERIFIED by `_18_3` E31: a changed amount
   under a reused key returned the stale row) — the request
   fingerprint + the typed 409.
3. **The settlement reversal DB backstop**
   (`_18_3#M06`, `_18_4#M05` — execution-proven: two REFUND rows
   against one POSTED allocation both committed; `_18_5#M05`) —
   the partial unique index + the typed race-catch.
4. **The break-glass review governance**
   (`_18_1#M05`, `_18_2#M05`, `_18_3#M03`, `_18_5#M06`): the
   self-review refusal, the re-review immutability, the narrowed
   `IntegrityError` catch (SQLSTATE + constraint name — the bare
   catch is verified in source; `_18_4`'s "closed at source" row
   was checked and is wrong: the catch at
   `filing_break_glass_service.py:200` is bare).
5. **The UEN statutory-use gate** (`_18_1#M06`, `_18_2#M06`,
   `_18_3#M05`, `_18_5#M07`) — the org-policy knob (the P208
   four-eyes precedent) + the receipt disclosure.
6. **The UEN sweeper concurrency**
   (`_18_3#M05-arm2`, `_18_5#M08`): `FOR UPDATE SKIP LOCKED` +
   the `AND status = 'PENDING'` guard in
   `core.release_expired_uen_claims()`.
7. **The Storecove `legalEntityId` gap** (`_18_1#M07`,
   `_18_3#M09`, `_18_5#M11`) — the provider-aware
   `is_configured` + the pre-dispatch typed refusal.
8. **The dashboard revenue truth** (`_18_4#M03` — live-verified:
   1,500.00 vs the books' 1,300.00; the credit note not netted,
   `OVERDUE` excluded) — the document-sum fix mirroring the
   aged-report doctrine.
9. **The GST deadline surface's overdue blindness**
   (`_18_4#M04`) — the `filing_due_date__gte=today` bound dropped
   for unfiled statuses + the missing-period disclosure.
10. **The email-verification consume race + the unlock audit
    criticality** (`_18_3#M10`, `_18_5#M13`).
11. **The journal min-lines DB backstop** (`_18_4#L01` —
    execution-proven: a header-only entry and an all-zero-line
    entry committed) — the deferred constraint trigger.
12. **The unknown-param statutory-report confusion**
    (`_18_4#L02` — `?report=balance-sheet` returned a P&L) — the
    strict query-param allowlist on the reports endpoint.
13. **The lifecycle-window bounds** (`_18_1#L03`,
    `_18_2#L03`, `_18_5#L02-arm`) — the boot-time system checks.
14. **The apply-script portability** (`_18_1#M08`, `_18_2#M08`,
    `_18_3#M08`, `_18_5#M09`) — the env-parameterized runner
    (default-parity: env unset → byte-identical behavior).
15. **The doc-truth ring** (`_18_1#L01/L02/L04`,
    `_18_2#L01/L02`, `_18_3#L01/L03`, `_18_4#L03/L04`,
    `_18_5#L01/L04`): the README InvoiceNow claim re-scope (the
    H03 immediate narrowing), the schema banner's 15-box wording,
    the `uen_claim` model docstring (compute-only read), the
    stale `test_lister_default_rung_p177.py` comment, the
    banner `PostgreSQL 16+`/`16` pair, the login autocomplete
    tokens (`_18_4#L05`), the vitest act()/DialogTitle warnings
    (`_18_3#L04`, `_18_5#L03`), the docker skill's stale counts
    (`_18_1#L01` — rides this wave's docker/ deliverables).

### REGISTERED (owner-scope rows — honest, with the reason)

- **H03** (all five reports): the InvoiceNow purchase/non-Peppol
  C5 coverage + IRAS activation — a product-scope wave (the
  accredited-sandbox proof, the coverage ledger, the purchase
  ingestion path). THIS wave lands the claim-narrowing
  (README's "Complete (Phases 1-4)" → the outbound sales-side
  scope statement) so the public claim stops over-promising; the
  FEATURE stays REGISTERED for its own wave.
- **The settlement cash/GL linkage** (`_18_1#M03`,
  `_18_2#M03`, `_18_5#M03`): the `banking.payment` /
  `bank_transaction` / `journal.entry` linkage and the
  DECLARED_SETTLED vs CASH_RECONCILED split — a schema+service
  product wave; the P239 ledger this wave gains the reversal
  backstop + the fingerprint, the cash linkage stays REGISTERED.
- **The web UI surfaces** for the settlement ledger / the UEN
  claim position / the break-glass record (`_18_3#M04`,
  `_18_5#M12`) — the productization wave.
- **The `schema_rung_history` migration ledger** (`_18_1#M08`
  arm 2, `_18_3#M08`, `_18_5#M09` arm 2): the durable
  version/checksum ledger + the held-volume upgrade proof. The
  env-parameterization lands THIS wave; the ledger table (a new
  `core` object → census 45/150 → 46/150) needs its own rung +
  the corpus re-pin family — REGISTERED.
- **The logout access-token survival** (`_18_4#M01`): the ≤15-min
  production window is the documented zero-persistence trade
  (TOKEN_THETH_RUNBOOK's honest blast radius); the dev mirror's
  60-min TTL is the IGNORED dev-posture arm. A session-scoped
  (`sid`-keyed) revocation artifact is the design option —
  REGISTERED with that note. The `token_version` epoch this wave
  makes the security-EVENT side absolute (same-second included).
- **The five-year F7 correction boundary test** (`_18_1#M07`'s
  F7 arm) — a test-only addition for the rerun matrix; the
  service carries the boundary in source. REGISTERED as the
  next test batch.

## ADR-P243 — the decisions (the decision record)

### ADR-1: the `token_version` epoch (the same-second + refresh-race closure)

The five reports converge on the same two defects: (a) the
cutoff predicate's floored strict-`<` lets a same-second mint
survive every one of the seven security-lifecycle events
(`_pre_cutoff`'s own docstring documents it; the P242 module
sleeps 1.1s AROUND the boundary); (b) `_mint_time_cutoff`'s
unlocked re-read leaves the refresh mint-span race (its own
docstring registers the linearisation deferral). The `+1s`
stamp variant REJECTED: it would refuse the breach-corpus
discovery login's own fresh mint (screen_login runs BEFORE
generate_tokens — the P137 availability doctrine would break).
The chosen design — the monotonic per-user epoch:

1. **Schema rung v1.2.82 (census-HOLD: a column adds neither a
   table nor a policy):** `core.app_user.token_version integer
   NOT NULL DEFAULT 0`.
2. **The bump:** `_blacklist_all_user_tokens` (the six-event
   seam) gains `token_version = F("token_version") + 1` in the
   SAME UPDATE (the lock-order change: the app_user UPDATE moves
   FIRST, before the OutstandingToken sweep — see ADR-1b);
   `breach_screening_service._alert_user` (the seventh event)
   gains the same F-increment inside its atomic
   `save(update_fields=[...])`.
3. **The mint:** `generate_tokens` re-reads the user's CURRENT
   `token_version` (one indexed PK fetch — the
   `_mint_time_cutoff` precedent; the in-memory instance may be
   stale after screen_login's bump) and stamps `refresh["tv"]`;
   the discovery login's mint therefore carries the POST-bump
   epoch and SURVIVES (the b3 honest control, byte-unchanged
   journey).
4. **The check:** `CORSJWTAuthentication.get_user` (which
   already reads the user row) refuses the typed 401
   `access_revoked` when `int(payload["tv"]) != user.token_version`
   — a MISSING `tv` claim reads as 0 (the pre-rung token
   back-compat: existing tokens keep working; the first event
   after the rung bumps the row to 1 and they die — fail-closed).
5. **The refresh linearisation (ADR-1b):** `refresh_access_token`
   opens `transaction.atomic()` + `select_for_update()` on the
   AppUser row, consults the cutoff AND the epoch under the
   lock, and mints the successor with the locked row's
   `token_version`. The deadlock ordering: BOTH the refresh
   (app_user → OutstandingToken) and the event seam (now
   reordered: app_user FIRST → OutstandingToken sweep) take the
   same order — the pre-P243 event order (OutstandingToken →
   app_user) was the classic reverse-order deadlock the
   `_mint_time_cutoff` docstring feared; reordering the event
   seam closes it by construction.

The seven events' own suites stay green (their cutoff rows now
ride the stronger epoch — the sleep(1.1) rows keep passing; the
new no-sleep rows pin the closed boundary).

### ADR-2: the settlement integrity pair (the fingerprint + the reversal backstop)

**The fingerprint (`request_hash`)**: `record_allocation`
canonicalises the mutable request fields
(`allocation_type`, `amount`, `payment_date`, `payment_reference`,
`reverses_allocation_id`) and stores `sha256(canonical)` on the
row; the idempotency-first read answers the original row ONLY
for a byte-identical replay; a changed payload answers the typed
`409 idempotency_payload_mismatch` naming the differing field.
Pre-rung rows (NULL hash) answer the original row unchanged
(the honest back-compat — the hash compares only when both
sides carry one). Schema rung: the nullable
`request_hash VARCHAR(64)` column.

**The reversal backstop**: `CREATE UNIQUE INDEX IF NOT EXISTS
uq_settlement_allocation_reverses ON
gst.settlement_allocation (reverses_allocation_id) WHERE
reverses_allocation_id IS NOT NULL` (the P242 precedent's exact
shape for the audit's execution-proven double-reversal) + the
service catch narrowed to SQLSTATE 23505 + the constraint name,
converting the genuine race to the typed
`allocation_already_reversed` (never a 500; any other integrity
error propagates honestly).

### ADR-3: the break-glass review governance

`review_break_glass` gains: (a) the self-review refusal —
`operator.id == record.created_by_id` → the typed
`reviewer_same_as_creator` ("the independent review requires a
different person than the emergency's creator; the operator shell
selects the reviewer with --as-user — an attestation, honestly
labelled"); (b) the re-review immutability — an already-reviewed
row refuses the typed `break_glass_already_reviewed` (the
review evidence never rewrites — the append-only doctrine);
(c) the create catch narrowed to SQLSTATE 23505 +
`uq_filing_break_glass_one_active` (any other integrity error
propagates — the P234 SQLSTATE-narrowing doctrine; the bare
catch's misclassification risk the audits named). The
"operator attestation, not proven independence" wording lands in
the command's own help text + the model docstring (the honest
label `_18_1#M05` asked for).

### ADR-4: the UEN statutory gate (the policy-knob shape — the P208 precedent)

The audits ask that PENDING claims not reach statutory
workflows. The blast-radius reality: EVERY org created with a
UEN through the API lands a PENDING claim (the P240 create
seam) — including the demo substrate org the bootstrap, the
e2e suite, and rls_smoke file returns against (the operator
verification path is a management shell, unreachable from the
API). A default-ON hard gate would break the demo/e2e/sandbox
posture the owner's standing instruction protects. The chosen
design (the `require_four_eyes_filing` precedent verbatim):

1. **The org policy key `require_verified_uen_filing`**
   (default OFF — the P157 registry's own key, description, and
   validator shape).
2. **Knob ON:** `file_return` and the Peppol transmission
   pre-dispatch consult `get_uen_claim_position` and REFUSE the
   typed `uen_claim_unverified` for `PENDING` / effectively-
   `EXPIRED` claims (naming the state + the remedy — the
   operator verification). `VERIFIED` and `LEGACY` (the
   pre-rung bridge) proceed; `NONE` (no UEN) keeps the existing
   empty-UEN behavior.
3. **Knob OFF (the default):** the current behavior — the demo/
   sandbox posture, honestly the "time-bounded, reviewed
   exception" the audits' own remedy language names, now an
   EXPLICIT per-org switch rather than an implicit gap.
4. **The universal disclosure (knob-independent):** the FILED
   return's receipt/detail surfaces the additive
   `uen_claim_status` (the "disclose state on each filing
   receipt" ask) — the statutory artifact records the identity's
   verification state either way.

### ADR-5: the UEN sweeper concurrency

`core.release_expired_uen_claims()` gains `FOR UPDATE SKIP
LOCKED` on the candidate SELECT and `AND status = 'PENDING'` on
the UPDATE's WHERE (two concurrent sweepers can no longer
double-process the same claim: the audit's exact-count test
lands). Function-body-only rung (the census HOLDS).

### ADR-6: the Storecove configuration truth

`OrganisationPeppolSettings.is_configured` gains the
provider-aware arm: for `access_point_provider == "storecove"`,
a missing/blank `access_point_legal_entity_id` reads
`is_configured = False`; the pre-dispatch seam
(`execute_transmission_for_log`) refuses the typed
`peppol_not_configured` NAMING the missing field BEFORE any XML
generation or AP call. Non-Storecove providers unchanged (the
provider-specific validation the audits asked for).

### ADR-7: the dashboard revenue truth (the books-mirror fix)

`query_revenue_ytd` (the `current_turnover` input — the GST
threshold monitor's own headline): the status set gains
`OVERDUE` (an invoice aging past due drops out of the turnover
figure today — the collections-weakest moment undercounts), and
the same-window `SALES_CREDIT_NOTE` total_excl is SUBTRACTED
(the live-verified 1,500-vs-1,300 gap: the books' 1,300 after
the 200 credit note). The fix mirrors `_netted_outstanding`'s
own docstring doctrine ("the surfaces must mirror each other")
— the aged-report twin keeps its per-document flooring (an
outstanding can't go negative), the revenue figure nets
straight (a period's revenue can't be floored per-invoice). The
RED rows: the live shape (invoice + CN → the netted figure) and
the OVERDUE inclusion; the existing dashboard pins re-aimed
in-step.

### ADR-8: the GST deadline surface

`get_upcoming_deadlines` drops the `filing_due_date__gte=today`
bound for the unfiled statuses (DRAFT/COMPUTED/REVIEWED) — an
OVERDUE unfiled return now appears with the additive
`overdue = filing_due_date < today` flag; the response also
carries the additive `missing_periods` disclosure (the expected
periods derived from the org's `gst_filing_frequency` +
`gst_reg_date` with no return row — the audit's arm (b), the
disclosure form). The consumer surfaces (the dashboard's
deadline banner + the reports chips) render the overdue state;
FILED/AMENDED stay excluded.

### ADR-9: the auth-edge hardening

`confirm_email_verification` mirrors `confirm_password_reset`'s
conditional-UPDATE consume (`used_at__isnull=True` + rowcount
proof — the second concurrent click answers `token_used`);
`unlock_member_account`'s `ACCOUNT_UNLOCKED` audit emission
moves to `critical=True` inside the atomic block (an unlock that
cannot write its security evidence rolls back — the P184
doctrine).

### ADR-10: the journal min-lines DB backstop

A DEFERRED constraint trigger on `journal.entry` (AFTER INSERT,
`DEFERRABLE INITIALLY DEFERRED` — the lines land in the same
transaction; the check fires at commit): `COUNT(lines) >= 2 AND
SUM(base_debit) > 0`. The service/serializer gates (≥2 lines)
keep their typed 400s; the DB backstop closes the direct-SQL
class (`_18_4`'s T9/T10 execution proofs: a header-only row and
an all-zero-line row committed clean today). The GC's surgical
two-phase JE delete is a DELETE (the trigger is INSERT-only) —
untouched.

### ADR-11: the reports strict-param guard

The financial-reports endpoint rejects unknown query-param
NAMES with the typed 400 (`unknown_query_param` naming the
offending key + the accepted set) — `_18_4#L02`'s live shape: a
mistyped `?report=balance-sheet` silently answered the default
P&L, a plausible-but-wrong statutory report. The
DRF-wide strict-serializer posture stays REGISTERED (the
broader class); this wave closes the statutory surface the
audit executed.

### ADR-12: the boot-time window bounds

Django system checks (the `ledgersg.E1xx` family) for
`UEN_CLAIM_WINDOW_DAYS` + `FILING_BREAK_GLASS_WINDOW_DAYS`:
the value must coerce to an int in `[1, 365]` — a typo (0,
negative, non-numeric-when-not-default, 99999) fails
`manage.py check` loudly at boot (fail-closed), the defaults
(14/7) pass. The `_window_days()` fallbacks keep their runtime
role for the unset case.

### ADR-13: the apply-script portability (the env-parameterized runner)

The rung-apply family's hardcoded sandbox values move behind
env knobs — `PG_BIN` (default: the current sandbox path, then
`shutil.which("psql")`), `PGHOST` (127.0.0.1), the DB pair
(`PGDATABASE`/`PGTESTDATABASE`, default the current two), and
the password via `PGPASSWORD` (never a literal in the script).
Default-parity contract (the P215 doctrine): env unset →
byte-identical behavior; `tests/security/test_apply_script_portability_p243.py`
pins the default-parity + the env-honour subprocess proofs. The
new `scripts/apply_p243_rung.py` uses the canonical census
query (the `information_schema` shape) — the `_18_3#L03`
divergence (apply script vs docker runner) noted and aligned on
the new script; the historical rung scripts stay as-applied
artifacts.

### ADR-14: the doc-truth ring + the web polish

README's feature-matrix InvoiceNow row re-scoped (the H03
narrowing: "Outbound sales-side Peppol PINT-SG transmission —
the purchase/non-Peppol IRAS C5 coverage is a registered
roadmap item", aligned with the README's own honest §1824
wording); the schema banner's "all 15 primary boxes" wording
gains the 21-box truth (the 15 primary + the LVG/marketplace
and IGDS sections); the `uen_claim` model docstring re-worded
to the compute-only-read doctrine; the stale
`test_lister_default_rung_p177.py` v1.2.67 comment re-aimed;
the schema's `PostgreSQL 16+` header / `16` end-banner pair
unified. The login form gains `autocomplete="username"` /
`"current-password"` (the `_18_4#L05` WCAG/password-manager
row). The vitest warning polish: the banking dialog's missing
`DialogTitle`/`aria-describedby` and the `act()` warnings in the
two flagged suites (`_18_3#L04`).

## The TDD legs (RED first — every module RED on the unmodified tree for exactly its fix rows, controls green)

- **Module A — `tests/security/test_token_version_epoch_p243.py`**
  (the ADR-1 family): a1 the schema row (the column on the live
  test DB + the schema file's §P243 block + the banner pair
  v1.2.82); a2 the mint row (both minting surfaces stamp `tv`);
  a3 the no-sleep same-second row (a token minted and an event
  fired in the SAME wall-clock second — refused; RED on the
  unfixed tree where it survives); a4 the discovery-login
  control (the corpus-hit login's fresh mint survives — b3's
  honest control, byte-unchanged journey); a5 the
  legacy-token control (a `tv`-less token works pre-event,
  dies post-event); a6 the seven-event parametrised bump row;
  a7 the refresh linearisation row (a pre-event refresh token
  refused after the event; the successor minted post-event
  carries the new epoch); a8 the lock-order source pin (the
  event seam updates app_user BEFORE the OutstandingToken
  sweep — the deadlock-order-by-construction row).
- **Module B — `tests/gst/test_settlement_integrity_p243.py`**
  (ADR-2): b1 the schema rows (the `request_hash` column + the
  `uq_settlement_allocation_reverses` index + the banner pair);
  b2 the changed-payload row (same key + different amount → the
  typed 409 `idempotency_payload_mismatch`; RED on the unfixed
  tree which answers 201 with the stale row — `_18_3` E31's
  live shape); b3 the identical-replay control (byte-identical
  retry answers the original row); b4 the fingerprint coverage
  rows (each mutable field's change → the 409); b5 the
  direct-SQL double-reversal row (a second reversal row for one
  POSTED target → IntegrityError at the DB; RED on the unfixed
  tree where both land — `_18_4`'s execution shape); b6 the
  race-catch row (the genuine race converts to the typed
  `allocation_already_reversed`, never a 500); b7 the pre-rung
  NULL-hash back-compat control.
- **Module C — `tests/core/test_break_glass_review_p243.py`**
  (ADR-3): c1 the self-review refusal row (RED on the unfixed
  tree); c2 the independent-review control; c3 the re-review
  immutability row (RED); c4 the narrowed-catch row (a
  non-23505 IntegrityError propagates untranslated — never the
  false `break_glass_already_active`); z the P241/P242 floor
  controls (create/re-emergency/review flows byte-untouched).
- **Module D — `tests/core/test_uen_statutory_gate_p243.py`**
  (ADR-4/5): d1 the knob-ON PENDING refusal at `file_return`
  (RED); d2 the VERIFIED control; d3 the LEGACY control (the
  pre-rung org files — the bridge untouched); d4 the knob-ON
  Peppol pre-dispatch refusal; d5 the knob-OFF control (the
  demo posture, byte-unchanged); d6 the receipt disclosure row
  (the FILED envelope carries `uen_claim_status`); d7 the
  policy-registry row (the key's description/validator shape);
  d8 the sweeper exact-count row (two concurrent sweep calls →
  exactly one release per claim; RED on the unfixed
  double-process shape); d9 the sweeper idempotence control.
- **Module E — `tests/peppol/test_peppol_config_truth_p243.py`**
  (ADR-6): e1 the `is_configured` false-row (Storecove without
  legalEntityId; RED); e2 the all-present control; e3 the
  pre-dispatch typed refusal (naming the missing field, BEFORE
  the XML/AP work — the transmission log never spawns); e4 the
  non-Storecove control.
- **Module F — `tests/reporting/test_dashboard_revenue_p243.py`**
  (ADR-7): f1 the netting row (invoice + CN → the netted
  figure; RED on the 1,500-vs-1,300 shape); f2 the OVERDUE
  inclusion row (RED); f3 the no-CN control (byte-unchanged);
  f4 the aged-report mirror control (the outstanding twin's
  per-document flooring semantics untouched).
- **Module G — `tests/gst/test_deadline_surface_p243.py`**
  (ADR-8): g1 the overdue row (an unfiled return past due
  appears with `overdue: true`; RED on the unfixed
  `__gte=today` bound); g2 the future-window control; g3 the
  FILED exclusion control; g4 the missing-periods disclosure
  row (a monthly org with one FILED period and two unfiled
  expected periods → both named); g5 the deadline banner's
  honest copy row.
- **Module H — `tests/security/test_account_audit_edges_p243.py`**
  (ADR-9): h1 the concurrent verification consume (one winner,
  the loser answers `token_used`; RED); h2 the unlock
  criticality row (an audit-emission failure rolls the unlock
  back; RED); h3 the happy-path controls.
- **Module I — `tests/journal/test_journal_min_lines_p243.py`**
  (ADR-10): i1 the schema row (the deferred trigger on the live
  DB + the §P243 block); i2 the direct-SQL header-only refusal
  (RED on the unfixed tree — T9's shape); i3 the all-zero-lines
  refusal (RED — T10's shape); i4 the balanced-entry control;
  i5 the GC two-phase-delete control (the DELETE path
  untouched).
- **Module J — `tests/reporting/test_reports_strict_params_p243.py`**
  (ADR-11): j1 the unknown-param-name refusal (RED); j2 the
  accepted-params control (`report_type` + the date params);
  j3 the unknown-VALUE refusal control (already typed — the
  pre-existing row re-pinned).
- **Module K — `tests/security/test_window_bounds_boot_p243.py`**
  (ADR-12): k1 the check-id rows (a bad value fails
  `manage.py check` naming the setting; RED); k2 the
  default-pass controls; k3 the boundary matrix (0, −1, 366,
  non-numeric, valid).
- **Module L — `tests/security/test_apply_script_portability_p243.py`**
  (ADR-13): l1 the default-parity rows (env unset → the current
  values); l2 the env-honour subprocess rows; l3 the
  no-literal-password source pin.

### Leg W — the web polish rows (vitest, RED-first where behavior changes)

- The login form's autocomplete tokens (the rendered attributes
  + the existing login-suite rows extended).
- The banking dialog's accessible `DialogTitle`/
  `aria-describedby` + the `act()` warnings in the two flagged
  suites (the `_18_3#L04` polish — no behavior change).
- The dashboard deadline banner's overdue rendering (the ADR-8
  consumer) + the reports chips' overdue state.

### Leg D — the matrix + the corpus + the docs

The full matrix on the remediated tree (both backend daemons
RESTARTED and PROVEN current; the fresh-boot ON_ERROR_STOP
proof against a scratch DB; the rung applied to BOTH live DBs
through `scripts/apply_p243_rung.py` — idempotent, the census
HOLDING 45/150 verified on both): pytest (the expected
corpus-pin family re-pinned in-step) · vitest (+N the web rows)
· tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + the tests ratchet
(the new modules fully annotated) · rls_smoke 17/17 · the env
sweep (no new env keys this wave — the policy knob is an org
setting, not env) · the Docker health self-test (the constants
HOLD 45/150) · **e2e:full 86/86 (the 44th consecutive mobile-nav
live proof, NO TailwindCSS v4 bug)**. The corpus re-pin (the
version-era pins v1.2.81 → v1.2.82, the census pins HOLD) + the
bump (`scripts/bump_status_corpus_p243.py`): backend 4292 →
4292+N, web 1316 → 1316+M, the badge re-aimed; every
corpus-truth surface follows (AGENTS/PAD/CLAUDE/README rows,
TESTING.md, DEPLOYMENT §4/§13, the API guide's 3.99.48
PREPEND, the poster, the docker runner's expect-lines + the
docker README + the z-summary, the z-sandbox SKILL, CHANGELOG
3.99.76). The user-mandated deliverables ride the same wave:
the DEPLOYMENT.md fresh-host step-by-step rewrite, the API
guide's validation, the poster's alignment, the dev-sandbox
SKILL's refresh, the backend Docker quartet (compose,
02-test-db.sh, the orchestrator, the health checker), the
docker/ z-mirror family's refresh, the screenshots (the
session-500 set), the `.env.example` re-verified against the
sweep, the worklog + session_500.md + this plan.

## The acceptance evidence

The no-sleep same-second token dies at its next request on the
remediated tree (the a3 RED row green; the seven events' own
suites green; the discovery-login journey byte-unchanged) · the
changed-payload idempotency retry answers the typed 409
(`_18_3` E31's live probe shape now refused; the identical
replay still answers the original row) · the direct-SQL second
reversal refuses at the DB (the b5 row; `_18_4`'s T-suite shape
closed) · the self-review and the re-review both refuse typed ·
the knob-ON org cannot file or transmit on a PENDING claim (the
VERIFIED/LEGACY/knob-OFF controls green) · two concurrent
sweeper calls release each expired claim exactly once · a
Storecove org without legalEntityId reads unconfigured and the
pre-dispatch seam refuses BEFORE any XML/AP work · the dashboard
revenue equals the books (the 1,500→1,300 shape green; OVERDUE
counted) · the overdue unfiled return surfaces with its flag +
the missing periods disclosed · the header-only and
all-zero-line journal entries refuse at commit · the unknown
reports param answers the typed 400 · a bad window value fails
`manage.py check` at boot · the apply scripts run
env-parameterized with byte-identical defaults · the census
HOLDS **45/150** on both live DBs · **pytest 4292+N/4292+N ·
vitest 1316+M · e2e 86/86** · the register after this wave: RB1–
RB2 + the P243 families CLOSED; H03 + the cash/GL linkage + the
web surfaces + the rung-history ledger + the logout scoping +
the strict-serializer posture stay REGISTERED; the
dev/demo-posture family stays IGNORED per the owner's standing
instruction.

## The detailed ToDo list (the execution order)

| # | Item | Files | Gate |
|---|------|-------|------|
| 1 | §P243 rung + banner pair v1.2.82 (token_version column, request_hash column, the reversal index, the sweeper body, the journal deferred trigger) | database_schema.sql | Module A/B/D/I schema rows; fresh-boot ON_ERROR_STOP proof |
| 2 | apply_p243_rung.py (env-parameterized, canonical census query) + the portability backport on the runner | scripts/ | Module L |
| 3 | The token_version epoch (model field, the six-event seam reorder+bump, the breach-flag bump, both mints, the get_user check, the refresh linearisation) | app_user.py, auth_service.py, breach_screening_service.py, authentication.py | Module A (8 RED rows → GREEN) |
| 4 | The settlement fingerprint + the reversal race-catch | return_service.py, settlement_allocation.py | Module B (7 rows) |
| 5 | The break-glass review governance + the narrowed catch | filing_break_glass_service.py, filing_break_glass_admin.py | Module C |
| 6 | The UEN statutory knob + the receipt disclosure + the Peppol gate | org_policy_service.py, return_service.py, transmission_service.py, xml_mapping_service.py, the receipt serializer | Module D |
| 7 | The UEN sweeper body (SKIP LOCKED + status guard) — rides the rung (item 1) | database_schema.sql | d8/d9 |
| 8 | The Storecove is_configured + pre-dispatch validation | peppol/models.py, transmission_service.py | Module E |
| 9 | The dashboard revenue fix | dashboard_service.py | Module F |
| 10 | The deadline surface (overdue + missing periods) + the web banner | return_service.py, the dashboard/reports consumers, the web rows | Module G + Leg W |
| 11 | The auth edges (conditional consume, critical unlock audit) | auth_service.py | Module H |
| 12 | The boot window-bound checks | config/ (the checks module) | Module K |
| 13 | The reports strict-param guard | reporting/views.py | Module J |
| 14 | The web polish (autocomplete, DialogTitle, act(), the overdue banner) | login page, banking test, the dashboard rows | Leg W rows |
| 15 | The doc-truth ring (README InvoiceNow row, banner 21-box, model docstring, p177 comment, PG banner pair) | README.md, database_schema.sql, uen_claim.py, the p177 module | The doc-truth gates |
| 16 | The corpus re-pin + bump + every corpus-truth surface | scripts/p243_*, AGENTS/CLAUDE/PAD/README/TESTING/DEPLOYMENT/API guide/poster/docker family | The corpus gates (p84/p160/p183/p207/p213/p214/p215) |
| 17 | The user-mandated deliverables: DEPLOYMENT.md fresh-host rewrite, the API guide's P243 validation pass, the poster alignment, the dev-sandbox SKILL refresh, the backend Docker quartet, the docker/ z-mirror family, .env.example verification, the screenshots | docs/, apps/backend docker files, docker/ | The respective truth gates |
| 18 | worklog + session_500.md + this plan + CHANGELOG 3.99.76 | worklog.md, docs/ | — |
| 19 | The full matrix certification + the commit + the SSH-wrapper push | — | The standing gates |
