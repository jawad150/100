"""Take 2 plates for "Messages From The Future": the user's full-size Higgsfield photos (workspace_offuture/real/*.jpg,
3:4) cropped to 9:16, and the misspelled biscuit lettering in the two phone shots covered with the row of holes
from just above it. -> workspace_offuture/real/plates/{hero,p1,p3,p4,p6,p7}.png"""
import os
import numpy as np, cv2

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'workspace_offuture', 'real'))
CROPS = {'hero': ('s1_hero', 230), 'p1': ('s2_phone_table', 300), 'p3': ('s3_phone_hand', 280),
         'p4': ('s4_reading', 150), 'p6': ('s5_2026_typing', 170), 'p7': ('s6_2026_relief', 160)}
BISCUIT = {'p1': (1005, 1125, 1338, 1376), 'p3': (1035, 1125, 1338, 1376)}      # x0, x1, y0, y1 of the lettering

os.makedirs(f'{R}/plates', exist_ok=True)
for k, (f, x0) in CROPS.items():
    a = cv2.imread(f'{R}/{f}.jpg')[:2000, x0:x0 + 1125].astype(np.float32)
    if k in BISCUIT:
        bx0, bx1, by0, by1 = BISCUIT[k]
        m = np.zeros(a.shape[:2], np.float32)
        m[by0:by1, bx0:bx1] = 1
        m = cv2.GaussianBlur(m, (0, 0), 5)[..., None]
        a = a * (1 - m) + np.roll(a, 34, 0) * m
    cv2.imwrite(f'{R}/plates/{k}.png', np.clip(a, 0, 255).astype(np.uint8))
    print(k, a.shape)
