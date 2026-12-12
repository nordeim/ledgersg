Clone complete. Now let me explore the repository structure and read the core documentation.
Tool budget was exhausted mid-session: the repo was cloned and the source-level audit executed, but **the live E2E phase and several re-verification reads could not be run**. Per the evidence doctrine, everything not executed is labeled accordingly, and the E2E plan is delivered with exact runnable commands instead of fabricated results.

---

# LedgerSG — Independent Code Review & Audit Report (Round 3)

| | |
|---|---|
| **Target repo** | `github.com/nordeim/ledgersg` @ `4c3301b79a6ec2cb9be613440cc0afd2dbd8030c` (main, "Update prompt-code-review-2.md") |
| **Prior audits reviewed** | `docs/Independent_Code_Review_Audit_Report_2026-12-12_1.md` (both read in full; both audited `189b1cf9`) |
| **Live targets (planned, NOT probed this session)** | `https://ledgersg.jesspete.shop/`, `https://ledgersg-api.jesspete.shop/health/` |
| **Mode** | C — audit/review. No target-repo code was modified. |
| **Focus** | MFA/TOTP, GST F5/F7/F8, IRAS regulatory alignment, resolution status of prior-round findings |
| **Date** | 2026-12-12 |

---

## 0. Honesty ledger — read before relying on this report

Confidence vocabulary: **Verified** = executed and observed this session. **Reasoned** = full code path read this session, not executed. **Assumed** = stated assumption. **Unverifiable here** = could not be checked.

**What was done (Verified):**
1. Cloned the repo (shallow, depth 1) at HEAD `4c3301b`. A full-history fetch was started but did not complete before the session's tool budget ended — **the commit range `189b1cf9..HEAD` could not be enumerated**. Remediation attribution below rests on in-code annotations (P193–P198) and schema rungs v1.2.53–v1.2.57 (dated 2026-12-12) that explicitly cite the prior reports' finding IDs.
2. Read in full: both prior audit reports; `AGENT_BRIEF.md` (archived snapshot); `docker/z-sandbox-initdb/04-demo-substrate.sh`; heading structure of `AGENTS.md`/`CLAUDE.md`.
3. Source-verified (read, hence **Reasoned** for behavior): `gst/services/return_service.py` L90–1660 (overlap gates, period creation, F5 compute, full filing path, F8 helpers, checklist); `database_schema.sql` box CHECKs, SQL twin `gst.compute_f5_return`, P193 overlap trigger, P194/P195/P197/P198 rungs; `core/services/mfa_service.py` (ladder, lockout, replay, recovery); `core/services/auth_service.py` (register, full login gate chain, token lifetime, refresh re-checks); targeted greps across settings, views, docker scripts.

**What was NOT done:**
1. **No live HTTP probes, no browser, no E2E execution.** The tool quota was exhausted before the live phase. Section 8 delivers the full scenario plan with exact commands; **no claim is made about current live behavior**. Deployment-SHA equivalence remains **Assumed** (health exposes only version `1.0.0`, per report 2).
2. The six large orientation docs (`README.md` 484 KB, `CLAUDE.md` 223 KB, `DEPLOYMENT.md` 425 KB, `API_CLI_Usage_Guide.md` 421 KB, `AGENTS.md` 96 KB, PAD 93 KB) and the docker runbooks were **not read line-by-line this session** (sizes logged; structure/greps only). Architecture understanding derives from the prior reports (which read them) plus direct code inspection.
3. **No test suites run** (backend pytest, web vitest, Playwright). No linter/type-checker run. Counts in repo docs remain Unverifiable here.
4. Skills: the `skills/` tree was enumerated (relevant skills present: `code-review-and-audit`, `security-and-hardening`, `code-quality-standards`, `verification-and-review-protocol`, `evidence-driven-testing`, `webapp-testing-journey`, `test-audit`). The catalog and SKILL.md bodies were **not read this session**; methodology follows the same skill set the prior two rounds applied.
5. Files **not re-read** this session (explicitly flagged per-finding below): `common/exceptions.py`, `core/views/auth.py`, `_refresh_cookie.py`, web auth forms, `webauthn_service.py`, `gst/serializers.py`, `gst/views.py`, settings bodies, docker-compose, `create_f8_final`/`amend_return` bodies, F8 mutation seams.

---

## 1. Executive summary

The current tree contains a substantial, targeted remediation wave (P193–P198, schema v1.2.53–v1.2.57, all dated 2026-12-12) that addresses most of the prior rounds' headline findings **at the source level**: F5 period overlap is now refused at four seams; the IGDS box leak is gated in compute and in the SQL twin; the TOTP lockout escalates on a cumulative ladder; registration/login enumeration oracles are closed; token-lifetime metadata, refresh forced-reset re-checks, F8 going-concern asset class, F8 due-date arithmetic, F8 review invalidation, and the Box1/Box6 checklist are fixed.

**However, the H-03 remediation is incomplete.** The filing seam still unconditionally re-derives the IGDS-only Boxes 18/20 for every organisation — the exact defect pattern report 2 reproduced live, now surviving one seam downstream, where it is baked into the immutable FILED record and its cryptographic filing declaration.

| Severity | New findings this round | IDs |
|---|---|---|
| Critical | 0 | — |
| **High** | **1** | N-1 — non-IGDS FILED returns carry IGDS Boxes 18/20 (H-03 residual at the file seam) |
| Medium | 0 | — |
| Low | 2 | N-2 frequency binding conditional on org field being set · N-3 type-agnostic duplicate pre-check |
| Informational | 2 | N-4 lock-cap is copy-only · N-5 live E2E now requires operator-assisted email verification |

**Prior-finding resolution tally (source-level; live re-verification outstanding):** Report 1: 6 resolved, 1 partially resolved, 1 not resolved (repo-side), 6 not re-verified/undetermined. Report 2: 9 resolved, 1 partially resolved (N-1), 10 not re-verified. Details in §3.

**Top actions:** (1) fix N-1 with a single shared IGDS-gated derivation helper used by compute, file, and amend, plus a non-IGDS compute→file regression test; (2) execute the §8 live plan — especially the deployment-posture and browser findings this session could not re-verify; (3) remove the demo credential literal that still ships in `docker/run_z_sandbox_tests.sh`.

---

## 2. Project understanding (carried forward + re-confirmed from code)

Django 6 + DRF backend (`apps/backend`), PostgreSQL 17 with 7 schemas and FORCE-RLS, Redis/Celery; Next.js 16 / React 19 frontend (`apps/web`). SQL-first (`database_schema.sql`, `managed=False`), `NUMERIC(19,4)` money, service-layer supremacy, `ATOMIC_REQUESTS` with typed-domain-error commit intent (lockout counters survive 401s). JWT access in JS memory + HttpOnly refresh cookie; TOTP (pyotp, Fernet-sealed secrets, recovery codes, device lockout, session-bound step-up) + WebAuthn; GST engine with rate-history tax codes, F5/F7/F8 services and a SQL twin. The public URLs expose the **z-dev-sandbox Docker mirror** (development settings + Next dev server) via Cloudflare Tunnel — the prior rounds' deployment findings (H-2/H-04/M-01/M-02/M-03) attach to that topology and were **not re-probed this session**.

New since the audited commit: a **verified-email login gate** (P197) — registration mints no tokens, and unverified accounts get a state-blind `invalid_credentials` even with the correct password, with a calm verification re-send. This materially changes E2E logistics (§8.0).

---

## 3. Prior-finding resolution matrix

Status vocabulary: **Resolved (source)** = remediation code read this session, behavior Reasoned, live re-test outstanding. **Partial** = remediation present but a gap remains. **Not re-verified** = the owning file was not re-read; no claim either way. **Undetermined** = partial evidence, decisive file not read.

### Report 1 (`…_2026-12-12_1.md`)

| ID | Finding | Status | Evidence (current tree) | Confidence |
|---|---|---|---|---|
| H-1 | Overlapping GST periods; frequency never consulted | **Resolved (source)**; residual N-2 | `create_return_periods` frequency echo-check (L597–622, typed `filing_frequency_conflict`) + closed-interval overlap refusal (L703–749, typed `overlapping_period`); `_refuse_overlapping_filed_p193` (L100–141) called in `generate_f5` (L808) and `file_return` (L1227); DB backstop trigger `gst.enforce_gst_period_overlap` (schema L7863–7899, org-row `FOR UPDATE` serialization, F5-vs-F5, adjacency allowed) | Reasoned |
| H-2 | Dev stack public (DEBUG/CORS/admin/cookies/dev-server/CSP/rate-limit key) | **Not re-verified** | Settings bodies, compose file, and live headers not re-read/probed this session | Unverifiable here |
| H-3 | Published Owner credentials | **Not resolved (repo side); live validity untested** | `docker/run_z_sandbox_tests.sh` L166/L202 still contain `demo@ledgersg.sg` / `demo1234pass` in plaintext | Verified (literal present) / live Assumed |
| M-1 | `ObjectDoesNotExist` → 500 on write endpoints | **Undetermined** | `generate_f5`/`file_return` still use unguarded `select_for_update().get()` (L797, L1220); whether `common/exceptions.py` now maps `ObjectDoesNotExist`→404 was not re-read | Reasoned (seams) / Unverifiable (handler) |
| M-2 | `mfa_required` password oracle vs doc claim | **Resolved (source)** — via the audit's own "correct the docs + throttle" option | `mfa_service.py` L11–19 now states the honest posture; the no-code probe **charges the device counter** (`auth_service.py` L262–272); passkey twin charges set-wide (P198, L286–303) | Reasoned |
| M-3 | TOTP lockout self-clears; no cumulative cap | **Resolved (source)**; residual N-4 | `lock_count` column (schema v1.2.54, L7919–7923); ladder `(15, 60, 1440)` min, `DEVICE_LOCK_CAP=10` (`mfa_service.py` L56–71); race-safe conditional UPDATE (L253–281); success and recovery-use reset the whole ladder (L300–313, L354–363); `MFA_DEVICE_LOCKED` audit on each lock transition | Reasoned |
| M-4 | Late filing leaves no durable evidence | **Not re-verified** | No `filed_late`/`days_late` in `return_service.py` (grep); owning `gst/serializers.py::get_filing_late` not re-read | Unverifiable here |
| L-1 | Register enumeration; no email-verification gate | **Resolved (source)** | Taken email = silent no-op, identical 201 (`auth_service.py` L108–128); register mints no tokens (L94–96); P197 state-blind unverified login refusal + calm re-mint (L324–339, L347+) | Reasoned |
| L-2 | `/health/` internals; breach corpora unloaded | **Not re-verified** | Health view not re-read; no live probe | Unverifiable here |
| L-3 | Tax-code list ambiguity (no `is_current`/`as_of`) | **Not re-verified** | Catalogue serializer/view not re-read | Unverifiable here |
| L-4 | Dead-route remedy text on filing refusals | **Resolved (source)** | Messages now name the real generation seam `POST …/gst/returns/{id}/` (L1272–1275, L1369–1371); FILED refusal points to the amendment flow (L819–824) | Reasoned |
| L-5 | `access_expires` hard-coded 15 min | **Resolved (source)** | `generate_tokens` reads `SIMPLE_JWT["ACCESS_TOKEN_LIFETIME"]` (L428–432), matching the refresh path (L605–609) | Reasoned |
| L-6 | AGENTS.md doc drift | **Partial** | `AGENTS.md` is now 1,051 lines opening with the PAD TOC (the ~540-line changelog prefix is gone — structure Verified by read); version header currency not checked; `CLAUDE.md` remains changelog-heavy (2,287 lines) | Verified (structure) |
| L-7 | Format-only UEN/GST-no validation | **Not re-verified** | Organisation serializer not re-read | Unverifiable here |
| I-1 | Self-attested filing | **Unchanged (by design)** | `file_return` still accepts any non-blank `filing_reference` (L1174–1180, L1534); no IRAS submission | Reasoned |
| I-2…I-6 | Design boundaries | Not re-verified | — | — |

### Report 2 (`…_2026-12-12_2.md`)

| ID | Finding | Status | Evidence | Confidence |
|---|---|---|---|---|
| H-01 | Credential forms missing `method="post"` | **Not re-verified** | Web auth forms not re-read this session | Unverifiable here |
| H-02 | Overlapping F5 double declaration | **Resolved (source)** | Same four-seam defense as H-1 above; the audit's named regression (`file_refused_when_overlapping_filed_period_exists`) is cited in-code at L1222–1227 | Reasoned |
| H-03 | Non-IGDS returns populate Boxes 18/20 | **Partial — see N-1** | Compute gated twice (L866–885 initial, L999–1022 post-apportionment); SQL twin gated (`v_igds`, schema L2163–2167, L2550–2556, L2618–2623). **`file_return` L1495–1498 remains ungated** | Reasoned |
| H-04 | Non-Secure refresh cookie; plaintext HTTP | **Not re-verified** | `_refresh_cookie.py`/settings/live headers not re-checked | Unverifiable here |
| H-05 | Refresh token in browser-readable JSON | **Not re-verified** | `core/views/auth.py` not re-read | Unverifiable here |
| H-06 | F8 omits acquired-going-concern asset class | **Resolved (source)** | `acquired_as_going_concern` column (schema L7753, L7778–7783, v1.2.55); conjunct `input_tax_claimed OR acquired_as_going_concern` in checklist (L334–341) and declaration cross-check (L2469); outgoing exception kept separate (L2508–2526, typed `going_concern_mismatch`) | Reasoned |
| M-01 | Credentialed CORS reflection | **Not re-verified** | — | Unverifiable here |
| M-02 | WebAuthn RP ID `localhost` on public host | **Not re-verified** | — | Unverifiable here |
| M-03 | Split-host reload session loss | **Not re-verified** | — | Unverifiable here |
| M-04 | Passwordless begin enumerates locked accounts | **Not re-verified** | P198 adds a probe ladder (v1.2.57) but the begin-differential code was not re-read | Unverifiable here |
| M-05 | Forced reset not re-checked at refresh | **Resolved (source)** | Refresh checks `password_reset_required_at` (L511–542, typed refusal); P197 adds an email-verification refresh re-check without blacklisting (L59–69) | Reasoned |
| M-06 | Wrong initial `access_expires` | **Resolved (source)** | Same fix as L-5 | Reasoned |
| M-07 | F8 period selection / mid-month due date | **Resolved (source, primary seams)** | `_one_calendar_month_later` (≈L167–183, day-preserving clamp; 14 Nov→14 Dec); `_outstanding_f5s` bounded by dereg date (≈L186–201); filing gate `outstanding_returns_unfiled` (L1238–1257); `_rederive_f8_segment_if_stale` (L204–277) re-derives live F8 windows after F5 filings under row locks. `create_f8_final` body not fully re-read — selection fix Reasoned from its helper contracts/comments | Reasoned |
| M-08 | Step-up coverage inconsistency | **Not re-verified** | WebAuthn removal / org / GST-settings seams not re-read | Unverifiable here |
| M-09 | Malformed `authenticatorData` → 500 | **Not re-verified** | `webauthn_service.py` not re-read | Unverifiable here |
| M-10 | F8 evidence mutable after review | **Resolved (source)** | `_reset_f8_review_on_mutation` exists (L2309); segment re-derivation clears REVIEWED stamps in the same save (L259–277); mutation seams' call sites Reasoned from docstrings, bodies not fully re-read | Reasoned |
| L-01 | Checklist checks only Box 1 | **Resolved (source)** | `routed` requires FILED/AMENDED **and Box1>0 and Box6>0** (L360–366), with divergence-vs-9% disclosure and per-box remedial copy | Reasoned |
| L-02 | Unbounded GST return listing | **Resolved (source)** | `list_returns` returns a lazy queryset ordered `-period_start, id` (L506–542); view-side limit/offset per the service contract (view not re-read) | Reasoned |
| L-03 | 3 lint warnings | **Not re-verified** | Lint not run | Unverifiable here |
| I-01 | "Filed" is local evidence | **Unchanged (by design)** | See I-1 above | Reasoned |
| I-02 | 14-day privileged enrolment grace | **Unchanged (by design)** | `gate_login_enrolment` still in the login chain (L305–314) | Reasoned |
| I-03 | Audit residue on the mirror | Operator action | `scripts/gc_probe_orgs.py` and `scripts/compact_demo_substrate.py` exist for cleanup; not executed | Verified (present) |

---

## 4. New findings (standard format)

### N-1 — HIGH · The filing seam re-populates IGDS Boxes 18/20 for non-IGDS organisations (H-03 remediation incomplete)

- **Location:** `apps/backend/apps/gst/services/return_service.py::file_return`, L1495–1498.
- **Description:** P193 gated the 18/20 derivation on `org.igds_approved` in `generate_f5` (both the initial derivation L878–885 and the post-apportionment re-derivation L1017–1022) and in the SQL twin. But `file_return`'s "derived boxes are ALWAYS recomputed server-side" block still runs, for every organisation:
  ```python
  gst_return.box18_net_gst_copy = gst_return.box8_net_gst
  gst_return.box20_total_tax = (
      gst_return.box18_net_gst_copy + gst_return.box19_deferred_import_gst
  )
  ```
- **Evidence (code, Verified by read; behavior Reasoned):** grep confirms these are the only three 18/20 assignment sites in the service; the file-seam pair has no IGDS predicate. The DB cannot catch it: `chk_box18_net`/`chk_box20_total` (schema L872–881, re-added L934–947) accept **either** the derived identity **or** the all-zero blank, by design delegating the choice to the service. The 21-box `filing_declaration` snapshot and its SHA-256 receipt are written **after** this block (L1563–1578), so the wrong values are baked into the tamper-evident statutory receipt.
- **Repro path (for the live/browser phase):** non-IGDS org → create closed F5 period → compute (Boxes 18/19/20/21 = 0, `igds_section="not_applicable"`) → review/file with a reference → GET the filed return: expect Box 18 = Box 8 ≠ 0 and Box 20 = Box 18. This is report 2's H-03 live shape, one seam later.
- **Impact:** Every non-IGDS filing writes IGDS-section figures into the immutable FILED record and its declaration hash — the "form-inconsistent return" hazard H-03 described, now at the exact stage a filer transcribes to myTax. Python compute and Python file disagree for the same row. Filed rows are never rewritten (P14 doctrine), so affected records need an explicit reconciliation, not a silent patch.
- **Severity:** High (incorrect statutory-record content on the common filing path). Not Critical: no double-declaration or payment computation change — Box 8 itself is correct; the defect is section leakage.
- **Recommended fix:** Extract one `_derive_igds_boxes(gst_return, org_id)` helper (reads `igds_approved` once under the existing row lock) and call it from all three seams — compute-initial, compute-final, file — and audit `amend_return`/F7 proposal paths for the same pattern (not re-read this session). Regression tests: (a) non-IGDS compute→file asserts 18/19/20/21 stay 0 and the declaration snapshot matches; (b) IGDS compute→file with a Box 19 override asserts 20 = 18+19; (c) Python/SQL parity fixture for both org classes. Reconcile any FILED rows already written with leaked 18/20 via the amendment trail.
- **Confidence:** Reasoned (full path traced; not executed — no runtime environment was provisioned this session).

### N-2 — LOW · Frequency binding is conditional on the org field being populated

- **Location:** `return_service.py` L610–611: `if org_frequency in ("MONTHLY","QUARTERLY") and filing_frequency != org_frequency: raise …`.
- **Description:** An org whose `gst_filing_frequency` is NULL/blank bypasses the echo-check; successive calls can then create a mixed (non-overlapping) calendar — e.g. monthly January, then quarterly Apr–Jun. The overlap gates still prevent any double-declaration (the actual statutory harm), so this is calendar hygiene, not misstatement.
- **Impact:** Pattern inconsistency for orgs with an unset frequency; report 2's recommended explicit frequency-transition workflow was not observed.
- **Fix:** Default/require the org frequency at GST registration; refuse period creation when it is unset (typed error directing to settings), or persist the first used frequency. Test: unset-frequency org → typed refusal or binding.
- **Confidence:** Reasoned; the org model's default was not re-read (**Assumed** nullable).

### N-3 — LOW · Duplicate-window pre-check ignores `return_type`

- **Location:** `return_service.py` L697–701: `GSTReturn.objects.filter(org_id, period_start, period_end).exists()` → silent skip.
- **Description:** An F8 (or F7) row whose window exactly equals a requested F5 slot causes the slot to be silently skipped as "already exists", although no F5 exists for it. Edge case (F8 windows start the day after the last filed F5), but the skip is silent and type-blind while the neighboring overlap predicate is explicitly F5-scoped.
- **Fix:** Add `return_type="F5"` to the exists-check (and to the `.exclude(...)` at L730 for symmetry). Test: F8 occupying the exact window → F5 slot still created or a typed refusal, never a silent skip.
- **Confidence:** Reasoned.

### N-4 — INFORMATIONAL · The TOTP lock "cap" changes copy, not enforcement

`DEVICE_LOCK_CAP = 10` only switches the refusal message to name the recovery-code escape (L227–233); locks still self-clear after 24 h. Post-escalation an attacker holding the password gets ≈5 guesses/day (vs 480/day pre-fix): ≈0.5%/year success vs the audited ≈41% — a ~80× reduction, consistent with the NIST consecutive-failure intent. Acceptable; document that no hard cumulative lockout exists and that recovery-use resets the ladder (a deliberate, sound trade-off). **Reasoned.**

### N-5 — INFORMATIONAL · Live E2E logistics changed: email verification is now a hard login gate

P197 makes unverified logins state-blind-refused; the dev mirror uses `console.EmailBackend` (`development.py:51`) with the P197 outbox, so verification tokens exist only in the API container's logs (the repo's own bootstrap greps them: `scripts/bootstrap_demo_substrate_session40.sh` L34–71). Consequence: the prior rounds' register→login scripts no longer work unaided; external testers need operator log access (§8.0). This is a security improvement, not a defect — but any future audit that "reproduces" the old scripts will misread the refusal as a regression. **Verified (code read).**

Also noted (informational): the P193 trigger comment claims "the house schema carries NO extension dependencies" (schema L7855–7856) while L59 executes `CREATE EXTENSION IF NOT EXISTS "btree_gist"` — a stale justification, harmless to behavior. The trigger choice itself remains sound.

---

## 5. MFA deep-dive — current-code verdict

| Control | Current state (source) | Confidence |
|---|---|---|
| Oracle posture | Honest documentation + the no-code probe charges the device 5-strike counter; passkey twin charges set-wide (P198); account counter untouched (password was correct) | Reasoned |
| Lockout ladder | 5 strikes → lock; cumulative `lock_count` escalates 15 min → 60 min → 24 h; F() increments + conditional UPDATE (race-safe); `MFA_DEVICE_LOCKED` audit per lock transition; success/recovery reset the ladder | Reasoned |
| Anti-replay | Counter pin inside the UPDATE's WHERE (concurrent same-code double-verify loses) | Reasoned |
| Comparison | `hmac.compare_digest` on encoded bytes (non-ASCII-safe) | Reasoned |
| Recovery codes | sha256 at rest, normalised, conditional single-use consume, bypass lock, reset ladder | Reasoned |
| Login chain order | lock gate → password → counter reset → forced-reset gate → TOTP/passkey gates → org-policy enrolment gate → breach screen → **verified-email gate (state-blind)** → mint | Reasoned |
| Refresh | Re-checks forced-reset (typed refusal) and email-verification (typed, non-blacklisting); configured lifetime metadata | Reasoned |
| Step-up | `require_step_up(scope="filing", sid=…)` under the filing row lock (L1265–1267); coverage parity across other sensitive seams **not re-verified** (prior M-08) | Reasoned / Unverifiable |
| Not re-verified | WebAuthn begin enumeration (M-04), authenticatorData parsing (M-09), passkey-removal step-up (M-08), RP ID config (M-02), key rotation command | — |

**Verdict:** the TOTP core is materially stronger than at the audited commit; the two prior MFA mediums (M-2, M-3) are remediated as the audits recommended. Remaining MFA risk is concentrated in the un-re-verified WebAuthn seams and the deployment posture.

## 6. GST deep-dive — current-code verdict

**Defense-in-depth now present (all Reasoned):**
- **Calendar integrity:** frequency echo-check + create-side overlap refusal + compute-side and file-side filed-overlap gates + DB trigger with org-row serialization; adjacency correctly allowed; F7 window-sharing and F8 type correctly exempted.
- **Filing gate census** (`file_return`): blank-reference refusal (service boundary, not just serializer) → override allow-list + ≥10-char reason → filed-overlap → F8 outstanding-returns gate → MFA step-up → FILEABLE_STATUSES (DRAFT not fileable) → segregation-of-duties (≥2 filing-capable members) → open-period refusal (SGT date-line) → staleness on the **tax-point** basis (documents + journals) → review gate for overrides and legacy-fallback rows → NaN/Infinity refusal → Box-13-only negativity refusal → 21-box SHA-256 declaration receipt → F8 segment re-derivation → cache invalidation (failure never fails the filing).
- **IGDS separation:** correct at compute and in the SQL twin; **broken at file (N-1)**.
- **F8:** conjunct asset class (claimed OR acquired-as-going-concern), day-preserving one-calendar-month due date, outstanding-F5 filing gate, live-segment re-derivation with review-stamp clearing, truthful Box1+Box6 checklist with 9% reconciliation disclosure.
- **Partial exemption:** reg-35 test branch, reg-33 numerator treatment, reg-29(3) incidental declaration bounded by the non-reg-33 pool, RC/marketplace exclusion from the apportionment basis, whole-percent rate, De Minimis disclosure-only. Source-consistent with the cited IRAS e-Tax Guide paragraphs; **not independently recomputed this session** (prior round's live arithmetic pass is carried forward as prior evidence, not re-verified).

**Regulatory assessment delta vs report 2 §8:** "Filing calendar integrity: Not adequate" → **guarded at four seams (Reasoned); live re-test pending**. "IGDS vs general-form separation: Not adequate" → **still not adequate at the filing boundary (N-1)**. F8 rows improve from "material gaps" to "remediated in source; scenario tests pending". Electronic filing remains record-then-transcribe (I-1/I-01) — product copy must keep saying "recorded as filed".

---

## 7. What could not be verified (consolidated)

Live deployment posture (H-2/H-04/M-01/M-02/M-03), browser-form password leakage (H-01), refresh-token JSON exposure (H-05), central 404 mapping (M-1), filing-lateness surface (M-4), health payload (L-2), tax-code catalogue clarity (L-3), UEN checksums (L-7), WebAuthn seams (M-04/M-08/M-09), lint/test/build gates, and **all live behavior**. Each maps to a named file/endpoint in §3 and a scenario in §8.

---

## 8. Live E2E plan (delivered, NOT executed — exact commands for the operator/tester)

### 8.0 Preconditions and safety
- Synthetic identities only (`audit-r3-<rand>@example.com`); never write to the shared demo org; filing references explicitly `AUDIT-SIMULATED-R3-*`; no load/DoS; pace requests (register/login IP limits may be shared-bucket behind the tunnel per report 1 H-2).
- **Email verification (N-5):** after registering, the operator retrieves the token from the API container: `docker logs <api-container> 2>&1 | grep -oE 'verify-email\?token=[A-Za-z0-9_-]+' | tail -1`, then:
  ```bash
  curl -sS -X POST https://ledgersg-api.jesspete.shop/api/v1/auth/verify-email/confirm/ \
    -H 'Content-Type: application/json' -d '{"token":"<TOKEN>"}'
  ```
- Record every created entity ID for the cleanup ledger; hand to the operator for `scripts/gc_probe_orgs.py`.

### 8.1 Scenario matrix

| # | Scenario | Method / expected outcome |
|---|---|---|
| S0 | Posture recon | `GET /health/` + `/api/v1/health/` (internals? L-2); unknown route with `Accept: text/html` (DEBUG URLconf? H-2); `OPTIONS /api/v1/auth/login/` with `Origin: https://evil.example` (reflection + credentials? M-01); `GET /admin/`; plaintext `http://…/api/v1/auth/refresh/` (redirect? H-04); HSTS/CSP headers; web HTML for Turbopack/HMR markers |
| S1 | Register/login oracle closure | Fresh vs taken email → **identical 201, no tokens** (L-1); pre-verify login (correct password) → generic `invalid_credentials`; verify (§8.0) → login 200; inspect `Set-Cookie` for `Secure` (H-04) and JSON body for a `refresh` key (H-05); `access_expires` vs JWT `exp-iat` (L-5/M-06) |
| S2 | Org bootstrap | GST-registered Pte Ltd; bad UEN/GST-no formats (L-7); note org `gst_filing_frequency` default (N-2) |
| S3 | Catalogues | Tax codes (duplicate-code rows? `as_of` filter? L-3); COA seed |
| S4 | Documents & arithmetic | Reuse report 1 §4.1 fixture (SR 1,000.00/100.05/0.50; ZR 500; ES 200; CN −100; TX 400; TX-E 100) → approve → hand-check F5 Boxes 1–8/13 to the cent |
| S5 | **Calendar integrity (H-1/H-02 regression)** | Org QUARTERLY + body MONTHLY → 400 `filing_frequency_conflict`; create Q4 then monthly Oct → 409 `overlapping_period`; Sep-end/Oct-start adjacency → 201; ghost-ID generate/file → **404 not 500** (M-1) |
| S6 | **N-1 probe (the key new test)** | Non-IGDS org: compute closed period → assert 18/19/20/21 = 0 → review → file (`AUDIT-SIMULATED-R3-*`) → GET: **if Box 18 = Box 8 ≠ 0, N-1 confirmed live**; capture the `filing_declaration` boxes + hash |
| S7 | Filing gates | Blank ref → 400; stale compute (post-compute CN) → 400; open period → 400; overrides w/o reason → 400; negative Box 13 → 400; two-member org reviewer=filer → 400 `reviewer_filer_same` |
| S8 | MFA lifecycle & ladder | Enrol (wrong pw → 400), confirm, 8 recovery codes; login gate `mfa_required`; **5 no-code probes → `mfa_locked` ~15 min** (M-2 throttle); after expiry 5 wrong codes → **~60 min** (M-3 ladder); replay → `invalid_totp`; recovery while locked → pass + ladder reset; step-up on file and on disable |
| S9 | Passkeys | Begin → `public_key.rp.id` (M-02); unknown vs locked email begin differential (M-04); malformed `authenticatorData` (invalid base64 / 1-byte) → typed 400 not 500 (M-09); removal step-up parity (M-08) |
| S10 | Isolation/JWT | Cross-tenant ghost probes ×10; `alg=none`, tampered payload, refresh-as-access → all refused |
| S11 | Browser (Chromium/Playwright) | JS-disabled login submit → **URL must not contain `password=`** (H-01); early-hydration click; login → full reload → session persistence (M-03); filed-return panel shows lateness disclosure (M-4) |
| S12 | Cleanup | Delete/reconcile all created entities; report residue list |

### 8.2 Suite commands (operator environment, not the tunnel)
```bash
# backend (Python 3.12+, Postgres 17 + RLS schema, Redis; per docker/README.md topology)
cd apps/backend && pytest -q
# targeted regressions named by the audits + N-1
pytest -q tests/gst -k "overlap or frequency or igds or f8"
# web
cd apps/web && npm ci && npm run typecheck && npm run lint && npm test
npm audit --audit-level=high
```

---

## 9. Verification ledger (this session)

| Check | How | Result |
|---|---|---|
| Clone + HEAD pin | `git clone`, `git rev-parse` | `4c3301b` — Verified |
| Commit-range diff vs `189b1cf9` | background `git fetch --unshallow` | **Not completed** — Unverifiable |
| Prior reports ingested | full reads | Both, in full — Verified |
| Overlap/frequency/IGDS/F8/MFA/auth code paths | full-section reads + greps cited above | Reasoned findings §3–§6 |
| N-1 file-seam leak | grep of all 18/20 assignment sites + full `file_return` read + CHECK read | Reasoned (high confidence) |
| Demo credential literal | grep `docker/run_z_sandbox_tests.sh` | Present — Verified |
| Live probes / browser / suites / lint | — | **Not run** (tool budget exhausted) |

## 10. Remediation order

1. **N-1** (High): shared IGDS-gated derivation helper across compute/file/amend + the two regression tests + reconcile affected FILED rows via amendment.
2. **Execute §8** against the live mirror — the ten un-re-verified prior findings (especially H-01 forms, H-05 refresh JSON, H-04/M-01 posture, M-1 handler) are the largest remaining unknowns; do not treat source remediation as deployment remediation (report 2's own warning).
3. **H-3 repo hygiene:** remove the `demo1234pass` literal from `docker/run_z_sandbox_tests.sh` (and any doc echoes); rotate on the mirror.
4. N-2/N-3 as a small typed-refusal batch with tests; re-verify M-4 lateness surface and L-2/L-3/L-7.
5. Run the full gates (§8.2) on the documented topology; publish a deployment attestation (live SHA, headers, cookie flags) as report 2 §9-P2 required.

## 11. Handoff

Fixed-in-source since the audited commit: overlap/frequency (4 seams + trigger), IGDS compute+SQL gate, TOTP ladder + honest oracle posture + probe charging, register/login enumeration closure + verified-email gate, token lifetime, refresh re-checks, F8 asset class/due-date/outstanding gate/review invalidation/checklist truth, listing pagination, filing remedy copy. **Open:** N-1 (release-blocking for statutory filing), the un-re-verified deployment/browser/WebAuthn set, demo-credential literal, and the entire live re-validation. This report is engineering analysis, not an IRAS compliance certification; a Singapore GST practitioner should still validate the manual-only boxes and partial-exemption elections before production reliance.

---

**Key limitation, stated plainly:** no live request was sent this session — every behavioral claim is source-level (Reasoned); the single High finding (N-1) is a traced code defect with an exact live repro recipe (S6) awaiting execution.
