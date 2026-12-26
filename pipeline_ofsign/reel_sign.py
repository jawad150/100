"""Organic Fostering reel "Questions on Cardboard" - 1080x1920, 30 fps, on 6 real photos of people holding blank signs.
Each person's question writes itself onto their cardboard sign in black marker (perspective-mapped onto the real sign,
only on cardboard pixels so their fingers stay in front), the sign turns over and shows the answer. Smooth sine-eased
slide pushes between people, a slow push-in on each sign, a hook line, "QUESTION n" pills, the allowance in the approved
wording after the money question, a group banner, and the plum end card. No voice: music and effects (audio_sign.py).
No exclamation marks, no em dashes, no child shown.
python reel_sign.py            -> reel/organic_fostering/questions_on_cardboard/organic_fostering_questions_on_cardboard.mp4
python reel_sign.py still T..  -> frames to the scratch folder"""
import os, sys, math, json, subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
WS = f'{ROOT}/workspace_ofsign'
OUT = f'{ROOT}/reel/organic_fostering/questions_on_cardboard/organic_fostering_questions_on_cardboard.mp4'
NUN = f'{ROOT}/workspace_sol/fonts/Nunito-{{}}.ttf'
CAVEAT = f'{ROOT}/workspace_ofcal/fonts/Caveat.ttf'
LOGO = f'{ROOT}/workspace_three/web/logo.png'
SCRATCH = '/tmp/claude-0/s/635449166205/scratchpad'
W, H, FPS = 1080, 1920, 30
PLUM, MAG, ORANGE, PEACH, CREAM = (91, 23, 79), (183, 0, 110), (255, 100, 17), (255, 212, 186), (253, 248, 242)

QUADS = json.load(open(f'{WS}/quads.json'))
QUADS['s2_single'][2] = [1335.0, 2095.0]                     # that corner leaked onto the worktop
SCENES = [
    dict(img='s1_renter', q=['I rent.', 'Can I still', 'foster?'], a=['Yes. You need', 'a spare bedroom,', 'not a mortgage.'], dur=6.6, hook=True),
    dict(img='s2_single', q=['I’m single.', 'Is that OK?'], a=['Yes. Lots of', 'foster carers', 'are single.'], dur=4.6),
    dict(img='s3_couple', q=['Are we', 'too old?'], a=['No. Life', 'experience is', 'a big plus.'], dur=4.6),
    dict(img='s4_worker', q=['I have a job.', 'Can I still', 'foster?'], a=['Often, yes.', 'Let’s talk', 'it through.'], dur=4.6),
    dict(img='s5_money', q=['Is there help', 'with the costs?'], a=['Yes. £430.88', 'a week for each', 'child in your care.'], dur=6.8, money=True),
    dict(img='s6_group', q=['Got a question too?'], a=['Start your enquiry.'], dur=4.4, group=True),
]
FLIP = 0.5                                                   # the sign turns over in this long
TR = 0.6                                                     # slide between people
VO = json.load(open(f'{WS}/vo/info.json'))['dur']
HOOK_AT = 0.45
# timing follows the voices: the question is asked while it is written, the sign turns, the answer is read
starts, TIMES, VO_AT = [], [], {'hook': HOOK_AT}
_t = 0.0
for i, sc in enumerate(SCENES):
    starts.append(_t)
    ws = _t + (HOOK_AT + VO['hook'] + 0.3 if sc.get('hook') else 0.45)
    qd, ad = VO[f'q{i + 1}'], VO[f'a{i + 1}']
    we = ws + min(1.1, qd * 0.85)
    fs = ws + qd + 0.1
    VO_AT[f'q{i + 1}'] = ws
    VO_AT[f'a{i + 1}'] = fs + FLIP * 0.55
    TIMES.append((ws, we, fs))
    sc['dur'] = (fs + FLIP * 0.55 + ad + (1.3 if sc.get('money') else 0.55)) - _t
    _t += sc['dur']
END_T = _t
VO_AT['end'] = END_T + 0.7
DUR = round(VO_AT['end'] + VO['end'] + 1.4, 2)


def sc_times(i):
    return TIMES[i]


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def eout(x, k=3):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** k


def sine(x):
    x = float(np.clip(x, 0, 1))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def back(x, s=1.5):
    x = np.clip(x, 0, 1) - 1
    return 1 + x * x * ((s + 1) * x + s)


def win(t, a, b):
    return float(np.clip((t - a) / (b - a), 0, 1))


_fc = {}


def NF(w, s):
    if (w, s) not in _fc:
        _fc[(w, s)] = ImageFont.truetype(NUN.format(w), int(s))
    return _fc[(w, s)]


def CF(s):
    if ('c', s) not in _fc:
        f = ImageFont.truetype(CAVEAT, int(s))
        try:
            f.set_variation_by_axes([700])
        except Exception:
            pass
        _fc[('c', s)] = f
    return _fc[('c', s)]


def to_f(im):
    return np.asarray(im.convert('RGBA')).astype(np.float32) / 255


def put(dst, spr, x, y, alpha=1.0, scale=1.0):
    a = spr
    if abs(scale - 1) > 1e-3:
        a = cv2.resize(spr, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    h, w = a.shape[:2]
    x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0, dx1, dy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if dx1 <= dx0 or dy1 <= dy0 or alpha <= 0.003:
        return
    src = a[sy0:sy0 + dy1 - dy0, sx0:sx0 + dx1 - dx0]
    al = src[..., 3:4] * alpha
    reg = dst[dy0:dy1, dx0:dx1]
    reg *= 1 - al
    reg += src[..., :3] * al


# ------------------------------------------------------------------ the photos and the signs
def card_mask(a):
    hsv = cv2.cvtColor(cv2.GaussianBlur(a, (0, 0), 1.5), cv2.COLOR_BGR2HSV).astype(int)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m = ((h >= 6) & (h <= 24) & (s >= 45) & (s <= 160) & (v >= 100) & (v <= 240)).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), 1.6)


def load_scene(sc):
    a = cv2.imread(f"{WS}/img/{sc['img']}.png")
    q = np.float32(QUADS[sc['img']])
    poly = np.zeros(a.shape[:2], np.float32)
    cv2.fillPoly(poly, [np.int32(q)], 1.0)
    poly = cv2.erode(poly, np.ones((9, 9), np.uint8))
    m = card_mask(a) * cv2.GaussianBlur(poly, (0, 0), 2)
    img = cv2.cvtColor(a, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    sw = (np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / 2
    sh = (np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) / 2
    return dict(img=img, quad=q, mask=m, size=(int(sw), int(sh)))


for sc in SCENES:
    sc.update(load_scene(sc))


def ink_layer(lines, size, scale_x=1.0):
    """black marker lines on a flat sign of this size: an ink alpha (0..1) and the x-extent of each line"""
    w, h = size
    pad_x, pad_y = int(w * 0.14), int(h * 0.12)
    n = len(lines)
    lh = (h - 2 * pad_y) / n
    fs = int(min(lh * 1.0, 260))
    while fs > 20:
        f = CF(fs)
        if max(f.getlength(l) for l in lines) <= (w - 2 * pad_x) and fs <= lh * 1.05:
            break
        fs -= 4
    f = CF(fs)
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(len(''.join(lines)))
    spans = []
    total = n * fs * 0.98
    y = (h - total) / 2 + fs * 0.80
    for ln in lines:
        tw = f.getlength(ln)
        x = (w - tw) / 2 + rng.uniform(-w * 0.01, w * 0.01)
        d.text((x, y + rng.uniform(-4, 4)), ln, font=f, fill=255, anchor='ls', stroke_width=max(1, fs // 28), stroke_fill=255)
        spans.append((int(y - fs * 0.95), int(y + fs * 0.3), int(x), int(x + tw)))
        y += fs * 0.98
    a = np.asarray(im).astype(np.float32) / 255
    rough = np.clip(0.82 + cv2.resize(rng.random((h // 6 + 2, w // 6 + 2)).astype(np.float32), (w, h)) * 0.25, 0, 1)
    a *= rough
    return cv2.GaussianBlur(a, (0, 0), 0.7), spans


for sc in SCENES:
    sc['qi'], sc['qs'] = ink_layer(sc['q'], sc['size'])
    sc['ai'], _ = ink_layer(sc['a'], sc['size'])


def sign_state(sc, t, i):
    """ink alpha on the flat sign and the sign's turn shading, at time t"""
    ws, we, fs = sc_times(i)
    w, h = sc['size']
    p_flip = win(t, fs, fs + FLIP)
    shade = 1.0
    if t < fs:                                              # writing the question
        ink = np.zeros((h, w), np.float32)
        xx = np.arange(w, dtype=np.float32)[None, :]
        n = len(sc['qs'])
        for j, (y0, y1, x0, x1) in enumerate(sc['qs']):
            pj = win(t, ws + j * (we - ws) / n, ws + (j + 1) * (we - ws) / n)
            if pj <= 0:
                continue
            thr = x0 + (x1 - x0 + 30) * pj
            m = np.clip((thr - xx) / 14, 0, 1)
            y0, y1 = max(0, y0), min(h, y1)
            ink[y0:y1] = np.maximum(ink[y0:y1], sc['qi'][y0:y1] * m)
        return ink, shade, 1.0
    if p_flip < 1:                                          # the sign turns over
        th = math.pi * sine(p_flip)
        sx = abs(math.cos(th))
        src = sc['qi'] if th < math.pi / 2 else sc['ai']
        M = np.float32([[sx, 0, w / 2 * (1 - sx)], [0, 1, 0]])
        ink = cv2.warpAffine(src, M, (w, h))
        shade = 1 - 0.45 * math.sin(th)
        return ink, shade, sx
    return sc['ai'], shade, 1.0


def render_scene(i, t):
    sc = SCENES[i]
    img = sc['img'].copy()
    ink, shade, sx = sign_state(sc, t, i)
    w, h = sc['size']
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), sc['quad'])
    ink_w = cv2.warpPerspective(ink, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR)
    m = sc['mask']
    if shade < 1:                                           # the turning board catches less light
        img *= (1 - (1 - shade) * m)[..., None]
    a = (ink_w * m * 0.93)[..., None]
    img = img * (1 - a) + img * np.array([0.08, 0.07, 0.07], np.float32) * a
    # camera: slow push in towards the sign
    s0 = W / img.shape[1]
    s_start = starts[i]
    z = 1.0 + 0.07 * ease((t - s_start + TR) / (sc['dur'] + TR))
    cxs, cys = sc['quad'].mean(0)
    cx0, cy0 = img.shape[1] / 2, img.shape[0] / 2
    k = 0.35 * ease((t - s_start) / sc['dur'])
    cx, cy = cx0 + (cxs - cx0) * k, cy0 + (cys - cy0) * k * 0.5
    s = s0 * z
    Mf = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    return cv2.warpAffine(img, Mf, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)


# ------------------------------------------------------------------ overlays
LG = Image.open(LOGO).convert('RGBA')


def logo_badge(w, pad=16):
    lg = LG.resize((w, int(LG.height * w / LG.width)), Image.LANCZOS)
    im = Image.new('RGBA', (lg.width + 2 * pad, lg.height + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=18, fill=(255, 255, 255, 235))
    im.alpha_composite(lg, (pad, pad))
    return to_f(im)


BADGE, BADGE_L = logo_badge(170), logo_badge(400, 34)


def pill(text_, font, bg, fg, padx=30, h=64):
    tw = font.getlength(text_)
    w = int(tw + padx * 2)
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 26, w + 20, h + 26), radius=h // 2, fill=(40, 10, 30, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), radius=h // 2, fill=bg + (255,))
    d.text((20 + w / 2, 20 + h / 2 + 1), text_, font=font, fill=fg, anchor='mm')
    return to_f(im)


PILLS = [pill(f'QUESTION {i + 1}', NF(900, 30), MAG, (255, 255, 255)) for i in range(5)]


def card_text(lines, sizes, cols, w=920, pad=40, gap=14):
    fs = [NF(sz[0], sz[1]) for sz in sizes]
    hs = [f.getbbox('Ag')[3] - f.getbbox('Ag')[1] for f in fs]
    h = sum(hs) + gap * (len(lines) - 1) + 2 * pad
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 28, w + 20, h + 28), radius=30, fill=(40, 10, 30, 100))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, w + 20, h + 20), radius=30, fill=(253, 248, 242, 242))
    y = 20 + pad
    for ln, f, hh, c in zip(lines, fs, hs, cols):
        d.text((20 + w / 2, y), ln, font=f, fill=c, anchor='mt')
        y += hh + gap
    return to_f(im)


HOOK = card_text(['We asked people what', 'stops them from fostering.'], [(900, 52), (900, 52)], [PLUM, MAG])
MONEY = card_text(['To help meet their everyday needs.', '£22,405.76 a year, based on continuous placements', 'for 52 weeks at the same allowance rate.'],
                  [(900, 36), (700, 27), (700, 27)], [PLUM, (110, 80, 100), (110, 80, 100)])
GROUP = card_text(['It carries no obligation.'], [(900, 40)], [PLUM], w=640, pad=26)


def overlays(a, t, i):
    sc = SCENES[i]
    s = starts[i]
    e = s + sc['dur']
    put(a, BADGE, W - 40 - BADGE.shape[1] / 2, 60 + BADGE.shape[0] / 2, eout(win(t, 0.2, 0.8)))
    if sc.get('hook'):
        k = min(eout(win(t, 0.3, 0.9)), 1 - win(t, HOOK_AT + VO['hook'] - 0.1, HOOK_AT + VO['hook'] + 0.3))
        put(a, HOOK, W / 2, 330 + (1 - k) * 20, k)
    if i < 5:
        ws, we, fs = sc_times(i)
        k = min(eout(win(t, ws - 0.3, ws + 0.1)), 1 - win(t, e - TR / 2 - 0.25, e - TR / 2))
        put(a, PILLS[i], 92 + PILLS[i].shape[1] / 2 - 40, 102, k)
    if sc.get('money'):
        ws, we, fs = sc_times(i)
        k = min(eout(win(t, fs + FLIP, fs + FLIP + 0.5)), 1 - win(t, e - TR / 2 - 0.25, e - TR / 2))
        put(a, MONEY, W / 2, 1705 + (1 - k) * 24, k)
    if sc.get('group'):
        ws, we, fs = sc_times(i)
        k = eout(win(t, fs + FLIP, fs + FLIP + 0.5))
        put(a, GROUP, W / 2, 1500 + (1 - k) * 20, k)


# ------------------------------------------------------------------ transitions and the end card
def push(A, B, p):
    pe = sine(p)
    off = int(round(pe * W))
    pa = int(round(off * 0.85))
    out = np.empty_like(A)
    out[:, :W - pa] = A[:, pa:]
    if pa:
        out[:, W - pa:] = A[:, W - pa:]
    if off:
        out[:, W - off:] = B[:, :off]
    k = int(1 + 6 * math.sin(math.pi * p))
    return cv2.blur(out, (k, 1)) if k > 2 else out


_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
END_BG = (np.array(PLUM, np.float32) / 255 * (1 - 0.3 * (_yy / H)[..., None]) + np.array(MAG, np.float32) / 255 * 0.3 * (_yy / H)[..., None]
          + np.exp(-(((_xx / W - 0.5) / 0.5) ** 2 + ((_yy / H - 0.4) / 0.25) ** 2))[..., None] * 0.07)


def text_spr(txt, font, fill):
    bb = font.getbbox(txt)
    im = Image.new('RGBA', (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - bb[0], 10 - bb[1]), txt, font=font, fill=fill)
    return to_f(im)


END_BTN = pill('Start your enquiry', NF(900, 50), ORANGE, (255, 255, 255), 46, 104)
E1 = text_spr('Every question has an answer.', NF(900, 56), (255, 255, 255))
E2 = text_spr('Ask us yours.', NF(900, 56), PEACH)
E3 = text_spr('It carries no obligation.', NF(700, 40), PEACH)
E4 = text_spr('0161 241 1332', NF(900, 60), (255, 255, 255))
E5 = text_spr('organicfostering.co.uk', NF(700, 42), PEACH)
E6 = text_spr('£430.88 a week for each child in your care,', NF(800, 32), (240, 210, 225))
E7 = text_spr('to help meet their everyday needs.', NF(800, 32), (240, 210, 225))


def end_card(t, last):
    p = sine(win(t, END_T - 0.1, END_T + 0.55))
    a = last * (1 - p) + END_BG * p
    ks = [eout(win(t, END_T + d_, END_T + d_ + 0.5)) for d_ in (0.3, 0.55, 0.8, 1.05, 1.3)]
    put(a, BADGE_L, W / 2, 470, ks[0])
    put(a, E1, W / 2, 760 + (1 - ks[1]) * 20, ks[1])
    put(a, E2, W / 2, 840 + (1 - ks[1]) * 20, ks[1])
    put(a, END_BTN, W / 2, 1010, ks[2], 0.94 + 0.06 * back(win(t, END_T + 0.8, END_T + 1.3)))
    put(a, E3, W / 2, 1130, ks[2])
    put(a, E4, W / 2, 1300, ks[3])
    put(a, E5, W / 2, 1380, ks[3])
    put(a, E6, W / 2, 1520, ks[4])
    put(a, E7, W / 2, 1568, ks[4])
    return a


def frame(t):
    if t >= END_T - 0.1:
        last = render_scene(5, min(t, END_T))
        overlays(last, min(t, END_T), 5)
        a = end_card(t, last)
    else:
        i = max(k for k in range(len(starts)) if t >= starts[k])
        a = render_scene(i, t)
        overlays(a, t, i)
        if i + 1 < len(starts) and t >= starts[i + 1] - TR / 2:
            pass
        for j in range(1, len(starts)):
            c = starts[j]
            if c - TR / 2 <= t < c + TR / 2:
                A = render_scene(j - 1, t)
                overlays(A, t, j - 1)
                B = render_scene(j, t)
                overlays(B, t, j)
                a = push(A, B, (t - (c - TR / 2)) / TR)
    rr = np.hypot(_xx / W - 0.5, (_yy / H - 0.5) * 0.9)
    a = a * (1 - 0.22 * np.clip(rr * 1.6 - 0.35, 0, 1) ** 1.5)[..., None]
    a += np.random.default_rng(int(t * FPS)).normal(0, 0.008, (H, W))[..., None].astype(np.float32)
    a = a * min(1.0, t / 0.35) * (1 - win(t, DUR - 0.45, DUR))
    return np.clip(a, 0, 1)


def main():
    if len(sys.argv) > 2 and sys.argv[1] == 'still':
        for ts in sys.argv[2:]:
            tt = float(ts)
            p = f'{SCRATCH}/sign_{tt:05.2f}.jpg'
            Image.fromarray((frame(tt) * 255).astype(np.uint8)).save(p, quality=88)
            print(p)
        return
    print('starts', [round(s, 2) for s in starts], 'END', END_T, 'DUR', DUR)
    subprocess.run([sys.executable, os.path.join(HERE, 'audio_sign.py')], check=True)
    wav = f'{WS}/audio/mix.wav'
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
           '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
           '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for f in range(n):
        p.stdin.write((frame(f / FPS) * 255).astype(np.uint8).tobytes())
        if f % 150 == 0:
            print('frame', f, '/', n, flush=True)
    p.stdin.close()
    p.wait()
    print('wrote', OUT)


if __name__ == '__main__':
    main()
