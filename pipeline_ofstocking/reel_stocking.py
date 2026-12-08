"""Organic Fostering reel "The Extra Stocking" - 1080x1920, 30 fps, 34 s.
Seven stills (scenes_stocking.py plates) brought to life: slow camera moves, a live tap on the phone, firelight and
fairy-light twinkle, animated captions, crossfades and an animated plum end card. Audio: mix_stocking.py
(voiceover over the music-box Silent Night bed from music_stocking.py). python reel_stocking.py [still t out.jpg]"""
import os, sys, subprocess, importlib.util
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('sc', os.path.join(HERE, 'scenes_stocking.py'))
SC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(SC)
R, CT, PW = SC.R, SC.CT, SC.PW
text, paste, rrect, hx, trim = SC.text, SC.paste, SC.rrect, SC.hx, SC.trim
PLUM, MAG, ORANGE, GREEN, PEACH, BLUSH, WHITE = SC.PLUM, SC.MAG, SC.ORANGE, SC.GREEN, SC.PEACH, SC.BLUSH, SC.WHITE
W, H, FPS, DUR = 1080, 1920, 30, 34.0
OUTDIR = f'{ROOT}/reel/organic_fostering/extra_stocking'
AUDIO = f'{ROOT}/workspace_stocking/audio/mix.wav'
XF = 0.5                                     # crossfade length


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** 3


def ease_back(x, k=1.6):
    x = np.clip(x, 0, 1) - 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


# ------------------------------------------------------------------ plates and their life
def twinkle_maps(a, seed, thr=0.18, ymax=None):
    """Small bright spots (fairy lights) -> per-pixel alpha and a random phase per light."""
    lum = a.mean(2)
    th = cv2.morphologyEx(lum, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    m = ((th > thr) & (lum > 0.75)).astype(np.uint8)
    if ymax:
        m[ymax:] = 0
    n, lab = cv2.connectedComponents(m)
    ph = np.random.default_rng(seed).uniform(0, 2 * np.pi, n).astype(np.float32)
    phase = ph[lab]
    alpha = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 6) * 2.2
    phase = cv2.GaussianBlur(phase * m, (0, 0), 6) / np.maximum(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 6), 1e-4)
    return np.clip(alpha, 0, 1), phase


def fire_map(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = ((r > 0.75) & (g > 0.35) & (b < 0.45)).astype(np.float32)
    m[: a.shape[0] // 2] = 0
    core = cv2.GaussianBlur(m, (0, 0), 6)
    glow = cv2.GaussianBlur(m, (0, 0), 140)
    return core, glow / max(glow.max(), 1e-6)


class Plate:
    def __init__(self, a, twinkle=False, fire=False, seed=0, tw_ymax=None):
        self.a = a.astype(np.float32)
        h, w = a.shape[:2]
        self.K = max(W / w, H / h)
        self.tw = twinkle_maps(self.a, seed, ymax=tw_ymax) if twinkle else None
        self.fire = fire_map(self.a) if fire else None

    def at(self, t):
        a = self.a
        if self.tw is None and self.fire is None:
            return a
        a = a.copy()
        if self.tw is not None:
            al, ph = self.tw
            a *= (1 + 0.45 * al * np.sin(2 * np.pi * 0.7 * t + ph))[..., None]
        if self.fire is not None:
            core, glow = self.fire
            n1 = 0.5 * np.sin(2 * np.pi * 1.7 * t) + 0.3 * np.sin(2 * np.pi * 4.1 * t + 1.3) + 0.2 * np.sin(2 * np.pi * 7.3 * t + 0.4)
            a *= (1 + 0.10 * n1 * core + 0.06 * n1 * glow)[..., None]
        return a

    def view(self, t, z, cx, cy):
        """Camera: zoom z about source point (cx, cy), clamped so the frame stays inside the plate."""
        h, w = self.a.shape[:2]
        s = self.K * z
        hw, hh = W / 2 / s, H / 2 / s
        cx = float(np.clip(cx, hw, w - hw))
        cy = float(np.clip(cy, hh, h - hh))
        M = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
        return cv2.warpAffine(self.at(t), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# ------------------------------------------------------------------ overlays
def put_a(c, spr, x, y, a=1.0, sh=(14, 0.55, 5)):
    if a <= 0.003:
        return
    if sh:
        s = PW.soft_shadow(spr, sh[0], sh[1])
        paste(c, s, x - (s.shape[1] - spr.shape[1]) / 2, y - (s.shape[0] - spr.shape[0]) / 2 + sh[2], a)
    paste(c, spr, x, y, a)


def scaled(spr, k):
    if abs(k - 1) < 1e-3:
        return spr
    h, w = spr.shape[:2]
    return cv2.resize(spr, (max(1, int(w * k)), max(1, int(h * k))), interpolation=cv2.INTER_LINEAR)


PILLS = {k: SC.pill(k) for k in ('1 DECEMBER', 'EVENINGS', 'CHRISTMAS EVE', 'CHRISTMAS MORNING')}


def quote_sprites(lines, size):
    return [trim(text(ln, 'n900', size, tuple(WHITE if i == 0 else PEACH))) for i, ln in enumerate(lines)]


Q2 = quote_sprites(['“He’s going to love that.”'], 58)
Q4 = quote_sprites(['“You did one for me?”'], 66)
Q5 = quote_sprites(['“Course we did.', 'You’re here, aren’t you?”'], 62)


def show_pill(c, key, lt):
    p = PILLS[key]
    k = ease_out((lt - 0.3) / 0.5)
    put_a(c, p, (W - p.shape[1]) / 2, 150 + 18 * (1 - k), k, (12, 0.4, 5))


def show_quote(c, qs, lt, t0, y):
    for i, q in enumerate(qs):
        k = ease_out((lt - t0 - i * 0.55) / 0.6)
        put_a(c, q, (W - q.shape[1]) / 2, y + 26 * (1 - k), k, (16, 0.7, 5))
        y += q.shape[0] + 20


def grad(c, top, bot):
    SC.grad(c, top, bot)


def finish(c, t):
    """Shared look: soft vignette and fine grain."""
    c *= VIG
    g = GRAIN[int(t * FPS) % len(GRAIN)]
    c += g
    return c


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.22 * np.clip(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.72)) ** 2, 0, 1))[..., None]
GRAIN = [cv2.GaussianBlur(np.random.default_rng(i).normal(0, 0.012, (H, W)).astype(np.float32), (0, 0), 0.6)[..., None]
         for i in range(8)]


# ------------------------------------------------------------------ scenes (local time lt, scene length d)
def mv(a, b, x):
    return a + (b - a) * ease(x)


def s1(t, lt, d):
    p = P1b if lt >= 3.0 else P1a
    z = mv(1.0, 1.14, lt / d)
    c = p.view(t, z, mv(768, 1080, lt / d), mv(1360, 1640, lt / d))
    if 2.95 <= lt < 3.15:                                   # tap: brief cross-dissolve between the two screens
        k = (lt - 2.95) / 0.2
        c = P1a.view(t, z, mv(768, 1080, lt / d), mv(1360, 1640, lt / d)) * (1 - k) + c * k
    grad(c, 0.55, 0.0)
    show_pill(c, '1 DECEMBER', lt)
    return c


def s2(t, lt, d):
    c = P2.view(t, mv(1.03, 1.12, lt / d), mv(760, 820, lt / d), mv(1420, 1560, lt / d))
    grad(c, 0.55, 0.55)
    show_pill(c, 'EVENINGS', lt)
    show_quote(c, Q2, lt, 1.2, 1650)
    return c


def s3(t, lt, d):
    c = P3.view(t, mv(1.0, 1.10, lt / d), 768, mv(1400, 1150, lt / d))
    grad(c, 0.45, 0.0)
    show_pill(c, 'CHRISTMAS EVE', lt)
    return c


def s4(t, lt, d):
    c = P4.view(t, mv(1.0, 1.10, lt / d), mv(864, 700, lt / d), mv(1536, 1700, lt / d))
    grad(c, 0.45, 0.6)
    show_pill(c, 'CHRISTMAS MORNING', lt)
    show_quote(c, Q4, lt, 1.6, 1650)
    return c


def s5(t, lt, d):
    c = P5.view(t, mv(1.10, 1.0, lt / d), 768, mv(1300, 1360, lt / d))
    grad(c, 0.3, 0.65)
    show_quote(c, Q5, lt, 0.55, 1560)
    return c


def s6(t, lt, d):
    c = P6.view(t, mv(1.0, 1.16, lt / d), mv(768, 1000, lt / d), mv(1360, 1200, lt / d))
    grad(c, 0.4, 0.0)
    return c


# end card sprites
LOGO = R.logo_white(250)
END_LINES = [trim(text(ln, 'n900', 84, tuple(col))) for ln, col in
             (('This Christmas,', WHITE), ('a child is waiting', WHITE), ('for their name on', PEACH), ('the fireplace.', PEACH))]
ASK = trim(text('Could it be at yours?', 'n800', 46, tuple(WHITE)))
_bt = trim(text('Start your enquiry', 'n900', 40, tuple(WHITE)))
PILL = rrect(_bt.shape[1] + 90, 96, 48, MAG)
paste(PILL, _bt, 45, (96 - _bt.shape[0]) / 2)
NOOB = trim(text('It carries no obligation', 'n700', 28, tuple(BLUSH)))
CONTACT = trim(text('0161 241 1332  ·  organicfostering.co.uk', 'n800', 32, tuple(WHITE)))
FINE = [trim(text('You give the welcome. We support you with an allowance of £430.88 a week*', 'n700', 22, tuple(BLUSH))),
        trim(text('*For each child in your care, to help meet their everyday needs. £22,405.76 a year, based on', 'n700', 17,
                  tuple(BLUSH * 0.8 + PLUM * 0.2))),
        trim(text('continuous placements for 52 weeks at the same allowance rate.', 'n700', 17, tuple(BLUSH * 0.8 + PLUM * 0.2)))]
SPARK = np.random.default_rng(11)
PARTS = [(SPARK.uniform(0, W), SPARK.uniform(0, H), SPARK.uniform(6, 22), SPARK.uniform(18, 55), SPARK.uniform(0, 6.28),
          SPARK.choice([0, 1, 2])) for _ in range(34)]
PCOL = [PEACH, ORANGE, WHITE]


def s7(t, lt, d):
    c = P4.view(t, 1.06 + 0.04 * lt / d, 864, 1536)
    c = cv2.GaussianBlur(c, (0, 0), 9)
    c = c * 0.16 + PLUM * 0.84
    for (x, y, r, sp, ph, ci) in PARTS:                     # warm bokeh drifting up
        yy_ = (y - sp * lt) % H
        xx_ = x + 12 * np.sin(lt * 0.6 + ph)
        al = 0.10 + 0.08 * np.sin(lt * 1.3 + ph)
        cv2.circle(c, (int(xx_), int(yy_)), int(r), tuple(float(v) for v in (c[int(yy_), int(xx_)] * (1 - al) + PCOL[ci] * al)), -1,
                   lineType=cv2.LINE_AA)
    k = ease_out((lt - 0.2) / 0.6)
    put_a(c, LOGO, (W - LOGO.shape[1]) / 2, 230 + 14 * (1 - k), k, (8, 0.3, 3))
    y = 520
    for i, s in enumerate(END_LINES):
        k = ease_out((lt - 0.5 - i * 0.35) / 0.7)
        put_a(c, s, (W - s.shape[1]) / 2, y + 30 * (1 - k), k, (14, 0.4, 5))
        y += s.shape[0] + 20
    k = ease_out((lt - 3.6) / 0.6)
    put_a(c, ASK, (W - ASK.shape[1]) / 2, y + 40 + 20 * (1 - k), k, (10, 0.35, 4))
    py = y + 160
    kb = ease_back((lt - 4.0) / 0.5)
    if lt > 4.0:
        sp = scaled(PILL, max(0.05, kb))
        put_a(c, sp, (W - sp.shape[1]) / 2, py + (96 - sp.shape[0]) / 2, min(1, (lt - 4.0) / 0.2), (14, 0.4, 6))
    k = ease_out((lt - 4.3) / 0.5)
    put_a(c, NOOB, (W - NOOB.shape[1]) / 2, py + 96 + 22, k, None)
    put_a(c, CONTACT, (W - CONTACT.shape[1]) / 2, py + 96 + 110, ease_out((lt - 4.5) / 0.5), None)
    k = ease_out((lt - 4.8) / 0.6)
    for s, yv in zip(FINE, (H - 260, H - 222, H - 196)):
        put_a(c, s, (W - s.shape[1]) / 2, yv, k, None)
    return c


SCENES = [(s1, 0.0, 4.8), (s2, 4.8, 9.0), (s3, 9.0, 12.9), (s4, 12.9, 17.9), (s5, 17.9, 22.9), (s6, 22.9, 26.9),
          (s7, 26.9, DUR)]


def frame(t):
    out = None
    for i, (fn, a, b) in enumerate(SCENES):
        a0 = a - (XF / 2 if i > 0 else 0)
        b1 = b + (XF / 2 if i < len(SCENES) - 1 else 0)
        if a0 <= t < b1 or (i == len(SCENES) - 1 and t >= a0):
            img = fn(t, t - a0, b1 - a0)
            if out is None:
                out = img
            else:
                k = ease((t - a0) / XF)
                if fn is s4:                                # night to morning: a warm bloom through the dissolve
                    bloom = np.sin(np.pi * k) * 0.25
                    out = out * (1 - k) + img * k
                    out = out + bloom * hx('#FFE2B8')
                else:
                    out = out * (1 - k) + img * k
    fade = ease(t / 0.4) * ease((DUR - t) / 0.6)
    out = finish(out, t) * fade
    return np.clip(out, 0, 1)


def build():
    global P1a, P1b, P2, P3, P4, P5, P6
    print('building plates')
    P1a = Plate(SC.plate_dec1(False), twinkle=True, seed=1, tw_ymax=1300)
    P1b = Plate(SC.plate_dec1(True))
    P1b.tw = P1a.tw
    P2 = Plate(SC.load('s2_kitchen.png'))
    P3 = Plate(SC.load('s3_eve_fixed.png'), twinkle=True, fire=True, seed=3)
    P4 = Plate(SC.load('morning_fixed.png'), twinkle=True, seed=4)
    P5 = Plate(SC.load('s5_moment.png'), twinkle=True, seed=5)
    P6 = Plate(SC.plate_card(), twinkle=True, seed=6)


def to8(c):
    return (np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)


if __name__ == '__main__':
    build()
    if len(sys.argv) > 1 and sys.argv[1] == 'still':
        for i, tv in enumerate(sys.argv[2].split(',')):
            Image.fromarray(to8(frame(float(tv)))).save(sys.argv[3].replace('.jpg', f'_{i}.jpg'), quality=90)
        sys.exit()
    os.makedirs(OUTDIR, exist_ok=True)
    out = f'{OUTDIR}/extra_stocking.mp4'
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', AUDIO, '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
           '-movflags', '+faststart', '-shortest', out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nf = int(DUR * FPS)
    for f in range(nf):
        p.stdin.write(to8(frame(f / FPS)).tobytes())
        if f % 60 == 0:
            print('frame', f, '/', nf, flush=True)
    p.stdin.close()
    p.wait()
    print('wrote', out)
