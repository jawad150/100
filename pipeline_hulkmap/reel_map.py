"""Hulk Marketing reel "Is your business on the map?" - 1080x1920, 30 fps, about 36 s.
New look for this reel (the reference gave only the app-metaphor idea): a dark Hulk-black world lit with Hulk green,
a Blender 3D night city with glossy 3D pins and 3D stars, dark glass cards, big kinetic Poppins Black captions with a
lime "HULK box" highlight. Timed to the ElevenLabs voiceover's word timings (workspace_hulkmap/tts/take_words.json).
python reel_map.py f0 f1   -> workspace_hulkmap/frames/00000.png ..
python reel_map.py still t -> one frame at time t (for checks)"""
import os, sys, json, math, functools, importlib.util
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('ct', os.path.join(ROOT, 'pipeline_trends', 'carousel_trends.py'))
CT = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CT)
for nm, fn in (('pb', 'Poppins-Black'), ('px', 'Poppins-ExtraBold'), ('pbo', 'Poppins-Bold'), ('psb', 'Poppins-SemiBold'),
               ('pm', 'Poppins-Medium'), ('pr', 'Poppins-Regular')):
    CT.FONTS[nm] = f'{ROOT}/workspace_sol/fonts/{fn}.ttf'
text, paste, rrect, hx = CT.text, CT.paste, CT.rrect, CT.hx
S = f'{ROOT}/workspace_hulkmap'
W, H, FPS = 1080, 1920, 30
INK, INK2, GREEN, LIME, OFF, SLATE, GREYC = hx('#101215'), hx('#1A1E23'), hx('#60D417'), hx('#9DEF69'), hx('#F3F5F0'), hx('#8E949A'), hx('#3A3F45')
WHITE = hx('#FFFFFF')

# ------------------------------------------------------------------ timing
WORDS = json.load(open(f'{S}/tts/take_words.json'))
LEAD = 0.35


def norm(w):
    return ''.join(ch for ch in w.lower() if ch.isalnum())


def WT(word, k=0, end=False):
    hits = [x for x in WORDS if norm(x[0]) == norm(word)]
    return hits[k][2 if end else 1] + LEAD


DUR = WORDS[-1][2] + LEAD + 2.6
NF = int(DUR * FPS)


def clamp(x):
    return max(0.0, min(1.0, x))


def e_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def e_in(x):
    x = clamp(x)
    return x ** 3


def e_inout(x):
    x = clamp(x)
    return 3 * x * x - 2 * x ** 3


def e_back(x, k=1.8):
    x = clamp(x)
    return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


def prog(t, t0, d):
    return clamp((t - t0) / d)


# ------------------------------------------------------------------ sprite helpers
def put(c, spr, x, y, a=1.0, s=1.0, r=0.0, anchor='c'):
    if a <= 0.003 or spr is None:
        return c
    if s != 1.0 and s > 0.01:
        spr = CT.scale_spr(spr, s)
    if r:
        spr = CT.rot(spr, r)
    h, w = spr.shape[:2]
    if anchor == 'c':
        x, y = x - w / 2, y - h / 2
    elif anchor == 'b':
        x, y = x - w / 2, y - h
    elif anchor == 'l':
        y = y - h / 2
    return paste(c, spr, x, y, a)


def load(p):
    return np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255


@functools.lru_cache(None)
def city_img():
    a = np.asarray(Image.open(f'{S}/assets/city.png').convert('RGB'), np.float32) / 255
    h = a.shape[0]
    g = np.clip(1 - np.arange(h, dtype=np.float32) / (h * 0.30), 0, 1)[:, None, None]      # fade the horizon to ink
    a = a * (1 - g * 0.95) + INK * g * 0.95
    return a


PTS = json.load(open(f'{S}/assets/city_points.json'))


def city_view(cx, cy, s, blur=0.0, dark=0.0, desat_left=0.0):
    """Camera on the city: (cx, cy) in city pixels at the screen centre, s = screen px per city px."""
    img = city_img()
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    v = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(float(x) for x in INK))
    if blur > 0.3:
        v = cv2.GaussianBlur(v, (0, 0), blur)
    if desat_left > 0:
        g = v.mean(2, keepdims=True)
        xx = np.arange(W, dtype=np.float32)[None, :, None]
        m = np.clip((W / 2 + 20 - xx) / 40, 0, 1) * desat_left
        v = v * (1 - m) + (g * 0.55) * m
    if dark:
        v = v * (1 - dark) + INK * dark
    return v, M


SCRIM = (np.clip(1 - np.arange(H, dtype=np.float32) / 1000, 0, 1) ** 0.8 * 0.82)[:, None, None]


def scrim(c, k=1.0):
    c[:] = c * (1 - SCRIM * k) + INK * SCRIM * k


def to_screen(M, p):
    return M[0, 0] * p[0] + M[0, 2], M[1, 1] * p[1] + M[1, 2]


@functools.lru_cache(None)
def pin(kind, height):
    a = load(f'{S}/assets/pin_{kind}.png')
    ys, xs = np.where(a[..., 3] > 0.05)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    sc = height / a.shape[0]
    return cv2.resize(a, (max(1, int(a.shape[1] * sc)), height), interpolation=cv2.INTER_AREA)


def shadow(spr, blur=18, op=0.5):
    sh, p = CT.shadow_of(spr, blur=blur, op=op)
    return sh, p


@functools.lru_cache(None)
def photo(name, w, h, r=24, fx=0.5, fy=0.5, crop=None):
    im = Image.open(f'{S}/img/{name}.png').convert('RGB')
    if crop:
        im = im.crop(crop)
    iw, ih = im.size
    sc = max(w / iw, h / ih)
    rw, rh = int(iw * sc + 0.5), int(ih * sc + 0.5)
    im = im.resize((rw, rh), Image.LANCZOS)
    x0 = int(np.clip(fx * rw - w / 2, 0, rw - w))
    y0 = int(np.clip(fy * rh - h / 2, 0, rh - h))
    a = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)), np.float32) / 255
    return np.dstack([a, rrect(w, h, r, WHITE)[..., 3]])


def star_shape(size, fill, col, outline=None):
    m = np.zeros((size, size), np.float32)
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = size * (0.48 if i % 2 == 0 else 0.2)
        pts.append([size / 2 + rr * math.cos(ang), size / 2 + rr * math.sin(ang)])
    pts = np.array(pts, np.int32)
    if fill:
        cv2.fillPoly(m, [pts], 1, cv2.LINE_AA)
    else:
        cv2.polylines(m, [pts], True, 1, 3, cv2.LINE_AA)
    return np.dstack([np.ones((size, size, 3), np.float32) * col, m])


def stars_row(n_fill, size, col, dim):
    out = np.zeros((size, size * 5 + 8 * 4, 4), np.float32)
    for i in range(5):
        paste(out, star_shape(size, True, col if i < n_fill else dim), i * (size + 8), 0)
    return out


@functools.lru_cache(None)
def star_frame(i):
    a = load(f'{S}/assets/star_spin/{i % 24:04d}.png')
    return a


# ------------------------------------------------------------------ captions (kinetic, Poppins Black caps, HULK box)
def word_spr(t, style, size):
    if style == 'w':
        return text(t, 'pb', size, tuple(WHITE), -0.01)
    col = INK if style == 'g' else OFF
    bg = LIME if style == 'g' else GREYC
    tx = text(t, 'pb', size, tuple(col), -0.01)
    b = rrect(tx.shape[1] + int(size * 0.36), tx.shape[0] + int(size * 0.05), int(size * 0.12), bg)
    paste(b, tx, int(size * 0.18), int(size * 0.025))
    return b


def caption(c, t, t0, t1, lines, y=300, size=92):
    """lines: [[(text, style, t_word), ...], ...]; words pop in on their own time, the block leaves at t1."""
    if t < t0 - 0.01 or t > t1 + 0.3:
        return
    out = prog(t, t1, 0.25)
    ly = y
    for line in lines:
        sprs = [word_spr(w, st, size) for w, st, tw in line]
        gap = int(size * 0.28)
        tot = sum(s.shape[1] for s in sprs) + gap * (len(sprs) - 1)
        x = W / 2 - tot / 2
        lh = max(s.shape[0] for s in sprs)
        for (w, st, tw), sp in zip(line, sprs):
            p = prog(t, tw - 0.06, 0.32)
            if p > 0:
                sc = 0.6 + 0.4 * e_back(p, 2.4)
                put(c, sp, x + sp.shape[1] / 2, ly + lh / 2 - out * 60, a=e_out(p * 2) * (1 - out), s=sc)
            x += sp.shape[1] + gap
        ly += int(lh + size * 0.12)


# ------------------------------------------------------------------ fx helpers
def shake(t, t0, amp=18, dur=0.35):
    p = (t - t0) / dur
    if p < 0 or p > 1:
        return 0, 0
    k = (1 - p) ** 2 * amp
    return k * math.sin(t * 97), k * math.cos(t * 83)


def shift(c, dx, dy):
    if abs(dx) < 0.5 and abs(dy) < 0.5:
        return c
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(c, M, (W, H), borderMode=cv2.BORDER_REPLICATE)


def mblur(c, n, horizontal=True):
    n = int(n)
    if n < 3:
        return c
    k = np.zeros((n, n), np.float32)
    if horizontal:
        k[n // 2, :] = 1 / n
    else:
        k[:, n // 2] = 1 / n
    return cv2.filter2D(c, -1, k)


def glow(c, x, y, r, col, a):
    yy, xx = np.ogrid[0:H, 0:W]
    g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)).astype(np.float32)[..., None]
    return np.clip(c + g * col * a, 0, 1)


def persp(spr, rx=0.0, ry=0.0, f=1600):
    """Tilt a flat sprite in 3D (degrees about x / y axes) with a simple pinhole projection."""
    h, w = spr.shape[:2]
    pts = np.float32([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]])
    ax, ay = math.radians(rx), math.radians(ry)
    Ry = np.float32([[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]])
    Rx = np.float32([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]])
    p = pts @ (Rx @ Ry).T
    z = p[:, 2] + f
    q = np.stack([p[:, 0] * f / z, p[:, 1] * f / z], 1)
    mn = q.min(0)
    q = q - mn + 4
    ow, oh = int(q[:, 0].max() + 6), int(q[:, 1].max() + 6)
    Mp = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q.astype(np.float32))
    return cv2.warpPerspective(spr, Mp, (ow, oh), flags=cv2.INTER_LINEAR)


def ripple(c, x, y, p):
    if p <= 0 or p >= 1:
        return
    r = int(30 + 120 * e_out(p))
    m = np.zeros((2 * r + 10, 2 * r + 10), np.float32)
    cv2.circle(m, (r + 5, r + 5), r, 1, 6, cv2.LINE_AA)
    cv2.circle(m, (r + 5, r + 5), int(r * 0.35), 0.8, -1, cv2.LINE_AA)
    put(c, np.dstack([np.ones(m.shape + (3,), np.float32) * LIME, m]), x, y, a=(1 - p) * 0.9)


# ------------------------------------------------------------------ UI pieces
def search_bar(typed, caret, w=900, h=132):
    b = rrect(w, h, h // 2, INK2)
    edge = rrect(w, h, h // 2, LIME)
    inner = rrect(w - 8, h - 8, (h - 8) // 2, INK2)
    paste(edge, inner, 4, 4)
    m = np.zeros((44, 44), np.float32)
    cv2.circle(m, (18, 18), 13, 1, 4, cv2.LINE_AA)
    cv2.line(m, (28, 28), (40, 40), 1, 5, cv2.LINE_AA)
    paste(edge, np.dstack([np.ones((44, 44, 3), np.float32) * LIME, m]), 44, h / 2 - 22)
    if typed:
        tx = text(typed, 'psb', 54, tuple(OFF))
        paste(edge, tx, 112, h / 2 - tx.shape[0] / 2)
        cx = 112 + tx.shape[1] + 6
    else:
        tx = text('Search', 'pm', 50, tuple(SLATE))
        paste(edge, tx, 112, h / 2 - tx.shape[0] / 2)
        cx = 112
    if caret:
        cv2.rectangle(edge, (int(cx), int(h / 2 - 30)), (int(cx + 4), int(h / 2 + 30)), tuple(float(v) for v in LIME) + (1.0,), -1)
    return edge


@functools.lru_cache(None)
def card_A():
    w, h = 900, 760
    c = rrect(w, h, 40, hx('#1B1F24'))
    paste(c, rrect(w - 4, h - 4, 38, hx('#161A1E')), 2, 2)
    paste(c, text('Shop A', 'pbo', 56, tuple(OFF)), 48, 40)
    paste(c, text('Barber  ·  0.2 mi', 'pm', 34, tuple(SLATE)), 48, 116)
    for i in range(3):
        slot = rrect(250, 220, 22, hx('#262B31'))
        m = np.zeros((90, 120), np.float32)
        cv2.polylines(m, [np.array([[8, 80], [44, 36], [70, 62], [86, 46], [112, 80]], np.int32)], False, 1, 4, cv2.LINE_AA)
        cv2.circle(m, (88, 22), 10, 1, 4, cv2.LINE_AA)
        paste(slot, np.dstack([np.ones((90, 120, 3), np.float32) * hx('#4A5057'), m]), 65, 50)
        paste(c, slot, 48 + i * 278, 190)
    paste(c, text('No photos yet', 'pm', 30, tuple(SLATE)), 48, 428)
    paste(c, text('Hours', 'psb', 38, tuple(OFF)), 48, 500)
    paste(c, text('?', 'pb', 40, tuple(hx('#E0544B'))), 210, 498)
    paste(c, text('Website', 'psb', 38, tuple(OFF)), 48, 572)
    paste(c, text('none', 'pm', 38, tuple(SLATE)), 250, 572)
    paste(c, text('2.1', 'pb', 56, tuple(OFF)), 48, 650)
    paste(c, stars_row(2, 44, hx('#C9CED3'), hx('#2E3339')), 160, 660)
    paste(c, text('(3)', 'pm', 34, tuple(SLATE)), 440, 662)
    return c


@functools.lru_cache(None)
def info_B():
    w, h = 900, 300
    c = rrect(w, h, 40, hx('#1B1F24'))
    paste(c, text('Shop B', 'pbo', 56, tuple(OFF)), 48, 36)
    paste(c, text('Barber  ·  0.2 mi', 'pm', 34, tuple(SLATE)), 48, 110)
    on = rrect(250, 64, 32, GREEN)
    tx = text('OPEN NOW', 'pb', 32, tuple(INK), 0.04)
    paste(on, tx, 125 - tx.shape[1] / 2, 32 - tx.shape[0] / 2)
    paste(c, on, w - 300, 44)
    paste(c, text('4.9', 'pb', 64, tuple(OFF)), 48, 180)
    paste(c, stars_row(5, 46, LIME, LIME), 178, 192)
    paste(c, text('(214)', 'pm', 34, tuple(SLATE)), 480, 196)
    return c


B_PHOTOS = [('shopfront', dict(fx=0.62, fy=0.72, crop=(700, 470, 2048, 1152))), ('interior', dict(fx=0.42, fy=0.5)),
            ('fade', dict(fx=0.68, fy=0.45)), ('tools', dict(fx=0.5, fy=0.55))]


def b_photo(i, w=520, h=640):
    nm, kw = B_PHOTOS[i]
    p = photo(nm, w, h, 30, **kw)
    f = rrect(w + 16, h + 16, 36, OFF)
    paste(f, p, 8, 8)
    return f


def browser(kind, prog_v=0.0, slot=-1, t=0.0):
    w, h = 900, 1240
    c = rrect(w, h, 40, hx('#1B1F24'))
    bar = rrect(w - 60, 76, 38, hx('#262B31'))
    m = np.zeros((30, 24), np.float32)
    cv2.rectangle(m, (3, 12), (21, 28), 1, -1)
    cv2.ellipse(m, (12, 12), (7, 8), 0, 180, 360, 1, 3, cv2.LINE_AA)
    paste(bar, np.dstack([np.ones((30, 24, 3), np.float32) * SLATE, m]), 30, 23)
    paste(bar, text('yourbarbershop.co.uk', 'pm', 32, tuple(OFF)), 72, 18)
    paste(c, bar, 30, 30)
    if kind == 'slow':
        pb = np.zeros((8, w - 60, 4), np.float32)
        pb[..., :3] = hx('#2E3339')
        pb[..., 3] = 1
        pb[:, :int((w - 60) * prog_v), :3] = LIME
        paste(c, pb, 30, 116)
        sh = 0.5 + 0.5 * math.sin(t * 6)
        for i, (bx, by, bw, bh) in enumerate([(30, 150, w - 60, 380), (30, 560, 520, 50), (30, 630, 760, 34), (30, 680, 680, 34),
                                             (30, 760, 400, 110), (450, 760, 420, 110), (30, 900, w - 60, 280)]):
            col = hx('#22272D') * (0.85 + 0.15 * sh) + 0.02
            paste(c, rrect(bw, bh, 18, col), bx, by)
        sp = np.zeros((120, 120), np.float32)
        a0 = (t * 400) % 360
        cv2.ellipse(sp, (60, 60), (44, 44), a0, 0, 270, 1, 8, cv2.LINE_AA)
        paste(c, np.dstack([np.ones((120, 120, 3), np.float32) * LIME, sp]), w / 2 - 60, 280)
    else:
        paste(c, photo('interior', w - 60, 400, 26, fx=0.42, fy=0.5), 30, 130)
        paste(c, text('Book a chair', 'pb', 64, tuple(OFF)), 40, 560)
        paste(c, text('Today', 'pm', 36, tuple(SLATE)), 42, 652)
        times = ['10:00', '11:30', '13:00', '14:00', '15:30', '17:00']
        for i, tm in enumerate(times):
            sel = i == slot
            chip = rrect(256, 96, 24, LIME if sel else hx('#262B31'))
            tx = text(tm, 'pbo', 40, tuple(INK if sel else OFF))
            paste(chip, tx, 128 - tx.shape[1] / 2, 48 - tx.shape[0] / 2)
            paste(c, chip, 40 + (i % 3) * 280, 720 + (i // 3) * 120)
        btn = rrect(w - 80, 120, 60, GREEN)
        tx = text('Book now', 'pb', 48, tuple(INK))
        paste(btn, tx, (w - 80) / 2 - tx.shape[1] / 2, 60 - tx.shape[0] / 2)
        paste(c, btn, 40, 1020)
    return c


BROWSER_TAP = [(40 + 1 * 280 + 128, 720 + 120 + 48), (450, 1080)]   # slot 15:30 (index 4) and the button


def stamp(word='BOOKED'):
    tx = text(word, 'pb', 120, tuple(INK), 0.02)
    b = rrect(tx.shape[1] + 80, tx.shape[0] + 30, 26, LIME)
    paste(b, tx, 40, 15)
    o = rrect(b.shape[1] + 16, b.shape[0] + 16, 32, INK)
    paste(o, b, 8, 8)
    return o


@functools.lru_cache(None)
def week_grid(kind):
    w, h = 470, 330
    c = rrect(w, h, 28, hx('#1B1F24'))
    paste(c, text('Shop ' + kind, 'pbo', 38, tuple(OFF)), 28, 20)
    return c


def grid_cells(c, x0, y0, kind, p):
    n = 21
    filled = int(round(n * p)) if kind == 'B' else 0
    for i in range(n):
        cx, cy = x0 + 28 + (i % 7) * 60, y0 + 90 + (i // 7) * 70
        on = i < filled
        paste(c, rrect(50, 56, 10, GREEN if on else hx('#262B31')), cx, cy)


@functools.lru_cache(None)
def logo(width):
    a = load(f'{S}/web/hulk-marketing-logo.png')
    big = cv2.resize(a, (width, int(a.shape[0] * width / a.shape[1])), interpolation=cv2.INTER_CUBIC)
    return big


def cta_button():
    tx = text('BOOK A FREE AUDIT', 'pb', 54, tuple(INK), 0.02)
    b = rrect(tx.shape[1] + 120, 128, 64, LIME)
    paste(b, tx, 60, 64 - tx.shape[0] / 2)
    m = np.zeros((40, 40), np.float32)
    cv2.line(m, (8, 32), (32, 8), 1, 5, cv2.LINE_AA)
    cv2.line(m, (14, 8), (32, 8), 1, 5, cv2.LINE_AA)
    cv2.line(m, (32, 8), (32, 26), 1, 5, cv2.LINE_AA)
    return b


# ------------------------------------------------------------------ shatter
def shards(w, h, seed=3, n=42):
    rng = np.random.default_rng(seed)
    pts = np.vstack([rng.uniform([0, 0], [w, h], (n, 2)), [[0, 0], [w, 0], [w, h], [0, h], [w / 2, 0], [w / 2, h], [0, h / 2], [w, h / 2]]])
    sub = cv2.Subdiv2D((0, 0, w + 1, h + 1))
    for p in pts:
        sub.insert((float(min(p[0], w)), float(min(p[1], h))))
    tris = []
    for t in sub.getTriangleList():
        tri = t.reshape(3, 2)
        if (tri >= -1).all() and (tri[:, 0] <= w + 1).all() and (tri[:, 1] <= h + 1).all():
            tris.append(tri)
    vel = [(rng.uniform(-420, 420), rng.uniform(-500, -100), rng.uniform(-260, 260)) for _ in tris]
    return tris, vel


SHARDS = shards(900, 760)


def draw_shatter(c, spr, cx, cy, p):
    tris, vel = SHARDS
    h, w = spr.shape[:2]
    tt = p * 1.2
    for tri, (vx, vy, vr) in zip(tris, vel):
        m = np.zeros((h, w), np.float32)
        cv2.fillConvexPoly(m, tri.astype(np.int32), 1)
        x0, y0 = tri.min(0).astype(int)
        x1, y1 = tri.max(0).astype(int) + 2
        piece = spr[y0:y1, x0:x1].copy()
        piece[..., 3] *= m[y0:y1, x0:x1]
        ctr = tri.mean(0)
        dx = vx * tt
        dy = vy * tt + 1800 * tt * tt
        put(c, piece, cx - w / 2 + ctr[0] + dx, cy - h / 2 + ctr[1] + dy, a=1 - e_in(p), r=vr * tt)


# ------------------------------------------------------------------ the frame
T_TWO = WT('two', 0)
T_NO = WT('no', 0)
T_REAL = WT('real')
T_THEN = WT('then')
T_GONE = WT('gone', end=True)
T_FAST = WT('fast')
T_AFTER = WT('after') - 0.12
T_BRINGS = WT('brings')
T_SAME2 = WT('same', 1)
T_IS = WT('is', 1)
A_PT, B_PT = PTS['A'], PTS['B']


def frame(t):
    c = np.empty((H, W, 3), np.float32)
    c[:] = INK
    sx = sy = 0.0

    # ---------- S1 hook: search bar, then the dive into the city
    if t < T_TWO + 0.2:
        dive = prog(t, WT('me') + 0.25, 0.75)
        if dive > 0:
            s = 1.55 - 0.85 * e_inout(dive)
            v, M = city_view(810, 1500, s, blur=10 * (1 - dive), dark=0.6 * (1 - dive))
            c[:] = v * e_out(dive * 1.6) + INK * (1 - e_out(dive * 1.6))
        else:
            c = glow(c, W / 2, H / 2, 520, GREEN, 0.16)
        word = 'barber near me'
        tp = prog(t, WT('typing') - 0.05, WT('me', end=True) - WT('typing') + 0.05)
        typed = word[:int(round(len(word) * tp))]
        caret = (int(t * 3) % 2 == 0) or 0 < tp < 1
        bar = search_bar(typed, caret)
        ap = e_out(prog(t, 0.15, 0.5))
        out = e_in(dive)
        put(c, bar, W / 2, H / 2 + (1 - ap) * 80 - out * 200, a=ap * (1 - out), s=1 + out * 0.6)
        if 0 < tp < 1.2:                                                       # light sweep along the bar
            sw = prog(t, WT('me'), 0.5)
            if 0 < sw < 1:
                c = glow(c, W / 2 - 450 + 900 * sw, H / 2, 90, LIME, 0.35)
        caption(c, t, 0.05, WT('me') + 0.2, [[('RIGHT', 'w', 0.05), ('NOW,', 'w', WT('now'))],
                                             [('SOMEONE', 'w', WT('someone')), ('NEAR', 'w', WT('near')), ('YOU', 'g', WT('you'))]], y=520)

    # ---------- S2 two shops: pins slam, 10 second counter
    elif t < T_NO - 0.1:
        z = prog(t, T_TWO + 0.2, T_NO - T_TWO)
        s = 0.70 + 0.18 * e_inout(z)
        v, M = city_view(810, 1420, s)
        c[:] = v
        scrim(c)
        for k, (pt, kind, tw) in enumerate(((A_PT, 'grey', WT('two')), (B_PT, 'green', WT('shops')))):
            p = prog(t, tw, 0.35)
            if p > 0:
                x, y = to_screen(M, pt)
                ph = int(230 * s / 0.7)
                drop = (1 - e_out(p)) * -700
                sq = 1 + 0.12 * math.sin(min(1, p * 1.6) * math.pi) * (p > 0.6)
                pp = pin(kind, ph)
                sh, pd = shadow(pp, 14, 0.55)
                put(c, pp, x, y + drop + 10, anchor='b', s=1.0)
                lab = word_spr('A' if k == 0 else 'B', 'k' if k == 0 else 'g', 58)
                put(c, lab, x, y + drop - ph - 40, a=e_out(p * 2))
                dx, dy = shake(t, tw + 0.25, 16)
                sx += dx
                sy += dy
        cp = prog(t, WT('ten') - 0.05, 0.3)
        if cp > 0:                                                              # ring timer
            secs = max(0, 10 - int((t - WT('ten')) * 3.2))
            m = np.zeros((260, 260), np.float32)
            frac = clamp((t - WT('ten')) / 3.1)
            cv2.ellipse(m, (130, 130), (110, 110), -90, 0, 360 * (1 - frac), 1, 14, cv2.LINE_AA)
            ring = np.dstack([np.ones((260, 260, 3), np.float32) * LIME, m])
            num = text(str(secs), 'pb', 120, tuple(OFF))
            put(c, ring, W / 2, 1480, a=e_out(cp), s=0.7 + 0.3 * e_back(cp))
            put(c, num, W / 2, 1484, a=e_out(cp))
        caption(c, t, WT('same'), T_NO - 0.25, [[('SAME', 'w', WT('same')), ('STREET.', 'w', WT('street'))],
                                                 [('10', 'g', WT('ten')), ('SECONDS.', 'w', WT('seconds'))]], y=300)

    # ---------- S3 shop A: dull listing, then it shatters
    elif t < T_REAL - 0.05:
        z = prog(t, T_NO - 0.1, 0.6)
        v, M = city_view(810 + (A_PT[0] - 810) * e_inout(z), 1420 + (A_PT[1] - 1420) * e_inout(z), 0.88 + 0.35 * e_inout(z),
                         blur=6 * e_out(z), dark=0.45 * e_out(z))
        c[:] = v
        scrim(c)
        x, y = to_screen(M, A_PT)
        put(c, pin('grey', int(230 * 1.23 / 0.7 * 0.75)), x, y + 10, anchor='b', a=1 - e_out(z))
        sc_t = WT('scrolled')
        cardp = e_out(prog(t, T_NO - 0.05, 0.55))
        if t < sc_t:
            put(c, card_A(), W / 2, 1190 + (1 - cardp) * 900, a=cardp)
        else:
            draw_shatter(c, card_A(), W / 2, 1190, prog(t, sc_t, 0.9))
            dx, dy = shake(t, sc_t, 12)
            sx += dx
            sy += dy
        caption(c, t, T_NO, sc_t + 0.55, [[('NO', 'w', WT('no', 0)), ('PHOTOS.', 'w', WT('photos', 0))],
                                         [('NO', 'w', WT('no', 1)), ('HOURS.', 'w', WT('hours'))],
                                         [('2 STARS.', 'w', WT('two', 1)), ('SCROLLED.', 'k', sc_t)]], y=250, size=88)

    # ---------- S4 shop B: photos fan out in 3D, open now, 4.9, tapped -> zoom through
    elif t < T_THEN:
        z = prog(t, T_REAL - 0.05, 0.6)
        v, M = city_view(A_PT[0] + (B_PT[0] - A_PT[0]) * e_inout(z), A_PT[1], 1.23, blur=6, dark=0.45)
        c[:] = v
        scrim(c)
        c = glow(c, W / 2, 900, 520, GREEN, 0.12 * e_out(z))
        tap = WT('tapped')
        zt = prog(t, tap + 0.12, 0.42)
        for i in (3, 2, 1, 0):
            p = prog(t, T_REAL + 0.05 + i * 0.12, 0.6)
            if p <= 0:
                continue
            ang = (-14 + i * 9.5) * e_out(p)
            ry = (-30 + i * 18) * (1 - e_out(p)) + (i - 1.5) * 6
            ph = persp(b_photo(i), rx=6, ry=ry)
            ox = (i - 1.5) * 120 * e_out(p)
            if i == 0 and zt > 0:
                continue
            put(c, ph, W / 2 + ox, 960 + (1 - e_out(p)) * 700 - i * 8, a=e_out(p * 1.5), r=ang)
        ip = e_out(prog(t, WT('open') - 0.1, 0.5))
        put(c, info_B(), W / 2, 1500 + (1 - ip) * 500, a=ip)
        ripple(c, W / 2 - 60, 1020, prog(t, tap, 0.45))
        if zt > 0:
            s = 1 + 3.2 * e_in(zt)
            put(c, b_photo(0), W / 2, 960 - 60 * zt, s=s, r=-14 * (1 - zt))
            if zt > 0.7:
                c = c * (1 - (zt - 0.7) / 0.3 * 0.9) + OFF * ((zt - 0.7) / 0.3 * 0.9)
        caption(c, t, T_REAL, tap + 0.1, [[('REAL', 'w', T_REAL), ('PHOTOS.', 'w', WT('photos', 1))],
                                         [('OPEN', 'g', WT('open')), ('NOW.', 'g', WT('now', 1))],
                                         [('4.9', 'w', WT('4')), ('STARS.', 'w', WT('stars', 1)), ('TAPPED.', 'g', tap)]], y=210, size=78)

    # ---------- S5 the website: slow load, glitch, TV-off
    elif t < T_FAST - 0.02:
        fl = 1 - prog(t, T_THEN, 0.25)
        c = glow(c, W / 2, 1050, 600, GREEN, 0.06)
        pv = 0.3 * e_out(prog(t, T_THEN + 0.2, 1.2))
        br = browser('slow', pv, t=t)
        ry = -14 + 4 * math.sin(t * 0.8)
        bp = persp(br, rx=6, ry=ry)
        off_p = prog(t, T_GONE - 0.12, 0.42)
        if off_p > 0:                                                           # old-TV switch-off
            sy_ = max(0.004, 1 - e_in(min(1, off_p * 1.6)))
            sx_ = 1 - e_in(max(0, off_p * 1.6 - 0.6) / 1.0)
            bp = cv2.resize(bp, (max(2, int(bp.shape[1] * max(0.01, sx_))), max(2, int(bp.shape[0] * sy_))))
            bp[..., :3] = np.clip(bp[..., :3] + off_p * 0.8, 0, 1)
        put(c, bp, W / 2, 1100, a=1 - prog(t, T_GONE + 0.3, 0.15))
        n3 = int(np.clip((t - WT('three')) / 0.55, 0, 2.99)) + 1 if t > WT('three') - 0.05 else 0
        if n3 and off_p == 0:
            big = text(f'{n3}s', 'pb', 300, tuple(LIME))
            pp = prog(t, WT('three') + (n3 - 1) * 0.55, 0.25)
            sh_, pd_ = shadow(big, 22, 0.9)
            put(c, sh_, W / 2, 1240, s=0.7 + 0.3 * e_back(pp))
            put(c, big, W / 2, 1240, a=0.97, s=0.7 + 0.3 * e_back(pp))
        g = prog(t, WT('gone') - 0.25, 0.4)
        if 0 < g < 1:                                                           # RGB split + slice glitch
            k = int(26 * math.sin(g * math.pi))
            c[..., 0] = np.roll(c[..., 0], k, 1)
            c[..., 2] = np.roll(c[..., 2], -k, 1)
            rng = np.random.default_rng(int(t * 100))
            for _ in range(7):
                y0 = int(rng.uniform(0, H - 60))
                hh = int(rng.uniform(10, 60))
                c[y0:y0 + hh] = np.roll(c[y0:y0 + hh], int(rng.uniform(-80, 80)), 1)
        if fl > 0:
            c = c * (1 - fl) + OFF * fl
        caption(c, t, T_THEN, T_GONE + 0.25, [[('THE', 'w', T_THEN), ('WEBSITE.', 'w', WT('website'))],
                                             [('3 SECONDS...', 'w', WT('three'))], [('GONE.', 'k', WT('gone'))]], y=240, size=88)

    # ---------- S6 booked: instant page, two taps, stamp
    elif t < T_AFTER:
        fl = 1 - prog(t, T_FAST - 0.02, 0.18)
        c = glow(c, W / 2, 1100, 640, GREEN, 0.14)
        slot = 4 if t > WT('two', 2) + 0.05 else -1
        br = browser('fast', slot=slot)
        ry = 10 * (1 - e_out(prog(t, T_FAST, 0.5))) - 3
        bp = persp(br, rx=4, ry=ry)
        ox, oy = W / 2 - bp.shape[1] / 2, 1120 - bp.shape[0] / 2
        put(c, bp, W / 2, 1120)
        sc = bp.shape[1] / 900
        for k, tw in enumerate((WT('two', 2), WT('taps'))):
            tx_, ty_ = BROWSER_TAP[k]
            ripple(c, ox + tx_ * sc, oy + ty_ * sc + 30, prog(t, tw, 0.45))
        sp = prog(t, WT('booked') - 0.04, 0.22)
        if sp > 0:
            put(c, stamp(), W / 2, 1180, s=2.4 - 1.4 * e_out(sp), r=-8, a=e_out(sp * 2))
            dx, dy = shake(t, WT('booked') + 0.15, 22)
            sx += dx
            sy += dy
        if fl > 0:
            c = c * (1 - fl) + OFF * fl
        caption(c, t, T_FAST, T_AFTER - 0.1, [[('FAST', 'g', T_FAST), ('SITE.', 'g', WT('site'))],
                                             [('TWO', 'w', WT('two', 2)), ('TAPS.', 'w', WT('taps'))]], y=250, size=92)

    # ---------- S7 reviews: 3D stars, then back to the city with a beam on B
    elif t < T_SAME2 - 0.05:
        back = prog(t, T_BRINGS + 0.05, 0.5)
        if back > 0:
            s = 1.15 - 0.4 * e_inout(back)
            v, M = city_view(B_PT[0] - 40 * (1 - back), B_PT[1] + 80, s, dark=0.25 * (1 - back))
            c[:] = v * e_out(back * 2) + INK * (1 - e_out(back * 2))
            scrim(c)
            x, y = to_screen(M, B_PT)
            bp_ = prog(t, T_BRINGS, 0.6)
            beam = np.zeros((H, 160, 4), np.float32)
            gx = np.exp(-((np.arange(160) - 80) / 34) ** 2)[None, :]
            gy = np.clip(np.arange(H) / max(1, y), 0, 1)[:, None]
            beam[..., :3] = LIME
            beam[..., 3] = (gx * gy * 0.75 * e_out(bp_)).astype(np.float32)
            paste(c, beam[:int(y)], x - 80, 0)
            put(c, pin('green', int(230 * s / 0.7)), x, y + 10, anchor='b')
            rng = np.random.default_rng(5)
            for i in range(16):                                                 # customers streaming towards B
                a0 = rng.uniform(0, 2 * math.pi)
                st = T_BRINGS + 0.1 + rng.uniform(0, 1.2)
                q = prog(t, st, 0.9)
                if 0 < q < 1:
                    r0 = 700
                    px = x + math.cos(a0) * r0 * (1 - e_inout(q))
                    py = (y - 80) + math.sin(a0) * r0 * 0.6 * (1 - e_inout(q))
                    put(c, pin('green', 70), px, py, anchor='b', a=1 - e_in(q))
        else:
            c = glow(c, W / 2, 1000, 600, GREEN, 0.14)
        sp_t0 = WT('cut') - 0.05
        for i in range(5):
            p = prog(t, sp_t0 + i * 0.12, 0.5)
            if p <= 0:
                continue
            fi = int(round((1 - e_out(p)) * 36)) % 24
            st_ = star_frame(fi)
            put(c, st_, W / 2 + (i - 2) * 196, 1040 + (1 - e_out(p)) * 900 - back * 900, s=0.78 * (0.6 + 0.4 * e_back(p)),
                a=e_out(p * 2) * (1 - e_out(back * 1.4)))
        caption(c, t, T_AFTER, T_SAME2 - 0.25, [[('AFTER', 'w', WT('after')), ('THE', 'w', WT('the', 1)), ('CUT,', 'w', WT('cut'))],
                                                [('ONE', 'w', WT('one')), ('5-STAR', 'g', WT('five')), ('REVIEW', 'w', WT('review'))],
                                                [('BRINGS', 'w', T_BRINGS), ('THE', 'w', WT('the', 2)), ('NEXT.', 'g', WT('next'))]], y=250, size=80)

    # ---------- S8 the gap: one side drains, the other fills up
    elif t < T_IS - 0.05:
        dp = prog(t, T_SAME2, 0.8)
        v, M = city_view(810, 1420, 0.80, desat_left=e_out(dp))
        c[:] = v
        scrim(c)
        x, y = to_screen(M, B_PT)
        c = glow(c, x, y - 60, 300, GREEN, 0.18 * e_out(dp))
        xa, ya = to_screen(M, A_PT)
        put(c, pin('grey', 180), xa, ya + 10, anchor='b', a=0.55)
        put(c, pin('green', 200), x, y + 10, anchor='b')
        gp = e_out(prog(t, WT('only') - 0.2, 0.5))
        if gp > 0:
            for k, kind in enumerate('AB'):
                gx_ = 60 + k * 490
                put(c, week_grid(kind), gx_, 1360 + (1 - gp) * 500, a=gp, anchor='tl')
                tmp = np.zeros((330, 470, 4), np.float32)
                grid_cells(tmp, 0, 0, kind, prog(t, WT('only'), 1.1))
                put(c, tmp, gx_, 1360 + (1 - gp) * 500, a=gp, anchor='tl')
        caption(c, t, T_SAME2, T_IS - 0.2, [[('SAME', 'w', T_SAME2), ('STREET.', 'w', WT('street', 1))],
                                            [('SAME', 'w', WT('same', 2)), ('SKILLS.', 'w', WT('skills'))],
                                            [('ONLY', 'w', WT('only')), ('ONE', 'w', WT('one', 1)), ('GETS', 'w', WT('gets')), ('FOUND.', 'g', WT('found'))]], y=250, size=80)

    # ---------- S9 end card
    else:
        wp = prog(t, T_IS - 0.05, 0.35)
        if wp < 1:                                                              # whip pan out of the city
            v, M = city_view(810 + 900 * e_in(wp), 1420, 0.8)
            v = mblur(v, 2 + 90 * math.sin(wp * math.pi))
            c[:] = v * (1 - e_in(wp)) + INK * e_in(wp)
        c = glow(c, W / 2, 960, 560, GREEN, 0.16 * e_out(wp))
        pp = prog(t, WT('map') - 0.1, 0.5)
        if pp > 0:
            ppn = pin('green', 330)
            sh, pd = shadow(ppn, 20, 0.6)
            put(c, ppn, W / 2, 1150 + (1 - e_back(pp, 1.4)) * -700, anchor='b', a=e_out(pp * 3))
        bp = prog(t, WT('book') - 0.08, 0.4)
        if bp > 0:
            pulse = 1 + 0.035 * math.sin((t - WT('book')) * 6) * (t > WT('book') + 0.4)
            put(c, cta_button(), W / 2, 1290, s=(0.6 + 0.4 * e_back(bp)) * pulse, a=e_out(bp * 2))
        lp = prog(t, WT('hulk') - 0.12, 0.35)
        if lp > 0:
            put(c, logo(640), W / 2, 1470, s=1.4 - 0.4 * e_out(lp), a=e_out(lp * 2))
            dx, dy = shake(t, WT('hulk') + 0.1, 10)
            sx += dx
            sy += dy
        up = prog(t, WT('get', 0) - 0.1, 0.5)
        if up > 0:
            put(c, text('hulkmarketing.co.uk', 'psb', 40, tuple(OFF)), W / 2, 1572, a=e_out(up))
        caption(c, t, T_IS, DUR + 1, [[('IS', 'w', T_IS), ('YOUR', 'w', WT('your', 0) if False else WT('your')), ('BUSINESS', 'w', WT('business'))],
                                       [('ON', 'w', WT('on', 0)), ('THE', 'w', WT('the', 3)), ('MAP?', 'g', WT('map'))]], y=360, size=96)
    c = shift(c, sx, sy)
    # global fade-in / out and a whisper of grain
    fi = prog(t, 0, 0.25)
    fo = prog(t, DUR - 0.5, 0.5)
    c = c * fi * (1 - fo) + INK * (1 - fi * (1 - fo))
    return np.clip(c, 0, 1)


GRAIN = (np.random.default_rng(1).normal(0, 1, (H, W)).astype(np.float32) * 0.010)[..., None]


def out8(c):
    return (np.clip(c + GRAIN, 0, 1) * 255 + 0.5).astype(np.uint8)


if __name__ == '__main__':
    if sys.argv[1] == 'still':
        t = float(sys.argv[2])
        Image.fromarray(out8(frame(t))).save(sys.argv[3] if len(sys.argv) > 3 else f'{S}/still.png')
        print('still', t, DUR)
    else:
        f0, f1 = int(sys.argv[1]), min(int(sys.argv[2]), NF)
        os.makedirs(f'{S}/frames', exist_ok=True)
        for f in range(f0, f1):
            cv2.imwrite(f'{S}/frames/{f:05d}.png', cv2.cvtColor(out8(frame(f / FPS)), cv2.COLOR_RGB2BGR))
        print('done', f0, f1, NF, flush=True)
