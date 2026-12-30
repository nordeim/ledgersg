# REMEDIATION PLAN 2026-12-30 P330 — the five 2026-12-29 independent audit reports' validated register: the below-direct Box-7 GL divergence (H-02, reproduced live by two auditors), the InvoiceNow reverse-charge exclusion + BCRS amount basis + the unbounded default read, the parity drill's missing-applier skip, three MFA lanes, the decimal-gate RangeError, the ORM/DDL child-FK drift, and the two destructive recovery artefacts

**Scope doctrine (unchanged):** z-mirror 镜像重建 owner-side (no mirror
feedback landed; act only on outcome/results feedback); Django 6.1 the
standing skip; z_sandbox dev/demo warnings ignored BY DESIGN —
`https://ledgersg.jesspete.shop` / `https://ledgersg-api.jesspete.shop`
are the intentional dev/demo mirror (do not change the z_sandbox dev
env settings); `skills/` excluded from code checking, testing,
compilation.

**Register sources, all re-validated at source this session (2026-12-30)
against the P329 tree (`0461d10b` + the owner's four report-only
commits through `38baa1ad`):**
- the FIVE new independent audit reports
  (`Independent_Code_Review_Audit_Report_2026-12-29_1..5.md`), read in
  full and reconciled by root cause — the first three audited HEAD
  `aa4da32f`/`f9243d8a`, the last two `0c2fe255`; reports 1 and 5
  each ran live synthetic GST scenarios against the public mirror;
- the P328/P329 plans' §3 standing rows re-read — unchanged except
  where this plan re-classifies (below);
- the environment: the sandbox was RECYCLED between sessions (the
  postmaster, Redis and both dev servers died; the PG data directory,
  the venv and node_modules survived) — PG restarted on the surviving
  data (rung ledger v1.2.106, 24 rows, the demo substrate intact),
  Redis rebuilt from source via `docs/setup_leg_redis.sh`.

## §0 Validation ledger (what the five reports claim vs what the tree shows)

> **P334 citation correction:** report 4's own IDs for four rows this ledger
> cited under reports 1/5's scheme — the root causes and dispositions
> were correct throughout; only the attribution is sharpened here
> (r4: H-04 below-direct, M-04 unbounded read, M-05 drill, M-09 BCRS).

| Report ID | Claim | Validated at source | Disposition |
|---|---|---|---|
| 1/5 H-02, 4 H-04 | below-direct Box-7 files with GL 1600 ≠ filed Box 7 | `apportionment_service.py:227-231` returns `skipped="derived_negative"` without posting; `test_filing_evidence_snapshot_p324.py:582` asserts GL 18.00 against a filed 10.00 | **OPEN — Wave A** |
| 1 H-04, 2/4/5 H-03 | RS reverse-charge rows classify `STANDARD_RATED`/overdue | `_component_amounts` maps any rate>0 line to `SR`; `is_reverse_charge` never read under `apps/peppol/`; IRAS: "Invoice data for the following transactions need not be submitted to IRAS: … Reverse charge transactions" | **OPEN — Wave B1** |
| 2/5 H-03, 4 M-09 | BCRS deposit inflates coverage `net_amount` | `coverage_service.py:543,571,888` use `doc.total_excl` = Σ all line_amount incl. deposit lines | **OPEN — Wave B2** (report 1's "fixed at source" corrected: only classification changed) |
| 1/2/5 M-02, 4 M-04 | default coverage read unbounded | `coverage_position` materialises every ACTIVE row; the view slices after; `parse_limit_offset` bounds only EXPLICIT limits | **OPEN — Wave B3** |
| 1/5 M-01, 4 M-05 | drill skips a missing applier | `populated_upgrade_parity.py:263-265` `if not applier.is_file(): continue` | **OPEN — Wave C** |
| 4 M-02 | web login shows a passkey lockout as "Invalid email or password" | `login/page.tsx:147` handles `mfa_locked` only; `webauthn_locked` is a typed 400 | **OPEN — Wave D1** (RED measured) |
| 4 M-03 | no web step-up for `gst_amend` | `reports-client.tsx:1886-1899` submits without a prompt; backend `return_service.py:3476` requires the `gst_amend` window | **OPEN — Wave D2** |
| 4 M-01 | passkey lock survives password reset / admin unlock | `auth_service.unlock_member_account` clears only the AppUser lock; `_reset_live_set_ladder` exists but is never called from either seam | **OPEN — Wave D3** |
| 1/2/5 C-01 residue | production E097/E098/E100 do not denylist the published dev Fernet/pepper literals | `_KNOWN_DEFAULT_KEYS` carries the runner key only; the dev literals are absent | **OPEN — Wave D4** (the production-side half; the dev-mirror half stays owner-side by instruction) |
| 1/2/4/5 L-01 | `1e-999999999` throws RangeError | `decimal-gate.ts:100` `"0".repeat(-point)` on an unbounded exponent | **OPEN — Wave E1** (report 3's "closed" was a source read; three reports EXECUTED the module) |
| 2/5 L-02, 4 §3.2 | child ORM `org` CASCADE vs DDL NO ACTION; the drift gate covers RESTRICT only | live catalog: `journal.line` `a`, `invoicing.document_line` `a`; ORM CASCADE; `test_e2` compares RESTRICT↔PROTECT only | **OPEN — Wave E2** |
| 2 L-03 | React `act(...)` warnings in the P328/P329 retry tests | the manual `onError` drives mutate state outside `act` | **OPEN — Wave E3** |
| 1–5 C-03, 4 H-05 | restore runbook + recovery script drop live DBs before a proven replacement | runbook step 2 replays the unmodified dump; the `sed` chain double-suffixes `test_ledgersg_dev`; step 4 drops before a failing rename; `_drop_both` precedes `_replay` | **OPEN — Wave F** (in-repo artefacts; the mirror rehearsal stays owner-side) |
| 3 L-01 | decimal crash "closed" | contradicted by execution (reports 1/2/4/5) | superseded by Wave E1 |

## §1 the validated register

### A (HIGH — H-02: the below-direct Box-7 reduction posting)

`post_apportionment_adjustment` derives `filed Box 7 − directly
attributable`; when negative it returns the typed `derived_negative`
skip and the filing proceeds — the ledger's 1600 keeps the FULL
directly-attributable claim while the statutory row files less. On the
F7 path the source's adjustment is ALSO reversed, so the ledger lands
at the bare direct figure (the auditors' S$8.00 exhibit: filed 10.00,
GL 18.00). The A8 test codified the divergence.

**Fix:** the negative derived figure posts the CONTROLLED REDUCTION —
Cr 1600 |derived| / Dr the DIRECT input-tax pool's expense accounts
pro-rata (the claimable purchase lines by account — a new
`_direct_pool_composition` mirroring `_pool_composition`), the same
idempotency pair, candidate walk and typed result, with
`"direction": "reduction"` on the result and the declaration. A
degenerate direct pool is the typed `degenerate_direct_pool` skip.
Re-pinned rows: A8 → `∑GL(1600) == filed Box 7`; NEW: the F7
below-direct cycle (F5 filed at 20.00 → F7 reviewed to 10.00 → the
source's 2.00 reversed + the 8.00 reduction → GL 10.00 == the F7's
filed Box 7), the reduction entry's legs, idempotency, the
reversal of a reduction entry, the degenerate pool.

### B (HIGH/HIGH/MEDIUM — the InvoiceNow coverage family)

- **B1 reverse-charge exclusion:** `_is_reverse_charge_line` (the tax
  code's own `is_reverse_charge` identity); `_component_amounts` skips
  RC lines (no component family — the statutory exclusion);
  `_supply_type` → `OUT_OF_SCOPE` for a pure-RC document (RC + BCRS
  deposit lines included); `_automatic_exclusion_reason` carries the
  RC basis. An SR+RS mixed document stays `MIXED_REVIEW_REQUIRED`.
- **B2 BCRS amount basis:** `_eligible_net_amount(doc)` = `total_excl
  − Σ deposit line_amount`; the build's `net_amount`, the checksum
  basis (build + both staleness recomputes) and the staleness
  comparison all move to it — checksum-stable for deposit-free
  documents, honestly stale for the inflated ones (the rebuild heals).
- **B3 bounded default:** `coverage_position(..., limit=None, offset=0)`
  applies a service-level default window (200) — the page at SQL
  (`qs[offset:offset+limit]`), the totals over a lightweight
  `.values()` scan, `row_count` disclosed; an omitted `limit` over a
  period within the default stays byte-identical (the P312/D10
  contract); an omitted `limit` over a larger period windows AND emits
  the envelope (never a silent truncation).

### C (MEDIUM — the parity drill fails closed)

Resolve the whole chain BEFORE any scratch database exists: a missing
applier is exit 2 with the path named; the chain's rung versions are
asserted against the schema header (the never-trail invariant at the
drill's own mouth).

### D (MEDIUM — the MFA lanes + the production denylist)

- **D1** the web login handles `webauthn_locked` explicitly (the
  lockout notice with the minutes, never the normalized copy).
- **D2** the amend dialog rides `StepUpPrompt scope="gst_amend"`; the
  retry re-submits the captured reason.
- **D3** `change_password` and `unlock_member_account` clear the live
  passkey set's ladder (`_reset_live_set_ladder`).
- **D4** E097/E098/E100 refuse the published development literals
  (production boots only; the development profile is untouched).

### E (LOW — robustness + parity)

- **E1** `expandDecimal` bounds the exponent and the expansion before
  any `repeat`/`slice` (the NUMERIC(19,4) domain).
- **E2** `JournalLine.org`, `InvoiceLine.org`, `PaymentAllocation.org`
  → `PROTECT`; the drift gate widened to DDL NO ACTION ∪ RESTRICT ↔
  ORM PROTECT.
- **E3** the P328/P329 retry tests drive the callbacks inside `act()`.

### F (CRITICAL-class in-repo — the recovery artefacts)

The runbook rewritten: fresh names FIRST (the single `\b`-anchored
substitution — `test_ledgersg_dev` never double-suffixes), assertive
verification, no drop before the replacement is proven, honest
`ON_ERROR_STOP` text, off-host backup. The recovery script reordered
the same way (replay into fresh names → verify → drop → rename) with a
pure name-rewrite function and a fake-runner order test. The SQL flow
rehearsed on the local rootless PG 17; the Docker lane is Reasoned
(the owner rehearses on the mirror).

## §2 Execution order

A → B → C → D → E → F, then the gates (pytest, vitest, tsc, eslint,
ruff ×3, mypy ratchets, e2e, drill, rls_smoke, env sweep, npm audit),
the screenshots, the corpus re-pin (manifest P330/session_665, CHANGELOG
3.151.0, the version cells, the API guide 3.117.0, the poster, every
count surface, the docker family), the worklog, the session_665 log,
the commit, the SSH-wrapper push.

## §3 Standing rows (unchanged unless re-classified above)

- C-01 (the dev-mirror signing root + the runner fallback) /
  C-02 / H-01 — owner-side / the intentional dev-demo posture.
- H-03 proper (the InvoiceNow transaction-date clock, the mandate
  cohorts, `UNKNOWN_REVIEW_REQUIRED` applicability) and report 4's
  M-06/M-07/M-08 — tax-advice dependent (registered for their own
  waves).
- H-05 (the effective-dated F5/F7 form-version model; report 1's
  I-05) — tax-owner ruling; never a blind renumbering.
- H-06 (filed figures vs the GST ledger accounts beyond Box 7 — Box 6
  override journals, payment journals, the filing-time reconciliation)
  — accounting-owner design; Wave A closes the evidenced member.
- M-03 branch protection; L-02 Cloudflare beacon; L-03 pillow
  (13.0.0 stays latest); report 4's L-02/L-03/L-05/L-06 (re-auth
  lockout counting, SameSite/CSRF, the per-user step-up window,
  lifecycle gaps) and S-1…S-5 (schema observations for a rung wave);
  the full v1.2.89 history replay (registered CI follow-up).
- The hooks-tier coverage pin — never lowered; L-5 rejected.
