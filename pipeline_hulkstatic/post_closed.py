"""Hulk Marketing static post "Closed at six. Still taking bookings at midnight." - 1080x1350 (4:5).
3D hero scene: Seedream 5 Lite (ElevenLabs) -> workspace_hulkstatic/img/scene.png. Everything with words is set here:
the official logo, an AI AUTOMATION tag, the headline stack, glassy 3D-tilted notification cards with lime glow,
sparkles, the button and the web address. -> reel/hulk_marketing/closed_at_six/post_1080x1350.jpg/.png"""
import os, sys, math, json, importlib.util
import numpy as np
import cv2
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
_s = importlib.util.spec_from_file_location('rm', os.path.join(ROOT, 'pipeline_hulkmap', 'reel_map.py'))
RM = importlib.util.module_from_spec(_s)
_s.loader.exec_module(RM)
CT = RM.CT
text, paste, rrect, hx, persp = CT.text, CT.paste, CT.rrect, CT.hx, RM.persp
W, H = 1080, 1350
WS = f'{ROOT}/workspace_hulkstatic'
OUT = f'{ROOT}/reel/hulk_marketing/closed_at_six'
INK, LIME, GREEN, OFF, SOFT = hx('#101215'), hx('#9DEF69'), hx('#60D417'), hx('#F3F5F0'), hx('#C9CED3')
L = json.load(open(f'{WS}/layout.json')) if os.path.exists(f'{WS}/layout.json') else {}


def put(c, spr, x, y, a=1.0, anchor='tl'):
    h, w = spr.shape[:2]
    if anchor == 'c':
        x, y = x - w / 2, y - h / 2
    elif anchor == 'r':
        x = x - w
    paste(c, spr, x, y, a)


def glow_of(spr, col, blur=18, k=0.9):
    a = np.pad(spr[..., 3], blur * 3)
    g = cv2.GaussianBlur(a, (0, 0), blur) * k
    return np.dstack([np.ones(g.shape + (3,), np.float32) * col, np.clip(g, 0, 1)]), blur * 3


def icon(kind, size, col):
    m = np.zeros((size, size), np.float32)
    s = size
    if kind == 'phone':
        cv2.ellipse(m, (int(s * .5), int(s * .5)), (int(s * .3), int(s * .3)), 0, 200, 340, 1, max(3, s // 10), cv2.LINE_AA)
        cv2.circle(m, (int(s * .24), int(s * .62)), max(3, s // 9), 1, -1, cv2.LINE_AA)
        cv2.circle(m, (int(s * .76), int(s * .62)), max(3, s // 9), 1, -1, cv2.LINE_AA)
    elif kind == 'tick':
        cv2.polylines(m, [np.array([[s * .22, s * .52], [s * .42, s * .72], [s * .78, s * .3]], np.int32)], False, 1, max(3, s // 8), cv2.LINE_AA)
    elif kind == 'zero':
        cv2.circle(m, (s // 2, s // 2), int(s * .3), 1, max(3, s // 10), cv2.LINE_AA)
    return np.dstack([np.ones((s, s, 3), np.float32) * col, m])


def notif(kind, title, sub):
    w, h = 440, 112
    card = rrect(w, h, 30, hx('#1A1F24'), 0.82)
    edge = rrect(w, h, 30, LIME, 0.9)
    inner = rrect(w - 4, h - 4, 28, hx('#171B20'), 1.0)
    paste(edge, inner, 2, 2)
    edge[..., 3] *= 0.92
    ic_bg = rrect(72, 72, 36, LIME)
    paste(ic_bg, icon(kind, 50, INK), 11, 11)
    paste(edge, ic_bg, 20, 20)
    paste(edge, text(title, 'pbo', 32, tuple(OFF)), 110, 18)
    paste(edge, text(sub, 'pm', 24, tuple(SOFT)), 110, 64)
    return edge


def sparkle(c, x, y, r, a):
    m = np.zeros((int(r * 6), int(r * 6)), np.float32)
    cc = int(r * 3)
    cv2.line(m, (cc, int(cc - r * 2.6)), (cc, int(cc + r * 2.6)), 1, 2, cv2.LINE_AA)
    cv2.line(m, (int(cc - r * 2.6), cc), (int(cc + r * 2.6), cc), 1, 2, cv2.LINE_AA)
    cv2.circle(m, (cc, cc), max(1, int(r * 0.6)), 1, -1, cv2.LINE_AA)
    m = np.maximum(m, cv2.GaussianBlur(m, (0, 0), r * 0.8) * 0.8)
    put(c, np.dstack([np.ones(m.shape + (3,), np.float32) * LIME, m]), x, y, a, 'c')


def compose(scene):
    im = Image.open(scene).convert('RGB')
    s = L.get('scale', 0.86)
    sw = int(W * s)
    im = im.resize((sw, int(im.size[1] * sw / im.size[0] + 0.5)), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    sh_ = a.shape[0]
    bgc = np.median(np.concatenate([a[:40].reshape(-1, 3), a[:, :30].reshape(-1, 3), a[:, -30:].reshape(-1, 3)]), 0)
    yy0, xx0 = np.mgrid[0:H, 0:W].astype(np.float32)
    c = np.ones((H, W, 3), np.float32) * bgc * (1 - 0.25 * (((xx0 - W / 2) / W) ** 2 + ((yy0 - H * 0.6) / H) ** 2))[..., None]
    f = 70                                                               # feathered edges into the ground
    m = np.ones(a.shape[:2], np.float32)
    ramp = np.linspace(0, 1, f, dtype=np.float32)
    m[:f] *= ramp[:, None]
    m[-f:] *= ramp[::-1, None]
    m[:, :f] *= ramp[None, :]
    m[:, -f:] *= ramp[None, ::-1]
    ty = int(L.get('top', 127))
    paste(c, np.dstack([a, m]), (W - sw) / 2, ty)
    # top shade for the type, a touch of base shade for the button
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    top = np.clip(1 - yy / 640, 0, 1) ** 1.3 * 0.78
    bot = np.clip((yy - 1120) / 230, 0, 1) ** 1.5 * 0.6
    c = c * (1 - top) + INK * top
    c = c * (1 - bot) + INK * bot
    # logo + tag
    lg = RM.logo(330)
    put(c, lg, 60, 60)
    tg = text('AI AUTOMATION', 'pbo', 24, tuple(LIME), 0.14)
    pill = rrect(tg.shape[1] + 44, tg.shape[0] + 20, (tg.shape[0] + 20) // 2, LIME, 1.0)
    inner = rrect(pill.shape[1] - 4, pill.shape[0] - 4, (pill.shape[0] - 4) // 2, INK, 1.0)
    paste(pill, inner, 2, 2)
    paste(pill, tg, 22, 10)
    put(c, pill, W - 60, 62, anchor='r')
    # headline stack
    y0 = 168
    h1 = text('Closed at six.', 'pb', 90, tuple(OFF), -0.02)
    put(c, h1, 56, y0)
    g1 = text('Still taking bookings', 'pb', 72, tuple(LIME), -0.02)
    g2 = text('at midnight.', 'pb', 72, tuple(LIME), -0.02)
    gl, p = glow_of(g1, GREEN, 16, 0.35)
    put(c, gl, 56 - p, y0 + 104 - p)
    put(c, g1, 56, y0 + 104)
    gl, p = glow_of(g2, GREEN, 16, 0.35)
    put(c, gl, 56 - p, y0 + 182 - p)
    put(c, g2, 56, y0 + 182)
    sub = RM.CT.lines(['AI voice agents that answer every call,', 'book the appointment and never clock off.'], 'pm', 30, SOFT, 1.35)
    put(c, sub, 58, y0 + 280)
    # floating glass notification cards, tilted in 3D
    rng = np.random.default_rng(4)
    for _ in range(L.get('n_sparkles', 6)):
        sparkle(c, rng.uniform(80, 1000), rng.uniform(600, 1150), rng.uniform(3, 7), rng.uniform(0.5, 0.95))
    cards = L.get('cards', [[600, 590, 16, -4], [24, 850, -16, 4], [610, 880, 14, -3]])
    data = [('phone', 'Call answered', '23:47 · New customer'), ('tick', 'Booking confirmed', 'Tue 10:30 · Skin fade'), ('zero', 'Missed calls: 0', 'Tonight · AI voice agent')]
    for (x, y, ry, rz), (k, t1, t2) in zip(cards, data):
        n = persp(notif(k, t1, t2), rx=4, ry=ry)
        n = CT.rot(n, rz)
        gl, p = glow_of(n, GREEN, 22, 0.55)
        put(c, gl, x - p, y - p)
        sh, ps = CT.shadow_of(n, blur=20, op=0.55)
        put(c, sh, x - ps + 8, y - ps + 22)
        put(c, n, x, y)
    # button + url
    bt = text('Get my free audit', 'pb', 44, tuple(INK), -0.005)
    bw = bt.shape[1] + 170
    b = rrect(bw, 108, 54, LIME)
    paste(b, bt, 50, 54 - bt.shape[0] / 2)
    ar = np.zeros((44, 44), np.float32)
    cv2.line(ar, (8, 36), (36, 8), 1, 6, cv2.LINE_AA)
    cv2.line(ar, (14, 8), (37, 8), 1, 6, cv2.LINE_AA)
    cv2.line(ar, (36, 7), (36, 30), 1, 6, cv2.LINE_AA)
    paste(b, np.dstack([np.ones((44, 44, 3), np.float32) * INK, ar]), bw - 82, 32)
    gl, p = glow_of(b, GREEN, 26, 0.6)
    bx = (W - bw) / 2
    put(c, gl, bx - p, 1200 - p)
    put(c, b, bx, 1200)
    return np.clip(c, 0, 1)


if __name__ == '__main__':
    scene = sys.argv[1] if len(sys.argv) > 1 else f'{WS}/img/scene.png'
    out = sys.argv[2] if len(sys.argv) > 2 else f'{OUT}/post_1080x1350'
    im = (compose(scene) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(im).save(out + '.png')
    Image.fromarray(im).save(out + '.jpg', quality=95)
    print('post written', out)
