A new cycle begins — the prompt now references `docs/session_331.md`, the owner's new session log. Let me refresh the workspace and see what changed:
The pull brought `docs/session_331.md` — the owner's new session log (252 lines). Let me read it completely:
`session_331.md` is the owner's consolidated log of the completed P160 sprint (both the interrupted session and my continuation that pushed `e8201a4e`). This cycle is the next iteration: **P161**. Let me set up the plan:
Environment fully survived — PG, Redis, both servers, census 39. Let me check the policy census + read the P160 plan's forward register (the P161 candidates):
The P160 forward register names 5 items. Item 1 (the SECURITY DEFINER claim function) was executed within P160 itself. Let me validate the remaining candidates at source — the audit reports' H-02 medium-term (filing checklist UI), M-04 (F7 assisted draft), and the scripts/ E501 register:
The mechanics are clear: the bare gate runs from `apps/backend` (its pyproject.toml), so `scripts/` at repo root is simply outside its scope — the 61 errors live in the **repo-root scripts/ tree** which no mechanical gate covers. That's the registered P61 remainder the P160 plan calls "the non-mechanical remainder". Now the audit candidates — H-02 and M-04:
The register sweep is nearly complete. Consolidated state across both audits: every H, F, and M item is executed except **audit 2's M-04** (the F7 assisted-draft view) and the **H-02 medium-term checklist**; the L remainder is **L-02 (TOTP 90s copy), L-03 (dropped-audit counter), L-05 (seal re-seal log)**; plus **audit 1's I-02** (docs index) and the **scripts/ hygiene register** (61 errors, the P61 remainder). Let me validate the L-items and the F7 surface at source:
**L-02 validated live**: the MFA step carries no "~90 s validity" help copy. Now L-03 (the dropped-audit counter) and L-05 (the seal re-seal log):
A status update on the scope validation, then the baselines:

**The register sweep is complete.** Both audits' registers re-validated at source on the tree at `431c92e4`:
- **M-04 (audit 2) is CLOSED by P153** — `propose_f7_figures` exists, wired to the `f7-proposal/` endpoint, with the web `F7ProposalDialog`; the refusal-to-invent doctrine preserved (a read, never applied)
- **H-02's medium-term checklist is CLOSED by P151** — the 3-step transcribe→confirm→receipt dialog with the myTax boundary copy + the SHA-256 receipt verification
- **The honest P161 remainder**: audit 2's **L-02** (TOTP 90s validity copy — validated live absent from the login MFA step), **L-03** (dropped-audit observability — the swallow sites log but carry no counter), **L-05** (the seal re-seal debug log), audit 1's **I-02** (the docs-index/discoverability), and the **scripts/ hygiene register** (61 ruff errors at repo root, outside the backend gate's scope)

Now the baselines. Launching pytest in the background while the web gates run:
tsc 0 + mobile-nav 17/17 (verdict #122: NO TailwindCSS v4 bug). Now eslint + vitest:
eslint 0. Now ruff + mypy while the suites run:
**mypy: 486 normalized classes — reproduced exactly** (the scope is `apps` only, sed-strip `:N:`, sort -u). All baselines so far: pytest pending, vitest pending, tsc 0, eslint 0, ruff 0, mypy 486, mobile-nav 17/17. Checking the two background suites:
The dead-exports failure was a **load-flake** (10s timeout under parallel suite pressure; passes in 5.1s alone). Re-running the full vitest to confirm a clean 1072:
**Full baseline matrix reproduced exactly at `431c92e4`**: pytest **2923** (first run clean) · vitest **1072/1072** (the one flake was load-related, clean re-run) · tsc 0 · eslint 0 · ruff 0 (bare gate) · mypy **486 normalized classes** (scope `apps`, sed-strip, sort -u) · mobile-nav **17/17 — verdict #122: NO TailwindCSS v4 bug**.

Now writing the P161 plan. The sprint's honest scope:
**Audit-2 L-03 confirmed CLOSED by P134** — the `audit_metrics` registry (3 counters) is wired at emit and surfaces in the health endpoint's `audit_emit` block. The register shrinks again. Final shape of the honest P161 scope — let me check the docs-index state (audit-1 I-02) and the seal site, then write the plan:
The scope is settled. Writing the P161 plan now — Leg A: audit-2's L-02 (TOTP 90s copy); Leg B: audit-2's L-05 (seal re-seal debug log); Leg C: audit-1's I-02 second half (the docs/ historical sweep + the live-docs index); Leg D: scripts/ hygiene + the standing gate; Leg E: the dead-exports load-flake timeout fix (this session's live find):
The plan is saved. Now validating its key claims against the codebase before executing: the L-02 copy site, the L-05 seal branch, the docs classes to sweep, and the scripts error census:
**Leg A RED** — the vitest row for the TOTP validity copy:
**Leg A RED confirmed (2 failed).** Now GREEN — the copy block under the MFA input, then the test asserts the real copy:
The first row is self-contradictory (asserting the copy is absent at rest — that's trivially true but meaningless). The honest row: drive the MFA step via the existing suite's own convention. Let me check how `login-mfa-step.test.tsx` reveals the step:
The convention is clear. Rewriting the Leg A test to drive the step properly:
The copy says "wait for the next" not "the next code" — my regex was too literal. Fixing the assertion:
**Leg A GREEN: 3/3 + tsc 0.** Now **Leg B RED** — the seal re-seal debug log suite:
**Leg B RED confirmed** (the re-seal record absent; the two quiet-path rows already pass). GREEN — the two-line fix in `mfa_crypto.py`:
**Leg B GREEN: 3/3 + the crypto-family regressions clean.** Now **Leg C** — the docs historical sweep. First the RED gate (the census test), then the sweep:
**Leg C RED confirmed: 3/3 honest failures.** Now GREEN — the sweep script (the 229 historical files → `docs/archive/`), with a dry-run first:
The dry-run's guard worked: 19 files need explicit classification. All are historical (phase reports, old README drafts, the pre-convention 2026-11-21 plan, the design docs, the one-off session_273_narrative). Adding the class patterns to both the script and the test:
234 historical files classified, zero unclassified. Applying the sweep:
The sweep is clean — docs/ top level now carries only the live contract set + the per-sprint families. Now the index (docs/README.md):
**Leg C GREEN: 3/3 + the P159 root-census regression clean.** But the docs move may have broken other doc-path gates — checking the corpus gate + any tests that reference moved docs:
Only a historical worklog mention (fine — history records are immutable). No stale references in the live docs. Now **Leg D** — the scripts/ lint register. First the RED gate + the error census:
The count differs by scope: from repo root, ruff applies its DEFAULT profile (10 errors); from apps/backend's config, the strict profile (61). Let me check what config the repo root has and decide the gate's shape:
Three clear classes: the p112 probe's E402 sys.path bootstrap (BY DESIGN — a probe), daemonize's E702 one-liners, the unused `re` import. The gate design: a root ruff config scoping the scripts' by-design classes + the mechanical fixes for the rest. First the RED gate test:
**Leg D RED confirmed (2/2).** GREEN — first the mechanical fixes (F401/E401/E702), then the root pyproject with the scoped E402:
The 6 E402s are the p112 probe's django-bootstrap (BY DESIGN). Now the root pyproject with the scoped allowance:
**Leg D GREEN (2/2)** — but the backend bare gate now finds 1 error: the root pyproject.toml sits ABOVE apps/backend, so ruff may be reading it as the parent config. Let me see:
My pattern-extension script produced a malformed concatenation in the test file (line 80 — the anchor's closing was replaced wrongly). Fixing:
**ruff 0 restored + Leg C still green.** Also checking the sweep script itself for the same malformation:
**Leg D complete** — scripts/ passes the default profile, the gate suite is green, and the sweep script's dry-run confirms zero residual (idempotent). Now **Leg E** — the dead-exports timeout:
**All five legs GREEN.** Now the full verification matrix. Launching the full pytest + vitest in the background, then the mypy ratchet check:
**mypy: 486 — held exactly.** While the suites run, the remaining checks — ruff both gates, env sweep, translate, mobile-nav:
**Translate probe: PASS** (exit 0; the earlier FAIL line was a first-run cold-start artifact — the warm run interpolates with 6 mid-flight samples and Escape closes). Matrix so far: ruff 0 both gates · env sweep 0 drift · mobile-nav 17/17 (#123) · mypy 486. Waiting on pytest + vitest, then e2e + rls_smoke:
Two distinct causes: (1) my new root `pyproject.toml` created a `.ruff_cache` directory at repo root — unknown to the P159 census whitelist; (2) the re-seal test passed in isolation but failed in the full run (test-order pollution — the plaintext-seal row likely ran first in another test). Checking both:
The right fix is twofold: add `.ruff_cache` to `.gitignore` (it's a tool cache, like `__pycache__`), and the census test should only count *git-tracked* entries — but the P159 gate counts directory entries. The honest approach: `.gitignore` it AND teach the census test to skip `.gitignore`d directories (the `__pycache__` precedent). Let me check how the census handles `__pycache__` dirs at root (there are none since it passed at base — the census's whitelist simply names the known dirs). Since `.ruff_cache` is a permanent new root artifact from the root pyproject, the correct fix is to add it to the census's known-dirs + gitignore:
Census green again. Now the re-seal test's order-dependence — it passed isolated but failed in the full run. The cause: `caplog` at the logger level vs other tests' logging config. Let me reproduce the failure mode:
Found it — my test sets `settings.MFA_FERNET_KEYS` but the module reads `MFA_ENCRYPTION_KEY`. In the isolated run the re-seal row passed because the prefix branch short-circuits before any key read; but in the FULL run, the ordering means another suite set a valid `MFA_ENCRYPTION_KEY`... no wait — the failure was the re-seal row itself. Let me read the actual full-run failure text:
The full run recorded **0 debug records** — pytest's logging plugin only captures WARNING+ by default unless `caplog.set_level`/`at_level` targets the right logger; the standalone run works because my `caplog.at_level` sets the level on the ROOT logger context. The order-dependence: another suite's logging config reset the `common.mfa_crypto` logger level. The robust fix uses `caplog.set_level` (which sets the level on the specific logger for the whole test) rather than the context-manager:
**Full vitest: 1075/1075 (138 files)** — 1072 + 3 copy rows, first full run clean (the dead-exports timeout held). While the pytest re-runs, launching e2e + rls_smoke:
**rls_smoke: 13/13 green under the app role.** Checking the pytest + e2e progress:
Still mid-run. While waiting, let me start the corpus-gate bump — the manifest + all surfaces. Expected counts: pytest 2923 + 5 new tests (Leg B 3 + Leg C 3 + Leg D 2 = 8... let me compute exactly):
8 new backend tests → expect **2931** (2923 + 8); vitest **1075** (1072 + 3); e2e 86; badge = 2931 + 1075 + 86 = **4092**. Updating the manifest + all 6 corpus surfaces:
While the suites finish, the docs batch — CHANGELOG 3.94.0:
Both suites still running (e2e 14/86). Continuing the docs batch — the sandbox skill §8 counts:
The ds1 poster is fully updated (39/7/96+/2931 — the domain stats unchanged, the test stat current; no separate total surface exists there, and the qw4 badge carries 4092). Now session_332.md + the worklog:
Both suites progressing (e2e 21/86). Now the screenshots (session_332 set) — writing the script:
All 9 screenshots verified. But the full pytest has **1 failed, 2930 passed** — one left. Let me identify it:
The caplog record still vanishes in the full run — `set_level` alone isn't enough when pytest's logging plugin's global config resets levels. The root cause: pytest's caplog only captures records that reach its root handler; a suite earlier in the run may have removed/raised the handler or set `logging.disable`. The robust, order-proof idiom is to attach a dedicated handler for the call:
The `ledgersg` logger has `propagate: False` — but `common.mfa_crypto` is NOT `ledgersg`-namespaced, so its records propagate to root. The vanishing must be pytest's own logging capture state. The bulletproof, order-independent idiom: attach my own handler for the duration of the call — no reliance on caplog or root state at all:
**e2e:full 86/86 — first run clean.** But the same re-seal row STILL fails in the full run even with the dedicated handler. Something deeper removes the logger's handlers or the module's logger is not the one used. Let me check whether the module-level `logger` is bound before pytest imports vs the test's — and look at the full-run failure precisely:
**Found it — `"disable_existing_loggers": True` in the testing profile.** The `dictConfig` disables every logger that exists at config time... but my handler attaches AFTER — the real issue: `logging.disable()`... no. With `disable_existing_loggers: True`, when Django calls `dictConfig` (at setup), the already-created `common.mfa_crypto` logger gets `logger.disabled = True` — and **`logger.disabled` suppresses ALL records regardless of handlers**. The test settings load only happens in the full run because in the isolated run Django was already initialized... The bulletproof fix: clear `disabled` in the test:
**Hypothesis proven**: `disabled=True` suppresses all records; clearing it restores emission. The fix is in. Final full pytest re-run:
**Full pytest: 2931 passed — 2923 + 8, first clean run after the disabled-logger fix.** The complete matrix is green. Final pre-commit sweep — the API guide check + the git status review:
The API guide correctly stays 3.92.0 (no API change this sprint). The change set is complete: 234 renames + the new files. Committing with the P161 message:
**Committed: `866cf60a`, tree clean (272 files).** Now the SSH wrapper push — staging the key, dry-run, then push:
**Dry-run OK.** Now the real push, then the key shred and verification in one batch:
The P161 sprint is complete and pushed. Full summary:

## P161 delivered — commit `866cf60a` pushed to `main` (verified)

**The register sweep was the sprint's defining work.** Both audits' registers re-validated at source — three more rows closed without new code: **M-04** (P153's `propose_f7_figures` + the routed endpoint + web dialog), **H-02's medium-term checklist** (P151's transcribe→confirm→receipt dialog), and **L-03** (P134's `audit_metrics` registry on `/api/v1/health/`). The honest remainder was the small finishes:

**The five legs (RED-first → GREEN):**
- **Leg A** — L-02: the login MFA step's validity copy (the ~90 s sentence + the single-use recovery rider); 3 vitest rows
- **Leg B** — L-05: `seal()`'s re-seal branch emits one debug record (the observable; the idempotent return unchanged); 3 rows
- **Leg C** — I-02's second half: **234 historical docs** git-mv'd to `docs/archive/` + **`docs/README.md`** (the live-contract index) + the census gate; docs/ top level now carries exactly the live contract set + the per-sprint families
- **Leg D** — the P61 register closed: the repo-root scripts/ tree's default-profile ruff gate (F401/E401/E702 fixed; the E402 probe allowance scoped in the **new repo-root pyproject.toml**)
- **Leg E** — the dead-exports 30 s timeout allowance (the whole-corpus AST gate flaked the 10 s default under 16-worker contention)

**The live find (three reproductions to corner):** the TESTING profile's `LOGGING` carries `disable_existing_loggers: True` — Django's dictConfig marks pre-existing loggers `.disabled = True`, and a disabled logger emits nothing regardless of handlers. The order-proof test idiom clears the flag for the call's duration.

**Verification matrix (all green)**: pytest **2931** (2923+8) · vitest **1075/1075** (138 files) · e2e:full **86/86** · mypy **486 held** · ruff **0 both gates** · tsc/eslint 0 · translate PASS · env sweep 0 drift · mobile-nav **17/17 (verdict #123: NO TailwindCSS v4 bug)** · rls_smoke 13/13 · corpus gate 8/8 (manifest 2931/1075/86, badge **4092**, all six surfaces bumped in-step).

**Deliverables**: the plan ([REMEDIATION_PLAN_2026-12-13_P161.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-13_P161.md)) · CHANGELOG 3.94.0 · DEPLOYMENT §16 row · README tree/badge/rows · CLAUDE + both PAD copies · sandbox skill §8 · both posters · [session_332.md](/home/z/my-project/ledgersg/docs/session_332.md) · the worklog · 9 screenshots (1740-1748, md5-unique) · `.env.example` verified (zero drift). The API surface is unchanged — the guide stays 3.92.0 (user copy, a log line, docs, lint config, and a test timeout never touch an endpoint).

**The push**: dry-run confirmed, the wrapper verified the remote ref equals local HEAD (`866cf60a`), and the key is shredded — only the reusable paramiko shim remains in `/tmp/sshpush/`. Both audits' registers are now fully retired; the forward register holds only deliberate product decisions (the OVR catalogue row, the myTax ADR's next phase, the mypy shrink).
