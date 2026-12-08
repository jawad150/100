"""Organic Fostering reel "The Extra Stocking" - scene stills, 1080x1920.
One family across every shot: the Christmas-morning base (Seedream 5 Lite, workspace_stocking/img/morning.png) and
five Seedream 5.5 edits that use it as the reference. Misspelled cuff names are re-stitched by fix_names.py.
The phone screen (scene 1) and the agency card (scene 6) are drawn here and warped onto the photo.
No exclamation marks, no em dashes. -> reel/organic_fostering/extra_stocking/scenes/"""
import os, importlib.util
import numpy as np
import cv2
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('pw', os.path.join(ROOT, 'pipeline_ofpencil', 'post_pencil_warm.py'))
PW = importlib.util.module_from_spec(_s)
_s.loader.exec_module(PW)
R, CT = PW.R, PW.CT
CT.FONTS['n400'] = f'{ROOT}/workspace_sol/fonts/Nunito-400.ttf'
text, paste, rrect, hx = CT.text, CT.paste, CT.rrect, CT.hx
PLUM, MAG, ORANGE, GREEN, PEACH, BLUSH, WHITE = PW.PLUM, PW.MAG, PW.ORANGE, PW.GREEN, PW.PEACH, PW.BLUSH, PW.WHITE
trim, put = PW.trim, PW.put
W, H = 1080, 1920
IMG = f'{ROOT}/workspace_stocking/img'
OUT = f'{ROOT}/reel/organic_fostering/extra_stocking/scenes'

PHONE = np.float32([[1149, 1430], [1367, 1478], [1052, 2033], [880, 1950]])    # s1_sofa.png, TL TR BR BL
CARD = np.float32([[995, 868], [1312, 822], [1302, 1400], [982, 1372]])        # s6_mantel.png, TL TR BR BL


def load(name):
    return cv2.imread(f'{IMG}/{name}')[..., ::-1].astype(np.float32) / 255


def fit(a):
    """Cover-fit any 9:16-ish source to 1080x1920."""
    h, w = a.shape[:2]
    s = max(W / w, H / h)
    a = cv2.resize(a, (int(round(w * s)), int(round(h * s))), interpolation=cv2.INTER_AREA)
    y0, x0 = (a.shape[0] - H) // 2, (a.shape[1] - W) // 2
    return np.ascontiguousarray(a[y0:y0 + H, x0:x0 + W])


def warp_onto(img, spr, quad, light=1.0, matte=None):
    """Perspective-warp an RGBA sprite onto quad (TL TR BR BL) of img, lit by `light`."""
    h, w = spr.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), quad)
    out = cv2.warpPerspective(spr, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_CUBIC)
    a = np.clip(out[..., 3:4], 0, 1)
    if matte is not None:
        a = a * matte[..., None]
    rgb = out[..., :3] * light
    img[:] = img * (1 - a) + rgb * a


def grad(c, top=0.55, bot=0.0, top_h=620, bot_h=560):
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    t = np.clip(1 - yy / top_h, 0, 1) ** 1.4 * top
    b = np.clip((yy - (H - bot_h)) / bot_h, 0, 1) ** 1.4 * bot
    tint = hx('#2A1220')
    c[:] = c * (1 - t - b) + tint * (t + b)


def pill(label):
    t = trim(text(label, 'n900', 32, tuple(PLUM), 0.16))
    p = rrect(t.shape[1] + 70, 70, 35, WHITE)
    paste(p, t, 35, 35 - t.shape[0] / 2)
    return p


def top_pill(c, label):
    p = pill(label)
    put(c, p, (W - p.shape[1]) / 2, 150, (12, 0.4, 5))


def quote(c, lines, y, col=WHITE, size=64):
    for i, ln in enumerate(lines):
        t = trim(text(ln, 'n900', size, tuple(col if i == 0 else PEACH)))
        put(c, t, (W - t.shape[1]) / 2, y, (16, 0.7, 5))
        y += t.shape[0] + 20


# ------------------------------------------------------------------ scene 1: the phone screen
def stocking_icon(s):
    """Simple product thumbnail: a red velvet stocking with a white cuff, on blush."""
    S = 4
    im = Image.new('RGBA', (s * S, s * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = s * S / 100
    red = (196, 22, 40, 255)
    d.polygon([(32 * k, 26 * k), (62 * k, 26 * k), (62 * k, 62 * k), (80 * k, 70 * k), (84 * k, 80 * k),
               (76 * k, 90 * k), (52 * k, 88 * k), (36 * k, 78 * k), (32 * k, 66 * k)], fill=red)
    d.ellipse([60 * k, 66 * k, 86 * k, 90 * k], fill=red)
    d.rounded_rectangle([27 * k, 12 * k, 67 * k, 30 * k], radius=6 * k, fill=(255, 255, 255, 255))
    d.ellipse([44 * k, 4 * k, 50 * k, 13 * k], outline=(255, 255, 255, 255), width=int(1.5 * k))
    im = im.resize((s, s), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255


def phone_ui(added=False):
    w, h = 560, 1200
    ui = np.ones((h, w, 4), np.float32)
    ui[..., :3] = hx('#FBF8F6')
    INKC = hx('#1E1A1D')
    st = trim(text('21:47', 'n800', 24, tuple(INKC)))
    paste(ui, st, 40, 30)
    hd = trim(text('Christmas decorations', 'n800', 26, tuple(INKC)))
    paste(ui, hd, 40, 92)
    ph = rrect(w - 60, 500, 26, BLUSH)
    ic = stocking_icon(420)
    paste(ph, ic, (ph.shape[1] - 420) / 2, 50)
    paste(ui, ph, 30, 150)
    t1 = trim(text('Red velvet stocking', 'n900', 40, tuple(INKC)))
    paste(ui, t1, 40, 685)
    t2 = trim(text('Plain white cuff, ready to personalise', 'n400', 24, tuple(INKC * 0.6 + 0.4)))
    paste(ui, t2, 40, 745)
    t3 = trim(text('Quantity: 1', 'n700', 26, tuple(INKC)))
    paste(ui, t3, 40, 800)
    bt = rrect(w - 80, 108, 54, GREEN if added else hx('#1E1A1D'))
    bl = trim(text('Added to basket' if added else 'Add to basket', 'n900', 36, tuple(WHITE)))
    paste(bt, bl, (bt.shape[1] - bl.shape[1]) / 2, 54 - bl.shape[0] / 2)
    paste(ui, bt, 40, 880)
    ring = np.zeros((140, w - 40, 4), np.float32)
    m = np.zeros(ring.shape[:2], np.float32)
    cv2.rectangle(m, (6, 6), (ring.shape[1] - 7, ring.shape[0] - 7), 1, 5, lineType=cv2.LINE_AA)
    ring[..., :3] = ORANGE
    ring[..., 3] = cv2.GaussianBlur(m, (0, 0), 1.2)
    if not added:
        paste(ui, ring, 20, 864, 0.85)
    return ui


def plate_dec1(added=False):
    a = load('s1_sofa.png')
    g = cv2.cvtColor((a * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    poly = np.zeros(g.shape, np.uint8)
    cv2.fillPoly(poly, [PHONE.astype(np.int32)], 255)
    poly = cv2.erode(poly, np.ones((5, 5), np.uint8))
    matte = ((g > 200) & (poly > 0)).astype(np.float32)          # thumbs and fingers stay on top
    matte = cv2.GaussianBlur(cv2.morphologyEx(matte, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), (0, 0), 1.2)
    screen = np.median(a[matte > 0.9], axis=0)
    warp_onto(a, phone_ui(added), PHONE, light=np.clip(screen / screen.max(), 0.85, 1) * 0.97, matte=matte)
    # a little screen glow on her hands and the cardigan
    glow = np.zeros(g.shape, np.float32)
    cv2.fillPoly(glow, [PHONE.astype(np.int32)], 1)
    glow = cv2.GaussianBlur(glow, (0, 0), 60) * (1 - matte)
    a = a + glow[..., None] * 0.08 * np.array([0.9, 0.95, 1.0], np.float32)
    return np.clip(a, 0, 1)


def scene_dec1():
    c = fit(plate_dec1())
    grad(c, 0.55, 0.0)
    top_pill(c, '1 DECEMBER')
    return c


# ------------------------------------------------------------------ scene 6: the agency card
def card_art():
    w, h = 640, 1150
    c = np.zeros((h, w, 4), np.float32)
    # a small holly sprig in brand colours
    S = 4
    sp = np.zeros((160 * S, 260 * S, 4), np.float32)
    for (cx, cy, ang, col) in [(80, 84, -24, GREEN), (180, 84, 24, GREEN * 0.82)]:
        m = np.zeros(sp.shape[:2], np.float32)
        cv2.ellipse(m, (cx * S, cy * S), (62 * S, 24 * S), ang, 0, 360, 1, -1)
        sp[..., :3] = np.where(m[..., None] > 0, col, sp[..., :3])
        sp[..., 3] = np.maximum(sp[..., 3], m)
    for cx, cy in [(116, 96), (146, 96), (131, 72)]:
        m = np.zeros(sp.shape[:2], np.float32)
        cv2.circle(m, (cx * S, cy * S), 19 * S, 1, -1)
        sp[..., :3] = np.where(m[..., None] > 0, MAG, sp[..., :3])
        sp[..., 3] = np.maximum(sp[..., 3], m)
    sp = cv2.resize(sp, (260, 160), interpolation=cv2.INTER_AREA)
    paste(c, sp, (w - 260) / 2, 150)
    y = 360
    for ln in ('Merry', 'Christmas'):
        t = trim(text(ln, 'n900', 104, tuple(PLUM)))
        paste(c, t, (w - t.shape[1]) / 2, y)
        y += t.shape[0] + 16
    ln = rrect(120, 8, 4, ORANGE)
    paste(c, ln, (w - 120) / 2, y + 30)
    t = trim(text('from all at', 'n700', 50, tuple(MAG)))
    paste(c, t, (w - t.shape[1]) / 2, y + 80)
    lg = R.logo_colour(430)
    paste(c, lg, (w - lg.shape[1]) / 2, y + 170)
    return c


def plate_card():
    a = load('s6_mantel.png')
    g = cv2.cvtColor((a * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
    paper = np.median(g[int(CARD[:, 1].min()) + 40:int(CARD[:, 1].max()) - 40,
                        int(CARD[:, 0].min()) + 40:int(CARD[:, 0].max()) - 40])
    light = np.clip(cv2.GaussianBlur(g, (0, 0), 25) / paper, 0.6, 1.1)[..., None]   # the card's own shading
    art = card_art()
    h, w = art.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), CARD)
    out = cv2.warpPerspective(art, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_CUBIC)
    al = out[..., 3:4] * 0.95
    ink = out[..., :3] * light * (a / np.maximum(g[..., None], 1e-3)) ** 0 * paper
    a = a * (1 - al) + ink * al
    return np.clip(a, 0, 1)


def scene_card():
    c = fit(plate_card())
    grad(c, 0.4, 0.0)
    return c


# ------------------------------------------------------------------ the story scenes
def scene_evenings():
    c = fit(load('s2_kitchen.png'))
    grad(c, 0.55, 0.55)
    top_pill(c, 'EVENINGS')
    quote(c, ['“He’s going to love that.”'], 1650, size=58)
    return c


def scene_eve():
    c = fit(load('s3_eve_fixed.png'))
    grad(c, 0.45, 0.0)
    top_pill(c, 'CHRISTMAS EVE')
    return c


def scene_morning():
    c = fit(load('morning_fixed.png'))
    grad(c, 0.45, 0.6)
    top_pill(c, 'CHRISTMAS MORNING')
    quote(c, ['“You did one for me?”'], 1650, size=66)
    return c


def scene_moment():
    c = fit(load('s5_moment.png'))
    grad(c, 0.3, 0.65)
    quote(c, ['“Course we did.', 'You’re here, aren’t you?”'], 1560, size=62)
    return c


def scene_end():
    c = fit(load('morning_fixed.png'))
    c[:] = cv2.GaussianBlur(c, (0, 0), 8)
    c[:] = c * 0.16 + PLUM * 0.84
    lg = R.logo_white(250)
    put(c, lg, (W - lg.shape[1]) / 2, 230, (8, 0.3, 3))
    y = 520
    for ln, col in (('This Christmas,', WHITE), ('a child is waiting', WHITE), ('for their name on', PEACH),
                    ('the fireplace.', PEACH)):
        t = trim(text(ln, 'n900', 84, tuple(col)))
        put(c, t, (W - t.shape[1]) / 2, y, (14, 0.4, 5))
        y += t.shape[0] + 20
    q = trim(text('Could it be at yours?', 'n800', 46, tuple(WHITE)))
    put(c, q, (W - q.shape[1]) / 2, y + 40, (10, 0.35, 4))
    bt = trim(text('Start your enquiry', 'n900', 40, tuple(WHITE)))
    pw, ph = bt.shape[1] + 90, 96
    pl = rrect(pw, ph, ph // 2, MAG)
    paste(pl, bt, 45, (ph - bt.shape[0]) / 2)
    py = y + 160
    put(c, pl, (W - pw) / 2, py, (14, 0.4, 6))
    no = trim(text('It carries no obligation', 'n700', 28, tuple(BLUSH)))
    paste(c, no, (W - no.shape[1]) / 2, py + ph + 22)
    ct = trim(text('0161 241 1332  ·  organicfostering.co.uk', 'n800', 32, tuple(WHITE)))
    paste(c, ct, (W - ct.shape[1]) / 2, py + ph + 110)
    al = trim(text('You give the welcome. We support you with an allowance of £430.88 a week*', 'n700', 22,
                   tuple(BLUSH)))
    paste(c, al, (W - al.shape[1]) / 2, H - 260)
    fp = trim(text('*For each child in your care, to help meet their everyday needs. £22,405.76 a year, based on', 'n700',
                   17, tuple(BLUSH * 0.8 + PLUM * 0.2)))
    paste(c, fp, (W - fp.shape[1]) / 2, H - 222)
    fp2 = trim(text('continuous placements for 52 weeks at the same allowance rate.', 'n700', 17,
                    tuple(BLUSH * 0.8 + PLUM * 0.2)))
    paste(c, fp2, (W - fp2.shape[1]) / 2, H - 196)
    return c


SCENES = [('01_december', scene_dec1), ('02_evenings', scene_evenings), ('03_christmas_eve', scene_eve),
          ('04_christmas_morning', scene_morning), ('05_you_are_here', scene_moment), ('06_the_card', scene_card),
          ('07_end', scene_end)]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    thumbs = []
    for name, fn in SCENES:
        img = fn()
        Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f'{OUT}/{name}.jpg', quality=93)
        thumbs.append(cv2.resize(img, (360, 640), interpolation=cv2.INTER_AREA))
        print('saved', name)
    gap = 16
    sheet = np.ones((640 + 2 * gap, len(thumbs) * (360 + gap) + gap, 3), np.float32) * BLUSH
    for i, t in enumerate(thumbs):
        sheet[gap:gap + 640, gap + i * (360 + gap):gap + i * (360 + gap) + 360] = t
    Image.fromarray((np.clip(sheet, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f'{OUT}/scenes_overview.jpg', quality=90)
