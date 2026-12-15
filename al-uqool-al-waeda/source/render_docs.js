// Render every .html in a folder to PDF (CSS page size honoured).
// usage: node render_docs.js <dir> <outdir>
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [dir, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.html'))) {
    await p.goto('file://' + path.resolve(dir, f));
    await p.evaluate(() => document.fonts.ready);
    await p.pdf({ path: path.join(out, f.replace('.html', '.pdf')), preferCSSPageSize: true, printBackground: true });
    console.log('pdf', f);
  }
  await b.close();
})();
