// Screenshots brand pages into ../branding; logo-* pages get a transparent PNG.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const out = path.join(__dirname, '..', 'branding'); const b = await chromium.launch();
  for (const f of fs.readdirSync(__dirname).filter(f => /^(logo|brand)-.*\.html$/.test(f))) {
    const [w, h] = f.match(/(\d+)x(\d+)/).slice(1).map(Number);
    const p = await b.newPage({ viewport: { width: w, height: h } });
    await p.goto('file://' + path.join(__dirname, f)); await p.waitForTimeout(700);
    const png = f.startsWith('logo-');
    await p.screenshot({ path: path.join(out, f.replace('.html', png ? '.png' : '.jpg')), type: png ? 'png' : 'jpeg', ...(png ? { omitBackground: true } : { quality: 92 }) });
    console.log(f);
  }
  await b.close();
})();
