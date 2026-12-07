"""Organic Fostering static post "Measured in Pencil" v3 (3D) - 1080x1350 (4:5), after feedback "too simple, use 3D".
A 3D scene (ElevenLabs Seedream 5 Lite, workspace_pencil/img/scene3d.png): a growth-chart ruler, a giant pencil and small
props on a plum to magenta backdrop. Built in code on top, so every word is spelt exactly:
- a 3D extruded headline ("measured in pencil." in peach with a magenta extrusion)
- seven glossy 3D milestone tags pinned up the ruler as a timeline (Day 1 ... 1 year), each with a time badge, bevel,
  specular highlight and a soft shadow on the backdrop
- a 3D extruded "Start your enquiry" button, the allowance kept small
No exclamation marks, no em dashes. -> reel/organic_fostering/measured_in_pencil/"""
import os, sys, importlib.util
import numpy as np
import cv2
from PIL import Image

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
DEEP = hx('#3E0E36')

MARKS = [('DAY 1', 'A shy hello'), ('WEEK 2', 'Slept all night'), ('MONTH 1', 'First school trip'),
         ('MONTH 3', 'Swimming badge'), ('MONTH 5', 'Made a best friend'), ('MONTH 8', 'Helped cook dinner'),
         ('1 YEAR', 'Still growing')]
BADGE = [MAG, ORANGE, GREEN, MAG, ORANGE, GREEN, MAG]
CFG = dict(src_y0=0, ruler_x=403, chart_top=513, chart_bot=1023, tag_x=398, allow_y=1092)


def photo(y0):
    im = Image.open(f'{WS}/img/scene3d.png').convert('RGB')
    iw, ih = im.size
    ch = int(iw * 5 / 4)
    im = im.crop((0, y0, iw, y0 + ch)).resize((W, H), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255


def blur_shadow(spr, blur, op):
    m = np.pad(spr[..., 3], blur * 2)
    m = cv2.GaussianBlur(m, (0, 0), blur) * op
    return np.dstack([np.zeros(m.shape + (3,), np.float32) + DEEP * 0.4, m])


def extruded(s, w, size, face, side, depth=10, track=0.0, hl=True):
    """3D type: stacked extrusion layers going down-right, a face, and a soft top highlight."""
    f = text(s, w, size, tuple(face), track)
    h, wd = f.shape[:2]
    out = np.zeros((h + depth + 4, wd + depth + 4, 4), np.float32)
    for k in range(depth, 0, -1):
        shade = side * (0.75 + 0.25 * (1 - k / depth))
        paste(out, np.dstack([np.ones((h, wd, 3), np.float32) * shade, f[..., 3]]), k, k)
    face_l = f.copy()
    if hl:
        g = np.linspace(1.12, 0.94, h, dtype=np.float32)[:, None, None]
        face_l[..., :3] = np.clip(face_l[..., :3] * g, 0, 1)
    paste(out, face_l, 0, 0)
    return out


def tag(badge_t, body_t, badge_col, w_min=0):
    """A glossy 3D pill: time badge + label, bevelled, with a specular band and a pointer toward the ruler."""
    bt = text(badge_t, 'n900', 22, tuple(WHITE), 0.08)
    tt = text(body_t, 'n800', 32, tuple(PLUM))
    hgt = 70
    bw = bt.shape[1] + 34
    wdt = max(w_min, bw + tt.shape[1] + 62)
    depth = 7
    out = np.zeros((hgt + depth + 2, wdt + 26 + depth, 4), np.float32)
    ox = 26                                                     # room for the pointer
    # pointer (a small 3D notch pointing left to the ruler)
    m = np.zeros(out.shape[:2], np.float32)
    cy = hgt / 2
    cv2.fillPoly(m, [np.array([[2, cy], [ox + 6, cy - 16], [ox + 6, cy + 16]], np.int32)], 1, cv2.LINE_AA)
    # extrusion (side) layers
    body = rrect(wdt, hgt, hgt // 2, IVORY)
    for k in range(depth, 0, -1):
        side = np.dstack([np.ones((hgt, wdt, 3), np.float32) * (PEACH * 0.55 + MAG * 0.25), body[..., 3]])
        paste(out, side, ox + k * 0.6, k)
        pm = np.dstack([np.ones(m.shape + (3,), np.float32) * (PEACH * 0.55 + MAG * 0.25), np.roll(m, k, 0)])
        paste(out, pm, 0, 0)
    pm = np.dstack([np.ones(m.shape + (3,), np.float32) * IVORY * 0.96, m])
    paste(out, pm, 0, 0)
    # face with a soft vertical gradient
    face = body.copy()
    g = np.linspace(1.03, 0.9, hgt, dtype=np.float32)[:, None, None]
    face[..., :3] = np.clip(IVORY * g + PEACH * (1 - g) * 0.4, 0, 1)
    paste(out, face, ox, 0)
    # badge (inset glossy capsule)
    bh = hgt - 18
    bd = rrect(bw, bh, bh // 2, badge_col)
    gg = np.linspace(1.15, 0.85, bh, dtype=np.float32)[:, None, None]
    bd[..., :3] = np.clip(bd[..., :3] * gg, 0, 1)
    paste(bd, bt, (bw - bt.shape[1]) / 2, (bh - bt.shape[0]) / 2)
    paste(out, bd, ox + 9, 9)
    paste(out, tt, ox + 9 + bw + 18, (hgt - tt.shape[0]) / 2)
    # specular band across the top
    sp = rrect(wdt - 30, 18, 9, WHITE, 0.55)
    sp[..., 3] *= np.linspace(1, 0, 18, dtype=np.float32)[:, None]
    paste(out, sp, ox + 15, 4)
    return out


def button():
    bt = text('Start your enquiry', 'n900', 30, tuple(WHITE))
    w, h = bt.shape[1] + 70, 74
    out = np.zeros((h + 9, w + 2, 4), np.float32)
    paste(out, rrect(w, h, h // 2, DEEP), 0, 8)
    f = rrect(w, h, h // 2, PLUM)
    g = np.linspace(1.35, 0.95, h, dtype=np.float32)[:, None, None]
    f[..., :3] = np.clip(f[..., :3] * g, 0, 1)
    paste(f, bt, 35, (h - bt.shape[0]) / 2)
    sp = rrect(w - 40, 16, 8, WHITE, 0.3)
    sp[..., 3] *= np.linspace(1, 0, 16, dtype=np.float32)[:, None]
    paste(f, sp, 20, 4)
    paste(out, f, 0, 0)
    return out


def build():
    c = photo(CFG['src_y0']).copy()
    # ---------------- logo + 3D headline
    lg = R.logo_white(180)
    paste(c, lg, 64, 44)
    y = 44 + lg.shape[0] + 22
    l1 = text('Some of the best moments in fostering', 'n800', 42, tuple(WHITE))
    paste(c, blur_shadow(l1, 10, 0.5), 64 - 20, y - 16)
    paste(c, l1, 64, y)
    y += l1.shape[0] - 8
    l2 = extruded('are measured', 'n900', 90, PEACH, MAG * 0.75, 10)
    l3 = extruded('in pencil.', 'n900', 90, PEACH, MAG * 0.75, 10)
    for l in (l2, l3):
        paste(c, blur_shadow(l, 16, 0.55), 64 - 32, y - 20)
        paste(c, l, 60, y)
        y += l.shape[0] - 34
    # ---------------- 3D tags up the ruler (bottom = Day 1)
    ys = np.linspace(CFG['chart_bot'], CFG['chart_top'], len(MARKS))
    for i, ((bt, body), yy) in enumerate(zip(MARKS, ys)):
        t = tag(bt, body, BADGE[i])
        x = CFG['tag_x'] + (i % 2) * 18
        paste(c, blur_shadow(t, 14, 0.5), x + 14 - 28, yy - t.shape[0] / 2 + 18 - 28)
        paste(c, t, x, yy - t.shape[0] / 2)
    # ---------------- bottom: allowance (small) + CTA
    b = button()
    by = H - 40 - b.shape[0]
    paste(c, blur_shadow(b, 14, 0.4), W - 64 - b.shape[1] - 28, by - 20)
    paste(c, b, W - 64 - b.shape[1], by)
    info = text('It carries no obligation  ·  organicfostering.co.uk  ·  0161 241 1332', 'n800', 17, tuple(PLUM))
    paste(c, info, W - 64 - info.shape[1], H - 34)
    al = [('Fostering allowance: £430.88 a week', 'n900', 20, PLUM),
          ('for each child in your care, to help meet', 'n700', 17, PLUM),
          ('their everyday needs (£22,405.76 a year*)', 'n700', 17, PLUM),
          ('*Based on continuous placements for 52 weeks', 'n700', 13, PLUM * 0.8 + PEACH * 0.2),
          ('at the same allowance rate.', 'n700', 13, PLUM * 0.8 + PEACH * 0.2)]
    yy = CFG['allow_y']
    for s_, wg, sz, col in al:
        t = text(s_, wg, sz, tuple(col))
        paste(c, t, W - 64 - t.shape[1], yy)
        yy += t.shape[0] - 2
    return np.clip(c, 0, 1)


if __name__ == '__main__':
    for kv in sys.argv[1:]:
        k, v = kv.split('=')
        CFG[k] = int(v)
    out = (build() * 255 + 0.5).astype(np.uint8)
    Image.fromarray(out).save(f'{OUT}/measured_in_pencil.jpg', quality=95)
    Image.fromarray(out).save(f'{OUT}/measured_in_pencil.png')
    print('saved', CFG)
