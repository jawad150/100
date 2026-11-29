"""OF reel 2 "Swipe the myths" - 9:16, ~38 s, 30 fps. Swipe-card myth vs fact (after the user's swipe-app reference),
all new: ElevenLabs voice (Kerry), six new illustrative images (ElevenLabs Seedream 5 Pro, brand photography rules),
card swipes with MYTH / FACT stamps, a deck that refills, a match scene with a heart and confetti leaves, a plum sheet
sliding up into a plum end card with the white logo.

Usage: python3 reel_myths.py still 1,5 | range a b
"""
import os, sys, math, json, re, functools, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
import cv2

_spec = importlib.util.spec_from_file_location('ofr', os.path.join(HERE, 'reel_of.py'))
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
from_r = ['text', 'paste', 'xform', 'rmask', 'rrect', 'with_shadow', 'pop', 'rise', 'e_out', 'e_in', 'e_inout', 'e_back', 'smooth',
          'clamp', 'prog', 'emblem', 'logo', 'F', 'caption', 'hx', 'PLUM', 'MAG', 'ORANGE', 'GREEN', 'IVORY', 'PAPER', 'BLUSH', 'PEACH',
          'LEAF', 'INK', 'MUTED', 'OINK', 'GINK', 'WHITE', 'tag_pill']
globals().update({k: getattr(R, k) for k in from_r})

ROOT = os.path.abspath(os.path.join(HERE, '..'))
S = f'{ROOT}/workspace_myths'
W, H = 1080, 1920
FPS = 30
LEAD = 0.3
WORDS = [(w, a + LEAD, b + LEAD) for w, a, b in json.load(open(f'{S}/tts/vo_tight_words.json'))]
DUR = round(WORDS[-1][2] + 1.9, 2)
NF = int(DUR * FPS)


def norm(w):
    return re.sub(r"[^a-z0-9']", '', w.lower())


def WT(word, k=0):
    n = 0
    for w, a, b in WORDS:
        if norm(w).startswith(word):
            if n == k:
                return a
            n += 1
    raise KeyError(word)


# beats from the voice
CARDS = [  # image, statement, (stamp time), kind, headline, accent, subline, statement start
    ('rent.png', 'I need to own my home.', WT('myth', 1), 'myth', 'Renting is', 'fine.', 'You will need a spare bedroom.', WT('need', 0) - 0.15),
    ('single.png', 'I have to be married.', WT('myth', 2), 'myth', 'Single people foster', 'too.', 'Married, single or in a relationship.', WT('i', 2) - 0.15),
    ('allot.png', "I'm too old.", WT('myth', 3), 'myth', 'No upper age', 'limit.', 'Health and energy matter more.', WT("i'm") - 0.15),
    ('call.png', 'I need all the answers.', WT('myth', 4), 'myth', 'We', 'train you.', 'Training and advice outside normal hours.', WT('need', 1) - 0.15),
    ('chapati.png', "A child's culture and faith matter.", WT('fact'), 'fact', 'Culture and faith', 'matter.', 'We match children with carers who understand them.', WT("child's") - 0.3),
]
T_MATCH = WT('could') - 0.35
T_SHEET = WT('start') - 0.45
CW, CH = 820, 1080
FX = {'rent.png': 0.36, 'single.png': 0.45, 'allot.png': 0.7, 'call.png': 0.22, 'chapati.png': 0.52, 'door.png': 0.83}
CX, CY = W / 2, 1010


@functools.lru_cache(None)
def ground():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    c = np.ones((H, W, 3), np.float32) * IVORY
    g1 = np.exp(-(((xx - 1050) / 560) ** 2 + ((yy - 80) / 560) ** 2))
    g2 = np.exp(-(((xx - 20) / 640) ** 2 + ((yy - 1880) / 640) ** 2))
    c = c * (1 - 0.8 * g1[..., None]) + hx('#F2D6EA') * 0.8 * g1[..., None]
    c = c * (1 - 0.8 * g2[..., None]) + hx('#DDEFC6') * 0.8 * g2[..., None]
    return c.astype(np.float32)


@functools.lru_cache(maxsize=16)
def card_spr(img, statement, kind):
    """An app card: photo on top, a white panel with the thought in quotes."""
    im = cv2.imread(f'{S}/img/{img}')[..., ::-1].astype(np.float32) / 255
    ph_h = 760
    ih, iw = im.shape[:2]
    sc = max(CW / iw, ph_h / ih)
    rs = cv2.resize(im, (int(iw * sc) + 2, int(ih * sc) + 2), interpolation=cv2.INTER_AREA)
    y0 = int((rs.shape[0] - ph_h) * 0.3)
    x0 = int((rs.shape[1] - CW) * FX.get(img, 0.5))
    photo = rs[y0:y0 + ph_h, x0:x0 + CW]
    card = np.ones((CH, CW, 3), np.float32) * PAPER
    card[:ph_h] = photo
    lab = 'COMMON THOUGHT' if kind == 'myth' else 'WHAT REALLY MATTERS'
    R.paste(card, text(lab, 800, 26, tuple(MAG if kind == 'myth' else GINK), 0.12), 48, ph_h + 60, 1, 'l')
    st = f'“{statement}”'
    f = F(800, 52)
    if f.getlength(st) > CW - 96:                                    # wrap to two lines
        words = st.split()
        cut = min(range(1, len(words)), key=lambda i: abs(f.getlength(' '.join(words[:i])) - f.getlength(' '.join(words[i:]))))
        lines = [' '.join(words[:cut]), ' '.join(words[cut:])]
    else:
        lines = [st]
    for i, ln in enumerate(lines):
        R.paste(card, text(ln, 800, 52, tuple(INK), -0.02), 48, ph_h + 130 + i * 64, 1, 'l')
    m = rmask(CW, CH, 44)
    return with_shadow(np.dstack([card * m[..., None], m]), 28, 22, 0.3)


@functools.lru_cache(maxsize=4)
def stamp(kind):
    word, col = ('MYTH', MAG) if kind == 'myth' else ('FACT', GREEN)
    t = text(word, 900, 96, tuple(col), 0.06)
    w, h = t.shape[1] + 70, t.shape[0] + 50
    m = np.zeros((h * 4, w * 4), np.uint8)
    cv2.rectangle(m, (14, 14), (w * 4 - 14, h * 4 - 14), 255, 28, cv2.LINE_AA)
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    s = np.dstack([m[..., None] * col, m])
    R.paste(s, t, w / 2, h / 2)
    rng = np.random.default_rng(3)
    grain = cv2.GaussianBlur((rng.random((h, w)) > 0.18).astype(np.float32), (0, 0), 0.8)
    s = s * (0.75 + 0.25 * grain[..., None])
    return xform(s, 1.0, 14 if kind == 'myth' else -14)


def button(sym, col, size=128):
    S4 = size * 4
    m = np.zeros((S4, S4), np.uint8)
    cv2.circle(m, (S4 // 2, S4 // 2), S4 // 2 - 8, 255, -1, cv2.LINE_AA)
    g = np.zeros((S4, S4), np.uint8)
    if sym == 'x':
        d = int(S4 * 0.18)
        cv2.line(g, (S4 // 2 - d, S4 // 2 - d), (S4 // 2 + d, S4 // 2 + d), 255, int(S4 * 0.07), cv2.LINE_AA)
        cv2.line(g, (S4 // 2 + d, S4 // 2 - d), (S4 // 2 - d, S4 // 2 + d), 255, int(S4 * 0.07), cv2.LINE_AA)
    else:
        pts = []
        for k in range(60):
            a = k / 60 * 2 * math.pi
            x = 16 * math.sin(a) ** 3
            y = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
            pts.append((S4 / 2 + x * S4 * 0.014, S4 / 2 + y * S4 * 0.014 + S4 * 0.02))
        cv2.fillPoly(g, [np.array(pts, np.int32)], 255, cv2.LINE_AA)
    m = cv2.resize(m, (size, size), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    g = cv2.resize(g, (size, size), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    rgb = WHITE * (1 - g[..., None]) + np.array(col, np.float32) * g[..., None]
    return with_shadow(np.dstack([rgb * m[..., None], m]), 16, 10, 0.22)


def touch(c, x, y, a=1.0):
    """A finger touch point (app-demo style)."""
    d = np.zeros((90, 90), np.float32)
    cv2.circle(d, (45, 45), 30, 1.0, -1, cv2.LINE_AA)
    d = cv2.GaussianBlur(d, (0, 0), 2) * 0.55 * a
    R.paste(c, np.dstack([d[..., None] * WHITE, d]), x, y)
    r = np.zeros((90, 90), np.float32)
    cv2.circle(r, (45, 45), 32, 1.0, 3, cv2.LINE_AA)
    R.paste(c, np.dstack([r[..., None] * INK * 0 + r[..., None] * hx('#9A8A97'), r * 0.6 * a]), x, y)


def headline(c, t, i):
    """The top line: the hook, then each card's fact with its accent word."""
    if i < 0:
        caption(c, t, 0.15, "Think you can't foster? Let's", 'swipe.', y=230, size=58, col=INK)
        return
    img, st, ts, kind, plain, acc, sub, t0 = CARDS[i]
    caption(c, t, ts + 0.05, plain, acc, y=230, size=64, col=INK)
    rise(c, text(sub, 700, 38, tuple(MUTED)), W / 2, 340, t, ts + 0.45)


def deck(c, t):
    """The card stack: the live card on top, two waiting behind; swipes left (myth) or right (fact)."""
    live = None
    for i, cd in enumerate(CARDS):
        if t < cd[2] + 0.6:
            live = i
            break
    if live is None:
        return None
    # cards waiting behind
    for k in (2, 1):
        j = live + k
        if j < len(CARDS):
            rise_u = 1.0
            s = 1 - 0.05 * k
            sp = card_spr(CARDS[j][0], CARDS[j][1], CARDS[j][3])
            R.paste(c, xform(sp, s), CX, CY - 46 * k, 0.9 if k == 1 else 0.6)
    img, st, ts, kind, plain, acc, sub, t0 = CARDS[live]
    sp = card_spr(img, st, kind)
    # rise from the stack when it becomes the top card
    prev_end = CARDS[live - 1][2] + 0.6 if live > 0 else 0.4
    u_in = e_out(prog(t, prev_end - 0.25, prev_end + 0.25)) if live > 0 else e_back(prog(t, 0.4, 1.1), 1.4)
    s_in = 0.95 + 0.05 * u_in if live > 0 else 0.7 + 0.3 * u_in
    y_in = CY - 46 * (1 - u_in) if live > 0 else CY + 600 * (1 - u_in)
    # drag + swipe
    side = -1 if kind == 'myth' else 1
    wob = 0.0
    if kind == 'myth' and live == 2:                                 # "I'm too old" gets a playful wobble first
        wob = 6 * math.sin((t - (ts - 0.7)) * 12) * (prog(t, ts - 0.9, ts - 0.6) * (1 - prog(t, ts - 0.35, ts - 0.15)))
    drag = e_in(prog(t, ts - 0.05, ts + 0.55))
    pre = e_out(prog(t, ts - 0.45, ts - 0.05)) * (1 - drag)
    dx = side * (60 * pre + 1500 * drag)
    rot = -side * (4 * pre + 22 * drag) + wob
    card = xform(sp, s_in, rot)
    if drag > 0.05:
        L = int(2 + 60 * drag)
        card = cv2.blur(card, (L, 1))
    # stamp on the card
    su = prog(t, ts - 0.12, ts + 0.08)
    out = card
    R.paste(c, out, CX + dx, y_in, 1.0)
    if su > 0:
        st_s = stamp(kind)
        k = 1.6 - 0.6 * e_out(su)
        sx = CX + dx + side * -250 + (0 if kind == 'myth' else 0)
        R.paste(c, xform(st_s, k, rot), sx if kind == 'myth' else CX + dx + 250, y_in - 380, clamp(su * 2) * (1 - drag * 0.6))
    # touch point dragging the card
    if pre > 0.02 and drag < 0.9:
        touch(c, CX + dx * 0.9 + side * 80, y_in + 200, min(pre * 2, 1 - drag))
    return live


def buttons(c, t, live):
    if live is None:
        return
    img, st, ts, kind, *_ = CARDS[live]
    bx = button('x', MAG)
    bh = button('h', GREEN)
    px = 1 + 0.18 * math.exp(-8 * max(0, t - ts)) * (t > ts) * (kind == 'myth')
    ph = 1 + 0.22 * math.exp(-8 * max(0, t - ts)) * (t > ts) * (kind == 'fact')
    a = clamp((t - 0.8) / 0.4)
    R.paste(c, xform(bx, px), W / 2 - 150, 1690, a)
    R.paste(c, xform(bh, ph), W / 2 + 150, 1690, a)


@functools.lru_cache(None)
def of_card():
    w, h = 520, 700
    m = rmask(w, h, 40)
    cd = np.ones((h, w, 3), np.float32) * PLUM
    em = emblem(300)
    white = np.dstack([em[..., 3:4] * WHITE, em[..., 3]])
    R.paste(cd, white, w / 2, 280)
    R.paste(cd, text('Organic Fostering', 800, 46, tuple(WHITE), -0.02), w / 2, 500)
    R.paste(cd, text('Cultural matching specialists', 700, 28, tuple(hx('#F2D6EA'))), w / 2, 560)
    return with_shadow(np.dstack([cd * m[..., None], m]), 26, 20, 0.3)


@functools.lru_cache(None)
def home_card():
    w, h = 520, 700
    im = cv2.imread(f'{S}/img/door.png')[..., ::-1].astype(np.float32) / 255
    ih, iw = im.shape[:2]
    ph_h = 540
    sc = max(w / iw, ph_h / ih)
    rs = cv2.resize(im, (int(iw * sc) + 2, int(ih * sc) + 2), interpolation=cv2.INTER_AREA)
    cd = np.ones((h, w, 3), np.float32) * PAPER
    x0 = int((rs.shape[1] - w) * FX['door.png'])
    cd[:ph_h] = rs[(rs.shape[0] - ph_h) // 2:(rs.shape[0] - ph_h) // 2 + ph_h, x0:x0 + w]
    R.paste(cd, text('Your home', 800, 46, tuple(INK), -0.02), w / 2, 610)
    m = rmask(w, h, 40)
    return with_shadow(np.dstack([cd * m[..., None], m]), 26, 20, 0.3)


LEAVES = None


def confetti(c, t, t0):
    """Brand leaves burst out from the heart."""
    global LEAVES
    if LEAVES is None:
        rng = np.random.default_rng(9)
        LEAVES = [(rng.uniform(0, 2 * math.pi), rng.uniform(500, 1300), rng.uniform(-400, 400), rng.choice(4), rng.uniform(26, 46))
                  for _ in range(46)]
    v = t - t0
    if v <= 0 or v > 3.2:
        return
    cols = [PLUM, MAG, GREEN, ORANGE]
    for a, spd, spin, ci, sz in LEAVES:
        r = spd * (1 - math.exp(-2.2 * v))
        x = W / 2 + math.cos(a) * r
        y = 1010 + math.sin(a) * r * 0.85 + 260 * v * v * 0.4
        lf = np.zeros((int(sz) * 4, int(sz) * 4), np.uint8)
        cv2.ellipse(lf, (int(sz) * 2, int(sz) * 2), (int(sz * 1.7), int(sz * 0.75)), 0, 0, 360, 255, -1, cv2.LINE_AA)
        lf = cv2.resize(lf, (int(sz), int(sz)), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        sp = np.dstack([lf[..., None] * cols[ci], lf])
        R.paste(c, xform(sp, 1.0, spin * v + a * 57), x, y, clamp(1.6 - v * 0.55))


def match_scene(c, t):
    k = e_out(prog(t, T_MATCH, T_MATCH + 0.6))
    R.paste(c, xform(of_card(), 1.0, -8 * k), W / 2 - 230 - 700 * (1 - k), 1010)
    R.paste(c, xform(home_card(), 1.0, 8 * k), W / 2 + 230 + 700 * (1 - k), 1030)
    hu = (t - (T_MATCH + 0.55)) / 0.45
    if hu > 0:
        hb = button('h', MAG, 170)
        R.paste(c, xform(hb, e_back(clamp(hu), 2.2)), W / 2, 1010, clamp(hu * 3))
    confetti(c, t, T_MATCH + 0.6)
    caption(c, t, T_MATCH + 0.2, 'It could be a', 'match.', y=230, size=68, col=INK)


@functools.lru_cache(None)
def logo_white(width):
    lg = cv2.imread(f'{ROOT}/workspace_three/web/logo.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    lg = cv2.resize(lg, (width, int(lg.shape[0] * width / lg.shape[1])), interpolation=cv2.INTER_AREA)
    a = lg[..., 3]
    return np.dstack([a[..., None] * WHITE, a]).astype(np.float32)


@functools.lru_cache(None)
def end_card():
    c = np.ones((H, W, 3), np.float32) * PLUM
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-(((xx - 540) / 700) ** 2 + ((yy - 760) / 700) ** 2)) * 0.18
    c = c + g[..., None] * hx('#B7006E')
    R.paste(c, logo_white(600), W / 2, 520)
    btn = rrect(600, 130, 65, WHITE)
    R.paste(btn, text('Start your enquiry', 800, 50, tuple(PLUM)), 300, 65)
    R.paste(c, with_shadow(btn, 20, 14, 0.35), W / 2, 980)
    R.paste(c, text('It carries no obligation.', 700, 40, tuple(hx('#F2D6EA'))), W / 2, 1110)
    R.paste(c, text('Every household is assessed individually.', 400, 32, tuple(hx('#E3C9DC'))), W / 2, 1170)
    R.paste(c, text('0161 241 1332  ·  organicfostering.co.uk', 700, 36, tuple(WHITE)), W / 2, 1600)
    for i, col in enumerate((MAG, ORANGE, GREEN)):
        c[H - 26:, int(W * i / 3):int(W * (i + 1) / 3)] = col
    return c


def end(t):
    c = end_card().copy()
    for i, (y, t0) in enumerate(((980, 0.3), (1110, 1.0), (1170, 1.3), (1600, 1.6))):
        pass
    v = t - T_SHEET
    if 1.6 < v < 2.3:                                                  # a touch on the button
        u = (v - 1.6) / 0.7
        r = np.zeros((300, 300), np.float32)
        cv2.circle(r, (150, 150), int(30 + 100 * u), 1.0, 5, cv2.LINE_AA)
        R.paste(c, np.dstack([r[..., None] * WHITE, r * (1 - u) * 0.8]), W / 2 + 120, 990)
        touch(c, W / 2 + 120, 990, 1 - u)
    return c


def frame(t):
    if t >= T_SHEET + 0.6:
        return end(t)
    c = ground().copy()
    if t < T_MATCH:
        live = None
        last_stamp = max([i for i, cd in enumerate(CARDS) if t >= cd[2]] or [-1])
        headline(c, t, last_stamp)
        live = deck(c, t)
        buttons(c, t, live)
        if live is None or (live == len(CARDS) - 1 and t > CARDS[-1][2] + 0.4):   # tags after the fact card
            for i, (w, kd) in enumerate((('Culture', 'n'), ('Faith', 'd'), ('Language', 'g'))):
                pop(c, tag_pill(w, kd), (260, 545, 830)[i], 1000, t, CARDS[-1][2] + 0.5 + 0.15 * i)
        if t < CARDS[0][7] - 0.2:                                       # hook: cards fan in
            pass
    else:
        if t < T_MATCH + 0.4:                                           # tags lift away
            for i, (w, kd) in enumerate((('Culture', 'n'), ('Faith', 'd'), ('Language', 'g'))):
                u = prog(t, T_MATCH, T_MATCH + 0.4)
                R.paste(c, tag_pill(w, kd), (260, 545, 830)[i], 1000 - 300 * e_in(u), 1 - u)
        match_scene(c, t)
    if t >= T_SHEET:                                                    # plum sheet slides up into the end card
        u = e_inout(prog(t, T_SHEET, T_SHEET + 0.6))
        top = int(H * (1 - u))
        e = end(t)
        m = np.zeros((H, W), np.float32)
        m[top:] = 1
        r = 60
        if top < H:
            cap = rmask(W, min(2 * r, H - top), r)[:min(r, H - top)]
            m[top:top + cap.shape[0]] = cap
        sh = cv2.GaussianBlur(np.roll(m, -20, 0), (0, 0), 24) * 0.35
        c = c * (1 - sh[..., None])
        c = c * (1 - m[..., None]) + e * m[..., None]
    return c


def final(t):
    c = np.clip(frame(t), 0, 1)
    rng = np.random.default_rng(int(t * FPS))
    return np.clip(c + rng.normal(0, 0.01, (H, W, 1)).astype(np.float32), 0, 1)


def write(path, c):
    cv2.imwrite(path, (np.clip(c, 0, 1)[..., ::-1] * 255 + 0.5).astype(np.uint8))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'still':
        d = f'{S}/stills'
        os.makedirs(d, exist_ok=True)
        for ts in sys.argv[2].split(','):
            write(f'{d}/{int(round(float(ts) * 100)):05d}.png', final(float(ts)))
            print('still', ts, flush=True)
    elif mode == 'range':
        a, b = int(sys.argv[2]), int(sys.argv[3])
        d = f'{S}/frames'
        os.makedirs(d, exist_ok=True)
        for i in range(a, min(b, NF)):
            write(f'{d}/{i:05d}.png', final(i / FPS))
            if i % 30 == 0:
                print('frame', i, flush=True)
