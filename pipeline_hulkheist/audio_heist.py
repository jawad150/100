"""Soundtrack for Hulk Marketing "The Heist": a voiceover (ElevenLabs v4, voice "Connor"), the ElevenLabs Music spy-jazz bed (workspace_hulkheist/audio/music.wav,
100 bpm, band drops in at 4.8 s) with its quiet ticking intro lifted, a hush under the "DAY 90." typewriter, and sound
design built in code, locked to reel_heist.py: lamp buzz and flicker, counter ticks, riser into the drop, boom, camera
shutters on the freeze frames, typewriter clicks, whip whoosh, glitch zaps, strip swooshes, pin drops and pops, iris
swish, logo boom and button pop. -> workspace_hulkheist/audio/mix.wav"""
import os, sys, importlib.util
import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
from audio_of import hp, bp, lp, reverb, SR, chime, whoosh, pop, tick, shimmer, boom, riser, kick, snap, key_click
_s = importlib.util.spec_from_file_location('rh', os.path.join(HERE, 'reel_heist.py'))
R = importlib.util.module_from_spec(_s)
_s.loader.exec_module(R)
WS = R.WS
DUR = R.DUR
N = int(SR * DUR)
rng = np.random.default_rng(21)
sfx = np.zeros((N, 2))


def tt(d):
    return np.arange(int(d * SR)) / SR


def add(t0, x, g=1.0, pan=0.0):
    i = int(t0 * SR)
    if x.ndim == 1:
        l, r = np.sqrt(0.5 * (1 - pan)) * 1.414, np.sqrt(0.5 * (1 + pan)) * 1.414
        x = np.stack([x * l, x * r], 1)
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), N - i)
    if n > 0:
        sfx[i:i + n] += x[:n] * g


def env(points):
    ts, vs = zip(*points)
    return np.interp(np.arange(N) / SR, ts, vs)


# ------------------------------------------------------------------ instruments of the sound design
def shutter(vel=0.5):
    """mechanical camera shutter: two clicks and a tiny curtain hiss"""
    a = snap(vel) * 1.2
    b = bp(rng.normal(0, 1, int(0.06 * SR)), 2000, 9000) * np.exp(-tt(0.06) * 90) * vel * 0.5
    c = snap(vel * 0.8)
    out = np.zeros(int(0.16 * SR))
    out[:len(a)] += a
    out[int(0.02 * SR):int(0.02 * SR) + len(b)] += b
    out[int(0.07 * SR):int(0.07 * SR) + len(c)] += c[:len(out) - int(0.07 * SR)]
    return out


def zap(dur=0.3, vel=0.4, seed=0):
    """digital glitch: bit-crushed noise and square chirps cut into random blocks"""
    r = np.random.default_rng(seed)
    t = tt(dur)
    f = r.uniform(200, 1400) * (1 + 3 * r.random() * t / dur)
    sq = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5
    nz = np.round(r.normal(0, 1, len(t)) * 3) / 3
    x = sq + nz * 0.6
    gate = np.repeat(r.random(len(t) // 600 + 1) > 0.35, 600)[:len(t)]
    x = x * gate * np.minimum(1, (dur - t) / 0.02)
    return hp(x, 300) * vel


def buzz(dur, vel=0.12):
    t = tt(dur)
    x = sum(np.sin(2 * np.pi * 100 * k * t) / k for k in range(1, 9))
    x += rng.normal(0, 0.4, len(t))
    return bp(x, 90, 3000) * vel


def drop_whistle(dur=0.33, vel=0.25):
    t = tt(dur)
    f = 2200 * (0.35 ** (t / dur))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.01) * vel


def clunk(vel=0.6):
    t = tt(0.4)
    f = 70 + 60 * np.exp(-t * 30)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)
    x += bp(rng.normal(0, 1, len(t)), 200, 2500) * np.exp(-t * 40) * 0.6
    return x * vel


# ------------------------------------------------------------------ scene 1: lamp, tension, counter
pat = [0, 0, .15, 0, .5, .1, .8, .4, 1, .7, 1, 1, .85, 1, 1]
fl = np.repeat(np.array(pat, float), int(SR / 15))
bz = buzz(len(fl) / SR, 0.10) * fl
add(0.0, bz)
for i, v in enumerate(pat):          # crackle on each flicker change
    if i and abs(v - pat[i - 1]) > 0.25:
        add(i / 15, snap(0.12), pan=-0.2)
add(1.0, buzz(3.8, 0.035) * np.minimum(1, tt(3.8) / 0.5) * np.minimum(1, (3.8 - tt(3.8)) / 0.2))
t = tt(4.8)
drone = (np.sin(2 * np.pi * 49 * t) + 0.5 * np.sin(2 * np.pi * 73.5 * t)) * np.minimum(1, t / 2.5) * 0.10
add(0.0, drone)
add(0.9, pop(0.12, 700))
# number roll 0 -> 500 over 1.2 - 2.3 (ease-out: ticks slow down)
prev = -1
for k in range(0, 1101, 4):
    tk = 1.2 + k / 1000
    n = int(round(500 * (1 - (1 - (tk - 1.2) / 1.1) ** 4)))
    if n // 18 != prev:
        add(tk, tick(0.18), pan=0.1)
        prev = n // 18
add(2.3, pop(0.3, 1100))
add(2.6, pop(0.1, 800))
add(3.4, pop(0.12, 600))
add(T := R.T_DROP - 0.85, riser(0.85, 0.5))
add(R.T_DROP - 0.45, whoosh(0.45, 300, 6000, 0.5))
add(R.T_DROP, boom(0.8))
add(R.T_DROP, kick(0.6))

# ------------------------------------------------------------------ crew freeze frames
for tf, t0 in [(R.T_EYE_F, R.T_DROP), (R.T_VOICE_F, R.T_VOICE), (R.T_MAP_F, R.T_MAP)]:
    add(tf - 0.12, whoosh(0.14, 1500, 7000, 0.25, rev=True))
    add(tf, shutter(0.55))
    add(tf, kick(0.35))
    for i in range(14):                                  # "CREW MEMBER 0n" typing
        add(tf + 0.02 + i * 0.3 / 14, key_click(0.10), pan=-0.3)
    add(tf + 0.2, pop(0.12, 900))
add(R.T_VOICE - 0.17, whoosh(0.36, 400, 6000, 0.6), pan=0.0)        # whip pan
add(R.T_MAP - 0.15, zap(0.3, 0.35, 3))                               # glitch

# ------------------------------------------------------------------ montage
for i in range(3):
    add(R.T_STRIPS + i * 0.3 - 0.05, whoosh(0.3, 500, 5000, 0.35), pan=-0.6 if i % 2 == 0 else 0.6)
    add(R.T_STRIPS + i * 0.3 + 0.22, pop(0.12, 1000 + 200 * i))
add(R.T_SHOOT, shutter(0.6))
add(R.T_SHOOT, kick(0.4))
for i in range(4):
    add(R.T_WRITE + i * 0.07, key_click(0.22), pan=0.2)
add(R.T_WRITE, kick(0.35))
add(R.T_PIN + 0.05, drop_whistle(0.3, 0.18))
add(R.T_PIN + 0.35, pop(0.45, 520))
add(R.T_PIN + 0.35, kick(0.35))
add(R.T_COUNT - 0.03, zap(0.16, 0.3, 7))
for (x, y, when) in R.PINS:
    tp = R.T_COUNT + 0.15 + when * (R.T_DAY - R.T_COUNT - 0.6)
    add(tp, pop(0.07, 700 + (y / R.H) * 900), pan=(x / R.W - 0.5) * 1.2)
for k in range(28):
    add(R.T_COUNT + 0.1 + k * 0.05, tick(0.07))
add(R.T_DAY - 0.8, riser(0.8, 0.35))
add(R.T_DAY - 0.3, pop(0.35, 1300))

# ------------------------------------------------------------------ DAY 90, crew walk, end
add(R.T_DAY, clunk(0.6))
for i in range(len(R.DAY)):
    add(R.T_DAY + i * 0.075, key_click(0.3), pan=0.1)
add(R.T_DAY + 0.3, tick(0.25))
add(R.T_REVEAL - 0.25, whoosh(0.5, 200, 5000, 0.45, rev=True))
add(R.T_REVEAL, shimmer(1.0, 0.12))
add(R.T_REVEAL + 0.3, pop(0.12, 800))
add(R.T_CREW - 0.22, whoosh(0.45, 350, 7000, 0.5), pan=0.3)
for i in range(4):
    add(R.T_CREW + 0.3 + i * 0.15, pop(0.06, 900 + 80 * i))
add(R.T_CREW + 1.6, kick(0.35))
add(R.T_CREW + 2.2, kick(0.3))
add(R.T_IRIS - 0.05, whoosh(0.35, 6000, 300, 0.4))
add(R.T_END, boom(0.75))
add(R.T_END, kick(0.5))
add(R.T_BTN, pop(0.4, 950))
add(R.T_BTN + 0.05, chime(84, 0.18))
add(R.T_BTN + 0.12, chime(91, 0.12))

sfx = reverb(sfx, wet=0.18, length=1.4, key='room')

# ------------------------------------------------------------------ voiceover (ElevenLabs v4, "Connor"), cut by its word timestamps
# (take start, take end, reel time, tempo)
VO = [
    (0.09, 1.02, 0.15, 1.0),     # The target...
    (1.095, 2.76, 1.025, 1.0),     # five hundred customers.
    (2.86, 4.32, 2.67, 1.0),     # The chain café had them.
    (4.425, 5.88, 4.105, 1.0),     # We wanted them back.   ("back" on the drop)
    (6.05, 6.96, 5.60, 1.0),     # The Eye.
    (8.43, 9.42, 7.83, 1.0),     # The Voice.
    (11.42, 12.20, 10.24, 1.0),  # The Map.
    (12.30, 14.25, 10.95, 1.0),  # Puts you on it. Literally.
    (15.23, 15.95, 13.06, 1.0),  # Shoot.
    (16.01, 16.68, 13.72, 1.0),  # Write.
    (16.75, 17.45, 14.34, 1.0),  # Pin.
    (17.57, 19.55, 15.05, 1.08), # And then... they started coming in.
    (19.93, 20.85, 16.87, 1.0),  # Day ninety.
    (21.09, 22.50, 17.85, 1.0),  # They found the little café.
    (22.85, 26.05, 19.30, 1.07), # We don't steal customers. We just make sure they find you.
    (26.37, 27.45, 22.45, 1.0),  # Want a crew like this?
    (27.65, 28.97, 23.55, 1.0),  # Get your free audit.
]
import subprocess, tempfile
sr, vo = wavfile.read(f'{WS}/audio/vo.wav')
assert sr == SR
vo = vo.astype(np.float64) / 32768
vo = hp(vo, 90)
voice = np.zeros(N)
tmp = tempfile.mkdtemp()
for k, (a, b, at, tempo) in enumerate(VO):
    seg = vo[int(a * SR):int(b * SR)].copy()
    if tempo != 1.0:
        fi, fo = f'{tmp}/i{k}.wav', f'{tmp}/o{k}.wav'
        wavfile.write(fi, SR, (seg * 32767).astype(np.int16))
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', fi, '-filter:a', f'atempo={tempo}', '-ar', str(SR), fo], check=True)
        seg = wavfile.read(fo)[1].astype(np.float64) / 32768
    fl = int(0.02 * SR)
    seg[:fl] *= np.linspace(0, 1, fl)
    seg[-fl:] *= np.linspace(1, 0, fl)
    i = int(at * SR)
    n = min(len(seg), N - i)
    voice[i:i + n] += seg[:n]
loud = np.abs(voice) > 0.01
voice *= 10 ** (-15 / 20) / np.sqrt((voice[loud] ** 2).mean())
# gentle compression
envv = np.convolve(np.abs(voice), np.ones(480) / 480, 'same')
gain = np.where(envv > 0.12, (0.12 / np.maximum(envv, 1e-9)) ** 0.4, 1.0)
voice = voice * gain
voice = reverb(voice, wet=0.07, length=0.9, key='vo')
vo_env = np.convolve(np.abs(voice.mean(1)), np.ones(int(0.3 * SR)) / (0.3 * SR), 'same')
duck = 1 - 0.55 * np.clip(vo_env / 0.03, 0, 1)

# ------------------------------------------------------------------ music
sr, mu = wavfile.read(f'{WS}/audio/music.wav')
assert sr == SR
mu = mu.astype(np.float64) / 32768
if mu.ndim == 1:
    mu = np.stack([mu, mu], 1)
mu = mu[:N] if len(mu) >= N else np.vstack([mu, np.zeros((N - len(mu), 2))])
# lift the near-silent ticking intro, then the band at full level
g = env([(0, 0), (0.3, 6.0), (4.55, 6.0), (4.75, 1.0), (DUR, 1.0)])
mu = mu * g[:, None]
# hush under "DAY 90." (dip + muffle), the band comes back on the reveal
d = env([(0, 0), (R.T_DAY - 0.05, 0), (R.T_DAY + 0.02, 1), (R.T_REVEAL - 0.1, 1), (R.T_REVEAL + 0.08, 0), (DUR, 0)])
muff = lp(mu, 500, 2)
mu = mu * (1 - d[:, None]) + muff * 0.5 * d[:, None]
mu *= env([(0, 1), (DUR - 0.6, 1), (DUR, 0)])[:, None]

loud = np.sqrt((mu ** 2).mean())
mu *= 0.16 / max(loud, 1e-6)
out = mu * 0.95 * duck[:, None] + sfx * 0.45 * (0.6 + 0.4 * duck[:, None]) + voice * 1.0
out = np.tanh(out * 1.1) / np.tanh(1.1)
out /= max(1.0, np.abs(out).max() / 0.95)
wavfile.write(f'{WS}/audio/mix.wav', SR, (out * 32767).astype(np.int16))
print('mix written', DUR)
