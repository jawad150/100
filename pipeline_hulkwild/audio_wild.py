"""Soundtrack for Hulk Marketing "Wild Business: A Nature Documentary", timed to reel_wild.py.
Wildlife-documentary orchestra (string pad with slow swells, harp arpeggios from Karplus-Strong plucks, a breathy
flute melody with vibrato, timpani rolls) in D major, dawn birdsong over the high street, a soft night drone for the
sofa, crickets for "2 likes", whooshes and soft thuds on every 3D transition, pings for the notifications, then an
upbeat groove for the Hulk fix and a bright orchestral end hit, under the narrator with ducking.
-> workspace_hulkwild/audio/mix.wav"""
import os, sys, importlib.util
import numpy as np
from scipy import signal
from scipy.io import wavfile
import soundfile as sf
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
from audio_of import hp, bp, lp, reverb, SR, chime, whoosh, pop, tick, kick, snap, shaker, bird, boom, riser
_s = importlib.util.spec_from_file_location('rw_', os.path.join(HERE, 'reel_wild.py'))
R = importlib.util.module_from_spec(_s)
sys.argv = [sys.argv[0]]
_s.loader.exec_module(R)
WS, DUR = R.WS, R.DUR
N = int(SR * DUR)
rng = np.random.default_rng(71)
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


def strings(ms, dur, vel=0.1, bright=1400, swell=True):
    t = tt(dur)
    x = np.zeros(len(t))
    for m in ms:
        for det in (-0.12, 0, 0.12):
            f = mf(m) * (1 + det / 100) * (1 + 0.003 * np.sin(2 * np.pi * 5.2 * t + det))
            x += signal.sawtooth(2 * np.pi * np.cumsum(np.full(len(t), f)) / SR)
    x = lp(x / (3 * len(ms)), bright)
    env = np.minimum(1, t / 1.2) * np.minimum(1, (dur - t) / 1.0)
    if swell:
        env *= 0.75 + 0.25 * np.sin(np.pi * t / dur)
    return x * env * vel


def harp(m, vel=0.18, dur=1.6):
    f = mf(m)
    p = max(2, int(SR / f))
    n = int(dur * SR)
    b = rng.uniform(-1, 1, p) * vel
    out = np.zeros(n)
    for i in range(0, n, p):
        seg = b[:min(p, n - i)]
        out[i:i + len(seg)] = seg
        b = 0.997 * 0.5 * (b + np.roll(b, -1))
    return lp(out, 6000)


def flute(m, dur, vel=0.08):
    t = tt(dur)
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.clip(t / 0.4, 0, 1)
    ph = np.cumsum(mf(m) * vib) / SR
    x = np.sin(2 * np.pi * ph) + 0.18 * np.sin(4 * np.pi * ph)
    x += bp(rng.normal(0, 1, len(t)), mf(m) * 0.9, mf(m) * 3) * 0.08
    env = np.minimum(1, t / 0.12) * np.minimum(1, (dur - t) / 0.25)
    return x * env * vel


def timp(m=38, vel=0.3, roll=0.0):
    t = tt(1.6)
    x = np.sin(2 * np.pi * mf(m) * t) * np.exp(-t * 3) + lp(rng.normal(0, 1, len(t)), 300) * np.exp(-t * 18) * 0.4
    if roll:
        r = tt(roll)
        am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 9 * r))
        y = np.sin(2 * np.pi * mf(m) * r) * am * np.minimum(1, r / roll) + lp(rng.normal(0, 1, len(r)), 260) * 0.3 * am
        x = np.concatenate([y * 0.6, x])
    return x * vel


def cricket(dur=2.0, vel=0.06):
    t = tt(dur)
    car = np.sin(2 * np.pi * 4300 * t)
    pulses = (np.sin(2 * np.pi * 30 * t) > 0.3) * ((t % 0.6) < 0.22)
    return car * pulses * vel


def ping(vel=0.16):
    return chime(91, vel, 0.7) + chime(98, vel * 0.6, 0.7)


# ------------------------------------------------------------------ the documentary orchestra (D major)
D, A, Bm, G, Em = [50, 57, 62, 66], [45, 57, 61, 64], [47, 54, 59, 62], [43, 55, 59, 62], [40, 52, 59, 64]
PROG = [D, A, Bm, G, D, A, G, A]
T_FIX = R.CUTS[6] - 0.3
bar = 2.4
t, i = 0.2, 0
while t < T_FIX - 0.1:
    ch = PROG[i % len(PROG)]
    L = min(bar + 0.6, T_FIX - t + 0.4)
    night = R.CUTS[3] - 0.3 <= t < R.CUTS[5]
    add(music, t, strings(ch if not night else [m - 2 for m in ch], L, 0.09 if not night else 0.07, 1200 if not night else 700))
    if not night:
        for k, off in enumerate([0, 7, 12, 16, 19, 16, 12, 7]):
            add(music, t + k * bar / 8, harp(ch[0] + 12 + off, 0.12), 1.0, -0.4 + 0.1 * k)
    t += bar
    i += 1
mel = [(74, 1.2), (76, 0.6), (78, 1.2), (81, 1.8), (78, 0.6), (76, 0.6), (74, 2.4)]        # the flute theme over dawn
t = 1.0
for m, d in mel:
    add(music, t, flute(m, d * 1.05, 0.07), 1.0, 0.2)
    t += d
t = R.CUTS[2] + 0.2
for m, d in [(81, 0.6), (79, 0.6), (78, 1.4)]:
    add(music, t, flute(m, d * 1.05, 0.06), 1.0, 0.2)
    t += d
add(music, 0.1, timp(38, 0.22, 1.4))
add(music, R.CUTS[1] - 0.3, timp(38, 0.25))
# the night: a low drone and a lonely flute
tn0, tn1 = R.CUTS[3] - 0.2, R.CUTS[5]
add(music, tn0, strings([38, 45], tn1 - tn0 + 0.4, 0.07, 500, False))
add(music, tn0 + 1.5, flute(69, 1.6, 0.05), 1.0, -0.2)
add(music, tn0 + 3.4, flute(67, 2.0, 0.05), 1.0, -0.2)
# the rival: a hopeful lift
add(music, R.CUTS[5], strings([55, 62, 67, 71], R.CUTS[6] - R.CUTS[5] + 0.4, 0.09, 1600))

# ------------------------------------------------------------------ the Hulk fix: an upbeat groove
BPM = 112
B = 60 / BPM
add(sfx, T_FIX - 0.6, riser(0.6, 0.3))
add(sfx, T_FIX, boom(0.45))
t, i = T_FIX, 0
GROOVE = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 55, 59, 62], [45, 57, 61, 64]]
while t < R.END_T - 0.05:
    ch = GROOVE[i % 4]
    for b in range(4):
        tb = t + b * B
        if tb >= R.END_T:
            break
        add(music, tb, kick(0.32), 0.85)
        add(music, tb + B / 2, shaker(0.1), 0.8, 0.3)
        if b in (1, 3):
            add(music, tb, snap(0.14), 0.7, -0.2)
        for k in range(2):
            add(music, tb + k * B / 2, harp(ch[(b * 2 + k) % 4] + 12, 0.10, 0.6), 1.0, -0.3 + 0.6 * k)
    add(music, t, strings([m + 12 for m in ch], min(4 * B, R.END_T - t) + 0.2, 0.06, 2400))
    t += 4 * B
    i += 1
# end: a bright orchestral hit
add(music, R.END_T, strings([50, 57, 62, 66, 69, 74], DUR - R.END_T, 0.13, 2600))
add(music, R.END_T, timp(38, 0.35, 0.6))
for k, m in enumerate([74, 78, 81, 86]):
    add(music, R.END_T + 0.6 + k * 0.08, harp(m, 0.16, 1.8), 1.0, -0.3 + 0.2 * k)

# ------------------------------------------------------------------ effects
for _ in range(10):                                            # dawn birds
    add(sfx, rng.uniform(0.4, R.CUTS[1] - 0.5), bird(rng.uniform(0.04, 0.08)), 1.0, rng.uniform(-0.8, 0.8))
for _ in range(4):
    add(sfx, rng.uniform(R.CUTS[2], R.CUTS[3] - 0.5), bird(rng.uniform(0.03, 0.05)), 1.0, rng.uniform(-0.8, 0.8))
for k in range(1, 8):                                           # every 3D transition
    c = R.CUTS[k]
    kind = R.KINDS[k - 1]
    add(sfx, c - R.TR / 2, whoosh(R.TR, 2800 if kind != 'zoom' else 400, 400 if kind != 'zoom' else 5000, 0.26), 1.0, 0.3 if k % 2 else -0.3)
    if kind in ('cube_l', 'cube_r', 'cube_d', 'door'):
        add(sfx, c + R.TR / 2 - 0.08, timp(33, 0.12))
add(sfx, R.CUTS[4] + 0.1, tick(0.12))
add(sfx, R.on('4', 1), cricket(2.6, 0.05), 1.0, -0.4)
add(sfx, R.on('4', 1), pop(0.18, 1100))
for i in range(3):
    add(sfx, R.on('6', 0) + 0.4 + i * 0.9, ping(0.13), 1.0, -0.2 + 0.2 * i)
for i in range(3):
    add(sfx, R.on('6', 1) + 0.2 + i * 0.3, pop(0.2, 900 + 150 * i))
add(sfx, R.END_T - 0.1, whoosh(0.9, 300, 3000, 0.28))

music = reverb(music, wet=0.24, length=2.4, key='hall')
sfx = reverb(sfx, wet=0.1, length=1.0, key='room')

# ------------------------------------------------------------------ narrator
voice = np.zeros(N)
for k in '1234567':
    v, sr = sf.read(f'{WS}/vo/{k}.wav')
    if v.ndim > 1:
        v = v.mean(1)
    g_ = gcd(SR, sr)
    v = signal.resample_poly(v, SR // g_, sr // g_)
    loud = np.abs(v) > 0.01
    v *= 10 ** (-15 / 20) / np.sqrt((v[loud] ** 2).mean())
    i = int(R.VS[k] * SR)
    m = min(len(v), N - i)
    voice[i:i + m] += v[:m]
voice = hp(voice, 90)
e = np.convolve(np.abs(voice), np.ones(480) / 480, 'same')
voice *= np.where(e > 0.1, (0.1 / np.maximum(e, 1e-9)) ** 0.4, 1.0)
voice = reverb(voice, wet=0.06, length=0.6, key='booth')
venv = np.convolve(np.abs(voice.mean(1)), np.ones(int(0.3 * SR)) / (0.3 * SR), 'same')
duck = 1 - 0.5 * np.clip(venv / 0.025, 0, 1)

out = (music * 0.85 + sfx) * duck[:, None] + voice * 1.05
out = np.tanh(out * 1.1) / np.tanh(1.1)
out /= max(1.0, np.abs(out).max() / 0.95)
wavfile.write(f'{WS}/audio/mix.wav', SR, (out * 32767).astype(np.int16))
print('mix written', DUR, 'peak', round(float(np.abs(out).max()), 3))
