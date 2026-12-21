"""Hulk Marketing carousel "The Job Card" v2 - new look: "The Key Board". 8 slides, 1080x1350.
A bright white garage pegboard (punched holes, soft daylight) instead of the dark bench: on each slide a kraft job
ticket hangs from a chrome hook beside a car key and a spanner, the way garages hang job tickets on the key board.
Lime tape labels, bold black headlines with a lime highlighter stroke, handwritten tickets, rubber stamps.
Same real case study and facts as v1 (Gladstone Garage, York; Hulk's own case study page). No client logos.
-> reel/hulk_marketing/job_card/slide_01.jpg ... + overview + PDF"""
import os, sys, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
for p_ in ('pipeline_hulkcase', 'pipeline_ofkey', 'pipeline_hulkmot', 'pipeline_hulkjob'):
    sys.path.insert(0, f'{ROOT}/{p_}')
import real as R
from real import blend, shadow, noise, fbm, paperize
import post_key as KEY
from post_mot import PF, TF, HF, P, canvas, spanner, S, W, H, INK, LIME, WHITE, RED, LOGO
from carousel_job import wrap, stamp, fingerprint

OUT = f'{ROOT}/reel/hulk_marketing/job_card'
PENB = (24, 36, 104)
GREEN = (30, 130, 60)
TOTAL = 8


# ------------------------------------------------------------------ the pegboard wall
def pegboard(sd=0):
    h, w = H * S, W * S
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    base = np.array([232, 231, 226], np.float32)
    a = np.ones((h, w, 3), np.float32) * base * (1 + 0.03 * fbm(h, w, 200 * S, 40 + sd, 3) + 0.012 * noise(h, w, 1 * S, 1 * S, 41))[..., None]
    sp = 52 * S
    gx = ((xx + sp / 2) % sp) - sp / 2
    gy = ((yy + sp / 2) % sp) - sp / 2
    r = np.hypot(gx, gy)
    R_ = 5.2 * S
    hole = np.clip((R_ - r) / (0.8 * S), 0, 1)
    rim_sh = np.clip(1 - np.abs(r - R_ - 1.5 * S) / (1.6 * S), 0, 1) * ((gx + gy) < 0)    # upper-left lip in shadow
    rim_hi = np.clip(1 - np.abs(r - R_ - 1.5 * S) / (1.6 * S), 0, 1) * ((gx + gy) > 0)
    yfade = 1 - 0.55 * np.clip(1 - (yy / h - 0.08) / 0.22, 0, 1) * (yy / h > 0.04)      # calmer behind the headline
    a = a * (1 - 0.7 * hole[..., None] * yfade[..., None]) + np.array([70, 68, 66], np.float32) * 0.7 * (hole * yfade)[..., None]
    a *= (1 - 0.18 * rim_sh)[..., None]
    a += (rim_hi * 14)[..., None]
    yn, xn = yy / h, xx / w
    light = 0.86 + 0.22 * np.exp(-(((xn - 0.3) / 0.8) ** 2 + ((yn - 0.15) / 0.7) ** 2))
    a *= light[..., None]
    a *= np.array([1.0, 0.995, 0.985], np.float32)
    return Image.fromarray(np.dstack([np.clip(a, 0, 255), np.full((h, w), 255, np.float32)]).astype(np.uint8), 'RGBA')


def hook(im, x, y):
    """chrome pegboard hook: a knob in the hole and a short bent wire coming out"""
    pg = KEY.peg(9, (196, 200, 208))
    A = np.asarray(pg)[..., 3].astype(np.float32) / 255
    shadow(im, A, x * S - pg.width / 2 + 5 * S, y * S - pg.height / 2 + 8 * S, 3 * S, 0.45, (30, 30, 34))
    blend(im, np.asarray(pg), x * S - pg.width / 2, y * S - pg.height / 2)


def logo_dark(w):
    """the Hulk logo on a small ink badge, so it reads on light surfaces"""
    lg = Image.open(LOGO).convert('RGBA')
    lg = lg.resize((int(w * S), int(lg.height * w / lg.width * S)), Image.LANCZOS)
    pad = int(14 * S)
    b = Image.new('RGBA', (lg.width + 2 * pad, lg.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle((0, 0, b.width - 1, b.height - 1), radius=int(12 * S), fill=INK + (255,))
    b.alpha_composite(lg, (pad, pad))
    return b


# ------------------------------------------------------------------ the job ticket
def ticket(no, rows, w=600, h=860, stamp_=None, extra=None):
    """kraft job ticket with a reinforced eyelet; rows: (label, text, kind) kind in hand | big | print | tick"""
    im = Image.new('RGBA', (int(w * S), int(h * S)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = 46
    d.polygon(P(c, 0, w - c, 0, w, c, w, h, 0, h, 0, c), fill=(222, 190, 140))
    im = paperize(im, 1.6, 0.08, 0.12, mott=0.08, soften=0.4)
    d = ImageDraw.Draw(im)
    d.ellipse(P(w / 2 - 30, 22, w / 2 + 30, 82), fill=(236, 214, 168))
    d.ellipse(P(w / 2 - 29, 23, w / 2 + 29, 81), outline=(186, 150, 100), width=1 * S)
    d.ellipse(P(w / 2 - 12, 40, w / 2 + 12, 64), fill=(0, 0, 0, 0))
    lg = logo_dark(150)
    im.alpha_composite(lg, (int(w / 2 * S - lg.width / 2), int(98 * S)))
    d.text(P(w / 2, 172), 'JOB TICKET', font=PF('black', 24), fill=INK, anchor='mm')
    d.text(P(w / 2, 206), f'No. {no}', font=TF(30), fill=RED, anchor='mm')
    d.line(P(30, 232, w - 30, 232), fill=(150, 110, 64), width=2 * S)
    y = 252
    for lab, val, kind in rows:
        if lab:
            d.text(P(32, y), lab.upper(), font=PF('black', 22), fill=(92, 60, 28))
            y += 34
        if kind == 'tick':
            fv = HF(50, 720)
            lines = wrap(val, fv, w - 120)
            d.rectangle(P(32, y + 4, 64, y + 36), outline=(110, 76, 40), width=2 * S)
            d.line(P(37, y + 20, 47, y + 31, 70, y - 2), fill=GREEN, width=int(5 * S), joint='curve')
            for k, ln in enumerate(lines):
                d.text(P(80, y - 4 + k * 54), ln, font=fv, fill=PENB)
            y += 20 + len(lines) * 54
            continue
        if kind == 'print':
            fv = PF('xb', 30)
            for ln in wrap(val, fv, w - 64):
                d.text(P(32, y), ln, font=fv, fill=(30, 24, 20))
                y += 40
            y += 18
            continue
        size = 64 if kind == 'big' else 52
        fv = HF(size, 740)
        for k, ln in enumerate(wrap(val, fv, w - 64)):
            d.text(P(32 + (k % 2) * 3, y - 6), ln, font=fv, fill=PENB)
            y += size * 1.1
        y += 16
    if extra:
        extra(im, w, h)
    if stamp_:
        txt, col, size, sx, sy, ang = stamp_
        st = stamp(txt, col, size).rotate(ang, resample=Image.BICUBIC, expand=True)
        tmp = Image.new('RGBA', im.size, (0, 0, 0, 0))
        tmp.alpha_composite(st, (int(sx * S - st.width / 2), int(sy * S - st.height / 2)))
        a = np.asarray(im).astype(np.float32)
        t = np.asarray(tmp).astype(np.float32)
        al = t[..., 3:4] / 255 * 0.88 * (a[..., 3:4] > 0)
        a[..., :3] = a[..., :3] * (1 - al) + a[..., :3] * (t[..., :3] / 255) * al
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    fp = fingerprint(24, len(no) + 5)
    im.alpha_composite(fp, (int((w - 90) * S), int((h - 90) * S)))
    return im, (w / 2, 52)


# ------------------------------------------------------------------ type on the wall
def tape(im, text, x, y, ang=-2.0):
    f = PF('black', 28)
    tw = f.getlength(text) / S
    w, h = tw + 60, 56
    t = canvas(w, h)
    d = ImageDraw.Draw(t)
    rr = np.random.default_rng(len(text))
    pts = [(0, rr.uniform(0, 4))] + [(x_, rr.uniform(-2, 3)) for x_ in np.linspace(0, w, 12)] + [(w, rr.uniform(0, 4)), (w, h)] + \
          [(x_, h + rr.uniform(-3, 2)) for x_ in np.linspace(w, 0, 12)] + [(0, h)]
    d.polygon(P(*sum([(px, py) for px, py in pts], ())), fill=LIME + (240,))
    d.text(P(w / 2, h / 2 + 1), text, font=f, fill=INK, anchor='mm')
    t = paperize(t, 0.5, 0.04, 0.03, soften=0.3)
    r = t.rotate(ang, resample=Image.BICUBIC, expand=True)
    A = np.asarray(r)[..., 3].astype(np.float32) / 255
    shadow(im, A, x * S + 2 * S, y * S + 3 * S, 3 * S, 0.28, (30, 30, 30))
    blend(im, np.asarray(r), x * S, y * S)


def headline(im, lines, y0=150):
    """bold black headline; words wrapped in * get a lime highlighter stroke behind them"""
    d = ImageDraw.Draw(im)
    f = PF('black', 72)
    y = y0
    for ln in lines:
        parts = ln.split('*')
        x = 64
        for i, ptxt in enumerate(parts):
            tw = f.getlength(ptxt) / S
            if i % 2 and ptxt:
                hl = canvas(tw + 30, 72)
                ImageDraw.Draw(hl).polygon(P(4, 12, tw + 28, 4, tw + 24, 66, 0, 70), fill=LIME + (235,))
                im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(0.8 * S)), (int((x - 14) * S), int((y - 40) * S)))
                d = ImageDraw.Draw(im)
            d.text(P(x, y), ptxt, font=f, fill=INK, anchor='lm')
            x += tw
        y += 88


def chrome(im, n):
    lg = logo_dark(170)
    im.alpha_composite(lg, (int(50 * S), int(30 * S)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(W - 132, 40, W - 52, 80), radius=20 * S, fill=INK)
    d.text(P(W - 92, 60), f'{n}/{TOTAL}', font=PF('bold', 20), fill=LIME, anchor='mm')
    if n < TOTAL:
        d.text(P(W - 100, 1306), 'swipe', font=PF('black', 30), fill=INK, anchor='rm')
        d.line(P(W - 86, 1306, W - 48, 1306), fill=INK, width=6 * S)
        d.line(P(W - 64, 1292, W - 48, 1306, W - 64, 1320), fill=INK, width=6 * S, joint='curve')


def slide(n, label, head, tk, ang=-3, side='right', note=None):
    im = pegboard(n)
    tape(im, label, 60, 100)
    headline(im, head, 212 if len(head) == 1 else 200)
    hx, hy = (385, 450) if side == 'right' else (695, 450)
    hook(im, hx, hy)
    t, anchor = tk
    t = t.resize((int(t.width * 1.02), int(t.height * 1.02)), Image.LANCZOS)
    KEY.hang(im, t, (anchor[0] * 1.02, anchor[1] * 1.02), (hx, hy + 6), ang, 0.55)
    # props on the other side: a car key on a ring and a spanner hanging from hooks
    px = 860 if side == 'right' else 200
    hook(im, px, 560)
    rg = KEY.ring(30, 3.4)
    fob, fa = KEY.car_fob(88, 144)
    KEY.hang(im, fob, fa, (px - 6, 560 + 52), 4, 0.5)
    blend(im, np.asarray(rg), px * S - rg.width / 2, (560 + 22) * S - rg.height / 2)
    hook(im, px + (60 if side == 'right' else -60), 860)
    sp = spanner(440).rotate(90, resample=Image.BICUBIC, expand=True)
    KEY.hang(im, sp, (sp.width / S / 2, 64), (px + (60 if side == 'right' else -60), 862), 0, 0.5)
    if note:
        note(im)
    im = R.finish(im, (0.3, 0.2), dof=False)
    chrome(im, n)
    return im


def s1():
    tk = ticket('001', [('Customer', 'Gladstone Garage, York', 'hand'),
                        ('Complaint', 'Big companies trust us. Local drivers can’t find us.', 'big')])
    return slide(1, 'A REAL HULK CASE STUDY', ['Trusted by big names.', '*Invisible next door.*'], tk, -3, 'right')


def s2():
    tk = ticket('001', [('Vehicle', 'Independent garage, York', 'hand'),
                        ('Trusted by', 'MOD · BT · North Yorkshire Police · Yorkshire Water · Network Rail', 'print'),
                        ('Approved', 'RAC Approved · Good Garage Scheme', 'print'),
                        ('Note', 'References most businesses would dream of.', 'hand')])
    return slide(2, 'VEHICLE DETAILS', ['The trust was', '*already there.*'], tk, 3, 'left')


def s3():
    tk = ticket('001', [('Fault found', 'Invisible to local search', 'big'),
                        ('Symptom', 'Drivers nearby searching for an MOT, service or repair could not find them.', 'hand')],
                stamp_=('FAULT FOUND', RED, 44, 250, 700, -8))
    return slide(3, 'DIAGNOSIS', ['*Invisible* to local search.'], tk, -3, 'right')


def s4():
    tk = ticket('001', [('Work carried out by Hulk', 'Local SEO for York', 'tick'),
                        ('', 'Website rebuilt around MOT, servicing and repairs', 'tick'),
                        ('', 'Built around what drivers search for', 'tick')])
    return slide(4, 'WORK CARRIED OUT', ['Rebuilt to be *found.*'], tk, 3, 'left')


def s5():
    tk = ticket('001', [('Road test result', 'Now findable by drivers next door', 'big'),
                        ('Google reviews', '4.6 stars · 178 reviews', 'print')],
                stamp_=('PASSED', GREEN, 58, 250, 690, -10))
    return slide(5, 'ROAD TEST', ['Findable by the', '*drivers next door.*'], tk, -3, 'right')


def s6():
    tk = ticket('001', [('Mechanic’s note', 'Great businesses don’t need fixing.', 'big'),
                        ('', 'They need finding.', 'big')])
    return slide(6, 'MECHANIC’S NOTE', ['Not a fix. A *find.*'], tk, 3, 'left')


def s7():
    tk = ticket('002', [('Customer', 'Your business', 'hand'), ('Complaint', '?', 'big'), ('Fault found', ' ', 'hand')])
    return slide(7, 'NEXT ON THE RAMP', ['Job ticket *No. 002.*'], tk, -3, 'right')


def s8():
    tk = ticket('002', [('Book in', 'Free diagnosis', 'big'),
                        ('We check', 'Your Google profile, website and local search', 'hand')])

    def cta(im):
        d = ImageDraw.Draw(im)
        f = PF('xb', 40)
        lab = 'Book your free diagnosis'
        tw = f.getlength(lab) / S
        bw, bh = tw + 140, 100
        x0, y0 = (W - bw) / 2 - 40, 1130
        lay = canvas(W, H)
        ImageDraw.Draw(lay).rounded_rectangle(P(x0, y0 + 10, x0 + bw, y0 + bh + 10), radius=50 * S, fill=(0, 0, 0, 110))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10 * S)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle(P(x0, y0, x0 + bw, y0 + bh), radius=50 * S, fill=INK)
        d.text(P(x0 + 48, y0 + bh / 2 + 1), lab, font=f, fill=LIME, anchor='lm')
        ax, ay = x0 + bw - 70, y0 + bh / 2
        d.line(P(ax, ay, ax + 30, ay), fill=LIME, width=6 * S)
        d.line(P(ax + 17, ay - 13, ax + 30, ay, ax + 17, ay + 13), fill=LIME, width=6 * S, joint='curve')
        d.rounded_rectangle(P(W / 2 - 290, y0 + bh + 24, W / 2 + 210, y0 + bh + 88), radius=14 * S, fill=(232, 231, 226, 235))
        d.text(P(W / 2 - 40, y0 + bh + 56), 'hulkmarketing.co.uk/audit/', font=PF('black', 34), fill=INK, anchor='mm')
    return slide(8, 'FREE DIAGNOSIS', ['Is your business', '*next on the ramp?*'], (tk[0].resize((int(tk[0].width * 0.68), int(tk[0].height * 0.68)), Image.LANCZOS), (tk[1][0] * 0.68, tk[1][1] * 0.68)), -3, 'right', cta)


SLIDES = [s1, s2, s3, s4, s5, s6, s7, s8]


def main():
    os.makedirs(OUT, exist_ok=True)
    which = [int(a) for a in sys.argv[1:]] or list(range(1, TOTAL + 1))
    for n in which:
        im = SLIDES[n - 1]().convert('RGB').resize((W, H), Image.LANCZOS)
        im.save(f'{OUT}/slide_{n:02d}.jpg', quality=93)
        print('slide', n, flush=True)
    files = [f'{OUT}/slide_{n:02d}.jpg' for n in range(1, TOTAL + 1)]
    if all(os.path.exists(f) for f in files):
        tw, th = 360, 450
        sheet = Image.new('RGB', (4 * tw + 5 * 16, 2 * th + 3 * 16), INK)
        for i, f in enumerate(files):
            r, c = divmod(i, 4)
            sheet.paste(Image.open(f).resize((tw, th), Image.LANCZOS), (16 + c * (tw + 16), 16 + r * (th + 16)))
        sheet.save(f'{OUT}/overview.jpg', quality=90)
        ims = [Image.open(f).convert('RGB') for f in files]
        ims[0].save(f'{OUT}/hulk_marketing_job_card.pdf', save_all=True, append_images=ims[1:], resolution=150, quality=95)
        print('overview + pdf')


if __name__ == '__main__':
    main()
