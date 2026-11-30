"""Organic Fostering static post "Your spare room could be someone's safe place" - 1080x1350 (4:5).
Idea from the user's references (a 3D miniature under a pendant spotlight, a 3D object holding the story, one bold
headline and one call to action): a dollhouse-style miniature home on plum where only the spare bedroom glows.
3D scene: ElevenLabs Seedream 5 Pro (AI illustration) -> workspace_spare/img/scene.png.
OF brand: Nunito, plum ground, white logo on plum, orange accent, magenta call to action, "Start your enquiry",
no exclamation marks or em dashes. -> reel/organic_fostering/your_spare_room/post_1080x1350.jpg/.png"""
import os, sys, importlib.util
import numpy as np
import cv2
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
_s = importlib.util.spec_from_file_location('ct', os.path.join(ROOT, 'pipeline_trends', 'carousel_trends.py'))
CT = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CT)
for w in (400, 700, 800, 900):
    CT.FONTS[f'n{w}'] = f'{ROOT}/workspace_sol/fonts/Nunito-{w}.ttf'
text, paste, put, rrect, lines, hx = CT.text, CT.paste, CT.put, CT.rrect, CT.lines, CT.hx
W, H = 1080, 1350
WS = f'{ROOT}/workspace_spare'
OUT = f'{ROOT}/reel/organic_fostering/your_spare_room'
os.makedirs(OUT, exist_ok=True)
PLUM, MAG, ORANGE, GREEN = hx('#5B174F'), hx('#B7006E'), hx('#FF6411'), hx('#61A80A')
IVORY, BLUSH, PEACH, WHITE = hx('#FCF8F5'), hx('#F6EAF3'), hx('#FFD4BA'), hx('#FFFFFF')
SCENE = sys.argv[1] if len(sys.argv) > 1 else f'{WS}/img/scene.png'


def logo_white(width):
    lg = cv2.imread(f'{ROOT}/workspace_three/web/logo.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    lg = cv2.resize(lg, (width, int(lg.shape[0] * width / lg.shape[1])), interpolation=cv2.INTER_AREA)
    return np.dstack([np.ones(lg.shape[:2] + (3,), np.float32), lg[..., 3]])


def shade(c, y0, y1, strength):
    """Deepen the plum towards the bottom so the type sits on a calm ground."""
    t = np.clip((np.arange(H, dtype=np.float32) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]
    t = t * t * (3 - 2 * t) * strength
    deep = hx('#2E0B28')
    return c * (1 - t) + deep * t


def compose(L):
    sc = Image.open(SCENE).convert('RGB').resize((W, H), Image.LANCZOS)
    a = np.asarray(sc, np.float32) / 255
    up = L['shift']                                       # lift the scene, then extend the floor downwards
    c = np.empty_like(a)
    c[:H - up] = a[up:]
    floor = a[H - 260:]
    c[H - up:] = cv2.resize(floor, (W, up + 40), interpolation=cv2.INTER_LINEAR)[40:]
    seam = slice(H - up - 30, H - up + 30)
    c[seam] = cv2.GaussianBlur(c[seam], (0, 0), 6)
    c = shade(c, L['shade0'], H, 0.82)
    put(c, logo_white(300), 56, 52)
    y = L['text_y']
    h1 = text('Your spare room could be', 'n900', 70, tuple(WHITE), -0.005)
    put(c, h1, W / 2, y, anchor='c')
    h2 = text('someone’s safe place.', 'n900', 88, tuple(ORANGE), -0.01)
    put(c, h2, W / 2, y + 92, anchor='c')
    sub = text('It starts with a spare bedroom. We train and support you.', 'n700', 31, tuple(BLUSH))
    put(c, sub, W / 2, y + 182, anchor='c')
    t = text('Start your enquiry', 'n900', 42, tuple(WHITE))
    b = rrect(t.shape[1] + 110, 92, 46, MAG)
    paste(b, t, 55, (92 - t.shape[0]) / 2 + 1)
    sh, p = CT.shadow_of(b, blur=16, op=0.45)
    put(c, sh, W / 2, y + 272 + 10, anchor='c')
    put(c, b, W / 2, y + 272, anchor='c')
    put(c, text('It carries no obligation  ·  organicfostering.co.uk', 'n700', 26, tuple(BLUSH)), W / 2, y + 348, anchor='c')
    return np.clip(c, 0, 1)


if __name__ == '__main__':
    L = dict(shift=172, shade0=830, text_y=968)
    im = CT.to8(compose(L))
    Image.fromarray(im).save(f'{OUT}/post_1080x1350.png')
    Image.fromarray(im).save(f'{OUT}/post_1080x1350.jpg', quality=95)
    print('post written')
