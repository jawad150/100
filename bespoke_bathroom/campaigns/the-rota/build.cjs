// Builds the end card and the PDF. Run: node build.cjs
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const R = path.join(__dirname, '../..');
const b64 = (f, m) => `data:${m};base64,${fs.readFileSync(path.join(R, f)).toString('base64')}`;
const F = 'node_modules/@fontsource/';
const fonts = [['Cormorant', 600, F + 'cormorant-garamond/files/cormorant-garamond-latin-600-normal.woff2'], ['Inter', 400, F + 'inter/files/inter-latin-400-normal.woff2'], ['Inter', 600, F + 'inter/files/inter-latin-600-normal.woff2']]
  .map(([n, w, f]) => `@font-face{font-family:${n};font-weight:${w};src:url(${b64(f, 'font/woff2')})}`).join('');
const logo = b64('public/assets/logo-on-dark.png', 'image/png');
const prompt = fs.readFileSync(path.join(__dirname, 'prompt.txt'), 'utf8').trim();
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const card = `<style>${fonts}*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;background:#081c26;color:#f5f2ed;text-align:center;font-family:Inter;padding-top:330px}
img{width:560px}h1{font:600 150px/1 Cormorant;margin:110px 60px 34px;font-variant-numeric:lining-nums}p{font-size:46px;color:#e4c99b}b{display:inline-block;margin-top:80px;background:#c5a16b;color:#081c26;font-weight:600;font-size:50px;padding:34px 50px;border-radius:20px}</style>
<img src="${logo}"><h1>Get your own.</h1><p>Design yours in 3D, free</p><b>bespokebathroomsuk.co.uk</b>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(card); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(__dirname, 'end-card.png') });
  const doc = `<!doctype html><html lang="en-GB"><title>The Rota: reel idea and prompt</title><style>${fonts}
@page{size:A4;margin:16mm 17mm}*{box-sizing:border-box}body{margin:0;color:#16242b;font:10.2pt/1.5 Inter}h1,h2{font-family:Cormorant;font-weight:600;color:#081c26;line-height:1.05;margin:0}h1{font-size:40pt}h2{font-size:19pt;margin:0 0 6px}p{margin:0 0 8px}a{color:#174a5c}
.top{display:grid;grid-template-columns:1fr 47mm;gap:10mm;align-items:start}.top img{width:100%;border-radius:8px;display:block}.top small{display:block;margin-top:5px;color:#5e6a6f;font-size:8.5pt}
.lead{font-size:12.5pt;margin:8px 0 16px}.hook{background:#081c26;color:#f5f2ed;padding:12px 16px;border-radius:8px;margin:0 0 18px}.hook q{display:block;font:600 19pt/1.15 Cormorant;color:#e4c99b;margin-top:2px}
section{margin-top:18px;break-inside:avoid}ul{margin:0;padding-left:16px}li{margin-bottom:4px}.new{break-before:page;break-inside:auto;margin:0}pre{white-space:pre-wrap;font:9.4pt/1.48 Inter;background:#f3efe8;border-radius:8px;padding:14px 16px;margin:8px 0 0}</style>
<div class="top"><div><h1>The Rota</h1><p class="lead">A whole street in dressing gowns, queuing to use one neighbour's new bathroom.</p>
<div class="hook">On screen for the first 2 seconds<q>Our neighbour got a new bathroom.</q></div>
<h2>Why it could travel</h2><p>The first picture makes no sense until the queue appears. It works with the sound off, and people will tag their neighbours.</p></div>
<div><img src="data:image/png;base64,${fs.readFileSync(path.join(__dirname, 'end-card.png')).toString('base64')}"><small>End card: add for the last 2 to 3 seconds, after the video.</small></div></div>
<section><h2>Higgsfield settings</h2><ul><li>Seedance 2.5, or 2.6 if you see it</li><li>15 seconds, 9:16, 720p, sound on</li><li>Attach your finished new bathroom image as @Image1</li><li>If the queue comes out messy, change six neighbours to four</li></ul></section>
<section><h2>Text to add in the edit</h2><ul><li><b>0 to 2 seconds:</b> Our neighbour got a new bathroom.</li><li><b>End card:</b> Get your own. Design yours in 3D, free. <a href="https://bespokebathroomsuk.co.uk">bespokebathroomsuk.co.uk</a></li></ul></section>
<section><h2>Caption</h2><p>Tag the neighbour who'd be first in the queue.<br>Design your own bathroom in 3D, free: <a href="https://bespokebathroomsuk.co.uk">bespokebathroomsuk.co.uk</a></p></section>
<section class="new"><h2>Video prompt</h2><pre>${esc(prompt)}</pre></section></html>`;
  await p.setContent(doc); await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: path.join(__dirname, 'the-rota-reel.pdf'), preferCSSPageSize: true, printBackground: true });
  await b.close();
})();
