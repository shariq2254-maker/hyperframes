// Screenshots each thumb-*.html at its own size.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const b = await chromium.launch();
  for (const f of fs.readdirSync(__dirname).filter(f => /^(thumb|poster)-.*\.html$/.test(f))) {
    const [w, h] = f.match(/(\d+)x(\d+)/).slice(1).map(Number);
    const p = await b.newPage({ viewport: { width: w, height: h } });
    await p.goto('file://' + path.join(__dirname, f)); await p.waitForTimeout(700);
    await p.screenshot({ path: path.join(__dirname, f.replace('.html', '.jpg')), type: 'jpeg', quality: 92 }); console.log(f);
  }
  await b.close();
})();
