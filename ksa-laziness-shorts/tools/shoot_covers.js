const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const pages = JSON.parse(fs.readFileSync(process.argv[2]));
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  for (const [n, html] of pages) { await p.setContent(html); await p.evaluate(() => document.fonts.ready);
    const nn = String(n).padStart(2, '0'); await p.screenshot({ path: `${process.argv[3]}/Laziness Series - Part ${nn} - Cover.jpg`, type: 'jpeg', quality: 92 }); }
  await b.close();
})();
