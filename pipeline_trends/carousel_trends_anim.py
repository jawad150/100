"""Moving version of the BMHC "Wellness trends aren't new" carousel: the same layouts as carousel_trends.py, animated
through its put(..., key) hook. Each slide: 6 s, 30 fps, 1080x1350, silent (BMHC: no music by default).
python carousel_trends_anim.py <slide> [f0 f1]  -> workspace_trends/frames/s<slide>/0000.png ..
python carousel_trends_anim.py encode            -> reel/bmhc/sunnah_trends_carousel/slide_N.mp4 + swipe_preview.mp4"""
import os, sys, math, subprocess, importlib.util
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('ct', os.path.join(HERE, 'carousel_trends.py'))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)
FPS, DUR = 30, 6.0
NF = int(FPS * DUR)
FR = f'{C.WS}/frames'


def clamp(x):
    return max(0.0, min(1.0, x))


def e_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def e_inout(x):
    x = clamp(x)
    return 3 * x * x - 2 * x * x * x


def e_back(x, k=1.7):
    x = clamp(x)
    return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


# key -> (start, duration, kind)
S1 = {'tag': (0.10, .5, 'pop'), 'kicker': (0.25, .6, 'rise'), 'h_well': (0.35, .9, 'wipe'),
      'hero': (0.45, 1.0, 'hero'), 'hero_sh': (0.45, 1.0, 'fade'), 'h_trends': (0.85, .9, 'wipe'),
      'arent': (1.15, .6, 'rise'), 'cap_l': (2.0, .6, 'rise'), 'cap_r': (2.1, .6, 'rise'),
      'bars': (2.25, .6, 'wipe'), 'arrow': (2.35, .6, 'arrow')}
for i in range(4):
    S1[f'tile{i}'] = (1.25 + 0.13 * i, .8, 'slide')
    S1[f'tlab{i}'] = (1.75 + 0.13 * i, .5, 'pop')
ST = {'tag': (0.10, .5, 'pop'), 'count': (0.2, .6, 'fade'), 'k1': (0.3, .6, 'rise'), 'trend': (0.4, 1.0, 'wipe'),
      'photo': (0.55, 1.0, 'photo'), 'plab': (1.1, .5, 'pop'), 'strike': (1.45, .45, 'wipe'),
      'k2': (1.75, .6, 'rise'), 'name': (1.95, .7, 'pop'), 'quote': (2.4, .7, 'rise'), 'src': (2.65, .6, 'rise'),
      'habit': (3.0, .8, 'rise')}
S6 = {'tag': (0.10, .5, 'pop'), 'cta1': (0.3, .9, 'wipe'), 'cta2': (0.85, 1.0, 'wipe'), 'hero': (0.5, 1.0, 'hero'),
      'hero_sh': (0.5, 1.0, 'fade'), 'ask': (1.5, .7, 'rise'), 'save': (1.9, .6, 'save'), 'panel': (2.3, .8, 'rise'),
      'bars': (2.7, .7, 'wipe')}
T = 0.0
SCHED = S1


def anim(key):
    if key not in SCHED:
        return C.IDENT
    t0, d, kind = SCHED[key]
    x = (T - t0) / d
    idle = max(0.0, T - (t0 + d))
    if kind == 'rise':
        return dict(dy=(1 - e_out(x)) * 40, a=e_out(x))
    if kind == 'fade':
        return dict(a=e_out(x))
    if kind == 'pop':
        return dict(s=0.6 + 0.4 * e_back(x), a=e_out(x * 2))
    if kind == 'wipe':
        return dict(clip=e_inout(x), a=1.0 if x > 0 else 0.0)
    if kind == 'slide':
        return dict(dx=(1 - e_out(x)) * 340, a=e_out(x * 1.5), r=(1 - e_out(x)) * -4)
    if kind == 'hero':                                     # rise in, then a slow float
        return dict(dy=(1 - e_out(x)) * 160 - 7 * math.sin(2 * math.pi * idle / 3.2) * min(1, idle), a=e_out(x * 1.4))
    if kind == 'photo':                                    # rise in, then a slow Ken Burns push
        return dict(dy=(1 - e_out(x)) * 60, a=e_out(x), s=1.0 + 0.025 * e_inout(T / DUR))
    if kind == 'arrow':
        return dict(dx=(1 - e_out(x)) * -40 + 10 * math.sin(2 * math.pi * idle / 1.4) * min(1, idle * 2), a=e_out(x))
    if kind == 'save':                                     # pop, then a soft pulse
        p = 1 + 0.04 * math.sin(2 * math.pi * idle / 1.6) * min(1, idle)
        return dict(s=(0.6 + 0.4 * e_back(x)) * p, a=e_out(x * 2))
    return C.IDENT


C.A = anim
SCHEDS = {1: S1, 2: ST, 3: ST, 4: ST, 5: ST, 6: S6}


def render(n, f0=0, f1=NF):
    global T, SCHED
    SCHED = SCHEDS[n]
    os.makedirs(f'{FR}/s{n}', exist_ok=True)
    fn = C.SLIDES[n - 1]
    for f in range(f0, f1):
        T = f / FPS
        im = C.to8(C.finish(fn()))
        cv2.imwrite(f'{FR}/s{n}/{f:04d}.png', cv2.cvtColor(im, cv2.COLOR_RGB2BGR))
    print('rendered', n, f0, f1, flush=True)


def encode():
    outs = []
    for n in range(1, 7):
        o = f'{C.OUT}/slide_{n}.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{FR}/s{n}/%04d.png',
                        '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', o], check=True)
        outs.append(o)
    # swipe preview: 2.6 s of each slide's build, then slide left into the next
    ins, fl, last = [], [], None
    for o in outs:
        ins += ['-i', o]
    seg = 3.4
    for i in range(6):
        fl.append(f'[{i}:v]trim=0:{seg + 0.5},setpts=PTS-STARTPTS[v{i}]')
    prev = 'v0'
    for i in range(1, 6):
        off = i * seg - 0.0
        fl.append(f'[{prev}][v{i}]xfade=transition=slideleft:duration=0.5:offset={off:.2f}[x{i}]')
        prev = f'x{i}'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fl), '-map', f'[{prev}]',
                    '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', f'{C.OUT}/swipe_preview.mp4'], check=True)
    print('encoded')


if __name__ == '__main__':
    if sys.argv[1] == 'encode':
        encode()
    else:
        n = int(sys.argv[1])
        a = [int(x) for x in sys.argv[2:4]] or [0, NF]
        render(n, *a)
