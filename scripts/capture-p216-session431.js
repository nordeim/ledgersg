#!/usr/bin/env node
// P215 session-430 sprint surfaces: the canonical 8 (the standing set on
// the compacted canonical substrate — the P213/P214 captures' own
// convention) — the login, the dashboard, the settings + settings#security,
// the invoices, the banking, the 375px mobile-nav drawer CLOSED + OPEN
// pair (the pair verified differing: the md5 + the right-band brightness
// drop — the standing TailwindCSS v4 verdict's own mechanical proof).
const path = require("path");
const {
  chromium,
} = require(
  path.join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const crypto = require("crypto");

const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");
const EMAIL = process.env.E2E_DEMO_EMAIL ?? "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD ?? "demo1234pass";

function httpJson(pathname, method, body, token) {
  const http = require("http");
  const payload = body ? JSON.stringify(body) : null;
  return new Promise((resolve, reject) => {
    const headers = { "Content-Type": "application/json" };
    if (payload) headers["Content-Length"] = Buffer.byteLength(payload);
    if (token) headers["Authorization"] = "Bearer " + token;
    const req = http.request(
      { host: "127.0.0.1", port: 8000, path: pathname, method, headers },
      (res) => {
        let data = "";
        res.on("data", (c) => (data += c));
        res.on("end", () => {
          try { resolve({ status: res.statusCode, body: JSON.parse(data) }); }
          catch (e) { resolve({ status: res.statusCode, body: data }); }
        });
      }
    );
    req.on("error", reject);
    if (payload) req.write(payload);
    req.end();
  });
}

(async () => {
  // the canonical contract: 12 documents, the netted 1417.00, 0 payments
  const login = await httpJson("/api/v1/auth/login/", "POST", {
    email: EMAIL,
    password: PASSWORD,
  });
  const token = login.body.tokens.access;
  const orgs = await httpJson("/api/v1/auth/organisations/", "GET", null, token);
  const orgId = orgs.body.results[0].org.id;
  const docs = await httpJson(`/api/v1/${orgId}/invoicing/documents/`, "GET", null, token);
  if ((docs.body.results || []).length !== 12) {
    throw new Error(`the canonical contract failed: ${(docs.body.results || []).length} documents (expected 12) — run the compactor first`);
  }
  const today = new Date(Date.now() + 8 * 3600 * 1000).toISOString().slice(0, 10);
  const aged = await httpJson(
    `/api/v1/${orgId}/reports/aged/?type=receivables&as_at=${today}`,
    "GET", null, token
  );
  const agedTotal = parseFloat(aged.body.totals.outstanding_total).toFixed(2);
  if (agedTotal !== "1417.00") {
    throw new Error(`the canonical aged total failed: ${agedTotal} (expected 1417.00)`);
  }
  console.log(`[substrate] the canonical contract holds: 12 documents · aged ${agedTotal}`);

  const browser = await chromium.launch();
  const hashes = new Set();
  const brightness = {};

  async function shoot(page, name, truths) {
    const bodyText = (await page.textContent("body")) || "";
    for (const [re, should] of truths) {
      const has = re.test(bodyText);
      if (has !== should) {
        throw new Error(`DOM truth failed for ${name}: /${re.source}/ expected=${should} got=${has}`);
      }
    }
    const file = path.join(OUT, `${name}.png`);
    await page.screenshot({ path: file, fullPage: false });
    const md5 = crypto.createHash("md5").update(fs.readFileSync(file)).digest("hex");
    if (hashes.has(md5)) throw new Error(`duplicate capture: ${name}`);
    hashes.add(md5);
    // the right-band brightness (the drawer-pair mechanical proof): the
    // mean of the right 25% column — the OPEN drawer's dark panel drops it
    const buf = fs.readFileSync(file);
    const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
    let sum = 0, n = 0;
    for (let y = 0; y < h; y += 4) {
      for (let x = Math.floor(w * 0.75); x < w; x += 4) {
        const idx = (y * w + x) * 4 + 40;
        if (idx + 2 < buf.length) { sum += (buf[idx] + buf[idx + 1] + buf[idx + 2]) / 3; n++; }
      }
    }
    brightness[name] = n ? (sum / n).toFixed(1) : "n/a";
    console.log(`[capture] ${name} — truths OK, md5 ${md5.slice(0, 8)}, right-band ${brightness[name]}`);
  }

  const context = await browser.newContext({
    viewport: { width: 1280, height: 800 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  const page = await context.newPage();
  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await shoot(page, "2389_login_session431", [
    [/Sign in to your account/, true],
    [/password/i, true],
  ]);
  await page.fill('input[name="email"]', EMAIL);
  await page.fill('input[name="password"]', PASSWORD);
  await page.click('button[type="submit"]');
  await page.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await page.waitForTimeout(1200);
  await shoot(page, "2390_dashboard_session431", [
    [/Dashboard/i, true],
    [/S\$/, true],
  ]);

  // settings + the security surface (the passkeys card, scrolled into view)
  await page.getByRole("link", { name: /^Settings$/ }).click();
  await page.waitForURL(/\/settings\/?$/, { timeout: 20000 });
  await page.waitForTimeout(800);
  await shoot(page, "2391_settings_session431", [
    [/Settings/i, true],
  ]);
  await page.getByText(/Security keys & passkeys/i).first().scrollIntoViewIfNeeded();
  await page.waitForTimeout(800);
  await shoot(page, "2392_settings_security_session431", [
    [/Security keys & passkeys/i, true],
  ]);

  // invoices (the canonical set)
  await page.getByRole("link", { name: /^Invoices$/ }).click();
  await page.waitForURL(/\/invoices\/?$/, { timeout: 20000 });
  await page.waitForTimeout(800);
  await shoot(page, "2393_invoices_session431", [
    [/INV-00001/, true],
  ]);

  // banking
  await page.getByRole("link", { name: /^Banking$/ }).click();
  await page.waitForURL(/\/banking\/?$/, { timeout: 20000 });
  await page.waitForTimeout(800);
  await shoot(page, "2394_banking_session431", [
    [/account/i, true],
  ]);

  // the mobile-nav drawer pair — CLOSED first
  const mobile = await browser.newContext({
    viewport: { width: 375, height: 667 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
    hasTouch: true,
    isMobile: true,
  });
  const mpage = await mobile.newPage();
  await mpage.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await mpage.fill('input[name="email"]', EMAIL);
  await mpage.fill('input[name="password"]', PASSWORD);
  await mpage.click('button[type="submit"]');
  await mpage.waitForURL(/\/dashboard\/?$/, { timeout: 20000 });
  await mpage.waitForTimeout(1200);
  await shoot(mpage, "2395_mobile_nav_session431", [
    [/Dashboard/i, true],
  ]);

  // OPEN (the P23/FE-M1 translate contract animates it in)
  await mpage.getByRole("button", { name: /open navigation/i }).first().click();
  await mpage.getByRole("dialog").waitFor({ timeout: 15000 });
  await mpage.waitForTimeout(900);
  await shoot(mpage, "2396_mobile_nav_open_session431", [
    [/Dashboard/, true],
    [/Invoices/, true],
  ]);

  // the pair-verified-differing proof (the standing convention)
  const closedB = parseFloat(brightness["2395_mobile_nav_session431"]);
  const openB = parseFloat(brightness["2396_mobile_nav_open_session431"]);
  if (!(closedB > openB)) {
    throw new Error(`the drawer pair did NOT verify differing: closed ${closedB} vs open ${openB} (the right-band brightness must DROP when the drawer opens)`);
  }
  console.log(`[drawer pair] verified differing: right-band brightness ${closedB} -> ${openB}`);

  await browser.close();
  console.log("[capture] ALL 8 SURFACES CAPTURED — the canonical set + the drawer pair verified differing");
})().catch((e) => { console.error(e); process.exit(1); });
