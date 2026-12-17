"""Character turnarounds and expression sheets rendered from the SAME rigs used in the film.
Usage: python sheets.py  -> ../art/*.png"""
import sys
from actors import *

OUTDIR = os.path.join(HERE, '..', 'art')
FONT = os.path.join(HERE, 'Poppins-ExtraBold.ttf')
STYLE = dict(day=.9, fog=(.86, .78, .7), mist=.0, sun=(.5, .8, .55), amb=(.62, .63, .72), key=(.95, .8, .62),
             rad=4., L0=(0, 3, 4), C0=(.25, .2, .15), L1=(0, 0, 0), C1=(0, 0, 0), L2=(0, 0, 0), C2=(0, 0, 0), bank=0., motion=0.)


def stage():
    b = Batch()
    b.q(0, -.05, 0, 12, .1, 12, 'C9B8A2')
    b.q(0, 3, -4, 12, 6, .2, 'E8DCCB')
    return b.freeze()


def shot(e, who, yaw, expr='grin', act='idle', gaze=(0, 0), head_only=False, t=1.3, talk=0.):
    b = Batch()
    actor(b, who, t, 0, 0, 0, yaw, act, expr, gaze, .9, talk)
    dy = b.freeze()
    hh = head_height(who)
    if head_only:
        cam = (V(0, hh + .02, 2.25 * (1.12 if who == 'H' else 1)), V(0, hh - .04, 0), 26)
    else:
        cam = (V(0, 1.15, 5.6), V(0, 1.02, 0), 30)
    px = e.render(stage(), dy, cam, STYLE, t, '', 0)
    return Image.frombytes('RGBA', (e.W, e.H), px).convert('RGB')


def label(im, text, size=34):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, size)
    d.text((im.width // 2, im.height - 16), text, font=f, fill='white', anchor='ms', stroke_width=5, stroke_fill='#1b1420')
    return im


EXPR_SETS = {
    'A': [('grin', 'CURIOSITY / GRIN', (0, 0)), ('smug', 'SMUG', (.6, .2)), ('worried', 'CONCERN', (-.4, -.2)),
          ('determined', 'EFFORT', (0, 0)), ('shock', 'SURPRISE', (0, .3)), ('joy', 'RELIEF / JOY', (0, 0)),
          ('deadpan', 'DEADPAN', (.8, 0)), ('focus', 'FOCUS', (0, -.5))],
    'H': [('determined', 'DETERMINED', (0, 0)), ('sheepish', 'SHEEPISH', (-.5, -.4)), ('shock', 'SHOCK', (0, .3)), ('panic', 'PANIC', (.4, .2)),
          ('smug', 'SMUG', (.6, .2)), ('proud', 'PROUD', (0, 0)), ('deadpan', 'DEADPAN', (.8, 0)), ('squish', 'SQUISHED', (0, 0))],
    'G': [('sleep', 'ASLEEP', (0, 0)), ('snore', 'SNORING', (0, 0)), ('smile', 'SMILE', (0, 0)), ('deadpan', 'DEADPAN', (.8, 0))],
}


def sheet(who, name, ids):
    e = Engine(540)
    views = [(0, 'FRONT'), (pi / 4.5, '3/4'), (pi / 2, 'SIDE'), (pi, 'BACK')]
    tiles = [label(shot(e, who, y).crop((40, 90, 500, 960)), l) for y, l in views]
    W = sum(t.width for t in tiles)
    out = Image.new('RGB', (W, tiles[0].height + 150), '#1b1420')
    for i, t in enumerate(tiles):
        out.paste(t, (i * t.width, 110))
    d = ImageDraw.Draw(out)
    d.text((24, 18), name.upper() + ' — TURNAROUND', font=ImageFont.truetype(FONT, 52), fill='#F6B13C')
    d.text((24, out.height - 30), 'Identifiers: ' + ids + '   •   scale: adult 1.9 m, kid 1.35 m   •   rig: actors.py', font=ImageFont.truetype(FONT, 24), fill='white', anchor='ls')
    out.save(os.path.join(OUTDIR, name.lower() + '_turnaround.png'))
    if who not in EXPR_SETS:
        return
    # expressions
    exprs = EXPR_SETS.get(who, EXPR_SETS['A'])
    tiles = []
    for ex, lab, g in exprs:
        tiles.append(label(shot(e, who, 0, ex, 'idle', g, True).crop((0, 230, 540, 770)).resize((360, 360)), lab, 26))
    out = Image.new('RGB', (360 * 4, 360 * ((len(tiles) + 3) // 4) + 100), '#1b1420')
    for i, t in enumerate(tiles):
        out.paste(t, (i % 4 * 360, 100 + i // 4 * 360))
    ImageDraw.Draw(out).text((24, 18), name.upper() + ' — EXPRESSIONS', font=ImageFont.truetype(FONT, 52), fill='#F6B13C')
    out.save(os.path.join(OUTDIR, name.lower() + '_expressions.png'))


if __name__ == '__main__':
    os.makedirs(OUTDIR, exist_ok=True)
    sheet('H', 'Hero', 'messy brown hair with front swoop + freckles; orange hoodie with white clock icon, jeans, red sneakers')
    sheet('G', 'Grandpa', 'Angus rig: tartan cap, grey beard; mustard cardigan, grey trousers')
    sheet('K', 'Baker', 'Nell rig: round glasses, curls; white baker hat + apron')
    sheet('D', 'Driver', 'Nell rig variant: navy cap with gold band, navy uniform, red tie')
    print('ok')
