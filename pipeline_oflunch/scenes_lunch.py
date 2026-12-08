"""Organic Fostering reel "The Lunchbox Notes" - scene stills, 1080x1920.
One lunchbox, one camera (ElevenLabs Seedream 5 Lite, workspace_lunchbox/img/full.png) and the same shot after school
with everything eaten (Seedream 5.5 edit, aligned back with SIFT + homography: empty_warp.png).
Each morning a new sticky note in the carer's handwriting sits inside the lid (drawn in code, lit by the scene).
On Friday afternoon the lunchbox comes home empty, with a note back in a child's handwriting.
No child on screen. No exclamation marks, no em dashes. -> reel/organic_fostering/lunchbox_notes/scenes/"""
import os, sys, importlib.util
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('pw', os.path.join(ROOT, 'pipeline_ofpencil', 'post_pencil_warm.py'))
PW = importlib.util.module_from_spec(_s)
_s.loader.exec_module(PW)
R, CT = PW.R, PW.CT
text, paste, rrect, hx = CT.text, CT.paste, CT.rrect, CT.hx
PLUM, MAG, ORANGE, GREEN, PEACH, BLUSH, WHITE = PW.PLUM, PW.MAG, PW.ORANGE, PW.GREEN, PW.PEACH, PW.BLUSH, PW.WHITE
trim, put = PW.trim, PW.put
W, H = 1080, 1920
WS = f'{ROOT}/workspace_lunchbox'
OUT = f'{ROOT}/reel/organic_fostering/lunchbox_notes/scenes'
CAVEAT = f'{ROOT}/workspace_sol/fonts/Caveat-700.ttf'
CHILD = f'{WS}/fonts/Schoolbell.ttf'
INK_BLUE = hx('#27306B')
PENCIL = hx('#3C3B44')
K = 1080 / 1728                         # source -> base output scale
LID_C = (538, 631)                      # centre of the inside of the lid, base output coords
BOX = (302, 826, 781, 1146)             # lunchbox compartments, base output coords
ZC, Z = (540, 820), 1.5                 # day shots: zoom about this point

NOTES = [  # day, note colour, lines, rotation
    ('MONDAY', hx('#FFE58A'), ['Good luck', 'today.', 'x'], -3.0),
    ('TUESDAY', hx('#F9C5D5'), ['Proud of you', 'for trying.', 'x'], 2.4),
    ('WEDNESDAY', hx('#C9ECC4'), ['Pasta tonight.', 'Your pick.'], -1.8),
    ('THURSDAY', hx('#C8DDF6'), ['Big test.', "You've got this."], 3.0),
    ('FRIDAY', hx('#FFD4BA'), ['Football after', "school? I'll bring", 'the snacks.'], -2.6),
]


def load():
    A = cv2.imread(f'{WS}/img/full.png').astype(np.float32) / 255
    B = cv2.imread(f'{WS}/img/empty_warp.png').astype(np.float32) / 255
    # only take the lunchbox from the "after school" shot, so the rest of the frame is pixel identical
    m = np.zeros(A.shape[:2], np.float32)
    x0, y0, x1, y1 = [int(v / K) for v in BOX]
    cv2.rectangle(m, (x0 - 30, y0 - 30), (x1 + 30, y1 + 30), 1, -1)
    m = cv2.GaussianBlur(m, (0, 0), 14)[..., None]
    B = A * (1 - m) + B * m
    return A[..., ::-1].copy(), B[..., ::-1].copy()


def view(src, zoom=1.0, centre=ZC):
    """Render the 1080x1920 frame from the full-res source at a zoom about a point (base output coords)."""
    s = K * zoom
    if zoom == 1.0:
        M = np.float32([[K, 0, 0], [0, K, 0]])
    else:                                   # base point p -> (p - centre) * zoom + frame centre
        M = np.float32([[s, 0, W / 2 - centre[0] * zoom], [0, s, H / 2 - centre[1] * zoom]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def to_view(p, zoom):
    if zoom == 1.0:
        return np.array(p, np.float32)
    return (np.array(p, np.float32) - ZC) * zoom + (W / 2, H / 2)


def hand(lines, font, size, col, lh=1.08, jitter=0.0, seed=0):
    f = ImageFont.truetype(font, size)
    rng = np.random.default_rng(seed)
    asc, desc = f.getmetrics()
    wmax = int(max(f.getlength(l) for l in lines)) + 40
    hgt = int(len(lines) * size * lh) + desc + 40
    im = Image.new('L', (wmax, hgt), 0)
    d = ImageDraw.Draw(im)
    y = 16
    for l in lines:
        x = 20 + (wmax - 40 - f.getlength(l)) / 2
        d.text((x + rng.normal(0, jitter * 4), y + rng.normal(0, jitter * 2)), l, font=f, fill=255)
        y += size * lh
    a = np.asarray(im, np.float32) / 255
    a = cv2.GaussianBlur(a, (0, 0), 0.5)
    return np.dstack([np.ones(a.shape + (3,), np.float32) * col, a])


def sticky(col, lines, size=380, seed=0):
    rng = np.random.default_rng(seed)
    n = np.zeros((size, size, 4), np.float32)
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    shade = 1 - 0.06 * (yy / size) - 0.03 * (xx / size)
    paper = col[None, None] * shade[..., None]
    paper[:46] *= 0.965                                              # the adhesive strip
    grain = cv2.GaussianBlur(rng.normal(0, 1, (size, size)).astype(np.float32), (0, 0), 1.2)[..., None] * 0.012
    paper = np.clip(paper + grain, 0, 1)
    a = np.ones((size, size), np.float32)
    # lifted bottom-right corner
    c = 46
    tri = (xx + yy) > (2 * size - c)
    a[tri] = 0
    lift = ((xx + yy) > (2 * size - c * 2)) & ~tri
    paper[lift] *= 0.93
    n[..., :3], n[..., 3] = paper, a
    t = hand(lines, CAVEAT, 84 if len(lines) < 3 else 72, INK_BLUE, 1.0, 0.4, seed)
    k = min(1, (size - 60) / t.shape[1])
    if k < 1:
        t = cv2.resize(t, (int(t.shape[1] * k), int(t.shape[0] * k)), interpolation=cv2.INTER_AREA)
    paste(n, t, (size - t.shape[1]) / 2, (size - t.shape[0]) / 2 + 14)
    return n


def lined_note(lines, w=600, h=330, seed=4):
    rng = np.random.default_rng(seed)
    n = np.zeros((h, w, 4), np.float32)
    n[..., :3] = hx('#FBFAF5')
    for y in range(70, h - 10, 44):
        n[y:y + 2, :, :3] = n[y:y + 2, :, :3] * 0.5 + hx('#8FB4E3') * 0.5
    n[:, 64:66, :3] = n[:, 64:66, :3] * 0.4 + hx('#E7868B') * 0.6
    # torn top edge
    a = np.ones((h, w), np.float32)
    edge = 10 + np.cumsum(rng.normal(0, 1.2, w)) * 0.4
    edge = edge - edge.min() + 3
    for x in range(w):
        a[:int(edge[x]), x] = 0
    # a fold down the middle
    n[:, w // 2 - 3:w // 2 + 3, :3] *= 0.95
    n[..., 3] = cv2.GaussianBlur(a, (0, 0), 0.6)
    t = hand(lines, CHILD, 56, PENCIL, 1.12, 1.2, seed)
    paste(n, t, 84, 40)
    # a little drawn heart after the last line
    m = np.zeros((h * 4, w * 4), np.float32)
    tt = np.linspace(0, 2 * np.pi, 80)
    hxp, hyp = 16 * np.sin(tt) ** 3, -(13 * np.cos(tt) - 5 * np.cos(2 * tt) - 2 * np.cos(3 * tt) - np.cos(4 * tt))
    cx, cy = 84 + t.shape[1] + 8, 40 + t.shape[0] - 50
    pts = np.stack([cx + hxp * 1.1, cy + hyp * 1.1], 1) * 4
    cv2.polylines(m, [pts.astype(np.int32)], True, 1, 14, cv2.LINE_AA)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)[..., None]
    n[..., :3] = n[..., :3] * (1 - m) + MAG * m
    return n


def place(c, spr, cx, cy, rot, shadow=(10, 0.35, (5, 9)), light=None):
    h, w = spr.shape[:2]
    big = np.zeros((int(h * 1.5), int(w * 1.5), 4), np.float32)
    paste(big, spr, (big.shape[1] - w) / 2, (big.shape[0] - h) / 2)
    M = cv2.getRotationMatrix2D((big.shape[1] / 2, big.shape[0] / 2), rot, 1.0)
    big = cv2.warpAffine(big, M, (big.shape[1], big.shape[0]), flags=cv2.INTER_CUBIC)
    x, y = cx - big.shape[1] / 2, cy - big.shape[0] / 2
    sh = cv2.GaussianBlur(big[..., 3], (0, 0), shadow[0]) * shadow[1]
    S = np.dstack([np.zeros(big.shape[:2] + (3,), np.float32), sh])
    paste(c, S, x + shadow[2][0], y + shadow[2][1])
    if light is not None:
        X0, Y0 = int(round(x)), int(round(y))
        reg = light[max(0, Y0):Y0 + big.shape[0], max(0, X0):X0 + big.shape[1]]
        if reg.shape[:2] == big.shape[:2]:
            big = big.copy()
            big[..., :3] = np.clip(big[..., :3] * reg[..., None], 0, 1)
    paste(c, big, x, y)


def lightmap(img):
    """How the sunlight falls across the frame, relative to the lid's own average."""
    g = cv2.GaussianBlur(img.mean(2), (0, 0), 25)
    lx, ly = int(LID_C[0]), int(LID_C[1])
    ref = g[ly - 60:ly + 60, lx - 120:lx + 120].mean()
    return np.clip(0.55 + 0.45 * g / ref, 0.8, 1.12)


def grad(c, top=0.55, bot=0.0, top_h=620, bot_h=520):
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    t = np.clip(1 - yy / top_h, 0, 1) ** 1.4 * top
    b = np.clip((yy - (H - bot_h)) / bot_h, 0, 1) ** 1.4 * bot
    tint = hx('#2A1220')
    c[:] = c * (1 - t - b) + tint * (t + b)


def day_pill(day):
    t = trim(text(day, 'n900', 30, tuple(PLUM), 0.22))
    p = rrect(t.shape[1] + 64, 66, 33, WHITE)
    paste(p, t, 32, 33 - t.shape[0] / 2)
    return p


def week_dots(c, k):
    days = 'MTWTF'
    x0 = W / 2 - 2 * 74
    for i, d in enumerate(days):
        on = i <= k
        r = 30
        disc = rrect(2 * r, 2 * r, r, MAG if i == k else (WHITE if on else WHITE))
        if not on:
            disc[..., 3] *= 0.35
        elif i < k:
            disc[..., :3] = PEACH
        t = trim(text(d, 'n900', 24, tuple(WHITE if i == k else PLUM)))
        paste(disc, t, r - t.shape[1] / 2, r - t.shape[0] / 2)
        put(c, disc, x0 + i * 74 - r, 1640, (8, 0.3, 3))


def scene_hook(A):
    c = view(A, 1.0).copy()
    grad(c, 0.62, 0.0, 760)
    l1 = trim(text('Every morning,', 'n900', 84, tuple(WHITE)))
    l2 = trim(text('a note in', 'n900', 84, tuple(PEACH)))
    l3 = trim(text('the lunchbox.', 'n900', 84, tuple(PEACH)))
    y = 190
    for t in (l1, l2, l3):
        put(c, t, (W - t.shape[1]) / 2, y, (14, 0.55, 5))
        y += t.shape[0] + 18
    lg = R.logo_white(190)
    put(c, lg, (W - lg.shape[1]) / 2, 70, (8, 0.4, 3))
    return c


def scene_day(A, k):
    day, col, lines, rot = NOTES[k]
    base = view(A, Z)
    c = base.copy()
    lc = to_view(LID_C, Z)
    place(c, sticky(col, lines, 430, k), lc[0], lc[1] + 4, rot, light=lightmap(base))
    grad(c, 0.5, 0.45, 520, 460)
    p = day_pill(day)
    put(c, p, (W - p.shape[1]) / 2, 140, (12, 0.4, 5))
    week_dots(c, k)
    return c


def scene_home(A, B):
    base = view(B, Z)
    c = base.copy()
    lm = lightmap(base)
    day, col, lines, rot = NOTES[-1]
    lc = to_view(LID_C, Z)
    place(c, sticky(col, lines, 430, 4), lc[0], lc[1] + 4, rot, light=lm)
    bc = to_view(((BOX[0] + BOX[2]) / 2, (BOX[1] + BOX[3]) / 2), Z)
    place(c, lined_note(['Thanks for the', 'sandwiches.', 'And everything.'], 640, 360), bc[0] - 6, bc[1] + 6, 3.5,
          shadow=(12, 0.4, (6, 10)), light=lm)
    grad(c, 0.5, 0.45, 520, 460)
    p = day_pill('FRIDAY, 3:30PM')
    put(c, p, (W - p.shape[1]) / 2, 140, (12, 0.4, 5))
    return c


def scene_end(B):
    c = view(B, 1.0).copy()
    c[:] = cv2.GaussianBlur(c, (0, 0), 6)
    c[:] = c * 0.18 + PLUM * 0.82
    lg = R.logo_white(250)
    put(c, lg, (W - lg.shape[1]) / 2, 250, (8, 0.3, 3))
    l1 = trim(text('Small things,', 'n900', 92, tuple(WHITE)))
    l2 = trim(text('every day.', 'n900', 92, tuple(WHITE)))
    l3 = trim(text("That's fostering.", 'n900', 92, tuple(PEACH)))
    y = 560
    for t in (l1, l2, l3):
        put(c, t, (W - t.shape[1]) / 2, y, (14, 0.4, 5))
        y += t.shape[0] + 22
    bt = trim(text('Start your enquiry', 'n900', 40, tuple(WHITE)))
    pw, ph = bt.shape[1] + 90, 96
    pill = rrect(pw, ph, ph // 2, MAG)
    paste(pill, bt, 45, (ph - bt.shape[0]) / 2)
    py = y + 80
    put(c, pill, (W - pw) / 2, py, (14, 0.4, 6))
    no = trim(text('It carries no obligation', 'n700', 28, tuple(BLUSH)))
    paste(c, no, (W - no.shape[1]) / 2, py + ph + 22)
    ct = trim(text('0161 241 1332  ·  organicfostering.co.uk', 'n800', 32, tuple(WHITE)))
    paste(c, ct, (W - ct.shape[1]) / 2, py + ph + 110)
    al = trim(text('Fostering allowance: £430.88 a week for each child in your care*', 'n700', 22, tuple(BLUSH)))
    paste(c, al, (W - al.shape[1]) / 2, H - 260)
    fp = trim(text('*To help meet their everyday needs. £22,405.76 a year, based on continuous placements for 52 weeks.', 'n700', 17,
                   tuple(BLUSH * 0.8 + PLUM * 0.2)))
    paste(c, fp, (W - fp.shape[1]) / 2, H - 222)
    return c


def all_scenes():
    A, B = load()
    out = [('01_hook', scene_hook(A))]
    for k in range(5):
        out.append((f'{k + 2:02d}_{NOTES[k][0].lower()}', scene_day(A, k)))
    out.append(('07_home', scene_home(A, B)))
    out.append(('08_end', scene_end(B)))
    return out


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, img in all_scenes():
        Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f'{OUT}/{name}.jpg', quality=93)
        print('saved', name)
