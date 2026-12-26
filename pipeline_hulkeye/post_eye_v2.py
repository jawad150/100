"""Hulk Marketing static post "The Eye Test", v2 (art-directed) - 1080x1350 (4:5), supersampled 2x.
A printed Snellen-style chart on matte paper in a slim black frame, hung on a dark plaster wall under one soft key light
from the top left, with a natural cast shadow. True progressive sizing: CAN / YOUR / CUSTOMERS / SEE YOUR / BUSINESS
shrink by a steady step, the punchline "ON PAGE 2 OF GOOGLE?" sits on the chart's red line in red, and three tiny
rows of letters below complete the chart. Row numbers and acuity ratios in fine grey. A calm grid: logo top left,
the chart as the hero, a two-line headline, a small CTA and the address on one baseline.
-> reel/hulk_marketing/the_eye_test/hulk_the_eye_test_v2.jpg/.png"""
import os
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
CHART_RED = (196, 38, 36)
M = 72                                        # outer margin (1x)
FX0, FY0, FX1, FY1 = 250, 150, 830, 912       # frame (1x)
FW = 12                                       # frame width


def PF(w, s):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
    return ImageFont.truetype(f'{FD}/Poppins-{names[w]}.ttf', int(s * S))


def noise(h, w, cell, seed):
    r = np.random.default_rng(seed)
    a = r.random((h // max(1, cell) + 2, w // max(1, cell) + 2)).astype(np.float32)
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC) - 0.5


def spaced(d, cx, y, txt, font, fill, track):
    """centre a line with letter tracking (Snellen letters are evenly spaced)"""
    widths = [font.getlength(c) for c in txt]
    tw = sum(widths) + track * (len(txt) - 1)
    x = cx - tw / 2
    for c, w_ in zip(txt, widths):
        d.text((x, y), c, font=font, fill=fill, anchor='ls')
        x += w_ + track
    return tw


def fit(txt, cap, track_k, maxw):
    """the font and tracking that fit a line inside the chart's margins: tighten the tracking first, then the size"""
    while True:
        f = PF('sb', cap / 0.72)
        tr = cap * track_k * S
        tw = sum(f.getlength(c) for c in txt) + tr * (len(txt) - 1)
        if tw <= maxw:
            return f, tr
        if track_k > 0.2:
            track_k -= 0.02
        else:
            cap -= 1


def chart():
    w, h = (FX1 - FX0 - 2 * FW) * S, (FY1 - FY0 - 2 * FW) * S
    paper = (247, 245, 239)
    im = Image.new('RGB', (w, h), paper)
    d = ImageDraw.Draw(im)
    cx = w / 2
    # rows: text, cap height (1x), acuity ratio; each step about 0.72 of the one above
    rows = [('CAN', 104, '6/60'), ('YOUR', 74, '6/36'), ('CUSTOMERS', 44, '6/24'), ('SEE YOUR', 36, '6/18'),
            ('BUSINESS', 28, '6/12')]
    y = 64 * S
    ink = (22, 22, 24)
    grey = (150, 148, 142)
    for i, (txt, cap, ratio) in enumerate(rows):
        f, tr = fit(txt, cap, 0.30, w - 2 * 78 * S)        # one proportional spacing for every row, like a real chart
        y += int(cap * S)
        spaced(d, cx, y, txt, f, ink, tr)
        d.text((30 * S, y - cap * S / 2), str(i + 1), font=PF('reg', 15), fill=grey, anchor='lm')
        d.text((w - 30 * S, y - cap * S / 2), ratio, font=PF('reg', 15), fill=grey, anchor='rm')
        y += int(max(18, cap * 0.62) * S)
    # the punchline on the chart's red line
    cap = 22
    y += int(cap * S) + 10 * S
    f, tr = fit('ON PAGE 2 OF GOOGLE?', cap, 0.30, w - 2 * 78 * S)
    tw = spaced(d, cx, y, 'ON PAGE 2 OF GOOGLE?', f, CHART_RED, tr)
    d.line((cx - tw / 2 - 18 * S, y + 14 * S, cx + tw / 2 + 18 * S, y + 14 * S), fill=CHART_RED, width=2 * S)
    d.text((30 * S, y - cap * S / 2), '6', font=PF('reg', 15), fill=grey, anchor='lm')
    d.text((w - 30 * S, y - cap * S / 2), '6/9', font=PF('reg', 15), fill=grey, anchor='rm')
    y += 30 * S
    # three tiny rows complete the chart
    rng = np.random.default_rng(11)
    letters = 'CDEFHKNOPRSUVZ'
    for j, cap in enumerate((14, 10, 7)):
        y += int(cap * S) + 16 * S
        n = 7 + j * 2
        txt = ''.join(rng.choice(list(letters), n))
        spaced(d, cx, y, txt, PF('sb', cap / 0.72), ink, cap * 0.30 * S)
        d.text((30 * S, y - cap * S / 2), str(7 + j), font=PF('reg', 13), fill=grey, anchor='lm')
        d.text((w - 30 * S, y - cap * S / 2), ['6/6', '6/5', '6/4'][j], font=PF('reg', 13), fill=grey, anchor='rm')
        if j == 0:
            d.line((cx - 150 * S, y + 10 * S, cx + 150 * S, y + 10 * S), fill=(46, 140, 70), width=2 * S)
    # small print at the foot, like a real chart
    d.text((cx, h - 30 * S), 'VIEW FROM 6 METRES', font=PF('med', 12), fill=grey, anchor='ms')
    a = np.asarray(im).astype(np.float32) / 255
    hh, ww = a.shape[:2]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    light = 1.03 - 0.07 * (xx / ww) - 0.06 * (yy / hh)        # the key light from the top left
    a *= light[..., None]
    a *= (1 + noise(hh, ww, 1, 3) * 0.018 + noise(hh, ww, 40, 4) * 0.012)[..., None]
    return np.clip(a, 0, 1)


def main():
    os.makedirs(OUT, exist_ok=True)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = xs / S, ys / S
    # dark plaster wall under one soft key light from the top left
    img = np.ones((H, W, 3), np.float32) * np.array([0.085, 0.092, 0.098], np.float32)
    key = np.exp(-(((X - 420) / 720) ** 2 + ((Y - 380) / 760) ** 2))
    img *= (0.78 + 0.42 * key)[..., None]
    img *= (1 + noise(H, W, 2 * S, 7) * 0.035 + noise(H, W, 60 * S, 8) * 0.03)[..., None]
    # the frame's shadow: soft, offset down and to the right, away from the key light
    sh = np.zeros((H, W), np.float32)
    cv2.rectangle(sh, ((FX0 + 10) * S, (FY0 + 16) * S), ((FX1 + 10) * S, (FY1 + 20) * S), 1.0, -1)
    img *= (1 - cv2.GaussianBlur(sh, (0, 0), 18 * S) * 0.38)[..., None]
    con = np.zeros((H, W), np.float32)
    cv2.rectangle(con, ((FX0 + 2) * S, (FY0 + 3) * S), ((FX1 + 2) * S, (FY1 + 4) * S), 1.0, -1)
    img *= (1 - cv2.GaussianBlur(con, (0, 0), 3 * S) * 0.35)[..., None]
    # slim black frame with a fine highlight on its top and left edges
    fr = (X >= FX0) & (X <= FX1) & (Y >= FY0) & (Y <= FY1)
    img[fr] = np.array([0.055, 0.057, 0.06])
    hi = fr & (((Y - FY0) < 1.2) | ((X - FX0) < 1.2))
    img[hi] = np.array([0.32, 0.33, 0.34])
    p = chart()
    ph, pw = p.shape[:2]
    py0, px0 = (FY0 + FW) * S, (FX0 + FW) * S
    img[py0:py0 + ph, px0:px0 + pw] = p
    lip = np.zeros((H, W), np.float32)                         # the frame's inner lip shades the paper edge
    cv2.rectangle(lip, (px0, py0), (px0 + pw, py0 + ph), 1.0, 2 * S)
    img *= (1 - cv2.GaussianBlur(lip, (0, 0), 2.5 * S) * 0.3)[..., None]
    rr = np.hypot(X / 1080 - 0.45, (Y / 1350 - 0.45) * 0.9)
    img *= (1 - 0.35 * np.clip(rr * 1.5 - 0.35, 0, 1) ** 1.6)[..., None]
    img += np.random.default_rng(5).normal(0, 0.006, img.shape[:2])[..., None]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA')

    d = ImageDraw.Draw(im)
    lg = Image.open(LOGO).convert('RGBA')
    lw = 168 * S
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, (M * S, 66 * S))
    # headline on the grid: two lines, the second in lime
    f = PF('bold', 50)
    d.text((M * S, 1028 * S), 'If they can’t see you,', font=f, fill=WHITE, anchor='ls')
    d.text((M * S, 1092 * S), 'they can’t choose you.', font=f, fill=LIME, anchor='ls')
    d.text((M * S, 1140 * S), 'Local SEO and a Google profile that put you on page one.', font=PF('reg', 23),
           fill=(168, 174, 178), anchor='ls')
    # a fine rule and a small CTA on one baseline with the address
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
    out.save(f'{OUT}/hulk_the_eye_test_v2.jpg', quality=95)
    out.save(f'{OUT}/hulk_the_eye_test_v2.png')
    print('saved')


if __name__ == '__main__':
    main()
