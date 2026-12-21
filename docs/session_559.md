Starting the next wave (P276/session 557). First, refreshing the workspace and centering on the handoff state:
The owner pushed `session_557.md` + re-uploaded the status summary to `docs/`. Merging and reading the new brief:
session_557.md is my P275 session's log (re-uploaded by the owner). Reading its tail + checking the environment:
Environment fully intact (PG v1.2.91, Redis, venv). Setting up P276 — baselines + scoping from the P275 register:
The LSG27-M04 ask is clear (LATE_SUBMITTED + TIMING_UNKNOWN). Checking the mixed/UNKNOWN classification ask:
The mixed-classification family needs a stored-vocabulary rung (stays REGISTERED — a tax-owner ruling). Now R8's app-role lane ask:
The app-role lane ask is clear. Checking the existing ledgersg_app test idiom:
The two-connection convention is the lane's idiom. Now the coverage dialog shape for Wave A:
Quick progress note: the P275 state is intact (v1.2.91, all gates green, pushed at `1ca4a995` + the owner's session_557 upload merged). The baselines are running in the background, and I've scoped P276 from the P275 register + the reports' asks:

- **Wave A** — the evidence-endpoint **web affordance** (P275's register item #3: the coverage dialog gains an "add evidence" action on DECLARED rows)
- **Wave B** — the **timeliness dimensions** (report 7's LSG27-M04: `LATE_SUBMITTED` + `TIMING_UNKNOWN` — the five-state evidence model's read-side completion)
- **Wave C** — the **app-role pytest lane** (report 8's role-disparity finding: the superuser-only test lane vs the `ledgersg_app` RLS-subject deployment)

Writing the plan now:
Now Wave A — reading the dialog's row rendering + existing test patterns:
I have the full idiom chain. Writing the Wave A RED module first (matching the existing dialog test's mock pattern):
Now writing the Wave A RED module:
Checking the ApiError constructor + running the RED:
RED confirmed (5/5). Fixing the ApiError arg order + implementing GREEN:
Now the GREEN implementation — endpoint member, hook, and the dialog affordance:
Now the dialog's affordance cell:
Fixing a stray invalid prop I introduced:
**Wave A GREEN (5/5).** Now Wave B — the backend timeliness RED module:
The declaration parse demands tz-aware datetimes — fixing the fixtures:
RED confirmed. Fixing b6's edge (the UTC datetimes carry the SGT-midnight seam, not SGT ones), then implementing GREEN:
The DECLARED state requires `submitted_at` — my fixtures omitted it. Fixing b4/b5:
The helper hardcodes a March date. Deriving it from the return's window:
**Wave B backend GREEN (6/6).** Now the web vocabulary (B3):
Adding the two vocabulary members + the chip test:
**Wave B complete (6/6 backend + chips green).** Now Wave C — the app-role lane. Reading the two-connection idiom:
Writing the app-role lane. Checking the table names for the fence matrix first:
Writing the app-role lane module with the verified tables:
Checking the fixtures I assumed (second org, contact, q1):
The fixtures don't exist — seeding inline instead:
The org CHECK demands the GST triple. Fixing org_b:
Quick update: Waves A and B are green; Wave C (the app-role lane) has 3 fixture issues I'm working through — the contact policy isn't inline, it's a generic loop. Finding it:
The rows live in an uncommitted Django transaction — the raw connection can't see them. Checking P177's mark:
The house idiom is `django_db(transaction=True)`. Fixing all three issues:
The house precedent: the module owns its cleanup. Adopting it + clearing the stale rows:
Applying the cleanup idiom + clearing the stale committed rows:
Both trivial — c2 needs the seed fixture; c6 needs `full_name`:
A stray comma broke the script — redoing:
The INSERT actually succeeded — registration needs it. Checking the real §15 grants to pin true boundaries:
**Wave C GREEN (9/9).** Cleaning up the lint (S608 is a hardcoded matrix — the noqa idiom):
15/15 green — cleaning the lint (import order + noqa placement):
TC001 is correct — those models are annotation-only in my module. Moving them under TYPE_CHECKING:
All P276 modules green (31/31) + ruff clean. Progress update — **all three waves are GREEN**:

- **Wave A** — the evidence affordance: endpoint member + hook + the dialog's inline "Add evidence" disclosure (6/6 vitest rows)
- **Wave B** — the timeliness dimensions: `LATE_SUBMITTED`/`TIMING_UNKNOWN` derived on the civil-date basis (6/6 backend rows + the amber/slate chips)
- **Wave C** — the app-role lane: the pre-auth RLS fence matrix as `ledgersg_app` (9/9 rows: the RLS-subject proof, the cross-tenant sweep, the tenant window, the grant boundaries — including the corrected finding that the app_user INSERT is legal by design while the audit trail is append-only)

Now the full gates:
The baseline's 151 errors were my half-written modules mid-edit (the final run now in flight is the truth). While it runs, the corpus re-pin:
While the gates run, the API guide addendum + session docs:
The tsc invocation grabbed a wrong package — re-running properly from apps/web:
tsc + eslint clean. The mypy ratchet grew by 5 — finding them:
All static gates hold (ruff 0, mypy 3428, tsc 0, eslint 0). Checking the final suite + re-verifying the lane:
The modules hold. Waiting for the final suites to complete:
vitest shows 18 failures in one file — my dialog changes broke an existing test module. Diagnosing:
The old test's module mock lacks the new hook. Patching it:
The old module is green (21/21). Full vitest re-run + pytest check:
vitest is fully green (1372/1372). One pytest ERROR to diagnose — checking:
The lane's cleanup isn't holding. Inspecting the DB for leftovers:
The lane alone is clean. Finding the real culprit in the run order:
Bisecting — my timeliness module + the uen_gate together:
The bisect collected nothing — a collection error. Looking:
Wrong path in my bisect — the module lives in tests/peppol. Redoing:
All adjacent pairs pass. Enumerating all transaction=True modules (the committed-world suspects):
Tightly clustered around the peppol transmission tail. Reproducing with the gst family first:
gst is clean. Running the earlier families + the uen_gate:
Running the full peppol family to reproduce the cluster:
The failures are the P263/P249 status tests — my Wave B vocabulary change altered their reads. Inspecting:
Both are the in-step re-aim class (evidence-without-timestamp now reads TIMING_UNKNOWN). Re-aiming:
The real gap: the build never stamps `submitted_at` from the transmission — every source row would read TIMING_UNKNOWN. Fixing the build (the honest completion):
The ad-hoc runner was wrong. Debugging via a temp pytest module instead:
Simplest: temporarily print inside r1b itself:
`submitted_at` reads NOW, not the transmission time — checking the model's field:
`auto_now_add` means the log stamps "now" — the row honestly reads LATE in the fixture's own terms. Re-aiming the test to backdate the transmission (preserving its P249 intent):
**The peppol family is fully green (231/231)** — and the earlier uen_gate errors were concurrency artifacts of my own bisect runs sharing the test DB mid-run (they pass standalone and in-family). The real fixes this pass: the P263/r1b in-step re-aims + the build's genuine `submitted_at` stamp completion.

Running the clean full suite (no concurrent DB access this time):
4717 collected ✓ but 11 failures — listing them:
All 11 are corpus stragglers — my sweep missed count forms. Getting each assertion:
Found a real arithmetic slip — the badge is **6175** (4717+1372+86), not 6575. Fixing everywhere + the remaining 1366/4702 forms + the ruff error:
The sweep touched mypy cache files — reverting those + fixing the Generator block properly:
Now the remaining count stragglers:
All corpus gates green. The final confirmation + e2e + screenshots — starting the servers and both runs:
**e2e: 86/86 — the 41st consecutive mobile-nav proof!** Waiting for the final pytest:
**4717/4717 GREEN — the full suite confirms.** Capturing the screenshots + fixing the badge in the session docs:
All 5 screenshots valid. Finalizing the session docs (badge correction + measured gates):
Final sweep + commit:
Committed. Writing the key + pushing via the SSH shim:
## P276 Complete — pushed to `main` on GitHub (`d8ed1ce5..3da957b2`)

Continuing from session 557's handoff: the re-audit verified every P275 remediation holds and found no new findings beyond the register — so this wave, **P276, "the evidence lifecycle's completion"** (the plan: [docs/REMEDIATION_PLAN_2026-12-20_P276.md](/home/z/my-project/ledgersg/docs/REMEDIATION_PLAN_2026-12-20_P276.md)), took the register's three actionable rows:

### The waves (TDD, RED-first; 15 backend + 6 web rows)
- **Wave A — the evidence web affordance**: the coverage dialog's DECLARED rows gain the inline **Add evidence** disclosure (absent on SUBMITTED rows — the one-shot doctrine's UI arm — and on EXCLUDED rows; typed refusals render inline), plus the api-client member + `useSubmitCoverageEvidence` hook
- **Wave B — the timeliness dimensions** (report 7's LSG27-M04: "late evidence is indistinguishable from timely submission"): the position read gains **`LATE_SUBMITTED`** (the civil-date past-deadline split) + **`TIMING_UNKNOWN`** (the honest no-timestamp member) — a disclosure vocabulary that never gates the filing flow; the build now stamps `submitted_at` from the DELIVERED transmission (the source rows' timeliness basis); the dialog's chip map gains the amber/slate members
- **Wave C — the app-role pytest lane** (report 8's role-disparity finding): the two-connection convention sweeping the pre-auth RLS fence matrix + the §15 grant boundaries as `ledgersg_app`, with the module-owned committed-world cleanup (the P179 idiom). Honest correction found along the way: the app_user INSERT is legal (registration needs it) — the real boundary is the append-only audit trail

### Measured gates (all green)
pytest **4717/4717** (0 failed, 0 skipped) · vitest **1372/1372** (166 files) · tsc 0 · eslint 0/0 · ruff 0 · mypy holds **3428** · **e2e:full 86/86 (7.5m) — the 41st consecutive mobile-nav no-Tailwind-v4-bug proof** · schema holds **v1.2.91** · census 48/157 · badge **6175**

The first full run surfaced 11 stragglers — all fixed and re-verified: the P263/P249 in-step re-aims under the new vocabulary, the build's `submitted_at` stamp completion, an import-discipline fix, and one badge arithmetic slip (my 6575 was wrong; recomputed and re-pinned everywhere to 6175).

### Corpus & docs
CHANGELOG 3.100.9, AGENTS/CLAUDE/README/PAD/poster, both sandbox SKILLs, hostinger SKILL, docker runner + z-summary P276 row, DEPLOYMENT, **API guide P276 Addendum**, [session_558.md](/home/z/my-project/ledgersg/docs/session_558.md) + [completion report](/home/z/my-project/ledgersg/docs/P276_session558_completion_report.md), worklog entry, and 5 screenshots ([login](/home/z/my-project/ledgersg/docs/screenshots/p276-login.png), dashboard, reports, mobile-dashboard, mobile-nav-open).

**Still REGISTERED** (next wave candidates): the app-role lane's broader family sweep, the cohort/transaction-date ruling (a tax-owner decision), the stored mixed-supply classification, the adjustment-posting workflow, retention/cascade, and your z-mirror rebuild (a fresh initdb lands v1.2.91 directly — no feedback received yet).
