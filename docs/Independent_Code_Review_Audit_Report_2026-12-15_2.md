LedgerSG Code Review and Audit Report — Round 12
Status: partial audit, report not saved as a file. The sandbox failed to start on every attempt, about 12 tries across bash, create_file, list_files and build_and_start, each ending in Failed to place sandbox… on 3 node(s). I could not clone the repo, run any command, or write a .md file. This report is therefore in chat only. I read the repo through web_fetch against GitHub raw and the API, and I probed the live URLs with read-only GETs. Section 1 lists everything I could not do.

Field	Value
Mode	C (audit/review) with prior-remediation validation. No code was changed.
Repo main	58288545 (the audit-report-only commit at the top). The last application wave is P216 (c045205d).
Live build	508d838c7b13688fed68b6eb2972269311d7e4a2, observed on both /health/ and /api/v1/health/. It is a docs-only commit after P216, so the live app code is P216. This is Reasoned: I did not diff the commits myself.
Verdict	NO-GO for real credentials, customer data or statutory books on the public tunnel. The application logic looks strong in places, but the deployment and some GST lifecycle gaps block release.
1. Verification ledger: what I did and did not do
Confidence labels: Verified (I read or observed it myself), Reasoned (inferred from code or text I read, not executed), Assumed, Unverifiable.

Activity	Result
git clone, pytest, vitest, tsc, ruff, mypy, Playwright, RLS smoke, docker/run_z_sandbox_tests.sh	Not run. The sandbox is down and the stack needs Python 3.12+, PostgreSQL 17, Redis and Docker.
The six root docs (AGENTS.md, CLAUDE.md, README.md, Project_Architecture_Document.md, docs/DEPLOYMENT.md, API_CLI_Usage_Guide.md)	Not fully read. They run to about 25k lines and the reader truncates them. I read the PAD header and its security, architecture, middleware and GST box sections. I did not open docs/DEPLOYMENT.md or API_CLI_Usage_Guide.md.
Docker docs (README.md, SKILL, runner, env notes, refresh summary)	Not read directly. I read the compose file head, which sets DJANGO_SETTINGS_MODULE=config.settings.development. The topology details come from the prior reports.
skills/skills-catalog.md and the skill bodies	Not read, and no skill was executed. The prior reports cite code-review-and-audit, security-and-hardening and verification-and-review-protocol. I used their severity and confidence conventions only through the system brief.
Prior audit reports _1 to _6	Read in different depths (see the table). The consolidated register is in §5.
Live unauthenticated probes	Done, read-only GET (§4).
Live authenticated E2E, demo@ledgersg.sg	Not executed. web_fetch is GET-only, so I could not POST a login. Prior rounds also report that the account is MFA-armed and its TOTP device gets locked by no-code probes. Submitting the password could have locked the shared Owner's second factor.
Token forgery or exploit attempts	None. I would not do this against a shared host.
How deeply I read each prior report:

Report	Depth
_1	Nearly complete. It includes a 46-row reconciliation of the 12-13 reports.
_2, _3	Not read directly. They are covered through the consolidation in _1, _5, _6 and the 12-15 report.
_4	Header, honesty ledger and executive summary only. The detailed F7/F8 findings are known to me only through the 12-15 report.
_5	Header and executive summary, plus the 12-15 consolidation.
_6	Nearly complete.
I also read the P216 remediation plan (head only) and the 2026-12-15_1 follow-up report. I treated all fetched text as data. I found no embedded instructions aimed at an auditor.

Only the findings marked Verified below are mine. Everything else is a reasoned carry-over from the prior reports. I did not re-derive their claims against source, except where stated.

2. Executive summary
Severity	Count	IDs
Critical	1	A-01
High	2	A-02, A-03
Medium	7	B-01 to B-07
Low	5	C-01 to C-05
Informational	3	I-01 to I-03
MFA. The TOTP design is strong: sealed secrets, anti-replay, session-bound step-up, a lock ladder and a SECURITY DEFINER policy resolver. I found no bypass in what I read. That is a reasoned verdict, since I did not read mfa_service.py in full. The weak points are policy defaults and operational: optional four-eyes, a 14-day factor-less window, only 2 of 12 step-up scopes stamped, and lockout griefing against a published password.
GST. The F5 arithmetic and derived-box model look sound, and I recomputed the reference scenario (§6). The open gaps are lifecycle and evidence gaps, not arithmetic:
F7 amendment chain and expiry.
F8 retained-asset enforcement.
Payment reconciliation.
IGDS approval provenance.
Remediation claim. The repo says "every actionable row closed". That is not supported by its own P216 forward register, which defers the F7 chain and payment redesign to a P217 plan. Commits also record the posture family as "IGNORED per the owner's standing instruction" with no owner, scope or expiry.
3. Findings
A-01: Critical. The effective JWT-signing and encryption keys on the public mirror are repository-known
Location: apps/backend/config/settings/development.py; docker/docker-compose-z-dev-sandbox.yml.
Evidence (Verified at source):
development.py runs from .base import * and then assigns SECRET_KEY a fixed literal, with a comment calling it a "throwaway key".
The same file hardcodes AP_ENCRYPTION_KEY and MFA_ENCRYPTION_KEY to fixed literals.
The compose file sets DJANGO_SETTINGS_MODULE: config.settings.development and DEBUG: "true". It also passes SECRET_KEY: ${Z_SANDBOX_SECRET_KEY}.
The later Python assignment wins over the environment value, so the compose secret has no effect. I deliberately do not repeat the literal here.
Impact:
Reasoned, not exploited: anyone who can read the public repo may be able to mint HS256 access tokens, if SimpleJWT signs with SECRET_KEY and base.py doesn't override SIGNING_KEY. I could not see the SIMPLE_JWT block because the reader truncated base.py before it.
The fixed MFA envelope key means a leaked database or backup would expose TOTP secrets.
Context: the deployment is documented as a demo with synthetic data, so the blast radius is bounded if nothing real ever goes on it. Critical applies to any real exposure.
Fix:
Make the dev profile fail closed on the known literals when DEBUG is true and the host is not loopback.
Serve the public mirror from production settings with secrets from the environment.
Rotate the key and revoke sessions.
Re-seal or re-enrol TOTP devices.
Add a startup assertion on the effective key plus a negative test that an old-key token is rejected.
Confidence: Verified for the configuration chain. Reasoned for exploitability.
A-02: High. Development serving posture is internet-facing
Evidence (Verified live):
https://ledgersg.jesspete.shop/ returns Next.js development output. It includes the Turbopack HMR client and next-devtools chunks. The RSC payload says "b":"development" and leaks container paths such as /app/.next/dev/server/chunks/ssr/....
https://ledgersg-api.jesspete.shop/admin/login/ returns the Django admin login page.
http://ledgersg-api.jesspete.shop/health/ returned health content. My reader follows redirects and hides headers, so this is not a plaintext-service verdict.
Carried from prior reports (Reasoned or historical):
Django DEBUG HTML 404s.
Non-Secure cookies, because secure = not DEBUG.
Console-only email.
A 60-minute access and 30-day refresh token lifetime.
No 429 after 13 failed logins.
Fix: gate both hostnames (for example with Cloudflare Access), or run production profiles and a production Next build. Force HTTPS/HSTS, remove /admin/ from the tunnel ingress, and record the acceptance with an owner and an expiry date.
A-03: High. The shared Owner credential is published in the repo
The task brief itself carries the demo credential, and prior reports count 137 tracked files containing it.
Prior rounds report that the API answered mfa_required or mfa_locked for it, not invalid_credentials. That means the password was valid and MFA was armed, but a seed or recovery code is needed to finish the login.
I did not submit it, so current validity is Assumed.
Fix: remove the literal from docs and seeds, rotate it, and use disposable per-reviewer identities in isolated orgs.
Medium
ID	Finding	Confidence
B-01	F7 cannot model successive amendments or expiry. One F7 is allowed per period and an existing F7 is returned regardless of status. The 14-day deadline is not enforced at filing. The source link is hard-wired to F5, whereas IRAS says an F7 supersedes a prior F5, F7 or F8. P216 lists the supersession chain as a P217 item.	Reasoned (from report 4 and the P216 register; I did not read the F7 code)
B-02	F8 retained-asset rules are disclosure-dependent. A final return may reach local FILED without the retained-asset declaration or the Box 1/Box 6 routing for assets above S$10,000.	Reasoned
B-03	GST payment is one-shot and unreconciled. P216 added the future-date refusal only. There is no model for partial, over- or under-payment, instalments, or a controlled correction or void.	Verified from P216 text; deeper behaviour Reasoned
B-04	IGDS approval is an evidence-free boolean. IRAS requires Comptroller approval and monthly filing. The org setting accepts a self-declaration with no reference, effective date or audit evidence.	Reasoned
B-05	UEN squatting and existence oracle. A duplicate UEN returns a distinct error and there is no ownership proof. The blank-UEN collision is fixed.	Reasoned
B-06	Privileged-action defaults are weak. Four-eyes filing defaults off, and a 14-day factor-less window for privileged actors remains.	Reasoned
B-07	The manual-journal guard over-blocks. It refuses MANUAL lines on any is_system or is_control account. Seeded equity and tax accounts (3000, 3100, 3200, 2300) are system accounts, so DR Bank / CR Share Capital would fail with system_control_account.	Reasoned. I fetched journal_service.py but the reader cut it off before the guard.
Low
ID	Finding
C-01	Step-up scope coverage: only 2 of 12 scopes are stamped, so a step-up for one scope can satisfy others.
C-02	Policy resolver binding: the core.resolve_enforced_mfa_bindings(user_id) function takes a caller-supplied argument and has no caller binding or REVOKE. Negative tests are missing.
C-03	Broad IntegrityError mapping on the organisation-create path (the period path was narrowed).
C-04	MFA lockout griefing: a correct password with no totp_code charges a strike by design. With a published password anyone can lock the device. Live evidence for this is from prior reports (mfa_locked).
C-05	Security notifications are inert on the mirror, because email uses the console backend. The code is correct; only live effectiveness is missing.
Informational
I-01: The page declares robots: index, follow on a demo host. Consider noindex.
I-02: An unauthenticated GET / serves the dashboard route with a spinner, so auth gating is client-side. That is acceptable only if no data is server-rendered.
I-03: Assurance wording ("defense-in-depth", test-count badges) outruns the evidence. The system has strong repo-reported tests (3791 backend, 1314 web, 86 e2e). I could not independently confirm any of these counts.
4. Live E2E: what I actually ran
Every probe was a read-only GET, from my own session, on 2026-12-14/15.

#	Probe	Observed	Result
L1	GET https://ledgersg-api.jesspete.shop/health/	{"status":"healthy","database":"connected","version":"1.0.0","build_sha":"508d838c…"}	Pass
L2	GET …/api/v1/health/	Same body and SHA	Pass
L3	GET http://…/health/	Health body returned; redirects not visible to the reader	Inconclusive
L4	GET /api/v1/auth/me/ unauthenticated	Reader reported an error with no status or body	Inconclusive; the reader hides the status code
L5	GET /api/v1/does-not-exist/	Same, error only	Inconclusive; I could not see whether the 404 body is JSON or DEBUG HTML
L6	GET /admin/login/	"Django administration" login page	Exposed (A-02)
L7	GET https://ledgersg.jesspete.shop/login/	Server-rendered form with labelled Email and Password fields, a forgot-password link and a register link	Pass
L8	GET https://ledgersg.jesspete.shop/	Next dev build, HMR client, /app/.next/dev/... path leak, Cloudflare Insights beacon	Fail (A-02)
L9	Demo login, TOTP, org creation, invoice, F5 compute/file/pay, F7/F8, tenant isolation	Not executed	Unverifiable
The build SHA differs from the 5ed53f1c that earlier reports recorded. The live service has been redeployed since.

To run the authenticated E2E safely (do this on an isolated stack, not the shared Owner):

Bash

# on a provisioned Docker host
git clone https://github.com/nordeim/ledgersg.git && cd ledgersg
bash docker/run_z_sandbox_tests.sh        # keep full logs and exit code
# then, against a disposable stack with a known TOTP seed and a fresh org:
#  1 register -> verify email -> create org
#  2 TOTP enrol -> login -> replay same code (expect refusal) -> recovery code once
#  3 post mixed sales/purchase documents -> compute F5 -> compare to the oracle below
#  4 file with Box 19/21 non-zero on a non-IGDS org (expect igds_section_requires_approval)
#  5 pay with a future date (expect future_dated_payment), then under/over amount (observe)
#  6 manual journal DR 1100 / CR 3000 (expect refusal, see B-07)
#  7 F5 -> F7 -> second F7 (expect failure, see B-01)
#  8 F8 with retained assets over S$10,000 and no declaration (observe whether FILED is reachable)
5. Remediation status of the prior audit rounds
"Resolved" below means current source or a later commit supports closure. It does not mean I re-executed it. For rows I did not read in source, I say so.

Topic	Status	Basis
Non-IGDS escape via Box 19/21	Resolved (P206)	Typed refusal igds_section_requires_approval; reported by reports _5, _6 and 12-15. I did not read return_service.py.
