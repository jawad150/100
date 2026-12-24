"""Hulk Marketing reel "Wild Business: A Nature Documentary" - 1080x1920, 30 fps, on 8 real Higgsfield photos.
A hushed documentary narrator follows a small cafe owner "in the wild". Square photos are cropped to 9:16 with slow
long-lens camera drifts; scenes change with 3D transitions (a cube turn, card flips, a cube falling into night, a
zoom through the laptop screen, a swinging door, a lime cube turn) and the last shot folds into a tilted 3D card on
the end card. Documentary title and wildlife-style species labels in Cinzel ("The Small Business Owner, Proprietor
exhaustus"), time-codes, a phone post with "2 likes" and a cricket, floating booking notifications from the phone on
the counter, lime fix chips. Brand logos and a chalkboard typo in the photos are cleaned out before use.
Voice: vo_wild.py. Sound: audio_wild.py.
python reel_wild.py            -> reel/hulk_marketing/wild_business/hulk_marketing_wild_business.mp4
python reel_wild.py still T..  -> frames to the scratch folder"""
import os, sys, math, json, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
WS = f'{ROOT}/workspace_hulkwild'
OUT = f'{ROOT}/reel/hulk_marketing/wild_business/hulk_marketing_wild_business.mp4'
FD = f'{ROOT}/workspace_sol/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
SCRATCH = '/tmp/claude-0/s/635449166205/scratchpad'
W, H, FPS = 1080, 1920, 30
INK8, LIME8, RED8 = (16, 18, 21), (157, 239, 105), (235, 58, 52)
INK = np.array(INK8, np.float32) / 255
LIME = np.array(LIME8, np.float32) / 255

INFO = json.load(open(f'{WS}/vo/info.json'))
VD, PH = INFO['dur'], INFO['phrases']
GAP = {'1': 0.9, '2': 0.55, '3': 0.6, '4': 0.45, '5': 0.6, '6': 0.6, '7': 0.6}
VS = {}
_t = 0.0
for k in '1234567':
    _t += GAP[k]
    VS[k] = round(_t, 2)
    _t += VD[k]


def on(k, i):
    return VS[k] + PH[k][i][0]


END_T = on('7', 1) - 0.45
DUR = round(VS['7'] + VD['7'] + 2.4, 2)
TR = 0.9                                               # transition length

# scene cut times (the middle of each transition)
CUTS = [0.0, on('1', 2) - 0.25, VS['2'] - 0.25, VS['3'] - 0.25, on('3', 2) - 0.2, VS['5'] - 0.25, VS['6'] - 0.25,
        VS['7'] - 0.25, END_T]
KINDS = ['cube_l', 'flip', 'cube_d', 'zoom', 'door', 'cube_r', 'flip', 'fold']


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def eout(x, k=3):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** k


def back(x, s=1.6):
    x = np.clip(x, 0, 1) - 1
    return 1 + x * x * ((s + 1) * x + s)


def win(t, a, b):
    return float(np.clip((t - a) / (b - a), 0, 1))


_fc = {}


def F(name, s):
    key = (name, s)
    if key not in _fc:
        path = {'cinzel': f'{FD}/Cinzel.ttf', 'cinzelb': f'{FD}/CinzelDecorative-Bold.ttf'}.get(name)
        if not path:
            names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
            path = f'{FD}/Poppins-{names[name]}.ttf'
        _fc[key] = ImageFont.truetype(path, int(s))
    return _fc[key]


def to_f(im):
    return np.asarray(im.convert('RGBA')).astype(np.float32) / 255


def put(dst, spr, x, y, alpha=1.0, scale=1.0, ang=0.0):
    a = spr
    if abs(scale - 1) > 1e-3 or abs(ang) > 1e-3:
        if scale < 0.02:
            return
        h, w = a.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, scale)
        c, s_ = abs(M[0, 0]), abs(M[0, 1])
        nw, nh = int(h * s_ + w * c) + 2, int(h * c + w * s_) + 2
        M[0, 2] += nw / 2 - w / 2
        M[1, 2] += nh / 2 - h / 2
        a = cv2.warpAffine(a, M, (nw, nh))
    h, w = a.shape[:2]
    x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0, dx1, dy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if dx1 <= dx0 or dy1 <= dy0 or alpha <= 0.003:
        return
    src = a[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0]
    al = src[..., 3:4] * alpha
    reg = dst[dy0:dy1, dx0:dx1]
    reg *= 1 - al
    reg += src[..., :3] * al


_tc = {}


def text(txt, font, fill=(255, 255, 255), shadow=True, pad=26, spacing=0):
    key = (txt, font.path, font.size, fill, shadow, spacing)
    if key in _tc:
        return _tc[key]
    if spacing:
        widths = [font.getlength(c) + spacing for c in txt]
        tw = int(sum(widths))
    else:
        tw = int(font.getlength(txt))
    bb = font.getbbox(txt)
    w, h = tw + pad * 2, bb[3] - bb[1] + pad * 2
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    def draw(d, col, dy=0):
        if spacing:
            x = pad
            for c, cw in zip(txt, widths):
                d.text((x, pad - bb[1] + dy), c, font=font, fill=col)
                x += cw
        else:
            d.text((pad, pad - bb[1] + dy), txt, font=font, fill=col)
    if shadow:
        g = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        draw(ImageDraw.Draw(g), (0, 0, 0, 210), 3)
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(7)))
    draw(ImageDraw.Draw(im), fill + (255,))
    _tc[key] = to_f(im)
    return _tc[key]


def emoji(ch, size):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new('RGBA', (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4, 0), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return to_f(im.resize((int(size * im.width / im.height), int(size)), Image.LANCZOS))


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)


# ------------------------------------------------------------------ the photos, cleaned
def load(name):
    a = cv2.imread(f'{WS}/img/{name}.jpg')
    return a


def clean_red_logo(a, box):
    x0, y0, x1, y1 = box
    reg = a[y0:y1, x0:x1].astype(int)
    m = ((reg[..., 2] - reg[..., 1]) > 35).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((5, 5), np.uint8))
    full = np.zeros(a.shape[:2], np.uint8)
    full[y0:y1, x0:x1] = m
    return cv2.inpaint(a, full, 5, cv2.INPAINT_TELEA)


def clean_chalk(a, box):
    x0, y0, x1, y1 = box
    g = cv2.cvtColor(a[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
    m = (g > 120).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((7, 7), np.uint8))
    full = np.zeros(a.shape[:2], np.uint8)
    full[y0:y1, x0:x1] = m
    return cv2.inpaint(a, full, 7, cv2.INPAINT_TELEA)


def prep():
    out = {}
    for n in ('s1_street', 'character', 's2_dawn_door', 's3_laptop', 's4_phone', 's5_rival', 's6_serving', 's7_proud'):
        a = load(n)
        if n == 'character':
            a = clean_red_logo(a, (150, 462, 312, 500))
        if n == 's6_serving':
            a = clean_red_logo(a, (232, 764, 402, 800))
        if n == 's5_rival':
            a = clean_chalk(a, (200, 1270, 400, 1640))
        out[n] = cv2.cvtColor(a, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    return out


SRC = prep()


# ------------------------------------------------------------------ the phone post in scene 4
def phone_quad(img):
    g = (img.mean(2) > 0.85).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(g, 4)
    i = 1 + int(np.argmax(st[1:, 4]))
    m = (lab == i).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    hull = cv2.convexHull(max(cs, key=cv2.contourArea))
    for e in np.linspace(0.005, 0.08, 60):                # the glass as a true 4-corner perspective quad
        ap = cv2.approxPolyDP(hull, e * cv2.arcLength(hull, True), True)
        if len(ap) == 4:
            break
    box = ap.reshape(-1, 2).astype(np.float32)
    box = box[np.argsort(box[:, 1])]
    top = box[:2][np.argsort(box[:2, 0])]
    bot = box[2:][np.argsort(box[2:, 0])]
    quad = np.float32([top[0], top[1], bot[1], bot[0]])
    glass = cv2.GaussianBlur(cv2.dilate(m * 255, np.ones((5, 5), np.uint8)).astype(np.float32) / 255, (0, 0), 1.2)
    return quad, glass


def post_ui(state):
    """a generic photo-post screen: 0 sharing, 1 posted with 0 likes, 2 with 2 likes"""
    w, h = 1080, 2340
    im = Image.new('RGB', (w, h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((70, 70), '23:07', font=F('sb', 46), fill=(20, 20, 24))
    d.line((0, 230, w, 230), fill=(230, 230, 234), width=3)
    d.ellipse((60, 280, 170, 390), fill=(205, 170, 120))
    d.text((200, 312), 'yourlocalcafe', font=F('bold', 44), fill=(20, 20, 24), anchor='lm')
    d.text((200, 362), 'High Street', font=F('reg', 34), fill=(120, 120, 128), anchor='lm')
    # a blurry, badly lit sandwich photo
    ph = Image.new('RGB', (w, 1080), (120, 96, 70))
    pd = ImageDraw.Draw(ph)
    pd.ellipse((-200, 640, 1300, 1300), fill=(200, 196, 188))
    pd.rounded_rectangle((230, 420, 860, 560), radius=60, fill=(214, 160, 90))
    pd.rectangle((250, 540, 840, 590), fill=(90, 160, 70))
    pd.rectangle((250, 580, 840, 620), fill=(220, 90, 80))
    pd.rounded_rectangle((230, 610, 860, 740), radius=50, fill=(206, 150, 84))
    ph = ph.rotate(-9, resample=Image.BICUBIC, fillcolor=(120, 96, 70)).filter(ImageFilter.GaussianBlur(26))
    a = np.asarray(ph).astype(np.float32) * 0.78 + np.array([20, 10, 0], np.float32)
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (0, 430))
    y = 1540
    d = ImageDraw.Draw(im)
    if state == 0:
        d.rectangle((0, 430, w, 1510), fill=(255, 255, 255))
        d.text((w / 2, 900), 'Sharing…', font=F('bold', 64), fill=(20, 20, 24), anchor='mm')
        d.rounded_rectangle((180, 1010, w - 180, 1040), radius=15, fill=(230, 230, 234))
        d.rounded_rectangle((180, 1010, 520, 1040), radius=15, fill=(60, 130, 246))
    else:
        hx, hy = 92, y + 50
        heart = [(hx, hy + 30), (hx - 34, hy - 4), (hx - 30, hy - 26), (hx - 14, hy - 32), (hx, hy - 18),
                 (hx + 14, hy - 32), (hx + 30, hy - 26), (hx + 34, hy - 4)]
        d.polygon(heart, outline=(20, 20, 24), width=6)
        d.text((60, y + 160), f'{0 if state == 1 else 2} likes', font=F('bold', 50), fill=(20, 20, 24), anchor='lm')
        d.text((60, y + 250), 'yourlocalcafe  New sandwich, come try it', font=F('reg', 40), fill=(40, 40, 46), anchor='lm')
        d.text((60, y + 330), 'Just now', font=F('reg', 34), fill=(140, 140, 148), anchor='lm')
    return np.asarray(im).astype(np.float32) / 255


def make_phone_states():
    base = SRC['s4_phone']
    quad, glass = phone_quad(base)
    out = []
    for st in (0, 1, 2):
        ui = post_ui(st)
        uh, uw = ui.shape[:2]
        c = quad.mean(0)
        q = (c + (quad - c) * 1.045).astype(np.float32)
        M = cv2.getPerspectiveTransform(np.float32([(0, 0), (uw, 0), (uw, uh), (0, uh)]), q)
        warped = cv2.warpPerspective(ui, M, (base.shape[1], base.shape[0]), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        a = base * (1 - glass[..., None]) + warped * 0.93 * glass[..., None]
        out.append(a)
    return out


PHONE = make_phone_states()


# ------------------------------------------------------------------ scenes: source and a slow long-lens drift
# (image, (cx0, cy0, z0), (cx1, cy1, z1)) in source pixels; the 9:16 window is 1125/z by 2000/z
SCENES = [
    ('s1_street', (930, 1000, 1.0), (1060, 1000, 1.10)),
    ('character', (950, 1000, 1.0), (960, 960, 1.07)),
    ('s2_dawn_door', (1020, 1000, 1.02), (1060, 980, 1.10)),
    ('s3_laptop', (1000, 1000, 1.0), (1000, 900, 1.12)),
    ('s4_phone', (1230, 1050, 1.30), (1290, 1070, 1.48)),
    ('s5_rival', (500, 1000, 1.25), (580, 980, 1.30)),
    ('s6_serving', (1160, 1000, 1.0), (1180, 1020, 1.06)),
    ('s7_proud', (960, 1000, 1.0), (960, 960, 1.07)),
]


def scene_img(i, t):
    name, k0, k1 = SCENES[i]
    t0, t1 = CUTS[i] - TR / 2, CUTS[i + 1] + TR / 2
    p = ease((t - t0) / max(1e-6, t1 - t0))
    cx, cy, z = [a + (b - a) * p for a, b in zip(k0, k1)]
    if name == 's4_phone':
        st = 0 if t < VS['3'] + VD['3'] + 0.15 else (1 if t < on('4', 1) else 2)
        src = PHONE[st]
        if st == 0 and t > on('3', 2) + 0.6:
            src = PHONE[1]
    else:
        src = SRC[name]
    w, h = 1125 / z, 2000 / z
    s = H / h
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    out = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out, M


# ------------------------------------------------------------------ 3D transitions
FOC = 1600.0


def project(pts):
    """3D points (x right, y down, z into the screen; the screen plane is z=0, centred) to pixels"""
    z = np.maximum(pts[:, 2] + FOC, 1.0)
    return np.float32(np.stack([pts[:, 0] * FOC / z + W / 2, pts[:, 1] * FOC / z + H / 2], 1))


def roty(pts, a, c):
    s, co = math.sin(a), math.cos(a)
    p = pts - c
    return np.stack([p[:, 0] * co + p[:, 2] * s, p[:, 1], -p[:, 0] * s + p[:, 2] * co], 1) + c


def rotx(pts, a, c):
    s, co = math.sin(a), math.cos(a)
    p = pts - c
    return np.stack([p[:, 0], p[:, 1] * co - p[:, 2] * s, p[:, 1] * s + p[:, 2] * co], 1) + c


def draw_face(dst, img, pts3, shade=1.0):
    q = project(pts3)
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (W, 0), (W, H), (0, H)]), q)
    face = cv2.warpPerspective(img, M, (W, H), flags=cv2.INTER_LINEAR)
    m = cv2.warpPerspective(np.ones((H, W), np.float32), M, (W, H), flags=cv2.INTER_LINEAR)
    dst[:] = dst * (1 - m[..., None]) + face * shade * m[..., None]


def backdrop():
    a = np.ones((H, W, 3), np.float32) * INK * 0.8
    a += np.exp(-(((_xx - W / 2) / 700) ** 2 + ((_yy - H / 2) / 900) ** 2))[..., None] * LIME * 0.10
    return a


BACK = backdrop()


def quad3(x0, x1, y0, y1, z0, z1):
    return np.float32([(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)])


def smooth(x):
    x = float(np.clip(x, 0, 1))
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def transition(kind, A, B, p):
    pe = smooth(p)
    out = BACK.copy()
    pull = 180 * math.sin(math.pi * pe)                   # the camera eases back mid-move
    hw, hh = W / 2, H / 2
    if kind in ('cube_l', 'cube_r'):
        sgn = 1 if kind == 'cube_l' else -1
        c = np.float32([0, 0, hw])
        a = -sgn * pe * math.pi / 2
        fa = roty(quad3(-hw, hw, -hh, hh, 0, 0), a, c)
        if sgn == 1:
            fb = roty(np.float32([(hw, -hh, 0), (hw, -hh, W), (hw, hh, W), (hw, hh, 0)]), a, c)
        else:
            fb = roty(np.float32([(-hw, -hh, W), (-hw, -hh, 0), (-hw, hh, 0), (-hw, hh, W)]), a, c)
        fa[:, 2] += pull
        fb[:, 2] += pull
        faces = sorted([(fa, A, 1 - 0.45 * pe), (fb, B, 0.55 + 0.45 * pe)], key=lambda f: -f[0][:, 2].mean())
        for pts, img, sh in faces:
            draw_face(out, img, pts, sh)
    elif kind == 'cube_d':
        c = np.float32([0, 0, hh])
        a = pe * math.pi / 2
        fa = rotx(quad3(-hw, hw, -hh, hh, 0, 0), a, c)
        fb = rotx(np.float32([(-hw, -hh, H), (hw, -hh, H), (hw, -hh, 0), (-hw, -hh, 0)]), a, c)
        fa[:, 2] += pull
        fb[:, 2] += pull
        faces = sorted([(fa, A, 1 - 0.5 * pe), (fb, B, 0.5 + 0.5 * pe)], key=lambda f: -f[0][:, 2].mean())
        for pts, img, sh in faces:
            draw_face(out, img, pts, sh)
    elif kind == 'flip':
        c = np.float32([0, 0, 0])
        if p < 0.5:
            pts = roty(quad3(-hw, hw, -hh, hh, 0, 0), pe * math.pi, c)
            pts[:, 2] += pull
            draw_face(out, A, pts, 1 - 0.5 * pe)
        else:
            pts = roty(quad3(-hw, hw, -hh, hh, 0, 0), (pe - 1) * math.pi, c)
            pts[:, 2] += pull
            draw_face(out, B, pts, 0.5 + 0.5 * pe)
    elif kind == 'door':
        out = B * (0.65 + 0.35 * pe)
        c = np.float32([-hw, 0, 0])
        pts = roty(quad3(-hw, hw, -hh, hh, 0, 0), -pe * math.radians(100), c)
        door = out.copy()
        draw_face(door, A, pts, 1 - 0.4 * pe)
        k = 1 - smooth(win(p, 0.8, 1.0))                  # the door fades as it closes the gap, no pop
        out = out * (1 - k) + door * k
    elif kind == 'zoom':
        za = 1 + 3.0 * pe ** 2
        Ma = cv2.getRotationMatrix2D((W * 0.47, H * 0.56), 0, za)
        a_ = cv2.warpAffine(A, Ma, (W, H), borderMode=cv2.BORDER_REFLECT)
        glow = math.sin(math.pi * p)
        zb = 1.35 - 0.35 * pe
        Mb = cv2.getRotationMatrix2D((W / 2, H / 2), 0, zb)
        b_ = cv2.warpAffine(B, Mb, (W, H), borderMode=cv2.BORDER_REFLECT)
        k = ease(win(p, 0.35, 0.75))
        out = a_ * (1 - k) + b_ * k
        out = out * (1 - 0.6 * glow) + np.array([0.86, 0.9, 1.0], np.float32) * 0.6 * glow
    return out


# ------------------------------------------------------------------ overlays
LG = Image.open(LOGO).convert('RGBA')


def logo(w):
    return to_f(LG.resize((int(w), int(LG.height * w / LG.width)), Image.LANCZOS))


LOGO_S, LOGO_L = logo(200), logo(420)


def badge():
    lg = Image.fromarray((LOGO_S * 255).astype(np.uint8), 'RGBA')
    im = Image.new('RGBA', (lg.width + 44, lg.height + 28), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=14, fill=INK8 + (225,))
    im.alpha_composite(lg, (22, 14))
    return to_f(im)


BADGE = badge()


def title(a, t):
    k = eout(win(t, 0.35, 1.3)) * (1 - win(t, on('1', 1) + 0.6, on('1', 1) + 1.2))
    if k <= 0:
        return
    band = np.exp(-((_yy - 860) / 330) ** 2)
    a *= (1 - 0.45 * k * band)[..., None]
    put(a, text('HULK MARKETING PRESENTS', F('cinzel', 30), (235, 235, 230), True, 26, 6), W / 2, 640 - 10 * (1 - k), k)
    put(a, text('WILD', F('cinzelb', 150), (255, 255, 255), True, 30, 14), W / 2, 790, k, 0.96 + 0.04 * k)
    put(a, text('BUSINESS', F('cinzelb', 110), (255, 255, 255), True, 30, 10), W / 2, 930, k, 0.96 + 0.04 * k)
    lw = int(360 * k)
    cv2.line(a, (W // 2 - lw, 1020), (W // 2 + lw, 1020), (1, 1, 1), 2, cv2.LINE_AA)
    put(a, text('A NATURE DOCUMENTARY', F('cinzel', 34), LIME8, True, 26, 5), W / 2, 1070, k)


def lower_third(a, t, t0, t1, name, latin, col=(255, 255, 255)):
    k = min(eout(win(t, t0, t0 + 0.6)), 1 - win(t, t1 - 0.4, t1))
    if k <= 0:
        return
    x0, y = 70, 1400
    band = np.exp(-((_yy - y) / 130) ** 2) * np.clip(1 - _xx / 1000, 0, 1) ** 0.8
    a *= (1 - 0.55 * k * band)[..., None]
    lw = int(600 * eout(win(t, t0, t0 + 0.8)))
    cv2.line(a, (x0, y), (x0 + lw, y), (1, 1, 1), 3, cv2.LINE_AA)
    s1 = text(name, F('cinzel', 50), col, True, 20, 3)
    s2 = text(latin, F('cinzel', 40), LIME8, True, 20, 2)
    put(a, s1, x0 + s1.shape[1] / 2 - 20 - 30 * (1 - k), y - 50, k)
    put(a, s2, x0 + s2.shape[1] / 2 - 20 - 30 * (1 - k), y + 50, k)


def timecode(a, t, t0, t1, txt):
    k = min(win(t, t0, t0 + 0.3), 1 - win(t, t1 - 0.3, t1))
    if k <= 0:
        return
    cv2.circle(a, (88, 150), 11, (0.92, 0.2, 0.2), -1, cv2.LINE_AA) if int(t * 2) % 2 == 0 else None
    put(a, text(txt, F('cinzel', 36), (255, 255, 255), True, 20, 4), 120 + text(txt, F('cinzel', 36), (255, 255, 255), True, 20, 4).shape[1] / 2 - 20, 150, k)


CAPS = {'1': ['Here, in the wild, we find one of', 'nature’s hardest-working creatures.'],
        '2': ['It rises before the sun.'],
        '3': ['By night, it attempts an ancient ritual.', 'Posting on Instagram.'],
        '4': ['The results… are mixed.'],
        '5': ['Its rival, however, has adapted.'],
        '6': ['With Hulk Marketing doing the marketing,', 'the owner can finally do what it does best.'],
        '7': ['Help protect this rare and', 'hard-working species.']}


def caption(a, t):
    for k, lines in CAPS.items():
        t0, t1 = VS[k] - 0.1, VS[k] + VD[k] + 0.2
        if k == '7':
            t1 = END_T + 0.2
        if not (t0 <= t <= t1):
            continue
        al = min(win(t, t0, t0 + 0.25), 1 - win(t, t1 - 0.25, t1))
        for i, ln in enumerate(lines):
            put(a, text(ln, F('bold', 44)), W / 2, 1700 + i * 64 + (1 - eout(win(t, t0, t0 + 0.35))) * 20, al)


CRICKET = emoji('🦗', 120)


def likes_bubble():
    w, h = 400, 150
    im = Image.new('RGBA', (w + 40, h + 60), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 30, w + 20, h + 30), radius=40, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), radius=40, fill=(235, 58, 82))
    d.polygon([(80, h + 18), (120, h + 18), (90, h + 52)], fill=(235, 58, 82))
    hx, hy = 100, 20 + h / 2
    d.polygon([(hx, hy + 30), (hx - 34, hy - 4), (hx - 30, hy - 26), (hx - 14, hy - 32), (hx, hy - 18),
               (hx + 14, hy - 32), (hx + 30, hy - 26), (hx + 34, hy - 4)], fill=(255, 255, 255))
    d.text((158, 20 + h / 2), '2 likes', font=F('black', 66), fill=(255, 255, 255), anchor='lm')
    return to_f(im)


LIKES = likes_bubble()


def notif_card(icon, title_, body):
    w, h = 760, 150
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 30, w + 20, h + 30), radius=34, fill=(0, 0, 0, 110))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), radius=34, fill=(250, 250, 248, 245))
    d.rounded_rectangle((44, 44, 146, 146), radius=24, fill=LIME8)
    ic = Image.fromarray((emoji(icon, 62) * 255).astype(np.uint8), 'RGBA')
    im.alpha_composite(ic, (95 - ic.width // 2, 95 - ic.height // 2))
    d.text((172, 70), title_, font=F('bold', 38), fill=INK8, anchor='lm')
    d.text((172, 122), body, font=F('reg', 32), fill=(80, 84, 90), anchor='lm')
    return to_f(im)


NOTIFS = [notif_card('📅', 'New booking', 'Table for 4, Saturday 1pm'),
          notif_card('⭐', 'New 5-star review', '“Best coffee on the high street.”'),
          notif_card('💬', '12 new messages', 'Customers asking about catering')]


def chip(label):
    f = F('bold', 40)
    tw = int(f.getlength(label))
    w, h = tw + 130, 88
    im = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((15, 22, w + 15, h + 22), radius=44, fill=(0, 0, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((15, 15, w + 15, h + 15), radius=44, fill=INK8 + (240,))
    d.ellipse((32, 30, 92, 90), fill=LIME8)
    d.line((47, 61, 58, 73, 78, 48), fill=INK8, width=7, joint='curve')
    d.text((112, 15 + h / 2), label, font=f, fill=(255, 255, 255), anchor='lm')
    return to_f(im)


CHIPS = [chip('Social media'), chip('Google'), chip('Ads')]


def fix_overlay(a, t, M):
    t0 = CUTS[6]
    if not (t0 + TR / 2 <= t < CUTS[7] - TR / 2):
        return
    fade = 1 - win(t, CUTS[7] - TR / 2 - 0.3, CUTS[7] - TR / 2)
    keep = a.copy()
    # the phone on the counter glows and notifications rise from it
    px, py = M @ np.float32([1390, 1428, 1])
    g = np.exp(-(((_xx - px) / 90) ** 2 + ((_yy - py) / 40) ** 2))[..., None]
    a += g * LIME * 0.35 * (0.6 + 0.4 * math.sin(t * 6))
    for i, nc in enumerate(NOTIFS):
        ts = on('6', 0) + 0.4 + i * 0.9
        k = eout(win(t, ts, ts + 0.5))
        if k <= 0:
            continue
        rise = 1 - k
        y = 1330 - i * 150 + rise * 160
        put(a, nc, W / 2 - 40, y, k, 0.66 + 0.12 * k)
    for i, c in enumerate(CHIPS):
        ts = on('6', 1) + 0.2 + i * 0.3
        k = back(win(t, ts, ts + 0.45), 1.4)
        if k <= 0:
            continue
        ws = [cc.shape[1] - 16 for cc in CHIPS]
        x0 = (W - (sum(ws) + 16 * (len(ws) - 1))) / 2
        x = x0 + sum(ws[:i]) + 16 * i + ws[i] / 2
        put(a, c, x, 760, min(1, k * 1.4), 0.6 + 0.4 * min(1.2, k))
    put(a, BADGE, W - 40 - BADGE.shape[1] / 2, 100, eout(win(t, t0 + TR / 2, t0 + TR / 2 + 0.5)))
    a[:] = keep * (1 - fade) + a * fade


def results_overlay(a, t):
    t0 = on('4', 1)
    if not (t0 - 0.1 <= t < CUTS[5] - TR / 2):
        return
    k = eout(win(t, t0, t0 + 0.3)) * (1 - win(t, CUTS[5] - TR / 2 - 0.25, CUTS[5] - TR / 2))
    put(a, LIKES, 330, 520, k, 0.7 + 0.3 * back(win(t, t0, t0 + 0.45), 1.8))
    hop = abs(math.sin((t - t0) * 7)) * 30
    put(a, CRICKET, 260, 1240 - hop, k, 1.0, 10 * math.sin((t - t0) * 7))
    put(a, text('chirp… chirp…', F('cinzel', 40), (255, 255, 255), True, 20, 3), 290, 1350, k)


# ------------------------------------------------------------------ the end card: the last shot folds into a 3D card
def end_card(t, last):
    p = ease(win(t, END_T - 0.1, END_T + 0.9))
    out = BACK.copy()
    s = 1 - 0.46 * p
    ang = math.radians(16 * p)
    hw, hh = W / 2 * s, H / 2 * s
    yc = -260 * p
    pts = np.float32([(-hw, -hh + yc, 0), (hw, -hh + yc, 0), (hw, hh + yc, 0), (-hw, hh + yc, 0)])
    pts = roty(pts, ang, np.float32([0, yc, 0]))
    pts = rotx(pts, math.radians(-5 * p), np.float32([0, yc, 0]))
    shadow = np.zeros((H, W), np.float32)
    cv2.fillPoly(shadow, [np.int32(project(pts + np.float32([30, 40, 0])))], 1.0)
    out *= (1 - cv2.GaussianBlur(shadow, (0, 0), 30) * 0.6 * p)[..., None]
    draw_face(out, last, pts, 1.0)
    edge = np.zeros((H, W), np.float32)
    cv2.polylines(edge, [np.int32(project(pts))], True, 1.0, 4, cv2.LINE_AA)
    out = out * (1 - edge[..., None] * p) + LIME * edge[..., None] * p
    ks = [eout(win(t, END_T + d_, END_T + d_ + 0.5)) for d_ in (0.6, 0.9, 1.2, 1.5)]
    put(out, text('STATUS: THRIVING', F('cinzel', 42), LIME8, True, 20, 4), W / 2, 1420, ks[0])
    bf = F('black', 52)
    lab = 'Get your free audit'
    tw = int(bf.getlength(lab))
    bw, bh = tw + 180, 120
    im = Image.new('RGBA', (bw + 40, bh + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, bw + 20, bh + 20), radius=60, fill=LIME8)
    d.text((76, 20 + bh / 2), lab, font=bf, fill=INK8, anchor='lm')
    ax, ay = 76 + tw + 32, 20 + bh / 2
    d.line((ax, ay, ax + 44, ay), fill=INK8, width=10)
    d.line((ax + 24, ay - 20, ax + 44, ay, ax + 24, ay + 20), fill=INK8, width=10, joint='curve')
    put(out, to_f(im), W / 2, 1560, ks[1], 0.92 + 0.08 * back(win(t, END_T + 0.9, END_T + 1.4)))
    put(out, text('hulkmarketing.co.uk/audit/', F('bold', 44)), W / 2, 1690, ks[2])
    put(out, LOGO_L, W / 2, 1815, ks[3], 0.6)
    return out


# ------------------------------------------------------------------ frame
def frame(t):
    i = max(k for k in range(len(CUTS)) if t >= CUTS[k])
    M = None
    if t >= END_T + 0.0 and i >= 8:
        last, _ = scene_img(7, min(t, END_T))
        a = end_card(t, last)
    else:
        i = min(i, 7)
        a, M = scene_img(i, t)
        # transitions around each cut
        for j in range(1, 8):
            c = CUTS[j]
            if c - TR / 2 <= t < c + TR / 2:
                A, _ = scene_img(j - 1, t)
                B, M = scene_img(j, t)
                a = transition(KINDS[j - 1], A, B, (t - (c - TR / 2)) / TR)
        if END_T - 0.1 <= t < END_T:
            pass
        # documentary overlays
        title(a, t)
        lower_third(a, t, CUTS[1] + TR / 2 + 0.1, CUTS[2] - TR / 2 - 0.05, 'THE SMALL BUSINESS OWNER', 'Proprietor exhaustus')
        timecode(a, t, CUTS[2] + TR / 2, CUTS[3] - TR / 2, '06:00  ·  THE HIGH STREET')
        timecode(a, t, CUTS[3] + TR / 2, CUTS[5] - TR / 2, '23:07  ·  THE NEST')
        results_overlay(a, t)
        lower_third(a, t, CUTS[5] + TR / 2 + 0.1, CUTS[6] - TR / 2 - 0.05, 'THE RIVAL', 'Competitor adaptus')
        if M is not None and i == 6:
            fix_overlay(a, t, M)
        lower_third(a, t, CUTS[7] + TR / 2 + 0.1, END_T - 0.15, 'THE OWNER, THRIVING', 'Proprietor relaxus')
        caption(a, t)
    rr = np.hypot(_xx / W - 0.5, (_yy / H - 0.5) * 0.9)
    a = a * (1 - 0.32 * np.clip(rr * 1.6 - 0.35, 0, 1) ** 1.5)[..., None]
    a += np.random.default_rng(int(t * FPS)).normal(0, 0.012, (H, W))[..., None].astype(np.float32)
    a = a * min(1.0, t / 0.5) * (1 - win(t, DUR - 0.5, DUR))
    return np.clip(a, 0, 1)


def in_motion(t):
    if any(c - TR / 2 - 0.02 <= t < c + TR / 2 + 0.02 for c in CUTS[1:8]):
        return True
    return END_T - 0.1 <= t < END_T + 0.95


def frame_mb(t, n=4):
    if not in_motion(t):
        return frame(t)
    acc = np.zeros((H, W, 3), np.float32)
    for k in range(n):
        acc += frame(t + (k - (n - 1) / 2) / (n * FPS))
    return acc / n


def main():
    if len(sys.argv) > 2 and sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            tt = float(ts)
            p = f'{SCRATCH}/wild_{tt:05.2f}.jpg'
            Image.fromarray((frame_mb(tt) * 255).astype(np.uint8)).save(p, quality=88)
            print(p)
        return
    print('timeline', VS, 'cuts', [round(c, 2) for c in CUTS], 'DUR', DUR)
    subprocess.run([sys.executable, os.path.join(HERE, 'audio_wild.py')], check=True)
    wav = f'{WS}/audio/mix.wav'
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for f in range(n):
        p.stdin.write((frame_mb(f / FPS) * 255).astype(np.uint8).tobytes())
        if f % 150 == 0:
            print('frame', f, '/', n, flush=True)
    p.stdin.close()
    p.wait()
    print('wrote', OUT)


if __name__ == '__main__':
    main()
