"""Organic Fostering static post "The Group Chat" - 1080x1350.
Hero photo: ElevenLabs Seedream 5 Lite 3K (workspace_ofchat/img/hero.png): a phone standing on a family kitchen
table under a pendant lamp, blank white screen. The family group chat is drawn here and warped onto the screen,
then the headline, logo, CTA and allowance line are set in Nunito in the brand colours.
-> reel/organic_fostering/group_chat/group_chat_post.jpg"""
import os, math, functools
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
WS = f'{ROOT}/workspace_ofchat'
FON = f'{ROOT}/workspace_sol/fonts'
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
OUT = f'{ROOT}/reel/organic_fostering/group_chat'
W, H = 1080, 1350

PLUM, MAG, ORANGE, GREEN, PEACH, BLUSH = '#5B174F', '#B7006E', '#FF6411', '#61A80A', '#FFD4BA', '#F6EAF3'


def nunito(w, size):
    return ImageFont.truetype(f'{FON}/Nunito-{w}.ttf', int(size))


@functools.lru_cache(None)
def emoji_img(ch, size):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((80, 80), ch, font=f, embedded_color=True, anchor='mm')
    bb = im.getbbox()
    im = im.crop(bb)
    s = size / max(im.size)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def is_emoji(ch):
    return ord(ch) > 0x2500


def draw_rich(img, xy, s, font, fill, esize=None):
    """text with colour emoji; returns end x"""
    d = ImageDraw.Draw(img)
    x, y = xy
    asc, desc = font.getmetrics()
    esize = esize or int(font.size * 1.05)
    for ch in s:
        if is_emoji(ch):
            if ord(ch) in (0xFE0F, 0x200D):
                continue
            e = emoji_img(ch, esize)
            img.alpha_composite(e, (int(x), int(y + asc - e.height * 0.86)))
            x += e.width + font.size * 0.08
        else:
            d.text((x, y), ch, font=font, fill=fill)
            x += font.getlength(ch)
    return x


def rich_len(s, font, esize=None):
    esize = esize or int(font.size * 1.05)
    t = 0
    for ch in s:
        if is_emoji(ch):
            if ord(ch) in (0xFE0F, 0x200D):
                continue
            t += emoji_img(ch, esize).width + font.size * 0.08
        else:
            t += font.getlength(ch)
    return t


def wrap(s, font, maxw):
    words, lines, cur = s.split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if rich_len(t, font) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


# ------------------------------------------------------------------ the chat screen
MSGS = [
    ('sys', 'Mum changed the group name to "The Khans + Leo"'),
    ('sys', 'Mum added Leo'),
    ('in', 'Gran', '#C2185B', 'Welcome Leo ❤️', '18:02'),
    ('out', 'Dad', None, 'Tea’s at 6 Leo. Fish fingers 🐟', '18:03'),
    ('in', 'Aisha', '#1E88E5', 'Bagsy Leo for game night 🎮', '18:04'),
    ('in', 'Gran', '#C2185B', 'Is there any help with costs?', '18:06'),
    ('in', 'Mum', '#E65100', 'There’s an allowance, £430.88 a week for each child in your care, to help meet their everyday needs 👍', '18:07'),
]


def chat_ui(w, h, design_w=390.0):
    """WhatsApp-style group chat (light mode), seen on Dad's phone. Sized in units of the screen width."""
    u = w / design_w                                           # design units (smaller design_w = bigger type)
    img = Image.new('RGBA', (w, h), '#EFEAE2')
    d = ImageDraw.Draw(img)
    # faint doodle wallpaper
    rng = np.random.default_rng(3)
    for _ in range(int(70 * h / w)):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        r = rng.uniform(5, 11) * u
        kind = rng.integers(0, 3)
        col = (222, 214, 202, 255)
        if kind == 0:
            d.ellipse([x - r, y - r, x + r, y + r], outline=col, width=max(1, int(1.4 * u)))
        elif kind == 1:
            d.line([x - r, y, x + r, y], fill=col, width=max(1, int(1.4 * u)))
            d.line([x, y - r, x, y + r], fill=col, width=max(1, int(1.4 * u)))
        else:
            d.arc([x - r, y - r, x + r, y + r], 200, 340, fill=col, width=max(1, int(1.4 * u)))
    # status bar + header
    hh = 104 * u
    d.rectangle([0, 0, w, hh], fill='#F7F5F3')
    d.line([0, hh, w, hh], fill='#DAD6D0', width=max(1, int(u)))
    f = nunito(700, 15 * u)
    d.text((22 * u, 14 * u), '18:07', font=f, fill='#111111')
    # battery + signal
    bx = w - 52 * u
    d.rounded_rectangle([bx, 17 * u, bx + 25 * u, 29 * u], radius=3 * u, outline='#111111', width=max(1, int(1.3 * u)))
    d.rectangle([bx + 2.5 * u, 19.5 * u, bx + 19 * u, 26.5 * u], fill='#111111')
    for i in range(4):
        d.rectangle([bx - 30 * u + i * 5 * u, (28 - 3 * i) * u, bx - 27 * u + i * 5 * u, 29 * u], fill='#111111')
    # back arrow, avatar, title
    cy = 72 * u
    d.line([18 * u, cy, 27 * u, cy - 9 * u], fill='#0B8A6F', width=max(2, int(2.4 * u)))
    d.line([18 * u, cy, 27 * u, cy + 9 * u], fill='#0B8A6F', width=max(2, int(2.4 * u)))
    av = 40 * u
    ax, ay = 38 * u, cy - av / 2
    d.ellipse([ax, ay, ax + av, ay + av], fill='#FFD4BA')
    e = emoji_img('🏡', int(24 * u))
    img.alpha_composite(e, (int(ax + av / 2 - e.width / 2), int(ay + av / 2 - e.height / 2)))
    d.text((ax + av + 12 * u, cy - 21 * u), 'The Khans + Leo', font=nunito(800, 18 * u), fill='#111111')
    d.text((ax + av + 12 * u, cy + 1 * u), 'Mum, Gran, Aisha, Leo, You', font=nunito(400, 13 * u), fill='#667781')
    # video / call icons
    ix = w - 78 * u
    d.rounded_rectangle([ix, cy - 8 * u, ix + 18 * u, cy + 8 * u], radius=3 * u, outline='#111111', width=max(1, int(1.8 * u)))
    d.polygon([(ix + 18 * u, cy - 2 * u), (ix + 25 * u, cy - 7 * u), (ix + 25 * u, cy + 7 * u), (ix + 18 * u, cy + 2 * u)], outline='#111111')
    px = w - 36 * u
    e = emoji_img('📞', int(18 * u))                            # call icon, drawn as a dark handset glyph
    gl = Image.new('RGBA', e.size, (17, 17, 17, 255))
    gl.putalpha(e.split()[3])
    img.alpha_composite(gl, (int(px - e.width / 2), int(cy - e.height / 2)))
    y = hh + 12 * u
    base, img = img, Image.new('RGBA', (w, int(h * 1.6)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for m in MSGS:
        if m[0] == 'sys':
            f = nunito(600, 12 * u)
            lines = wrap(m[1], f, w - 30 * u)
            bh = len(lines) * 18 * u + 12 * u
            bw = max(f.getlength(l) for l in lines) + 24 * u
            d.rounded_rectangle([w / 2 - bw / 2, y, w / 2 + bw / 2, y + bh], radius=8 * u, fill='#FFF6C9')
            for k, l in enumerate(lines):
                d.text((w / 2, y + 6 * u + k * 18 * u + 9 * u), l, font=f, fill='#54656F', anchor='mm')
            y += bh + 9 * u
            continue
        kind, who, col, body, tm = m
        out = kind == 'out'
        fb = nunito(600, 16.5 * u)
        fn = nunito(800, 13.5 * u)
        ft = nunito(400, 11 * u)
        maxw = w * 0.80
        lines = wrap(body, fb, maxw - 26 * u)
        lh = 22 * u
        name_h = 0 if out else 19 * u
        tw_time = ft.getlength(tm) + (22 * u if out else 0)
        last_w = rich_len(lines[-1], fb)
        inner_w = max(max(rich_len(l, fb) for l in lines), (fn.getlength(who) if not out else 0))
        extra_line = last_w + tw_time + 14 * u > inner_w + 2
        bw = max(inner_w, last_w + tw_time + 14 * u if not extra_line else inner_w) + 22 * u
        bw = min(bw, maxw)
        bh = name_h + len(lines) * lh + (16 * u if extra_line else 0) + 16 * u
        x0 = w - 12 * u - bw if out else 12 * u
        fill = '#D9FDD3' if out else '#FFFFFF'
        d.rounded_rectangle([x0, y, x0 + bw, y + bh], radius=9 * u, fill=fill)
        # tail
        if out:
            d.polygon([(x0 + bw - 4 * u, y), (x0 + bw + 8 * u, y), (x0 + bw - 4 * u, y + 12 * u)], fill=fill)
        else:
            d.polygon([(x0 + 4 * u, y), (x0 - 8 * u, y), (x0 + 4 * u, y + 12 * u)], fill=fill)
        ty = y + 7 * u
        if not out:
            d.text((x0 + 11 * u, ty - 1 * u), who, font=fn, fill=col)
            ty += name_h
        for l in lines:
            draw_rich(img, (x0 + 11 * u, ty), l, fb, '#111B21')
            ty += lh
        # time (+ blue ticks on Dad's)
        tx = x0 + bw - 10 * u - tw_time
        tyy = y + bh - 17 * u
        d.text((tx, tyy), tm, font=ft, fill='#667781')
        if out:
            kx = tx + ft.getlength(tm) + 5 * u
            for o in (0, 4.5 * u):
                d.line([kx + o, tyy + 8 * u, kx + o + 3.5 * u, tyy + 11.5 * u], fill='#53BDEB', width=max(1, int(1.6 * u)))
                d.line([kx + o + 3.5 * u, tyy + 11.5 * u, kx + o + 10 * u, tyy + 3.5 * u], fill='#53BDEB', width=max(1, int(1.6 * u)))
        y += bh + 7 * u
    # scroll so the newest message sits just above the input bar
    ib = h - 62 * u
    shift = min(0, ib - 10 * u - y)
    top = int(hh + 1)                                          # messages scroll under the header, never over it
    base.alpha_composite(img.crop((0, top - int(shift), w, h - int(shift))), dest=(0, top))
    img = base
    d = ImageDraw.Draw(img)
    y += shift
    # input bar
    d.rectangle([0, ib, w, h], fill='#F7F5F3')
    d.rounded_rectangle([12 * u, ib + 12 * u, w - 62 * u, ib + 50 * u], radius=19 * u, fill='#FFFFFF')
    d.text((50 * u, ib + 31 * u), 'Message', font=nunito(400, 16 * u), fill='#8696A0', anchor='lm')
    d.ellipse([w - 54 * u, ib + 9 * u, w - 10 * u, ib + 53 * u], fill='#1DAA61')
    cx, cyy = w - 32 * u, ib + 31 * u                          # mic
    d.rounded_rectangle([cx - 4 * u, cyy - 10 * u, cx + 4 * u, cyy + 3 * u], radius=4 * u, fill='#FFFFFF')
    d.arc([cx - 8 * u, cyy - 6 * u, cx + 8 * u, cyy + 7 * u], 0, 180, fill='#FFFFFF', width=max(1, int(2 * u)))
    d.line([cx, cyy + 7 * u, cx, cyy + 11 * u], fill='#FFFFFF', width=max(1, int(2 * u)))
    return img, y + 62 * u


# ------------------------------------------------------------------ the post
SCREEN = (887, 964, 1415, 2003)                                # white screen bbox in hero.png (2304x3072)
S = 0.814                                                      # crop scale -> screen about 430 px wide in the post
CX, TOP_Y = 1151, 801                                          # crop centre x and top y in hero.png


def screen_layer(hero):
    x0, y0, x1, y1 = SCREEN
    g = cv2.cvtColor(hero, cv2.COLOR_RGB2GRAY)
    m = (g > 235).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    i = 1 + np.argmax(st[1:, 4])
    mask = (lab == i).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8))
    mask = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 0.8)
    sw, sh = x1 - x0, y1 - y0
    ui, bottom = chat_ui(sw * 2, sh * 2, DESIGN_W)
    ui = np.asarray(ui.convert('RGB'), np.float32) / 255
    ui = cv2.resize(ui, (sw, sh), interpolation=cv2.INTER_AREA)
    # glass: a soft diagonal sheen and a slight warm cast from the lamp
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    sheen = np.clip(1 - np.abs((xx / sw * 0.9 + yy / sh * 0.45) - 0.55) / 0.12, 0, 1) * 0.06
    ui = np.clip(ui * np.array([1.0, 0.985, 0.95]) + sheen[..., None], 0, 1)
    out = hero.astype(np.float32) / 255
    a = mask[y0:y1, x0:x1, None]
    out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - a) + ui * a
    return out, bottom / 2 / sh


DESIGN_W = 366.0


def text_spr(s, font, fill):
    l, t, r, b = font.getbbox(s)
    im = Image.new('RGBA', (r + 8, b + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), s, font=font, fill=fill)
    return im


def compose():
    hero = np.asarray(Image.open(f'{WS}/img/hero.png').convert('RGB'))
    full, fill = screen_layer(hero)
    cw, ch = W / S, H / S
    x0 = CX - cw / 2
    M = np.array([[S, 0, -x0 * S], [0, S, -TOP_Y * S]], np.float32)
    c = cv2.warpAffine(full, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
    # bottom scrim for the type, and a gentle top scrim for the logo
    yy = np.arange(H, dtype=np.float32)[:, None, None]
    deep = np.array([0x16, 0x08, 0x14], np.float32) / 255
    k = np.clip((yy - 1000) / 230, 0, 1) ** 1.2 * 0.88
    c = c * (1 - k) + deep * k
    kt = np.clip((150 - yy) / 150, 0, 1) * 0.35
    c = c * (1 - kt) + deep * kt
    img = Image.fromarray((np.clip(c, 0, 1) * 255 + 0.5).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(img)
    # logo (white, top left)
    lg = Image.open(f'{ROOT}/workspace_three/web/logo.png').convert('RGBA')
    lw = 250
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    a = lg.split()[3]
    white = Image.new('RGBA', lg.size, (255, 255, 255, 255))
    white.putalpha(a)
    img.alpha_composite(white, (46, 40))
    # headline
    f = nunito(900, 64)
    l1, l2a, l2b = 'Belonging can start', 'with something ', 'this small.'
    y = 1068
    w1 = f.getlength(l1)
    d.text((W / 2 - w1 / 2, y), l1, font=f, fill='#FFFFFF')
    w2 = f.getlength(l2a) + f.getlength(l2b)
    x = W / 2 - w2 / 2
    d.text((x, y + 70), l2a, font=f, fill='#FFFFFF')
    d.text((x + f.getlength(l2a), y + 70), l2b, font=f, fill=PEACH)
    # CTA pill + no obligation
    fp = nunito(800, 30)
    t = 'Start your enquiry'
    pw, ph = fp.getlength(t) + 64, 58
    t2 = 'It carries no obligation.'
    f2 = nunito(700, 27)
    gap = 22
    total = pw + gap + f2.getlength(t2)
    px, py = W / 2 - total / 2, 1238
    glow = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle([px - 4, py - 4, px + pw + 4, py + ph + 4], radius=ph // 2 + 4, fill=(255, 100, 17, 150))
    from PIL import ImageFilter
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([px, py, px + pw, py + ph], radius=ph // 2, fill=ORANGE)
    d.text((px + pw / 2, py + ph / 2 - 1), t, font=fp, fill='#FFFFFF', anchor='mm')
    d.text((px + pw + gap, py + ph / 2), t2, font=f2, fill='#FFFFFF', anchor='lm')
    # small print
    fs = nunito(600, 17)
    sp = '£22,405.76 a year, based on continuous placements for 52 weeks at the same allowance rate.'
    d.text((W / 2, 1318), sp, font=fs, fill=(255, 255, 255, 185), anchor='mm')
    return img.convert('RGB'), fill


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    im, fill = compose()
    im.save(f'{OUT}/group_chat_post.jpg', quality=95)
    print('chat content fills', round(fill, 3), 'of the screen')
