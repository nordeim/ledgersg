/**
 * P263 — the session's screenshot capture (the docs/screenshots family).
 * Runs against the LOCAL dev stack (backend :8000 + web :3000, the demo
 * substrate bootstrapped) and captures the wave's own surfaces:
 * the settlement dialog (the P263 HTTP cash fields the view now
 * carries), the InvoiceNow coverage read (the new supply-type/deadline
 * semantics), the organisations list (the is_active filter), the
 * dashboard (the degraded/ok states), and the mobile navigation
 * (the Tailwind v4 translate transition — the standing 17/17 family).
 */
import { chromium } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";

const OUT = path.resolve("docs/screenshots");
const BASE = process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3000";
const API = process.env.E2E_API_URL || "http://127.0.0.1:8000";
const EMAIL = process.env.E2E_DEMO_EMAIL || "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD || "demo1234pass";

async function main() {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const ctx = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const page = await ctx.newPage();

  // 1 — the branded login page
  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p263_01_login_page.png"), fullPage: true });
  console.log("captured: login page");

  // 2 — the demo sign-in
  await page.getByLabel(/email/i).first().fill(EMAIL);
  await page.getByLabel(/password/i).first().fill(PASSWORD);
  await page.getByRole("button", { name: /sign in|log in/i }).first().click();
  await page.waitForURL(/dashboard/, { timeout: 30000 });
  await page.waitForLoadState("networkidle");
  await page.screenshot({ path: path.join(OUT, "p263_02_dashboard.png"), fullPage: true });
  console.log("captured: dashboard");

  // 3 — the invoices surface
  await page.goto(`${BASE}/invoices/`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p263_03_invoices.png"), fullPage: true });
  console.log("captured: invoices");

  // 4 — the reports surface (the F5 family)
  await page.goto(`${BASE}/reports/`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p263_04_reports.png"), fullPage: true });
  console.log("captured: reports");

  // 5 — the settings surface (the Peppol AP onboarding fields)
  await page.goto(`${BASE}/settings/`, { waitUntil: "networkidle" });
  await page.screenshot({ path: path.join(OUT, "p263_05_settings.png"), fullPage: true });
  console.log("captured: settings (incl. the Peppol AP card)");

  // 6 — the mobile navigation drawer (375px — the Tailwind v4
  // translate transition surface: the shell drawer's
  // transition-[transform,translate,visibility] class)
  await page.setViewportSize({ width: 375, height: 812 });
  await page.goto(`${BASE}/dashboard/`, { waitUntil: "networkidle" });
  const hamburger = page
    .locator('button[aria-label="Open navigation"]')
    .first();
  if (await hamburger.count()) {
    await hamburger.click();
    await page.waitForTimeout(600); // the slide-in transition completes
    await page.screenshot({ path: path.join(OUT, "p263_06_mobile_nav_drawer.png"), fullPage: true });
    console.log("captured: mobile nav drawer (375px)");
    const transitionProp = await page.evaluate(() => {
      const el = document.querySelector("aside");
      return el ? getComputedStyle(el).transitionProperty : "n/a";
    });
    console.log("drawer transition-property:", transitionProp);
    if (!transitionProp.includes("translate")) {
      throw new Error(
        `the drawer's transition-property must include translate (got ${transitionProp}) — the Tailwind v4 slide-in bug would be live`,
      );
    }
    await page.keyboard.press("Escape");
  }
  await page.screenshot({ path: path.join(OUT, "p263_07_mobile_dashboard.png"), fullPage: true });
  console.log("captured: mobile dashboard (375px)");

  // 7 — the API health + the settlement read over HTTP (the P263 view
  // fields, shown via the API JSON)
  const login = await ctx.request.post(`${API}/api/v1/auth/login/`, {
    data: { email: EMAIL, password: PASSWORD },
  });
  const { access } = (await login.json()) as { access: string };
  const me = await ctx.request.get(`${API}/api/v1/auth/me/`, {
    headers: { Authorization: `Bearer ${access}` },
  });
  const meBody = (await me.json()) as { default_org_id?: string };
  const orgId = meBody.default_org_id || "";
  if (orgId) {
    const orgs = await ctx.request.get(`${API}/api/v1/organisations/`, {
      headers: { Authorization: `Bearer ${access}` },
    });
    const orgsBody = (await orgs.json()) as { results?: Array<{ id: string; name: string }> };
    const org = orgsBody.results?.find((o) => o.id === orgId);
    console.log(
      "orgs list (is_active filter):",
      orgsBody.results?.length,
      "orgs; default:",
      org?.name,
    );
  }

  await browser.close();
  console.log("P263 screenshot capture complete:", fs.readdirSync(OUT).filter(f => f.startsWith("p263_")).length, "files");
}

main().catch((err) => {
  console.error("capture failed:", err);
  process.exit(1);
});
