"""Soundtrack for Hulk Marketing "The Website Escape Room", timed to reel_escape.py.
A tense minor escape-room pulse (low ostinato, heartbeat kick, strings pad) with a clock tick every second, door
thuds on the loading taps, a fast scroll whoosh and a magnifier chime, door creaks in the corridor and a dull thud on
the brick wall, an alarm buzzer and stamp slam at time's up, then Hulk's lime sweep into a bright major groove, pops for
the fix chips, a tap and "ding" on Book now, and a resolving end chord, under the host voice with ducking.
-> workspace_hulkescape/audio/mix.wav"""
import os, sys, importlib.util
import numpy as np
from scipy import signal
from scipy.io import wavfile
import soundfile as sf
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
from audio_of import hp, bp, lp, reverb, SR, chime, whoosh, pop, tick, boom, kick, snap, riser, piano, pad, bass, shaker
_s = importlib.util.spec_from_file_location('re_', os.path.join(HERE, 'reel_escape.py'))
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


def pluck(m, vel=0.3, dur=0.5):
    t = tt(dur)
    f = 440 * 2 ** ((m - 69) / 12)
    x = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (7 + 5 * k)) for k, a in ((1, 1), (2, 0.5), (3, 0.25), (4, 0.12)))
    return lp(x * np.minimum(1, t / 0.002), 5000) * vel


def thud(vel=0.5):
    t = tt(0.5)
    f = 70 + 60 * np.exp(-t * 30)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    x += lp(rng.normal(0, 1, len(t)), 400) * np.exp(-t * 25) * 0.5
    return x * vel


def creak(dur=0.8, vel=0.12):
    t = tt(dur)
    f = 180 + 90 * np.sin(2 * np.pi * 1.3 * t) + 40 * rng.normal(0, 1, len(t)).cumsum() / np.sqrt(len(t))
    ph = np.cumsum(f) / SR
    x = signal.sawtooth(2 * np.pi * ph) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t))
    return bp(x, 300, 2500) * np.sin(np.pi * t / dur) * vel


def buzzer(dur=1.2, vel=0.22):
    t = tt(dur)
    x = signal.square(2 * np.pi * 110 * t) * 0.6 + signal.square(2 * np.pi * 116 * t) * 0.4
    return lp(x, 2200) * np.minimum(1, t / 0.01) * np.minimum(1, (dur - t) / 0.08) * vel


# ------------------------------------------------------------------ tense part: dark synth thriller (not the weather bed)
def saw(m, dur, vel, cut=1800, det=0.12):
    t = tt(dur)
    f = 440 * 2 ** ((m - 69) / 12)
    x = sum(signal.sawtooth(2 * np.pi * f * (1 + d / 100) * t) for d in (-det, 0, det)) / 3
    env = np.minimum(1, t / 0.004) * np.exp(-t * 9)
    return lp(x * env, cut) * vel


def sub(m, dur, vel):
    t = tt(dur)
    f = 440 * 2 ** ((m - 69) / 12)
    return np.sin(2 * np.pi * f * t) * np.minimum(1, t / 0.01) * np.exp(-t * 3) * vel


def metal(vel=0.1):
    t = tt(0.25)
    x = sum(np.sin(2 * np.pi * f * t) for f in (1730, 2410, 3170, 4560)) / 4
    return hp(x * np.exp(-t * 28), 1200) * vel


BPM = 96
S16 = 60 / BPM / 4
ROOTS = [45, 45, 41, 43]                       # A minor, A, F, G
ARP = [0, 12, 7, 12, 3, 12, 7, 15]
t, bar = 0.5, 0
while t < R.TE - 0.05:
    r = ROOTS[bar % 4]
    cut = 900 + 260 * min(bar, 6)              # the filter opens as time runs out
    for k in range(16):
        tk = t + k * S16
        if tk >= R.TE:
            break
        add(music, tk, saw(r + 12 + ARP[k % 8], 0.22, 0.10, cut), 1.0, -0.35 + 0.7 * (k % 2))
        if k % 4 == 0 and bar > 0:
            add(music, tk, sub(r - 12, 0.5, 0.34))
        if k % 4 == 2 and bar > 1:
            add(music, tk, metal(0.07), 1.0, 0.5)
    add(music, t, pad([r, r + 7, r + 12, r + 15], min(16 * S16, R.TE - t) + 0.3, 0.07, 650))
    t += 16 * S16
    bar += 1
t = R.CLOCK0                                                   # the clock
while t < R.TE:
    add(sfx, t, tick(0.20), 1.0, 0.25)
    add(sfx, t + 0.5, tick(0.09), 1.0, 0.25)
    t += 1.0
# title
add(sfx, 0.2, boom(0.45))
for k in range(5):
    add(sfx, 0.25 + k * 0.09, tick(0.12), 1.0, -0.3)           # neon flicker buzz
t = tt(1.0)
add(sfx, 0.2, bp(rng.normal(0, 1, len(t)), 100, 300) * 0.05 * np.exp(-t * 2))
# room 1: door thuds on each tap
add(sfx, R.TB - 0.35, whoosh(0.4, 3000, 300, 0.30, rev=True))
for k in range(4):
    add(sfx, R.on('2', 0) + 0.3 + k * 0.55, thud(0.55))
# room 2: the scroll and the magnifier
add(sfx, R.TC - 0.35, whoosh(0.4, 3000, 300, 0.30, rev=True))
add(sfx, R.on('3', 0) + 0.1, whoosh(R.on('3', 1) - R.on('3', 0), 300, 6000, 0.32))
add(sfx, R.on('3', 1) + 0.25, chime(88, 0.16))
add(sfx, R.on('3', 1) + 0.3, pop(0.2, 1200))
# room 3: corridor creaks and a brick wall
add(sfx, R.TD - 0.35, whoosh(0.4, 3000, 300, 0.30, rev=True))
add(sfx, R.TD + 0.2, creak(1.0, 0.07), 1.0, -0.5)
add(sfx, R.on('4', 0) + 0.7, tick(0.25))
add(sfx, R.on('4', 0) + 0.85, creak(0.6, 0.12), 1.0, 0.4)
add(sfx, R.on('4', 0) + 1.25, thud(0.6))
# time's up
add(sfx, R.TE - 0.6, riser(0.6, 0.35))
add(sfx, R.TE, buzzer(1.3, 0.24))
add(sfx, R.TE + 1.5, buzzer(0.5, 0.16))
add(sfx, R.on('5', 1) - 0.1, boom(0.7))
add(sfx, R.on('5', 1) - 0.08, thud(0.7))
add(music, R.TE, pad([45, 52, 57, 60], R.TF - R.TE + 0.2, 0.14, 600))

# ------------------------------------------------------------------ the Hulk fix
C, G, AMj, Fj = [60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]
add(sfx, R.TF - 0.5, riser(0.5, 0.35))
add(sfx, R.TF, whoosh(0.9, 200, 5000, 0.45))
add(sfx, R.TF + 0.05, chime(84, 0.2))
add(sfx, R.TF + 0.15, chime(91, 0.16))
# electro-funk groove in D major (four on the floor, offbeat bass, claps and synth stabs)
BPM2 = 122
B2 = 60 / BPM2


def clap(vel=0.3):
    out = np.zeros(int(0.3 * SR))
    for k, d in enumerate((0, 0.011, 0.022)):
        n = bp(rng.normal(0, 1, int(0.2 * SR)), 900, 6000) * np.exp(-np.arange(int(0.2 * SR)) / SR * (60 if k < 2 else 18))
        i = int(d * SR)
        out[i:i + len(n)] += n[:len(out) - i]
    return out * vel


def stab(ms, vel=0.12):
    return sum(saw(m, 0.28, vel, 3200, 0.2) for m in ms)


PROG2 = [[62, 66, 69], [59, 62, 66], [55, 59, 62], [57, 61, 64]]      # D, Bm, G, A
t, i = R.TF + 0.2, 0
while t < R.TG - 0.05:
    ch = PROG2[i % 4]
    for b in range(4):
        tb_ = t + b * B2
        if tb_ >= R.TG:
            break
        add(music, tb_, kick(0.34), 0.85)
        add(music, tb_ + B2 / 2, sub(ch[0] - 24, B2 / 2 * 0.9, 0.36))
        add(music, tb_ + B2 / 2, metal(0.05), 1.0, 0.4)
        if b in (1, 3):
            add(music, tb_, clap(0.32), 0.8, -0.1)
        if b in (0, 2):
            add(music, tb_ + B2 * 0.75, stab([m + 12 for m in ch], 0.06), 1.0, 0.3)
    add(music, t + 3.5 * B2, stab([m + 12 for m in ch], 0.07), 1.0, -0.3)
    add(music, t, pad([m + 12 for m in ch], min(4 * B2, R.TG - t), 0.07, 2600))
    t += 4 * B2
    i += 1
add(sfx, R.TF + 1.0, whoosh(0.5, 400, 3000, 0.25))
for k in range(3):
    add(sfx, R.on('6', 1 + k) - 0.15, pop(0.26, 900 + 140 * k))
    add(sfx, R.on('6', 1 + k) - 0.12, chime(84 + [0, 4, 7][k], 0.10, 0.8))
tb = R.on('6', 3) + 0.9
add(sfx, tb, tick(0.35))
add(sfx, tb + 0.05, chime(88, 0.26))
add(sfx, tb + 0.17, chime(96, 0.2))
for k in range(10):
    add(sfx, tb + 0.1 + rng.uniform(0, 0.6), pop(rng.uniform(0.06, 0.12), rng.uniform(1500, 3000)), 1.0, rng.uniform(-0.8, 0.8))
# end card
add(sfx, R.TG - 0.3, whoosh(0.6, 3000, 300, 0.36, rev=True))
add(sfx, R.TG, boom(0.5))
add(music, R.TG, pad([50, 57, 62, 66, 69, 74], DUR - R.TG, 0.16, 2400))
add(music, R.TG, stab([62, 66, 69, 74], 0.12))
add(music, R.TG, sub(38, 1.5, 0.4))
add(sfx, R.TG + 0.8, pop(0.2, 1000))

music = reverb(music, wet=0.2, length=1.8, key='room')
sfx = reverb(sfx, wet=0.14, length=1.4, key='room')

# ------------------------------------------------------------------ host voice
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
duck = 1 - 0.55 * np.clip(venv / 0.025, 0, 1)

out = (music * 0.85 + sfx) * duck[:, None] + voice * 1.05
out = np.tanh(out * 1.1) / np.tanh(1.1)
out /= max(1.0, np.abs(out).max() / 0.95)
wavfile.write(f'{WS}/audio/mix.wav', SR, (out * 32767).astype(np.int16))
print('mix written', DUR, 'peak', round(float(np.abs(out).max()), 3))
