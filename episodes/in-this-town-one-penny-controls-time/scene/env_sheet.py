"""Environment + props design sheet, rendered with the film's own engine and set -> ../art/environment_props.png"""
from test_world import *
from PIL import ImageDraw, ImageFont

W = 480
if __name__ == '__main__':
    e = Engine(W)
    st = static()
    b = Batch(); wheel(b, 0.); boat(b, 0, 0, 22, 1.); piano(b, 0, .36, 17.4, pi / 2)
    kettles(b, 1., [1] * 8); bust(b, 1.)
    dy = b.freeze()
    panels = [
        ('FALKIRK WHEEL - 35 m, lifts 24 m', (V(40, 20, 46), V(0, 12, 0), 50), 30),
        ('LOWER BASIN + JETTY + ARCHIMEDES BUST', (V(16, 5, 30), V(0, 1.5, 14), 55), 14),
        ('GONDOLA + LEVELLING GEAR TRAIN', (V(-9, 9, 26), V(0, 6, 13.6), 50), 12),
        ('AQUEDUCT + CONTROL BOOTH', (V(19, 32, -4), V(5, 25.5, -17), 46), 12),
        ('PROPS: NARROWBOAT + GRAND PIANO', (V(6.5, 3, 24.5), V(0, 1, 18.5), 45), 8),
        ('PROPS: 8 KETTLES + CONTROL CONSOLE', (V(7.3, 28.2, -8.5), V(7.3, 26.0, -17.4), 58), 6),
    ]
    H = e.H
    out = Image.new('RGB', (W * 3, H * 2 + 90), (24, 26, 34))
    font = ImageFont.truetype(os.path.join(HERE, 'Poppins-ExtraBold.ttf'), 22)
    big = ImageFont.truetype(os.path.join(HERE, 'Poppins-ExtraBold.ttf'), 40)
    d = ImageDraw.Draw(out)
    d.text((20, 18), 'ENVIRONMENT + PROPS  -  The Falkirk Wheel (one-take set)', font=big, fill=(255, 214, 90))
    for i, (label, cam, rad) in enumerate(panels):
        s = dict(STYLE); s['rad'] = rad
        px = e.render(st, dy, cam, s, 1., '', 0)
        x, y = i % 3 * W, 90 + i // 3 * H
        out.paste(Image.frombytes('RGBA', (e.W, e.H), px).convert('RGB'), (x, y))
        d.rectangle((x, y, x + W, y + 40), fill=(0, 0, 0))
        d.text((x + 12, y + 6), label, font=font, fill=(255, 255, 255))
    out.save(os.path.join(HERE, '..', 'art', 'environment_props.png'))
    print('ok', out.size)
