"""Hulk Marketing static "The Eye Test", 3D - the 2D layer over the Blender render (render_eye3d.py).
Logo top left, a centred two-line headline in the dark space above the podium, a small CTA and the address on the
floor below it. Calm hierarchy: the 3D chart is the hero; the type stays small and quiet.
-> reel/hulk_marketing/the_eye_test/hulk_the_eye_test_3d.jpg/.png"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SRC = f'{ROOT}/workspace_hulkeye/eye3d.png'
OUT = f'{ROOT}/reel/hulk_marketing/the_eye_test'
FD = f'{ROOT}/workspace_sol/fonts'
LOGO = f'{ROOT}/workspace_tarot/web/hulk-marketing-logo.png'
INK, LIME, WHITE = (16, 18, 21), (157, 239, 105), (255, 255, 255)
S = 2


def PF(w, s):
    names = {'black': 'Black', 'xb': 'ExtraBold', 'bold': 'Bold', 'sb': 'SemiBold', 'med': 'Medium', 'reg': 'Regular'}
    return ImageFont.truetype(f'{FD}/Poppins-{names[w]}.ttf', int(s * S))


def main():
    os.makedirs(OUT, exist_ok=True)
    base = Image.open(SRC).convert('RGB').resize((1080 * S, 1350 * S), Image.LANCZOS).convert('RGBA')
    W, H = base.size
    d = ImageDraw.Draw(base)
    lg = Image.open(LOGO).convert('RGBA')
    lw = 160 * S
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    base.alpha_composite(lg, (int(W / 2 - lw / 2), 62 * S))
    f = PF('bold', 54)
    d.text((W / 2, 196 * S), 'If they can’t see you,', font=f, fill=WHITE, anchor='ms')
    d.text((W / 2, 262 * S), 'they can’t choose you.', font=f, fill=LIME, anchor='ms')
    d.text((W / 2, 306 * S), 'Get your business off page 2 of Google.', font=PF('reg', 23), fill=(176, 182, 186), anchor='ms')
    bf = PF('sb', 23)
    lab = 'Book your free audit'
    tw = bf.getlength(lab)
    bw, bh = int(tw + 88 * S), 56 * S
    url = 'hulkmarketing.co.uk/audit/'
    uf = PF('med', 21)
    by = 1262 * S
    bx = 560 * S                                            # the button sits right of the magnifier's handle
    d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=bh // 2, fill=LIME)
    d.text((bx + 30 * S, by + bh / 2), lab, font=bf, fill=INK, anchor='lm')
    ax, ay = bx + 30 * S + tw + 16 * S, by + bh / 2
    d.line((ax, ay, ax + 20 * S, ay), fill=INK, width=4 * S)
    d.line((ax + 11 * S, ay - 8 * S, ax + 20 * S, ay, ax + 11 * S, ay + 8 * S), fill=INK, width=4 * S, joint='curve')
    d.text((452 * S, by + bh / 2), url, font=uf, fill=(196, 200, 204), anchor='rm')   # and the address left of it
    out = base.convert('RGB').resize((1080, 1350), Image.LANCZOS)
    out.save(f'{OUT}/hulk_the_eye_test_3d.jpg', quality=95)
    out.save(f'{OUT}/hulk_the_eye_test_3d.png')
    print('saved')


if __name__ == '__main__':
    main()
