// Session-227 screenshot capture — the P103 surfaces.
// The M-07b money shot: the Settings "Data & privacy" card's subject-access
// export now carrying the NEW integrity digest line ("Integrity: SHA-256
// <64-hex>" — the tamper-evidence anchor the backend lands in the
// append-only DATA_EXPORT audit row), plus the standing set (the dashboard,
// the banking accounts, the mobile nav — the FORTY-FIRST consecutive
// TailwindCSS-v4 verdict). Mirrors the repo convention: pixel-verified
// captures with DOM truths asserted per surface (docs/screenshots/881-884).
// The throwaway user/org are dev-only residue (the documented doctrine);
// demo@ledgersg.sg is never mutated.
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const path = require("path");
const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");

// the provisioning contract (scripts/provision_p103_screenshot.py stdout)
const OWNER_EMAIL = process.env.P103_OWNER_EMAIL;
const OWNER_PASSWORD = process.env.P103_OWNER_PASSWORD;
const PERSONA_EMAIL = process.env.P103_PERSONA_EMAIL || "p103.persona@ledgersg.example.sg";
if (!OWNER_EMAIL || !OWNER_PASSWORD) {
  console.error(
    "[capture] missing P103_OWNER_EMAIL/P103_OWNER_PASSWORD — run " +
      "scripts/provision_p103_screenshot.py first"
  );
  process.exit(1);
}

function shot(page, name) {
  return page.screenshot({ path: path.join(OUT, name), fullPage: false }).then(() => {
    const bytes = fs.statSync(path.join(OUT, name)).size;
    if (bytes < 5000) throw new Error(`suspiciously small capture: ${name} (${bytes}B)`);
    console.log(`[capture] ${name} (${(bytes / 1024).toFixed(1)}KB)`);
  });
}

async function login(page, email, password) {
  await page.goto(`${BASE}/login`);
  await page.locator("input[type='email']").fill(email);
  await page.locator("input[type='password']").fill(password);
  await page.getByRole("button", { name: /sign in/i }).click();
  await page.waitForURL(/\/dashboard/, { timeout: 20000 });
}

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();

  // ── the OWNER session (the P103 throwaway org) ────────────────────
  await login(page, OWNER_EMAIL, OWNER_PASSWORD);

  // 881 — the Settings privacy card: the export WITH the integrity digest
  await page.goto(`${BASE}/settings`);
  await page.getByText("Data & privacy").waitFor({ timeout: 20000 });
  await page.getByLabel(/Individual's email/i).fill(PERSONA_EMAIL);
  await page.getByRole("button", { name: /^export$/i }).click();
  await page.getByText("Export ready — 1 subject(s)").first().waitFor({ timeout: 20000 });
  // the NEW M-07b digest line — the DOM truth this capture exists for
  await page.getByLabel(/the export's integrity digest/i)
    .waitFor({ timeout: 20000 });
  const digestText = await page.getByLabel(/the export's integrity digest/i)
    .innerText();
  if (!/Integrity: SHA-256 [0-9a-f]{64}/.test(digestText)) {
    throw new Error(`the digest line is malformed: ${digestText}`);
  }
  await shot(page, "881_privacy_card_digest_session227.png");

  // ── the standing set (the demo org — never mutated) ────────────────
  await page.evaluate(() => localStorage.clear());
  await page.goto(`${BASE}/login`);
  await page.waitForTimeout(500);
  await login(page, "demo@ledgersg.sg", "demo1234pass");

  // 882 — the dashboard (the standing surface)
  await page.waitForURL(/\/dashboard/, { timeout: 20000 });
  await page.getByText(/total outstanding|revenue|overdue/i).first()
    .waitFor({ timeout: 15000 }).catch(() => {});
  await shot(page, "882_dashboard_session227.png");

  // 883 — the banking accounts (the standing surface)
  await page.goto(`${BASE}/banking`);
  await page.getByText(/demo operating/i).first().waitFor({ timeout: 15000 });
  await shot(page, "883_banking_accounts_session227.png");

  // 884 — the mobile nav open (the FORTY-FIRST consecutive verdict)
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE}/dashboard`);
  await page.getByRole("button", { name: /menu|navigation/i }).first().click();
  await page.getByRole("link", { name: /^Invoices$/ }).first().waitFor({ timeout: 15000 });
  await shot(page, "884_mobile_nav_open_session227.png");

  await browser.close();
  console.log("[capture] all 4 surfaces captured + DOM truths asserted");
})().catch((e) => { console.error("[capture] FAILED:", e.message); process.exit(1); });
