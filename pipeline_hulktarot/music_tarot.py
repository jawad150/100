"""Music + sound design for the Hulk "Business tarot 2027" reel, synthesised from scratch (no samples, no credits).
D minor, mysterious (celesta arpeggios, saw pad, low drone) for the first two cards; a riser into the crystal ball;
the Hulk card lands on a bright D major with a soft pulse. SFX: card deals, flips, shimmer, coin clinks, sad drop,
whoosh, impact, button pop. Timings match reel_tarot.py. Writes workspace_tarot/audio/music.wav."""
import os
import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = f'{ROOT}/workspace_tarot/audio'
SR = 48000
DUR = 30.0
N = int(SR * DUR)
tt = np.arange(N) / SR
rng = np.random.default_rng(11)
E = 60 / 92 / 2          # eighth note at 92 bpm


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add(buf, x, t):
    i = int(t * SR)
    if i >= len(buf) or i + len(x) <= 0:
        return
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += x[:n]


def celesta(f, dur=2.2, amp=1.0):
    t = np.arange(int(SR * dur)) / SR
    x = (np.exp(-t / 0.9) * np.sin(2 * np.pi * f * t)
         + 0.35 * np.exp(-t / 0.25) * np.sin(2 * np.pi * 2 * f * t)
         + 0.12 * np.exp(-t / 0.08) * np.sin(2 * np.pi * 4.2 * f * t)
         + 0.06 * np.exp(-t / 0.05) * np.sin(2 * np.pi * 6.8 * f * t))
    return x * np.clip(t / 0.002, 0, 1) * amp


def bell(f, dur=3.0, amp=1.0):
    t = np.arange(int(SR * dur)) / SR
    x = sum(a * np.exp(-t / d) * np.sin(2 * np.pi * f * r * t) for r, a, d in
            ((1, 1, 1.4), (2.76, 0.5, 0.6), (5.4, 0.25, 0.3), (8.93, 0.12, 0.15)))
    return x * np.clip(t / 0.002, 0, 1) * amp


def piano(f, dur=3.0, amp=1.0):
    t = np.arange(int(SR * dur)) / SR
    x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.6)
         + 0.1 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.3))
    return x * np.exp(-t / 1.6) * np.clip(t / 0.01, 0, 1) * amp


def noise(n, lo=None, hi=None, order=2):
    x = rng.normal(0, 1, n)
    if lo and hi:
        b, a = signal.butter(order, [lo / (SR / 2), hi / (SR / 2)], 'band')
    elif hi:
        b, a = signal.butter(order, hi / (SR / 2))
    elif lo:
        b, a = signal.butter(order, lo / (SR / 2), 'high')
    else:
        return x
    return signal.lfilter(b, a, x)


def swish(dur=0.35, amp=0.3, lo=1200, hi=7000):
    n = int(SR * dur)
    t = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    return noise(n, lo, hi) * env * amp


def snap(amp=0.25):
    n = int(SR * 0.04)
    t = np.arange(n) / SR
    return noise(n, 1500, 9000) * np.exp(-t / 0.006) * amp


def thump(amp=0.4):
    n = int(SR * 0.25)
    t = np.arange(n) / SR
    f = 90 * np.exp(-t / 0.05) + 45
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.07) * amp + noise(n, 200, 1500) * np.exp(-t / 0.01) * amp * 0.3


# ------------------------------------------------------------------ harmony
CH = {'Dm': (38, 50, 53, 57), 'Bb': (34, 50, 53, 58), 'Gm': (31, 50, 55, 58), 'A': (33, 49, 52, 57),
      'Asus': (33, 50, 52, 57), 'D': (38, 50, 54, 57), 'G': (31, 50, 55, 59), 'Em': (28, 52, 55, 59)}
PROG = [(0.0, 'Dm'), (4.2, 'Bb'), (7.2, 'Gm'), (9.8, 'Dm'), (12.4, 'Gm'), (13.8, 'A'), (15.3, 'Asus'),
        (20.35, 'D'), (22.5, 'G'), (24.6, 'D'), (26.1, 'G'), (27.4, 'D')]


def chord_at(t):
    c = PROG[0][1]
    for t0, nm in PROG:
        if t >= t0:
            c = nm
    return c


pad = np.zeros(N)
arp = np.zeros(N)
bass = np.zeros(N)
fx = np.zeros(N)
drum = np.zeros(N)

# pad: detuned saws, darker in the minor half, opens up for the major half
for k, (t0, nm) in enumerate(PROG):
    t1 = PROG[k + 1][0] if k + 1 < len(PROG) else DUR
    i0, i1 = int(t0 * SR), int(min(t1 + 0.25, DUR) * SR)
    st = np.arange(i1 - i0) / SR
    x = np.zeros(i1 - i0)
    for m in CH[nm][1:]:
        for det in (-0.1, 0.0, 0.09):
            x += signal.sawtooth(2 * np.pi * hz(m) * 2 ** (det / 12) * st + rng.random() * 6.28) * 0.05
    x *= np.clip(st / 0.25, 0, 1) * np.clip((st[-1] - st) / 0.25, 0, 1)
    cut = 900 if t0 < 20 else 2200
    x = signal.lfilter(*signal.butter(2, cut / (SR / 2)), x)
    pad[i0:i1] += x
pad *= np.interp(tt, [0, 1.6, 15.3, 19.6, 20.3, 20.4, 28.5, DUR], [0, 0.8, 0.8, 1.2, 1.3, 1.0, 1.0, 0])
# drone
drone = np.sin(2 * np.pi * hz(26) * tt) * 0.25 + np.sin(2 * np.pi * hz(38) * tt) * 0.12
drone *= np.interp(tt, [0, 1.5, 20.2, 20.5, DUR], [0, 1, 1, 0.5, 0.4]) * (1 + 0.15 * np.sin(2 * np.pi * 0.2 * tt))

# celesta arpeggios: eighths in the minor half (not during the ball), sixteenths after the Hulk reveal
PAT = [0, 2, 1, 2, 3, 2, 1, 2]
t = 1.3
i = 0
while t < DUR - 1.6:
    if 15.3 <= t < 20.35:
        t = 20.35
        i = 0
        continue
    nm = chord_at(t)
    notes = list(CH[nm][1:]) + [CH[nm][1] + 12]
    m = notes[PAT[i % 8]] + 24
    major = t >= 20.35
    amp = (0.16 if not major else 0.13) * (1.0 if i % 2 == 0 else 0.75) * (0.85 + 0.3 * rng.random())
    add(arp, celesta(hz(m if not major else m + (12 if i % 4 == 3 else 0)), 1.6, amp), t + rng.normal(0, 0.003))
    t += E if not major else E / 2
    i += 1
# bass notes on chord changes
for t0, nm in PROG:
    if t0 >= 15.3 and t0 < 20.3:
        continue
    add(bass, piano(hz(CH[nm][0] + 12), 3.0, 0.45), t0)

# soft pulse after the reveal (kick on beats, shaker on offbeats)
beat = 2 * E
t = 20.35
while t < 28.6:
    add(drum, thump(0.32), t)
    n = int(SR * 0.06)
    add(drum, noise(n, 6000, 12000) * np.exp(-np.arange(n) / SR / 0.015) * 0.06, t + E)
    t += beat

# ------------------------------------------------------------------ sound effects
for k, td in enumerate((0.15, 0.33, 0.51)):        # dealing the three cards
    add(fx, swish(0.3, 0.22, 1500, 8000), td)
    add(fx, snap(0.12), td + 0.5)
add(fx, bell(hz(86), 2.5, 0.06), 1.0)              # "2027"
for tf, tr in ((4.35, 5.0), (10.0, 10.85), (19.7, 20.3)):   # flips
    add(fx, swish(0.45, 0.28, 900, 6500), tf)
    add(fx, snap(0.18), tr)
for k, m in enumerate((81, 84, 88, 93)):           # shimmer on the ghost (minor-ish)
    add(fx, bell(hz(m), 2.5, 0.07), 5.05 + k * 0.06)
for k in range(9):                                 # coins clinking on the boost card
    f = rng.uniform(3200, 5200)
    add(fx, bell(f, 0.5, 0.05) * np.exp(-np.arange(int(SR * 0.5)) / SR / 0.08), 11.0 + k * 0.09 + rng.uniform(0, 0.04))
n = int(SR * 1.3)                                   # sad pitch drop: "nobody saw it"
st = np.arange(n) / SR
f = hz(62) * 2 ** (-st * 9 / 12 / 1.3)
add(fx, np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 + 0.3 * np.sin(2 * np.pi * 5 * st)) * np.exp(-st / 0.6) * 0.12
    * np.clip(st / 0.02, 0, 1), 11.65)
for tx in (9.6, 15.0):                             # cards leaving
    add(fx, swish(0.5, 0.2, 500, 4000), tx)
# whoosh into the ball
n = int(SR * 1.2)
st = np.arange(n) / SR
add(fx, noise(n, 300, 3000) * np.sin(np.pi * st / 1.2) ** 2 * 0.3, 15.2)
# riser: noise swell + rising tone, 16.6 -> 20.35
n = int(SR * 3.75)
st = np.arange(n) / SR
env = (st / 3.75) ** 2.2
fr = hz(57) * 2 ** (st / 3.75 * 12 / 12)
riser = noise(n, 1500, 9000) * env * 0.16 + np.sin(2 * np.pi * np.cumsum(fr) / SR) * env * 0.07
add(fx, riser, 20.35 - 3.75)
# reveal impact: boom + bright major chord + sparkle bells
n = int(SR * 2.5)
st = np.arange(n) / SR
boom = np.sin(2 * np.pi * np.cumsum(40 + 80 * np.exp(-st / 0.08)) / SR) * np.exp(-st / 0.6) * 0.6
add(fx, boom + noise(n, 80, 600) * np.exp(-st / 0.12) * 0.2, 20.35)
for m in (62, 66, 69, 74, 78, 81):
    add(fx, piano(hz(m), 3.0, 0.16), 20.35)
for k, m in enumerate((86, 90, 93, 98, 102)):
    add(fx, bell(hz(m), 2.5, 0.06), 20.4 + k * 0.05)
# end card: cards flying back, button pop, sparkle on the logo
add(fx, swish(0.6, 0.2, 700, 5000), 24.6)
n = int(SR * 0.12)
st = np.arange(n) / SR
add(fx, np.sin(2 * np.pi * np.cumsum(500 + 900 * np.exp(-st / 0.02)) / SR) * np.exp(-st / 0.04) * 0.25, 26.1)
for k, m in enumerate((86, 90, 93)):
    add(fx, bell(hz(m), 2.5, 0.05), 26.7 + k * 0.07)
# final chord ring
for m in (50, 57, 62, 66, 69):
    add(fx, piano(hz(m), 3.5, 0.14), 27.4)

dry = pad * 0.9 + drone * 0.5 + arp * 0.9 + bass * 0.6 + drum * 0.9 + fx * 1.0


def reverb(x, rt=2.2, seed=0):
    r = np.random.default_rng(seed)
    n = int(SR * rt * 1.5)
    it = np.arange(n) / SR
    ir = r.normal(0, 1, n) * np.exp(-it * 6.9 / rt)
    ir = signal.lfilter(*signal.butter(1, 4500 / (SR / 2)), ir)
    ir[:int(0.015 * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum())
    return signal.fftconvolve(x, ir)[:len(x)]


wet_src = pad * 0.6 + arp * 1.0 + fx * 0.7 + bass * 0.3
L = dry * 0.8 + reverb(wet_src, 2.4, 1) * 0.5
R = dry * 0.8 + reverb(wet_src, 2.4, 2) * 0.5
out = np.stack([L, R], 1)
out *= np.interp(tt, [0, 0.03, DUR - 1.5, DUR], [0, 1, 1, 0])[:, None]
out = np.tanh(out / np.abs(out).max() * 1.4) / np.tanh(1.4) * 0.89
os.makedirs(OUT, exist_ok=True)
wavfile.write(f'{OUT}/music.wav', SR, (out * 32767).astype(np.int16))
print('wrote', f'{OUT}/music.wav', DUR, 's')
