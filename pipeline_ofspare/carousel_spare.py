"""Organic Fostering carousel "The Spare Room Audit" - 7 slides, 1080x1350 (4:5).
One room, one camera. The finished lived-in room (ElevenLabs Seedream 5 Lite, workspace_spareroom/img/full.png) and an
empty version of it (Seedream 5.5 edit, aligned back onto the original with SIFT + homography: empty_warp.png).
Each slide starts from the empty room and reveals one more sign of a young person settling in, taken from the finished
room with feathered masks, so every slide is the same room in the same light.
Reference style: bold two-tone Nunito headlines, hand drawn magenta circle and arrow on the new item, warm grade,
the last slide in full with the dark torn footer band (CTA, contact row, small allowance), brand blobs and leaves.
No exclamation marks, no em dashes. -> reel/organic_fostering/spare_room_audit/"""
import os, sys, importlib.util
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('pw', os.path.join(ROOT, 'pipeline_ofpencil', 'post_pencil_warm.py'))
PW = importlib.util.module_from_spec(_s)
_s.loader.exec_module(PW)
R, CT = PW.R, PW.CT
text, paste, rrect, hx = CT.text, CT.paste, CT.rrect, CT.hx
PLUM, MAG, ORANGE, GREEN, PEACH, BLUSH, WHITE = PW.PLUM, PW.MAG, PW.ORANGE, PW.GREEN, PW.PEACH, PW.BLUSH, PW.WHITE
DARK, PINK, trim, put = PW.DARK, PW.PINK, PW.trim, PW.put
W, H = 1080, 1350
WS = f'{ROOT}/workspace_spareroom'
OUT = f'{ROOT}/reel/organic_fostering/spare_room_audit'
Y0 = 70                     # crop of the 1080x1440 scaled render
K = 1080 / 810              # preview (810x1080) coords -> scaled render coords

ITEMS = ['rucksack', 'trainers', 'drawing', 'hoodie', 'cards', 'throw']
# slide: (line1, line2, accent colour for line2, sub, item revealed on this slide, circle centre/radius in preview coords)
SLIDES = [
    ('You already have', 'a spare room.', MAG, "Here's what it could become.", None, None),
    ('It starts with', 'a rucksack.', MAG, "Not unpacked yet. And that's okay.\nSettling in takes time.", 'rucksack', (137, 880, 105)),
    ('Trainers kicked off', 'on the rug.', ORANGE, "The first sign they're starting\nto feel at home.", 'trainers', (512, 946, 78)),
    ('A drawing', 'on the wall.', MAG, "Their first one here.\nIt won't be the last.", 'drawing', (430, 594, 82)),
    ('A hoodie that lives', 'on that chair now.', ORANGE, 'Completely normal.\nAsk any parent.', 'hoodie', (655, 700, 100)),
    ('Birthday cards', 'on the shelf.', MAG, 'More than one.\nFrom people who care.', 'cards', (640, 524, 128)),
    ('The room was', 'always there.', MAG, 'The difference is you.', 'throw', None),
]


def load():
    A = cv2.imread(f'{WS}/img/full.png').astype(np.float32) / 255
    B = cv2.imread(f'{WS}/img/empty_warp.png').astype(np.float32) / 255
    cov = (cv2.imread(f'{WS}/img/cover_mask.png', 0) > 0).astype(np.float32)
    masks = {}
    for n in ITEMS:
        m = cv2.imread(f'{WS}/img/m_{n}.png', 0).astype(np.float32) / 255
        masks[n] = m
    kk = 2304 / 810
    masks['drawing'][int(544 * kk):int(642 * kk), int(360 * kk):int(498 * kk)] = 1
    # the throw: swap the whole duvet so the folds stay consistent, minus the rucksack
    k = 2304 / 810
    poly = np.array([(128, 716), (588, 716), (614, 940), (62, 945), (70, 840), (110, 750)], np.float32) * k
    m = np.zeros(A.shape[:2], np.float32)
    cv2.fillPoly(m, [poly.astype(np.int32)], 1)
    hsv = cv2.cvtColor((A * 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    mustard = ((hsv[..., 0] > 8) & (hsv[..., 0] < 30) & (hsv[..., 1] > 110)).astype(np.uint8)
    mustard = cv2.dilate(cv2.morphologyEx(mustard, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), np.ones((7, 7), np.uint8))
    masks['rucksack'] = masks['rucksack'] * (1 - mustard * m)
    masks['throw'] = np.clip(m - cv2.dilate(masks['rucksack'], np.ones((15, 15), np.uint8)), 0, 1)
    # colour-match the empty render to the original with one smooth gain field, measured where both agree
    union = np.clip(sum(masks.values()), 0, 1)
    w = cov * (1 - cv2.dilate(union, np.ones((31, 31), np.uint8)))
    lo = (288, 384)
    wl = cv2.resize(w, lo, interpolation=cv2.INTER_AREA).astype(np.float64)
    Al = cv2.resize(A * w[..., None], lo, interpolation=cv2.INTER_AREA).astype(np.float64)
    Bl = cv2.resize(B * w[..., None], lo, interpolation=cv2.INTER_AREA).astype(np.float64)
    g = np.ones(Al.shape, np.float64)
    ok = wl > 0.5
    g[ok] = (Al[ok] / wl[ok][:, None] + 1e-3) / (Bl[ok] / wl[ok][:, None] + 1e-3)
    known = ok.astype(np.float64)
    for _ in range(60):                       # push known gains into the masked holes
        gb = cv2.GaussianBlur(g * known[..., None], (0, 0), 4)
        kb = cv2.GaussianBlur(known, (0, 0), 4)[..., None]
        fill = gb / np.maximum(kb, 1e-6)
        g = np.where(ok[..., None], g, np.where(kb > 1e-3, fill, g))
        known = np.maximum(known, (kb[..., 0] > 1e-3).astype(np.float64))
    g = cv2.GaussianBlur(g, (0, 0), 3)
    gain = cv2.resize(g.astype(np.float32), (A.shape[1], A.shape[0]), interpolation=cv2.INTER_CUBIC)
    gain = np.clip(gain, 0.9, 1.1)
    x = B * gain
    Bc = np.where(x > 0.85, 0.85 + 0.15 * np.tanh((x - 0.85) / 0.15), x).astype(np.float32)   # soft roll-off, no clipped flats
    hard = {n: cv2.dilate(m, np.ones((9, 9), np.uint8)) * cov for n, m in masks.items()}
    return A, Bc, hard


def room(A, B, soft, shown, y0=Y0):
    """The original room with every item not yet shown replaced by the empty room."""
    hide = np.zeros(A.shape[:2], np.float32)
    for n in ITEMS:
        if n not in shown:
            hide = np.maximum(hide, soft[n])
    for n in shown:                                   # an item already shown always wins over a neighbour's patch
        hide = hide * (1 - cv2.erode(soft[n], np.ones((5, 5), np.uint8)))
    a = cv2.GaussianBlur(hide, (0, 0), 7)[..., None]
    img = A * (1 - a) + B * a
    img = cv2.resize(img, (1080, 1440), interpolation=cv2.INTER_AREA)[:, :, ::-1]
    if y0 + H > img.shape[0]:
        img = np.concatenate([img, np.repeat(img[-1:], y0 + H - img.shape[0], 0)])
    return np.ascontiguousarray(img[y0:y0 + H])


def grade(c, warm=0.0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.16 * np.clip(((xx - 540) / 820) ** 2 + ((yy - 760) / 900) ** 2, 0, 1)
    c = c * v[..., None]
    if warm:
        lamp = np.exp(-(((xx - 125) / 260) ** 2 + ((yy - 862) / 260) ** 2))[..., None]
        c = c * (1 - 0.06 * warm) * np.array([1.04, 0.99, 0.93], np.float32) + lamp * warm * 0.16 * np.array([1, 0.7, 0.35], np.float32)
    return np.clip(c, 0, 1)


def brush_circle(c, cx, cy, r, col, seed=0, th=7):
    rng = np.random.default_rng(seed)
    t = np.linspace(0.15, 2 * np.pi + 0.75, 160)
    rr = r * (1 + 0.06 * np.sin(t * 2 + rng.uniform(0, 6)) + np.linspace(0, 0.1, len(t)))
    pts = np.stack([cx + rr * np.cos(t) * 1.08, cy + rr * np.sin(t) * 0.92], 1)
    m = np.zeros((H, W), np.float32)
    cv2.polylines(m, [np.round(pts * 4).astype(np.int32)], False, 1, th, cv2.LINE_AA, shift=2)
    m = cv2.GaussianBlur(m, (0, 0), 0.7)[..., None] * 0.95
    c[:] = c * (1 - m) + col * m


def brush_arrow(c, p0, p1, bend, col, th=6):
    p0, p1 = np.array(p0, np.float32), np.array(p1, np.float32)
    mid = (p0 + p1) / 2
    nrm = np.array([-(p1 - p0)[1], (p1 - p0)[0]], np.float32)
    nrm /= np.linalg.norm(nrm) + 1e-6
    ctl = mid + nrm * bend
    t = np.linspace(0, 1, 60)[:, None]
    pts = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * ctl + t ** 2 * p1
    m = np.zeros((H, W), np.float32)
    cv2.polylines(m, [np.round(pts * 4).astype(np.int32)], False, 1, th, cv2.LINE_AA, shift=2)
    d = pts[-1] - pts[-6]
    d /= np.linalg.norm(d) + 1e-6
    for s in (1, -1):
        a = np.radians(150 * s)
        hd = np.array([d[0] * np.cos(a) - d[1] * np.sin(a), d[0] * np.sin(a) + d[1] * np.cos(a)]) * 26
        q = pts[-1] + hd
        cv2.line(m, tuple(np.round(pts[-1] * 4).astype(int)), tuple(np.round(q * 4).astype(int)), 1, th, cv2.LINE_AA, shift=2)
    m = cv2.GaussianBlur(m, (0, 0), 0.7)[..., None] * 0.95
    c[:] = c * (1 - m) + col * m


def counter(i):
    t = trim(text(f'{i + 1:02d} / {len(SLIDES):02d}', 'n900', 18, tuple(PLUM), 0.12))
    p = rrect(t.shape[1] + 36, 40, 20, WHITE)
    p[..., 3] *= 0.75
    paste(p, t, 18, 20 - t.shape[0] / 2)
    return p


def headline(c, i, l1, l2, col2, sub, y=150, size=70, sub_w='n700', sub_s=31, sub_col=None):
    a = trim(text(l1, 'n900', size, tuple(PLUM)))
    b = trim(text(l2, 'n900', size, tuple(col2)))
    x = 64
    put(c, a, x, y, (14, 0.18, 4))
    y2 = y + a.shape[0] + 16
    put(c, b, x - 2, y2, (14, 0.18, 4))
    y3 = y2 + b.shape[0] + 26
    ends = []
    for ln in sub.split('\n'):
        t = trim(text(ln, sub_w, sub_s, tuple(PLUM * 0.85 + DARK * 0.15 if sub_col is None else sub_col)))
        paste(c, t, x + 2, y3)
        ends.append((x + 2 + t.shape[1], y3 + t.shape[0] / 2))
        y3 += t.shape[0] + 12
    return ends, y3, x - 2 + b.shape[1], y2 + b.shape[0] / 2


def footer(c):
    by = 1000
    PW.torn_band(c, by, DARK)
    PW.blob(c, -10, H + 10, 150, ORANGE)
    PW.blob(c, 92, H + 40, 96, MAG)
    PW.leaf(c, 30, 1290, 150, 64, -38, GREEN)
    PW.blob(c, W + 20, H - 40, 140, MAG)
    PW.blob(c, W - 70, H + 30, 100, ORANGE)
    PW.leaf(c, W - 20, 1300, 140, 60, -142, GREEN)
    s1 = trim(text('If you have a spare room, you might already', 'n800', 30, tuple(WHITE)))
    s2 = trim(text('have what it takes.', 'n900', 30, tuple(PLUM)))
    sy = by + 42
    put(c, s1, (W - s1.shape[1]) / 2, sy, (8, 0.5, 3))
    sy2 = sy + s1.shape[0] + 14
    padw = 14
    sw = PW.swipe(s2.shape[1] + 2 * padw, 46, PINK, 3)
    sx2 = (W - s2.shape[1]) / 2
    paste(c, sw, sx2 - padw, sy2 + s2.shape[0] / 2 - 23 + 2)
    paste(c, s2, sx2, sy2)
    bt = text('Start your enquiry', 'n900', 32, tuple(WHITE))
    pw, ph = bt.shape[1] + 64, 68
    pill = rrect(pw, ph, ph // 2, MAG)
    paste(pill, bt, 32, ph / 2 - bt.shape[0] / 2)
    px, py = (W - pw) / 2, sy2 + s2.shape[0] + 26
    put(c, pill, px, py, (14, 0.55, 6))
    PW.strokes(c, px + pw + 14, py + 22, 25, GREEN, 3, 30, 9, 32)
    PW.strokes(c, px - 14, py + 48, 205, GREEN, 3, 30, 9, 32)
    no = text('It carries no obligation', 'n700', 16, tuple(BLUSH))
    paste(c, no, (W - no.shape[1]) / 2, py + ph)
    cy = py + ph + 30
    ph_ic, gl_ic = PW.icon_badge('phone', 42), PW.icon_badge('globe', 42)
    t1 = trim(text('0161 241 1332', 'n800', 25, tuple(WHITE)))
    t2 = trim(text('organicfostering.co.uk', 'n800', 25, tuple(WHITE)))
    da = np.zeros((40, 40), np.float32)
    cv2.circle(da, (20, 20), 16, 1, -1, cv2.LINE_AA)
    dot = np.dstack([np.ones((10, 10, 3), np.float32) * GREEN, cv2.resize(da, (10, 10), interpolation=cv2.INTER_AREA)])
    row, gaps = [ph_ic, t1, dot, gl_ic, t2], [12, 22, 22, 12, 0]
    x = (W - (sum(r.shape[1] for r in row) + sum(gaps))) / 2
    for r_, gp in zip(row, gaps):
        paste(c, r_, x, cy + 21 - r_.shape[0] / 2)
        x += r_.shape[1] + gp
    al = text('Fostering allowance: £430.88 a week for each child in your care, to help meet their everyday needs (£22,405.76 a year*)',
              'n700', 14, tuple(BLUSH * 0.92 + WHITE * 0.08))
    paste(c, al, (W - al.shape[1]) / 2, cy + 46)
    fp = text('*Based on continuous placements for 52 weeks at the same allowance rate.', 'n700', 11, tuple(BLUSH * 0.7 + DARK * 0.3))
    paste(c, fp, (W - fp.shape[1]) / 2, cy + 68)


def slide(i, A, B, soft):
    l1, l2, col2, sub, item, circ = SLIDES[i]
    shown = [n for n in ITEMS[:ITEMS.index(item) + 1]] if item else []
    last = i == len(SLIDES) - 1
    c = grade(room(A, B, soft, shown, 300 if last else Y0), warm=1.0 if last else 0.0).copy()
    paste(c, R.logo_colour(170), 58, 40)
    if i < len(SLIDES) - 1:
        cn = counter(i)
        paste(c, cn, W - 58 - cn.shape[1], 52)
    if last:
        ends, ybot, l2x, l2y = headline(c, i, l1, l2, col2, sub, y=134, size=64, sub_w='n900', sub_s=44, sub_col=ORANGE)
    else:
        ends, ybot, l2x, l2y = headline(c, i, l1, l2, col2, sub, size=70 if i else 78)
    if circ:
        cx, cy, r = circ[0] * K, circ[1] * K - Y0, circ[2] * K * 0.86
        brush_circle(c, cx, cy, r, MAG, i)
        ex, ey = ends[-1]
        tgt = np.array([ex + 10, ybot + 10], np.float32)
        dirv = np.array([cx, cy], np.float32) - tgt
        dirv /= np.linalg.norm(dirv)
        p1 = np.array([cx, cy]) - dirv * (r + 18)
        p0 = p1 - dirv * min(170, max(90, np.linalg.norm(np.array([cx, cy]) - tgt) - r - 30))
        brush_arrow(c, tuple(p0), tuple(p1), -34 if dirv[0] > 0 else 34, MAG)
    if i == 0:
        sw = trim(text('Swipe', 'n900', 22, tuple(WHITE)))
        p = rrect(sw.shape[1] + 86, 52, 26, MAG)
        paste(p, sw, 26, 26 - sw.shape[0] / 2)
        ar = np.zeros((52, 52), np.float32)
        cv2.line(ar, (8 * 4, 26 * 4), (34 * 4, 26 * 4), 1, 12, cv2.LINE_AA, shift=2)
        cv2.line(ar, (24 * 4, 16 * 4), (35 * 4, 26 * 4), 1, 12, cv2.LINE_AA, shift=2)
        cv2.line(ar, (24 * 4, 36 * 4), (35 * 4, 26 * 4), 1, 12, cv2.LINE_AA, shift=2)
        paste(p, np.dstack([np.ones((52, 52, 3), np.float32), ar]), sw.shape[1] + 34, 0)
        put(c, p, W - 64 - p.shape[1], H - 64 - p.shape[0], (12, 0.35, 5))
    if last:
        PW.strokes(c, l2x + 16, l2y, 10, ORANGE, 3, 34, 10, 38)
        footer(c)
    return np.clip(c, 0, 1)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    A, B, soft = load()
    which = [int(a) for a in sys.argv[1:]] or range(len(SLIDES))
    for i in which:
        out = (slide(i, A, B, soft) * 255 + 0.5).astype(np.uint8)
        Image.fromarray(out).save(f'{OUT}/spare_room_audit_{i + 1}.jpg', quality=95)
        print('saved', i + 1)
