"""Hulk Marketing reel "The Heist" - 1080x1920, 30 fps, 25.6 s, with a voiceover (ElevenLabs v4, "Connor").
Six Seedream stills (workspace_hulkheist/img/s1-s6.png) cut on the beat of an ElevenLabs Music spy-jazz bed (100 bpm,
beat = 0.6 s, the band drops in at 4.8 s). Transitions: lamp-flicker open, zoom-through into the map, freeze-frame crew
intros with shutter flashes, whip pan, RGB glitch, sliding split strips, punch-cut montage, map-pin counter, typewriter
"DAY 90." with a light-leak reveal, a lime brand wipe, an iris close and a logo slam end card.
python reel_heist.py            -> reel/hulk_marketing/the_heist/hulk_marketing_the_heist.mp4
python reel_heist.py still T    -> one frame at T seconds to the scratch folder"""
import os, sys, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
WS = f'{ROOT}/workspace_hulkheist'
OUT = f'{ROOT}/reel/hulk_marketing/the_heist/hulk_marketing_the_heist.mp4'
FONTDIR = f'{ROOT}/workspace_sol/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
SCRATCH = '/tmp/claude-0/s/635449166205/scratchpad'
W, H, FPS, DUR = 1080, 1920, 30, 25.6
B = 0.6                                   # one beat at 100 bpm

INK = np.array([16, 18, 21], np.float32) / 255
LIME = np.array([157, 239, 105], np.float32) / 255
LIME8, INK8, WHITE8, SOFT8 = (157, 239, 105), (16, 18, 21), (255, 255, 255), (205, 210, 214)

# ------------------------------------------------------------------ timeline (seconds, on the beat grid)
T_DROP = 4.8           # band drops in: zoom-through into THE EYE
T_EYE_F = 5.4          # freeze frames
T_VOICE = 7.2
T_VOICE_F = 7.8
T_MAP = 9.6
T_MAP_F = 10.2
T_STRIPS = 12.0
T_SHOOT, T_WRITE, T_PIN = 13.2, 13.8, 14.4
T_COUNT = 15.0
T_DAY = 16.8
T_REVEAL = 17.4
T_CREW = 19.2
T_IRIS = 21.9
T_END = 22.2
T_BTN = 23.4


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def eout(x, k=3):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** k


def back(x, s=1.7):
    """ease-out with overshoot"""
    x = np.clip(x, 0, 1) - 1
    return 1 + x * x * ((s + 1) * x + s)


def win(t, a, b):
    return np.clip((t - a) / (b - a), 0, 1)


# ------------------------------------------------------------------ plates and camera
def load(i):
    return cv2.cvtColor(cv2.imread(f'{WS}/img/s{i}.png'), cv2.COLOR_BGR2RGB).astype(np.float32) / 255


PLATES = {i: load(i) for i in range(1, 7)}
SH, SW = PLATES[1].shape[:2]


def camera(img, z, fx, fy, dx=0.0, dy=0.0):
    cw, ch = SW / z, SH / z
    cx = np.clip(fx * SW, cw / 2, SW - cw / 2)
    cy = np.clip(fy * SH, ch / 2, SH - ch / 2)
    s = W / cw
    M = np.float32([[s, 0, W / 2 - cx * s + dx], [0, s, H / 2 - cy * s + dy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
YN = (_yy / H)[..., None]
VIG = (1 - 0.38 * np.clip(np.hypot((_xx - W / 2) / W, (_yy - H / 2) / H) * 1.7 - 0.25, 0, 1) ** 1.5)[..., None]
GRAIN = [np.random.default_rng(k).normal(0, 0.016, (H // 2, W // 2)).astype(np.float32) for k in range(8)]
_shade_cache = {}


def shade(a, top=0.0, bottom=0.0):
    k = (top, bottom)
    if k not in _shade_cache:
        g = 1 - bottom * np.clip((YN - 0.52) / 0.48, 0, 1) ** 1.4
        g = g * (1 - top * np.clip((0.32 - YN) / 0.32, 0, 1) ** 1.2)
        _shade_cache[k] = g.astype(np.float32)
    return a * _shade_cache[k]


def desat(a, k):
    lum = a.mean(axis=2, keepdims=True)
    return a * (1 - k) + lum * k


def radial_blur(a, amt, cx=W / 2, cy=H / 2, n=7):
    if amt < 0.004:
        return a
    acc = np.zeros_like(a)
    for i in range(n):
        s = 1 + amt * i / (n - 1)
        M = np.float32([[s, 0, cx - cx * s], [0, s, cy - cy * s]])
        acc += cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return acc / n


def hblur(a, k):
    k = int(k)
    return a if k < 2 else cv2.blur(a, (k, 1))


def shift(a, dx, dy=0):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))


# ------------------------------------------------------------------ sprites (text, logo, shapes)
_fc = {}


def F(w, size):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
    k = (w, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(f'{FONTDIR}/Poppins-{names[w]}.ttf', int(size))
    return _fc[k]


class Spr:
    def __init__(self, arr, pad):
        self.a, self.pad = arr, pad
        self.cw, self.ch = arr.shape[1] - 2 * pad, arr.shape[0] - 2 * pad


_sc = {}


def text_spr(t, f, fill, track=0, shadow=150, blur=10):
    key = (t, id(f), fill, track, shadow, blur)
    if key in _sc:
        return _sc[key]
    pad = 40
    tw = f.getlength(t) + track * max(len(t) - 1, 0)
    asc, desc = f.getmetrics()
    w, h = int(tw + 2 * pad + 4), int(asc + desc + 2 * pad)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))

    def draw(d, col, oy=0):
        x = pad
        if not track:
            d.text((x, pad + oy), t, font=f, fill=col)
            return
        for ch in t:
            d.text((x, pad + oy), ch, font=f, fill=col)
            x += f.getlength(ch) + track
    if shadow:
        sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        draw(ImageDraw.Draw(sh), (0, 0, 0, shadow), 3)
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    draw(ImageDraw.Draw(im), fill + (255,) if len(fill) == 3 else fill)
    s = Spr(np.asarray(im).astype(np.float32) / 255, pad)
    _sc[key] = s
    return s


def logo_spr(width):
    lg = Image.open(LOGO).convert('RGBA')
    lg = lg.resize((int(width), int(lg.height * width / lg.width)), Image.LANCZOS)
    return Spr(np.asarray(lg).astype(np.float32) / 255, 0)


LOGO_S = logo_spr(210)
LOGO_L = logo_spr(380)


def put(dst, sp, x, y, alpha=1.0, scale=1.0, ax=0.0, ay=0.0, reveal=1.0, dy=0.0):
    """composite sprite; (x, y) is where anchor (ax, ay) of the content box lands; reveal wipes left to right"""
    if alpha <= 0.003 or reveal <= 0:
        return
    a = sp.a
    pad = sp.pad
    if abs(scale - 1) > 1e-3:
        a = cv2.resize(a, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
        pad = sp.pad * scale
    cw, ch = sp.cw * scale, sp.ch * scale
    x0 = int(round(x - ax * cw - pad))
    y0 = int(round(y + dy - ay * ch - pad))
    if reveal < 1:
        a = a.copy()
        cut = int(pad + cw * reveal)
        a[:, cut:, 3] = 0
    h, w = a.shape[:2]
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    dx1, dy1 = min(W, x0 + w), min(H, y0 + h)
    if dx1 <= dx0 or dy1 <= dy0:
        return
    src = a[sy0:sy0 + (dy1 - dy0), sx0:sx0 + (dx1 - dx0)]
    al = src[..., 3:4] * alpha
    reg = dst[dy0:dy1, dx0:dx1]
    reg *= 1 - al
    reg += src[..., :3] * al


def rect(dst, x0, y0, x1, y1, col, alpha=1.0):
    x0, y0, x1, y1 = [int(round(v)) for v in (x0, y0, x1, y1)]
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 > x0 and y1 > y0:
        dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - alpha) + col * alpha


def flash(dst, k, col=(1.0, 1.0, 1.0)):
    if k > 0.003:
        dst[:] = dst * (1 - k) + np.array(col, np.float32) * k


def chrome(a):
    put(a, LOGO_S, 56, 96)


# ------------------------------------------------------------------ scene 1: the plan (0 - 4.8)
def s1_base(t):
    z = 1.0 + 0.10 * ease(t / T_DROP)
    fx = 0.5 + (0.36 - 0.5) * ease(t / T_DROP)
    fy = 0.52 + (0.555 - 0.52) * ease(t / T_DROP)
    zt = win(t, T_DROP - 0.4, T_DROP)                      # zoom-through into the polaroid
    z *= 1 + 2.2 * zt ** 2.2
    a = camera(PLATES[1], z, fx, fy)
    a = shade(a, top=0.6, bottom=0.45)
    a = radial_blur(a, 0.22 * zt ** 1.5)
    # lamp flicker on the open
    if t < 1.0:
        pat = [0, 0, .15, 0, .5, .1, .8, .4, 1, .7, 1, 1, .85, 1, 1]
        k = pat[min(int(t * 15), len(pat) - 1)]
        a = a * (0.08 + 0.92 * k)
    return a


def s1_text(a, t):
    chrome(a)
    k = eout(win(t, 0.2, 0.6))
    put(a, text_spr('THE TARGET:', F('xb', 46), WHITE8, track=6), W / 2, 250, alpha=k, ax=0.5, dy=20 * (1 - k))
    if t >= 1.2:
        n = int(round(500 * eout(win(t, 1.2, 2.3), 4)))
        s = text_spr(f'{n} CUSTOMERS.', F('black', 104), LIME8)
        pop = 1 + 0.08 * (1 - eout(win(t, 2.3, 2.6)))  if t > 2.3 else 1.0
        put(a, s, W / 2, 310, alpha=eout(win(t, 1.2, 1.35)), ax=0.5, scale=pop)
    k = eout(win(t, 2.6, 3.0))
    put(a, text_spr('The chain café had them.', F('sb', 42), WHITE8), W / 2, 460, alpha=k, ax=0.5, dy=24 * (1 - k))
    k = eout(win(t, 4.05, 4.4))
    put(a, text_spr('We wanted them back.', F('sb', 42), WHITE8), W / 2, 516, alpha=k, ax=0.5, dy=24 * (1 - k))


# ------------------------------------------------------------------ crew scenes (freeze-frame intros)
CREW = {
    2: dict(t0=T_DROP, tf=T_EYE_F, t1=T_VOICE, name='THE EYE', role='PHOTOGRAPHER',
            l1='Makes your work look', l2='as good as it is.', f0=(0.5, 0.40)),
    3: dict(t0=T_VOICE, tf=T_VOICE_F, t1=T_MAP, name='THE VOICE', role='COPYWRITER',
            l1='Turns “we’re open” into', l2='a reason to come in.', f0=(0.5, 0.40)),
    4: dict(t0=T_MAP, tf=T_MAP_F, t1=T_STRIPS, name='THE MAP', role='GOOGLE & SEO',
            l1='Puts you on the map.', l2='Literally.', f0=(0.5, 0.40)),
}


def crew_base(n, t):
    c = CREW[n]
    t0, tf = c['t0'], c['tf']
    fx, fy = c['f0']
    if t < tf:
        z = 1.0 + 0.10 * eout(win(t, t0, tf), 2)
    else:
        z = 1.10 + 0.025 * (t - tf)                          # held, barely drifting
    if n == 2:                                               # arriving out of the zoom-through
        z *= 1 + 0.35 * (1 - eout(win(t, T_DROP, T_DROP + 0.35), 3))
    shake = 9 * np.exp(-(t - T_DROP) * 9) if (n == 2 and t >= T_DROP) else 0
    a = camera(PLATES[n], z, fx, fy, dx=shake * np.sin(t * 90), dy=shake * np.cos(t * 70))
    a = shade(a, top=0.35, bottom=0.8)
    if n == 2:
        a = radial_blur(a, 0.2 * (1 - eout(win(t, T_DROP, T_DROP + 0.3), 2)))
    if t >= tf:                                              # freeze look: cooler, a little desaturated
        a = desat(a, 0.25)
        a = a * np.array([0.97, 1.0, 1.03], np.float32)
    return a


def crew_text(n, a, t):
    c = CREW[n]
    tf = c['tf']
    chrome(a)
    if t < tf:
        return
    lab = f'CREW MEMBER 0{n - 1}'
    nch = int(len(lab) * win(t, tf, tf + 0.3))
    if nch:
        put(a, text_spr(lab[:nch], F('sb', 24), LIME8, track=6, shadow=120), 72, 1150)
    fn = F('black', 128)
    nm = text_spr(c['name'], fn, INK8, shadow=0)
    p = eout(win(t, tf, tf + 0.22), 3)
    bw = (nm.cw + 36) * p
    rect(a, 60, 1196 + 4, 60 + bw, 1352 + 4, np.zeros(3, np.float32), 0.35)
    rect(a, 60, 1196, 60 + bw, 1352, LIME)
    put(a, nm, 78, 1190, reveal=p)
    k = eout(win(t, tf + 0.18, tf + 0.45))
    put(a, text_spr(c['role'], F('xb', 40), WHITE8, track=8), 72, 1384, alpha=k, dy=20 * (1 - k))
    k = eout(win(t, tf + 0.32, tf + 0.6))
    put(a, text_spr(c['l1'], F('med', 40), SOFT8), 72, 1446, alpha=k, dy=20 * (1 - k))
    k = eout(win(t, tf + 0.42, tf + 0.7))
    put(a, text_spr(c['l2'], F('med', 40), SOFT8), 72, 1498, alpha=k, dy=20 * (1 - k))


def crew_frame(n, t):
    a = crew_base(n, t)
    crew_text(n, a, t)
    tf = CREW[n]['tf']
    if t >= tf:
        flash(a, 0.85 * np.exp(-(t - tf) * 14))
    return a


# ------------------------------------------------------------------ montage
def strip_img(n, sh=530, foc=0.30):
    src = PLATES[n]
    sc = W / SW
    im = cv2.resize(src, (W, int(SH * sc)), interpolation=cv2.INTER_AREA)
    cy = int(im.shape[0] * foc)
    s = im[cy - sh // 2: cy + sh // 2].copy()
    yy = np.linspace(0, 1, sh)[:, None, None]
    s *= 1 - 0.55 * np.clip((yy - 0.5) / 0.5, 0, 1) ** 1.4
    return s


STRIPS = [strip_img(2), strip_img(3), strip_img(4)]
STRIP_Y = [226, 226 + 544, 226 + 2 * 544]
STRIP_LAB = ['SHOOT.', 'WRITE.', 'PIN.']


def strips_frame(t, under):
    a = under.copy()
    k = eout(win(t, T_STRIPS, T_STRIPS + 0.25))
    a = a * (1 - k) + INK * k
    for i in range(3):
        ts = T_STRIPS + i * 0.3
        p = eout(win(t, ts, ts + 0.3), 3)
        if p <= 0:
            continue
        side = -1 if i % 2 == 0 else 1
        dx = side * W * (1 - p)
        s = STRIPS[i]
        sp = (1 - p) * 140
        s2 = hblur(s, sp) if sp > 2 else s
        x0 = int(round(dx))
        y0 = STRIP_Y[i]
        xs0, xs1 = max(0, -x0), min(W, W - x0)
        a[y0:y0 + s2.shape[0], max(0, x0):max(0, x0) + (xs1 - xs0)] = s2[:, xs0:xs1]
        kk = eout(win(t, ts + 0.2, ts + 0.45))
        put(a, text_spr(STRIP_LAB[i], F('black', 84), LIME8 if i == 1 else WHITE8), 64 + dx, y0 + 530 - 120,
            alpha=kk, scale=1 + 0.25 * (1 - back(win(t, ts + 0.2, ts + 0.45))))
    chrome(a)
    put(a, text_spr('THE PLAN IN ACTION', F('sb', 24), LIME8, track=8, shadow=0), W / 2, 166,
        alpha=eout(win(t, T_STRIPS, T_STRIPS + 0.3)), ax=0.5)
    return a


PUNCH = {T_SHOOT: (2, 'SHOOT.', (0.5, 0.33)), T_WRITE: (3, 'WRITE.', (0.5, 0.35)), T_PIN: (4, 'PIN.', (0.5, 0.33))}


def pin_spr(size=90, col=LIME8):
    S = 4
    im = Image.new('RGBA', (size * S, int(size * 1.45) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = size * S / 2
    d.ellipse([0, 0, 2 * r, 2 * r], fill=col + (255,))
    d.polygon([(r * 0.22, r * 1.45), (2 * r - r * 0.22, r * 1.45), (r, 2.9 * r)], fill=col + (255,))
    d.ellipse([r * 0.55, r * 0.55, r * 1.45, r * 1.45], fill=INK8 + (255,))
    im = im.resize((size, int(size * 1.45)), Image.LANCZOS)
    pad = 20
    can = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0))
    sh.paste(Image.new('RGBA', im.size, (0, 0, 0, 140)), (pad + 4, pad + 8), im)
    can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    can.alpha_composite(im, (pad, pad))
    return Spr(np.asarray(can).astype(np.float32) / 255, pad)


PIN_BIG = pin_spr(170)
PIN_SM = pin_spr(56)


def punch_frame(t):
    key = max(k for k in PUNCH if t >= k)
    n, word, (fx, fy) = PUNCH[key]
    lt = t - key
    z = 1.55 + 0.18 * eout(lt / B, 2)
    a = camera(PLATES[n], z, fx, fy)
    a = shade(a, top=0.2, bottom=0.75)
    s = text_spr(word, F('black', 200), LIME8, shadow=190, blur=16)
    put(a, s, W / 2 - (70 if word == 'PIN.' else 0), 1330, ax=0.5, ay=0.5, scale=1 + 0.5 * (1 - back(win(lt, 0, 0.18))), alpha=eout(win(lt, 0, 0.08)))
    if word == 'PIN.':
        p = win(lt, 0.05, 0.35)
        px, py = 845, 1395
        yb = py - 420 * (1 - eout(p, 2)) if p < 1 else py
        put(a, PIN_BIG, px, yb, ax=0.5, ay=1.0, alpha=eout(win(lt, 0.05, 0.12)), scale=0.75)
        if lt > 0.3:   # ripple rings where the pin lands
            for j in range(2):
                q = win(lt, 0.3 + j * 0.12, 0.6 + j * 0.12)
                if 0 < q < 1:
                    r = 40 + 160 * q
                    ring = np.zeros((H, W), np.uint8)
                    cv2.ellipse(ring, (845, 1400), (int(r * 0.7), int(r * 0.22)), 0, 0, 360, 255, 4, cv2.LINE_AA)
                    m = (ring.astype(np.float32) / 255 * (1 - q))[..., None]
                    a[:] = a * (1 - m) + LIME * m
    chrome(a)
    if word == 'SHOOT.':
        flash(a, 0.9 * np.exp(-lt * 16))
    else:
        flash(a, 0.5 * np.exp(-lt * 22))
    return a


# map background for the counter
def make_map():
    rng = np.random.default_rng(5)
    m = Image.new('RGB', (W, H), INK8)
    d = ImageDraw.Draw(m)
    for _ in range(26):   # roads
        if rng.random() < 0.5:
            y = rng.uniform(0, H); d.line([(0, y), (W, y + rng.uniform(-300, 300))], fill=(34, 38, 42), width=int(rng.choice([6, 10, 18])))
        else:
            x = rng.uniform(0, W); d.line([(x, 0), (x + rng.uniform(-200, 200), H)], fill=(34, 38, 42), width=int(rng.choice([6, 10, 18])))
    for _ in range(12):   # blocks
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        d.rectangle([x, y, x + rng.uniform(60, 180), y + rng.uniform(60, 180)], fill=(24, 27, 31))
    d.line([(0, 1150), (W, 980)], fill=(46, 52, 56), width=28)   # high street
    a = np.asarray(m).astype(np.float32) / 255
    return a


MAP = make_map()
_prng = np.random.default_rng(9)
PINS = [(float(_prng.uniform(80, W - 80)), float(_prng.uniform(640, 1720)), float(_prng.uniform(0, 1))) for _ in range(46)]


def counter_frame(t):
    lt = t - T_COUNT
    dur = T_DAY - T_COUNT
    z = 1.0 + 0.08 * lt / dur
    M = np.float32([[z, 0, W / 2 - W / 2 * z], [0, z, H / 2 - H / 2 * z]])
    a = cv2.warpAffine(MAP, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    prog = eout(win(lt, 0.1, dur - 0.25), 2)
    for (x, y, when) in PINS:
        tp = 0.15 + when * (dur - 0.6)
        if lt >= tp:
            q = win(lt, tp, tp + 0.18)
            put(a, PIN_SM, x, y, ax=0.5, ay=1.0, scale=0.4 + 0.6 * back(q), alpha=eout(q * 2))
    # a dark panel behind the numbers
    rect(a, 0, 230, W, 600, INK, 0.78)
    chrome(a)
    k = eout(win(lt, 0, 0.2))
    put(a, text_spr('NEW CUSTOMERS', F('sb', 28), LIME8, track=8, shadow=0), W / 2, 270, alpha=k, ax=0.5)
    n = int(round(500 * prog))
    put(a, text_spr(f'{n}', F('black', 210), WHITE8 if n < 500 else LIME8, shadow=0), W / 2, 300, alpha=k, ax=0.5,
        scale=1 + 0.1 * (1 - eout(win(lt, dur - 0.3, dur - 0.1))) if n >= 500 else 1.0)
    bx0, bx1, by = 140, W - 140, 560
    rect(a, bx0, by, bx1, by + 12, np.array([0.2, 0.22, 0.24], np.float32))
    rect(a, bx0, by, bx0 + (bx1 - bx0) * prog, by + 12, LIME)
    return a


# ------------------------------------------------------------------ day 90
DAY = 'DAY 90.'


def day_frame(t):
    lt = t - T_DAY
    z = 1.16 - 0.14 * eout(win(t, T_REVEAL, T_CREW + 0.3), 2)
    a = camera(PLATES[5], z, 0.5, 0.52)
    a = shade(a, top=0.7, bottom=0.55)
    rv = eout(win(t, T_REVEAL, T_REVEAL + 0.5), 2)
    a = a * rv                                               # from black
    if t >= T_REVEAL:                                        # light leak sweeping across
        q = win(t, T_REVEAL - 0.05, T_REVEAL + 0.9)
        cx = -300 + 1700 * q
        g = np.exp(-(((_xx - cx) / 420) ** 2 + ((_yy - 700) / 900) ** 2))[..., None]
        leak = g * np.array([1.0, 0.62, 0.25], np.float32) * 0.9 * np.sin(np.pi * q)
        a = 1 - (1 - a) * (1 - leak)
    if rv > 0:
        put(a, LOGO_S, 56, 96, alpha=rv)
    nch = min(len(DAY), int(lt / 0.075) + 1)
    s = text_spr(DAY[:nch], F('black', 150), WHITE8, shadow=190, blur=16)
    full = text_spr(DAY, F('black', 150), WHITE8)
    put(a, s, W / 2 - full.cw / 2, 250)
    if t >= T_REVEAL + 0.3:
        k = eout(win(t, T_REVEAL + 0.3, T_REVEAL + 0.6))
        f = F('sb', 44)
        lab = text_spr('They found the little café.', f, LIME8, shadow=0)
        pw = lab.cw + 56
        y = 440 + 30 * (1 - k)
        rect(a, (W - pw) / 2 + 30, y, (W + pw) / 2 - 30, y + 76, INK, 0.88 * k)
        rect(a, (W - pw) / 2 + 12, y + 8, (W - pw) / 2 + 30, y + 68, INK, 0.88 * k)
        rect(a, (W + pw) / 2 - 30, y + 8, (W + pw) / 2 - 12, y + 68, INK, 0.88 * k)
        put(a, lab, W / 2, y + 8, alpha=k, ax=0.5)
    return a


# ------------------------------------------------------------------ crew walk + iris
W1 = ['We', 'don’t', 'steal', 'customers.']


def walk_frame(t):
    lt = t - T_CREW
    z = 1.0 + 0.09 * ease(win(t, T_CREW, T_END))
    a = camera(PLATES[6], z, 0.5, 0.46)
    a = shade(a, top=0.75, bottom=0.35)
    chrome(a)
    f1 = F('xb', 58)
    full = text_spr(' '.join(W1), f1, WHITE8)
    x = W / 2 - full.cw / 2
    for i, w in enumerate(W1):
        tw_ = 0.3 + i * 0.15
        q = win(lt, tw_, tw_ + 0.2)
        s = text_spr(w, f1, WHITE8, shadow=200, blur=14)
        put(a, s, x, 236, alpha=eout(q), dy=18 * (1 - eout(q)))
        x += f1.getlength(w + ' ')
    for j, (ln, y) in enumerate([('We just make sure', 322), ('they find you.', 408)]):
        q = win(lt, 1.6 + j * 0.6, 1.85 + j * 0.6)
        put(a, text_spr(ln, F('black', 70), LIME8, shadow=200, blur=14), W / 2, y, ax=0.5, alpha=eout(q),
            scale=1 + 0.18 * (1 - back(q)))
    return a


# ------------------------------------------------------------------ end card
def end_bg():
    a = np.ones((H, W, 3), np.float32) * INK
    glow = np.exp(-(((_xx - W / 2) / (W * 0.6)) ** 2 + ((_yy - H * 0.42) / (H * 0.35)) ** 2))[..., None]
    return a + glow * np.array([20, 40, 18], np.float32) / 255


END_BG = end_bg()


def end_frame(t):
    lt = t - T_END
    a = END_BG.copy()
    q = win(lt, 0, 0.3)
    put(a, LOGO_L, W / 2, 560, ax=0.5, scale=1 + 0.6 * (1 - eout(q, 4)), alpha=eout(q * 2.5))
    k = eout(win(lt, 0.3, 0.6))
    put(a, text_spr('WANT A CREW LIKE THIS?', F('sb', 28), LIME8, track=8, shadow=0), W / 2, 740, ax=0.5, alpha=k, dy=16 * (1 - k))
    k = eout(win(lt, 0.6, 0.85))
    put(a, text_spr('Let’s plan', F('black', 92), WHITE8, shadow=0), W / 2, 800, ax=0.5, alpha=k, dy=30 * (1 - k))
    k = eout(win(lt, 0.9, 1.15))
    put(a, text_spr('your heist.', F('black', 92), LIME8, shadow=0), W / 2, 910, ax=0.5, alpha=k, dy=30 * (1 - k))
    q = win(t, T_BTN, T_BTN + 0.3)
    if q > 0:
        s = BTN
        put(a, s, W / 2, 1138, ax=0.5, ay=0.5, scale=0.3 + 0.7 * back(q), alpha=eout(q * 3))
    k = eout(win(t, T_BTN + 0.25, T_BTN + 0.55))
    put(a, text_spr('hulkmarketing.co.uk/audit/', F('med', 32), SOFT8, shadow=0), W / 2, 1222, ax=0.5, alpha=k)
    return a


def make_btn():
    f = F('xb', 40)
    lab = 'Get your free audit'
    pw = int(f.getlength(lab) + 64 + 120)
    ph = 96
    pad = 30
    im = Image.new('RGBA', (pw + 2 * pad, ph + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 8, pad + pw, pad + ph + 8], radius=48, fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([pad, pad, pad + pw, pad + ph], radius=48, fill=LIME8 + (255,))
    d.text((pad + 60, pad + 22), lab, font=f, fill=INK8)
    ax, ay = pad + pw - 82, pad + 48
    d.line([(ax, ay), (ax + 34, ay)], fill=INK8, width=7)
    d.line([(ax + 20, ay - 14), (ax + 34, ay), (ax + 20, ay + 14)], fill=INK8, width=7)
    return Spr(np.asarray(im).astype(np.float32) / 255, pad)


BTN = make_btn()

# ------------------------------------------------------------------ transitions


def glitch(A, Bf, p, seed):
    rng = np.random.default_rng(seed)
    inten = np.sin(np.pi * p)
    src = Bf if (p > 0.5 if rng.random() > 0.3 else rng.random() < p) else A
    a = src.copy()
    for _ in range(int(3 + 10 * inten)):
        y0 = int(rng.uniform(0, H - 40))
        h = int(rng.uniform(12, 140))
        dx = int(rng.uniform(-1, 1) * 160 * inten)
        a[y0:y0 + h] = np.roll(src[y0:y0 + h], dx, axis=1)
    k = int(24 * inten)
    if k:
        a[..., 0] = np.roll(a[..., 0], k, axis=1)
        a[..., 2] = np.roll(a[..., 2], -k, axis=1)
    for _ in range(int(4 * inten)):   # lime scan bars
        y0 = int(rng.uniform(0, H))
        rect(a, 0, y0, W, y0 + int(rng.uniform(3, 10)), LIME, 0.55 * inten)
    return a


def whip(A, Bf, p):
    e = ease(p)
    off = e * W
    sp = np.sin(np.pi * p)
    a = shift(A, -off) + shift(Bf, W - off)
    return hblur(a, 1 + 260 * sp)


DIAG = (_xx + 0.45 * _yy) / (W + 0.45 * H)


def lime_wipe(A, Bf, p):
    pos = -0.25 + 1.5 * eout(p, 2)
    band = 0.13
    mb = np.clip((pos - DIAG) / 0.004, 0, 1)[..., None]               # B behind the band
    ml = np.clip((pos + band - DIAG) / 0.004, 0, 1)[..., None] - mb    # the lime band itself
    ml = np.clip(ml, 0, 1)
    return A * (1 - mb - ml) + Bf * mb + LIME * ml


def iris(A, p, cx=520, cy=700):
    r = 1500 * (1 - eout(p, 2)) ** 1.2
    d = np.hypot(_xx - cx, _yy - cy)
    m = np.clip((r - d) / 3, 0, 1)[..., None]
    ring = np.clip(1 - np.abs(d - r) / 5, 0, 1)[..., None] * (r > 2)
    out = A * m
    return out * (1 - ring) + LIME * ring


# ------------------------------------------------------------------ frame
def s1_frame(t):
    a = s1_base(t)
    s1_text(a, t)
    return a


def frame(t, f):
    if t < T_DROP:
        a = s1_frame(t)
        flash(a, 0.9 * win(t, T_DROP - 0.1, T_DROP))
    elif t < T_VOICE - 0.15:
        a = crew_frame(2, t)
        flash(a, 0.9 * np.exp(-(t - T_DROP) * 18))
    elif t < T_VOICE + 0.15:                                   # whip pan EYE -> VOICE
        p = win(t, T_VOICE - 0.15, T_VOICE + 0.15)
        a = whip(crew_frame(2, min(t, T_VOICE - 0.01)), crew_frame(3, max(t, T_VOICE)), p)
    elif t < T_MAP - 0.15:
        a = crew_frame(3, t)
    elif t < T_MAP + 0.15:                                     # glitch VOICE -> MAP
        p = win(t, T_MAP - 0.15, T_MAP + 0.15)
        a = glitch(crew_frame(3, min(t, T_MAP - 0.01)), crew_frame(4, max(t, T_MAP)), p, f)
    elif t < T_STRIPS:
        a = crew_frame(4, t)
    elif t < T_SHOOT:
        a = strips_frame(t, crew_frame(4, t))
    elif t < T_COUNT:
        a = punch_frame(t)
    elif t < T_DAY:
        a = counter_frame(t)
        if t > T_COUNT and t < T_COUNT + 0.1:
            a = glitch(punch_frame(T_COUNT - 0.01), a, win(t, T_COUNT - 0.05, T_COUNT + 0.1), f)
    elif t < T_CREW - 0.2:
        a = day_frame(t)
    elif t < T_CREW + 0.25:                                    # lime brand wipe -> crew walk
        p = win(t, T_CREW - 0.2, T_CREW + 0.25)
        a = lime_wipe(day_frame(t), walk_frame(t), p)
    elif t < T_IRIS:
        a = walk_frame(t)
    elif t < T_END:
        a = iris(walk_frame(t), win(t, T_IRIS, T_END))
    else:
        a = end_frame(t)
        flash(a, 0.35 * np.exp(-(t - T_END) * 10), tuple(LIME))
    a = a * VIG
    g = cv2.resize(GRAIN[f % 8], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    a = a + g
    fin = win(t, DUR - 0.35, DUR)
    return np.clip(a * (1 - fin), 0, 1)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            t = float(ts)
            img = (frame(t, int(t * FPS)) * 255).astype(np.uint8)
            p = f'{SCRATCH}/heist_{t:05.2f}.jpg'
            Image.fromarray(img).save(p, quality=88)
            print(p)
        return
    subprocess.run([sys.executable, os.path.join(HERE, 'audio_heist.py')], check=True)
    wav = f'{WS}/audio/mix.wav'
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for f in range(n):
        p.stdin.write((frame(f / FPS, f) * 255).astype(np.uint8).tobytes())
        if f % 150 == 0:
            print('frame', f, '/', n, flush=True)
    p.stdin.close()
    p.wait()
    print('wrote', OUT)


if __name__ == '__main__':
    main()
