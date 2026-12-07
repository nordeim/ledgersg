# Session 270 / P128 — the HALF_UP line-rounding alignment (audit 1's F-02/F-07)

Continuing the standing sprint — now **session 270 / P128**. The
workspace was full-wipe (the first full rebuild since the P119 note);
the clone brought the two NEW independent audits (committed
`b8e097fc`) for this session's register.

**The remediation — audit 1's F-02 + F-07 (Medium + Low, subsumed):**
"Server line rounding is banker's rounding (HALF_EVEN), the client and
GST engine use HALF_UP … A 1-cent difference between the preview the
user approves and the persisted tax invoice, plus a statutory base
(`line_amount`, hence GST and F5 Box 1/6) that depends on a rounding
mode the rest of the system doesn't use." The remedy is the ALIGNMENT
— TDD RED-first (+7 backend tests → **2099**; +6 web tests → **930**;
NO schema change — the app-level fix, the schema stays v1.2.26):

- **The backend leg:** `DocumentService.add_line`'s three bare
  `.quantize()` sites (the 4dp discount, the 2dp line amount, the 2dp
  total) are explicitly `ROUND_HALF_UP` — the ambient decimal
  context's default was `HALF_EVEN`, so an exact-half amount with an
  even kept digit (the audit's own probe: 3 × 33.335 = 100.005)
  persisted `line_amount` **100.00** while `money()`,
  `calculate_line_gst` and the client preview all said **100.01**.
- **The client leg:** the web `gst-engine.ts` mirrors the server's
  exact arithmetic order (discount 4dp HALF_UP → line 2dp HALF_UP →
  GST 2dp on that base) — the preview the user approves IS the
  persisted tax invoice, to the cent, at every boundary.
- **The shared boundary table:** ONE table executed by BOTH suites
  (`tests/invariants/test_half_up_line_rounding_p128.py` + the
  engine's vitest block, row-for-row) — the audit's discriminating
  rows and the both-modes pins, the table-driven evidence the audit
  itself prescribed.
- **The trivial lows riding the sprint:** F-10 — `money()`/
  `display_money()` drop the `float` their bodies reject (the
  annotation now agrees with the NO-FLOATS runtime rule; the mypy
  ratchet re-measured, 684 unchanged) · F-11 — the tree's single
  eslint warning (the unused `expect` in `e2e/pdpa.spec.ts`) removed;
  the PAD's "ESLint 0 errors / 0 warnings (src+e2e)" register row is
  true again.
- **The Docker-stack repair (the orchestrator's colour codes):** the
  static review of the four deployment files found the P93-P122
  posture intact and ONE real defect — all six orchestrator colour
  constants carried only the ESC escape text with no styling sequence,
  so every log line rendered escape junk on a daemon host. Restored
  verbatim (byte-verified via od); the orchestrator bumped 2.7.0 →
  2.8.0 with the in-step p110 gate pin update.

**Your mobile-nav question:** working as expected — **17/17, the 83rd
consecutive verdict: NO TailwindCSS v4 bug**.

**Verification matrix (all green):** pytest **2099 ×2** (53.44s +
54.94s) · vitest **930/930** (+6) · tsc 0 · eslint **0 errors / 0
warnings** (the F-11 closure) · ruff **0 tree-wide** · mypy
**684≤823** · e2e:full **81/81 ×2 — both first-run clean** ·
rls_smoke **13/13 as `ledgersg_app`** · corpus gate green (badge
**3110**) · Docker static gates green (p110's 14/14 with the 2.8.0
pin) · doc-truth gates green · env sweep zero drift · screenshots
**1264-1271 — all pixel-verified** (captured against the restarted
remediated backend).

**The docs batch:** the P128 plan
(`docs/REMEDIATION_PLAN_2026-12-08_P128.md` — its §0 ledger
re-validates BOTH audits finding-by-finding; its §4 register carries
the prioritized forward queue: H-01's code half + F-03 first, then
F-04, F-01, F-06, the M-ladder, F-05, F-08, I-01's remainder, the
dev host-split alignment, and the long-term H-02 MFA register) ·
CHANGELOG · the corpus surfaces (README badge/suites/Backend Suite row
+ audit 1's I-01 stale **2069** cell re-bumped to 2099 · CLAUDE
Frontend row · PAD Test Coverage row · DEPLOYMENT expected-count ·
the sandbox skill's §8 numbers) · the AGENTS/CLAUDE heads (CLAUDE
2.125.0) · DEPLOYMENT (the P128 revision preamble) · the API guide
3.62.0 (the line-calc HALF_UP semantics) · both posters (2099/930/
3110) · the Docker orchestrator 2.8.0 note in README/AGENTS/CLAUDE ·
the worklog entry + the session_270 log.

Report copies: [P128_SESSION_270_SUMMARY.md](/home/z/my-project/download/P128_SESSION_270_SUMMARY.md) ·
[REMEDIATION_PLAN_2026-12-08_P128.md](/home/z/my-project/download/REMEDIATION_PLAN_2026-12-08_P128.md) ·
[session_271.md (the narrative)](/home/z/my-project/download/session_271.md).
The remediated codebase lives at https://github.com/nordeim/ledgersg
(main @ the P128 commit).
