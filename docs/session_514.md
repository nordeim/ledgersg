Session 511 — the P254 wave. Refreshing and validating:

The pull brought the owner's `docs/session_513.md` — the transcript
commit of the P253 wave (the "update session log" convention; no new
directives). The tree stands at my P253 push `cff58f38`. P253
re-validated standing: the future-window + idempotency-prose modules
17/17, the schema v1.2.87, the census's 26 core tables (48/157), both
services up.

The environment rows: Docker NOT available in this sandbox this
session — the z-mirror re-verification stays REGISTERED; the
vitest/playwright configs and both .env.example templates confirmed
present.

The wave's row — the P253 plan §5's REGISTERED hardening half (report
4's LSG18-L06b storage half, the audit's own words: "Recovery hashes
are unsalted SHA-256, which is fine for 128-bit codes but weak for
legacy 10-char codes" — remedy: "use HMAC-SHA-256 with a server
pepper"). The P253 wave closed the WEAK half (the legacy revocation);
this wave closes the STORAGE half.

Grounded before execution: the two digest sites (the mint at
mfa_service.py:728, the consume candidates at :495 — the only two;
the webauthn service references the consume only as a comment
precedent), the E098 gate's full shape in production.py (the house
pattern for the new gate), the E098 test class's `_FakeConnection` +
`_key`/`_previous` injection seam, the base.py MFA_ENCRYPTION_KEY
block (the knob's home), and the settings-override convention the
p185 rotation tests ride.

The plan: `docs/REMEDIATION_PLAN_2026-12-18_P254.md` (Module A the
peppered digest seam — the mint, the dual-read consume, the interplay
rows; Module B the E100 production gate; Module C the env contract —
both .env.example templates, DEPLOYMENT §12.9c, the docker env doc,
the API guide addendum; Module D the standing rows).

The RED module `tests/security/test_recovery_pepper_p254.py` — 10
rows; RED for exactly the right rows (a1 the peppered mint + b1-b5 the
gate; the round-trip controls green). Two test-shape flaws found live
and fixed during the RED phase: the bulk_create row ORDER is not the
codes order (the set-comparison fix), and a3's blanket `.update()`
collided the code_hash unique constraint (the single-row re-mint
fix).

The GREEN seam: the `MFA_RECOVERY_PEPPER` knob (base.py, the house
block), the `_recovery_digest` helper (HMAC-SHA-256 under the pepper
when set; the plain sha256 when not — the dev/testing postures and
every pre-existing test row byte-identical), the mint rewired, and
the consume's dual-read candidates (the peppered HMAC beside the
plain sha256 — the E097/E098 rotation precedent; the pre-pepper rows
keep consuming; the P253 force-re-mint is mint-time-keyed, unchanged
— the interplay row pinned). The settings import lesson re-learned:
an aborted heredoc writes NOTHING — the import landed only on the
retry.

The E100 production gate (the seventh registered check, the E098
mirror): recovery rows with no pepper refuse the production boot; a
<32-char pepper (the entropy floor) refuses it too; no rows + no
pepper is clean (MFA unused); an unreachable DB returns no finding
(the E096 conservative precedent); the `_pepper`/`_rows` kwargs are
the tests' injection seam.

The env ring: the backend .env.example's annotated block + the root
index map row; the sweep re-run live: **SWEEP OK — zero drift**. The
runbook landed as DEPLOYMENT **§12.9c** (the first §12.10 ref I wrote
in the code comments was wrong — §12.10 is the breach-corpus runbook;
the subsection numbering re-checked and all three cross-refs fixed to
§12.9c). The docker env doc carries the P254 knob note (the EMPTY dev
default — no mirror knob change; the mirror refresh itself stays
REGISTERED).

The mypy ratchet lesson: the module's first typed shape used an
`object` return + a `types.ModuleType.__class__ and _mod` hack —
strict mode flagged the truthy-function and the attr-defined rows;
the honest `ModuleType` return (the p136 `_import_production` shape,
typed) closed all 11 errors to zero, and the TC003 finding moved the
import under TYPE_CHECKING. The ratchet HELDS at 3432 with zero
net-new errors.

The corpus re-pin: the manifest P254/session_511 (4431/1343/86, badge
5860), CHANGELOG 3.99.87, the version cells, the README badge + rows,
the AGENTS/PAD header matrices + Key Metrics + Test Breakdown, the
CLAUDE backend cell, the TESTING guide tail, the Hostinger skill's
figure rows, the sandbox setup skill header, the DEPLOYMENT §7
comment, the poster's full family, the docker runner's expect-lines,
the docker README's totals row, the z-summary (live counts + session
pointer + the P254 wave entry), the z-sandbox SKILL (wave label +
target sentence), the API guide's P254 addendum + stamp.

The full certification: backend pytest 4431/4431 · vitest 1343/1343 ·
e2e 86/86 (the 54th consecutive mobile-nav proof) · tsc/eslint clean ·
the bare ruff + scripts-tree gates clean · the mypy ratchet holds
3432 · NO schema rung (the pepper is service/settings-level; the
census HOLDS 48/157, the schema HOLDS v1.2.87).

The register after the wave: the docker z-mirror re-verification stays
REGISTERED (Docker unavailable in the authoring sandbox this session);
the dev/demo-posture family stays IGNORED per the owner's standing
instruction.
