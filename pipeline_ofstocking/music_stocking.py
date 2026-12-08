"""Music bed for "The Extra Stocking": a music-box arrangement of Silent Night (Gruber, 1818, public domain),
synthesised here from scratch: music-box melody, soft arpeggios and bass, a string pad that swells on Christmas
morning, a light sleigh-bell shimmer, plus a phone tap and fire crackle. Writes workspace_stocking/audio/music.wav."""
import os
import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = f'{ROOT}/workspace_stocking/audio'
SR = 48000
DUR = 34.0
E = 0.26           # one eighth note, seconds
T0 = 0.40          # first melody note
N = int(SR * DUR)
rng = np.random.default_rng(7)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


G, A, Ee, F, D, C = 79, 81, 76, 77, 74, 72
D2, B, C2, F2, E2 = 86, 83, 84, 89, 88
MEL = [  # (midi, eighths)
    (G, 3), (A, 1), (G, 2), (Ee, 6), (G, 3), (A, 1), (G, 2), (Ee, 6),                       # Silent night, holy night
    (D2, 4), (D2, 2), (B, 6), (C2, 4), (C2, 2), (G, 6),                                     # All is calm, all is bright
    (A, 4), (A, 2), (C2, 3), (B, 1), (A, 2), (G, 3), (A, 1), (G, 2), (Ee, 6),               # Round yon virgin...
    (D2, 4), (D2, 2), (F2, 3), (D2, 1), (B, 2), (C2, 6), (E2, 6),                           # Holy infant so tender and mild
    (C2, 3), (G, 1), (Ee, 2), (G, 3), (F, 1), (D, 2), (C, 12),                              # Sleep in heavenly peace
]
CHORDS = {'C': (48, 55, 64), 'G': (43, 50, 59), 'F': (41, 48, 57), 'G7': (43, 53, 59)}
BARS = ['C', 'C', 'C', 'C', 'G', 'G', 'C', 'C', 'F', 'F', 'C', 'C', 'G', 'G', 'C', 'C', 'C', 'G7', 'C', 'C']


def bar_t(i):
    return T0 + i * 6 * E


def music_box(f, dur=3.0, amp=1.0):
    t = np.arange(int(SR * dur)) / SR
    x = (np.exp(-t / 1.5) * np.sin(2 * np.pi * f * t)
         + 0.28 * np.exp(-t / 0.30) * np.sin(2 * np.pi * 2 * f * t)
         + 0.07 * np.exp(-t / 0.10) * np.sin(2 * np.pi * 5.4 * f * t)
         + 0.05 * np.exp(-t / 0.14) * np.sin(2 * np.pi * 3.9 * f * t))
    att = np.clip(t / 0.003, 0, 1)
    return x * att * amp


def soft_piano(f, dur=3.5, amp=1.0):
    t = np.arange(int(SR * dur)) / SR
    x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.6)
         + 0.1 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.3))
    return x * np.exp(-t / 1.8) * np.clip(t / 0.01, 0, 1) * amp


def add(buf, x, t):
    i = int(t * SR)
    if i >= len(buf):
        return
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n]


mel = np.zeros(N)
acc = np.zeros(N)
pad = np.zeros(N)
fx = np.zeros(N)

# melody
t = T0
for k, (m, d) in enumerate(MEL):
    v = 0.55 + 0.1 * rng.random()
    if k >= len(MEL) - 1:
        v = 0.6
    add(mel, music_box(hz(m), 4.0 if d >= 6 else 3.0, v), t + rng.normal(0, 0.004))
    t += d * E

# accompaniment: bar 0-3 a single low note, then gentle arpeggios and a soft bass
for i, ch in enumerate(BARS):
    r, fi, th = CHORDS[ch]
    bt = bar_t(i)
    if i < 4:
        add(acc, music_box(hz(r + 24), 3.0, 0.22), bt)
        continue
    for j, m in enumerate([r + 12, fi + 12, th + 12, fi + 12 + 0, th + 12, fi + 24]):
        add(acc, music_box(hz(m + 12), 2.0, 0.13 if i < 8 else 0.17), bt + j * E)
    add(acc, soft_piano(hz(r), 3.4, 0.5), bt)
    if i == len(BARS) - 1:
        add(acc, soft_piano(hz(r - 12), 5.0, 0.4), bt)

# string pad: enters with Christmas morning (bar 8), peaks on bar 12-15, settles at the end
tt = np.arange(N) / SR
pad_env = np.interp(tt, [0, bar_t(8) - 0.5, bar_t(8) + 2.5, bar_t(12), bar_t(15), bar_t(18), DUR - 1.0, DUR],
                    [0, 0, 0.45, 0.7, 0.9, 0.55, 0.35, 0])
for i, ch in enumerate(BARS):
    if i < 8:
        continue
    t0, t1 = bar_t(i), bar_t(i + 1) if i < len(BARS) - 1 else DUR
    i0, i1 = int(t0 * SR), int(min(t1 + 0.15, DUR) * SR)
    seg_t = np.arange(i1 - i0) / SR
    x = np.zeros(i1 - i0)
    for m in CHORDS[ch]:
        for det in (-0.12, 0.0, 0.11):
            f = hz(m + 12) * 2 ** (det / 12)
            ph = rng.random() * 2 * np.pi
            x += signal.sawtooth(2 * np.pi * f * seg_t + ph) * 0.06
    xf = np.clip(seg_t / 0.12, 0, 1) * np.clip((seg_t[-1] - seg_t) / 0.12, 0, 1)
    pad[i0:i1] += x * xf
b, a = signal.butter(2, 1500 / (SR / 2))
pad = signal.lfilter(b, a, pad) * pad_env * 0.9
vib = 1 + 0.004 * np.sin(2 * np.pi * 5.0 * tt)
pad = pad * vib

# sleigh bell shimmer on Christmas morning
bb, ba = signal.butter(2, [5500 / (SR / 2), 11000 / (SR / 2)], 'band')
for k in range(int(8 / E)):
    tk = bar_t(8) - 0.6 + k * E / 2
    amp = 0.10 * np.exp(-k / 20) * (0.6 + 0.4 * rng.random())
    n = int(0.09 * SR)
    jt = np.arange(n) / SR
    x = signal.lfilter(bb, ba, rng.normal(0, 1, n)) * np.exp(-jt / 0.025) * amp
    add(fx, x, tk)

# phone tap on "Add to basket", and fire crackle on Christmas Eve
n = int(0.03 * SR)
add(fx, signal.lfilter(*signal.butter(2, 2500 / (SR / 2), 'high'), rng.normal(0, 1, n)) * np.exp(-np.arange(n) / SR / 0.004) * 0.25, 3.0)
cb, ca = signal.butter(2, [800 / (SR / 2), 6000 / (SR / 2)], 'band')
for tk in np.sort(rng.uniform(9.0, 12.9, 46)):
    n = int(0.012 * SR)
    x = signal.lfilter(cb, ca, rng.normal(0, 1, n)) * np.exp(-np.arange(n) / SR / 0.003) * (0.05 + 0.1 * rng.random())
    add(fx, x, tk)
hiss = signal.lfilter(*signal.butter(2, 900 / (SR / 2)), rng.normal(0, 1, N)) * 0.01
fx += hiss * np.interp(tt, [8.8, 9.4, 12.5, 13.1], [0, 1, 1, 0])

dry = mel * 0.55 + acc * 0.55 + pad + fx


def reverb(x, rt=1.6, seed=0):
    r = np.random.default_rng(seed)
    n = int(SR * rt * 1.5)
    it = np.arange(n) / SR
    ir = r.normal(0, 1, n) * np.exp(-it * 6.9 / rt)
    ir = signal.lfilter(*signal.butter(1, 5000 / (SR / 2)), ir)
    ir[:int(0.012 * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum())
    return signal.fftconvolve(x, ir)[:len(x)]


L = dry * 0.82 + reverb(dry, 1.8, 1) * 0.42
R = dry * 0.82 + reverb(dry, 1.8, 2) * 0.42
out = np.stack([L, R], 1)
out *= np.interp(tt, [0, 0.05, DUR - 1.2, DUR], [0, 1, 1, 0])[:, None]
out = out / np.abs(out).max() * 0.85
os.makedirs(OUT, exist_ok=True)
wavfile.write(f'{OUT}/music.wav', SR, (out * 32767).astype(np.int16))
print('wrote', f'{OUT}/music.wav', DUR, 's')
