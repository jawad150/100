"""Organic Fostering reel "Shoes by the Door" - 1080x1920, 30 fps, 30 s.
Six real-looking photos of the same doormat (the user's Higgsfield images, aligned by align_shoes.py) joined by match
cuts: the mat, door and floor stay still while the shoes change. One slow continuous push-in across the whole film, a
gentle handheld drift, a warm light sweep and soft bloom on every cut to show time passing, dust in the lamplight,
the timeline (Day 1, Month 3, Year 1, Year 5, One possible journey), sound-off captions, the logo, and a plum end card
with the simple CTA. Voice: Kokoro "Emma" (vo_shoes.py). Sound: audio_shoes.py.
No exclamation marks, no em dashes, no people shown.
python reel_shoes.py            -> reel/organic_fostering/shoes_by_the_door/organic_fostering_shoes_by_the_door.mp4
python reel_shoes.py still T..  -> frames to the scratch folder"""
import os, sys, math, json, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
WS = f'{ROOT}/workspace_ofshoes'
OUT = f'{ROOT}/reel/organic_fostering/shoes_by_the_door/organic_fostering_shoes_by_the_door.mp4'
NUN = f'{ROOT}/workspace_sol/fonts/Nunito-{{}}.ttf'
LOGO = f'{ROOT}/workspace_three/web/logo.png'
SCRATCH = '/tmp/claude-0/s/635449166205/scratchpad'
W, H, FPS = 1080, 1920, 30
PLUM, MAG, ORANGE, PEACH = (91, 23, 79), (183, 0, 110), (255, 100, 17), (255, 212, 186)

INFO = json.load(open(f'{WS}/vo/info.json'))
VD = INFO['dur']
# scene starts (s), each scene holds until the next; the VO line starts a little after its scene
CUTS = [0.0, 4.45, 7.85, 11.25, 15.0, 18.55]
END = 24.9
DUR = 30.0
VS = {'1': 0.55, '2': 4.75, '3': 8.15, '4': 11.55, '5': 15.3, '6': 18.9, '7': 25.6}
LABELS = [None, 'Day 1', 'Month 3', 'Year 1', 'Year 5', 'One possible journey']
CAPS = {'1': 'You can tell a lot about a home by the shoes by the door.', '2': 'Some arrive with just one pair.',
        '3': 'Then come wellies for muddy walks.', '4': 'School shoes. Muddy trainers.',
        '5': 'Messy piles that mean they feel at home.', '6': 'And for some, years later, grown-up shoes, back for Sunday dinner.'}
XF = 0.75                                   # match-cut dissolve length


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def win(t, a, b):
    return float(np.clip((t - a) / (b - a), 0, 1))


_fc = {}


def F(w, s):
    if (w, s) not in _fc:
        _fc[(w, s)] = ImageFont.truetype(NUN.format(w), int(s))
    return _fc[(w, s)]


def load(p):
    return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32) / 255


PLATES = [load(f'{WS}/aligned/s{i}.png') for i in range(1, 7)]
_V = np.min([cv2.imread(f'{WS}/aligned/v{i}.png', 0) for i in range(1, 7)], axis=0) > 127      # real photo in every plate

def _inner_box(v):
    y0, y1, x0, x1 = 0, v.shape[0], 0, v.shape[1]
    while True:
        bad = [(~v[y0, x0:x1]).sum(), (~v[y1 - 1, x0:x1]).sum(), (~v[y0:y1, x0]).sum(), (~v[y0:y1, x1 - 1]).sum()]
        if max(bad) == 0:
            return y0, y1, x0, x1
        k = int(np.argmax(bad))
        if k == 0: y0 += 2
        elif k == 1: y1 -= 2
        elif k == 2: x0 += 2
        else: x1 -= 2


CROP = _inner_box(_V)
PLATES = [p[CROP[0]:CROP[1], CROP[2]:CROP[3]] for p in PLATES]
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)


def camera(img, t):
    """one continuous slow push-in towards the mat across the whole film, plus a soft handheld drift"""
    z = 1.02 + 0.10 * ease(t / END)
    dx = 4 * math.sin(t * 0.8) + 2 * math.sin(t * 2.1 + 1)
    dy = 3 * math.sin(t * 0.6 + 2) + 1.5 * math.sin(t * 1.7)
    sh, sw = img.shape[:2]
    s0 = max(W / sw, H / sh) * z
    cx, cy = 0.50 * sw, 0.60 * sh
    cw, ch = W / s0, H / s0
    cx = np.clip(cx, cw / 2, sw - cw / 2)
    cy = np.clip(cy, ch / 2, sh - ch / 2)
    M = np.float32([[s0, 0, W / 2 - cx * s0 + dx], [0, s0, H / 2 - cy * s0 + dy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def screen(a, b):
    return 1 - (1 - a) * (1 - b)


_dr = np.random.default_rng(7)
DUST = [(_dr.uniform(0, W), _dr.uniform(0, H * 0.7), _dr.uniform(1.5, 4), _dr.uniform(0, 6.3), _dr.uniform(0.3, 1)) for _ in range(55)]


def dust(a, t, k=0.5):
    lay = np.zeros((H, W), np.float32)
    for (x, y, r, ph, b) in DUST:
        xx = x + 26 * math.sin(t * 0.25 + ph) + 8 * t
        yy = y + 18 * math.cos(t * 0.31 + ph * 1.3) - 5 * t
        cv2.circle(lay, (int(xx % W), int(yy % H)), int(r), b * (0.6 + 0.4 * math.sin(t * 2 + ph)), -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.5)[..., None]
    lamp = np.exp(-(((_xx / W - 0.05) / 0.55) ** 2 + ((_yy / H - 0.2) / 0.5) ** 2))[..., None]
    return screen(a, lay * lamp * k * np.array([1.0, 0.9, 0.7], np.float32))


def time_sweep(a, p):
    """warm light that sweeps across the frame on a cut, and a soft bloom: time passing"""
    if p <= 0 or p >= 1:
        return a
    k = math.sin(math.pi * p)
    band = np.exp(-(((_xx / W * 0.7 + _yy / H * 0.5) - (-0.2 + 1.6 * p)) / 0.18) ** 2)[..., None]
    a = screen(a, band * k * 0.35 * np.array([1.0, 0.78, 0.48], np.float32))
    b = cv2.GaussianBlur(a, (0, 0), 14)
    return a * (1 - 0.35 * k) + screen(a, b * 0.5) * 0.35 * k


def scene_index(t):
    i = 0
    for k, c in enumerate(CUTS):
        if t >= c:
            i = k
    return i


def picture(t):
    i = scene_index(t)
    a = camera(PLATES[i], t)
    if i + 1 < len(CUTS):
        c = CUTS[i + 1]
        if t > c - XF:
            p = (t - (c - XF)) / XF
            b = camera(PLATES[i + 1], t)
            a = a * (1 - ease(p)) + b * ease(p)
            a = time_sweep(a, p)
    if i > 0 and t < CUTS[i] + XF * 0.4:
        pass
    return dust(a, t)


# ------------------------------------------------------------------ overlays
def logo_white(w):
    lg = Image.open(LOGO).convert('RGBA')
    lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    out = Image.new('RGBA', lg.size, (255, 255, 255, 255))
    out.putalpha(lg.split()[3])
    return out


LOGO_S, LOGO_L = logo_white(190), logo_white(330)


def shadow_text(lay, xy, text, font, fill, alpha=1.0, anchor='mm', blur=10, sa=170):
    sh = Image.new('RGBA', lay.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0], xy[1] + 4), text, font=font, fill=(20, 6, 18, int(sa * alpha)), anchor=anchor)
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(lay).text(xy, text, font=font, fill=fill + (int(255 * alpha),), anchor=anchor)


def vo_len(k):
    return VD[k]


def overlay(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if t < END:
        a = ease(win(t, 0.3, 1.0))
        lg = LOGO_S.copy()
        lg.putalpha(lg.split()[3].point(lambda v: int(v * a * 0.92)))
        lay.alpha_composite(lg, (56, 70))
    # opening title
    if t < CUTS[1]:
        k = ease(win(t, 0.4, 1.2)) * (1 - ease(win(t, CUTS[1] - 0.6, CUTS[1] - 0.1)))
        shadow_text(lay, (W / 2, 330 + (1 - k) * 18), 'The shoes', F(900, 96), (255, 255, 255), k)
        shadow_text(lay, (W / 2, 438 + (1 - k) * 18), 'by the door.', F(900, 96), PEACH, k)
    # timeline labels
    i = scene_index(t)
    if 1 <= i < len(CUTS) and t < END:
        c = CUTS[i]
        nxt = CUTS[i + 1] if i + 1 < len(CUTS) else END
        k = ease(win(t, c + 0.15, c + 0.6)) * (1 - ease(win(t, nxt - XF, nxt - XF * 0.3)))
        lab = LABELS[i]
        size = 104 if len(lab) < 10 else 74
        sc = 0.92 + 0.08 * ease(win(t, c + 0.15, c + 0.7))
        f = F(900, int(size * sc))
        shadow_text(lay, (W / 2, 360), lab, f, (255, 255, 255), k)
        d = ImageDraw.Draw(lay)
        tw = f.getlength(lab)
        x0, x1 = W / 2 - tw / 2, W / 2 - tw / 2 + tw * ease(win(t, c + 0.3, c + 0.9))
        pts = [(x, 412 + 5 * math.sin((x - x0) / 16)) for x in np.linspace(x0, max(x0 + 1, x1), 40)]
        d.line(pts, fill=ORANGE + (int(255 * k),), width=6, joint='curve')
    # captions
    for key, txt in CAPS.items():
        at, dur = VS[key], vo_len(key)
        if at - 0.1 <= t <= at + dur + 0.35:
            k = ease((t - at + 0.1) / 0.3) * (1 - ease((t - at - dur - 0.05) / 0.3))
            f = F(800, 46)
            words, lines, cur = txt.split(), [], ''
            for w_ in words:
                tt = (cur + ' ' + w_).strip()
                if f.getlength(tt) <= W - 220 or not cur:
                    cur = tt
                else:
                    lines.append(cur); cur = w_
            lines.append(cur)
            y0 = 1745 - (len(lines) - 1) * 30
            tw = max(f.getlength(l) for l in lines)
            band = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(band).rounded_rectangle([W / 2 - tw / 2 - 34, y0 - 40, W / 2 + tw / 2 + 34, y0 + 26 + (len(lines) - 1) * 60 + 18],
                                                   radius=34, fill=PLUM + (int(175 * k),))
            lay.alpha_composite(band)
            d = ImageDraw.Draw(lay)
            for j, ln in enumerate(lines):
                d.text((W / 2, y0 + j * 60 + (1 - k) * 10), ln, font=f, fill=(255, 255, 255, int(255 * k)), anchor='mm')
    return lay


def over(a, lay):
    L = np.asarray(lay).astype(np.float32) / 255
    al = L[..., 3:4]
    return a * (1 - al) + L[..., :3] * al


END_BG = None


def end_card(t):
    global END_BG
    if END_BG is None:
        b = cv2.GaussianBlur(camera(PLATES[5], END), (0, 0), 26)
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        k = 0.78 + 0.14 * yy
        END_BG = b * (1 - k) + np.array(PLUM, np.float32) / 255 * k
    a = END_BG.copy()
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    s = t - END
    k1, k2, k3, k4 = (ease(win(s, a_, a_ + 0.6)) for a_ in (0.2, 0.55, 0.9, 1.3))
    lg = LOGO_L.copy()
    lg.putalpha(lg.split()[3].point(lambda v: int(v * k1)))
    lay.alpha_composite(lg, (int((W - LOGO_L.width) / 2), int(560 - LOGO_L.height / 2 + (1 - k1) * 20)))
    shadow_text(lay, (W / 2, 860 + (1 - k2) * 20), 'Start your enquiry.', F(900, 84), (255, 255, 255), k2)
    shadow_text(lay, (W / 2, 960 + (1 - k3) * 20), 'It carries no obligation.', F(800, 54), PEACH, k3)
    d = ImageDraw.Draw(lay)
    tw = F(900, 84).getlength('Start your enquiry.')
    x0 = W / 2 - tw / 2
    pts = [(x, 905 + 5 * math.sin((x - x0) / 18)) for x in np.linspace(x0, x0 + tw * k2, 50)]
    if k2 > 0.02:
        d.line(pts, fill=ORANGE + (int(255 * k2),), width=7, joint='curve')
    shadow_text(lay, (W / 2, 1120 + (1 - k4) * 16), 'organicfostering.co.uk', F(800, 44), (255, 255, 255), k4)
    return over(a, lay)


def grade(a, f):
    a = np.clip(a, 0, 1)
    rr = np.hypot(_xx / W - 0.5, (_yy / H - 0.5) * 0.9)
    a = a * (1 - 0.28 * np.clip(rr * 1.6 - 0.35, 0, 1) ** 1.5)[..., None]
    g = np.random.default_rng(f).normal(0, 0.012, (H // 2, W // 2)).astype(np.float32)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.clip(a + g, 0, 1)


def frame(t, f):
    if t < END:
        a = picture(t)
    else:
        p = win(t, END, END + 0.9)
        e = end_card(t)
        a = picture(t) * (1 - ease(p)) + e * ease(p) if p < 1 else e
    a = grade(a, f)
    a = over(a, overlay(t))
    a = a * min(1.0, t / 0.6) * (1 - win(t, DUR - 0.6, DUR))
    return np.clip(a, 0, 1)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            tt = float(ts)
            p = f'{SCRATCH}/shoes_{tt:05.2f}.jpg'
            Image.fromarray((frame(tt, int(tt * FPS)) * 255).astype(np.uint8)).save(p, quality=88)
            print(p)
        return
    subprocess.run([sys.executable, os.path.join(HERE, 'audio_shoes.py')], check=True)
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
