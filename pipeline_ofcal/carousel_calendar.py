"""Organic Fostering carousel "The Calendar" - 9 slides, 1080x1350, drawn in code (no credits). Version 2 (desk).
A desk calendar pad, zoomed in, on a warm wooden desk in morning light: window-light shadows, a mug of tea, a pen,
a houseplant, paper clips. Each month page has the key date marked by hand (marker ring, heart, gold star), little
handwritten life details in the cells, a lined notes area, and a stack of sticky notes on the side with the story.
December adds fairy lights and a hot chocolate. The last slide: a blank January 2027 page with "call?" circled, a
phone on the desk calling Organic Fostering, and a clean card with the message and CTA.
-> reel/organic_fostering/the_calendar/slide_01.jpg ... slide_09.jpg + overview.jpg"""
import os, sys, calendar, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
NUN = f'{ROOT}/workspace_sol/fonts/Nunito-{{}}.ttf'
HAND = f'{ROOT}/workspace_ofcal/fonts/Caveat.ttf'
KID = f'{ROOT}/workspace_ofcal/fonts/PatrickHand.ttf'
LOGO = f'{ROOT}/workspace_three/web/logo.png'
OUT = f'{ROOT}/reel/organic_fostering/the_calendar'
S = 2
W, H = 1080, 1350
PLUM, MAG, ORANGE, GREEN, PEACH, BLUSH = (91, 23, 79), (183, 0, 110), (255, 100, 17), (97, 168, 10), (255, 212, 186), (246, 234, 243)
INKPEN = (38, 34, 58)
PAPER = (252, 250, 244)
GREY = (150, 146, 150)
TOTAL = 9
rng = np.random.default_rng(12)

# calendar page (local 1x coords)
CW, CH = 760, 980
HEAD0, HEAD1 = 34, 200
GX0, GY0, CELLW, CELLH = 25, 262, (760 - 50) / 7, 82
NOTES_Y = 780

MONTHS = {
    1: dict(col=PLUM, date=12, note='Finally called Organic Fostering. Only took me two years.'),
    2: dict(col=MAG, date=7, note='Home visit. Cleaned for three days. Nobody looked at the oven.',
            cells={4: 'clean', 5: 'clean', 6: 'clean', 7: 'visit'}),
    3: dict(col=GREEN, date=14, note='Training. Met six lovely people just as nervous as us.', cells={14: 'training'}),
    5: dict(col=ORANGE, date=14, note='Panel today. Hands shaking.', stamp=True, heart=True),
    7: dict(col=PLUM, date=9, note='The call came. Sam, 11. Likes football and ketchup on everything.', cells={9: 'Sam'}, ketchup=True),
    10: dict(col=MAG, date=15, note='Parents’ evening. Proudest I’ve ever been of anyone.', star=True, cells={15: 'school'}),
    12: dict(col=GREEN, date=20, note='Sam asked if he can help with Christmas dinner next year.', cells={25: 'dinner'},
             nextyear=True, snow=True, kid=True, lights=True),
}


def N(w, s):
    return ImageFont.truetype(NUN.format(w), int(s * S))


def HF(s, wght=650):
    f = ImageFont.truetype(HAND, int(s * S))
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def KF(s):
    return ImageFont.truetype(KID, int(s * S))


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


def smooth_noise(h, w, cell, seed):
    r = np.random.default_rng(seed)
    a = r.random((h // cell + 2, w // cell + 2)).astype(np.float32)
    im = Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im).astype(np.float32) / 255 - 0.5


# ------------------------------------------------------------------ the desk
def streaks(h, w, cy, cx, seed):
    """anisotropic noise: long horizontal fibres"""
    r = np.random.default_rng(seed)
    a = r.random((h // cy + 2, w // cx + 2)).astype(np.float32)
    im = Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(im).astype(np.float32) / 255 - 0.5


def desk(seed=0):
    h, w = H * S, W * S
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    plank = 300 * S
    pid = (yy // plank).astype(int)
    warp = smooth_noise(h, w, 260, 1 + seed) * 14 * S
    fine = np.sin((yy + warp) * 2 * np.pi / (7.5 * S))
    mid = np.sin((yy + warp * 1.8) * 2 * np.pi / (46 * S))
    fib = streaks(h, w, 3 * S, 220 * S, 5 + seed) + 0.6 * streaks(h, w, 2 * S, 90 * S, 6 + seed)
    base = np.array([178, 124, 82], np.float32)
    tone = np.array([1.0, 0.94, 1.05, 0.97, 1.03, 0.95])[pid % 6][..., None]
    img = base * tone * (1 + 0.035 * fine[..., None] + 0.06 * mid[..., None] + 0.16 * fib[..., None])
    v = yy % plank
    img *= (1 - 0.45 * np.exp(-((v - 1.5 * S) / (2.2 * S)) ** 2))[..., None]          # plank seams
    img += np.random.default_rng(4).normal(0, 1.8, (h, w))[..., None]
    yn, xn = yy / h, xx / w
    light = np.exp(-(((xn - 0.1) / 0.9) ** 2 + ((yn - 0.0) / 1.0) ** 2))
    img *= (0.80 + 0.32 * light)[..., None]
    img *= np.array([1.04, 1.0, 0.93], np.float32)
    for c in (0.55, 0.95):                                                             # window-frame shadows
        d = (xn * 0.8 + yn) - c
        img *= (1 - 0.10 * np.exp(-(d / 0.035) ** 2))[..., None]
    vig = np.clip(np.hypot(xn - 0.5, yn - 0.5) * 1.6 - 0.35, 0, 1)
    img *= (1 - 0.30 * vig ** 1.5)[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')


def drop_shadow(im, obj, x, y, blur=14, off=(12, 18), alpha=0.45):
    """obj RGBA at 2x pasted at (x, y) px (2x), with a soft desk shadow"""
    sh = Image.new('RGBA', obj.size, (40, 20, 10, 255))
    sh.putalpha(obj.split()[3].point(lambda v: int(v * alpha)))
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    lay.alpha_composite(sh, (int(x + off[0] * S), int(y + off[1] * S)))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur * S)))
    im.alpha_composite(obj, (int(x), int(y)))


def place(im, obj, cx, cy, ang, **kw):
    r = obj.rotate(ang, resample=Image.BICUBIC, expand=True)
    drop_shadow(im, r, cx * S - r.width / 2, cy * S - r.height / 2, **kw)


# ------------------------------------------------------------------ props
def mug(cocoa=False):
    sz = 260
    im = Image.new('RGBA', (sz * S, sz * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = sz / 2
    d.rounded_rectangle(P(c + 70, c - 26, c + 128, c + 26), radius=26 * S, outline=(238, 234, 228), width=16 * S)   # handle
    d.ellipse(P(c - 96, c - 96, c + 96, c + 96), fill=(244, 240, 234))
    d.ellipse(P(c - 80, c - 80, c + 80, c + 80), fill=(120, 72, 40) if cocoa else (150, 98, 60))
    d.ellipse(P(c - 60, c - 66, c - 10, c - 40), fill=(255, 255, 255, 50))
    d.arc(P(c - 96, c - 96, c + 96, c + 96), 200, 320, fill=(255, 255, 255), width=4 * S)
    if cocoa:
        for (mx, my) in [(-30, -10), (12, -28), (26, 18), (-8, 30), (-40, 24)]:
            d.rounded_rectangle(P(c + mx - 13, c + my - 11, c + mx + 13, c + my + 11), radius=6 * S, fill=(252, 246, 240))
    return im


def pen():
    im = Image.new('RGBA', (440 * S, 40 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(40, 8, 420, 32), radius=12 * S, fill=PLUM)
    d.polygon(P(40, 8, 0, 20, 40, 32), fill=(230, 214, 200))
    d.polygon(P(10, 17, 0, 20, 10, 23), fill=(30, 30, 40))
    d.rounded_rectangle(P(330, 4, 410, 12), radius=4 * S, fill=(210, 210, 216))
    d.line(P(60, 13, 400, 13), fill=(255, 255, 255, 70), width=3 * S)
    return im


def clip():
    im = Image.new('RGBA', (40 * S, 90 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(4, 4, 36, 86), radius=16 * S, outline=(196, 200, 206), width=4 * S)
    d.rounded_rectangle(P(12, 16, 28, 70), radius=8 * S, outline=(196, 200, 206), width=4 * S)
    return im


def plant(im):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    leaves = [(-10, 70, 160, 40, 30), (40, 10, 150, 38, 70), (110, -10, 140, 36, 100), (20, 150, 150, 40, 10),
              (150, 40, 120, 32, 120), (-20, 210, 130, 34, -10)]
    for (x, y, L, wd, ang) in leaves:
        leaf = Image.new('RGBA', (int((L + 20) * S), int((wd * 2 + 20) * S)), (0, 0, 0, 0))
        ld = ImageDraw.Draw(leaf)
        ld.ellipse(P(10, 10, L + 10, wd * 2 + 10), fill=(58, 120, 54))
        ld.ellipse(P(18, 16, L, wd + 10), fill=(80, 146, 70, 160))
        ld.line(P(14, wd + 10, L + 6, wd + 10), fill=(40, 90, 40), width=3 * S)
        r = leaf.rotate(-ang, resample=Image.BICUBIC, expand=True)
        lay.alpha_composite(r, (int(x * S), int(y * S)))
    drop_shadow(im, lay, 0, 0, blur=12, off=(14, 22), alpha=0.5)


def fairy_lights(im, t=0):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    pts = [(x, 40 + 26 * abs(math.sin((x + 60) / 180 * math.pi)) ) for x in range(-20, 1120, 6)]
    d.line([(x * S, y * S) for x, y in pts], fill=(50, 60, 50), width=3 * S)
    glow = Image.new('RGBA', im.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    cols = [(255, 214, 120), (255, 170, 120), (255, 230, 170)]
    for i, (x, y) in enumerate(pts[::14]):
        c = cols[i % 3]
        g.ellipse(P(x - 26, y - 6, x + 26, y + 46), fill=c + (130,))
        d.ellipse(P(x - 7, y + 4, x + 7, y + 24), fill=c + (255,))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14 * S)))
    im.alpha_composite(lay)


# ------------------------------------------------------------------ marks
def marker_ring(d, cx, cy, rx, ry, col, width=4):
    for loop in range(2):
        pts = []
        a0 = rng.uniform(0, 6.28)
        for k in range(80):
            a = a0 + k / 79 * (2 * math.pi + 0.5)
            wob = 1 + 0.06 * math.sin(a * 3 + loop) + rng.normal(0, 0.008)
            pts.append(((cx + math.cos(a) * rx * wob + loop * 2) * S, (cy + math.sin(a) * ry * wob - loop * 2) * S))
        d.line(pts, fill=col, width=width * S, joint='curve')


def heart(d, cx, cy, s, col, width=None):
    pts = []
    for k in range(100):
        t = k / 99 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append(((cx + x * s / 16) * S, (cy + y * s / 16) * S))
    if width:
        d.line(pts + [pts[0]], fill=col, width=width * S, joint='curve')
    else:
        d.polygon(pts, fill=col)


def star(d, cx, cy, r, rot=12):
    pts = []
    for k in range(10):
        a = math.radians(rot - 90 + k * 36)
        rr = r if k % 2 == 0 else r * 0.45
        pts.append(((cx + math.cos(a) * rr) * S, (cy + math.sin(a) * rr) * S))
    d.polygon([(x + 3 * S, y + 4 * S) for x, y in pts], fill=(120, 80, 20, 80))
    d.polygon(pts, fill=(246, 190, 40))
    d.polygon([((cx + (x / S - cx) * 0.6) * S, (cy + (y / S - cy) * 0.6 - 2) * S) for x, y in pts], fill=(255, 222, 110))


# ------------------------------------------------------------------ the calendar page
def page(col, title, year, ym=None, blank=False):
    im = Image.new('RGBA', (CW * S, CH * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(0, 0, CW, CH), radius=8 * S, fill=PAPER)
    # pages underneath (a pad), peeking at the bottom edge
    a = np.asarray(im).astype(np.float32)
    a[..., :3] += rng.normal(0, 2.0, a.shape[:2])[..., None] * (a[..., 3:4] > 0)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    # wire binding
    for i in range(22):
        x = 34 + i * (CW - 68) / 21
        d.ellipse(P(x - 5, 10, x + 5, 20), fill=(90, 80, 80))
        d.arc(P(x - 7, -12, x + 7, 18), 180, 360, fill=(70, 72, 78), width=3 * S)
    if title is not None:
        d.rectangle(P(14, HEAD0, CW - 14, HEAD1), fill=col)
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
        g = ImageDraw.Draw(lay)
        for (cx, cy, r) in [(CW - 70, HEAD0 + 30, 110), (CW - 190, HEAD1 - 6, 60), (330, HEAD0 - 30, 60)]:
            g.ellipse(P(cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 26))
        m = Image.new('L', im.size, 0)
        ImageDraw.Draw(m).rectangle(P(14, HEAD0, CW - 14, HEAD1), fill=255)
        lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.split()[3]), np.asarray(m))))
        im.alpha_composite(lay)
        d = ImageDraw.Draw(im)
        d.text(P(46, HEAD1 - 30), title, font=N(900, 100), fill=(255, 255, 255), anchor='ls')
        d.text(P(CW - 46, HEAD1 - 40), year, font=N(800, 36), fill=(255, 255, 255, 215), anchor='rs')
    pos = {}
    if ym:
        y, m = ym
        for i, wd in enumerate('MTWTFSS'):
            d.text(P(GX0 + (i + 0.5) * CELLW, GY0 - 28), wd, font=N(800, 22), fill=GREY, anchor='mm')
        for r, wk in enumerate(calendar.Calendar(0).monthdayscalendar(y, m)):
            for c, day in enumerate(wk):
                x0, y0 = GX0 + c * CELLW, GY0 + r * CELLH
                d.rectangle(P(x0, y0, x0 + CELLW, y0 + CELLH), outline=(226, 220, 222), width=1 * S)
                if day:
                    d.text(P(x0 + 10, y0 + 6), str(day), font=N(700, 22), fill=(118, 114, 120) if not blank else (168, 164, 170))
                    pos[day] = (x0, y0, r, c)
        # lined notes area
        d.text(P(GX0, NOTES_Y), 'NOTES', font=N(800, 18), fill=GREY)
        for k in range(4):
            yy = NOTES_Y + 40 + k * 40
            d.line(P(GX0, yy, CW - GX0, yy), fill=(214, 220, 232), width=1 * S)
    return im, d, pos


def sticky_stack(text, w=380, h=340, extra=None, size=46):
    pad = 30
    im = Image.new('RGBA', (int((w + 2 * pad) * S), int((h + 2 * pad) * S)), (0, 0, 0, 0))
    for k, (dx, dy, ang, col) in enumerate([(14, 18, 5, (240, 196, 168)), (6, 9, 2.5, (250, 206, 178)), (0, 0, 0, PEACH)]):
        sheet = Image.new('RGBA', (int(w * S), int(h * S)), col + (255,))
        sd = ImageDraw.Draw(sheet)
        sd.rectangle([0, 0, w * S, 22 * S], fill=tuple(max(0, c - 14) for c in col) + (255,))
        if k == 2:
            a = np.asarray(sheet).astype(np.float32)
            yy = np.linspace(0, 1, a.shape[0])[:, None]
            a[..., :3] *= (1 - 0.06 * yy ** 3)[..., None]
            a[..., :3] += rng.normal(0, 1.6, a.shape[:2])[..., None]
            sheet = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
            sd = ImageDraw.Draw(sheet)
            f = HF(size)
            y = 54
            for ln in wrap(text, f, w - 60):
                sd.text((30 * S, y * S), ln, font=f, fill=INKPEN)
                y += size * 1.12
            if extra:
                extra(sheet, sd, w, h, y)
        r = sheet.rotate(ang, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(r, (int((pad + dx) * S - (r.width - w * S) / 2), int((pad + dy) * S - (r.height - h * S) / 2)))
    return im


# ------------------------------------------------------------------ chrome
def chrome(im, n, month=None):
    lg = Image.open(LOGO).convert('RGBA')
    lw = 150
    lg = lg.resize((lw * S, int(lg.height * lw / lg.width * S)), Image.LANCZOS)
    tag = Image.new('RGBA', (int((lw + 36) * S), int((lg.height / S + 24) * S)), (0, 0, 0, 0))
    ImageDraw.Draw(tag).rounded_rectangle([0, 0, tag.width, tag.height], radius=16 * S, fill=(255, 255, 255, 235))
    tag.alpha_composite(lg, (18 * S, 12 * S))
    drop_shadow(im, tag, 28 * S, 26 * S, blur=8, off=(0, 6), alpha=0.25)
    d = ImageDraw.Draw(im)
    if month is not None:
        x0, x1, y = 120, 960, 1300
        pill = Image.new('RGBA', (int((x1 - x0) * S), 70 * S), (0, 0, 0, 0))
        ImageDraw.Draw(pill).rounded_rectangle([0, 0, pill.width, pill.height], radius=35 * S, fill=(255, 255, 255, 228))
        drop_shadow(im, pill, x0 * S, (y - 35) * S, blur=8, off=(0, 6), alpha=0.25)
        d = ImageDraw.Draw(im)
        d.text(P(x0 + 30, y), f'{n}/{TOTAL}', font=N(900, 24), fill=PLUM, anchor='lm')
        lx0, lx1 = x0 + 120, x1 - 140
        step = (lx1 - lx0) / 11
        d.line(P(lx0, y - 8, lx1, y - 8), fill=(226, 206, 216), width=3 * S)
        if month:
            d.line(P(lx0, y - 8, lx0 + step * (month - 1), y - 8), fill=PLUM, width=3 * S)
        for i, ch in enumerate('JFMAMJJASOND'):
            x = lx0 + i * step
            m = i + 1
            if month and m == month:
                d.ellipse(P(x - 11, y - 19, x + 11, y + 3), fill=MAG)
            elif month and m < month:
                d.ellipse(P(x - 6, y - 14, x + 6, y - 2), fill=PLUM)
            else:
                d.ellipse(P(x - 6, y - 14, x + 6, y - 2), fill=(255, 255, 255), outline=(210, 180, 190), width=2 * S)
            d.text(P(x, y + 18), ch, font=N(800, 16), fill=MAG if (month and m == month) else (170, 120, 150), anchor='mm')
        d.text(P(x1 - 56, y), 'swipe', font=N(800, 20), fill=(170, 120, 150), anchor='rm')
        ax = x1 - 44
        d.line(P(ax, y, ax + 22, y), fill=MAG, width=4 * S)
        d.line(P(ax + 12, y - 8, ax + 22, y, ax + 12, y + 8), fill=MAG, width=4 * S, joint='curve')


def props(im, m=None, cocoa=False):
    place(im, pen(), 250, 1210, 9, blur=6, off=(6, 10), alpha=0.4)
    place(im, clip(), 610, 1218, 70, blur=3, off=(3, 5), alpha=0.35)
    place(im, clip(), 660, 1236, 52, blur=3, off=(3, 5), alpha=0.35)
    place(im, mug(cocoa), 975, 150, 0, blur=16, off=(16, 22), alpha=0.5)


# ------------------------------------------------------------------ slides
def month_slide(n, m):
    cfg = MONTHS[m]
    im = desk(m)
    props(im, m, cocoa=cfg.get('lights', False))
    pg, d, pos = page(cfg['col'], calendar.month_name[m].upper(), '2026', (2026, m))
    for day, txt in cfg.get('cells', {}).items():
        x0, y0, r, c = pos[day]
        d.text(P(x0 + CELLW / 2, y0 + CELLH - 22), txt, font=HF(28), fill=(120, 110, 130) if txt == 'clean' else cfg['col'], anchor='mm')
        if txt == 'clean':
            d.line(P(x0 + 22, y0 + CELLH - 12, x0 + CELLW - 22, y0 + CELLH - 15), fill=(170, 160, 170), width=2 * S)
    x0, y0, r, c = pos[cfg['date']]
    nx, ny = x0 + 22, y0 + 18
    if cfg.get('heart'):
        heart(d, nx + 2, ny + 4, 32, MAG, width=4)
    elif cfg.get('star'):
        marker_ring(d, nx, ny, 25, 20, MAG)
        star(d, nx + 50, ny + 8, 24)
    else:
        marker_ring(d, nx, ny, 26, 21, MAG)
    if cfg.get('ketchup'):
        heart(d, nx + 40, ny - 4, 11, (214, 40, 40))
    if cfg.get('snow'):
        for day in (26, 27, 13):
            sx, sy = pos[day][0] + CELLW - 26, pos[day][1] + CELLH - 26
            for k in range(3):
                a = math.radians(k * 60)
                d.line(P(sx - 14 * math.cos(a), sy - 14 * math.sin(a), sx + 14 * math.cos(a), sy + 14 * math.sin(a)), fill=(90, 150, 200), width=3 * S)
    if cfg.get('kid'):        # Sam's football doodle and name in the notes area
        bx, by = GX0 + 40, NOTES_Y + 110
        d.ellipse(P(bx - 22, by - 22, bx + 22, by + 22), outline=INKPEN, width=3 * S)
        pent = [((bx + 9 * math.cos(math.radians(-90 + k * 72))) * S, (by + 9 * math.sin(math.radians(-90 + k * 72))) * S) for k in range(5)]
        d.polygon(pent, fill=INKPEN)
        for k in range(5):
            a = math.radians(-90 + k * 72)
            d.line(P(bx + 9 * math.cos(a), by + 9 * math.sin(a), bx + 21 * math.cos(a), by + 21 * math.sin(a)), fill=INKPEN, width=2 * S)
        d.text(P(bx + 36, by), 'Sam', font=KF(34), fill=(30, 90, 170), anchor='lm')
    place(im, pg, 470, 668, -2.0, blur=16, off=(14, 22), alpha=0.5)
    plant(im)

    def extra(sheet, sd, w, h, y):
        if cfg.get('stamp'):
            st = Image.new('RGBA', (int(300 * S), int(90 * S)), (0, 0, 0, 0))
            dd = ImageDraw.Draw(st)
            dd.rounded_rectangle([4 * S, 4 * S, 296 * S, 86 * S], radius=10 * S, outline=MAG + (235,), width=6 * S)
            dd.text((150 * S, 46 * S), 'APPROVED', font=N(900, 50), fill=MAG + (235,), anchor='mm')
            a = np.asarray(st).astype(np.float32)
            a[..., 3] *= np.clip(rng.uniform(0.55, 1.0, a.shape[:2]) * 1.2, 0, 1)
            st = Image.fromarray(a.astype(np.uint8), 'RGBA').rotate(-8, resample=Image.BICUBIC, expand=True)
            sheet.alpha_composite(st, (int(24 * S), int((y + 4) * S)))
            heart(ImageDraw.Draw(sheet), w - 50, y + 50, 20, ORANGE)
        if cfg.get('nextyear'):
            f = HF(60, 700)
            sd.text((30 * S, (y + 4) * S), 'Next year.', font=f, fill=MAG)
            tw = f.getlength('Next year.') / S
            for k in range(2):
                yy = y + 76 + k * 9
                sd.line([(30 * S, yy * S), ((30 + tw) * S, (yy - 3 + k * 2) * S)], fill=MAG, width=4 * S)

    tall = cfg.get('stamp') or cfg.get('nextyear')
    st = sticky_stack(cfg['note'], 380, 380 if tall else 330, extra)
    place(im, st, 850, 1000, 5, blur=12, off=(12, 18), alpha=0.45)
    if cfg.get('lights'):
        fairy_lights(im)
    chrome(im, n, m)
    return im


def cover():
    im = desk(0)
    props(im)
    pg, d, _ = page(PLUM, None, None)
    d.rectangle(P(14, HEAD0, CW - 14, HEAD1 + 150), fill=PLUM)
    d.text(P(CW / 2, HEAD0 + 52), 'OUR FAMILY CALENDAR', font=N(800, 28), fill=PEACH, anchor='mm')
    d.text(P(CW / 2, HEAD0 + 200), '2026', font=N(900, 160), fill=(255, 255, 255), anchor='mm')
    f = HF(86, 700)
    d.text(P(CW / 2, 520), 'Our first year', font=f, fill=INKPEN, anchor='mm')
    d.text(P(CW / 2, 616), 'of fostering.', font=f, fill=INKPEN, anchor='mm')
    heart(d, CW / 2 + 230, 618, 26, MAG)
    d.text(P(CW / 2, 720), 'Twelve months.', font=N(800, 38), fill=MAG, anchor='mm')
    d.text(P(CW / 2, 768), 'One phone call.', font=N(800, 38), fill=MAG, anchor='mm')
    place(im, pg, 470, 668, -2.0, blur=16, off=(14, 22), alpha=0.5)
    plant(im)
    st = sticky_stack('Swipe through our year, month by month.', 330, 250, size=42)
    place(im, st, 860, 1085, 6, blur=12, off=(12, 18), alpha=0.45)
    chrome(im, 1, 0)
    return im


def phone():
    w, h = 300, 600
    im = Image.new('RGBA', (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(0, 0, w, h), radius=44 * S, fill=(24, 24, 30))
    d.rounded_rectangle(P(12, 12, w - 12, h - 12), radius=34 * S, fill=(52, 20, 46))
    d.rounded_rectangle(P(w / 2 - 44, 22, w / 2 + 44, 38), radius=8 * S, fill=(24, 24, 30))
    d.text(P(w / 2, 96), 'Calling…', font=N(700, 24), fill=(230, 210, 225), anchor='mm')
    d.ellipse(P(w / 2 - 62, 130, w / 2 + 62, 254), fill=(255, 255, 255))
    lg = Image.open(LOGO).convert('RGBA')
    lgw = 100
    lg = lg.resize((lgw * S, int(lg.height * lgw / lg.width * S)), Image.LANCZOS)
    im.alpha_composite(lg, (int((w / 2 - lgw / 2) * S), int((192 - lg.height / S / 2) * S)))
    d.text(P(w / 2, 290), 'Organic', font=N(900, 34), fill=(255, 255, 255), anchor='mm')
    d.text(P(w / 2, 330), 'Fostering', font=N(900, 34), fill=(255, 255, 255), anchor='mm')
    d.text(P(w / 2, 372), '00:01', font=N(700, 22), fill=PEACH, anchor='mm')
    d.ellipse(P(w / 2 - 40, 470, w / 2 + 40, 550), fill=(97, 168, 10))
    d.arc(P(w / 2 - 18, 492, w / 2 + 18, 528), 200, 340, fill=(255, 255, 255), width=7 * S)
    d.line(P(w / 2 - 22, 160 + 340, w / 2 + 22, 160 + 340), fill=(255, 255, 255, 0), width=1)
    return im


def ending():
    im = desk(5)
    place(im, pen(), 320, 905, -24, blur=6, off=(6, 10), alpha=0.4)
    place(im, mug(), 975, 150, 0, blur=16, off=(16, 22), alpha=0.5)
    pg, d, pos = page(PLUM, 'JANUARY', '2027', (2027, 1), blank=True)
    x0, y0, r, c = pos[4]
    marker_ring(d, x0 + 22, y0 + 18, 26, 21, MAG)
    d.text(P(x0 + CELLW / 2, y0 + CELLH - 22), 'call?', font=HF(30), fill=MAG, anchor='mm')
    f = HF(46)
    d.text(P(GX0 + 6, NOTES_Y + 32), 'Your year could start', font=f, fill=INKPEN)
    d.text(P(GX0 + 6, NOTES_Y + 80), 'with one phone call.', font=f, fill=INKPEN)
    heart(d, GX0 + 380, NOTES_Y + 108, 18, MAG)
    sc = 0.70
    pg = pg.resize((int(pg.width * sc), int(pg.height * sc)), Image.LANCZOS)
    place(im, pg, 430, 470, -3.0, blur=16, off=(14, 22), alpha=0.5)
    place(im, phone(), 835, 640, 9, blur=14, off=(14, 22), alpha=0.5)
    plant(im)
    # the message card
    cw_, ch_ = 900, 330
    card = Image.new('RGBA', (cw_ * S, ch_ * S), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([0, 0, cw_ * S, ch_ * S], radius=22 * S, fill=(255, 252, 248))
    cd.rectangle([0, 0, cw_ * S, 12 * S], fill=PLUM)
    cd.text((cw_ / 2 * S, 70 * S), 'One year. It started with', font=N(900, 50), fill=PLUM, anchor='mm')
    cd.text((cw_ / 2 * S, 128 * S), 'one phone call.', font=N(900, 50), fill=MAG, anchor='mm')
    f = N(900, 38)
    label = 'Start your enquiry'
    tw = f.getlength(label) / S
    bw, bh = tw + 60 + 44, 84
    bx0, by0 = cw_ / 2 - bw / 2, 172
    cd.rounded_rectangle(P(bx0, by0, bx0 + bw, by0 + bh), radius=42 * S, fill=ORANGE)
    cd.text(P(bx0 + 36, by0 + bh / 2), label, font=f, fill=(255, 255, 255), anchor='lm')
    ax, ay = bx0 + 36 + tw + 20, by0 + bh / 2
    cd.line(P(ax, ay, ax + 24, ay), fill=(255, 255, 255), width=6 * S)
    cd.line(P(ax + 13, ay - 11, ax + 24, ay, ax + 13, ay + 11), fill=(255, 255, 255), width=6 * S, joint='curve')
    cd.text((cw_ / 2 * S, 292 * S), 'It carries no obligation.   organicfostering.co.uk', font=N(700, 28), fill=PLUM, anchor='mm')
    place(im, card, 540, 1130, -1.0, blur=14, off=(10, 18), alpha=0.45)
    chrome(im, TOTAL, None)
    return im


ORDER = [('cover', None), ('m', 1), ('m', 2), ('m', 3), ('m', 5), ('m', 7), ('m', 10), ('m', 12), ('end', None)]


def build(n):
    kind, m = ORDER[n - 1]
    return cover() if kind == 'cover' else ending() if kind == 'end' else month_slide(n, m)


def main():
    os.makedirs(OUT, exist_ok=True)
    which = [int(a) for a in sys.argv[1:]] or list(range(1, TOTAL + 1))
    for n in which:
        im = build(n).convert('RGB').resize((W, H), Image.LANCZOS)
        im.save(f'{OUT}/slide_{n:02d}.jpg', quality=93)
        print('slide', n)
    files = [f'{OUT}/slide_{n:02d}.jpg' for n in range(1, TOTAL + 1)]
    if all(os.path.exists(f) for f in files):
        tw, th = 360, 450
        sheet = Image.new('RGB', (3 * tw + 4 * 16, 3 * th + 4 * 16), (246, 234, 243))
        for i, f in enumerate(files):
            r, c = divmod(i, 3)
            sheet.paste(Image.open(f).resize((tw, th), Image.LANCZOS), (16 + c * (tw + 16), 16 + r * (th + 16)))
        sheet.save(f'{OUT}/overview.jpg', quality=90)
        print('overview')


if __name__ == '__main__':
    main()
