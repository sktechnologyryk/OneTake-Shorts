"""Penny Clock town: a square with an original clock tower, bakery, bench, bus stop and road,
plus the tower interior (stair shaft, clock room, gear train, pendulum with its penny tray). Metres, Y up.
Layout (top view): tower at the origin, dial on its +Z face; the square lies on +Z; road runs along X at z=16."""
from actors import *

stone = 'E6D6B0'
stoned = 'C9B68C'
trim = 'D6A848'
roofc = '3E7A5A'
cobble = 'B9A98C'
cobbled = 'A8977A'
road = '4A4A52'
gear = '8A7350'
brass = 'D6A848'
iron = '3A3A42'

TW = 8.        # tower width
DIAL_Y = 34.   # dial centre height
DIAL_R = 3.0
PIV = V(0, 37.6, 0)     # pendulum pivot
PEND_L = 6.4
TRAY_D = 5.2            # tray distance below pivot (tray at y 32.4)
TRAY_Z = .42            # the tray sits on a bracket in front of the rod

ROOM_Y = 30.            # clock-room floor
CRATE = V(-2.8, ROOM_Y + .15, -.35)
BENCH = V(-3.2, 0, 9.5)
STOP = V(5.5, 0, 13.0)
BAKERY = V(-9.5, 0, 6.5)
ROAD_Z = 16.5


def toothed(b, x, y, z, r, teeth, spin, col=gear, depth=.3, hub=True, ax=0., yaw=0.):
    with b.pose(x, y, z, yaw=yaw, ax=ax, az=spin):
        b.cyl(0, 0, 0, 2 * r * .93, depth, 2 * r * .93, col, ax=pi / 2)
        for j in range(teeth):
            a = 2 * pi * j / teeth
            b.b(r * .97 * cos(a), r * .97 * sin(a), 0, .12 + r * .06, 2 * pi * r / teeth * .5, depth * .95, col, az=a)
        if hub:
            b.cyl(0, 0, .05, r * .45, depth * 1.2, r * .45, brass, ax=pi / 2)
            for j in range(4):
                b.b(0, 0, .06, r * 1.5, .1, depth * 1.05, '6E5A3C', az=j * pi / 4)


def window(b, x, y, z, w, h, yaw=0., glow=0.):
    with b.pose(x, y, z, yaw=yaw):
        b.b(0, 0, 0, w + .2, h + .2, .12, 'F4EEDC')
        b.b(0, 0, .03, w, h, .1, '6FA8C8' if not glow else 'FFD58A', .35 + glow)
        b.b(0, 0, .07, .06, h, .05, 'F4EEDC'); b.b(0, 0, .07, w, .06, .05, 'F4EEDC')


def house(b, x, z, w, h, d, col, roof, r, yaw=0.):
    with b.pose(x, 0, z, yaw=yaw):
        b.q(0, h / 2, 0, w, h, d, col)
        b.q(0, h + .15, 0, w + .3, .3, d + .3, 'EFE7D6')
        with b.pose(0, h + .3, 0):
            b.b(0, .9, 0, w + .2, .1, d * .78, roof, az=0, ax=.0)
            b.cone(0, 0, 0, w * 1.0, 1.8, d * 1.05, roof)
        for i in range(max(1, int(w // 2.2))):
            for j in range(max(1, int(h // 3) - 0)):
                if j == 0 and i == 0:
                    continue
                window(b, -w / 2 + 1.3 + i * 2.2, 1.8 + j * 2.8, d / 2 + .02, 1.1, 1.4, 0, .5 if r.random() < .2 else 0)
        b.b(-w / 2 + 1.0, 1.1, d / 2 + .03, 1.0, 2.2, .1, r.choice(['7A3A2A', '2E5A7A', '3E6A3A']))


# ---------------------------------------------------------------- static set
def static():
    b = Batch(); r = random.Random(7)
    # ground: cobbled square + far ground
    b.q(0, -.5, 30, 260, 1., 200, '7E9A56')
    b.q(0, -.02, 6, 34, .04, 24, cobble)
    for i in range(-16, 17):
        for j in range(-5, 18):
            if (i + j) % 3 == 0:
                b.b(i + .5 * (j % 2), .005, j, .9, .02, .9, cobbled)
    # road + pavements
    b.q(0, -.01, ROAD_Z, 140, .04, 6, road)
    for i in range(-30, 31):
        b.b(i * 2.5, .02, ROAD_Z, 1.2, .02, .16, 'F2F2EA')
    b.q(0, .08, ROAD_Z - 3.4, 140, .16, .8, 'CFC8BA')
    b.q(0, .08, ROAD_Z + 3.4, 140, .16, .8, 'CFC8BA')
    # ---------------------------------------------- tower (hollow, walls .5 thick)
    h0, h1 = 0., ROOM_Y + 8.4
    hw = TW / 2
    t = .5
    # back and side walls (full height)
    b.q(0, h1 / 2, -hw + t / 2, TW, h1, t, stone)
    for k in (-1, 1):
        # side walls with a small window hole in the clock room (y 31.6..33.6, z -0.9..0.9)
        b.q(k * (hw - t / 2), 15.6, 0, t, 31.2, TW, stone)
        b.q(k * (hw - t / 2), (34.2 + h1) / 2, 0, t, h1 - 34.2, TW, stone)
        b.q(k * (hw - t / 2), 32.7, -2.75, t, 3., 2.5, stone)
        b.q(k * (hw - t / 2), 32.7, 2.75, t, 3., 2.5, stone)
        b.q(k * (hw + .05), 31.15, 0, .7, .2, 3.3, trim)
    # front wall: door hole (x -1..1, y 0..3), dial hole (|x|<3.1, y 30.9..37.1)
    fz = hw - t / 2
    b.q(-2.5, 1.5, fz, 3., 3., t, stone); b.q(2.5, 1.5, fz, 3., 3., t, stone)
    b.q(0, (3 + 30.9) / 2, fz, TW, 30.9 - 3, t, stone)
    b.q(-3.55, 34, fz, .9, 6.2, t, stone); b.q(3.55, 34, fz, .9, 6.2, t, stone)
    b.q(0, (37.1 + h1) / 2, fz, TW, h1 - 37.1, t, stone)
    # interior paint (warm) on the inside faces
    b.q(0, h1 / 2, -hw + t + .01, TW - 2 * t, h1, .02, 'D9C49A')
    # trim bands, corner buttresses, slit windows (outside)
    for y in (3.4, 12, 20, 29.6, 38.6):
        c = trim if y in (29.6, 38.6) else stoned
        for k in (-1, 1):   # a ring of four strips on the OUTSIDE only (the shaft stays open for the camera)
            b.q(0, y, k * (hw + .05), TW + .5, .5, .4, c)
            b.q(k * (hw + .05), y, 0, .4, .5, TW + .5, c)
    for kx in (-1, 1):
        for kz in (-1, 1):
            b.q(kx * hw, h1 / 2, kz * hw, 1., h1 + .2, 1., stoned)
            b.cone(kx * hw, h1 + 1.3, kz * hw, .9, 2.6, .9, roofc)
            b.ball(kx * hw, h1 + 2.7, kz * hw, .3, .3, .3, trim, .4)
    for y in (7, 15, 23):
        for k in (-1, 1):
            window(b, k * 2.2, y, hw + .02, .7, 2.2)
    # door frame + door (door itself animates)
    b.q(0, 3.2, hw + .1, 2.6, .4, .4, trim)
    for k in (-1, 1):
        b.q(k * 1.15, 1.5, hw + .1, .3, 3., .4, trim)
    # belfry + roof
    b.q(0, h1 + .5, 0, TW + .3, 1., TW + .3, stoned)
    for kx in (-1, 0, 1):
        for kz in (-1, 1):
            b.q(kx * 2.7, h1 + 2.6, kz * hw, .7, 3.2, .7, stone)
            b.q(kz * hw, h1 + 2.6, kx * 2.7, .7, 3.2, .7, stone)
    b.q(0, h1 + 4.4, 0, TW + .4, .6, TW + .4, trim)
    b.cone(0, h1 + 4.7, 0, TW * 1.05, 7.5, TW * 1.05, roofc)
    b.cyl(0, h1 + 12.6, 0, .12, 1.6, .12, trim, .3)
    b.ball(0, h1 + 13.4, 0, .4, .4, .4, trim, .5)
    # side and back dials (static decorative; front dial animates)
    for yaw in (-pi / 2, pi):
        with b.pose(0, DIAL_Y, 0, yaw=yaw):
            b.b(0, 0, hw + .05, 6.6, 6.6, .2, trim)
            panel(b, 'dial', 0, 0, hw + .17, 6.0, depth=.03)
            b.b(0, .9, hw + .2, .2, 1.9, .05, iron); b.b(.6, -.3, hw + .2, .16, 1.3, .05, iron, az=-2.2)
    # ---------------------------------------------- interior
    # ground floor
    b.q(0, .03, 0, TW - 1, .06, TW - 1, 'A88A62')
    # spiral stair around the walls (y 0..ROOM_Y), central shaft kept clear for the camera
    n = 96
    for i in range(n):
        a = i * 2 * pi / 16
        y = (i + 1) * ROOM_Y / n
        with b.pose(0, y, 0, yaw=a):
            b.b(0, -.1, 2.75, 1.0, .2, 1.4, 'B08A5C')
            b.cyl(.0, .45, 3.35, .05, 1.0, .05, iron)
    # shaft walls: stone courses, wall lamps and slit windows so the climb reads clearly
    for y in np.arange(1.5, ROOM_Y, 1.5):
        for k in (-1, 1):
            b.b(k * (hw - t - .02), y, 0, .04, .12, TW - 2 * t, 'C2A878')
            b.b(0, y, k * (hw - t - .02), TW - 2 * t, .12, .04, 'C2A878')
    for j, y in enumerate(np.arange(3.0, ROOM_Y, 3.0)):
        a_ = j * pi / 2 + .6
        x, z = (hw - t - .15) * np.sign(sin(a_)), (hw - t - .15) * np.sign(cos(a_))
        b.ball(x, y + 1.2, z, .35, .35, .35, 'FFD58A', 2.2)
        b.b(x * .99, y - .2, z * .99, .5 if abs(x) < abs(z) else .06, 1.6, .06 if abs(x) < abs(z) else .5, '9FD0F0', .9)
    # handrail posts' rail every few steps
    for i in range(0, n, 4):
        a = i * 2 * pi / 16; y = (i + 1) * ROOM_Y / n
        b.ball(3.35 * sin(a), y + .95, 3.35 * cos(a), .1, .1, .1, brass, .3)
    # clock-room floor with a central hole for the pendulum (|x|,|z| < 1.3)
    for (x, z, w, d) in ((-2.45, 0, 2.3, TW - 1), (2.45, 0, 2.3, TW - 1), (0, -2.45, 2.6, 2.3), (0, 2.45, 2.6, 2.3)):
        b.q(x, ROOM_Y, z, w, .3, d, '8A6A44')
    # floor planks
    for i in range(-3, 4):
        b.b(i * 1.0, ROOM_Y + .16, -2.45, .04, .02, 2.3, '6E5236')
    # railing around the hole
    for k in (-1, 1):
        b.b(0, ROOM_Y + .9, k * 1.35, 2.7, .08, .08, brass, .2)
        for kk in (-1, 1):
            b.cyl(kk * 1.35, ROOM_Y + .45, k * 1.35, .07, .9, .07, brass, .2)
    # the hero's crate
    b.q(CRATE[0], CRATE[1] + .3, CRATE[2], .75, .6, .75, 'A8844E')
    b.b(CRATE[0], CRATE[1] + .3, CRATE[2] + .38, .7, .08, .02, '7A5A30')
    b.b(CRATE[0], CRATE[1] + .3, CRATE[2] + .38, .08, .55, .02, '7A5A30')
    # clock-room ceiling (pivot beam)
    b.q(0, ROOM_Y + 8.2, 0, TW - 1, .3, TW - 1, '6E5236')
    b.q(0, PIV[1] + .35, 0, TW - 1, .5, .5, '5A4430')
    b.cyl(0, PIV[1] + .1, 0, .3, .4, .3, iron, ax=pi / 2)
    # movement frame (the iron bed holding the gear train), behind the pendulum
    b.q(0, ROOM_Y + .45, -2.9, 5.6, .3, 1.2, iron)
    for k in (-1, 1):
        b.q(k * 2.6, ROOM_Y + 2.45, -2.9, .3, 4., 1.2, iron)
    b.q(0, ROOM_Y + 4.45, -2.9, 5.6, .3, 1.2, iron)
    # drive rods from movement to dial hands
    b.cyl(0, DIAL_Y, 1.0, .1, 5.0, .1, '9AA0AA', .2, ax=pi / 2)
    # brass plaque (fact) on the left wall inside
    with b.pose(-hw + t + .03, 32.75, 1.7, yaw=pi / 2):
        b.b(0, 0, -.03, 1.35, 1.85, .04, brass, .2)
        panel(b, 's_fact', 0, 0, 0, 1.7, depth=.04)
    # lamps in the clock room
    for k in (-1, 1):
        b.ball(k * 3.2, ROOM_Y + 3.6, -3.2, .3, .3, .3, 'FFD58A', 2.)
    # ---------------------------------------------- town
    # bakery (front faces +Z), building at BAKERY
    bx, bz = BAKERY[0], BAKERY[2]
    b.q(bx, 3.5, bz - 3, 6.4, 7, 6, 'E9B7A0')
    b.q(bx, 7.15, bz - 3, 6.7, .3, 6.3, 'FFF3E4')
    b.cone(bx, 7.3, bz - 3, 6.8, 2.2, 6.6, 'B04A3A')
    with b.pose(bx, 0, bz + .02):
        b.q(-1.9, 1.6, 0, 2.2, 1.8, .1, 'FFD58A', 1.2)         # shop window
        for i in range(3):
            b.ball(-2.6 + i * .7, 1.25, .2, .5, .22, .25, 'D9A055')
            b.ball(-2.6 + i * .7, 1.75, .2, .35, .35, .3, 'C98A45')
        b.q(-1.9, .35, 0, 2.4, .7, .2, '7A3A2A')
        panel(b, 's_bakery', 0, 4.2, .12, .9, depth=.05)
        window(b, -1.7, 5.2, .05, 1.2, 1.3); window(b, 1.7, 5.2, .05, 1.2, 1.3)
        # striped awning
        for i in range(8):
            b.b(-2.8 + i * .8, 3.25, .75, .8, .1, 1.6, 'D6453A' if i % 2 else 'FFF7EC', ax=-.35)
        b.q(1.6, 1.4, .0, 1.5, 2.8, .12, '5A2E1E')            # door frame (door animates)
    # bench (Grandpa sits at BENCH, facing +Z)
    with b.pose(*BENCH):
        b.b(0, .45, 0, 2.2, .1, .55, '9C6A3C')
        b.b(0, .85, -.28, 2.2, .5, .08, '9C6A3C', ax=-.15)
        for k in (-1, 1):
            b.b(k * .95, .22, 0, .1, .45, .5, iron)
        # lamp post next to the bench
        b.cyl(1.6, 2.0, -.2, .1, 4.0, .1, iron)
        b.b(1.6, 4.1, -.2, .4, .55, .4, 'FFD58A', 1.6)
        b.cone(1.6, 4.5, -.2, .55, .35, .55, iron)
    # bus stop
    with b.pose(*STOP):
        b.cyl(1.2, 1.5, 1.2, .08, 3.0, .08, iron)
        panel(b, 's_busstop', 1.2, 3.1, 1.25, .55, depth=.04)
    # houses around the square and along the road
    for (x, z, w, h, d, c, rf, yaw) in [(-16, 0, 6, 8, 6, 'F2D6A2', '8A4A3A', 0), (-16, 8, 5, 6, 6, 'B9D2C2', '5A5A6A', pi / 2),
                                        (12, -1, 6, 9, 6, 'D8C2E0', '5A4A6A', 0), (16, 7, 5, 7, 6, 'F4C6A0', '8A4A3A', -pi / 2),
                                        (-22, -10, 7, 10, 7, 'E9DCC0', '4A6A8A', 0), (20, -12, 8, 11, 7, 'C8D8E8', '7A4A3A', 0),
                                        (-6, -14, 7, 9, 6, 'F0E0C8', '6A3A3A', 0), (7, -15, 7, 12, 6, 'E2C8B0', '3E5A4A', 0),
                                        (-12, 26, 7, 8, 6, 'F2D6A2', '8A4A3A', pi), (0, 27, 8, 9, 6, 'D8C2E0', '4A6A8A', pi),
                                        (12, 26, 7, 7, 6, 'B9D2C2', '7A4A3A', pi), (-26, 22, 8, 7, 6, 'F4C6A0', '5A5A6A', pi)]:
        house(b, x, z, w, h, d, c, rf, r, yaw)
    # trees
    for (x, z) in [(-13.5, 1.5), (11, 1.5), (13, 9), (-20, 13.5), (22, 13), (-15, 9.5)]:
        b.cyl(x, 1.2, z, .25, 2.4, .25, '6A4A2E')
        for j in range(4):
            b.ball(x + .6 * sin(j * 2.1), 3.0 + .5 * j, z + .6 * cos(j * 2.1), 2.4 - .3 * j, 2.0, 2.4 - .3 * j, '5E9A48' if j % 2 else '4E8A3E')
    # flower boxes + bollards
    for i in range(-3, 4):
        b.cyl(i * 2.4, .4, 4.9, .18, .8, .18, iron)
        b.ball(i * 2.4, .85, 4.9, .22, .22, .22, brass, .3)
    # far hills
    for i in range(9):
        b.ball(-120 + i * 30, -4, -90 - (i % 3) * 15, 70, 30, 40, '86A866' if i % 2 else '7A9C5C')
    return b.freeze()


# ---------------------------------------------------------------- dynamic parts
def dial(b, minute_a, hour_a, open_=1.):
    """Front dial on the tower's +Z face. open_ swings it outward like a door, hinged on its left edge."""
    z = TW / 2 + .05
    with b.pose(-3.3, DIAL_Y, z, yaw=-1.75 * open_), b.pose(3.3, 0, 0):
        b.b(0, 0, 0, 6.6, 6.6, .2, trim)
        panel(b, 'dial', 0, 0, .12, 6.0, depth=.03)
        # hands
        with b.pose(0, 0, .22, az=-minute_a):
            b.b(0, 1.25, 0, .22, 2.7, .06, iron)
            b.cone(0, 2.7, 0, .36, .45, .06, iron)
        with b.pose(0, 0, .28, az=-hour_a):
            b.b(0, .8, 0, .3, 1.8, .06, iron)
            b.ball(0, 1.6, 0, .4, .4, .06, iron)
        b.cyl(0, 0, .32, .3, .1, .3, brass, .3, ax=pi / 2)
        # back of the dial (seen from inside the clock room): glowing glass
        b.b(0, 0, -.12, 6.0, 6.0, .04, 'F2E2B8', .45)
        with b.pose(0, 0, -.16, az=-minute_a):
            b.b(0, 1.25, 0, .22, 2.7, .03, '3A3228')
        with b.pose(0, 0, -.17, az=-hour_a):
            b.b(0, .8, 0, .3, 1.8, .03, '3A3228')
        b.cyl(0, 0, -.2, .3, .06, .3, '3A3228', ax=pi / 2)


def pendulum_angle(t, rate=1.):
    return .16 * sin(2 * pi * t / 2.0 * rate)


def pendulum(b, ang, pennies, drop=None):
    """Rod from PIV, bob at PEND_L, penny tray at TRAY_D. pennies: count stacked on the tray."""
    with b.pose(*PIV, az=ang):
        b.b(0, -PEND_L / 2, 0, .12, PEND_L, .12, '9AA0AA', .2)
        b.cyl(0, -PEND_L, 0, 1.3, .35, 1.3, brass, .25, ax=pi / 2)
        b.cyl(0, -PEND_L, 0, .9, .38, .9, 'E8C060', .3, ax=pi / 2)
        # tray on a bracket in front of the rod
        b.b(0, -TRAY_D - .05, TRAY_Z / 2, .08, .06, TRAY_Z, iron)
        b.cyl(0, -TRAY_D, TRAY_Z, .46, .05, .46, iron)
        b.cyl(0, -TRAY_D + .03, TRAY_Z, .4, .04, .4, '6E5A3C')
        for i in range(pennies):
            b.cyl(.015 * sin(i * 2.3), -TRAY_D + .06 + i * .028, TRAY_Z + .015 * cos(i * 1.7), .3, .026, .3, 'C46E3A' if i % 2 else 'B4622F', .05)
        if pennies:
            panel(b, 'penny', .015 * sin((pennies - 1) * 2.3), -TRAY_D + .06 + (pennies - 1) * .028 + .016, TRAY_Z, .29, ax=-pi / 2, depth=.005)


def gears(b, spin):
    """Gear train on the movement frame behind the pendulum."""
    toothed(b, -1.3, ROOM_Y + 1.85, -2.6, 1.1, 24, spin, gear, .3)
    toothed(b, .62, ROOM_Y + 2.55, -2.6, .75, 16, -spin * 1.5 + .1, 'A08A5A', .3)
    toothed(b, 1.75, ROOM_Y + 1.35, -2.6, .55, 12, spin * 2.0, gear, .3)
    toothed(b, -.1, ROOM_Y + 3.6, -2.25, .45, 10, spin * 2.4, 'B89A60', .25)
    # escapement wheel near the pivot
    toothed(b, 0, PIV[1] - .6, -.6, .5, 15, spin * 3, brass, .15)


def door(b, x, y, z, w, h, open_, col='7A3A2A', hinge=-1, yaw=0.):
    with b.pose(x, y, z, yaw=yaw):
        with b.pose(hinge * w / 2, 0, 0, yaw=-hinge * open_ * 1.6):
            b.b(-hinge * w / 2, h / 2, 0, w, h, .1, col)
            b.ball(-hinge * (w - .15), h * .48, .08, .08, .08, .08, brass, .4)


def bus(b, x, t, doors=0., z=ROAD_Z - 1.2):
    """Bus driving along +X; door side faces -Z (the pavement)."""
    with b.pose(x, 0, z):
        b.q(0, 1.95, 0, 10, 2.9, 2.6, 'E8B23A')
        b.q(0, .62, 0, 10.05, .3, 2.65, '2E2E36')
        b.q(0, 2.6, -1.31, 9.4, 1.1, .05, '7FB4D0', .25)
        b.q(0, 2.6, 1.31, 9.4, 1.1, .05, '7FB4D0', .25)
        b.q(4.99, 2.4, 0, .05, 1.6, 2.3, '7FB4D0', .25)
        b.q(0, 3.45, 0, 9.6, .12, 2.4, 'D9D2C2')
        panel(b, 's_bus', 5.03, 3.2, 0, .4, yaw=pi / 2, depth=.03)
        b.q(0, 1.55, -1.31, 10, .2, .04, 'C0392B')
        for xx in (-3.4, 3.2):
            for zz in (-1.2, 1.2):
                b.cyl(xx, .5, zz, 1.0, .4, 1.0, '1E1E24', ax=pi / 2)
                b.cyl(xx, .5, zz * 1.06, .5, .42, .5, 'B0B8C4', ax=pi / 2)
        for k in (-1, 1):
            b.ball(4.98, 1.1, k * .9, .3, .3, .1, 'FFF6D0', 1.2)
        # folding doors at the front-left (x=3.6), slide apart with `doors` (1 = open)
        for k in (-1, 1):
            b.q(3.6 + k * (.4 + .45 * doors), 1.6, -1.33, .8, 2.3, .06, '2E2E36')
            b.q(3.6 + k * (.4 + .45 * doors), 1.8, -1.36, .55, 1.4, .02, '7FB4D0', .3)


def pigeon(b, x, y, z, t, seed, fly=0.):
    with b.pose(x, y + .15 + fly, z, yaw=seed * 1.7 + .5 * sin(t * .7 + seed)):
        peck = max(0, sin(t * 3 + seed * 2)) ** 6 * (1 - fly)
        b.ball(0, 0, 0, .28, .22, .4, '8A8E9A')
        b.ball(0, .12 - .1 * peck, .2 + .05 * peck, .16, .16, .16, '6E7484')
        b.cone(0, .1 - .1 * peck, .3 + .05 * peck, .05, .08, .05, 'E0A040', ax=pi / 2)
        for k in (-1, 1):
            b.b(k * .17, .03 + .1 * fly * sin(t * 30), 0, .05 + .25 * fly, .05, .28, '7A7E8A', az=k * (.3 + fly * sin(t * 30)))


def snore(b, x, y, z, t, s=1.):
    f = (t * .7) % 1
    b.ball(x + .25 + .1 * f, y + .1, z + .32, .18 * s * (.3 + f), .18 * s * (.3 + f), .18 * s * (.3 + f), 'CFF0FF', .5)
    for j in range(3):
        g = (t * .9 + j / 3) % 1
        b.ball(x + .4 + .3 * g, y + .4 + .9 * g, z + .2, .08 * (1 - g) + .03, .08 * (1 - g) + .03, .02, 'FFFFFF', .6 * (1 - g))
