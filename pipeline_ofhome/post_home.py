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
    """the contact is saved: big name, house avatar, iOS-style actions, the number, a note and a 'Contact saved' toast"""
    BLUE, INKc, GREY = (10, 122, 255), (20, 20, 24), (142, 142, 150)
    im = Image.new('RGB', (w, h), (242, 242, 247))
    top = Image.new('RGB', (w, 1180), (0, 0, 0))                     # warm peach wash behind the header
    g = np.linspace(0, 1, 1180)[:, None, None]
    top = Image.fromarray((np.array([255, 226, 206]) * (1 - g) + np.array([242, 242, 247]) * g).astype(np.uint8).repeat(w, 1))
    im.paste(top, (0, 0))
    d = ImageDraw.Draw(im)
    d.text((70, 70), '9:41', font=NF(800, 46), fill=INKc)
    for i in range(4):
        d.rectangle((w - 250 + i * 22, 96 - i * 9, w - 236 + i * 22, 106), fill=INKc)
    d.rounded_rectangle((w - 150, 74, w - 70, 108), radius=9, outline=INKc, width=3)
    d.rounded_rectangle((w - 146, 78, w - 96, 104), radius=6, fill=INKc)
    d.line((84, 236, 62, 258, 84, 280), fill=BLUE, width=8, joint='curve')
    d.text((104, 258), 'Contacts', font=NF(700, 48), fill=BLUE, anchor='lm')
    d.text((w - 70, 258), 'Edit', font=NF(700, 48), fill=BLUE, anchor='rm')
    cx, cy, r = w / 2, 560, 230
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((cx - r, cy - r + 14, cx + r, cy + r + 14), fill=(120, 60, 40, 60))
    im.paste(sh.filter(ImageFilter.GaussianBlur(18)), (0, 0), sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 205, 170))
    house = emoji('🏡', 270)
    im.paste(house, (int(cx - house.width / 2), int(cy - house.height / 2 + 6)), house)
    f = NF(900, 132)
    tw = f.getlength('Home')
    hs = emoji('🏡', 112)
    x = cx - (tw + 24 + hs.width) / 2
    d.text((x, 930), 'Home', font=f, fill=INKc, anchor='lm')
    im.paste(hs, (int(x + tw + 24), int(930 - hs.height / 2)), hs)
    d.text((cx, 1030), 'Saved just now', font=NF(700, 42), fill=GREY, anchor='mm')
    labels = ['message', 'call', 'video', 'mail']
    bw_, gap = 222, 24
    x0 = (w - (4 * bw_ + 3 * gap)) / 2
    for i, lab in enumerate(labels):
        bx = x0 + i * (bw_ + gap)
        d.rounded_rectangle((bx, 1110, bx + bw_, 1290), radius=30, fill=(255, 255, 255))
        ix, iy = bx + bw_ / 2, 1180
        if lab == 'message':
            d.ellipse((ix - 40, iy - 30, ix + 40, iy + 26), fill=BLUE)
            d.polygon([(ix - 26, iy + 14), (ix - 40, iy + 40), (ix - 6, iy + 22)], fill=BLUE)
        elif lab == 'call':
            hs_ = Image.new('RGBA', (120, 120), (0, 0, 0, 0))
            hd = ImageDraw.Draw(hs_)
            hd.arc((30, 14, 110, 106), 100, 260, fill=BLUE + (255,), width=20)
            hd.rounded_rectangle((44, 8, 80, 34), radius=10, fill=BLUE + (255,))
            hd.rounded_rectangle((44, 86, 80, 112), radius=10, fill=BLUE + (255,))
            hs_ = hs_.rotate(-40, resample=Image.BICUBIC).resize((96, 96), Image.LANCZOS)
            im.paste(hs_, (int(ix - 48), int(iy - 50)), hs_)
            d = ImageDraw.Draw(im)
        elif lab == 'video':
            d.rounded_rectangle((ix - 44, iy - 26, ix + 14, iy + 26), radius=10, fill=BLUE)
            d.polygon([(ix + 18, iy), (ix + 46, iy - 22), (ix + 46, iy + 22)], fill=BLUE)
        else:
            d.rounded_rectangle((ix - 42, iy - 28, ix + 42, iy + 28), radius=8, fill=BLUE)
            d.line((ix - 38, iy - 22, ix, iy + 6, ix + 38, iy - 22), fill=(255, 255, 255), width=6, joint='curve')
        d.text((ix, 1252), lab, font=NF(700, 36), fill=BLUE, anchor='mm')
    d.rounded_rectangle((50, 1340, w - 50, 1540), radius=34, fill=(255, 255, 255))
    d.text((100, 1400), 'mobile', font=NF(700, 40), fill=INKc, anchor='lm')
    d.text((100, 1476), '07700 900 123', font=NF(800, 62), fill=BLUE, anchor='lm')
    d.rounded_rectangle((50, 1580, w - 50, 1800), radius=34, fill=(255, 255, 255))
    d.text((100, 1640), 'Notes', font=NF(700, 40), fill=INKc, anchor='lm')
    fn = NF(800, 60)
    d.text((100, 1722), 'Always picks up.', font=fn, fill=INKc, anchor='lm')
    ht = emoji('🧡', 58)
    im.paste(ht, (int(100 + fn.getlength('Always picks up.') + 18), int(1722 - ht.height / 2)), ht)
    tx0, tx1, ty = w / 2 - 300, w / 2 + 300, 2080                     # the toast
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((tx0, ty - 60 + 12, tx1, ty + 60 + 12), radius=60, fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    im.paste(sh, (0, 0), sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((tx0, ty - 60, tx1, ty + 60), radius=60, fill=(36, 36, 40))
    d.ellipse((tx0 + 40, ty - 32, tx0 + 104, ty + 32), fill=(52, 199, 89))
    d.line((tx0 + 56, ty + 2, tx0 + 68, ty + 14, tx0 + 90, ty - 12), fill=(255, 255, 255), width=8, joint='curve')
    d.text((tx0 + 128, ty), 'Contact saved', font=NF(800, 50), fill=(255, 255, 255), anchor='lm')
    d.rounded_rectangle((w / 2 - 210, h - 40, w / 2 + 210, h - 26), radius=7, fill=INKc)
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
    warped = cv2.GaussianBlur(warped, (0, 0), 0.6)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    cxq, cyq = q.mean(0)
    band = np.exp(-(((xx - cxq) * 0.8 + (yy - cyq) * 0.6 + 120) / 140) ** 2)[..., None]
    refl_ = 0.07 * band + 0.03 * np.clip(1 - (yy - q[:, 1].min()) / (q[:, 1].max() - q[:, 1].min()), 0, 1)[..., None]
    screen = warped * shade * np.array([1.0, 0.985, 0.96], np.float32)
    screen = screen * (1 - refl_) + refl_
    a = a * (1 - gm) + screen * gm
    halo = cv2.GaussianBlur(gm, (0, 0), 24)
    halo = (halo if halo.ndim == 3 else halo[..., None]) * (1 - gm)
    a = a + halo * np.array([0.10, 0.09, 0.08], np.float32)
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
    hf = NF(900, 40)
    d.text((x0 + 40, y0 + 56), 'Be the number a child saves as ', font=hf, fill=PLUM, anchor='ls')
    d.text((x0 + 40 + hf.getlength('Be the number a child saves as '), y0 + 56), '“Home.”', font=hf, fill=MAG, anchor='ls')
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
