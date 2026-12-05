"""Soundtrack for Organic Fostering "The Commute": the narrator ("Andy", ElevenLabs eleven_v4) sped up 5 % with the
pitch kept and placed phrase by phrase, scene ambiences built in code (alarm, bus and rain, warehouse hum, a Saturday
pitch, a phone ringing out, birds at the school gate), a light-leak whoosh on the turn, a pin and a count for the
allowance note, and the ElevenLabs Music bed timed so its lift lands on "Now, his commute...".
-> workspace_commute/audio/mix.wav"""
import os, sys, subprocess, importlib.util
import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(ROOT, 'pipeline_of'))
import audio_of as AO
from audio_of import hp, bp, lp, reverb, SR, chime, whoosh, pop, tick, shimmer, bird
_s = importlib.util.spec_from_file_location('rc', os.path.join(HERE, 'reel_commute.py'))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)
DUR = C.DUR
N = int(SR * DUR)
AO.DUR, AO.N = DUR, N
tt = np.arange(N) / SR
rng = np.random.default_rng(21)
sfx = np.zeros((N, 2))
amb = np.zeros((N, 2))


def load(p, filt=None, ch=1):
    cmd = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', filt] if filt else []) + ['-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    y = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).astype(np.float64)
    return y.reshape(-1, ch) if ch > 1 else y


def add(t0, x, g=1.0, pan=0.0, buf=None):
    if 0 <= t0 < DUR:
        AO.add(sfx if buf is None else buf, t0, x, g, pan)


def env(points):
    xs, ys = zip(*points)
    return np.interp(tt, xs, ys)


def window(t0, t1, fade=0.35):
    return env([(0, 0), (max(0, t0 - fade), 0), (t0, 1), (t1, 1), (t1 + fade, 0), (DUR, 0)])


def noise(n):
    return rng.normal(0, 1, n)


# ---- scene ambiences
SC = [s[1] for s in C.SCENES] + [C.T_END + 0.4]

# bedroom: near silence, a faint fridge-hum of a house at night
room = lp(noise(N), 300) * 0.05
amb += np.stack([room, room], 1) * window(0, SC[1])[:, None]

# bus: engine rumble + rain on the glass (both bus shots)
eng = lp(noise(N), 140, 3) * 0.9 + np.sin(2 * np.pi * 48 * tt) * 0.05 * (1 + 0.3 * np.sin(2 * np.pi * 0.4 * tt))
imp = np.zeros(N)
idx = rng.integers(0, N, int(DUR * 380))
imp[idx] = rng.uniform(0.2, 1.0, len(idx))
drop = hp(signal.fftconvolve(imp, np.exp(-np.arange(int(0.004 * SR)) / (0.0008 * SR)))[:N], 1800)
patter = drop * 0.35 + hp(noise(N), 3000) * 0.05
busw = window(SC[1], SC[2], 0.25)                 # the bus stop: rain and a passing engine
amb += np.stack([eng * 0.22 + patter * 0.7, eng * 0.22 + np.roll(patter, 211) * 0.7], 1) * busw[:, None]

# warehouse: strip-light hum, a distant reverse beep, roomy
hum = sum(np.sin(2 * np.pi * f * tt) * g for f, g in ((100, 0.04), (200, 0.02), (300, 0.012), (120, 0.01)))
hall = lp(noise(N), 500) * 0.06
amb += np.stack([hum + hall, hum + np.roll(hall, 300)], 1) * window(SC[2], SC[3], 0.2)[:, None]
for k in range(3):
    b = np.sin(2 * np.pi * 1180 * AO.tt(0.18)) * np.sin(np.pi * np.arange(int(0.18 * SR)) / (0.18 * SR)) ** 0.3
    add(C.T_SHIFT + 0.35 + k * 0.42, b, 0.025, 0.5)

# break room: vending machine hum and rain on the window
vend = sum(np.sin(2 * np.pi * f * tt) * g for f, g in ((60, 0.03), (120, 0.02), (180, 0.008)))
brk = window(SC[3], SC[4], 0.3)
amb += np.stack([vend + patter * 0.35, vend + np.roll(patter, 400) * 0.35], 1) * brk[:, None]

# frosty windscreen: a few scraper strokes in the cold
for k in range(4):
    st_ = AO.tt(0.34)
    scr = bp(noise(len(st_)), 1500, 7000) * np.sin(np.pi * st_ / 0.34) ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 90 * st_))
    add(0.85 + k * 0.62, scr, 0.05, 0.3)

# Saturday pitch: a whistle, a kick, a few distant shouts (band-limited chatter)
chat = bp(noise(N), 400, 2400) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 1.3 * tt) * np.sin(2 * np.pi * 0.37 * tt)))
amb += np.stack([chat, np.roll(chat, 500)], 1) * 0.05 * window(SC[4], SC[5], 0.3)[:, None]
wt = AO.tt(0.42)
whistle = np.sin(2 * np.pi * (2900 + 60 * np.sin(2 * np.pi * 32 * wt)) * wt) * np.minimum(1, wt / 0.02) * np.minimum(1, (0.42 - wt) / 0.05)
add(C.T_COACH + 0.05, whistle, 0.04, -0.3)
kick = np.sin(2 * np.pi * np.cumsum(90 + 120 * np.exp(-AO.tt(0.2) * 40)) / SR) * np.exp(-AO.tt(0.2) * 22)
add(C.T_COACH + 1.6, kick, 0.18, 0.2)

# kitchen at night: a ticking clock, then the phone ringing out after "made the call"
amb += np.stack([room, room], 1) * 0.8 * window(SC[5], SC[6])[:, None]
for k in range(int((SC[6] - SC[5]) / 1.0)):
    add(SC[5] + 0.3 + k * 1.0, tick(0.05), 1.0, 0.4)
rt = AO.tt(0.36)
burr = (np.sin(2 * np.pi * 400 * rt) + np.sin(2 * np.pi * 450 * rt)) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 25 * rt)))
burr = bp(burr * np.minimum(1, rt / 0.01) * np.minimum(1, (0.36 - rt) / 0.02), 300, 3400)
add(C.T_CALL_END + 0.02, burr, 0.05, 0.25)
add(C.T_CALL_END + 0.50, burr, 0.05, 0.25)

# training room: soft murmur
mur = bp(noise(N), 250, 1800) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.8 * tt))
amb += np.stack([mur, np.roll(mur, 700)], 1) * 0.03 * window(SC[6], SC[7], 0.3)[:, None]

# the turn: a reverse whoosh into a shimmer, then birdsong for the gate, the breakfast and the garden step
add(C.T_TURN - 0.75, whoosh(0.8, 300, 5000, 0.16, rev=True), 1.0)
add(C.T_TURN - 0.05, shimmer(1.2, 0.20, 88), 1.0, 0.1)
leaves = bp(noise(N), 2000, 7000) * (0.3 + 0.7 * np.clip(np.sin(2 * np.pi * 0.23 * tt), 0, 1))
amb += np.stack([leaves, np.roll(leaves, 900)], 1) * 0.012 * window(SC[7], SC[8], 0.3)[:, None]
for t0 in np.concatenate([rng.uniform(SC[7] + 0.2, SC[8] - 0.3, 7), rng.uniform(SC[9], SC[10] - 0.3, 4), rng.uniform(SC[10], SC[11] - 0.2, 5)]):
    add(t0, bird(1.0), 0.05, rng.uniform(-0.7, 0.7))

# the allowance note: a pin, a soft count while the figure climbs, a bell when it lands
add(C.T_ALLOW - 0.02, pop(0.20, 700))
for k, t0 in enumerate(np.arange(C.T_FOUR, C.T_88_END - 0.05, 0.075)):
    add(t0, tick(0.10), 0.5 + 0.5 * k / 30, 0.15)
add(C.T_88_END - 0.02, chime(84, 0.10, 2.0), 1.0, 0.1)
add(C.T_EACH + 0.1, chime(91, 0.05, 1.6), 1.0, -0.1)

# end card
add(C.T_END + 0.45, pop(0.14, 900))
add(C.T_END + 0.55, chime(81, 0.06, 2.4))

sfx = reverb(sfx, wet=0.12, length=0.8, key='room')

# ---- alarm: three beeps, then the click as his hand finds it
for k in range(3):
    bt = AO.tt(0.12)
    beep = np.sign(np.sin(2 * np.pi * 2300 * bt)) * 0.5 + np.sin(2 * np.pi * 2300 * bt) * 0.5
    beep = lp(beep, 6000) * np.minimum(1, bt / 0.004) * np.minimum(1, (0.12 - bt) / 0.004)
    add(0.02 + k * 0.24, beep, 0.06, 0.45)
add(0.70, AO.key_click(0.30), 1.0, 0.45)

# ---- music: enters under the second bus shot, its lift lands on the turn
mu = load(f'{C.S}/music/bed.mp3', ch=2)
mu = mu / max(1e-6, np.abs(mu).max())
mus = np.zeros((N, 2))
m0 = C.MUSIC_AT
i0 = int(m0 * SR)
n = min(len(mu), N - i0)
mus[i0:i0 + n] = mu[:n]
mus *= env([(0, 0), (m0, 0), (m0 + 1.8, 0.30), (C.T_TURN - 1, 0.30), (C.T_TURN, 0.36), (C.T_END, 0.34),
            (C.T_END + 0.6, 0.42), (DUR - 1.0, 0.42), (DUR, 0)])[:, None]

# ---- narrator
src = {k: hp(load(f'{C.S}/tts/{k}.mp3', f'atempo={C.TEMPO}'), 70, 2) for k in ('take', 'fix')}
g = 0.9 / max(1e-6, np.abs(src['take']).max())
rms = {k: np.sqrt(np.mean(y[np.abs(y) > 0.01] ** 2)) for k, y in src.items()}
src['take'] = src['take'] * g
src['fix'] = src['fix'] * g * rms['take'] / rms['fix']          # the new line sits at the take's level
v = np.zeros(N)
for (a, b), tgt, fk in zip(C.PH_SRC, C.PH_TGT, C.PH_FILE):
    x = src[fk]
    s0, s1 = int(a / C.TEMPO * SR), min(len(x), int(b / C.TEMPO * SR))
    piece = x[s0:s1].copy()
    f = int(0.02 * SR)
    piece[:f] *= np.linspace(0, 1, f)
    piece[-f:] *= np.linspace(1, 0, f)
    i0 = int(tgt * SR)
    n = min(len(piece), N - i0)
    v[i0:i0 + n] += piece[:n]
vo = reverb(np.stack([v, v], 1), wet=0.04, length=0.4, key='vo')

e = np.abs(vo).max(1)
rel = int(0.25 * SR)
sm = signal.lfilter([1 / rel], [1, -(1 - 1 / rel)], e)
duck = np.clip(sm / (sm.max() + 1e-9) * 4, 0, 1)
mix = amb * (1 - 0.35 * duck)[:, None] + sfx * (1 - 0.3 * duck)[:, None] + mus * (1 - 0.5 * duck)[:, None] + vo * 1.3
mix = np.tanh(mix * 1.05) / 1.05
fade = np.ones(N)
nf = int(0.8 * SR)
fade[-nf:] = np.cos(np.linspace(0, np.pi / 2, nf)) ** 2
mix *= fade[:, None]
mix /= max(1e-6, np.abs(mix).max()) / 0.89
os.makedirs(f'{C.S}/audio', exist_ok=True)
wavfile.write(f'{C.S}/audio/mix.wav', SR, (mix * 32767).astype(np.int16))
print('mix written', DUR)
