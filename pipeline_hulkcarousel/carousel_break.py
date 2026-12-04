"""Hulk Marketing "Break Through" flip-book carousel - 15 slides, 1080x1350 (4:5).
Idea from the user's Pinterest reference (pin.it/4HaACpDYe: Uncle Choco, a red paper wall with a torn peep-hole showing
the product, "Hold the dots and scroll"). Here a wall of Hulk-lime paper tears open a little more on every slide while the
client dashboard behind it climbs, so holding the carousel dots and dragging plays it like a flip-book.
Everything is drawn in code (no AI credits) so every frame lines up exactly: paper grain, a torn hole grown from one
fixed noise profile, the white fibrous core of the torn edge, a curled flap, cast shadows, and the dashboard.
Dashboard figures are example results and say so. -> reel/hulk_marketing/break_through_carousel/"""
import os, sys, math, functools, importlib.util
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('hc', os.path.join(HERE, 'carousel_hulk.py'))
HC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(HC)
RM, CT = HC.RM, HC.CT
text, paste, put, rrect, rot, hx = CT.text, CT.paste, CT.put, CT.rrect, CT.rot, CT.hx
mask_icon, emoji, tline, cput = HC.mask_icon, HC.emoji, HC.tline, HC.cput
OUT = f'{ROOT}/reel/hulk_marketing/break_through_carousel'
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
INK, INK2, LIME, GREEN, WHITE = hx('#101215'), hx('#1A1E23'), hx('#9DEF69'), hx('#60D417'), hx('#FFFFFF')
SLATE, GREYC = hx('#8E949A'), hx('#2A2F35')
PAPER = hx('#9DEF69')
CORE = hx('#F1FBE6')                     # the pale fibrous inside of torn paper
N_FLIP = 11                              # slide 1 + slides 2-11 are one continuous tear
CX, CY = 540, 660                        # where the tear starts


# ------------------------------------------------------------------ paper
@functools.lru_cache(None)
def paper_rgb(seed=3):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    fib = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.8)
    blot = cv2.GaussianBlur(rng.normal(0, 1, (H // 6, W // 6)).astype(np.float32), (0, 0), 5)
    blot = cv2.resize(blot / (blot.std() + 1e-6), (W, H), interpolation=cv2.INTER_CUBIC)
    light = 1.06 - 0.20 * (((xx - 300) / W) ** 2 + ((yy - 250) / H) ** 2) ** 0.8      # soft light from top left
    k = (light + 0.018 * fib + 0.022 * blot)[..., None]
    return np.clip(PAPER[None, None] * k, 0, 1)


# fixed tear profile: radius multiplier as a function of angle, from layered noise (same for every frame)
_A = np.linspace(0, 2 * np.pi, 1440, endpoint=False)
_r = np.random.default_rng(17)


def _layer(n, amp):
    ph = _r.uniform(0, 2 * np.pi, n)
    am = _r.uniform(0.3, 1.0, n) / np.arange(1, n + 1) ** 0.85
    f = np.arange(1, n + 1)
    return amp * (np.sin(np.outer(_A, f) + ph) * am).sum(1) / am.sum()


PROFILE = 1 + _layer(6, 0.55) + _layer(60, 0.35) + _r.normal(0, 0.02, len(_A))
EDGE_W = 0.5 + 0.5 * np.abs(_layer(40, 1.6)) + _r.uniform(0, 0.35, len(_A))     # width of the white core along the edge


def hole_size(k):
    """half width / half height of the tear for flip frame k (0..10), 11 = fully torn."""
    if k >= 11:
        return 820, 1040
    p = (k / 10) ** 1.35
    return 120 + p * 520, 62 + p * 600


def contour(a, b, grow=0.0):
    r = PROFILE + grow
    xs = CX + 18 * np.sin(_A * 2) + a * r * np.cos(_A)
    ys = CY + b * r * np.sin(_A)
    return np.stack([xs, ys], 1)


def poly_mask(pts, blur=0.0):
    m = np.zeros((H, W), np.float32)
    cv2.fillPoly(m, [np.round(pts * 4).astype(np.int32)], 1.0, cv2.LINE_AA, shift=2)
    return cv2.GaussianBlur(m, (0, 0), blur) if blur else m


def tear_masks(k):
    a, b = hole_size(k)
    hole = poly_mask(contour(a, b))
    # the white core is a thin ragged ring just outside the hole
    sc = 1 + (10 + 9 * EDGE_W) / max(a, b) * 1.0
    pts = contour(a, b)
    d = pts - np.array([CX, CY])
    ring_out = poly_mask(np.array([CX, CY]) + d * sc[:, None])
    core = np.clip(ring_out - hole, 0, 1)
    return hole, core, ring_out


# ------------------------------------------------------------------ dashboard behind the paper
def lerp(a, b, p):
    return a + (b - a) * p


def fmt_k(v):
    return f'{v / 1000:.1f}k' if v >= 1000 else f'{int(round(v))}'


@functools.lru_cache(None)
def dash_static():
    c = np.ones((H, W, 3), np.float32) * INK
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    glow = np.exp(-(((xx - 540) / 620) ** 2 + ((yy - 700) / 640) ** 2))[..., None]
    c = c + glow * GREEN * 0.10
    for x in range(0, W, 54):                               # faint grid
        c[:, x:x + 1] = c[:, x:x + 1] * 0.9 + 0.1 * GREYC
    for y in range(0, H, 54):
        c[y:y + 1] = c[y:y + 1] * 0.9 + 0.1 * GREYC
    return c


CHART = (130, 860, 950, 1080)            # x0, y0, x1, y1


def chart_curve(n=200):
    xs = np.linspace(0, 1, n)
    ys = 0.06 + 0.86 * xs ** 2.1 + 0.035 * np.sin(xs * 19) * (1 - xs) + 0.02 * np.sin(xs * 47)
    return xs, np.clip(ys, 0, 1)


def dashboard(k):
    p = min(1.0, k / 10) if k < 11 else 1.0
    pe = p ** 1.6
    c = dash_static().copy()
    # header
    put(c, text('CLIENT DASHBOARD', 'pbo', 24, tuple(SLATE), 0.18), CX, 362, anchor='c')
    tag = rrect(220, 46, 23, GREYC)
    tt = text('Example results', 'psb', 22, tuple(SLATE))
    paste(tag, tt, (220 - tt.shape[1]) / 2, (46 - tt.shape[0]) / 2)
    put(c, tag, W - 130 - 220, 1290)
    # reach, the big number in the middle
    reach = lerp(1200, 48600, pe)
    put(c, text('REACH', 'pbo', 30, tuple(SLATE), 0.2), CX, 520, anchor='c')
    big = text(fmt_k(reach), 'pb', 200, tuple(LIME), -0.02)
    put(c, big, CX, 665, anchor='c')
    up = int(round(lerp(4, 3950, pe)))
    pl = HC.pill(f'+{up:,}%' if k > 0 else '+4%', INK, LIME, 26, 'pb', 18, 8, 0.02, 'diag')
    put(c, pl, CX, 800, anchor='c')
    # chart: the line draws further on every slide
    x0, y0, x1, y1 = CHART
    xs, ys = chart_curve()
    n = max(3, int(len(xs) * (0.12 + 0.88 * p)))
    px = x0 + xs[:n] * (x1 - x0)
    py = y1 - (0.05 + ys[:n] * (0.92 * (0.35 + 0.65 * p))) * (y1 - y0)
    fill = np.zeros((H, W), np.float32)
    poly = np.concatenate([np.stack([px, py], 1), [[px[-1], y1], [px[0], y1]]])
    cv2.fillPoly(fill, [np.round(poly * 4).astype(np.int32)], 1.0, cv2.LINE_AA, shift=2)
    grad = np.clip((np.arange(H, dtype=np.float32)[:, None] - y0) / (y1 - y0), 0, 1)
    c = c + (fill * (0.35 - 0.3 * grad))[..., None] * GREEN
    line = np.zeros((H, W), np.float32)
    cv2.polylines(line, [np.round(np.stack([px, py], 1) * 4).astype(np.int32)], False, 1.0, 7, cv2.LINE_AA, shift=2)
    c = c * (1 - line[..., None]) + line[..., None] * LIME
    c = c + cv2.GaussianBlur(line, (0, 0), 10)[..., None] * LIME * 0.6
    dot = np.zeros((H, W), np.float32)
    cv2.circle(dot, (int(px[-1]), int(py[-1])), 11, 1.0, -1, cv2.LINE_AA)
    c = c * (1 - dot[..., None]) + dot[..., None] * WHITE
    c[y1:y1 + 2, x0:x1] = GREYC
    # three stat cards
    stats = [('Enquiries', lerp(3, 26, pe), '{:.0f}'), ('Site visits', lerp(210, 3940, pe), '{:,.0f}'),
             ('New followers', lerp(12, 1480, pe), '+{:,.0f}')]
    for i, (lab, v, f) in enumerate(stats):
        cw = 262
        card = rrect(cw, 150, 26, INK2)
        lt = text(lab, 'pm', 24, tuple(SLATE))
        vt = text(f.format(v), 'pb', 54, tuple(WHITE), -0.01)
        paste(card, lt, 26, 22)
        paste(card, vt, 26, 62)
        put(c, card, 130 + i * (cw + 28), 1120)
    return np.clip(c, 0, 1)


# ------------------------------------------------------------------ composite: paper torn over the dashboard
def curl(c, hole, k):
    """A rolled-back flap of paper along the right side of the tear, like the reference."""
    a, b = hole_size(k)
    if k >= 11:
        return c
    rows = np.where(hole.max(1) > 0.5)[0]
    if len(rows) < 10:
        return c
    xr = np.array([np.where(hole[y] > 0.5)[0].max() for y in rows])      # right edge of the tear, row by row
    xc = int(np.percentile(xr, 82))
    cw = int(24 + 0.07 * a)
    span = rows[xr >= xc - cw * 1.6]
    if len(span) < 6:
        return c
    yt, yb = span.min() + 4, span.max() - 4
    yy = np.arange(H, dtype=np.float32)[:, None]
    xx = np.arange(W, dtype=np.float32)[None, :]
    u = (xx - (xc - cw)) / cw                                   # 0..1 across the roll
    rng = np.random.default_rng(5)
    jag_t = cv2.GaussianBlur(rng.normal(0, 1, (1, W)).astype(np.float32), (0, 0), 3)[0] * 6
    jag_b = cv2.GaussianBlur(rng.normal(0, 1, (1, W)).astype(np.float32), (0, 0), 3)[0] * 6
    inside = (u >= 0) & (u <= 1) & (yy >= yt + jag_t[None, :] + 10 * (1 - np.sin(np.pi * np.clip(u, 0, 1)))) & \
             (yy <= yb + jag_b[None, :] - 10 * (1 - np.sin(np.pi * np.clip(u, 0, 1))))
    m = cv2.GaussianBlur(inside.astype(np.float32), (0, 0), 0.8)
    shade = 0.70 + 0.42 * np.maximum(0, np.sin(np.pi * np.clip(u, 0, 1))) ** 0.7 - 0.18 * np.clip(u - 0.7, 0, 1)
    roll = np.clip(PAPER[None, None] * shade[..., None] * 1.02, 0, 1)
    sh = cv2.GaussianBlur(np.roll(m, (14, -10), (0, 1)), (0, 0), 12)
    c = c * (1 - 0.45 * sh[..., None])
    return c * (1 - m[..., None]) + roll * m[..., None]


def torn(k, behind=None):
    hole, core, ring = tear_masks(k)
    back = dashboard(k) if behind is None else behind
    # paper thickness throws a shadow onto what is behind
    paper_a = 1 - hole
    sh = cv2.GaussianBlur(np.roll(paper_a, (16, 12), (0, 1)), (0, 0), 14)
    back = back * (1 - 0.65 * sh[..., None] * hole[..., None])
    pap = paper_rgb().copy()
    # lift: the torn lip catches light and casts a soft shadow onto the paper around it
    lip = cv2.GaussianBlur(ring, (0, 0), 9) - ring
    pap = pap * (1 - 0.25 * np.clip(lip, 0, 1)[..., None])
    rng = np.random.default_rng(9)
    fib = cv2.GaussianBlur(rng.uniform(0, 1, (H, W)).astype(np.float32), (0, 0), 1.0)
    core_col = CORE[None, None] * (0.88 + 0.16 * fib[..., None])
    c = back * hole[..., None] + pap * (1 - ring)[..., None] + core_col * core[..., None]
    c = curl(c, hole, k)
    return np.clip(c, 0, 1)


# ------------------------------------------------------------------ type and furniture
def logo_top(c):
    put(c, HC.logo_pill(260), 56, 50)


def counter(c, n, dark=False):
    col = WHITE if dark else INK
    put(c, text(f'{n:02d} / 15', 'pbo', 26, tuple(col), 0.08), W - 60, 62, anchor='r')


def headline(lines_, size, col=INK, w='pb'):
    sprs = [text(l, w, size, tuple(col), -0.015) for l in lines_]
    lh = int(size * 1.08)
    o = np.zeros((lh * len(sprs) + 20, max(s.shape[1] for s in sprs), 4), np.float32)
    for i, s in enumerate(sprs):
        paste(o, s, (o.shape[1] - s.shape[1]) / 2, i * lh)
    return o


def hold_hint():
    t = text('Hold the dots and scroll', 'pb', 60, tuple(INK), -0.015)
    e = emoji('👆', 62)
    return tline([t, e], 66)


def flip_slide(k):
    c = torn(k)
    logo_top(c)
    counter(c, k + 1)
    if k == 0:
        put(c, hold_hint(), W / 2, 1060, anchor='c')
        put(c, text('(it plays like a flip-book)', 'pm', 30, tuple(INK)), W / 2, 1135, anchor='c')
    return c


def dark_pill(lines_, size=48, accent=None):
    sprs = [CT.text(l, 'pb', size, tuple(LIME if (accent and i == accent) else WHITE), -0.01) for i, l in enumerate(lines_)]
    lh = int(size * 1.25)
    w = max(s.shape[1] for s in sprs) + 90
    h = lh * len(sprs) + 50
    b = rrect(w, h, 40, INK, 0.94)
    for i, s in enumerate(sprs):
        paste(b, s, (w - s.shape[1]) / 2, 25 + i * lh + (lh - s.shape[0]) / 2)
    return b


def slide12():
    c = torn(11)
    logo_top(c)
    counter(c, 12, dark=True)
    cput(c, dark_pill(['This is what', 'breaking through', 'looks like.'], 64, accent=1), W / 2, 330, shadow=(20, 0.5, 12))
    return c


def noise_words():
    """Slide 13: the paper wall is the noise, a faint print of everyone else's posts."""
    c = paper_rgb().copy()
    rng = np.random.default_rng(4)
    words = ['NEW POST', 'SALE', 'LINK IN BIO', 'BOOK NOW', 'GIVEAWAY', 'NEW MENU', 'OFFER', 'SWIPE', 'TAG A FRIEND',
             'FOLLOW US', 'LIMITED', 'DM US', 'OPEN', 'DEAL']
    lay = np.zeros((H, W, 4), np.float32)
    y = 150
    while y < H - 60:
        x = rng.uniform(-200, 0)
        while x < W:
            w_ = words[rng.integers(len(words))]
            s = text(w_, 'pb', int(rng.uniform(40, 70)), tuple(GREEN), 0.02)
            paste(lay, s, x, y + rng.uniform(-6, 6), 0.55)
            x += s.shape[1] + rng.uniform(26, 60)
        y += 78
    a = lay[..., 3:4]
    c = c * (1 - a) + lay[..., :3] * a
    return c


def slide13():
    c = noise_words()
    hole_k = 2
    hole, core, ring = tear_masks(hole_k)
    hole = np.roll(hole, 240, axis=0)
    core = np.roll(core, 240, axis=0)
    ring = np.roll(ring, 240, axis=0)
    back = dashboard(10)
    back = np.roll(back, 0, axis=0)
    sh = cv2.GaussianBlur(np.roll(1 - hole, (16, 12), (0, 1)), (0, 0), 14)
    back = back * (1 - 0.65 * sh[..., None] * hole[..., None])
    rng = np.random.default_rng(9)
    fib = cv2.GaussianBlur(rng.uniform(0, 1, (H, W)).astype(np.float32), (0, 0), 1.0)
    c = back * hole[..., None] + c * (1 - ring)[..., None] + CORE[None, None] * (0.88 + 0.16 * fib[..., None]) * core[..., None]
    logo_top(c)
    counter(c, 13)
    cput(c, dark_pill(['Most brands', "aren't bad."], 76), W / 2, 330, shadow=(20, 0.5, 12))
    cput(c, dark_pill(["They're just hidden", 'behind the noise.'], 56, accent=1), W / 2, 1150, shadow=(20, 0.5, 12))
    return c


SERVICES = [
    ('Social content', 'Posts and reels that stop the scroll', 'star'),
    ('Paid ads', 'Meta and Google ads built for enquiries', 'arrow'),
    ('Websites', 'Fast sites that turn visits into calls', 'diag'),
    ('SEO', 'Get found when people search near you', 'tick'),
]


def slide14():
    c = paper_rgb().copy()
    logo_top(c)
    counter(c, 14)
    put(c, headline(['How we break', 'you through'], 92), W / 2, 270, anchor='c')
    for i, (t, sub, ic) in enumerate(SERVICES):
        y = 470 + i * 196
        card = rrect(900, 168, 36, INK)
        badge = rrect(104, 104, 30, LIME)
        paste(badge, mask_icon(ic, 60, INK, 8), 22, 22)
        paste(card, badge, 32, 32)
        paste(card, text(t, 'pb', 50, tuple(WHITE), -0.01), 166, 30)
        paste(card, text(sub, 'pm', 30, tuple(hx('#C9CED3'))), 166, 98)
        cput(c, rot(card, (-1.2, 0.8, -0.6, 1.0)[i]), W / 2, y + 84, shadow=(18, 0.4, 12))
    return c


def slide15():
    # a fresh wall with a new tear starting, so the story loops back to the start
    c = torn(1)
    c = np.roll(c, -40, axis=0)
    c[-40:] = paper_rgb()[-40:]
    logo_top(c)
    counter(c, 15)
    put(c, headline(['Your turn.'], 130), W / 2, 230, anchor='c')
    bt = text('DM us "BREAK"', 'pb', 54, tuple(LIME), -0.005)
    bw = bt.shape[1] + 150
    bb = rrect(bw, 124, 62, INK)
    paste(bb, bt, 56, 62 - bt.shape[0] / 2)
    paste(bb, mask_icon('diag', 46, LIME, 6), bw - 86, 39)
    cput(c, bb, W / 2, 1010, shadow=(22, 0.5, 14))
    put(c, text('or visit hulkmarketing.co.uk', 'pbo', 38, tuple(INK)), W / 2, 1110, anchor='c')
    put(c, text('Dashboard figures are example results.', 'pm', 24, tuple(hx('#2E5A12'))), W / 2, 1290, anchor='c')
    return c


SLIDES = [functools.partial(flip_slide, k) for k in range(N_FLIP)] + [slide12, slide13, slide14, slide15]


if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:]] or range(1, len(SLIDES) + 1)
    for i in which:
        Image.fromarray(CT.to8(np.clip(SLIDES[i - 1](), 0, 1))).save(f'{OUT}/slide_{i:02d}.jpg', quality=94)
        print('slide', i, flush=True)
    n = len(SLIDES)
    ims = [Image.open(f'{OUT}/slide_{i:02d}.jpg').resize((216, 270), Image.LANCZOS) for i in range(1, n + 1) if os.path.exists(f'{OUT}/slide_{i:02d}.jpg')]
    st = Image.new('RGB', (224 * 8 - 8, 278 * 2 - 8), (255, 255, 255))
    for k, im in enumerate(ims):
        st.paste(im, ((k % 8) * 224, (k // 8) * 278))
    st.save(f'{OUT}/strip.jpg', quality=90)
