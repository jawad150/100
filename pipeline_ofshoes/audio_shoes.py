"""Soundtrack for Organic Fostering "Shoes by the Door", timed to reel_shoes.py: a soft felt-piano theme in F that
warms as the years pass (pad and low strings join from Year 1), the front door closing at the start, a soft pat of
shoes set down on the mat at each match cut, a gentle shimmer on the cuts, birdsong from Month 3, a door opening
for the grown-up visit, a resolving chord on the end card, under the narrator (Kokoro Emma) with ducking.
-> workspace_ofshoes/audio/mix.wav"""
import os, sys, importlib.util
import numpy as np
from scipy import signal
from scipy.io import wavfile
import soundfile as sf
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
from audio_of import hp, bp, lp, reverb, SR, chime, whoosh, pop, piano, pad, bass, bird, shimmer
_s = importlib.util.spec_from_file_location('rs', os.path.join(HERE, 'reel_shoes.py'))
R = importlib.util.module_from_spec(_s)
sys.argv = [sys.argv[0]]
_s.loader.exec_module(R)
WS, DUR = R.WS, R.DUR
N = int(SR * DUR)
rng = np.random.default_rng(31)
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


def thud(vel=0.3, f=110):
    """a shoe set down on a coir mat: soft low knock plus a brushy scrape"""
    t = tt(0.35)
    knock = np.sin(2 * np.pi * f * t) * np.exp(-t * 28)
    brush = bp(rng.normal(0, 1, len(t)), 500, 3500) * np.exp(-t * 18) * 0.35
    return lp(knock + brush, 3000) * vel


def door(close=True, vel=0.5):
    t = tt(1.2)
    latch = bp(rng.normal(0, 1, len(t)), 1500, 6000) * np.exp(-((t - (0.42 if close else 0.05)) / 0.012) ** 2) * 1.2
    body = np.sin(2 * np.pi * 70 * t) * np.exp(-np.clip(t - 0.4, 0, None) * 9) * (t > 0.4) * (1.0 if close else 0.3)
    air = lp(rng.normal(0, 1, len(t)), 600) * np.sin(np.pi * np.clip(t / 0.5, 0, 1)) * 0.25
    return (latch + body + air) * vel


BEAT = 60 / 72
prog = [[53, 57, 60], [50, 53, 57], [46, 50, 53], [48, 52, 55]]          # F  Dm  Bb  C
t, i = 0.3, 0
mel = [72, 69, 70, 67, 69, 65, 67, 64]
while t < R.END:
    ch = prog[i % 4]
    L = 4 * BEAT
    warm = min(1.0, max(0.0, (t - R.CUTS[3]) / 6))
    for k in range(4):
        add(music, t + k * BEAT, piano(ch[k % 3] + 12, 1.4, 0.16 + 0.04 * warm), 1.0, -0.25 + 0.15 * k)
    add(music, t + BEAT * 0.5, piano(mel[(2 * i) % 8], 1.6, 0.22), 1.0, 0.2)
    add(music, t + BEAT * 2.5, piano(mel[(2 * i + 1) % 8], 1.6, 0.2), 1.0, 0.1)
    add(music, t, piano(ch[0] - 12, 2.6, 0.18))
    if warm > 0:
        add(music, t, pad([m + 12 for m in ch], L + 0.3, 0.10 * warm, 1600))
        add(music, t, bass(ch[0] - 24, L * 0.95, 0.14 * warm))
    t += L
    i += 1
# end card: resolving F major
add(music, R.END, pad([41, 48, 53, 57, 60, 65], R.DUR - R.END, 0.16, 1800))
for k, m in enumerate([65, 69, 72, 77]):
    add(music, R.END + 0.1 + k * 0.18, piano(m, 2.4, 0.2))
add(sfx, R.END + 0.4, chime(84, 0.12, 2.0))

# sound design
add(sfx, 0.05, door(True, 0.35), 1.0, -0.4)
for k, c in enumerate(R.CUTS[1:], 1):
    add(sfx, c - 0.15, thud(0.30 + 0.03 * k, 100 + 10 * k), 1.0, 0.1)
    add(sfx, c - 0.05, thud(0.20, 130), 1.0, -0.1)
    add(sfx, c - 0.4, shimmer(0.7, 0.06, 84), 1.0)
add(sfx, R.CUTS[5] - 0.9, door(False, 0.28), 1.0, -0.4)
for _ in range(10):
    add(sfx, rng.uniform(R.CUTS[2] + 0.3, R.CUTS[5]), bird(rng.uniform(0.02, 0.04)), 1.0, rng.uniform(-0.8, 0.8))
room = lp(rng.normal(0, 1, (N, 2)), 400) * 0.006
sfx += room

music = reverb(music, wet=0.24, length=2.4, key='room')
sfx = reverb(sfx, wet=0.12, length=1.2, key='hall')

voice = np.zeros(N)
for k, at in R.VS.items():
    v, sr = sf.read(f'{WS}/vo/{k}.wav')
    g_ = gcd(SR, sr)
    v = signal.resample_poly(v, SR // g_, sr // g_)
    loud = np.abs(v) > 0.01
    v *= 10 ** (-15 / 20) / np.sqrt((v[loud] ** 2).mean())
    i0 = int(at * SR)
    m = min(len(v), N - i0)
    voice[i0:i0 + m] += v[:m]
voice = hp(voice, 80)
e = np.convolve(np.abs(voice), np.ones(480) / 480, 'same')
voice *= np.where(e > 0.1, (0.1 / np.maximum(e, 1e-9)) ** 0.4, 1.0)
voice = reverb(voice, wet=0.07, length=0.7, key='booth')
venv = np.convolve(np.abs(voice.mean(1)), np.ones(int(0.3 * SR)) / (0.3 * SR), 'same')
duck = 1 - 0.5 * np.clip(venv / 0.025, 0, 1)

out = (music * 0.9 + sfx) * duck[:, None] + voice * 1.05
fade = np.minimum(1, np.arange(N) / (0.4 * SR)) * np.minimum(1, (N - np.arange(N)) / (1.0 * SR))
out *= fade[:, None]
out = np.tanh(out * 1.1) / np.tanh(1.1)
out /= max(1.0, np.abs(out).max() / 0.95)
wavfile.write(f'{WS}/audio/mix.wav', SR, (out * 32767).astype(np.int16))
print('mix written', DUR, 'peak', round(float(np.abs(out).max()), 3))
