# /// script
# dependencies = ["numpy", "pillow", "opencv-python-headless"]
# ///
import numpy as np, cv2
from PIL import Image
photo = Image.open('assets/photo.png').convert('RGB'); W, H = photo.size
u2 = np.asarray(Image.open('assets/mask_u2.png')).astype(np.float32) / 255
# keep only the chef: a generous polygon that excludes the second cook (original photo px)
chef_region = np.array([(1195, 0), (2000, 0), (2000, 1493), (1285, 1493), (1292, 1250), (1100, 1250), (1100, 1105), (1106, 1060), (1125, 1030),
                        (1165, 1016), (1215, 1034), (1245, 1030), (1300, 1020), (1320, 1004), (1335, 900), (1388, 800), (1380, 700), (1210, 700)], np.int32)
reg = np.zeros((H, W), np.uint8); cv2.fillPoly(reg, [chef_region], 255)
m = (u2 > 0.5).astype(np.uint8) * 255
m = cv2.bitwise_and(m, reg)
# drop grey slivers of the second cook's shirt where it meets the chef's apron
rgb = np.asarray(photo).astype(int)
sat = rgb.max(2) - rgb.min(2); lum = rgb.mean(2)
band = np.zeros((H, W), bool); band[780:1060, 1200:1420] = True
m[band & (sat < 28) & (lum < 120)] = 0
# pencil (thin, missed by the model)
pencil = np.array([(1127, 1113), (1122, 1100), (1243, 992), (1263, 995), (1264, 1010), (1141, 1118)], np.int32)
cv2.fillPoly(m, [pencil], 255)
# the notepad (cream, missed by the model): traced by hand
pad = np.array([(978, 1290), (1008, 1220), (1105, 1108), (1198, 1118), (1202, 1135), (1168, 1362), (1135, 1368), (1100, 1352), (1000, 1330)], np.int32)
cv2.fillPoly(m, [pad], 255)
# keep the biggest blob, fill holes, tidy edges
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
keep = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = (lab == keep).astype(np.uint8) * 255
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
m = cv2.GaussianBlur(m, (0, 0), 1.3)
a = np.dstack([np.asarray(photo), m])
Image.fromarray(a, 'RGBA').save('assets/chef_cutout.png')
vis = np.asarray(photo).astype(float) * (m[..., None] / 255) + np.array([255, 0, 255]) * (1 - m[..., None] / 255)
Image.fromarray(vis.astype(np.uint8)).resize((1000, 746)).save('/tmp/claude-0/-home-user-100/90a4ef87-416d-5abd-8ce6-7c6f7b6773ff/scratchpad/chef_vis.png')
print('ok', int((m > 127).sum()))
