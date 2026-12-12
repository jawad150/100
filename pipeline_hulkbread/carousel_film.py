"""Hulk Marketing carousel "The Best Bread Nobody Ate" - film version, 8 slides 1080x1350 (4:5).
Each slide is a frame from a short documentary: photoreal cinematic still (ElevenLabs Seedream 5 Lite,
workspace_hulkbread/film/sN.png), black cinema bars, chapter label, subtitle-style story text with the
punch line in lime, Hulk logo and page count. Slide 8 is a black end card with the CTA.
-> reel/hulk_marketing/best_bread_film/"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
WS = f'{ROOT}/workspace_hulkbread/film'
OUT = f'{ROOT}/reel/hulk_marketing/best_bread_film'
FONTDIR = f'{ROOT}/workspace_sol/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
W, H, S = 1080, 1350, 2
TOP, BOT = 104, 1206          # photo window between the cinema bars

INK = (16, 18, 21)
BAR = (8, 9, 10)
LIME = (157, 239, 105)
WHITE = (255, 255, 255)
SOFT = (196, 201, 206)
SLATE = (128, 134, 140)

SLIDES = {
    1: dict(chapter='A SHORT STORY', body=None, punch=None),
    2: dict(chapter='CHAPTER 1', body='He made the best bread in town.', punch='Up at 4am. Every single day.'),
    3: dict(chapter='CHAPTER 2', body='But the shop stayed empty.\nNot because the bread was bad.',
            punch='Because nobody knew it was there.'),
    4: dict(chapter='CHAPTER 3', body='His last post was 14 months ago.\n3 likes.', punch='One was his mum.'),
    5: dict(chapter='CHAPTER 4', body='They searched “bakery near me”.\nHe wasn’t on the map.',
            punch='The chain café was.'),
    6: dict(chapter='CHAPTER 5', body='So he got help.\nReal photos. A proper Google profile.',
            punch='Posts people actually saw.'),
    7: dict(chapter='CHAPTER 6', body='Same bread. Same baker.', punch='Now there’s a queue by 9am.'),
}
FOCUS = {}  # per-slide vertical crop centre, tweak after seeing the renders

_fc = {}


def F(w, size):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
    k = (w, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(f'{FONTDIR}/Poppins-{names[w]}.ttf', int(size * S))
    return _fc[k]


def P(*v):
    return [x * S for x in v]


def tw(t, f, track=0):
    return f.getlength(t) / S + track * max(len(t) - 1, 0)


def layer():
    return Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))


def comp(im, lay, blur=0):
    if blur:
        lay = lay.filter(ImageFilter.GaussianBlur(blur * S))
    im.alpha_composite(lay)


def tracked(d, x, y, t, f, fill, track):
    for ch in t:
        d.text(P(x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) / S + track


def wrap(text, f, maxw):
    import itertools
    words = text.split()
    lines, cur = [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if tw(t, f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    n = len(lines)
    if n <= 1:
        return lines
    best, bw = lines, max(tw(l, f) for l in lines)
    for cuts in itertools.combinations(range(1, len(words)), n - 1):
        idx = (0,) + cuts + (len(words),)
        ls = [' '.join(words[idx[i]:idx[i + 1]]) for i in range(n)]
        m = max(tw(l, f) for l in ls)
        if m <= maxw and m < bw:
            best, bw = ls, m
    return best


def grade(arr):
    """Gentle filmic grade: lift blacks a touch, cool shadows, keep warm highlights."""
    a = arr.astype(np.float32) / 255.0
    lum = a.mean(axis=2, keepdims=True)
    shadow = np.clip(1 - lum * 2.2, 0, 1)
    a = a + shadow * np.array([-0.012, 0.004, 0.018])
    a = 0.025 + a * 0.975
    return np.clip(a * 255, 0, 255)


def photo(n):
    src = Image.open(f'{WS}/s{n}.png').convert('RGB')
    ph, hh = TOP, BOT - TOP
    pic = ImageOps.fit(src, (W * S, hh * S), Image.LANCZOS, centering=(0.5, FOCUS.get(n, 0.5)))
    a = grade(np.asarray(pic))
    # bottom gradient for subtitles + soft vignette
    h_, w_ = a.shape[:2]
    yy = np.linspace(0, 1, h_)[:, None]
    xx = np.linspace(-1, 1, w_)[None, :]
    g = np.clip((yy - 0.48) / 0.52, 0, 1) ** 1.6 * 0.82
    if n == 1:
        g = np.maximum(np.clip((yy - 0.62) / 0.38, 0, 1) ** 1.6 * 0.7, np.clip(1 - yy / 0.46, 0, 1) ** 1.2 * 0.86)
    v = np.clip(1 - (xx ** 2 * 0.35 + (yy - 0.5) ** 2 * 0.5), 0.6, 1)
    a = a * (1 - g)[..., None] * v[..., None]
    im = Image.new('RGBA', (W * S, H * S), (*BAR, 255))
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'), (0, ph * S))
    return im


def grain(im, amt=7, seed=0):
    rng = np.random.default_rng(seed)
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    n = rng.normal(0, amt, a.shape[:2]).astype(np.float32)
    a += n[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


def logo(im, x, y, h=30):
    lg = Image.open(LOGO).convert('RGBA')
    sc = h * S / lg.height
    lg = lg.resize((int(lg.width * sc), int(h * S)), Image.LANCZOS)
    im.alpha_composite(lg, (int(x * S), int(y * S)))
    return lg.width / S


def bars(im, d, n, chapter):
    # top bar: chapter label left, film title right
    f = F('sb', 19)
    tracked(d, 64, TOP / 2 - 14, chapter, f, LIME, 3.2)
    f2 = F('med', 17)
    t = 'THE BEST BREAD NOBODY ATE'
    tracked(d, W - 64 - tw(t, f2, 2.4), TOP / 2 - 12, t, f2, SLATE, 2.4)
    # bottom bar: logo left, page count + arrow right
    logo(im, 64, BOT + (H - BOT) / 2 - 15, h=30)
    fp = F('med', 22)
    t = f'{n}/8'
    x = W - 64 - 40 - tw(t, fp)
    y = BOT + (H - BOT) / 2 - 16
    d.text(P(x, y), t, font=fp, fill=SOFT)
    if n < 8:
        ax, ay = W - 64 - 28, y + 17
        d.line(P(ax, ay, ax + 26, ay), fill=LIME, width=int(3 * S))
        d.line(P(ax + 17, ay - 9, ax + 26, ay, ax + 17, ay + 9), fill=LIME, width=int(3 * S), joint='curve')


def subtitle(im, body, punch, bottom):
    fb = F('sb', 44)
    fp = F('xb', 50)
    maxw = 900
    bl = [l for part in body.split('\n') for l in wrap(part, fb, maxw)] if body else []
    pl = [l for part in punch.split('\n') for l in wrap(part, fp, maxw)] if punch else []
    lhb, lhp, gap = 60, 66, 16
    total = len(bl) * lhb + (gap if bl and pl else 0) + len(pl) * lhp
    y = bottom - total
    sh = layer()
    sd = ImageDraw.Draw(sh)
    d = ImageDraw.Draw(im)
    rows = [(ln, fb, WHITE, lhb) for ln in bl] + ([None] if bl and pl else []) + [(ln, fp, LIME, lhp) for ln in pl]
    yy = y
    for r in rows:
        if r is None:
            yy += gap
            continue
        ln, f, col, lh = r
        x = W / 2 - tw(ln, f) / 2
        sd.text(P(x, yy + 2), ln, font=f, fill=(0, 0, 0, 200))
        yy += lh
    comp(im, sh, blur=5)
    d = ImageDraw.Draw(im)
    yy = y
    for r in rows:
        if r is None:
            yy += gap
            continue
        ln, f, col, lh = r
        d.text(P(W / 2 - tw(ln, f) / 2, yy), ln, font=f, fill=col)
        yy += lh


def story(n):
    im = photo(n)
    d = ImageDraw.Draw(im)
    d.rectangle(P(0, 0, W, TOP), fill=BAR)
    d.rectangle(P(0, BOT, W, H), fill=BAR)
    sl = SLIDES[n]
    subtitle(im, sl['body'], sl['punch'], BOT - 52)
    im = grain(im, 6, n)
    d = ImageDraw.Draw(im)
    bars(im, d, n, sl['chapter'])
    return im


def cover():
    im = photo(1)
    d = ImageDraw.Draw(im)
    d.rectangle(P(0, 0, W, TOP), fill=BAR)
    d.rectangle(P(0, BOT, W, H), fill=BAR)
    ft = F('black', 92)
    y = TOP + 74
    sh = layer()
    sd = ImageDraw.Draw(sh)
    lines = [('The Best Bread', WHITE), ('Nobody Ate.', LIME)]
    for i, (ln, col) in enumerate(lines):
        sd.text(P(64 + 2, y + i * 104 + 4), ln, font=ft, fill=(0, 0, 0, 190))
    comp(im, sh, blur=8)
    d = ImageDraw.Draw(im)
    for i, (ln, col) in enumerate(lines):
        d.text(P(64, y + i * 104), ln, font=ft, fill=col)
    d.rectangle(P(66, y + 2 * 104 + 30, 66 + 72, y + 2 * 104 + 36), fill=LIME)
    fs = F('med', 32)
    d.text(P(64, y + 2 * 104 + 58), 'A story about most small businesses.', font=fs, fill=SOFT)
    im = grain(im, 6, 1)
    d = ImageDraw.Draw(im)
    bars(im, d, 1, 'A SHORT STORY IN 8 FRAMES')
    # swipe hint replaces page count on the cover
    return im


def ending():
    im = Image.new('RGBA', (W * S, H * S), (*BAR, 255))
    # cinemascope strip of the happy queue
    sx, sy, sw = 64, TOP + 40, W - 128
    shh = int(sw / 2.39)
    src = Image.open(f'{WS}/s7.png').convert('RGB')
    strip = ImageOps.fit(src, (sw * S, shh * S), Image.LANCZOS, centering=(0.5, FOCUS.get(8, 0.42)))
    strip = Image.fromarray(np.clip(grade(np.asarray(strip)) * 0.92, 0, 255).astype(np.uint8))
    im.paste(strip.convert('RGBA'), (sx * S, sy * S))
    d = ImageDraw.Draw(im)
    fl = F('sb', 17)
    tracked(d, sx, sy + shh + 16, 'CHAPTER 7: THE HAPPY ENDING', fl, SLATE, 2.6)
    y = sy + shh + 112
    fh = F('xb', 62)
    for i, ln in enumerate(['Great products', 'deserve to be found.']):
        d.text(P(64, y + i * 74), ln, font=fh, fill=WHITE)
    y += 2 * 74 + 22
    fh2 = F('xb', 62)
    d.text(P(64, y), 'Let\u2019s write', font=fh2, fill=LIME)
    d.text(P(64, y + 74), 'your happy ending.', font=fh2, fill=LIME)
    y += 2 * 74 + 64
    fc = F('bold', 34)
    label = 'Get your free audit'
    pw, ph = tw(label, fc) + 64 + 48, 86
    d.rounded_rectangle(P(64, y, 64 + pw, y + ph), ph / 2 * S, fill=LIME)
    tx = 64 + 32
    d.text(P(tx, y + ph / 2 - 25), label, font=fc, fill=INK)
    ax, ay = tx + tw(label, fc) + 18, y + ph / 2
    d.line(P(ax, ay, ax + 30, ay), fill=INK, width=int(3.6 * S))
    d.line(P(ax + 19, ay - 11, ax + 30, ay, ax + 19, ay + 11), fill=INK, width=int(3.6 * S), joint='curve')
    fu = F('med', 26)
    d.text(P(64 + pw + 28, y + ph / 2 - 19), 'hulkmarketing.co.uk/audit/', font=fu, fill=SOFT)
    im = grain(im, 4, 8)
    d = ImageDraw.Draw(im)
    d.rectangle(P(0, BOT, W, H), fill=BAR)
    d.line(P(64, BOT, W - 64, BOT), fill=(40, 43, 47), width=int(1 * S))
    bars(im, d, 8, 'THE END')
    return im


def save(im, n):
    os.makedirs(OUT, exist_ok=True)
    small = im.convert('RGB').resize((W, H), Image.LANCZOS)
    small.save(f'{OUT}/slide_{n:02d}.png')
    small.save(f'{OUT}/slide_{n:02d}.jpg', quality=93)
    return small


def overview():
    tw_, th = 360, 450
    g = 24
    ov = Image.new('RGB', (4 * tw_ + 5 * g, 2 * th + 3 * g), (30, 30, 30))
    for i in range(8):
        s_ = Image.open(f'{OUT}/slide_{i + 1:02d}.jpg')
        ov.paste(s_.resize((tw_, th), Image.LANCZOS), (g + (i % 4) * (tw_ + g), g + (i // 4) * (th + g)))
    ov.save(f'{OUT}/overview.jpg', quality=88)


if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:]] or list(range(1, 9))
    for n in which:
        im = cover() if n == 1 else ending() if n == 8 else story(n)
        save(im, n)
        print('slide', n)
    if len(which) == 8:
        overview()
