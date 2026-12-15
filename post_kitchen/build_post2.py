# /// script
# dependencies = ["numpy", "pillow"]
# ///
"""RKN feed post, version 2 (swoosh layout): realistic kitchen photo, curved green panel with a flat gold edge, centred stacked headline.
1080 x 1350, built at 2x. Brand: green #0A3C31, cream #F7F4EE, gold #E7C98A (flat), mist #D9E5DE; Manrope 800 + Inter; no gradients or shadows."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

Z = 2
W, H = 1080 * Z, 1350 * Z
GREEN, GREEN_ARC, CREAM, GOLD, MIST = (10, 60, 49), (14, 72, 59), (247, 244, 238), (231, 201, 138), (217, 229, 222)
P = lambda v: int(round(v * Z))

photo = Image.open('assets/photo.png').convert('RGB')
logo = Image.open('assets/logo.png').convert('RGBA')
canvas = Image.new('RGB', (W, H), GREEN)
ph_h = int(round(photo.height * W / photo.width))
canvas.paste(photo.resize((W, ph_h), Image.LANCZOS), (0, 0))        # 1080 wide, top of the canvas
d = ImageDraw.Draw(canvas, 'RGBA')

# ---- smooth swoosh edge: high on the left, sweeping down under the chef and flattening to the right (Catmull-Rom through control points)
ctrl = np.array([(-60, 430), (0, 468), (200, 586), (420, 700), (640, 752), (860, 768), (1080, 774), (1140, 776)], float)
def catmull(pts, n=60):
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(pts[-2]); return np.array(out)
edge = catmull(ctrl)
edge = edge[(edge[:, 0] >= -1) & (edge[:, 0] <= 1081)]

# flat gold edge band (12 px, sits on the photo side of the curve), then the flat green panel
band = [(P(x), P(y - 13)) for x, y in edge] + [(P(x), P(y)) for x, y in edge[::-1]]
d.polygon(band, fill=GOLD)
d.polygon([(P(x), P(y)) for x, y in edge] + [(W, H), (0, H)], fill=GREEN)

# soft flat arcs inside the panel (a quiet echo of the swoosh, flat green-light tone), clipped to the panel and kept to the edges
arcs = Image.new('L', (W, H), 0); ad = ImageDraw.Draw(arcs)
def arc_band(cx, cy, r_out, r_in, a0, a1):
    pts = [(P(cx + r_out * np.cos(np.radians(a))), P(cy + r_out * np.sin(np.radians(a)))) for a in np.linspace(a0, a1, 200)]
    pts += [(P(cx + r_in * np.cos(np.radians(a))), P(cy + r_in * np.sin(np.radians(a)))) for a in np.linspace(a1, a0, 200)]
    ad.polygon(pts, fill=255)
arc_band(1760, 1180, 760, 712, 180, 258)       # lower right edge
arc_band(-520, 1010, 600, 560, -40, 18)        # left edge
panel = Image.new('L', (W, H), 0)
ImageDraw.Draw(panel).polygon([(P(x), P(y)) for x, y in edge] + [(W, H), (0, H)], fill=255)
from PIL import ImageChops
mask = ImageChops.multiply(arcs, panel)
canvas.paste(Image.new('RGB', (W, H), GREEN_ARC), (0, 0), mask)
canvas_rgba = canvas

# ---- text: centred stack. two headline sizes (guide: two at most): 76 px and 128 px
def font(path, px): return ImageFont.truetype(path, int(round(px * Z)))
MAN76, MAN128 = font('fonts/Manrope-800.woff', 76), font('fonts/Manrope-800.woff', 128)
def tracked(draw, cx, y, text, f, fill, em=-0.03):
    n = len(text); adv = [f.getlength(text[:i + 1]) - f.getlength(text[:i]) for i in range(n)]
    total = f.getlength(text) + (n - 1) * em * f.size
    x = cx - total / 2
    for i, ch in enumerate(text):
        draw.text((x + f.getlength(text[:i + 1]) - f.getlength(ch) + i * em * f.size, y), ch, font=f, fill=fill, anchor='ls')
d = ImageDraw.Draw(canvas)
CX = W // 2
tracked(d, CX, P(838), 'You run the', MAN76, CREAM)
tracked(d, CX, P(948), 'kitchen.', MAN128, CREAM)
tracked(d, CX, P(1020), 'We run the numbers.', MAN76, GOLD)
# brand double rule (224 px wide, 4 px lines), centred under the headline
ry = P(1020 + 14 + 38)
for off in (0, 8):
    d.rectangle((CX - P(112), ry + P(off), CX + P(112), ry + P(off + 4) - 1), fill=GOLD)
# supporting line, centred, Inter 400 38 px in mist, two lines
INT = font('fonts/Inter-Regular.otf', 38)
words = 'Payroll for shift staff, VAT returns and year-end accounts, sorted.'.split(' ')
lines, cur = [], ''
for w_ in words:
    t = (cur + ' ' + w_).strip()
    if INT.getlength(t) <= P(760): cur = t
    else: lines.append(cur); cur = w_
lines.append(cur); assert len(lines) == 2, lines
sy = ry + P(12) + P(36) + P(28)
for i, t in enumerate(lines):
    d.text((CX, sy + i * P(53)), t, font=INT, fill=MIST, anchor='ms')
# footer: supplied logo on the green panel (left), phone (right)
lw = P(220); lh = int(round(logo.height * lw / logo.width)); fb = H - P(72); M = P(72)
lg = logo.resize((lw, lh), Image.LANCZOS); canvas.paste(lg, (M, fb - lh), lg)
d.text((W - M, fb - lh // 2), '0161 566 1549', font=font('fonts/Inter-SemiBold.otf', 28), fill=CREAM, anchor='rm')

canvas.save('RKN_post_swoosh_2160x2700.png')
canvas.resize((1080, 1350), Image.LANCZOS).save('RKN_post_swoosh_1080x1350.png')
print(lines, 'supporting bottom', (sy + P(53)) / Z, 'logo top', (fb - lh) / Z)
