# Remediation Plan — P135: the warning-envelope propagation (audit 2's H-03's envelope legs + M-05's canonical-host warning pair + audit 1's I-03's issuance-duty disclosure)

> **Date:** 2026-12-08 · **Sprint:** P135 · **Session:** 281
> **Source register:** the two 2026-12-08 independent audits (committed
> `b8e097fc`, both auditing HEAD `314620ed` = the P127 tree;
> re-validated finding-by-finding in the P128 plan's §0 ledger; the
> P129–P134-relevant rows re-validated in those plans' §0 ledgers).
> This sprint executes the P134 forward register's executable remainder:
> audit 2's **H-03's envelope legs** (the export/consumer propagation +
> the recompute-time hard warning — the High residual's last executable
> surface), audit 2's **M-05** (the canonical-host pair's UI half — the
> origin-mismatch warning), and audit 1's **I-03** (the 30-day
> tax-invoice issuance-duty disclosure):
>
> - **Audit 2's H-03's envelope legs (High residual).** "Fix: propagate
>   the count into every export/consumer, recompute-time hard warning for
>   FX rows, RED-first FX filing test from COMPUTED, filer-runbook note."
>   **The prior legs re-verified standing this session:** the count on the
>   row + the compute log + the serializer's bare int (P120), the web F5
>   panel note (P124), the REVIEWED filing gate + the SGD-only backfill
>   rung (P125) — and the from-COMPUTED filing test **already exists**
>   (`test_fallback_filing_gate_p125.py::
>   test_plain_filing_of_fallback_rows_from_computed_is_refused` — that
>   leg is closed; re-verified). **The remaining gap (this sprint):** the
>   API envelope's warning semantics — the serializer surfaces the count
>   as a bare int; an API consumer (any non-web client — the CLI operator,
>   the integration partner) gets no actionable warning; the audit's
>   "recompute-time hard warning" is today a logger-only line. The fix
>   rides ONE seam: the detail serializer's existing `warnings` list
>   (the P108/E statutory-warnings surface) gains the fallback entry —
>   every consumer of the serializer (detail GET / generate POST / file
>   POST / review / pay envelopes) carries it. Plus the filer-runbook
>   note (DEPLOYMENT).
> - **Audit 2's M-05 (Medium).** "Host-split refresh-cookie quirk
>   documented, not eliminated (disclosed) … Fix: canonical host per env,
>   UI origin-mismatch warning." **This session's re-validation:** the
>   quirk re-confirmed at this tree — `api-client.ts:25` defaults the API
>   base to `http://localhost:8000` (the canonical `localhost` form);
>   opening the app at `http://127.0.0.1:3000` puts the page on a
>   DIFFERENT site (`127.0.0.1` ≠ `localhost` — the port is irrelevant
>   to SameSite; the hostname form is not), so the SameSite=Lax refresh
>   cookie from the API is dropped on XHR — the SPA survives on the
>   in-memory token and the cold-reload session appears to expire
>   (the P127 disclosure). The `.env.example` documents the canonical
>   pair; **no runtime guard exists** (grep: no origin/hostname-mismatch
>   surface in the web app). **This sprint ships the UI half:** a
>   dev-shape origin-mismatch warning (the http-guard: production
>   https shapes never fire) + the DEPLOYMENT dev-runbook
>   canonical-host note.
> - **Audit 1's I-03 (Informational).** "Not verified: the IRAS
>   requirement to issue a tax invoice **within 30 days** of the time of
>   supply, and the display of any cash discount offered. I did not find
>   an enforcement point…" **This session's re-validation:** confirmed —
>   grep over `apps/invoicing` finds no 30-day issuance surface; the
>   issuing act is the APPROVED transition (P100/A18: the legal number
>   lands at approval; `approved_at` persists the issuance timestamp);
>   the tax point carries the P108 fallback semantics
>   (`tax_point_date or issue_date`). **The executable half:** the
>   issuance-duty disclosure — the invoice detail serializer gains the
>   statutory `warnings` surface (mirroring the GST serializer's P108/E
>   shape) with the 30-day entry computed at read time (zero DDL, zero
>   extra queries). **The cash-discount half is registered forward
>   honestly:** no invoice-level cash-discount field exists in the data
>   model (schema grep: line-level `discount_pct`/`discount_amount`/
>   `total_discount` only) — the prompt-payment cash-discount display
>   needs a product decision + a schema rung + form + PDF surface; not
>   fakeable as an "enforcement point".
>
> **No schema rung this sprint (deliberate):** all three legs are
> read-time computed surfaces — zero DDL on any table, zero new columns;
> schema stays **v1.2.30** (35 domain objects / 117 policies unchanged);
> the standing version pins hold as-is.
>
> **Baseline reproduced before any change (this session — the sandbox
> kept the full tree + PG 17 + both DBs at v1.2.30 + the venv +
> node_modules + chromium; all four services up: PG 5432, Redis 6379,
> backend :8000 health 200, web :3000):** backend **2292** (61.62s) ·
> vitest **945/945** (156.61s) · tsc **0** · eslint **0 errors / 0
> warnings** · ruff **0 tree-wide** · mypy ratchet **683≤823**
> (`scripts/mypy_ratchet.py` with the backend venv — the canonical
> invocation) · env sweep **zero drift** · mobile-nav **17/17 — the
> NINETY-FIFTH consecutive verdict: NO TailwindCSS v4 bug**.

## 0. The validation ledger (this session's re-validation of the three P135 findings at the P134 tree)

Re-checked finding-by-finding at HEAD `ce0acd3a` (the P134 tree + the
user's session-log commit) before planning:

| ID | Sev | Status at P134 | This session's re-validation |
|---|---|---|---|
| audit 2 H-03 (envelope legs) | High (residual) | OPEN — this sprint | **The consumer census (every surface re-read):** (1) the count on the row — `gst.return.legacy_fallback_rows` (P120, schema-verified); (2) the compute-time `logging.warning` (return_service.py:341-354 — read in full); (3) the detail serializer's **bare int** (`gst/serializers.py:447-450` — read in full); (4) the web F5 panel note (P124 — `reports-client.tsx:786-794` re-verified); (5) the REVIEWED filing gate (return_service.py:502-512 — read in full); (6) the from-COMPUTED RED test (**already closed** — `test_fallback_filing_gate_p125.py:106` re-verified); (7) the DB-trigger trail (`trg_audit_gst_return` — schema-verified, the FILED transition + the count's persist both land in the trail); (8) the audit-log CSV (rides the trail's changed fields — the P127/M-07 companion disclosure). **The gap confirmed:** the serializer's `warnings` list (the P108/E statutory surface — the partially-exempt note + the reg-28 note, read in full) carries NO fallback entry; the generate/file/review/pay envelopes therefore carry the count with no warning semantics — the audit's "recompute-time hard warning" is log-only, invisible to API consumers. The filer-runbook note: absent from DEPLOYMENT (grep-verified). Confirmed. |
| audit 2 M-05 | Medium | OPEN — this sprint | The P127 disclosure re-verified: `api-client.ts:25` — `API_BASE_URL = process.env.NEXT_PUBLIC_API_URL \|\| "http://localhost:8000"` (the canonical `localhost` form, read in full); the refresh call rides the same base (:321); the `.env.example` documents the dev pair `localhost:3000 ↔ localhost:8000` AND the e2e override block documents the `127.0.0.1` alias trap (read in full). **No runtime mismatch guard exists** (grep over `apps/web/src`: zero origin/hostname-mismatch surfaces). The audit's fix names two halves: "canonical host per env" (the config/docs half — the canonical pair IS documented; this sprint adds the explicit dev-runbook note + the template one-liner) and the "UI origin-mismatch warning" (the code half — this sprint's component). Confirmed. |
| audit 1 I-03 | Informational | OPEN — this sprint | The 30-day duty: grep over `apps/invoicing` returns zero issuance-window surfaces (the audit's own "did not find" re-verified at this tree). The issuing act pinned: `transition_status`'s APPROVED branch (document_service.py:615-646, read in full — P100/A18: the legal number lands at approval; `approved_at`/`approved_by` persist there; both approve surfaces — `InvoiceApproveView` and `InvoiceDocumentStatusView`'s APPROVED branch — return `InvoiceDocumentDetailSerializer(document).data`, views-verified). The tax point semantics: `tax_point_date or issue_date` (the serializer's P108 fallback, read in full). The invoice detail serializer has NO warnings surface (fields list read in full). The cash-discount display half: NO invoice-level cash-discount field exists (schema grep — line-level discount columns only) → registered forward. The executable half: the computed issuance-duty warning. Confirmed. |
| H-01 live half | High | FORWARD (stays) | The code half stands (P119/P129); the LIVE half needs a daemon/network-equipped host with live Storecove AP credentials — not executable in this sandbox (the standing constraint). Registered forward honestly. |
| audit 2 H-02 | High | FORWARD (stays) | The MFA/TOTP/WebAuthn + step-up + breach-corpus sprint(s) — the long-term register's head; per the audit's own roadmap "1–2 sprints"; deliberately NOT rushed as a third leg of a warning-propagation sprint (auth is the most sensitive surface; it gets its own dedicated sprint with its own plan). |
| audit 1 F-05 deeper half | Medium | FORWARD (stays) | The read-only-transaction doctrine for the PDF route — an architectural change to the C-03 middleware doctrine; the v1.2.30 role guards bound the risk today; registered, not faked (the P134 §4 standing row). |

## 1. The design (the legs, TDD RED-first — all read-time surfaces, zero DDL)

### A. The fallback hard warning on every API consumer (audit 2's H-03, the envelope legs)

**A1 — the serializer seam (the one edit that reaches every consumer).**
`GSTReturnDetailSerializer.get_warnings` (the P108/E statutory list)
gains the fallback entry — appended when
`int(obj.legacy_fallback_rows or 0) > 0`:

```
"{N} legacy fallback row(s) in this period — unstamped document lines
read via the transaction-currency fallback; the SGD statutory boxes may
be misstated (the count rides legacy_fallback_rows). Re-stamp the
documents and recompute, or pass the REVIEWED transition before filing
(the count > 0 gate) — never file the bare int blind."
```

The list rides EVERY consumer of the serializer (the census): detail
GET (:391) · generate POST (:404 — **the recompute-time hard warning,
the audit's named leg**) · file POST (:463) · review (:493) · the
pay/other envelopes (:526/:558). The string shape matches the
serializer's local convention (plain strings — the P108/E partially-
exempt + reg-28 notes; NOT the banking typed-dict shape — the two
conventions are module-local and both standing).

**A2 — the filer-runbook note.** DEPLOYMENT gains the P135 revision
preamble + the filer-runbook line (the §12 ops area): the fallback
count's meaning, the two remedies (re-stamp + recompute vs REVIEWED +
file), and the API's warning surface (every envelope carries it now).

**A3 — the tests (RED first).**
`tests/gst/test_fallback_warning_envelope_p135.py` (the P120 fixtures
reused — `_legacy_unstamped_sale` + `_draft_return`): RED — (1) the
generate envelope from a fallback-riding period carries the fallback
entry in `warnings` (today: absent → RED); (2) the stamped period's
`warnings` list does NOT carry it (the quiet-at-zero pin); (3) the
detail GET surface carries it (the every-consumer pin); (4) the FILE
envelope from a REVIEWED fallback return carries it (the filed
record's disclosure persists); (5) the message pins the count + the
remedies (the actionable-wording pin).

### B. The canonical-host pair's UI half (audit 2's M-05)

**B1 — the origin-mismatch warning component.**
`apps/web/src/components/dev/origin-mismatch-warning.tsx` — a
client component (the http-guard: fires ONLY when the API base is
`http://` — the dev/Docker shapes; production https shapes never fire):
compares `new URL(API_BASE_URL).hostname` with
`window.location.hostname`; on mismatch renders a warning-class banner
(the dev surfaces' standing style): the fact (the page host ≠ the API
host — cross-site to the browser), the consequence (the SameSite=Lax
refresh cookie is dropped on XHR; the cold-reload session appears to
expire), and the remedy (open the app on the API's host form —
`http://localhost:3000`, never `127.0.0.1:3000` against a
`localhost:8000` API). `API_BASE_URL` is exported from
`api-client.ts` (the single seam — no second derivation). Mounted at
the top of the Shell (the dashboard shell wraps every app surface).

**B2 — the docs half.** DEPLOYMENT's dev-runbook section gains the
canonical-host paragraph (the pair table: web `localhost:3000` ↔ API
`localhost:8000`; the alias trap; the new warning surface as the
guard); `.env.example` gains the one-line note (comment-only — the
sweep stays zero-drift).

**B3 — the tests (RED first).** The vitest suite
(`origin-mismatch-warning.test.tsx`): RED — (1) a mismatched pair
(page `127.0.0.1` vs API `localhost`) renders the banner with the
canonical-host guidance (today: the component does not exist → RED);
(2) a matched pair renders nothing (the quiet pin); (3) an https API
base never warns (the production-never pin); (4) the banner carries
the remedy link (the actionable pin).

### C. The issuance-duty disclosure (audit 1's I-03)

**C1 — the warnings surface on the invoice detail serializer.**
`InvoiceDocumentDetailSerializer` gains the `warnings`
SerializerMethodField (mirroring the GST serializer's P108/E shape —
always-present list, plain strings): when the document is issued
(`approved_at` set) and the issuance lagged the tax point by more than
30 days — `(approved_at.date() - tax_point).days > 30`, the tax point
carrying the P108 fallback (`tax_point_date or issue_date`) — the entry:

```
"This tax invoice was issued {N} days after its time of supply — IRAS
GST (e-Tax Guide: Tax Invoice) requires issuance within 30 days of the
time of supply. The duty is already breached at issuance; this
disclosure stands for the audit trail (the timestamps ride the
approved_at/tax_point fields)."
```

DISCLOSURE ONLY — never a block (the duty is already breached when the
predicate fires; blocking approval would not cure it; the P130/P124
disclosure-doctrine house pattern). Pure instance arithmetic — zero
extra queries (the query-budget doctrine).

**C2 — the cash-discount half: registered forward.** No invoice-level
cash-discount field exists in the data model; the display leg needs a
product decision (the schema rung + the form + the PDF template
surface) — the §4 register's row, not faked.

**C3 — the tests (RED first).**
`tests/invoicing/test_issuance_duty_warning_p135.py` (the
`create_test_invoice` fixtures): RED — (1) an invoice approved 31+ days
after its tax point carries the entry in `warnings` (today: the field
does not exist → RED); (2) an invoice approved within 30 days stays
quiet (the pin); (3) a DRAFT (never approved — `approved_at` NULL)
stays quiet (the pin: the duty attaches to the issuing act); (4) the
tax-point fallback semantics (a NULL tax point reads the issue date —
the P108 rule); (5) both approve envelopes carry it
(`InvoiceApproveView` + the status-view APPROVED branch — the
issuing-act pins).

### D. The docs + corpus batch

DEPLOYMENT (the P135 revision preamble + the filer-runbook note + the
canonical-host dev-runbook note) · API_CLI_Usage_Guide.md (the
generate/file envelopes' `warnings` surface + the invoice detail's
`warnings` field — the version-line note) · CHANGELOG · the corpus
manifest bump FIRST (backend 2292+N / vitest 945+M / the badge) + the
seven pinned surfaces · AGENTS/CLAUDE/README headers · both posters ·
the sandbox skill §8 numbers · the screenshots (the session-281 set)
· the worklog + the session_281 log.

## 2. The work items (TDD, RED-first)

- **A —** the RED fallback-envelope suite (5 tests) → the GREEN
  serializer append (the one-seam edit) → the filer-runbook note.
- **B —** the RED origin-mismatch vitest suite (4 tests) → the GREEN
  component + the api-client export + the shell mount → the docs half.
- **C —** the RED issuance-duty suite (5 tests) → the GREEN warnings
  field on the invoice detail serializer.
- **D —** the docs + corpus batch (manifest bumped FIRST) + the
  verification matrix + the screenshots (the session-281 pair) + the
  worklog + the session_281 log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2292+N**) · vitest **945+M/945+M** · tsc 0 · eslint
0 errors / 0 warnings · ruff 0 tree-wide · mypy ratchet **683≤823 —
ZERO growth** (the touched modules type clean; the new test modules
typed) · **e2e:full 81/81 ×2** (the `/tmp/backend.log` truncation
before each run — the §7a/§9 lesson) · rls_smoke **13/13** · the
corpus gate (manifest bumped FIRST) · the Docker static gates (the
p110 pin at v1.2.30 — no schema change this sprint) · the doc-truth
gates (re-run AFTER the doc batch) · the env sweep (zero drift — no
new key; the `.env.example` note is comment-only) · the mobile-nav
probe (the NINETY-SIXTH verdict) · the screenshots (pixel-verified) ·
**schema v1.2.30 UNCHANGED** (zero DDL — the header/pins/ladder hold).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **Audit 2's H-02** — the MFA/TOTP/WebAuthn + step-up +
   breach-corpus sprint(s): the long-term register's head; the next
   sprint's natural candidate (its own dedicated plan — auth is the
   most sensitive surface; per the audit's roadmap "1–2 sprints").
2. **The H-01 live half** — the sandbox `DELIVERED` receipt: needs a
   daemon/network-equipped host with live Storecove AP credentials
   (the code half closed P119/P129; the standing constraint).
3. **Audit 1's F-05 deeper half** — the read-only-transaction doctrine
   for the PDF route (architectural; the v1.2.30 role guards bound the
   risk today; the P134 §4 standing row).
4. **Audit 1's I-03's cash-discount half** — the prompt-payment
   cash-discount display: needs the product decision + the schema rung
   (an invoice-level column) + the form + the PDF template surface.
5. **The dev host-split cookie's config deep-half** — a canonical-host
   ENFORCEMENT (auto-redirect from the alias to the canonical host)
   would be the elimination (vs this sprint's warning + docs); the
   audit's own fix names the warning + canonical-host docs as the
   remedy; the redirect is a behavioral change to every dev session —
   registered, not slipped in.
6. **The long-term register (unchanged):** the live Docker build proof
   (the no-daemon constraint, standing) · the IRAS API filing.
