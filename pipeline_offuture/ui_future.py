"""Organic Fostering reel "Messages From The Future" - phone screen inserts (1080x1920), drawn in code.
The Higgsfield clips carry the people; these full-screen phone inserts carry the exact words, so no AI-made text.
  lock_2033_0..3 : Saturday 14 June 2033, 09:41, notifications from Sam arriving one by one
  lock_2026      : Wednesday 9 December 2026, 21:14, the Organic Fostering reply to an enquiry
  end_card       : the closing card
-> reel/organic_fostering/messages_from_the_future/ui/*.png"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
NUN = f'{ROOT}/workspace_sol/fonts/Nunito-{{}}.ttf'
LOGO = f'{ROOT}/workspace_three/web/logo.png'
OUT = f'{ROOT}/reel/organic_fostering/messages_from_the_future/ui'
W, H, S = 1080, 1920, 2
PLUM, MAG, ORANGE, PEACH, BLUSH = (91, 23, 79), (183, 0, 110), (255, 100, 17), (255, 212, 186), (246, 234, 243)
WHITE = (255, 255, 255)

SAM = [('now', 'Passed my driving test. You’re my first passenger.', False),
       ('now', 'Got the uni offer. Couldn’t have done it without you', True),
       ('now', 'Sunday dinner still on? Bringing dessert.', False)]


def N(w, s):
    return ImageFont.truetype(NUN.format(w), int(s * S))


def P(*v):
    return [x * S for x in v]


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


def heart(d, cx, cy, s, col):
    pts = []
    for k in range(80):
        t = k / 79 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append(((cx + x * s / 16) * S, (cy + y * s / 16) * S))
    d.polygon(pts, fill=col)


def wallpaper(evening=False):
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
    yn, xn = yy / (H * S), xx / (W * S)
    if evening:
        top, bot = np.array([40, 16, 44], np.float32), np.array([20, 10, 26], np.float32)
    else:
        top, bot = np.array([255, 196, 160], np.float32), np.array([150, 40, 110], np.float32)
    img = top * (1 - yn[..., None]) + bot * yn[..., None]
    for (cx, cy, r, c, k) in [(0.2, 0.25, 0.45, (255, 230, 200), 0.5), (0.85, 0.7, 0.5, (183, 0, 110), 0.5), (0.5, 0.95, 0.4, (255, 100, 17), 0.35)]:
        g = np.exp(-(((xn - cx) / r) ** 2 + ((yn - cy) / r) ** 2))[..., None]
        img = img * (1 - g * k) + np.array(c, np.float32) * g * k * (0.4 if evening else 1)
    img += np.random.default_rng(3).normal(0, 1.5, img.shape[:2])[..., None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')


def status_bar(d, evening=False):
    d.text(P(70, 50), '09:41' if not evening else '21:14', font=N(800, 30), fill=WHITE, anchor='lm')
    x = W - 70
    d.rounded_rectangle(P(x - 52, 38, x, 62), radius=6 * S, outline=WHITE, width=3 * S)
    d.rectangle(P(x - 48, 42, x - 14, 58), fill=WHITE)
    for i in range(4):
        d.rectangle(P(x - 120 + i * 12, 58 - i * 6 - 6, x - 112 + i * 12, 58), fill=WHITE)


def notif(im, y, title, body, when, icon='msg', hearted=False, alpha=1.0, scale=1.0):
    w = 940
    f = N(700, 34)
    lines = wrap(body, f, w - 190)
    h = 110 + len(lines) * 46
    card = Image.new('RGBA', (w * S, int(h * S)), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle(P(0, 0, w, h), radius=40 * S, fill=(255, 255, 255, 222))
    if icon == 'msg':
        d.rounded_rectangle(P(30, 30, 110, 110), radius=22 * S, fill=(76, 200, 90))
        d.ellipse(P(46, 48, 94, 88), fill=WHITE)
        d.polygon(P(52, 80, 46, 98, 66, 86), fill=WHITE)
    else:
        d.rounded_rectangle(P(30, 30, 110, 110), radius=22 * S, fill=WHITE, outline=(230, 220, 228), width=2 * S)
        lg = Image.open(LOGO).convert('RGBA')
        lw = 70
        lg = lg.resize((lw * S, int(lg.height * lw / lg.width * S)), Image.LANCZOS)
        card.alpha_composite(lg, (int(35 * S), int((70 - lg.height / S / 2) * S)))
    d.text(P(136, 38), title, font=N(900, 34), fill=(30, 26, 34))
    d.text(P(w - 34, 42), when, font=N(600, 26), fill=(120, 116, 124), anchor='ra')
    yy = 84
    for i, ln in enumerate(lines):
        d.text(P(136, yy), ln, font=f, fill=(48, 44, 52))
        if hearted and i == len(lines) - 1:
            heart(d, 136 + f.getlength(ln) / S + 28, yy + 22, 15, ORANGE)
        yy += 46
    if scale != 1.0:
        card = card.resize((int(card.width * scale), int(card.height * scale)), Image.LANCZOS)
    if alpha < 1:
        card.putalpha(card.split()[3].point(lambda v: int(v * alpha)))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sh.alpha_composite(Image.new('RGBA', card.size, (40, 0, 30, int(70 * alpha))), (int((W * S - card.width) / 2), int(y * S + 10 * S)))
    x = int((W * S - card.width) / 2)
    im.alpha_composite(card, (x, int(y * S)))
    return h * scale


def lock(year_label, date_label, time_label, notes, evening=False):
    im = wallpaper(evening)
    d = ImageDraw.Draw(im)
    status_bar(d, evening)
    d.text(P(W / 2, 250), date_label, font=N(700, 40), fill=WHITE, anchor='mm')
    d.text(P(W / 2, 400), time_label, font=N(900, 220), fill=WHITE, anchor='mm')
    y = 620
    for title, body, when, icon, hearted in notes:
        h = notif(im, y, title, body, when, icon, hearted)
        y += h + 24
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(W / 2 - 140, H - 40, W / 2 + 140, H - 30), radius=5 * S, fill=WHITE)
    return im


def end_card():
    im = wallpaper(False)
    a = np.asarray(im).astype(np.float32)
    a[..., :3] = a[..., :3] * 0.25 + np.array(PLUM, np.float32) * 0.75
    im = Image.fromarray(a.astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    lg = Image.open(LOGO).convert('RGBA')
    lw = 320
    lg = lg.resize((lw * S, int(lg.height * lw / lg.width * S)), Image.LANCZOS)
    white = Image.new('RGBA', lg.size, (255, 255, 255, 255))
    white.putalpha(lg.split()[3])
    im.alpha_composite(white, (int((W - lw) / 2 * S), 420 * S))
    d.text(P(W / 2, 700), 'Fostering doesn’t end', font=N(900, 80), fill=WHITE, anchor='mm')
    d.text(P(W / 2, 800), 'when they grow up.', font=N(900, 80), fill=PEACH, anchor='mm')
    f = N(900, 46)
    lab = 'Start your enquiry'
    tw = f.getlength(lab) / S
    bw, bh = tw + 64 + 46, 104
    x0, y0 = W / 2 - bw / 2, 960
    d.rounded_rectangle(P(x0, y0, x0 + bw, y0 + bh), radius=52 * S, fill=ORANGE)
    d.text(P(x0 + 40, y0 + bh / 2), lab, font=f, fill=WHITE, anchor='lm')
    ax, ay = x0 + 40 + tw + 22, y0 + bh / 2
    d.line(P(ax, ay, ax + 26, ay), fill=WHITE, width=6 * S)
    d.line(P(ax + 14, ay - 12, ax + 26, ay, ax + 14, ay + 12), fill=WHITE, width=6 * S, joint='curve')
    d.text(P(W / 2, 1120), 'It carries no obligation.', font=N(700, 38), fill=WHITE, anchor='mm')
    d.text(P(W / 2, 1176), 'organicfostering.co.uk', font=N(800, 40), fill=PEACH, anchor='mm')
    d.text(P(W / 2, 1300), 'NURTURE  ·  DEVELOP  ·  GROW', font=N(800, 28), fill=BLUSH, anchor='mm')
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    notes = []
    for k in range(4):
        im = lock('2033', 'Saturday 14 June 2033', '09:41', notes)
        im.convert('RGB').resize((W, H), Image.LANCZOS).save(f'{OUT}/lock_2033_{k}.png')
        if k < 3:
            when, body, hearted = SAM[k]
            notes = [('Sam', body, 'now', 'msg', hearted)] + [(t, b, '2m ago' if i == 0 else f'{(i + 1) * 3}m ago', ic, hh)
                                                              for i, (t, b, w_, ic, hh) in enumerate(notes)]
    lock('2026', 'Wednesday 9 December 2026', '21:14',
         [('Organic Fostering', 'Thanks for your enquiry. We’ll call you tomorrow', 'now', 'of', True)],
         evening=True).convert('RGB').resize((W, H), Image.LANCZOS).save(f'{OUT}/lock_2026.png')
    end_card().convert('RGB').resize((W, H), Image.LANCZOS).save(f'{OUT}/end_card.png')
    ims = [Image.open(f'{OUT}/{n}.png') for n in ('lock_2033_3', 'lock_2026', 'end_card')]
    sheet = Image.new('RGB', (3 * 380 + 40, 680), (30, 20, 30))
    for i, a in enumerate(ims):
        sheet.paste(a.resize((360, 640), Image.LANCZOS), (20 + i * 380, 20))
    sheet.save(f'{OUT}/preview.jpg', quality=90)
    print('ui written')


if __name__ == '__main__':
    main()
