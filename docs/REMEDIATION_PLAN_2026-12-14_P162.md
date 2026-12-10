# REMEDIATION PLAN — P162 (2026-12-14, session 334)
## The mypy typing slice — the five views files' `request: Request` annotations (banking/gst/coa/journal/reporting, ~69 normalized classes) + the ratchet re-pinned lower (486 → the measured post-slice count) — the typing-sprint family's first rung

| Item | Value |
|---|---|
| Input | The P161 plan's §6 forward register + the session-333 record (the owner's saved log of the completed P161 sprint at `866cf60a`, pushed and verified) + this session's fresh validation: the P161 register-sweep leaves **both 2026-12-09 audits fully retired** — no H/F/M/L/I row remains open except the deliberate product decisions (the OVR catalogue row; the myTax ADR's next phase — both registered, not bugs). The forward register's one concrete engineering row: **"The remaining mypy shrink (486 → lower; the ratchet allows shrink-only — a candidate for a dedicated typing sprint)"**. The class census measured this session on the tree at `4179111f`: 817 `no-untyped-def` · 328 `no-untyped-call` · 169 `type-arg` · 87 `misc` · 81 `arg-type` · the long tail. The file census: banking/views 21 (17 of them the untyped `request` param family) · gst/views 17 · coa/views 14 · journal/views 12 · reporting/views 9 — and the codebase ALREADY carries the fix convention: `request: Request` (the `members.py` precedent the P155-P158 sprints used, present at `apps/gst/views.py:554+` and `apps/core/views/auth.py` throughout) |
| Base | `4179111f` (the owner's session-333 commit over the pushed-and-verified `866cf60a`) |
| Doctrine | The typing-at-the-source convention (P155-P158's own doctrine): every genuinely-new line is typed when written; a typing slice annotates at the source, NEVER by `# type: ignore` or a per-file override — an annotation that silences is worse than an untyped def. The ratchet's own rule: **the count may shrink, never grow**; a slice re-pins at the measured lower count (the `--update-baseline` AFTER the fix, never before). `skills/` excluded from checking/testing/compilation. NO behavior change anywhere: an annotation is a claim about EXISTING code — the pytest suite is the proof (2931 must pass unchanged) |
| Standing gate at base | pytest **2931** (re-verified this session, the P161 corpus) · vitest **1075/1075** (138 files) · tsc 0 · eslint 0 · ruff 0 (the backend bare gate + the scripts-tree default-profile gate) · mypy ratchet **486 normalized classes** (the §8a-quater basis reproduced exactly: `apps`-scope, `sed 's/:[0-9]*:/:/'`, sort -u) · mobile-nav **17/17 (verdict #124: NO TailwindCSS v4 bug)** · e2e:full 86/86 · rls_smoke 13/13 (the P161 record; re-verified this sprint) |

---

## 0. The slice's honest scope (measured, not estimated)

The five views files carry **~69 of the 486 normalized classes**, and
the dominant family is the untyped `request` parameter (59 defs across
the five files) whose fix is the codebase's OWN established convention
— `def get(self, request: Request, org_id: str) -> Response:` —
already present in the same files' newer views (the P155-P158 rows)
and throughout `apps/core/views/auth.py` and `apps/core/views/members.py`.

**The class-by-class expectation (per file, verified before the plan
is executed):**
- `no-untyped-def` on `request` → gone with the annotation;
- `arg-type` on `org_id: str` passed to UUID-typed services → GONE
  ONLY where the annotation makes the call site honest (the services
  take `UUID`; the views pass the str path param — the P158 precedent:
  annotate the def, and where the str→UUID shape is REAL, the fix is
  the `UUID(org_id)` coercion at the call boundary, never a cast that
  hides it);
- the residual `no-any-return`/`attr-defined` long tail in these
  files → NOT this slice (they need per-site reading; forcing them in
  a mechanical pass is how wrong annotations get written).

## 1. Leg A — apps/banking/views.py (21 normalized classes)

**RED** — the per-file count is the test: `mypy apps/banking/views.py`
normalized ≤ a pinned number (measured after the annotation pass; the
pin goes in `scripts/.mypy_baseline` only at the sprint level). The
RED is the current state: 21 classes, 17 of them the request family.

**GREEN** — annotate all 17 defs `request: Request`; the three
`str`→`UUID` call-boundary coercions at the service calls where the
annotation exposes them (the payment/bank-account services take
`UUID`); the import (`from rest_framework.request import Request`).

## 2. Leg B — apps/gst/views.py (17)

Same shape: 18 untyped-request defs → `request: Request`; the newer
views (P151-P160) already carry it — this leg aligns the file's tail.

## 3. Leg C — apps/coa/views.py (14) + Leg D — apps/journal/views.py (12)

The same mechanical pass per file.

## 4. Leg E — apps/reporting/views.py (9)

The same pass; the smallest file closes the slice.

## 5. The ratchet re-pin

After the five legs: the full `apps` normalized-class count is
re-measured; the shrink is verified by the §8a-quater normalized-class
diff (strip `:line:`, sort -u, comm — the line-shift trap's own
method); `scripts/.mypy_baseline` re-pins at the measured count via
the ratchet's own `--update-baseline` (after the fix, never before);
the skill doc's §8 mypy line carries the new basis with the P162 note
(486 → the measured count; the raw-line basis stays retired).

## 6. Forward (registered, not executed)

1. **The next typing slice** (the services layer —
   `document_service` 13 + `transmission_service` 9 — needs per-site
   reading, not a mechanical pass; a candidate for P163).
2. **The OVR catalogue decision** (the standing product row).
3. **The myTax ADR's next phase** (the standing product row).
4. **The vitest worker-count tune** (the P161 register's standing row
   — only if load-flakes recur).

## 7. The verification matrix (the sprint's standing gate)

pytest **2931 unchanged** (an annotation is not a behavior change —
the suite is the proof; any failure is a WRONG annotation, reverted)
· vitest **1075/1075 unchanged** · tsc 0 · eslint 0 · ruff 0 under
BOTH gates · mypy ratchet **re-pinned at the measured post-slice
count** (the shrink verified by the normalized-class diff) ·
e2e:full **86/86** · rls_smoke 13/13 · the corpus gate 8/8 (the
manifest + badge unchanged — the test corpus did not move; the mypy
count is NOT a badge surface) · mobile-nav 17/17 (verdict #125) ·
translate PASS · env sweep zero drift · the Docker batch gates PASS
(the sprint touches NO Docker file) · the fresh-load honest (NO
schema rung — v1.2.44 HOLDS, the census stays 39/129/34).
