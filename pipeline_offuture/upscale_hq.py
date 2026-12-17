"""HQ upscale of every Higgsfield image used in "Messages From The Future" (free, local, commercial-safe models):
1. Real-ESRGAN x4plus (BSD-3) on the original crop, then a second x4 pass on a half-size copy for finer texture
2. faces found with YuNet (OpenCV Zoo, MIT) and restored with GFPGAN v1.4 (Apache-2.0), blended back softly
3. light clarity + fine film grain so skin, knit and wood read as photo detail, not wax
-> workspace_offuture/hq/<name>.png  (panels 1440 px wide, hero 2160 px wide)"""
import os, sys, glob
import numpy as np
import cv2
import onnxruntime as ort
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from upscale_frames import CROPS, upscale, WS

OUT = f'{WS}/hq'
MD = f'{WS}/models'
FFHQ = np.float32([[192.98138, 239.94708], [318.90277, 240.1936], [256.63416, 314.01935],
                   [201.26117, 371.41043], [313.08905, 371.15118]])


def sess(path):
    so = ort.SessionOptions()
    so.intra_op_num_threads = os.cpu_count()
    return ort.InferenceSession(path, so, providers=['CPUExecutionProvider'])


def faces(rgb):
    h, w = rgb.shape[:2]
    det = cv2.FaceDetectorYN.create(f'{MD}/yunet.onnx', '', (w, h), 0.6, 0.3, 50)
    _, f = det.detect(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
    return [] if f is None else [r for r in f if r[2] > 40]


def restore(rgb, gfp, weight=0.75):
    out = rgb.astype(np.float32)
    h, w = rgb.shape[:2]
    for f in faces(rgb):
        lm = f[4:14].reshape(5, 2).astype(np.float32)
        M, _ = cv2.estimateAffinePartial2D(lm, FFHQ, method=cv2.LMEDS)
        crop = cv2.warpAffine(rgb, M, (512, 512), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        x = (crop.astype(np.float32) / 255 - 0.5) / 0.5
        y = gfp.run(None, {'input': x.transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0)
        y = np.clip((y + 1) / 2, 0, 1) * 255
        Mi = cv2.invertAffineTransform(M)
        back = cv2.warpAffine(y, Mi, (w, h), flags=cv2.INTER_CUBIC)
        m = np.zeros((512, 512), np.float32)
        cv2.ellipse(m, (256, 272), (176, 196), 0, 0, 360, 1.0, -1)
        m = cv2.GaussianBlur(m, (0, 0), 20)
        win = np.minimum.outer(*(2 * [np.clip(np.minimum(np.arange(512), 511 - np.arange(512)) / 40, 0, 1)]))
        m *= win.astype(np.float32)                                # always zero at the crop border: no seams
        mb = cv2.warpAffine(m, Mi, (w, h))[..., None] * weight
        out = out * (1 - mb) + back * mb
        print('   face', int(f[2]), 'px', flush=True)
    return np.clip(out, 0, 255).astype(np.uint8)


def finish(rgb, grain=3.2, clarity=0.35):
    a = rgb.astype(np.float32)
    blur = cv2.GaussianBlur(a, (0, 0), 6)
    a = a + clarity * (a - blur)                                  # local contrast, gentle
    fine = cv2.GaussianBlur(a, (0, 0), 1.0)
    a = a + 0.35 * (a - fine)                                      # micro sharpening
    g = np.random.default_rng(7).normal(0, 1, a.shape[:2]).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 0.6)
    lum = a.mean(2, keepdims=True) / 255
    a += g[..., None] * grain * (1.15 - lum)
    return np.clip(a, 0, 255).astype(np.uint8)


def hq(img, sr, gfp, width):
    up1 = upscale(img, sr)                                         # x4
    half = up1.resize((up1.width // 2, up1.height // 2), Image.LANCZOS)
    up2 = upscale(half, sr)                                        # x4 again -> 8x total
    up2 = up2.resize((width, round(up2.height * width / up2.width)), Image.LANCZOS)
    a = np.asarray(up2.convert('RGB'))
    a = restore(a, gfp)
    return Image.fromarray(finish(a))


def main():
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]
    sr = sess(glob.glob(f'{WS}/esrgan_dl/**/*.onnx', recursive=True)[0])
    gfp = sess(f'{MD}/gfpgan_1.4.onnx')
    jobs = {k: v for k, v in CROPS.items()}
    jobs['hero'] = ('hero', None)
    for name, (src, box) in jobs.items():
        if only and name not in only:
            continue
        im = Image.open(f'{WS}/src/{src}.jpg').convert('RGB')
        if box:
            im = im.crop(box)
        if name == 'hero':
            up = upscale(im, sr)                                   # already 864 px: one x4 pass is plenty
            up = up.resize((2160, round(up.height * 2160 / up.width)), Image.LANCZOS)
            out = Image.fromarray(finish(restore(np.asarray(up), gfp), 2.6, 0.25))
        else:
            out = hq(im, sr, gfp, 1440)
        out.save(f'{OUT}/{name}.png')
        print(name, im.size, '->', out.size, flush=True)


if __name__ == '__main__':
    main()
