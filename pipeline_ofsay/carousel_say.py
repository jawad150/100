"""Organic Fostering carousel "What They Say vs What They Mean" - 1080x1350 (4:5), 8 slides.
Real photos of one foster carer and one boy (the user's Higgsfield images, same two people on every slide).
On each photo: what the child says (bold Nunito) and what it really means (handwritten Caveat), a soft fade so the
words read, the slide count, the white logo and a swipe arrow. Last slide: the CTA with phone and website.
Brand: plum, magenta, orange, peach, Nunito. No exclamation marks, no em dashes. Child never alone or crying.
-> reel/organic_fostering/what_they_say/slide_01.jpg ... + overview.jpg + PDF"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
IMG = f'{ROOT}/workspace_ofsay/img'
OUT = f'{ROOT}/reel/organic_fostering/what_they_say'
NUN = f'{ROOT}/workspace_sol/fonts/Nunito-{{}}.ttf'
HAND = f'{ROOT}/workspace_ofcal/fonts/Caveat.ttf'
LOGO = f'{ROOT}/workspace_three/web/logo.png'
W, H = 1080, 1350
PLUM, MAG, ORANGE, PEACH, CREAM = (91, 23, 79), (183, 0, 110), (255, 100, 17), (255, 212, 186), (252, 246, 240)
TOTAL = 8


def NF(w, s):
    return ImageFont.truetype(NUN.format(w), int(s))


def HF(s, wght=700):
    f = ImageFont.truetype(HAND, int(s))
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if font.getlength(t) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


def photo(name, y0=None, box=None):
    """crop a 3:4 photo to 4:5 (keep the people, which sit low), light finishing grade"""
    im = Image.open(f'{IMG}/{name}').convert('RGB')
    if box:
        im = im.crop(box)
    w, h = im.size
    th = int(w * 5 / 4)
    if th <= h:
        y0 = (h - th) // 2 if y0 is None else y0
        im = im.crop((0, y0, w, y0 + th))
    im = im.resize((W, H), Image.LANCZOS)
    return im


def grade(im, top_light=True, top=0.36, top_k=0.58, bottom=0.82):
    """soft fade at the top so the words read (cream on light photos, plum-black on dark ones) and a plum foot"""
    a = np.asarray(im).astype(np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    f = np.clip(1 - yy / top, 0, 1) ** 1.5
    tint = np.array(CREAM if top_light else (30, 8, 28), np.float32)
    a = a * (1 - top_k * f) + tint * top_k * f
    b = np.clip((yy - bottom) / (1 - bottom), 0, 1) ** 1.4
    a = a * (1 - 0.82 * b) + np.array(PLUM, np.float32) * 0.82 * b
    g = np.random.default_rng(3).normal(0, 2.0, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + g, 0, 255).astype(np.uint8)).convert('RGBA')


def logo_white(w):
    lg = Image.open(LOGO).convert('RGBA')
    lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    out = Image.new('RGBA', lg.size, (255, 255, 255, 255))
    out.putalpha(lg.split()[3])
    return out


def shadow_text(im, xy, text, font, fill, anchor='ls', blur=8, alpha=120, col=(0, 0, 0)):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((xy[0], xy[1] + 3), text, font=font, fill=col + (alpha,), anchor=anchor)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(im).text(xy, text, font=font, fill=fill, anchor=anchor)


def chrome(im, n, swipe=True):
    d = ImageDraw.Draw(im)
    lg = logo_white(190)
    im.alpha_composite(lg, (64, H - 36 - lg.height))
    if swipe:
        d.text((W - 150, H - 66), 'Swipe', font=NF(800, 32), fill=(255, 255, 255), anchor='rm')
        d.line((W - 136, H - 66, W - 80, H - 66), fill=ORANGE, width=6)
        d.line((W - 100, H - 84, W - 80, H - 66, W - 100, H - 48), fill=ORANGE, width=6, joint='curve')


def pill(im, text, x, y, fill=MAG, tcol=(255, 255, 255)):
    d = ImageDraw.Draw(im)
    f = NF(800, 24)
    tw = f.getlength(text)
    d.rounded_rectangle((x, y, x + tw + 48, y + 48), radius=24, fill=fill)
    d.text((x + 24, y + 25), text, font=f, fill=tcol, anchor='lm')


def counter_bubble(im, n):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((W - 140, 78, W - 46, 126), radius=24, fill=(255, 255, 255, 200))
    d.text((W - 93, 103), f'{n}/{TOTAL}', font=NF(800, 24), fill=PLUM, anchor='mm')


def squiggle(im, x0, x1, y, col=ORANGE, w=5):
    d = ImageDraw.Draw(im)
    pts = [(x, y + 5 * math.sin((x - x0) / 18)) for x in np.linspace(x0, x1, 60)]
    d.line(pts, fill=col, width=w, joint='curve')


def quote_slide(n, img, say, mean, light=True, y0=None, box=None, top=0.36, top_k=0.58, qmax=W - 128):
    im = grade(photo(img, y0, box), light, top=top, top_k=top_k)
    d = ImageDraw.Draw(im)
    pill(im, 'WHAT THEY SAY', 64, 78)
    counter_bubble(im, n)
    qcol = PLUM if light else (255, 255, 255)
    q = '“' + say + '”'
    size = 92
    while size > 70 and NF(900, size).getlength(q) > qmax:
        size -= 2
    f = NF(900, size)
    lines = wrap(q, f, qmax)
    if len(lines) == 2:                                   # balance a two-line quote
        words = q.split()
        best = min(range(1, len(words)), key=lambda k: abs(f.getlength(' '.join(words[:k])) - f.getlength(' '.join(words[k:]))))
        lines = [' '.join(words[:best]), ' '.join(words[best:])]
    y = 232
    for ln in lines:
        if light:
            shadow_text(im, (62, y), ln, f, qcol, blur=6, alpha=95, col=(45, 10, 40))
        else:
            shadow_text(im, (62, y), ln, f, qcol)
        y += int(size * 1.08)
    y += 4
    d = ImageDraw.Draw(im)
    lab_col = MAG if light else PEACH
    shadow_text(im, (66, y), 'What they mean:', NF(800, 30), lab_col, blur=6, alpha=95, col=(45, 10, 40))
    d = ImageDraw.Draw(im)
    squiggle(im, 66, 300, y + 16, ORANGE, 4)
    hf = HF(70, 700)
    y += 92
    mcol = MAG if light else PEACH
    for ln in wrap(mean, hf, W - 140):
        if light:
            shadow_text(im, (66, y), ln, hf, mcol, blur=6, alpha=95, col=(45, 10, 40))
        else:
            shadow_text(im, (66, y), ln, hf, mcol, blur=12, alpha=230, col=(20, 4, 18))
        y += 76
    chrome(im, n)
    return im


def s1():
    src = Image.open(f'{IMG}/s1_screenshot.jpg').convert('RGB').crop((42, 250, 858, 1170))   # photo area above the app buttons
    w, h = src.size
    big = src.resize((W, int(h * W / w)), Image.LANCZOS)
    canvas = Image.new('RGB', (W, H), PLUM)
    canvas.paste(big, (0, 0))
    a = np.asarray(canvas).astype(np.float32)
    a = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.UnsharpMask(2, 60, 2))).astype(np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    f = np.clip(1 - yy / 0.36, 0, 1) ** 1.5
    a = a * (1 - 0.58 * f) + np.array(CREAM, np.float32) * 0.58 * f
    hb = big.height
    b = np.clip((yy * H - (hb - 260)) / 200, 0, 1)                         # solid plum foot over the cut edge
    a = a * (1 - b) + np.array(PLUM, np.float32) * b
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    pill(im, 'A FOSTERING GUIDE', 64, 78)
    shadow_text(im, (62, 232), 'What they say', NF(900, 92), PLUM, blur=6, alpha=95, col=(45, 10, 40))
    shadow_text(im, (62, 336), 'vs what they mean.', NF(900, 92), MAG, blur=6, alpha=95, col=(45, 10, 40))
    d = ImageDraw.Draw(im)
    squiggle(im, 66, 560, 362, ORANGE, 6)
    shadow_text(im, (66, 420), 'Foster carers learn to', NF(700, 36), (108, 58, 94), blur=6, alpha=95, col=(45, 10, 40))
    shadow_text(im, (66, 466), 'listen differently.', NF(700, 36), (108, 58, 94), blur=6, alpha=95, col=(45, 10, 40))
    d = ImageDraw.Draw(im)
    counter_bubble(im, 1)
    chrome(im, 1)
    return im


def s6():
    im = grade(photo('s7_breakfast.jpg', 40), True, top=0.52, top_k=0.82)
    d = ImageDraw.Draw(im)
    counter_bubble(im, 7)
    pill(im, 'THE GOOD NEWS', 64, 78)
    shadow_text(im, (62, 232), 'You don’t need', NF(900, 86), PLUM, blur=6, alpha=95, col=(45, 10, 40))
    shadow_text(im, (62, 330), 'all the answers.', NF(900, 86), MAG, blur=6, alpha=95, col=(45, 10, 40))
    d = ImageDraw.Draw(im)
    squiggle(im, 66, 520, 356, ORANGE, 5)
    f = NF(700, 34)
    y = 420
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle((44, 382, W - 60, 488), radius=26, fill=CREAM + (215,))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(2)))
    d = ImageDraw.Draw(im)
    for ln in wrap('Just patience, and a team behind you. Our training and 24/7 support help you hear what they really mean.', f, W - 150):
        d.text((66, y), ln, font=f, fill=(96, 52, 84), anchor='ls')
        y += 46
    chrome(im, 7)
    return im


def s7():
    im = photo('s8_walk.jpg', 0)
    a = np.asarray(im).astype(np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    f = np.clip(1 - yy / 0.40, 0, 1) ** 1.3
    a = a * (1 - 0.80 * f) + np.array(CREAM, np.float32) * 0.62 * f
    b = np.clip((yy - 0.62) / 0.16, 0, 1) ** 1.2
    a = a * (1 - 0.92 * b) + np.array(PLUM, np.float32) * 0.92 * b
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    counter_bubble(im, 8)
    shadow_text(im, (62, 200), 'Every child deserves', NF(900, 76), PLUM, blur=6, alpha=95, col=(45, 10, 40))
    shadow_text(im, (62, 290), 'someone who listens.', NF(900, 76), MAG, blur=6, alpha=95, col=(45, 10, 40))
    d = ImageDraw.Draw(im)
    squiggle(im, 66, 560, 314, ORANGE, 5)
    shadow_text(im, (66, 372), 'Could it be you?', HF(62, 700), MAG, blur=10, alpha=230, col=(255, 250, 244))
    shadow_text(im, (66, 372), 'Could it be you?', HF(62, 700), MAG, blur=6, alpha=95, col=(45, 10, 40))
    d = ImageDraw.Draw(im)
    # CTA block on the plum foot
    bw, bh = 470, 96
    bx, by = (W - bw) / 2, 1010
    pillim = np.zeros((bh, bw, 4), np.float32)
    g = np.linspace(0, 1, bw)[None, :, None]
    pillim[..., :3] = np.array(MAG, np.float32) * (1 - g) + np.array(ORANGE, np.float32) * g
    m = Image.new('L', (bw, bh), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, bw, bh), radius=48, fill=255)
    pillim[..., 3] = np.asarray(m)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((bx, by + 10, bx + bw, by + bh + 10), radius=48, fill=(40, 0, 30, 160))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    im.alpha_composite(Image.fromarray(pillim.astype(np.uint8), 'RGBA'), (int(bx), int(by)))
    d = ImageDraw.Draw(im)
    d.text((bx + 48, by + bh / 2 + 1), 'Start your enquiry', font=NF(900, 38), fill=(255, 255, 255), anchor='lm')
    ax, ay = bx + bw - 60, by + bh / 2
    d.line((ax, ay, ax + 26, ay), fill=(255, 255, 255), width=5)
    d.line((ax + 14, ay - 12, ax + 26, ay, ax + 14, ay + 12), fill=(255, 255, 255), width=5, joint='curve')
    d.text((W / 2, by + bh + 40), 'It carries no obligation.', font=NF(700, 28), fill=PEACH, anchor='mm')
    d.text((W / 2, by + bh + 104), '0161 241 1332   ·   organicfostering.co.uk', font=NF(800, 32), fill=(255, 255, 255), anchor='mm')
    lg = logo_white(170)
    im.alpha_composite(lg, (int((W - 170) / 2), H - 30 - lg.height))
    return im


SLIDES = [
    s1,
    lambda: quote_slide(2, 's2.jpg', 'I’m not hungry.', 'I’m not sure I’m allowed to ask.', True, 40, qmax=600),
    lambda: quote_slide(3, 's3_sofa.jpg', 'I don’t care.', 'Please don’t give up on me.', True, 40),
    lambda: quote_slide(4, 's4_bedtime.jpg', 'Can I keep the light on?', 'I’m still getting used to this house.', True, 30, top=0.46, top_k=0.74),
    lambda: quote_slide(5, 's5_homework.jpg', 'Whatever.', 'I’m testing if you’ll stay.', True, 30),
    lambda: quote_slide(6, 's6_christmas.jpg', 'Will I be here at Christmas?', 'I’m starting to like it here.', False, 0, top=0.48, top_k=0.72),
    s6,
    s7,
]


def main():
    os.makedirs(OUT, exist_ok=True)
    files = []
    for i, fn in enumerate(SLIDES, 1):
        im = fn().convert('RGB')
        p = f'{OUT}/slide_{i:02d}.jpg'
        im.save(p, quality=94)
        files.append(p)
        print('slide', i)
    tw, th = 360, 450
    sheet = Image.new('RGB', (4 * tw + 5 * 16, 2 * th + 3 * 16), (30, 10, 28))
    for i, f in enumerate(files):
        r, c = divmod(i, 4)
        sheet.paste(Image.open(f).resize((tw, th), Image.LANCZOS), (16 + c * (tw + 16), 16 + r * (th + 16)))
    sheet.save(f'{OUT}/overview.jpg', quality=90)
    ims = [Image.open(f).convert('RGB') for f in files]
    ims[0].save(f'{OUT}/organic_fostering_what_they_say.pdf', save_all=True, append_images=ims[1:], resolution=150, quality=95)
    print('overview + pdf')


if __name__ == '__main__':
    main()
