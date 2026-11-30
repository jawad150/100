"""Content plan for the Hulk Marketing reel "Is your business on the map?" (idea taken from the user's reference reel:
an app-metaphor ad with short serif captions, one script accent word, soft gradients and phone UI).
-> reel/hulk_marketing/on_the_map/Hulk_on_the_map_content.pdf"""
import os, base64, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FON = f'{ROOT}/workspace_sol/fonts'
OUT = f'{ROOT}/reel/hulk_marketing/on_the_map'
WS = f'{ROOT}/workspace_hulkmap'


def b64(p, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def ff(name, fam, w):
    return f"@font-face{{font-family:{fam};font-weight:{w};src:url({b64(f'{FON}/{name}', 'font/ttf')})}}"


S = [
    ('0.0 to 3.7', 'Hook', 'Right now, someone near you is typing "barber near me".', 'BARBER NEAR ME',
     'Black screen. A glowing Hulk-green search bar types "barber near me", a light sweep runs across it, and the camera dives down onto a 3D mini city (built in Blender) at night.', 'Type-on, light sweep, 3D dolly dive'),
    ('3.7 to 7.1', 'Two shops', 'Two shops. Same street. Ten seconds to choose.', 'SAME STREET. 10 SECONDS.',
     'Two glossy 3D pins slam down on two shops on the same street: A in grey, B in Hulk green. A big 10 to 0 counter ticks in the corner.', 'Pin slam with screen shake, counter tick'),
    ('7.1 to 11.4', 'Shop A', 'No photos. No hours. Two stars. Scrolled past.', 'NO PHOTOS. NO HOURS.',
     'Shop A\'s dark glass listing slides in: empty photo slots, "Hours ?", 2.1 stars. Then it shatters into shards that fall away.', 'Glass slide-in, shatter transition'),
    ('11.4 to 15.5', 'Shop B', 'Real photos. Open now. Four point nine stars. Tapped.', 'REAL PHOTOS. OPEN NOW.',
     'Shop B\'s photos fan out in 3D like a dealt deck (shopfront, interior, fresh fade, tools), a green OPEN NOW badge and 4.9. A tap, and the camera zooms through the photo.', 'Card fan in 3D perspective, zoom-through'),
    ('15.5 to 19.2', 'The website', 'Then the website. Three seconds of loading, and they\'re gone.', '3 SECONDS.',
     'A tilted 3D browser window loads; the bar stalls at 30 percent while a big 1, 2, 3 counts. RGB-split glitch, then the screen collapses to a line like an old TV switching off.', 'RGB glitch, TV-off transition'),
    ('19.2 to 21.4', 'Booked', 'Fast site, two taps, chair booked.', 'BOOKED.',
     'The page snaps in instantly, two tap rings land on 3:30, and a black-and-green "BOOKED" stamp slams down.', 'Snap cut, tap rings, stamp slam'),
    ('21.4 to 24.9', 'Reviews', 'And after the cut, one five-star review brings in the next.', 'FIVE STARS. NEXT ONE IN.',
     'Five 3D green stars fly in one by one. Back on the 3D city, B\'s pin fires a green light beam into the sky and small customer pins stream towards it.', '3D star fly-in, light beam, particle stream'),
    ('24.9 to 28.2', 'The gap', 'Same street. Same skills. Only one gets found.', 'ONLY ONE GETS FOUND.',
     'The city splits down the street: A\'s half drains to grey, B\'s half glows. Two week grids: A stays empty, B fills block by block.', 'Split wipe, colour drain, grid fill'),
    ('28.2 to 36.0', 'End card', 'Is your business on the map? Book a free audit with Hulk Marketing, and get found.', 'IS YOUR BUSINESS ON THE MAP?',
     'Whip pan to black: the HULK MARKETING logo slams in, the button BOOK A FREE AUDIT pulses, hulkmarketing.co.uk underneath.', 'Whip pan, logo slam, button pulse'),
]
rows = ''.join(f'<tr><td class=t>{a}<br><b>{b}</b></td><td><span class=vo>"{c}"</span><div class=cap>{d}</div><div class=vis>{e}</div><div class=fx>{f}</div></td></tr>' for a, b, c, d, e, f in S)
html = f'''<!doctype html><html><head><meta charset=utf-8><style>
{ff('Poppins-Regular.ttf', 'P', 400)}{ff('Poppins-Medium.ttf', 'P', 500)}{ff('Poppins-Bold.ttf', 'P', 700)}{ff('Poppins-Black.ttf', 'P', 900)}{ff('Caveat-700.ttf', 'C', 700)}
@page{{size:A4;margin:14mm}}
body{{font-family:P;color:#101215;font-size:9.6pt;margin:0}}
.k{{font-weight:700;letter-spacing:.14em;font-size:8pt;color:#60D417}}
h1{{font-weight:900;font-size:27pt;margin:1mm 0 1mm;line-height:1.05}} h1 i{{font-style:normal;background:#101215;color:#9DEF69;padding:0 2mm}}
.logo{{display:inline-block;margin:2mm 0 4mm}} .logo b{{background:#101215;color:#9DEF69;padding:1mm 2.4mm;font-weight:900}} .logo span{{color:#60D417;font-weight:900;margin-left:1.5mm}}
h2{{font-weight:900;font-size:13pt;margin:6mm 0 2.5mm}}
p{{line-height:1.5;margin:0 0 2.3mm}}
table{{width:100%;border-collapse:collapse}} td{{border-bottom:1px solid #E1E6DC;padding:2.6mm 2mm;vertical-align:top;line-height:1.42}}
td.t{{width:26mm;color:#606C80;font-size:8.5pt}} td.t b{{color:#101215;font-size:9.6pt}}
.vo{{font-weight:700}} .cap{{margin-top:1mm}} .cap::before{{content:"On screen: ";color:#606C80}} .cap{{font-weight:900}}
.vis{{margin-top:1mm;color:#333}} .fx{{margin-top:1mm;color:#3DAA0A;font-weight:500;font-size:8.6pt}} .fx::before{{content:"Motion: "}}
.box{{background:#101215;color:#F3F5F0;border-radius:3mm;padding:4mm 5mm;line-height:1.55}} .box b{{color:#9DEF69}}
.top{{display:flex;gap:5mm;align-items:flex-start}} .top img{{width:30mm;border-radius:2mm}} .small{{font-size:7.8pt;color:#606C80}}
</style></head><body>
<div class=k>HULK MARKETING · INSTAGRAM REEL · CONTENT PLAN · 9:16 · ABOUT 36 SECONDS</div>
<h1>Is your business on the <i>map?</i></h1>
<div class=logo><b>HULK</b><span>MARKETING</span></div>
<div class=top><div>
<p><b>Only the idea is taken from your reference:</b> an everyday phone app becomes a story about winning customers. Everything else is new: the app, the look, the type, the 3D, the transitions, the voice, the music and the ending.</p>
<p><b>Our new metaphor is the map app.</b> Someone searches "barber near me". Two shops on the same street, same skills. One has no photos, no hours and a slow website, so it gets scrolled past. The other has real photos, "Open now", a fast booking page and fresh reviews, so it gets the booking. It is the everyday reality for local UK businesses, and every step is a real Hulk service.</p>
</div><div style="display:flex;gap:2mm"><img src="{b64(f'{WS}/ref_mid.jpg', 'image/jpeg')}"><img src="{b64(f'{WS}/ref_end.jpg', 'image/jpeg')}"></div></div>
<h2>Scene by scene (voiceover, on-screen caption, visuals, motion)</h2>
<table>{rows}</table>
<h2>Where each Hulk service shows up</h2>
<p><b>Local Maps Marketing</b> (Google Business Profile): photos, hours, "Open now", the pin. <b>SEO</b>: getting found for "near me". <b>Website design and development</b>: the fast page and two-tap booking. <b>Reputation management</b>: the five-star review loop. The close uses Hulk's own offer from hulkmarketing.co.uk: "Book a free audit".</p>
<h2>Look, sound and brand (all different from the reference)</h2>
<div class=box><b>Look:</b> a dark Hulk-black world (#101215) lit with Hulk green (#60D417) and lime (#9DEF69), not pastel gradients · a real 3D mini city built in Blender, with glossy 3D pins and 3D stars · dark glass cards instead of white phone mock-ups.<br><br>
<b>Type:</b> big kinetic captions in Poppins Black capitals with a green highlight block (Hulk's "HULK" box), one or two words at a time. No serif, no script.<br><br>
<b>Transitions:</b> 3D dolly dive, pin slam with screen shake, glass shatter, 3D card fan, zoom-through, RGB glitch, TV-off, stamp slam, light beam, split wipe, whip pan, logo slam.<br><br>
<b>Sound:</b> a new voice (Jamie, upbeat British, ElevenLabs), an original music track made for this reel (ElevenLabs Music, 112 BPM electronic), and sound design: keys, whooshes, pin thuds, glass, glitch, stamp, star dings, a riser.<br><br>
<b>Ending:</b> Hulk's own offer from the website, "Book a free audit", not a comment prompt.<br><br>
<b>Images:</b> Shop B's photos are AI-generated illustrations of a fictional barbershop, adults only, no real brand names.</div>
<h2>Caption</h2>
<p>Two barbers. Same street. Same skills. Only one gets found.<br>When someone types "near me", your photos, your hours, your website speed and your reviews decide the booking in seconds.<br>Is your business on the map? Book a free audit at hulkmarketing.co.uk and we will show you what to fix first.<br>#LocalSEO #GoogleBusinessProfile #SmallBusinessUK #DigitalMarketing #HulkMarketing</p>
</body></html>'''
open(f'{OUT}/content.html', 'w').write(html)
js = f"""const {{ chromium }} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage();
await p.goto('file://{OUT}/content.html'); await p.waitForTimeout(600);
await p.pdf({{ path: '{OUT}/Hulk_on_the_map_content.pdf', format: 'A4', printBackground: true,
  margin: {{ top: '14mm', bottom: '14mm', left: '14mm', right: '14mm' }} }});
await b.close(); }})();"""
subprocess.run(['node', '-e', js], check=True)
os.remove(f'{OUT}/content.html')
print('pdf written')
