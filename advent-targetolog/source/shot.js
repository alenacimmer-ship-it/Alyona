const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1080, height: 1350}});
  await p.goto('file://' + __dirname + '/carousel.html', {waitUntil: 'networkidle'});
  await p.evaluate(() => document.fonts.ready);
  const s = await p.$$('section.slide');
  for (let i = 0; i < s.length; i++) {
    await s[i].screenshot({path: __dirname + '/out/slide_' + String(i + 1).padStart(2, '0') + '.png'});
  }
  await b.close();
})();
