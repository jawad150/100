"""Soundtrack for Organic Fostering "Guess before it lands": the narrator ("Ella", ElevenLabs) sped up a touch with the
pitch kept and placed phrase by phrase, three street-style guesses, the board's flap clatter built from every single
flap fall in the animation, a clack for the hook, a bell each time a figure lands, and the ElevenLabs Music bed dropping
in on the first landing. -> workspace_board/audio/mix.wav"""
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
_s = importlib.util.spec_from_file_location('rb', os.path.join(HERE, 'reel_board.py'))
B = importlib.util.module_from_spec(_s)
_s.loader.exec_module(B)
DUR = B.DUR
N = int(SR * DUR)
AO.DUR, AO.N = DUR, N
tt = np.arange(N) / SR
rng = np.random.default_rng(8)


def load(p, filt=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', filt] if filt else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).astype(np.float64)


def st(y, pan=0.0):
    return np.stack([y * (1 - max(0, pan)), y * (1 + min(0, pan))], 1)


def place(buf, t0, x):
    i0 = int(t0 * SR)
    if i0 >= len(buf):
        return
    n = min(len(x), len(buf) - i0)
    buf[i0:i0 + n] += x[:n]


# ---- flap clatter: one tiny click per flap fall
fl = np.zeros(N)
click_len = int(0.012 * SR)
kern = rng.normal(0, 1, click_len) * np.exp(-np.arange(click_len) / (0.0018 * SR))
kern = bp(kern, 1200, 7000)
body = np.sin(2 * np.pi * 420 * np.arange(click_len) / SR) * np.exp(-np.arange(click_len) / (0.004 * SR)) * 0.5
kern = kern / np.abs(kern).max() + body
times = B.flips_between(0, DUR)
idx = (np.array(times) * SR).astype(int)
idx = idx[(idx >= 0) & (idx < N - click_len)]
imp = np.zeros(N)
np.add.at(imp, idx, rng.uniform(0.4, 1.0, len(idx)))
fl = signal.fftconvolve(imp, kern)[:N]
dens = np.convolve(imp, np.ones(int(0.1 * SR)) / (0.1 * SR) * 0.1, 'same')
fl = fl / (1 + 0.012 * np.convolve(imp, np.ones(int(0.05 * SR)), 'same'))     # a dense spin turns into a rattle, not a roar
fl = fl / max(1e-6, np.abs(fl).max())
sfx = np.stack([fl * 0.9, np.roll(fl, 37) * 0.9], 1) * 0.30


def add(t0, x, g=1.0, pan=0.0):
    if 0 <= t0 < DUR:
        AO.add(sfx, t0, x, g, pan)


def thunk(dur=0.25, f=110, vel=0.5):
    t = np.arange(int(SR * dur)) / SR
    y = np.sin(2 * np.pi * f * t) * np.exp(-t * 26) + bp(rng.normal(0, 1, len(t)), 800, 5000) * np.exp(-t * 90) * 0.6
    return np.stack([y, y], 1) * vel


def bell(f=1318, dur=1.2, vel=0.22):
    t = np.arange(int(SR * dur)) / SR
    y = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6)) * np.exp(-t * 3.2)
    return np.stack([y, y], 1) * vel


def riser(dur, vel=0.12):
    t = np.arange(int(SR * dur)) / SR
    y = bp(rng.normal(0, 1, len(t)), 600, 6000) * (t / dur) ** 2
    return np.stack([y, np.roll(y, 23)], 1) * vel


add(B.T_HOOK + 0.95, thunk(0.3, 95, 0.5))                   # the first flap clacks under the spotlight
add(B.T_SPIN - 0.05, thunk(0.35, 70, 0.6))                  # board powers up
add(B.T_SPIN, riser(B.T_A - B.T_SPIN - 0.1, 0.10))
for k, tl in enumerate((B.T_A, B.T_B, B.T_C, B.T_C2, B.T_D, B.T_D2)):
    add(tl, bell(1318 if k % 2 == 0 else 1568, 1.3, 0.20))
    add(tl, thunk(0.2, 120, 0.25))
for tl in (B.T_E1, B.T_E3, B.T_E5):
    add(tl, chime(84, 0.035, 1.0))
add(B.T_END - 0.25, whoosh(0.5, 300, 2500, 0.12))
add(B.T_START - 0.2, pop(0.16, 900))
add(B.T_START + 0.2, chime(81, 0.05, 2.4))
sfx = reverb(sfx, wet=0.10, length=0.7, key='room')

# ---- music drops in on the first landing and runs to the end
mu = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{B.S}/music/bed.mp3', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
mu = np.frombuffer(mu, np.float32).reshape(-1, 2).astype(np.float64)
mu = mu / max(1e-6, np.abs(mu).max())
mus = np.zeros((N, 2))
m0 = B.T_A - 0.35
n = min(len(mu), N - int(m0 * SR))
mus[int(m0 * SR):int(m0 * SR) + n] = mu[:n]
lvl = np.interp(tt, [0, m0, m0 + 0.4, B.T_END, B.T_END + 0.5, DUR - 1.2, DUR], [0, 0, 0.26, 0.24, 0.3, 0.3, 0])
mus *= lvl[:, None]

# ---- narrator, sped up with the pitch kept, placed phrase by phrase
x = load(f'{B.S}/tts/take.mp3', f'atempo={B.TEMPO}')
x = hp(x, 70, 2)
x = x / max(1e-6, np.abs(x).max()) * 0.9
v = np.zeros(N)
for a, b, tgt in B.PHRASES:
    s0, s1 = int(a / B.TEMPO * SR), min(len(x), int(b / B.TEMPO * SR))
    piece = x[s0:s1].copy()
    f = int(0.02 * SR)
    piece[:f] *= np.linspace(0, 1, f)
    piece[-f:] *= np.linspace(1, 0, f)
    place(v, tgt, piece)
vo = reverb(st(v), wet=0.04, length=0.4, key='vo')

# ---- the guesses: a little "street" colour (band-limited, roomier), panned
gs = np.zeros((N, 2))
for i, (tg, pan) in enumerate(zip(B.T_G, (-0.35, 0.35, -0.2))):
    g = load(f'{B.S}/tts/g{i + 1}.mp3')
    g = bp(g, 180, 6500)
    g = g / max(1e-6, np.abs(g).max()) * 0.8
    lead = int(0.20 * SR) if i < 2 else int(0.15 * SR)      # skip the silent lead-in of each clip
    y = np.zeros(N)
    place(y, tg, g[lead:])
    gs += st(y, pan)
gs = reverb(gs, wet=0.16, length=0.6, key='street')

speech = vo + gs
e = np.abs(speech).max(1)
rel = int(0.25 * SR)
sm = signal.lfilter([1 / rel], [1, -(1 - 1 / rel)], e)
duck = np.clip(sm / (sm.max() + 1e-9) * 4, 0, 1)
mix = sfx * (1 - 0.45 * duck)[:, None] + mus * (1 - 0.55 * duck)[:, None] + speech * 1.3
mix = np.tanh(mix * 1.05) / 1.05
fade = np.ones(N)
nf = int(0.7 * SR)
fade[-nf:] = np.cos(np.linspace(0, np.pi / 2, nf)) ** 2
mix *= fade[:, None]
mix /= max(1e-6, np.abs(mix).max()) / 0.89
os.makedirs(f'{B.S}/audio', exist_ok=True)
wavfile.write(f'{B.S}/audio/mix.wav', SR, (mix * 32767).astype(np.int16))
print('mix written', DUR, 'flaps', len(times))
