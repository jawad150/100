"""Content plan for the BMHC "Mosque visit: Do's vs Don'ts" carousel (idea from the user's Pinterest reference
pin.it/56Kt6vAyX). -> reel/bmhc/mosque_visit_dos_donts/BMHC_mosque_visit_dos_donts_content.pdf"""
import os, base64, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FON = f'{ROOT}/workspace_sol/fonts'
OUT = f'{ROOT}/reel/bmhc/mosque_visit_dos_donts'


def b64(p, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def ff(w):
    return f"@font-face{{font-family:Inter;font-weight:{w};src:url({b64(f'{FON}/Inter-{w}.ttf', 'font/ttf')})}}"


SLIDES = [
    ('1', 'Cover', 'MOSQUE VISIT · DO\'S VS DON\'TS',
     'Ink linen ground with the logo\'s building line art as a faint watermark. "MOSQUE VISIT" in Inter ExtraBold caps; "DO\'S" in lime and "DON\'TS" in white, tilted like stickers, with two 3D silver letter beads spelling VS between them. Two tilted photo cards with mist frames: the BMHC building in autumn with a taped polaroid of shoes on a rack; a prayer hall with a taped polaroid and a film strip. SUNNAH tag top-left, @thebmhc top-right, four bars along the foot.'),
    ('2', '01 · At the door', 'DO take your shoes off · DON\'T walk in front of someone praying',
     'DO: Take your shoes off before the prayer area. DON\'T: Walk in front of someone who is praying (Sahih al-Bukhari 510). WHY: Shoes off keeps the prayer space clean. If someone is praying, pass behind them.'),
    ('3', '02 · What to wear', 'DO dress modestly · DON\'T stress about it',
     'DO: Wear loose clothes that cover your arms and legs. Women, bring a scarf for the prayer hall. DON\'T: Stress about getting it perfect. If you are unsure, just ask. WHY: Modest, comfortable and relaxed is all you need.'),
    ('4', '03 · Phones & photos', 'DO go silent · DON\'T photograph people praying',
     'DO: Switch your phone to silent before you go in. DON\'T: Photograph people praying without asking first. WHY: Prayer is personal. A quiet phone and a quick "may I?" go a long way.'),
    ('5', '04 · Before you sit', 'DO pray two rakʿahs · DON\'T bring the garlic',
     'DO: If you are Muslim, pray two rakʿahs when you arrive, before you sit down (Sahih al-Bukhari 444). DON\'T: Come straight from a raw garlic or onion lunch (Sahih al-Bukhari 855). WHY: Both of these come straight from the Sunnah.'),
    ('6', 'Call to action', 'ALL WELCOME.',
     '"First time visiting a mosque? You\'ll be fine." Three taped polaroids of the BMHC building (snow, the tower, autumn). One call to action: SAVE THIS FOR YOUR VISIT. The BMHC logo reversed on ink, then Whalley Range, Manchester · bmhc.org.uk.'),
]
rows = ''.join(f'<tr><td class=n>{n}</td><td><b>{t}</b><br><span class=h>{h}</span></td><td>{d}</td></tr>' for n, t, h, d in SLIDES)
html = f'''<!doctype html><html><head><meta charset=utf-8><style>
{ff(400)}{ff(500)}{ff(700)}{ff(800)}{ff(900)}
@page{{size:A4;margin:15mm}}
body{{font-family:Inter;color:#0B0B0B;font-size:10pt;margin:0}}
.bars{{display:flex;height:4mm;border-radius:1mm;overflow:hidden;margin:3mm 0 6mm}} .bars i{{flex:1}}
h1{{font-weight:900;font-size:30pt;margin:2mm 0;line-height:1.0}} h1 span{{background:#69FF00;padding:0 2mm}}
.k{{font-weight:800;letter-spacing:.14em;font-size:8.5pt;color:#5C5C5C}}
h2{{font-weight:900;font-size:14pt;margin:7mm 0 3mm}}
p{{line-height:1.55;margin:0 0 2.5mm}}
table{{width:100%;border-collapse:collapse}} td{{border-bottom:1px solid #E9E6DF;padding:3mm 2mm;vertical-align:top;line-height:1.45}}
td.n{{font-weight:900;font-size:18pt;width:10mm}} .h{{color:#5C5C5C}}
.box{{background:#0B0B0B;color:#fff;border-radius:3mm;padding:4mm 5mm;line-height:1.55}} .box b{{color:#69FF00}}
.cap{{background:#F6F5F1;border-left:1.5mm solid #69FF00;padding:3.5mm 4.5mm;border-radius:0 2mm 2mm 0;line-height:1.55}}
.top{{display:flex;gap:6mm;align-items:flex-start}} .top img{{width:44mm;border-radius:2mm}} .small{{font-size:8pt;color:#5C5C5C}}
</style></head><body>
<div class=k>BMHC · INSTAGRAM CAROUSEL · CONTENT PLAN · PILLAR: SUNNAH DAILY HABITS</div>
<h1>Mosque visit: <span>Do's</span> vs Don'ts</h1>
<div class=bars><i style="background:#E60585"></i><i style="background:#2DC892"></i><i style="background:#FF4200"></i><i style="background:#69FF00"></i></div>
<div class=top><div>
<p>A six-slide carousel (4:5, 1080 × 1350, static JPGs plus moving MP4s). The idea comes from your reference: a scrapbook "Do's vs Don'ts" cover on a fabric ground, tilted photo cards with cream frames, taped polaroids, a film strip and silver letter beads spelling VS.</p>
<p><b>For BMHC</b> it becomes a friendly guide to visiting a mosque, for first-time visitors, neighbours of other faiths and young Muslims alike. Four topics, each with one Do and one Don't, a short why, and a hadith source where the advice comes from the Sunnah.</p>
</div><div><img src="{b64(f'{ROOT}/workspace_collage/reference.jpg', 'image/jpeg')}"><div class=small>Your reference</div></div></div>
<h2>Slide by slide</h2>
<table>{rows}</table>
<h2>Brand and logo theme</h2>
<div class=box><b>Logo theme:</b> ink and white like the reversed logo, the building line art as a watermark, the four bars (magenta, teal, orange, lime, fixed order) on every slide, and the full reversed logo on the last slide.<br><br>
<b>BMHC guide:</b> Inter only (ExtraBold caps headlines, Bold body, Medium sources) · one pillar colour, lime, carrying ink text or used as text on ink (both approved pairings) · SUNNAH tag top-left · one call to action · every hadith with collection and number · no identifiable under-18s · no faces of anyone praying.</div>
<h2>Sources (a second person to check before posting)</h2>
<p>Sahih al-Bukhari 510 (passing in front of someone praying) · Sahih al-Bukhari 444 (two rakʿahs on entering, before sitting) · Sahih al-Bukhari 855 (raw garlic and onion; also Sahih Muslim 564). The other points are general visiting etiquette. Please confirm anything specific to the BMHC prayer hall (for example scarves for visitors) before posting.</p>
<p class=small>Images: the building photos are BMHC's own (bmhc.org.uk). The detail photos (shoes, prayer hall, outfit, scarf, phone, camera, prayer mat, garlic) are AI-generated illustrations (ElevenLabs, Seedream 5 Pro) with no faces. The VS beads are a 3D render.</p>
<h2>Caption</h2>
<div class=cap>Visiting a mosque for the first time? Here are the simple do's and don'ts, from shoes and clothes to phones, photos and one very important rule about garlic. Save this for your visit and share it with someone who's coming along. All welcome. 📍 British Muslim Heritage Centre, Whalley Range<br><br>#MosqueVisit #BritishMuslimHeritage #Manchester #WhalleyRange #BMHC</div>
</body></html>'''
open(f'{OUT}/content.html', 'w').write(html)
js = f"""const {{ chromium }} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage();
await p.goto('file://{OUT}/content.html'); await p.waitForTimeout(600);
await p.pdf({{ path: '{OUT}/BMHC_mosque_visit_dos_donts_content.pdf', format: 'A4', printBackground: true,
  margin: {{ top: '15mm', bottom: '15mm', left: '15mm', right: '15mm' }} }});
await b.close(); }})();"""
subprocess.run(['node', '-e', js], check=True)
os.remove(f'{OUT}/content.html')
print('pdf written')
