"""Hulk Marketing static post "Is your page a museum piece?" v2 - 1080x1350 (4:5).
Scene: ElevenLabs Seedream 5 Lite (workspace_hulkmuseum/img/museum.png, 106 credits): a night-time natural history
museum hall, a dusty old phone in a spotlit glass case, a T. rex behind, visitors at the velvet rope.
Built in code on top:
- the phone's dead screen replaced with a faded profile ("Last post: 14 months ago"), warped onto the screen
- a brass museum label card ("EXHIBIT 47 / The Forgotten Business Page")
- Hulk logo, bold white + lime headline, subline, lime CTA pill and the audit URL
-> reel/hulk_marketing/museum_piece/"""
import os, sys, json
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
WS = f'{ROOT}/workspace_hulkmuseum'
OUT = f'{ROOT}/reel/hulk_marketing/museum_piece'
FONTDIR = f'{ROOT}/workspace_sol/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
W, H, S = 1080, 1350, 2

INK = (16, 18, 21)
LIME = (157, 239, 105)
WHITE = (255, 255, 255)
OFF = (243, 245, 240)
SOFT = (201, 206, 211)
SLATE = (150, 156, 162)

# set after looking at the render (scaled-canvas coords, 1x): phone screen corners TL, TR, BR, BL
CFG = json.load(open(f'{WS}/cfg.json')) if os.path.exists(f'{WS}/cfg.json') else {}

_fc = {}


def F(w, size):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
    k = (w, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(f'{FONTDIR}/Poppins-{names[w]}.ttf', int(size * S))
    return _fc[k]


def P(*v):
    return [x * S for x in v]


def tw(t, f):
    return f.getlength(t) / S


def layer():
    return Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))


def comp(im, lay, blur=0):
    if blur:
        lay = lay.filter(ImageFilter.GaussianBlur(blur * S))
    im.alpha_composite(lay)


def photo():
    """crop the 16:9 render to a 4:5 band, scale to width, sit it at CFG top and extend the dark edges above/below"""
    src = Image.open(f'{WS}/img/museum.png').convert('RGB')
    x0, x1 = CFG.get('crop_x', (600, 1960))
    top = CFG.get('top', 150)
    sc = W / (x1 - x0)
    band = src.crop((x0, 0, x1, src.height)).resize((W, round(src.height * sc)), Image.LANCZOS)
    bh = band.height
    a = np.zeros((H, W, 3), np.float32)
    b = np.asarray(band, np.float32) / 255
    y1 = min(H, top + bh)
    a[top:y1] = b[:y1 - top]
    if top > 0:   # extend the top edge upward: blurred, fading to near black
        edge = cv2.GaussianBlur(b[:24].mean(0, keepdims=True).repeat(top, 0), (0, 0), 20)
        f = np.linspace(0.25, 1, top)[:, None, None]
        a[:top] = edge * f
        # blend the seam
        k = 40
        w8 = np.linspace(0, 1, k)[:, None, None]
        a[top:top + k] = a[top:top + k] * w8 + edge[-1:] * (1 - w8)
    if y1 < H:
        edge = b[-1:].repeat(H - y1, 0)
        a[y1:] = cv2.GaussianBlur(edge, (0, 0), 12) * np.linspace(1, 0.4, H - y1)[:, None, None]
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    topd = 1 - 0.6 * np.clip(1 - yy / 470, 0, 1) ** 1.2
    botd = 1 - 0.78 * np.clip((yy - CFG.get('dark_from', 1110)) / 200, 0, 1) ** 1.1
    a = np.clip(a * topd * botd, 0, 1)
    return Image.fromarray((a * 255).astype(np.uint8)).resize((W * S, H * S), Image.LANCZOS).convert('RGBA')


def screen_art(w=360, h=760):
    """the faded business profile shown on the dusty phone (generic, not a real app's interface)"""
    im = Image.new('RGB', (w, h), (214, 210, 202))
    d = ImageDraw.Draw(im)
    f = lambda wt, sz: ImageFont.truetype(f'{FONDIR_}/Poppins-{wt}.ttf', sz)
    d.ellipse([28, 70, 118, 160], fill=(186, 180, 168))
    d.text((136, 82), 'yourbusiness', font=f('SemiBold', 30), fill=(120, 116, 108))
    d.text((136, 122), '38 posts', font=f('Regular', 24), fill=(150, 146, 138))
    g = (w - 56 - 16) / 3
    tiles = [(204, 180, 160), (186, 196, 190), (210, 200, 176), (190, 182, 196), (200, 192, 170),
             (180, 194, 200), (206, 188, 176), (192, 200, 180), (198, 186, 190)]
    for i, col in enumerate(tiles):
        r, c = divmod(i, 3)
        x, y = 28 + c * (g + 8), 196 + r * (g + 8)
        d.rectangle([x, y, x + g, y + g], fill=col)
    by = 196 + 3 * (g + 8) + 22
    d.rounded_rectangle([28, by, w - 28, by + 110], radius=20, fill=(226, 222, 214))
    d.text((w / 2, by + 18), 'Last post', font=f('Medium', 24), fill=(130, 126, 118), anchor='ma')
    d.text((w / 2, by + 52), '14 months ago', font=f('Bold', 34), fill=(100, 96, 88), anchor='ma')
    a = np.asarray(im, np.float32) / 255
    rng = np.random.default_rng(5)
    a = a * 0.8 + 0.2 * np.array([0.6, 0.56, 0.5])                 # dusty film
    specks = (rng.random(a.shape[:2]) > 0.993).astype(np.float32)
    specks = cv2.GaussianBlur(specks, (0, 0), 1.1) * 2.5
    a = np.clip(a + specks[..., None] * 0.35, 0, 1)
    return a


FONDIR_ = FONTDIR


def put_screen(im):
    if 'screen' not in CFG:
        return
    q = np.float32(CFG['screen']) * S
    art = screen_art()
    h, w = art.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), q)
    base = np.asarray(im.convert('RGB'), np.float32) / 255
    warped = cv2.warpPerspective(art, M, (W * S, H * S), flags=cv2.INTER_CUBIC)
    mask = cv2.warpPerspective(np.ones((h, w), np.float32), M, (W * S, H * S), flags=cv2.INTER_LINEAR)
    mask = cv2.GaussianBlur(mask, (0, 0), 1.2)[..., None]
    # keep the photo's own light: multiply by its luminance so the spotlight and glass read through
    lum = cv2.GaussianBlur(base.mean(2), (0, 0), 6)[..., None]
    lit = warped * np.clip(0.55 + lum * 1.1, 0.5, 1.15) * CFG.get('screen_gain', 0.85)
    out = base * (1 - mask * 0.93) + lit * mask * 0.93
    im.paste(Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).convert('RGBA'))


def label(im):
    """museum label card on a brass stand, placed beside the rope"""
    if 'label' not in CFG:
        return
    x, y, w = CFG['label']
    h = CFG.get('label_h', 104)
    sh = layer()
    ImageDraw.Draw(sh).rounded_rectangle(P(x + 4, y + 10, x + w + 4, y + h + 10), radius=6 * S, fill=(0, 0, 0, 150))
    comp(im, sh, 8)
    hh, ww = int(h * S), int(w * S)
    t = np.linspace(0, 1, hh)[:, None]
    base = np.array((190, 150, 80), np.float32) * (1.0 - 0.38 * t) + np.array((255, 236, 190), np.float32) * (0.22 * np.exp(-((t - 0.22) / 0.12) ** 2))
    plate = Image.fromarray(np.repeat(np.clip(base, 0, 255)[:, None, :], ww, 1).astype(np.uint8)).convert('RGBA')
    m = Image.new('L', (ww, hh), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, ww - 1, hh - 1], radius=6 * S, fill=255)
    im.paste(plate, (int(x * S), int(y * S)), m)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(x + 6, y + 6, x + w - 6, y + h - 6), radius=4 * S, outline=(138, 104, 46), width=int(1.5 * S))
    ink = (48, 34, 14)
    cx = x + w / 2
    d.text(P(cx, y + 13), 'EXHIBIT 47', font=F('bold', 11), fill=ink, anchor='ma')
    d.text(P(cx, y + 29), 'The Forgotten Business Page', font=F('xb', 15), fill=ink, anchor='ma')
    d.line(P(cx - 60, y + 56, cx + 60, y + 56), fill=(138, 104, 46), width=int(1 * S))
    d.text(P(cx, y + 63), 'Last post: 14 months ago.', font=F('sb', 11.5), fill=ink, anchor='ma')
    d.text(P(cx, y + 79), 'Visitors assumed it had closed.', font=F('med', 11), fill=ink, anchor='ma')


def header(im):
    lg = Image.open(LOGO).convert('RGBA')
    lw = 300
    lg = lg.resize((int(lw * S), int(lg.height * lw / lg.width * S)), Image.LANCZOS)
    im.alpha_composite(lg, (int(56 * S), int(58 * S)))
    d = ImageDraw.Draw(im)
    tag = 'SOCIAL MEDIA'
    f = F('bold', 19)
    w = tw(tag, f) + 40
    d.rounded_rectangle(P(W - 56 - w, 52, W - 56, 94), radius=21 * S, outline=LIME, width=2 * S)
    d.text(P(W - 56 - w / 2, 73), tag, font=f, fill=LIME, anchor='mm')
    sh = layer()
    sd = ImageDraw.Draw(sh)
    f1 = F('black', 82)
    for txt, yy in (('Is your page', 138), ('a museum piece?', 234)):
        sd.text(P(W / 2, yy + 6), txt, font=f1, fill=(0, 0, 0, 170), anchor='ma')
    comp(im, sh, 10)
    d = ImageDraw.Draw(im)
    d.text(P(W / 2, 138), 'Is your page', font=f1, fill=WHITE, anchor='ma')
    d.text(P(W / 2, 234), 'a museum piece?', font=f1, fill=LIME, anchor='ma')
    f2 = F('med', 25)
    sh = layer()
    sd = ImageDraw.Draw(sh)
    for txt, yy in (('Customers check your page before they call.', 356), ('If it looks abandoned, they assume you are too.', 392)):
        sd.text(P(W / 2, yy + 3), txt, font=f2, fill=(0, 0, 0, 220), anchor='ma')
    comp(im, sh, 6)
    d = ImageDraw.Draw(im)
    d.text(P(W / 2, 356), 'Customers check your page before they call.', font=f2, fill=OFF, anchor='ma')
    d.text(P(W / 2, 392), 'If it looks abandoned, they assume you are too.', font=f2, fill=SOFT, anchor='ma')


def footer(im):
    d = ImageDraw.Draw(im)
    d = ImageDraw.Draw(im)
    label_ = 'Get your free audit'
    fb = F('xb', 30)
    w = 34 + tw(label_, fb) + 20 + 22 + 32
    x0, y0, h = W / 2 - w / 2, 1200, 72
    gl = layer()
    ImageDraw.Draw(gl).rounded_rectangle(P(x0 - 6, y0 - 6, x0 + w + 6, y0 + h + 6), radius=(h / 2 + 6) * S, fill=LIME + (90,))
    comp(im, gl, 16)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(P(x0, y0, x0 + w, y0 + h), radius=h / 2 * S, fill=LIME)
    d.text(P(x0 + 34, y0 + h / 2), label_, font=fb, fill=INK, anchor='lm')
    ax, ay = x0 + 34 + tw(label_, fb) + 20 + 11, y0 + h / 2
    d.line(P(ax - 13, ay + 9, ax + 9, ay - 13), fill=INK, width=int(3.6 * S))
    d.line(P(ax - 6, ay - 13, ax + 9, ay - 13, ax + 9, ay + 2), fill=INK, width=int(3.6 * S), joint='curve')
    d.text(P(W / 2, 1294), 'hulkmarketing.co.uk/audit/', font=F('sb', 20), fill=SLATE, anchor='ma')


def main():
    os.makedirs(OUT, exist_ok=True)
    im = photo()
    if '--plain' in sys.argv:
        im.convert('RGB').resize((W, H), Image.LANCZOS).save(f'{WS}/plain.jpg', quality=92)
        print('wrote plain')
        return
    put_screen(im)
    label(im)
    header(im)
    footer(im)
    out = im.convert('RGB').resize((W, H), Image.LANCZOS)
    out.save(f'{OUT}/post_1080x1350.png')
    out.save(f'{OUT}/post_1080x1350.jpg', quality=94)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
