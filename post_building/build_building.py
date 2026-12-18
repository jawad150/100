# /// script
# dependencies = ["numpy", "pillow"]
# ///
"""RKN 'Expert accounting & tax support.' post, two grounds: GREEN and WHITE (cream). 1080 x 1350, built at 2x.
Brand (guide v1.0, Dec 2026): green #0A3C31, green-deep #062B23, cream #F7F4EE, gold #E7C98A (flat), mist #D9E5DE; Manrope 800 + Inter.
White ground: logo sits on a green panel (guide: gold logo only on green or deep green)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops

Z = 2
W, H = 1080 * Z, 1350 * Z
GREEN, DEEP, LIGHT = (10, 60, 49), (6, 43, 35), (21, 86, 71)
CREAM, GOLD, MIST, SLATE, LINE = (247, 244, 238), (231, 201, 138), (217, 229, 222), (61, 74, 69), (220, 229, 221)
P = lambda v: int(round(v * Z))
def font(path, px): return ImageFont.truetype(path, int(round(px * Z)))
MAN = lambda px: font('fonts/Manrope-800.woff', px)

logo = Image.open('assets/logo_site.png').convert('RGBA')           # RKN's own 1600 px file
photo = Image.open('assets/building_graded.png').convert('RGB')

def tracked(d, cx, y, text, f, fill, em=-0.03):
    n = len(text); total = f.getlength(text) + (n - 1) * em * f.size; x = cx - total / 2
    for i, ch in enumerate(text):
        d.text((x + f.getlength(text[:i + 1]) - f.getlength(ch) + i * em * f.size, y), ch, font=f, fill=fill, anchor='ls')
def spaced(d, x, y, text, f, fill, em=0.16, align='l'):
    total = sum(f.getlength(c) for c in text) + em * f.size * (len(text) - 1)
    if align == 'c': x -= total / 2
    if align == 'r': x -= total
    for c in text: d.text((x, y), c, font=f, fill=fill, anchor='ls'); x += f.getlength(c) + em * f.size
def double_rule(d, cx, y, w=224):
    for off in (0, 8): d.rectangle((cx - P(w / 2), y + P(off), cx + P(w / 2), y + P(off + 4) - 1), fill=GOLD)

def build(variant):
    green = variant == 'green'
    img = Image.new('RGB', (W, H), GREEN if green else CREAM)
    d = ImageDraw.Draw(img)
    if green:                                                         # the guide's one gradient: soft radial, green-light centre to green-deep edges
        yy, xx = np.mgrid[0:H:4, 0:W:4]
        r = np.sqrt(((xx - W * 0.5) / (W * 0.75)) ** 2 + ((yy - H * 0.42) / (H * 0.7)) ** 2); t = np.clip(r, 0, 1)[..., None]
        grad = np.array(LIGHT) * (1 - t) ** 1.2 + np.array(GREEN) * (1 - np.abs(t - 0.45) * 1.2).clip(0, 1) * 0 + np.array(DEEP) * t ** 1.2
        base = np.array(GREEN) * (1 - t) + np.array(DEEP) * t
        base = base * 0.82 + np.array(LIGHT) * 0.18 * (1 - t)
        img = Image.fromarray(base.astype(np.uint8)).resize((W, H), Image.BICUBIC); d = ImageDraw.Draw(img)
    else:                                                             # white ground: green panel at the top carries the logo
        d.rectangle((0, 0, W, P(296)), fill=GREEN)
        d.rectangle((0, P(296), W, P(302) - 1), fill=GOLD)

    # logo: bigger, centred, on green
    lw = P(620); lh = int(round(logo.height * lw / logo.width))
    lg = logo.resize((lw, lh), Image.LANCZOS)
    img.paste(lg, ((W - lw) // 2, P(72)), lg)
    d = ImageDraw.Draw(img)

    cx = W // 2
    if green:
        tracked(d, cx, P(384), 'Expert accounting &', MAN(80), CREAM)
        tracked(d, cx, P(472), 'tax support.', MAN(80), GOLD)
        double_rule(d, cx, P(512))
        top = 574
    else:
        tracked(d, cx, P(398), 'Expert accounting &', MAN(80), GREEN)
        tracked(d, cx, P(486), 'tax support.', MAN(80), GREEN)
        double_rule(d, cx, P(526))
        top = 582

    # building photo in a square-cornered frame (flat gold outline, offset), road cropped out
    pw = P(800); ph = int(round(photo.height * pw / photo.width))
    ph_img = photo.resize((pw, ph), Image.LANCZOS)
    px0, py0 = (W - pw) // 2, P(top)
    o = P(14)
    d.rectangle((px0 - o, py0 - o, px0 + pw + o, py0 + ph + o), outline=GOLD, width=P(3))
    img.paste(ph_img, (px0, py0))
    bottom = top + ph / Z

    # three service labels: ledger numerals with hairlines (the guide's device, no clip-art icons)
    ly = bottom + 56
    cols = [(1080 * 0.2, '01', 'Accounting'), (1080 * 0.5, '02', 'Tax & VAT'), (1080 * 0.8, '03', 'Business advice')]
    NUM, LAB = font('fonts/Inter-SemiBold.otf', 22), font('fonts/Inter-SemiBold.otf', 34)
    for x_, n_, t_ in cols:
        d.rectangle((P(x_ - 130), P(ly), P(x_ + 130), P(ly) + P(1.5)), fill=(40, 98, 84) if green else LINE)
        spaced(d, P(x_), P(ly + 34), n_, NUM, GOLD if green else SLATE, em=0.16, align='c')
        d.text((P(x_), P(ly + 84)), t_, font=LAB, fill=CREAM if green else GREEN, anchor='ms')

    # contact footer band (guide: green-deep band that closes every piece)
    fy = 1262
    d.rectangle((0, P(fy), W, H), fill=DEEP)
    d.rectangle((0, P(fy), W, P(fy) + P(2) - 1), fill=GOLD)
    FL = font('fonts/Inter-SemiBold.otf', 24)
    spaced(d, P(72), P(fy + 56), 'RKNACCOUNTANCY.CO.UK', FL, CREAM, em=0.16)
    spaced(d, W - P(72), P(fy + 56), '0161 566 1549', FL, CREAM, em=0.08, align='r')
    out = f'RKN_building_{variant}'
    img.save(out + '_2160x2700.png'); img.resize((1080, 1350), Image.LANCZOS).save(out + '_1080x1350.png')
    print(variant, 'photo bottom', round(bottom), 'labels baseline', round(ly + 84))
build('green'); build('white')
