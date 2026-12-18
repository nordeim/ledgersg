Starting the P254 wave. Refresh the workspace and check state:
The pull brought `docs/session_513.md` — the owner's session log reviewing my P253 wave. Read it to ground the P254 wave:
The owner's `session_513.md` is the transcript commit of my P253 wave (the "update session log" convention — no new directives). This wave is **P254**: validate P253 stands, then land the REGISTERED tail (the recovery-code **pepper re-key** — L06b's hardening half). Set up:
P253 stands (17/17, v1.2.87, census holds). Docker unavailable (z-mirror stays REGISTERED). Configs present. Now ground the pepper re-key — the REGISTERED row from the P253 plan §5. First the mint/consume seams and any other digest sites:
Two digest sites (mint :728, consume candidates :495). Check for other verify paths + the env-knob house pattern:
All grounded: webauthn only references the precedent in comments (no digest path), the E098 gate is the house pattern, and there are exactly two digest sites. Check how tests drive the settings (the p185 override_settings convention) and the E098 gate's test module for the shape:
All seams grounded (the E098 gate test shape, the `_FakeConnection` injection seam, the two digest sites). Write the P254 plan:
Plan saved. Now the RED module — first verify the test seams (how p185 overrides settings, the `_FakeConnection` import path):
Seams clear. Write the RED module:
**RED for the right reasons across the board**: a1 (the mint isn't peppered), a2 (the peppered row can't consume), a3 (the pre-pepper row can't consume under the pepper), a4/a5 (the UniqueViolation — a3's `.update()` on ALL rows collides digests... no wait, a4/a5's failure: the plain sha256 of `codes[0]` already exists — a3 updated ALL rows to the same digest. That's a test bug: a3 should update only ONE row). Also a4 fails because... let me look — a4 asserts the plain digest but the DB now has a3's polluted state? No — each test is isolated (django_db). a4's actual failure: the mint wrote plain sha256, and the assert should PASS... unless the pepper setting isn't read at all, so a1's digest is plain too. a1 failing confirms that. a4's failure with the same "back-compat" message means the digest didn't match plain sha256 either — let me check what the mint actually stores:
The `.first()` row isn't necessarily `codes[0]`'s row (bulk_create ordering). Fix the test to be order-independent, and fix a3's row targeting:
**RED for exactly the right rows**: a1 (the mint's digest form under the pepper) + b1-b5 (the gate). The controls pass (the round-trips are form-agnostic without the pepper). Now GREEN — the settings knob first:
Now the mfa_service seam — the `_peppered_digest` helper, the peppered mint, and the dual-read consume:
The helper landed (the first assert passed) but the mint replacement's count failed — the mint line has different whitespace. Check:
The helper block landed in the file but the script died at the mint step — the file now has the helper but no settings import and un-updated sites. The mint line at :728 has deeper indentation (16 spaces). Also the helper I inserted references `settings`/`hmac` — check imports, then redo the remaining steps:
The helper did NOT land (assert 1 was the _P145_CUTOVER match, then the Write... no — the script asserted at the MINT step AFTER writing? No: `open(p,'w').write(s)` is at the END — the assert at step 2 aborted before any write. File is unchanged. Good — redo all steps with the correct indentation:
It's `UTC` not `dt_timezone.utc` (ruff --fix renamed the import). Fix the anchor:
The settings import never landed (the first failed script added it in-memory then aborted). Add it now:
**a-family GREEN: 5/5** (peppered mint, round-trip, dual-read migration window, back-compat, P253 interplay). Now the E100 gate in production.py — place it after the E099 block following the E098 pattern:
**P254 module GREEN: 10/10.** Now verify no regressions — the MFA family + the boot-gate family + ruff/mypy on touched files:
Family green (95/95) but ruff has 3 fixable + mypy 11 errors in the new module. Fix both:
Strict mode applies to tests too — but the ratchet tolerates the 3432 baseline (untyped helpers like p136's own `_import_production` count inside it). My module just needs **zero net-new errors**. My last edit adjusted the helper — re-run mypy to see where it stands:
My clever return-shape hack was a mistake — use the honest typed form (`ModuleType`):
**Zero mypy errors + 10/10 tests.** Now the .env.example block (Module C):
**SWEEP OK — zero drift** (the env parity gate holds with the new knob). Now DEPLOYMENT §12.10 + docker env doc:
§12.10 is taken (breach corpus) — my gate comment must reference §12.9c instead. Add the runbook subsection after 12.9b + fix the E100 gate/runbook cross-references:
All refs consistent at §12.9c. Now the docker env doc row (the earlier script died before it):
The docker env doc is a per-wave log (not a knob index). The P254 entry goes at the wave-log tail:
Docs-env ring done. Now the full re-cert — backend pytest first (expect 4431 = 4421 + 10):
While they run, the corpus re-pin — manifest P254/session_511 (4421→4431, badge 5850→5860), CHANGELOG 3.99.87, version cells, and count surfaces:
Now the count surfaces across the corpus (README badge, AGENTS/PAD matrices, CLAUDE, TESTING, skills, DEPLOYMENT §7, poster, docker family):
Now the z-summary P254 wave entry + the API guide P254 addendum:
Now check the certs' progress + run the corpus-gate family to catch stragglers:
A duplicated `import sys` from my earlier edit. Fix:
All lint gates + module green. Check the background certs' progress:
Both still running. While waiting, write the session_514 transcript + completion report + worklog:
The worklog entry, then check the certs:
**Web gates all green: vitest 1343/1343, tsc clean (0), eslint clean (0).** Backend cert still running. While it finishes, re-seed the demo substrate for the mobile-nav proof (the backend server needs restarting — check it first):
Both servers up. Seed the demo substrate (the cert is running against the test DB but the demo rows don't disturb count-sensitive tests — actually to be safe, wait for the cert to finish first, then seed + screenshot + e2e. Wait:
The freeze-count grew 59 → 60: my E100 gate added a broad-except at production.py:780 (the `except Exception` in the DB probe — the same class as E098's own probe, which is in the frozen set at :573). The honest fix: my gate's `except Exception` is the documented conservative precedent (E098/E096's own shape) — the gate's freeze pin moves 59 → 60 with the wave, with the new site listed. Find the pin:
p112 green (4430 + this 1 = **4431/4431**). Now seed the demo substrate + the mobile-nav live proof at 375px + screenshots (2938-2943):
Same as last wave — the backend's pooled connections died when the cert's DB reload happened mid-session. Check the login error first, then restart the backend:
Demo substrate seeded. Now the mobile-nav live proof at 375px + the screenshots:
Mobile-nav proof complete (drawer opens `expanded=true`, Reports navigation lands — the 54th proof; screenshots 2938-2943 captured, non-blank). Now the final e2e:full:
**E2E FULL: 86/86 PASSED (6.6m)** — the 54th consecutive mobile-nav proof. All gates green:

- **backend pytest 4431/4431** · **vitest 1343/1343** · **e2e 86/86** · tsc/eslint clean · bare ruff + scripts gates clean · **mypy ratchet 3432** · schema **v1.2.87** (no rung) · census **48/157** · badge **5860**

Commit and push:
All 34 files intentional. Commit:
Committed `bc7a4cfb`. Now the SSH push via the wrapper:
The **P254 wave is complete, certified, committed, and pushed**. Final status:

## P254 — Session 511 Completion

**The full certification (all green, counts match the manifest exactly):**
- **backend pytest 4431/4431** (4421 → 4431, +10 the gate module) · **vitest 1343/1343** (165 files) · **e2e 86/86** via `test:e2e:full` — **the 54th consecutive mobile-nav proof**
- tsc/eslint clean · bare ruff + the scripts-tree gates clean · **mypy ratchet held at 3432** · env sweep **SWEEP OK — zero drift**
- **NO schema rung** (the pepper is service/settings-level) · schema **holds v1.2.87** · census **holds 48/157** · badge **5850 → 5860**

**The wave (the P253 plan's REGISTERED hardening half, per the [P254 plan](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-18_P254.md)):**
1. **The peppered mint** (report 4's L06b storage half): the new `MFA_RECOVERY_PEPPER` knob + the `_recovery_digest` helper — with the pepper set, recovery digests are **HMAC-SHA-256 under the server pepper** (a leaked `code_hash` column alone can't be brute-forced offline); with no pepper the mint keeps the plain sha256 (dev/testing byte-identical).
2. **The dual-read migration window** (the E097/E098 rotation precedent): the consume probes both forms, so pre-pepper rows keep consuming — never bricks a holder mid-login. The P253 force-re-mint is mint-time-keyed (interplay pinned).
3. **The E100 production boot gate** (the seventh registered check, the E098 mirror): recovery rows with no pepper refuse the production boot; a <32-char pepper refuses it too; no rows + no pepper is clean. Dev/testing keep the empty default (z_sandbox stays IGNORED).

**Also handled:** the in-step rows (the p112 broad-except freeze 59→60 for the E100 probe; the mypy honesty fix — the `ModuleType` return); the runbook at **DEPLOYMENT §12.9c** (§12.10 was taken — all cross-refs fixed); both `.env.example` templates; the docker env doc note; the API guide P254 addendum; the full corpus re-pin; screenshots **2938-2943** (mobile nav open + navigated at 375px, invoices, reports, settings, dashboard); [session_514.md](/home/z/my-project/ledgersg/docs/session_514.md) + worklog + the [P254 completion report](/home/z/my-project/ledgersg/docs/P254_session511_completion_report.md).

**The register after the wave:** the docker z-mirror re-verification stays REGISTERED (Docker unavailable in this sandbox this session); the dev/demo-posture family stays IGNORED per your standing instruction.

**Pushed:** commit `bc7a4cfb` to `main` via the SSH wrapper — remote synced to `bc7a4cf`, key material shredded, working tree clean.
