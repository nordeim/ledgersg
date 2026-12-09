# REMEDIATION PLAN — P160 (2026-12-12, session 330)
## The P159 lint debt + L-03's SELECT residual + L-05's Boxes 9-12/Box-4/validators residual + I-04's late flag + I-05's box-routing characterization — the honest-gate repair + the pre-auth MFA read hardening + the F5 whole-dollar completion + the dashboard late flag + the routing fixture pass

| Item | Value |
|---|---|
| Input | The P159 plan's §6 forward register + the session-329 record (the owner's saved log of the P159 sprint at `15340f64`, pushed and verified) + audit reports 1/2 (2026-12-09) re-read at source on the tree at `38a6f467` (the owner's session-log commit + the wrapper default fix) + this session's fresh validation: **M-02 (audit 2) is CLOSED by P151** (v1.2.40's structured filing declaration — the JSONB column, the SHA-256 snapshot, the `{box, computed, filed, reason, filer, at}` overrides array, the query surface — `return_service.py:937-975`; the register row was stale) and **M-05 (audit 2) is CLOSED by P152** (the shared fixture `docs/parity_fixtures/gst_parity_p152.json` + the two-side suites `apps/web/src/lib/__tests__/gst-parity.p152.test.ts` [3 tests] + `tests/gst/test_gst_parity_p152.py`); the LIVE residuals validated at source this session: L-03's SELECT half (`database_schema.sql:6542-6546` the bare `current_org_id() IS NULL` SELECT branch on `totp_device` + the identical `webauthn_credential` shape at `:6759-6763`; the login path runs with BOTH GUCs NULL — `tenant_context.py:100-110` sets them empty on the login-class paths, so `current_user_id() = user_id` can never match and the bare NULL-org branch is the ONLY policy that admits the login gate's read at `auth_service.py:202`); L-05's residual (`serializers.py:298-317` `_WHOLE_DOLLAR_BOXES` covers 1/2/3/4/5/13/14/15/16/17/21 — Boxes **9-12 absent**; `get_filing_amounts` truncates Box 4 independently rather than the sum of the truncated 1+2+3; no cross-box validators on the override path); I-04 (`serializers.py:211-214` `days_until_due` exists, no `is_late`/overdue flag); I-05 (the box-routing branches at `calculation_service.py:340-384` — the SALES/PURCHASE arms, the claimable/`residual/RC routing — have NO fixture-backed characterization pass; the OVR/customer-accounting codes are NOT in the catalogue, so the honest scope is the characterization of the EXISTING branches + a register row) |
| Base | `38a6f467` (the owner's session-log commit over the pushed-and-verified `15340f64`) |
| Doctrine | TDD RED-first per leg; the smallest correct increment; `skills/` excluded from checking/testing/compilation; the refusal-to-invent doctrine; the audit's own fix text is the spec — "Add `current_user_id() = user_id` to the NULL-org branch" (L-03, the SELECT half the register names) + "document the pre-auth SECURITY DEFINER alternative" (the webauthn finish's credential-id read, inherently pre-identification), "Extend the set; compute Box 4 presentation as the sum of truncated boxes; add cross-box validators on override" (L-05), "a due-date reminder + late-flag on the returns dashboard would be cheap and high-value" (I-04), "a focused follow-up pass over `calculation_service.get_f5_box_amounts` box-routing branches with fixture-backed expectations" (I-05). **The honest-gate repair is THIS sprint's own finding**: the P159 verification line said "ruff 0" but the tree at base carries **15 ruff errors — all from P159's own additions** (7×E501 on the lockout-marker comments in `auth_service.py`, 4×S603 + E501/S603/S607 in the four P159 test files); the P159 session ran the mechanical selector (which excludes E501/S603/S607) and reported it as the bare `ruff check .` gate. A gate nobody can fail honestly is not a gate — the debt is cleared FIRST, and the verification matrix below names the exact invocation |
| Standing gate at base | pytest **2883** (re-run this session: the bare `pytest -q` invocation — `pytest tests/` misses the app-level dirs, the 2465 trap) · vitest **1070/1070** (re-run this session) · tsc 0 · eslint 0 · ruff **15 errors at base** (the debt this sprint clears; the mechanical gate stays 0) · mypy ratchet **486 normalized classes** (the §8a-quater basis, re-measured on a cleared cache this session, reproduced exactly) · e2e:full **86/86** · rls_smoke 13/13 · the corpus gate 4/4 (the manifest 2883/1070/86, badge **4039**) · mobile-nav 17/17 (verdict #119: NO TailwindCSS v4 bug) · translate PASS · env sweep zero drift |

---

## 0. The validation ledger (this session's source-verified status — the register re-validated at `38a6f467`)

### The forward register, re-read at source this session

1. **M-02 (audit 2)** — "Override and amendment evidence lives in free-text
   `notes`... add a JSONB evidence column... `{box, computed, filed, reason,
   filer, at}`". **CLOSED by P151** (v1.2.40): the structured filing
   declaration is written ONCE at the FILED transition (`return_service.py`'s
   `filing_declaration` — the 21 boxes as filed, the computed snapshot with
   its SHA-256, the structured overrides array with EXACTLY the audit's
   field set, the empty amendments array, the myTax confirmation). The
   P159 plan's forward register named it without re-reading the P151 rung —
   this plan retires the row as verified-closed.
2. **M-05 (audit 2)** — "the frontend GST preview ↔ server computation parity
   rests on discipline, not a gate... add a parity test batch (fixed invoice
   fixtures → preview == recompute) and run it in CI". **CLOSED by P152**: the
   shared fixture `docs/parity_fixtures/gst_parity_p152.json` feeds BOTH the
   web suite (`gst-parity.p152.test.ts`, 3 tests over `calculateFromLines` +
   `GST_FRACTION`) and the backend suite (`test_gst_parity_p152.py` over the
   server's own engine) — a drift between the preview arithmetic and the
   server recompute fails vitest. The P159 register row is retired as
   verified-closed.
3. **L-03 (audit 1)** — "`totp_device` RLS lets any auth-namespace request
   (`current_org_id() IS NULL`) SELECT/UPDATE every user's row; RLS is
   therefore not an isolation layer there (ORM filters are the only guard).
   Add `current_user_id() = user_id` to the NULL-org branch for UPDATE;
   document the pre-auth SECURITY DEFINER alternative". Validated at source:
   the **UPDATE/INSERT halves are CLOSED** (v1.2.36/F-07 — both carry
   `AND core.current_user_id() = user_id`, pinned by
   `test_mfa_rls_write_policies_p147.py`). The **SELECT half is LIVE**:
   `rls_select_totp_device` (`database_schema.sql:6542-6546`) reads
   `core.current_org_id() IS NULL OR core.current_user_id() = user_id` —
   and the login path (`/api/v1/auth/login/`) runs with **both GUCs empty**
   (`tenant_context.py:100-110` — the login-class paths carry no context at
   all), so the NULL-org branch admits EVERY row and the ORM filter at
   `auth_service.py:202` (`TotpDevice.objects.filter(user=user, ...)`) is
   the only guard. The identical shape rides `webauthn_credential`
   (`:6759-6763`) and `webauthn_challenge`/`totp_recovery_code`.
   **The design tension this plan resolves**: the login gate's read is
   POST-identification (the user object exists; the email+password verdict
   already happened) — so the honest hardening is to SET the user GUC on
   the login path's own transaction before the device read (the
   organisation-creation flow's own `set_config` precedent,
   `organisation_service.py:82`), then drop the bare NULL-org branch from
   the SELECT policy: the policy becomes `core.current_user_id() = user_id`
   alone. The webauthn finish's credential-id read
   (`webauthn_service.py:514`, `WebauthnCredential.objects.get(credential_id=...)`)
   is INHERENTLY pre-identification (the credential id IS the identity
   being proven) — the audit's own remedy for that shape is the documented
   SECURITY DEFINER alternative, registered forward, not forced.
4. **L-05 (audit 1)** — "Whole-dollar presentation covers Boxes
   1/2/3/5/13/14/15/16/17/21 but IRAS: only Boxes 6 and 7 carry cents;
   'all other boxes' are whole dollars (Boxes 9-12 omitted; Box 4 shown to
   2 dp though IRAS derives it from entered whole-dollar boxes). No
   cross-box checks (15-17 ⊂ Box 1; 9 ⊂ Box 5; 10-12 ⊂ Box 7). Fix: extend
   the set; compute Box 4 presentation as the sum of truncated boxes; add
   cross-box validators on override." Validated at source: P146/F-05 added
   Box 4 to `_WHOLE_DOLLAR_BOXES` (whole dollars — the myTax auto-sum
   doctrine) but Boxes **9-12 remain absent** (`serializers.py:298-317`);
   Box 4 truncates its own 4dp figure rather than summing the truncated
   1+2+3 (a $999.99+$0.99+... set of components can present a Box-4 the
   myTax form would not show — the myTax auto-sum derives it from the
   truncated components); the cross-box containment checks exist NOWHERE
   (neither at override-time nor at review-time). The IRAS literal text
   ("only Boxes 6 and 7 carry cents; all other boxes are whole dollars")
   makes Boxes 9-12 (the scheme/manual boxes — imports under schemes,
   tourist refund, bad-debt relief, pre-registration input tax) whole-
   dollar boxes in the FILING presentation. The residual legs: extend the
   set to 9-12, derive Box 4's filing figure as the sum of the truncated
   1+2+3, and add the override-path cross-box validators (15-17 ⊆ Box 1;
   9 ⊆ Box 5; 10-12 ⊆ Box 7 — as WARNINGS in the filing envelope, never
   blocks: the IRAS forms allow legitimate edge cases the filer must
   attest, e.g. a bad-debt relief that exceeds the period's taxable
   purchases).
5. **I-04 (audit 2)** — "Late-filing penalties/interest are not computed.
   Out of scope for the engine (IRAS assesses them), but a due-date
   reminder + late-flag on the returns dashboard would be cheap and
   high-value." Validated at source: `days_until_due` exists on the LIST
   serializer (`serializers.py:211-214`, positive = days remaining); there
   is no `is_late`/overdue flag anywhere on the returns surface. The
   cheap-and-high-value shape: a derived `filing_late` boolean on the
   detail + list serializers (quiet on FILED/AMENDED — a filed return is
   never late; live on the unfiled statuses past the due date) + the web
   dashboard badge. NO penalty arithmetic (the refusal-to-invent doctrine:
   IRAS assesses penalties — the flag only says "past due, unfiled").
6. **I-05 (audit 2)** — "Customer-accounting and OVR reverse-transaction
   coverage beyond Box 14 was not sampled. Recommend a focused follow-up
   pass over `calculation_service.get_f5_box_amounts` box-routing branches
   with fixture-backed expectations." Validated at source: the routing
   arms at `calculation_service.py:340-384` (SALES → supply_box 1/2/3 +
   Box 13 + the ES33 reg-33 split + Box 6; PURCHASE → Box 5 + Box 7
   claimable-only + the residual pool + the RC Box-14/1/6 composition)
   are covered only through the per-sprint suites (P95/P106/P109/P120/
   P156/P158 each pinned their own branch). No single fixture-backed
   CHARACTERIZATION pass walks every branch against one fixture set. The
   OVR (Overview of Retail) and customer-accounting scheme codes are NOT
   in the catalogue (`database_schema.sql` §14e: SR/ZR/ES/ES33/ESN33/OS/
   DS/ME/IM/RS/RS-AT... no OVR row) — the audit's "OVR coverage" is a
   sample-coverage gap, not a live bug: the honest scope is the
   fixture-backed characterization of the EXISTING routing (a table-driven
   pass: one fixture document per routing branch, the expected box
   composition asserted) + the forward register row for the OVR scheme
   itself (a deliberate catalogue decision the owner must make — the IRAS
   GST: Simplified Payback Scheme for Retailers transition ended; the code
   is retired in current IRAS guidance).

### The design decisions (the open questions, resolved)

- **Why fix the ruff debt before the legs** — the P159 verification matrix
  claimed "ruff 0" while the tree carried 15 errors from the sprint's own
  additions. The mechanical gate (the closed-class selector) is honestly 0;
  the bare `ruff check .` (the `make lint` target) is not. Executing new
  legs on top of a dishonest gate compounds the debt — Leg A clears it
  first and the verification matrix names BOTH invocations.
- **Why the S603/S607 in tests get per-file-ignores, not rewrites** — the
  four P159 test files run `python scripts/atomic_error_lint_p159.py` and
  `git` subprocesses BY DESIGN (they are gate-running tests; the S603
  "untrusted input" reading is the ruff heuristic's false positive on a
  test tree). The repo's own convention is the per-file-ignores block
  (`"**/tests/**" = ["S105", "S106", "S108"]` exists at
  `pyproject.toml:131-133`); S603/S607 join it scoped to the test trees.
- **Why the L-03 remedy is the GUC-set + policy-drop, not SECURITY
  DEFINER** — the login gate reads the device AFTER the email+password
  verdict: the user is identified; the read is a post-identification
  read that merely runs in a no-context transaction. Setting
  `app.current_user_id` on the login path (the organisation-creation
  flow's own `set_config` precedent) lets the SELECT policy carry ONLY
  the owner conjunct — the bare NULL-org branch dies, and the RLS layer
  becomes the isolation layer the audit names ("RLS is therefore not an
  isolation layer there"). The recovery-code and challenge tables ride
  the same treatment (all three are read post-identification on their
  pre-auth paths). The webauthn finish's credential-id read stays on the
  documented register (the SECURITY DEFINER alternative) — the credential
  id IS the identity claim.
- **Why cross-box validators are WARNINGS, not typed refusals** — the
  IRAS F5's own guidance permits figures the containment checks would
  flag (the bad-debt relief box against the period's taxable purchases;
  the pre-registration claim against the input tax). A hard refusal
  invents a rule IRAS does not state; the honest shape is the additive
  `warnings` array on the file/override path (the P135 envelope
  doctrine: count + consequence + remedy) that the filer sees before the
  myTax transcription.
- **Why the late flag is derived, not stored** — `filing_due_date` is
  already stored and immutable per the return's lifecycle; the flag is
  pure instance arithmetic (`filing_due_date < today AND status not in
  the filed set`), zero queries, the `days_until_due` precedent's own
  shape. A stored column would need its own rung + a recompute trigger
  for a fact derivable at read time.
- **Why I-05 is a characterization pass, not new routing** — the audit's
  words: "a focused follow-up pass... with fixture-backed expectations".
  The routing is correct per the per-sprint pins; the gap is the single
  table-driven walk. The OVR row is registered forward (a catalogue
  decision the owner makes; the IRAS scheme is retired).

---

## 1. Leg A — the honest-gate repair: the P159 lint debt (NO production change)

**RED first** — `tests/security/test_lint_gate_honesty_p160.py`:
- `ruff check .` (the `make lint` invocation) exits 0 — the tree is clean
  under the gate the P159 verification claimed;
- the mechanical selector stays 0 (both invocations in one suite);
- the per-file-ignores block gains S603/S607 scoped to `**/tests/**` —
  the gate-running tests' subprocess shapes are the documented allowance.

**GREEN** — the 7 E501 marker comments re-wrapped (the `# atomic-commit-intent:`
message preserved verbatim, the line folded at the 100-col limit); the 4
E501/S603/S607 test-file lines re-wrapped or noqa'd with the reason; the
per-file-ignores entry.

## 2. Leg B — L-03's SELECT residual: the pre-auth MFA read hardening (schema rung v1.2.44, POLICY-ONLY)

**RED first** — `tests/security/test_mfa_rls_select_policies_p160.py`:
- the SELECT policies on `totp_device` / `totp_recovery_code` /
  `webauthn_credential` / `webauthn_challenge` carry NO bare
  `current_org_id() IS NULL` branch (the static source gate, the P147
  suite's own convention);
- a no-context connection (`set_config` both GUCs empty) reads ZERO
  rows from all four tables (the live-DB proof);
- a user-scoped connection reads exactly its OWN rows (the login gate's
  post-identification shape);
- the login path itself boots: the full login flow with a confirmed TOTP
  device still passes the mfa_required gate (the GUC-set integration —
  the `login_user` service path sets `app.current_user_id` before the
  device read, the organisation-creation `set_config` precedent);
- the recovery-code consume + the challenge reads on the pre-auth paths
  still work (the same GUC-set at their seams);
- the P147 write-policy conjuncts are untouched (the regression pin);
- the header carries `Version:    1.2.44` + the changelog row (the rung).

**GREEN** — schema rung **v1.2.44 POLICY-ONLY** (the census UNCHANGED — no
table, no column, no function): the four SELECT policies drop the bare
NULL-org branch, leaving `core.current_user_id() = user_id` alone; the
login-path GUC-set at `auth_service.py`'s device read (and the
recovery/challenge seams); the version-pin family re-pinned in-step
(24 files); the §13 ladder step; the p91/p110/p141/p154 gates ride.

## 3. Leg C — L-05's residual: the F5 whole-dollar completion + the Box-4 derivation + the cross-box validators (NO schema change)

**RED first** — `tests/gst/test_f5_whole_dollar_completion_p160.py`:
- `_WHOLE_DOLLAR_BOXES` gains Boxes 9-12 (the static set pin);
- a fixture return with Box 9 = 1234.56 presents "1234" in
  `filing_amounts` (cents dropped toward zero, the ROUND_DOWN doctrine);
- Box 4's filing figure is the SUM of the truncated Boxes 1+2+3 (the
  myTax auto-sum doctrine: a 999.99 + 0.99 + 0.00 component set presents
  Box 4 as 1000, never the truncated 1000.98 → 1000);
- the exact 2dp figures stay in `boxes` (the subledger truth unchanged);
- the cross-box validators: an override filing with Box 15 > Box 1, or
  Box 9 > Box 5, or Box 10/11/12 > Box 7 carries the additive
  `warnings` array entry (count + consequence + remedy, the P135
  envelope shape) — quiet at zero, never a refusal;
- the clean filing stays warning-free (the zero-warning pin).

**GREEN** — the set extension + the Box-4 sum derivation in
`get_filing_amounts` + the validator helper on the file/override path.

## 4. Leg D — I-04: the returns-dashboard late flag (NO schema change)

**RED first** — `tests/gst/test_filing_late_flag_p160.py`:
- an unfiled return past `filing_due_date` carries `filing_late: true`
  on the LIST + DETAIL surfaces (pure instance arithmetic, the
  `days_until_due` precedent);
- a filed return is never late (FILED/AMENDED quiet);
- an unfiled return before the due date is not late;
- a return with no due date is not late (the DRAFT shape);
- the web dashboard badge renders the late state (the vitest row).

**GREEN** — the derived `filing_late` SerializerMethodField on both
serializers + the web dashboard badge.

## 5. Leg E — I-05: the box-routing characterization pass (NO production change)

**RED first** — `tests/gst/test_f5_box_routing_characterization_p160.py`:
- one fixture document per routing branch: SR/9% SALES → Box 1 + 13 + 6;
  ZR SALES → Box 2 + 13; ES SALES → Box 3 + 13; ES33 → the reg-33 split;
  SALES CREDIT NOTE → the sign-nets; DS → Box 15-row semantics per the
  catalogue (supply_box 15 the deemed-supply rows); TX PURCHASE → Box 5
  + Box 7 claimable; the residual pool code → Box 5 + the residual, never
  Box 7; RS → Box 14 + Box 1 + Box 6 + Box 5 + Box 7-claimable (the
  attributable row, the P158 shape); the PDN/PCN netting (the P158 buyer
  side); the IGDS pair on an approved org (the Box-18/20 derivation);
  the OVR ABSENCE pin (the catalogue carries no OVR row — the registered
  forward decision, pinned so a future row lands deliberately);
- every row asserts the FULL box composition (the table-driven walk,
  the audit's own "fixture-backed expectations").

**GREEN** — nothing: the routing is correct per the per-sprint pins; the
characterization IS the deliverable (the audit's "focused follow-up
pass"). Any row that fails is a live bug promoted to its own leg.

## 6. Forward (registered, not executed)

1. **The webauthn finish's SECURITY DEFINER alternative** (L-03's own
   registered remedy for the credential-id read — the pre-identification
   shape; a deliberate decision for the owner).
2. **The OVR scheme catalogue decision** (I-05's forward half — the IRAS
   Simplified Payback Scheme is retired in current guidance; adding the
   code is a product decision, not a bug fix).
3. **The filing checklist UI** (audit 2's H-02 medium-term: transcribe →
   confirm → attach the myTax receipt — a web-surface sprint).
4. **The F7 assisted-draft view** (audit 2's M-04: pre-fill the proposed
   revised figures as drafts the operator confirms box-by-box).
5. **The remaining ruff E501 register** (the scripts/ tree's registered
   non-mechanical remainder — the P61 register stands).

## 7. The verification matrix (the sprint's standing gate)

pytest **2883 + the new suites** (Leg A's honesty gate, Leg B's select-
policy suite, Leg C's whole-dollar suite, Leg D's late-flag suite, Leg E's
characterization suite — first full run clean) · vitest **1070/1070 + the
dashboard-badge row** · tsc 0 · eslint 0 · **ruff 0 under BOTH invocations**
(the bare `ruff check .` AND the mechanical selector — the honest gate) ·
mypy ratchet **486 normalized classes HELD** (zero new classes) · e2e:full
**86/86** · rls_smoke 13/13 · the corpus gate 4/4 (the manifest + badge
recomputed in-step) · mobile-nav 17/17 (verdict #120 expected) · translate
PASS · env sweep zero drift · the Docker batch gates PASS (the sprint
touches NO Docker file — the p110/p141/p154 pins hold at v1.2.44/39/129)
· the fresh-load honest (schema rung v1.2.44 POLICY-ONLY — the census
UNCHANGED at 39/129/34; a v1.2.43 host re-runs the four CREATE POLICY
blocks per the §13 ladder step).
