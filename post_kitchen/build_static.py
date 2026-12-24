# /// script
# dependencies = ["pillow"]
# ///
"""RKN static post: 'Haven't started your tax return? You've still got time.' (headline post + gold band, guide section 08).
1080 x 1350, built at 2x. Green #0A3C31, cream #F7F4EE, gold #E7C98A (flat), mist #D9E5DE; Manrope 800 + Inter; square corners, no gradients/shadows."""
from PIL import Image, ImageDraw, ImageFont
Z = 2
W, H = 1080 * Z, 1350 * Z
GREEN, CREAM, GOLD, MIST = (10, 60, 49), (247, 244, 238), (231, 201, 138), (217, 229, 222)
P = lambda v: int(round(v * Z))
def font(path, px): return ImageFont.truetype(path, int(round(px * Z)))
img = Image.new('RGB', (W, H), GREEN); d = ImageDraw.Draw(img); M = P(72)

logo = Image.open('assets/logo.png').convert('RGBA')                       # supplied gold logo file
lw = P(300); lh = int(round(logo.height * lw / logo.width))
lg = logo.resize((lw, lh), Image.LANCZOS); img.paste(lg, (M, P(72)), lg)

MAN = font('fonts/Manrope-800.woff', 88)
def tracked(x, y, text, f, fill, em=-0.03):
    for i, ch in enumerate(text):
        d.text((x + f.getlength(text[:i + 1]) - f.getlength(ch) + i * em * f.size, y), ch, font=f, fill=fill, anchor='ls')
B1, LH = P(590), P(92)
tracked(M, B1, 'Haven\u2019t started', MAN, CREAM)
tracked(M, B1 + LH, 'your tax return?', MAN, CREAM)
tracked(M, B1 + 2 * LH, 'You\u2019ve still got time.', MAN, GOLD)

ry = B1 + 2 * LH + P(18) + P(40)                                           # double rule: 224 px, 4 px lines, 40 px under the headline
for off in (0, 8): d.rectangle((M, ry + P(off), M + P(224), ry + P(off + 4) - 1), fill=GOLD)

INT = font('fonts/Inter-Regular.otf', 38)
lines = ['Online returns are due by 31 January 2027.', 'We prepare and file yours.']
sy = ry + P(12) + P(40) + P(28)
for i, t in enumerate(lines): d.text((M, sy + i * P(53)), t, font=INT, fill=MIST, anchor='ls')

BY0, BY1 = P(1040), P(1124)                                                # gold band across the lower third, one short line
d.rectangle((0, BY0, W, BY1), fill=GOLD); mid = (BY0 + BY1) // 2
tx, ty = M + P(4), mid; pts = [(tx, ty + P(2)), (tx + P(12), ty + P(14)), (tx + P(34), ty - P(14))]
for a, b in zip(pts, pts[1:]): d.line([a, b], fill=GREEN, width=P(5))
for (px, py) in pts: d.ellipse((px - P(2.5), py - P(2.5), px + P(2.5), py + P(2.5)), fill=GREEN)
BAND = font('fonts/Inter-Bold.otf', 30); x = M + P(58)
for ch in 'SELF ASSESSMENT FROM \u00A369.99':
    d.text((x, mid), ch, font=BAND, fill=GREEN, anchor='lm'); x += BAND.getlength(ch) + 0.12 * BAND.size
d.text((M, BY1 + P(46)), 'Offer terms and eligibility apply.', font=font('fonts/Inter-Regular.otf', 26), fill=MIST, anchor='ls')

FB = H - P(72); d.rectangle((M, FB - P(50), W - M, FB - P(50) + 1), fill=(34, 86, 74))
LAB = font('fonts/Inter-SemiBold.otf', 24)
def spaced(x, y, text, f, fill, em=0.16, right=False):
    total = sum(f.getlength(c) for c in text) + em * f.size * (len(text) - 1)
    if right: x -= total
    for c in text: d.text((x, y), c, font=f, fill=fill, anchor='ls'); x += f.getlength(c) + em * f.size
spaced(M, FB, 'RKNACCOUNTANCY.CO.UK', LAB, CREAM); spaced(W - M, FB, '0161 566 1549', LAB, CREAM, em=0.08, right=True)
img.save('RKN_static_tax_return_2160x2700.png'); img.resize((1080, 1350), Image.LANCZOS).save('RKN_static_tax_return_1080x1350.png')
print('ok', lines)
