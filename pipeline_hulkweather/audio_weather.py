"""Soundtrack for Hulk Marketing "The Business Forecast", timed to reel_weather.py.
A bouncy TV-weather bed (plucks, bass, light kit) that turns minor and sparse for the storm, rain and thunder,
gusts of wind, a foggy drone with loading ticks, a news-style FORECAST UPDATE sting, then a bright major groove,
birdsong when the sun comes out, pops for the chips and the 7-day suns, and a resolving end chord, under the presenter
(Kokoro TTS) with ducking. -> workspace_hulkweather/audio/mix.wav"""
import os, sys, importlib.util
import numpy as np
from scipy import signal
from scipy.io import wavfile
import soundfile as sf
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
from audio_of import hp, bp, lp, reverb, SR, chime, whoosh, pop, tick, boom, kick, snap, riser, piano, pad, bass, shaker, bird
_s = importlib.util.spec_from_file_location('rw', os.path.join(HERE, 'reel_weather.py'))
R = importlib.util.module_from_spec(_s)
sys.argv = [sys.argv[0]]
_s.loader.exec_module(R)
WS, DUR = R.WS, R.DUR
N = int(SR * DUR)
rng = np.random.default_rng(23)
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


# ------------------------------------------------------------------ score
BPM = 112
BEAT = 60 / BPM
BAR = 4 * BEAT
C, G, AM, F, DM, E = [60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]


def section(t0, t1, prog, mode):
    """mode: 'bright' (full groove), 'storm' (sparse minor), 'fog' (drone)"""
    t = t0
    i = 0
    while t < t1 - 0.05:
        ch = prog[i % len(prog)]
        L = min(BAR, t1 - t)
        if mode == 'bright':
            for b in range(4):
                if t + b * BEAT >= t1:
                    break
                add(music, t + b * BEAT, kick(0.32 if b % 2 == 0 else 0.18), 0.8)
                add(music, t + b * BEAT + BEAT / 2, shaker(0.12), 0.8, 0.3)
                if b in (1, 3):
                    add(music, t + b * BEAT, snap(0.16), 0.7, -0.2)
            add(music, t, bass(ch[0] - 24, L * 0.9, 0.30))
            pat = [0, 1, 2, 1, 2, 0, 1, 2]
            for k in range(8):
                tk = t + k * BEAT / 2
                if tk < t1:
                    add(music, tk, pluck(ch[pat[k]] + 12, 0.15 if k % 2 else 0.2), 1.0, -0.3 + 0.6 * (k % 2))
            add(music, t, pad([m + 12 for m in ch], L, 0.09, 2200))
        elif mode == 'storm':
            add(music, t, pad([m - 12 for m in ch] + ch, L + 0.4, 0.16, 900))
            add(music, t, bass(ch[0] - 24, L * 0.95, 0.24))
            for k in (0, 3, 6):
                tk = t + k * BEAT / 2
                if tk < t1:
                    add(music, tk, piano(ch[k % 3] + 12, 0.9, 0.16), 0.8)
            add(music, t, kick(0.22), 0.6)
        t += BAR
        i += 1


# ident: bright stab and arpeggio up to the sun
add(music, 0.15, pad([60, 64, 67, 72], R.T_FLY + 0.6, 0.14, 2600))
for k, m in enumerate([72, 76, 79, 84, 79, 84, 88]):
    add(music, 0.2 + k * BEAT / 2, pluck(m, 0.22), 1.0, -0.4 + 0.13 * k)
add(sfx, 0.85, chime(84, 0.2))
add(sfx, 0.95, chime(91, 0.14))
add(sfx, R.T_FLY - 0.25, whoosh(0.8, 2500, 250, 0.45, rev=True))
section(R.S2 - 0.3, R.S4, [AM, F, DM, E], 'storm')
# fog: low drone and loading ticks
t = tt(R.T_STING - R.S4 + 0.4)
drone = (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.4 * t)) * np.minimum(1, t / 0.8) * 0.10
add(music, R.S4, drone)
add(music, R.S4, pad([45, 52, 57, 60], R.T_STING - R.S4 + 0.3, 0.12, 700))
k = 0
while R.S4 + 0.6 + k * 0.31 < R.T_STING - 0.2:
    add(sfx, R.S4 + 0.6 + k * 0.31, tick(0.10 if k % 2 else 0.16), 1.0, 0.2)
    k += 1
# FORECAST UPDATE sting
add(sfx, R.T_STING - 0.85, riser(0.9, 0.42))
add(sfx, R.T_STING, boom(0.55))
for m in (60, 64, 67, 72, 76):
    add(music, R.T_STING, pluck(m, 0.16, 0.9))
    add(music, R.T_STING, pad([m], 1.2, 0.08, 3000))
add(sfx, R.T_STING + 0.05, whoosh(0.6, 400, 7000, 0.4))
# high pressure arrives: bright groove to the end card
section(R.T_H - 0.2, R.T_END, [C, G, AM, F], 'bright')
add(sfx, R.T_H - 0.3, whoosh(0.9, 200, 3000, 0.4))
add(sfx, R.T_SUN, chime(84, 0.24))
add(sfx, R.T_SUN + 0.12, chime(88, 0.2))
add(sfx, R.T_SUN + 0.24, chime(91, 0.18))
for i in range(14):
    add(sfx, R.T_SUN + 0.6 + rng.uniform(0, R.T_END - R.T_SUN - 1), bird(rng.uniform(0.04, 0.08)), 1.0, rng.uniform(-0.8, 0.8))
for i in range(4):                                             # chips
    add(sfx, R.on('6', i) - 0.08, pop(0.26, 880 + 120 * i))
    add(sfx, R.on('6', i) - 0.06, chime(84 + [0, 2, 4, 7][i], 0.10, 0.8))
add(sfx, R.T_PANEL - 0.15, whoosh(0.5, 300, 4000, 0.32))
for i in range(7):                                             # the 7 suns
    add(sfx, R.on('7', 1) + i * 0.12, pop(0.2, 1000 + 60 * i), 1.0, -0.6 + 0.2 * i)
# end card
add(sfx, R.T_END - 0.3, whoosh(0.6, 3000, 300, 0.36, rev=True))
add(sfx, R.T_END, boom(0.5))
add(music, R.T_END, pad([48, 55, 60, 64, 67, 72], DUR - R.T_END, 0.16, 2400))
for k, m in enumerate([72, 76, 79, 84]):
    add(music, R.T_END + 0.05 + k * 0.09, pluck(m, 0.2, 1.2))
add(sfx, R.T_END + 0.6, chime(84, 0.18))

# ------------------------------------------------------------------ weather
storm_on, storm_off = R.S2 - 0.1, R.T_H + 1.2
n = int((storm_off - storm_on) * SR)
rain = bp(rng.normal(0, 1, (n, 2)), 900, 9000) * 0.05 + lp(rng.normal(0, 1, (n, 2)), 500) * 0.06
tr = np.arange(n) / SR
renv = np.minimum(1, tr / 1.2) * np.minimum(1, (storm_off - storm_on - tr) / 1.5)
renv *= 0.6 + 0.4 * np.clip((tr - (R.S3 - storm_on)) / 1.0, 0, 1)
add(sfx, storm_on, rain * renv[:, None])
for _ in range(220):                                           # drops on the window
    add(sfx, rng.uniform(R.S2, R.S4 + 1), tick(rng.uniform(0.02, 0.06)), 1.0, rng.uniform(-0.9, 0.9))
for tl in (R.S3 + 1.5, R.S3 + 3.9):                            # thunder
    t = tt(3.0)
    rum = lp(rng.normal(0, 1, len(t)), 220) * np.exp(-t * 1.3) * (1 - np.exp(-t * 18))
    crack = bp(rng.normal(0, 1, len(t)), 1500, 7000) * np.exp(-t * 14) * 0.5
    add(sfx, tl, (rum * 1.6 + crack) * 0.45)
    add(sfx, tl, boom(0.35))
w0 = R.on('3', 1) - 0.3                                        # wind gusts
n = int(4.5 * SR)
tw = np.arange(n) / SR
gust = np.zeros(n)
x = rng.normal(0, 1, n)
for i in range(0, n, 1024):
    fc = 500 + 600 * np.sin(tw[i] * 1.3) ** 2
    gust[i:i + 1024] = bp(x[max(0, i - 4096):i + 1024], fc * 0.7, fc * 1.5)[-len(x[i:i + 1024]):]
gust *= np.sin(np.pi * tw / 4.5) ** 1.2 * 0.22
add(sfx, w0, np.stack([gust, np.roll(gust, 800)], 1))
t = tt(R.T_H - R.S4 + 0.6)                                    # fog: soft filtered air
air = lp(rng.normal(0, 1, len(t)), 700) * 0.05 * np.minimum(1, t / 1.2) * np.minimum(1, (t[-1] - t) / 0.8)
add(sfx, R.S4, air)

music = reverb(music, wet=0.18, length=1.6, key='studio')
sfx = reverb(sfx, wet=0.12, length=1.4, key='room')

# ------------------------------------------------------------------ presenter
voice = np.zeros(N)
for k in '12345678':
    v, sr = sf.read(f'{WS}/vo/{k}.wav')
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
