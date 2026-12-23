"""Voiceover for Organic Fostering "The Shopping List": a bright, friendly British female narrator
(Kokoro TTS, Apache 2.0, Isabella and Lily). Phrases with hand-set pauses. -> workspace_oflist/vo/*.wav + info.json"""
import os, sys, json
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
T = f'{ROOT}/workspace_ofbrave/kokoro'
OUT = f'{ROOT}/workspace_oflist/vo'
BLEND = (('bf_isabella', 0.7), ('bf_lily', 0.3))

LINES = {
    '1': [('You can tell a lot about a home', 0.05), ('from its shopping list.', 0.0)],
    '2': [('In the first week, it’s the basics.', 0.3), ('And lots of questions.', 0.0)],
    '3': [('Then it starts to fill up', 0.05), ('with their favourite things.', 0.0)],
    '4': [('Then come the moments', 0.05), ('you’ll never forget.', 0.0)],
    '5': [('And one day,', 0.25), ('they add something to the list themselves.', 0.0)],
    '6': [('Foster carers are needed in Birmingham.', 0.3), ('You don’t need to be a parent.', 0.2), ('We give you full training and twenty-four seven support.', 0.0)],
    '7': [('Start your enquiry.', 0.25), ('It carries no obligation.', 0.0)],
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
    speed = float(sys.argv[1]) if len(sys.argv) > 1 else 0.95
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
