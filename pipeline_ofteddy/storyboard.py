"""Organic Fostering reel "Told by Teddy": scene stills + storyboard sheet for approval.
Inputs: workspace_ofteddy/img/s1..s6.png (ElevenLabs Seedream 5 Lite, teddy reference wired in, 106 credits each).
Outputs: reel/organic_fostering/told_by_teddy_scenes/scene_01..06.jpg (1080x1920) + storyboard.jpg"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
WS = f'{ROOT}/workspace_ofteddy/img'
OUT = f'{ROOT}/reel/organic_fostering/told_by_teddy_scenes'
FONT = f'{ROOT}/workspace_sol/fonts/Nunito-{{}}.ttf'
PLUM, MAG, ORANGE, PEACH, BLUSH = (91, 23, 79), (183, 0, 110), (255, 100, 17), (255, 212, 186), (246, 234, 243)

SCENES = [
    ('Packed', "I've moved house three times. I'm very good at being packed."),
    ('A new bed', 'This house smelled of toast.'),
    ('Bath time', 'They gave me a bath. Rude. But nice.'),
    ('A place at the table', 'Somebody laid a place for me too.'),
    ('On the wall', "I don't get packed any more."),
    ('Unpacked', 'Every child deserves somewhere to unpack.'),
]


def F(w, s):
    return ImageFont.truetype(FONT.format(w), s)


def wrap(t, f, mw):
    out, cur = [], ''
    for w in t.split():
        nxt = (cur + ' ' + w).strip()
        if f.getlength(nxt) <= mw:
            cur = nxt
        else:
            out.append(cur)
            cur = w
    return out + [cur]


def main():
    os.makedirs(OUT, exist_ok=True)
    thumbs = []
    for i, (title, line) in enumerate(SCENES, 1):
        im = Image.open(f'{WS}/s{i}.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)
        im.save(f'{OUT}/scene_{i:02d}.jpg', quality=92)
        thumbs.append((im.resize((360, 640), Image.LANCZOS), title, line))
    cw, ch, pad = 360, 640, 36
    cap = 150
    sheet = Image.new('RGB', (pad + 3 * (cw + pad), 150 + 2 * (ch + cap + pad)), BLUSH)
    d = ImageDraw.Draw(sheet)
    d.text((pad, 40), 'Told by Teddy: scenes for approval', font=F(900, 46), fill=PLUM)
    d.text((pad, 98), 'Organic Fostering reel, 9:16. The teddy narrates every scene.', font=F(600, 24), fill=MAG)
    for k, (t, title, line) in enumerate(thumbs):
        r, c = divmod(k, 3)
        x, y = pad + c * (cw + pad), 150 + r * (ch + cap + pad)
        sheet.paste(t, (x, y))
        d.rounded_rectangle([x + 12, y + 12, x + 60, y + 52], radius=12, fill=ORANGE)
        d.text((x + 36, y + 32), str(k + 1), font=F(900, 26), fill='white', anchor='mm')
        d.text((x, y + ch + 12), title.upper(), font=F(800, 20), fill=MAG)
        yy = y + ch + 42
        for ln in wrap(f'“{line}”', F(700, 22), cw):
            d.text((x, yy), ln, font=F(700, 22), fill=PLUM)
            yy += 30
    sheet.save(f'{OUT}/storyboard.jpg', quality=90)
    print('wrote', OUT)


if __name__ == '__main__':
    main()
