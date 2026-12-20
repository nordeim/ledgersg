/**
 * P273 — the dialog-content probe (the PIL check's companion): asserts
 * the coverage dialog's full-vocabulary form actually rendered in the
 * captured state (the selects present, the exclusion reason present
 * after the OUT_OF_SCOPE flip). Runs against the local dev stack.
 */
import { chromium } from "@playwright/test";

const BASE = process.env.PLAYWRIGHT_BASE_URL || "http://localhost:3000";
const EMAIL = process.env.E2E_DEMO_EMAIL || "demo@ledgersg.sg";
const PASSWORD = process.env.E2E_DEMO_PASSWORD || "demo1234pass";

async function main() {
  const browser = await chromium.launch();
  const page = await browser.newPage({
    viewport: { width: 1440, height: 900 },
    locale: "en-SG",
    timezoneId: "Asia/Singapore",
  });
  await page.goto(`${BASE}/login`, { waitUntil: "networkidle" });
  await page.getByLabel(/email/i).first().fill(EMAIL);
  await page.getByLabel(/password/i).first().fill(PASSWORD);
  await page.getByRole("button", { name: /sign in|log in/i }).first().click();
  await page.waitForURL(/dashboard/, { timeout: 30000 });

  await page.goto(`${BASE}/reports/`, { waitUntil: "networkidle" });
  await page.getByRole("tab", { name: /gst f5/i }).click();
  const coverage = page.getByRole("button", { name: /^Coverage$/ }).first();
  await coverage.click({ timeout: 15000 });
  await page.waitForTimeout(1000);

  const checks: Array<[string, () => Promise<boolean>]> = [
    ["the dialog title renders", () => page.getByText("GST InvoiceNow coverage").isVisible()],
    ["the direction select renders", () => page.getByLabel(/Direction/i).isVisible()],
    ["the document-type select renders", () => page.getByLabel(/Document type/i).isVisible()],
    ["the supply-type select renders", () => page.getByLabel(/Supply type/i).isVisible()],
    ["the date input renders", () => page.getByLabel(/Document date/i).isVisible()],
    ["the counterparty fallback placeholder renders", () =>
      page.getByLabel(/Counterparty name/i).isVisible()],
    ["the return status disclosure renders (DRAFT/COMPUTED class)", () =>
      page.getByText(/declaration is your assertion of intent/i).isVisible()],
  ];
  for (const [name, fn] of checks) {
    console.log(`${(await fn()) ? "PASS" : "FAIL"} — ${name}`);
  }

  // the OUT_OF_SCOPE flip — the exclusion-reason input appears
  await page.getByLabel(/Supply type/i).selectOption("OUT_OF_SCOPE");
  const reasonVisible = await page.getByLabel(/Exclusion reason/i).isVisible();
  console.log(`${reasonVisible ? "PASS" : "FAIL"} — the exclusion-reason input appears on OUT_OF_SCOPE`);
  const gstDisabled = await page.getByLabel(/GST amount/i).isDisabled();
  console.log(`${gstDisabled ? "PASS" : "FAIL"} — the GST input disabled for OUT_OF_SCOPE`);

  await browser.close();
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
