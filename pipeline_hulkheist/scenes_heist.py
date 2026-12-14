"""Hulk Marketing reel "The Heist" - scene frames 1080x1920 (9:16).
Photoreal stills (ElevenLabs Seedream 5 Lite) in workspace_hulkheist/img/sN.png, graded, with heist-movie
titles in Poppins + Hulk lime. Scene 5 (montage) and scene 8 (end card) are built in code.
-> reel/hulk_marketing/the_heist/scenes/scene_0N.jpg + storyboard.jpg"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
IMG = f'{ROOT}/workspace_hulkheist/img'
OUT = f'{ROOT}/reel/hulk_marketing/the_heist/scenes'
FONTDIR = f'{ROOT}/workspace_sol/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
W, H, S = 1080, 1920, 2
INK = (16, 18, 21)
LIME = (157, 239, 105)
WHITE = (255, 255, 255)
SOFT = (205, 210, 214)
rng = np.random.default_rng(3)
_fc = {}


def F(w, size):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
    k = (w, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(f'{FONTDIR}/Poppins-{names[w]}.ttf', int(size * S))
    return _fc[k]


def tw(t, f, track=0):
    return f.getlength(t) / S + track * max(len(t) - 1, 0)


def text(d, x, y, t, f, fill, track=0, anchor='l'):
    """draw tracked text; x is left / centre / right edge per anchor (1x units), y is top"""
    w = tw(t, f, track)
    x0 = {'l': x, 'm': x - w / 2, 'r': x - w}[anchor]
    if not track:
        d.text((x0 * S, y * S), t, font=f, fill=fill)
        return w
    for ch in t:
        d.text((x0 * S, y * S), ch, font=f, fill=fill)
        x0 += f.getlength(ch) / S + track
    return w


def shadow_text(im, x, y, t, f, fill, track=0, anchor='l', blur=10, alpha=150):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    text(ImageDraw.Draw(lay), x, y + 3, t, f, (0, 0, 0, alpha), track, anchor)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)))
    text(ImageDraw.Draw(im), x, y, t, f, fill, track, anchor)


def cover(path, focus=0.5):
    src = Image.open(path).convert('RGB')
    sw, sh = src.size
    sc = max(W * S / sw, H * S / sh)
    src = src.resize((int(sw * sc + .5), int(sh * sc + .5)), Image.LANCZOS)
    x = (src.width - W * S) // 2
    y = int((src.height - H * S) * focus)
    return src.crop((x, y, x + W * S, y + H * S))


def grade(im, top=0.0, bottom=0.65, vig=0.45):
    a = np.asarray(im).astype(np.float32) / 255
    a = a * 0.94 + 0.02                                       # lift blacks a touch
    yy = np.linspace(0, 1, a.shape[0])[:, None, None]
    xx = np.linspace(-1, 1, a.shape[1])[None, :, None]
    g = 1 - bottom * np.clip((yy - 0.52) / 0.48, 0, 1) ** 1.4  # bottom gradient for titles
    g = g * (1 - top * np.clip((0.30 - yy) / 0.30, 0, 1) ** 1.2)
    g = g * (1 - vig * np.clip((xx ** 2 + ((yy - 0.45) * 1.3) ** 2) - 0.35, 0, 1))
    a = a * g
    a += rng.normal(0, 0.018, a.shape[:2])[..., None]          # film grain
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert('RGBA')


def logo(im, x=56, y=96, w=210):
    lg = Image.open(LOGO).convert('RGBA')
    lg = lg.resize((int(w * S), int(lg.height * w / lg.width * S)), Image.LANCZOS)
    im.alpha_composite(lg, (int(x * S), int(y * S)))


def scene_tag(im, n):
    d = ImageDraw.Draw(im)
    text(d, W - 56, 110, f'SCENE {n:02d}', F('sb', 20), (255, 255, 255, 190), track=4, anchor='r')


def scene1():
    im = grade(cover(f'{IMG}/s1.png'), top=0.6, bottom=0.45)
    logo(im); scene_tag(im, 1)
    shadow_text(im, W / 2, 250, 'THE TARGET:', F('xb', 46), WHITE, track=6, anchor='m')
    shadow_text(im, W / 2, 310, '500 CUSTOMERS.', F('black', 104), LIME, anchor='m')
    shadow_text(im, W / 2, 460, 'The chain café had them.', F('sb', 42), WHITE, anchor='m')
    shadow_text(im, W / 2, 516, 'We wanted them back.', F('sb', 42), WHITE, anchor='m')
    return im


CREW = {
    2: ('THE EYE', 'PHOTOGRAPHER', 'Makes your work look', 'as good as it is.'),
    3: ('THE VOICE', 'COPYWRITER', 'Turns “we’re open” into', 'a reason to come in.'),
    4: ('THE MAP', 'GOOGLE & SEO', 'Puts you on the map.', 'Literally.'),
}


def crew(n):
    name, role, l1, l2 = CREW[n]
    im = grade(cover(f'{IMG}/s{n}.png', 0.4), top=0.35, bottom=0.8)
    # freeze-frame flash: slight desaturation + cool tint
    a = np.asarray(im).astype(np.float32)
    lum = a[..., :3].mean(axis=2, keepdims=True)
    a[..., :3] = a[..., :3] * 0.75 + lum * 0.25
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    logo(im); scene_tag(im, n)
    d = ImageDraw.Draw(im)
    text(d, 72, 1150, f'CREW MEMBER 0{n - 1}', F('sb', 24), LIME, track=6)
    fn = F('black', 128)
    wn = tw(name, fn)
    d.rectangle([60 * S, 1196 * S, (60 + wn + 36) * S, 1352 * S], fill=LIME)
    text(d, 78, 1196, name, fn, INK)
    text(d, 72, 1384, role, F('xb', 40), WHITE, track=8)
    shadow_text(im, 72, 1446, l1, F('med', 40), SOFT)
    shadow_text(im, 72, 1498, l2, F('med', 40), SOFT)
    return im


def scene5():
    """montage: the plan in action, three strips cut from the crew stills"""
    im = Image.new('RGBA', (W * S, H * S), INK + (255,))
    labels = [('SHOOT.', 2, 0.30), ('WRITE.', 3, 0.30), ('PIN.', 4, 0.30)]
    sh = 530
    y = 226
    for i, (lab, n, foc) in enumerate(labels):
        src = Image.open(f'{IMG}/s{n}.png').convert('RGB')
        sc = W * S / src.width
        src = src.resize((W * S, int(src.height * sc)), Image.LANCZOS)
        cy = int(src.height * foc)
        strip = src.crop((0, cy - sh * S // 2, W * S, cy + sh * S // 2))
        strip = grade(strip, bottom=0.55, vig=0.2)
        im.alpha_composite(strip, (0, int(y * S)))
        d = ImageDraw.Draw(im)
        text(d, 64, y + sh - 120, lab, F('black', 84), LIME if i == 1 else WHITE)
        text(d, W - 64, y + 30, f'0{i + 1}', F('sb', 22), (255, 255, 255, 170), track=4, anchor='r')
        y += sh + 14
    logo(im, y=96); scene_tag(im, 5)
    d = ImageDraw.Draw(im)
    text(d, W / 2, 166, 'THE PLAN IN ACTION', F('sb', 24), LIME, track=8, anchor='m')
    return im


def scene6():
    im = grade(cover(f'{IMG}/s5.png'), top=0.7, bottom=0.55)
    logo(im); scene_tag(im, 6)
    shadow_text(im, W / 2, 250, 'DAY 90.', F('black', 150), WHITE, anchor='m', blur=16, alpha=190)
    f = F('sb', 44)
    t = 'They found the little café.'
    pw = tw(t, f) + 56
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([(W - pw) / 2 * S, 440 * S, (W + pw) / 2 * S, 516 * S], radius=38 * S, fill=INK + (225,))
    text(d, W / 2, 448, t, f, LIME, anchor='m')
    return im


def scene7():
    im = grade(cover(f'{IMG}/s6.png', 0.45), top=0.75, bottom=0.35)
    logo(im); scene_tag(im, 7)
    shadow_text(im, W / 2, 236, 'We don’t steal customers.', F('xb', 58), WHITE, anchor='m', blur=14, alpha=200)
    shadow_text(im, W / 2, 322, 'We just make sure', F('black', 70), LIME, anchor='m', blur=14, alpha=200)
    shadow_text(im, W / 2, 408, 'they find you.', F('black', 70), LIME, anchor='m', blur=14, alpha=200)
    return im


def scene8():
    im = Image.new('RGBA', (W * S, H * S), INK + (255,))
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:H * S, 0:W * S]
    glow = np.exp(-(((xx - W * S / 2) / (W * S * 0.6)) ** 2 + ((yy - H * S * 0.42) / (H * S * 0.35)) ** 2))
    a[..., :3] += glow[..., None] * np.array([20, 40, 18])
    a[..., :3] += rng.normal(0, 3, a.shape[:2])[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
    logo(im, x=(W - 380) / 2, y=560, w=380)
    d = ImageDraw.Draw(im)
    text(d, W / 2, 740, 'WANT A CREW LIKE THIS?', F('sb', 28), LIME, track=8, anchor='m')
    text(d, W / 2, 800, 'Let’s plan', F('black', 92), WHITE, anchor='m')
    text(d, W / 2, 910, 'your heist.', F('black', 92), LIME, anchor='m')
    f = F('xb', 40)
    lab = 'Get your free audit'
    pw = tw(lab, f) + 64 + 120
    x0 = (W - pw) / 2
    d.rounded_rectangle([x0 * S, 1090 * S, (x0 + pw) * S, 1186 * S], radius=48 * S, fill=LIME)
    text(d, x0 + 60, 1112, lab, f, INK)
    ax, ay = x0 + pw - 82, 1138
    d.line([(ax * S, ay * S), ((ax + 34) * S, ay * S)], fill=INK, width=7 * S)
    d.line([((ax + 20) * S, (ay - 14) * S), ((ax + 34) * S, ay * S), ((ax + 20) * S, (ay + 14) * S)], fill=INK, width=7 * S)
    text(d, W / 2, 1222, 'hulkmarketing.co.uk/audit/', F('med', 32), SOFT, anchor='m')
    scene_tag(im, 8)
    return im


SCENES = {1: scene1, 2: lambda: crew(2), 3: lambda: crew(3), 4: lambda: crew(4),
          5: scene5, 6: scene6, 7: scene7, 8: scene8}


def save(n, im):
    out = im.convert('RGB').resize((W, H), Image.LANCZOS)
    out.save(f'{OUT}/scene_{n:02d}.jpg', quality=92)
    return out


def storyboard(frames):
    tw_, th = 360, 640
    pad = 24
    sheet = Image.new('RGB', (pad + 4 * (tw_ + pad), pad + 2 * (th + pad)), INK)
    for i, (n, fr) in enumerate(sorted(frames.items())):
        r, c = divmod(i, 4)
        sheet.paste(fr.resize((tw_, th), Image.LANCZOS), (pad + c * (tw_ + pad), pad + r * (th + pad)))
    sheet.save(f'{OUT}/../storyboard.jpg', quality=90)


def main():
    os.makedirs(OUT, exist_ok=True)
    which = [int(a) for a in sys.argv[1:]] or list(SCENES)
    frames = {}
    for n in which:
        if n in (1, 2, 3, 4, 5, 6, 7) and not os.path.exists(f'{IMG}/s{ {5: 2, 6: 5, 7: 6}.get(n, n)}.png'):
            print('skip', n, '(photo missing)'); continue
        frames[n] = save(n, SCENES[n]())
        print('scene', n)
    if len(frames) == len(SCENES):
        storyboard(frames)
        print('storyboard')


if __name__ == '__main__':
    main()
