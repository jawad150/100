"""Music bed for "Told by Teddy": an original, gentle felt-piano piece synthesised from scratch (no samples):
soft broken chords (C - Am - F - G, then a lift to F - G - C on the ending), a simple lullaby melody that enters after
the first line, a warm low pad, and a music-box sparkle on the end card. Writes workspace_ofteddy/audio/music.wav.
python music_teddy.py [duration_seconds]"""
import os, sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = f'{ROOT}/workspace_ofteddy/audio'
SR = 48000
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 36.0
N = int(SR * DUR)
BPM = 70
BEAT = 60 / BPM
rng = np.random.default_rng(11)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def piano(m, dur, vel=0.5, bright=1.0):
    """felt-piano-ish tone: a few inharmonic partials, soft hammer, exponential decay"""
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = hz(m)
    out = np.zeros(n)
    for k, amp in enumerate([1.0, 0.42, 0.20, 0.10, 0.05, 0.025], 1):
        fk = f * k * (1 + 0.0004 * k * k)
        dec = np.exp(-t * (0.9 + 0.55 * k) * (1.2 if f > 600 else 1.0))
        out += amp * (bright ** (k - 1)) * np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28)) * dec
    att = np.minimum(1, t / 0.008)
    rel = np.minimum(1, (dur - t) / 0.25)
    out *= att * np.clip(rel, 0, 1)
    # felt: gentle low-pass
    b, a = signal.butter(2, min(0.99, 3200 / (SR / 2)))
    return signal.lfilter(b, a, out) * vel


def musicbox(m, dur=1.6, vel=0.18):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = hz(m)
    s = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t * 9)) * np.exp(-t * 3.2)
    return s * np.minimum(1, t / 0.002) * vel


def add(buf, x, t0):
    i = int(t0 * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[:j - i]


L = np.zeros(N)
R = np.zeros(N)

# chords: (root bass, chord tones) per bar of 4 beats
C, Am, F, G, Em = (48, [60, 64, 67]), (45, [57, 60, 64]), (41, [57, 60, 65]), (43, [55, 59, 62]), (40, [55, 59, 64])
PROG = [C, Am, F, G, C, Em, F, G, Am, F, C, G, F, G, C, C]
bar = 4 * BEAT
t = 0.3
for bi, (bass, ch) in enumerate(PROG):
    if t > DUR - 1:
        break
    add(L, piano(bass, bar * 1.5, 0.30), t)
    add(R, piano(bass, bar * 1.5, 0.26), t)
    pattern = [ch[0], ch[1], ch[2], ch[1] + 12 if bi % 2 else ch[2] + 5, ch[2], ch[1], ch[0] + 12, ch[1]]
    for k, m in enumerate(pattern):
        tt = t + k * BEAT / 2 + rng.normal(0, 0.006)
        v = 0.11 + 0.03 * (k == 0) + rng.normal(0, 0.008)
        pan = 0.5 + 0.25 * np.sin(k)
        x = piano(m, 2.2, v, 0.8)
        add(L, x * (1 - pan * 0.6), tt)
        add(R, x * (0.4 + pan * 0.6), tt)
    t += bar

# lullaby melody, enters at bar 2 (quarter-note grid)
MEL = [(None, 4),
       (67, 2), (69, 1), (67, 1), (64, 4),                    # bar 2
       (65, 2), (64, 1), (62, 1), (60, 4),
       (64, 2), (65, 1), (67, 1), (72, 3), (71, 1),
       (69, 2), (67, 2), (65, 2), (62, 2),
       (64, 2), (67, 1), (64, 1), (60, 4),
       (62, 2), (64, 1), (65, 1), (67, 4),
       (69, 2), (72, 2), (71, 2), (67, 2),
       (65, 2), (64, 2), (62, 4),
       (64, 2), (65, 1), (67, 1), (69, 4),
       (72, 3), (71, 1), (69, 2), (67, 2),
       (65, 2), (69, 2), (67, 4),
       (64, 2), (62, 2), (60, 8)]
tt = 0.3
for m, q in MEL:
    if m is not None and tt < DUR - 1.5:
        x = piano(m + 12, max(1.6, q * BEAT * 1.4), 0.15, 0.9)
        add(L, x * 0.9, tt + 0.01)
        add(R, x, tt)
    tt += q * BEAT

# warm pad (filtered saw-ish), slow swell
tp = np.arange(N) / SR
pad = np.zeros(N)
for m in (48, 55, 60, 64):
    f = hz(m)
    for det in (-0.12, 0.12):
        pad += signal.sawtooth(2 * np.pi * f * (1 + det / 100) * tp) * 0.5
b, a = signal.butter(2, 900 / (SR / 2))
pad = signal.lfilter(b, a, pad) * 0.010
pad *= np.clip(tp / 6, 0, 1) * (0.7 + 0.3 * np.sin(2 * np.pi * tp / 11))
L += pad
R += pad

# music-box sparkle on the end card (last ~6 s)
for k, m in enumerate([84, 88, 91, 96, 91, 88, 84]):
    tt = DUR - 6.2 + k * 0.42
    add(L, musicbox(m), tt)
    add(R, musicbox(m), tt + 0.012)

# simple room: two short feedback delays
def room(x):
    y = x.copy()
    for d, g in ((0.031, 0.32), (0.047, 0.26), (0.073, 0.2), (0.11, 0.14)):
        k = int(d * SR)
        y[k:] += x[:-k] * g
    return y

L, R = room(L), room(R)
fade = np.ones(N)
fo = int(2.5 * SR)
fade[-fo:] = np.linspace(1, 0, fo) ** 1.5
st = np.stack([L, R], 1) * fade[:, None]
st /= np.abs(st).max() / 0.6
os.makedirs(OUT, exist_ok=True)
wavfile.write(f'{OUT}/music.wav', SR, (st * 32767).astype(np.int16))
print('wrote music', DUR, 's')
