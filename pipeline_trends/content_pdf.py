"""Content plan for the BMHC "Wellness trends aren't new" carousel (after the user's Pinterest reference pin.it/71xw9szdQ).
-> reel/bmhc/sunnah_trends_carousel/BMHC_sunnah_trends_carousel_content.pdf"""
import os, base64, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FON = f'{ROOT}/workspace_sol/fonts'
OUT = f'{ROOT}/reel/bmhc/sunnah_trends_carousel'
os.makedirs(OUT, exist_ok=True)


def b64(p, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def ff(w):
    return f"@font-face{{font-family:Inter;font-weight:{w};src:url({b64(f'{FON}/Inter-{w}.ttf', 'font/ttf')})}}"


THIN = "@font-face{font-family:InterD;font-weight:100;font-style:italic;src:url(%s)}" % b64('/usr/share/fonts/opentype/inter/InterDisplay-ThinItalic.otf', 'font/otf')

SLIDES = [
    ('1', 'Cover', '2026\'s biggest wellness trends aren\'t new',
     'Stone ground. A model in cream modest wear sits on the floor and points up at the headline. "2026\'S BIGGEST" small; "Wellness" huge in Inter Light with "Trends" in thin italic over it (our on-brand swap for the script word). "AREN\'T NEW" on the right. A strip of four photo tiles runs across her, each with a small lime label: 01 DIGITAL SUNSET, 02 THE 5AM CLUB, 03 MINDFUL EATING, 04 HABIT STREAKS. Below: "THEY\'VE SIMPLY FOUND" left, "NEW NAMES" right, the arrow, the four bars. Pillar tag SUNNAH top-left.'),
    ('2', 'Trend 01', 'Digital sunset = Early nights',
     'Big thin-italic "Digital sunset" with a lime strike through it, then "IT\'S CALLED EARLY NIGHTS" in ExtraBold caps on a lime block. Photo: phone face down on a bedside table in moonlight. Source card: "Allah\'s Apostle (ṣallā Allāhu ʿalayhi wa sallam) disliked to sleep before the ʿIshā\' prayer and to talk after it." Narrated by Abu Barza, Sahih al-Bukhari 568. ONE HABIT TONIGHT: Phone down after ʿIshā\'. Sleep early, wake for Fajr.'),
    ('3', 'Trend 02', 'The 5am club = Blessed early mornings',
     'Photo: sunrise over Manchester terraces, a lime mug on the sill. Source: "O Allah, bless my people in their early mornings." Sunan Abi Dawud 2606, graded sahih. ONE HABIT: Do your most important task straight after Fajr.'),
    ('4', 'Trend 03', 'Mindful eating = A third, a third, a third',
     'Photo: a simple meal with lots of space on the table. Source: "...one third of food, one third for drink and one third for air." Jami\' at-Tirmidhi 2380, graded sahih. ONE HABIT: Leave room. Stop before you feel full.'),
    ('5', 'Trend 04', 'Habit streaks = Small deeds, done daily',
     'Photo: a hand ticking a habit tracker beside a tasbih. Source: "The most beloved deed to Allah is the most regular and constant even if it were little." Sahih al-Bukhari 6464. ONE HABIT: Pick one small deed and keep it for 30 days.'),
    ('6', 'Call to action', 'Same habits. Deeper intention.',
     'The model returns. "Same habits." in Inter Light, "Deeper intention." in thin italic. "Which one will you try tonight? Tell us in the comments." A SAVE THIS tag, then "Learn the Sunnah with us at the British Muslim Heritage Centre, Whalley Range" and bmhc.org.uk. Colour logo on white panel and the four bars.'),
]

rows = ''.join(f'<tr><td class=n>{n}</td><td><b>{t}</b><br><span class=h>{h}</span></td><td>{d}</td></tr>' for n, t, h, d in SLIDES)
html = f'''<!doctype html><html><head><meta charset=utf-8><style>
{ff(400)}{ff(500)}{ff(700)}{ff(800)}{ff(900)}{THIN}
@page{{size:A4;margin:15mm}}
body{{font-family:Inter;color:#0B0B0B;font-size:10pt;margin:0}}
.bars{{display:flex;height:4mm;border-radius:1mm;overflow:hidden;margin:3mm 0 6mm}} .bars i{{flex:1}}
h1{{font-weight:300;font-size:34pt;margin:2mm 0;line-height:1.0}} h1 em{{font-family:InterD;font-weight:100;font-style:italic}}
h1 b{{font-weight:900;background:#69FF00;padding:0 2mm}}
.k{{font-weight:800;letter-spacing:.14em;font-size:8.5pt;color:#5C5C5C}}
h2{{font-weight:900;font-size:14pt;margin:7mm 0 3mm}}
p{{line-height:1.55;margin:0 0 2.5mm}}
table{{width:100%;border-collapse:collapse}} td{{border-bottom:1px solid #E9E6DF;padding:3mm 2mm;vertical-align:top;line-height:1.45}}
td.n{{font-weight:900;font-size:18pt;width:10mm}} .h{{color:#5C5C5C}}
.box{{background:#F6F5F1;border-radius:3mm;padding:4mm 5mm;line-height:1.55}}
.ink{{background:#0B0B0B;color:#fff}} .ink b{{color:#69FF00}}
.cap{{background:#F6F5F1;border-left:1.5mm solid #69FF00;padding:3.5mm 4.5mm;border-radius:0 2mm 2mm 0;line-height:1.55}}
.top{{display:flex;gap:6mm;align-items:flex-start}} .top img{{width:48mm;border-radius:2mm}} .small{{font-size:8pt;color:#5C5C5C}}
</style></head><body>
<div class=k>BMHC · INSTAGRAM CAROUSEL · CONTENT PLAN · PILLAR: SUNNAH DAILY HABITS</div>
<h1>Wellness <em>trends</em> <b>aren't new</b></h1>
<div class=bars><i style="background:#E60585"></i><i style="background:#2DC892"></i><i style="background:#FF4200"></i><i style="background:#69FF00"></i></div>
<div class=top><div>
<p>A six-slide carousel (4:5, 1080 × 1350) in the style of your reference: a magazine-cover layout with a cut-out model on a flat ground, oversized light type mixed with a thin italic word, a strip of photo tiles running across the model, small caps in the corners and a swipe arrow.</p>
<p><b>The idea is new for BMHC:</b> your reference says 2026's design trends aren't new, they've simply found new things to say. Ours says 2026's biggest <b>wellness</b> trends aren't new, they've simply found <b>new names</b>. Each slide takes a trend people already follow and shows the Sunnah habit behind it, with its hadith source and one habit to try tonight. It sits in the Sunnah Daily Habits pillar, so lime leads and ink carries the text.</p>
</div><div><img src="{b64(f'{ROOT}/workspace_trends/reference.jpg', 'image/jpeg')}"><div class=small>Your reference</div></div></div>
<h2>Slide by slide</h2>
<table>{rows}</table>
<h2>Design system</h2>
<div class="box ink"><b>From the reference:</b> flat coloured ground · cut-out person layered in front of the headline and behind the photo strip · huge light headline + thin italic word · tracked caps in the four corners · thin arrow bottom-right.<br><br>
<b>From the BMHC guide:</b> Inter only (the reference's script word becomes Inter Display Thin Italic) · stone and white ground, ink text, lime only as blocks and labels behind ink text (lime never carries white text) · SUNNAH pillar tag top-left · four bars in fixed order · colour logo on white · one idea per slide · every hadith with collection and number · no Arabic Qur'an text set · no under-18s.</div>
<h2>Sources (verify before posting)</h2>
<p>Sahih al-Bukhari 568 (Abu Barza) · Sunan Abi Dawud 2606 (Sakhr al-Ghamidi, sahih per al-Albani) · Jami' at-Tirmidhi 2380 (sahih) · Sahih al-Bukhari 6464 (ʿAʾisha). Wording follows the English on sunnah.com. The guide asks for a second person to check every hadith text and reference before it goes out.</p>
<p class=small>Images: the model and the four photos are AI-generated illustrations (ElevenLabs, Seedream 5 Pro). They are not BMHC members or BMHC events. The model is an adult in modest dress.</p>
<h2>Caption</h2>
<div class=cap>Some of 2026's biggest wellness trends aren't new. Digital sunsets, the 5am club, mindful eating and habit streaks all have a name in the Sunnah, and they come with a deeper intention. Swipe for the source behind each one, then tell us which habit you'll try tonight. 📍 British Muslim Heritage Centre, Whalley Range<br><br>#SunnahDailyHabits #BritishMuslimHeritage #Manchester #WhalleyRange #BMHC</div>
</body></html>'''
open(f'{OUT}/content.html', 'w').write(html)
js = f"""const {{ chromium }} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage();
await p.goto('file://{OUT}/content.html'); await p.waitForTimeout(600);
await p.pdf({{ path: '{OUT}/BMHC_sunnah_trends_carousel_content.pdf', format: 'A4', printBackground: true,
  margin: {{ top: '15mm', bottom: '15mm', left: '15mm', right: '15mm' }} }});
await b.close(); }})();"""
subprocess.run(['node', '-e', js], check=True)
os.remove(f'{OUT}/content.html')
print('pdf written')
