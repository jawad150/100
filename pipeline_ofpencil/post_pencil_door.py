"""Organic Fostering static post "Measured in Pencil" v5 (door + wide wall) - 1080x1350 (4:5).
Feedback on v4: use a real door, or a wider wall. A cinematic photoreal render (ElevenLabs Seedream 5 Lite,
workspace_pencil/img/doorwall.png): a wide ivory wall section with a white panelled door left ajar, warm light through
the gap, on a plum stage with a pencil on the floor. Built in code on top:
- the headline printed into the paint across the top of the wall (multiplied, so the plaster shows through)
- real graphite height marks on the wall beside the door frame, the time written small above each mark and the
  milestone written beside it in pencil, all blended into the paint
- the white logo in the plum space, the allowance kept small and the CTA on the floor
No exclamation marks, no em dashes. -> reel/organic_fostering/measured_in_pencil/"""
import os, sys, importlib.util
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('p2', os.path.join(HERE, 'post_pencil_v2.py'))
P2 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P2)
R, CT = P2.R, P2.CT
text, paste, rrect = CT.text, CT.paste, CT.rrect
PLUM, MAG, PEACH, BLUSH, IVORY, WHITE = P2.PLUM, P2.MAG, P2.PEACH, P2.BLUSH, P2.IVORY, P2.WHITE
W, H, OUT, WS = P2.W, P2.H, P2.OUT, P2.WS

MARKS = [('Day 1', 'A shy hello'), ('Week 2', 'Slept through the night'), ('Month 1', 'First school trip'),
         ('Month 3', 'Earned a swimming badge'), ('Month 5', 'Made a best friend'), ('Month 8', 'Helped cook Sunday dinner'),
         ('1 year', 'Still growing, still proud')]
# geometry in output pixels (source scaled to 1080 wide, then cropped from src_y0)
CFG = dict(src_y0=60, wall_x0=121, wall_x1=956, wall_top=188, frame_x1=388, chart_top=500, chart_bot=930,
           head_y=214, floor_y=1096)


def photo(y0):
    im = Image.open(f'{WS}/img/doorwall.png').convert('RGB')
    iw, ih = im.size
    sh = int(round(ih * W / iw))
    im = im.resize((W, sh), Image.LANCZOS)
    a = np.asarray(im, np.float32)[y0:y0 + H] / 255
    # gentle grade: take the edge off the bright wall so the type and pencil carry
    a = a * 0.955
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.14 * np.clip(((xx - 540) / 760) ** 2 + ((yy - 640) / 880) ** 2, 0, 1)
    return np.clip(a * v[..., None], 0, 1)


def soft_shadow(t, blur=12, op=0.55):
    m = np.pad(t[..., 3], blur * 2)
    m = cv2.GaussianBlur(m, (0, 0), blur) * op
    return np.dstack([np.zeros(m.shape + (3,), np.float32), m])


def paint(c, t, x, y, op=0.96):
    """Print a text sprite into the wall paint: multiply its colour into the plaster."""
    h, w = t.shape[:2]
    x, y = int(round(x)), int(round(y))
    reg = c[y:y + h, x:x + w]
    a = t[..., 3:4] * op
    gray = reg.mean(2, keepdims=True)
    lit = np.clip(gray / 0.86, 0.75, 1.05)
    reg[:] = reg * (1 - a) + (t[..., :3] * lit) * a


def build():
    c = photo(CFG['src_y0']).copy()
    wx0, wx1 = CFG['wall_x0'], CFG['wall_x1']
    cx = (wx0 + wx1) / 2
    # ---------------- headline printed on the wall
    hy = CFG['head_y']
    l1 = text('Some of the best moments in fostering', 'n800', 33, tuple(PLUM))
    paint(c, l1, cx - l1.shape[1] / 2, hy)
    hy += l1.shape[0] - 4
    l2 = text('are measured in pencil.', 'n900', 68, tuple(MAG))
    paint(c, l2, cx - l2.shape[1] / 2, hy)
    # ---------------- pencil marks on the wall beside the door
    m = np.zeros((H, W), np.float32)
    ys = np.linspace(CFG['chart_bot'], CFG['chart_top'], len(MARKS))
    mx0 = CFG['frame_x1'] + 14
    mx1 = mx0 + 74
    rng = np.random.default_rng(5)
    for i, (y, (when, what)) in enumerate(zip(ys, MARKS)):
        P2.stroke_line(m, mx0, mx1 + rng.uniform(-6, 6), y, i + 11, 3)
        P2.hand_mask(m, when, mx0 + 2, y - 15, 24, rng.uniform(-2, 2), i)
        P2.hand_mask(m, what, mx1 + 22, y - 6, 38, rng.uniform(-1.6, 1.2), i + 40)
    P2.pencil_blend(c, m, strength=0.95)
    P2.pencil_blend(c, m, strength=0.4, seed=2)           # pressed a little harder, reads on a phone
    # ---------------- logo in the plum space
    lg = R.logo_white(178)
    paste(c, lg, cx - lg.shape[1] / 2, (CFG['wall_top'] - lg.shape[0]) / 2 - 6)
    # ---------------- floor: allowance (small) + CTA
    fy = CFG['floor_y']
    bt = text('Start your enquiry', 'n900', 28, tuple(PLUM))
    b = rrect(bt.shape[1] + 64, 64, 32, PEACH)
    paste(b, bt, 32, 32 - bt.shape[0] / 2)
    by = fy + 40
    bx = W - 64 - b.shape[1]
    paste(c, soft_shadow(b, 14, 0.45), bx - 28, by - 24)
    paste(c, b, bx, by)
    no = text('It carries no obligation', 'n700', 17, tuple(BLUSH))
    paste(c, no, bx + b.shape[1] / 2 - no.shape[1] / 2, by + 74)
    contact = text('organicfostering.co.uk  ·  0161 241 1332', 'n800', 19, tuple(WHITE))
    paste(c, contact, 64, H - 56)
    al = [('FOSTERING ALLOWANCE', 'n900', 15, PEACH, 0.16), ('£430.88 a week for each child in your care,', 'n700', 18, BLUSH, 0),
          ('to help meet their everyday needs (£22,405.76 a year*)', 'n700', 18, BLUSH, 0),
          ('*Based on continuous placements for 52 weeks at the same allowance rate.', 'n700', 13, BLUSH * 0.75 + PLUM * 0.25, 0)]
    yy = fy + 30
    for s_, w, sz, col, tr in al:
        t = text(s_, w, sz, tuple(col), tr)
        paste(c, soft_shadow(t, 6, 0.5), 64 - 12, yy - 12 + 2)
        paste(c, t, 64, yy)
        yy += t.shape[0] + 1
    return np.clip(c, 0, 1)


if __name__ == '__main__':
    for kv in sys.argv[1:]:
        k, v = kv.split('=')
        CFG[k] = int(v)
    out = (build() * 255 + 0.5).astype(np.uint8)
    Image.fromarray(out).save(f'{OUT}/measured_in_pencil.jpg', quality=95)
    Image.fromarray(out).save(f'{OUT}/measured_in_pencil.png')
    print('saved', CFG)
