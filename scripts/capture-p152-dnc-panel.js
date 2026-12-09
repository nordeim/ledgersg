#!/usr/bin/env node
// P152 session-314 sprint surface: the DNC attestation panel — the
// data-subject dialog's registry-check evidence (the fresh/stale/
// missing chip + the record form) on a contact with a live SMS
// consent.
const path = require("path");
const { chromium } = require(
  path.join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);

const BASE = "http://localhost:3000";
const OUT = path.join(
  __dirname,
  "..",
  "docs",
  "screenshots",
  "1624_dnc_attestation_panel_session314.png"
);
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  page.on("pageerror", (e) => { console.error("[dnc-capture] page error:", e.message); });

  await page.goto(`${BASE}/login`);
  await page.getByLabel(/email/i).fill(EMAIL);
  await page.getByLabel(/password/i).fill(PASSWORD);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 30000 });

  // the contacts page → the first contact row's data-subject dialog
  await page.getByRole("link", { name: /^Contacts$/ }).click();
  await page.waitForURL(/\/contacts\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1500);

  // the first contact's data-subject settings button (aria-label
  // carries the contact's name; the list is a card grid, not a table)
  const dsButton = page
    .getByRole("button", { name: /data subject settings for/i })
    .first();
  await dsButton.waitFor({ state: "visible", timeout: 20000 });
  await dsButton.click();

  const dialog = page.getByRole("dialog");
  await dialog.waitFor({ state: "visible", timeout: 10000 });
  await page.waitForTimeout(600);

  // the DNC attestation panel (the P152 surface)
  const panel = page.getByTestId("dnc-attestation-panel");
  await panel.waitFor({ state: "visible", timeout: 10000 });
  // fill the ticket so the record form renders actionable
  await page.getByLabel("Source", { exact: true }).fill("DNC_REGISTRY");
  await page.getByLabel("Ticket", { exact: true }).fill("IRAS-2026-0042");

  await page.screenshot({ path: OUT, fullPage: false });
  console.log(`[dnc-capture] ${path.basename(OUT)} — the DNC attestation panel captured`);
  await browser.close();
})().catch((e) => { console.error("[dnc-capture] FAILED:", e.message); process.exit(1); });
