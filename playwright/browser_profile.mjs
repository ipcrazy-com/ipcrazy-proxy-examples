/**
 * Playwright Chromium context routed through IPCrazy's Static ISP or Dynamic Residential gateway
 * with optional bandwidth-saving asset blocking (images/fonts/media).
 * Docs: https://docs.ipcrazy.com
 */
import 'dotenv/config';
import { chromium } from 'playwright';

const gateway = process.env.IPCRAZY_STATIC_USER
  ? {
      server: 'http://static.ipcrazy.com:6616',
      username: process.env.IPCRAZY_STATIC_USER,
      password: process.env.IPCRAZY_STATIC_PASS || '',
      label: 'Static ISP',
    }
  : {
      server: 'http://gate.ipcrazy.com:2000',
      username: process.env.IPCRAZY_DYNAMIC_USER || '',
      password: process.env.IPCRAZY_DYNAMIC_PASS || '',
      label: 'Dynamic Residential',
    };

if (!gateway.username || !gateway.password) {
  console.error('Configure IPCRAZY_STATIC_* or IPCRAZY_DYNAMIC_* in .env first.');
  process.exit(1);
}

const browser = await chromium.launch({ headless: true });

try {
  const context = await browser.newContext({
    proxy: {
      server: gateway.server,
      username: gateway.username,
      password: gateway.password,
    },
    locale: 'en-US',
    timezoneId: 'America/New_York',
  });

  // Drop heavy media/font assets on pay-by-GB workflows to cut bandwidth 60-80%
  await context.route('**/*', (route) => {
    const type = route.request().resourceType();
    if (['image', 'media', 'font'].includes(type)) {
      return route.abort();
    }
    return route.continue();
  });

  const page = await context.newPage();
  await page.goto('https://ipcrazy.com/api/v1/ip', { waitUntil: 'domcontentloaded', timeout: 25000 });
  const text = await page.locator('body').innerText();
  console.log(`[${gateway.label}] Verified browser exit:`, text.trim());
  await context.close();
} finally {
  await browser.close();
}
