"""Soundtrack for Hulk Marketing "The 1.7 Second Audition": the voiceover ("Jamie", ElevenLabs eleven_v4), the ElevenLabs
Music bed placed so its lift lands on "Stopped the scroll", and talent-show sound design built in code (spotlight clunk,
crowd, countdown ticks, three-judge buzzers, trapdoor drops, a riser, the golden buzzer boom with cheers and confetti pops,
and a buzzer ding on the end card). -> workspace_audition/audio/mix.wav"""
import os, sys, subprocess, importlib.util
import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
import audio_of as AO
from audio_of import hp, bp, lp, reverb, SR, chime, whoosh, pop, tick, shimmer, boom, riser, kick, snap
_s = importlib.util.spec_from_file_location('ra', os.path.join(HERE, 'reel_audition.py'))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)
DUR = C.DUR
N = int(SR * DUR)
AO.DUR, AO.N = DUR, N
tt = np.arange(N) / SR
rng = np.random.default_rng(31)
sfx = np.zeros((N, 2))
MUSIC_LIFT = 16.0                 # the bed's lift (a gap at 15.5 s, then the full band at 16 s)
MUSIC_AT = C.T_STOP - MUSIC_LIFT


def load(p, ch=1):
    cmd = ['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    y = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).astype(np.float64)
    return y.reshape(-1, ch) if ch > 1 else y


def add(t0, x, g=1.0, pan=0.0):
    if 0 <= t0 < DUR:
        AO.add(sfx, t0, x, g, pan)


def env(points):
    xs, ys = zip(*points)
    return np.interp(tt, xs, ys)


def T(d):
    return np.arange(int(d * SR)) / SR


def buzzer(dur=0.75):
    t = T(dur)
    x = signal.sawtooth(2 * np.pi * 92 * t) + 0.7 * signal.sawtooth(2 * np.pi * 138.5 * t) + 0.4 * signal.square(2 * np.pi * 46 * t)
    x = np.tanh(x * 2.2) * (1 + 0.25 * np.sin(2 * np.pi * 30 * t))
    e = np.minimum(1, t / 0.01) * np.clip((dur - t) / 0.08, 0, 1)
    return lp(x, 2600) * e


def crowd(dur, seed, bright=1.0):
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    out = np.zeros(n)
    for k in range(18):                                 # many voices: band-limited noise with syllable wobble
        f = r.uniform(300, 1300) * bright
        v = bp(r.normal(0, 1, n), f * 0.8, f * 1.3)
        wob = 0.5 + 0.5 * np.sin(2 * np.pi * r.uniform(2, 5) * T(dur)[:n] + r.uniform(0, 6))
        out += v * wob
    return out / 18


def claps(dur, rate, seed):
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    out = np.zeros(n)
    for _ in range(int(dur * rate)):
        i = int(r.uniform(0, dur - 0.05) * SR)
        c = snap(r.uniform(0.4, 1.0))
        out[i:i + len(c)] += c[:n - i]
    return out


# ---- open: house lights hum, the spotlight clunks on, the crowd settles
murmur = crowd(2.4, 1) * 0.5
add(0.0, murmur * np.linspace(1, 0, len(murmur)) ** 1.5, 0.35)
add(0.08, kick(0.9), 0.9)
add(0.08, lp(rng.normal(0, 1, int(0.08 * SR)) * np.exp(-T(0.08) * 60), 1500), 0.5)
for t0, f in ((0.25, 700), (0.5, 520), (0.8, 760), (0.9, 1100)):
    add(t0, pop(0.5, f), 0.45)
add(0.5, boom(0.5), 0.35)
add(C.T_ONE, chime(84, 0.4, 1.0), 0.35)
add(C.T_ONE + 0.25, chime(91, 0.3, 1.0), 0.3)

# ---- three contestants
for k, (kind, tin, tq, tb, tout, q) in enumerate(C.CONT):
    if tin is None:
        add(C.T_SWITCH, shimmer(0.4, 0.5, 88), 0.5)
        add(C.T_SWITCH, whoosh(0.35, 800, 6000, 0.5), 0.4)
    else:
        add(tin - 0.1, whoosh(0.55, 300, 4000, 0.9), 0.55, 0.4)
    add(tq - 0.35, pop(0.5, 600), 0.4)
    n_t = int((tb - tq) / 0.25)
    for i in range(n_t):                                # countdown, speeding up a touch
        tk = tq + (tb - tq) * (i / n_t) ** 1.08
        add(tk, tick(0.9), 0.45 + 0.03 * i, 0.3)
    for j, pan in enumerate((-0.6, 0.0, 0.6)):          # the three judges hit their buzzers
        add(tb + j * 0.07, buzzer(0.75 - j * 0.05), 0.32, pan)
    add(tb, kick(0.9), 0.6)
    add(tb + 0.1, crowd(1.1, 10 + k, 1.3) * np.linspace(1, 0, int(1.1 * SR)), 0.22)   # the crowd groans
    add(tout - 0.05, whoosh(0.5, 3000, 200, 0.8, rev=True), 0.5)                    # trapdoor
    add(tout + 0.5, kick(0.7), 0.5)
# the flicker on contestant 3
for i in range(6):
    add(C.T_DEF + i * 0.09, tick(0.6), 0.3, -0.2)

# ---- the Hulk post
add(C.T_NO3 + 0.7, riser(1.0, 0.7), 0.5)
add(C.T_HULK_IN, whoosh(0.6, 200, 3500, 0.9), 0.5)
add(C.T_STOP, kick(1.0), 0.7)
add(C.T_STOP, shimmer(0.6, 0.6, 84), 0.4)
for i in range(8):                                      # the timer runs on
    add(C.T_STOP + i * 0.1, tick(0.8), 0.35, 0.3)
add(C.T_SCROLL + 0.5, chime(88, 0.6, 1.4), 0.45)         # passes 1.7 s
for t0, m in zip([C.T_SCROLL + 0.25, C.T_WATCH + 0.25, C.T_GOT + 0.25], (76, 79, 83)):
    add(t0, chime(m, 0.6, 1.2), 0.5)                    # judges' ticks
    add(t0, pop(0.5, 1200), 0.3)
for t0, pan in ((C.T_WATCH + 0.1, -0.5), (C.T_KEPT, 0.5), (C.T_GOT, 0.5), (C.T_ENQ + 0.25, -0.5)):
    add(t0, pop(0.6, 1400), 0.35, pan)
# golden buzzer
add(C.T_GOLD - 0.02, boom(1.0), 0.9)
add(C.T_GOLD, kick(1.0), 0.8)
add(C.T_GOLD, shimmer(1.6, 0.9, 86), 0.6)
for m in (72, 76, 79, 84):
    add(C.T_GOLD + 0.02, chime(m, 0.5, 2.2), 0.35)
cheer = crowd(3.2, 7, 1.15) * 1.4 + claps(3.2, 26, 5) * 0.8
cheer *= np.minimum(1, T(3.2) / 0.15) * np.clip((3.2 - T(3.2)) / 1.6, 0, 1)
add(C.T_GOLD + 0.05, cheer, 0.55, -0.1)
add(C.T_GOLD + 0.08, np.roll(cheer, 4000) * 0.8, 0.0, 0.3)
for i in range(8):
    add(C.T_GOLD + 0.05 + i * 0.05, pop(0.5, rng.uniform(700, 1600)), 0.25, rng.uniform(-0.8, 0.8))

# ---- offer + end card
add(C.T_S6, whoosh(0.5, 500, 5000, 0.6), 0.35)
for t0 in (C.T_THATS, C.T_THATS + 0.35, C.T_THATS + 0.7, C.T_HULK - 0.1):
    add(t0, pop(0.5, 650), 0.4)
for i in range(3):
    add(C.T_HULK + 0.1 + i * 0.28, pop(0.55, 900 + 150 * i), 0.4)
add(C.T_S7, whoosh(0.6, 300, 6000, 1.0), 0.55)
for t0, f in ((C.T_WANT - 0.15, 600), (C.T_WANT, 700), (C.T_WANT + 0.38, 760), (C.T_DM - 0.05, 900), (C.T_AUD + 0.35, 1100)):
    add(t0, pop(0.55, f), 0.4)
add(C.T_AUD + 0.1, kick(0.6), 0.4)                       # the end buzzer is pressed: a bright ding-ding
add(C.T_AUD + 0.12, chime(88, 0.8, 1.6), 0.5)
add(C.T_AUD + 0.27, chime(93, 0.8, 1.8), 0.5)

# ---- music: lift lands on "Stopped the scroll", quieter in the hush before it
mu = load(f'{C.WS}/music/bed.mp3', ch=2)
mu = mu / max(1e-6, np.abs(mu).max())
mus = np.zeros((N, 2))
i0 = int(MUSIC_AT * SR)
n = min(len(mu), N - i0)
mus[i0:i0 + n] = mu[:n]
mus *= env([(0, 0), (MUSIC_AT, 0.0), (MUSIC_AT + 0.6, 0.30), (C.T_NO3 + 0.5, 0.30), (C.T_STOP - 0.2, 0.12),
            (C.T_STOP, 0.40), (C.T_S6, 0.38), (DUR - 1.2, 0.40), (DUR, 0)])[:, None]

# ---- voice
v = hp(load(f'{C.WS}/tts/take.mp3'), 70, 2)
v = v / max(1e-6, np.abs(v).max()) * 0.9
vb = np.zeros(N)
i0 = int(C.LEAD * SR)
n = min(len(v), N - i0)
vb[i0:i0 + n] = v[:n]
vo = reverb(np.stack([vb, vb], 1), wet=0.05, length=0.5, key='vo')

e = np.abs(vo).max(1)
rel = int(0.25 * SR)
sm = signal.lfilter([1 / rel], [1, -(1 - 1 / rel)], e)
duck = np.clip(sm / (sm.max() + 1e-9) * 4, 0, 1)
mix = sfx * (1 - 0.35 * duck)[:, None] + mus * (1 - 0.5 * duck)[:, None] + vo * 1.3
mix = np.tanh(mix * 1.05) / 1.05
fade = np.ones(N)
nf = int(0.6 * SR)
fade[-nf:] = np.cos(np.linspace(0, np.pi / 2, nf)) ** 2
mix *= fade[:, None]
mix /= max(1e-6, np.abs(mix).max()) / 0.89
os.makedirs(f'{C.WS}/audio', exist_ok=True)
wavfile.write(f'{C.WS}/audio/mix.wav', SR, (mix * 32767).astype(np.int16))
print('mix written', DUR, 'music at', MUSIC_AT)
