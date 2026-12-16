# /// script
# dependencies = ["pillow"]
# ///
"""RKN offer post (guide section 08: headline post + gold band across the lower third), 1080 x 1350, built at 2x.
Live offer wording and price from rknaccountancy.co.uk (checked 16 Dec 2026): "Leave Self Assessment to us.", 71% off, 
£69.99 (was £241.34), "Hand over your figures and we prepare and file your return with HMRC.", "Offer terms and eligibility apply."
Brand: green #0A3C31, cream #F7F4EE, gold #E7C98A (flat), mist #D9E5DE; Manrope 800 + Inter; square corners, no gradients/shadows."""
from PIL import Image, ImageDraw, ImageFont

import sys
Z = 2
GREEN, CREAM, GOLD, MIST, LINE = (10, 60, 49), (247, 244, 238), (231, 201, 138), (217, 229, 222), (220, 229, 221)
P = lambda v: int(round(v * Z))
def font(path, px): return ImageFont.truetype(path, int(round(px * Z)))

def build(out, height, logo_y, b1, band_y, band_text, foot_bottom):
    W, H = 1080 * Z, height * Z
    img = Image.new('RGB', (W, H), GREEN); d = ImageDraw.Draw(img); M = P(72)
    logo = Image.open('assets/logo.png').convert('RGBA')
    lw = P(300); lh = int(round(logo.height * lw / logo.width))
    lg = logo.resize((lw, lh), Image.LANCZOS); img.paste(lg, (M, P(logo_y)), lg)
    MAN = font('fonts/Manrope-800.woff', 88)
    def tracked(x, y, text, f, fill, em=-0.03):
        for i, ch in enumerate(text):
            d.text((x + f.getlength(text[:i + 1]) - f.getlength(ch) + i * em * f.size, y), ch, font=f, fill=fill, anchor='ls')
    B1, LH = P(b1), P(92)
    tracked(M, B1, 'Self Assessment is', MAN, CREAM); tracked(M, B1 + LH, 'due 31 January.', MAN, CREAM); tracked(M, B1 + 2 * LH, 'Leave it to us.', MAN, GOLD)
    ry = B1 + 2 * LH + P(18) + P(40)
    for off in (0, 8): d.rectangle((M, ry + P(off), M + P(224), ry + P(off + 4) - 1), fill=GOLD)
    INT = font('fonts/Inter-Regular.otf', 38)
    words = 'Hand over your figures and we prepare and file your return with HMRC.'.split(' '); lines, cur = [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if INT.getlength(t) <= P(900): cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur); assert len(lines) <= 2
    sy = ry + P(12) + P(40) + P(28)
    for i, t in enumerate(lines): d.text((M, sy + i * P(53)), t, font=INT, fill=MIST, anchor='ls')
    BY0, BY1 = P(band_y), P(band_y + 84)
    d.rectangle((0, BY0, W, BY1), fill=GOLD); mid = (BY0 + BY1) // 2
    tx, ty = M + P(4), mid; pts = [(tx, ty + P(2)), (tx + P(12), ty + P(14)), (tx + P(34), ty - P(14))]
    for a, b in zip(pts, pts[1:]): d.line([a, b], fill=GREEN, width=P(5))
    for (px, py) in pts: d.ellipse((px - P(2.5), py - P(2.5), px + P(2.5), py + P(2.5)), fill=GREEN)
    BAND = font('fonts/Inter-Bold.otf', 30); x = M + P(58)
    for ch in band_text: d.text((x, mid), ch, font=BAND, fill=GREEN, anchor='lm'); x += BAND.getlength(ch) + 0.12 * BAND.size
    d.text((M, BY1 + P(46)), 'Offer terms and eligibility apply.', font=font('fonts/Inter-Regular.otf', 26), fill=MIST, anchor='ls')
    FB = P(foot_bottom); d.rectangle((M, FB - P(50), W - M, FB - P(50) + 1), fill=(34, 86, 74))
    LAB = font('fonts/Inter-SemiBold.otf', 24)
    def spaced(x, y, text, f, fill, em=0.16, right=False):
        total = sum(f.getlength(c) for c in text) + em * f.size * (len(text) - 1)
        if right: x -= total
        for c in text: d.text((x, y), c, font=f, fill=fill, anchor='ls'); x += f.getlength(c) + em * f.size
    spaced(M, FB, 'RKNACCOUNTANCY.CO.UK', LAB, CREAM); spaced(W - M, FB, '0161 566 1549', LAB, CREAM, em=0.08, right=True)
    img.resize((1080, height), Image.LANCZOS).save(out + '.png'); print('saved', out)

SITE = '71% OFF: \u00A369.99, WAS \u00A3241.34'      # live site wording
FROM = 'SELF ASSESSMENT FROM \u00A369.99'              # wording requested in the chat (not yet on the live site)
build('RKN_offer_post_1080x1350', 1350, 72, 590, 1040, SITE, 1278)
build('RKN_offer_post_from_1080x1350', 1350, 72, 590, 1040, FROM, 1278)
# Story / Reel cover, 1080 x 1920: keep the top 250 and bottom 340 px clear
build('RKN_offer_story_1080x1920', 1920, 290, 800, 1250, SITE, 1560)
build('RKN_offer_story_from_1080x1920', 1920, 290, 800, 1250, FROM, 1560)
