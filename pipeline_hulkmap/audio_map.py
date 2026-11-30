"""Soundtrack for Hulk Marketing "Is your business on the map?": ElevenLabs voice (Jamie) on top, the original
ElevenLabs Music bed (112 BPM electronic) ducked under it, and sound design on the picture's beats:
keys, dive whoosh, pin thuds, counter ticks, glass shatter, card swishes, taps, glitch, stamp, star dings, beam riser,
whip, logo hit. -> workspace_hulkmap/audio/mix.wav (loudness set to -14 LUFS at encode)."""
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
from audio_of import hp, bp, lp, reverb, SR, chime
from sfx_palette import pop, whoosh, tick, key_click
_s = importlib.util.spec_from_file_location('rm', os.path.join(HERE, 'reel_map.py'))
R = importlib.util.module_from_spec(_s)
_s.loader.exec_module(R)
WT, DUR = R.WT, R.DUR
N = int(SR * DUR)
AO.DUR, AO.N = DUR, N
sfx = np.zeros((N, 2))
rng = np.random.default_rng(11)


def add(t0, x, g=1.0, pan=0.0):
    if 0 <= t0 < DUR:
        AO.add(sfx, t0, x, g, pan)


def st(y):
    return np.stack([y, y], 1)


def thud(f=60, dur=0.35, vel=0.6):
    t = np.arange(int(SR * dur)) / SR
    x = np.sin(2 * np.pi * f * t * (1 - 0.35 * t / dur)) * np.exp(-t * 14)
    n = bp(rng.normal(0, 1, len(t)), 200, 2500) * np.exp(-t * 60) * 0.6
    return st(x + n) * vel


def glass(dur=1.1, vel=0.35):
    t = np.arange(int(SR * dur)) / SR
    y = hp(rng.normal(0, 1, len(t)), 3000) * np.exp(-t * 9) * 0.6
    for _ in range(26):
        t0 = rng.uniform(0, dur * 0.7)
        f = rng.uniform(2500, 7000)
        i0 = int(t0 * SR)
        tt = t[:len(t) - i0]
        y[i0:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * rng.uniform(18, 40)) * rng.uniform(0.15, 0.4)
    return np.stack([y, np.roll(y, 37)], 1) * vel


def glitch(dur=0.45, vel=0.25):
    t = np.arange(int(SR * dur)) / SR
    sq = np.sign(np.sin(2 * np.pi * 180 * t * (1 + 3 * t))) * 0.5
    gate = (np.floor(t * 40) % 3 != 0).astype(float)
    y = (sq + rng.normal(0, 0.4, len(t))) * gate * np.exp(-t * 3)
    y = np.round(y * 6) / 6
    return st(bp(y, 300, 6000)) * vel


def riser(dur=1.2, vel=0.18):
    t = np.arange(int(SR * dur)) / SR
    n = rng.normal(0, 1, len(t))
    y = np.zeros_like(n)
    for k in range(8):
        a, b = int(k * len(t) / 8), int((k + 1) * len(t) / 8)
        y[a:b] = bp(n[a:b], 400 + 900 * k, 1400 + 1200 * k)
    return st(y * (t / dur) ** 2) * vel


def swish(dur=0.35, vel=0.25):
    t = np.arange(int(SR * dur)) / SR
    y = bp(rng.normal(0, 1, len(t)), 1500, 7500) * np.sin(np.pi * t / dur) ** 2
    return st(y) * vel


# ---------- the cues
for i in range(14):                                                    # typing "barber near me"
    add(WT('typing') + i * (WT('me', end=True) - WT('typing')) / 14, key_click(), 0.5, rng.uniform(-0.2, 0.2))
add(WT('me') + 0.2, whoosh(0.9, 150, 2200, 0.22))                     # dive into the city
add(WT('two') + 0.25, thud(55, 0.4, 0.6), pan=-0.3)                   # pin A
add(WT('shops') + 0.25, thud(65, 0.4, 0.6), pan=0.3)                  # pin B
for k in range(10):
    add(WT('ten') + k * 0.31, tick(0.05), 0.55)                         # counter
add(R.T_NO - 0.05, swish(0.4, 0.3))                                    # card A slides up
add(WT('scrolled'), glass(1.2, 0.4))
add(WT('scrolled'), thud(48, 0.3, 0.35))
add(R.T_REAL, swish(0.45, 0.28), pan=-0.2)
for i in range(4):
    add(R.T_REAL + 0.05 + i * 0.12, swish(0.25, 0.14), pan=(i - 1.5) * 0.2)   # photos fan out
add(WT('open') - 0.05, pop(0.16, 900))
add(WT('tapped'), pop(0.12, 1300))
add(WT('tapped') + 0.12, whoosh(0.5, 300, 5000, 0.2))                  # zoom-through
for k in range(3):
    add(WT('three') + k * 0.55, tick(0.06), 0.7)
add(WT('gone') - 0.25, glitch(0.5, 0.3))
add(R.T_GONE - 0.05, whoosh(0.35, 4000, 200, 0.18, rev=True))          # TV-off
add(R.T_FAST - 0.02, pop(0.1, 1600))
add(WT('two', 2), pop(0.12, 1200))
add(WT('taps'), pop(0.12, 1400))
add(WT('booked') + 0.02, thud(70, 0.45, 0.75))                         # stamp
add(WT('booked') + 0.04, chime(84, 0.05, 1.6))
for i in range(5):
    add(WT('one') - 0.1 + i * 0.16 + 0.2, chime(88 + 2 * i, 0.035, 1.0), pan=(i - 2) * 0.25)
add(R.T_BRINGS - 0.6, riser(0.8, 0.14))
add(R.T_BRINGS, whoosh(0.7, 200, 3000, 0.2))
add(R.T_SAME2, whoosh(0.6, 2500, 300, 0.12, rev=True))
for i in range(6):
    add(WT('only') + i * 0.18, tick(0.05), 0.4)
add(R.T_IS - 0.05, whoosh(0.4, 300, 6000, 0.28))                        # whip pan
add(WT('map') - 0.05, thud(60, 0.4, 0.55))                             # end pin drop
add(WT('book') - 0.05, pop(0.16, 1000))
add(WT('hulk') - 0.1, thud(52, 0.6, 0.8))                              # logo hit
add(WT('hulk') - 0.08, chime(81, 0.05, 2.2))
sfx = reverb(sfx, wet=0.1, length=0.8, key='room')

# ---------- music bed
mu = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R.S}/music/bed.mp3', '-t', str(DUR + 1), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'],
                    capture_output=True, check=True).stdout
mu = np.frombuffer(mu, np.float32).reshape(-1, 2).astype(np.float64)[:N]
mu = np.pad(mu, ((0, N - len(mu)), (0, 0)))
mu = mu / max(1e-6, np.abs(mu).max())
tt = np.arange(N) / SR
mus = mu * (np.clip(tt / 0.6, 0, 1) * np.clip((DUR - tt) / 1.8, 0, 1))[:, None] * 0.32

# ---------- voice
x = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R.S}/tts/take.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                   capture_output=True, check=True).stdout
x = np.frombuffer(x, np.float32).astype(np.float64)
x = hp(x, 70, 2)
x = x / max(1e-6, np.abs(x).max()) * 0.9
v = np.zeros(N)
i0 = int(R.LEAD * SR)
v[i0:i0 + len(x)] = x[:N - i0]
vo = reverb(np.stack([v, v], 1), wet=0.03, length=0.4, key='vo')
e = np.abs(vo).max(1)
rel = int(0.2 * SR)
sm = signal.lfilter([1 / rel], [1, -(1 - 1 / rel)], e)
duck = np.clip(sm / (sm.max() + 1e-9) * 4, 0, 1)
mix = sfx * (1 - 0.25 * duck)[:, None] + mus * (1 - 0.6 * duck)[:, None] + vo * 1.35
mix = np.tanh(mix * 1.05) / 1.05
fade = np.ones(N)
nf = int(0.6 * SR)
fade[-nf:] = np.cos(np.linspace(0, np.pi / 2, nf)) ** 2
mix *= fade[:, None]
mix /= max(1e-6, np.abs(mix).max()) / 0.89
os.makedirs(f'{R.S}/audio', exist_ok=True)
wavfile.write(f'{R.S}/audio/mix.wav', SR, (mix * 32767).astype(np.int16))
print('mix written', DUR)
