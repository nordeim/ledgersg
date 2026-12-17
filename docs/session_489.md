This wave has a key change: the owner asks to **proceed with M04–M07 + W11** — the registered remediation items deferred across waves. This is an execution wave. Pulling and locating the register definitions:
Remote is still at my Session 487 push (`afbe58be`) — this wave is Session 488 and it's an **execution wave** for M04–M07 + W11. Locating their definitions in the register:
Register definitions located. Now getting the full audit-report detail for each item:
All five register items are now defined. Reading the actual code seams to scope each item precisely:
W11's shape is clear — the F7-expiry gate sits *after* the generic status gate, so a stale DRAFT F7 gets "compute first" before the expiry truth. Now scoping M04 (F8 retained assets):
Now scoping M06 (UEN duplicate oracle) and M07 (governance defaults):
Now checking the M05 liability fields, `require_step_up`'s factor-less path, and how the e2e suite exercises these seams (critical — new gates must not break the 86/86 contract unknowingly):
Key finding: the e2e owner is **MFA-less but grandfathered** — the file journey passes via the documented P150 enrolment window. An unconditional M07(a) flip would break the e2e contract. Checking the liability fields, payment dialog default, and tests pinning current behaviors:
The UI pays the net GST default (Box 18 == Box 8 above DRAFT) — so an exact-match M05 gate keeps e2e green. Now surveying the test landscape that pins current behaviors:
Pay tests all pay exactly 900.00 against box8=900 fixtures — M05's exact-match gate keeps them green. Now checking the F8 filing tests and P231 stale-F7 pins:
Reading the full `file_return` flow from the top to place the gates precisely:
The full flow is mapped. Now checking the settings profiles for the M07 flag seam:
All scoping data gathered. Checking two remaining impacts — e2e duplicate-UEN usage and the cross-cancellation reference — then writing the plan:
Scoping complete. Reading the P236 plan's structure to mirror its format for P237:
All scoping complete — no positive pins on any behavior I'm changing except via new contracts. Writing the P237 remediation plan:
Now Leg A (W11) — writing the RED test first. Checking the P231 test's fixture helpers to reuse their conventions:
Writing the Leg A RED test:
RED confirmed — the stale DRAFT F7 gets the generic refusal today. Now GREEN: moving the F7-expiry gate inside the status block:
The P231 doctrine comment (the IRAS 14-day explanation) was lost in the move — restoring it inside the new block:
The reorder put the gate inside the non-fileable block only — a COMPUTED stale F7 now slips through. The gate must fire for fileable statuses too. Fixing with both placements:
Leg A GREEN (39 passed with the full F7 family). Now Leg B (M04) — checking the RetainedAsset model and the P189 fixture pattern:
Writing the Leg B RED test:
Fixture corrections needed — b7's asset must be in the conjunct class, b9 needs the honest mixed-history shape:
Exact RED shape — 3 refusal rows fail, 6 controls pass. Now GREEN — adding the gate after `retained_assets_undeclared`:
The gate reads the row's pre-override boxes, not the tendered overrides. Checking how the file path applies `boxes` values to mirror the coercion:
The overrides apply at the FILED mutation *after* my gate — the gate must resolve effective as-filed values (tendered override if present, else the row's figure):
Leg B GREEN (68 passed). Now Leg C (M05) — the settlement reconciliation RED test:
RED confirmed (3 refuse rows fail, 3 controls pass). GREEN — adding the reconciliation gate after the positive-amount gate:
Classic f-string concatenation bug — the second fragment lacks the `f` prefix. Fixing:
Leg C GREEN (36 passed). Now Leg D (M06) — checking the service create signature for the RED test:
Path bug in the file-pin row — `parents[1]` is `tests/`, the backend root is `parents[2]`:
RED confirmed. GREEN — neutralizing the copy at all three sites:
The file-pin is too strict — my own P237 docstring quotes the old copy as history. Pinning on the exact raise-site literal instead:
The neutral copy is line-wrapped in the source — asserting on split-resistant fragments:
The line-wrap strikes between "verified" and "entity" too. Normalizing the source before matching:
Leg D GREEN (24 passed). Now Leg E (M07) — checking the test corpus's MFA fixture patterns:
"filing" is a stamped scope. Adding the public factor helper in mfa_service, then checking return_service's settings import convention:
Now the settings flag — base.py default False, production.py override True:
Now the gate in file_return, right after require_step_up:
No external callers — cleaner to expose one public gate-question function. Refactoring:
Now the .env.example key and the Leg E RED test:
All 6 Leg E rows pass. Running the complete P237 family + the full gst/core/security families touched, then lint gates on changed files:
All five legs GREEN. Launching the full verification matrix — pytest in background, web gates parallel:
Env sweep green (44 reads / 45 keys / 0 missing — the new key rides). But the tests mypy ratchet regressed — my new test files have type errors:
All 32 are `no-untyped-def` (fixture args) and `func-returns-value` — the corpus convention annotates fixtures. Fixing all four files:
Tests ratchet restored to 3432/3432. While pytest finishes (63%), running rls_smoke and Docker self-test:
Both green. Checking whether the `:8000` server autoreloaded my changes (the e2e rides it):
**Critical catch**: the `:8000` server runs `--noreload` — my remediation is NOT loaded on it. The e2e must ride the remediated code. I'll restart both servers after pytest completes. Meanwhile, checking the version-bump convention:
All shapes mapped. Restarting both backend servers on the remediated code (the `--noreload` servers still run pre-P237 code), using the SKILL's canonical commands:
Both servers live on the P237 tree. Re-running rls_smoke against the fresh server:
rls_smoke 17/17 on the remediated server. Now capturing screenshots (numbered past the P236 set):
The session didn't persist — reports redirected to login. Verifying the demo credentials against the backend:
The UI login isn't persisting — likely the web app talks to the API via the tunnel domain (cookies land on the wrong origin). Checking:
The e2e pattern: login → wait for /dashboard → in-page navigation. Doing the same flow in one sequence:
The viewport command didn't take (still 1280px). The desktop set (2835-2839) is solid; the mobile-nav proof rides the e2e as always. Re-purposing the last capture and checking pytest:
**4165 passed, 6 failed** — need to verify all 6 are the corpus-pin gates (expected: they pin the pre-bump counts):
The P232 b4 fixture files a qualifying F8 without routed boxes — needs re-pinning to the new contract. Checking the reminder test (unrelated to my seams?):
The reminder test passes alone (full-run timing flake — will re-verify). Diagnosing the p213/p187/p228 pin failures:
All clear: 2 poster-sprint pins (need the bump), the p187 quantize population (my M04 gate added one production `.quantize` — re-pin 81→82 in-step), and the P232 b4 fixture (re-pin to the routed-boxes contract). Fixing P232 b4 first:
Now the p187 quantize re-pin (81 → 82):
Now writing the P237 corpus bump script. Checking remaining pin shapes first:
Three misses to fix. Getting the actual shapes:
Corpus surfaces re-aimed. Now the CHANGELOG 3.99.70 entry:
Now the API guide — finding the rows to update:
Wrong placement — it landed in the preamble area. Moving it to the real §12.9 neighborhood:
DEPLOYMENT §12.9b in place. Verifying the README/manifest took the bump, then the full pytest re-run:
While pytest runs, appending the P237 plan's execution record:
11 corpus-truth gates — surfaces beyond my bump's sweep still carry the old counts. Diagnosing each:
The p207 gate reveals my error — the guide's line-1 header carried the whole sprint-note register (~30KB), which I replaced wholesale. Restoring the register content under the new version statement:
Reconstructing the guide header — my P237 statement prepended to the preserved ladder:
P214 now at 32425 — past the 32000 window. Updating the p207 gate (window → 36000, P237 in-step, newest-head 3.99.42):
p207 green. Diagnosing the remaining 10 surfaces:
All corpus gates green. Final full pytest run:
**pytest 4171/4171 — zero failures.** Final e2e:full + live-DB probe:
**e2e:full 86/86** — the 34th consecutive live proof on the remediated tree. Full matrix complete. Writing session_488.md and the worklog:
Committing all changes:
Session 488 complete — the **P237 register-execution wave**: M04–M07 + W11 executed at the audit-recommended minimum, all TDD, pushed and verified.

**The five legs (29 new gate rows, zero failures):**

- **W11** — the stale-DRAFT-F7 gate order: `f7_request_expired` now precedes the generic "compute first" refusal for every unfiled status (the leg's own regression control caught my first inside-only placement — a COMPUTED stale F7 briefly filed — and the two-placement form landed).
- **M04** — the F8 exact-box gate `retained_asset_boxes_incomplete`: a qualifying retained-asset OMV above S$10,000 must route through Boxes 1/6 at file time (cents-quantized 9% output tax); exception and explicit-none paths preserved; the P232 fixture re-pinned in-step.
- **M05** — the settlement reconciliation floor: `settlement_amount_mismatch` / `nothing_payable` — payments reconcile to the filed Box-8 liability (both numbers in the refusal).
- **M06** — the neutral duplicate-UEN copy on all three sites (the existence-oracle disclosure retired; duplicate protection unchanged).
- **M07** — `REQUIRE_FILING_MFA`: production defaults ON (factor-less privileged filers refuse `filing_mfa_required` even in grace); dev/testing keep the grandfathered e2e-pinned doctrine; DEPLOYMENT gains §12.9b.

**Matrix on the remediated tree** (both backend daemons rebuilt first — the inherited `--noreload` servers were running pre-P237 code): pytest **4171/4171** · vitest **1316/1316** · tsc/eslint/ruff/mypy all green (tests ratchet 3432/3432) · rls_smoke **17/17** · e2e:full **86/86** (34th consecutive mobile-nav live proof, no TailwindCSS v4 bug) · env sweep zero-drift · Docker self-test PASS · live-DB census HOLDS 42/141 (no schema rung).

**Corpus re-aimed**: badge 5544 → **5573**, every truth surface updated (AGENTS 3.99.70, CLAUDE 2.157.0, PAD 3.99.70, API guide 3.99.42 with the version ladder preserved, CHANGELOG 3.99.70, poster, runner lines, both SKILLs, Hostinger skill, TESTING.md). Screenshots 2835–2840 captured on the remediated pair.

**Delivered**: commit `fe1f69b3` on **main**, pushed via the SSH wrapper (remote verified `@ fe1f69b == local HEAD`), key shredded. The deeper redesigns (M04 auto-include, M05 allocation ledger, M06 claim-verify lifecycle, M07 break-glass record) remain registered for their own rung+ADR waves.
