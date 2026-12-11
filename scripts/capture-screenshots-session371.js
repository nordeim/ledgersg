#!/usr/bin/env node
// P180 / session 371 sprint surface capture — the canonical 9-page set
// (the session_367 set's own shape, the next numbering slot): login,
// dashboard, reports, invoices, banking, ledger, settings, the mobile
// viewport nav closed + open. The DOM truth waits ride every capture
// (never a blank frame); client-side navigation only after the login
// (the dev host-split cookie doctrine).
const { chromium } = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const path = require("path");

const OUT = path.join(__dirname, "..", "docs", "screenshots");
const BASE = 2035;
const SESSION = "371";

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

  // 1. the login page (the P180 surfaces' own entry — the passkey-bypass
  // repair, the GUC scope fix and the enrolment-URL repair all live
  // behind this door)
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

  // 3-7. the five desktop surfaces (client-side navigation only)
  await navAndShot(page, "Reports", /\/reports\/?$/, `${BASE + 2}_reports`);
  await navAndShot(page, "Invoices", /\/invoices\/?$/, `${BASE + 3}_invoices`);
  await navAndShot(page, "Banking", /\/banking\/?$/, `${BASE + 4}_banking`);
  await navAndShot(page, "Ledger", /\/ledger\/?$/, `${BASE + 5}_ledger`);
  await navAndShot(page, "Settings", /\/settings\/?$/, `${BASE + 6}_settings`);

  // 8-9. the mobile viewport: the nav drawer closed + open (the
  // TailwindCSS v4 verdict's own surface — verdict #152, re-verified
  // POST-change this session on the remediated tree: NO TailwindCSS
  // v4 bug)
  await page.setViewportSize({ width: 375, height: 800 });
  await page.waitForTimeout(800);
  await shot(page, `${BASE + 7}_mobile_nav`);
  const toggle = page.getByRole("button", { name: "Open navigation" });
  await toggle.click();
  await page.getByRole("navigation").waitFor({ state: "visible", timeout: 15000 });
  await page.waitForTimeout(400);
  await shot(page, `${BASE + 8}_mobile_nav_open`);

  await browser.close();
  console.log(`DONE — the session ${SESSION} 9-page set captured (${BASE}-${BASE + 8})`);
})().catch((e) => {
  console.error(`[capture] FAILED: ${e.message}`);
  process.exit(1);
});
