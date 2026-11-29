"""BMHC "Mosque visit: Do's vs Don'ts" carousel - 6 slides, 1080x1350 (4:5, per the BMHC guide).
Idea taken from the user's Pinterest reference (pin.it/56Kt6vAyX: a scrapbook "Do's vs Don'ts" cover on a fabric
ground, tilted photo cards with cream frames, taped polaroids, a film strip and silver letter beads spelling VS).
BMHC brand: ink ground with a linen texture, white type, Inter only, one pillar colour (lime, Sunnah Daily Habits),
pillar tag top-left, the logo's building line art as a watermark, the four bars, reversed logo on the last slide.
Every element goes through CT.put(..., key) so carousel_collage_anim.py can animate the same layouts.
-> reel/bmhc/mosque_visit_dos_donts/slide_1..6.jpg + strip.jpg"""
import os, sys, math, functools, importlib.util
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('ct', os.path.join(ROOT, 'pipeline_trends', 'carousel_trends.py'))
CT = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CT)
to8 = CT.to8
text, paste, put, rrect, lines, wrap, arrow, rot, scale_spr, hx = CT.text, CT.paste, CT.put, CT.rrect, CT.lines, CT.wrap, CT.arrow, CT.rot, CT.scale_spr, CT.hx
WS = f'{ROOT}/workspace_collage'
WEB = f'{ROOT}/workspace_bmhc/web/img'
OUT = f'{ROOT}/reel/bmhc/mosque_visit_dos_donts'
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
LIME, INK, SLATE, STONE, MIST, WHITE = hx('#69FF00'), hx('#0B0B0B'), hx('#5C5C5C'), hx('#E9E6DF'), hx('#F6F5F1'), hx('#FFFFFF')
SOFT = hx('#BDBDBD')
BARS = [hx('#E60585'), hx('#2DC892'), hx('#FF4200'), LIME]


# ------------------------------------------------------------------ ground: ink linen + building watermark
@functools.lru_cache(maxsize=None)
def ground(wm_y=150, wm_w=880, wm_a=0.07):
    rng = np.random.default_rng(3)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n1, n2 = rng.normal(0, 1, (H, W)).astype(np.float32), rng.normal(0, 1, (H, W)).astype(np.float32)
    horiz = cv2.GaussianBlur(n1, (0, 0), sigmaX=7, sigmaY=0.6)
    vert = cv2.GaussianBlur(n2, (0, 0), sigmaX=0.6, sigmaY=7)
    horiz, vert = horiz / horiz.std(), vert / vert.std()
    fine = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)
    lum = 0.050 + 0.007 * horiz + 0.007 * vert + 0.003 * fine
    vig = 1 - 0.35 * (((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2)
    c = np.clip(lum * vig, 0, 1)[..., None] * np.ones(3, np.float32)
    c = c * np.array([1.0, 1.0, 1.03], np.float32)
    if wm_a:
        b = building(wm_w)
        paste(c, np.dstack([np.ones(b.shape[:2] + (3,), np.float32), b[..., 3] * wm_a]), (W - b.shape[1]) / 2, wm_y)
    return c


@functools.lru_cache(maxsize=None)
def logo_rev():
    """The supplied logo reversed for ink (line art + wordmark white, the four bars keep their colours)."""
    a = np.asarray(Image.open(f'{ROOT}/workspace_bmhc_posts/bmhc_logo_transparent.png').convert('RGBA'), np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]
    sat = rgb.max(-1) - rgb.min(-1)
    bar = np.clip((sat - 0.18) / 0.12, 0, 1)
    out = WHITE[None, None] * (1 - bar[..., None]) + rgb * bar[..., None]
    ys, xs = np.where(al > 0.1)
    return np.dstack([out, al])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


@functools.lru_cache(maxsize=None)
def logo_w(w):
    l = logo_rev()
    return cv2.resize(l, (w, int(l.shape[0] * w / l.shape[1])), interpolation=cv2.INTER_AREA)


@functools.lru_cache(maxsize=None)
def building(w):
    """The building line art alone (top of the logo, above the wordmark), for watermarks."""
    l = logo_rev()
    al = l[..., 3] * (l[..., :3].min(-1) > 0.8)            # white parts only, not the bars
    rows = np.where(al.max(1) > 0.2)[0]
    gaps = np.where(np.diff(rows) > 6)[0]                      # first gap = between building and wordmark
    cut = rows[gaps[0]] + 1 if len(gaps) else int(l.shape[0] * 0.66)
    b = l[:cut].copy()
    b[..., :3] = 1
    b[..., 3] = al[:cut]
    return cv2.resize(b, (w, int(b.shape[0] * w / b.shape[1])), interpolation=cv2.INTER_AREA)


# ------------------------------------------------------------------ scrapbook pieces
FOCUS = {'shoes': (0.5, 0.62), 'hall': (0.6, 0.5), 'outfit': (0.45, 0.5), 'scarf': (0.6, 0.45), 'silent': (0.42, 0.55),
         'photo': (0.62, 0.45), 'mat': (0.32, 0.72), 'garlic': (0.6, 0.6), 'bhmc-f': (0.5, 0.45),
         '1-BMHC-web': (0.5, 0.4), 'Dut-kbsW4AIRs6T': (0.5, 0.22)}


@functools.lru_cache(maxsize=None)
def photo(name, w, h, r=0):
    p = f'{WS}/img/{name}.png'
    if not os.path.exists(p):
        p = next(f'{WEB}/{name}{e}' for e in ('.png', '.jpg') if os.path.exists(f'{WEB}/{name}{e}'))
    im = Image.open(p).convert('RGB')
    if name == 'Dut-kbsW4AIRs6T':                           # the tower only (crop out the car and people below)
        im = im.crop((0, 0, im.size[0], int(im.size[1] * 0.62)))
    iw, ih = im.size
    sc = max(w / iw, h / ih)
    rw, rh = int(iw * sc + 0.5), int(ih * sc + 0.5)
    im = im.resize((rw, rh), Image.LANCZOS)
    fx, fy = FOCUS.get(name, (0.5, 0.5))
    x0 = int(np.clip(fx * rw - w / 2, 0, rw - w))
    y0 = int(np.clip(fy * rh - h / 2, 0, rh - h))
    a = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)), np.float32) / 255
    m = rrect(w, h, r, WHITE)[..., 3] if r else np.ones((h, w), np.float32)
    return np.dstack([a, m])


def framed(name, w, h, border=16, r=30, col=MIST):
    """A photo in a cream rounded frame, like the reference cards."""
    f = rrect(w, h, r, col)
    paste(f, photo(name, w - 2 * border, h - 2 * border, max(6, r - border)), border, border)
    return f


@functools.lru_cache(maxsize=None)
def tape(w=150, h=46, seed=0):
    rng = np.random.default_rng(seed)
    a = np.ones((h, w), np.float32) * 0.72
    for x0 in (0, w - 1):                                   # torn short edges
        for y in range(h):
            d = int(abs(rng.normal(0, 2.2)))
            if x0 == 0:
                a[y, :d] = 0
            else:
                a[y, w - d:] = 0
    tex = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2) * 0.05
    rgb = np.clip(np.ones((h, w, 3), np.float32) * np.array([0.93, 0.92, 0.89], np.float32) + tex[..., None], 0, 1)
    return np.dstack([rgb, a])


@functools.lru_cache(maxsize=None)
def polaroid(name, w=230, seed=1):
    ph = w - 26
    p = np.zeros((w + 46, w, 4), np.float32)
    p[..., :3] = WHITE
    p[..., 3] = 1
    paste(p, photo(name, ph, ph), 13, 13)
    out = np.pad(p, ((40, 40), (40, 40), (0, 0)))
    t1, t2 = rot(tape(110, 38, seed), 38), rot(tape(110, 38, seed + 7), -38)
    paste(out, t1, 0, -6)
    paste(out, t2, out.shape[1] - t2.shape[1], -6)
    t3, t4 = rot(tape(110, 38, seed + 3), -38), rot(tape(110, 38, seed + 5), 38)
    paste(out, t3, 0, out.shape[0] - t3.shape[0] + 6)
    paste(out, t4, out.shape[1] - t4.shape[1], out.shape[0] - t4.shape[0] + 6)
    return out


@functools.lru_cache(maxsize=None)
def filmstrip(names, fw=210, fh=170):
    n = len(names)
    h = n * (fh + 16) + 60
    s = np.zeros((h, fw + 56, 4), np.float32)
    s[..., :3] = hx('#141414')
    s[..., 3] = 1
    for y in range(14, h - 10, 22):
        for x in (8, fw + 56 - 20):
            cv2.rectangle(s, (x, y), (x + 11, y + 9), (0.55, 0.55, 0.55, 1), -1)
    for i, nm in enumerate(names):
        paste(s, photo(nm, fw, fh), 28, 30 + i * (fh + 16))
    return s


@functools.lru_cache(maxsize=None)
def bead(letter, size):
    a = CT.load_rgba(f'{WS}/assets/bead_{letter}.png')
    ys, xs = np.where(a[..., 3] > 0.05)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return cv2.resize(a, (size, int(a.shape[0] * size / a.shape[1])), interpolation=cv2.INTER_AREA)


def bead_spr(letter, size):
    """Static bead, or the wobble turntable frame when the animator sets BEAD_FRAME."""
    f = BEAD_FRAME.get(letter)
    if f is None:
        return bead(letter, size)
    a = spin_frame(letter, f % 48)
    s = size / (bead_frac(letter) * 420)
    return cv2.resize(a, (int(a.shape[1] * s), int(a.shape[0] * s)), interpolation=cv2.INTER_AREA)


BEAD_FRAME = {}


@functools.lru_cache(maxsize=None)
def bead_frac(letter):
    a = CT.load_rgba(f'{WS}/assets/bead_{letter}.png')
    xs = np.where(a[..., 3].max(0) > 0.05)[0]
    return (xs.max() - xs.min() + 1) / a.shape[1]


@functools.lru_cache(maxsize=None)
def spin_frame(letter, i):
    return CT.load_rgba(f'{WS}/assets/bead_{letter}_spin/{i:04d}.png')


def shadowed(c, spr, x, y, key, deg=0.0, blur=20, op=0.5, off=14, anchor='c'):
    s = rot(spr, deg)
    sh, p = CT.shadow_of(s, blur=blur, op=op)
    if anchor == 'c':
        put(c, sh, x - sh.shape[1] / 2, y - sh.shape[0] / 2 + off, key)
        put(c, s, x - s.shape[1] / 2, y - s.shape[0] / 2, key)
    return c


def icon(kind, size=26, col=INK):
    m = np.zeros((size + 8, size + 8), np.float32)
    if kind == 'do':
        cv2.polylines(m, [np.array([[4, size // 2 + 4], [size // 2 - 1, size], [size + 3, 6]], np.int32)], False, 1, 5, cv2.LINE_AA)
    else:
        cv2.line(m, (6, 6), (size + 1, size + 1), 1, 5, cv2.LINE_AA)
        cv2.line(m, (size + 1, 6), (6, size + 1), 1, 5, cv2.LINE_AA)
    return np.dstack([np.ones(m.shape + (3,), np.float32) * col, m])


def chip(kind):
    fg, bg, label = (INK, LIME, 'DO') if kind == 'do' else (WHITE, INK, 'DON’T')
    t = text(label, '900', 34, tuple(fg), 0.04)
    ic = icon(kind, 24, fg)
    w = ic.shape[1] + t.shape[1] + 46
    h = 58
    b = rrect(w, h, h // 2, bg)
    paste(b, ic, 18, (h - ic.shape[0]) / 2)
    paste(b, t, 18 + ic.shape[1] + 10, (h - t.shape[0]) / 2)
    return b


def tag(s='SUNNAH'):
    t = text(s, '800', 28, tuple(INK), 0.08)
    b = rrect(t.shape[1] + 40, t.shape[0] + 12, (t.shape[0] + 12) // 2, LIME)
    paste(b, t, 20, 6)
    return b


def header(c):
    put(c, tag(), 64, 58, 'tag')
    put(c, text('@thebmhc', '600', 30, tuple(WHITE)), W - 64, 62, 'handle', anchor='r')


def bars(w=260, h=10):
    b = np.zeros((h, w, 4), np.float32)
    q = w / 4
    for i, col in enumerate(BARS):
        b[:, int(i * q):int((i + 1) * q), :3] = col
    b[..., 3] = 1
    return b


# ------------------------------------------------------------------ slide 1: cover
def cput(c, spr, x, y, key, shadow=None):
    """Place by centre, with an optional soft drop shadow (blur, opacity, offset)."""
    if shadow:
        bl, op, off = shadow
        sh, p = CT.shadow_of(spr, blur=bl, op=op)
        put(c, sh, x, y + off, key, anchor='c')
    put(c, spr, x, y, key, anchor='c')


def slide1():
    c = ground(wm_y=118, wm_w=860, wm_a=0.06).copy()
    header(c)
    put(c, text('MOSQUE VISIT', '800', 112, tuple(WHITE), 0.02), W / 2, 238, 'h1', anchor='c')
    cput(c, rot(text('DO’S', '900', 132, tuple(LIME), 0.0), 5), 238, 425, 'dos')
    cput(c, rot(text('DON’TS', '900', 118, tuple(WHITE), 0.0), -5), 826, 492, 'donts')
    L = framed('bhmc-f', 450, 560)
    cput(c, rot(L, -4), 290, 930, 'cardL', (26, 0.6, 22))
    cput(c, polaroid('shoes', 200, 1), 170, 735, 'polL')
    R = framed('hall', 470, 600)
    fs = filmstrip(('garlic', 'photo', 'silent'), 140, 114)
    paste(R, fs, R.shape[1] - fs.shape[1] - 26, 30)
    paste(R, polaroid('mat', 170, 4), 6, 26)
    cput(c, rot(R, 4), 762, 975, 'cardR', (26, 0.65, 22))
    cput(c, bead_spr('V', 168), 478, 448, 'beadV', (16, 0.7, 18))
    cput(c, bead_spr('S', 168), 580, 565, 'beadS', (16, 0.7, 18))
    put(c, bars(952, 10), 64, 1312, 'bars')
    return c


# ------------------------------------------------------------------ slides 2..5
TOPICS = [
    dict(n='01', title='AT THE DOOR',
         do='Take your shoes off before the prayer area.', do_img='shoes', do_src='',
         dont='Walk in front of someone who is praying.', dont_img='hall', dont_src='Sahih al-Bukhari 510',
         why='Shoes off keeps the prayer space clean. If someone is praying, pass behind them.'),
    dict(n='02', title='WHAT TO WEAR',
         do='Wear loose clothes that cover your arms and legs. Women, bring a scarf for the prayer hall.', do_img='outfit', do_src='',
         dont='Stress about getting it perfect. If you are unsure, just ask.', dont_img='scarf', dont_src='',
         why='Modest, comfortable and relaxed is all you need.'),
    dict(n='03', title='PHONES & PHOTOS',
         do='Switch your phone to silent before you go in.', do_img='silent', do_src='',
         dont='Photograph people praying without asking first.', dont_img='photo', dont_src='',
         why='Prayer is personal. A quiet phone and a quick “may I?” go a long way.'),
    dict(n='04', title='BEFORE YOU SIT',
         do='If you are Muslim, pray two rakʿahs when you arrive, before you sit down.', do_img='mat', do_src='Sahih al-Bukhari 444',
         dont='Come straight from a raw garlic or onion lunch.', dont_img='garlic', dont_src='Sahih al-Bukhari 855',
         why='Both of these come straight from the Sunnah.'),
]


def card(kind, img, body, src, w=940, h=372, pw=400):
    """A landscape scrapbook card: photo left, DO / DON'T chip, the line and its source on the right."""
    f = rrect(w, h, 30, MIST)
    paste(f, photo(img, pw, h - 32, 18), 16, 16)
    tx = 16 + pw + 30
    cw = w - tx - 30
    tl = [l for l in wrap(body, '700', 34, cw) if l]
    tb = lines(tl, '700', 34, INK, 1.27)
    blk = 58 + 18 + tb.shape[0] + (48 if src else 0)
    y = (h - blk) / 2
    paste(f, chip(kind), tx, y)
    paste(f, tb, tx + 2, y + 58 + 18)
    if src:
        paste(f, text(src, '500', 28, tuple(SLATE)), tx + 2, y + 58 + 18 + tb.shape[0] + 14)
    return f


def topic_slide(d):
    c = ground(wm_y=1050, wm_w=760, wm_a=0.05).copy()
    header(c)
    put(c, text(f"{d['n']} / 04", '700', 30, tuple(LIME), 0.1), 64, 140, 'num')
    ts = 84
    while text(d['title'], '800', ts, tuple(WHITE), 0.02).shape[1] > 730:
        ts -= 4
    tt = text(d['title'], '800', ts, tuple(WHITE), 0.02)
    put(c, tt, 60, 176 + (84 - ts) * 0.6, 'title')
    cput(c, bead_spr('V', 112), 880, 196, 'beadV', (12, 0.7, 12))
    cput(c, bead_spr('S', 112), 975, 240, 'beadS', (12, 0.7, 12))
    A = rot(card('do', d['do_img'], d['do'], d['do_src']), -2)
    cput(c, A, W / 2 - 6, 536, 'cardA', (24, 0.6, 20))
    cput(c, rot(tape(160, 46, 11), -6), 600, 352, 'tapeA')
    B = rot(card('dont', d['dont_img'], d['dont'], d['dont_src']), 2)
    cput(c, B, W / 2 + 6, 944, 'cardB', (24, 0.65, 20))
    cput(c, rot(tape(160, 46, 12), 5), 330, 758, 'tapeB')
    wl = [l for l in wrap(d['why'], '600', 32, W - 128 - 110) if l]
    put(c, text('WHY', '800', 28, tuple(LIME), 0.12), 64, 1190, 'whyk')
    put(c, lines(wl, '600', 32, WHITE, 1.32), 170, 1182, 'why')
    put(c, bars(200, 10), 64, H - 38, 'bars')
    return c


# ------------------------------------------------------------------ slide 6: call to action
def slide6():
    c = ground(wm_a=0).copy()
    header(c)
    put(c, text('ALL WELCOME.', '800', 120, tuple(WHITE), 0.02), W / 2, 210, 'h1', anchor='c')
    put(c, text('First time visiting a mosque? You’ll be fine.', '500', 34, tuple(SOFT)), W / 2, 300, 'sub', anchor='c')
    pols = [('1-BMHC-web', 310, -7, 250, 610, 21), ('Dut-kbsW4AIRs6T', 310, 4, 540, 575, 22), ('bhmc-f', 310, 8, 830, 625, 23)]
    for i, (nm, w, deg, x, y, sd) in enumerate(pols):
        pl = rot(polaroid(nm, w, sd), deg)
        sh, p = CT.shadow_of(pl, blur=20, op=0.6)
        put(c, sh, x - sh.shape[1] / 2, y - sh.shape[0] / 2 + 18, f'pol{i}')
        put(c, pl, x - pl.shape[1] / 2, y - pl.shape[0] / 2, f'pol{i}')
    t = text('SAVE THIS FOR YOUR VISIT', '800', 34, tuple(INK), 0.06)
    b = rrect(t.shape[1] + 60, t.shape[0] + 30, (t.shape[0] + 30) // 2, LIME)
    paste(b, t, 30, 15)
    put(c, b, W / 2, 950, 'cta', anchor='c')
    lg = logo_w(470)
    put(c, lg, W / 2, 1110, 'logo', anchor='c')
    put(c, text('Whalley Range, Manchester  ·  bmhc.org.uk', '500', 30, tuple(SOFT)), W / 2, 1262, 'addr', anchor='c')
    return c


def finish(c):
    return np.clip(c, 0, 1)


SLIDES = [slide1] + [functools.partial(topic_slide, d) for d in TOPICS] + [slide6]


if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:]] or range(1, 7)
    for i in which:
        Image.fromarray(CT.to8(finish(SLIDES[i - 1]()))).save(f'{OUT}/slide_{i}.jpg', quality=94)
        print('slide', i, flush=True)
    ims = [Image.open(f'{OUT}/slide_{i}.jpg').resize((360, 450), Image.LANCZOS) for i in range(1, 7) if os.path.exists(f'{OUT}/slide_{i}.jpg')]
    st = Image.new('RGB', (370 * len(ims) - 10, 450), (255, 255, 255))
    for k, im in enumerate(ims):
        st.paste(im, (k * 370, 0))
    st.save(f'{OUT}/strip.jpg', quality=90)
