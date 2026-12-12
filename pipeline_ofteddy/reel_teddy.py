"""Organic Fostering reel "Told by Teddy" - 1080x1920, 30 fps, 34 s.
Six Seedream scenes (one teddy reference wired into each) brought to life with slow camera moves, a gentle tumble in
the washing machine, crossfades, word-chunk captions and a plum end card. The teddy's voice is ElevenLabs v4,
voice "Wilf - Cheerful, Quirky & Northern" (take 2), cut at its real pauses and placed on the scenes over the
original felt-piano bed from music_teddy.py.
python reel_teddy.py            -> reel/organic_fostering/organic_fostering_told_by_teddy.mp4
python reel_teddy.py still T    -> one frame at T seconds to the scratch folder"""
import os, sys, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.io import wavfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
WS = f'{ROOT}/workspace_ofteddy'
OUT = f'{ROOT}/reel/organic_fostering/organic_fostering_told_by_teddy.mp4'
FONT = f'{ROOT}/workspace_sol/fonts/Nunito-{{}}.ttf'
LOGO = f'{ROOT}/workspace_three/web/logo.png'
W, H, FPS, DUR = 1080, 1920, 30, 34.0
SR = 48000
XF = 0.55

PLUM, MAG, ORANGE, GREEN, PEACH, BLUSH = (91, 23, 79), (183, 0, 110), (255, 100, 17), (97, 168, 10), (255, 212, 186), (246, 234, 243)

# scene windows and camera moves: (start, end, zoom0, zoom1, focus0 (x,y), focus1 (x,y))  focus in 0..1 of the image
SCENES = [
    (0.0, 5.4, 1.16, 1.02, (0.58, 0.38), (0.52, 0.45)),
    (5.4, 9.6, 1.00, 1.10, (0.50, 0.50), (0.42, 0.42)),
    (9.6, 14.6, 1.04, 1.13, (0.47, 0.50), (0.47, 0.50)),
    (14.6, 19.0, 1.14, 1.03, (0.52, 0.66), (0.50, 0.55)),
    (19.0, 23.4, 1.18, 1.18, (0.62, 0.78), (0.50, 0.44)),
    (23.4, 28.8, 1.12, 1.00, (0.55, 0.50), (0.50, 0.50)),
]
END = 28.8

# voice: (take start, take end) -> reel time; caption chunks as (offset into the line, text)
LINES = [
    ((0.00, 4.15), 0.7, [(0.0, "I've moved house three times."), (2.5, "I'm very good at being packed.")]),
    ((4.50, 6.40), 6.1, [(0.0, 'This house smelled of toast.')]),
    ((6.70, 10.00), 10.2, [(0.0, 'They gave me a bath.'), (1.62, 'Rude.'), (2.72, 'But nice.')]),
    ((10.30, 12.25), 15.3, [(0.0, 'Somebody laid a place for me too.')]),
    ((12.80, 14.25), 19.7, [(0.0, "I don't get packed any more.")]),
    ((14.60, 17.12), 24.3, [(0.0, 'Every child deserves'), (0.0, 'somewhere to unpack.')]),
]

_fc = {}


def F(w, s):
    if (w, s) not in _fc:
        _fc[(w, s)] = ImageFont.truetype(FONT.format(w), s)
    return _fc[(w, s)]


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** 3


# ------------------------------------------------------------------ plates
PLATES = [cv2.cvtColor(cv2.imread(f'{WS}/img/s{i}.png'), cv2.COLOR_BGR2RGB).astype(np.float32) / 255 for i in range(1, 7)]
SH, SW = PLATES[0].shape[:2]          # 2560 x 1440
K = SW / W                            # source px per output px at zoom 1


def camera(img, z, fx, fy, extra=None):
    """crop a W/z x H/z window (in output units) around focus, clamped inside the image"""
    cw, ch = SW / z, SH / z
    cx = np.clip(fx * SW, cw / 2, SW - cw / 2)
    cy = np.clip(fy * SH, ch / 2, SH - ch / 2)
    s = W / cw
    M = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


# washing machine drum (scene 3, source px): centre and glass radius
DRUM_C = (510 * K, 965 * K)
DRUM_R = 322 * K
_yy, _xx = np.mgrid[0:SH, 0:SW].astype(np.float32)
_d = np.hypot(_xx - DRUM_C[0], _yy - DRUM_C[1])
DRUM_MASK = np.clip((DRUM_R - _d) / (14 * K), 0, 1)[..., None]
del _yy, _xx, _d


def tumble(img, t):
    ang = 5.5 * np.sin(2 * np.pi * t / 1.7) + 2.0 * np.sin(2 * np.pi * t / 0.9)
    M = cv2.getRotationMatrix2D(DRUM_C, ang, 1.0)
    rot = cv2.warpAffine(img, M, (SW, SH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return img * (1 - DRUM_MASK) + rot * DRUM_MASK


def scene_frame(i, t):
    t0, t1, z0, z1, f0, f1 = SCENES[i]
    p = ease((t - t0) / (t1 - t0 + XF))
    z = z0 + (z1 - z0) * p
    fx = f0[0] + (f1[0] - f0[0]) * p
    fy = f0[1] + (f1[1] - f0[1]) * p
    img = PLATES[i]
    if i == 2:
        img = tumble(img, t)
    return camera(img, z, fx, fy)


# ------------------------------------------------------------------ grade, grain, vignette
_vy, _vx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.32 * np.clip(np.hypot((_vx - W / 2) / W, (_vy - H / 2) / H) * 1.7 - 0.25, 0, 1) ** 1.5)[..., None]
GRAIN = [np.random.default_rng(k).normal(0, 0.012, (H // 2, W // 2)).astype(np.float32) for k in range(6)]


def finish(a, f):
    a = a * VIG
    g = cv2.resize(GRAIN[f % 6], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    return np.clip(a + g, 0, 1)


# ------------------------------------------------------------------ overlays (PIL RGBA, 1x)
def logo_img(width, white=True):
    lg = Image.open(LOGO).convert('RGBA')
    lg = lg.resize((width, int(lg.height * width / lg.width)), Image.LANCZOS)
    if white:
        a = lg.split()[3]
        lg = Image.new('RGBA', lg.size, (255, 255, 255, 255))
        lg.putalpha(a)
    return lg


LOGO_SMALL = logo_img(190)


def over(base, ov):
    """alpha-composite an RGBA PIL overlay onto a float RGB frame"""
    o = np.asarray(ov, np.float32) / 255
    a = o[..., 3:4]
    return base * (1 - a) + o[..., :3] * a


def caption_layer(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    shown = []
    for (a, b), at, chunks in LINES:
        dur = b - a
        if not (at - 0.2 <= t <= at + dur + 0.9):
            continue
        out_a = 1 - ease((t - (at + dur + 0.4)) / 0.5)
        for off, txt in chunks:
            ta = at + off
            if t < ta:
                continue
            shown.append((txt, ease_out((t - ta) / 0.35) * out_a))
    if not shown:
        return lay
    f = F(800, 56)
    lh = 72
    total = lh * len(shown)
    y0 = 1530 - total / 2
    # soft plum band behind the caption
    band = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    mw = max(f.getlength(s) for s, _ in shown)
    amax = max(al for _, al in shown)
    bd.rounded_rectangle([W / 2 - mw / 2 - 40, y0 - 26, W / 2 + mw / 2 + 40, y0 + total + 14], radius=34,
                         fill=PLUM + (int(150 * amax),))
    lay.alpha_composite(band)
    for k, (txt, al) in enumerate(shown):
        y = y0 + k * lh + (1 - al) * 16
        col = PEACH if txt in ('Rude.', 'But nice.', 'somewhere to unpack.') else (255, 255, 255)
        d.text((W / 2, y), txt, font=f, fill=col + (int(255 * al),), anchor='ma')
    return lay


def chrome_layer(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if t < END:
        a = int(235 * ease(t / 0.6) * (1 - ease((t - END + 0.6) / 0.6)))
        lg = LOGO_SMALL.copy()
        lg.putalpha(lg.split()[3].point(lambda v: v * a // 255))
        lay.alpha_composite(lg, (56, 70))
    if t < 3.6:   # small story label for the first seconds
        d = ImageDraw.Draw(lay)
        al = ease((t - 0.3) / 0.5) * (1 - ease((t - 3.0) / 0.6))
        f = F(800, 25)
        lab = 'A STORY TOLD BY TEDDY'
        tw = f.getlength(lab)
        d.rounded_rectangle([W - 60 - tw - 44, 78, W - 60, 128], radius=25, fill=PLUM + (int(200 * al),))
        d.text((W - 60 - tw / 2 - 22, 103), lab, font=f, fill=PEACH + (int(255 * al),), anchor='mm')
    return lay


# ------------------------------------------------------------------ end card
END_BG = None


def end_background():
    global END_BG
    if END_BG is None:
        base = (camera(PLATES[5], 1.0, 0.5, 0.5) * 255).astype(np.uint8)
        im = Image.fromarray(base).filter(ImageFilter.GaussianBlur(18))
        a = np.asarray(im, np.float32) / 255
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        tint = np.array(PLUM, np.float32) / 255
        k = 0.80 + 0.12 * yy
        END_BG = a * (1 - k) + tint * k
    return END_BG


def end_layer(t):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    s = t - END

    def a(t0, d0=0.5):
        return ease_out((s - t0) / d0)

    al = a(0.3)
    lg = logo_img(330)
    lg.putalpha(lg.split()[3].point(lambda v: int(v * al)))
    lay.alpha_composite(lg, (int(W / 2 - 165), int(360 - 20 * (1 - al))))
    f1 = F(900, 84)
    for k, (txt, col) in enumerate((('Every child deserves', (255, 255, 255)), ('somewhere to unpack.', PEACH))):
        al = a(0.6 + 0.25 * k)
        d.text((W / 2, 700 + k * 104 + 24 * (1 - al)), txt, font=f1, fill=col + (int(255 * al),), anchor='ma')
    al = a(1.4)
    d.text((W / 2, 960 + 16 * (1 - al)), 'Could your home be that place?', font=F(700, 40), fill=(255, 255, 255, int(235 * al)), anchor='ma')
    # CTA pill with a drawn arrow (the fonts lack the glyph)
    al = a(1.9, 0.45)
    sc = 0.9 + 0.1 * ease_out((s - 1.9) / 0.45)
    fb = F(900, int(46 * sc))
    label = 'Start your enquiry'
    tw = fb.getlength(label)
    w, h = tw + 64 + 46, 104 * sc
    x0, y0 = W / 2 - w / 2, 1120
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=h / 2, fill=ORANGE + (int(255 * al),))
    d.text((x0 + 40, y0 + h / 2), label, font=fb, fill=(255, 255, 255, int(255 * al)), anchor='lm')
    ax, ay = x0 + 40 + tw + 22, y0 + h / 2
    col = (255, 255, 255, int(255 * al))
    d.line([(ax, ay), (ax + 26, ay)], fill=col, width=6)
    d.line([(ax + 14, ay - 12), (ax + 26, ay), (ax + 14, ay + 12)], fill=col, width=6, joint='curve')
    al = a(2.3)
    d.text((W / 2, 1268), 'It carries no obligation.', font=F(700, 36), fill=(255, 255, 255, int(235 * al)), anchor='ma')
    d.text((W / 2, 1318), 'organicfostering.co.uk', font=F(800, 36), fill=PEACH + (int(255 * al),), anchor='ma')
    al = a(2.7)
    for k, ln in enumerate(('Foster carers receive an allowance of £430.88 a week for each child',
                            'in their care, to help meet their everyday needs.')):
        d.text((W / 2, 1700 + k * 34), ln, font=F(600, 24), fill=(246, 234, 243, int(200 * al)), anchor='ma')
    return lay


# ------------------------------------------------------------------ frame
def frame(t, f):
    if t >= END:
        k = ease((t - END) / 0.7)
        base = scene_frame(5, t) * (1 - k) + end_background() * k
        base = finish(base, f)
        out = over(base, end_layer(t))
        return out
    idx = [i for i, sc in enumerate(SCENES) if sc[0] <= t < sc[1] + XF]
    i = idx[0]
    base = scene_frame(i, t)
    if len(idx) > 1 or (i + 1 < len(SCENES) and t >= SCENES[i][1]):
        j = i + 1
        k = ease((t - SCENES[j][0]) / XF)
        base = base * (1 - k) + scene_frame(j, t) * k
    if t < 0.5:
        base = base * ease(t / 0.5)
    base = finish(base, f)
    base = over(base, chrome_layer(t))
    base = over(base, caption_layer(t))
    return base


# ------------------------------------------------------------------ audio
def mix():
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'music_teddy.py'), str(DUR)], check=True)
    _, mus = wavfile.read(f'{WS}/audio/music.wav')
    mus = mus.astype(np.float64) / 32767
    sr, vo = wavfile.read(f'{WS}/tts/take2.wav')
    vo = vo.astype(np.float64) / 32767
    assert sr == SR
    N = len(mus)
    voice = np.zeros(N)
    for (a, b), at, _ in LINES:
        seg = vo[int(a * SR):int(b * SR)].copy()
        loud = np.abs(seg) > 0.01
        seg *= 10 ** (-17 / 20) / np.sqrt((seg[loud] ** 2).mean())
        fl = int(0.03 * SR)
        seg[:fl] *= np.linspace(0, 1, fl)
        seg[-fl:] *= np.linspace(1, 0, fl)
        i = int(at * SR)
        voice[i:i + len(seg)] += seg[:N - i]
    env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / (0.25 * SR), 'same')
    duck = 1 - 0.45 * np.clip(env / 0.02, 0, 1)
    out = mus * 0.85 * duck[:, None] + voice[:, None]
    out /= max(1.0, np.abs(out).max() / 0.92)
    wavfile.write(f'{WS}/audio/mix.wav', SR, (out * 32767).astype(np.int16))
    return f'{WS}/audio/mix.wav'


def main():
    if len(sys.argv) > 2 and sys.argv[1] == 'still':
        t = float(sys.argv[2])
        img = (frame(t, int(t * FPS)) * 255).astype(np.uint8)
        p = sys.argv[3] if len(sys.argv) > 3 else f'/tmp/claude-0/s/635449166205/scratchpad/teddy_{t:05.2f}.jpg'
        Image.fromarray(img).save(p, quality=90)
        print(p)
        return
    wav = mix()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for f in range(n):
        p.stdin.write((frame(f / FPS, f) * 255).astype(np.uint8).tobytes())
        if f % 150 == 0:
            print('frame', f, '/', n, flush=True)
    p.stdin.close()
    p.wait()
    print('wrote', OUT)


if __name__ == '__main__':
    main()
