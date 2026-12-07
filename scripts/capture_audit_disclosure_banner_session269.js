// P127/H-05 — the one-off audit-trail disclosure banner capture:
// the settings page's Audit-trail card with the host cutoff set (the
// dev sandbox pins 2026-12-06T00:00:00+00:00). Complements the
// standing session set: this is the banner's visual proof.
//
// NOTE (the dev host-split quirk, observed live this session): the
// page is served at 127.0.0.1:3000 while the web .env.local points
// the browser API at localhost:8000 — a CROSS-SITE pair, so Chromium
// drops the SameSite=Lax refresh cookie (ctx.cookies() is empty after
// login). The SPA survives on the in-memory access token, so this
// script navigates CLIENT-SIDE (the Settings nav link) exactly like
// scripts/capture-screenshots-session.js — never a full page.goto
// after login (a full reload boots unauthenticated and bounces to
// /login?redirect=...).
const { chromium } = require("playwright");

const BASE = process.env.E2E_WEB_URL || "http://127.0.0.1:3000";
const SHOT = "docs/screenshots/1264_settings_audit_disclosure_banner_session269.png";

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({
    viewport: { width: 1280, height: 900 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const page = await ctx.newPage();
  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await page.fill('input[name="email"]', "demo@ledgersg.sg");
  await page.fill('input[name="password"]', "demo1234pass");
  await page.click('button[type="submit"]');
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });

  // client-side navigation (the capture-script pattern)
  await page.getByRole("link", { name: /^Settings$/ }).click();
  await page.waitForURL(/\/settings\/?$/, { timeout: 20000 });

  // the audit-trail card renders near the bottom — scroll to it
  const note = page.getByRole("note");
  await note.waitFor({ state: "visible", timeout: 20000 });
  const text = (await note.innerText()).replace(/\s+/g, " ");
  if (!/do not include field-level change details/i.test(text)) {
    throw new Error(`the banner's copy is wrong: ${text}`);
  }
  await note.scrollIntoViewIfNeeded();
  await page.waitForTimeout(400);
  await page.screenshot({ path: SHOT, fullPage: false });
  await browser.close();
  console.log(`[banner-capture] ${SHOT} — "${text.slice(0, 95)}…"`);
})();
