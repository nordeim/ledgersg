Starting the P284 wave. Refreshing and centering on the handoff:
The owner pushed `docs/session_573.md` (60 lines — possibly their own log with feedback). Merging and reading it:
session_573 is my P283 narrative re-uploaded — the handoff is centered, no new feedback (no z-mirror outcome yet). Environment check + baseline, then scoping P284 from the register:
Environment intact (v1.2.96), baseline running. Scoping P284 — finding the IRAS-exception row's origin in the register:
The IRAS-exception row is also a **tax-owner ruling** (per P267/P268's framing) — so all remaining register rows are owner/ruling rows. P284's shape: the standing re-audit of the P282-P283 retention family. The strongest probe: **the archive's completeness** — all FKs into `gst."return"` vs the three children the archive serializes:
**A REAL GAP FOUND** — five FKs into `gst."return"`, but the archive serializes only three children. The reminder_delivery rows are missing from the archive. Checking their FK's delete behavior (does the purge silently cascade them?):
**Confirmed — the headline:** `reminder_delivery_return_id_fkey` is `c` (CASCADE) while the other three children are `r` (RESTRICT). The purge's raw DELETE **silently cascades the reminder-delivery evidence — unarchived**. The P284 wave: the archive's completeness. Reading the model + the schema's FK:
The table's form confirms it: `return_id ... ON DELETE CASCADE` — the operational delivery outbox, silently cascaded on purge. Scoping the wave:
Writing the P284 plan:
Plan written. Wave A — the RED lane (the completeness):
**RED confirmed (5 failed).** Implementing the GREEN — the archive's reminder family + the purge's exhaustive delete:
Now the reminder serialization block (after the assets block) + the document key:
Now the purge's exhaustive children-first order:
The fixture must carry the claim stamps (the claim-first idiom). Fixing:
The census row's regclass form varies (search-path quirk). Making the split tolerant:
**All 41 rows green across the five retention lanes.** Mypy holds 3428. Wave C — the recovery note in the command's help:
Checking the baseline, then the full final run:
The baseline is at the same MFA module where the P283 baseline hung (the reproducible client-side hang under concurrent load). Probing whether it advances:
The baseline is advancing (8 dots — slow under load, not hung). Waiting for it:
The baseline holds 4802 (the 3 failures are the mid-run re-pin class — my new P284 plan file landed while it ran). Doing the corpus re-pin first, then the clean final run:
The cwd drifted (apps/backend). Re-running from the repo root:
Checking the poster's unmatched pair:
The poster is clean. The full final run:
**Full final: 4807/4807 — 0 failed, 0 skipped.** Starting vitest:
**vitest holds 1381/1381.** Restarting the dev servers + the e2e (49th mobile-nav proof):
**e2e: 86/86 — the 49th consecutive mobile-nav proof!** Capturing the screenshots:
All 5 screenshots valid. Writing the session docs + worklog:
Committing and pushing:
Pushing with the SSH wrapper:
## P284 Complete — pushed to `main` on GitHub (`0e7232cc..49feaae3`)

Continuing from session 573's handoff: with every remaining register row being a tax-owner ruling, owner action, or design alternative, this wave's shape was the standing mandate itself — the rigorous re-audit of the P282–P283 retention family (the P281→P283 precedent: each re-audit found its own headline). **P284, "the archive's completeness"** (the plan: [docs/REMEDIATION_PLAN_2026-12-21_P284.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-21_P284.md)).

### The find (the FK census)
The census of incoming foreign keys on `gst."return"` shows **five**; the P283 archive serialized **three** children. The fourth — `gst.reminder_delivery.return_id`, **ON DELETE CASCADE at the DB** (the P186 delivery-outbox family) — was **silently cascaded by the purge's raw DELETE, unarchived**: the filing-reminder delivery history (which milestones fired, when, to which recipient, the sent stamps) is the evidence the app discharged its notification duty. The fifth is the amendment lineage's self-reference (a parent, serialized as the return's own field ✓).

### The waves
- **Wave A — the completeness:** `archive_return` gains `reminder_deliveries` (the milestone, the recipient, the claim-lease pair, the sent evidence stamp — ordered for the digest's determinism); the purge's children-first order becomes **exhaustive by construction** — every FK child deleted explicitly after being archived, the silent cascade never fires
- **Wave B — the doctrine made structural:** the **FK census drift-gate** — a test walking `pg_constraint` asserting every FK into the statutory record is ARCHIVED, RESTRICT, or the self-FK lineage. A future FK addition **fails the census** until handled — enforced by the schema's own truth, never a hand-maintained list
- **Wave C — the recovery note:** the command's help documents the stale-archive recovery (a rolled-back purge leaves a harmless faithful snapshot; the retry's refusal names the recovery)

### The scope decision
The reminder family **stays operational** (model + DB CASCADE — a COMPUTED return's normal owner-initiated delete must not refuse on delivery-log rows); the purge path is covered by the explicit delete + the census gate. The deliberate P278 split, now documented in the census test.

### Measured gates (all green)
pytest **4807/4807** (4802 + 5; 0 failed, 0 skipped) · vitest **1381/1381** (168 files) · tsc 0 · eslint 0 · ruff 0 · mypy holds **3428** · schema holds **v1.2.96** (no rung) · census holds **48/157** · **e2e:full 86/86 (6.5m) — the 49th consecutive mobile-nav no-Tailwind-v4-bug proof** · badge **6274**

### Docs & artifacts
[session_574.md](/home/z/my-project/ledgersg/docs/session_574.md) + [completion report](/home/z/my-project/ledgersg/docs/P284_session574_completion_report.md), CHANGELOG 3.106.0, the full corpus re-pin, the **API guide P284 Addendum**, worklog, .env parity confirmed, and 5 screenshots ([login](/home/z/my-project/ledgersg/docs/screenshots/p284-login.png), dashboard, reports, mobile-dashboard, mobile-nav-open).

**Still REGISTERED**: the turnover monitor, the cohort ruling, and the IRAS-exception policy beyond F7 (all tax-owner rulings), the normalized child-table alternative, the bounded-batch row (measurement-backed at 10k), the GitHub branch-protection rows (your repo-settings action), your z-mirror rebuild, and Django 6.1 (skipped per your instruction).
