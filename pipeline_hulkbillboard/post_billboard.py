"""Hulk Marketing static post "Great ad. Wrong audience." - 1080x1350 (4:5).
Scene: ElevenLabs Seedream 5 Lite (workspace_hulkbill/img/field.png): a lit billboard with a lime glow in a misty field at
dusk, three sheep looking up at it. Built in code on top:
- the burger ad's copy set onto the billboard face with a homography, lit by the billboard's own spotlights
- an ad-results tag pointing at the sheep (3 impressions, 0 customers)
- the Hulk logo, a bold white + lime headline, the subline, a lime CTA pill and the audit URL
-> reel/hulk_marketing/wrong_audience/"""
import os, sys, importlib.util
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('rm', os.path.join(ROOT, 'pipeline_hulkmap', 'reel_map.py'))
RM = importlib.util.module_from_spec(_s)
_s.loader.exec_module(RM)
CT = RM.CT
text, paste, rrect = CT.text, CT.paste, CT.rrect
INK, LIME, GREEN, WHITE, OFF = RM.INK, RM.LIME, RM.GREEN, RM.WHITE, RM.OFF
W, H = 1080, 1350
WS = f'{ROOT}/workspace_hulkbill'
OUT = f'{ROOT}/reel/hulk_marketing/wrong_audience'
FACE = np.float32([(474, 407), (1004, 310), (1004, 606), (474, 641)])   # billboard face, scaled-render coords (y0 = 0)
AW, AH = 1000, 500                                                          # flat ad canvas


def trim(t):
    ys, xs = np.where(t[..., 3] > 0.02)
    return t[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def soft_shadow(t, blur=12, op=0.55):
    m = np.pad(t[..., 3], blur * 2)
    m = cv2.GaussianBlur(m, (0, 0), blur) * op
    return np.dstack([np.zeros(m.shape + (3,), np.float32), m])


def put(c, t, x, y, sh=(14, 0.6, 5)):
    if sh:
        s = soft_shadow(t, sh[0], sh[1])
        paste(c, s, x - (s.shape[1] - t.shape[1]) / 2, y - (s.shape[0] - t.shape[0]) / 2 + sh[2])
    paste(c, t, x, y)


def photo():
    im = Image.open(f'{WS}/img/field.png').convert('RGB')
    im = im.resize((W, 1440), Image.LANCZOS)
    a = np.asarray(im, np.float32)[:H] / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    top = 1 - 0.38 * np.clip(1 - yy / 420, 0, 1) ** 1.5 * np.clip(1 - xx / 1300, 0.3, 1)   # deepen the sky behind the headline
    bot = 1 - 0.62 * np.clip((yy - 1080) / 270, 0, 1) ** 1.2                              # ink the grass under the CTA
    return np.clip(a * (top * bot)[..., None], 0, 1)


def billboard_copy(c):
    ad = np.zeros((AH, AW, 4), np.float32)
    t1 = trim(text('THE', 'pbo', 44, tuple(LIME), 0.3))
    t2 = trim(text('STACK', 'pb', 104, tuple(WHITE), -0.01))
    t3 = trim(text('Double smash.', 'psb', 40, tuple(WHITE)))
    t4 = trim(text('Open late.', 'psb', 40, tuple(LIME)))
    x, y = 46, 112
    paste(ad, t1, x + 4, y)
    paste(ad, t2, x, y + t1.shape[0] + 16)
    y3 = y + t1.shape[0] + 16 + t2.shape[0] + 30
    paste(ad, t3, x + 3, y3)
    paste(ad, t4, x + 3, y3 + t3.shape[0] + 12)
    src = np.float32([(0, 0), (AW, 0), (AW, AH), (0, AH)])
    M = cv2.getPerspectiveTransform(src, FACE)
    warped = cv2.warpPerspective(ad, M, (W, H), flags=cv2.INTER_CUBIC)
    a = warped[..., 3:4]
    # lit by the billboard's own spotlights: brighter near the top, falling off down the face
    face = np.zeros((H, W), np.float32)
    cv2.fillPoly(face, [FACE.astype(np.int32)], 1)
    yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
    top_y = 407 + (np.mgrid[0:H, 0:W][1] - 474) * (310 - 407) / 530
    light = np.clip(1.08 - 0.35 * (yy - top_y) / 240, 0.7, 1.08)[..., None]
    col = warped[..., :3] * light
    c[:] = c * (1 - a * 0.96) + col * a * 0.96
    bloom = cv2.GaussianBlur(a[..., 0] * warped[..., :3].mean(2), (0, 0), 6)[..., None]
    c[:] = np.clip(c + bloom * 0.18 * np.array([0.85, 1.0, 0.85], np.float32), 0, 1)


def stats_tag(c):
    rows = [('Impressions', '3', WHITE), ('Clicks', '0', WHITE), ('Customers', '0', LIME)]
    lab = [trim(text(k, 'psb', 24, tuple(OFF * 0.85))) for k, _, _ in rows]
    val = [trim(text(v, 'pb', 26, tuple(col))) for _, v, col in rows]
    hd = trim(text('AD RESULTS', 'pbo', 15, tuple(LIME), 0.22))
    w, h = 300, 40 + hd.shape[0] + 3 * 40
    card = rrect(w, h, 22, LIME)
    card[..., 3] *= 0.9
    inner = rrect(w - 4, h - 4, 20, INK)
    inner[..., 3] *= 0.97
    paste(card, inner, 2, 2)
    paste(card, hd, 24, 20)
    y = 20 + hd.shape[0] + 16
    for l, v in zip(lab, val):
        paste(card, l, 24, y + 4)
        paste(card, v, w - 24 - v.shape[1], y + 2)
        y += 40
    x0, y0 = 548, 724
    put(c, card, x0, y0, (18, 0.55, 8))
    # a leader line from the card down to the sheep, ending in a dot
    ln = np.zeros((H, W), np.float32)
    p0, p1, p2 = (x0, y0 + h - 30), (x0 - 70, y0 + h - 30), (452, 922)
    cv2.polylines(ln, [np.int32([p0, p1, p2]) * 4], False, 1, 9, cv2.LINE_AA, shift=2)
    cv2.circle(ln, (p2[0] * 4, p2[1] * 4), 6 * 4, 1, -1, cv2.LINE_AA, shift=2)
    a = ln[..., None] * 0.95
    c[:] = c * (1 - a) + LIME * a


def build():
    c = photo().copy()
    billboard_copy(c)
    # logo
    lg = RM.logo(300)
    put(c, lg, 60, 58, (10, 0.4, 3))
    # headline
    h1 = trim(text('Great ad.', 'pb', 96, tuple(WHITE), -0.015))
    h2 = trim(text('Wrong audience.', 'pb', 78, tuple(LIME), -0.015))
    put(c, h1, 60, 156, (16, 0.65, 6))
    put(c, h2, 60, 156 + h1.shape[0] + 16, (16, 0.65, 6))
    stats_tag(c)
    # bottom: subline + CTA + URL
    s1 = trim(text("If your ads aren't reaching the right people,", 'psb', 31, tuple(WHITE)))
    s2 = trim(text("it doesn't matter how good they look.", 'psb', 31, tuple(WHITE)))
    put(c, s1, 60, 1148, (10, 0.6, 3))
    put(c, s2, 60, 1148 + s1.shape[0] + 12, (10, 0.6, 3))
    bt = trim(text('Get my free audit', 'pb', 30, tuple(INK)))
    ah = 30
    arr = np.zeros((ah * 4, ah * 4), np.float32)
    cv2.line(arr, (14, ah * 4 - 14), (ah * 4 - 14, 14), 1, 18, cv2.LINE_AA)
    cv2.line(arr, (40, 14), (ah * 4 - 14, 14), 1, 18, cv2.LINE_AA)
    cv2.line(arr, (ah * 4 - 14, 14), (ah * 4 - 14, ah * 4 - 40), 1, 18, cv2.LINE_AA)
    arr = cv2.resize(arr, (ah, ah), interpolation=cv2.INTER_AREA)
    arr = np.dstack([np.ones((ah, ah, 3), np.float32) * INK, arr])
    pw, ph = bt.shape[1] + ah + 18 + 72, 76
    pill = rrect(pw, ph, ph // 2, LIME)
    paste(pill, bt, 36, (ph - bt.shape[0]) / 2)
    paste(pill, arr, 36 + bt.shape[1] + 16, (ph - ah) / 2)
    glow = cv2.GaussianBlur(np.pad(pill[..., 3], 40), (0, 0), 18)[..., None]
    gl = np.dstack([np.ones(glow.shape[:2] + (3,), np.float32) * LIME, glow[..., 0] * 0.45])
    py = 1248
    paste(c, gl, 60 - 40, py - 40)
    paste(c, pill, 60, py)
    url = trim(text('hulkmarketing.co.uk/audit/', 'psb', 27, tuple(WHITE)))
    put(c, url, 60 + pw + 30, py + (ph - url.shape[0]) / 2, (8, 0.5, 2))
    return np.clip(c, 0, 1)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    out = (build() * 255 + 0.5).astype(np.uint8)
    Image.fromarray(out).save(f'{OUT}/hulk_wrong_audience.jpg', quality=95)
    Image.fromarray(out).save(f'{OUT}/hulk_wrong_audience.png')
    print('saved')
