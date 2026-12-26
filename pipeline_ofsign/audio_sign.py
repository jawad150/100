"""Soundtrack for Organic Fostering "Questions on Cardboard", timed to reel_sign.py.
Each person's question in their own voice and the narrator's answers, over a warm fingerpicked acoustic guitar (Karplus-Strong) in A major with a soft bass, light shaker and claps from the
second question, a marker squeak while each question is written, a cardboard turn (a short whoosh and a soft slap)
on every flip, a gentle chime on each answer, soft swishes on the slides, and a warm end chord, with ducking.
-> workspace_ofsign/audio/mix.wav"""
import os, sys, importlib.util
import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
from audio_of import hp, bp, lp, reverb, SR, chime, whoosh, kick, snap, shaker, pad
_s = importlib.util.spec_from_file_location('rs_', os.path.join(HERE, 'reel_sign.py'))
R = importlib.util.module_from_spec(_s)
sys.argv = [sys.argv[0]]
_s.loader.exec_module(R)
WS, DUR = R.WS, R.DUR
N = int(SR * DUR)
rng = np.random.default_rng(83)
music = np.zeros((N, 2))
sfx = np.zeros((N, 2))
os.makedirs(f'{WS}/audio', exist_ok=True)


def tt(d):
    return np.arange(int(d * SR)) / SR


def add(buf, t0, x, g=1.0, pan=0.0):
    i = int(t0 * SR)
    if x.ndim == 1:
        l, r = np.sqrt(0.5 * (1 - pan)) * 1.414, np.sqrt(0.5 * (1 + pan)) * 1.414
        x = np.stack([x * l, x * r], 1)
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), N - i)
    if n > 0:
        buf[i:i + n] += x[:n] * g


def mf(m):
    return 440 * 2 ** ((m - 69) / 12)


def pluck(m, vel=0.2, dur=1.4):
    f = mf(m)
    p = max(2, int(SR / f))
    n = int(dur * SR)
    b = lp(rng.uniform(-1, 1, p), 3500) * vel if p > 16 else rng.uniform(-1, 1, p) * vel
    out = np.zeros(n)
    for i in range(0, n, p):
        seg = b[:min(p, n - i)]
        out[i:i + len(seg)] = seg
        b = 0.996 * 0.5 * (b + np.roll(b, -1))
    return out * np.minimum(1, (dur - np.arange(n) / SR) / 0.05)


def bassp(m, dur, vel=0.28):
    t = tt(dur)
    x = np.sin(2 * np.pi * mf(m) * t) + 0.2 * np.sin(4 * np.pi * mf(m) * t)
    return lp(x * np.exp(-t * 2.2) * np.minimum(1, t / 0.01), 500) * vel


def squeak(dur, vel=0.05):
    t = tt(dur)
    f = 2400 + 600 * np.sin(2 * np.pi * 3.1 * t)
    ph = np.cumsum(f) / SR
    x = np.sin(2 * np.pi * ph) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 5.5 * t)))
    x = x * 0.4 + bp(rng.normal(0, 1, len(t)), 2000, 6000) * 0.6
    return x * np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.06) * vel


def slap(vel=0.25):
    t = tt(0.25)
    x = lp(rng.normal(0, 1, len(t)), 1600) * np.exp(-t * 30) + np.sin(2 * np.pi * 120 * t) * np.exp(-t * 25) * 0.6
    return x * vel


# ------------------------------------------------------------------ music: fingerpicked A  E  F#m  D, 100 bpm
BPM = 100
B = 60 / BPM
CH = [[45, 52, 57, 61, 64], [40, 47, 52, 56, 59], [42, 49, 54, 57, 61], [38, 45, 50, 54, 57]]
PAT = [0, 2, 3, 4, 3, 2, 3, 4]
t, bar = 0.2, 0
while t < R.END_T + 0.2:
    ch = CH[bar % 4]
    for k, idx in enumerate(PAT):
        add(music, t + k * B / 2, pluck(ch[idx] + 12, 0.16 if k else 0.22), 1.0, -0.3 + 0.08 * k)
    add(music, t, bassp(ch[0], B * 1.9))
    add(music, t + 2 * B, bassp(ch[0] + (7 if bar % 2 else 0), B * 1.9, 0.24))
    if t > R.starts[1] - 0.2:
        for b in range(4):
            add(music, t + b * B + B / 2, shaker(0.08), 0.8, 0.35)
            if b in (1, 3):
                add(music, t + b * B, snap(0.11), 0.7, -0.15)
            if b in (0, 2) and t > R.starts[2]:
                add(music, t + b * B, kick(0.16), 0.7)
    t += 4 * B
    bar += 1
add(music, 0.1, pad([57, 64, 69], 3.0, 0.05, 1600))

# ------------------------------------------------------------------ effects
for i in range(len(R.SCENES)):
    ws, we, fs = R.sc_times(i)
    add(sfx, ws, squeak(we - ws, 0.045), 1.0, -0.1)
    add(sfx, fs, whoosh(R.FLIP, 2200, 600, 0.16), 1.0, 0.2)
    add(sfx, fs + R.FLIP * 0.9, slap(0.22))
    add(sfx, fs + R.FLIP + 0.05, chime(88, 0.10, 1.2))
    add(sfx, fs + R.FLIP + 0.15, chime(93, 0.07, 1.2))
for c in R.starts[1:]:
    add(sfx, c - R.TR / 2, whoosh(R.TR, 600, 3000, 0.14), 1.0, 0.4)
add(sfx, R.END_T - 0.1, whoosh(0.7, 3000, 500, 0.16, rev=True))
add(music, R.END_T, pad([45, 52, 57, 61, 64, 69], DUR - R.END_T, 0.12, 2200))
for k, m in enumerate([69, 73, 76, 81]):
    add(music, R.END_T + 0.1 + k * 0.12, pluck(m, 0.22, 2.4), 1.0, -0.3 + 0.2 * k)
add(sfx, R.END_T + 0.8, chime(93, 0.12, 1.6))

music = reverb(music, wet=0.18, length=1.6, key='room')
sfx = reverb(sfx, wet=0.08, length=0.8, key='street')

# ------------------------------------------------------------------ the voices: each person asks, the narrator answers
import soundfile as sf
from scipy import signal
from math import gcd
voice = np.zeros(N)
for name, at in R.VO_AT.items():
    v, sr = sf.read(f'{WS}/vo/{name}.wav')
    if v.ndim > 1:
        v = v.mean(1)
    g_ = gcd(SR, sr)
    v = signal.resample_poly(v, SR // g_, sr // g_)
    loud = np.abs(v) > 0.01
    v *= 10 ** (-15 / 20) / np.sqrt((v[loud] ** 2).mean())
    i = int(at * SR)
    m = min(len(v), N - i)
    voice[i:i + m] += v[:m]
voice = hp(voice, 90)
e = np.convolve(np.abs(voice), np.ones(480) / 480, 'same')
voice *= np.where(e > 0.1, (0.1 / np.maximum(e, 1e-9)) ** 0.4, 1.0)
voice = reverb(voice, wet=0.05, length=0.5, key='booth')
venv = np.convolve(np.abs(voice.mean(1)), np.ones(int(0.3 * SR)) / (0.3 * SR), 'same')
duck = 1 - 0.55 * np.clip(venv / 0.025, 0, 1)

out = (music * 0.9 + sfx) * duck[:, None] + voice * 1.05
out = np.tanh(out * 1.1) / np.tanh(1.1)
out *= 0.92 / np.abs(out).max()
wavfile.write(f'{WS}/audio/mix.wav', SR, (out * 32767).astype(np.int16))
print('mix written', DUR, 'peak', round(float(np.abs(out).max()), 3))
