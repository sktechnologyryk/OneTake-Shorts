"""Original texture art for the Penny Clock episode: mouths, tartan, clock dial, penny, signs.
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


FONT = os.path.join(HERE, 'Poppins-ExtraBold.ttf')


def text_card(name, text, w, h, bg, fg, border=None, size=None, rounded=0):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=rounded, fill=bg)
    if border:
        d.rounded_rectangle((8, 8, w - 9, h - 9), radius=max(0, rounded - 8), outline=border, width=8)
    lines = text.split('\n')
    size = size or int(h * .62 / len(lines))
    f = ImageFont.truetype(FONT, size)
    tot = len(lines) * size * 1.08
    for i, t in enumerate(lines):
        x0, y0, x1, y1 = f.getbbox(t)
        d.text(((w - (x1 - x0)) / 2 - x0, (h - tot) / 2 + i * size * 1.08 + (size - (y1 - y0)) / 2 - y0 + size * .06), t, font=f, fill=fg)
    im.save(os.path.join(OUT, name + '.png'))
    return name, w / h


def clockface():
    """Original tower dial: cream face, gold ring, Roman numerals, minute ticks (hands are 3D)."""
    import math
    w = 1024; c = w / 2
    im = Image.new('RGBA', (w * 2, w * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); S2 = 2
    d.ellipse((0, 0, 2 * w - 1, 2 * w - 1), fill=(214, 168, 72, 255))
    d.ellipse((40, 40, 2 * w - 41, 2 * w - 41), fill=(40, 36, 44, 255))
    d.ellipse((70, 70, 2 * w - 71, 2 * w - 71), fill=(250, 244, 226, 255))
    for i in range(60):
        a = math.radians(i * 6)
        r0, r1 = (820 if i % 5 else 760), 900
        wd = 20 if i % 5 == 0 else 8
        d.line((c * S2 + r0 * math.sin(a), c * S2 - r0 * math.cos(a), c * S2 + r1 * math.sin(a), c * S2 - r1 * math.cos(a)), fill=(30, 28, 36, 255), width=wd)
    f = ImageFont.truetype(FONT, 150)
    for i, t in enumerate(['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI']):
        a = math.radians(i * 30); r = 630
        x0, y0, x1, y1 = f.getbbox(t)
        d.text((c * S2 + r * math.sin(a) - (x1 + x0) / 2, c * S2 - r * math.cos(a) - (y1 + y0) / 2), t, font=f, fill=(30, 28, 36, 255))
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        d.ellipse((c * S2 + 330 * math.sin(a) - 26, c * S2 - 330 * math.cos(a) - 26, c * S2 + 330 * math.sin(a) + 26, c * S2 - 330 * math.cos(a) + 26), fill=(214, 168, 72, 255))
    im = im.resize((w, w), Image.LANCZOS)
    im.save(os.path.join(OUT, 'dial.png'))
    return 'dial', 1.0


def penny():
    """Original old-style penny face: copper disc, rim, ONE PENNY and a little clock tower emblem."""
    import math
    w = 512
    im = Image.new('RGBA', (w * 2, w * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 2 * w - 1, 2 * w - 1), fill=(150, 78, 40, 255))
    d.ellipse((40, 40, 2 * w - 41, 2 * w - 41), fill=(196, 110, 58, 255))
    d.ellipse((70, 70, 2 * w - 71, 2 * w - 71), outline=(150, 78, 40, 255), width=10)
    # tower emblem
    cx = w
    d.rectangle((cx - 90, 380, cx + 90, 760), fill=(150, 78, 40, 255))
    d.polygon([(cx - 110, 380), (cx + 110, 380), (cx, 220)], fill=(150, 78, 40, 255))
    d.ellipse((cx - 62, 430, cx + 62, 554), fill=(232, 160, 98, 255))
    d.line((cx, 492, cx, 448), fill=(150, 78, 40, 255), width=12); d.line((cx, 492, cx + 34, 500), fill=(150, 78, 40, 255), width=12)
    f = ImageFont.truetype(FONT, 120)
    for t, y in (('ONE', 790), ('PENNY', 890)):
        x0, y0, x1, y1 = f.getbbox(t)
        d.text((cx - (x1 + x0) / 2, y - y0), t, font=f, fill=(150, 78, 40, 255))
    im = im.resize((w, w), Image.LANCZOS)
    im.save(os.path.join(OUT, 'penny.png'))
    return 'penny', 1.0


def hoodie_icon():
    w = 256
    im = Image.new('RGBA', (w, w), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, w - 10, w - 10), fill=(250, 248, 240, 255))
    d.ellipse((34, 34, w - 34, w - 34), fill=(240, 122, 34, 255))
    d.line((128, 128, 128, 62), fill=(250, 248, 240, 255), width=18); d.line((128, 128, 180, 150), fill=(250, 248, 240, 255), width=18)
    im.save(os.path.join(OUT, 'hoodie.png'))
    return 'hoodie', 1.0


def signs():
    out = [text_card('s_bakery', 'BAKERY', 900, 220, (122, 52, 40, 255), (255, 232, 190, 255), (240, 196, 110, 255)),
           text_card('s_open', 'OPEN', 420, 200, (40, 140, 70, 255), (255, 255, 255, 255), (255, 255, 255, 255), rounded=30),
           text_card('s_closed', 'CLOSED', 420, 200, (190, 40, 40, 255), (255, 255, 255, 255), (255, 255, 255, 255), rounded=30),
           text_card('s_busstop', 'BUS STOP', 520, 200, (30, 90, 170, 255), (255, 255, 255, 255), rounded=30),
           text_card('s_bus', 'TOWN SQUARE', 900, 160, (20, 20, 26, 255), (255, 190, 40, 255)),
           text_card('s_tomorrow', 'TOMORROW', 600, 180, (250, 244, 226, 255), (190, 40, 40, 255), (190, 40, 40, 255), rounded=20),
           text_card('s_fact', 'GREAT CLOCK\nLONDON\n \n1 PENNY\n= +0.4 s\nA DAY', 700, 960, (64, 52, 40, 255), (240, 205, 120, 255), (226, 180, 90, 255)),
           text_card('s_plus', '+0.4 s', 520, 220, (0, 0, 0, 0), (255, 214, 60, 255)),
           text_card('s_year', '1 YEAR LATER', 900, 200, (0, 0, 0, 0), (255, 255, 255, 255))]
    for n in range(1, 11):
        out.append(text_card('n%d' % n, '%d' % n, 300, 300, (0, 0, 0, 0), (255, 214, 60, 255)))
    return out


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    items = mouths() + [tartan(), clockface(), penny(), hoodie_icon()] + signs()
    json.dump({'@' + k: r for k, r in items}, open(os.path.join(HERE, 'parts.json'), 'w'), indent=1)
    print(len(items), 'textures')
