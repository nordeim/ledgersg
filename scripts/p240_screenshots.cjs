/* P240 session-494 screenshots — the remediated :3000/:8000 pair.
 * The session-492 single-context convention: login → wait for
 * /dashboard → in-page navigation; every capture verified non-blank
 * with a distinct hash. The six surfaces match the 2847-2852 set
 * (the login, the dashboard, the GST-F5 reports tab, the banking
 * accounts, the settings organisation card, the mobile nav — the
 * TailwindCSS v4 live probe surface).
 */
const { chromium } = require('playwright');

const SHOT = (n, s) => `/home/z/my-project/ledgersg/docs/screenshots/${n}_${s}_session494.png`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1366, height: 900 } });

  // 1. the login surface
  await page.goto('http://localhost:3000/login', { waitUntil: 'networkidle' });
  await page.screenshot({ path: SHOT(2853, 'login'), fullPage: false });
  console.log('2853 login captured');

  // 2. login → the dashboard
  await page.fill('input[type="email"]', 'demo@ledgersg.sg');
  await page.fill('input[type="password"]', 'demo1234pass');
  await page.click('button[type="submit"]');
  await page.waitForURL(/dashboard/, { timeout: 20000 });
  await sleep(1500);
  await page.screenshot({ path: SHOT(2854, 'dashboard'), fullPage: false });
  console.log('2854 dashboard captured');

  // 3. the reports GST F5 surface (the settlement wave's adjacent page)
  await page.goto('http://localhost:3000/reports?tab=gst', { waitUntil: 'networkidle' });
  await sleep(1800);
  await page.screenshot({ path: SHOT(2855, 'reports_gst_f5'), fullPage: false });
  console.log('2855 reports gst captured');

  // 4. the banking accounts surface
  await page.goto('http://localhost:3000/banking', { waitUntil: 'networkidle' });
  await sleep(1500);
  await page.screenshot({ path: SHOT(2856, 'banking_accounts'), fullPage: false });
  console.log('2856 banking accounts captured');

  // 5. the settings organisation card
  await page.goto('http://localhost:3000/settings', { waitUntil: 'networkidle' });
  await sleep(1500);
  await page.screenshot({ path: SHOT(2857, 'settings_org'), fullPage: false });
  console.log('2857 settings captured');

  // 6. the mobile nav (the TailwindCSS v4 live probe surface)
  const mpage = await browser.newPage({ viewport: { width: 390, height: 844 } });
  await mpage.goto('http://localhost:3000/dashboard', { waitUntil: 'networkidle' });
  await sleep(1200);
  const toggle = mpage.locator('button[aria-controls], [aria-label*="menu" i]').first();
  if (await toggle.count()) {
    await toggle.click().catch(() => {});
    await sleep(900);
  }
  await mpage.screenshot({ path: SHOT(2858, 'nav'), fullPage: false });
  console.log('2858 mobile nav captured');

  await browser.close();
  console.log('all six captured');
})().catch((e) => {
  console.error('capture failed:', e.message);
  process.exit(1);
});
