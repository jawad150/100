"""Soundtrack for Organic Fostering "The Shopping List", timed to reel_list.py.
A light, happy folk bed (plucked Karplus-Strong ukulele strums, a soft bass, glockenspiel, shaker and gentle claps) in
G major, different from the piano of the earlier reels. Pen scribbles on each line, a paper tear for each new page,
magnet clicks as things go up on the fridge, clacks as the letters spell HOME, pops for the chips, a warm end chord,
under the narrator with ducking. -> workspace_oflist/audio/mix.wav"""
import os, sys, importlib.util
import numpy as np
from scipy import signal
from scipy.io import wavfile
import soundfile as sf
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
from audio_of import hp, bp, lp, reverb, SR, chime, whoosh, pop, tick, kick, snap, shaker, pad
_s = importlib.util.spec_from_file_location('rl_', os.path.join(HERE, 'reel_list.py'))
R = importlib.util.module_from_spec(_s)
sys.argv = [sys.argv[0]]
_s.loader.exec_module(R)
WS, DUR = R.WS, R.DUR
N = int(SR * DUR)
rng = np.random.default_rng(57)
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


def ks(m, dur=0.9, vel=0.3, bright=0.5):
    """Karplus-Strong plucked string"""
    f = 440 * 2 ** ((m - 69) / 12)
    p = max(2, int(SR / f))
    n = int(dur * SR)
    buf = rng.uniform(-1, 1, p) * vel
    buf = lp(buf, 2000 + 5000 * bright) if p > 16 else buf
    out = np.zeros(n)
    b = buf.copy()
    k = 0.996
    for i in range(0, n, p):
        seg = b[:min(p, n - i)]
        out[i:i + len(seg)] = seg
        b = k * 0.5 * (b + np.roll(b, -1))
    return out * np.minimum(1, (dur - np.arange(n) / SR) / 0.05)


def strum(ch, vel=0.22, down=True, dur=0.9):
    notes = ch if down else ch[::-1]
    out = np.zeros(int((dur + 0.1) * SR))
    for k, m in enumerate(notes):
        x = ks(m, dur, vel * (1 - 0.08 * k))
        i = int(k * 0.012 * SR)
        out[i:i + len(x)] += x[:len(out) - i]
    return out


def glock(m, vel=0.12):
    t = tt(1.4)
    f = 440 * 2 ** ((m - 69) / 12)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.5) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9)
    return x * np.minimum(1, t / 0.002) * vel


def bassp(m, dur, vel=0.3):
    t = tt(dur)
    f = 440 * 2 ** ((m - 69) / 12)
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    return lp(x * np.exp(-t * 2.5) * np.minimum(1, t / 0.008), 600) * vel


def scribble(dur, vel=0.06):
    t = tt(dur)
    x = bp(rng.normal(0, 1, len(t)), 1800, 7000)
    am = 0.4 + 0.6 * np.abs(np.sin(2 * np.pi * (7 + 3 * np.sin(t * 5)) * t)) ** 3
    return x * am * np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.05) * vel


def tear(vel=0.22):
    t = tt(0.55)
    x = bp(rng.normal(0, 1, len(t)), 900, 9000)
    crackle = (rng.random(len(t)) < 0.02) * rng.uniform(0.5, 1, len(t))
    crackle = np.convolve(crackle, np.exp(-np.arange(60) / 8), 'same')
    env = np.sin(np.pi * t / 0.55) ** 0.6
    return (x * 0.6 + bp(crackle * rng.normal(0, 1, len(t)), 1200, 8000)) * env * vel


def clack(vel=0.25):
    t = tt(0.12)
    x = np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 90) + bp(rng.normal(0, 1, len(t)), 1500, 6000) * np.exp(-t * 60) * 0.6
    return x * vel


# ------------------------------------------------------------------ music: G D Em C folk strum, 100 bpm
BPM = 100
BEAT = 60 / BPM
G, D, EM, C = [55, 59, 62, 67], [57, 62, 66, 69], [52, 59, 64, 67], [55, 60, 64, 67]
PROG = [G, D, EM, C]
END_M = R.END_T
t, bar = 0.25, 0
while t < END_M - 0.05:
    ch = PROG[bar % 4]
    full = bar >= 1
    for b, (dn, v) in enumerate(((True, 0.24), (True, 0.12), (False, 0.14), (True, 0.20), (False, 0.12), (True, 0.14), (False, 0.12), (True, 0.10))):
        tb = t + b * BEAT / 2
        if tb >= END_M:
            break
        if full or b in (0, 3):
            add(music, tb, strum([m + 12 for m in ch], v * (0.8 if not full else 1.0), dn, 0.7), 1.0, -0.25 if dn else 0.25)
    if full:
        add(music, t, bassp(ch[0] - 12, BEAT * 1.8, 0.28))
        add(music, t + 2 * BEAT, bassp(ch[0] - 12 + (7 if bar % 2 else 0), BEAT * 1.8, 0.24))
        for b in range(4):
            add(music, t + b * BEAT + BEAT / 2, shaker(0.09), 0.8, 0.4)
            if b in (1, 3) and bar >= 2:
                add(music, t + b * BEAT, snap(0.10), 0.7, -0.15)
    if bar >= 2 and bar % 2 == 0:
        mel = [74, 71, 74, 76] if bar % 4 == 0 else [72, 71, 69, 67]
        for k, m in enumerate(mel):
            add(music, t + k * BEAT, glock(m + 12, 0.07), 1.0, 0.3)
    t += 4 * BEAT
    bar += 1
add(music, 0.2, pad([55, 62, 67], 4.0, 0.06, 1800))

# ------------------------------------------------------------------ effects
for i, e in enumerate(R.ERAS):                                    # pen on paper for every line
    for j, (ta, tb) in enumerate(R.write_times(i)):
        add(sfx, ta, scribble(tb - ta, 0.06 if e['spans'][j][4] == 'ink' else 0.045), 1.0, -0.05)
for k in range(1, 4):                                             # a page torn off
    add(sfx, R.ERA_T[k] + 0.02, tear(0.24), 1.0, 0.2)
    add(sfx, R.ERA_T[k] + 0.1, whoosh(0.5, 2500, 600, 0.10), 1.0, 0.4)
seen = {}
for spr, x, y, ang, era, mag in R.ITEMS:                         # things going up on the fridge
    n_ = seen.get(era, 0)
    seen[era] = n_ + 1
    if era == 0:
        continue
    ts = R.ERA_T[era] + R.TEAR * 0.6 + 0.22 * n_
    add(sfx, ts + 0.05, clack(0.22), 1.0, (x - 540) / 600)
    add(sfx, ts + 0.06, tick(0.08), 1.0, (x - 540) / 600)
for j in range(4):                                               # the letters spell HOME
    ts = R.on('5', 1) + 1.0 + j * 0.28
    add(sfx, ts + 0.5, clack(0.28), 1.0, -0.5 + j * 0.33)
    add(sfx, ts + 0.52, glock([79, 83, 86, 91][j], 0.07), 1.0, -0.5 + j * 0.33)
add(sfx, R.CARD_T, whoosh(0.7, 300, 2500, 0.22))
for ph in (1, 2):
    add(sfx, R.on('6', ph) - 0.15, pop(0.2, 900 + 120 * ph))
add(sfx, R.END_T, whoosh(0.6, 2500, 400, 0.22, rev=True))
for j in range(4):
    add(sfx, R.END_T + 1.75 + j * 0.12, clack(0.2), 1.0, -0.4 + j * 0.27)
# end: a warm strummed G and a glock sparkle
add(music, R.END_T + 0.05, strum([55, 59, 62, 67, 71], 0.26, True, 2.6))
add(music, R.END_T + 0.05, bassp(43, 2.5, 0.32))
add(music, R.END_T, pad([55, 59, 62, 67, 74], DUR - R.END_T, 0.10, 2200))
for k, m in enumerate([86, 91, 95, 98]):
    add(music, R.END_T + 0.4 + k * 0.1, glock(m, 0.06), 1.0, -0.3 + 0.2 * k)

music = reverb(music, wet=0.16, length=1.4, key='room')
sfx = reverb(sfx, wet=0.08, length=0.8, key='kitchen')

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
voice = reverb(voice, wet=0.05, length=0.5, key='booth')
venv = np.convolve(np.abs(voice.mean(1)), np.ones(int(0.3 * SR)) / (0.3 * SR), 'same')
duck = 1 - 0.5 * np.clip(venv / 0.025, 0, 1)

out = (music * 0.85 + sfx) * duck[:, None] + voice * 1.05
out = np.tanh(out * 1.1) / np.tanh(1.1)
out /= max(1.0, np.abs(out).max() / 0.95)
wavfile.write(f'{WS}/audio/mix.wav', SR, (out * 32767).astype(np.int16))
print('mix written', DUR, 'peak', round(float(np.abs(out).max()), 3))
