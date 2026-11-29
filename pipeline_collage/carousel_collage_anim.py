"""Moving version of the BMHC "Mosque visit: Do's vs Don'ts" carousel: the layouts of carousel_collage.py animated
through the shared put(..., key) hook, with the silver VS beads wobbling (Blender turntable frames).
Each slide: 6 s, 30 fps, 1080x1350, silent (BMHC: no music by default).
python carousel_collage_anim.py <slide> [f0 f1]  -> workspace_collage/frames/s<slide>/0000.png ..
python carousel_collage_anim.py encode            -> reel/bmhc/mosque_visit_dos_donts/slide_N.mp4 + swipe_preview.mp4"""
import os, sys, math, subprocess, importlib.util
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('cc', os.path.join(HERE, 'carousel_collage.py'))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)
FPS, DUR = 30, 6.0
NF = int(FPS * DUR)
FR = f'{C.WS}/frames'
CT = C.CT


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
S1 = {'tag': (0.1, .5, 'pop'), 'handle': (0.2, .6, 'fade'), 'h1': (0.3, .9, 'wipe'), 'dos': (0.9, .6, 'pop'),
      'donts': (1.1, .6, 'pop'), 'beadV': (1.3, .8, 'drop'), 'beadS': (1.45, .8, 'drop'),
      'cardL': (0.55, 1.0, 'slideL'), 'polL': (1.5, .6, 'pop'), 'cardR': (0.8, 1.0, 'slideR'), 'bars': (1.9, .7, 'wipe')}
ST = {'tag': (0.1, .5, 'pop'), 'handle': (0.2, .6, 'fade'), 'num': (0.25, .6, 'rise'), 'title': (0.35, .9, 'wipe'),
      'beadV': (0.9, .8, 'drop'), 'beadS': (1.05, .8, 'drop'), 'cardA': (0.6, 1.0, 'slideL'), 'tapeA': (1.45, .5, 'pop'),
      'cardB': (1.3, 1.0, 'slideR'), 'tapeB': (2.15, .5, 'pop'), 'whyk': (2.4, .6, 'rise'), 'why': (2.55, .7, 'rise'),
      'bars': (2.8, .7, 'wipe')}
S6 = {'tag': (0.1, .5, 'pop'), 'handle': (0.2, .6, 'fade'), 'h1': (0.3, .9, 'wipe'), 'sub': (0.9, .7, 'rise'),
      'pol0': (1.0, .8, 'drop'), 'pol1': (1.2, .8, 'drop'), 'pol2': (1.4, .8, 'drop'), 'cta': (2.1, .6, 'save'),
      'logo': (2.5, .9, 'rise'), 'addr': (2.8, .7, 'rise')}
T = 0.0
SCHED = S1


def anim(key):
    if key not in SCHED:
        return C.CT.IDENT
    t0, d, kind = SCHED[key]
    x = (T - t0) / d
    idle = max(0.0, T - (t0 + d))
    if kind == 'rise':
        return dict(dy=(1 - e_out(x)) * 40, a=e_out(x))
    if kind == 'fade':
        return dict(a=e_out(x))
    if kind == 'pop':
        return dict(s=0.55 + 0.45 * e_back(x), a=e_out(x * 2))
    if kind == 'wipe':
        return dict(clip=e_inout(x), a=1.0 if x > 0 else 0.0)
    if kind in ('slideL', 'slideR'):                       # cards slide in with a twist, then breathe a little
        sg = -1 if kind == 'slideL' else 1
        return dict(dx=sg * (1 - e_out(x)) * 760, r=sg * (1 - e_out(x)) * 10, a=e_out(x * 1.6),
                    dy=2.5 * math.sin(2 * math.pi * idle / 3.0) * min(1, idle))
    if kind == 'drop':                                     # dropped onto the page, small bounce
        return dict(dy=-(1 - e_back(x, 2.2)) * 300, a=e_out(x * 2.5))
    if kind == 'save':
        p = 1 + 0.04 * math.sin(2 * math.pi * idle / 1.6) * min(1, idle)
        return dict(s=(0.55 + 0.45 * e_back(x)) * p, a=e_out(x * 2))
    return C.CT.IDENT


CT.A = anim
SCHEDS = {1: S1, 2: ST, 3: ST, 4: ST, 5: ST, 6: S6}


def render(n, f0=0, f1=NF):
    global T, SCHED
    SCHED = SCHEDS[n]
    os.makedirs(f'{FR}/s{n}', exist_ok=True)
    fn = C.SLIDES[n - 1]
    for f in range(f0, f1):
        T = f / FPS
        C.BEAD_FRAME.update({'V': f, 'S': f + 17})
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
