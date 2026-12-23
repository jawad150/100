"""Organic Fostering reel "The Shopping List" - 1080x1920, 30 fps, fully built in code (no photos).
A cream enamel fridge door in morning light. A notepad shopping list under a magnetic clip is written line by line,
then torn off as time passes: Week 1 (the basics and questions), Month 2 (favourite things), Month 6 (a birthday),
Year 1 (a new line in a child's hand: "Hot chocolate for us"). The fridge fills up over the year: a school timetable,
a football magnet, a party invite, a crayon drawing, and four letter magnets that drift together until they spell HOME.
Then a plum card: "Foster carers needed in Birmingham." and the end card with the CTA.
No exclamation marks, no em dashes, no child shown. Voice: vo_list.py. Sound: audio_list.py.
python reel_list.py            -> reel/organic_fostering/the_shopping_list/organic_fostering_the_shopping_list.mp4
python reel_list.py still T..  -> frames to the scratch folder"""
import os, sys, math, json, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
WS = f'{ROOT}/workspace_oflist'
OUT = f'{ROOT}/reel/organic_fostering/the_shopping_list/organic_fostering_the_shopping_list.mp4'
NUN = f'{ROOT}/workspace_sol/fonts/Nunito-{{}}.ttf'
CAVEAT = f'{ROOT}/workspace_ofcal/fonts/Caveat.ttf'
LOGO = f'{ROOT}/workspace_three/web/logo.png'
SCRATCH = '/tmp/claude-0/s/635449166205/scratchpad'
W, H, FPS = 1080, 1920, 30
PLUM, MAG, ORANGE, PEACH, CREAM = (91, 23, 79), (183, 0, 110), (255, 100, 17), (255, 212, 186), (252, 246, 240)
INKC = (30, 38, 84)
LIGHT = np.array([-0.5, -0.55, 0.67], np.float32)
LIGHT /= np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1], np.float32)
HALF /= np.linalg.norm(HALF)

INFO = json.load(open(f'{WS}/vo/info.json'))
VD, PH = INFO['dur'], INFO['phrases']
GAP = {'1': 0.5, '2': 0.6, '3': 0.7, '4': 0.7, '5': 0.7, '6': 1.5, '7': 0.4}
VS = {}
_t = 0.0
for k in '1234567':
    _t += GAP[k]
    VS[k] = round(_t, 2)
    _t += VD[k]
DUR = round(_t + 1.4, 2)


def on(k, i):
    return VS[k] + PH[k][i][0]


TEAR = 0.7                                       # a page tear lasts this long
ERA_T = [0.0, VS['3'] - 0.75, VS['4'] - 0.75, VS['5'] - 0.75]   # the page is torn at each of these (after the first)
CARD_T = VS['6'] - 0.35                          # the Birmingham card slides up
END_T = VS['7'] - 0.35                           # the end card


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def eout(x, k=3):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** k


def back(x, s=1.6):
    x = np.clip(x, 0, 1) - 1
    return 1 + x * x * ((s + 1) * x + s)


def win(t, a, b):
    return float(np.clip((t - a) / (b - a), 0, 1))


_fc = {}


def NF(w, s):
    if (w, s) not in _fc:
        _fc[(w, s)] = ImageFont.truetype(NUN.format(w), int(s))
    return _fc[(w, s)]


def CF(s):
    if ('c', s) not in _fc:
        _fc[('c', s)] = ImageFont.truetype(CAVEAT, int(s))
    return _fc[('c', s)]


def noise(h, w, cell, seed):
    r = np.random.default_rng(seed)
    a = r.random((h // max(1, cell) + 2, w // max(1, cell) + 2)).astype(np.float32)
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC) - 0.5


def to_f(im):
    return np.asarray(im.convert('RGBA')).astype(np.float32) / 255


def put(dst, spr, x, y, alpha=1.0, scale=1.0, ang=0.0):
    """composite a float RGBA sprite centred at (x, y)"""
    a = spr
    if abs(scale - 1) > 1e-3 or abs(ang) > 1e-3:
        h, w = a.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, scale)
        c, s_ = abs(M[0, 0]), abs(M[0, 1])
        nw, nh = int(h * s_ + w * c) + 2, int(h * c + w * s_) + 2
        M[0, 2] += nw / 2 - w / 2
        M[1, 2] += nh / 2 - h / 2
        a = cv2.warpAffine(a, M, (nw, nh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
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


def with_shadow(spr, off=(6, 9), blur=7, strength=0.32, contact=0.0):
    """bake a soft shadow (light from the top left) under a float RGBA sprite"""
    h, w = spr.shape[:2]
    pad = int(blur * 3 + max(off) + 6)
    out = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.float32)
    al = np.zeros(out.shape[:2], np.float32)
    al[pad + off[1]:pad + off[1] + h, pad + off[0]:pad + off[0] + w] = spr[..., 3]
    sh = cv2.GaussianBlur(al, (0, 0), blur) * strength
    if contact:
        al2 = np.zeros(out.shape[:2], np.float32)
        al2[pad + 1:pad + 1 + h, pad + 1:pad + 1 + w] = spr[..., 3]
        sh = np.maximum(sh, cv2.GaussianBlur(al2, (0, 0), 1.5) * contact)
    out[..., :3] = np.array([0.24, 0.17, 0.12], np.float32)
    out[..., 3] = np.clip(sh, 0, 1)
    a = spr[..., 3:4]
    reg = out[pad:pad + h, pad:pad + w]
    reg[..., :3] = reg[..., :3] * (1 - a) + spr[..., :3] * a
    reg[..., 3] = reg[..., 3] * (1 - a[..., 0]) + a[..., 0]
    return out


def paperize(spr, sd, curl=0.06, fibre=1.0):
    h, w = spr.shape[:2]
    f = noise(h, w, 1, sd) * 0.035 * fibre + noise(h, w, 3, sd + 1) * 0.03 * fibre + noise(h, w, 60, sd + 2) * 0.05
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    g = -((xx / w - 0.5) * 0.5 + (yy / h - 0.5) * 0.8) * curl
    out = spr.copy()
    out[..., :3] *= (1 + f + g)[..., None]
    return np.clip(out, 0, 1)


# ------------------------------------------------------------------ the fridge
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
DL, DR, SEAM = 52, 1046, 1668


def fridge():
    a = np.zeros((H, W, 3), np.float32)
    wall = np.array([0.93, 0.80, 0.70], np.float32)
    a[:] = wall * (0.85 + 0.15 * (1 - _yy / H))[..., None]
    enamel = np.array([0.945, 0.918, 0.865], np.float32)
    door = (_xx >= DL) & (_xx <= DR)
    lum = 1.05 - 0.10 * (_xx / W) - 0.07 * (_yy / H)
    lum += 0.05 * np.exp(-((_xx - 290) / 150) ** 2)                    # broad enamel sheen from the window
    win_ref = np.zeros((H, W), np.float32)                              # faint window reflection
    cv2.rectangle(win_ref, (110, 120), (330, 560), 1.0, -1)
    cv2.rectangle(win_ref, (350, 120), (520, 560), 1.0, -1)
    win_ref = cv2.GaussianBlur(win_ref, (0, 0), 40) * 0.035
    tex = noise(H, W, 2, 11) * 0.010 + noise(H, W, 90, 12) * 0.02
    d = enamel * (lum + win_ref + tex)[..., None]
    ex = np.clip((_xx - DL) / 46, 0, 1)                                 # rounded door edges
    ex2 = np.clip((DR - _xx) / 40, 0, 1)
    edge = (0.80 + 0.20 * np.sqrt(ex)) * (0.78 + 0.22 * np.sqrt(ex2))
    d *= edge[..., None]
    a = np.where(door[..., None], d, a)
    sh = np.exp(-((_xx - DL + 8) / 14) ** 2) * (_xx < DL)               # the door's shadow on the wall
    a *= (1 - 0.35 * sh)[..., None]
    sy = np.exp(-((_yy - SEAM) / 3.2) ** 2)                             # freezer seam
    a *= (1 - 0.55 * sy * door)[..., None]
    a += (np.exp(-((_yy - SEAM - 7) / 3) ** 2) * door * 0.05)[..., None]
    hx0, hx1, hy0, hy1 = 978, 1012, 330, 1420                           # chrome handle
    hm = ((_xx >= hx0) & (_xx <= hx1) & (_yy >= hy0) & (_yy <= hy1)).astype(np.float32)
    hm = cv2.GaussianBlur(hm, (0, 0), 1.2)
    u = np.clip((_xx - hx0) / (hx1 - hx0), 0, 1)
    chrome = 0.55 + 0.45 * np.cos((u - 0.3) * 3.6) ** 2
    chrome = chrome[..., None] * np.array([0.92, 0.93, 0.95], np.float32)
    hs = cv2.GaussianBlur(np.roll(np.roll(hm, 10, 1), 12, 0), (0, 0), 7) * 0.4
    a *= (1 - hs)[..., None]
    a = a * (1 - hm[..., None]) + chrome * hm[..., None]
    return np.clip(a, 0, 1)


FRIDGE = fridge()


# ------------------------------------------------------------------ objects on the fridge
def dome_magnet(r, col):
    n = int(r * 2 + 4)
    yy, xx = (np.mgrid[0:n, 0:n].astype(np.float32) - n / 2 + 0.5) / r
    rr = xx ** 2 + yy ** 2
    inside = rr <= 1
    z = np.sqrt(np.clip(1 - rr, 0, 1)) * 0.6
    N = np.dstack([xx, yy, z])
    N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-6
    dif = np.clip((N * LIGHT).sum(2), 0, 1)
    sp = np.clip((N * HALF).sum(2), 0, 1) ** 50 * 0.9
    c = np.array(col, np.float32) / 255 * (0.38 + 0.75 * dif)[..., None] + sp[..., None]
    a = np.clip((1 - rr) * r * 1.2, 0, 1) * inside
    return with_shadow(np.dstack([np.clip(c, 0, 1), a]).astype(np.float32), (7, 10), 6, 0.45, 0.5)


def football(r=46):
    n = int(r * 2 + 4)
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((2, 2, n - 2, n - 2), fill=(246, 246, 244, 255))
    c = n / 2
    def pent(cx, cy, s, rot):
        return [(cx + s * math.cos(rot + k * 2 * math.pi / 5), cy + s * math.sin(rot + k * 2 * math.pi / 5)) for k in range(5)]
    d.polygon(pent(c, c, r * 0.34, -math.pi / 2), fill=(28, 28, 30, 255))
    for k in range(5):
        ang = -math.pi / 2 + k * 2 * math.pi / 5 + math.pi / 5
        d.polygon(pent(c + math.cos(ang) * r * 0.86, c + math.sin(ang) * r * 0.86, r * 0.28, ang), fill=(28, 28, 30, 255))
    mask = Image.new('L', (n, n), 0)
    ImageDraw.Draw(mask).ellipse((2, 2, n - 2, n - 2), fill=255)
    im.putalpha(mask)
    a = to_f(im)
    yy, xx = (np.mgrid[0:n, 0:n].astype(np.float32) - n / 2) / r
    z = np.sqrt(np.clip(1 - xx ** 2 - yy ** 2, 0, 1))
    N = np.dstack([xx, yy, z])
    dif = np.clip((N * LIGHT).sum(2), 0, 1)
    sp = np.clip((N * HALF).sum(2), 0, 1) ** 40 * 0.6
    a[..., :3] = a[..., :3] * (0.35 + 0.75 * dif)[..., None] + sp[..., None]
    return with_shadow(np.clip(a, 0, 1), (8, 11), 7, 0.45, 0.5)


def letter_magnet(ch, col):
    f = NF(900, 170)
    bb = f.getbbox(ch)
    w, h = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).text((20 - bb[0], 20 - bb[1]), ch, font=f, fill=255)
    m = np.asarray(m).astype(np.float32) / 255
    col = np.array(col, np.float32) / 255
    out = np.zeros((h, w, 4), np.float32)
    side = np.zeros_like(m)                                             # plastic thickness, down and right
    for k in range(1, 9):
        side = np.maximum(side, np.roll(np.roll(m, k, 0), k, 1))
    out[..., :3] = col * 0.55
    out[..., 3] = side
    hgt = cv2.GaussianBlur(m, (0, 0), 4)                                # rounded top face
    gy, gx = np.gradient(hgt)
    N = np.dstack([-gx * 6, -gy * 6, np.ones_like(m)])
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    dif = np.clip((N * LIGHT).sum(2), 0, 1)
    sp = np.clip((N * HALF).sum(2), 0, 1) ** 30 * 0.55
    top = col * (0.45 + 0.7 * dif)[..., None] + sp[..., None]
    out[..., :3] = out[..., :3] * (1 - m[..., None]) + top * m[..., None]
    out[..., 3] = np.maximum(out[..., 3], m)
    return with_shadow(np.clip(out, 0, 1), (9, 13), 7, 0.45, 0.45)


def timetable():
    w, h = 270, 360
    im = Image.new('RGBA', (w, h), (250, 249, 244, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 54), fill=(64, 120, 196))
    d.text((w / 2, 28), 'MY TIMETABLE', font=NF(900, 26), fill=(255, 255, 255), anchor='mm')
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
    cols = [(255, 214, 120), (170, 220, 170), (170, 200, 245), (250, 180, 200), (210, 190, 245)]
    for i, dd in enumerate(days):
        y = 70 + i * 56
        d.text((14, y + 24), dd, font=NF(800, 22), fill=(60, 60, 70), anchor='lm')
        for j in range(4):
            x = 74 + j * 47
            d.rounded_rectangle((x, y + 4, x + 42, y + 46), radius=6, fill=cols[(i + j) % 5])
    a = paperize(to_f(im), 31)
    return with_shadow(a, (5, 8), 6, 0.30, 0.25)


def invite():
    w, h = 250, 320
    im = Image.new('RGBA', (w, h), (255, 226, 205, 255))
    d = ImageDraw.Draw(im)
    for (cx, cy, c) in ((70, 95, (235, 70, 90)), (125, 75, (255, 170, 40)), (182, 100, (80, 170, 230))):
        d.line((cx, cy + 40, w / 2, 170), fill=(140, 120, 110), width=2)
        d.ellipse((cx - 32, cy - 40, cx + 32, cy + 40), fill=c)
        d.ellipse((cx - 18, cy - 26, cx - 8, cy - 12), fill=(255, 255, 255, 140))
    d.text((w / 2, 212), 'You’re invited', font=CF(46), fill=(150, 30, 90), anchor='mm')
    d.text((w / 2, 262), 'Party, Saturday 2pm', font=NF(800, 22), fill=(110, 70, 80), anchor='mm')
    return with_shadow(paperize(to_f(im), 41, 0.05), (5, 8), 6, 0.30, 0.25)


def crayon_drawing():
    w, h = 300, 380
    im = Image.new('RGBA', (w, h), (253, 252, 248, 255))
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.line((10, 330, 290, 322), fill=(70, 170, 70, 255), width=14)
    d.rectangle((70, 190, 210, 322), outline=(220, 60, 50, 255), width=10)
    d.line((52, 196, 140, 112, 228, 196), fill=(170, 60, 160, 255), width=10)
    d.rectangle((122, 250, 158, 322), outline=(120, 80, 40, 255), width=8)
    d.ellipse((232, 30, 282, 80), outline=(255, 180, 0, 255), width=10)
    for k in range(8):
        a_ = k * math.pi / 4
        d.line((257 + 34 * math.cos(a_), 55 + 34 * math.sin(a_), 257 + 50 * math.cos(a_), 55 + 50 * math.sin(a_)), fill=(255, 180, 0, 255), width=6)
    for (fx, s_) in ((30, 1.0), (258, 0.7)):                            # two stick people holding hands, no faces
        hy = 248
        d.ellipse((fx - 12 * s_, hy - 52 * s_, fx + 12 * s_, hy - 28 * s_), outline=(40, 90, 200, 255), width=6)
        d.line((fx, hy - 28 * s_, fx, hy + 28 * s_), fill=(40, 90, 200, 255), width=6)
        d.line((fx, hy + 28 * s_, fx - 12 * s_, hy + 62 * s_), fill=(40, 90, 200, 255), width=6)
        d.line((fx, hy + 28 * s_, fx + 12 * s_, hy + 62 * s_), fill=(40, 90, 200, 255), width=6)
    d.line((30, 230, 62, 232), fill=(40, 90, 200, 255), width=6)
    d.line((258, 236, 226, 234), fill=(40, 90, 200, 255), width=6)
    d.polygon([(140, 168), (128, 152), (134, 142), (140, 148), (146, 142), (152, 152)], fill=(235, 60, 110, 255))
    la = to_f(lay)
    br = np.clip(0.55 + noise(h, w, 1, 61) * 2.2 + noise(h, w, 4, 62) * 1.2, 0, 1)        # waxy crayon breakup
    la[..., 3] *= br
    base = to_f(im)
    base[..., :3] = base[..., :3] * (1 - la[..., 3:4]) + la[..., :3] * la[..., 3:4]
    return with_shadow(paperize(base, 51, 0.05), (5, 8), 6, 0.30, 0.25)


def clip_sprite():
    w, h = 190, 96
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(20, 40), (170, 40), (184, 92), (6, 92)], fill=(30, 30, 34, 255))
    d.rectangle((20, 34, 170, 46), fill=(52, 52, 58, 255))
    for x in (54, 136):
        d.line((x, 40, x - 6, 6, x + 6, 6, x, 40), fill=(190, 192, 198, 255), width=6)
    a = to_f(im)
    g = np.linspace(1.25, 0.8, h)[:, None]
    a[..., :3] *= g[..., None]
    return with_shadow(np.clip(a, 0, 1), (6, 9), 5, 0.45, 0.4)


# ------------------------------------------------------------------ the notepad
PW, PHT = 560, 800
PX, PY = 540, 450 + PHT / 2                     # pad centre in the frame
LINE0, LSTEP, MARGIN = 196, 92, 74


def blank_sheet(sd):
    im = Image.new('RGBA', (PW, PHT), (253, 251, 245, 255))
    d = ImageDraw.Draw(im)
    for x in range(14, PW, 22):                                          # perforated top
        d.ellipse((x - 3, 22, x + 3, 28), fill=(225, 222, 214, 255))
    d.text((MARGIN, 104), 'SHOPPING LIST', font=NF(900, 30), fill=PLUM + (255,), anchor='lm')
    d.line((MARGIN, 134, PW - 40, 134), fill=PLUM + (255,), width=3)
    for i in range(7):
        y = LINE0 + i * LSTEP
        d.line((26, y, PW - 26, y), fill=(178, 200, 226, 255), width=2)
    d.line((MARGIN - 18, 150, MARGIN - 18, PHT - 20), fill=(236, 150, 160, 255), width=2)
    return paperize(to_f(im), sd, 0.05)


def ink_layer(lines, child=None):
    """the full handwriting on a sheet, plus each line's x-span for the write-on"""
    im = Image.new('L', (PW, PHT), 0)
    d = ImageDraw.Draw(im)
    spans = []
    rng = np.random.default_rng(len(lines) * 7 + (1 if child else 0))
    for i, ln in enumerate(lines):
        y = LINE0 + i * LSTEP - 14 + rng.uniform(-3, 3)
        x = MARGIN + rng.uniform(-4, 6)
        f = CF(58)
        d.text((x, y), ln, font=f, fill=255, anchor='ls')
        spans.append((int(y - 60), int(y + 22), int(x), int(x + f.getlength(ln)), 'ink'))
    col = None
    if child:
        cm = Image.new('L', (PW, PHT), 0)
        cd = ImageDraw.Draw(cm)
        f = CF(66)
        for li, cl in enumerate(child):
            i = len(lines) + li
            y = LINE0 + i * LSTEP - 10
            x = MARGIN + 8 + li * 10
            x_start = x
            for ch in cl:                                                 # a child's wobbly letters
                g = Image.new('L', (90, 120), 0)
                ImageDraw.Draw(g).text((10, 96), ch, font=f, fill=255, anchor='ls')
                g = g.rotate(rng.uniform(-8, 8), resample=Image.BICUBIC)
                cm.paste(255, (int(x - 10), int(y - 96 + rng.uniform(-5, 5))), g)
                x += f.getlength(ch) * 1.07
            x_end = x
            if li == len(child) - 1:
                hx, hy = x + 36, y - 22                                   # a drawn heart
                cd.polygon([(hx, hy + 24), (hx - 24, hy), (hx - 22, hy - 15), (hx - 11, hy - 20), (hx, hy - 11),
                            (hx + 11, hy - 20), (hx + 22, hy - 15), (hx + 24, hy)], fill=255)
                x_end = hx + 30
            spans.append((int(y - 74), int(y + 26), int(x_start), int(x_end), 'child'))
        col = np.asarray(cm).astype(np.float32) / 255
    a = np.asarray(im).astype(np.float32) / 255
    a = cv2.GaussianBlur(a, (0, 0), 0.6)
    return a, col, spans


ERAS = [
    dict(label='Week 1', lines=['Spare toothbrush', 'Night light', 'New pyjamas (age 9)', 'Which cereal? (ask)'], vo='2'),
    dict(label='Month 2', lines=['Shin pads', 'Fish fingers (no peas)', 'Glue stick, school'], vo='3'),
    dict(label='Month 6', lines=['Birthday candles x 10', 'Balloons', 'Football boots, size 4'], vo='4'),
    dict(label='Year 1', lines=['Milk', 'Bread', 'Bananas'], child=['Hot chocolate', 'for us'], vo='5'),
]
for i, e in enumerate(ERAS):
    e['sheet'] = blank_sheet(100 + i)
    e['ink'], e['child_ink'], e['spans'] = ink_layer(e['lines'], e.get('child'))
BLANK_UNDER = blank_sheet(200)


def write_times(i):
    """when each line of era i is written"""
    e = ERAS[i]
    k = e['vo']
    t0 = VS[k] + 0.1
    n = len(e['lines'])
    if e.get('child'):
        quick = [(t0 - 0.7 + j * 0.45, t0 - 0.7 + j * 0.45 + 0.42) for j in range(n)]
        tc = on(k, 1) + 0.1
        return quick + [(tc, tc + 1.3), (tc + 1.35, tc + 2.3)]
    span = VD[k] - 0.2
    per = span / n
    return [(t0 + j * per, t0 + j * per + per * 0.92) for j in range(n)]


def sheet_at(i, t, full=False):
    e = ERAS[i]
    s = e['sheet'].copy()
    ink = np.zeros((PHT, PW), np.float32)
    child = np.zeros((PHT, PW), np.float32)
    xx = np.arange(PW, dtype=np.float32)[None, :]
    for j, (y0, y1, x0, x1, kind) in enumerate(e['spans']):
        ta, tb = write_times(i)[j]
        p = 1.0 if full else win(t, ta, tb)
        if p <= 0:
            continue
        thr = x0 + (x1 - x0 + 20) * p
        m = np.clip((thr - xx) / 10, 0, 1)
        src = e['child_ink'] if kind == 'child' else e['ink']
        band = src[max(0, y0):y1] * m
        if kind == 'child':
            child[max(0, y0):y1] = np.maximum(child[max(0, y0):y1], band)
        else:
            ink[max(0, y0):y1] = np.maximum(ink[max(0, y0):y1], band)
    inkc = np.array(INKC, np.float32) / 255
    s[..., :3] = s[..., :3] * (1 - 0.92 * ink[..., None]) + s[..., :3] * inkc * 0.92 * ink[..., None]
    cc = np.array([0.96, 0.42, 0.10], np.float32)
    s[..., :3] = s[..., :3] * (1 - 0.95 * child[..., None]) + s[..., :3] * cc * 0.95 * child[..., None]
    return s


def pad_stack():
    """the sheets underneath and the card back, drawn once"""
    w, h = PW + 30, PHT + 30
    out = np.zeros((h, w, 4), np.float32)
    for k in (8, 6, 4, 2):
        out[k:k + PHT, k:k + PW, :3] = np.array([0.93, 0.92, 0.88]) * (1 - 0.02 * k)
        out[k:k + PHT, k:k + PW, 3] = 1
    out[10:10 + PHT, 10:10 + PW, :3] = np.array([0.58, 0.48, 0.38])
    out[10:10 + PHT, 10:10 + PW, 3] = 1
    for k in (6, 4, 2):
        out[k:k + PHT, k:k + PW, :3] = np.array([0.95, 0.94, 0.90]) * (1 - 0.015 * k)
    return with_shadow(out, (8, 12), 10, 0.38, 0.3)


PAD = pad_stack()
CLIP = clip_sprite()
UNDER_S = with_shadow(BLANK_UNDER, (2, 3), 2, 0.2)


# ------------------------------------------------------------------ fridge items over the year
MAGNETS = {k: dome_magnet(24, c) for k, c in
           (('o', (255, 110, 30)), ('b', (60, 120, 210)), ('y', (250, 200, 40)), ('g', (70, 170, 90)), ('r', (220, 50, 70)), ('m', (183, 0, 110)))}
TIMETABLE, INVITE, DRAWING, BALL = timetable(), invite(), crayon_drawing(), football()
# (sprite, x, y, angle, era it appears in, magnet on top or None)
ITEMS = [
    (MAGNETS['o'], 150, 820, 0, 0, None),
    (TIMETABLE, 168, 1270, -5, 1, ('b', 160, 1110)),
    (BALL, 910, 520, 0, 1, None),
    (INVITE, 164, 600, -6, 2, ('r', 168, 455)),
    (DRAWING, 905, 1150, 5, 2, ('y', 830, 975)),
    (MAGNETS['g'], 990 - 60, 975, 0, 2, None),
]
LET = [('H', (235, 60, 60)), ('O', (255, 160, 20)), ('M', (60, 150, 230)), ('E', (70, 175, 90))]
LET_S = [letter_magnet(c, col) for c, col in LET]
# letter positions per era (x, y, angle); in Year 1 they move together to spell HOME
LET_POS = [
    [(150, 330, -14), (920, 330, 12), (190, 1420, 10), (880, 1430, -10)],
    [(170, 320, -6), (880, 330, 20), (220, 1440, -4), (860, 1410, 8)],
    [(330, 300, 8), (900, 760, -10), (170, 1470, 16), (760, 1440, -14)],
]
HOME_POS = [(330, 300, -2), (455, 304, 1), (600, 300, -1), (740, 304, 2)]


def era_at(t):
    i = 0
    for k in range(1, 4):
        if t >= ERA_T[k] + TEAR * 0.5:
            i = k
    return i


def letters(a, t):
    i = era_at(t)
    pos = LET_POS[min(i, 2)]
    if i == 3:
        for j, spr in enumerate(LET_S):
            ts = on('5', 1) + 1.0 + j * 0.28
            p = back(win(t, ts, ts + 0.55), 1.1)
            x0, y0, a0 = LET_POS[2][j]
            x1, y1, a1 = HOME_POS[j]
            put(a, spr, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p - 40 * math.sin(math.pi * min(1, p)), 1.0, 1.0 + 0.06 * math.sin(math.pi * min(1, p)), a0 + (a1 - a0) * p)
    else:
        for j, spr in enumerate(LET_S):
            put(a, spr, pos[j][0], pos[j][1], 1.0, 1.0, pos[j][2])


def items(a, t):
    i = era_at(t)
    seen = {}
    for spr, x, y, ang, era, mag in ITEMS:
        n_ = seen.get(era, 0)
        seen[era] = n_ + 1
        if era > i:
            continue
        ts = (ERA_T[era] + TEAR * 0.6) if era > 0 else -1
        ts += 0.22 * n_
        p = eout(win(t, ts, ts + 0.35))
        if p <= 0:
            continue
        put(a, spr, x, y, p, 1.08 - 0.08 * p, ang)
        if mag:
            put(a, MAGNETS[mag[0]], mag[1], mag[2], p, 1.15 - 0.15 * p)


def notepad(a, t):
    put(a, PAD, PX + 6, PY + 8)
    i = era_at(t)
    tearing = None
    for k in range(1, 4):
        if ERA_T[k] <= t < ERA_T[k] + TEAR:
            tearing = k
    if tearing:
        cur = ERAS[tearing]['sheet']                                     # the new blank page shows underneath
        put(a, with_shadow(cur, (2, 3), 2, 0.2), PX, PY)
        p = (t - ERA_T[tearing]) / TEAR
        old = with_shadow(sheet_at(tearing - 1, t, full=True), (int(10 + 40 * p), int(14 + 50 * p)), 8 + 16 * p, 0.35)
        pe = ease(p)
        put(a, old, PX + 900 * pe ** 1.6, PY + 140 * pe - 80 * math.sin(math.pi * pe), 1.0, 1.0 + 0.08 * pe, -28 * pe)
    else:
        put(a, with_shadow(sheet_at(i, t), (2, 3), 2, 0.2), PX, PY)
    put(a, CLIP, PX, PY - PHT / 2 + 6)


# ------------------------------------------------------------------ overlays
LG = Image.open(LOGO).convert('RGBA')


def logo(w):
    return to_f(LG.resize((int(w), int(LG.height * w / LG.width)), Image.LANCZOS))


LOGO_S, LOGO_L = logo(210), logo(420)


def pill(text_, font, bg, fg, padx=34, h=74):
    tw = font.getlength(text_)
    w = int(tw + padx * 2)
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 26, w + 20, h + 26), radius=h // 2, fill=(60, 20, 50, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), radius=h // 2, fill=bg + (255,))
    d.text((20 + w / 2, 20 + h / 2 + 1), text_, font=font, fill=fg, anchor='mm')
    return to_f(im)


LABELS = [pill(e['label'], NF(900, 40), MAG, (255, 255, 255)) for e in ERAS]
CAPS = {'1': 'You can tell a lot about a home\nfrom its shopping list.',
        '2': 'In the first week, it’s the basics.\nAnd lots of questions.',
        '3': 'Then it starts to fill up\nwith their favourite things.',
        '4': 'Then come the moments\nyou’ll never forget.',
        '5': 'And one day, they add something\nto the list themselves.'}
_capc = {}


def caption_sprite(k):
    if k in _capc:
        return _capc[k]
    f = NF(800, 46)
    lines = CAPS[k].split('\n')
    w = int(max(f.getlength(l) for l in lines) + 80)
    h = 66 * len(lines) + 46
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 28, w + 20, h + 28), radius=34, fill=(60, 20, 50, 80))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), radius=34, fill=(255, 250, 246, 238))
    for i, l in enumerate(lines):
        d.text((20 + w / 2, 20 + 23 + 33 + i * 66), l, font=f, fill=PLUM, anchor='mm')
    _capc[k] = to_f(im)
    return _capc[k]


def captions(a, t):
    for k in CAPS:
        t0, t1 = VS[k] - 0.15, VS[k] + VD[k] + 0.3
        if t0 <= t <= t1:
            al = min(win(t, t0, t0 + 0.3), 1 - win(t, t1 - 0.3, t1))
            put(a, caption_sprite(k), W / 2, 1765 + (1 - eout(win(t, t0, t0 + 0.4))) * 24, al)


def chip(label):
    f = NF(800, 40)
    tw = f.getlength(label)
    w, h = int(tw + 130), 86
    im = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((15, 15, w + 15, h + 15), radius=43, fill=(255, 255, 255, 40), outline=(255, 212, 186, 255), width=3)
    d.ellipse((34, 33, 84, 83), fill=ORANGE)
    d.line((47, 58, 56, 68, 72, 48), fill=(255, 255, 255), width=6, joint='curve')
    d.text((104, 15 + h / 2), label, font=f, fill=(255, 255, 255), anchor='lm')
    return to_f(im)


CHIP1, CHIP2 = chip('You don’t need to be a parent'), chip('Full training and 24/7 support')


def text_spr(txt, font, fill):
    bb = font.getbbox(txt)
    im = Image.new('RGBA', (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - bb[0], 10 - bb[1]), txt, font=font, fill=fill)
    return to_f(im)


T_NEED1 = text_spr('Foster carers needed', NF(900, 76), (255, 255, 255))
T_NEED2 = text_spr('in Birmingham.', NF(900, 76), PEACH)
PIN = pill('BIRMINGHAM', NF(900, 34), ORANGE, (255, 255, 255), 30, 64)


def card(a, t):
    p = ease(win(t, CARD_T, CARD_T + 0.7))
    if p <= 0:
        return
    top = int(H - (H * 0.50) * p)
    g = np.linspace(0, 1, H - top, dtype=np.float32)[:, None, None] if H - top > 0 else None
    if g is None:
        return
    col = np.array(PLUM, np.float32) / 255 * (1 - 0.25 * g) + np.array(MAG, np.float32) / 255 * 0.25 * g
    a[top:] = a[top:] * 0.0 + col
    edge = np.exp(-((np.arange(H, dtype=np.float32) - top) / 30) ** 2)[:, None, None] * (np.arange(H)[:, None, None] < top)
    a *= 1 - 0.25 * edge
    y0 = top + 120
    k1 = eout(win(t, CARD_T + 0.4, CARD_T + 0.9))
    put(a, PIN, W / 2, y0, k1)
    put(a, T_NEED1, W / 2, y0 + 120 + (1 - k1) * 20, k1)
    put(a, T_NEED2, W / 2, y0 + 210 + (1 - k1) * 20, k1)
    for j, (c_, ph) in enumerate(((CHIP1, 1), (CHIP2, 2))):
        tc = on('6', ph) - 0.15
        kc = eout(win(t, tc, tc + 0.4))
        put(a, c_, W / 2, y0 + 360 + j * 112 + (1 - kc) * 20, kc)


END_BTN = pill('Start your enquiry', NF(900, 48), ORANGE, (255, 255, 255), 44, 100)


def end_card(a, t):
    p = ease(win(t, END_T, END_T + 0.6))
    if p <= 0:
        return a
    b = np.zeros_like(a)
    g = (_yy / H)[..., None]
    b[:] = np.array(PLUM, np.float32) / 255 * (1 - 0.3 * g) + np.array(MAG, np.float32) / 255 * 0.3 * g
    b += np.exp(-(((_xx / W - 0.5) / 0.5) ** 2 + ((_yy / H - 0.42) / 0.25) ** 2))[..., None] * 0.07
    ks = [eout(win(t, END_T + d_, END_T + d_ + 0.5)) for d_ in (0.2, 0.45, 0.8, 1.1)]
    put(b, LOGO_BADGE, W / 2, 520, ks[0])
    put(b, END_BTN, W / 2, 860 + (1 - ks[1]) * 20, ks[1], 0.94 + 0.06 * back(win(t, END_T + 0.45, END_T + 1.0)))
    put(b, T_OBL, W / 2, 990, ks[2])
    put(b, T_PHONE, W / 2, 1180, ks[3])
    put(b, T_WEB, W / 2, 1260, ks[3])
    for j, spr in enumerate(LET_S):                                     # the HOME magnets again
        kj = back(win(t, END_T + 1.3 + j * 0.12, END_T + 1.75 + j * 0.12), 1.2)
        put(b, spr, W / 2 - 205 + j * 137, 1530 + (1 - min(1, kj)) * 60, min(1, kj * 1.5), 0.85, HOME_POS[j][2])
    return a * (1 - p) + b * p


def logo_badge():
    lg = Image.fromarray((LOGO_L * 255).astype(np.uint8), 'RGBA')
    im = Image.new('RGBA', (lg.width + 90, lg.height + 70), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=36, fill=(255, 255, 255, 255))
    im.alpha_composite(lg, (45, 35))
    return to_f(im)


LOGO_BADGE = logo_badge()
T_OBL = text_spr('It carries no obligation.', NF(700, 40), PEACH)
T_PHONE = text_spr('0161 241 1332', NF(900, 58), (255, 255, 255))
T_WEB = text_spr('organicfostering.co.uk', NF(700, 40), PEACH)


# ------------------------------------------------------------------ camera and frame
def camera(t):
    """zoom and centre of view"""
    keys = [(0.0, 1.00, 540, 960), (VS['2'] - 0.2, 1.10, 540, 900), (ERA_T[1], 1.10, 540, 900), (ERA_T[1] + 0.9, 1.03, 540, 960),
            (VS['3'] + 0.6, 1.10, 540, 900), (ERA_T[2] + 0.1, 1.08, 540, 920), (ERA_T[2] + 0.9, 1.02, 540, 960),
            (VS['4'] + 0.5, 1.09, 540, 900), (ERA_T[3] + 0.1, 1.08, 540, 920), (ERA_T[3] + 0.9, 1.10, 540, 880),
            (on('5', 1) + 0.9, 1.00, 540, 960), (CARD_T, 1.0, 540, 960), (DUR, 1.0, 540, 960)]
    for (ta, za, xa, ya), (tb, zb, xb, yb) in zip(keys, keys[1:]):
        if ta <= t <= tb:
            p = ease((t - ta) / max(1e-6, tb - ta))
            return za + (zb - za) * p, xa + (xb - xa) * p, ya + (yb - ya) * p
    return 1.0, 540, 960


def frame(t):
    a = FRIDGE.copy()
    items(a, t)
    letters(a, t)
    notepad(a, t)
    z, cx, cy = camera(t)
    z *= 1.0 + 0.004 * math.sin(t * 0.9)
    cx += 3 * math.sin(t * 0.7)
    cy += 3 * math.cos(t * 0.55)
    cx = min(max(cx, W / (2 * z)), W - W / (2 * z))
    cy = min(max(cy, H / (2 * z)), H - H / (2 * z))
    M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
    a = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    rr = np.hypot(_xx / W - 0.45, (_yy / H - 0.45) * 0.9)
    a *= (1 - 0.22 * np.clip(rr * 1.7 - 0.35, 0, 1) ** 1.6)[..., None]
    a = a * np.array([1.0, 0.985, 0.955], np.float32) + 0.01
    if t < CARD_T + 0.7:
        put(a, LOGO_S, 160, 96)
        i = era_at(t)
        if t >= VS['2'] - 0.4:
            kl = eout(win(t, max(VS['2'] - 0.4, ERA_T[i] + TEAR * 0.5), max(VS['2'] - 0.4, ERA_T[i] + TEAR * 0.5) + 0.35)) if i else eout(win(t, VS['2'] - 0.4, VS['2'] - 0.05))
            put(a, LABELS[i], W - 40 - LABELS[i].shape[1] / 2, 96, kl, 0.9 + 0.1 * kl)
        captions(a, t)
    card(a, t)
    a = end_card(a, t)
    a += np.random.default_rng(int(t * FPS)).normal(0, 0.012, (H, W))[..., None].astype(np.float32)
    a = a * min(1.0, t / 0.4) * (1 - win(t, DUR - 0.45, DUR))
    return np.clip(a, 0, 1)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            tt = float(ts)
            p = f'{SCRATCH}/list_{tt:05.2f}.jpg'
            Image.fromarray((frame(tt) * 255).astype(np.uint8)).save(p, quality=88)
            print(p)
        return
    print('timeline', VS, 'eras', [round(x, 2) for x in ERA_T], 'DUR', DUR)
    subprocess.run([sys.executable, os.path.join(HERE, 'audio_list.py')], check=True)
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
