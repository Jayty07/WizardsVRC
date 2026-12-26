"""The Golden Seam Casino from outside, and its roof (family Casino): the canopy over the door, the face it shows the city, the great peacock in lights, the birdcage lift, and what stands on the roof where the Marshal waits. See props_casino.py."""
import math

import numpy as np

from props import prop
from props_bigdig import lining
from props_casino import F, TAU, WALL, arch, bulb, bulbs, coins, fan, feather, flat, frame, mats, ring, shaded, stool, tube, turned
from props_casino2 import disc, hoop, peacock
from props_town import quad
from psxkit.sculpt import bend, lerp, vec


def shape_box(s, w0, w1, y0, y1, d0, d1, m, z=0.0, **k):
    s.rings([[(a * w, y, z + b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((y0, w0, d0), (y1, w1, d1))], m, **{**dict(crease=20), **k})


def around(s, w, n=4):
    """The four sides of something square, one after another: +z at the face, w out from the middle."""
    for k in range(n):
        with s.at((0, 0, 0), (0, 360 * k / n, 0)):
            with s.at((0, 0, w)):
                yield k


def pane(s, x, y, w, h, z=.06, m='bulb', far=False):
    """A tall window with a round head, lit, in a gilt frame (far: seen from a street away, so only its shapes)."""
    if far:
        flat(s, arch(w * 1.28, h + w * .16, 4, x, y - .02), z - .03, 'gilt'); flat(s, arch(w, h, 4, x, y), z, m); quad(s, (x - w * .05, y, z + .03), (x + w * .05, y, z + .03), (x + w * .05, y + h * .9, z + .03), (x - w * .05, y + h * .9, z + .03), 'gilt'); return
    O = arch(w, h, 6, x, y); flat(s, O, z, m); frame(s, O, w * .12, z - .02, w * .10); s.box((x, y + h * .48, z + .02), (w * .07, h * .92, .04), 'gilt'); s.box((x, y - .10, z + .08), (w * 1.35, .20, .30), 'gilt')


@prop(F, 48, n=2, ground=None)
def Canopy(s, i):
    """Over the way in from outside, 8 m of it, y 0 its underside (hang it 6.4 up), from the wall at z 0 out to +z: gilt, coffered and lit from under, neon along its lip, feathers in lights on top; 1 with a board in the middle for a sign (6.6 x 1.7, its middle 1.65 up, 2.72 out). Bulb, Neon, Neon2, @Lacquer."""
    mats(s); s.rings([[(x, y, z) for y, z in ((0, 0), (0, 2.6), (.16, 2.8), (.62, 2.8), (.74, 2.6), (.74, 0))] for x in (-4, 4)], 'gilt', cap0=True, cap1=True, crease=20); [(flat3d(s, x, z), s.blob((x, -.04, z), (.16, .10, .16), 'bulb', n=6, k=3)) for x in (-3, -1, 1, 3) for z in (.7, 1.9)]
    tube(s, [(-4, .18, 2.86), (4, .18, 2.86)], 'neon', .06); tube(s, [(-4, .60, 2.86), (4, .60, 2.86)], 'neon2', .06); bulbs(s, (-3.7, .39), (3.7, .39), 11, 2.80, .11); [s.tube([(q * 3.6, .7, 2.3), (q * 3.6, 3.0, .05)], .06, 'iron', n=4) for q in (-1, 1)]
    if i:
        s.box((0, 1.65, 2.55), (6.8, 1.9, .24), 'tlacq'); frame(s, [(-3.3, .85), (-3.3, 2.45), (3.3, 2.45), (3.3, .85)], .16, 2.66, .14, shut=True); bulbs(s, (-3.38, 2.55), (3.38, 2.55), 15, 2.74, .08); bulbs(s, (-3.38, .77), (3.38, .77), 15, 2.74, .08); fan(s, 0, 2.6, 9, 2.4, .62, 76, 2.3, True)
    else:
        [fan(s, x, .74, 5, 1.5, .42, 66, 2.2, True) for x in (-2, 2)]


@prop(F, 48, ground=None)
def Doorway(s):
    """The way in, 8 m of it, standing across the gap in the wall and looking both ways: an arch 6.2 wide and 6 high between gilt piers, damask over it, bulbs round it, curtains tied back in it. 10 high, 1.8 deep. @Wall, Lacquer; Bulb, Neon."""
    mats(s); O = arch(6.2, 6.0, 10); lining(s, [[(x, y, z) for x, y in O] for z in (.9, -.9)], 'gilt', lambda p: (0, 2.5, p[2]))
    for k in range(2):
        with s.at((0, 0, 0), (0, 180 * k, 0)):
            [quad(s, *(((q * 3.1, 0, .9), (q * 4, 0, .9), (q * 4, 8.4, .9), (q * 3.1, 8.4, .9))[::q]), 'twall') for q in (-1, 1)]
            for (x0, y0), (x1, y1) in zip(O[:-1], O[1:]):
                if x1 - x0 > 1e-6:
                    quad(s, (x0, y0, .9), (x1, y1, .9), (x1, 8.4, .9), (x0, 8.4, .9), 'twall')
            frame(s, O, .46, .88, .24); [bulb(s, (3.32) * -math.cos(a), 2.9 + 3.32 * math.sin(a), 1.10, .11, ('bulb', 'neon')[j % 2]) for j, a in enumerate(np.linspace(.06, math.pi - .06, 13))]; s.rings([[(x, y, z) for y, z in ((8.3, .88), (8.3, 1.14), (8.6, 1.38), (8.8, 1.38), (8.9, 1.24), (9.45, 1.24), (9.55, 1.52), (9.85, 1.64), (10, 1.64), (10, 0))] for x in (-4, 4)], 'gilt', cap0=False, cap1=False, crease=20); fan(s, 0, 6.55, 7, 1.7, .48, 74, 1.06)
            [s.rings([[(q * (4 - w), y, z) for w, z in ((0, .85), (0, 1.5), (.45, 1.5), (.62, 1.3), (.62, .85))][::q] for y in (0, 8.3)], 'lacq', cap0=False, crease=24) for q in (-1, 1)]
    for q in (-1, 1):
        s.rings([[(q * (3.1 - u * w), y, .30 * math.cos(j * math.pi)) for j, u in enumerate((0, .25, .5, .75, 1))] for y, w in ((5.4, 1.5), (3.2, .8), (2.4, .45), (.1, .9))], 'velvet', cap0=False, cap1=False, closed=False, crease=40); s.rings([[(q * (3.1 - u * w), y, .30 * math.cos(j * math.pi) - .02) for j, u in enumerate((1, .75, .5, .25, 0))] for y, w in ((5.4, 1.5), (3.2, .8), (2.4, .45), (.1, .9))], 'velvet', cap0=False, cap1=False, closed=False, crease=40)


def flat3d(s, x, z):
    quad(s, (x - .8, -.012, z - .5), (x + .8, -.012, z - .5), (x + .8, -.012, z + .5), (x - .8, -.012, z + .5), 'tlacq')


@prop(F, 48, n=2, ground=None)
def Front(s, i):
    """8 m of the casino's face to the city, 30 high, standing on y 0 and looking along +z, with a plain back: 0 three storeys of tall lit windows between gilt piers; 1 the same with a private box and its curtains halfway up. @Wall, Lacquer; Bulb, Neon, Neon2."""
    mats(s); quad(s, (-4, 0, 1), (4, 0, 1), (4, 30, 1), (-4, 30, 1), 'twall'); quad(s, (4, 0, -1), (-4, 0, -1), (-4, 30, -1), (4, 30, -1), 'twall'); shape_box(s, 4, 4, 0, 5.0, .5, .5, 'tlacq', 1.2, cap0=False); O = arch(4.6, 4.2, 8, 0, .3); flat(s, O, 1.74, 'bulb'); frame(s, O, .4, 1.7, .3); [s.box((x, 2.2, 1.78), (.14, 3.9, .08), 'gilt') for x in (-1.15, 0, 1.15)]
    s.rings([[(x, y, z) for y, z in ((5.0, .9), (5.0, 1.9), (5.4, 2.2), (5.9, 2.2), (6.1, 1.7), (6.1, .9))] for x in (-4, 4)], 'gilt', cap0=False, cap1=False, crease=20); tube(s, [(-4, 5.62, 2.26), (4, 5.62, 2.26)], 'neon', .09)
    with s.at((0, 0, 1.0)):
        for y in (7.4, 14.0, 20.6):
            if i and y == 14.0:
                continue
            [pane(s, x, y, 1.7, 5.0, .08) for x in (-1.35, 1.35)]; fan(s, 0, y + 5.3, 3, .95, .34, 40, .12)
        if i:
            flat(s, [(-2.4, 14), (2.4, 14), (2.4, 19), (-2.4, 19)], .06, 'bulb'); frame(s, [(-2.4, 14), (-2.4, 19), (2.4, 19), (2.4, 14)], .3, .06, .24); [s.rings([[(q * (2.4 - u * w), y, .3 + .15 * (k % 2)) for k, u in enumerate((0, .33, .66, 1))] for y, w in ((19, 1.7), (16.5, .9), (15.6, .6), (14, 1.0))], 'velvet', cap0=False, cap1=False, closed=False, crease=40) for q in (-1, 1)]; A = np.linspace(0, math.pi, 8); s.rings([[(-2.7 * u * math.cos(a), y, 1.5 * u * math.sin(a)) for a in A] for u, y in ((.3, 12.5), (.95, 13.6), (1, 14.0), (.94, 14.9), (1, 15.1), (.85, 15.1))], 'velvet', cap0=False, cap1=False, crease=30); s.tube([(-2.72 * math.cos(a), 15.08, 1.52 * math.sin(a)) for a in A], .10, 'gilt', n=4); s.tube([(-2.72 * math.cos(a), 14.0, 1.52 * math.sin(a)) for a in A], .10, 'gilt', n=4)
    [s.rings([[(q * (4 - w), y, z) for w, z in ((0, .9), (0, d), (.7, d), (.7, .9))][::q] for y, d in ((6.0, 1.9), (27.0, 1.7))], 'gilt', cap0=False, cap1=False, crease=20) for q in (-1, 1)]; s.rings([[(x, y, z) for y, z in ((27.0, .9), (27.0, 1.9), (27.8, 2.4), (28.2, 2.4), (28.3, 2.0), (29.3, 2.0), (29.5, 2.5), (30, 2.6), (30, -1.4), (29.4, -1.2), (29.2, -.95))] for x in (-4, 4)], 'gilt', cap0=False, cap1=False, crease=20); bulbs(s, (-3.6, 28.8), (3.6, 28.8), 9, 2.0, .20)
    fan(s, 0, 30.0, 7, 3.0, .85, 72, 1.6, True)
    with s.at((0, 0, -1.0), (0, 180, 0)):           # what the gaming floor sees of it, over its own wall
        [pane(s, x, y, 1.7, 4.9, .06, far=True) for x in (-1.35, 1.35) for y in (13.6, 20.4)]; [s.box((q * 3.85, 19.5, .12), (.5, 17.5, .5), 'gilt') for q in (-1, 1)]; s.rings([[(x, y, z) for y, z in ((12.0, -.05), (12.0, .35), (12.5, .55), (12.9, .35), (12.9, -.05))] for x in (-4, 4)], 'gilt', cap0=False, cap1=False, crease=20); s.rings([[(x, y, z) for y, z in ((27.2, -.05), (27.2, .4), (27.8, .8), (28.3, .8), (28.3, -.05))] for x in (-4, 4)], 'gilt', cap0=False, cap1=False, crease=20); tube(s, [(-4, 12.6, .62), (4, 12.6, .62)], 'neon2', .09); tube(s, [(-4, 28.05, .88), (4, 28.05, .88)], 'neon', .09); fan(s, 0, 18.7, 3, .95, .34, 40, .10); fan(s, 0, 25.5, 3, .95, .34, 40, .10)


@prop(F, 48, ground=None)
def Skyscraper(s):
    """The casino's tower: 14 across at the foot, three stages, lit windows up every side, neon round every step, an onion dome with a lantern and a spire; 86 high. @Wall, Lacquer; Bulb, Neon, Neon2."""
    mats(s)
    for w, y0, y1, n in ((7.0, 0, 27, 3), (5.4, 27, 46, 2), (3.9, 46, 59, 2)):
        shape_box(s, w, w * .97, y0, y1, w, w * .97, 'twall', cap0=False, cap1='tlacq'); [s.rings([[(a * w * .99 + e * .55, y, b * w * .99 + f * .55) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y in (y0, y1)], 'gilt', cap0=False, crease=20) for a in (-1, 1) for b in (-1, 1)]; s.rings([[(a * u, y, b * u) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for u, y in ((w, y1 - .3), (w + 1.0, y1 + .3), (w + 1.0, y1 + 1.0), (w + .2, y1 + 1.3))], 'gilt', cap0=False, crease=20); k = int((y1 - y0) // 6.5)
        for q in around(s, w):
            [pane(s, (j - (n - 1) / 2) * w * 1.9 / n, y0 + 1.6 + 6.4 * r, w * .9 / n, 4.4, .12, far=True) for j in range(n) for r in range(k)]; tube(s, [(-w - 1.1, y1 + .65, 1.12), (w + 1.1, y1 + .65, 1.12)], ('neon', 'neon2')[(n + q) % 2], .13)
            with s.at((0, y1 + 1.0, .5), (0, 0, 0), 1.6):
                fan(s, 0, 0, 5, w * .42, w * .13, 64, 0, True)
    turned(s, ((3.4, 60), (3.4, 62.5), (4.2, 63), (4.2, 63.6)), 'gilt', n=12, cap0=False); [s.box((3.45 * math.cos(a), 61.3, 3.45 * math.sin(a)), (.12, 1.6, 1.0), 'bulb', rot=(0, -math.degrees(a), 0)) for a in np.arange(12) * TAU / 12 + TAU / 24]; turned(s, ((3.6, 63.6), (4.9, 65.6), (4.7, 67.6), (3.2, 70.0), (1.3, 72.0), (.9, 73.2)), 'gilt', n=12, cap0=False); [s.tube([(q * math.cos(a), y, q * math.sin(a)) for q, y in ((3.7, 63.6), (5.0, 65.6), (4.8, 67.6), (3.3, 70.0), (1.4, 72.0))], .13, ('neon', 'neon2')[k % 2], n=4) for k, a in enumerate(np.arange(8) * TAU / 8)]; turned(s, ((1.2, 73.0), (1.2, 73.4), (.8, 73.6), (.8, 75.4), (1.2, 75.7), (.5, 77), (.15, 80), (.04, 86)), 'gilt', n=9); [s.box((.82 * math.cos(a), 74.5, .82 * math.sin(a)), (.08, 1.4, .36), 'bulb', rot=(0, -math.degrees(a), 0)) for a in np.arange(6) * TAU / 6]; s.blob((0, 80, 0), .7, 'neon', n=8, k=5)


@prop(F, 64, ground=None)
def Bird(s):
    """The great peacock in lights: thirteen feathers fanned 38 m across and 22 high, every eye a lamp and outlined in neon, the bird itself before them, 12 m to its crown. Feet at the origin, looking along +z; seen from behind too. Bulb, Neon, Neon2."""
    mats(s); A = np.linspace(-84, 84, 13); turned(s, ((3.4, 0), (3.4, .7), (2.9, 1.0), (2.9, 1.5)), 'gilt', n=14, z=1.2)
    for j in sorted(range(13), key=lambda j: -abs(A[j])):
        L = 20.5 - 2.5 * (abs(A[j]) / 84) ** 2
        with s.at((0, 1.6, -.6 + .45 * (j % 2) + .055 * (j // 2 % 3)), (0, 0, 0), L):          # (no two feathers in one plane, before or behind)
            feather(s, (0, 0), A[j], 1, .235, 0, True, eye=('bulb', 'neon2', 'neon')[j % 3])
        a = math.radians(A[j]); d, n = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a)); O = [(d[0] * (L * (1 - .235 * .62) + 2.35 * math.cos(b)) + n[0] * 1.95 * math.sin(b), 1.6 + d[1] * (L * (1 - .235 * .62) + 2.35 * math.cos(b)) + n[1] * 1.95 * math.sin(b), .75 + .45 * (j % 2)) for b in np.arange(9) * TAU / 9]; tube(s, O, ('neon', 'neon2')[j % 2], .13, True); s.tube([(d[0] * q, 1.6 + d[1] * q, .3 + .45 * (j % 2)) for q in (2, L * .72)], .10, 'bulb' if j % 2 else 'gilt', n=4)
    peacock(s, (0, 1.5, 1.6), 3.7, 0, .7, False)


@prop(F, 32, ground=None)
def Board(s):
    """A board for the casino's name, 30 x 5.4, its middle at the origin, facing +z, bulbs all round; behind it a scaffold and a stage (its top at 2.9) for the great bird to stand on. @Lacquer; Bulb, Neon."""
    mats(s); s.box((0, 0, 0), (30, 5.4, .5), 'tlacq'); frame(s, [(-14.6, -2.3), (-14.6, 2.3), (14.6, 2.3), (14.6, -2.3)], .5, .25, .4, shut=True); [bulbs(s, (-14.9, q * 2.55), (14.9, q * 2.55), 25, .60, .17, ('bulb', 'neon')) for q in (-1, 1)]; [bulbs(s, (q * 14.85, -1.6), (q * 14.85, 1.6), 4, .60, .17) for q in (-1, 1)]; s.box((0, 2.72, -2.6), (10, .36, 5.0), 'gilt'); [s.tube([(x, -2.9, z), (x, 2.6, z)], .16, 'iron', n=5) for x in (-4.6, 4.6) for z in (-.6, -4.8)]; [s.tube([(x * a, -2.7, z), (x * -a, 2.5, z)], .09, 'iron', n=4) for x in (4.6,) for a in (-1, 1) for z in (-.6, -4.8)]; [s.tube([(x, -2.7, -.6), (x, 2.5, -4.8)], .09, 'iron', n=4) for x in (-4.6, 4.6)]; [s.tube([(x, 1.6, -.2), (x, -2.7, -2.4)], .10, 'iron', n=4) for x in (-13, -9, 9, 13)]


@prop(F, 48, ground=None)
def Buttress(s):
    """The rock the tower stands on: 22 across at the top (y 0), wider and craggier below, 1 deep for every 1 of its height (stretched down from a height of 50 m). @Rock."""
    mats(s); r = np.random.default_rng(5); n = 13; R = [[((q + r.uniform(-1.6, 1.6) * e) * math.cos(TAU * k / n), y + r.uniform(-1.5, 1.5) * e, (q + r.uniform(-1.6, 1.6) * e) * math.sin(TAU * k / n)) for k in range(n)] for q, y, e in ((13.5, -50, 0), (13.8, -41, 1), (11.6, -33, 1), (13.0, -25, 1), (10.8, -16, 1), (12.4, -8, 1), (11.4, -2.4, .6), (10.6, 0, 0))]; s.rings(R, 'trock', cap0=False, crease=20)


@prop(F, 48)
def Search(s):
    """A searchlight on a gilt drum, 1.9 across and 2 high, its glass tipped up and out along +z. Bulb."""
    mats(s); turned(s, ((.95, 0), (.95, .22), (.70, .34), (.62, .62), (.80, .72)), 'gilt', n=12); [s.box((q * .78, 1.05, 0), (.12, .8, .34), 'gilt') for q in (-1, 1)]
    with s.at((0, 1.25, 0), (-62, 0, 0)):
        s.rings([[(q * math.cos(TAU * k / 12), q * math.sin(TAU * k / 12), z) for k in range(12)] for q, z in ((.25, -.72), (.55, -.55), (.64, .30), (.74, .36), (.74, .50), (.62, .50))], 'iron', cap1='bulb', crease=30)


@prop(F, 48)
def Cage(s):
    """The lift to the roof: a gilt birdcage, 3.2 across and 6 high, open at the front (+z), a carpet and a perch in it, feathers round its crown. @Carpet; Bulb, Neon, Neon2."""
    mats(s); turned(s, ((1.75, 0), (1.75, .12), (1.62, .18)), 'gilt', n=16, cap1='tcarpet'); n = 20
    for k in range(n):
        a = TAU * (k + .5) / n
        if abs((math.degrees(a) - 90 + 180) % 360 - 180) < 38:
            continue
        s.tube([(1.6 * math.cos(a), .15, 1.6 * math.sin(a)), (1.6 * math.cos(a), 3.2, 1.6 * math.sin(a))], .032, 'gilt', n=4)
    [s.tube([(q * math.cos(a), y, q * math.sin(a)) for q, y in ((1.6, 3.2), (1.5, 3.9), (1.15, 4.5), (.6, 4.9), (.2, 5.05))], .035, 'gilt', n=4) for a in np.arange(12) * TAU / 12]; B = [TAU * k / 24 for k in range(24)]; [s.ringtube((0, y, 0), 1.62, .06, 'gilt', n=20, k=4, rot=(90, 0, 0)) for y in (3.2, 3.42)]; s.tube([(1.62 * math.cos(b), 1.05, 1.62 * math.sin(b)) for b in np.radians(np.linspace(130, 410, 14))], .055, 'gilt', n=4); [s.blob((1.64 * math.cos(b), 3.31, 1.64 * math.sin(b)), .07, 'bulb', n=5, k=3) for b in B[::2]]; turned(s, ((.24, 5.0), (.34, 5.15), (.12, 5.4), (.16, 5.6), (.04, 5.95)), 'gilt', n=8)
    [s.tube([(q * 1.02, .16, 1.24), (q * 1.02, 2.6, 1.24), (q * .6, 3.05, 1.45), (0, 3.2, 1.6)], .06, 'gilt', n=5) for q in (-1, 1)]; fan(s, 0, 3.35, 5, 1.0, .30, 62, 1.60, True); s.tube([(-.9, 2.5, -.4), (.9, 2.5, -.4)], .05, 'wood', n=5); [s.tube([(q * .8, 2.5, -.4), (q * .25, 4.7, -.1)], .02, 'gilt', n=3) for q in (-1, 1)]; s.blob((0, 4.35, 0), .20, 'bulb', n=7, k=5); s.tube([(0, 4.5, 0), (0, 5.0, 0)], .025, 'gilt', n=3); s.box((1.15, 1.2, -1.0), (.22, .42, .10), 'lacq', rot=(0, -45, 0)); s.box((1.10, 1.26, -.94), (.10, .10, .08), 'neon', rot=(0, -45, 0)); s.tube([(0, 5.9, 0), (0, 14, 0)], .05, 'iron', n=4)


# ------------------------------------------------------------------ the roof
@prop(F, 48, ground=None)
def Rail(s):
    """8 m of the roof's parapet, along x, the drop on its +z side: velvet between gilt balusters, a padded top, a bulb on every post. 1.4 high. @Pad; Bulb, Neon."""
    mats(s); shape_box(s, 4, 4, 0, .30, .42, .42, 'tlacq'); shape_box(s, 4, 4, .30, 1.05, .22, .22, 'tpad', cap0=False); s.tube([(-4, 1.12, 0), (4, 1.12, 0)], .16, 'hide', n=6)
    for k in range(4):                                      # (the last one's the next length's first)
        x = -4 + 2 * k; s.rings([[(x + a * w, y, b * .34) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .20), (1.25, .16), (1.32, .24), (1.42, .24))], 'gilt', cap0=False, crease=20); s.blob((x, 1.60, 0), .17, ('bulb', 'neon')[k % 2], n=7, k=5)
    [(fan(s, x, .36, 3, .66, .24, 44, .24), ) for x in (-3, -1, 1, 3)]; tube(s, [(-4, .18, .46), (4, .18, .46)], 'neon', .05)
    with s.at((0, 0, 0), (0, 180, 0)):
        [fan(s, x, .36, 3, .66, .24, 44, .24) for x in (-3, -1, 1, 3)]


@prop(F, 48)
def Corner(s):
    """The roof's corner posts: a gilt pineapple of a lamp on a lacquer block drawn in at the waist, a fan of peacock's feathers up behind it, 3.9 high. @Lacquer; Bulb."""
    mats(s); Q = lambda y, w, p=.60: [(a * w, y, b * w) for a, b in ((-1, -p), (-p, -1), (p, -1), (1, -p), (1, p), (p, 1), (-p, 1), (-1, p))]; s.rings([Q(y, w) for y, w in ((0, .84), (.16, .84), (.24, .70), (.62, .54), (1.05, .56), (1.38, .72), (1.46, .72))], 'tlacq', cap0=False, crease=26); s.rings([Q(y, w) for y, w in ((1.44, .74), (1.50, .88), (1.64, .88), (1.70, .70))], 'gilt', crease=22); s.rings([Q(y, w) for y, w in ((.72, .55), (.74, .62), (.86, .62), (.88, .55))], 'gilt', cap0=False, cap1=False, crease=22)
    for a in np.arange(4) * TAU / 4 + TAU / 8: d = np.array([math.cos(a), 0, math.sin(a)]); s.tube([d * .80 + (0, .34, 0), d * 1.02 + (0, .20, 0), d * 1.06 + (0, .04, 0), d * 1.20 + (0, .04, 0)], [.10, .12, .10, .03], 'gilt', n=5)
    turned(s, ((.30, 1.68), (.24, 1.85), (.52, 2.15), (.58, 2.5), (.44, 2.9), (.20, 3.1)), 'bulb', n=9); [s.tube([(.55 * math.cos(a), 2.1, .55 * math.sin(a)), (.61 * math.cos(a + .35), 2.5, .61 * math.sin(a + .35)), (.40 * math.cos(a + .8), 2.95, .40 * math.sin(a + .8))], .035, 'gilt', n=3) for a in np.arange(6) * TAU / 6]; [s.spike((.12 * math.cos(a), 3.05, .12 * math.sin(a)), (.34 * math.cos(a), 3.45, .34 * math.sin(a)), .09, 'gilt', n=4) for a in np.arange(5) * TAU / 5]
    for k in range(5):          # the feathers
        with s.at((0, 1.66, .52), (14, 0, (k - 2) * 24)):
            l = 1.9 - .16 * abs(k - 2); s.tube([(0, 0, 0), (0, l * .8, .02)], [.035, .02], 'gilt', n=3); s.slab([(0, l * .52), (.15, l * .66), (.20, l * .82), (.13, l * .95), (0, l), (-.13, l * .95), (-.20, l * .82), (-.15, l * .66)], .05, 'pea', c=(0, 0, .02), bulge=.02, crease=30); s.slab([(.10 * math.cos(a), l * .82 + .10 * math.sin(a)) for a in np.arange(6) * TAU / 6], .13, 'eye', c=(0, 0, .02), crease=20)


@prop(F, 48, n=3, ground=None)
def Tier(s, i):
    """The building falling away below the roof's edge, 8 m of it along x, looking along +z; y 0 its top, 14 deep: 0 lacquer and lit windows, 1 gilt ribs and a long box, 2 velvet-red with a neon wave. A ledge behind it 6 m deep. @Wall, Lacquer; Bulb, Neon, Neon2."""
    mats(s); quad(s, (-4, 0, 0), (4, 0, 0), (4, 0, -6), (-4, 0, -6), 'tlacq'); quad(s, (-4, -14, 0), (4, -14, 0), (4, 0, 0), (-4, 0, 0), ('tlacq', 'twall', 'twall')[i]); s.rings([[(x, y, z) for y, z in ((-1.3, 0), (-1.2, .3), (-.6, .8), (-.1, .8), (.15, .5), (.15, -.1))] for x in (-4, 4)], 'gilt', cap0=False, cap1=False, crease=20); tube(s, [(-4, -.35, .86), (4, -.35, .86)], ('neon', 'neon2', 'neon')[i], .10)
    if i == 0:
        [pane(s, x, y, 1.6, 4.0, .08, far=True) for x in (-2.4, 0, 2.4) for y in (-6.6, -12.6)]
    elif i == 1:
        [s.box((x, -7.6, .2), (.5, 12.8, .6), 'gilt') for x in (-4, -1.33, 1.33, 4)]; [pane(s, x, -7.5, 1.5, 5.2, .08, far=True) for x in (-2.66, 0, 2.66)]; fan(s, 0, -13.4, 7, 4.2, 1.0, 72, .10)
    else:
        [tube(s, [(x, y + .8 * math.sin(x * 1.57), .16) for x in np.linspace(-4, 4, 13)], m, .10) for y, m in ((-4.2, 'neon2'), (-5.0, 'neon'))]; [pane(s, x, -12.2, 1.9, 4.6, .08, far=True) for x in (-2, 2)]


@prop(F, 64, ground=None)
def Inlay(s):
    """Round the duel's ring on the roof (which is 9.3 m in radius): a roulette wheel's pockets let into the deck, 9.7 to 12.6 m out, gilt either side. 5 cm. @Lacquer; Bulb."""
    mats(s); n = 38; P = lambda q, k, y: (q * math.sin(TAU * k / n), y, q * math.cos(TAU * k / n))
    for k in range(n):
        quad(s, P(9.95, k, .025), P(12.2, k, .025), P(12.2, k + 1, .025), P(9.95, k + 1, .025), 'leaf' if k == 0 else ('red', 'ink')[k % 2]); [quad(s, P(a, k, .045), P(b, k, .045), P(b, k + 1, .045), P(a, k + 1, .045), 'gilt') for a, b in ((9.65, 9.95), (12.2, 12.6))]; quad(s, P(9.95, k - .06, .04), P(12.2, k - .05, .04), P(12.2, k + .05, .04), P(9.95, k + .06, .04), 'gilt'); q = P(11.6, k + .5, .05); k % 2 == 0 and s.blob((q[0], .03, q[2]), (.16, .05, .16), 'bulb', n=5, k=3)


@prop(F, 32, ground=None)
def Plate(s):
    """The roof's deck, 8 x 8: lacquer, a gilt line round it and a feather's eye in the middle. @Lacquer."""
    mats(s); quad(s, (-4, .010, 4), (4, .010, 4), (4, .010, -4), (-4, .010, -4), 'tlacq'); [s.box((a * 3.9, .016, b * 3.9), (7.9 if b else .08, .016, 7.9 if a else .08), 'old') for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    [s.mesh(np.array([(q * w * math.sin(TAU * k / 8), y, q * math.cos(TAU * k / 8)) for k in range(8)]), [tuple(range(8))], m, orient=False) for q, w, y, m in ((1.2, .7, .016, 'old'), (.95, .66, .022, 'pea'), (.5, .7, .028, 'eye'))]


@prop(F, 64, ground=None)
def Penthouse(s):
    """What the Marshal has at his back: the high rollers' rooms on the roof, 26 across, 7 deep (z 0 its face, looking along +z), 9 high: a stair of three steps to double doors, tall windows, columns, an awning of velvet, a parapet for the great bird to stand on. A board over the doors (8 x 1.7, its middle 8.0 up, 1.35 out). @Wall, Pad, Lacquer, Carpet; Bulb, Neon, Neon2."""
    mats(s); shape_box(s, 13, 13, 0, 8.6, 3.5, 3.5, 'twall', -3.5, cap0=False, cap1='tlacq'); shape_box(s, 13.2, 13.2, 0, .9, 3.7, 3.7, 'tlacq', -3.5, cap0=False); s.rings([[(a * u, y, -3.5 + b * (u - 9.5)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for u, y in ((13.0, 7.7), (13.8, 8.3), (13.8, 8.9), (13.4, 9.1), (13.4, 9.6))], 'gilt', cap0=False, cap1='tlacq', crease=20)
    [pane(s, x, 1.6, 1.9, 5.0, .06) for x in (-10.6, -7.6, 7.6, 10.6)]; O = arch(5.0, 6.2, 8); flat(s, O, .10, 'neon'); frame(s, O, .45, .08, .4); [s.box((q * 1.12, 2.1, .22), (2.1, 4.2, .2), 'tpad') for q in (-1, 1)]; s.box((0, 4.3, .26), (4.8, .2, .36), 'gilt'); fan(s, 0, 4.4, 7, 1.7, .46, 76, .16, eyes=('bulb', 'neon2')); [s.box((q * .3, 2.0, .36), (.16, 1.1, .08), 'gilt') for q in (-1, 1)]
    for x in (-12.4, -9.1, -5.4, 5.4, 9.1, 12.4):
        turned(s, ((.52, 0), (.52, .9), (.38, 1.1), (.32, 6.4), (.55, 6.8), (.72, 7.6)), 'gilt', x, .55, 8, cap1=False); s.blob((x, 4.0, .98), .20, 'bulb', n=6, k=4)
    [s.box((0, .13 + .26 * j, 1.35 - .42 * j), (9.0 - 1.2 * j, .26, 2.7 - .84 * j), ('tlacq', 'gilt', 'tlacq')[j]) for j in range(3)]; quad(s, (-1.6, .80, 1.2), (1.6, .80, 1.2), (1.6, .80, .1), (-1.6, .80, .1), 'tcarpet'); [s.rings([[(x0 + (x1 - x0) * k / 6, y - (.22 if k % 2 else 0) * (z > 1), z) for k in range(7)] for y, z in ((7.2, .2), (6.5, 1.5), (6.1, 1.5))], 'velvet', cap0=False, cap1=False, closed=False, crease=30) for x0, x1 in ((-12.0, -6.2), (6.2, 12.0))]
    s.box((0, 8.0, 1.1), (8.4, 1.9, .4), 'tlacq'); frame(s, [(-4.05, 7.2), (-4.05, 8.8), (4.05, 8.8), (4.05, 7.2)], .16, 1.28, .14, shut=True); bulbs(s, (-4.0, 9.02), (4.0, 9.02), 14, 1.34, .10); bulbs(s, (-4.0, 6.98), (4.0, 6.98), 14, 1.34, .10); tube(s, [(-13.7, 8.6, .45), (-4.4, 8.6, .45)], 'neon2', .07); tube(s, [(4.4, 8.6, .45), (13.7, 8.6, .45)], 'neon2', .07)


@prop(F, 48)
def Bottle(s):
    """The roof's water tank, done as a bottle of champagne in a bucket of ice: 4.6 across, 9.4 high. Bulb, Neon2."""
    mats(s); turned(s, ((1.7, 0), (1.7, .2), (1.3, .5), (1.5, .8), (2.1, 3.1), (2.3, 3.3), (2.3, 3.6), (2.0, 3.6), (1.95, 3.2)), 'steel', n=14, cap1='neon2'); [turned(s, ((w, y), (w + .06, y + .1), (w, y + .24)), 'gilt', n=14, cap0=False, cap1=False) for w, y in ((1.62, 1.1), (2.08, 2.8))]; r = np.random.default_rng(8); [s.box((1.35 * math.cos(a) * q, 3.55 + .3 * q, 1.35 * math.sin(a) * q), (.7, .7, .7), 'neon2', rot=tuple(r.uniform(0, 80, 3))) for a, q in ((.3, 1), (1.5, .9), (2.6, 1), (3.9, .95), (5.1, 1))]
    with s.at((0, 2.6, 0), (0, 0, -13)):
        turned(s, ((1.05, 0), (1.05, 3.4), (.80, 4.1), (.42, 4.8), (.36, 5.8), (.46, 5.85), (.46, 6.1), (.34, 6.15), (.34, 6.5), (.20, 6.75)), 'leaf', n=11, cap0=False); turned(s, ((.47, 4.75), (.40, 5.4), (.38, 5.82), (.49, 5.84), (.49, 6.12), (.37, 6.18), (.37, 6.52), (.22, 6.78)), 'coin', n=11, cap0=False); s.rings([[(1.07 * math.cos(a), y, 1.07 * math.sin(a)) for a in np.linspace(.2, math.pi - .2, 7)] for y in (1.5, 3.0)], 'page', cap0=False, cap1=False, closed=False, crease=40)
        with s.at((0, 1.62, 1.09)):
            fan(s, 0, .15, 3, .85, .28, 34, 0)
    [s.tube(bend([(q * 2.15, 2.9, 0), (q * 2.75, 2.7, 0), (q * 2.6, 2.0, 0), (q * 1.95, 2.2, 0)], 4), .10, 'gilt', n=5) for q in (-1, 1)]


@prop(F, 48)
def Vent(s):
    """A cowl on the roof, a gilt goblin's grin cast on the front of it, steam to come out of its mouth: 2 across, 2.6 high. Bulb."""
    mats(s); shape_box(s, 1.0, .85, 0, .6, 1.0, .85, 'iron'); turned(s, ((.62, .6), (.62, 1.4)), 'iron', n=10, cap0=False, cap1=False); s.tube(bend([(0, 1.3, 0), (0, 1.9, .02), (0, 2.15, .35), (0, 2.1, .75)], 5), [.62, .66, .70, .72, .74, .78], 'old', n=10, cap1='void'); [s.box((x, 1.72 + .05 * abs(x) * 4, .98), (.16, .22, .08), 'page', rot=(0, 0, 8 * x)) for x in (-.36, -.12, .12, .36)]; [s.blob((q * .34, 2.52, .74), (.17, .15, .10), 'bulb', n=6, k=4) for q in (-1, 1)]; [s.rings([[(q * (.55 + u), 2.3 + dy * w + .15 * u, .55 - .3 * u + dz) for dy, dz in ((-1, -.05), (1, -.05), (1, .05), (-1, .05))][::q] for u, w in ((0, .14), (.4, .24), (.85, .02))], 'old', crease=20) for q in (-1, 1)]


@prop(F, 48)
def Jackpot(s):
    """A gilt one-armed bandit twice a man's height on a plinth, three crowns on its reels and its tray running over: 3.2 across, 5.4 high. @Lacquer, Bulb, Neon, Neon2."""
    mats(s); shape_box(s, 1.5, 1.4, 0, .7, 1.2, 1.1, 'tlacq'); s.rings([[(a * w, y, -.8 + (d + .8) * b) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, w, d in ((.7, 1.05, .95), (1.7, 1.05, .95), (2.0, .98, .55), (3.6, .98, .50), (3.75, 1.10, .70), (4.4, 1.10, .70), (4.9, .80, .62), (5.1, .40, .50))], 'gilt', crease=20); flat(s, [(.78 * math.cos(b), 4.32 + .48 * math.sin(b)) for b in np.arange(10) * TAU / 10], .74, 'neon'); fan(s, 0, 4.05, 5, .75, .24, 60, .77, eyes=('bulb',)); quad(s, (-.82, 2.15, .60), (.82, 2.15, .60), (.82, 3.4, .56), (-.82, 3.4, .56), 'bulb')
    for x in (-.52, 0, .52):
        quad(s, (x - .22, 2.3, .625), (x + .22, 2.3, .625), (x + .22, 3.25, .595), (x - .22, 3.25, .595), 'page'); flat(s, [(x - .15, 2.6), (x + .15, 2.6), (x + .18, 2.98), (x + .07, 2.80), (x, 3.02), (x - .07, 2.80), (x - .18, 2.98)], .64, 'coin')
    s.box((0, 1.45, 1.15), (1.6, .16, .6), 'old'); s.blob((0, 1.58, 1.15), (.72, .28, .28), 'coin', n=9, k=4); [turned(s, ((.14, y), (.14, y + .05)), 'coin', x, z, 7) for x, z, y in ((.9, 1.5, 0), (1.2, 1.1, 0), (.4, 1.6, 0), (-.7, 1.55, 0), (-.1, 1.75, 0), (1.0, .9, .72))]; s.tube([(1.0, 2.3, 0), (1.4, 2.4, .05), (1.45, 3.7, -.1)], .09, 'steel', n=6); s.blob((1.45, 3.9, -.12), .22, 'red', n=8, k=5)
