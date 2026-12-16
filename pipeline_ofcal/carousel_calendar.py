"""Organic Fostering carousel "The Calendar" - 9 slides, 1080x1350, drawn in code (no credits).
A real wall calendar hanging in a family kitchen: wire binding, hook, paper texture, true 2026 dates. Each month page
has the key date marked by hand, the story on a sticky note and small life details (cleaning scribbles, an APPROVED
stamp, a gold star, Sam's own doodle). A year progress bar fills under every slide. The last slide is a blank 2027
calendar: your year could start with one phone call.
-> reel/organic_fostering/the_calendar/slide_01.jpg ... slide_09.jpg + overview.jpg + CAPTION.txt"""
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
INKPEN = (40, 36, 60)
PAPER = (252, 250, 245)
GREY = (150, 146, 150)
TOTAL = 9
rng = np.random.default_rng(12)

# paper geometry (1x)
PX0, PX1, PY0, PY1 = 120, 960, 150, 1140
HEAD0, HEAD1 = 168, 392
GRID_X0, GRID_Y0, CELL_W, CELL_H = PX0 + 30, 462, (PX1 - PX0 - 60) / 7, 96

MONTHS = {
    1: dict(col=PLUM, date=12, note='Finally called Organic Fostering. Only took me two years.', side='r'),
    2: dict(col=MAG, date=7, note='Home visit. Cleaned for three days. Nobody looked at the oven.', side='l',
            cells={4: 'clean', 5: 'clean', 6: 'clean', 7: 'visit'}),
    3: dict(col=GREEN, date=14, note='Training. Met six lovely people just as nervous as us.', side='l', cells={14: 'training'}),
    5: dict(col=ORANGE, date=14, note='Panel today. Hands shaking.', side='l', stamp='APPROVED', heart=True),
    7: dict(col=PLUM, date=9, note='The call came. Sam, 11. Likes football and ketchup on everything.', side='r',
            cells={9: 'Sam'}, ketchup=True),
    10: dict(col=MAG, date=15, note='Parents’ evening. Proudest I’ve ever been of anyone.', side='l', star=True),
    12: dict(col=GREEN, date=20, note='Sam asked if he can help with Christmas dinner next year.', side='l',
             cells={25: 'dinner'}, nextyear=True, snow=True, kid=True),
}


def N(w, s):
    return ImageFont.truetype(NUN.format(w), int(s * S))


def HF(s, wght=600):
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


# ------------------------------------------------------------------ wall
def wall():
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
    yn, xn = yy / (H * S), xx / (W * S)
    top, bot = np.array([250, 228, 222], np.float32), np.array([238, 208, 204], np.float32)
    img = top * (1 - yn[..., None]) + bot * yn[..., None]
    light = np.exp(-(((xn - 0.25) / 0.6) ** 2 + ((yn - 0.15) / 0.7) ** 2))[..., None]
    img = img + light * 10
    n = cv2_free_noise(img.shape[:2])
    img = img + n[..., None] * 3.2
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')


def cv2_free_noise(shape):
    a = rng.normal(0, 1, (shape[0] // 4 + 1, shape[1] // 4 + 1)).astype(np.float32)
    im = Image.fromarray(((a - a.min()) / (a.max() - a.min()) * 255).astype(np.uint8)).resize((shape[1], shape[0]), Image.BICUBIC)
    b = np.asarray(im).astype(np.float32) / 255 - 0.5
    return b * 2 + rng.normal(0, 0.35, shape)


# ------------------------------------------------------------------ calendar pieces
def shadow_rect(im, box, radius=10, blur=18, off=(10, 16), alpha=80):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    x0, y0, x1, y1 = box
    ImageDraw.Draw(lay).rounded_rectangle(P(x0 + off[0], y0 + off[1], x1 + off[0], y1 + off[1]), radius=radius * S, fill=(80, 30, 50, alpha))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur * S)))


def paper(im):
    shadow_rect(im, (PX0, PY0, PX1, PY1))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(PX0, PY0, PX1, PY1), radius=8 * S, fill=PAPER)
    # paper grain
    a = np.asarray(im).astype(np.float32)
    x0, y0, x1, y1 = [v * S for v in (PX0, PY0, PX1, PY1)]
    region = a[y0:y1, x0:x1, :3]
    region += rng.normal(0, 2.2, region.shape[:2])[..., None]
    a[y0:y1, x0:x1, :3] = region
    im2 = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    im.paste(im2)
    # string from the hook
    d = ImageDraw.Draw(im)
    d.line(P(540, 74, 330, PY0 + 6), fill=(120, 100, 90), width=3 * S)
    d.line(P(540, 74, 750, PY0 + 6), fill=(120, 100, 90), width=3 * S)
    d.ellipse(P(530, 62, 550, 82), fill=(150, 130, 120))
    d.ellipse(P(535, 66, 543, 74), fill=(210, 200, 190))
    # wire binding
    for i in range(24):
        x = PX0 + 40 + i * (PX1 - PX0 - 80) / 23
        d.ellipse(P(x - 5, PY0 + 8, x + 5, PY0 + 18), fill=(70, 60, 60))
        d.arc(P(x - 7, PY0 - 14, x + 7, PY0 + 16), 180, 360, fill=(60, 60, 66), width=3 * S)


def header(im, col, title, year):
    d = ImageDraw.Draw(im)
    d.rectangle(P(PX0 + 16, HEAD0, PX1 - 16, HEAD1), fill=col)
    # soft decorative circles in the header
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(lay)
    for (cx, cy, r) in [(PX1 - 90, HEAD0 + 40, 120), (PX1 - 210, HEAD1 - 10, 70), (PX0 + 380, HEAD0 - 20, 60)]:
        g.ellipse(P(cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 26))
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).rectangle(P(PX0 + 16, HEAD0, PX1 - 16, HEAD1), fill=255)
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.split()[3]), np.asarray(mask))))
    im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    d.text(P(PX0 + 52, HEAD1 - 34), title, font=N(900, 112), fill=(255, 255, 255), anchor='ls')
    d.text(P(PX1 - 52, HEAD1 - 44), year, font=N(800, 40), fill=(255, 255, 255, 210), anchor='rs')


def grid(im, year, month, blank=False):
    d = ImageDraw.Draw(im)
    for i, wd in enumerate('MTWTFSS'):
        d.text(P(GRID_X0 + (i + 0.5) * CELL_W, GRID_Y0 - 30), wd, font=N(800, 24), fill=GREY, anchor='mm')
    weeks = calendar.Calendar(0).monthdayscalendar(year, month)
    pos = {}
    for r, wk in enumerate(weeks):
        for c, day in enumerate(wk):
            x0 = GRID_X0 + c * CELL_W
            y0 = GRID_Y0 + r * CELL_H
            d.rectangle(P(x0, y0, x0 + CELL_W, y0 + CELL_H), outline=(226, 220, 222), width=1 * S)
            if day:
                d.text(P(x0 + 12, y0 + 8), str(day), font=N(700, 24), fill=(120, 116, 122) if not blank else (170, 166, 170))
                pos[day] = (x0 + CELL_W / 2, y0 + CELL_H / 2, r, c)
    return pos


def marker_ring(im, cx, cy, rx, ry, col, width=5):
    d = ImageDraw.Draw(im)
    for loop in range(2):
        pts = []
        a0 = rng.uniform(0, 6.28)
        for k in range(80):
            a = a0 + k / 79 * (2 * math.pi + 0.5)
            wob = 1 + 0.06 * math.sin(a * 3 + loop) + rng.normal(0, 0.008)
            pts.append(((cx + math.cos(a) * rx * wob + loop * 3) * S, (cy + math.sin(a) * ry * wob - loop * 2) * S))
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


def star(im, cx, cy, r, rot=12):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    pts = []
    for k in range(10):
        a = math.radians(rot - 90 + k * 36)
        rr = r if k % 2 == 0 else r * 0.45
        pts.append(((cx + math.cos(a) * rr) * S, (cy + math.sin(a) * rr) * S))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(x + 4 * S, y + 6 * S) for x, y in pts], fill=(60, 30, 0, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4 * S)))
    d.polygon(pts, fill=(246, 190, 40))
    inner = [((cx + (x / S - cx) * 0.6) * S, (cy + (y / S - cy) * 0.6 - 3) * S) for x, y in pts]
    d.polygon(inner, fill=(255, 222, 110))
    im.alpha_composite(lay)


def sticky(im, cx, cy, w, h, ang, draw_fn, col=PEACH):
    """sticky note centred at (cx, cy), rotated by ang degrees; draw_fn(draw, w, h) writes on it (1x coords)"""
    note = Image.new('RGBA', (int(w * S), int(h * S)), col + (255,))
    nd = ImageDraw.Draw(note)
    # slightly darker glue strip and curled bottom
    nd.rectangle([0, 0, w * S, 26 * S], fill=tuple(max(0, c - 14) for c in col) + (255,))
    a = np.asarray(note).astype(np.float32)
    yy = np.linspace(0, 1, a.shape[0])[:, None]
    a[..., :3] *= (1 - 0.06 * yy ** 3)[..., None]
    a[..., :3] += rng.normal(0, 1.8, a.shape[:2])[..., None]
    note = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    draw_fn(ImageDraw.Draw(note), w, h, note)
    rot = note.rotate(ang, resample=Image.BICUBIC, expand=True)
    x, y = int(cx * S - rot.width / 2), int(cy * S - rot.height / 2)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    blk = Image.new('RGBA', rot.size, (70, 30, 40, 255))
    blk.putalpha(rot.split()[3].point(lambda v: int(v * 0.42)))
    sh.alpha_composite(blk, (x + 10 * S, y + 16 * S))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10 * S)))
    im.alpha_composite(rot, (x, y))


def note_writer(text, extra=None, size=50):
    def fn(d, w, h, note):
        f = HF(size, 650)
        lines = wrap(text, f, w - 70)
        y = 58
        for ln in lines:
            d.text((36 * S, y * S), ln, font=f, fill=INKPEN)
            y += size * 1.12
        if extra:
            extra(d, w, h, y, note)
    return fn


def progress(im, month):
    d = ImageDraw.Draw(im)
    labels = 'JFMAMJJASOND'
    x0, x1, y = 230, 850, 1234
    step = (x1 - x0) / 11
    d.line(P(x0, y, x1, y), fill=(220, 190, 196), width=3 * S)
    if month:
        d.line(P(x0, y, x0 + step * (month - 1), y), fill=PLUM, width=3 * S)
    for i, ch in enumerate(labels):
        x = x0 + i * step
        m = i + 1
        if month and m == month:
            d.ellipse(P(x - 13, y - 13, x + 13, y + 13), fill=MAG)
        elif month and m < month:
            d.ellipse(P(x - 7, y - 7, x + 7, y + 7), fill=PLUM)
        else:
            d.ellipse(P(x - 7, y - 7, x + 7, y + 7), fill=(255, 255, 255), outline=(210, 180, 190), width=2 * S)
        d.text(P(x, y + 34), ch, font=N(800, 20), fill=MAG if (month and m == month) else (170, 120, 150), anchor='mm')


def chrome(im, n):
    lg = Image.open(LOGO).convert('RGBA')
    lw = 160
    lg = lg.resize((lw * S, int(lg.height * lw / lg.width * S)), Image.LANCZOS)
    im.alpha_composite(lg, (36 * S, 28 * S))
    d = ImageDraw.Draw(im)
    d.text(P(W - 44, 50), f'{n} / {TOTAL}', font=N(800, 24), fill=PLUM, anchor='rm')
    if n < TOTAL:
        ax, ay = W - 60, 1300
        d.text(P(ax - 34, ay), 'swipe', font=N(800, 22), fill=(170, 120, 150), anchor='rm')
        d.line(P(ax - 24, ay, ax + 8, ay), fill=MAG, width=4 * S)
        d.line(P(ax - 4, ay - 10, ax + 8, ay, ax - 4, ay + 10), fill=MAG, width=4 * S, joint='curve')


# ------------------------------------------------------------------ slides
def month_slide(n, m):
    cfg = MONTHS[m]
    im = wall()
    paper(im)
    header(im, cfg['col'], calendar.month_name[m].upper(), '2026')
    pos = grid(im, 2026, m)
    d = ImageDraw.Draw(im)
    # little handwritten notes inside cells
    for day, txt in cfg.get('cells', {}).items():
        cx, cy, r, c = pos[day]
        d.text(P(cx, cy + 22), txt, font=HF(30, 600), fill=cfg['col'] if txt != 'clean' else (120, 110, 130), anchor='mm')
        if txt == 'clean':
            d.line(P(cx - 30, cy + 34, cx + 30, cy + 30), fill=(170, 160, 170), width=2 * S)
    cx, cy, r, c = pos[cfg['date']]
    nx_, ny_ = cx - CELL_W / 2 + 26, cy - CELL_H / 2 + 22       # the printed date number
    if cfg.get('heart'):
        heart(d, nx_ + 2, ny_ + 4, 36, MAG, width=4)
    elif cfg.get('star'):
        star(im, nx_ + 38, ny_ + 16, 30)
        marker_ring(im, nx_, ny_, 26, 21, MAG, 4)
    else:
        marker_ring(im, nx_, ny_, 27, 22, MAG, 4)
    if cfg.get('ketchup'):
        heart(ImageDraw.Draw(im), nx_ + 40, ny_ - 8, 12, (214, 40, 40))
    if cfg.get('snow'):
        dd = ImageDraw.Draw(im)
        for (sx, sy) in [(pos[26][0] + 18, pos[26][1] + 12), (pos[27][0] + 18, pos[27][1] + 12), (pos[13][0] + 22, pos[13][1] + 14)]:
            for k in range(3):
                a = math.radians(k * 60)
                dd.line(P(sx - 16 * math.cos(a), sy - 16 * math.sin(a), sx + 16 * math.cos(a), sy + 16 * math.sin(a)), fill=(90, 150, 200), width=3 * S)
    # sticky note on the side away from the date
    side = 'r' if c <= 3 and cfg['side'] == 'r' else ('l' if c >= 3 else cfg['side'])
    nx = 690 if side == 'r' else 390
    ang = -4 if side == 'r' else 3.5

    def extra(dd, w, h, y, note):
        if cfg.get('stamp'):
            st = Image.new('RGBA', (int(330 * S), int(96 * S)), (0, 0, 0, 0))
            sd = ImageDraw.Draw(st)
            sd.rounded_rectangle([4 * S, 4 * S, 326 * S, 92 * S], radius=10 * S, outline=MAG + (235,), width=6 * S)
            sd.text((165 * S, 50 * S), 'APPROVED', font=N(900, 56), fill=MAG + (235,), anchor='mm')
            a = np.asarray(st).astype(np.float32)
            a[..., 3] *= np.clip(rng.uniform(0.55, 1.0, a.shape[:2]) * 1.2, 0, 1)
            st = Image.fromarray(a.astype(np.uint8), 'RGBA').rotate(-8, resample=Image.BICUBIC, expand=True)
            note.alpha_composite(st, (int(30 * S), int((y + 6) * S)))
            heart(ImageDraw.Draw(note), w - 62, y + 56, 24, ORANGE)
        if cfg.get('nextyear'):
            f = HF(64, 700)
            dd.text((36 * S, (y + 8) * S), 'Next year.', font=f, fill=MAG)
            tw = f.getlength('Next year.') / S
            for k in range(2):
                yy = y + 84 + k * 10
                dd.line([(36 * S, yy * S), ((36 + tw) * S, (yy - 3 + k * 2) * S)], fill=MAG, width=4 * S)

    nh = 420 if cfg.get('stamp') or cfg.get('nextyear') else 360
    sticky(im, nx, 930, 450, nh, ang, note_writer(cfg['note'], extra))
    if cfg.get('kid'):          # Sam's own doodle and name on the paper
        dd = ImageDraw.Draw(im)
        bx, by = 840 if side == 'l' else 230, 1092
        dd.ellipse(P(bx - 22, by - 22, bx + 22, by + 22), outline=INKPEN, width=3 * S)
        pent = [((bx + 9 * math.cos(math.radians(-90 + k * 72))) * S, (by + 9 * math.sin(math.radians(-90 + k * 72))) * S) for k in range(5)]
        dd.polygon(pent, fill=INKPEN)
        for k in range(5):
            a = math.radians(-90 + k * 72)
            dd.line(P(bx + 9 * math.cos(a), by + 9 * math.sin(a), bx + 21 * math.cos(a), by + 21 * math.sin(a)), fill=INKPEN, width=2 * S)
        dd.text(P(bx + (34 if side == 'l' else 34), by - 6), 'Sam', font=KF(34), fill=(30, 90, 170), anchor='lm' if side == 'r' else 'lm')
    progress(im, m)
    chrome(im, n)
    return im


def cover():
    im = wall()
    paper(im)
    d = ImageDraw.Draw(im)
    d.rectangle(P(PX0 + 16, HEAD0, PX1 - 16, HEAD1 + 120), fill=PLUM)
    d.text(P(W / 2, HEAD0 + 60), 'OUR FAMILY CALENDAR', font=N(800, 30), fill=PEACH, anchor='mm')
    d.text(P(W / 2, HEAD0 + 200), '2026', font=N(900, 170), fill=(255, 255, 255), anchor='mm')
    f = HF(84, 700)
    for k, ln in enumerate(('Our first year', 'of fostering.')):
        d.text(P(W / 2, 650 + k * 96), ln, font=f, fill=INKPEN, anchor='mm')
    heart(d, 780, 755, 26, MAG)
    d.text(P(W / 2, 890), 'Twelve months. One phone call.', font=N(800, 38), fill=MAG, anchor='mm')
    d.text(P(W / 2, 950), 'Swipe through our year', font=N(700, 32), fill=(120, 100, 115), anchor='mm')
    d.line(P(W / 2 - 40, 1010, W / 2 + 40, 1010), fill=MAG, width=4 * S)
    d.line(P(W / 2 + 26, 998, W / 2 + 40, 1010, W / 2 + 26, 1022), fill=MAG, width=4 * S, joint='curve')
    progress(im, 0)
    chrome(im, 1)
    return im


def ending():
    # a fresh, blank 2027 calendar, smaller, with the CTA below
    cal = wall()
    paper(cal)
    header(cal, PLUM, 'JANUARY', '2027')
    grid(cal, 2027, 1, blank=True)
    sticky(cal, 630, 900, 480, 330, -4, note_writer('Your year could start with one phone call.', size=66))
    sc = 0.68
    small = cal.resize((int(W * S * sc), int(H * S * sc)), Image.LANCZOS)
    im = wall()
    im.alpha_composite(small, (int((W * S - small.width) / 2), int(-30 * S)))
    d = ImageDraw.Draw(im)
    d.text(P(W / 2, 900), 'One year.', font=N(900, 70), fill=PLUM, anchor='mm')
    d.text(P(W / 2, 980), 'It started with one phone call.', font=N(900, 50), fill=MAG, anchor='mm')
    f = N(900, 42)
    label = 'Start your enquiry'
    tw = f.getlength(label) / S
    w, h = tw + 64 + 46, 96
    x0, y0 = W / 2 - w / 2, 1050
    shadow_rect(im, (x0, y0, x0 + w, y0 + h), radius=48, blur=10, off=(0, 8), alpha=70)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(x0, y0, x0 + w, y0 + h), radius=48 * S, fill=ORANGE)
    d.text(P(x0 + 40, y0 + h / 2), label, font=f, fill=(255, 255, 255), anchor='lm')
    ax, ay = x0 + 40 + tw + 22, y0 + h / 2
    d.line(P(ax, ay, ax + 26, ay), fill=(255, 255, 255), width=6 * S)
    d.line(P(ax + 14, ay - 12, ax + 26, ay, ax + 14, ay + 12), fill=(255, 255, 255), width=6 * S, joint='curve')
    d.text(P(W / 2, 1192), 'It carries no obligation.', font=N(700, 34), fill=PLUM, anchor='mm')
    d.text(P(W / 2, 1240), 'organicfostering.co.uk', font=N(800, 36), fill=MAG, anchor='mm')
    chrome(im, TOTAL)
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
