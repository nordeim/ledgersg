Delivered — mirror cycle at the current codebase + artifact validation

### The cycle (following the updated procedure doc end-to-end)

┌─────────────────────────┬────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│ Step                    │ Result                                                                                                                                                         │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Step 0 — live env       │ Tunnel trio recorded from the running containers (the doc's own discipline — it paid off again)                                                                │
│ capture                 │                                                                                                                                                                │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Step 1 — down -v        │ Clean purge, both volumes gone                                                                                                                                 │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Step 2 — rebuild +      │ Fresh images from the repaired Dockerfile at the P300 tree; 4× healthy with the tunnel trio re-applied                                                         │
│ redeploy                │                                                                                                                                                                │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Step 3 — verify         │ Census 48/158 both DBs; API healthy; image contract verified on the fresh container with zero manual repairs (git, /home/z psql, /usr/bin/psql vacate,         │
│                         │ RUFF_CACHE_DIR — the Dockerfile repair fully validated)                                                                                                        │
└─────────────────────────┴────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘

### The suites — both paths, all findings closed to green

┌────────────────────────────────────────┬─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│ Suite                                  │ Result                                                                                                                                          │
├────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Orchestrator, backend run 1 (fresh     │ 5134 P / 3 F — exactly the doctrine rows: 2× class-O residue + the P178 parity gate catching the runner's stale 5135 vs the P300 manifest 5137  │
│ volume's first-ever)                   │ (the gate working as designed)                                                                                                                  │
├────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Manual §8 doc-path run 2               │ 5137 / 0 / 0 — the P300 count; class-O self-healed; parity green; the doc's runbook worked exactly as written                                   │
├────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Web — both paths (orchestrator /app    │ 1394 / 0 twice                                                                                                                                  │
│ leg AND the doc's §9)                  │                                                                                                                                                 │
├────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ E2e — orchestrator's leg               │ Run 1: 56 F (class P — my tunnel-trio export broke the browser leg: CORS refuses localhost:3000 + a .jesspete.shop hint cookie it can't read).  │
│                                        │ Re-run PLAIN: 86/86 (9.2m)                                                                                                                      │
├────────────────────────────────────────┼─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ §18 sanity                             │ Found the class-Q is_default swallow (blanket ON CONFLICT DO NOTHING vs uq_user_organisation_one_default ate the whole membership row on a      │
│                                        │ bootstrap-substrate volume) → fixed at source in z_sandbox_sanity_check.py → 10/10 re-verified                                                  │
└────────────────────────────────────────┴─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘

### Fixes applied this round

1. run_z_sandbox_tests.sh: expectation 5135 → 5137 (three sites) — subsequently carried forward by P301's own commit (now 5139, parity green — the maintenance law in action)
2. z_sandbox_sanity_check.py: the class-Q fix — conditional is_default + honest (user_id, org_id) conflict target; §18 is now volume-state-agnostic
3. Procedure doc: reference run #4, categories P + Q, the parity maintenance law, the census-form caveat, §18's aftermath-alignment runbook (password + two-statement default-org flip + the
   newest-org APPROVED seed), class-O's double evidence

### Post-round state alignment (all verified)

Tunnel restored last (HTTP/2 200, session_hint Domain=.jesspete.shop), canonical demo password, default org restored to the bootstrap's (the partial-index two-statement discipline), the
orchestrator's substrate probe shape restored (results[0] carries an APPROVED invoice — and the org-list orders newest-first, not default-first, now documented), forwarder running, census
48/158 on the drift-proof pg_class form (the naive form reads 50 after suite runs — the stray core.auth_group family is excluded by design in the orchestrator's census, so future runs are
safe).

### The honest caveats

- P301 landed mid-round (backend 5137 → 5139) — this round's green matrix is recorded at the P300 counts it actually tested; the next mirror cycle re-aims at 5139
- Uncommitted: the procedure doc + the §18 script fix (the runner bump went in with P301's commit) — ready for your staging

The three repaired artifacts are now validated in production form: the Dockerfile contract survives purges with zero manual repairs, the orchestrator runs green end-to-end in its designed
plain posture, and the procedure doc correctly predicted, caught, or now documents every failure class this round produced.
