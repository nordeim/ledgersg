Session 530 — the P262 wave (the per-org isolation made real:
the reminder sweep's order-independence fix).

The upstream pull (`d631aba2`) was the owner's push of the
session-528 log — docs only, no new audits, no code changes. The
wave came from **the session-528 certification's own disclosed
flake**, root-caused at source instead of re-run until green.

**The bug:** the filing-reminder sweep iterated orgs in
`core.list_organisation_ids(FALSE)`'s order — a `SETOF uuid` SQL
function with NO ORDER BY (heap-scan order, non-deterministic in a
`--reuse-db` full-suite DB with hundreds of org rows) — and on a
delivery failure the per-claim `except` block re-raised, killing
the whole sweep mid-loop. When the scan order put org B before org
A, org B's simulated SMTP failure aborted the sweep before org A
was ever swept: org A's `sent_at` evidence never landed, and the
P186 module's "the per-org isolation the audit asked for" was only
ever order-luck.

**The fix (TDD, RED 3/11 → GREEN 14/14 — 2 new rows + the 1 updated row):** the raise dropped (the
failure counted + logged, the claim stays unstamped for the lease,
the sweep continues) + the `_list_org_ids` seam (the named helper
the order-independence rows force the adversarial B-before-A order
through). Three rows: the B-before-A determinism row, the
every-org-failing no-raise row, and the updated partial-failure
row (its `pytest.raises` harness had been asserting the bug's own
shape).

**The certification:** backend 4489/4489 on the re-run (run 1's two
failures were my own edit fallout — the +4 mypy annotations on the
new rows, and the z-summary pointer — both fixed; the honest count
is 4489 not 4490: the wave added 2 new rows + 1 updated-in-place
row, and the manifest was corrected) · vitest 1343/1343 · e2e
86/86 (the first run hit the stale-web-server attach class again —
zero checks executed, exit 1; the killed-stale-PID restart ran
green) · tsc/eslint 0 · both mypy ratchets at their pins · ruff
clean · badge 5918 · schema HOLDS v1.2.87 · census HOLDS 48/157 ·
the mobile-nav discipline live-verified at 375px again · 5
screenshots PIL-verified · the .env.example sweep zero-drift.

The corpus re-pin to P262 landed across every surface; the
completion report carries the final counts.
