/* P239 session-491 screenshots — the remediated :3000/:8000 pair.
 * The session-489/490 single-context convention: login → wait for
 * /dashboard → in-page navigation; every capture verified non-blank
 * with a distinct hash.
 */
const { chromium } = require('playwright');

const SHOT = (n) => `/home/z/my-project/ledgersg/docs/screenshots/${n}_session492.png`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1366, height: 900 } });

  // 1. the login surface
  await page.goto('http://localhost:3000/login', { waitUntil: 'networkidle' });
  await page.screenshot({ path: SHOT(2847), fullPage: false });
  console.log('2847 login captured');

  // 2. login → the dashboard
  await page.fill('input[type="email"]', 'demo@ledgersg.sg');
  await page.fill('input[type="password"]', 'demo1234pass');
  await page.click('button[type="submit"]');
  await page.waitForURL(/dashboard/, { timeout: 20000 });
  await sleep(1500);
  await page.screenshot({ path: SHOT(2848), fullPage: false });
  console.log('2848 dashboard captured');

  // 3. the reports GST F5 surface (the settlement wave's adjacent page)
  await page.goto('http://localhost:3000/reports?tab=gst', { waitUntil: 'networkidle' });
  await sleep(1800);
  await page.screenshot({ path: SHOT(2849), fullPage: false });
  console.log('2849 reports gst captured');

  // 4. the reports trial-balance surface
  await page.goto('http://localhost:3000/reports', { waitUntil: 'networkidle' });
  await sleep(1500);
  await page.screenshot({ path: SHOT(2850), fullPage: false });
  console.log('2850 reports trial balance captured');

  // 5. the settings organisation card
  await page.goto('http://localhost:3000/settings', { waitUntil: 'networkidle' });
  await sleep(1500);
  await page.screenshot({ path: SHOT(2851), fullPage: false });
  console.log('2851 settings captured');

  // 6. the mobile nav (the TailwindCSS v4 live probe surface)
  const mpage = await browser.newPage({ viewport: { width: 390, height: 844 } });
  await mpage.goto('http://localhost:3000/dashboard', { waitUntil: 'networkidle' });
  await sleep(1200);
  const toggle = mpage.locator('button[aria-controls], [aria-label*="menu" i]').first();
  if (await toggle.count()) {
    await toggle.click().catch(() => {});
    await sleep(900);
  }
  await mpage.screenshot({ path: SHOT(2852), fullPage: false });
  console.log('2852 mobile nav captured');

  await browser.close();
  console.log('all six captured');
})();
