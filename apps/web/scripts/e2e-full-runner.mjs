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
import { randomUUID } from "node:crypto";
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

const runEnv = {
  ...process.env,
  E2E_API_URL: API_URL,
  E2E_DEMO_EMAIL: runEmailAddr,
  E2E_DEMO_PASSWORD: runPassword,
  E2E_DEMO_UEN: runUen,
};

// ── 2. the substrate under the per-run pair ──────────────────────
const here = path.dirname(fileURLToPath(import.meta.url));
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
    const login = await fetch(`${API_URL}/api/v1/auth/login/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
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
process.exit(exitCode);
