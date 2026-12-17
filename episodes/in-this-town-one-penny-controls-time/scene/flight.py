"""Timeline, performance and the single continuous camera for the Penny Clock episode.
python flight.py STEP START END  -> ../boards/flight_START.jpg contact sheet"""
import wave
from math import radians
from world import *

words = json.load(open(os.path.join(HERE, 'words.json'), encoding='utf8'))
END = 46.2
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


def W(word, n=0, after=0.):
    """Start time of the n-th occurrence (after `after` s) of a caption word, keeps beats locked to the voice."""
    hits = [w[1] for g in words for w in g['words'] if w[0].strip('.,!?') == word.strip('.,!?') and w[1] >= after]
    return hits[n]


# ---------------------------------------------------------------- key beats (from words.json)
T_PENNY = 1.15                 # opening penny lands
T_BONG = W('bongs,') + .05
T_OPEN = W('opens,')
T_DOORS = W('bus') + .05
T_SLEEP = W('asleep.')
T_SMACK = W('miss') - .35
T_GO = T_SMACK + .25           # bus pulls away
T_WHACK = W('whacked')
T_BONG2 = W('Bong!')
T_PUSH = W('pushed')
T_HIT = W('back.') - .1
T_OIL = W('oiled')
T_SLOW = W('mistake.')
T_SAW = W('saw')
T_ADD = W('add') - .3
T_TEN = W('Ten')
T_SOLVED = W('solved!')
T_EXCEPT = W('Except...')
T_YEAR = W('One')
T_LEAVE = W('leaves', 1)
T_TOMORROW = W("tomorrow's")
T_EVERY = W("Everyone's")
T_FIVE = W('Five')
T_LAST = 45.25                 # final bong


# ---------------------------------------------------------------- pendulum + clock
_g = np.arange(0, END + 2, 1 / 60)
_rate = 1 - .5 * np.clip((_g - T_SLOW) / .6, 0, 1) + .5 * np.clip((_g - T_SAW) / 1.0, 0, 1)
_phase = np.cumsum(_rate) * pi / 60          # period 2 s at rate 1
_off = -pi / 2 - _phase[int(T_HIT * 60)]      # bob reaches the hero (-x) exactly at T_HIT


def phase(t):
    return float(_phase[min(len(_phase) - 1, max(0, int(t * 60)))]) + _off


def swing(t):
    amp = .16 + .2 * exp(-((t - T_HIT) / .55) ** 2)
    return amp * sin(phase(t))


def tray_pos(t):
    a = swing(t)
    return PIV + V(TRAY_D * sin(a), -TRAY_D * cos(a), TRAY_Z)


def gear_spin(t):
    k = phase(t) / pi
    return .26 * (np.floor(k) + smooth((k % 1) / .15))


def clock_hands(t):
    """minute, hour angles of the front dial (radians clockwise from 12)."""
    m = -.12 + .12 * S(t, T_BONG - .4, .3)          # ticks onto 12 at the bong (9:00)
    m += .1 * S(t, 29.9, .12)                        # the visible jump after the first penny
    lapse = S(t, T_YEAR, 2.4)
    m += 2 * pi * 36 * lapse - .4 * lapse * 2 * pi    # a year spins by; ends 24 minutes early
    return m, 2 * pi * 9 / 12 + m / 12


def pennies(t):
    n = 5 + (t >= T_PENNY) + (t >= T_ADD + .45)
    n += sum(1 for i in range(10) if t >= T_TEN + .12 * i + .3)
    return int(n)


def flying_coins(t):
    """(position, spin) of coins in the air."""
    out = []
    if -.1 < t < T_PENNY:
        f = U(t, -.1, T_PENNY + .1)
        tp = tray_pos(T_PENNY)
        out.append((tp + V(0, .06 + 5 * (1 - f) ** 2 * .45 + .2 * (1 - f), 0), t * 14))
    throws = [T_ADD] + [T_TEN + .12 * i for i in range(10)]
    for t0 in throws:
        if t0 < t < t0 + .45:
            f = (t - t0) / .45
            a = hand_world(t0)
            tp = tray_pos(t0 + .45) + V(0, .1 + .028 * pennies(t0), 0)
            out.append((mix(a, tp, f) + V(0, .5 * sin(pi * f), 0), t * 18))
    return out


# ---------------------------------------------------------------- cast performance
BUS0 = STOP[0] - 4.1          # bus centre so its door (local x 3.6) is at the stop


def bus_x(t):
    if t < T_GO:
        return BUS0
    if t < 30:
        return BUS0 + 7 * (t - T_GO) ** 2
    if t < T_LEAVE:
        return BUS0
    return BUS0 + 5 * (t - T_LEAVE) ** 2


def bus_doors(t):
    if t < 30:
        return 1 - S(t, T_DOORS, .35)
    return 1 - S(t, T_LEAVE - .35, .3)


def run_path(t, pts):
    """pts: list of (time, V) — piecewise linear with heading."""
    for (ta, pa), (tb, pb) in zip(pts, pts[1:]):
        if ta <= t < tb:
            f = (t - ta) / (tb - ta)
            d = pb - pa
            return mix(pa, pb, f), atan2(d[0], d[2])
    return None, 0.


SPIRAL = lambda i: V(2.75 * sin(i * 2 * pi / 16), (i + 1) * ROOM_Y / 96 + .02, 2.75 * cos(i * 2 * pi / 16))
FLOOR = ROOM_Y + .15
GEAR_SPOT = V(-2.45, FLOOR, -1.25)
PUSH_SPOT = V(-1.75, FLOOR, -.45)
GEAR_YAW = 2.44                 # facing the big gear


def hero(t):
    """-> (pos, yaw, act, expr, gaze, u, walk, prop) or None when off stage."""
    if t < 8.9:
        return None
    if t < T_SMACK:
        x = -13. + (STOP[0] - .45 + 13.) * U(t, 9.0, T_SMACK - 9.0)
        z = 12.9 + .55 * S(t, T_SMACK - .5, .45)
        return V(x, .16, z), pi / 2 - 1.2 * S(t, T_SMACK - .45, .4), 'run', 'determined' if t < 10.9 else 'panic', (.3, 0), 0., (t - 9) * 2.6, None
    if t < W('So'):
        p = V(STOP[0] - .45, .16, 13.45)
        if t < T_GO + .1:
            return p, 0., 'push', 'squish', (0, 0), 0., None, None
        f = S(t, T_GO + .1, .35)
        return p - V(0, 0, .5 * f), pi * 2 * f * 1.5, 'flop', 'shock' if f < 1 else 'sheepish', (0, .2), U(t, T_GO + .1, .5), None, None
    if t < 13.95:
        p = V(STOP[0] - .45, .16, 12.95)
        return p, -2.76, 'point', 'determined', (0, .8), U(t, W('So'), 1.), None, None
    if t < 14.2:
        return None
    if t < 14.95:
        f = U(t, 14.2, .75)
        i = 82 + 13 * f
        p = SPIRAL(i)
        return p, i * 2 * pi / 16 + pi / 2, 'run', 'determined', (0, .3), 0., t * 3., None
    if t < T_PUSH - .1:
        nothing = t > W('Nothing.')
        return GEAR_SPOT, GEAR_YAW, 'shrug' if nothing else 'whack', 'deadpan' if nothing else 'determined', (0, .4), U(t, W('Nothing.'), .6) if nothing else U(t, T_WHACK, 1.2), None, 'wrench'
    if t < T_HIT:
        f = S(t, T_PUSH - .1, .4)
        return mix(GEAR_SPOT, PUSH_SPOT, f), pi / 2, 'push', 'determined' if t < T_HIT - .5 else 'shock', (0, 0), 0., (t * 2) if f < 1 else None, None
    if t < T_OIL - .1:
        f = S(t, T_HIT, .3)
        return PUSH_SPOT - V(.45 * f, 0, 0), pi / 2, 'flop', 'shock', (0, .4), U(t, T_HIT, .3), None, None
    if t < T_SAW - .2:
        f = S(t, T_OIL - .1, .35)
        ex = 'smug' if t < T_SLOW else 'shock' if t < T_SLOW + .6 else 'panic'
        return mix(PUSH_SPOT - V(.45, 0, 0), GEAR_SPOT, f), GEAR_YAW, 'oil', ex, (0, .3), U(t, T_OIL, 1.), None, 'oil'
    on = CRATE + V(0, .6, 0)
    if t < T_ADD - .3:
        f = S(t, T_SAW - .2, .35)
        yaw = 1.30
        ex = 'shock' if t < W('stack') else 'grin' if t < W("That's") else 'smug'
        return mix(GEAR_SPOT, on, f), yaw, 'idle' if t < W("That's") else 'point', ex, (.4, .7), U(t, W("That's"), .8), None, None
    if t < T_EXCEPT:
        ex = 'determined' if t < T_SOLVED - .2 else 'proud'
        act = 'drop' if t < T_SOLVED - .3 else 'cheer'
        return on, 1.30, act, ex, (.5, .7), U(t, T_ADD - .3, 6.) if act == 'drop' else U(t, T_SOLVED - .3, .5), None, 'coin' if act == 'drop' else None
    if t < T_YEAR + 1.2:
        ex = 'sheepish' if t < W('four', 1) else 'panic'
        return on, 1.0, 'face' if t > W('four', 1) else 'shrug', ex, (0, 0), U(t, T_EXCEPT, .5), None, None
    if t < 41.0:
        return None
    return V(-1.5, 0, 10.9), -pi / 2 - .45, 'idle', 'deadpan', (-.6, -.4), 0., None, None


def hand_world(t):
    h = hero(t)
    p, yaw = h[0], h[1]
    return p + rot(yaw) @ V(.08, .7 * (.78 + .7), .7 * .5)


def grandpa(t):
    p = BENCH + V(.35, .05, .12)
    if t < T_SLEEP:
        return p, 0., 'sit', 'smile', (.3, -.1), 0.
    return p, 0., 'sleep', 'sleep', (0, 0), 0.


def baker(t):
    p = BAKERY + V(1.6, 0, 1.0)
    if t < 30:
        if t < T_OPEN - .25:
            return p, 0., 'idle', 'deadpan', (0, 0), 0.
        if t < T_OPEN + .5:
            return p, 0., 'flip', 'grin', (0, 0), U(t, T_OPEN - .25, .4)
        return p, .3, 'wave', 'joy', (.5, 0), 0.
    if t < T_TOMORROW - .6:
        return p, .4, 'idle', 'smile', (0, 0), 0.
    return p + V(.3, 0, .3), .5, 'bread', 'smug', (.4, .1), 0.


def driver(t):
    if t < T_GO + 2.5:
        return V(bus_x(t) + 4.1, .9, ROAD_Z - 1.2 - .55), -pi / 2 + .4, 'sit', 'smile' if t < 11 else 'smug', (0, 0), 0., None
    if T_LEAVE - 1 < t < 42:
        x = STOP[0] - 1.0 + 4.2 * max(0., t - T_LEAVE - .2)
        return V(x, .16, 13.6), pi / 2, 'run', 'panic', (.3, .2), 0., t * 2.4
    return None


def sign_state(t):
    """bakery door sign: 0 = CLOSED, 1 = OPEN (flip angle)"""
    if t < 30:
        return S(t, T_OPEN, .25)
    return 1.


def head_of(p, yaw, who='A', sitting=False):
    h = head_height(who) - (.33 if sitting else 0)
    return np.array(p, 'f') + rot(yaw) @ V(0, h, .03)


# ---------------------------------------------------------------- camera
nodes = []


def K(t, anchor, ox, oy, oz, d, yaw, h, f=50, bank=0):
    nodes.append((t, anchor, ox, oy, oz, d, yaw, h, f, bank))


def anchor(name, t):
    if name == 'W':
        return V(0, 0, 0)
    if name == 'H':
        h = hero(t)
        if h is None:
            h = hero(min(45, max(9, t)))
        return head_of(h[0], h[1], 'H')
    if name == 'G':
        p, y = grandpa(t)[:2]
        return head_of(p, y, 'G', True)
    if name == 'K':
        p, y = baker(t)[:2]
        return head_of(p, y, 'K')
    if name == 'D':
        d = driver(t) or driver(T_LEAVE)
        return head_of(d[0], d[1], 'D')
    if name == 'T':
        return tray_pos(t)


def KE(t, eye, at, f=50, bank=0):
    """Camera node from an explicit world eye and target."""
    eye = V(*eye); at = V(*at); d = eye - at
    K(t, 'W', *at, float(sqrt(d[0] ** 2 + d[2] ** 2)), float(np.degrees(atan2(d[0], d[2]))), float(d[1]), f, bank)


# 1. ECU on the penny tray, the coin lands; pull back THROUGH the dial; tower reveal
K(0.00, 'T', 0, .12, 0, .6, 28, .55, 42, -6)
K(1.25, 'T', 0, .1, 0, .8, 14, .6, 44, 0)
KE(2.20, (.3, 33.6, 2.4), (0, 32.5, 0), 50, 0)
KE(2.85, (.4, 33.8, 5.0), (0, 33.2, 0), 54, 0)
KE(3.70, (1.5, 31.5, 15.0), (0, 33.0, 0), 56, 2)
KE(4.80, (8.0, 21.0, 36.0), (0, 27.0, 0), 54, 1)
KE(T_BONG, (8.3, 21.3, 37.0), (0, 27.5, 0), 54, -1)
# 2. whip to the bakery (OPEN), pan to the bus doors, push in on Grandpa
KE(T_OPEN - .25, (-5.4, 2.7, 14.0), (-8.4, 2.0, 7.4), 48, -6)
KE(T_OPEN + .3, (-6.0, 2.2, 12.6), (-8.0, 1.8, 7.6), 46, 0)
KE(T_DOORS - .05, (.2, 3.6, 8.6), (STOP[0] - .6, 2.0, 14.6), 48, 4)
KE(T_DOORS + .45, (-.4, 3.3, 8.9), (STOP[0] - 1.4, 1.9, 14.6), 48, 0)
KE(W('Grandpa') - .1, (-1.3, 2.3, 11.1), (1.6, 1.6, 8.0), 50, -5)
K(W('Grandpa') + .1, 'G', 0, -.1, 0, 2.6, 25, .25, 46, -3)
K(T_SLEEP + .15, 'G', 0, -.08, 0, 1.75, 8, .06, 42, 0)
K(W('Instantly.') + .2, 'G', 0, -.1, 0, 1.4, 4, .0, 40, 3)
# 3. the hero sprints along the pavement, smacks into the bus doors, bus leaves
K(9.25, 'H', 0, -.25, 0, 2.6, 130, .3, 50, -3)
K(10.6, 'H', 0, -.2, 0, 2.3, 118, .2, 48, 0)
K(11.75, 'H', 0, -.15, 0, 2.1, 115, .15, 46, 3)
K(T_SMACK + .15, 'H', 0, -.08, 0, 1.5, 105, .04, 44, 0)
K(T_GO + .55, 'H', 0, -.2, 0, 2.1, 165, .35, 48, 0)
# 4. "I climbed the tower": to the door, inside, rise up the shaft past the hero on the stairs
K(W('So') + .25, 'H', 0, 0, 0, 1.8, -158, .05, 46, 0)
KE(13.85, (.6, 2.0, 8.6), (0, 1.8, 3.0), 52, 0)
KE(14.12, (.35, 1.6, 4.5), (0, 2.2, 0), 56, 0)
KE(14.32, (0, 4.5, .95), (0, 13.0, -1.6), 72, 0)
KE(14.62, (0, 22.0, .95), (0, 30.0, -1.7), 72, 0)
KE(14.98, (.3, 31.85, 1.0), (-1.7, 31.1, -1.9), 58, 0)
# 5. whack, bong, nothing; push, it pushes back; oil, big mistake, look out at the late town
KE(T_WHACK + .3, (-.2, 32.9, 1.4), (-2.0, 31.2, -1.9), 50, -3)
KE(T_BONG2, (-.15, 32.95, 1.3), (-2.0, 31.3, -2.0), 52, 4)
K(W('Nothing.') + .1, 'H', 0, -.05, 0, 1.9, 110, .1, 46, 0)
KE(T_PUSH + .3, (-.2, 32.3, 1.7), (-1.75, 31.1, -.45), 50, 0)
KE(T_HIT - .3, (-.4, 31.95, 1.9), (-1.6, 31.2, -.45), 54, -4)
KE(T_HIT + .25, (-.5, 31.25, 1.6), (-2.1, 30.8, -.45), 56, 3)
K(T_OIL + .35, 'H', .2, -.2, 0, 1.8, 105, .3, 46, 0)
K(T_SLOW + .2, 'H', 0, 0, 0, 1.4, 118, .1, 42, 0)
K(W('whole') - .05, 'H', 0, -.1, 0, 2.3, 95, .45, 50, 0)
KE(W('late.', after=19) + .15, (.9, 32.3, -.2), (-1.6, 31.3, -1.4), 50, 2)
# 6. "Then I saw it": the penny stack; the plaque; one penny = +0.4 s
KE(T_SAW + .1, (2.6, 32.7, .7), (0, 32.4, 0), 50, 0)
K(W('stack') + .1, 'T', 0, .05, 0, 1.25, 40, .35, 44, 0)
K(W('right') + .1, 'T', 0, .03, 0, .75, 20, .22, 40, -3)
KE(W("That's") + .35, (-.35, 32.8, 1.8), (-3.45, 32.75, 1.7), 50, 0)
KE(W('London.') + .2, (-.5, 32.8, 1.7), (-3.45, 32.75, 1.7), 48, 0)
KE(W('London.') + .7, (-.2, 33.7, 2.3), (0, 32.4, .4), 50, 0)
K(T_ADD + .25, 'T', -.3, .1, 0, 1.6, 15, .5, 46, 0)
K(W('gain') + .1, 'T', 0, .15, 0, 1.1, -20, .3, 44, 0)
K(W('seconds', after=29) + .05, 'T', 0, .2, 0, 1.25, 35, .45, 46, 0)
# 7. ten pennies: orbit the hero and the tray; proud; except... panic
K(T_TEN + .1, 'T', -1.4, 0, 0, 2.6, 40, .4, 50, 0)
K(T_TEN + .6, 'T', -1.4, 0, 0, 2.4, 60, .3, 50, 0)
K(T_SOLVED + .1, 'H', 0, 0, 0, 1.9, 75, .2, 46, 0)
K(T_EXCEPT + .5, 'H', 0, 0, 0, 1.35, 72, .05, 42, 0)
K(T_YEAR - .1, 'H', 0, 0, 0, 1.05, 70, .0, 40, 3)
# 8. a year flies by: out through the dial, over the square
KE(T_YEAR + .35, (.4, 33.9, 1.9), (.5, 14.0, 26.0), 52, 0)
KE(T_YEAR + .85, (0, 34.0, 4.7), (2.0, 10.0, 18.0), 56, 0)
KE(T_YEAR + 1.6, (3.0, 30.0, 20.0), (0, 32.0, 0), 56, 0)
KE(T_YEAR + 2.4, (6.0, 10.0, 30.0), (0, 20.0, 0), 55, 0)
# 9. the bus leaves before the driver; tomorrow's bread
KE(T_LEAVE - .2, (-.8, 2.6, 9.6), (4.5, 1.6, 14.6), 50, 0)
K(T_LEAVE + .6, 'D', 0, -.2, 0, 3.4, 150, .35, 50, 0)
KE(W('baker', 1) - .05, (-4.4, 2.4, 12.4), (-7.8, 1.7, 8.0), 48, -4)
KE(T_TOMORROW + .35, (-6.0, 1.95, 10.9), (-7.7, 1.6, 7.8), 44, 0)
KE(T_EVERY - .25, (-4.6, 2.2, 12.6), (-3.6, 1.6, 8.6), 46, 3)
# 10. everyone stares at Grandpa: "Five more minutes."
K(T_EVERY + .1, 'G', 0, -.1, 0, 2.6, 22, .25, 46, 0)
K(W('Grandpa.', after=40) + .1, 'G', 0, -.1, 0, 1.8, 8, .1, 42, 0)
K(T_FIVE + .3, 'G', 0, -.1, 0, 1.4, 4, .02, 40, 0)
K(END, 'G', 0, -.1, 0, 1.15, 2, .0, 40, 0)
nodes.sort(key=lambda n: n[0])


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
    eye = camera(t)[0]
    # the front dial swings open like a door while the camera flies through it
    m, h = clock_hands(t)
    op = max(S(t, 1.95, .35) * (1 - S(t, 3.55, .45)), S(t, T_YEAR - .6, .4) * (1 - S(t, T_YEAR + 1.7, .45)))
    dial(b, m, h, op)
    bong = max(exp(-((t - T_BONG) / .25) ** 2), exp(-((t - T_LAST) / .25) ** 2))
    if bong > .02:
        ring(b, 0, DIAL_Y, TW / 2 + .4, 3.4 + 2.5 * (1 - bong), .08, 'FFF4C0', 40)
    # tower door opens for the climb
    door(b, 0, 0, TW / 2 + .05, 2.0, 3.0, S(t, 13.6, .4) * (1 - S(t, 15.5, .5)), '6A3A22')
    # pendulum, pennies, gears
    pendulum(b, swing(t), pennies(t))
    for p, sp in flying_coins(t):
        with b.pose(*p, ax=sp, az=sp * .3):
            b.cyl(0, 0, 0, .3, .03, .3, 'C46E3A', .2)
            panel(b, 'penny', 0, .02, 0, .29, ax=-pi / 2, depth=.005)
    gears(b, gear_spin(t))
    if T_WHACK < t < T_PUSH:
        for tc in (T_WHACK + .25, T_WHACK + .55, T_BONG2):
            f = U(t, tc, .35)
            if 0 < f < 1:
                for j in range(8):
                    a = j * pi / 4
                    b.b(-1.85 + .5 * f * cos(a), FLOOR + 1.6 + .5 * f * sin(a), -2.2, .12 * (1 - f), .04, .04, 'FFF4A0', 2., az=a)
    # oil splurt
    if T_OIL < t < T_OIL + 1.0:
        for j in range(6):
            f = (t * 2 + j / 6) % 1
            b.ball(-1.9 + .4 * f, FLOOR + 1.0 - .5 * f * f, -1.85 - .3 * f, .06, .06, .06, '2A2010', .3)
    # "+0.4 s" and the 1..10 counter
    if T_ADD + .45 < t < T_ADD + 2.6:
        f = U(t, T_ADD + .45, 2.1)
        tp = tray_pos(t)
        panel(b, 's_plus', tp[0], tp[1] + .5 + .4 * f, tp[2] + .2, .35 * (1 - (2 * f - 1) ** 8), yaw=.4, depth=.02)
    for i in range(10):
        a = T_TEN + .12 * i + .3
        if a < t < a + .3 or (i == 9 and a < t < a + 1.0):
            tp = tray_pos(t)
            panel(b, 'n%d' % (i + 1), tp[0] - .5, tp[1] + .55, tp[2] + .25, .4 * (1 + .3 * exp(-((t - a) / .06) ** 2)), yaw=-.5, depth=.02)
    # the cast
    hh = hero(t)
    if hh is not None:
        p, yaw, act, ex, gz, u, walk, prop = hh
        actor(b, 'H', t, *p, yaw, act, ex, gz, u, talking(t, 'N') * .0, walk=walk, prop=prop)
    p, yaw, act, ex, gz, u = grandpa(t)
    actor(b, 'G', t, *p, yaw, act, ex, gz, u, talking(t, 'A'))
    if act == 'sleep' and t > T_SLEEP + .4:
        snore(b, *head_of(p, yaw, 'G', True), t)
    p, yaw, act, ex, gz, u = baker(t)
    actor(b, 'K', t, *p, yaw, act, ex, gz, u, 0.)
    d = driver(t)
    if d is not None:
        actor(b, 'D', t, *d[0], d[1], d[2], d[3], d[4], d[5], 0., walk=d[6])
    # bus
    bx = bus_x(t)
    if bx < 70:
        bus(b, bx, t, bus_doors(t))
    # bakery door + flip sign
    sg = sign_state(t)
    door(b, BAKERY[0] + 2.35, 0, BAKERY[2] + .08, 1.4, 2.6, .9 * sg, '5A2E1E', hinge=1)
    with b.pose(BAKERY[0] + 1.6, 1.75, BAKERY[2] + .22, yaw=pi * sg):
        panel(b, 's_closed', 0, 0, -.012, .3, yaw=pi, depth=.02)
        panel(b, 's_open', 0, 0, .012, .3, depth=.02)
    # pigeons on the square; they scatter at each bong
    for j in range(7):
        x0, z0 = -6 + 2.1 * j, 7.0 + 1.3 * ((j * 7) % 3)
        fly = max(S(t, T_BONG, .6) * (1 - S(t, T_BONG + 3, 2.5)), S(t, T_LAST, .6))
        pigeon(b, x0 + 3 * fly * sin(j), .0 + 6 * fly, z0 + 2 * fly * cos(j), t, j, fly)
    # flag on the tower
    for j in range(6):
        b.b(.5 + .35 * j, 51.3 + .08 * sin(t * 6 - j), 0, .36, .7, .03, 'C0392B' if j % 2 else 'F4F1EA', az=.05 * sin(t * 5 - j))
    return b.freeze()


def style(t):
    eye, at, fov, bank = camera(t)
    d = float(np.linalg.norm(eye - at))
    inside = abs(eye[0]) < TW / 2 - .2 and abs(eye[2]) < TW / 2 - .2 and eye[1] < 38.5
    p = at + unit(eye - at) * 1.9 + V(-.6, .7, 0)
    lapse = S(t, T_YEAR + .5, .2) * (1 - S(t, T_YEAR + 2.3, .3))
    day = .86 - .55 * lapse * (.5 + .5 * sin(t * 40))
    st = dict(day=day, fog=(.86, .84, .82), mist=.0025, sun=(-.45, .62, .62), amb=(.55, .6, .72), key=(1.1, .92, .72),
              rad=float(np.clip(d * 1.4 + 3.5, 5, 40)), center=at, L0=tuple(p), C0=(.34, .26, .18),
              L1=(BAKERY[0] - 1.9, 1.6, BAKERY[2] + 1.0), C1=(.9, .6, .3), L2=(BENCH[0] + 1.6, 4.1, BENCH[2] - .2), C2=(.6, .45, .25),
              bank=bank, motion=motion_amount(t))
    if inside:
        st.update(amb=(.62, .56, .5), C0=(.7, .55, .38), L1=(-3.2, ROOM_Y + 3.6, -3.2), C1=(1.4, 1.0, .55),
                  L2=(0, DIAL_Y, TW / 2 - .6), C2=(1.6, 1.3, .8), rad=float(np.clip(d * 1.4 + 3.5, 5, 14)))
    if t < 2.6 or abs(t - T_BONG2) < .2 or abs(t - T_HIT) < .15:
        pass
    shake = .35 * exp(-((t - T_BONG) / .18) ** 2) + .25 * exp(-((t - T_BONG2) / .12) ** 2) + .3 * exp(-((t - T_HIT) / .1) ** 2) + .3 * exp(-((t - T_LAST) / .18) ** 2)
    st['bank'] = bank + shake * .06 * sin(t * 90)
    return st


def subtitle(t):
    for gi, g in enumerate(words):
        ws = g['words']
        for j, (w, a, z) in enumerate(ws):
            nxt = ws[j + 1][1] if j + 1 < len(ws) else (words[gi + 1]['start'] if gi + 1 < len(words) else END)
            if a - .04 <= t < min(z + .14, nxt - .04):
                return w.strip('"“”'), .89 + .151 * exp(-((t - a - .05) / .065) ** 2)
    return '', 0.


if __name__ == '__main__':
    PXW = 216
    e = Engine(PXW); st = static()
    step = float(sys.argv[1]); a = float(sys.argv[2]); z = float(sys.argv[3])
    times = np.arange(a, z, step); cols = 8
    out = Image.new('RGB', (144 * cols, 256 * ((len(times) + cols - 1) // cols)))
    for j, t in enumerate(times):
        eye, at, fov, bank = camera(t)
        px = e.render(st, frame(t), (eye, at, fov), style(t), t, *subtitle(t))
        im = Image.frombytes('RGBA', (PXW, PXW * 16 // 9), px).convert('RGB').resize((144, 256))
        ImageDraw.Draw(im).text((2, 2), '%.2f' % t, fill='white', stroke_width=1, stroke_fill='black', font=ImageFont.truetype(os.path.join(HERE, 'Poppins-ExtraBold.ttf'), 13))
        out.paste(im, (j % cols * 144, j // cols * 256))
    out.save(os.path.join(HERE, '..', 'boards', 'flight_%s.jpg' % sys.argv[2]), quality=90)
    print('ok', len(times))
