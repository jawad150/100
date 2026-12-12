"""Hulk Marketing carousel "The Best Bread Nobody Ate" - a business fairy tale, 8 slides 1080x1350 (4:5).
Storybook look: cream paper pages, a painted illustration plate on each page (ElevenLabs Seedream 5 Lite,
workspace_hulkbread/img/p1..p7.png), story text set in Playfair Display / Lora, page numbers, small Hulk logo.
Slide 8 (ending + CTA) is drawn fully in code.
-> reel/hulk_marketing/best_bread_story/"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
WS = f'{ROOT}/workspace_hulkbread'
OUT = f'{ROOT}/reel/hulk_marketing/best_bread_story'
FD = f'{WS}/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
W, H, S = 1080, 1350, 2

INK = (16, 18, 21)
LIME = (157, 239, 105)
LIME_D = (78, 138, 40)          # readable lime on cream
CREAM = (246, 238, 220)
CREAM_D = (232, 220, 196)
BROWN = (74, 54, 38)
SEPIA = (128, 100, 74)

_fc = {}


def F(face, size, var=None):
    """face: 'play' / 'playi' / 'lora' / 'lorai' / 'pop-<weight>'"""
    k = (face, size, var)
    if k in _fc:
        return _fc[k]
    files = {'play': 'PlayfairDisplay-VF.ttf', 'playi': 'PlayfairDisplay-Italic-VF.ttf',
             'lora': 'Lora-VF.ttf', 'lorai': 'Lora-Italic-VF.ttf'}
    if face.startswith('pop-'):
        f = ImageFont.truetype(f'{ROOT}/workspace_sol/fonts/Poppins-{face[4:]}.ttf', int(size * S))
    else:
        f = ImageFont.truetype(f'{FD}/{files[face]}', int(size * S))
        if var:
            try:
                f.set_variation_by_name(var)
            except Exception:
                pass
    _fc[k] = f
    return f


def P(*v):
    return [x * S for x in v]


def tw(t, f):
    return f.getlength(t) / S


def layer():
    return Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))


def comp(im, lay, blur=0):
    if blur:
        lay = lay.filter(ImageFilter.GaussianBlur(blur * S))
    im.alpha_composite(lay)


# ---------------------------------------------------------------- paper
def paper(seed=1):
    rng = np.random.default_rng(seed)
    w, h = W * S, H * S
    base = np.ones((h, w, 3), np.float32) * np.array(CREAM, np.float32)
    # low-frequency mottling
    n = rng.normal(0, 1, (h // 64 + 2, w // 64 + 2)).astype(np.float32)
    n = np.array(Image.fromarray(n).resize((w, h), Image.BICUBIC))
    base += n[..., None] * np.array([1.0, 0.9, 0.7], np.float32)
    # fibres / grain
    g = rng.normal(0, 1, (h, w)).astype(np.float32)
    base += g[..., None] * 2.4
    # edge darkening (old page)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = np.minimum(xx, w - xx) / w
    dy = np.minimum(yy, h - yy) / h
    e = np.clip(np.minimum(dx, dy) / 0.06, 0, 1) ** 0.7
    warm = np.array([0.95, 0.91, 0.84], np.float32)
    k = (1 - e)[..., None]
    base *= (1 - k) + k * warm
    # book gutter shadow on the left edge
    gut = np.clip(xx / (w * 0.05), 0, 1)[..., None]
    base *= (1 - gut) * np.array([0.84, 0.80, 0.74], np.float32) + gut
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')


def plate(im, src, box, seed=0):
    """Paste illustration into box (x,y,w,h, 1x coords) with a soft painted vignette edge, like ink on paper."""
    x, y, bw, bh = box
    pic = Image.open(src).convert('RGB')
    pic = ImageOps.fit(pic, (bw * S, bh * S), Image.LANCZOS, centering=(0.5, 0.5))
    # warm it slightly and multiply onto the paper so it looks printed
    a = np.asarray(pic).astype(np.float32) / 255.0
    pap = np.asarray(im.crop((x * S, y * S, (x + bw) * S, (y + bh) * S)).convert('RGB')).astype(np.float32) / 255.0
    printed = a * (0.80 + 0.20 * pap / np.array(CREAM, np.float32) * 255.0)
    # ragged painted edge mask
    rng = np.random.default_rng(seed + 7)
    m = Image.new('L', (bw * S, bh * S), 0)
    d = ImageDraw.Draw(m)
    r = 26 * S
    d.rounded_rectangle([10 * S, 10 * S, (bw - 10) * S, (bh - 10) * S], r, fill=255)
    noise = rng.normal(0, 1, (bh // 6 + 2, bw // 6 + 2)).astype(np.float32)
    noise = np.array(Image.fromarray(noise).resize((bw * S, bh * S), Image.BICUBIC))
    mm = np.asarray(m.filter(ImageFilter.GaussianBlur(9 * S))).astype(np.float32) / 255.0
    mm = np.clip((mm - 0.5 + noise * 0.06) * 6 + 0.5, 0, 1)
    out = printed * mm[..., None] + pap * (1 - mm[..., None])
    im.paste(Image.fromarray(np.clip(out * 255, 0, 255).astype(np.uint8)).convert('RGBA'), (x * S, y * S))


def ornament(d, cx, y, w=200, col=SEPIA):
    """Small storybook divider: line - diamond - line."""
    d.line(P(cx - w / 2, y, cx - 14, y), fill=col, width=int(1.6 * S))
    d.line(P(cx + 14, y, cx + w / 2, y), fill=col, width=int(1.6 * S))
    d.polygon(P(cx, y - 7, cx + 7, y, cx, y + 7, cx - 7, y), fill=col)
    for s in (-1, 1):
        d.ellipse(P(cx + s * (w / 2 + 6) - 3, y - 3, cx + s * (w / 2 + 6) + 3, y + 3), fill=col)


def wrap(text, f, maxw):
    # balanced: fewest lines, then the smallest widest line
    words = text.split()
    greedy = _greedy(words, f, maxw)
    n = len(greedy)
    if n <= 1:
        return greedy
    best, bw = greedy, max(tw(l, f) for l in greedy)
    import itertools
    for cuts in itertools.combinations(range(1, len(words)), n - 1):
        idx = (0,) + cuts + (len(words),)
        lines = [' '.join(words[idx[i]:idx[i + 1]]) for i in range(n)]
        m = max(tw(l, f) for l in lines)
        if m <= maxw and m < bw:
            best, bw = lines, m
    return best


def _greedy(words, f, maxw):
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
    return lines


def ctext(d, text, f, cx, y, maxw, col, lh):
    lines = wrap(text, f, maxw)
    for i, ln in enumerate(lines):
        d.text(P(cx - tw(ln, f) / 2, y + i * lh), ln, font=f, fill=col)
    return y + len(lines) * lh


def dropcap_para(d, text, cx, y, maxw, col=BROWN, size=40, lh=56):
    """Body text with a big lime/ink drop cap on the first letter, centred block."""
    f = F('lora', size, 'Medium')
    return ctext(d, text, f, cx, y, maxw, col, lh)


def logo_small(im, x, y, h=34, dark=True):
    lg = Image.open(LOGO).convert('RGBA')
    sc = h * S / lg.height
    lg = lg.resize((int(lg.width * sc), int(h * S)), Image.LANCZOS)
    if dark:
        d = ImageDraw.Draw(im)
        px, py = 12, 8
        d.rounded_rectangle(P(x - px, y - py, x + lg.width / S + px, y + h + py), 8 * S, fill=INK)
    im.alpha_composite(lg, (int(x * S), int(y * S)))
    return lg.width / S


def footer(im, d, n):
    # page number centred bottom, logo bottom-left, swipe hint bottom-right
    f = F('playi', 22, 'Regular')
    t = f'~ {n} ~'
    d.text(P(W / 2 - tw(t, f) / 2, H - 70), t, font=f, fill=SEPIA)


def swipe(d, label='Turn the page'):
    f = F('playi', 22, 'Regular')
    x = W - 74 - tw(label, f) - 40
    y = H - 70
    d.text(P(x, y), label, font=f, fill=SEPIA)
    ax = x + tw(label, f) + 12
    d.line(P(ax, y + 16, ax + 26, y + 16), fill=SEPIA, width=int(2 * S))
    d.line(P(ax + 18, y + 9, ax + 26, y + 16, ax + 18, y + 23), fill=SEPIA, width=int(2 * S), joint='curve')


# ---------------------------------------------------------------- pages
PAGES = {
    2: dict(lead='Once upon a time,',
            body='there was a baker who made the best bread in the whole kingdom.',
            punch=None),
    3: dict(lead=None,
            body='But every morning, the shop stayed empty.',
            punch='Because nobody knew it was there.'),
    4: dict(lead=None,
            body='Once a year, the baker posted on social media.',
            punch='Nobody heard a thing.'),
    5: dict(lead=None,
            body='The villagers searched for “bakery near me”.',
            punch='The baker was nowhere to be found.'),
    6: dict(lead='Then one day, help arrived.',
            body='With better photos, a real website, and a place on the map.',
            punch=None),
    7: dict(lead=None,
            body='Soon the whole kingdom knew about the bread.',
            punch='The queue went round the corner.'),
}
PLATE = (66, 118, 948, 711)       # x, y, w, h (4:3)


def swash(d, x0, x1, y, col=LIME, wdt=6):
    """Hand-drawn style underline under a punch line."""
    pts = []
    n = 40
    for i in range(n + 1):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y + np.sin(t * np.pi * 1.4) * 3.5 - t * 3))
    d.line([(px * S, py * S) for px, py in pts], fill=col, width=int(wdt * S), joint='curve')


def story_page(n):
    im = paper(n)
    d = ImageDraw.Draw(im)
    # running head
    f = F('playi', 21, 'Regular')
    t = 'The Best Bread Nobody Ate'
    d.text(P(W / 2 - tw(t, f) / 2, 58), t, font=f, fill=SEPIA)
    plate(im, f'{WS}/img/p{n}.png', PLATE, seed=n)
    d = ImageDraw.Draw(im)
    pg = PAGES[n]
    cx, maxw = W / 2, 880
    y = PLATE[1] + PLATE[3] + 34
    blocks = []
    if pg['lead']:
        blocks.append(('lead', pg['lead']))
    blocks.append(('body', pg['body']))
    if pg['punch']:
        blocks.append(('punch', pg['punch']))
    fl = F('playi', 50, 'Bold')
    fb = F('lora', 44, 'Regular')
    fp = F('play', 52, 'Bold')
    # measure total height to centre text in the space between plate and footer
    def hgt(kind, txt):
        if kind == 'lead':
            return len(wrap(txt, fl, maxw)) * 64 + 4
        if kind == 'body':
            return len(wrap(txt, fb, maxw)) * 62
        return 24 + len(wrap(txt, fp, maxw)) * 66
    total = sum(hgt(k, t_) for k, t_ in blocks)
    top, bot = y, H - 104
    y = top + (bot - top - total) * 0.34
    for kind, txt in blocks:
        if kind == 'lead':
            y = ctext(d, txt, fl, cx, y, maxw, LIME_D, 64) + 4
        elif kind == 'body':
            y = ctext(d, txt, fb, cx, y, maxw, BROWN, 62)
        else:
            y += 24
            lines = wrap(txt, fp, maxw)
            for i, ln in enumerate(lines):
                lw = tw(ln, fp)
                if i == len(lines) - 1:
                    swash(d, cx - lw / 2 + 6, cx + lw / 2 - 6, y + i * 66 + 70)
                d.text(P(cx - lw / 2, y + i * 66), ln, font=fp, fill=INK)
            y += len(lines) * 66
    footer(im, d, n)
    logo_small(im, 80, H - 74, h=26)
    if n < 8:
        swipe(d)
    return im


def cover():
    pic = Image.open(f'{WS}/img/p1.png').convert('RGB')
    pic = ImageOps.fit(pic, (W * S, H * S), Image.LANCZOS, centering=(0.5, 0.0))
    im = pic.convert('RGBA')
    # darken the sky at the top a touch for the title, and the bottom for the hint
    sh = layer()
    a = np.zeros((H * S, W * S), np.float32)
    yy = np.linspace(0, 1, H * S)[:, None]
    a += np.clip(1 - yy / 0.40, 0, 1) ** 1.2 * 165
    a += np.clip((yy - 0.86) / 0.14, 0, 1) ** 1.5 * 140
    sh = Image.fromarray(np.dstack([np.full_like(a, 10), np.full_like(a, 14), np.full_like(a, 30), a]).astype(np.uint8), 'RGBA')
    im.alpha_composite(sh)
    d = ImageDraw.Draw(im)
    # storybook frame: double thin border
    for inset, wdt, col in ((34, 2.4, (241, 228, 196, 235)), (46, 1.2, (241, 228, 196, 160))):
        d.rounded_rectangle(P(inset, inset, W - inset, H - inset), 18 * S, outline=col, width=int(wdt * S))
    # corner flourishes (small diamonds)
    for (x, y) in ((34, 34), (W - 34, 34), (34, H - 34), (W - 34, H - 34)):
        d.polygon(P(x, y - 9, x + 9, y, x, y + 9, x - 9, y), fill=LIME)
    CRE = (246, 236, 212)
    # kicker
    f = F('pop-SemiBold', 20)
    t = 'A  BUSINESS  FAIRY  TALE'
    d.text(P(W / 2 - tw(t, f) / 2, 118), t, font=f, fill=LIME)
    ornament(d, W / 2, 162, 220, col=(241, 228, 196))
    # title
    ft = F('play', 92, 'Black')
    ys = 190
    for i, ln in enumerate(['The Best Bread', 'Nobody Ate']):
        lw = tw(ln, ft)
        # soft shadow
        sl = layer()
        ImageDraw.Draw(sl).text(P(W / 2 - lw / 2 + 2, ys + i * 104 + 4), ln, font=ft, fill=(0, 0, 0, 170))
        comp(im, sl, blur=6)
        d = ImageDraw.Draw(im)
        d.text(P(W / 2 - lw / 2, ys + i * 104), ln, font=ft, fill=CRE)
    fi = F('playi', 30, 'Regular')
    t = 'a tale for every small business'
    sl = layer()
    ImageDraw.Draw(sl).text(P(W / 2 - tw(t, fi) / 2 + 1, ys + 2 * 104 + 20), t, font=fi, fill=(0, 0, 0, 230))
    comp(im, sl, blur=4)
    d = ImageDraw.Draw(im)
    d.text(P(W / 2 - tw(t, fi) / 2, ys + 2 * 104 + 18), t, font=fi, fill=(236, 226, 200))
    # bottom: logo + swipe hint
    logo_small(im, 74, H - 104, h=34, dark=False)
    f = F('playi', 28, 'Bold')
    label = 'Swipe to read'
    x = W - 80 - tw(label, f) - 44
    y = H - 104
    d.text(P(x, y), label, font=f, fill=CRE)
    ax = x + tw(label, f) + 14
    d.line(P(ax, y + 20, ax + 32, y + 20), fill=LIME, width=int(3 * S))
    d.line(P(ax + 22, y + 11, ax + 32, y + 20, ax + 22, y + 29), fill=LIME, width=int(3 * S), joint='curve')
    return im


def ending():
    im = paper(8)
    d = ImageDraw.Draw(im)
    # round vignette of the happy queue
    r = 190
    cx, cy = W / 2, 336
    pic = Image.open(f'{WS}/img/p7.png').convert('RGB')
    pic = ImageOps.fit(pic, (2 * r * S, 2 * r * S), Image.LANCZOS, centering=(0.5, 0.5))
    m = Image.new('L', (2 * r * S, 2 * r * S), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 2 * r * S - 1, 2 * r * S - 1], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.2 * S))
    im.paste(pic, (int((cx - r) * S), int((cy - r) * S)), m)
    d = ImageDraw.Draw(im)
    d.ellipse(P(cx - r - 12, cy - r - 12, cx + r + 12, cy + r + 12), outline=SEPIA, width=int(2 * S))
    d.ellipse(P(cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20), outline=(*LIME_D, 255), width=int(1.4 * S))
    # headline
    y = cy + r + 62
    fh = F('play', 64, 'Black')
    for i, ln in enumerate(['And they marketed', 'happily ever after.']):
        d.text(P(W / 2 - tw(ln, fh) / 2, y + i * 76), ln, font=fh, fill=INK)
    y += 2 * 76 + 14
    fe = F('playi', 32, 'Regular')
    t = 'The End'
    d.text(P(W / 2 - tw(t, fe) / 2, y), t, font=fe, fill=SEPIA)
    ornament(d, W / 2, y + 60, 240)
    y += 100
    fb = F('lora', 36, 'Regular')
    y = ctext(d, 'Great products deserve to be found.', fb, W / 2, y, 900, BROWN, 50)
    fbb = F('lora', 36, 'Bold')
    y = ctext(d, 'Let’s write your happy ending.', fbb, W / 2, y, 900, INK, 50)
    # CTA pill
    y += 36
    fc = F('pop-Bold', 34)
    label = 'Get your free audit'
    pw = tw(label, fc) + 64 + 44
    ph = 84
    x0 = W / 2 - pw / 2
    sl = layer()
    ImageDraw.Draw(sl).rounded_rectangle(P(x0 + 3, y + 8, x0 + pw + 3, y + ph + 8), ph / 2 * S, fill=(40, 30, 20, 90))
    comp(im, sl, blur=8)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(x0, y, x0 + pw, y + ph), ph / 2 * S, fill=INK)
    tx = x0 + 32
    d.text(P(tx, y + ph / 2 - 25), label, font=fc, fill=LIME)
    ax = tx + tw(label, fc) + 16
    ay = y + ph / 2
    d.line(P(ax, ay, ax + 30, ay), fill=LIME, width=int(3.4 * S))
    d.line(P(ax + 19, ay - 11, ax + 30, ay, ax + 19, ay + 11), fill=LIME, width=int(3.4 * S), joint='curve')
    y += ph + 22
    fu = F('pop-SemiBold', 26)
    t = 'hulkmarketing.co.uk/audit/'
    d.text(P(W / 2 - tw(t, fu) / 2, y), t, font=fu, fill=SEPIA)
    # logo bottom centre
    lw = Image.open(LOGO).size
    h = 36
    logo_small(im, W / 2 - (lw[0] * h / lw[1]) / 2, H - 92, h=h)
    return im


def save(im, n):
    os.makedirs(OUT, exist_ok=True)
    small = im.convert('RGB').resize((W, H), Image.LANCZOS)
    small.save(f'{OUT}/slide_{n:02d}.png')
    small.save(f'{OUT}/slide_{n:02d}.jpg', quality=93)
    return small


def overview(slides):
    tw_, th = 360, 450
    g = 24
    ov = Image.new('RGB', (4 * tw_ + 5 * g, 2 * th + 3 * g), (30, 30, 30))
    for i, s in enumerate(slides):
        ov.paste(s.resize((tw_, th), Image.LANCZOS), (g + (i % 4) * (tw_ + g), g + (i // 4) * (th + g)))
    ov.save(f'{OUT}/overview.jpg', quality=88)


if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:]] or list(range(1, 9))
    out = []
    for n in which:
        im = cover() if n == 1 else ending() if n == 8 else story_page(n)
        out.append(save(im, n))
        print('slide', n)
    if len(which) == 8:
        overview(out)
