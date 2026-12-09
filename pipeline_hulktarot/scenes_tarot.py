"""Hulk Marketing reel "Your business tarot for 2027" - scene stills, 1080x1920.
Everything is drawn in code (0 credits): a dark velvet reading table with a gold embroidered ring, candles, a crystal
ball with lime mist and three gold-line tarot cards (The Ghost, The Boost Button reversed, The Hulk in lime).
Fonts: Poppins (captions), Cinzel (tarot lettering) in workspace_sol/fonts. Logo: workspace_tarot/web.
-> reel/hulk_marketing/business_tarot/scenes/01..06.jpg + scenes_overview.jpg"""
import os, math, functools, importlib.util
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('ct', os.path.join(ROOT, 'pipeline_trends', 'carousel_trends.py'))
CT = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CT)
FON = f'{ROOT}/workspace_sol/fonts'
for nm, fn in (('pb', 'Poppins-Black'), ('px', 'Poppins-ExtraBold'), ('pbo', 'Poppins-Bold'), ('psb', 'Poppins-SemiBold'),
               ('pm', 'Poppins-Medium'), ('pr', 'Poppins-Regular')):
    CT.FONTS[nm] = f'{FON}/{fn}.ttf'
text, paste, rrect, hx = CT.text, CT.paste, CT.rrect, CT.hx
WS = f'{ROOT}/workspace_tarot'
OUT = f'{ROOT}/reel/hulk_marketing/business_tarot/scenes'
W, H = 1080, 1920
INK, INK2, LIME, GREEN, WHITE, OFF = hx('#101215'), hx('#1A1E23'), hx('#9DEF69'), hx('#60D417'), hx('#FFFFFF'), hx('#F3F5F0')
GOLD, GOLD_D, CREAM = hx('#D9B46A'), hx('#8C6E36'), hx('#EFE3C8')
CARD_W, CARD_H = 600, 1040


# ------------------------------------------------------------------ small helpers
def cinzel(size, wght=700):
    f = ImageFont.truetype(f'{FON}/Cinzel.ttf', int(size))
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def spr_from(mask, col):
    return np.dstack([np.ones(mask.shape + (3,), np.float32) * col, mask.astype(np.float32)])


def add_light(c, x, y, r, col, k):
    """additive soft light pool"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d2 = ((xx - x) ** 2 + (yy - y) ** 2) / (r * r)
    c += np.exp(-d2 * 2.2)[..., None] * col * k
    return c


def glow_of(spr, sigma, col, k):
    a = spr[..., 3]
    pad = int(sigma * 3)
    a = np.pad(a, pad)
    g = cv2.GaussianBlur(a, (0, 0), sigma)
    return np.dstack([np.ones(g.shape + (3,), np.float32) * col, np.clip(g * k, 0, 1)]), pad


def put_add(c, spr, x, y, k=1.0):
    """additive paste (light)"""
    sh, sw = spr.shape[:2]
    x0, y0 = int(round(x)), int(round(y))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + sw), min(H, y0 + sh)
    if X1 <= X0 or Y1 <= Y0:
        return c
    s = spr[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    if c.shape[2] == 4:                                       # transparent layer: plain alpha blend instead
        s = s.copy()
        s[..., 3] = np.clip(s[..., 3] * k, 0, 1)
        return paste(c, s, X0, Y0)
    c[Y0:Y1, X0:X1] += s[..., :3] * s[..., 3:4] * k
    return c


def shadow(c, spr, x, y, blur=30, op=0.6, dy=24):
    a = spr[..., 3]
    pad = int(blur * 2.5)
    a = cv2.GaussianBlur(np.pad(a, pad), (0, 0), blur)
    s = np.dstack([np.zeros(a.shape + (3,), np.float32), a * op])
    return paste(c, s, x - pad, y - pad + dy)


def rotate(spr, deg, scale=1.0):
    h, w = spr.shape[:2]
    D = int(math.hypot(w, h) * scale) + 6
    M = cv2.getRotationMatrix2D((w / 2, h / 2), deg, scale)
    M[0, 2] += D / 2 - w / 2
    M[1, 2] += D / 2 - h / 2
    return cv2.warpAffine(spr, M, (D, D), flags=cv2.INTER_LINEAR)


def put_c(c, spr, cx, cy, deg=0.0, scale=1.0, sh=True, a=1.0):
    s = rotate(spr, deg, scale) if (deg or scale != 1) else spr
    x, y = cx - s.shape[1] / 2, cy - s.shape[0] / 2
    if sh:
        shadow(c, s, x, y, blur=26 * scale + 6, op=0.7 * a, dy=26 * scale)
    return paste(c, s, x, y, a)


# ------------------------------------------------------------------ the table
@functools.lru_cache(None)
def table():
    rng = np.random.default_rng(7)
    n = np.zeros((H, W), np.float32)
    for sig, wgt in ((90, 1.0), (26, 0.5), (5, 0.25)):
        r = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), sig)
        n += r / (r.std() + 1e-6) * wgt
    n /= 1.75
    base = hx('#0C0F12')
    deep = hx('#0B1A12')                                       # a hint of deep green velvet in the middle
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rad = np.sqrt(((xx - 540) / 700) ** 2 + ((yy - 1000) / 900) ** 2)
    mixk = np.clip(1 - rad, 0, 1)[..., None] * 0.9
    c = base * (1 - mixk) + deep * mixk
    c = c * (1 + n[..., None] * 0.07)
    # fine velvet pile
    fine = rng.standard_normal((H, W)).astype(np.float32)
    c = c * (1 + cv2.GaussianBlur(fine, (0, 0), 0.8)[..., None] * 0.05)
    # embroidered gold ring
    m = Image.new('L', (W * 2, H * 2), 0)
    d = ImageDraw.Draw(m)
    cx, cy = 1080, 2000
    for r, wd in ((940, 5), (900, 2), (720, 3)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=255, width=wd)
    for i in range(96):
        a = i / 96 * 2 * math.pi
        r0, r1 = (900, 940) if i % 4 else (880, 960)
        d.line([cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)], fill=255, width=3)
    for i in range(12):                                         # twelve little stars on the ring
        a = i / 12 * 2 * math.pi + math.pi / 12
        star4(d, cx + 820 * math.cos(a), cy + 820 * math.sin(a), 26, 255)
    for i in range(180):                                        # dotted inner ring
        a = i / 180 * 2 * math.pi
        x, y = cx + 680 * math.cos(a), cy + 680 * math.sin(a)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=255)
    ring = np.asarray(m.resize((W, H), Image.LANCZOS), np.float32) / 255
    ring = cv2.GaussianBlur(ring, (0, 0), 0.7) * (0.75 + 0.25 * np.clip(n * 0.5 + 0.5, 0, 1))
    c = c * (1 - ring[..., None] * 0.28) + GOLD * ring[..., None] * 0.28
    # scattered sparkle dust
    for _ in range(70):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        rr = rng.uniform(1.0, 2.6)
        cv2.circle(c, (int(x), int(y)), int(math.ceil(rr)), tuple(float(v) for v in (GOLD * rng.uniform(0.25, 0.6))), -1, cv2.LINE_AA)
    # vignette
    v = np.clip(1 - (((xx - 540) / 760) ** 2 + ((yy - 960) / 1150) ** 2) * 0.55, 0.2, 1)[..., None]
    return np.clip(c * v, 0, 1).astype(np.float32)


def star4(d, x, y, r, fill, thin=0.22):
    pts = []
    for i in range(8):
        a = i / 8 * 2 * math.pi - math.pi / 2
        rr = r if i % 2 == 0 else r * thin
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


def candle(c, x, y, R=86):
    """a pillar candle seen from above + its warm light pool"""
    add_light(c, x, y, 620, hx('#FF9A3C'), 0.16)
    add_light(c, x, y, 260, hx('#FFC070'), 0.10)
    yy, xx = np.mgrid[-R - 4:R + 5, -R - 4:R + 5].astype(np.float32)
    rr = np.sqrt(xx ** 2 + yy ** 2) / R
    a = np.clip((1 - rr) * R * 0.9, 0, 1)
    shade = np.clip(1 - rr ** 3 * 0.35, 0, 1)
    pool = np.exp(-(rr / 0.55) ** 2)                            # melted wax pool, lit from the flame
    col = CREAM[None, None] * shade[..., None] * 0.92 + hx('#FFE6B0')[None, None] * pool[..., None] * 0.25
    rim = np.exp(-((rr - 0.97) / 0.03) ** 2)[..., None]
    col = col * (1 - rim * 0.25)
    spr = np.dstack([np.clip(col, 0, 1), a])
    shadow(c, spr, x - R - 4, y - R - 4, blur=18, op=0.55, dy=14)
    paste(c, spr, x - R - 4, y - R - 4)
    cv2.circle(c, (int(x), int(y)), 4, (0.12, 0.08, 0.05), -1, cv2.LINE_AA)
    add_light(c, x, y - 4, 30, hx('#FFC060'), 0.55)
    add_light(c, x, y - 4, 9, hx('#FFF4D8'), 0.6)
    return c


def coin(c, x, y, r=34, tilt=1.0, deg=0.0):
    S = 4
    m = Image.new('L', (int(r * 2 * S + 8), int(r * 2 * S + 8)), 0)
    d = ImageDraw.Draw(m)
    o = 4
    d.ellipse([o, o, o + r * 2 * S, o + r * 2 * S], fill=255)
    fm = Image.new('L', m.size, 0)
    fd = ImageDraw.Draw(fm)
    fd.ellipse([o + r * S * 0.18, o + r * S * 0.18, o + r * 2 * S - r * S * 0.18, o + r * 2 * S - r * S * 0.18], outline=255, width=int(S * 2.4))
    f = ImageFont.truetype(f'{FON}/Poppins-Bold.ttf', int(r * S * 1.1))
    fd.text((o + r * S, o + r * S * 1.04), '£', font=f, fill=255, anchor='mm')
    a = np.asarray(m, np.float32) / 255
    det = np.asarray(fm, np.float32) / 255
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    lit = np.clip(1.15 - ((xx - w * 0.3) ** 2 + (yy - h * 0.3) ** 2) / (w * w) * 1.4, 0.55, 1.15)
    col = GOLD[None, None] * lit[..., None] * (1 - det[..., None] * 0.35)
    spr = np.dstack([np.clip(col, 0, 1), a])
    spr = cv2.resize(spr, (int(w / S * 1.0), max(2, int(h / S * tilt))), interpolation=cv2.INTER_AREA)
    spr = rotate(spr, deg)
    shadow(c, spr, x - spr.shape[1] / 2, y - spr.shape[0] / 2, blur=8, op=0.6, dy=8)
    return paste(c, spr, x - spr.shape[1] / 2, y - spr.shape[0] / 2)


@functools.lru_cache(None)
def mist(R, seed=3, swirl=2.6):
    rng = np.random.default_rng(seed)
    n = np.zeros((2 * R, 2 * R), np.float32)
    for sig, wgt in ((R * 0.22, 1.0), (R * 0.08, 0.6), (R * 0.03, 0.3)):
        r = cv2.GaussianBlur(rng.standard_normal((2 * R, 2 * R)).astype(np.float32), (0, 0), sig)
        n += r / (r.std() + 1e-6) * wgt
    yy, xx = np.mgrid[0:2 * R, 0:2 * R].astype(np.float32) - R
    rr = np.sqrt(xx ** 2 + yy ** 2) / R
    ang = np.arctan2(yy, xx) + swirl * (1 - rr)                 # swirl: inner part twisted more
    mx = (R + rr * R * np.cos(ang)).astype(np.float32)
    my = (R + rr * R * np.sin(ang)).astype(np.float32)
    w = cv2.remap(n, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    w = np.clip(w * 0.45 + 0.35, 0, 1) ** 1.6
    return w * np.clip(1.1 - rr, 0, 1)


def crystal_ball(c, x, y, R, power=1.0):
    add_light(c, x, y + R * 0.2, R * 3.2, LIME, 0.10 * power)
    # gold stand ring seen from above
    cv2.ellipse(c, (int(x), int(y + R * 0.12)), (int(R * 1.12), int(R * 1.12)), 0, 0, 360, tuple(float(v) for v in GOLD_D), int(R * 0.07), cv2.LINE_AA)
    cv2.ellipse(c, (int(x), int(y + R * 0.12)), (int(R * 1.12), int(R * 1.12)), 0, 200, 340, tuple(float(v) for v in GOLD * 0.9), int(R * 0.03), cv2.LINE_AA)
    yy, xx = np.mgrid[-R:R, -R:R].astype(np.float32)
    rr = np.sqrt(xx ** 2 + yy ** 2) / R
    a = np.clip((1 - rr) * R * 0.8, 0, 1)
    body = INK2[None, None] * (0.6 + 0.6 * (1 - rr[..., None]))
    m = mist(R)[..., None]
    col = body * (1 - m * 0.9) + LIME[None, None] * m * 1.1 * power + WHITE[None, None] * (m ** 3) * 0.5 * power
    fres = np.clip((rr - 0.82) / 0.18, 0, 1)[..., None] ** 2
    col = col * (1 - fres * 0.5) + hx('#C9FFB0')[None, None] * fres * 0.35
    # specular highlights (candle light top-left, a cool one bottom-right)
    hl = np.exp(-(((xx + R * 0.38) / (R * 0.20)) ** 2 + ((yy + R * 0.42) / (R * 0.12)) ** 2))[..., None]
    hl2 = np.exp(-(((xx - R * 0.45) / (R * 0.09)) ** 2 + ((yy - R * 0.5) / (R * 0.05)) ** 2))[..., None]
    col = col + hx('#FFF1D6')[None, None] * hl * 0.85 + WHITE[None, None] * hl2 * 0.4
    spr = np.dstack([np.clip(col, 0, 1), a])
    shadow(c, spr, x - R, y - R, blur=R * 0.16, op=0.7, dy=R * 0.14)
    paste(c, spr, x - R, y - R)
    return c


# ------------------------------------------------------------------ tarot cards
S2 = 2


def P(v):
    return v * S2


def poly(d, pts, w, fill=255, closed=False):
    pts = [(P(x), P(y)) for x, y in pts]
    if closed:
        pts = pts + [pts[0]]
    d.line(pts, fill=fill, width=int(P(w)), joint='curve')
    for x, y in (pts[0], pts[-1]):
        r = P(w) / 2
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def ell(d, cx, cy, rx, ry, w=None, fill=None, outline=255):
    box = [P(cx - rx), P(cy - ry), P(cx + rx), P(cy + ry)]
    if fill is not None:
        d.ellipse(box, fill=fill)
    if w:
        d.ellipse(box, outline=outline, width=int(P(w)))


def arc_pts(cx, cy, rx, ry, a0, a1, n=60):
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]


def st(d, x, y, r, fill=255, thin=0.22):
    star4(d, P(x), P(y), P(r), fill, thin)


def frame(d, numeral, title, title_size=54):
    # double border + corner stars
    for ins, wd in ((22, 3), (34, 1.4)):
        d.rounded_rectangle([P(ins), P(ins), P(CARD_W - ins), P(CARD_H - ins)], radius=P(18 if ins == 22 else 10), outline=255, width=int(P(wd)))
    for x, y in ((50, 50), (CARD_W - 50, 50), (50, CARD_H - 50), (CARD_W - 50, CARD_H - 50)):
        st(d, x, y, 13)
    # numeral
    f = cinzel(P(44), 700)
    d.text((P(300), P(96)), numeral, font=f, fill=255, anchor='mm')
    tw = d.textlength(numeral, font=f) / S2
    for sgn in (-1, 1):
        x0 = 300 + sgn * (tw / 2 + 22)
        x1 = 300 + sgn * (tw / 2 + 110)
        poly(d, [(x0, 96), (x1, 96)], 1.6)
        ell(d, x1 + sgn * 8, 96, 3.5, 3.5, fill=255)
    # arched window for the illustration
    pts = [(70, 830)] + arc_pts(300, 380, 230, 230, 180, 360) + [(530, 830)]
    poly(d, pts, 2.4)
    poly(d, [(70, 830), (530, 830)], 2.4)
    # divider + title
    poly(d, [(110, 868), (262, 868)], 1.4)
    poly(d, [(338, 868), (490, 868)], 1.4)
    d.polygon([(P(300), P(856)), (P(312), P(868)), (P(300), P(880)), (P(288), P(868))], fill=255)
    f = cinzel(P(title_size), 700)
    tw = d.textlength(title, font=f)
    track = P(3)
    x = P(300) - (tw + track * (len(title) - 1)) / 2
    for ch in title:
        d.text((x, P(944)), ch, font=f, fill=255, anchor='lm')
        x += d.textlength(ch, font=f) + track
    d.polygon([(P(300), P(990)), (P(308), P(998)), (P(300), P(1006)), (P(292), P(998))], fill=255)


def card_base(seed=0, aged=0.0, base='#0F1114'):
    w, h = CARD_W * S2, CARD_H * S2
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rad = np.sqrt(((xx - w / 2) / w) ** 2 + ((yy - h * 0.45) / h) ** 2)
    col = hx(base)[None, None] * (1.35 - rad[..., None] * 0.9)
    g = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 1.2)
    col = col * (1 + g[..., None] * 0.05)
    if aged:
        blot = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 60)
        blot = blot / (blot.std() + 1e-6)
        col = col * (1 + np.clip(blot, -2, 2)[..., None] * 0.05 * aged)
        for _ in range(int(160 * aged)):                        # dust specks
            x, y = rng.uniform(0, w), rng.uniform(0, h)
            cv2.circle(col, (int(x), int(y)), int(rng.uniform(1, 3)), tuple(float(v) for v in (CREAM * rng.uniform(0.15, 0.35))), -1, cv2.LINE_AA)
    m = np.zeros((h, w), np.float32)
    rr = P(30)
    cv2.rectangle(m, (rr, 0), (w - rr, h), 1, -1)
    cv2.rectangle(m, (0, rr), (w, h - rr), 1, -1)
    for cx, cy in ((rr, rr), (w - rr, rr), (rr, h - rr), (w - rr, h - rr)):
        cv2.circle(m, (cx, cy), rr, 1, -1, cv2.LINE_AA)
    # thin gilded edge
    edge = cv2.erode(m, np.ones((5, 5), np.uint8), iterations=1)
    e = np.clip(m - edge, 0, 1)[..., None]
    col = col * (1 - e) + GOLD[None, None] * e * 0.8
    return np.dstack([np.clip(col, 0, 1), m])


def finish(base, mask, col, glow=0.0, glow_col=None):
    a = np.asarray(mask, np.float32)[..., None] / 255
    out = base.copy()
    if glow:                                                   # glow under the lines, so fills stay lime
        g = cv2.GaussianBlur(a[..., 0], (0, 0), P(10))[..., None]
        out[..., :3] = np.clip(out[..., :3] + (glow_col if glow_col is not None else col)[None, None] * g * glow, 0, 1)
    out[..., :3] = out[..., :3] * (1 - a) + col[None, None] * a
    out = cv2.resize(out, (CARD_W, CARD_H), interpolation=cv2.INTER_AREA)
    return out


@functools.lru_cache(None)
def card_back():
    m = Image.new('L', (CARD_W * S2, CARD_H * S2), 0)
    d = ImageDraw.Draw(m)
    for ins, wd in ((22, 3), (34, 1.4)):
        d.rounded_rectangle([P(ins), P(ins), P(CARD_W - ins), P(CARD_H - ins)], radius=P(18 if ins == 22 else 10), outline=255, width=int(P(wd)))
    # diamond lattice
    lat = Image.new('L', m.size, 0)
    ld = ImageDraw.Draw(lat)
    for k in range(-20, 30):
        x = 60 * k
        ld.line([(P(x), P(0)), (P(x + 1040), P(1040))], fill=95, width=int(P(1)))
        ld.line([(P(x + 1040), P(0)), (P(x), P(1040))], fill=95, width=int(P(1)))
    clip = Image.new('L', m.size, 0)
    ImageDraw.Draw(clip).rounded_rectangle([P(48), P(48), P(CARD_W - 48), P(CARD_H - 48)], radius=P(8), fill=255)
    lat = Image.fromarray((np.asarray(lat, np.float32) * np.asarray(clip, np.float32) / 255).astype(np.uint8))
    # centre medallion: sun ring + crescent + star
    cx, cy = 300, 520
    ell(d, cx, cy, 175, 175, fill=0)
    lat_np = np.asarray(lat).copy()
    hole = Image.new('L', m.size, 0)
    ImageDraw.Draw(hole).ellipse([P(cx - 182), P(cy - 182), P(cx + 182), P(cy + 182)], fill=255)
    lat_np[np.asarray(hole) > 0] = 0
    ell(d, cx, cy, 170, 170, w=3)
    ell(d, cx, cy, 150, 150, w=1.2)
    for i in range(32):
        a = i / 32 * 2 * math.pi
        r1 = 130 if i % 2 else 110
        poly(d, [(cx + 92 * math.cos(a), cy + 92 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))], 2)
    ell(d, cx, cy, 80, 80, w=2.4)
    st(d, cx, cy, 62, thin=0.18)
    for a in (45, 135, 225, 315):
        st(d, cx + 38 * math.cos(math.radians(a)), cy + 38 * math.sin(math.radians(a)), 16, thin=0.25)
    for y in (200, 840):
        st(d, 300, y, 24)
        ell(d, 300 - 60, y, 4, 4, fill=255)
        ell(d, 300 + 60, y, 4, 4, fill=255)
    mm = np.maximum(np.asarray(m), lat_np)
    base = card_base(seed=11)
    out = finish(base, mm, GOLD * 0.9)
    # a lime heart to the medallion star (Hulk touch)
    s = Image.new('L', (CARD_W * S2, CARD_H * S2), 0)
    st(ImageDraw.Draw(s), cx, cy, 26, thin=0.3)
    sa = cv2.resize(np.asarray(s, np.float32) / 255, (CARD_W, CARD_H), interpolation=cv2.INTER_AREA)[..., None]
    out[..., :3] = out[..., :3] * (1 - sa) + LIME * sa
    return out


@functools.lru_cache(None)
def card_ghost():
    m = Image.new('L', (CARD_W * S2, CARD_H * S2), 0)
    d = ImageDraw.Draw(m)
    frame(d, 'XIII', 'THE GHOST')
    # moon + stars
    tmp = Image.new('L', m.size, 0)
    td = ImageDraw.Draw(tmp)
    ell(td, 420, 262, 40, 40, fill=255)
    ell(td, 438, 250, 36, 36, fill=0)
    m.paste(255, (0, 0), tmp)
    for x, y, r in ((372, 214, 9), (468, 330, 7), (160, 380, 8), (205, 300, 5), (455, 430, 6)):
        st(d, x, y, r)
    # calendar page: MAR
    d.rounded_rectangle([P(118), P(226), P(206), P(318)], radius=P(8), outline=255, width=int(P(2.2)))
    d.rectangle([P(118), P(226), P(206), P(252)], fill=255)
    for x in (140, 184):
        ell(d, x, 222, 4, 7, fill=255)
    d.text((P(162), P(286)), 'MAR', font=cinzel(P(26), 700), fill=255, anchor='mm')
    # the ghost
    body = [(192, 650), (192, 430)] + arc_pts(300, 430, 108, 118, 180, 360) + [(408, 430), (408, 650)]
    wav = []
    for i in range(61):
        t = i / 60
        x = 408 - t * 216
        y = 650 + 16 * math.sin(t * 4 * math.pi)
        wav.append((x, y))
    ghost_pts = body + wav
    d.polygon([(P(x), P(y)) for x, y in ghost_pts], fill=0)
    poly(d, ghost_pts, 3.2, closed=True)
    poly(d, [(235, 380), (230, 470), (240, 560)], 1.4)          # sheet folds
    poly(d, [(372, 470), (380, 560), (372, 630)], 1.4)
    ell(d, 266, 412, 10, 17, fill=255)
    ell(d, 334, 412, 10, 17, fill=255)
    ell(d, 300, 462, 9, 12, w=2.2)
    # arms holding a phone
    poly(d, [(196, 520), (226, 560), (250, 580)], 3)
    poly(d, [(404, 520), (374, 560), (350, 580)], 3)
    d.rounded_rectangle([P(246), P(520), P(354), P(700)], radius=P(14), fill=0)
    d.rounded_rectangle([P(246), P(520), P(354), P(700)], radius=P(14), outline=255, width=int(P(2.6)))
    ell(d, 300, 534, 10, 2.5, fill=255)
    for r in range(3):
        for k in range(3):
            x0, y0 = 258 + k * 29, 552 + r * 32
            box = [P(x0), P(y0), P(x0 + 25), P(y0 + 28)]
            if r == 0 and k == 0:
                d.rectangle(box, fill=255)
            else:
                d.rectangle(box, outline=150, width=int(P(1)))
    ell(d, 246, 585, 9, 9, fill=255)
    ell(d, 354, 585, 9, 9, fill=255)
    # floor shadow (dashed) + tumbleweed
    for a0 in range(0, 360, 24):
        poly(d, arc_pts(300, 748, 140, 18, a0, a0 + 12, 8), 1.6)
    tw = [(150 + 26 * math.cos(t * 7.3) * (0.6 + 0.4 * math.sin(t * 3.1)), 780 + 22 * math.sin(t * 5.7) * (0.6 + 0.4 * math.cos(t * 2.3)))
          for t in np.linspace(0, 6 * math.pi, 140)]
    poly(d, tw, 1.3)
    poly(d, [(80, 806), (240, 806)], 1.2)
    # cobweb in the bottom-right corner of the window
    ox, oy = 530, 830
    for a in (180, 200, 222, 246, 270):
        poly(d, [(ox, oy), (ox + 120 * math.cos(math.radians(a)), oy + 120 * math.sin(math.radians(a)))], 1.2)
    for r in (40, 72, 104):
        pts = []
        for a in (180, 200, 222, 246, 270):
            pts.append((ox + r * math.cos(math.radians(a)), oy + r * math.sin(math.radians(a))))
        poly(d, pts, 1.1)
    base = card_base(seed=2, aged=1.0)
    return finish(base, m, GOLD)


@functools.lru_cache(None)
def card_boost():
    m = Image.new('L', (CARD_W * S2, CARD_H * S2), 0)
    d = ImageDraw.Draw(m)
    frame(d, 'X', 'THE BOOST BUTTON', title_size=40)
    # base plate
    poly(d, arc_pts(300, 352, 170, 50, 0, 180), 2.6)
    poly(d, [(130, 352), (130, 330)], 2.6)
    poly(d, [(470, 352), (470, 330)], 2.6)
    ell(d, 300, 330, 170, 50, w=2.6)
    # button cylinder
    ell(d, 300, 300, 120, 36, fill=0)
    d.rectangle([P(180), P(270), P(420), P(330)], fill=0)
    poly(d, arc_pts(300, 324, 120, 36, 0, 180), 3)
    poly(d, [(180, 300), (180, 324)], 3)
    poly(d, [(420, 300), (420, 324)], 3)
    ell(d, 300, 290, 120, 36, fill=0)
    ell(d, 300, 290, 120, 36, w=3)
    tmp = Image.new('L', (P(240), P(80)), 0)
    ImageDraw.Draw(tmp).text((P(120), P(40)), 'BOOST', font=ImageFont.truetype(f'{FON}/Poppins-Black.ttf', P(44)), fill=255, anchor='mm')
    tmp = tmp.resize((P(240), P(56)), Image.LANCZOS)
    m.paste(255, (P(180), P(262)), tmp)
    # press lines + finger tap ring
    for a in (200, 230, 310, 340):
        r0, r1 = 150, 182
        poly(d, [(300 + r0 * math.cos(math.radians(a)), 290 + r0 * 0.45 * math.sin(math.radians(a))),
                 (300 + r1 * math.cos(math.radians(a)), 290 + r1 * 0.45 * math.sin(math.radians(a)))], 2)
    d.text((P(300), P(196)), '£50', font=cinzel(P(34), 700), fill=255, anchor='mm')
    # coins falling into the void
    coins = [(232, 420, 26, 10), (360, 452, 24, 22), (270, 506, 22, 16), (338, 548, 19, 6), (292, 596, 16, 14), (318, 630, 12, 9)]
    for x, y, r, ry in coins:
        ell(d, x, y, r, ry, fill=0)
        ell(d, x, y, r, ry, w=2.2)
        if ry > 12:
            d.text((P(x), P(y + 1)), '£', font=ImageFont.truetype(f'{FON}/Poppins-Bold.ttf', P(int(ry * 1.2))), fill=255, anchor='mm')
    for x, y in ((214, 470), (390, 500), (250, 560), (372, 600)):
        poly(d, [(x, y - 14), (x, y + 14)], 1.2)
    # spiral vortex
    for off in (0, math.pi):
        pts = []
        for t in np.linspace(0, 3.2 * 2 * math.pi, 400):
            r = 190 * (1 - t / (3.2 * 2 * math.pi)) + 6
            pts.append((300 + r * math.cos(t + off), 730 + r * 0.32 * math.sin(t + off)))
        poly(d, pts, 1.8)
    ell(d, 300, 730, 16, 6, fill=255)
    for x, y, r in ((130, 210, 7), (470, 230, 9), (110, 640, 6), (486, 660, 6)):
        st(d, x, y, r)
    base = card_base(seed=4, aged=0.7)
    return finish(base, m, GOLD)


@functools.lru_cache(None)
def card_hulk():
    m = Image.new('L', (CARD_W * S2, CARD_H * S2), 0)
    d = ImageDraw.Draw(m)
    frame(d, 'XIX', 'THE HULK')
    sx, sy = 300, 350
    # sun with a bullseye face
    for i in range(24):
        a = i / 24 * 2 * math.pi - math.pi / 2
        if i % 2 == 0:
            poly(d, [(sx + 104 * math.cos(a), sy + 104 * math.sin(a)), (sx + 178 * math.cos(a), sy + 178 * math.sin(a))], 3)
        else:
            pts = []
            for k in range(30):
                t = k / 29
                rr = 104 + t * 44
                aa = a + 0.06 * math.sin(t * 3 * math.pi)
                pts.append((sx + rr * math.cos(aa), sy + rr * math.sin(aa)))
            poly(d, pts, 2)
    ell(d, sx, sy, 86, 86, w=3.4)
    ell(d, sx, sy, 62, 62, w=2.4)
    ell(d, sx, sy, 38, 38, w=2.4)
    ell(d, sx, sy, 14, 14, fill=255)
    # dart in the bullseye
    poly(d, [(sx + 4, sy - 4), (sx + 96, sy - 96)], 3.2)
    d.polygon([(P(sx + 96), P(sy - 96)), (P(sx + 128), P(sy - 106)), (P(sx + 112), P(sy - 92))], fill=255)
    d.polygon([(P(sx + 96), P(sy - 96)), (P(sx + 106), P(sy - 128)), (P(sx + 92), P(sy - 112))], fill=255)
    # shopfront with an open, glowing door
    poly(d, [(176, 770), (176, 612), (424, 612), (424, 770)], 2.6)
    for k in range(6):                                          # scalloped awning
        x0 = 168 + k * 44
        poly(d, arc_pts(x0 + 22, 598, 22, 20, 0, 180, 20), 2.4)
    poly(d, [(168, 598), (432, 598)], 2.4)
    poly(d, [(176, 578), (424, 578), (432, 598)], 2.0)
    poly(d, [(176, 578), (168, 598)], 2.0)
    door = [(262, 770), (262, 690)] + arc_pts(300, 690, 38, 38, 180, 360, 30) + [(338, 770)]
    d.polygon([(P(x), P(y)) for x, y in door], fill=255)
    for x0 in (196, 360):                                        # windows
        d.rectangle([P(x0), P(640), P(x0 + 46), P(700)], outline=255, width=int(P(2)))
        poly(d, [(x0 + 23, 640), (x0 + 23, 700)], 1.2)
    # customers walking in
    for x, s in ((96, 0.9), (138, 1.0), (462, 1.0), (504, 0.9), (232, 0.8), (368, 0.8)):
        hy = 712 + (1 - s) * 40
        ell(d, x, hy, 13 * s, 13 * s, fill=255)
        d.rounded_rectangle([P(x - 19 * s), P(hy + 18 * s), P(x + 19 * s), P(772)], radius=P(14 * s), fill=255)
    poly(d, [(78, 772), (522, 772)], 2.4)
    for x, y, r in ((120, 220, 10), (480, 216, 9), (110, 470, 7), (492, 470, 8), (150, 560, 6), (450, 560, 6)):
        st(d, x, y, r)
    base = card_base(seed=9, aged=0.0, base='#0D1410')
    return finish(base, m, LIME, glow=0.5, glow_col=GREEN)


# ------------------------------------------------------------------ type
def headline(c, lines, y, size=96, hl_col=LIME, col=WHITE, gap=1.08, shadow_op=0.6):
    """lines: list of lists of (word, highlighted)"""
    yy = y
    sp = size * 0.27
    for ln in lines:
        sprs = [(text(wd, 'pb', size, tuple(INK if hi else col), 0.0), hi) for wd, hi in ln]
        tw = sum(s.shape[1] for s, _ in sprs) + sp * (len(sprs) - 1)
        x = W / 2 - tw / 2
        lh = sprs[0][0].shape[0]
        # highlight boxes first (merge neighbours)
        i = 0
        while i < len(sprs):
            if sprs[i][1]:
                j, x0, x1 = i, x, x
                xx = x
                for k in range(i):
                    pass
                xx = W / 2 - tw / 2 + sum(sprs[k][0].shape[1] + sp for k in range(i))
                x0 = xx
                while j < len(sprs) and sprs[j][1]:
                    xx += sprs[j][0].shape[1] + sp
                    j += 1
                x1 = xx - sp
                padx, pady = size * 0.16, size * 0.02
                box = rrect(int(x1 - x0 + 2 * padx), int(lh * 0.86 + 2 * pady), int(size * 0.14), hl_col)
                shadow(c, box, x0 - padx, yy + lh * 0.07 - pady, blur=18, op=0.5, dy=10)
                paste(c, box, x0 - padx, yy + lh * 0.07 - pady)
                i = j
            else:
                i += 1
        for s, hi in sprs:
            if not hi:
                shadow(c, s, x, yy, blur=12, op=shadow_op, dy=6)
            paste(c, s, x, yy)
            x += s.shape[1] + sp
        yy += lh * gap
    return yy


def kicker(c, s, y, col=GOLD, size=34, track=0.22):
    f = cinzel(size * 2, 700)
    tw = sum(f.getlength(ch) for ch in s) + track * size * 2 * (len(s) - 1)
    im = Image.new('L', (int(tw + 40), int(size * 2 * 1.6)), 0)
    d = ImageDraw.Draw(im)
    x = 20
    for ch in s:
        d.text((x, size * 1.6), ch, font=f, fill=255, anchor='lm')
        x += f.getlength(ch) + track * size * 2
    a = cv2.resize(np.asarray(im, np.float32) / 255, (im.width // 2, im.height // 2), interpolation=cv2.INTER_AREA)
    spr = spr_from(a, col)
    x = W / 2 - spr.shape[1] / 2
    shadow(c, spr, x, y, blur=8, op=0.6, dy=4)
    paste(c, spr, x, y)
    # little stars either side
    for sgn in (-1, 1):
        sx = W / 2 + sgn * (spr.shape[1] / 2 + 26)
        m = Image.new('L', (60, 60), 0)
        star4(ImageDraw.Draw(m), 30, 30, 14, 255)
        s = spr_from(np.asarray(m, np.float32) / 255, col)
        paste(c, s, sx - 30, y + spr.shape[0] / 2 - 30)
    return y + spr.shape[0]


@functools.lru_cache(None)
def logo(width):
    im = Image.open(f'{WS}/web/hulk-marketing-logo.png').convert('RGBA')
    im = im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255


def cta_pill(c, cy):
    tx = text('Get my free audit', 'pb', 56, tuple(INK), 0.0)
    m = np.zeros((44, 44), np.float32)
    cv2.line(m, (8, 36), (36, 8), 1, 6, cv2.LINE_AA)
    cv2.line(m, (14, 8), (36, 8), 1, 6, cv2.LINE_AA)
    cv2.line(m, (36, 8), (36, 30), 1, 6, cv2.LINE_AA)
    arr = spr_from(m, INK)
    bw, bh = tx.shape[1] + arr.shape[1] + 150, 136
    b = rrect(bw, bh, bh // 2, LIME)
    g, pad = glow_of(b, 34, LIME, 0.9)
    x, y = W / 2 - bw / 2, cy - bh / 2
    put_add(c, g, x - pad, y - pad, 0.55)
    paste(c, b, x, y)
    paste(c, tx, x + 62, y + bh / 2 - tx.shape[0] / 2)
    paste(c, arr, x + 62 + tx.shape[1] + 24, y + bh / 2 - 22)
    return y + bh


def darken(c, k=0.55, blur=0):
    if blur:
        c[:] = cv2.GaussianBlur(c, (0, 0), blur)
    c *= k
    return c


def light_burst(c, x, y, col, k=0.5, n=28, length=900):
    m = np.zeros((H, W), np.float32)
    for i in range(n):
        a = i / n * 2 * math.pi
        w = 0.045
        pts = np.array([[x, y], [x + length * math.cos(a - w), y + length * math.sin(a - w)],
                        [x + length * math.cos(a + w), y + length * math.sin(a + w)]], np.int32)
        cv2.fillPoly(m, [pts], 1.0, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 12)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    fall = np.exp(-(((xx - x) ** 2 + (yy - y) ** 2) / (length * 0.55) ** 2))
    c += (m * fall)[..., None] * col * k
    return c


def sparkles(c, pts, col, k=1.0):
    for x, y, r in pts:
        m = Image.new('L', (int(r * 4), int(r * 4)), 0)
        star4(ImageDraw.Draw(m), r * 2, r * 2, r, 255, 0.16)
        s = spr_from(np.asarray(m, np.float32) / 255, col)
        g, pad = glow_of(s, r * 0.5, col, 1.0)
        put_add(c, g, x - r * 2 - pad, y - r * 2 - pad, 0.8 * k)
        paste(c, s, x - r * 2, y - r * 2, k)


def grade(c, seed=0):
    rng = np.random.default_rng(seed)
    c = np.clip(c, 0, 1)
    c = c + rng.standard_normal(c.shape[:2]).astype(np.float32)[..., None] * 0.012
    return np.clip(c, 0, 1)


# ------------------------------------------------------------------ scenes
def set_table():
    c = table().copy()
    candle(c, 70, 1290, R=78)
    candle(c, 1010, 1660, R=72)
    return c


def scene1():
    c = set_table()
    crystal_ball(c, 540, 1560, 165)
    coin(c, 840, 1420, 30, 0.95, 20)
    coin(c, 890, 1470, 26, 0.9, -30)
    coin(c, 205, 1480, 28, 0.92, 50)
    back = card_back()
    for cx, cy, deg in ((262, 1000, 7), (540, 980, 0), (818, 1000, -7)):
        put_c(c, back, cx, cy, deg, 0.49)
    kicker(c, 'A READING FOR YOUR BUSINESS', 250)
    headline(c, [[('Your', False), ('business', False)], [('tarot', False), ('for', False), ('2027', True)]], 330, size=112)
    return c


def reveal_scene(card, deg, numeral, label, lines, glow_col=GOLD, burst=False, power=0.7, cy=1030, sc=0.92):
    c = set_table()
    crystal_ball(c, 540, 1560, 165, power=power)
    darken(c, 0.5, blur=6)
    if burst:
        light_burst(c, 540, cy, glow_col, 0.55)
        add_light(c, 540, cy, 700, glow_col, 0.35)
    else:
        add_light(c, 540, cy, 560, glow_col, 0.16)
    g, pad = glow_of(rotate(card, deg, sc), 40, glow_col, 0.8)
    put_add(c, g, 540 - g.shape[1] / 2, cy - g.shape[0] / 2, 0.45 if not burst else 0.9)
    put_c(c, card, 540, cy, deg, sc)
    y = kicker(c, f'{numeral}  ·  {label}', 200, col=glow_col if burst else GOLD)
    headline(c, lines, y + 22, size=88 if len(lines) < 3 else 78)
    return c


def scene2():
    return reveal_scene(card_ghost(), 0, 'I', 'THE GHOST  ·  UPRIGHT',
                        [[('You', False), ('stopped', False), ('posting', False)], [('in', False), ('March.', True)]])


def scene3():
    c = reveal_scene(card_boost(), 180, 'II', 'THE BOOST BUTTON  ·  REVERSED',
                     [[('Money', False), ('was', False), ('spent.', False)], [('Nobody', True), ('saw', True), ('it.', True)]])
    return c


def scene4():
    c = table().copy()
    candle(c, 70, 1290, R=78)
    add_light(c, 540, 1060, 900, LIME, 0.16)
    crystal_ball(c, 540, 1080, 400, power=1.3)
    back = card_back()
    put_c(c, back, 540, 1730, -4, 0.62)
    sparkles(c, [(220, 830, 18), (880, 900, 14), (820, 1420, 20), (250, 1350, 12)], LIME)
    y = kicker(c, 'THE FINAL CARD', 230, col=LIME)
    headline(c, [[('One', False), ('card', False), ('left.', False)], [('It', False), ('changes', False)], [('everything.', True)]], y + 26, size=96)
    return c


def scene5():
    c = reveal_scene(card_hulk(), 0, 'III', 'THE HULK  ·  UPRIGHT',
                     [[('A', False), ('year', False), ('of', False), ('the', False)], [('right', True), ('customers', True)], [('finding', False), ('you.', False)]],
                     glow_col=LIME, burst=True, power=1.2, cy=1110, sc=0.86)
    sparkles(c, [(150, 760, 22), (930, 820, 18), (120, 1300, 14), (960, 1250, 24), (860, 1580, 12), (210, 1560, 16)], LIME)
    return c


def scene6():
    c = set_table()
    darken(c, 0.62, blur=4)
    add_light(c, 540, 620, 600, LIME, 0.12)
    put_c(c, card_ghost(), 300, 640, -10, 0.42, a=0.9)
    put_c(c, card_boost(), 780, 640, 190, 0.42, a=0.9)
    g, pad = glow_of(card_hulk(), 34, LIME, 0.8)
    gs = cv2.resize(g, (int(g.shape[1] * 0.5), int(g.shape[0] * 0.5)))
    put_add(c, gs, 540 - gs.shape[1] / 2, 610 - gs.shape[0] / 2, 0.8)
    put_c(c, card_hulk(), 540, 610, 0, 0.5)
    # dim the first two cards a touch
    y = headline(c, [[('Don’t', False), ('like', False), ('your', False), ('reading?', False)], [('Change', False), ('it.', True)]], 980, size=74)
    cta_pill(c, y + 120)
    u = text('hulkmarketing.co.uk/audit/', 'psb', 40, tuple(OFF), 0.01)
    paste(c, u, W / 2 - u.shape[1] / 2, y + 230)
    lg = logo(430)
    paste(c, lg, W / 2 - lg.shape[1] / 2, y + 330)
    return c


SCENES = [('01_hook', scene1), ('02_the_ghost', scene2), ('03_boost_reversed', scene3), ('04_final_card', scene4),
          ('05_the_hulk', scene5), ('06_end_card', scene6)]


def save(c, p):
    Image.fromarray((np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)).save(p, quality=94)


if __name__ == '__main__':
    import sys
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(f'{WS}/cards', exist_ok=True)
    only = sys.argv[1:] or None
    if only and only[0] == 'cards':
        for nm, fn in (('back', card_back), ('ghost', card_ghost), ('boost', card_boost), ('hulk', card_hulk)):
            Image.fromarray((fn() * 255 + 0.5).astype(np.uint8)).save(f'{WS}/cards/{nm}.png')
        raise SystemExit
    ims = []
    for i, (nm, fn) in enumerate(SCENES):
        if only and nm[:2] not in only:
            continue
        c = grade(fn(), i)
        save(c, f'{OUT}/{nm}.jpg')
        ims.append(c)
        print('wrote', nm)
    if not only:
        th = [cv2.resize(x, (360, 640), interpolation=cv2.INTER_AREA) for x in ims]
        gap = 16
        sheet = np.ones((640 * 2 + gap * 3, 360 * 3 + gap * 4, 3), np.float32) * INK
        for k, t in enumerate(th):
            r, q = divmod(k, 3)
            sheet[gap + r * (640 + gap):gap + r * (640 + gap) + 640, gap + q * (360 + gap):gap + q * (360 + gap) + 360] = t
        save(sheet, f'{OUT}/scenes_overview.jpg')
