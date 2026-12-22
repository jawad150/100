"""Hulk Marketing reel "The Website Escape Room" - 1080x1920, 30 fps, fully animated in code (no photos, no credits).
The customer is a glowing tap cursor moving through one-point-perspective escape rooms while a red countdown runs:
a neon title, a giant door with a loading wheel (9.2 s), a huge web page scrolling to a tiny phone number found with
a magnifier, a corridor of vague menu doors (Services, More, Other, Info) that open onto brick, the clock hitting zero
with a "BOOKED WITH A COMPETITOR" stamp, then Hulk's lime light: the walls open onto a clean page, fix chips appear,
one tap on "Book now" and "Booked". End card with the free audit.
Voice: Kokoro (vo_escape.py). Sound: audio_escape.py.
python reel_escape.py            -> reel/hulk_marketing/website_escape_room/hulk_marketing_website_escape_room.mp4
python reel_escape.py still T..  -> frames to the scratch folder"""
import os, sys, math, json, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
WS = f'{ROOT}/workspace_hulkescape'
OUT = f'{ROOT}/reel/hulk_marketing/website_escape_room/hulk_marketing_website_escape_room.mp4'
FONTDIR = f'{ROOT}/workspace_sol/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
SCRATCH = '/tmp/claude-0/s/635449166205/scratchpad'
W, H, FPS = 1080, 1920, 30
INK8, LIME8, RED8 = (16, 18, 21), (157, 239, 105), (235, 58, 52)
INK = np.array(INK8, np.float32) / 255
LIME = np.array(LIME8, np.float32) / 255
RED = np.array(RED8, np.float32) / 255

INFO = json.load(open(f'{WS}/vo/info.json'))
VD, PH = INFO['dur'], INFO['phrases']
GAP = {'1': 0.9, '2': 0.5, '3': 0.45, '4': 0.4, '5': 0.5, '6': 0.7, '7': 0.5}
VS = {}
_t = 0.0
for k in '1234567':
    _t += GAP[k]
    VS[k] = round(_t, 2)
    _t += VD[k]
DUR = round(_t + 1.3, 2)


def on(k, i):
    return VS[k] + PH[k][i][0]


TB, TC, TD, TE, TF, TG = VS['2'] - 0.3, VS['3'] - 0.3, VS['4'] - 0.3, VS['5'] - 0.3, VS['6'] - 0.25, VS['7'] - 0.3
STARTS = [0.0, TB, TC, TD, TE, TF, TG]
CLOCK0, CLOCK1 = 0.9, VS['5']
CAPS = {'1': ['Welcome to the hardest escape room', 'in town: *a small business website.*'],
        '2': ['First, the door takes', '*nine seconds* to open.'],
        '3': ['The phone number?', '*Hidden at the very bottom.*'],
        '4': ['And the menu', '*leads nowhere.*'],
        '5': ['Time’s up.', '*She booked somewhere else.*'],
        '6': ['Hulk Marketing turns escape rooms', 'into *open doors.*'],
        '7': None}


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
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium'}
    if (w, s) not in _fc:
        _fc[(w, s)] = ImageFont.truetype(f'{FONTDIR}/Poppins-{names[w]}.ttf', int(s))
    return _fc[(w, s)]


def to_f(im):
    return np.asarray(im).astype(np.float32) / 255


def put(dst, spr, x, y, alpha=1.0, scale=1.0):
    a = spr
    if abs(scale - 1) > 1e-3:
        if scale < 0.02:
            return
        a = cv2.resize(spr, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    h, w = a.shape[:2]
    x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0, dx1, dy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if dx1 <= dx0 or dy1 <= dy0 or alpha <= 0.003:
        return
    src = a[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0]
    al = src[..., 3:4] * alpha
    reg = dst[dy0:dy1, dx0:dx1]
    reg *= 1 - al
    reg += src[..., :3] * al


_tc = {}


def text(txt, font, fill=(255, 255, 255), glow=None, pad=30):
    key = (txt, font.path, font.size, fill, glow)
    if key in _tc:
        return _tc[key]
    bb = font.getbbox(txt)
    w, h = bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if glow:
        g = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((pad - bb[0], pad - bb[1]), txt, font=font, fill=glow + (255,))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(5)))
    else:
        g = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((pad - bb[0], pad - bb[1] + 4), txt, font=font, fill=(0, 0, 0, 200))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), txt, font=font, fill=fill + (255,))
    _tc[key] = to_f(im)
    return _tc[key]


def emoji(ch, size):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new('RGBA', (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4, 0), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((int(size * im.width / im.height), int(size)), Image.LANCZOS)


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)


def noise(h, w, cell, seed):
    r = np.random.default_rng(seed)
    a = r.random((h // cell + 2, w // cell + 2)).astype(np.float32)
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC) - 0.5


# ------------------------------------------------------------------ rooms
BACK = (300, 560, 780, 1240)        # back wall rectangle (x0, y0, x1, y1)


def room(palette='dark'):
    x0, y0, x1, y1 = BACK
    a = np.zeros((H, W, 3), np.float32)
    if palette == 'dark':
        wall, side, floor_, ceil = (0.10, 0.12, 0.13), (0.07, 0.085, 0.095), (0.10, 0.08, 0.07), (0.05, 0.06, 0.065)
    else:
        wall, side, floor_, ceil = (0.95, 0.96, 0.95), (0.86, 0.89, 0.87), (0.80, 0.82, 0.80), (0.92, 0.94, 0.93)
    polys = [([(0, 0), (W, 0), (x1, y0), (x0, y0)], ceil), ([(0, H), (W, H), (x1, y1), (x0, y1)], floor_),
             ([(0, 0), (x0, y0), (x0, y1), (0, H)], side), ([(W, 0), (x1, y0), (x1, y1), (W, H)], side),
             ([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], wall)]
    for pts, col in polys:
        cv2.fillPoly(a, [np.array(pts, np.int32)], col, cv2.LINE_AA)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for k in range(-8, 9):                                   # floor boards towards the vanishing point
        xb = cx + k * 170
        cv2.line(a, (int(xb), H), (int(cx + (xb - cx) * (x1 - x0) / W * 1.0), y1), tuple(c * 0.75 for c in floor_), 3, cv2.LINE_AA)
    for z in np.linspace(0, 1, 9)[1:-1]:
        yv = y1 + (H - y1) * (z ** 1.6)
        cv2.line(a, (0, int(yv)), (W, int(yv)), tuple(c * 0.85 for c in floor_), 2, cv2.LINE_AA)
    tex = noise(H, W, 6, 3) * 0.05 + noise(H, W, 60, 4) * 0.08
    a *= (1 + tex)[..., None]
    d = np.hypot((_xx - cx) / W, (_yy - cy) / H)
    a *= (1.1 - 0.9 * np.clip(d * 1.4, 0, 1))[..., None]
    return np.clip(a, 0, 1)


ROOM_DARK = room('dark')
ROOM_BRIGHT = room('bright')


def tint(a, col, k, cx=0.5, cy=0.1, r=0.8):
    g = np.exp(-(((_xx / W - cx) / r) ** 2 + ((_yy / H - cy) / r) ** 2))[..., None]
    return a + g * np.array(col, np.float32) * k


def haze(a, t, k=0.12):
    n = noise(H // 8, W // 8, 30, 9)
    M = np.float32([[1, 0, (t * 6) % (W // 8)], [0, 1, 0]])
    n = cv2.warpAffine(n, M, (W // 8, H // 8), borderMode=cv2.BORDER_WRAP)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
    return a + np.clip(n + 0.3, 0, 1)[..., None] * k * np.array([0.6, 0.7, 0.75], np.float32)


def clock_val(t):
    if t >= TF:
        return 5
    return int(max(0, 60 * (1 - (t - CLOCK0) / (CLOCK1 - CLOCK0)))) if t > CLOCK0 else 60


def wall_clock(a, t, x, y, scale=1.0, col=RED8):
    v = clock_val(t)
    w_, h_ = int(380 * scale), int(150 * scale)
    cv2.rectangle(a, (int(x - w_ / 2), int(y - h_ / 2)), (int(x + w_ / 2), int(y + h_ / 2)), (0.02, 0.02, 0.025), -1)
    cv2.rectangle(a, (int(x - w_ / 2), int(y - h_ / 2)), (int(x + w_ / 2), int(y + h_ / 2)), (0.2, 0.2, 0.22), 3)
    put(a, text(f'00:{v:02d}', F('bold', int(108 * scale)), col, col), x, y + 4 * scale)


def neon(a, t, k):
    fl = 1.0 if t > 0.9 else (0.25 if (int(t * 22) % 3 == 0) else 1.0)
    put(a, text('THE WEBSITE', F('black', 92), (255, 236, 236), (255, 60, 60)), W / 2, 360, k * fl)
    put(a, text('ESCAPE ROOM', F('black', 120), (230, 255, 220), LIME8), W / 2, 470, k * fl)


# ------------------------------------------------------------------ the cursor
HAND = to_f(emoji('👆', 170))


def cursor(a, x, y, tap=0.0):
    s = 1 - 0.14 * math.sin(math.pi * np.clip(tap, 0, 1))
    if 0 < tap < 1:
        r = int(40 + 140 * tap)
        lay = np.zeros_like(a)
        cv2.circle(lay, (int(x - 10), int(y - 70)), r, (1, 1, 1), 6, cv2.LINE_AA)
        a += lay * LIME * (1 - tap)
    glow = np.zeros((H, W), np.float32)
    cv2.circle(glow, (int(x), int(y)), 90, 1.0, -1)
    glow = cv2.GaussianBlur(glow, (0, 0), 40)[..., None]
    a += glow * LIME * 0.25
    put(a, HAND, x, y, 1.0, s)


def taps(t, times, dur=0.35):
    for tt in times:
        if tt <= t < tt + dur:
            return (t - tt) / dur
    return 0.0


# ------------------------------------------------------------------ scenes
def sA(t):
    a = ROOM_DARK.copy()
    a = tint(a, (0.5, 0.05, 0.05), 0.25 * (0.6 + 0.4 * math.sin(t * 3)))
    a = tint(a, (0.0, 0.25, 0.3), 0.15, 0.2, 0.9)
    k = eout(win(t, 0.1, 0.8))
    neon(a, t, k)
    wall_clock(a, t, W / 2, 760)
    x0, y0, x1, y1 = BACK
    cv2.rectangle(a, (x0 + 140, y1 - 330), (x1 - 140, y1), (0.16, 0.17, 0.18), -1)          # the door far away
    cv2.rectangle(a, (x0 + 140, y1 - 330), (x1 - 140, y1), (0.3, 0.3, 0.32), 4)
    p = ease(win(t, VS['1'] + 0.5, TB))
    cursor(a, W / 2 - 40 + 30 * math.sin(t * 2), 1500 - 140 * p)
    return haze(a, t)


def big_door(a, t, shake):
    x0, y0, x1, y1 = 170 + shake, 520, 910 + shake, 1640
    cv2.rectangle(a, (x0 - 30, y0 - 30), (x1 + 30, y1), (0.08, 0.08, 0.09), -1)
    door = np.zeros((y1 - y0, x1 - x0, 3), np.float32) + np.array([0.24, 0.26, 0.28])
    door *= (1 + noise(y1 - y0, x1 - x0, 4, 21) * 0.08)[..., None]
    door *= np.linspace(1.15, 0.8, x1 - x0)[None, :, None]
    for (px0, py0, px1, py1) in ((40, 40, 700, 300), (40, 760, 700, 1080)):
        cv2.rectangle(door, (px0, py0), (px1, py1), (0.17, 0.18, 0.2), 6)
    for (rx, ry) in ((30, 30), (710, 30), (30, 1090), (710, 1090)):
        cv2.circle(door, (rx, ry), 10, (0.45, 0.46, 0.5), -1)
    a[y0:y1, x0:x1] = door
    cx, cy = (x0 + x1) / 2, 1040
    cv2.circle(a, (int(cx), cy), 230, (0.02, 0.03, 0.04), -1)
    cv2.circle(a, (int(cx), cy), 230, (0.4, 0.42, 0.46), 8, cv2.LINE_AA)
    return cx, cy


def sB(t):
    a = ROOM_DARK.copy()
    sh = 0
    tp = [on('2', 0) + 0.3 + i * 0.55 for i in range(4)]
    for tt in tp:
        if tt <= t < tt + 0.25:
            sh = int(10 * math.sin((t - tt) * 60))
    cx, cy = big_door(a, t, sh)
    secs = min(9.2, max(0.0, (t - TB - 0.2) * 3.4))
    for k in range(12):
        ang = math.radians(k * 30 + int(t * 14) * 30)
        g = 0.2 + 0.8 * (k / 11)
        cv2.line(a, (int(cx + 70 * math.cos(ang)), int(cy - 40 + 70 * math.sin(ang))),
                 (int(cx + 120 * math.cos(ang)), int(cy - 40 + 120 * math.sin(ang))), (g, g, g), 14, cv2.LINE_AA)
    put(a, text(f'{secs:.1f} s', F('black', 76), RED8, RED8), cx, cy + 120)
    put(a, text('LOADING…', F('bold', 34), (200, 205, 210)), cx, cy + 190)
    a = tint(a, (0.45, 0.04, 0.04), 0.22, 0.5, 0.05)
    wall_clock(a, t, W / 2, 330, 0.8)
    cursor(a, cx + 210, cy + 330, taps(t, tp))
    return haze(a, t, 0.08)


def page_image():
    w, h = 900, 5200
    im = Image.new('RGB', (w, h), (244, 245, 247))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 140), fill=(40, 44, 52))
    d.text((40, 70), 'YOUR BUSINESS', font=F('black', 46), fill=(255, 255, 255), anchor='lm')
    for i in range(3):
        d.rounded_rectangle((560 + i * 105, 55, 640 + i * 105, 85), radius=12, fill=(90, 96, 108))
    d.rectangle((0, 140, w, 700), fill=(190, 196, 204))
    d.line((0, 140, w, 700), fill=(170, 176, 184), width=6)
    d.line((0, 700, w, 140), fill=(170, 176, 184), width=6)
    r = np.random.default_rng(5)
    y = 760
    while y < h - 420:
        if r.random() < 0.25:
            d.rectangle((40, y, w - 40, y + 300), fill=(205, 210, 216))
            y += 340
        else:
            for k in range(int(r.integers(3, 7))):
                d.rounded_rectangle((40, y, 40 + int(r.uniform(0.55, 1) * (w - 80)), y + 22), radius=11, fill=(204, 208, 214))
                y += 40
            y += 50
    d.rectangle((0, h - 360, w, h), fill=(40, 44, 52))
    for k in range(4):
        d.rounded_rectangle((40, h - 320 + k * 50, 40 + int(r.uniform(200, 500)), h - 300 + k * 50), radius=10, fill=(80, 86, 96))
    d.text((40, h - 60), 'Call us: 07700 900 456', font=F('med', 18), fill=(150, 156, 166), anchor='lm')
    return to_f(im.convert('RGBA'))


PAGE = page_image()


def sC(t):
    a = ROOM_DARK.copy() * 0.6
    ph, pw = PAGE.shape[:2]
    p = ease(win(t, on('3', 0) + 0.1, on('3', 1) + 0.1))
    scroll = p * (ph - 1320)
    vel = 1500 * math.sin(math.pi * p) * 0.03
    VH = 1320
    view = PAGE[int(scroll):int(scroll) + VH, :, :3].copy()
    if view.shape[0] < VH:
        view = np.pad(view, ((0, VH - view.shape[0]), (0, 0), (0, 0)))
    if vel > 1:
        view = cv2.blur(view, (1, int(vel) * 2 + 1))
    x0, y0 = 90, 240
    cv2.rectangle(a, (x0 - 16, y0 - 16), (x0 + pw + 16, y0 + 1320 + 16), (0.05, 0.05, 0.06), -1)
    a[y0:y0 + 1320, x0:x0 + pw] = view
    bar = y0 + int(p * 1200)
    cv2.rectangle(a, (x0 + pw + 4, y0), (x0 + pw + 12, y0 + 1320), (0.15, 0.15, 0.17), -1)
    cv2.rectangle(a, (x0 + pw + 4, bar), (x0 + pw + 12, bar + 120), (0.6, 0.6, 0.65), -1)
    m = ease(win(t, on('3', 1) + 0.25, on('3', 1) + 0.75))                       # the magnifier finds the number
    if m > 0:
        lx, ly, R = 330, y0 + 1320 - 60, int(200 * m)
        src = a[ly - 40:ly + 40, 30:430].copy()
        big = cv2.resize(src, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
        mask = np.zeros((H, W), np.float32)
        cv2.circle(mask, (lx, ly - 260), R, 1.0, -1)
        lay = a.copy()
        bh, bw = big.shape[:2]
        yy0, xx0 = ly - 260 - bh // 2, lx - bw // 2
        lay[max(0, yy0):yy0 + bh, max(0, xx0):xx0 + bw] = big[max(0, -yy0):, max(0, -xx0):][:min(bh, H - max(0, yy0)), :min(bw, W - max(0, xx0))]
        a = a * (1 - mask[..., None]) + lay * mask[..., None]
        cv2.circle(a, (lx, ly - 260), R, (0.75, 0.62, 0.3), 14, cv2.LINE_AA)
        cv2.line(a, (int(lx + R * 0.7), int(ly - 260 + R * 0.7)), (int(lx + R * 1.3), int(ly - 260 + R * 1.3)), (0.35, 0.22, 0.12), 26, cv2.LINE_AA)
        put(a, text('Found it… at the very bottom', F('black', 44), RED8, (60, 0, 0)), W / 2, ly - 520, m)
    wall_clock(a, t, W / 2, 140, 0.6)
    cursor(a, 860, 1000 - 400 * p)
    return a


def corridor_quad(side, z0, z1, f=420, cx=W / 2, cy=860, X=1.25, ytop=-0.55, ybot=1.0, cam=0.0):
    s = -1 if side == 'L' else 1
    pts = []
    for (z, y) in ((z0, ytop), (z1, ytop), (z1, ybot), (z0, ybot)):
        zz = max(0.3, z - cam)
        pts.append((cx + f * s * X / zz, cy + f * y / zz))
    return np.float32(pts)


def label_sprite(txt):
    im = Image.new('RGBA', (400, 700), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 400, 700), fill=(62, 50, 44, 255))
    d.rectangle((26, 26, 374, 674), outline=(40, 32, 28, 255), width=10)
    d.rounded_rectangle((40, 110, 360, 220), radius=12, fill=(214, 178, 100, 255))
    d.text((200, 165), txt, font=F('black', 58), fill=(40, 30, 20), anchor='mm')
    d.ellipse((320, 380, 350, 410), fill=(196, 160, 90, 255))
    return np.asarray(im).astype(np.float32) / 255


DOOR_LABELS = ['Services', 'More', 'Other', 'Info', 'Misc', 'Stuff', 'Extras', 'Page 2']
DOOR_SPR = [label_sprite(l) for l in DOOR_LABELS]


def brick():
    im = Image.new('RGBA', (400, 700), (120, 50, 40, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, 700, 50):
        off = 0 if (y // 50) % 2 else 50
        for x in range(-off, 400, 100):
            d.rectangle((x + 4, y + 4, x + 96, y + 46), fill=(150, 64, 48, 255))
    d.text((200, 350), '?', font=F('black', 220), fill=(255, 255, 255, 230), anchor='mm')
    return np.asarray(im).astype(np.float32) / 255


BRICK = brick()


def sD(t):
    a = np.zeros((H, W, 3), np.float32) + np.array([0.04, 0.05, 0.07])
    cam = 0.8 * ease(win(t, TD, TE))
    f, cx, cy = 420, W / 2, 860
    far = 9.0
    pts = lambda X, Y, Z: (cx + f * X / max(0.3, Z - cam), cy + f * Y / max(0.3, Z - cam))
    for (poly, col) in (([pts(-1.25, -0.9, 0.5), pts(-1.25, -0.9, far), pts(-1.25, 1.0, far), pts(-1.25, 1.0, 0.5)], (0.07, 0.08, 0.11)),
                        ([pts(1.25, -0.9, 0.5), pts(1.25, -0.9, far), pts(1.25, 1.0, far), pts(1.25, 1.0, 0.5)], (0.07, 0.08, 0.11)),
                        ([pts(-1.25, 1.0, 0.5), pts(1.25, 1.0, 0.5), pts(1.25, 1.0, far), pts(-1.25, 1.0, far)], (0.06, 0.05, 0.05)),
                        ([pts(-1.25, -0.9, 0.5), pts(1.25, -0.9, 0.5), pts(1.25, -0.9, far), pts(-1.25, -0.9, far)], (0.03, 0.035, 0.05))):
        cv2.fillPoly(a, [np.array(poly, np.int32)], col, cv2.LINE_AA)
    opened = ease(win(t, on('4', 0) + 0.9, on('4', 0) + 1.3))
    order = []
    for i in range(4):
        z0 = 1.4 + i * 1.6
        order.append(('L', z0, i * 2))
        order.append(('R', z0 + 0.8, i * 2 + 1))
    for side, z0, idx in sorted(order, key=lambda o: -o[1]):
        q = corridor_quad(side, z0, z0 + 0.9, f, cx, cy, cam=cam)
        spr = DOOR_SPR[idx % len(DOOR_SPR)]
        if idx == 1 and opened > 0:
            spr = spr * (1 - opened) + BRICK * opened
        src = np.float32([(0, 0), (400, 0), (400, 700), (0, 700)]) if side == 'L' else np.float32([(400, 0), (0, 0), (0, 700), (400, 700)])
        M = cv2.getPerspectiveTransform(src, q)
        warped = cv2.warpPerspective(spr, M, (W, H), flags=cv2.INTER_LINEAR)
        al = warped[..., 3:4]
        a = a * (1 - al) + warped[..., :3] * al
    fog = np.exp(-((_yy - cy) / 260) ** 2 - ((_xx - cx) / 300) ** 2)[..., None]
    a = a + fog * np.array([0.08, 0.12, 0.2], np.float32)
    q = corridor_quad('R', 2.2, 3.1, f, cx, cy, cam=cam)
    tx, ty = q[:, 0].mean() - 40, q[:, 1].mean() + 120
    cursor(a, tx, ty, taps(t, [on('4', 0) + 0.7]))
    wall_clock(a, t, W / 2, 230, 0.7)
    return haze(a, t, 0.06)


def stamp_sprite():
    w, h = 900, 300
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w - 10, h - 10), radius=26, outline=RED8 + (255,), width=16)
    d.text((w / 2, 110), 'BOOKED WITH A', font=F('black', 64), fill=RED8 + (255,), anchor='mm')
    d.text((w / 2, 200), 'COMPETITOR', font=F('black', 96), fill=RED8 + (255,), anchor='mm')
    a = np.asarray(im).astype(np.float32) / 255
    a[..., 3] *= np.clip(0.8 + noise(h, w, 2, 77) * 1.4, 0, 1)
    M = cv2.getRotationMatrix2D((w / 2, h / 2), 8, 1.0)
    return cv2.warpAffine(a, M, (w, h))


STAMP = stamp_sprite()


def sE(t):
    a = ROOM_DARK.copy()
    fl = 0.5 + 0.5 * math.sin(t * 14)
    a = a * (0.7 + 0.3 * fl) + RED * 0.35 * fl
    beam = (math.sin(t * 5) * 0.5 + 0.5)
    a = tint(a, (0.9, 0.1, 0.1), 0.35 * beam, 0.5 + 0.4 * math.sin(t * 5), 0.05, 0.4)
    wall_clock(a, t, W / 2, 760, 1.3)
    ts = on('5', 1) - 0.1
    k = win(t, ts, ts + 0.25)
    if k > 0:
        put(a, STAMP, W / 2, 1180, min(1, k * 3), 1.6 - 0.6 * eout(k))
    cursor(a, W / 2 + 180, 1560 + 20 * math.sin(t * 2))
    return a


def chip(label):
    f = F('bold', 44)
    tw = int(f.getlength(label))
    w, h = tw + 150, 100
    im = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((15, 22, w + 15, h + 22), radius=50, fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((15, 15, w + 15, h + 15), radius=50, fill=(255, 255, 255, 255))
    d.ellipse((30, 29, 102, 101), fill=LIME8)
    d.line((48, 66, 62, 82, 86, 50), fill=INK8, width=9, joint='curve')
    d.text((124, 15 + h / 2), label, font=f, fill=INK8, anchor='lm')
    return to_f(im)


CHIPS = [chip('Loads in 1.8 seconds'), chip('Clear, simple menu'), chip('Number at the top')]


def site_card():
    w, h = 900, 760
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 34, w + 20, h + 34), radius=34, fill=(0, 0, 0, 80))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), radius=34, fill=(255, 255, 255, 255))
    d.rounded_rectangle((20, 20, w + 20, 150), radius=34, fill=INK8 + (255,))
    d.rectangle((20, 110, w + 20, 150), fill=INK8 + (255,))
    d.text((60, 85), 'YOUR BUSINESS', font=F('black', 44), fill=(255, 255, 255), anchor='lm')
    d.text((w - 20, 85), '07700 900 456', font=F('bold', 36), fill=LIME8, anchor='rm')
    for i, lab in enumerate(('Services', 'Prices', 'Reviews', 'Contact')):
        d.text((60 + i * 210, 205), lab, font=F('bold', 34), fill=(60, 64, 70), anchor='lm')
    d.rectangle((40, 250, w, 520), fill=(232, 245, 224))
    d.text((80, 330), 'Booked in one tap.', font=F('black', 56), fill=INK8, anchor='lm')
    d.text((80, 410), 'Pick a time that suits you.', font=F('sb', 34), fill=(80, 84, 90), anchor='lm')
    for i, slot in enumerate(('Today 10:30', 'Today 14:00', 'Tomorrow 09:00')):
        x = 40 + i * 290
        d.rounded_rectangle((x, 570, x + 270, 680), radius=22, outline=(120, 200, 80), width=5,
                            fill=(232, 245, 224) if i == 0 else (255, 255, 255))
        d.text((x + 135, 625), slot, font=F('bold', 28), fill=INK8, anchor='mm')
    return to_f(im)


SITE = site_card()


def book_btn(pressed=False, lab='Book now'):
    f = F('black', 70)
    tw = int(f.getlength(lab))
    w, h = tw + 220, 150
    im = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
    g = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle((30, 30, w + 30, h + 30), radius=75, fill=LIME8 + (200,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, w + 30, h + 30), radius=75, fill=LIME8 if not pressed else (120, 200, 80))
    d.text((90, 30 + h / 2), lab, font=f, fill=INK8, anchor='lm')
    ax, ay = 90 + tw + 40, 30 + h / 2
    d.line((ax, ay, ax + 52, ay), fill=INK8, width=12)
    d.line((ax + 30, ay - 24, ax + 52, ay, ax + 30, ay + 24), fill=INK8, width=12, joint='curve')
    return to_f(im)


BTN, BTN_P, BTN_DONE = book_btn(), book_btn(True), book_btn(False, 'Booked')


def sF(t):
    a = ROOM_BRIGHT.copy()
    a = tint(a, LIME * 0.6, 0.25, 0.5, 0.3, 0.9)
    open_ = ease(win(t, TF + 0.3, TF + 1.4))                               # the back wall opens to the whole frame
    x0, y0, x1, y1 = BACK
    bx0, by0 = x0 * (1 - open_), y0 * (1 - open_)
    bx1, by1 = x1 + (W - x1) * open_, y1 + (H - y1) * open_
    panel = np.ones((H, W, 3), np.float32) * np.array([0.96, 0.98, 0.95])
    m = np.zeros((H, W), np.float32)
    cv2.rectangle(m, (int(bx0), int(by0)), (int(bx1), int(by1)), 1.0, -1)
    a = a * (1 - m[..., None]) + panel * m[..., None]
    k = eout(win(t, TF + 1.0, TF + 1.6))
    put(a, SITE, W / 2, 600 + (1 - k) * 80, k)
    for i in range(3):
        ti = on('6', 1 + i) - 0.15
        ck = eout(win(t, ti, ti + 0.4))
        put(a, CHIPS[i], W / 2, 1080 + i * 120 + (1 - ck) * 40, ck)
    tb = on('6', 3) + 0.9
    bk = eout(win(t, tb - 0.7, tb - 0.3))
    pressed = tb <= t < tb + 0.25
    pulse = 1 + 0.05 * math.sin(t * 8) * (t < tb)
    if t < tb + 0.25:
        put(a, BTN_P if pressed else BTN, W / 2, 1490, bk, pulse * (0.96 if pressed else 1))
    else:
        put(a, BTN_DONE, W / 2, 1490, 1.0, 0.9 + 0.1 * back(win(t, tb + 0.25, tb + 0.6)))
    if t > tb:
        rr = np.random.default_rng(3)
        for _ in range(60):
            ang, sp = rr.uniform(0, 2 * math.pi), rr.uniform(300, 900)
            dt = t - tb
            px = W / 2 + math.cos(ang) * sp * dt
            py = 1490 + math.sin(ang) * sp * dt + 900 * dt * dt
            col = LIME if rr.random() < 0.5 else (np.array([0.06, 0.07, 0.08]) if rr.random() < 0.5 else np.array([1, 1, 1]))
            if dt < 1.6:
                cv2.rectangle(a, (int(px), int(py)), (int(px + 14), int(py + 22)), tuple(float(c) for c in col), -1)
    wall_clock(a, t, W / 2, 150, 0.6, LIME8)
    cx = W / 2 + 60
    cy = 1500 + 140 * (1 - ease(win(t, tb - 0.9, tb - 0.15)))
    if t > TF + 1.2:
        cursor(a, cx, cy + 40, taps(t, [tb]))
    sweep = win(t, TF - 0.05, TF + 0.6)
    if 0 < sweep < 1:
        band = np.exp(-(((_xx / W) - (-0.3 + 1.6 * sweep)) / 0.12) ** 2)[..., None]
        a = a + band * LIME * 0.9
    return np.clip(a, 0, 1)


LG = Image.open(LOGO).convert('RGBA')


def logo(w):
    return to_f(LG.resize((int(w), int(LG.height * w / LG.width)), Image.LANCZOS))


LOGO_S, LOGO_L = logo(220), logo(460)


def badge():
    lg = Image.fromarray((LOGO_S * 255).astype(np.uint8), 'RGBA')
    im = Image.new('RGBA', (lg.width + 48, lg.height + 30), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=16, fill=INK8 + (235,))
    im.alpha_composite(lg, (24, 15))
    return to_f(im)


BADGE = badge()


def sG(t):
    a = np.ones((H, W, 3), np.float32) * INK
    a += np.exp(-(((_xx / W - 0.5) / 0.6) ** 2 + ((_yy / H - 0.4) / 0.3) ** 2))[..., None] * LIME * 0.14
    k1, k2, k3, k4 = (eout(win(t, TG + d_, TG + d_ + 0.6)) for d_ in (0.1, 0.35, 0.8, 1.2))
    put(a, LOGO_L, W / 2, 330, k1)
    put(a, text('Is your website', F('black', 88)), W / 2, 760 + (1 - k2) * 30, k2)
    put(a, text('an escape room?', F('black', 88), LIME8), W / 2, 870 + (1 - k2) * 30, k2)
    put(a, text('Get your free audit', F('xb', 56), INK8, None, 0) if False else BTN * 0, W / 2, 0, 0)
    f = F('xb', 54)
    lab = 'Get your free audit'
    tw = int(f.getlength(lab))
    bw, bh = tw + 180, 128
    im = Image.new('RGBA', (bw + 40, bh + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, bw + 20, bh + 20), radius=64, fill=LIME8)
    d.text((76, 20 + bh / 2), lab, font=f, fill=INK8, anchor='lm')
    ax, ay = 76 + tw + 32, 20 + bh / 2
    d.line((ax, ay, ax + 46, ay), fill=INK8, width=10)
    d.line((ax + 26, ay - 21, ax + 46, ay, ax + 26, ay + 21), fill=INK8, width=10, joint='curve')
    put(a, to_f(im), W / 2, 1100, k3, 0.9 + 0.1 * back(win(t, TG + 0.8, TG + 1.4)))
    put(a, text('hulkmarketing.co.uk/audit/', F('bold', 48)), W / 2, 1270, k4)
    return a


# ------------------------------------------------------------------ chrome, captions, transitions
_capc = {}


def caption(a, t):
    for k, lines in CAPS.items():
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
                im = Image.new('RGBA', (int(wsum) + 60, 96), (0, 0, 0, 0))
                sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
                x = 30
                for p in parts:
                    ImageDraw.Draw(sh).text((x, 50), p, font=f, fill=(0, 0, 0, 240), anchor='lm')
                    x += f.getlength(p)
                im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
                d = ImageDraw.Draw(im)
                x = 30
                for i, p in enumerate(parts):
                    d.text((x, 46), p, font=f, fill=(LIME8 if i % 2 else (255, 255, 255)) + (255,), anchor='lm')
                    x += f.getlength(p)
                ims.append(to_f(im))
            _capc[k] = ims
        if t >= TF:
            pan = np.zeros((H, W), np.float32)
            cv2.rectangle(pan, (60, 1650), (W - 60, 1840), 1.0, -1)
            pan = cv2.GaussianBlur(pan, (0, 0), 30)[..., None] * 0.55 * al
            a *= 1 - pan
            a += pan * INK
        for i, im in enumerate(_capc[k]):
            put(a, im, W / 2, 1700 + i * 78 + (1 - eout(win(t, t0, t0 + 0.35))) * 26, al)


def hud(a, t):
    if t >= TG:
        return
    put(a, BADGE, 175, 92, 1.0)


SCENES = [sA, sB, sC, sD, sE, sF, sG]


def door_wipe(a, b, p):
    """the next room swings in like a door from the right"""
    x = int(W * (1 - ease(p)))
    out = a.copy()
    out[:, x:] = b[:, x:]
    edge = np.exp(-((_xx - x) / 18) ** 2)[..., None]
    out = out * (1 - 0.7 * edge) + edge * 0.0
    shade = (np.clip((x - _xx) / 300, 0, 1) * (_xx < x))[..., None]
    out = out * (1 - 0.35 * shade * math.sin(math.pi * p))
    return out


def frame(t):
    i = max(k for k, s in enumerate(STARTS) if t >= s)
    a = SCENES[i](t)
    if i + 1 < len(STARTS):
        c = STARTS[i + 1]
        if c - 0.35 < t < c and i + 1 not in (5,):
            b = SCENES[i + 1](t)
            a = door_wipe(a, b, (t - (c - 0.35)) / 0.35)
    if i == 6 and t < TG + 0.4:
        b = sF(t)
        a = a * ease(win(t, TG, TG + 0.4)) + b * (1 - ease(win(t, TG, TG + 0.4)))
    hud(a, t)
    caption(a, t)
    rr = np.hypot(_xx / W - 0.5, (_yy / H - 0.5) * 0.9)
    a = a * (1 - 0.3 * np.clip(rr * 1.6 - 0.35, 0, 1) ** 1.5)[..., None]
    a = a * min(1.0, t / 0.4) * (1 - win(t, DUR - 0.5, DUR))
    return np.clip(a, 0, 1)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            tt = float(ts)
            p = f'{SCRATCH}/escape_{tt:05.2f}.jpg'
            Image.fromarray((frame(tt) * 255).astype(np.uint8)).save(p, quality=88)
            print(p)
        return
    print('timeline', VS, 'DUR', DUR)
    subprocess.run([sys.executable, os.path.join(HERE, 'audio_escape.py')], check=True)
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
