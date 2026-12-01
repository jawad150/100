"""Idea PDF for the Hulk Marketing static post (lead concept: AI voice agents, "Closed at six.").
-> reel/hulk_marketing/closed_at_six/Hulk_static_post_idea.pdf"""
import os, base64, subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FON = f'{ROOT}/workspace_sol/fonts'
OUT = f'{ROOT}/reel/hulk_marketing/closed_at_six'


def ff(name, w):
    b = base64.b64encode(open(f'{FON}/{name}', 'rb').read()).decode()
    return f"@font-face{{font-family:P;font-weight:{w};src:url(data:font/ttf;base64,{b})}}"


html = f'''<!doctype html><html><head><meta charset=utf-8><style>
{ff('Poppins-Regular.ttf', 400)}{ff('Poppins-Medium.ttf', 500)}{ff('Poppins-SemiBold.ttf', 600)}{ff('Poppins-Bold.ttf', 700)}{ff('Poppins-Black.ttf', 900)}
@page{{size:A4;margin:15mm}}
body{{font-family:P;color:#101215;font-size:10pt;margin:0}}
.kick{{font-weight:700;letter-spacing:.14em;font-size:8pt;color:#3DAA0A}}
h1{{font-weight:900;font-size:25pt;margin:1.5mm 0 1mm;line-height:1.06}} h1 span{{color:#3DAA0A}}
h2{{font-weight:900;font-size:13pt;margin:6mm 0 2.4mm;page-break-after:avoid}}
p{{line-height:1.55;margin:0 0 2.3mm}}
.hero{{background:#101215;color:#F3F5F0;border-radius:3mm;padding:5mm 6mm;margin:3mm 0 4mm}}
.hero .l1{{font-weight:900;font-size:21pt;line-height:1.08}} .hero .l2{{font-weight:900;font-size:21pt;line-height:1.08;color:#9DEF69}}
.hero .sub{{margin-top:2.5mm;color:#C9CED3;line-height:1.5}} .pill{{display:inline-block;margin-top:3mm;background:#9DEF69;color:#101215;font-weight:800;border-radius:20mm;padding:1.6mm 5mm}}
table{{width:100%;border-collapse:collapse}} td{{border-bottom:1px solid #E1E6DC;padding:2.4mm 2mm;vertical-align:top;line-height:1.5}}
td.k{{width:34mm;font-weight:800;color:#3DAA0A;font-size:8.6pt;letter-spacing:.04em}}
.alt{{border:1.5px solid #E1E6DC;border-radius:3mm;padding:3.5mm 4.5mm;margin-bottom:3mm;page-break-inside:avoid}} .alt b.t{{font-weight:900;font-size:11.5pt}}
.alt .h{{font-weight:800;margin:1mm 0}} .alt .h span{{color:#3DAA0A}}
.wf{{display:flex;gap:5mm;align-items:flex-start}} .frame{{width:58mm;height:72.5mm;flex:none;background:#101215;border-radius:2mm;position:relative;overflow:hidden;color:#fff;font-size:6pt}}
.frame .a{{position:absolute;left:4mm;top:4mm;color:#9DEF69;font-weight:900}} .frame .b{{position:absolute;left:4mm;top:11mm;font-weight:900;font-size:10pt;line-height:1.05}} .frame .b span{{color:#9DEF69}}
.frame .c{{position:absolute;left:4mm;top:30mm;width:50mm;color:#C9CED3}} .frame .d{{position:absolute;left:4mm;top:40mm;background:#9DEF69;color:#101215;font-weight:800;border-radius:8mm;padding:1mm 3mm}}
.frame .e{{position:absolute;right:0;bottom:0;width:58mm;height:22mm;background:linear-gradient(160deg,#3a2a12,#0f1a10);border-left:1px solid #9DEF69;border-top:1px solid #9DEF69;border-top-left-radius:3mm}}
.frame .e i{{position:absolute;font-style:normal;background:rgba(255,255,255,.12);border:1px solid rgba(157,239,105,.7);border-radius:1.5mm;padding:.8mm 1.6mm;color:#fff}}
ul{{margin:0;padding-left:5mm;line-height:1.55}} li{{margin-bottom:1mm}}
</style></head><body>
<div class=kick>HULK MARKETING · STATIC POST IDEA · 1080 × 1350 · INSTAGRAM / FACEBOOK / LINKEDIN</div>
<h1>Closed at six. <span>Still taking bookings at midnight.</span></h1>
<p>The lead idea puts the spotlight on Hulk's <b>AI Automation</b> service (voice agents and business automation, straight from hulkmarketing.co.uk), the one service we have not shown yet. It follows your three references: one cinematic scene, a bold two-line headline with the second line in the brand colour, one supporting line, a pill button, the logo top-left, and one glowing element that carries the idea.</p>

<div class=hero><div class=l1>Closed at six.</div><div class=l2>Still taking bookings at midnight.</div>
<div class=sub>AI voice agents that answer every call, book the appointment and never clock off.</div><div class=pill>Get my free audit ↗</div></div>

<h2>The concept</h2>
<p><b>The picture:</b> a local high-street shop at night. Shutters half down, the "Closed" sign turned, lights off. But on the counter inside, a phone is lit up, and a Hulk-green neon sound wave rises out of it: somebody is still answering. Around the phone float three glassy 3D notification cards: "Call answered · 23:47", "Booking confirmed · Tue 10:30", "Missed calls: 0".</p>
<p><b>Why it works:</b> every owner knows the feeling of missed calls after closing time. The image shows the problem (a dark, closed shop) and the fix (a glowing phone that keeps working) in one look. The neon line echoes your "Same business. Bigger opportunities." reference without repeating it.</p>
<p><b>Who it is for:</b> owner-run local businesses that live on the phone: barbers, salons, clinics, restaurants, taxi firms, trades. These match Hulk's own client list (taxi firms, restaurants, retail).</p>

<h2>Post content</h2>
<table>
<tr><td class=k>LOGO</td><td>The official HULK MARKETING logo (lime HULK box + MARKETING), top-left, from hulkmarketing.co.uk.</td></tr>
<tr><td class=k>HEADLINE</td><td><b>Closed at six.</b> (white) / <b>Still taking bookings at midnight.</b> (Hulk green)</td></tr>
<tr><td class=k>SUPPORTING LINE</td><td>AI voice agents that answer every call, book the appointment and never clock off.</td></tr>
<tr><td class=k>BUTTON</td><td>Get my free audit ↗ (Hulk's own offer: "Free business audit")</td></tr>
<tr><td class=k>SMALL PRINT</td><td>hulkmarketing.co.uk</td></tr>
<tr><td class=k>FLOATING CARDS</td><td>Call answered · 23:47 &nbsp;|&nbsp; Booking confirmed · Tue 10:30 &nbsp;|&nbsp; Missed calls: 0</td></tr>
<tr><td class=k>LOOK</td><td>Dark night scene, warm sodium street light, Hulk-green neon outline and sound wave, glass UI cards with soft glow, bold Poppins type, like your reference designs.</td></tr>
</table>

<h2>Layout sketch</h2>
<div class=wf><div class=frame><div class=a>HULK MARKETING</div><div class=b>Closed at six.<br><span>Still taking bookings<br>at midnight.</span></div>
<div class=c>AI voice agents that answer every call, book the appointment and never clock off.</div><div class=d>Get my free audit ↗</div>
<div class=e><i style="left:3mm;top:3mm">Call answered · 23:47</i><i style="left:24mm;top:9mm">Booking confirmed · Tue 10:30</i><i style="left:6mm;top:15mm">Missed calls: 0</i></div></div>
<div><p><b>Top-left:</b> logo, then the two-line headline and the supporting line, with the button underneath.</p>
<p><b>Right and bottom:</b> the night shopfront fills the frame. A neon-green outline traces the shop window, and the glowing phone sits inside it with its sound wave and the three floating cards.</p>
<p><b>Making it:</b> one AI scene (Seedream 5 Lite, about 210 credits; two takes about 420) for the photo. All text, the logo, the neon line and the cards are added in design, so the words are always sharp and spelled right.</p></div></div>

<h2>Two other directions (if you prefer)</h2>
<div class=alt><b class=t>B · Your ad budget has a hole in it.</b> (PPC and conversion)
<div class=h>Your ad budget <span>has a hole in it.</span></div>
A glossy 3D bucket of pound coins leaking through three holes labelled "Slow website", "No tracking" and "Wrong keywords", with a green Hulk patch sealing one. Line: "Google and Meta ads that stop leaking and start converting." Button: Get my free audit.</div>
<div class=alt><b class=t>C · Page two is where businesses go to hide.</b> (SEO)
<div class=h>Page two is where <span>businesses go to hide.</span></div>
A 3D stack of search-result cards on a cliff edge: the top three glow green, and one shopfront card is slipping off the edge onto "Page 2" below. Line: "SEO that gets you onto page one and keeps you there." Button: Get my free audit.</div>

<h2>Caption (lead idea)</h2>
<p>Your shop closes at six. Your customers don't stop calling.<br>Every missed call after hours is a booking that goes to whoever picks up. Our AI voice agents answer every call, book the appointment and pass you the details, day and night.<br>Want to see how many calls you are missing? Get a free business audit at hulkmarketing.co.uk.<br>#AIAutomation #SmallBusinessUK #VoiceAI #DigitalMarketing #HulkMarketing</p>

<h2>Notes</h2>
<ul><li>No made-up statistics or client claims on the post. Every line describes what the service does.</li>
<li>One of your references shows a different "H hulk" logo. I will use the official logo from hulkmarketing.co.uk unless you send me the newer one.</li></ul>
</body></html>'''
open(f'{OUT}/idea.html', 'w').write(html)
js = f"""const {{ chromium }} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage();
await p.goto('file://{OUT}/idea.html'); await p.waitForTimeout(500);
await p.pdf({{ path: '{OUT}/Hulk_static_post_idea.pdf', format: 'A4', printBackground: true,
  margin: {{ top: '15mm', bottom: '15mm', left: '15mm', right: '15mm' }} }});
await b.close(); }})();"""
subprocess.run(['node', '-e', js], check=True)
os.remove(f'{OUT}/idea.html')
print('idea pdf written')
