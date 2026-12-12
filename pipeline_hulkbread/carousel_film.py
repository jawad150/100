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
    4: dict(chapter='CHAPTER 3', body='His last post was 14 months ago. 3 likes.', punch='One was his mum.'),
    5: dict(chapter='CHAPTER 4', body='They searched “bakery near me”. He wasn’t on the map.',
            punch='The chain café was.'),
    6: dict(chapter='CHAPTER 5', body='So he got help. Real photos. A proper Google profile.',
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
    ph = TOP if n != 1 else 0
    hh = (BOT - TOP) if n != 1 else H
    pic = ImageOps.fit(src, (W * S, hh * S), Image.LANCZOS, centering=(0.5, FOCUS.get(n, 0.5)))
    a = grade(np.asarray(pic))
    # bottom gradient for subtitles + soft vignette
    h_, w_ = a.shape[:2]
    yy = np.linspace(0, 1, h_)[:, None]
    xx = np.linspace(-1, 1, w_)[None, :]
    g = np.clip((yy - 0.48) / 0.52, 0, 1) ** 1.6 * 0.82
    if n == 1:
        g = np.maximum(g, np.clip(1 - yy / 0.30, 0, 1) ** 1.4 * 0.75)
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


def save(im, n):
    os.makedirs(OUT, exist_ok=True)
    small = im.convert('RGB').resize((W, H), Image.LANCZOS)
    small.save(f'{OUT}/slide_{n:02d}.png')
    small.save(f'{OUT}/slide_{n:02d}.jpg', quality=93)
    return small


if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:]] or list(range(1, 9))
    for n in which:
        im = story(n)
        save(im, n)
        print('slide', n)
