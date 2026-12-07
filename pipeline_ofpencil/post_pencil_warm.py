"""Organic Fostering static post "Measured in Pencil" v6 (reference style) - 1080x1350 (4:5).
Built to the client's references: one warm cinematic photoreal hero scene, a big bold two-tone headline, hand drawn
doodles, and a dark torn-paper footer band with a highlight line, a magenta CTA pill, a contact row with icons and
brand blobs and leaves in the corners.
Scene: ElevenLabs Seedream 5 Lite, workspace_pencil/img/warmhome.png (a warm family home at golden hour, a white door
frame on the left and a clean wall). Built in code on top: real graphite height marks on the wall beside the frame,
each time written small above its mark and the milestone written beside it, blended into the paint.
Allowance kept small. No exclamation marks, no em dashes. -> reel/organic_fostering/measured_in_pencil/"""
import os, sys, importlib.util
import numpy as np
import cv2
from PIL import Image, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('p2', os.path.join(HERE, 'post_pencil_v2.py'))
P2 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P2)
R, CT = P2.R, P2.CT
text, paste, rrect, hx = CT.text, CT.paste, CT.rrect, CT.hx
_s = importlib.util.spec_from_file_location('hc', os.path.join(HERE, '..', 'pipeline_hulkcarousel', 'carousel_hulk.py'))
HC = importlib.util.module_from_spec(_s)
_s.loader.exec_module(HC)
PLUM, MAG, ORANGE, GREEN, PEACH, BLUSH, WHITE = P2.PLUM, P2.MAG, P2.ORANGE, P2.GREEN, P2.PEACH, P2.BLUSH, P2.WHITE
W, H, OUT, WS = P2.W, P2.H, P2.OUT, P2.WS
DARK = hx('#26141F')
PINK = MAG * 0.42 + WHITE * 0.58

MARKS = [('Day 1', 'A shy hello'), ('Week 2', 'Slept through the night'), ('Month 1', 'First school trip'),
         ('Month 3', 'Earned a swimming badge'), ('Month 5', 'Made a best friend'), ('Month 8', 'Helped cook Sunday dinner'),
         ('1 year', 'Still growing, still proud')]
CFG = dict(src_y0=50, frame_x1=316, chart_top=520, chart_bot=930, band_y=992)


def photo(y0):
    im = Image.open(f'{WS}/img/warmhome.png').convert('RGB')
    iw, ih = im.size
    im = im.resize((W, int(round(ih * W / iw))), Image.LANCZOS)
    a = np.asarray(im, np.float32)[y0:y0 + H] / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    top = 0.5 + 0.5 * np.clip((yy - 40) / 470, 0, 1) ** 1.4           # deeper shadow behind the headline
    v = 1 - 0.18 * np.clip(((xx - 600) / 760) ** 2 + ((yy - 760) / 900) ** 2, 0, 1)
    a = a * (top * v)[..., None]
    a = a * np.array([1.03, 0.99, 0.96], np.float32)
    return np.clip(a, 0, 1)


def soft_shadow(t, blur=12, op=0.55):
    m = np.pad(t[..., 3], blur * 2)
    m = cv2.GaussianBlur(m, (0, 0), blur) * op
    return np.dstack([np.zeros(m.shape + (3,), np.float32), m])


def put(c, t, x, y, sh=(12, 0.6, 5)):
    if sh:
        s = soft_shadow(t, sh[0], sh[1])
        paste(c, s, x - (s.shape[1] - t.shape[1]) / 2, y - (s.shape[0] - t.shape[0]) / 2 + sh[2])
    paste(c, t, x, y)


def trim(t):
    ys, xs = np.where(t[..., 3] > 0.02)
    return t[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def sprite(w, h):
    return np.zeros((h, w, 4), np.float32)


def rot(t, deg):
    h, w = t.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1.0)
    cs, sn = abs(M[0, 0]), abs(M[0, 1])
    nw, nh = int(w * cs + h * sn) + 4, int(w * sn + h * cs) + 4
    M[0, 2] += nw / 2 - w / 2
    M[1, 2] += nh / 2 - h / 2
    return cv2.warpAffine(t, M, (nw, nh), flags=cv2.INTER_CUBIC)


def strokes(c, x, y, ang0, col, n=3, ln=46, th=9, spread=32):
    """Little hand drawn emphasis dashes radiating from a point."""
    a = np.zeros((H, W), np.float32)
    for k in range(n):
        ang = np.radians(ang0 + (k - (n - 1) / 2) * spread)
        r0 = 20 + 4 * (k % 2)
        p0 = (x + r0 * np.cos(ang), y - r0 * np.sin(ang))
        p1 = (x + (r0 + ln) * np.cos(ang), y - (r0 + ln) * np.sin(ang))
        cv2.line(a, (int(p0[0] * 4), int(p0[1] * 4)), (int(p1[0] * 4), int(p1[1] * 4)), 1, th, cv2.LINE_AA, shift=2)
    a = cv2.GaussianBlur(a, (0, 0), 0.6)[..., None]
    c[:] = c * (1 - a) + col * a


def swipe(w, h, col, seed=0):
    """A brush marker highlight with ragged ends and dry streaks."""
    rng = np.random.default_rng(seed)
    m = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    l = 10 + 8 * np.sin(yy / h * 9 + rng.uniform(0, 6)) + rng.normal(0, 2, (h, 1))
    r = w - 14 - 12 * np.sin(yy / h * 7 + rng.uniform(0, 6)) + rng.normal(0, 3, (h, 1))
    m[(xx > l) & (xx < r) & (yy > 4) & (yy < h - 4)] = 1
    streak = 1 - 0.22 * (cv2.GaussianBlur(rng.random((h, 1)).astype(np.float32), (0, 0), 1.2) > 0.62)
    m = cv2.GaussianBlur(m * streak, (0, 0), 1.0)
    return np.dstack([np.ones((h, w, 3), np.float32) * col, m * 0.95])


def blob(c, cx, cy, r, col, light=0.18):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    a = np.clip(r - d + 1, 0, 1)[..., None]
    g = np.clip(1 - np.sqrt((xx - cx + r * 0.35) ** 2 + (yy - cy + r * 0.35) ** 2) / (r * 1.6), 0, 1)[..., None]
    fill = col * (1 - light) + (col * 0.6 + WHITE * 0.4) * light * 2 * g + col * light * (1 - 2 * g * 0) * 0
    c[:] = c * (1 - a) + np.clip(fill, 0, 1) * a


def leaf(c, cx, cy, ln, wd, ang, col):
    t = np.linspace(0, 1, 40)
    up = np.stack([t * ln, np.sin(np.pi * t) ** 0.9 * wd / 2], 1)
    dn = np.stack([t[::-1] * ln, -np.sin(np.pi * t[::-1]) ** 0.9 * wd / 2], 1)
    pts = np.concatenate([up, dn])
    th = np.radians(ang)
    Rm = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
    pts = pts @ Rm.T + [cx, cy]
    a = np.zeros((H, W), np.float32)
    cv2.fillPoly(a, [np.round(pts * 4).astype(np.int32)], 1, cv2.LINE_AA, shift=2)
    rib = np.zeros((H, W), np.float32)
    p0, p1 = np.array([cx, cy]), np.array([cx, cy]) + Rm @ [ln * 0.92, 0]
    cv2.line(rib, (int(p0[0] * 4), int(p0[1] * 4)), (int(p1[0] * 4), int(p1[1] * 4)), 1, 8, cv2.LINE_AA, shift=2)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    side = ((xx - cx) * -np.sin(th) + (yy - cy) * np.cos(th)) > 0
    fill = np.where(side[..., None], col * 0.82, col * 1.0)
    a = a[..., None]
    c[:] = c * (1 - a) + np.clip(fill, 0, 1) * a
    rib = (rib * a[..., 0])[..., None] * 0.5
    c[:] = c * (1 - rib) + (col * 0.55 + WHITE * 0.45) * rib


def torn_band(c, y0, col):
    rng = np.random.default_rng(7)
    xs = np.arange(0, W + 6, 6)
    edge = y0 + 6 * np.sin(xs / 140) + np.cumsum(rng.normal(0, 1.6, len(xs))) * 0.5
    edge = edge - (edge.mean() - y0) + rng.normal(0, 1.4, len(xs))
    m = np.zeros((H, W), np.float32)
    poly = np.concatenate([np.stack([xs, edge], 1), [[W, H], [0, H]]])
    cv2.fillPoly(m, [np.round(poly * 4).astype(np.int32)], 1, cv2.LINE_AA, shift=2)
    sh = cv2.GaussianBlur(np.roll(m, -6, 0), (0, 0), 10) * 0.55
    c[:] = c * (1 - sh[..., None])
    rim = np.clip(m - cv2.erode(m, np.ones((5, 5), np.uint8)), 0, 1)
    a = m[..., None]
    c[:] = c * (1 - a) + col * a
    c[:] += rim[..., None] * 0.05


def globe_icon(s, col):
    a = np.zeros((s * 4, s * 4), np.float32)
    k = 4 * s / 2
    r = 4 * s * 0.38
    th = int(s * 0.07 * 4) + 1
    cv2.circle(a, (int(k), int(k)), int(r), 1, th, cv2.LINE_AA)
    cv2.ellipse(a, (int(k), int(k)), (int(r * 0.45), int(r)), 0, 0, 360, 1, th, cv2.LINE_AA)
    cv2.line(a, (int(k - r), int(k)), (int(k + r), int(k)), 1, th, cv2.LINE_AA)
    for dy in (-0.5, 0.5):
        hw = r * np.sqrt(1 - dy * dy)
        cv2.line(a, (int(k - hw), int(k + dy * r)), (int(k + hw), int(k + dy * r)), 1, th, cv2.LINE_AA)
    a = cv2.resize(a, (s, s), interpolation=cv2.INTER_AREA)
    return np.dstack([np.ones((s, s, 3), np.float32) * col, a])


def icon_badge(kind, d=46):
    al = np.zeros((d, d), np.float32)
    cv2.circle(al, (d * 2, d * 2), d * 2 - 4, 1, -1, cv2.LINE_AA, shift=2)
    b = np.dstack([np.ones((d, d, 3), np.float32) * ORANGE, al])
    ic = HC.mask_icon('phone', int(d * 0.56), tuple(WHITE)) if kind == 'phone' else globe_icon(int(d * 0.66), WHITE)
    paste(b, ic, (d - ic.shape[1]) / 2, (d - ic.shape[0]) / 2)
    return b


def build():
    c = photo(CFG['src_y0']).copy()
    # ---------------- pencil chart on the wall beside the frame
    m = np.zeros((H, W), np.float32)
    ys = np.linspace(CFG['chart_bot'], CFG['chart_top'], len(MARKS))
    mx0 = CFG['frame_x1'] + 16
    mx1 = mx0 + 78
    rng = np.random.default_rng(5)
    fnt = ImageFont.truetype(P2.CAVEAT, 42)
    end = 0
    for i, (y, (when, what)) in enumerate(zip(ys, MARKS)):
        P2.stroke_line(m, mx0, mx1 + rng.uniform(-6, 6), y, i + 11, 4)
        P2.hand_mask(m, when, mx0 + 2, y - 16, 26, rng.uniform(-2, 2), i)
        P2.hand_mask(m, what, mx1 + 22, y - 7, 42, rng.uniform(-1.6, 1.2), i + 40)
        end = mx1 + 22 + fnt.getlength(what)
    # a small heart drawn beside the latest mark
    hx0, hy0, hs = end + 26, ys[-1] - 12, 15
    t = np.linspace(0, 2 * np.pi, 80)
    hxp = 16 * np.sin(t) ** 3
    hyp = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    pts = np.stack([hx0 + hxp * hs / 16, hy0 + hyp * hs / 16], 1)
    cv2.polylines(m, [np.round(pts * 4).astype(np.int32)], True, 0.9, 4, cv2.LINE_AA, shift=2)
    P2.pencil_blend(c, m, strength=0.95)
    P2.pencil_blend(c, m, strength=0.45, seed=2)
    # ---------------- logo
    paste(c, R.logo_white(196), 48, 40)
    # ---------------- headline, slightly tilted like the references
    l1 = trim(text('The best moments in fostering', 'n900', 50, tuple(WHITE)))
    l2 = trim(text('are measured', 'n900', 100, tuple(ORANGE)))
    l3 = trim(text('in pencil.', 'n900', 100, tuple(MAG * 0.8 + PINK * 0.2)))
    gw = max(l1.shape[1], l2.shape[1], l3.shape[1]) + 60
    g = sprite(gw, 330)
    paste(g, l1, 26, 20)
    y2 = 20 + l1.shape[0] + 16
    paste(g, l2, 20, y2)
    y3 = y2 + 106
    paste(g, l3, 22, y3)
    gr = rot(g, 3.0)
    gx, gy = 40, 110
    put(c, gr, gx, gy, (14, 0.7, 6))
    # emphasis dashes after "in pencil." (position of the line end after the tilt)
    th = np.radians(3.0)
    ex, ey = 22 + l3.shape[1] + 18 - gw / 2, y3 + 40 - 165
    rx = ex * np.cos(th) + ey * np.sin(th) + gr.shape[1] / 2 + gx
    ry = -ex * np.sin(th) + ey * np.cos(th) + gr.shape[0] / 2 + gy
    strokes(c, rx, ry, 10, ORANGE, 3, 34, 10, 38)
    # ---------------- footer band
    by = CFG['band_y']
    torn_band(c, by, DARK)
    # corner blobs + leaves (behind the text)
    blob(c, -10, H + 10, 150, ORANGE)
    blob(c, 92, H + 40, 96, MAG)
    leaf(c, 30, 1290, 150, 64, -38, GREEN)
    blob(c, W + 20, H - 40, 140, MAG)
    blob(c, W - 70, H + 30, 100, ORANGE)
    leaf(c, W - 20, 1300, 140, 60, -142, GREEN)
    # statement with a highlight swipe on the last word
    s1 = trim(text('Every child deserves a home that', 'n800', 34, tuple(WHITE)))
    s2 = trim(text('notices.', 'n900', 34, tuple(PLUM)))
    gap, padw = 11, 14
    tw = s1.shape[1] + gap + padw + s2.shape[1] + padw
    sx = (W - tw) / 2
    sy = by + 44
    sw = swipe(s2.shape[1] + 2 * padw, 50, PINK, 3)
    put(c, s1, sx, sy, (8, 0.5, 3))
    s2x = sx + s1.shape[1] + gap + padw
    s2y = sy + s1.shape[0] - s2.shape[0]
    paste(c, sw, s2x - padw, s2y + s2.shape[0] / 2 - 25 + 2)
    paste(c, s2, s2x, s2y)
    ul = np.zeros((H, W), np.float32)
    cv2.line(ul, (int(W / 2 - 180), int(sy + 62)), (int(W / 2 + 180), int(sy + 64)), 1, 3, cv2.LINE_AA)
    c[:] = c * (1 - ul[..., None] * 0.9) + GREEN * ul[..., None] * 0.9
    # CTA pill
    bt = text('Start your enquiry', 'n900', 34, tuple(WHITE))
    pw, ph = bt.shape[1] + 70, 72
    pill = rrect(pw, ph, ph // 2, MAG)
    paste(pill, bt, 35, ph / 2 - bt.shape[0] / 2)
    px, py = (W - pw) / 2, sy + 84
    put(c, pill, px, py, (14, 0.55, 6))
    strokes(c, px + pw + 14, py + 22, 25, GREEN, 3, 30, 9, 32)
    strokes(c, px - 14, py + 50, 205, GREEN, 3, 30, 9, 32)
    no = text('It carries no obligation', 'n700', 17, tuple(BLUSH))
    paste(c, no, (W - no.shape[1]) / 2, py + ph + 2)
    # contact row
    cy = py + ph + 36
    ph_ic, gl_ic = icon_badge('phone'), icon_badge('globe')
    t1 = trim(text('0161 241 1332', 'n800', 27, tuple(WHITE)))
    t2 = trim(text('organicfostering.co.uk', 'n800', 27, tuple(WHITE)))
    dot = np.zeros((10, 10, 4), np.float32)
    dot[..., :3] = GREEN
    da = np.zeros((40, 40), np.float32)
    cv2.circle(da, (20, 20), 16, 1, -1, cv2.LINE_AA)
    dot[..., 3] = cv2.resize(da, (10, 10), interpolation=cv2.INTER_AREA)
    row = [ph_ic, t1, dot, gl_ic, t2]
    gaps = [12, 22, 22, 12, 0]
    rw = sum(r.shape[1] for r in row) + sum(gaps)
    x = (W - rw) / 2
    for r_, gp in zip(row, gaps):
        paste(c, r_, x, cy + 23 - r_.shape[0] / 2)
        x += r_.shape[1] + gp
    # allowance, small
    al = text('Fostering allowance: £430.88 a week for each child in your care, to help meet their everyday needs (£22,405.76 a year*)',
              'n700', 14, tuple(BLUSH * 0.92 + WHITE * 0.08))
    paste(c, al, (W - al.shape[1]) / 2, cy + 50)
    fp = text('*Based on continuous placements for 52 weeks at the same allowance rate.', 'n700', 11,
              tuple(BLUSH * 0.7 + DARK * 0.3))
    paste(c, fp, (W - fp.shape[1]) / 2, cy + 72)
    return np.clip(c, 0, 1)


if __name__ == '__main__':
    for kv in sys.argv[1:]:
        k, v = kv.split('=')
        CFG[k] = int(v)
    out = (build() * 255 + 0.5).astype(np.uint8)
    Image.fromarray(out).save(f'{OUT}/measured_in_pencil.jpg', quality=95)
    Image.fromarray(out).save(f'{OUT}/measured_in_pencil.png')
    print('saved', CFG)
