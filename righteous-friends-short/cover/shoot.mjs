// Reads cover page paths from stdin and saves each as a 1080x1920 JPEG beside it.
import { readFileSync, unlinkSync } from "node:fs";
import { createRequire } from "node:module";
const { chromium } = createRequire(import.meta.url)("playwright");
const paths = readFileSync(0, "utf8").split("\n").filter(Boolean);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
for (const p of paths) {
  await page.goto("file://" + p);
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  const out = p.replace(/\.cover-(\w+)\.html$/, "cover-$1.jpg");
  await page.screenshot({ path: out, type: "jpeg", quality: 92 });
  unlinkSync(p);
  console.log("wrote", out);
}
await browser.close();
