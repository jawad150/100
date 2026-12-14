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
