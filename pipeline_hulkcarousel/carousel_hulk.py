"""Hulk Marketing "Small business marketing: Do's vs Don'ts" carousel - 7 slides, 1080x1350 (4:5).
Idea from the user's Pinterest reference (pin.it/vclljJw5T: a scrapbook "Do's vs Don'ts" cover on a fabric ground,
tilted photo cards in cream frames, a taped polaroid, a film strip and letter beads spelling VS).
Hulk brand: lime fabric ground, black type (Poppins), the official logo on a black pill, glossy black VS beads with lime
letters (Blender), and every example drawn in code as a little UI mockup for the fictional "Your Bakery".
Photos: Seedream 5 Lite (illustrative) in workspace_hulkcar/img. -> reel/hulk_marketing/dos_donts_carousel/"""
import os, sys, functools, importlib.util
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('rm', os.path.join(ROOT, 'pipeline_hulkmap', 'reel_map.py'))
RM = importlib.util.module_from_spec(_s)
_s.loader.exec_module(RM)
CT = RM.CT
text, paste, put, rrect, lines, wrap, rot, hx = CT.text, CT.paste, CT.put, CT.rrect, CT.lines, CT.wrap, CT.rot, CT.hx
WS = f'{ROOT}/workspace_hulkcar'
BEADS = f'{ROOT}/workspace_collage/assets'
OUT = f'{ROOT}/reel/hulk_marketing/dos_donts_carousel'
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
INK, LIME, GREEN, OFF, CREAM = hx('#101215'), hx('#9DEF69'), hx('#60D417'), hx('#F3F5F0'), hx('#F7F6F1')
WHITE, GREY, MID, RED, AMBER = hx('#FFFFFF'), hx('#8A9096'), hx('#5B6168'), hx('#E5484D'), hx('#F5A524')
FABRIC = hx('#93E35C')
N_SLIDES = 7


# ------------------------------------------------------------------ ground: lime fabric
@functools.lru_cache(maxsize=None)
def ground():
    rng = np.random.default_rng(5)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n1, n2 = rng.normal(0, 1, (H, W)).astype(np.float32), rng.normal(0, 1, (H, W)).astype(np.float32)
    horiz = cv2.GaussianBlur(n1, (0, 0), sigmaX=6, sigmaY=0.6)
    vert = cv2.GaussianBlur(n2, (0, 0), sigmaX=0.6, sigmaY=6)
    horiz, vert = horiz / horiz.std(), vert / vert.std()
    fine = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)
    folds = cv2.GaussianBlur(rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), 9)
    folds = cv2.resize(folds / (folds.std() + 1e-6), (W, H), interpolation=cv2.INTER_CUBIC)
    k = 1 + 0.035 * horiz + 0.035 * vert + 0.02 * fine + 0.035 * folds
    vig = 1 - 0.28 * (((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2)
    return np.clip(FABRIC[None, None] * (k * vig)[..., None], 0, 1)


# ------------------------------------------------------------------ small parts
@functools.lru_cache(maxsize=None)
def emoji(ch, size):
    f = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    a = np.asarray(im, np.float32) / 255
    ys, xs = np.where(a[..., 3] > 0.02)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    a = cv2.resize(a, (size, int(a.shape[0] * size / a.shape[1])), interpolation=cv2.INTER_AREA)
    rgb = np.where(a[..., 3:] > 0, a[..., :3] / np.maximum(a[..., 3:], 1e-4), 0)   # PIL RGBA is straight already
    return np.dstack([np.clip(a[..., :3], 0, 1), a[..., 3]])


def tline(parts, h_size):
    """A line of text sprites / emoji joined left to right, vertically centred."""
    hh = max(p.shape[0] for p in parts)
    w = sum(p.shape[1] for p in parts) + 10 * (len(parts) - 1)
    o = np.zeros((hh, w, 4), np.float32)
    x = 0
    for p in parts:
        paste(o, p, x, (hh - p.shape[0]) / 2)
        x += p.shape[1] + 10
    return o


@functools.lru_cache(maxsize=None)
def photo(name, w, h, r=0, fx=0.5, fy=0.5):
    im = Image.open(f'{WS}/img/{name}.png').convert('RGB')
    iw, ih = im.size
    sc = max(w / iw, h / ih)
    rw, rh = int(iw * sc + 0.5), int(ih * sc + 0.5)
    im = im.resize((rw, rh), Image.LANCZOS)
    x0 = int(np.clip(fx * rw - w / 2, 0, rw - w))
    y0 = int(np.clip(fy * rh - h / 2, 0, rh - h))
    a = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)), np.float32) / 255
    m = rrect(w, h, r, WHITE)[..., 3] if r else np.ones((h, w), np.float32)
    return np.dstack([a, m])


def framed(name, w, h, border=16, r=30, fx=0.5, fy=0.5):
    f = rrect(w, h, r, CREAM)
    paste(f, photo(name, w - 2 * border, h - 2 * border, max(6, r - border), fx, fy), border, border)
    return f


@functools.lru_cache(maxsize=None)
def tape(w=150, h=46, seed=0):
    rng = np.random.default_rng(seed)
    a = np.ones((h, w), np.float32) * 0.74
    for y in range(h):
        a[y, :int(abs(rng.normal(0, 2.2)))] = 0
        d = int(abs(rng.normal(0, 2.2)))
        if d:
            a[y, w - d:] = 0
    tex = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.2) * 0.05
    rgb = np.clip(np.ones((h, w, 3), np.float32) * np.array([0.95, 0.95, 0.92], np.float32) + tex[..., None], 0, 1)
    return np.dstack([rgb, a])


@functools.lru_cache(maxsize=None)
def polaroid(name, w=230, seed=1, fx=0.5, fy=0.5):
    ph = w - 26
    p = np.zeros((w + 46, w, 4), np.float32)
    p[..., :3] = WHITE
    p[..., 3] = 1
    paste(p, photo(name, ph, ph, 0, fx, fy), 13, 13)
    out = np.pad(p, ((40, 40), (40, 40), (0, 0)))
    t1 = rot(tape(120, 40, seed), 0)
    paste(out, t1, (out.shape[1] - t1.shape[1]) / 2, 22)
    return out


@functools.lru_cache(maxsize=None)
def filmstrip(names, fw=150, fh=120):
    n = len(names)
    h = n * (fh + 14) + 50
    s = np.zeros((h, fw + 52, 4), np.float32)
    s[..., :3] = INK
    s[..., 3] = 1
    for y in range(12, h - 10, 20):
        for x in (8, fw + 52 - 19):
            cv2.rectangle(s, (x, y), (x + 10, y + 8), (0.6, 0.6, 0.6, 1), -1)
    for i, nm in enumerate(names):
        paste(s, photo(nm, fw, fh), 26, 25 + i * (fh + 14))
    return s


@functools.lru_cache(maxsize=None)
def bead(letter, size):
    a = CT.load_rgba(f'{BEADS}/bead_hulk_{letter}.png')
    ys, xs = np.where(a[..., 3] > 0.05)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return cv2.resize(a, (size, int(a.shape[0] * size / a.shape[1])), interpolation=cv2.INTER_AREA)


def cput(c, spr, x, y, key=None, shadow=None):
    if shadow:
        bl, op, off = shadow
        sh, p = CT.shadow_of(spr, blur=bl, op=op)
        put(c, sh, x, y + off, key, anchor='c')
    put(c, spr, x, y, key, anchor='c')


def mask_icon(kind, s, col, th=None):
    m = np.zeros((s, s), np.float32)
    th = th or max(3, s // 7)
    if kind == 'tick':
        cv2.polylines(m, [np.array([[s * .16, s * .54], [s * .4, s * .78], [s * .86, s * .24]], np.int32)], False, 1, th, cv2.LINE_AA)
    elif kind == 'x':
        cv2.line(m, (int(s * .2), int(s * .2)), (int(s * .8), int(s * .8)), 1, th, cv2.LINE_AA)
        cv2.line(m, (int(s * .8), int(s * .2)), (int(s * .2), int(s * .8)), 1, th, cv2.LINE_AA)
    elif kind == 'arrow':
        cv2.line(m, (int(s * .12), int(s * .5)), (int(s * .86), int(s * .5)), 1, th, cv2.LINE_AA)
        cv2.line(m, (int(s * .58), int(s * .22)), (int(s * .88), int(s * .5)), 1, th, cv2.LINE_AA)
        cv2.line(m, (int(s * .58), int(s * .78)), (int(s * .88), int(s * .5)), 1, th, cv2.LINE_AA)
    elif kind == 'diag':
        cv2.line(m, (int(s * .2), int(s * .8)), (int(s * .8), int(s * .2)), 1, th, cv2.LINE_AA)
        cv2.line(m, (int(s * .36), int(s * .2)), (int(s * .8), int(s * .2)), 1, th, cv2.LINE_AA)
        cv2.line(m, (int(s * .8), int(s * .2)), (int(s * .8), int(s * .64)), 1, th, cv2.LINE_AA)
    elif kind == 'phone':                                   # a handset glyph
        f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', int(s * 0.9))
        im = Image.new('L', (s * 2, s * 2), 0)
        ImageDraw.Draw(im).text((s // 4, s // 4), '\u260E', font=f, fill=255)
        g = np.asarray(im, np.float32) / 255
        ys, xs = np.where(g > 0.05)
        g = g[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        sc = s * 0.86 / max(g.shape)
        g = cv2.resize(g, (int(g.shape[1] * sc), int(g.shape[0] * sc)), interpolation=cv2.INTER_AREA)
        y0, x0 = (s - g.shape[0]) // 2, (s - g.shape[1]) // 2
        m[y0:y0 + g.shape[0], x0:x0 + g.shape[1]] = g
    elif kind == 'star':
        pts = []
        for i in range(10):
            ang = -np.pi / 2 + i * np.pi / 5
            r = s * (0.48 if i % 2 == 0 else 0.2)
            pts.append([s / 2 + r * np.cos(ang), s / 2 + r * np.sin(ang) + s * 0.03])
        cv2.fillPoly(m, [np.array(pts, np.int32)], 1, cv2.LINE_AA)
    return np.dstack([np.ones((s, s, 3), np.float32) * col, m])


def pill(t, fg, bg, size=26, w='pbo', padx=22, pady=10, track=0.06, icon=None):
    tt = text(t, w, size, tuple(fg), track)
    ic = mask_icon(icon, int(size * 0.95), fg) if icon else None
    iw = ic.shape[1] + 10 if icon else 0
    bw, bh = tt.shape[1] + iw + 2 * padx, tt.shape[0] + 2 * pady
    b = rrect(bw, bh, bh // 2, bg)
    if icon:
        paste(b, ic, padx, (bh - ic.shape[0]) / 2)
    paste(b, tt, padx + iw, pady)
    return b


def chip(kind):
    if kind == 'do':
        return pill('DO', LIME, INK, 32, 'pb', 24, 11, 0.06, 'tick')
    return pill('DON’T', WHITE, RED, 32, 'pb', 24, 11, 0.04, 'x')


@functools.lru_cache(maxsize=None)
def logo_pill(w=330):
    lg = RM.logo(w)
    b = rrect(w + 56, lg.shape[0] + 34, (lg.shape[0] + 34) // 2, INK)
    paste(b, lg, 28, 17)
    return b


def header(c, n):
    put(c, logo_pill(300), 56, 52, 'logo')
    put(c, text(f'{n:02d} / {N_SLIDES:02d}', 'pbo', 28, tuple(INK), 0.08), W - 60, 66, 'count', anchor='r')


# ------------------------------------------------------------------ UI mockups (drawn in code, 400 x 340 panels)
PW, PH = 404, 340


def panel(bg=OFF):
    return rrect(PW, PH, 20, bg)


def block(w, h, col, r=6, a=1.0):
    return rrect(w, h, r, col, a)


def mock_brandkit():
    p = panel(WHITE)
    paste(p, text('BRAND KIT', 'pbo', 20, tuple(MID), 0.14), 24, 18)
    lk = rrect(356, 96, 16, INK)
    paste(lk, text('YOUR', 'pb', 34, tuple(LIME), 0.02), 26, 12)
    paste(lk, text('BAKERY', 'pb', 34, tuple(WHITE), 0.02), 26, 46)
    paste(lk, mask_icon('star', 46, LIME), 290, 25)
    paste(p, lk, 24, 56)
    for i, col in enumerate((INK, LIME, CREAM, GREEN)):
        sw = rrect(74, 74, 37, col)
        ring = rrect(78, 78, 39, hx('#D9DCD4'))
        paste(ring, sw, 2, 2)
        paste(p, ring, 24 + i * 88, 172)
    paste(p, text('Aa', 'pb', 64, tuple(INK)), 26, 254)
    paste(p, text('Poppins', 'pbo', 24, tuple(INK)), 126, 262)
    paste(p, text('one font, everywhere', 'pm', 20, tuple(MID)), 126, 292)
    return p


def mock_messy():
    p = panel(WHITE)
    rows = [('SIGN', 'Your Bakery', '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', hx('#B3261E'), hx('#FCE9E7')),
            ('INSTAGRAM', 'your bakery', '/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf', hx('#2E5BFF'), hx('#E8EEFF')),
            ('VAN', 'YOUR-BAKERY', '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', hx('#7A3EB1'), hx('#F3EAFB'))]
    for i, (lab, s, fp, col, bg) in enumerate(rows):
        y = 22 + i * 104
        b = rrect(356, 90, 14, bg)
        f = ImageFont.truetype(fp, 34)
        im = Image.new('L', (330, 60), 0)
        ImageDraw.Draw(im).text((0, 6), s, font=f, fill=255)
        m = np.asarray(im, np.float32) / 255
        paste(b, np.dstack([np.ones(m.shape + (3,), np.float32) * col, m]), 20, 32)
        paste(b, text(lab, 'pbo', 16, tuple(MID), 0.14), 20, 8)
        rb = rot(b, (-2, 1.5, -1)[i])
        paste(p, rb, PW / 2 - rb.shape[1] / 2, y + 45 - rb.shape[0] / 2)
    return p


def mock_grid():
    p = panel(WHITE)
    paste(p, rrect(44, 44, 22, LIME), 22, 18)
    paste(p, text('yourbakery', 'pbo', 22, tuple(INK)), 78, 18)
    paste(p, text('Posted Mon · Wed · Fri', 'pm', 18, tuple(MID)), 78, 44)
    tiles = [('pastries', .3, .4), ('baker', .5, .3), ('shop_good', .3, .5), ('phone', .5, .5), ('pastries', .7, .6), ('baker', .5, .75)]
    for i, (nm, fx, fy) in enumerate(tiles):
        paste(p, photo(nm, 116, 116, 8, fx, fy), 22 + (i % 3) * 122, 82 + (i // 3) * 122)
    return p


def mock_ghost():
    p = panel(WHITE)
    paste(p, rrect(44, 44, 22, hx('#D7DAD2')), 22, 18)
    paste(p, text('yourbakery', 'pbo', 22, tuple(INK)), 78, 18)
    lp = pill('Last post: 7 months ago', RED, hx('#FDECEC'), 18, 'psb', 14, 6, 0.0)
    paste(p, lp, 78, 46)
    for i, t in enumerate(('Today', 'Today', 'Today')):
        x = 22 + i * 122
        paste(p, photo('pastries', 116, 116, 8, 0.3 + 0.2 * i, 0.5), x, 100)
        paste(p, rrect(116, 116, 8, WHITE, 0.45), x, 100)
        paste(p, text(t, 'pbo', 18, tuple(INK)), x + 8, 222)
    for i in range(3):
        x = 22 + i * 122
        paste(p, rrect(116, 70, 8, hx('#ECEEE8')), x, 252)
        paste(p, text('7 mo', 'pm', 16, tuple(GREY)), x + 10, 276)
    return p


def mini_ad(w=170, h=236):
    a = rrect(w, h, 14, WHITE)
    paste(a, photo('pastries', w - 16, 110, 8, 0.4, 0.4), 8, 8)
    paste(a, text('Sponsored', 'pm', 13, tuple(GREY)), 12, 122)
    paste(a, lines(['Fresh croissants', 'from 7am'], 'pbo', 17, INK, 1.15), 12, 142)
    paste(a, pill('Order now', INK, LIME, 15, 'pbo', 12, 5, 0.0), 12, 196)
    return a


def mock_funnel():
    p = panel(hx('#E9ECE4'))
    paste(p, mini_ad(), 16, 52)
    paste(p, mask_icon('arrow', 44, INK, 5), 184, 146)
    lp = rrect(170, 280, 14, WHITE)
    paste(lp, block(154, 10, hx('#E3E6DE'), 5), 8, 10)
    paste(lp, lines(['Croissants,', 'ready by 7am'], 'pb', 18, INK, 1.12), 12, 34)
    paste(lp, photo('pastries', 146, 80, 8, 0.25, 0.5), 12, 92)
    paste(lp, lines(['Order ahead,', 'skip the queue'], 'pm', 14, MID, 1.25), 12, 180)
    paste(lp, pill('Order now', INK, LIME, 16, 'pbo', 16, 7, 0.0), 12, 228)
    paste(p, lp, 224, 30)
    paste(p, text('1 ad · 1 page · 1 action', 'pbo', 16, tuple(INK)), 18, 18)
    return p


def mock_homepage():
    p = panel(hx('#E9ECE4'))
    paste(p, mini_ad(), 16, 52)
    paste(p, mask_icon('arrow', 44, INK, 5), 184, 146)
    hp = rrect(170, 280, 14, WHITE)
    for i in range(5):
        paste(hp, block(26, 8, MID, 3), 8 + i * 32, 10)
    cols = [hx('#D6E4FF'), hx('#FFE1D6'), hx('#E8E0FF'), hx('#DFF5E1'), hx('#FFF1C9'), hx('#EDEDED')]
    k = 0
    for row in range(4):
        for col in range(2):
            paste(hp, block(73, 48, cols[k % 6], 4), 8 + col * 81, 30 + row * 56)
            paste(hp, block(50, 6, GREY, 2), 14 + col * 81, 40 + row * 56)
            k += 1
    pop = rrect(118, 72, 8, WHITE)
    edge = rrect(122, 76, 10, RED)
    paste(edge, pop, 2, 2)
    paste(edge, text('SIGN UP!', 'pb', 15, tuple(RED)), 14, 14)
    paste(edge, block(90, 8, GREY, 3), 14, 44)
    paste(hp, rot(edge, 6), 26, 150)
    paste(p, hp, 224, 30)
    paste(p, text('Where do I click?', 'pbo', 16, tuple(RED)), 236, 316)
    paste(p, text('Paid click, then homepage', 'pbo', 16, tuple(INK)), 18, 18)
    return p


def phone_frame(w=176, h=300):
    f = rrect(w, h, 30, INK)
    paste(f, rrect(w - 14, h - 14, 24, WHITE), 7, 7)
    paste(f, rrect(54, 12, 6, INK), (w - 54) / 2, 14)
    return f


def mock_fast():
    p = panel(WHITE)
    ph = phone_frame()
    paste(ph, block(140, 10, LIME, 5), 18, 42)
    paste(ph, lines(['Your Bakery'], 'pb', 18, INK), 18, 62)
    paste(ph, photo('shop_good', 140, 92, 8, 0.3, 0.45), 18, 94)
    paste(ph, pill('Book a table', INK, LIME, 15, 'pbo', 14, 7, 0.0), 18, 198)
    paste(ph, text('2 taps', 'psb', 14, tuple(MID)), 18, 246)
    paste(p, ph, 20, 22)
    paste(p, text('0.8s', 'pb', 62, tuple(GREEN)), 214, 40)
    paste(p, text('page load', 'pm', 18, tuple(MID)), 218, 120)
    g = rrect(166, 96, 14, OFF)
    paste(g, text('Google', 'pbo', 18, tuple(MID)), 14, 10)
    paste(g, pill('#1', INK, LIME, 18, 'pb', 12, 4, 0.0), 14, 46)
    paste(g, text('Your Bakery', 'pbo', 16, tuple(INK)), 62, 52)
    paste(p, g, 214, 160)
    paste(p, text('page one', 'pm', 18, tuple(MID)), 218, 266)
    return p


def mock_slow():
    p = panel(WHITE)
    ph = phone_frame()
    sp = np.zeros((90, 90), np.float32)
    cv2.ellipse(sp, (45, 45), (34, 34), 0, 0, 280, 1, 9, cv2.LINE_AA)
    paste(ph, np.dstack([np.ones((90, 90, 3), np.float32) * hx('#C9CED3'), sp]), 43, 86)
    paste(ph, text('Loading…', 'psb', 18, tuple(GREY)), 46, 196)
    for i in range(3):
        paste(ph, block(140, 10, hx('#EDEEEA'), 5), 18, 236 + i * 18)
    paste(p, ph, 20, 22)
    paste(p, text('6.2s', 'pb', 62, tuple(RED)), 214, 40)
    paste(p, text('page load', 'pm', 18, tuple(MID)), 218, 120)
    paste(p, lines(['53% of mobile', 'visitors leave', 'after 3 seconds'], 'psb', 18, INK, 1.3), 218, 168)
    paste(p, text('Google research', 'pm', 14, tuple(GREY)), 218, 262)
    return p


def stars(n, size=24):
    o = np.zeros((size, 5 * (size + 4), 4), np.float32)
    for i in range(5):
        paste(o, mask_icon('star', size, AMBER if i < n else hx('#D5D8D0')), i * (size + 4), 0)
    return o


def notif(kind, title, sub, ok):
    b = rrect(360, 74, 18, INK if ok else WHITE)
    edge = rrect(364, 78, 20, LIME if ok else RED)
    paste(edge, b, 2, 2)
    ic = rrect(50, 50, 25, LIME if ok else RED)
    paste(ic, mask_icon(kind, 34, INK if ok else WHITE, 4), 8, 8)
    paste(edge, ic, 14, 14)
    paste(edge, text(title, 'pbo', 20, tuple(WHITE if ok else INK)), 76, 10)
    paste(edge, text(sub, 'pm', 16, tuple(hx('#C9CED3') if ok else MID)), 76, 42)
    return edge


def mock_reply():
    p = panel(hx('#E9ECE4'))
    r = rrect(364, 196, 16, WHITE)
    paste(r, stars(5), 18, 16)
    paste(r, text('“Best croissants in town.”', 'psb', 18, tuple(INK)), 18, 50)
    rb = rrect(330, 92, 12, hx('#F0F9E8'))
    paste(rb, text('Reply from the owner', 'pbo', 15, tuple(GREEN)), 14, 10)
    paste(rb, lines(['Thank you, Sam. See you', 'Saturday, the coffee is on us.'], 'pm', 15, INK, 1.3), 14, 36)
    paste(r, rb, 17, 88)
    paste(p, r, 20, 18)
    paste(p, notif('phone', 'Call answered 19:12', 'AI voice agent · booked', True), 18, 236)
    return p


def mock_ignored():
    p = panel(hx('#E9ECE4'))
    r = rrect(364, 196, 16, WHITE)
    paste(r, stars(1), 18, 16)
    paste(r, lines(['“Rang twice, nobody', 'picked up. Gave up.”'], 'psb', 18, INK, 1.3), 18, 50)
    paste(r, pill('No reply', RED, hx('#FDECEC'), 16, 'pbo', 14, 6, 0.04), 18, 128)
    paste(r, text('3 weeks ago', 'pm', 15, tuple(GREY)), 150, 134)
    paste(p, r, 20, 18)
    paste(p, notif('phone', 'Missed call 19:04', 'New customer · no answer', False), 18, 236)
    return p


# ------------------------------------------------------------------ cards + slides
def card(kind, mock, body, w=948, h=372):
    f = rrect(w, h, 30, CREAM)
    m = mock()
    paste(f, m, 16, (h - m.shape[0]) / 2)
    tx = 16 + PW + 30
    cw = w - tx - 30
    tl = [l for l in wrap(body, 'psb', 33, cw) if l]
    tb = lines(tl, 'psb', 33, INK, 1.28)
    blk = 62 + 20 + tb.shape[0]
    y = (h - blk) / 2
    paste(f, chip(kind), tx, y)
    paste(f, tb, tx + 2, y + 62 + 20)
    return f


TOPICS = [
    dict(n=2, k='01', title='BRANDING',
         do='One logo, one set of colours, one font. Everywhere.', do_mock=mock_brandkit,
         dont='A logo that looks different on your sign, your Instagram and your van.', dont_mock=mock_messy,
         pol=('shop_good', 0.3, 0.45)),
    dict(n=3, k='02', title='SOCIAL MEDIA',
         do='A simple weekly posting rhythm you can actually keep.', do_mock=mock_grid,
         dont='Disappear for seven months, then post three times in one day.', dont_mock=mock_ghost,
         pol=('phone', 0.5, 0.45)),
    dict(n=4, k='03', title='PAID ADS',
         do='One ad, one landing page, one clear action.', do_mock=mock_funnel,
         dont='Pay for clicks, then send people to your homepage.', dont_mock=mock_homepage,
         pol=('pastries', 0.35, 0.4)),
    dict(n=5, k='04', title='WEBSITE & SEO',
         do='A fast mobile site that shows up on page one and books in two taps.', do_mock=mock_fast,
         dont='Make customers wait six seconds for your site to load.', dont_mock=mock_slow,
         pol=('baker', 0.5, 0.35)),
    dict(n=6, k='05', title='REVIEWS & CALLS',
         do='Reply to every review. Answer every call, even after hours, with an AI voice agent.', do_mock=mock_reply,
         dont='Leave a 1-star review unanswered and a 7pm call ringing out.', dont_mock=mock_ignored,
         pol=('counter', 0.4, 0.6)),
]


def tally():
    """Footer: 'Doing this one? +1' so people keep count of their DON'Ts, as the cover asks."""
    t1 = text('Doing the DON’T?', 'pbo', 28, tuple(INK))
    box = rrect(46, 46, 10, INK)
    paste(box, rrect(38, 38, 7, FABRIC), 4, 4)
    t2 = text('+1 to your count', 'psb', 28, tuple(INK))
    return tline([t1, box, t2], 46)


def topic_slide(d):
    c = ground().copy()
    header(c, d['n'])
    put(c, pill(f"{d['k']} / 05", LIME, INK, 22, 'pbo', 16, 6, 0.1), 60, 150, 'num')
    ts = 92
    while text(d['title'], 'pb', ts, tuple(INK), 0.0).shape[1] > 700:
        ts -= 4
    put(c, text(d['title'], 'pb', ts, tuple(INK), 0.0), 56, 196 + (92 - ts) * 0.5, 'title')
    cput(c, bead('V', 104), 862, 232, 'beadV', (12, 0.5, 12))
    cput(c, bead('S', 104), 968, 268, 'beadS', (12, 0.5, 12))
    A = rot(card('do', d['do_mock'], d['do']), -1.5)
    cput(c, A, W / 2 - 4, 556, 'cardA', (24, 0.42, 20))
    cput(c, rot(tape(160, 46, 11), -6), 640, 372, 'tapeA')
    B = rot(card('dont', d['dont_mock'], d['dont']), 1.5)
    cput(c, B, W / 2 + 4, 960, 'cardB', (24, 0.45, 20))
    cput(c, rot(tape(160, 46, 12), 5), 300, 778, 'tapeB')
    put(c, tally(), 60, 1196, 'tally')
    put(c, text('Swipe', 'pbo', 26, tuple(INK)), W - 110, 1203, 'swipe', anchor='r')
    put(c, mask_icon('arrow', 40, INK, 5), W - 100, 1200, 'swipeA')
    return c


def slide1():
    c = ground().copy()
    put(c, logo_pill(300), W / 2, 72, 'logo', anchor='c')
    put(c, text('SMALL BUSINESS MARKETING', 'pb', 58, tuple(INK), 0.01), W / 2, 176, 'h1', anchor='c')
    cput(c, rot(text('DO’S', 'pb', 150, tuple(INK), 0.0), 5), 232, 372, 'dos')
    dn = rot(text('DON’TS', 'pb', 116, tuple(WHITE), 0.0), -5)
    dsh = dn.copy()
    dsh[..., :3] = INK
    cput(c, dsh, 812, 448 + 7, 'donts')
    cput(c, dn, 806, 448, 'donts')
    L = framed('shop_good', 440, 560, fx=0.35, fy=0.5)
    cput(c, rot(L, -4), 284, 878, 'cardL', (26, 0.45, 22))
    cput(c, rot(polaroid('baker', 196, 1, 0.5, 0.3), -8), 150, 650, 'polL', (18, 0.4, 14))
    R = framed('shop_bad', 460, 590, fx=0.4, fy=0.5)
    fs = filmstrip(('pastries', 'phone', 'counter'), 132, 106)
    paste(R, rot(fs, 0), R.shape[1] - fs.shape[1] - 22, R.shape[0] - fs.shape[0] - 26)
    cput(c, rot(R, 4), 774, 918, 'cardR', (26, 0.5, 22))
    cput(c, rot(tape(170, 48, 21), 8), 790, 632, 'tapeR')
    cput(c, bead('V', 172), 470, 430, 'beadV', (16, 0.5, 18))
    cput(c, bead('S', 172), 572, 548, 'beadS', (16, 0.5, 18))
    sw = tline([text('Swipe and count how many DON’Ts you’re doing', 'psb', 31, tuple(WHITE)), emoji('👀', 36)], 40)
    b = rrect(sw.shape[1] + 56, sw.shape[0] + 34, (sw.shape[0] + 34) // 2, INK)
    paste(b, sw, 28, 17)
    put(c, b, W / 2, 1250, 'cta', anchor='c')
    return c


def slide7():
    c = ground().copy()
    header(c, 7)
    put(c, text('How many', 'pb', 96, tuple(INK), -0.01), W / 2, 230, 'h1', anchor='c')
    put(c, text('DON’Ts did you count?', 'pb', 78, tuple(INK), -0.01), W / 2, 330, 'h2', anchor='c')
    # number tiles 0..5+, like the beads
    xs = np.linspace(150, W - 150, 6)
    for i, (x, s) in enumerate(zip(xs, ('0', '1', '2', '3', '4', '5'))):
        hi = i >= 3                                         # more than two = the ones to fix
        t = rrect(118, 118, 28, INK if hi else CREAM)
        tt = text(s, 'pb', 64, tuple(LIME if hi else INK))
        paste(t, tt, (118 - tt.shape[1]) / 2, (118 - tt.shape[0]) / 2 + 2)
        cput(c, rot(t, (-6, 4, -3, 5, -4, 6)[i]), x, 488 + (8 if i % 2 else -8), f'n{i}', (12, 0.4, 10))
    put(c, text('More than two? Let’s fix that.', 'pbo', 34, tuple(INK)), W / 2, 600, 'fix', anchor='c')
    cm = tline([text('Comment your number', 'psb', 38, tuple(INK)), emoji('👇', 40)], 44)
    put(c, cm, W / 2, 676, 'cm', anchor='c')
    # polaroids
    cput(c, rot(polaroid('baker', 200, 31, 0.5, 0.3), -7), 230, 1050, 'pol0', (18, 0.4, 16))
    cput(c, rot(polaroid('shop_good', 200, 32, 0.3, 0.45), 6), 850, 1050, 'pol1', (18, 0.4, 16))
    cput(c, rot(polaroid('pastries', 200, 33, 0.4, 0.45), 2), 540, 1070, 'pol2', (18, 0.4, 16))
    # button
    bt = text('Get my free audit', 'pb', 46, tuple(INK), -0.005)
    bw = bt.shape[1] + 170
    bb = rrect(bw, 112, 56, LIME)
    paste(bb, bt, 52, 56 - bt.shape[0] / 2)
    paste(bb, mask_icon('diag', 46, INK, 6), bw - 86, 33)
    edge = rrect(bw + 12, 124, 62, INK)
    paste(edge, bb, 6, 6)
    cput(c, edge, W / 2, 800, 'btn', (20, 0.45, 16))
    put(c, text('hulkmarketing.co.uk', 'pbo', 34, tuple(INK)), W / 2, 900, 'url', anchor='c')
    sv = rrect(860, 100, 50, INK)
    st = text('Save this and check your business tonight.', 'psb', 30, tuple(WHITE))
    paste(sv, st, (860 - st.shape[1]) / 2, (100 - st.shape[0]) / 2)
    put(c, sv, W / 2, 1262, 'save', anchor='c')
    return c


SLIDES = [slide1] + [functools.partial(topic_slide, d) for d in TOPICS] + [slide7]


if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:]] or range(1, N_SLIDES + 1)
    for i in which:
        Image.fromarray(CT.to8(np.clip(SLIDES[i - 1](), 0, 1))).save(f'{OUT}/slide_{i}.jpg', quality=94)
        print('slide', i, flush=True)
    ims = [Image.open(f'{OUT}/slide_{i}.jpg').resize((360, 450), Image.LANCZOS) for i in range(1, N_SLIDES + 1) if os.path.exists(f'{OUT}/slide_{i}.jpg')]
    st = Image.new('RGB', (370 * len(ims) - 10, 450), (255, 255, 255))
    for k, im in enumerate(ims):
        st.paste(im, (k * 370, 0))
    st.save(f'{OUT}/strip.jpg', quality=90)
