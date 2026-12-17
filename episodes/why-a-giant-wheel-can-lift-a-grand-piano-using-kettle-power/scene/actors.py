"""Angus (skipper) and Nell (wheel operator). Fully 3D articulated rigs, moving eyes,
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


def face(b, who, expr, gaze, t, talk=0., seed=0, wink=0.):
    m, tilt, lift, open_, ps = EXPR[expr]
    open_ *= blink(t, seed)
    skin = 'F0B184' if who == 'A' else 'B87650'
    # head
    b.ball(0, 0, 0, .64, .62, .60, skin)
    for k in (-1, 1):
        b.ball(k * .31, -.01, 0, .09, .14, .08, skin)
    # nose
    b.ball(0, -.035, .29, .13 if who == 'A' else .1, .11 if who == 'A' else .085, .1, 'E28A6E' if who == 'A' else '9E5F3E')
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
        bc = 'C2592A' if who == 'A' else '2A1A14'
        th = .055 if who == 'A' else .036
        b.b(ex, .19 + lift + .03 * tilt, .272, .17, th, .05, bc, az=-k * tilt)
    # mouth
    mk = m
    if talk > .06:
        mk = 'open' if talk > .42 else 'eh' if talk > .2 else ('smile' if m in ('flat', 'frown', 'grit', 'o') and expr != 'deadpan' else m if m != 'grit' else 'eh')
        if expr in ('deadpan',) and talk > .06:
            mk = 'eh' if talk > .3 else 'flat'
    my = -.14 if who == 'A' else -.135
    panel(b, 'm_' + mk, 0, my, .283, .16 if who == 'A' else .135, ax=-.36, depth=.03)
    for k in (-1, 1):
        b.ball(k * .175, -.055, .225, .12, .075, .06, 'F08A72' if who == 'A' else 'B0603C', .1)
    if who == 'A':
        # mustache + beard (identifier 1)
        for k in (-1, 1):
            b.ball(k * .08, -.062, .3, .17, .07, .08, 'C2592A', az=k * .3)
        for j in range(11):
            a = -1.25 + 2.5 * j / 10
            b.ball(sin(a) * .27, -.2 - .12 * cos(a) ** 2, .09 + .13 * cos(a), .19, .2, .16, 'B84E22' if j % 2 else 'C95C2B')
        b.ball(0, -.37, .15, .34, .24, .24, 'C2592A')
        # tartan flat cap (identifier 2)
        b.ball(0, .27, -.03, .68, .22, .66, 'AC2628')
        b.ball(0, .25, .2, .5, .06, .26, '8A1E20', ax=.1)
        panel(b, 'tartan', 0, .38, -.03, .56, ax=-pi / 2, depth=.06)
        b.ball(0, .385, -.03, .07, .05, .07, '1E2846')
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


def mug(b, x, y, z, col='F4F1EA', steam=0., t=0.):
    with b.pose(x, y, z):
        b.cyl(0, 0, 0, .1, .12, .1, col)
        b.cyl(0, .055, 0, .085, .012, .085, '6B3A1E')
        ring(b, .065, 0, 0, .035, .015, col, 8, ax=0)
        for j in range(5 if steam else 0):
            f = (t * .6 + j / 5) % 1
            b.ball(.06 + .05 * f + .02 * sin(j * 7 + t), .08 + f * .3, -.03, .03 + .05 * f, .03 + .05 * f, .03 + .05 * f, 'FFFFFF', .25 * (1 - f) * steam)


def actor(b, who, t, x, y, z, yaw, act='idle', expr='grin', gaze=(0, 0), u=0., talk=0., turn=0., tilt=0., lean=0., walk=None, wink=0.):
    A = who == 'A'
    bob = .012 * sin(5.3 * t + (0 if A else 2)) + .02 * talk
    hip = .78
    jumper = '2C3A5E' if A else '2E6E73'
    trous = '3B2A22' if A else '2E6E73'
    sleeve = jumper
    with b.pose(x, y, z, yaw=yaw):
        # legs
        for k in (-1, 1):
            ph = 0. if walk is None else walk * 2 * pi + (0 if k == 1 else pi)
            st = 0. if walk is None else sin(ph)
            lift = 0. if walk is None else max(0., cos(ph)) * .1
            foot = np.array((k * .15, .07 + lift, .03 + .2 * st), 'f')
            kn = np.array((k * .145, .43 + lift * .6 + bob, .09 + .1 * st + .03), 'f')
            hp = np.array((k * .13, hip + bob, 0), 'f')
            rod(b, hp, kn, .075, trous); rod(b, kn, foot, .07, trous)
            b.ball(*kn, .08, .08, .08, trous)
            b.ball(foot[0], foot[1] - .02, foot[2] + .07, .2, .13, .3, '4A2C1C' if A else '2A2A30')
        with b.pose(0, hip + bob, 0, ax=lean):
            # torso
            if A:
                b.ball(0, .3, 0, .68, .72, .5, jumper)
                for j in range(-3, 4):
                    b.b(.09 * j, .29, .235 - .012 * j * j, .03, .42, .03, '35466E', yaw=.3 * j)
                b.cyl(0, .02, 0, .62, .09, .45, '3B2A22')
                b.b(0, .02, .225, .1, .08, .03, gold)
                b.ball(0, .6, .03, .3, .1, .28, 'B2302B')
                b.cone(0, .5, .19, .14, .18, .03, 'B2302B', az=pi)
            else:
                b.ball(0, .3, 0, .58, .7, .44, jumper)
                # hi-vis vest (identifier 2)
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
                if act == 'mug' and k == 1:
                    sip = smooth((u - .3) / .2) - smooth((u - .75) / .2)
                    hand = (.2 - .1 * sip, .48 + .42 * sip, .32 + .05 * sip); out = (1, -.7, 0)
                if act in ('walkie', 'mugwalkie') and k == -1:
                    hand = (-.2, .92, .3); out = (-1, -.6, 0)
                if act == 'mugwalkie' and k == 1:
                    hand = (.24, .44, .3); out = (1, -.7, 0)
                if act == 'press' and k == 1:
                    f = smooth(u / .4); p = exp(-((u - .55) / .1) ** 2)
                    hand = (.04, .62 + .1 * (1 - f) - .07 * p, .3 + .34 * f); out = (1, -.6, 0)
                if act == 'shrug':
                    f = smooth(u / .3)
                    hand = (k * (.36 + .12 * f), .2 + .3 * f, .25 * f + .05); out = (k, -.5, -.2)
                if act == 'cheer':
                    f = smooth(u / .2)
                    hand = (k * (.36 + .1 * f), .2 + .95 * f + .06 * sin(11 * t + k), .1); out = (k, 0, -.3)
                if act == 'tray':
                    hand = (k * .24, .42, .42); out = (k, -.6, 0)
                if act == 'cling':
                    hand = (k * .3, .3 + .03 * sin(13 * t + k), .45); out = (k, -.5, 0)
                if act == 'flop':
                    f = smooth(u / .3)
                    hand = (k * (.36 + .05 * f), .08 - .06 * f, .1); out = (k, -.4, -.3)
                el = ik(sh, hand, out)
                rod(b, sh, el, .085, sleeve); b.ball(*el, .09, .09, .09, sleeve)
                rod(b, el, hand, .07, sleeve if A else 'B87650')
                b.ball(*hand, .17, .17, .15, '3A2418' if A else 'A0603E')
                if act in ('mug', 'mugwalkie') and k == 1:
                    mug(b, hand[0], hand[1] + .1, hand[2] + .05, 'E8F0F2' if not A else 'F4F1EA', 1., t)
                if act in ('walkie', 'mugwalkie') and k == -1:
                    b.b(hand[0], hand[1] + .08, hand[2] + .04, .08, .19, .05, '222228')
                    b.cyl(hand[0] - .02, hand[1] + .24, hand[2] + .04, .015, .14, .015, '222228')
                    b.ball(hand[0] + .015, hand[1] + .15, hand[2] + .07, .02, .02, .01, 'FF3020', 2)
            # head
            with b.pose(0, .9 + .02 * talk, .02, yaw=turn, az=tilt, ax=-.06 * talk * sin(t * 23)):
                face(b, who, expr, gaze, t, talk, 0 if A else 3, wink)
