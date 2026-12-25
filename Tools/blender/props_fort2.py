"""Calloway's Drill Fortress, the rest of it (family Fort): the war train and its bed, the Heron and the rock it drinks from, the gantry over the way in, the stores along the walls and the machines out in the yard. See props_fort.py."""
import math

import numpy as np

from props import prop
from props_bigdig import lining
from props_fort import F, TAU, WALL, bars, bulkhead, cog, crate, drum, flood, gauge, horn, mats, slab, stud, wheelv
from props_town import beam, quad
from psxkit.sculpt import bend, lerp, vec


def tyre(s, c, r=.95, w=.22, spokes=8, m='dark', hub='brass', axis=0):
    """A wheel on an axle along x (or z, axis=2)."""
    with s.at(c, (0, 90 if axis == 0 else 0, 0)):
        s.rings([[(q * math.cos(TAU * k / 14), q * math.sin(TAU * k / 14), z) for k in range(14)] for q, z in ((r * .80, -w / 2), (r, -w / 2), (r, w / 2), (r * .80, w / 2), (r * .80, -w / 2))], m, cap0=False, cap1=False, crease=30); [s.tube([(.1 * math.cos(a), .1 * math.sin(a), 0), (r * .85 * math.cos(a), r * .85 * math.sin(a), 0)], r * .06, 'red', n=4) for a in np.arange(spokes) * TAU / spokes]; s.rings([[(q * math.cos(TAU * k / 8), q * math.sin(TAU * k / 8), z) for k in range(8)] for q, z in ((.20 * r, -w * .7), (.20 * r, w * .7))], hub, crease=30)


# ------------------------------------------------------------------ the war train: it stands along z, its nose to -z, on a bed a metre high
@prop(F, 48, n=2, ground=None)
def Bed(s, i):
    """8 m of the train's bed, along z, filling a cell 8 wide: the ballast a metre high, its kerb on the yard's side (+x) painted yellow and black, sleepers and rails (centred on x .8, their tops at y 1.2), and at its back a wall of plate 9 m more. 1 has a water crane and a red lamp on it. @Plate, Rock; Lamp."""
    mats(s); quad(s, (4, 0, 4), (4, 0, -4), (3.9, 1.0, -4), (3.9, 1.0, 4), 'dark'); [quad(s, (3.96, .30, 4 - 1.0 * k), (3.96, .30, 3.5 - 1.0 * k), (3.90, .92, 3.1 - 1.0 * k), (3.90, .92, 3.6 - 1.0 * k), 'hazard') for k in range(7)]
    r = np.random.default_rng(60 + i); X = (3.9, 2.9, .8, -1.4, -2.9); Y = (1.0, 1.0, 1.10, 1.04, 1.0); [quad(s, (X[k], Y[k], 4), (X[k], Y[k], -4), (X[k + 1], Y[k + 1], -4), (X[k + 1], Y[k + 1], 4), 'steel' if k == 0 else 'trock') for k in range(4)]
    for k in range(6):
        z = -3.35 + 1.34 * k; s.box((.8 + r.uniform(-.06, .06), 1.10, z), (2.7, .14, .34), 'wood', rot=(0, r.uniform(-3, 3), 0))
    for q in (-1, 1):
        s.rings([[(.8 + q * .75 + a * w, y, z) for a, y, w in ((-1, 1.14, .09), (1, 1.14, .09), (1, 1.18, .04), (1, 1.24, .06), (-1, 1.24, .06), (-1, 1.18, .04))] for z in (-4, 4)], 'rail', cap0=False, cap1=False, crease=20)
    quad(s, (-2.9, 1.0, 4), (-2.9, 1.0, -4), (-2.9, 10, -4), (-2.9, 10, 4), 'tplate'); quad(s, (-2.9, 10, 4), (-2.9, 10, -4), (-4, 10, -4), (-4, 10, 4), 'dark'); s.rings([[(-2.9 + a * w, y, 3.7 + b * .3) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((1, .5), (9.6, .34), (10.3, .6))], 'dark', cap0=False, crease=20)
    for y in (3.4, 6.6):
        s.box((-2.84, y, 0), (.16, .30, 8), 'steel'); [stud(s, (-2.76, y, z), .09, d=(1, 0, 0)) for z in (-3, -1, 1, 3)]
    if i == 0:
        s.tube([(-2.6, 7.6, -4), (-2.6, 7.6, 4)], .16, 'cu', n=6); s.tube([(-2.6, 8.05, -4), (-2.6, 8.05, 4)], .10, 'red', n=6)
    else:
        s.tube(bend([(-1.9, 1.0, -1.5), (-1.9, 6.6, -1.5), (-1.4, 7.4, -1.5), (.6, 7.4, -1.5), (.7, 6.7, -1.5)], 4), .20, 'red', n=7); wheelv(s, (-1.55, 2.6, -1.5), .4, 'brass', (0, 90, 0)); s.tube([(3.5, 1.0, 2.2), (3.5, 4.0, 2.2)], .08, 'dark', n=5); s.rings([s.ring((3.5, y, 2.2), w, w, 7) for w, y in ((.24, 4.0), (.26, 4.45), (.10, 4.7))], 'lamp', crease=40); s.rings([s.ring((3.5, y, 2.2), w, w, 7) for w, y in ((.34, 4.7), (.08, 4.95))], 'dark', crease=30); s.tube([(-2.6, 7.6, -4), (-2.6, 7.6, 4)], .16, 'cu', n=6)


@prop(F, 64, ground=None)
def Engine(s):
    """The Ironhand, 13.4 m from tusks to coupling, 6.6 high: a locomotive with a boar's head for a plough, its bristles a row of blades down its back, its breath coming out of its nose. y 0 is the top of the rails; it runs from z -6.7 (the snout) to 6.7. @Plate; Glow, Lamp."""
    mats(s); s.box((0, 1.05, .9), (2.3, .5, 11.0), 'dark')
    for z in (-2.9, -.9, 1.1):
        [tyre(s, (q * 1.18, .92, z), .92, .24) for q in (-1, 1)]
    [tyre(s, (q * 1.10, .55, z), .55, .20, 6) for q in (-1, 1) for z in (-4.7, 3.0, 5.0)]; [s.box((q * 1.42, .92, -.9), (.12, .22, 4.4), 'brass') for q in (-1, 1)]; [s.rings([[(q * 1.35 + a * .34, 1.25 + b * .34, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (-5.0, -3.9)], 'steel', crease=20) for q in (-1, 1)]
    s.rings([[(w * math.cos(TAU * k / 14), 2.75 + w * 1.04 * math.sin(TAU * k / 14), z) for k in range(14)] for w, z in ((1.42, 3.4), (1.45, 0), (1.40, -2.8), (1.34, -4.0))], 'tplate', cap0=False, cap1=False, crease=30); [s.rings([[(1.50 * math.cos(TAU * k / 14), 2.75 + 1.56 * math.sin(TAU * k / 14), z + e) for k in range(14)] for e in (-.14, .14)], 'red' if n % 2 else 'dark', cap0=False, cap1=False, crease=30) for n, z in enumerate((-3.3, -1.7, -.1, 1.5, 3.0))]
    #  the head
    s.rings([[(w * math.cos(TAU * k / 12), y + h * math.sin(TAU * k / 12), z) for k in range(12)] for z, y, w, h in ((-3.9, 2.80, 1.62, 1.72), (-4.6, 2.75, 1.70, 1.70), (-5.4, 2.45, 1.35, 1.30), (-6.0, 2.20, .98, .92), (-6.5, 2.12, .84, .80), (-6.62, 2.12, .90, .86), (-6.85, 2.12, .88, .84))], 'steel', cap0=False, cap1='dark', crease=28); [s.rings([[(q * .36 + w * math.cos(TAU * k / 7), 2.18 + w * 1.25 * math.sin(TAU * k / 7), z) for k in range(7)] for w, z in ((.20, -6.80), (.24, -6.93), (.17, -6.94))], 'red', cap0=False, cap1='void', crease=30) for q in (-1, 1)]
    for q in (-1, 1):
        s.tube(bend([(q * .85, 1.75, -5.7), (q * 1.55, 1.55, -6.2), (q * 1.85, 2.15, -6.75), (q * 1.55, 2.95, -7.0)], 5), [.26, .25, .22, .17, .10, .02], 'brass', n=6); s.tube(bend([(q * .80, 1.55, -5.2), (q * 1.3, 1.35, -5.6), (q * 1.45, 1.75, -6.0)], 3), [.18, .16, .11, .02], 'brass', n=5)
        s.rings([[(q * 1.30 + w * math.cos(TAU * k / 9), 3.22 + w * math.sin(TAU * k / 9), z) for k in range(9)] for w, z in ((.42, -4.9), (.42, -5.35), (.32, -5.42))], 'dark', cap0=False, cap1='glow', crease=30); s.box((q * 1.25, 3.66, -5.2), (.95, .16, .70), 'dark', rot=(-12, q * 10, q * 24)); s.rings([[(q * 1.35 + a * w, y, -4.35 + b * .16) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((3.7, .40), (4.35, .44), (5.0, .03))], 'red', cap0=False, crease=20)
    s.rings([[(x, y, z) for x, y in ((-1.15, .20), (1.15, .20), (1.5, .85), (-1.5, .85))] for z in (-4.6, -5.9)], 'dark', crease=20); [s.tube([(x, .75, -5.6), (x * 1.15, .10, -6.6)], .11, 'steel', n=4) for x in (-1.0, -.6, -.2, .2, .6, 1.0)]
    for k in range(11):                         # bristles
        z = -4.4 + .74 * k; h = 1.15 - .05 * k; s.rings([[(a * .07, 4.05 + y, z + dz + b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, dz in ((0, .30, 0), (h * .55, .22, .22), (h, .02, .62))], 'red' if k % 2 else 'steel', cap0=False, crease=20)
    s.rings([s.ring((0, y, -2.5 + dz), w, w, 10) for w, y, dz in ((.42, 4.0, 0), (.38, 5.4, 0), (.62, 6.1, 0), (.74, 6.35, 0), (.58, 6.45, 0))], 'dark', cap0=False, cap1='void', crease=30); [s.rings([s.ring((q * .85, y, 1.9), w, w, 8) for w, y in ((.30, 3.7), (.30, 4.5), (.14, 4.7), (.10, 5.0))], 'brass', cap0=False, crease=30) for q in (-1, 1)]
    #  the cab, and where the crew stand
    s.rings([[(a * 1.55, y, b) for a, b in ((-1, 3.2), (1, 3.2), (1, 5.9), (-1, 5.9))] for y in (1.3, 3.5)], 'tplate', cap0=False, cap1=False, crease=20); [s.box((a * 1.48, 4.1, b), (.18, 1.3, .18), 'dark') for a in (-1, 1) for b in (3.3, 5.8)]; s.rings([[(x, y, z) for x, y in ((-1.95, 4.65), (-1.3, 5.05), (0, 5.2), (1.3, 5.05), (1.95, 4.65), (1.95, 4.52), (0, 5.0), (-1.95, 4.52))] for z in (2.7, 6.5)], 'red', crease=20); s.box((0, 3.0, 3.25), (2.6, 1.6, .2), 'dark'); s.box((0, 2.5, 3.38), (.9, .6, .06), 'glow'); [gauge(s, (x, 3.3, 3.36), .18) for x in (-.6, 0, .6)]; [s.box((q * 1.58, 2.4, 4.5), (.06, .95, 1.7), 'red') for q in (-1, 1)]; [cog(s, (q * 1.62, 2.4, 4.5), .40, .05, 8, rot=(0, q * 90, 0)) for q in (-1, 1)]
    s.box((0, 1.05, 6.55), (.4, .34, .6), 'dark'); [s.tube([(q * 1.5, 3.3, -3.5), (q * 1.62, 3.3, 3.2)], .05, 'brass', n=4) for q in (-1, 1)]; [s.rings([[(q * .8 + w * math.cos(TAU * k / 8), 1.45 + w * math.sin(TAU * k / 8), z) for k in range(8)] for w, z in ((.20, -6.0), (.20, -6.2))], 'dark', cap0=False, cap1='lamp', crease=30) for q in ()]


@prop(F, 64, n=3, ground=None)
def Car(s, i):
    """What it pulls, 10 m each (z -5 to 5, y 0 the rails): 0 an armoured car, a turret on it, its gun laid over the yard (+x); 1 a howitzer as long as the car, lashed down, shells beside it; 2 a coal tender and a crane. @Plate; Glow, Lamp, Cloth."""
    mats(s); s.box((0, .95, 0), (2.3, .36, 9.6), 'dark'); [tyre(s, (q * 1.10, .55, z), .55, .20, 6) for q in (-1, 1) for z in (-3.8, -2.5, 2.5, 3.8)]; [s.box((0, .95, q * 5.0), (.34, .30, .7), 'dark') for q in (-1, 1)]; [s.box((0, .62, z), (1.9, .30, 2.2), 'steel') for z in (-3.15, 3.15)]
    if i == 0:
        s.rings([[(x, y, z) for x, y in ((-1.35, 1.15), (1.35, 1.15), (1.62, 2.1), (1.40, 3.8), (.95, 4.25), (-.95, 4.25), (-1.40, 3.8), (-1.62, 2.1))] for z in (-4.75, 4.75)], 'tplate', crease=20); [s.rings([[(x * 1.04, 1.1 + (y - 1.1) * 1.03, z + e) for x, y in ((-1.35, 1.15), (1.35, 1.15), (1.62, 2.1), (1.40, 3.8), (.95, 4.25), (-.95, 4.25), (-1.40, 3.8), (-1.62, 2.1))] for e in (-.11, .11)], 'dark', crease=20) for z in (-4.6, -1.55, 1.55, 4.6)]
        for q in (-1, 1):
            s.box((q * 1.60, 1.95, 0), (.08, .42, 9.3), 'red'); [(s.box((q * 1.50, 3.05, z), (.10, .62, 1.3), 'dark', rot=(0, 0, q * 7)), s.box((q * 1.56, 3.05, z), (.08, .20, .95), 'glow', rot=(0, 0, q * 7))) for z in (-3.05, 0, 3.05)]; [s.box((q * 1.75, 3.52, z), (.55, .08, 1.35), 'steel', rot=(0, 0, q * -32)) for z in (-3.05, 0, 3.05)]
        s.rings([s.ring((0, y, 0), w, w, 11) for w, y in ((1.35, 4.2), (1.40, 4.35), (1.15, 5.05), (.75, 5.35))], 'steel', crease=30); s.tube([(.7, 4.8, 0), (2.5, 5.25, .1), (4.6, 5.8, .2)], [.30, .24, .20], 'gun', n=8); s.rings([[tuple(vec(4.6, 5.8, .2) + vec(.23, .06, .01) * d + vec(-.24 * .26 * math.sin(a) * w, w * .26 * math.sin(a), w * .26 * math.cos(a))) for a in np.arange(8) * TAU / 8] for d, w in ((-1.0, 1.2), (.6, 1.2), (.6, .7))], 'dark', cap1='void', crease=30); s.blob((-.5, 5.45, .4), .15, 'lamp', n=6, k=4); [s.tube([(x, 4.25, z), (x, 4.6, z)], .05, 'dark', n=4) for x in (-.8, .8) for z in (-4.2, -2.4, 2.4, 4.2)]
    elif i == 1:
        s.box((0, 1.22, 0), (2.9, .20, 9.6), 'plank'); [s.box((q * 1.4, 1.5, 0), (.12, .5, 9.6), 'steel') for q in (-1, 1)]; [s.rings([[(q * .95 - .14, y, z0), (q * .95 + .14, y, z0), (q * .95 + .14, y, z1), (q * .95 - .14, y, z1)] for y, z0, z1 in ((1.3, -1.8, 2.4), (2.6, -.9, 1.4), (3.2, -.2, .7))], 'dark', cap0=False, crease=20) for q in (-1, 1)]
        B = lambda t: vec(0, 3.0 - t * .10, .2 + t); s.rings([[tuple(vec(0, 3.05 + z * -.16, z) + vec(w * math.cos(a), w * math.sin(a), 0)) for a in np.arange(12) * TAU / 12] for w, z in ((.55, 3.6), (.90, 3.4), (.92, 1.2), (.66, .9), (.60, -2.0), (.44, -2.2), (.40, -5.6), (.56, -5.7), (.56, -6.2), (.34, -6.2))], 'gun', cap1='void', crease=30); [s.rings([[tuple(vec(0, 3.05 + z * -.16, z) + vec(w * math.cos(a), w * math.sin(a), 0)) for a in np.arange(12) * TAU / 12] for z in (z0, z0 + .24)], 'brass', crease=30) for z0, w in ((2.9, .96), (1.4, .96), (-1.8, .66))]
        [s.tube([(q * 1.4, 1.6, z), (q * .9, 2.8, z - .3), (0, 3.95 - .16 * z, z - .3), (-q * .01, 3.95 - .16 * z, z - .3)], .04, 'rail', n=3) for q in (-1, 1) for z in (3.0, -1.2)]; [s.rings([s.ring((x, y, z), w, w, 7) for w, y in ((.24, 1.32), (.24, 2.2), (.18, 2.5), (.02, 3.1))], 'brass', crease=40) for x, z in ((-.9, 4.2), (-.35, 4.35), (.25, 4.3), (.85, 4.2))]; wheelv(s, (1.18, 2.6, .8), .34, 'red', (0, 90, 0))
        None
    else:
        s.rings([[(a * w, y, z) for a, z in ((-1, -4.7), (1, -4.7), (1, .6), (-1, .6))] for y, w in ((1.15, 1.25), (2.9, 1.55), (2.9, 1.42), (2.0, 1.36))], 'tplate', cap0=False, cap1=False, crease=20); s.rings([[(q * 1.38 * math.cos(a), y, -2.05 + q * 2.6 * math.sin(a)) for a in np.arange(9) * TAU / 9] for q, y in ((1, 2.6), (.7, 3.2), (.2, 3.5))], 'void', cap0=False, crease=10); s.box((0, 1.22, 2.8), (2.8, .2, 4.0), 'plank'); s.rings([s.ring((0, y, 2.6), w, w, 10) for w, y in ((1.1, 1.3), (1.1, 1.6), (.5, 1.7), (.5, 2.6))], 'dark', crease=30); s.box((0, 3.1, 3.0), (1.7, 1.3, 1.9), 'red'); s.box((.87, 3.3, 3.2), (.05, .6, .9), 'glow')
        s.tube([(0, 2.9, 2.0), (2.2, 6.2, .6)], [.24, .14], 'steel', n=5); s.tube([(0, 3.8, 3.7), (.2, 5.4, 3.4), (2.2, 6.2, .6)], .04, 'dark', n=3); s.tube([(2.2, 6.2, .6), (2.2, 4.6, .6)], .03, 'dark', n=3); s.tube(bend([(2.2, 4.6, .6), (2.2, 4.25, .6), (2.45, 4.1, .6), (2.5, 4.4, .6)], 3), .06, 'brass', n=4); s.box((0, 1.95, .55), (2.7, .5, .06), 'red')


# ------------------------------------------------------------------ the Heron
@prop(F, 64, ground=None)
def Heartrock(s):
    """What it's all for: 24 m of the mesa's own rock along the end wall (8 deep, 8 high, its face at z 4), split open round a stone as big as a carriage that shines like the sky after rain, veins running from it every way. @Rock; Heart."""
    mats(s); r = np.random.default_rng(77); X = np.linspace(-12, 12, 13); Y = (0, 1.4, 3.2, 5.4, 7.4); hole = lambda i, j: 4 <= i < 8 and j < 3; at = {}
    for i, x in enumerate(X):
        for j, y in enumerate(Y):
            edge = i in (0, 12); z = 3.4 + (.9, .75, .5, .55, .1)[j] + (0 if edge else r.uniform(-.35, .45)); rim = 4 <= i <= 8 and j <= 3; at[i, j] = (x + (0 if edge or rim else r.uniform(-.5, .5)), y + (0 if j in (0,) or rim else r.uniform(-.3, .3)) + (r.uniform(-.2, .8) if j == 4 and not edge else 0), z + (.25 if rim else 0))
    for i in range(12):
        for j in range(4):
            if not hole(i, j):
                a, b, c, d = at[i, j], at[i + 1, j], at[i + 1, j + 1], at[i, j + 1]; s.mesh(np.array([a, b, c, d]), [(0, 1, 2), (0, 2, 3)] if (i + j) % 2 else [(0, 1, 3), (1, 2, 3)], 'trock', orient=False)
    top = [at[i, 4] for i in range(13)]; [s.mesh(np.array([top[i], top[i + 1], (X[i + 1], 8.4 + .8 * math.sin(i * 2.1), 0), (X[i], 8.4 + .8 * math.sin((i - 1) * 2.1), 0), (X[i + 1], 7.6, -4), (X[i], 7.6, -4)]), [(0, 1, 2), (0, 2, 3), (3, 2, 4), (3, 4, 5)], 'trock', orient=False) for i in range(12)]; [s.mesh(np.array([(q * 12, 0, -4), (q * 12, 0, 4.3), (q * 12, 7.4, 3.5), (q * 12, 8.4, 0), (q * 12, 7.6, -4)]), [(0, 4, 3, 2, 1) if q > 0 else (0, 1, 2, 3, 4)], 'trock', orient=False) for q in (-1, 1)]
    R0 = [at[4, 0], at[4, 1], at[4, 2], at[4, 3], at[5, 3], at[6, 3], at[7, 3], at[8, 3], at[8, 2], at[8, 1], at[8, 0]]; lining(s, [R0, [(x * .82, y * .92, .8) for x, y, z in R0], [(x * .45, .4 + y * .7, -1.4) for x, y, z in R0]], 'trock', lambda p: (0, 2.4, p[2]), crease=12); s.mesh(np.array([(x * .45, .4 + y * .7, -1.4) for x, y, z in R0]), [tuple(range(11))[::-1]], 'trock', orient=False); quad(s, (-4, .02, 4.4), (4, .02, 4.4), (2, .1, -1.4), (-2, .1, -1.4), 'trock')
    s.rings([[(q * 1.75 * math.cos(TAU * k / 7 + .2), y, .9 + q * 1.3 * math.sin(TAU * k / 7 + .2)) for k in range(7)] for q, y in ((.30, .1), (1.0, 1.7), (.94, 3.0), (.10, 4.9))], 'heart', crease=12); [s.rings([[(x + q * w * math.cos(TAU * k / 5) + dx * t, y0 + L * t, z + q * w * math.sin(TAU * k / 5) + .25 * t) for k in range(5)] for q, t in ((.8, 0), (1, .6), (.06, 1))], 'heart', crease=12) for x, y0, z, w, L, dx in ((-2.3, .1, 1.6, .42, 2.4, -.5), (2.2, .1, 1.4, .46, 2.8, .5), (-1.5, .1, 2.7, .30, 1.5, -.3), (1.5, .1, 2.9, .26, 1.2, .4), (3.0, .1, 2.6, .22, 1.0, .3))]
    for x0, y0, D in ((-4.2, 3.6, ((-1.6, .9), (-2.8, 1.0), (-4.0, 2.4))), (4.2, 3.4, ((1.5, 1.1), (3.0, 1.4), (3.9, 2.9), (6.2, 2.7))), (-4.2, 1.6, ((-1.8, -.3), (-3.4, .5), (-5.4, .2), (-6.6, 1.3))), (4.2, 1.3, ((1.7, .4), (3.2, -.2), (5.6, .5))), (-1.4, 5.7, ((-.6, .8), (-1.5, 1.5))), (1.6, 5.7, ((.7, .7), (.6, 1.7)))):       # its veins
        P = [(x0, y0)] + [(x0 + a, y0 + b) for a, b in D]
        for (ax, ay), (bx, by) in zip(P[:-1], P[1:]):
            zz = lambda x, y: float(np.interp(y, Y, [np.interp(x, X, [at[i, j][2] for i in range(13)]) for j in range(5)])) + .42; n = np.array([-(by - ay), bx - ax]) / math.hypot(bx - ax, by - ay) * .11; s.mesh(np.array([(ax - n[0], ay - n[1], zz(ax, ay)), (bx - n[0] * .6, by - n[1] * .6, zz(bx, by)), (bx + n[0] * .6, by + n[1] * .6, zz(bx, by)), (ax + n[0], ay + n[1], zz(ax, ay))]), [(0, 1, 2, 3)], 'heart', orient=False)


@prop(F, 128, ground=None)
def Heron(s):
    """The drill, which nobody calls the drill: 44 m of iron bird, standing over the rock with its beak in it. Four legs from the corners of a floor 24 by 8 (y 0 is the rock's top), a body like a boiler with a house on its back, a neck of pipes, a head with lamps for eyes and stacks for a crest, and the beak a bit as thick as a tree, turning. Its front is +z; the bit goes down at z 1.6. @Plate; Glow, Lamp, Heart, Cloth."""
    mats(s); L = ((-10.6, -2.6), (10.6, -2.6), (10.6, 2.2), (-10.6, 2.2))
    for x, z in L:                              # legs: long, knees back
        q = 1 if x > 0 else -1; s.tube([(x, -.6, z), (x * .92, 6.4, z - .8), (x * .36, 14.8, z * .55 - .4)], [.62, .52, .80], 'steel', n=8); s.blob((x * .92, 6.4, z - .8), (.95, 1.05, .95), 'dark', n=9, k=5); s.rings([s.ring((x, y, z), w, w, 9) for w, y in ((1.5, -.4), (1.5, .2), (.8, .55), (.8, 1.1))], 'dark', crease=30); [s.tube([(x + dx * .7, .3, z + dz * .7), (x + dx * 2.1, -.1, z + dz * 2.1)], [.34, .16], 'brass', n=5) for dx, dz in ((0, 1), (.8, .6), (-.8, .6), (0, -.9))]
        s.tube([(x * .97, 3.4, z - .5), (x * .80, 8.8, z - 1.0)], .16, 'brass', n=5); s.tube([(x * .92, 6.4, z - .8), (x * .30, 9.6, z * .6)], .20, 'dark', n=5)
    [s.tube([(-9.7, 6.4, z), (9.7, 6.4, z)], .18, 'dark', n=5) for z in (-3.4, 1.4)]; [s.tube([(q * 9.7, 6.4, -3.4), (q * 9.7, 6.4, 1.4)], .18, 'dark', n=5) for q in (-1, 1)]; [s.tube([(q * 9.6, 6.6, 1.4), (-q * 3.6, 14.2, 1.0)], .14, 'dark', n=4) for q in (-1, 1)]
    #  the body, across the legs
    s.rings([[(x, 17.2 + h * math.sin(a), -.6 + w * math.cos(a)) for a in np.arange(14) * TAU / 14] for x, w, h in ((-7.2, 1.2, 1.3), (-6.4, 2.3, 2.5), (-4.4, 3.0, 3.3), (0, 3.2, 3.6), (4.4, 3.0, 3.3), (6.4, 2.3, 2.5), (7.2, 1.2, 1.3))], 'tplate', crease=28)
    [s.rings([[(x + e, 17.2 + h * math.sin(a), -.6 + w * math.cos(a)) for a in np.arange(14) * TAU / 14] for e in (-.22, .22)], m, crease=28) for x, w, h, m in ((-5.2, 2.95, 3.25, 'red'), (-2.6, 3.22, 3.58, 'dark'), (0, 3.36, 3.76, 'red'), (2.6, 3.22, 3.58, 'dark'), (5.2, 2.95, 3.25, 'red'))]
    for q in (-1, 1):                           # wings: folded plates, like shutters
        for k in range(6):
            s.rings([[(q * (3.2 + .55 * k) + a * .95, y + b, 1.6 + .30 * k * 0 + e) for a, b in ((-1, 1.8 - .20 * k), (1, 1.5 - .20 * k), (.7, -2.2 - .15 * k), (0, -2.9 - .15 * k), (-.7, -2.1 - .15 * k))][::q] for y, e in ((17.4, 1.2 - .16 * k), (17.4, 1.36 - .16 * k))], 'steel' if k % 2 else 'red', crease=20)
        s.box((q * 6.9, 14.2, -.6), (4.0, .30, 5.6), 'dark'); [s.tube([(q * 6.9 + a * 1.9, 14.3, -.6 + b * 2.7), (q * 6.9 + a * 1.9, 15.4, -.6 + b * 2.7)], .05, 'steel', n=3) for a in (-1, 0, 1) for b in (-1, 1)]; [s.tube([(q * 6.9 - 1.9, 15.4, -.6 + b * 2.7), (q * 6.9 + 1.9, 15.4, -.6 + b * 2.7)], .04, 'steel', n=3) for b in (-1, 1)]
        with s.at((q * 7.9, 17.2, -.6), (0, 90, 0)):        # flywheels at its flanks
            s.ringtube((0, 0, 0), 2.6, .26, 'dark', n=16, k=5); [s.tube([(.3 * math.cos(a), .3 * math.sin(a), 0), (2.5 * math.cos(a), 2.5 * math.sin(a), 0)], .13, 'red', n=4) for a in np.arange(6) * TAU / 6]; s.rings([[(.55 * math.cos(a), .55 * math.sin(a), z) for a in np.arange(9) * TAU / 9] for z in (-.4, .4)], 'brass', crease=30)
    s.rings([[(x, y, z) for y, z in ((19.6, -4.6), (19.6, -2.0), (22.0, -2.0), (22.9, -3.3), (22.0, -4.6))] for x in (-2.6, 2.6)], 'red', crease=20); [s.box((x, 20.9, -1.98), (1.0, .9, .08), 'glow') for x in (-1.6, 0, 1.6)]; [s.box((x, 20.9, -1.94), (.07, .95, .06), 'dark') for x in (-1.6, 0, 1.6)]        # the house on its back
    #  tail: a fan of blades and the flag
    [s.rings([[(x + a * w, y, z + b * .08) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, x, z in ((19.4, .5, .9 * k, -3.6), (22.4, .7, 1.7 * k, -5.0), (25.0 - .5 * abs(k), .06, 2.5 * k, -6.2))], 'steel' if k % 2 else 'red', cap0=False, crease=20) for k in (-2, -1, 0, 1, 2)]
    #  the neck: an S of ribs and pipes, forward and up, then over
    N = bend([(0, 19.8, 1.4), (0, 24.6, 3.6), (0, 30.0, 1.4), (0, 35.6, -1.6), (0, 39.6, -.2), (0, 40.2, 1.6)], 12); s.tube(N, [2.0, 1.75, 1.5, 1.35, 1.25, 1.15, 1.10, 1.05, 1.05, 1.10, 1.2, 1.3, 1.4][:len(N)], 'gun', n=10, cap0=False)
    for k in range(1, len(N) - 1):
        d = N[k + 1] - N[k - 1]; d /= np.linalg.norm(d); u = np.cross(d, (1, 0, 0)); u /= np.linalg.norm(u); w = np.interp(k, range(13), [2.0, 1.75, 1.5, 1.35, 1.25, 1.15, 1.10, 1.05, 1.05, 1.10, 1.2, 1.3, 1.4]) + .16; s.rings([[tuple(N[k] + d * e + vec(1, 0, 0) * w * math.cos(a) + u * w * math.sin(a)) for a in np.arange(10) * TAU / 10] for e in (-.24, .24)], 'dark' if k % 2 else 'brass', crease=30)
    [s.tube([(q * 1.9, 19.4, .4)] + [tuple(p + vec(q * (1.75 if i_ < 3 else 1.45), 0, -.6)) for i_, p in enumerate(N[2:11:2])], .20, 'cu', n=6) for q in (-1, 1)]
    #  the head: long, flat, its brow a visor; two lamps; a crest of stacks
    s.rings([[(w * math.cos(a), y + h * math.sin(a), z) for a in np.arange(12) * TAU / 12] for z, y, w, h in ((-1.4, 40.6, 1.3, 1.3), (-.4, 40.7, 1.9, 1.75), (1.4, 40.4, 2.1, 1.85), (3.0, 39.6, 1.6, 1.45), (4.2, 38.7, 1.15, 1.1))], 'steel', crease=28); s.rings([[(x, y, z) for x, y, z in ((-2.35, yy + .1, -.2), (2.35, yy + .1, -.2), (1.7, yy - .7, 3.4), (-1.7, yy - .7, 3.4))] for yy in (41.6, 41.95)], 'red', crease=20)
    for q in (-1, 1):
        s.rings([[(q * x, 40.7 + .72 * w * math.sin(a), 1.7 + .72 * w * math.cos(a)) for a in np.arange(10) * TAU / 10] for x, w in ((1.7, 1.1), (2.35, 1.1), (2.42, .88))], 'dark', cap0=False, cap1='glow', crease=30); s.tube(bend([(q * .9, 41.6, -.6), (q * 1.3, 43.0, -2.6), (q * 1.6, 44.6, -4.4)], 4), [.55, .52, .48, .44, .52], 'dark', n=8, cap1='void'); None
    s.tube(bend([(0, 42.0, -.4), (0, 44.0, -2.8), (0, 46.6, -4.6)], 4), [.30, .24, .18, .10, .02], 'red', n=6); s.blob((0, 42.4, .6), .42, 'lamp', n=8, k=5); s.tube([(0, 41.8, .6), (0, 42.2, .6)], .16, 'dark', n=5)
    #  the beak: a chuck, then the bit, all the way down
    tip = vec(0, -1.6, 1.6); top = vec(0, 38.0, 4.2) * 1.0; D = tip - top; LN = np.linalg.norm(D); D /= LN; U = np.array([1, 0, 0]); W = np.cross(D, U); ring = lambda t, w, n=9, a0=0: [tuple(top + D * t + (U * math.cos(TAU * k / n + a0) + W * math.sin(TAU * k / n + a0)) * w) for k in range(n)]
    s.rings([ring(t, w) for t, w in ((-1.0, .9), (.6, 1.35), (2.6, 1.35), (3.2, 1.1), (4.2, 1.1), (4.6, .72))], 'brass', crease=30); s.rings([ring(t, w) for t, w in ((4.4, .72), (LN - 9.5, .72))], 'gun', cap0=False, cap1=False, crease=30); [s.rings([ring(t, .92) for t in (t0, t0 + .7)], 'dark', crease=30) for t0 in (9, 14, 19, 24)]
    n = 26; T0 = LN - 9.5                         # the flutes: a screw of blades, narrowing to the point
    s.rings([ring(T0 + 9.5 * t, lerp(.72, .10, t)) for t in (0, .5, 1)], 'dark', cap0=False, crease=30)
    for h in (0, math.pi):
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n; a0, a1 = h + TAU * 3.1 * t0, h + TAU * 3.1 * t1; f = lambda t, a, w: top + D * (T0 + 9.5 * t) + (U * math.cos(a) + W * math.sin(a)) * w; r0, r1 = lerp(1.95, .30, t0), lerp(1.95, .30, t1); V = [f(t0, a0, .3), f(t0, a0, r0), f(t1, a1, r1), f(t1, a1, .3)]; low = [v + D * .28 for v in V]; s.mesh(np.array(V), [(0, 1, 2, 3)], 'steel', orient=False); s.mesh(np.array(low), [(3, 2, 1, 0)], 'brass', orient=False); s.mesh(np.array([V[1], low[1], low[2], V[2]]), [(0, 1, 2, 3)], 'steel', orient=False)
    s.rings([ring(T0 - .9, w, 12) for w in (1.0,)] + [ring(T0 + .2, 2.3, 12), ring(T0 + .5, 2.3, 12), ring(T0 + .5, 1.6, 12)], 'red', crease=30)


@prop(F, 64, ground=None)
def Gantry(s):
    """The signals over the way in, a girder 40 m long (stretched to fit) with its feet on both walls: y 0 is its underside; the board on it (18 by 1.7) faces +z at z .9, y 1.3; five signals hang under it to -1.6. Glow, Lamp, Heart."""
    mats(s); n = 10
    for z in (-.7, .7):
        [s.box((0, y, z), (41, .30, .26), 'dark') for y in (.15, 2.5)]
        for k in range(n):
            x0, x1 = -20 + 4 * k, -16 + 4 * k; s.tube([(x0, .2, z), (x1, 2.5, z)] if k % 2 else [(x0, 2.5, z), (x1, .2, z)], .10, 'steel', n=4); s.box((x1, 1.3, z), (.16, 2.4, .16), 'dark')
    [s.box((x, y, 0), (.14, .14, 1.4), 'dark') for x in np.arange(-18, 19, 4) for y in (.1, 2.55)]; s.box((0, 2.72, 0), (40, .10, 1.7), 'plank'); [s.tube([(x, 2.7, .75), (x, 3.7, .75)], .05, 'steel', n=3) for x in np.arange(-20, 21, 5)]; s.tube([(-20, 3.7, .75), (20, 3.7, .75)], .05, 'steel', n=3)
    s.box((0, 1.3, .86), (18.6, 2.0, .10), 'hazard'); s.box((0, 1.3, .90), (18.1, 1.7, .10), 'void'); cog(s, (-10.6, 1.3, .84), 1.25, .16, 10); cog(s, (10.6, 1.3, .84), 1.25, .16, 10)
    for k, x in enumerate((-16, -8, 0, 8, 16)):
        s.tube([(x, .1, 0), (x, -.3, 0)], .10, 'dark', n=4); s.box((x, -.95, 0), (.78, 1.4, .5), 'dark')
        for y, m in ((-.55, 'lamp' if k % 2 == 0 else 'void'), (-1.25, 'heart' if k % 2 else 'void')):
            s.rings([[(x + w * math.cos(a), y + w * math.sin(a), z) for a in np.arange(8) * TAU / 8] for w, z in ((.26, .24), (.26, .34), (.14, .40))], m, cap0=False, crease=40); s.rings([[(x + w * math.cos(a), y + .02 + w * math.sin(a), z) for a in np.linspace(0, math.pi, 6)] + [(x + .30 * math.cos(a), y + .02 + .30 * math.sin(a), z) for a in np.linspace(math.pi, 0, 6)] for w, z in ((.34, .24), (.34, .66))], 'dark', crease=30)
        if k in (0, 2, 4):
            flood(s, (x, 3.3, .8), (28, 0, 0), .40)
