Session 532 — the P263 wave (the audit-reports-11–15
remediation: the settlement-view truth, the coverage
semantics, and the migration provenance).

The upstream pull was the five NEW independent audit reports
(`docs/Independent_Code_Review_Audit_Report_2026-12-19_{11,12,13,14,15}.md`)
over `ee164b29` — every code-level finding re-validated at
source in THIS sandbox before admission (the plan's §0 ledger:
`docs/REMEDIATION_PLAN_2026-12-19_P263.md`); the
dev/demo-posture family stays IGNORED per the owner's standing
instruction (the z_sandbox demo env's intentional settings —
JWT fallback key, DEBUG pages, plain-HTTP 200, public /admin/,
shared demo Owner, non-Secure cookies, the report-only CSP
family — the z_sandbox env is NOT changed by this wave).

**Wave A — the settlement cash truth (the reports' High pair):**
`GSTReturnSettlementView.get` serialized an explicit dict that
DROPPED the six P245/P256 cash fields + every per-row
`linked_*` evidence id (the service computed them, the web
dialog rendered them, HTTP never carried them). The cash
arithmetic compared the RAW SIGNED bank amount with the
positive allocation — an ordinary −100 bank debit on a 100
payable reconciled to −100, doubled the shortfall to 200, and
left the row `PARTIAL_CASH_LINKED`. `record_allocation`'s
IntegrityError fallback ran OUTSIDE a savepoint (the 25P02
aborted-transaction class). All three fixed: the view carries
the full cash arm (A1), evidence admission gates
direction/void/currency with magnitude still capped
`min(allocation, evidence)` and the journal arm stops counting
UNPOSTED entries (A2), and the race fallback runs inside its
own savepoint (A3).

**Wave B — the InvoiceNow coverage semantics:** `_supply_type`
now classifies by the tax code's OWN identity (ZR/ZP/ME →
ZERO_RATED; ES family → EXEMPT; OS/OP → OUT_OF_SCOPE; charged
rate > 0 → STANDARD_RATED; mixed → the explicit mixed verdict)
— never amount/rate inference (the ZR-falls-to-EXEMPT defect).
The deadline is the statutory `filing_due_date` pre-filing and
`min(filed_at, filing_due_date)` post-filing, with
`file_return` re-materialising the ledger in the same
transaction. `_row_status` no longer stamps SUBMITTED on a
timestamp without the evidence reference (that row is
DECLARED). `?return_id=not-a-uuid` answers the typed 400; a
well-formed foreign return answers the 404 shape. The channel
vocabulary refuses `OTHER` at the serializer (the DB CHECK's
own set — never a 500-at-INSERT). The AP onboarding fields
(`access_point_url` HTTPS-only, `access_point_api_key`
write-only and encrypted at rest, `access_point_legal_entity_id`)
actually write through the PATCH (the silent no-op). The
builder prefetches `lines__tax_code`, scopes the transmission
scan to the period, and bulk-reads existing rows (the N+1
family).

**Waves C/D/E — the parity fixes:** `step_up` uses the SAME
`_replay_refused` decision as login (a consumed code refused at
both arms) and a second consecutive future-jump re-stamps the
skipped window; the refresh `else`-branch reads the
`SessionRevoke` fence INSIDE the atomic block (the GUC lives);
`GET /organisations/` filters `is_active=True` by default
(managers may pass `include_inactive=true`); the dashboard's
fail-open shape returns the explicit `degraded` state with
`gst_threshold_status: "UNAVAILABLE"` (never SAFE zeros) and
the threshold payload is labelled the non-statutory
rolling-sales indicator it is.

**Wave F — the migration-runner provenance:** `apply_p243`
carries the era census BOTH ways (.81 baseline 45/150 after its
riders; 48/157 only on an already-current baseline);
`_stamp_schema_rung` stamps the RUNG VERSION the caller passes
(`--rung-version`, never the file header); `apply_p249`'s parity
probe uses the complete `audit.append_event` identity with a
FATAL comparison; `apply_p253` falls back to `shutil.which`,
aborts before the seed on a failed DDL command; NEW
`scripts/apply_p258_rung.py` ships the missing transition for
held volumes (the three composite FKs, validated + swapped
inside one transaction, idempotent).

**The fix (TDD, 45 new rows across 6 modules — RED first, then
GREEN):** settlement direction 8 · settlement view HTTP 4 ·
coverage semantics 12 (8 new + 4 controls) · AP onboarding +
typed-400 7 · migration runner 6 · the parity family 8. The
updated-in-place rows assert the fixed contracts (the P245/P256
`RECEIVED`-on-payment fixtures → the direction-honest `MADE`;
the P257 pre-filing rows re-aimed at the statutory deadline).

**The certification:** backend **4534/4534** (the first full
run's surfaces re-pinned in-wave — the count/pin family — and
the final run's single API-guide version cell fixed; the count
is the honest 4489 + 45 = 4534, ZERO-SKIP) · vitest
**1343/1343** (165 files — zero src diffs this wave: the web
already rendered the settlement cash fields and handles
unknown dashboard statuses honestly; the only web artifact is
the screenshots script) · e2e **86/86** (the live-backend full
run, 6.6m — mobile-nav 17/17 again) · tsc/eslint **0** · mypy
**0/0 + 3431/3431** (tests, re-pinned DOWN from 3432) · ruff
**×3 0** (lint + lint-mechanical + lint-scripts) · badge
**5963** · schema HOLDS **v1.2.87** · census HOLDS **48/157** ·
the mobile-nav discipline live-verified at 375px again
(`transition-property: transform, translate, visibility` — the
Tailwind v4 translate family intact, NO bug) · 7 screenshots
PIL-verified · the `.env.example` sweep zero-drift · the docker
health-check self-test PASS.

The corpus re-pin to P263 landed across every surface
(manifest `backend 4534 / badge 5963 / mypy_tests 3431`; PAD
3.99.96; README standing gate; DEPLOYMENT §7; the z-sandbox
SKILL sentence; the poster's five labels; the API guide's P263
Addendum + the corrected overstated rows; the docker runner's
expect-lines + the z-summary's P263 upstream row; the initdb
stamp arming + the steady-state stamp probe in the backend
Docker family). The completion report carries the final
counts.
