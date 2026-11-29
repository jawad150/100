"""Soundtrack for OF "Swipe the myths": ElevenLabs Kerry on top, "Inspired" (Kevin MacLeod, CC BY 4.0) low and ducked,
card / swipe / stamp / fact / heart / confetti / sheet sounds. Master -14 LUFS at encode."""
import os, sys, subprocess, math, importlib.util
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_sqe'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
import audio_of as AO
from audio_of import lp, hp, bp, reverb, SR, chime
from sfx_palette import pop, whoosh, tick
_s = importlib.util.spec_from_file_location('myths', os.path.join(HERE, 'reel_myths.py'))
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)

DUR = M.DUR
N = int(SR * DUR)
AO.DUR, AO.N = DUR, N
sfx = np.zeros((N, 2))
rng = np.random.default_rng(4)


def add(t0, x, g=1.0, pan=0.0):
    if 0 <= t0 < DUR:
        AO.add(sfx, t0, x, g, pan)


def thud(f=70, dur=0.22, vel=0.5):
    t = np.arange(int(SR * dur)) / SR
    x = np.sin(2 * np.pi * f * t * (1 - 0.3 * t / dur)) * np.exp(-t * 20)
    n = rng.normal(0, 1, len(t)) * np.exp(-t * 90) * 0.5
    y = x + bp(n, 300, 3000)
    return np.stack([y, y], 1) * vel


def swish(dur=0.35, vel=0.25):
    t = np.arange(int(SR * dur)) / SR
    n = rng.normal(0, 1, len(t))
    env = np.sin(np.pi * t / dur) ** 2
    y = bp(n, 1500, 7000) * env * vel
    return np.stack([y, y * 0.9], 1)


add(0.1, whoosh(0.7, 200, 2000, 0.14))
add(0.45, swish(0.45, 0.3), pan=0.1)                                  # cards rise in
for i, cd in enumerate(M.CARDS):
    ts, kind = cd[2], cd[3]
    side = -0.5 if kind == 'myth' else 0.5
    if i > 0:
        add(M.CARDS[i - 1][2] + 0.4, swish(0.3, 0.18))                   # next card rises
    add(ts - 0.4, swish(0.25, 0.12), pan=side * 0.4)                    # the drag starts
    add(ts - 0.1, thud(75 if kind == 'myth' else 110, 0.2, 0.5))         # the stamp
    add(ts, whoosh(0.5, 500, 4500, 0.16), pan=side)                     # the swipe
    add(ts + 0.02, pop(0.12, 700 if kind == 'myth' else 1100))          # button
    if kind == 'fact':
        add(ts + 0.05, chime(84, 0.05, 1.8))
        for k in range(3):
            add(ts + 0.5 + 0.15 * k, pop(0.14, 950 + 120 * k))          # tags
add(M.T_MATCH, swish(0.5, 0.3), pan=-0.4)
add(M.T_MATCH + 0.05, swish(0.5, 0.3), pan=0.4)
add(M.T_MATCH + 0.55, pop(0.3, 600))                                    # heart
add(M.T_MATCH + 0.6, chime(88, 0.04, 2.0))
for k in range(8):
    add(M.T_MATCH + 0.65 + k * 0.07, tick(0.06), 0.8, 0.6 * math.sin(k * 1.7))   # confetti sparkle
add(M.T_SHEET, whoosh(0.7, 200, 2500, 0.2, rev=True))
add(M.T_SHEET + 1.6, pop(0.2, 800))                                     # the touch on the button
sfx = reverb(sfx, wet=0.12, length=0.9, key='room')

mu = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '4', '-i', os.path.join(ROOT, 'workspace_sol', 'music', 'Inspired.mp3'), '-t', str(DUR + 1),
                     '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
mu = np.frombuffer(mu, np.float32).reshape(-1, 2).astype(np.float64)[:N]
mu = np.pad(mu, ((0, N - len(mu)), (0, 0)))
mu = mu / max(1e-6, np.abs(mu).max())
tt = np.arange(N) / SR
mus = mu * (np.clip(tt / 1.0, 0, 1) * np.clip((DUR - tt) / 2.2, 0, 1))[:, None] * 0.17

x, sr = sf.read(f'{M.S}/tts/vo_tight.wav')
if x.ndim > 1:
    x = x.mean(1)
if sr != SR:
    x = signal.resample_poly(x, SR, sr)
x = hp(x, 75, 2)
x = x / max(1e-6, np.abs(x).max()) * 0.9
v = np.zeros(N)
i0 = int(M.LEAD * SR)
v[i0:i0 + len(x)] = x[:N - i0]
vo = reverb(np.stack([v, v], 1), wet=0.04, length=0.5, key='vo')
e = np.abs(vo).max(1)
rel = int(0.25 * SR)
sm = signal.lfilter([1 / rel], [1, -(1 - 1 / rel)], e)
duck = np.clip(sm / (sm.max() + 1e-9) * 4, 0, 1)
mix = sfx * (1 - 0.3 * duck)[:, None] + mus * (1 - 0.55 * duck)[:, None] + vo * 1.4
mix = np.tanh(mix * 1.05) / 1.05
fade = np.ones(N)
nf = int(0.8 * SR)
fade[-nf:] = np.cos(np.linspace(0, np.pi / 2, nf)) ** 2
mix *= fade[:, None]
mix /= max(1e-6, np.abs(mix).max()) / 0.89
os.makedirs(f'{M.S}/audio', exist_ok=True)
wavfile.write(f'{M.S}/audio/mix.wav', SR, (mix * 32767).astype(np.int16))
print('wrote mix', DUR)
