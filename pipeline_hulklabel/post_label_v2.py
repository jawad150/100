"""Hulk Marketing static post "Business Nutrition Label", design 2 - 1080x1350 (4:5), supersampled 2x.
A bold poster look: lime background with paper grain, and a big printed nutrition-facts sticker as the hero, slightly
turned, with a soft shadow, a gentle curl, a peeled bottom-right corner and a barcode. Classic label typography so it
reads at a glance. Ink headline above, ink CTA pill below, the logo on an ink badge.
-> reel/hulk_marketing/business_nutrition_label/hulk_business_nutrition_label_v2.jpg/.png"""
import os, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = f'{ROOT}/reel/hulk_marketing/business_nutrition_label'
FD = f'{ROOT}/workspace_sol/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
S = 2
W, H = 1080 * S, 1350 * S
INK, LIME, WHITE = (16, 18, 21), (157, 239, 105), (255, 255, 255)


def PF(w, s):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
    return ImageFont.truetype(f'{FD}/Poppins-{names[w]}.ttf', int(s * S))


def noise(h, w, cell, seed):
    r = np.random.default_rng(seed)
    a = r.random((h // max(1, cell) + 2, w // max(1, cell) + 2)).astype(np.float32)
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC) - 0.5


LW, LH = 790, 838          # the sticker (1x)


def sticker():
    w, h = LW * S, LH * S
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=18 * S, fill=(252, 251, 247, 255))
    m = 34 * S
    x0, x1 = m, w - m
    d.rectangle((m - 10 * S, m - 10 * S, w - m + 10 * S, h - m + 10 * S), outline=INK, width=5 * S)
    y = m + 8 * S
    d.text((x0, y), 'Nutrition Facts', font=PF('black', 84), fill=INK, anchor='lt')
    y += 106 * S
    d.line((x0, y, x1, y), fill=INK, width=2 * S)
    y += 12 * S
    d.text((x0, y), 'Hulk Marketing, daily business boost', font=PF('sb', 24), fill=INK, anchor='lt')
    y += 40 * S
    d.text((x0, y), 'Serving size', font=PF('black', 30), fill=INK, anchor='lt')
    d.text((x1, y), '1 local business', font=PF('black', 30), fill=INK, anchor='rt')
    y += 50 * S
    d.rectangle((x0, y, x1, y + 20 * S), fill=INK)
    y += 30 * S
    d.text((x0, y), 'Amount per day', font=PF('bold', 24), fill=INK, anchor='lt')
    d.text((x1, y), '% Daily Value*', font=PF('bold', 24), fill=INK, anchor='rt')
    y += 40 * S
    d.rectangle((x0, y, x1, y + 8 * S), fill=INK)
    rows = [('Google Business Profile', '100%'), ('Fresh 5-star reviews', 'Weekly'), ('Website speed', 'Under 2s'),
            ('Local SEO', 'Daily dose'), ('Wasted ad spend', '0g')]
    y += 8 * S
    for i, (name, val) in enumerate(rows):
        y += 12 * S
        d.text((x0, y), name, font=PF('bold' if i else 'black', 34), fill=INK, anchor='lt')
        d.text((x1, y), val, font=PF('black', 34), fill=INK, anchor='rt')
        y += 48 * S
        d.line((x0, y, x1, y), fill=INK, width=2 * S)
    d.rectangle((x0, y, x1, y + 20 * S), fill=INK)
    y += 34 * S
    d.text((x0, y), 'Contains:', font=PF('black', 24), fill=INK, anchor='lt')
    d.text((x0 + PF('black', 24).getlength('Contains: '), y), 'more calls, more bookings, more customers.', font=PF('sb', 24), fill=INK, anchor='lt')
    y += 44 * S
    f = PF('med', 18)
    d.text((x0, y), '*Based on a business that wants', font=f, fill=(70, 72, 76), anchor='lt')
    d.text((x0, y + 26 * S), 'more customers, less guesswork.', font=f, fill=(70, 72, 76), anchor='lt')
    # barcode
    bx, by, bw, bh = x1 - 300 * S, y - 4 * S, 150 * S, 50 * S
    r = np.random.default_rng(4)
    x = bx
    while x < bx + bw:
        lw_ = int(r.choice([1, 1, 2, 3]) * S * 1.4)
        if r.random() < 0.62:
            d.rectangle((x, by, x + lw_, by + bh), fill=INK)
        x += lw_ + int(S * 1.4)
    a = np.asarray(im).astype(np.float32) / 255
    hh, ww = a.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    shade = 1 + noise(hh, ww, 1, 7) * 0.03 + noise(hh, ww, 70, 8) * 0.04
    shade *= 1.02 - 0.06 * (xx / ww) * 0.6 - 0.05 * (yy / hh)              # gentle curl, lit from the top left
    a[..., :3] *= shade[..., None]
    # peeled bottom-right corner: cut it away; the flap is drawn separately
    cut = 120 * S
    tri = (xx + yy) > (ww + hh - cut)
    a[tri, 3] = 0
    return np.clip(a, 0, 1), cut


def main():
    os.makedirs(OUT, exist_ok=True)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = xs / S, ys / S
    bg = np.ones((H, W, 3), np.float32) * np.array(LIME, np.float32) / 255
    bg *= (1.04 - 0.10 * np.hypot(X / 1080 - 0.35, Y / 1350 - 0.3))[..., None]
    bg *= (1 + noise(H, W, 2 * S, 3) * 0.035 + noise(H, W, 120 * S, 4) * 0.04)[..., None]
    # faint halftone dots in the corners for a printed feel
    dots = ((np.sin(X / 9 * math.pi) * np.sin(Y / 9 * math.pi)) > 0.6).astype(np.float32)
    corner = np.clip(1 - np.hypot(X / 1080 - 1.0, Y / 1350 - 0.0) * 1.8, 0, 1) + np.clip(1 - np.hypot(X / 1080, Y / 1350 - 1.0) * 1.8, 0, 1)
    bg *= (1 - 0.06 * dots * corner)[..., None]
    im = Image.fromarray((np.clip(bg, 0, 1) * 255).astype(np.uint8)).convert('RGBA')

    st, cut = sticker()
    ang = -2.2
    stim = Image.fromarray((st * 255).astype(np.uint8), 'RGBA')
    rot = stim.rotate(ang, resample=Image.BICUBIC, expand=True)
    cx, cy = 540 * S, 776 * S
    px, py = int(cx - rot.width / 2), int(cy - rot.height / 2)
    al = np.asarray(rot)[..., 3].astype(np.float32) / 255
    for off, blur, k in (((14, 22), 26, 0.30), ((3, 5), 5, 0.28)):       # cast and contact shadows
        sh = np.zeros((H, W), np.float32)
        y0, x0 = py + off[1] * S, px + off[0] * S
        sh[y0:y0 + al.shape[0], x0:x0 + al.shape[1]] = al[:H - y0, :W - x0]
        sh = cv2.GaussianBlur(sh, (0, 0), blur * S) * k
        lay = np.zeros((H, W, 4), np.uint8)
        lay[..., :3] = (20, 60, 10)
        lay[..., 3] = (np.clip(sh, 0, 1) * 255).astype(np.uint8)
        im.alpha_composite(Image.fromarray(lay, 'RGBA'))
    im.alpha_composite(rot, (px, py))
    # the peeled flap: a curled triangle folded back from the corner
    w, h = LW * S, LH * S
    c, s_ = math.cos(math.radians(-ang)), math.sin(math.radians(-ang))
    def to_canvas(u, v):
        u -= w / 2
        v -= h / 2
        return (cx + u * c - v * s_, cy + u * s_ + v * c)
    A, B = to_canvas(w - cut, h), to_canvas(w, h - cut)
    mid = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    corner_pt = to_canvas(w, h)
    fold = (2 * mid[0] - corner_pt[0] - 18 * S, 2 * mid[1] - corner_pt[1] - 18 * S)
    flap = Image.new('RGBA', im.size, (0, 0, 0, 0))
    fd = ImageDraw.Draw(flap)
    fd.polygon([A, B, fold], fill=(232, 230, 224, 255))
    shf = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shf).polygon([A, B, (fold[0] - 8 * S, fold[1] - 8 * S)], fill=(20, 60, 10, 110))
    im.alpha_composite(shf.filter(ImageFilter.GaussianBlur(10 * S)))
    fa = np.asarray(flap).astype(np.float32)
    msk = fa[..., 3] > 0
    gx = (X - mid[0] / S) * 0 + np.clip(np.hypot(X * S - fold[0], Y * S - fold[1]) / (cut * 0.9), 0, 1)
    fa[..., :3] *= (0.82 + 0.18 * gx)[..., None]
    im.alpha_composite(Image.fromarray(np.clip(fa, 0, 255).astype(np.uint8), 'RGBA'))
    # the logo on an ink badge
    d = ImageDraw.Draw(im)
    lg = Image.open(LOGO).convert('RGBA')
    lw = 230 * S
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    d.rounded_rectangle((60 * S, 52 * S, 60 * S + lw + 44 * S, 52 * S + lg.height + 30 * S), radius=14 * S, fill=INK)
    im.alpha_composite(lg, (82 * S, 67 * S))
    # headline
    f = PF('black', 64)
    d.text((60 * S, 214 * S), 'Is your business getting', font=f, fill=INK, anchor='ls')
    d.text((60 * S, 292 * S), 'its daily boost?', font=f, fill=INK, anchor='ls')
    tw = f.getlength('its daily boost?')
    d.line((62 * S, 306 * S, 60 * S + tw, 306 * S), fill=WHITE, width=10 * S)
    # CTA
    bf = PF('black', 38)
    lab_ = 'Get your free audit'
    tw = bf.getlength(lab_)
    bw, bh = int(tw + 150 * S), 92 * S
    bx, by = int(60 * S), 1214 * S
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=bh // 2, fill=INK)
    d.text((bx + 52 * S, by + bh / 2), lab_, font=bf, fill=LIME, anchor='lm')
    ax, ay = bx + 52 * S + tw + 28 * S, by + bh / 2
    d.line((ax, ay, ax + 36 * S, ay), fill=LIME, width=8 * S)
    d.line((ax + 20 * S, ay - 16 * S, ax + 36 * S, ay, ax + 20 * S, ay + 16 * S), fill=LIME, width=8 * S, joint='curve')
    d.text((W - 60 * S, by + bh / 2), 'hulkmarketing.co.uk/audit/', font=PF('bold', 26), fill=INK, anchor='rm')
    out = im.convert('RGB').resize((1080, 1350), Image.LANCZOS)
    out.save(f'{OUT}/hulk_business_nutrition_label_v2.jpg', quality=94)
    out.save(f'{OUT}/hulk_business_nutrition_label_v2.png')
    print('saved')


if __name__ == '__main__':
    main()
