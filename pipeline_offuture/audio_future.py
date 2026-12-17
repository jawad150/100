"""Soundtrack for Organic Fostering "Messages From The Future", timed to reel_future.py (48 kHz stereo):
an original soft piano score (F major for 2033, a tape-stop into the rewind, a quieter D minor for 2026 that
resolves back to F when the reply arrives, a warm pad and chime on the end card); sound design: birdsong and room
tone in the morning, phone buzzes and message pops, whooshes on the transitions, a VHS rewind warble with a tick for
each year, a clock and lamp hum in 2026, the reply chime. Narration: Kokoro TTS "Emma" (Apache 2.0).
-> workspace_offuture/audio/mix.wav"""
import os, sys, importlib.util
from math import gcd
import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
from audio_of import hp, bp, lp, reverb, SR, chime, whoosh, pop, tick, shimmer, piano, pad, bass, bird, snap
_s = importlib.util.spec_from_file_location('rf', os.path.join(HERE, 'reel_future.py'))
R = importlib.util.module_from_spec(_s)
_s.loader.exec_module(R)
WS = R.WS
DUR = R.DUR
N = int(SR * DUR)
rng = np.random.default_rng(51)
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


# ------------------------------------------------------------------ score
BEAT = 60 / 70
BAR = BEAT * 4
CH = {'F': (41, 48, 53, 57), 'C': (36, 43, 48, 52), 'Dm': (38, 45, 50, 53), 'Bb': (34, 41, 46, 50), 'Am': (45, 52, 57, 60),
      'Gm': (43, 50, 55, 58)}


def play(prog, t0, vel=0.22, mel=None, until=None):
    for k, c in enumerate(prog):
        tb = t0 + k * BAR
        if until and tb >= until:
            break
        n = CH[c]
        add(music, tb, piano(n[0], BAR * 1.1, vel * 1.05), pan=-0.15)
        for b, m in enumerate((n[1], n[2], n[3], n[2])):
            add(music, tb + b * BEAT + BEAT / 2, piano(m + 12, BEAT * 1.6, vel * 0.7), pan=0.15)
        if mel:
            for b, m in enumerate(mel[k % len(mel)]):
                if m:
                    add(music, tb + b * BEAT, piano(m, BEAT * 2.2, vel * 0.9), pan=0.05)


part1 = np.zeros((N, 2))
music_backup = music
music = part1
play(['F', 'C', 'Dm', 'Bb', 'F'], 0.3, 0.22, mel=[[72, 0, 69, 0], [67, 0, 64, 0], [69, 0, 65, 0], [70, 69, 67, 0]], until=R.R0 + 0.2)
add(part1, 3.3, pad([53, 57, 60, 65], R.R0 - 3.3, 0.08, 1500))
# tape stop into the rewind: slow the last 0.5 s down and pitch it away
i0, i1 = int((R.R0 - 0.25) * SR), int((R.R0 + 0.45) * SR)
seg = part1[i0:i1].copy()
rate = np.linspace(1.0, 0.15, len(seg))
pos = np.cumsum(rate)
pos = pos / pos[-1] * (len(seg) * 0.55)
idx = np.clip(pos.astype(int), 0, len(seg) - 1)
part1[i0:i1] = seg[idx] * np.linspace(1, 0, len(seg))[:, None]
part1[i1:] = 0
music = music_backup + part1

part2 = np.zeros((N, 2))
music_backup = music
music = part2
play(['Dm', 'Bb'], R.F0 + 0.1, 0.17, until=R.OF_T - 0.2)
play(['F', 'C', 'F', 'Bb', 'F'], R.OF_T - 0.05, 0.24, mel=[[72, 0, 69, 0], [67, 0, 0, 0], [69, 0, 72, 0], [74, 72, 70, 0], [72, 0, 0, 0]])
add(part2, R.OF_T, pad([53, 57, 60, 65], DUR - R.OF_T, 0.12, 1700))
add(part2, R.END + 0.2, shimmer(1.4, 0.10, 84))
music = music_backup + part2
music = reverb(music, wet=0.30, length=2.6, key='hall')
music *= env([(0, 0), (0.4, 1), (DUR - 1.2, 1), (DUR, 0)])[:, None]

# ------------------------------------------------------------------ sound design
def buzz(vel=0.35):
    out = np.zeros(int(0.36 * SR))
    for k in range(2):
        t = tt(0.12)
        x = np.sign(np.sin(2 * np.pi * 170 * t)) * 0.6 + np.sin(2 * np.pi * 85 * t)
        x = lp(x, 700) * np.minimum(1, t / 0.01) * np.minimum(1, (0.12 - t) / 0.02)
        i = int(k * 0.2 * SR)
        out[i:i + len(x)] += x
    return out * vel


# morning: birds + room tone
for _ in range(9):
    add(sfx, rng.uniform(0.3, R.R0 - 1), bird(0.08), pan=rng.uniform(-0.7, 0.7))
room = lp(rng.normal(0, 1, N), 400) * 0.012
add(sfx, 0, room * env([(0, 0), (0.5, 1), (R.R0, 1), (R.R0 + 0.2, 0), (R.F0, 0), (R.F0 + 0.3, 1), (R.END, 1), (R.END + 0.8, 0), (DUR, 0)]))
# transitions
add(sfx, R.B0 - 0.05, whoosh(0.45, 2500, 300, 0.3, rev=True))
add(sfx, R.C0 - 0.05, whoosh(0.4, 300, 6000, 0.3))
add(sfx, R.D0 - 0.05, whoosh(0.35, 5000, 400, 0.25, rev=True))
add(sfx, R.E0, shimmer(0.9, 0.07, 88))
add(sfx, R.G0 - 0.05, whoosh(0.4, 300, 6000, 0.3))
add(sfx, R.H0 - 0.05, whoosh(0.35, 5000, 400, 0.25, rev=True))
# phone: screen wakes, buzzes and pops
add(sfx, R.B0 + 0.4, pop(0.08, 1400))
for ta in R.MSG_T:
    add(sfx, ta - 0.02, buzz(0.32))
    add(sfx, ta + 0.02, chime(91, 0.12, 0.9), pan=0.2)
# rewind: tape warble, ticks for each year
t = tt(R.R1 - R.R0)
f = 300 + 900 * (t / t[-1]) ** 0.6
warble = np.sin(2 * np.pi * np.cumsum(f * (1 + 0.05 * np.sin(2 * np.pi * 7 * t))) / SR) * 0.15
warble += bp(rng.normal(0, 1, len(t)), 1500, 7000) * 0.12
warble *= np.minimum(1, t / 0.08) * np.minimum(1, (t[-1] - t) / 0.15)
add(sfx, R.R0, warble)
add(sfx, R.R0, whoosh(0.5, 6000, 300, 0.35, rev=True))
for k in range(8):
    add(sfx, R.R0 + 0.2 + k * (R.R1 - R.R0 - 0.45) / 7, tick(0.25))
add(sfx, R.R1 - 0.05, pop(0.3, 600))
# 2026: clock, lamp hum, the send, the reply chime
for k in range(4):
    add(sfx, R.F0 + 0.3 + k * 0.9, tick(0.07), pan=-0.5)
hum = np.sin(2 * np.pi * 100 * tt(R.END - R.F0)) * 0.006
add(sfx, R.F0, hum)
add(sfx, R.F1 - 0.6, whoosh(0.35, 800, 5000, 0.18))
add(sfx, R.OF_T - 0.02, buzz(0.3))
add(sfx, R.OF_T, chime(84, 0.22, 1.6), pan=0.1)
add(sfx, R.OF_T + 0.14, chime(91, 0.18, 1.6), pan=0.1)
# end card
add(sfx, R.END + 3.0, pop(0.3, 950))
add(sfx, R.END + 3.05, chime(86, 0.12))
sfx = reverb(sfx, wet=0.14, length=1.2, key='room')

# ------------------------------------------------------------------ narration
import soundfile as sf
voice = np.zeros(N)
for n_, at, _ in R.VO:
    v, sr = sf.read(f'{WS}/vo/{n_}.wav')
    g_ = gcd(SR, sr)
    v = signal.resample_poly(v, SR // g_, sr // g_)
    loud = np.abs(v) > 0.01
    v *= 10 ** (-16 / 20) / np.sqrt((v[loud] ** 2).mean())
    fl = int(0.02 * SR)
    v[:fl] *= np.linspace(0, 1, fl)
    v[-fl:] *= np.linspace(1, 0, fl)
    i = int(at * SR)
    m = min(len(v), N - i)
    voice[i:i + m] += v[:m]
voice = hp(voice, 80)
e = np.convolve(np.abs(voice), np.ones(480) / 480, 'same')
voice *= np.where(e > 0.1, (0.1 / np.maximum(e, 1e-9)) ** 0.35, 1.0)
voice = reverb(voice, wet=0.08, length=1.0, key='vo')
venv = np.convolve(np.abs(voice.mean(1)), np.ones(int(0.35 * SR)) / (0.35 * SR), 'same')
duck = 1 - 0.5 * np.clip(venv / 0.025, 0, 1)

music *= 0.085 / max(np.sqrt((music ** 2).mean()), 1e-6)
out = music * duck[:, None] + sfx * 0.9 + voice
out = np.tanh(out * 1.05) / np.tanh(1.05)
out /= max(1.0, np.abs(out).max() / 0.95)
wavfile.write(f'{WS}/audio/mix.wav', SR, (out * 32767).astype(np.int16))
print('mix written', DUR)
