/**
 * P295 screenshot capture — the canonical five-shot set from the
 * remediated dev servers (login, dashboard, reports, mobile-dashboard,
 * mobile-nav-open) + the drawer contract probe inside the capture
 * (aside visibility:visible, transition-property transform, translate,
 * visibility — the 60th consecutive no-Tailwind-v4-bug proof).
 */
import { chromium } from "playwright";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const OUT = path.resolve(__dirname, "../../../docs/screenshots");
const EMAIL = process.env.E2E_DEMO_EMAIL || "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD || "demo1234pass";

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage();

  // 1. login
  await page.goto("http://localhost:3000/login", { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p295-login.png"), fullPage: false });

  // sign in
  await page.locator("input[type='email']").fill(EMAIL);
  await page.locator("input[type='password']").fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });
  await page.waitForLoadState("networkidle");

  // 2. dashboard
  await page.screenshot({ path: path.join(OUT, "p295-dashboard.png"), fullPage: false });

  // 3. reports
  await page.goto("http://localhost:3000/reports", { waitUntil: "networkidle" });
  await page.waitForTimeout(1200);
  await page.screenshot({ path: path.join(OUT, "p295-reports.png"), fullPage: false });

  // 4-5. mobile pair at 375x812
  const mobile = await browser.newContext({
    viewport: { width: 375, height: 812 },
  });
  const mpage = await mobile.newPage();
  await mpage.goto("http://localhost:3000/login", { waitUntil: "networkidle" });
  await mpage.locator("input[type='email']").fill(EMAIL);
  await mpage.locator("input[type='password']").fill(PASSWORD);
  await mpage.getByRole("button", { name: /sign in/i }).click();
  await mpage.waitForURL(/\/dashboard/, { timeout: 30000 });
  await mpage.waitForLoadState("networkidle");
  await mpage.screenshot({ path: path.join(OUT, "p295-mobile-dashboard.png"), fullPage: false });

  // open the drawer + the contract probe
  const toggle = mpage.getByRole("button", { name: /open navigation|close navigation/i });
  await toggle.click();
  await mpage.waitForTimeout(600); // the 300ms slide + settle
  const aside = mpage.locator("aside");
  const visibility = await aside.evaluate((el) => getComputedStyle(el).visibility);
  const transitionProperty = await aside.evaluate(
    (el) => getComputedStyle(el).transitionProperty
  );
  const linkCount = await mpage.locator("aside nav a:visible").count();
  console.log(
    `[capture] drawer contract: visibility=${visibility} transition-property=${transitionProperty} links=${linkCount}`
  );
  if (visibility !== "visible") throw new Error("drawer not visible after open");
  if (!/transform,\s*translate,\s*visibility/.test(transitionProperty)) {
    throw new Error(`transition-property lost the v4 translate contract: ${transitionProperty}`);
  }
  await mpage.screenshot({ path: path.join(OUT, "p295-mobile-nav-open.png"), fullPage: false });

  await browser.close();
  console.log("[capture] P295 five-shot set captured");
})().catch((err) => {
  console.error("[capture] FAILED:", err.message);
  process.exit(1);
});
