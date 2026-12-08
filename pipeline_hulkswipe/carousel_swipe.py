"""Hulk Marketing carousel "Swipe to lose a customer" - 7 slides, 1080x1350 (4:5).
The carousel is the customer journey: each swipe is one more tap on a small bakery's online presence, and a counter of
10 customers drops as things break (broken link in bio, wrong Google hours, slow site, PDF menu, no order button).
The last slide shows the fixed journey and the free-audit CTA. Every phone screen is drawn in code; the bakery photos
are reused from workspace_hulkcar (no new generations). -> reel/hulk_marketing/swipe_to_lose/"""
import os, importlib.util, zipfile
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
_s = importlib.util.spec_from_file_location('rm', os.path.join(ROOT, 'pipeline_hulkmap', 'reel_map.py'))
RM = importlib.util.module_from_spec(_s)
_s.loader.exec_module(RM)
CT = RM.CT
text, paste, rrect, hx = CT.text, CT.paste, CT.rrect, CT.hx
INK, LIME, GREEN, WHITE, OFF = RM.INK, RM.LIME, RM.GREEN, RM.WHITE, RM.OFF
RED = hx('#E0544B')
GREY = hx('#3A3F45')
MUTE = hx('#9AA0A6')
W, H = 1080, 1350
IMG = f'{ROOT}/workspace_hulkcar/img'
OUT = f'{ROOT}/reel/hulk_marketing/swipe_to_lose'
SW, SH = 380, 800                       # phone screen
DEJAVU = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
DEJAVUB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'


# ------------------------------------------------------------------ basics
def trim(t):
    ys, xs = np.where(t[..., 3] > 0.02)
    return t[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def T(s, w, size, col, track=0.0):
    return trim(text(s, w, size, tuple(col), track))


def soft_shadow(t, blur=12, op=0.55):
    m = np.pad(t[..., 3], blur * 2)
    m = cv2.GaussianBlur(m, (0, 0), blur) * op
    return np.dstack([np.zeros(m.shape + (3,), np.float32), m])


def put(c, t, x, y, sh=(14, 0.6, 5), a=1.0):
    if sh:
        s = soft_shadow(t, sh[0], sh[1])
        paste(c, s, x - (s.shape[1] - t.shape[1]) / 2, y - (s.shape[0] - t.shape[0]) / 2 + sh[2], a)
    paste(c, t, x, y, a)


def glyph(ch, size, col, font=DEJAVU):
    f = ImageFont.truetype(font, size)
    im = Image.new('L', (size * 2, size * 2), 0)
    ImageDraw.Draw(im).text((size // 3, size // 3), ch, font=f, fill=255)
    a = np.asarray(im, np.float32) / 255
    ys, xs = np.where(a > 0.03)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return np.dstack([np.ones(a.shape + (3,), np.float32) * col, a])


def photo(name, w, h, fx=0.5, fy=0.5, r=0):
    a = np.asarray(Image.open(f'{IMG}/{name}').convert('RGB'), np.float32) / 255
    ih, iw = a.shape[:2]
    s = max(w / iw, h / ih)
    a = cv2.resize(a, (int(iw * s + 1), int(ih * s + 1)), interpolation=cv2.INTER_AREA)
    x0 = int((a.shape[1] - w) * fx)
    y0 = int((a.shape[0] - h) * fy)
    a = a[y0:y0 + h, x0:x0 + w]
    m = rrect(w, h, r, WHITE)[..., 3] if r else np.ones((h, w), np.float32)
    return np.dstack([a, m])


def disc(d, col):
    m = np.zeros((d * 4, d * 4), np.float32)
    cv2.circle(m, (d * 2, d * 2), d * 2 - 2, 1, -1, cv2.LINE_AA)
    m = cv2.resize(m, (d, d), interpolation=cv2.INTER_AREA)
    return np.dstack([np.ones((d, d, 3), np.float32) * col, m])


def ring(d, col, th):
    m = np.zeros((d * 4, d * 4), np.float32)
    cv2.circle(m, (d * 2, d * 2), d * 2 - th * 2 - 2, 1, th * 4, cv2.LINE_AA)
    m = cv2.resize(m, (d, d), interpolation=cv2.INTER_AREA)
    return np.dstack([np.ones((d, d, 3), np.float32) * col, m])


def screen(bg=WHITE):
    s = np.zeros((SH, SW, 4), np.float32)
    s[..., :3] = bg
    s[..., 3] = 1
    return s


def status_bar(s, dark=False):
    col = WHITE if dark else INK
    paste(s, T('9:41', 'psb', 17, col), 34, 18)
    for i in range(4):                                       # signal bars
        paste(s, rrect(4, 5 + i * 3, 1, col), SW - 92 + i * 6, 32 - (5 + i * 3))
    paste(s, rrect(26, 13, 4, col, 0.9), SW - 58, 19)        # battery
    paste(s, rrect(2, 5, 1, col), SW - 31, 23)


# ------------------------------------------------------------------ the phone screens
def scr_instagram():
    s = screen()
    status_bar(s)
    av = disc(40, hx('#F1E2CF'))
    paste(av, ring(40, GREEN, 2), 0, 0)
    paste(av, T('C&', 'pb', 13, INK), 9, 13)
    paste(s, av, 16, 62)
    paste(s, T('crumbandco', 'psb', 17, INK), 66, 66)
    paste(s, T('Local bakery', 'pr', 13, MUTE), 66, 88)
    paste(s, T('•••', 'pb', 14, INK), SW - 44, 74)
    paste(s, photo('pastries.png', SW, SW, 0.45, 0.55), 0, 116)
    y = 116 + SW + 14
    paste(s, glyph('♥', 26, RED), 16, y)
    paste(s, glyph('○', 25, INK), 58, y)
    paste(s, glyph('➤', 24, INK), 98, y)
    paste(s, glyph('⚐', 24, INK), SW - 38, y)
    y += 42
    paste(s, T('2,481 likes', 'psb', 16, INK), 16, y)
    y += 30
    for ln in (('crumbandco', 'Cinnamon buns, fresh every'), ('', 'morning. Christmas orders are'), ('', 'open now.')):
        x = 16
        if ln[0]:
            t = T(ln[0], 'psb', 15, INK)
            paste(s, t, x, y)
            x += t.shape[1] + 7
        paste(s, T(ln[1], 'pr', 15, INK), x, y)
        y += 24
    t = T('Tap the link in bio to order', 'psb', 15, hx('#1D6FE0'))
    paste(s, t, 16, y)
    LINK = (16 + t.shape[1] / 2, y + t.shape[0] / 2)
    y += 34
    paste(s, T('View all 86 comments', 'pr', 14, MUTE), 16, y)
    return s, LINK


def browser_bar(s, url, lock=True):
    bar = rrect(SW - 28, 40, 20, hx('#ECEEF1'))
    paste(s, bar, 14, 56)
    if lock:
        paste(s, glyph('\U0001F512' if False else '▣', 13, MUTE), 30, 69)
    t = T(url, 'pm', 14, hx('#3C4046'))
    paste(s, t, (SW - t.shape[1]) / 2 + 6, 76 - t.shape[0] / 2)


def scr_404():
    s = screen()
    status_bar(s)
    browser_bar(s, 'crumbandco.co.uk/xmas-orders')
    big = T('404', 'pb', 120, hx('#D9DCE0'))
    paste(s, big, (SW - big.shape[1]) / 2, 220)
    sad = ring(110, hx('#D9DCE0'), 4)
    for ex in (40, 70):
        paste(sad, disc(9, hx('#D9DCE0')), ex - 4, 40)
    m = np.zeros((110, 110), np.float32)
    cv2.ellipse(m, (55, 82), (22, 12), 0, 200, 340, 1, 4, cv2.LINE_AA)
    paste(sad, np.dstack([np.ones((110, 110, 3), np.float32) * hx('#D9DCE0'), m]), 0, 0)
    paste(s, sad, (SW - 110) / 2, 390)
    for i, (ln, w, sz, col) in enumerate((('Page not found', 'pb', 26, INK),
                                          ("This page doesn't exist", 'pr', 16, MUTE),
                                          ('or has been moved.', 'pr', 16, MUTE))):
        t = T(ln, w, sz, col)
        paste(s, t, (SW - t.shape[1]) / 2, 530 + i * 34 + (8 if i else 0))
    b = rrect(200, 50, 25, hx('#ECEEF1'))
    bt = T('Back to home', 'psb', 15, hx('#3C4046'))
    paste(b, bt, (200 - bt.shape[1]) / 2, 25 - bt.shape[0] / 2)
    paste(s, b, (SW - 200) / 2, 650)
    return s


def scr_google():
    s = screen()
    status_bar(s)
    g = T('Google', 'pb', 30, hx('#4A4F55'))
    paste(s, g, (SW - g.shape[1]) / 2, 58)
    bar = rrect(SW - 28, 46, 23, WHITE)
    m = rrect(SW - 28, 46, 23, WHITE)[..., 3]
    edge = m - cv2.erode(m, np.ones((3, 3), np.uint8))
    bar[..., :3] = np.where(edge[..., None] > 0.3, hx('#DADCE0'), bar[..., :3])
    paste(s, bar, 14, 108)
    paste(s, ring(18, MUTE, 2), 30, 122)
    paste(s, T('crumb and co bakery', 'pm', 15, INK), 58, 122)
    y = 176
    paste(s, photo('shop_good.png', 172, 140, 0.5, 0.35, 12), 14, y)
    paste(s, photo('pastries.png', 96, 66, 0.3, 0.5, 10), 192, y)
    paste(s, photo('baker.png', 96, 66, 0.5, 0.4, 10), 192, y + 74)
    paste(s, photo('counter.png', 74, 140, 0.4, 0.6, 10), 294, y)
    y += 156
    paste(s, T('Crumb & Co. Bakery', 'pb', 22, INK), 16, y)
    y += 36
    paste(s, T('4.6', 'pm', 15, INK), 16, y)
    for i in range(5):
        paste(s, glyph('★', 15, hx('#F4B400') if i < 4 else hx('#E8C26A')), 44 + i * 17, y + 1)
    paste(s, T('(128) · Bakery', 'pr', 15, MUTE), 136, y)
    y += 34
    cl = T('Closed', 'psb', 17, RED)
    paste(s, cl, 16, y)
    paste(s, T('· Opens Mon 9am', 'pr', 16, hx('#3C4046')), 16 + cl.shape[1] + 6, y)
    y += 30
    paste(s, T('Hours last updated: June', 'pr', 13, MUTE), 16, y)
    y += 40
    for i, (lab, gl) in enumerate((('Directions', '➤'), ('Call', '☎'), ('Website', '◎'))):
        x = 16 + i * 120
        b = rrect(108, 74, 16, hx('#E8F0FE'))
        ic = glyph(gl, 20, hx('#1D6FE0'))
        paste(b, ic, (108 - ic.shape[1]) / 2, 12)
        t = T(lab, 'pm', 13, hx('#1D6FE0'))
        paste(b, t, (108 - t.shape[1]) / 2, 46)
        paste(s, b, x, y)
    y += 96
    for k in range(3):
        paste(s, rrect(SW - 32, 12, 6, hx('#EEF0F2')), 16, y + k * 26)
    # a red "closed?" stamp across the hours
    st = np.zeros((70, 230, 4), np.float32)
    bm = np.zeros((280, 920), np.float32)
    cv2.rectangle(bm, (12, 12), (907, 267), 1, 20, cv2.LINE_AA)
    edge = cv2.resize(bm, (230, 70), interpolation=cv2.INTER_AREA)
    fill = rrect(222, 62, 6, WHITE)[..., 3]
    st[4:66, 4:226, 3] = fill * 0.92
    st[..., :3] = WHITE
    st[..., :3] = st[..., :3] * (1 - edge[..., None]) + RED * edge[..., None]
    st[..., 3] = np.maximum(st[..., 3], edge)
    tt = T('CLOSED?', 'pb', 34, RED, 0.06)
    paste(st, tt, (230 - tt.shape[1]) / 2, 35 - tt.shape[0] / 2)
    st = rot(st, 12)
    st[..., 3] *= 0.85
    paste(s, st, 135, 418)
    return s


def scr_loading():
    s = screen()
    status_bar(s)
    browser_bar(s, 'crumbandco.co.uk')
    paste(s, rrect(int(SW * 0.28), 4, 2, hx('#1D6FE0')), 0, 102)
    for k, (x, y, w, h) in enumerate(((16, 130, SW - 32, 190), (16, 340, 220, 22), (16, 374, 300, 14), (16, 398, 260, 14),
                                      (16, 450, 168, 150), (196, 450, 168, 150), (16, 620, SW - 32, 14), (16, 644, 240, 14))):
        paste(s, rrect(w, h, 10 if h > 30 else 7, hx('#EEF0F2')), x, y)
    sp = np.zeros((96, 96, 4), np.float32)
    for i in range(12):
        ang = i * np.pi / 6
        m = np.zeros((96 * 4, 96 * 4), np.float32)
        p0 = (int(192 + 70 * np.cos(ang)), int(192 + 70 * np.sin(ang)))
        p1 = (int(192 + 150 * np.cos(ang)), int(192 + 150 * np.sin(ang)))
        cv2.line(m, p0, p1, 1, 26, cv2.LINE_AA)
        m = cv2.resize(m, (96, 96), interpolation=cv2.INTER_AREA) * (0.15 + 0.85 * i / 11)
        sp[..., :3] = INK * 0.75
        sp[..., 3] = np.maximum(sp[..., 3], m)
    paste(s, sp, (SW - 96) / 2, 330)
    t = T('Loading...', 'psb', 18, hx('#3C4046'))
    paste(s, t, (SW - t.shape[1]) / 2, 446)
    timer = rrect(176, 54, 27, RED)
    tt = T('0:09.2s', 'pb', 24, WHITE)
    paste(timer, glyph('⏱', 22, WHITE, DEJAVU), 18, 15)
    paste(timer, tt, 52, 27 - tt.shape[0] / 2)
    paste(s, timer, (SW - 176) / 2, 700)
    return s


def scr_pdf():
    s = screen(hx('#525659'))
    status_bar(s, dark=True)
    top = np.zeros((44, SW, 4), np.float32)
    top[..., :3] = hx('#323639')
    top[..., 3] = 1
    paste(top, T('menu_FINAL_v3 (2).pdf', 'pm', 14, WHITE), 16, 14)
    paste(top, T('1 / 4', 'pm', 14, hx('#BBBFC4')), SW - 56, 14)
    paste(s, top, 0, 52)
    pw, ph = 560, 780                                        # an over-zoomed page, cropped by the screen
    page = np.ones((ph, pw, 3), np.float32) * hx('#FBF8F2')
    pg = np.dstack([page, np.ones((ph, pw), np.float32)])
    paste(pg, T('CRUMB & CO.', 'pb', 46, hx('#2A2522'), 0.08), 60, 40)
    paste(pg, T('BAKERY MENU  ·  AUTUMN', 'psb', 20, hx('#6B625B'), 0.1), 62, 104)
    y = 160
    items = ['Cinnamon bun', 'Almond croissant', 'Sourdough loaf', 'Pain au chocolat', 'Sausage roll', 'Carrot cake slice',
             'Flat white', 'Hot chocolate']
    for i, it in enumerate(items):
        paste(pg, T(it, 'psb', 26, hx('#2A2522')), 60, y)
        paste(pg, T(f'£{2.4 + i * 0.35:.2f}', 'psb', 26, hx('#2A2522')), pw - 150, y)
        paste(pg, T('Lorem ipsum dolor sit amet, consectetur', 'pr', 16, hx('#7A716A')), 60, y + 38)
        y += 76
    pimg = pg[..., :3]
    pimg = cv2.GaussianBlur(pimg, (0, 0), 3.2)                # a low-res scan, blown up
    small = cv2.resize(pimg, (pw // 5, ph // 5), interpolation=cv2.INTER_AREA)
    ok, enc = cv2.imencode('.jpg', (small * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 22])
    small = cv2.imdecode(enc, 1).astype(np.float32) / 255
    pimg = cv2.resize(small, (pw, ph), interpolation=cv2.INTER_LINEAR)
    pg = np.dstack([pimg, np.ones((ph, pw), np.float32)])
    paste(s, pg, -60, 110)
    # pinch gesture
    for (x, y) in ((110, 470), (250, 330)):
        paste(s, disc(46, WHITE * 0.95), x, y, 0.8)
        paste(s, ring(64, LIME, 3), x - 9, y - 9)
    arr = np.zeros((200, 200), np.float32)
    cv2.line(arr, (40, 160), (160, 40), 1, 4, cv2.LINE_AA)
    for (a, b) in (((40, 160), (40, 120)), ((40, 160), (80, 160)), ((160, 40), (120, 40)), ((160, 40), (160, 80))):
        cv2.line(arr, a, b, 1, 4, cv2.LINE_AA)
    paste(s, np.dstack([np.ones((200, 200, 3), np.float32) * LIME, arr]), 90, 300)
    return s


def scr_call():
    s = screen()
    yy = np.linspace(0, 1, SH, dtype=np.float32)[:, None, None]
    s[..., :3] = hx('#2B3138') * (1 - yy) + hx('#121518') * yy
    status_bar(s, dark=True)
    av = disc(110, hx('#F1E2CF'))
    t = T('C&', 'pb', 38, INK)
    paste(av, t, (110 - t.shape[1]) / 2, (110 - t.shape[0]) / 2)
    paste(s, av, (SW - 110) / 2, 120)
    for i, (ln, w, sz, col) in enumerate((('Crumb & Co. Bakery', 'psb', 26, WHITE), ('0161 496 0732', 'pr', 17, hx('#BBBFC4')))):
        t = T(ln, w, sz, col)
        paste(s, t, (SW - t.shape[1]) / 2, 250 + i * 42)
    t = T('No answer', 'psb', 22, RED)
    paste(s, t, (SW - t.shape[1]) / 2, 352)
    t = T('Call ended · 3rd attempt', 'pr', 15, hx('#BBBFC4'))
    paste(s, t, (SW - t.shape[1]) / 2, 388)
    vm = rrect(SW - 56, 92, 18, hx('#2E343B'))
    paste(vm, glyph('▶', 18, WHITE), 20, 36)
    for k in range(26):
        h = int(8 + 22 * abs(np.sin(k * 1.7)) * (0.4 + 0.6 * abs(np.sin(k * 0.45))))
        paste(vm, rrect(4, h, 2, hx('#8E949A')), 56 + k * 8, 46 - h // 2)
    paste(vm, T("Sorry we're busy, leave a message", 'pr', 12, hx('#BBBFC4')), 56, 70)
    paste(s, vm, 28, 448)
    for i, (gl, col) in enumerate((('☎', RED),)):
        b = disc(76, col)
        ic = glyph(gl, 34, WHITE)
        paste(b, ic, (76 - ic.shape[1]) / 2, (76 - ic.shape[0]) / 2)
        paste(s, b, (SW - 76) / 2, 640)
    return s


def scr_fixed():
    s = screen()
    status_bar(s)
    browser_bar(s, 'crumbandco.co.uk')
    hero = photo('baker.png', SW, 250, 0.5, 0.32)
    yy = np.linspace(0, 1, 250, dtype=np.float32)[:, None, None]
    hero[..., :3] = hero[..., :3] * (1 - 0.65 * yy ** 1.6)
    paste(hero, T('Crumb & Co.', 'pb', 34, WHITE), 18, 168)
    paste(hero, T('Baked fresh every morning', 'pm', 14, WHITE), 20, 216)
    paste(s, hero, 0, 104)
    y = 372
    o = rrect(118, 30, 15, hx('#E4F8D8'))
    ot = T('Open now', 'psb', 14, hx('#2E7D0E'))
    paste(o, ot, (118 - ot.shape[1]) / 2, 15 - ot.shape[0] / 2)
    paste(s, o, 18, y)
    paste(s, T('7am to 5pm · 4.6 ★ (128)', 'pm', 14, hx('#3C4046')), 148, y + 6)
    y += 50
    b = rrect(SW - 36, 64, 32, LIME)
    bt = T('Order for Christmas', 'pb', 20, INK)
    paste(b, bt, (SW - 36 - bt.shape[1]) / 2, 32 - bt.shape[0] / 2)
    paste(s, b, 18, y)
    y += 84
    for nm, pr, ph in (('Cinnamon bun', '£2.40', 'pastries.png'), ('Almond croissant', '£2.75', 'baker.png'),
                       ('Sourdough loaf', '£4.50', 'counter.png')):
        paste(s, photo(ph, 64, 64, 0.3, 0.5, 12), 18, y)
        paste(s, T(nm, 'psb', 16, INK), 96, y + 10)
        paste(s, T(pr, 'pm', 14, MUTE), 96, y + 36)
        pl = disc(34, INK)
        paste(pl, T('+', 'pb', 20, LIME), 10, 5)
        paste(s, pl, SW - 54, y + 15)
        y += 82
    t = T('Loads in 1.2s', 'psb', 13, hx('#2E7D0E'))
    paste(s, t, (SW - t.shape[1]) / 2, SH - 40)
    return s


# ------------------------------------------------------------------ phone and slide furniture
def rot(t, deg):
    h, w = t.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), deg, 1.0)
    cs, sn = abs(M[0, 0]), abs(M[0, 1])
    nw, nh = int(w * cs + h * sn) + 4, int(w * sn + h * cs) + 4
    M[0, 2] += nw / 2 - w / 2
    M[1, 2] += nh / 2 - h / 2
    return cv2.warpAffine(t, M, (nw, nh), flags=cv2.INTER_CUBIC)


def phone(scr, deg=0.0):
    b = 14
    pw, ph = SW + 2 * b, SH + 2 * b
    body = rrect(pw, ph, 62, hx('#1B1F24'))
    paste(body, rrect(pw - 4, ph - 4, 60, hx('#0B0D0F')), 2, 2)
    m = rrect(SW, SH, 50, WHITE)[..., 3]
    sc = scr.copy()
    sc[..., 3] *= m
    paste(body, sc, b, b)
    paste(body, rrect(104, 30, 15, hx('#0B0D0F')), (pw - 104) / 2, b + 10)       # dynamic island
    for (x, y, h_) in ((-3, 180, 70), (-3, 270, 70), (pw - 1, 220, 110)):        # side buttons
        pass
    return rot(body, deg) if deg else body


def person(col, x_mark=None):
    s = 4
    m = np.zeros((56 * s, 44 * s), np.float32)
    cv2.circle(m, (22 * s, 14 * s), 11 * s, 1, -1, cv2.LINE_AA)
    cv2.ellipse(m, (22 * s, 52 * s), (20 * s, 22 * s), 0, 180, 360, 1, -1, cv2.LINE_AA)
    m = cv2.resize(m, (44, 56), interpolation=cv2.INTER_AREA)
    p = np.dstack([np.ones((56, 44, 3), np.float32) * col, m])
    if x_mark is not None:
        xm = np.zeros((26 * s, 26 * s), np.float32)
        cv2.line(xm, (5 * s, 5 * s), (21 * s, 21 * s), 1, 4 * s, cv2.LINE_AA)
        cv2.line(xm, (21 * s, 5 * s), (5 * s, 21 * s), 1, 4 * s, cv2.LINE_AA)
        xm = cv2.resize(xm, (26, 26), interpolation=cv2.INTER_AREA)
        paste(p, np.dstack([np.ones((26, 26, 3), np.float32) * x_mark, xm]), 18, 0)
    return p


def counter(c, left, prev, y, label=None):
    gap = 62
    x0 = (W - (10 * gap - 18)) / 2
    for i in range(10):
        if i < left:
            p = person(LIME)
        elif i < prev:
            p = person(RED, WHITE)                       # lost on this tap
        else:
            p = person(GREY)
        put(c, p, x0 + i * gap, y, None)
    if label is None:
        n = T(f'{left}', 'pb', 30, LIME if left == 10 else (RED if left == 0 else WHITE))
        a = T('Customers left: ', 'psb', 26, MUTE)
        b = T(' of 10', 'psb', 26, MUTE)
        g = 10
        tw = a.shape[1] + n.shape[1] + b.shape[1] + 2 * g
        x = (W - tw) / 2
        yy = y + 74
        paste(c, a, x, yy + 4)
        paste(c, n, x + a.shape[1] + g, yy)
        paste(c, b, x + a.shape[1] + n.shape[1] + 2 * g, yy + 4)
    else:
        t = T(label, 'psb', 26, MUTE)
        paste(c, t, (W - t.shape[1]) / 2, y + 81)


def background(seed=0):
    c = np.ones((H, W, 3), np.float32) * INK
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-(((xx - 540) / 520) ** 2 + ((yy - 760) / 520) ** 2)) * 0.10
    c += g[..., None] * LIME
    dots = np.zeros((H, W), np.float32)
    dots[::36, ::36] = 1
    dots = cv2.dilate(dots, np.ones((3, 3), np.uint8)) * 0.05
    c = c * (1 - dots[..., None]) + LIME * dots[..., None]
    return c


def header(c, k, n=7):
    lg = RM.logo(210)
    put(c, lg, 60, 50, (8, 0.4, 3))
    t = T(f'{k:02d} / {n:02d}', 'pbo', 22, MUTE, 0.1)
    paste(c, t, W - 60 - t.shape[1], 62)


def headline(c, l1, l2, y=150, tag=None, size=64):
    if tag:
        p = rrect(10, 10, 5, LIME)
        tt = T(tag, 'pb', 22, INK, 0.12)
        p = rrect(tt.shape[1] + 40, 42, 21, LIME)
        paste(p, tt, 20, 21 - tt.shape[0] / 2)
        put(c, p, 60, y, None)
        y += 66
    for ln, col in ((l1, WHITE), (l2, LIME)):
        t = T(ln, 'pb', size, col, -0.01)
        if t.shape[1] > W - 120:
            t = T(ln, 'pb', int(size * (W - 120) / t.shape[1]), col, -0.01)
        put(c, t, 60, y, (16, 0.6, 6))
        y += t.shape[0] + 14
    return y


def swipe_hint(c):
    t = T('SWIPE', 'pb', 20, LIME, 0.16)
    a = RM_arrow(28)
    x = W - 60 - t.shape[1] - 38
    paste(c, t, x, 1296)
    paste(c, a, x + t.shape[1] + 10, 1294)


def RM_arrow(s):
    m = np.zeros((s * 4, s * 4), np.float32)
    cv2.line(m, (8, s * 2), (s * 4 - 10, s * 2), 1, 10, cv2.LINE_AA)
    cv2.line(m, (s * 4 - 44, s * 2 - 34), (s * 4 - 10, s * 2), 1, 10, cv2.LINE_AA)
    cv2.line(m, (s * 4 - 44, s * 2 + 34), (s * 4 - 10, s * 2), 1, 10, cv2.LINE_AA)
    m = cv2.resize(m, (s, s), interpolation=cv2.INTER_AREA)
    return np.dstack([np.ones((s, s, 3), np.float32) * LIME, m])


def place_phone(c, scr, deg, cx=540, top=None):
    p = phone(scr, deg)
    sh = soft_shadow(p, 30, 0.7)
    y = top
    paste(c, sh, cx - sh.shape[1] / 2, y - (sh.shape[0] - p.shape[0]) / 2 + 18)
    paste(c, p, cx - p.shape[1] / 2, y)
    return p


def fit_phone_scale(scr, k):
    h, w = scr.shape[:2]
    return cv2.resize(scr, (int(w * k), int(h * k)), interpolation=cv2.INTER_AREA)


def tap_mark(scr, x, y):
    for d, a in ((70, 0.35), (44, 0.9)):
        paste(scr, disc(d, LIME), x - d / 2, y - d / 2, a)


# ------------------------------------------------------------------ slides
TAPS = [  # (tag, line 1, line 2, screen fn, left, prev, tilt)
    ('TAP 1', 'They tap your link in bio.', "It's broken.", scr_404, 9, 10, 3.0),
    ('TAP 2', 'So they Google you.', "It says you're closed.", scr_google, 7, 9, -3.0),
    ('TAP 3', 'They find your website.', 'Still loading...', scr_loading, 4, 7, 3.0),
    ('TAP 4', 'Your menu is a PDF.', 'Pinch. Zoom. Squint.', scr_pdf, 2, 4, -3.0),
    ('TAP 5', "There's no order button.", 'So they call. No answer.', scr_call, 0, 2, 3.0),
]
PH_SCALE = 0.95


def phone_slide(k, tag, l1, l2, fn, left, prev, tilt):
    c = background(k)
    header(c, k)
    y = headline(c, l1, l2, 132, tag, 58)
    scr = fn()
    p = phone(scr, tilt)
    p = fit_phone_scale(p, PH_SCALE)
    sh = soft_shadow(p, 30, 0.7)
    top = y + 22
    paste(c, sh, 540 - sh.shape[1] / 2, top - (sh.shape[0] - p.shape[0]) / 2 + 18)
    paste(c, p, 540 - p.shape[1] / 2, top)
    # ink fade so the phone bottom tucks under the counter
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    f = np.clip((yy - 1110) / 80, 0, 1) ** 1.2 * 0.94
    c[:] = c * (1 - f) + INK * f
    counter(c, left, prev, 1180)
    swipe_hint(c)
    return c


def slide_cover():
    c = background(1)
    header(c, 1)
    y = 132
    for ln, col, sz in (('Swipe to', WHITE, 104), ('lose a', WHITE, 104), ('customer.', LIME, 104)):
        t = T(ln, 'pb', sz, col, -0.02)
        put(c, t, 60, y, (16, 0.6, 6))
        y += t.shape[0] + 10
    sub = ['10 people want to order', 'from a small bakery.', 'Count how many make it.']
    yy = y + 30
    for ln in sub:
        t = T(ln, 'psb', 30, hx('#C9CED3'))
        paste(c, t, 60, yy)
        yy += t.shape[0] + 12
    scr, link = scr_instagram()
    tap_mark(scr, link[0], link[1])
    p = phone(scr, -6.0)
    p = fit_phone_scale(p, 0.78)
    sh = soft_shadow(p, 30, 0.7)
    x0, top = W - p.shape[1] + 70, 300
    paste(c, sh, x0 - (sh.shape[1] - p.shape[1]) / 2, top - (sh.shape[0] - p.shape[0]) / 2 + 18)
    paste(c, p, x0, top)
    yy_ = np.arange(H, dtype=np.float32)[:, None, None]
    f = np.clip((yy_ - 1080) / 90, 0, 1) ** 1.2 * 0.92
    c[:] = c * (1 - f) + INK * f
    counter(c, 10, 10, 1180, '10 customers, ready to order')
    swipe_hint(c)
    return c


def slide_cta():
    c = background(7)
    header(c, 7)
    y = 132
    for ln, col in (('Every tap is a', WHITE), ('chance to lose them.', WHITE), ('We fix the taps.', LIME)):
        t = T(ln, 'pb', 62, col, -0.01)
        put(c, t, 60, y, (16, 0.6, 6))
        y += t.shape[0] + 12
    p = fit_phone_scale(phone(scr_fixed(), 3.0), 0.66)
    sh = soft_shadow(p, 30, 0.7)
    top = y + 30
    px = 650
    paste(c, sh, px - (sh.shape[1] - p.shape[1]) / 2, top - (sh.shape[0] - p.shape[0]) / 2 + 18)
    paste(c, p, px, top)
    # the fixed checklist
    cy = top + 30
    for ln in ('Link in bio that works', 'Right hours on Google', 'Site loads in 1.2s', 'A menu you can read',
               'An order button'):
        tk = disc(42, LIME)
        m = np.zeros((42 * 4, 42 * 4), np.float32)
        cv2.polylines(m, [np.array([[36, 88], [70, 122], [130, 54]], np.int32)], False, 1, 16, cv2.LINE_AA)
        m = cv2.resize(m, (42, 42), interpolation=cv2.INTER_AREA)
        paste(tk, np.dstack([np.ones((42, 42, 3), np.float32) * INK, m]), 0, 0)
        paste(c, tk, 60, cy)
        t = T(ln, 'psb', 27, WHITE)
        paste(c, t, 118, cy + 21 - t.shape[0] / 2)
        cy += 74
    yy_ = np.arange(H, dtype=np.float32)[:, None, None]
    f = np.clip((yy_ - 1040) / 90, 0, 1) ** 1.2 * 0.92
    c[:] = c * (1 - f) + INK * f
    # CTA pill (same build as the billboard post) + URL
    bt = T('Get my free audit', 'pb', 32, INK)
    ah = 30
    arr = np.zeros((ah * 4, ah * 4), np.float32)
    cv2.line(arr, (14, ah * 4 - 14), (ah * 4 - 14, 14), 1, 18, cv2.LINE_AA)
    cv2.line(arr, (40, 14), (ah * 4 - 14, 14), 1, 18, cv2.LINE_AA)
    cv2.line(arr, (ah * 4 - 14, 14), (ah * 4 - 14, ah * 4 - 40), 1, 18, cv2.LINE_AA)
    arr = cv2.resize(arr, (ah, ah), interpolation=cv2.INTER_AREA)
    arr = np.dstack([np.ones((ah, ah, 3), np.float32) * INK, arr])
    pw, ph = bt.shape[1] + ah + 18 + 72, 80
    pl = rrect(pw, ph, ph // 2, LIME)
    paste(pl, bt, 36, (ph - bt.shape[0]) / 2)
    paste(pl, arr, 36 + bt.shape[1] + 16, (ph - ah) / 2)
    glow = cv2.GaussianBlur(np.pad(pl[..., 3], 40), (0, 0), 18)
    gl = np.dstack([np.ones(glow.shape + (3,), np.float32) * LIME, glow * 0.45])
    py = 1110
    paste(c, gl, (W - pw) / 2 - 40, py - 40)
    paste(c, pl, (W - pw) / 2, py)
    url = T('hulkmarketing.co.uk/audit/', 'psb', 28, WHITE)
    paste(c, url, (W - url.shape[1]) / 2, py + ph + 26)
    t = T("We'll check every tap of your customer journey, free.", 'pm', 24, MUTE)
    paste(c, t, (W - t.shape[1]) / 2, py + ph + 80)
    return c


def build():
    slides = [slide_cover()]
    for i, d in enumerate(TAPS):
        slides.append(phone_slide(i + 2, *d))
    slides.append(slide_cta())
    return slides


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    slides = build()
    files = []
    for i, s in enumerate(slides):
        f = f'{OUT}/swipe_to_lose_{i + 1}.jpg'
        Image.fromarray((np.clip(s, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f, quality=94)
        files.append(f)
        print('saved', f)
    th = [cv2.resize(s, (360, 450), interpolation=cv2.INTER_AREA) for s in slides]
    gap = 14
    sheet = np.ones((450 + 2 * gap, len(th) * (360 + gap) + gap, 3), np.float32) * hx('#2A2F35')
    for i, t in enumerate(th):
        sheet[gap:gap + 450, gap + i * (360 + gap):gap + i * (360 + gap) + 360] = t
    Image.fromarray((np.clip(sheet, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f'{OUT}/preview_all_slides.jpg', quality=90)
    with zipfile.ZipFile(f'{OUT}/swipe_to_lose.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, os.path.basename(f))
