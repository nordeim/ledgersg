# Session 449 (2026-12-15) — P222: the missing-comma regression-gate wave

**The brief:** the owner's 2026-12-15 continuation session (session
448's prompt) — the workspace re-cloned after a sandbox recycle
(HEAD `ea8dde5f`: my session-447 log preserved as
`docs/session_448.md` + the external mirror-refresh finding doc),
the environment rebuilt from scratch, the external finding
validated, then the regression gate it demands.

**The environment rebuild (the recycle's full cost):** the PG
data directory lost `pg_notify/` (the known recycle artifact) —
wiped + re-initdb'd; the role/databases/schema re-created (both
DBs at v1.2.67, 141 policies); the ledgersg_app login password
re-bootstrapped (`ALTER ROLE ... PASSWORD` — the schema's own
`--set=app_password` seam); Redis rebuilt (PING +PONG); the venv
reinstalled; the `.env` restored from the example; backend + web
both `200`.

**The external finding (validated at source):** bug #4 — the
missing comma at `database_schema.sql:8683` (MY P221 wave's own
defect) made Postgres concatenate `'IGDS_APPROVAL_WITHDRAWN'` +
`'MFA_DEVICE_LOCKED'` into one bogus CHECK word (the 36-failure
fresh-load class); the owner's `ea8dde5f` landed the comma + the
widened guide-window pin. Both verified at HEAD.

**THE GATE FOUND REAL MATERIAL:** the P222 scanner found **six
more latent sites of the same missing-comma class** in vocabulary
blocks 2–7 (the intermediate `ALTER ... ADD CONSTRAINT`
re-derives — the final-block fix alone left them). Any standalone
re-apply from those blocks would CHECK-fail-swallow every
`MFA_DEVICE_LOCKED` / `IGDS_APPROVAL_WITHDRAWN` /
`MFA_DEVICE_OPERATOR_UNLOCK` / `RECOVERY_CODE_USED` emit. All six
closed (18 word lines comma-terminated across the seven blocks);
both live DBs re-applied (39 words, 0 merged words); the doctrine
row landed beside the rung.

**The gate (11 rows, TDD):** the adjacent-literal scanner (the
class detector) · the live `pg_get_constraintdef` word-for-word
census (both IGDS words as separate entries, the device-lock word,
the count parity, the no-merged-word arm) · the file/live set
parity (both directions) · the doctrine pin · the planted-literal
control (the row that would have caught bug #4 the day it
shipped). GREEN 11/11.

**The matrix after:** pytest **3853/3853** (3842 + 11, the honest
arithmetic) · vitest 1314/1314 · e2e 86/86 · ruff 0 · the corpus
gates green · badge **5253** · the schema version HOLDS at
v1.2.67 (no rung — the comma fix is file-internal) · the
mobile-nav family 17/17 live — **the TENTH consecutive live
proof, NO TailwindCSS v4 bug**.

**The standing register after this wave:** the P216 register's
four remaining rows (F7 supersession, the payment reconciliation,
the F8 public route, the UEN entity-claim) — unchanged. The
external finding's regression-gate demand is CLOSED.
