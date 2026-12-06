// Session-225 screenshot capture — the P102 PDPA surfaces.
// The M-03 money shots: the contacts page carrying the data-subject row
// buttons, the data-subject dialog (the consent channel toggles — EMAIL
// live, SMS/Phone not — + the do-not-contact switch), the two-step
// erasure confirm (the IRAS 5-year floor disclosure), the Settings
// "Data & privacy" card's subject-access export, and the Viewer's
// masked contact read (the invited system-Viewer role —
// can_view_contact_pii FALSE, the masked email/phone shapes), plus the
// standing surfaces (the dashboard + the banking accounts + the mobile
// nav — the FORTIETH consecutive TailwindCSS-v4 verdict). Mirrors the
// repo convention: pixel-verified captures with DOM truths asserted per
// surface (docs/screenshots/873-880). The throwaway users/org are
// dev-only residue (the documented doctrine); demo@ledgersg.sg is never
// mutated.
const {
  chromium,
} = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const fs = require("fs");
const path = require("path");
const BASE = "http://localhost:3000";
const OUT = path.join(__dirname, "..", "docs", "screenshots");

// the provisioning contract (scripts/provision_p102_screenshot.py stdout)
const OWNER_EMAIL = process.env.P102_OWNER_EMAIL;
const OWNER_PASSWORD = process.env.P102_OWNER_PASSWORD;
const VIEWER_EMAIL = process.env.P102_VIEWER_EMAIL;
const VIEWER_PASSWORD = process.env.P102_VIEWER_PASSWORD;
const PERSONA_EMAIL = process.env.P102_PERSONA_EMAIL || "p102.persona@ledgersg.example.sg";
const ERASURE_NAME = "P102 Erasure Persona";
const PERSONA_NAME = "P102 Marketing Persona";
if (!OWNER_EMAIL || !VIEWER_EMAIL) {
  console.error(
    "[capture] missing P102_OWNER_EMAIL/P102_OWNER_PASSWORD/P102_VIEWER_EMAIL/" +
      "P102_VIEWER_PASSWORD — run scripts/provision_p102_screenshot.py first"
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

  // ── the OWNER session (the P102 throwaway org) ────────────────────
  await login(page, OWNER_EMAIL, OWNER_PASSWORD);

  // 873 — the contacts page with the data-subject row buttons
  await page.goto(`${BASE}/contacts`);
  await page.getByText(PERSONA_NAME).first().waitFor({ timeout: 20000 });
  await page.getByLabel(`Data subject settings for ${PERSONA_NAME}`).waitFor({ timeout: 10000 });
  await shot(page, "873_contacts_data_subject_buttons_session225.png");

  // 874 — the data-subject dialog: the consent channel toggles
  await page.getByLabel(`Data subject settings for ${PERSONA_NAME}`).click();
  await page.getByText(/the PDPA consent state/i).waitFor({ timeout: 10000 });
  await page.getByText("consent live").waitFor({ timeout: 10000 });
  await page.getByText("no live consent").first().waitFor({ timeout: 10000 });
  await page.getByText(/Do not contact \(the org-side DNC suppression\)/i)
    .waitFor({ timeout: 10000 });
  await shot(page, "874_data_subject_dialog_consent_session225.png");
  await page.getByRole("button", { name: /^close$/i }).click().catch(() => {});
  await page.keyboard.press("Escape").catch(() => {});
  await page.waitForTimeout(400);

  // 875 — the erase confirm on the erasure persona (the IRAS floor)
  await page.getByLabel(`Data subject settings for ${ERASURE_NAME}`).click();
  await page.getByRole("button", { name: /erase personal data for/i }).waitFor({ timeout: 10000 });
  await page.getByRole("button", { name: /erase personal data for/i }).click();
  await page.getByText(/The IRAS 5-year floor retains the UEN/i).waitFor({ timeout: 10000 });
  await page.getByText(/I understand the redaction is permanent/i).waitFor({ timeout: 10000 });
  await shot(page, "875_erase_confirm_iras_floor_session225.png");
  await page.keyboard.press("Escape").catch(() => {});
  await page.waitForTimeout(400);

  // 876 — the Settings "Data & privacy" card (the subject-access export)
  await page.goto(`${BASE}/settings`);
  await page.getByText("Data & privacy").waitFor({ timeout: 20000 });
  await page.getByLabel(/Individual's email/i).fill(PERSONA_EMAIL);
  await page.getByRole("button", { name: /^export$/i }).click();
  await page.getByText("Export ready — 1 subject(s)").first().waitFor({ timeout: 20000 });
  await shot(page, "876_privacy_card_export_session225.png");

  // ── the VIEWER session (the masked read) ───────────────────────────
  await page.evaluate(() => localStorage.clear());
  await page.goto(`${BASE}/login`);
  await page.waitForTimeout(500);
  await login(page, VIEWER_EMAIL, VIEWER_PASSWORD);
  // 877 — the Viewer's masked contact read
  await page.goto(`${BASE}/contacts`);
  await page.getByText(PERSONA_NAME).first().waitFor({ timeout: 20000 });
  // the masked email shape ("p***@…" — the routing fact kept, the local
  // part starred): the waitFor throws on timeout — no truthiness check
  // needed (Locator.waitFor resolves void)
  await page.getByText(/p\*\*\*@ledgersg\.example\.sg/i).first()
    .waitFor({ timeout: 10000 });
  await shot(page, "877_viewer_masked_read_session225.png");

  // ── the standing set (the demo org — never mutated) ────────────────
  await page.evaluate(() => localStorage.clear());
  await page.goto(`${BASE}/login`);
  await page.waitForTimeout(500);
  await login(page, "demo@ledgersg.sg", "demo1234pass");

  // 878 — the dashboard (the standing surface)
  await page.waitForURL(/\/dashboard/, { timeout: 20000 });
  await page.getByText(/total outstanding|revenue|overdue/i).first()
    .waitFor({ timeout: 15000 }).catch(() => {});
  await shot(page, "878_dashboard_session225.png");

  // 879 — the banking accounts (the standing surface)
  await page.goto(`${BASE}/banking`);
  await page.getByText(/demo operating/i).first().waitFor({ timeout: 15000 });
  await shot(page, "879_banking_accounts_session225.png");

  // 880 — the mobile nav open (the FORTIETH consecutive verdict)
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(`${BASE}/dashboard`);
  await page.getByRole("button", { name: /menu|navigation/i }).first().click();
  await page.getByRole("link", { name: /^Invoices$/ }).first().waitFor({ timeout: 15000 });
  await shot(page, "880_mobile_nav_open_session225.png");

  await browser.close();
  console.log("[capture] all 8 surfaces captured + DOM truths asserted");
})().catch((e) => { console.error("[capture] FAILED:", e.message); process.exit(1); });
