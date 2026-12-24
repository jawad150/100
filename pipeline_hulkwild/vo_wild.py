"""Voiceover for Hulk Marketing "Wild Business: A Nature Documentary": a calm, hushed British nature-documentary narrator
(Kokoro TTS, Apache 2.0, George/Daniel blend). Phrases with hand-set pauses. -> workspace_hulkwild/vo/*.wav + info.json"""
import os, sys, json
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
T = f'{ROOT}/workspace_ofbrave/kokoro'
OUT = f'{ROOT}/workspace_hulkwild/vo'
BLEND = (('bm_daniel', 0.8), ('bm_george', 0.2))

LINES = {
    '1': [('Here, in the wild,', 0.3), ('we find one of nature’s hardest-working creatures.', 0.35), ('The small business owner.', 0.0)],
    '2': [('It rises before the sun.', 0.0)],
    '3': [('By night,', 0.3), ('it attempts an ancient ritual.', 0.35), ('Posting on Instagram.', 0.0)],
    '4': [('The results', 0.4), ('are mixed.', 0.0)],
    '5': [('Its rival, however,', 0.25), ('has adapted.', 0.0)],
    '6': [('With Hulk Marketing doing the marketing,', 0.2), ('the owner can finally do what it does best.', 0.0)],
    '7': [('Help protect this rare and hard-working species.', 0.3), ('Get your free audit.', 0.0)],
}


def tidy(a, sr):
    env = np.convolve(np.abs(a), np.ones(int(0.01 * sr)) / int(0.01 * sr), mode='same')
    nz = np.where(env > 0.004 * env.max())[0]
    a = a[max(0, nz[0] - int(0.03 * sr)): min(len(a), nz[-1] + int(0.16 * sr))]
    fi, fo = int(0.012 * sr), int(0.14 * sr)
    a[:fi] *= np.linspace(0, 1, fi)
    a[-fo:] *= np.linspace(1, 0, fo) ** 1.5
    return a


if __name__ == '__main__':
    speed = float(sys.argv[1]) if len(sys.argv) > 1 else 1.10
    k = Kokoro(f'{T}/kokoro-v1.0.onnx', f'{T}/voices-v1.0.bin')
    style = sum(k.get_voice_style(v) * w for v, w in BLEND).astype(np.float32)
    os.makedirs(OUT, exist_ok=True)
    info, phr = {}, {}
    for name, phrases in LINES.items():
        parts, t, ons = [], 0.0, []
        for text, pause in phrases:
            a, sr = k.create(text, voice=style, speed=speed, lang='en-gb', trim=False)
            a = tidy(np.asarray(a, np.float32), sr)
            ons.append((round(t + 0.03, 3), round(len(a) / sr, 3), text))
            parts.append(a)
            t += len(a) / sr
            if pause:
                parts.append(np.zeros(int(pause * sr), np.float32))
                t += pause
        line = np.concatenate(parts)
        line = line / max(1e-6, np.abs(line).max()) * 0.9
        sf.write(f'{OUT}/{name}.wav', line, sr)
        info[name] = round(len(line) / sr, 3)
        phr[name] = ons
        print(f'{name} {info[name]:5.2f}s  ' + ' / '.join(p for p, _ in phrases))
    json.dump({'speed': speed, 'sr': sr, 'dur': info, 'phrases': phr}, open(f'{OUT}/info.json', 'w'), indent=1)
    print('total', round(sum(info.values()), 2))
