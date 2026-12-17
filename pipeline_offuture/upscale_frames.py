"""Cut the frames out of the Higgsfield storyboard / style sheet (workspace_offuture/src) and upscale them 4x with
Real-ESRGAN x4plus (BSD-3, ONNX, tiled 128px with overlap). -> workspace_offuture/frames/*.png"""
import os, glob
import numpy as np
import onnxruntime as ort
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
WS = f'{ROOT}/workspace_offuture'
MODEL = glob.glob(f'{WS}/esrgan_dl/**/*.onnx', recursive=True)[0]
OUT = f'{WS}/frames'
T, OV = 128, 16

# board panels (x0, y0, x1, y1), inset inside the plum borders
COLS = [(40, 222), (241, 423), (441, 623), (641, 824)]
ROWS = [(224, 571), (673, 1020)]
CROPS = {}
for r, (y0, y1) in enumerate(ROWS):
    for c, (x0, x1) in enumerate(COLS):
        CROPS[f'p{r * 4 + c + 1}'] = ('board', (x0 + 4, y0 + 4, x1 - 3, y1 - 3))
CROPS.update({'char2033': ('style', (42, 299, 276, 622)), 'loc2033': ('style', (315, 299, 549, 622)),
              'char2026': ('style', (42, 714, 276, 1037)), 'loc2026': ('style', (315, 714, 549, 1037))})


def upscale(img, sess):
    a = np.asarray(img.convert('RGB')).astype(np.float32) / 255
    h, w = a.shape[:2]
    ph, pw = max(h, T), max(w, T)
    pad = np.pad(a, ((0, ph - h), (0, pw - w), (0, 0)), mode='reflect')
    out = np.zeros((ph * 4, pw * 4, 3), np.float32)
    wsum = np.zeros((ph * 4, pw * 4, 1), np.float32)
    step = T - OV
    ys = list(range(0, max(1, ph - T + 1), step)) + [ph - T]
    xs = list(range(0, max(1, pw - T + 1), step)) + [pw - T]
    ramp = np.minimum(np.arange(T * 4) + 1, np.arange(T * 4)[::-1] + 1).astype(np.float32)
    ramp = np.minimum(ramp / (OV * 4 / 2), 1)
    wt = (ramp[:, None] * ramp[None, :])[..., None]
    name = sess.get_inputs()[0].name
    for y in sorted(set(ys)):
        for x in sorted(set(xs)):
            tile = pad[y:y + T, x:x + T].transpose(2, 0, 1)[None]
            o = sess.run(None, {name: tile})[0][0].transpose(1, 2, 0)
            out[y * 4:(y + T) * 4, x * 4:(x + T) * 4] += o * wt
            wsum[y * 4:(y + T) * 4, x * 4:(x + T) * 4] += wt
    out = out / np.maximum(wsum, 1e-6)
    out = out[:h * 4, :w * 4]
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))


def main():
    os.makedirs(OUT, exist_ok=True)
    so = ort.SessionOptions()
    so.intra_op_num_threads = os.cpu_count()
    sess = ort.InferenceSession(MODEL, so, providers=['CPUExecutionProvider'])
    for name, (src, box) in CROPS.items():
        if os.path.exists(f'{OUT}/{name}.png'):
            continue
        im = Image.open(f'{WS}/src/{src}.jpg').crop(box)
        up = upscale(im, sess)
        up.save(f'{OUT}/{name}.png')
        print(name, im.size, '->', up.size, flush=True)


if __name__ == '__main__':
    main()
