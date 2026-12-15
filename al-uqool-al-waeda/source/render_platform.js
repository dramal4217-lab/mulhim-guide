// Renders platform screens and a laptop + phone device scene.
// usage: node render_platform.js <platform.html> <outdir>
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const [src, out] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1500, height: 2800 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(src));
  await p.evaluate(() => document.fonts.ready);
  for (const id of ['dashboard', 'experts', 'phone'])
    await (await p.$('#' + id)).screenshot({ path: path.join(out, `screen_${id}.png`) });
  const img = f => 'data:image/png;base64,' + fs.readFileSync(path.join(out, f)).toString('base64');
  const scene = (main, file) => `<html><body style="margin:0;background:transparent;font-family:'IBM Plex Sans Arabic'">
  <div style="position:relative;width:1800px;height:1040px">
   <div style="position:absolute;left:30px;top:40px;width:1300px;">
     <div style="background:#1b1f1d;border-radius:34px 34px 0 0;padding:26px 26px 30px;box-shadow:0 40px 80px rgba(10,30,25,.35)">
       <img src="${img(main)}" style="width:100%;display:block;border-radius:6px"></div>
     <div style="height:34px;background:linear-gradient(#d9d6cf,#a9a59c);border-radius:0 0 30px 30px;margin:0 -60px;position:relative">
       <div style="position:absolute;left:50%;top:0;width:220px;height:12px;margin-left:-110px;background:#8f8b83;border-radius:0 0 12px 12px"></div></div>
   </div>
   <div style="position:absolute;right:30px;top:170px;width:360px;background:#121514;border-radius:58px;padding:16px;box-shadow:0 40px 70px rgba(10,30,25,.4)">
     <img src="${img('screen_phone.png')}" style="width:100%;display:block;border-radius:44px"></div>
  </div></body></html>`;
  const s = await b.newPage({ viewport: { width: 1800, height: 1040 }, deviceScaleFactor: 1.2 });
  for (const [m, f] of [['screen_dashboard.png', 'mock_scene.png'], ['screen_experts.png', 'mock_scene2.png']]) {
    await s.setContent(scene(m)); await s.waitForTimeout(300);
    await s.screenshot({ path: path.join(out, f), omitBackground: true });
  }
  await b.close(); console.log('platform rendered');
})();
