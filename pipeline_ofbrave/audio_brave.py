"""Soundtrack for Organic Fostering "One Brave Step" (48 kHz stereo), timed to reel_brave.py:
an original soft piano score in D major (66 bpm) with a music-box line in the flashback, a warm pad from the present
day and a lift on "One brave step"; sound design: rain on the car roof that eases off as the sun comes out, film
projector and crackle in the flashback, a whoosh into the photo, the film burn, car door, footsteps on the wet
pavement, the office door and its bell, room tone, mugs and the folder sliding across the table.
Voiceover: Kokoro TTS (Apache 2.0), Emma narrating and George for the man's line.
-> workspace_ofbrave/audio/mix.wav"""
import os, sys, importlib.util
import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
from audio_of import hp, bp, lp, reverb, SR, chime, whoosh, pop, tick, shimmer, boom, piano, pad, bass, snap
_s = importlib.util.spec_from_file_location('rb', os.path.join(HERE, 'reel_brave.py'))
R = importlib.util.module_from_spec(_s)
_s.loader.exec_module(R)
WS = R.WS
DUR = R.DUR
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


def env(points):
    ts, vs = zip(*points)
    return np.interp(np.arange(N) / SR, ts, vs)


# ------------------------------------------------------------------ score: D major, 66 bpm
BEAT = 60 / 66
BAR = BEAT * 4
CH = {'D': (50, 57, 62, 66), 'Bm': (47, 54, 59, 62), 'G': (43, 50, 55, 59), 'A': (45, 52, 57, 61),
      'Em': (40, 47, 52, 55), 'F#m': (42, 49, 54, 57)}
PROG = ['D', 'Bm', 'G', 'A', 'D', 'Bm', 'Em', 'A', 'G', 'D', 'A', 'Bm', 'G', 'A', 'D', 'D']
t0 = 0.4
for k, c in enumerate(PROG):
    tb = t0 + k * BAR
    if tb > DUR:
        break
    notes = CH[c]
    flash = R.FLY1 - 0.4 < tb < R.S3_1
    vel = 0.20 if tb < 16 else 0.26
    # left hand: root, then a gentle broken chord on the beats
    add(music, tb, piano(notes[0], BAR * 1.1, vel * 1.1), pan=-0.15)
    for b, n in enumerate((notes[1], notes[2], notes[3], notes[2])):
        add(music, tb + b * BEAT + BEAT / 2, piano(n + 12, BEAT * 1.6, vel * 0.7), pan=0.15)
    if flash:      # music box in the memory
        for b, n in enumerate((notes[3] + 24, notes[2] + 24, notes[1] + 24, notes[3] + 24)):
            add(music, tb + b * BEAT, chime(n, 0.11, 1.6), pan=0.3)
    if tb > 15.6:  # warm pad from the present day on
        add(music, tb, pad([n + 12 for n in notes[1:]], BAR + 0.9, 0.10 if tb < 22 else 0.16, 1500), g=1.0)
    if tb > 22.0:  # the lift: bass and a simple melody
        add(music, tb, bass(notes[0] - 12, BAR * 0.95, 0.16))
        mel = [notes[3] + 12, notes[2] + 12, notes[3] + 12, notes[1] + 12 + (2 if c == 'D' else 0)]
        for b, n in enumerate(mel[:2]):
            add(music, tb + b * BEAT * 2, piano(n + 12, BEAT * 2.2, 0.18), pan=0.05)
# final resolve on the end card
add(music, R.END + 5.4, piano(62, 4.0, 0.25))
add(music, R.END + 5.4, piano(74, 4.0, 0.18))
add(music, R.END + 5.4, pad([62, 66, 69, 74], 3.6, 0.16, 1700))
music = reverb(music, wet=0.32, length=2.6, key='hall')
music *= env([(0, 0), (0.5, 1), (DUR - 1.2, 1), (DUR, 0)])[:, None]

# ------------------------------------------------------------------ sound design
# rain on the car roof (muffled inside), easing off as the sun comes through
n = rng.normal(0, 1, N)
rain = lp(hp(n, 400), 2600) * 0.06
taps = np.zeros(N)
for _ in range(int(25 * R.S5_0)):
    i = int(rng.uniform(0, R.S5_0) * SR)
    L = int(0.012 * SR)
    taps[i:i + L] += rng.uniform(0.2, 1.0) * np.exp(-np.arange(L) / (0.002 * SR)) * rng.choice([-1, 1])
taps = bp(taps, 1500, 6000) * 0.12
rain_env = env([(0, 0.6), (0.6, 1), (R.FLY1, 1), (R.FLY1 + 0.6, 0.3), (R.BURN0, 0.3), (R.BURN1, 0.8),
                (R.S4_0 + 2, 0.7), (R.S4_1, 0.15), (R.S5_0 + 0.5, 0.0), (DUR, 0)])
add(sfx, 0, np.stack([(rain + taps) * rain_env, (np.roll(rain, 997) + np.roll(taps, 331)) * rain_env], 1))
# flashback: projector clatter + crackle
proj = np.zeros(N)
i0, i1 = int((R.FLY1 - 0.2) * SR), int(R.BURN0 * SR)
for i in range(i0, i1, int(SR / 24)):
    L = int(0.008 * SR)
    proj[i:i + L] += np.exp(-np.arange(L) / (0.0015 * SR))
proj = bp(proj, 800, 5000) * 0.05
crack = np.zeros(N)
for _ in range(220):
    i = int(rng.uniform(R.FLY1, R.BURN0) * SR)
    crack[i] += rng.uniform(0.3, 1.0) * rng.choice([-1, 1])
crack = hp(crack, 2000) * 0.25
add(sfx, 0, proj + crack)
add(sfx, R.FLY0, whoosh(1.5, 200, 3000, 0.22))
add(sfx, R.FLY1 - 0.15, shimmer(1.2, 0.10, 86))
add(sfx, R.BURN0, whoosh(0.7, 4000, 300, 0.25))
add(sfx, R.BURN0 + 0.3, boom(0.18))
add(sfx, R.BLOOM0, shimmer(1.0, 0.09, 88))
# car door, footsteps on the wet pavement, street air
add(sfx, R.S5_0 + 0.1, snap(0.25) * 0.8, pan=-0.3)
t = tt(0.35)
thunk = lp(rng.normal(0, 1, len(t)), 400) * np.exp(-t * 22) * 0.6 + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 30) * 0.5
add(sfx, R.S5_0 + 0.55, thunk, pan=-0.3)
for k in range(6):
    ts = R.S5_0 + 0.9 + k * 0.56
    t = tt(0.22)
    step = lp(rng.normal(0, 1, len(t)), 900) * np.exp(-t * 35) * 0.35
    splash = bp(rng.normal(0, 1, len(t)), 2500, 8000) * np.exp(-t * 18) * 0.12
    add(sfx, ts, step + splash, pan=(-0.2 if k % 2 else 0.2))
street = lp(rng.normal(0, 1, N), 500) * 0.03 * env([(0, 0), (R.S5_0, 0), (R.S5_0 + 0.4, 1), (R.DOOR0 + 0.6, 1), (R.DOOR1, 0), (DUR, 0)])
add(sfx, 0, street)
# the office door: latch, a soft creak, the bell
add(sfx, R.DOOR0, snap(0.3), pan=0.3)
t = tt(0.9)
creak = bp(rng.normal(0, 1, len(t)) * (1 + 0.5 * np.sin(2 * np.pi * 9 * t)), 500, 1400) * np.sin(np.pi * t / 0.9) * 0.06
add(sfx, R.DOOR0 + 0.05, creak, pan=0.3)
add(sfx, R.DOOR0 + 0.25, chime(93, 0.22, 2.2), pan=0.35)
add(sfx, R.DOOR0 + 0.32, chime(100, 0.12, 1.8), pan=0.35)
# room tone, mugs, the folder sliding
room = lp(rng.normal(0, 1, N), 300) * 0.012 * env([(0, 0), (R.DOOR0 + 0.4, 0), (R.DOOR1, 1), (R.END, 1), (R.END + 0.8, 0), (DUR, 0)])
add(sfx, 0, room)
for tm in (R.S6_0 + 1.3, R.S6_0 + 1.42):
    add(sfx, tm, pop(0.10, 2600), pan=-0.2)
t = tt(0.9)
slide = bp(rng.normal(0, 1, len(t)), 1500, 6000) * np.sin(np.pi * t / 0.9) ** 2 * 0.07
add(sfx, R.S7_0 + 1.0, slide, pan=0.1)
# end card
add(sfx, R.END, shimmer(1.4, 0.10, 84))
add(sfx, R.END + 4.1, pop(0.18, 900))
sfx = reverb(sfx, wet=0.12, length=1.0, key='room')

# ------------------------------------------------------------------ voiceover
voice = np.zeros(N)
for n_, at, _, _ in R.VO:
    sr, v = wavfile.read(f'{R.VO_DIR}/{n_}.wav')
    v = v.astype(np.float64) / (32768 if v.dtype == np.int16 else 1)
    from math import gcd
    g_ = gcd(SR, sr)
    v = signal.resample_poly(v, SR // g_, sr // g_)   # -> 48 kHz
    loud = np.abs(v) > 0.01
    v *= 10 ** (-16 / 20) / np.sqrt((v[loud] ** 2).mean())
    fl = int(0.02 * SR)
    v[:fl] *= np.linspace(0, 1, fl)
    v[-fl:] *= np.linspace(1, 0, fl)
    i = int(at * SR)
    m = min(len(v), N - i)
    voice[i:i + m] += v[:m]
voice = hp(voice, 80)
# soft compression and a touch of warmth
e = np.convolve(np.abs(voice), np.ones(480) / 480, 'same')
voice *= np.where(e > 0.1, (0.1 / np.maximum(e, 1e-9)) ** 0.35, 1.0)
voice = reverb(voice, wet=0.08, length=1.0, key='vo')
venv = np.convolve(np.abs(voice.mean(1)), np.ones(int(0.35 * SR)) / (0.35 * SR), 'same')
duck = 1 - 0.5 * np.clip(venv / 0.025, 0, 1)

mu_l = np.sqrt((music ** 2).mean())
music *= 0.085 / max(mu_l, 1e-6)
out = music * duck[:, None] + sfx * 0.9 * (0.65 + 0.35 * duck[:, None]) + voice
out = np.tanh(out * 1.05) / np.tanh(1.05)
out /= max(1.0, np.abs(out).max() / 0.95)
wavfile.write(f'{WS}/audio/mix.wav', SR, (out * 32767).astype(np.int16))
print('mix written', DUR)
