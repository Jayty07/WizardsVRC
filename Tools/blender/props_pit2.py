"""Copperbottom Mine, the rest of it (family Pit): the railway, what holds the roof up in the big caves, the machines and geodes out on the floor, the mole over the mouth, the headframe and the smelter.
See props_pit.py."""
import math

import numpy as np

from land import noise
from props import prop
from props_bigdig import lining
from props_pit import F, TAU, barrel, crystals, ladder, lantern, log, mats, pick, rock, wedge
from props_town import beam, quad
from psxkit.sculpt import bend, lerp, vec


# ------------------------------------------------------------------ the railway: no higher than a finger, so anybody can walk over it
def rails(s, P, gauge=.62, ends=True):
    """Two rails along a path of (x, z), sleepers under them, stones between."""
    P = [np.array(p, float) for p in P]; L = []
    for k, p in enumerate(P):
        d = P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]; d /= np.linalg.norm(d); L.append((p, np.array([d[1], -d[0]])))
    for q in (-1, 1):
        None
        for (p0, n0), (p1, n1) in zip(L[:-1], L[1:]):
            A = lambda p, n, w, y: (p[0] + n[0] * (q * gauge + w), y, p[1] + n[1] * (q * gauge + w))
            for (w0, y0), (w1, y1) in (((-.085, .006), (-.05, .064)), ((-.05, .064), (.05, .064)), ((.05, .064), (.085, .006))):
                V = np.array([A(p0, n0, w0, y0), A(p1, n1, w0, y0), A(p1, n1, w1, y1), A(p0, n0, w1, y1)]); nr = np.cross(V[2] - V[0], V[3] - V[1]); s.mesh(V, [(0, 1, 2, 3) if nr[1] > 0 else (3, 2, 1, 0)], 'rail' if y0 == y1 else 'rust', orient=False)


def ties(s, spots, seed=0):
    """Sleepers: (x, z, which way)."""
    r = np.random.default_rng(800 + seed)
    for k, (x, z, a) in enumerate(spots):
        with s.at((x, 0, z), (0, a + r.uniform(-4, 4), 0)):
            w, d = 1.05 + r.uniform(-.08, .08), .15; s.mesh(np.array([(-w, .036, -d), (-w, .036, d), (w, .036, d), (w, .036, -d), (-w - .02, 0, -d - .02), (-w - .02, 0, d + .02), (w + .02, 0, d + .02), (w + .02, 0, -d - .02)]), [(0, 1, 2, 3), (1, 5, 6, 2), (3, 7, 4, 0), (2, 6, 7, 3), (0, 4, 5, 1)], ('old', 'beam')[k % 2], orient=False)


@prop(F, 48, n=5, ground=None)
def Track(s, i):
    """A cell's length of narrow gauge, nothing over 7 cm: 0 straight along z, 1 a bend from -z to +x, 2 a branch (along z, and off to +x), 3 a crossing, 4 the end of it, from -z, torn up. 8 m."""
    mats(s); arc = [(4 - 4 * math.cos(a), -4 + 4 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)]; way = lambda pts: [(p, 0) for p in pts]
    if i in (0, 2, 3):
        rails(s, [(0, -4), (0, 4)]); ties(s, [(0, z, 0) for z in np.linspace(-3.5, 3.5, 7)], i)
    if i in (1, 2):
        rails(s, arc); ties(s, [(4 - 4 * math.cos(a), -4 + 4 * math.sin(a), math.degrees(a)) for a in np.linspace(.12, math.pi / 2 - .12, 5)][0 if i == 1 else 2:], 10 + i)
    if i == 3:
        rails(s, [(-4, 0), (4, 0)]); ties(s, [(x, 0, 90) for x in (-3.5, -2.3, 2.3, 3.5)], 5)
    if i == 4:
        rails(s, [(0, -4), (0, -.5), (.25, 1.0)]); ties(s, [(0, z, 0) for z in (-3.5, -2.3, -1.1, .1)] + [(.6, 1.5, 38), (-.8, 2.0, -60)], 7)
    r = np.random.default_rng(820 + i); [s.mesh(np.array([(x + w * math.cos(a), .012 + .03 * (k % 2 == 0), z + w * math.sin(a)) for k, a in enumerate(np.arange(5) * TAU / 5)]), [tuple(range(5))[::-1]], 'grit', orient=False) for x, z, w in [(r.uniform(-.9, .9), r.uniform(-3.8, 3.8 if i != 4 else 1), r.uniform(.07, .16)) for _ in range(9 if i != 1 else 0)]]


def wheels(s, x, z, r=.30, w=.10, y=None):
    for a in (-1, 1):
        for b in (-1, 1):
            with s.at((a * x, r + .06 if y is None else y, b * z), (0, 90, 0)):
                s.rings([[(q * math.cos(TAU * k / 9), q * math.sin(TAU * k / 9), zz) for k in range(9)] for q, zz in ((r * .78, -w), (r, -w * .8), (r, w * .3), (r * 1.18, w * .5), (r * 1.18, w))], 'iron', crease=30); s.blob((0, 0, a * w * 1.1), (.09, .09, .06), 'brass', n=6, k=3)


@prop(F, 48, n=3)
def Cart(s, i):
    """An ore cart on its rails, 2.3 long: 0 heaped with ore; 1 tipped over, its load all over the floor; 2 the men's: two benches and a lamp. Ore, Glow."""
    mats(s); r = np.random.default_rng(830 + i); body = lambda y0=.62, y1=1.55: s.rings([[(a * w, y, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((y0, .52, .86), (y0 + .25, .66, 1.02), (y1, .78, 1.16), (y1, .70, 1.08), (y0 + .30, .58, .94))], 'plank', cap1='old', crease=20)
    def frame():
        s.box((0, .52, 0), (1.05, .20, 2.1), 'iron'); wheels(s, .62, .62); [s.box((0, .52, q * 1.12), (.34, .22, .22), 'rust') for q in (-1, 1)]
    if i == 0:
        frame(); body(); [s.box((q * .73, 1.08, z), (.07, .98, .13), 'iron', rot=(0, 0, q * -9)) for q in (-1, 1) for z in (-.6, .6)]; [s.box(c, d, 'iron') for c, d in (((0, 1.55, 1.12), (1.62, .10, .12)), ((0, 1.55, -1.12), (1.62, .10, .12)), ((.74, 1.55, 0), (.12, .10, 2.2)), ((-.74, 1.55, 0), (.12, .10, 2.2)))]
        s.rings([[(w * .70 * math.cos(TAU * k / 8), y + r.uniform(-.05, .05), w * 1.08 * math.sin(TAU * k / 8)) for k in range(8)] for w, y in ((1.0, 1.42), (.72, 1.75), (.25, 2.0))], 'grit', cap0=False, crease=12); [crystals(s, [((x, y, z), (x * .8, 1, z * .6), L, .15)], 'ore') for x, y, z, L in [(r.uniform(-.45, .45), 1.6, r.uniform(-.8, .8), r.uniform(.35, .65)) for _ in range(7)]]
    elif i == 1:
        with s.at((-.5, .82, 0), (0, 25, -84)):
            s.box((0, -.30, 0), (1.05, .20, 2.1), 'iron'); wheels(s, .62, .62, y=-.45); s.rings([[(a * w, y, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((-.2, .52, .86), (.05, .66, 1.02), (.73, .78, 1.16), (.73, .70, 1.08), (.10, .58, .94))], 'plank', cap1='old', crease=20)
        for k in range(12):
            x, z, w = r.uniform(.3, 2.3), r.uniform(-1.2, 1.4), r.uniform(.22, .48); (s.box((x, w * .34, z), (w, w * .7, w * .85), 'grit', rot=(r.uniform(-20, 20), r.uniform(0, 90), 12)) if k % 2 else crystals(s, [((x, .06, z), (r.uniform(-.6, .6), 1, r.uniform(-.6, .6)), w * 1.5, w * .33)], 'ore'))
    else:
        frame(); s.box((0, .78, 0), (1.25, .10, 2.2), 'plank'); [s.box((0, 1.08, z), (1.2, .10, .42), 'plank') for z in (-.55, .55)]; [s.box((0, .92, z), (1.0, .26, .10), 'old') for z in (-.55, .55)]; [s.tube([(q * .6, .8, -1.05), (q * .6, 1.5, -1.05), (q * .6, 1.5, 1.05), (q * .6, .8, 1.05)], .04, 'iron', n=4) for q in (-1, 1)]; s.tube([(0, .8, 1.05), (0, 1.9, 1.05)], .045, 'iron', n=4); s.tube([(0, 1.88, 1.05), (0, 1.88, 1.35)], .035, 'iron', n=4); lantern(s, (0, 1.18, 1.35), .16); s.blob((-.25, 1.24, -.55), (.24, .16, .26), 'brass', n=8, k=4); s.box((.3, 1.2, .5), (.34, .24, .3), 'old')


@prop(F, 64)
def Loco(s):
    """Old Smoky, who pulls the carts: 3.6 long, a fat boiler, a stack like a bell, one big lamp for an eye. Glow."""
    mats(s); s.box((0, .56, -.1), (1.15, .24, 3.2), 'iron'); wheels(s, .66, .95, .42, .12); wheels(s, .66, .0, .42, .12); [s.tube([(q * .84, .48, -.95), (q * .84, .48, .95)], .06, 'brass', n=5) for q in (-1, 1)]
    with s.at((0, 1.25, .35), (90, 0, 0)):
        s.rings([s.ring((0, y, 0), w, w, 11) for w, y in ((.56, -1.05), (.62, -1.0), (.62, .95), (.66, .98), (.66, 1.10), (.50, 1.24))], 'patina', crease=30); [s.belt((0, y, 0), .62, .62, .09, .04, 'brass', n=11) for y in (-.7, 0, .6)]
    s.rings([s.ring((0, y, 1.0), w, w, 9) for w, y in ((.17, 1.75), (.15, 2.25), (.36, 2.62), (.40, 2.72), (.26, 2.80))], 'iron', cap1='void', crease=30); s.rings([s.ring((0, y, .15), w, w, 8) for w, y in ((.22, 1.78), (.26, 1.98), (.14, 2.16), (.03, 2.22))], 'brass', crease=40)
    s.rings([[(x, y, z) for x, y in [(.27 * math.cos(a), 2.05 + .27 * math.sin(a)) for a in np.arange(9) * TAU / 9]] for z in (1.30, 1.62)], 'iron', cap1='glow', crease=30); [s.tube([(q * .18, 1.80, 1.45), (q * .18, 1.60, 1.35)], .04, 'iron', n=4) for q in (-1, 1)]
    s.box((0, 1.15, -1.25), (1.35, 1.05, 1.0), 'red'); [s.box((q * .62, 2.05, z), (.09, 1.0, .09), 'iron') for q in (-1, 1) for z in (-.85, -1.68)]; s.rings([[(x, y + .10 * math.cos(x * 1.9), z) for x, y in ((-.86, 2.52), (-.45, 2.66), (0, 2.72), (.45, 2.66), (.86, 2.52), (.86, 2.46), (0, 2.64), (-.86, 2.46))] for z in (-.68, -1.86)], 'patina', crease=20); s.box((0, 1.72, -.78), (.9, .10, .06), 'brass'); s.blob((0, 1.35, -.74), (.17, .17, .05), 'glow', n=8, k=3)
    s.box((0, .40, 1.72), (1.35, .30, .16), 'red'); [s.tube([(x, .30, 1.78), (x * 1.25, .07, 2.05)], .05, 'iron', n=4) for x in (-.5, -.17, .17, .5)]


# ------------------------------------------------------------------ what holds the roof up
@prop(F, 48, n=3)
def Column(s, i):
    """Out in a cave, from the floor to the roof: 0 stone that has grown together, crystals at its foot; 1 a crib of logs stacked crosswise, wedged tight; 2 the same with a lookout on it 4.6 m up, a ladder and a lamp. 3 across, 12 high (stretched). @Rock; Crystal, Glow."""
    mats(s); r = np.random.default_rng(850 + i)
    if i == 0:
        n = 9; s.rings([[(w * (1 + .13 * math.sin(k * 2.1 + y)) * math.cos(TAU * k / n) + dx, y, w * (1 + .13 * math.cos(k * 1.7 + y)) * math.sin(TAU * k / n) + dz) for k in range(n)] for y, w, dx, dz in ((-.05, 2.0, 0, 0), (.8, 1.45, 0, 0), (2.4, 1.05, .06, 0), (4.6, .78, .10, .08), (6.2, .72, .05, .05), (8.4, .95, 0, 0), (10.4, 1.5, 0, 0), (12, 2.5, 0, 0))], 'trock', cap0=False, cap1=False, crease=14)
        for k in range(5):
            a = TAU * k / 5 + .4; s.rings([[(1.35 * math.cos(a) + q * .38 * math.cos(TAU * j / 6), y, 1.35 * math.sin(a) + q * .38 * math.sin(TAU * j / 6)) for j in range(6)] for q, y in ((1.3, -.05), (.8, .9), (.12, 1.7 + .8 * (k % 2)))], 'trock', cap0=False, crease=14)
        crystals(s, [((1.7 * math.cos(a), .05, 1.7 * math.sin(a)), (.5 * math.cos(a), 1, .5 * math.sin(a)), L, w) for a, L, w in ((.9, 1.5, .20), (1.15, .9, .15), (.6, 1.0, .15), (3.4, 1.2, .18), (3.7, .7, .12))], 'verd')
    else:
        top = 12
        for k in range(18):
            y = .22 + .665 * k; w = 1.32 + .06 * math.sin(k * 2.3); q0 = .22 + .02 * math.sin(k * 5)
            for q in (-1, 1):
                o = r.uniform(-.12, .12); log(s, *(((-w - .35 + o, y, q * 1.05), (w + .35 + o, y, q * 1.05)) if k % 2 else ((q * 1.05, y, -w - .35 + o), (q * 1.05, y, w + .35 + o))), q0, ('beam', 'wood', 'old')[(k + (q > 0)) % 3], n=6)
        for k in range(9):                      # what they packed it with
            y = .5 + 1.3 * k; s.box((.1 * math.sin(k * 3), y, .1 * math.cos(k * 5)), (1.7, 1.0, 1.7), 'trock', rot=(3, 20 * k, 4))
        [wedge(s, (q * .9, 11.9, 0), .8, (0, 0, q * 7)) for q in (-1, 1)]
        if i == 1:
            s.tube([(1.45, 4.6, 1.05), (1.9, 4.75, 1.05)], .05, 'iron', n=4); lantern(s, (1.9, 3.95, 1.05), .22); pick(s, (-.6, 0, 1.75), (-15, 10, 14)); s.box((.5, 2.6, 1.42), (1.1, .7, .07), 'plank', rot=(0, 0, -5)); [s.box((.5 + x, 2.62, 1.47), (.08, .36, .02), 'old', rot=(0, 0, a)) for x, a in ((-.32, 0), (-.16, 0), (0, 0), (.16, 0), (.0, 62))]
        else:
            [log(s, (q * 1.2, 4.35, -2.2), (q * 1.2, 4.35, 2.2), .15, n=6) for q in (-1, 1)]; [s.box((-2.1 + .42 * k, 4.56, 0) if k in (0, 1, 9, 10) else (-2.1 + .42 * k, 4.56, 1.75), (.38, .09, 4.4 if k in (0, 1, 9, 10) else .95), 'plank' if k % 3 else 'old', rot=(0, 1.5 * math.sin(k * 3), 0)) for k in range(11)]; [s.box((-2.1 + .42 * k, 4.56, -1.75), (.38, .09, .95), 'plank' if k % 3 else 'old') for k in range(2, 9)]
            [log(s, (a * 2.15, 4.5, b * 2.1), (a * 2.15, 5.6, b * 2.1), .07, n=5) for a in (-1, 1) for b in (-1, 1)]; [s.tube([(a, 5.5, b), (c, 5.5, d)], .045, 'rope', n=4) for a, b, c, d in ((-2.15, -2.1, -2.15, 2.1), (2.15, -2.1, 2.15, 2.1), (-2.15, -2.1, 2.15, -2.1), (-2.15, 2.1, .7, 2.1))]; ladder(s, (1.45, 0, 2.75), (1.45, 5.2, 2.25)); s.box((-1.5, 4.85, 1.6), (.6, .5, .5), 'plank', rot=(0, 15, 0)); lantern(s, (-1.5, 5.12, 1.6), .20); s.blob((1.5, 4.85, -1.6), (.4, .28, .34), 'sack', n=7, k=4); None


# ------------------------------------------------------------------ out on the floor of the caves
@prop(F, 48)
def Geode(s):
    """A boulder as big as a wagon that somebody split to see what was in it: 5.6 across, 4.4 high, its open side to +z. @Rock; Crystal, Glow."""
    mats(s); r = np.random.default_rng(870); n = 11; O = lambda f, z: [(2.55 * f * math.cos(a), 2.0 + 2.25 * f * math.sin(a), z) for a in np.arange(n) * TAU / n + .15]
    ring = lambda f, z, j: [(x * (1 + .08 * math.sin(k * 3 + z)), max(-.05, y * (1 + .05 * math.cos(k * 2 + z))), zz) for k, (x, y, zz) in enumerate(O(f, z))]
    s.rings([ring(f, z, 0) for f, z in ((.35, -2.6), (.80, -2.1), (1.04, -1.0), (1.08, .2), (1.0, 1.0))], 'trock', cap1=False, crease=14); P, Q = ring(1.0, 1.0, 0), [(x * .84, 2.0 + (y - 2.0) * .84, 1.12) for x, y, z in ring(1.0, 1.0, 0)]
    [quad(s, P[k], P[(k + 1) % n], Q[(k + 1) % n], Q[k], 'pale') for k in range(n)]; R_ = [Q] + [[(x * f, 2.0 + (y - 2.0) * f, z) for x, y, _ in Q] for f, z in ((.92, .3), (.70, -.7), (.30, -1.25))]; lining(s, R_, 'verd', lambda p: (0, 2.0, 3.0), closed=True, crease=10); s.mesh(np.array(R_[-1]), [tuple(range(n))], 'verd', orient=False)
    for k in range(20):
        a = TAU * k / 20 + r.uniform(-.15, .15); f = r.uniform(.45, .95); z = lerp(-1.0, .9, f); p = (2.05 * f * math.cos(a), max(.15, 2.0 + 1.8 * f * math.sin(a)), z); crystals(s, [(p, (-.7 * math.cos(a), -.7 * math.sin(a), .9), r.uniform(.6, 1.5), r.uniform(.12, .24))], 'verd' if k % 7 else 'ore')
    for x, z, w, a in ((-2.2, 1.9, .9, 20), (1.9, 2.2, .7, 55), (2.7, 1.2, .5, 10), (-1.0, 2.5, .45, 70)):
        s.box((x, w * .35, z), (w, w * .7, w * .8), 'trock', rot=(9, a, 12))
    crystals(s, [((1.2, .02, 2.1), (.3, 1, .3), .8, .16), ((1.45, .02, 1.95), (.7, 1, 0), .5, .12)], 'verd'); [s.tube([(q * 2.9, 0, -.3), (q * 2.2, 3.6, -.2)], .10, 'wood', n=5) for q in (-1, 1)]; s.tube([(-2.7, 1.2, -.25), (0, 4.55, -.2), (2.7, 1.2, -.25)], .05, 'rope', n=4); pick(s, (-1.7, 0, 2.55), (-12, 15, 16))


@prop(F, 48)
def Stamps(s):
    """The stamp mill, 5.4 wide, 7.6 high: five iron-shod stamps in a timber frame, the cam shaft and its great wheel, a bin of ore over it, copper dust under it. Ore, Glow."""
    mats(s); [log(s, (x, 0, z), (x, 6.6, z * .8), .26, n=7) for x in (-2.0, 2.0) for z in (-1.0, 1.0)]; [s.box((0, y, z), (4.8, .42, .36), 'beam') for y, z in ((6.5, .8), (6.5, -.8), (3.3, .95), (3.3, -.95))]; s.box((0, .35, 0), (4.6, .7, 2.0), 'old'); s.box((0, .86, 0), (3.8, .34, 1.2), 'iron')
    for k in range(5):
        x = -1.45 + .725 * k; up = (.0, .75, .35, 1.05, .15)[k]; s.tube([(x, 1.15 + up, 0), (x, 6.1 + up * .8, 0)], .085, 'iron', n=6); s.rings([s.ring((x, y + up, 0), w, w, 7) for w, y in ((.24, 1.04), (.24, 1.75), (.12, 1.9))], 'rust', crease=30); s.belt((x, 4.0 + up, 0), .10, .10, .26, .10, 'brass', n=7)
        with s.at((x, 3.62, .34), (90 + 70 * k, 0, 0)):
            s.box((.10, 0, .34), (.12, .16, .60), 'rust')
    s.tube([(-2.5, 3.62, .34), (3.0, 3.62, .34)], .14, 'iron', n=7)
    with s.at((2.95, 3.62, .34), (0, 90, 0)):
        s.ringtube((0, 0, 0), 2.1, .17, 'plank', n=14, k=5); s.ringtube((0, 0, 0), 1.85, .08, 'iron', n=14, k=4); [s.tube([(.15 * math.cos(a), .15 * math.sin(a), 0), (2.05 * math.cos(a), 2.05 * math.sin(a), 0)], .09, 'wood', n=4) for a in np.arange(8) * TAU / 8]; s.rings([[(q * math.cos(a), q * math.sin(a), z) for a in np.arange(8) * TAU / 8] for q, z in ((.30, -.22), (.30, .22))], 'iron', crease=30)
    s.rings([[(a * w, y, b * d - .2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((6.7, 1.2, .5), (8.0, 2.1, 1.25), (8.0, 1.95, 1.1), (7.2, 1.4, .7))], 'plank', cap0=False, cap1=False, crease=20); s.rings([[(q * 1.95 * math.cos(a), y, q * 1.05 * math.sin(a) - .2) for a in np.arange(8) * TAU / 8] for q, y in ((1.0, 7.75), (.6, 8.2), (.1, 8.45))], 'grit', cap0=False, crease=12); crystals(s, [((x, 7.95, z), (x * .4, 1, z), .5, .14) for x, z in ((-.9, .2), (.1, .3), (.9, -.2), (.3, -.6))], 'ore')
    s.mesh(np.array([(-1.5, 1.05, .6), (1.5, 1.05, .6), (1.7, .16, 1.75), (-1.7, .16, 1.75)]), [(3, 2, 1, 0)], 'cu', orient=False); s.box((0, .10, 1.95), (3.8, .20, .5), 'old'); [crystals(s, [((x, .16, 1.9), (dx, 1, .2), .28, .08)], 'ore') for x, dx in ((-1.2, .3), (-.2, -.2), (.7, .3), (1.3, -.1))]; s.tube([(-2.0, 5.2, 1.0), (-2.0, 5.2, 1.45)], .04, 'iron', n=4); lantern(s, (-2.0, 4.45, 1.45), .20)


@prop(F, 48)
def Pump(s):
    """The beam engine that keeps the water down, 7 long, 7.4 high: a great rocking beam on an A of timber, a cylinder, a flywheel, a rod going down into a pool that glows. @Rock; Crystal, Glow."""
    mats(s); [[log(s, (-.2 + q * 1.15, 0, z), (-.2, 5.3, z * .75), .24, n=6) for q in (-1, 1)] for z in (-1.0, 1.0)]; s.box((-.2, 2.2, 0), (2.1, .28, 2.0), 'beam'); s.tube([(-.2, 5.35, -1.05), (-.2, 5.35, 1.05)], .20, 'iron', n=8)
    with s.at((-.2, 5.5, 0), (0, 0, 11)):
        s.rings([[(x, a * h, b * .24) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, h in ((-3.4, .22), (-2.6, .42), (0, .68), (2.6, .42), (3.4, .22))], 'plank', crease=20); [s.box((x, 0, 0), (.16, 1.0 if abs(x) < 2 else .72, .58), 'iron') for x in (-2.4, -1.1, 1.1, 2.4)]; s.tube([(-3.3, .2, 0), (0, 1.5, 0), (3.3, .2, 0)], .05, 'iron', n=4); s.tube([(0, .6, 0), (0, 1.55, 0)], .08, 'iron', n=5)
    s.tube([(-3.5, 4.8, 0), (-3.4, 1.6, 0)], .09, 'iron', n=6); s.rings([s.ring((-3.4, y, 0), w, w, 10) for w, y in ((.85, 0), (.85, .25), (.62, .35), (.62, 2.2), (.70, 2.25), (.70, 2.45), (.2, 2.6))], 'patina', crease=30); [s.belt((-3.4, y, 0), .63, .63, .10, .04, 'brass', n=10) for y in (.8, 1.6)]; s.tube([(-3.4, .7, .6), (-3.4, .7, 1.35), (-1.6, .7, 1.45), (-1.6, 0, 1.45)], .13, 'cu', n=6)
    s.tube([(3.1, 6.1, 0), (3.1, .1, 0)], .10, 'wood', n=6); s.rings([s.ring((3.1, y, 0), w, w, 9) for w, y in ((1.35, -.02), (1.30, .42), (1.02, .42), (1.02, .16))], 'trock', cap0=False, cap1='verd', crease=14)
    with s.at((.55, 2.25, 1.45), (0, 0, 0)):
        s.ringtube((0, 0, 0), 1.65, .13, 'iron', n=14, k=5); [s.tube([(.12 * math.cos(a), .12 * math.sin(a), 0), (1.6 * math.cos(a), 1.6 * math.sin(a), 0)], .06, 'iron', n=4) for a in np.arange(6) * TAU / 6 + .3]; s.blob((0, 0, 0), (.24, .24, .20), 'brass', n=8, k=4)
    s.tube([(.55, 2.25, 1.6), (1.35, 5.4, .5)], .06, 'iron', n=5); s.box((.55, .30, 1.45), (.9, .6, .5), 'trock'); None; s.tube([(-1.35, 3.4, 1.0), (-1.35, 3.4, 1.5)], .04, 'iron', n=4); lantern(s, (-1.35, 2.65, 1.5), .20)


@prop(F, 48)
def Winze(s):
    """A shaft down to the level below, planked round, a tripod and a bucket over it, and the light of whoever's down there: 3.6 across, 5.2 high. Glow, Ore."""
    mats(s); n = 8; oc = lambda w, y: [(w * math.cos(TAU * (k + .5) / n), y, w * math.sin(TAU * (k + .5) / n)) for k in range(n)]
    for k in range(2):
        for j in range(n):
            a, b = oc(1.72, .16 + .27 * k)[j], oc(1.72, .16 + .27 * k)[(j + 1) % n]; log(s, np.array(a) * (1, 1, 1), np.array(b), .15, ('beam', 'wood')[(j + k) % 2], n=5, cap=False)
    s.rings([oc(1.62, .5), oc(1.58, .02)], 'old', cap0=False, cap1=False); lining(s, [oc(1.58, .55), oc(1.52, .10)], 'old', lambda p: (0, p[1], 0), closed=True); s.mesh(np.array(oc(1.55, .12)), [tuple(range(n))[::-1]], 'glow', orient=False); [s.box((x, .56, .15), (.42, .08, 3.0), 'plank', rot=(0, a, 0)) for x, a in ((-1.25, 2), (-.80, -2))]
    T = vec(0, 4.9, 0); [log(s, (2.1 * math.cos(a), 0, 2.1 * math.sin(a)), T + vec(-.18 * math.cos(a), .3, -.18 * math.sin(a)), .14, n=6) for a in (.5, .5 + TAU / 3, .5 + 2 * TAU / 3)]; s.belt((0, 4.85, 0), .22, .22, .26, .05, 'rope', n=7)
    with s.at((0, 4.2, 0), (0, 35, 0)):
        s.ringtube((0, 0, 0), .34, .09, 'iron', n=10, k=4); s.tube([(0, .1, 0), (0, .7, 0)], .05, 'iron', n=4)
    s.tube([(.3, 4.2, .2), (.3, 1.9, .2)], .035, 'rope', n=4); s.rings([s.ring((.3, y, .2), w, w, 9) for w, y in ((.30, 1.05), (.40, 1.65))], 'iron', cap1='ore', crease=30); s.tube([(.02, 1.62, .2), (.3, 1.95, .2), (.58, 1.62, .2)], .025, 'iron', n=3)
    s.tube([(-.3, 4.2, -.2), (-2.4, 1.1, -1.4)], .03, 'rope', n=4); [log(s, (-2.4 + q * .32, 0, -1.4 - q * .5), (-2.4 + q * .32, 1.3, -1.4 - q * .5), .10, n=5) for q in (-1, 1)]; s.tube([(-2.4 - .42, 1.1, -1.4 + .66), (-2.4 + .42, 1.1, -1.4 - .66)], .17, 'plank', n=7); s.tube([(-2.4 + .42, 1.1, -2.06), (-1.75, 1.1, -2.45), (-1.75, .75, -2.45), (-1.55, .75, -2.58)], .04, 'iron', n=4)


@prop(F, 48)
def Nugget(s):
    """The one they can't get out of the mountain: a lump of native copper, 3.6 across, on rollers, chained, propped, and guarded by a sign. Ore, Glow."""
    mats(s); r = np.random.default_rng(880); s.rings([[(w * 1.75 * (1 + r.uniform(-.13, .13)) * math.cos(TAU * k / 9), y + r.uniform(-.12, .12), w * 1.35 * (1 + r.uniform(-.13, .13)) * math.sin(TAU * k / 9)) for k in range(9)] for w, y in ((.55, .55), (.95, .95), (1.05, 1.8), (.80, 2.65), (.30, 3.05))], 'cu', crease=10); [crystals(s, [((1.7 * math.cos(a) * f, y, 1.32 * math.sin(a) * f), (math.cos(a), .5, math.sin(a)), r.uniform(.35, .7), .16)], 'ore') for a, y, f in [(r.uniform(0, TAU), r.uniform(1.0, 2.5), r.uniform(.8, .98)) for _ in range(11)]]
    [log(s, (x, .30, -1.7), (x + .1, .30, 1.7), .24, n=7) for x in (-1.3, -.45, .45, 1.25)]; [s.box((0, .06, z), (5.0, .12, .34), 'old') for z in (-1.0, 1.0)]
    for z in (-.55, .6):
        s.tube([(-1.95, .3, z), (-1.75, 1.5, z), (-1.1, 2.75, z), (0, 3.12, z), (1.1, 2.75, z), (1.8, 1.5, z), (1.95, .3, z)], .07, 'iron', n=4)
    log(s, (2.7, 0, .3), (1.55, 1.9, .2), .16, n=6); s.tube([(-2.3, 0, 1.5), (-2.3, 1.7, 1.5)], .06, 'wood', n=5); s.box((-2.3, 1.45, 1.56), (1.1, .7, .07), 'plank', rot=(0, 0, 4)); [s.box((-2.3 + x, 1.47, 1.61), (.08, .36, .02), 'red', rot=(0, 0, a)) for x, a in ((-.3, 0), (-.1, 28), (-.1, -28), (.2, 0), (.36, 0))]; lantern(s, (-2.3, 1.72, 1.5), .15)


@prop(F, 48, n=3, ground=None)
def Pool(s, i):
    """Water with something in it that shines, lying in the floor (3 cm at its rim): 0 five metres, 1 three, 2 two in a chain. Crystal."""
    mats(s); r = np.random.default_rng(890 + i)
    for cx, cz, R in (((0, 0, 2.5),), ((0, 0, 1.6),), ((-1.6, .2, 1.4), (1.5, -.3, 1.1)))[i]:
        n = 11; w = [R * (1 + r.uniform(-.18, .18)) for _ in range(n)]; P = lambda f, y: [(cx + w[k] * f * math.cos(TAU * k / n), y, cz + w[k] * f * math.sin(TAU * k / n)) for k in range(n)]; o, a, b = P(1.22, .004), P(1.06, .034), P(1.0, .018)
        for k in range(n):
            j = (k + 1) % n; quad(s, a[k], a[j], o[j], o[k], 'pale' if k % 3 else 'grit'); quad(s, b[k], b[j], a[j], a[k], 'grit')
        s.mesh(np.array(b), [tuple(range(n))[::-1]], 'verd', orient=False)


@prop(F, 48, n=2)
def Caps(s, i):
    """Mushrooms that glow, by a wall: 0 three as tall as you are, 1 a crowd of small ones. 2.2 across. Crystal, Glow."""
    mats(s); L = ((0, 0, 2.3, .85), (-.8, .35, 1.3, .55), (.75, .3, 1.7, .60), (.3, .75, .6, .30), (-.35, .8, .8, .32)) if i == 0 else ((0, 0, .8, .4), (-.5, .2, .5, .3), (.45, .3, .6, .32), (.9, -.1, .4, .26), (-.9, -.2, .7, .34), (-.15, .6, .35, .22), (.25, .75, .28, .18), (-.65, .7, .3, .2))
    for k, (x, z, h, w) in enumerate(L):
        d = .12 * math.sin(k * 2.7); s.tube([(x, -.03, z), (x + d * .4, h * .5, z), (x + d, h, z + d * .5)], [w * .30, w * .19, w * .15], 'pale', n=6); s.rings([s.ring((x + d, h + y * w, z + d * .5), q * w, q * w, 8) for q, y in ((1.0, -.14), (.96, .04), (.68, .26), (.10, .40))], 'verd' if (k + i) % 3 else 'ore', cap0='pale', crease=45)


@prop(F, 48, ground=None)
def Hang(s):
    """A cart's wheel hung flat on a rope, six lamps on it: y 0 is the wheel, the rope goes up 10 m into the roof. 2.6 across. Glow."""
    mats(s); s.tube([(0, .9, 0), (0, 10, 0)], .05, 'rope', n=4); [s.tube([(0, .95, 0), (1.05 * math.cos(a), .05, 1.05 * math.sin(a))], .035, 'rope', n=3) for a in (.3, .3 + TAU / 3, .3 + 2 * TAU / 3)]; s.ringtube((0, 0, 0), 1.1, .10, 'wood', n=12, k=4, rot=(90, 0, 0)); s.ringtube((0, 0, 0), 1.2, .05, 'iron', n=12, k=3, rot=(90, 0, 0)); [s.tube([(.1 * math.cos(a), 0, .1 * math.sin(a)), (1.05 * math.cos(a), 0, 1.05 * math.sin(a))], .05, 'beam', n=4) for a in np.arange(6) * TAU / 6]; s.blob((0, 0, 0), (.18, .16, .18), 'iron', n=7, k=4)
    for k in range(6):
        a = TAU * (k + .5) / 6; lantern(s, (1.1 * math.cos(a), -.86, 1.1 * math.sin(a)), .19)


@prop(F, 48, n=2)
def Butte(s, i):
    """The mountain the mine is in, seen from its camp: 13 m of weathered stone to stand along the top of the rock, 9 to 12 high, its ends ragged. @Rock."""
    mats(s); r = np.random.default_rng(900 + i); H = ((7.5, 10.5, 12, 9.5, 6.5), (6, 9, 8, 11.5, 9.5))[i]
    for k in range(5):
        x = -5.4 + 2.7 * k; h = H[k]; n = 8; z0 = r.uniform(-.8, .8); w0 = r.uniform(2.1, 2.7); s.rings([[(x + w * w0 * (1 + r.uniform(-.09, .09)) * math.cos(TAU * j / n + .2 * k), y * h, z0 + w * w0 * 1.15 * (1 + r.uniform(-.09, .09)) * math.sin(TAU * j / n + .2 * k)) for j in range(n)] for w, y in ((1.25, -.12), (1.05, .10), (.78, .38), (.98, .46), (.72, .72), (.92, .80), (.70, 1.0))], 'trock', cap0=False, crease=14)


@prop(F, 64)
def Waystone(s):
    """The stone in the middle of the mine's sigil, 1.6 high: raw ore in a crib of timber, a pick laid across it. The gem over it is the game's. @Rock; Crystal, Ore."""
    mats(s)
    for k in range(4):
        y = .14 + .24 * k; [log(s, *(((-.62, y, q * .44), (.62, y, q * .44)) if k % 2 else ((q * .44, y, -.62), (q * .44, y, .62))), .115, ('beam', 'wood')[k % 2], n=6) for q in (-1, 1)]
    s.rings([[(w * (1 + .1 * math.sin(k * 2.3)) * math.cos(TAU * k / 7), y, w * (1 + .1 * math.cos(k * 1.9)) * math.sin(TAU * k / 7)) for k in range(7)] for w, y in ((.40, .1), (.44, .7), (.40, 1.15), (.20, 1.42))], 'trock', crease=14); crystals(s, [((x, y, z), (x * 1.6, .8, z * 1.6), L, .09) for x, y, z, L in ((.28, 1.0, .2, .5), (-.25, 1.05, .22, .4), (.1, 1.1, -.3, .45), (-.3, .9, -.2, .35), (.05, 1.25, .1, .4))], 'verd'); crystals(s, [((.33, .75, -.1), (1, .3, -.2), .35, .08), ((-.36, .72, .05), (-1, .3, .2), .3, .08)], 'ore')
