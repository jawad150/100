"""Voiceover for Organic Fostering "Questions on Cardboard" (Kokoro TTS, Apache 2.0, run locally).
Each person asks their own question in a voice that suits them; a warm narrator (Emma) answers, and reads the hook and
the close. One wav per line. -> workspace_ofsign/vo/*.wav + info.json"""
import os, sys, json
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
T = f'{ROOT}/workspace_ofbrave/kokoro'
OUT = f'{ROOT}/workspace_ofsign/vo'
NARR = (('bf_emma', 1.0),)
LINES = {
    'hook': (NARR, 1.0, 'We asked people what stops them from fostering.'),
    'q1': ((('bf_lily', 1.0),), 1.0, 'I rent. Can I still foster?'),
    'a1': (NARR, 1.0, 'Yes. You need a spare bedroom, not a mortgage.'),
    'q2': ((('bm_lewis', 0.7), ('bm_george', 0.3)), 1.0, 'I’m single. Is that OK?'),
    'a2': (NARR, 1.0, 'Yes. Lots of foster carers are single.'),
    'q3': ((('bf_alice', 0.6), ('bf_isabella', 0.4)), 0.98, 'Are we too old?'),
    'a3': (NARR, 1.0, 'No. Life experience is a big plus.'),
    'q4': ((('bf_isabella', 1.0),), 1.0, 'I have a job. Can I still foster?'),
    'a4': (NARR, 1.0, 'Often, yes. Let’s talk it through.'),
    'q5': ((('bm_daniel', 0.7), ('bm_fable', 0.3)), 0.98, 'Is there any help with the costs?'),
    'a5': (NARR, 0.98, 'Yes. Four hundred and thirty pounds eighty-eight a week, for each child in your care.'),
    'q6': (NARR, 1.0, 'Got a question too?'),
    'a6': (NARR, 1.0, 'Start your enquiry. It carries no obligation.'),
    'end': (NARR, 1.0, 'Every question has an answer. Ask us yours.'),
}


def tidy(a, sr):
    env = np.convolve(np.abs(a), np.ones(int(0.01 * sr)) / int(0.01 * sr), mode='same')
    nz = np.where(env > 0.004 * env.max())[0]
    a = a[max(0, nz[0] - int(0.03 * sr)): min(len(a), nz[-1] + int(0.14 * sr))]
    fi, fo = int(0.012 * sr), int(0.12 * sr)
    a[:fi] *= np.linspace(0, 1, fi)
    a[-fo:] *= np.linspace(1, 0, fo) ** 1.5
    return a


if __name__ == '__main__':
    k = Kokoro(f'{T}/kokoro-v1.0.onnx', f'{T}/voices-v1.0.bin')
    os.makedirs(OUT, exist_ok=True)
    info = {}
    for name, (blend, speed, text) in LINES.items():
        style = sum(k.get_voice_style(v) * w for v, w in blend).astype(np.float32)
        a, sr = k.create(text, voice=style, speed=speed, lang='en-gb', trim=False)
        a = tidy(np.asarray(a, np.float32), sr)
        a = a / max(1e-6, np.abs(a).max()) * 0.9
        sf.write(f'{OUT}/{name}.wav', a, sr)
        info[name] = round(len(a) / sr, 3)
        print(f'{name:5s} {info[name]:5.2f}s  {text}')
    json.dump({'sr': sr, 'dur': info}, open(f'{OUT}/info.json', 'w'), indent=1)
    print('total', round(sum(info.values()), 2))
