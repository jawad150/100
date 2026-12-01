"""Concept PDF for the Organic Fostering AI video "Is your house too quiet?" (Seedance 2.0 / Kling 3.0).
-> reel/organic_fostering/too_quiet/OF_too_quiet_concept.pdf"""
import os, base64, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FON = f'{ROOT}/workspace_sol/fonts'
OUT = f'{ROOT}/reel/organic_fostering/too_quiet'
os.makedirs(OUT, exist_ok=True)


def ff(w):
    b = base64.b64encode(open(f'{FON}/Nunito-{w}.ttf', 'rb').read()).decode()
    return f"@font-face{{font-family:N;font-weight:{w};src:url(data:font/ttf;base64,{b})}}"


SH = [
    ('1', '0:00 to 0:03', 'The hook: silence',
     'Is your house a bit too quiet these days?',
     'Is your house too quiet?',
     'Extreme close-up of a kitchen wall clock ticking. Pull back: a spotless, silent kitchen. One mug, one plate, one chair pulled out.',
     'Only the clock ticking and a fridge hum. Nothing else.'),
    ('2', '0:03 to 0:08', 'The spare room',
     'Maybe the kids have grown up. Maybe you just have room.',
     'Maybe you just have room.',
     'Our carer (a warm woman in her fifties, curly grey-streaked hair, mustard cardigan) smooths the duvet in a ready spare bedroom and places a small star-shaped nightlight on the bedside table. A small, nervous smile.',
     'Soft fabric rustle. Still very quiet.'),
    ('3', '0:08 to 0:12', 'The doorbell',
     'Then one day, the doorbell goes.',
     'DAY 1',
     'Hallway. She opens the front door. On the step: a social worker with a lanyard, and a boy of about nine, seen from behind, green backpack on. She crouches to his height and smiles.',
     'The doorbell: the first loud sound in the film. Music begins, very gently.'),
    ('4', '0:12 to 0:26', 'One year, getting louder',
     'Boots in the hallway. Questions at breakfast. Pancakes that don\'t quite work. Homework. Terrible dancing.',
     'DAY 9 · DAY 23 · DAY 58 · DAY 112 · DAY 190 · DAY 240',
     'Same rooms, same camera position, match cuts as a day counter climbs: muddy football boots kicked off in the hallway (Day 9); the boy asking a question mid-mouthful while she laughs (Day 23); a pancake flour cloud, both laughing (Day 58); homework at the kitchen table, her pointing at the page (Day 112); a kitchen disco, her dancing badly while he laughs (Day 190); a pencil height mark on the door frame (Day 240).',
     'The sound builds with every cut: boots thud, chatter, a sizzle, a pencil scratch, a radio, laughter. Music grows with it.'),
    ('5', '0:26 to 0:31', 'A different quiet',
     'And when it goes quiet again, it\'s a different kind of quiet.',
     'A different kind of quiet.',
     'Night. She reads a bedtime story. He is tucked in, calm and smiling, and the star nightlight from shot 2 is glowing now.',
     'Everything drops away to a soft room tone, one page turning, a warm piano note.'),
    ('6', '0:31 to 0:36', 'End card',
     'If you have a spare room, we\'d love to talk. Start your enquiry. It carries no obligation.',
     'Could your home be a little less quiet? · Start your enquiry · It carries no obligation · organicfostering.co.uk',
     'Plum end card, white Organic Fostering logo, a magenta "Start your enquiry" button.',
     'Music resolves on one soft final chord.'),
]
rows = ''.join(f'''<div class=sc><div class=hd><span class=n>{n}</span><span class=tm>{tm}</span><span class=tt>{tt}</span></div>
<div class=row><div class=k>VOICEOVER</div><div class=vo>"{vo}"</div></div>
<div class=row><div class=k>ON SCREEN</div><div class=os>{os_}</div></div>
<div class=row><div class=k>PICTURE</div><div>{pic}</div></div>
<div class=row><div class=k>SOUND</div><div class=sd>{snd}</div></div></div>''' for n, tm, tt, vo, os_, pic, snd in SH)
full = ' '.join(s[3] for s in SH)
html = f'''<!doctype html><html><head><meta charset=utf-8><style>
{ff(400)}{ff(700)}{ff(800)}{ff(900)}
@page{{size:A4;margin:16mm}}
body{{font-family:N;color:#321F35;font-size:10.2pt;margin:0}}
.kick{{font-weight:800;letter-spacing:.14em;font-size:8pt;color:#B7006E}}
h1{{font-weight:900;font-size:27pt;margin:1.5mm 0 1mm;line-height:1.05;color:#5B174F}} h1 span{{color:#FF6411}}
.rule{{height:2.2mm;width:40mm;background:#61A80A;border-radius:2mm;margin:3mm 0 5mm}}
h2{{font-weight:900;font-size:13.5pt;margin:7mm 0 2.6mm;color:#5B174F;page-break-after:avoid}}
p{{line-height:1.55;margin:0 0 2.4mm}}
.big{{background:#5B174F;color:#fff;border-radius:3mm;padding:5mm 6mm;margin:2mm 0 4mm}} .big .l{{font-weight:900;font-size:17pt;line-height:1.25}} .big .s{{color:#F6EAF3;margin-top:2mm;line-height:1.5}}
.sc{{border-top:1px solid #F0E2EC;padding:3mm 0 2.2mm;page-break-inside:avoid}}
.hd{{display:flex;gap:4mm;align-items:baseline;margin-bottom:1.4mm}}
.n{{font-weight:900;font-size:15pt;color:#B7006E;width:7mm}} .tm{{font-weight:800;color:#8a7a8c;font-size:9pt;width:27mm}} .tt{{font-weight:900;font-size:12pt;color:#5B174F}}
.row{{display:flex;gap:4mm;margin:0.8mm 0 0 11mm;line-height:1.48}} .k{{width:21mm;flex:none;font-weight:800;font-size:7.6pt;letter-spacing:.1em;color:#a493a6;padding-top:0.6mm}}
.vo{{font-weight:800}} .os{{font-weight:900;color:#B7006E}} .sd{{color:#4f8a08;font-weight:700}}
.box{{background:#F6EAF3;border-radius:3mm;padding:4mm 5mm;line-height:1.55}}
.full{{background:#FCF8F5;border-left:1.6mm solid #FF6411;padding:4mm 5mm;line-height:1.65;border-radius:0 2mm 2mm 0}}
ul{{margin:0;padding-left:5mm;line-height:1.55}} li{{margin-bottom:1.2mm}}
</style></head><body>
<div class=kick>ORGANIC FOSTERING · AI VIDEO CONCEPT · 9:16 · ABOUT 36 SECONDS · AI VIDEO, LOW CREDIT</div>
<h1>Is your house <span>too quiet?</span></h1>
<div class=rule></div>
<div class=big><div class=l>A quiet house. A doorbell. A year that gets louder and louder.<br>Then a different kind of quiet.</div>
<div class=s>A film told through sound: it starts in near silence, every cut adds a little more life, and it ends on the calm of a bedtime story with someone new to read to.</div></div>

<h2>Why this, and why now</h2>
<p><b>New for Organic Fostering.</b> We have done the fridge drawing, the paper plane, the pin in real places, the swipe myths and the spare-room miniature. This is the first one built on <b>sound and time</b>: the same home over one year, told through how it sounds.</p>
<p><b>The hook.</b> "Is your house too quiet?" is asked straight to the viewer, over a ticking clock in a silent kitchen. It stops the exact people we want: adults with a spare room and a house that has gone quiet. Empty nesters, couples, and people living alone who have room to give.</p>
<p><b>The payoff.</b> "A different kind of quiet" turns the opening on its head. Quiet is no longer lonely; it is a child asleep, safe, after a full day.</p>

<h2>Shot by shot</h2>
{rows}

<h2>Full voiceover</h2>
<div class=full>{full}</div>

<h2>Hook lines to test (same film, different first line)</h2>
<ul><li>A: "Is your house a bit too quiet these days?" (lead)</li>
<li>B: "Your spare room is the quietest room in the house. For now."</li>
<li>C: "How loud can one year get?"</li></ul>

<h2>How we make it (AI, low credit)</h2>
<div class=box><ul>
<li><b>Nothing here is free.</b> Every AI generation costs ElevenLabs credits (about 78,000 left this month), and the Magnific "unlimited" plan only works inside the Magnific website, not from here. So we use the cheapest models that still look good.</li>
<li><b>9 AI stills</b> on <b>Seedream 5 Lite</b> (the same family as Seedream Pro, about 210 credits each, so about 1,900 in total): the quiet kitchen, the spare room, the doorstep, the boots, the pancakes, homework, the kitchen disco, the height mark and the bedtime story. The carer and the boy are carried from shot to shot as reference images, so they stay the same people.</li>
<li><b>2 real AI video shots</b> on <b>LTX-2 Fast</b> (about 1,450 credits each): the doorbell moment and the bedtime story, where real movement matters most.</li>
<li><b>The rest is animated in the edit for free:</b> slow push-ins, parallax, match cuts on the same rooms, the day counter, captions in Nunito, and the plum end card with the white logo.</li>
<li><b>Sound:</b> a warm British voiceover (ElevenLabs, about 550 credits), music from our free licensed library, and free sound design that grows from silence to a busy home.</li>
<li><b>Total: about 5,500 credits</b>, around 7 percent of what is left. For comparison, one Seedance 2.0 shot at 1080p is about 20,600 credits, and one Kling 2.5 Turbo shot is about 2,100.</li>
<li>To use your own Kling AI account instead, sign in to the Kling AI connector in your claude.ai connector settings first.</li>
</ul></div>

<h2>Brand checks</h2>
<ul>
<li>The child is never alone, never crying and never at a window. He is always with his carer (or the social worker on the doorstep).</li>
<li>AI-generated people are illustrative only, never beside a real name or quote, and the post says so.</li>
<li>Calm, plain, kind voice: "you" and "we", no exclamation marks, no em dashes. "Children in care", never "forever home".</li>
<li>One message and one call to action: Start your enquiry. It carries no obligation.</li>
<li>Fact used: a spare bedroom is where fostering starts. Every household is assessed individually.</li>
</ul>

<h2>Caption</h2>
<div class=full>Is your house a bit too quiet these days?<br><br>Maybe the kids have grown up. Maybe you just have room. Fostering fills a home with boots in the hallway, questions at breakfast and the occasional pancake disaster. And at the end of the day, a different kind of quiet.<br><br>If you have a spare room, we'd love to talk. Start your enquiry at organicfostering.co.uk. It carries no obligation.<br><br>#Fostering #FosterCarers #FosteringUK #OrganicFostering #ChildrenInCare</div>
</body></html>'''
open(f'{OUT}/concept.html', 'w').write(html)
js = f"""const {{ chromium }} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage();
await p.goto('file://{OUT}/concept.html'); await p.waitForTimeout(500);
await p.pdf({{ path: '{OUT}/OF_too_quiet_concept.pdf', format: 'A4', printBackground: true,
  margin: {{ top: '16mm', bottom: '16mm', left: '16mm', right: '16mm' }} }});
await b.close(); }})();"""
subprocess.run(['node', '-e', js], check=True)
os.remove(f'{OUT}/concept.html')
print('concept pdf written')
