"""Fix misspelled stocking cuff names (JOSH, ELLIE) on the base image."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import sys
W = '/home/user/100/workspace_stocking/'
src = sys.argv[1] if len(sys.argv) > 1 else W + 'img/morning.png'
dst = sys.argv[2] if len(sys.argv) > 2 else W + 'img/morning_fixed.png'
boxes = sys.argv[3] if len(sys.argv) > 3 else None
img = cv2.imread(src).astype(np.float32)
H, Wd = img.shape[:2]

def red_mask(box):
    x0, y0, x1, y1 = box
    roi = img[y0:y1, x0:x1]
    hsv = cv2.cvtColor(roi.astype(np.uint8), cv2.COLOR_BGR2HSV)
    b, g, r = roi[..., 0], roi[..., 1], roi[..., 2]
    m = ((r - g) > 40) & ((r - b) > 35)
    m = m.astype(np.uint8) * 255
    # keep only letter-sized blobs (drop the stocking body below the cuff)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] < 6000:
            keep[lab == i] = 255
    m = keep
    m = cv2.dilate(m, np.ones((5, 5), np.uint8), 2)
    return m

def wipe(box):
    x0, y0, x1, y1 = box
    m = red_mask(box)
    roi = img[y0:y1, x0:x1].astype(np.uint8)
    out = cv2.inpaint(roi, m, 9, cv2.INPAINT_TELEA).astype(np.float32)
    # restore fluffy texture: borrow high-frequency detail from nearby clean fluff
    clean = img[y0:y1, x0:x1]
    blur = cv2.GaussianBlur(clean, (0, 0), 3)
    hf = clean - blur
    ok = (m == 0).astype(np.float32)[..., None]
    hf = hf * ok
    # fill holes with texture from shifted clean areas
    hf2 = np.zeros_like(hf); wsum = np.zeros_like(ok)
    for dy, dx in [(17, 23), (-19, 31), (23, -29), (-27, -17), (11, 47), (-13, -41)]:
        hf2 += np.roll(hf, (dy, dx), (0, 1)); wsum += np.roll(ok, (dy, dx), (0, 1))
    hf2 = hf2 / np.maximum(wsum, 1e-3) * (wsum > 0.5)
    mm = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 2)
    # feather to zero at the box border so no hard edges appear
    hh, ww = mm.shape
    fy = np.clip(np.minimum(np.arange(hh), hh - 1 - np.arange(hh)) / 8, 0, 1)
    fx = np.clip(np.minimum(np.arange(ww), ww - 1 - np.arange(ww)) / 8, 0, 1)
    mm = (mm * fy[:, None] * fx[None, :])[..., None]
    out = out + hf2 * mm * 0.9
    img[y0:y1, x0:x1] = clean * (1 - mm) + out * mm

def sample_colour(box):
    x0, y0, x1, y1 = box
    roi = img[y0:y1, x0:x1]
    m = red_mask(box) > 0
    m = cv2.erode(m.astype(np.uint8), np.ones((5, 5), np.uint8), 2) > 0
    return np.median(roi[m], axis=0)

def stitch(text, centre, size, angle, colour, font, spacing=0.12, stroke=1):
    f = ImageFont.truetype(font, size)
    # render letters with spacing
    widths = [f.getbbox(c)[2] - f.getbbox(c)[0] for c in text]
    gap = int(size * spacing)
    tw = sum(widths) + gap * (len(text) - 1) + 40
    th = size + 60
    sp = Image.new('L', (tw, th), 0)
    d = ImageDraw.Draw(sp)
    x = 20
    for c, w in zip(text, widths):
        bb = f.getbbox(c)
        d.text((x - bb[0], 30 - bb[1] + (size - (bb[3] - bb[1])) // 2), c, font=f, fill=255, stroke_width=stroke, stroke_fill=255)
        x += w + gap
    a = np.array(sp).astype(np.float32) / 255
    M = cv2.getRotationMatrix2D((tw / 2, th / 2), angle, 1)
    a = cv2.warpAffine(a, M, (tw, th), flags=cv2.INTER_CUBIC)
    a = cv2.GaussianBlur(a, (0, 0), 0.8)
    cx, cy = centre
    x0, y0 = int(cx - tw / 2), int(cy - th / 2)
    roi = img[y0:y0 + th, x0:x0 + tw]
    # embroidery: colour multiplied by local fluff luminance, slight bevel
    lum = cv2.cvtColor(np.clip(roi, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 235
    lum = np.clip(lum, 0.75, 1.1)[..., None]
    gy = cv2.Sobel(a, cv2.CV_32F, 0, 1, ksize=3)
    shade = 1 - 0.25 * np.clip(gy, -1, 1)[..., None]
    noise = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, a.shape).astype(np.float32), (0, 0), 0.7)[..., None]
    col = colour[None, None, :] * lum * shade * (1 + 0.07 * noise)
    al = a[..., None]
    img[y0:y0 + th, x0:x0 + tw] = roi * (1 - al) + col * al

if __name__ == '__main__':
    import json
    cfg = json.loads(open(boxes).read()) if boxes else None
    print('colour', None)
    font = '/home/user/100/workspace_lunchbox/fonts/PatrickHand.ttf'
    for item in cfg:
        col = sample_colour(tuple(item.get('colour_box', [1400, 1310, 1560, 1450])))
        wipe(tuple(item['box']))
        stitch(item['text'], tuple(item['centre']), item['size'], item['angle'], col, font, item.get('spacing', 0.12), item.get('stroke', 1))
    cv2.imwrite(dst, np.clip(img, 0, 255).astype(np.uint8))
