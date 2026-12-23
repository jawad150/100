"""Three quick design samples for the Hulk "Business Nutrition Label" static, for the client to pick from.
A: dark graphic, the label drawn in lime and white on ink. B: split layout, ink column with the headline and a
straight white label on lime. C: minimal off-white, a black label with lime highlighter strokes over the key values.
-> reel/hulk_marketing/business_nutrition_label/samples/sample_A/B/C.jpg + samples_overview.jpg"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = f'{ROOT}/reel/hulk_marketing/business_nutrition_label/samples'
FD = f'{ROOT}/workspace_sol/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
W, H = 1080, 1350
INK, LIME, WHITE, OFF = (16, 18, 21), (157, 239, 105), (255, 255, 255), (246, 245, 240)
ROWS = [('Google Business Profile', '100%'), ('Fresh 5-star reviews', 'Weekly'), ('Website speed', 'Under 2s'),
        ('Local SEO', 'Daily dose'), ('Wasted ad spend', '0g')]


def PF(w, s):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium'}
    return ImageFont.truetype(f'{FD}/Poppins-{names[w]}.ttf', int(s))


def logo(w, dark_badge=False):
    lg = Image.open(LOGO).convert('RGBA')
    lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    if not dark_badge:
        return lg
    b = Image.new('RGBA', (lg.width + 40, lg.height + 28), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle((0, 0, b.width - 1, b.height - 1), radius=12, fill=INK)
    b.alpha_composite(lg, (20, 14))
    return b


def label_h(scale=1.0):
    return 690 * scale


def label(d, x0, y0, w, fg, bg, accent, highlight=None, scale=1.0):
    """draw a nutrition facts panel; returns its bottom y"""
    k = scale
    x1 = x0 + w
    d.rectangle((x0, y0, x1, y0 + label_h(k)), fill=bg, outline=fg, width=int(5 * k))
    m = 26 * k
    a, b = x0 + m, x1 - m
    y = y0 + 18 * k
    d.text((a, y), 'Nutrition Facts', font=PF('black', 72 * k), fill=fg, anchor='lt')
    y += 92 * k
    d.line((a, y, b, y), fill=fg, width=int(2 * k))
    y += 12 * k
    d.text((a, y), 'Serving size', font=PF('black', 28 * k), fill=fg, anchor='lt')
    d.text((b, y), '1 local business', font=PF('black', 28 * k), fill=fg, anchor='rt')
    y += 44 * k
    d.rectangle((a, y, b, y + 16 * k), fill=fg)
    y += 24 * k
    d.text((a, y), 'Amount per day', font=PF('bold', 22 * k), fill=fg, anchor='lt')
    y += 34 * k
    d.rectangle((a, y, b, y + 7 * k), fill=fg)
    y += 7 * k
    for i, (n, v) in enumerate(ROWS):
        y += 12 * k
        fv = PF('black', 32 * k)
        if highlight:
            tw = fv.getlength(v)
            d.rounded_rectangle((b - tw - 10 * k, y - 2 * k, b + 6 * k, y + 42 * k), radius=6 * k, fill=highlight)
        d.text((a, y), n, font=PF('bold', 32 * k), fill=fg, anchor='lt')
        d.text((b, y), v, font=fv, fill=accent, anchor='rt')
        y += 48 * k
        d.line((a, y, b, y), fill=fg, width=int(2 * k))
    d.rectangle((a, y, b, y + 16 * k), fill=fg)
    y += 28 * k
    d.text((a, y), 'Contains: more calls, more bookings,', font=PF('sb', 24 * k), fill=fg, anchor='lt')
    d.text((a, y + 32 * k), 'more customers.', font=PF('sb', 24 * k), fill=fg, anchor='lt')
    return y + 80 * k


def cta(d, x, y, fill, txt_col, centre=False):
    f = PF('black', 36)
    t = 'Get your free audit'
    tw = f.getlength(t)
    bw, bh = int(tw + 130), 86
    if centre:
        x = W / 2 - bw / 2
    d.rounded_rectangle((x, y, x + bw, y + bh), radius=43, fill=fill)
    d.text((x + 46, y + bh / 2), t, font=f, fill=txt_col, anchor='lm')
    ax, ay = x + 46 + tw + 24, y + bh / 2
    d.line((ax, ay, ax + 32, ay), fill=txt_col, width=7)
    d.line((ax + 18, ay - 14, ax + 32, ay, ax + 18, ay + 14), fill=txt_col, width=7, joint='curve')
    return x, bw


def sample_a():
    im = Image.new('RGBA', (W, H), INK)
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((140, 380, 940, 1180), fill=(157, 239, 105, 60))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(im)
    im.alpha_composite(logo(220), (W // 2 - 110, 60))
    f = PF('black', 62)
    d.text((W / 2, 200), 'Is your business getting', font=f, fill=WHITE, anchor='ms')
    tw = f.getlength('its daily boost?')
    d.text((W / 2, 276), 'its daily boost?', font=f, fill=LIME, anchor='ms')
    label(d, 150, 360, 780, LIME, INK, WHITE)
    cta(d, 0, 1130, LIME, INK, centre=True)
    d.text((W / 2, 1300), 'hulkmarketing.co.uk/audit/', font=PF('bold', 28), fill=WHITE, anchor='ms')
    return im


def sample_b():
    im = Image.new('RGBA', (W, H), LIME)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 470, H), fill=INK)
    im.alpha_composite(logo(260), (50, 64))
    f = PF('black', 66)
    y = 300
    for ln, col in (('Is your', WHITE), ('business', WHITE), ('getting', WHITE), ('its daily', LIME), ('boost?', LIME)):
        d.text((50, y), ln, font=f, fill=col, anchor='ls')
        y += 80
    d.text((50, y + 30), 'A healthy business needs', font=PF('sb', 26), fill=(200, 205, 210), anchor='ls')
    d.text((50, y + 66), 'the right daily dose.', font=PF('sb', 26), fill=(200, 205, 210), anchor='ls')
    f2 = PF('black', 30)
    t2 = 'Get your free audit'
    tw2 = f2.getlength(t2)
    d.rounded_rectangle((50, 1140, 50 + tw2 + 110, 1216), radius=38, fill=LIME)
    d.text((86, 1178), t2, font=f2, fill=INK, anchor='lm')
    ax = 86 + tw2 + 20
    d.line((ax, 1178, ax + 28, 1178), fill=INK, width=6)
    d.line((ax + 16, 1166, ax + 28, 1178, ax + 16, 1190), fill=INK, width=6, joint='curve')
    d.text((50, 1290), 'hulkmarketing.co.uk/audit/', font=PF('bold', 24), fill=WHITE, anchor='ls')
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    k = 0.70
    ImageDraw.Draw(sh).rectangle((524, 360, 524 + 520, 360 + label_h(k) + 14), fill=(20, 60, 10, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im)
    label(d, 512, 344, 520, INK, WHITE, INK, scale=k)
    return im


def sample_c():
    im = Image.new('RGBA', (W, H), OFF)
    d = ImageDraw.Draw(im)
    im.alpha_composite(logo(220, True), (60, 54))
    f = PF('black', 62)
    d.text((60, 220), 'Is your business getting', font=f, fill=INK, anchor='ls')
    d.text((60, 296), 'its daily boost?', font=f, fill=INK, anchor='ls')
    tw = f.getlength('its daily boost?')
    hl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(hl).rounded_rectangle((52, 250, 66 + tw, 306), radius=8, fill=(157, 239, 105, 160))
    im.alpha_composite(hl)
    d = ImageDraw.Draw(im)
    d.text((60, 296), 'its daily boost?', font=f, fill=INK, anchor='ls')
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((150, 382, 950, 382 + 690), fill=(0, 0, 0, 50))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(im)
    label(d, 140, 380, 800, INK, WHITE, INK, highlight=LIME)
    cta(d, 60, 1170, INK, LIME)
    d.text((W - 60, 1213), 'hulkmarketing.co.uk/audit/', font=PF('bold', 26), fill=INK, anchor='rm')
    return im


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    ims = [sample_a(), sample_b(), sample_c()]
    for n, im in zip('ABC', ims):
        im.convert('RGB').save(f'{OUT}/sample_{n}.jpg', quality=92)
    sheet = Image.new('RGB', (3 * 540 + 4 * 30, 675 + 140), (34, 36, 40))
    d = ImageDraw.Draw(sheet)
    for i, (n, im) in enumerate(zip('ABC', ims)):
        x = 30 + i * (540 + 30)
        sheet.paste(im.convert('RGB').resize((540, 675), Image.LANCZOS), (x, 100))
        d.text((x + 270, 52), f'Sample {n}', font=PF('black', 44), fill=WHITE, anchor='mm')
    sheet.save(f'{OUT}/samples_overview.jpg', quality=90)
    print('saved')
