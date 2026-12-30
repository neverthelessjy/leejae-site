// node render.js <저장 폴더> : 카드마다 1080×1350 PNG를 만들고 넘침을 검사한다.
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const out = process.argv[2] || '.';
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1400 } });
  await p.goto('file://' + path.join(__dirname, 'cards.html'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  console.log(await p.evaluate(() => ({
    fonts: [...new Set([...document.fonts].filter(f => f.status == 'loaded').map(f => f.family))],
    over: [...document.querySelectorAll('.card')].filter(c => c.scrollHeight > c.clientHeight || c.scrollWidth > c.clientWidth).map(c => c.id)
  })));
  let i = 1;
  for (const c of await p.$$('.card')) await c.screenshot({ path: path.join(out, `atoz-insta-${i++}.png`) });
  await b.close();
})();
