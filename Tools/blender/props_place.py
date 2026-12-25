"""Rooms and grounds that stand on their own, far from any street (family Place).

PortalRoom        the round crypt under the headmaster's tower, 9.9 m to its wall; arches (Castle/PortalArch) stand at 0, +-40 and +-80 degrees, its door at 180. An orrery of the five worlds hangs in the middle.
OfficeShell       the headmaster's study, empty: x +-6.8, z +-5.8, 7 high; a door north (+z), one in the west wall at z -2, the hearth at z 2 beside it, bookcases and a window along the south wall.
RailCar           the inside of the passenger car, without its sides (Sight/TrainBay): 3.4 x 14, 3 to the eaves.
Flatbed           the ghost train's flatbed: 26 x 38, its deck at 1.2.
Moon              what the ghost train runs under: 22 m across, facing +z, with a face if you want there to be one.
Rails             30 m of track along z.  Dunes: 300 m of desert along z (it repeats), level near the line.  Flat: the far ground under it.
SunkenRing, SeaBed, SeaWall   the drowned platform (16 m, its top at 1.2), the sea floor round it, and what there is to see through 80 m of water.
DuelDais          the kerb a duelling ring is laid in: 9.3 m to the edge of the ring's picture, the ground .14 below it.
Trial             where wizards sit their school's trial: a duel ring in a small stone theatre on a floating rock, 130 x 80, a ring either side of it.
Metres, y up. Slots: @Wall, @Floor, @Sand (the game's tiles); Glow, Charm, Night; Rail, Tie, Bed; Deep, Mid, Surface."""
import math

import numpy as np

from props import prop
from props_dream import V, crag
from props_quest import barrel, book, chain, crate, flat, gear, mats as questmats, ring, rock, turned, wheel
from props_spire import disc as round_, fixed, polar, skin, star, wedge
from psxkit.paint import C
from psxkit.sculpt import bend

F = 'Place'
TAU = math.tau


def mats(s):
    questmats(s); s.paint('twall', 'tile', C(1, 1, 1), slot='@Wall'); s.paint('tfloor', 'tile', C(1, 1, 1), slot='@Floor')
    [s.paint(n, k, C(*c), **kw) for n, k, c, kw in (('rib', 'stone', (.58, .53, .64), dict(crack=3)), ('navy', 'plain', (.10, .10, .26), dict(brush=.3)), ('panel', 'wood', (.40, .24, .16), {}), ('trim', 'wood', (.28, .16, .12), {}), ('teal', 'plain', (.20, .56, .54), dict(brush=.3)), ('lawn', 'plain', (.32, .58, .36), dict(brush=.5)), ('crag', 'stone', (.42, .34, .44), dict(crack=3)), ('stage', 'stone', (.72, .66, .76), dict(crack=4)), ('moss', 'plain', (.24, .40, .34), dict(brush=.5)), ('barn', 'stone', (.62, .66, .62), dict(crack=2)), ('coral', 'plain', (.90, .42, .46), dict(brush=.4)),
                                       ('gwood', 'wood', (.36, .50, .50), {}), ('gdark', 'wood', (.20, .30, .32), {}), ('giron', 'metal', (.24, .38, .40), {}), ('gcloth', 'cloth', (.50, .68, .66), dict(folds=2)))]
    s.paint('charm', 'glow', C(1, 1, 1), slot='Charm', cool=C(.60, .72, .86)); s.paint('night', 'glow', C(1, 1, 1), slot='Night', cool=C(.66, .66, .78)); s.step = 1.6


def quad(s, a, b, c, d, m): fixed(s, [a, b, c, d], [(0, 1, 2, 3)], m)


def bay(s, b, r): return s.at(polar(r, b), (0, b + 180, 0))


# ------------------------------------------------------------------ under the headmaster's tower
@prop(F, 256, ground=None, colours=72)
def PortalRoom(s):
    """The oldest room in the castle: a crypt like the inside of a bell, its dome painted with the night, rays of coloured stone from the middle to each arch, and hung over the middle on brass rings the five worlds, two of them still under their cloths. Whoever goes through leaves something: trunks, a globe, a board of chalked names."""
    mats(s); n = 40; A = [360 * k / n for k in range(n)]
    for q0, q1, m in ((0, 3.8, 'tfloor'), (3.8, 4.3, 'rib'), (4.3, 9.9, 'tfloor')):
        fixed(s, [polar(q0, a) for a in A] + [polar(q1, a) for a in A], [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)], m) if q0 else fixed(s, [(0, 0, 0)] + [polar(q1, a) for a in A], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], m)
    for b, m in ((0, 'blue'), (-40, 'orange'), (40, 'verd'), (-80, 'plum'), (80, 'cream')): d = V(*polar(1, b)); w = V(d[2], 0, -d[0]); flat(s, [tuple((d * q + w * x)[[0, 2]]) for q, x in ((4.5, -.42), (7.9, -.95), (8.3, 0), (7.9, .95), (4.5, .42))], .014, m); flat(s, [tuple((d * q + w * x)[[0, 2]]) for q, x in ((4.7, -.10), (7.6, -.16), (7.9, 0), (7.6, .16), (4.7, .10))], .026, 'gold')
    skin(s, [[polar(q, a, y) for a in A] for q, y in ((9.5, 0), (9.5, .7), (9.7, .86), (9.9, .86))], 'rib'); skin(s, [[polar(9.9, a, y) for a in A] for y in (.86, 2.9, 5.0, 6.6)], 'twall'); skin(s, [[polar(q, a, y) for a in A] for q, y in ((9.9, 6.5), (9.45, 6.62), (9.45, 6.95), (9.7, 7.05))], 'gold')
    D = [(9.7, 7.05), (9.0, 8.3), (7.4, 9.6), (5.0, 10.6), (2.2, 11.15), (.01, 11.25)]; skin(s, [[polar(q, a, y) for a in A] for q, y in D], 'navy'); up = lambda q: float(np.interp(q, [d[0] for d in D[::-1]], [d[1] for d in D[::-1]])) - .05
    g = np.random.default_rng(14)
    for k in range(8):                    # constellations on the dome, each its own knot of stars
        b0, q0 = 45 * k + g.uniform(-8, 8), g.uniform(4.6, 7.6); P = [(max(1.2, q0 + g.uniform(-1.6, 1.6)), b0 + g.uniform(-15, 15)) for _ in range(5)]; Q = [V(*polar(q, b, up(q))) for q, b in P]; [s.rings([[tuple(p + V(e * x, 0, e * z)) for x, z in star(1, .4, 4)] for e in (.19,)] + [[tuple(p + V(.02 * x, -.12, .02 * z)) for x, z in star(1, .4, 4)]], 'charm', crease=8) for p in Q]; [s.tube([tuple(Q[i]), tuple(Q[i + 1])], .022, 'gold', n=3) for i in range(4)]
    for b in (-20, 20, -60, 60, -100, 100, -140, 140):                    # shafts between the arches, a lantern on each
        with bay(s, b, 9.75): turned(s, ((.50, 0), (.50, .5), (.34, .68), (.30, 5.6), (.46, 6.0), (.56, 6.5)), 'rib', n=8, cap0=False); s.tube(bend([(0, 3.5, .28), (0, 3.9, .7), (0, 3.6, .86)], 3), .04, 'brass', n=5); s.blob((0, 3.18, .86), (.17, .23, .17), 'glow', n=7, k=5); turned(s, ((.20, 3.40), (.05, 3.58)), 'brass', 0, .86, n=7); s.spike((0, 2.98, .86), (0, 2.76, .86), .07, 'brass', n=5, steps=1)
    for b, k in ((0, 0), (-40, 1), (40, 2), (-80, 3), (80, 4)):                    # each world's sign over its arch
        with bay(s, b, 9.86):
            s.rings([[(.62 * e * math.cos(t), 5.75 + .62 * e * math.sin(t), z) for t in np.arange(12) * TAU / 12] for e, z in ((1, .02), (1, .16), (.84, .20))], 'rib', crease=20)
            if k == 0: s.rings([[(q * x, 5.75 + q * y, z) for x, y in star(1, .42, 5)] for q, z in ((.44, .2), (.44, .28), (.1, .34))], 'gold', crease=20)
            elif k == 1: s.rings([[(.24 * math.cos(t), 5.75 + .24 * math.sin(t), z) for t in np.arange(10) * TAU / 10] for z in (.2, .28)], 'gold', crease=20); [s.spike((.28 * math.cos(t), 5.75 + .28 * math.sin(t), .24), (.47 * math.cos(t), 5.75 + .47 * math.sin(t), .24), .06, 'gold', n=4, steps=1) for t in np.arange(8) * TAU / 8]
            elif k == 2: gear(s, (0, 5.75, .24), .42, 8, .1, 'gold')
            else: s.tube(bend([(-.38, 5.78, .24), (0, 5.60, .26), (.38, 5.78, .24)], 5), .035, 'silver', n=4); [s.tube([(x, 5.70 - .06 * (x == 0), .25), (x * 1.3, 5.52 - .05 * (x == 0), .25)], .022, 'silver', n=3) for x in (-.22, 0, .22)]
    y = 5.9                    # the orrery of the worlds
    s.tube([(0, 11.2, 0), (0, y + .9, 0)], .05, 'brass', n=5); s.ringtube((0, y, 0), 2.5, .055, 'brass', n=26, k=4, rot=(90, 0, 0)); s.ringtube((0, y, 0), 2.62, .045, 'gold', n=26, k=4, rot=(74, 20, 0)); [s.tube([(0, y + .9, 0), polar(2.5, b, y)], .02, 'brass', n=3) for b in (30, 150, 270)]; s.rings([ring(q, y + h, 6) for q, h in ((.02, -.72), (.30, -.05), (.02, .72))], 'charm', crease=8); s.ringtube((0, y, 0), .55, .03, 'gold', n=14, k=4, rot=(20, 0, 30))
    for k, b in enumerate((0, 72, 144, 216, 288)):
        x, _, z = polar(2.5, b); s.tube([(x, y, z), (x, y - .35, z)], .02, 'brass', n=3); yy = y - .95
        if k == 0: turned(s, ((.02, yy - .5), (.30, yy - .06), (.40, yy)), 'crag', x, z, n=8); turned(s, ((.40, yy), (.36, yy + .05)), 'lawn', x, z, n=8); turned(s, ((.10, yy + .05), (.10, yy + .28)), 'stage', x, z, n=6); turned(s, ((.15, yy + .27), (.01, yy + .52)), 'blue', x, z, n=6); s.blob((x + .2, yy + .22, z), (.12, .09, .12), 'plum', n=6, k=3)
        elif k == 1: turned(s, ((.02, yy - .45), (.34, yy - .05), (.42, yy + .02)), 'red rock', x, z, n=8); turned(s, ((.20, yy + .02), (.16, yy + .32), (.18, yy + .36)), 'red rock', x - .1, z, n=6); s.tube([(x + .2, yy, z), (x + .2, yy + .3, z)], .04, 'green', n=5); s.tube([(x + .2, yy + .12, z), (x + .3, yy + .14, z), (x + .3, yy + .24, z)], .028, 'green', n=4)
        elif k == 2: turned(s, ((.10, yy - .42), (.40, yy - .12), (.42, yy + .16), (.20, yy + .36)), 'slag', x, z, n=8); gear(s, (x, yy + .02, z), .50, 12, .08, 'brass', rot=(90, 0, 0), hole=.8); [s.blob((x + .38 * math.cos(a), yy + .05, z + .38 * math.sin(a)), (.05, .07, .05), 'glow', n=5, k=3) for a in np.arange(6) * TAU / 6]
        else: s.rings([ring(q, yy + h, 9, x, z, .3 * k) for q, h in ((.36, -.52), (.42, -.30), (.40, .0), (.28, .24), (.07, .38), (.12, .46))], ('plum', 'grey')[k - 3], crease=50); s.ringtube((x, yy + .37, z), .09, .025, 'sack', n=7, k=3, rot=(90, 0, 0))
    with bay(s, 120, 9.3):                    # what travellers leave
        for x, z, w, h, d, m, a in ((-.9, .3, 1.3, .6, .75, 'panel', 5), (.55, .35, 1.1, .5, .7, 'blue', -8), (-.7, .32, 1.0, .42, .6, 'red', -4)): y0 = .6 if m == 'red' else 0; s.box((x, y0 + h / 2, z), (w, h, d), m, rot=(0, a, 0), bevel=.03); [s.box((x + q * w * .3, y0 + h / 2, z), (.08, h + .02, d + .03), 'brass', rot=(0, a, 0)) for q in (-1, 1)]
        s.tube([(1.5, 0, .5), (1.35, 1.7, .1)], .035, 'wood', n=5); s.blob((1.33, 1.78, .1), (.09, .11, .09), 'charm', n=6, k=4); s.rings([ring(q, 1.05 + h, 9, -.7, .3) for q, h in ((.40, 0), (.41, .03), (.16, .05), (.05, .34))], 'plum', cap0=False, crease=20)
    with bay(s, -120, 9.4):                    # a globe, a lectern of maps
        turned(s, ((.42, 0), (.40, .1), (.10, .2), (.09, .75)), 'panel', -.7, .5, n=8); s.blob((-.7, 1.25, .5), (.46, .46, .46), 'blue', n=12, k=8); [s.blob((-.7 + .40 * math.cos(a), 1.25 + .2 * math.sin(3 * a), .5 + .40 * math.sin(a)), (.17, .13, .17), 'lawn', n=6, k=4) for a in (.4, 1.7, 2.9, 4.4)]; s.ringtube((-.7, 1.25, .5), .54, .03, 'brass', n=16, k=4, rot=(0, 24, 0)); s.box((.8, .55, .45), (.3, 1.1, .3), 'panel', taper=(.7, .7)); s.box((.8, 1.16, .45), (1.1, .06, .8), 'panel', rot=(18, 0, 0)); s.box((.8, 1.205, .46), (.95, .02, .62), 'page', rot=(18, 0, 0)); s.tube([(.45, 1.27, .30), (.8, 1.24, .5), (1.1, 1.26, .38)], .012, 'red', n=3)
    with bay(s, 158, 9.75): s.box((0, 2.2, .12), (1.9, 1.5, .10), 'slag'); [s.box((0, 2.2 + q * .8, .14), (2.1, .12, .14), 'panel') for q in (-1, 1)]; [s.box((q * 1.0, 2.2, .14), (.12, 1.7, .14), 'panel') for q in (-1, 1)]; [s.box((-.75 + .5 * i + .06 * (j % 2), 2.62 - .22 * j, .18), (.36 - .06 * ((i + j) % 3), .045, .01), 'white') for i in range(4) for j in range(5)]
    with bay(s, -158, 9.4): s.box((0, .46, .3), (2.0, .10, .55), 'panel'); [s.box((q * .8, .22, .3), (.12, .44, .5), 'trim') for q in (-1, 1)]; s.box((-.3, .56, .3), (.6, .12, .45), 'plum', bevel=.04); book(s, (.5, .56, .3), .34, .46, .08, 'red', rot=(90, 20, 0))


@prop(F, 256, ground=None, colours=72)
def OfficeShell(s):
    """The study without its furniture: parquet, panelling to the elbow and damask above it, a coffered ceiling painted with stars between black beams, three tall windows in the east wall with a seat the length of them, a telescope, relics in niches."""
    mats(s); X, Z, Hh = 6.8, 5.8, 7.0; quad(s, (-X, 0, -Z), (-X, 0, Z), (X, 0, Z), (X, 0, -Z), 'tfloor')
    W = {'n': ((X, Z), (-X, Z), (0, -1)), 's': ((-X, -Z), (X, -Z), (0, 1)), 'e': ((X, -Z), (X, Z), (-1, 0)), 'w': ((-X, Z), (-X, -Z), (1, 0))}
    def wall(k):
        (x0, z0), (x1, z1), (nx, nz) = W[k]; L = math.hypot(x1 - x0, z1 - z0); u = ((x1 - x0) / L, (z1 - z0) / L); at = lambda f, y, o=0.0: (x0 + u[0] * f + nx * o, y, z0 + u[1] * f + nz * o); return L, at, math.degrees(math.atan2(nx, nz))
    gaps = {'n': [(X - 1.45, X + 1.45)], 's': [], 'e': [(Z - 2.9, Z + 2.9)], 'w': [(Z + 2 - 1.45, Z + 2 + 1.45)]}
    for k in 'nsew':
        L, at, yaw = wall(k); quad(s, at(L, 0), at(L, Hh), at(0, Hh), at(0, 0), 'twall')
        P = [0.0] + [p for g_ in gaps[k] for p in g_] + [L]
        for i in range(0, len(P), 2):                    # the panelling, a length at a time between doors and windows
            a, b = P[i], P[i + 1]; m = max(1, round((b - a) / 1.3)); w = (b - a) / m; s.box(at((a + b) / 2, .62, .05), (b - a, 1.24, .10), 'panel', rot=(0, yaw, 0)); s.box(at((a + b) / 2, 1.30, .09), (b - a, .12, .18), 'trim', rot=(0, yaw, 0)); s.box(at((a + b) / 2, .11, .08), (b - a, .22, .16), 'trim', rot=(0, yaw, 0)); [s.box(at(a + w * (j + .5), .70, .115), (w - .34, .72, .05), 'panel', rot=(0, yaw, 0), bevel=.02) for j in range(m)]
        for y, h, d, m in ((6.80, .38, .22, 'trim'), (6.56, .12, .14, 'gold')): s.box(at(L / 2, y, d / 2), (L, h, d), m, rot=(0, yaw, 0))
    for k, F_ in (('n', (.12, X - 1.75, X + 1.75, 2 * X - .12)), ('s', (.12, 2 * X - .12)), ('w', (.12, 2.2, 5.95, 2 * Z - .12)), ('e', (.12, 2.7, 2 * Z - 2.7, 2 * Z - .12))):                    # pilasters
        L, at, yaw = wall(k); [(s.box(at(f, 3.9, .08), (.30, 5.2, .16), 'trim', rot=(0, yaw, 0)), s.box(at(f, 6.3, .12), (.46, .30, .26), 'gold', rot=(0, yaw, 0))) for f in F_]
    quad(s, (-X, Hh, -Z), (X, Hh, -Z), (X, Hh, Z), (-X, Hh, Z), 'navy'); [s.box((0, 6.84, z), (2 * X, .32, .32), 'trim') for z in (-4, 0, 4)]; [s.box((x, 6.88, 0), (.26, .24, 2 * Z), 'trim') for x in (-3.4, 3.4)]; g = np.random.default_rng(9)
    for i in range(34): x, z = g.uniform(-6.4, 6.4), g.uniform(-5.4, 5.4); k = g.uniform(.07, .16); s.rings([[(x + q * k * a, y, z + q * k * b) for a, b in star(1, .4, 4)] for q, y in ((1, 6.99), (1, 6.97))][::-1], 'gold', crease=8)
    with s.at((X, 0, 0), (0, -90, 0)):                    # the east windows
        for x in (-1.95, 0, 1.95):
            P = [(-.78, 1.5), (.78, 1.5), (.78, 4.6), (.55, 5.25), (0, 5.7), (-.55, 5.25), (-.78, 4.6)]; s.rings([[(x + a, b, .03 + z) for a, b in P] for z in (0, .03)], 'night', cap0=False, crease=20); [s.tube([(x + a * 1.08, b * 1.0 + .02, .10) for a, b in P + P[:1]][i:i + 2], .085, 'trim', n=5) for i in range(7)]; s.box((x, 3.55, .10), (.06, 4.1, .07), 'trim'); [s.box((x, y, .10), (1.5, .05, .07), 'trim') for y in (2.3, 3.1, 3.9, 4.7)]; s.rings([[(x + .30 * math.cos(t), 4.3 + .30 * math.sin(t), .09 + z) for t in np.arange(8) * TAU / 8] for z in (0, .03)], 'charm', crease=20)
        s.box((0, .28, .42), (5.8, .56, .84), 'panel'); s.box((0, .60, .44), (5.9, .09, .92), 'trim'); [s.box((-1.9 + 1.9 * i, .72, .44), (1.82, .17, .80), 'plum', bevel=.05) for i in range(3)]; [s.box((-2.35 + 1.55 * i, .96, .22), (.46, .36, .18), ('gold', 'blue', 'red', 'cream')[i], rot=(-16, 6 * i - 9, 0), bevel=.06) for i in range(4)]; [s.box((-1.9 + 1.9 * i, .28, .855), (1.5, .34, .03), 'trim') for i in range(3)]
        for q in (-1, 1): s.sheet(lambda u, v, q=q: (q * (2.95 + .28 * u + .10 * math.sin(v * 3)), 6.0 - 5.3 * v, .20 + .10 * math.sin(u * 9)), 4, 6, .03, 'plum'); s.ringtube((q * 3.08, 2.5, .22), .20, .035, 'gold', n=9, k=4, rot=(90, 0, 0))
        s.tube([(-3.4, 6.08, .24), (3.4, 6.08, .24)], .05, 'brass', n=6)
    with s.at((5.0, 0, 3.0), (0, 60, 0)):                    # a telescope at the end of the seat
        [s.tube([(0, 1.25, 0), (.55 * math.cos(a), 0, .55 * math.sin(a))], .035, 'panel', n=5) for a in np.arange(3) * TAU / 3 + .3]; s.tube([(0, 1.12, -.55), (0, 1.62, .75)], .09, 'brass', n=8); s.tube([(0, 1.05, -.72), (0, 1.12, -.55)], .055, 'trim', n=7); [s.ringtube((0, 1.33 + .385 * f, .5 * 0 + 1.3 * f * .5), .10, .02, 'gold', n=9, k=3, rot=(-21, 0, 0)) for f in (-.6, .1, .95)]


@prop(F, 192, ground=None, colours=64)
def RailCar(s):
    """The passenger car's inside, but for its sides: boards with a runner down them, a clerestory roof with little lit panes, racks full of other people's luggage, a stove at one end and a door at each."""
    mats(s); Wd, L, Hh = 1.7, 7.0, 3.0; quad(s, (-Wd, 0, -L), (-Wd, 0, L), (Wd, 0, L), (Wd, 0, -L), 'plank'); [s.box((-1.5 + .5 * i, .004, 0), (.03, .012, 2 * L), 'dark') for i in range(7)]; s.box((0, .012, 0), (.92, .014, 13.4), 'red'); [s.box((q * .38, .020, 0), (.06, .012, 13.3), 'gold') for q in (-1, 1)]
    X = [(-1.7, 2.95), (-1.25, 3.2), (-.62, 3.26), (-.62, 3.60), (0, 3.70), (.62, 3.60), (.62, 3.26), (1.25, 3.2), (1.7, 2.95)]
    for (x0, y0), (x1, y1) in zip(X[:-1], X[1:]): quad(s, (x0, y0, -L), (x1, y1, -L), (x1, y1, L), (x0, y0, L), 'panel')
    for i in range(7): z = -L + 2 * L * i / 6; [s.tube([(x0, y0 - .04, z), (x1, y1 - .04, z)], .055, 'trim', n=4) for (x0, y0), (x1, y1) in zip(X[:-1], X[1:])]
    [s.box((q * .60, 3.43, -L + 2 * L * (i + .5) / 12), (.03, .22, .8), 'glow') for q in (-1, 1) for i in range(12)]
    for e in (-1, 1):
        with s.at((0, 0, e * L), (0, 180 if e > 0 else 0, 0)):
            quad(s, (1.7, 0, .02), (1.7, 3.7, .02), (-1.7, 3.7, .02), (-1.7, 0, .02), 'panel'); s.box((0, 1.15, .06), (1.0, 2.3, .08), 'trim'); s.box((0, 1.75, .11), (.66, .8, .03), 'night'); s.box((0, 1.75, .13), (.05, .8, .03), 'brass'); s.box((0, .62, .11), (.7, .7, .03), 'panel', bevel=.02); s.blob((.38, 1.1, .16), .05, 'brass', n=6, k=4); [s.box((q * .58, 1.2, .07), (.12, 2.4, .12), 'wood') for q in (-1, 1)]; s.box((0, 2.45, .07), (1.3, .14, .13), 'wood'); s.box((-1.15, 1.9, .06), (.62, .8, .03), 'page'); s.box((-1.15, 2.0, .08), (.5, .4, .02), 'orange'); s.box((-1.15, 1.72, .08), (.42, .05, .02), 'ink'); [s.blob((1.0 + .22 * i, 1.8, .14), .035, 'brass', n=5, k=3) for i in range(3)]; s.box((1.2, 1.8, .06), (.75, .10, .05), 'trim')
    for q in (-1, 1):                    # racks
        [s.tube([(q * x, y, -6.6), (q * x, y, 6.6)], .02, 'brass', n=4) for x, y in ((1.22, 2.42), (1.40, 2.40), (1.58, 2.40), (1.20, 2.56))]; [s.tube(bend([(q * 1.68, 2.62, z), (q * 1.4, 2.40, z), (q * 1.20, 2.56, z)], 3), .022, 'brass', n=4) for z in np.arange(-6.4, 6.5, 1.6)]; g = np.random.default_rng(20 + q)
        z = -6.2
        while z < 6.0: w = g.uniform(.45, .95); h = g.uniform(.2, .34); m = ('hide', 'red', 'blue', 'green', 'panel', 'plum')[int(g.integers(6))]; g.uniform() < .8 and (s.box((q * 1.42, 2.43 + h / 2, z + w / 2), (.34, h, w - .08), m, bevel=.03), [s.box((q * 1.42, 2.43 + h / 2, z + w / 2 + d * w * .28), (.36, h + .02, .05), 'brass') for d in (-1, 1)]); z += w
    turned(s, ((.30, .12), (.34, .3), (.30, .85), (.36, .92), (.10, 1.02)), 'iron', 1.25, -6.4, n=9); s.tube([(1.25, 1.0, -6.4), (1.25, 3.3, -6.4)], .08, 'iron', n=6); s.box((1.0, .5, -6.18), (.22, .24, .05), 'glow', rot=(0, -40, 0)); [s.tube([(1.25 + .22 * math.cos(a), 0, -6.4 + .22 * math.sin(a)), (1.25 + .2 * math.cos(a), .16, -6.4 + .2 * math.sin(a))], .03, 'iron', n=4) for a in np.arange(3) * TAU / 3]


# ------------------------------------------------------------------ the trains' country
@prop(F, 192, ground=None, colours=64)
def Flatbed(s):
    """The ghost train's flatbed, 26 by 38: boards you can see between, an iron frame, stake sides with the bark still on them, two brake wheels, and lashed at its corners the freight that never arrived."""
    mats(s); Wd, D, dk = 13.0, 19.0, 1.2; g = np.random.default_rng(2)
    for i in range(20): x0 = -Wd + 26 * i / 20; quad(s, (x0 + .03, dk + .012 * (i % 3), -D), (x0 + .03, dk + .012 * (i % 3), D), (x0 + 1.27, dk + .012 * (i % 3), D), (x0 + 1.27, dk + .012 * (i % 3), -D), 'tfloor')
    s.box((0, .55, 0), (2 * Wd, 1.0, 2 * D), 'gdark'); [s.box((q * Wd, .65, 0), (.4, 1.0, 2 * D + .3), 'giron') for q in (-1, 1)]; [s.box((0, .65, q * D), (2 * Wd + .4, 1.0, .4), 'giron') for q in (-1, 1)]; [[s.blob((q * (Wd + .22), .65 + .28 * e, z), .09, 'gcloth', n=5, k=3) for z in np.arange(-18, 18.1, 2) for e in (-1, 1)] for q in (-1, 1)]
    def side(L, n):                    # a run of stakes and boards along x, its inside face to +z
        [s.tube([(-L + 2 * L * (i + .5) / n, .9, -.06), (-L + 2 * L * (i + .5) / n + g.uniform(-.06, .06), 2.55 + g.uniform(-.12, .3), -.06)], .12, 'gwood', n=6) for i in range(n)]; [s.box((0, y, .08), (2 * L, .30, .08), ('gwood', 'gdark')[j % 2]) for j, y in enumerate((1.45, 1.85, 2.25))]
    for q in (-1, 1):
        with s.at((q * (Wd - .12), 0, 0), (0, -90 * q, 0)): side(D - .3, 18)
        with s.at((0, 0, q * (D - .12)), (0, 180 if q > 0 else 0, 0)): side(Wd - .3, 12)
        with s.at((q * 9.4, 0, -q * (D - .55)), (0, 0 if q > 0 else 180, 0)): s.tube([(0, 1.2, 0), (0, 3.1, 0)], .08, 'giron', n=6); wheel(s, (0, 3.1, 0), .55, 'giron', rot=(90, 0, 0), spokes=6, hub='gcloth')
    for sx, sz in ((-1, 1), (1, 1), (1, -1)):                    # the freight
        with s.at((sx * 10.6, dk, sz * 16.2), (0, 90 * (sx > 0), 0)): crate(s, 1.7, 1.2, 1.4, m='gwood', trim='gdark', at=(-1.0, 0, 0), a=6); crate(s, 1.3, 1.0, 1.1, m='gwood', trim='giron', at=(.8, 0, .1), a=-9); crate(s, 1.2, .8, 1.0, m='gwood', trim='gdark', at=(-.3, 1.24, .05), a=14); barrel(s, .9, -1.2, .42, 1.1, m='gwood', hoop='giron'); [s.tube([(-2.0, .05, z), (-.6, 2.15, z), (1.6, .05, z)], .03, 'gcloth', n=4) for z in (-.35, .45)]
    with s.at((-10.6, dk, -16.2), (0, 20, 0)): turned(s, ((.55, 0), (.6, .1), (.5, .2), (.12, .3), (.10, 1.5), (.3, 1.6)), 'giron', n=8); s.blob((0, 1.95, 0), (.32, .42, .32), 'glow', n=8, k=5); [s.box((1.2 + .1 * i, .16 + .3 * i, .2), (1.1, .28, .7), 'gcloth', rot=(0, 9 * i, 0), bevel=.05) for i in range(3)]


@prop(F, 48, ground=None)
def Rails(s):
    """30 m of track: a bank of ballast, a sleeper every 75 cm, none quite square, and two rails. Slots Rail, Tie, Bed. Its sleepers lie on y 0."""
    s.paint('rail', 'metal', C(1, 1, 1), slot='Rail'); s.paint('tie', 'wood', C(1, 1, 1), slot='Tie'); s.paint('bed', 'stone', C(1, 1, 1), slot='Bed', crack=2); g = np.random.default_rng(1); s.step = 3
    for z0 in np.arange(-15, 15, 5): [quad(s, (xa, ya, z0), (xa, ya, z0 + 5), (xb, yb, z0 + 5), (xb, yb, z0), 'bed') for (xa, ya), (xb, yb) in (((-3.2, -.30), (-2.0, .02)), ((-2.0, .02), (2.0, .02)), ((2.0, .02), (3.2, -.30)))]
    for i in range(40): z = -14.625 + .75 * i; s.box((g.uniform(-.06, .06), .06, z), (2.7, .16, .30), 'tie', rot=(0, g.uniform(-3, 3), 0))
    for q in (-1, 1): s.box((q * .92, .22, 0), (.10, .18, 30), 'rail'); s.box((q * .92, .15, 0), (.24, .04, 30), 'rail')


@prop(F, 32, ground=None)
def Dunes(s):
    """300 m of desert along z, the same at both ends so that it can follow itself: level within 14 m of the line, then low dunes to 210 m out."""
    s.paint('sand', 'tile', C(1, 1, 1), slot='@Sand'); s.step = 40; X = (-210, -170, -130, -95, -65, -42, -26, -14, 0, 14, 26, 42, 65, 95, 130, 170, 210); n = 25; h = lambda x, z: -.06 + max(0, min(1, (abs(x) - 14) / 60)) * (.55 + .8 * math.sin(TAU * z / 300 * 3 + x * .031) + .5 * math.sin(TAU * z / 300 * 5 - x * .052) + .25 * math.sin(TAU * z / 300 * 9 + x * .11)) * 1.1
    P = [(x, h(x, -150 + 300 * j / n), -150 + 300 * j / n) for j in range(n + 1) for x in X]; m = len(X); fixed(s, P, [(j * m + i, (j + 1) * m + i, (j + 1) * m + i + 1, j * m + i + 1) for j in range(n) for i in range(m - 1)], 'sand')


@prop(F, 16, ground=None)
def Flat(s):
    """Level ground out to 260 m, for what the dunes don't reach."""
    s.paint('sand', 'tile', C(1, 1, 1), slot='@Sand'); s.step = 60; n = 24; [fixed(s, [polar(q0, 360 * k / n) for k in range(n)] + [polar(q1, 360 * k / n) for k in range(n)], [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)], 'sand') for q0, q1 in ((.01, 60), (60, 140), (140, 260))]


# ------------------------------------------------------------------ under the sea
@prop(F, 192, ground=None, colours=64)
def SunkenRing(s):
    """The drowned platform: 16 m of old paving with a nautilus let into it, a kerb of carved waves, a step round that, corners broken off and lying where they fell; limpets, weed and starfish have it now."""
    mats(s); n = 48; A = [360 * k / n for k in range(n)]; g = np.random.default_rng(4); J = [1 - .05 * (g.uniform() < .22) * g.uniform(.4, 1) for _ in A]
    for q0, q1, m in ((0, 9.6, 'tfloor'), (9.6, 10.3, 'barn'), (10.3, 14.9, 'tfloor'), (14.9, 16.0, 'barn')):
        P1 = [polar(q1 * (J[k] if q1 == 16.0 else 1), a, 1.2) for k, a in enumerate(A)]; fixed(s, ([(0, 1.2, 0)] if q0 == 0 else [polar(q0, a, 1.2) for a in A]) + P1, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] if q0 == 0 else [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)], m)
    skin(s, [[polar(q * J[k], a, y) for k, a in enumerate(A)] for q, y in ((16.05, .55), (16.0, 1.2))], 'twall', inside=False); skin(s, [[polar(q, a, y) for a in A] for q, y in ((17.7, -.1), (17.6, .6), (16.0, .6))], 'twall', inside=False)
    P = [(.35 * math.exp(.215 * t) * math.cos(t), .35 * math.exp(.215 * t) * math.sin(t)) for t in np.linspace(0, 14.4, 52)]; s.tube([(x, 1.21, z) for x, z in P], [.05 + .0045 * i for i in range(52)], 'pale', n=4); [s.tube([(P[i][0], 1.21, P[i][1]), (P[max(0, i - 22)][0], 1.21, P[max(0, i - 22)][1])], .05, 'pale', n=3) for i in range(24, 52, 3)]
    for k in range(24): b = 15 * k + 7.5; s.tube(bend([polar(16.12, b - 5, .72), polar(16.14, b - 1, 1.02), polar(16.16, b + 2, .98), polar(16.14, b + 1.2, .82)], 5), .06, 'barn', n=4)
    for i in range(46): a, q = g.uniform(0, 360), g.choice((16.6, 17.2, 15.4, 12.4, 11.4)); y = .6 if q > 16 else 1.2; k = g.uniform(.10, .24); x, _, z = polar(q, a); s.rings([ring(k * w, y + k * h, 6, x, z) for w, h in ((1, 0), (.6, .45), (.18, .62))], 'barn', cap0=False, crease=10)
    for i in range(16): a, q = g.uniform(0, 360), g.uniform(11, 15.6); x, _, z = polar(q, a); k = g.uniform(.22, .40); flat(s, [(x + k * u, z + k * v) for u, v in star(1, .40, 5, g.uniform(0, 6))], 1.24, ('coral', 'orange', 'coral')[i % 3])
    for i in range(26): a = g.uniform(0, 360); q = g.choice((15.6, 16.8, 17.4)); y = .6 if q > 16 else 1.2; x, _, z = polar(q, a); [s.tube(bend([(x + .1 * j, y, z), (x + .1 * j + g.uniform(-.2, .2), y + .5, z + g.uniform(-.2, .2)), (x + .1 * j + g.uniform(-.3, .3), y + g.uniform(.8, 1.3), z)], 3), [.05, .045, .035, .01], 'moss', n=4) for j in range(3)]
    for b, r, k in ((38, 18.9, 1.0), (130, 19.6, .8), (215, 19.0, 1.1), (312, 19.8, .9)):                    # corners that broke off, still paved on one side
        with s.at(polar(r, b, .12), (24, b * 2, -16), k):
            W_ = [(1.25 * q * (1 + .16 * math.sin(2.1 * i + b)) * math.cos(TAU * i / 9), 1.0 * q * (1 + .16 * math.cos(1.7 * i + b)) * math.sin(TAU * i / 9)) for i in range(9) for q in (1,)]; s.rings([[(x * q, y, z * q) for x, z in W_] for q, y in ((.55, -.7), (.96, -.35), (1.0, .10), (.97, .30))], 'twall', cap1=False, crease=14); flat(s, [(x * .97, z * .97) for x, z in W_], .31, 'tfloor'); [s.rings([ring(.16 * w, .31 + .16 * h, 6, x, z) for w, h in ((1, 0), (.6, .45), (.18, .62))], 'barn', cap0=False, crease=10) for x, z in ((.4, .2), (-.5, -.3), (.1, -.6))]
    for b in (45, 135, 225, 315):                    # fish-headed spouts, dry now that everything's wet
        with s.at(polar(15.6, b, 1.2), (0, b, 0)): turned(s, ((.62, 0), (.55, .3), (.36, .5)), 'barn', n=8); s.blob((0, .95, .1), (.46, .50, .62), 'barn', n=8, k=5); s.rings([[(.24 * e * math.cos(t), .86 + .20 * e * math.sin(t), .66 + z) for t in np.arange(8) * TAU / 8] for e, z in ((1.2, 0), (1.3, .12), (.8, .14))], 'barn', cap1=False, crease=16); [s.blob((q * .34, 1.14, .38), (.12, .13, .10), 'charm', n=6, k=4) for q in (-1, 1)]; [s.mesh(np.array([(q * .30, 1.2, 0), (q * .85, 1.55, -.35), (q * .70, .9, -.35)]), [(0, 1, 2), (2, 1, 0)], 'barn', orient=False) for q in (-1, 1)]; s.mesh(np.array([(0, 1.35, .3), (0, 1.95, -.25), (0, 1.2, -.5)]), [(0, 1, 2), (2, 1, 0)], 'barn', orient=False)


@prop(F, 48, ground=None)
def SeaBed(s):
    """The floor of the sea round it: ripples, a hollow under the platform, banks rising toward the dark at 90 m. Slot @Sand."""
    s.paint('sand', 'tile', C(1, 1, 1), slot='@Sand'); s.step = 8; n = 48; Q = (0.01, 14, 20, 27, 35, 44, 54, 64, 74, 82, 90); h = lambda q, a: (0 if q < 18 else .16 * math.sin(q * .9 + 3 * math.sin(math.radians(a) * 2)) * min(1, (q - 18) / 10)) + max(0, q - 70) ** 1.5 * .10 * (1 + .35 * math.sin(math.radians(a) * 5)) - .02
    P = [polar(q, 360 * k / n, h(q, 360 * k / n)) for q in Q for k in range(n)]; fixed(s, P, [(j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n) for j in range(len(Q) - 1) for k in range(n)], 'sand')


@prop(F, 64, ground=None)
def SeaWall(s):
    """What 80 m of water looks like: rocks and weed getting fainter, then only blue; overhead the bright side of the waves. Slots Deep, Mid, Near (rocks, from the back forward), Surface."""
    [s.paint(n.lower(), 'glow', C(1, 1, 1), slot=n, cool=C(.86, .90, .94)) for n in ('Deep', 'Mid', 'Near', 'Surface')]; s.step = 60; n = 40; A = [360 * k / n for k in range(n)]; skin(s, [[polar(q, a, y) for a in A] for q, y in ((90, -1), (90, 30), (88, 62))], 'deep')
    for r, m, lo, hi, seed in ((87, 'mid', 14, 34, 1), (80, 'near', 6, 20, 2)):
        g = np.random.default_rng(seed); a = 0.0
        while a < 360: w = g.uniform(5, 13); H = g.uniform(lo, hi); prof = ((0, 0), (.10, .45), (.24, .62), (.34, .95), (.48, 1.0), (.60, .74), (.78, .52), (.92, .30), (1, 0)); P = [polar(r, a + w * f, H * y + 3) for f, y in prof]; B = [polar(r, a + w * f, -1) for f, _ in prof]; fixed(s, P + B, [(i, i + 1, 9 + i + 1, 9 + i) for i in range(8)], m); a += w * g.uniform(.45, .78)
    g = np.random.default_rng(7); X = np.linspace(-92, 92, 13); H = g.uniform(-1.6, 1.2, (13, 13)); P = [(x, 61 + H[i][j], z) for i, z in enumerate(X) for j, x in enumerate(X)]; fixed(s, P, [(i * 13 + j, i * 13 + j + 1, (i + 1) * 13 + j + 1, (i + 1) * 13 + j) for i in range(12) for j in range(12)], 'surface')


# ------------------------------------------------------------------ the trial
@prop(F, 256, ground=None, colours=72)
def Trial(s):
    """Where a wizard sits their school's trial: a floating rock with a ring of paving on it for the duel, benches cut in the stone either side as in a small old theatre, a smaller ring at each end over a bridge, four beacons, seven stone chairs for the examiners, and an arch you came in by."""
    mats(s); n = 48; A = [360 * k / n for k in range(n)]
    def disc(cx, q, bands):
        for q0, q1, m in bands: f = lambda e, a: (polar(e, a)[0] + cx, 0, polar(e, a)[2]); fixed(s, ([(cx, 0, 0)] if q0 == 0 else [f(q0, a) for a in A]) + [f(q1, a) for a in A], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] if q0 == 0 else [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)], m)
    disc(0, 30, ((0, 9.9, 'tfloor'), (9.9, 10.8, 'gold'), (10.8, 27.2, 'tfloor'), (27.2, 28.0, 'stage')))
    s.paint('slate', 'stone', C(.33, .35, .50), crack=3); B = (300, 340, 20, 60, 120, 160, 200)                    # a ray for each school from the ring to where its guardian stands (WizardsVRCSceneBuilder.cs: TrialRays), and their star inside it
    for b, m in zip(B, ('red', 'teal', 'plum', 'green', 'slate', 'orange', 'cream')):
        d = V(*polar(1, b)); w = V(d[2], 0, -d[0]); flat(s, [tuple((d * q + w * x)[[0, 2]]) for q, x in ((11.2, -.55), (15.6, -1.5), (19.6, -1.5), (21.4, 0), (19.6, 1.5), (15.6, 1.5), (11.2, .55))], .014, 'rib'); flat(s, [tuple((d * q + w * x)[[0, 2]]) for q, x in ((11.5, -.32), (15.7, -1.2), (19.4, -1.2), (20.9, 0), (19.4, 1.2), (15.7, 1.2), (11.5, .32))], .026, m)
    flat(s, star(8.9, 5.0, 7, TAU / 14), .012, 'rib'); flat(s, star(8.7, 3.6, 7), .024, 'slate'); flat(s, star(4.6, 1.9, 7, TAU / 14), .036, 'rib'); round_(s, 1.7, .046, 'slate'); flat(s, star(1.55, .66, 7), .056, 'gold')
    for k, m in enumerate(('red', 'teal', 'plum', 'green', 'stage', 'orange', 'cream')): b = 360 / 7 * k; wedge(s, 3.4, 7.9, b, 2.2, .036, 'gold'); round_(s, .5, .024, m, 8, *polar(7.0, b + 180 / 7)[::2])
    for q in (-1, 1): disc(q * 47, 18, ((0, 9.9, 'tfloor'), (9.9, 10.6, 'gold'), (10.6, 16.6, 'tfloor'), (16.6, 17.4, 'stage'))); quad(s, (q * 26.6, .004, -5), (q * 26.6, .004, 5), (q * 31.6, .004, 5), (q * 31.6, .004, -5), 'tfloor') if q > 0 else quad(s, (-31.6, .004, -5), (-31.6, .004, 5), (-26.6, .004, 5), (-26.6, .004, -5), 'tfloor')
    def kerb(cx, r, gaps, h=1.0):                    # a low wall round the edge, open where the bridges are
        for k in range(n):
            a = 360 * (k + .5) / n
            if any(abs((a - g0 + 180) % 360 - 180) < w for g0, w in gaps): continue
            x, _, z = polar(r, a); s.box((x + cx, h / 2, z), (TAU * r / n + .05, h, .7), 'stage', rot=(0, a, 0)); s.box((x + cx, h + .06, z), (TAU * r / n + .1, .14, .95), 'rib', rot=(0, a, 0))
    kerb(0, 28.3, ((90, 11), (270, 11), (0, 56), (180, 56))); [kerb(q * 47, 17.7, ((270 if q > 0 else 90, 18),)) for q in (-1, 1)]
    for q in (-1, 1): [s.box((q * 29.1, .5, z), (4.4, 1.0, .6), 'stage') for z in (-5.2, 5.2)]
    for c in (0, 180):                    # the benches
        T = [c - 54 + 108 * k / 18 for k in range(19)]
        for j in range(4): q0, q1, y = 28.0 + 1.7 * j, 29.7 + 1.7 * j, .55 * (j + 1); P = lambda q, y: [polar(q, a, y) for a in T]; fixed(s, P(q0, y - .55) + P(q0, y) + P(q1, y), [(k + 1, k, 19 + k, 19 + k + 1) for k in range(18)] + [(19 + k, 38 + k, 38 + k + 1, 19 + k + 1) for k in range(18)], 'stage')
        P0 = [polar(34.8, a, 2.2) for a in T]; P1 = [polar(34.8, a, 4.2) for a in T]; P2 = [polar(35.7, a, 4.2) for a in T]; P3 = [polar(35.7, a, -1.2) for a in T]; fixed(s, P0 + P1 + P2 + P3, [(k + 1, k, 19 + k, 19 + k + 1) for k in range(18)] + [(19 + k, 38 + k, 38 + k + 1, 19 + k + 1) for k in range(18)] + [(38 + k, 57 + k, 57 + k + 1, 38 + k + 1) for k in range(18)], 'twall')
        for a in (T[0], T[-1]): s.mesh(np.array([polar(28.0, a, -1), polar(28.0, a, .55), polar(29.7, a, .55), polar(29.7, a, 1.1), polar(31.4, a, 1.1), polar(31.4, a, 1.65), polar(33.1, a, 1.65), polar(33.1, a, 2.2), polar(34.8, a, 2.2), polar(34.8, a, 4.2), polar(35.7, a, 4.2), polar(35.7, a, -1)]), [(0, 1, 2, 11), (2, 3, 4, 11), (4, 5, 6, 11), (6, 7, 8, 11), (8, 9, 10, 11), (11, 2, 1, 0), (11, 4, 3, 2), (11, 6, 5, 4), (11, 8, 7, 6), (11, 10, 9, 8)], 'stage', orient=False)
        for k in range(10): a = c - 48 + 96 * k / 9; x, _, z = polar(35.2, a); s.tube([(x, 4.2, z), (x, 7.4, z)], .09, 'panel', n=5); s.sheet(lambda u, v, a=a: tuple(V(*polar(35.15, a + 2.0 * (u - .5) * (1 - .1 * v), 7.2 - 2.3 * v * (1 - .16 * (1 - abs(2 * u - 1)) * (v > .9)))) + V(0, 0, .06 * math.sin(6 * u))), 4, 4, .03, ('red', 'blue', 'plum', 'green', 'grey')[k % 5]); s.blob((x, 7.5, z), (.15, .20, .15), 'gold', n=5, k=3)
        for k in range(16): a = c - 50 + 100 * ((k * 7) % 16) / 15.; j = k % 3; x, _, z = polar(28.9 + 1.7 * j, a); s.box((x, .55 * (j + 1) + .07, z), (.7, .14, .6), ('plum', 'red', 'blue')[k % 3], rot=(0, a + 7 * k, 0), bevel=.04)
    for k in range(7):                    # the examiners' chairs
        a = -33 + 11 * k; x, _, z = polar(33.6, a)
        with s.at((x, 2.2, z), (0, a + 180, 0)): s.box((0, .35, 0), (1.3, .7, 1.0), 'rib'); s.box((0, 1.4, -.42), (1.3, 2.2, .22), 'rib'); [s.spike((q * .5, 2.45, -.42), (q * .56, 3.0, -.42), .12, 'gold', n=5, steps=1) for q in (-1, 1)]; s.box((0, .76, .04), (1.0, .14, .8), ('red', 'blue', 'plum', 'green', 'slag', 'orange', 'sack')[k], bevel=.04)
    for x, z, m in ((-26, -26, 'red'), (26, -26, 'blue'), (-26, 26, 'green'), (26, 26, 'plum')):                    # four beacons on rocks of their own
        crag(s, 4.2, 9, int(abs(x) + z), 10, 'crag', x, z, -.2); flat(s, [(x + 4.0 * math.cos(a), z + 4.0 * math.sin(a)) for a in np.arange(10) * TAU / 10], -.02, 'stage'); turned(s, ((1.7, 0), (1.7, .7), (1.25, 1.0), (1.1, 6.6), (1.5, 7.2), (1.7, 7.4), (1.7, 7.9)), 'stage', x, z, n=8); [s.box((x + 1.12 * math.cos(a), 4.2, z + 1.12 * math.sin(a)), (.12, 4.6, .5), 'gold', rot=(0, -math.degrees(a), 0)) for a in np.arange(4) * TAU / 4 + TAU / 8]; turned(s, ((.8, 7.9), (1.3, 8.5), (1.45, 9.0), (1.2, 9.0)), 'brass', x, z, n=10); [s.spike((x + .5 * math.cos(a), 8.8, z + .5 * math.sin(a)), (x + .25 * math.cos(a), 10.6 + .8 * math.sin(3 * a), z + .25 * math.sin(a)), .42, 'glow', n=5) for a in np.arange(5) * TAU / 5]
    for z in (-10.6, -2.9): turned(s, ((.62, 0), (.62, .4), (.40, .6), (.36, 3.6), (.58, 3.9)), 'stage', -25.2, z, n=8)                    # the arch you came by
    s.tube(bend([(-25.2, 3.8, -10.6), (-25.2, 6.3, -8.9), (-25.2, 6.3, -4.6), (-25.2, 3.8, -2.9)], 8), .42, 'stage', n=6); s.rings([[(-25.2 + .22 * e, 6.45 + .7 * b, -6.75 + .7 * a) for a, b in star(1, .42, 5)] for e in (-1, 1)], 'gold', crease=20)
    crag(s, 28.9, 34, 5, 26, y=-.35); [crag(s, 18.2, 20, 6 + q, 20, x=q * 47, y=-.35) for q in (-1, 1)]
    for cx, r in ((0, 28.6), (-47, 18.0), (47, 18.0)): skin(s, [[(polar(q, a)[0] + cx, y, polar(q, a)[2]) for a in A] for q, y in ((r + .3, -1.6), (r + .1, .02))], 'crag', inside=False)


@prop(F, 256, ground=None, colours=72)
def DuelDais(s):
    """What a duelling ring is laid in: twenty-four long stones with a step cut in them, no two quite level, a brass diamond in every other one; a rule of gold round the inside with a mark for every four degrees; and at eight points a corner stone with a gem in a brass seat. The skirt goes down .7 m, for ground that isn't flat."""
    mats(s); R, G = 9.3, -.14; g = np.random.default_rng(9); s.paint('kerb', 'stone', C(.54, .53, .70), crack=5); s.paint('kerb2', 'stone', C(.46, .45, .62), crack=4); s.paint('bed', 'stone', C(.22, .21, .32), crack=2); n = 48
    skin(s, [[polar(q, 360 * k / n, y) for k in range(n)] for q, y in ((R + .56, G - .6), (R + .56, G - .03), (R + .26, -.12), (R - .05, -.05))], 'bed', inside=False)
    for k in range(24):
        A = [15 * k + d for d in (.14, 7.5, 14.86)]; o, y0 = g.uniform(-.035, .03), g.uniform(-.010, .002); P = ((R - .04, -.012), (R + .18, -.012), (R + .235, -.040), (R + .25, -.086), (R + .50 + o, -.094 + y0), (R + .575 + o, -.120 + y0), (R + .60 + o, G - .6))
        skin(s, [[polar(q, a, y) for a in A] for q, y in P[::-1]], ('kerb', 'kerb2')[k % 2], inside=False, shut=False)
        if k % 2: flat(s, [polar(R + .27, 15 * k + 7.5)[::2], polar(R + .385, 15 * k + 9.3)[::2], polar(R + .50 + min(o, 0), 15 * k + 7.5)[::2], polar(R + .385, 15 * k + 5.7)[::2]], -.078, 'brass')
    fixed(s, [polar(R - .006, 360 * k / 72, .003) for k in range(72)] + [polar(R + .022, 360 * k / 72, .003) for k in range(72)], [(k, 72 + k, 72 + (k + 1) % 72, (k + 1) % 72) for k in range(72)], 'gold')
    for k in range(90): b = 4 * k; w = .22 if k % 5 else .42; q = R + (.10 if k % 5 else .155); fixed(s, [polar(R + .022, b - w, .001), polar(q, b - w, .001), polar(q, b + w, .001), polar(R + .022, b + w, .001)], [(0, 1, 2, 3)], 'gold')
    for k in range(8):
        with bay(s, 22.5 + 45 * k, R):
            s.box((0, -.11, -.37), (.92, .30, .60), 'kerb', taper=(.90, .86), bevel=.03); s.rings([ring(q, y, 8, 0, -.37) for q, y in ((.25, .035), (.25, .062), (.18, .082))], 'brass', cap0=False, crease=20); s.rings([ring(q, y, 6, 0, -.37) for q, y in ((.15, .070), (.16, .115), (.07, .175))], 'charm', cap0=False, crease=10); [s.box((x, .038, -.37), (.05, .012, .40), 'bed') for x in (-.33, .33)]


@prop(F, 64, ground=None)
def Moon(s):
    """A full moon the way it would be cut out of tin: a rim, seas, craters with one bright edge."""
    s.paint('moon', 'glow', C(1, 1, 1), slot='Charm', cool=C(.80, .84, .95)); s.paint('sea', 'glow', C(.80, .84, .90), slot='Charm', cool=C(.70, .74, .88)); s.paint('halo', 'glow', C(.55, .62, .80), slot='Charm', cool=C(.40, .48, .70)); s.step = 8; g = np.random.default_rng(3)
    def blot(x, y, q, z, m, n=9, w=.12): P = [(x + q * (1 + w * math.sin(3 * a + x)) * math.cos(a), y + q * (1 + w * math.sin(3 * a + x)) * math.sin(a), z) for a in np.arange(n) * TAU / n]; fixed(s, P, [tuple(range(n))], m)
    blot(0, 0, 11, 0, 'moon', 20, 0)
    for k in range(28): a, b = TAU * k / 28, TAU * (k + .55) / 28; q = 13.2 if k % 2 else 12.4; fixed(s, [(11.7 * math.cos(a), 11.7 * math.sin(a), 0), (q * math.cos(a), q * math.sin(a), 0), (q * math.cos(b), q * math.sin(b), 0), (11.7 * math.cos(b), 11.7 * math.sin(b), 0)], [(0, 1, 2, 3)], 'halo')
    for x, y, q in ((-3.6, 3.4, 2.9), (3.7, 3.9, 2.3), (.6, -3.6, 3.6), (-6.4, -2.6, 1.7), (6.6, -1.2, 1.9)): blot(x, y, q, .15, 'sea')
    for x, y, q in ((-1.2, 6.8, .9), (5.6, 6.2, .7), (-7.6, 1.6, .8), (2.4, .4, .7), (-3.4, -7.6, 1.0), (5.2, -6.4, .9), (8.6, 2.4, .5)): blot(x, y, q, .15, 'sea', 7, 0); blot(x - q * .22, y + q * .22, q * .62, .3, 'moon', 7, 0)
