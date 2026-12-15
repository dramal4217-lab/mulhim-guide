// Render the first page (cover) of a doc HTML to a PNG for the Word version.
// usage: node render_cover.js <doc.html> <out.png>
const { chromium } = require('playwright');
(async () => {
  const [src, out] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 2.5 });
  await page.goto('file://' + require('path').resolve(src));
  await page.evaluate(() => document.fonts.ready);
  await page.locator('body > div').first().screenshot({ path: out });
  await browser.close();
})();
