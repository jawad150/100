"""Hulk Marketing reel "Your business tarot for 2027" - 1080x1920, 30 fps, 30 s, drawn in code (0 credits).
Uses the scene builders in scenes_tarot.py. Audio: workspace_tarot/audio/mix.wav (music_tarot.py + mix_tarot.py voiceover).
python reel_tarot.py            -> reel/hulk_marketing/business_tarot/hulk_marketing_business_tarot.mp4
python reel_tarot.py still t..  -> scratch stills at the given times"""
import os, sys, math, functools, subprocess, importlib.util
import numpy as np
import cv2
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('st', os.path.join(HERE, 'scenes_tarot.py'))
ST = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ST)
ROOT, WS = ST.ROOT, ST.WS
W, H, FPS, DUR = 1080, 1920, 30, 30.0
NF = int(DUR * FPS)
LIME, GOLD, GREEN, WHITE, OFF, INK = ST.LIME, ST.GOLD, ST.GREEN, ST.WHITE, ST.OFF, ST.INK
paste, rotate, shadow, put_add, glow_of, text = ST.paste, ST.rotate, ST.shadow, ST.put_add, ST.glow_of, ST.text
OUTDIR = f'{ROOT}/reel/hulk_marketing/business_tarot'
AUDIO = f'{WS}/audio/mix.wav'


# ------------------------------------------------------------------ easing
def clamp(x):
    return min(1.0, max(0.0, x))


def prog(t, t0, d):
    return clamp((t - t0) / d)


def e_out(x):
    return 1 - (1 - clamp(x)) ** 3


def e_in(x):
    return clamp(x) ** 3


def e_io(x):
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x


def e_back(x, k=1.6):
    x = clamp(x) - 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


def lerp(a, b, k):
    return a + (b - a) * k


def noise1(t, seed):
    """smooth 1-d noise in about [-1, 1]"""
    return (math.sin(t * 7.1 + seed) * 0.5 + math.sin(t * 13.7 + seed * 2.3) * 0.3 + math.sin(t * 23.3 + seed * 0.7) * 0.2)


# ------------------------------------------------------------------ plates (built once)
def falloff(x, y, r):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (r * r) * 2.2)


def ball_base(c, x, y, R, power):
    """everything of the crystal ball except the glass sprite (light pool, stand, contact shadow)"""
    ST.add_light(c, x, y + R * 0.2, R * 3.2, LIME, 0.10 * power)
    cv2.ellipse(c, (int(x), int(y + R * 0.12)), (int(R * 1.12), int(R * 1.12)), 0, 0, 360, tuple(float(v) for v in ST.GOLD_D), int(R * 0.07), cv2.LINE_AA)
    cv2.ellipse(c, (int(x), int(y + R * 0.12)), (int(R * 1.12), int(R * 1.12)), 0, 200, 340, tuple(float(v) for v in GOLD * 0.9), int(R * 0.03), cv2.LINE_AA)
    yy, xx = np.mgrid[-R:R, -R:R].astype(np.float32)
    a = np.clip((1 - np.sqrt(xx ** 2 + yy ** 2) / R) * R * 0.8, 0, 1)
    shadow(c, np.dstack([np.zeros(a.shape + (3,), np.float32), a]), x - R, y - R, blur=R * 0.16, op=0.7, dy=R * 0.14)
    return c


@functools.lru_cache(None)
def plates():
    p1 = ST.set_table()
    ball_base(p1, 540, 1560, 165, 1.0)
    ST.coin(p1, 840, 1420, 30, 0.95, 20)
    ST.coin(p1, 890, 1470, 26, 0.9, -30)
    ST.coin(p1, 205, 1480, 28, 0.92, 50)
    f1 = falloff(70, 1290, 560) + falloff(1010, 1660, 520)
    p4 = ST.table().copy()
    ST.candle(p4, 70, 1290, R=78)
    ST.add_light(p4, 540, 1060, 900, LIME, 0.16)
    ball_base(p4, 540, 1080, 400, 1.3)
    f4 = falloff(70, 1290, 560)
    p6 = ST.set_table()
    ST.darken(p6, 0.62, blur=4)
    ST.add_light(p6, 540, 620, 600, LIME, 0.12)
    return p1, f1, p4, f4, p6


@functools.lru_cache(None)
def burst_map():
    m = np.zeros((2400, 2400), np.float32)
    cx = cy = 1200
    n = 28
    for i in range(n):
        a = i / n * 2 * math.pi
        w = 0.045
        pts = np.array([[cx, cy], [cx + 1200 * math.cos(a - w), cy + 1200 * math.sin(a - w)],
                        [cx + 1200 * math.cos(a + w), cy + 1200 * math.sin(a + w)]], np.int32)
        cv2.fillPoly(m, [pts], 1.0, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 12)
    yy, xx = np.mgrid[0:2400, 0:2400].astype(np.float32)
    return m * np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (900 * 0.55) ** 2))


def add_burst(c, x, y, ang, k):
    if k <= 0:
        return c
    M = cv2.getRotationMatrix2D((1200, 1200), ang, 1.0)
    M[0, 2] += x - 1200
    M[1, 2] += y - 1200
    b = cv2.warpAffine(burst_map(), M, (W, H))
    c += b[..., None] * LIME * 0.55 * k
    return c


# ------------------------------------------------------------------ crystal ball glass
@functools.lru_cache(None)
def ball_static(R):
    yy, xx = np.mgrid[-R:R, -R:R].astype(np.float32)
    rr = np.sqrt(xx ** 2 + yy ** 2) / R
    a = np.clip((1 - rr) * R * 0.8, 0, 1)
    body = ST.INK2[None, None] * (0.6 + 0.6 * (1 - rr[..., None]))
    fres = np.clip((rr - 0.82) / 0.18, 0, 1)[..., None] ** 2
    hl = np.exp(-(((xx + R * 0.38) / (R * 0.20)) ** 2 + ((yy + R * 0.42) / (R * 0.12)) ** 2))[..., None]
    hl2 = np.exp(-(((xx - R * 0.45) / (R * 0.09)) ** 2 + ((yy - R * 0.5) / (R * 0.05)) ** 2))[..., None]
    return a, body, fres, hl, hl2


def ball_spr(R, ang, power):
    a, body, fres, hl, hl2 = ball_static(R)
    m0 = ST.mist(R)
    M = cv2.getRotationMatrix2D((R, R), ang, 1.0)
    m1 = cv2.warpAffine(m0, M, (2 * R, 2 * R), borderMode=cv2.BORDER_REFLECT)
    M2 = cv2.getRotationMatrix2D((R, R), -ang * 0.6 + 40, 1.0)
    m2 = cv2.warpAffine(ST.mist(R, 5, -2.0), M2, (2 * R, 2 * R), borderMode=cv2.BORDER_REFLECT)
    m = np.clip(m1 * 0.75 + m2 * 0.45, 0, 1)[..., None]
    col = body * (1 - m * 0.9) + LIME * m * 1.1 * power + WHITE * (m ** 3) * 0.5 * power
    col = col * (1 - fres * 0.5) + ST.hx('#C9FFB0') * fres * 0.35
    col = col + ST.hx('#FFF1D6') * hl * 0.85 + WHITE * hl2 * 0.4
    return np.dstack([np.clip(col, 0, 1), a])


# ------------------------------------------------------------------ cards
CARDS = {'A': ST.card_ghost, 'B': ST.card_boost, 'C': ST.card_hulk}
SLOTS = {'A': (262, 1000, 7.0, 0.49), 'B': (540, 980, 0.0, 0.49), 'C': (818, 1000, -7.0, 0.49)}


def card_view(face, p, deg, sc):
    """p: 0 = back up, 1 = face up (flip around the vertical axis)"""
    sx = abs(math.cos(math.pi * clamp(p)))
    spr = ST.card_back() if p < 0.5 else face
    w = max(2, int(ST.CARD_W * sc * max(sx, 0.02)))
    h = int(ST.CARD_H * sc * (1 + 0.07 * math.sin(math.pi * clamp(p))))
    s = cv2.resize(spr, (w, h), interpolation=cv2.INTER_AREA)
    if 0 < p < 1:
        s = s.copy()
        s[..., :3] *= 0.65 + 0.35 * sx
    if abs(deg) > 1e-3:
        s = rotate(s, deg)
    return s


def draw_card(c, s, x, y, a=1.0, glow=None, glow_k=0.0, sh=True):
    X, Y = x - s.shape[1] / 2, y - s.shape[0] / 2
    if glow is not None and glow_k > 0:
        g, pad = glow_of(s, 40, glow, 0.8)
        put_add(c, g, X - pad, Y - pad, glow_k)
    if sh:
        shadow(c, s, X, Y, blur=24, op=0.7 * a, dy=24)
    paste(c, s, X, Y, a)


# ------------------------------------------------------------------ type (pre-rendered line sprites)
@functools.lru_cache(None)
def line_spr(words, size):
    lh = text('Ag', 'pb', size, (1, 1, 1)).shape[0]
    c4 = np.zeros((int(lh * 1.5) + 60, W, 4), np.float32)
    ST.headline(c4, [list(words)], 30, size=size)
    return c4, lh


@functools.lru_cache(None)
def kicker_spr(s, col):
    c4 = np.zeros((120, W, 4), np.float32)
    y1 = ST.kicker(c4, s, 20, col=np.array(col, np.float32))
    return c4, y1 - 20


def pop(c, spr, y, t, t0, t_out=None, dur=0.45):
    """slide-up + scale pop; y is the sprite's top"""
    k = prog(t, t0, dur)
    if k <= 0:
        return
    a = e_out(k)
    s = 0.92 + 0.08 * e_back(k, 1.4)
    dy = (1 - e_out(k)) * 36
    if t_out is not None:
        ko = prog(t, t_out, 0.3)
        a *= 1 - ko
        dy -= e_in(ko) * 30
    if a <= 0.01:
        return
    sp = spr
    if abs(s - 1) > 1e-3:
        h, w = spr.shape[:2]
        sp = cv2.resize(spr, (int(w * s), int(h * s)), interpolation=cv2.INTER_LINEAR)
    paste(c, sp, W / 2 - sp.shape[1] / 2, y + spr.shape[0] / 2 - sp.shape[0] / 2 + dy, a)


def block(c, t, kick, kick_col, lines, size, y0, times, t_out):
    """kicker + headline lines with staggered pops; returns bottom y"""
    y = y0
    if kick:
        ks, kh = kicker_spr(kick, tuple(float(v) for v in kick_col))
        pop(c, ks, y - 20, t, times[0], t_out)
        y += kh + 22
        times = times[1:]
    for k, ln in enumerate(lines):
        sp, lh = line_spr(tuple(ln), size)
        pop(c, sp, y - 30, t, times[k], t_out)
        y += lh * 1.08
    return y


# ------------------------------------------------------------------ sparkles
@functools.lru_cache(None)
def spark(r, col):
    from PIL import Image, ImageDraw
    m = Image.new('L', (int(r * 4), int(r * 4)), 0)
    ST.star4(ImageDraw.Draw(m), r * 2, r * 2, r, 255, 0.16)
    s = ST.spr_from(np.asarray(m, np.float32) / 255, np.array(col, np.float32))
    g, pad = glow_of(s, r * 0.5, np.array(col, np.float32), 1.0)
    return s, g, pad


def twinkle(c, pts, col, t, k=1.0, seed=0):
    for i, (x, y, r) in enumerate(pts):
        tw = 0.55 + 0.45 * math.sin(t * (2.2 + 0.4 * i) + i * 1.7 + seed)
        kk = k * tw
        if kk <= 0.02:
            continue
        rr = max(4, int(r * (0.8 + 0.3 * tw)))
        s, g, pad = spark(rr, tuple(float(v) for v in col))
        put_add(c, g, x - rr * 2 - pad, y - rr * 2 - pad, 0.8 * kk)
        paste(c, s, x - rr * 2, y - rr * 2, min(1, kk))


# ------------------------------------------------------------------ helpers
def soft_blur(c, d):
    """darken + blur by amount d (0..1), like the reveal stills (blur 6, x0.5)"""
    if d <= 0:
        return c
    sm = cv2.resize(c, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    sm = cv2.GaussianBlur(sm, (0, 0), 3 * d + 0.01)
    b = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR) * (1 - 0.5 * d)
    return b


def zoom(c, s, cx, cy):
    if abs(s - 1) < 1e-4:
        return c
    M = np.array([[s, 0, cx - s * cx], [0, s, cy - s * cy]], np.float32)
    return cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


GRAIN = [np.random.default_rng(i).standard_normal((H, W)).astype(np.float32)[..., None] * 0.012 for i in range(6)]

# ------------------------------------------------------------------ timeline
T_DEAL = [0.15, 0.33, 0.51]
T_A0, T_A1 = 4.2, 5.2          # ghost: lift + flip
T_AX = 9.6                     # ghost leaves
T_B0, T_B1 = 9.85, 10.95       # boost: lift + flip + turn upside down
T_BX = 15.0                    # boost leaves
T_Z0, T_Z1 = 15.3, 16.2        # zoom into the ball
T_C0, T_C1 = 19.4, 20.4        # hulk: lift + flip
T_FLASH = 20.35
T_E0, T_E1 = 24.6, 25.4        # end card


def bg_table(t):
    p1, f1, _, _, _ = plates()
    c = p1.copy()
    c += f1[..., None] * ST.hx('#FF9A3C') * 0.05 * noise1(t, 1.0)
    spr = ball_spr(165, -t * 14, 1.0)
    paste(c, spr, 540 - 165, 1560 - 165)
    # resting cards on the table
    for key in 'ABC':
        x, y, deg, sc = SLOTS[key]
        if key == 'A' and t >= T_A0:
            continue
        if key == 'B' and t >= T_B0:
            continue
        i = 'ABC'.index(key)
        k = e_out(prog(t, T_DEAL[i], 0.6))
        if k <= 0:
            continue
        kk = e_back(prog(t, T_DEAL[i], 0.6), 0.9)
        xx = lerp(540 + (i - 1) * 140, x, kk)
        yy = lerp(2350, y, kk)
        dd = lerp((i - 1) * -28, deg, kk)
        s = card_view(None, 0, dd, sc)
        draw_card(c, s, xx, yy)
    if t < 4.2:
        c = zoom(c, 1 + 0.035 * e_io(t / 4.2), 540, 1000)
    return c


def bg_ball(t):
    _, _, p4, f4, _ = plates()
    c = p4.copy()
    c += f4[..., None] * ST.hx('#FF9A3C') * 0.05 * noise1(t, 2.0)
    spin = 18 * t + 40 * e_in(prog(t, 17.0, 3.4)) * 3
    power = 1.3 + 0.5 * e_in(prog(t, 17.0, 3.3))
    spr = ball_spr(400, -spin, power)
    paste(c, spr, 540 - 400, 1080 - 400)
    twinkle(c, [(220, 830, 18), (880, 900, 14), (820, 1420, 20), (250, 1350, 12)], LIME, t, 1.0)
    return c


def frame(t):
    _, _, _, _, p6 = plates()
    # ---------------- background
    if t < T_Z0:
        c = bg_table(t)
        d = e_io(prog(t, T_A0, 0.7))
        c = soft_blur(c, d) if d > 0 else c
    elif t < T_E0:
        c = bg_ball(t)
        if t < T_Z1:                                           # zoom from the table into the ball
            k = e_io(prog(t, T_Z0, T_Z1 - T_Z0))
            old = soft_blur(bg_table(t), 1.0)
            old = zoom(old, 1 + 1.6 * e_in(k), 540, 1560)
            c = zoom(c, lerp(0.8, 1.0, e_out(k)), 540, 1080)
            c = old * (1 - k) + c * k
        d = e_io(prog(t, T_C0, 0.7))
        if d > 0:
            c = soft_blur(c, d)
    else:
        k = e_io(prog(t, T_E0, T_E1 - T_E0))
        if k < 1:
            old = soft_blur(bg_ball(t), 1.0)
            c = old * (1 - k) + p6 * k
        else:
            c = p6.copy()
    # ---------------- lights behind the hero card
    if T_A0 < t < T_B1 + 4:
        kA = e_io(prog(t, T_A0 + 0.6, 0.6)) * (1 - e_io(prog(t, T_AX, 0.4)))
        kB = e_io(prog(t, T_B0 + 0.8, 0.6)) * (1 - e_io(prog(t, T_BX, 0.4)))
        k = max(kA, kB)
        if k > 0:
            ST.add_light(c, 540, 1030, 560, GOLD, 0.16 * k)
    kburst = e_out(prog(t, T_FLASH - 0.05, 0.4)) * (1 - e_io(prog(t, T_E0, 0.8)))
    if kburst > 0:
        ST.add_light(c, 540, 1110, 700, LIME, 0.35 * kburst)
        add_burst(c, 540, 1110, t * 5, kburst)
    if t >= T_E0:
        ke = e_io(prog(t, T_E0 + 0.3, 0.8))
        if ke > 0:
            ST.add_light(c, 540, 620, 600, LIME, 0.08 * ke)

    # ---------------- cards
    # A: ghost
    if T_A0 <= t:
        k = e_io(prog(t, T_A0, T_A1 - T_A0))
        p = e_io(prog(t, T_A0 + 0.15, 0.7))
        x0, y0, d0, s0 = SLOTS['A']
        x, y, deg, sc = lerp(x0, 540, k), lerp(y0, 1030, k) - math.sin(math.pi * k) * 60, lerp(d0, 0, k), lerp(s0, 0.92, k)
        y += 6 * math.sin((t - T_A1) * 1.6) * e_io(prog(t, T_A1, 0.5))
        ko = e_in(prog(t, T_AX, 0.6))
        x, y, deg = lerp(x, -420, ko), lerp(y, 1150, ko), lerp(deg, -25, ko)
        if t >= T_E0:
            ke = e_back(prog(t, T_E0 + 0.1, 0.8), 1.0)
            x, y, deg, sc = lerp(-420, 300, ke), lerp(1150, 640, ke), lerp(-25, -10, ke), lerp(0.92, 0.42, e_out(prog(t, T_E0 + 0.1, 0.8)))
        if x > -400:
            gk = 0.45 * e_io(prog(t, T_A0 + 0.6, 0.5)) * (1 - ko) if t < T_E0 else 0
            draw_card(c, card_view(CARDS['A'](), p, deg, sc), x, y, glow=GOLD, glow_k=gk)
    # B: boost (turns upside down while it flips)
    if T_B0 <= t:
        k = e_io(prog(t, T_B0, T_B1 - T_B0))
        p = e_io(prog(t, T_B0 + 0.15, 0.8))
        x0, y0, d0, s0 = SLOTS['B']
        x, y, sc = lerp(x0, 540, k), lerp(y0, 1030, k) - math.sin(math.pi * k) * 60, lerp(s0, 0.92, k)
        deg = 180 * e_io(prog(t, T_B0 + 0.25, 0.85))
        y += 6 * math.sin((t - T_B1) * 1.6) * e_io(prog(t, T_B1, 0.5))
        ko = e_in(prog(t, T_BX, 0.6))
        x, y, deg = lerp(x, 1500, ko), lerp(y, 1150, ko), lerp(deg, 200, ko)
        if t >= T_E0:
            ke = e_back(prog(t, T_E0 + 0.2, 0.8), 1.0)
            x, y, deg, sc = lerp(1500, 780, ke), lerp(1150, 640, ke), lerp(200, 190, ke), lerp(0.92, 0.42, e_out(prog(t, T_E0 + 0.2, 0.8)))
        if x < 1480:
            gk = 0.45 * e_io(prog(t, T_B0 + 0.8, 0.5)) * (1 - ko) if t < T_E0 else 0
            draw_card(c, card_view(CARDS['B'](), p, deg, sc), x, y, glow=GOLD, glow_k=gk)
    # C: the hulk
    if t < T_Z0:
        pass                                                   # still resting on the table (drawn in bg_table)
    else:
        kin = e_out(prog(t, T_Z0 + 0.6, 0.7))
        x, y, deg, sc, p = 540, lerp(2350, 1730, kin), -4, 0.62, 0.0
        if t >= T_C0:
            k = e_io(prog(t, T_C0, T_C1 - T_C0))
            p = e_io(prog(t, T_C0 + 0.3, 0.65))
            y, deg, sc = lerp(1730, 1110, k) - math.sin(math.pi * k) * 80, lerp(-4, 0, k), lerp(0.62, 0.86, k)
            y += 6 * math.sin((t - T_C1) * 1.6) * e_io(prog(t, T_C1, 0.5))
        if t >= T_E0:
            ke = e_io(prog(t, T_E0, 0.8))
            y, sc = lerp(1110, 610, ke), lerp(0.86, 0.5, ke)
        gk = 0.9 * e_out(prog(t, T_FLASH - 0.1, 0.4)) * (1 - 0.3 * e_io(prog(t, T_E0, 0.8)))
        gk *= 0.85 + 0.15 * math.sin(t * 3.0)
        draw_card(c, card_view(CARDS['C'](), p, deg, sc), x, y, glow=LIME, glow_k=gk)

    # ---------------- sparkles at reveals
    for tr, col, pts in ((T_A0 + 0.75, GOLD, [(300, 700, 16), (790, 760, 12), (260, 1320, 12), (820, 1290, 18)]),
                         (T_B0 + 0.95, GOLD, [(310, 690, 12), (780, 740, 16), (250, 1330, 16), (840, 1300, 12)])):
        kk = math.sin(math.pi * prog(t, tr, 1.4))
        if kk > 0:
            twinkle(c, pts, col, t * 3, kk)
    if T_FLASH - 0.1 < t < T_E0 + 0.6:
        kk = e_out(prog(t, T_FLASH, 0.5)) * (1 - e_io(prog(t, T_E0, 0.6)))
        twinkle(c, [(150, 760, 22), (930, 820, 18), (120, 1300, 14), (960, 1250, 24), (860, 1580, 12), (210, 1560, 16)], LIME, t, kk, 2)

    # ---------------- type
    block(c, t, 'A READING FOR YOUR BUSINESS', GOLD,
          [[('Your', False), ('business', False)], [('tarot', False), ('for', False), ('2027', True)]], 112, 250, [0.45, 0.7, 0.95], 3.9)
    block(c, t, 'I  ·  THE GHOST  ·  UPRIGHT', GOLD,
          [[('You', False), ('stopped', False), ('posting', False)], [('in', False), ('March.', True)]], 88, 200, [5.15, 6.45, 7.55], 9.3)
    block(c, t, 'II  ·  THE BOOST BUTTON  ·  REVERSED', GOLD,
          [[('Money', False), ('was', False), ('spent.', False)], [('Nobody', True), ('saw', True), ('it.', True)]], 88, 200, [10.9, 12.35, 13.85], 14.75)
    block(c, t, 'THE FINAL CARD', LIME,
          [[('One', False), ('card', False), ('left.', False)], [('It', False), ('changes', False)], [('everything.', True)]], 96, 230,
          [15.95, 16.15, 17.55, 18.5], 19.2)
    block(c, t, 'III  ·  THE HULK  ·  UPRIGHT', LIME,
          [[('A', False), ('year', False), ('of', False), ('the', False)], [('right', True), ('customers', True)], [('finding', False), ('you.', False)]], 78, 200,
          [20.65, 21.35, 22.3, 23.8], 24.45)
    y = block(c, t, None, None,
              [[('Don’t', False), ('like', False), ('your', False), ('reading?', False)], [('Change', False), ('it.', True)]], 74, 980,
              [25.45, 26.8], None)
    end_cta(c, t, y)

    # ---------------- flash + grain
    kf = math.exp(-max(0.0, t - T_FLASH) / 0.18) if t >= T_FLASH - 0.06 else 0
    if t < T_FLASH:
        kf *= prog(t, T_FLASH - 0.06, 0.06)
    if kf > 0.005:
        c += (LIME * 0.6 + WHITE * 0.4) * 0.42 * kf
    c = c + GRAIN[int(t * FPS) % len(GRAIN)]
    return np.clip(c, 0, 1)


@functools.lru_cache(None)
def cta_layer():
    c4 = np.zeros((H, W, 4), np.float32)
    return c4


@functools.lru_cache(None)
def pill_spr():
    c4 = np.zeros((420, W, 4), np.float32)
    ST.cta_pill(c4, 210)
    return c4


def end_cta(c, t, y):
    k = prog(t, 27.6, 0.5)
    if k > 0:
        sp = pill_spr()
        s = 0.6 + 0.4 * e_back(k, 2.2)
        pulse = 1 + 0.025 * math.sin((t - 28.1) * 4.0) * e_io(prog(t, 28.1, 0.4))
        s *= pulse
        h, w = sp.shape[:2]
        ss = cv2.resize(sp, (int(w * s), int(h * s)), interpolation=cv2.INTER_LINEAR)
        paste(c, ss, W / 2 - ss.shape[1] / 2, y + 120 - ss.shape[0] / 2, e_out(k))
    u = text('hulkmarketing.co.uk/audit/', 'psb', 40, tuple(OFF), 0.01)
    k = e_out(prog(t, 27.95, 0.4))
    if k > 0:
        paste(c, u, W / 2 - u.shape[1] / 2, y + 230 + (1 - k) * 20, k)
    lg = ST.logo(430)
    k = e_out(prog(t, 28.2, 0.5))
    if k > 0:
        paste(c, lg, W / 2 - lg.shape[1] / 2, y + 330 + (1 - k) * 20, k)


# ------------------------------------------------------------------ render
def render(i):
    c = frame(i / FPS)
    return (c * 255 + 0.5).astype(np.uint8).tobytes()


def warm():
    plates()
    burst_map()
    for k in 'ABC':
        CARDS[k]()
    ST.card_back()


if __name__ == '__main__':
    os.makedirs(OUTDIR, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        from PIL import Image
        warm()
        d = '/tmp/claude-0/s/635449166205/scratchpad/tarot_stills'
        os.makedirs(d, exist_ok=True)
        for ts in sys.argv[2:]:
            Image.fromarray((frame(float(ts)) * 255 + 0.5).astype(np.uint8)).save(f'{d}/t{float(ts):05.2f}.jpg', quality=90)
        raise SystemExit
    warm()
    out = f'{OUTDIR}/hulk_marketing_business_tarot.mp4'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if os.path.exists(AUDIO):
        cmd += ['-i', AUDIO, '-c:a', 'aac', '-b:a', '192k', '-shortest']
    cmd += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4) as pool:
        for k, buf in enumerate(pool.imap(render, range(NF), chunksize=6)):
            pr.stdin.write(buf)
            if k % 150 == 0:
                print('frame', k, flush=True)
    pr.stdin.close()
    pr.wait()
    print('wrote', out)
