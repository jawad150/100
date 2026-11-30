"""Content plan for the Organic Fostering static post "Your spare room could be someone's safe place".
-> reel/organic_fostering/your_spare_room/OF_your_spare_room_content.pdf"""
import os, base64, subprocess
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FON = f'{ROOT}/workspace_sol/fonts'
OUT = f'{ROOT}/reel/organic_fostering/your_spare_room'
os.makedirs(OUT, exist_ok=True)


def b64(p, mime):
    return f'data:{mime};base64,' + base64.b64encode(open(p, 'rb').read()).decode()


def ff(w):
    return f"@font-face{{font-family:Nunito;font-weight:{w};src:url({b64(f'{FON}/Nunito-{w}.ttf', 'font/ttf')})}}"


thumb = f'{ROOT}/workspace_spare/img/scene_thumb.jpg'
Image.open(f'{ROOT}/workspace_spare/img/scene.png').convert('RGB').resize((432, 540), Image.LANCZOS).save(thumb, quality=88)

ROWS = [
    ('Concept', 'A 3D miniature family home with its front wall open, like a dollhouse, standing under a single pendant lamp on a deep plum ground. Every room is dim except one: the upstairs spare bedroom, glowing warm orange, bed made, blanket folded, lamp on. The picture says it before the words do: one room can change a child\'s story.'),
    ('Why it stops the scroll', 'Your references share one trick: a real-looking 3D object that holds the whole idea (the BMHC building under a spotlight, the framed photo on the fridge, the shop window that is a website). Here the object is the home itself, and the spotlight lands on the exact thing we are asking for: a spare room.'),
    ('Headline', 'Your spare room could be <b class=o>someone\'s safe place.</b>'),
    ('Supporting line', 'It starts with a spare bedroom. We train and support you.'),
    ('Call to action', '<b>Start your enquiry</b> (magenta button). Small print: It carries no obligation · organicfostering.co.uk'),
    ('Layout', 'White logo top-left on the plum (the brand\'s "white on plum" version). Lamp at the top, the house in the middle with its reflection on a glossy floor, the type in the calm bottom third: white headline line, orange second line, blush supporting line, magenta button.'),
    ('Brand checks', 'Nunito only · plum ground, orange accent, magenta for the action · "you" and "we", calm and plain · no exclamation marks, no em dashes · one message, one call to action: Start your enquiry · no children shown at all · the 3D house is an AI illustration, illustrative only and never beside a real name or quote.'),
]
rows = ''.join(f'<tr><td class=k2>{k}</td><td>{v}</td></tr>' for k, v in ROWS)
html = f'''<!doctype html><html><head><meta charset=utf-8><style>
{ff(400)}{ff(700)}{ff(800)}{ff(900)}
@page{{size:A4;margin:15mm}}
body{{font-family:Nunito;color:#321F35;font-size:10.5pt;margin:0}}
.k{{font-weight:800;letter-spacing:.14em;font-size:8.5pt;color:#B7006E}}
h1{{font-weight:900;font-size:27pt;margin:2mm 0 1mm;line-height:1.08;color:#5B174F}} h1 span{{color:#FF6411}}
.rule{{height:2.2mm;width:42mm;background:#61A80A;border-radius:2mm;margin:3mm 0 5mm}}
h2{{font-weight:900;font-size:14pt;margin:7mm 0 3mm;color:#5B174F}}
p{{line-height:1.55;margin:0 0 2.5mm}}
table{{width:100%;border-collapse:collapse}} td{{border-bottom:1px solid #F6EAF3;padding:3mm 2mm;vertical-align:top;line-height:1.5}}
td.k2{{font-weight:900;width:36mm;color:#5B174F}} b.o{{color:#FF6411}}
.top{{display:flex;gap:7mm;align-items:flex-start}} .top img{{width:62mm;border-radius:3mm}} .small{{font-size:8pt;color:#7a6a7c}}
.cap{{background:#F6EAF3;border-left:1.5mm solid #B7006E;padding:3.5mm 4.5mm;border-radius:0 2mm 2mm 0;line-height:1.55}}
</style></head><body>
<div class=k>ORGANIC FOSTERING · STATIC POST · CONTENT PLAN · 1080 × 1350</div>
<h1>Your spare room could be <span>someone’s safe place.</span></h1>
<div class=rule></div>
<div class=top><div>
<p>A recruitment post in a 3D style we have not used for Organic Fostering yet: a lit miniature home, shot like a product under one lamp. It is calm and warm, and it shows the ask instead of telling it.</p>
<p>It speaks to people who already have a spare room and have wondered about fostering, and gently answers the first question they have: "Could I actually do this?" Yes, it starts with a spare bedroom, and the agency trains and supports them.</p>
<p class=small>Fact basis: council fostering pages and the OF brand guide both list a spare bedroom as the starting point, with training and support from the agency. Every household is assessed individually.</p>
</div><div><img src="{b64(thumb, 'image/jpeg')}"><div class=small>The 3D scene (AI illustration, before type)</div></div></div>
<h2>Post content</h2>
<table>{rows}</table>
<h2>Caption</h2>
<div class=cap>That spare room you keep meaning to sort out could be the first calm, quiet space a child has had in a while.<br><br>You do not need to arrive with all the answers. It starts with a spare bedroom, and we train and support you from the first call. Every household is assessed individually.<br><br>Start your enquiry at organicfostering.co.uk. It carries no obligation.<br><br>#Fostering #FosterCarers #FosteringUK #OrganicFostering #ChildrenInCare</div>
<h2>Alt text</h2>
<p>A 3D miniature model of a family house with its front wall open, standing under a hanging lamp on a deep plum background. Every room is dim except one upstairs bedroom, which glows warm orange with a made single bed. Text reads: Your spare room could be someone's safe place. Start your enquiry.</p>
</body></html>'''
open(f'{OUT}/content.html', 'w').write(html)
js = f"""const {{ chromium }} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage();
await p.goto('file://{OUT}/content.html'); await p.waitForTimeout(600);
await p.pdf({{ path: '{OUT}/OF_your_spare_room_content.pdf', format: 'A4', printBackground: true,
  margin: {{ top: '15mm', bottom: '15mm', left: '15mm', right: '15mm' }} }});
await b.close(); }})();"""
subprocess.run(['node', '-e', js], check=True)
os.remove(f'{OUT}/content.html')
print('pdf written')
