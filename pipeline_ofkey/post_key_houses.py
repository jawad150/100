"""Organic Fostering static post "The Spare Key" option B, "Houses for teeth" - 1080x1350, drawn in code.
One big polished brass key on deep plum linen under a warm spotlight. Its teeth are cut as a little row of houses with
tiny windows, and a heart is cut through the bow. A kraft tag on twine: "For you. This is your home too."
Two-tone Nunito headline in white and peach, a hand-drawn "look closer" arrow, plum footer with the gradient CTA.
No exclamation marks, no em dashes. -> reel/organic_fostering/the_spare_key/the_spare_key_houses.jpg"""
import os, sys, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import post_key as K
from post_key import S, W, H, P, NF, HF, shade, bevel_height, mask_from, hang, twine, tag, PLUM, MAGENTA, ORANGE, PEACH, LOGO, OUT
from real import noise, fbm, blend, shadow
import real as R

HOUSES = [(352, 78, 46, 38, True), (440, 66, 66, 32, False), (516, 88, 38, 44, False),
          (614, 68, 58, 30, True), (692, 96, 44, 48, False)]       # x, width, wall height, roof height, chimney


def big_key():
    w, h = 900, 330
    base_y = 172                                                  # top edge of the blade, the houses stand on it

    def dr(d):
        d.ellipse(P(18, 30, 288, 300), fill=255)                  # bow
        d.rounded_rectangle(P(262, 118, 330, 222), radius=14 * S, fill=255)   # collar
        d.rectangle(P(320, base_y, 862, 232), fill=255)           # blade
        d.polygon(P(862, base_y, 896, 214, 862, 232), fill=255)   # tip
        for (x, bw, wh, rh, ch) in HOUSES:
            top = base_y - wh
            d.rectangle(P(x, top, x + bw, base_y + 2), fill=255)
            d.polygon(P(x - 6, top + 1, x + bw / 2, top - rh, x + bw + 6, top + 1), fill=255)
            if ch:
                d.rectangle(P(x + bw * 0.68, top - rh * 0.9, x + bw * 0.68 + 12, top - rh * 0.3), fill=255)
            for k in range(2 if bw > 80 else 1):                  # tiny windows cut through
                wx = x + (bw / 2 - 8 if bw <= 80 else bw * (0.3 + 0.4 * k) - 8)
                d.rectangle(P(wx, top + wh * 0.35, wx + 15, top + wh * 0.35 + 15), fill=0)
        d.ellipse(P(52, 141, 104, 193), fill=0)                   # ring hole
        hx, hy = 176, 168                                         # heart cut through the bow
        pts = [(hx + 46 * math.sin(a) ** 3, hy - 3.2 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) - 6)
               for a in np.linspace(0, 2 * math.pi, 120)]
        d.polygon(P(*sum(pts, ())), fill=0)
    m = mask_from(dr, w, h)
    m = cv2.GaussianBlur(m, (0, 0), 0.6 * S)
    hgt = bevel_height(m, 7 * S) * 1.2
    g = np.zeros_like(m)
    cv2.line(g, (int(340 * S), int(206 * S)), (int(850 * S), int(206 * S)), 1.0, int(5 * S))
    hgt -= cv2.GaussianBlur(g, (0, 0), 1.2 * S) * 0.7
    rgba = shade(m, hgt, (222, 178, 98), 1.0, 90, k=2.4, sd=91).astype(np.float32)
    hh, ww = m.shape
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    streak = np.exp(-(((xx / ww) * 0.55 + (yy / hh) * 0.9 - 0.62) / 0.10) ** 2) * 70 + \
        np.exp(-(((xx / ww) * 0.55 + (yy / hh) * 0.9 - 0.95) / 0.05) ** 2) * 40
    rgba[..., :3] += (streak * (m > 0.5))[..., None] * np.array([1.0, 0.92, 0.75], np.float32)
    return Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), 'RGBA'), (78, 167)


def linen():
    h, w = H * S, W * S
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    weave = noise(h, w, 1 * S, 40 * S, 101) * 0.6 + noise(h, w, 40 * S, 1 * S, 102) * 0.6
    slub = noise(h, w, 2 * S, 120 * S, 103) * 0.5
    img = np.array([86, 26, 74], np.float32) * (1 + 0.10 * weave + 0.06 * slub + 0.10 * fbm(h, w, 200 * S, 104, 3))[..., None]
    pool = np.exp(-(((xx / w - 0.52) / 0.55) ** 2 + ((yy / h - 0.50) / 0.42) ** 2))
    img *= (0.30 + 1.05 * pool)[..., None]
    img += (pool ** 3 * 18)[..., None] * np.array([1.0, 0.7, 0.5], np.float32)
    return Image.fromarray(np.dstack([np.clip(img, 0, 255), np.full((h, w), 255, np.float32)]).astype(np.uint8), 'RGBA')


def headline(im):
    d = ImageDraw.Draw(im)
    rows = [('Some children have', (255, 255, 255), 66, 182), ('never had a key', (255, 255, 255), 66, 260),
            ('to anywhere.', PEACH, 86, 352)]
    for t, c, s, y in rows:
        d.text(P(64, y), t, font=NF(900, s), fill=c, anchor='ls')
    d.line(P(66, 376, 520, 370), fill=ORANGE, width=6 * S)          # hand-drawn underline under the key line
    d.line(P(80, 388, 470, 384), fill=ORANGE, width=3 * S)


def note(im):
    d = ImageDraw.Draw(im)
    d.text(P(880, 446), 'look closer', font=HF(46, 700), fill=PEACH, anchor='mm')
    path = [(890, 474), (880, 512), (846, 540)]
    d.line([(x * S, y * S) for x, y in path], fill=PEACH, width=5 * S, joint='curve')
    (x1, y1), (x2, y2) = path[-2], path[-1]
    a = math.atan2(y2 - y1, x2 - x1)
    for s_ in (-1, 1):
        d.line((x2 * S, y2 * S, (x2 - 22 * math.cos(a + s_ * 0.5)) * S, (y2 - 22 * math.sin(a + s_ * 0.5)) * S), fill=PEACH, width=5 * S)


def footer(im):
    d = ImageDraw.Draw(im)
    y0 = 1088
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rectangle(P(0, y0, W, H), fill=(44, 8, 38, 235))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14 * S)))
    d = ImageDraw.Draw(im)
    d.text(P(W / 2, y0 + 38), 'A key means you belong. You could be the one who hands it over.', font=NF(700, 27), fill=(255, 236, 226), anchor='mm')
    bw, bh = 400, 80
    bx0, by0 = (W - bw) / 2, y0 + 70
    pill = np.zeros((int(bh * S), int(bw * S), 4), np.float32)
    g = np.linspace(0, 1, pill.shape[1])[None, :, None]
    pill[..., :3] = np.array(MAGENTA, np.float32) * (1 - g) + np.array(ORANGE, np.float32) * g
    pill[..., 3] = mask_from(lambda dd: dd.rounded_rectangle(P(0, 0, bw, bh), radius=40 * S, fill=255), bw, bh) * 255
    shadow(im, pill[..., 3] / 255, bx0 * S, by0 * S + 8 * S, 12 * S, 0.45, (0, 0, 0))
    blend(im, pill.astype(np.uint8), bx0 * S, by0 * S)
    d = ImageDraw.Draw(im)
    d.text(P(bx0 + 44, by0 + bh / 2 + 1), 'Start your enquiry', font=NF(800, 32), fill=(255, 255, 255), anchor='lm')
    ax, ay = bx0 + bw - 54, by0 + bh / 2
    d.line(P(ax, ay, ax + 22, ay), fill=(255, 255, 255), width=4 * S)
    d.line(P(ax + 12, ay - 10, ax + 22, ay, ax + 12, ay + 10), fill=(255, 255, 255), width=4 * S, joint='curve')
    d.text(P(W / 2, by0 + bh + 24), 'It carries no obligation.', font=NF(700, 22), fill=(236, 200, 214), anchor='mm')
    d.text(P(W / 2, by0 + bh + 64), '0161 241 1332   ·   organicfostering.co.uk', font=NF(800, 26), fill=(255, 255, 255), anchor='mm')


def white_logo(w):
    lg = Image.open(LOGO).convert('RGBA')
    a = np.asarray(lg).astype(np.float32)
    a[..., :3] = 255
    lg = Image.fromarray(a.astype(np.uint8), 'RGBA')
    return lg.resize((int(w * S), int(lg.height * w / lg.width * S)), Image.LANCZOS)


def main():
    im = linen()
    k, ka = big_key()
    hole_at = (150, 690)
    tg, ta = tag()
    tg = tg.resize((int(tg.width * 0.82), int(tg.height * 0.82)), Image.LANCZOS)
    tag_at = (560, 800)
    hang(im, tg, (ta[0] * 0.82, ta[1] * 0.82), tag_at, -9, 0.25)
    hang(im, k, ka, hole_at, 6, 0.30)
    twine(im, hole_at, tag_at, 0, 70)
    im = R.finish(im, (0.52, 0.5))
    headline(im)
    note(im)
    im.alpha_composite(white_logo(170), (int(62 * S), int(34 * S)))
    footer(im)
    out = im.convert('RGB').resize((W, H), Image.LANCZOS)
    out.save(f'{OUT}/the_spare_key_houses.jpg', quality=94)
    out.save(f'{OUT}/the_spare_key_houses.png')
    print('saved')


if __name__ == '__main__':
    main()
