import { chromium } from 'playwright';

// P341: any deploy (the Cloudflare mirror by default; the Hostinger demo,
// a local dev server) — `LEDGERSG_WEB_BASE=http://localhost:3000`.
const base = process.env.LEDGERSG_WEB_BASE || 'https://ledgersg.jesspete.shop';
const email = process.env.E2E_DEMO_EMAIL;
const password = process.env.E2E_DEMO_PASSWORD;
if (!email || !password) throw new Error('E2E_DEMO_EMAIL and E2E_DEMO_PASSWORD are required');

const browser = await chromium.launch({ headless: true });
const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
const page = await context.newPage();
const events = [];
const responses = [];
page.on('pageerror', (error) => events.push({ type: 'pageerror', message: error.message.slice(0, 300) }));
page.on('console', (message) => {
  if (message.type() === 'error') events.push({ type: 'console', message: message.text().slice(0, 300) });
});
page.on('response', (response) => {
  const url = new URL(response.url());
  // P344: the loopback names are the same stack — the local web app
  // calls localhost:8000 while a runner may pass 127.0.0.1.
  const apiHost = (process.env.LEDGERSG_API_HOST || 'ledgersg-api.jesspete.shop').replace(/^https?:\/\//, '');
  const loopback = new Set(['localhost', '127.0.0.1', '[::1]']);
  const apiMatch =
    url.hostname === apiHost ||
    (loopback.has(apiHost) && loopback.has(url.hostname));
  if (apiMatch && url.pathname.startsWith('/api/')) {
    responses.push({ method: response.request().method(), path: url.pathname, status: response.status() });
  }
});
const result = { checks: [], events, responses };
const check = (name, passed, detail = null) => result.checks.push({ name, passed, detail });
try {
  const root = await page.goto(`${base}/login/`, { waitUntil: 'domcontentloaded', timeout: 45000 });
  check('login document renders', root?.status() === 200, { status: root?.status(), path: new URL(page.url()).pathname });
  await page.waitForTimeout(5000);
  await page.getByLabel(/email/i).fill(email);
  await page.getByLabel(/password/i).fill(password);
  await page.screenshot({ path: '/tmp/ledgersg-audit-login.png', fullPage: true });
  await page.getByRole('button', { name: /^sign in$/i }).click();
  await page.waitForTimeout(10000);
  const afterLoginPath = new URL(page.url()).pathname;
  const bodyText = (await page.locator('body').innerText()).replace(/\s+/g, ' ').slice(0, 700);
  check('credential submission outcome', afterLoginPath.startsWith('/dashboard'), { path: afterLoginPath, body: bodyText });
  await page.screenshot({ path: '/tmp/ledgersg-audit-after-login.png', fullPage: true });
  if (afterLoginPath.startsWith('/dashboard')) {
    await page.reload({ waitUntil: 'domcontentloaded', timeout: 45000 });
    await page.waitForTimeout(4000);
    check('reload preserves session', new URL(page.url()).pathname.startsWith('/dashboard'), { path: new URL(page.url()).pathname });
    await page.goto(`${base}/reports/`, { waitUntil: 'domcontentloaded', timeout: 45000 });
    await page.waitForTimeout(4000);
    check('reports route renders', new URL(page.url()).pathname.startsWith('/reports'), { heading: await page.locator('h1').first().textContent().catch(() => null) });
    await page.goto(`${base}/invoices/`, { waitUntil: 'domcontentloaded', timeout: 45000 });
    await page.waitForTimeout(4000);
    check('invoices route renders', new URL(page.url()).pathname.startsWith('/invoices'), { rows: await page.locator('tbody tr').count() });
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.waitForTimeout(1000);
    const logout = page.getByRole('button', { name: /^log out$/i }).first();
    if (await logout.count()) {
      await logout.click();
      await page.waitForTimeout(4000);
      check('logout returns to login', new URL(page.url()).pathname.startsWith('/login'), { path: new URL(page.url()).pathname });
      await page.reload({ waitUntil: 'domcontentloaded', timeout: 45000 });
      await page.waitForTimeout(3000);
      check('logged-out session does not resurrect on reload', new URL(page.url()).pathname.startsWith('/login'), { path: new URL(page.url()).pathname });
    } else {
      check('logout affordance is available', false, { buttons: await page.getByRole('button').allTextContents() });
    }
  }
  check('no uncaught page errors', !events.some((event) => event.type === 'pageerror'), events.filter((event) => event.type === 'pageerror'));
} catch (error) {
  result.fatal = error instanceof Error ? error.message.slice(0, 600) : String(error).slice(0, 600);
} finally {
  console.log(JSON.stringify(result, null, 2));
  await browser.close();
}
