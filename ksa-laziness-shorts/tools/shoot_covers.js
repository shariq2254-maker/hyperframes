const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const pages = JSON.parse(fs.readFileSync(process.argv[2]));
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  for (const [n, html] of pages) { await p.setContent(html); await p.evaluate(() => document.fonts.ready);
    const [v, nn] = n.split('-'); await p.screenshot({ path: `${process.argv[3]}/${v === 'series' ? 'With series' : 'Without series'}/${v === 'series' ? 'Laziness Series - Part ' + nn : nn} - Cover.jpg`, type: 'jpeg', quality: 92 }); }
  await b.close();
})();
