"""Soundtrack for Organic Fostering "Is your house too quiet?": a film told through sound.
0-10.85 s near silence (clock tick, fridge hum) -> the doorbell -> music enters and the house gets louder shot by shot
(boots, a spoon on a bowl, a sizzle, a pencil, a radio, a pencil line) -> bedtime drops to room tone, a page turn and a
soft chime -> end card. Voice: ElevenLabs "Lucy", placed phrase by phrase (reel_quiet.PHRASES).
Music: "Dreamer" (Kevin MacLeod, incompetech.com, CC BY 4.0), free licensed library. -> workspace_quiet/audio/mix.wav"""
import os, sys, subprocess, math, importlib.util
import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_sqe'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
import audio_of as AO
from audio_of import hp, bp, lp, reverb, SR, chime
from sfx_palette import pop, whoosh, tick
_s = importlib.util.spec_from_file_location('rq', os.path.join(HERE, 'reel_quiet.py'))
R = importlib.util.module_from_spec(_s)
_s.loader.exec_module(R)
DUR = R.DUR
N = int(SR * DUR)
AO.DUR, AO.N = DUR, N
sfx = np.zeros((N, 2))
rng = np.random.default_rng(21)
tt = np.arange(N) / SR


def add(t0, x, g=1.0, pan=0.0):
    if 0 <= t0 < DUR:
        AO.add(sfx, t0, x, g, pan)


def st(y):
    return np.stack([y, y], 1)


def clock_tick(vel=0.5, f=2600):
    t = np.arange(int(SR * 0.05)) / SR
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 160) + bp(rng.normal(0, 1, len(t)), 2000, 6000) * np.exp(-t * 300) * 0.4
    return st(y) * vel


def doorbell(vel=0.5):
    out = np.zeros(int(SR * 2.2))
    for k, (f, t0) in enumerate(((659.3, 0.0), (523.3, 0.55))):
        t = np.arange(int(SR * 1.6)) / SR
        y = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3.01 * f * t)) * np.exp(-t * 2.6)
        i0 = int(t0 * SR)
        out[i0:i0 + len(y)] += y
    return st(out) * vel


def thud(f=80, dur=0.25, vel=0.4):
    t = np.arange(int(SR * dur)) / SR
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 22) + bp(rng.normal(0, 1, len(t)), 150, 1200) * np.exp(-t * 40) * 0.5
    return st(y) * vel


def clink(vel=0.25):
    t = np.arange(int(SR * 0.6)) / SR
    y = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((2900, 9), (4350, 12), (5800, 16)))
    return st(y) * vel / 3


def sizzle(dur=2.0, vel=0.12):
    t = np.arange(int(SR * dur)) / SR
    n = rng.normal(0, 1, len(t))
    crackle = (rng.random(len(t)) < 0.002) * rng.normal(0, 4, len(t))
    y = hp(n * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t)) + crackle, 3000)
    env = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.3)
    return st(y * env) * vel


def scratch(dur=1.0, vel=0.1):
    t = np.arange(int(SR * dur)) / SR
    gate = (np.sin(2 * np.pi * 5 * t) > 0.2).astype(float)
    y = bp(rng.normal(0, 1, len(t)), 2500, 7000) * gate
    return st(y) * vel


def page_turn(vel=0.18):
    t = np.arange(int(SR * 0.5)) / SR
    y = bp(rng.normal(0, 1, len(t)), 800, 6000) * np.sin(np.pi * t / 0.5) ** 2
    return st(y) * vel


# ---------- near silence: clock and fridge hum
for k in range(11):
    add(0.15 + k * 1.0, clock_tick(0.55 * (1 - k / 13)))
hum = st(lp(rng.normal(0, 1, N), 140) * 0.05 + 0.012 * np.sin(2 * np.pi * 50 * tt))
hum *= (np.clip(tt / 0.5, 0, 1) * np.clip((11.0 - tt) / 0.5, 0, 1))[:, None]
sfx += hum
add(4.2, whoosh(0.6, 200, 1200, 0.05))
# ---------- the doorbell
add(10.85, doorbell(0.45))
# ---------- the house fills up
for ct in (13.4, 15.0, 16.5, 18.6, 19.7, 21.0):
    add(ct - 0.08, whoosh(0.3, 400, 3000, 0.09))
add(13.45, thud(70, 0.25, 0.42), pan=-0.2)
add(13.75, thud(85, 0.2, 0.32), pan=0.2)
add(15.05, clink(0.35), pan=0.2)
add(15.6, clink(0.2), pan=-0.1)
add(16.5, sizzle(2.05, 0.1))
add(18.62, scratch(1.05, 0.08))
add(21.1, scratch(0.7, 0.07))
add(22.8, page_turn(0.0))
add(24.2, page_turn(0.16))
add(R.vt('quiet', 2) + 0.4, chime(76, 0.05, 2.6))
add(28.8, chime(84, 0.045, 2.4))
sfx = reverb(sfx, wet=0.14, length=0.9, key='room')

# ---------- music: enters at the doorbell, grows through the montage, falls away at bedtime, returns for the end
mu = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{ROOT}/workspace_sol/music/Dreamer.mp3', '-t', str(DUR + 1), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                    capture_output=True, check=True).stdout
mu = np.frombuffer(mu, np.float32).reshape(-1, 2).astype(np.float64)
mu = mu[:N] if len(mu) >= N else np.pad(mu, ((0, N - len(mu)), (0, 0)))
mu = mu / max(1e-6, np.abs(mu).max())
seg = np.interp(tt, [0, 10.8, 11.6, 13.4, 21.5, 22.8, 23.6, 28.4, 29.4, DUR - 1.5, DUR],
                [0, 0, 0.10, 0.16, 0.30, 0.30, 0.08, 0.08, 0.20, 0.20, 0])
radio = bp(mu[:, 0], 600, 3200)                                    # the kitchen radio during the dancing
rg = np.interp(tt, [0, 19.6, 19.75, 20.9, 21.1, DUR], [0, 0, 0.5, 0.5, 0, 0])
mus = mu * seg[:, None] + st(radio * rg)

# ---------- voice, phrase by phrase
x = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R.S}/tts/take.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                   capture_output=True, check=True).stdout
x = np.frombuffer(x, np.float32).astype(np.float64)
x = hp(x, 70, 2)
x = x / max(1e-6, np.abs(x).max()) * 0.9
v = np.zeros(N)
for a, b, tgt in R.PHRASES:
    s0, s1 = int(a * SR), min(len(x), int(b * SR))
    piece = x[s0:s1].copy()
    f = int(0.03 * SR)
    piece[:f] *= np.linspace(0, 1, f)
    piece[-f:] *= np.linspace(1, 0, f)
    i0 = int(tgt * SR)
    v[i0:i0 + len(piece)] += piece[:N - i0]
vo = reverb(st(v), wet=0.05, length=0.5, key='vo')
e = np.abs(vo).max(1)
rel = int(0.25 * SR)
sm = signal.lfilter([1 / rel], [1, -(1 - 1 / rel)], e)
duck = np.clip(sm / (sm.max() + 1e-9) * 4, 0, 1)
mix = sfx * (1 - 0.2 * duck)[:, None] + mus * (1 - 0.5 * duck)[:, None] + vo * 1.3
mix = np.tanh(mix * 1.05) / 1.05
fade = np.ones(N)
nf = int(0.8 * SR)
fade[-nf:] = np.cos(np.linspace(0, np.pi / 2, nf)) ** 2
mix *= fade[:, None]
mix /= max(1e-6, np.abs(mix).max()) / 0.89
os.makedirs(f'{R.S}/audio', exist_ok=True)
wavfile.write(f'{R.S}/audio/mix.wav', SR, (mix * 32767).astype(np.int16))
print('mix written', DUR)
