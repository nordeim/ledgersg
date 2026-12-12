#!/usr/bin/env node
/**
 * P201's 993 — the F5 boxes panel (the IGDS 18/20 file-seam surface):
 * Reports → the GST F5 tab → the first row's "View boxes". The wave's
 * one High lived exactly here: a non-IGDS org's Boxes 18/20 stay zero
 * through the filing boundary now.
 */
import { chromium } from "../apps/web/node_modules/@playwright/test/index.mjs";
import * as path from "node:path";

const REPO = path.resolve(import.meta.dirname, "..");
const SHOTS = path.join(REPO, "docs", "screenshots");
const BASE = "http://127.0.0.1:3000";

const browser = await chromium.launch();
try {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const p = await ctx.newPage();
  await p.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await p.locator("input[type='email']").fill("demo@ledgersg.sg");
  await p.locator("input[type='password']").fill("demo1234pass");
  await p.getByRole("button", { name: /sign in/i }).click();
  await p.waitForURL(/dashboard/, { timeout: 30000 });

  await p.getByRole("link", { name: /^Reports$/ }).click();
  await p.waitForTimeout(3000);
  await p.getByRole("tab", { name: /gst f5/i }).click();
  await p.waitForTimeout(2500);

  const viewBoxes = p.getByRole("button", { name: /view boxes/i }).first();
  await viewBoxes.waitFor({ state: "visible", timeout: 15000 });
  await viewBoxes.click();
  await p.waitForTimeout(2500);

  await p.screenshot({ path: path.join(SHOTS, "993_gst_f5_boxes_session407.png") });
  console.log("993_gst_f5_boxes_session407.png");
  console.log("DONE");
} finally {
  await browser.close();
}
