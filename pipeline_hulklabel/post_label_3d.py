"""Hulk Marketing static "Business Nutrition Label", 3D final - 1080x1350, supersampled 2x.
A medium-size 3D product box (carton) standing on a lime grid floor: the front is the packaging with the Nutrition
Facts panel, the side and top carry the brand. Glossy extruded 3D icons around it (gold review star, map pin, speed
bolt, chat bubble), dark set with a lime glow, headline and the free-audit CTA. Uses the helpers in sample_3d.py.
-> reel/hulk_marketing/business_nutrition_label/hulk_business_nutrition_label_3d.jpg/.png"""
import os, sys, math
import numpy as np
import cv2
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sample_3d import PF, extrude_icon, shape, put, soft_shadow, S, W, H, INK, LIME, WHITE, LOGO, ROWS

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = f'{ROOT}/reel/hulk_marketing/business_nutrition_label'


def front_tex():
    w, h = 760 * S, 1060 * S
    im = Image.new('RGB', (w, h), (250, 250, 246))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w, 196 * S), fill=INK)
    lg = Image.open(LOGO).convert('RGBA')
    lw = 360 * S
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    im.paste(lg, (int(w / 2 - lw / 2), int(66 * S - lg.height / 2)), lg)
    d.text((w / 2, 146 * S), 'DAILY BUSINESS BOOST', font=PF('black', 52), fill=LIME, anchor='mm')
    m = 34 * S
    top = 230 * S
    d.rectangle((m - 10 * S, top - 10 * S, w - m + 10 * S, h - m + 10 * S), outline=INK, width=6 * S)
    a, b = m + 8 * S, w - m - 8 * S
    y = top + 4 * S
    d.text((a, y), 'Nutrition Facts', font=PF('black', 84), fill=INK, anchor='lt')
    y += 104 * S
    d.line((a, y, b, y), fill=INK, width=3 * S)
    y += 14 * S
    d.text((a, y), 'Serving size', font=PF('black', 34), fill=INK, anchor='lt')
    d.text((b, y), '1 local business', font=PF('black', 34), fill=INK, anchor='rt')
    y += 52 * S
    d.rectangle((a, y, b, y + 18 * S), fill=INK)
    y += 18 * S
    for n, v in ROWS:
        y += 14 * S
        fv = PF('black', 40)
        tw = fv.getlength(v)
        d.rounded_rectangle((b - tw - 12 * S, y - 2 * S, b + 8 * S, y + 52 * S), radius=8 * S, fill=LIME)
        d.text((a, y), n, font=PF('bold', 38), fill=INK, anchor='lt')
        d.text((b, y), v, font=fv, fill=INK, anchor='rt')
        y += 60 * S
        d.line((a, y, b, y), fill=INK, width=2 * S)
    d.rectangle((a, y, b, y + 18 * S), fill=INK)
    y += 32 * S
    d.text((a, y), 'Contains: more calls, more bookings,', font=PF('sb', 31), fill=INK, anchor='lt')
    d.text((a, y + 42 * S), 'more customers.', font=PF('sb', 31), fill=INK, anchor='lt')
    r = np.random.default_rng(4)                                         # barcode, bottom right
    bx, by, bw, bh = b - 230 * S, h - m - 100 * S, 230 * S, 80 * S
    x = bx
    while x < bx + bw:
        lw_ = int(r.choice([1, 1, 2, 3]) * S * 1.6)
        if r.random() < 0.62:
            d.rectangle((x, by, x + lw_, by + bh), fill=INK)
        x += lw_ + int(S * 1.6)
    d.text((bx + bw / 2, by + bh + 6 * S), '0 12345 67890 5', font=PF('med', 18), fill=INK, anchor='mt')
    a_ = np.asarray(im).astype(np.float32) / 255
    return a_


def side_tex():
    w, h = 300 * S, 1060 * S
    im = Image.new('RGBA', (h, w), LIME + (255,))                         # drawn sideways, then turned upright
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, h, 64 * S), fill=INK)
    d.text((h / 2, 32 * S), 'GROWTH FORMULA FOR LOCAL BUSINESSES', font=PF('black', 30), fill=LIME, anchor='mm')
    d.text((h / 2, 150 * S), '100% NO FLUFF', font=PF('black', 74), fill=INK, anchor='mm')
    d.text((h / 2, 236 * S), 'Results you can track', font=PF('bold', 40), fill=INK, anchor='mm')
    im = im.rotate(90, expand=True)
    return np.asarray(im.convert('RGB')).astype(np.float32) / 255


def top_tex():
    w, h = 760 * S, 300 * S
    im = Image.new('RGB', (w, h), (176, 246, 132))
    d = ImageDraw.Draw(im)
    d.line((0, h * 0.5, w, h * 0.5), fill=(130, 200, 90), width=4 * S)          # the tuck flap
    d.line((40 * S, 0, 40 * S, h), fill=(150, 220, 110), width=2 * S)
    d.line((w - 40 * S, 0, w - 40 * S, h), fill=(150, 220, 110), width=2 * S)
    return np.asarray(im).astype(np.float32) / 255


def warp(tex, quad):
    th, tw = tex.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (tw, 0), (tw, th), (0, th)]), np.float32(quad) * S)
    img = cv2.warpPerspective(tex, M, (W, H), flags=cv2.INTER_AREA if tw > 1000 else cv2.INTER_LINEAR)
    m = cv2.warpPerspective(np.ones((th, tw), np.float32), M, (W, H), flags=cv2.INTER_LINEAR)
    return img, m


def main():
    os.makedirs(OUT, exist_ok=True)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = xs / S, ys / S
    img = np.ones((H, W, 3), np.float32) * np.array(INK, np.float32) / 255
    img += np.exp(-(((X - 560) / 560) ** 2 + ((Y - 720) / 460) ** 2))[..., None] * np.array([0.22, 0.36, 0.15], np.float32)
    hor = 1000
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

    # the box: front, right side and top in two-point-ish perspective
    TL, TR, BR, BL = (300, 438), (712, 462), (704, 1062), (292, 1088)
    TR2, BR2 = (842, 404), (834, 990)
    TL2 = (TL[0] + TR2[0] - TR[0], TL[1] + TR2[1] - TR[1])
    sh = np.zeros((H, W), np.float32)                                         # floor shadow, light from the top left
    cv2.fillPoly(sh, [np.int32(np.array([BL, BR, BR2, (BR2[0] + 120, BR2[1] + 40), (BR[0] + 120, BR[1] + 46), (BL[0] + 90, BL[1] + 30)]) * S)], 1.0)
    img *= (1 - cv2.GaussianBlur(sh, (0, 0), 26 * S) * 0.75)[..., None]
    cont = np.zeros((H, W), np.float32)
    cv2.line(cont, (BL[0] * S, BL[1] * S), (BR[0] * S, BR[1] * S), 1.0, 10 * S)
    cv2.line(cont, (BR[0] * S, BR[1] * S), (BR2[0] * S, BR2[1] * S), 1.0, 10 * S)
    img *= (1 - cv2.GaussianBlur(cont, (0, 0), 5 * S) * 0.6)[..., None]
    top, tm = warp(top_tex(), [TL2, TR2, TR, TL])
    side, sm = warp(side_tex(), [TR, TR2, BR2, BR])
    front, fm = warp(front_tex(), [TL, TR, BR, BL])
    side_sh = (0.72 - 0.10 * np.clip((X - TR[0]) / (TR2[0] - TR[0]), 0, 1))[..., None]
    img = img * (1 - sm[..., None]) + side * side_sh * sm[..., None]
    img = img * (1 - tm[..., None]) + np.clip(top * 1.06, 0, 1) * tm[..., None]
    fsh = (1.03 - 0.08 * np.clip((X - TL[0]) / (TR[0] - TL[0]), 0, 1) - 0.06 * np.clip((Y - TL[1]) / 650, 0, 1))[..., None]
    img = img * (1 - fm[..., None]) + np.clip(front * fsh, 0, 1) * fm[..., None]
    sheen = np.exp(-(((X - 330) * 0.7 + (Y - 470)) / 110) ** 2) * fm * 0.08
    img += sheen[..., None]
    edges = np.zeros((H, W), np.float32)                                      # crisp folded edges
    for p, q in ((TL, TR), (TR, BR), (TL, TL2), (TL2, TR2), (TR2, TR), (TR2, BR2)):
        cv2.line(edges, (int(p[0] * S), int(p[1] * S)), (int(q[0] * S), int(q[1] * S)), 1.0, 2 * S, cv2.LINE_AA)
    img = img * (1 - 0.25 * edges[..., None]) + 0.25 * edges[..., None] * np.array([0.92, 1.0, 0.85], np.float32)

    # glossy 3D icons around the box
    icons = [('star', (255, 196, 40), 170, 175, 470, -12), ('pin', (240, 70, 70), 160, 935, 520, 10),
             ('bolt', LIME, 170, 945, 960, 14), ('chat', (250, 250, 250), 160, 165, 980, -8)]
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
    d.text((W / 2, 276 * S), 'its daily boost?', font=f, fill=LIME, anchor='ms')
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
    out.save(f'{OUT}/hulk_business_nutrition_label_3d.jpg', quality=94)
    out.save(f'{OUT}/hulk_business_nutrition_label_3d.png')
    print('saved')


if __name__ == '__main__':
    main()
