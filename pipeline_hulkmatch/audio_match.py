"""Soundtrack for Hulk Marketing "The Search Cup Final", timed to reel_match.py: stadium crowd bed with a clap-and-drum
chant, referee whistles, the crowd "ooh" at each Smith mistake, VAR tension (drone and ticks), a decision hit, the
GOAL roar with an air horn, replay rewind, booking tap and chime, broadcast whooshes on the logo wipes, full-time
whistle and end-card hits, under the commentary (Kokoro TTS "George", Apache 2.0). -> workspace_hulkmatch/audio/mix.wav"""
import os, sys, importlib.util
import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
from audio_of import hp, bp, lp, reverb, SR, chime, whoosh, pop, tick, boom, kick, snap, riser
_s = importlib.util.spec_from_file_location('rm', os.path.join(HERE, 'reel_match.py'))
R = importlib.util.module_from_spec(_s)
_s.loader.exec_module(R)
WS = R.WS
DUR = R.DUR
N = int(SR * DUR)
rng = np.random.default_rng(41)
sfx = np.zeros((N, 2))
os.makedirs(f'{WS}/audio', exist_ok=True)


def tt(d):
    return np.arange(int(d * SR)) / SR


def add(t0, x, g=1.0, pan=0.0):
    i = int(t0 * SR)
    if x.ndim == 1:
        l, r = np.sqrt(0.5 * (1 - pan)) * 1.414, np.sqrt(0.5 * (1 + pan)) * 1.414
        x = np.stack([x * l, x * r], 1)
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), N - i)
    if n > 0:
        sfx[i:i + n] += x[:n] * g


def env(points):
    ts, vs = zip(*points)
    return np.interp(np.arange(N) / SR, ts, vs)


def crowd_noise(n, seed, lo=250, hi=3200):
    r = np.random.default_rng(seed)
    x = bp(r.normal(0, 1, n), lo, hi)
    m = lp(r.normal(0, 1, n), 3)                     # slow swell
    return x * (0.75 + 0.5 * m / (np.abs(m).max() + 1e-9))


def whistle(dur=0.35, vel=0.35):
    t = tt(dur)
    f = 3150 + 120 * np.sin(2 * np.pi * 32 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.15 * bp(rng.normal(0, 1, len(t)), 2500, 6000)
    e = np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.04)
    return x * e * vel


def ooh(dur=1.4, vel=0.5):
    """crowd groan: noise through a falling vowel formant"""
    t = tt(dur)
    out = np.zeros(len(t))
    n = rng.normal(0, 1, len(t))
    seg = 1024
    for i in range(0, len(t), seg):
        u = i / len(t)
        f1 = 650 - 280 * u
        out[i:i + seg] = bp(n[max(0, i - 2048):i + seg], f1 * 0.7, f1 * 1.6)[-len(n[i:i + seg]):]
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 0.8
    return out * e * vel


def horn(dur=0.9, vel=0.3):
    t = tt(dur)
    x = sum(np.sign(np.sin(2 * np.pi * 233 * k * t)) / k for k in (1, 2, 3))
    return lp(x, 2200) * np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.1) * vel


# ------------------------------------------------------------------ crowd bed
bed = np.stack([crowd_noise(N, 1), crowd_noise(N, 2)], 1)
lvl = env([(0, 0.0), (0.5, 0.5), (R.T_SMITH + 2, 0.5), (R.T_VAR - 0.2, 0.45), (R.T_VAR, 0.22), (R.T_GOAL - 0.05, 0.22),
           (R.T_GOAL + 0.05, 1.0), (R.T_GOAL + 1.6, 0.75), (R.T_REPLAY + 0.5, 0.5), (R.T_FT, 0.55), (R.T_FT + 0.5, 0.9),
           (R.T_END - 0.2, 0.6), (R.T_END + 0.4, 0.12), (DUR, 0.0)])
add(0, bed * lvl[:, None] * 0.11)
# chant: stamp-stamp-clap during the intro and the search
for k in range(10):
    tb = 0.6 + k * 0.62
    if tb > R.T_SMITH - 0.2:
        break
    add(tb, kick(0.35), pan=-0.1)
    add(tb + 0.15, kick(0.3), pan=0.1)
    add(tb + 0.31, snap(0.32) + snap(0.22) * 0.7, pan=0.0)
# whistles
add(R.T_SEARCH - 0.1, whistle(0.45, 0.25))
add(R.T_SMITH + 5.25, whistle(0.25, 0.25))                 # yellow card
for k, d in enumerate((0.3, 0.3, 0.9)):                   # full time
    add(R.T_FT + 0.05 + k * 0.42, whistle(d, 0.28))
# Smith's mistakes: groans and red-mark pops
for tm in (1.9, 2.7, 3.7, 4.4):
    add(R.T_SMITH + tm, pop(0.22, 500), pan=0.3)
add(R.T_SMITH + 2.0, ooh(1.6, 0.5))
add(R.T_SMITH + 3.8, ooh(1.8, 0.6))
add(R.T_SMITH + 5.3, whoosh(0.3, 600, 4000, 0.2))
# VAR: glitch, drone, ticks, decision hit
add(R.T_VAR - 0.2, bp(rng.normal(0, 1, int(0.35 * SR)), 500, 4000) * 0.25)
t = tt(R.T_GOAL - R.T_VAR)
drone = (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.5 * t)) * np.minimum(1, t / 0.8) * np.minimum(1, (t[-1] - t) / 0.3) * 0.12
add(R.T_VAR, drone)
for k in range(12):
    add(R.T_VAR + 0.9 + k * 0.22, tick(0.22))
add(R.T_VAR + 3.6, boom(0.45))
add(R.T_VAR + 3.6, pop(0.3, 1200))
add(R.T_GOAL - 0.7, riser(0.7, 0.35))
# GOAL
add(R.T_GOAL, boom(0.8))
add(R.T_GOAL, kick(0.6))
roar = np.stack([crowd_noise(int(3.5 * SR), 7, 300, 5000), crowd_noise(int(3.5 * SR), 8, 300, 5000)], 1)
re = np.minimum(1, tt(3.5) / 0.12) * np.exp(-tt(3.5) / 2.2)
add(R.T_GOAL, roar * re[:, None] * 0.55)
add(R.T_GOAL + 0.3, horn(0.9, 0.22))
# replay, booking
add(R.T_REPLAY - 0.25, whoosh(0.5, 5000, 400, 0.4, rev=True))
add(R.T_REPLAY + 1.0, pop(0.35, 900))
add(R.T_REPLAY + 1.35, chime(84, 0.22))
add(R.T_REPLAY + 1.45, chime(91, 0.16))
# logo stinger whooshes
for ts in R.STINGERS:
    add(ts - 0.28, whoosh(0.5, 300, 6000, 0.42))
    add(ts - 0.02, kick(0.25))
# end card
add(R.T_END + 0.0, boom(0.6))
add(R.T_END + 3.2, pop(0.4, 950))
add(R.T_END + 3.25, chime(86, 0.18))
sfx = reverb(sfx, wet=0.22, length=1.8, key='stadium')

# ------------------------------------------------------------------ commentary
import soundfile as sf
voice = np.zeros(N)
from math import gcd
for n_, at, _ in R.VO:
    v, sr = sf.read(f'{WS}/vo/{n_}.wav')
    g_ = gcd(SR, sr)
    v = signal.resample_poly(v, SR // g_, sr // g_)
    loud = np.abs(v) > 0.01
    v *= 10 ** (-15 / 20) / np.sqrt((v[loud] ** 2).mean())
    fl = int(0.02 * SR)
    v[:fl] *= np.linspace(0, 1, fl)
    v[-fl:] *= np.linspace(1, 0, fl)
    i = int(at * SR)
    m = min(len(v), N - i)
    voice[i:i + m] += v[:m]
voice = bp(voice, 120, 7500)                           # broadcast mic
e = np.convolve(np.abs(voice), np.ones(480) / 480, 'same')
voice *= np.where(e > 0.1, (0.1 / np.maximum(e, 1e-9)) ** 0.45, 1.0)
voice = reverb(voice, wet=0.06, length=0.6, key='booth')
venv = np.convolve(np.abs(voice.mean(1)), np.ones(int(0.3 * SR)) / (0.3 * SR), 'same')
duck = 1 - 0.45 * np.clip(venv / 0.025, 0, 1)

out = sfx * duck[:, None] * 0.9 + voice * 1.05
out = np.tanh(out * 1.1) / np.tanh(1.1)
out /= max(1.0, np.abs(out).max() / 0.95)
wavfile.write(f'{WS}/audio/mix.wav', SR, (out * 32767).astype(np.int16))
print('mix written', DUR)
