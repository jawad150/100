"""Soundtrack for Organic Fostering "The Fostering Receipt": ElevenLabs "Liam" voice placed phrase by phrase, an original
ElevenLabs Music bed (acoustic, claps, glockenspiel) ducked under it, and printer sound design: a feed whirr and
dot-matrix chatter for every printed row, the stamp, the tear, leaf-confetti chimes, PRICELESS ticket swishes and stamps,
and an end chime. -> workspace_receipt/audio/mix.wav"""
import os, sys, subprocess, importlib.util
import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_sqe'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
import audio_of as AO
from audio_of import hp, bp, lp, reverb, SR, chime
from sfx_palette import pop, whoosh
_s = importlib.util.spec_from_file_location('rr', os.path.join(HERE, 'reel_receipt.py'))
R = importlib.util.module_from_spec(_s)
_s.loader.exec_module(R)
DUR = R.DUR
N = int(SR * DUR)
AO.DUR, AO.N = DUR, N
sfx = np.zeros((N, 2))
rng = np.random.default_rng(31)
tt = np.arange(N) / SR


def add(t0, x, g=1.0, pan=0.0):
    if 0 <= t0 < DUR:
        AO.add(sfx, t0, x, g, pan)


def st(y):
    return np.stack([y, y], 1)


def printing(dur=0.3, vel=0.16):
    t = np.arange(int(SR * dur)) / SR
    clicks = np.zeros(len(t))
    for k in range(int(dur * 90)):
        i = int(rng.uniform(0, len(t) - 200))
        clicks[i:i + 120] += np.exp(-np.arange(120) / 18.0) * rng.uniform(0.5, 1)
    y = bp(clicks * rng.choice([-1, 1], len(t)), 1800, 6000)
    motor = np.sin(2 * np.pi * 118 * t) * 0.25 + bp(rng.normal(0, 1, len(t)), 300, 900) * 0.3
    env = np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.05)
    return st((y + motor) * env) * vel


def thud(f=70, dur=0.35, vel=0.5):
    t = np.arange(int(SR * dur)) / SR
    y = np.sin(2 * np.pi * f * t * (1 - 0.3 * t / dur)) * np.exp(-t * 16) + bp(rng.normal(0, 1, len(t)), 200, 2000) * np.exp(-t * 50) * 0.5
    return st(y) * vel


def rip(dur=0.45, vel=0.3):
    t = np.arange(int(SR * dur)) / SR
    n = rng.normal(0, 1, len(t)) * (1 + 2 * (rng.random(len(t)) < 0.01))
    y = hp(n, 1500) * np.exp(-t * 5) * np.minimum(1, t / 0.01)
    return np.stack([y, np.roll(y, 41)], 1) * vel


for t0, s_, g in R.ROWS:
    add(t0, printing(0.3, 0.16), pan=0.05)
add(0.05, whoosh(0.5, 300, 1500, 0.08))
add(0.62, thud(60, 0.3, 0.35))                                    # printer lands
add(R.T_YEAR + 0.12, thud(68, 0.4, 0.55))                         # stamp
add(R.T_TEAR, rip(0.5, 0.32))
add(R.T_TEAR + 0.08, whoosh(0.6, 400, 4000, 0.16))
for i in range(5):
    add(R.T_TEAR + 0.15 + i * 0.09, chime(84 + i * 3, 0.03, 1.2), pan=(i - 2) * 0.3)
for t0 in (R.T_PHOTO, 23.30, 26.10):
    add(t0 + 0.2, whoosh(0.4, 500, 3000, 0.1))
    add(t0 + 0.9, thud(85, 0.25, 0.35))
add(R.T_END + 0.3, chime(81, 0.05, 2.4))
add(R.T_START - 0.25, pop(0.16, 900))
sfx = reverb(sfx, wet=0.12, length=0.8, key='room')

mu = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R.S}/music/bed.mp3', '-t', str(DUR + 1), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                    capture_output=True, check=True).stdout
mu = np.frombuffer(mu, np.float32).reshape(-1, 2).astype(np.float64)
mu = mu[:N] if len(mu) >= N else np.pad(mu, ((0, N - len(mu)), (0, 0)))
mu = mu / max(1e-6, np.abs(mu).max())
lvl = np.interp(tt, [0, 0.6, R.T_TEAR, R.T_TEAR + 0.3, R.T_END - 0.5, R.T_END, DUR - 1.2, DUR], [0, 0.24, 0.24, 0.32, 0.30, 0.26, 0.26, 0])
mus = mu * lvl[:, None]

x = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R.S}/tts/take.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                   capture_output=True, check=True).stdout
x = np.frombuffer(x, np.float32).astype(np.float64)
x = hp(x, 70, 2)
x = x / max(1e-6, np.abs(x).max()) * 0.9
v = np.zeros(N)
for a, b, tgt in R.PHRASES:
    s0, s1 = int(a * SR), min(len(x), int(b * SR))
    piece = x[s0:s1].copy()
    f = int(0.025 * SR)
    piece[:f] *= np.linspace(0, 1, f)
    piece[-f:] *= np.linspace(1, 0, f)
    i0 = int(tgt * SR)
    v[i0:i0 + len(piece)] += piece[:max(0, N - i0)]
vo = reverb(st(v), wet=0.04, length=0.4, key='vo')
e = np.abs(vo).max(1)
rel = int(0.25 * SR)
sm = signal.lfilter([1 / rel], [1, -(1 - 1 / rel)], e)
duck = np.clip(sm / (sm.max() + 1e-9) * 4, 0, 1)
mix = sfx * (1 - 0.2 * duck)[:, None] + mus * (1 - 0.55 * duck)[:, None] + vo * 1.3
mix = np.tanh(mix * 1.05) / 1.05
fade = np.ones(N)
nf = int(0.7 * SR)
fade[-nf:] = np.cos(np.linspace(0, np.pi / 2, nf)) ** 2
mix *= fade[:, None]
mix /= max(1e-6, np.abs(mix).max()) / 0.89
os.makedirs(f'{R.S}/audio', exist_ok=True)
wavfile.write(f'{R.S}/audio/mix.wav', SR, (mix * 32767).astype(np.int16))
print('mix written', DUR)
