# Session 274 / P131 — the historical rate bands + the period-lock override audit seam + the audit-coverage banking/invoicing rung

Continuing the standing sprint — **session 274 / P131**, executing the
P130 forward register's first legs, all riding the ONE schema rung
**v1.2.27** (TDD RED-first). The workspace survived the recycle (the
servers were already up; the demo login 200 against the intact
canonical substrate); all baselines were reproduced before any change
(pytest 2134 · vitest 932 · tsc 0 · eslint 0/0 · mobile-nav 17/17 —
the 87th verdict · mypy 682≤823 · env sweep zero drift).

**F-06 (audit 1, Low)** — the historical rate bands for every
positive-rate system code: RED first — 16 failures reproducing the
audit's exact census gap (the six missing positive-rate codes ×
both bands + the back-dated resolution failures: a 2023-dated DS
document found NO in-force row). The GREEN: the six codes' (DS, IM,
TX-E, BL, RS, TX-RE) 8% band (2023-01-01 → 2023-12-31) + 7% band
(2007-07-01 → 2022-12-31) in the fresh seed — every row mirroring
its code's current-row semantics (the IO/claim/RC flags, the F5
boxes, the P120 residual posture for RS) — plus the guarded
idempotent §13 rung (the P109 WHERE NOT EXISTS anti-join — the
UNIQUE(org_id, code, effective_from) constraint does NOT catch
duplicate system rows, NULL org_id rows are distinct). A back-dated
document on ANY positive-rate code now resolves a rate row in force
on its document date. +40 tests (the 16-band census, the
flags-mirror rows, the abutment truth, the back-dated resolution
rows, the zero-rate inertness, the rung pin).

**M-03 (audit 2, Medium)** — the period-lock override audit/alert
seam: RED first (the honest drop-and-observe form — the v1.2.27 seam
objects reverted on the test DB, the suites run to 10 failures, the
rung re-applied). The GREEN: the TICKET gate
(`ledgersg.period_lock_override_ticket` — an override session
without a non-empty ticket reference is REFUSED fail-closed; the
operator contract is now the GUC pair, documented in DEPLOYMENT
§12.5) + the EVIDENCE emission (`audit.period_lock_override_
evidence()`, the AFTER-trigger pair on journal.line/journal.entry —
every write landing under the override emits the dedicated
`PERIOD_LOCK_OVERRIDE` audit row through the SECURITY DEFINER
writer, org-anchored on the journal entry via append_event's
newly-whitelisted ('journal','entry'), the ticket + the write facts
in new_data, atomic with the write) + the vocabulary word (the P101c
double-name drop-list re-ADD) + the P121 gated-contract update (the
P130/P101 precedent). **THE LIVE CATCH:** the evidence guard's bare
`<> 'on'` comparison is NULL (not TRUE) when the GUC is unset — it
fell through and emitted a bogus evidence row on EVERY ordinary
journal write. The isolated suites never hit it (a prior test had
set the literal 'off', which compares TRUE); the FULL suite's
committed concurrency-test rows exposed it. The fix: the NULL-safe
`IS DISTINCT FROM 'on'`; the strengthened inertness row now RESETs
the GUC (the UNSET state) and pins the trap. +11 tests.

**M-01's first ladder rung (audit 2, Medium)** — the four
banking/invoicing audit triggers (bank_account, bank_transaction,
payment_allocation, document_attachment — the P126 DROP+CREATE
pattern on the shared `audit.log_change()`): the DB audit coverage
**14 → 18 tables**; the banking domain is fully covered now. The
audit's own prescribed RED-first direct-SQL shape on
document_attachment (no model — raw INSERT leaves its evidence row).
+7 tests.

**The incident walk (the honest report):** a debugging script that
called `DiscoverRunner().setup_databases()` on the shared test DB
died mid-migrate (`relation "auth_group" already exists`) and left
the framework tables inconsistent — 201 teardown errors
(`auth_permission_content_type_id_fkey`) across the next full run.
The repair: the test DB is DISPOSABLE — drop + recreate + the full
schema load (the documented §4 path; the fresh load ALSO proved the
§13 idempotence discipline: the fresh-install seed blocks landed
byte-identically with the rung's state — 16 bands, 18+2 triggers).
Both lessons are now rows in the sandbox skill's §9 table (the
NULL-comparison trap + the disposable-test-DB repair).

**The Docker-stack review round:** the four deployment files
re-reviewed against the P93–P130 posture — INTACT (58/58 static
gates; the 35/117 counts hold — no tables or policies changed; the
p110 schema-header pin moved to v1.2.27 in-step).

**The verification matrix (all green):** backend **2192** (2134 + 58;
×2 the second post-docs run) · vitest **932/932** (the web tree
untouched) · tsc 0 · eslint 0/0 · ruff 0 · mypy ratchet **682≤823**
· e2e:full 81/81 · rls_smoke 13/13 · corpus gate green (badge
**3205**) · the Docker static gates 58/58 · the doc-truth gates
green (re-run after the doc batch) · env sweep zero drift (no new
keys — the GUC pair is a DB-session seam, not an app env var) ·
mobile-nav **17/17 — the EIGHTY-EIGHTH consecutive verdict: NO
TailwindCSS v4 bug** (re-proven post-change) · schema **v1.2.27**
(the header + the changelog + the §13 ladder rung; 35 domain
objects / 117 policies UNCHANGED).

**The docs batch:** the P131 plan · CHANGELOG · the manifest +
the corpus surfaces · the AGENTS/CLAUDE heads (CLAUDE 2.128.0) ·
DEPLOYMENT (the P131 revision preamble + the §13 ladder rung
v1.2.26 → v1.2.27 + **§12.5 the period-lock override operator note**
— the GUC pair + the two hard rules: the ticket is required, every
override write is recorded) · the API guide 3.65.0 (the
PERIOD_LOCK_OVERRIDE action word + the four new entity_table values
— no envelope change) · both posters (2192/932/3205, 120 remediation
sprints) · the sandbox skill (§8 numbers + the two new §9 rows) ·
the worklog + this session_274 log.

**The forward register (P132 candidates):** audit 2's **M-06** (the
AP-secret rotation runbook + boot fail-closed) · **M-07** (the CSV
companion disclosure) · **M-02** (the emit classification table) ·
**M-01's remaining rungs** (the core-domain + gst-domain tables) ·
audit 1's F-01 option (2) — the stronger blocking semantics · F-05
(the request-transaction I/O deferral) · F-08 (CI permissions + SHA
pins) · F-09 (the demo-image hardening) · the M-03 surface rider
(the GST-UI override panel) · the dev host-split cookie alignment ·
the H-01 live half · the H-02 MFA register · the live Docker build
proof · IRAS API filing.
