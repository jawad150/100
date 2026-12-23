"""Hulk Marketing static "Business Nutrition Label", final - 1080x1350, supersampled 2x.
The 3D scene from sample_3d.py (dark set, lime glow, lime grid floor, glossy extruded icons) with the supplement tub
from post_label.py at a medium size standing on the floor in place of the label card, with its shadow and a soft
reflection. Headline and the free-audit CTA.
-> reel/hulk_marketing/business_nutrition_label/hulk_business_nutrition_label_final.jpg/.png"""
import os, sys, math
import numpy as np
import cv2
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post_label as P
from sample_3d import PF, extrude_icon, shape, put, soft_shadow, S, W, H, INK, LIME, WHITE, LOGO

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = f'{ROOT}/reel/hulk_marketing/business_nutrition_label'
SCALE = 0.84                     # medium size
BASE = 1112                      # where the front of the tub's base meets the floor (1x)


def build_tub():
    """the tub exactly as in post_label.py, on a transparent layer: colour and mask (2x)"""
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = xs / S, ys / S
    tub = np.zeros((H, W, 3), np.float32)
    tm = np.zeros((H, W), np.float32)
    white_body = np.ones(((P.BODY_BOT - P.BODY_TOP) * S, int(math.pi * P.R) * S, 3), np.float32) * 0.96
    P.wrap(white_body, P.R, P.BODY_TOP, P.BODY_BOT, P.BODY_TOP, P.BODY_BOT - P.BODY_TOP, tub, tm)
    P.wrap(P.label_flat(), P.R + 0.5, P.LABEL_TOP, P.LABEL_BOT, P.LABEL_TOP, P.LH, tub, tm)
    P.wrap(P.lid_flat(), P.RL, P.LID_TOP, P.BODY_TOP, P.LID_TOP, P.BODY_TOP - P.LID_TOP, tub, tm)
    top = np.zeros((H, W), np.float32)
    cv2.ellipse(top, (P.CX * S, P.LID_TOP * S), (P.RL * S, int(P.RL * P.KY * S)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    top = cv2.GaussianBlur(top, (0, 0), 0.8)
    tcol = np.array(LIME, np.float32) / 255 * (1.0 - 0.15 * ((X - P.CX) / P.RL))[..., None]
    tcol += (np.exp(-(((X - P.CX + 140) / 160) ** 2 + ((Y - P.LID_TOP + 6) / 18) ** 2)) * 0.25)[..., None]
    ring = np.zeros((H, W), np.float32)
    cv2.ellipse(ring, (P.CX * S, P.LID_TOP * S), ((P.RL - 18) * S, int((P.RL - 18) * P.KY * S)), 0, 0, 360, 1.0, 2 * S, cv2.LINE_AA)
    tcol *= (1 - 0.18 * ring)[..., None]
    tub = tub * (1 - top[..., None]) + tcol * top[..., None]
    tm = np.maximum(tm, top)
    seam = np.zeros((H, W), np.float32)
    cv2.ellipse(seam, (P.CX * S, P.BODY_TOP * S), (P.R * S, int(P.R * P.KY * S)), 0, 0, 180, 1.0, 3 * S, cv2.LINE_AA)
    tub *= (1 - 0.6 * cv2.GaussianBlur(seam, (0, 0), 1.2))[..., None]
    base = P.BODY_BOT + P.R * P.KY
    return tub, tm, base


def main():
    os.makedirs(OUT, exist_ok=True)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = xs / S, ys / S
    img = np.ones((H, W, 3), np.float32) * np.array(INK, np.float32) / 255
    img += np.exp(-(((X - 540) / 560) ** 2 + ((Y - 760) / 460) ** 2))[..., None] * np.array([0.22, 0.36, 0.15], np.float32)
    hor = 1010
    floor = Y > hor
    grid = np.zeros((H, W), np.float32)
    for k in range(-14, 15):
        x_b = 540 + k * 130
        cv2.line(grid, (int(540 * S), int(hor * S)), (int((540 + (x_b - 540) * 4) * S), int(1350 * 2.2 * S)), 1.0, 2 * S, cv2.LINE_AA)
    for j in range(1, 12):
        yy = hor + (1350 - hor) * (j / 11) ** 1.8
        cv2.line(grid, (0, int(yy * S)), (W, int(yy * S)), 1.0, 2 * S, cv2.LINE_AA)
    fade = np.clip((Y - hor) / 200, 0, 1) * np.clip(1 - np.abs(X - 540) / 700, 0, 1)
    img += (grid * floor * fade * 0.22)[..., None] * np.array(LIME, np.float32) / 255
    img[floor] *= 0.85

    # the tub, scaled to a medium size about its base and set on the floor
    tub, tm, base = build_tub()
    M = np.float32([[SCALE, 0, (540 - SCALE * P.CX) * S], [0, SCALE, (BASE - SCALE * base) * S]])
    tub = cv2.warpAffine(tub, M, (W, H), flags=cv2.INTER_AREA)
    tm = cv2.warpAffine(tm, M, (W, H), flags=cv2.INTER_AREA)
    r_s = P.R * SCALE
    sh = np.zeros((H, W), np.float32)
    cv2.ellipse(sh, (int((540 + 26) * S), int((BASE - 6) * S)), (int(r_s * 1.08 * S), int(42 * S)), 0, 0, 360, 1.0, -1)
    img *= (1 - cv2.GaussianBlur(sh, (0, 0), 24 * S) * 0.75)[..., None]
    refl = np.flipud(tub)
    refm = np.flipud(tm)
    shift = int((2 * BASE - 1350 - 2) * S)
    refl = cv2.GaussianBlur(np.roll(refl, shift, 0), (0, 0), 3 * S)
    refm = np.roll(refm, shift, 0)
    fade_r = np.clip(1 - (Y - BASE) / 220, 0, 1) ** 2 * (Y > BASE - 30)
    ra = (refm * fade_r * 0.14)[..., None]
    img = img * (1 - ra) + refl * ra
    img = img * (1 - tm[..., None]) + tub * tm[..., None]

    # glossy 3D icons around the tub
    icons = [('star', (255, 196, 40), 170, 150, 500, -12), ('pin', (240, 70, 70), 160, 945, 530, 10),
             ('bolt', LIME, 170, 955, 940, 14), ('chat', (250, 250, 250), 160, 140, 960, -8)]
    for kind, col, size, cx, cy, ang in icons:
        spr = extrude_icon(shape(kind, size), col, 14)
        a_full = np.zeros((H, W), np.float32)
        h_, w_ = spr.shape[:2]
        x0, y0 = int(cx * S - w_ / 2), int(cy * S - h_ / 2)
        X0, Y0 = max(0, x0), max(0, y0)
        X1, Y1 = min(W, x0 + w_), min(H, y0 + h_)
        a_full[Y0:Y1, X0:X1] = spr[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, 3]
        soft_shadow(img, a_full, (30 * S, 46 * S), 22 * S, 0.45)
        put(img, spr, cx * S, cy * S, ang)
    img += np.random.default_rng(2).normal(0, 0.008, img.shape[:2])[..., None]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    lg = Image.open(LOGO).convert('RGBA')
    lw_ = 220 * S
    lg = lg.resize((lw_, int(lg.height * lw_ / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, (int(W / 2 - lw_ / 2), 56 * S))
    f = PF('black', 62)
    d.text((W / 2, 200 * S), 'Is your business getting', font=f, fill=WHITE, anchor='ms')
    l, t_, r, b = d.textbbox((W / 2, 292 * S), 'its daily boost?', font=f, anchor='ms')   # the ink's real edges
    pad = 16 * S                                                         # the same space on every side
    d.rounded_rectangle((l - pad, t_ - pad, r + pad, b + pad), radius=14 * S, fill=LIME)
    d.text((W / 2, 292 * S), 'its daily boost?', font=f, fill=INK, anchor='ms')
    print('box padding px (1x): left/right/top/bottom =', pad // S)
    bf = PF('black', 36)
    t = 'Get your free audit'
    tw = bf.getlength(t)
    bw, bh = int(tw + 130 * S), 86 * S
    bx, by = int(W / 2 - bw / 2), 1196 * S
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=bh // 2, fill=LIME)
    d.text((bx + 46 * S, by + bh / 2), t, font=bf, fill=INK, anchor='lm')
    ax, ay = bx + 46 * S + tw + 24 * S, by + bh / 2
    d.line((ax, ay, ax + 32 * S, ay), fill=INK, width=7 * S)
    d.line((ax + 18 * S, ay - 14 * S, ax + 32 * S, ay, ax + 18 * S, ay + 14 * S), fill=INK, width=7 * S, joint='curve')
    d.text((W / 2, 1320 * S), 'hulkmarketing.co.uk/audit/', font=PF('bold', 26), fill=WHITE, anchor='ms')
    out = im.convert('RGB').resize((1080, 1350), Image.LANCZOS)
    out.save(f'{OUT}/hulk_business_nutrition_label_final.jpg', quality=94)
    out.save(f'{OUT}/hulk_business_nutrition_label_final.png')
    print('saved')


if __name__ == '__main__':
    main()
