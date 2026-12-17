"""Timeline, performance and the single continuous camera for the Falkirk Wheel episode.
python flight.py STEP START END  -> ../boards/flight_START.jpg contact sheet"""
import wave
from math import radians
from world import *

words = json.load(open(os.path.join(HERE, 'words.json'), encoding='utf8'))
END = 53.2
N = round(END * 60)
with wave.open(os.path.join(HERE, '..', 'sound', 'voice.wav'), 'rb') as f:
    voice = np.frombuffer(f.readframes(f.getnframes()), '<i2').astype('f') / 32768.
    rate = f.getframerate()


def S(t, a, d):
    return smooth((t - a) / d)


def U(t, a, d):
    return lim((t - a) / d)


def talking(t, who):
    for g in words:
        if g['who'] == who and g['start'] - .05 < t < g['end'] + .05:
            v = voice[max(0, int((t - .015) * rate)):int((t + .035) * rate)]
            return lim(float(np.sqrt((v * v).mean())) * 5.5) if len(v) else 0.
    return 0.


# ---------------------------------------------------------------- choreography
def theta(t):
    f = U(t, 36.75, 10.6)
    return pi * (f * f * f * (f * (f * 6 - 15) + 10))


def boat_z(t):
    return 22 - 18 * S(t, 21.0, 4.7) - 18 * S(t, 47.55, 2.5)


def boat_pos(t):
    P = gondola_pos(theta(t), 0)
    return V(P[0], P[1] - .4, boat_z(t))


def piano_pos(t):
    if t < 3.0:
        f = S(t, .25, 2.75)
        return V(3.0 - 3.0 * f, .57 - .2 * f + .06 * sin(pi * f), 17.7)
    b = boat_pos(t)
    return b + V(0, .37, -4.3)


def angus(t):
    """position, yaw, action, expression, gaze, u, walk"""
    if t < 3.0:
        p = piano_pos(t)
        f = S(t, .25, 2.75)
        return V(p[0] + 1.15, .6 - .22 * f, 17.75), -pi / 2, 'push', 'determined' if t < 2.7 else 'grin', (-.2, .1), 0., (t - .25) / .55
    b = boat_pos(t)
    deck = b + V(.55 + .2 * S(t, 48.5, 1.0), .37, -2.45)
    if t < 4.0:
        f = S(t, 3.0, 1.0)
        p = mix(V(1.15, .38, 17.75), deck, f)
        return p, -pi / 2 + (pi / 2 + .25) * f, 'point', 'grin', (.3, .7), U(t, 3.2, 1.2), (t - 3) / .5 if f < 1 else None
    if t < 7.4:
        yaw = .25 + (pi - .5 - .25) * S(t, 4.3, .5)
        return deck, yaw, 'shout', 'grin', (0, .9), U(t, 4.5, 2.8), None
    if t < 17.8:
        return deck, pi / 2, 'fists', 'smug', (0, .5), 0., None
    if t < 21.0:
        return deck, pi / 2 - .15, 'fists', 'proud' if t < 20.0 else 'smug', (.2, 0), 0., None
    if t < 25.6:
        return deck, pi / 2, 'cheer' if t < 22.6 else 'fists', 'grin', (.6, -.3), U(t, 21.0, 1.5), None
    if t < 29.2:
        return deck, pi / 2 + .2, 'shrug', 'shock' if t < 27.4 else 'worried', (.5, .1), U(t, 25.8, 1.2), None
    if t < 36.7:
        return deck, pi / 2, 'idle', 'worried', (0, .6), 0., None
    if t < 41.2:
        return deck, pi / 2 - .25, 'cling', 'worried' if t < 40.0 else 'shock', (.3, -.2), 0., None
    if t < 47.4:
        return deck, pi / 2, 'idle', 'joy' if t < 44 else 'grin', (0, .3), 0., None
    if t < 50.0:
        return deck, pi / 2 + .3 * (1 - S(t, 48.6, 1.0)), 'cheer', 'joy', (0, .2), U(t, 47.4, 1.4), None
    if t < 50.75:
        return deck, pi / 2, 'idle', 'shock', (.2, .1), 0., None
    return deck, pi / 2, 'flop', 'deadpan', (-.4, -.25), U(t, 50.75, 1.), None


NELL0 = V(7.3, 24.9, -18.2)
NELL_PATH = [(47.9, V(7.3, 24.9, -18.2)), (48.6, V(4.6, 24.9, -18.05)), (49.2, V(4.45, 24.9, -16.6)), (49.6, V(4.0, 24.9, -16.4))]


def nell(t):
    if t < NELL_PATH[0][0]:
        if t < 7.3:
            return NELL0, 0., 'mugwalkie', 'focus', (-.3, -.7), U(t, 0, 7.3), None
        if t < 8.2:
            return NELL0, 0., 'mug', 'smug', (0, 0), U(t, 7.3, 2.2), None
        if t < 34.6:
            return NELL0, -.2, 'mug', 'deadpan', (-.3, -.5), U(t, 26, 3), None
        if t < 37.2:
            return NELL0, 0., 'press', 'focus', (0, -.8), U(t, 34.9, 2.0), None
        if t < 45.4:
            return NELL0, -.3, 'mugwalkie', 'smile', (-.6, -.4), 0., None
        return NELL0, .6, 'idle', 'smug', (.8, -.2), 0., None
    if t < NELL_PATH[-1][0]:
        for (ta, pa), (tb, pb) in zip(NELL_PATH, NELL_PATH[1:]):
            if t < tb:
                f = (t - ta) / (tb - ta)
                d = pb - pa
                return mix(pa, pb, smooth(f)), atan2(d[0], d[2]), 'tray', 'smug', (0, 0), 0., (t - 47.9) / .45
    return NELL_PATH[-1][1], -pi / 2, 'tray', 'deadpan', (0, .1), 0., None


def head_of(p, yaw):
    return np.array(p, 'f') + rot(yaw) @ V(0, 1.7, .03)


def ghost(t):
    """Displaced-water block: emerges from the gate, hovers, then drops into the basin."""
    if t < 23.4 or t > 30.6:
        return None
    f = S(t, 23.4, 2.6)
    drop = S(t, 29.25, .6) ** 2
    y = -.6 + 2.2 * f - 2.9 * drop + .08 * sin(t * 3)
    return V(0, y, 11.5 + 8.0 * f)


# ---------------------------------------------------------------- camera
nodes = []


def K(t, anchor, ox, oy, oz, d, yaw, h, f=50, bank=0):
    nodes.append((t, anchor, ox, oy, oz, d, yaw, h, f, bank))


def anchor(name, t):
    if name == 'W':
        return V(0, 0, 0)
    if name == 'A':
        p, y = angus(t)[:2]
        return head_of(p, y)
    if name == 'N':
        p, y = nell(t)[:2]
        return head_of(p, y)
    if name == 'B':
        return boat_pos(t)
    if name == 'G':
        return gondola_pos(theta(t), 0)
    if name == 'X':
        g = ghost(min(29.2, max(23.5, t)))
        return g


def KE(t, eye, at, f=50, bank=0):
    """Camera node from an explicit world eye and target."""
    eye = V(*eye); at = V(*at); d = eye - at
    K(t, 'W', *at, float(sqrt(d[0] ** 2 + d[2] ** 2)), float(np.degrees(atan2(d[0], d[2]))), float(d[1]), f, bank)


# opening: Angus straining behind the piano on the jetty
K(0.00, 'A', -.55, -.35, .0, 2.3, -58, .02, 48, -4)
K(1.20, 'A', -.45, -.3, .05, 2.2, -70, .08, 47, -1)
K(2.40, 'A', -.25, -.15, .0, 1.95, -84, .0, 46, 2)
K(3.15, 'A', .0, -.1, .0, 1.75, -92, -.12, 45, 0)
# "to break a giant wheel": look up past him at the arm above
K(3.75, 'A', 0, .9, -.6, 3.3, -40, -.9, 56, 3)
K(4.30, 'A', 0, 2.6, -3.2, 3.9, 12, -2.3, 62, 5)
# the shout, then fly up the open side of the wheel to Nell
K(5.10, 'A', .0, .05, .0, 2.1, 125, .05, 48, 0)
KE(5.80, (14.0, 6.0, 18.0), (6.0, 12.0, 4.0), 56, -4)
KE(6.40, (18.0, 18.0, 4.0), (9.0, 24.0, -10.0), 60, -9)
KE(7.05, (8.6, 26.9, -13.0), (7.3, 26.55, -18.2), 50, 3)
K(7.95, 'N', .0, -.06, .0, 1.95, 4, .1, 45, 0)
# reveal: rise over the booth, then the whole wheel, then fall 24 m
KE(9.30, (14.0, 32.0, -2.0), (4.0, 25.0, -14.0), 54, 3)
KE(10.40, (40.0, 22.0, 46.0), (0.0, 12.5, 0.0), 50, 1)
KE(11.30, (38.0, 20.0, 44.0), (0.0, 12.0, 0.0), 50, 0)
KE(12.80, (20.0, 8.0, 30.0), (0.0, 5.0, 6.0), 54, -4)
KE(14.30, (1.2, 3.8, 19.0), (0.0, .0, 4.0), 52, 0)
# water-filled gondola, then the seesaw
KE(15.80, (.8, 3.4, 17.0), (0.0, -.2, 2.0), 50, 2)
KE(17.40, (6.0, 16.0, 46.0), (0.0, 12.4, 0.0), 50, 2)
# Angus' prediction
K(18.90, 'A', 0, -.3, -.8, 3.2, 72, .25, 50, -3)
K(20.20, 'A', 0, -.1, .0, 1.7, 86, .0, 46, 0)
K(20.75, 'A', 0, -.1, .0, 1.75, 84, .0, 46, 0)
# "Nope. Watch the water." along the jetty side, above the water
KE(21.90, (5.0, 2.4, 18.0), (0.0, .2, 11.0), 52, -3)
KE(22.90, (3.3, 2.7, 18.5), (0.0, .7, 9.0), 54, 0)
KE(24.40, (3.2, 2.5, 20.0), (0.0, .3, 13.0), 54, 2)
KE(26.60, (6.8, 3.4, 27.0), (0.0, 1.2, 15.0), 55, 0)
KE(28.50, (5.8, 3.0, 25.5), (0.0, 1.4, 16.0), 52, 0)
# Archimedes bust
K(30.30, 'W', 5.0, 2.45, 15.0, 2.6, -28, .25, 46, -3)
K(31.90, 'W', 5.0, 2.5, 15.0, 1.9, -50, .1, 42, 0)
# both sides weigh the same
KE(32.90, (12.0, 9.0, 24.0), (0.0, 10.0, 8.0), 54, 3)
KE(33.90, (46.0, 13.0, 4.0), (0.0, 12.4, 0.0), 50, 1)
# Nell presses one button
KE(34.90, (10.0, 28.5, -9.0), (7.3, 26.4, -17.0), 50, -3)
K(35.40, 'N', .2, -.45, .4, 2.0, 20, .3, 46, -2)
KE(36.05, (6.75, 27.2, -15.6), (7.3, 26.3, -17.55), 46, 0)
KE(36.25, (6.9, 27.35, -15.2), (7.3, 26.35, -17.5), 50, 0)
KE(36.75, (14.0, 29.5, -10.0), (2.0, 18.0, 0.0), 56, 3)
# the whole wheel turns
KE(37.55, (30.0, 24.0, 42.0), (0.0, 12.4, 2.0), 58, 4)
KE(38.30, (25.0, 21.0, 24.0), (0.0, 12.4, 0.0), 56, -5)
# gears
KE(39.70, (9.0, 16.0, 30.0), (0.0, 11.0, 13.6), 50, 2)
KE(40.50, (2.0, 12.5, 30.5), (1.0, 10.0, 13.6), 50, -2)
KE(41.00, (20.0, 12.0, 22.0), (10.0, 10.0, 4.0), 54, 2)
# ride along with Angus
K(41.50, 'A', 0, -.25, 0, 3.0, 78, .5, 50, 3)
K(42.20, 'A', 0, -.05, 0, 2.4, 95, .3, 48, 0)
# kettles
KE(43.00, (14.0, 31.0, -6.0), (8.0, 26.0, -16.0), 54, -4)
K(43.90, 'W', 7.3, 26.4, -17.2, 5.0, 30, 1.5, 52, -5)
K(45.20, 'W', 7.3, 26.3, -17.2, 3.2, 10, .5, 48, 0)
K(47.00, 'W', 7.3, 26.4, -17.2, 3.6, -6, .4, 50, 0)
# up top
KE(47.80, (5.6, 26.9, -14.9), (5.4, 26.0, -18.2), 52, 2)
KE(48.70, (4.6, 26.9, -14.95), (4.5, 25.8, -17.9), 54, -2)
KE(49.50, (-3.0, 26.6, -18.4), (2.4, 25.6, -16.4), 50, 0)
K(50.40, 'N', 0, -.2, 0, 2.1, -80, .1, 46, 0)
K(51.50, 'A', 0, -.1, 0, 2.0, 98, .05, 46, -1)
K(53.20, 'A', 0, -.05, 0, 1.7, 92, .0, 45, 0)


def node_cam(n, t):
    a = anchor(n[1], t) + V(*n[2:5])
    d, yaw, h = n[5], radians(n[6]), n[7]
    return a + V(d * sin(yaw), h, d * cos(yaw)), a


def build_path(sd=.11):
    """Per frame: eye xyz, target xyz, fov, bank. Eye and target interpolate between nodes."""
    ts = np.array([n[0] for n in nodes])
    pad = 40
    raw = np.zeros((N + 2 * pad, 8))
    for j in range(-pad, N + pad):
        t = min(END, max(0., (j + .5) / 60))
        i = max(0, min(len(nodes) - 2, int(np.searchsorted(ts, t, 'right')) - 1))
        a, b = nodes[i], nodes[i + 1]
        f = lim((t - a[0]) / (b[0] - a[0]))
        f = f * f * (3 - 2 * f) * .6 + f * .4
        ea, ta = node_cam(a, t); eb, tb = node_cam(b, t)
        raw[j + pad, :3] = ea * (1 - f) + eb * f
        raw[j + pad, 3:6] = ta * (1 - f) + tb * f
        raw[j + pad, 6:] = np.array(a[8:10], float) * (1 - f) + np.array(b[8:10], float) * f
    k = np.exp(-.5 * (np.arange(-pad, pad + 1) / (sd * 60)) ** 2); k /= k.sum()
    out = np.array([np.convolve(c, k, 'same') for c in raw.T]).T
    return out[pad:pad + N]


path = build_path()


def camera(t):
    r = path[min(N - 1, max(0, int(t * 60)))]
    return V(*r[:3]), V(*r[3:6]), float(r[6]), radians(r[7])


def motion_amount(t):
    i = min(N - 2, max(1, int(t * 60)))
    e0, a0, *_ = camera((i - 1) / 60); e1, a1, *_ = camera((i + 1) / 60)
    v = np.linalg.norm(e1 - e0) * 30
    w = np.degrees(np.arccos(np.clip(np.dot(unit(a1 - e1), unit(a0 - e0)), -1, 1))) * 30
    return .55 * lim((v - 6) / 16 + (w - 35) / 140)


# ---------------------------------------------------------------- frame builder
def frame(t):
    b = Batch()
    th = theta(t)
    doorA = 1 - S(t, 34.0, 1.2)
    farA = S(t, 47.5, .9)
    wheel(b, th, (doorA, farA, 0, 0), (0., 0.))
    # boat, piano, Angus
    bp = boat_pos(t)
    boat(b, *bp, t, 1.)
    pp = piano_pos(t)
    plink = exp(-((t - 51.3) / .15) ** 2)
    piano(b, *pp, 0., 1.)
    if t < 3.2:
        for j in range(6):
            b.b(2.2 + j * .0, .45, 17.7, 1.6, .06, .9, 'A77B52', -1, az=-.08)
    p, yaw, act, ex, gz, u, walk = angus(t)
    actor(b, 'A', t, *p, yaw, act, ex, gz, u, talking(t, 'A'), walk=walk, wink=lim(1 - abs(t - 20.35) / .25) if 20.0 < t < 20.7 else 0.)
    # Nell + props
    p, yaw, act, ex, gz, u, walk = nell(t)
    actor(b, 'L', t, *p, yaw, act, ex, gz, u, talking(t, 'L'), walk=walk)
    if act == 'tray':
        with b.pose(*p, yaw=yaw):
            b.b(0, 1.12, .62, .9, .04, .5, 'C99766')
            for i in range(8):
                mug(b, -.3 + .2 * (i % 4), 1.2, .5 + .22 * (i // 4), KETTLES[i], 0., t + i)
    # button press glow
    press = exp(-((t - 36.05) / .12) ** 2)
    b.cyl(7.3, 26.3 - .03 * press, -17.55, .22, .09, .22, 'E0201A', .4 + 2.5 * press)
    b.ball(7.3, 26.35 - .03 * press, -17.55, .22, .08, .22, 'E0201A', .4 + 2.5 * press)
    # kettles
    on = [lim((t - (45.5 + .21 * i)) * 4) * (1 - lim((t - 49.5) * 2)) for i in range(8)]
    kettles(b, t, on)
    bust(b, t, lim(1 - abs(t - 32.05) / .25))
    # outflow at the lower gate while the boat floats in
    flow = S(t, 22.3, .8) * (1 - S(t, 26.0, 1.2))
    if flow > 0:
        for j in range(16):
            f = (t * .9 + j / 16) % 1
            b.ball(-2.4 + 4.8 * ((j * .37) % 1), .05 + .12 * flow * (1 - f), 10.9 + f * 6.5, .9 * flow, .18, 1.1, '9FE6EE', .45 * flow * (1 - f))
            if j % 2 == 0:
                b.ball(-2.4 + 4.8 * ((j * .61) % 1), .12, 10.8 + f * 5, .16 * flow, .12, .16 * flow, 'FFFFFF', .8)
    g = ghost(t)
    if g is not None:
        grow = S(t, 23.4, 1.2)
        with b.pose(*g):
            b.b(0, 0, 0, 2.0 * grow, .7 * grow, 9.6 * grow, '7FE0EC', .72)
            b.ball(0, 0, -4.8 * grow, 2.0 * grow, .7 * grow, 2.0 * grow, '7FE0EC', .72)
            pop = S(t, 28.3, .35)
            if pop > 0:
                b.b(0, .4 + .8 * pop, -1.2, 1.4 * pop, .8 * pop, 1.4 * pop, 'E9FDFF', .9)
    if 29.6 < t < 31.6:
        f = U(t, 29.6, 2.0)
        for j in range(22):
            a = j * 2 * pi / 22
            b.ball(4.0 * f * cos(a) * (1 + .3 * sin(j)), 1.4 * sin(pi * min(1, f * 1.6)) * (.5 + .5 * sin(j * 3)), 19.5 + 4.0 * f * sin(a), .3 * (1 - f), .3 * (1 - f), .3 * (1 - f), 'E8FBFF', .6)
        for k in range(3):
            rr = 1 + 6 * f + k * 1.3
            ring(b, 0, .05, 19.5, rr, .06, 'E8FBFF', 28, ax=pi / 2)
    return b.freeze()


def style(t):
    eye, at, fov, bank = camera(t)
    d = float(np.linalg.norm(eye - at))
    p = at + unit(eye - at) * 1.9 + V(-.6, .7, 0)
    return dict(day=.86, fog=(.9, .79, .67), mist=.0032, sun=(-.55, .52, .66), amb=(.52, .56, .7), key=(1.08, .86, .62),
                rad=float(np.clip(d * 1.4 + 3.5, 5, 34)), center=at, L0=tuple(p), C0=(.34, .22, .14),
                L1=(5.2, 28.0, -19.5), C1=(1.1, .66, .3), L2=(4.1, 4.0, 18.5), C2=(.9, .55, .25), bank=bank,
                motion=motion_amount(t))


def subtitle(t):
    for gi, g in enumerate(words):
        ws = g['words']
        for j, (w, a, z) in enumerate(ws):
            nxt = ws[j + 1][1] if j + 1 < len(ws) else (words[gi + 1]['start'] if gi + 1 < len(words) else END)
            if a - .04 <= t < min(z + .14, nxt - .04):
                return w.strip('"“”'), .89 + .151 * exp(-((t - a - .05) / .065) ** 2)
    return '', 0.


if __name__ == '__main__':
    W = 216
    e = Engine(W); st = static()
    step = float(sys.argv[1]); a = float(sys.argv[2]); z = float(sys.argv[3])
    times = np.arange(a, z, step); cols = 8
    out = Image.new('RGB', (144 * cols, 256 * ((len(times) + cols - 1) // cols)))
    for j, t in enumerate(times):
        eye, at, fov, bank = camera(t)
        px = e.render(st, frame(t), (eye, at, fov), style(t), t, *subtitle(t))
        im = Image.frombytes('RGBA', (W, W * 16 // 9), px).convert('RGB').resize((144, 256))
        ImageDraw.Draw(im).text((2, 2), '%.2f' % t, fill='white', stroke_width=1, stroke_fill='black', font=ImageFont.truetype(os.path.join(HERE, 'Poppins-ExtraBold.ttf'), 13))
        out.paste(im, (j % cols * 144, j // cols * 256))
    out.save(os.path.join(HERE, '..', 'boards', 'flight_%s.jpg' % sys.argv[2]), quality=90)
    print('ok', len(times))
