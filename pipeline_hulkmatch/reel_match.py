"""Hulk Marketing reel "The Search Cup Final" (Match Day commentary) - 1080x1920, 30 fps, 30.5 s, built in code.
A floodlit night match drawn in code; TV-style graphics in Hulk lime and black (scoreboard bug with a running match
clock, LIVE badge, line-ups, lower-third captions, a Hulk logo stinger wipe between scenes). Two plumbers compete for
one customer: the search, Smith's out-of-date profile and a yellow card, a black-and-white VAR check of the reviews,
Jones's GOAL with shake and confetti, the replay of the booking, the full-time whistle and the end card.
Commentary: Kokoro TTS "George" (Apache 2.0). Sound: crowd, chants, groan, roar, whistles, stingers (audio_match.py).
python reel_match.py            -> reel/hulk_marketing/search_cup_final/hulk_marketing_search_cup_final.mp4
python reel_match.py still T..  -> frames to the scratch folder"""
import os, sys, math, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
WS = f'{ROOT}/workspace_hulkmatch'
OUT = f'{ROOT}/reel/hulk_marketing/search_cup_final/hulk_marketing_search_cup_final.mp4'
FONTDIR = f'{ROOT}/workspace_sol/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
SCRATCH = '/tmp/claude-0/s/635449166205/scratchpad'
W, H, FPS, DUR = 1080, 1920, 30, 30.5
INK8, LIME8, WHITE8, SOFT8 = (16, 18, 21), (157, 239, 105), (255, 255, 255), (205, 210, 214)
RED8, YEL8 = (235, 64, 64), (255, 214, 0)
INK = np.array(INK8, np.float32) / 255
LIME = np.array(LIME8, np.float32) / 255

# ------------------------------------------------------------------ timeline
T_SEARCH, T_SMITH, T_VAR, T_GOAL, T_REPLAY, T_FT, T_END = 4.0, 7.0, 13.4, 18.5, 19.9, 23.3, 24.9
STINGERS = [T_SEARCH, T_SMITH, T_REPLAY, T_END]
VO = [  # (file, time, caption lines)
    ('1', 0.4, ['Big match today.', 'One customer. One leaking boiler.']),
    ('2', 4.4, ['And she’s searching…', '“plumber near me”']),
    ('3', 7.3, ['Smith’s on the ball. Oh no.', 'Blurry logo. Hours from 2022.']),
    ('4', 13.7, ['VAR is checking the reviews…', '3.1 against 4.9']),
    ('5', 18.6, ['JONES SCORES!', 'Booked in 30 seconds. What a profile!']),
    ('6', 25.0, None),
]


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def eout(x, k=3):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** k


def back(x, s=1.7):
    x = np.clip(x, 0, 1) - 1
    return 1 + x * x * ((s + 1) * x + s)


def win(t, a, b):
    return float(np.clip((t - a) / (b - a), 0, 1))


_fc = {}


def F(w, size):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
    k = (w, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(f'{FONTDIR}/Poppins-{names[w]}.ttf', int(size))
    return _fc[k]


def vo_len(n):
    import soundfile as sf
    d, sr = sf.read(f'{WS}/vo/{n}.wav')
    return len(d) / sr


# ------------------------------------------------------------------ the stadium (drawn once, 1.25x for camera moves)
SC = 1.25
BW, BH = int(W * SC), int(H * SC)


def stadium():
    rng = np.random.default_rng(3)
    yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
    yn = yy / BH
    img = np.zeros((BH, BW, 3), np.float32)
    sky = np.array([8, 12, 22], np.float32) * (1 - yn[..., None]) + np.array([18, 26, 40], np.float32) * yn[..., None]
    img[:] = sky
    horizon = int(BH * 0.40)
    # stands with crowd specks
    stands = np.zeros((horizon - int(BH * 0.12), BW, 3), np.float32) + np.array([24, 26, 34], np.float32)
    h_ = stands.shape[0]
    crowd = rng.random((h_ // 5 + 1, BW // 5 + 1, 3)).astype(np.float32)
    crowd = cv2.resize(crowd, (BW, h_), interpolation=cv2.INTER_NEAREST)
    shade = np.linspace(0.35, 1.0, h_, dtype=np.float32)[:, None, None]
    stands = stands + (crowd * np.array([150, 120, 140], np.float32) * 0.55) * shade
    for r in range(0, h_, 34):               # tiers
        stands[r:r + 4] *= 0.4
    img[int(BH * 0.12):horizon] = stands
    # advertising boards: lime strip
    img[horizon - 26:horizon] = np.array([30, 34, 38], np.float32)
    img[horizon - 22:horizon - 6] = LIME * 255 * 0.85
    # pitch with perspective stripes
    py = yy[horizon:] - horizon
    depth = py / (BH - horizon)
    stripe = ((np.log1p(depth * 18) * 6.0).astype(int) % 2)
    g1, g2 = np.array([38, 120, 52], np.float32), np.array([46, 138, 60], np.float32)
    pitch = np.where(stripe[..., None] == 0, g1, g2) * (0.55 + 0.45 * depth[..., None])
    img[horizon:] = pitch
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    cx = BW / 2
    # pitch lines in perspective: halfway line and centre circle
    d.line([(0, horizon + 260), (BW, horizon + 260)], fill=(220, 235, 220), width=6)
    d.ellipse([cx - 360, horizon + 170, cx + 360, horizon + 350], outline=(220, 235, 220), width=6)
    d.ellipse([cx - 10, horizon + 254, cx + 10, horizon + 266], fill=(230, 240, 230))
    d.line([(cx - 900, BH), (cx - 480, horizon + 40)], fill=(220, 235, 220), width=6)
    d.line([(cx + 900, BH), (cx + 480, horizon + 40)], fill=(220, 235, 220), width=6)
    a = np.asarray(im).astype(np.float32) / 255
    # floodlights + glow
    for fx in (0.12, 0.88):
        lx, ly = BW * fx, BH * 0.06
        g = np.exp(-(((xx - lx) / 260) ** 2 + ((yy - ly) / 220) ** 2))[..., None]
        a = 1 - (1 - a) * (1 - g * np.array([0.95, 0.95, 1.0], np.float32) * 0.9)
        cone = np.exp(-((np.abs(xx - lx) - (yy - ly) * 0.35) / 160) ** 2) * (yy > ly) * np.exp(-(yy - ly) / 1400)
        a = 1 - (1 - a) * (1 - cone[..., None] * 0.10)
    return np.clip(a, 0, 1).astype(np.float32)


BG = stadium()
_rng_f = np.random.default_rng(9)
FLASHES = [(float(_rng_f.uniform(0, BW)), float(_rng_f.uniform(BH * 0.13, BH * 0.38)), float(_rng_f.uniform(0, DUR))) for _ in range(160)]


def bg_frame(t, z=1.0, fx=0.5, fy=0.5, mono=0.0, shake=0.0):
    cw, ch = W / z, H / z
    s = BW / (W * SC)
    cx = np.clip(fx * BW, cw * SC / 2, BW - cw * SC / 2)
    cy = np.clip(fy * BH, ch * SC / 2, BH - ch * SC / 2)
    k = 1 / SC * z
    dx, dy = (np.random.default_rng(int(t * 60)).normal(0, shake, 2) if shake > 0 else (0, 0))
    M = np.float32([[k, 0, W / 2 - cx * k + dx], [0, k, H / 2 - cy * k + dy]])
    a = cv2.warpAffine(BG, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    # camera flashes in the crowd
    lay = np.zeros((H, W), np.float32)
    for (x, y, t0) in FLASHES:
        ph = (t - t0) % 1.7
        if ph < 0.08:
            X, Y = int(x * k + M[0, 2]), int(y * k + M[1, 2])
            if 0 <= X < W and 0 <= Y < H:
                cv2.circle(lay, (X, Y), 4, 1.0, -1)
    lay = cv2.GaussianBlur(lay, (0, 0), 3)[..., None]
    a = 1 - (1 - a) * (1 - lay * 0.9)
    if mono > 0:
        lum = a.mean(2, keepdims=True)
        a = a * (1 - mono) + lum * mono
    return a


# ------------------------------------------------------------------ sprites
class Spr:
    def __init__(self, arr, pad):
        self.a, self.pad = arr, pad
        self.cw, self.ch = arr.shape[1] - 2 * pad, arr.shape[0] - 2 * pad


_sc = {}


def text_spr(t, f, fill, shadow=0, track=0):
    key = (t, id(f), fill, shadow, track)
    if key in _sc:
        return _sc[key]
    pad = 30
    tw = f.getlength(t) + track * max(len(t) - 1, 0)
    asc, desc = f.getmetrics()
    im = Image.new('RGBA', (int(tw + 2 * pad + 4), int(asc + desc + 2 * pad)), (0, 0, 0, 0))

    def draw(d, col, oy=0):
        x = pad
        if not track:
            d.text((x, pad + oy), t, font=f, fill=col)
            return
        for ch in t:
            d.text((x, pad + oy), ch, font=f, fill=col)
            x += f.getlength(ch) + track
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        draw(ImageDraw.Draw(sh), (0, 0, 0, shadow), 4)
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    draw(ImageDraw.Draw(im), fill + (255,) if len(fill) == 3 else fill)
    s = Spr(np.asarray(im).astype(np.float32) / 255, pad)
    _sc[key] = s
    return s


def img_spr(im, pad=0):
    return Spr(np.asarray(im.convert('RGBA')).astype(np.float32) / 255, pad)


def put(dst, sp, x, y, alpha=1.0, scale=1.0, ax=0.0, ay=0.0, rot=0.0):
    if alpha <= 0.003 or scale <= 0.01:
        return
    a, pad = sp.a, sp.pad
    if abs(scale - 1) > 1e-3 or abs(rot) > 0.01:
        h, w = a.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), rot, scale)
        cos, sin = abs(M[0, 0]), abs(M[0, 1])
        nw, nh = int(w * cos + h * sin), int(w * sin + h * cos)
        M[0, 2] += nw / 2 - w / 2
        M[1, 2] += nh / 2 - h / 2
        a = cv2.warpAffine(a, M, (nw, nh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        x0 = int(round(x - (ax - 0.5) * sp.cw * scale - nw / 2))
        y0 = int(round(y - (ay - 0.5) * sp.ch * scale - nh / 2))
    else:
        x0 = int(round(x - ax * sp.cw - pad))
        y0 = int(round(y - ay * sp.ch - pad))
    h, w = a.shape[:2]
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0, dx1, dy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if dx1 <= dx0 or dy1 <= dy0:
        return
    src = a[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0]
    al = src[..., 3:4] * alpha
    reg = dst[dy0:dy1, dx0:dx1]
    reg *= 1 - al
    reg += src[..., :3] * al


def rrect(w, h, r, fill, outline=None, ow=0, shadow=True):
    pad = 40 if shadow else 0
    im = Image.new('RGBA', (int(w + 2 * pad), int(h + 2 * pad)), (0, 0, 0, 0))
    if shadow:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 14, pad + w, pad + h + 14], radius=r, fill=(0, 0, 0, 150))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    ImageDraw.Draw(im).rounded_rectangle([pad, pad, pad + w, pad + h], radius=r, fill=fill, outline=outline, width=ow)
    return im, pad


def logo_pil(w):
    lg = Image.open(LOGO).convert('RGBA')
    return lg.resize((int(w), int(lg.height * w / lg.width)), Image.LANCZOS)


LOGO_S = img_spr(logo_pil(215))


# ------------------------------------------------------------------ broadcast chrome
def clock_str(t):
    s = 88 * 60 + 12 + int(t * 2.2)
    return f'{s // 60}:{s % 60:02d}'


def scorebug(a, t):
    jones = 1 if t >= T_GOAL + 0.15 else 0
    im, pad = rrect(560, 74, 14, INK8 + (235,), shadow=False)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([pad, pad, pad + 120, pad + 74], radius=14, fill=LIME8)
    d.text((pad + 60, pad + 37), clock_str(t), font=F('black', 30), fill=INK8, anchor='mm')
    d.text((pad + 150, pad + 37), 'SMITH', font=F('xb', 30), fill=WHITE8, anchor='lm')
    d.text((pad + 330, pad + 37), f'0 - {jones}', font=F('black', 34), fill=LIME8 if jones else WHITE8, anchor='mm')
    d.text((pad + 410, pad + 37), 'JONES', font=F('xb', 30), fill=WHITE8, anchor='lm')
    put(a, img_spr(im, pad), 40, 70)
    # LIVE badge
    blink = 0.6 + 0.4 * (math.sin(t * 6) > 0)
    im2, p2 = rrect(150, 56, 28, (235, 40, 40, 235), shadow=False)
    d2 = ImageDraw.Draw(im2)
    d2.ellipse([p2 + 22, p2 + 20, p2 + 38, p2 + 36], fill=(255, 255, 255, int(255 * blink)))
    d2.text((p2 + 92, p2 + 28), 'LIVE', font=F('black', 28), fill=WHITE8, anchor='mm')
    put(a, img_spr(im2, p2), W - 40 - 150, 79)


def lower_third(a, t):
    for n, at, lines in VO:
        if not lines:
            continue
        dur = vo_len(n)
        if not (at - 0.1 <= t <= at + dur + 0.5):
            continue
        k = eout(win(t, at - 0.1, at + 0.25)) * (1 - ease(win(t, at + dur + 0.15, at + dur + 0.5)))
        w = 940
        im, pad = rrect(w, 170, 18, INK8 + (230,), shadow=True)
        d = ImageDraw.Draw(im)
        d.rectangle([pad, pad, pad + 14, pad + 170], fill=LIME8)
        d.text((pad + 44, pad + 22), 'COMMENTARY', font=F('sb', 20), fill=LIME8)
        big = n == '5'
        d.text((pad + 44, pad + 52), lines[0], font=F('black', 46 if big else 40), fill=LIME8 if big else WHITE8)
        d.text((pad + 44, pad + 108), lines[1], font=F('sb', 34), fill=SOFT8)
        put(a, img_spr(im, pad), W / 2 - w / 2 - 300 * (1 - k), 1530, alpha=k)


def stinger(a_from, a_to, p):
    """lime broadcast wipe with the Hulk logo, revealing the next scene"""
    pos = -0.3 + 1.6 * ease(p)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dd = (xx / W) + 0.35 * (yy / H) - 0.175
    band = 0.32
    mb = np.clip((pos - dd) / 0.003, 0, 1)[..., None]
    ml = np.clip((pos + band - dd) / 0.003, 0, 1)[..., None] - mb
    ml = np.clip(ml, 0, 1)
    inner = np.clip((pos + band * 0.78 - dd) / 0.003, 0, 1)[..., None] - mb
    inner = np.clip(inner, 0, 1)
    out = a_from * (1 - mb - ml) + a_to * mb + LIME * ml
    out = out * (1 - inner) + INK * inner
    lx = (pos + band * 0.39) * W
    if -200 < lx < W + 200:
        put(out, LOGO_S, lx, H / 2, ax=0.5, ay=0.5)
    return out


# ------------------------------------------------------------------ scenes
def badge(col, letter):
    im = Image.new('RGBA', (180, 210), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(10, 10), (170, 10), (170, 120), (90, 200), (10, 120)], fill=col, outline=WHITE8, width=6)
    # crossed wrenches
    for ang in (-35, 35):
        w = Image.new('RGBA', (180, 210), (0, 0, 0, 0))
        wd = ImageDraw.Draw(w)
        wd.rounded_rectangle([82, 40, 98, 150], radius=8, fill=WHITE8)
        wd.ellipse([70, 30, 110, 66], fill=WHITE8)
        wd.ellipse([82, 26, 98, 48], fill=col)
        im.alpha_composite(w.rotate(ang, center=(90, 95), resample=Image.BICUBIC))
    d.text((90, 168), letter, font=F('black', 30), fill=WHITE8, anchor='mm')
    return img_spr(im)


BADGE_S = badge((120, 130, 140), 'S')
BADGE_J = badge((60, 140, 70), 'J')


def intro(t):
    a = bg_frame(t, z=1.0 + 0.06 * ease(t / T_SEARCH), fy=0.45)
    a = a * (0.35 + 0.65 * ease(t / 0.8))
    k = eout(win(t, 0.3, 0.8))
    put(a, text_spr('THE SEARCH CUP FINAL', F('xb', 34), LIME8, shadow=180, track=6), W / 2, 380, ax=0.5, alpha=k)
    put(a, text_spr('LIVE TONIGHT', F('sb', 24), SOFT8, shadow=160, track=8), W / 2, 432, ax=0.5, alpha=k)
    for i, (bd, name, side) in enumerate(((BADGE_S, 'SMITH', -1), (BADGE_J, 'JONES', 1))):
        q = back(win(t, 0.8 + 0.25 * i, 1.3 + 0.25 * i))
        x = W / 2 + side * 250 - side * 400 * (1 - q)
        put(a, bd, x, 760, ax=0.5, ay=0.5, alpha=min(1, q * 2))
        put(a, text_spr(name, F('black', 50), WHITE8, shadow=200), x, 900, ax=0.5, alpha=min(1, q * 2))
        put(a, text_spr('PLUMBING', F('sb', 24), SOFT8, shadow=160, track=6), x, 966, ax=0.5, alpha=min(1, q * 2))
    q = back(win(t, 1.4, 1.8))
    put(a, text_spr('VS', F('black', 90), LIME8, shadow=200), W / 2, 760, ax=0.5, ay=0.5, scale=0.4 + 0.6 * q, alpha=min(1, q * 2))
    q = eout(win(t, 2.0, 2.5))
    put(a, text_spr('PRIZE: 1 customer with a leaking boiler', F('sb', 30), WHITE8, shadow=200), W / 2, 1110, ax=0.5, alpha=q)
    return a


def phone_base(w=600, h=1060):
    im, pad = rrect(w, h, 60, (20, 22, 26, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([pad + 16, pad + 16, pad + w - 16, pad + h - 16], radius=46, fill=(246, 247, 249))
    d.rounded_rectangle([pad + w / 2 - 70, pad + 28, pad + w / 2 + 70, pad + 50], radius=11, fill=(20, 22, 26))
    return im, pad


def map_tile(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(228, 233, 226))
    r = np.random.default_rng(4)
    for _ in range(9):
        if r.random() < 0.5:
            y = r.uniform(y0, y1); d.line([(x0, y), (x1, y + r.uniform(-60, 60))], fill=(255, 255, 255), width=int(r.choice([8, 14])))
        else:
            x = r.uniform(x0, x1); d.line([(x, y0), (x + r.uniform(-40, 40), y1)], fill=(255, 255, 255), width=int(r.choice([8, 14])))
    d.rectangle([x0 + 40, y0 + 60, x0 + 160, y0 + 140], fill=(200, 226, 196))


def pin(d, x, y, col, label):
    d.ellipse([x - 22, y - 60, x + 22, y - 16], fill=col)
    d.polygon([(x - 18, y - 30), (x + 18, y - 30), (x, y)], fill=col)
    d.ellipse([x - 8, y - 46, x + 8, y - 30], fill=WHITE8)
    d.text((x, y + 24), label, font=F('xb', 22), fill=(40, 44, 50), anchor='mm')


def search_scene(t):
    lt = t - T_SEARCH
    a = bg_frame(t, z=1.12, fy=0.52) * 0.55
    im, pad = phone_base()
    d = ImageDraw.Draw(im)
    x0, y0 = pad + 40, pad + 90
    d.rounded_rectangle([x0, y0, x0 + 520, y0 + 76], radius=38, fill=WHITE8, outline=(210, 214, 220), width=2)
    query = 'plumber near me'
    nch = int(len(query) * win(lt, 0.5, 2.0))
    d.text((x0 + 36, y0 + 38), query[:nch] + ('|' if (lt * 2) % 1 < 0.5 and nch < len(query) else ''), font=F('med', 30), fill=(40, 44, 50), anchor='lm')
    d.ellipse([x0 + 452, y0 + 14, x0 + 500, y0 + 62], outline=(120, 126, 134), width=4)
    map_tile(d, pad + 16, pad + 190, pad + 584, pad + 760)
    if lt > 2.1:
        pin(d, pad + 190, pad + 420, (140, 146, 152), 'Smith')
        pin(d, pad + 400, pad + 560, (60, 150, 70), 'Jones')
        d.text((pad + 40, pad + 800), '2 results nearby', font=F('sb', 26), fill=(90, 96, 104))
    q = eout(win(lt, 0, 0.5))
    put(a, img_spr(im, pad), W / 2, 330 + 120 * (1 - q), ax=0.5, alpha=q)
    return a


def profile_card(name, stars, rating, reviews, rows, photos, logo_blur, button=None):
    w, h = 900, 760
    im, pad = rrect(w, h, 28, WHITE8 + (255,))
    d = ImageDraw.Draw(im)
    x0, y0 = pad + 40, pad + 40
    # logo
    lg = Image.new('RGBA', (120, 120), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lg)
    ld.rounded_rectangle([0, 0, 120, 120], radius=24, fill=(60, 150, 70) if not logo_blur else (130, 136, 142))
    ld.text((60, 62), name[0], font=F('black', 70), fill=WHITE8, anchor='mm')
    if logo_blur:
        lg = lg.filter(ImageFilter.GaussianBlur(9))
    im.alpha_composite(lg, (x0, y0))
    d.text((x0 + 150, y0 + 10), name, font=F('black', 46), fill=(30, 32, 36))
    sx = x0 + 150
    for i in range(5):
        col = (246, 180, 30) if i < stars else (214, 216, 220)
        pts = [(sx + i * 40 + 17 + 17 * math.cos(math.radians(-90 + k * 36)) * (1 if k % 2 == 0 else 0.45),
                y0 + 92 + 17 * math.sin(math.radians(-90 + k * 36)) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
        d.polygon(pts, fill=col)
    d.text((sx + 212, y0 + 92), f'{rating}  ({reviews} reviews)', font=F('sb', 28), fill=(80, 86, 94), anchor='lm')
    # photo strip
    py = y0 + 160
    if photos:
        cols = [(70, 120, 160), (190, 150, 90), (90, 150, 110), (160, 90, 90)]
        for i, c in enumerate(cols):
            d.rounded_rectangle([x0 + i * 205, py, x0 + i * 205 + 190, py + 150], radius=16, fill=c)
            d.rounded_rectangle([x0 + i * 205 + 50, py + 60, x0 + i * 205 + 140, py + 90], radius=10, fill=(255, 255, 255, 140))
    else:
        d.rounded_rectangle([x0, py, x0 + 820, py + 150], radius=16, fill=(236, 238, 241))
        d.text((x0 + 410, py + 75), 'No photos yet', font=F('sb', 30), fill=(150, 156, 164), anchor='mm')
    ry = py + 190
    for txt in rows:
        d.text((x0, ry), txt, font=F('sb', 32), fill=(50, 54, 60))
        ry += 64
    if button:
        d.rounded_rectangle([x0, pad + h - 130, x0 + 820, pad + h - 40], radius=45, fill=LIME8)
        d.text((x0 + 410, pad + h - 85), button, font=F('black', 38), fill=INK8, anchor='mm')
    return im, pad, (x0, py + 190)


SMITH_ROWS = ['Hours: Mon to Fri, 9 to 5', '(last updated 2022)', 'Last post: March 2022']
SMITH_CARD = profile_card('Smith Plumbing', 3, '3.1', 4, SMITH_ROWS, False, True)
JONES_CARD = profile_card('Jones Plumbing', 5, '4.9', 212, ['Open now. Replies in under 1 hour', 'Posted today: boiler fixed in Leeds'], True, False, 'Book now')


def red_x(size=60):
    im = Image.new('RGBA', (size + 20, size + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([4, 4, size + 16, size + 16], fill=RED8)
    d.line([(size * 0.35 + 10, size * 0.35 + 10), (size * 0.65 + 10, size * 0.65 + 10)], fill=WHITE8, width=8)
    d.line([(size * 0.65 + 10, size * 0.35 + 10), (size * 0.35 + 10, size * 0.65 + 10)], fill=WHITE8, width=8)
    return img_spr(im)


REDX = red_x()


def star_spr(r=26, col=(246, 180, 30)):
    im = Image.new('RGBA', (2 * r + 8, 2 * r + 8), (0, 0, 0, 0))
    pts = [(r + 4 + r * math.cos(math.radians(-90 + k * 36)) * (1 if k % 2 == 0 else 0.45),
            r + 4 + r * math.sin(math.radians(-90 + k * 36)) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
    ImageDraw.Draw(im).polygon(pts, fill=col)
    return img_spr(im)


STAR_S = star_spr()


def yellow_card():
    im = Image.new('RGBA', (260, 360), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 240, 340], radius=20, fill=YEL8)
    d.text((130, 280), 'OUT OF', font=F('black', 30), fill=INK8, anchor='mm')
    d.text((130, 312), 'DATE', font=F('black', 30), fill=INK8, anchor='mm')
    return img_spr(im)


YCARD = yellow_card()


def smith_scene(t):
    lt = t - T_SMITH
    groan = win(t, T_SMITH + 2.0, T_SMITH + 5.5)
    a = bg_frame(t, z=1.08 + 0.05 * ease(lt / 6), fx=0.4, fy=0.5) * 0.5
    im, pad, (rx, ry) = SMITH_CARD
    q = eout(win(lt, 0, 0.45))
    cx, cy = W / 2, 420 + 80 * (1 - q)
    put(a, img_spr(im, pad), cx, cy, ax=0.5, alpha=q)
    top = cy - pad
    left = cx - im.width / 2
    # red marks as the commentator names each problem
    marks = [(1.9, left + pad + 40 + 105, top + pad + 40 + 105), (2.7, left + pad + 860, top + pad + 40 + 160 + 75),
             (3.7, left + pad + 860, ry - pad + top + 32), (4.4, left + pad + 860, ry - pad + top + 160)]
    for tm, x, y in marks:
        if lt > tm:
            put(a, REDX, x, y, ax=0.5, ay=0.5, scale=back(win(lt, tm, tm + 0.25)))
    if lt > 5.3:
        q = back(win(lt, 5.3, 5.7))
        put(a, YCARD, W - 230, 1260, ax=0.5, ay=0.5, scale=q, rot=12 * q)
        put(a, text_spr('YELLOW CARD', F('black', 40), YEL8, shadow=200), 170, 1240, alpha=min(1, q))
    return a


def var_scene(t):
    lt = t - T_VAR
    a = bg_frame(t, z=1.18, fy=0.5, mono=1.0) * 0.45
    # scanlines
    a[::4] *= 0.85
    q = eout(win(lt, 0.1, 0.5))
    im, pad = rrect(860, 760, 26, INK8 + (240,), outline=LIME8, ow=4)
    d = ImageDraw.Draw(im)
    d.text((pad + 430, pad + 70), 'VAR CHECK', font=F('black', 64), fill=LIME8, anchor='mm')
    d.text((pad + 430, pad + 130), 'CHECKING: REVIEWS', font=F('sb', 26), fill=SOFT8, anchor='mm')
    put(a, img_spr(im, pad), W / 2, 380 + 60 * (1 - q), ax=0.5, alpha=q)
    p = eout(win(lt, 0.9, 3.2), 2)
    for i, (name, r, n, col) in enumerate((('SMITH', 3.1, 4, (170, 176, 182)), ('JONES', 4.9, 212, LIME8))):
        y = 600 + i * 220
        put(a, text_spr(name, F('black', 44), WHITE8), 170, y, alpha=q)
        val = r * p
        put(a, text_spr(f'{val:.1f}', F('black', 56), col), 910, y - 6, ax=1.0, alpha=q)
        put(a, STAR_S, 790, y + 34, ax=0.5, ay=0.5, alpha=q)
        rect_w = 740 * (val / 5)
        a[int(y + 90):int(y + 118), 170:910] = a[int(y + 90):int(y + 118), 170:910] * 0.3 + 0.12
        if rect_w > 2:
            a[int(y + 90):int(y + 118), 170:int(170 + rect_w)] = np.array(col, np.float32) / 255
        put(a, text_spr(f'{int(round(n * p))} reviews', F('sb', 28), SOFT8), 170, y + 130, alpha=q)
    return a


def var_decision_box(a, t):
    lt = t - T_VAR
    if lt > 3.6:
        q2 = back(win(lt, 3.6, 3.95))
        im, pad = rrect(620, 100, 50, LIME8 + (255,))
        d = ImageDraw.Draw(im)
        d.text((pad + 310, pad + 50), 'DECISION: JONES', font=F('black', 46), fill=INK8, anchor='mm')
        put(a, img_spr(im, pad), W / 2, 1185, ax=0.5, ay=0.5, scale=q2)


_cr = np.random.default_rng(21)
CONFETTI = [(float(_cr.uniform(0, W)), float(_cr.uniform(-400, 0)), float(_cr.uniform(160, 420)), float(_cr.uniform(0, 6.3)),
             [LIME8, WHITE8, (90, 200, 80)][int(_cr.integers(0, 3))]) for _ in range(140)]


def goal_scene(t):
    lt = t - T_GOAL
    shake = 16 * np.exp(-lt * 4)
    a = bg_frame(t, z=1.06 + 0.1 * eout(lt / 1.4), fy=0.5, shake=shake)
    flash = 0.8 * np.exp(-lt * 6)
    a = a * (1 - flash) + flash
    q = back(win(lt, 0.0, 0.3), 2.2)
    put(a, text_spr('GOAL', F('black', 260), LIME8, shadow=220), W / 2, 800, ax=0.5, ay=0.5, scale=0.3 + 0.7 * q, rot=-4 * (1 - q) - 3)
    put(a, text_spr('JONES PLUMBING', F('black', 54), WHITE8, shadow=200), W / 2, 1000, ax=0.5, alpha=eout(win(lt, 0.3, 0.6)))
    # confetti
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for (x, y0, v, ph, col) in CONFETTI:
        y = y0 + v * lt * 2.2
        xx = x + 40 * math.sin(lt * 3 + ph)
        if 0 < y < H:
            s = 10
            ang = lt * 6 + ph
            pts = [(xx + s * math.cos(ang + k * math.pi / 2), y + s * 0.5 * math.sin(ang + k * math.pi / 2)) for k in range(4)]
            d.polygon(pts, fill=col + (255,))
    o = np.asarray(lay).astype(np.float32) / 255
    a = a * (1 - o[..., 3:4]) + o[..., :3] * o[..., 3:4]
    return a


def replay_scene(t):
    lt = t - T_REPLAY
    a = bg_frame(t, z=1.1, fx=0.6, fy=0.5) * 0.5
    im, pad, (rx, ry) = JONES_CARD
    q = eout(win(lt, 0, 0.45))
    cx, cy = W / 2, 420 + 80 * (1 - q)
    put(a, img_spr(im, pad), cx, cy, ax=0.5, alpha=q)
    # replay tag
    tag, tp = rrect(220, 60, 30, LIME8 + (255,), shadow=False)
    td = ImageDraw.Draw(tag)
    for k in range(2):
        x = tp + 34 + k * 18
        td.polygon([(x + 16, tp + 18), (x + 16, tp + 42), (x, tp + 30)], fill=INK8)
    td.text((tp + 128, tp + 30), 'REPLAY', font=F('black', 26), fill=INK8, anchor='mm')
    put(a, img_spr(tag, tp), W / 2, 330, ax=0.5, alpha=q)
    # the booking: finger tap on "Book now", then BOOKED
    bx, by = cx, cy - pad + im.height - pad - 85 - 0
    by = cy + (im.height - 2 * pad) - 85
    if lt > 1.0:
        tq = win(lt, 1.0, 1.4)
        r = 30 + 90 * tq
        ring = np.zeros((H, W), np.float32)
        cv2.circle(ring, (int(bx + 120), int(by)), int(r), 1.0, 6, cv2.LINE_AA)
        m = (ring * (1 - tq))[..., None]
        a = a * (1 - m) + m
    if lt > 1.35:
        q2 = back(win(lt, 1.35, 1.7))
        b, bp = rrect(820, 90, 45, INK8 + (255,), shadow=False)
        bd = ImageDraw.Draw(b)
        bd.text((bp + 440, bp + 45), 'BOOKED in 30 seconds', font=F('black', 36), fill=LIME8, anchor='mm')
        bd.line([(bp + 150, bp + 46), (bp + 166, bp + 62), (bp + 196, bp + 28)], fill=LIME8, width=8, joint='curve')
        put(a, img_spr(b, bp), bx, by, ax=0.5, ay=0.5, scale=q2)
    return a


def fulltime(t):
    lt = t - T_FT
    a = bg_frame(t, z=1.0 + 0.04 * lt, fy=0.45) * (1 - 0.35 * ease(lt / 1.2))
    q = back(win(lt, 0.15, 0.55))
    im, pad = rrect(820, 300, 28, INK8 + (240,), outline=LIME8, ow=4)
    d = ImageDraw.Draw(im)
    d.text((pad + 410, pad + 70), 'FULL TIME', font=F('black', 54), fill=LIME8, anchor='mm')
    d.text((pad + 410, pad + 190), 'SMITH  0 - 1  JONES', font=F('black', 66), fill=WHITE8, anchor='mm')
    put(a, img_spr(im, pad), W / 2, 820, ax=0.5, ay=0.5, scale=q)
    return a


def end_card(t):
    lt = t - T_END
    a = np.ones((H, W, 3), np.float32) * INK
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-(((xx - W / 2) / 700) ** 2 + ((yy - H * 0.42) / 700) ** 2))[..., None]
    a = a + g * np.array([16, 34, 14], np.float32) / 255
    k = lambda t0: eout(win(lt, t0, t0 + 0.4))
    put(a, img_spr(logo_pil(360)), W / 2, 470, ax=0.5, alpha=k(0.0), scale=1 + 0.3 * (1 - k(0.0)))
    put(a, text_spr('Customers pick', F('black', 82), WHITE8), W / 2, 640, ax=0.5, alpha=k(0.2))
    put(a, text_spr('the best profile,', F('black', 82), WHITE8), W / 2, 740, ax=0.5, alpha=k(0.6))
    put(a, text_spr('not the best plumber.', F('black', 82), LIME8), W / 2, 840, ax=0.5, alpha=k(1.2))
    put(a, text_spr('Make sure it’s yours.', F('sb', 48), SOFT8), W / 2, 980, ax=0.5, alpha=k(2.6))
    q = back(win(lt, 3.2, 3.55))
    im, pad = rrect(600, 104, 52, LIME8 + (255,))
    d = ImageDraw.Draw(im)
    d.text((pad + 270, pad + 52), 'Get your free audit', font=F('xb', 40), fill=INK8, anchor='mm')
    d.line([(pad + 520, pad + 52), (pad + 556, pad + 52)], fill=INK8, width=7)
    d.line([(pad + 540, pad + 36), (pad + 556, pad + 52), (pad + 540, pad + 68)], fill=INK8, width=7)
    put(a, img_spr(im, pad), W / 2, 1150, ax=0.5, ay=0.5, scale=0.3 + 0.7 * q, alpha=min(1, q * 2))
    put(a, text_spr('hulkmarketing.co.uk/audit/', F('med', 34), SOFT8), W / 2, 1240, ax=0.5, alpha=k(3.6))
    return a


# ------------------------------------------------------------------ frame
def scene(t):
    if t < T_SEARCH:
        return intro(t)
    if t < T_SMITH:
        return search_scene(t)
    if t < T_VAR:
        return smith_scene(t)
    if t < T_GOAL:
        a = var_scene(t)
        var_decision_box(a, t)
        return a
    if t < T_REPLAY:
        return goal_scene(t)
    if t < T_FT:
        return replay_scene(t)
    if t < T_END:
        return fulltime(t)
    return end_card(t)


GRAIN = [np.random.default_rng(k).normal(0, 0.012, (H // 2, W // 2)).astype(np.float32) for k in range(6)]


def frame(t, f):
    a = None
    for ts in STINGERS:                                   # lime logo wipes
        if ts - 0.25 <= t < ts + 0.25:
            a = stinger(scene(ts - 0.01 if t < ts else t) if t < ts else scene(ts - 0.01), scene(max(t, ts)), win(t, ts - 0.25, ts + 0.25))
            break
    if a is None and T_VAR - 0.2 <= t < T_VAR + 0.15:    # VAR glitch in
        a = scene(t)
        r = np.random.default_rng(f)
        for _ in range(8):
            y0 = int(r.uniform(0, H - 60)); h = int(r.uniform(10, 90))
            a[y0:y0 + h] = np.roll(a[y0:y0 + h], int(r.uniform(-80, 80)), axis=1)
    if a is None:
        a = scene(t)
    if t < T_END:
        scorebug(a, t)
        lower_third(a, t)
    g = cv2.resize(GRAIN[f % 6], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    a = a + g
    a = a * min(1.0, t / 0.4) * (1 - win(t, DUR - 0.4, DUR))
    return np.clip(a, 0, 1)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            t = float(ts)
            img = (frame(t, int(t * FPS)) * 255).astype(np.uint8)
            p = f'{SCRATCH}/match_{t:05.2f}.jpg'
            Image.fromarray(img).save(p, quality=88)
            print(p)
        return
    subprocess.run([sys.executable, os.path.join(HERE, 'audio_match.py')], check=True)
    wav = f'{WS}/audio/mix.wav'
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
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
