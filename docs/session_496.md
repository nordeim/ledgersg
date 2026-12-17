# Session 496 — P241: the M07-deeper sole-filer break-glass record wave (the explicit, time-limited, expiring, audited, independently reviewed emergency grant + the payment-seam MFA answer, ADR-P241, THE SCHEMA RUNG v1.2.80), 4280/5682 (2026-12-17)

## The task (the owner's instruction: proceed with the next items in the last remediation plan as the next wave, after validating the correctness of the last wave)

The session executes the P240 register's ONE remaining row —
M07-deeper, the sole-filer break-glass record — completely, with its
own ADR. With it, the four reports' schema-rung register is EMPTY
(M04-deeper P238, M05-deeper P239, M06-deeper P240, M07-deeper P241
— every deeper row landed its own rung). The dev/demo-posture family
stays IGNORED per the owner's standing instruction.

## The head (the workspace refreshed, the last wave validated FIRST)

`git pull` brought the owner's `docs/session_495.md` (their record of
the P240 completion session) — the head `7502a2ff`, my P240 wave at
`82e1a3c5`, the tree clean. The P240 wave was validated BEFORE any
change on this exact tree: the census probe **44/147 on BOTH live
DBs**, both backend daemons PROVEN current (the P240 route answering
the typed not_authenticated 401 on :8000 and :8001), pytest **4242/
4242** (523.8s, the canonical bare invocation) · vitest 1316/1316 ·
tsc 0 · eslint 0 · ruff ×3 0 · mypy 0/0 + the tests ratchet 3432/3432
· rls_smoke 17/17 as ledgersg_app on :8001 · the env sweep SWEEP OK
(45/46/0 + 1/2/0) · the Docker health self-test PASS · **e2e:full
86/86 (6.5m — the 39th consecutive mobile-nav live proof, NO
TailwindCSS v4 bug)**.

## The plan (the register convention)

`docs/REMEDIATION_PLAN_2026-12-17_P241.md` — the M07-deeper spec from
the four reports (LSG11-M05 / LSG13-M05 / LSG14-M02 / LSG15-M09:
"require an explicit time-limited sole-filer break-glass record with
expiry and independent review") + the register's own rider question
(the payment-seam MFA answer rides the same ADR).

## The wave itself (TDD, RED-first; 38 rows in one module — `tests/core/test_filing_break_glass_p241.py`)

RED on the unfixed tree: **30 failed, 6 honest controls** (the P237
filing floor, the grandfathered payment, the different-filer strict
mode, the count-gate control — the rows that must stay green).

**THE SCHEMA RUNG (v1.2.79 → v1.2.80, the register's third object
move)** — the NEW `core.filing_break_glass`: the required `reason`
(the deliberate act's own words — an empty reason is the typed
`break_glass_reason_required` refusal; the record is never a silent
default), the status vocabulary ACTIVE (the TIME-LIMITED grant — the
7-day `FILING_BREAK_GLASS_WINDOW_DAYS` window, deliberately shorter
than every 14-day grace in the repo: an emergency grant, never a
standing policy) / EXPIRED / REVOKED, the `reviewed_by`/`reviewed_at`/
`review_note` INDEPENDENT-review stamps (METADATA, never a status —
use-first-review-after; the org has no second reviewer BY
CONSTRUCTION). THREE org-scoped §17b policies (SELECT/INSERT/UPDATE —
NO DELETE, immutable emergency evidence) + the audit trigger + the
`ledgersg_app` grant. The census MOVES **44/147 → 45/150**; the
covered tables 39 → 40. The audit vocabulary gains the FOUR lifecycle
words (FILING_BREAK_GLASS_CREATED / _USED / _REVIEWED / _REVOKED) at
every action-CHECK site (the p222 comma-clean doctrine; no new site —
this rung's own re-derive is the ninth) + the append_event whitelist
member ('core','filing_break_glass'). Applied to BOTH live DBs through
`scripts/apply_p241_rung.py` (the apply_p240 precedent — the block
extracted from the schema file itself), census **45/150** verified;
the fresh-boot proof BEFORE any re-pin: the ON_ERROR_STOP=1 load of
database_schema.sql into a scratch DB ran CLEAN and counted 45/150.

**The P144 catch (the wave's own live probe — the design's honest
turn):** the position read is a GET, and the P144 middleware marks
every safe-method request-spanning transaction SET TRANSACTION READ
ONLY. The probe proved the read-only check fires on EVERY DML command
— inside SECURITY DEFINER functions too: a direct UPDATE refuses, and
the P240 sweeper only ever passed in GETs because its LOOP skipped
the UPDATE when nothing needed sweeping. TWO consequences landed:
(1) the ORG-SCOPED `core.expire_stale_filing_break_glass()` SECURITY
DEFINER sweeper (org-parameterized, the pinned search_path, EXECUTE
for the app role alone — the §19/p226 doctrine) + the COMPUTE-ONLY
read doctrine: the position read computes a stale ACTIVE record's
EXPIRED state and writes NOTHING; the materialising sweep runs at the
WRITE seams (the create's stale-check, the filing gate's grant read,
the operator review/revoke); (2) **the P240 rider** — the P240
`get_uen_claim_position` carried its sweeper UNCONDITIONALLY: a stale
claim + the GET would refuse the read-only transaction (the latent
500; it only ever passed because no API test carried a stale claim).
The rider applies the same compute-only doctrine to the P240 read —
every P240 row stays green, and the z3 acceptance row proves the
stale-claim GET answers 200 with the computed EXPIRED state.

**The seams:** the create's honesty gates (the strict four-eyes knob
must be ON — `break_glass_not_required`; the org census must be the
sole-filer shape — `break_glass_second_filer_available`, the second
member IS the remedy; one live record per org —
`break_glass_already_active`); the filing-gate carve-out (the
SOLE-FILER strict-knob shape ALONE, the census re-read at filing
time: an ACTIVE record lets the filing proceed and emits the critical
FILING_BREAK_GLASS_USED row naming the statutory return; without a
record the refusal copy names the break-glass seam; the count gate
(knob OFF, ≥2 filers) and every MFA refusal are NEVER break-glassable
— the record substitutes no credential); **the payment-seam MFA
answer** (the register's own question, answered YES): under
REQUIRE_FILING_MFA BOTH `gst_payment` seams — `pay_return` and
`record_allocation` — refuse a factor-less PRIVILEGED actor with the
typed `payment_mfa_required` (the idempotency-first read keeps its
doctrine: a retried key answers its row before any gate; the filing
seam keeps its own `filing_mfa_required`); the API pair
(`GET /api/v1/{org_id}/filing-break-glass/` member-open, the P210
read doctrine + `POST` CanFileGST + the "filing" step-up window —
the P194 central policy reuses the filing family's own scope, one
5-minute window covers create-the-record and file-the-return); the
operator shell `manage.py filing_break_glass_admin` (the
mfa_unlock_totp_device / uen_claim_admin convention: `--review` /
`--revoke`, dry-run by default, `--commit` lands the write, the
`--as-user` operator identity in the audit row, NO HTTP surface —
the org has no second reviewer BY CONSTRUCTION, the operator shell
IS the independent-review channel).

**GREEN:** all 38 rows — the rung (a1-a7), the lifecycle (b1-b9),
the filing carve-out (c1-c6), the payment seams (c7-c10), the API
pair (c11-c15), the operator command (c16-c19), the floors (z1-z3).

## The corpus + the docs

The corpus re-pin (`scripts/p241_repin_corpus.py`): **68 live pins
moved** with the P241 in-step annotation (the p186 convention) + the
residual ring closed by hand (p183's DDL header, p239/p207's census
tuples, p111's file-derived CREATE count 43 → 44, p107's changelog
head, p159's relations row, p216's version/table pins, p91's runbook
§3 comments, the docker cluster — p98/p104/p106/p110/p141's constants
and fakes + `docker-initdb/02-test-db.sh`'s 44/147 → 45/150). The
corpus bump (`scripts/bump_status_corpus_p241.py`): backend
**4242 → 4280** (+38), web holds 1316, badge **5682**; every
corpus-truth surface re-aimed (AGENTS/PAD/CLAUDE headers + the
Test-Coverage + Database + Total-Passing rows + the breakdown
tables, the README badge + Backend-Suite + Database rows, the poster
— the census tiles 45/150, the covered tables 40, the meta badge
5,682, the sprint surfaces P241, the plan link; TESTING.md;
DEPLOYMENT §4's expected-counts line + the §4b verify comment + the
§13 ladder's v1.2.80 row; the API guide 3.99.46 PREPENDED to the
preserved version ladder, the p207 window widened 44000 → 48000 with
the newest-head assertions extended; the Hostinger figures + the
p110 arithmetic; the docker runner expect-lines + the docker/README
expect line; the z-summary addendum + the session pointer
(session_496); the z-sandbox SKILL target sentence; the dev-sandbox
SKILL runbook census rows — the p91 convention6 gate; the backend
README schema row; CHANGELOG 3.99.74; the `.env.example` row
(FILING_BREAK_GLASS_WINDOW_DAYS — the env sweep now 46/47/0 + 1/2/0)).

## The matrix on the remediated tree

Both backend daemons RESTARTED through the repo's double-fork
daemonizer (the `backend` + env-carrying `rls_backend` shapes), then
PROVEN current: the census **45/150 on BOTH live DBs**, the new
`GET /api/v1/{org_id}/filing-break-glass/` answering the typed
not_authenticated 401 on :8000 AND :8001. pytest **4280/4280** (the
canonical bare invocation — the honest arithmetic 4242 + 38; run 1
harvested the expected pre-repin corpus family, run 2 closed the 18
residual doc-truth rows, run 3 green) · vitest 1316/1316 · tsc 0 ·
eslint 0 · ruff ×3 0 (the new code's own family caught in-step: 5
findings — B904, E501, three F541s) · mypy 0/0 + the tests ratchet
3432/3432 (the new module fully annotated, zero ratchet rows added)
· rls_smoke 17/17 as ledgersg_app on the restarted :8001 (the
explicit --backend-log channel — the fresh daemon pair's token
discovery) · the env sweep SWEEP OK (46/47/0 + 1/2/0) · the Docker
health self-test PASS (the constants 45/150 + the fakes in-step) ·
**e2e:full 86/86 (the 40th consecutive mobile-nav live proof inside,
NO TailwindCSS v4 bug)**.

## The register after this wave

**EMPTY** — the four reports' schema-rung register is closed: every
deeper row landed its own rung (M04-deeper P238 the auto-include
compute, M05-deeper P239 the settlement-allocation ledger, M06-deeper
P240 the claim-then-verify UEN lifecycle, M07-deeper P241 the
sole-filer break-glass record). The dev/demo-posture family stays
IGNORED per the owner's standing instruction.
