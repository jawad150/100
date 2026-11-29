"""Content PDF for the OF reel "Swipe the myths" (swipe-card myth vs fact), built before the reel.
-> reel/organic_fostering/swipe_the_myths/OF_swipe_the_myths_content.pdf"""
import os, base64, subprocess
import cv2

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BG = f'{ROOT}/workspace_ofreel/bgimg'
FON = f'{ROOT}/workspace_sol/fonts'
OUT = f'{ROOT}/reel/organic_fostering/swipe_the_myths'
os.makedirs(OUT, exist_ok=True)


def b64(p, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def thumb(name, w=300, h=533):
    im = cv2.imread(f'{BG}/{name}')
    ih, iw = im.shape[:2]
    sc = max(w / iw, h / ih)
    im = cv2.resize(im, (int(iw * sc) + 1, int(ih * sc) + 1), interpolation=cv2.INTER_AREA)
    y0, x0 = (im.shape[0] - h) // 2, (im.shape[1] - w) // 2
    im = im[y0:y0 + h, x0:x0 + w]
    ok, b = cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 85])
    return 'data:image/jpeg;base64,' + base64.b64encode(b.tobytes()).decode()


def ff(w):
    return f"@font-face{{font-family:Nunito;font-weight:{w};src:url({b64(f'{FON}/Nunito-{w}.ttf', 'font/ttf')})}}"


BEATS = [
    ('0:00', 'img-000.jpg', 'The hook', 'Think you cannot foster? Let us swipe through the myths.',
     'Line: Think you can\'t foster? Let\'s <b>swipe</b>. A stack of app-style cards fans in.',
     'Light ground with soft blush and leaf-tint corners (after your swipe reference). Card stack of the brand\'s campaign photos.',
     'Words rise in; the accent word lands in magenta with an orange hand-drawn underline. Cards fan in with depth shadows.', 'Soft whoosh, card swishes, gentle music fades up.'),
    ('0:04', 'img-033.jpg', 'Myth 1', 'I need to own my home. Myth. Renting is fine, as long as you have a spare bedroom.',
     'Card: "I need to own my home." · stamp <b>MYTH</b> · fact panel: Renting is fine. You will need a spare bedroom.',
     'Carer and child planting outside red-brick terraces.', 'The card tilts, swipes left with motion blur; a magenta MYTH stamp punches in; the fact panel slides up.', 'Swipe whoosh, stamp thud, a soft pop.'),
    ('0:10', 'img-034.jpg', 'Myth 2', 'I have to be married. Myth. Single people foster too.',
     'Card: "I have to be married." · <b>MYTH</b> · Single people foster too.', 'A carer reading with a child on the sofa.',
     'Next card rises from the stack; swipe left; stamp; fact.', 'Same sound family, slightly varied.'),
    ('0:15', 'img-036.jpg', 'Myth 3', 'I am too old. Myth. There is no upper age limit. Health and energy matter more.',
     'Card: "I\'m too old." · <b>MYTH</b> · No upper age limit. Health and energy matter more.', 'An older carer cooking with a teenager.',
     'Swipe left with a playful wobble first ("are you sure?"), then stamp.', 'A light laugh in the voice.'),
    ('0:21', 'img-035.jpg', 'Myth 4', 'I need all the answers. Myth. We train you, and we are there outside normal hours.',
     'Card: "I need all the answers." · <b>MYTH</b> · You do not need to arrive with all the answers. Training and advice outside normal hours.',
     'Homework at the kitchen table.', 'Swipe left; stamp; fact panel with two green ticks.', 'Pop per tick.'),
    ('0:27', 'img-029.jpg', 'The fact', 'A child\'s culture and faith matter. Fact. We match children with carers who understand them.',
     'Card: "Culture and faith matter." · swiped <b>right</b> · green <b>FACT</b> stamp · tags: Culture · Faith · Language.',
     'An autumn walk, two carers and two children.', 'The heart button pulses; swipe right; a green FACT stamp; pillar tags pop.', 'A warm chime on FACT.'),
    ('0:33', None, 'It could be a match', 'It could be a match. Start your enquiry with Organic Fostering. It carries no obligation.',
     '"It could be a match." · OF emblem and a home card meet in the middle · button: Start your enquiry · It carries no obligation · 0161 241 1332.',
     'Ivory end card, leaf pattern, the full-colour logo, three-colour bar.', 'The two cards slide together and morph into one; a soft green circle wipe; cursor taps the button.', 'Click; music resolves.'),
]

rows = ''.join(f'''<div class=beat>{f'<img src="{thumb(img)}">' if img else '<div class=endph>END CARD<br><span>ivory · logo · Start your enquiry</span></div>'}<div class=bt>
<div class=hd><span class=tc>{tc}</span><span class=nm>{nm}</span></div>
<p class=vo>“{vo}”</p>
<div class=g><span class=k>On screen</span><span>{ons}</span><span class=k>Visual</span><span>{vis}</span>
<span class=k>Motion & transition</span><span>{mot}</span><span class=k>Sound</span><span>{snd}</span></div></div></div>''' for tc, img, nm, vo, ons, vis, mot, snd in BEATS)
vo_full = ' '.join(b[3] for b in BEATS)
logo = b64(f'{ROOT}/workspace_three/web/logo.png', 'image/png')

html = f'''<!doctype html><html><head><meta charset=utf-8><style>
{ff(400)}{ff(700)}{ff(800)}{ff(900)}
@page{{size:A4;margin:14mm}}
body{{font-family:Nunito;color:#321F35;font-size:10pt;margin:0}}
h1{{font-weight:800;letter-spacing:-.02em;color:#5B174F;font-size:30pt;margin:3mm 0 1mm;line-height:1.05}}
.s0{{color:#655563;font-size:11pt}}
.bar{{height:3mm;border-radius:2mm;margin:5mm 0;background:linear-gradient(90deg,#B7006E 0 33.3%,#FF6411 33.3% 66.6%,#61A80A 66.6%)}}
.meta{{display:grid;grid-template-columns:repeat(4,1fr);gap:3mm;margin-bottom:4mm}}
.meta div{{background:#F6EAF3;border-radius:3mm;padding:3mm}} .meta b{{display:block;color:#B7006E;font-size:8pt;letter-spacing:.05em}}
h2{{color:#5B174F;font-weight:800;font-size:14pt;margin:6mm 0 3mm}}
p{{line-height:1.55;margin:0 0 2.5mm}}
.refs{{display:grid;grid-template-columns:repeat(3,1fr);gap:3mm}} .refs div{{background:#FCF8F5;border:1px solid #F6EAF3;border-radius:3mm;padding:3mm 3.5mm;line-height:1.45}}
.refs b{{display:block;color:#5B174F;margin-bottom:1mm}}
.beat{{display:grid;grid-template-columns:34mm 1fr;gap:5mm;padding:4mm 0;border-bottom:1px solid #F6EAF3;break-inside:avoid}}
.beat img,.endph{{width:34mm;height:60.4mm;object-fit:cover;border-radius:3mm}}
.endph{{background:#FCF8F5;border:1px solid #E9DCE5;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:800;color:#5B174F;font-size:9pt;text-align:center}}
.endph span{{font-weight:400;font-size:7.5pt;color:#655563;margin-top:1mm}}
.hd{{display:flex;gap:3mm;align-items:center;margin-bottom:1mm}} .tc{{background:#5B174F;color:#fff;font-weight:800;border-radius:2mm;padding:.4mm 2mm;font-size:8.5pt}}
.nm{{font-weight:800;font-size:11pt}} .vo{{font-weight:700;font-size:11pt;color:#5B174F;margin:1mm 0 2mm}}
.g{{display:grid;grid-template-columns:30mm 1fr;column-gap:2mm;row-gap:1.4mm;line-height:1.42}}
.k{{color:#B7006E;font-weight:800;font-size:7.8pt;text-transform:uppercase;letter-spacing:.05em;padding-top:.3mm}}
.vofull{{background:#F6EAF3;border-radius:3mm;padding:4mm 5mm;line-height:1.6;font-size:11pt}}
ul{{margin:0;padding-left:5mm}} li{{margin-bottom:1.6mm;line-height:1.45}}
.cap{{background:#FCF8F5;border-left:1.5mm solid #5B174F;padding:3.5mm 4.5mm;border-radius:0 2mm 2mm 0;line-height:1.55}}
.pb{{page-break-before:always}}
.small li{{font-size:8.8pt}}
</style></head><body>
<img src="{logo}" style="width:52mm">
<div class=bar></div>
<div class=s0>INSTAGRAM REEL · CONTENT PLAN · NOVEMBER 2026</div>
<h1>Swipe the myths</h1>
<div class=s0>The reasons people think they cannot foster, swiped one by one. And the one thing that really matters.</div>
<div style="height:4mm"></div>
<div class=meta><div><b>FORMAT</b>9:16 · 1080 × 1920</div><div><b>LENGTH</b>36 to 40 seconds</div><div><b>VOICE</b>ElevenLabs, warm British</div><div><b>CALL TO ACTION</b>Start your enquiry</div></div>
<h2>Why this format</h2>
<p>Myth-or-fact posts are among the most saved and shared formats because they answer the exact question a viewer is asking themselves. Your swipe-card reference gives the perfect mechanic: every myth gets swiped left with a MYTH stamp, the one that matters gets swiped right with a FACT stamp, and the reel ends on "It could be a match", which is literally what Organic Fostering does: matching children with carers who understand them.</p>
<p>It is different from "Closer than you think": no search, pin or counter. This one is about the doubts that stop people enquiring, and it speaks straight to the brand's first audience, curious first-timers asking "Could I do this?"</p>
<h2>Facts, checked</h2>
<ul class=small>
<li>Renting is fine with a spare bedroom; single people can foster; no upper age limit while you are healthy and active (council fostering pages: Lincolnshire, Newcastle, Hampshire, Barnsley, Worcestershire). Minimum age is usually 21 (gov.uk: 18 in law, most services 21).</li>
<li>"You do not need to arrive with all the answers", training and advice outside normal hours, cultural matching (Organic Fostering brand guidelines).</li>
<li>Criteria vary between services, so the end card and caption say every household is assessed individually.</li>
</ul>
<h2>Full voiceover <span style="font-weight:400;color:#655563;font-size:10pt">(calm, plain and kind; about 34 seconds of speech)</span></h2>
<div class=vofull>{vo_full}</div>
<h2 class=pb>Beat by beat</h2>
{rows}
<h2>Brand checks</h2>
<ul class=small>
<li>Tone: "you" and "we"; short sentences; sentence case; no exclamation marks; no em dashes; says what happens next and that it carries no obligation; "Start your enquiry" is the only call to action.</li>
<li>Words from the guide: "children in care", "safe home", "allowances" (never earn or salary), "a home for as long as needed" (never forever home), no "rescue" language.</li>
<li>Facts used: Rated Good by Ofsted (May 2025), cultural matching, training and advice outside normal hours, published allowances, 0161 241 1332 (all from the brand guide); 6,000 more foster families needed across the UK in the next 12 months (The Fostering Network, 2026).</li>
<li>Photography: the brand's own campaign images (shared activity, golden hour, light grain). No children alone, crying or at windows; no real children in care. 3D objects are illustrative.</li>
<li>Type and colour: Nunito 800 display with tight tracking, 400 body; plum, magenta, orange, green on ivory; full-colour logo on the light end card; three-colour bar sign-off; leaf pattern; rounded corners on cards.</li>
</ul>
<h2>Caption</h2>
<div class=cap>Think you cannot foster? You might be swiping left on yourself too soon. Renting is fine with a spare bedroom. Single people foster. There is no upper age limit. And you do not need to arrive with all the answers. What matters most is a child's culture, faith and language, and we match children with carers who understand them.<br><br>Every household is assessed individually. Thinking about fostering in Greater Manchester? Start your enquiry via the link in our bio. It carries no obligation.<br><br>#OrganicFostering #FosteringManchester #BecomeAFosterCarer #FosteringMyths</div>
<h2>Sources</h2>
<ul class=small>
<li>Organic Fostering brand guidelines v1.0 (September 2026).</li>
<li>gov.uk, Becoming a foster parent in England: gov.uk/foster-carers</li>
<li>Lincolnshire County Council fostering; Newcastle City Council, Could you be the difference; Hampshire, Start your fostering journey; Barnsley Council, Could you foster; Worcestershire Children First, Could I foster.</li>
</ul>
</body></html>'''
open(f'{OUT}/content.html', 'w').write(html)
js = f"""const {{ chromium }} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage();
await p.goto('file://{OUT}/content.html'); await p.waitForTimeout(700);
await p.pdf({{ path: '{OUT}/OF_swipe_the_myths_content.pdf', format: 'A4', printBackground: true,
  margin: {{ top: '14mm', bottom: '14mm', left: '14mm', right: '14mm' }} }});
await b.close(); }})();"""
subprocess.run(['node', '-e', js], check=True)
os.remove(f'{OUT}/content.html')
print('pdf written')
