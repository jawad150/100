"""Photo-real helpers for the Case File carousel (v2): walnut desk, paper fibres and curl, two-layer shadows,
crinkled evidence-bag plastic, a magnifier with real refraction, top-down mug, pen, pins and string, camera finish."""
import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

S = 2
LIGHT = np.array([-0.48, -0.58, 0.66], np.float32)
LIGHT /= np.linalg.norm(LIGHT)
HALF = LIGHT + np.array([0, 0, 1], np.float32)
HALF /= np.linalg.norm(HALF)
_rng = np.random.default_rng(2047)


def seed():
    return int(_rng.integers(0, 1_000_000))


def noise(h, w, cy, cx, sd):
    r = np.random.default_rng(sd)
    a = r.random((max(2, h // max(1, int(cy)) + 2), max(2, w // max(1, int(cx)) + 2))).astype(np.float32)
    return cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC) - 0.5


def fbm(h, w, base, sd, oct_=4, aspect=1.0):
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(oct_):
        c = base / (2 ** o)
        out += amp * noise(h, w, max(1, c), max(1, c * aspect), sd + o)
        tot += amp
        amp *= 0.5
    return out / tot


# ------------------------------------------------------------------ compositing
def blend(im, rgba, x, y):
    """alpha-composite a uint8 RGBA array onto PIL image im at (x, y), clipped to the canvas"""
    x, y = int(round(x)), int(round(y))
    h, w = rgba.shape[:2]
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(im.width, x + w), min(im.height, y + h)
    if X1 <= X0 or Y1 <= Y0:
        return
    im.alpha_composite(Image.fromarray(np.ascontiguousarray(rgba[Y0 - y:Y1 - y, X0 - x:X1 - x])), (X0, Y0))


def shadow(im, alpha, x, y, blur, strength, col=(12, 7, 4)):
    pad = int(blur * 3) + 4
    a = np.zeros((alpha.shape[0] + 2 * pad, alpha.shape[1] + 2 * pad), np.float32)
    a[pad:pad + alpha.shape[0], pad:pad + alpha.shape[1]] = alpha
    if blur > 0:
        a = cv2.GaussianBlur(a, (0, 0), blur)
    rgba = np.zeros(a.shape + (4,), np.uint8)
    rgba[..., :3] = col
    rgba[..., 3] = np.clip(a * strength * 255, 0, 255).astype(np.uint8)
    blend(im, rgba, x - pad, y - pad)


def place(im, obj, cx, cy, ang=0, lift=1.0, contact=True, strength=0.62):
    """drop an object on the desk: a tight contact shadow plus a soft cast shadow away from the lamp"""
    r = obj.rotate(ang, resample=Image.BICUBIC, expand=True)
    x, y = cx * S - r.width / 2, cy * S - r.height / 2
    A = np.asarray(r)[..., 3].astype(np.float32) / 255
    shadow(im, A, x + 16 * S * lift, y + 22 * S * lift, 16 * S * lift, strength * 0.75)
    if contact:
        shadow(im, A, x + 2 * S, y + 3 * S, 2.2 * S, 0.55)
    blend(im, np.asarray(r), x, y)
    return r


def ink(im, layer, cx, cy, ang=0, opacity=0.92):
    """ink sits IN the paper: multiply blend, no shadow"""
    r = layer.rotate(ang, resample=Image.BICUBIC, expand=True)
    x, y = int(cx * S - r.width / 2), int(cy * S - r.height / 2)
    base = np.asarray(im).astype(np.float32)
    L = np.asarray(r).astype(np.float32)
    h, w = L.shape[:2]
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(im.width, x + w), min(im.height, y + h)
    sub = L[Y0 - y:Y1 - y, X0 - x:X1 - x]
    a = sub[..., 3:4] / 255 * opacity
    reg = base[Y0:Y1, X0:X1, :3]
    base[Y0:Y1, X0:X1, :3] = reg * (1 - a) + reg * (sub[..., :3] / 255) * a
    im.paste(Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'RGBA'))


# ------------------------------------------------------------------ materials
def paperize(im, fibre=1.0, curl=0.07, edge=0.10, mott=0.05, soften=0.5, sd=None):
    """paper fibres, mottling, a gentle curl gradient (lit from top-left) and darker worn edges"""
    if soften:
        im = im.filter(ImageFilter.GaussianBlur(soften * S))
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    sd = sd or seed()
    al = a[..., 3] / 255
    f = noise(h, w, 1 * S, 3 * S, sd) * 0.05 * fibre + noise(h, w, 2 * S, 9 * S, sd + 1) * 0.04 * fibre
    m = fbm(h, w, 70 * S, sd + 2, 3) * mott * 2
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    g = -((xx / w - 0.5) * 0.55 + (yy / h - 0.5) * 0.8) * curl
    g += -0.6 * curl * ((xx / w - 0.5) ** 2 * 2)          # slight cupping of the sheet
    eb = cv2.GaussianBlur((al > 0.5).astype(np.float32), (0, 0), 7 * S)
    e = np.clip((1 - eb) * 2.2, 0, 1) * edge
    k = (1 + f + m + g) * (1 - e)
    a[..., :3] *= k[..., None]
    a[..., :3] += np.random.default_rng(sd + 3).normal(0, 2.2, (h, w))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def desk(W, H, sd=0, lamp=(0.34, 0.26)):
    """dark walnut planks with real-looking grain, pores, seams, wear and a varnish sheen from the lamp"""
    h, w = H * S, W * S
    r = np.random.default_rng(500 + sd)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ph = int(r.uniform(300, 360) * S)
    y_off = r.uniform(0, ph)
    plank = ((yy + y_off) // ph).astype(np.int32)
    ly = (yy + y_off) % ph
    img = np.zeros((h, w, 3), np.float32)
    warp = fbm(h, w, 200 * S, 10 + sd, 4, aspect=6.0) * 40 * S
    fib = noise(h, w, 1.2 * S, 140 * S, 20 + sd) + 0.7 * noise(h, w, 2.5 * S, 60 * S, 21 + sd)
    pores = (noise(h, w, 1 * S, 10 * S, 22 + sd) > 0.45).astype(np.float32)
    pores = cv2.GaussianBlur(pores, (0, 0), 0.6 * S)
    light_c = np.array([118, 76, 48], np.float32)
    dark_c = np.array([54, 32, 21], np.float32)
    big = fbm(h, w, 400 * S, 30 + sd, 3, aspect=4.0)
    for p in range(plank.min(), plank.max() + 1):
        m = plank == p
        pith = r.uniform(-1.5, 2.5) * ph
        amp = r.uniform(4, 22) * S
        lam = r.uniform(900, 2200) * S
        ph0 = r.uniform(0, 6.28)
        xc = r.uniform(-0.3, 1.3) * w
        sq = r.uniform(0.05, 0.16)
        d = np.hypot(ly[m] - pith + amp * np.sin(xx[m] / lam * 6.28 + ph0) + warp[m], (xx[m] - xc) * sq)
        spacing = r.uniform(26, 44) * S
        ring = d / spacing + 1.1 * big[m] + 0.25 * fib[m]
        fr = ring - np.floor(ring)
        t = np.exp(-((fr - 0.78) / 0.10) ** 2) * 0.8 + np.exp(-((fr - 0.78) / 0.30) ** 2) * 0.35
        tone = r.uniform(-0.12, 0.10)
        c = light_c * (1 - t[:, None] * 0.5) + dark_c * (t[:, None] * 0.5)
        c *= (1 + tone + 0.10 * fib[m][:, None] + 0.22 * big[m][:, None])
        img[m] = c
    img *= (1 - 0.28 * pores)[..., None]
    seam = np.exp(-((ly - 0.0) / (1.6 * S)) ** 2) + np.exp(-((ly - ph) / (1.6 * S)) ** 2)
    bev = np.exp(-((ly - 3.0 * S) / (1.4 * S)) ** 2)
    img *= (1 - 0.72 * seam)[..., None]
    img *= (1 + 0.10 * bev)[..., None]
    # wear: fine light scratches
    sc = np.zeros((h, w), np.float32)
    for _ in range(90):
        x0, y0 = r.uniform(0, w), r.uniform(0, h)
        a = r.uniform(-0.5, 0.5) + (0 if r.random() < 0.7 else 1.57)
        L = r.uniform(40, 260) * S
        cv2.line(sc, (int(x0), int(y0)), (int(x0 + L * math.cos(a)), int(y0 + L * math.sin(a))), float(r.uniform(0.2, 0.7)), 1)
    sc = cv2.GaussianBlur(sc, (0, 0), 0.5 * S)
    img += sc[..., None] * np.array([40, 30, 22], np.float32)
    yn, xn = yy / h, xx / w
    pool = np.exp(-(((xn - lamp[0]) / 0.60) ** 2 + ((yn - lamp[1]) / 0.52) ** 2))
    img *= (0.26 + 1.08 * pool)[..., None]
    sheen = np.exp(-(((xn - lamp[0] - 0.06) / 0.20) ** 2 + ((yn - lamp[1] - 0.04) / 0.13) ** 2))
    img += (sheen * (0.65 + 0.35 * fib) * 46)[..., None] * np.array([1.0, 0.86, 0.68], np.float32)
    img *= np.array([1.06, 0.98, 0.88], np.float32)
    img += np.random.default_rng(4 + sd).normal(0, 1.6, (h, w))[..., None]
    out = np.dstack([np.clip(img, 0, 255), np.full((h, w), 255, np.float32)]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def cork(w, h, sd=31):
    """cork board in a bevelled oak frame"""
    W_, H_ = int(w * S), int(h * S)
    g = noise(H_, W_, 1.2 * S, 1.2 * S, sd) * 0.5 + noise(H_, W_, 3 * S, 3 * S, sd + 1) * 0.35 + fbm(H_, W_, 80 * S, sd + 2, 3) * 0.4
    a = np.zeros((H_, W_, 4), np.float32)
    base = np.array([172, 124, 78], np.float32)
    a[..., :3] = base * (1 + 0.55 * g[..., None])
    specks = (noise(H_, W_, 1 * S, 1 * S, sd + 3) < -0.46).astype(np.float32)
    a[..., :3] *= (1 - 0.35 * specks)[..., None]
    a[..., 3] = 255
    fr = 26 * S
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
    dist = np.minimum.reduce([xx, yy, W_ - 1 - xx, H_ - 1 - yy])
    inframe = dist < fr
    fib = noise(H_, W_, 1.5 * S, 50 * S, sd + 4)
    oak = np.array([120, 82, 50], np.float32) * (1 + 0.25 * fib)[..., None]
    side_l = (xx < fr) & (xx <= yy) & (xx <= H_ - yy)
    side_t = (yy < fr) & (yy < xx) & (yy <= W_ - xx)
    shade = np.where(side_l | side_t, 1.18, 0.78)
    a[..., :3] = np.where(inframe[..., None], oak * shade[..., None], a[..., :3])
    inner = np.exp(-((dist - fr) / (5 * S)) ** 2) * (dist >= fr)
    a[..., :3] *= (1 - 0.45 * inner)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def coffee_ring(R=110, sd=None):
    sd = sd or seed()
    n = int((R + 20) * 2 * S)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - n / 2
    d = np.hypot(xx, yy) / S
    wob = noise(n, n, 30 * S, 30 * S, sd) * 8
    rr = d + wob
    ring = np.exp(-((rr - R) / 2.2) ** 2) * 0.9 + np.exp(-((rr - R + 6) / 6) ** 2) * 0.25
    fill = (rr < R) * 0.08
    gap = (noise(n, n, 60 * S, 60 * S, sd + 1) > 0.18).astype(np.float32)
    a = np.clip((ring * (1 - 0.8 * gap) + fill) * (0.7 + 0.5 * noise(n, n, 2 * S, 2 * S, sd + 2)), 0, 1)
    rgba = np.zeros((n, n, 4), np.uint8)
    rgba[..., :3] = (150, 96, 52)
    rgba[..., 3] = (a * 200).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def _sphere(r_px, col, spec=0.9):
    n = int(r_px * 2 + 2)
    yy, xx = (np.mgrid[0:n, 0:n].astype(np.float32) - n / 2 + 0.5) / r_px
    rr = xx ** 2 + yy ** 2
    inside = rr <= 1
    z = np.sqrt(np.clip(1 - rr, 0, 1))
    N = np.dstack([xx, yy, z])
    dif = np.clip((N * LIGHT).sum(2), 0, 1)
    sp = np.clip((N * HALF).sum(2), 0, 1) ** 40 * spec
    c = np.array(col, np.float32) * (0.30 + 0.85 * dif)[..., None] + sp[..., None] * 255
    a = np.clip((1 - rr) * r_px * 1.5, 0, 1) * inside
    return np.dstack([np.clip(c, 0, 255), a * 255]).astype(np.uint8)


def pin(im, x, y, col=(206, 30, 34), r=12):
    """push pin seen from above at (x, y) in design px"""
    spr = _sphere(r * S, col)
    A = spr[..., 3].astype(np.float32) / 255
    shadow(im, A, x * S - spr.shape[1] / 2 + 6 * S, y * S - spr.shape[0] / 2 + 8 * S, 3 * S, 0.55)
    blend(im, spr, x * S - spr.shape[1] / 2, y * S - spr.shape[0] / 2)


def string(im, pts, col=(184, 26, 30)):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    P = [(x * S, y * S) for x, y in pts]
    d.line(P, fill=col + (255,), width=4 * S, joint='curve')
    hl = [(x - 0.8 * S, y - 0.8 * S) for x, y in P]
    d.line(hl, fill=(236, 110, 110, 150), width=1 * S)
    A = np.asarray(lay)[..., 3].astype(np.float32) / 255
    sh = cv2.GaussianBlur(np.roll(np.roll(A, 7 * S, 0), 5 * S, 1), (0, 0), 3 * S)
    rgba = np.zeros(A.shape + (4,), np.uint8)
    rgba[..., 3] = np.clip(sh * 0.5 * 255, 0, 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(rgba, 'RGBA'))
    im.alpha_composite(lay)


def _cyl_profile(hgt):
    v = np.linspace(-1, 1, hgt, dtype=np.float32)
    z = np.sqrt(np.clip(1 - v ** 2, 0, 1))
    N = np.stack([np.zeros_like(v), v, z], 1)
    dif = np.clip(N @ LIGHT, 0, 1)
    sp = np.clip(N @ HALF, 0, 1) ** 30
    return dif, sp


def pen(L=520, body=(24, 24, 28), trim=(200, 168, 92)):
    """ballpoint pen lying flat, cylinder shaded; returned horizontal, rotate when placing"""
    hgt = 26 * S
    w = int(L * S)
    dif, sp = _cyl_profile(hgt)
    a = np.zeros((hgt, w, 4), np.float32)
    x = np.arange(w)
    col = np.tile(np.array(body, np.float32), (w, 1))
    tip = x > w * 0.90
    col[x > w * 0.84] = (60, 60, 64)
    col[tip] = (170, 172, 178)
    col[(x > w * 0.30) & (x < w * 0.315)] = trim
    a[..., :3] = col[None, :, :] * (0.35 + 0.9 * dif[:, None, None]) + (sp[:, None, None] * 230)
    prof = np.ones((hgt, w), np.float32)
    taper = np.clip((w - x) / (w * 0.10), 0, 1)
    half = hgt / 2 * np.where(x > w * 0.90, 0.35 + 0.65 * taper, 1.0)
    half = np.where(x < 6 * S, half * (0.6 + 0.4 * x / (6 * S)), half)
    yy = np.abs(np.arange(hgt)[:, None] - hgt / 2 + 0.5)
    a[..., 3] = np.clip(half[None, :] - yy + 0.5, 0, 1) * 255
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((int(w * 0.04), int(hgt * 0.05), int(w * 0.30), int(hgt * 0.36)), radius=3 * S, fill=trim + (255,))
    d.line((int(w * 0.05), int(hgt * 0.12), int(w * 0.29), int(hgt * 0.12)), fill=(250, 236, 190, 220), width=1 * S)
    return im


def mug(d_=250):
    """top-down ceramic mug of black coffee with the lamp reflected in it"""
    n = int((d_ + 120) * S)
    c = n / 2 - 30 * S
    R = d_ / 2 * S
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    dx, dy = (xx - c) / R, (yy - n / 2) / R
    rr = np.hypot(dx, dy)
    a = np.zeros((n, n, 4), np.float32)
    rim = (rr <= 1) & (rr > 0.80)
    tq = np.clip((rr - 0.90) / 0.10, -1, 1)
    z = np.sqrt(np.clip(1 - tq ** 2, 0, 1))
    N = np.dstack([dx / (rr + 1e-6) * tq, dy / (rr + 1e-6) * tq, z])
    dif = np.clip((N * LIGHT).sum(2), 0, 1)
    sp = np.clip((N * HALF).sum(2), 0, 1) ** 50
    cer = np.array([236, 232, 224], np.float32) * (0.55 + 0.5 * dif)[..., None] + sp[..., None] * 200
    inner = rr <= 0.80
    cof = np.array([44, 26, 15], np.float32) * (0.92 + 0.10 * (dx + dy))[..., None]
    crema = np.exp(-((rr - 0.78) / 0.035) ** 2)
    cof = cof * (1 - crema[..., None] * 0.4) + crema[..., None] * np.array([120, 80, 46], np.float32) * 0.4
    inner_sh = np.clip((dx - 0.2 + dy - 0.2) * 0.5 + 0.2, 0, 1) * np.clip((rr - 0.5) / 0.3, 0, 1)
    cof *= (1 - 0.35 * inner_sh)[..., None]
    refl = np.exp(-(((dx + 0.30) / 0.10) ** 2 + ((dy + 0.34) / 0.05) ** 2)) + 0.25 * np.exp(-(((dx + 0.30) / 0.22) ** 2 + ((dy + 0.34) / 0.14) ** 2))
    cof += refl[..., None] * np.array([230, 214, 186], np.float32) * 0.7
    a[..., :3] = np.where(rim[..., None], cer, np.where(inner[..., None], cof, 0))
    a[..., 3] = np.clip((1 - rr) * R, 0, 1) * 255
    # handle on the right
    hx0, hx1 = c + R * 0.92, c + R * 1.42
    hy0, hy1 = n / 2 - R * 0.20, n / 2 + R * 0.20
    hm = (xx >= hx0) & (xx <= hx1) & (yy >= hy0) & (yy <= hy1)
    v = (yy - n / 2) / (R * 0.20)
    hd = np.clip(0.6 - 0.5 * v, 0.2, 1.2)
    cer_h = np.array([226, 222, 214], np.float32) * hd[..., None]
    a[..., :3] = np.where(hm[..., None], cer_h, a[..., :3])
    a[..., 3] = np.where(hm, 255, a[..., 3])
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    return img.filter(ImageFilter.GaussianBlur(0.4 * S))


def paperclip(L=110, steel=(178, 184, 192)):
    w, h = 44 * S, int(L * S)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    boxes = [(5 * S, 5 * S, 39 * S, h - 5 * S, 17), (13 * S, 20 * S, 31 * S, h - 24 * S, 9)]
    for (x0, y0, x1, y1, rad) in boxes:
        d.rounded_rectangle((x0, y0, x1, y1), radius=rad * S, outline=(86, 90, 98, 255), width=5 * S)
    for (x0, y0, x1, y1, rad) in boxes:
        d.rounded_rectangle((x0 + S // 2, y0 + S // 2, x1, y1), radius=rad * S, outline=steel + (255,), width=3 * S)
    for (x0, y0, x1, y1, rad) in boxes:
        d.rounded_rectangle((x0, y0, x1 - S, y1 - S), radius=rad * S, outline=(248, 250, 255, 150), width=1 * S)
    return im


def magnifier(im, cx, cy, r=120, ang=45, zoom=1.55):
    """a real magnifying glass: the lens refracts what is under it; brass rim, wooden handle, shadow with a caustic"""
    base = np.asarray(im).astype(np.float32)
    R = r * S
    X, Y = cx * S, cy * S
    hx, hy = math.cos(math.radians(ang)), math.sin(math.radians(ang))   # handle direction, image coords (y down)
    L0, L1 = R * 1.05, R * 2.75
    # shadow first (object is lifted ~ 9cm: big offset)
    sh = np.zeros(base.shape[:2], np.float32)
    off = np.array([34, 44], np.float32) * S
    cv2.circle(sh, (int(X + off[0]), int(Y + off[1])), int(R * 1.04), 0.85, int(R * 0.12))
    cv2.line(sh, (int(X + off[0] + hx * L0), int(Y + off[1] + hy * L0)), (int(X + off[0] + hx * L1), int(Y + off[1] + hy * L1)), 0.85, int(30 * S))
    cv2.circle(sh, (int(X + off[0]), int(Y + off[1])), int(R * 0.98), 0.25, -1)
    sh = cv2.GaussianBlur(sh, (0, 0), 12 * S)
    base[..., :3] *= (1 - 0.55 * sh)[..., None]
    caus = np.zeros(base.shape[:2], np.float32)
    cv2.circle(caus, (int(X + off[0] * 0.9), int(Y + off[1] * 0.9)), int(R * 0.22), 1.0, -1)
    caus = cv2.GaussianBlur(caus, (0, 0), 10 * S)
    base[..., :3] += caus[..., None] * np.array([60, 48, 30], np.float32)
    # lens refraction
    h, w = base.shape[:2]
    y0, y1 = int(max(0, Y - R - 4)), int(min(h, Y + R + 4))
    x0, x1 = int(max(0, X - R - 4)), int(min(w, X + R + 4))
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = xx - X, yy - Y
    rr = np.hypot(dx, dy) / R
    k = (1 / zoom) * (1 + 0.22 * rr ** 2)
    mx, my = (X + dx * k).astype(np.float32), (Y + dy * k).astype(np.float32)
    src = np.ascontiguousarray(base[..., :3])
    lens = cv2.remap(src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    lens = lens * 1.05 + 4
    ang_ = np.arctan2(dy, dx)
    cres = np.exp(-((rr - 0.84) / 0.05) ** 2) * np.exp(-((ang_ + 2.3) / 0.45) ** 2)
    lens += (cres * 170 + np.exp(-(((dx / R + 0.30) / 0.07) ** 2 + ((dy / R + 0.34) / 0.05) ** 2)) * 120)[..., None]
    lens *= (1 - 0.25 * np.clip((rr - 0.80) / 0.2, 0, 1) ** 2)[..., None]
    inside = np.clip((1 - rr) * R, 0, 1)[..., None]
    base[y0:y1, x0:x1, :3] = base[y0:y1, x0:x1, :3] * (1 - inside) + lens * inside
    out = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), 'RGBA')
    # handle (wood, cylinder shaded) and brass rim
    hl = int(L1 - L0)
    hd, hs = _cyl_profile(30 * S)
    wood = np.array([96, 56, 32], np.float32)
    fib = noise(30 * S, hl, 1 * S, 40 * S, 77)
    harr = np.zeros((30 * S, hl, 4), np.float32)
    harr[..., :3] = wood * (0.35 + 0.9 * hd[:, None, None]) * (1 + 0.2 * fib[..., None]) + hs[:, None, None] * 140
    harr[:, :int(26 * S), :3] = np.array([176, 140, 70], np.float32) * (0.35 + 0.9 * hd[:, None, None]) + hs[:, None, None] * 220
    harr[..., 3] = 255
    himg = Image.fromarray(np.clip(harr, 0, 255).astype(np.uint8), 'RGBA')
    hang = -math.degrees(math.atan2(hy, hx))
    hr = himg.rotate(hang, resample=Image.BICUBIC, expand=True)
    mxp, myp = X + hx * (L0 + L1) / 2, Y + hy * (L0 + L1) / 2
    blend(out, np.asarray(hr), mxp - hr.width / 2, myp - hr.height / 2)
    n = int(R * 2 + 40 * S)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - n / 2
    rr = np.hypot(xx, yy)
    t = (rr - R * 0.98) / (R * 0.11)
    ringm = (t >= 0) & (t <= 1)
    nz = np.sqrt(np.clip(1 - (t * 2 - 1) ** 2, 0, 1))
    nxy = (t * 2 - 1)
    N = np.dstack([xx / (rr + 1e-6) * nxy, yy / (rr + 1e-6) * nxy, nz])
    dif = np.clip((N * LIGHT).sum(2), 0, 1)
    sp = np.clip((N * HALF).sum(2), 0, 1) ** 35
    brass = np.array([168, 132, 68], np.float32) * (0.30 + 0.95 * dif)[..., None] + sp[..., None] * 255
    rg = np.zeros((n, n, 4), np.float32)
    rg[..., :3] = brass
    rg[..., 3] = ringm * 255
    rg = cv2.GaussianBlur(rg, (0, 0), 0.6 * S)
    blend(out, np.clip(rg, 0, 255).astype(np.uint8), X - n / 2, Y - n / 2)
    return out


def plastic(w, h, sd=None, strength=1.0):
    """crinkled clear plastic: specular glints from a height field lit by the lamp"""
    sd = sd or seed()
    r = np.random.default_rng(sd)
    hf = fbm(h, w, 90 * S, sd, 4) * 1.0 + noise(h, w, 22 * S, 70 * S, sd + 9) * 0.25
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for _ in range(7):                                         # long creases
        a = r.uniform(0, math.pi)
        px, py = r.uniform(0, w), r.uniform(0, h)
        dist = (xx - px) * math.sin(a) - (yy - py) * math.cos(a)
        hf += r.uniform(-0.25, 0.25) * np.exp(-(dist / (r.uniform(4, 14) * S)) ** 2)
    hf = cv2.GaussianBlur(hf, (0, 0), 2.0 * S)
    gy, gx = np.gradient(hf)
    sc = 0.55 / (np.std(np.hypot(gx, gy)) + 1e-6) * 0.5
    N = np.dstack([-gx * sc, -gy * sc, np.ones_like(gx)])
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    nh = np.clip((N * HALF).sum(2), 0, 1)
    spec = nh ** 60 * 1.0 + nh ** 12 * 0.12
    yn, xn = yy / h, xx / w
    sheen = np.clip(1 - np.abs((xn * 0.8 + yn) - 0.55) / 0.12, 0, 1) * 0.10
    return np.clip((spec + sheen) * strength, 0, 0.92)


def finish(im, lamp=(0.34, 0.26), dof=True):
    """camera: shallow depth of field at the frame edges, lens vignette, slight chroma fringing, grade, grain"""
    a = np.asarray(im).astype(np.float32)[..., :3]
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    yn, xn = yy / h, xx / w
    if dof:
        m = np.clip((np.hypot((xn - 0.5) * 0.8, yn - 0.53) - 0.36) / 0.26, 0, 1) ** 1.4
        b = cv2.GaussianBlur(a, (0, 0), 2.6 * S)
        a = a * (1 - m[..., None]) + b * m[..., None]
    rr = np.hypot(xn - 0.5, (yn - 0.5) * 1.1)
    a *= (1 - 0.42 * np.clip(rr * 1.45 - 0.28, 0, 1) ** 1.6)[..., None]
    sh = int(1 * S)
    a[..., 0] = np.roll(a[..., 0], sh, 1) * 0.5 + a[..., 0] * 0.5
    a[..., 2] = np.roll(a[..., 2], -sh, 1) * 0.5 + a[..., 2] * 0.5
    a = a / 255
    a = a ** 0.96
    a = a * a * (3 - 2 * a) * 0.35 + a * 0.65            # gentle S-curve
    a = 0.025 + a * 0.97
    a *= np.array([1.03, 1.0, 0.95], np.float32)
    lum = a.mean(2, keepdims=True)
    a = lum + (a - lum) * 0.92
    g = np.random.default_rng(seed()).normal(0, 1, (h // 2 + 1, w // 2 + 1)).astype(np.float32)
    g = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)
    a += (g * 0.020 * (1.2 - lum[..., 0]))[..., None]
    out = np.dstack([np.clip(a * 255, 0, 255), np.full((h, w), 255, np.float32)]).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def photo_print(photo, fade=0.12, blur=0.8, sd=None):
    """make a drawn picture read like an old printed photo: soft focus, vignette, faded blacks, grain"""
    sd = sd or seed()
    a = np.asarray(photo.filter(ImageFilter.GaussianBlur(blur * S))).astype(np.float32)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rr = np.hypot(xx / w - 0.5, yy / h - 0.5)
    a[..., :3] *= (1 - 0.45 * np.clip(rr * 1.6 - 0.2, 0, 1) ** 1.5)[..., None]
    a[..., :3] = a[..., :3] * (1 - fade) + np.array([214, 196, 170], np.float32) * fade
    a[..., :3] += np.random.default_rng(sd).normal(0, 5, (h, w))[..., None]
    a[..., :3] *= np.array([1.04, 1.0, 0.92], np.float32)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
