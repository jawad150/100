"""Organic Fostering static post "Measured in Pencil" v2 - 1080x1350 (4:5), after client feedback:
- the main content (headline + height chart) leads; the plum footer is a slim signature, not a closing slide
- milestones rewritten as a clear timeline, read from the bottom up: Day 1 ... 1 year
- calmer, muted wall photo (ElevenLabs Seedream 5 Lite, workspace_pencil/img/wall.png) so the text is not lost
- the pencil marks are blended into the wall: multiplied graphite that skips on the plaster texture, softened to the
  photo's focus and lit by the wall's own light, so they read as written on the wall, not added on top
Allowance kept small. No exclamation marks, no em dashes. -> reel/organic_fostering/measured_in_pencil/"""
import os, sys, importlib.util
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
PLUM, MAG, ORANGE, GREEN, IVORY, BLUSH, PEACH, INK, WHITE = R.PLUM, R.MAG, R.ORANGE, R.GREEN, R.IVORY, R.BLUSH, R.PEACH, R.INK, R.WHITE
WS = f'{ROOT}/workspace_pencil'
OUT = f'{ROOT}/reel/organic_fostering/measured_in_pencil'
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
CAVEAT = f'{ROOT}/workspace_sol/fonts/Caveat-700.ttf'
TONE = np.array([0.36, 0.35, 0.40], np.float32)      # graphite, multiplied into the paint

# read bottom to top: a clear timeline
MARKS = ['Day 1: a shy hello', 'Week 2: slept all night', 'Month 1: first school trip', 'Month 3: swimming badge',
         'Month 5: made a best friend', 'Month 8: helped cook dinner', '1 year: still growing']

# layout (set from the photo)
CFG = dict(src_y0=192, frame_x=86, chart_top=440, chart_bot=1010, foot_y=1262, allow_bot=1126)


def photo(y0=None):
    im = Image.open(f'{WS}/img/wall.png').convert('RGB')
    iw, ih = im.size
    ch = int(iw * 5 / 4)
    if y0 is None:
        y0 = (ih - ch) // 2
    im = im.crop((0, y0, iw, y0 + ch)).resize((W, H), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    # calm grade: a touch darker and softer, warm, gentle vignette
    g = a.mean(2, keepdims=True)
    a = a * 0.88 + g * 0.12
    a = a * 0.93 + IVORY * 0.03
    a = a * np.array([1.025, 1.0, 0.97], np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.16 * np.clip(((xx - 600) / 820) ** 2 + ((yy - 640) / 900) ** 2, 0, 1)
    return np.clip(a * v[..., None], 0, 1)


def stroke_line(m, x0, x1, y, seed, th=3):
    rng = np.random.default_rng(seed)
    n = 14
    xs = np.linspace(x0, x1, n)
    ys = y + np.cumsum(rng.normal(0, 0.45, n)) + np.linspace(0, rng.uniform(-2, 2), n)
    for k in range(2):                                     # two passes, like a pencil drawn back over
        pts = np.stack([xs + rng.normal(0, 0.6, n), ys + k * 1.2 + rng.normal(0, 0.4, n)], 1)
        cv2.polylines(m, [np.round(pts * 4).astype(np.int32)], False, 0.85 if k == 0 else 0.55, th, cv2.LINE_AA, shift=2)


def hand_mask(m, s, x, y, size, rot, seed):
    f = ImageFont.truetype(CAVEAT, size)
    bb = f.getbbox(s)
    im = Image.new('L', (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), 0)
    ImageDraw.Draw(im).text((20 - bb[0], 20 - bb[1]), s, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255
    h, w = a.shape
    M = cv2.getRotationMatrix2D((20, h / 2), rot, 1.0)
    a = cv2.warpAffine(a, M, (w, h))
    x0, y0 = int(x - 20), int(y - h / 2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    m[Y0:Y1, X0:X1] = np.maximum(m[Y0:Y1, X0:X1], a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0])


def pencil_blend(c, m, strength=0.9, seed=1):
    """Graphite on matte paint: multiply, broken up by the plaster texture, softened, lit by the wall."""
    gray = c.mean(2)
    hp = gray - cv2.GaussianBlur(gray, (0, 0), 2.2)
    rng = np.random.default_rng(seed)
    grain = cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 0.7)
    skip = np.clip(0.62 + 9.0 * hp + 0.55 * (grain - 0.5), 0, 1)
    a = cv2.GaussianBlur(m, (0, 0), 0.75) * skip * strength
    light = np.clip(gray / max(1e-3, np.percentile(gray, 90)), 0.6, 1.0)[..., None]
    tone = TONE[None, None] * light + (1 - light) * 0.2
    c[:] = c * (1 - a[..., None]) + c * tone * a[..., None]
    # a faint graphite sheen on the darkest strokes
    c[:] += (a ** 3)[..., None] * 0.035


def build():
    c = photo(CFG['src_y0'])
    fx = CFG['frame_x']
    # ---------------- headline (leads the post)
    x0 = fx + 64
    y = 70
    for ln, wgt, sz, col in [('Some of the best moments', 'n800', 56, PLUM), ('in fostering are', 'n800', 56, PLUM)]:
        t = text(ln, wgt, sz, tuple(col))
        paste(c, t, x0, y)
        y += t.shape[0] - 6
    big = text('measured in pencil.', 'n900', 92, tuple(MAG))
    paste(c, big, x0 - 4, y - 4)
    y_head_end = y + big.shape[0]
    # ---------------- the height chart, written on the wall
    m = np.zeros((H, W), np.float32)
    # underline under "pencil." drawn in the same graphite
    pw = text('measured in ', 'n900', 92, (1, 1, 1)).shape[1]
    stroke_line(m, x0 + pw + 16, x0 + big.shape[1] - 18, y_head_end - 10, 99, 4)
    ys = np.linspace(CFG['chart_bot'], CFG['chart_top'], len(MARKS))
    rng = np.random.default_rng(7)
    for i, (yy, s) in enumerate(zip(ys, MARKS)):
        yy += rng.uniform(-6, 6)
        L = rng.uniform(150, 185)
        stroke_line(m, fx + 2, fx + L, yy, i, 3)
        hand_mask(m, s, fx + L + 22, yy - 4, 50, rng.uniform(-1.8, 1.2), i)
    pencil_blend(c, m)
    # ---------------- allowance, small, on the wall above the footer
    fy = CFG['foot_y']
    lines = [('Fostering allowance: £430.88 a week for each child in your care,', 'n700', 19, PLUM),
             ('to help meet their everyday needs (£22,405.76 a year*)', 'n700', 19, PLUM),
             ('*Based on continuous placements for 52 weeks at the same allowance rate.', 'n700', 14, PLUM * 0.7 + IVORY * 0.3)]
    y = CFG['allow_bot'] - sum(text(s, w, z, tuple(col)).shape[0] for s, w, z, col in lines)
    for s, w, z, col in lines:
        t = text(s, w, z, tuple(col))
        paste(c, t, W - 56 - t.shape[1], y)
        y += t.shape[0]
    # ---------------- slim plum footer
    fh = H - fy
    band = np.ones((fh, W, 3), np.float32) * PLUM
    band *= (1 - 0.15 * np.arange(fh, dtype=np.float32) / fh)[:, None, None]
    c[fy:] = band
    cv2.line(c, (0, fy), (W, fy), tuple(float(v) for v in MAG), 5, cv2.LINE_AA)
    lg = R.logo_white(150)
    paste(c, lg, 56, fy + (fh - lg.shape[0]) / 2 + 2)
    bt = text('Start your enquiry', 'n900', 24, tuple(PLUM))
    b = rrect(bt.shape[1] + 48, 48, 24, PEACH)
    paste(b, bt, 24, 24 - bt.shape[0] / 2)
    by = fy + 12
    paste(c, b, W - 56 - b.shape[1], by)
    no = text('It carries no obligation', 'n700', 15, tuple(BLUSH))
    paste(c, no, W - 56 - b.shape[1] / 2 - no.shape[1] / 2, by + 48 + 4)
    mx = 56 + lg.shape[1] + 48
    for k, s_ in enumerate(('organicfostering.co.uk', '0161 241 1332')):
        t = text(s_, 'n800', 19, tuple(WHITE))
        paste(c, t, mx, fy + 14 + k * 30)
    return np.clip(c, 0, 1)


if __name__ == '__main__':
    for kv in sys.argv[1:]:
        k, v = kv.split('=')
        CFG[k] = int(v)
    out = (build() * 255 + 0.5).astype(np.uint8)
    Image.fromarray(out).save(f'{OUT}/measured_in_pencil.jpg', quality=95)
    Image.fromarray(out).save(f'{OUT}/measured_in_pencil.png')
    print('saved', CFG)
