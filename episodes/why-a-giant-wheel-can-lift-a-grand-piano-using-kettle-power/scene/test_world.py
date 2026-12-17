"""Quick look at the set from a few fixed viewpoints -> ../boards/_world_test.jpg"""
from world import *

STYLE = dict(day=.85, fog=(.9, .78, .66), mist=.0035, sun=(-.55, .5, .65), amb=(.5, .55, .7), key=(1.05, .84, .6),
             rad=30., L0=(0, 3, 4), C0=(.0, 0, 0), L1=(0, 0, 0), C1=(0, 0, 0), L2=(0, 0, 0), C2=(0, 0, 0), bank=0., motion=0.)
if __name__ == '__main__':
    e = Engine(360)
    st = static()
    th = float(sys.argv[1]) if len(sys.argv) > 1 else .0
    b = Batch(); wheel(b, th); boat(b, 0, 0, 22, 1.); piano(b, 0, .36, 17.4, pi / 2)
    actor(b, 'A', 1, 1.2, .38, 18.6, -pi / 2, 'push', 'determined')
    actor(b, 'L', 1, 7.3, 24.9, -17.4, 0, 'mugwalkie', 'deadpan')
    kettles(b, 1., [1] * 8); bust(b, 1.)
    dy = b.freeze()
    cams = [(V(38, 22, 48), V(0, 12, 0), 50), (V(5, 2.4, 26), V(0, 1.2, 17), 50), (V(9, 27.5, -6), V(6, 25.8, -17), 50),
            (V(-20, 14, 34), V(0, 12.4, 13.9), 55), (V(14, 4, 20), V(0, 1, 10), 55), (V(4, 27, 8), V(0, 24, -12), 55)]
    out = Image.new('RGB', (360 * 3, 640 * 2))
    for i, c in enumerate(cams):
        s = dict(STYLE); s['rad'] = 30 if i in (0, 3) else 10
        px = e.render(st, dy, c, s, 1., '', 0)
        out.paste(Image.frombytes('RGBA', (e.W, e.H), px).convert('RGB'), (i % 3 * 360, i // 3 * 640))
    out.save(os.path.join(HERE, '..', 'boards', '_world_test.jpg'), quality=88)
    print('ok')
