"""Organic Fostering AI film "Is your house too quiet?" - 1080x1920, 30 fps, about 37.6 s.
Stills: Seedream 5 Lite (ElevenLabs), carer and boy carried shot to shot as reference images.
Motion: two Kling 2.5 Turbo image-to-video shots (doorstep, bedtime); every other shot is moved in the edit
(push-ins, pull-backs, drifts), with a rolling DAY counter, captions in Nunito and a plum end card with the white logo.
python reel_quiet.py f0 f1      -> workspace_quiet/frames/00000.png ..
python reel_quiet.py still t out"""
import os, sys, json, math, functools, importlib.util
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('ct', os.path.join(ROOT, 'pipeline_trends', 'carousel_trends.py'))
CT = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CT)
for w in (700, 800, 900):
    CT.FONTS[f'n{w}'] = f'{ROOT}/workspace_sol/fonts/Nunito-{w}.ttf'
text, paste, rrect, hx = CT.text, CT.paste, CT.rrect, CT.hx
S = f'{ROOT}/workspace_quiet'
W, H, FPS = 1080, 1920, 30
PLUM, MAG, ORANGE, PEACH, BLUSH, WHITE, INK = hx('#5B174F'), hx('#B7006E'), hx('#FF6411'), hx('#FFD4BA'), hx('#F6EAF3'), hx('#FFFFFF'), hx('#321F35')

# ------------------------------------------------------------------ voiceover placement (source phrase -> film time)
VO_WORDS = json.load(open(f'{S}/tts/take_words.json'))
PHRASES = [(0.00, 2.55, 1.20), (2.95, 6.35, 4.40), (6.85, 9.15, 8.60), (9.55, 17.00, 13.40), (17.25, 21.25, 23.40), (21.45, 27.30, 29.40)]


def vt(word, k=0):
    """Film time at which a voiceover word starts."""
    hits = [w for w in VO_WORDS if ''.join(c for c in w[0].lower() if c.isalpha()) == word]
    st = hits[k][1]
    for a, b, tgt in PHRASES:
        if a <= st < b:
            return st - a + tgt
    return st


DUR = 37.6
NF = int(DUR * FPS)


def clamp(x):
    return max(0.0, min(1.0, x))


def prog(t, t0, d):
    return clamp((t - t0) / d)


def e_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def e_inout(x):
    x = clamp(x)
    return 3 * x * x - 2 * x ** 3


def e_back(x, k=1.6):
    x = clamp(x)
    return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


# ------------------------------------------------------------------ media
@functools.lru_cache(None)
def still(name):
    return np.asarray(Image.open(f'{S}/img/{name}.png').convert('RGB'), np.float32) / 255


def view(img, cx, cy, zoom):
    """Frame a still: (cx, cy) in image pixels at screen centre; zoom 1 = image width fills the screen."""
    s = W / img.shape[1] * zoom
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def kb(name, t, t0, t1, z0, z1, c0=None, c1=None, ease=e_inout):
    img = still(name)
    h, w = img.shape[:2]
    c0 = c0 or (w / 2, h / 2)
    c1 = c1 or c0
    p = ease(prog(t, t0, t1 - t0))
    return view(img, c0[0] + (c1[0] - c0[0]) * p, c0[1] + (c1[1] - c0[1]) * p, z0 + (z1 - z0) * p)


@functools.lru_cache(None)
def clip_frames(name):
    cap = cv2.VideoCapture(f'{S}/video/{name}.mp4')
    fr = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
        h, w = f.shape[:2]
        sc = max(W / w, H / h)
        f = cv2.resize(f, (int(w * sc + 0.5), int(h * sc + 0.5)), interpolation=cv2.INTER_LANCZOS4)
        y0, x0 = (f.shape[0] - H) // 2, (f.shape[1] - W) // 2
        fr.append(f[y0:y0 + H, x0:x0 + W].astype(np.float32) / 255)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    return fr, fps


def clip(name, t, t0, src0, speed, fallback):
    """Frame from a generated video (if present), else the still it was made from with a slow push."""
    if os.path.exists(f'{S}/video/{name}.mp4'):
        fr, fps = clip_frames(name)
        i = int((src0 + (t - t0) * speed) * fps)
        return fr[max(0, min(len(fr) - 1, i))].copy()
    return kb(fallback, t, t0, t0 + 6, 1.0, 1.08)


SCRIM = (np.clip(1 - np.arange(H, dtype=np.float32) / 760, 0, 1) ** 1.2 * 0.5)[:, None, None]


def grade(c, warm=0.04, vig=0.28, night=False):
    c = c * (1 - SCRIM)
    yy, xx = np.ogrid[0:H, 0:W]
    v = 1 - vig * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
    c = c * v[..., None].astype(np.float32)
    if night:
        c = c * np.array([0.98, 0.95, 1.02], np.float32)
    else:
        c = c * np.array([1 + warm, 1 + warm * 0.4, 1 - warm * 0.6], np.float32)
    return c


# ------------------------------------------------------------------ type
def put(c, spr, x, y, a=1.0, s=1.0, anchor='c'):
    if a <= 0.003:
        return
    if s != 1.0:
        spr = CT.scale_spr(spr, s)
    h, w = spr.shape[:2]
    if anchor == 'c':
        x, y = x - w / 2, y - h / 2
    paste(c, spr, x, y, a)


@functools.lru_cache(None)
def cap_line(parts, size):
    """parts: ((text, accent), ...) -> one line sprite with a soft shadow for photos."""
    sprs = [text(t, 'n900', size, tuple(PEACH if acc else WHITE), -0.005) for t, acc in parts]
    gap = int(size * 0.26)
    w = sum(s.shape[1] for s in sprs) + gap * (len(sprs) - 1)
    h = max(s.shape[0] for s in sprs)
    line = np.zeros((h, w, 4), np.float32)
    x = 0
    for s in sprs:
        paste(line, s, x, 0)
        x += s.shape[1] + gap
    pad = 40
    sh = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    sh[pad:pad + h, pad:pad + w] = line[..., 3]
    sh = cv2.GaussianBlur(sh, (0, 0), 12) * 0.75
    out = np.dstack([np.zeros(sh.shape + (3,), np.float32) * INK, sh])
    paste(out, line, pad, pad)
    return out


def caption(c, t, t0, t1, lines, y=360, size=76):
    if t < t0 - 0.05 or t > t1 + 0.35:
        return
    a = e_out(prog(t, t0, 0.35)) * (1 - prog(t, t1, 0.3))
    rise = (1 - e_out(prog(t, t0, 0.45))) * 26
    ly = y
    for ln in lines:
        sp = cap_line(tuple(ln), size)
        put(c, sp, W / 2, ly + rise, a)
        ly += int(size * 1.18)


@functools.lru_cache(None)
def day_pill(n):
    tx = text(f'DAY {n}', 'n900', 40, tuple(WHITE), 0.06)
    b = rrect(tx.shape[1] + 64, tx.shape[0] + 22, (tx.shape[0] + 22) // 2, PLUM)
    paste(b, tx, 32, 11)
    return b


DAYS = [(10.85, 1), (13.40, 9), (15.00, 23), (16.50, 58), (18.60, 112), (19.70, 190), (21.00, 240)]


def day_counter(c, t):
    if t < 10.85 or t > 22.75:
        return
    cur = DAYS[0]
    for d in DAYS:
        if t >= d[0]:
            cur = d
    i = DAYS.index(cur)
    prev = DAYS[i - 1][1] if i > 0 else 0
    p = prog(t, cur[0], 0.35)
    n = int(round(prev + (cur[1] - prev) * e_out(p)))
    a = e_out(prog(t, 10.85, 0.3)) * (1 - prog(t, 22.45, 0.3))
    put(c, day_pill(n), W / 2, 250, a, s=1 + 0.08 * math.sin(p * math.pi))


@functools.lru_cache(None)
def logo_white(width):
    lg = cv2.imread(f'{ROOT}/workspace_three/web/logo.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    lg = cv2.resize(lg, (width, int(lg.shape[0] * width / lg.shape[1])), interpolation=cv2.INTER_AREA)
    return np.dstack([np.ones(lg.shape[:2] + (3,), np.float32), lg[..., 3]])


def star(size, col):
    m = np.zeros((size, size), np.float32)
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        r = size * (0.47 if i % 2 == 0 else 0.22)
        pts.append([size / 2 + r * math.cos(ang), size / 2 + r * math.sin(ang)])
    cv2.fillPoly(m, [np.array(pts, np.int32)], 1, cv2.LINE_AA)
    return np.dstack([np.ones((size, size, 3), np.float32) * col, m])


@functools.lru_cache(None)
def end_bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    c = np.ones((H, W, 3), np.float32) * PLUM
    g = np.exp(-(((xx - 540) / 620) ** 2 + ((yy - 620) / 620) ** 2))[..., None]
    c = c * (1 - 0.35 * (yy / H)[..., None]) + g * hx('#B7006E') * 0.22
    return np.clip(c, 0, 1)


def end_card(c, t, t0):
    c[:] = end_bg()
    gp = 0.5 + 0.5 * math.sin((t - t0) * 2.2)
    sp = e_back(prog(t, t0 + 0.15, 0.6))
    if sp > 0:                                                          # the star nightlight, now on the end card
        glow = cv2.GaussianBlur(star(260, PEACH)[..., 3], (0, 0), 30)
        g = np.dstack([np.ones(glow.shape + (3,), np.float32) * PEACH, glow * (0.35 + 0.2 * gp)])
        put(c, g, W / 2, 410, sp)
        put(c, star(120, WHITE), W / 2, 410, clamp(sp), s=max(0.05, sp))
    put(c, logo_white(520), W / 2, 640, e_out(prog(t, t0 + 0.35, 0.5)))
    caption(c, t, t0 + 0.7, 99, [[('Could your home be', False)], [('a little', False), ('less quiet?', True)]], y=880, size=78)
    bp = prog(t, vt('start') - 0.25, 0.45)
    if bp > 0:
        tx = text('Start your enquiry', 'n900', 46, tuple(WHITE))
        b = rrect(tx.shape[1] + 110, 104, 52, MAG)
        paste(b, tx, 55, 52 - tx.shape[0] / 2)
        pulse = 1 + 0.03 * math.sin((t - vt('start')) * 5) * (t > vt('start') + 0.5)
        put(c, b, W / 2, 1160, e_out(bp * 2), s=(0.7 + 0.3 * e_back(bp)) * pulse)
    op = prog(t, vt('it', 1) - 0.1, 0.45)
    put(c, text('It carries no obligation', 'n700', 36, tuple(BLUSH)), W / 2, 1262, e_out(op))
    up = prog(t, t0 + 1.4, 0.5)
    put(c, text('0161 241 1332  ·  organicfostering.co.uk', 'n700', 32, tuple(BLUSH)), W / 2, 1420, e_out(up))


# ------------------------------------------------------------------ the film
CLOCK = (400, 580)
STAR_PX = (1040, 1760)


def frame(t):
    if t < 4.2:                                                         # hook: the clock, then the silent kitchen
        c = kb('kitchen', t, 0.0, 4.2, 3.0, 1.04, CLOCK, (720, 1300))
        c = grade(c, 0.0)
        caption(c, t, vt('is'), 4.0, [[('Is your house', False)], [('too quiet?', True)]])
    elif t < 8.4:                                                       # the spare room
        c = kb('spare', t, 4.2, 8.4, 1.06, 1.16, (720, 1280), (780, 1360))
        c = grade(c)
        caption(c, t, vt('maybe', 0), vt('maybe', 1) - 0.1, [[('Maybe the kids', False)], [('have grown up.', False)]])
        caption(c, t, vt('maybe', 1), 8.25, [[('Maybe you just', False)], [('have room.', True)]])
    elif t < 10.85:                                                     # slow push to the nightlight, waiting
        c = kb('spare', t, 8.4, 10.85, 1.16, 1.9, (780, 1360), STAR_PX)
        c = grade(c, 0.0, 0.34)
        caption(c, t, vt('then'), 10.7, [[('Then one day,', False)], [('the doorbell goes.', True)]])
    elif t < 13.4:                                                      # the doorbell: Day 1 (Kling)
        c = clip('doorstep', t, 10.85, 0.0, 0.95, 'doorstep')
        c = grade(c)
    elif t < 15.0:
        c = grade(kb('boots', t, 13.4, 15.0, 1.12, 1.02, (720, 1600), (720, 1450)))
        caption(c, t, vt('boots'), 14.9, [[('Boots in the', False), ('hallway.', True)]], y=380)
    elif t < 16.5:
        c = grade(kb('breakfast', t, 15.0, 16.5, 1.02, 1.12, (720, 1350), (640, 1300)))
        caption(c, t, vt('questions'), 16.4, [[('Questions at', False), ('breakfast.', True)]], y=380)
    elif t < 18.6:
        c = grade(kb('pancakes', t, 16.5, 18.6, 1.16, 1.04, (720, 1200), (720, 1350)))
        caption(c, t, vt('pancakes'), 18.5, [[('Pancakes that', False)], [("don't quite work.", True)]], y=380)
    elif t < 19.7:
        c = grade(kb('homework', t, 18.6, 19.7, 1.04, 1.13, (720, 1400), (760, 1500)))
        caption(c, t, vt('homework'), 19.6, [[('Homework.', True)]], y=380)
    elif t < 21.0:
        c = grade(kb('disco', t, 19.7, 21.0, 1.10, 1.02, (700, 1300), (720, 1280)))
        caption(c, t, vt('terrible'), 20.9, [[('Terrible', False), ('dancing.', True)]], y=380)
    elif t < 22.8:
        c = grade(kb('height', t, 21.0, 22.8, 1.02, 1.14, (720, 1250), (760, 1000)))
    elif t < 28.6:                                                      # bedtime (Kling), a different kind of quiet
        c = clip('bedtime', t, 22.8, 0.0, 5.0 / 5.8, 'bedtime')
        c = grade(c, 0.0, 0.32, night=True)
        caption(c, t, vt('and', 0), vt('its') - 0.1, [[('And when it goes', False)], [('quiet again,', False)]])
        caption(c, t, vt('its'), 28.45, [[("it's a", False), ('different', True)], [('kind of quiet.', True)]])
    else:
        c = np.zeros((H, W, 3), np.float32)
        end_card(c, t, 28.6)
    if 10.85 <= t < 22.8:
        day_counter(c, t)
    # cuts: a quick soft flash on the montage cuts, dissolves elsewhere
    for ct in (13.4, 15.0, 16.5, 18.6, 19.7, 21.0):
        p = 1 - prog(t, ct, 0.12)
        if t >= ct and p > 0:
            c = c * (1 - 0.35 * p) + 0.35 * p
    for ct, d in ((4.2, 0.5), (22.8, 0.6), (28.6, 0.6)):
        if ct - d / 2 <= t < ct + d / 2:
            a = 1 - abs((t - ct) / (d / 2))
            c = c * (1 - a * 0.85)
    fi = prog(t, 0, 0.4)
    fo = prog(t, DUR - 0.6, 0.6)
    c = c * fi * (1 - fo)
    return np.clip(c, 0, 1)


GRAIN = (np.random.default_rng(3).normal(0, 1, (H, W)).astype(np.float32) * 0.012)[..., None]


def out8(c):
    return (np.clip(c + GRAIN, 0, 1) * 255 + 0.5).astype(np.uint8)


if __name__ == '__main__':
    if sys.argv[1] == 'still':
        Image.fromarray(out8(frame(float(sys.argv[2])))).save(sys.argv[3])
        print('still', sys.argv[2])
    else:
        f0, f1 = int(sys.argv[1]), min(int(sys.argv[2]), NF)
        os.makedirs(f'{S}/frames', exist_ok=True)
        for f in range(f0, f1):
            cv2.imwrite(f'{S}/frames/{f:05d}.png', cv2.cvtColor(out8(frame(f / FPS)), cv2.COLOR_RGB2BGR))
        print('done', f0, f1, NF, flush=True)
