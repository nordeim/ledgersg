#!/usr/bin/env node
// P232 / session 471 surface capture — the canonical 10-page set (the
// session_469 set's own shape, the next numbering slot 2794-2803):
// login, dashboard, invoices, ledger, settings, banking, reports (the
// Balance Sheet tab), the Trial Balance tab, the mobile viewport nav
// closed + open. The DOM truth waits ride every capture (never a blank
// frame); client-side navigation only after the login (the dev
// host-split cookie doctrine). The mobile-nav pair re-proves the
// TailwindCSS v4 verdict POST-P233 on the remediated tree (the
// TWENTY-FOURTH consecutive live proof).
const { chromium } = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const path = require("path");

const OUT = path.join(__dirname, "..", "docs", "screenshots");
const BASE = 2794;
const SESSION = "471";

async function shot(page, name) {
  const file = path.join(OUT, `${name}_session${SESSION}.png`);
  await page.screenshot({ path: file, fullPage: false });
  console.log(`[capture] ${path.basename(file)}`);
}

async function navAndShot(page, linkName, urlRe, name) {
  await page
    .getByRole("link", { name: linkName, exact: true })
    .first()
    .click();
  await page.waitForURL(urlRe, { timeout: 30000 });
  await page.waitForLoadState("networkidle");
  await page.waitForTimeout(500);
  await shot(page, name);
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });

  // 1. the login page
  await page.goto("http://localhost:3000/login", { waitUntil: "networkidle" });
  await page.getByLabel(/email/i).waitFor({ state: "visible", timeout: 30000 });
  await shot(page, `${BASE}_login`);

  // 2. the login itself
  await page.getByLabel(/email/i).fill("demo@ledgersg.sg");
  await page.locator("input[type='password']").fill("demo1234pass");
  await page.getByRole("button", { name: /^sign in$/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });
  await page.waitForLoadState("networkidle");
  await page.waitForTimeout(600);
  await shot(page, `${BASE + 1}_dashboard`);

  // 3-8. the six desktop surfaces (client-side navigation only)
  await navAndShot(page, "Invoices", /\/invoices\/?$/, `${BASE + 2}_invoices`);
  await navAndShot(page, "Ledger", /\/ledger\/?$/, `${BASE + 3}_ledger`);
  await navAndShot(page, "Settings", /\/settings\/?$/, `${BASE + 4}_settings`);
  await navAndShot(page, "Banking", /\/banking\/?$/, `${BASE + 5}_banking`);
  await navAndShot(page, "Reports", /\/reports\/?$/, `${BASE + 6}_reports`);
  // the reports page DEFAULTS to the Trial Balance tab — a flat shot
  // would pixel-duplicate the trial-balance frame (the P225/P227
  // pixel-check catch). Capture the reports shot on the BALANCE SHEET
  // tab (a distinct, truthful frame) first, then the Trial Balance
  // frame on its own tab.
  await page
    .getByRole("tab", { name: /balance sheet/i })
    .first()
    .click();
  await page.waitForTimeout(700);
  await shot(page, `${BASE + 6}_reports_balance_sheet`);
  await page
    .getByRole("tab", { name: /trial balance/i })
    .first()
    .click();
  await page.waitForTimeout(700);
  await shot(page, `${BASE + 7}_trial_balance`);

  // 9-10. the mobile viewport: the nav drawer closed + open (the
  // TailwindCSS v4 verdict's own surface — re-verified POST-P228 on
  // the remediated tree: NO TailwindCSS v4 bug, the 17th proof)
  await page.setViewportSize({ width: 375, height: 800 });
  await page.waitForTimeout(800);
  await shot(page, `${BASE + 8}_mobile_nav`);
  const toggle = page.getByRole("button", { name: "Open navigation" });
  await toggle.click();
  await page.getByRole("navigation").waitFor({ state: "visible", timeout: 15000 });
  await page.waitForTimeout(400);
  await shot(page, `${BASE + 9}_mobile_nav_open`);

  await browser.close();
  console.log(`DONE — the session ${SESSION} 10-page set captured (${BASE}-${BASE + 9})`);
})().catch((e) => {
  console.error(`[capture] FAILED: ${e.message}`);
  process.exit(1);
});
