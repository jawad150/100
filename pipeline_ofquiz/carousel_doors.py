"""Organic Fostering quiz carousel "Which door is yours?" - 7 slides, 1080x1350, drawn in code (no credits).
Each answer is an illustrated front door (A orange, B magenta, C green). The results slide opens the doors.
-> reel/organic_fostering/which_door_quiz/slide_01.jpg ... slide_07.jpg + overview.jpg"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
FON = f'{ROOT}/workspace_sol/fonts'
OUT = f'{ROOT}/reel/organic_fostering/which_door_quiz'
S = 2                                   # supersample
W, H = 1080, 1350
PLUM, MAG, ORANGE, GREEN, PEACH, BLUSH = (91, 23, 79), (183, 0, 110), (255, 100, 17), (97, 168, 10), (255, 212, 186), (246, 234, 243)
DOOR = {'A': ORANGE, 'B': MAG, 'C': GREEN}
FLOOR_Y = 905


def F(w, size):
    return ImageFont.truetype(f'{FON}/Nunito-{w}.ttf', int(size * S))


def mix(c, t, k):
    return tuple(int(a + (b - a) * k) for a, b in zip(c, t))


def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if font.getlength(t) <= maxw * S or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


def ctext(d, y, text, font, fill, maxw=940, lh=1.12, x=W / 2):
    """centred multi-line text, returns bottom y (1x units)"""
    lines = wrap(text, font, maxw)
    if len(lines) > 1:  # balance the lines so no single word is left hanging
        m = maxw
        while m > 300 and len(wrap(text, font, m - 20)) == len(lines):
            m -= 20
        lines = wrap(text, font, m)
    for ln in lines:
        d.text((x * S, y * S), ln, font=font, fill=fill, anchor='ma')
        y += font.size / S * lh
    return y


def background():
    yy = np.linspace(0, 1, H * S)[:, None, None]
    top, bot = np.array([98, 26, 86]), np.array([58, 12, 50])
    wall = top * (1 - yy) + bot * yy
    img = np.ones((H * S, W * S, 3)) * wall
    # soft ceiling light
    xx = np.linspace(-1, 1, W * S)[None, :]
    yv = np.linspace(0, 1, H * S)[:, None]
    glow = np.exp(-((xx / 0.75) ** 2 + ((yv - 0.18) / 0.45) ** 2))[..., None]
    img = img + glow * np.array([60, 22, 48]) * 0.55
    # faint wallpaper stripes
    stripes = ((np.arange(W * S) // (18 * S)) % 2)[None, :, None] * 4.0
    img[: FLOOR_Y * S] += stripes
    # floor
    fy = np.linspace(0, 1, (H - FLOOR_Y) * S)[:, None, None]
    img[FLOOR_Y * S:] = np.array([52, 12, 44]) * (1 - fy) + np.array([30, 6, 26]) * fy
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    d.rectangle([0, (FLOOR_Y - 10) * S, W * S, FLOOR_Y * S], fill=(120, 44, 104))   # skirting
    return im


def logo(im):
    lg = Image.open(f'{ROOT}/workspace_three/web/logo.png').convert('RGBA')
    lw = 210 * S
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    white = Image.new('RGBA', lg.size, (255, 255, 255, 255))
    white.putalpha(lg.split()[3])
    im.alpha_composite(white, (44 * S, 40 * S))


def progress(im, n):
    d = ImageDraw.Draw(im)
    f = F(800, 20)
    x1 = (W - 44) * S
    label = f'QUESTION {n} OF 4'
    tw = f.getlength(label)
    d.text((x1 - tw, 52 * S), label, font=f, fill=PEACH)
    for i in range(4):
        x = x1 - (4 - i) * 34 * S + 8 * S
        fill = PEACH if i < n else (255, 255, 255, 60)
        d.rounded_rectangle([x, 86 * S, x + 26 * S, 92 * S], radius=3 * S, fill=fill)


def glow_layer(im, shape_fn, blur, color, alpha):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    shape_fn(ImageDraw.Draw(lay), color + (alpha,))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur * S)))


def door(im, cx, w, h, color, letter, open_=False, base=FLOOR_Y, plant=None):
    """front door with fanlight arch, frame, step; cx/w/h in 1x units, door bottom on `base`"""
    d = ImageDraw.Draw(im)
    x0, x1 = (cx - w / 2) * S, (cx + w / 2) * S
    yb = (base - 14) * S
    yt = yb - h * S
    r = w / 2 * S
    fr = 16 * S                                       # frame thickness
    frame_c = (246, 236, 240)
    # shadow on wall
    glow_layer(im, lambda g, c: g.rounded_rectangle([x0 - fr + 14 * S, yt - r - fr + 20 * S, x1 + fr + 14 * S, yb + 10 * S], radius=int(r), fill=c), 18, (20, 2, 16), 140)
    if open_:   # warm light spilling onto the floor
        glow_layer(im, lambda g, c: g.polygon([(x0, yb), (x1, yb), (x1 + 0.9 * w * S, (base + 230) * S), (x0 - 0.5 * w * S, (base + 230) * S)], fill=c), 26, (255, 190, 120), 120)
        glow_layer(im, lambda g, c: g.rounded_rectangle([x0 - 30 * S, yt - r - 30 * S, x1 + 30 * S, yb], radius=int(r + 30 * S), fill=c), 40, (255, 170, 90), 90)
    d = ImageDraw.Draw(im)
    # frame (arched)
    d.rectangle([x0 - fr, yt, x1 + fr, yb], fill=frame_c)
    d.pieslice([x0 - fr, yt - r - fr, x1 + fr, yt + r + fr], 180, 360, fill=frame_c)
    # fanlight
    fan_c = (255, 214, 160) if open_ else (255, 196, 140)
    d.pieslice([x0, yt - r + 6 * S, x1, yt + r + 6 * S], 180, 360, fill=fan_c)
    for k in range(1, 6):                              # glazing bars
        a = np.pi + k * np.pi / 6
        d.line([(cx * S, yt), (cx * S + np.cos(a) * r, yt + np.sin(a) * r)], fill=frame_c, width=4 * S)
    d.rectangle([x0, yt - 4 * S, x1, yt + 6 * S], fill=frame_c)
    d.ellipse([cx * S - 22 * S, yt - 22 * S, cx * S + 22 * S, yt + 22 * S], fill=frame_c)
    if open_:
        # doorway full of warm light, leaf swung inwards on the left hinge
        steps = 40
        for i in range(steps):
            t = i / steps
            c = mix((255, 236, 200), (255, 170, 95), t)
            d.rectangle([x0, yt + 6 * S + (yb - yt) * t, x1, yt + 6 * S + (yb - yt) * (t + 1 / steps) + 1], fill=c)
        lw = w * 0.36 * S
        leaf = [(x0, yt + 6 * S), (x0 + lw, yt + 6 * S + 26 * S), (x0 + lw, yb - 18 * S), (x0, yb)]
        d.polygon(leaf, fill=mix(color, (0, 0, 0), 0.25))
        d.line(leaf + [leaf[0]], fill=mix(color, (0, 0, 0), 0.45), width=3 * S)
        for py in (0.18, 0.55):                        # panels in perspective
            top = yt + (yb - yt) * py
            d.polygon([(x0 + lw * 0.2, top + 10 * S), (x0 + lw * 0.8, top + 18 * S), (x0 + lw * 0.8, top + (yb - yt) * 0.3), (x0 + lw * 0.2, top + (yb - yt) * 0.3 + 4 * S)],
                      outline=mix(color, (0, 0, 0), 0.45), width=3 * S)
        d.ellipse([x0 + lw * 0.78 - 8 * S, (yt + yb) / 2 - 8 * S, x0 + lw * 0.78 + 8 * S, (yt + yb) / 2 + 8 * S], fill=(242, 193, 78))
    else:
        d.rectangle([x0, yt + 6 * S, x1, yb], fill=color)
        dark, light = mix(color, (0, 0, 0), 0.28), mix(color, (255, 255, 255), 0.22)
        pw, ph_top, ph_bot = (w - 3 * 22) / 2 * S, (h * 0.40) * S, (h * 0.36) * S
        for row, (py, ph) in enumerate([(yt + 26 * S, ph_top), (yt + 26 * S + ph_top + 26 * S, ph_bot)]):
            for col in range(2):
                px = x0 + 22 * S + col * (pw + 22 * S)
                d.rectangle([px, py, px + pw, py + ph], fill=mix(color, (0, 0, 0), 0.08))
                d.line([(px, py + ph), (px, py), (px + pw, py)], fill=dark, width=4 * S)
                d.line([(px, py + ph), (px + pw, py + ph), (px + pw, py)], fill=light, width=4 * S)
        # letterbox + knob
        my = yt + 26 * S + ph_top + 13 * S
        d.rounded_rectangle([cx * S - 34 * S, my - 7 * S, cx * S + 34 * S, my + 7 * S], radius=4 * S, fill=(242, 193, 78))
        d.ellipse([x1 - 30 * S, my + 40 * S, x1 - 14 * S, my + 56 * S], fill=(242, 193, 78))
    # letter plate on the frame keystone
    f = F(900, 30)
    d.ellipse([cx * S - 30 * S, yt - r - fr - 10 * S, cx * S + 30 * S, yt - r - fr + 50 * S], fill=(255, 255, 255), outline=color, width=5 * S)
    d.text((cx * S, yt - r - fr + 20 * S), letter, font=f, fill=PLUM, anchor='mm')
    # step
    d.rectangle([x0 - fr - 14 * S, yb, x1 + fr + 14 * S, (base + 4) * S], fill=(205, 190, 200))
    d.rectangle([x0 - fr - 14 * S, (base + 4) * S, x1 + fr + 14 * S, (base + 12) * S], fill=(150, 130, 145))
    if plant:   # little potted bay tree beside the door
        px = (cx + plant * (w / 2 + 44)) * S
        d.polygon([(px - 22 * S, yb - 46 * S), (px + 22 * S, yb - 46 * S), (px + 16 * S, yb), (px - 16 * S, yb)], fill=(214, 120, 70))
        d.line([(px, yb - 46 * S), (px, yb - 120 * S)], fill=(110, 70, 40), width=5 * S)
        d.ellipse([px - 38 * S, yb - 196 * S, px + 38 * S, yb - 116 * S], fill=mix(GREEN, (0, 0, 0), 0.2))
        d.ellipse([px - 26 * S, yb - 190 * S, px + 14 * S, yb - 150 * S], fill=mix(GREEN, (255, 255, 255), 0.1))


def answer_card(im, cx, y, w, letter, text, title=None):
    d = ImageDraw.Draw(im)
    col = DOOR[letter]
    ft = F(800, 30 if not title else 26)
    lines = wrap(text, ft, w - 36)
    hdr = 0
    if title:
        fh = F(900, 30)
        tl = wrap(title, fh, w - 30)
        hdr = len(tl) * 34 + 8
    lh = 36 if not title else 32
    h = 44 + hdr + len(lines) * lh + 22
    d.rounded_rectangle([(cx - w / 2) * S, y * S, (cx + w / 2) * S, (y + h) * S], radius=24 * S, fill=BLUSH)
    d.rounded_rectangle([(cx - w / 2) * S, y * S, (cx + w / 2) * S, (y + 10) * S], radius=5 * S, fill=col)
    d.rectangle([(cx - w / 2) * S, (y + 5) * S, (cx + w / 2) * S, (y + 12) * S], fill=BLUSH)
    yy = y + 30
    if title:
        fh = F(900, 30)
        for ln in wrap(title, fh, w - 30):
            d.text((cx * S, yy * S), ln, font=fh, fill=col if letter != 'B' else MAG, anchor='ma'); yy += 34
        yy += 8
    for ln in lines:
        d.text((cx * S, yy * S), ln, font=ft, fill=PLUM, anchor='ma'); yy += lh
    return y + h


def rrect_a(im, box, radius, rgba):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle([v * S for v in box], radius=radius * S, fill=rgba)
    im.alpha_composite(lay)


def arrow(d, x, y, col, size=22):
    """right arrow starting at (x, y) on its centre line, 1x units"""
    d.line([(x * S, y * S), ((x + size) * S, y * S)], fill=col, width=int(3.2 * S))
    d.line([((x + size - 9) * S, (y - 8) * S), ((x + size) * S, y * S), ((x + size - 9) * S, (y + 8) * S)], fill=col, width=int(3.2 * S), joint='curve')


def hint(im, y, text, col=PEACH):
    d = ImageDraw.Draw(im)
    f = F(700, 27)
    tw = f.getlength(text) / S
    x = W / 2 - (tw + 36) / 2
    d.text((x * S, y * S), text, font=f, fill=col)
    arrow(d, x + tw + 12, y + 18, col)


def finish(im, name):
    out = im.convert('RGB').resize((W, H), Image.LANCZOS)
    out.save(f'{OUT}/{name}', quality=95)
    return out


def pill(im, cx, y, text, bg, fg=(255, 255, 255), size=30, padx=34, h=66, arr=False):
    f = F(800, size)
    tw = f.getlength(text) / S + (38 if arr else 0)
    rrect_a(im, [cx - tw / 2 - padx, y, cx + tw / 2 + padx, y + h], h // 2, bg if len(bg) == 4 else bg + (255,))
    d = ImageDraw.Draw(im)
    d.text(((cx - tw / 2) * S, (y + h / 2) * S), text, font=f, fill=fg, anchor='lm')
    if arr:
        arrow(d, cx + tw / 2 - 24, y + h / 2, fg)
    return tw + padx * 2


QUESTIONS = [
    ('How much time can you give?', ['Weekends or a few days now and then', 'A few weeks or months at a time', 'Years, for the long run']),
    ('How do you feel about short notice?', ['I can be ready quickly', 'I like a little time to prepare', "I'd rather plan ahead carefully"]),
    ('Which sounds most like you?', ['Giving families a well-earned break', 'Being a safe place while plans are made', 'Being there for every birthday']),
    ('Your spare room is…', ['Free now and then', 'Ready for whoever needs it', "Ready to become someone's for good"]),
]
COLS = [190, 540, 890]


def slide_cover():
    im = background(); logo(im)
    d = ImageDraw.Draw(im)
    f1 = F(900, 100)
    d.text((W / 2 * S, 135 * S), 'Which door', font=f1, fill=(255, 255, 255), anchor='ma')
    d.text((W / 2 * S, 240 * S), 'is yours?', font=f1, fill=PEACH, anchor='ma')
    ctext(d, 374, 'A 4 question fostering quiz. Pick a door on every slide and remember your letter.', F(700, 30), (255, 255, 255, 225), maxw=760)
    door(im, 540, 240, 290, MAG, '?', open_=True, plant=1)
    door(im, 210, 150, 200, ORANGE, 'A', base=FLOOR_Y)
    door(im, 870, 150, 200, GREEN, 'C', base=FLOOR_Y)
    pill(im, W / 2, 1150, 'Swipe to knock', ORANGE, arr=True)
    return finish(im, 'slide_01.jpg')


def slide_question(n):
    q, answers = QUESTIONS[n - 1]
    im = background(); logo(im); progress(im, n)
    d = ImageDraw.Draw(im)
    ctext(d, 165, q, F(900, 66), (255, 255, 255), maxw=990, lh=1.08)
    for cx, L in zip(COLS, 'ABC'):
        door(im, cx, 214, 372, DOOR[L], L)
    for cx, L, a in zip(COLS, 'ABC', answers):
        answer_card(im, cx, 955, 322, L, a)
    hint(im, 1210, 'Remember your door, then swipe')
    return finish(im, f'slide_0{n + 1}.jpg')


RESULTS = [('A', 'Respite or Emergency', 'Short breaks, or a safe place at short notice'),
           ('B', 'Short-term', 'Caring for a child while plans are made for their future'),
           ('C', 'Long-term', 'A stable home while a child grows up')]


def slide_results():
    im = background(); logo(im)
    d = ImageDraw.Draw(im)
    ctext(d, 150, 'Your door is open.', F(900, 76), (255, 255, 255))
    ctext(d, 248, 'Mostly A, B or C? Here is the fostering that could suit you.', F(700, 28), (255, 255, 255, 220), maxw=800)
    for cx, (L, t, s) in zip(COLS, RESULTS):
        door(im, cx, 200, 340, DOOR[L], L, open_=True)
    for cx, (L, t, s) in zip(COLS, RESULTS):
        answer_card(im, cx, 950, 322, L, s, title=f'Mostly {L}: {t}')
    rrect_a(im, [90, 1196, 990, 1290], 22, (255, 255, 255, 34))
    d = ImageDraw.Draw(im)
    ctext(d, 1212, 'Bonus door: Parent and child fostering, supporting a young parent and their baby together.', F(700, 25), PEACH, maxw=840)
    return finish(im, 'slide_06.jpg')


def slide_cta():
    im = background(); logo(im)
    d = ImageDraw.Draw(im)
    for cx, L in zip([400, 540, 680], 'ABC'):
        door(im, cx, 96, 170, DOOR[L], L, open_=True, base=470)
    d = ImageDraw.Draw(im)
    y = ctext(d, 530, 'Whichever door you picked,', F(900, 62), (255, 255, 255))
    y = ctext(d, y, 'it could open for a child.', F(900, 62), PEACH)
    pill(im, W / 2, y + 26, 'Comment your letter below', (255, 255, 255, 40), size=26, h=56)
    # allowance card
    cy = y + 120
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([110 * S, cy * S, 970 * S, (cy + 232) * S], radius=28 * S, fill=BLUSH)
    d.text((W / 2 * S, (cy + 30) * S), 'Foster carers receive an allowance of', font=F(700, 26), fill=PLUM, anchor='ma')
    d.text((W / 2 * S, (cy + 66) * S), '£430.88 a week', font=F(900, 60), fill=MAG, anchor='ma')
    ctext(d, cy + 140, 'for each child in their care, to help meet their everyday needs.', F(700, 26), PLUM, maxw=720)
    pill(im, W / 2, cy + 262, 'Start your enquiry', ORANGE, size=32, h=72)
    d = ImageDraw.Draw(im)
    d.text((W / 2 * S, (cy + 352) * S), 'It carries no obligation.  organicfostering.co.uk', font=F(700, 26), fill=(255, 255, 255), anchor='ma')
    ctext(d, 1290, '£22,405.76 a year, based on continuous placements for 52 weeks at the same allowance rate.', F(600, 17), (255, 255, 255, 170), maxw=1000)
    return finish(im, 'slide_07.jpg')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    slides = [slide_cover()] + [slide_question(n) for n in range(1, 5)] + [slide_results(), slide_cta()]
    tw = 360
    th = int(tw * H / W)
    sheet = Image.new('RGB', (tw * 4 + 50, th * 2 + 30), (240, 232, 238))
    for i, s in enumerate(slides):
        sheet.paste(s.resize((tw, th), Image.LANCZOS), (10 + (i % 4) * (tw + 10), 10 + (i // 4) * (th + 10)))
    sheet.save(f'{OUT}/overview.jpg', quality=90)
    print('wrote', len(slides), 'slides to', OUT)
