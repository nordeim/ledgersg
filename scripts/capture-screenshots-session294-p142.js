#!/usr/bin/env node
// P142 sprint surface capture — the login page's PASSWORDLESS alternate
// submit (the "Use a passkey instead" button on the REAL dev stack). No
// state is mutated: the button renders on the plain login page; the
// ceremony is never driven (no passkey exists on the demo pair — the
// decoy begin would die client-side; the surface under capture is the
// affordance itself).
const SESSION = "294";
const NUM = 1464;
const { chromium } = require(
  require("path").join(__dirname, "..", "apps", "web", "node_modules", "@playwright", "test")
);
const path = require("path");
const OUT = path.join(__dirname, "..", "docs", "screenshots");

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
  try {
    await page.goto("http://localhost:3000/login", { waitUntil: "networkidle" });
    await page.getByLabel(/email/i).fill("demo@ledgersg.sg");
    const button = page.getByRole("button", { name: /use a passkey instead/i });
    await button.waitFor({ state: "visible", timeout: 15000 });
    // the DOM truth: the alternate submit is present, enabled, and the
    // password field remains the primary path's own control
    if (!(await button.isEnabled())) {
      throw new Error("DOM truth failed — the passwordless button is disabled");
    }
    const primary = page.getByRole("button", { name: /^sign in$/i });
    if (!(await primary.isVisible())) {
      throw new Error("DOM truth failed — the primary Sign In button is missing");
    }
    const file = path.join(OUT, `${NUM}_login_passwordless_submit_session${SESSION}.png`);
    await page.screenshot({ path: file, fullPage: false });
    console.log(`[capture] ${path.basename(file)} — the passwordless alternate submit rendered`);
  } finally {
    await browser.close();
  }
  console.log("DONE — the sprint surface captured (no state mutated)");
})();
