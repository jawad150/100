"""Organic Fostering carousel "A Day in the Life of a Foster Carer" - 1080x1350 slides on real Higgsfield photos.
Each slide: the photo full bleed (3:4 cropped to 4:5), a soft cream wash at the top, a magenta time pill, a plum
headline and a short line, and a "day timeline" strip at the bottom that moves from sunrise to the moon as you swipe.
The last slide is the calm evening with the allowance (approved wording) and the CTA.
The bedtime slide is used when workspace_ofday/img/s7_bedtime.jpg exists.
-> reel/organic_fostering/day_in_the_life/slide_NN.jpg, overview.jpg, organic_fostering_day_in_the_life.pdf"""
import os, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
IMG = f'{ROOT}/workspace_ofday/img'
OUT = f'{ROOT}/reel/organic_fostering/day_in_the_life'
NUN = f'{ROOT}/workspace_sol/fonts/Nunito-{{}}.ttf'
LOGO = f'{ROOT}/workspace_three/web/logo.png'
W, H = 1080, 1350
PLUM, MAG, ORANGE, PEACH, CREAM = (91, 23, 79), (183, 0, 110), (255, 100, 17), (255, 212, 186), (253, 248, 242)
SUB = (96, 56, 88)

SLIDES = [
    dict(img='s1_pancakes', time=None, head=['A day in the life', 'of a foster carer'], sub='It’s more normal than you think.', y0=40, cover=True),
    dict(img='s2_breakfast', time='7:30am', head=['Pancakes on a Tuesday.'], sub='Because why not.', y0=60),
    dict(img='s3_school_run', time='8:30am', head=['Same route,', 'same wave goodbye.'], sub='Routine helps children feel safe.', y0=40, wash=0.92),
    dict(img='s4_support', time='11:00am', head=['You’re never', 'doing it alone.'], sub='Your social worker is there for you, with 24/7 support.', y0=60),
    dict(img='s5_pickup', time='3:30pm', head=['“How was your day?”'], sub='The best question in the world.', y0=40, wash=0.9),
    dict(img='s6_homework', time='5:00pm', head=['Times tables', 'and patience.'], sub='Lots and lots of patience.', y0=60),
    dict(img='s7_bedtime', time='7:30pm', head=['The same story,', 'the third time this week.'], sub='Worth it, every time.', y0=60),
    dict(img='s8_evening', time=None, head=['Real life.', 'Real support.'], sub=None, y0=60, cta=True),
]
SLIDES = [s for s in SLIDES if os.path.exists(f"{IMG}/{s['img']}.jpg")]
TOTAL = len(SLIDES)
TIMES = [s['time'] for s in SLIDES if s['time']]


def NF(w, s):
    return ImageFont.truetype(NUN.format(w), int(s))


def photo(name, y0):
    im = Image.open(f'{IMG}/{name}.jpg').convert('RGB')
    w, h = im.size
    ch = int(w * 5 / 4)
    y0 = min(max(0, y0), h - ch)
    return im.crop((0, y0, w, y0 + ch)).resize((W, H), Image.LANCZOS)


def wash(im, k=0.86, reach=0.40):
    a = np.asarray(im).astype(np.float32)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    f = np.clip(1 - yy / reach, 0, 1) ** 1.5 * k
    a = a * (1 - f) + np.array(CREAM, np.float32) * f
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


def logo(w):
    lg = Image.open(LOGO).convert('RGBA')
    return lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)


def soft_text(im, xy, text, font, fill, anchor='ls'):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((xy[0], xy[1] + 2), text, font=font, fill=(253, 248, 242, 200), anchor=anchor)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text(xy, text, font=font, fill=fill, anchor=anchor)


def clock_pill(im, x, y, t):
    d = ImageDraw.Draw(im)
    f = NF(900, 40)
    tw = f.getlength(t)
    w, h = int(tw + 112), 70
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x, y + 6, x + w, y + h + 6), radius=35, fill=(120, 0, 70, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((x, y, x + w, y + h), radius=35, fill=MAG)
    cx, cy, r = x + 40, y + h / 2, 17                                       # a little clock face
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255), width=4)
    hh, mm = t.replace('am', '').replace('pm', '').split(':')
    ah = math.radians((int(hh) % 12 + int(mm) / 60) * 30 - 90)
    am = math.radians(int(mm) * 6 - 90)
    d.line((cx, cy, cx + 8 * math.cos(ah), cy + 8 * math.sin(ah)), fill=(255, 255, 255), width=4)
    d.line((cx, cy, cx + 12 * math.cos(am), cy + 12 * math.sin(am)), fill=(255, 255, 255), width=3)
    d.text((x + 72, y + h / 2 + 1), t, font=f, fill=(255, 255, 255), anchor='lm')
    return w


def timeline(im, n_time):
    """the day timeline strip at the bottom: sun at the left, moon at the right, a dot per time, the current one lit"""
    y0, y1 = H - 126, H - 26
    x0, x1 = 48, W - 48
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle((x0, y0 + 8, x1, y1 + 8), radius=30, fill=(60, 20, 50, 60))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))
    a = np.asarray(im).astype(np.float32)
    reg = a[y0:y1, x0:x1, :3]
    reg = cv2.GaussianBlur(reg, (0, 0), 14) * 0.25 + np.array(CREAM, np.float32) * 0.75
    m = Image.new('L', (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius=30, fill=255)
    m = (np.asarray(m).astype(np.float32) / 255)[..., None]
    a[y0:y1, x0:x1, :3] = a[y0:y1, x0:x1, :3] * (1 - m) + reg * m
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'))
    d = ImageDraw.Draw(im)
    cy = (y0 + y1) / 2 - 12
    sx, mx = x0 + 52, x1 - 52
    d.ellipse((sx - 16, cy - 16, sx + 16, cy + 16), fill=ORANGE)                # sun
    for k in range(8):
        an = k * math.pi / 4
        d.line((sx + 22 * math.cos(an), cy + 22 * math.sin(an), sx + 30 * math.cos(an), cy + 30 * math.sin(an)), fill=ORANGE, width=4)
    d.ellipse((mx - 17, cy - 17, mx + 17, cy + 17), fill=PLUM)                  # moon
    d.ellipse((mx - 9, cy - 21, mx + 23, cy + 11), fill=CREAM)
    lx0, lx1 = sx + 52, mx - 52
    d.line((lx0, cy, lx1, cy), fill=(222, 196, 206), width=4)
    n = len(TIMES)
    for i, t in enumerate(TIMES):
        x = lx0 + (lx1 - lx0) * (i + 0.5) / n
        if n_time is not None and i < n_time:
            d.line((lx0, cy, x, cy), fill=MAG, width=4)
        cur = (n_time is not None and i == n_time)
        r = 13 if cur else 8
        d.ellipse((x - r, cy - r, x + r, cy + r), fill=MAG if (n_time is not None and i <= n_time) else (222, 196, 206))
        if cur:
            d.ellipse((x - 5, cy - 5, x + 5, cy + 5), fill=(255, 255, 255))
        d.text((x, cy + 34), t, font=NF(900 if cur else 700, 21), fill=MAG if cur else SUB, anchor='mm')


def frost(im, box, k=0.84, radius=30):
    x0, y0, x1, y1 = [int(v) for v in box]
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle((x0, y0 + 8, x1, y1 + 8), radius=radius, fill=(60, 20, 50, 55))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14)))
    a = np.asarray(im).astype(np.float32)
    reg = cv2.GaussianBlur(a[y0:y1, x0:x1, :3], (0, 0), 20) * (1 - k) + np.array(CREAM, np.float32) * k
    m = Image.new('L', (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius=radius, fill=255)
    m = (np.asarray(m).astype(np.float32) / 255)[..., None]
    a[y0:y1, x0:x1, :3] = a[y0:y1, x0:x1, :3] * (1 - m) + reg * m
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'))


def arrow(d, x, y, col, w=5, L=26):
    d.line((x, y, x + L, y), fill=col, width=w)
    d.line((x + L - 12, y - 12, x + L, y, x + L - 12, y + 12), fill=col, width=w, joint='curve')


def chrome(im, n):
    lg = logo(180)
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle((W - 236, 40, W - 40, 40 + lg.height + 24), radius=18, fill=(255, 255, 255, 230))
    im.alpha_composite(lay)
    im.alpha_composite(lg, (W - 218, 52))
    d = ImageDraw.Draw(im)
    d.text((54, 74), f'{n}/{TOTAL}', font=NF(800, 26), fill=SUB, anchor='lm')


def slide(i, s):
    im = wash(photo(s['img'], s['y0']), s.get('wash', 0.86))
    d = ImageDraw.Draw(im)
    chrome(im, i + 1)
    y = 150
    if s.get('cover'):
        frost(im, (40, 128, W - 40, 506))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((54, y, 54 + NF(900, 26).getlength('A DAY IN THE LIFE') + 48, y + 52), radius=26, fill=MAG)
        d.text((78, y + 27), 'A DAY IN THE LIFE', font=NF(900, 26), fill=(255, 255, 255), anchor='lm')
        y += 132
        for k, ln in enumerate(s['head']):
            ImageDraw.Draw(im).text((78, y), ln, font=NF(900, 80), fill=PLUM if k == 0 else MAG, anchor='ls')
            y += 90
        d = ImageDraw.Draw(im)
        pts = [(x, y - 64 + 5 * math.sin((x - 82) / 18)) for x in np.linspace(82, 544, 60)]
        d.line(pts, fill=ORANGE, width=6, joint='curve')
        y += 6
        d.text((78, y), s['sub'], font=NF(800, 36), fill=SUB, anchor='ls')
        d.text((W - 110, y), 'Swipe', font=NF(900, 30), fill=MAG, anchor='rs')
        arrow(d, W - 98, y - 11, MAG)
        timeline(im, None)
        return im
    if s.get('cta'):
        frost(im, (40, 128, 640, 128 + 236))
        for k, ln in enumerate(s['head']):
            ImageDraw.Draw(im).text((78, y + 66), ln, font=NF(900, 80), fill=PLUM if k == 0 else MAG, anchor='ls')
            y += 92
        cta_card(im)
        return im
    hf, sf = NF(900, 66), NF(800, 32)
    widest = max([hf.getlength(l) for l in s['head']] + [sf.getlength(s['sub']) if s['sub'] else 0])
    first = 128 + 30 + 70 + 78                                          # first headline baseline
    last = first + 76 * (len(s['head']) - 1) + (64 if s['sub'] else 0)
    frost(im, (40, 128, min(W - 40, 78 + widest + 44), last + 36))
    clock_pill(im, 72, 128 + 30, s['time'])
    y = first
    d = ImageDraw.Draw(im)
    for ln in s['head']:
        d.text((76, y), ln, font=hf, fill=PLUM, anchor='ls')
        y += 76
    if s['sub']:
        d.text((76, y - 76 + 64), s['sub'], font=sf, fill=SUB, anchor='ls')
    timeline(im, TIMES.index(s['time']))
    return im


def cta_card(im):
    x0, y0, x1, y1 = 40, 860, W - 40, H - 40
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle((x0, y0 + 10, x1, y1 + 10), radius=32, fill=(60, 20, 50, 80))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(16)))
    a = np.asarray(im).astype(np.float32)
    reg = cv2.GaussianBlur(a[y0:y1, x0:x1, :3], (0, 0), 22) * 0.2 + np.array(CREAM, np.float32) * 0.8
    m = Image.new('L', (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius=32, fill=255)
    m = (np.asarray(m).astype(np.float32) / 255)[..., None]
    a[y0:y1, x0:x1, :3] = a[y0:y1, x0:x1, :3] * (1 - m) + reg * m
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'))
    d = ImageDraw.Draw(im)
    x = x0 + 44
    d.text((x, y0 + 74), '£430.88 a week', font=NF(900, 64), fill=MAG, anchor='ls')
    d.text((x, y0 + 118), 'for each child in your care, to help meet their everyday needs.', font=NF(700, 26), fill=SUB, anchor='ls')
    d.text((x, y0 + 156), '£22,405.76 a year, based on continuous placements for 52 weeks', font=NF(600, 21), fill=(130, 100, 120), anchor='ls')
    d.text((x, y0 + 182), 'at the same allowance rate.', font=NF(600, 21), fill=(130, 100, 120), anchor='ls')
    d.text((x, y0 + 228), 'Full training  ·  24/7 support  ·  You don’t need to be a parent', font=NF(800, 24), fill=PLUM, anchor='ls')
    bx, by, bw, bh = x, y0 + 262, 470, 88
    pill = np.zeros((bh, bw, 4), np.float32)
    g = np.linspace(0, 1, bw)[None, :, None]
    pill[..., :3] = np.array(MAG, np.float32) * (1 - g) + np.array(ORANGE, np.float32) * g
    pm = Image.new('L', (bw, bh), 0)
    ImageDraw.Draw(pm).rounded_rectangle((0, 0, bw - 1, bh - 1), radius=44, fill=255)
    pill[..., 3] = np.asarray(pm)
    im.alpha_composite(Image.fromarray(pill.astype(np.uint8), 'RGBA'), (bx, by))
    d = ImageDraw.Draw(im)
    d.text((bx + 40, by + bh / 2 + 1), 'Start your enquiry', font=NF(900, 36), fill=(255, 255, 255), anchor='lm')
    ax, ay = bx + bw - 54, by + bh / 2
    d.line((ax, ay, ax + 26, ay), fill=(255, 255, 255), width=5)
    d.line((ax + 14, ay - 12, ax + 26, ay, ax + 14, ay + 12), fill=(255, 255, 255), width=5, joint='curve')
    d.text((bx + bw / 2, by + bh + 34), 'It carries no obligation.', font=NF(700, 24), fill=SUB, anchor='mm')
    d.text((x1 - 44, by + 34), '0161 241 1332', font=NF(900, 38), fill=PLUM, anchor='rm')
    d.text((x1 - 44, by + 76), 'organicfostering.co.uk', font=NF(700, 26), fill=SUB, anchor='rm')


def main():
    os.makedirs(OUT, exist_ok=True)
    ims = []
    for i, s in enumerate(SLIDES):
        im = slide(i, s).convert('RGB')
        im.save(f'{OUT}/slide_{i + 1:02d}.jpg', quality=93)
        ims.append(im)
    cols = 4
    rows = math.ceil(len(ims) / cols)
    sheet = Image.new('RGB', (cols * 360 + (cols + 1) * 20, rows * 450 + (rows + 1) * 20), (40, 30, 38))
    for k, im in enumerate(ims):
        sheet.paste(im.resize((360, 450), Image.LANCZOS), (20 + (k % cols) * 380, 20 + (k // cols) * 470))
    sheet.save(f'{OUT}/overview.jpg', quality=90)
    ims[0].save(f'{OUT}/organic_fostering_day_in_the_life.pdf', save_all=True, append_images=ims[1:], resolution=150)
    print('saved', len(ims), 'slides')


if __name__ == '__main__':
    main()
