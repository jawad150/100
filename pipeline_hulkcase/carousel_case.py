"""Hulk Marketing carousel "Case File: The Missing Customers" v2 (photo-real) - 9 slides, 1080x1350, drawn in code.
A detective's walnut desk under one warm lamp, shot from above: a worn manila case folder, printed screenshots sealed
in crinkled evidence bags with hand-filled labels, a legal pad, a pen, a mug of coffee, a brass magnifier that really
magnifies, a cork evidence board with pins and red string, an UNSOLVED ink stamp and a lime CASE CLOSED sticker.
Real-photo cues: two-layer shadows, paper fibre and curl, ink that sits in the paper, plastic glints, shallow depth of
field, vignette, grain.
-> reel/hulk_marketing/case_file_missing_customers/slide_01.jpg ... slide_09.jpg + overview.jpg + PDF"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import real as R
from real import place, ink, paperize, blend

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
POP = f'{ROOT}/workspace_sol/fonts/Poppins-{{}}.ttf'
TYPE = f'{ROOT}/workspace_hulkcase/fonts/SpecialElite.ttf'
HAND = f'{ROOT}/workspace_ofcal/fonts/Caveat.ttf'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
OUT = f'{ROOT}/reel/hulk_marketing/case_file_missing_customers'
S = R.S
W, H = 1080, 1350
INK, LIME, WHITE = (16, 18, 21), (157, 239, 105), (255, 255, 255)
RED = (190, 34, 34)
PAPER = (240, 234, 220)
MANILA = (206, 166, 104)
TYPEC = (40, 36, 34)
PENBLUE = (28, 42, 104)
TOTAL = 9
rng = np.random.default_rng(47)


def PF(w, s):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium'}
    return ImageFont.truetype(POP.format(names[w]), int(s * S))


def TF(s):
    return ImageFont.truetype(TYPE, int(s * S))


def HF(s, wght=600):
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


def canvas(w, h):
    return Image.new('RGBA', (int(w * S), int(h * S)), (0, 0, 0, 0))


def hand(d, xy, text, size=34, fill=PENBLUE, **kw):
    """handwriting with a little pen-pressure wobble per line"""
    d.text(P(*xy), text, font=HF(size, int(rng.uniform(560, 680))), fill=fill, **kw)


# ------------------------------------------------------------------ printed things
def shopfront(w=420, h=320, blurry=False):
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    a = np.zeros((int(h * S), int(w * S), 3), np.float32)
    a[:] = (126, 66, 50)
    im = Image.fromarray(np.dstack([a, np.full(a.shape[:2], 255, np.float32)]).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    for y in range(0, h, 15):                                    # bricks with mortar
        off = 0 if (y // 15) % 2 else 19
        for x in range(-off, w, 38):
            c = int(rng.integers(-16, 16))
            d.rectangle(P(x + 1.5, y + 1.5, x + 37, y + 14), fill=(150 + c, 76 + c // 2, 58 + c // 3))
    d.rectangle(P(14, 24, w - 14, 94), fill=(22, 34, 44))
    d.rectangle(P(14, 90, w - 14, 98), fill=(12, 18, 24))
    d.text(P(w / 2, 60), "DAVE'S BARBERS", font=PF('black', 31), fill=(226, 200, 130), anchor='mm')
    # window with sky reflection and a dim interior
    wx0, wy0, wx1, wy1 = 28, 112, 250, 296
    win = np.zeros((int((wy1 - wy0) * S), int((wx1 - wx0) * S), 4), np.float32)
    gy = np.linspace(0, 1, win.shape[0])[:, None]
    gx = np.linspace(0, 1, win.shape[1])[None, :]
    win[..., 0] = 150 - 90 * gy + 30 * gx
    win[..., 1] = 172 - 92 * gy + 20 * gx
    win[..., 2] = 186 - 80 * gy
    streak = np.clip(1 - np.abs((gx * 0.6 + gy) - 0.45) / 0.10, 0, 1)
    win[..., :3] += streak[..., None] * 70
    win[..., 3] = 255
    im.alpha_composite(Image.fromarray(np.clip(win, 0, 255).astype(np.uint8)), (int(wx0 * S), int(wy0 * S)))
    d = ImageDraw.Draw(im)
    d.rectangle(P(wx0, wy0, wx1, wy1), outline=(30, 32, 34), width=6 * S)
    d.line(P(139, wy0, 139, wy1), fill=(30, 32, 34), width=5 * S)
    d.rectangle(P(278, 112, 384, 304), fill=(28, 40, 50))
    d.rectangle(P(290, 124, 372, 214), fill=(84, 110, 124))
    d.ellipse(P(362, 220, 372, 230), fill=(206, 176, 90))
    d.rounded_rectangle(P(256, 124, 270, 226), radius=7 * S, fill=(240, 240, 236))
    for k in range(7):
        y = 124 + k * 15
        d.polygon(P(256, y, 270, y + 7, 270, y + 13, 256, y + 6), fill=(196, 40, 40) if k % 2 == 0 else (40, 66, 150))
    d.rectangle(P(0, h - 16, w, h), fill=(84, 84, 90))
    im = R.photo_print(im, 0.10, 0.9)
    if blurry:
        im = im.filter(ImageFilter.GaussianBlur(3.2 * S))
        a = np.asarray(im).astype(np.float32)
        a[..., :3] = a[..., :3] * 0.58 + np.array([58, 58, 64]) * 0.42
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
        im = R.photo_print(im, 0.06, 0.3)
    return im


def polaroid(photo, caption=None):
    pw, ph = photo.width / S, photo.height / S
    w, h = pw + 36, ph + 112
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rectangle(P(0, 0, w, h), fill=(244, 242, 234))
    im.alpha_composite(photo, (18 * S, 18 * S))
    lay = canvas(w, h)                                    # gloss on the photo
    ImageDraw.Draw(lay).polygon(P(18 + pw * 0.55, 18, 18 + pw * 0.80, 18, 18 + pw * 0.30, 18 + ph, 18 + pw * 0.05, 18 + ph), fill=(255, 255, 255, 26))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8 * S)))
    d = ImageDraw.Draw(im)
    d.rectangle(P(18, 18, 18 + pw, 18 + ph), outline=(200, 196, 188), width=1 * S)
    if caption:
        hand(d, (w / 2, ph + 66), caption, 36, anchor='mm')
    return paperize(im, 0.7, 0.05, 0.05)


def stars(d, x, y, n, size=26, total=5):
    for i in range(total):
        cx = x + i * (size + 8) + size / 2
        pts = [((cx + size / 2 * math.cos(math.radians(-90 + k * 36)) * (1 if k % 2 == 0 else 0.45)) * S,
                (y + size / 2 + size / 2 * math.sin(math.radians(-90 + k * 36)) * (1 if k % 2 == 0 else 0.45)) * S) for k in range(10)]
        d.polygon(pts, fill=(240, 176, 34) if i < n else (204, 206, 210))


def review_card():
    w, h = 460, 300
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(0, 0, w, h), radius=18 * S, fill=WHITE, outline=(222, 224, 228), width=2 * S)
    d.ellipse(P(26, 26, 86, 86), fill=(112, 132, 196))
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
    d.rounded_rectangle(P(0, 0, w, h), radius=18 * S, fill=WHITE, outline=(222, 224, 228), width=2 * S)
    d.text(P(28, 26), "Dave's Barbers", font=PF('xb', 28), fill=(40, 40, 44))
    d.text(P(28, 64), 'Opening hours', font=PF('med', 20), fill=(120, 124, 130))
    rows = [('Monday', '9am to 6pm'), ('Tuesday', '9am to 6pm'), ('Wednesday', '9am to 6pm'), ('Thursday', '9am to 7pm'),
            ('Friday', '9am to 7pm'), ('Saturday', 'Closed'), ('Sunday', 'Closed')]
    for i, (dname, t) in enumerate(rows):
        y = 108 + i * 40
        d.text(P(28, y), dname, font=PF('sb', 22), fill=(60, 62, 66))
        d.text(P(w - 28, y), t, font=PF('sb', 22), fill=RED if dname == 'Saturday' else (60, 62, 66), anchor='ra')
    return im


def browser_card():
    w, h = 460, 340
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(0, 0, w, h), radius=16 * S, fill=WHITE, outline=(222, 224, 228), width=2 * S)
    d.rounded_rectangle(P(0, 0, w, 52), radius=16 * S, fill=(226, 228, 232))
    d.rectangle(P(0, 30, w, 52), fill=(226, 228, 232))
    for i, c in enumerate(((236, 96, 90), (242, 190, 60), (90, 196, 90))):
        d.ellipse(P(18 + i * 22, 18, 32 + i * 22, 32), fill=c)
    d.rounded_rectangle(P(100, 14, w - 18, 38), radius=12 * S, fill=WHITE)
    d.text(P(116, 26), 'davesbarbers.co.uk', font=PF('med', 16), fill=(140, 144, 150), anchor='lm')
    cx, cy = w / 2, 170
    for k in range(12):
        a = math.radians(k * 30)
        g = int(225 - 150 * (k / 11))
        d.line(P(cx + 26 * math.cos(a), cy + 26 * math.sin(a), cx + 44 * math.cos(a), cy + 44 * math.sin(a)), fill=(g, g + 2, g + 6), width=6 * S)
    d.text(P(cx, 250), '9.2 seconds', font=PF('black', 40), fill=RED, anchor='mm')
    d.text(P(cx, 292), 'still loading…', font=PF('med', 20), fill=(130, 134, 140), anchor='mm')
    return im


def printout(card, pad=34, footer=None):
    """a screenshot printed on an office printer: white A-sheet, toner grain, a printed footer"""
    cw, ch = card.width / S, card.height / S
    w, h = cw + pad * 2, ch + pad * 2 + 30
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rectangle(P(0, 0, w, h), fill=(246, 245, 240))
    c = np.asarray(card).astype(np.float32)
    c[..., :3] = c[..., :3] * 0.94 + 8                     # printer gamut: a touch flatter
    im.alpha_composite(Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), 'RGBA'), (int(pad * S), int(pad * S)))
    d = ImageDraw.Draw(im)
    d.text(P(pad, h - 30), footer or 'printed 03/06  ·  page 1 of 1', font=PF('med', 13), fill=(150, 150, 150))
    return paperize(im, 0.8, 0.06, 0.05, soften=0.45)


def evidence_bag(item, exhibit, fields, sd=0):
    """sealed evidence bag: printed screenshot inside, zip seal, red band, a write-on panel filled in by hand, crinkled plastic"""
    iw, ih = item.width / S, item.height / S
    w = iw + 90
    panel = 64 + len(fields) * 58
    h = ih + 132 + panel
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(0, 0, w, h), radius=8 * S, fill=(236, 240, 244, 34))
    it = item.rotate(rng.uniform(-1.4, 1.4), resample=Image.BICUBIC, expand=True)
    A = np.asarray(it)[..., 3].astype(np.float32) / 255
    R.shadow(im, A, (w * S - it.width) / 2 + 3 * S, 108 * S + 4 * S, 4 * S, 0.30)
    blend(im, np.asarray(it), (w * S - it.width) / 2, 108 * S)
    lay = canvas(w, h)
    g = ImageDraw.Draw(lay)
    g.rounded_rectangle(P(0, 0, w, h), radius=8 * S, fill=(250, 252, 255, 22))     # haze over the contents
    g.rectangle(P(0, 0, w, 20), fill=(248, 250, 252, 120))                        # heat-sealed lip
    for yz in (30, 38):                                                           # zip lock ridges
        g.line(P(10, yz, w - 10, yz), fill=(255, 255, 255, 150), width=2 * S)
        g.line(P(10, yz + 2, w - 10, yz + 2), fill=(120, 130, 140, 70), width=1 * S)
    g.rectangle(P(0, 50, w, 92), fill=RED + (238,))
    g.text(P(26, 71), 'EVIDENCE', font=PF('black', 25), fill=WHITE, anchor='lm')
    g.text(P(w - 26, 71), 'CASE No. 047', font=PF('bold', 17), fill=(255, 225, 225), anchor='rm')
    py0 = h - panel - 16
    g.rectangle(P(14, py0, w - 14, h - 16), fill=(248, 247, 242, 250))
    g.text(P(32, py0 + 16), 'EXHIBIT', font=PF('black', 22), fill=RED)
    g.ellipse(P(150, py0 + 4, 206, py0 + 54), outline=(28, 42, 104, 230), width=2 * S)
    g.text(P(178, py0 + 30), exhibit, font=HF(46, 700), fill=PENBLUE, anchor='mm')
    g.text(P(w - 30, py0 + 22), 'DATE  03/06', font=PF('sb', 15), fill=(130, 130, 130), anchor='ra')
    y = py0 + 66
    for lab, val in fields:
        g.text(P(32, y + 6), lab, font=PF('sb', 15), fill=(128, 128, 128))
        g.line(P(120, y + 40, w - 30, y + 40), fill=(170, 170, 170, 255), width=1 * S)
        g.text(P(126, y - 4), val, font=HF(33, int(rng.uniform(560, 660))), fill=PENBLUE)
        y += 58
    lay = paperize(lay, 0.4, 0.0, 0.0, soften=0.35)
    im.alpha_composite(lay)
    # bag edges and glints
    e = canvas(w, h)
    ImageDraw.Draw(e).rounded_rectangle(P(1, 1, w - 1, h - 1), radius=8 * S, outline=(255, 255, 255, 120), width=2 * S)
    im.alpha_composite(e)
    a = np.asarray(im).astype(np.float32)
    sp = R.plastic(a.shape[1], a.shape[0], 900 + sd, 0.55)
    hh = a.shape[0]
    rows = np.arange(hh)[:, None] / S
    keep = np.where((rows > 104) & (rows < h - 16), 0.45, 1.0)          # glints stay faint over the print and label
    sp = np.minimum(sp * keep, 0.55)
    a[..., :3] = a[..., :3] * (1 - sp[..., None]) + 255 * sp[..., None]
    a[..., 3] = np.maximum(a[..., 3], sp * 255 * (a[..., 3] > 0))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def legal_pad(lines_text, w=430, size=40, title='DETECTIVE NOTES'):
    f = HF(size)
    lines = []
    for t in lines_text:
        lines += wrap(t, f, w - 80)
    h = 104 + len(lines) * size * 1.16 + 56
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rectangle(P(0, 0, w, h), fill=(248, 234, 150))
    d.rectangle(P(0, 0, w, 34), fill=(120, 30, 34))                  # glued binding strip
    for k in range(int(w / 6)):
        d.line(P(k * 6, 34, k * 6 + 3, 37), fill=(220, 206, 130), width=1 * S)  # torn-off sheets under the strip
    d.text(P(30, 50), title, font=PF('sb', 15), fill=(150, 120, 60))
    for k in range(int((h - 104) / (size * 1.16)) + 1):
        y = 100 + k * size * 1.16 + size * 0.92
        d.line(P(0, y, w, y), fill=(150, 180, 212), width=1 * S)
    d.line(P(58, 34, 58, h), fill=(222, 120, 120), width=1 * S)
    d.line(P(62, 34, 62, h), fill=(222, 120, 120), width=1 * S)
    y = 94
    for ln in lines:
        hand(d, (74 + rng.uniform(-3, 3), y), ln, size)
        y += size * 1.16
    return paperize(im, 1.0, 0.08, 0.07)


def stamp_ink(text, col, size=64, pad=22):
    """rubber-stamp impression: uneven ink, broken edges"""
    f = PF('black', size)
    tw = f.getlength(text) / S
    w, h = tw + pad * 2, size * 1.45
    im = Image.new('RGBA', (int((w + 10) * S), int((h + 10) * S)), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(5, 5, w + 5, h + 5), radius=10 * S, outline=col + (255,), width=6 * S)
    d.text(P(w / 2 + 5, h / 2 + 7), text, font=f, fill=col + (255,), anchor='mm')
    a = np.asarray(im).astype(np.float32)
    hh, ww = a.shape[:2]
    n = R.noise(hh, ww, 1 * S, 1 * S, R.seed()) + 0.6 * R.fbm(hh, ww, 40 * S, R.seed(), 3)
    a[..., 3] *= np.clip(0.75 + n * 1.6, 0, 1)
    a[..., 3] *= np.clip(0.55 + np.linspace(1, 0.2, ww)[None, :] * 0.6, 0, 1)   # pressed harder on one side
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def sticker(text, size=70):
    f = PF('black', size)
    tw = f.getlength(text) / S
    w, h = tw + 56, size * 1.5
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(0, 0, w, h), radius=12 * S, fill=LIME)
    d.rounded_rectangle(P(6, 6, w - 6, h - 6), radius=9 * S, outline=INK, width=4 * S)
    d.text(P(w / 2, h / 2 + 3), text, font=f, fill=INK, anchor='mm')
    im = paperize(im, 0.5, 0.10, 0.03, soften=0.4)
    lay = canvas(w, h)                                   # vinyl sheen
    ImageDraw.Draw(lay).polygon(P(w * 0.1, 0, w * 0.35, 0, w * 0.2, h, 0, h), fill=(255, 255, 255, 40))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10 * S)))
    return im


def folder(w=760, h=980, label_lines=None, papers=True, ring=None):
    """manila folder with a back flap, papers peeking out, worn edges, a score line and an optional coffee ring"""
    im = canvas(w + 24, h + 60)
    d = ImageDraw.Draw(im)
    back = tuple(int(c * 0.86) for c in MANILA)
    d.rounded_rectangle(P(14, 40, w + 20, h + 46), radius=14 * S, fill=back)
    d.rounded_rectangle(P(48, 4, 310, 60), radius=12 * S, fill=back)
    d.text(P(76, 16), 'CASE No. 047', font=TF(24), fill=(84, 60, 30))
    if papers:
        d.rectangle(P(30, 30, w - 20, h + 30), fill=(238, 234, 222))
        d.rectangle(P(22, 36, w - 12, h + 38), fill=(230, 226, 214))
    d.rounded_rectangle(P(0, 58, w, h + 58), radius=14 * S, fill=MANILA)
    im = paperize(im, 1.3, 0.08, 0.18, mott=0.09, soften=0.4)
    d = ImageDraw.Draw(im)
    d.line(P(10, 118, w - 10, 118), fill=(176, 136, 80), width=2 * S)
    d.line(P(10, 121, w - 10, 121), fill=(226, 192, 132), width=1 * S)
    if label_lines:
        lw, lh = 560, 230
        x0, y0 = (w - lw) / 2, 338
        lab = canvas(lw, lh)
        ld = ImageDraw.Draw(lab)
        ld.rectangle(P(0, 0, lw, lh), fill=(250, 248, 240))
        ld.rectangle(P(0, 0, lw, 44), fill=INK)
        ld.text(P(24, 22), 'HULK MARKETING  ·  INVESTIGATIONS', font=TF(20), fill=LIME, anchor='lm')
        y = 70
        for t, s in label_lines:
            ld.text(P(24, y), t, font=TF(s), fill=TYPEC)
            y += s * 1.3
        lab = paperize(lab, 0.6, 0.05, 0.05, soften=0.4)
        R.shadow(im, np.asarray(lab)[..., 3].astype(np.float32) / 255, x0 * S + 1 * S, y0 * S + 2 * S, 1.5 * S, 0.35)
        im.alpha_composite(lab, (int(x0 * S), int(y0 * S)))
    if ring:
        cr = R.coffee_ring(ring[2])
        tmp = Image.new('RGBA', im.size, (0, 0, 0, 0))
        tmp.alpha_composite(cr, (int(ring[0] * S - cr.width / 2), int(ring[1] * S - cr.height / 2)))
        a = np.asarray(im).astype(np.float32)
        t = np.asarray(tmp).astype(np.float32)
        al = t[..., 3:4] / 255 * (a[..., 3:4] > 0)
        a[..., :3] = a[..., :3] * (1 - al) + a[..., :3] * (t[..., :3] / 255) * al
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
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
            d.rectangle(P(46, y + 4, 82, y + 40), outline=TYPEC, width=2 * S)
            d.line(P(50, y + 22, 62, y + 36, 90, y - 4), fill=(30, 120, 50), width=5 * S, joint='curve')   # pen tick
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
    return paperize(im, 1.0, 0.07, 0.07)


def business_card(cw=880, ch=600):
    card = canvas(cw, ch)
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle(P(0, 0, cw, ch), radius=14 * S, fill=(20, 22, 25))
    cd.rectangle(P(0, ch - 14, cw, ch), fill=LIME)
    lg = Image.open(LOGO).convert('RGBA')
    lw = 300
    lg = lg.resize((lw * S, int(lg.height * lw / lg.width * S)), Image.LANCZOS)
    card.alpha_composite(lg, (int((cw - lw) / 2 * S), 50 * S))
    cd.text(P(cw / 2, 140), 'MISSING CUSTOMER INVESTIGATIONS', font=TF(24), fill=(196, 200, 204), anchor='mm')
    cd.text(P(cw / 2, 210), 'Got a case of', font=PF('black', 52), fill=WHITE, anchor='mm')
    cd.text(P(cw / 2, 272), 'missing customers?', font=PF('black', 52), fill=LIME, anchor='mm')
    cd.text(P(cw / 2, 334), 'We’ll investigate for free.', font=PF('sb', 32), fill=(218, 222, 226), anchor='mm')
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
    cd.text(P(cw / 2, 528), 'hulkmarketing.co.uk/audit/', font=PF('sb', 32), fill=LIME, anchor='mm')
    a = np.asarray(card).astype(np.float32)                         # matte card stock
    hh, ww = a.shape[:2]
    a[..., :3] += (R.noise(hh, ww, 1 * S, 1 * S, 5) * 7)[..., None]
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    a[..., :3] += (np.exp(-(((xx / ww - 0.25) / 0.35) ** 2 + ((yy / hh - 0.2) / 0.4) ** 2)) * 14)[..., None]
    card = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    e = canvas(cw, ch)
    ImageDraw.Draw(e).rounded_rectangle(P(1, 1, cw - 1, ch - 1), radius=14 * S, outline=(90, 94, 100, 160), width=1 * S)
    card.alpha_composite(e)
    return card.filter(ImageFilter.GaussianBlur(0.4 * S))


# ------------------------------------------------------------------ chrome
def chrome(im, n, label='swipe to investigate'):
    lg = Image.open(LOGO).convert('RGBA')
    lw = 180
    lg = lg.resize((lw * S, int(lg.height * lw / lg.width * S)), Image.LANCZOS)
    im.alpha_composite(lg, (44 * S, 44 * S))
    d = ImageDraw.Draw(im)
    d.text(P(W - 44, 58), f'CASE No. 047  ·  {n}/{TOTAL}', font=TF(24), fill=(236, 226, 206), anchor='ra')
    if n < TOTAL:
        lay = canvas(W, 80)
        ImageDraw.Draw(lay).text(P(W - 96, 40), label, font=TF(24), fill=(0, 0, 0, 200), anchor='rm')
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4 * S)), (0, int(1260 * S)))
        d.text(P(W - 96, 1300), label, font=TF(24), fill=(240, 232, 214), anchor='rm')
        d.line(P(W - 84, 1300, W - 48, 1300), fill=LIME, width=5 * S)
        d.line(P(W - 62, 1288, W - 48, 1300, W - 62, 1312), fill=LIME, width=5 * S, joint='curve')


def headline(im, txt, sub=None, y=128):
    d = ImageDraw.Draw(im)
    lay = canvas(W, 260)
    ld = ImageDraw.Draw(lay)
    ld.text(P(W / 2, 30), txt, font=PF('black', 54), fill=(0, 0, 0, 200), anchor='mt')
    if sub:
        ld.text(P(W / 2, 102), sub, font=PF('sb', 30), fill=(0, 0, 0, 200), anchor='mt')
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10 * S)), (0, int((y - 26) * S)))
    d.text(P(W / 2, y), txt, font=PF('black', 54), fill=WHITE, anchor='mt')
    if sub:
        d.text(P(W / 2, y + 72), sub, font=PF('sb', 30), fill=LIME, anchor='mt')


def done(im, n, title, sub=None, y=128, lamp=(0.34, 0.26)):
    im = R.finish(im, lamp)
    headline(im, title, sub, y)
    chrome(im, n)
    return im


# ------------------------------------------------------------------ slides
def s1():
    im = R.desk(W, H, 0)
    place(im, R.mug(250), 120, 300, 20, lift=0.8)
    place(im, R.pen(500), 930, 860, 64, lift=0.25)
    f = folder(760, 900, [('THE CASE OF THE', 34), ('MISSING CUSTOMERS', 40), ('Victim: a local business', 24)], ring=(640, 220, 90))
    place(im, f, 530, 730, -3, lift=0.7)
    ink(im, R_stamp('UNSOLVED', RED, 76), 560, 1010, 9, 0.9)
    place(im, R.paperclip(120), 250, 330, -12, lift=0.12)
    im = R.magnifier(im, 690, 1010, 112, 42, 1.5)
    return done(im, 1, 'Where did the customers go?', None, 132)


def R_stamp(*a, **k):
    return stamp_ink(*a, **k)


def s2():
    im = R.desk(W, H, 1)
    place(im, folder(820, 1040, ring=(120, 900, 80)), 540, 770, 2, lift=0.7)
    sh = sheet('VICTIM PROFILE', [('NAME', "Dave's Barbers"), ('TRADING', '22 years'), ('KNOWN FOR', 'Great cuts. Loyal locals.'),
                                  ('REPORTED', 'Customers down 40%')], 600, 700)
    place(im, sh, 470, 770, -2, lift=0.25)
    place(im, polaroid(shopfront(300, 230), 'Dave’s, 2019'), 820, 520, 8, lift=0.25)
    place(im, R.paperclip(120), 760, 404, 20, lift=0.1)
    place(im, legal_pad(['Good business.', 'So where did everyone go?'], 400, 40), 810, 1130, -5, lift=0.3)
    place(im, R.pen(470), 170, 1180, -28, lift=0.25)
    return done(im, 2, 'The victim')


def exhibit_slide(n, letter, item, fields, notes, sd, prop):
    im = R.desk(W, H, sd)
    if prop == 'mug':
        place(im, R.mug(240), 940, 300, -15, lift=0.8)
    bag = evidence_bag(item, letter, fields, sd)
    sc = min(1.18, 780 / (bag.width / S), 900 / (bag.height / S))
    bag = bag.resize((int(bag.width * sc), int(bag.height * sc)), Image.LANCZOS)
    place(im, bag, 486, 690, -3, lift=0.45)
    place(im, legal_pad(notes, 400, 40), 828, 1140, 5, lift=0.3)
    if prop == 'pen':
        place(im, R.pen(480), 190, 1200, 18, lift=0.25)
    if prop == 'clips':
        for (x, y, a) in ((130, 1150, 30), (190, 1215, -15), (100, 1250, 70)):
            place(im, R.paperclip(105), x, y, a, lift=0.08)
    if prop == 'lens':
        im = R.magnifier(im, 470, 560, 125, 50, 1.45)
    return done(im, n, f'Exhibit {letter}')


def s3():
    return exhibit_slide(3, 'A', polaroid(shopfront(420, 320, blurry=True)),
                         [('ITEM', 'Main shopfront photo'), ('FOUND', 'Google. Taken 2019')],
                         ['Blurry. Dark. 7 years old.', 'Looks closed down.'], 2, 'lens')


def s4():
    return exhibit_slide(4, 'B', printout(review_card()), [('ITEM', '2-star review'), ('FOUND', 'Top of his Google page')],
                         ['No reply for 14 months.', 'Everyone reads it.'], 3, 'pen')


def s5():
    pr = printout(hours_card())
    ring = Image.new('RGBA', pr.size, (0, 0, 0, 0))            # red marker ring around Saturday, drawn on the print
    d = ImageDraw.Draw(ring)
    cy = 34 + 108 + 5 * 40 + 14
    pts = [((34 + 220 + math.cos(a) * 214) * S, (cy + math.sin(a) * 26 + 3 * math.sin(a * 3)) * S)
           for a in np.linspace(-0.3, 2 * math.pi + 0.5, 80)]
    d.line(pts, fill=(200, 30, 30, 235), width=4 * S, joint='curve')
    pr.alpha_composite(ring.filter(ImageFilter.GaussianBlur(0.6 * S)))
    return exhibit_slide(5, 'C', pr, [('ITEM', 'Opening hours'), ('FOUND', 'Saturday says CLOSED')],
                         ['He’s open 9 to 5 on Saturdays.', 'His busiest day. Gone.'], 4, 'clips')


def s6():
    return exhibit_slide(6, 'D', printout(browser_card()), [('ITEM', 'Website, on a phone'), ('FOUND', 'Load time 9.2 seconds')],
                         ['Most people won’t wait.', 'They book elsewhere.'], 5, 'mug')


def mini(item, s):
    return item.resize((int(item.width * s), int(item.height * s)), Image.LANCZOS)


def s7():
    im = R.desk(W, H, 6, lamp=(0.5, 0.42))
    bw, bh = 990, 1080
    board = R.cork(bw, bh)
    place(im, board, 540, 728, 0, lift=0.9)
    ox, oy = 540 - bw / 2, 728 - bh / 2
    items = [(polaroid(shopfront(300, 230, blurry=True)), 0.62, 255, 300, -6),
             (printout(review_card()), 0.56, 750, 288, 5),
             (printout(hours_card()), 0.56, 255, 800, 4),
             (printout(browser_card()), 0.56, 750, 806, -4)]
    centre = (ox + 495, oy + 545)
    pins, ties = [], []
    for it, s, x, y, ang in items:
        r = place(im, mini(it, s), ox + x, oy + y, ang, lift=0.12)
        hh, ww = r.height / S, r.width / S
        pins.append((ox + x + rng.uniform(-30, 30), oy + y - hh / 2 + 20))              # the pin holding it up
        sx = ox + x + (ww / 2 - 34) * (1 if x < 495 else -1)                           # the corner nearest the suspect
        sy = oy + y + (hh / 2 - 26) * (1 if y < 545 else -1)
        ties.append((sx, sy))
    card = canvas(420, 220)
    cd = ImageDraw.Draw(card)
    cd.rectangle(P(0, 0, 420, 220), fill=(250, 248, 240))
    cd.rectangle(P(0, 0, 420, 50), fill=INK)
    cd.text(P(210, 25), 'THE SUSPECT', font=PF('black', 26), fill=LIME, anchor='mm')
    cd.text(P(210, 108), 'Dave’s', font=PF('black', 44), fill=INK, anchor='mm')
    cd.text(P(210, 160), 'online presence', font=PF('black', 38), fill=INK, anchor='mm')
    card = paperize(card, 0.8, 0.06, 0.05, soften=0.4)
    place(im, card, centre[0], centre[1], -2, lift=0.14)
    hub = [(centre[0] - 178, centre[1] - 84), (centre[0] + 178, centre[1] - 90), (centre[0] - 178, centre[1] + 90), (centre[0] + 178, centre[1] + 84)]
    for (px, py), (tx, ty) in zip(ties, hub):
        pts = []
        for k in range(40):
            t = k / 39
            pts.append((px + (tx - px) * t, py + (ty - py) * t + 14 * math.sin(math.pi * t)))
        R.string(im, pts)
    for (px, py) in pins:
        R.pin(im, px, py, (40, 110, 200))
    for (px, py) in ties + hub:
        R.pin(im, px, py, (214, 36, 38))
    place(im, legal_pad(['It was never the haircuts.'], 360, 40, 'CONCLUSION'), 515, 1205, -3, lift=0.3)
    im = R.finish(im, (0.5, 0.45))
    headline(im, 'The evidence board', None, 112)
    chrome(im, 7)
    return im


def s8():
    im = R.desk(W, H, 7)
    place(im, R.mug(240), 950, 1180, 10, lift=0.8)
    place(im, folder(820, 1040), 520, 770, -2, lift=0.7)
    sh = sheet('CASE REPORT · 30 DAYS LATER', [('New, real photos of the shop', ''), ('Every review answered', ''),
                                                ('Correct opening hours', ''), ('Website loads in 1.8 seconds', '')], 640, 700, check=True)
    place(im, sh, 510, 750, 2, lift=0.25)
    place(im, sticker('CASE CLOSED', 70), 540, 1040, -8, lift=0.08)
    place(im, R.pen(470), 900, 690, 76, lift=0.25)
    return done(im, 8, 'Customers back.', 'Fixed in 30 days.', 120)


def s9():
    im = R.desk(W, H, 8, lamp=(0.5, 0.42))
    f = folder(760, 900)
    place(im, f, 470, 820, 6, lift=0.7)
    ink(im, stamp_ink('PRIORITY', RED, 50), 250, 1090, -10, 0.85)
    place(im, business_card(880, 600), 540, 660, -2, lift=0.35)
    im = R.magnifier(im, 880, 1170, 112, 35)
    return done(im, 9, '', None, 120, (0.5, 0.42))


SLIDES = [s1, s2, s3, s4, s5, s6, s7, s8, s9]


def main():
    os.makedirs(OUT, exist_ok=True)
    which = [int(a) for a in sys.argv[1:]] or list(range(1, TOTAL + 1))
    for n in which:
        im = SLIDES[n - 1]().convert('RGB').resize((W, H), Image.LANCZOS)
        im.save(f'{OUT}/slide_{n:02d}.jpg', quality=93)
        print('slide', n, flush=True)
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
