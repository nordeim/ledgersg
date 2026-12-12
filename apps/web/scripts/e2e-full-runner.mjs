#!/usr/bin/env node
/**
 * P99/L-04 — the e2e:full runner: the per-run generated credentials.
 *
 * The pre-P99 `test:e2e:full` script ran Playwright bare against the
 * long-lived demo account (`demo@ledgersg.sg` / a committed password in
 * the specs' fallbacks — the 2026-12-05 audit's L-04: "Playwright-only
 * E2E_DEMO_EMAIL/PASSWORD/API_URL trio deserves per-run generated
 * credentials with teardown expiry").
 *
 * This runner:
 *   1. mints a per-run pair (a random email + a random password —
 *      never written anywhere; the pair lives in the child processes'
 *      environment for the run's duration only);
 *   1b. P143 — the forced-reset legs: a DEDICATED second pair + the
 *      breach-corpus mint + the corpus-equipped backend restart (the
 *      P141-registered shape: the shared-pair corpus would flag every
 *      later spec's login — the dedicated pair carries the corpus hit
 *      alone). The corpus carries exactly ONE sha256 line (the
 *      dedicated email — breach_screening_service's own derivation);
 *      the backend re-daemonizes with BREACH_EMAIL_CORPUS_FILE pointed
 *      at it (the env overrides the .env's empty knob — decouple reads
 *      os.environ first) and restores WITHOUT it at teardown. A host
 *      whose backend was not started the daemonized-runserver way
 *      fails SOFT: no forced-reset env is exported and the spec skips
 *      (the green-by-default E2E_API_URL philosophy — a visible skip,
 *      never a crash);
 *   2. bootstraps the canonical demo substrate under that pair (the
 *      idempotent scripts/bootstrap_demo_substrate_session40.sh — a
 *      fresh user + org + CoA + fiscal + tax + documents per run);
 *   3. runs Playwright with the pair exported (the specs read it through
 *      the src/lib/e2e-creds seam — the hardcoded fallback is retired);
 *   4. tears down: logs in, then POSTs auth/logout/ to blacklist the
 *      run's refresh token (the credential material expires with the
 *      run). The per-run user row remains in the dev database —
 *      documented dev-only residue.
 *
 * Exit code: Playwright's own.
 */
import { spawnSync } from "node:child_process";
import { createHash, randomUUID } from "node:crypto";
import * as fs from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const API_URL = process.env.E2E_API_URL || "http://127.0.0.1:8000";

// ── 1. the per-run pair ───────────────────────────────────────────
const stamp = new Date().toISOString().replace(/[-:TZ.]/g, "").slice(0, 14);
const runEmailAddr = `e2e-${stamp}-${randomUUID().slice(0, 8)}@ledgersg.sg`;
const runPassword = `Pw-${randomUUID()}${randomUUID()}`.slice(0, 36);
// A unique UEN per run — the org UEN is unique repo-wide (the ACRA
// local-company form: 9 digits + a letter). The documented default
// 202612345D stays the §9 demo path; the runner's orgs carry their own.
const runUen = `${randomUUID().replace(/\D/g, "").slice(0, 9)}${"ABCDEFGHJKLMNPQRSTUVWXYZ"[Math.floor(Math.random() * 24)]}`;

console.log(`[e2e-full] per-run credentials minted: ${runEmailAddr} (org UEN ${runUen})`);

// ── 1b. the P143 forced-reset legs ─────────────────────────────────
// The dedicated pair + the corpus mint + the corpus-equipped backend
// restart. Everything here is FAIL-SOFT: any leg that cannot run leaves
// E2E_FORCED_RESET_* unexported and the spec skips visibly.
const here = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(here, "../../..");
const RUNSERVER_PATTERN = "manage.py runserver 127.0.0.1:8000";
const BACKEND_LOG = process.env.E2E_BACKEND_LOG ?? "/tmp/backend.log";
const CORPUS_FILE = "/tmp/ledgersg-e2e-breach-corpus.txt";
const forcedResetEmail = `e2e-fr-${stamp}-${randomUUID().slice(0, 8)}@ledgersg.sg`;
const forcedResetPassword = `Pw-${randomUUID()}${randomUUID()}`.slice(0, 36);

async function backendHealthy() {
  try {
    const probe = await fetch(`${API_URL}/api/v1/health/`, {
      signal: AbortSignal.timeout(5_000),
    });
    return probe.ok;
  } catch {
    return false;
  }
}

async function waitForBackend(label) {
  for (let i = 0; i < 30; i++) {
    if (await backendHealthy()) return true;
    await new Promise((r) => setTimeout(r, 2_000));
  }
  console.error(`[e2e-full] ${label}: the backend never answered the health probe after the restart`);
  return false;
}

/** Re-daemonize the backend (the canonical log path — the email-token
 * channel) with extra env injected ahead of the runserver command.
 * Returns true when the restarted backend answers the health probe.
 * The log is truncated before the new daemon starts — the §7a OOM
 * doctrine (a fresh e2e run starts with a fresh backend log). */
function restartBackend(extraEnv, label) {
  const found = spawnSync("pgrep", ["-f", RUNSERVER_PATTERN], { encoding: "utf8" });
  if (found.status !== 0 || !found.stdout.trim()) {
    console.error(`[e2e-full] ${label}: no runserver process matches "${RUNSERVER_PATTERN}" — the corpus legs skip (the spec will skip visibly)`);
    return false;
  }
  spawnSync("pkill", ["-f", RUNSERVER_PATTERN]);
  // the old writer must be reaped before the truncate + the re-bind
  for (let i = 0; i < 10; i++) {
    const still = spawnSync("pgrep", ["-f", RUNSERVER_PATTERN], { encoding: "utf8" });
    if (still.status !== 0 || !still.stdout.trim()) break;
    Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 500);
  }
  try {
    spawnSync("truncate", ["-s", "0", BACKEND_LOG]);
  } catch {
    /* the fresh daemon O_APPENDs regardless */
  }
  const daemonize = path.join(repoRoot, "scripts", "daemonize.py");
  const backendCwd = path.join(repoRoot, "apps", "backend");
  const envPairs = Object.entries(extraEnv).map(([k, v]) => `${k}=${v}`);
  const spawned = spawnSync(
    "python3",
    [daemonize, "backend", BACKEND_LOG, backendCwd, "env", ...envPairs, ".venv/bin/python", "manage.py", "runserver", "127.0.0.1:8000", "--noreload"],
    { stdio: "inherit" }
  );
  if (spawned.status !== 0 && spawned.status !== null) {
    console.error(`[e2e-full] ${label}: the daemonize exited ${spawned.status}`);
    return false;
  }
  return true;
}

let forcedResetArmed = false;
if (await backendHealthy()) {
  // the corpus mint — ONE line: the sha256 of the dedicated email
  // (trimmed/lowercased — breach_screening_service's own derivation)
  const digest = createHash("sha256").update(forcedResetEmail.trim().toLowerCase()).digest("hex");
  spawnSync("node", ["-e", `require('fs').writeFileSync(${JSON.stringify(CORPUS_FILE)}, ${JSON.stringify(digest + "\n")})`]);
  console.log(`[e2e-full] forced-reset pair minted: ${forcedResetEmail} (corpus ${CORPUS_FILE}, 1 line)`);

  // the corpus-equipped restart — the dedicated pair's login screen
  // must hit the corpus (the main pair + the demo pair + every
  // throwaway stay outside it — their logins are unaffected)
  if (restartBackend({ BREACH_EMAIL_CORPUS_FILE: CORPUS_FILE }, "forced-reset restart")) {
    if (await waitForBackend("forced-reset restart")) {
      // the dedicated pair registers AFTER the restart (the register
      // never runs the screen — the spec's FIRST login is where the
      // corpus hit fires, the P141 doctrine's own sequencing)
      const register = await fetch(`${API_URL}/api/v1/auth/register/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: forcedResetEmail,
          password: forcedResetPassword,
          full_name: "E2E Forced Reset Probe",
        }),
      });
      if (register.ok) {
        // P197 (the verified-email gates): the login ceremony is
        // verified-gated — the pair confirms the emailed link BEFORE the
        // spec's corpus-hit login (the token read from the canonical log,
        // the console backend's real delivery record; the tokenFromLog
        // shape the password-reset spec owns). The corpus leg's own
        // sequencing is UNCHANGED (the register never runs the screen;
        // the FIRST login is where the corpus hit fires).
        let verified = false;
        for (let attempt = 0; attempt < 2 && !verified; attempt++) {
          const log = await fs.promises.readFile(BACKEND_LOG, "utf-8").catch(() => "");
          const normalized = log.replace(/=3D/g, "=").replace(/=\r?\n/g, "");
          const tokens = [...normalized.matchAll(/verify-email\?token=([A-Za-z0-9_-]{20,})/g)];
          const token = tokens.length ? tokens[tokens.length - 1][1] : null;
          if (token) {
            const confirm = await fetch(`${API_URL}/api/v1/auth/verify-email/confirm/`, {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ token }),
            });
            verified = confirm.ok;
          }
          if (!verified && attempt === 0) {
            // the always-calm resend (a stale log tail cannot happen here —
            // the register JUST minted — but the retry keeps the step
            // robust against a log-flush race)
            await fetch(`${API_URL}/api/v1/auth/verify-email/`, {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ email: forcedResetEmail }),
            });
          }
        }
        if (verified) {
          forcedResetArmed = true;
          console.log("[e2e-full] forced-reset backend armed (corpus-equipped) + the dedicated pair registered + verified");
        } else {
          console.error("[e2e-full] the forced-reset pair could not verify (no token in the log) — the spec will skip visibly");
        }
      } else {
        console.error(`[e2e-full] forced-reset registration answered ${register.status} — the spec will skip visibly`);
        // restore the plain backend — the pair never materialized
        restartBackend({}, "forced-reset rollback");
        await waitForBackend("forced-reset rollback");
      }
    } else {
      // the restart left the stack down — try the plain restore
      restartBackend({}, "forced-reset rollback");
      await waitForBackend("forced-reset rollback");
    }
  }
} else {
  console.error("[e2e-full] the backend is not answering the health probe — the forced-reset legs skip");
}

const runEnv = {
  ...process.env,
  E2E_API_URL: API_URL,
  E2E_DEMO_EMAIL: runEmailAddr,
  E2E_DEMO_PASSWORD: runPassword,
  E2E_DEMO_UEN: runUen,
  ...(forcedResetArmed
    ? { E2E_FORCED_RESET_EMAIL: forcedResetEmail, E2E_FORCED_RESET_PASSWORD: forcedResetPassword }
    : {}),
};

// ── 2. the substrate under the per-run pair ──────────────────────
const substrate = path.resolve(here, "../../../scripts/bootstrap_demo_substrate_session40.sh");
const seeded = spawnSync("bash", [substrate, API_URL], {
  env: runEnv,
  encoding: "utf8",
  stdio: ["ignore", "pipe", "pipe"],
});
if (seeded.stdout) {
  for (const line of seeded.stdout.split("\n").slice(-3)) {
    if (line.trim()) console.log(`[substrate] ${line}`);
  }
}
if (seeded.status !== 0) {
  console.error(`[e2e-full] substrate bootstrap FAILED (${seeded.status}) — the stack is not runnable:\n${seeded.stderr}`);
  process.exit(seeded.status ?? 1);
}

// ── 3. Playwright under the pair ──────────────────────────────────
// cwd: the app root (one above this script) — Playwright resolves the
// config + testDir from there.
const appRoot = path.resolve(here, "..");
const playwright = spawnSync(
  process.platform === "win32" ? "npx.cmd" : "npx",
  ["playwright", "test", ...process.argv.slice(2)],
  { env: runEnv, stdio: "inherit", cwd: appRoot }
);
const exitCode = playwright.status ?? 1;

// ── 4. teardown — the credential expiry ───────────────────────────
async function teardown() {
  try {
    // P194 (audit 2's H-05): the teardown IS an API client — the
    // explicit header keeps the body pair (the browser envelope drops
    // the refresh secret), and the body-refresh logout channel needs it.
    const login = await fetch(`${API_URL}/api/v1/auth/login/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-LedgerSG-API-Client": "v1",
      },
      body: JSON.stringify({ email: runEmailAddr, password: runPassword }),
    });
    if (!login.ok) {
      console.log(`[e2e-full] teardown: login answered ${login.status} — nothing to blacklist`);
      return;
    }
    const body = await login.json();
    const refresh = body?.tokens?.refresh;
    if (!refresh) {
      console.log("[e2e-full] teardown: no refresh token in the login envelope");
      return;
    }
    const logout = await fetch(`${API_URL}/api/v1/auth/logout/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${body.tokens.access}`,
        "X-LedgerSG-API-Client": "v1",
      },
      body: JSON.stringify({ refresh }),
    });
    console.log(
      `[e2e-full] teardown: refresh token blacklisted via auth/logout/ (${logout.status}) — the run's credential material has expired`
    );
  } catch (err) {
    console.log(`[e2e-full] teardown skipped (the stack is down?): ${err && err.message}`);
  }
}

await teardown();

// ── 5. the P143 teardown restore — the plain backend ───────────────
// The corpus-equipped backend must not outlive the run: the post-run
// probes (mobile-nav, the screenshot captures) and every later
// operator interaction expect the corpus-off dev state. The restore
// re-daemonizes WITHOUT the knob and removes the minted corpus file
// (inert once the knob is gone — the removal is the tidy doctrine).
if (forcedResetArmed) {
  if (restartBackend({}, "forced-reset restore")) {
    if (await waitForBackend("forced-reset restore")) {
      try {
        spawnSync("rm", ["-f", CORPUS_FILE]);
        console.log("[e2e-full] teardown: the plain backend restored (corpus off, the minted corpus file removed)");
      } catch {
        /* the corpus file is inert without the env knob */
      }
    }
  }
}
process.exit(exitCode);
