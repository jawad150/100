"""Organic Fostering reel "Guess before it lands" - 1080x1920, 30 fps.
A 3D split-flap board (departures-board style) in OF plum, ivory and orange spins while viewers guess the fostering
allowance, then lands on the real figures row by row. Everything is drawn in code: every flap is a real two-half
split-flap with a falling leaf, the board is tilted in 3D with a moving camera, the room is a dark plum wall with a
spotlight and bokeh. Voices: ElevenLabs (narrator "Ella", three guessers). Figures (client-supplied): £430.88 per
child per week; three children £1,292.64 a week; £1,867.15 / £5,601.44 a month; £22,405.76 / £67,217.28 a year
(continuous placements for 52 weeks at the same allowance rate).
python reel_board.py f0 f1 | still t out.png"""
import os, sys, math, json, functools, importlib.util
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('rr', os.path.join(ROOT, 'pipeline_receipt', 'reel_receipt.py'))
R = importlib.util.module_from_spec(_s)
_s.loader.exec_module(R)
CT = R.CT
text, paste, rrect, hx = CT.text, CT.paste, CT.rrect, CT.hx
put, prog, e_out, e_in, e_inout, e_back, clamp = R.put, R.prog, R.e_out, R.e_in, R.e_inout, R.e_back, R.clamp
PLUM, MAG, ORANGE, GREEN, IVORY, BLUSH, PEACH, INK, WHITE = R.PLUM, R.MAG, R.ORANGE, R.GREEN, R.IVORY, R.BLUSH, R.PEACH, R.INK, R.WHITE
S = f'{ROOT}/workspace_board'
W, H, FPS = 1080, 1920, 30
NUN = f'{ROOT}/workspace_sol/fonts/Nunito-900.ttf'

# ------------------------------------------------------------------ voice placement and cues
# the narrator take is cut at its real silences (energy analysis), sped up a touch (pitch kept) and placed phrase by phrase;
# the board lands every figure on the exact word that says it (ElevenLabs word timings, source seconds)
TEMPO = 1.1
PH_SRC = [(0.00, 2.95), (2.95, 8.10), (8.10, 13.80), (13.80, 22.10), (22.10, 31.10), (31.10, 37.00), (37.00, 43.44)]
T_A = 8.0                                # "Four hundred and thirty pounds" - the first landing
PH_TGT = [0.30, T_A - (3.28 - 2.95) / TEMPO]
for k in range(2, len(PH_SRC)):
    a_, b_ = PH_SRC[k - 1]
    PH_TGT.append(PH_TGT[-1] + (b_ - a_) / TEMPO + (1.0 if k == 6 else 0.12))   # a beat before the call to action
PHRASES = [(a_, b_, t_) for (a_, b_), t_ in zip(PH_SRC, PH_TGT)]


def at(src, k):
    a_, b_, t_ = PHRASES[k]
    return t_ + (src - a_) / TEMPO


T_HOOK = at(0.16, 0)
T_SPIN = at(2.40, 0)                     # board wakes on "Right?"
T_G = [T_SPIN + 0.35, T_SPIN + 1.45, T_SPIN + 2.95]   # the three guesses (clips 1.3 s, 2.0 s, 2.1 s)
T_B0, T_B = at(8.36, 2), at(9.68, 2)     # "Caring for three?" / "One thousand, two hundred..."
T_C0, T_C, T_C2 = at(13.92, 3), at(14.44, 3), at(18.88, 3)
T_D0, T_D, T_D2 = at(22.40, 4), at(23.52, 4), at(27.56, 4)
T_E, T_E1, T_E2, T_E3, T_E4, T_E5 = (at(x, 5) for x in (31.44, 32.52, 33.41, 34.08, 35.44, 36.32))
T_F = at(37.28, 6)
T_START, T_IT = at(39.12, 6), at(41.79, 6)
T_END = T_START - 0.45
DUR = at(43.44, 6) + 1.6
NF = int(DUR * FPS)

# ------------------------------------------------------------------ the board
COLS, ROWS = 14, 7
SC = 1.6
CW, CH = int(62 * SC), int(92 * SC)
GX, GY = int(6 * SC), int(13 * SC)
PADX, PADT, PADB = int(40 * SC), int(118 * SC), int(40 * SC)
BW = PADX * 2 + COLS * CW + (COLS - 1) * GX
BH = PADT + PADB + ROWS * CH + (ROWS - 1) * GY
CHARSET = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789£.,?'-"
COLS_ = {'iv': IVORY, 'or': ORANGE, 'gr': hx('#8FD23A'), 'pe': PEACH, 'bl': hx('#F2C9E6')}
STEP = 0.052                            # one flap fall


def row(s, col='iv'):
    s = s[:COLS]
    pad = (COLS - len(s)) // 2
    return [(ch, col) for ch in (' ' * pad + s).ljust(COLS)]


def page(*rows_):
    out = [row('')] * ROWS
    out = list(out)
    for i, r_ in rows_:
        out[i] = r_
    return out


BLANK = page()
HOOK = page((3, row('FOR FREE?', 'pe')))
PA = page((0, row('FOSTERING', 'bl')), (1, row('ALLOWANCE', 'bl')), (2, row('PER WEEK', 'pe')),
          (3, row('1 CHILD')), (4, row('£430.88', 'or')))
PB = PA[:5] + [row('3 CHILDREN'), row('£1,292.64', 'or')]
PC = PB[:2] + [row('PER MONTH', 'pe'), PB[3], row('£1,867.15', 'or'), PB[5], row('£5,601.44', 'or')]
PD = PB[:2] + [row('PER YEAR', 'pe'), PB[3], row('£22,405.76', 'or'), PB[5], row('£67,217.28', 'or')]
PE = page((0, row('TRAINING')), (1, row('INCLUDED', 'gr')), (3, row('SUPPORT')), (4, row('EVERY STEP', 'gr')),
          (5, row('QUALIFICATIONS')), (6, row('NONE NEEDED', 'gr')))
PF = page((0, row('NEXT', 'pe')), (1, row('DEPARTURE', 'pe')), (3, row('YOUR')), (4, row('ENQUIRY', 'or')),
          (6, row('ON TIME', 'gr')))


def build_timeline():
    """Per cell: a list of segments (t0, [(ch, col), ...]); flap k falls during [t0 + k*STEP, t0 + (k+1)*STEP].
    Each page lands row by row on given times (the word that says it)."""
    rng = np.random.default_rng(12)
    cells = {(r_, c_): [] for r_ in range(ROWS) for c_ in range(COLS)}
    cur = {k: (' ', 'iv') for k in cells}
    busy = {k: -1.0 for k in cells}

    def path(a, b):
        i, j = CHARSET.index(a[0]), CHARSET.index(b[0])
        n = (j - i) % len(CHARSET)
        seq = [a] + [(CHARSET[(i + k) % len(CHARSET)], b[1]) for k in range(1, n + 1)]
        if n == 0 and a[1] != b[1]:
            seq = [a, b]
        return seq

    def go(pg, land, not_before=0.0):
        """land: {row: time}; rows not listed land just before the first listed one."""
        first = min(land.values())
        for (r_, c_) in cells:
            tgt = pg[r_][c_]
            a = cur[(r_, c_)]
            if a == tgt:
                continue
            seq = path(a, tgt)
            end = land.get(r_, first - 0.3 + r_ * 0.03) + c_ * 0.008 + rng.uniform(-0.05, 0.05)
            st = max(end - (len(seq) - 1) * STEP, busy[(r_, c_)] + 0.03, not_before + c_ * 0.01)
            cells[(r_, c_)].append((st, seq))
            cur[(r_, c_)] = tgt
            busy[(r_, c_)] = st + (len(seq) - 1) * STEP

    def spin_land(t0, pg, land):
        """Random clatter from t0, then each cell runs into its target so it lands on time."""
        first = min(land.values())
        for (r_, c_) in cells:
            tgt = pg[r_][c_]
            end = land.get(r_, first - 0.35 + r_ * 0.04) + c_ * 0.01 + rng.uniform(-0.06, 0.06)
            st = t0 + rng.uniform(0, 0.25) + c_ * 0.01
            n_total = max(4, int((end - st) / STEP))
            seq = [cur[(r_, c_)]]
            for _ in range(200):
                last = (CHARSET[int(rng.integers(1, len(CHARSET)))], 'iv')
                tail = path(last, tgt)
                if len(tail) - 1 <= n_total - 2:
                    break
            n_rand = max(1, n_total - (len(tail) - 1) - 1)
            seq += [(CHARSET[int(rng.integers(1, len(CHARSET)))], 'iv') for _ in range(n_rand - 1)] + [last]
            seq = seq + tail[1:]
            st = end - (len(seq) - 1) * STEP
            cells[(r_, c_)].append((st, seq))
            cur[(r_, c_)] = tgt
            busy[(r_, c_)] = end

    go(HOOK, {3: T_HOOK + 1.0})
    spin_land(T_SPIN, PA, {4: T_A, 3: T_A - 0.25, 2: T_A - 0.45})
    go(PB, {5: T_B0 + 0.25, 6: T_B})
    go(PC, {2: T_C0 + 0.1, 4: T_C, 6: T_C2})
    go(PD, {2: T_D0 + 0.1, 4: T_D, 6: T_D2})
    go(PE, {0: T_E, 1: T_E1, 3: T_E2, 4: T_E3, 5: T_E4, 6: T_E5})
    go(PF, {0: T_F - 0.1, 1: T_F, 3: T_F + 0.15, 4: T_F + 0.3, 6: T_F + 0.5}, not_before=T_E5 + 0.3)
    return cells


CELLS = build_timeline()


def flips_between(t0, t1):
    """Flap falls in [t0, t1) - used by the audio for the clatter."""
    n = 0
    out = []
    for segs in CELLS.values():
        for st, seq in segs:
            for k in range(len(seq) - 1):
                tk = st + (k + 1) * STEP
                if t0 <= tk < t1:
                    out.append(tk)
    return out


# ------------------------------------------------------------------ flap sprites
@functools.lru_cache(None)
def flap_font(size):
    return ImageFont.truetype(NUN, size)


@functools.lru_cache(None)
def cell_img(ch, col):
    """A whole flap card (RGB float) with its glyph; split into halves by the caller."""
    yy = np.linspace(0, 1, CH, dtype=np.float32)[:, None, None]
    top = hx('#3A1636') * (1 - yy) + hx('#2A0F27') * yy
    c = np.ones((CH, CW, 3), np.float32) * top
    lower = yy[:, 0, 0] > 0.5
    c[lower] *= 0.86
    if ch != ' ':
        f = flap_font(int(CH * 0.70))
        im = Image.new('L', (CW * 3, CH * 2), 0)
        ImageDraw.Draw(im).text((CW * 1.5, CH), ch, font=f, fill=255, anchor='mm')
        g = np.asarray(im, np.float32) / 255
        xs = np.where(g.max(0) > 0.02)[0]
        g = g[CH // 2:CH // 2 + CH, xs.min():xs.max() + 1]
        if g.shape[1] > CW - 10 * SC:                         # condense wide glyphs to fit the flap
            g = cv2.resize(g, (int(CW - 10 * SC), CH), interpolation=cv2.INTER_AREA)
        x0 = (CW - g.shape[1]) // 2
        cc = np.array(COLS_[col], np.float32)
        a = g[..., None]
        c[:, x0:x0 + g.shape[1]] = c[:, x0:x0 + g.shape[1]] * (1 - a) + cc * a
        c[CH // 2:] = np.where(lower[CH // 2:, None, None], c[CH // 2:], c[CH // 2:])
    # rounded corners mask, hinge gap, top sheen
    m = rrect(CW, CH, int(7 * SC), WHITE)[..., 3]
    hg = int(CH / 2)
    c[hg - int(1.5 * SC):hg + int(1.5 * SC)] = hx('#0C030B')
    c[:int(3 * SC)] += 0.05
    return np.dstack([np.clip(c, 0, 1), m])


def halves(ch, col):
    img = cell_img(ch, col)
    h2 = CH // 2
    return img[:h2], img[h2:]


def squash(half, frac, anchor_bottom, shade):
    """Fold a half-card about the hinge: vertical scale frac (0..1), darkened."""
    h = max(1, int(round(half.shape[0] * frac)))
    s = cv2.resize(half, (half.shape[1], h), interpolation=cv2.INTER_AREA)
    s = s.copy()
    s[..., :3] *= shade
    return s, (half.shape[0] - h if anchor_bottom else 0)


def cell_state(key, t):
    """(a, b, p) for a cell: flipping from a to b with phase p, or (a, None, 0) at rest."""
    segs = CELLS[key]
    state = (' ', 'iv')
    for st, seq in segs:
        n = len(seq) - 1
        if t < st:
            break
        k = (t - st) / STEP
        if k >= n:
            state = seq[-1]
            continue
        i = int(k)
        return seq[i], seq[i + 1], k - i
    return state, None, 0.0


def draw_cell(dst, x, y, a, b, p):
    h2 = CH // 2
    if b is None:
        paste(dst, cell_img(*a), x, y)
        return
    at_, ab_ = halves(*a)
    bt_, bb_ = halves(*b)
    paste(dst, bt_, x, y)                                    # the next card's top, revealed behind
    paste(dst, ab_, x, y + h2)                               # the current card's bottom, still showing
    if p < 0.5:                                              # top leaf of the old card falls towards us
        fr = math.cos(math.pi * p)
        s, off = squash(at_, fr, True, 1 - 0.45 * (1 - fr))
        paste(dst, s, x, y + off)
        dst[int(y):int(y + h2), int(x):int(x + CW), :3] *= 1  # (shadow cast below handled by shade)
    else:                                                    # it lands as the new card's bottom
        fr = -math.cos(math.pi * p)
        s, off = squash(bb_, fr, False, 0.55 + 0.45 * fr)
        paste(dst, s, x, y + h2)


@functools.lru_cache(None)
def housing():
    """The plum board frame: bevelled, glossy, with the white logo on a header plate and four screws."""
    yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
    c = np.ones((BH, BW, 3), np.float32) * PLUM * (1.08 - 0.25 * yy[..., None] / BH)
    c += np.exp(-(((xx - BW * 0.3) / (BW * 0.5)) ** 2 + ((yy - BH * 0.1) / (BH * 0.4)) ** 2))[..., None] * 0.07
    b = int(10 * SC)                                         # bevel: light top-left, dark bottom-right
    c[:b] += 0.10
    c[:, :b] += 0.06
    c[-b:] *= 0.7
    c[:, -b:] *= 0.78
    m = rrect(BW, BH, int(30 * SC), WHITE)[..., 3]
    img = np.dstack([np.clip(c, 0, 1), m])
    # recessed panel behind the flaps
    rx0, ry0 = PADX - int(14 * SC), PADT - int(14 * SC)
    rw, rh = BW - 2 * rx0, BH - ry0 - PADB + int(14 * SC)
    paste(img, rrect(rw, rh, int(16 * SC), hx('#14060F')), rx0, ry0)
    paste(img, rrect(rw, int(6 * SC), int(3 * SC), hx('#08020A'), 0.8), rx0, ry0)
    lg = R.logo_white(int(300 * SC))
    paste(img, lg, (BW - lg.shape[1]) / 2, (PADT - int(14 * SC) - lg.shape[0]) / 2)
    for sx in (int(34 * SC), BW - int(34 * SC)):             # screws
        for sy in (int(34 * SC), BH - int(22 * SC)):
            sc_ = np.zeros((int(16 * SC), int(16 * SC)), np.float32)
            cv2.circle(sc_, (sc_.shape[1] // 2, sc_.shape[0] // 2), int(7 * SC), 1, -1, cv2.LINE_AA)
            paste(img, np.dstack([np.ones(sc_.shape + (3,), np.float32) * hx('#C9A9C3'), sc_ * 0.8]), sx - sc_.shape[1] / 2, sy - sc_.shape[0] / 2)
    return img


GLOW_ROWS = {}                                               # row -> time it landed with a price (for a glow)


def board(t):
    img = housing().copy()
    for r_ in range(ROWS):
        y = PADT + r_ * (CH + GY)
        for c_ in range(COLS):
            x = PADX + c_ * (CW + GX)
            a, b, p = cell_state((r_, c_), t)
            draw_cell(img, x, y, a, b, p)
    return img


# ------------------------------------------------------------------ camera
def cam(t):
    """(rx, ry, zoom, focus_y_on_board 0..1, screen cx, cy)"""
    keys = [  # t, rx, ry, zoom, fy
        (0.0, 14, -18, 1.5, 0.55),
        (T_SPIN, 10, -12, 1.3, 0.5),
        (T_A - 1.0, 6, 8, 1.55, 0.62),
        (T_A + 0.3, 4, 3, 1.0, 0.5),
        (T_B0, 4, -4, 1.02, 0.5),
        (T_B + 1.5, 3, 4, 1.07, 0.66),
        (T_C0, 3, 5, 1.02, 0.52),
        (T_C2 + 1.0, 4, -4, 1.07, 0.66),
        (T_D0, 5, -3, 1.0, 0.5),
        (T_D, 3, 1, 1.06, 0.58),
        (T_D2 + 1.2, 2, 0, 1.09, 0.68),
        (T_E - 0.4, 3, 2, 1.0, 0.5),
        (T_F - 0.3, 4, -5, 1.02, 0.5),
        (T_END, 6, 8, 1.2, 0.6),
    ]
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        if a[0] <= t <= b[0]:
            u = e_inout((t - a[0]) / max(1e-3, b[0] - a[0]))
            v = [a[j] + (b[j] - a[j]) * u for j in range(1, 5)]
            break
    else:
        v = list(keys[-1][1:])
    rx, ry, z, fy = v
    rx += 0.6 * math.sin(t * 0.9)
    ry += 0.8 * math.sin(t * 0.6 + 1)
    return rx, ry, z, fy


def homography(rx, ry, zoom, fy, cx=W / 2, cy=1090, f=2200.0):
    w, h = BW, BH
    pts = np.float32([[-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]])
    ax, ay = math.radians(rx), math.radians(ry)
    Rx = np.array([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]])
    Ry = np.array([[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]])
    P = pts @ (Ry @ Rx).T
    z = P[:, 2] + f
    xy = P[:, :2] * (f / z)[:, None]
    s = zoom * 980.0 / w
    foc = np.array([0, (fy - 0.5) * h]) * s
    dst = xy * s + np.array([cx, cy]) - foc
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    return cv2.getPerspectiveTransform(src, dst.astype(np.float32)), dst


# ------------------------------------------------------------------ room
@functools.lru_cache(None)
def room():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    c = np.ones((H, W, 3), np.float32) * hx('#1C0819')
    for px in range(0, W, 120):                               # wall panels
        c[:, px:px + 2] *= 0.82
    spot = np.exp(-(((xx - 540) / 620) ** 2 + ((yy - 900) / 760) ** 2))[..., None]
    c = c + spot * (PLUM * 0.55 + MAG * 0.12)
    rng = np.random.default_rng(3)
    bok = np.zeros((H, W, 3), np.float32)
    for _ in range(26):
        x, y, r_ = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(16, 60)
        col = [ORANGE, MAG, PEACH, hx('#8FD23A')][int(rng.integers(0, 4))]
        cv2.circle(bok, (int(x), int(y)), int(r_), tuple(float(v) * rng.uniform(0.08, 0.22) for v in col), -1, cv2.LINE_AA)
    bok = cv2.GaussianBlur(bok, (0, 0), 9)
    c = c + bok
    vig = 1 - 0.55 * (((xx - W / 2) / W) ** 2 * 2 + ((yy - H * 0.5) / H) ** 2 * 1.6)
    return np.clip(c * vig[..., None], 0, 1)


# ------------------------------------------------------------------ overlays
def cap(c, t, t0, t1, lines_, y, size=66):
    """Caption lines on a dark plum pill so they read over the board in close-ups."""
    if t < t0 - 0.05 or t > t1 + 0.35:
        return
    a = e_out(prog(t, t0, 0.3)) * (1 - prog(t, t1, 0.3))
    rise = (1 - e_out(prog(t, t0, 0.4))) * 24
    sprs = [R.cap_line(tuple(ln), size, tuple(WHITE)) for ln in lines_]
    lh = int(size * 1.2)
    w = max(sp.shape[1] for sp in sprs) + 80
    h = lh * len(sprs) + 44
    blk = rrect(w, h, min(48, h // 2), hx('#1A0718'), 0.82)
    for i, sp in enumerate(sprs):
        paste(blk, sp, (w - sp.shape[1]) / 2, 22 + i * lh + (lh - sp.shape[0]) / 2)
    put(c, blk, W / 2, y + rise, a)


@functools.lru_cache(None)
def emoji(ch, size):
    f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    a = np.asarray(im, np.float32) / 255
    ys, xs = np.where(a[..., 3] > 0.02)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return cv2.resize(a, (size, int(a.shape[0] * size / a.shape[1])), interpolation=cv2.INTER_AREA)


@functools.lru_cache(None)
def bubble(s, left):
    t_ = text(s, 'n800', 46, tuple(INK))
    w, h = t_.shape[1] + 64, t_.shape[0] + 40
    b = np.zeros((h + 24, w, 4), np.float32)
    paste(b, rrect(w, h, h // 2, WHITE), 0, 0)
    tail = np.zeros((26, 40), np.float32)
    pts = np.array([[4, 0], [36, 0], [8 if left else 32, 24]], np.int32)
    cv2.fillPoly(tail, [pts], 1, cv2.LINE_AA)
    paste(b, np.dstack([np.ones(tail.shape + (3,), np.float32) * WHITE, tail]), 44 if left else w - 84, h - 2)
    paste(b, t_, 32, 20)
    return b


GUESSES = [('“Fifty quid?”', True, 260, 1590), ('“A hundred, maybe?”', False, 740, 1700), ('“Isn’t it volunteering?”', True, 430, 1810)]


def smallprint(c, t):
    a = e_out(prog(t, T_A + 0.3, 0.5)) * (1 - prog(t, T_E - 0.5, 0.3))
    put(c, text('Based on continuous placements for 52 weeks at the same allowance rate.', 'n700', 26, tuple(hx('#E3CFE0'))), W / 2, 1620, a)


def end_card(t):
    c = R.bg_plum().copy()
    e0 = T_END
    put(c, R.logo_white(480), W / 2, 420, e_out(prog(t, e0 + 0.1, 0.5)), s=0.9 + 0.1 * e_out(prog(t, e0 + 0.1, 0.6)))
    cap(c, t, e0 + 0.3, 99, [[('Your fostering', None)], [('allowance,', None), ('explained.', tuple(PEACH))]], 690, 70)
    bp = prog(t, T_START - 0.3, 0.45)
    if bp > 0:
        bt = text('Start your enquiry', 'n900', 50, tuple(WHITE))
        b = rrect(bt.shape[1] + 116, 112, 56, MAG)
        paste(b, bt, 58, 56 - bt.shape[0] / 2)
        pulse = 1 + 0.03 * math.sin((t - T_START) * 5) * (t > T_START + 0.5)
        put(c, b, W / 2, 1010, e_out(bp * 2), s=(0.7 + 0.3 * e_back(bp)) * pulse)
    put(c, text('It carries no obligation', 'n700', 40, tuple(BLUSH)), W / 2, 1125, e_out(prog(t, T_IT - 0.1, 0.45)))
    put(c, text('0161 241 1332  ·  organicfostering.co.uk', 'n700', 34, tuple(BLUSH)), W / 2, 1210, e_out(prog(t, e0 + 0.9, 0.5)))
    fa = e_out(prog(t, e0 + 1.2, 0.6))
    for i, ln in enumerate(['Figures assume continuous fostering placements for 52 weeks at the same allowance rate.',
                            'Allowances are paid while a child is in placement. Every household is assessed individually.']):
        put(c, text(ln, 'n700', 24, tuple(hx('#E3CFE0'))), W / 2, 1640 + i * 38, fa)
    return c


# ------------------------------------------------------------------ frame
def frame(t):
    if t >= T_END:
        c = end_card(t)
    else:
        c = room().copy()
        lights = 0.45 + 0.55 * e_out(prog(t, T_SPIN - 0.25, 0.4))          # the board "powers up" for the spin
        rx, ry, z, fy = cam(t)
        Hm, dst = homography(rx, ry, z, fy)
        bd = board(t)
        # soft cast shadow + orange glow behind the board
        sh = cv2.warpPerspective(bd[..., 3], Hm, (W, H), flags=cv2.INTER_LINEAR)
        shb = cv2.GaussianBlur(sh, (0, 0), 40)
        shb = np.roll(shb, 40, axis=0)
        c = c * (1 - 0.6 * shb[..., None])
        land = max([e_out(prog(t, tt - 0.05, 0.12)) * (1 - prog(t, tt + 0.1, 0.9)) for tt in (T_A, T_B, T_C, T_C2, T_D, T_D2)] + [0])
        glow = cv2.GaussianBlur(sh, (0, 0), 60)
        c = c + glow[..., None] * ORANGE * (0.10 + 0.25 * land) * lights
        lay = cv2.warpPerspective(bd, Hm, (W, H), flags=cv2.INTER_LINEAR)
        lay[..., :3] *= lights
        a = lay[..., 3:4]
        c = c * (1 - a) + lay[..., :3] * a
        # moving sheen across the board glass
        sx = (t * 260) % (W + 900) - 450
        yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
        band = np.exp(-(((xx + (yy - 1000) * 0.45) - sx) / 90) ** 2) * 0.06
        band = cv2.resize(band, (W, H))
        c = c + band[..., None] * a * lights
        # overlays
        cap(c, t, T_HOOK - 0.1, T_SPIN - 0.05, [[('Foster carers do it', None)], [('for free.', None), ('Right?', tuple(PEACH))]], 300, 72)
        if T_SPIN - 0.1 <= t < T_A:
            ea = e_out(prog(t, T_SPIN, 0.3)) * (1 - prog(t, T_A - 0.5, 0.3))
            cl = R.cap_line((('Guess the weekly allowance.', None),), 56, tuple(WHITE))
            cl2 = R.cap_line((('Comment before it lands', tuple(PEACH)),), 50, tuple(WHITE))
            em = emoji('👇', 54)
            w = max(cl.shape[1], cl2.shape[1] + 70) + 80
            blk = rrect(w, 190, 48, hx('#1A0718'), 0.82)
            paste(blk, cl, (w - cl.shape[1]) / 2, 22)
            x2 = (w - cl2.shape[1] - 66) / 2
            paste(blk, cl2, x2, 100)
            paste(blk, em, x2 + cl2.shape[1] + 12, 100 + (cl2.shape[0] - em.shape[0]) / 2)
            put(c, blk, W / 2, 300 + (1 - e_out(prog(t, T_SPIN, 0.4))) * 24, ea)
            for (s_, left, x, y), tg in zip(GUESSES, T_G):
                bp = prog(t, tg - 0.05, 0.3)
                if bp > 0:
                    put(c, bubble(s_, left), x, y, e_out(bp * 2) * (1 - prog(t, T_A - 0.4, 0.3)), s=0.6 + 0.4 * e_back(bp))
        cap(c, t, T_A + 0.1, T_B0 - 0.3, [[('For each child', None), ('you care for', tuple(PEACH))]], 260, 62)
        cap(c, t, T_B0 - 0.05, T_C0 - 0.3, [[('Caring for', None), ('three?', tuple(PEACH))]], 260, 70)
        cap(c, t, T_C0 - 0.05, T_D0 - 0.3, [[('Every', None), ('month', tuple(PEACH))]], 260, 72)
        cap(c, t, T_D0 - 0.05, T_E - 0.4, [[('And every', None), ('year', tuple(PEACH))]], 260, 72)
        cap(c, t, T_E - 0.25, T_F - 0.3, [[('And it comes with', None)]], 260, 68)
        cap(c, t, T_F - 0.1, T_END, [[('Your enquiry', None), ('is next.', tuple(PEACH))]], 260, 72)
        smallprint(c, t)
    d = 0.4
    if T_END - d / 2 <= t < T_END + d / 2:                                # dip through black into the end card
        c = c * (1 - 0.85 * (1 - abs((t - T_END) / (d / 2))))
    c = c * prog(t, 0, 0.25) * (1 - prog(t, DUR - 0.6, 0.6))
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
