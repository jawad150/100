"""Voiceover mix for the Hulk "Business tarot 2027" reel: the narrator (ElevenLabs eleven_v4, voice
"Professor Noir / John - Calm, Mysterious and Controlled", one take) cut at the real silences from the
word timings and placed on each card, over the music bed with a smooth duck. Writes workspace_tarot/audio/mix.wav."""
import os
import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
WS = f'{ROOT}/workspace_tarot'
SR = 48000

# (start, end) in the take  ->  time in the reel
LINES = [
    ((0.10, 4.70), 0.30),     # Let's read the cards... for your business in 2027.
    ((4.90, 8.40), 5.05),     # The Ghost. You stopped posting in March.
    ((8.60, 11.06), 9.85),    # The Boost Button... reversed.
    ((11.98, 14.55), 12.35),  # Money was spent. Nobody saw it.
    ((14.75, 18.05), 16.05),  # One card left. And it changes everything.
    ((18.30, 22.50), 20.25),  # The Hulk. A year of the right customers... finding you.
    ((22.65, 26.30), 25.35),  # Don't like your reading? Change it. Get your free audit.
]

sr, vo = wavfile.read(f'{WS}/tts/take1.wav')
vo = vo.astype(np.float64) / 32767
sr_m, mus = wavfile.read(f'{WS}/audio/music.wav')
mus = mus.astype(np.float64) / 32767
assert sr == SR and sr_m == SR
N = len(mus)

voice = np.zeros(N)
for (a, b), t in LINES:
    seg = vo[int(a * SR):int(b * SR)].copy()
    loud = np.abs(seg) > 0.01
    seg *= 10 ** (-18 / 20) / np.sqrt((seg[loud] ** 2).mean())        # level every line the same
    f = int(0.03 * SR)
    seg[:f] *= np.linspace(0, 1, f)
    seg[-f:] *= np.linspace(1, 0, f)
    i = int(t * SR)
    n = min(len(seg), N - i)
    voice[i:i + n] += seg[:n]

voice = signal.lfilter(*signal.butter(2, 80 / (SR / 2), 'high'), voice)
voice = np.sign(voice) * (1 - np.exp(-np.abs(voice) * 3.2)) / 3.2 * 1.25

env = np.zeros(N)
for (a, b), t in LINES:
    env[int((t - 0.15) * SR):int(min(N, (t + (b - a) + 0.25) * SR))] = 1
k = int(0.25 * SR)
env = np.convolve(env, np.hanning(2 * k) / np.hanning(2 * k).sum(), 'same')
duck = (1 - env * (1 - 10 ** (-12 / 20))) * 10 ** (-4 / 20)    # bed down 4 dB overall, 16 dB under the voice

mix = mus * duck[:, None] + voice[:, None] * 0.95
mix *= 0.95 / np.abs(mix).max()                               # use the headroom
wavfile.write(f'{WS}/audio/mix.wav', SR, (mix * 32767).astype(np.int16))
print('wrote mix.wav', round(N / SR, 2), 's, peak', round(float(np.abs(mix).max()), 3))
for (a, b), t in LINES:
    i0, i1 = int(t * SR), int((t + b - a) * SR)
    g = 0.95 / np.abs(mus * duck[:, None] + voice[:, None] * 0.95).max()
    v = voice[i0:i1] * 0.95 * g; m = (mus * duck[:, None])[i0:i1].mean(1) * g
    print(f'{t:5.2f}s  voice {20*np.log10(np.sqrt((v**2).mean())):6.1f} dB   music {20*np.log10(np.sqrt((m**2).mean())):6.1f} dB')
