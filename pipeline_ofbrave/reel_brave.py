"""Organic Fostering reel "One Brave Step" - 1080x1920, 30 fps, 49 s.
Seven stills made by the user in Lovart (workspace_ofbrave/img/s1-s7.jpg). The camera flies into the old family photo
in scene 2 with a 3D move and the photo comes to life as the scene 3 kitchen memory. Voiceover: Kokoro TTS (Apache 2.0), "Emma" (British
female) narrating and "George" (British male) for the man's line. Transitions: rack focus, 3D fly-into-the-photo, film burn,
sun-ray bloom, 3D door swing, focus dissolve, warm bloom to a plum end card with the photo floating as a 3D card.
Live elements: rain running down the car windows, drizzle, dust in the office light, film flicker in the flashback.
python reel_brave.py            -> reel/organic_fostering/one_brave_step/organic_fostering_one_brave_step.mp4
python reel_brave.py still T..  -> frames to the scratch folder"""
import os, sys, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
WS = f'{ROOT}/workspace_ofbrave'
OUT = f'{ROOT}/reel/organic_fostering/one_brave_step/organic_fostering_one_brave_step.mp4'
FONT = f'{ROOT}/workspace_sol/fonts/Nunito-{{}}.ttf'
LOGO = f'{ROOT}/workspace_three/web/logo.png'
SCRATCH = '/tmp/claude-0/s/635449166205/scratchpad'
W, H, FPS, DUR = 1080, 1920, 30, 49.0

PLUM, MAG, ORANGE, GREEN, PEACH, BLUSH = (91, 23, 79), (183, 0, 110), (255, 100, 17), (97, 168, 10), (255, 212, 186), (246, 234, 243)
PLUMf = np.array(PLUM, np.float32) / 255

# ------------------------------------------------------------------ timeline (seconds)
S1_0, S1_1 = 0.0, 5.6          # in the car
T1 = 5.3                       # rack focus centre
S2_0, S2_1 = 5.0, 12.0         # the photograph; fly-in 10.6 -> 12.0
FLY0, FLY1 = 10.6, 12.2
S3_1 = 15.9                    # flashback ends (film burn 15.4 -> 16.0)
BURN0, BURN1 = 15.35, 16.05
S4_0, S4_1 = 15.7, 21.8        # sun breaks through
BLOOM0, BLOOM1 = 21.2, 22.0
S5_0, S5_1 = 21.6, 26.0        # one brave step
DOOR0, DOOR1 = 25.3, 26.5      # door swings open
S6_0, S6_1 = 25.3, 32.2        # the conversation
DIS0, DIS1 = 31.7, 32.6        # focus dissolve
S7_0, S7_1 = 31.7, 41.3        # the warm moment
END = 40.8                     # bloom into end card

# voiceover clips (file, reel time) and their captions: list of pages, each page a list of (offset, text)
VO = [
    ('01', 0.8, 1480, [[(0.0, 'He sat outside the fostering office,'), (2.15, 'wondering if he was ready.')]]),
    ('02', 5.7, 1480, [[(0.0, 'In his hands was an old photograph'), (2.4, 'of the family who had once')],
                       [(3.55, 'welcomed him into their home.')]]),
    ('03', 12.7, 1500, [[(0.0, 'He had grown up in care.')]]),
    ('04', 16.2, 1480, [[(0.0, 'Now, he wondered whether he could'), (1.6, 'offer another child the same')],
                        [(2.9, 'sense of safety and belonging.')]]),
    ('05', 22.5, 1480, [[(0.0, 'One brave step.')]]),
    ('06', 26.3, 1090, [[(0.05, '“Someone was there for me'), (1.65, 'when I needed them.')],
                        [(3.2, 'I’d love to be that person'), (5.0, 'for someone else.”')]]),
    ('07', 32.6, 1090, [[(0.0, 'You don’t need to have all the answers'), (1.75, 'to start your fostering journey.')]]),
    ('08', 36.3, 1090, [[(0.0, 'At Organic Fostering, we’re here'), (1.9, 'to listen, guide and support you.')]]),
    ('09', 41.9, None, []),
    ('10', 44.9, None, []),
]
PEACH_LINES = {'One brave step.', 'He had grown up in care.'}


VO_DIR = f'{WS}/vo_kokoro'


def vo_len(n):
    from scipy.io import wavfile
    sr, d = wavfile.read(f'{VO_DIR}/{n}.wav')
    return len(d) / sr


# ------------------------------------------------------------------ helpers
def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def eout(x, k=3):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** k


def win(t, a, b):
    return float(np.clip((t - a) / (b - a), 0, 1))


_fc = {}


def F(w, s):
    if (w, s) not in _fc:
        _fc[(w, s)] = ImageFont.truetype(FONT.format(w), s)
    return _fc[(w, s)]


def load(name):
    im = cv2.cvtColor(cv2.imread(f'{WS}/img/{name}.jpg'), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    return im


PL = {k: load(k) for k in ('s1', 's2', 's3', 's4', 's5', 's6', 's7')}
SH, SW = PL['s1'].shape[:2]                  # 1672 x 941
BASE = W / SW                                 # cover scale (1.1477)


def cam_matrix(z, fx, fy, rot=0.0, dx=0.0, dy=0.0):
    """3x3: source px -> screen px. z=1 fills the frame; (fx, fy) focus in 0..1 of the source"""
    s = BASE * z
    cw, ch = W / s, H / s
    cx = np.clip(fx * SW, cw / 2, SW - cw / 2)
    cy = np.clip(fy * SH, ch / 2, SH - ch / 2)
    c, si = np.cos(rot), np.sin(rot)
    A = np.array([[s * c, -s * si, 0], [s * si, s * c, 0], [0, 0, 1]], np.float64)
    T0 = np.array([[1, 0, -cx], [0, 1, -cy], [0, 0, 1]], np.float64)
    T1 = np.array([[1, 0, W / 2 + dx], [0, 1, H / 2 + dy], [0, 0, 1]], np.float64)
    return T1 @ A @ T0


def warp(img, M, border=cv2.BORDER_REFLECT):
    return cv2.warpPerspective(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=border)


def camera(key, z, fx, fy, rot=0.0):
    return warp(PL[key], cam_matrix(z, fx, fy, rot))


def blur(a, r):
    if r < 0.3:
        return a
    return cv2.GaussianBlur(a, (0, 0), r)


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.30 * np.clip(np.hypot((_xx - W / 2) / W, (_yy - H / 2) / H) * 1.7 - 0.25, 0, 1) ** 1.5)[..., None]
GRAIN = [np.random.default_rng(k).normal(0, 0.014, (H // 2, W // 2)).astype(np.float32) for k in range(8)]


def finish(a, f, grain=1.0):
    a = a * VIG
    g = cv2.resize(GRAIN[f % 8], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.clip(a + g * grain, 0, 1)


def screen(a, b):
    return 1 - (1 - a) * (1 - b)


# ------------------------------------------------------------------ rain running down glass
class Rain:
    def __init__(self, seed, n, region):
        r = np.random.default_rng(seed)
        self.region = region           # screen-space polygon
        self.d = [dict(x=r.uniform(0, W), y0=r.uniform(-H, H), v=r.uniform(40, 160), r=r.uniform(3, 7),
                       wob=r.uniform(0, 6.3), start=r.uniform(0, 4)) for _ in range(n)]
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.array(region, np.int32)], 255)
        self.mask = cv2.GaussianBlur(m, (0, 0), 6).astype(np.float32)[..., None] / 255

    def apply(self, a, t, strength=1.0):
        if strength <= 0.01:
            return a
        hi = np.zeros((H, W), np.float32)
        lo = np.zeros((H, W), np.float32)
        for d in self.d:
            tt = t - d['start']
            if tt < 0:
                continue
            y = (d['y0'] + tt * d['v']) % (H + 200) - 100
            x = d['x'] + 6 * np.sin(tt * 1.3 + d['wob'])
            r = d['r']
            # trail
            cv2.line(hi, (int(x), int(y - r * 9)), (int(x), int(y)), 0.18, max(1, int(r * 0.45)), cv2.LINE_AA)
            # drop: dark rim, bright highlight
            cv2.ellipse(lo, (int(x), int(y)), (int(r), int(r * 1.25)), 0, 0, 360, 0.35, -1, cv2.LINE_AA)
            cv2.circle(hi, (int(x - r * 0.35), int(y - r * 0.45)), max(1, int(r * 0.4)), 0.9, -1, cv2.LINE_AA)
        hi = cv2.GaussianBlur(hi, (0, 0), 0.8)[..., None]
        lo = cv2.GaussianBlur(lo, (0, 0), 1.2)[..., None]
        k = self.mask * strength
        a = a * (1 - lo * 0.5 * k)
        return a + hi * 0.55 * k


S = BASE
RAIN1 = Rain(1, 26, [(0, 0), (int(330 * S), 0), (int(540 * S), int(360 * S)), (int(540 * S), int(930 * S)),
                     (int(170 * S), int(930 * S)), (0, int(760 * S))])
RAIN2 = Rain(2, 22, [(0, 0), (W, 0), (W, int(290 * S)), (0, int(290 * S))])
RAIN4 = Rain(4, 14, [(0, 0), (int(270 * S), 0), (int(270 * S), int(900 * S)), (0, int(900 * S))])


def drizzle(a, t, strength):
    """light drizzle streaks falling in the street"""
    if strength <= 0.01:
        return a
    r = np.random.default_rng(int(t * 30))
    lay = np.zeros((H, W), np.float32)
    for _ in range(70):
        x, y = r.uniform(0, W), r.uniform(0, H)
        L = r.uniform(18, 40)
        cv2.line(lay, (int(x), int(y)), (int(x - 4), int(y + L)), r.uniform(0.15, 0.35), 1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 0.7)[..., None]
    return screen(a, lay * strength * np.array([0.85, 0.9, 1.0], np.float32))


# ------------------------------------------------------------------ dust in the light
_dr = np.random.default_rng(7)
DUST = [(_dr.uniform(400, W), _dr.uniform(150, 1300), _dr.uniform(1.5, 4.5), _dr.uniform(0, 6.3), _dr.uniform(0.3, 1))
        for _ in range(60)]


def dust(a, t, strength):
    if strength <= 0.01:
        return a
    lay = np.zeros((H, W), np.float32)
    for (x, y, r, ph, b) in DUST:
        xx = x + 30 * np.sin(t * 0.25 + ph) - 8 * t
        yy = y + 20 * np.cos(t * 0.31 + ph * 1.3) - 5 * t
        cv2.circle(lay, (int(xx % W), int(yy % H)), int(r), b * (0.6 + 0.4 * np.sin(t * 2 + ph)), -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.6)[..., None]
    return screen(a, lay * strength * 0.45 * np.array([1.0, 0.92, 0.78], np.float32))


# ------------------------------------------------------------------ the old photograph (scene 2 -> flashback)
Q_FULL = np.float32([(74, 452), (840, 398), (872, 998), (108, 1043)])
# upper 78% of the photo: the family, without the thumbs at the bottom corners
Q_TOP = np.float32([Q_FULL[0], Q_FULL[1], Q_FULL[1] + 0.78 * (Q_FULL[2] - Q_FULL[1]), Q_FULL[0] + 0.78 * (Q_FULL[3] - Q_FULL[0])])
PW, PH = 1080, 650
PHOTO_RECT = np.float32([(0, (H - PH) / 2), (W, (H - PH) / 2), (W, (H + PH) / 2), (0, (H + PH) / 2)])
FLAT = cv2.warpPerspective(PL['s2'], cv2.getPerspectiveTransform(Q_TOP, np.float32([(0, 0), (PW, 0), (PW, PH), (0, PH)])),
                           (PW, PH), flags=cv2.INTER_CUBIC)


def sepia(a, k):
    lum = (a * np.array([0.30, 0.59, 0.11], np.float32)).sum(2, keepdims=True)
    sep = lum * np.array([1.07, 0.92, 0.70], np.float32) + np.array([0.04, 0.02, 0.0], np.float32)
    return a * (1 - k) + sep * k


def s2_frame(t):
    p = win(t, S2_0, FLY0)
    M0 = cam_matrix(1.0 + 0.08 * ease(p), 0.5, 0.45)
    if t < FLY0:
        a = warp(PL['s2'], M0)
        return RAIN2.apply(a, t, 1.0)
    # fly into the photograph: move the photo's corners from where they are to the full-width rectangle
    q = win(t, FLY0, FLY1)
    e = ease(q)
    start = cv2.perspectiveTransform(Q_TOP[None], M0)[0]
    tilt = np.sin(np.pi * e) * 0.12                    # a little 3D swing on the way
    end = PHOTO_RECT.copy()
    end[:, 0] += np.array([-1, 1, 1, -1]) * 0 + tilt * np.array([40, -40, 40, -40])
    cur = start * (1 - e) + end * e
    Hm = cv2.getPerspectiveTransform(Q_TOP, cur.astype(np.float32))
    a = warp(PL['s2'], Hm)
    # darken everything outside the photo as we go in
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [cur.astype(np.int32)], 255)
    m = cv2.GaussianBlur(m, (0, 0), 8).astype(np.float32)[..., None] / 255
    out = 1 - 0.9 * e
    a = a * (m + (1 - m) * out)
    a = blur(a, 0) if e < 0.5 else a
    return sepia(a, 0.6 * e)


def film_treat(a, f, top=0, bot=H, leak_x=0.0):
    """vintage film: flicker, dust, the odd scratch, a warm light leak"""
    r = np.random.default_rng(1000 + f)
    a = a * (1 + r.normal(0, 0.03))
    lay = np.zeros((H, W), np.float32)
    for _ in range(r.integers(4, 12)):
        cv2.circle(lay, (int(r.uniform(0, W)), int(r.uniform(top, bot))), int(r.uniform(1, 3)), r.uniform(0.3, 0.8), -1)
    if r.random() < 0.3:
        x = int(r.uniform(100, W - 100))
        cv2.line(lay, (x, int(top)), (x + int(r.uniform(-10, 10)), int(bot)), 0.22, 1)
    lay = cv2.GaussianBlur(lay, (0, 0), 0.8)[..., None]
    a = screen(a, lay * 0.55)
    g = np.exp(-(((_xx - (150 + 700 * leak_x)) / 520) ** 2 + ((_yy - 700) / 650) ** 2))[..., None]
    return screen(a, g * np.array([1.0, 0.55, 0.2], np.float32) * 0.2)


def photo_push(t, f, z):
    """the flat old photo filling the width, gently pushing in"""
    fx, fy = 0.43, 0.42
    s = z
    cx = np.clip(fx * PW, PW / (2 * s), PW - PW / (2 * s))
    cy = np.clip(fy * PH, PH / (2 * s), PH - PH / (2 * s))
    M = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
    a = cv2.warpAffine(FLAT, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    top, bot = (H - PH * s) / 2, (H + PH * s) / 2
    m = np.clip(np.minimum(_yy - top, bot - _yy) / 60, 0, 1)[..., None]
    return sepia(a * m, 0.6)


COME_ALIVE = 0.8      # seconds for the photo to dissolve into the memory


def s3_frame(t, f):
    """flashback: the photo comes to life as the kitchen memory, filmed on warm vintage stock"""
    p = win(t, FLY1, S3_1)
    weave = np.random.default_rng(f).normal(0, 1.2, 2)
    mem = warp(PL['s3'], cam_matrix(1.14 - 0.10 * ease(p), 0.45, 0.48, dx=weave[0], dy=weave[1]))
    mem = sepia(mem, 0.28)
    q = ease(win(t, FLY1 - 0.05, FLY1 + COME_ALIVE))
    if q < 1:
        ph = photo_push(t, f, 1.0 + 0.25 * q)
        glow = np.sin(np.pi * q) ** 1.5 * 0.62
        mem = ph * (1 - q) + mem * q
        mem = screen(mem, glow * np.array([1.0, 0.85, 0.65], np.float32) * np.ones((1, 1, 3), np.float32))
    return np.clip(film_treat(mem, f, leak_x=p), 0, 1)


def film_burn(a, b, p, f):
    """flashback -> present: a hot burn blooms from the corner, flashes white, then reveals b"""
    r = np.random.default_rng(77)
    n = cv2.resize(r.random((24, 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    d = np.hypot((_xx - W * 0.9) / W, (_yy - H * 0.1) / H) + 0.25 * n
    edge = 1.6 * eout(p, 2) - 0.1
    m = np.clip((edge - d) / 0.12, 0, 1)[..., None]
    hot = np.exp(-((d - edge) / 0.08) ** 2)[..., None] * np.array([1.0, 0.6, 0.2], np.float32) * (1 - p)
    out = a * (1 - m) + b * m
    out = screen(out, hot)
    white = np.sin(np.pi * np.clip((p - 0.25) / 0.6, 0, 1)) * 0.75
    return out * (1 - white) + white * np.array([1.0, 0.92, 0.82], np.float32)


# ------------------------------------------------------------------ scene 4: the sun breaks through
def sun_rays(t, k):
    ang = np.arctan2(_yy - (-200), _xx - (-150))
    rays = 0.5 + 0.5 * np.cos(ang * 26 + 0.15 * t) * np.cos(ang * 11 - 0.1 * t)
    fall = np.exp(-np.hypot(_xx + 150, _yy + 200) / 1500)
    g = (rays ** 3 * fall)[..., None]
    glow = np.exp(-(((_xx - 80) / 500) ** 2 + ((_yy - 200) / 700) ** 2))[..., None]
    return (g * 0.5 + glow * 0.5) * k * np.array([1.0, 0.8, 0.5], np.float32)


def s4_frame(t):
    p = win(t, S4_0, S4_1)
    a = camera('s4', 1.0 + 0.07 * ease(p), 0.52, 0.42)
    a = RAIN4.apply(a, t, 1.0 - 0.8 * p)
    sun = ease(win(t, S4_0 + 0.8, S4_1))
    a = screen(a, sun_rays(t, 0.55 * sun))
    a = a * (1 + 0.08 * sun * np.array([1.0, 0.9, 0.7], np.float32))
    return np.clip(a, 0, 1)


# ------------------------------------------------------------------ scene 5: one brave step
def s5_frame(t):
    p = win(t, S5_0, S5_1 + 0.6)
    a = camera('s5', 1.04 + 0.08 * ease(p), 0.45 + 0.12 * ease(p), 0.5)
    return drizzle(a, t, 0.35)


def door_swing(a, b, p):
    """a swings open like a door (hinge on the right), revealing b with warm light spilling out"""
    th = eout(p, 2) * np.radians(96)
    f = 1500.0
    hx = W                                   # hinge x
    corners3 = np.array([[0 - hx, -H / 2, 0], [0, -H / 2, 0], [0, H / 2, 0], [0 - hx, H / 2, 0]], np.float64)
    c, s = np.cos(th), np.sin(th)
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    pts = corners3 @ R.T
    proj = np.array([[hx + x * f / (f - z), H / 2 + y * f / (f - z)] for x, y, z in pts], np.float32)
    src = np.float32([(0, 0), (W, 0), (W, H), (0, H)])
    Hm = cv2.getPerspectiveTransform(src, proj)
    door = cv2.warpPerspective(a, Hm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    m = cv2.warpPerspective(np.ones((H, W), np.float32), Hm, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    door = door * (1 - 0.55 * s)             # the door darkens as it turns
    light = np.exp(-((_xx - proj[0, 0]) / 380) ** 2)[..., None] * np.array([1.0, 0.85, 0.6], np.float32) * 0.45 * np.sin(np.pi * p)
    behind = screen(b, light * (1 - m))
    return behind * (1 - m) + door * m


# ------------------------------------------------------------------ scenes 6 and 7
def s6_frame(t):
    p = win(t, S6_0, S6_1)
    a = camera('s6', 1.02 + 0.07 * ease(p), 0.42, 0.40)
    return dust(a, t, 1.0)


def s7_frame(t):
    p = win(t, S7_0, S7_1)
    a = camera('s7', 1.03 + 0.09 * ease(p), 0.5, 0.48)
    return dust(a, t, 1.0)


# ------------------------------------------------------------------ captions and chrome
def logo_img(width, white=True):
    lg = Image.open(LOGO).convert('RGBA')
    lg = lg.resize((width, int(lg.height * width / lg.width)), Image.LANCZOS)
    if white:
        w = Image.new('RGBA', lg.size, (255, 255, 255, 255))
        w.putalpha(lg.split()[3])
        return w
    return lg


LOGO_SMALL = logo_img(200)


def over(base, ov):
    o = np.asarray(ov, np.float32) / 255
    al = o[..., 3:4]
    return base * (1 - al) + o[..., :3] * al


_LEN = {}


def caption_layer(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for n, at, yc, pages in VO:
        if not pages:
            continue
        if n not in _LEN:
            _LEN[n] = vo_len(n)
        dur = _LEN[n]
        if not (at - 0.2 <= t <= at + dur + 0.9):
            continue
        # which page is on screen
        starts = [pg[0][0] for pg in pages]
        k = max(i for i, s in enumerate(starts) if t >= at + s - 0.05) if t >= at + starts[0] - 0.05 else -1
        if k < 0:
            continue
        page = pages[k]
        page_end = at + (starts[k + 1] - 0.05 if k + 1 < len(pages) else dur + 0.5)
        out_a = 1 - ease((t - page_end) / 0.35)
        shown = [(txt, eout((t - (at + off)) / 0.35) * out_a) for off, txt in page if t >= at + off]
        if not shown:
            continue
        big = shown[0][0] in PEACH_LINES
        f = F(900 if big else 800, 64 if big else 54)
        lh = 74 if big else 70
        total = lh * len(page)
        y0 = yc - total / 2
        d = ImageDraw.Draw(lay)
        mw = max(f.getlength(s) for s, _ in shown)
        amax = max(al for _, al in shown)
        band = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(band).rounded_rectangle([W / 2 - mw / 2 - 40, y0 - 24, W / 2 + mw / 2 + 40, y0 + lh * len(shown) + 12],
                                               radius=34, fill=PLUM + (int(165 * amax),))
        lay.alpha_composite(band.filter(ImageFilter.GaussianBlur(1)))
        for i, (txt, al) in enumerate(shown):
            y = y0 + i * lh + (1 - al) * 14
            col = PEACH if big or n == '06' else (255, 255, 255)
            d.text((W / 2, y), txt, font=f, fill=col + (int(255 * al),), anchor='ma')
    return lay


def chrome_layer(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if t < END:
        a = ease(t / 0.8) * (1 - ease((t - END + 0.6) / 0.6))
        if FLY1 - 0.4 < t < S3_1 + 0.2:            # step back during the flashback
            a *= 0.35
        lg = LOGO_SMALL.copy()
        lg.putalpha(lg.split()[3].point(lambda v: int(v * 0.92 * a)))
        lay.alpha_composite(lg, (56, 70))
    if 0.4 < t < 4.4:
        d = ImageDraw.Draw(lay)
        al = ease((t - 0.4) / 0.5) * (1 - ease((t - 3.8) / 0.6))
        f = F(800, 25)
        lab = 'A STORY ABOUT ONE BRAVE STEP'
        tw = f.getlength(lab)
        d.rounded_rectangle([W - 60 - tw - 44, 78, W - 60, 128], radius=25, fill=PLUM + (int(205 * al),))
        d.text((W - 60 - tw / 2 - 22, 103), lab, font=f, fill=PEACH + (int(255 * al),), anchor='mm')
    if FLY1 + 0.6 < t < S3_1:                      # flashback year stamp, like a camcorder date
        d = ImageDraw.Draw(lay)
        al = ease((t - FLY1 - 0.6) / 0.5) * (1 - ease((t - S3_1 + 0.5) / 0.4))
        d.text((W - 70, 1300), '1979', font=F(800, 40), fill=(255, 190, 120, int(210 * al)), anchor='ra')
    return lay


# ------------------------------------------------------------------ end card
END_BG = None
CARD = None


def end_background():
    global END_BG
    if END_BG is None:
        base = camera('s7', 1.1, 0.5, 0.48)
        b = cv2.GaussianBlur(base, (0, 0), 22)
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        k = 0.82 + 0.12 * yy
        END_BG = b * (1 - k) + PLUMf * k
    return END_BG


def make_card():
    """the old photo as a printed card: aged cream border, slightly rounded"""
    cw, ch = 560, 400
    pad = 26
    im = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, cw - 1, ch - 1], radius=10, fill=(238, 226, 200, 255))
    ph = Image.fromarray((np.clip(sepia(FLAT, 0.35), 0, 1) * 255).astype(np.uint8)).resize((cw - 2 * pad, ch - 2 * pad - 16), Image.LANCZOS)
    im.paste(ph, (pad, pad))
    a = np.asarray(im).astype(np.float32)
    a[..., :3] += np.random.default_rng(5).normal(0, 4, a.shape[:2])[..., None] * (a[..., 3:4] > 0)
    return np.clip(a, 0, 255) / 255


def card_3d(t):
    """floating 3D photo card: gentle rotation about the vertical and horizontal axes, with a soft shadow"""
    global CARD
    if CARD is None:
        CARD = make_card()
    ch, cw = CARD.shape[:2]
    s = t - END
    ry = np.radians(14 * np.sin(s * 0.7) - 6)
    rx = np.radians(6 * np.sin(s * 0.5 + 1))
    rz = np.radians(-4 + 2 * np.sin(s * 0.4))
    f = 1600.0
    cx, cy = W / 2, 470 - 14 * np.sin(s * 0.9)
    sc = 1.0 + 0.04 * eout((s - 0.2) / 1.0)
    pts = np.array([[-cw / 2, -ch / 2, 0], [cw / 2, -ch / 2, 0], [cw / 2, ch / 2, 0], [-cw / 2, ch / 2, 0]], np.float64) * sc
    Ry = np.array([[np.cos(ry), 0, np.sin(ry)], [0, 1, 0], [-np.sin(ry), 0, np.cos(ry)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(rx), -np.sin(rx)], [0, np.sin(rx), np.cos(rx)]])
    Rz = np.array([[np.cos(rz), -np.sin(rz), 0], [np.sin(rz), np.cos(rz), 0], [0, 0, 1]])
    p3 = pts @ (Rz @ Rx @ Ry).T
    proj = np.float32([[cx + x * f / (f + z), cy + y * f / (f + z)] for x, y, z in p3])
    Hm = cv2.getPerspectiveTransform(np.float32([(0, 0), (cw, 0), (cw, ch), (0, ch)]), proj)
    rgba = cv2.warpPerspective(CARD, Hm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    shade = 1 - 0.18 * np.sin(ry + 0.1)
    sh = cv2.warpPerspective(CARD[..., 3], Hm @ np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]]), (W, H))
    sh = cv2.GaussianBlur(np.roll(np.roll(sh, 26, 0), 18, 1), (0, 0), 18)
    return rgba[..., :3] * shade, rgba[..., 3:4], sh[..., None]


def end_layer(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    s = t - END

    def a(t0, d0=0.5):
        return eout((s - t0) / d0)

    al = a(0.9)
    lg = logo_img(300)
    lg.putalpha(lg.split()[3].point(lambda v: int(v * al)))
    lay.alpha_composite(lg, (int(W / 2 - 150), int(760 - 20 * (1 - al))))
    f1 = F(900, 70)
    for k, (txt, col, t0) in enumerate((('Your first step is', (255, 255, 255), 1.1), ('simply a conversation.', PEACH, 1.35))):
        al = a(t0)
        d.text((W / 2, 1010 + k * 88 + 22 * (1 - al)), txt, font=f1, fill=col + (int(255 * al),), anchor='ma')
    al = a(4.1, 0.45)
    sc = 0.9 + 0.1 * eout((s - 4.1) / 0.45)
    fb = F(900, int(46 * sc))
    label = 'Start your enquiry'
    tw = fb.getlength(label)
    w, h = tw + 64 + 46, 104 * sc
    x0, y0 = W / 2 - w / 2, 1250
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=h / 2, fill=ORANGE + (int(255 * al),))
    d.text((x0 + 40, y0 + h / 2), label, font=fb, fill=(255, 255, 255, int(255 * al)), anchor='lm')
    ax, ay = x0 + 40 + tw + 22, y0 + h / 2
    col = (255, 255, 255, int(255 * al))
    d.line([(ax, ay), (ax + 26, ay)], fill=col, width=6)
    d.line([(ax + 14, ay - 12), (ax + 26, ay), (ax + 14, ay + 12)], fill=col, width=6, joint='curve')
    al = a(5.2)
    d.text((W / 2, 1398), 'It carries no obligation.', font=F(700, 36), fill=(255, 255, 255, int(235 * al)), anchor='ma')
    d.text((W / 2, 1450), 'organicfostering.co.uk', font=F(800, 38), fill=PEACH + (int(255 * al),), anchor='ma')
    al = a(5.8)
    d.text((W / 2, 1560), 'NURTURE  ·  DEVELOP  ·  GROW', font=F(800, 26), fill=BLUSH + (int(210 * al),), anchor='ma')
    return lay


def end_frame(t):
    s = t - END
    base = end_background().copy()
    rgb, al, sh = card_3d(t)
    k = eout((s - 0.2) / 0.8)
    base = base * (1 - sh * 0.5 * k)
    base = base * (1 - al * k) + rgb * al * k
    # a soft warm glow behind the card
    g = np.exp(-(((_xx - W / 2) / 520) ** 2 + ((_yy - 470) / 360) ** 2))[..., None]
    base = screen(base, g * np.array([1.0, 0.7, 0.75], np.float32) * 0.12 * k)
    return base


# ------------------------------------------------------------------ frame
def frame(t, f):
    if t < S2_0:
        a = camera('s1', 1.0 + 0.07 * ease(t / S1_1), 0.62, 0.45)
        a = RAIN1.apply(a, t)
    elif t < T1 + 0.35 and t < S1_1:                       # rack focus s1 -> s2
        p = win(t, S2_0, T1 + 0.35)
        a1 = RAIN1.apply(camera('s1', 1.0 + 0.07 * ease(t / S1_1), 0.62, 0.45), t)
        a2 = s2_frame(t)
        a = blur(a1, 14 * ease(p)) * (1 - ease(p)) + blur(a2, 14 * (1 - ease(p))) * ease(p)
    elif t < FLY1:
        a = s2_frame(t)
    elif t < BURN0:
        a = s3_frame(t, f)
    elif t < BURN1:
        a = film_burn(s3_frame(t, f), s4_frame(t), win(t, BURN0, BURN1), f)
    elif t < BLOOM0:
        a = s4_frame(t)
    elif t < BLOOM1:                                       # sun bloom -> s5
        p = win(t, BLOOM0, BLOOM1)
        flash = np.sin(np.pi * p)
        a = s4_frame(t) * (1 - ease(p)) + s5_frame(t) * ease(p)
        a = screen(a, flash * 0.75 * np.array([1.0, 0.88, 0.68], np.float32) * np.ones((1, 1, 3), np.float32))
    elif t < DOOR0:
        a = s5_frame(t)
    elif t < DOOR1:
        a = door_swing(s5_frame(t), s6_frame(t), win(t, DOOR0, DOOR1))
    elif t < DIS0:
        a = s6_frame(t)
    elif t < DIS1:                                         # focus dissolve s6 -> s7
        p = ease(win(t, DIS0, DIS1))
        bl = 10 * np.sin(np.pi * p)
        a = blur(s6_frame(t), bl) * (1 - p) + blur(s7_frame(t), bl) * p
    elif t < END:
        a = s7_frame(t)
    elif t < END + 0.9:                                    # warm bloom -> end card
        p = win(t, END, END + 0.9)
        a = s7_frame(t) * (1 - ease(p)) + end_frame(t) * ease(p)
        a = screen(a, np.sin(np.pi * p) * 0.55 * np.array([1.0, 0.82, 0.78], np.float32) * np.ones((1, 1, 3), np.float32))
    else:
        a = end_frame(t)
    a = finish(a, f, grain=1.3 if FLY1 < t < BURN1 else 1.0)
    a = over(a, chrome_layer(t))
    a = over(a, caption_layer(t))
    if t >= END:
        a = over(a, end_layer(t))
    a = a * min(1.0, t / 0.6) * (1 - win(t, DUR - 0.5, DUR))
    return np.clip(a, 0, 1)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            t = float(ts)
            img = (frame(t, int(t * FPS)) * 255).astype(np.uint8)
            p = f'{SCRATCH}/brave_{t:05.2f}.jpg'
            Image.fromarray(img).save(p, quality=88)
            print(p)
        return
    subprocess.run([sys.executable, os.path.join(HERE, 'audio_brave.py')], check=True)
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
