# Session 673 — 2026-12-30 (P334)

The workspace was reset to a bare sandbox: cloned `nordeim/ledgersg` at
`a4ca678e` (P333), read the governing docs (AGENTS/PAD, CLAUDE, README,
the SKILL, the P330–P333 plans, session_670–672, the audit index), and
rebuilt the whole environment from the repo's own four scripts — PG 17.12
rootless, Redis from source, the venv, web deps + chromium — then the
roles, both databases (48/158, v1.2.108), the app-role dev-parity
password, the framework tables, both daemons and the demo substrate.
The baseline on the unmodified tree measured pytest 5627/0/0 and the
mobile-nav live audit 17/17 — the environment proof before any edit.

Three independent fresh-eyes reviews of the P331–P333 diff ran in
parallel (backend, web/ops, standing-register) and one cross-check walked
all eight 2026-12-28/29 reports against P319–P333: every wave-executed
row PRESENT, zero FIX-MISSING, and a handful of rows that had never been
ledgered. Every pivotal claim was re-verified at source or in a real
browser before it entered the P334 register.

The headline finds: the P332 reload guard treated `=0` as "force" (a
real-PG rehearsal wiped a scratch sentinel); a blank `REQUIRE_FILING_MFA=`
— the documented deploy step's own shape — silently disabled filing MFA
under production, and a padded value crashed the boot; the mobile drawer
could not scroll in phone landscape (Banking/Reports/Settings unreachable)
and the header obscured the logo link — measured, not a Tailwind v4 bug;
the re-auth seams locked the whole account; the atomic-error lint was
blind to eight typed raises (and, once widened, produced one false
positive on an already-decorated method — reverted, the lesson recorded).

Waves A–H executed with TDD: RED measured on the P333 tree for every
code row, GREEN after the fix; the P145/P333 pins that encoded the old
contracts re-aimed with their rationale. Schema v1.2.108 holds (the
reload-guard fix is a fresh-load preamble edit — no applier). The
manifest moved to P334/session_673 — 5700 / 1493 (186 files) / 89 / 7282.

The full run was the real teacher. The first full pytest on the
remediated tree measured 5688/10: nine sibling pins that encoded the
pre-wave contracts (P237's settings text pin, P147 x3 and P140's deactivate
row — "the re-auth failure increments the account counter", exactly what
D1 moved to the lane; P140's exact status() shape; P207's guide-head byte
window; P160 x2 — an import-order finding this wave's own post-ruff
annotation pass introduced) and this wave's own wrap_response row, which
passed alone and failed in the suite. Each was re-aimed at source, and the
count was corrected to the MEASURED value: the manifest had been pinned to
5699 from a miscount (71 rows, not 72); pytest --collect-only measured
5698, and a second full run caught the two cells a blanket replace misses
(the poster's comma-formatted note, the Hostinger drill-row summand).

The order-dependent failure was traced, not worked around: a throwaway
plugin recorded the logging state after every one of the 5698 tests and
named the exact culprit — tests/peppol/test_transmission_lifecycle_p81's
seed-script row loads scripts/seed_beat_tasks.py in-process, whose
import-time django.setup() re-runs the LOGGING dictConfig, and the testing
profile's disable_existing_loggers: True then disabled every pre-existing
logger for the remaining ~2850 tests (so every later caplog-based "not
logged" assertion was vacuous). P161 had called this "the full-run root
cause" and cleared the flag per test; this was the fourth reproduction,
so the fix went to the root — one line in the testing profile — with an
order-proof pin that rebuilds the hazard itself (RED measured both ways).

Gates on the final tree: pytest 5700/0/0, vitest 1493/1493, tsc 0,
eslint 0, ruff ×3 0, mypy 0/0 + 3428/3428, the atomic lint clean, e2e 89,
the mobile-nav audit 17/17, the env sweep zero drift, the corpus gates
99/99 (the fourteen manifest/AUDIT_INDEX readers). Ten screenshots under `docs/screenshots/p334_*` (the landscape
drawer's scrolled tail is the fix's own proof). `.env.example` already
matched (zero drift) and is unchanged. The Docker edits (three
robustness rows) are verified statically — no daemon in this sandbox;
the z-mirror rebuild stays with the owner. Django 6.1 untouched as
instructed.

Registered for the next rung wave (v1.2.109): the audit default-privileges
fix, the two `STANDALONE-UPGRADE` seed literals, the recovery-code
regeneration member. The z_sandbox dev/demo settings are untouched. The
AgentMail credentials were not used; the SSH key lived in a 0600 file
under /tmp for the push only and was shredded after.
