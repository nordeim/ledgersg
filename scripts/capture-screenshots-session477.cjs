/**
 * P236 — the session-477 screenshot captures (the 2824-2833 set).
 *
 * The canonical 10-page set + the mobile-nav pair on the remediated
 * dev server (web :3000, api :8000 — the local stack), mirroring the
 * session-475 set 2814-2823. Desktop viewport 1280x800 for the app
 * pages; 375x812 for the mobile-nav pair (the e2e spec's own
 * viewport). The demo substrate credentials (the documented dev/demo
 * pair — the z_sandbox doctrine).
 */
const { chromium } = require("playwright");
const fs = require("fs");

const OUT = fs.realpathSync(__dirname + "/../docs/screenshots");
const BASE = process.env.CAPTURE_BASE_URL || "http://localhost:3000";
const EMAIL = process.env.CAPTURE_EMAIL || "demo@ledgersg.sg";
const PASSWORD = process.env.CAPTURE_PASSWORD || "demo1234pass";
const SUFFIX = "session477";

const shots = [];
async function snap(page, slot, surface) {
  const name = `${slot}_${surface}_${SUFFIX}.png`;
  await page.waitForTimeout(600); // settle animations
  await page.screenshot({ path: `${OUT}/${name}`, fullPage: false });
  shots.push(name);
  console.log("captured", name);
}

(async () => {
  const browser = await chromium.launch();

  // --- the desktop leg ---------------------------------------------
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage();

  // 2824 — the login page (pre-auth)
  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await page.locator("input[type='email']").waitFor({ timeout: 20000 });
  await snap(page, 2824, "login");

  // login (the demo substrate pair)
  await page.locator("input[type='email']").fill(EMAIL);
  await page.locator("input[type='password']").fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });

  // 2825 — dashboard
  await page.waitForTimeout(1200);
  await snap(page, 2825, "dashboard");

  // 2826 — invoices
  await page.getByRole("link", { name: /^Invoices$/ }).click();
  await page.waitForURL(/\/invoices\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1200);
  await snap(page, 2826, "invoices");

  // 2827 — ledger
  await page.getByRole("link", { name: /^Ledger$/, exact: true }).click();
  await page.waitForURL(/\/ledger\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1200);
  await snap(page, 2827, "ledger");

  // 2828 — settings
  await page.getByRole("link", { name: /^Settings$/ }).click();
  await page.waitForURL(/\/settings\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1200);
  await snap(page, 2828, "settings");

  // 2829 — banking
  await page.getByRole("link", { name: /^Banking$/ }).click();
  await page.waitForURL(/\/banking\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1200);
  await snap(page, 2829, "banking");

  // 2830 — reports (default tab)
  await page.getByRole("link", { name: /^Reports$/ }).click();
  await page.waitForURL(/\/reports\/?$/, { timeout: 20000 });
  await page.getByRole("tab", { name: /trial balance/i }).waitFor({ timeout: 20000 });
  await page.waitForTimeout(1200);
  await snap(page, 2830, "reports");

  // 2831 — trial balance (the tab)
  await page.getByRole("tab", { name: /trial balance/i }).click();
  await page.waitForTimeout(1200);
  await snap(page, 2831, "trial_balance");

  // 2832 — reports, the balance sheet tab
  await page.getByRole("tab", { name: /balance sheet/i }).click();
  await page.waitForTimeout(1200);
  await snap(page, 2832, "reports_balance_sheet");

  await ctx.close();

  // --- the mobile leg (375x812 — the e2e spec's viewport) ----------
  const mctx = await browser.newContext({ viewport: { width: 375, height: 812 } });
  const mpage = await mctx.newPage();
  await mpage.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await mpage.locator("input[type='email']").fill(EMAIL);
  await mpage.locator("input[type='password']").fill(PASSWORD);
  await mpage.getByRole("button", { name: /sign in/i }).click();
  await mpage.waitForURL(/\/dashboard/, { timeout: 30000 });
  await mpage.waitForTimeout(1200);

  // 2833 — mobile nav closed (the dashboard at 375px)
  await snap(mpage, 2833, "mobile_nav");

  // 2834 — mobile nav open (the overlay)
  const toggle = mpage.getByRole("button", { name: /open navigation|close navigation/i });
  await toggle.waitFor({ timeout: 20000 });
  await toggle.click();
  await mpage.getByRole("navigation", { name: /main navigation/i }).waitFor({ timeout: 20000 });
  await mpage.waitForTimeout(600);
  await snap(mpage, 2834, "mobile_nav_open");

  await mctx.close();
  await browser.close();
  console.log(`OK — ${shots.length} frames captured`);
})().catch((err) => {
  console.error("CAPTURE FAILED:", err.message);
  process.exit(1);
});
