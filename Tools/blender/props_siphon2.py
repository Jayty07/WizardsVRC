"""The Siphon Works, the rest of it (family Siphon): the Medusa and her arms, the vats and stills out on the floor, the bottling line, the channels the gold runs in, goods along the walls. See props_siphon.py."""
import math

import numpy as np

from props import prop
from props_bigdig import lining
from props_siphon import F, TAU, WALL, bottle, crateful, dial, disc, globe, mats, pipe, ring, turned, valve
from props_town import quad
from psxkit.sculpt import bend, lerp, vec


@prop(F, 128, ground=None)
def Medusa(s):
    """What drinks it all: a jellyfish of brass and glass, 17 across, hanging over the last ring. y 0 is the lowest curl of her arms (hang her with that 9.8 m up); her bell goes from 5 to 15, a crown of valves on it to 19, and she looks down with eight lit eyes. Her trunk goes on up from there (Trunk). Gold, Glass, Lamp."""
    mats(s); n = 16
    prof = ((6.6, 4.9), (7.7, 5.1), (8.0, 5.9), (7.8, 7.4), (7.0, 9.6), (5.7, 11.7), (3.9, 13.3), (2.4, 14.2), (1.9, 15.0))        # the bell: ribs of brass, glass between, gold glowing in it
    for (r0, y0), (r1, y1) in zip(prof[:-1], prof[1:]):
        for k in range(n):
            a0, a1 = TAU * k / n, TAU * (k + 1) / n; P = lambda q, y, a: (q * math.cos(a), y, q * math.sin(a)); glass = 5.8 < y0 < 13 and k % 2 == 0; quad(s, P(r0, y0, a1), P(r0, y0, a0), P(r1, y1, a0), P(r1, y1, a1), 'gold' if glass else 'brass' if y0 > 5.8 else 'worn')
    for k in range(n):
        a = TAU * k / n; s.tube([((q + .08) * math.cos(a), y, (q + .08) * math.sin(a)) for q, y in prof[2:]], [.30, .28, .25, .22, .19, .16, .16], 'iron', n=4)
    [s.rings([ring(q + e0, y + e, n) for e0, e in ((.05, -.22), (.32, -.16), (.32, .16), (.05, .22))], 'worn', cap0=False, cap1=False, crease=30) for q, y in ((7.95, 5.9), (6.35, 10.65), (3.9, 13.3))]
    lining(s, [ring(q, y, n) for q, y in ((6.6, 4.9), (6.0, 7.0), (4.2, 9.0), (2.0, 10.0))], 'gold', lambda p: (0, 0, 0), closed=True); s.mesh(np.array(ring(2.0, 10.0, n)), [tuple(range(n))], 'gold', orient=False)
    for k in range(8):                          # eyes, under the rim, and the frill
        a = TAU * (k + .5) / 8; c, q = math.cos(a), math.sin(a); s.blob((7.5 * c, 4.75, 7.5 * q), (.75, .62, .75), 'iron', n=8, k=5); s.blob((7.75 * c, 4.42, 7.75 * q), (.52, .44, .52), 'lamp', n=8, k=5)
    for k in range(n * 2):
        a, b = TAU * k / (n * 2), TAU * (k + 1) / (n * 2); m = (a + b) / 2; s.mesh(np.array([(7.0 * math.cos(a), 5.0, 7.0 * math.sin(a)), (7.0 * math.cos(b), 5.0, 7.0 * math.sin(b)), (6.7 * math.cos(m), 3.7 + .4 * (k % 2), 6.7 * math.sin(m))]), [(0, 1, 2)], 'cu', orient=False); s.mesh(np.array([(6.96 * math.cos(b), 5.0, 6.96 * math.sin(b)), (6.96 * math.cos(a), 5.0, 6.96 * math.sin(a)), (6.66 * math.cos(m), 3.7 + .4 * (k % 2), 6.66 * math.sin(m))]), [(0, 1, 2)], 'cu', orient=False)
    for k in range(8):                          # her arms, hanging and curling up at the end, a spout in each
        a = TAU * k / 8 + .2; c, q = math.cos(a), math.sin(a); L = 5.4 if k % 2 else 3.9; r0 = 4.6 if k % 2 else 3.0; P = bend([(r0 * c, 7.0, r0 * q), ((r0 + .6) * c, 4.6, (r0 + .6) * q), ((r0 - .2) * c, 5.4 - L * .75, (r0 - .2) * q), ((r0 + .9) * c, 5.4 - L + .1, (r0 + .9) * q), ((r0 + 2.0) * c, 5.4 - L + .9, (r0 + 2.0) * q)], 7); s.tube(P, [.52, .50, .46, .42, .36, .30, .26, .34][:len(P)], 'cu' if k % 2 else 'brass', n=7, cap0=False, cap1='gold'); [s.belt(tuple(P[j]), .52 - .05 * j + .06, .52 - .05 * j + .06, .16, .05, 'iron', n=7) for j in (1, 3)]
    turned(s, ((2.6, 14.9), (2.6, 15.3), (2.1, 15.5), (2.1, 16.6), (2.7, 16.9), (2.7, 17.3), (1.4, 17.7), (1.4, 19.0)), 'brass', n=12, cap0=False); [s.blob((2.15 * math.cos(a), 16.05, 2.15 * math.sin(a)), (.30, .34, .30), 'glass', n=7, k=4) for a in np.arange(8) * TAU / 8]
    for k in range(6):
        a = TAU * k / 6 + .3; c, q = math.cos(a), math.sin(a); pipe(s, bend([(2.3 * c, 17.1, 2.3 * q), (3.6 * c, 17.6, 3.6 * q), (4.3 * c, 16.2, 4.3 * q), (5.0 * c, 13.0, 5.0 * q)], 5), .30, 'patina', 6, every=2)
        with s.at((3.75 * c, 17.9, 3.75 * q), (90, 0, 0)):
            valve(s, (0, 0, -.1), .45)


@prop(F, 48, ground=None)
def Trunk(s):
    """What goes on up from her, 8 m of it (repeated, out of sight): a brass trunk 2.8 across, two smaller pipes, a chain. Gold."""
    mats(s); s.rings([ring(1.4, y, 12) for y in (0, 8)], 'brass', cap0=False, cap1=False, crease=30); [s.rings([ring(q, y + e, 12) for q, e in ((1.42, -.3), (1.75, -.2), (1.75, .2), (1.42, .3))], 'iron', cap0=False, cap1=False, crease=30) for y in (1.0, 5.0)]; s.rings([ring(1.44, y, 12) for y in (2.6, 3.4)], 'gold', cap0=False, cap1=False, crease=40)
    [s.tube([(x, 0, z), (x, 8, z)], w, m, n=6, cap0=False, cap1=False) for x, z, w, m in ((1.9, .6, .26, 'cu'), (-1.8, -.8, .20, 'patina'))]; [s.ringtube((-1.2, .4 + .8 * k, 1.6), .28, .07, 'iron', n=6, k=3, rot=(0, 90 * (k % 2), 0)) for k in range(10)]


@prop(F, 48, ground=None)
def Arm(s):
    """8 m of the mains that run overhead from every vat to the Medusa's crown: from (0, 0, 0) along +z, jointed like a crab's leg, a collar at its start, a sight-glass half way, a thin line wound round it. Gold."""
    mats(s); R_ = lambda q, z, n=7: [(q * math.cos(TAU * k / n), q * math.sin(TAU * k / n), z) for k in range(n)]
    for a, b in ((0, 1.8), (1.8, 3.6), (4.5, 6.25), (6.25, 8)): s.rings([R_(q, lerp(a, b, u)) for u, q in ((0, .26), (.07, .37), (.30, .40), (.62, .33), (.90, .29), (1, .26))], 'brass', cap0=False, cap1=False, crease=40)
    s.rings([R_(q, z) for z, q in ((3.6, .27), (3.8, .33), (4.05, .36), (4.3, .33), (4.5, .27))], 'gold', cap0=False, cap1=False, crease=40); [s.tube([(.38 * math.cos(a), .38 * math.sin(a), z) for z in (3.6, 4.05, 4.5)], .035, 'iron', n=3) for a in np.arange(4) * TAU / 4 + .4]
    [s.rings([R_(q, z + e) for q, e in ((.30, -.13), (.47, -.09), (.47, .09), (.30, .13))], 'iron', cap0=False, cap1=False, crease=30) for z in (.14, 3.6, 4.5)]; s.tube([(.46 * math.cos(t * 1.9), .46 * math.sin(t * 1.9), t) for t in np.linspace(.3, 3.4, 13)], .045, 'cu', n=4); s.tube([(.46 * math.cos(t * 1.9), .46 * math.sin(t * 1.9), t) for t in np.linspace(4.7, 7.9, 13)], .045, 'cu', n=4)


@prop(F, 48, n=3)
def Vat(s, i):
    """Glass, brass and gold, standing out on the floor: 0 a tall one, 7.4 high, a ladder and a gallery; 1 a pair, one of them nearly dry; 2 a copper still with a swan's neck going over into a cooler. 5 across at the most. Gold, Glass."""
    mats(s)
    def tank(x, z, r, h, fill, n=11):
        turned(s, ((r + .35, 0), (r + .35, .35), (r + .12, .5)), 'iron', x, z, n); turned(s, ((r, .5), (r, .5 + h * fill)), 'gold', x, z, n, cap0=False); fill < .97 and turned(s, ((r - .01, .5 + h * fill), (r - .01, .5 + h)), 'glass', x, z, n, cap0=False, cap1=False); turned(s, ((r + .28, .4 + h), (r + .28, .7 + h), (r * .8, 1.2 + h), (r * .3, 1.6 + h), (r * .3, 2.0 + h)), 'brass', x, z, n); [turned(s, ((r + .10, y), (r + .10, y + .22)), 'brass', x, z, n) for y in (.5 + h * .33, .5 + h * .66)]; [s.tube([(x + (r + .09) * math.cos(a), .45, z + (r + .09) * math.sin(a)), (x + (r + .09) * math.cos(a), .5 + h, z + (r + .09) * math.sin(a))], .08, 'brass', n=4) for a in np.arange(5) * TAU / 5 + .4]
    if i == 0:
        tank(0, 0, 1.7, 5.0, .72); [s.tube([(q * .26, 0, 2.35), (q * .26, 5.4, 2.05)], .045, 'iron', n=3) for q in (-1, 1)]; [s.box((0, .4 + .5 * k, 2.33 - .028 * k), (.5, .05, .05), 'iron') for k in range(10)]; s.rings([ring(q, y, 11) for q, y in ((1.9, 5.3), (2.5, 5.35), (2.5, 5.45), (1.9, 5.45))], 'iron', cap0=False, cap1=False, crease=20); [s.tube([(2.45 * math.cos(a), 5.4, 2.45 * math.sin(a)), (2.45 * math.cos(a), 6.2, 2.45 * math.sin(a))], .035, 'brass', n=3) for a in np.arange(11) * TAU / 11]; s.ringtube((0, 6.2, 0), 2.45, .04, 'brass', n=11, k=3, rot=(90, 0, 0)); dial(s, (1.0, 2.0, 1.55), .30, 60)
        pipe(s, bend([(-1.7, 1.0, 0), (-2.6, 1.0, 0), (-2.7, .3, 0), (-2.7, -.1, 0)], 4), .22, 'cu', 7, every=2); valve(s, (-2.2, 1.0, .5), .28)
    elif i == 1:
        tank(-1.25, 0, 1.05, 4.0, .9, 9); tank(1.35, .2, 1.05, 3.4, .22, 9); pipe(s, bend([(-1.25, 5.9, 0), (-1.0, 6.4, 0), (.9, 6.2, .2), (1.35, 5.4, .2)], 4), .18, 'cu', 6); valve(s, (0, 6.55, .15), .26, rot=(-90, 0, 0)); s.box((.05, .9, 1.35), (.7, 1.5, .4), 'iron'); s.box((.05, 1.2, 1.57), (.5, .5, .04), 'gold'); [s.box((-.12 + .17 * k, .75, 1.58), (.09, .18, .06), ('red', 'brass', 'red')[k]) for k in range(3)]
    else:
        turned(s, ((1.5, 0), (1.5, .9), (1.6, 1.0)), 'iron', -.8, 0, 11, cap1=False); [quad(s, (-1.25 + .42 * k, .25, 1.45), (-.95 + .42 * k, .25, 1.45), (-.95 + .42 * k, .7, 1.45), (-1.25 + .42 * k, .7, 1.45), 'gold') for k in range(3)]; turned(s, ((1.55, 1.0), (1.95, 1.5), (2.0, 2.3), (1.5, 3.2), (.75, 3.8), (.55, 4.4)), 'cu', -.8, 0, 12, cap0=False, cap1=False); [turned(s, ((q, y), (q + .06, y + .09), (q, y + .18)), 'brass', -.8, 0, 12) for q, y in ((2.0, 1.85), (.80, 3.72))]
        s.tube(bend([(-.8, 4.3, 0), (-.8, 5.8, 0), (.1, 6.5, 0), (1.3, 5.9, 0), (1.9, 4.2, 0)], 8), [.55, .50, .44, .38, .33, .29, .25, .22, .20], 'cu', n=8); turned(s, ((.95, 0), (.95, 3.9), (1.1, 4.0), (1.1, 4.2)), 'patina', 1.9, 0, 10, cap1=False); s.mesh(np.array(ring(.95, 4.0, 10, 1.9, 0)), [tuple(range(10))[::-1]], 'glass', orient=False); [turned(s, ((1.02, y), (1.02, y + .16)), 'brass', 1.9, 0, 10) for y in (.7, 2.2, 3.3)]; s.tube([(1.9, .8, .9), (1.9, .8, 1.5), (1.9, .55, 1.6)], .10, 'brass', n=6); bottle(s, (1.9, 0, 1.6), .55); disc(s, (-.8, 2.2, 1.92), .42, 0, 'brass', 'glass', 9); dial(s, (-1.8, 2.6, 1.45), .26, 120)


@prop(F, 48)
def Rotary(s):
    """The filler: a carousel of twenty bottles under a brass hub, 5 across, 4.6 high, a chute off to +x. Gold, Lamp."""
    mats(s); turned(s, ((2.3, 0), (2.3, .25), (1.9, .35), (1.9, .85), (2.4, .95), (2.4, 1.10)), 'iron', n=14); [bottle(s, (2.05 * math.cos(a), 1.10, 2.05 * math.sin(a)), .72) for a in np.arange(18) * TAU / 18]; turned(s, ((.55, 1.1), (.50, 2.9), (1.3, 3.2), (1.5, 3.5), (1.3, 3.9), (.5, 4.2), (.25, 4.6)), 'brass', n=11, cap0=False)
    for k in range(9):
        a = TAU * k / 9 + .17; c, q = math.cos(a), math.sin(a); s.tube(bend([(1.35 * c, 3.45, 1.35 * q), (2.0 * c, 3.4, 2.0 * q), (2.05 * c, 2.0, 2.05 * q)], 3), .06, 'cu', n=4); s.rings([ring(w, y, 6, 2.05 * c, 2.05 * q) for w, y in ((.05, 1.86), (.14, 2.02), (.14, 2.12))], 'brass', crease=30)
    s.rings([[(x, y, z) for y, z in ((1.02, -.36), (1.12, -.36), (1.12, .36), (1.02, .36))] for x in (2.2, 3.6)], 'plank', crease=20); [s.box((2.9, 1.24, q * .36), (1.4, .20, .05), 'brass') for q in (-1, 1)]; [bottle(s, (2.7 + .42 * k, 1.12, 0), .72) for k in range(2)]; s.box((3.5, .5, 0), (.12, 1.0, .5), 'iron'); s.blob((0, 4.75, 0), .20, 'lamp', n=7, k=4); [turned(s, ((.16, y), (.16, y + .3)), 'gold', 1.42 * math.cos(a), 1.42 * math.sin(a), 6) for a in np.arange(5) * TAU / 5 for y in (3.55,)]


@prop(F, 48, n=4, behind=WALL)
def Line(s, i):
    """The bottling line, 8 m of it along a wall: 0 and 1 the belt, bottles, the filler heads and their feed, a catwalk over it 6.2 up; 2 where it begins: the washer; 3 where it ends: a packer's bench, crates, a hand truck. It reaches 2.1 out. @Plate; Gold, Glass, Lamp."""
    mats(s); X0, X1 = ((-4, 4), (-4, 4), (-2.4, 4), (-4, 1.6))[i]; s.rings([[(x, y, z) for y, z in ((0, .75), (0, 1.95), (.9, 1.85), (.9, .85))] for x in (X0, X1)], 'iron', cap0=True, cap1=True, crease=20); s.rings([[(x, y, z) for y, z in ((.9, .72), (.9, 2.0), (1.02, 2.0), (1.02, .72))] for x in (X0, X1)], 'brass', crease=20); quad(s, (X0, 1.03, 1.75), (X1, 1.03, 1.75), (X1, 1.03, 1.0), (X0, 1.03, 1.0), 'tplate')
    [s.box((x, .45, 1.93), (.12, .9, .08), 'brass') for x in np.arange(X0 + .4, X1, 1.6)]; n = int((X1 - X0) / .66); [bottle(s, (X0 + .33 + .66 * k, 1.03, 1.38 + .05 * math.sin(k * 5)), .74) for k in range(n)]
    if i < 2:
        for x in (-3.0, -1.0, 1.0, 3.0):
            turned(s, ((.07, 1.92), (.20, 2.15), (.20, 2.5), (.10, 2.6)), 'brass', x, 1.38, 7); s.tube(bend([(x, 2.55, 1.38), (x, 3.0, 1.2), (x, 3.2, .4)], 3), .07, 'cu', n=5)
        pipe(s, [(-4, 3.2, .42), (-1.33, 3.2, .42), (1.33, 3.2, .42), (4, 3.2, .42)], .18, 'glass', 7, every=1); [globe(s, (x, 4.4, .9), .22) for x in ((-2, 2) if i else (0,))]; [s.tube([(x, 3.9, .25), (x, 3.75, .8), (x, 4.0, .9)], .045, 'brass', n=4) for x in ((-2, 2) if i else (0,))]
    if i == 2:
        s.box((-2.0, 1.5, 1.35), (1.9, 3.0, 1.4), 'patina'); disc(s, (-2.0, 1.9, 2.05), .52, 0, 'brass', 'glass', 10); s.box((-1.02, 1.5, 1.35), (.10, 1.0, .8), 'void'); [s.tube([(-2.5 + .5 * k, 3.0, 1.1), (-2.5 + .5 * k, 4.2 + .3 * k, .9), (-2.5 + .5 * k, 4.4 + .3 * k, .25)], .10, 'cu', n=6) for k in range(3)]; dial(s, (-1.35, 2.6, 2.05), .2); [turned(s, ((.18, 3.0), (.18, 3.3), (.05, 3.5)), 'brass', -2.7 + 1.4 * k, 1.6, 7) for k in range(2)]
    elif i == 3:
        crateful(s, (.9, 1.03, 1.38), 5, .95); crateful(s, (2.5, 0, 1.1), 8, 1.1); crateful(s, (2.45, .62, 1.1), -6, 1.1); crateful(s, (2.5, 1.24, 1.15), 14, 1.1); [s.tube([(3.55 + q * .22, .15, 1.75), (3.55 + q * .22, 1.7, 1.15)], .05, 'red', n=4) for q in (-1, 1)]; s.box((3.55, .10, 1.85), (.55, .06, .35), 'iron'); [s.tube([(3.33, y, 1.75 - .39 * (y - .15)), (3.77, y, 1.75 - .39 * (y - .15))], .035, 'red', n=3) for y in (.6, 1.1, 1.55)]; [s.rings([[(3.55 + q * .30, .2 + .2 * math.cos(a), 1.62 + .2 * math.sin(a)) for a in np.arange(8) * TAU / 8], [(3.55 + q * .38, .2 + .2 * math.cos(a), 1.62 + .2 * math.sin(a)) for a in np.arange(8) * TAU / 8]], 'hide', crease=30) for q in (-1, 1)]
    s.rings([[(x, y, z) for y, z in ((6.2, .22), (6.2, 1.75), (6.34, 1.75), (6.34, .22))] for x in (-4, 4)], 'iron', crease=20); quad(s, (-4, 6.35, 1.7), (4, 6.35, 1.7), (4, 6.35, .25), (-4, 6.35, .25), 'tplate'); [s.tube([(-4, y, 1.68), (4, y, 1.68)], .04, 'brass', n=4) for y in (6.85, 7.35)]; [(s.tube([(x, 6.3, 1.68), (x, 7.38, 1.68)], .045, 'brass', n=4), s.tube([(x, 5.0, .25), (x, 6.2, 1.6)], .07, 'iron', n=4)) for x in (-3.4, -1.2, 1.2, 3.4)]


@prop(F, 48, n=5)
def Goods(s, i):
    """Along the walls, up to 3.4 across and 1.8 deep: 0 crates of bottles; 1 barrels, one tapped; 2 a tub on wheels heaped with raw gold, a shovel; 3 a foreman's desk, ledgers, a lamp; 4 a workman's bench: spare wheels, a gauge in bits, wrenches. Gold, Lamp."""
    mats(s); r = np.random.default_rng(60 + i)
    if i == 0:
        crateful(s, (-.9, 0, 0), 6, 1.2); crateful(s, (-.85, .62, .02), -8, 1.2); crateful(s, (.55, 0, .1), -5, 1.2); crateful(s, (1.35, 0, .55), 28, .9); s.box((.5, .72, .08), (1.25, .08, .95), 'plank', rot=(0, 5, 0)); [bottle(s, (.3 + .3 * k, .76, .1), .7) for k in range(2)]
    elif i == 1:
        for x, z, y in ((-1.2, 0, 0), (-.2, -.05, 0), (.8, .05, 0), (-.7, .0, 1.02), (.3, 0, 1.02)):
            turned(s, ((.36, y), (.46, y + .35), (.46, y + .65), (.36, y + 1.0)), 'plank', x, z, 9); [turned(s, ((.45, y + h), (.45, y + h + .08)), 'iron', x, z, 9) for h in (.22, .7)]
        s.tube([(.8, .35, .45), (.8, .35, .66)], .05, 'brass', n=5); s.tube([(.8, .28, .66), (.8, .06, .67)], .035, 'gold', n=4); turned(s, ((.22, .0), (.28, .28)), 'iron', .8, .72, 8, cap1='gold'); s.box((-1.2, .5, .47), (.4, .3, .03), 'red', rot=(0, 0, 45))
    elif i == 2:
        s.rings([[(a * w, y, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((.45, .85, .50), (1.25, 1.25, .75), (1.25, 1.12, .63))], 'iron', cap1=False, crease=20); s.rings([[((w + r.uniform(-.06, .06)) * math.cos(TAU * k / 9), y + r.uniform(-.04, .04), w * .55 * math.sin(TAU * k / 9)) for k in range(9)] for w, y in ((1.15, 1.15), (.85, 1.5), (.4, 1.75), (.05, 1.85))], 'gold', cap0=False, crease=12); [s.rings([[(x + .28 * math.cos(a), .28 + .28 * math.sin(a), z + e) for a in np.arange(9) * TAU / 9] for e in (-.06, .06)], 'red', crease=30) for x in (-.55, .55) for z in (-.55, .55)]; s.tube([(.9, 1.5, .2), (1.5, 2.3, .5)], .045, 'plank', n=5); [s.box((x, .1, z), (w, w * .7, w), 'gold', rot=(10, a, 14)) for x, z, w, a in ((1.3, .55, .22, 20), (1.05, .75, .15, 50), (-1.2, .7, .18, 10))]
    elif i == 3:
        s.box((0, .82, 0), (2.0, .12, 1.0), 'wood'); [s.box((q * .72, .40, 0), (.5, .76, .9), 'plank') for q in (-1, 1)]; [s.box((q * .72, .25 + .25 * k, .46), (.40, .18, .04), 'wood') for q in (-1, 1) for k in range(3)]; [s.box((-.5 + .02 * k, .94 + .11 * k, -.1), (.55, .10, .40), ('red', 'patina', 'hide')[k], rot=(0, 8 * k, 0)) for k in range(3)]; s.box((.25, .90, .12), (.6, .03, .42), 'page', rot=(0, -10, 0)); None; turned(s, ((.12, .88), (.05, .95), (.04, 1.25), (.24, 1.32), (.10, 1.5)), 'patina', .78, -.2, 8); s.blob((.78, 1.30, -.2), .08, 'gold', n=6, k=3); s.box((.1, .5, 1.0), (.6, .08, .55), 'hide'); s.tube([(.1, 0, 1.0), (.1, .5, 1.0)], .07, 'iron', n=5); s.box((.1, .9, 1.28), (.6, .7, .08), 'hide', rot=(8, 0, 0)); s.box((1.45, .6, -.1), (.7, 1.2, .7), 'iron'); s.rings([[(1.45 + .2 * math.cos(a), .7 + .2 * math.sin(a), z) for a in np.arange(9) * TAU / 9] for z in (.26, .32)], 'brass', crease=30)
    else:
        s.box((0, .9, 0), (3.0, .14, 1.0), 'plank'); [s.box((q * 1.3, .43, z), (.14, .86, .14), 'iron') for q in (-1, 1) for z in (-.38, .38)]; valve(s, (-1.0, 1.02, .05), .36, rot=(-90, 0, 0)); valve(s, (-.55, 1.35, -.38), .32, 'brass'); turned(s, ((.30, .97), (.30, 1.07)), 'brass', .2, .1, 10, cap1='page'); s.box((.2, 1.09, .1), (.05, .02, .26), 'red', rot=(0, 40, 0)); [s.box((.8 + .2 * k, .99, .05 - .1 * k), (.07, .04, .6), 'steel', rot=(0, 20 * k - 10, 0)) for k in range(4)]; s.box((0, .35, 0), (2.6, .06, .8), 'wood'); [turned(s, ((.2, .38), (.2, .62)), 'cu', -.9 + .5 * k, 0, 8) for k in range(4)]; s.box((0, 1.9, -.44), (2.8, 1.2, .07), 'wood'); [s.box((-1.1 + .3 * k, 1.9 + .08 * math.sin(k * 3), -.38), (.07, .7 - .1 * (k % 3), .04), ('steel', 'brass', 'red')[k % 3]) for k in range(8)]


# ------------------------------------------------------------------ in the floor, no higher than a finger: the channels the gold runs in
def gutter(s, P, w=.26):
    P = [np.array(p, float) for p in P]; L = []
    for k, p in enumerate(P):
        d = P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]; d /= np.linalg.norm(d); L.append((p, np.array([d[1], -d[0]])))
    A = lambda p, n, o, y: (p[0] + n[0] * o, y, p[1] + n[1] * o)
    for (p0, n0), (p1, n1) in zip(L[:-1], L[1:]):
        for (o0, y0), (o1, y1), m in (((-w, .018), (w, .018), 'gold'), ((-w - .20, .004), (-w - .14, .050), 'worn'), ((-w - .14, .050), (-w, .050), 'brass'), ((-w, .050), (-w, .018), 'worn'), ((w, .018), (w, .050), 'worn'), ((w, .050), (w + .14, .050), 'brass'), ((w + .14, .050), (w + .20, .004), 'worn')):
            V = np.array([A(p0, n0, o0, y0), A(p0, n0, o1, y1), A(p1, n1, o1, y1), A(p1, n1, o0, y0)]); nr = np.cross(V[2] - V[0], V[3] - V[1]); s.mesh(V, [(0, 1, 2, 3) if nr[1] > 0 or (abs(nr[1]) < 1e-9 and True) else (3, 2, 1, 0)], m, orient=False)


@prop(F, 48, n=5, ground=None)
def Channel(s, i):
    """A cell's length of the channels in the floor, gold running in it: 0 straight along z, 1 a bend from -z to +x, 2 a branch (along z, and off to +x), 3 a crossing, 4 its end, from -z to a drain in the middle. 8 m; 5 cm at its kerbs. Gold."""
    mats(s); arc = [(4 - 4 * math.cos(a), -4 + 4 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)]
    if i in (0, 2, 3):
        gutter(s, [(0, -4), (0, 0), (0, 4)])
    if i in (1, 2):
        gutter(s, arc)
    if i == 3:
        gutter(s, [(-4, 0), (0, 0), (4, 0)])
    if i == 4:
        gutter(s, [(0, -4), (0, -.7)])
    if i > 1:
        n = 10; c = (0, 0); R = .9; s.mesh(np.array(ring(R, .024, n)), [tuple(range(n))[::-1]], 'gold', orient=False); [s.mesh(np.array([(R * math.cos(TAU * k / n), .055, R * math.sin(TAU * k / n)), (1.12 * math.cos(TAU * k / n), .055, 1.12 * math.sin(TAU * k / n)), (1.12 * math.cos(TAU * (k + 1) / n), .055, 1.12 * math.sin(TAU * (k + 1) / n)), (R * math.cos(TAU * (k + 1) / n), .055, R * math.sin(TAU * (k + 1) / n))]), [(3, 2, 1, 0)], 'brass', orient=False) for k in range(n)]; [s.mesh(np.array([(x - .06, .058, -R * .8), (x + .06, .058, -R * .8), (x + .06, .058, R * .8), (x - .06, .058, R * .8)]), [(3, 2, 1, 0)], 'worn', orient=False) for x in (-.5, 0, .5)]


@prop(F, 64, ground=None)
def Drain(s):
    """Round the last ring, under the Medusa: a grating 15 m across, let into the floor, rings of brass and gold in it and eight spokes the channels run in by. Nothing over 5 cm. Gold."""
    mats(s); n = 24; P = lambda q, k, y: (q * math.cos(TAU * k / n), y, q * math.sin(TAU * k / n)); band = lambda q0, q1, m, y=.02: [s.mesh(np.array([P(q0, k, y), P(q1, k, y), P(q1, k + 1, y), P(q0, k + 1, y)]), [(3, 2, 1, 0)], m, orient=False) for k in range(n)]
    band(7.1, 7.5, 'brass', .036); band(6.7, 7.1, 'gold', .022); band(6.35, 6.7, 'brass', .036)
    for k in range(n):
        s.mesh(np.array([P(2.6, k, .018), P(6.35, k, .018), P(6.35, k + 1, .018), P(2.6, k + 1, .018)]), [(3, 2, 1, 0)], ('iron', 'black')[k % 2], orient=False)
    [band(q, q + .10, 'worn', .026) for q in (3.4, 4.2, 5.0, 5.8)]; band(2.2, 2.6, 'brass', .036); s.mesh(np.array([P(2.2, k, .022) for k in range(n)]), [tuple(range(n))[::-1]], 'gold', orient=False)
    for k in range(8):
        a = TAU * k / 8; c, q = math.cos(a), math.sin(a); V = [(2.4 * c - .22 * q, .030, 2.4 * q + .22 * c), (6.5 * c - .22 * q, .030, 6.5 * q + .22 * c), (6.5 * c + .22 * q, .030, 6.5 * q - .22 * c), (2.4 * c + .22 * q, .030, 2.4 * q - .22 * c)]; s.mesh(np.array(V), [(0, 1, 2, 3)], 'gold', orient=False)


@prop(F, 64)
def Waystone(s):
    """The stone in the middle of the works' sigil, 1.6 high: a street hydrant of brass and iron that somebody has left running, gold in its glass. The gem over it is the game's. Gold."""
    mats(s); turned(s, ((.62, 0), (.62, .14), (.44, .22), (.40, .34)), 'iron', n=10, cap1=False); turned(s, ((.36, .34), (.36, .96)), 'gold', n=10, cap0=False, cap1=False); [s.tube([(.40 * math.cos(a), .32, .40 * math.sin(a)), (.40 * math.cos(a), .98, .40 * math.sin(a))], .05, 'brass', n=4) for a in np.arange(5) * TAU / 5]; turned(s, ((.48, .95), (.48, 1.12), (.40, 1.18), (.40, 1.32), (.50, 1.38), (.46, 1.5), (.28, 1.62)), 'brass', n=10); [(s.rings([[(q * (.40 + x), 1.24 + w * math.cos(a), w * math.sin(a)) for a in np.arange(8) * TAU / 8][::q] for x, w in ((0, .12), (.16, .12), (.16, .17), (.24, .17))], 'red', cap1='gold', crease=30)) for q in (-1, 1)]; valve(s, (0, 1.26, .52), .20)


@prop(F, 48, n=4, ground=None)
def Flat(s, i):
    """Let into the works' floor, nothing over 6 cm: 0 a manhole cover with a jellyfish cast on it, gold showing in its slots; 1 a grating over a run of gold; 2 a spill of gold, and the prints of the boots that ran through it; 3 a star of coloured tile. Gold."""
    mats(s); r = np.random.default_rng(80 + i); flat = lambda P, y, m: s.mesh(np.array([(x, y, z) for x, z in P]), [tuple(range(len(P)))], m, orient=False) if sum(P[k][0] * P[(k + 1) % len(P)][1] - P[(k + 1) % len(P)][0] * P[k][1] for k in range(len(P))) < 0 else s.mesh(np.array([(x, y, z) for x, z in P]), [tuple(range(len(P)))[::-1]], m, orient=False)
    C = lambda q, n, e=0., x=0, z=0: [(x + q * math.cos(TAU * k / n + e), z + q * math.sin(TAU * k / n + e)) for k in range(n)]
    if i == 0:
        s.rings([ring(q, y, 14) for q, y in ((1.22, .004), (1.18, .050), (.98, .050), (.96, .026))], 'brass', cap0=False, cap1=False, crease=30); flat(C(.97, 14), .026, 'iron'); [flat([(.86 * math.cos(a - .16), .86 * math.sin(a - .16)), (.86 * math.cos(a + .16), .86 * math.sin(a + .16)), (.72 * math.cos(a + .16), .72 * math.sin(a + .16)), (.72 * math.cos(a - .16), .72 * math.sin(a - .16))], .030, 'gold') for a in np.arange(8) * TAU / 8]
        s.rings([[(q * .52 * math.cos(a), y, .05 + q * .46 * max(0, math.sin(a))) for a in np.linspace(0, math.pi, 9)] for q, y in ((1, .028), (.9, .052))], 'brass', cap0=False, crease=20); [flat([(x - .05, .04), (x + .05, .04), (x + .05 + .06 * q, -.25), (x + .01 - .04 * q, -.55 + .1 * abs(q)), (x - .05 + .06 * q, -.25)], .046, 'brass') for q, x in zip((-1, 1, -1, 1, 0), (-.40, -.20, 0, .20, .40))]
    elif i == 1:
        quad(s, (-.62, .014, 2.4), (.62, .014, 2.4), (.62, .014, -2.4), (-.62, .014, -2.4), 'gold'); [s.box((q * .70, .026, 0), (.16, .044, 5.1), 'brass') for q in (-1, 1)]; [s.box((0, .026, q * 2.47), (1.4, .044, .16), 'brass') for q in (-1, 1)]; [s.box((0, .034, z), (1.26, .026, .10), 'iron') for z in np.arange(-2.2, 2.3, .4)]; s.box((0, .030, 0), (.10, .03, 4.8), 'iron')
    elif i == 2:
        blob = lambda x, z, q, n: [(x + q * w * math.cos(TAU * k / n), z + q * w * .8 * math.sin(TAU * k / n)) for k, w in enumerate(r.uniform(.72, 1.15, n))]; flat(blob(0, -1.2, 1.35, 12), .014, 'gold'); flat(blob(1.5, -.6, .42, 8), .014, 'gold'); flat(blob(-1.2, -2.2, .30, 7), .014, 'gold')
        for k in range(6):
            x, z = .16 * (1 if k % 2 else -1) + .05 * k, .15 + .62 * k; w = .095 - .008 * k; flat([(x - w, z), (x + w, z), (x + w * 1.1, z + .20), (x, z + .30), (x - w * 1.1, z + .20)], .014, 'gold'); flat([(x - w * .8, z - .16), (x + w * .8, z - .16), (x + w * .8, z - .05), (x - w * .8, z - .05)], .014, 'gold')
    else:
        [flat([C(2.1, 16)[k], C(2.1, 16)[(k + 1) % 16], C(1.86, 16)[(k + 1) % 16], C(1.86, 16)[k]], .018, ('brass', 'patina')[k % 2]) for k in range(16)]
        for k in range(8):
            a = TAU * k / 8; P = lambda q, e: (q * math.cos(a + e), q * math.sin(a + e)); flat([(0, 0), P(.72, -TAU / 16), P(1.78, 0)], .018, 'page' if k % 2 else 'patina'); flat([(0, 0), P(1.78, 0), P(.72, TAU / 16)], .018, 'brass' if k % 2 else 'red'); flat([P(.72, TAU / 16), P(1.78, 0), P(1.80, TAU / 16)], .016, 'black'); flat([P(1.80, TAU / 16), P(1.78, TAU / 8), P(.72, TAU / 16)], .016, 'black')
        flat(C(.34, 8, .39), .024, 'gold')
