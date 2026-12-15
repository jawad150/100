# /// script
# dependencies = ["numpy", "pillow"]
# ///
"""RKN Accountancy feed post, 1080 x 1350: "You run the kitchen. We run the numbers."
Built at 2x (2160 x 2700), delivered at 1080 x 1350 and 2160 x 2700.
Brand: RKN guidelines v1.0 (Dec 2026): green #0A3C31, cream #F7F4EE, gold #E7C98A (one flat gold), mist #D9E5DE;
Manrope 800 headline, Inter for everything else; flat shapes, square corners, no gradients or shadows.
"""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont

Z = 2                                    # supersample
W, H = 1080 * Z, 1350 * Z
GREEN, CREAM, GOLD, MIST = (10, 60, 49), (247, 244, 238), (231, 201, 138), (217, 229, 222)
P = lambda v: int(round(v * Z))

photo = Image.open('assets/photo.png').convert('RGB')
chef = Image.open('assets/chef_cutout.png').convert('RGBA')
logo = Image.open('assets/logo.png').convert('RGBA')

canvas = Image.new('RGB', (W, H), GREEN)
ph_w = W; ph_h = int(round(photo.height * W / photo.width))
canvas.paste(photo.resize((ph_w, ph_h), Image.LANCZOS), (0, 0))
PHOTO_BOTTOM = ph_h / Z                                 # ~806 in 1080 units

# ---------------------------------------------------------------- green panel with a gently curved top edge
def edge_y(x):                                          # x in 1080 units; rises to the left, flat (= photo bottom) over the chef
    pts = [(0, 772), (420, 790), (700, PHOTO_BOTTOM), (1080, PHOTO_BOTTOM)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0); t = t * t * (3 - 2 * t)
            return y0 + (y1 - y0) * t
    return PHOTO_BOTTOM
top = [(P(x), P(edge_y(x))) for x in np.linspace(0, 1080, 541)]
d = ImageDraw.Draw(canvas)
d.polygon(top + [(W, H), (0, H)], fill=GREEN)

# ---------------------------------------------------------------- gold flight line (behind the chef): loop-the-loop ending in a tick
def flight_path():
    x, y = 610.0, 640.0                                 # inside the pad (hidden behind the chef layer), so the line emerges from behind it
    th = math.radians(-175)                             # heading: left, barely rising
    pts = [(x, y)]
    def go(length, curv):                               # curv in rad per px (positive = clockwise on screen)
        nonlocal x, y, th
        for _ in range(int(length)):
            th += curv
            x += math.cos(th); y += math.sin(th); pts.append((x, y))
    go(330, 0.0040)                                     # sweep left over the counter, curving upward
    go(2 * math.pi * 55, -1 / 55)                       # one full loop-the-loop, turning toward the open wall
    go(135, -0.0035)                                    # ease off up and to the left
    return pts
path = flight_path()
LW = 19
ld = ImageDraw.Draw(canvas)
def stroke(points, w=LW):
    r = P(w / 2)
    for (a, b) in zip(points, points[1:]):
        ld.line([(P(a[0]), P(a[1])), (P(b[0]), P(b[1]))], fill=GOLD, width=P(w))
    for (px, py) in points[:: max(1, len(points) // 400)] + [points[-1]]:
        ld.ellipse((P(px) - r, P(py) - r, P(px) + r, P(py) + r), fill=GOLD)
stroke(path)
# tick at the end of the line: a single round-ended check-mark stroke (short stroke down-right, long stroke up-right)
(ax, ay), (bx, by) = path[-14], path[-1]
hl = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / hl, (by - ay) / hl
vx, vy = bx + ux * 34, by + uy * 34 + 18                # vertex of the check, just beyond the end of the line
stroke([(vx - 30, vy - 30), (vx, vy), (vx + 74, vy - 82)])

# ---------------------------------------------------------------- paper planes (blank cream order paper): flat facets, no cast shadow
def plane(cx, cy, size, ang_deg):
    # local coords, nose at +x
    N = (110, 0); L = (-82, -66); R = (-82, 58); T = (-62, 2); K = (-48, 26)
    facets = [([N, L, T], (247, 244, 238)), ([N, R, T], (231, 226, 214)), ([N, T, K], (211, 205, 190))]
    a = math.radians(ang_deg); c, s = math.cos(a), math.sin(a)
    for poly, col in facets:
        pts = [(P(cx + size * (px * c - py * s)), P(cy + size * (px * s + py * c))) for px, py in poly]
        ld.polygon(pts, fill=col)
    # centre fold line
    n = (P(cx + size * (N[0] * c - N[1] * s)), P(cy + size * (N[0] * s + N[1] * c)))
    t = (P(cx + size * (T[0] * c - T[1] * s)), P(cy + size * (T[0] * s + T[1] * c)))
    ld.line([n, t], fill=(205, 198, 182), width=P(1.2))
def at(i): 
    i = min(i, len(path) - 2); (x0, y0), (x1, y1) = path[i], path[i + 1]
    return x0, y0, math.degrees(math.atan2(y1 - y0, x1 - x0))
x_, y_, a_ = at(740); plane(x_ + 58, y_ - 14, 0.46, a_ - 4)                  # smaller, further along the path (behind)
x_, y_, a_ = at(170); plane(x_, y_ - 4, 0.95, a_)                  # larger, close to the pad (in front)

# ---------------------------------------------------------------- the chef cut-out on top
cw = int(round(chef.width * W / chef.width)); ch = int(round(chef.height * W / chef.width))
canvas.paste(chef.resize((cw, ch), Image.LANCZOS), (0, 0), chef.resize((cw, ch), Image.LANCZOS))
# the panel stays flat green below the photo edge (cover any overhang)
d = ImageDraw.Draw(canvas)
d.rectangle((0, P(PHOTO_BOTTOM), W, H), fill=GREEN)

# ---------------------------------------------------------------- type
def font(path, px): return ImageFont.truetype(path, int(round(px * Z)))
MAN = font('fonts/Manrope-800.woff', 76)
def tracked(draw, x, y, text, f, fill, em=-0.03):
    for i, ch_ in enumerate(text):
        xi = x + f.getlength(text[:i + 1]) - f.getlength(ch_) + i * em * f.size
        draw.text((xi, y), ch_, font=f, fill=fill, anchor='ls')
M = P(72)
BASE1 = P(912); LH = P(79)
tracked(d, M, BASE1, 'You run the kitchen.', MAN, CREAM)
tracked(d, M, BASE1 + LH, 'We run the numbers.', MAN, GOLD)
# double rule: 224 px wide, 4 px lines, 4 px gap, 40 px below the headline
ry = BASE1 + LH + P(14) + P(40)
for off in (0, 8):
    d.rectangle((M, ry + P(off), M + P(224), ry + P(off + 4) - 1), fill=GOLD)
# supporting line
INT = font('fonts/Inter-Regular.otf', 38)
words = 'Payroll for shift staff, VAT returns and year-end accounts, sorted.'.split(' ')
lines, cur = [], ''
for w_ in words:
    t = (cur + ' ' + w_).strip()
    if INT.getlength(t) <= P(900): cur = t
    else: lines.append(cur); cur = w_
lines.append(cur)
assert len(lines) <= 2, lines
sy = ry + P(8 + 4) + P(40) + P(28)
for i, t in enumerate(lines):
    d.text((M, sy + i * P(53)), t, font=INT, fill=MIST, anchor='ls')
# footer: logo left (supplied file, on the green panel), phone right
lw = P(220); lh = int(round(logo.height * lw / logo.width))
foot_bottom = H - P(72)
canvas.paste(logo.resize((lw, lh), Image.LANCZOS), (M, foot_bottom - lh), logo.resize((lw, lh), Image.LANCZOS))
PH = font('fonts/Inter-SemiBold.otf', 28)
d.text((W - M, foot_bottom - lh // 2), '0161 566 1549', font=PH, fill=CREAM, anchor='rm')

canvas.save('RKN_post_chef_2160x2700.png')
canvas.resize((1080, 1350), Image.LANCZOS).save('RKN_post_chef_1080x1350.png')
print('built', lines, 'supporting bottom ~', (sy + (len(lines) - 1) * P(53)) / Z, 'logo top', (foot_bottom - lh) / Z)
