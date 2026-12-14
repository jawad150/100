"""Remove the toddler (who looked like she was floating) from the queue in film slide 7's photo, in code (no credits).
Reads workspace_hulkbread/film/s7_v2.png, writes workspace_hulkbread/film/s7.png. Shapes are drawn in slide
coordinates (1080x1350 slide, photo window y 104-1206, crop anchored at the bottom) and mapped to the source photo.
The hole is filled by inpainting from the dark doorway with the woman's side masked dark, so no colour bleeds in."""
import os
import numpy as np
import cv2

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SRC = f'{ROOT}/workspace_hulkbread/film/s7_v2.png'
OUT = f'{ROOT}/workspace_hulkbread/film/s7.png'
K = 1920 / 1080                                   # source px per slide px
OY = 601                                          # source rows cropped off the top


def m(x, y):
    return (x * K, (y - 104) * K + OY)


# toddler (head, body) and her dangling legs and shoes, slide coordinates
BODY = [(802.5, 486), (820, 487.5), (832.5, 499), (836, 520), (832, 536), (838, 548), (842, 565), (839, 586),
        (836, 596), (838, 615), (838, 650), (835, 668), (805, 670), (776, 663), (773, 635), (775, 610), (780, 565),
        (789, 548), (788, 536), (784, 516), (788, 496)]
LEGS = [(770, 596), (840, 594), (845, 640), (838, 672), (800, 676), (768, 660)]
DARK = np.array([11., 9., 2.])


def main():
    src = cv2.imread(SRC).astype(np.float32)
    mask = np.zeros(src.shape[:2], np.uint8)
    for poly in (BODY, LEGS):
        cv2.fillPoly(mask, [np.array([m(*p) for p in poly], np.int32)], 255)
    mask = cv2.dilate(mask, np.ones((7, 7), np.uint8))
    x, y, w, h = cv2.boundingRect(mask)
    guide = src.copy()
    band = np.zeros_like(mask)                     # the woman's side, painted dark for the fill only
    (x1, y1), (x2, y2) = m(835, 525), m(870, 680)
    band[int(y1):int(y2), int(x1):int(x2)] = 255
    band[1480:1590, 1325:1378] = 255               # and the man's forearm on the other side
    band[mask > 0] = 0
    guide[band > 0] = DARK
    fill = cv2.inpaint(np.clip(guide, 0, 255).astype(np.uint8), mask, 9, cv2.INPAINT_TELEA).astype(np.float32)
    fill = cv2.GaussianBlur(fill, (0, 0), 2)
    soft = (cv2.GaussianBlur(mask, (0, 0), 4) / 255.0)[..., None]
    out = src * (1 - soft) + fill * soft
    out += np.random.default_rng(3).normal(0, 3.0, out.shape[:2])[..., None] * soft
    cv2.imwrite(OUT, np.clip(out, 0, 255).astype(np.uint8))
    print('wrote', OUT)


if __name__ == '__main__':
    main()


# ------------------------------------------------------------------ step 2: rebuild the woman's right shoulder and arm
# Her right arm was behind the toddler, so removing the child left her body cut off with a straight edge. Mirror her
# own left side (sleeve, shoulder, hair) about her centre line into the gap, keeping only warm pixels (blouse, skin,
# hair) and only inside the area that step 1 filled.
WOMAN_AXIS = (1351 + 200)          # source x of her centre line
WOMAN_Y = (1251 + 95, 1251 + 400)  # source rows to rebuild
WOMAN_X_MIN = 1351 + 120           # nothing further left than this (keeps the mirrored coffee cup out)


def rebuild_arm():
    v2 = cv2.imread(SRC).astype(np.float32)
    fx = cv2.imread(OUT).astype(np.float32)
    changed = (np.abs(v2 - fx).sum(2) > 6).astype(np.float32)
    changed = cv2.GaussianBlur(cv2.dilate(changed, np.ones((5, 5), np.uint8)), (0, 0), 5)
    y0, y1 = WOMAN_Y
    wd = 95
    R = v2[y0:y1, WOMAN_AXIS:WOMAN_AXIS + wd][:, ::-1]
    x0 = WOMAN_AXIS - wd
    b, g, r = R[..., 0], R[..., 1], R[..., 2]
    a = np.clip(((r + g) / 2 - b - 22) / 30, 0, 1) * np.clip(((r + g) / 2 - 35) / 30, 0, 1)
    a = cv2.GaussianBlur(a, (0, 0), 1.5)
    a *= np.clip(changed[y0:y1, x0:x0 + wd] * 1.4, 0, 1)
    cols = np.arange(x0, x0 + wd)[None, :]
    a *= np.clip((cols - WOMAN_X_MIN) / 12, 0, 1)
    rows = np.arange(y0, y1)[:, None]
    a *= np.clip((rows - y0) / 25, 0, 1)
    out = fx.copy()
    out[y0:y1, x0:x0 + wd] = out[y0:y1, x0:x0 + wd] * (1 - a[..., None]) + R * a[..., None]
    cv2.imwrite(OUT, np.clip(out, 0, 255).astype(np.uint8))
    print('rebuilt arm')


if __name__ == '__main__':
    rebuild_arm()


# ------------------------------------------------------------------ step 3: her right forearm and hand
# Take her left forearm and hand (elbow -> fingertips), straighten it into a strip, mirror it, paint out the watch,
# keep only skin (not the orange leash) and hang it from the rebuilt right sleeve, a little darker (that side is in
# shade).
ARM_SRC = ((1596., 1514.), (1500., 1650.))   # her left elbow -> fingertips
ARM_DST = ((1490., 1500.), (1474., 1650.))   # where the right one hangs
ARM_W = 64


def strip(img, a, b, w, length):
    a, b = np.array(a), np.array(b)
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array([-u[1], u[0]])
    ys, xs = np.mgrid[0:length, 0:w].astype(np.float32)
    mx = (a[0] + u[0] * ys * np.linalg.norm(b - a) / length + n[0] * (xs - w / 2)).astype(np.float32)
    my = (a[1] + u[1] * ys * np.linalg.norm(b - a) / length + n[1] * (xs - w / 2)).astype(np.float32)
    return cv2.remap(img, mx, my, cv2.INTER_LINEAR)


def add_forearm():
    v2 = cv2.imread(SRC).astype(np.float32)
    cur = cv2.imread(OUT).astype(np.float32)
    Ls = int(np.linalg.norm(np.subtract(ARM_SRC[1], ARM_SRC[0])))
    p = strip(v2, ARM_SRC[0], ARM_SRC[1], ARM_W, Ls)
    b, g, r = p[..., 0], p[..., 1], p[..., 2]
    skin = (np.clip(((r + g) / 2 - b - 12) / 20, 0, 1) * np.clip(((r + g) / 2 - 45) / 25, 0, 1)
            * np.clip((95 - (r - g)) / 20, 0, 1))                  # warm, bright enough, not the orange leash
    watch = ((r + g + b) / 3 < 115) & (skin < 0.7)
    rows = np.arange(Ls)[:, None]
    watch &= (rows > Ls * 0.34) & (rows < Ls * 0.66)
    watch &= np.abs(np.arange(ARM_W)[None, :] - ARM_W / 2) < 20
    wm = cv2.dilate(watch.astype(np.uint8) * 255, np.ones((9, 9), np.uint8))
    p = cv2.inpaint(np.clip(p, 0, 255).astype(np.uint8), wm, 5, cv2.INPAINT_TELEA).astype(np.float32)
    skin = np.maximum(skin, (wm > 0) * 1.0)
    skin = cv2.morphologyEx(skin, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    skin = cv2.GaussianBlur(skin, (0, 0), 1.2)
    skin *= np.clip(np.arange(Ls)[:, None] / 14, 0, 1)            # soft top, tucked under the sleeve
    p, skin = p[:, ::-1], skin[:, ::-1]
    p = p * 0.82                                                    # shade side
    # place: map strip rows/cols onto the target axis
    a, bb = np.array(ARM_DST[0]), np.array(ARM_DST[1])
    Ld = np.linalg.norm(bb - a)
    u = (bb - a) / Ld
    n = np.array([-u[1], u[0]])
    M = np.float32([[n[0], u[0] * Ld / Ls, a[0] - n[0] * ARM_W / 2],
                    [n[1], u[1] * Ld / Ls, a[1] - n[1] * ARM_W / 2]])
    H, W = cur.shape[:2]
    P = cv2.warpAffine(p, M, (W, H), flags=cv2.INTER_LINEAR)
    A = cv2.warpAffine(skin.astype(np.float32), M, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    cb, cg, cr = cur[..., 0], cur[..., 1], cur[..., 2]
    blouse = np.clip(((cr + cg) / 2 - cb - 30) / 15, 0, 1) * np.clip((30 - (cr - cg)) / 10, 0, 1)
    A = A * (1 - cv2.GaussianBlur(blouse, (0, 0), 1.5)[..., None])  # stay behind the sleeve cuff
    out = cur * (1 - A) + P * A
    cv2.imwrite(OUT, np.clip(out, 0, 255).astype(np.uint8))
    print('added forearm')


if __name__ == '__main__':
    add_forearm()
