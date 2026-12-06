# Remediation Plan — P106: the GL-truth + Peppol-identity + audit-diff + Docker-cloud batch

> **Date:** 2026-12-06 · **Sprint:** P106 · **Session:** 233
> **Source register:** the two NEW independent audits committed at
> `26d90123` — `docs/Independent_Code_Review_Audit_Report_2026-12-06_1.md`
> (R1) and `docs/Independent_Code_Review_Audit_Report_2026-12-06_2.md`
> (R2) — validated finding-by-finding against the codebase BEFORE this
> plan was written (the closure sweep of the 2026-12-05 reports is
> already P95–P105; every code from those reports is CLOSED or refuted
> except the standing forward register).
>
> **Baseline reproduced before any change:** backend **1703 passed +
> 1 failed ×2** (52.55s + 80.69s — the single failure is the session's
> own find F-0 below, an environment-coupling defect in the repo's own
> documented `.env` creation path; the P105-documented 1704 ×2 is
> reproduced modulo that find) · vitest **905/905 (113 files)**
> (180.09s) · the dev stack live (PG 17 rootless :5432, Redis 7.2.5
> :6379, backend :8000, web :3000, the canonical substrate seeded,
> login 200) · `git pull` clean (HEAD `26d90123`) · both databases at
> v1.2.13 — **35 domain objects / 117 policies** probed live ·
> mobile-nav 17/17 + translate PROBE PASS (the standing code read; the
> 44th live verdict rides the closing gate).

## 0. The validation ledger (every finding, checked against the code)

### R1 (report 1) — the GST/regulatory audit

| Code | Claim | Verdict (this session, live) |
|---|---|---|
| H-01 | Reverse-charge purchases: F5/GL diverge, AP overstated | **CONFIRMED** — `journal_service.post_invoice` L500-598: `gst_amount += line.gst_amount` for every line, `is_reverse_charge` referenced NOWHERE in `apps/journal` (grep), AP credited `total_incl` (net+GST) for RS lines, nothing to 2600 |
| H-02 | Non-claimable input GST capitalised into 1600 | **CONFIRMED** — same accumulation; `is_claimable` referenced NOWHERE in journal/banking/invoicing (grep); F5 excludes it from Box 7 (calculation_service L278) so the divergence is GL-only |
| M-01 | Box 13 includes reverse-charged purchases | **CONFIRMED** — calculation_service L281-289: the RC branch does `boxes["box13"] += amount` (and box1/box14/box6); an RC-purchase-only period reports phantom revenue |
| M-02 | No apportionment / partial-exemption logic | **CONFIRMED absent** (grep) — register forward + the README known-limitations disclosure (this sprint's docs batch) |
| M-03 | TX-E reported in Box 5 | **CONFIRMED** (seed `f5_purchase_box=5`, `is_claimable=FALSE`) — register forward (a code-semantics decision needing operator input); disclosed in the known-limitations section |
| M-04 | Time-of-supply / deposits outside F5 | **CONFIRMED absent** — register forward; disclosed |
| M-05 | Peppol ID: wrong SG format + precedence bug | **CONFIRMED both** — `xml_mapping_service.py:222` `org.peppol_participant_id or f"0195:{org.uen}" if org.uen else None` parses as `(A or B) if org.uen else None`; the `0195:SGUEN<UEN>` format independently re-verified this session against Peppol Directory/SAP/IMDA-derived guides (the audit's Reasoned → now Verified). **FIX THIS SPRINT** |
| M-06 | PINT-SG validation is a local subset | **CONFIRMED** (13 assertions; hand-written XSDs) — docs claim downgrade this sprint; the official-artefact vendoring registered forward |
| M-07 | Breach log has no notification clock | **CONFIRMED absent** (no timedelta/deadline/overdue in the breach service) — register forward (a schema + beat + surface batch of its own) |
| M-08 | Prescribed periods / F7-F8 / Box 18-21 | **CONFIRMED mixed** — register forward; disclosed |
| L-01 | CSP report view: no size cap / rate limit / whitelist | **CONFIRMED** — `security.py csp_report_view` logs the full attacker-controlled `request.data` with no bound. **FIX THIS SPRINT** |
| L-02 | Org delete returns 204 with a JSON body | **CONFIRMED** — `organisations.py:135`. **FIX THIS SPRINT** |
| L-03 | PDF heading falls to the raw enum | **CONFIRMED** — `invoice_pdf.html` else-branch renders `{{ document.document_type }}`. **FIX THIS SPRINT** |
| L-04 | compose api published on all interfaces | **CONFIRMED** — `docker-compose.yml:109` `"8000:8000"` while db/redis are loopback-bound. **FIX THIS SPRINT** (folds into P106-E) |
| L-05 | Documentation drift (PAD/README security rows) | **CONFIRMED in part** — the README security table's "CSP report-only"/"Argon2 available" rows contradict production.py (enforced since P97; argon2-cffi removed P72). **FIX the README rows THIS SPRINT**; the PAD backlog registered forward |
| L-06 | Suite not hermetic (.venv paths ×4, live Redis ×21, Pango) | **CONFIRMED** — register forward (a test-infra posture change; conflicts with the zero-skip doctrine — needs its own design pass) |
| I-01..I-04 | informational | no action (I-04's non-superuser smoke is already the standing rls_smoke gate in every sprint) |

### R2 (report 2) — the compliance/security audit

| Code | Claim | Verdict |
|---|---|---|
| H-01 | F5 seams: FX fallback / document_date basis / manual boxes | **PARTIALLY** — the FX path fails CLOSED at posting (P82: `resolve_rate` raises; base_* stamped), so the `COALESCE(NULLIF(base,0), line)` fallback only reads legacy/unstamped rows; document_date basis is the documented IRAS position; manual-box cross-validation registered forward (tied to M-04 time-of-supply) |
| H-02 | PINT-SG conformance unproven live; ProfileID caller-supplied | **CONFIRMED** (`xml_generator_service.py:70/171` reads `mapped_data.get("profile_id")`) — the ProfileID server-side pin **FIX THIS SPRINT**; the live sandbox round-trip registered forward (external service); README copy downgraded |
| H-03 | No production superuser guard | **REFUTED** — `config/settings/production.py:189-229` carries the P95/A05 boot guard `ledgersg.E095` (rolsuper OR rolbypassrls → `manage.py check` fails the boot). The dev/compose superuser posture is the documented P62 doctrine, not a production path |
| H-04 | Serializer 0.0001 tolerance + posted-header mutability | **CONFIRMED (part 1)** — the DB contract has been EXACT since v1.2.7/P96-A17 (`journal.validate_balance`: `v_diff <> 0` raises); the serializer's `> 0.0001` (L130, L186) is the stale pre-v1.2.7 shape → a 0.0001-imbalance entry passes validation then dies at COMMIT with a 500-class error. **FIX THE TOLERANCE THIS SPRINT**; the posted-header freeze registered forward (an API behaviour change) |
| H-05 | 246 audit rows `changed_fields` NULL | **CONFIRMED, root cause found** — the SQL trigger DOES compute the diff (the v_changed loop); the NULL rows come from `audit.append_event` (§ the SECURITY DEFINER writer): its INSERT (L4307) omits `changed_fields` entirely and the column has NO default; the Python `AuditEventLog.emit()` has no changed-fields parameter either. **FIX THIS SPRINT** (schema v1.2.14) |
| H-06 | rotation outstand() soak | The fix landed P105 (RED-first ×3). **THE SOAK TESTS THIS SPRINT** (the compact form: bulk-revoke kills N successors; revoke-during-rotation sequence) |
| M-01 | 39 broad excepts / 1 print / 1 assert | CONFIRMED as residue — register forward (a hygiene batch; none is a defect) |
| M-02 | number-allocation concurrency | register forward (the unique-backstop constraint is a schema change; the P100 allocator holds the row lock) |
| M-03 | access token in JS memory | accepted risk — docs reword this sprint (the honest blast-radius copy) |
| M-04 | PDPA erase-block not evidenced | **REFUTED** — `tests/security/test_pdpa_p102.py::test_erase_redacts_pii_and_keeps_the_floor` (L430) pins exactly the anchored-rows survival; the anonymise-in-place design IS the audit's own recommended alternative |
| M-05 | SGT/UTC date-line class | register forward (P84 fixed the known instance; the sweep is its own batch) |
| M-06 | doc corpus outgrows the gate | partially addressed (this plan + the known-limitations section); the archival refactor registered forward |
| M-07 | bundled audit_runner vacuous PASS | noted — the `skills/` tree is EXCLUDED from code checking/testing/compilation by this session's operator instruction; no change |
| L-01 | `.env.example` thin | **REFUTED** — the backend `.env.example` is sweep-verified complete (env_example_sweep zero drift, re-run this sprint); the audit sampled the ROOT index file, which is a map by design |
| L-02 | no repo-wide query budget | register forward |

### F-0 — this session's own find (the baseline failure)

`tests/security/test_account_security_p101.py::TestRateLimitKeying::test_default_keying_ignores_the_forwarded_header`
failed on BOTH baseline runs of a FRESH sandbox built through the
repo's own documented path (`docs/ledgersg-dev-sandbox-setup-and-
configation_SKILL.md` §6: `sed … .env.example > .env`). Root cause:
`.env.example` documents `RATELIMIT_IP_META_KEY` as "UNSET (the
default — blank)" and ships the line `RATELIMIT_IP_META_KEY=` — but
`python-decouple` resolves the blank line to `""`, not the settings'
`default=None`, so `RATELIMIT_IP_META_KEY = config(..., default=None)`
returns `''` and the P101 default-keying assertion (`is None`) fails.
The documented "blank = unset" contract is not honoured by the code.
**FIX THIS SPRINT** (blank→None normalisation at the source — the
existing failing test IS the RED pin).

## 1. The work items (TDD, RED-first)

### P106-A — the GST GL-posting truth (R1-H-01 + R1-H-02 + R1-M-01)

- **A1 — the posting split.** `journal_service.post_invoice` stops
  treating every purchase line's GST identically. Per line, through
  `select_related("tax_code")` (the N+1 discipline — one query for the
  whole loop, replacing the current two `.all()` passes):
  - **RC lines** (`tax_code.is_reverse_charge`): the self-assessment
    posts BOTH sides — `Dr 1600` (the claimable portion; `RS` is
    seeded claimable) / `Dr expense` (the non-claimable portion) /
    `Cr 2600` (the FULL RC GST). AP is credited **NET only**
    (`total_incl − rc_gst`): the overseas supplier never charged the
    GST.
  - **non-claimable lines** (`is_claimable = FALSE`, non-RC): the GST
    is added to the line's expense-account cost (`Dr expense` net +
    blocked GST), never `Dr 1600` — it is not a receivable from IRAS.
  - **claimable lines**: unchanged (`Dr 1600`).
  - Purchase CREDIT NOTES keep the reversal symmetry (every leg
    flips); sales documents are unchanged (output tax is always
    payable; RC is a purchase-side concept).
- **A2 — the F5 Box 13 fix.** `calculation_service.get_f5_box_amounts`:
  the RC branch stops feeding `box13` (an RC purchase is not revenue);
  box1/box6/box14 keep the P95 shape. The fuller P&L-account basis for
  Box 13 is registered forward (the document-side source stays the
  honest cut for a bookkeeping platform).
- **A3 — the reconciliation invariant (the permanent probe).** A NEW
  `tests/invariants/test_gl_f5_reconciliation_p106.py` — audit 1's
  Appendix-A probe as the standing gate: a fixture mixing `TX`, `BL`,
  `RS` (+ `SR` for the sales side) posting through the production path,
  then: `∑GL(1600) − ∑GL(2600) == −Box 8`; `∑GL(1600) == Box 7`;
  `∑GL(2600) == Box 6`; AP == net for the RC invoice; the blocked GST
  lands in the expense account; `Box 13 == sales revenue only`;
  `Box 5/7/14` carry the P95 shape. ~10 tests, RED-first against the
  current code.

### P106-B — the Peppol participant identity (R1-M-05)

- **B1 — the derivation.** `xml_mapping_service._map_supplier`: `org.peppol_participant_id or (f"0195:SGUEN{org.uen}" if org.uen else None)` — the parenthesised form fixes the precedence discard; the `SGUEN` prefix fixes the format (independently re-verified this session).
- **B2 — the generator pin.** `xml_generator_service`: the endpoint ProfileID is pinned server-side to the PINT-SG production profile (the caller-supplied `profile_id` from `mapped_data` no longer decides the profile — R2-H-02's cheap half).
- **B3 — the reference sites.** `contact_service.py:304`, `ap_storecove_adapter.py:50/140/249`, `database_schema.sql:190` comment — the SGUEN form everywhere (the schema comment rides the v1.2.14 batch).
- RED-first: the explicit-ID-without-UEN case (the discarded-ID bug); the UEN fallback renders `0195:SGUEN<UEN>`; both-absent → None; the generator's pinned profile.

### P106-C — the audit-trail diff completion (R2-H-05, schema v1.2.14)

- **C1 — append_event computes the diff.** The SECURITY DEFINER writer gains the changed-fields computation: when `p_old_data` and `p_new_data` are both present, `changed_fields` := the keys where they differ (the trigger's own semantics); otherwise `'{}'`. Every existing emission site inherits the fix — no per-site Python changes.
- **C2 — the column contract.** `audit.event_log.changed_fields` gains `DEFAULT '{}'` + `NOT NULL` (the fresh-load CREATE TABLE updated; the idempotent re-apply block: backfill `UPDATE … SET changed_fields = '{}' WHERE changed_fields IS NULL` then `ALTER … SET NOT NULL` — re-running is a no-op).
- **C3 — the model.** `AuditEventLog.changed_fields` stays `string[]` (the `?? []` render is defence-in-depth and stays).
- **C4 — the pins.** A schema-shape test (column NOT NULL + default via information_schema) + a service test (an UPDATE-shaped emission with old/new lands the diff; a CREATE-shaped emission lands `'{}'`).
- **C5 — the version.** `database_schema.sql` header v1.2.13 → **v1.2.14**; the §13 ladder row; both live DBs re-applied idempotently; the drift gates expected to hold (no new tables/policies — the object count stays **35/117**).

### P106-D — the small hardening set

- **D1 (R1-L-02):** `OrganisationDetail.delete` returns a bodyless 204 (the HTTP contract).
- **D2 (R1-L-03):** the PDF heading map — TAX INVOICE / TAX CREDIT NOTE / TAX DEBIT NOTE (gst-registered), INVOICE / CREDIT NOTE / DEBIT NOTE otherwise; the raw enum never renders.
- **D3 (R1-L-01):** `csp_report_view` — a bounded body (8 KB read cap; over-cap → calm 204, nothing logged), a whitelisted field subset for the log line (document-uri, violated/effective-directive, blocked-uri, status-code), the full payload never logged.
- **D4 (R2-H-04 part 1):** the journal serializers' balance checks move to EXACT equality (validate() + the `balanced` totals field) — aligned to the v1.2.7 DB contract; the 0.0001 comment updated to record the P106 alignment.
- **D5 (F-0):** `config/settings/base.py` normalises blank→None for `RATELIMIT_IP_META_KEY` (the documented "blank = unset" contract); the existing P101 test is the RED pin.
- **D6 (R2-H-06 soak, compact):** +2 rotation tests — the bulk revoke kills N successors (a 3-rotation chain, then password-change, then zero live sessions); the revoke-during-rotation sequence (rotate, revoke the OUTSTANDING predecessor by jti, assert the successor survives and the revoked row is gone).

### P106-E — the Docker cloud-deployment completion (the operator's register + R1-L-04)

The P104 gate already pinned the five-service shape (db/redis/api/celery/beat, `apps/web` deliberately excluded). P106 completes the CLOUD half:

- **E1 — the api bind knob (L-04).** `docker-compose.yml`: `ports: - "${LEDGERSG_DOCKER_API_BIND:-127.0.0.1}:8000:8000"` — loopback by default (the L-04 fix), `0.0.0.0` for a cloud host where agents drive the API off-host. The p93 gate's exact-match assertion is updated to the bind-form contract (RED-first).
- **E2 — the orchestrator's remote-driving seam.** `backend_api_service_docker.sh`: `LEDGERSG_API_URL` (default `http://127.0.0.1:8000`) now feeds `seed`/`smoke`/`health` — a cloud operator or an off-host agent drives the published API without editing the script; the help text's stale suite count (1673) replaced with the live manifest count; the `up` banner documents the bind knob; v2.5.0.
- **E3 — the health check's serving-posture probe.** `tests/check_docker_health.py`: a NEW check — the db container's `ledgersg_app` role connects and `rolsuper` is false (the least-privilege RLS-serving posture proven inside the stack); the both-databases probe also pins the policy count (117). The self-test's fake client extended in step.
- **E4 — the initdb drift echo.** `02-test-db.sh`: the policy count joins the version line (stale-volume drift visibility). The P98/P104 contracts (test_ledgersg_dev, POSTGRES_TEST_DB, the mount guard) unchanged.
- **E5 — the gates.** The Docker static gates re-proven + the new P106 pins (the bind form, the URL seam, the app-role probe, the policy-count pin) — the family count moves 28 → 28+N.

### P106-F — the docs batch (the operator's standing deliverables)

- README: the P106 milestone + the Current-Status rows + the **NEW "Known limitations (GST scenarios not yet modelled)"** compliance subsection (M-02 apportionment, M-03 TX-E semantics, M-04 time-of-supply, M-08 F7/F8/IGDS — R1's honest-disclosure ask) + the InvoiceNow row downgraded to "XML generation + subset validation; AP-side validation required" (M-06/R2-H-02) + the security table's stale CSP/Argon2 rows corrected (L-05) + the Docker-alternative note gains the bind/URL knobs.
- AGENTS.md + CLAUDE.md heads (CLAUDE 2.103.0) — the P106 entry.
- The corpus manifest (backend 1704 → 1704+N / web 905 → 905+M / e2e 74) + the six status surfaces via `scripts/status_block.py` (the P84 gate).
- `docs/DEPLOYMENT.md`: rewritten as the **fresh-host step-by-step guide** (from `git clone` to a serving stack: PG, roles, schema, Redis, venv, node, env files, servers, substrate, the Docker alternative, the closing verification matrix) + the §13 ladder row (v1.2.13 → v1.2.14) + the §4/§7 counts.
- `API_CLI_Usage_Guide.md` 3.40.0 + the P106 addendum (the RC/BL posting contract, the Peppol ID format, the audit changed_fields shape, the bodyless 204, the sessions soak).
- Both posters (`docs/ledgersg-poster_ds1.html`, `docs/ledgersg_poster_qw4.html`): the P106 history line + the new counts.
- `docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`: §8 readiness numbers post-P106 + the F-0 lesson (the blank-knob `.env` coupling — the §6 path now safe) + this session's environment experience.
- The root `.env.example`: the P106 re-verification entry + the two new DOCKER knobs documented in the index (they are orchestrator/compose reads, not Django settings — the Django sweep stays zero-drift).
- `worklog.md` + `docs/session_233.md` + the screenshots (898+).

## 2. The verification gate (POST-change, the full table)

pytest full ×2 (1704 → 1704+N: the A3 invariant batch + the B/C/D/E pins, with F-0's failure closed) · vitest (905 → 905+M — any web-side pins; expected 0 for this batch unless the docs surfaces need them) · tsc 0 · eslint 0/0 · ruff 0 tree-wide · `make lint-mechanical` 0 · `make format-check` 0 · mypy ratchet measured (≥675/823, the tier conventions) · **e2e:full 74/74** · mobile-nav + translate + the agent-browser live walk — the FORTY-FOURTH consecutive TailwindCSS-v4 verdict (the 375px drawer probes) · rls_smoke 13/13 as ledgersg_app · the corpus gate 4/4 (the manifest bumped FIRST) · the schema gates (v1.2.14 header + the §13 ladder + the 35/117 counts UNCHANGED) · the Docker gates (28 + the P106 pins, static — no daemon in this sandbox; the live build proof stays re-registered) · the env sweep zero drift · the screenshots pixel-verified (the A-batch money shot: the trial-balance/GST-F5 surfaces; the standing dashboard/banking/mobile-nav set) · both live DBs re-applied at v1.2.14 (the idempotent patch path).

## 3. Registered forward (deliberately not executed)

M-02 apportionment + the attribution table (R1) · M-03 TX-E rename/split (R1) · M-04 time-of-supply + the manual-box cross-validation (R1+R2-H-01) · M-07 the breach notification clock (R1 — a schema + beat + surface batch) · M-08 prescribed periods/F7-F8/IGDS confirmation (R1) · the official PINT-SG artefact vendoring + the live AP sandbox round-trip (R1-M-06/R2-H-02) · the posted-header freeze (R2-H-04 part 2) · the number-allocation unique backstop (R2-M-02) · the broad-except/print hygiene batch (R2-M-01) · the date-line sweep (R2-M-05) · L-06 hermetic-suite posture (R1) · the PAD/doc-corpus archival refactor (R1-L-05/R2-M-06) · the repo-wide query budget (R2-L-02) · MFA (long-term) · the live Docker build proof (no daemon in this sandbox) · F-13 · the audit-log export/digest surface · the breach-log e2e spec (the P105 forward register, carried).
