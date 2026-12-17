"""The Falkirk Wheel set, built from procedural primitives in metres (Y up).
Real dimensions where they matter: 24 m lift, 35 m wheel, 21.3 x 6.5 m gondolas, 8 m ring gears."""
from actors import *

AXLE = V(0, 12.4, 0)
R = 12.
LOW_WATER, TOP_WATER = 0., 24.
steelw = 'D6DCE6'
steeld = '9AA3B2'
gear = '6B7383'
conc = 'B9B2A6'
concd = '8E877D'
grass = '6E8F46'
waterc = '2F6E7A'
navy = '1E2846'


def water(b, x, y, z, w, d, col=waterc):
    b.b(x, y - .06, z, w, .12, d, col, -3)


# ---------------------------------------------------------------- static set
def static():
    b = Batch(); r = random.Random(11)
    # docking pit (dry) under the wheel
    b.q(0, -5.2, -1, 40, .4, 32, concd)
    for k in (-1, 1):
        b.q(k * 19.5, -2.3, -1, 3, 6, 32, conc)
    b.q(0, -2.3, -17.5, 42, 6, 3, conc)
    # ground around (quay level y=.6)
    b.q(-60, .3 - 2, 0, 80, 4.6, 70, grass)
    b.q(60, .3 - 2, 0, 80, 4.6, 70, grass)
    b.q(0, .3 - 2, -45, 200, 4.6, 54, grass)
    for k in (-1, 1):
        b.q(k * 21.5, .45, -1, 1.2, .3, 32, 'D8D2C6')
    b.q(0, .45, -16.6, 44, .3, 1.2, 'D8D2C6')
    # lower basin
    b.q(0, -2.2, 42, 44, .4, 58, '35514E')
    water(b, 0, LOW_WATER, 42, 44, 58)
    for k in (-1, 1):
        b.q(k * 23, -.8, 42, 2, 2.8, 58, conc)
        b.q(k * 23, .65, 42, 2.2, .1, 58, 'D8D2C6')
    b.q(-12, -.8, 14.2, 20, 2.8, 1.2, conc); b.q(12, -.8, 14.2, 20, 2.8, 1.2, conc)
    b.q(0, -1.1, 71.5, 46, 2.2, 1.5, conc)
    # banks and far ground beyond basin
    b.q(0, -1.2, 100, 260, 3.4, 56, grass)
    b.q(-75, -1.2, 45, 60, 3.4, 60, grass); b.q(75, -1.2, 45, 60, 3.4, 60, grass)
    # lower seal channel (connects basin to the lower gondola gate)
    water(b, 0, LOW_WATER, 12.35, 6.4, 3.5)
    b.q(0, -3, 12.35, 6.4, .3, 3.5, conc)
    for k in (-1, 1):
        b.q(k * 3.45, -1.25, 12.35, .5, 3.7, 3.5, conc)
    # basin gate frame
    for k in (-1, 1):
        b.q(k * 3.9, 1.6, 14.7, .6, 5, .9, steeld)
    b.q(0, 4.0, 14.7, 8.4, .5, .9, steeld)
    # floating jetty on +X with plank deck
    for j in range(36):
        b.b(3.0, .52, 14.9 + j * .5, 2.6, .1, .46, r.choice(['A77B52', '9C6F48', 'B28456']), -1)
    for j in range(7):
        b.cyl(4.35, .2, 15 + j * 3, .22, 1.2, .22, '5B4636')
        b.cyl(1.65, .2, 15 + j * 3, .22, 1.2, .22, '5B4636')
    for j in range(4):
        b.cyl(4.2, .9, 16 + j * 5, .18, .7, .18, '2B2B33')
        b.ball(4.2, 1.27, 16 + j * 5, .26, .14, .26, '2B2B33')
    # lamp posts on the jetty
    for z in (18.5, 27):
        b.cyl(4.1, 2.2, z, .09, 3.4, .09, navy)
        b.b(4.1, 4.05, z, .34, .5, .34, 'FFC96A', 2.2)
        b.cone(4.1, 4.45, z, .5, .3, .5, navy)
    # plinth for the bust (bust itself animates)
    # ---------------------------------------------------- aqueduct (top)
    z0, z1 = -14.2, -150
    L = z0 - z1; zc = (z0 + z1) / 2
    water(b, 0, TOP_WATER, zc, 6.4, L)
    b.q(0, 22.4, zc, 7.4, 1.6, L, conc)
    for k in (-1, 1):
        b.q(k * 3.45, 24.1, zc, .5, 1.8, L, 'CFC8BC')
    b.q(4.95, 24.7, zc, 2.5, .4, L, 'D8D2C6')
    for j in range(int(L // 2.2)):
        b.cyl(6.1, 25.35, z0 - j * 2.2, .07, .9, .07, navy)
    b.q(6.1, 25.8, zc, .1, .1, L, navy)
    for j in range(10):
        z = -22 - j * 13
        for k in (-1, 1):
            b.q(k * 2.8, 10.7, z, 1.6, 22, 2.2, conc)
        b.q(0, 20.6, z, 7.4, 2.2, 2.6, conc)
        for i in range(9):
            a = pi * (i + .5) / 9
            b.b(0, 21.1 - 2.5 * sin(a) * .0 - 4.2 + 4.2 * sin(a), z - 6.5 * cos(a) - 6.5, 7.2, .7, 1.6, 'C4BDB1', az=0, ax=-a + pi / 2)
    # top seal channel + walkway
    water(b, 0, TOP_WATER, -12.4, 6.4, 3.6)
    b.q(0, 22.4, -12.4, 7.4, 1.6, 3.6, conc)
    for k in (-1, 1):
        b.q(k * 3.45, 24.1, -12.4, .5, 1.8, 3.6, 'CFC8BC')
    b.q(4.95, 24.7, -12.6, 2.5, .4, 4, 'D8D2C6')
    for k in (-1, 1):
        b.q(k * 3.9, 26.4, -14.2, .6, 5, .9, steeld)
    b.q(0, 28.8, -14.2, 8.4, .5, .9, steeld)
    # booth platform + booth
    b.q(8.3, 24.7, -18.5, 7, .4, 9, 'D8D2C6')
    b.q(8.3, 12.2, -19, 4, 24.6, 4, conc)
    with b.pose(7.3, 24.9, -18.8):
        b.b(0, 1.6, -2.9, 6.4, 3.2, .2, 'E9E1D2')
        for k in (-1, 1):
            b.b(k * 3.1, 1.6, -.8, .2, 3.2, 4.4, 'E9E1D2')
        b.b(0, 3.3, -.6, 6.8, .25, 5.2, navy)
        b.b(0, 2.95, 1.9, 6.8, .5, .2, navy)
        panel(b, 'sign', 0, 2.95, 2.02, .44, depth=.005)
        # counter
        b.b(.35, .5, 1.4, 5.3, 1.0, .8, '8C5A3A', -1)
        b.b(.35, 1.03, 1.4, 5.5, .07, .9, 'C99766')
        # console
        b.b(0, 1.2, 1.15, 1.0, .3, .55, '30363F', ax=-.25)
        b.cyl(0, 1.3, 1.25, .38, .08, .38, 'F2C23C')
        # back shelf, window with warm light
        b.b(0, 1.9, -2.75, 4.5, 1.1, .06, 'FFD48A', 1.2)
        for j in range(5):
            b.b(-1.8 + .9 * j, 1.9, -2.71, .06, 1.1, .08, navy)
        b.b(-2.5, 2.9, -2.6, .3, .3, .3, 'FFC96A', 2.4)
    # ------------------------------------------------- landscape
    for i in range(170):
        while True:
            x = r.uniform(-140, 140); z = r.uniform(-160, 160)
            if not (abs(x) < 30 and -30 < z < 80) and not (abs(x) < 12 and z < -10):
                break
        h = r.uniform(4, 11); y = .6 if abs(z - 42) > 34 or abs(x) > 26 else .6
        b.cyl(x, y + h * .2, z, .35, h * .4, .35, '4A3428')
        for j in range(3):
            b.cone(x, y + h * (.25 + .2 * j), z, h * (.62 - .14 * j), h * .5, h * (.62 - .14 * j), r.choice(['2F5A2E', '3B6B34', '2C5230', '4A7A3A']))
    for i in range(16):
        a = i / 16 * 2 * pi
        b.ball(cos(a) * 230, -10, sin(a) * 230, 150, r.uniform(40, 80), 110, r.choice(['5D7F4A', '6A8A55', '546F45']), yaw=a)
    # visitor centre (wedge)
    with b.pose(-38, .6, 30, yaw=.5):
        for j in range(8):
            b.b(0, 1 + j * .55, -j * .9, 14, 1.1, 1.0, 'E3DED4')
        b.b(0, 2.4, 1.2, 14, 4.6, .15, 'A9D4E6', .3)
        for j in range(7):
            b.b(-6 + 2 * j, 2.4, 1.3, .15, 4.6, .2, navy)
    return b.freeze()


# ---------------------------------------------------------------- dynamic parts
def lobe(b):
    """One end of a double-headed-axe arm, pointing +Y (local)."""
    # ring around the gondola end
    for j in range(32):
        a = (j + .5) * 2 * pi / 32
        b.q(4.6 * cos(a), 12 + 4.6 * sin(a), 0, 4.6 * 2 * pi / 32 * 1.15, 1.2, .9, steelw, az=a + pi / 2)
    # tapered spine
    for j in range(6):
        y = 3 + j * .85
        w = 3.6 - j * .3
        b.q(0, y, 0, w, .95, .95, steelw)
    # curved blade (the "beard" of the axe)
    pts = []
    for j in range(23):
        f = j / 22
        ph = -.32 + 1.75 * f
        rad = 16.6 - 8.6 * max(0, f - .45) ** 1.6
        pts.append((-rad * sin(ph), rad * cos(ph), 2.4 * (1 - f) ** .8 + .35))
    for (x0, y0, w0), (x1, y1, w1) in zip(pts, pts[1:]):
        L = sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2)
        b.q((x0 + x1) / 2, (y0 + y1) / 2, 0, L * 1.2, (w0 + w1) / 2, .85, steelw, az=atan2(y1 - y0, x1 - x0))
    # inner bracing arc and struts
    for j in range(10):
        f = j / 9
        ph = .2 + 1.1 * f
        rad = 9.2 - 2.4 * f
        b.q(-rad * sin(ph), rad * cos(ph), 0, 1.45, .55, .7, steeld, az=ph)
    for ph in (.35, .8, 1.2):
        x0, y0 = -3.4 * sin(ph), 3.4 * cos(ph)
        rad = 16.2 - 8.6 * max(0, (ph + .32) / 1.75 - .45) ** 1.6
        x1, y1 = -rad * sin(ph), rad * cos(ph)
        rod(b, (x0, y0, 0), (x1, y1, 0), .32, steeld)


def toothed(b, x, y, z, r, teeth, spin, col=gear, depth=.6, hub=True, disc=True):
    with b.pose(x, y, z, az=spin):
        if disc:
            b.cyl(0, 0, 0, 2 * r * .93, depth, 2 * r * .93, col, ax=pi / 2)
        else:
            ring(b, 0, 0, 0, r * .9, .45, col, 40)
        for j in range(teeth):
            a = 2 * pi * j / teeth
            b.b((r * .97) * cos(a), (r * .97) * sin(a), 0, .32 * r / 4 + .12, 2 * pi * r / teeth * .5, depth * .95, col, az=a)
        if hub:
            b.cyl(0, 0, .1, r * .5, depth * 1.1, r * .5, 'F2B13C', ax=pi / 2)
            for j in range(6):
                a = j * pi / 3
                b.b(r * .55 * cos(a), r * .55 * sin(a), .2, r * .7, .25, .2, '3E4552', az=a)


def gondola_pos(theta, which=0):
    a = theta + pi * which
    return V(R * sin(a), AXLE[1] - R * cos(a), 0)


def gondola(b, P, door_near, door_far, gauge=True, level=0.):
    """door_near: +Z end lowered amount (0 closed..1 open); door_far: -Z end."""
    with b.pose(*P):
        b.cyl(0, -2.45, 0, 6.5, 21.3, 3.2, steelw, ax=pi / 2)
        for k in (-1, 1):
            b.b(k * 3.1, -.55, 0, .36, 3.1, 21.3, steelw)
            b.b(k * 3.25, .95, 0, .5, .12, 21.3, steeld)
            for j in range(12):
                b.cyl(k * 3.25, 1.35, -10 + j * 1.82, .06, .7, .06, navy)
            b.b(k * 3.25, 1.7, 0, .07, .07, 21.3, navy)
            for j in range(7):
                b.b(k * 3.32, -.6, -9 + j * 3, .14, 2.9, .22, steeld)
        b.b(0, -1.9, 0, 6.0, .2, 21.0, '5E6B70')
        water(b, 0, -.4 + level, 0, 5.84, 21.1)
        for zz, op in ((10.6, door_near), (-10.6, door_far)):
            b.b(0, -.6 - 3.2 * op, zz, 6.1, 3.0, .3, steeld)
            b.b(0, .9 - 3.2 * op, zz, 6.2, .18, .4, 'F2B13C')
        for zz in (-11.3, 11.3):
            ring(b, 0, 0, zz, 3.95, .5, steeld, 26)
            for j in range(8):
                a = j * pi / 4
                rod(b, (3.9 * cos(a), 3.9 * sin(a), zz), (3.9 * cos(a), 3.9 * sin(a), zz * 1.23), .14, steeld)
        toothed(b, 0, 0, 13.6, 4., 48, 0., hub=False, depth=.5, disc=False)
        if gauge:
            panel(b, 'gauge', -2.88, -.4, 8.6, 1.6, yaw=pi / 2, depth=.005)


def wheel(b, theta, doors=(1, 0, 0, 0), level=(0., 0.)):
    """doors: lower-near, lower-far for gondola A; same for B."""
    # axle (with bolt ring so rotation reads)
    with b.pose(*AXLE, az=theta):
        b.cyl(0, 0, 0, 3.8, 29, 3.8, steeld, ax=pi / 2)
        for k in (-1, 1):
            with b.pose(0, 0, k * 12.9):
                b.cyl(0, 0, 0, 7.2, 1.5, 7.2, steelw, ax=pi / 2)
                for j in range(12):
                    a = j * pi / 6
                    b.ball(2.9 * cos(a), 2.9 * sin(a), k * .8, .3, .3, .3, 'F2B13C')
                lobe(b)
                with b.pose(az=pi):
                    lobe(b)
    # gear train on the +Z face: fixed sun gear, idlers spin 3x, ring gears stay level
    toothed(b, AXLE[0], AXLE[1], 13.6, 4., 48, 0.)
    for s in (0, 1):
        a = theta + pi * s
        c = AXLE + V(6 * sin(a), -6 * cos(a), 0)
        toothed(b, c[0], c[1], 13.6, 2., 24, 3 * theta + pi / 24 * s, '4A5161')
        with b.pose(*AXLE, az=a):
            b.b(0, -6, 13.35, 1.2, 1.2, .6, steeld)
    # gondolas
    for s in (0, 1):
        gondola(b, gondola_pos(theta, s), doors[2 * s], doors[2 * s + 1], True, level[s])


def kettle(b, x, y, z, col, whistle, t, seed):
    with b.pose(x, y, z):
        b.cyl(0, .13, 0, .3, .26, .3, col)
        b.ball(0, .27, 0, .3, .14, .3, col)
        b.ball(0, .35, 0, .07, .06, .07, '222228')
        b.cone(.17, .19, 0, .07, .2, .07, col, az=-1.0)
        ring(b, -.17, .2, 0, .09, .03, '222228', 10)
        b.cyl(0, .01, 0, .32, .03, .32, '222228')
        if whistle > 0:
            for j in range(8):
                f = (t * 1.7 + j / 8 + seed * .13) % 1
                s = .04 + .16 * f
                b.ball(.27 + f * .25, .3 + f * .6 + .05 * sin(j + t * 3), .04 * sin(j * 3), s, s * .8, s, 'F4F8FF', .4 * whistle * (1 - f))
            b.ball(.0, .52, 0, .02, .02, .02, 'FF5533', 1.5 * whistle)


KETTLES = ['C8372D', '2F6F9F', 'E2B23A', '3E8E5A', 'D0D4DA', 'B05FA0', 'E2793A', '2B2B33']


def kettles(b, t, on):
    """Eight kettles along the booth counter (world)."""
    for i, col in enumerate(KETTLES):
        x = 7.3 + (-2.1 + .42 * i if i < 4 else .84 + .42 * (i - 4))
        kettle(b, x, 25.98, -17.25, col, on[i], t, i)


def piano(b, x, y, z, yaw=0, lid=1., keys_down=0.):
    """Grand piano; origin at floor centre, keyboard facing +Z."""
    with b.pose(x, y, z, yaw=yaw):
        for px, pz in ((-.6, .55), (.6, .55), (0, -.85)):
            b.cyl(px, .35, pz, .11, .7, .11, '15131A')
        b.b(0, .82, 0, 1.45, .34, 1.4, '15131A')
        b.cyl(-.15, .82, -.75, 1.15, .34, .9, '15131A')
        b.b(0, 1.0, .03, 1.4, .02, 1.36, '26222C', .1)
        with b.pose(0, 1.0, .6, ax=-.65 * lid):
            b.b(0, 0, -.68, 1.42, .03, 1.38, '201C26', .15)
        b.rod = None
        rod(b, (.55, 1.0, -.2), (.55, 1.0 + .95 * lid, -.55 * lid - .2), .025, '15131A')
        b.b(0, .73, .82, 1.45, .2, .32, '15131A')
        panel(b, 'keys', 0, .84, .88, .2, ax=-pi / 2 + .05, w=1.3, depth=.005)
        b.b(0, 1.05, .74, 1.0, .25, .05, '15131A')
        b.b(0, .48, 1.35, .9, .07, .4, '15131A')
        for k in (-1, 1):
            b.cyl(k * .38, .22, 1.35, .06, .45, .06, '15131A')


def boat(b, x, y, z, t, rock=0.):
    """Narrowboat, waterline origin, bow toward -Z. 12 m long."""
    with b.pose(x, y + .02 * sin(t * 1.7), z, az=rock * .02 * sin(t * 1.3), ax=.006 * sin(t * 1.1)):
        b.b(0, .05, .4, 2.1, .9, 11.2, '1F4D3A')
        b.ball(0, .05, -5.15, 2.1, .9, 2.4, '1F4D3A')
        b.b(0, .42, .4, 2.14, .14, 11.2, '9E2A22')
        b.ball(0, .42, -5.15, 2.14, .14, 2.44, '9E2A22')
        b.b(0, .5, .4, 2.16, .04, 11.2, 'F2B13C')
        b.b(0, .36, -3.7, 1.9, .05, 3.6, 'A77B52', -1)
        # cabin
        b.b(0, 1.0, 1.4, 1.9, 1.05, 7.4, '1F4D3A')
        b.b(0, 1.56, 1.4, 1.98, .08, 7.5, '9E2A22')
        for j in range(5):
            for k in (-1, 1):
                b.b(k * .96, 1.08, -1.5 + j * 1.45, .04, .45, .62, 'FFD48A', .9)
                b.b(k * .975, 1.08, -1.5 + j * 1.45, .03, .55, .72, 'F2B13C')
        b.cyl(.4, 1.95, 3.6, .14, .7, .14, '222228')
        b.cyl(.4, 2.33, 3.6, .2, .06, .2, 'F2B13C')
        for j, c in enumerate(('C8372D', 'E2B23A', '7A4FA0')):
            b.cyl(-.4, 1.72, 1.4 + j * .6, .3, .25, .3, '8C5A3A')
            b.ball(-.4, 1.9, 1.4 + j * .6, .3, .2, .3, c)
        # stern + tiller
        b.b(0, .36, 5.6, 1.9, .05, 1.2, 'A77B52', -1)
        rod(b, (0, .9, 6.3), (0, 1.2, 5.2), .04, 'F2B13C')
        b.ball(0, 1.22, 5.15, .08, .08, .08, 'F2B13C')
        # fenders
        for j in range(4):
            for k in (-1, 1):
                b.ball(k * 1.1, .15, -3 + j * 2.6, .14, .35, .2, '2B2B33')


def bust(b, t, wink=0.):
    with b.pose(5.0, 1.8, 15.0, yaw=-.9):
        mar = 'EFE8DC'
        b.b(0, -.6, 0, .9, 1.2, .9, '5A6B7A')
        b.b(0, -1.14, 0, 1.1, .14, 1.1, '46525E')
        b.b(0, -.02, 0, 1.0, .1, 1.0, '46525E')
        b.b(0, 0, 0, .55, .12, .4, mar)
        b.ball(0, .2, 0, .62, .36, .36, mar)
        b.ball(0, .62, 0, .4, .46, .42, mar)
        for j in range(9):
            a = -1.1 + 2.2 * j / 8
            b.ball(sin(a) * .17, .48 - .05 * cos(a), .1 + .09 * cos(a), .12, .2, .1, 'E6DED0')
        b.ball(0, .66, .2, .1, .14, .1, mar)
        b.b(0, .77, .17, .26, .05, .06, 'E3DACB')
        for k in (-1, 1):
            o = (1 - wink) if k == 1 else 1
            b.ball(k * .085, .725, .185, .085, max(.01, .055 * o), .03, '6F665D')
            b.ball(k * .2, .62, -.02, .09, .14, .09, 'E3DACB')
        for j in range(10):
            a = j / 9 * pi
            b.ball(cos(a) * .19, .86 + .02 * sin(j * 2), -sin(a) * .16 - .02, .12, .1, .12, 'E3DACB')
        b.b(-.12, .22, .17, .5, .08, .08, 'E3DACB', az=.6)
        panel(b, 'plaque', 0, -.5, .48, .2, depth=.004)
        for j in range(14):
            a = j / 13 * pi
            b.ball(cos(a) * .2, .82 + .03 * sin(a), -sin(a) * .2 + .03, .07, .04, .05, '7A9A4E')
