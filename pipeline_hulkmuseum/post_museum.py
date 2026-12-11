"""Hulk Marketing static post "Is your page a museum piece?" - 1080x1350 (4:5), drawn in code (0 credits).
A dark gallery: a spotlight falls on a plinth with a glass case. Inside the case, a phone on a stand shows a dusty,
abandoned business profile ("Last post: 14 months ago"). A brass plaque reads like a museum label, velvet ropes keep
visitors back. Headline, subline, lime CTA pill and the audit URL.
-> reel/hulk_marketing/museum_piece/"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = f'{ROOT}/reel/hulk_marketing/museum_piece'
FONTDIR = f'{ROOT}/workspace_sol/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
W, H, S = 1080, 1350, 2

INK = (16, 18, 21)
INK2 = (26, 30, 35)
LIME = (157, 239, 105)
GREEN = (96, 212, 23)
WHITE = (255, 255, 255)
OFF = (243, 245, 240)
SOFT = (201, 206, 211)
SLATE = (142, 148, 154)
BRASS = (201, 164, 92)
BRASS_D = (138, 104, 46)
VELVET = (122, 30, 43)

_fc = {}


def F(w, size):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
    k = (w, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(f'{FONTDIR}/Poppins-{names[w]}.ttf', int(size * S))
    return _fc[k]


def P(*v):
    return [x * S for x in v]


def layer():
    return Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))


def comp(im, lay, blur=0):
    if blur:
        lay = lay.filter(ImageFilter.GaussianBlur(blur * S))
    im.alpha_composite(lay)


def tw(text, font):
    return font.getlength(text) / S


# ------------------------------------------------------------------ background: dark gallery + spotlight
def gallery():
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32) / S
    wall = np.array(INK2, np.float32) * (1 - yy / H * 0.55)[..., None] + np.array(INK, np.float32) * (yy / H * 0.55)[..., None]
    # floor below y=1010
    floor = yy > 1012
    wall[floor] = (np.array((12, 13, 16), np.float32) * 1.0)
    # spotlight cone from the ceiling onto the case
    cx = W / 2
    half = 90 + (yy - 330) * 0.36
    inside = np.clip(1 - np.abs(xx - cx) / np.maximum(half, 1), 0, 1)
    cone = (inside ** 1.6) * np.clip((yy - 330) / 120, 0, 1) * np.where(yy < 1012, 0.16, 0)
    # pool of light on the floor
    pool = np.exp(-(((xx - cx) / 360) ** 2 + ((yy - 1060) / 46) ** 2)) * 0.30 * floor
    # soft glow behind the case
    glow = np.exp(-(((xx - cx) / 330) ** 2 + ((yy - 640) / 300) ** 2)) * 0.10
    light = (cone + pool + glow)[..., None] * np.array((255, 246, 226), np.float32)
    img = np.clip(wall + light, 0, 255)
    # vignette
    v = 1 - 0.45 * np.clip(np.hypot((xx - cx) / W, (yy - 700) / H) * 1.6 - 0.2, 0, 1)
    img = img * v[..., None]
    # fine grain
    img += np.random.default_rng(3).normal(0, 2.2, img.shape[:2])[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    d.line(P(0, 1012, W, 1012), fill=(40, 44, 50), width=2 * S)       # skirting line
    return im


# ------------------------------------------------------------------ the old phone inside the case
def phone(im, cx, top, w=184, h=310):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, top, top + h
    sh = layer()
    ImageDraw.Draw(sh).rounded_rectangle(P(x0 + 8, y0 + 14, x1 + 8, y1 + 14), radius=34 * S, fill=(0, 0, 0, 150))
    comp(im, sh, 10)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(x0, y0, x1, y1), radius=34 * S, fill=(34, 36, 40))
    d.rounded_rectangle(P(x0 + 3, y0 + 3, x1 - 3, y1 - 3), radius=31 * S, outline=(70, 74, 80), width=2 * S)
    sx0, sy0, sx1, sy1 = x0 + 12, y0 + 14, x1 - 12, y1 - 14
    d.rounded_rectangle(P(sx0, sy0, sx1, sy1), radius=24 * S, fill=(232, 230, 224))
    d.rounded_rectangle(P(cx - 30, sy0 + 6, cx + 30, sy0 + 18), radius=6 * S, fill=(34, 36, 40))   # notch
    # faded generic profile (not any real app's interface)
    ay = sy0 + 34
    d.ellipse(P(sx0 + 14, ay, sx0 + 52, ay + 38), fill=(196, 190, 178))
    d.text(P(sx0 + 60, ay + 4), 'yourbusiness', font=F('sb', 12), fill=(120, 116, 108))
    d.text(P(sx0 + 60, ay + 21), '38 posts', font=F('reg', 12), fill=(150, 146, 138))
    gy = ay + 52
    gw = (sx1 - sx0 - 28 - 8) / 3
    tiles = [(204, 180, 160), (186, 196, 190), (210, 200, 176), (190, 182, 196), (200, 192, 170),
             (180, 194, 200), (206, 188, 176), (192, 200, 180), (198, 186, 190)]
    for i, col in enumerate(tiles):
        r, c = divmod(i, 3)
        tx, ty = sx0 + 14 + c * (gw + 4), gy + r * (gw + 4)
        d.rectangle(P(tx, ty, tx + gw, ty + gw), fill=col)
    by = gy + 3 * (gw + 4) + 8
    d.rounded_rectangle(P(sx0 + 14, by, sx1 - 14, by + 42), radius=10 * S, fill=(214, 210, 202))
    d.text(P(cx, by + 5), 'Last post', font=F('med', 11), fill=(130, 126, 118), anchor='ma')
    d.text(P(cx, by + 19), '14 months ago', font=F('bold', 13), fill=(110, 106, 98), anchor='ma')
    # dust film + specks over the screen
    dust = layer()
    dd = ImageDraw.Draw(dust)
    dd.rounded_rectangle(P(sx0, sy0, sx1, sy1), radius=24 * S, fill=(150, 140, 120, 46))
    rng = np.random.default_rng(11)
    for _ in range(260):
        px, py = rng.uniform(x0 + 6, x1 - 6), rng.uniform(y0 + 6, y1 - 6)
        rr = rng.uniform(0.6, 1.8)
        dd.ellipse(P(px - rr, py - rr, px + rr, py + rr), fill=(220, 210, 190, int(rng.uniform(60, 150))))
    comp(im, dust)
    # small stand
    d = ImageDraw.Draw(im)
    d.polygon(P(cx - 50, y1 + 14, cx + 50, y1 + 14, cx + 34, y1 - 6, cx - 34, y1 - 6), fill=(46, 49, 54))
    d.rectangle(P(cx - 60, y1 + 12, cx + 60, y1 + 18), fill=(60, 64, 70))


def cobweb(im, x, y, size, flip=1):
    """a corner cobweb, anchored at a case corner; flip=1 top-left, -1 top-right"""
    lay = layer()
    d = ImageDraw.Draw(lay)
    col = (235, 235, 235, 120)
    angs = np.linspace(0, np.pi / 2, 6)
    spokes = [(x + flip * np.cos(a) * size, y + np.sin(a) * size) for a in angs]
    for sx, sy in spokes:
        d.line(P(x, y, sx, sy), fill=col, width=int(1.2 * S))
    for k in (0.3, 0.52, 0.74, 0.95):
        pts = []
        for i in range(len(angs) - 1):
            a0, a1 = angs[i], angs[i + 1]
            p0 = (x + flip * np.cos(a0) * size * k, y + np.sin(a0) * size * k)
            p1 = (x + flip * np.cos(a1) * size * k, y + np.sin(a1) * size * k)
            mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
            sag = 0.12 * size * k
            mx, my = mx - flip * sag * 0.5 * np.cos((a0 + a1) / 2), my - sag * 0.5 * np.sin((a0 + a1) / 2)
            pts += [p0, (mx, my), p1]
        for i in range(0, len(pts) - 2, 3):
            d.line(P(*pts[i], *pts[i + 1], *pts[i + 2]), fill=col, width=int(1.1 * S), joint='curve')
    comp(im, lay)


# ------------------------------------------------------------------ case, plinth, plaque, ropes
CX = W / 2
CASE = (CX - 200, 440, CX + 200, 830)       # glass box
PLINTH = (CX - 236, 830, CX + 236, 1012)


def exhibit(im):
    x0, y0, x1, y1 = CASE
    # plinth
    px0, py0, px1, py1 = PLINTH
    sh = layer()
    ImageDraw.Draw(sh).ellipse(P(px0 - 40, py1 - 18, px1 + 40, py1 + 34), fill=(0, 0, 0, 170))
    comp(im, sh, 14)
    d = ImageDraw.Draw(im)
    d.rectangle(P(px0, py0, px1, py1), fill=(232, 233, 228))
    d.rectangle(P(px0, py0, px1, py0 + 14), fill=(250, 250, 247))                 # top lip
    d.rectangle(P(px0 + 6, py0 + 14, px0 + 40, py1), fill=(240, 241, 237))         # lit left edge
    d.rectangle(P(px1 - 60, py0 + 14, px1, py1), fill=(205, 207, 202))             # shaded right edge
    # case base (dark wood strip)
    d.rectangle(P(x0 - 10, y1 - 22, x1 + 10, y1), fill=(40, 34, 30))
    d.rectangle(P(x0 - 10, y1 - 22, x1 + 10, y1 - 18), fill=(70, 60, 52))
    phone(im, CX, y0 + 26)
    # glass: faint tint, bright edges, diagonal reflections
    g = layer()
    gd = ImageDraw.Draw(g)
    gd.rectangle(P(x0, y0, x1, y1 - 22), fill=(200, 225, 235, 22))
    gd.rectangle(P(x0, y0, x1, y1 - 22), outline=(235, 245, 250, 150), width=int(2.5 * S))
    gd.line(P(x0 + 1, y0 + 1, x1 - 1, y0 + 1), fill=(255, 255, 255, 200), width=2 * S)
    gd.polygon(P(x0 + 40, y0, x0 + 110, y0, x0, y0 + 150, x0, y0 + 80), fill=(255, 255, 255, 36))
    gd.polygon(P(x1 - 150, y1 - 22, x1 - 110, y1 - 22, x1, y1 - 140, x1, y1 - 190), fill=(255, 255, 255, 26))
    gd.polygon(P(x0 + 150, y0, x0 + 172, y0, x0 + 30, y1 - 22, x0 + 8, y1 - 22), fill=(255, 255, 255, 14))
    comp(im, g)
    cobweb(im, x0 + 3, y0 + 3, 74, 1)
    cobweb(im, x1 - 3, y0 + 3, 46, -1)
    # lid
    d = ImageDraw.Draw(im)
    d.rectangle(P(x0 - 8, y0 - 12, x1 + 8, y0), fill=(46, 40, 36))
    d.rectangle(P(x0 - 8, y0 - 12, x1 + 8, y0 - 9), fill=(84, 74, 64))


def plaque(im):
    px0, py0, px1, py1 = PLINTH
    bx0, by0, bx1, by1 = CX - 196, py0 + 34, CX + 196, py0 + 156
    sh = layer()
    ImageDraw.Draw(sh).rounded_rectangle(P(bx0 + 3, by0 + 6, bx1 + 3, by1 + 6), radius=8 * S, fill=(0, 0, 0, 90))
    comp(im, sh, 5)
    # brass with a vertical sheen
    hh, ww = int((by1 - by0) * S), int((bx1 - bx0) * S)
    t = np.linspace(0, 1, hh)[:, None]
    base = np.array(BRASS, np.float32) * (1.08 - 0.28 * t) + np.array((255, 236, 190), np.float32) * (0.22 * np.exp(-((t - 0.25) / 0.12) ** 2))
    br = np.repeat(np.clip(base, 0, 255)[:, None, :], ww, 1).reshape(hh, ww, 3)
    plate = Image.fromarray(br.astype(np.uint8)).convert('RGBA')
    m = Image.new('L', (ww, hh), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, ww - 1, hh - 1], radius=8 * S, fill=255)
    im.paste(plate, (int(bx0 * S), int(by0 * S)), m)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(bx0 + 5, by0 + 5, bx1 - 5, by1 - 5), radius=6 * S, outline=BRASS_D, width=int(1.5 * S))
    for sx in (bx0 + 14, bx1 - 14):                                                   # screws
        d.ellipse(P(sx - 4, (by0 + by1) / 2 - 4, sx + 4, (by0 + by1) / 2 + 4), fill=BRASS_D)
    ink = (52, 38, 16)
    d.text(P(CX, by0 + 18), 'EXHIBIT 47', font=F('bold', 13), fill=ink, anchor='ma')
    d.text(P(CX, by0 + 36), 'The Forgotten Business Page', font=F('xb', 21), fill=ink, anchor='ma')
    d.text(P(CX, by0 + 68), 'Small business, United Kingdom. Last updated 14 months ago.', font=F('med', 11.5), fill=ink, anchor='ma')
    d.text(P(CX, by0 + 88), 'Visitors assumed the business had closed.', font=F('med', 11.5), fill=ink, anchor='ma')


def stanchion(im, x, top=900, base=1046):
    d = ImageDraw.Draw(im)
    sh = layer()
    ImageDraw.Draw(sh).ellipse(P(x - 44, base - 6, x + 44, base + 14), fill=(0, 0, 0, 160))
    comp(im, sh, 6)
    d = ImageDraw.Draw(im)
    d.ellipse(P(x - 34, base - 14, x + 34, base + 6), fill=BRASS_D)
    d.ellipse(P(x - 34, base - 18, x + 34, base + 2), fill=BRASS)
    d.rectangle(P(x - 6, top, x + 6, base - 8), fill=BRASS)
    d.rectangle(P(x - 6, top, x - 2, base - 8), fill=(236, 206, 140))
    d.ellipse(P(x - 13, top - 22, x + 13, top + 4), fill=BRASS)
    d.ellipse(P(x - 8, top - 18, x - 1, top - 10), fill=(250, 230, 180))


def rope(im, xa, xb, y, sag):
    xs = np.linspace(xa, xb, 60)
    ys = y + sag * (1 - ((xs - (xa + xb) / 2) / ((xb - xa) / 2)) ** 2)
    d = ImageDraw.Draw(im)
    pts = [(a * S, b * S) for a, b in zip(xs, ys)]
    d.line(pts, fill=(70, 14, 22), width=15 * S, joint='curve')
    d.line(pts, fill=VELVET, width=11 * S, joint='curve')
    d.line([(a, b - 3 * S) for a, b in pts], fill=(170, 60, 74), width=3 * S, joint='curve')


# ------------------------------------------------------------------ text, logo, CTA
def logo(im, x, y, width):
    lg = Image.open(LOGO).convert('RGBA')
    hgt = int(lg.height * width / lg.width)
    lg = lg.resize((int(width * S), int(hgt * S)), Image.LANCZOS)
    im.alpha_composite(lg, (int(x * S), int(y * S)))


def header(im):
    d = ImageDraw.Draw(im)
    logo(im, 56, 58, 300)
    tag = 'SOCIAL MEDIA'
    f = F('bold', 19)
    w = tw(tag, f) + 40
    d.rounded_rectangle(P(W - 56 - w, 52, W - 56, 94), radius=21 * S, outline=LIME, width=2 * S)
    d.text(P(W - 56 - w / 2, 73), tag, font=f, fill=LIME, anchor='mm')
    f1 = F('black', 80)
    d.text(P(CX, 150), 'Is your page', font=f1, fill=WHITE, anchor='ma')
    d.text(P(CX, 246), 'a museum piece?', font=f1, fill=LIME, anchor='ma')


def footer(im):
    d = ImageDraw.Draw(im)
    f = F('med', 27)
    d.text(P(CX, 1082), 'Customers check your page before they call.', font=f, fill=OFF, anchor='ma')
    d.text(P(CX, 1120), 'If it looks abandoned, they assume you are too.', font=f, fill=SOFT, anchor='ma')
    label = 'Get your free audit'
    fb = F('xb', 30)
    w = 34 + tw(label, fb) + 20 + 22 + 32
    x0, y0, h = CX - w / 2, 1186, 74
    gl = layer()
    ImageDraw.Draw(gl).rounded_rectangle(P(x0 - 6, y0 - 6, x0 + w + 6, y0 + h + 6), radius=(h / 2 + 6) * S, fill=LIME + (90,))
    comp(im, gl, 16)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(x0, y0, x0 + w, y0 + h), radius=h / 2 * S, fill=LIME)
    d.text(P(x0 + 34, y0 + h / 2), label, font=fb, fill=INK, anchor='lm')
    ax, ay = x0 + 34 + tw(label, fb) + 20 + 11, y0 + h / 2                                                # drawn arrow (fonts lack the glyph)
    d.line(P(ax - 13, ay + 9, ax + 9, ay - 13), fill=INK, width=int(3.6 * S))
    d.line(P(ax - 6, ay - 13, ax + 9, ay - 13, ax + 9, ay + 2), fill=INK, width=int(3.6 * S), joint='curve')
    d.text(P(CX, 1286), 'hulkmarketing.co.uk/audit/', font=F('sb', 20), fill=SLATE, anchor='ma')


def main():
    os.makedirs(OUT, exist_ok=True)
    im = gallery()
    header(im)
    stanchion(im, 150)
    stanchion(im, W - 150)
    exhibit(im)
    plaque(im)
    rope(im, 150, PLINTH[0] - 4, 900, 60)
    rope(im, PLINTH[2] + 4, W - 150, 900, 60)
    footer(im)
    out = im.convert('RGB').resize((W, H), Image.LANCZOS)
    out.save(f'{OUT}/post_1080x1350.png')
    out.save(f'{OUT}/post_1080x1350.jpg', quality=94)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
