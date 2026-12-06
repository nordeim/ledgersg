The user's continuation message carries the standing P108 task template
(referencing `session_237.md`, `REMEDIATION_PLAN_2026-12-06_P108.md`,
`worklog.md`, `session_238.md`). The prior sessions (237/238) completed the
P108 sprint and pushed it; this session is the wrap-up verification pass on
the exact pushed tree. Let me start with the workspace refresh.
`git fetch` shows the remote one commit ahead (`fe9fa2f8..a660de92`) —
that commit adds only `docs/session_238.md` (184 lines, the session-238 log
pushed at Dec 7 00:52 +0800). Pulling it locally:
The pull fast-forwarded to `a660de92` — local HEAD now equals the remote
`refs/heads/main`, working tree clean except the deliberately-untracked
`apps/backend/logs/` runtime directory. Now the P108 documents:
The plan ([REMEDIATION_PLAN_2026-12-06_P108.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-06_P108.md))
reads complete: items A (the tax-point basis, schema v1.2.16), B (the filing
review gate), C (TX-E Box 5 exclusion), D (de-minimis), E (the RC/exempt
mixing warning), F (the e2e/web batch) — plus the §2 verification gate and
the §3 forward register. `session_238.md` records the sprint's completion:
verification matrix green (1807×2 · 916 · 79/79), screenshots 983–989, the
two-commit push (`ef769168` feat + `fe9fa2f8` docs) verified by the wrapper
itself, operator key shredded. The worklog's head entry is the P108 sprint.
Now the core docs' status surfaces:
README badge: 2802 passing (backend 1807 · web 916 · e2e 79) — the P108
manifest numbers. AGENTS.md and CLAUDE.md both carry the P108 status entries
(the F5 statutory-truth headline). Corpus drift gate first (the P84 pinned
surfaces):
Corpus gate **4/4**. Now the environment — the stack may not survive a
sandbox recycle:
The full stack survived: PG 17.12 (server running, PID from `pg_ctl status`,
socket accepting connections), Redis :6379 (ping True), backend :8000
(health 200, database connected — started 15:18 after the 14:58 P108 code
changes, so it runs the P108 code), web :3000 (the fresh 16:26 dev server
from the session-238 e2e run). No leftover :8001 rls server. The live DB
probes:
`invoicing.document.tax_point_date` present (the v1.2.16 column), **117
policies** across the schemas — the P108 shape exactly. Now the spot
verification of every P108 seam in code (the plan's A/B/C/D/E items):
All seams verified in code: A1 the schema header v1.2.16 + 14
`tax_point_date` occurrences in the DDL (inline + idempotent block);
A2 `document_service.py` L1049–1050 (the approval stamp, only when NULL);
A3 `payment_service.py` L739–749 (the deposit move, SALES-side, never
blocking cash); A4 the Python `calculation_service.py` L232 AND the SQL
twin's three `COALESCE(d.tax_point_date, d.document_date)` occurrences —
the two-truths doctrine on one basis; A5 the serializer read surface with
the `issue_date` fallback; B `return_service.py` L378 (the boxes→REVIEWED
gate, the typed 400 naming the review route); C the TX-E seed + the
P108/C1 idempotent UPDATE at DDL L4404; D/E the serializer's
`net_gst_de_minimis` + `warnings` fields. Now the gates — backend first
(the bare invocation from the backend root, per the Makefile convention):
**1807 passed** (47.60s) — exactly the manifest. Run 2 (the double-run
convention):
**1807 × 2** (47.60s / 47.70s). Now the web side:
**vitest 916/916** (113 files, 150.57s). Now e2e — first the memory check
(session 238's honest recount: the warm next-server at 1GB+ lost two tests
to the kernel OOM killer in the 4GB sandbox):
The warm next-server sat at 586MB (14.1%) — below the documented danger
zone but growing. Applying the documented remedy preemptively: killing the
warm dev server and starting fresh before the run:
Fresh dev server up (307). Running e2e:full:
**e2e:full 79/79** (5.1m) — no SIGKILL, no flake; the runner's teardown
blacklisted the run's refresh token as usual. The recharts width warnings
in the log are the known pre-existing chart-container noise, not failures.
Now the mobile-nav probe (the e2e runner stopped its own web server —
restarting a fresh dev server first):
**PROBE PASS 17/17 — the 47TH consecutive TailwindCSS v4 verdict: NO BUG**
(the 375px drawer walk + the tablet/desktop sticky checks + the v4
space-y trap scan). Now rls_smoke — the :8001 app-role server per the
sandbox skill's documented block:
rls_smoke **13/13** as `ledgersg_app` (register → org → contact → invoice
→ approve → payment receive/allocate → F5 compute, every step 2xx under
RLS). Killing the :8001 server and running the Docker static gates:
Docker static gates **35/35** (p93/p94/p95/p98/p104/p106 — the counts
unchanged, as the P108 plan required: NO table/policy change). Now the
deliverables:
Screenshots 983–989 present (815 files in the folder); the two money shots
pixel-checked (1280×720, 99.6%/99.5% non-white — not blank); `.env.example`
31,431 bytes; the four Docker files present; the API guide at **3.42.0**
with the full P108 addendum (the tax-point contract, the FILING CONTRACT
CHANGE callout for the review gate, `net_gst_de_minimis`, the TX-E note);
both posters and the sandbox skill carry the P108 numbers. Everything
verified — writing this session's log, then the commit + push.

## Final Status Report — P108 Verified on the Pushed Tree

**Session continuity:** the prior session (log:
[session_238.md](/home/z/my-project/ledgersg/docs/session_238.md))
completed the entire P108 sprint and pushed it. This session pulled the
final log commit (`a660de92`) and re-verified every gate live on the
surviving stack (PG 17.12 at v1.2.16, Redis, backend :8000, web :3000) —
no code or document changes were needed; the tree was already complete
and consistent.

**Verification matrix re-run this session — all green:**

| Gate | Result | Matches P108 docs |
|---|---|---|
| Backend pytest (double run) | **1807 passed × 2** (47.60s / 47.70s) | exactly |
| Web vitest | **916/916** (113 files, 150.57s) | exactly |
| Playwright e2e:full | **79/79** (5.1m, zero flakes) | exactly |
| Mobile-nav probe | **17/17 — 47th consecutive verdict: NO TailwindCSS v4 bug** | verdict streak continues |
| rls_smoke (as `ledgersg_app`) | **13/13** | exactly |
| Corpus drift gate | **4/4** (badge 2802) | exactly |
| Docker static gates | **35/35** (counts unchanged — no table/policy change) | exactly |
| DB schema | v1.2.16 — `tax_point_date` probed live, **117 policies** | exactly |
| Backend health | `{"status": "healthy", "database": "connected"}` | — |

**P108 seams re-verified in code** (the plan's items, against the pushed
tree): the approval stamp (`document_service.py`), the deposit move
(`payment_service.py`, SALES-side, never blocking cash), the COALESCE
basis on BOTH F5 implementations (the Python service + the SQL twin
`gst.compute_f5_return`), the serializer read surfaces
(`tax_point_date` with the issue_date fallback, `net_gst_de_minimis`,
`warnings`), the filing review gate (`return_service.py` — boxes require
REVIEWED, the typed 400), and the TX-E seed fix + the idempotent UPDATE
for live hosts (DDL L4404).

**Deliverables confirmed:** screenshots 983–989 (pixel-checked) ·
`.env.example` (zero-drift sweep per the P108 batch) · API guide 3.42.0 ·
DEPLOYMENT §13 ladder through v1.2.16 · both posters + the sandbox skill
at the P108 numbers · the four backend Docker files (compose,
initdb, service script, health check) with the cloud pair.

**Git state:** local HEAD == `origin/main` == `a660de92`; the only
untracked path is the runtime `apps/backend/logs/` (the standing
convention). This session's only artifact is this log, committed to
`main` and pushed via the SSH wrapper.

**Forward register (for a future P109, unchanged from the P108 plan §3):**
M-02 apportionment attribution table + the TX-RE split · the pure
pre-invoice-deposit GST documents · M-08 prescribed periods / F7 / F8 /
IGDS · PINT-SG artefact vendoring + the live AP round-trip · the
broad-except narrowing batch (44 sites) · the date-line sweep · the L-6
hermetic suite.
