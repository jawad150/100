"""Hulk Marketing reel "The 1.7 Second Audition" - 1080x1920, 30 fps, ~30.6 s.
Animates the approved scene stills (scenes_audition.py): spotlight snaps on, three posts audition and get buzzed through a
trapdoor, the Hulk post gets the golden buzzer, then the offer and the lime end card. Cues come from the voiceover's word
timings (ElevenLabs "Jamie", eleven_v4). Usage: reel_audition.py <start_frame> <end_frame>  (or 'still t1 t2 ...')
-> workspace_audition/frames/f_00000.jpg"""
import os, sys, math, functools, importlib.util
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('sa', os.path.join(HERE, 'scenes_audition.py'))
SA = importlib.util.module_from_spec(_s)
_s.loader.exec_module(SA)
HC, RM, CT = SA.HC, SA.RM, SA.CT
text, paste, rrect, rot, hx, cput = SA.text, SA.paste, SA.rrect, SA.rot, SA.hx, SA.cput
clamp, e_out, e_in, e_inout, e_back, prog = RM.clamp, RM.e_out, RM.e_in, RM.e_inout, RM.e_back, RM.prog
W, H, FPS = 1080, 1920, 30
INK, INK2, LIME, GREEN, WHITE, RED, GOLD, SLATE = SA.INK, SA.INK2, SA.LIME, SA.GREEN, SA.WHITE, SA.RED, SA.GOLD, SA.SLATE
WARM = hx('#FFF6DA')
PX, PY = SA.PX, SA.PY
WS = f'{ROOT}/workspace_audition'
FR = f'{WS}/frames'
os.makedirs(FR, exist_ok=True)

LEAD = 0.5                       # voice starts here
V = lambda s: LEAD + s           # voice-file time -> reel time (ElevenLabs word timings)
T_ONE = V(3.60)
T_BLUR, T_NO1 = V(6.29), V(7.76)
T_SAME, T_NO2 = V(9.12), V(11.36)
T_THIRTY, T_DEF, T_NO3 = V(12.80), V(15.28), V(15.92)
T_STOP, T_SCROLL, T_KEPT, T_WATCH, T_GOT, T_ENQ = V(17.20), V(17.68), V(18.80), V(19.36), V(20.24), V(20.56)
T_THATS, T_HULK = V(21.92), V(23.20)
T_WANT, T_DM, T_AUD = V(24.87), V(26.24), V(26.96)
DUR = V(27.76) + 2.35
NF = int(round(DUR * FPS))

# contestants: kind, enter time (None = already on stage), question time, buzz time, exit time
CONT = [('blur', None, T_BLUR, T_NO1, T_NO1 + 0.75, 'Blurry photo?'),
        ('template', T_NO1 + 0.95, T_SAME, T_NO2, T_NO2 + 0.6, 'Same template as everyone?'),
        ('tags', T_NO2 + 0.85, T_THIRTY, T_NO3, T_NO3 + 0.55, '30 hashtags, nothing to say?')]
T_SWITCH = T_BLUR - 0.45          # hook phone's screen lights up with contestant 1
T_HULK_IN = T_STOP - 0.45
T_GOLD = T_ENQ + 0.12
T_S6 = T_THATS - 0.12             # crossfade to the offer
T_S7 = T_WANT - 0.3               # lime wipe


# ------------------------------------------------------------------ cached pieces
@functools.lru_cache(None)
def phone_spr(kind):
    return SA.phone(kind)


@functools.lru_cache(None)
def phone_shadow(kind):
    p = phone_spr(kind)
    m = np.pad(p[..., 3], 80)
    m = cv2.GaussianBlur(m, (0, 0), 40) * 0.7
    return np.dstack([np.zeros(m.shape + (3,), np.float32), m])


@functools.lru_cache(None)
def flash_screen():
    return rrect(SA.PW - 40, SA.PH - 40, 56, WHITE)


VIG = (1 - 0.55 * np.clip(((SA.XX - 540) / 760) ** 2 + ((SA.YY - 960) / 1150) ** 2, 0, 1))[..., None].astype(np.float32)


def T(s, w, size, col, track=0.0):
    return text(s, w, size, tuple(float(v) for v in col), track)


def pop(c, spr, x, y, t, t0, d=0.38, k=1.9, a=1.0, rot_deg=0.0, from_s=0.55):
    p = prog(t, t0, d)
    if p <= 0:
        return
    s = from_s + (1 - from_s) * e_back(p, k)
    sp = CT.scale_spr(spr, max(0.05, s))
    if rot_deg:
        sp = rot(sp, rot_deg)
    cput(c, sp, x, y, a * clamp(p * 3))


def txt_shadow(spr, blur=14, op=0.6):
    m = np.pad(spr[..., 3], blur * 2)
    m = cv2.GaussianBlur(m, (0, 0), blur) * op
    return np.dstack([np.zeros(m.shape + (3,), np.float32), m])


def with_shadow(s, w, size, col, track=0.0, blur=14, op=0.6, dy=6):
    return _with_shadow(s, w, size, tuple(float(v) for v in col), track, blur, op, dy)


@functools.lru_cache(None)
def _with_shadow(s, w, size, col, track, blur, op, dy):
    t = T(s, w, size, col, track)
    sh = txt_shadow(t, blur, op)
    out = np.zeros(sh.shape, np.float32)
    paste(out, sh, 0, dy)
    paste(out, t, blur * 2, blur * 2)
    return out


# ------------------------------------------------------------------ light, desk, timer
def light(t):
    """spotlight colour, strength, width"""
    if t < 0.32:                                       # snaps on with a flicker
        k = [0, 0, 0.0, 0.9, 0.2, 1.0, 1.3, 1.15, 1.15, 1.15][min(9, int(t / 0.032))]
        return WARM, k, 0.2
    if t < T_NO1:
        return WARM, 1.15, 0.2
    col, k, wd = WARM, 1.05, 0.2
    for kind, tin, tq, tb, tout, q in CONT:
        nxt = tout + 0.2
        if tb <= t < nxt + 0.4:
            p = clamp((t - tb) / 0.08) * (1 - clamp((t - nxt) / 0.4))
            col = WARM * (1 - p) + (hx('#FF6B6B') * 0.9 + 0.1) * p
    if T_DEF - 0.05 < t < T_NO3:                       # the judges' lights flicker
        k *= [1, 0.35, 1, 0.8, 0.25, 1, 0.6, 1][int(t * 24) % 8]
    if T_NO3 + 0.6 <= t < T_STOP:                      # hush before the last contestant
        k = 1.05 - 0.8 * e_out(prog(t, T_NO3 + 0.6, 0.35))
    if t >= T_STOP:
        p = e_out(prog(t, T_STOP, 0.25))
        col = WARM * (1 - p) + (LIME * 0.8 + 0.2) * p
        k = 0.25 + 1.1 * p
        wd = 0.2 + 0.04 * p
    return col, k, wd


@functools.lru_cache(None)
def spot(width):
    return SA.spot_mask(round(width, 3))


def stage(t):
    col, k, wd = light(t)
    c = SA.stage_base().copy()
    if k > 0:
        c += spot(round(wd * 50) / 50)[..., None] * col[None, None] * k
    return c


@functools.lru_cache(None)
def buzzer_spr(state):
    return SA.buzzer(state)


def desk(c, t):
    top = 1600
    c[top:] = INK2
    g = np.clip(1 - (SA.YY[top:] - top) / 320, 0, 1)[..., None]
    c[top:] += 0.04 * g
    cv2.line(c, (0, top), (W, top), tuple(float(v) for v in GREEN), 5, cv2.LINE_AA)
    cput(c, T('THE JUDGES', 'pbo', 24, SLATE, 0.3), 540, top + 40)
    for i in range(3):
        x = 230 + i * 310
        st, lit_t = 'off', None
        for kind, tin, tq, tb, tout, q in CONT:
            on = tb + i * 0.07
            nxt = tout + 0.2
            if on <= t < nxt:
                st, lit_t = 'x', on
        if t >= T_STOP:
            on = [T_SCROLL, T_WATCH, T_GOT][i] + 0.25
            if t >= on:
                st, lit_t = 'ok', on
        if st != 'off':
            p = prog(t, lit_t, 0.18)
            col = RED if st == 'x' else LIME
            fl = 1.0
            if st == 'x' and T_NO3 <= t < T_NO3 + 0.6 and i == 1:
                fl = [1, 0.2, 1, 0.4, 1, 1][int(t * 20) % 6]
            m = np.exp(-(((SA.XX[1590:] - x) / 170) ** 2 + ((SA.YY[1590:] - 1760) / 150) ** 2))
            c[1590:] += m[..., None] * col * 0.55 * p * fl
            press = 1 - 0.08 * math.sin(math.pi * clamp(p * 1.4))
            sp = buzzer_spr(st)
            sp = CT.scale_spr(sp, press)
            cput(c, buzzer_spr('off'), x, 1760, 1 - p)
            cput(c, sp, x, 1760 + (1 - press) * 60, p)
        else:
            cput(c, buzzer_spr('off'), x, 1760)


def timer(c, t):
    if t < 0.9:
        return
    a = clamp((t - 0.9) / 0.25)
    x, y = 925, 600
    if t < T_BLUR:
        pulse = 1 + 0.12 * math.sin(math.pi * prog(t, T_ONE, 0.5))
        frac, lab, col, sub = 1.0, '1.7', LIME, 'SECONDS'
    elif t < T_STOP - 0.5:
        frac, lab, col, sub, pulse = 1.0, '1.7', LIME, 'SECONDS', 1.0
        for kind, tin, tq, tb, tout, q in CONT:
            if t >= tq - 0.1:
                f = 1 - clamp((t - tq) / (tb - tq))
                frac, lab = f, f'{1.7 * f:.1f}'
                col = LIME if f > 0.45 else (GOLD if f > 0.2 else RED)
                sub = 'SECONDS'
                if t >= tb:
                    frac, lab, col, sub = 0.0, '0.0', RED, 'SCROLLED'
                if tout + 0.2 <= t:
                    frac, lab, col, sub = 1.0, '1.7', LIME, 'SECONDS'
        pulse = 1.0
    else:
        e = float(np.interp(t, [T_STOP, T_SCROLL + 0.5, T_GOLD, T_GOLD + 1.2], [0, 1.7, 8.0, 8.4]))
        frac, col = min(1.0, e / 1.7), LIME
        lab = f'{e:.1f}s'
        sub = 'SECONDS' if e < 1.7 else 'WATCHING'
        pulse = 1 + 0.15 * math.sin(math.pi * prog(t, T_SCROLL + 0.5, 0.4))
    tmp = np.zeros((260, 260, 3), np.float32)
    lay = np.dstack([tmp, np.zeros((260, 260), np.float32)])
    SA.timer(lay, 130, 130, frac, lab, col, sub)
    if pulse != 1.0:
        lay = CT.scale_spr(lay, pulse)
    cput(c, lay, x, y, a)


# ------------------------------------------------------------------ phone choreography
def phones(t):
    """[(kind, x, y, deg, flash)]"""
    out = []
    if t < T_SWITCH:
        out.append((None, PX, PY, 0.0, 0.0))
    for i, (kind, tin, tq, tb, tout, q) in enumerate(CONT):
        start = T_SWITCH if tin is None else tin
        if t < start or t > tout + 0.7:
            continue
        x, y, d, fl = PX, PY, 0.0, 0.0
        if tin is None:
            fl = max(0.0, 1 - (t - T_SWITCH) / 0.3)
        else:
            p = prog(t, tin, 0.5)
            x = PX + (1 - e_back(p, 1.4)) * 900
            d = (1 - e_out(p)) * -10
        if t >= tb:                                   # recoil on the buzz
            d += 3 * math.sin(min(1, (t - tb) / 0.4) * math.pi * 3) * (1 - clamp((t - tb) / 0.5))
        if t >= tout:                                 # trapdoor
            p = (t - tout) / 0.6
            y += 1700 * p * p
            d += 25 * p * (1 if i % 2 == 0 else -1)
        out.append((kind, x, y, d, fl))
    if t >= T_HULK_IN:
        p = prog(t, T_HULK_IN, 0.55)
        y = PY + (1 - e_back(p, 1.2)) * 1300
        s = 1.0
        if t >= T_GOLD:
            s = 1 + 0.05 * math.sin(math.pi * prog(t, T_GOLD, 0.35))
        out.append(('hulk', PX, y, 0.0, 0.0, s))
    return out


def draw_phone(c, kind, x, y, d, fl, s=1.0):
    p = phone_spr(kind)
    if fl > 0:
        p = p.copy()
        paste(p, flash_screen(), 20, 20, fl)
    sh = phone_shadow(kind)
    if s != 1.0:
        p, sh = CT.scale_spr(p, s), CT.scale_spr(sh, s)
    if d:
        p = rot(p, d)
    cput(c, sh, x + 10, y + 40)
    cput(c, p, x, y)


# ------------------------------------------------------------------ overlays
def stamp_x(c, t, tb):
    p = prog(t, tb, 0.14)
    if p <= 0:
        return
    m = np.zeros((H, W), np.float32)
    for k, (a, b) in enumerate([((-200, -290), (200, 290)), ((200, -290), (-200, 290))]):
        q = clamp(p * 2 - k)
        if q <= 0:
            continue
        x0, y0 = PX + a[0], PY + a[1]
        x1, y1 = x0 + (b[0] - a[0]) * q, y0 + (b[1] - a[1]) * q
        cv2.line(m, (int(x0), int(y0)), (int(x1), int(y1)), 1, 40, cv2.LINE_AA)
    al = 0.55
    c[:] = c * (1 - m[..., None] * al) + RED[None, None] * m[..., None] * al


@functools.lru_cache(None)
def bzzz_spr():
    t = T('BZZZ', 'pb', 170, RED, 0.04)
    o = cv2.dilate(t, np.ones((13, 13), np.uint8))
    o[..., :3] = WHITE
    out = o.copy()
    paste(out, t, 0, 0)
    return rot(out, 7)


def shake(t):
    dx = dy = 0.0
    for kind, tin, tq, tb, tout, q in CONT:
        if tb <= t < tb + 0.35:
            a = 16 * (1 - (t - tb) / 0.35)
            dx += a * math.sin(t * 95)
            dy += a * math.cos(t * 77)
    if T_GOLD <= t < T_GOLD + 0.5:
        a = 24 * (1 - (t - T_GOLD) / 0.5)
        dx += a * math.sin(t * 90)
        dy += a * math.cos(t * 71)
    return int(dx), int(dy)


def apply_shift(c, dx, dy):
    if dx or dy:
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        c[:] = cv2.warpAffine(c, M, (W, H), borderMode=cv2.BORDER_REPLICATE)


# confetti: cannons from both stage wings plus a shower from the top, fired by the golden buzzer
def make_confetti(seed, n, t0, mode):
    rng = np.random.default_rng(seed)
    P = []
    for i in range(n):
        if mode == 'cannon':
            side = -1 if i % 2 else 1
            x0, y0 = (540 - side * 560), 1520 + rng.uniform(-40, 40)
            ang = math.radians(rng.uniform(58, 82))
            sp = rng.uniform(1500, 2600)
            vx, vy = side * math.cos(ang) * sp, -math.sin(ang) * sp
            delay = rng.uniform(0, 0.12)
        else:
            x0, y0 = rng.uniform(-40, W + 40), rng.uniform(-500, -40)
            vx, vy = rng.uniform(-60, 60), rng.uniform(150, 420)
            delay = rng.uniform(0, 1.2)
        P.append(dict(x0=x0, y0=y0, vx=vx, vy=vy, t0=t0 + delay, w=rng.uniform(12, 24), h=rng.uniform(22, 40),
                      a0=rng.uniform(0, 6.3), spin=rng.uniform(-9, 9), flip=rng.uniform(4, 11), ph=rng.uniform(0, 6.3),
                      sway=rng.uniform(20, 60), ci=int(rng.integers(4))))
    return P


CONF = make_confetti(3, 140, T_GOLD, 'cannon') + make_confetti(4, 170, T_GOLD + 0.1, 'shower')
CONF7 = make_confetti(8, 90, T_S7 + 0.3, 'shower')
PAL = [LIME, GREEN, WHITE, GOLD]
PAL7 = [INK, GREEN, WHITE, hx('#2E7D12')]


def draw_confetti(c, t, parts, pal, y_max=H):
    for q in parts:
        dt = t - q['t0']
        if dt <= 0:
            continue
        drag = 2.2
        k = (1 - math.exp(-drag * dt)) / drag
        x = q['x0'] + q['vx'] * k + q['sway'] * math.sin(q['ph'] + dt * 3)
        vterm = 260
        y = q['y0'] + q['vy'] * k + vterm * (dt - k) + (300 * k * k if q['vy'] < 0 else 0)
        if y > y_max + 40 or y < -80 or x < -60 or x > W + 60:
            continue
        a = q['a0'] + q['spin'] * dt
        fw = q['w'] * abs(math.cos(q['ph'] + q['flip'] * dt)) + 2
        hh = q['h'] / 2
        ca, sa = math.cos(a), math.sin(a)
        pts = np.array([[x + ca * dx - sa * dy, y + sa * dx + ca * dy]
                        for dx, dy in ((-fw / 2, -hh), (fw / 2, -hh), (fw / 2, hh), (-fw / 2, hh))], np.int32)
        shade = 0.75 + 0.25 * abs(math.cos(q['ph'] + q['flip'] * dt))
        cv2.fillPoly(c, [pts], tuple(float(v) * shade for v in pal[q['ci']]), cv2.LINE_AA)


# ------------------------------------------------------------------ scenes
def hook_text(c, t):
    if t >= T_SWITCH + 0.2:
        return
    a = 1 - clamp((t - T_SWITCH) / 0.2)
    l1 = with_shadow('Your post has', 'px', 58, WHITE)
    l2 = with_shadow('1.7 seconds', 'pb', 120, LIME)
    l3 = with_shadow('to pass this audition.', 'px', 58, WHITE)
    pop(c, l1, 540, 135, t, 0.25, a=a)
    pop(c, l2, 540, 245, t, 0.5, d=0.45, k=2.4, a=a, from_s=1.6)
    pop(c, l3, 540, 355, t, 0.8, a=a)
    if t > T_ONE:                                     # "1.7" lights up as he says it
        g = math.sin(math.pi * prog(t, T_ONE, 0.9))
        if g > 0:
            cput(c, CT.scale_spr(l2, 1 + 0.06 * g), 540, 245, a)
    src = T('Average time on a mobile feed post (Meta research)', 'pm', 22, SLATE)
    cput(c, src, 540, 1560, a * clamp((t - 1.2) / 0.4))


def contestant_text(c, t):
    for n, (kind, tin, tq, tb, tout, q) in enumerate(CONT, 1):
        start = tq - 0.35
        end = tout + 0.15
        if not (start <= t < end + 0.25):
            continue
        a = 1 - clamp((t - end) / 0.25)
        tag = HC.pill(f'CONTESTANT {n}', WHITE, hx('#2A2F35'), 26, 'pbo', 26, 12, 0.16)
        pop(c, tag, 540, 112, t, start, a=a)
        pop(c, with_shadow(q, 'px', 60, WHITE), 540, 215, t, tq, a=a)
        if t >= tb:
            no = with_shadow('NO.' if n < 3 else 'DEFINITELY NO.', 'pb', 92, RED, 0.02)
            pop(c, no, 540, 335, t, tb, d=0.3, k=2.6, a=a, from_s=1.8, rot_deg=-3)


def contestant_fx(c, t):
    for kind, tin, tq, tb, tout, q in CONT:
        if tb <= t < tout + 0.05:
            stamp_x(c, t, tb)
            p = prog(t, tb + 0.05, 0.28)
            a = 1 - clamp((t - tout + 0.1) / 0.15)
            s = 1.7 - 0.7 * e_out(p)
            sp = CT.scale_spr(bzzz_spr(), s)
            cput(c, sp, 540, 1505, clamp(p * 4) * a)


@functools.lru_cache(None)
def reaction(tx, e):
    tt = T(tx, 'psb', 26, INK)
    ic = SA.emoji(e, 40)
    b = rrect(tt.shape[1] + ic.shape[1] + 60, 72, 36, WHITE)
    paste(b, ic, 20, 36 - ic.shape[0] / 2)
    paste(b, tt, 32 + ic.shape[1], 36 - tt.shape[0] / 2)
    sh = txt_shadow(b, 14, 0.5)
    out = np.zeros(sh.shape, np.float32)
    paste(out, sh, 0, 8)
    paste(out, b, 28, 28)
    return out


@functools.lru_cache(None)
def heart_badge():
    hb = rrect(150, 72, 36, RED)
    paste(hb, SA.heart(36, WHITE, True), 22, 18)
    paste(hb, T('+1k', 'pb', 28, WHITE), 66, 18)
    return hb


@functools.lru_cache(None)
def gold_banner():
    t = T('GOLDEN BUZZER', 'pb', 96, INK, 0.02)
    b = rrect(t.shape[1] + 80, t.shape[0] + 40, (t.shape[0] + 40) // 2, GOLD)
    paste(b, t, 40, 20)
    sh = txt_shadow(b, 20, 0.6)
    out = np.zeros(sh.shape, np.float32)
    paste(out, sh, 0, 10)
    paste(out, b, 40, 40)
    return out


def hulk_fx_back(c, t):
    if t < T_GOLD:
        return
    p = e_out(prog(t, T_GOLD, 0.5))
    burst = np.exp(-(((SA.XX - PX) / 520) ** 2 + ((SA.YY - PY) / 620) ** 2))
    c += burst[..., None] * GOLD * 0.35 * p
    ang = np.arctan2(SA.YY - PY, SA.XX - PX) + (t - T_GOLD) * 0.25
    rays = ((np.cos(ang * 18) > 0.7) * np.exp(-np.hypot(SA.XX - PX, SA.YY - PY) / 700)).astype(np.float32)
    c += rays[..., None] * LIME * 0.22 * p


def hulk_text(c, t):
    if t < T_HULK_IN:
        return
    if t < T_GOLD + 0.1:
        a = 1 - clamp((t - T_GOLD) / 0.1)
        tag = HC.pill('CONTESTANT 4', INK, LIME, 26, 'pbo', 26, 12, 0.16)
        pop(c, tag, 540, 112, t, T_HULK_IN + 0.2, a=a)
        pop(c, with_shadow('Made by Hulk.', 'px', 60, WHITE), 540, 215, t, T_HULK_IN + 0.35, a=a)
    for (x, y, tx, e, t0) in [(165, 700, 'need these', '😍', T_WATCH + 0.1), (915, 960, 'ordering now', '🙌', T_GOT),
                              (160, 1330, 'see you at 7', '🥐', T_ENQ + 0.25)]:
        pop(c, reaction(tx, e), x, y, t, t0, d=0.35)
    pop(c, heart_badge(), 890, 1250, t, T_KEPT, d=0.35)
    # the line builds with the voice
    words = [('Stopped the scroll.', T_STOP), ('Kept them watching.', T_KEPT), ('Got the enquiry.', T_GOT)]
    shown = [w for w, t0 in words if t >= t0]
    if shown:
        s = ' '.join(shown)
        tt = T(s, 'psb', 28, WHITE)
        full = T(' '.join(w for w, _ in words), 'psb', 28, WHITE)
        bw = tt.shape[1] + 56
        cput(c, rrect(bw, tt.shape[0] + 26, (tt.shape[0] + 26) // 2, INK), 540, 1530, 0.85)
        cput(c, tt, 540, 1530)
    if t >= T_GOLD:
        p = prog(t, T_GOLD, 0.4)
        s = 2.2 - 1.2 * e_back(p, 1.6)
        b = rot(CT.scale_spr(gold_banner(), max(0.1, s)), -4)
        cput(c, b, 540, 210, clamp(p * 5))


def scene_stage(t):
    c = stage(t)
    if t >= T_STOP:
        hulk_fx_back(c, t)
        draw_confetti(c, t, CONF[:140], PAL)            # cannons behind the phone
    for ph in phones(t):
        draw_phone(c, *ph)
    contestant_fx(c, t)
    if t >= T_STOP:
        draw_confetti(c, t, CONF[140:], PAL, 1580)      # shower in front
    hook_text(c, t)
    contestant_text(c, t)
    hulk_text(c, t)
    timer(c, t)
    desk(c, t)
    if T_GOLD <= t < T_GOLD + 0.4:
        c += (0.55 * (1 - (t - T_GOLD) / 0.4)) * WHITE
    dx, dy = shake(t)
    apply_shift(c, dx, dy)
    return c


@functools.lru_cache(None)
def s6_base():
    c = SA.stage(col=LIME * 0.7 + 0.3, k=0.9, width=0.26)
    c *= 0.55
    return c


def scene_offer(t):
    c = s6_base().copy()
    draw_confetti(c, t, CONF[140:], [v * 0.6 for v in PAL], 1580)
    y = 470
    for i, (ln, col) in enumerate([('We make posts', WHITE), ('that pass', WHITE), ('the audition.', LIME)]):
        sp = with_shadow(ln, 'pb', 92, col, 0.0, 14, 0.6, 6)
        pop(c, sp, 540, y + sp.shape[0] / 2 - 28, t, T_THATS + [0.0, 0.35, 0.7][i])
        y += sp.shape[0] - 56 + 6
    yy = y + 80
    for i, (tx, ic) in enumerate([('Scroll-stopping hooks', 'star'), ('Reels', 'arrow'), ('Ads that convert', 'diag')]):
        p = HC.pill(tx, INK, LIME, 40, 'pbo', 36, 20, 0.02, 'tick')
        pop(c, p, 540, yy, t, T_HULK + 0.1 + i * 0.28, d=0.32)
        yy += p.shape[0] + 26
    pop(c, HC.logo_pill(300), 540, 170, t, T_HULK - 0.1)
    desk(c, max(t, T_GOT + 1))
    return c


@functools.lru_cache(None)
def s7_base():
    c = np.ones((H, W, 3), np.float32) * LIME
    g = np.exp(-(((SA.XX - 540) / 700) ** 2 + ((SA.YY - 700) / 900) ** 2))
    return (c * (0.9 + 0.12 * g[..., None])).astype(np.float32)


@functools.lru_cache(None)
def dm_button():
    t = T('DM us “AUDITION”', 'pb', 58, LIME, 0.02)
    b = rrect(t.shape[1] + 120, 140, 70, INK)
    paste(b, t, 60, 70 - t.shape[0] / 2)
    sh = txt_shadow(b, 22, 0.35)
    out = np.zeros(sh.shape, np.float32)
    paste(out, sh, 0, 14)
    paste(out, b, 44, 44)
    return out


def scene_end(t):
    c = s7_base().copy()
    draw_confetti(c, t, CONF7, PAL7)
    pop(c, HC.logo_pill(420), 540, 420, t, T_WANT - 0.15)
    y = 640
    for i, ln in enumerate(['Want yours to', 'make it through?']):
        sp = T(ln, 'pb', 96, INK)
        pop(c, sp, 540, y, t, T_WANT + i * 0.38)
        y += sp.shape[0] + 4
    b = dm_button()
    s = 1 + 0.04 * math.sin(math.pi * prog(t, T_AUD, 0.4))
    pop(c, CT.scale_spr(b, s), 540, y + 140, t, T_DM - 0.05, d=0.42, k=2.2)
    pop(c, T('hulkmarketing.co.uk', 'pbo', 44, INK), 540, y + 300, t, T_AUD + 0.35)
    p = prog(t, T_AUD + 0.1, 0.3)                        # the buzzer gets pressed on "audition"
    press = 1 - 0.1 * math.sin(math.pi * p)
    bz = CT.scale_spr(buzzer_spr_big(), press)
    pop(c, bz, 540, 1600 + (1 - press) * 80, t, T_S7 + 0.2)
    if p > 0:
        r = 140 + 400 * e_out(p)
        m = np.zeros((H, W), np.float32)
        cv2.circle(m, (540, 1600), int(r), 1, 6, cv2.LINE_AA)
        c[:] = c * (1 - m[..., None] * (1 - p)) + INK * m[..., None] * (1 - p)
    return c


@functools.lru_cache(None)
def buzzer_spr_big():
    return SA.buzzer('ok', 110)


def frame(t):
    if t < T_S6:
        c = scene_stage(t)
    elif t < T_S6 + 0.3:
        p = e_inout((t - T_S6) / 0.3)
        c = scene_stage(t) * (1 - p) + scene_offer(t) * p
    else:
        c = scene_offer(t)
    if t >= T_S7:                                       # lime circle wipe from the judges' desk
        p = e_inout(prog(t, T_S7, 0.45))
        e = scene_end(t)
        if p >= 1:
            c = e
        else:
            m = np.zeros((H, W), np.float32)
            cv2.circle(m, (540, 1760), int(2300 * p), 1, -1, cv2.LINE_AA)
            c = c * (1 - m[..., None]) + e * m[..., None]
        c = c.astype(np.float32)
        c *= 1 - 0.18 * (1 - VIG) * 0.5
        c += np.random.default_rng(int(t * FPS)).normal(0, 0.015, (H, W))[..., None].astype(np.float32)
        return np.clip(c, 0, 1)
    c *= VIG
    c += np.random.default_rng(int(t * FPS)).normal(0, 0.025, (H, W))[..., None].astype(np.float32)
    if t < 0.12:
        c *= t / 0.12
    return np.clip(c, 0, 1)


if __name__ == '__main__':
    if sys.argv[1] == 'still':
        for a in sys.argv[2:]:
            t = float(a)
            Image.fromarray(SA.to8(frame(t))).save(f'{FR}/../still_{t:.2f}.jpg', quality=90)
        sys.exit()
    a, b = int(sys.argv[1]), min(NF, int(sys.argv[2]))
    for i in range(a, b):
        cv2.imwrite(f'{FR}/f_{i:05d}.jpg', cv2.cvtColor(SA.to8(frame(i / FPS)), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])
    print('done', a, b)
