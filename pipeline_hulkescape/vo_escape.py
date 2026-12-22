"""Voiceover for Hulk Marketing "The Website Escape Room": a playful, dramatic British game-show host
(Kokoro TTS, Apache 2.0, George/Daniel blend). Phrases with hand-set pauses. -> workspace_hulkescape/vo/*.wav + info.json"""
import os, sys, json
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
T = f'{ROOT}/workspace_ofbrave/kokoro'
OUT = f'{ROOT}/workspace_hulkescape/vo'
BLEND = (('bm_george', 0.75), ('bm_daniel', 0.25))

LINES = {
    '1': [('Welcome to the hardest escape room in town.', 0.2), ('A small business website.', 0.0)],
    '2': [('First, the door takes nine seconds to open.', 0.0)],
    '3': [('The phone number?', 0.15), ('Hidden at the very bottom.', 0.0)],
    '4': [('And the menu leads nowhere.', 0.0)],
    '5': [('Time’s up.', 0.2), ('She booked somewhere else.', 0.0)],
    '6': [('Hulk Marketing turns escape rooms into open doors.', 0.15), ('Fast pages.', 0.1), ('Clear menus.', 0.1), ('One tap to book.', 0.0)],
    '7': [('Is your website an escape room?', 0.2), ('Get your free audit.', 0.0)],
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
