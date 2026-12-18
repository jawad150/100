"""Hulk Marketing reel "The Business Forecast" - 1080x1920, 30 fps, built in code (no credits).
A TV weather bulletin for a high street: a 3D town map under a moving camera (real pinhole projection of the map
plane), a storm cloud and a 2.1 star tile over Dave's Barbers while the competitors sit in sunshine, a radar band of
unanswered reviews with lightning, wind arrows blowing "customers" away, an amber fog warning over a 9 second website,
a FORECAST UPDATE stinger, a lime high pressure "H" (Hulk Marketing) that pushes the weather away, the sun coming out
and the tile counting up to 4.9, fix chips, a 7-day outlook of bookings, and the end card.
Presenter: Kokoro TTS (vo_weather.py). Sound: audio_weather.py.
python reel_weather.py            -> reel/hulk_marketing/business_forecast/hulk_marketing_business_forecast.mp4
python reel_weather.py still T..  -> frames to the scratch folder"""
import os, sys, math, json, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
WS = f'{ROOT}/workspace_hulkweather'
OUT = f'{ROOT}/reel/hulk_marketing/business_forecast/hulk_marketing_business_forecast.mp4'
FONTDIR = f'{ROOT}/workspace_sol/fonts'
TYPE = f'{ROOT}/workspace_hulkcase/fonts/SpecialElite.ttf'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
SCRATCH = '/tmp/claude-0/s/635449166205/scratchpad'
W, H, FPS = 1080, 1920, 30
INK8, LIME8 = (16, 18, 21), (157, 239, 105)
INK = np.array(INK8, np.float32) / 255
LIME = np.array(LIME8, np.float32) / 255
AMBER = np.array([255, 176, 32], np.float32) / 255
RED = np.array([232, 72, 58], np.float32) / 255

# ------------------------------------------------------------------ timeline from the voiceover
INFO = json.load(open(f'{WS}/vo/info.json'))
VD = {k: v for k, v in INFO['dur'].items()}
PH = {k: v for k, v in INFO['phrases'].items()}
GAP = {'1': 0.6, '2': 0.55, '3': 0.35, '4': 0.35, '5': 0.75, '6': 0.35, '7': 0.45, '8': 0.5}
VS = {}
t = 0.0
for k in '12345678':
    t += GAP[k]
    VS[k] = round(t, 2)
    t += VD[k]
DUR = round(t + 1.3, 2)


def on(line, i):
    """time a phrase of a VO line starts"""
    return VS[line] + PH[line][i][0]


S2, S3, S4, S5, S6, S7, S8 = (VS[k] for k in '2345678')
T_FLY = S2 - 0.75                       # ident -> map
T_STING = S5 - 0.55                     # FORECAST UPDATE stinger
T_H = on('5', 1)                        # high pressure arrives
T_SUN = on('5', 2) + 0.4                # the sun comes out over Dave's
T_PANEL = S7 - 0.35
T_END = S8 - 0.4

CAPS = {
    '1': ['Good evening.', 'Here’s your *business forecast.*'],
    '2': ['Over Dave’s Barbers: *grey skies.*', 'Just two stars. Next door? *Sunshine.*'],
    '3': ['*Unanswered reviews* are rolling in,', 'and winds are blowing *customers away.*'],
    '4': ['Thick *fog* over his website.', '*Nine seconds* to load.'],
    '5': ['Update: *high pressure* is moving in.', 'It’s *Hulk Marketing.*'],
    '6': ['Reviews answered. Fresh photos.', 'Hours fixed. Loads in *under 2 seconds.*'],
    '7': ['The outlook? *Sunny,*', 'with a *100% chance of bookings.*'],
    '8': None,
}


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


def F(w, s):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
    k = (w, s)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(f'{FONTDIR}/Poppins-{names[w]}.ttf', int(s))
    return _fc[k]


def to_f(im):
    return np.asarray(im).astype(np.float32) / 255


def put(dst, spr, x, y, alpha=1.0, scale=1.0, anchor='c'):
    """composite an RGBA float sprite; anchor c = centre, b = bottom centre, tl = top left"""
    a = spr
    if abs(scale - 1) > 1e-3:
        if scale <= 0.01:
            return
        a = cv2.resize(spr, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    h, w = a.shape[:2]
    if anchor == 'c':
        x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    elif anchor == 'b':
        x0, y0 = int(round(x - w / 2)), int(round(y - h))
    else:
        x0, y0 = int(round(x)), int(round(y))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0, dx1, dy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if dx1 <= dx0 or dy1 <= dy0 or alpha <= 0.003:
        return
    src = a[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0]
    al = src[..., 3:4] * alpha
    reg = dst[dy0:dy1, dx0:dx1]
    reg *= 1 - al
    reg += src[..., :3] * al


def add_glow(dst, spr, x, y, alpha=1.0, scale=1.0):
    """additive sprite (light)"""
    a = spr if abs(scale - 1) < 1e-3 else cv2.resize(spr, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    h, w = a.shape[:2]
    x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0, dx1, dy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if dx1 <= dx0 or dy1 <= dy0:
        return
    dst[dy0:dy1, dx0:dx1] += a[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0, :3] * a[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0, 3:4] * alpha


_tc = {}


def text_sprite(txt, font, fill=(255, 255, 255), shadow=True, pad=24):
    key = (txt, font.path, font.size, fill, shadow)
    if key in _tc:
        return _tc[key]
    bb = font.getbbox(txt)
    w, h = bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - bb[0], pad - bb[1] + 4), txt, font=font, fill=(0, 0, 0, 200))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), txt, font=font, fill=fill + (255,))
    _tc[key] = to_f(im)
    return _tc[key]


def noise(h, w, cell, seed):
    r = np.random.default_rng(seed)
    a = r.random((h // cell + 2, w // cell + 2)).astype(np.float32)
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC) - 0.5


def fbm(h, w, cell, seed, o=4):
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for i in range(o):
        out += amp * noise(h, w, max(1, int(cell / 2 ** i)), seed + i)
        tot += amp
        amp *= 0.5
    return out / tot


# ------------------------------------------------------------------ the town map (top down, 3000 x 3000 px)
MW = 3000
DAVE = (1500, 1400)
RIVALS = [('Fade Lab', (960, 1720), '4.8'), ('Kut Club', (2080, 1720), '4.7'), ('Blade & Co', (2000, 980), '4.9')]


def build_map():
    r = np.random.default_rng(3)
    land = np.array([34, 44, 46], np.float32)
    m = np.ones((MW, MW, 3), np.float32) * land
    m *= (1 + 0.10 * fbm(MW, MW, 400, 5))[..., None]
    im = Image.fromarray(np.clip(m, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    # park
    d.polygon([(260, 300), (1060, 240), (1180, 900), (420, 1020)], fill=(38, 72, 50))
    for _ in range(260):
        x, y = r.uniform(300, 1100), r.uniform(300, 960)
        if d.im.getpixel((int(x), int(y)))[1] > 60:
            rr = r.uniform(9, 20)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(30, 58, 40))
    # river
    pts = [(x, 2380 + 140 * math.sin(x / 520) + 60 * math.sin(x / 190)) for x in range(-50, MW + 60, 20)]
    d.line(pts, fill=(36, 64, 88), width=190, joint='curve')
    d.line(pts, fill=(28, 52, 76), width=150, joint='curve')
    # streets
    roads = [([(80, 1500), (MW - 80, 1500)], 86, 'HIGH STREET'),
             ([(900, 200), (900, 2300)], 54, 'STATION ROAD'), ([(1700, 160), (1720, 2300)], 54, 'MILL LANE'),
             ([(2450, 300), (2420, 2300)], 50, None), ([(140, 1100), (MW - 140, 1020)], 44, None),
             ([(140, 1980), (MW - 140, 2020)], 46, 'CHURCH STREET')]
    blocks_mask = Image.new('L', (MW, MW), 0)
    bm = ImageDraw.Draw(blocks_mask)
    for pts_, wd, _ in roads:
        bm.line(pts_, fill=255, width=wd + 40)
    bm.line(pts, fill=255, width=260)
    bm.polygon([(230, 270), (1090, 210), (1210, 930), (390, 1050)], fill=255)
    bmask = np.asarray(blocks_mask)
    # buildings: little blocks with a lit edge and a shadow edge
    for gy in range(140, MW - 140, 70):
        for gx in range(140, MW - 140, 70):
            if r.random() < 0.18:
                continue
            w_, h_ = r.uniform(34, 62), r.uniform(34, 62)
            x0, y0 = gx + r.uniform(0, 8), gy + r.uniform(0, 8)
            if bmask[int(min(MW - 1, y0 + h_ / 2)), int(min(MW - 1, x0 + w_ / 2))] > 0:
                continue
            c = int(r.integers(-6, 7))
            d.rectangle((x0 + 5, y0 + 6, x0 + w_ + 5, y0 + h_ + 6), fill=(22, 28, 30))
            d.rectangle((x0, y0, x0 + w_, y0 + h_), fill=(58 + c, 66 + c, 70 + c))
            d.line((x0, y0, x0 + w_, y0), fill=(78 + c, 86 + c, 90 + c), width=3)
            d.line((x0, y0, x0, y0 + h_), fill=(72 + c, 80 + c, 84 + c), width=3)
    for pts_, wd, _ in roads:
        d.line(pts_, fill=(82, 88, 92), width=wd + 10)
        d.line(pts_, fill=(66, 72, 76), width=wd)
    x = 100
    while x < MW - 100:                                              # dashed centre line on the high street
        d.line((x, 1500, x + 40, 1500), fill=(120, 126, 128), width=5)
        x += 90
    # market square
    d.rounded_rectangle((1380, 1580, 1640, 1760), radius=24, fill=(74, 80, 84))
    for i in range(6):
        d.ellipse((1410 + i * 38, 1650, 1430 + i * 38, 1670), fill=(38, 72, 50))
    # the four shops get a clearer roof
    for _, (bx, by), _ in RIVALS + [('', DAVE, '')]:
        d.rectangle((bx - 46, by - 40, bx + 46, by + 40), fill=(92, 100, 104))
        d.line((bx - 46, by - 40, bx + 46, by - 40), fill=(130, 136, 140), width=4)
    lf = ImageFont.truetype(f'{FONTDIR}/Poppins-SemiBold.ttf', 34)
    for pts_, wd, name in roads:
        if name:
            (ax, ay), (bx, by) = pts_
            ang = math.degrees(math.atan2(by - ay, bx - ax))
            lab = Image.new('RGBA', (520, 70), (0, 0, 0, 0))
            ImageDraw.Draw(lab).text((260, 35), name, font=lf, fill=(150, 158, 160, 255), anchor='mm')
            lab = lab.rotate(-ang, expand=True, resample=Image.BICUBIC)
            px, py = (ax + (bx - ax) * 0.22, ay + (by - ay) * 0.22) if name != 'HIGH STREET' else (620, 1500)
            im.paste(lab, (int(px - lab.width / 2), int(py - lab.height / 2)), lab)
    a = np.asarray(im).astype(np.float32) / 255
    a += np.random.default_rng(8).normal(0, 0.006, a.shape[:2])[..., None]
    return np.clip(a, 0, 1)


MAP = build_map()
MAP2 = cv2.resize(MAP, (MW // 2, MW // 2), interpolation=cv2.INTER_AREA)
MAP4 = cv2.resize(MAP, (MW // 4, MW // 4), interpolation=cv2.INTER_AREA)

# ------------------------------------------------------------------ camera
FX = 1100.0
VOFF = -90.0
KM = np.float32([[FX, 0, W / 2], [0, FX, H / 2 + VOFF], [0, 0, 1]])
_gy, _gx = np.mgrid[0:H, 0:W].astype(np.float32)
RAYS = np.dstack([(_gx - W / 2) / FX, (_gy - H / 2 - VOFF) / FX, np.ones_like(_gx)])
RAYN = np.linalg.norm(RAYS, axis=2)

KEYS = [  # time, (cx, cy, distance, tilt deg, yaw deg)
    (T_FLY, (1500, 1480, 4200, 4, 0)),
    (S2 + 1.6, (1500, 1420, 1500, 46, -12)),
    (S3 - 0.2, (1490, 1430, 1380, 48, -4)),
    (S3 + 1.4, (1620, 1420, 2150, 42, 8)),
    (S4 - 0.1, (1640, 1420, 2200, 44, 10)),
    (S4 + 2.0, (1500, 1420, 1250, 30, 2)),
    (S5 + 0.4, (1500, 1420, 1250, 30, 2)),
    (T_H + 0.4, (1400, 1440, 2000, 44, -10)),
    (S6 - 0.2, (1480, 1430, 1600, 46, -6)),
    (S7, (1500, 1420, 1300, 48, 14)),
    (DUR, (1500, 1420, 1240, 48, 20)),
]


def cam_params(t):
    if t <= KEYS[0][0]:
        return KEYS[0][1]
    for (t0, a), (t1, b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            p = ease((t - t0) / (t1 - t0))
            return tuple(a[i] + (b[i] - a[i]) * p for i in range(5))
    return KEYS[-1][1]


def camera(t):
    cx, cy, D, th, ps = cam_params(t)
    th, ps = math.radians(th), math.radians(ps)
    T = np.array([cx, cy, 0.0])
    C = T + D * np.array([math.sin(th) * math.sin(ps), math.sin(th) * math.cos(ps), math.cos(th)])
    f = (T - C) / np.linalg.norm(T - C)
    right = np.array([math.cos(ps), -math.sin(ps), 0.0])
    down = np.cross(right, f)
    R = np.stack([right, down, f])
    Hm = KM @ np.column_stack([R[:, 0], R[:, 1], -R @ C])
    return R, C, Hm, D


def project(cam, X, Y, Z=0.0):
    R, C, _, _ = cam
    pc = R @ (np.array([X, Y, Z]) - C)
    if pc[2] <= 1:
        return None
    return (FX * pc[0] / pc[2] + W / 2, FX * pc[1] / pc[2] + H / 2 + VOFF, pc[2])


def render_map(cam, warm=0.0):
    R, C, Hm, D = cam
    sc = FX / D
    src, k = (MAP, 1) if sc > 0.62 else ((MAP2, 2) if sc > 0.31 else (MAP4, 4))
    Hk = Hm @ np.diag([k, k, 1]).astype(np.float64)
    a = cv2.warpPerspective(src, Hk, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    dz = RAYS[..., 0] * R[0, 2] + RAYS[..., 1] * R[1, 2] + RAYS[..., 2] * R[2, 2]
    hit = dz < -1e-4
    depth = np.where(hit, -C[2] / np.where(hit, dz, -1) * RAYN, 1e6)
    haze = 1 - np.exp(-np.maximum(depth - 900, 0) / 5200)
    sky = np.array([0.10, 0.13, 0.16], np.float32) * (1 - warm) + np.array([0.55, 0.62, 0.70], np.float32) * warm
    a = a * (1 - haze[..., None] * 0.85) + sky * haze[..., None] * 0.85
    if warm > 0:
        a = a * (1 + 0.55 * warm) * np.array([1.06, 1.02, 0.92], np.float32)
    return a


# ------------------------------------------------------------------ weather sprites
def cloud_sprite(kind='storm', w=560, h=330, seed=1):
    r = np.random.default_rng(seed)
    m = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(m)
    for _ in range(9):
        cx, cy = r.uniform(0.18, 0.82) * w, r.uniform(0.55, 0.75) * h
        rr = r.uniform(0.13, 0.20) * w
        d.ellipse((cx - rr, cy - rr * 0.8, cx + rr, cy + rr * 0.8), fill=255)
    for _ in range(4):
        cx, cy = r.uniform(0.32, 0.68) * w, r.uniform(0.35, 0.5) * h
        rr = r.uniform(0.15, 0.22) * w
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=255)
    d.rectangle((0.16 * w, 0.62 * h, 0.84 * w, 0.82 * h), fill=255)
    a = np.asarray(m.filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
    dist = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    hgt = np.sqrt(np.clip(dist / 40, 0, 1)) + fbm(h, w, 40, seed + 5, 3) * 0.25
    gy, gx = np.gradient(cv2.GaussianBlur(hgt, (0, 0), 3))
    lit = np.clip(0.72 - gx * 10 - gy * 16, 0.35, 1.2)
    yy = np.linspace(0, 1, h)[:, None]
    if kind == 'storm':
        base = np.array([0.42, 0.45, 0.52]) * (1.15 - 0.55 * yy)[..., None]
    elif kind == 'grey':
        base = np.array([0.66, 0.69, 0.74]) * (1.1 - 0.35 * yy)[..., None]
    else:
        base = np.array([0.97, 0.98, 1.0]) * (1.05 - 0.15 * yy)[..., None]
    col = base * lit[..., None]
    return np.dstack([np.clip(col, 0, 1), a]).astype(np.float32)


def soft_ellipse(w, h, a=0.6):
    m = np.zeros((h, w), np.float32)
    cv2.ellipse(m, (w // 2, h // 2), (int(w * 0.38), int(h * 0.36)), 0, 0, 360, 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), w * 0.08)
    return np.dstack([np.zeros((h, w, 3), np.float32), m * a])


def sun_core(r=120):
    n = int(r * 2.2)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - n / 2
    rr = np.hypot(xx, yy) / r
    disc = np.clip((1 - rr) * r / 2, 0, 1)
    col = np.array([1.0, 0.86, 0.32]) * (1 - 0.25 * rr[..., None]) + np.array([0.0, -0.12, -0.2]) * (rr[..., None] ** 2)
    col += np.exp(-(((xx + r * 0.35) / (r * 0.35)) ** 2 + ((yy + r * 0.35) / (r * 0.28)) ** 2))[..., None] * 0.3
    return np.dstack([np.clip(col, 0, 1), disc]).astype(np.float32)


def sun_glow(r=120):
    n = int(r * 7)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - n / 2
    rr = np.hypot(xx, yy) / r
    g = np.exp(-(rr / 1.6) ** 2) * 0.55 + np.exp(-(rr / 3.2) ** 2) * 0.25
    g *= np.clip((3.4 - rr) / 0.8, 0, 1)                         # fade to zero before the sprite edge: no square halo
    return np.dstack([np.ones((n, n, 3), np.float32) * np.array([1.0, 0.78, 0.35], np.float32), g]).astype(np.float32)


def sun_rays(r=120, n=12):
    s = int(r * 4.4)
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2
    for k in range(n):
        a = 2 * math.pi * k / n
        for (r0, r1, wd) in ((r * 1.25, r * 1.95, 0.10),):
            p = [(c + r0 * math.cos(a - wd), c + r0 * math.sin(a - wd)), (c + r1 * math.cos(a), c + r1 * math.sin(a)),
                 (c + r0 * math.cos(a + wd), c + r0 * math.sin(a + wd))]
            d.polygon(p, fill=(255, 206, 70, 255))
    return to_f(im.filter(ImageFilter.GaussianBlur(1.2)))


CLOUD_STORM = [cloud_sprite('storm', seed=s) for s in (1, 2)]
CLOUD_GREY = cloud_sprite('grey', seed=4)
CLOUD_WHITE = cloud_sprite('white', 480, 280, seed=7)
SHADOW = soft_ellipse(560, 300, 0.55)
SUNC, SUNG, SUNR = sun_core(), sun_glow(), sun_rays()


def rotate(spr, ang):
    h, w = spr.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
    return cv2.warpAffine(spr, M, (w, h), flags=cv2.INTER_LINEAR)


def draw_sun(a, x, y, s, t, alpha=1.0):
    add_glow(a, SUNG, x, y, alpha * 0.9, s)
    put(a, rotate(SUNR, t * 14), x, y, alpha, s)
    put(a, SUNC, x, y, alpha, s)


def star_pts(cx, cy, R_, r_=0.45):
    return [(cx + R_ * (1 if k % 2 == 0 else r_) * math.cos(math.radians(-90 + 36 * k)),
             cy + R_ * (1 if k % 2 == 0 else r_) * math.sin(math.radians(-90 + 36 * k))) for k in range(10)]


_tile = {}


def tile(val, good):
    """weather-style temperature tile showing a star rating"""
    key = (val, good)
    if key in _tile:
        return _tile[key]
    w, h = 210, 132
    im = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((15, 21, w + 15, h + 21), radius=26, fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    col = LIME8 if good else (226, 70, 56)
    d.rounded_rectangle((15, 15, w + 15, h + 15), radius=26, fill=col + (255,))
    d.rounded_rectangle((15, 15, w + 15, 15 + h * 0.45), radius=26, fill=tuple(min(255, c + 22) for c in col) + (255,))
    d.rectangle((15, 15 + h * 0.3, w + 15, 15 + h * 0.45), fill=col + (255,))
    tc = INK8 if good else (255, 255, 255)
    d.text((15 + 22, 15 + h / 2 + 2), val, font=F('black', 74), fill=tc, anchor='lm')
    d.polygon(star_pts(15 + w - 46, 15 + h / 2, 30), fill=tc)
    _tile[key] = to_f(im)
    return _tile[key]


_pin = {}


def pin(name, star=False):
    if name in _pin:
        return _pin[name]
    f = F('bold', 34)
    tw = int(f.getlength(name))
    w, h = tw + 64, 70
    im = Image.new('RGBA', (w + 20, h + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((10, 14, w + 10, h + 14), radius=35, fill=(0, 0, 0, 160))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    d = ImageDraw.Draw(im)
    fill = (255, 255, 255) if not star else LIME8
    d.rounded_rectangle((10, 8, w + 10, h + 8), radius=35, fill=fill + (255,))
    d.polygon([((w + 20) / 2 - 14, h + 6), ((w + 20) / 2 + 14, h + 6), ((w + 20) / 2, h + 34)], fill=fill + (255,))
    d.text(((w + 20) / 2, 8 + h / 2), name, font=f, fill=INK8, anchor='mm')
    d.ellipse(((w + 20) / 2 - 8, h + 44, (w + 20) / 2 + 8, h + 58), fill=(255, 255, 255, 230))
    _pin[name] = to_f(im)
    return _pin[name]


# ------------------------------------------------------------------ broadcast chrome
LG = Image.open(LOGO).convert('RGBA')


def logo(w):
    return to_f(LG.resize((int(w), int(LG.height * w / LG.width)), Image.LANCZOS))


LOGO_S, LOGO_M, LOGO_L = logo(200), logo(320), logo(460)


def bug():
    im = Image.new('RGBA', (560, 96), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 8, 556, 88), radius=18, fill=(16, 18, 21, 225))
    d.rounded_rectangle((330, 8, 556, 88), radius=18, fill=LIME8 + (255,))
    d.rectangle((330, 8, 350, 88), fill=LIME8 + (255,))
    d.text((443, 48), 'WEATHER', font=F('black', 34), fill=INK8, anchor='mm')
    lg = LG.resize((280, int(LG.height * 280 / LG.width)), Image.LANCZOS)
    im.alpha_composite(lg, (26, int(48 - lg.height / 2)))
    return to_f(im)


BUG = bug()


def clock_sprite(mm):
    im = Image.new('RGBA', (300, 96), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 8, 296, 88), radius=18, fill=(16, 18, 21, 225))
    d.ellipse((28, 38, 48, 58), fill=(235, 64, 64, 255))
    d.text((64, 48), 'LIVE', font=F('black', 30), fill=(255, 255, 255), anchor='lm')
    d.text((270, 48), f'18:{mm:02d}', font=F('bold', 32), fill=(205, 210, 214), anchor='rm')
    return to_f(im)


CLOCKS = {m: clock_sprite(m) for m in (59, 0)}


def ticker_sprite(items):
    f = F('bold', 32)
    seg = '     '.join(items) + '     '
    w = int(f.getlength(seg)) + 10
    im = Image.new('RGBA', (w * 2, 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 0
    for _ in range(2):
        for it in items:
            col = LIME8 if ':' not in it else (255, 255, 255)
            d.text((x, 40), it, font=f, fill=col + (255,), anchor='lm')
            x += f.getlength(it + '     ')
    return to_f(im), w


TICK_BAD = ticker_sprite(['HIGHFIELD HIGH STREET', 'REVIEWS: STORMY', 'WEBSITE: THICK FOG', 'PHOTOS: OUTDATED',
                          'BOOKINGS: FALLING', 'BUSINESS FORECAST'])
TICK_GOOD = ticker_sprite(['HIGHFIELD HIGH STREET', 'REVIEWS: ANSWERED', 'WEBSITE: CLEAR, 1.8s', 'PHOTOS: FRESH',
                           'BOOKINGS: RISING', 'BUSINESS FORECAST'])


def chrome(a, t, k):
    if k <= 0:
        return
    put(a, BUG, 40, 70 - (1 - k) * 160, k, 1.0, 'tl')
    put(a, CLOCKS[59 if t < S6 else 0], W - 340, 70 - (1 - k) * 160, k, 1.0, 'tl')
    by = H - 118 + (1 - k) * 160
    band = a[int(max(0, by)):int(min(H, by + 78))]
    if band.size:
        band *= 0.25
        band += INK * 0.75
        a[int(max(0, by)):int(max(0, by)) + 6] = a[int(max(0, by)):int(max(0, by)) + 6] * 0.2 + LIME * 0.8
    spr, w = TICK_GOOD if t > T_SUN else TICK_BAD
    off = (t * 150) % w
    put(a, spr[:, int(off):int(off) + W + 40], -10, by + 2, k, 1.0, 'tl')


_capc = {}


def caption(a, t):
    for k in '1234567':
        lines = CAPS[k]
        if not lines:
            continue
        t0, t1 = VS[k] - 0.1, VS[k] + VD[k] + 0.25
        if not (t0 <= t <= t1):
            continue
        al = min(win(t, t0, t0 + 0.25), 1 - win(t, t1 - 0.25, t1))
        if k not in _capc:
            f = F('black', 50)
            ims = []
            for ln in lines:
                parts = ln.split('*')
                wsum = sum(f.getlength(p) for p in parts)
                im = Image.new('RGBA', (int(wsum) + 60, 92), (0, 0, 0, 0))
                sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
                x = 30
                for i, p in enumerate(parts):
                    ImageDraw.Draw(sh).text((x, 50), p, font=f, fill=(0, 0, 0, 230), anchor='lm')
                    x += f.getlength(p)
                im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
                d = ImageDraw.Draw(im)
                x = 30
                for i, p in enumerate(parts):
                    d.text((x, 46), p, font=f, fill=(LIME8 if i % 2 else (255, 255, 255)) + (255,), anchor='lm')
                    x += f.getlength(p)
                ims.append(to_f(im))
            _capc[k] = ims
        for i, im in enumerate(_capc[k]):
            put(a, im, W / 2, 1520 + i * 78 + (1 - eout(win(t, t0, t0 + 0.35))) * 30, al)


# ------------------------------------------------------------------ overlays in map space
def ring_pts(cx, cy, r, wob, seed, n=90):
    rr = np.random.default_rng(seed)
    ph = rr.uniform(0, 6.28, 3)
    a = np.linspace(0, 2 * np.pi, n)
    rad = r * (1 + wob * (0.5 * np.sin(2 * a + ph[0]) + 0.3 * np.sin(3 * a + ph[1]) + 0.2 * np.sin(5 * a + ph[2])))
    return np.stack([cx + rad * np.cos(a), cy + rad * np.sin(a) * 0.85], 1)


def poly_screen(cam, pts):
    Hm = cam[2]
    p = np.column_stack([pts, np.ones(len(pts))]) @ Hm.T
    ok = p[:, 2] > 1e-3
    return (p[:, :2] / p[:, 2:3])[ok]


def isobars(a, cam, cx, cy, radii, col, alpha, seed, label=None, t=0.0, label_alpha=1.0):
    lay = np.zeros_like(a)
    for i, r in enumerate(radii):
        sp = poly_screen(cam, ring_pts(cx, cy, r, 0.12, seed + i))
        cv2.polylines(lay, [sp.astype(np.int32)], True, (1, 1, 1), 3, cv2.LINE_AA)
    a += lay * col * alpha * 0.8 - lay * a * alpha * 0.4


def radar(a, cam, t, k):
    """radar echoes of the review storm: green, yellow and red bands drifting east over Dave's"""
    if k <= 0:
        return
    n = 360
    x0, y0, size = 600, 700, 1800
    sh = (t - S3) * 160
    f = fbm(n, n, 60, 77, 4)
    M = np.float32([[1, 0, -sh * n / size], [0, 1, 0]])
    f = cv2.warpAffine(f, M, (n, n), borderMode=cv2.BORDER_WRAP)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    band = np.exp(-((xx - 0.18 - (t - S3) * 0.09) / 0.22) ** 2) * np.exp(-((yy - 0.42) / 0.36) ** 2)
    v = band * (0.55 + f * 1.4)
    rgb = np.zeros((n, n, 3), np.float32)
    al = np.zeros((n, n), np.float32)
    for th, c in ((0.18, (0.25, 0.82, 0.38)), (0.36, (0.98, 0.86, 0.22)), (0.52, (0.95, 0.30, 0.22))):
        m = cv2.GaussianBlur((v > th).astype(np.float32), (0, 0), 2)
        rgb = rgb * (1 - m[..., None]) + np.array(c, np.float32) * m[..., None]
        al = np.maximum(al, m * 0.62)
    S = np.float64([[size / n, 0, x0], [0, size / n, y0], [0, 0, 1]])
    Hs = cam[2] @ S
    lay = cv2.warpPerspective(np.dstack([rgb, al]), Hs, (W, H), flags=cv2.INTER_LINEAR)
    al = lay[..., 3:4] * k
    a *= 1 - al
    a += lay[..., :3] * al


def arrow_path(p0, p1, bend):
    p0, p1 = np.array(p0, np.float32), np.array(p1, np.float32)
    mid = (p0 + p1) / 2 + np.array([-(p1 - p0)[1], (p1 - p0)[0]]) * bend
    s = np.linspace(0, 1, 40)[:, None]
    return (1 - s) ** 2 * p0 + 2 * (1 - s) * s * mid + s ** 2 * p1


def winds(a, cam, t, t0, inward, alpha):
    if alpha <= 0:
        return
    lay = np.zeros_like(a)
    for i, (_, pos, _) in enumerate(RIVALS):
        p0, p1 = (DAVE, pos) if not inward else (pos, DAVE)
        path = arrow_path((p0[0], p0[1]), (p1[0], p1[1]), 0.18 * (1 if i % 2 else -1))
        sp = poly_screen(cam, path)
        if len(sp) < 4:
            continue
        L = len(sp)
        for j in range(4):                                    # chevrons travelling along the path
            u = ((t - t0) * 0.55 + j / 4) % 1.0
            u = 0.12 + u * 0.76
            idx = int(u * (L - 2))
            p, q = sp[idx], sp[idx + 1]
            d = (q - p) / (np.linalg.norm(q - p) + 1e-6)
            nrm = np.array([-d[1], d[0]])
            s = 22
            tip = p + d * s
            pts = np.array([tip - d * s * 1.6 + nrm * s, tip, tip - d * s * 1.6 - nrm * s])
            cv2.polylines(lay, [pts.astype(np.int32)], False, (1, 1, 1), 9, cv2.LINE_AA)
        cv2.polylines(lay, [sp.astype(np.int32)], False, (0.35, 0.35, 0.35), 3, cv2.LINE_AA)
    col = LIME if inward else np.array([0.86, 0.92, 1.0], np.float32)
    a += (lay * col - lay * a * 0.6) * alpha


# ------------------------------------------------------------------ panels
def browser_card():
    w, h = 640, 470
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 30, w + 20, h + 30), radius=28, fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), radius=28, fill=(250, 250, 252, 255))
    d.rounded_rectangle((20, 20, w + 20, 96), radius=28, fill=(228, 230, 234, 255))
    d.rectangle((20, 70, w + 20, 96), fill=(228, 230, 234, 255))
    for i, c in enumerate(((236, 96, 90), (242, 190, 60), (90, 196, 90))):
        d.ellipse((48 + i * 30, 48, 68 + i * 30, 68), fill=c)
    d.rounded_rectangle((160, 40, w - 10, 76), radius=18, fill=(255, 255, 255))
    d.text((184, 58), 'davesbarbers.co.uk', font=F('med', 24), fill=(130, 134, 140), anchor='lm')
    return to_f(im)


BROWSER = browser_card()


def spinner(a, x, y, t, r=52):
    for k in range(12):
        ang = math.radians(k * 30 + int(t * 12) * 30)
        g = 0.25 + 0.7 * (k / 11)
        p0 = (int(x + r * 0.55 * math.cos(ang)), int(y + r * 0.55 * math.sin(ang)))
        p1 = (int(x + r * math.cos(ang)), int(y + r * math.sin(ang)))
        cv2.line(a, p0, p1, (0.45 * g + 0.5 * (1 - g), 0.47 * g + 0.5 * (1 - g), 0.5 * g + 0.52 * (1 - g)), 9, cv2.LINE_AA)


def warning_banner(level='AMBER'):
    w, h = 960, 200
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 30, w + 20, h + 30), radius=26, fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), radius=26, fill=(255, 176, 32, 255))
    d.polygon([(90, 64), (150, 168), (30 + 0, 168)], fill=INK8)
    d.polygon([(90, 64), (150, 168), (30, 168)], outline=INK8)
    d.polygon([(90, 80), (138, 160), (42, 160)], fill=(255, 176, 32))
    d.rectangle((86, 100, 94, 136), fill=INK8)
    d.ellipse((85, 144, 95, 154), fill=INK8)
    d.text((190, 78), 'AMBER WARNING: FOG', font=F('black', 50), fill=INK8, anchor='lm')
    d.text((190, 148), 'Website taking 9 seconds to load', font=F('sb', 34), fill=(60, 40, 10), anchor='lm')
    return to_f(im)


WARN = warning_banner()


def chip(label):
    f = F('bold', 40)
    tw = int(f.getlength(label))
    w, h = tw + 140, 96
    im = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((15, 22, w + 15, h + 22), radius=48, fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((15, 15, w + 15, h + 15), radius=48, fill=(16, 18, 21, 236), outline=LIME8 + (255,), width=3)
    d.ellipse((30, 27, 102, 99), fill=LIME8)
    d.line((48, 64, 62, 80, 86, 48), fill=INK8, width=9, joint='curve')
    d.text((124, 15 + h / 2), label, font=f, fill=(255, 255, 255), anchor='lm')
    return to_f(im)


CHIPS = [chip(s) for s in ('Reviews answered', 'Fresh photos', 'Opening hours fixed', 'Loads in 1.8 seconds')]


def outlook_panel():
    w, h = 1000, 560
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 34, w + 20, h + 34), radius=36, fill=(0, 0, 0, 180))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), radius=36, fill=(16, 18, 21, 240))
    d.rounded_rectangle((20, 20, w + 20, 120), radius=36, fill=LIME8 + (255,))
    d.rectangle((20, 90, w + 20, 120), fill=LIME8 + (255,))
    d.text((60, 70), '7-DAY OUTLOOK', font=F('black', 46), fill=INK8, anchor='lm')
    d.text((w - 20, 70), 'Dave’s Barbers', font=F('bold', 32), fill=INK8, anchor='rm')
    for i, dname in enumerate(('MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN')):
        x = 20 + 70 + i * (w - 140) / 6
        d.text((x, 168), dname, font=F('bold', 32), fill=(205, 210, 214), anchor='mm')
    d.text((60, h - 26), 'Bookings per day', font=F('sb', 28), fill=(150, 156, 160), anchor='lm')
    return to_f(im)


PANEL = outlook_panel()
BOOK = [12, 15, 19, 22, 28, 36, 41]


def end_card(t, k):
    a = np.ones((H, W, 3), np.float32) * INK
    yy = _gy / H
    xx = _gx / W
    a += (np.exp(-(((xx - 0.5) / 0.6) ** 2 + ((yy - 0.36) / 0.30) ** 2)) * 0.16)[..., None] * LIME
    p = eout(win(t, T_END, T_END + 0.8))
    draw_sun(a, W / 2, 520, 0.7 + 0.25 * back(win(t, T_END + 0.1, T_END + 0.9)), t, p)
    put(a, LOGO_L, W / 2, 180, p)
    s1 = text_sprite('What’s your', F('black', 86))
    s2 = text_sprite('business forecast?', F('black', 86), LIME8)
    put(a, s1, W / 2, 860 + (1 - p) * 40, p)
    put(a, s2, W / 2, 960 + (1 - p) * 40, p)
    q = eout(win(t, T_END + 0.6, T_END + 1.2))
    f = F('xb', 50)
    lab = 'Get your free audit'
    tw = int(f.getlength(lab))
    bw, bh = tw + 170, 124
    im = Image.new('RGBA', (bw + 40, bh + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, bw + 20, bh + 20), radius=62, fill=LIME8 + (255,))
    d.text((70, 20 + bh / 2), lab, font=f, fill=INK8, anchor='lm')
    ax, ay = 70 + tw + 30, 20 + bh / 2
    d.line((ax, ay, ax + 44, ay), fill=INK8, width=9)
    d.line((ax + 24, ay - 20, ax + 44, ay, ax + 24, ay + 20), fill=INK8, width=9, joint='curve')
    put(a, to_f(im), W / 2, 1170, q, 0.9 + 0.1 * back(win(t, T_END + 0.6, T_END + 1.2)))
    put(a, text_sprite('hulkmarketing.co.uk/audit/', F('bold', 44), (255, 255, 255)), W / 2, 1320, q)
    put(a, text_sprite('Forecasts change. Yours can too.', F('med', 34), (180, 186, 190), False), W / 2, 1420, q)
    return a


# ------------------------------------------------------------------ scenes
def ident(t):
    a = np.ones((H, W, 3), np.float32) * INK
    xx, yy = _gx / W, _gy / H
    a += (np.exp(-(((xx - 0.5) / 0.7) ** 2 + ((yy - 0.42) / 0.38) ** 2)) * 0.10)[..., None] * LIME
    p = eout(win(t, 0.1, 1.0))
    draw_sun(a, W / 2, 760, 0.3 + 0.9 * back(win(t, 0.05, 0.9)), t * 1.6, p)
    sweep = np.exp(-((xx + yy * 0.4 - (t - 0.5) * 1.2) / 0.05) ** 2)
    put(a, LOGO_M, W / 2, 330, eout(win(t, 0.3, 0.9)))
    s1 = text_sprite('THE BUSINESS', F('black', 92))
    s2 = text_sprite('FORECAST', F('black', 132), LIME8)
    k1, k2 = eout(win(t, 0.5, 1.1)), eout(win(t, 0.65, 1.25))
    put(a, s1, W / 2 - (1 - k1) * 300, 1100, k1)
    put(a, s2, W / 2 + (1 - k2) * 300, 1215, k2)
    put(a, text_sprite('HIGHFIELD  ·  TONIGHT', F('bold', 38), (205, 210, 214), False), W / 2, 1330, eout(win(t, 1.0, 1.5)))
    a += sweep[..., None] * 0.22
    return a


def scene_map(t):
    cam = camera(t)
    warm = ease(win(t, T_SUN - 0.4, T_SUN + 1.6)) * 0.55
    a = render_map(cam, warm)
    # low pressure isobars around Dave's during the storm
    lo = ease(win(t, S3 + 0.2, S3 + 1.0)) * (1 - ease(win(t, T_H, T_H + 1.0)))
    if lo > 0:
        isobars(a, cam, DAVE[0], DAVE[1], (260, 420, 600, 800), np.array([0.85, 0.9, 1.0]), 0.55 * lo, 10)
    radar(a, cam, t, ease(win(t, S3 + 0.1, S3 + 1.0)) * (1 - ease(win(t, S4 + 0.8, S4 + 1.8))))
    # high pressure: lime rings sweeping in from the west, centred on the H
    hp = ease(win(t, T_H - 0.2, T_H + 0.6))
    hx = 760 + 360 * ease(win(t, T_H, T_H + 2.6))
    if hp > 0:
        grow = 1 + 0.25 * ease(win(t, T_H, T_H + 2.6))
        isobars(a, cam, hx, 1450, [r * grow for r in (220, 380, 560, 760, 980)], LIME, 0.85 * hp * (1 - 0.7 * win(t, T_SUN, T_SUN + 2)), 30)
    winds(a, cam, t, S3, False, ease(win(t, on('3', 1) - 0.2, on('3', 1) + 0.5)) * (1 - ease(win(t, S4 + 0.2, S4 + 0.8))))
    winds(a, cam, t, S6, True, ease(win(t, S6 + 0.4, S6 + 1.2)) * (1 - ease(win(t, T_PANEL, T_PANEL + 0.5))))

    sprites = []                                                   # (depth, draw fn)
    # storm over Dave's, pushed east and dissolved by the high pressure
    push = ease(win(t, T_H + 0.2, T_SUN + 0.6))
    storm_a = ease(win(t, S2 - 0.2, S2 + 0.8)) * (1 - push)
    for i, (dx, dy, z, spr) in enumerate(((-80, -60, 380, CLOUD_STORM[0]), (110, 10, 420, CLOUD_STORM[1]))):
        X, Y = DAVE[0] + dx + push * 900, DAVE[1] + dy - push * 200
        pr = project(cam, X + 12 * math.sin(t * 0.7 + i), Y, z)
        gr = project(cam, X + 120, Y + 160, 0)
        if pr and storm_a > 0:
            sc = 1150 / pr[2]
            if gr:
                sprites.append((gr[2] + 1e5, lambda a, gr=gr, sc=sc: put(a, SHADOW, gr[0], gr[1], storm_a * 0.8, sc * 1.2)))
            sprites.append((pr[2], lambda a, pr=pr, sc=sc, spr=spr: put(a, spr, pr[0], pr[1], storm_a, sc)))
            if i == 0:
                sprites.append((pr[2] - 1, lambda a, pr=pr, sc=sc: rain(a, pr, sc, t, storm_a)))
    # lightning in the radar scene
    for tl in (S3 + 1.5, S3 + 3.9):
        fl = math.exp(-((t - tl) / 0.06) ** 2) + 0.6 * math.exp(-((t - tl - 0.16) / 0.05) ** 2)
        if fl > 0.02:
            pr = project(cam, DAVE[0] - 40, DAVE[1], 300)
            if pr:
                sprites.append((pr[2] - 2, lambda a, pr=pr, fl=fl, tl=tl: bolt(a, pr, fl, int(tl * 10))))
    # rivals: sunshine
    for j, (name, (X, Y), val) in enumerate(RIVALS):
        sa = ease(win(t, on('2', 3) - 0.1 + j * 0.15, on('2', 3) + 0.5 + j * 0.15))
        pr = project(cam, X, Y - 40, 360)
        gp = project(cam, X, Y, 0)
        if gp:
            pa = ease(win(t, S2 + 0.6 + j * 0.12, S2 + 1.1 + j * 0.12))
            sprites.append((gp[2] - 5, lambda a, gp=gp, name=name, pa=pa: put(a, pin(name), gp[0], gp[1], pa * (1 - win(t, T_PANEL, T_PANEL + 0.4)), 0.78, 'b')))
        if pr and sa > 0:
            sc = 420 / pr[2]
            sprites.append((pr[2], lambda a, pr=pr, sc=sc, sa=sa: draw_sun(a, pr[0], pr[1], sc * (0.5 + 0.5 * back(sa)), t, sa)))
            ox = -170 if name == 'Fade Lab' else 170
            tp = project(cam, X + ox, Y - 40, 360)
            if tp:
                sprites.append((tp[2] - 3, lambda a, tp=tp, sa=sa, val=val, ox=ox: put(a, tile(val, True), tp[0] + (70 if ox > 0 else -70), tp[1], sa, 0.62 * (0.6 + 0.4 * back(sa)))))
    # Dave's pin, his tile, later his sun
    gp = project(cam, DAVE[0], DAVE[1], 0)
    if gp:
        sprites.append((gp[2] - 5, lambda a: put(a, pin('Dave’s Barbers', t > T_SUN), gp[0], gp[1], ease(win(t, S2 + 0.4, S2 + 0.9)), 1.0, 'b')))
    ta = ease(win(t, on('2', 2) - 0.1, on('2', 2) + 0.35))
    tp = project(cam, DAVE[0] + 300, DAVE[1] + 120, 160)
    if tp and ta > 0:
        up = ease(win(t, T_SUN, T_SUN + 1.2))
        val = 2.1 + (4.9 - 2.1) * up
        sprites.append((tp[2] - 6, lambda a: put(a, tile(f'{val:.1f}', up > 0.5), tp[0], tp[1], ta, 0.85 * (0.6 + 0.4 * back(ta)) * (1 + 0.12 * math.sin(math.pi * up)))))
    su = ease(win(t, T_SUN - 0.2, T_SUN + 0.9))
    if su > 0:
        pr = project(cam, DAVE[0] - 60, DAVE[1] - 80, 420)
        if pr:
            sprites.append((pr[2], lambda a: draw_sun(a, pr[0], pr[1], 620 / pr[2] * (0.4 + 0.6 * back(su)), t, su)))
    # the H itself
    if hp > 0:
        pr = project(cam, hx, 1450, 200)
        if pr:
            sprites.append((pr[2], lambda a: h_badge(a, pr, hp * (1 - win(t, T_SUN + 0.2, T_SUN + 1.0)), t)))
    for _, fn in sorted(sprites, key=lambda s: -s[0]):
        fn(a)
    return a


def rain(a, pr, sc, t, al):
    rr = np.random.default_rng(5)
    x0, y0 = pr[0], pr[1] + 60 * sc
    for i in range(60):
        x = x0 + (rr.uniform(-1, 1) * 230) * sc
        ph = rr.uniform(0, 1)
        L = 500 * sc
        y = y0 + ((t * 2.2 + ph) % 1) * L
        cv2.line(a, (int(x), int(y)), (int(x - 8 * sc), int(y + 40 * sc)), (0.62 * al + 0.0, 0.70 * al, 0.82 * al), max(1, int(3 * sc)), cv2.LINE_AA)


def bolt(a, pr, fl, seed):
    rr = np.random.default_rng(seed)
    x, y = pr[0], pr[1] + 60
    pts = [(x, y)]
    for _ in range(9):
        x += rr.uniform(-40, 40)
        y += rr.uniform(40, 70)
        pts.append((x, y))
    lay = np.zeros_like(a)
    cv2.polylines(lay, [np.array(pts, np.int32)], False, (1, 1, 1), 7, cv2.LINE_AA)
    glow = cv2.GaussianBlur(lay, (0, 0), 14)
    a += (lay * np.array([1.0, 1.0, 0.9]) + glow * np.array([0.8, 0.85, 1.0]) * 1.5) * fl
    a += np.array([0.25, 0.27, 0.32], np.float32) * fl * 0.5


_hb = {}


def h_badge(a, pr, al, t):
    if 'h' not in _hb:
        im = Image.new('RGBA', (340, 420), (0, 0, 0, 0))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((30, 40, 310, 320), fill=(0, 0, 0, 160))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        d = ImageDraw.Draw(im)
        d.ellipse((30, 30, 310, 310), fill=LIME8 + (255,))
        d.ellipse((46, 46, 294, 294), outline=INK8 + (255,), width=6)
        d.text((170, 172), 'H', font=F('black', 190), fill=INK8, anchor='mm')
        d.rounded_rectangle((10, 334, 330, 400), radius=33, fill=(16, 18, 21, 240), outline=LIME8 + (255,), width=3)
        d.text((170, 367), 'HULK MARKETING', font=F('black', 30), fill=LIME8, anchor='mm')
        _hb['h'] = to_f(im)
    k = back(win(t, T_H - 0.2, T_H + 0.5))
    put(a, _hb['h'], pr[0], pr[1], al, max(0.05, 0.85 * k * 1600 / pr[2]))


def fog(a, t, k):
    if k <= 0:
        return a
    n1 = fbm(H // 8, W // 8, 40, 201, 4)
    n2 = fbm(H // 8, W // 8, 70, 202, 3)
    M1 = np.float32([[1, 0, (t * 9) % (W // 8)], [0, 1, 0]])
    M2 = np.float32([[1, 0, -(t * 5) % (W // 8)], [0, 1, 0]])
    f = cv2.warpAffine(n1, M1, (W // 8, H // 8), borderMode=cv2.BORDER_WRAP) * 0.6 + \
        cv2.warpAffine(n2, M2, (W // 8, H // 8), borderMode=cv2.BORDER_WRAP) * 0.4
    f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
    m = np.clip(0.55 + f * 1.4, 0, 1) * k
    return a * (1 - m[..., None] * 0.85) + np.array([0.72, 0.75, 0.78], np.float32) * m[..., None] * 0.85


def stinger(a, t):
    p = win(t, T_STING, T_STING + 1.1)
    if p <= 0 or p >= 1:
        return a
    x = (eout(p * 1.6) - ease(max(0, p - 0.55) / 0.45)) * 1.0
    band_y0 = int(H * 0.40)
    band_h = int(260 * math.sin(math.pi * p) + 1)
    lay = a.copy()
    y0 = H // 2 - band_h // 2
    lay[max(0, y0):y0 + band_h] = LIME
    put(lay, text_sprite('FORECAST UPDATE', F('black', 96), INK8, False), W / 2, H / 2, min(1, band_h / 200))
    shift = int((1 - math.sin(math.pi * p)) * 0)
    a = lay
    for k in range(5):
        yy = int((p * 3 + k * 0.21) % 1 * H)
        a[yy:yy + 6] = a[yy:yy + 6] * 0.4 + LIME * 0.6
    return a


def frame(t):
    if t < T_FLY + 0.75:
        a = ident(t)
        if t > T_FLY:
            b = scene_map(t)
            p = ease(win(t, T_FLY, T_FLY + 0.75))
            z = 1 + 0.25 * p
            M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
            a = cv2.warpAffine(a, M, (W, H))
            a = a * (1 - p) + b * p
    elif t < T_END:
        a = scene_map(t)
        a = fog(a, t, ease(win(t, S4 - 0.1, S4 + 1.0)) * (1 - ease(win(t, T_H - 0.6, T_H + 0.4))) * 0.85)
        # amber warning and the slow website
        wk = eout(win(t, S4 + 0.1, S4 + 0.6)) * (1 - ease(win(t, T_STING, T_STING + 0.3)))
        if wk > 0:
            put(a, WARN, W / 2, 330 - (1 - wk) * 300, wk)
            bk = eout(win(t, S4 + 0.5, S4 + 1.0)) * (1 - ease(win(t, T_STING, T_STING + 0.3)))
            put(a, BROWSER, W / 2, 900 + (1 - bk) * 120, bk)
            if bk > 0.3:
                spinner(a, W / 2, 880 + (1 - bk) * 120, t)
                secs = min(9.2, max(0.0, (t - S4 - 0.6) * 3.2))
                put(a, text_sprite(f'{secs:.1f} s', F('black', 64), (226, 70, 56), False), W / 2, 1000 + (1 - bk) * 120, bk)
                put(a, text_sprite('still loading…', F('med', 30), (130, 134, 140), False), W / 2, 1062 + (1 - bk) * 120, bk)
        # fix chips
        if S6 - 0.2 < t < T_PANEL + 0.6:
            for i in range(4):
                tc = on('6', i) - 0.1
                ck = eout(win(t, tc, tc + 0.35)) * (1 - ease(win(t, T_PANEL, T_PANEL + 0.5)))
                if ck > 0:
                    put(a, CHIPS[i], 60 - (1 - ck) * 400, 300 + i * 116, ck, 0.9, 'tl')
        # 7-day outlook
        pk = eout(win(t, T_PANEL, T_PANEL + 0.6))
        if pk > 0:
            a = cv2.GaussianBlur(a, (0, 0), 1 + 9 * pk) * (1 - 0.35 * pk) + a * 0
            py = 760 + (1 - pk) * 900
            put(a, PANEL, W / 2, py, 1.0)
            x0 = W / 2 - 520 + 20 + 70
            for i in range(7):
                ti = on('7', 1) + i * 0.12
                ik = eout(win(t, ti, ti + 0.35))
                x = x0 + i * (1000 - 140) / 6
                if ik > 0:
                    draw_sun(a, x, py - 20, 0.26 * (0.5 + 0.5 * back(ik)), t + i, ik)
                    v = int(BOOK[i] * ease(win(t, ti, ti + 0.8)))
                    put(a, text_sprite(str(v), F('black', 56), LIME8, False), x, py + 120, ik)
        a = stinger(a, t)
        chrome(a, t, eout(win(t, S2 - 0.2, S2 + 0.5)))
        caption(a, t)
    else:
        a = end_card(t, 1.0)
        p = win(t, T_END, T_END + 0.5)
        if p < 1:
            b = scene_map(t)
            chrome(b, t, 1.0)
            a = a * ease(p) + b * (1 - ease(p))
    yy, xx = _gy / H - 0.5, _gx / W - 0.5
    a *= (1 - 0.30 * np.clip(np.hypot(xx, yy * 0.9) * 1.6 - 0.3, 0, 1) ** 1.5)[..., None]
    a = a * min(1.0, t / 0.4) * (1 - win(t, DUR - 0.5, DUR))
    return np.clip(a, 0, 1)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            tt = float(ts)
            img = (frame(tt) * 255).astype(np.uint8)
            p = f'{SCRATCH}/weather_{tt:05.2f}.jpg'
            Image.fromarray(img).save(p, quality=88)
            print(p)
        return
    print('timeline', VS, 'DUR', DUR)
    subprocess.run([sys.executable, os.path.join(HERE, 'audio_weather.py')], check=True)
    wav = f'{WS}/audio/mix.wav'
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for f in range(n):
        p.stdin.write((frame(f / FPS) * 255).astype(np.uint8).tobytes())
        if f % 150 == 0:
            print('frame', f, '/', n, flush=True)
    p.stdin.close()
    p.wait()
    print('wrote', OUT)


if __name__ == '__main__':
    main()
