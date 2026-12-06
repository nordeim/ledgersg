// Session-235 screenshot capture — the P107 surfaces.
// The money shot: the Settings Data-breach log card with the P107 s26D
// clock chips (the OVERDUE alert on the lapsed record, the running
// window on the fresh notifiable assessment, the NOTIFIED green chip —
// the sprint's own surface, DOM truths asserted per chip); plus the
// standing set on the demo org (the trial balance, the GST F5 computed,
// the invoices, the dashboard, the banking accounts, the mobile nav —
// the FORTY-FIFTH consecutive TailwindCSS-v4 verdict). Mirrors the
// repo convention: pixel-verified captures (docs/screenshots/976-982).
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const path = require("path");
const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");

// the provisioning contract (scripts/provision_p107_screenshot.py stdout)
const OWNER_EMAIL = process.env.P107_OWNER_EMAIL;
const OWNER_PASSWORD = process.env.P107_OWNER_PASSWORD;
if (!OWNER_EMAIL || !OWNER_PASSWORD) {
  console.error(
    "[capture] missing P107_OWNER_EMAIL/P107_OWNER_PASSWORD — run " +
      "scripts/provision_p107_screenshot.py first"
  );
  process.exit(1);
}

function shot(page, name) {
  return page.screenshot({ path: path.join(OUT, name), fullPage: false }).then(() => {
    const bytes = fs.statSync(path.join(OUT, name)).size;
    if (bytes < 5000) throw new Error(`suspiciously small capture: ${name} (${bytes}B)`);
    console.log(`[capture] ${name} (${(bytes / 1024).toFixed(1)}KB)`);
  });
}

async function login(page, email, password) {
  await page.goto(`${BASE}/login`);
  await page.locator("input[type='email']").fill(email);
  await page.locator("input[type='password']").fill(password);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 20000 });
}

(async () => {
  const browser = await chromium.launch();

  // ── the OWNER session (the P107 throwaway org) ────────────────────
  const page = await browser.newPage();
  await login(page, OWNER_EMAIL, OWNER_PASSWORD);

  // 976 — the Data-breach log card with the s26D clock chips (THE money shot)
  await page.goto(`${BASE}/settings`);
  const breachCard = page.getByRole("heading", { name: /data-breach log/i });
  await breachCard.waitFor({ timeout: 20000 });

  // the DOM truths: the three chip classes render (the red OVERDUE, the
  // running window, the green NOTIFIED) — the P107 derivation's live proof
  const overdueChip = page.getByTestId("breach-clock-overdue");
  await overdueChip.first().waitFor({ timeout: 20000 });
  if (!/OVERDUE — notify PDPC immediately/i.test(await overdueChip.first().innerText())) {
    throw new Error("the OVERDUE chip did not render its alert text");
  }
  const runningChip = page.getByTestId("breach-clock-running");
  await runningChip.first().waitFor({ timeout: 20000 });
  if (!/due in [123] days/i.test(await runningChip.first().innerText())) {
    throw new Error("the running-window chip did not render its day count");
  }
  const notifiedChip = page.getByTestId("breach-clock-notified");
  await notifiedChip.first().waitFor({ timeout: 20000 });
  if (!/PDPC notified/i.test(await notifiedChip.first().innerText())) {
    throw new Error("the NOTIFIED chip did not render its duty-met text");
  }
  await shot(page, "976_breach_clock_chips_session235.png");

  // ── the standing set (the demo org — never mutated) ────────────────
  await page.evaluate(() => localStorage.clear());
  await page.goto(`${BASE}/login`);
  await page.waitForTimeout(500);
  await login(page, "demo@ledgersg.sg", "demo1234pass");

  // 977 — the trial balance (the standing GL-truth surface)
  await page.goto(`${BASE}/reports/trial-balance`);
  await page.getByText(/trial balance/i).first().waitFor({ timeout: 20000 }).catch(() => {});
  await page.waitForTimeout(1200);
  await shot(page, "977_trial_balance_session235.png");

  // 978 — the GST F5 computed (the standing statutory surface)
  await page.goto(`${BASE}/reports/gst-f5`);
  await page.getByText(/GST F5|Box/i).first().waitFor({ timeout: 20000 }).catch(() => {});
  await page.waitForTimeout(1200);
  await shot(page, "978_gst_f5_computed_session235.png");

  // 979 — the invoices list (the standing surface)
  await page.goto(`${BASE}/invoices`);
  await page.getByText(/INV-|draft|approved/i).first().waitFor({ timeout: 20000 }).catch(() => {});
  await shot(page, "979_invoices_session235.png");

  // 980 — the dashboard (the standing surface)
  await page.goto(`${BASE}/dashboard`);
  await page.getByText(/total outstanding|revenue|overdue/i).first()
    .waitFor({ timeout: 15000 }).catch(() => {});
  await shot(page, "980_dashboard_session235.png");

  // 981 — the banking accounts (the standing surface)
  await page.goto(`${BASE}/banking`);
  await page.getByText(/demo operating/i).first().waitFor({ timeout: 15000 });
  await shot(page, "981_banking_accounts_session235.png");

  // 982 — the mobile nav open (the FORTY-FIFTH consecutive verdict)
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE}/dashboard`);
  await page.getByRole("button", { name: /menu|navigation/i }).first().click();
  await page.getByRole("link", { name: /^Invoices$/ }).first().waitFor({ timeout: 15000 });
  await shot(page, "982_mobile_nav_open_session235.png");

  await browser.close();
  console.log("[capture] all 7 surfaces captured + DOM truths asserted");
})().catch((e) => { console.error("[capture] FAILED:", e.message); process.exit(1); });
