"""Organic Fostering static post "Measured in Pencil" - 1080x1350 (4:5).
A doorframe in a warm hallway (one ElevenLabs Seedream 5 Lite photo, workspace_pencil/img/door.png) with pencil height
marks and handwritten milestones drawn in code (Caveat), so the handwriting reads cleanly and sits on the wood like graphite.
Headline in Nunito plum, plum strip with the white logo, the enquiry line, and the allowance kept small in the strip.
No child in the picture; brand rules: no exclamation marks, no em dashes.
Usage: post_pencil.py [frame_x_left frame_x_right]  -> reel/organic_fostering/measured_in_pencil/"""
import os, sys, functools, importlib.util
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
CAVEAT_R = f'{ROOT}/workspace_sol/fonts/Caveat.ttf'
GRAPHITE = hx('#4A4A52')

MARKS = ['Day one', 'First week at school', 'Swimming badge', 'Laughed at my terrible jokes',
         'Taller than the sofa arm', 'Spelling test: 10 out of 10', 'Asked for seconds']
STRIP_Y = 1040                    # plum strip starts here


def photo(fx0, fx1):
    """Load the 3:4 photo, crop to 4:5 and scale to 1080 wide. Returns image and the frame face x-range in post pixels."""
    im = Image.open(f'{WS}/img/door.png').convert('RGB')
    iw, ih = im.size
    ch = int(iw * 5 / 4)
    y0 = max(0, (ih - ch) // 2)
    im = im.crop((0, y0, iw, y0 + ch)).resize((W, H), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255, fx0, fx1


def hand(s, size, col, bold=True, slant=-1.5):
    f = ImageFont.truetype(CAVEAT if bold else CAVEAT_R, size)
    bb = f.getbbox(s)
    im = Image.new('L', (bb[2] - bb[0] + 24, bb[3] - bb[1] + 24), 0)
    ImageDraw.Draw(im).text((12 - bb[0], 12 - bb[1]), s, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255
    if slant:
        h, w = a.shape
        M = cv2.getRotationMatrix2D((w / 2, h / 2), slant, 1.0)
        a = cv2.warpAffine(a, M, (w, h))
    return np.dstack([np.ones(a.shape + (3,), np.float32) * col, a])


def graphite(c, spr, x, y, op=0.82, seed=0):
    """Pencil on paint: multiply-ish, slightly broken up with grain so it reads as graphite, not ink."""
    h, w = spr.shape[:2]
    rng = np.random.default_rng(seed)
    grain = np.clip(0.75 + 0.35 * rng.random((h, w)), 0, 1).astype(np.float32)
    a = spr[..., 3] * grain * op
    x0, y0 = int(x), int(y)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0:
        return
    al = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None]
    reg = c[Y0:Y1, X0:X1]
    reg[:] = reg * (1 - al) + (reg * spr[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, :3] * 0.9) * al


def tick_line(w, seed):
    rng = np.random.default_rng(seed)
    m = np.zeros((14, w + 10), np.float32)
    pts = np.array([[5 + i * w / 8, 7 + rng.uniform(-1.2, 1.2)] for i in range(9)], np.int32)
    cv2.polylines(m, [pts], False, 1, 3, cv2.LINE_AA)
    return np.dstack([np.ones(m.shape + (3,), np.float32) * GRAPHITE, m])


def shadowed_text(c, s, w, size, col, x, y, anchor='c', track=0.0, glow=None):
    t = text(s, w, size, tuple(col), track)
    if anchor == 'c':
        x -= t.shape[1] / 2
    if glow is not None:
        g = np.pad(t[..., 3], 30)
        g = cv2.GaussianBlur(g, (0, 0), 14) * 0.9
        paste(c, np.dstack([np.ones(g.shape + (3,), np.float32) * glow, np.clip(g * 1.6, 0, 1)]), x - 30, y - 30)
    paste(c, t, x, y)
    return t.shape


def build(fx0, fx1):
    c, fx0, fx1 = photo(fx0, fx1)
    c = c.copy()
    # warm, soft grade toward the brand ivory
    c = np.clip(c * 0.96 + IVORY * 0.04, 0, 1)
    # top fade for the headline
    g = np.clip(1 - np.arange(H) / 330, 0, 1)[:, None, None] ** 1.4
    c = c * (1 - 0.82 * g) + IVORY * 0.82 * g
    # ---------------- pencil marks on the frame face
    face_w = fx1 - fx0
    top, bot = 300, STRIP_Y - 60
    ys = np.linspace(bot, top + 40, len(MARKS))
    rng = np.random.default_rng(5)
    for i, (y, s) in enumerate(zip(ys, MARKS)):
        y += rng.uniform(-10, 10)
        ln = tick_line(int(face_w * 0.78), i)
        graphite(c, ln, fx0 + face_w * 0.06, y - 7, 0.85, i)
        size = 36 if len(s) < 18 else 32
        hs = hand(s, size, GRAPHITE, slant=rng.uniform(-2.5, 1.5))
        # labels sit just above each line; long ones run off the frame onto the wall like real ones do
        graphite(c, hs, fx0 + face_w * 0.08, y - hs.shape[0] + 8, 0.8, 100 + i)
    # ---------------- headline
    shadowed_text(c, 'Some of the best moments in fostering', 'n800', 46, PLUM, W / 2, 58)
    shadowed_text(c, 'are measured in pencil.', 'n900', 76, PLUM, W / 2, 122)
    # ---------------- plum strip
    sh = H - STRIP_Y
    strip = np.ones((sh, W, 3), np.float32) * PLUM
    yy = np.arange(sh, dtype=np.float32)[:, None, None]
    strip = strip * (1 - 0.18 * yy / sh)
    c[STRIP_Y:] = strip
    cv2.line(c, (0, STRIP_Y), (W, STRIP_Y), tuple(float(v) for v in MAG), 6, cv2.LINE_AA)
    lg = R.logo_white(230)
    paste(c, lg, 64, STRIP_Y + 44)
    t = text('However long they stay, every mark matters.', 'n800', 36, tuple(WHITE))
    paste(c, t, 64, STRIP_Y + 44 + lg.shape[0] + 26)
    # button + no obligation
    bt = text('Start your enquiry', 'n900', 32, tuple(PLUM))
    b = rrect(bt.shape[1] + 64, 70, 35, PEACH)
    paste(b, bt, 32, 35 - bt.shape[0] / 2)
    by = STRIP_Y + 44 + lg.shape[0] + 26 + t.shape[0] + 20
    paste(c, b, 64, by)
    paste(c, text('It carries no obligation', 'n700', 26, tuple(BLUSH)), 64 + b.shape[1] + 24, by + 35 - 19)
    paste(c, text('organicfostering.co.uk  ·  0161 241 1332', 'n700', 26, tuple(BLUSH)), 64, by + 70 + 18)
    # allowance: small, in the top right of the strip
    al = ['Fostering allowance', '£430.88 a week', 'for each child in your care,', 'to help meet their',
          'everyday needs', '(£22,405.76 a year*)']
    y = STRIP_Y + 46
    for k, s in enumerate(al):
        wgt, sz, col = ('n900', 22, PEACH) if k == 0 else (('n900', 30, WHITE) if k == 1 else ('n700', 20, BLUSH))
        tt = text(s, wgt, sz, tuple(col), 0.04 if k == 0 else 0.0)
        paste(c, tt, W - 64 - tt.shape[1], y)
        y += tt.shape[0] + (4 if k else 2)
    fp = text('*Based on continuous placements for 52 weeks at the same allowance rate.', 'n700', 17, tuple(BLUSH * 0.85 + PLUM * 0.15))
    paste(c, fp, W - 64 - fp.shape[1], H - 40)
    return np.clip(c, 0, 1)


if __name__ == '__main__':
    fx0, fx1 = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (440, 640)
    out = build(fx0, fx1)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(f'{OUT}/measured_in_pencil.jpg', quality=95)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(f'{OUT}/measured_in_pencil.png')
    print('saved', fx0, fx1)
