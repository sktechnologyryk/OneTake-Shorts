"""Original texture art for the Falkirk Wheel episode: mouths, tartan, piano keys, signage.
Everything is drawn procedurally with Pillow. Writes parts/*.png and parts.json."""
import json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'parts')
SS = 4
ink = (58, 22, 18, 255)
inside = (70, 16, 22, 255)
tongue = (214, 92, 96, 255)
teeth = (255, 250, 240, 255)


def canvas(w=512, h=308):
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def done(im, name, w=512, h=308):
    im = im.resize((w, h), Image.LANCZOS)
    im.save(os.path.join(OUT, name + '.png'))
    return name, w / h


def P(*pts):
    return [(x * SS, y * SS) for x, y in pts]


def curve(d, pts, width):
    d.line(P(*pts), fill=ink, width=width * SS, joint='curve')
    for x, y in (pts[0], pts[-1]):
        r = width * SS / 2
        d.ellipse((x * SS - r, y * SS - r, x * SS + r, y * SS + r), fill=ink)


def arc_pts(cx, cy, rx, ry, a0, a1, n=40):
    import math
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def mouths():
    out = []
    # smile: closed, upturned
    im, d = canvas(); curve(d, arc_pts(256, 70, 150, 120, 25, 155), 20); out.append(done(im, 'm_smile'))
    # grin: open D with top teeth
    im, d = canvas()
    shape = P(*arc_pts(256, 70, 170, 190, 0, 180)) + P((86, 70))
    d.polygon(shape, fill=inside)
    d.ellipse(P((170, 170), (340, 290)), fill=tongue)
    d.polygon(P((96, 70), (416, 70), (404, 118), (108, 118)), fill=teeth)
    d.polygon(shape, fill=None)
    im2 = Image.new('RGBA', im.size, (0, 0, 0, 0)); d2 = ImageDraw.Draw(im2)
    d2.polygon(shape, fill=(255, 255, 255, 255))
    mask = im2.split()[3]
    tmp = Image.new('RGBA', im.size, (0, 0, 0, 0)); tmp.paste(im, (0, 0), mask); im = tmp; d = ImageDraw.Draw(im)
    d.line(shape + [shape[0]], fill=ink, width=16 * SS, joint='curve')
    out.append(done(im, 'm_grin'))
    # open (talking 'ah')
    im, d = canvas()
    d.ellipse(P((150, 40), (362, 270)), fill=inside, outline=ink, width=15 * SS)
    d.chord(P((190, 160), (322, 300)), 180, 360, fill=tongue)
    d.ellipse(P((150, 40), (362, 270)), outline=ink, width=15 * SS)
    d.chord(P((150, 40), (362, 270)), 222, 318, fill=teeth)
    d.ellipse(P((150, 40), (362, 270)), outline=ink, width=15 * SS)
    out.append(done(im, 'm_open'))
    # talk mid ('eh')
    im, d = canvas()
    d.rounded_rectangle(P((130, 90), (382, 210)), radius=60 * SS, fill=inside, outline=ink, width=15 * SS)
    d.rectangle(P((170, 100), (342, 126)), fill=teeth)
    d.rounded_rectangle(P((130, 90), (382, 210)), radius=60 * SS, outline=ink, width=15 * SS)
    out.append(done(im, 'm_eh'))
    # O: shock
    im, d = canvas()
    d.ellipse(P((196, 60), (316, 250)), fill=inside, outline=ink, width=15 * SS)
    d.ellipse(P((220, 180), (292, 240)), fill=tongue)
    d.ellipse(P((196, 60), (316, 250)), outline=ink, width=15 * SS)
    out.append(done(im, 'm_o'))
    # frown
    im, d = canvas(); curve(d, arc_pts(256, 250, 130, 120, 205, 335), 20); out.append(done(im, 'm_frown'))
    # flat (deadpan)
    im, d = canvas(); curve(d, [(170, 158), (256, 152), (342, 160)], 20); out.append(done(im, 'm_flat'))
    # smirk
    im, d = canvas(); curve(d, [(150, 160), (240, 170), (320, 150), (380, 100)], 20); out.append(done(im, 'm_smirk'))
    # grit (effort): clenched teeth
    im, d = canvas()
    d.rounded_rectangle(P((120, 90), (392, 220)), radius=40 * SS, fill=teeth, outline=ink, width=15 * SS)
    for x in (188, 256, 324):
        d.line(P((x, 96), (x, 214)), fill=(150, 140, 140, 255), width=6 * SS)
    d.line(P((126, 155), (386, 155)), fill=(150, 140, 140, 255), width=6 * SS)
    d.rounded_rectangle(P((120, 90), (392, 220)), radius=40 * SS, outline=ink, width=15 * SS)
    out.append(done(im, 'm_grit'))
    return out


def tartan():
    w = 256
    im = Image.new('RGBA', (w, w), (172, 38, 40, 255))
    d = ImageDraw.Draw(im)
    for c, step, wid, off in [((30, 40, 70, 150), 64, 22, 10), ((20, 70, 50, 120), 64, 10, 44), ((240, 200, 70, 210), 64, 3, 30)]:
        for x in range(-w, 2 * w, step):
            d.rectangle((x + off, 0, x + off + wid, w), fill=c)
            d.rectangle((0, x + off, w, x + off + wid), fill=c)
    base = Image.new('RGBA', (w, w), (172, 38, 40, 255))
    im = Image.alpha_composite(base, im)
    # round alpha so the panel reads as a cap crown
    m = Image.new('L', (w, w), 0); ImageDraw.Draw(m).ellipse((4, 4, w - 4, w - 4), fill=255)
    im.putalpha(m)
    im.save(os.path.join(OUT, 'tartan.png'))
    return 'tartan', 1.0


def keys():
    w, h = 1024, 160
    im = Image.new('RGBA', (w, h), (250, 246, 236, 255))
    d = ImageDraw.Draw(im)
    n = 36
    kw = w / n
    for i in range(n + 1):
        d.line((i * kw, 0, i * kw, h), fill=(90, 80, 70, 255), width=3)
    for i in range(n):
        if i % 7 in (0, 1, 3, 4, 5):
            d.rectangle((i * kw + kw * .62, 0, i * kw + kw * 1.38, h * .62), fill=(25, 20, 24, 255))
    im.save(os.path.join(OUT, 'keys.png'))
    return 'keys', w / h


def sign():
    w, h = 900, 220
    im = Image.new('RGBA', (w, h), (28, 58, 74, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((8, 8, w - 8, h - 8), outline=(246, 196, 80, 255), width=8)
    f = ImageFont.truetype(os.path.join(HERE, 'Poppins-ExtraBold.ttf'), 104)
    t = 'WHEEL CONTROL'
    x0, y0, x1, y1 = f.getbbox(t)
    d.text(((w - (x1 - x0)) / 2 - x0, (h - (y1 - y0)) / 2 - y0), t, font=f, fill=(255, 238, 200, 255))
    im.save(os.path.join(OUT, 'sign.png'))
    return 'sign', w / h


def gauge():
    w, h = 160, 640
    im = Image.new('RGBA', (w, h), (240, 236, 226, 255))
    d = ImageDraw.Draw(im)
    for i in range(0, h, 40):
        d.rectangle((0, i, w if i % 160 == 0 else w * .55, i + 8), fill=(40, 40, 48, 255))
    d.rectangle((0, h // 2 - 14, w, h // 2 + 14), fill=(214, 40, 40, 255))
    im.save(os.path.join(OUT, 'gauge.png'))
    return 'gauge', w / h


def plaque():
    w, h = 760, 150
    im = Image.new('RGBA', (w, h), (64, 52, 40, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((6, 6, w - 6, h - 6), outline=(226, 180, 90, 255), width=6)
    f = ImageFont.truetype(os.path.join(HERE, 'Poppins-ExtraBold.ttf'), 84)
    x0, y0, x1, y1 = f.getbbox('ARCHIMEDES')
    d.text(((w - (x1 - x0)) / 2 - x0, (h - (y1 - y0)) / 2 - y0), 'ARCHIMEDES', font=f, fill=(240, 205, 120, 255))
    im.save(os.path.join(OUT, 'plaque.png'))
    return 'plaque', w / h


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    items = mouths() + [tartan(), keys(), sign(), gauge(), plaque()]
    json.dump({'@' + k: r for k, r in items}, open(os.path.join(HERE, 'parts.json'), 'w'), indent=1)
    print(len(items), 'textures')
