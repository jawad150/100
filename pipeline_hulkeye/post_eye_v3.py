"""Hulk Marketing static post "The Eye Test", v3 (creative) - 1080x1350, supersampled 2x.
The chart blurs towards the bottom like failing eyesight, so the lowest line cannot be read. A pair of Hulk-lime
acetate glasses hovers in front of it, and only through the lenses (true magnification with a little barrel
distortion, glare and edge darkening) does the hidden line come into focus: PAGE 2 OF GOOGLE. The glasses cast a soft
shadow on the paper. Headline "Most customers never look past page one." and a small CTA.
-> reel/hulk_marketing/the_eye_test/hulk_the_eye_test_v3.jpg/.png"""
import os, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = f'{ROOT}/reel/hulk_marketing/the_eye_test'
FD = f'{ROOT}/workspace_sol/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
S = 2
W, H = 1080 * S, 1350 * S
INK, LIME, WHITE = (16, 18, 21), (157, 239, 105), (255, 255, 255)
M = 72
FX0, FY0, FX1, FY1 = 238, 140, 842, 930
FW = 12
GROUPS = ('PAGE 2', 'OF GOOGLE')                 # the hidden line, split under the two lenses
MAG = 1.6


def PF(w, s):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
    return ImageFont.truetype(f'{FD}/Poppins-{names[w]}.ttf', int(s * S))


def noise(h, w, cell, seed):
    r = np.random.default_rng(seed)
    a = r.random((h // max(1, cell) + 2, w // max(1, cell) + 2)).astype(np.float32)
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC) - 0.5


def spaced(d, cx, y, txt, font, fill, track):
    widths = [font.getlength(c) for c in txt]
    tw = sum(widths) + track * (len(txt) - 1)
    x = cx - tw / 2
    for c, w_ in zip(txt, widths):
        d.text((x, y), c, font=font, fill=fill, anchor='ls')
        x += w_ + track
    return tw


def chart():
    """returns the sharp chart, a per-row blur map and where the hidden line sits (chart pixels, 2x)"""
    w, h = (FX1 - FX0 - 2 * FW) * S, (FY1 - FY0 - 2 * FW) * S
    im = Image.new('RGB', (w, h), (247, 245, 239))
    d = ImageDraw.Draw(im)
    cx = w / 2
    ink, grey = (22, 22, 24), (150, 148, 142)
    rows = [('CAN', 100, '6/60', 0), ('YOUR', 70, '6/36', 0), ('CUSTOMERS', 44, '6/24', 0), ('FIND YOU?', 34, '6/18', 0.4),
            ('TZPDOEL', 24, '6/12', 1.4), ('ECFDZPOT', 17, '6/9', 2.6), ('PEZOLCFTD', 12, '6/7', 3.6)]
    blur_rows = []
    y = 58 * S
    for i, (txt, cap, ratio, bl) in enumerate(rows):
        f = PF('sb', cap / 0.72)
        tr = cap * 0.30 * S
        tw = sum(f.getlength(c) for c in txt) + tr * (len(txt) - 1)
        while tw > w - 2 * 80 * S:
            cap -= 1
            f = PF('sb', cap / 0.72)
            tr = cap * 0.30 * S
            tw = sum(f.getlength(c) for c in txt) + tr * (len(txt) - 1)
        top = y
        y += int(cap * S)
        spaced(d, cx, y, txt, f, ink, tr)
        d.text((30 * S, y - cap * S / 2), str(i + 1), font=PF('reg', 15), fill=grey, anchor='lm')
        d.text((w - 30 * S, y - cap * S / 2), ratio, font=PF('reg', 15), fill=grey, anchor='rm')
        blur_rows.append((top, y + 10 * S, bl))
        y += int(max(20, cap * 0.62) * S)
    # the hidden line: two groups that sit under the two lenses
    cap = 11
    f = PF('sb', cap / 0.72)
    tr = cap * 0.28 * S
    y += int(cap * S) + 8 * S
    gap = 190 * S
    gx = []
    wid = [sum(f.getlength(c) for c in g) + tr * (len(g) - 1) for g in GROUPS]
    total = wid[0] + gap + wid[1]
    x0 = cx - total / 2
    gx.append(x0 + wid[0] / 2)
    gx.append(x0 + wid[0] + gap + wid[1] / 2)
    for g, c in zip(GROUPS, gx):
        spaced(d, c, y, g, f, (196, 38, 36), tr)
    d.text((30 * S, y - cap * S / 2), '8', font=PF('reg', 15), fill=grey, anchor='lm')
    d.text((w - 30 * S, y - cap * S / 2), '6/5', font=PF('reg', 15), fill=grey, anchor='rm')
    hidden_y = y - cap * S / 2
    blur_rows.append((y - int(cap * S) - 6 * S, y + 12 * S, 5.0))
    y += 40 * S
    rng = np.random.default_rng(4)
    tiny_top = y
    y += 8 * S
    spaced(d, cx, y, ''.join(rng.choice(list('CDEFHKNOPRSUVZ'), 11)), PF('sb', 9), ink, 3 * S)
    blur_rows.append((tiny_top, y + 10 * S, 5.5))
    d.text((cx, h - 28 * S), 'VIEW FROM 6 METRES', font=PF('med', 12), fill=grey, anchor='ms')
    a = np.asarray(im).astype(np.float32) / 255
    hh, ww = a.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    a *= (1.03 - 0.07 * (xx / ww) - 0.06 * (yy / hh))[..., None]
    a *= (1 + noise(hh, ww, 1, 3) * 0.018 + noise(hh, ww, 40, 4) * 0.012)[..., None]
    sharp = np.clip(a, 0, 1)
    # failing eyesight: each row blurs a little more than the one above
    blurred = sharp.copy()
    for top, bot, bl in blur_rows:
        if bl <= 0:
            continue
        t0, t1 = max(0, top - 30 * S), min(hh, bot + 30 * S)
        band = cv2.GaussianBlur(sharp[t0:t1], (0, 0), bl * S)
        m = np.zeros((t1 - t0, 1, 1), np.float32)
        m[(top - t0):(bot - t0)] = 1
        m = cv2.GaussianBlur(m[:, :, 0], (0, 0), 8 * S)[..., None] if (t1 - t0) > 4 else m
        blurred[t0:t1] = blurred[t0:t1] * (1 - m) + band * m
    return sharp, blurred, hidden_y, gx


def scene(chart_img):
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = xs / S, ys / S
    img = np.ones((H, W, 3), np.float32) * np.array([0.085, 0.092, 0.098], np.float32)
    key = np.exp(-(((X - 420) / 720) ** 2 + ((Y - 380) / 760) ** 2))
    img *= (0.78 + 0.42 * key)[..., None]
    img *= (1 + noise(H, W, 2 * S, 7) * 0.035 + noise(H, W, 60 * S, 8) * 0.03)[..., None]
    sh = np.zeros((H, W), np.float32)
    cv2.rectangle(sh, ((FX0 + 10) * S, (FY0 + 16) * S), ((FX1 + 10) * S, (FY1 + 20) * S), 1.0, -1)
    img *= (1 - cv2.GaussianBlur(sh, (0, 0), 18 * S) * 0.38)[..., None]
    fr = (X >= FX0) & (X <= FX1) & (Y >= FY0) & (Y <= FY1)
    img[fr] = np.array([0.055, 0.057, 0.06])
    img[fr & (((Y - FY0) < 1.2) | ((X - FX0) < 1.2))] = np.array([0.32, 0.33, 0.34])
    ph, pw = chart_img.shape[:2]
    py0, px0 = (FY0 + FW) * S, (FX0 + FW) * S
    img[py0:py0 + ph, px0:px0 + pw] = chart_img
    lip = np.zeros((H, W), np.float32)
    cv2.rectangle(lip, (px0, py0), (px0 + pw, py0 + ph), 1.0, 2 * S)
    img *= (1 - cv2.GaussianBlur(lip, (0, 0), 2.5 * S) * 0.3)[..., None]
    return img


def lens_masks(c1, c2, lw, lh, r):
    """filled lens shapes and the frame ring, full canvas (2x)"""
    fill = np.zeros((H, W), np.uint8)
    for (cx, cy) in (c1, c2):
        x0, y0, x1, y1 = int(cx - lw / 2), int(cy - lh / 2), int(cx + lw / 2), int(cy + lh / 2)
        cv2.rectangle(fill, (x0 + r, y0), (x1 - r, y1), 255, -1)
        cv2.rectangle(fill, (x0, y0 + r), (x1, y1 - r), 255, -1)
        for (ex, ey) in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
            cv2.circle(fill, (ex, ey), r, 255, -1, cv2.LINE_AA)
    return fill.astype(np.float32) / 255


def main():
    os.makedirs(OUT, exist_ok=True)
    sharp, blurred, hidden_y, gx = chart()
    base = scene(blurred)
    clear = scene(sharp)
    px0, py0 = (FX0 + FW) * S, (FY0 + FW) * S
    cy = py0 + hidden_y
    c1, c2 = (px0 + gx[0], cy), (px0 + gx[1], cy)
    lw, lh, r = 214 * S, 136 * S, 48 * S
    inner = lens_masks(c1, c2, lw, lh, r)
    outer = lens_masks(c1, c2, lw + 34 * S, lh + 34 * S, r + 17 * S)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    # the glasses' soft shadow on the chart (they hover a little in front of it)
    sh = np.roll(np.roll(outer, 26 * S, 0), 18 * S, 1)
    img = base * (1 - cv2.GaussianBlur(sh, (0, 0), 14 * S) * 0.32)[..., None]
    # through each lens: the sharp chart, magnified, with a touch of barrel distortion
    mapx = xs.copy()
    mapy = ys.copy()
    mid = (c1[0] + c2[0]) / 2
    for (cx_, cy_) in (c1, c2):                            # each lens only magnifies its own side
        dx, dy = xs - cx_, ys - cy_
        rr = np.sqrt((dx / (lw / 2)) ** 2 + (dy / (lh / 2)) ** 2)
        k = 1 / MAG * (1 - 0.08 * np.clip(rr, 0, 1.2) ** 2)
        side = (xs < mid) if cx_ < mid else (xs >= mid)
        inside = side & (np.abs(dy) < lh)
        mapx = np.where(inside, cx_ + dx * k, mapx)
        mapy = np.where(inside, cy_ + dy * k, mapy)
    seen = cv2.remap(clear, mapx.astype(np.float32), mapy.astype(np.float32), cv2.INTER_LINEAR)
    edge = np.clip(1 - cv2.GaussianBlur(inner, (0, 0), 10 * S), 0, 1)        # lenses darken a little at the rim
    seen *= (1 - 0.25 * edge)[..., None]
    glare = np.zeros((H, W), np.float32)
    for (cx_, cy_) in (c1, c2):
        cv2.ellipse(glare, (int(cx_ - 50 * S), int(cy_ - 40 * S)), (int(60 * S), int(14 * S)), -18, 0, 360, 1.0, -1)
    glare = cv2.GaussianBlur(glare, (0, 0), 9 * S) * inner * 0.35
    seen = seen * (1 - glare[..., None]) + glare[..., None]
    img = img * (1 - inner[..., None]) + seen * inner[..., None]
    # the lime acetate frame: rims, a bridge, a little gloss
    ring = np.clip(outer - inner, 0, 1)
    bridge = np.zeros((H, W), np.float32)
    bx0, bx1 = int(c1[0] + lw / 2 + 4 * S), int(c2[0] - lw / 2 - 4 * S)
    cv2.ellipse(bridge, ((bx0 + bx1) // 2, int(cy - 34 * S)), ((bx1 - bx0) // 2 + 10 * S, 24 * S), 0, 180, 360, 1.0, 16 * S, cv2.LINE_AA)
    hinge = np.zeros((H, W), np.float32)                   # the hinges where the arms fold back
    for sx, (cx_, cy_) in ((-1, c1), (1, c2)):
        hx = int(cx_ + sx * (lw / 2 + 14 * S))
        cv2.rectangle(hinge, (hx - 10 * S, int(cy_ - lh / 2 + 4 * S)), (hx + 10 * S, int(cy_ - lh / 2 + 34 * S)), 1.0, -1)
    frame = np.clip(ring + bridge + hinge, 0, 1)
    frame = cv2.GaussianBlur(frame, (0, 0), 0.8 * S)
    lime = np.array(LIME, np.float32) / 255
    shade = 0.78 + 0.32 * np.clip(1 - (ys - (cy - lh / 2 - 17 * S)) / (lh + 34 * S), 0, 1)
    gloss = np.exp(-((ys - (cy - lh / 2 - 8 * S)) / (5 * S)) ** 2) * 0.35
    fcol = lime[None, None, :] * shade[..., None] * 0.92 + gloss[..., None]
    img = img * (1 - frame[..., None]) + fcol * frame[..., None]
    rim = np.clip(cv2.dilate(inner, np.ones((5, 5), np.uint8)) - cv2.erode(inner, np.ones((5, 5), np.uint8)), 0, 1)
    img *= (1 - 0.35 * cv2.GaussianBlur(rim, (0, 0), 1.2))[..., None]     # a darker inner edge where acetate meets glass
    X, Y = xs / S, ys / S
    rr = np.hypot(X / 1080 - 0.45, (Y / 1350 - 0.45) * 0.9)
    img *= (1 - 0.35 * np.clip(rr * 1.5 - 0.35, 0, 1) ** 1.6)[..., None]
    img += np.random.default_rng(5).normal(0, 0.006, img.shape[:2])[..., None]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA')

    d = ImageDraw.Draw(im)
    lg = Image.open(LOGO).convert('RGBA')
    lgw = 168 * S
    lg = lg.resize((lgw, int(lg.height * lgw / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, (M * S, 66 * S))
    f = PF('bold', 50)
    d.text((M * S, 1036 * S), 'Most customers never', font=f, fill=WHITE, anchor='ls')
    d.text((M * S, 1100 * S), 'look past page one.', font=f, fill=LIME, anchor='ls')
    d.text((M * S, 1148 * S), 'If your business is on page 2 of Google, it’s out of sight.', font=PF('reg', 23),
           fill=(168, 174, 178), anchor='ls')
    d.line((M * S, 1206 * S, W - M * S, 1206 * S), fill=(52, 56, 60), width=1 * S)
    bf = PF('sb', 24)
    lab = 'Book your free audit'
    tw = bf.getlength(lab)
    bw, bh = int(tw + 92 * S), 58 * S
    bx, by = M * S, 1240 * S
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=bh // 2, fill=LIME)
    d.text((bx + 32 * S, by + bh / 2), lab, font=bf, fill=INK, anchor='lm')
    ax, ay = bx + 32 * S + tw + 18 * S, by + bh / 2
    d.line((ax, ay, ax + 22 * S, ay), fill=INK, width=4 * S)
    d.line((ax + 12 * S, ay - 9 * S, ax + 22 * S, ay, ax + 12 * S, ay + 9 * S), fill=INK, width=4 * S, joint='curve')
    d.text((W - M * S, by + bh / 2), 'hulkmarketing.co.uk/audit/', font=PF('med', 22), fill=(190, 195, 198), anchor='rm')
    out = im.convert('RGB').resize((1080, 1350), Image.LANCZOS)
    out.save(f'{OUT}/hulk_the_eye_test_v3.jpg', quality=95)
    out.save(f'{OUT}/hulk_the_eye_test_v3.png')
    print('saved')


if __name__ == '__main__':
    main()
