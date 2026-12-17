"""Organic Fostering reel "Messages From The Future" - storyboard + style sheet for approval before Higgsfield.
Three 1920x1080 pages (storyboard 1-4, storyboard 5-8, style sheet) drawn in code; the phone inserts reuse the real
UI renders from ui_future.py. -> reel/organic_fostering/messages_from_the_future/storyboard_style_sheet.pdf + page PNGs"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
NUN = f'{ROOT}/workspace_sol/fonts/Nunito-{{}}.ttf'
LOGO = f'{ROOT}/workspace_three/web/logo.png'
BASE = f'{ROOT}/reel/organic_fostering/messages_from_the_future'
UI = f'{BASE}/ui'
W, H = 1920, 1080
PLUM, MAG, ORANGE, GREEN, PEACH, BLUSH = (91, 23, 79), (183, 0, 110), (255, 100, 17), (97, 168, 10), (255, 212, 186), (246, 234, 243)
INK = (40, 34, 44)
GREYT = (110, 104, 112)
BG = (250, 247, 243)


def N(w, s):
    return ImageFont.truetype(NUN.format(w), int(s))


def wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if font.getlength(t) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


def text_block(d, x, y, text, font, fill, maxw, lh=1.25):
    for ln in wrap(text, font, maxw):
        d.text((x, y), ln, font=font, fill=fill)
        y += font.size * lh
    return y


# ------------------------------------------------------------------ sketch frames (9:16 thumbnails, 270x480)
FW, FH = 270, 480


def frame_base(warm=True):
    im = Image.new('RGB', (FW, FH), (244, 232, 214) if warm else (60, 42, 54))
    return im, ImageDraw.Draw(im)


def sk_table(d, y, warm=True):
    d.rectangle([0, y, FW, FH], fill=(196, 150, 106) if warm else (110, 74, 60))
    for k in range(6):
        d.line([(0, y + 20 + k * 40), (FW, y + 24 + k * 40)], fill=(176, 130, 90) if warm else (96, 62, 50), width=2)


def sk_window(d, warm=True):
    d.rectangle([14, 30, 120, 230], fill=(255, 246, 220) if warm else (30, 26, 50), outline=(170, 150, 130) if warm else (90, 70, 90), width=6)
    d.line([(67, 30), (67, 230)], fill=(170, 150, 130) if warm else (90, 70, 90), width=5)


def sk_phone(d, cx, cy, w=70, h=130, glow=True, ang=0):
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=10, fill=(30, 30, 36))
    d.rounded_rectangle([cx - w / 2 + 5, cy - h / 2 + 5, cx + w / 2 - 5, cy + h / 2 - 5], radius=7, fill=(250, 232, 200) if glow else (60, 60, 70))


def sk_person(d, cx, top, scale=1.0, hair=(205, 205, 210), top_col=(240, 232, 216), face=(236, 196, 168)):
    s = scale
    d.ellipse([cx - 120 * s, top + 130 * s, cx + 120 * s, top + 380 * s], fill=top_col)           # shoulders
    d.ellipse([cx - 55 * s, top, cx + 55 * s, top + 130 * s], fill=face)                          # head
    d.chord([cx - 62 * s, top - 8 * s, cx + 62 * s, top + 100 * s], 180, 360, fill=hair)        # hair
    d.rectangle([cx - 62 * s, top + 40 * s, cx - 48 * s, top + 100 * s], fill=hair)
    d.rectangle([cx + 48 * s, top + 40 * s, cx + 62 * s, top + 100 * s], fill=hair)
    d.arc([cx - 22 * s, top + 70 * s, cx + 22 * s, top + 100 * s], 20, 160, fill=(150, 80, 70), width=3)   # smile


def sk_arrow_push(d):
    for k, a in enumerate((0.2, 0.5)):
        x0, y0, x1, y1 = FW * a / 2, FH * a / 2, FW - FW * a / 2, FH - FH * a / 2
        d.rectangle([x0, y0, x1, y1], outline=(255, 80, 60), width=2)
    d.line([(20, 20), (60, 60)], fill=(255, 80, 60), width=3)
    d.polygon([(60, 60), (46, 56), (56, 46)], fill=(255, 80, 60))


def ui_thumb(name):
    return Image.open(f'{UI}/{name}.png').convert('RGB').resize((FW, FH), Image.LANCZOS)


def f1():
    im, d = frame_base(True)
    sk_window(d)
    sk_table(d, 280)
    d.ellipse([170, 300, 240, 340], fill=(250, 250, 246))     # mug
    d.ellipse([180, 306, 230, 334], fill=(160, 110, 70))
    sk_phone(d, 120, 360, 90, 60)
    for k in range(8):                                           # sunbeam
        d.line([(110 + k * 8, 60), (40 + k * 30, 470)], fill=(255, 240, 200), width=2)
    sk_arrow_push(d)
    return im


def f3():
    im, d = frame_base(True)
    sk_window(d)
    sk_table(d, 330)
    d.ellipse([60, 260, 210, 330], fill=(236, 196, 168))         # hand
    sk_phone(d, 140, 250, 70, 120)
    d.line([(200, 380), (200, 300)], fill=(255, 80, 60), width=3)
    d.polygon([(200, 290), (192, 306), (208, 306)], fill=(255, 80, 60))
    return im


def f4():
    im, d = frame_base(True)
    sk_window(d)
    sk_person(d, 150, 110, 1.0)
    sk_phone(d, 150, 400, 60, 100)
    sk_arrow_push(d)
    return im


def f5():
    im = Image.blend(f4().convert('RGB'), f6().convert('RGB'), 0.5)
    d = ImageDraw.Draw(im)
    for y in range(0, FH, 9):
        d.line([(0, y), (FW, y)], fill=(255, 255, 255), width=1)
    d.rounded_rectangle([30, 190, FW - 30, 290], radius=14, fill=(20, 16, 24))
    d.text((FW / 2, 222), '2033', font=N(900, 34), fill=(255, 255, 255), anchor='mm')
    d.text((FW / 2, 262), '2026', font=N(900, 34), fill=PEACH, anchor='mm')
    d.polygon([(20, 40), (60, 20), (60, 60)], fill=(255, 255, 255))
    d.polygon([(55, 40), (95, 20), (95, 60)], fill=(255, 255, 255))
    return im


def f6():
    im, d = frame_base(False)
    sk_window(d, False)
    d.ellipse([200, 60, 260, 120], fill=(255, 200, 120))           # lamp
    sk_person(d, 140, 120, 1.0, hair=(130, 110, 100), top_col=(120, 120, 140))
    sk_table(d, 380, False)
    sk_phone(d, 140, 370, 60, 100, glow=True)
    return im


def f8():
    return ui_thumb('end_card')


PANELS = [
    dict(t='0–3s', shot='1 · Wide / close-up', img=f1, title='The phone lights up',
         action='A phone on a sunny kitchen table in 2033. The screen softly lights up.', cam='Slow push in, 35mm',
         text='“Messages from the future.”', sound='Phone buzz, birdsong, soft room tone'),
    dict(t='3–5s', shot='2 · Insert (phone screen)', img=lambda: ui_thumb('lock_2033_1'), title='Sam’s first message',
         action='Lock screen: Saturday 14 June 2033, 09:41. Notification from Sam pops in.', cam='Full-screen insert, gentle zoom',
         text='“Passed my driving test. You’re my first passenger.”', sound='Buzz'),
    dict(t='5–8s', shot='3 · Close-up hand + insert', img=f3, title='She picks it up',
         action='Her hand lifts the phone. Cut to the screen: two more messages arrive.', cam='Slight follow, 50mm',
         text='Uni offer (with a heart) · Sunday dinner', sound='Two buzzes, piano starts'),
    dict(t='8–12s', shot='4 · Medium close-up', img=f4, title='Her smile',
         action='She reads, smiles, eyes a little glassy, hand to her chest.', cam='Slow push in, 85mm',
         text='(no text, let the moment breathe)', sound='Soft piano'),
    dict(t='12–15s', shot='5 · Transition', img=f5, title='Rewind',
         action='The footage plays backwards with a VHS rewind look; the date spins from 2033 back to 2026.', cam='Reverse playback, tracking lines',
         text='“But it all started with one message…”', sound='Rewind whoosh, tape warble'),
    dict(t='15–18s', shot='6 · Medium shot', img=f6, title='2026: the first step',
         action='Same kitchen, evening. She is eight years younger, typing nervously, then presses send.', cam='Static, 50mm',
         text='(no text)', sound='Quiet room, clock tick'),
    dict(t='18–21s', shot='7 · Insert + close-up', img=lambda: ui_thumb('lock_2026'), title='The reply',
         action='Wednesday 9 December 2026, 21:14: “Organic Fostering: Thanks for your enquiry. We’ll call you tomorrow” with a heart. Cut to her relieved smile.',
         cam='Insert, then slow push in, 85mm', text='(the notification is the text)', sound='Soft chime, piano returns'),
    dict(t='21–25s', shot='8 · End card', img=f8, title='End card',
         action='OF logo, message and CTA on plum.', cam='Text animates in',
         text='“Fostering doesn’t end when they grow up. Start your enquiry. It carries no obligation.”', sound='Piano resolves, optional voiceover'),
]


def header(d, title, sub, page):
    d.rectangle([0, 0, W, 110], fill=PLUM)
    d.text((60, 55), title, font=N(900, 44), fill=(255, 255, 255), anchor='lm')
    d.text((W - 60, 40), 'ORGANIC FOSTERING  ·  MESSAGES FROM THE FUTURE', font=N(800, 20), fill=PEACH, anchor='ra')
    d.text((W - 60, 74), f'{sub}  ·  page {page} of 3', font=N(700, 20), fill=(240, 220, 236), anchor='ra')


def storyboard_page(panels, page):
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    header(d, 'Storyboard', '9:16 Reel · 25 seconds', page)
    cw = (W - 120) / 4
    for i, p in enumerate(panels):
        x = 60 + i * cw
        y = 150
        d.text((x, y), p['t'], font=N(900, 30), fill=MAG)
        d.text((x + 110, y + 6), p['shot'], font=N(700, 18), fill=GREYT)
        fr = p['img']()
        im.paste(fr, (int(x), y + 50))
        d.rectangle([x - 1, y + 49, x + FW, y + 50 + FH], outline=(200, 190, 196), width=2)
        ty = y + 50 + FH + 18
        d.text((x, ty), p['title'], font=N(900, 26), fill=INK)
        ty += 40
        lab = N(800, 15)
        body = N(600, 17)
        for k, v in (('ACTION', p['action']), ('CAMERA', p['cam']), ('ON SCREEN', p['text']), ('SOUND', p['sound'])):
            d.text((x, ty), k, font=lab, fill=MAG)
            ty = text_block(d, x, ty + 18, v, body, INK, cw - 40, 1.2) + 8
    d.text((60, H - 30), 'Frames 1, 3, 4, 5 and 6 are made in Higgsfield (no text on any phone screen). Phone screens and the end card are made in code with the exact words.',
           font=N(700, 18), fill=GREYT, anchor='lm')
    return im


def swatch(d, x, y, col, name, hexs):
    d.rounded_rectangle([x, y, x + 120, y + 90], radius=14, fill=col)
    d.text((x, y + 102), name, font=N(800, 18), fill=INK)
    d.text((x, y + 126), hexs, font=N(600, 16), fill=GREYT)


def style_page():
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    header(d, 'Style sheet', 'Look, character, rules', 3)
    # palettes
    d.text((60, 140), 'COLOUR', font=N(900, 24), fill=MAG)
    d.text((60, 178), '2033 · Saturday morning (warm, bright, hopeful)', font=N(800, 18), fill=INK)
    for i, (c, n_, hx) in enumerate([((246, 237, 224), 'Cream light', '#F6EDE0'), ((233, 184, 114), 'Honey sun', '#E9B872'),
                                      ((196, 150, 106), 'Oak table', '#C4966A'), ((150, 170, 130), 'Sage plant', '#96AA82')]):
        swatch(d, 60 + i * 140, 210, c, n_, hx)
    d.text((60, 380), '2026 · Wednesday evening (lamp-lit, quiet, nervous)', font=N(800, 18), fill=INK)
    for i, (c, n_, hx) in enumerate([((242, 166, 90), 'Lamp amber', '#F2A65A'), ((110, 74, 60), 'Dark oak', '#6E4A3C'),
                                      ((60, 42, 54), 'Plum shadow', '#3C2A36'), ((30, 26, 50), 'Night window', '#1E1A32')]):
        swatch(d, 60 + i * 140, 412, c, n_, hx)
    d.text((60, 582), 'Brand (screens and end card)', font=N(800, 18), fill=INK)
    for i, (c, n_, hx) in enumerate([(PLUM, 'Plum', '#5B174F'), (MAG, 'Magenta', '#B7006E'), (ORANGE, 'Orange', '#FF6411'), (PEACH, 'Peach', '#FFD4BA')]):
        swatch(d, 60 + i * 140, 614, c, n_, hx)
    # character + location
    x2 = 680
    d.text((x2, 140), 'CHARACTER', font=N(900, 24), fill=MAG)
    y = 180
    for k, v in [('Who', 'A foster carer. British, kind, warm, real (not glamorous).'),
                 ('2033', 'Early 60s. Short silver bob, laughter lines. Cream cable-knit jumper.'),
                 ('2026', 'About 8 years younger. Hair darker with a little grey. Soft grey cardigan.'),
                 ('Sam', 'Never shown. He exists only in the messages (no child on screen).')]:
        d.text((x2, y), k, font=N(900, 18), fill=INK)
        y = text_block(d, x2 + 90, y, v, N(600, 18), INK, 440) + 10
    d.text((x2, y + 20), 'LOCATION', font=N(900, 24), fill=MAG)
    y += 60
    for k, v in [('Set', 'The same family kitchen in both years: wooden table, window on the left, plant, mug of tea.'),
                 ('2033', 'Fresh flowers on the table, sunlight across it, dust in the light.'),
                 ('2026', 'Window dark, one warm lamp on the right, cup of tea going cold.')]:
        d.text((x2, y), k, font=N(900, 18), fill=INK)
        y = text_block(d, x2 + 90, y, v, N(600, 18), INK, 440) + 10
    # camera, light, grade
    d.text((x2, y + 20), 'CAMERA · LIGHT · GRADE', font=N(900, 24), fill=MAG)
    y += 60
    for v in ['Lenses: 35mm wide, 50mm medium, 85mm close-ups. f/2 to f/2.8, soft background.',
              'Moves: slow push-ins only. No fast or handheld moves.',
              '2033 light: morning sun from the left. 2026 light: lamp from the right, with a soft rim light.',
              'Grade: muted and warm, light 35mm film grain. Nothing over-sharp or plastic.']:
        y = text_block(d, x2, y, '•  ' + v, N(600, 18), INK, 540) + 6
    # screens + type + rules
    x3 = 1290
    d.text((x3, 140), 'PHONE SCREENS (made in code)', font=N(900, 24), fill=MAG)
    for i, n_ in enumerate(('lock_2033_3', 'lock_2026', 'end_card')):
        th = Image.open(f'{UI}/{n_}.png').convert('RGB').resize((170, 302), Image.LANCZOS)
        im.paste(th, (x3 + i * 190, 180))
    d = ImageDraw.Draw(im)
    d.text((x3, 506), 'TYPE', font=N(900, 24), fill=MAG)
    d.text((x3, 542), 'Nunito 900 · headlines', font=N(900, 26), fill=INK)
    d.text((x3, 578), 'Nunito 700 · captions and screens', font=N(700, 22), fill=INK)
    d.text((x3, 640), 'DO', font=N(900, 24), fill=GREEN)
    y = 676
    for v in ['Keep her face the same in every shot (one Soul/reference).', 'Keep phone screens blank in Higgsfield.',
              'Warm, hopeful, gentle pace.', 'Use OF wording: “Start your enquiry. It carries no obligation.”']:
        y = text_block(d, x3, y, '•  ' + v, N(600, 17), INK, 560) + 4
    d.text((x3, y + 14), 'DON’T', font=N(900, 24), fill=(200, 40, 40))
    y += 50
    for v in ['No text, logos or icons generated on phones.', 'No crying, no sad or alone children.',
              'No exclamation marks or em dashes in copy.']:
        y = text_block(d, x3, y, '•  ' + v, N(600, 17), INK, 560) + 4
    lg = Image.open(LOGO).convert('RGBA')
    lw = 180
    lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    im.paste(lg, (W - lw - 60, H - lg.height - 30), lg)
    return im


def main():
    pages = [storyboard_page(PANELS[:4], 1), storyboard_page(PANELS[4:], 2), style_page()]
    for i, p in enumerate(pages, 1):
        p.save(f'{BASE}/board_page_{i}.png')
    pages[0].save(f'{BASE}/storyboard_style_sheet.pdf', save_all=True, append_images=pages[1:], resolution=150)
    print('boards written')


if __name__ == '__main__':
    main()
