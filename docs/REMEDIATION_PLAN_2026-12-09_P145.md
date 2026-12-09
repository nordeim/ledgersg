# Remediation Plan — P145: the FILING-GATE QUARTET + the LOCKOUT HARDENING batch (the two 2026-12-09 audits' High rows — audit 1's H-01/H-02/H-03-disclosure/H-04 + M-03/L-01/L-09; audit 2's M-01) — code-only, NO schema change (v1.2.35 holds, the census UNCHANGED at 39/129/34)

> **Date:** 2026-12-09 · **Sprint:** P145 · **Session:** 300
> **Source register:** the two new independent audits
> (`docs/Independent_Code_Review_Audit_Report_2026-12-09_1.md` —
> the MFA/GST deep-dive, commit `12da3656`; and
> `docs/Independent_Code_Review_Audit_Report_2026-12-09_2.md` —
> the Six-Axis comprehensive pass, same commit). This session
> re-cloned the repo (the workspace had been reset — the
> FULL-WIPE shape), rebuilt the environment on all four legs
> (PG 17 via `docs/setup_pg_z.sh` + roles + BOTH databases at
> v1.2.35 — the census **39/129** verified on both; Redis 7.2.5
> from source; the backend venv; node_modules + chromium-1208
> re-pulled; both dev servers daemonized; the demo substrate
> bootstrapped — login 200), and reproduced every standing
> baseline EXACTLY before any change: backend **2522** (59.46s) ·
> vitest **1005/1005** · tsc 0 · eslint 0/0 · ruff 0 tree-wide ·
> mypy ratchet **683/823** · mobile-nav **17/17 (the verdict
> #107: NO TailwindCSS v4 bug)** · the translate probe PASS · the
> env sweep zero drift.
>
> **The audits' validation at HEAD `ce716fe6` (this session, every
> named row re-read at source):** audit 1's H-01/H-02/H-03/H-04,
> M-01/M-02/M-03/M-04/M-06/M-07/M-08/M-10, L-01, L-09 all
> **CONFIRMED** at the cited locations (three imprecisions found,
> all in the findings' favor: `webauthn_remove_view` ALSO lacks
> `@ratelimit` — M-03 is broader than stated; the M-04 docstring
> characterization is imprecise but the oracle stands; the H-01
> SQL-twin note inverts the divergence — `gst.compute_f5_return`
> EXCLUDES RC from its Box 1 (uncalled legacy twin), the Python
> path is the live truth). Audit 2's H-01/H-02/H-03, M-01/M-06
> **CONFIRMED**; its **M-07 is PARTIALLY CONTRADICTED** — a
> 12-month rolling revenue monitor EXISTS
> (`dashboard_service.query_gst_threshold_status`, the
> `GET /reports/threshold/` endpoint, SAFE/WARNING/CRITICAL at
> 70%/90% of S$1M) but `gst.threshold_snapshot` (the DDL's
> evidence/alerting table) is ORPHANED — no writer, no alerting;
> the remediation shape is "wire the existing table", not
> "build a monitor".

**The design doctrine:** this sprint is CODE-ONLY — no schema
rung (v1.2.35 holds; the census UNCHANGED at 39/129/34), no
new tables, no new columns. The deliverables are the two
audits' High rows that are fixable without a schema rung or a
product decision, executed TDD RED-first, plus the UI disclosure
half of audit 1's H-03. Everything needing a schema rung
(structured filing declaration, payment tracking, Box-13 DB
CHECK), a product decision (mandatory `filing_reference`,
org-level MFA policy, the pre-auth oracle trade-off), or a
feature build (F7 assist view, turnover snapshot wiring) rides
the §4 forward register with the audits' own ordering.

## 0. The validation ledger (this session's re-validation at HEAD `ce716fe6`)

| ID | Sev | Status | This session's re-validation |
|---|---|---|---|
| audit 1's H-01 (RC value in the partial-exemption ratio + De Minimis) | High | OPEN — this sprint | CONFIRMED at source. `calculation_service.py:313-320` adds RC purchases to `box1` AND `box14` (the IRAS-required Box 1 inclusion); `return_service.py:331-337` feeds `taxable = box1 + box2` straight into `compute_apportionment` and `:371-376` into `compute_de_minimis` — `box14` is never subtracted from the basis (it appears in the services only at init/accumulate/allow-list/store). The RS seed routes RC input tax to the residual pool (`database_schema.sql:3786-3795`) — the inflated ratio directly drives Box 7. The audit's executed probe: 50%→67%; De Minimis False→True. **Test churn pinned:** `tests/gst/test_rc_apportionment_p120.py:237-250` asserts the RC-inclusive behaviour (box1 10500.00, rate 70) — the fix REWRITES those expectations (IRAS-correct: taxable 5500/total 10000 → 55%), and the twin-parity note (`gst.compute_f5_return` — uncalled legacy) is registered in §4, not this sprint. |
| audit 1's H-02 (a DRAFT / open / stale return can be filed; the period locks) | High | OPEN — this sprint | CONFIRMED at source. `return_service.py:56` — `FILEABLE_STATUSES = frozenset({"DRAFT", "COMPUTED", "REVIEWED"})`; `file_return` (`:467-618`) checks ONLY the status — no `period_end` gate, no staleness gate. The UI (`reports-client.tsx:605`) disables File only when `status === "FILED"` and mutates with `{ returnId }` alone (`:611-612`). **Churn census:** every test caller files from COMPUTED/REVIEWED on 2024 periods — the gate triplet lands with ZERO existing-test movement expected (any movement is a live find). |
| audit 1's H-03 (FILED is self-attested; the boundary is disclosed nowhere) | High | the disclosure half — this sprint | CONFIRMED at source. `filing_reference` is optional (`return_service.py:413`, `serializers.py:546` allow_blank) and persists to `iras_confirmation` (`:595`); the hook comment says "file with the IRAS" (`use-reports.ts:263`); no myTax/Corppass disclosure exists in README/DEPLOYMENT/PAD. **This sprint ships the disclosure half** — the filing confirmation dialog (the myTax transcription boundary + the optional acknowledgement input), the honest toast/comment copy, and the docs rows. The mandatory-reference API break (a product call) rides §4. |
| audit 1's H-04 (WebAuthn pre-check rejects counter-0 authenticators → lock-out) | High | OPEN — this sprint | CONFIRMED at source. `webauthn_service.py:462-470` — the pre-check `if counter <= row.sign_count:` fires for a synced counter-0 passkey (`0 <= 0`), raising `webauthn_sign_count_stale` before the library's own spec-correct rule (the library only treats a non-increasing counter as clone evidence when either counter is non-zero); registration stores `sign_count or 0` (`:241`); `login_user` gates such users into `webauthn_required` (`auth_service.py:214-218`) — the never-succeeding ceremony. Fix: the spec-correct guard `(counter > 0 or row.sign_count > 0) and counter <= row.sign_count`. |
| audit 1's M-03 (password-verification endpoints bypass the lockout; change-password has no rate limit) | Medium | OPEN — this sprint | CONFIRMED and BROADER: four sites verify passwords without the P101 lockout accounting (`webauthn_service.begin_login:309-311`, `mfa_service.deactivate:250-255`, `webauthn_service.remove_credential:546-550`, `auth_service.change_password:391-392`); TWO views lack `@ratelimit` (`change_password_view` at `views/auth.py:268-270` AND `webauthn_remove_view:983-985` — the audit named only the first). Fix: the shared `verify_password_with_lockout()` helper (the login_user shape — F() increment, threshold lock, ACCOUNT_LOCKED audit) at all four sites + the two `@ratelimit` decorators + the two new knobs. |
| audit 1's L-01 + audit 2's M-01 (TOTP `==` compare; 40-bit recovery codes; no case/space normalisation; no digit validation) | Low/Medium | OPEN — this sprint | CONFIRMED at source. `mfa_service.py:104` (`==` on the code), `:231` (`token_hex(5)` — 40 bits, unsalted sha256), `:153` (no case/space normalisation — uppercase entry always fails); the serializer fields (`serializers/auth.py:45-60`) carry no `RegexField`/`max_length`. Fix: `hmac.compare_digest`, `token_hex(16)` (128-bit), the upper()/strip() normalisation, `RegexField(r"^[0-9A-Fa-f-]{6,64}$")`-shape validation on the recovery field + the 6-digit pin on the TOTP field. |
| audit 1's L-09 (password-reset confirm race — two concurrent submissions can both succeed) | Low | OPEN — this sprint | CONFIRMED at source. `auth_service.py:659-663` reads the row without a lock; `:674-678` checks `used_at`; `:713-714` writes a plain save — the check-then-set window. Fix: the conditional consume (`UPDATE … SET used_at=now() WHERE id=… AND used_at IS NULL`, rowcount == 1) inside the atomic. |
| audit 2's H-01 (MFA opt-in only) · H-02 (no myTax seam — structured declaration) · H-03 (DNC manual) · M-02 (free-text evidence) · M-04 (F7 operator-supplied) · M-05 (no parity gate) · M-06 (corpus fails open silently) · M-07 (orphaned snapshot table) | High/Med | FORWARD (§4) | All confirmed at source (the M-07 nuance above). Each needs a schema rung (JSONB declaration columns, DNC evidence field, threshold-snapshot writer + alerting), a product decision (role-scoped MFA enforcement with grandfathering, F7 assist semantics), or a CI/feature build (parity fixtures, corpus gauge). The audits' own remediation order puts them behind this sprint's High rows. |
| audit 1's M-01 (UV never required) · M-02 (non-atomic MFA state) · M-04 (pre-auth oracles) · M-05 (enrollment without re-auth) · M-06 (no session revoke; user-wide step-up) · M-07 (no review/filer segregation) · M-08 (Box 13 negative) · M-09 (partial-exemption subset) · M-10 (payment tracking; snapshot orphan) · M-11 (amend semantics docs) · M-12 (org MFA policy) · L-02..L-10 · I-01..I-03 | Med/Low/Info | FORWARD (§4) | Confirmed at source (M-08's service-clamp half and M-07's code half are code-only candidates for the next sprint; M-10's `pay_return` raises unconditionally at `return_service.py:828`; M-04 needs the decoy-compatibility design the audit's own fix text implies; the doc-reconciliation rows I-01/I-02 ride the standing docs batch). |

## 1. The design (the legs, RED-first)

### A. The RC-excluded apportionment basis (audit 1's H-01)

`generate_f5` computes the ratio basis from the IRAS-correct
taxable supplies: **RC imported services/LVG (Box 14 value) and
the marketplace-overlay values (Boxes 15/16) are excluded from
the numerator and denominator** of the residual-input-tax
apportionment formula and from the De Minimis "taxable supplies"
(IRAS e-Tax Guide "GST: Partial Exemption and Input Tax Recovery"
(6th ed.), N1 under the formula; "GST: Taxing imported services
by way of reverse charge" (2nd ed.), fn to §4.1.4). The fix lands
at the ONE basis-construction site — the pure functions
(`compute_apportionment`, `compute_de_minimis`) are untouched:

```python
# IRAS: RC imported services/LVG (Box 14) and the marketplace
# overlays (Boxes 15/16) are excluded from the apportionment
# formula's taxable supplies and the De Minimis basis.
ratio_taxable = (
    gst_return.box1_std_rated_supplies
    - (gst_return.box14_reverse_charge_supplies or Decimal("0"))
    - (gst_return.box15_electronic_marketplace or Decimal("0"))
    - (gst_return.box16_lvg_marketplace or Decimal("0"))
    + (gst_return.box2_zero_rated_supplies or Decimal("0"))
)
```

…fed to BOTH `compute_apportionment(taxable=ratio_taxable, …)`
and `compute_de_minimis(taxable=ratio_taxable, …)` (the same
basis — the two functions share it today and stay sharing it).
Box 1 itself is UNCHANGED (the RC value stays in Box 1 — the
IRAS F5 box rule; the audit's probe verified the code is right
to add it there). The pinned P120 test's expectations are
REWRITTEN to the IRAS-correct figures (taxable 5500, rate 55) —
a deliberate expectation change, documented in the test's own
comment.

### B. The filing-gate triplet (audit 1's H-02)

Three typed refusals land in `file_return`, under the row lock,
pattern-matching the two precedent gates (the P108 review gate,
the P125 fallback gate):

1. **`FILEABLE_STATUSES = frozenset({"COMPUTED", "REVIEWED"})`** —
   a DRAFT (never-computed) return can no longer be filed; the
   shell-with-zeros class is closed. The message tells the filer
   to compute first (the same actionable shape as the P108 gate).
2. **The open-period refusal** — filing is refused while
   `timezone.localdate() <= gst_return.period_end` (the SGT
   date-line doctrine — `timezone.localdate()`, never
   `date.today()`): the period's books are still open; the typed
   message names the first fileable day.
3. **The staleness refusal** — refused when any document or
   journal entry DATED in the period was written after
   `computed_at` (`InvoiceDocument`/`JournalEntry` with
   `document_date`/`entry_date` in the period and
   `updated_at > computed_at`): the filed figures must match the
   books at filing time; the typed message tells the filer to
   recompute. (The audit's own shape: "refuse when any
   document/journal dated in the period is newer than
   `computed_at`".)

### C. The filing-confirmation dialog + the myTax boundary disclosure (audit 1's H-02 UI half + H-03's disclosure half)

`reports-client.tsx`: the **File** button becomes disabled unless
`status === "COMPUTED" || status === "REVIEWED"` (matching the
service gate); the click opens a confirmation dialog that states
(1) the action records the filing in LedgerSG and **locks the
period**, (2) LedgerSG does **not** submit to IRAS — the filer
transcribes the figures into the myTax Portal and records the
acknowledgement, (3) an optional acknowledgement/reference
input riding the existing `filing_reference` hook field. The
toast copy is honest ("marked as filed — record the myTax
acknowledgement"); the misleading hook comment is fixed. The
vitest suite gains the dialog's tests (renders from the File
click; the disclosure copy; the reference input riding the
mutation; cancel). No API contract change — the hook already
carries `filing_reference`.

### D. The WebAuthn counter-0 rule (audit 1's H-04)

The pre-check at `webauthn_service.py:462-470` gains the
spec-correct guard — the counter rule only fires when EITHER the
stored or the new counter is non-zero:

```python
if (counter > 0 or row.sign_count > 0) and counter <= row.sign_count:
```

Synced counter-0 passkeys (iCloud Keychain, Google Password
Manager) pass `0 <= 0`; a genuine clone of a counting
authenticator still refuses (5 <= 5). The library's own check
below (the pinned `webauthn==3.0.1`) enforces the identical
spec rule — the pre-check stays as the typed-code mapper.

### E. The shared lockout-aware password verifier + the two missing rate limits (audit 1's M-03)

A module-level `verify_password_with_lockout(user, password)` in
`auth_service.py` — the `login_user` shape factored out (the
locked-account pre-check with the minutes, the F() increment on
failure, the threshold lock + `ACCOUNT_LOCKED` audit, the
consecutive-window reset on success) — consumed by the four
bypassing sites: `webauthn_service.begin_login`,
`webauthn_service.remove_credential`, `mfa_service.deactivate`,
`auth_service.change_password`. The two unprotected views gain
the standing decorator shape:
`change_password_view` → `@ratelimit(key="user_or_ip", rate="config.ratelimits.change_password_user", block=True)`
and `webauthn_remove_view` → the
`config.ratelimits.webauthn_remove_user` pair; the two knobs
(`CHANGE_PASSWORD_RATELIMIT_USER = "5/minute"`,
`WEBAUTHN_REMOVE_RATELIMIT_USER = "5/minute"`) join
`config/settings/base.py`'s ratelimits class AND
`.env.example` (the env-sweep zero-drift gate).

### F. The recovery-code + TOTP-input hardening (audit 1's L-01 + audit 2's M-01)

`token_hex(16)` (128-bit codes, unchanged sha256-at-rest +
single-use semantics — existing codes keep working, new
enrolments mint the longer form); `hmac.compare_digest` on the
TOTP compare; the recovery-code input normalisation
(`strip()` + `upper()` before the digest — spaced/mixed-case
entry stops failing); the serializer fields gain
`RegexField(r"^\d{6}$")` on the TOTP code and a
`max_length`+charset pin on the recovery field.

### G. The conditional reset-token consume (audit 1's L-09)

`confirm_password_reset` consumes the row conditionally — the
`UPDATE … SET used_at=now() WHERE id=… AND used_at IS NULL`
shape with the rowcount check — closing the two-concurrent-
submissions window while keeping every typed refusal message
unchanged.

### H. The test suites (RED-first, all of them)

- `tests/gst/test_rc_excluded_ratio_p145.py` — the RC purchase
  + exempt sales fixture asserting the RC-excluded rate; the De
  Minimis-stays-False-where-only-RC-inflates case; the
  sales-only zero-regression pin; the Box-1-unchanged pin (the
  RC value stays in Box 1).
- `tests/gst/test_filing_gate_triplet_p145.py` — file-from-DRAFT
  refused; file-before-period-end refused (a period ending
  tomorrow); file-after-period-end allowed; the stale-compute
  refusal (a document written after `computed_at`); the clean
  recompute-then-file path still files.
- `tests/security/test_webauthn_counter_zero_p145.py` — the
  (0,0) assertion accepted; the (5,5) refusal; the (6,5) pass
  (the counter increases).
- `tests/security/test_lockout_verifier_p145.py` — 5 wrong
  `change-password` calls lock the account; the wrong password
  at `begin_login`/`deactivate`/`remove_credential` increments
  the same counter; the correct password resets the window; the
  two new ratelimit knobs exist in the settings class and
  `.env.example`.
- `tests/security/test_recovery_code_hardening_p145.py` — the
  new codes are 128-bit (32 hex chars); mixed-case/spaced entry
  consumes the row; the TOTP field rejects non-6-digit input;
  the TOTP compare rides `compare_digest` (the source-shape
  static pin).
- `tests/security/test_reset_token_consume_p145.py` — the
  conditional consume (the second concurrent submission gets
  the typed `token_used` refusal).
- The vitest batch — the filing-confirmation dialog suite
  (`reports/__tests__`): renders on File click, the myTax
  disclosure copy present, the reference input rides the
  mutation, the File button gated to COMPUTED/REVIEWED, cancel
  dismisses.

### I. The documentation batch

The corpus manifest bumped FIRST (backend **2522 → 2522+N**;
web_unit **1005 → 1005+M**; e2e UNCHANGED at 85; badge
**3612 → 3612+N+M**) + the six pinned surfaces; the CHANGELOG
P145 row; the API guide's version head + the P145 addendum (the
three new typed filing refusals + the changed FILEABLE_STATUSES
contract + the two new ratelimit knobs — an API-consumer-visible
behaviour change, honestly documented); the PAD version head +
the filing-gate row; the CLAUDE head; the DEPLOYMENT §7 numbers
+ the filing-gate note; both posters (the P145 row + the
numbers); the sandbox skill §7/§8 numbers + this session's
full-wipe note; the `.env.example` re-verified (the two new
knobs); the screenshots (the session-300 canonical 8 + the
sprint's own surface — the filing confirmation dialog); the
worklog entry + the session log.

## 2. The work items (TDD, RED-first)

- **A —** the H-01 suite written FIRST, run RED against the
  RC-inclusive basis; the P120 expectation rewrite documented
  in the same commit.
- **B —** the H-02 triplet suite written FIRST, run RED (all
  three refusals fail against the ungated `file_return`).
- **C —** the vitest dialog suite written FIRST, run RED
  against the one-click File surface.
- **D/E/F/G —** each suite RED first, then the implementation.
- **H —** the full-suite backstop: pytest ×2 (**ZERO
  existing-test movement** expected — the churn census says
  every existing filing test rides COMPUTED/REVIEWED on closed
  2024 periods; any movement is root-caused before proceeding);
  vitest (the +M dialog suite); e2e:full ×2 (85/85 — the
  reports e2e journey re-validated against the new dialog
  before the round).
- **I —** the docs batch (the manifest FIRST) + the
  screenshots + the worklog + the session log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2522+N**, the corpus gate 4/4 green inside
both rounds) · vitest **1005+M/1005+M** · e2e:full **85/85 ×2**
· tsc 0 · eslint 0 errors / 0 warnings · ruff 0 tree-wide ·
mypy ratchet **≤683/823 ZERO growth** · rls_smoke **13/13 as
ledgersg_app** · the Docker static gates (the standing set —
the gates are code-level, the contained backend carries them)
· the doc-truth gates · the env sweep (the two NEW knobs —
zero drift after the `.env.example` rows land) · the mobile-nav
probe (the verdict #108 re-run — 17/17) · the translate probe
(sequential) · the screenshots pixel-verified (the canonical 8 +
the sprint's own surface) · **schema v1.2.35 UNCHANGED** (the
header/census pins — no rung this sprint).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **Audit 2's H-01 + audit 1's M-12** — role-scoped MFA
   enforcement (the `require_mfa_for_roles` org setting, the
   grandfathering window, the typed `mfa_enrolment_required`
   refusal) — a schema rung + a product decision.
2. **Audit 2's H-02 + M-02** — the structured filing declaration
   (JSONB: boxes filed, filer, timestamp, myTax confirmation,
   the computed-snapshot hash) replacing free-text notes — a
   schema rung; the myTax API evaluation ADR.
3. **Audit 1's H-03 remainder** — the mandatory
   `filing_reference` (the API break; the format validation) —
   a product decision on strictness.
4. **Audit 1's M-01** — passwordless UV required (the decoy-shape
   compatibility design).
5. **Audit 1's M-02** — the MFA-state atomicity sweep
   (`select_for_update`/`F()`/conditional consume across
   `_record_wrong_code`, `_consume_recovery_code`,
   `verify_login_code`, `step_up`, `confirm_enrollment`) + the
   threaded two-clients-one-code test.
6. **Audit 1's M-04** — the pre-auth oracle decision (decoy for
   locked/flagged accounts at begin, or the documented accepted
   disclosure).
7. **Audit 1's M-05/M-06 + audit 2's M-06** — enrollment
   re-auth, the MFA-lifecycle session revoke (the
   `_blacklist_all_user_tokens` reuse), the jti-bound step-up
   window, the extended seam census, the breach-corpus health
   gauge + the production boot assertion.
8. **Audit 1's M-07** — the review/filer segregation (the ≥2
   `can_file_gst` members census shape).
9. **Audit 1's M-08** — the Box-13 service clamp + the negative
   override rejection (code-only candidate) and the DB CHECK +
   GL-account sourcing (schema rung + feature).
10. **Audit 1's M-09/M-10/M-11 + audit 2's M-07** — the
    partial-exemption extensions (reg-33/35, incidental,
    longer-period adjustment), the `gst.threshold_snapshot`
    wiring (the existing monitor + the orphaned evidence table),
    the payment-tracking schema rung, the amend-semantics docs
    alignment.
11. **Audit 2's M-03/M-04/M-05** — the verified-email gating,
    the F7 assisted-draft view, the GST preview↔server parity
    CI gate.
12. **Audit 1's L-02..L-10** — the challenge-kind filter, the
    totp RLS NULL-org branch, the quarterly-anchor consistency,
    the whole-dollar presentation set, the historical rate
    seeds, the attributable-RC code, the debit-note direction,
    the schema-conformance twin alignment
    (`gst.compute_f5_return`'s Box-1 divergence), the
    ATOMIC_REQUESTS partial-write lint.
13. **Audit 1's I-01/I-02/I-03** — the PAD metric
    reconciliation, the docs-index/archive pass, the
    independent-verification note.
