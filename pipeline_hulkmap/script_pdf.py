"""Text-only script for the Hulk Marketing reel "Is your business on the map?" (final timings, voiceover word for
word, on-screen text, action, sound). -> reel/hulk_marketing/on_the_map/Hulk_on_the_map_script.pdf"""
import os, base64, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FON = f'{ROOT}/workspace_sol/fonts'
OUT = f'{ROOT}/reel/hulk_marketing/on_the_map'


def ff(name, w):
    b = base64.b64encode(open(f'{FON}/{name}', 'rb').read()).decode()
    return f"@font-face{{font-family:P;font-weight:{w};src:url(data:font/ttf;base64,{b})}}"


SC = [
    ('1', '0:00 to 0:04', 'Hook',
     'Right now, someone near you is typing ‘barber near me’.',
     'RIGHT NOW, SOMEONE NEAR [YOU]',
     'Black screen with a green glow. A search bar types "barber near me", a light sweeps across it, and the camera dives down into a 3D night city.',
     'Keyboard taps, dive whoosh'),
    ('2', '0:04 to 0:07', 'Two shops',
     'Two shops. Same street. Ten seconds to choose.',
     'SAME STREET. [10] SECONDS.',
     'Two 3D pins slam down on two shops side by side: A in grey, B in green. A ring timer counts down from 10.',
     'Two pin thuds, clock ticks'),
    ('3', '0:07 to 0:11', 'Shop A',
     'No photos. No hours. Two stars. Scrolled past.',
     'NO PHOTOS. NO HOURS. 2 STARS. SCROLLED.',
     'Shop A\'s listing slides up: empty photo slots, "Hours ?", "Website none", 2.1 stars. On "scrolled" it shatters into falling shards.',
     'Card swish, glass shatter'),
    ('4', '0:11 to 0:15', 'Shop B',
     'Real photos. Open now. Four point nine stars. Tapped.',
     'REAL PHOTOS. [OPEN NOW.] 4.9 STARS. [TAPPED.]',
     'Shop B\'s photos fan out in 3D (shopfront, interior, fresh fade, tools). The listing shows OPEN NOW and 4.9 stars. A tap, and the camera zooms through the photo.',
     'Photo swishes, pop, tap, zoom whoosh'),
    ('5', '0:15 to 0:19', 'The slow website',
     'Then the website. Three seconds of loading... and they\'re gone.',
     'THE WEBSITE. 3 SECONDS... [GONE.]',
     'A tilted browser loads. The bar stalls, a big counter goes 1s, 2s, 3s, the picture glitches and switches off like an old TV.',
     'Three ticks, glitch, switch-off'),
    ('6', '0:19 to 0:21', 'The fast website',
     'Fast site, two taps, chair booked.',
     '[FAST SITE.] TWO TAPS.',
     'The page snaps in instantly. Tap on 15:30, tap on "Book now", and a green BOOKED stamp slams down.',
     'Two taps, stamp thud, chime'),
    ('7', '0:21 to 0:25', 'Reviews',
     'And after the cut, one five-star review brings in the next.',
     'AFTER THE CUT, ONE [5-STAR] REVIEW BRINGS THE [NEXT.]',
     'Five 3D green stars fly in and land in a row. Back on the city, Shop B\'s pin fires a green light beam and small pins (new customers) stream towards it.',
     'Star chimes, riser, whoosh'),
    ('8', '0:25 to 0:28', 'The gap',
     'Same street. Same skills. Only one gets found.',
     'SAME STREET. SAME SKILLS. ONLY ONE GETS [FOUND.]',
     'Shop A\'s half of the city drains to grey while Shop B glows. Two weekly diaries: A stays empty, B fills up.',
     'Reverse whoosh, ticks'),
    ('9', '0:28 to 0:36', 'End card',
     'Is your business on the map? Book a free audit with Hulk Marketing, and get found.',
     'IS YOUR BUSINESS ON THE [MAP?]  ·  BOOK A FREE AUDIT  ·  HULK MARKETING  ·  hulkmarketing.co.uk',
     'Whip pan to black. A green pin drops, the "Book a free audit" button pops and pulses, and the Hulk Marketing logo slams in with the web address.',
     'Whip, pin thud, pop, logo hit'),
]


def osd(s):
    return s.replace('[', '<span class=hl>').replace(']', '</span>')


rows = ''.join(f'''<div class=sc><div class=hd><span class=n>{n}</span><span class=tm>{tm}</span><span class=tt>{tt}</span></div>
<div class=row><div class=k>VOICEOVER</div><div class=vo>"{vo}"</div></div>
<div class=row><div class=k>ON SCREEN</div><div class=os>{osd(os_)}</div></div>
<div class=row><div class=k>ACTION</div><div>{act}</div></div>
<div class=row><div class=k>SOUND</div><div class=sd>{snd}</div></div></div>''' for n, tm, tt, vo, os_, act, snd in SC)
full_vo = ' '.join(s[3] for s in SC)
html = f'''<!doctype html><html><head><meta charset=utf-8><style>
{ff('Poppins-Regular.ttf', 400)}{ff('Poppins-Medium.ttf', 500)}{ff('Poppins-SemiBold.ttf', 600)}{ff('Poppins-Bold.ttf', 700)}{ff('Poppins-Black.ttf', 900)}
@page{{size:A4;margin:16mm}}
body{{font-family:P;color:#101215;font-size:10pt;margin:0}}
.kick{{font-weight:700;letter-spacing:.14em;font-size:8pt;color:#3DAA0A}}
h1{{font-weight:900;font-size:24pt;margin:1.5mm 0 1mm;line-height:1.08}} h1 span{{background:#101215;color:#9DEF69;padding:0 2mm}}
.meta{{color:#606C80;font-size:9pt;margin-bottom:6mm}}
.sc{{border-top:1px solid #DDE3D8;padding:3.2mm 0 2.4mm;page-break-inside:avoid}}
.hd{{display:flex;gap:4mm;align-items:baseline;margin-bottom:1.6mm}}
.n{{font-weight:900;font-size:15pt;color:#60D417;width:7mm}} .tm{{font-weight:600;color:#606C80;font-size:9pt;width:27mm}} .tt{{font-weight:900;font-size:12pt}}
.row{{display:flex;gap:4mm;margin:0.9mm 0 0 11mm;line-height:1.45}} .k{{width:22mm;flex:none;font-weight:700;font-size:7.6pt;letter-spacing:.1em;color:#8E949A;padding-top:0.6mm}}
.vo{{font-weight:600;font-size:10.6pt}} .os{{font-weight:900;font-size:9.4pt;letter-spacing:.02em}} .sd{{color:#3DAA0A;font-weight:500}}
.hl{{background:#9DEF69;padding:0 1mm}}
h2{{font-weight:900;font-size:13pt;margin:7mm 0 2.5mm;page-break-after:avoid}}
.full{{background:#F3F5F0;border-left:1.6mm solid #60D417;padding:4mm 5mm;line-height:1.65;font-size:10.4pt;border-radius:0 2mm 2mm 0}}
.notes p{{margin:0 0 1.6mm;line-height:1.5}}
</style></head><body>
<div class=kick>HULK MARKETING · REEL SCRIPT · 9:16 · 36 SECONDS</div>
<h1>Is your business on the <span>map?</span></h1>
<div class=meta>Voice: Jamie (upbeat British, ElevenLabs) · Music: original electronic track, 112 BPM · Captions: bold capitals, highlighted words in a lime box</div>
{rows}
<h2>Full voiceover (read straight through)</h2>
<div class=full>{full_vo}</div>
<h2>Caption for the post</h2>
<div class=full>Two barbers. Same street. Same skills. Only one gets found.<br>When someone types "near me", your photos, your hours, your website speed and your reviews decide the booking in seconds.<br>Is your business on the map? Book a free audit at hulkmarketing.co.uk and we'll show you what to fix first.<br>#LocalSEO #GoogleBusinessProfile #SmallBusinessUK #DigitalMarketing #HulkMarketing</div>
<h2>Notes</h2>
<div class=notes><p>Highlighted words in the on-screen lines appear inside the lime "Hulk box".</p>
<p>The voiceover is an AI voice, so disclose it where the platform asks. The barbershop photos show a fictional shop, and "yourbarbershop.co.uk" is a placeholder address.</p></div>
</body></html>'''
open(f'{OUT}/script.html', 'w').write(html)
js = f"""const {{ chromium }} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage();
await p.goto('file://{OUT}/script.html'); await p.waitForTimeout(500);
await p.pdf({{ path: '{OUT}/Hulk_on_the_map_script.pdf', format: 'A4', printBackground: true,
  margin: {{ top: '16mm', bottom: '16mm', left: '16mm', right: '16mm' }} }});
await b.close(); }})();"""
subprocess.run(['node', '-e', js], check=True)
os.remove(f'{OUT}/script.html')
print('script pdf written')
