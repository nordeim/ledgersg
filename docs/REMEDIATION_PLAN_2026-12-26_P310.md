# REMEDIATION PLAN — P310 (2026-12-26, session 629-follow-on): the five new audit reports' repo-side convergence — the revocation backstop, the production key denylist, the apportionment's GL truth, and the display/document truths

The wave's input: **the five new independent audit reports that landed after P309**
(`Independent_Code_Review_Audit_Report_2026-12-26_{1,2,3,4,5}.md`, commits
`bbef4e52` → `5bfd09d5`), every load-bearing repo-side code claim re-verified at
source this session; plus the standing mandate's channel-1 fresh-eyes audit over
the P309 changeset `a3028826` (HOLDS behaviorally — 7 findings, 3 actionable);
plus the P309 register's standing rows (re-validated: rule 4's shape narrowness
stays standing-registered; the UnicodeDecodeError parse-guard lane stays
registered-not-implemented — both dispositions unchanged).

**The input state confirmed first**: P309 fully complete and pushed
(`a3028826`); after it exactly five audit-report commits and the owner's
session-log update — no other code change. The environment survived its tenth
session with one recycle repair (the `pg_notify`/`pg_tblspc`/`pg_logical/
snapshots` subdirectory family recreated — the known recycle class, same
remedy as prior sessions); the census **48/158 on BOTH databases** (the
canonical `_ERA_CENSUS_SQL`); the demo pair login 200; the baseline full suite
5238 collected (the manifest's exact count).

## §0 The validation pass (every audit row re-checked at HEAD before planning)

### The five reports' root-cause set — the validated/dispositioned register

The five reports deduplicate to the same root-cause families. Each row below was
personally re-verified at source this session (file:line + the live probe where
the audit claimed one):

| Root cause | Source verification this session | Disposition |
|---|---|---|
| **H-01 (r4/r5): tokens without `tv`/`sid` skip the epoch + logout-lineage revocation** — `apps/core/authentication.py:130,160`: `if tv is not None:` / `if tv is not None and sid is not None:`; the docstring names the skip deliberate legacy compatibility | **Confirmed** — r4's local-stack proof (wrong-tv 401 vs omitted-claims 200) is exactly what the source says; every platform mint stamps both claims (`generate_tokens` `refresh["sid"]`/`refresh["tv"]`) | **Wave A — the fix** |
| **C-01 repo-side: the production denylist misses the published literals** — `production.py:62-75` `_KNOWN_DEFAULT_KEYS` carries two literals; the runner's published `Z_SANDBOX_SECRET_KEY` fallback (`docker/run_z_sandbox_tests.sh:73`, 63 chars, no `django-insecure` prefix) **passes** the boot gate; r4 verified the live HMAC match | **Confirmed** — the gate's three arms (membership/len-50/prefix) all miss the runner literal | **Wave B — the denylist completion** (the mirror-side rotation stays owner-side) |
| **H-02 (r4; H-03 r5): the F5 apportionment grows Box 7 with NO GL counterpart** — `return_service.py:1464` `box7_input_tax_claimable += apportioned` while the residual pool was capitalized into expense at posting (`journal_service.py` the non-claimable branch); RS seeds `is_claimable=FALSE, is_residual_input_tax=TRUE` (schema:4573+4640); r4's live exhibit: ledger 180 vs Box 7 264.60 = exactly the apportioned 84.60 | **Confirmed end-to-end** — the audit's observed journal (Dr 6310 1090 / Cr 2600 90 / Cr 2100 1000) reproduces from the source exactly; **no apportionment journal exists anywhere** | **Wave C — the schema rung v1.2.102 + the adjustment journal** |
| **H-03 (r4; H-07 r5): the Banking card shows the opening balance as the account balance** — `banking-client.tsx:256` `formatOpeningBalance(account.opening_balance)` as the headline figure; the serializer carries no current-balance field | **Confirmed** | **Wave D — the ledger-derived balance** |
| **M-01 (r4/r5): the tax-invoice PDF prints "UEN: None"** — `invoice_pdf.html:123` and `quote_pdf.html:105` `UEN: {{ org.uen }}<br>` unconditioned | **Confirmed** | **Wave E** |
| **M-02 (r4; r5's M-01 pair): a full tax invoice > S$1,000 can be issued with no SUPPLIER address** — `_validate_full_tax_invoice` (document_service.py:810-870, the P129 gate) checks the CUSTOMER's name + address only; the org model HAS `address_line_1/2` | **Confirmed** | **Wave E** |
| **M-03 (r4; M-02 r5): "invoices overdue" counts supplier bills** — `dashboard_service.py:697-705` `document_type__in=["SALES_INVOICE","PURCHASE_INVOICE"]` under the receivables-framed card + the same pair at the compliance alert (:574) | **Confirmed** | **Wave D** |
| **M-05 (r4; M-03 r5): `_journal_cash_magnitude` queries bank accounts PER ALLOCATION and never nets transfer legs** — `return_service.py:5052-5075`: the `cash_gl_ids` set built inside the per-allocation call; `base_credit` summed with no debit netting → an internal bank-to-bank transfer entry counts as cash paid | **Confirmed** (the register's FIN-01 row re-validated: the minimal netting + the hoist are this wave's measured shape; the fuller evidence-model design stays registered) | **Wave D** |
| **M-06 (r4; M-04 r5): `coverage_position()` is an unbounded read** — the row loop carries no limit | **Confirmed** (the register's bounded-batch row exists, measurement-backed at 10k — re-validated, stays REGISTERED with the measurement; the report surface stays in-period-bounded) | **Registered (unchanged)** |
| **L-01 (r4; L-02 r5): the validation envelope leaks `ErrorDetail(...)` reprs** — `_field_error_summary`'s `str(next(iter(body.values())))` on a nested-dict-first body | **Confirmed LIVE this session**: the demo-org probe's `message` field reads `{0: {'account_id': [ErrorDetail(string='This field is required.', code='required')], …}}` | **Wave E** |
| **L-03 (r4): the tests tree hard-codes port 5432** | Confirmed as the seam family's measured boundary (host+bin seamed; port fixed) | **Registered (P311 seam row)** |
| **A-1/A-2/A-3/A-5 (fresh-eyes over a3028826)**: the dead `ENV_DICT_FILES` list in test_pg_seam_scope_p309.py; the seam-call exemption's DSN-guard asymmetry; **the runbook's stale 5233 rows** (`hostinger_vps_deployment_runbook.md:45,466` — the corpus fossil class recurring); the arithmetic pin's group-3/KeyError lanes | **Confirmed by the subagent (greps + synthetic probes), load-bearing rows re-checked** | **Wave F** |
| The mirror dev-status family (H-01 r1-3/H-06 r4/H-02 r5, breach corpora, demo leftovers, CSP beacon, admin reachable) | The z_sandbox dev/demo environment per the owner's standing instruction | **IGNORED by design** |
| C-02 credential history, branch protection, audit-corpus governance, secret scanning | Owner-side GitHub/registry actions | **REGISTERED owner-side (standing rows unchanged)** |
| H-04/H-05 InvoiceNow period basis + applicability cohorts | The register's tax-owner ruling family (standing) | **REGISTERED ruling-bound** |
| M-03 r1-3 populated-upgrade parity CI; M-04 restore-runbook ON_ERROR_STOP rewrite; L-05 the unlabeled Settings control | Real rows, next-wave scale | **REGISTERED for P311+** |

### The mobile-nav 11-point probe EXECUTED PRE-CHANGE (the standing deliverable)

**11/11 — the 77th consecutive no-Tailwind-v4-bug proof**, live at 375×812
through the real UI login on the freshly minted pair
`p310probe6c9cc6@ledgersg.sg` (register → the outbox's newest token →
verify-email/confirm → login 200). The 11 points: the hamburger
aria-expanded flip ("Close navigation":true), the 8-link drawer + logo
(Dashboard/Invoices/Quotes/Contacts/Ledger/Banking/Reports/Settings), the
computed `transition-property: transform, translate, visibility` (the ASIDE),
the live drawer contract (transform=none, visibility=visible), the Reports
link navigation with auto-close to `/reports/`, Escape, the backdrop edge
coordinate click at (370,405) over the `fixed inset-0` 375×812 layer, the X
button ("Close navigation"), the closed-rest `visibility=hidden`, the backdrop
unmounted-after-close, zero console/page errors.

### The vitest/playwright lanes (the standing instructed suites)

Verified standing: vitest runs (the no-dead-assets smoke 4/4 this session; the
full 1394-file run at the definitive gate), the Playwright suite runs (the 86
canonical runner at the definitive gate). The suites exist and run — the
wave's config surfaces need no churn beyond the corpus counts.

## §1 The waves (every change validated against the codebase first)

### Wave A — the authentication hardening: `tv`/`sid` become REQUIRED claims (H-01)

`get_user()`'s two gates (`authentication.py:130,160`) become unconditional:
a validated access token whose payload carries NO `tv` or NO `sid` answers the
typed 401 `access_revoked` (the message naming the missing claim — "Session
token missing required claims; sign in again."). The refusal is fail-closed on
every lane: missing, non-numeric `tv`, non-string `sid` — one typed refusal
shape. The docstring re-aims: the P243/P251 "a missing claim keeps the legacy
semantics" doctrine is RETIRED (the audit's own counter: the platform's every
mint stamps both claims; a claimless token is either a pre-rung mint past its
hour TTL or a foreign coin — neither is a working session).

**The pins re-aimed in-step** (the doctrine reversal is deliberate, TDD
RED-first): `test_token_version_epoch_p243.py`'s missing-tv rows (:200,:210)
and `test_logout_sid_scoping_p251.py:170`'s `test_missing_sid_keeps_stock_
semantics` assert the NEW refusal (a claimless token is 401 at every
authenticated endpoint). New RED rows: a claimless mint at `/auth/me/`
answers 401 (both the tv-less and sid-less variants). The e2e suite rides the
platform's own mints — unaffected.

### Wave B — the production key-custody gate: the denylist completion (C-01 repo-side)

`_KNOWN_DEFAULT_KEYS` gains the published-literal family so the production
boot gate refuses every key a public repo reader can read: the runner literal
(`ledgersg-z-dev-sandbox-dev-secret-key-change-me-0123456789abcdef`), the
dev-profile SECRET_KEY throwaway, and the compose file's documented dev
literals swept this session. The E097 gate's own shape (membership + len-50 +
prefix) stays; the denylist is the widened arm. **TDD**: the boot-gate test
family (the E097/E098 convention — `tests/security/` boots the production
check with each literal and asserts `ImproperlyConfigured`) — RED first (the
runner literal passes today), GREEN after.

**The runner fallback itself stays untouched** (the open decision §3): the
runner is the z_sandbox docker test environment's own machinery; the
production denylist is the defense line that makes the published literal
unable to ever boot a production profile. The mirror's live key rotation,
session revocation and the Cloudflare Access gating remain the owner-side
rows (the register's standing dispositions).

### Wave C — the GL↔F5 apportionment truth (H-02): schema rung v1.2.102 + the adjustment journal + the reconciliation gate

**C1 — the schema rung v1.2.102**: `journal.entry.source_type`'s CHECK gains
`'GST_APPORTIONMENT'` (the 15th value). The rung family at the established
shape: the `database_schema.sql` CHECK edit + the VERSION CHANGELOG row +
`scripts/apply_p310_rung.py` (the era-gated DROP/ADD CONSTRAINT with the
pre-flight; the census unaffected — a CHECK move changes neither object nor
policy count, the p294/p295 precedent) + the `check_docker_health.py` probe +
the `docker-initdb/02-test-db.sh` first-boot mirror + the DEPLOYMENT §13
ladder row. Both databases take the rung this session.

**C2 — the adjustment journal at the FILING seam**: `file_return`, inside
its transaction, when `apportioned_input_tax > 0`: post ONE entry —
Dr GST-Input (1600) the apportioned total / Cr each expense account that
carried the period's capitalized residual pool, allocated by the account's
share of the pool (largest-remainder so the credits sum EXACTLY to the
apportioned total). `source_type='GST_APPORTIONMENT'`, `source_id=return.id`,
narration `GST apportionment adjustment for return <period>`. Idempotent: an
existing same-(source_type, source_id) entry skips (the filing seam is
once-per-status by construction). The pool composition query mirrors the F5
compute's own residual collection (document lines in the period on residual
codes, grouped by the line's account).

**C3 — the reversal at the amendment seam**: `amend_return` posts the
reversal entry (every leg flipped) for the return's apportionment entry when
one exists — the corrections-are-reversals doctrine, never an edit.

**C4 — the reconciliation standing gate** (the audit's own demanded test):
`tests/security/test_gl_f5_reconciliation_p310.py` — after a FILED return on
a controlled fixture, the ledger's 1600 movements in the period equal Box 7
and the 2600 movements equal Box 6 (the residual-code fixture class: Dr
expense at posting, the 84.60-class apportionment at filing, the ledger
re-classed exactly). RED at HEAD (the ledger misses the apportioned amount),
GREEN after C2.

### Wave D — the display truths (H-03 + M-03 + M-05)

**D1 — the ledger-derived bank balance**: `BankAccountSerializer` gains the
read-only `current_balance` (the GL account's live balance: the journal-line
`base_debit − base_credit` sum on the account, the same source the ledger
page reads) + the web zod schema + `banking-client.tsx`'s headline figure
re-aimed to `current_balance` with the opening balance labeled as such
(`Opening: …`). TDD: the serializer test (the fixture's opening + a posted
receipt → the derived figure), the vitest render test.

**D2 — the overdue split**: `_get_invoice_counts` splits `overdue` into
`invoices_overdue` (SALES_INVOICE only — the receivables card's own framing)
+ `bills_overdue` (PURCHASE_INVOICE); the compliance alert's message names
its population honestly ("N sales invoice(s) overdue for payment" / the
payables pair). The dashboard payload gains the `bills_overdue` key
(additive; the web card consumes the sales figure).

**D3 — the cash-evidence netting + the N+1 hoist**: `_journal_cash_
magnitude`'s bank-account set hoisted OUT of the allocation loop (ONE query
per return, the register's FIN-01 measured minimal shape) + the transfer
netting: a PAYMENT's eligible magnitude = `sum(base_credit) −
sum(base_debit)` over the entry's cash-account lines, floored at zero (a
bank-to-bank transfer's two legs net to zero — internal movements are not
cash paid to IRAS); the REFUND arm mirrored (debits − credits). TDD: the
transfer-entry fixture (a linked journal whose cash legs net zero answers
eligible=0 — RED at HEAD where it answers the full credit leg).

### Wave E — the document truths (M-01 + M-02 + L-01)

**E1 — the PDF UEN conditional**: `invoice_pdf.html:123` + `quote_pdf.html:
105` → `{% if org.uen %}UEN: {{ org.uen }}<br>{% endif %}`. TDD: the
no-org-UEN fixture renders no "UEN: None" line (the PDF render test family).

**E2 — the supplier-address arm of the P129 gate**:
`_validate_full_tax_invoice` gains the org check — a full tax invoice
(>$1,000, GST-registered) refuses typed when the ORG'S `address_line_1` is
blank ("…requires the supplier's address — set it in Settings before
approving."). TDD: the RED row (org with no address + a >$1,000 invoice
approval refuses), the GREEN org-address set.

**E3 — the ErrorDetail flattening**: `_field_error_summary` walks the first
error PATH to a leaf (never `str()` of a nested structure): the message
reads `lines[0].unit_price: A valid number is required.`-shaped plain
strings; the `details.field_errors` body deep-converts every ErrorDetail to
its plain string (a serializer-class leaf-walk). TDD: the live-probe shape
(the nested-dict-first body) asserts a repr-free message — RED at HEAD
(verified live this session), GREEN after.

### Wave F — the fresh-eyes residue + the corpus re-pin

**F1 — the runbook fossil + the standing corpus surfaces**: the
`hostinger_vps_deployment_runbook.md` 5233 rows re-aimed to the P310 counts
(the A-3 fossil — the p228 corpus-pin family's own recurring class; the
runbook joins the corpus re-pin walk). **F2 — the seam-scope file's own
residue**: the dead `ENV_DICT_FILES` list wired to the pin's enforced tuple
(the A-1 divergence lane closes); the seam-call exemption gains the DSN
guard mirroring the env-read narrowing (the A-2 asymmetry — a DSN-shaped
constant under a seam call is NOT exempt; RED-provable synthetically). **F3 —
the arithmetic pin's guard**: the p228 Hostinger pin asserts group 3 ==
the manifest count + the manifest-missing lane answers a clean fail (the
A-5 KeyError guard). **F4 — the standing deliverables**: the five-shot
screenshot set under `docs/screenshots/` (PIL-verify + md5-unique; the
login shot after cookies clear; three desktop 1280×720 + two mobile
375×812), the `.env.example` zero-drift sweep, the vitest + playwright
definitive runs.

**F5 — the corpus re-pin AFTER the definitive runs** (a COUNT-CHANGING
wave): the manifest (the measured backend count, vitest/e2e recomputed,
badge, wave P310, session_log, the P310 note); the runner expect-lines ×3;
the version cells (3.132.0 / 2.86.0 / 2.196.0 family); the CHANGELOG
3.132.0 entry; the API guide's P310 Addendum; the poster's cells + sprint
label + plan links; the docker family's count rows + the rung brief; the
Hostinger targets + the runbook rows; DEPLOYMENT (the expect line + the §13
ladder row v1.2.102); TESTING.md; the dev-sandbox SKILL's P310 notes;
`worklog.md` + `docs/session_629.md` + `docs/session_630.md`.

## §2 The gate matrix (the definitive runs)

pytest (bare, `--reuse-db --no-migrations`) — the measured count
**zero-skip** (the new rows: the H-01 refusal pins, the denylist boot-gate
family, the C4 reconciliation gate, the D1/D2/D3 service tests, the E1/E2/E3
tests, the F2/F3 pin riders); vitest (the web surface changed: the bank-balance
card + the overdue card row → the count moves, re-measured); e2e **86/86**
(the canonical minted-credentials runner — the platform mints carry both
claims so Wave A is inert to them); `tsc --noEmit` 0; `eslint` 0; `npm audit`
0 high (both modes); `make lint` ×3 0; `make lint-mypy` 0/0 + the tests
ratchet re-measured (the touched files annotated); `make warnings-ratchet`
0/0; census **48/158 both DBs** (the rung's CHECK move is census-blind; the
v1.2.102 banner verified via the rung stamp); `make schema-parity` PARITY ×11
(the fresh-vs-live catalogs — the CHECK arm verified present on both);
rls_smoke 17/17; the corpus pin series green post-re-pin; screenshots
PIL-verified 5/5 md5-unique; badge recomputed from the observed trio.

## §3 Open decisions (the operator's standing delegation — my recommendations, taken)

1. **The runner fallback stays; the production denylist widens** — the
   published literal must be unable to boot a PRODUCTION profile (Wave B),
   while the z_sandbox test machinery (the runner + its zero-knob contract)
   stays untouched per the owner's standing env instruction. The mirror's
   key rotation + session revocation remain owner-side register rows.
2. **The claimless-token refusal reuses the `access_revoked` family code**
   — one 401 shape the frontend already handles (logout/re-login); the
   message names the missing claim. The P243/P251 permissive pins re-aim
   deliberately (the doctrine reversal the audits demand — the never-weaken
   doctrine holds: the gate STRENGTHENS).
3. **`GST_APPORTIONMENT` is an honest new source_type** — riding `MANUAL`
   or `YEAR_END` would launder the statutory posting's provenance; the rung
   is the p294/p295-precedented CHECK move.
4. **The apportionment credit rides the pool's own expense accounts
   pro-rata** (largest-remainder) — the residual was capitalized into those
   accounts at posting; the reversal class returns to exactly where it sat.
5. **The minimal cash-netting shape over the full evidence-model design**
   (the register's FIN-01 full design stays registered; this wave lands the
   measured fix the audits demanded: the hoist + the signed netting).
6. **Registered for P311+**: the populated-upgrade parity CI gate (M-03
   r1-3), the restore-runbook fail-closed rewrite (M-04 r4), the port seam
   (L-03 r4), the unlabeled Settings control (L-05 r4, needs identification),
   the CSP beacon row (L-04 r4, mirror-env), the coverage_position
   bounded-batch row (unchanged register), the fresh-eyes A-7 raw env-read
   DSN idiom residual.
7. **Django 6.1 stays skipped; z-mirror stays owner-side; the dev/demo
   posture warnings stay ignored by design; the AgentMail credentials stay
   staged by design.**
