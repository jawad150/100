# /// script
# dependencies = ["numpy", "pillow", "opencv-python-headless"]
# ///
"""Take the supplied building photo, crop out the road, and pull it back from the over-processed 'HDR / AI' look:
less saturation, softer micro-contrast, neutral-warm sky, natural grain, faint lens fall-off. (Brand guide: true colours, mild contrast, no HDR.)"""
import numpy as np, cv2
from PIL import Image
im = np.asarray(Image.open('assets/building_src.png').convert('RGB')).astype(np.float32) / 255
H, W = im.shape[:2]
im = im[:884, :, :]                                      # keep the building and the paving, drop the road and kerb
h, w = im.shape[:2]
hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV)               # H in degrees, S, V in 0..1
hue, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
brick = (hue < 25) | (hue > 340)                        # the orange-red brick and paving
sat = np.where(brick, sat * 0.74, sat * 0.86)           # tone down the loud orange brick most
sky = (hue > 190) & (hue < 250)
sat = np.where(sky, sat * 0.78, sat)                    # calmer sky blue
hsv[..., 1] = np.clip(sat, 0, 1)
im = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB)
# soften the crunchy local contrast and over-sharpened edges
blur = cv2.GaussianBlur(im, (0, 0), 2.2)
im = im * 0.70 + blur * 0.30
im = cv2.GaussianBlur(im, (0, 0), 0.55)
# gentle contrast roll-off, lifted blacks, tamed highlights
im = 0.04 + 0.92 * im
im = im - 0.10 * (im - im.mean()) * 0.5
im = np.clip(im, 0, 1)
im = 1 - (1 - im) ** 1.04
# neutral-warm tint
im[..., 0] *= 1.015; im[..., 2] *= 0.985
# faint lens fall-off
yy, xx = np.mgrid[0:h, 0:w]
r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h * 0.55) / (h / 2)) ** 2)
im *= (1 - 0.10 * np.clip(r - 0.5, 0, 1.2))[..., None]
# natural film grain (seeded)
rng = np.random.default_rng(5)
g = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 0.7) * 0.020
im = np.clip(im + g[..., None], 0, 1)
Image.fromarray((im * 255).astype(np.uint8)).save('assets/building_graded.png')
print('graded', im.shape)
