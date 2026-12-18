Session 510 — the P253 wave. Refreshing and validating:

The pull: already at my P252 push (`63732e56`) — no new upstream commits;
`session_512.md` does not exist yet (the owner's numbering pattern: this
file IS the session-510 transcript). P252 stands on the pulled tree: the
idempotency-prose gate + the P243 family 16/16, the schema v1.2.86, the
census 48/157.

The wave's rows — the P252 plan's post-wave addendum (the session-509
independent sweep's REGISTERED hygiene tail), each re-grounded at the
current tree this session: report 4's LSG18-L06a (the TOTP future-window
pin: `_matched_counter` accepts the +1 skew window at
mfa_service.py:239-259, `_record_success` pins
`last_used_counter=matched` — the current window's own code refused for
up to ~30 s), L06b (the mint's unsalted sha256 at :581 + the legacy
10-char consume candidates at :382-392 — brute-forceable at rest,
unre-hashable in place), the sweeper's missing runtime UUID assert
(filing_break_glass_service.py:102, the f-string SQL boundary — reports
3 L02 + 5 LSG18-L02's own named remedy), the two stale-comment
one-liners (the p177 "newest is v1.2.82" parenthetical, the docker
SKILL's "160 files / 1314 tests" vitest leg), and the act()/DialogTitle
verify-then-close row.

The plan: `docs/REMEDIATION_PLAN_2026-12-18_P253.md` (Module A the
future-window availability fix; Module B the legacy force-re-mint;
Module C the sweeper guard + the doc-truth one-liners; Module D the
standing rows; the pepper re-key REGISTERED — the dual-read migration
story).

Module A's design pressure-tested live: the naive "+1 pins the current
counter" would let the same future code verify twice at its natural
window (the single-use regression) — the honest design is a ONE-SHOT
state the device row could not encode, so the wave's schema rung
**v1.2.87** (ADD COLUMN ONLY — `core.totp_device.skipped_window_start`;
the census HOLDS 48/157): the future-jump acceptance stamps the skipped
window's start; the skipped window's own code verifies EXACTLY once
(the `_replay_refused` exception clears the stamp at its acceptance);
the stamp self-expires across the window roll; the +1 code's own replay
still meets the pin equality and refuses. The three verify arms
(login/step-up/deactivate) rewired to the helper; the monotonic pin and
the anti-replay doctrine byte-unchanged.

Module B: the consumed legacy row probes the mint-time bound (the P145
cutover, 2026-12-09) and revokes the outstanding legacy siblings in the
same consume path — the holder never bricked mid-login (the legacy row
still consumes), the 128-bit shape keeps the standing batch semantics,
and the auto_now_add backdate lands through a targeted .update() in the
test helper (the constructor value is overridden — the ORM's own
footgun, found live).

Module C: the runtime `assert isinstance(org_id, uuid.UUID)` at the
f-string SQL's interpolation point (the `uuid` import promoted from
TYPE_CHECKING — the runtime guard needs the real module); the p177
parenthetical → v1.2.87; the docker SKILL's vitest leg → 165/1343.

The RED-first gate module
`tests/security/test_mfa_future_window_p253.py` — 10 rows (a1-a4 the
window family, b1-b4 the recovery family, c1-c2 the sweeper family);
RED for exactly the right reasons (a1/b2/b4/c1 fail, the controls pass),
GREEN 10/10 after the rung + the fixes.

The data-pollution incident (the P251 wave's own documented class,
found live again): my two debug users committed real device rows to
the shared test DB — the p185 reseal walk found them (2 unsealable
rows), the p136 audit-trail counts drifted (8/24 vs 1). The remedy: the
debug rows deleted, the test DB reloaded clean at v1.2.87 (the P249
convention), the p136 header pin re-pinned in-step, and the full MFA
family re-certified **137/137**.

The doc-truth tail: the p177 header pin, the p216 sentence/head pins
(v1.2.87 in-step), the backend README's schema row, the poster's schema
tile — the corpus-gate family swept green (the P84/P213/P214/P228/
P233/P234/P235/P178/P225/P159/P191 modules).

The act() verify row closed by inspection: ZERO `act(...)` warnings
across the vitest suite (136/136 in the sampled run).

The mobile-nav standing row (the 53rd proof): the demo substrate
re-seeded through the real flows (the backend restarted fresh — the
pre-reload server held dead connections to the dropped DB, found live);
the agent-browser live check at the 375px viewport (the drawer opens
`expanded=true`, the links visible, the Reports navigation lands — the
Tailwind v4 standalone-`translate` discipline holding); the screenshots
2932-2937 (the mobile nav OPEN + navigated, the dashboard, the invoices,
the settings, the reports pages).

The corpus re-pin: the manifest P253/session_510 (4421/1343/86, badge
5850), the CHANGELOG 3.99.86, the version cells, the README badge + rows
+ the Database row v1.2.87, the AGENTS/PAD header matrices + Key Metrics
+ Test Breakdown, the CLAUDE backend cell, the TESTING guide tail, the
Hostinger skill's three figure rows, the sandbox setup skill header,
the DEPLOYMENT §7 comment, the poster's full family (the badge tiles,
the schema tile, the stat-note, the foot-prov, the sprint tile, BOTH
plan links), the docker runner's expect-lines, the docker README's
totals row, the z-summary (live counts + session pointer + the P253
wave entry), the z-sandbox SKILL (wave label + target sentence + vitest
leg), the API guide's P253 addendum (the availability fix + the legacy
force-re-mint posture) + the Last-Updated stamp.

The full certification: backend pytest 4421/4421 (the bare-pytest full
collection) · vitest 1343/1343 · e2e 86/86 (the 53rd consecutive
mobile-nav proof) · tsc/eslint clean · the mypy ratchet holds 3432 ·
the census HOLDS 48/157 at the new schema v1.2.87.

The register after the wave: the recovery-code pepper re-key (the
HMAC-SHA-256 + server-pepper hardening — the dual-read migration
story) and the docker z-mirror's in-container re-verification stay
REGISTERED; the dev/demo-posture family stays IGNORED per the owner's
standing instruction.
