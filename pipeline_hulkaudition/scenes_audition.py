"""Hulk Marketing reel "The 1.7 Second Audition" - scene stills (1080x1920) for approval before animation.
A talent-show stage where social posts audition. Three typical posts get buzzed off, the Hulk-made post gets the golden buzzer.
Everything drawn in code; the only photos are the existing bakery shots in workspace_hulkcar/img (no new credits).
-> reel/hulk_marketing/the_audition/scenes/scene_1..7.jpg + scenes_sheet.jpg"""
import os, sys, math, functools, importlib.util
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('hc', os.path.join(ROOT, 'pipeline_hulkcarousel', 'carousel_hulk.py'))
HC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(HC)
RM, CT = HC.RM, HC.CT
text, paste, rrect, rot, hx = CT.text, CT.paste, CT.rrect, CT.rot, CT.hx
mask_icon, emoji = HC.mask_icon, HC.emoji
IMG = f'{ROOT}/workspace_hulkcar/img'
OUT = f'{ROOT}/reel/hulk_marketing/the_audition/scenes'
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
INK, INK2, LIME, GREEN, WHITE = hx('#101215'), hx('#1A1E23'), hx('#9DEF69'), hx('#60D417'), hx('#FFFFFF')
SLATE, GREYC = hx('#8E949A'), hx('#2A2F35')
RED, GOLD = hx('#FF3B3B'), hx('#FFC93C')
PX, PY = 540, 975                     # phone centre
PW, PH = 540, 1000                    # phone size


def cput(c, spr, x, y, a=1.0):
    paste(c, spr, x - spr.shape[1] / 2, y - spr.shape[0] / 2, a)


def add_light(c, m, col, k=1.0):
    c[:] = c + m[..., None] * col[None, None] * k


def shadow(c, spr, x, y, blur=30, op=0.55, dy=24):
    a = spr[..., 3]
    pad = blur * 2
    m = np.pad(a, pad)
    m = cv2.GaussianBlur(m, (0, 0), blur) * op
    sh = np.dstack([np.zeros(m.shape + (3,), np.float32), m])
    cput(c, sh, x, y + dy)


# ------------------------------------------------------------------ stage
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


@functools.lru_cache(None)
def stage_base():
    rng = np.random.default_rng(4)
    # curtains: vertical folds in a very dark green-black
    ph = np.cumsum(rng.uniform(0.7, 1.3, W)).astype(np.float32)
    fold = 0.5 + 0.5 * np.cos(ph / 9.0)
    fold = fold ** 1.6
    cur = hx('#0B1A10')[None, None] * (0.35 + 0.9 * fold[None, :, None])
    cur = cur * (0.55 + 0.45 * np.clip(1 - YY / 1500, 0, 1))[..., None]
    c = np.broadcast_to(cur, (H, W, 3)).copy()
    # stage floor
    fl = YY > 1380
    floor = hx('#14181C')[None, None] * (0.7 + 0.5 * ((YY - 1380) / 540))[..., None]
    plank = (0.92 + 0.08 * (np.sin(XX / 22 + (YY - 1380) * 0.0) > 0.92))[..., None]
    c[fl] = (floor * plank)[fl]
    cv2.line(c, (0, 1380), (W, 1380), tuple(float(v) for v in hx('#2A3A2E')), 3, cv2.LINE_AA)
    # curtain valance (top)
    for i in range(9):
        x = i * 135 - 20
        cv2.ellipse(c, (int(x + 67), 0), (80, 120), 0, 0, 180, tuple(float(v) * 0.9 for v in hx('#123020')), -1, cv2.LINE_AA)
    c[:46] = hx('#0E2618')
    cv2.line(c, (0, 46), (W, 46), tuple(float(v) for v in GREEN * 0.6), 4, cv2.LINE_AA)
    return np.clip(c, 0, 1)


@functools.lru_cache(None)
def spot_mask(width=0.2, cx=540):
    ang = np.arctan2(XX - cx, YY + 380)
    cone = np.clip(1 - np.abs(ang) / width, 0, 1) ** 1.5
    cone = cone * np.clip(1 - YY / 2300, 0, 1) * (YY < 1460)
    pool = np.exp(-(((XX - cx) / 360) ** 2 + ((YY - 1440) / 70) ** 2) * 1.6)
    rng = np.random.default_rng(9)
    dust = cv2.GaussianBlur(rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), 3)
    dust = cv2.resize(dust / dust.std(), (W, H)) * 0.12 + 1
    return (cone * dust * 0.42 + pool * 0.55).astype(np.float32)


def stage(col=hx('#FFF6DA'), k=1.0, width=0.2):
    c = stage_base().copy()
    add_light(c, spot_mask(width), col, k)
    return c


def vignette(c, k=0.55):
    v = 1 - k * np.clip(((XX - 540) / 760) ** 2 + ((YY - 960) / 1150) ** 2, 0, 1)
    c *= v[..., None]


def grain(c, seed=0, k=0.025):
    c += np.random.default_rng(seed).normal(0, k, c.shape[:2])[..., None]


# ------------------------------------------------------------------ judges desk + buzzers
def buzzer(state, r=88):
    s = r * 2 + 60
    b = np.zeros((s, s, 4), np.float32)
    base = rrect(r * 2 + 40, 54, 20, hx('#22272D'))
    paste(b, base, 10, s - 64)
    col = {'off': hx('#3A2024'), 'x': RED, 'ok': LIME}[state]
    m = np.zeros((s, s), np.float32)
    cv2.ellipse(m, (s // 2, s // 2 + 6), (r, int(r * 0.92)), 0, 0, 360, 1, -1, cv2.LINE_AA)
    sh = 0.75 + 0.35 * np.clip(1 - np.hypot(XX[:s, :s] - s * 0.4, YY[:s, :s] - s * 0.35) / (r * 1.4), 0, 1)
    dome = np.dstack([col[None, None] * sh[..., None], m])
    paste(b, dome, 0, 0)
    if state != 'off':
        ic = mask_icon('x' if state == 'x' else 'tick', int(r * 1.1), WHITE if state == 'x' else INK, th=int(r * 0.2))
        paste(b, ic, s / 2 - ic.shape[1] / 2, s / 2 + 6 - ic.shape[0] / 2)
    else:
        ic = mask_icon('x', int(r * 1.1), hx('#5A3A3F'), th=int(r * 0.2))
        paste(b, ic, s / 2 - ic.shape[1] / 2, s / 2 + 6 - ic.shape[0] / 2)
    return b


def desk(c, states, flick=False):
    top = 1600
    c[top:] = c[top:] * 0.25 + INK2 * 0.75
    g = np.clip(1 - (YY[top:] - top) / 320, 0, 1)[..., None]
    c[top:] += 0.04 * g
    cv2.line(c, (0, top), (W, top), tuple(float(v) for v in GREEN), 5, cv2.LINE_AA)
    lab = text('THE JUDGES', 'pbo', 24, tuple(SLATE), 0.3)
    cput(c, lab, 540, top + 40)
    for i, st in enumerate(states):
        x = 230 + i * 310
        if st != 'off':
            col = RED if st == 'x' else LIME
            m = np.exp(-(((XX - x) / 170) ** 2 + ((YY - 1760) / 150) ** 2))
            add_light(c, m, col, 0.55 if not (flick and i == 1) else 0.2)
        cput(c, buzzer(st), x, 1760)


# ------------------------------------------------------------------ phone + post
@functools.lru_cache(None)
def photo(name, w, h, fx=0.5, fy=0.5, blur=0.0, dull=0.0):
    im = Image.open(f'{IMG}/{name}.png').convert('RGB')
    iw, ih = im.size
    sc = max(w / iw, h / ih)
    rw, rh = int(iw * sc + 0.5), int(ih * sc + 0.5)
    im = im.resize((rw, rh), Image.LANCZOS)
    x0 = int(np.clip(fx * rw - w / 2, 0, rw - w))
    y0 = int(np.clip(fy * rh - h / 2, 0, rh - h))
    a = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)), np.float32) / 255
    if blur:
        a = cv2.GaussianBlur(a, (0, 0), blur)
    if dull:
        g = a.mean(2, keepdims=True)
        a = (a * (1 - dull) + g * dull) * (1 - dull * 0.25) + dull * 0.08
    return np.dstack([a, np.ones(a.shape[:2], np.float32)])


def heart(s, col, fill=False):
    m = np.zeros((s, s), np.float32)
    t = np.linspace(0, 2 * np.pi, 120)
    x = 16 * np.sin(t) ** 3
    y = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    pts = np.stack([s / 2 + x * s / 36, s / 2 + y * s / 36 + s * 0.04], 1).astype(np.int32)
    if fill:
        cv2.fillPoly(m, [pts], 1, cv2.LINE_AA)
    else:
        cv2.polylines(m, [pts], True, 1, max(2, s // 12), cv2.LINE_AA)
    return np.dstack([np.ones((s, s, 3), np.float32) * col, m])


def bubble_icon(s, col):
    m = np.zeros((s, s), np.float32)
    cv2.circle(m, (s // 2, s // 2), int(s * 0.38), 1, max(2, s // 12), cv2.LINE_AA)
    cv2.line(m, (int(s * 0.2), int(s * 0.82)), (int(s * 0.3), int(s * 0.7)), 1, max(2, s // 12), cv2.LINE_AA)
    return np.dstack([np.ones((s, s, 3), np.float32) * col, m])


def wrap(s, w, size, maxw):
    out, cur = [], ''
    for word in s.split(' '):
        t = (cur + ' ' + word).strip()
        if text(t, w, size, (1, 1, 1)).shape[1] > maxw and cur:
            out.append(cur)
            cur = word
        else:
            cur = t
    out.append(cur)
    return out


def post(kind):
    """Screen content (500 x 960), an Instagram-style feed post."""
    sw, sh = PW - 40, PH - 40
    s = np.dstack([np.ones((sh, sw, 3), np.float32) * WHITE, np.ones((sh, sw), np.float32)])
    paste(s, text('9:41', 'psb', 22, tuple(INK)), 34, 16)
    # header
    handle = {'blur': 'yourbakery', 'template': 'yourbakery', 'tags': 'yourbakery', 'hulk': 'yourbakery'}[kind]
    av = np.zeros((52, 52), np.float32)
    cv2.circle(av, (26, 26), 25, 1, -1, cv2.LINE_AA)
    cols = {'hulk': GREEN}.get(kind, hx('#C9CDD2'))
    paste(s, np.dstack([np.ones((52, 52, 3), np.float32) * cols, av]), 20, 66)
    paste(s, text(handle, 'psb', 24, tuple(INK)), 84, 70)
    paste(s, text('Sponsored' if kind == 'hulk' else 'Original audio', 'pr', 18, tuple(SLATE)), 84, 100)
    paste(s, text('···', 'pb', 26, tuple(INK)), sw - 60, 70)
    iy, ih = 132, 560
    if kind == 'blur':
        im = photo('pastries', sw, ih, 0.4, 0.45, blur=9, dull=0.35)
        im[..., :3] = np.clip(im[..., :3] * 0.75 + 0.06, 0, 1)        # dark, badly lit
        paste(s, im, 0, iy)
    elif kind == 'template':
        g = np.linspace(0, 1, ih, dtype=np.float32)[:, None, None]
        im = hx('#FFD6E7')[None, None] * (1 - g) + hx('#C9E7FF')[None, None] * g
        im = np.broadcast_to(im, (ih, sw, 3)).copy()
        cv2.circle(im, (sw // 2, 170), 70, tuple(float(v) for v in hx('#FFE27A')), -1, cv2.LINE_AA)
        for k in range(12):
            a = k * np.pi / 6
            cv2.line(im, (int(sw / 2 + 92 * np.cos(a)), int(170 + 92 * np.sin(a))),
                     (int(sw / 2 + 124 * np.cos(a)), int(170 + 124 * np.sin(a))), tuple(float(v) for v in hx('#FFE27A')), 8, cv2.LINE_AA)
        im = np.dstack([im, np.ones((ih, sw), np.float32)])
        t1 = text('Happy', 'pm', 82, tuple(hx('#7A6A86')))
        t2 = text('Monday!', 'pm', 82, tuple(hx('#7A6A86')))
        cput(im, t1, sw / 2, 330)
        cput(im, t2, sw / 2, 420)
        cput(im, text('have a great week', 'pr', 26, tuple(hx('#9A8CA6')), 0.1), sw / 2, 498)
        paste(s, im, 0, iy)
    elif kind == 'tags':
        im = photo('counter', sw, ih, 0.5, 0.6, dull=0.55)
        paste(s, im, 0, iy)
    else:
        im = photo('baker', sw, ih, 0.5, 0.36)
        g = np.clip((np.arange(ih) - ih * 0.55) / (ih * 0.45), 0, 1)[:, None, None] * 0.75
        im[..., :3] *= (1 - g)
        pl = rrect(330, 58, 29, LIME)
        cput(pl, text('READ THIS FIRST', 'pb', 24, tuple(INK), 0.08), 165, 29)
        paste(im, pl, 24, 24)
        cput(im, text('We sell out', 'pb', 62, tuple(WHITE)), sw / 2, ih - 150)
        cput(im, text('by 10am.', 'pb', 62, tuple(LIME)), sw / 2, ih - 82)
        paste(s, im, 0, iy)
    # actions
    ay = iy + ih + 18
    paste(s, heart(44, RED if kind == 'hulk' else INK, kind == 'hulk'), 20, ay)
    paste(s, bubble_icon(42, INK), 84, ay + 1)
    paste(s, mask_icon('arrow', 40, INK, 4), 146, ay + 2)
    likes = {'blur': '3 likes', 'template': '5 likes', 'tags': '2 likes', 'hulk': '1,284 likes'}[kind]
    paste(s, text(likes, 'pbo', 24, tuple(INK)), 22, ay + 58)
    cap = {'blur': 'NEW STOCK IN!! come down',
           'template': 'Happy Monday everyone, have a great week :)',
           'tags': '#bakery #bread #food #foodie #instafood #yum #fresh #local #cake #coffee #shop #smallbusiness #love '
                   '#daily #treat #instagood #photo #eat #tasty #sweet #morning #weekend #sale #new #best #happy #follow #like #uk #now',
           'hulk': 'Fresh croissants from 7am. Pre-order in bio and skip the queue. Who are you bringing?'}[kind]
    y = ay + 96
    col = hx('#2F6FB3') if kind == 'tags' else INK
    if kind == 'tags':
        lines = wrap(cap, 'pr', 22, sw - 44)
    else:
        lines = wrap(handle + ' ' + cap, 'pr', 22, sw - 56)
    for i, ln in enumerate(lines[:7]):
        if i == 0 and kind != 'tags':
            hs = text(handle, 'psb', 22, tuple(INK))
            paste(s, hs, 22, y)
            paste(s, text(ln[len(handle) + 1:], 'pr', 22, tuple(col)), 22 + hs.shape[1] + 7, y)
        else:
            paste(s, text(ln, 'pr', 22, tuple(col)), 22, y)
        y += 32
    return s


def phone(kind=None, glow=None):
    p = rrect(PW, PH, 74, hx('#0A0B0D'))
    rim = rrect(PW, PH, 74, hx('#3A4048'))
    inner = rrect(PW - 8, PH - 8, 70, hx('#0A0B0D'))
    paste(rim, inner, 4, 4)
    p = rim
    if kind is None:
        scr = rrect(PW - 40, PH - 40, 56, hx('#111418'))
        cput(scr, text('NEXT', 'pbo', 28, tuple(SLATE), 0.4), scr.shape[1] / 2, 440)
        cput(scr, text('CONTESTANT', 'pb', 46, tuple(WHITE), 0.06), scr.shape[1] / 2, 490)
        cput(scr, text('your post', 'pm', 30, tuple(LIME)), scr.shape[1] / 2, 550)
    else:
        scr = post(kind)
        scr[..., 3] = rrect(PW - 40, PH - 40, 56, WHITE)[..., 3]
    paste(p, scr, 20, 20)
    isl = rrect(150, 40, 20, hx('#000000'))
    paste(p, isl, PW / 2 - 75, 34)
    return p


def place_phone(c, kind=None, tilt=0.0, scale=1.0, dim=0.0, flick=False):
    p = phone(kind)
    if dim:
        p[..., :3] *= 1 - dim
    p = CT.scale_spr(p, scale)
    p = rot(p, tilt)
    shadow(c, p, PX + 10, PY, 40, 0.7, 40)
    cput(c, p, PX, PY)


# ------------------------------------------------------------------ overlays
def timer(c, x, y, frac, label, col, sub=None):
    r = 92
    m = np.zeros((r * 2 + 40, r * 2 + 40), np.float32)
    o = r + 20
    cv2.circle(m, (o, o), r, 0.25, 14, cv2.LINE_AA)
    track = np.dstack([np.ones(m.shape + (3,), np.float32) * WHITE, m])
    disc = rrect(r * 2 - 10, r * 2 - 10, r - 5, INK)
    cput(c, disc, x, y, 0.92)
    cput(c, track, x, y)
    if frac > 0:
        a = np.zeros_like(m)
        cv2.ellipse(a, (o, o), (r, r), -90, 0, 360 * min(frac, 1), 1, 14, cv2.LINE_AA)
        cput(c, np.dstack([np.ones(a.shape + (3,), np.float32) * col, a]), x, y)
    cput(c, text(label, 'pb', 54, tuple(col)), x, y - 6)
    if sub:
        cput(c, text(sub, 'pbo', 17, tuple(SLATE), 0.12), x, y + 42)


def stamp_x(c, a=0.55):
    m = np.zeros((H, W), np.float32)
    cv2.line(m, (PX - 200, PY - 290), (PX + 200, PY + 290), 1, 40, cv2.LINE_AA)
    cv2.line(m, (PX + 200, PY - 290), (PX - 200, PY + 290), 1, 40, cv2.LINE_AA)
    c[:] = c * (1 - m[..., None] * a) + RED[None, None] * m[..., None] * a


def bzzz(c, y=1250):
    t = text('BZZZ', 'pb', 170, tuple(RED), 0.04)
    o = text('BZZZ', 'pb', 170, tuple(WHITE), 0.04)
    o = cv2.dilate(o, np.ones((13, 13), np.uint8))
    o[..., :3] = WHITE
    t = rot(t, 7)
    o = rot(o, 7)
    cput(c, o, 540, y)
    cput(c, t, 540, y)


def headline(c, lines, y0=150, gap=12):
    y = y0
    for ln, size, col, w in lines:
        t = text(ln, w, size, tuple(col), 0.0)
        shadow(c, t, 540, y + t.shape[0] / 2, 14, 0.6, 6)
        cput(c, t, 540, y + t.shape[0] / 2)
        y += t.shape[0] + gap
    return y


def contestant_tag(c, n, y=110):
    p = HC.pill(f'CONTESTANT {n}', WHITE, hx('#2A2F35'), 26, 'pbo', 26, 12, 0.16)
    cput(c, p, 540, y)


def confetti(c, n=170, seed=5, y_max=1580, gold=True):
    rng = np.random.default_rng(seed)
    cols = [LIME, GREEN, WHITE, GOLD] if gold else [LIME, GREEN, WHITE]
    for i in range(n):
        w, h = int(rng.uniform(12, 26)), int(rng.uniform(22, 44))
        col = cols[rng.integers(len(cols))]
        sp = rrect(w, h, 3, col * rng.uniform(0.75, 1.0))
        sp = rot(sp, rng.uniform(0, 180))
        x, y = rng.uniform(0, W), rng.uniform(60, y_max)
        if abs(x - PX) < 250 and PY - 480 < y < PY + 480 and rng.random() < 0.7:
            continue
        cput(c, sp, x, y)


def finish(c, seed=0):
    vignette(c)
    grain(c, seed)
    return np.clip(c, 0, 1)


def to8(c):
    return (np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)


# ------------------------------------------------------------------ scenes
def scene1():
    c = stage(k=1.15)
    place_phone(c, None)
    desk(c, ['off'] * 3)
    y = headline(c, [('Your post has', 58, WHITE, 'px')], 78)
    y = headline(c, [('1.7 seconds', 120, LIME, 'pb')], y - 8)
    headline(c, [('to pass this audition.', 58, WHITE, 'px')], y - 12)
    timer(c, 925, 560, 1.0, '1.7', LIME, 'SECONDS')
    cput(c, text('Average time on a mobile feed post (Meta research)', 'pm', 22, tuple(SLATE)), 540, 1560)
    return finish(c, 1)


def reject(n, kind, q, seed, flick=False):
    c = stage(col=hx('#FF6B6B') * 0.9 + 0.1, k=1.0)
    place_phone(c, kind, tilt=-3 if n == 2 else 2, dim=0.15)
    stamp_x(c)
    bzzz(c, 1505)
    desk(c, ['x'] * 3, flick)
    contestant_tag(c, n, 112)
    headline(c, [(q, 60, WHITE, 'px')], 170)
    timer(c, 925, 600, 0.0, '0.0', RED, 'SCROLLED')
    return finish(c, seed)


def scene2():
    return reject(1, 'blur', 'Blurry photo?', 2)


def scene3():
    return reject(2, 'template', 'Same template as everyone?', 3)


def scene4():
    return reject(3, 'tags', '30 hashtags, nothing to say?', 4, flick=True)


def scene5():
    c = stage(col=LIME * 0.8 + 0.2, k=1.35, width=0.24)
    # golden buzzer burst behind the phone
    burst = np.exp(-(((XX - PX) / 520) ** 2 + ((YY - PY) / 620) ** 2))
    add_light(c, burst, GOLD, 0.35)
    ang = np.arctan2(YY - PY, XX - PX)
    rays = (np.cos(ang * 18) > 0.7) * np.exp(-np.hypot(XX - PX, YY - PY) / 700)
    add_light(c, rays.astype(np.float32), LIME, 0.22)
    confetti(c, 150, 7, 1560)
    place_phone(c, 'hulk')
    # reactions popping around the post
    for (x, y, t, e) in [(165, 700, 'need these', '😍'), (915, 960, 'ordering now', '🙌'), (160, 1330, 'see you at 7', '🥐')]:
        tt = text(t, 'psb', 26, tuple(INK))
        ic = emoji(e, 40)
        b = rrect(tt.shape[1] + ic.shape[1] + 60, 72, 36, WHITE)
        paste(b, ic, 20, 36 - ic.shape[0] / 2)
        paste(b, tt, 32 + ic.shape[1], 36 - tt.shape[0] / 2)
        shadow(c, b, x, y, 14, 0.5, 8)
        cput(c, b, x, y)
    hb = rrect(150, 72, 36, RED)
    paste(hb, heart(36, WHITE, True), 22, 18)
    paste(hb, text('+1k', 'pb', 28, tuple(WHITE)), 66, 18)
    cput(c, hb, 890, 1250)
    desk(c, ['ok'] * 3)
    timer(c, 925, 600, 1.0, '8.0s', LIME, 'WATCHING')
    t = text('GOLDEN BUZZER', 'pb', 96, tuple(INK), 0.02)
    b = rrect(t.shape[1] + 80, t.shape[0] + 40, (t.shape[0] + 40) // 2, GOLD)
    paste(b, t, 40, 20)
    b = rot(b, -4)
    shadow(c, b, 540, 210, 20, 0.6, 10)
    cput(c, b, 540, 210)
    t = text('Stopped the scroll. Kept them watching. Got the enquiry.', 'psb', 28, tuple(WHITE))
    cput(c, rrect(t.shape[1] + 56, t.shape[0] + 26, (t.shape[0] + 26) // 2, INK), 540, 1530, 0.85)
    cput(c, t, 540, 1530)
    return finish(c, 5)


def scene6():
    c = stage(col=LIME * 0.7 + 0.3, k=0.9, width=0.26)
    confetti(c, 90, 11, 1900)
    c *= 0.55
    y = headline(c, [('We make posts', 92, WHITE, 'pb'), ('that pass', 92, WHITE, 'pb'), ('the audition.', 92, LIME, 'pb')], 470, 6)
    chips = [('Scroll-stopping hooks', 'star'), ('Reels', 'arrow'), ('Ads that convert', 'diag')]
    yy = y + 80
    for t, ic in chips:
        p = HC.pill(t, INK, LIME, 40, 'pbo', 36, 20, 0.02, 'tick')
        shadow(c, p, 540, yy, 16, 0.5, 8)
        cput(c, p, 540, yy)
        yy += p.shape[0] + 26
    cput(c, HC.logo_pill(300), 540, 170)
    desk(c, ['ok'] * 3)
    return finish(c, 6)


def scene7():
    c = np.ones((H, W, 3), np.float32) * LIME
    g = np.exp(-(((XX - 540) / 700) ** 2 + ((YY - 700) / 900) ** 2))
    c = c * (0.9 + 0.12 * g[..., None])
    confetti(c, 60, 13, 1900, gold=False)
    c[:] = c * 0.35 + LIME * 0.65
    cput(c, HC.logo_pill(420), 540, 420)
    y = 640
    for ln, col in [('Want yours to', INK), ('make it through?', INK)]:
        t = text(ln, 'pb', 96, tuple(col))
        cput(c, t, 540, y)
        y += t.shape[0] + 4
    t = text('DM us “AUDITION”', 'pb', 58, tuple(LIME), 0.02)
    b = rrect(t.shape[1] + 120, 140, 70, INK)
    paste(b, t, 60, 70 - t.shape[0] / 2)
    shadow(c, b, 540, y + 140, 22, 0.35, 14)
    cput(c, b, 540, y + 140)
    cput(c, text('hulkmarketing.co.uk', 'pbo', 44, tuple(INK)), 540, y + 300)
    cput(c, buzzer('ok', 110), 540, 1600)
    grain(c, 7, 0.015)
    return np.clip(c, 0, 1)


SCENES = [scene1, scene2, scene3, scene4, scene5, scene6, scene7]

if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:]] or range(1, 8)
    for i in which:
        Image.fromarray(to8(SCENES[i - 1]())).save(f'{OUT}/scene_{i}.jpg', quality=93)
        print('scene', i)
    ims = [Image.open(f'{OUT}/scene_{i}.jpg').resize((360, 640), Image.LANCZOS) for i in range(1, 8)
           if os.path.exists(f'{OUT}/scene_{i}.jpg')]
    sheet = Image.new('RGB', (360 * 4 + 50, 640 * 2 + 30), (16, 18, 21))
    for k, im in enumerate(ims):
        sheet.paste(im, (10 + (k % 4) * 370, 10 + (k // 4) * 650))
    sheet.save(f'{OUT}/scenes_sheet.jpg', quality=90)
