"""Organic Fostering static post "Measured in Pencil" v4 (premium 3D) - 1080x1350 (4:5), after feedback "too childish".
A cinematic photoreal 3D render (ElevenLabs Seedream 5 Lite, workspace_pencil/img/premium.png): one white door frame in a
moody plum studio with a pencil at its foot. Built in code on top:
- real graphite height marks on the frame face, each with its time written in pencil (blended into the paint)
- fine peach callout lines from each mark to clean labels in the plum space (the milestone in white)
- an editorial headline beside the frame, the white logo, a flat peach button, the allowance kept small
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
text, paste, rrect, hx = CT.text, CT.paste, CT.rrect, CT.hx
PLUM, MAG, PEACH, BLUSH, IVORY, WHITE = P2.PLUM, P2.MAG, P2.PEACH, P2.BLUSH, P2.IVORY, P2.WHITE
W, H, OUT, WS = P2.W, P2.H, P2.OUT, P2.WS

MARKS = [('Day 1', 'A shy hello'), ('Week 2', 'Slept through the night'), ('Month 1', 'First school trip'),
         ('Month 3', 'Earned a swimming badge'), ('Month 5', 'Made a best friend'), ('Month 8', 'Helped cook Sunday dinner'),
         ('1 year', 'Still growing, still proud')]
CFG = dict(src_y0=96, face_x0=166, face_x1=286, frame_x1=326, chart_top=440, chart_bot=982, label_x=392)


def photo(y0):
    im = Image.open(f'{WS}/img/premium.png').convert('RGB')
    iw, ih = im.size
    ch = int(iw * 5 / 4)
    im = im.crop((0, y0, iw, y0 + ch)).resize((W, H), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    return a


def soft_shadow(t, blur=12, op=0.55):
    m = np.pad(t[..., 3], blur * 2)
    m = cv2.GaussianBlur(m, (0, 0), blur) * op
    return np.dstack([np.zeros(m.shape + (3,), np.float32), m])


def put_text(c, t, x, y, shadow=True):
    if shadow:
        sh = soft_shadow(t)
        paste(c, sh, x - (sh.shape[1] - t.shape[1]) / 2, y - (sh.shape[0] - t.shape[0]) / 2 + 4)
    paste(c, t, x, y)


def build():
    c = photo(CFG['src_y0']).copy()
    fx0, fx1 = CFG['face_x0'], CFG['face_x1']
    # ---------------- pencil marks on the frame face (lines + the time written in pencil)
    m = np.zeros((H, W), np.float32)
    ys = np.linspace(CFG['chart_bot'], CFG['chart_top'], len(MARKS))
    rng = np.random.default_rng(3)
    for i, (y, (when, _)) in enumerate(zip(ys, MARKS)):
        P2.stroke_line(m, fx0 + 4, fx1 - 6, y, i, 3)
        P2.hand_mask(m, when, fx0 + 4, y - 18, 26, rng.uniform(-2, 1.5), i)
    P2.pencil_blend(c, m, strength=0.92)
    # ---------------- callouts + labels in the plum space
    lx = CFG['label_x']
    for i, (y, (when, what)) in enumerate(zip(ys, MARKS)):
        a = np.zeros((H, W), np.float32)
        cv2.line(a, (fx1 + 8, int(y)), (lx - 14, int(y)), 1, 2, cv2.LINE_AA)
        cv2.circle(a, (lx - 14, int(y)), 4, 1, -1, cv2.LINE_AA)
        c[:] = c * (1 - a[..., None] * 0.85) + PEACH * a[..., None] * 0.85
        tag = text(when.upper(), 'n900', 17, tuple(PEACH), 0.18)
        lab = text(what, 'n700', 34, tuple(WHITE))
        put_text(c, tag, lx, y - tag.shape[0] - 2, False)
        put_text(c, lab, lx, y - 8)
    # ---------------- logo + headline
    lg = R.logo_white(178)
    paste(c, lg, 64, 52)
    hx0 = CFG['frame_x1'] + 62
    hy = 60
    for ln, w, sz, col in [('Some of the best', 'n800', 46, WHITE), ('moments in fostering', 'n800', 46, WHITE)]:
        t = text(ln, w, sz, tuple(col))
        put_text(c, t, hx0, hy)
        hy += t.shape[0] - 8
    hy += 6
    for ln in ('are measured', 'in pencil.'):
        t = text(ln, 'n900', 76, tuple(PEACH))
        put_text(c, t, hx0 - 3, hy)
        hy += t.shape[0] - 26
    # ---------------- floor: allowance (small) + CTA
    bt = text('Start your enquiry', 'n900', 28, tuple(PLUM))
    b = rrect(bt.shape[1] + 64, 64, 32, PEACH)
    paste(b, bt, 32, 32 - bt.shape[0] / 2)
    by = 1196
    paste(c, soft_shadow(b, 14, 0.45), W - 64 - b.shape[1] - 28, by - 24)
    paste(c, b, W - 64 - b.shape[1], by)
    no = text('It carries no obligation', 'n700', 17, tuple(BLUSH))
    paste(c, no, W - 64 - b.shape[1] / 2 - no.shape[1] / 2, by + 72)
    contact = text('organicfostering.co.uk  ·  0161 241 1332', 'n800', 19, tuple(WHITE))
    paste(c, contact, 64, H - 52)
    al = [('FOSTERING ALLOWANCE', 'n900', 15, PEACH, 0.16), ('£430.88 a week for each child in your care,', 'n700', 18, BLUSH, 0),
          ('to help meet their everyday needs (£22,405.76 a year*)', 'n700', 18, BLUSH, 0),
          ('*Based on continuous placements for 52 weeks at the same allowance rate.', 'n700', 13, BLUSH * 0.75 + PLUM * 0.25, 0)]
    yy = 1150
    for s_, w, sz, col, tr in al:
        t = text(s_, w, sz, tuple(col), tr)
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
