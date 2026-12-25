"""What you see before you're in the world (family Dream): the title screen's floating isles and the dais you stand on, and the visions a new wizard dreams while they lie in the headmaster's study.

Isle        Starfall Isle as it floats beyond the title: the ring castle, the great tree, the little houses round the rim; 30 m across, its lawn at y 0.  IsleCrystal: what turns over it.
IsleRuin, IsleTree   the two small ones either side.  Dais: 6.6 m across, its top at y 0.
Crystal, Rift, Legion, Her, Stars   the five visions, each standing on y 0 and looking to -z, where the dreamer is.
Metres, y up. Slots: Glow (lamps, visors, stars), Charm (the crystal, the rift's light)."""
import math

import numpy as np

from props import prop
from props_quest import flat, mats as questmats, ring, rock, turned
from props_spire import fixed, polar, skin, star
from psxkit.paint import C
from psxkit.sculpt import bend

F = 'Dream'
TAU = math.tau
V = lambda *a: np.array(a, float)


def mats(s):
    questmats(s)
    [s.paint(n, k, C(*c), **kw) for n, k, c, kw in (('crag', 'stone', (.42, .32, .46), dict(crack=3)), ('lawn', 'plain', (.32, .60, .38), dict(brush=.5)), ('wallstone', 'stone', (.76, .70, .82), dict(crack=4)), ('roofblue', 'plain', (.34, .28, .74), dict(brush=.4)), ('roofred', 'plain', (.70, .20, .34), dict(brush=.4)), ('roofgreen', 'plain', (.20, .52, .50), dict(brush=.4)), ('bark', 'wood', (.42, .28, .24), {}), ('crown', 'plain', (.58, .30, .66), dict(brush=.6)), ('crown2', 'plain', (.46, .24, .60), dict(brush=.6)), ('cap', 'plain', (.70, .32, .78), dict(brush=.3)), ('water', 'plain', (.36, .62, .92), dict(brush=.4)), ('foam', 'plain', (.86, .94, 1.0), dict(brush=.3)),
                                       ('shade', 'plain', (.13, .11, .24), dict(brush=.25)), ('shade2', 'plain', (.20, .16, .34), dict(brush=.25)), ('grim', 'metal', (.30, .30, .36), {}), ('grimlit', 'metal', (.50, .30, .30), {}), ('blood', 'cloth', (.62, .08, .12), dict(folds=2)), ('mane', 'cloth', (.78, .52, .26), dict(folds=2)), ('paving', 'stone', (.48, .43, .60), dict(crack=4)))]
    s.paint('charm', 'glow', C(1, 1, 1), slot='Charm', cool=C(.60, .72, .86))


def crag(s, r, depth, seed=0, n=16, m='crag', x=0.0, z=0.0, y=0.0, sq=1.0):
    """The rock an isle hangs by: a ragged root, narrowing."""
    g = np.random.default_rng(seed); J = [g.uniform(.86, 1.14, n) for _ in range(6)]; s.rings([[(x + r * q * J[i][k] * math.cos(TAU * k / n), y - depth * d + (g.uniform(-.05, .05) * depth if 0 < i < 5 else 0), z + r * sq * q * J[i][k] * math.sin(TAU * k / n)) for k in range(n)] for i, (q, d) in enumerate(((1.0, .0), (1.02, .10), (.80, .30), (.52, .56), (.26, .80), (.05, 1.0)))][::-1], m, cap0=False, cap1=False, crease=12)
    for i in range(5): a = g.uniform(0, TAU); q = g.uniform(.25, .7) * r; s.spike((x + q * math.cos(a), y - depth * (.75 - .55 * q / r), z + q * sq * math.sin(a)), (x + q * .9 * math.cos(a), y - depth * (.95 - .30 * q / r), z + q * .9 * sq * math.sin(a)), r * .10, m, n=5, steps=1)


def tower(s, x, z, r, h, hat, top=1.6, m='wallstone', y=0.0, lit=2, n=8):
    turned(s, ((r * 1.12, y), (r * 1.08, y + h * .08), (r, y + h * .14), (r * .96, y + h * .86), (r * 1.18, y + h * .94), (r * 1.18, y + h)), m, x, z, n=n); turned(s, ((r * 1.42, y + h - .04), (r * 1.0, y + h + top * .30), (r * .42, y + h + top * .68), (.02, y + h + top)), hat, x, z, n=n); s.blob((x, y + h + top, z), (r * .14, r * .20, r * .14), 'gold', n=5, k=3)
    for i in range(lit): a = -math.pi / 2 + (i - (lit - 1) / 2) * 1.0; s.box((x + r * .99 * math.cos(a), y + h * (.45 + .22 * (i % 2)), z + r * .99 * math.sin(a)), (r * .34, r * .62, r * .10), 'glow', rot=(0, 90 - math.degrees(a), 0))


def canopy(s, c, R, n, seed, mats_=('crown', 'crown2')):
    g = np.random.default_rng(seed)
    for i in range(n): a = i * 2.39996; q = R * .78 * math.sqrt(i / n); k = R * g.uniform(.30, .44); s.blob((c[0] + q * math.cos(a), c[1] + R * .34 * (1 - (q / R) ** 2) + g.uniform(-.06, .06) * R, c[2] + q * math.sin(a)), (k, k * .62, k), mats_[i % len(mats_)], n=7, k=4)


# ================================================================== the title
@prop(F, 256, ground=None, colours=72)
def Isle(s):
    """Starfall Isle: the castle is a ring with a garden and a purple tree in the middle of it, roofs of three colours, the headmaster's tower on the side away from you, a gate toward you, and round the rim the houses people live in, each in its hat; water falls off the edge."""
    mats(s); crag(s, 15.4, 17, 3, 20); n = 28; s.rings([[(15.4 * (1 + .03 * math.sin(k * 2.7)) * q * math.cos(TAU * k / n), y, 15.4 * (1 + .03 * math.sin(k * 2.7)) * q * math.sin(TAU * k / n)) for k in range(n)] for q, y in ((1.0, -.5), (1.02, -.1), (.97, .12), (.02, .16))], 'lawn', cap0=False, crease=40)
    hats = ('roofblue', 'roofgreen', 'roofred', 'roofblue')
    for k in range(18):                    # the ring, a length at a time; open where the gate is, toward -z
        a0, a1 = 360 * k / 18 + 10 - 5, 360 * (k + 1) / 18 + 10 - 5; am = (a0 + a1) / 2; d = abs((am - 180 + 180) % 360 - 180)
        if d < 12: continue
        h = 3.6 + (1.0 if d > 120 else 0) + .5 * (k % 3 == 0); P = lambda r, a, y: polar(r, a, y); q0, q1 = 7.2, 9.7
        s.mesh(np.array([P(q1, a0, 0), P(q1, a1, 0), P(q1, a1, h), P(q1, a0, h), P(q0, a0, 0), P(q0, a1, 0), P(q0, a1, h), P(q0, a0, h)]), [(0, 3, 2, 1), (4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5)], 'wallstone'); s.mesh(np.array([P(q1 + .3, a0, h - .1), P(q1 + .3, a1, h - .1), P(8.45, a1, h + 1.7), P(8.45, a0, h + 1.7), P(q0 - .3, a1, h - .1), P(q0 - .3, a0, h - .1)]), [(0, 1, 2, 3), (4, 5, 3, 2), (0, 3, 5), (1, 4, 2)], hats[(k // 3) % 4])
        for r_, sgn in ((q1 + .02, 1), (q0 - .02, -1)):
            for j in range(3): b = a0 + (a1 - a0) * (j + .5) / 3; [s.box(P(r_, b, y), (.36, .56, .06), 'glow', rot=(0, b, 0)) for y in ((1.2, 2.5) if h < 4.2 else (1.2, 2.5, 3.7))]
    [tower(s, *polar(8.5, b)[::2], r, h, hat, top) for b, r, h, hat, top in ((168, .95, 5.8, 'roofblue', 2.8), (192, .95, 5.8, 'roofblue', 2.8), (100, 1.0, 6.4, 'roofred', 3.0), (262, 1.0, 6.4, 'roofgreen', 3.0), (52, .9, 6.8, 'roofblue', 2.8), (310, .9, 6.8, 'roofred', 2.8))]
    s.box((0, 1.9, -8.5), (2.4, 3.8, 1.6), 'wallstone'); s.rings([[(x, y, -9.32 + z) for x, y in ((-.75, 0), (.75, 0), (.75, 1.5), (.4, 2.15), (-.4, 2.15), (-.75, 1.5))] for z in (0, .03)][::-1], 'glow', cap1=False); s.box((0, 3.95, -8.5), (2.7, .3, 1.9), 'gold')
    tower(s, 0, 9.0, 2.0, 13.0, 'roofblue', 5.4, lit=3, n=10); [tower(s, q * 1.9, 9.4, .62, 10.2, 'roofred', 2.4, lit=1) for q in (-1, 1)]; s.rings([[(.95 * math.cos(t), 10.4 + .95 * math.sin(t), 9.0 - 2.02 - z) for t in np.arange(12) * TAU / 12] for z in (0, .10)], 'cream', cap0=False, crease=20); s.box((.12, 10.7, 6.84), (.10, .66, .05), 'ink', rot=(0, 0, -20)); s.box((-.18, 10.34, 6.84), (.10, .5, .05), 'ink', rot=(0, 0, 74))
    s.tube(bend([(0, 0, 0), (.25, 2.6, .1), (-.15, 5.0, 0), (.2, 7.6, .1)], 6), [1.15, .84, .72, .66, .62, .56, .44], 'bark', n=8); [s.tube(bend([(.05, 4.6 + .4 * i, 0), (1.8 * math.cos(a), 6.2 + .3 * i, 1.8 * math.sin(a)), (3.4 * math.cos(a), 7.4, 3.4 * math.sin(a))], 4), [.36, .28, .22, .15, .09], 'bark', n=5) for i, a in enumerate(np.arange(5) * TAU / 5 + .4)]; canopy(s, (0, 8.0, 0), 5.8, 17, 2); [s.blob((q * math.cos(a), 6.9 - .3 * (i % 3), q * math.sin(a)), (.14, .18, .14), 'glow', n=5, k=3) for i, (a, q) in enumerate(((k * 1.9, 2.4 + .7 * (k % 4)) for k in range(12)))]
    flat(s, [polar(6.6 * (1 + .05 * math.sin(k * 2)), 360 * k / 18)[::2] for k in range(18)], .20, 'water'); flat(s, [polar(4.6 * (1 + .06 * math.sin(k * 3)), 360 * k / 18)[::2] for k in range(18)], .30, 'lawn'); s.box((0, .34, -5.6), (1.3, .16, 2.6), 'paving')
    for k in range(13):                    # the houses on the rim
        b = 205 + (360 - 50) * k / 12; x, _, z = polar(12.7, b)
        if k % 4 == 1: turned(s, ((.86, 0), (.80, 1.7)), 'cream', x, z, n=8); turned(s, ((1.45, 1.5), (1.25, 2.2), (.7, 2.75), (.05, 2.95)), 'cap', x, z, n=9); [s.blob((x + .95 * math.cos(t), 2.3, z + .95 * math.sin(t)), (.18, .12, .18), 'white', n=5, k=3) for t in (.5, 2.3, 4.2)]
        else: tower(s, x, z, .82, 2.5, hats[k % 4], 1.9, lit=0)
        c = V(*polar(12.7 - .88, b, 0)); s.box((c[0], 1.35, c[2]), (.34, .42, .08), 'glow', rot=(0, b, 0)); c = V(*polar(12.7 + .86, b, 0)); s.box((c[0], 1.35, c[2]), (.34, .42, .08), 'glow', rot=(0, b, 0))
    g = np.random.default_rng(8); [canopy(s, (*polar(11.0, b, 1.5),), .85, 4, i, ('crown', 'lawn')) or s.tube([polar(11.0, b, 0), polar(11.0, b, 1.5)], .13, 'bark', n=5) for i, b in enumerate((150, 214, 240, 118, 74, 286, 330, 28))]
    for b, w in ((214, 1.4), (128, 1.0)):                    # the water off the edge
        gg = np.random.default_rng(int(b))
        for j in range(6): c = b + (j - 2.5) * w * 1.05; L_ = 7 + 5 * gg.uniform(); s.sheet(lambda u, v, c=c, L_=L_, j=j: tuple(V(*polar(14.5 + 1.9 * min(1, v * 3) ** .6 + .5 * v + .10 * (j % 2), c + (u - .5) * w * 1.25 * (1 - .55 * v), .22 + .25 * math.sin(min(1, v * 3) * 2.2) - L_ * max(0, v - .12) ** 1.35))), 1, 7, .06, ('water', 'foam')[j % 2])
        [s.blob(polar(16.9 + .4 * math.sin(j * 2), b + (j - 2) * w * .9, -7.4 - .5 * (j % 3)), (.55, .40, .55), 'foam', n=6, k=4) for j in range(5)]; s.box(tuple(V(*polar(13.0, b, .16))), (w * 1.35, .06, 3.9), 'water', rot=(0, b, 0))
    [s.box(polar(q, 180, .17), (1.5, .06, 1.2), 'paving') for q in (10.4, 11.7, 13.0, 14.2)]; [turned(s, ((.10, .1), (.07, .9), (.16, .96)), 'gold', q * 1.0, -z, n=5) or s.blob((q * 1.0, 1.15, -z), (.16, .20, .16), 'glow', n=6, k=4) for q in (-1, 1) for z in (10.8, 13.2)]


@prop(F, 48, ground=None)
def IsleCrystal(s):
    """The Starfall Crystal over the isle, in the claws of two broken rings, with its own small stars about it. Centred."""
    mats(s); s.rings([ring(q, y, 6) for q, y in ((.02, -3.6), (.95, -1.5), (1.25, .5), (.70, 2.4), (.02, 3.7))], 'charm', crease=8)
    for i, (r, w, t) in enumerate(((2.1, .16, (74, 0, 14)), (2.7, .13, (102, 40, -20)))): s.ringtube((0, 0, 0), r, w, 'gold', n=20, k=5, rot=t, arc=300)
    [s.rings([[(3.0 * math.cos(a) + q * x, .9 * math.sin(a * 2.5) + y, 3.0 * math.sin(a) + q * z) for x, _, z in ring(1, 0, 5)] for q, y in ((.02, -.8), (.32, .1), (.02, .9))], 'charm', crease=8) for a in np.arange(5) * TAU / 5 + .3]


@prop(F, 128, ground=None)
def IsleRuin(s):
    """A small isle with what's left of a gate on it: one good pillar, one broken, a lintel that never fell, and somebody's campfire."""
    mats(s); crag(s, 4.4, 7.2, 7, 12); s.rings([[(4.4 * q * (1 + .05 * math.sin(k * 2.2)) * math.cos(TAU * k / 14), y, 4.0 * q * (1 + .05 * math.sin(k * 2.2)) * math.sin(TAU * k / 14)) for k in range(14)] for q, y in ((1, -.2), (1.02, .06), (.92, .24), (.02, .34))], 'lawn', cap0=False, crease=40)
    for x, h in ((-1.4, 4.3), (1.5, 2.5)): s.box((x, .5, 0), (1.25, .5, 1.25), 'wallstone'); s.rings([[(x + q * cx, y, q * cz) for cx, cz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, y in ((.46, .7), (.42, 1.4), (.45, 1.45), (.41, h - .35), (.44, h - .3), (.42 if h > 3 else .30, h + (0 if h > 3 else .2)))], 'wallstone', crease=16)
    with s.at((-.55, 4.75, 0), (0, 0, -9)): s.box((0, 0, 0), (3.0, .62, 1.1), 'wallstone'); s.box((0, .38, 0), (3.2, .16, 1.24), 'wallstone'); s.rings([[(q * x + .1, q * y, -.56 - z) for x, y in star(1, .42, 5)] for q, z in ((.24, 0), (.24, .06))][::-1], 'glow', crease=20)
    [rock(s, (x, .2, z), r, 'wallstone', i, 6) for i, (x, z, r) in enumerate(((2.6, -.9, .5), (.6, 1.3, .36), (2.9, .8, .3), (-2.9, 1.1, .34)))]; [s.tube([(.4 + .36 * math.cos(a), .34, -1.9 + .36 * math.sin(a)), (.4, .72, -1.9)], .07, 'bark', n=5) for a in np.arange(5) * TAU / 5]; s.spike((.4, .5, -1.9), (.4, 1.35, -1.9), .20, 'glow', n=5); s.tube([(-1.0, .5, -.5), (-1.3, 2.2, -.52), (-.9, 3.6, -.5)], .06, 'leaf', n=4); [s.blob((-1.1 + .3 * math.sin(i * 2), .9 + .5 * i, -.55), (.24, .16, .12), 'leaf', n=5, k=3) for i in range(6)]


@prop(F, 128, ground=None)
def IsleTree(s):
    """A small isle with a tree on it, a swing on the tree, and a letterbox."""
    mats(s); crag(s, 4.3, 7.6, 11, 12); s.rings([[(4.3 * q * (1 + .05 * math.sin(k * 1.7)) * math.cos(TAU * k / 14), y, 3.9 * q * (1 + .05 * math.sin(k * 1.7)) * math.sin(TAU * k / 14)) for k in range(14)] for q, y in ((1, -.2), (1.02, .06), (.9, .28), (.02, .5))], 'lawn', cap0=False, crease=40)
    s.tube(bend([(.2, .3, .1), (-.1, 1.8, .2), (.35, 3.4, 0), (.1, 4.8, .1)], 6), [.62, .44, .38, .36, .33, .28, .2], 'bark', n=7); [s.tube(bend([(.2, 3.0 + .3 * i, 0), (1.2 * math.cos(a), 4.0, 1.2 * math.sin(a)), (2.2 * math.cos(a), 4.6, 2.2 * math.sin(a))], 4), [.2, .17, .13, .09, .05], 'bark', n=5) for i, a in enumerate((3.3, 5.2, 1.0, 2.2))]; canopy(s, (.1, 5.0, .1), 3.3, 11, 5, ('crown', 'leaf', 'crown2')); [s.tube([(-1.7 + q, 4.3, -.5), (-1.7 + q, 1.35, -.5)], .025, 'sack', n=3) for q in (-.35, .35)]; s.box((-1.7, 1.32, -.5), (.9, .07, .34), 'plank')
    s.tube([(2.4, .3, -1.7), (2.4, 1.2, -1.7)], .06, 'bark', n=5); s.box((2.4, 1.4, -1.7), (.42, .36, .6), 'red', bevel=.05); s.box((2.64, 1.62, -1.7), (.04, .28, .10), 'gold'); [s.blob((1.4 * math.cos(i * 1.7), 4.0 - .2 * (i % 3), 1.4 * math.sin(i * 1.7)), (.10, .14, .10), 'glow', n=5, k=3) for i in range(6)]


@prop(F, 192, ground=None, colours=64)
def Dais(s):
    """What you stand on at the title: an eight-sided dais of violet stone bound in gold, a star let into it, eight lanterns on the corners, hung over nothing on a root of rock with crystals in it."""
    mats(s); n = 8; oct_ = lambda q, y: [(q * math.cos(TAU * (k + .5) / n), y, q * math.sin(TAU * (k + .5) / n)) for k in range(n)]
    s.rings([oct_(q, y) for q, y in ((2.7, -.95), (3.25, -.55), (3.30, -.18), (3.42, -.14), (3.42, -.02), (3.22, .0))], 'paving', cap0=False, cap1=False, crease=20); s.rings([oct_(q, y) for q, y in ((3.44, -.14), (3.47, -.09), (3.44, -.03))], 'gold', cap0=False, cap1=False, crease=20); fixed(s, oct_(3.22, 0), [tuple(range(n))[::-1]], 'paving')
    flat(s, [(x, z) for x, z in star(2.95, 1.25, 8)], .010, 'plum'); flat(s, [(x, z) for x, z in star(2.2, .9, 8, TAU / 16)], .014, 'blue'); [s.box((2.9 * math.cos(TAU * k / 8 + .39), .006, 2.9 * math.sin(TAU * k / 8 + .39)), (.12, .02, .5), 'gold', rot=(0, -math.degrees(TAU * k / 8 + .39) + 90, 0)) for k in range(8)]
    for k in range(n):
        a = TAU * (k + .5) / n; x, z = 3.18 * math.cos(a), 3.18 * math.sin(a); turned(s, ((.20, 0), (.20, .12), (.10, .2), (.08, .74), (.17, .82)), 'paving', x, z, n=6); s.blob((x, 1.0, z), (.13, .18, .13), 'glow', n=6, k=4); turned(s, ((.17, 1.14), (.04, 1.30)), 'gold', x, z, n=6); [s.tube(bend([(x + .13 * math.cos(b), .82, z + .13 * math.sin(b)), (x + .19 * math.cos(b), 1.0, z + .19 * math.sin(b)), (x + .13 * math.cos(b), 1.16, z + .13 * math.sin(b))], 2), .02, 'gold', n=3) for b in np.arange(4) * TAU / 4]
    crag(s, 3.0, 4.4, 21, 12, y=-.8); g = np.random.default_rng(5)
    for i in range(9): a = g.uniform(0, TAU); q = g.uniform(1.2, 2.6); y = -1.4 - (2.6 - q) * 1.2; d = V(math.cos(a), -.5, math.sin(a)); d /= np.linalg.norm(d); p = V(q * math.cos(a), y, q * math.sin(a)); s.spike(tuple(p - d * .2), tuple(p + d * g.uniform(.5, 1.1)), .16, 'charm', n=5, steps=1)


# ================================================================== the visions
@prop(F, 128, ground=None, colours=64)
def Crystal(s):
    """The first thing they show you: the Starfall Crystal on its basin, blazing, the castle dark behind it, stars coming down."""
    mats(s); turned(s, ((1.6, 0), (1.6, .22), (1.15, .34), (.85, .6), (1.25, .92), (1.45, 1.0), (1.30, 1.04), (.8, .86)), 'wallstone', n=12); [s.box((1.42 * math.cos(a), .60, 1.42 * math.sin(a)), (.16, .5, .12), 'gold', rot=(0, -math.degrees(a), 0)) for a in np.arange(8) * TAU / 8]
    s.rings([ring(q, y, 6) for q, y in ((.05, .9), (.52, 1.8), (.70, 3.0), (.36, 4.2), (.02, 4.9))], 'charm', crease=8); [s.rings([[(1.1 * math.cos(a) + y * .25 * math.cos(a) + q * x, 1.0 + y, 1.1 * math.sin(a) + y * .25 * math.sin(a) + q * z) for x, _, z in ring(1, 0, 5)] for q, y in ((.16, 0), (.20, .5), (.02, .9 + .5 * (i % 3)))], 'charm', crease=8) for i, a in enumerate(np.arange(7) * TAU / 7 + .3)]
    for x, z, r, h, t in ((-6.6, 7.4, 1.0, 6.4, 3.0), (-4.1, 7.0, .85, 8.6, 3.0), (-2.2, 8.2, .7, 6.6, 2.4), (2.3, 8.2, .7, 7.2, 2.4), (3.9, 7.0, .9, 8.0, 3.2), (6.4, 7.4, 1.05, 6.0, 3.0), (0, 9.6, 1.7, 9.6, 4.8)): turned(s, ((r * 1.1, 0), (r, .8), (r * .95, h * .88), (r * 1.2, h * .95), (r * 1.2, h)), 'shade', x, z, n=8); turned(s, ((r * 1.45, h - .05), (r, h + t * .3), (r * .4, h + t * .68), (.02, h + t)), 'shade2', x, z, n=8); [s.box((x + dx * r, h * f, z - r * 1.0), (.22, .4, .08), 'glow') for dx, f in ((-.3, .6), (.3, .42))]
    s.box((0, 2.3, 8.2), (13.6, 4.6, .8), 'shade'); [s.box((-6.4 + 1.07 * i, 4.9, 8.2), (.6, .7, .8), 'shade') for i in range(13)]
    for i in range(9): x, y, z = -6.2 + 1.55 * i, 6.2 + .8 * ((i * 37) % 5) * .8, 2.0 + i % 3; d = V(.36, -.55, -.62); d /= np.linalg.norm(d); p = V(x, y, z); s.rings([[tuple(p + V(q * a, q * b, 0)) for a, b in star(1, .42, 5)] for q in (.26,)] + [[tuple(p + V(.02 * a, .02 * b, .12)) for a, b in star(1, .42, 5)]], 'glow', crease=10); s.tube([tuple(p), tuple(p - d * 1.9)], [.09, .01], 'glow', n=4)


@prop(F, 128, ground=None, colours=64)
def Rift(s):
    """The sky torn open: jagged plates of night bent back round a white tear, bits of somewhere else blowing out of it, and somebody small in a pointed hat, falling."""
    mats(s); g = np.random.default_rng(3); L = [(0, 6.4), (-.45, 5.3), (-.2, 4.7), (-.85, 3.7), (-.42, 3.1), (-.7, 2.1), (-.15, 1.4), (-.32, .7), (0, .05)]; Rr = [(0, 6.4), (.38, 5.4), (.15, 4.6), (.78, 3.9), (.50, 3.0), (.82, 2.3), (.25, 1.5), (.36, .8), (0, .05)]
    P = L + Rr[1:-1][::-1]; fixed(s, [(x * .86, y, .10) for x, y in P], [((len(P) - i) % len(P), len(P) - i - 1, i + 1, i) for i in range(0, 8)], 'charm')
    for k, (grow, z, m) in enumerate(((1.0, .0, 'shade2'), (1.0, .35, 'plum'), (1.0, .8, 'shade'))):                    # torn edges, curling back
        for side, E in ((-1, L), (1, Rr)):
            for i in range(8): (x0, y0), (x1, y1) = E[i], E[i + 1]; w = (.55 + .55 * k) * g.uniform(.7, 1.35); c = ((x0 + x1) / 2 + side * w, (y0 + y1) / 2 + g.uniform(-.3, .3)); s.mesh(np.array([(x0 + side * .06 * k, y0, z * .4), (x1 + side * .06 * k, y1, z * .4), (c[0], c[1], z - .55 - .25 * k)]), [(0, 1, 2), (2, 1, 0)], m, orient=False)
    for i in range(20): a = i * 2.39996; q = 1.5 + 2.6 * math.sqrt(i / 20); p = V(q * math.cos(a), 3.2 + .95 * q * math.sin(a), -.4 - .25 * (i % 5)); k = .12 + .10 * (i % 4); s.rings([[tuple(p + V(k * w * math.cos(t + i), k * h, k * w * math.sin(t + i))) for t in np.arange(5) * TAU / 5] for w, h in ((.3, -1), (1, -.2), (.8, .5), (.2, 1))], ('shade', 'crag', 'shade2')[i % 3], crease=10)
    [s.box((p[0], p[1], -.9), (.5, .30, .12), 'wallstone', rot=(20 * i, 30 * i, 17 * i)) for i, p in enumerate(((-2.4, 4.6), (2.3, 1.9), (2.7, 4.9), (-2.7, 1.7)))]
    with s.at((1.35, 1.9, -1.1), (0, 0, 42)): s.rings([ring(q, y, 7) for q, y in ((.34, -.62), (.22, .0), (.14, .22))], 'plum', crease=30); s.blob((0, .38, -.02), (.15, .16, .15), 'fur', n=7, k=4); [s.spike((q * .09, .48, 0), (q * .15, .70, .02), .06, 'fur', n=4, steps=1) for q in (-1, 1)]; s.rings([ring(q, y, 8) for q, y in ((.34, .50), (.32, .53), (.13, .56), (.07, .80))], 'plum', cap0=False, crease=20); s.spike((0, .78, 0), (.22, 1.06, .06), .07, 'plum', n=6); [s.tube([(q * .15, .1, -.02), (q * .42, .34, -.12)], [.06, .05], 'plum', n=5) for q in (-1, 1)]; [s.tube([(q * .09, -.6, 0), (q * .16, -.86, .06)], .06, 'dark', n=5) for q in (-1, 1)]; s.sheet(lambda u, v: (-.18 + .36 * u, .16 - .2 * v, .14 + .75 * v), 2, 4, .02, 'plum')


@prop(F, 128, ground=None, colours=64)
def Legion(s):
    """Iron, and fire, and drums: three ranks of the Dominion's soldiers, beasts in helms with slits lit red, shields locked, and banners behind them; a drum the size of a cart."""
    mats(s)
    def soldier(x, z, i):
        with s.at((x, 0, z), (0, 0, 0), 1.0 + .05 * math.sin(i * 2.3)):
            s.rings([[(cx * w, y, cz * d) for cx, cz in ((-1, -.7), (0, -1), (1, -.7), (1, .7), (0, 1), (-1, .7))] for y, w, d in ((.0, .30, .20), (.62, .25, .17), (.95, .31, .20), (1.28, .37, .23), (1.40, .18, .14))], 'grim', cap0=False, crease=20); [s.blob((q * .40, 1.30, 0), (.17, .14, .18), 'grim', n=6, k=4) for q in (-1, 1)]
            s.rings([[(cx * w, y, cz * d - .02) for cx, cz in ((-1, -.6), (0, -1.05), (1, -.6), (1, .7), (0, 1), (-1, .7))] for y, w, d in ((1.38, .15, .16), (1.50, .19, .20), (1.72, .18, .19), (1.86, .09, .10))], 'grim', crease=20); s.rings([[(cx * w, 1.52 + cy * w, z_) for cx, cy in ((-1, -.7), (1, -.7), (.8, .6), (-.8, .6))] for w, z_ in ((.13, -.16), (.09, -.36))][::-1], 'grim', crease=20)
            s.box((0, 1.655, -.205), (.25, .035, .03), 'glow'); [s.spike((q * .12, 1.80, .02), (q * (.20 if i % 3 else .15), 2.08 if i % 3 else 2.16, .04), .07, 'grim', n=4, steps=1) for q in (-1, 1)]
            s.rings([[(-.12 + q * cx, .80 + q * cy * 1.35, zz) for cx, cy in ((-.30, .42), (0, .52), (.30, .42), (.28, -.2), (0, -.55), (-.28, -.2))] for q, zz in ((1, -.24), (1, -.30), (.3, -.38))][::-1], 'blood', crease=20); s.tube([(.42, .05, -.12), (.42, 2.55, -.12)], .025, 'dark', n=4); s.spike((.42, 2.5, -.12), (.42, 2.95, -.12), .06, 'grimlit', n=4, steps=1)
    i = 0
    for r in range(3):
        for c in range(-3, 4): soldier(c * 1.12 + (r % 2) * .56, r * 1.5, i); i += 1
    for x in (-4.1, 0, 4.1):
        s.tube([(x, 0, 4.6), (x, 5.2, 4.6)], .06, 'dark', n=5); s.spike((x, 5.15, 4.6), (x, 5.7, 4.6), .10, 'grimlit', n=5, steps=1); s.tube([(x - .85, 4.9, 4.55), (x + .85, 4.9, 4.55)], .05, 'dark', n=5); s.sheet(lambda u, v: (x + 1.5 * (u - .5) * (1 - .10 * v), 4.85 - 2.7 * v * (1 - .16 * (1 - abs(2 * u - 1)) * (v > .9)), 4.48 + .10 * math.sin(5 * u + 3 * v)), 5, 5, .03, 'blood'); s.rings([[(x + .44 * math.cos(t), 3.75 + .44 * math.sin(t), 4.36 + z) for t in np.arange(10) * TAU / 10] for z in (0, .04)], 'ink', crease=20); s.rings([[(x + q * a, 3.75 + q * b, 4.32 + z) for a, b in star(1, .30, 4)] for q, z in ((.34, 0), (.34, .03))], 'glow', crease=20)
    for q in (-1, 1): s.tube([(q * 5.6, 1.2, 2.2), (q * 5.6, 1.2, 3.4)], .95, 'blood', n=12); s.rings([[(q * 5.6 + .90 * math.cos(t), 1.2 + .90 * math.sin(t), 2.16 + z) for t in np.arange(12) * TAU / 12] for z in (0, .05)], 'cream', crease=20); [s.ringtube((q * 5.6, 1.2, z), .97, .06, 'grim', n=12, k=4) for z in (2.24, 3.36)]


@prop(F, 128, ground=None, colours=64)
def Her(s):
    """She has not forgotten you: a lioness taller than her soldiers, in grey iron and a red cloak, her back to you and her tail round the hem of it, her head just beginning to turn; at her feet, what's left of a crystal."""
    mats(s); s.rings([[(cx * w, y, cz * d) for cx, cz in ((-1, -.6), (-.5, -1), (.5, -1), (1, -.6), (1, .6), (.5, 1), (-.5, 1), (-1, .6))] for y, w, d in ((0, .46, .34), (.9, .34, .26), (1.25, .36, .27), (1.75, .50, .32), (2.02, .42, .28), (2.12, .18, .16))], 'grim', cap0=False, crease=24)
    s.sheet(lambda u, v: ((.46 + .52 * v ** 1.3) * math.sin((u - .5) * 2.5) * 1.05, 2.06 - 2.02 * v, -.30 - .10 * math.cos((u - .5) * 2.5) - .34 * v ** 1.6 + .05 * math.sin(u * 22) * v), 12, 7, .05, 'blood'); s.tube([(-.52, 2.05, -.12), (0, 2.14, -.30), (.52, 2.05, -.12)], .09, 'mane', n=6)
    for q in (-1, 1): s.rings([[(q * (.50 + .30 * r_ * math.cos(t)), 1.98 + .22 * h, .02 + .30 * r_ * math.sin(t)) for t in np.arange(8) * TAU / 8] for r_, h in ((1.05, -.8), (1.12, 0), (.8, .7), (.2, 1))], 'grim', crease=16); s.spike((q * .66, 2.10, .0), (q * .98, 2.62, -.04), .12, 'grimlit', n=5, steps=1); s.tube(bend([(q * .62, 1.85, .0), (q * .74, 1.35, .10), (q * .60, .95, .28)], 4), [.15, .13, .11, .10, .09], 'grim', n=7); s.blob((q * .58, .86, .32), (.11, .13, .12), 'mane', n=6, k=4)
    with s.at((0, 2.10, .0), (0, -24, 0)): s.blob((0, .28, .02), (.25, .28, .27), 'mane', n=9, k=6); s.rings([ring(q, y, 9, 0, .0) for q, y in ((.29, .12), (.31, .30), (.27, .50), (.12, .64))], 'grim', cap0=False, crease=20); [s.blob((q * .27, .60, .0), (.13, .16, .06), 'mane', n=8, k=4) for q in (-1, 1)]; [s.spike((.26 * math.cos(a), .46, .26 * math.sin(a)), (.30 * math.cos(a), .84 + .10 * (i % 2), .30 * math.sin(a)), .06, 'gold', n=4, steps=1) for i, a in enumerate(np.linspace(math.pi * 1.08, math.pi * 1.92, 5))]; s.rings([[(cx * w, .20 + cy * w, z_) for cx, cy in ((-1, -.7), (1, -.7), (.8, .6), (-.8, .6))] for w, z_ in ((.14, .22), (.09, .42))], 'mane', crease=20); s.sheet(lambda u, v: (.20 * (2 * u - 1) * (1 + .7 * v), .40 - .95 * v, -.27 - .10 * v), 4, 4, .06, 'mane')
    s.tube(bend([(.18, .55, -.60), (.75, .16, -.95), (1.35, .10, -.75), (1.55, .42, -.35)], 8), .055, 'mane', n=5); s.blob((1.58, .55, -.30), (.13, .19, .13), 'dark', n=6, k=4); [s.box((q * .20, .08, .06), (.26, .16, .44), 'grim', bevel=.04) for q in (-1, 1)]; s.tube([(.60, .92, .34), (.72, .04, .62)], .028, 'grimlit', n=4)
    g = np.random.default_rng(6)
    for i in range(15): a = i * 2.39996; q = .7 + 1.5 * math.sqrt(i / 15); p = V(q * math.cos(a), .0, .9 + .8 * q * math.sin(a)); d = V(g.uniform(-.7, .7), 1, g.uniform(-.7, .7)); d /= np.linalg.norm(d); k = g.uniform(.25, .75); s.tube([tuple(p), tuple(p + d * k * .7), tuple(p + d * k)], [.13, .11, .01], 'charm', n=5)


@prop(F, 32, ground=None)
def Stars(s):
    """Stars about the title, some near, some far."""
    mats(s); g = np.random.default_rng(12)
    for i in range(17): x = -6.4 + .8 * i; y = (4.1 + .25 * ((i * 53) % 7)) if i % 2 else (.35 - .2 * ((i * 31) % 4)); k = g.uniform(.12, .30); s.rings([[(x + q * k * a, y + q * k * b, .5 + z) for a, b in star(1, .36, 4 if i % 3 else 6, g.uniform(0, 1))] for q, z in ((.05, -.10), (1, 0), (.05, .10))], 'glow', crease=8)
