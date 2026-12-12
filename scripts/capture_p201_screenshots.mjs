#!/usr/bin/env node
/**
 * P201 screenshot capture — the remediated dev server on :3000.
 * The house pattern (the P145 capture): login once via the real form,
 * then CLIENT-SIDE navigation (the sidebar links — a full goto would
 * re-enter the middleware's cookie check mid-run). The wave's
 * user-visible surfaces: the login page (the safe-redirect guard's
 * home), the dashboard, the invoices page (the contact role-gate
 * surface), the reports page + the F5 tab (the IGDS file-seam
 * surface), the settings page (the mfa-card unify), banking, and the
 * mobile nav drawer open at 375 (the standing TailwindCSS v4 verdict
 * surface). Numbered per the docs/screenshots/ convention (990+),
 * tagged session407.
 */
import { chromium } from "../apps/web/node_modules/@playwright/test/index.mjs";
import * as path from "node:path";

const REPO = path.resolve(import.meta.dirname, "..");
const SHOTS = path.join(REPO, "docs", "screenshots");
const BASE = "http://127.0.0.1:3000";
const EMAIL = "demo@ledgersg.sg";
const PASSWORD = "demo1234pass";

const stops = [
  { n: "992_dashboard_session407", link: /^Dashboard$/, wait: 4000 },
  { n: "994_invoices_session407", link: /^Invoices$/, wait: 4000 },
  { n: "995_gst_f5_reports_session407", link: /^Reports$/, wait: 4500, f5tab: true },
  { n: "997_banking_accounts_session407", link: /^Banking$/, wait: 4500 },
  { n: "996_settings_session407", link: /^Settings$/, wait: 4000 },
];

async function login(page) {
  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await page.locator("input[type='email']").fill(EMAIL);
  await page.locator("input[type='password']").fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/dashboard/, { timeout: 30000 });
}

const browser = await chromium.launch();
try {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const p = await ctx.newPage();
  p.on("pageerror", (e) => console.error("[pageerror]", e.message.slice(0, 120)));

  // 990 — the login page, pre-auth (the safe-redirect surface)
  await p.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await p.waitForTimeout(1500);
  await p.screenshot({ path: path.join(SHOTS, "990_login_session407.png") });
  console.log("990_login_session407.png");

  await login(p);
  console.log("authenticated — riding client-side navigation");

  for (const s of stops) {
    await p.getByRole("link", { name: s.link }).click();
    await p.waitForURL(new RegExp(s.n.includes("dashboard") ? "/dashboard" : s.link.source.slice(1, -1)), { timeout: 20000 }).catch(() => {});
    await p.waitForTimeout(s.wait);
    if (s.f5tab) {
      const tab = p.getByRole("tab", { name: /gst f5/i });
      if (await tab.count()) { await tab.click(); await p.waitForTimeout(2500); }
    }
    await p.screenshot({ path: path.join(SHOTS, `${s.n}.png`) });
    console.log(`${s.n}.png`);
  }

  // 993 — the F5 statutory-notes surface (the reports page's F5 panel)
  const notes = p.locator("button", { hasText: /statutory notes|notes/i }).first();
  if (await notes.count()) {
    await notes.click().catch(() => {});
    await p.waitForTimeout(1200);
  }
  await p.screenshot({ path: path.join(SHOTS, "993_gst_f5_notes_session407.png") });
  console.log("993_gst_f5_notes_session407.png");

  // 991 — the mobile nav drawer open at 375 (the v4 verdict surface)
  const ctx2 = await browser.newContext({ viewport: { width: 375, height: 812 } });
  const m = await ctx2.newPage();
  await login(m);
  await m.waitForTimeout(2500);
  const toggle = m.getByRole("button", { name: /open navigation|close navigation/i }).first();
  await toggle.click();
  await m.waitForTimeout(900);
  await m.screenshot({ path: path.join(SHOTS, "991_mobile_nav_open_session407.png") });
  console.log("991_mobile_nav_open_session407.png");

  console.log("ALL CAPTURES DONE");
} finally {
  await browser.close();
}
