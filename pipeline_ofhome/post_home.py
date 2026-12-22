"""Organic Fostering static post "Saved as Home" - Birmingham. 1080x1350 (4:5).
The real Higgsfield photo of a hand holding a phone in a warm kitchen (from the Messages From The Future shoot, no faces)
with a New Contact screen built in code and fitted to the real glass: the name field reads "Home" with a house, the
number a fictional UK mobile (07700 900 range). Two-tone Nunito headline "Foster carers needed in Birmingham.", a
location tag, a frosted footer card with the gradient CTA pill, phone and website.
No exclamation marks, no em dashes. -> reel/organic_fostering/saved_as_home/saved_as_home_birmingham.jpg/.png"""
import os, math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SRC = f'{ROOT}/workspace_offuture/real/s3_phone_hand.jpg'
OUT = f'{ROOT}/reel/organic_fostering/saved_as_home'
NUN = f'{ROOT}/workspace_sol/fonts/Nunito-{{}}.ttf'
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
LOGO = f'{ROOT}/workspace_three/web/logo.png'
W, H = 1080, 1350
PLUM, MAG, ORANGE, PEACH, CREAM = (91, 23, 79), (183, 0, 110), (255, 100, 17), (255, 212, 186), (252, 246, 240)
QUAD0 = np.float32([(641, 663), (911, 685), (876, 1291), (600, 1263)])     # screen corners in the source photo
ROT = cv2.getRotationMatrix2D((760, 980), 2.07, 1.0)   # measured: the phone's side edges lean 2.07 degrees
QUAD = cv2.transform(QUAD0[None], ROT)[0]
CROP = (420, 310, 1073)                                # x0, y0, width of the 4:5 crop: tight on hand, phone and mug


def NF(w, s):
    return ImageFont.truetype(NUN.format(w), int(s))


def emoji(ch, size):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new('RGBA', (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4, 0), ch, font=f, embedded_color=True)
    bb = im.getbbox()
    im = im.crop(bb)
    return im.resize((int(size * im.width / im.height), int(size)), Image.LANCZOS)


# ------------------------------------------------------------------ the phone screen
def contact_screen(w=1080, h=2340):
    im = Image.new('RGB', (w, h), (242, 242, 247))
    d = ImageDraw.Draw(im)
    d.text((70, 70), '9:41', font=NF(800, 46), fill=(20, 20, 24))
    for i in range(4):
        d.rectangle((w - 250 + i * 22, 96 - i * 9, w - 236 + i * 22, 106), fill=(20, 20, 24))
    d.rounded_rectangle((w - 150, 74, w - 70, 108), radius=9, outline=(20, 20, 24), width=3)
    d.rounded_rectangle((w - 146, 78, w - 96, 104), radius=6, fill=(20, 20, 24))
    d.text((70, 230), 'Cancel', font=NF(700, 48), fill=(10, 122, 255))
    d.text((w / 2, 254), 'New Contact', font=NF(800, 52), fill=(20, 20, 24), anchor='mm')
    d.text((w - 70, 254), 'Done', font=NF(900, 48), fill=(10, 122, 255), anchor='rm')
    cx, cy, r = w / 2, 560, 190                                            # avatar with a house
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 212, 186))
    house = emoji('🏡', 220)
    im.paste(house, (int(cx - house.width / 2), int(cy - house.height / 2 + 6)), house)
    d.text((cx, cy + r + 70), 'Add Photo', font=NF(700, 44), fill=(10, 122, 255), anchor='mm')
    y = 960
    d.rounded_rectangle((50, y, w - 50, y + 420), radius=36, fill=(255, 255, 255))
    d.text((100, y + 70), 'Home', font=NF(900, 118), fill=(20, 20, 24), anchor='lm')
    hs = emoji('🏡', 108)
    tw = NF(900, 118).getlength('Home')
    im.paste(hs, (int(100 + tw + 26), int(y + 70 - hs.height / 2)), hs)
    d.rectangle((int(100 + tw + 26 + hs.width + 14), y + 26, int(100 + tw + 26 + hs.width + 19), y + 114), fill=(10, 122, 255))   # cursor
    d.line((100, y + 140, w - 50, y + 140), fill=(220, 220, 226), width=3)
    d.text((100, y + 210), 'Last name', font=NF(600, 52), fill=(190, 190, 198), anchor='lm')
    d.line((100, y + 280, w - 50, y + 280), fill=(220, 220, 226), width=3)
    d.text((100, y + 350), 'Company', font=NF(600, 52), fill=(190, 190, 198), anchor='lm')
    y = 1440
    d.rounded_rectangle((50, y, w - 50, y + 200), radius=36, fill=(255, 255, 255))
    d.ellipse((96, y + 66, 164, y + 134), fill=(52, 199, 89))
    d.line((114, y + 100, 146, y + 100), fill=(255, 255, 255), width=8)
    d.text((196, y + 66), 'mobile', font=NF(700, 40), fill=(10, 122, 255), anchor='lm')
    d.text((196, y + 134), '07700 900 123', font=NF(800, 58), fill=(20, 20, 24), anchor='lm')
    # the keyboard: she is typing the name
    ky = 1700
    d.rectangle((0, ky, w, h), fill=(209, 212, 219))
    rows = ['QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM']
    kw, kh, gap = 92, 128, 14
    for r, row in enumerate(rows):
        n = len(row)
        x = (w - (n * kw + (n - 1) * gap)) / 2
        y = ky + 30 + r * (kh + 26)
        for ch in row:
            d.rounded_rectangle((x, y, x + kw, y + kh), radius=14, fill=(255, 255, 255))
            d.text((x + kw / 2, y + kh / 2 + 2), ch, font=NF(600, 54), fill=(20, 20, 24), anchor='mm')
            x += kw + gap
    y = ky + 30 + 3 * (kh + 26)
    d.rounded_rectangle((40, y, 250, y + kh), radius=14, fill=(171, 177, 188))
    d.text((145, y + kh / 2), '123', font=NF(600, 46), fill=(20, 20, 24), anchor='mm')
    d.rounded_rectangle((270, y, w - 270, y + kh), radius=14, fill=(255, 255, 255))
    d.text((w / 2, y + kh / 2), 'space', font=NF(600, 44), fill=(20, 20, 24), anchor='mm')
    d.rounded_rectangle((w - 250, y, w - 40, y + kh), radius=14, fill=(10, 122, 255))
    d.text((w - 145, y + kh / 2), 'done', font=NF(700, 44), fill=(255, 255, 255), anchor='mm')
    d.rounded_rectangle((w / 2 - 210, h - 40, w / 2 + 210, h - 26), radius=7, fill=(20, 20, 24))
    return np.asarray(im).astype(np.float32) / 255


def glass_mask(photo):
    lum = cv2.GaussianBlur(photo.mean(2), (0, 0), 1.0)
    m = (lum > 0.5).astype(np.uint8)
    n, lab = cv2.connectedComponents(m, connectivity=4)
    cx, cy = QUAD.mean(0).astype(int)
    full = (lab == lab[cy, cx]).astype(np.uint8) * 255
    cs, _ = cv2.findContours(full, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    full[:] = 0
    cv2.drawContours(full, [max(cs, key=cv2.contourArea)], -1, 255, -1)
    full = cv2.dilate(full, np.ones((5, 5), np.uint8))
    return cv2.GaussianBlur(full.astype(np.float32) / 255, (0, 0), 1.2)[..., None]


def photo_with_screen():
    a = cv2.cvtColor(cv2.imread(SRC), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    # the misspelled biscuit lettering: cover it with the row of holes from just above
    m = np.zeros(a.shape[:2], np.float32)
    m[1336:1380, 1300:1493] = 1
    m = cv2.GaussianBlur(m, (0, 0), 5)[..., None]
    a = a * (1 - m) + np.roll(a, 34, 0) * m
    a = cv2.warpAffine(a, ROT, (a.shape[1], a.shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    ui = contact_screen()
    uh, uw = ui.shape[:2]
    gm0 = (glass_mask(a)[..., 0] > 0.5).astype(np.uint8)
    cs, _ = cv2.findContours(gm0, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    (rcx, rcy), (rw, rh), ang = cv2.minAreaRect(max(cs, key=cv2.contourArea))
    if rw > rh:
        rw, rh, ang = rh, rw, ang - 90
    ang = (ang + 45) % 90 - 45                          # keep the screen upright
    print('glass', round(rw), round(rh), 'angle', round(ang, 2))
    ang = math.radians(ang)
    ux, uy = np.array([math.cos(ang), math.sin(ang)]), np.array([-math.sin(ang), math.cos(ang)])
    c = np.array([rcx, rcy])
    q = np.float32([c - ux * rw / 2 - uy * rh / 2, c + ux * rw / 2 - uy * rh / 2,
                    c + ux * rw / 2 + uy * rh / 2, c - ux * rw / 2 + uy * rh / 2])
    q = (c + (q - c) * 1.02).astype(np.float32)
    M = cv2.getPerspectiveTransform(np.float32([(0, 0), (uw, 0), (uw, uh), (0, uh)]), q)
    warped = cv2.warpPerspective(ui, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    gm = glass_mask(a)
    refl = cv2.GaussianBlur(a.mean(2, keepdims=True), (0, 0), 30)
    refl = refl[..., None] if refl.ndim == 2 else refl
    shade = np.clip(0.86 + 0.30 * (refl - refl.mean()), 0.7, 1.1)
    a = a * (1 - gm) + warped * shade * gm
    return a


# ------------------------------------------------------------------ the post
def shadow_text(im, xy, text, font, fill, anchor='ls', blur=6, alpha=95, col=(45, 10, 40)):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((xy[0], xy[1] + 3), text, font=font, fill=col + (alpha,), anchor=anchor)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(im).text(xy, text, font=font, fill=fill, anchor=anchor)


def main():
    os.makedirs(OUT, exist_ok=True)
    a = photo_with_screen()
    cx0, cy0, cw = CROP
    a = a[cy0:cy0 + int(cw * 5 / 4), cx0:cx0 + cw]
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    f = np.clip(1 - yy / 0.30, 0, 1) ** 1.4
    a = a * (1 - 0.80 * f) + np.array(CREAM, np.float32) / 255 * 0.80 * f
    a += np.random.default_rng(3).normal(0, 0.008, a.shape[:2])[..., None]
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    # location tag
    d.rounded_rectangle((60, 60, 330, 112), radius=26, fill=MAG)
    px, py = 92, 86
    d.ellipse((px - 12, py - 16, px + 12, py + 8), fill=(255, 255, 255))
    d.polygon([(px - 10, py), (px + 10, py), (px, py + 18)], fill=(255, 255, 255))
    d.ellipse((px - 5, py - 9, px + 5, py + 1), fill=MAG)
    d.text((114, 87), 'BIRMINGHAM', font=NF(900, 26), fill=(255, 255, 255), anchor='lm')
    lg = Image.open(LOGO).convert('RGBA')
    lw = 170
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, (W - 60 - lw, 50))
    shadow_text(im, (60, 192), 'Foster carers needed', NF(900, 68), PLUM)
    shadow_text(im, (60, 268), 'in Birmingham.', NF(900, 68), MAG)
    d = ImageDraw.Draw(im)
    pts = [(x, 292 + 5 * math.sin((x - 64) / 18)) for x in np.linspace(64, 516, 60)]
    d.line(pts, fill=ORANGE, width=6, joint='curve')
    # frosted footer card
    x0, y0, x1, y1 = 40, 1000, 1040, 1316
    arr = np.asarray(im).astype(np.float32)
    reg = arr[y0:y1, x0:x1, :3]
    reg = cv2.GaussianBlur(reg, (0, 0), 22) * 0.22 + np.array([253, 249, 245], np.float32) * 0.78
    mk = Image.new('L', (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(mk).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius=30, fill=255)
    mk = (np.asarray(mk).astype(np.float32) / 255)[..., None]
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 10, x1, y1 + 10), radius=30, fill=(60, 20, 50, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    arr = np.asarray(im).astype(np.float32)
    arr[y0:y1, x0:x1, :3] = arr[y0:y1, x0:x1, :3] * (1 - mk) + reg * mk
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGBA')
    d = ImageDraw.Draw(im)
    d.text((x0 + 40, y0 + 54), 'Be the number a child saves as “Home.”', font=NF(900, 38), fill=PLUM, anchor='ls')
    d.text((x0 + 40, y0 + 98), 'Children and young people in Birmingham need a safe,', font=NF(700, 26), fill=(96, 56, 88), anchor='ls')
    d.text((x0 + 40, y0 + 130), 'caring home. You don’t need to be a parent. We give you', font=NF(700, 26), fill=(96, 56, 88), anchor='ls')
    d.text((x0 + 40, y0 + 162), 'full training and 24/7 support.', font=NF(700, 26), fill=(96, 56, 88), anchor='ls')
    bx, by, bw, bh = x0 + 40, y0 + 184, 480, 84
    pill = np.zeros((bh, bw, 4), np.float32)
    g = np.linspace(0, 1, bw)[None, :, None]
    pill[..., :3] = np.array(MAG, np.float32) * (1 - g) + np.array(ORANGE, np.float32) * g
    pm = Image.new('L', (bw, bh), 0)
    ImageDraw.Draw(pm).rounded_rectangle((0, 0, bw - 1, bh - 1), radius=42, fill=255)
    pill[..., 3] = np.asarray(pm)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((bx, by + 8, bx + bw, by + bh + 8), radius=42, fill=(120, 0, 70, 90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    im.alpha_composite(Image.fromarray(pill.astype(np.uint8), 'RGBA'), (bx, by))
    d = ImageDraw.Draw(im)
    d.text((bx + 38, by + bh / 2 + 1), 'Start your enquiry today', font=NF(900, 30), fill=(255, 255, 255), anchor='lm')
    ax, ay = bx + bw - 46, by + bh / 2
    d.line((ax, ay, ax + 22, ay), fill=(255, 255, 255), width=5)
    d.line((ax + 12, ay - 10, ax + 22, ay, ax + 12, ay + 10), fill=(255, 255, 255), width=5, joint='curve')
    d.text((x1 - 40, by + 34), '0161 241 1332', font=NF(900, 38), fill=PLUM, anchor='rm')
    d.text((x1 - 40, by + 74), 'organicfostering.co.uk', font=NF(700, 26), fill=(96, 56, 88), anchor='rm')
    d.text((bx + bw / 2, y1 - 12), 'It carries no obligation.', font=NF(700, 22), fill=(110, 80, 100), anchor='ms')
    out = im.convert('RGB')
    out.save(f'{OUT}/saved_as_home_birmingham.jpg', quality=94)
    out.save(f'{OUT}/saved_as_home_birmingham.png')
    print('saved')


if __name__ == '__main__':
    main()
