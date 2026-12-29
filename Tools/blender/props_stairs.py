"""World 1's hub, the stairs that wind (family Starfall): the four towers from the promenade to the galleries, and the two round the great tree.

Each is a way from one floor to another, so each is drawn from its way: where it goes round, how high it is there (WAY; low(), high()). The steps,
the walls beside them and what you really walk on (the pieces called ...Walk: smooth, unseen, solid) all follow that one line. A tower stands at
the origin with its doors to the galleries at +z; what winds round the tree is modelled round (0, 0, 0), where it stands."""
import math

import numpy as np

from props import prop
from psxkit.paint import C
from psxkit.sculpt import bend, lerp
from props_starfall import BRIDGES, CANOPY, COMMONS, F, NEST, TAU, mats, off, pt, stem

# ------------------------------------------------------------------ a tower's way up
WALL, INNER, POST = 2.97, 2.75, .90             # how far its flat sides stand from its middle (outside, inside), and how thick its post is
FLOORS = 0.0, 7.5, 15.0                         # the promenade, the gallery, the upper gallery
WAY = [(60, 0.0), (240, 0.0), (690, 7.5), (750, 7.5), (1410, 15.0), (1500, 15.0)]        # (bearing walked, height): in from the hub, up to the left, out at 720 and at 1440
FLIGHTS = [(240, 690, 0.0, 7.5, 42), (750, 1410, 7.5, 15.0, 42)]                         # from, to, heights, how many steps
SHUT = 427.5                                    # the first flight's boxed in underneath as far as here
EAVES = 18.3
NAMES = ('Owl', 'Bee', 'Snail', 'Bell')


def climb(b):
    """How high the way is at a bearing (round and round: 60 is where it starts, 1500 the top)."""
    return float(np.interp(b, [w[0] for w in WAY], [w[1] for w in WAY]))


def octa(b, a):
    """How far out a wall of eight flat sides is at a bearing, a from the middle to each of them."""
    return a / math.cos(math.radians((b + 22.5) % 45 - 22.5))


def corners(b0, b1):
    """The octagon's corners and the changes of slope between two bearings, with the two."""
    return sorted({b0, b1} | {22.5 + 45 * k for k in range(-1, 36) if b0 < 22.5 + 45 * k < b1} | {w[0] for w in WAY if b0 < w[0] < b1})


class Faces:
    """Faces gathered by paint, each turned to look the way it's told."""

    def __init__(self):
        self.by = {}

    def add(self, mat, pts, want):
        p = np.array(pts, float); q = np.roll(p, -1, 0); n = np.array([((p[:, 1] - q[:, 1]) * (p[:, 2] + q[:, 2])).sum(), ((p[:, 2] - q[:, 2]) * (p[:, 0] + q[:, 0])).sum(), ((p[:, 0] - q[:, 0]) * (p[:, 1] + q[:, 1])).sum()])
        self.by.setdefault(mat, []).append(p if n @ np.array(want, float) >= 0 else p[::-1]); return self

    def put(self, s):
        for mat, P in self.by.items():
            k = np.cumsum([0] + [len(p) for p in P]); s.mesh(np.concatenate(P), [tuple(range(a, b)) for a, b in zip(k, k[1:])], mat, orient=False)


def out(b):
    return pt(1, b)


def band(s, b0, b1, profile, mat, lift=climb, **kw):
    """A moulding along the tower's wall from b0 to b1, following the way: profile [(how far out, how high over the way)]."""
    s.rings([[pt(octa(b, a), b, lift(b) + h) for a, h in profile] for b in corners(b0, b1)], mat, crease=20, **kw)


def side(b, x):
    """The bearing x metres along the flat side whose middle is at b."""
    return b + math.degrees(math.atan2(x, WALL))


STRING = [(2.70, -.36), (3.04, -.36), (3.04, .24), (2.70, .24)]
HANDRAIL = [(2.66, .92), (3.06, .92), (3.06, 1.12), (2.66, 1.12)]
WALLS = [(247.5, 697.5), (742.5, 1417.5), (1462.5, 1507.5)]     # where the way has a wall beside it (the gaps are the doors)


def steps(s, top='tstep', front='ttrim', under='tceil'):
    """Both flights: a wedge and a riser a step, a smooth underside; and the floors they come out on."""
    G = Faces(); r0, r1, deep = POST - .05, 2.86, .30
    for b0, b1, y0, y1, n in FLIGHTS:
        for k in range(n):
            a, c = lerp(b0, b1, k / n), lerp(b0, b1, (k + 1) / n); y, was = lerp(y0, y1, (k + 1) / n), lerp(y0, y1, k / n)
            G.add(top, [pt(r0, a, y), pt(r1, a, y), pt(r1, c, y), pt(r0, c, y)], (0, 1, 0)); G.add(front, [pt(r0, a, was), pt(r1, a, was), pt(r1, a, y), pt(r0, a, y)], -out(a + 90))
        m = round((b1 - b0) / 22.5)
        for k in range(m):
            a, c = lerp(b0, b1, k / m), lerp(b0, b1, (k + 1) / m); ya, yc = climb(a) - deep, climb(c) - deep
            if c > SHUT:
                G.add(under, [pt(r0, a, ya), pt(r1, a, ya), pt(r1, c, yc), pt(r0, c, yc)], (0, -1, 0))
    for b0, b1, y in ((690, 750, 7.5), (1410, 1500, 15.0)):
        O = [pt(octa(b, INNER) if 697.4 < b < 742.6 or 1417.4 < b < 1462.6 else r1, b, y) for b in corners(b0, b1) if b not in (720, 1440)]; I = [pt(r0, b, y) for b in np.linspace(b0, b1, 5)][::-1]; P = np.array(O + I)
        G.add('tpave', P, (0, 1, 0)); G.add(under, P - [0, deep, 0], (0, -1, 0)); G.add('ttrim', [(-1.02, y, INNER), (1.02, y, INNER), (1.02, y, 3.0), (-1.02, y, 3.0)], (0, 1, 0)); G.add('ttrim', [(-1.02, y - deep, INNER), (1.02, y - deep, INNER), (1.02, y - deep, 3.0), (-1.02, y - deep, 3.0)], (0, -1, 0))
    G.add(front, [pt(r0, 1500, 15 - deep), pt(r1, 1500, 15 - deep), pt(r1, 1500, 15), pt(r0, 1500, 15)], out(1500 + 90)); G.put(s)


def foot(s, k):
    """The ground: a floor with a star in it, and the box under the first flight."""
    G = Faces(); n = 8; O = lambda a, y: [pt(octa(b, a), b, y) for b in (22.5 + 45 * j for j in range(n))]
    G.add('tring', O(3.10, .03), (0, 1, 0)); s.rings([O(3.42, -.02), O(3.10, .03)], 'ttrim', cap0=False, cap1=False, crease=15)
    for b in (270, 315, 360, 405):
        a, c = b - 22.5, b + 22.5; G.add('tstone', [pt(octa(a, 2.92), a, 0), pt(octa(c, 2.92), c, 0), pt(octa(c, 2.92), c, climb(c) - .30), pt(octa(a, 2.92), a, climb(a) - .30)], out(b))
    G.add('tstone', [pt(.8, SHUT, 0), pt(2.9, SHUT, 0), pt(2.9, SHUT, climb(SHUT) - .29), pt(.8, SHUT, climb(SHUT) - .29)], out(SHUT + 90)); G.put(s)


def post(s):
    """Four fat cords of stone plaited round nothing, so there's room up the middle for a very small lift. Bands where the floors are."""
    Y = np.linspace(.42, EAVES + .4, 19)
    for j in range(4):
        s.tube([pt(.70, j * 90 + 72 * (y / 4.5), y) for y in Y], .23, 'tstone', n=4)
    for y, h in ((0, .5), (7.30, .40), (14.80, .40), (EAVES - .3, .7)):
        s.rings([s.ring((0, y + g, 0), w, w, 8, phase=.5) for g, w in ((0, 1.03), (h, 1.03), (h, .60), (0, .60), (0, 1.03))], 'ttrim', cap0=False, cap1=False, crease=25)


def piers(s):
    """Eight, corner by corner, from the promenade to the eaves: a foot, a shaft, a band at every floor, a head."""
    for j in range(8):
        b = 22.5 + 45 * j
        with s.at(pt(2.99, b), (0, b, 0)):
            s.box((0, .30, 0), (.66, .60, .62), 'ttrim'); [s.box((0, (y0 + y1) / 2, 0), (.46, y1 - y0, .44), 'tstone') for y0, y1 in ((.55, 7.4), (7.4, 14.9), (14.9, EAVES))]; [s.box((0, y, 0), (.60, .34, .56), 'ttrim') for y in (7.32, 14.82)]
            s.rings([[(q * x, y, q * z) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, q in ((EAVES - .50, .22), (EAVES, .40))], 'ttrim', crease=20)


def arch(s, b, lift, drop=.86, mat='ttrim'):
    """A web hung between two piers under a line that slopes, cut to an arch: b its side's middle, lift(b) the line."""
    X = 1.02; U = (-X, -.72, -.28, .28, .72, X); G = Faces(); top = [lift(side(b, x)) for x in U]; low = [t - .12 - (drop - .12) * abs(x / X) ** 2.0 for t, x in zip(top, U)]; R = np.stack([pt(1, b + 90), (0, 1, 0), pt(1, b)]); P = lambda x, y, z: np.array([x, 0, z]) @ R + [0, y, 0]
    for i in range(len(U) - 1):
        for z, w in ((2.96, 1), (2.78, -1)):
            G.add(mat, [P(U[i], low[i], z), P(U[i + 1], low[i + 1], z), P(U[i + 1], top[i + 1], z), P(U[i], top[i], z)], out(b) * w)
        G.add(mat, [P(U[i], low[i], 2.78), P(U[i + 1], low[i + 1], 2.78), P(U[i + 1], low[i + 1], 2.96), P(U[i], low[i], 2.96)], (0, -1, 0))
    G.put(s)


def sign_of(k):
    """What's cut in a tower's walls, .7 high: a moon, a sun, a snail's shell, a bell."""
    if k == 0:
        A = np.linspace(math.radians(48), math.radians(312), 9); return [(.36 * math.cos(a), .36 * math.sin(a)) for a in A] + [(.13 + .24 * math.cos(a), .26 * math.sin(a)) for a in A[::-1][1:-1]]
    if k == 1:
        return [((.37 if j % 2 == 0 else .20) * math.sin(j * TAU / 16), (.37 if j % 2 == 0 else .20) * math.cos(j * TAU / 16)) for j in range(16)]
    if k == 2:
        T = np.linspace(0, 1.55 * TAU, 15); r = lambda t: .38 * math.exp(-.135 * t); return [(r(t) * math.cos(t - .6), r(t) * math.sin(t - .6)) for t in T] + [(.62 * r(t) * math.cos(t - .6), .62 * r(t) * math.sin(t - .6)) for t in T[::-1][3:]]
    return [(-.36, -.24), (.36, -.24), (.36, -.14), (.24, -.04), (.20, .20), (.08, .34), (-.08, .34), (-.20, .20), (-.24, -.04), (-.36, -.14)]


def parapet(s, k):
    """The wall that climbs beside the steps: a string, a panel in the tower's own colour with its sign on it, a rail as fat as an arm."""
    G = Faces()
    for a, c in WALLS:
        band(s, a, c, STRING, 'ttrim'); band(s, a, c, HANDRAIL, 'ttrim')
        for p, q in zip(corners(a, c), corners(a, c)[1:]):
            for r, w in ((2.94, 1), (2.78, -1)):
                G.add('tside', [pt(octa(p, r), p, climb(p) + .22), pt(octa(q, r), q, climb(q) + .22), pt(octa(q, r), q, climb(q) + .94), pt(octa(p, r), p, climb(p) + .94)], out((p + q) / 2) * w)
    G.put(s)
    for b in range(270, 1500, 45):
        if b not in (720, 1440):
            s.slab(sign_of(k), .30, 'gold', c=pt(2.86, b, climb(b) + .58), rot=(0, b, 0))


def rails(s):
    """The balustrade of each gallery, either side of the door: from the tower's corner to the gallery's own."""
    for y in FLOORS[1:]:
        for g in (-1, 1):
            x0, x1 = 1.52, 3.42; m, w = (x0 + x1) / 2, x1 - x0
            with s.at((g * m, y, 3.34)):
                s.box((0, 1.04, 0), (w, .16, .30), 'ttrim'); s.box((0, .08, 0), (w, .16, .26), 'ttrim'); s.box((-g * w / 2 + g * .02, .62, -.03), (.40, 1.25, .40), 'tstone'); s.gem((-g * w / 2 + g * .02, 1.36, -.03), .19, .42, 'gold', n=4); [s.box(((-.25 + .62 * j) * g, .56, 0), (.19, .82, .19), 'trim2', taper=(.7, .7)) for j in range(2)]


def guard(s):
    """Across the stairwell where the way ends."""
    b = 1500; G = Faces(); f = lambda r, h, q=0: pt(r, b, 15.0 + h) + pt(q, b + 90)
    for h0, h1, q, m in ((-.05, .24, .15, 'ttrim'), (.24, .92, .08, 'tside'), (.92, 1.12, .19, 'ttrim')):
        for w in (-1, 1):
            G.add(m, [f(.8, h0, q * w), f(2.84, h0, q * w), f(2.84, h1, q * w), f(.8, h1, q * w)], out(b + 90) * w)
        G.add(m, [f(.8, h1, q), f(2.84, h1, q), f(2.84, h1, -q), f(.8, h1, -q)], (0, 1, 0)); G.add(m, [f(.8, h0, q), f(2.84, h0, q), f(2.84, h0, -q), f(.8, h0, -q)], (0, -1, 0))
    G.put(s)


def eaves(s):
    """The ring of stone the roof sits on, arches under it all round, a boarded ceiling."""
    s.rings([[pt(octa(b, a), b, y) for a, y in ((2.66, EAVES), (3.16, EAVES), (3.34, EAVES + .30), (3.34, EAVES + .62), (2.66, EAVES + .62))] for b in [22.5 + 45 * j for j in range(8)] + [382.5]], 'ttrim', cap0=False, cap1=False, crease=20)
    for j in range(8):
        arch(s, 45 * j, lambda b: EAVES + .01, .74); s.gem(pt(3.36, 45 * j, EAVES + .44), .20, .46, 'gold', n=4)
    G = Faces(); G.add('tceil', [pt(octa(b, 2.72), b, EAVES + .30) for b in (22.5 + 45 * j for j in range(8))], (0, -1, 0)); G.put(s)


def hat(s):
    """0: a wizard's hat, brim and band and all, its point bent over."""
    y = EAVES + .55; K = [(4.05, -.10, 0), (3.95, .06, 0), (3.00, .32, 0), (2.62, 1.0, 0), (2.10, 2.6, .04), (1.45, 4.6, .20), (.86, 6.1, .64), (.46, 6.95, 1.30), (.05, 6.75, 2.24)]
    s.rings([s.ring((x, y + h, 0), q, q, 10, tilt=(0, 0, -9 * x)) for q, h, x in K], 'troof', cap0='dark', crease=45); s.belt((0, y + .68, 0), 2.86, 2.86, .50, .12, 'gold', n=10)
    for a, h, q in ((20, 1.95, .46), (140, 1.85, .50), (200, 3.6, .40), (265, 2.0, .46), (330, 3.3, .44), (85, 3.6, .40)):
        r = float(np.interp(h, [k[1] for k in K[2:7]], [k[0] for k in K[2:7]])); x = float(np.interp(h, [k[1] for k in K[2:7]], [k[2] for k in K[2:7]])); s.slab([(q * (1 if j % 2 == 0 else .44) * math.sin(j * TAU / 10), q * (1 if j % 2 == 0 else .44) * math.cos(j * TAU / 10)) for j in range(10)], .12, 'gold', c=pt(r * .985, a, y + h) + [x, 0, 0], rot=(-20, a, 0))
    with s.at(pt(2.92, 180, y + .68), (0, 180, 0)):
        s.slab([(-.46, -.46), (.46, -.46), (.46, .46), (-.46, .46)], .16, 'gold'); s.slab([(-.27, -.27), (.27, -.27), (.27, .27), (-.27, .27)], .22, 'dark')


def flower_(s):
    """1: a sunflower for a roof: two rounds of petals hanging over the eaves, the seeds a dome."""
    y = EAVES + .60
    for n, q, L, h, tip, mat, ph in ((10, 2.7, 2.75, .20, -1.85, 'troof', 0), (10, 2.35, 2.15, .66, -.95, 'troof2', .5)):
        for j in range(n):
            a = (j + ph) * 360 / n; w = q * TAU / n * .60; S = [(0, .94), (.36, 1.24), (.74, .92), (1.0, .05)]
            with s.at((0, y, 0), (0, a, 0)):
                s.rings([[(-w * v, h + .50 * math.sin(u * 2.6) + tip * u * u, q - .5 + (L + .5) * u), (0, h + .50 * math.sin(u * 2.6) + tip * u * u + .22, q - .5 + (L + .5) * u), (w * v, h + .50 * math.sin(u * 2.6) + tip * u * u, q - .5 + (L + .5) * u), (0, h + .50 * math.sin(u * 2.6) + tip * u * u - .06, q - .5 + (L + .5) * u)] for u, v in S], mat, crease=50)
    s.rings([s.ring((0, y + h, 0), q, q, 10) for q, h in ((3.05, -.02), (2.95, .75), (2.3, 1.75), (1.2, 2.25), (.2, 2.36))], 'dark', cap0='dark', crease=40)
    for k, (q, h, n) in enumerate(((2.72, 1.22, 11), (1.75, 2.02, 7))):
        [s.gem(pt(q, (j + .5 * (k % 2)) * 360 / n, y + h), .30, .46, 'gold', n=4) for j in range(n)]


SNAIL = np.array([-.35, 22.55, 0])              # the middle of its shell


def snail(s):
    """2: a snail as big as the roof is the roof: it's got its foot over the eaves, and a shell with shingles on. Its head's another piece (hall_stairs.py), at (3.75, 20.55, 0), looking along +x."""
    y = EAVES + .60; s.rings([[pt(octa(22.5 + 45 * j, a), 22.5 + 45 * j, y + h) for j in range(8)] for a, h in ((3.62, -.06), (3.66, .10), (1.1, 1.05))], 'troof2', cap0='dark', cap1='troof2', crease=20)
    B = [(-5.2, 18.35, .10, .10), (-4.6, 18.85, .42, .30), (-2.9, 19.75, 1.0, .58), (-.8, 20.20, 1.25, .70), (1.2, 20.16, 1.20, .72), (2.6, 20.05, .98, .70), (3.95, 20.75, .58, .56)]
    s.rings([[(x - .30 * h * math.sin(u) * (x > 3), yy + h * math.sin(u) * (1 if math.sin(u) > 0 else .62), w * math.cos(u) * (1.12 if math.sin(u) < -.3 else 1)) for u in np.linspace(0, TAU, 9)[:-1]] for x, yy, w, h in B], 'stalk', crease=70)
    k = .1255; R = 2.02; T = np.linspace(0, 2.5 * TAU, 31); q = lambda t: R * math.exp(-k * t); f = lambda t: math.radians(-52) + t; z = lambda t: -1.05 * (1 - math.exp(-k * t)); A, Z = .56, .76
    s.rings([[SNAIL + [(q(t) + A * q(t) * math.cos(u)) * math.cos(f(t)), (q(t) + A * q(t) * math.cos(u)) * math.sin(f(t)), z(t) + Z * q(t) * math.sin(u)] for u in np.linspace(0, TAU, 9)[:-1]] for t in T], 'troof', cap0='dark', crease=60)
    for g in (-1, 1):
        s.tube([SNAIL + [(q(t) * (1 - A * .60)) * math.cos(f(t)), (q(t) * (1 - A * .60)) * math.sin(f(t)), z(t) + g * Z * q(t) * .80] for t in T[1:]], [.20 * math.exp(-k * t) + .04 for t in T[1:]], 'gold', n=3)
    U = np.linspace(0, TAU, 9); s.tube([SNAIL + [(q(0) + 1.03 * A * q(0) * math.cos(u)) * math.cos(f(0)), (q(0) + 1.03 * A * q(0) * math.cos(u)) * math.sin(f(0)), 1.03 * Z * q(0) * math.sin(u)] for u in U], .18, 'gold', n=4)


def belfry(s):
    """3: an open belfry: eight legs, a steep spire over them, a pinnacle at every corner."""
    y = EAVES + .60; s.rings([[pt(octa(22.5 + 45 * j, a), 22.5 + 45 * j, y + h) for j in range(8)] for a, h in ((3.52, -.04), (3.56, .12), (1.95, .82))], 'troof', cap0='dark', cap1='ttrim', crease=20)
    for j in range(8):
        b = 22.5 + 45 * j; s.box(pt(1.86, b, y + 1.95), (.26, 2.5, .26), 'ttrim', rot=(0, b, 0)); p = pt(3.40, b, y + .10); s.box(p + [0, .26, 0], (.46, .62, .46), 'ttrim', rot=(0, b, 0)); s.spike(p + [0, .55, 0], p + [0, 2.0, 0], .32, 'troof2', n=4, steps=1); s.gem(p + [0, 2.0, 0], .13, .34, 'gold', n=4)
    s.rings([[pt(octa(22.5 + 45 * j, a), 22.5 + 45 * j, y + h) for j in range(8)] for a, h in ((2.42, 3.10), (2.46, 3.26), (1.55, 4.3), (.95, 6.2), (.08, 9.9))], 'troof', cap0='dark', crease=20)


@prop(F, 64, n=4, ground=None)
def StairTower(s, i):
    """A stair tower, promenade to upper gallery: eight piers, a wall that climbs between them with the stair, a post you can see through. 0 the owl's
    (moons, a hat for a roof), 1 the bee's (suns, a sunflower), 2 the snail's (shells, a snail), 3 the bell's (bells, a belfry). In at the hub's
    side (-z) and either side of that, first steps to the left; out at +z, 7.5 up and 15 up. Tiles Step, Trim, Stone, Side (the wall's own colour), Pave, Ring, Ceil, Roof, Roof2."""
    mats(s, 6); s.paint('troof2', 'tile', C(1, 1, 1), slot='@Roof2'); s.paint('stalk', 'plain', C(.96, .88, .74), brush=.2); steps(s); foot(s, i); post(s); piers(s); rails(s); guard(s); eaves(s); parapet(s, i)
    for b in range(450, 1500, 45):
        arch(s, b, lambda q: climb(q) - .35) if b not in (720, 1440) else None
    (hat, flower_, snail, belfry)[i](s)


@prop(F, 16, ground=None)
def SpiralWalk(s):
    """What's solid of a tower: the way itself, smooth, its underside, the post, the walls beside it, the piers, the box under the first flight."""
    mats(s, 99); G = Faces(); r1 = 2.86; n = lambda b0, b1: round((b1 - b0) / 7.5)
    y = lambda b: climb(b + (.6 * 450 / 42 if b < 690 else .6 * 660 / 42)) if 235 < b < 690 or 742 < b < 1410 else climb(b)         # (a little over half way up each riser)
    B = [b for b in np.arange(232.5, 1500.1, 7.5)]
    for a, c in zip(B, B[1:]):
        G.add('ttrim', [pt(.5, a, y(a)), pt(r1, a, y(a)), pt(r1, c, y(c)), pt(.5, c, y(c))], (0, 1, 0))
        if c > SHUT:
            G.add('ttrim', [pt(.5, a, climb(a) - .3), pt(r1, a, climb(a) - .3), pt(r1, c, climb(c) - .3), pt(.5, c, climb(c) - .3)], (0, -1, 0))
    O = [pt(octa(22.5 + 45 * j, 3.3), 22.5 + 45 * j, .03) for j in range(8)]; G.add('ttrim', O, (0, 1, 0))
    for h in FLOORS[1:]:
        G.add('ttrim', [(-1.05, h, 2.5), (1.05, h, 2.5), (1.05, h, 3.06), (-1.05, h, 3.06)], (0, 1, 0)); G.add('ttrim', [(-1.05, h - .3, 2.5), (1.05, h - .3, 2.5), (1.05, h - .3, 3.06), (-1.05, h - .3, 3.06)], (0, -1, 0))
        for g in (-1, 1):           # the gallery's rail, from the tower to its own
            for z, w in ((3.24, -1), (3.44, 1)):
                G.add('ttrim', [(g * 1.2, h, z), (g * 3.5, h, z), (g * 3.5, h + 1.25, z), (g * 1.2, h + 1.25, z)], (0, 0, w))
            G.add('ttrim', [(g * 1.2, h + 1.25, 3.24), (g * 3.5, h + 1.25, 3.24), (g * 3.5, h + 1.25, 3.44), (g * 1.2, h + 1.25, 3.44)], (0, 1, 0))
    for j in range(10):             # the post
        a, c = j * 36, j * 36 + 36; G.add('ttrim', [pt(.93, a, 0), pt(.93, c, 0), pt(.93, c, EAVES), pt(.93, a, EAVES)], out(a + 18))
    for b0, b1 in WALLS:            # the walls beside the way, a little higher than they look
        for a, c in zip(corners(b0, b1), corners(b0, b1)[1:]):
            m = (a + c) / 2
            for q, w in ((2.72, -1), (3.04, 1)):
                G.add('ttrim', [pt(octa(a, q), a, climb(a) - .36), pt(octa(c, q), c, climb(c) - .36), pt(octa(c, q), c, climb(c) + 1.25), pt(octa(a, q), a, climb(a) + 1.25)], out(m) * w)
            G.add('ttrim', [pt(octa(a, 2.72), a, climb(a) + 1.25), pt(octa(c, 2.72), c, climb(c) + 1.25), pt(octa(c, 3.04), c, climb(c) + 1.25), pt(octa(a, 3.04), a, climb(a) + 1.25)], (0, 1, 0)); G.add('ttrim', [pt(octa(a, 2.72), a, climb(a) - .36), pt(octa(c, 2.72), c, climb(c) - .36), pt(octa(c, 3.04), c, climb(c) - .36), pt(octa(a, 3.04), a, climb(a) - .36)], (0, -1, 0))
    for b in (270, 315, 360, 405):
        a, c = b - 22.5, b + 22.5; G.add('ttrim', [pt(octa(a, 2.98), a, 0), pt(octa(c, 2.98), c, 0), pt(octa(c, 2.98), c, climb(c)), pt(octa(a, 2.98), a, climb(a))], out(b))
    G.add('ttrim', [pt(.5, SHUT, 0), pt(3.0, SHUT, 0), pt(3.0, SHUT, climb(SHUT)), pt(.5, SHUT, climb(SHUT))], out(SHUT + 90))
    for w in (-1, 1):               # across the well at the top
        q = pt(.05, 1500 + 90 * w); G.add('ttrim', [pt(.5, 1500, 14.7) + q, pt(2.9, 1500, 14.7) + q, pt(2.9, 1500, 16.25) + q, pt(.5, 1500, 16.25) + q], out(1500 + 90 * w))
    G.put(s)
    for j in range(8):
        b = 22.5 + 45 * j; s.box(pt(2.99, b, EAVES / 2), (.46, EAVES, .46), 'ttrim', rot=(0, b, 0))


# ------------------------------------------------------------------ round the great tree
STEPS_IN = 5.5                                  # the bearing of the steps up its root, where the way into the treetops starts (north, facing the castle's own steps)
ROOT_TOP = 4.2                                  # and how high they go
LOW = [(-2.0, ROOT_TOP), (13.0, ROOT_TOP), (258.0, CANOPY), (277.0, CANOPY)]             # the stair from there to the deck: (bearing, height), level at either end
HIGH = [(297.0, CANOPY), (314.0, CANOPY), (781.0, NEST), (801.0, NEST)]                 # and from the deck to the crow's nest
LOW_W, HIGH_W, HIGH_R = 2.6, 2.2, 9.4
HUG = [(ROOT_TOP, 12.7), (6, 11.7), (8, 10.75), (10, 9.92), (12, 9.32), (13.5, 9.2), (17, 9.2)]     # how far out the low one's middle is, by its height: it closes in as the trunk does


def low(b):
    """(how far out its middle is, how high it is) at a bearing."""
    y = float(np.interp(b, [w[0] for w in LOW], [w[1] for w in LOW])); return float(np.interp(y, [h[0] for h in HUG], [h[1] for h in HUG])), y


def high(b):
    return HIGH_R, float(np.interp(b, [w[0] for w in HIGH], [w[1] for w in HIGH]))


def held(b, y):
    """The middle of whichever of the tree's nine stems is nearest a bearing at a height: where a branch can grow from."""
    best = None
    for k in range(9):
        lo, hi = 0.0, 1.0
        for _ in range(24):
            u = (lo + hi) / 2; lo, hi = (u, hi) if stem(k, u)[1] < y else (lo, u)
        p = stem(k, lo); d = off(math.degrees(math.atan2(p[0], p[2])), b); best = (d, p) if best is None or d < best[0] else best
    return best[1]


def logs(s, way, b0, b1, n, w):
    """Steps: a fat plank each, bark along its front, laid across two great boughs."""
    G = Faces()
    for k in range(n):
        a, c = lerp(b0, b1, k / n), lerp(b0, b1, (k + 1) / n); m = (a + c) / 2; y = way(c)[1]; r = way(m)[0]; d = (c - a) * 1.12 / 2; q0, q1 = r - w / 2 + .06 * math.sin(k * 2.7), r + w / 2 + .08 * math.sin(k * 1.9); T = [pt(q0, m - d, y), pt(q1, m - d, y), pt(q1, m + d, y), pt(q0, m + d, y)]; B = [p - [0, .20, 0] for p in T]
        G.add('plank', T, (0, 1, 0)); G.add('tbark', B, (0, -1, 0)); [G.add('tbark', [T[u], T[v], B[v], B[u]], want) for u, v, want in ((0, 1, -pt(1, m + 90)), (1, 2, pt(1, m)), (2, 3, pt(1, m + 90)), (3, 0, -pt(1, m)))]
    G.put(s)


def ropes(s, f, B, lamps=4, first=1):
    """A rope rail over the bearings B (a post at each): f(b) is where its foot is; a lantern on every so many."""
    P = [np.array(f(b), float) for b in B]
    for j, p in enumerate(P):
        s.tube([p - [0, .30, 0], p + [0, 1.14, 0]], [.10, .08], 'darkt', n=4)
        if j % lamps == first:
            s.gem(p + [0, 1.36, 0], .20, .46, 'lampg', n=5)
    for h, r in ((.55, .045), (1.0, .060)):
        for p, q in zip(P, P[1:]):
            s.tube([p + [0, h, 0], (p + q) / 2 + [0, h - .10, 0], q + [0, h, 0]], r, 'rope', n=3)


def boughs(s, way, b0, b1, w, r=.21, deep=.36):
    """The two great boughs the steps lie on."""
    n = max(4, round(abs(b1 - b0) / 12))
    for g in (-1, 1):
        s.tube([pt(way(b)[0] + g * (w / 2 - .42), b, way(b)[1] - deep) for b in np.linspace(b0, b1, n + 1)], r, 'tbark', n=4)


def branches(s, way, B, w, drop=2.4):
    """What holds it up: a branch from the nearest stem under each of these bearings, and its twig to the far side."""
    for k, b in enumerate(B):
        r, y = way(b); a = held(b, y - drop); n, e = pt(r - w / 2 + .42, b, y - .42), pt(r + w / 2 - .42, b, y - .44); s.tube(bend([a, a * .4 + n * .6 - [0, .55, 0], n - [0, .10, 0], e], 4), [.48, .42, .34, .26, .20], 'tbark', n=5)


def floor_(s, r0, r1, b0, b1, y, mat='twood', deep=.30, under='tceil', step=6.0):
    """A level piece of planking, r0 to r1 out, with an underside and edges."""
    n = max(1, round((b1 - b0) / step)); B = np.linspace(b0, b1, n + 1); G = Faces(); uv = []
    for a, c in zip(B, B[1:]):
        G.add(mat, [pt(r0, a, y), pt(r1, a, y), pt(r1, c, y), pt(r0, c, y)], (0, 1, 0)); G.add(under, [pt(r0, a, y - deep), pt(r1, a, y - deep), pt(r1, c, y - deep), pt(r0, c, y - deep)], (0, -1, 0))
        G.add('tbark', [pt(r0, a, y - deep), pt(r0, c, y - deep), pt(r0, c, y), pt(r0, a, y)], -pt(1, (a + c) / 2)); G.add('tbark', [pt(r1, a, y - deep), pt(r1, c, y - deep), pt(r1, c, y), pt(r1, a, y)], pt(1, (a + c) / 2))
    G.add('tbark', [pt(r0, b0, y - deep), pt(r1, b0, y - deep), pt(r1, b0, y), pt(r0, b0, y)], -pt(1, b0 + 90)); G.add('tbark', [pt(r0, b1, y - deep), pt(r1, b1, y - deep), pt(r1, b1, y), pt(r0, b1, y)], pt(1, b1 + 90)); G.put(s)


RS = dict(r0=14.10, r1=19.55, w=3.0, n=13)      # the steps up the root: from r1 (the commons) in to r0


@prop(F, 64, ground=-999)
def RootStair(s):
    """The way into the treetops starts here: thirteen steps cut in the back of a great root, two more roots for its sides, curled up at the ends, a rope over each."""
    mats(s, 99); G = Faces(); n, w = RS['n'], RS['w'] / 2; R = np.stack([pt(1, STEPS_IN + 90), (0, 1, 0), pt(1, STEPS_IN)]); P = lambda x, y, r: np.array([x, 0, r]) @ R + [0, y, 0]; o, i_ = pt(1, STEPS_IN), -pt(1, STEPS_IN); go = (RS['r1'] - RS['r0']) / n; up = (ROOT_TOP - COMMONS) / n; Y = lambda r: ROOT_TOP - (r - RS['r0']) / (RS['r1'] - RS['r0']) * (ROOT_TOP - COMMONS)
    for k in range(n):
        a = RS['r1'] - go * k; c = a - go; y = COMMONS + up * (k + 1); G.add('plank', [P(-w, y, a + .03), P(w, y, a + .03), P(w, y, c), P(-w, y, c)], (0, 1, 0)); G.add('tbark', [P(-w, y - up, a), P(w, y - up, a), P(w, y - .06, a), P(-w, y - .06, a)], o); G.add('plank', [P(-w, y - .06, a + .03), P(w, y - .06, a + .03), P(w, y, a + .03), P(-w, y, a + .03)], o)
    G.add('tbark', [P(-w - .2, COMMONS - .3, RS['r0'] + .02), P(w + .2, COMMONS - .3, RS['r0'] + .02), P(w + .2, ROOT_TOP - .28, RS['r0'] + .02), P(-w - .2, ROOT_TOP - .28, RS['r0'] + .02)], i_)
    for g in (-1, 1):
        G.add('tbark', [P(g * (w + .20), COMMONS - .3, RS['r1']), P(g * (w + .20), COMMONS - .3, RS['r0']), P(g * (w + .20), ROOT_TOP + .1, RS['r0']), P(g * (w + .20), COMMONS + .1, RS['r1'])], pt(g, STEPS_IN + 90))
        A = [P(g * (w + .24), Y(r) + .26 + .05 * math.sin(r * 2.3), r) for r in np.linspace(RS['r0'] - .25, RS['r1'] - .2, 8)]; e = [P(g * (w + .28), COMMONS + .42, 20.0), P(g * (w + .55), COMMONS + .34, 20.65), P(g * (w + 1.05), COMMONS + .30, 20.85), P(g * (w + 1.32), COMMONS + .32, 20.45), P(g * (w + 1.18), COMMONS + .40, 20.06), P(g * (w + .92), COMMONS + .46, 20.14)]
        s.tube(bend(A + e, 14), list(np.interp(np.linspace(0, 1, 15), (0, .5, .75, 1), (.44, .42, .36, .15))), 'tbark', n=6); Q = [P(g * (w + .24), Y(r) + .45, r) for r in np.linspace(RS['r0'] + .1, RS['r1'] - .1, 3)]
        for q in Q:
            s.tube([q - [0, .2, 0], q + [0, .84, 0]], [.10, .08], 'darkt', n=4)
        for a, c in zip(Q, Q[1:]):
            s.tube([a + [0, .70, 0], (a + c) / 2 + [0, .60, 0], c + [0, .70, 0]], .060, 'rope', n=3)
        for j, (x, r, q) in enumerate(((.66, 15.0, .42), (.62, 16.4, .32), (.70, 17.6, .38))):          # toadstools along its foot
            p = P(g * (w + x), COMMONS, r); s.tube([p - [0, .1, 0], p + [0, q * 1.1, 0]], [q * .36, q * .26], 'trim2', n=5); s.blob(p + [0, q * 1.25, 0], (q, q * .55, q), 'lampg' if j == 1 else 'red', n=7, k=3)
    G.put(s)


@prop(F, 64, n=2, ground=-999)
def TreeStair(s, i):
    """The stairs that wind round the tree. 0: from the head of the root's steps, once round nearly, up beside the canopy's deck and on to it by a floor of its own. 1: from the deck, once round and a bit, to the crow's nest. A rope rail down both sides and across the ends, but where you get on and off."""
    mats(s, 99); way, W, w = (low, LOW, LOW_W) if i == 0 else (high, HIGH, HIGH_W); b0, b1 = W[1][0], W[2][0]; n = 64 if i == 0 else 105; logs(s, way, b0, b1, n, w); boughs(s, way, b0 - 3, b1 + 3, w)
    branches(s, way, np.arange(30, 255, 25) if i == 0 else np.arange(325, 781, 38), w, 1.9 if i == 0 else 3.4)
    foot_ = lambda g: (lambda b: pt(way(b)[0] + g * (w / 2 - .10), b, way(b)[1])); step = 13.6 if i == 0 else 15.7; m = round((b1 - b0) / step); B = np.linspace(b0, b1, m + 1)
    if i == 0:
        r = way(b0)[0]; floor_(s, r - w / 2 - .15, RS['r0'], W[0][0], b0, ROOT_TOP); ropes(s, foot_(1), B); ropes(s, foot_(-1), B, 5, 3); e = pt(r - w / 2 + .05, b0, ROOT_TOP); a = pt(r - w / 2 + .05, W[0][0] + .6, ROOT_TOP)
        L_ = [a, pt(RS['r0'] - 1.2, W[0][0] + .6, ROOT_TOP), pt(RS['r0'] - .12, W[0][0] + .6, ROOT_TOP)]; ropes(s, lambda k: L_[k], range(3), 9, 9); ropes(s, lambda k: (a, (a + e) / 2 - pt(.08, 5.5), e)[k], range(3), 9, 9)
        branches(s, lambda b: (r, ROOT_TOP), [1.0, 9.5], w, 1.3); y = CANOPY; r = way(b1)[0]; f0, f1 = W[2][0], W[3][0]; floor_(s, r - w / 2, 11.02, f0, f1, y); N = np.linspace(f0, f1 - .7, 4); ropes(s, lambda b: pt(r - w / 2 + .10, b, y), N, 9, 9)
        E = [pt(q, f1 - .7, y) for q in (r - w / 2 + .10, r + .15, 10.98)]; ropes(s, lambda k: E[k], range(3), 9, 1); branches(s, lambda b: (r, y), [265, 274], w, 2.6)
    else:
        f0, f1 = W[0][0], W[1][0]; y = CANOPY; r = HIGH_R; floor_(s, r - w / 2, 11.02, f0, f1, y); ropes(s, foot_(1), B); ropes(s, foot_(-1), B, 5, 3)
        ropes(s, lambda b: pt(r - w / 2 + .10, b, y), np.linspace(f0 + .7, f1, 4), 9, 9); E = [pt(q, f0 + .7, y) for q in (r - w / 2 + .10, r + .15, 10.98)]; ropes(s, lambda k: E[k], range(3), 9, 1); branches(s, lambda b: (r, y), [303, 311], w, 2.6)
        g0, g1 = W[2][0], W[3][0]; y = NEST; floor_(s, 8.18, r + w / 2, g0, g1, y); ropes(s, lambda b: pt(r + w / 2 - .10, b, y), np.linspace(g0, g1 - .8, 4), 3, 2); E = [pt(q, g1 - .8, y) for q in (r + w / 2 - .10, 9.4, 8.34)]; ropes(s, lambda k: E[k], range(3), 9, 9); branches(s, lambda b: (r, y), [784, 798], w, 3.0)


def planking(s, r0, r1, y, b0=0, b1=360, step=11.25, outside=(), inside=None):
    """A ring of deck, r0 to r1 out: a bark edge and a rope rail round the outside, but for the gaps [(bearing, half as wide in metres)]; the same along the inside over the stretches [(from, to)]."""
    n = max(3, round((b1 - b0) / step)); B = np.linspace(b0, b1, n + 1); q = (r0 + r1) / 2
    for a, c in zip(B, B[1:]):
        for u, v in ((r0, q), (q, r1)):
            P = [pt(u, a, y), pt(v, a, y), pt(v, c, y), pt(u, c, y)]; st = [(math.radians(b) * q / 3, x / 3) for b, x in ((a, u), (a, v), (c, v), (c, u))]; p = np.array(P); up = np.cross(p[1] - p[0], p[2] - p[0])[1] > 0; s.mesh(p, [(0, 1, 2, 3) if up else (3, 2, 1, 0)], 'twood', st=[st if up else st[::-1]], orient=False); s.mesh(p - [0, .5, 0], [(3, 2, 1, 0) if up else (0, 1, 2, 3)], 'tceil', orient=False)
        s.rings([[pt(r1 + o, x, y + h) for o, h in ((-.1, -.62), (.32, -.62), (.32, .06), (-.1, .06))] for x in (a, c)], 'tbark', crease=20)
        s.rings([[pt(r0 - o, x, y + h) for o, h in ((-.1, -.62), (.0, -.62), (.0, -.002), (-.1, -.002))][::-1] for x in (a, c)], 'tbark', crease=20) if inside is not None else None
    free = lambda b: not any(math.radians(off(b, g)) * r1 < w for g, w in outside); m = max(4, round(math.radians(b1 - b0) * r1 / 2.4)); X = [lerp(b0, b1, j / m) for j in range(m + 1)]
    for j, b in enumerate(X):
        if free(b) and not (j == m and b1 - b0 >= 359):
            p = pt(r1, b, y); s.tube([p, p + [0, .6, 0], p + [0, 1.18, 0]], [.11, .08, .09], 'darkt', n=5); s.blob(p + [0, 1.24, 0], (.13, .11, .13), 'gold', n=6, k=3) if j % 3 else s.blob(p + [0, 1.40, 0], (.17, .21, .17), 'lampg', n=6, k=4)
    for b, c in zip(X, X[1:]):
        if free(b) and free(c):
            for h in (.62, 1.06):
                p, z = pt(r1, b, y + h), pt(r1, c, y + h); s.tube([p, (p + z) / 2 - [0, .14, 0], z], .045, 'rope', n=4)
    for a, c in inside or ():
        a, c = max(a, b0), min(c, b1)
        if c - a > .5:
            k = max(1, round((c - a) / 5.6)); Z = np.linspace(a, c, k + 1); s.rings([[pt(r0 - o, x, y + h) for o, h in ((-.12, -.2), (.22, -.2), (.22, .10), (-.12, .10))][::-1] for x in Z], 'tbark', crease=20); ropes(s, lambda b: pt(r0 + .02, b, y), np.linspace(a, c, max(1, round((c - a) / 11.25)) + 1), 4, 2)


def well(i):
    """Where the hole round the trunk has a rail, in quarter i of the deck: everywhere but at the two stairs."""
    b0 = i * 90 - 45; return [(a + 360 * k, c + 360 * k) for a, c in ((LOW[3][0], HIGH[0][0]), (HIGH[1][0], LOW[2][0] + 360)) for k in (-1, 0, 1) if a + 360 * k < b0 + 90 and c + 360 * k > b0]


@prop(F, 64, n=4, ground=-999)
def CanopyDeck(s, i):
    """A quarter of the canopy deck: r 11 to 24 at 17 m, all planks, roped inside and out, with gaps where the bridges land and where the stairs come up and go on. Quarter 0 is round north."""
    mats(s, 5); b0 = i * 90 - 45; planking(s, 11.0, 24, CANOPY, b0, b0 + 90, outside=[(b, 2.2) for b, _ in BRIDGES], inside=well(i))
    for b in (b0 + 14, b0 + 45, b0 + 76):          # braces down to the trunk like a mushroom's gills; where the stair's in the way they come from lower down and go round it
        c = b % 360; r, y = low(c) if LOW[1][0] < c < LOW[3][0] else (0, 0); a = held(b, CANOPY - 6.5)
        if y > 8.6:
            h = y - 3.4 - .28 * (r + LOW_W / 2); a = held(b, h); P = [a, pt(r, b, h + 1.5), pt(r + 2.6, b, h + 3.2), pt(21.5, b, CANOPY - .55)]; s.tube(bend(P, 7), [.72, .66, .60, .52, .46, .40, .35, .30], 'tbark', n=5)
        else:
            s.tube(bend([a, pt(10, b + 3, CANOPY - 3.4), pt(21.5, b, CANOPY - .55)], 5), [.7, .6, .5, .42, .36, .30], 'tbark', n=5)


@prop(F, 64, ground=-999)
def CrowNest(s):
    """The crow's nest at 38 m: a round deck 8 across from the trunk, a gap in its rail where the stair comes to it, a little shingled roof half over it."""
    mats(s, 5); m = (HIGH[2][0] + HIGH[3][0]) / 2 - 720; planking(s, 3.4, 8.2, NEST, 0, 360, step=20, outside=((m, 1.55),)); [s.tube(bend([pt(2.4, b, NEST - 5), pt(5, b, NEST - 2.6), pt(7.6, b, NEST - .5)], 4), [.5, .42, .34, .28, .2], 'tbark', n=5) for b in range(0, 360, 60)]
    A = [k * 30 for k in range(7)]; s.rings([[pt(q, 200 + a, NEST + h) for a in A] for q, h in ((8.9, 3.4), (6.0, 4.6), (3.0, 6.6))], 'troof', closed=False, cap0=False, cap1=False, crease=40); s.rings([[pt(q, 200 + a, NEST + h - .16) for a in A[::-1]] for q, h in ((8.9, 3.4), (6.0, 4.6), (3.0, 6.6))], 'dark', closed=False, cap0=False, cap1=False, crease=40); [s.tube([pt(8.0, 200 + a, NEST), pt(8.0, 200 + a, NEST + 3.7)], .12, 'darkt', n=5) for a in A[::2]]


def lane(G, way, B, r0, r1, under=.3):
    """A smooth way to walk on, r0 to r1 out from its own middle, with an underside."""
    for a, c in zip(B, B[1:]):
        (ra, ya), (rc, yc) = way(a), way(c); G.add('ttrim', [pt(ra + r0, a, ya), pt(ra + r1, a, ya), pt(rc + r1, c, yc), pt(rc + r0, c, yc)], (0, 1, 0)); G.add('ttrim', [pt(ra + r0, a, ya - under), pt(ra + r1, a, ya - under), pt(rc + r1, c, yc - under), pt(rc + r0, c, yc - under)], (0, -1, 0))


def fence(G, P, h=1.2, thick=.06, low_=.25):
    """Something that can't be walked through along a line of points, both ways."""
    P = [np.array(p, float) for p in P]
    for a, c in zip(P, P[1:]):
        d = c - a; n = np.array([d[2], 0, -d[0]]); n = n / max(1e-9, np.linalg.norm(n)) * thick
        for q in (n, -n):
            G.add('ttrim', [a + q - [0, low_, 0], c + q - [0, low_, 0], c + q + [0, h, 0], a + q + [0, h, 0]], q)
        G.add('ttrim', [a + n + [0, h, 0], c + n + [0, h, 0], c - n + [0, h, 0], a - n + [0, h, 0]], (0, 1, 0))


@prop(F, 16, n=2, ground=-999)
def TreeWalk(s, i):
    """What's solid of the stairs round the tree: a smooth way over the steps, their underside, the rails, the floors at the ends (0: with the steps up the root)."""
    mats(s, 99); G = Faces(); way, W, w = (low, LOW, LOW_W) if i == 0 else (high, HIGH, HIGH_W); b0, b1 = W[1][0], W[2][0]; n = 64 if i == 0 else 105; lift = .6 * (b1 - b0) / n; f = lambda b: (way(b)[0], way(min(b + lift, b1))[1] if b > b0 - lift else way(b)[1])
    m = round((b1 - b0) / 5); B = sorted({W[0][0], b0 - lift, b1 - lift, W[3][0]} | {float(b) for b in np.linspace(b0, b1, m + 1)}); lane(G, f, [b for b in B if b0 - lift <= b <= b1], -w / 2, w / 2); foot_ = lambda g: [pt(way(b)[0] + g * (w / 2 - .06), b, way(b)[1]) for b in np.linspace(b0, b1, round((b1 - b0) / 8) + 1)]; fence(G, foot_(1)); fence(G, foot_(-1))
    level = lambda r0, r1, a, c, y: [G.add('ttrim', [pt(r0, p, y), pt(r1, p, y), pt(r1, q, y), pt(r0, q, y)], (0, 1, 0)) and G.add('ttrim', [pt(r0, p, y - .3), pt(r1, p, y - .3), pt(r1, q, y - .3), pt(r0, q, y - .3)], (0, -1, 0)) for p, q in zip(np.linspace(a, c, 5), np.linspace(a, c, 5)[1:])]
    if i == 0:
        r = way(b0)[0]; level(r - w / 2 - .15, RS['r0'] + .02, W[0][0], b0, ROOT_TOP); e = [pt(r - w / 2 + .05, b, ROOT_TOP) for b in np.linspace(b0, W[0][0] + .6, 4)] + [pt(RS['r0'] - .1, W[0][0] + .6, ROOT_TOP)]; fence(G, e)
        R = np.stack([pt(1, STEPS_IN + 90), (0, 1, 0), pt(1, STEPS_IN)]); P = lambda x, y, q: np.array([x, 0, q]) @ R + [0, y, 0]; go = (RS['r1'] - RS['r0']) / RS['n']; ra, rc = RS['r1'] + .6 * go, RS['r0'] + .6 * go; hw = RS['w'] / 2 + .2
        G.add('ttrim', [P(-hw, COMMONS, ra), P(hw, COMMONS, ra), P(hw, ROOT_TOP, rc), P(-hw, ROOT_TOP, rc)], (0, 1, 0)); G.add('ttrim', [P(-hw, ROOT_TOP, rc), P(hw, ROOT_TOP, rc), P(hw, ROOT_TOP, RS['r0'] - .5), P(-hw, ROOT_TOP, RS['r0'] - .5)], (0, 1, 0)); G.add('ttrim', [P(-hw, COMMONS - .2, RS['r0']), P(hw, COMMONS - .2, RS['r0']), P(hw, ROOT_TOP - .3, RS['r0']), P(-hw, ROOT_TOP - .3, RS['r0'])], -pt(1, STEPS_IN))
        for g in (-1, 1):
            for x, o in ((RS['w'] / 2 + .02, -g), (RS['w'] / 2 + .52, g)):
                G.add('ttrim', [P(g * x, COMMONS - .2, 20.0), P(g * x, COMMONS - .2, RS['r0'] - .1), P(g * x, ROOT_TOP + 1.25, RS['r0'] - .1), P(g * x, COMMONS + 1.15, 20.0)], pt(o, STEPS_IN + 90))
            G.add('ttrim', [P(g * (RS['w'] / 2 + .02), COMMONS - .2, 20.0), P(g * (RS['w'] / 2 + .52), COMMONS - .2, 20.0), P(g * (RS['w'] / 2 + .52), COMMONS + 1.15, 20.0), P(g * (RS['w'] / 2 + .02), COMMONS + 1.15, 20.0)], pt(1, STEPS_IN)); G.add('ttrim', [P(g * (RS['w'] / 2 + .02), COMMONS + 1.15, 20.0), P(g * (RS['w'] / 2 + .52), COMMONS + 1.15, 20.0), P(g * (RS['w'] / 2 + .52), ROOT_TOP + 1.25, RS['r0'] - .1), P(g * (RS['w'] / 2 + .02), ROOT_TOP + 1.25, RS['r0'] - .1)], (0, 1, 0))
        r = way(b1)[0]; f0, f1 = W[2][0], W[3][0]; level(r - w / 2, 11.05, f0, f1, CANOPY); fence(G, [pt(r - w / 2 + .06, b, CANOPY) for b in np.linspace(f0, f1 - .7, 4)] + [pt(11.0, f1 - .7, CANOPY)])
    else:
        r = HIGH_R; f0, f1 = W[0][0], W[1][0]; level(r - w / 2, 11.05, f0, f1, CANOPY); fence(G, [pt(11.0, f0 + .7, CANOPY)] + [pt(r - w / 2 + .06, b, CANOPY) for b in np.linspace(f0 + .7, f1, 4)]); g0, g1 = W[2][0], W[3][0]; level(8.1, r + w / 2, g0, g1, NEST); fence(G, [pt(r + w / 2 - .06, b, NEST) for b in np.linspace(g0, g1 - .8, 4)] + [pt(8.25, g1 - .8, NEST)])
    G.put(s)
