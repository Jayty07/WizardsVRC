"""The Golden Seam Casino, what stands and hangs in it (family Casino): the peacock and its wheel of fortune, the vault, chandeliers and strings of bulbs, tables, islands of slot machines, a fountain of coins, giant dice, a house of cards. See props_casino.py."""
import math

import numpy as np

from props import prop
from props_bigdig import lining
from props_casino import F, TAU, WALL, arch, bulb, bulbs, coins, fan, feather, flat, frame, mats, ring, shaded, stool, tube, turned
from props_town import quad
from psxkit.sculpt import bend, lerp, vec


def disc(s, c, r, m, n=12, d=.06, cap=None):
    """Something round, facing +z."""
    x, y, z = c; s.rings([[(x + r * math.cos(TAU * k / n), y + r * math.sin(TAU * k / n), zz) for k in range(n)] for zz in (z, z + d)], m, cap0=False, cap1=cap or m, crease=30)


def hoop(s, c, r0, r1, m, n=20, d=.2):
    """A flat ring, facing +z: r0 its hole."""
    x, y, z = c; s.rings([[(x + r * math.cos(TAU * k / n), y + r * math.sin(TAU * k / n), zz) for k in range(n)] for r, zz in ((r1, z), (r1, z + d * .6), ((r0 + r1) / 2, z + d), (r0, z + d * .6), (r0, z))], m, cap0=False, cap1=False, crease=28)


def peacock(s, p, k=1.0, turn=0, wings=.25, train=True):
    """The casino's bird, gilt breast and blue neck, a crown of lights on its head: 3 high at k = 1, feet at p, looking along +z. wings: how far they're held out; train: its tail trailing behind."""
    with s.at(p, (0, turn, 0), k):
        s.rings([[(w * math.cos(a), y + h * math.sin(a), z) for a in np.arange(9) * TAU / 9] for z, y, w, h in ((-.72, 1.18, .10, .12), (-.45, 1.20, .30, .30), (0, 1.16, .42, .44), (.35, 1.22, .38, .44), (.58, 1.38, .20, .26))], 'gilt', cap0=False, crease=40)
        s.tube(bend([(0, 1.30, .38), (0, 1.72, .72), (0, 2.12, .60), (0, 2.46, .50), (0, 2.66, .58)], 6), [.36, .29, .22, .17, .14, .13, .15], 'pea', n=8); s.blob((0, 2.70, .62), (.17, .17, .21), 'pea', n=8, k=5); s.rings([[(q * w, 2.68 + y, z) for q, y in ((-1, 0), (0, h), (1, 0), (0, -h * .8))] for z, w, h in ((.78, .08, .08), (1.04, .012, .012))], 'gilt', cap0=False, crease=20)
        for q in (-1, 1):
            s.blob((q * .13, 2.74, .70), (.055, .075, .075), 'page', n=6, k=4); s.blob((q * .165, 2.74, .725), (.03, .045, .045), 'ink', n=5, k=3)
            for j, (a, L) in enumerate(((78, .95), (58, 1.10), (38, 1.05), (20, .85))):          # a wing: four long feathers from the shoulder
                with s.at((q * .36, 1.38, -.05 - .05 * j), (0, q * (62 - 50 * wings), 0)):
                    feather(s, (0, 0), q * (a + 24 * (1 - wings) * (j < 2)), L, .34, 0, True, eye=('neon2', 'bulb')[j % 2], vane='gilt', quill='old')
            s.tube([(q * .16, .86, .10), (q * .18, .42, .04), (q * .18, .06, .12)], .045, 'old', n=5); [s.tube([(q * .18, .06, .10), (q * .18 + a * .13, .03, .34 - abs(a) * .1)], [.04, .02], 'old', n=4) for a in (-1, 0, 1)]
        for j, a in enumerate((-.5, -.25, 0, .25, .5)):
            s.tube([(0, 2.84, .58), (.42 * a, 3.06 - .12 * abs(a), .50)], .014, 'gilt', n=3); s.blob((.46 * a, 3.09 - .12 * abs(a), .49), .045, 'bulb', n=5, k=3)
        if train:
            for j, a in enumerate((-22, -11, 0, 11, 22)):
                with s.at((0, 1.22, -.55), (0, 180 + a, 0)):
                    with s.at((0, 0, 0), (100 + 3 * (j % 2), 0, 0)):
                        feather(s, (0, 0), 0, 2.2 - .12 * abs(j - 2), .52, .03 * (j % 2), True, eye=('neon2', 'neon')[j % 2])


@prop(F, 64, ground=None)
def Wheel(s):
    """The wheel of fortune, and the peacock's tail: sixteen great feathers round a boss, 10.4 across, facing +z and turning about the origin. Bulb, Neon, Neon2."""
    mats(s); n = 16; disc(s, (0, 0, -.30), 5.0, 'lacq', 24, .12); hoop(s, (0, 0, -.2), 4.86, 5.2, 'gilt', 24, .30)
    for k in range(n):
        a, b = TAU * (k - .5) / n, TAU * (k + .5) / n; m = ('red', 'plum', 'velvet', 'ink')[k % 4]; flat(s, [(.6 * math.sin(a), .6 * math.cos(a)), (4.86 * math.sin(a), 4.86 * math.cos(a)), (4.86 * math.sin(b), 4.86 * math.cos(b)), (.6 * math.sin(b), .6 * math.cos(b))], -.15, m); s.tube([(.6 * math.sin(a), .6 * math.cos(a), -.13), (4.86 * math.sin(a), 4.86 * math.cos(a), -.13)], .05, 'gilt', n=3); feather(s, (.5 * math.sin((a + b) / 2), .5 * math.cos((a + b) / 2)), math.degrees((a + b) / 2), 4.2, 1.25, -.10, eye=('neon', 'neon2', 'bulb', 'neon2')[k % 4]); bulb(s, 5.03 * math.sin(a), 5.03 * math.cos(a), .08, .14, 'bulb'); s.tube([(4.6 * math.sin(a), 4.6 * math.cos(a), -.1), (4.6 * math.sin(a), 4.6 * math.cos(a), .16)], .07, 'gilt', n=5)
    s.rings([[(q * math.cos(TAU * k / 12), q * math.sin(TAU * k / 12), z) for k in range(12)] for q, z in ((.95, -.12), (.95, .06), (.6, .16), (.25, .18))], 'gilt', cap0=False, crease=30)


@prop(F, 64, behind=WALL)
def WheelStand(s):
    """What the wheel turns on, against a wall (its middle 6.6 up and 1.2 out, facing +z): a gilt surround in lights, a pointer over the top, and in front of it the peacock itself, 6 m to its crown, on a dais of three steps. 11.6 across, 13.4 high, 3.9 out. @Lacquer; Bulb, Neon, Neon2."""
    mats(s); c = (0, 6.6); s.rings([[(c[0] + r * math.cos(TAU * k / 24), max(.0, c[1] + r * math.sin(TAU * k / 24)), z) for k in range(24)] for r, z in ((6.0, 0), (6.0, .55), (5.75, .75), (5.4, .75), (5.4, .25))], 'gilt', cap0=False, cap1='tlacq', crease=30)
    [bulb(s, 5.72 * math.cos(a), 6.6 + 5.72 * math.sin(a), .74, .15, ('bulb', 'neon')[k % 2]) for k, a in enumerate(np.linspace(-.9, math.pi + .9, 25))]; s.tube([(0, 6.6, .2), (0, 6.6, 1.0)], .3, 'iron', n=8)
    s.rings([[(q * w, y, z) for q, z in ((-1, .3), (1, .3), (1, 1.75), (-1, 1.75))] for y, w in ((11.55, .10), (12.2, .62), (12.75, .62), (13.1, .30))], 'gilt', crease=20); flat(s, [(0, 11.62), (.44, 12.2), (.44, 12.6), (-.44, 12.6), (-.44, 12.2)], 1.78, 'neon'); fan(s, 0, 12.9, 5, 1.3, .40, 62, .9, True)
    A = np.linspace(0, math.pi, 13)
    for j in range(3):
        R, y = 3.7 - .55 * j, .28 * j; s.rings([[(R * 1.25 * math.cos(a), yy, .3 + (R - .1) * math.sin(a)) for a in A] for yy in (y, y + .28)], ('tlacq', 'gilt', 'tlacq')[j], cap0=False, cap1='tcarpet' if j == 2 else 'tlacq', crease=20);
    [s.blob((3.7 * 1.25 * math.cos(a) * 1.0, .20, .3 + 3.62 * math.sin(a)), .10, 'bulb', n=5, k=3) for a in np.linspace(.2, math.pi - .2, 11)]; peacock(s, (0, .84, 2.1), 1.85, 0, .55, False)
    for q in (-1, 1):
        turned(s, ((.62, 0), (.62, .2), (.30, .45), (.36, .7), (1.0, 1.4), (1.05, 1.65), (.94, 1.7)), 'gilt', q * 5.0, 1.5, 10, cap1=False); s.blob((q * 5.0, 1.72, 1.5), (.88, .62, .88), 'coin', n=10, k=5); [turned(s, ((.16, y), (.16, y + .05)), 'coin', q * 5.0 + x, 1.5 + z, 7) for x, z, y in ((.5, .3, 2.05), (-.4, .4, 2.1), (.1, -.5, 2.1))]


@prop(F, 64, behind=WALL)
def Vault(s):
    """The vault, in the wall behind the last ring: a round door 8.4 across in a ring of steel, twelve bolts home in it, a wheel to open it, gold light leaking round its edge, a pair of columns and three steps. 13 across, 12 high, 3 out. @Lacquer; Bulb, Neon2."""
    mats(s); y0 = 5.3; s.box((0, 5.4, .25), (12.4, 10.8, .5), 'tlacq'); frame(s, [(-6.0, .2), (-6.0, 10.6), (6.0, 10.6), (6.0, .2)], .45, .4, .35); fan(s, 0, 10.7, 9, 2.4, .62, 78, .7, True)
    hoop(s, (0, y0, .5), 4.25, 5.0, 'steel', 24, .7); [disc(s, (4.62 * math.cos(a), y0 + 4.62 * math.sin(a), 1.1), .20, 'gilt', 6, .16) for a in np.arange(24) * TAU / 24]; disc(s, (0, y0, .5), 4.25, 'bulb', 24, .06); s.rings([[(q * math.cos(TAU * k / 24), y0 + q * math.sin(TAU * k / 24), z) for k in range(24)] for q, z in ((4.02, .5), (4.02, 1.15), (3.7, 1.35), (3.0, 1.35), (2.9, 1.2), (2.2, 1.2), (2.1, 1.45), (1.5, 1.55))], 'gilt', cap0=False, crease=28)
    for k in range(12):
        a = TAU * (k + .5) / 12; c, q = math.cos(a), math.sin(a); s.tube([(2.95 * c, y0 + 2.95 * q, 1.45), (4.45 * c, y0 + 4.45 * q, 1.45)], .22, 'steel', n=7); s.tube([(3.1 * c, y0 + 3.1 * q, 1.40), (3.1 * c, y0 + 3.1 * q, 1.75)], .15, 'gilt', n=6)
    with s.at((0, y0, 2.15)):
        s.ringtube((0, 0, 0), 1.35, .13, 'steel', n=16, k=5); [s.tube([(.2 * math.cos(a), .2 * math.sin(a), -.1), (1.75 * math.cos(a), 1.75 * math.sin(a), 0)], [.13, .09], 'steel', n=5) for a in np.arange(5) * TAU / 5 + .3]; [s.blob((1.78 * math.cos(a), 1.78 * math.sin(a), 0), .17, 'red', n=6, k=4) for a in np.arange(5) * TAU / 5 + .3]; s.tube([(0, 0, -.7), (0, 0, .18)], .30, 'gilt', n=8); s.blob((0, 0, .2), (.26, .26, .16), 'neon2', n=8, k=4)
    [s.box((4.95, y0 + y, .95), (1.5, 1.1, .8), 'steel') for y in (-2.0, 2.0)]; [s.tube([(5.5, y0 + y - .8, 1.2), (5.5, y0 + y + .8, 1.2)], .32, 'iron', n=8) for y in (-2.0, 2.0)]
    for q in (-1, 1):
        turned(s, ((.85, 0), (.85, .5), (.62, .8), (.56, 1.0), (.50, 8.6), (.72, 8.9), (1.0, 9.6), (1.0, 10.0)), 'gilt', q * 6.0, 1.1, 9); [turned(s, ((.66, y), (.72, y + .12), (.66, y + .34)), 'lacq', q * 6.0, 1.1, 9) for y in (2.2, 5.0, 7.8)]; s.blob((q * 6.0, 10.6, 1.1), .62, 'bulb', n=9, k=6); turned(s, ((.3, 11.1), (.12, 11.5), (.04, 12.2)), 'gilt', q * 6.0, 1.1, 7)
    [s.box((0, .14 + .28 * j, 1.55 - .4 * j), (8.4 - .9 * j, .28, 2.9 - .8 * j), ('tlacq', 'gilt', 'tlacq')[j]) for j in range(3)]; [coins(s, x, z, n, .84 if z < 1.6 else .28, .17) for x, z, n in ((-2.6, 1.3, 7), (-2.2, 1.45, 4), (2.4, 1.3, 9), (2.9, 1.4, 5))]


@prop(F, 48, n=2, ground=None)
def Chandelier(s, i):
    """Over the floor, y 0 the lowest of it (hang it 9.8 m up): 0 three tiers of crystal and candles in a gilt cage of feathers, 5 across, 4.4 high; 1 a great lampshade like a flower, bulbs round its hem, 4 across. A chain goes on up (Chain). Bulb, Neon, Neon2."""
    mats(s)
    if i == 0:
        for y, r, n in ((1.0, 2.3, 10), (2.3, 1.55, 8), (3.4, .9, 6)):
            s.ringtube((0, y, 0), r, .10, 'gilt', n=n * 2 if n < 10 else 16, k=4, rot=(90, 0, 0))
            for k in range(n):
                a = TAU * k / n + y; c, q = math.cos(a), math.sin(a); turned(s, ((.15, y + .10), (.07, y + .16), (.07, y + .42)), 'page', r * c, r * q, 5, cap1=False); s.blob((r * c, y + .56, r * q), (.08, .16, .08), 'bulb', n=5, k=4); s.spike((r * c, y - .06, r * q), (r * c, y - .62, r * q), .10, 'neon2', n=4, steps=2)
            [s.tube([(r * math.cos(a), y, r * math.sin(a)), (r * .3 * math.cos(a), y + .5, r * .3 * math.sin(a)), (.12 * math.cos(a), y + 1.1, .12 * math.sin(a))], .05, 'gilt', n=4) for a in np.arange(5) * TAU / 5]
        turned(s, ((.03, 0), (.30, .4), (.42, .8), (.20, 1.2), (.14, 1.6), (.34, 1.9), (.14, 2.3), (.12, 3.2), (.30, 3.5), (.10, 3.9), (.08, 4.4)), 'gilt', n=9)
        for k in range(8):
            with s.at((0, 3.9, 0), (0, 45 * k, 0)):
                with s.at((0, 0, .1), (62, 0, 0)):
                    feather(s, (0, 0), 0, 1.7, .44, 0, True, eye=('neon', 'neon2')[k % 2])
    else:
        R = [[((r + (.16 if k % 2 else -.10) * w) * math.cos(TAU * k / 20), y + (.10 if k % 2 else 0) * w, (r + (.16 if k % 2 else -.10) * w) * math.sin(TAU * k / 20)) for k in range(20)] for r, y, w in ((2.0, .5, 1), (1.85, .9, .9), (1.35, 1.7, .7), (.75, 2.3, .4), (.28, 2.7, 0))]; s.rings(R, 'velvet', cap0=False, cap1=False, crease=24); None; s.rings([[(q * math.cos(TAU * k / 20), y, q * math.sin(TAU * k / 20)) for k in range(20)] for q, y in ((.2, 2.2), (1.6, 1.0))], 'bulb', cap0=False, cap1=False, crease=30, )
        [s.blob((2.08 * math.cos(a), .42, 2.08 * math.sin(a)), .13, ('bulb', 'neon')[k % 2], n=6, k=4) for k, a in enumerate(np.arange(10) * TAU / 10)]; s.blob((0, .75, 0), (.55, .62, .55), 'bulb', n=9, k=6); turned(s, ((.04, 0), (.22, .2), (.30, .45)), 'gilt', n=7); turned(s, ((.32, 2.6), (.44, 2.8), (.20, 3.1), (.08, 3.4)), 'gilt', n=9)


@prop(F, 32, ground=None)
def Chain(s):
    """8 m of gilt chain and velvet sleeve to hang a chandelier by, repeated upwards out of sight."""
    mats(s); [s.ringtube((0, .4 + .8 * k, 0), .26, .06, 'gilt', n=6, k=3, rot=(0, 90 * (k % 2), 0), sy=1.6) for k in range(10)]


@prop(F, 32, ground=None)
def Garland(s):
    """A string of bulbs and pennants from (0, 0, 0) to (0, 0, 8), sagging 1.1; stretched to whatever's asked. Bulb, Neon, Neon2."""
    mats(s); P = [vec(0, -1.1 * math.sin(math.pi * t), 8 * t) for t in np.linspace(0, 1, 11)]; s.tube(P, .028, 'iron', n=3)
    for k in range(10):
        a, b = P[k], P[k + 1]; m = (a + b) / 2; s.blob(tuple(m - vec(0, .14, 0)), .12, ('bulb', 'neon', 'bulb', 'neon2')[k % 4], n=5, k=4)
        if k % 2:
            p, q = lerp(a, b, .12), lerp(a, b, .88); T = m - vec(0, .85, 0); [s.mesh(np.array([p, q, T]) + (vec(.008 * o, 0, 0)), [(0, 1, 2) if o > 0 else (0, 2, 1)], ('velvet', 'pea', 'gilt', 'plum', 'velvet')[k // 2], orient=False) for o in (-1, 1)]


@prop(F, 32, ground=None)
def Carpet(s):
    """A cell of the casino's carpet, 8 x 8. @Carpet."""
    mats(s); quad(s, (-4, .012, 4), (4, .012, 4), (4, .012, -4), (-4, .012, -4), 'tcarpet')


@prop(F, 32, ground=None)
def Edge(s):
    """Its border along one side of a cell (the side at z = -4): a gilt line, and black lacquer from it to the wall. @Lacquer."""
    mats(s); quad(s, (-4, .020, -3.1), (4, .020, -3.1), (4, .020, -4), (-4, .020, -4), 'tlacq'); s.rings([[(x, y, z) for y, z in ((.010, -3.16), (.036, -3.10), (.036, -2.96), (.010, -2.90))] for x in (-4, 4)], 'gilt', cap0=False, cap1=False, crease=20)


# ------------------------------------------------------------------ out on the floor
def card(s, P, face='page', pip='red', back='pea', suit=0):
    """A giant playing card from its four corners (anticlockwise seen from its face): pips on one side, a feather's eye on the other."""
    P = [np.array(p, float) for p in P]; n = np.cross(P[1] - P[0], P[3] - P[0]); n /= np.linalg.norm(n); U = lambda u, v, o=0: tuple(P[0] * (1 - u) * (1 - v) + P[1] * u * (1 - v) + P[2] * u * v + P[3] * (1 - u) * v + n * o); T = lambda Q, o, m, w=1: s.mesh(np.array([U(u, v, o * w) for u, v in Q]), [tuple(range(len(Q))) if w > 0 else tuple(range(len(Q)))[::-1]], m, orient=False)
    T([(0, 0), (1, 0), (1, 1), (0, 1)], .02, face); T([(0, 0), (1, 0), (1, 1), (0, 1)], .02, 'velvet', -1); T([(.08, .06), (.92, .06), (.92, .94), (.08, .94)], .03, back, -1); T([(.5 + .30 * math.cos(a), .5 + .24 * math.sin(a)) for a in np.arange(8) * TAU / 8], .04, 'gilt', -1); T([(.5 + .18 * math.cos(a), .5 + .15 * math.sin(a)) for a in np.arange(8) * TAU / 8], .05, 'eye', -1)
    S = ([(0, -1), (.75, 0), (0, 1), (-.75, 0)], [(0, -1), (.9, .25), (.75, .8), (.35, .85), (0, .45), (-.35, .85), (-.75, .8), (-.9, .25)], [(0, 1), (.85, -.2), (.7, -.7), (.15, -.45), (.3, -1), (-.3, -1), (-.15, -.45), (-.7, -.7), (-.85, -.2)])[suit]
    [T([(cx + a * w, cy + b * w * .72) for a, b in S], .032, pip) for cx, cy, w in ((.5, .5, .26), (.16, .88, .08), (.84, .12, .08))]


def die(s, c, k, rot, face=(1, 2, 3), m='page'):
    """A giant die: k across, its edges rounded, gilt pips."""
    with s.at(c, rot):
        s.box((0, 0, 0), (k, k, k), m, bevel=.12 * k); D = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, 1), (-1, 1), (1, -1)], 5: [(-1, -1), (1, 1), (-1, 1), (1, -1), (0, 0)], 6: [(-1, y) for y in (-1, 0, 1)] + [(1, y) for y in (-1, 0, 1)]}
        for ax, (f, g) in enumerate(((face[0], 7 - face[0]), (face[1], 7 - face[1]), (face[2], 7 - face[2]))):
            for o, v in ((1, f), (-1, g)):
                for a, b in D[v]:
                    q = [0, 0, 0]; q[ax] = o * k * .5; q[(ax + 1) % 3] = a * k * .25; q[(ax + 2) % 3] = b * k * .25; w = [.09 * k] * 3; w[ax] = .025 * k; s.blob(tuple(q), tuple(w), 'gilt' if m != 'page' else 'red', n=6, k=3)


@prop(F, 48, n=4)
def Game(s, i):
    """Tables: 0 cards, a half moon of green felt and five stools; 1 dice, a long tub with a padded rail; 2 a poker table and six high-backed chairs; 3 roulette, the wheel in its bowl and the cloth beside it, a rake across it. Up to 5.2 long. @Pad, Carpet; Bulb."""
    mats(s); A = np.linspace(0, math.pi, 10)
    if i == 0:
        s.rings([[(q * math.cos(a), y, -.35 + q * math.sin(a)) for a in A] for q, y in ((.5, 0), (.42, .25), (.42, .75), (1.7, .92), (1.82, .98), (1.82, 1.08), (1.66, 1.12), (1.62, 1.04))], 'wood', cap1='felt', crease=26); s.tube([(1.78 * math.cos(a), 1.08, -.35 + 1.78 * math.sin(a)) for a in A], .10, 'hide', n=5); s.box((0, .52, -.42), (3.4, 1.04, .14), 'wood'); s.box((0, 1.12, -.30), (1.5, .10, .30), 'gilt'); [coins(s, -.6 + .2 * k, -.30, 3, 1.14, .09, ('red', 'pea', 'page', 'coin', 'eye', 'leaf', 'red')[k]) for k in range(7)]
        for k, a in enumerate(np.linspace(.35, math.pi - .35, 5)):
            c, q = math.cos(a), math.sin(a); stool(s, 2.35 * c, -.35 + 2.35 * q); [s.box((1.2 * c + e * q, 1.055 + .006 * j, -.35 + 1.2 * q - e * c), (.16, .012, .24), 'page', rot=(0, 90 - math.degrees(a) + 12 * j, 0)) for j, e in enumerate((-.10, .08))]; coins(s, 1.48 * c, -.35 + 1.48 * q, 2 + k % 3, 1.05, .08, ('coin', 'red', 'pea')[k % 3])
        s.box((-1.1, 1.18, -.18), (.22, .26, .34), 'lacq', rot=(0, 25, 0))
    elif i == 1:
        O = lambda w, d, y, n=14: [(w * (abs(math.cos(a)) ** .5) * np.sign(math.cos(a)), y, d * (abs(math.sin(a)) ** .5) * np.sign(math.sin(a))) for a in np.arange(n) * TAU / n + .1]; s.rings([O(1.9, .7, 0), O(1.8, .62, .2), O(1.7, .6, .6), O(2.4, 1.05, .8), O(2.5, 1.12, 1.25), O(2.42, 1.06, 1.36), O(2.2, .88, 1.36), O(2.2, .88, .98)], 'wood', cap1='felt', crease=26); s.tube(O(2.42, 1.06, 1.36) + [O(2.42, 1.06, 1.36)[0]], .11, 'hide', n=5); [die(s, (x, 1.08, z), .16, (0, a, 0)) for x, z, a in ((.5, .1, 20), (.85, -.2, 50))]; [flat3(s, x0, x1, z0, z1, .99, m) for x0, x1, z0, z1, m in ((-1.9, 1.9, .50, .54, 'page'), (-1.9, 1.9, -.54, -.50, 'page'), (-.02, .02, -.5, .5, 'page'), (-1.5, -.4, -.3, .3, 'red'))]; [coins(s, x, z, n, .99, .09, m) for x, z, n, m in ((-1.3, .1, 4, 'coin'), (-.9, -.1, 3, 'pea'), (1.4, .3, 5, 'coin'), (1.6, -.3, 2, 'eye'))]; s.tube([(-.4, 1.44, 1.0), (1.4, 1.1, -.3)], .025, 'wood', n=4)
    elif i == 2:
        n = 12; s.rings([ring(q, y, n) for q, y in ((.7, 0), (.55, .2), (.40, .6), (1.35, .86), (1.5, .92), (1.5, 1.02), (1.34, 1.06), (1.30, .99))], 'wood', cap1='felt', crease=26); s.tube(ring(1.44, 1.03, n) + [ring(1.44, 1.03, n)[0]], .09, 'hide', n=5)
        for k in range(6):
            a = TAU * k / 6 + .3
            with s.at((2.05 * math.sin(a), 0, 2.05 * math.cos(a)), (0, math.degrees(a), 0)):
                s.box((0, .52, 0), (.62, .14, .60), 'tpad'); s.rings([[(x, y, .28 + d + (.0)) for x, y in ((-.32, .5), (.32, .5), (.36, 1.45), (.2, 1.66), (0, 1.72), (-.2, 1.66), (-.36, 1.45))] for d in (0, .10)], 'tpad', crease=20); [s.tube([(x, .5, z), (x * 1.1, 0, z * 1.15)], .035, 'gilt', n=4) for x in (-.26, .26) for z in (-.24, .26)]; s.blob((0, 1.78, .33), .07, 'gilt', n=6, k=4)
            coins(s, 1.05 * math.sin(a), 1.05 * math.cos(a), 2 + k % 4, .99, .08, ('coin', 'red', 'pea', 'eye')[k % 4]); [s.box((.82 * math.sin(a) + e * math.cos(a), 1.0, .82 * math.cos(a) - e * math.sin(a)), (.15, .012, .22), 'page', rot=(0, math.degrees(a) + 14 * j, 0)) for j, e in enumerate((-.09, .07))]
        [coins(s, x, z, h, .99, .10) for x, z, h in ((0, 0, 7), (.2, .1, 4), (-.15, .15, 5), (.05, -.2, 3))]
    else:
        turned(s, ((.7, 0), (.6, .2), (.45, .55), (1.15, .85), (1.25, 1.0), (1.18, 1.12), (.98, 1.12)), 'wood', -1.7, 0, 14, cap1=False); turned(s, ((1.0, 1.10), (.62, .98)), 'old', -1.7, 0, 14, cap0=False, cap1=False); R = lambda q, y, k: (-1.7 + q * math.cos(TAU * k / 18), y, q * math.sin(TAU * k / 18)); [quad(s, R(.78, 1.045, k + 1), R(.78, 1.045, k), R(.50, .98, k), R(.50, .98, k + 1), ('red', 'ink')[k % 2]) for k in range(18)]; turned(s, ((.50, .985), (.2, 1.06), (.10, 1.10), (.08, 1.3), (.16, 1.36), (.03, 1.44)), 'gilt', -1.7, 0, 9, cap0=False); s.blob((-1.05, 1.11, .25), .05, 'page', n=5, k=3)
        s.box((1.0, .5, 0), (3.0, 1.0, 1.3), 'wood'); s.box((1.0, 1.0, 0), (3.4, .12, 1.7), 'wood'); flat3(s, -.6, 2.6, -.75, .75, 1.065, 'felt'); [flat3(s, -.2 + .32 * k, .08 + .32 * k, -.45 + .30 * j, -.19 + .30 * j, 1.075, ('red', 'ink')[(j + k) % 2]) for k in range(8) for j in range(3)]; [coins(s, x, z, n, 1.08, .08, m) for x, z, n, m in ((.1, .0, 3, 'coin'), (1.0, .3, 5, 'pea'), (1.7, -.3, 2, 'coin'), (2.3, .6, 8, 'coin'), (2.45, .4, 6, 'eye'))]; s.tube([(.6, 1.12, .55), (2.9, 1.18, 1.0)], .025, 'wood', n=4); s.box((.55, 1.12, .52), (.05, .06, .5), 'gilt', rot=(0, -12, 0)); [stool(s, x, 1.35) for x in (0, 1.0, 2.0)]


def flat3(s, x0, x1, z0, z1, y, m):
    """A flat piece on a table, facing up."""
    quad(s, (x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0), m)


@prop(F, 48)
def Island(s):
    """An island of eight slot machines round a column, a canopy of feathers and neon over them: 5 across, 6.4 high. @Pad; Bulb, Neon, Neon2."""
    mats(s); turned(s, ((2.35, 0), (2.35, .22), (2.2, .30)), 'gilt', n=16); turned(s, ((.95, .3), (.80, 1.2), (.80, 3.4), (1.0, 3.7)), 'mirror', n=8, cap0=False, cap1=False, crease=20)
    for k in range(8):
        with s.at((0, .28, 0), (0, 45 * k, 0)):
            m = ('velvet', 'pea', 'plum', 'pea')[k % 4]; s.rings([[(a * w, y, z0 + (z1 - z0) * b) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, w, z0, z1 in ((0, .50, .9, 1.9), (.75, .50, .9, 1.9), (.95, .47, .9, 1.6), (1.95, .47, .9, 1.45), (2.05, .54, .9, 1.58), (2.4, .54, .9, 1.58), (2.75, .34, .9, 1.52))], m, crease=20); flat(s, [(.36 * math.cos(b), 2.38 + .26 * math.sin(b)) for b in np.arange(8) * TAU / 8], 1.61, ('neon', 'neon2')[k % 2]); quad(s, (-.38, 1.05, 1.60), (.38, 1.05, 1.60), (.38, 1.75, 1.51), (-.38, 1.75, 1.51), 'bulb')
            for j in range(3):
                u = -.24 + .24 * j; quad(s, (u - .10, 1.14, 1.605), (u + .10, 1.14, 1.605), (u + .10, 1.66, 1.54), (u - .10, 1.66, 1.54), 'page'); quad(s, (u, 1.24, 1.61), (u + .07, 1.40, 1.59), (u, 1.56, 1.57), (u - .07, 1.40, 1.59), ('red', 'gilt', 'pea', 'eye')[(k + 2 * j) % 4])
            s.box((0, .62, 2.0), (.7, .09, .30), 'gilt'); s.tube([(.50, 1.1, 1.4), (.66, 1.15, 1.42), (.68, 1.65, 1.36)], .03, 'steel', n=4); s.blob((.68, 1.72, 1.35), .075, 'red', n=6, k=4)
            with s.at((0, 3.3, .55), (34, 0, 0)):
                feather(s, (0, 0), 0, 2.7, 1.05, 0, True, eye=('neon', 'neon2')[k % 2])
    s.ringtube((0, 4.55, 0), 1.75, .07, 'neon', n=20, k=4, rot=(90, 0, 0)); s.ringtube((0, 4.95, 0), 2.05, .07, 'neon2', n=20, k=4, rot=(90, 0, 0)); turned(s, ((1.0, 3.6), (1.25, 4.0), (.9, 4.5), (.4, 4.9), (.55, 5.3), (.3, 5.7), (.06, 6.4)), 'gilt', n=9, cap0=False)


@prop(F, 48)
def Fountain(s):
    """It runs with coins: three gilt basins, the peacock on top, coins spilling from lip to lip. 5.8 across, 6.6 high. @Lacquer; Bulb."""
    mats(s); turned(s, ((2.9, 0), (2.9, .55), (3.0, .62), (3.0, .82), (2.75, .82), (2.7, .45)), 'tlacq', n=16, cap1='coin'); turned(s, ((3.03, .60), (3.08, .70), (3.03, .84), (2.72, .86)), 'gilt', n=16, cap0=False, cap1=False); s.rings([[(q * (1 + .06 * math.sin(k * 2.3 + j)) * math.cos(TAU * k / 12), y, q * (1 + .06 * math.sin(k * 2.3 + j)) * math.sin(TAU * k / 12)) for k in range(12)] for j, (q, y) in enumerate(((2.6, .46), (1.9, .85), (1.1, 1.15), (.5, 1.3)))], 'coin', cap0=False, crease=14)
    turned(s, ((.55, 1.0), (.36, 1.4), (.30, 1.7), (.5, 1.9), (1.55, 2.3), (1.66, 2.45), (1.5, 2.46), (1.4, 2.32)), 'gilt', n=12, cap0=False, cap1='coin'); turned(s, ((.34, 2.3), (.22, 2.8), (.30, 3.0), (.95, 3.35), (1.02, 3.48), (.9, 3.48)), 'gilt', n=10, cap0=False, cap1='coin'); peacock(s, (0, 3.5, 0), 1.0, 0, .3, True)
    for r, y0, y1, n in ((1.62, 2.42, .85, 8), (.99, 3.44, 2.4, 6)):
        for k in range(n):
            a = TAU * k / n + r; c, q = math.cos(a), math.sin(a); [s.rings([[((r + .16 + .35 * t) * c + .12 * math.cos(b) * -q, lerp(y0, y1, t ** 1.6) + .12 * math.sin(b), (r + .16 + .35 * t) * q + .12 * math.cos(b) * c) for b in np.arange(6) * TAU / 6], [((r + .20 + .35 * t) * c + .12 * math.cos(b) * -q, lerp(y0, y1, t ** 1.6) + .12 * math.sin(b), (r + .20 + .35 * t) * q + .12 * math.cos(b) * c) for b in np.arange(6) * TAU / 6]], 'coin', crease=30) for t in (.12, .45, .80)]
    [turned(s, ((.15, y), (.15, y + .05)), 'coin', 3.25 * math.cos(a), 3.25 * math.sin(a), 7) for a, y in ((.4, 0), (1.9, 0), (2.2, 0), (4.4, 0))]; [s.blob((2.98 * math.cos(a), .34, 2.98 * math.sin(a)), .10, 'bulb', n=5, k=3) for a in np.arange(12) * TAU / 12]


@prop(F, 48)
def Booth(s):
    """A round sofa of buttoned leather, a palm in a gilt pot out of the middle of it, cushions, a tray somebody's left. 4.2 across, 5.6 high. @Pad."""
    mats(s); turned(s, ((2.0, 0), (2.0, .12), (2.1, .16), (2.1, .50), (1.95, .58), (1.15, .60)), 'tpad', n=14, cap1=False); turned(s, ((1.2, .56), (1.05, 1.35), (.92, 1.45), (.78, 1.40), (.72, 1.1)), 'tpad', n=14, cap0=False, cap1='wood'); s.ringtube((0, 1.44, 0), .92, .06, 'gilt', n=14, k=4, rot=(90, 0, 0)); turned(s, ((.45, 1.1), (.62, 1.5), (.66, 1.8), (.55, 1.86)), 'gilt', n=9, cap1='wood'); P = bend([(0, 1.8, 0), (.12, 2.8, .05), (.05, 3.8, .1), (.2, 4.6, .1)], 5); s.tube(P, [.17, .15, .14, .13, .12, .12], 'wood', n=6)
    for k in range(9):
        a = TAU * k / 9 + .2; c, q = math.cos(a), math.sin(a); L = 1.75 + .3 * math.sin(k * 5); T = [(.2 + L * t * c, 4.6 + .85 * math.sin(2.4 * t) - 1.0 * t * t, .1 + L * t * q) for t in (0, .3, .6, .85, 1)]; W = (.05, .30, .34, .22, .02); V = []; [V.extend([(x + q * w, y - .10 * w, z - c * w), (x, y, z), (x - q * w, y - .10 * w, z + c * w)]) for (x, y, z), w in zip(T, W)]; f = [(3 * j + i, 3 * j + i + 1, 3 * j + i + 4, 3 * j + i + 3) for j in range(4) for i in range(2)]; s.mesh(np.array(V), f, 'leaf', orient=False, crease=20); s.mesh(np.array(V) - vec(0, .015, 0), [g[::-1] for g in f], 'leaf', orient=False, crease=20)
    [s.box((1.35 * math.cos(a), .82, 1.35 * math.sin(a)), (.5, .46, .16), m, rot=(-20, 90 - math.degrees(a), 8)) for a, m in ((.5, 'pea'), (2.4, 'plum'), (4.3, 'gilt'))]; turned(s, ((.30, .60), (.32, .63)), 'gilt', 1.6 * math.cos(3.4), 1.6 * math.sin(3.4), 9); [turned(s, ((.05, .63), (.012, .66), (.012, .80), (.09, .95)), m, 1.6 * math.cos(3.4) + e, 1.6 * math.sin(3.4) + e, 6) for m, e in (('neon', -.1), ('neon2', .1))]


@prop(F, 48)
def Dice(s):
    """Two giant dice as they fell, one on its corner against the other, chips and coins round them. 3.6 across, 3.2 high."""
    mats(s); die(s, (-.55, .86, 0), 1.72, (0, 24, 0), (3, 5, 1)); die(s, (.92, 1.62, .25), 1.5, (38, 20, 41), (2, 6, 3), 'red'); s.blob((.98, .22, .3), (.95, .42, .9), 'coin', n=10, k=5); [turned(s, ((.42, y), (.42, y + .16)), m, x, z, 10) for x, z, y, m in ((-1.3, 1.25, 0, 'velvet'), (-1.25, 1.2, .16, 'pea'), (.2, 1.4, 0, 'eye'))]; [turned(s, ((.16, 0), (.16, .05)), 'coin', x, z, 7) for x, z in ((-.4, 1.4), (1.6, -.7), (.3, -1.3), (-1.4, -1.0), (1.9, .8))]


@prop(F, 48)
def Cards(s):
    """A house of cards three storeys high, 5.6 m, and one that's fallen off it. 3.8 across, 2.2 deep. Bulb."""
    mats(s); W, H, D = 1.24, 1.78, .52; k = 0
    turned(s, ((2.1, 0), (2.1, .16), (2.0, .22)), 'gilt', n=16)
    for row, n in enumerate((3, 2, 1)):
        y0 = .22 + row * (H * .95 + .03)
        for j in range(n):
            x = (j - (n - 1) / 2) * 2 * D * 1.12
            for q in (-1, 1):
                a = (x + q * D, y0, W / 2), (x + q * D, y0, -W / 2), (x + q * .03, y0 + H * .95, -W / 2), (x + q * .03, y0 + H * .95, W / 2); card(s, a if q > 0 else (a[1], a[0], a[3], a[2]), pip=('red', 'ink')[(k // 1) % 2], suit=k % 3); k += 1
        for j in range(n - 1):
            x = (j - (n - 2) / 2) * 2 * D * 1.12; y = y0 + H * .95 + .015; card(s, ((x - H / 2 * .66, y, W / 2), (x + H / 2 * .66, y, W / 2), (x + H / 2 * .66, y, -W / 2), (x - H / 2 * .66, y, -W / 2)), pip=('ink', 'red')[j % 2], suit=j % 3)
    card(s, ((1.1, .24, 1.75), (2.2, .06, 1.2), (1.5, .30, -.2), (.4, .30, .35)), pip='red', suit=1)


@prop(F, 48)
def Piano(s):
    """A white grand on a dais with a ring of neon under its edge, lid up, candles on it, the stool pushed back. 5 across, 3.3 high. Bulb, Neon."""
    mats(s); turned(s, ((2.45, 0), (2.45, .30), (2.3, .38)), 'lacq', n=18, cap1='tcarpet'); s.ringtube((0, .16, 0), 2.50, .06, 'neon', n=20, k=4, rot=(90, 0, 0)); O = [(-.95, .95), (.95, .95), (.95, -.1), (.80, -.7), (.35, -1.3), (-.35, -1.55), (-.85, -1.35), (-.95, -.8)]; s.rings([[(x, y, z) for x, z in O[::-1]] for y in (1.05, 1.55)], 'page', cap1=False, crease=24); s.mesh(np.array([(x * .97, 1.42, z * .97) for x, z in O]), [tuple(range(len(O)))], 'gilt', orient=False); [s.tube([(x, 1.05, z), (x, .38, z)], [.11, .06], 'page', n=6) for x, z in ((-.75, .7), (.75, .7), (-.2, -1.1))]
    s.box((0, 1.12, 1.15), (1.9, .12, .5), 'page'); s.box((0, 1.22, 1.20), (1.66, .06, .34), 'page'); [s.box((-.72 + .16 * k, 1.27, 1.12), (.06, .05, .20), 'ink') for k in range(10) if k % 7 not in (2, 6)]; s.box((0, 1.52, .86), (1.5, .55, .05), 'page', rot=(-14, 0, 0)); s.box((0, 1.60, .92), (.6, .42, .02), 'gilt', rot=(-14, 0, 0))
    L = [(-.95 + (x + .95) * math.cos(.9) , 1.58 + (x + .95) * math.sin(.9), z) for x, z in O[:]]; s.mesh(np.array(L), [tuple(range(len(L)))], 'page', orient=False); s.mesh(np.array(L) + vec(-.03, .02, 0), [tuple(range(len(L)))[::-1]], 'page', orient=False); s.tube([(.75, 1.5, -.1), (.35, 2.5, -.1)], .03, 'gilt', n=4)
    s.box((.0, .86, 1.95), (.9, .12, .42), 'tpad'); [s.tube([(x, .8, 1.95), (x, .38, 1.95)], .05, 'gilt', n=5) for x in (-.32, .32)]; turned(s, ((.2, 1.56), (.05, 1.62), (.05, 1.95)), 'gilt', .72, .72, 7); [(s.tube([(.72, 1.85, .72), (.72 + .22 * q, 1.86, .72), (.72 + .22 * q, 2.0, .72)], .025, 'gilt', n=4), s.blob((.72 + .22 * q, 2.16, .72), (.05, .11, .05), 'bulb', n=5, k=3)) for q in (-1, 0, 1)]


@prop(F, 48, n=6)
def Goods(s, i):
    """Along the walls, up to 3.2 across and 1.7 deep: 0 bags of money and a chest of chips; 1 stacks of chips as high as a goblin; 2 a gilt bowl heaped with coins; 3 a palm in a pot and an ash stand; 4 a trolley of cocktails; 5 a spare wheel leaning there, a ladder and a box of bulbs. Bulb, Neon, Neon2."""
    mats(s); r = np.random.default_rng(90 + i)
    if i == 0:
        for x, z, w in ((-1.0, 0, .56), (-.15, .28, .46), (-.45, -.25, .5)):
            s.rings([[(x + q * w * math.cos(TAU * k / 9), y * w * 1.9, z + q * w * .9 * math.sin(TAU * k / 9)) for k in range(9)] for q, y in ((.8, 0), (1.05, .22), (.95, .60), (.5, .88), (.22, .98), (.42, 1.12))], 'hide', crease=30); s.ringtube((x, w * 1.86, z), w * .26, .035, 'gilt', n=8, k=3, rot=(90, 0, 0)); flat(s, [(x + w * .34 * math.cos(b), w * .92 + w * .34 * math.sin(b)) for b in np.arange(8) * TAU / 8], z + w * .985, 'gilt')
        s.box((.95, .38, 0), (1.3, .7, .8), 'wood'); [s.box((.95 + q * .55, .38, 0), (.12, .74, .84), 'gilt') for q in (-1, 1)]; s.box((.95, .92, -.44), (1.3, .75, .16), 'wood', rot=(-14, 0, 0)); [coins(s, .5 + .19 * k, -.2 + .2 * (k % 3), 2 + k % 3, .68, .12, ('red', 'pea', 'coin', 'eye', 'page')[k % 5]) for k in range(6)]
    elif i == 1:
        for x, z, n, m in ((-1.0, -.1, 8, 'velvet'), (-.2, .15, 5, 'pea'), (.65, -.1, 10, 'eye'), (1.35, .25, 3, 'leaf'), (.15, .95, 2, 'velvet')):
            for k in range(n):
                q = .03 * math.sin(k * 2.1 + x * 4); s.rings([ring(.40, y, 10, x + q, z - q) for y in (.17 * k, .17 * k + .15)], m if k % 2 else 'page', cap0=False, cap1=m if k == n - 1 else False, crease=30)
            turned(s, ((.22, .17 * n), (.22, .17 * n + .012)), 'gilt', x + .03 * math.sin((n - 1) * 2.1 + x * 4), z, 8, cap0=False)
    elif i == 2:
        turned(s, ((.62, 0), (.62, .12), (.24, .34), (.20, .66), (.42, .8), (1.15, 1.25), (1.22, 1.42), (1.08, 1.45)), 'gilt', n=13, cap1=False); s.rings([[(q * (1 + .07 * math.sin(k * 2.9 + y * 9)) * math.cos(TAU * k / 12), y, q * (1 + .07 * math.sin(k * 2.9 + y * 9)) * math.sin(TAU * k / 12)) for k in range(12)] for q, y in ((1.05, 1.38), (.85, 1.75), (.45, 2.05), (.1, 2.15))], 'coin', cap0=False, crease=14); [s.rings([[(x + .17 * math.cos(b), y + .17 * math.sin(b) * .8, z + .17 * math.sin(b) * .6 + d) for b in np.arange(7) * TAU / 7] for d in (0, .05)], 'gilt', crease=30) for x, y, z in ((.5, 1.95, .5), (-.45, 1.9, .55), (.1, 2.2, .25))]; [turned(s, ((.16, 0), (.16, .05)), 'coin', x, z, 7) for x, z in ((.9, .7), (-.8, .9), (1.2, -.2), (.2, 1.1))]; s.blob((-.2, 2.18, .1), (.14, .12, .14), 'neon2', n=6, k=3)
    elif i == 3:
        turned(s, ((.42, 0), (.36, .1), (.62, .5), (.70, .85), (.58, .9)), 'pea', -.4, 0, 10, cap1='wood'); s.tube(bend([(-.4, .9, 0), (-.3, 1.7, .05), (-.45, 2.5, 0)], 4), [.13, .12, .10, .10, .10], 'wood', n=6)
        for k in range(8):
            a = TAU * k / 8; c, q = math.cos(a), math.sin(a); L = 1.25; T = [(-.45 + L * t * c, 2.5 + .7 * math.sin(2.4 * t) - .8 * t * t, L * t * q) for t in (0, .35, .7, 1)]; W = (.04, .24, .24, .02); V = []; [V.extend([(x + q * w, y - .08 * w, z - c * w), (x, y, z), (x - q * w, y - .08 * w, z + c * w)]) for (x, y, z), w in zip(T, W)]; f = [(3 * j + e, 3 * j + e + 1, 3 * j + e + 4, 3 * j + e + 3) for j in range(3) for e in range(2)]; s.mesh(np.array(V), f, 'leaf', orient=False, crease=20); s.mesh(np.array(V) - vec(0, .012, 0), [g[::-1] for g in f], 'leaf', orient=False, crease=20)
        turned(s, ((.24, 0), (.06, .1), (.05, .72), (.26, .80), (.26, .88)), 'gilt', .9, .2, 9, cap1='ink'); turned(s, ((.28, 0), (.25, .07), (.05, .12), (.05, .95), (.10, 1.02), (.02, 1.15)), 'gilt', 1.5, .5, 7); s.tube(bend([(1.5, .9, .5), (1.2, .55, .3), (.6, .75, -.3)], 5), .05, 'velvet', n=5)
    elif i == 4:
        [s.box((0, y, 0), (1.7, .06, .8), 'gilt') for y in (.32, .95)]; [s.tube([(a * .8, .1, b * .36), (a * .8, 1.15, b * .36)], .035, 'gilt', n=5) for a in (-1, 1) for b in (-1, 1)]; [s.rings([[(a * .8 + e, .1 + .1 * math.cos(b), z + .1 * math.sin(b)) for b in np.arange(8) * TAU / 8] for e in (-.03, .03)], 'ink', crease=30) for a in (-1, 1) for z in (-.36, .36)]; s.tube([(.8, 1.12, -.36), (1.1, 1.2, -.36), (1.1, 1.2, .36), (.8, 1.12, .36)], .035, 'gilt', n=4)
        turned(s, ((.24, .98), (.30, 1.35), (.32, 1.38)), 'steel', -.5, .05, 9, cap1='page'); s.tube([(-.5, 1.3, .05), (-.35, 1.75, .02)], [.09, .04], 'leaf', n=6); [turned(s, ((.05, .98), (.012, 1.02), (.012, 1.2), (.11, 1.38)), ('neon', 'neon2', 'bulb')[k % 3], -.05 + .2 * k, .15 - .3 * (k % 2), 6) for k in range(5)]; [turned(s, ((.08, .35), (.08, .6), (.03, .7), (.03, .82)), ('red', 'pea', 'leaf', 'eye')[k], -.5 + .3 * k, 0, 6) for k in range(4)]; s.box((-1.5, .4, -.1), (.62, .8, .5), 'lacq'); frame(s, [(-1.76, .1), (-1.76, .7), (-1.24, .7), (-1.24, .1)], .04, .16, .02)
    else:
        with s.at((-.5, 1.15, -.18), (-14, 0, 12)):
            hoop(s, (0, 0, -.1), .98, 1.12, 'gilt', 16, .14); [flat(s, [(.1 * math.sin(a), .1 * math.cos(a)), (.98 * math.sin(a), .98 * math.cos(a)), (.98 * math.sin(a + TAU / 12), .98 * math.cos(a + TAU / 12))], -.06, ('red', 'page', 'ink')[k % 3]) for k, a in enumerate(np.arange(12) * TAU / 12)]; disc(s, (0, 0, -.06), .2, 'gilt', 8, .12)
        [s.tube([(.75 + q * .24, 0, .45), (.75 + q * .20, 2.7, -.35)], .04, 'wood', n=4) for q in (-1, 1)]; [s.box((.75, .3 + .36 * k, .36 - .107 * k), (.46, .05, .09), 'wood') for k in range(7)]; s.box((1.45, .22, .3), (.7, .44, .5), 'wood'); [s.blob((1.25 + .2 * k, .50, .22 + .12 * (k % 2)), .12, ('bulb', 'neon', 'bulb')[k], n=6, k=4) for k in range(3)]


@prop(F, 64)
def Waystone(s):
    """The stone in the middle of the casino's sigil, 1.6 high: a stack of giant chips and a die balanced on top of it. The gem over it is the game's. Bulb."""
    mats(s); turned(s, ((.70, 0), (.70, .10), (.60, .14)), 'gilt', n=14)
    for k in range(5):
        q = .035 * math.sin(k * 2.4); s.rings([ring(w, .14 + .15 * k + y, 14, q, -q) for w, y in ((.52, 0), (.55, .03), (.55, .12), (.52, .15))], ('velvet', 'page', 'pea', 'page', 'eye')[k], cap0=False, cap1=True, crease=30); [s.box(((.545 + .0) * math.cos(a) + q, .215 + .15 * k, .545 * math.sin(a) - q), (.05, .10, .13), 'gilt', rot=(0, -math.degrees(a), 0)) for a in np.arange(5) * TAU / 5 + k]
    die(s, (.02, 1.27, 0), .58, (0, 32, 0), (3, 5, 1)); [s.blob((.66 * math.cos(a), .13, .66 * math.sin(a)), .06, 'bulb', n=5, k=3) for a in np.arange(8) * TAU / 8]
