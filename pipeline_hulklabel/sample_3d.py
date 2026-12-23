"""Hulk "Business Nutrition Label", 3D sample - 1080x1350, supersampled 2x.
The label as a thick card floating in perspective (homography, extruded edge, cast shadow on a lime grid floor) with
glossy extruded 3D icons around it: a gold review star, a map pin, a speed bolt and a chat bubble.
-> reel/hulk_marketing/business_nutrition_label/samples/sample_3D.jpg"""
import os, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = f'{ROOT}/reel/hulk_marketing/business_nutrition_label/samples'
FD = f'{ROOT}/workspace_sol/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
S = 2
W, H = 1080 * S, 1350 * S
INK, LIME, WHITE = (16, 18, 21), (157, 239, 105), (255, 255, 255)
LIGHT = np.array([-0.45, -0.6, 0.66], np.float32)
LIGHT /= np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1], np.float32)
HALF /= np.linalg.norm(HALF)
ROWS = [('Google Business Profile', '100%'), ('Fresh 5-star reviews', 'Weekly'), ('Website speed', 'Under 2s'),
        ('Local SEO', 'Daily dose'), ('Wasted ad spend', '0g')]


def PF(w, s):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium'}
    return ImageFont.truetype(f'{FD}/Poppins-{names[w]}.ttf', int(s * S))


def flat_label():
    w, h = 720 * S, 760 * S
    im = Image.new('RGB', (w, h), (252, 252, 248))
    d = ImageDraw.Draw(im)
    m = 30 * S
    d.rectangle((m - 12 * S, m - 12 * S, w - m + 12 * S, h - m + 12 * S), outline=INK, width=5 * S)
    a, b = m, w - m
    y = m + 6 * S
    d.text((a, y), 'Nutrition Facts', font=PF('black', 74), fill=INK, anchor='lt')
    y += 94 * S
    d.line((a, y, b, y), fill=INK, width=2 * S)
    y += 12 * S
    d.text((a, y), 'Serving size', font=PF('black', 28), fill=INK, anchor='lt')
    d.text((b, y), '1 local business', font=PF('black', 28), fill=INK, anchor='rt')
    y += 44 * S
    d.rectangle((a, y, b, y + 16 * S), fill=INK)
    y += 24 * S
    d.text((a, y), 'Amount per day', font=PF('bold', 22), fill=INK, anchor='lt')
    y += 34 * S
    d.rectangle((a, y, b, y + 7 * S), fill=INK)
    y += 7 * S
    for n, v in ROWS:
        y += 12 * S
        fv = PF('black', 32)
        tw = fv.getlength(v)
        d.rounded_rectangle((b - tw - 10 * S, y - 2 * S, b + 6 * S, y + 42 * S), radius=6 * S, fill=LIME)
        d.text((a, y), n, font=PF('bold', 32), fill=INK, anchor='lt')
        d.text((b, y), v, font=fv, fill=INK, anchor='rt')
        y += 48 * S
        d.line((a, y, b, y), fill=INK, width=2 * S)
    d.rectangle((a, y, b, y + 16 * S), fill=INK)
    y += 28 * S
    d.text((a, y), 'Contains: more calls, more bookings,', font=PF('sb', 25), fill=INK, anchor='lt')
    d.text((a, y + 34 * S), 'more customers.', font=PF('sb', 25), fill=INK, anchor='lt')
    return np.asarray(im).astype(np.float32) / 255


def extrude_icon(mask, col, depth=16, spec=0.7):
    """a glossy extruded 3D shape from a 0..1 mask (2x pixels): side walls, a rounded bevelled face, specular"""
    col = np.array(col, np.float32) / 255
    h, w = mask.shape
    pad = depth * S + 40
    m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    m[pad:pad + h, pad:pad + w] = mask
    out = np.zeros(m.shape + (4,), np.float32)
    for k in range(depth * S, 0, -1):                                     # side walls, down and to the right
        sm = np.roll(np.roll(m, int(k * 0.6), 1), k, 0)
        shade = 0.38 + 0.18 * (1 - k / (depth * S))
        out[..., :3] = out[..., :3] * (1 - sm[..., None]) + col * shade * sm[..., None]
        out[..., 3] = np.maximum(out[..., 3], sm)
    hgt = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)), (0, 0), 6 * S)
    gy, gx = np.gradient(hgt)
    N = np.dstack([-gx * 10 * S, -gy * 10 * S, np.ones_like(m)])
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    dif = np.clip((N * LIGHT).sum(2), 0, 1)
    sp = np.clip((N * HALF).sum(2), 0, 1) ** 40 * spec
    face = col * (0.40 + 0.75 * dif)[..., None] + sp[..., None]
    out[..., :3] = out[..., :3] * (1 - m[..., None]) + face * m[..., None]
    out[..., 3] = np.maximum(out[..., 3], m)
    return np.clip(out, 0, 1)


def shape(kind, size):
    n = int(size * S)
    im = Image.new('L', (n, n), 0)
    d = ImageDraw.Draw(im)
    c = n / 2
    if kind == 'star':
        pts = []
        for k in range(10):
            r = c * (0.98 if k % 2 == 0 else 0.42)
            a = -math.pi / 2 + k * math.pi / 5
            pts.append((c + r * math.cos(a), c + r * math.sin(a)))
        d.polygon(pts, fill=255)
    elif kind == 'pin':
        d.ellipse((n * 0.14, n * 0.02, n * 0.86, n * 0.74), fill=255)
        d.polygon([(n * 0.2, n * 0.52), (n * 0.8, n * 0.52), (c, n * 0.98)], fill=255)
        d.ellipse((n * 0.36, n * 0.22, n * 0.64, n * 0.50), fill=0)
    elif kind == 'bolt':
        d.polygon([(n * 0.58, 0), (n * 0.16, n * 0.56), (n * 0.46, n * 0.56), (n * 0.34, n), (n * 0.86, n * 0.38),
                   (n * 0.54, n * 0.38)], fill=255)
    elif kind == 'chat':
        d.rounded_rectangle((0, n * 0.08, n, n * 0.72), radius=int(n * 0.2), fill=255)
        d.polygon([(n * 0.2, n * 0.66), (n * 0.16, n * 0.96), (n * 0.48, n * 0.70)], fill=255)
        for k in range(3):
            x = n * (0.28 + k * 0.22)
            d.ellipse((x - n * 0.07, n * 0.33, x + n * 0.07, n * 0.47), fill=0)
    return cv2.GaussianBlur(np.asarray(im).astype(np.float32) / 255, (0, 0), 0.8)


def put(dst, spr, cx, cy, ang=0, alpha=1.0):
    if ang:
        h, w = spr.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0)
        spr = cv2.warpAffine(spr, M, (w, h))
    h, w = spr.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    sx0, sy0 = max(0, -x0), max(0, -y0)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    s = spr[sy0:sy0 + Y1 - Y0, sx0:sx0 + X1 - X0]
    a = s[..., 3:4] * alpha
    dst[Y0:Y1, X0:X1] = dst[Y0:Y1, X0:X1] * (1 - a) + s[..., :3] * a


def soft_shadow(dst, alpha_full, off, blur, k):
    sh = np.roll(np.roll(alpha_full, off[1], 0), off[0], 1)
    sh = cv2.GaussianBlur(sh, (0, 0), blur) * k
    dst *= (1 - sh[..., None])


def main():
    os.makedirs(OUT, exist_ok=True)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = xs / S, ys / S
    img = np.ones((H, W, 3), np.float32) * np.array(INK, np.float32) / 255
    img += np.exp(-(((X - 540) / 560) ** 2 + ((Y - 700) / 460) ** 2))[..., None] * np.array([0.22, 0.36, 0.15], np.float32)
    # a perspective grid floor
    hor = 1050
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

    # the label card in perspective, with thickness
    lab = flat_label()
    lh, lw = lab.shape[:2]
    dst = np.float32([(250, 372), (842, 420), (826, 1020), (232, 1048)]) * S
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (lw, 0), (lw, lh), (0, lh)]), dst)
    face = cv2.warpPerspective(lab, M, (W, H), flags=cv2.INTER_LINEAR)
    fm = cv2.warpPerspective(np.ones((lh, lw), np.float32), M, (W, H), flags=cv2.INTER_LINEAR)
    card = np.zeros((H, W), np.float32)
    for k in range(22 * S, 0, -1):
        card = np.maximum(card, np.roll(np.roll(fm, k, 0), int(k * 0.55), 1))
    full = np.maximum(card, fm)
    floor_sh = np.zeros((H, W), np.float32)                                  # shadow on the floor, far below
    cv2.ellipse(floor_sh, (int(560 * S), int(1170 * S)), (int(330 * S), int(46 * S)), -2, 0, 360, 1.0, -1)
    img *= (1 - cv2.GaussianBlur(floor_sh, (0, 0), 30 * S) * 0.7)[..., None]
    side_col = np.array([0.42, 0.66, 0.30], np.float32)
    img = img * (1 - card[..., None]) + side_col * card[..., None]
    shade = 1.04 - 0.10 * ((X - 250) / 600)[..., None]
    img = img * (1 - fm[..., None]) + np.clip(face * shade, 0, 1) * fm[..., None]
    sheen = np.exp(-(((X - 300) * 0.7 + (Y - 420)) / 120) ** 2) * fm * 0.10
    img += sheen[..., None]

    # glossy 3D icons
    icons = [('star', (255, 196, 40), 180, 175, 430, -12), ('pin', (240, 70, 70), 170, 905, 520, 10),
             ('bolt', LIME, 190, 930, 1010, 14), ('chat', (250, 250, 250), 170, 170, 1060, -8)]
    for kind, col, size, cx, cy, ang in icons:
        spr = extrude_icon(shape(kind, size), col, 14)
        a_full = np.zeros((H, W), np.float32)
        tmp = np.zeros((H, W, 3), np.float32)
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
    im.convert('RGB').resize((1080, 1350), Image.LANCZOS).save(f'{OUT}/sample_3D.jpg', quality=92)
    print('saved')


if __name__ == '__main__':
    main()
