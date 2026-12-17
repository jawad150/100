"""Hulk Marketing carousel "Case File: The Missing Customers" - 9 slides, 1080x1350, drawn in code (no credits).
A noir detective desk under a single warm lamp: a manila case folder, plastic evidence bags with red EVIDENCE strips,
typewritten labels, handwritten detective notes, a cork evidence board with red string, an UNSOLVED stamp that turns
into a Hulk-lime CASE CLOSED, and a business card with the CTA.
-> reel/hulk_marketing/case_file_missing_customers/slide_01.jpg ... slide_09.jpg + overview.jpg + PDF"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
POP = f'{ROOT}/workspace_sol/fonts/Poppins-{{}}.ttf'
TYPE = f'{ROOT}/workspace_hulkcase/fonts/SpecialElite.ttf'
HAND = f'{ROOT}/workspace_ofcal/fonts/Caveat.ttf'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
OUT = f'{ROOT}/reel/hulk_marketing/case_file_missing_customers'
S = 2
W, H = 1080, 1350
INK, LIME, WHITE = (16, 18, 21), (157, 239, 105), (255, 255, 255)
RED = (196, 36, 36)
PAPER = (242, 236, 222)
MANILA = (212, 172, 108)
TYPEC = (40, 36, 34)
PENBLUE = (32, 48, 110)
TOTAL = 9
rng = np.random.default_rng(47)


def PF(w, s):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium'}
    return ImageFont.truetype(POP.format(names[w]), int(s * S))


def TF(s):
    return ImageFont.truetype(TYPE, int(s * S))


def HF(s, wght=650):
    f = ImageFont.truetype(HAND, int(s * S))
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def P(*v):
    return [x * S for x in v]


def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if font.getlength(t) <= maxw * S or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


def noise(h, w, cy, cx, seed):
    r = np.random.default_rng(seed)
    a = r.random((h // cy + 2, w // cx + 2)).astype(np.float32)
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(np.float32) / 255 - 0.5


# ------------------------------------------------------------------ the desk
def desk(seed=0, lamp=(0.38, 0.30)):
    h, w = H * S, W * S
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    warp = noise(h, w, 260 * S, 260 * S, 1 + seed) * 14 * S
    fine = np.sin((yy + warp) * 2 * np.pi / (7 * S))
    mid = np.sin((yy + warp * 1.8) * 2 * np.pi / (44 * S))
    fib = noise(h, w, 3 * S, 220 * S, 5 + seed) + 0.6 * noise(h, w, 2 * S, 90 * S, 6 + seed)
    base = np.array([84, 54, 36], np.float32)
    img = base * (1 + 0.04 * fine[..., None] + 0.07 * mid[..., None] + 0.2 * fib[..., None])
    img *= (1 - 0.5 * np.exp(-(((yy % (300 * S)) - 1.5 * S) / (2.2 * S)) ** 2))[..., None]
    img += np.random.default_rng(4).normal(0, 1.6, (h, w))[..., None]
    yn, xn = yy / h, xx / w
    pool = np.exp(-(((xn - lamp[0]) / 0.62) ** 2 + ((yn - lamp[1]) / 0.55) ** 2))
    img *= (0.30 + 1.05 * pool)[..., None]
    img *= np.array([1.08, 0.98, 0.86], np.float32)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')


def lamp_light(im, lamp=(0.38, 0.30)):
    """warm light on top of everything, so the objects sit in the same pool of light"""
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    pool = np.exp(-(((xx / w - lamp[0]) / 0.75) ** 2 + ((yy / h - lamp[1]) / 0.7) ** 2))
    k = 0.62 + 0.45 * pool
    a[..., :3] *= k[..., None] * np.array([1.03, 1.0, 0.93], np.float32)
    vig = np.clip(np.hypot(xx / w - 0.5, yy / h - 0.5) * 1.5 - 0.3, 0, 1)
    a[..., :3] *= (1 - 0.35 * vig ** 1.4)[..., None]
    a[..., :3] += np.random.default_rng(9).normal(0, 2.4, (h, w))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def drop_shadow(im, obj, x, y, blur=14, off=(14, 20), alpha=0.6):
    sh = Image.new('RGBA', obj.size, (8, 4, 2, 255))
    sh.putalpha(obj.split()[3].point(lambda v: int(v * alpha)))
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    lay.alpha_composite(sh, (int(x + off[0] * S), int(y + off[1] * S)))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur * S)))
    im.alpha_composite(obj, (int(x), int(y)))


def place(im, obj, cx, cy, ang=0, **kw):
    r = obj.rotate(ang, resample=Image.BICUBIC, expand=True)
    drop_shadow(im, r, cx * S - r.width / 2, cy * S - r.height / 2, **kw)


def canvas(w, h):
    return Image.new('RGBA', (int(w * S), int(h * S)), (0, 0, 0, 0))


def paper_tex(im, amount=3.0):
    a = np.asarray(im).astype(np.float32)
    m = a[..., 3:4] > 0
    a[..., :3] += np.random.default_rng(int(rng.integers(0, 1e6))).normal(0, amount, a.shape[:2])[..., None] * m
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


# ------------------------------------------------------------------ objects
def shopfront(w=420, h=320, blurry=False):
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rectangle(P(0, 0, w, h), fill=(150, 78, 60))
    for y in range(0, h, 16):                                    # bricks
        off = 0 if (y // 16) % 2 else 20
        for x in range(-off, w, 40):
            d.rectangle(P(x + 1, y + 1, x + 38, y + 14), fill=(162 + int(rng.integers(-10, 10)), 86, 64))
    d.rectangle(P(20, 30, w - 20, 92), fill=(26, 40, 52))
    d.text(P(w / 2, 61), "DAVE'S BARBERS", font=PF('black', 30), fill=(236, 220, 170), anchor='mm')
    d.rectangle(P(30, 110, 250, 290), fill=(52, 70, 84))
    d.rectangle(P(36, 116, 244, 284), fill=(120, 150, 160))
    d.line(P(140, 116, 140, 284), fill=(52, 70, 84), width=6 * S)
    d.rectangle(P(280, 110, 380, 300), fill=(30, 46, 58))
    d.ellipse(P(360, 200, 370, 210), fill=(210, 180, 90))
    # barber pole
    d.rounded_rectangle(P(256, 120, 272, 230), radius=8 * S, fill=WHITE)
    for k in range(7):
        y = 120 + k * 16
        d.polygon(P(256, y, 272, y + 8, 272, y + 14, 256, y + 6), fill=(200, 40, 40) if k % 2 == 0 else (40, 70, 160))
    d.rectangle(P(0, h - 14, w, h), fill=(90, 90, 96))
    if blurry:
        im = im.filter(ImageFilter.GaussianBlur(7 * S))
        a = np.asarray(im).astype(np.float32)
        a[..., :3] = a[..., :3] * 0.62 + np.array([60, 60, 70]) * 0.38      # dull and dark
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    return im


def polaroid(photo, caption=None, w=None):
    pw, ph = photo.width / S, photo.height / S
    w = pw + 40
    im = canvas(w, ph + 110)
    d = ImageDraw.Draw(im)
    d.rectangle(P(0, 0, w, ph + 110), fill=(246, 244, 238))
    im.alpha_composite(photo, (20 * S, 20 * S))
    if caption:
        d.text(P(w / 2, ph + 64), caption, font=HF(34), fill=PENBLUE, anchor='mm')
    return paper_tex(im, 2)


def stars(d, x, y, n, size=26, total=5):
    for i in range(total):
        cx = x + i * (size + 8) + size / 2
        pts = [((cx + size / 2 * math.cos(math.radians(-90 + k * 36)) * (1 if k % 2 == 0 else 0.45)) * S,
                (y + size / 2 + size / 2 * math.sin(math.radians(-90 + k * 36)) * (1 if k % 2 == 0 else 0.45)) * S) for k in range(10)]
        d.polygon(pts, fill=(246, 180, 30) if i < n else (206, 208, 212))


def review_card():
    w, h = 460, 300
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(0, 0, w, h), radius=18 * S, fill=WHITE)
    d.ellipse(P(26, 26, 86, 86), fill=(120, 140, 200))
    d.text(P(56, 56), 'J', font=PF('xb', 30), fill=WHITE, anchor='mm')
    d.text(P(104, 30), 'James T.', font=PF('bold', 26), fill=(40, 40, 44))
    stars(d, 104, 64, 2)
    d.text(P(300, 70), '14 months ago', font=PF('med', 18), fill=(130, 134, 140))
    y = 116
    for ln in wrap('“Waited 40 minutes. Rang twice, nobody picked up.”', PF('med', 24), w - 52):
        d.text(P(26, y), ln, font=PF('med', 24), fill=(50, 52, 56))
        y += 34
    d.line(P(26, 214, w - 26, 214), fill=(226, 228, 232), width=2 * S)
    d.text(P(26, 232), 'Response from the owner', font=PF('sb', 20), fill=(110, 114, 120))
    d.text(P(26, 260), 'none', font=PF('bold', 22), fill=RED)
    return im


def hours_card():
    w, h = 440, 400
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(0, 0, w, h), radius=18 * S, fill=WHITE)
    d.text(P(28, 26), "Dave's Barbers", font=PF('xb', 28), fill=(40, 40, 44))
    d.text(P(28, 64), 'Opening hours', font=PF('med', 20), fill=(120, 124, 130))
    rows = [('Monday', '9am to 6pm'), ('Tuesday', '9am to 6pm'), ('Wednesday', '9am to 6pm'), ('Thursday', '9am to 7pm'),
            ('Friday', '9am to 7pm'), ('Saturday', 'Closed'), ('Sunday', 'Closed')]
    for i, (dname, t) in enumerate(rows):
        y = 108 + i * 40
        d.text(P(28, y), dname, font=PF('sb', 22), fill=(60, 62, 66))
        d.text(P(w - 28, y), t, font=PF('sb', 22), fill=RED if dname == 'Saturday' else (60, 62, 66), anchor='ra')
    # red marker ring around Saturday
    y = 108 + 5 * 40 + 14
    pts = []
    for k in range(70):
        a = k / 69 * (2 * math.pi + 0.4)
        pts.append(((w / 2 + math.cos(a) * (w / 2 - 6)) * S, (y + math.sin(a) * 26) * S))
    d.line(pts, fill=RED, width=4 * S, joint='curve')
    return im


def browser_card():
    w, h = 460, 340
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(0, 0, w, h), radius=16 * S, fill=WHITE)
    d.rounded_rectangle(P(0, 0, w, 52), radius=16 * S, fill=(226, 228, 232))
    d.rectangle(P(0, 30, w, 52), fill=(226, 228, 232))
    for i, c in enumerate(((236, 96, 90), (242, 190, 60), (90, 196, 90))):
        d.ellipse(P(18 + i * 22, 18, 32 + i * 22, 32), fill=c)
    d.rounded_rectangle(P(100, 14, w - 18, 38), radius=12 * S, fill=WHITE)
    d.text(P(116, 26), 'www.  ·  loading', font=PF('med', 16), fill=(140, 144, 150), anchor='lm')
    cx, cy = w / 2, 170
    for k in range(12):
        a = math.radians(k * 30)
        al = int(60 + 195 * (k / 11))
        d.line(P(cx + 26 * math.cos(a), cy + 26 * math.sin(a), cx + 44 * math.cos(a), cy + 44 * math.sin(a)), fill=(120, 124, 130, al), width=6 * S)
    d.text(P(cx, 250), '9.2 seconds', font=PF('black', 40), fill=RED, anchor='mm')
    d.text(P(cx, 292), 'still loading…', font=PF('med', 20), fill=(130, 134, 140), anchor='mm')
    return im


def evidence_bag(item, exhibit, desc, found):
    iw, ih = item.width / S, item.height / S
    w, h = iw + 80, ih + 220
    im = canvas(w, h)
    # the item inside, slightly smaller look under plastic
    im.alpha_composite(item, (40 * S, 70 * S))
    bagl = canvas(w, h)
    d = ImageDraw.Draw(bagl)
    # plastic
    d.rounded_rectangle(P(0, 0, w, h), radius=10 * S, fill=(235, 240, 245, 40), outline=(255, 255, 255, 120), width=2 * S)
    # zip strip + red evidence band
    d.rectangle(P(0, 0, w, 16), fill=(255, 255, 255, 110))
    d.rectangle(P(0, 22, w, 56), fill=RED + (235,))
    d.text(P(w / 2, 39), 'EVIDENCE', font=PF('black', 24), fill=WHITE, anchor='mm')
    # typed label on the bag
    ly = ih + 90
    d.rectangle(P(20, ly, w - 20, h - 18), fill=(250, 248, 240, 245))
    d.text(P(36, ly + 14), f'EXHIBIT {exhibit}', font=TF(30), fill=RED)
    d.text(P(36, ly + 56), desc, font=TF(22), fill=TYPEC)
    d.text(P(36, ly + 88), found, font=TF(20), fill=(110, 100, 96))
    im.alpha_composite(bagl)
    im = paper_tex(im, 1.2)
    # plastic highlights / crinkles
    lay = canvas(w, h)
    g = ImageDraw.Draw(lay)
    for _ in range(9):
        x = rng.uniform(0, w)
        g.line(P(x, rng.uniform(0, 40), x + rng.uniform(-60, 60), h - rng.uniform(0, 60)), fill=(255, 255, 255, int(rng.uniform(20, 55))), width=int(rng.uniform(3, 10)) * S)
    g.polygon(P(w * 0.6, 0, w * 0.78, 0, w * 0.3, h, w * 0.14, h), fill=(255, 255, 255, 26))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3 * S)))
    return im


def notepad(lines_text, w=430, size=40, title='DETECTIVE NOTES'):
    f = HF(size)
    lines = []
    for t in lines_text:
        lines += wrap(t, f, w - 70)
    h = 90 + len(lines) * size * 1.18 + 40
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rectangle(P(0, 0, w, h), fill=(250, 238, 160))
    d.rectangle(P(0, 0, w, 40), fill=(60, 60, 66))
    for k in range(12):
        d.ellipse(P(20 + k * (w - 40) / 11 - 6, 14, 20 + k * (w - 40) / 11 + 6, 26), fill=(200, 200, 205))
    d.text(P(30, 58), title, font=TF(20), fill=(140, 110, 60))
    for k in range(int((h - 100) / (size * 1.18)) + 1):
        y = 96 + k * size * 1.18 + size * 0.95
        d.line(P(16, y, w - 16, y), fill=(160, 190, 220), width=1 * S)
    d.line(P(56, 40, 56, h), fill=(230, 130, 130), width=2 * S)
    y = 92
    for ln in lines:
        d.text(P(70, y), ln, font=f, fill=PENBLUE)
        y += size * 1.18
    return paper_tex(im, 2.2)


def stamp(text, col, size=64, pad=22, filled=False):
    f = PF('black', size)
    tw = f.getlength(text) / S
    w, h = tw + pad * 2, size * 1.45
    im = canvas(w + 10, h + 10)
    d = ImageDraw.Draw(im)
    if filled:
        d.rounded_rectangle(P(5, 5, w + 5, h + 5), radius=10 * S, fill=col + (245,), outline=INK + (245,), width=5 * S)
        d.text(P(w / 2 + 5, h / 2 + 7), text, font=f, fill=INK + (250,), anchor='mm')
    else:
        d.rounded_rectangle(P(5, 5, w + 5, h + 5), radius=10 * S, outline=col + (240,), width=6 * S)
        d.text(P(w / 2 + 5, h / 2 + 7), text, font=f, fill=col + (240,), anchor='mm')
    a = np.asarray(im).astype(np.float32)
    a[..., 3] *= np.clip(np.random.default_rng(int(rng.integers(0, 1e6))).uniform(0.45, 1.0, a.shape[:2]) * 1.25, 0, 1)
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def folder(w=760, h=980, label_lines=None, open_=False):
    im = canvas(w, h + 50)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(0, 50, w, h + 50), radius=14 * S, fill=MANILA)
    d.rounded_rectangle(P(40, 8, 300, 70), radius=12 * S, fill=MANILA)
    d.text(P(70, 26), 'CASE No. 047', font=TF(24), fill=(90, 66, 34))
    a = np.asarray(im).astype(np.float32)
    m = a[..., 3:4] > 0
    a[..., :3] += noise(a.shape[0], a.shape[1], 40, 40, 11)[..., None] * 18 * m + np.random.default_rng(3).normal(0, 3, a.shape[:2])[..., None] * m
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    d.line(P(0, 110, w, 110), fill=(180, 140, 84), width=2 * S)
    if label_lines:
        lw, lh = 560, 230
        x0, y0 = (w - lw) / 2, 330
        d.rectangle(P(x0, y0, x0 + lw, y0 + lh), fill=(250, 248, 240))
        d.rectangle(P(x0, y0, x0 + lw, y0 + 44), fill=INK)
        d.text(P(x0 + 24, y0 + 22), 'HULK MARKETING  ·  INVESTIGATIONS', font=TF(20), fill=LIME, anchor='lm')
        y = y0 + 70
        for i, (t, s) in enumerate(label_lines):
            d.text(P(x0 + 24, y), t, font=TF(s), fill=TYPEC)
            y += s * 1.3
    return im


def sheet(title, rows, w=640, h=760, check=False):
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rectangle(P(0, 0, w, h), fill=PAPER)
    d.text(P(44, 50), title, font=TF(34), fill=TYPEC)
    d.line(P(44, 100, w - 44, 100), fill=TYPEC, width=2 * S)
    y = 130
    for lab, val in rows:
        if check:
            d.rounded_rectangle(P(44, y + 2, 84, y + 42), radius=8 * S, fill=LIME)
            d.line(P(52, y + 22, 62, y + 32, 78, y + 12), fill=INK, width=5 * S, joint='curve')
            for ln in wrap(lab, TF(32), w - 160):
                d.text(P(104, y + 4), ln, font=TF(32), fill=TYPEC)
                y += 44
            y += 34
        else:
            d.text(P(44, y), lab, font=TF(22), fill=(120, 108, 100))
            fv = TF(30)
            yy = y + 30
            for ln in wrap(val, fv, w - 88):
                d.text(P(44, yy), ln, font=fv, fill=TYPEC)
                yy += 40
            y = yy + 22
    return paper_tex(im, 2.4)


def paperclip():
    im = canvas(40, 110)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(4, 4, 36, 106), radius=16 * S, outline=(190, 194, 200), width=4 * S)
    d.rounded_rectangle(P(12, 18, 28, 86), radius=8 * S, outline=(190, 194, 200), width=4 * S)
    return im


def magnifier():
    im = canvas(420, 420)
    d = ImageDraw.Draw(im)
    d.line(P(250, 250, 400, 400), fill=(54, 34, 22), width=34 * S)
    d.line(P(250, 250, 400, 400), fill=(84, 54, 34), width=20 * S)
    d.ellipse(P(20, 20, 290, 290), fill=(170, 176, 186))
    d.ellipse(P(36, 36, 274, 274), fill=(210, 225, 235, 70))
    d.arc(P(56, 56, 254, 254), 200, 260, fill=(255, 255, 255, 160), width=8 * S)
    return im


def chrome(im, n, label='swipe to investigate'):
    lg = Image.open(LOGO).convert('RGBA')
    lw = 180
    lg = lg.resize((lw * S, int(lg.height * lw / lg.width * S)), Image.LANCZOS)
    im.alpha_composite(lg, (44 * S, 44 * S))
    d = ImageDraw.Draw(im)
    d.text(P(W - 44, 58), f'CASE No. 047  ·  {n}/{TOTAL}', font=TF(24), fill=(236, 226, 206), anchor='ra')
    if n < TOTAL:
        d.text(P(W - 96, 1300), label, font=TF(24), fill=(236, 226, 206), anchor='rm')
        d.line(P(W - 84, 1300, W - 48, 1300), fill=LIME, width=5 * S)
        d.line(P(W - 62, 1288, W - 48, 1300, W - 62, 1312), fill=LIME, width=5 * S, joint='curve')


def headline(im, txt, sub=None, y=128):
    d = ImageDraw.Draw(im)
    lay = canvas(W, 240)
    ld = ImageDraw.Draw(lay)
    ld.text(P(W / 2, 30), txt, font=PF('black', 54), fill=(0, 0, 0, 170), anchor='mt')
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8 * S)), (0, int((y - 26) * S)))
    d.text(P(W / 2, y), txt, font=PF('black', 54), fill=WHITE, anchor='mt')
    if sub:
        d.text(P(W / 2, y + 72), sub, font=PF('sb', 30), fill=LIME, anchor='mt')


# ------------------------------------------------------------------ slides
def s1():
    im = desk(0)
    place(im, magnifier(), 920, 1170, -20, blur=16, off=(16, 24), alpha=0.65)
    f = folder(760, 900, [('THE CASE OF THE', 34), ('MISSING CUSTOMERS', 40), ('Victim: a local business', 24)])
    place(im, f, 520, 700, -3, blur=18, off=(16, 24), alpha=0.65)
    place(im, stamp('UNSOLVED', RED, 74), 560, 980, 9, blur=2, off=(2, 3), alpha=0.25)
    place(im, paperclip(), 230, 300, -12, blur=4, off=(4, 6), alpha=0.5)
    im = lamp_light(im)
    headline(im, 'Where did the customers go?', None, 132)
    chrome(im, 1)
    return im


def s2():
    im = desk(1)
    place(im, folder(820, 1040), 540, 760, 2, blur=18, alpha=0.65)
    sh = sheet('VICTIM PROFILE', [('NAME', "Dave's Barbers"), ('TRADING', '22 years'), ('KNOWN FOR', 'Great cuts. Loyal locals.'),
                                  ('REPORTED', 'Customers down 40%')], 600, 700)
    place(im, sh, 470, 760, -2)
    place(im, polaroid(shopfront(300, 230), 'Dave’s, 2019'), 820, 520, 8)
    place(im, paperclip(), 760, 400, 20, blur=4, off=(4, 6), alpha=0.5)
    place(im, notepad(['Good business.', 'So where did everyone go?'], 400, 40), 800, 1110, -5)
    im = lamp_light(im)
    headline(im, 'The victim', None, 128)
    chrome(im, 2)
    return im


def exhibit_slide(n, letter, item, desc, found, notes, seed):
    im = desk(seed)
    bag = evidence_bag(item, letter, desc, found)
    bag = bag.resize((int(bag.width * 1.22), int(bag.height * 1.22)), Image.LANCZOS)
    place(im, bag, 480, 660, -3, blur=16, off=(16, 22), alpha=0.6)
    place(im, notepad(notes, 400, 40), 820, 1128, 5)
    im = lamp_light(im)
    headline(im, f'Exhibit {letter}', None, 128)
    chrome(im, n)
    return im


def s3():
    return exhibit_slide(3, 'A', polaroid(shopfront(420, 320, blurry=True)), 'Main shopfront photo', 'Taken: 2019. Still online.',
                         ['Blurry. Dark. 7 years old.', 'Looks closed down.'], 2)


def s4():
    return exhibit_slide(4, 'B', review_card(), '2-star review, Google', 'Found: top of the page',
                         ['No reply for 14 months.', 'Everyone reads it.'], 3)


def s5():
    return exhibit_slide(5, 'C', hours_card(), 'Opening hours, Google', 'Saturday listed: CLOSED',
                         ['He’s open 9 to 5 on Saturdays.', 'His busiest day. Gone.'], 4)


def s6():
    return exhibit_slide(6, 'D', browser_card(), 'Website, on a phone', 'Load time: 9.2 seconds',
                         ['Most people won’t wait.', 'They book elsewhere.'], 5)


def mini(item, s=0.42):
    return item.resize((int(item.width * s), int(item.height * s)), Image.LANCZOS)


def s7():
    im = desk(6)
    # cork board
    bw, bh = 980, 1060
    board = canvas(bw, bh)
    a = np.zeros((int(bh * S), int(bw * S), 4), np.float32)
    a[..., :3] = np.array([176, 128, 82], np.float32) * (1 + 0.22 * noise(a.shape[0], a.shape[1], 6, 6, 21)[..., None]
                                                         + 0.12 * noise(a.shape[0], a.shape[1], 40, 40, 22)[..., None])
    a[..., 3] = 255
    board = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    bd = ImageDraw.Draw(board)
    bd.rectangle(P(0, 0, bw, bh), outline=(70, 46, 30), width=22 * S)
    items = [(polaroid(shopfront(300, 230, blurry=True)), 250, 300, -6), (review_card(), 730, 290, 5),
             (hours_card(), 250, 790, 4), (browser_card(), 730, 800, -4)]
    centre = (490, 545)
    strings = []
    for it, x, y, ang in items:
        m_ = mini(it, 0.62 if it.width / S < 400 else 0.58)
        r = m_.rotate(ang, resample=Image.BICUBIC, expand=True)
        drop_shadow(board, r, x * S - r.width / 2, y * S - r.height / 2, blur=6, off=(6, 8), alpha=0.5)
        strings.append((x, (y + r.height / S / 2 - 14) if y < centre[1] else (y - r.height / S / 2 + 14)))
    # suspect card
    card = canvas(420, 220)
    cd = ImageDraw.Draw(card)
    cd.rectangle(P(0, 0, 420, 220), fill=(250, 248, 240))
    cd.rectangle(P(0, 0, 420, 50), fill=INK)
    cd.text(P(210, 25), 'THE SUSPECT', font=PF('black', 26), fill=LIME, anchor='mm')
    cd.text(P(210, 108), 'Dave’s', font=PF('black', 44), fill=INK, anchor='mm')
    cd.text(P(210, 160), 'online presence', font=PF('black', 38), fill=INK, anchor='mm')
    r = card.rotate(-2, resample=Image.BICUBIC, expand=True)
    drop_shadow(board, r, centre[0] * S - r.width / 2, centre[1] * S - r.height / 2, blur=8, off=(8, 10), alpha=0.55)
    bd = ImageDraw.Draw(board)
    for (x, y) in strings:                       # red string with a little sag
        ty = centre[1] - 125 if y < centre[1] else centre[1] + 125
        tx = centre[0] + (-120 if x < centre[0] else 120)
        pts = []
        for k in range(30):
            t = k / 29
            px = x + (tx - x) * t
            py = y + (ty - y) * t + 26 * math.sin(math.pi * t)
            pts.append((px * S, py * S))
        bd.line(pts, fill=(200, 30, 30), width=4 * S)
        for (px, py) in ((x, y), (tx, ty)):
            bd.ellipse(P(px - 11, py - 11, px + 11, py + 11), fill=(220, 40, 40))
            bd.ellipse(P(px - 4, py - 7, px + 2, py - 2), fill=(255, 170, 170))
    place(im, board, 540, 720, 0, blur=20, off=(18, 26), alpha=0.7)
    im = lamp_light(im, (0.5, 0.45))
    headline(im, 'The evidence board', None, 112)
    d = ImageDraw.Draw(im)
    chrome(im, 7)
    place(im, notepad(['It was never the haircuts.'], 420, 40, 'CONCLUSION'), 780, 1210, 4)
    return im


def s8():
    im = desk(7)
    place(im, folder(820, 1040), 540, 760, -2, blur=18, alpha=0.65)
    sh = sheet('CASE REPORT · 30 DAYS LATER', [('New, real photos of the shop', ''), ('Every review answered', ''),
                                                ('Correct opening hours', ''), ('Website loads in 1.8 seconds', '')], 640, 700, check=True)
    place(im, sh, 520, 740, 2)
    place(im, stamp('CASE CLOSED', LIME, 70, filled=True), 560, 1030, -8, blur=6, off=(6, 8), alpha=0.45)
    im = lamp_light(im)
    headline(im, 'Customers back.', 'Fixed in 30 days.', 120)
    chrome(im, 8)
    return im


def s9():
    im = desk(8, lamp=(0.5, 0.42))
    place(im, magnifier(), 960, 1230, -28, blur=16, off=(16, 24), alpha=0.65)
    cw, ch = 860, 520
    card = canvas(cw, ch)
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle(P(0, 0, cw, ch), radius=18 * S, fill=INK)
    cd.rectangle(P(0, ch - 16, cw, ch), fill=LIME)
    lg = Image.open(LOGO).convert('RGBA')
    lw = 300
    lg = lg.resize((lw * S, int(lg.height * lw / lg.width * S)), Image.LANCZOS)
    card.alpha_composite(lg, (int((cw - lw) / 2 * S), 50 * S))
    cd.text(P(cw / 2, 140), 'MISSING CUSTOMER INVESTIGATIONS', font=TF(24), fill=(200, 204, 208), anchor='mm')
    cd.text(P(cw / 2, 210), 'Got a case of', font=PF('black', 52), fill=WHITE, anchor='mm')
    cd.text(P(cw / 2, 272), 'missing customers?', font=PF('black', 52), fill=LIME, anchor='mm')
    cd.text(P(cw / 2, 334), 'We’ll investigate for free.', font=PF('sb', 32), fill=(220, 224, 228), anchor='mm')
    f = PF('xb', 36)
    lab = 'Get your free audit'
    tw = f.getlength(lab) / S
    bw, bh = tw + 56 + 44, 84
    x0, y0 = (cw - bw) / 2, 384
    cd.rounded_rectangle(P(x0, y0, x0 + bw, y0 + bh), radius=42 * S, fill=LIME)
    cd.text(P(x0 + 34, y0 + bh / 2), lab, font=f, fill=INK, anchor='lm')
    ax, ay = x0 + 34 + tw + 18, y0 + bh / 2
    cd.line(P(ax, ay, ax + 28, ay), fill=INK, width=6 * S)
    cd.line(P(ax + 15, ay - 12, ax + 28, ay, ax + 15, ay + 12), fill=INK, width=6 * S, joint='curve')
    place(im, card, 540, 640, -2, blur=18, off=(16, 24), alpha=0.7)
    place(im, stamp('PRIORITY', RED, 46), 830, 380, 12, blur=2, off=(2, 3), alpha=0.25)
    im = lamp_light(im, (0.5, 0.42))
    d = ImageDraw.Draw(im)
    d.text(P(W / 2, 1000), 'hulkmarketing.co.uk/audit/', font=PF('sb', 36), fill=LIME, anchor='mm')
    chrome(im, 9)
    return im


SLIDES = [s1, s2, s3, s4, s5, s6, s7, s8, s9]


def main():
    os.makedirs(OUT, exist_ok=True)
    which = [int(a) for a in sys.argv[1:]] or list(range(1, TOTAL + 1))
    for n in which:
        im = SLIDES[n - 1]().convert('RGB').resize((W, H), Image.LANCZOS)
        im.save(f'{OUT}/slide_{n:02d}.jpg', quality=93)
        print('slide', n)
    files = [f'{OUT}/slide_{n:02d}.jpg' for n in range(1, TOTAL + 1)]
    if all(os.path.exists(f) for f in files):
        tw, th = 360, 450
        sheet_ = Image.new('RGB', (3 * tw + 4 * 16, 3 * th + 4 * 16), INK)
        for i, f in enumerate(files):
            r, c = divmod(i, 3)
            sheet_.paste(Image.open(f).resize((tw, th), Image.LANCZOS), (16 + c * (tw + 16), 16 + r * (th + 16)))
        sheet_.save(f'{OUT}/overview.jpg', quality=90)
        ims = [Image.open(f).convert('RGB') for f in files]
        ims[0].save(f'{OUT}/hulk_marketing_case_file.pdf', save_all=True, append_images=ims[1:], resolution=150, quality=95)
        print('overview + pdf')


if __name__ == '__main__':
    main()
