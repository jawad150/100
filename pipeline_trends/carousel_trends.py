"""BMHC "2026's biggest wellness trends aren't new" carousel - 6 slides, 1080x1350, after the user's Pinterest reference
(pin.it/71xw9szdQ: magazine cover, cut-out model on a flat ground, oversized light headline + thin italic word,
photo strip running across the model, tracked caps in the corners, thin arrow).
Pillar: Sunnah Daily Habits (lime). Inter only. AI illustrations: workspace_trends/img (ElevenLabs Seedream 5 Pro).
Every element goes through put(..., key) so carousel_trends_anim.py can animate the same layouts.
-> reel/bmhc/sunnah_trends_carousel/slide_1..6.jpg + strip.jpg"""
import os, math, functools, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FON = f'{ROOT}/workspace_sol/fonts'
OTF = '/usr/share/fonts/opentype/inter'
WS = f'{ROOT}/workspace_trends'
OUT = f'{ROOT}/reel/bmhc/sunnah_trends_carousel'
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350


def hx(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


LIME, INK, SLATE, STONE, MIST, WHITE = hx('#69FF00'), hx('#0B0B0B'), hx('#5C5C5C'), hx('#E9E6DF'), hx('#F6F5F1'), hx('#FFFFFF')
BARS = [hx('#E60585'), hx('#2DC892'), hx('#FF4200'), LIME]
FONTS = {'light': f'{OTF}/InterDisplay-Light.otf', 'thin_i': f'{OTF}/InterDisplay-ThinItalic.otf',
         'xl_i': f'{OTF}/InterDisplay-ExtraLightItalic.otf'}


def F(w, s):
    p = FONTS.get(w) or f'{FON}/Inter-{w}.ttf'
    return ImageFont.truetype(p, int(s))


@functools.lru_cache(maxsize=1024)
def text(s, w, size, col, track=0.0):
    f = F(w, size)
    asc, desc = f.getmetrics()
    widths = [f.getlength(ch) for ch in s]
    tw = sum(widths) + track * size * max(0, len(s) - 1)
    pad = int(size * 0.3) + 12
    im = Image.new('L', (int(tw + 2 * pad), asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    x = pad
    for ch, cw in zip(s, widths):
        d.text((x, pad), ch, font=f, fill=255)
        x += cw + track * size
    a = np.asarray(im, np.float32) / 255
    # keep the font's line box (ascender..descender) so baselines line up, trim only the sides
    xs = np.where(a.max(0) > 0.01)[0]
    a = a[pad:pad + asc + desc, max(0, min(xs.min() - 1, pad - 2)):xs.max() + 2]
    return np.dstack([np.ones(a.shape + (3,), np.float32) * np.array(col, np.float32), a])


def paste(c, spr, x, y, a=1.0):
    sh, sw = spr.shape[:2]
    x0, y0 = int(round(x)), int(round(y))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(c.shape[1], x0 + sw), min(c.shape[0], y0 + sh)
    if X1 <= X0 or Y1 <= Y0 or a <= 0:
        return c
    s = spr[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
    al = s[..., 3:4] * a
    reg = c[Y0:Y1, X0:X1]
    if c.shape[2] == 4:
        ad = reg[..., 3:4]
        oa = ad * (1 - al) + al
        reg[..., :3] = (reg[..., :3] * ad * (1 - al) + s[..., :3] * al) / np.maximum(oa, 1e-6)
        reg[..., 3:4] = oa
    else:
        reg[:] = reg * (1 - al) + s[..., :3] * al
    return c


def scale_spr(spr, s):
    if abs(s - 1) < 1e-3:
        return spr
    h, w = spr.shape[:2]
    return cv2.resize(spr, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)


def rot(spr, deg):
    if abs(deg) < 1e-3:
        return spr
    h, w = spr.shape[:2]
    D = int(math.hypot(w, h)) + 4
    M = cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1.0)
    M[0, 2] += D / 2 - w / 2
    M[1, 2] += D / 2 - h / 2
    return cv2.warpAffine(spr, M, (D, D), flags=cv2.INTER_LINEAR)


# ---- animation hook: A(key) -> dict(dx, dy, a, s, r, clip) ; static = identity ----
IDENT = dict(dx=0.0, dy=0.0, a=1.0, s=1.0, r=0.0, clip=1.0)
A = lambda key: IDENT


def put(c, spr, x, y, key=None, anchor='tl'):
    st = {**IDENT, **(A(key) if key else {})}
    sh, sw = spr.shape[:2]
    if anchor == 'c':
        x, y = x - sw / 2, y - sh / 2
    elif anchor == 'r':
        x = x - sw
    elif anchor == 'b':
        x, y = x - sw / 2, y - sh
    if st['clip'] < 1:                                   # wipe-reveal from the left
        spr = spr.copy()
        cut = int(sw * max(0, st['clip']))
        spr[:, cut:, 3] = 0
        spr[:, cut:, :3] = 0
    cx, cy = x + sw / 2, y + sh / 2
    if st['s'] != 1 or st['r'] != 0:
        spr = rot(scale_spr(spr, st['s']), st['r'])
    nh, nw = spr.shape[:2]
    return paste(c, spr, cx - nw / 2 + st['dx'], cy - nh / 2 + st['dy'], st['a'])


def rrect(w, h, r, col, a=1.0):
    m = np.zeros((h, w), np.float32)
    cv2.rectangle(m, (r, 0), (w - r - 1, h - 1), 1, -1)
    cv2.rectangle(m, (0, r), (w - 1, h - r - 1), 1, -1)
    for cx, cy in [(r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)]:
        cv2.circle(m, (cx, cy), r, 1, -1, lineType=cv2.LINE_AA)
    return np.dstack([np.ones((h, w, 3), np.float32) * col, m * a])


_SH = {}


def shadow_of(spr, blur=28, op=0.28, grow=6):
    k = (spr.shape, float(spr[..., 3].sum()), blur, op, grow)
    if k in _SH:
        return _SH[k]
    _SH[k] = _shadow_of(spr, blur, op, grow)
    return _SH[k]


def _shadow_of(spr, blur, op, grow):
    h, w = spr.shape[:2]
    p = blur * 2 + grow
    a = np.pad(spr[..., 3], p)
    a = cv2.GaussianBlur(cv2.dilate(a, np.ones((3, 3))), (0, 0), blur) * op
    return np.dstack([np.zeros(a.shape + (3,), np.float32), a]), p


def tag(s, fg=INK, bg=LIME, size=28, padx=20, pady=11, w='800'):
    t = text(s, w, size, tuple(fg), 0.08)
    th, tw = t.shape[:2]
    b = rrect(tw + 2 * padx, th + 2 * pady - 10, (th + 2 * pady - 10) // 2, bg)
    paste(b, t, padx, pady - 5)
    return b


def lines(strs, w, size, col, lh=1.3, track=0.0, align='l'):
    sp = [text(s, w, size, tuple(col), track) for s in strs]
    step = int(size * lh)
    Wd = max(s.shape[1] for s in sp)
    out = np.zeros((step * (len(sp) - 1) + sp[-1].shape[0], Wd, 4), np.float32)
    for i, s in enumerate(sp):
        x = 0 if align == 'l' else Wd - s.shape[1]
        paste(out, s, x, i * step)
    return out


def wrap(s, w, size, maxw):
    f = F(w, size)
    out, cur = [], ''
    for word in s.split(' '):
        t = (cur + ' ' + word).strip()
        if f.getlength(t) <= maxw:
            cur = t
        else:
            out.append(cur)
            cur = word
    out.append(cur)
    return out


def arrow(col=INK, L=110):
    h = 60
    m = np.zeros((h, L + 10), np.float32)
    cv2.line(m, (4, h // 2), (L, h // 2), 1, 3, cv2.LINE_AA)
    cv2.line(m, (L, h // 2), (L - 26, h // 2 - 24), 1, 3, cv2.LINE_AA)
    cv2.line(m, (L, h // 2), (L - 26, h // 2 + 24), 1, 3, cv2.LINE_AA)
    return np.dstack([np.ones(m.shape + (3,), np.float32) * col, m])


def bars(w=260, h=12):
    b = np.zeros((h, w, 4), np.float32)
    q = w // 4
    for i, col in enumerate(BARS):
        b[:, i * q:(i + 1) * q if i < 3 else w, :3] = col
    b[..., 3] = 1
    return b


rng = np.random.default_rng(7)
GRAIN = rng.normal(0, 1, (H, W)).astype(np.float32)
GRAIN = (cv2.GaussianBlur(GRAIN, (0, 0), 0.7) * 0.012)[..., None]


@functools.lru_cache(maxsize=None)
def ground(top='#F1EEE8', bot='#E2DDD2', glow=(540, 640, 520)):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (yy / H)[..., None]
    c = hx(top) * (1 - t) + hx(bot) * t
    gx, gy, gr = glow
    g = np.exp(-(((xx - gx) ** 2 + (yy - gy) ** 2) / (2 * gr ** 2)))[..., None]
    return np.clip(c + g * 0.035, 0, 1)


def load_rgba(p):
    return np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255


@functools.lru_cache(maxsize=None)
def hero_scaled(width, flip=False):
    hs = hero()[:, ::-1].copy() if flip else hero()
    return scale_spr(hs, width / hs.shape[1])


@functools.lru_cache(maxsize=None)
def hero():
    a = load_rgba(f'{WS}/img/hero_cut.png')
    al = a[..., 3]
    ys, xs = np.where(al > 0.08)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
    a[..., 3] = np.clip((a[..., 3] - 0.04) / 0.92, 0, 1)
    a[..., :3] *= a[..., 3:4] > 0                       # premultiplied-safe (paste uses straight alpha on rgb)
    return a


FOCUS = {'night': (0.62, 0.62), 'sunrise': (0.40, 0.62), 'meal': (0.53, 0.50), 'habit': (0.40, 0.62)}


@functools.lru_cache(maxsize=None)
def photo(name, w, h, r=0, zoom=1.0):
    im = Image.open(f'{WS}/img/{name}.png').convert('RGB')
    iw, ih = im.size
    sc = max(w / iw, h / ih) * zoom
    rw, rh = int(iw * sc + 0.5), int(ih * sc + 0.5)
    im = im.resize((rw, rh), Image.LANCZOS)
    fx, fy = FOCUS.get(name, (0.5, 0.5))
    x0 = int(np.clip(fx * rw - w / 2, 0, rw - w))
    y0 = int(np.clip(fy * rh - h / 2, 0, rh - h))
    a = np.asarray(im.crop((x0, y0, x0 + w, y0 + h)), np.float32) / 255
    m = rrect(w, h, r, WHITE)[..., 3] if r else np.ones((h, w), np.float32)
    return np.dstack([a, m])


def corner_tag(c, n=None):
    put(c, tag('SUNNAH'), 64, 58, 'tag')
    if n:
        put(c, text(n, '500', 30, tuple(SLATE), 0.12), W - 64, 66, 'count', anchor='r')


# ------------------------------------------------------------------ slide 1: cover
STRIP = [('night', '#01'), ('sunrise', '#02'), ('meal', '#03'), ('habit', '#04')]


def slide1():
    c = ground().copy()
    corner_tag(c)
    put(c, text("2026’S BIGGEST", '500', 36, tuple(INK), 0.06), 66, 168, 'kicker')
    put(c, text('Wellness', 'light', 214, tuple(INK), -0.01), 50, 196, 'h_well')
    put(c, text('Trends', 'thin_i', 178, tuple(INK), -0.01), W - 26, 366, 'h_trends', anchor='r')
    hsp = hero_scaled(650)
    hx0, hy0 = 238, 378
    sh, p = shadow_of(hsp[-140:], blur=26, op=0.22)
    put(c, sh, hx0 - p + 10, hy0 + hsp.shape[0] - 140 - p + 26, 'hero_sh')
    put(c, hsp, hx0, hy0, 'hero')
    put(c, lines(['AREN’T', 'NEW'], '500', 36, INK, 1.25, 0.06, 'r'), W - 64, 640, 'arent', anchor='r')
    # the strip of four photo tiles across her lap
    tw, th, gap, x = 290, 300, 14, -42
    for i, (name, lab) in enumerate(STRIP):
        ph = photo(name, tw, th)
        sh, p = shadow_of(ph, blur=18, op=0.25)
        put(c, sh, x - p, 846 - p + 12, f'tile{i}')
        put(c, ph, x, 846, f'tile{i}')
        lx = max(x, 0) + 14
        put(c, tag(lab, size=28, padx=14, pady=10), lx, 860, f'tlab{i}')
        x += tw + gap
    put(c, lines(['THEY’VE', 'SIMPLY FOUND'], '500', 36, INK, 1.25, 0.06), 66, 1160, 'cap_l')
    put(c, lines(['NEW', 'NAMES'], '500', 36, INK, 1.25, 0.06, 'r'), W - 64, 1160, 'cap_r', anchor='r')
    put(c, bars(), 66, 1290, 'bars')
    put(c, arrow(), W - 64, 1266, 'arrow', anchor='r')
    return c


# ------------------------------------------------------------------ slides 2..5: one trend each
HON = '(ṣallā Allāhu ʿalayhi wa sallam)'
TRENDS = [
    dict(n='01', trend='Digital sunset', name='EARLY NIGHTS', img='night',
         quote=f"“Allah’s Apostle {HON} disliked to sleep before the ʿIshāʾ prayer and to talk after it.”",
         src='Narrated by Abu Barza · Sahih al-Bukhari 568', label='ONE HABIT TONIGHT',
         habit='Phone down after ʿIshāʾ. Sleep early, wake for Fajr.'),
    dict(n='02', trend='The 5am club', name='BLESSED MORNINGS', img='sunrise',
         quote='“O Allah, bless my people in their early mornings.”',
         src='Sunan Abi Dawud 2606 · graded sahih', label='ONE HABIT TOMORROW',
         habit='Do your most important task straight after Fajr.'),
    dict(n='03', trend='Mindful eating', name='A THIRD, A THIRD, A THIRD', img='meal',
         quote='“…one third of food, one third for drink|and one third for air.”',
         src="Jamiʿ at-Tirmidhi 2380 · graded sahih", label='ONE HABIT AT DINNER',
         habit='Leave room. Stop before you feel full.'),
    dict(n='04', trend='Habit streaks', name='SMALL DEEDS, DONE DAILY', img='habit',
         quote='“The most beloved deed to Allah is the most regular and constant even if it were little.”',
         src='Sahih al-Bukhari 6464', label='ONE HABIT THIS MONTH',
         habit='Pick one small deed and keep it for 30 days.'),
]


def trend_slide(d):
    c = ground(glow=(540, 700, 600)).copy()
    corner_tag(c, f"TREND {d['n']} / 04")
    put(c, text('THE TREND', '500', 30, tuple(SLATE), 0.14), 66, 160, 'k1')
    tt = text(d['trend'], 'thin_i', 150, tuple(INK), -0.01)
    put(c, tt, 52, 196, 'trend')
    strike = np.zeros((8, tt.shape[1] + 30, 4), np.float32)
    strike[..., :3] = INK
    strike[..., 3] = 1
    put(c, strike, 40, 196 + int(tt.shape[0] * 0.56), 'strike')
    put(c, text("IT ALREADY HAS A NAME IN THE SUNNAH", '500', 30, tuple(SLATE), 0.1), 66, 392, 'k2')
    nm = text(d['name'], '800', 70 if len(d['name']) < 20 else 62, tuple(INK), 0.02)
    blk = rrect(nm.shape[1] + 44, nm.shape[0] + 14, 14, LIME)
    paste(blk, nm, 22, 7)
    put(c, blk, 52, 438, 'name')
    pw, ph_ = 976, 400
    ph = photo(d['img'], pw, ph_, 26)
    sh, p = shadow_of(ph, blur=22, op=0.22)
    put(c, sh, 52 - p, 556 - p + 14, 'photo')
    put(c, ph, 52, 556, 'photo')
    put(c, tag('#' + d['n'], size=28, padx=14, pady=10), 76, 578, 'plab')
    ql = d['quote'].split('|') if '|' in d['quote'] else wrap(d['quote'], '400', 36, 960)
    q = lines(ql, '400', 36, INK, 1.32)
    put(c, q, 60, 984, 'quote')
    qy = 984 + q.shape[0] + 14
    put(c, text(d['src'], '500', 28, tuple(SLATE)), 60, qy, 'src')
    by = max(qy + 56, 1150)
    hb_h = 1300 - by
    box = rrect(976, hb_h, 22, INK)
    paste(box, text(d['label'], '800', 28, tuple(LIME), 0.1), 30, 20)
    hl = wrap(d['habit'], '700', 34, 910)
    paste(box, lines(hl, '700', 34, WHITE, 1.25), 30, 64)
    put(c, box, 52, by, 'habit')
    return c


# ------------------------------------------------------------------ slide 6: call to action
def slide6():
    c = ground(glow=(760, 900, 520)).copy()
    corner_tag(c)
    put(c, text('Same habits.', 'light', 128, tuple(INK), -0.01), 50, 150, 'cta1')
    put(c, text('Deeper intention.', 'thin_i', 128, tuple(INK), -0.01), 50, 290, 'cta2')
    q = lines(['Which one will you', 'try tonight? Tell us', 'in the comments.'], '700', 40, INK, 1.25)
    put(c, q, 66, 470, 'ask')
    put(c, tag('SAVE THIS', size=30, padx=22, pady=12), 66, 650, 'save')
    hsp = hero_scaled(560, True)
    hx0, hy0 = W - hsp.shape[1] - 30, 470
    sh, p = shadow_of(hsp[-120:], blur=26, op=0.22)
    put(c, sh, hx0 - p + 10, hy0 + hsp.shape[0] - 120 - p + 26, 'hero_sh')
    put(c, hsp, hx0, hy0, 'hero')
    # white info panel with the colour logo
    pw, ph_ = 976, 250
    panel = rrect(pw, ph_, 26, WHITE)
    logo = Image.open(f'{ROOT}/workspace_bmhc_posts/bmhc_logo_transparent.png').convert('RGBA')
    lw = 360
    logo = logo.resize((lw, int(logo.size[1] * lw / logo.size[0])), Image.LANCZOS)
    la = np.asarray(logo, np.float32) / 255
    paste(panel, la, 34, (ph_ - la.shape[0]) // 2)
    inf = lines(['Learn the Sunnah with us', 'Whalley Range, Manchester', 'bmhc.org.uk'], '500', 30, INK, 1.4)
    paste(panel, inf, pw - inf.shape[1] - 40, (ph_ - inf.shape[0]) // 2)
    sh, p = shadow_of(panel, blur=24, op=0.16)
    put(c, sh, 52 - p, 1030 - p + 12, 'panel')
    put(c, panel, 52, 1030, 'panel')
    put(c, bars(976, 12), 52, 1308, 'bars')
    return c


def finish(c):
    return np.clip(c + GRAIN, 0, 1)


SLIDES = [slide1] + [functools.partial(trend_slide, d) for d in TRENDS] + [slide6]


def to8(c):
    return (np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)


if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:]] or range(1, 7)
    for i in which:
        im = to8(finish(SLIDES[i - 1]()))
        Image.fromarray(im).save(f'{OUT}/slide_{i}.jpg', quality=94)
        print('slide', i)
    ims = [Image.open(f'{OUT}/slide_{i}.jpg').resize((360, 450), Image.LANCZOS) for i in range(1, 7) if os.path.exists(f'{OUT}/slide_{i}.jpg')]
    st = Image.new('RGB', (360 * len(ims) + 10 * (len(ims) - 1), 450), (255, 255, 255))
    for k, im in enumerate(ims):
        st.paste(im, (k * 370, 0))
    st.save(f'{OUT}/strip.jpg', quality=90)
