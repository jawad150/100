"""Voiceover mix for "The Extra Stocking": Sarah's lines (ElevenLabs v4, voice "IDA Northern Woman", take 1) cut at
the real silences and placed on their scenes over the unchanged music bed, with a gentle duck under the voice.
Writes workspace_stocking/audio/mix.wav."""
import os
import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
WS = f'{ROOT}/workspace_stocking'
SR = 48000

# (start, end) in the take  ->  time in the reel
LINES = [
    ((0.10, 3.60), 0.60),     # On the first of December, I ordered one more stocking.
    ((4.38, 7.85), 5.10),     # Every night, once he'd gone to bed, I stitched his name on.
    ((8.48, 10.58), 9.60),    # By Christmas Eve, there were five.
    ((11.70, 14.13), 18.40),  # Course we did. You're here, aren't you?
    ((14.88, 17.52), 23.40),  # It's the small things that tell a child they belong.
    ((18.25, 23.10), 27.30),  # This Christmas, a child is waiting ... Could it be at yours?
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
    voice[i:i + len(seg)] += seg

# gentle voice polish: high-pass the rumble
voice = signal.lfilter(*signal.butter(2, 80 / (SR / 2), 'high'), voice)
# soft compression keeps quiet words up
voice = np.sign(voice) * (1 - np.exp(-np.abs(voice) * 3.2)) / 3.2 * 1.25

# duck the music about 11 dB under the voice, with smooth attack and release
env = np.zeros(N)
for (a, b), t in LINES:
    env[int((t - 0.15) * SR):int((t + (b - a) + 0.25) * SR)] = 1
k = int(0.25 * SR)
env = np.convolve(env, np.hanning(2 * k) / np.hanning(2 * k).sum(), 'same')
duck = 1 - env * (1 - 10 ** (-11 / 20))

mix = mus * duck[:, None] + voice[:, None] * 0.95
peak = np.abs(mix).max()
if peak > 0.97:
    mix *= 0.97 / peak
os.makedirs(f'{WS}/audio', exist_ok=True)
wavfile.write(f'{WS}/audio/mix.wav', SR, (mix * 32767).astype(np.int16))
print('wrote mix.wav', round(N / SR, 2), 's, peak', round(float(np.abs(mix).max()), 3))
