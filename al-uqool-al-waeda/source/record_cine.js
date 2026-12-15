// Frame-accurate capture of the cinematic HTML.
// usage: node record_cine.js <cinematic.html> <outdir> <fps|"snap"> [times...]
//   fps mode : writes f_00000.jpg … for the whole timeline
//   snap mode: writes one PNG per given time (seconds) for review
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [src, out, mode, ...times] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + path.resolve(src) + '?video=1');
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(500);
  const total = await p.evaluate(() => window.TOTAL);
  if (mode === 'snap') {
    for (const t of times) {
      await p.evaluate(t => window.seek(t), +t);
      await p.screenshot({ path: path.join(out, `snap_${String(t).padStart(6, '0')}.png`) });
    }
  } else {
    const fps = +mode, n = Math.ceil(total * fps);
    const a0 = times.length ? +times[0] : 0, a1 = times.length > 1 ? Math.min(n, +times[1]) : n;
    for (let i = a0; i < a1; i++) {
      await p.evaluate(t => window.seek(t), i / fps);
      await p.screenshot({ path: path.join(out, `f_${String(i).padStart(5, '0')}.jpg`), type: 'jpeg', quality: 90 });
      if (i % 100 === 0) console.log('frame', i, '/', n);
    }
  }
  console.log('total', total);
  await b.close();
})();
