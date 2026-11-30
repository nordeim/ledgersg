// P56/FE-M1 live contract verification (the executed-layer proof) — the
// INFO-45-1 closure, eleven sprints after its registration:
//
//   "the cold-reload /auth/me/ 401→refresh→retry console noise — the
//    documented P4/E-1 design" (registered P45, re-observed every
//    session since).
//
// The measured mechanism (api-client.ts + auth-provider.tsx): the access
// token is in-memory ONLY (the zero-JWT-exposure mandate — never
// storage), so a full page reload boots with NO token; the boot's first
// authenticated call (checkSession → GET /auth/me/) fires ANONYMOUS,
// eats a 401, then refreshes through the HttpOnly cookie and retries.
// The user-visible outcome is correct (the session survives —
// session.spec.ts pins it) but every cold reload pays an extra failed
// round trip and a red 401 line in every console — the registered
// noise class.
//
// The P56 fix (fetchWithAuth's pre-refresh): when there is session
// evidence (the session_hint marker cookie) but no in-memory token,
// refresh FIRST — the request then carries a fresh token: no 401, no
// retry, one round trip saved. A failed pre-refresh sets the
// known-dead flag so the subsequent 401 path skips a second refresh
// POST against the known-dead cookie (exactly one attempt per
// dead-session reload — the P4/E-1 no-pointless-refresh principle
// preserved).
//
// Two scenarios:
//
// (S1) the cold-reload silence: a real UI login, then a FULL reload
//      (fresh JS memory, the cookies intact) — assert the session
//      survives (the authenticated shell renders) AND the reload window
//      contains ZERO 401 responses (the noise class closed). On the
//      base tree this FAILS: one 401 on /auth/me/ per cold reload.
//
// (S2) the anonymous-reload guard (the P4/E-1 refinement, live): after
//      a logout (the backend expires BOTH cookies), a reload boots
//      fully anonymous — assert ZERO refresh POSTs fire (no flood:
//      no session evidence, no pre-refresh, no refresh-on-401) and the
//      browser stays on /login. This passes on the base tree too: it is
//      the regression guard that keeps the fix from over-reaching (a
//      pre-refresh that fired without evidence would flood the refresh
//      endpoint's rate limit — the exact P4/E-1 concern).
//
// Usage: node scripts/p56-probe-cold-reload-silence.js
//   (the full stack must be live: backend :8000, web dev :3000)
const path = require("path");
const { chromium } = require(
  path.join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);

const BASE = "http://localhost:3000";
const EMAIL = process.env.E2E_DEMO_EMAIL || "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD || "demo1234pass";

function fail(msg) {
  console.error(`\nPROBE FAIL — ${msg}`);
  process.exit(1);
}

async function uiLogin(page) {
  await page.goto(BASE + "/login", { waitUntil: "networkidle" });
  await page.locator("input[type='email']").fill(EMAIL);
  await page.locator("input[type='password']").fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 20000 });
}

(async () => {
  const browser = await chromium.launch();
  try {
    // ---------- S1: the cold-reload silence --------------------------------
    {
      const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
      const page = await ctx.newPage();
      await uiLogin(page);
      await page.locator("aside").first().waitFor({ timeout: 15000 });

      // The reload window: every 401 response + every request, captured.
      const unauthorized = [];
      const requests = [];
      page.on("response", (r) => {
        if (r.status() === 401) unauthorized.push(r.url());
      });
      page.on("request", (r) => requests.push(`${r.method()} ${r.url()}`));

      // The acceptance event (session.spec's own): a FULL reload.
      await page.reload();

      // The session survives — the authenticated shell renders.
      await page.locator("aside").first().waitFor({ timeout: 20000 });
      await page.getByRole("link", { name: /^Invoices$/ }).waitFor({ timeout: 15000 });

      const noisy401 = unauthorized.filter((u) => !u.includes("/auth/refresh/"));
      const refreshPosts = requests.filter((r) => r.startsWith("POST") && r.includes("/auth/refresh/"));
      console.log(
        `[S1] the cold reload: the session survived · ${requests.length} requests · ` +
        `${refreshPosts.length} refresh POST(s) · ${noisy401.length} noisy 401(s)` +
        (noisy401.length ? ` [${noisy401.join(", ")}]` : "")
      );

      // The P56 contract: ZERO noisy 401s (a legitimate anonymous refresh
      // 401 is allowed — it is not noise; the /auth/me/ 401-on-live-session
      // IS the registered class).
      if (noisy401.length > 0) {
        fail(
          `S1 the cold reload still eats ${noisy401.length} 401(s) on a LIVE session ` +
          `(${noisy401.join(", ")}) — the INFO-45-1 console-noise class is open ` +
          `(the boot fires /auth/me/ anonymous instead of pre-refreshing)`
        );
      }
      await ctx.close();
    }

    // ---------- S2: the anonymous-reload guard (the P4/E-1 refinement) ----
    {
      const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
      const page = await ctx.newPage();
      await uiLogin(page);
      await page.locator("aside").first().waitFor({ timeout: 15000 });

      // Logout: the backend blacklists + expires BOTH cookies.
      await page.getByRole("button", { name: /log\s?out/i }).click();
      await page.waitForURL(/\/login/, { timeout: 15000 });

      const refreshPosts = [];
      page.on("request", (r) => {
        if (r.method() === "POST" && r.url().includes("/auth/refresh/")) refreshPosts.push(r.url());
      });

      // The fully-anonymous reload: no evidence, no pre-refresh, no
      // refresh-on-401 — the guard that keeps the fix from flooding.
      await page.reload();
      await page.waitForURL(/\/login/, { timeout: 20000 });
      await page.locator("input[type='email']").waitFor({ timeout: 15000 });

      console.log(
        `[S2] the anonymous reload: stayed on /login · ${refreshPosts.length} refresh POST(s)`
      );
      if (refreshPosts.length > 0) {
        fail(
          `S2 the anonymous reload fired ${refreshPosts.length} refresh POST(s) with NO session ` +
          `evidence — the P4/E-1 no-pointless-refresh guard is broken (the pre-refresh over-reached)`
        );
      }
      await ctx.close();
    }
  } finally {
    await browser.close();
  }

  console.log(
    "\nPROBE PASS — the cold reload is silent (the INFO-45-1, closed):\n" +
    "             a live session's reload boots through the pre-refresh (the\n" +
    "             session_hint evidence + no in-memory token → refresh FIRST →\n" +
    "             the boot's /auth/me/ carries a fresh token: no 401, no retry,\n" +
    "             one round trip saved), while a fully anonymous reload stays\n" +
    "             refresh-silent (the P4/E-1 guard preserved — no flood)."
  );
  process.exit(0);
})();
