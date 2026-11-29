"""Background removal with the IS-Net general-use ONNX model (same pre/post-processing as rembg).
python cutout.py in.png out_rgba.png"""
import sys, numpy as np, onnxruntime as ort
from PIL import Image
import os
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'workspace_trends', 'models', 'isnet.onnx')


def matte(img):
    s = ort.InferenceSession(M, providers=['CPUExecutionProvider'])
    im = img.convert('RGB').resize((1024, 1024), Image.LANCZOS)
    a = np.array(im).astype(np.float32)
    a = a / max(a.max(), 1e-6)
    a = (a - 0.5) / 1.0
    x = a.transpose(2, 0, 1)[None].astype(np.float32)
    p = s.run(None, {s.get_inputs()[0].name: x})[0][:, 0]
    p = (p - p.min()) / (p.max() - p.min() + 1e-9)
    m = Image.fromarray((p[0] * 255).astype(np.uint8)).resize(img.size, Image.LANCZOS)
    return m


if __name__ == '__main__':
    img = Image.open(sys.argv[1]).convert('RGB')
    m = matte(img)
    out = img.copy()
    out.putalpha(m)
    out.save(sys.argv[2])
    print('cutout', sys.argv[2], img.size)
