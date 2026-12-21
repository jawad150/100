"""Hulk Marketing carousel "The Job Card" - a real Hulk case study (Gladstone Garage, York), 8 slides, 1080x1350.
Every slide is a workshop job card on a garage workbench, filled in by hand in blue pen: complaint, vehicle details,
diagnosis, work carried out, road test, mechanic's notes, a blank job card for the reader, and the CTA. Oil
fingerprints, a rubber stamp, a chrome spanner, a pen and a car key on the bench.
Facts only from Hulk's own case study page (hulkmarketing.co.uk/portfolio/gladstone-garage/): trusted by MOD, BT,
N. Yorks Police, Yorkshire Water and Network Rail; RAC Approved, Good Garage Scheme; invisible to local search; local SEO
and a site rebuilt around MOT, service and repair; now findable by drivers next door; 4.6 stars from 178 Google reviews.
Client names are text only, no logos. -> reel/hulk_marketing/job_card/slide_01.jpg ... + overview + PDF"""
import os, sys, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, f'{ROOT}/pipeline_hulkcase')
sys.path.insert(0, f'{ROOT}/pipeline_ofkey')
sys.path.insert(0, f'{ROOT}/pipeline_hulkmot')
import real as R
from real import place, ink, paperize, blend, shadow, noise, fbm
import post_key as KEY
from post_mot import PF, TF, HF, P, canvas, spanner, oil_stain, S, W, H, INK, LIME, WHITE, RED, LOGO

OUT = f'{ROOT}/reel/hulk_marketing/job_card'
PENB = (24, 36, 104)
FORM = (52, 58, 66)
CARD = (247, 241, 220)
TOTAL = 8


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


def fingerprint(r=34, sd=1):
    n = int(r * 2.6 * S)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - n / 2
    q = np.hypot(xx / (r * S), yy / (r * 1.3 * S))
    ridge = 0.5 + 0.5 * np.sin(q * 34 + noise(n, n, 6 * S, 6 * S, sd) * 5)
    a = np.clip(1 - q, 0, 1) ** 0.6 * ridge * (0.5 + 0.5 * noise(n, n, 10 * S, 10 * S, sd + 1) + 0.5)
    rgba = np.zeros((n, n, 4), np.uint8)
    rgba[..., :3] = (30, 26, 22)
    rgba[..., 3] = np.clip(a * 120, 0, 255).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def stamp(text, col, size=64):
    f = PF('black', size)
    tw = f.getlength(text) / S
    w, h = tw + 56, size * 1.4
    im = Image.new('RGBA', (int((w + 12) * S), int((h + 12) * S)), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(6, 6, w + 6, h + 6), radius=14 * S, outline=col + (255,), width=7 * S)
    d.text(P(w / 2 + 6, h / 2 + 10), text, font=f, fill=col + (255,), anchor='mm')
    a = np.asarray(im).astype(np.float32)
    hh, ww = a.shape[:2]
    n = noise(hh, ww, 1 * S, 1 * S, len(text)) + 0.7 * fbm(hh, ww, 40 * S, len(text) + 3, 3)
    a[..., 3] *= np.clip(0.8 + n * 1.5, 0, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


# ------------------------------------------------------------------ the job card
def card(no, sections, w=660, h=780, extra=None):
    """sections: list of (title, rows); a row is (label, value, kind) with kind 'hand' | 'print' | 'tick' | 'big'"""
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rectangle(P(0, 0, w, h), fill=CARD)
    d.rectangle(P(0, 0, w, 104), fill=INK)
    lg = Image.open(LOGO).convert('RGBA')
    lw = 230
    lg = lg.resize((int(lw * S), int(lg.height * lw / lg.width * S)), Image.LANCZOS)
    im.alpha_composite(lg, (int(30 * S), int((52 - lg.height / S / 2) * S)))
    d.text(P(w - 30, 38), 'WORKSHOP JOB CARD', font=PF('black', 26), fill=LIME, anchor='rm')
    d.text(P(w - 30, 74), 'Hulk Marketing · local search repairs', font=PF('med', 15), fill=(196, 200, 206), anchor='rm')
    d.text(P(w - 30, 140), f'No. {no}', font=TF(34), fill=RED, anchor='rm')                 # printed serial
    d.text(P(30, 140), 'JOB CARD', font=PF('black', 22), fill=FORM, anchor='lm')
    y = 180
    for title, rows in sections:
        d.rectangle(P(30, y, w - 30, y + 38), fill=(64, 72, 80))
        d.text(P(44, y + 19), title, font=PF('black', 18), fill=WHITE, anchor='lm')
        y += 54
        for lab, val, kind in rows:
            if kind == 'tick':
                d.rectangle(P(40, y + 2, 76, y + 38), outline=FORM, width=2 * S)
                d.line(P(46, y + 20, 56, y + 32, 80, y - 2), fill=(30, 130, 60), width=int(5 * S), joint='curve')
                fv = HF(44, 680)
                for k, ln in enumerate(wrap(val, fv, w - 140)):
                    d.text(P(96, y + 22 + k * 48), ln, font=fv, fill=PENB, anchor='lm')
                y += 62 + 48 * (len(wrap(val, fv, w - 140)) - 1)
                continue
            if lab:
                d.text(P(40, y + 4), lab.upper(), font=PF('sb', 14), fill=FORM)
            if kind == 'print':
                fv = PF('bold', 26)
                for ln in wrap(val, fv, w - 100):
                    d.text(P(40, y + 26), ln, font=fv, fill=(40, 40, 46))
                    y += 36
                y += 26
            else:
                size = 52 if kind == 'big' else 42
                fv = HF(size, 690)
                lines = wrap(val, fv, w - 100)
                for k, ln in enumerate(lines):
                    yy = y + 24 + k * size * 1.12
                    d.line(P(40, yy + size * 0.95, w - 40, yy + size * 0.95), fill=(196, 188, 160), width=1 * S)
                    d.text(P(46 + (k % 2) * 3, yy - 4), ln, font=fv, fill=PENB)
                y += 24 + len(lines) * size * 1.12 + 22
        y += 10
    if extra:
        extra(im, w, h)
    im = paperize(im, 1.1, 0.07, 0.08, mott=0.06, soften=0.45)
    for (x, yy, r, sd) in ((w - 80, h - 90, 26, 3), (60, h - 50, 22, 7)):
        fp = fingerprint(r, sd)
        tmp = Image.new('RGBA', im.size, (0, 0, 0, 0))
        tmp.alpha_composite(fp.rotate(sd * 23, expand=False), (int(x * S - fp.width / 2), int(yy * S - fp.height / 2)))
        a = np.asarray(im).astype(np.float32)
        t = np.asarray(tmp).astype(np.float32)
        al = t[..., 3:4] / 255 * (a[..., 3:4] > 0)
        a[..., :3] = a[..., :3] * (1 - al) + a[..., :3] * (t[..., :3] / 255) * al
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    return im


def stamp_on(im, st, x, y, ang, op=0.88):
    tmp = Image.new('RGBA', im.size, (0, 0, 0, 0))
    r = st.rotate(ang, resample=Image.BICUBIC, expand=True)
    tmp.alpha_composite(r, (int(x * S - r.width / 2), int(y * S - r.height / 2)))
    a = np.asarray(im).astype(np.float32)
    t = np.asarray(tmp).astype(np.float32)
    al = t[..., 3:4] / 255 * op * (a[..., 3:4] > 0)
    a[..., :3] = a[..., :3] * (1 - al) + a[..., :3] * (t[..., :3] / 255) * al
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


# ------------------------------------------------------------------ the bench and the slide
def bench(sd):
    im = R.desk(W, H, 20 + sd, lamp=(0.5, 0.45))
    a = np.asarray(im).astype(np.float32)
    lum = a[..., :3].mean(2, keepdims=True)
    a[..., :3] = (a[..., :3] * 0.55 + lum * 0.45) * np.array([0.92, 0.94, 0.98], np.float32) * 0.9
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    rr = np.random.default_rng(sd)
    for _ in range(2):
        ink(im, oil_stain(rr.uniform(50, 90), int(rr.integers(1, 99))), rr.uniform(80, 1000), rr.uniform(900, 1300), 0, 0.75)
    return im


def chrome(im, n, label, title):
    d = ImageDraw.Draw(im)
    lg = Image.open(LOGO).convert('RGBA')
    lw = 180
    lg = lg.resize((int(lw * S), int(lg.height * lw / lg.width * S)), Image.LANCZOS)
    im.alpha_composite(lg, (int(44 * S), int(44 * S)))
    d.text(P(W - 44, 58), f'{n}/{TOTAL}', font=PF('bold', 24), fill=(236, 238, 240), anchor='ra')
    lay = canvas(W, 220)
    ld = ImageDraw.Draw(lay)
    ld.text(P(W / 2, 56), label, font=PF('black', 22), fill=(0, 0, 0, 200), anchor='mm')
    ld.text(P(W / 2, 124), title, font=PF('black', 54), fill=(0, 0, 0, 200), anchor='mm')
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(9 * S)), (0, int(80 * S)))
    d.text(P(W / 2, 138), label, font=PF('black', 22), fill=LIME, anchor='mm')
    d.text(P(W / 2, 204), title, font=PF('black', 54), fill=WHITE, anchor='mm')
    if n < TOTAL:
        d.text(P(W - 96, 1306), 'swipe', font=PF('sb', 26), fill=(236, 238, 240), anchor='rm')
        d.line(P(W - 84, 1306, W - 48, 1306), fill=LIME, width=5 * S)
        d.line(P(W - 62, 1294, W - 48, 1306, W - 62, 1318), fill=LIME, width=5 * S, joint='curve')


def slide(n, label, title, cd, props=('spanner', 'pen'), ang=-2.5, sd=0):
    im = bench(sd)
    if 'spanner' in props and 'key' not in props:
        place(im, spanner(520), 150, 1160, -62, lift=0.35)
    if 'key' in props:
        fob, fa = KEY.car_fob()
        place(im, fob, 120, 1220, -30, lift=0.3)
    cd = cd.resize((int(cd.width * 1.24), int(cd.height * 1.24)), Image.LANCZOS)
    place(im, cd, 540, 775, ang, lift=0.5)
    if 'pen' in props:
        place(im, R.pen(460), 1010, 640, 96, lift=0.25)
    im = R.finish(im, (0.5, 0.48))
    chrome(im, n, label, title)
    return im


# ------------------------------------------------------------------ slides
def s1():
    c = card('001', [('CUSTOMER', [('Name', 'Gladstone Garage, York', 'hand')]),
                     ('COMPLAINT', [('', 'Big companies trust us. Local drivers can’t find us.', 'big')])])
    d = ImageDraw.Draw(c)
    d.text(P(330, 700), 'Swipe to see the repair', font=HF(40, 700), fill=PENB, anchor='mm')
    return slide(1, 'A REAL HULK CASE STUDY', 'The Job Card', c, ('spanner', 'pen'), -2.5, 1)


def s2():
    c = card('001', [('VEHICLE DETAILS', [('Make', 'Independent garage, York', 'hand'),
                                          ('Trusted by', 'MOD · BT · North Yorkshire Police · Yorkshire Water · Network Rail', 'print'),
                                          ('Approvals', 'RAC Approved · Good Garage Scheme', 'print')]),
                     ('NOTES', [('', 'References most businesses would dream of.', 'hand')])])
    return slide(2, 'VEHICLE DETAILS', 'Trusted by big names', c, ('key', 'pen'), 2, 2)


def s3():
    c = card('001', [('DIAGNOSIS', [('Fault found', 'Invisible to local search', 'big'),
                                    ('Symptom', 'Drivers nearby searching for an MOT, service or repair could not find them.', 'hand')]),
                     ('NOTES', [('', 'All that trust, and nobody next door knew.', 'hand')])])
    c = stamp_on(c, stamp('FAULT FOUND', RED, 50), 420, 712, -8)
    return slide(3, 'DIAGNOSIS', 'Invisible next door', c, ('spanner',), -2, 3)


def s4():
    c = card('001', [('WORK CARRIED OUT BY HULK', [('', 'Local SEO for York', 'tick'),
                                                   ('', 'Website rebuilt around what drivers search for:', 'tick'),
                                                   ('', 'MOT', 'tick'), ('', 'Servicing', 'tick'), ('', 'Repairs', 'tick')])])
    return slide(4, 'WORK CARRIED OUT', 'Built to be found', c, ('pen', 'key'), 2.5, 4)


def s5():
    c = card('001', [('ROAD TEST', [('Result', 'Now findable by drivers next door', 'big'),
                                    ('Google reviews', '4.6 stars · 178 reviews', 'print')]),
                     ('NOTES', [('', 'The trust was always there. Now people can see it.', 'hand')])])
    c = stamp_on(c, stamp('PASSED', (30, 130, 60), 62), 470, 722, -10)
    return slide(5, 'ROAD TEST', 'Findable at last', c, ('spanner', 'pen'), -2, 5)


def s6():
    c = card('001', [('MECHANIC’S NOTES', [('', 'Great businesses don’t need fixing.', 'big'),
                                           ('', 'They need finding.', 'big')])])
    return slide(6, 'MECHANIC’S NOTES', 'The lesson', c, ('pen',), 1.5, 6)


def s7():
    c = card('002', [('CUSTOMER', [('Name', 'Your business', 'hand')]),
                     ('COMPLAINT', [('', '?', 'big')]),
                     ('DIAGNOSIS', [('Fault found', ' ', 'hand')])])
    return slide(7, 'NEXT ON THE RAMP', 'Job Card No. 002', c, ('spanner', 'key'), -2.5, 7)


def s8():
    def extra(im, w, h):
        d = ImageDraw.Draw(im)
        f = PF('xb', 40)
        lab = 'Book your free diagnosis'
        tw = f.getlength(lab) / S
        bw, bh = tw + 130, 96
        x0, y0 = (w - bw) / 2, 430
        d.rounded_rectangle(P(x0, y0, x0 + bw, y0 + bh), radius=48 * S, fill=LIME)
        d.text(P(x0 + 44, y0 + bh / 2 + 1), lab, font=f, fill=INK, anchor='lm')
        ax, ay = x0 + bw - 66, y0 + bh / 2
        d.line(P(ax, ay, ax + 28, ay), fill=INK, width=6 * S)
        d.line(P(ax + 16, ay - 12, ax + 28, ay, ax + 16, ay + 12), fill=INK, width=6 * S, joint='curve')
        d.text(P(w / 2, y0 + bh + 66), 'hulkmarketing.co.uk/audit/', font=PF('bold', 36), fill=INK, anchor='mm')
    c = card('002', [('BOOK IN', [('', 'We’ll check your Google profile, website and local search, for free.', 'hand')])],
             extra=extra)
    return slide(8, 'FREE DIAGNOSIS', 'Is your business next?', c, ('spanner', 'pen'), 2, 8)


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
