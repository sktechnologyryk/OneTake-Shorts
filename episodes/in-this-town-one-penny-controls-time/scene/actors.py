"""Cast rigs. Base rigs: A = Angus (here Grandpa), L = Nell (here the baker), plus variants:
G = Grandpa costume of Angus, K = baker costume of Nell, D = bus driver (Nell rig variant), H = the kid hero.
Angus (skipper) and Nell (wheel operator) are the original ep1 looks. Fully 3D articulated rigs, moving eyes,
lids, brows and texture mouths. Local frame: feet at y=0, facing +Z."""
from engine import *
import random as _r

dark = '1E1A24'
gold = 'F6B13C'
steel = 'B9C0CC'
white = 'F4F1EA'


def rod(b, a, z, r, col, gl=0):
    x, y, w = np.array(z, 'f') - a
    b.cyl(*((np.array(a, 'f') + z) * .5), r, max(.001, sqrt(x * x + y * y + w * w) + .003), r, col, gl,
          yaw=atan2(x, w), ax=atan2(sqrt(x * x + w * w), y))


def ring(b, x, y, z, r, th, c, n=16, ax=0):
    with b.pose(x, y, z, ax=ax):
        for j in range(n):
            t = (j + .5) * 2 * pi / n
            b.cyl(r * cos(t), r * sin(t), 0, th, r * 2 * pi / n * 1.05, th, c, az=t)


def blink(t, seed):
    ph = (t * .31 + seed * .37) % 1
    return 1 - .92 * exp(-((ph - .5) / .018) ** 2)


# expression -> mouth, brow tilt (+ = inner up/worried), brow lift, lid opening, pupil scale
EXPR = {
    'grin': ('grin', -.10, .01, .92, 1.),
    'smile': ('smile', -.05, .0, .9, 1.),
    'smug': ('smirk', .0, .0, .58, 1.),
    'worried': ('frown', .32, .03, 1.08, .9),
    'shock': ('o', .18, .07, 1.28, .72),
    'joy': ('grin', -.05, .04, .22, 1.),
    'deadpan': ('flat', 0., -.01, .52, 1.),
    'determined': ('grit', -.36, -.02, .8, 1.),
    'focus': ('flat', -.22, -.01, .82, 1.),
    'proud': ('smile', -.12, .02, .62, 1.),
    'panic': ('o', .34, .08, 1.3, .68),
    'sheepish': ('frown', .26, .01, .72, 1.),
    'sleep': ('flat', .04, -.03, 0., 1.),
    'snore': ('o', .04, -.03, 0., 1.),
    'squish': ('grit', .3, .04, .35, 1.),
}


def ik(sh, hand, out, L=.72):
    """Elbow position for a two-bone arm; pushes the elbow toward `out` direction."""
    sh = np.array(sh, 'f'); hand = np.array(hand, 'f')
    d = hand - sh
    n = np.linalg.norm(d)
    n = min(n, L * .999)
    mid = sh + d * .5
    h = sqrt(max(0., (L / 2) ** 2 - (n / 2) ** 2))
    o = np.array(out, 'f')
    o = o - d * np.dot(o, d) / (np.dot(d, d) + 1e-9)
    return mid + unit(o) * h


BASE = {'A': 'A', 'G': 'A', 'L': 'L', 'K': 'L', 'D': 'L', 'H': 'H'}
SKIN = {'A': 'F0B184', 'G': 'F0B184', 'L': 'B87650', 'K': 'B87650', 'D': 'D9A27A', 'H': 'F2BE94'}


def face(b, who, expr, gaze, t, talk=0., seed=0, wink=0.):
    m, tilt, lift, open_, ps = EXPR[expr]
    open_ *= blink(t, seed) if open_ > .05 else 1
    base = BASE[who]
    skin = SKIN[who]
    # head
    b.ball(0, 0, 0, .64, .62, .60, skin)
    for k in (-1, 1):
        b.ball(k * .31, -.01, 0, .09, .14, .08, skin)
    # nose
    nose = {'A': ('E28A6E', .13, .11), 'L': ('9E5F3E', .1, .085), 'H': ('E8A07E', .085, .07)}[base]
    if who == 'D': nose = ('C98A66', .1, .085)
    b.ball(0, -.035, .29, nose[1], nose[2], .1, nose[0])
    # eyes
    gx, gy = gaze
    for k in (-1, 1):
        o = open_ * (1 - wink if k == 1 else 1)
        ex, ey, ez = k * .115, .075, .245
        b.ball(ex, ey, ez, .165, max(.012, .2 * o), .11, white, .22)
        if o > .12:
            b.ball(ex + gx * .034, ey + gy * .03 * min(1, o), ez + .05, .075 * ps, .082 * ps * min(1, o / .85), .04, '17121A')
            b.ball(ex + gx * .034 + .016, ey + gy * .03 + .02 * min(1, o), ez + .073, .022, .022, .01, 'FFFFFF', 1)
        # brows
        bc = {'A': 'C2592A', 'G': 'A89A8E', 'H': '6B3A1E', 'D': '1A1A1A'}.get(who, '2A1A14')
        th = .055 if base == 'A' else .045 if base == 'H' else .036
        b.b(ex, .19 + lift + .03 * tilt, .272, .17, th, .05, bc, az=-k * tilt)
    # mouth
    mk = m
    if talk > .06:
        mk = 'open' if talk > .42 else 'eh' if talk > .2 else ('smile' if m in ('flat', 'frown', 'grit', 'o') and expr != 'deadpan' else m if m != 'grit' else 'eh')
        if expr in ('deadpan',) and talk > .06:
            mk = 'eh' if talk > .3 else 'flat'
    my = -.14 if base == 'A' else -.135
    panel(b, 'm_' + mk, 0, my, .283, .16 if base == 'A' else .15 if base == 'H' else .135, ax=-.36, depth=.03)
    for k in (-1, 1):
        b.ball(k * .175, -.055, .225, .12, .075, .06, {'A': 'F08A72', 'H': 'F29A86'}.get(base, 'B0603C'), .1)
    if base == 'H':
        # freckles + messy brown hair with a front swoop (identifiers)
        for k in (-1, 1):
            for j in range(3):
                b.ball(k * (.13 + .035 * j), -.0 + .02 * (j % 2), .262, .022, .022, .01, 'C98060')
        hc, hd = '6B3A1E', '552C16'
        b.ball(0, .08, -.05, .67, .64, .62, hc)
        rr = _r.Random(11)
        for j in range(26):
            th_ = rr.uniform(-2.6, 2.6); y = rr.uniform(.12, .3)
            b.ball(sin(th_) * .27, y, cos(th_) * .25 - .06, .2, .14, .2, hc if j % 2 else hd, az=rr.uniform(-.5, .5))
        for j in range(4):
            b.cone(-.12 + .09 * j, .3 + .03 * j, .17, .13, .2, .1, hd, ax=1.0, az=.5)
        b.ball(.05, .25, .21, .36, .12, .16, hc, az=-.35)
    elif base == 'A':
        beard = ('9C9088', 'B0A498', 'A89A8E') if who == 'G' else ('B84E22', 'C95C2B', 'C2592A')
        # mustache + beard (identifier 1)
        for k in (-1, 1):
            b.ball(k * .08, -.062, .3, .17, .07, .08, beard[2], az=k * .3)
        for j in range(11):
            a = -1.25 + 2.5 * j / 10
            b.ball(sin(a) * .27, -.2 - .12 * cos(a) ** 2, .09 + .13 * cos(a), .19, .2, .16, beard[0] if j % 2 else beard[1])
        b.ball(0, -.37, .15, .34, .24, .24, beard[2])
        # tartan flat cap (identifier 2)
        b.ball(0, .27, -.03, .68, .22, .66, 'AC2628')
        b.ball(0, .25, .2, .5, .06, .26, '8A1E20', ax=.1)
        panel(b, 'tartan', 0, .38, -.03, .56, ax=-pi / 2, depth=.06)
        b.ball(0, .385, -.03, .07, .05, .07, '1E2846')
    elif who == 'D':
        # bus driver: short dark hair + navy cap with gold band
        b.ball(0, .08, -.06, .67, .62, .62, '1A1A1A')
        b.cyl(0, .3, -.02, .62, .16, .62, '24344F')
        b.cyl(0, .38, -.02, .7, .05, .7, '24344F')
        b.b(0, .29, .3, .5, .04, .2, '1A2236', ax=.2)
        b.b(0, .3, .31, .2, .07, .02, gold, .4)
    else:
        # curly hair + bun
        rr = _r.Random(5)
        for j in range(84):
            th_ = rr.uniform(0, 2 * pi); ph = rr.uniform(-.25, 1.2)
            x = cos(ph) * sin(th_) * .31; y = sin(ph) * .31 + .03; z = cos(ph) * cos(th_) * .31
            if z > .1 and y < .22:
                continue
            s = rr.uniform(.1, .14)
            b.ball(x * 1.03, y * 1.02, z * 1.03 - .02, s, s, s, '2A1A14' if j % 3 else '3A2419')
        b.ball(0, .36, -.1, .24, .22, .24, '2A1A14')
        b.ball(0, .07, -.075, .665, .63, .6, '2A1A14')
        # round glasses (identifier 1)
        for k in (-1, 1):
            ring(b, k * .118, .075, .33, .1, .024, '1D3440', 18)
            rod(b, (k * .215, .08, .31), (k * .3, .07, .05), .016, '1D3440')
        rod(b, (-.02, .085, .335), (.02, .085, .335), .02, '1D3440')
        if who == 'K':
            # baker toque over the curls
            b.cyl(0, .5, -.06, .5, .34, .5, 'FAFAF4')
            for j in range(6):
                a = j * pi / 3
                b.ball(.16 * cos(a), .72, -.06 + .16 * sin(a), .28, .2, .28, 'FFFFFA')


def mug(b, x, y, z, col='F4F1EA', steam=0., t=0.):
    with b.pose(x, y, z):
        b.cyl(0, 0, 0, .1, .12, .1, col)
        b.cyl(0, .055, 0, .085, .012, .085, '6B3A1E')
        ring(b, .065, 0, 0, .035, .015, col, 8, ax=0)
        for j in range(5 if steam else 0):
            f = (t * .6 + j / 5) % 1
            b.ball(.06 + .05 * f + .02 * sin(j * 7 + t), .08 + f * .3, -.03, .03 + .05 * f, .03 + .05 * f, .03 + .05 * f, 'FFFFFF', .25 * (1 - f) * steam)


def tool(b, kind, hand, t, u=0.):
    x, y, z = hand
    if kind == 'wrench':
        with b.pose(x, y, z, ax=-.4):
            b.b(0, .2, 0, .07, .5, .05, 'A8B0BC', .3)
            b.b(0, .48, 0, .2, .12, .06, 'A8B0BC', .3)
            b.b(0, .53, 0, .07, .08, .07, '6A7280')
    if kind == 'oil':
        with b.pose(x, y + .05, z + .06, ax=-.5 * u):
            b.cyl(0, 0, 0, .2, .2, .2, 'D23A2A')
            b.cone(0, .16, 0, .1, .14, .1, 'D23A2A')
            rod(b, (0, .2, 0), (0, .3, .28), .02, 'B0B8C4')
    if kind == 'coin':
        panel(b, 'penny', x, y + .05, z + .04, .13, ax=-pi / 2 + .4, depth=.02)


def actor(b, who, t, x, y, z, yaw, act='idle', expr='grin', gaze=(0, 0), u=0., talk=0., turn=0., tilt=0., lean=0., walk=None, wink=0., prop=None):
    """Cast: A Angus, L Nell (ep1 looks); G Grandpa, K baker, D bus driver, H kid hero."""
    base = BASE[who]
    A = base == 'A'
    H = who == 'H'
    sit = act in ('sit', 'sleep')
    run = act == 'run'
    bob = .012 * sin(5.3 * t + (0 if A else 2)) + .02 * talk
    if run and walk is not None:
        bob += .06 * abs(sin(walk * 2 * pi))
    if act == 'sleep':
        bob = .015 * sin(1.6 * t)
    hip = .45 if sit else .78
    jumper, trous, shoe = {'A': ('2C3A5E', '3B2A22', '4A2C1C'), 'G': ('9C7A3C', '5E5E66', '4A2C1C'), 'L': ('2E6E73', '2E6E73', '2A2A30'),
                           'K': ('2E6E73', '4A4A55', '2A2A30'), 'D': ('24344F', '24344F', '1A1A1A'), 'H': ('F07A22', '3B5A9A', 'D92B2B')}[who]
    sleeve = jumper
    skin = SKIN[who]
    sc = .7 if H else 1.
    with b.pose(x, y, z, yaw=yaw, scale=sc):
        # legs
        for k in (-1, 1):
            if sit:
                hp = np.array((k * .13, hip, 0), 'f'); kn = np.array((k * .15, hip + .03, .42), 'f'); foot = np.array((k * .16, .07, .5), 'f')
            else:
                ph = 0. if walk is None else walk * 2 * pi + (0 if k == 1 else pi)
                st = 0. if walk is None else sin(ph) * (1.6 if run else 1.)
                lift = 0. if walk is None else max(0., cos(ph)) * (.22 if run else .1)
                foot = np.array((k * .15, .07 + lift, .03 + .2 * st), 'f')
                kn = np.array((k * .145, .43 + lift * .6 + bob, .09 + .1 * st + .03 + (.08 if run else 0)), 'f')
                hp = np.array((k * .13, hip + bob, 0), 'f')
            rod(b, hp, kn, .075, trous); rod(b, kn, foot, .07, trous)
            b.ball(*kn, .08, .08, .08, trous)
            b.ball(foot[0], foot[1] - .02, foot[2] + .07, .2, .13, .3, shoe)
            if H:
                b.b(foot[0], foot[1] - .07, foot[2] + .07, .21, .04, .31, 'F4F1EA')
        with b.pose(0, hip + bob, 0, ax=lean + (.25 if run else 0) + (.12 if act == 'sleep' else 0)):
            # torso
            if who == 'A':
                b.ball(0, .3, 0, .68, .72, .5, jumper)
                for j in range(-3, 4):
                    b.b(.09 * j, .29, .235 - .012 * j * j, .03, .42, .03, '35466E', yaw=.3 * j)
                b.cyl(0, .02, 0, .62, .09, .45, '3B2A22')
                b.b(0, .02, .225, .1, .08, .03, gold)
                b.ball(0, .6, .03, .3, .1, .28, 'B2302B')
                b.cone(0, .5, .19, .14, .18, .03, 'B2302B', az=pi)
            elif who == 'G':
                b.ball(0, .3, 0, .7, .72, .52, jumper)
                b.b(0, .32, .24, .16, .6, .03, 'EDE6D4')
                for j in range(4):
                    b.ball(.1, .14 + .13 * j, .262, .04, .04, .02, '5A3A1A')
                b.ball(0, .6, .03, .32, .1, .3, 'EDE6D4')
            elif who == 'H':
                b.ball(0, .3, 0, .6, .68, .46, jumper)
                b.cyl(0, .03, 0, .56, .1, .42, 'D9681A')
                b.b(0, .14, .215, .34, .14, .04, 'D9681A')
                panel(b, 'hoodie', 0, .36, .235, .22, depth=.02)
                b.ball(0, .62, -.15, .42, .2, .22, 'D9681A')
                for k in (-1, 1):
                    rod(b, (k * .06, .6, .2), (k * .07, .42, .23), .015, 'F4F1EA')
            elif who == 'D':
                b.ball(0, .3, 0, .6, .7, .44, jumper)
                b.b(0, .35, .2, .08, .55, .03, 'EDEDF2')
                b.b(0, .5, .2, .05, .2, .035, 'B02424')
                b.b(-.14, .46, .2, .1, .07, .02, gold, .3)
            else:
                b.ball(0, .3, 0, .58, .7, .44, jumper)
                if who == 'K':
                    # baker apron
                    b.b(0, .2, .2, .44, .66, .05, 'FAF8F0')
                    b.b(0, .48, .22, .3, .02, .03, 'D8D2C4')
                    b.b(0, -.05, .22, .46, .2, .04, 'FAF8F0')
                else:
                    for k in (-1, 1):
                        b.b(k * .15, .32, .185, .19, .52, .08, 'F4D22A', .25, yaw=-k * .3)
                        b.b(k * .15, .24, .228, .2, .045, .012, 'DDE6EE', .5, yaw=-k * .3)
                        b.b(k * .15, .42, .228, .2, .045, .012, 'DDE6EE', .5, yaw=-k * .3)
                        b.b(k * .24, .32, 0, .09, .5, .4, 'F4D22A', .25)
                    b.b(0, .3, -.17, .44, .52, .08, 'F4D22A', .25)
                    b.b(0, .32, -.214, .44, .05, .012, 'DDE6EE', .5)
            # arms
            for k in (-1, 1):
                sh = (k * .27, .56, 0)
                hand = (k * .36, .08 + .02 * sin(3 * t + k), .1)
                out = (k, -.4, -.3)
                if act == 'sit':
                    hand = (k * .3, .1, .32); out = (k, -.4, 0)
                if act == 'sleep':
                    hand = (k * .12, .12, .36); out = (k, -.6, 0)
                if run and walk is not None:
                    sw = sin(walk * 2 * pi + (pi if k == 1 else 0))
                    hand = (k * .32, .22 + .14 * abs(sw), .1 + .38 * sw); out = (k, -.3, -.6)
                if act == 'push':
                    hand = (k * .2, .4 + .02 * sin(9 * t), .55); out = (k, -.6, 0)
                if act == 'fists':
                    hand = (k * .36, .17, .02); out = (k, .2, -.6)
                if act == 'shout':
                    if k == 1:
                        hand = (.14, .93, .37); out = (1, -.5, .2)
                    else:
                        hand = (-.48, .9 + .05 * sin(7 * t), .3); out = (-1, -.2, -.3)
                if act == 'point' and k == 1:
                    f = smooth(u / .25)
                    hand = (.3 + .15 * f, .3 + .7 * f, .2 + .25 * f); out = (1, -.5, -.3)
                if act == 'whack' and k == 1:
                    sw = (u * 3.2) % 1
                    up = smooth(sw / .55); dn = smooth((sw - .55) / .15)
                    hand = (.2, .5 + .55 * up - .6 * dn, .3 + .25 * dn); out = (1, -.3, -.4)
                if act == 'oil' and k == 1:
                    hand = (.15, .45, .5 + .02 * sin(20 * t)); out = (1, -.6, 0)
                if act == 'drop' and k == 1:
                    ph = (u * 5) % 1
                    hand = (.12, .7 - .1 * smooth(ph / .3), .5); out = (1, -.6, 0)
                if act == 'drop' and k == -1:
                    hand = (-.2, .45, .35); out = (-1, -.6, 0)
                if act == 'wave':
                    hand = (k * (.5 + .1 * sin(14 * t + k)), .95, .15); out = (k, 0, -.3)
                if act == 'shrug':
                    f = smooth(u / .3)
                    hand = (k * (.36 + .12 * f), .2 + .3 * f, .25 * f + .05); out = (k, -.5, -.2)
                if act == 'cheer':
                    f = smooth(u / .2)
                    hand = (k * (.36 + .1 * f), .2 + .95 * f + .06 * sin(11 * t + k), .1); out = (k, 0, -.3)
                if act == 'face':
                    hand = (k * .14, .82, .3); out = (k, -.5, -.2)
                if act == 'flop':
                    f = smooth(u / .3)
                    hand = (k * (.5 + .2 * f), .3 + .4 * f, -.1); out = (k, -.4, -.3)
                if act == 'bread' and k == 1:
                    hand = (.18, .42, .5); out = (1, -.7, 0)
                if act == 'flip' and k == 1:
                    f = smooth(u / .3)
                    hand = (.1 + .25 * f, .55, .45); out = (1, -.7, 0)
                el = ik(sh, hand, out)
                rod(b, sh, el, .085, sleeve); b.ball(*el, .09, .09, .09, sleeve)
                rod(b, el, hand, .07, sleeve if who in ('A', 'G', 'H', 'D') else skin)
                b.ball(*hand, .17, .17, .15, {'A': '3A2418', 'G': '3A2418'}.get(who, skin))
                if prop and k == 1:
                    tool(b, prop, hand, t, u)
                if act == 'bread' and k == 1:
                    with b.pose(hand[0], hand[1] + .12, hand[2] + .1):
                        b.ball(0, 0, 0, .5, .22, .24, 'D9A055')
                        for j in range(3):
                            b.b(-.12 + .12 * j, .1, 0, .03, .03, .2, 'B07830', az=.5)
                        panel(b, 's_tomorrow', 0, .02, .14, .12, depth=.02)
            # head
            hs = 1.22 if H else 1.
            with b.pose(0, (.86 if H else .9) + .02 * talk, .02, yaw=turn, az=tilt + (.35 if act == 'sleep' else 0), ax=-.06 * talk * sin(t * 23) + (.2 if act == 'sleep' else 0), scale=hs):
                face(b, who, expr, gaze, t, talk, {'A': 0, 'G': 0, 'H': 7}.get(who, 3), wink)


def head_height(who):
    return {'H': .7 * (.78 + .86) + .03, 'G': 1.69}.get(who, 1.7)
