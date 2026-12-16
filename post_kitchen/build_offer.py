# /// script
# dependencies = ["pillow"]
# ///
"""RKN offer post (guide section 08: headline post + gold band across the lower third), 1080 x 1350, built at 2x.
Live offer wording and price from rknaccountancy.co.uk (checked 16 Dec 2026): "Leave Self Assessment to us.", 71% off, 
£69.99 (was £241.34), "Hand over your figures and we prepare and file your return with HMRC.", "Offer terms and eligibility apply."
Brand: green #0A3C31, cream #F7F4EE, gold #E7C98A (flat), mist #D9E5DE; Manrope 800 + Inter; square corners, no gradients/shadows."""
from PIL import Image, ImageDraw, ImageFont

Z = 2
W, H = 1080 * Z, 1350 * Z
GREEN, CREAM, GOLD, MIST, LINE = (10, 60, 49), (247, 244, 238), (231, 201, 138), (217, 229, 222), (220, 229, 221)
P = lambda v: int(round(v * Z))
def font(path, px): return ImageFont.truetype(path, int(round(px * Z)))

img = Image.new('RGB', (W, H), GREEN)
d = ImageDraw.Draw(img)
M = P(72)

# logo: top left, 300 px wide, supplied file, on green
logo = Image.open('assets/logo.png').convert('RGBA')
lw = P(300); lh = int(round(logo.height * lw / logo.width))
lg = logo.resize((lw, lh), Image.LANCZOS); img.paste(lg, (M, P(72)), lg)

# headline: Manrope 800, 88 px, tracking -0.03em, three lines, cream with the last line gold
MAN = font('fonts/Manrope-800.woff', 88)
def tracked(x, y, text, f, fill, em=-0.03):
    for i, ch in enumerate(text):
        d.text((x + f.getlength(text[:i + 1]) - f.getlength(ch) + i * em * f.size, y), ch, font=f, fill=fill, anchor='ls')
B1, LH = P(590), P(92)
tracked(M, B1, 'Self Assessment is', MAN, CREAM)
tracked(M, B1 + LH, 'due 31 January.', MAN, CREAM)
tracked(M, B1 + 2 * LH, 'Leave it to us.', MAN, GOLD)

# double rule: 224 px wide, 4 px lines, 40 px under the headline
ry = B1 + 2 * LH + P(18) + P(40)
for off in (0, 8):
    d.rectangle((M, ry + P(off), M + P(224), ry + P(off + 4) - 1), fill=GOLD)

# supporting line: Inter 400 at 38 px, two lines at most
INT = font('fonts/Inter-Regular.otf', 38)
words = 'Hand over your figures and we prepare and file your return with HMRC.'.split(' ')
lines, cur = [], ''
for w_ in words:
    t = (cur + ' ' + w_).strip()
    if INT.getlength(t) <= P(900): cur = t
    else: lines.append(cur); cur = w_
lines.append(cur); assert len(lines) <= 2, lines
sy = ry + P(12) + P(40) + P(28)
for i, t in enumerate(lines): d.text((M, sy + i * P(53)), t, font=INT, fill=MIST, anchor='ls')

# gold band across the lower third: one short line, green on gold, with the single-stroke gold-brand tick
BY0, BY1 = P(1040), P(1124)
d.rectangle((0, BY0, W, BY1), fill=GOLD)
mid = (BY0 + BY1) // 2
tx, ty = M + P(4), mid                                     # tick: single round-ended stroke
pts = [(tx, ty + P(2)), (tx + P(12), ty + P(14)), (tx + P(34), ty - P(14))]
for a, b in zip(pts, pts[1:]): d.line([a, b], fill=GREEN, width=P(5))
for (px, py) in pts: d.ellipse((px - P(2.5), py - P(2.5), px + P(2.5), py + P(2.5)), fill=GREEN)
BAND = font('fonts/Inter-Bold.otf', 30)
text = '71% OFF: £69.99, WAS £241.34'
x = M + P(58)
for ch in text:                                           # caps tracked about 0.12em
    d.text((x, mid), ch, font=BAND, fill=GREEN, anchor='lm'); x += BAND.getlength(ch) + 0.12 * BAND.size

# offer small print (required wording), smallest text 26 px
SMALL = font('fonts/Inter-Regular.otf', 26)
d.text((M, BY1 + P(46)), 'Offer terms and eligibility apply.', font=SMALL, fill=MIST, anchor='ls')

# contact footer: hairline, web address (label style) left, phone right
FB = H - P(72)
d.rectangle((M, FB - P(50), W - M, FB - P(50) + max(1, Z) - 1), fill=(34, 86, 74))
LAB = font('fonts/Inter-SemiBold.otf', 24)
def spaced(x, y, text, f, fill, em=0.16, anchor='ls', right=False):
    total = sum(f.getlength(c) for c in text) + em * f.size * (len(text) - 1)
    if right: x -= total
    for c in text:
        d.text((x, y), c, font=f, fill=fill, anchor=anchor); x += f.getlength(c) + em * f.size
spaced(M, FB, 'RKNACCOUNTANCY.CO.UK', LAB, CREAM)
spaced(W - M, FB, '0161 566 1549', LAB, CREAM, em=0.08, right=True)

img.save('RKN_offer_post_2160x2700.png')
img.resize((1080, 1350), Image.LANCZOS).save('RKN_offer_post_1080x1350.png')
print('ok', lines)
