"""Hulk Marketing static post "The Eye Test" - 1080x1350 (4:5), built in code, supersampled 2x.
A backlit optician's eye-chart lightbox (brushed aluminium frame, glowing white panel with a soft falloff, Snellen-style
line numbers and acuity ratios, a red and lime duochrome bar) on a dark clinic wall, its glow spilling onto the wall
and a small shelf below where a pair of black glasses rests with reflections and a soft shadow. The chart reads
CAN / YOUR / CUSTOMERS / SEE YOUR / BUSINESS, and a tiny last line "on page 2 of Google?".
Headline "If they can't see you, they can't choose you." and the free-audit CTA.
-> reel/hulk_marketing/the_eye_test/hulk_the_eye_test.jpg/.png"""
import os, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = f'{ROOT}/reel/hulk_marketing/the_eye_test'
FD = f'{ROOT}/workspace_sol/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
S = 2
W, H = 1080 * S, 1350 * S
INK, LIME, WHITE, RED = (16, 18, 21), (157, 239, 105), (255, 255, 255), (214, 52, 46)


def PF(w, s):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
    return ImageFont.truetype(f'{FD}/Poppins-{names[w]}.ttf', int(s * S))


def noise(h, w, cell, seed):
    r = np.random.default_rng(seed)
    a = r.random((h // max(1, cell) + 2, w // max(1, cell) + 2)).astype(np.float32)
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC) - 0.5


# lightbox geometry (1x)
BX0, BY0, BX1, BY1 = 250, 330, 830, 1060
FR = 22                                     # frame thickness
SHELF_Y = 1128


def chart_panel():
    """the printed chart on the glowing panel, flat (2x)"""
    w, h = (BX1 - BX0 - 2 * FR) * S, (BY1 - BY0 - 2 * FR) * S
    im = Image.new('RGB', (w, h), (250, 251, 250))
    d = ImageDraw.Draw(im)
    rows = [('CAN', 150, '6/60'), ('YOUR', 104, '6/36'), ('CUSTOMERS', 70, '6/24'), ('SEE YOUR', 62, '6/18'),
            ('BUSINESS', 54, '6/12')]
    y = 46 * S
    for i, (txt, size, ratio) in enumerate(rows):
        while True:                                         # each line fits between the numbers and the ratios
            f = PF('bold', size)
            sp = size * 0.18 * S
            widths = [f.getlength(c) for c in txt]
            tw = sum(widths) + sp * (len(txt) - 1)
            if tw <= w - 2 * 92 * S:
                break
            size -= 2
        bb = f.getbbox(txt)
        th = bb[3] - bb[1]
        x = w / 2 - tw / 2
        for c, cw in zip(txt, widths):
            d.text((x, y - bb[1]), c, font=f, fill=(18, 18, 20))
            x += cw + sp
        d.text((18 * S, y + th / 2), str(i + 1), font=PF('med', 18), fill=(150, 150, 156), anchor='lm')
        d.text((w - 18 * S, y + th / 2), ratio, font=PF('med', 18), fill=(150, 150, 156), anchor='rm')
        y += th + (34 if i == 0 else 30) * S
    y += 6 * S
    f = PF('sb', 17)
    d.text((w / 2, y), 'on page 2 of Google?', font=f, fill=(30, 30, 34), anchor='mt')
    d.text((18 * S, y + 10 * S), '6', font=PF('med', 18), fill=(150, 150, 156), anchor='lm')
    d.text((w - 18 * S, y + 10 * S), '6/6', font=PF('med', 18), fill=(150, 150, 156), anchor='rm')
    # the duochrome bar
    by = h - 70 * S
    d.rectangle((40 * S, by, w / 2, by + 34 * S), fill=RED)
    d.rectangle((w / 2, by, w - 40 * S, by + 34 * S), fill=(120, 205, 80))
    d.text((w / 4 + 20 * S, by + 17 * S), 'O', font=PF('bold', 26), fill=(20, 20, 20), anchor='mm')
    d.text((3 * w / 4 - 20 * S, by + 17 * S), 'O', font=PF('bold', 26), fill=(20, 20, 20), anchor='mm')
    a = np.asarray(im).astype(np.float32) / 255
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    glow = 1.04 - 0.12 * (((xx / w - 0.5) * 1.6) ** 2 + ((yy / h - 0.45) * 1.3) ** 2)   # backlight falloff
    a *= glow[..., None]
    a *= (1 + noise(h, w, 2, 5) * 0.01)[..., None]
    return np.clip(a, 0, 1)


def glasses():
    """black acetate glasses lying on the shelf, seen slightly from above (2x, RGBA)"""
    w, h = 300 * S, 104 * S
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    lw, lh = 118 * S, 64 * S
    cx1, cx2, cy = w / 2 - 73 * S, w / 2 + 73 * S, 50 * S
    for cx in (cx1, cx2):                                       # lenses: faint tint
        d.rounded_rectangle((cx - lw / 2, cy - lh / 2, cx + lw / 2, cy + lh / 2), radius=26 * S, fill=(120, 140, 150, 50))
    for sx in (-1, 1):                                          # the folded arms, behind the lenses
        x0 = w / 2 + sx * (73 * S + lw / 2 - 4 * S)
        d.line((x0, cy - 14 * S, w / 2 - sx * 30 * S, cy + 22 * S), fill=(30, 30, 34, 255), width=7 * S)
    for cx in (cx1, cx2):                                       # thick frame
        d.rounded_rectangle((cx - lw / 2, cy - lh / 2, cx + lw / 2, cy + lh / 2), radius=26 * S, outline=(14, 14, 16, 255), width=11 * S)
    d.arc((w / 2 - 24 * S, cy - 28 * S, w / 2 + 24 * S, cy + 8 * S), 200, 340, fill=(14, 14, 16, 255), width=9 * S)
    a = np.asarray(im).astype(np.float32) / 255
    # acetate shine and lens reflections of the lightbox
    hh, ww = a.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    shine = np.exp(-((yy - (cy - lh / 2 + 6 * S)) / (5 * S)) ** 2) * 0.35
    a[..., :3] += shine[..., None] * (a[..., 3:4] > 0.9)
    for cx in (cx1, cx2):
        ref = np.exp(-(((xx - cx + 22 * S) / (28 * S)) ** 2 + ((yy - cy + 9 * S) / (11 * S)) ** 2)) * 0.6
        inside = (np.abs(xx - cx) < lw / 2 - 8 * S) & (np.abs(yy - cy) < lh / 2 - 8 * S)
        a[..., :3] = np.where(inside[..., None], a[..., :3] + ref[..., None], a[..., :3])
        a[..., 3] = np.where(inside, np.maximum(a[..., 3], ref * 0.8 + 0.2), a[..., 3])
    return np.clip(a, 0, 1)


def put(dst, spr, x, y):
    h, w = spr.shape[:2]
    x0, y0 = int(x - w / 2), int(y - h / 2)
    al = spr[..., 3:4]
    reg = dst[y0:y0 + h, x0:x0 + w]
    dst[y0:y0 + h, x0:x0 + w] = reg * (1 - al) + spr[..., :3] * al


def main():
    os.makedirs(OUT, exist_ok=True)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = xs / S, ys / S
    # dark clinic wall, lit by the lightbox
    wall = np.array([0.075, 0.085, 0.09], np.float32)
    img = np.ones((H, W, 3), np.float32) * wall
    img *= (1 + noise(H, W, 3 * S, 2) * 0.05 + noise(H, W, 90 * S, 3) * 0.06)[..., None]
    cxb, cyb = (BX0 + BX1) / 2, (BY0 + BY1) / 2
    dx = np.maximum(np.abs(X - cxb) - (BX1 - BX0) / 2, 0)
    dy = np.maximum(np.abs(Y - cyb) - (BY1 - BY0) / 2, 0)
    dist = np.hypot(dx, dy)
    spill = np.exp(-dist / 150) * 0.42 + np.exp(-dist / 30) * 0.25
    img += spill[..., None] * np.array([0.85, 0.92, 0.9], np.float32)
    img += np.exp(-(((X - 540) / 600) ** 2 + ((Y - 700) / 600) ** 2))[..., None] * np.array([0.04, 0.08, 0.03], np.float32)
    # the box's shadow on the wall (it stands off the wall a little)
    sh = np.zeros((H, W), np.float32)
    cv2.rectangle(sh, ((BX0 + 14) * S, (BY0 + 24) * S), ((BX1 + 14) * S, (BY1 + 30) * S), 1.0, -1)
    img *= (1 - cv2.GaussianBlur(sh, (0, 0), 22 * S) * 0.35)[..., None]
    # brushed aluminium frame
    frame = np.zeros((H, W), np.float32)
    cv2.rectangle(frame, (BX0 * S, BY0 * S), (BX1 * S, BY1 * S), 1.0, -1)
    alu = 0.62 + 0.18 * noise(H, W, 1, 7)[..., None] * 0.4 + 0.12 * np.cos((X - BX0) / 60)[..., None]
    alu = alu * np.array([0.92, 0.94, 0.96], np.float32)
    bevel = np.clip(1.15 - 0.4 * ((Y - BY0) / (BY1 - BY0)), 0.7, 1.15)[..., None]
    img = img * (1 - frame[..., None]) + alu * bevel * frame[..., None]
    panel = chart_panel()
    ph, pw = panel.shape[:2]
    py0, px0 = (BY0 + FR) * S, (BX0 + FR) * S
    img[py0:py0 + ph, px0:px0 + pw] = panel
    # inner lip shadow
    lip = np.zeros((H, W), np.float32)
    cv2.rectangle(lip, (px0, py0), (px0 + pw, py0 + ph), 1.0, 3 * S)
    img *= (1 - cv2.GaussianBlur(lip, (0, 0), 3 * S) * 0.25)[..., None]
    # a small white shelf under the chart
    sy = SHELF_Y * S
    shelf = (Y >= SHELF_Y) & (Y <= SHELF_Y + 22) & (X >= 300) & (X <= 780)
    shelf_top = (Y >= SHELF_Y - 10) & (Y < SHELF_Y) & (X >= 296) & (X <= 784)
    img[shelf] = np.array([0.5, 0.52, 0.52])
    img[shelf_top] = np.array([0.82, 0.84, 0.84])
    ssh = np.zeros((H, W), np.float32)
    cv2.rectangle(ssh, (300 * S, (SHELF_Y + 22) * S), (780 * S, (SHELF_Y + 34) * S), 1.0, -1)
    img *= (1 - cv2.GaussianBlur(ssh, (0, 0), 10 * S) * 0.5)[..., None]
    # the glasses on the shelf, with a contact shadow
    g = glasses()
    gsh = np.zeros((H, W), np.float32)
    cv2.ellipse(gsh, (545 * S, (SHELF_Y - 11) * S), (140 * S, 8 * S), 0, 0, 360, 1.0, -1)
    img *= (1 - cv2.GaussianBlur(gsh, (0, 0), 6 * S) * 0.6)[..., None]
    put(img, g, 540 * S, (SHELF_Y - 37) * S)
    rr = np.hypot(X / 1080 - 0.5, (Y / 1350 - 0.5) * 0.9)
    img *= (1 - 0.45 * np.clip(rr * 1.6 - 0.35, 0, 1) ** 1.5)[..., None]
    img += np.random.default_rng(3).normal(0, 0.008, img.shape[:2])[..., None]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA')

    d = ImageDraw.Draw(im)
    lg = Image.open(LOGO).convert('RGBA')
    lw = 210 * S
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, (60 * S, 56 * S))
    f = PF('black', 58)
    d.text((60 * S, 200 * S), 'If they can’t see you,', font=f, fill=WHITE, anchor='ls')
    l, t_, r, b = d.textbbox((60 * S, 276 * S), 'they can’t choose you.', font=f, anchor='ls')
    pad = 12 * S
    d.rounded_rectangle((l - pad, t_ - pad, r + pad, b + pad), radius=12 * S, fill=LIME)
    d.text((60 * S, 276 * S), 'they can’t choose you.', font=f, fill=INK, anchor='ls')
    d.text((540 * S, 1180 * S), 'Local SEO  ·  A strong Google profile  ·  A website people can find',
           font=PF('sb', 23), fill=(205, 210, 214), anchor='mm')
    bf = PF('black', 34)
    lab = 'Book your free audit'
    tw = bf.getlength(lab)
    bw, bh = int(tw + 140 * S), 84 * S
    bx, by = int(60 * S), 1222 * S
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=bh // 2, fill=LIME)
    d.text((bx + 48 * S, by + bh / 2), lab, font=bf, fill=INK, anchor='lm')
    ax, ay = bx + 48 * S + tw + 26 * S, by + bh / 2
    d.line((ax, ay, ax + 32 * S, ay), fill=INK, width=7 * S)
    d.line((ax + 18 * S, ay - 14 * S, ax + 32 * S, ay, ax + 18 * S, ay + 14 * S), fill=INK, width=7 * S, joint='curve')
    d.text((W - 60 * S, by + bh / 2), 'hulkmarketing.co.uk/audit/', font=PF('bold', 25), fill=WHITE, anchor='rm')
    out = im.convert('RGB').resize((1080, 1350), Image.LANCZOS)
    out.save(f'{OUT}/hulk_the_eye_test.jpg', quality=94)
    out.save(f'{OUT}/hulk_the_eye_test.png')
    print('saved')


if __name__ == '__main__':
    main()
