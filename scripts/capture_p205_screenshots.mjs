#!/usr/bin/env node
/**
 * P205 screenshot capture — the remediated dev server on :3000
 * (session 412; the counterparty-classification wave's surfaces).
 * The house pattern (the P202/P204 captures): login once via the real
 * form, then CLIENT-SIDE navigation (the sidebar links). The wave's
 * user-visible surfaces: the login page, the dashboard, the contacts
 * page (the GST-registered badge rows — the additive list key), the
 * contacts EDIT DIALOG open (the wave's hero: the Country field + the
 * GST-registered switch — the P203 monitors' input columns finally
 * operable), the invoices page, banking, the reports page, and the
 * mobile nav drawer open at 375 (the standing TailwindCSS v4 verdict
 * surface). Numbered per the docs/screenshots/ convention (1022+),
 * tagged session412.
 */
import { chromium } from "../apps/web/node_modules/@playwright/test/index.mjs";
import * as path from "node:path";

const REPO = path.resolve(import.meta.dirname, "..");
const SHOTS = path.join(REPO, "docs", "screenshots");
const BASE = "http://127.0.0.1:3000";
const EMAIL = "demo@ledgersg.sg";
const PASSWORD = "demo1234pass";

const stops = [
  { n: "1023_dashboard_session412", link: /^Dashboard$/, wait: 4000 },
  { n: "1024_contacts_session412", link: /^Contacts$/, wait: 4500 },
  { n: "1026_invoices_session412", link: /^Invoices$/, wait: 4000 },
  { n: "1027_banking_session412", link: /^Banking$/, wait: 4500 },
  { n: "1028_reports_session412", link: /^Reports$/, wait: 4500 },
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

  // 1022 — the login page, pre-auth
  await p.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await p.waitForTimeout(1500);
  await p.screenshot({ path: path.join(SHOTS, "1022_login_session412.png") });
  console.log("1022_login_session412.png");

  await login(p);
  console.log("authenticated — riding client-side navigation");

  for (const s of stops) {
    await p.getByRole("link", { name: s.link }).click();
    await p.waitForURL(new RegExp(s.link.source.slice(1, -1)), { timeout: 20000 }).catch(() => {});
    await p.waitForTimeout(s.wait);
    await p.screenshot({ path: path.join(SHOTS, `${s.n}.png`) });
    console.log(`${s.n}.png`);
  }

  // 1025 — the wave's HERO: the contacts edit dialog open, the Country
  // field + the GST-registered switch visible (the classification pair
  // the P203 monitors read — the RC counterparty test / the OVR §3.2
  // B2C test's own columns).
  await p.getByRole("link", { name: /^Contacts$/ }).click();
  await p.waitForURL(/contacts/, { timeout: 20000 });
  await p.waitForTimeout(3500);
  const editButton = p.getByRole("button", { name: /^Edit /i }).first();
  if (await editButton.count()) {
    await editButton.click();
    const dialog = p.getByRole("dialog");
    await dialog.waitFor({ timeout: 15000 });
    await p.waitForTimeout(2000);
    await p.screenshot({ path: path.join(SHOTS, "1025_contacts_edit_dialog_session412.png") });
    console.log("1025_contacts_edit_dialog_session412.png");
  } else {
    console.error("no Edit button rendered — the contacts row was empty");
  }

  // 1029 — the mobile nav drawer open at 375 (the TailwindCSS v4
  // verdict surface, re-proven this wave)
  const ctx2 = await browser.newContext({ viewport: { width: 375, height: 812 } });
  const m = await ctx2.newPage();
  await login(m);
  await m.waitForTimeout(2500);
  const toggle = m.getByRole("button", { name: /open navigation|close navigation/i }).first();
  await toggle.click();
  await m.waitForTimeout(900);
  await m.screenshot({ path: path.join(SHOTS, "1029_mobile_nav_drawer_session412.png") });
  console.log("1029_mobile_nav_drawer_session412.png");
} finally {
  await browser.close();
}
