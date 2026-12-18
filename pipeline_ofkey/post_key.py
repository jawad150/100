"""Organic Fostering static post "The Spare Key" - 1080x1350 (4:5), drawn in code (no credits).
A hallway wall in morning sun beside the front door: an oak key rack with three brass pegs and hand-painted names,
"Jo", "Rob" and the newest, "Sam". Jo's worn brass key with a leather fob, Rob's car fob, and on Sam's peg a shiny new
key on a ring with a kraft paper tag: "For you. This is your home too."
Realism: metals shaded from a height field (bevels, torus ring, engraved groove) with window reflections, two-layer
shadows on the wall, window light falling across the scene, depth of field, grain.
House style: two-tone Nunito headline, hand-drawn magenta arrow, frosted footer card with the gradient CTA pill.
No exclamation marks, no em dashes. -> reel/organic_fostering/the_spare_key/"""
import os, sys, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, f'{ROOT}/pipeline_hulkcase')
import real as R
from real import noise, fbm, blend, shadow, paperize, LIGHT, HALF

S = R.S
W, H = 1080, 1350
NUN = f'{ROOT}/workspace_sol/fonts/Nunito-{{}}.ttf'
HAND = f'{ROOT}/workspace_ofcal/fonts/Caveat.ttf'
LOGO = f'{ROOT}/workspace_three/web/logo.png'
OUT = f'{ROOT}/reel/organic_fostering/the_spare_key'
PLUM, MAGENTA, ORANGE, PEACH = (91, 23, 79), (183, 0, 110), (255, 100, 17), (255, 212, 186)
INKBLUE = (30, 36, 70)


def NF(w, s):
    return ImageFont.truetype(NUN.format(w), int(s * S))


def HF(s, wght=650):
    f = ImageFont.truetype(HAND, int(s * S))
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def P(*v):
    return [x * S for x in v]


# ------------------------------------------------------------------ shading from a height field
def env(N):
    """what a shiny surface reflects: the bright window up-left, the warm room, a dark floor"""
    up = -N[..., 0] * 0.55 - N[..., 1] * 0.83
    e = np.clip(0.5 + 0.75 * up, 0, 1) ** 2.2
    band = np.exp(-((up - 0.15) / 0.10) ** 2) * 0.35            # the horizon line every polished metal shows
    return e + band


def shade(alpha, height, base, metal=1.0, gloss=60, k=2.6, tint=None, sd=1):
    """alpha, height: float arrays at canvas scale. returns uint8 RGBA"""
    h = cv2.GaussianBlur(height, (0, 0), 0.8 * S)
    gy, gx = np.gradient(h)
    N = np.dstack([-gx * k, -gy * k, np.ones_like(gx)])
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    dif = np.clip((N * LIGHT).sum(2), 0, 1)
    sp = np.clip((N * HALF).sum(2), 0, 1) ** gloss
    e = env(N)
    hh, ww = alpha.shape
    brush = noise(hh, ww, 1 * S, 30 * S, sd) * 0.10 + fbm(hh, ww, 60 * S, sd + 1, 3) * 0.25
    b = np.array(base, np.float32)
    col = b * ((1 - metal) * (0.35 + 0.75 * dif) + metal * (0.30 + 0.25 * dif + 0.85 * e + brush))[..., None]
    col += (sp * (180 + 75 * metal))[..., None]
    if tint is not None:
        col = col * (1 - tint[..., None] * 0.5) + tint[..., None] * 0.5 * np.array([90, 70, 40], np.float32)
    rgba = np.dstack([np.clip(col, 0, 255), np.clip(alpha, 0, 1) * 255]).astype(np.uint8)
    return rgba


def bevel_height(mask, bev):
    d = cv2.distanceTransform((mask > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    t = np.clip(d / bev, 0, 1)
    return t * t * (3 - 2 * t)


def mask_from(draw_fn, w, h):
    im = Image.new('L', (int(w * S), int(h * S)), 0)
    draw_fn(ImageDraw.Draw(im))
    return np.asarray(im).astype(np.float32) / 255


# ------------------------------------------------------------------ objects
def key(length=230, base=(214, 214, 220), worn=False, sd=3, bow='round'):
    """a house key hanging bow-up: round bow with a hole, shoulder, blade with cut teeth and a groove"""
    w, h = 110, length + 20
    cx = w / 2
    br = 40

    def dr(d):
        if bow == 'round':
            d.ellipse(P(cx - br, 6, cx + br, 6 + 2 * br), fill=255)
        else:
            d.rounded_rectangle(P(cx - br, 6, cx + br, 6 + 2 * br - 6), radius=18 * S, fill=255)
        y0 = 6 + 2 * br - 8
        d.rectangle(P(cx - 13, y0, cx + 13, y0 + 14), fill=255)               # neck
        d.rectangle(P(cx - 22, y0 + 12, cx + 22, y0 + 22), fill=255)          # shoulder
        bl0, bl1 = y0 + 22, length
        d.rectangle(P(cx - 14, bl0, cx + 6, bl1 - 10), fill=255)              # blade spine
        d.polygon(P(cx - 14, bl1 - 10, cx + 6, bl1 - 10, cx - 4, bl1 + 4), fill=255)
        teeth = [0, 12, 4, 15, 6, 13, 2, 10]
        n = len(teeth)
        pts = [(cx + 6, bl0)]
        for i, t in enumerate(teeth):
            y = bl0 + (bl1 - 14 - bl0) * (i + 0.5) / n
            pts += [(cx + 6 + t, y - 5), (cx + 6 + t, y + 5)]
        pts += [(cx + 6, bl1 - 12)]
        d.polygon(P(*sum(pts, ())), fill=255)
        d.ellipse(P(cx - 9, 16, cx + 9, 34), fill=0)                          # the ring hole
    m = mask_from(dr, w, h)
    m = cv2.GaussianBlur(m, (0, 0), 0.5 * S)
    hgt = bevel_height(m, 3.5 * S) * 1.0
    y0 = int((6 + 2 * br + 26) * S)
    g = np.zeros_like(m)
    cv2.line(g, (int((cx - 4) * S), y0), (int((cx - 4) * S), int((length - 22) * S)), 1.0, int(3 * S))
    hgt -= cv2.GaussianBlur(g, (0, 0), 0.8 * S) * 0.6                          # milled groove
    tint = None
    if worn:
        tint = np.clip(fbm(m.shape[0], m.shape[1], 18 * S, sd, 3) * 2.2, 0, 1) * (1 - bevel_height(m, 6 * S) * 0.4)
    rgba = shade(m, hgt, base, 1.0, 70 if not worn else 30, tint=tint, sd=sd)
    return Image.fromarray(rgba, 'RGBA'), (cx, 25)          # ring hole position in design px


def ring(R0=26, tube=3.2, base=(196, 198, 204)):
    n = int((R0 + tube + 6) * 2 * S)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - n / 2
    d = np.abs(np.hypot(xx, yy) - R0 * S)
    t = tube * S
    hgt = np.sqrt(np.clip(t * t - d * d, 0, None)) / t
    a = np.clip((t - d) / (0.8 * S), 0, 1)
    return Image.fromarray(shade(a, hgt * 1.6, base, 1.0, 80, k=3.0, sd=11), 'RGBA')


def peg(r=17, base=(184, 146, 76)):
    n = int((r + 4) * 2 * S)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - n / 2
    rr = np.hypot(xx, yy) / (r * S)
    hgt = np.sqrt(np.clip(1 - rr ** 2, 0, 1)) * 0.9 + np.exp(-((rr - 0.55) / 0.08) ** 2) * 0.06
    a = np.clip((1 - rr) * r * S / 1.2, 0, 1)
    return Image.fromarray(shade(a, hgt * 6, base, 1.0, 50, k=1.0, sd=21), 'RGBA')


def car_fob(w=78, h=128):
    def dr(d):
        d.rounded_rectangle(P(4, 22, w - 4, h - 4), radius=26 * S, fill=255)
        d.rounded_rectangle(P(w / 2 - 12, 2, w / 2 + 12, 30), radius=8 * S, fill=255)
    m = mask_from(dr, w, h)
    hgt = bevel_height(m, 10 * S) * 1.2
    for cy in (58, 92):                                          # two rubber buttons
        b = np.zeros_like(m)
        cv2.circle(b, (int(w / 2 * S), int(cy * S)), int(13 * S), 1.0, -1)
        hgt += cv2.GaussianBlur(b, (0, 0), 2 * S) * 0.35
    rgba = shade(m, hgt, (34, 34, 38), metal=0.15, gloss=22, k=3.0, sd=31)
    im = Image.fromarray(rgba, 'RGBA')
    d = ImageDraw.Draw(im)
    f = NF(800, 13)
    d.text(P(w / 2, 59), '▲', font=f, fill=(150, 150, 156), anchor='mm') if False else None
    d.polygon(P(w / 2, 52, w / 2 - 6, 63, w / 2 + 6, 63), fill=(140, 142, 148))      # lock / unlock marks
    d.rectangle(P(w / 2 - 6, 88, w / 2 + 6, 96), outline=(140, 142, 148), width=2 * S)
    hole = np.asarray(im).copy()
    cv2.circle(hole, (int(w / 2 * S), int(14 * S)), int(5 * S), (0, 0, 0, 0), -1)
    return Image.fromarray(hole, 'RGBA'), (w / 2, 14)


def leather_fob(w=58, h=104):
    def dr(d):
        d.rounded_rectangle(P(4, 4, w - 4, h - 4), radius=24 * S, fill=255)
    m = mask_from(dr, w, h)
    hgt = bevel_height(m, 9 * S)
    hh, ww = m.shape
    grain = noise(hh, ww, 1.5 * S, 1.5 * S, 41) * 0.05
    rgba = shade(m, hgt + grain, (122, 70, 40), metal=0.0, gloss=12, k=2.0, sd=41)
    im = Image.fromarray(rgba, 'RGBA')
    d = ImageDraw.Draw(im)
    for k in range(26):                                          # stitching
        a = k / 26 * 2 * math.pi
        x, y = w / 2 + (w / 2 - 12) * math.sin(a), h / 2 - (h / 2 - 12) * math.cos(a)
        d.ellipse(P(x - 1.4, y - 1.4, x + 1.4, y + 1.4), fill=(214, 186, 140))
    a = np.asarray(im).copy()
    cv2.circle(a, (int(w / 2 * S), int(16 * S)), int(5 * S), (0, 0, 0, 0), -1)
    return Image.fromarray(a, 'RGBA'), (w / 2, 16)


def tag(w=236, h=372):
    im = Image.new('RGBA', (int(w * S), int(h * S)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = 40
    d.polygon(P(c, 0, w - c, 0, w, c, w, h, 0, h, 0, c), fill=(214, 178, 126))
    im = paperize(im, 1.6, 0.10, 0.12, mott=0.08, soften=0.4)
    d = ImageDraw.Draw(im)
    d.ellipse(P(w / 2 - 26, 22, w / 2 + 26, 74), fill=(232, 204, 150))       # reinforcing ring
    d.ellipse(P(w / 2 - 25, 23, w / 2 + 25, 73), outline=(190, 156, 104), width=1 * S)
    d.ellipse(P(w / 2 - 10, 38, w / 2 + 10, 58), fill=(0, 0, 0, 0))
    lines = [('For you.', 62, 128), ('This is', 50, 204), ('your home', 50, 254), ('too.', 50, 304)]
    for t, s, y in lines:
        d.text(P(w / 2 + np.random.default_rng(y).uniform(-4, 4), y), t, font=HF(s, 700), fill=INKBLUE, anchor='mm')
    hx, hy = w / 2 + 52, 312                                             # a little hand-drawn heart
    pts = [(hx + 13 * math.sin(a) ** 3, hy - (11 * math.cos(a) - 4 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)))
           for a in np.linspace(0, 2 * math.pi, 60)]
    d.line(P(*sum(pts, ())), fill=MAGENTA, width=3 * S, joint='curve')
    return im, (w / 2, 48)


# ------------------------------------------------------------------ the set
def wall():
    h, w = H * S, W * S
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    yn, xn = yy / h, xx / w
    base = np.array([236, 226, 212], np.float32)
    tex = noise(h, w, 1 * S, 1 * S, 51) * 0.025 + fbm(h, w, 120 * S, 52, 4) * 0.06
    img = base * (1 + tex)[..., None]
    img *= (0.80 + 0.22 * (1 - yn) - 0.10 * xn)[..., None]
    return np.dstack([img, np.full((h, w), 255, np.float32)])


def sunlight(h, w):
    """window light: a skewed bright patch with soft mullion shadows, falling from the upper left"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u = (xx + yy * 0.42) / S
    v = (yy - xx * 0.10) / S
    win = ((u > 140) & (u < 980) & (v > 170) & (v < 1180)).astype(np.float32)
    mull = (np.abs(u - 560) < 14) | (np.abs(v - 640) < 12)
    win *= 1 - mull
    return cv2.GaussianBlur(win, (0, 0), 16 * S)


def board(w=800, h=124):
    W_, H_ = int(w * S), int(h * S)
    fib = noise(H_, W_, 1.2 * S, 90 * S, 61) + 0.6 * noise(H_, W_, 3 * S, 200 * S, 62)
    warp = fbm(H_, W_, 160 * S, 63, 3, aspect=5) * 22 * S
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    ring_ = np.hypot(yy - H_ * 1.8 + warp, (xx - W_ * 0.4) * 0.12) / (11 * S)
    fr = ring_ - np.floor(ring_)
    t = np.exp(-((fr - 0.8) / 0.12) ** 2)
    oak = np.array([186, 136, 86], np.float32)
    col = oak * (1 - 0.22 * t[..., None]) * (1 + 0.10 * fib[..., None])
    m = mask_from(lambda d: d.rounded_rectangle(P(0, 0, w, h), radius=10 * S, fill=255), w, h)
    hgt = bevel_height(m, 7 * S)
    gy, gx = np.gradient(cv2.GaussianBlur(hgt, (0, 0), 1 * S))
    N = np.dstack([-gx * 3, -gy * 3, np.ones_like(gx)])
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    dif = np.clip((N * LIGHT).sum(2), 0, 1)
    col *= (0.45 + 0.7 * dif)[..., None]
    col += (np.clip((N * HALF).sum(2), 0, 1) ** 30 * 50)[..., None]
    im = Image.fromarray(np.dstack([np.clip(col, 0, 255), m * 255]).astype(np.uint8), 'RGBA')
    for sx in (30, w - 30):                                        # screws
        sc = peg(7, (170, 170, 176))
        a = np.asarray(sc).copy()
        cv2.line(a, (int(3 * S), int(a.shape[0] / 2 + 3 * S)), (int(a.shape[1] - 3 * S), int(a.shape[0] / 2 - 3 * S)), (60, 60, 64, 255), int(1.5 * S))
        blend(im, a, sx * S - a.shape[1] / 2, h / 2 * S - a.shape[0] / 2)
    return im


def painted(im, text, x, y, size=50, fresh=False):
    """hand-painted white name on the oak, the paint slightly broken by the grain"""
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).text(P(x, y), text, font=HF(size, 720), fill=(250, 246, 238, 255), anchor='mm')
    a = np.asarray(lay).astype(np.float32)
    n = noise(a.shape[0], a.shape[1], 1 * S, 6 * S, 71 + len(text)) * (0.5 if fresh else 1.2)
    a[..., 3] *= np.clip(0.92 + n, 0, 1) * (1.0 if fresh else 0.86)
    im.alpha_composite(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'))


def hang(im, obj, anchor, at, ang, lift=0.5):
    """hang obj so its anchor point (design px) sits at `at` (design px), rotated by ang degrees about that point"""
    ax, ay = anchor
    pad = int(max(obj.size) * 0.8)
    big = Image.new('RGBA', (obj.width + 2 * pad, obj.height + 2 * pad), (0, 0, 0, 0))
    big.alpha_composite(obj, (pad, pad))
    r = big.rotate(ang, resample=Image.BICUBIC, center=(pad + ax * S, pad + ay * S))
    x, y = at[0] * S - pad - ax * S, at[1] * S - pad - ay * S
    A = np.asarray(r)[..., 3].astype(np.float32) / 255
    shadow(im, A, x + 14 * S * lift, y + 20 * S * lift, 8 * S * lift + 2 * S, 0.40, (40, 24, 14))
    shadow(im, A, x + 3 * S, y + 4 * S, 2.5 * S, 0.30, (40, 24, 14))
    blend(im, np.asarray(r), x, y)


def twine(im, p0, p1, sag=18, drop=0):
    pts = []
    for k in range(30):
        t = k / 29
        pts.append((p0[0] + (p1[0] - p0[0]) * t + sag * 0.3 * math.sin(math.pi * t), p0[1] + (p1[1] - p0[1]) * t + drop * math.sin(math.pi * t)))
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.line([(x * S, y * S) for x, y in pts], fill=(196, 170, 128, 255), width=int(4.2 * S), joint='curve')
    for k in range(0, 29, 2):
        x0, y0 = pts[k]; x1, y1 = pts[k + 1]
        d.line((x0 * S - S, y0 * S, x1 * S + S, y1 * S), fill=(150, 120, 80, 255), width=int(1.2 * S))
    A = np.asarray(lay)[..., 3].astype(np.float32) / 255
    shadow(im, A, 6 * S, 9 * S, 3 * S, 0.35, (40, 24, 14))
    im.alpha_composite(lay)


def door_frame(im):
    """white painted architrave of the front door on the right edge"""
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    x0 = int(958 * S)
    xs = np.arange(x0, w)
    prof = np.ones(len(xs), np.float32)
    u = (xs - x0) / S
    prof = 0.90 + 0.08 * np.clip(u / 10, 0, 1) - 0.18 * np.exp(-((u - 34) / 4) ** 2) + 0.06 * np.exp(-((u - 40) / 6) ** 2)
    col = np.array([244, 240, 232], np.float32) * prof[None, :, None]
    col = np.broadcast_to(col, (h, len(xs), 3)) * (0.86 + 0.16 * (1 - np.arange(h)[:, None, None] / h))
    a[:, x0:, :3] = col
    sh = np.exp(-((np.arange(w) - x0) / (14 * S)) ** 2) * (np.arange(w) < x0)
    a[..., :3] *= (1 - 0.22 * sh)[None, :, None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


# ------------------------------------------------------------------ layout
def headline(im):
    d = ImageDraw.Draw(im)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    lines = [('Some children have', PLUM, 78, 168), ('never had a key', PLUM, 78, 254), ('to anywhere.', MAGENTA, 92, 350)]
    for t, c, s, y in lines:
        ld.text(P(64, y), t, font=NF(900, s), fill=(255, 250, 244, 150), anchor='ls')
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10 * S)))
    for t, c, s, y in lines:
        d.text(P(64, y), t, font=NF(900, s), fill=c, anchor='ls')


def arrow_note(im, text, tx, ty, path):
    d = ImageDraw.Draw(im)
    d.text(P(tx, ty), text, font=HF(46, 700), fill=MAGENTA, anchor='mm')
    pts = [(x * S, y * S) for x, y in path]
    d.line(pts, fill=MAGENTA, width=5 * S, joint='curve')
    (x1, y1), (x2, y2) = path[-2], path[-1]
    a = math.atan2(y2 - y1, x2 - x1)
    for s_ in (-1, 1):
        d.line((x2 * S, y2 * S, (x2 - 22 * math.cos(a + s_ * 0.5)) * S, (y2 - 22 * math.sin(a + s_ * 0.5)) * S), fill=MAGENTA, width=5 * S)


def footer(im):
    x0, y0, x1, y1 = 40, 1060, 1040, 1310
    a = np.asarray(im).astype(np.float32)
    reg = a[int(y0 * S):int(y1 * S), int(x0 * S):int(x1 * S), :3]
    reg = cv2.GaussianBlur(reg, (0, 0), 18 * S) * 0.25 + np.array([252, 248, 244], np.float32) * 0.75
    m = mask_from(lambda d: d.rounded_rectangle(P(0, 0, x1 - x0, y1 - y0), radius=30 * S, fill=255), x1 - x0, y1 - y0)[..., None]
    shadow(im, m[..., 0], x0 * S + 0, y0 * S + 10 * S, 18 * S, 0.22, (60, 30, 40))
    a = np.asarray(im).astype(np.float32)
    a[int(y0 * S):int(y1 * S), int(x0 * S):int(x1 * S), :3] = a[int(y0 * S):int(y1 * S), int(x0 * S):int(x1 * S), :3] * (1 - m) + reg * m
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'))
    d = ImageDraw.Draw(im)
    d.text(P(x0 + 36, y0 + 52), 'A key means you belong.', font=NF(800, 30), fill=PLUM, anchor='ls')
    d.text(P(x0 + 36, y0 + 92), 'You could be the one who hands it over.', font=NF(700, 28), fill=(96, 60, 88), anchor='ls')
    bx0, by0, bw, bh = x0 + 36, y0 + 118, 400, 84                 # gradient pill
    pill = np.zeros((int(bh * S), int(bw * S), 4), np.float32)
    g = np.linspace(0, 1, pill.shape[1])[None, :, None]
    pill[..., :3] = np.array(MAGENTA, np.float32) * (1 - g) + np.array(ORANGE, np.float32) * g
    pill[..., 3] = mask_from(lambda dd: dd.rounded_rectangle(P(0, 0, bw, bh), radius=42 * S, fill=255), bw, bh) * 255
    shadow(im, pill[..., 3] / 255, bx0 * S, by0 * S + 8 * S, 10 * S, 0.30, (120, 0, 70))
    blend(im, pill.astype(np.uint8), bx0 * S, by0 * S)
    d = ImageDraw.Draw(im)
    d.text(P(bx0 + 40, by0 + bh / 2 + 1), 'Start your enquiry', font=NF(800, 32), fill=(255, 255, 255), anchor='lm')
    ax, ay = bx0 + bw - 52, by0 + bh / 2
    d.line(P(ax, ay, ax + 22, ay), fill=(255, 255, 255), width=4 * S)
    d.line(P(ax + 12, ay - 10, ax + 22, ay, ax + 12, ay + 10), fill=(255, 255, 255), width=4 * S, joint='curve')
    d.text(P(x1 - 36, y0 + 152), '0161 241 1332', font=NF(900, 38), fill=PLUM, anchor='rs')
    d.text(P(x1 - 36, y0 + 190), 'organicfostering.co.uk', font=NF(700, 24), fill=(96, 60, 88), anchor='rs')
    d.text(P(bx0 + bw / 2, by0 + bh + 30), 'It carries no obligation.', font=NF(700, 22), fill=(110, 80, 100), anchor='mm')


def main():
    os.makedirs(OUT, exist_ok=True)
    a = wall()
    sun = sunlight(H * S, W * S)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    # rack
    bx, by, bw_, bh_ = 140, 456, 800, 124
    b = board(bw_, bh_)
    A = np.asarray(b)[..., 3].astype(np.float32) / 255
    shadow(im, A, bx * S + 12 * S, by * S + 16 * S, 10 * S, 0.45, (40, 24, 14))
    shadow(im, A, bx * S + 2 * S, by * S + 3 * S, 2 * S, 0.4, (40, 24, 14))
    blend(im, np.asarray(b), bx * S, by * S)
    names = [('Jo', 290), ('Rob', 540), ('Sam', 790)]
    for n, x in names:
        painted(im, n, x, by + 38, 50, fresh=(n == 'Sam'))
    pegy = by + 90
    pg = peg()
    for _, x in names:
        A = np.asarray(pg)[..., 3].astype(np.float32) / 255
        shadow(im, A, x * S - pg.width / 2 + 8 * S, pegy * S - pg.height / 2 + 12 * S, 4 * S, 0.5, (40, 24, 14))
        blend(im, np.asarray(pg), x * S - pg.width / 2, pegy * S - pg.height / 2)
    rg = ring()
    rr = 26
    # Jo: worn brass key + leather fob
    x = 290
    ring_c = (x, pegy - 12 + rr)
    lf, la = leather_fob()
    hang(im, lf, la, (ring_c[0] - 14, ring_c[1] + rr - 4), 9, 0.5)
    k1, a1 = key(214, (196, 160, 92), worn=True, sd=5, bow='square')
    hang(im, k1, a1, (ring_c[0] + 8, ring_c[1] + rr - 3), -6, 0.5)
    blend(im, np.asarray(rg), ring_c[0] * S - rg.width / 2, ring_c[1] * S - rg.height / 2)
    # Rob: car fob + silver key
    x = 540
    ring_c = (x, pegy - 12 + rr)
    k2, a2 = key(206, (178, 180, 186), worn=True, sd=7)
    hang(im, k2, a2, (ring_c[0] + 10, ring_c[1] + rr - 3), -9, 0.5)
    cf, ca = car_fob()
    hang(im, cf, ca, (ring_c[0] - 8, ring_c[1] + rr - 3), 5, 0.5)
    blend(im, np.asarray(rg), ring_c[0] * S - rg.width / 2, ring_c[1] * S - rg.height / 2)
    # Sam: the new key + tag
    x = 790
    ring_c = (x, pegy - 12 + rr)
    tg, ta = tag()
    tag_at = (ring_c[0] + 58, ring_c[1] + rr + 54)
    hang(im, tg, ta, tag_at, -5, 0.6)
    twine(im, (ring_c[0] + 14, ring_c[1] + rr - 6), (tag_at[0], tag_at[1]))
    k3, a3 = key(236, (226, 228, 234), worn=False, sd=9)
    hang(im, k3, a3, (ring_c[0] - 8, ring_c[1] + rr - 3), -13, 0.5)
    blend(im, np.asarray(rg), ring_c[0] * S - rg.width / 2, ring_c[1] * S - rg.height / 2)
    # window light over everything, the door frame, then the camera
    arr = np.asarray(im).astype(np.float32)
    arr[..., :3] *= (0.86 + 0.34 * sun)[..., None] * np.array([1.0, 0.98, 0.94], np.float32)
    arr[..., :3] += (sun * 10)[..., None] * np.array([1.0, 0.85, 0.6], np.float32)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
    im = door_frame(im)
    im = R.finish(im, (0.3, 0.3))
    headline(im)
    arrow_note(im, 'the newest name', 752, 412, [(868, 428), (884, 452), (850, 482)])
    lg = Image.open(LOGO).convert('RGBA')
    lw = 170
    lg = lg.resize((lw * S, int(lg.height * lw / lg.width * S)), Image.LANCZOS)
    im.alpha_composite(lg, (int(62 * S), int(30 * S)))
    footer(im)
    out = im.convert('RGB').resize((W, H), Image.LANCZOS)
    out.save(f'{OUT}/the_spare_key.jpg', quality=94)
    out.save(f'{OUT}/the_spare_key.png')
    print('saved')


if __name__ == '__main__':
    main()
