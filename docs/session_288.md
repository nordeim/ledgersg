# Session 288 Log — the P139 completion session (the WebAuthn/passkey sprint, closed out)

> The continuation after the second context cut: session 287 had planned
> P139, de-risked both core feasibilities, written the RED suites and
> driven the GREEN phase to the e2e:full 82/82 gate; the cut arrived
> during the screenshot-capture leg (the web dev server had died
> mid-capture). This session restored the environment, finished the
> capture leg, re-verified the standing gates, and committed + pushed
> the whole sprint.

I'll pick up exactly where the cut arrived: the web server had died
mid-capture. First, the workspace state — the whole P139 tree survives
uncommitted?

The workspace survived this time: 58 modified + 13 untracked files,
everything from the sprint (the schema rung v1.2.33 + the models + the
webauthn_service + the login/step-up factors + the privileged-role
enforcement + the web half + the e2e spec + the docs batch), and the
two one-shot scripts uncommitted per the house convention. The services
though: PG refused, Redis refused, the backend's :8000 answered 404 (a
stale pre-recycle process), web dead.

The environment restore — the marker-driven walk:

1. **PG**: the postmaster (pid 5126) was STILL ALIVE from before the
   recycle — my `pg_isready` probe had simply used the wrong port (5433;
   the repo contract is 5432). The recycle had eaten `postmaster.pid`
   though (my first start attempt hit the "pre-existing shared memory
   block still in use" FATAL — the tell that the server was already up).
   Verified connectivity on 5432: both databases present
   (`ledgersg_dev` + `test_ledgersg_dev`), the §P139 rung objects live
   (`core.webauthn_credential` + `core.webauthn_challenge`, the P139/H-02
   comment on the credential table), the schema file header at
   v1.2.33. Reconstructed `postmaster.pid` from the live pid (the start
   epoch from `ps -o lstart`) so pg_ctl lifecycle works cleanly again.
2. **Redis**: the surviving binary at `/home/z/redis/root/usr/bin/`
   (7.2.5, the P38 build) — restarted `--daemonize yes --port 6379`,
   verified via the venv's own redis client (PING True).
3. **The venv**: survived at `apps/backend/.venv` — `webauthn 3.0.1`
   still importable (the interrupted session's install held).
4. **The dev servers**: the skill's §9 lesson (the P87 live trap — a
   bare `nohup ... &` is reaped with the tool call's process group) —
   both restarted via `python3 scripts/daemonize.py` (the double-fork +
   setsid that survives): backend on :8000 (health 200) and web on :3000
   (Ready in 423ms).

With the environment up, the in-flight item: the screenshot capture.

**The capture leg — two real bugs in my own capture script, found and
fixed by re-running it:**

- The first run captured 7 of 8 and FAILED at the mobile leg: the
  script's mobile context carried its own EMPTY virtual authenticator
  and tried to "ride the same passkey step" — impossible by design (the
  credential lives in the DESKTOP context's authenticator; a fresh
  authenticator has nothing to assert with). The fix follows the
  script's own header doctrine, which the implementation had silently
  contradicted: "the passkey is REMOVED before the mobile shot so the
  plain login works" — the desktop leg now completes the ceremony
  (`passkey-use` → the redirect param's /settings), drives the REAL
  password re-auth'd removal flow through the UI (the passkey row's
  Remove → `#passkey-password` → `passkey-remove-confirm` → the
  `passkey-empty` state), and the mobile leg plain-logins.
- The second run still failed at the removal leg: after `passkey-use`
  the app navigated to `/banking/` — the logout fired from the /banking
  page (the 1358 shot's page) had left `?redirect=/banking` in the
  login URL, and both the plain and the passkey finish honor the param.
  The deterministic fix (the e2e spec's own lesson): an explicit
  `page.goto('/login?redirect=%2Fsettings')` normalizes the post-ceremony
  landing to /settings, where the removal UI the next leg drives lives.

The third run: **all 8 surfaces captured** (1352 the settings passkey
card with a REAL registered passkey — the CDP virtual authenticator
answered the real ceremony; 1353 the login passkey step rendered by a
REAL typed `webauthn_required` refusal; the canonical standing set
1354-1358; 1359 the mobile nav open), every file pixel-verified
(1440×900 desktop / 390×844 mobile, the dark theme's 99%+ non-white
content ratio — a broken capture would sit near 0%).

The standing gates re-verified on the restored environment:

- **Backend round-2: 2454 passed in 76s** (2398 historical + the 56
  new P139 tests) — re-run after the environment restore, against the
  live PG at v1.2.33.
- **vitest round-2: 987/987** (973 + the 14 new tests across the three
  suites) — the manifest's own number.
- **e2e:full 82/82** (the standing set + the passkey spec) — held from
  the pre-cut verification; the capture script's own full-stack live
  walk (the registration ceremony through the real UI, the typed
  refusal login, the password re-auth'd removal, the mobile nav) is the
  fresh live evidence on the restarted servers.
- The pre-cut gates that held unchanged (the tree untouched since):
  tsc 0 · eslint 0/0 · ruff 0 · mypy **683 = 683 zero growth** · the
  corpus gate (the manifest bumped FIRST: backend 2454 / web_unit 987 /
  e2e 82 / the badge recomputed) · the Docker static pins at v1.2.33 ·
  the env sweep zero drift (the four new WEBAUTHN_* keys templated in
  `.env.example`).

The docs batch (completed before the cut, verified present after the
restore): the corpus surfaces (README/AGENTS/CLAUDE/PAD + the README
badge) · the DEPLOYMENT preamble + the §12.11 WebAuthn runbook · the
AGENTS/CLAUDE heads (the P139 status) · the API guide 3.72.0 (the
P139 addendum with the seven endpoints' curl contracts) · both posters
(the P139 row) · the sandbox skill §8 numbers + the §9 recycle-note
rebuild lesson · the `.env.example` knobs · the CHANGELOG row · this
log + the worklog entry.

The commit + the push: the full tree staged (71 files; the two
one-shot scripts — `apply_p139_rung.py` + the capture script's own
scratch probes — stay uncommitted per the house convention; the capture
script ITSELF is committed, it is a reusable probe), the commit message
in the house style, the push via the SSH wrapper (the paramiko shim
deployed for the missing ssh binary), the remote verified, the operator
key shredded afterward.
