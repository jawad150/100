"""Organic Fostering static post "Can I foster? Bingo." - 1080x1350, drawn in code (no credits).
A bingo card of common fostering myths, every square dabbed with ink in OF colours.
-> reel/organic_fostering/fostering_bingo/fostering_bingo.png + .jpg"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
FON = f'{ROOT}/workspace_sol/fonts'
OUT = f'{ROOT}/reel/organic_fostering/fostering_bingo'
S = 2
W, H = 1080, 1350
PLUM, MAG, ORANGE, GREEN, PEACH, BLUSH = (91, 23, 79), (183, 0, 110), (255, 100, 17), (97, 168, 10), (255, 212, 186), (246, 234, 243)
WHITE = (255, 255, 255)

SQUARES = [
    "I rent", "I'm single", "I'm over 50",
    "I have pets", "I have a spare room", "I work full time",
    "I'm a man", "No kids of my own", "Never done this before",
]
INK = [ORANGE, MAG, GREEN, MAG, None, ORANGE, GREEN, ORANGE, MAG]
rng = np.random.default_rng(7)


def F(w, size):
    return ImageFont.truetype(f'{FON}/Nunito-{w}.ttf', int(size * S))


def wrap_balanced(text, font, maxw):
    words = text.split()
    best = None
    for n in range(1, len(words) + 1):           # fewest lines, then most even
        import itertools
        for cuts in itertools.combinations(range(1, len(words)), n - 1):
            idx = (0,) + cuts + (len(words),)
            lines = [' '.join(words[a:b]) for a, b in zip(idx, idx[1:])]
            ws = [font.getlength(l) for l in lines]
            if max(ws) <= maxw * S:
                score = max(ws) - min(ws)
                if best is None or score < best[0]:
                    best = (score, lines)
        if best:
            return best[1]
    return [text]


def ctext(d, cx, y, lines, font, fill, lh=1.08):
    for ln in lines:
        d.text((cx * S, y * S), ln, font=font, fill=fill, anchor='ma')
        y += font.size / S * lh
    return y


def background():
    yy = np.linspace(0, 1, H * S)[:, None, None]
    img = np.array(BLUSH) * (1 - yy) + np.array([250, 222, 214]) * yy
    img = np.ones((H * S, W * S, 3)) * img
    img += rng.normal(0, 2.2, img.shape[:2])[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
    # big soft confetti dots in the corners
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(lay)
    for (x, y, r, c) in [(-70, 300, 140, PEACH), (1150, 1260, 170, PEACH)]:
        g.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=c + (170,))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2 * S)))
    return im


def logo(im):
    lg = Image.open(f'{ROOT}/workspace_three/web/logo.png').convert('RGBA')
    lw = 200 * S
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, (50 * S, 44 * S))


def shadow(im, box, radius, blur=16, off=10, alpha=70):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    x0, y0, x1, y1 = box
    ImageDraw.Draw(lay).rounded_rectangle([x0 * S, (y0 + off) * S, x1 * S, (y1 + off) * S], radius=radius * S, fill=(60, 10, 50, alpha))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur * S)))


def dab(im, cx, cy, r, color):
    """bingo dabber mark: translucent ink disc with a darker rim and uneven density"""
    size = int(r * 2.4 * S)
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    c = size / 2
    ang = np.arctan2(yy - c, xx - c)
    wob = 1 + 0.018 * np.sin(ang * 3 + rng.uniform(0, 6)) + 0.010 * np.sin(ang * 7 + rng.uniform(0, 6))
    dist = np.hypot(xx - c, yy - c) / (r * S * wob)
    edge = np.clip((1 - dist) * r * S / 2.0, 0, 1)                 # anti-aliased disc
    rim = np.exp(-((dist - 0.93) / 0.06) ** 2) * 0.35
    noise = Image.fromarray((rng.random((size // 6 + 1, size // 6 + 1)) * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC)
    noise = np.array(noise) / 255.0
    a = edge * (0.34 + 0.10 * noise + rim)
    rgba = np.zeros((size, size, 4))
    rgba[..., :3] = color
    rgba[..., 3] = np.clip(a, 0, 1) * 255
    lay = Image.fromarray(rgba.astype(np.uint8), 'RGBA')
    im.alpha_composite(lay, (int(cx * S - c), int(cy * S - c)))


def tick(d, cx, cy, s, color, width=7):
    pts = [(cx - s * 0.5, cy), (cx - s * 0.12, cy + s * 0.38), (cx + s * 0.55, cy - s * 0.42)]
    d.line([(x * S, y * S) for x, y in pts], fill=color, width=int(width * S), joint='curve')
    for x, y in (pts[0], pts[2]):
        rr = width / 2
        d.ellipse([(x - rr) * S, (y - rr) * S, (x + rr) * S, (y + rr) * S], fill=color)


def card(im, x0, y0):
    cw, ch, gap, pad, head = 284, 178, 12, 20, 62
    x1 = x0 + pad * 2 + cw * 3 + gap * 2
    y1 = y0 + head + pad + ch * 3 + gap * 2 + pad
    shadow(im, (x0, y0, x1, y1), 34)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=34 * S, fill=PLUM)
    # header strip: game title + ticket number
    fh = F(900, 30)
    d.text(((x0 + pad + 8) * S, (y0 + 20) * S), 'MYTH BUSTER BINGO', font=fh, fill=PEACH)
    fn = F(700, 22)
    d.text(((x1 - pad - 8) * S, (y0 + 25) * S), 'CARD No. 0001', font=fn, fill=(255, 255, 255, 170), anchor='ra')
    ft = F(800, 33)
    for i, txt in enumerate(SQUARES):
        r, c = divmod(i, 3)
        cx0 = x0 + pad + c * (cw + gap)
        cy0 = y0 + head + pad + r * (ch + gap)
        centre = INK[i] is None
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([cx0 * S, cy0 * S, (cx0 + cw) * S, (cy0 + ch) * S], radius=18 * S,
                            fill=MAG if centre else WHITE)
        mx, my = cx0 + cw / 2, cy0 + ch / 2
        if centre:
            fs = F(900, 34)
            lines = wrap_balanced(txt, fs, cw - 40)
            lh = fs.size / S * 1.06
            yt = my - lh * len(lines) / 2 + 4
            ctext(d, mx, yt, lines, fs, WHITE, 1.06)
            fsm = F(800, 17)
            d.text((mx * S, (cy0 + 16) * S), 'THE ONE MUST-HAVE', font=fsm, fill=PEACH, anchor='ma')
            continue
        dab(im, mx + rng.uniform(-14, 14), my + rng.uniform(-8, 8), 80 + rng.uniform(-3, 4), INK[i])
        d = ImageDraw.Draw(im)
        lines = wrap_balanced(txt, ft, cw - 44)
        lh = ft.size / S * 1.06
        yt = my - lh * len(lines) / 2 + 2
        ctext(d, mx, yt, lines, ft, PLUM, 1.06)
        tick(d, cx0 + cw - 30, cy0 + 28, 26, INK[i], 6)
    return y1


def pill(im, cx, y, label, fill, fg, fs=38, padx=44, h=84):
    d = ImageDraw.Draw(im)
    f = F(900, fs)
    tw = f.getlength(label) / S
    aw = 34
    w = tw + aw + 14 + padx * 2
    x0 = cx - w / 2
    shadow(im, (x0, y, x0 + w, y + h), h // 2, blur=10, off=6, alpha=60)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0 * S, y * S, (x0 + w) * S, (y + h) * S], radius=h // 2 * S, fill=fill)
    d.text(((x0 + padx) * S, (y + h / 2) * S), label, font=f, fill=fg, anchor='lm')
    ax = x0 + padx + tw + 14
    ay = y + h / 2
    d.line([(ax * S, ay * S), ((ax + aw) * S, ay * S)], fill=fg, width=6 * S)
    d.line([((ax + aw - 13) * S, (ay - 13) * S), ((ax + aw) * S, ay * S), ((ax + aw - 13) * S, (ay + 13) * S)], fill=fg, width=6 * S, joint='curve')


def build():
    im = background()
    logo(im)
    d = ImageDraw.Draw(im)
    d.text(((W - 50) * S, 62 * S), 'FOSTERING MYTHS', font=F(800, 20), fill=MAG, anchor='ra')
    y = 132
    d.text((W / 2 * S, y * S), 'Can I foster?', font=F(900, 92), fill=PLUM, anchor='ma')
    d.text((W / 2 * S, (y + 92) * S), 'Bingo.', font=F(900, 118), fill=MAG, anchor='ma')
    d.text((W / 2 * S, (y + 238) * S), 'Dab every square that is true for you.', font=F(700, 30), fill=PLUM, anchor='ma')
    yb = card(im, 70, 432)
    d = ImageDraw.Draw(im)
    f1 = F(900, 50)
    a, b = 'Full house? ', 'You could foster.'
    wa, wb = f1.getlength(a) / S, f1.getlength(b) / S
    x = W / 2 - (wa + wb) / 2
    yy = yb + 30
    d.text((x * S, yy * S), a, font=f1, fill=PLUM)
    d.text(((x + wa) * S, yy * S), b, font=f1, fill=MAG)
    pill(im, W / 2, yy + 84, 'Start your enquiry', ORANGE, WHITE, fs=36, h=80)
    d = ImageDraw.Draw(im)
    d.text((W / 2 * S, (yy + 178) * S), 'It carries no obligation.  organicfostering.co.uk', font=F(700, 23), fill=PLUM, anchor='ma')
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    im = build().convert('RGB').resize((W, H), Image.LANCZOS)
    im.save(f'{OUT}/fostering_bingo.png')
    im.save(f'{OUT}/fostering_bingo.jpg', quality=93)
    print('saved', OUT)


if __name__ == '__main__':
    main()
