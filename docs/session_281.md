# Session 281 / P135 — the warning-envelope propagation

Continuing the standing sprint — **session 281 / P135**, executing
the P134 forward register's executable remainder (audit 2's H-03's
envelope legs + audit 2's M-05's UI half + audit 1's I-03 — all three
legs are READ-TIME computed warning surfaces: **NO schema rung**,
v1.2.30 holds, 35 domain objects / 117 policies UNCHANGED; TDD
RED-first). The workspace survived the recycle (all four services up:
PG 5432, Redis 6379, backend :8000 health 200, web :3000); all
baselines were reproduced before any change (pytest 2292 · vitest
945 · tsc 0 · eslint 0/0 · ruff 0 · mypy 683≤823 — the canonical
`scripts/mypy_ratchet.py` invocation; the plain `--exclude
'tests/**'` shape undercounts at 675, the ratchet script is the
authority · env sweep zero drift · mobile-nav 17/17 — the 95th
verdict).

**H-03's envelope legs (audit 2, High residual)** — the F5
FX-fallback disclosure's API half. The prior legs re-verified
standing at the P134 tree: the count on the row + the compute log
(P120), the web F5-panel note (P124), the REVIEWED filing gate +
the from-COMPUTED filing test (P125 — that leg of the audit's fix
list is already closed), the DB-trigger trail. **The remaining gap
(this sprint):** the API envelope's warning semantics — the detail
serializer surfaced the count as a bare int inside the apportionment
block; the audit's "recompute-time hard warning" was a logger-only
line, invisible to any API consumer. RED first (4 failed / 1 design
pin). The GREEN — the ONE-seam edit:
`GSTReturnDetailSerializer.get_warnings` (the P108/E statutory
warnings list) appends the fallback entry when
`legacy_fallback_rows > 0`: the count + the misstatement
consequence + the two remedies (re-stamp and recompute, or pass
the REVIEWED transition before filing). Every consumer of the
serializer rides it — the detail GET, the generate/recompute POST
(the audit's named "recompute-time hard warning"), the file POST,
the review and pay envelopes; quiet at 0 (the P124 design pin);
the FILED fallback-riding return keeps the entry on every later
read (the disclosure persists on the statutory record). + the
filer-runbook note (DEPLOYMENT §12.8 — the count's meaning, the
surfaces census, the two remedies, "never file the bare figure
blind"). +5 tests.

**M-05's UI half (audit 2, Medium)** — the canonical-host pair's
runtime guard. The P127 disclosure re-verified: `api-client.ts`
defaults the API base to `http://localhost:8000` (the canonical
`localhost` form); opening the app at `http://127.0.0.1:3000` puts
the page on a DIFFERENT site (127.0.0.1 ≠ localhost — the port is
irrelevant to SameSite), so the SameSite=Lax refresh cookie drops on
every XHR (the SPA survives on the in-memory token; a cold reload
looks like a session expiry). RED first (the import itself — the
component does not exist). The GREEN: `OriginMismatchWarning` on the
web Shell — an `http://` API base whose hostname differs from the
page's renders the canonical-host guidance banner (both hostnames
named, the cookie consequence, the `http://localhost:3000` remedy).
**The http-guard:** production https shapes NEVER fire (web and API
legitimately live on different hosts there). **The hydration-safe
browser read:** `useSyncExternalStore` (the server snapshot is
`""` — quiet; no effect, no setState) — the React-19 lint caught
the first cut's effect-setState shape ("cascading renders"); the
store pattern is the blessed shape. `API_BASE_URL` exported from
`api-client.ts` (the ONE seam, no second derivation). + the
DEPLOYMENT §9 canonical-host paragraph + the `.env.example` note
(comment-only — the sweep stays zero-drift). +5 vitest tests
(mismatch renders + guidance, matched quiet, https never, the
no-override browser path, unparseable quiet).

**I-03 (audit 1, Informational)** — the tax-invoice issuance-duty
disclosure. The audit's own "did not find an enforcement point"
re-verified at this tree (zero issuance-window surfaces in
`apps/invoicing`); the issuing act pinned (the APPROVED transition —
P100/A18: the legal number lands at approval; `approved_at`
persists the issuance timestamp; both approve surfaces return
`InvoiceDocumentDetailSerializer(document).data`). RED first (5
failed — the serializer has no warnings surface). The GREEN: the
`warnings` SerializerMethodField (mirroring the GST serializer's
P108/E shape — an always-present list of plain strings, empty in
the normal case): an issued document whose `approved_at` lags its
tax point by MORE than 30 days carries the IRAS 30-day
issuance-duty disclosure (the P108 fallback semantics
`tax_point_date or issue_date`; DISCLOSURE ONLY — the duty is
already breached at issuance, blocking approval would not cure it;
the P130/P124 doctrine; pure instance arithmetic, zero extra
queries). Quiet within 30 days; quiet for unissued drafts. **The
cash-discount half registered forward honestly:** no invoice-level
cash-discount field exists in the data model (the schema carries
line-level discount columns only) — the prompt-payment
cash-discount display needs a product decision + a schema rung +
form + PDF surface; not fakeable as an "enforcement point". +5
tests (one stumble: the DRAFT fixture first carried an
INV-prefixed number — the DB CHECK
`chk_document_number_allocation` refused it; the P100/A18
DRAFT-vs-legal number contract honored; and the draft-pin's
`approved_at` genuinely NULL after the helper fix — the predicate
pin now tests the real never-issued shape).

**The Docker-stack review round (the standing ask):** the four
deployment files re-reviewed against the P93–P133 posture — INTACT
(the static gates green — 59 docker-named tests, the p110 pins
14/14 at v1.2.30; nothing in P135's legs touches the stack — no
schema, no config; the live build proof stays forward, no Docker
daemon in this sandbox).

**The verification matrix (all green):** backend **2302 ×2**
(2292 + 10, both runs clean post-docs) · vitest **950/950** (945 +
5) · tsc 0 · eslint 0/0 · ruff 0 tree-wide · mypy ratchet
**683≤823 — ZERO growth** (the touched modules type clean) ·
e2e:full **81/81 ×2 — both first-run clean** (the
`/tmp/backend.log` truncated BEFORE each run, the §7a/§9
discipline; the teardown's refresh-token blacklisted after each) ·
rls_smoke **13/13 as `ledgersg_app`** (the dedicated :8001
app-role instance — the live proof the P134 30s/60s role bounds
never bite the smoke's sub-second queries, standing) · the corpus
gate green (manifest bumped FIRST: backend 2302 / web 950 / badge
**3333**) · the Docker static gates green (59) + the p110 pins
(14/14) · the doc-truth gates green (corpus-drift 8 + the
claims-registry/schema-doc/hermetic/pdpa/sandbox family 37 —
re-run AFTER the doc batch) · the env sweep zero drift (NO new
key; the `.env.example` note is comment-only) · mobile-nav **17/17
— the NINETY-SIXTH consecutive verdict: NO TailwindCSS v4 bug** ·
screenshots **1328–1335 pixel-verified** (the 8 standing surfaces
on the canonical state, content-based waits; the P135 surfaces
render unchanged — the byte-level proof the corpus claims rest on;
the capture script: `scripts/capture-screenshots-session281.js`).

**The docs batch:** the P135 plan
(`docs/REMEDIATION_PLAN_2026-12-08_P135.md` — the §0 ledger
re-validates all three findings finding-by-finding at the P134
tree, the consumer census, the §4 forward register) · the
CHANGELOG entry · the manifest bump + the seven pinned corpus
surfaces (the README badge/intro/suite rows, the CLAUDE Frontend
row, the PAD Test Coverage row, the DEPLOYMENT §7 expected count)
+ the sandbox skill §8 numbers · the AGENTS/CLAUDE heads (CLAUDE
2.132.0) · DEPLOYMENT (the P135 revision preamble + §12.8 the filer
runbook + the §9 canonical-host paragraph) · the API guide 3.69.0
(the P135 addendum with the generate/file and invoice-detail curl
round-trips) · both posters (ds1 + qw4) · the `.env.example`
canonical-host note · this session log · the worklog.

**Registered forward (the P136 register, honestly):** audit 2's
**H-02** — the MFA/TOTP/WebAuthn + step-up + breach-corpus
sprint(s) (the long-term register's head; per the audit's own
roadmap 1–2 sprints; its own dedicated plan — auth is the most
sensitive surface, never a rushed third leg) · the H-01 live half
(the sandbox DELIVERED receipt — needs a daemon/network-equipped
host with live Storecove AP credentials) · the F-05 deeper half
(the read-only-transaction doctrine for the PDF route) · I-03's
cash-discount display half (the product decision + schema rung) ·
the M-05 enforcement deep-half (the alias auto-redirect) · the
live Docker build proof (the no-daemon constraint, standing) · the
IRAS API filing (the long-term register).
