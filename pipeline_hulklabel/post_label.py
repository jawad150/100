"""Hulk Marketing static post "Business Nutrition Label" - 1080x1350 (4:5), built in code (supersampled 2x).
A glossy white supplement tub with a lime lid on a dark studio set with a lime glow. The label wraps around the
curved tub (true cylinder mapping, lit from the top left with a lime rim light): the Hulk logo, "DAILY BUSINESS BOOST"
and a classic Nutrition Facts panel. Capsules on the glossy floor, a soft shadow and a faded reflection.
Headline "Is your business getting its daily boost?" and the free-audit CTA.
-> reel/hulk_marketing/business_nutrition_label/hulk_business_nutrition_label.jpg/.png"""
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


# ------------------------------------------------------------------ geometry of the tub (1x units)
CX = 540
R = 360                     # body radius
RL = 372                    # lid radius
KY = 0.13                   # how much of the top we see (ellipse ry = R * KY)
LID_TOP, BODY_TOP, BODY_BOT = 356, 470, 1058
LABEL_TOP, LABEL_BOT = 490, 1044
LW = int(math.pi * R)       # flat label width = half the circumference
LH = LABEL_BOT - LABEL_TOP


def label_flat():
    """the label as a flat sheet (2x), to be wrapped round the tub"""
    w, h = LW * S, LH * S
    im = Image.new('RGB', (w, h), LIME)
    d = ImageDraw.Draw(im)
    g = np.linspace(1.04, 0.94, h)[:, None, None]
    im = Image.fromarray(np.clip(np.asarray(im).astype(np.float32) * g, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    cx = w / 2
    d.rectangle((0, 0, w, 74 * S), fill=INK)
    lg = Image.open(LOGO).convert('RGBA')
    lw = 300 * S
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    im.paste(lg, (int(cx - lw / 2), int(37 * S - lg.height / 2)), lg)
    d.text((cx, 110 * S), 'DAILY BUSINESS BOOST', font=PF('black', 40), fill=INK, anchor='mm')
    d.text((cx, 144 * S), 'Growth formula for local businesses', font=PF('sb', 19), fill=(40, 70, 30), anchor='mm')
    # side copy that wraps round the curve
    for sx in (-1, 1):
        x = cx + sx * 395 * S
        d.text((x, 250 * S), '100%', font=PF('black', 40), fill=INK, anchor='mm')
        d.text((x, 288 * S), 'NO FLUFF', font=PF('xb', 22), fill=INK, anchor='mm')
        d.text((x, 360 * S), 'Results', font=PF('black', 30), fill=INK, anchor='mm')
        d.text((x, 392 * S), 'you can track', font=PF('sb', 20), fill=INK, anchor='mm')
    # the nutrition facts panel
    pw, px0, py0 = 470 * S, cx - 235 * S, 166 * S
    py1 = h - 14 * S
    d.rectangle((px0, py0, px0 + pw, py1), fill=WHITE, outline=INK, width=4 * S)
    x0, x1 = px0 + 18 * S, px0 + pw - 18 * S
    y = py0 + 10 * S
    d.text((x0, y), 'Nutrition Facts', font=PF('black', 38), fill=INK, anchor='lt')
    y += 48 * S
    d.line((x0, y, x1, y), fill=INK, width=2 * S)
    y += 8 * S
    d.text((x0, y), 'Serving size', font=PF('bold', 19), fill=INK, anchor='lt')
    d.text((x1, y), '1 local business', font=PF('bold', 19), fill=INK, anchor='rt')
    y += 28 * S
    d.rectangle((x0, y, x1, y + 9 * S), fill=INK)
    y += 14 * S
    d.text((x0, y), 'Amount per day', font=PF('xb', 16), fill=INK, anchor='lt')
    y += 24 * S
    d.line((x0, y, x1, y), fill=INK, width=3 * S)
    rows = [('Google Business Profile', '100%'), ('Fresh 5-star reviews', 'Weekly'), ('Website speed', 'Under 2s'),
            ('Local SEO', 'Daily dose'), ('Wasted ad spend', '0g')]
    for name, val in rows:
        y += 7 * S
        d.text((x0, y), name, font=PF('sb', 20), fill=INK, anchor='lt')
        d.text((x1, y), val, font=PF('black', 20), fill=INK, anchor='rt')
        y += 30 * S
        d.line((x0, y, x1, y), fill=INK, width=1 * S)
    y += 2 * S
    d.rectangle((x0, y, x1, y + 6 * S), fill=INK)
    y += 12 * S
    d.text((x0, y), 'Contains: more calls, more bookings,', font=PF('med', 16), fill=INK, anchor='lt')
    d.text((x0, y + 22 * S), 'more customers.', font=PF('med', 16), fill=INK, anchor='lt')
    a = np.asarray(im).astype(np.float32) / 255
    a *= (1 + noise(h, w, 2, 5) * 0.02)[..., None]
    return a


def lid_flat():
    w, h = int(math.pi * RL) * S, (BODY_TOP - LID_TOP) * S
    x = np.arange(w, dtype=np.float32)
    ridge = 0.86 + 0.14 * (0.5 + 0.5 * np.cos(x / (6 * S) * 2 * np.pi))
    a = np.ones((h, w, 3), np.float32) * np.array(LIME, np.float32) / 255 * 0.92
    a *= ridge[None, :, None]
    yy = np.linspace(0, 1, h)[:, None, None]
    a *= 1.05 - 0.15 * yy
    a[: 6 * S] *= 1.08
    a[-10 * S:] *= 0.7
    return np.clip(a, 0, 1)


def shade_cyl(theta, base_spec=0.6, rim=0.5):
    """diffuse from the top left, a soft studio highlight and a lime rim on the right"""
    dif = 0.42 + 0.58 * np.clip(np.cos(theta + 0.55), 0, 1)
    spec = np.exp(-((theta + 0.62) / 0.10) ** 2) * base_spec + np.exp(-((theta - 0.25) / 0.05) ** 2) * base_spec * 0.25
    rimm = np.exp(-((theta - 1.38) / 0.16) ** 2) * rim
    return dif, spec, rimm


def wrap(img, R_, y_top, y_bot, tex_top, tex_h, dst, mask_dst, plastic=False):
    """map a flat texture round a cylinder of radius R_ seen slightly from above"""
    hh, ww = img.shape[:2]
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = xs / S - CX
    inside = np.abs(dx) < R_
    theta = np.arcsin(np.clip(dx / R_, -0.9999, 0.9999))
    curve = R_ * KY * np.cos(theta)
    yt = y_top + curve
    yb = y_bot + curve
    m = inside & (ys / S >= yt) & (ys / S < yb)
    u = (R_ * theta) * S + ww / 2
    v = (ys / S - (tex_top + curve)) * S
    mapx, mapy = u.astype(np.float32), v.astype(np.float32)
    tex = cv2.remap(img, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(-1, -1, -1))
    has = (tex[..., 0] >= 0) & m
    dif, spec, rim = shade_cyl(theta)
    col = np.clip(tex, 0, 1) * dif[..., None] + spec[..., None] * 0.9 + rim[..., None] * np.array(LIME, np.float32) / 255
    edge = np.clip((R_ - np.abs(dx)) / 2.0, 0, 1)                       # anti-aliased silhouette
    vv = np.clip(np.minimum(ys / S - yt, yb - ys / S) / 0.8, 0, 1)
    al = (has * edge * vv)[..., None]
    dst[:] = dst * (1 - al) + col * al
    mask_dst[:] = np.maximum(mask_dst, al[..., 0])


def main():
    os.makedirs(OUT, exist_ok=True)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = xs / S, ys / S
    # studio: ink backdrop, lime glow behind the tub, glossy floor from y=1010
    bg = np.ones((H, W, 3), np.float32) * np.array(INK, np.float32) / 255
    glow = np.exp(-(((X - CX) / 520) ** 2 + ((Y - 640) / 430) ** 2))
    bg += glow[..., None] * np.array([0.20, 0.32, 0.14], np.float32)
    floor_y = 1010
    fl = Y > floor_y
    bg[fl] *= 0.78
    bg += (np.exp(-((Y - floor_y) / 6) ** 2) * 0.05)[..., None]
    bg *= (1 + noise(H, W, 3 * S, 9) * 0.03)[..., None]
    rr = np.hypot(X / 1080 - 0.5, (Y / 1350 - 0.45) * 0.9)
    bg *= (1 - 0.45 * np.clip(rr * 1.6 - 0.3, 0, 1) ** 1.4)[..., None]

    tub = np.zeros_like(bg)
    tm = np.zeros((H, W), np.float32)
    white_body = np.ones(((BODY_BOT - BODY_TOP) * S, int(math.pi * R) * S, 3), np.float32) * 0.96
    wrap(white_body, R, BODY_TOP, BODY_BOT, BODY_TOP, BODY_BOT - BODY_TOP, tub, tm)
    lab = label_flat()
    wrap(lab, R + 0.5, LABEL_TOP, LABEL_BOT, LABEL_TOP, LH, tub, tm)
    wrap(lid_flat(), RL, LID_TOP, BODY_TOP, LID_TOP, BODY_TOP - LID_TOP, tub, tm)
    # the lid top: a lime ellipse with a soft highlight
    top = np.zeros((H, W), np.float32)
    cv2.ellipse(top, (CX * S, LID_TOP * S), (RL * S, int(RL * KY * S)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    top = cv2.GaussianBlur(top, (0, 0), 0.8)
    tcol = np.array(LIME, np.float32) / 255 * (1.0 - 0.15 * ((X - CX) / RL))[..., None]
    tcol += (np.exp(-(((X - CX + 140) / 160) ** 2 + ((Y - LID_TOP + 6) / 18) ** 2)) * 0.25)[..., None]
    ring = np.zeros((H, W), np.float32)
    cv2.ellipse(ring, (CX * S, LID_TOP * S), ((RL - 18) * S, int((RL - 18) * KY * S)), 0, 0, 360, 1.0, 2 * S, cv2.LINE_AA)
    tcol *= (1 - 0.18 * ring)[..., None]
    tub = tub * (1 - top[..., None]) + tcol * top[..., None]
    tm = np.maximum(tm, top)
    # a dark seam where the lid meets the body
    seam = np.zeros((H, W), np.float32)
    cv2.ellipse(seam, (CX * S, BODY_TOP * S), (R * S, int(R * KY * S)), 0, 0, 180, 1.0, 3 * S, cv2.LINE_AA)
    tub *= (1 - 0.6 * cv2.GaussianBlur(seam, (0, 0), 1.2))[..., None]

    # shadow and reflection on the floor
    base_y = BODY_BOT + R * KY
    sh = np.zeros((H, W), np.float32)
    cv2.ellipse(sh, (int((CX + 30) * S), int((base_y - 8) * S)), (int(R * 1.05 * S), int(48 * S)), 0, 0, 360, 1.0, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), 26 * S)
    img = bg * (1 - 0.65 * sh[..., None])
    refl = np.flipud(tub)
    refm = np.flipud(tm)
    shift = int((2 * base_y - 1350 - 2) * S)
    refl = np.roll(refl, shift, 0)
    refm = np.roll(refm, shift, 0)
    fade = np.clip(1 - (Y - base_y) / 260, 0, 1) ** 2 * (Y > base_y - 40)
    refl = cv2.GaussianBlur(refl, (0, 0), 3 * S)
    ra = (refm * fade * 0.16)[..., None]
    img = img * (1 - ra) + refl * ra
    img = img * (1 - tm[..., None]) + tub * tm[..., None]

    # capsules on the floor
    def capsule(cx, cy, L, r, ang, half_col):
        m1 = np.zeros((H, W), np.float32)
        m2 = np.zeros((H, W), np.float32)
        c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        p0 = (cx - c * L / 2, cy - s_ * L / 2)
        p1 = (cx + c * L / 2, cy + s_ * L / 2)
        pm = (cx, cy)
        cv2.line(m1, (int(p0[0] * S), int(p0[1] * S)), (int(pm[0] * S), int(pm[1] * S)), 1.0, int(2 * r * S), cv2.LINE_AA)
        cv2.line(m2, (int(pm[0] * S), int(pm[1] * S)), (int(p1[0] * S), int(p1[1] * S)), 1.0, int(2 * r * S), cv2.LINE_AA)
        shm = cv2.GaussianBlur(np.maximum(m1, m2), (0, 0), 6 * S)
        shm = np.roll(np.roll(shm, 8 * S, 0), 10 * S, 1)
        nonlocal_img[0] *= (1 - 0.5 * shm[..., None])
        # cylinder shading across the capsule
        dxp = (X - cx) * (-s_) + (Y - cy) * c
        tcap = np.clip(dxp / r, -1, 1)
        dif = 0.45 + 0.55 * np.clip(np.cos(np.arcsin(tcap) + 0.6), 0, 1)
        spec = np.exp(-((tcap + 0.45) / 0.14) ** 2) * 0.7
        for mm, colr in ((m1, half_col), (m2, (245, 245, 240))):
            col = np.array(colr, np.float32)[None, None, :] / 255 * dif[..., None] + spec[..., None]
            nonlocal_img[0] = nonlocal_img[0] * (1 - mm[..., None]) + col * mm[..., None]
    nonlocal_img = [img]
    for cx_, cy_, ang in ((200, 1122, -18), (276, 1152, 24), (862, 1134, 12), (934, 1104, -30)):
        capsule(cx_, cy_, 74, 17, ang, LIME)
    img = nonlocal_img[0]
    img += np.random.default_rng(3).normal(0, 0.008, img.shape[:2])[..., None]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA')

    # ---------------------------------------------------------------- type
    d = ImageDraw.Draw(im)
    lg = Image.open(LOGO).convert('RGBA')
    lw = 230 * S
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, (60 * S, 54 * S))
    f = PF('black', 66)
    def hl_line(y, parts):
        x = 60 * S
        for txt, hi in parts:
            tw = f.getlength(txt)
            if hi:
                d.rounded_rectangle((x - 8 * S, y - 50 * S, x + tw + 8 * S, y + 16 * S), radius=10 * S, fill=LIME)
            d.text((x, y), txt, font=f, fill=INK if hi else WHITE, anchor='ls')
            x += tw
    hl_line(206 * S, [('Is your business getting', False)])
    hl_line(290 * S, [('its ', False), ('daily boost?', True)])
    # CTA
    bf = PF('black', 40)
    lab_ = 'Get your free audit'
    tw = bf.getlength(lab_)
    bw, bh = int(tw + 150 * S), 96 * S
    bx, by = int(W / 2 - bw / 2), 1176 * S
    shl = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shl).rounded_rectangle((bx, by + 10 * S, bx + bw, by + bh + 10 * S), radius=bh // 2, fill=(157, 239, 105, 90))
    im.alpha_composite(shl.filter(ImageFilter.GaussianBlur(18 * S)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=bh // 2, fill=LIME)
    d.text((bx + 56 * S, by + bh / 2), lab_, font=bf, fill=INK, anchor='lm')
    ax, ay = bx + 56 * S + tw + 30 * S, by + bh / 2
    d.line((ax, ay, ax + 36 * S, ay), fill=INK, width=8 * S)
    d.line((ax + 20 * S, ay - 16 * S, ax + 36 * S, ay, ax + 20 * S, ay + 16 * S), fill=INK, width=8 * S, joint='curve')
    d.text((W / 2, 1310 * S), 'hulkmarketing.co.uk/audit/', font=PF('bold', 30), fill=WHITE, anchor='ms')
    out = im.convert('RGB').resize((1080, 1350), Image.LANCZOS)
    out.save(f'{OUT}/hulk_business_nutrition_label.jpg', quality=94)
    out.save(f'{OUT}/hulk_business_nutrition_label.png')
    print('saved')


if __name__ == '__main__':
    main()
