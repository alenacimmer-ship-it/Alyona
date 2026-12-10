// Перевіряє, чи весь текст сторіс у безпечній зоні Instagram.
// Безпечна зона 1080×1920: зверху 270px (аватар, прогрес), знизу 340px (поле відповіді), з боків по 60px.
// Запуск: node creatives/check-safe.js   (з --guides зберігає PNG з накладеними межами)
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const SAFE = { top: 270, bottom: 1920 - 340, left: 60, right: 1080 - 60 };
// Межі, які клієнт задав вручну для окремих креативів
const OVERRIDE = { 'kindergarten-premium.html': { top: 180, bottom: 1720 } };
const files = ['stories.html', 'home-fitness.html', 'home-fitness-price.html', 'kindergarten.html', 'kindergarten-premium.html'];
const guides = process.argv.includes('--guides');

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1200, height: 2000 } });
  let total = 0;
  for (const f of files) {
    await page.goto('file://' + path.join(__dirname, f));
    await page.evaluate(() => document.fonts.ready);
    const Z = { ...SAFE, ...(OVERRIDE[f] || {}) };
    const res = await page.evaluate((SAFE) => {
      const out = [];
      document.querySelectorAll('.story').forEach((story) => {
        const sb = story.getBoundingClientRect();
        const els = [...story.querySelectorAll('*')].filter((el) =>
          [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()) || el.classList.contains('btn') || el.classList.contains('badge'));
        for (const el of els) {
          // ширина/висота за реальним текстом (Range), а не за блоком
          const r = document.createRange(); r.selectNodeContents(el);
          let b = el.classList.contains('btn') || el.classList.contains('badge') || getComputedStyle(el).backgroundColor !== 'rgba(0, 0, 0, 0)'
            ? el.getBoundingClientRect() : r.getBoundingClientRect();
          const x1 = b.left - sb.left, y1 = b.top - sb.top, x2 = b.right - sb.left, y2 = b.bottom - sb.top;
          const bad = [];
          if (y1 < SAFE.top) bad.push(`top ${Math.round(y1)}`);
          if (y2 > SAFE.bottom) bad.push(`bottom ${Math.round(y2)}`);
          if (x1 < SAFE.left) bad.push(`left ${Math.round(x1)}`);
          if (x2 > SAFE.right) bad.push(`right ${Math.round(x2)}`);
          if (bad.length) out.push(`${story.id}: "${el.textContent.trim().slice(0, 30)}" → ${bad.join(', ')}`);
        }
      });
      return out;
    }, Z);
    res.forEach((l) => console.log(f, l));
    total += res.length;
    if (guides) {
      await page.evaluate((SAFE) => {
        document.querySelectorAll('.story').forEach((s) => {
          const g = document.createElement('div');
          g.style.cssText = `position:absolute;z-index:99;left:${SAFE.left}px;top:${SAFE.top}px;width:${SAFE.right - SAFE.left}px;height:${SAFE.bottom - SAFE.top}px;outline:4px dashed #00e5ff;pointer-events:none`;
          s.appendChild(g);
        });
      }, SAFE);
      const dir = path.join(__dirname, 'guides'); fs.mkdirSync(dir, { recursive: true });
      for (const s of await page.locator('.story').all()) {
        const id = await s.getAttribute('id');
        await s.screenshot({ path: path.join(dir, `${f.replace('.html', '')}-${id}.png`) });
      }
    }
  }
  console.log(total ? `\n${total} порушень` : 'Усе в безпечній зоні ✓');
  await browser.close();
  process.exit(total ? 1 : 0);
})();
