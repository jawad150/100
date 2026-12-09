"""Organic Fostering static post "Children grow where they're cared for" - 1080x1350.
Hero: ElevenLabs Seedream 5 Lite 3K (workspace_ofchat/img/sapling.png): a child's worn trainer used as a plant pot
with a young sapling growing out of it, under a pendant spotlight on a plum set (ties to "Nurture. Develop. Grow.").
Layout after the user's reference posts: logo top left, hero centre, tracked kicker + big headline + CTA at the bottom.
-> reel/organic_fostering/children_grow/children_grow_post.jpg"""
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
WS = f'{ROOT}/workspace_ofchat'
FON = f'{ROOT}/workspace_sol/fonts'
OUT = f'{ROOT}/reel/organic_fostering/children_grow'
W, H = 1080, 1350
PLUM, MAG, ORANGE, GREEN, PEACH = '#5B174F', '#B7006E', '#FF6411', '#61A80A', '#FFD4BA'
CROP_Y = 150                                                   # top of the 4:5 crop in sapling.png (2304x3072)


def nunito(w, size):
    return ImageFont.truetype(f'{FON}/Nunito-{w}.ttf', int(size))


def tracked(d, xy, s, font, fill, track, anchor_center=True):
    widths = [font.getlength(ch) for ch in s]
    tw = sum(widths) + track * (len(s) - 1)
    x, y = xy
    if anchor_center:
        x -= tw / 2
    for ch, cw in zip(s, widths):
        d.text((x, y), ch, font=font, fill=fill)
        x += cw + track
    return tw


def compose():
    src = Image.open(f'{WS}/img/sapling.png').convert('RGB')
    s = W / src.width
    ch = int(H / s)
    im = src.crop((0, CROP_Y, src.width, CROP_Y + ch)).resize((W, H), Image.LANCZOS)
    c = np.asarray(im, np.float32) / 255
    # darken the reflection floor under the type, keep the hero untouched
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    deep = np.array([0x14, 0x06, 0x12], np.float32) / 255
    k = np.clip((yy - 960) / 260, 0, 1) ** 1.1 * 0.82
    c = c * (1 - k) + deep * k
    kt = np.clip((170 - yy) / 170, 0, 1) * 0.25
    c = c * (1 - kt) + deep * kt
    img = Image.fromarray((np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)).convert('RGBA')

    # logo, white, top left
    lg = Image.open(f'{ROOT}/workspace_three/web/logo.png').convert('RGBA')
    lw = 250
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    white = Image.new('RGBA', lg.size, (255, 255, 255, 255))
    white.putalpha(lg.split()[3])
    img.alpha_composite(white, (46, 40))

    d = ImageDraw.Draw(img)
    # kicker
    fk = nunito(800, 25)
    y = 1000
    tracked(d, (W / 2, y), 'EVERY CHILD NEEDS ROOTS', fk, (255, 212, 186, 235), 7)
    # headline with a soft shadow
    fh = nunito(900, 80)
    l1 = 'Children grow where'
    l2a, l2b = 'they’re ', 'cared for.'
    y1 = y + 42
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    w1 = fh.getlength(l1)
    w2 = fh.getlength(l2a) + fh.getlength(l2b)
    sd.text((W / 2 - w1 / 2, y1 + 4), l1, font=fh, fill=(0, 0, 0, 170))
    sd.text((W / 2 - w2 / 2, y1 + 88 + 4), l2a + l2b, font=fh, fill=(0, 0, 0, 170))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(img)
    d.text((W / 2 - w1 / 2, y1), l1, font=fh, fill='#FFFFFF')
    x2 = W / 2 - w2 / 2
    d.text((x2, y1 + 88), l2a, font=fh, fill='#FFFFFF')
    d.text((x2 + fh.getlength(l2a), y1 + 88), l2b, font=fh, fill=ORANGE)
    # CTA: green pill (echoes the sapling) + no obligation
    fp = nunito(800, 29)
    t = 'Start your enquiry'
    pw, ph = fp.getlength(t) + 60, 56
    f2 = nunito(700, 26)
    t2 = 'It carries no obligation.'
    gap = 22
    total = pw + gap + f2.getlength(t2)
    px, py = W / 2 - total / 2, 1228
    glow = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle([px - 4, py - 4, px + pw + 4, py + ph + 4], radius=ph // 2 + 4, fill=(97, 168, 10, 150))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([px, py, px + pw, py + ph], radius=ph // 2, fill=GREEN)
    d.text((px + pw / 2, py + ph / 2 - 1), t, font=fp, fill='#FFFFFF', anchor='mm')
    d.text((px + pw + gap, py + ph / 2), t2, font=f2, fill='#FFFFFF', anchor='lm')
    # allowance small print
    fs = nunito(600, 15.5)
    sp1 = 'Foster carers receive an allowance of £430.88 a week for each child in their care, to help meet their everyday needs.'
    sp2 = '£22,405.76 a year, based on continuous placements for 52 weeks at the same allowance rate.  organicfostering.co.uk'
    d.text((W / 2, 1306), sp1, font=fs, fill=(255, 255, 255, 190), anchor='mm')
    d.text((W / 2, 1329), sp2, font=fs, fill=(255, 255, 255, 190), anchor='mm')
    return img.convert('RGB')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    compose().save(f'{OUT}/children_grow_post.jpg', quality=95)
    print('wrote', f'{OUT}/children_grow_post.jpg')
