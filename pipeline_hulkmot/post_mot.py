"""Hulk Marketing static post "The Business MOT" - 1080x1350 (4:5), drawn in code (no credits).
A scuffed garage workbench under a work lamp: a clipboard holding a Hulk-branded "Business MOT Test" refusal sheet
(not a copy of any official form: no government names, crests or form numbers). Four reasons for failure ticked
in red, advisory notes in the tester's handwriting, a red FAIL rubber stamp, a chrome spanner and a pen.
Headline "Your business has failed its MOT." and the CTA "Book your free business MOT" + hulkmarketing.co.uk/audit/.
-> reel/hulk_marketing/business_mot/hulk_marketing_business_mot.jpg/.png"""
import os, sys, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, f'{ROOT}/pipeline_hulkcase')
sys.path.insert(0, f'{ROOT}/pipeline_ofkey')
import real as R
from real import place, ink, paperize, blend, shadow, noise, fbm
from post_key import shade, bevel_height, mask_from

S = R.S
W, H = 1080, 1350
POP = f'{ROOT}/workspace_sol/fonts/Poppins-{{}}.ttf'
TYPE = f'{ROOT}/workspace_hulkcase/fonts/SpecialElite.ttf'
HAND = f'{ROOT}/workspace_ofcal/fonts/Caveat.ttf'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
OUT = f'{ROOT}/reel/hulk_marketing/business_mot'
INK, LIME, WHITE = (16, 18, 21), (157, 239, 105), (255, 255, 255)
RED = (196, 30, 36)
FORM = (36, 84, 70)            # the form's printed green ink
TYPEC = (34, 32, 36)
PENB = (24, 36, 96)


def PF(w, s):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
    return ImageFont.truetype(POP.format(names[w]), int(s * S))


def TF(s):
    return ImageFont.truetype(TYPE, int(s * S))


def HF(s, wght=650):
    f = ImageFont.truetype(HAND, int(s * S))
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def P(*v):
    return [x * S for x in v]


def canvas(w, h):
    return Image.new('RGBA', (int(w * S), int(h * S)), (0, 0, 0, 0))


# ------------------------------------------------------------------ the sheet
def x_box(d, x, y, s=30):
    d.rectangle(P(x, y, x + s, y + s), outline=FORM, width=2 * S)
    for (a, b) in (((x + 5, y + 4), (x + s - 3, y + s - 5)), ((x + s - 4, y + 3), (x + 4, y + s - 3))):
        d.line(P(*a, *b), fill=RED, width=int(4.5 * S))


def sheet(w=640, h=860):
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    d.rectangle(P(0, 0, w, h), fill=(240, 246, 238))                     # pale mint form paper
    # header
    d.rectangle(P(0, 0, w, 96), fill=INK)
    lg = Image.open(LOGO).convert('RGBA')
    lw = 210
    lg = lg.resize((int(lw * S), int(lg.height * lw / lg.width * S)), Image.LANCZOS)
    im.alpha_composite(lg, (int(28 * S), int((48 - lg.height / S / 2) * S)))
    d.text(P(w - 28, 34), 'BUSINESS MOT TEST', font=PF('black', 26), fill=LIME, anchor='rm')
    d.text(P(w - 28, 68), 'Hulk Marketing Testing Station', font=PF('med', 15), fill=(200, 206, 210), anchor='rm')
    d.text(P(28, 130), 'Refusal of a business MOT certificate', font=PF('bold', 24), fill=FORM, anchor='lm')
    d.line(P(28, 152, w - 28, 152), fill=FORM, width=2 * S)
    # fields
    fields = [('Business', 'Your business'), ('Test date', '19 / 12 / 2026'),
              ('Make', 'Local business'), ('Model', 'Google listing'),
              ('Monthly searches', '2,400'), ('Tester', 'Hulk Marketing')]
    cw = (w - 56) / 2
    for i, (lab, val) in enumerate(fields):
        c, r = i % 2, i // 2
        x0, y0 = 28 + c * cw, 166 + r * 62
        d.rectangle(P(x0, y0, x0 + cw - 8, y0 + 54), outline=(150, 176, 164), width=1 * S)
        d.text(P(x0 + 10, y0 + 6), lab.upper(), font=PF('sb', 12), fill=FORM)
        d.text(P(x0 + 10, y0 + 24), val, font=TF(21), fill=TYPEC)
    # reasons for failure
    y = 368
    d.rectangle(P(28, y, w - 28, y + 38), fill=RED)
    d.text(P(42, y + 19), 'REASONS FOR FAILURE', font=PF('black', 20), fill=WHITE, anchor='lm')
    items = [('Google profile', 'Photos worn and out of date'), ('Reviews', '14 left unanswered'),
             ('Opening hours', 'Incorrect'), ('Website speed', 'Dangerously slow (9.2 s)')]
    y += 54
    for lab, val in items:
        x_box(d, 34, y + 4)
        d.text(P(82, y + 2), lab, font=PF('bold', 22), fill=TYPEC)
        d.text(P(82, y + 32), val, font=TF(20), fill=(70, 66, 70))
        d.line(P(82, y + 62, w - 28, y + 62), fill=(196, 212, 204), width=1 * S)
        y += 64
    # advisory notes
    y += 12
    d.text(P(28, y), 'ADVISORY NOTES', font=PF('black', 18), fill=FORM)
    for k in range(2):
        d.line(P(28, y + 66 + k * 44, w - 28, y + 66 + k * 44), fill=(170, 196, 186), width=1 * S)
    d.text(P(40, y + 60), 'Customers are driving past.', font=HF(40, 680), fill=PENB, anchor='ls')
    d.text(P(40, y + 104), 'Fix before it gets worse.', font=HF(40, 680), fill=PENB, anchor='ls')
    # tester signature
    yy = h - 40
    d.text(P(28, yy - 6), 'Tester signature', font=PF('sb', 12), fill=FORM, anchor='ls')
    pts = [(200 + t * 2.2, yy - 14 + 9 * math.sin(t / 5.0) - 6 * math.sin(t / 2.1)) for t in range(0, 90)]
    d.line(P(*sum(pts, ())), fill=PENB, width=int(2.4 * S), joint='curve')
    d.line(P(28, yy, w - 28, yy), fill=(170, 196, 186), width=1 * S)
    return paperize(im, 1.0, 0.07, 0.06, soften=0.45)


def fail_stamp(size=150):
    f = PF('black', size)
    tw = f.getlength('FAIL') / S
    w, h = tw + 70, size * 1.35
    im = Image.new('RGBA', (int((w + 12) * S), int((h + 12) * S)), (255, 255, 255, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(6, 6, w + 6, h + 6), radius=18 * S, outline=RED + (255,), width=10 * S)
    d.rounded_rectangle(P(20, 20, w - 8, h - 8), radius=10 * S, outline=RED + (255,), width=3 * S)
    d.text(P(w / 2 + 6, h / 2 + 12), 'FAIL', font=f, fill=RED + (255,), anchor='mm')
    a = np.asarray(im).astype(np.float32)
    hh, ww = a.shape[:2]
    n = noise(hh, ww, 1 * S, 1 * S, 81) + 0.7 * fbm(hh, ww, 50 * S, 82, 3)
    a[..., 3] *= np.clip(0.80 + n * 1.5, 0, 1)
    a[..., 3] *= np.clip(0.6 + np.linspace(0.25, 1, hh)[:, None] * 0.5, 0, 1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


def clipboard(w=700, h=930):
    W_, H_ = int(w * S), int(h * S)
    m = mask_from(lambda d: d.rounded_rectangle(P(0, 0, w, h), radius=22 * S, fill=255), w, h)
    fib = noise(H_, W_, 1 * S, 1 * S, 91) * 0.06 + fbm(H_, W_, 120 * S, 92, 3) * 0.12
    base = np.array([118, 82, 52], np.float32) * (1 + fib)[..., None]
    hgt = bevel_height(m, 6 * S)
    gy, gx = np.gradient(cv2.GaussianBlur(hgt, (0, 0), 1 * S))
    lit = np.clip(0.86 - gx * 3 - gy * 4, 0.5, 1.2)
    col = base * lit[..., None]
    return Image.fromarray(np.dstack([np.clip(col, 0, 255), m * 255]).astype(np.uint8), 'RGBA')


def clip_metal(w=300, h=120):
    def dr(d):
        d.rounded_rectangle(P(0, 30, w, h), radius=18 * S, fill=255)
        d.rounded_rectangle(P(w / 2 - 70, 0, w / 2 + 70, 60), radius=24 * S, fill=255)
        d.ellipse(P(w / 2 - 22, 10, w / 2 + 22, 44), fill=0)
    m = mask_from(dr, w, h)
    hgt = bevel_height(m, 9 * S) * 1.2
    rr = np.zeros_like(m)
    cv2.line(rr, (int(20 * S), int(96 * S)), (int((w - 20) * S), int(96 * S)), 1.0, int(5 * S))
    hgt -= cv2.GaussianBlur(rr, (0, 0), 2 * S) * 0.5
    return Image.fromarray(shade(m, hgt, (196, 200, 208), 1.0, 70, k=2.2, sd=93), 'RGBA')


def spanner(L=560):
    w, h = L, 130

    def dr(d):
        d.rounded_rectangle(P(70, 47, L - 80, 83), radius=16 * S, fill=255)
        d.ellipse(P(10, 10, 120, 120), fill=255)                         # ring end
        d.ellipse(P(L - 140, 5, L - 10, 125), fill=255)                  # open jaw
    m = mask_from(dr, w, h)
    hx = np.zeros_like(m)
    cx, cy, r = 65 * S, 65 * S, 30 * S
    pts = np.array([(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], np.int32)
    cv2.fillPoly(hx, [pts], 1.0)                                         # 12-point ring hole
    jaw = np.zeros_like(m)
    cv2.rectangle(jaw, (int((L - 78) * S), int(43 * S)), (int(L * S), int(87 * S)), 1.0, -1)
    m = np.clip(m - hx - jaw, 0, 1)
    m = cv2.GaussianBlur(m, (0, 0), 0.6 * S)
    hgt = bevel_height(m, 8 * S) * 1.3
    return Image.fromarray(shade(m, hgt, (206, 210, 218), 1.0, 80, k=2.4, sd=95), 'RGBA')


def oil_stain(R_=90, sd=7):
    n = int((R_ + 30) * 2 * S)
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) - n / 2
    rr = np.hypot(xx, yy) / S + noise(n, n, 22 * S, 22 * S, sd) * 26
    a = np.clip((R_ - rr) / 30, 0, 1) * 0.55 + np.exp(-((rr - R_) / 4) ** 2) * 0.25
    rgba = np.zeros((n, n, 4), np.uint8)
    rgba[..., :3] = (20, 14, 10)
    rgba[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def headline(im):
    d = ImageDraw.Draw(im)
    lay = canvas(W, 300)
    ld = ImageDraw.Draw(lay)
    ld.text(P(W / 2, 70), 'Your business has', font=PF('black', 62), fill=(0, 0, 0, 200), anchor='mm')
    ld.text(P(W / 2, 150), 'failed its MOT.', font=PF('black', 80), fill=(0, 0, 0, 200), anchor='mm')
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10 * S)), (0, int(10 * S)))
    d.text(P(W / 2, 74), 'Your business has', font=PF('black', 62), fill=WHITE, anchor='mm')
    d.text(P(W / 2, 154), 'failed its MOT.', font=PF('black', 80), fill=LIME, anchor='mm')


def cta(im):
    d = ImageDraw.Draw(im)
    f = PF('xb', 38)
    lab = 'Book your free business MOT'
    tw = f.getlength(lab) / S
    bw, bh = tw + 140, 92
    x0, y0 = (W - bw) / 2, 1196
    lay = canvas(W, H)
    ImageDraw.Draw(lay).rounded_rectangle(P(x0, y0 + 10, x0 + bw, y0 + bh + 10), radius=46 * S, fill=(0, 0, 0, 170))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(12 * S)))
    d.rounded_rectangle(P(x0, y0, x0 + bw, y0 + bh), radius=46 * S, fill=LIME)
    d.text(P(x0 + 46, y0 + bh / 2 + 1), lab, font=f, fill=INK, anchor='lm')
    ax, ay = x0 + bw - 70, y0 + bh / 2
    d.line(P(ax, ay, ax + 30, ay), fill=INK, width=6 * S)
    d.line(P(ax + 17, ay - 13, ax + 30, ay, ax + 17, ay + 13), fill=INK, width=6 * S, joint='curve')
    lay = canvas(W, 80)
    ImageDraw.Draw(lay).text(P(W / 2, 40), 'hulkmarketing.co.uk/audit/', font=PF('bold', 34), fill=(0, 0, 0, 220), anchor='mm')
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6 * S)), (0, int(1272 * S)))
    d.text(P(W / 2, 1310), 'hulkmarketing.co.uk/audit/', font=PF('bold', 34), fill=WHITE, anchor='mm')


def main():
    os.makedirs(OUT, exist_ok=True)
    im = R.desk(W, H, 11, lamp=(0.5, 0.42))
    a = np.asarray(im).astype(np.float32)                     # garage bench: cooler and greyer than the study desk
    lum = a[..., :3].mean(2, keepdims=True)
    a[..., :3] = (a[..., :3] * 0.55 + lum * 0.45) * np.array([0.92, 0.94, 0.98], np.float32) * 0.92
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    for (x, y, r, s_) in ((180, 1120, 80, 3), (930, 340, 60, 5)):
        ink(im, oil_stain(r, s_), x, y, 0, 0.8)
    place(im, spanner(560), 900, 1060, 62, lift=0.35)
    cb = clipboard(700, 1006)
    sh = sheet(640, 880)
    R.shadow(cb, np.asarray(sh)[..., 3].astype(np.float32) / 255, 32 * S, 99 * S, 2 * S, 0.35)
    cb.alpha_composite(sh, (int(30 * S), int(96 * S)))
    stamp = fail_stamp(140)
    tmp = Image.new('RGBA', cb.size, (0, 0, 0, 0))
    r_ = stamp.rotate(-13, resample=Image.BICUBIC, expand=True)
    tmp.alpha_composite(r_, (int((520 - r_.width / S / 2) * S), int((690 - r_.height / S / 2) * S)))
    arr = np.asarray(cb).astype(np.float32)
    t = np.asarray(tmp).astype(np.float32)
    al = t[..., 3:4] / 255 * 0.88
    arr[..., :3] = arr[..., :3] * (1 - al) + arr[..., :3] * (t[..., :3] / 255) * al
    cb = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
    cm = clip_metal(300, 120)
    R.shadow(cb, np.asarray(cm)[..., 3].astype(np.float32) / 255, 204 * S, 8 * S, 4 * S, 0.5)
    cb.alpha_composite(cm, (int(200 * S), 0))
    cb = cb.resize((int(cb.width * 0.9), int(cb.height * 0.9)), Image.LANCZOS)
    place(im, cb, 520, 712, -3, lift=0.6)
    place(im, R.pen(470), 960, 640, 100, lift=0.25)
    im = R.finish(im, (0.5, 0.45))
    headline(im)
    cta(im)
    out = im.convert('RGB').resize((W, H), Image.LANCZOS)
    out.save(f'{OUT}/hulk_marketing_business_mot.jpg', quality=94)
    out.save(f'{OUT}/hulk_marketing_business_mot.png')
    print('saved')


if __name__ == '__main__':
    main()
