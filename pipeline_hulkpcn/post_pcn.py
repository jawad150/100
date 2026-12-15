"""Hulk Marketing static post "Penalty Charge Notice" - 1080x1350, drawn in code (no credits).
A UK parking ticket (white slip, Hulk lime accents) tucked under a windscreen wiper, issued to "your business" for its online offences.
-> reel/hulk_marketing/penalty_charge_notice/penalty_charge_notice.png + .jpg"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
FON = f'{ROOT}/workspace_sol/fonts'
MONO = '/usr/share/fonts/truetype/jetbrains-mono'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
OUT = f'{ROOT}/reel/hulk_marketing/penalty_charge_notice'
S = 2
W, H = 1080, 1350
INK = (16, 18, 21)
LIME = (157, 239, 105)
WHITE = (255, 255, 255)
SOFT = (196, 201, 206)
YEL = (255, 212, 0)
PAPER = (246, 245, 240)
GREY = (92, 96, 102)
BLK = (20, 20, 20)
rng = np.random.default_rng(47)

OFFENCES = [
    ('01', 'No post for 14 months'),
    ('02', '3 reviews left unanswered'),
    ('03', 'Opening hours wrong since 2022'),
    ('04', 'Website loads in 9 seconds'),
]


def P(w, size):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
    return ImageFont.truetype(f'{FON}/Poppins-{names[w]}.ttf', int(size * S))


def M(w, size):
    return ImageFont.truetype(f'{MONO}/JetBrainsMono-{w}.ttf', int(size * S))


def tx(d, x, y, t, f, fill, anchor='la', track=0):
    if not track:
        d.text((x * S, y * S), t, font=f, fill=fill, anchor=anchor)
        return
    w = sum(f.getlength(c) for c in t) / S + track * (len(t) - 1)
    x0 = {'l': x, 'm': x - w / 2, 'r': x - w}[anchor[0]]
    for c in t:
        d.text((x0 * S, y * S), c, font=f, fill=fill, anchor='l' + anchor[1])
        x0 += f.getlength(c) / S + track


def dashed(d, x0, x1, y, col, dash=10, gap=7, w=2):
    x = x0
    while x < x1:
        d.line([(x * S, y * S), (min(x + dash, x1) * S, y * S)], fill=col, width=w * S)
        x += dash + gap


# ------------------------------------------------------------------ background: dark windscreen glass
def background():
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
    yn, xn = yy / (H * S), xx / (W * S)
    base = np.array(INK, np.float32)
    img = np.ones((H * S, W * S, 3), np.float32) * base
    img += (1 - yn[..., None]) * np.array([6, 10, 12], np.float32)          # faint sky reflection at the top
    for c, wdt, k in [(0.30, 0.10, 10), (0.62, 0.05, 7), (0.80, 0.16, 5)]:  # diagonal glass reflections
        d = (xn + 0.55 * yn) - (c + 0.3)
        img += np.exp(-(d / wdt) ** 2)[..., None] * k
    img += rng.normal(0, 1.6, img.shape[:2])[..., None]
    # a few raindrops on the glass
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(lay)
    for _ in range(70):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(2, 6)
        g.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r * 1.15) * S], fill=(255, 255, 255, int(rng.uniform(10, 26))))
        g.ellipse([(x - r * 0.35) * S, (y - r * 0.6) * S, (x + r * 0.05) * S, (y - r * 0.2) * S], fill=(255, 255, 255, 40))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.6 * S)))
    return im


# ------------------------------------------------------------------ the ticket
TW, TH = 820, 800


def ticket():
    im = Image.new('RGBA', (TW * S, TH * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # body with a torn zig-zag bottom edge
    zig = []
    n = 34
    for i in range(n + 1):
        x = TW * i / n
        zig.append((x * S, (TH - (10 if i % 2 else 0)) * S))
    d.polygon([(0, 0), (TW * S, 0)] + zig[::-1], fill=PAPER)
    # paper texture
    a = np.asarray(im).astype(np.float32)
    noise = rng.normal(0, 3.5, a.shape[:2])
    a[..., :3] += noise[..., None] * (a[..., 3:4] > 0)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    # hazard stripes + black title block
    d.rectangle([0, 0, TW * S, 120 * S], fill=BLK)
    for k in range(-2, 40):
        x = k * 30
        d.polygon([(x * S, 0), ((x + 15) * S, 0), ((x + 3) * S, 16 * S), ((x - 12) * S, 16 * S)], fill=LIME)
    tx(d, TW / 2, 38, 'PENALTY CHARGE NOTICE', P('black', 47), WHITE, 'mt')
    tx(d, TW / 2, 92, 'BUSINESS VISIBILITY ENFORCEMENT', M('Bold', 17), LIME, 'mt', track=3)
    m22 = M('Bold', 22)
    tx(d, 34, 140, 'PCN No.  HM-2027-0047', m22, BLK)
    tx(d, TW - 34, 140, 'ISSUED: TODAY 09:14', m22, BLK, 'ra')
    dashed(d, 34, TW - 34, 182, BLK)
    lab = M('Bold', 18)
    tx(d, 34, 198, 'ISSUED TO', lab, GREY, track=3)
    tx(d, 34, 222, 'Your business', P('xb', 36), BLK)
    tx(d, 430, 198, 'LOCATION', lab, GREY, track=3)
    tx(d, 430, 222, 'Page 2 of Google', P('xb', 36), BLK)
    dashed(d, 34, TW - 34, 286, BLK)
    tx(d, 34, 302, 'CONTRAVENTIONS', lab, GREY, track=3)
    y = 334
    for code, text in OFFENCES:
        d.rectangle([34 * S, y * S, 96 * S, (y + 50) * S], fill=BLK)
        tx(d, 65, y + 25, code, M('ExtraBold', 26), LIME, 'mm')
        tx(d, 118, y + 25, text, P('sb', 31), BLK, 'lm')
        y += 62
    # penalty box
    py = y + 14
    d.rectangle([34 * S, py * S, (TW - 34) * S, (py + 118) * S], fill=LIME, outline=BLK, width=5 * S)
    tx(d, 58, py + 16, 'PENALTY', lab, BLK, track=3)
    tx(d, 58, py + 98, '37 lost customers', P('black', 50), BLK, 'ls')
    tx(d, TW - 58, py + 98, 'this month', P('sb', 28), BLK, 'rs')
    # barcode + appeal
    by = py + 132
    x = 34
    while x < 380:
        wbar = rng.choice([2, 2, 3, 4, 6])
        d.rectangle([x * S, by * S, (x + wbar) * S, (by + 42) * S], fill=BLK)
        x += wbar + rng.choice([2, 3, 4])
    tx(d, TW - 34, by - 2, 'TO APPEAL:', M('Bold', 20), BLK, 'ra', track=2)
    tx(d, TW - 34, by + 22, 'hulkmarketing.co.uk/audit/', M('ExtraBold', 21), BLK, 'ra')
    return im


def wiper(im):
    """windscreen wiper blade lying across the top of the ticket"""
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(lay)
    p0, p1 = (-40, 303), (1120, 368)
    for wdt, col in [(46, (0, 0, 0, 120)), (30, (34, 36, 40, 255)), (12, (58, 62, 68, 255))]:
        g.line([(p0[0] * S, (p0[1] + (10 if col[3] == 120 else 0)) * S), (p1[0] * S, (p1[1] + (10 if col[3] == 120 else 0)) * S)],
               fill=col, width=wdt * S)
    g.line([(p0[0] * S, (p0[1] + 13) * S), (p1[0] * S, (p1[1] + 13) * S)], fill=(10, 10, 12, 255), width=8 * S)   # rubber
    g.line([(p0[0] * S, (p0[1] - 9) * S), (p1[0] * S, (p1[1] - 9) * S)], fill=(110, 116, 124, 255), width=2 * S)  # highlight
    shadow = lay.split()[3].filter(ImageFilter.GaussianBlur(10 * S))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sh.putalpha(shadow.point(lambda v: int(v * 0.45)))
    im.alpha_composite(sh, (0, 14 * S))
    im.alpha_composite(lay)


def logo(im, x, y, w):
    lg = Image.open(LOGO).convert('RGBA')
    lg = lg.resize((int(w * S), int(lg.height * w / lg.width * S)), Image.LANCZOS)
    im.alpha_composite(lg, (int(x * S), int(y * S)))


def pill(im, cx, y, label, h=84):
    d = ImageDraw.Draw(im)
    f = P('xb', 34)
    tw = f.getlength(label) / S
    w = tw + 44 + 34 + 60
    x0 = cx - w / 2
    d.rounded_rectangle([x0 * S, y * S, (x0 + w) * S, (y + h) * S], radius=h // 2 * S, fill=LIME)
    d.text(((x0 + 44) * S, (y + h / 2) * S), label, font=f, fill=INK, anchor='lm')
    ax, ay = x0 + 44 + tw + 18, y + h / 2
    d.line([(ax * S, ay * S), ((ax + 32) * S, ay * S)], fill=INK, width=6 * S)
    d.line([((ax + 19) * S, (ay - 13) * S), ((ax + 32) * S, ay * S), ((ax + 19) * S, (ay + 13) * S)], fill=INK, width=6 * S)


def build():
    im = background()
    d = ImageDraw.Draw(im)
    logo(im, 56, 56, 190)
    tx(d, W - 56, 66, 'NOTICE TO ALL BUSINESSES', M('Bold', 17), LIME, 'ra', track=3)
    tx(d, W / 2, 118, 'You’ve been fined.', P('black', 82), WHITE, 'mt')
    tx(d, W / 2, 222, 'You just didn’t notice.', P('xb', 50), LIME, 'mt')
    # ticket, slightly rotated, with a soft shadow
    t = ticket().rotate(-3.2, resample=Image.BICUBIC, expand=True)
    tx0, ty0 = int((W * S - t.width) / 2), int(300 * S)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    a = t.split()[3].point(lambda v: int(v * 0.65))
    blk = Image.new('RGBA', t.size, (0, 0, 0, 255))
    blk.putalpha(a)
    sh.alpha_composite(blk, (tx0 + 14 * S, ty0 + 22 * S))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16 * S)))
    im.alpha_composite(t, (tx0, ty0))
    wiper(im)
    pill(im, W / 2, 1196, 'Appeal today. Get your free audit')
    d = ImageDraw.Draw(im)
    tx(d, W / 2, 1296, 'hulkmarketing.co.uk/audit/', P('med', 24), SOFT, 'mt')
    return im


def main(name='penalty_charge_notice'):
    os.makedirs(OUT, exist_ok=True)
    im = build().convert('RGB').resize((W, H), Image.LANCZOS)
    im.save(f'{OUT}/{name}.png')
    im.save(f'{OUT}/{name}.jpg', quality=93)
    print('saved', OUT)


if __name__ == '__main__':
    main()
