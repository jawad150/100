"""Organic Fostering reel "The Commute" - 1080x1920, 30 fps, about 48 s.
A story told in eleven AI stills (Seedream 5 Lite, one hero image wired in as the reference so the man stays the same):
a 5:30 alarm, the same bus, the same shift, then the call, the training, and the turn: "now his commute is the walk to
the school gate". The fostering allowance appears in one beat only, on a note he pins to the fridge.
Motion is all code: Ken Burns moves, a cold-to-golden grade, rain on the bus glass, a light leak on the turn, Nunito
captions on plum pills, a counting price note and the plum end card. Voice: ElevenLabs "Andy" (eleven_v4).
python reel_commute.py f0 f1 | still t out"""
import os, sys, math, functools, importlib.util
import numpy as np
import cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('rr', os.path.join(ROOT, 'pipeline_receipt', 'reel_receipt.py'))
R = importlib.util.module_from_spec(_s)
_s.loader.exec_module(R)
CT = R.CT
text, paste, rrect, hx = CT.text, CT.paste, CT.rrect, CT.hx
put, prog, e_out, e_in, e_inout, e_back, clamp = R.put, R.prog, R.e_out, R.e_in, R.e_inout, R.e_back, R.clamp
PLUM, MAG, ORANGE, GREEN, IVORY, BLUSH, PEACH, INK, WHITE = R.PLUM, R.MAG, R.ORANGE, R.GREEN, R.IVORY, R.BLUSH, R.PEACH, R.INK, R.WHITE
S = f'{ROOT}/workspace_commute'
W, H, FPS = 1080, 1920, 30
PILL = hx('#1A0718')

# ------------------------------------------------------------------ voice placement
# cut points sit in the real silences of the take (RMS analysis), sped up 5 % with the pitch kept
TEMPO = 1.05
# phrase 6 is a re-recorded line (tts/fix.mp3) so the allowance is clearly for the child in his care, not a wage
PH_SRC = [(0.00, 3.40), (3.40, 9.48), (9.48, 15.40), (15.40, 18.32), (18.32, 25.32), (25.32, 28.45),
          (0.00, 9.12), (37.30, 41.20), (41.20, 45.76)]
PH_FILE = ['take'] * 6 + ['fix'] + ['take'] * 2
GAP_AFTER = [0.05, 0.05, 0.12, 0.75, 0.65, 0.20, 0.45, 0.35]     # a beat for the phone, a beat before the turn
PH_TGT = [0.75]
for k in range(1, len(PH_SRC)):
    a_, b_ = PH_SRC[k - 1]
    PH_TGT.append(PH_TGT[-1] + (b_ - a_) / TEMPO + GAP_AFTER[k - 1])


def at(src, k):
    return PH_TGT[k] + (src - PH_SRC[k][0]) / TEMPO


VOICE_END = at(45.76, 8)
DUR = round(VOICE_END + 2.2, 2)
NF = int(DUR * FPS)

T_BUS, T_SHIFT, T_FEEL = at(3.70, 1), at(4.76, 1), at(6.02, 1)
T_COACH, T_HOMEWORK = at(9.72, 2), at(14.12, 2)
T_EVENING, T_CALL_END = at(15.72, 3), at(18.56, 3)
T_TRAIN, T_TRAINED = at(18.60, 4), at(20.46, 4)
T_TURN = at(25.58, 5)
T_CARE = at(0.20, 6)                                  # "And for every child in his care,"
T_FRIDGE = at(2.45, 6)                                # "there's a fostering allowance..."
T_ALLOW, T_FOUR, T_88_END = at(3.30, 6), at(4.18, 6), at(6.34, 6)
T_NEED = at(7.04, 6)                                  # "to help give them everything they need"
T_EACH = T_NEED + 0.45                                # the yearly line
T_CARES_END = at(9.10, 6) + 0.25
T_SAME, T_REASON = at(37.70, 7), at(38.98, 7)
T_START = at(41.42, 8)
T_IT = at(44.10, 8)
T_END = T_IT - 0.55
MUSIC_AT = T_TURN - 20.6              # the bed's lift (20.6 s in) lands on "Now, his commute..."

# ------------------------------------------------------------------ stills
IW, IH = 1440, 2560


def seven_seg(digits, h=46, col=(255, 40, 30), th=7):
    """Red seven-segment readout, drawn by hand (no LCD font on the box)."""
    segs = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc',
            '8': 'abcdefg', '9': 'abcdfg'}
    dw, gap = int(h * 0.55), int(h * 0.22)
    cw = sum(dw if c != ':' else int(h * 0.25) for c in digits) + gap * (len(digits) - 1) + 20
    im = Image.new('RGB', (cw, h + 20), (0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 10
    for c in digits:
        if c == ':':
            for yy in (0.32, 0.68):
                d.ellipse([x + 2, 10 + h * yy - 4, x + 10, 10 + h * yy + 4], fill=col)
            x += int(h * 0.25) + gap
            continue
        y0, hh = 10, h
        P = {'a': [(x + 3, y0), (x + dw - 3, y0)], 'g': [(x + 3, y0 + hh / 2), (x + dw - 3, y0 + hh / 2)],
             'd': [(x + 3, y0 + hh), (x + dw - 3, y0 + hh)], 'f': [(x, y0 + 3), (x, y0 + hh / 2 - 3)],
             'b': [(x + dw, y0 + 3), (x + dw, y0 + hh / 2 - 3)], 'e': [(x, y0 + hh / 2 + 3), (x, y0 + hh - 3)],
             'c': [(x + dw, y0 + hh / 2 + 3), (x + dw, y0 + hh - 3)]}
        for s_ in segs[c]:
            d.line(P[s_], fill=col, width=th)
        x += dw + gap
    a = np.asarray(im, np.float32) / 255
    return a


@functools.lru_cache(None)
def still(name):
    img = np.asarray(Image.open(f'{S}/img/{name}.png').convert('RGB'), np.float32) / 255
    if name == 'c1_alarm':
        # the generated clock shows nonsense digits: repaint the display glass and draw 05:30
        x0, y0, x1, y1 = 1162, 1284, 1352, 1342
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * 0.12 + np.array([0.05, 0.01, 0.01], np.float32)
        seg = seven_seg('05:30', h=40, th=7)
        seg = cv2.resize(seg, (x1 - x0 - 14, y1 - y0 - 8), interpolation=cv2.INTER_AREA)
        glow = cv2.GaussianBlur(seg, (0, 0), 9) * 1.6
        sh, sw = seg.shape[:2]
        gy, gx = y0 + 4, x0 + 7
        pad = 40
        region = img[gy - pad:gy + sh + pad, gx - pad:gx + sw + pad]
        gl = np.zeros_like(region)
        gl[pad:pad + sh, pad:pad + sw] = seg
        gl = cv2.GaussianBlur(gl, (0, 0), 14) * 1.2
        region += gl
        img[gy:gy + sh, gx:gx + sw] = np.maximum(img[gy:gy + sh, gx:gx + sw], cv2.GaussianBlur(seg, (0, 0), 1.2))
        img[gy:gy + sh, gx:gx + sw] += glow * 0.25
        img = np.clip(img, 0, 1)
    return img


def kb(name, t, t0, t1, z0, z1, c0, c1, shake=0.0):
    img = still(name)
    p = e_inout(prog(t, t0, t1 - t0)) * 0.5 + prog(t, t0, t1 - t0) * 0.5
    cx, cy = c0[0] + (c1[0] - c0[0]) * p, c0[1] + (c1[1] - c0[1]) * p
    if shake:
        cx += shake * (math.sin(t * 1.7) + 0.5 * math.sin(t * 3.1 + 1))
        cy += shake * (math.sin(t * 1.3 + 2) + 0.5 * math.sin(t * 2.6))
    s = W / IW * (z0 + (z1 - z0) * p)
    hw, hh = W / 2 / s + 2, H / 2 / s + 2              # never let the move run past the edge of the still
    cx, cy = min(max(cx, hw), IW - hw), min(max(cy, hh), IH - hh)
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def grade(c, warm):
    """warm < 0: colder, flatter; warm > 0: golden."""
    if warm < 0:
        k = -warm
        lum = c.mean(2, keepdims=True)
        c = c * (1 - 0.35 * k) + lum * 0.35 * k
        c = c * (1 + np.array([-0.06, 0.0, 0.07], np.float32) * k)
    elif warm > 0:
        k = warm
        c = c * (1 + np.array([0.06, 0.02, -0.06], np.float32) * k)
        c = c + (c ** 2) * np.array([0.05, 0.03, 0.0], np.float32) * k
    return c


# name, start time, (z0, z1), (c0), (c1), warmth, handheld
SCENES = [
    ('c1_alarm', 0.0, (1.30, 1.40), (820, 1340), (880, 1320), -0.5, 3),
    ('c2_bus', T_BUS, (1.08, 1.15), (720, 1300), (760, 1260), -0.6, 4),
    ('c3_depot', T_SHIFT, (1.04, 1.22), (720, 1300), (720, 1240), -0.6, 0),
    ('c2_bus', T_FEEL, (1.55, 1.68), (860, 1420), (880, 1370), -0.7, 3),
    ('c3b_coach', T_COACH, (1.06, 1.16), (760, 1320), (820, 1260), 0.25, 4),
    ('c4_hero', T_EVENING, (1.28, 1.12), (800, 1330), (740, 1300), 0.0, 3),
    ('c5_train', T_TRAIN, (1.08, 1.18), (520, 1420), (560, 1330), 0.15, 3),
    ('c6b_gate', T_TURN, (1.03, 1.16), (720, 1330), (720, 1230), 0.55, 4),
    ('c7_fridge', T_FRIDGE, (1.08, 1.14), (880, 1380), (860, 1340), 0.35, 3),
    ('c6_breakfast', T_SAME, (1.06, 1.15), (720, 1360), (700, 1300), 0.5, 3),
    ('c8_step', T_START, (1.04, 1.12), (720, 1400), (760, 1320), 0.5, 2),
]
XF = 0.32


def scene_img(i, t):
    nm, t0, (z0, z1), c0, c1, warm, sh = SCENES[i]
    t1 = SCENES[i + 1][1] if i + 1 < len(SCENES) else DUR
    c = kb(nm, t, t0 - XF, t1 + XF, z0, z1, c0, c1, sh)
    if nm == 'c3_depot':        # strip lights buzz
        c = c * (1 + 0.025 * math.sin(t * 47) * math.sin(t * 7.3))
    return grade(c, warm)


# ------------------------------------------------------------------ rain on the bus glass
RNG = np.random.default_rng(11)
DROPS = [(RNG.uniform(0, W), RNG.uniform(0, H), RNG.uniform(120, 420), RNG.uniform(2, 5), RNG.uniform(0, 30)) for _ in range(46)]


def rain(c, t, a):
    if a <= 0:
        return c
    lay = np.zeros((H // 2, W // 2), np.float32)
    for x, y, v, w_, ph in DROPS:
        yy = (y + v * (t + ph)) % (H + 200) - 100
        x2 = x + 6 * math.sin(t * 0.7 + ph)
        cv2.line(lay, (int(x2 / 2), int((yy - 60) / 2)), (int(x2 / 2), int(yy / 2)), 1.0, max(1, int(w_ / 2)))
    lay = cv2.resize(cv2.GaussianBlur(lay, (0, 0), 1.4), (W, H))
    return c + lay[..., None] * hx('#CFE2FF') * 0.10 * a


# ------------------------------------------------------------------ overlays
def cap(c, t, t0, t1, lines_, y=1480, size=54):
    if t < t0 - 0.05 or t > t1 + 0.35:
        return
    a = e_out(prog(t, t0, 0.28)) * (1 - prog(t, t1, 0.28))
    rise = (1 - e_out(prog(t, t0, 0.4))) * 22
    sprs = [R.cap_line(tuple(ln), size, tuple(WHITE)) for ln in lines_]
    lh = int(size * 1.22)
    w = max(sp.shape[1] for sp in sprs) + 76
    h = lh * len(sprs) + 40
    blk = rrect(w, h, min(44, h // 2), PILL, 0.80)
    for i, sp in enumerate(sprs):
        paste(blk, sp, (w - sp.shape[1]) / 2, 20 + i * lh + (lh - sp.shape[0]) / 2)
    put(c, blk, W / 2, y + rise, a)


P_ = tuple(PEACH)
CAPS = [
    (0.85, at(3.40, 0), [[('For 12 years, his day', None)], [('started at', None), ('5:30am.', P_)]]),
    (T_BUS, T_SHIFT - 0.08, [[('Same bus.', None)]]),
    (T_SHIFT, T_FEEL - 0.08, [[('Same shift.', None)]]),
    (T_FEEL, at(9.60, 1), [[('Same feeling he could be', None)], [('doing something that', None)], [('mattered more.', P_)]]),
    (T_COACH, at(12.56, 2), [[("He'd always been the one", None)], [('young people', None), ('listened to.', P_)]]),
    (at(12.62, 2), at(15.60, 2), [[('Coaching on Saturdays.', None)], [('Helping with homework.', None)]]),
    (T_EVENING, T_CALL_END + 0.4, [[('So one evening, he', None)], [('finally', None), ('made the call.', P_)]]),
    (T_TRAIN, T_TRAINED - 0.08, [[('No qualifications', P_)], [('needed.', None)]]),
    (T_TRAINED, at(25.30, 4), [[('He trained alongside people', None)], [('just like him, with our team', None)], [('behind him', None), ('every step.', P_)]]),
    (T_TURN + 0.05, at(28.55, 5), [[('Now, his commute is', None)], [('the walk to the school gate.', P_)]]),
    (T_CARE, T_FRIDGE - 0.05, [[('And for', None), ('every child', P_), ('in his care,', None)]]),
    (T_SAME, T_REASON - 0.06, [[('Same early mornings.', None)]]),
    (T_REASON, at(41.10, 7), [[('A very different', None)], [('reason', None), ('to get up.', P_)]]),
    (T_START, T_END + 0.05, [[('Start your enquiry with', None)], [('Organic Fostering.', P_)]]),
]
CAP_SIZE = {9: 60}


@functools.lru_cache(None)
def story_tag():
    tx = text('Illustrative story  ·  AI imagery', 'n800', 26, tuple(WHITE))
    b = rrect(tx.shape[1] + 44, 52, 26, PILL, 0.55)
    paste(b, tx, 22, 26 - tx.shape[0] / 2)
    return b


def money(v):
    return f'£{v:,.2f}'


def price_note(t):
    """The fridge note: the allowance counts up as he says it, the yearly figure follows."""
    nw, nh = 800, 640
    n = np.dstack([np.ones((nh, nw, 3), np.float32) * hx('#FFFDF8'), np.ones((nh, nw), np.float32)])
    # faint ruled lines
    for y in range(150, nh - 20, 52):
        n[y:y + 2, 40:nw - 40, :3] = n[y:y + 2, 40:nw - 40, :3] * 0.94 + hx('#DCC8D8') * 0.06
    lab = text('FOSTERING ALLOWANCE', 'n900', 30, tuple(MAG), 0.12)
    paste(n, lab, (nw - lab.shape[1]) / 2, 54)
    cp = e_inout(prog(t, T_FOUR - 0.05, T_88_END - T_FOUR + 0.05))
    v = 430.88 * cp
    big = text(money(v) if cp < 1 else '£430.88', 'n900', 150, tuple(PLUM), -0.01)
    paste(n, big, (nw - big.shape[1]) / 2, 104)
    sub = text('a week for each child in his care', 'n800', 40, tuple(INK))
    sa = e_out(prog(t, T_88_END - 0.2, 0.4))
    paste(n, sub, (nw - sub.shape[1]) / 2, 296, sa)
    need = text('to help meet their everyday needs', 'n800', 36, tuple(MAG))
    paste(n, need, (nw - need.shape[1]) / 2, 352, e_out(prog(t, T_NEED - 0.1, 0.4)))
    ya = e_out(prog(t, T_EACH, 0.45))
    n[444:448, 90:nw - 90, :3] = n[444:448, 90:nw - 90, :3] * (1 - 0.5 * ya) + hx('#E6D3E2') * 0.5 * ya
    yr = text('£22,405.76 a year', 'n900', 58, tuple(PLUM))
    paste(n, yr, (nw - yr.shape[1]) / 2, 466, ya)
    for i, ln in enumerate(['Based on continuous placements for 52 weeks', 'at the same allowance rate.']):
        sp = text(ln, 'n700', 22, tuple(hx('#7A6A78')))
        paste(n, sp, (nw - sp.shape[1]) / 2, 554 + i * 28, ya)
    return n


@functools.lru_cache(None)
def pin():
    s = 70
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    d = np.sqrt((xx - s / 2) ** 2 + (yy - s / 2) ** 2)
    a = np.clip(s / 2 - 4 - d, 0, 1)
    hl = np.exp(-(((xx - s * 0.38) ** 2 + (yy - s * 0.36) ** 2) / 60))
    col = MAG[None, None] * (0.85 + 0.15 * (1 - d / s)[..., None]) + hl[..., None] * 0.5
    return np.dstack([np.clip(col, 0, 1), a])


def draw_note(c, t):
    if t < T_ALLOW - 0.6 or t > T_CARES_END + 0.6:
        return
    p = prog(t, T_ALLOW - 0.55, 0.6)
    out = prog(t, T_CARES_END + 0.05, 0.4)
    a = e_out(p * 1.6) * (1 - out)
    y = 1330 + (1 - e_back(p)) * 700 + e_in(out) * 120
    r = -2.5 + (1 - e_out(p)) * 9
    n = price_note(t)
    sh, _ = CT.shadow_of(n, blur=30, op=0.55)
    put(c, sh, W / 2 + 10, y + 26, a, r=r)
    put(c, n, W / 2, y, a, r=r)
    pp = prog(t, T_ALLOW - 0.02, 0.25)
    put(c, pin(), W / 2 + 6, y - 310, a * e_out(pp * 2), s=1.6 - 0.6 * e_back(pp))


def light_leak(c, t):
    k = e_out(prog(t, T_TURN - 0.25, 0.25)) * (1 - e_inout(prog(t, T_TURN, 1.1)))
    if k <= 0:
        return c
    yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
    g = np.exp(-(((xx - 980) / 620) ** 2 + ((yy - 260) / 900) ** 2))
    g = cv2.resize(g, (W, H))[..., None]
    return c + g * hx('#FFC98A') * 0.9 * k + 0.25 * k


def end_card(t):
    c = R.bg_plum().copy()
    e0 = T_END
    put(c, R.logo_white(480), W / 2, 520, e_out(prog(t, e0 + 0.05, 0.5)), s=0.9 + 0.1 * e_out(prog(t, e0 + 0.05, 0.6)))
    put(c, text('Your next chapter', 'n900', 64, tuple(WHITE)), W / 2, 790, e_out(prog(t, e0 + 0.25, 0.45)))
    put(c, text('could start with one call.', 'n900', 64, tuple(PEACH)), W / 2, 870, e_out(prog(t, e0 + 0.35, 0.45)))
    bp_ = prog(t, e0 + 0.45, 0.45)
    if bp_ > 0:
        bt = text('Start your enquiry', 'n900', 50, tuple(WHITE))
        b = rrect(bt.shape[1] + 116, 112, 56, MAG)
        paste(b, bt, 58, 56 - bt.shape[0] / 2)
        pulse = 1 + 0.03 * math.sin((t - e0) * 5) * (t > e0 + 1.0)
        put(c, b, W / 2, 1060, e_out(bp_ * 2), s=(0.7 + 0.3 * e_back(bp_)) * pulse)
    put(c, text('It carries no obligation', 'n700', 40, tuple(BLUSH)), W / 2, 1180, e_out(prog(t, T_IT - 0.05, 0.45)))
    put(c, text('0161 241 1332  ·  organicfostering.co.uk', 'n700', 34, tuple(BLUSH)), W / 2, 1262, e_out(prog(t, e0 + 0.8, 0.5)))
    fa = e_out(prog(t, e0 + 1.0, 0.6))
    for i, ln in enumerate(['An illustrative story. Images are AI generated.',
                            '£22,405.76 a year assumes continuous placements for 52 weeks at the same allowance rate.']):
        put(c, text(ln, 'n700', 23, tuple(hx('#E3CFE0'))), W / 2, 1650 + i * 36, fa)
    return c


VIG = None


def vignette():
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.72)) ** 2)
        VIG = (1 - 0.42 * np.clip(d - 0.35, 0, 1) ** 1.6)[..., None]
    return VIG


def frame(t):
    if t >= T_END + 0.45:
        return end_card(t)
    # active scene and the crossfade into the next
    i = max(k for k, s in enumerate(SCENES) if s[1] - XF / 2 <= t or k == 0)
    c = scene_img(i, t)
    if i > 0 and t < SCENES[i][1] + XF / 2:
        m = e_inout((t - (SCENES[i][1] - XF / 2)) / XF)
        c = scene_img(i - 1, t) * (1 - m) + c * m
    if t < 0.6:                                         # open from black, like eyes opening
        c = c * e_out(prog(t, 0.0, 0.6))
    if SCENES[i][0] == 'c2_bus':
        c = rain(c, t, 1.0)
    c = light_leak(c, t)
    c = c * vignette()
    if t < T_END + 0.45:
        put(c, story_tag(), 60 + story_tag().shape[1] / 2, 190, 0.9 * (1 - prog(t, T_END, 0.3)))
    for k, (t0, t1, ln) in enumerate(CAPS):
        cap(c, t, t0, t1, ln, size=CAP_SIZE.get(k, 54))
    draw_note(c, t)
    if t > T_END:                                       # dissolve into the end card
        m = e_inout(prog(t, T_END, 0.45))
        c = c * (1 - m) + end_card(t) * m
    return np.clip(c, 0, 1)


GRAIN = [(np.random.default_rng(s).normal(0, 1, (H // 2, W // 2)).astype(np.float32)) for s in range(4)]


def out8(c, f=0):
    g = cv2.resize(GRAIN[f % 4], (W, H))[..., None] * 0.016
    return (np.clip(c + g, 0, 1) * 255 + 0.5).astype(np.uint8)


if __name__ == '__main__':
    if sys.argv[1] == 'still':
        Image.fromarray(out8(frame(float(sys.argv[2])))).save(sys.argv[3])
        print('still', sys.argv[2])
    elif sys.argv[1] == 'times':
        print(f'DUR {DUR} NF {NF} turn {T_TURN:.2f} music_at {MUSIC_AT:.2f} end {T_END:.2f}')
        print([round(x, 2) for x in PH_TGT])
    else:
        f0, f1 = int(sys.argv[1]), min(int(sys.argv[2]), NF)
        os.makedirs(f'{S}/frames', exist_ok=True)
        for f in range(f0, f1):
            cv2.imwrite(f'{S}/frames/{f:05d}.png', cv2.cvtColor(out8(frame(f / FPS), f), cv2.COLOR_RGB2BGR))
        print('done', f0, f1, NF, flush=True)
