# Session 574 — P284: the archive's completeness (2026-12-21)

## The inputs and the scoping pass

The owner's brief centred on session_572/573 (the P283 wave at 617f83d0 + the owner's session_573 re-upload). The environment survived intact (PG v1.2.96, Redis, venv). The register re-read: every remaining row is a tax-owner ruling (the turnover monitor, the cohort ruling, the IRAS-exception policy beyond F7 — P267/P268's own framing), an owner action (the GitHub branch-protection rows, the z-mirror), or a design alternative (the normalized child-table composition) — so the wave's shape was the standing instruction's own mandate: the rigorous re-audit of the P282–P283 retention family (the P281→P283 precedent — each re-audit found its own headline).

## The find (the FK census)

The census of incoming foreign keys on gst."return" shows FIVE; the P283 archive serialized THREE children. The fourth — gst.reminder_delivery.return_id, ON DELETE CASCADE at the DB (the P186 delivery-outbox family, deliberately operational at P278) — was silently cascaded by the purge's raw DELETE, unarchived: the filing-reminder delivery history (which milestones fired, when, to which recipient, the sent stamps) is the evidence the app discharged its notification duty, and LSG26-M05's doctrine (the purge must not erase evidence) demands it ride the archive. The fifth FK is the amendment lineage's self-reference (source_return_id, NO ACTION — a parent, serialized as the return's own field ✓).

## The waves (TDD; 5 backend rows)

- **Wave A — the completeness:** archive_return gains reminder_deliveries (the milestone_day, the recipient_email, the claimed_at/claim_expires_at lease pair, the sent_at evidence stamp — ordered (milestone_day, recipient_email) for the digest's determinism); purge_return's children-first order becomes EXHAUSTIVE by construction — every FK child deleted explicitly after being archived, the silent cascade never fires on the purge path.
- **Wave B — the no-silent-cascade doctrine, made structural:** the FK census drift-gate — a test that walks pg_constraint for every FK into gst."return" and asserts each child is ARCHIVED, RESTRICT at the DB (the P278 mirror), or the self-FK lineage. A future FK addition fails the census until its family is handled — the doctrine enforced by the schema's own truth, never a hand-maintained list.
- **Wave C — the recovery note:** the command's --archive-dir help documents the stale-archive recovery (a rolled-back purge leaves a harmless faithful snapshot; the retry's never-overwritten refusal names the recovery).

## The scope decision

The reminder family stays operational (model + DB CASCADE — a COMPUTED return's normal owner-initiated delete must not refuse on delivery-log rows); the purge path is covered by the explicit delete, and the census gate holds the doctrine. The split is the deliberate P278 scope, now documented in the census test.

## The finds along the way

- The census row's regclass form varies with search_path (schema.name or the bare name) — the gate strips the schema + quoting.
- The reminder fixture must carry the claim stamps (claimed_at/claim_expires_at are NOT NULL — the claim-first idiom; the DB default doesn't ride the ORM insert).
- The P283 baseline's MFA hang was a load artifact, not a code row (this wave's baseline advanced through it under its own load).

## The gates

pytest **4807** (4802 + 5; 0 failed 0 skipped — the full final includes the corpus rows) · vitest holds **1381** (168 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · schema holds **v1.2.96** (no rung — service + command + test surface only) · census holds **48/157** · **e2e:full 86/86 (6.5m — the 49th consecutive mobile-nav no-Tailwind-v4-bug proof)** · badge **6274**.

## The corpus re-pin

The manifest (backend 4807 · badge 6274 · the P284 note · session_574) · CHANGELOG 3.106.0 · AGENTS 3.106.0 + the count rows + Total Passing 6,274 · CLAUDE 2.191.0 · README badge + standing gate + the expected-output comment · TESTING.md · BACKEND_STATUS · the PAD · the poster (12 surfaces) · both sandbox SKILLs + the hostinger SKILL + the docker runner's expect-lines (4807/1381/86 at v1.2.96) + the z-summary's P284 upstream row + session pointer · the API guide's P284 Addendum (the completeness + the recovery note) · 5 screenshots.
