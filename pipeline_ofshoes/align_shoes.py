"""Line every doormat photo up with scene 5 (SIFT on the door, skirting and floor, RANSAC similarity transform: scale, shift, small rotation), so the match cuts
hold the mat, door and floor still while only the shoes change. -> workspace_ofshoes/aligned/s1..s6.png (1131x2000)"""
import os
import numpy as np, cv2
WS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'workspace_ofshoes'))
REF = 5                                                   # the closest-framed photo: everything else scales down onto it
ref = cv2.imread(f'{WS}/img/s{REF}.jpg')
h, w = ref.shape[:2]
sift = cv2.SIFT_create(6000)
def feats(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    m = np.full(g.shape, 255, np.uint8)
    H_, W_ = g.shape
    m[int(H_ * 0.52):int(H_ * 0.80), int(W_ * 0.12):int(W_ * 0.92)] = 0     # ignore the shoes on the mat
    return sift.detectAndCompute(g, m)
kr, dr = feats(ref)
bf = cv2.BFMatcher()
for i in range(1, 7):
    img = cv2.imread(f'{WS}/img/s{i}.jpg')
    if i == REF:
        cv2.imwrite(f'{WS}/aligned/s{REF}.png', ref); cv2.imwrite(f'{WS}/aligned/v{REF}.png', np.full((h, w), 255, np.uint8)); print(REF, 'ref'); continue
    k, d = feats(img)
    ms = [m for m, n in bf.knnMatch(d, dr, k=2) if m.distance < 0.72 * n.distance]
    src = np.float32([k[m.queryIdx].pt for m in ms]); dst = np.float32([kr[m.trainIdx].pt for m in ms])
    A, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=4.0)   # scale + shift + tiny turn
    # refine on the still parts of the frame (door, skirting, floor) with ECC
    gr = cv2.GaussianBlur(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), (0, 0), 2).astype(np.float32) / 255
    gi = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), (0, 0), 2).astype(np.float32) / 255
    em = np.full((h, w), 255, np.uint8)
    em[int(h * 0.48):int(h * 0.82), :] = 0                                   # not the shoes
    em[:int(h * 0.36), int(w * 0.38):] = 0                                   # not the coat, which changes too
    Ae = A.astype(np.float32)
    try:
        _, Ae = cv2.findTransformECC(gr, gi, cv2.invertAffineTransform(Ae).astype(np.float32), cv2.MOTION_AFFINE,
                                     (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), em, 5)
        A = cv2.invertAffineTransform(Ae)
        print('   ecc refined', i)
    except cv2.error as e:
        print('   ecc failed', i, e)
    out = cv2.warpAffine(img, A, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    valid = cv2.warpAffine(np.full(img.shape[:2], 255, np.uint8), A, (w, h), flags=cv2.INTER_NEAREST, borderValue=0)
    cv2.imwrite(f'{WS}/aligned/v{i}.png', cv2.erode(valid, np.ones((9, 9), np.uint8)))    # real-photo area
    cv2.imwrite(f'{WS}/aligned/s{i}.png', out)
    print(i, len(ms), 'matches', int(inl.sum()), 'inliers')

# scene 5: one trainer carried a brand-like swoosh; paint it out so every shoe is plain and neutral
a = cv2.imread(f'{WS}/aligned/s5.png')
for pts, grow, rad in (([(378, 1250), (410, 1215), (470, 1180), (512, 1168), (500, 1190), (450, 1225), (400, 1262)], 9, 7),
                       ([(395, 1268), (430, 1230), (480, 1196), (520, 1176), (522, 1204), (480, 1236), (440, 1270), (410, 1285)], 7, 9)):
    m = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
    m = cv2.dilate(m, np.ones((grow, grow), np.uint8))
    b = cv2.inpaint(a, m, rad, cv2.INPAINT_TELEA).astype(np.float32)
    mb = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 4)[..., None]
    b = b * (1 - mb * 0.6) + cv2.GaussianBlur(b, (0, 0), 2.5) * mb * 0.6
    b += np.random.default_rng(2).normal(0, 2.5, a.shape[:2])[..., None] * mb
    a = np.clip(b, 0, 255).astype(np.uint8)
cv2.imwrite(f'{WS}/aligned/s5.png', a)
print('scene 5 logo removed')
