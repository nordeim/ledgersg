# Remediation Plan — P130: the PDPA hard-erase payments pre-check + the tax-point filed-period typed warning + the rate-limit proxy fail-closed (audit 1's F-04 + F-01, audit 2's M-04)

> **Date:** 2026-12-08 · **Sprint:** P130 · **Session:** 273
> **Source register:** the two 2026-12-08 independent audits (committed
> `b8e097fc`, both auditing HEAD `314620ed` = the P127 tree; re-validated
> finding-by-finding in the P128 plan's §0 ledger; the P129-relevant rows
> re-validated in the P129 plan's §0). This sprint executes the P129 §4
> forward register's first two legs **plus the audit-2 M-04 rider** (the
> audit's own "1 day" estimate):
>
> - **Audit 1's F-04 (Medium).** "The fail-closed gate evaluates (a)
>   allocations on the contact's documents and (b) the 5-year floor of
>   the contact's documents. `banking.payment` rows still referencing
>   the contact (e.g. an unallocated deposit, or a payment on a contact
>   with no documents) are not checked. `contact.delete()` then raises
>   Django's `RestrictedError` … the likely result is an HTTP 500 rather
>   than the designed 409 … fails safe but is not fail-clean." The
>   audit's fix: "Pre-check `Payment.objects.filter(org_id=…, contact=contact)`;
>   raise `RetentionFloorBlockedError(reason="payments")` with the payment
>   count/dates and the same retention derivation (payments are financial
>   records, so apply the same floor). Fix the comment. Add a test with
>   an unallocated deposit."
> - **Audit 1's F-01 (Medium).** "The only signal is a `logging.warning`
>   — the API response and UI carry nothing." The audit's fix: "(1)
>   Return a typed warning object in the allocation response, show it in
>   the payment UI, and write an `audit.event_log` row. … (3) Add a
>   regression test (RED first, per house style)." (The audit's option
>   (2) — blocking the move or the `acknowledge_filed_period=true`
>   gate — stays REGISTERED FORWARD: the P108 doctrine "the move never
>   blocks cash settlement" holds; the typed disclosure is the
>   single-sprint leg.)
> - **Audit 2's M-04 (Medium).** "IP key derives via
>   `RATELIMIT_IP_META_KEY` helper reading the proxy chain; direct
>   exposure or misconfigured trusted list lets clients dictate the key
>   via X-Forwarded-For." The audit's fix: "fail closed without expected
>   proxy marker; boot check refusing prod start with empty
>   TRUSTED_PROXIES; spoofed-XFF deploy test."
>
> **Baseline reproduced before any change (this session, survived-sandbox
> shape — PG 17 + both DBs + the venv + node_modules + chromium all
> survived the recycle; the servers were already up):** backend **2112**
> (54.56s) · vitest **930/930** (151.44s) · tsc **0** · eslint **0 errors /
> 0 warnings** · mobile-nav **17/17 — the EIGHTY-SIXTH consecutive verdict:
> NO TailwindCSS v4 bug** · mypy ratchet **684≤823** · env sweep **zero
> drift**. Both dev servers up (backend :8000 demo login 200 against the
> intact canonical substrate, web :3000 308) BEFORE this plan was executed.

## 0. The validation ledger (this session's re-validation of the three P130 findings at the P129 tree)

Re-checked finding-by-finding at HEAD `fcbbab61` (the P129 tree + the
user's session-log commits) before planning:

| ID | Sev | Status at P129 | This session's re-validation |
|---|---|---|---|
| audit 1 F-04 | Medium | OPEN — this sprint | `pdpa_service.py::_hard_delete` (L439–516) checks allocations-on-documents (L456) and the documents' 5-year floor (L462–478) — a `Payment.objects.filter(contact=…)` check does NOT exist (grep-verified); `payment.py:37` declares `on_delete=models.RESTRICT`; the DDL (schema L1567) carries `contact_id UUID NOT NULL REFERENCES invoicing.contact(id)` with NO `ON DELETE` action (NO ACTION); the view's 409 branch (pdpa.py:197) handles `payment_allocations` and `retention_floor` only — a `RestrictedError` from `contact.delete()` escapes as the generic 500. Confirmed. The stale comment: L509–511 "journal entries SET_NULL" — `journal.entry.source_id` is a plain UUID, no FK (schema L985 area) — the comment misleads. Confirmed. |
| audit 1 F-01 | Medium | OPEN — this sprint | `payment_service.py:749` performs the move; `_warn_tax_point_crosses_filed_return` (L1435–1470) is `-> None` and only `logging.warning`s (grep: zero response/UI carriers); the allocate view (`banking/views.py:386`) returns `PaymentSerializer(payment)` with no warning surface; the web `useAllocatePayment` (`use-banking.ts:317`) shows only the flat success toast. The F5 aggregation basis `COALESCE(tax_point_date, document_date)` (calculation_service) makes the crossing risk real. Confirmed. |
| audit 2 M-04 | Medium | OPEN — this sprint (the rider) | `config/settings/base.py:371–385` documents the `RATELIMIT_IP_META_KEY` knob (default unset = REMOTE_ADDR, spoof-resistant); `common/ratelimit.py::client_ip_from_trusted_proxy` takes the RIGHTMOST XFF entry with NO per-request trust gate (the resolver trusts the header whenever the knob is set — a directly-exposed host's client controls the whole XFF chain INCLUDING the trailing entry); production.py has NO boot check pairing the knob with a proxy list (grep: no TRUSTED_PROXIES anywhere). The P101 tests (test_account_security_p101.py:397–409) pin the pre-gate resolver semantics. Confirmed. |
| audit 1 F-06, audit 2 M-03/M-01/M-06/M-07/M-02, H-02/H-03 | — | unchanged from the P129 §4 register | Not re-litigated — the P128/P129 §0 ledgers hold; the forward register order stands. |

## 1. The design (the legs, TDD RED-first)

### A. The PDPA hard-erase payments pre-check (audit 1's F-04)

**A1 — the pre-check.** In `_hard_delete`, AFTER the two document
checks and BEFORE the atomic delete block: `Payment.objects.filter(
org_id=contact.org_id, contact=contact)` (a `.only("payment_date")`
scan) — a non-empty set raises `RetentionFloorBlockedError(reason=
"payments", payment_count=N, payment_dates=[iso…])` with the
retention derivation `date(earliest_payment_date.year + 5, 12, 31)` —
the matrix's own "5 years after the year of transaction" rule applied
to the financial record (payments are financial records — the audit's
own derivation instruction). The gate stays fail-closed: a contact with
an unallocated deposit can never reach `contact.delete()`'s
`RestrictedError`.

**A2 — the error + view payload.** `RetentionFloorBlockedError` gains
`payment_count=0` / `payment_dates=()` kwargs (the
`allocation_count` precedent). The view's 409 branch gains the
`payments` case: `blocked_reason: "payments"`, `payment_count`,
`payment_dates`, and the retention-until already carried — the DPO sees
exactly the blocking payments (fail-CLEAN, not just fail-safe).

**A3 — the comment truthing.** The stale "journal entries SET_NULL"
comment (L509–511) is corrected to the actual semantics: journal
entries carry a plain `source_id` UUID with NO FK — the rows SURVIVE
the document delete with a dangling reference (the immutability
doctrine's own design).

**A4 — the tests.** `tests/security/test_pdpa_erase_payments_gate_p130.py`
(the P114 file's fixtures/conventions):
- the **RED row** — a contact with ONLY an unallocated deposit (no
  documents): `mode=delete` → the typed **409** with
  `blocked_reason == "payments"`, `payment_count == 1`, the payment
  date listed, and `retention_until` = the payment-year+5 derivation
  (at the current tree this is the 500/`RestrictedError` — the
  audit's exact scenario);
- the **mixed row** — a past-floor document AND a payment → still 409
  (the payments hazard fires too, not only the docs floor);
- the **no-payment happy row** — the past-floor no-payment contact
  deletes (200, current tree passes — the inertness pin);
- the **rows-kept row** — the blocked erase keeps every row (contact,
  payment) — the fail-closed inertness.

### B. The tax-point filed-period typed warning (audit 1's F-01)

**B1 — the service leg.** `_warn_tax_point_crosses_filed_return` is
refactored to RETURN the crossing `GSTReturn` (or None) — the
`logging.warning` STAYS (the beat-log doctrine: log, don't block); a
**typed warning object** is built and stashed:
`{code: "tax_point_crosses_filed_return", message: …,
document_id, document_number, tax_point_moved_to, filed_period:
{period_start, period_end, status, return_type}}`. The stash rides the
returned `Payment` instance as a transient attribute
(`payment.tax_point_warnings: list[dict]`) — the internal
`create_*_with_allocations` callers keep their signatures unchanged.

**B2 — the audit row.** At the crossing, `AuditEventLog.emit` lands a
row (action `"UPDATE"`, entity `invoicing.document`, `new_data`
carrying the move + the filed period + the disclosure) — the
non-critical observability class (fail-open, the default) — the
audit's "write an `audit.event_log` row".

**B3 — the response leg.** The allocate endpoint
(`PaymentAllocateView`) reads the transient attribute and folds a
`warnings` array into the response (additive — the envelope's
consumers ignore unknown keys). The create-with-allocations response
carries the same treatment (the same service path performs the move).

**B4 — the web leg.** `paymentSchema` gains the optional
`warnings` array (a zod typed warning object); `useAllocatePayment`'s
`onSuccess` reads it and fires a **warning toast** per warning entry
(alongside the success toast) — the operator-facing surface the audit
asked for. Vitest: the hook block in the banking hooks test file (a
mocked response carrying the warning → the warning toast fires; no
warnings → only the success toast).

**B5 — the tests.** `tests/banking/test_tax_point_warning_p130.py`
(the P108 file's fixtures/conventions):
- the **RED row** — a pre-invoice payment whose date lands inside a
  FILED return: the allocate response payload carries the typed
  warning (currently: nothing);
- the **audit row** — the same allocation writes the
  `audit.event_log` row (currently: zero rows — the logging-only gap);
- the **no-crossing truth row** — the same move inside an OPEN period:
  no warning, no audit row (the current behavior preserved);
- the **later-payment truth row** — a post-invoice payment: no
  warning ever.

### C. The rate-limit proxy fail-closed (audit 2's M-04)

**C1 — the trust gate.** A new `TRUSTED_PROXIES` setting
(`config("TRUSTED_PROXIES", default="")`, comma-separated, parsed to
a set) in base.py — templated in `apps/backend/.env.example` (the env
sweep gate's own contract). The resolver
`client_ip_from_trusted_proxy` gates the XFF read: **REMOTE_ADDR must
be IN TRUSTED_PROXIES** — an untrusted or empty list returns
REMOTE_ADDR (the visible, spoof-resistant posture), a trusted proxy's
request takes the rightmost XFF entry (the P101 semantics, now gated).
Fail-closed per request, exactly the audit's "fail closed without
expected proxy marker".

**C2 — the boot check.** In production.py (the SECRET_KEY precedent's
fail-fast form): `RATELIMIT_IP_META_KEY` set AND `TRUSTED_PROXIES`
empty → `ImproperlyConfigured("… the XFF resolver is active but no
trusted proxy is configured — every client could dictate its own
throttle key …")` — production never boots into the spoofable shape.

**C3 — the tests.** `tests/security/test_ratelimit_proxy_fail_closed_p130.py`:
- the **resolver rows** — REMOTE_ADDR untrusted + spoofed XFF → the
  REMOTE_ADDR key (the spoofed chain ignored); REMOTE_ADDR trusted →
  the rightmost XFF; empty list → always REMOTE_ADDR; no-XFF trusted →
  REMOTE_ADDR;
- the **boot row** — importing production settings with the meta key
  set + empty proxies raises `ImproperlyConfigured` (the P11 test
  file's monkeypatch conventions);
- the **P101 contract update** — the existing
  `test_the_trusted_proxy_resolver_takes_the_rightmost_entry` rows
  set `TRUSTED_PROXIES` (the new contract: the rightmost entry is
  taken only when the request arrives FROM the trusted proxy).

### D. The Docker-stack review round (the standing ask)

The four deployment files (`apps/backend/docker-compose.yml`,
`apps/backend/docker-initdb/02-test-db.sh`,
`apps/backend/backend_api_service_docker.sh`,
`apps/backend/tests/check_docker_health.py`) re-reviewed against the
P93–P129 posture; any genuine defect repaired with the in-step gate
pin updates. The live build-and-boot proof stays deferred (no Docker
daemon in this sandbox — the P11/P93 constraint, verified standing).

### E. The docs + corpus batch

The P130 plan (this file) · CHANGELOG entry · the manifest bump
(backend 2112 → 2112+N, web 930 → 930+M, e2e 81 unchanged, badge
recompute) + the corpus surfaces (README badge/suites/Backend Suite
row; CLAUDE Frontend row; PAD Test Coverage row; DEPLOYMENT
expected-count; the sandbox skill §8 numbers) · the AGENTS/CLAUDE heads
· DEPLOYMENT (the reverse-proxy section's TRUSTED_PROXIES knob + the
P130 revision preamble) · the API guide (the allocate response's
`warnings` envelope note + the erase 409's `payments` reason — a
version bump) · both posters' counts · the worklog + the session_273
log + the `.env.example` update (the TRUSTED_PROXIES key — the sweep
gate re-proves zero drift).

## 2. The work items (TDD, RED-first)

- **A —** the RED erase-payments suite → the GREEN pre-check + error
  kwargs + view payload + the comment fix.
- **B —** the RED tax-point-warning suite → the GREEN service return +
  audit row + response field; the web warnings schema + toast (+
  the vitest block).
- **C —** the RED fail-closed suite → the GREEN trust gate + boot
  check + the P101 contract update.
- **D —** the Docker review round + any repair + the gate pins.
- **E —** the docs + corpus batch (manifest bumped FIRST) + the
  verification matrix + the screenshots (the session-273 pair) + the
  worklog + the session_273 log.

## 3. The verification gate (POST-change, the full table)

pytest full ×2 (**2112+N**) · vitest (**930+M / 930+M** — the web tree
gains the warnings block) · tsc 0 · eslint 0 errors / 0 warnings · ruff
0 tree-wide · mypy ratchet ≤823 (the touched seams typed clean — the
warning dict is `dict[str, Any]`, the settings list is parsed once) ·
**e2e:full 81/81 ×2** (the `/tmp/backend.log` truncation before each
run — the §7a OOM lesson; the F-01 response field is additive — the
e2e allocate surfaces stay green) · rls_smoke 13/13 · the corpus gate
(manifest bumped FIRST) · the Docker static gates (the 58 docker-named
tests) · the doc-truth gates (re-run AFTER the doc batch) · the env
sweep (the ONE deliberate new key: `TRUSTED_PROXIES`, templated —
drift accounted) · the mobile-nav probe (the EIGHTY-SEVENTH verdict)
· the screenshots (pixel-verified) · NO schema change (all three legs
are app-level — the schema stays v1.2.26).

## 4. Registered forward (deliberately not executed — the prioritized register)

1. **Audit 1's F-06** — the historical rate bands for every
   positive-rate system code (schema v1.2.27 §13 rung + the parity
   test) — the next sprint's schema leg.
2. **Audit 2's M-03** — the period-lock override audit/alert seam ·
   **M-01's ladder** — the next four audit-coverage tables · **M-06**
   (the AP-secret rotation runbook) · **M-07** (the CSV companion
   disclosure) · **M-02** (the emit classification table).
3. **Audit 1's F-01 option (2)** — the stronger blocking semantics
   (`acknowledge_filed_period=true` or the open-period pin) — the
   typed disclosure lands this sprint; the block is a behavioral
   change deserving its own sprint.
4. **Audit 1's F-05** (the request-transaction I/O deferral —
   architectural) · **F-08** (CI permissions + SHA pins) · **F-09**
   (the demo-image hardening) · **I-01's remainder** · **I-03** · the
   dev host-split cookie alignment (audit 2's M-05) · the
   stamp-before-status reorder.
5. **The H-01 live half** — the sandbox `DELIVERED` receipt: needs a
   daemon/network-equipped host (Storecove AP round-trip).
6. **The long-term register** (unchanged): audit 2's **H-02**
   MFA/TOTP/WebAuthn + step-up + breach-corpus screening · **H-03's**
   export-consumer propagation legs · the live Docker build proof ·
   IRAS API filing.
