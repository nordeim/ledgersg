# REMEDIATION PLAN — P186 (2026-12-11, session 382)

## M-05 — the filing-reminder delivery outbox (the P185 forward register's own head: audit 2's M-05 "Reminder retries are not idempotent … Selection uses only today/due date; there is no durable delivery record. The docstring itself says a same-day rerun re-sends email. A later-org failure and retry repeats earlier successful sends." + the mandated re-validation batch (the audit pair's landed P179/P182/P183/P184/P185 state, the mobile-nav verdict, the vitest/playwright config review, the owner's `78368d06` session-log update against the static gates) — THE FIRST NEW TABLE SINCE P139: schema rung v1.2.50 → v1.2.51 ADDITIVE-ONLY (ONE new table `gst.reminder_delivery`, the census 39/129/34 → **40/133/35**), NO API contract change (the guide stays 3.98.0 — the sweep's return dict gains two reporting keys only, a beat-log surface, not an API)

| Item | Value |
|---|---|
| Input | The owner's continuation cycle (refresh → docs → env → the audit pair's standing register → the mobile-nav verdict → the vitest/playwright config review → the remediation plan saved under docs/ with the P183/P184/P185 naming convention → TDD execution → the session screenshots → .env.example → the DEPLOYMENT/API-guide/poster/SKILL/docs batch → the backend Docker + docker/ z-sandbox families re-verified → the corpus bump → worklog → commit + push through the SSH wrapper, main only). The workspace pulled to `78368d06` (the owner's session-log update carrying `docs/session_382.md` — the raw log of the owner's own P185 session over the pushed `6b7998c6`). The environment SURVIVED the recycle whole (PG 17 :5432 at the v1.2.50 rung, Redis PONG, backend :8000, web :3000, the demo substrate intact — the §8 survival walk needed only verification, no rebuild) |
| Base | `78368d06` (HEAD at pull; the session-382 handover log commit over the pushed P185 state) |
| Doctrine | The P10/M-13 honest-ratchet doctrine and the P65/CFG-M1 floor(measured) convention. The P155/P182 upsert idempotence doctrine (UNIQUE(org_id, snapshot_date) — the beat-sweep's own "safe to re-fire" contract; the outbox's UNIQUE is the same idea at the delivery grain). The P104/P106/P136 house table pattern: CREATE IF NOT EXISTS + the §17b four-policy RLS block + the P133 trigger-by-class + the master §15 grants + the census re-pin (11 test files) + the five-site vocabulary CHECK. The audit's own fix text: "Persist unique `(return_id, milestone_day, recipient)` delivery evidence through an outbox/claimable row. Test org A success, org B failure, retry, and concurrent workers; A must not duplicate." |
| Standing gate at base | The full matrix green at base (re-verified this session by execution: static families 249 rows, the Docker family 78 rows, mobile-nav verdict #159 **17/17** — no TailwindCSS v4 bug, the full pytest **3118/3118**; the environment survived — PG at v1.2.50 with the `uq_webauthn_challenge_live_kind` index verified live, Redis PONG, backend :8000 healthy with the substrate (login 200), web :3000 up (307)) |
| The decision (the open questions this cycle answers) | **(1) THE OUTBOX ROW IS THE DELIVERY EVIDENCE, NOT A QUEUE.** The sweep keeps its single-pass shape (discover → milestone → send), but every send is preceded by a claim: `INSERT ... ON CONFLICT DO NOTHING` against `UNIQUE(return_id, milestone_day, recipient_email)` — the insert wins = this worker owns the delivery (send + stamp `sent_at`); the conflict = another worker (or an earlier run) already delivered (skip, count `deduped`). The row is written BEFORE the send (the claim) and stamped after (the evidence) — a crashed worker leaves an unstamped claim, which the next run treats as claimable via `claimed_at`/`claim_expires_at` (a 15-minute lease; an expired claim is re-claimable, the send is retried, the UNIQUE still dedupes the recipients who got theirs). **(2) THE MILESTONE KEY IS `(return_id, milestone_day, recipient_email)`** — the audit's own triple verbatim; `milestone_day` is the SMALLINT from `REMINDER_MILESTONE_DAYS` (14 / 3 / -1), NOT the calendar date (a re-run on ANY later day still dedupes the same milestone; the beat-log's "the dedup is the DAY" sentence is retired). **(3) THE PARTIAL FAILURE SHAPE (the audit's org-A/org-B scenario):** the sweep keeps iterating orgs; an org-B send failure raises past the per-org loop, the run reports `{"orgs": n, "reminded": m, "deduped": d, "failed": f}` and exits non-zero through Celery's own retry semantics — the retry re-enters, org A's rows hit the UNIQUE (deduped, NEVER re-sent), org B re-claims and retries. **(4) THE UNSTAFFED ORG keeps its warning (no rows claimed — there is nobody to deliver to; the beat log remains the only surface).** The alternatives are minuted in §1 |

---

## 0. The mandated review batch (this cycle's re-validation at `78368d06`, all verified by code read or execution)

1. **The audit pair's standing state** — the actionable register waves landed: P179 (AUD-01/02/05/07 + H-01/H-04/H-05), P182 (H-02), P183 (H-03/AUD-06), P184 (M-01), P185 (M-02+M-03). The register's head is **M-05** (the P185 plan's own forward-register line + the session-382 handover's "Next register head" line both hold it).
2. **M-05 validated at source** — `filing_reminder_service.send_filing_due_reminders`'s own docstring: "Idempotent by the milestone-day arithmetic (a re-run on the same day re-sends the same milestone emails — the beat log's own re-run semantics; the dedup is the DAY, not a stored stamp)". `_deliver_reminder` sends with NO delivery record anywhere in the tree (no email_log/outbox table exists; the only `sent_at`-shaped column in the schema is `invoicenow_sent_at`). The P176 test suite pins the stateless doctrine ("a return is emailed at most three times … no stored stamp") — the OUTBOX makes that sentence TRUE at last (it was always the intent; the audit's finding is that nothing enforces it across re-runs).
3. **The mobile navigation menu** — verdict #159 by execution on the survived stack: **17/17**, no TailwindCSS v4 bug (the report + the `nextjs16-tailwind4`/`tailwind-patterns` skills stand).
4. **The vitest + playwright configs** — reviewed at the pulled HEAD: both wired, floors unchanged (a backend-only cycle again; web 1234 / e2e 86 ride the corpus unchanged).
5. **The env survival** — the first recycle that kept EVERYTHING: PG (both databases at v1.2.50, the p185 index live), Redis, the venv, node_modules, both dev servers, and the substrate. The §8a recovery walk was NOT needed; the survival probe (pg_isready → Redis PONG → login 200 → web 307) sufficed.

**The census surfaces this rung moves (the full map, measured this session):**

- **39 → 40 objects**: 11 test files pin `== 39` (test_f5_apportionment_p109, test_f5_tax_point_p108, test_historical_rate_bands_p131, test_tax_code_catalogue_parity_p123, test_mfa_step_up_p137, test_period_lock_trigger_p121, test_webauthn_p139, test_breach_clock_p107, test_known_role_password_p122, test_mfa_totp_p136, test_trigger_coverage_p133) — every one re-pins in-step (the P139 convention: the census row's own comment gains the P186 line above it).
- **129 → 133 policies**: the same 11 files' `== 129` rows (the new table's FOUR §17b policies) + the `test_no_schema_doc_drift_p91` doc surfaces.
- **34 → 35 covered tables**: `test_trigger_coverage_p133`'s `covered == 34` + `test_webauthn_p139`'s `== 34` (the new table carries its `trg_audit_reminder_delivery` by the security-artifact class doctrine — a delivery-evidence row IS a statutory-adjacent artifact).
- **The generator disjointness pin**: `test_schema_rls_generator_drift_p103.test_the_generator_covers_the_nineteen_v112_set` — the §12 VALUES list stays at 19 (the new table rides the §17b hand-created block, the P104/P136/P139 convention; the generator set and the hand set are disjoint by design).
- **The vocabulary CHECK**: 5 sites carry the action list (§9's DDL + 4 re-add blocks) — `REMINDER_SENT` joins all five (the P152 DNC_CHECK_RECORDED precedent, additive).
- **The entity whitelist**: `audit.append_event`'s org-source pair list gains `('gst', 'reminder_delivery')` (the row carries org_id on itself — the P96/P104 live-row doctrine).
- **The doc census surfaces**: ~45 prose rows across DEPLOYMENT/README/AGENTS/PAD/CHANGELOG/the sandbox SKILL (the corpus bump script owns the CURRENT-status ones; the historical rows stay).

## 1. The classification minute (the decision record, minuted FIRST)

- **The claim-then-send order (why INSERT-before-send):** an outbox row written AFTER a successful send loses the crash window between send and write (the email went out, the evidence never landed — the next run re-sends: the exact defect). The claim-first order makes the UNIQUE the race arbiter for CONCURRENT workers (the audit's own test ask), and the `sent_at` stamp is the delivery evidence. A claim without a stamp (crashed worker) is a lease to re-take — never a duplicate recipient hit (the UNIQUE holds), at worst a duplicate send to a recipient whose first send's evidence was lost (the honest residual, disclosed: the window is seconds, and the alternative — write-after-send — has a duplicate window on EVERY retry, not just on crashes).
- **Why a lease (`claim_expires_at`) and not a bare unstamped-reclaim:** two healthy workers could both hold old claims from a crashed third; the lease bounds the re-claim to one worker at a time (the second re-claimant blocks on the fresh lease). The 15-minute TTL is 9× the sweep's own p95 (the daily beat) — generous for a retry, short of the next day's run.
- **Why `milestone_day` (the set member) and not `due_date` as the key:** the milestone set {14, 3, -1} is the dedup's own vocabulary (the service's frozenset); keying on the due date would let a date-shifted return re-remind the same milestone. The audit's own triple names it.
- **Why NOT a generic email-outbox queue (the full outbox pattern with a dispatcher task):** the audit asks for delivery EVIDENCE + idempotence, not a second delivery subsystem. A claimable row + the existing sweep IS the outbox; a dispatcher + status enum + retry task would add a beat row, a status machine, and a new failure surface for a flow that sends three emails per return per filing cycle. Registered forward: if the reminder family grows (escalations, receipts), the dispatcher is the natural next rung.
- **Why the table is `gst.reminder_delivery` (domain-scoped) and not `core.email_log`:** the row's subject is a GST statutory deadline (the return_id FK), not a generic email fact; gst is where the milestone vocabulary lives. A generic log would invite unrelated senders before the dedup semantics are designed for them (the refusal-to-invent doctrine).
- **The atomicity seam:** the claim + the send + the stamp are NOT one transaction (the SMTP call is not transactional — holding a DB transaction open across a network send is its own defect class); the claim is its own committed unit, the send its own, the stamp its own. The UNIQUE + the lease are what make the three-step shape safe.

## 2. The legs (TDD — the RED evidence is the new module's rows run against the CURRENT service)

### Leg A — the schema rung v1.2.51 (ADDITIVE-ONLY, both databases)

- `database_schema.sql`: the §P186 block near the tail (the P104 end-of-file convention): `CREATE TABLE IF NOT EXISTS gst.reminder_delivery` (id UUID PK · return_id FK → gst."return" ON DELETE CASCADE · org_id FK → core.organisation · milestone_day SMALLINT NOT NULL CHECK IN (14, 3, -1) · recipient_email VARCHAR(254) NOT NULL · claimed_at TIMESTAMPTZ NOT NULL DEFAULT NOW() · claim_expires_at TIMESTAMPTZ NOT NULL · sent_at TIMESTAMPTZ · created_at/updated_at) + `UNIQUE(return_id, milestone_day, recipient_email)` (the dedup's own index — no extra index needed) + the updated_at trigger + the COMMENT + the §17b four-policy RLS block + `trg_audit_reminder_delivery` (the P133 class) + the app-role GRANT (the §15 master block covers `ON ALL TABLES IN SCHEMA gst` — verified live on pdpa_breach_log; NO extra grant line needed, but the P138 self-contained-rung convention adds one explicit line for the rung's own re-run path) + the entity-whitelist pair + the vocabulary word `REMINDER_SENT` at all FIVE CHECK sites + the header 1.2.50 → 1.2.51 + the rung + the changelog row at the tail.
- The idempotent live-DB application: the whole §P186 block re-runs clean on both databases (CREATE IF NOT EXISTS / DROP+CREATE policies+trigger / the DO-block RLS enable).
- The census re-pin: the 11 test files' 39→40 / 129→133 / 34→35 rows (in-step comment annotations, the P139 convention) — via a pin script `scripts/p186_repin_census.py` (the census surfaces are bespoke rows, not the version-token family; a dedicated script owns them).

### Leg B — the service (the claim seam)

- `filing_reminder_service.py`: the `_claim_delivery(gst_return, milestone_day, recipient)` helper (the INSERT ... ON CONFLICT DO NOTHING + the expired-lease re-claim UPDATE, returning CLAIMED / DEDUPED / LEASE_HELD); `_deliver_reminder` gains the milestone_day + per-recipient loop: claim → send → stamp (sent_at) per recipient; the per-org failure semantics (an org's send failure logs + re-raises past the loop — the sweep's counts report `deduped` + `failed`); the docstring's "the dedup is the DAY" sentence is replaced by the outbox contract; the sweep's return dict gains `deduped` + `failed` (the beat log's own surface — additive keys, the existing `orgs`/`reminded` untouched).
- `tasks.py`: the task docstring's "stateless dedup" line is updated in-step (the service owns the doctrine; the task seam is untouched).

### Leg C — the model mirror

- `apps/core/models/reminder_delivery.py`: the unmanaged mirror (the TenantModel convention), registered in `apps/core/models/__init__.py` (the P104 convention).

### Leg D — the test module (TDD-first)

**NEW `apps/backend/tests/gst/test_reminder_outbox_p186.py`** — 12 rows:

1. **2 idempotence rows (the audit's own ask):** a same-day re-run of the full sweep sends NOTHING the second time (org A's rows deduped, `reminded == 0`, `deduped == n`); a later-day re-run (the milestone still true — frozen clock) dedupes the same milestone (the milestone-key doctrine).
2. **2 partial-failure rows (the audit's org-A/org-B scenario):** org A delivers, org B's send raises → the run reports `failed >= 1` and A's rows are stamped; the RETRY (the fix) re-enters — A dedupes (NEVER re-sent), B delivers (the recovery).
3. **2 concurrency rows:** two claims of the same (return, milestone, recipient) — the second answers DEDUPED (the UNIQUE arbiter, via the ON CONFLICT path); an EXPIRED lease is re-claimable (the crashed-worker recovery), a LIVE lease is not.
4. **2 evidence rows:** every delivered row carries `sent_at` + the audit trigger's DB row lands (the trigger-by-class doctrine); the emission vocabulary admits REMINDER_SENT (the five-site pin).
5. **2 schema rows:** the census rows (40 objects / 133 policies / 35 covered — live against the test DB) + the UNIQUE constraint's live refusal (a direct duplicate INSERT raises IntegrityError).
6. **2 regression rows:** the unstaffed org still sends nothing + still WARNs (no rows claimed); the beat task delegates unchanged (the seam's byte-identical shape).

Expected at base: **8 RED / 4 PASS** → after Legs A+B+C: **12/12**. The backend corpus 3118 → **3130** (+12), the badge 4438 → **4450** (web 1234 + e2e 86 unchanged).

## 3. The deliverables batch (the owner's mandated extras)

1. **Vitest + Playwright configs** — re-verified aligned (zero changes; no frontend surface moves); the matrix re-run on the remediated tree.
2. **Screenshots** — the session-383 block (the capture script's own formula: 640 + (383−192)×8 = **2168–2175**).
3. **`.env.example`** — re-verified by the sweep gate (no new env surface).
4. **`docs/DEPLOYMENT.md`** — §7's expected count; the §13 ladder row (v1.2.50 → v1.2.51, the whole §P186 block idempotent); the §16 P186 row; the §12.8-adjacent reminder runbook note (the outbox contract replaces the stateless-dedup sentence).
5. **`API_CLI_Usage_Guide.md`** — stays 3.98.0 (no API change; the beat-log keys are internal) + the P186 addendum.
6. **`docs/ledgersg_poster.html`** — the badge re-aligned by the bump script.
7. **`docs/ledgersg-dev-sandbox-setup-and-configation_SKILL.md`** — §8's counts + the env-survival note (this cycle's own lesson: the full-survival shape needs only the probe, not the walk).
8. **The Docker four files + the `docker/` z-sandbox family** — re-verified by the static gates (the schema pin moves to v1.2.51; the fresh-load path carries the table inline).
9. **The docs batch** — CHANGELOG 3.99.19, the census surfaces in the status docs (README/AGENTS/PAD rows), the corpus bump script (`scripts/bump_status_corpus_p186.py`), the manifest, worklog + `docs/session_383.md` + the plan's TODO ticks + the docs-index gate.

## 4. Forward register (registered, not executed)

M-06 (the 4dp summary rounding context) · M-07 (the bounded corpus reader) · M-08 (the F8 retained-asset schedule + the Box-13 entity rules) · AUD-08 (the deactivate factor requirement) · AUD-13 (the compliance-wording product copy) · the mypy tests remainder · the reverse-charge/overseas-vendor registration regimes (the P182 ADR's own out-of-scope note) · the hooks-tier thin siblings (use-reports 51.42%, use-policies 62.96%, use-toast 53.84%) · the generic-email-outbox dispatcher (if the reminder family grows — §1's own forward row).

## 5. The cycle's TODO list (execution order)

- [x] 0. Refresh (the pull to `78368d06`) + the mandated doc reviews (session_382, the P185 plan, the worklog, the audit register)
- [x] 0a. Environment verified ALIVE (the first full survival: PG v1.2.50 · Redis · backend :8000 · web :3000 · the substrate — the probe, not the walk)
- [x] 0b. The baseline: static 249 + Docker 78 rows · mobile-nav verdict #159 17/17 · pytest **3118/3118** · M-05 validated at source (the docstring's own admission) · the census surfaces mapped (11 files / 45 doc rows / 5 vocab sites)
- [x] 1. The classification minute (§1) — this document
- [x] 2. Leg D first (TDD): the module written, the RED evidence measured (11 RED / 1 PASS at base — the unstaffed regression row passed at base by the pre-existing quiet shape)
- [x] 3. Leg A: the schema rung v1.2.51 (the §P186 block + both DBs + the census re-pin: 24 assert rows across 11 files + 5 message re-words + p111's 38→39 + the version family 105 tokens + the Docker cluster's own five pins [check_docker_health + p98/p104/p106/p110/p141 + 02-test-db.sh] + the p91 doc-count family)
- [x] 4. Leg B: the claim seam (the savepoint-wrapped claim + the per-recipient claim-send-stamp + the per-org failure isolation + the deduped/failed keys)
- [x] 5. Leg C: the model mirror + the registry
- [x] 6. The GREEN: the module 12/12; the affected suites green (the p176 dict-shape re-pinned in-step; the census 11; the trigger family; the Docker family 78/78)
- [x] 7. The gate proof: pytest ×2 measured (**3130 ×2**) · vitest **1234** · tsc 0 / eslint 0E · ruff ×3 0 · mypy ratchet 0/0 · rls_smoke 13/13 · mobile-nav verdict #160 POST-change (17/17) · e2e:full **86/86** · the static + corpus/parity/docs-index/env gates green post-bump · the p112 broad-except freeze honestly re-pinned 52 → 53 (the ONE deliberate catch, minuted)
- [x] 8. The deliverables batch (§3, items 1–8; the screenshots + the session log ride items 9's push)
- [x] 9. worklog + session_383 log + the corpus bump (3130/4450) + the final commit + the SSH-wrapper push (main only, the key destroyed after) — the screenshots verified 8/8 at slots 2168–2175 (the capture script's own formula)
