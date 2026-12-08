// Рендерить кожну сторіс у PNG 1080×1920: node creatives/render.js
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

(async () => {
  const out = path.join(__dirname, 'png');
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 2000 } });
  await page.goto('file://' + path.join(__dirname, 'stories.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(500);
  const names = {
    s1: '01-beauty-nails', s2: '02-coffee', s3: '03-fitness', s4: '04-real-estate',
    s5: '05-online-course', s6: '06-fashion', s7: '07-pizza', s8: '08-dental', cover: '00-highlight-cover',
  };
  for (const [id, name] of Object.entries(names)) {
    await page.locator('#' + id).screenshot({ path: path.join(out, name + '.png') });
    console.log('ok', name);
  }
  await browser.close();
})();
