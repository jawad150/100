"""Organic Fostering reel "The Fostering Receipt" - 1080x1920, 30 fps, 35 s.
A 3D receipt printer (Blender) prints the fostering allowance line by line (JetBrains Mono receipt type), big callouts
pop for each total, a FOR ALL THREE stamp, the receipt tears off in a burst of leaf confetti, then PRICELESS tickets
slide over three AI family stills (Seedream 5 Lite), and a plum end card closes it. Voice: ElevenLabs "Liam".
Figures (client-supplied): £430.88 per child per week; x3 = £1,292.64 a week; £5,601.44 a month (average);
£67,217.28 a year (52 weeks, continuous placement, same rate).
python reel_receipt.py f0 f1 | still t out"""
import os, sys, math, json, functools, importlib.util
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('ct', os.path.join(ROOT, 'pipeline_trends', 'carousel_trends.py'))
CT = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CT)
for w in (700, 800, 900):
    CT.FONTS[f'n{w}'] = f'{ROOT}/workspace_sol/fonts/Nunito-{w}.ttf'
text, paste, rrect, hx = CT.text, CT.paste, CT.rrect, CT.hx
S = f'{ROOT}/workspace_receipt'
W, H, FPS = 1080, 1920, 30
PLUM, MAG, ORANGE, GREEN, IVORY, BLUSH, PEACH, INK, WHITE = (hx(c) for c in ('#5B174F', '#B7006E', '#FF6411', '#61A80A', '#FCF8F5', '#F6EAF3', '#FFD4BA', '#321F35', '#FFFFFF'))
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Regular.ttf'
MONOB = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf'

# ------------------------------------------------------------------ voice placement (ElevenLabs word timings)
# cut points are the real silences in the take (energy analysis), so no phrase repeats a fragment of the next one
PHRASES = [(0.00, 5.27, 0.50), (5.27, 8.80, 6.12), (8.80, 11.76, 9.82), (11.76, 14.95, 13.08), (14.95, 17.90, 16.55),
           (17.90, 21.77, 20.16), (21.77, 27.32, 27.72)]


def at(src, k):
    a, b, tgt = PHRASES[k]
    return src - a + tgt


T_FOUR, T_THIRTEEN, T_NEARLY = at(5.76, 1), at(9.24, 2), at(9.04, 2)
T_FIVE, T_SIXTY, T_YEAR = at(12.40, 3), at(15.50, 4), at(17.28, 4)
T_TEAR = at(17.67, 4) + 0.1
T_PHOTO = 20.40
T_END = 28.60
T_START, T_IT = at(24.32, 6), at(25.68, 6)
DUR = 35.0
NF = int(DUR * FPS)


def clamp(x):
    return max(0.0, min(1.0, x))


def prog(t, t0, d):
    return clamp((t - t0) / d)


def e_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def e_in(x):
    x = clamp(x)
    return x ** 3


def e_inout(x):
    x = clamp(x)
    return 3 * x * x - 2 * x ** 3


def e_back(x, k=1.7):
    x = clamp(x)
    return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


def put(c, spr, x, y, a=1.0, s=1.0, r=0.0, anchor='c'):
    if a <= 0.003 or spr is None:
        return
    if abs(s - 1) > 1e-3:
        spr = CT.scale_spr(spr, max(0.02, s))
    if r:
        spr = CT.rot(spr, r)
    h, w = spr.shape[:2]
    if anchor == 'c':
        x, y = x - w / 2, y - h / 2
    elif anchor == 'b':
        x, y = x - w / 2, y - h
    paste(c, spr, x, y, a)


# ------------------------------------------------------------------ backgrounds
@functools.lru_cache(None)
def bg_blush():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (yy / H)[..., None]
    c = BLUSH * (1 - t) + IVORY * t
    for gx, gy, gr, col, k in ((880, 420, 420, PEACH, 0.35), (160, 1250, 460, hx('#E8F3D8'), 0.45), (540, 1500, 380, hx('#F2D9EA'), 0.4)):
        g = np.exp(-((xx - gx) ** 2 + (yy - gy) ** 2) / (2 * gr * gr))[..., None]
        c = c * (1 - g * k) + col * g * k
    return np.clip(c, 0, 1)


@functools.lru_cache(None)
def bg_plum():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    c = np.ones((H, W, 3), np.float32) * PLUM * (1 - 0.3 * (yy / H)[..., None])
    g = np.exp(-(((xx - 540) / 640) ** 2 + ((yy - 760) / 700) ** 2))[..., None]
    return np.clip(c + g * MAG * 0.2, 0, 1)


# ------------------------------------------------------------------ the printer and the receipt paper
@functools.lru_cache(None)
def printer():
    a = CT.load_rgba(f'{S}/assets/printer.png')
    ys, xs = np.where(a[..., 3] > 0.05)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    sc = 900 / a.shape[1]
    a = cv2.resize(a, (900, int(a.shape[0] * sc)), interpolation=cv2.INTER_AREA)
    # find the dark slot line in the top panel: the darkest row in the upper 35%
    lum = (a[..., :3].mean(2) + (1 - a[..., 3]))
    top = int(a.shape[0] * 0.35)
    mid = a.shape[1] // 2
    rows = lum[:top, mid - 150:mid + 150].mean(1)
    slot = int(np.argmin(rows))
    return a, slot


PW = 560                                  # paper width


@functools.lru_cache(None)
def font(path, size):
    return ImageFont.truetype(path, size)


def logo_colour(width):
    lg = cv2.imread(f'{ROOT}/workspace_three/web/logo.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    lg = cv2.resize(lg, (width, int(lg.shape[0] * width / lg.shape[1])), interpolation=cv2.INTER_AREA)
    return np.dstack([lg[..., 2::-1], lg[..., 3]])


@functools.lru_cache(None)
def logo_white(width):
    lg = logo_colour(width)
    return np.dstack([np.ones(lg.shape[:2] + (3,), np.float32), lg[..., 3]])


def mono_line(left, right='', size=30, bold=False, col=INK, w=PW - 70):
    """One receipt row: left text, dotted leader, right-aligned value."""
    f = font(MONOB if bold else MONO, size)
    asc, desc = f.getmetrics()
    h = asc + desc + 6
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    d.text((0, 3), left, font=f, fill=255)
    if right:
        rw = f.getlength(right)
        d.text((w - rw, 3), right, font=f, fill=255)
        lw = f.getlength(left)
        dot = font(MONO, size)
        x = lw + 12
        while x < w - rw - 18:
            d.text((x, 3), '.', font=dot, fill=150)
            x += dot.getlength('.') * 1.0
    a = np.asarray(im, np.float32) / 255
    return np.dstack([np.ones(a.shape + (3,), np.float32) * col, a])


def centred(s, size=30, bold=False, col=INK, w=PW - 70):
    f = font(MONOB if bold else MONO, size)
    asc, desc = f.getmetrics()
    im = Image.new('L', (w, asc + desc + 6), 0)
    ImageDraw.Draw(im).text(((w - f.getlength(s)) / 2, 3), s, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255
    return np.dstack([np.ones(a.shape + (3,), np.float32) * col, a])


def total_block(label, value, col=INK, w=PW - 70):
    a = mono_line(label, '', 30, True, w=w)
    f = font(MONOB, 54)
    asc, desc = f.getmetrics()
    im = Image.new('L', (w, asc + desc + 6), 0)
    ImageDraw.Draw(im).text((w - f.getlength(value), 3), value, font=f, fill=255)
    b = np.asarray(im, np.float32) / 255
    b = np.dstack([np.ones(b.shape + (3,), np.float32) * col, b])
    out = np.zeros((a.shape[0] + b.shape[0], w, 4), np.float32)
    paste(out, a, 0, 0)
    paste(out, b, 0, a.shape[0])
    return out


def dashes():
    return centred('- ' * 24, 26, col=hx('#9A8A9C'))


# rows: (print time, sprite, gap after)
ROWS = [
    (0.85, 'logo', 18),
    (1.35, centred('FOSTERING RECEIPT', 40, True, PLUM), 4),
    (1.75, centred('Sibling group of 3', 28, col=hx('#6B5A6E')), 6),
    (2.15, dashes(), 10),
    (at(3.66, 0), mono_line('FOSTERING ALLOWANCE', '', 30, True), 4),
    (T_FOUR, mono_line('Per child, per week', '£430.88', 30), 6),
    (T_NEARLY + 0.15, mono_line('x 3 siblings', '', 30, col=MAG), 10),
    (T_THIRTEEN + 0.1, total_block('WEEKLY TOTAL', '£1,292.64'), 12),
    (T_FIVE - 0.5, dashes(), 8),
    (T_FIVE + 0.1, total_block('MONTHLY (AVERAGE)', '£5,601.44'), 12),
    (T_SIXTY - 0.35, dashes(), 8),
    (T_SIXTY + 0.1, total_block('YEARLY (52 WEEKS)', '£67,217.28', MAG), 14),
    (T_YEAR + 0.35, dashes(), 10),
]


@functools.lru_cache(None)
def receipt():
    """The whole printed receipt (top = first printed row) + the y offset where each row ends."""
    sprs = []
    for t, s, gap in ROWS:
        if isinstance(s, str):
            s = logo_colour(300)
        sprs.append((s, gap))
    hgt = 40 + sum(s.shape[0] + g for s, g in sprs) + 30
    rng = np.random.default_rng(2)
    paper = np.ones((hgt, PW, 3), np.float32) * hx('#FFFDF9')
    paper -= cv2.GaussianBlur(rng.normal(0, 1, (hgt, PW)).astype(np.float32), (0, 0), 1.2)[..., None] * 0.012
    paper[:, :6] *= 0.97
    paper[:, -6:] *= 0.97
    r = np.dstack([np.clip(paper, 0, 1), np.ones((hgt, PW), np.float32)])
    y = 40
    ends = []
    for s, g in sprs:
        paste(r, s, (PW - s.shape[1]) / 2, y)
        y += s.shape[0] + g
        ends.append(y)
    return r, ends


def feed_length(t):
    """How much paper has come out of the slot by time t (each row feeds in 0.28 s when it prints)."""
    _, ends = receipt()
    L = 0.0
    prev = 0
    for (t0, s, g), e in zip(ROWS, ends):
        L += (e - prev) * e_out(prog(t, t0, 0.28))
        prev = e
    return L


def zigzag_top(spr, amp=8, step=16):
    h, w = spr.shape[:2]
    m = np.ones((h, w), np.float32)
    for x in range(w):
        k = abs(((x % step) / step) * 2 - 1)
        m[:int(amp * k) + 1, x] = 0
    out = spr.copy()
    out[..., 3] *= m
    return out


def paper_strip(t, torn=False):
    r, ends = receipt()
    L = max(2, min(int(feed_length(t)), r.shape[0]))
    lead = int(130 * e_out(prog(t, 0.6, 0.4)))         # blank lead so the newest row clears the printer's top edge
    blank = np.dstack([np.ones((lead, PW, 3), np.float32) * hx('#FFFDF9'), np.ones((lead, PW), np.float32)])
    strip = np.concatenate([r[:L], blank]) if lead else r[:L].copy()
    # gentle cylindrical shading so the paper feels curved
    xs = np.linspace(-1, 1, PW, dtype=np.float32)
    strip[..., :3] *= (0.96 + 0.04 * np.cos(xs * 1.4))[None, :, None]
    if torn:
        strip = zigzag_top(strip[::-1])[::-1]       # torn edge at the bottom (where it left the slot)
    return strip


# ------------------------------------------------------------------ callouts, stamp, confetti, captions
@functools.lru_cache(None)
def callout(num, label):
    n = text(num, 'n900', 112, tuple(PLUM), -0.01)
    l = text(label, 'n800', 44, tuple(MAG), 0.0)
    w = max(n.shape[1], l.shape[1])
    out = np.zeros((n.shape[0] + l.shape[0] + 4, w, 4), np.float32)
    paste(out, n, (w - n.shape[1]) / 2, 0)
    paste(out, l, (w - l.shape[1]) / 2, n.shape[0] + 4)
    return out


CALLOUTS = [(T_FOUR, '£430.88', 'per child, per week'), (T_THIRTEEN, '£1,292.64', 'a week for all three'),
            (T_FIVE, '£5,601.44', 'a month (average)'), (T_SIXTY, '£67,217.28', 'a year')]


@functools.lru_cache(None)
def stamp():
    tx = text('FOR ALL THREE', 'n900', 52, tuple(WHITE), 0.06)
    w, h = tx.shape[1] + 60, tx.shape[0] + 36
    m = np.zeros((h, w), np.float32)
    cv2.rectangle(m, (5, 5), (w - 6, h - 6), 1, 6, cv2.LINE_AA)
    out = np.dstack([np.ones((h, w, 3), np.float32) * WHITE, m])
    paste(out, tx, 30, 18)
    rng = np.random.default_rng(9)
    out[..., 3] *= np.clip(1 - (rng.random((h, w)) < 0.06) * 0.8, 0, 1)    # inky texture
    return out


def leaf(size, col):
    m = np.zeros((size, size), np.float32)
    cv2.ellipse(m, (size // 2, size // 2), (size // 2 - 2, size // 4), 0, 0, 360, 1, -1, cv2.LINE_AA)
    return np.dstack([np.ones((size, size, 3), np.float32) * col, m])


CONF = [(np.random.default_rng(k).uniform(-1, 1), np.random.default_rng(k + 99).uniform(0.6, 1.4), k) for k in range(36)]


def confetti(c, t, t0, ox, oy):
    p = t - t0
    if p < 0 or p > 1.8:
        return
    cols = [ORANGE, GREEN, MAG, PEACH, hx('#9BE04A')]
    for vx, sp, k in CONF:
        ang = vx * 1.3
        v = 1500 * sp
        x = ox + math.sin(ang) * v * p * 0.8
        y = oy - math.cos(ang) * v * p + 1500 * p * p
        put(c, leaf(int(26 + 14 * sp), cols[k % 5]), x, y, a=1 - clamp((p - 1.2) / 0.6), r=(k * 47 + p * 400 * sp) % 360)


@functools.lru_cache(None)
def cap_line(parts, size, col_main):
    sprs = [text(tx, 'n900', size, tuple(acc if acc is not None else col_main), -0.005) for tx, acc in parts]
    gap = int(size * 0.26)
    w = sum(s.shape[1] for s in sprs) + gap * (len(sprs) - 1)
    h = max(s.shape[0] for s in sprs)
    line = np.zeros((h, w, 4), np.float32)
    x = 0
    for s in sprs:
        paste(line, s, x, 0)
        x += s.shape[1] + gap
    return line


def caption(c, t, t0, t1, lines, y, size, col_main=WHITE, shadow=True):
    if t < t0 - 0.05 or t > t1 + 0.35:
        return
    a = e_out(prog(t, t0, 0.35)) * (1 - prog(t, t1, 0.3))
    rise = (1 - e_out(prog(t, t0, 0.45))) * 26
    ly = y
    for ln in lines:
        sp = cap_line(tuple((tx, acc) for tx, acc in ln), size, tuple(col_main))
        if shadow:
            sh, p = CT.shadow_of(sp, blur=14, op=0.8)
            put(c, sh, W / 2, ly + rise + 4, a)
        put(c, sp, W / 2, ly + rise, a)
        ly += int(size * 1.18)


@functools.lru_cache(None)
def ticket(lines):
    rows = [mono_line(l, 'PRICELESS', 28, True, w=860) for l in lines]
    for r_ in rows:                                     # PRICELESS in magenta
        f = font(MONOB, 28)
        rw = int(f.getlength('PRICELESS')) + 2
        r_[:, -rw:, :3] = MAG
    hgt = 44 + sum(r_.shape[0] + 16 for r_ in rows) + 24
    t = np.dstack([np.ones((hgt, 920, 3), np.float32) * hx('#FFFDF9'), np.ones((hgt, 920), np.float32)])
    y = 40
    for r_ in rows:
        paste(t, r_, 30, y)
        y += r_.shape[0] + 16
    t = zigzag_top(t)
    t = zigzag_top(t[::-1])[::-1]
    return t


@functools.lru_cache(None)
def still(name):
    return np.asarray(Image.open(f'{S}/img/{name}.png').convert('RGB'), np.float32) / 255


def kb(name, t, t0, t1, z0, z1, c0, c1):
    img = still(name)
    p = e_inout(prog(t, t0, t1 - t0))
    cx, cy = c0[0] + (c1[0] - c0[0]) * p, c0[1] + (c1[1] - c0[1]) * p
    s = W / img.shape[1] * (z0 + (z1 - z0) * p)
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


SCRIM = (np.clip(1 - np.arange(H, dtype=np.float32) / 700, 0, 1) ** 1.2 * 0.5)[:, None, None]
BSCRIM = (np.clip((np.arange(H, dtype=np.float32) - 1150) / 770, 0, 1) ** 1.3 * 0.55)[:, None, None]


# ------------------------------------------------------------------ the frame
PX, SLOT_Y = W / 2, 1360


def frame(t):
    sx = sy = 0.0
    if t < T_PHOTO:
        c = bg_blush().copy()
        pr, slot = printer()
        drop = 1 - e_back(prog(t, 0.05, 0.6), 1.4)
        py = SLOT_Y - slot + drop * 900
        # printing buzz: a tiny shake while rows are printing
        for t0, s, g in ROWS:
            if 0 <= t - t0 < 0.28:
                sy += math.sin(t * 160) * 2.0
        tear = prog(t, T_TEAR, 0.7)
        strip = paper_strip(t, torn=t >= T_TEAR)
        # paper: bottom edge sits in the slot; rises upward. After the tear it flies up and away.
        sh, p = CT.shadow_of(strip, blur=18, op=0.35)
        if tear <= 0:
            put(c, sh, PX - sh.shape[1] / 2 + 14, SLOT_Y - strip.shape[0] - p + 18, anchor='tl')
            put(c, strip, PX - PW / 2, SLOT_Y + drop * 900 - strip.shape[0], anchor='tl')
        else:
            fy = SLOT_Y - strip.shape[0] - e_in(tear) * 2200
            put(c, strip, PX, fy + strip.shape[0] / 2, a=1 - prog(t, T_TEAR + 0.5, 0.2), r=-12 * e_in(tear))
        # floor shadow + printer
        fl = np.zeros((60, 980), np.float32)
        cv2.ellipse(fl, (490, 30), (470, 18), 0, 0, 360, 1, -1)
        fl = cv2.GaussianBlur(fl, (0, 0), 14) * 0.35
        put(c, np.dstack([np.zeros(fl.shape + (3,), np.float32) * INK, fl]), PX, py + pr.shape[0] - 14)
        bounce = 1 + 0.03 * math.sin(prog(t, T_TEAR, 0.4) * math.pi)
        put(c, pr, PX, py + pr.shape[0] / 2, s=bounce)
        # hook headline, then callouts for each total
        caption(c, t, 0.35, T_FOUR - 0.4, [[('Fostering', None), ('3 siblings?', tuple(MAG))], [("Here's what you'd receive.", None)]],
                y=230, size=70, col_main=PLUM, shadow=False)
        cur = None
        for i, (t0, num, lab) in enumerate(CALLOUTS):
            if t >= t0:
                cur = i
        if cur is not None and t < T_TEAR + 0.4:
            t0, num, lab = CALLOUTS[cur]
            p = prog(t, t0, 0.4)
            nxt = CALLOUTS[cur + 1][0] if cur + 1 < len(CALLOUTS) else T_TEAR + 0.4
            out = prog(t, nxt - 0.15, 0.15)
            co = callout(num, lab)
            # card behind the callout so it reads over the paper
            card = rrect(co.shape[1] + 80, co.shape[0] + 50, 40, WHITE, 0.92)
            shc, pc = CT.shadow_of(card, blur=20, op=0.25)
            sc = (0.7 + 0.3 * e_back(p)) * (1 - 0.3 * out)
            a = e_out(p * 2) * (1 - out)
            put(c, shc, W / 2, 300 + 10, a, sc)
            put(c, card, W / 2, 300, a, sc)
            put(c, co, W / 2, 300, a, sc)
        sp = prog(t, T_YEAR + 0.05, 0.22)
        if sp > 0 and tear < 0.2:
            put(c, stamp(), W / 2 - 20, SLOT_Y + 190, a=e_out(sp * 2) * (1 - prog(t, T_TEAR, 0.15)), s=2.2 - 1.2 * e_out(sp), r=-12)
            if sp < 1:
                sx += math.sin(t * 120) * 10 * (1 - sp)
        confetti(c, t, T_TEAR + 0.05, PX, SLOT_Y - 60)
        # whoosh into the photos: a quick bright wipe
        wp = prog(t, T_PHOTO - 0.25, 0.25)
        if wp > 0:
            c = c * (1 - wp) + IVORY * wp
    elif t < T_END:
        segs = [(T_PHOTO, 23.30, 'toothbrush', ('Three toothbrushes in one cup',), (720, 1500), (720, 1600), 1.12, 1.0),
                (23.30, 26.10, 'sofa', ('Movie nights, all on one sofa',), (720, 1250), (700, 1150), 1.0, 1.1),
                (26.10, T_END, 'breakfast', ('A seat for everyone at the table', 'Brothers and sisters who stay together'), (720, 1150), (720, 1250), 1.1, 1.0)]
        for t0, t1, nm, lines, c0, c1, z0, z1 in segs:
            if t0 <= t < t1:
                c = kb(nm, t, t0, t1, z0, z1, c0, c1)
                c = c * (1 - SCRIM) * (1 - BSCRIM)
                tk = ticket(lines)
                p = prog(t, t0 + 0.25, 0.5)
                put(c, tk, W / 2, 1520 + (1 - e_out(p)) * 500, a=e_out(p * 2), r=-2)
                sp = prog(t, t0 + 0.85, 0.22)
                if sp > 0:
                    st_ = text('PRICELESS', 'n900', 60, tuple(MAG), 0.08)
                    bx = np.zeros((st_.shape[0] + 30, st_.shape[1] + 50), np.float32)
                    cv2.rectangle(bx, (4, 4), (bx.shape[1] - 5, bx.shape[0] - 5), 1, 6, cv2.LINE_AA)
                    stp = np.dstack([np.ones(bx.shape + (3,), np.float32) * MAG, bx])
                    paste(stp, st_, 25, 15)
                    card = rrect(stp.shape[1] + 20, stp.shape[0] + 20, 16, WHITE, 0.9)
                    paste(card, stp, 10, 10)
                    put(c, card, W - 280, 1330 - (1 - e_out(p)) * 500, a=e_out(sp * 2), s=2.0 - 1.0 * e_out(sp), r=10)
                fl = 1 - prog(t, t0, 0.2)
                if fl > 0:
                    c = c * (1 - fl * 0.6) + IVORY * fl * 0.6
                break
        caption(c, t, at(18.08, 5), at(19.38, 5) - 0.05, [[('And some things', None)], [('on the receipt…', None)]], y=300, size=72)
        caption(c, t, at(19.38, 5), 25.9, [[('you just', None), ("can't put", tuple(PEACH))], [('a price on.', tuple(PEACH))]], y=300, size=72)
    else:
        c = bg_plum().copy()
        e0 = T_END
        put(c, logo_white(460), W / 2, 300, e_out(prog(t, e0 + 0.2, 0.5)))
        # a little receipt with the grand total, tilted
        tot = np.dstack([np.ones((250, 760, 3), np.float32) * hx('#FFFDF9'), np.ones((250, 760), np.float32)])
        paste(tot, centred('TOTAL', 30, True, hx('#6B5A6E'), 700), 30, 30)
        paste(tot, centred('A FUTURE TOGETHER', 44, True, MAG, 700), 30, 92)
        paste(tot, centred('- ' * 22, 24, col=hx('#9A8A9C'), w=700), 30, 168)
        tot = zigzag_top(zigzag_top(tot)[::-1])[::-1]
        tp = prog(t, e0 + 0.35, 0.6)
        sh, p = CT.shadow_of(tot, blur=20, op=0.4)
        put(c, sh, W / 2 + 10, 620 + (1 - e_out(tp)) * 400 + 18, e_out(tp * 2), r=-4)
        put(c, tot, W / 2, 620 + (1 - e_out(tp)) * 400, e_out(tp * 2), r=-4)
        caption(c, t, e0 + 0.6, 99, [[('Financial support for you.', None)], [('A future together for them.', tuple(PEACH))]], y=900, size=58)
        bp = prog(t, T_START - 0.3, 0.45)
        if bp > 0:
            bt = text('Start your enquiry', 'n900', 48, tuple(WHITE))
            b = rrect(bt.shape[1] + 110, 108, 54, MAG)
            paste(b, bt, 55, 54 - bt.shape[0] / 2)
            pulse = 1 + 0.03 * math.sin((t - T_START) * 5) * (t > T_START + 0.5)
            put(c, b, W / 2, 1150, e_out(bp * 2), s=(0.7 + 0.3 * e_back(bp)) * pulse)
        put(c, text('It carries no obligation', 'n700', 38, tuple(BLUSH)), W / 2, 1255, e_out(prog(t, T_IT - 0.1, 0.45)))
        put(c, text('0161 241 1332  ·  organicfostering.co.uk', 'n700', 32, tuple(BLUSH)), W / 2, 1340, e_out(prog(t, e0 + 1.2, 0.5)))
        fine = ['Based on a weekly fostering allowance of £430.88 per child, for three siblings',
                'in continuous placement for 52 weeks at the same rate. Monthly figure is an average.',
                'Payments are made while children are in placement. Every household is assessed individually.']
        fa = e_out(prog(t, e0 + 1.5, 0.6))
        for i, ln in enumerate(fine):
            put(c, text(ln, 'n700', 22, tuple(hx('#E3CFE0'))), W / 2, 1560 + i * 34, fa)
    if sx or sy:
        M = np.float32([[1, 0, sx], [0, 1, sy]])
        c = cv2.warpAffine(c, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    for ct_, d in ((T_END, 0.5),):
        if ct_ - d / 2 <= t < ct_ + d / 2:
            a = 1 - abs((t - ct_) / (d / 2))
            c = c * (1 - a * 0.8)
    fi = prog(t, 0, 0.3)
    fo = prog(t, DUR - 0.6, 0.6)
    c = c * fi * (1 - fo)
    return np.clip(c, 0, 1)


GRAIN = (np.random.default_rng(5).normal(0, 1, (H, W)).astype(np.float32) * 0.010)[..., None]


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
