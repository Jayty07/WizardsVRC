"""The lower city (family Chasm): what fills the chasm between World 3's town and its boroughs, seen over their edges and out of the windows on Bigdig's rim.

Goblins build upwards. A Heap is a hill of shacks, terrace on terrace, forty metres across and sixty high, with a machine on top of it that somebody lost the drawings
of; a Mound is the same thing a long way off, for next to nothing. A Cling hangs on a mountain's side. The game places them (WizardsVRCSceneBuilder.OpenWorld.cs) and
lay_bigdig.py hangs the last on the town's own mountain. Each stands on y 0 and looks to +z."""
import math

import numpy as np

from land import noise
from props import prop
from props_bigdig import TAU, gear, mats
from psxkit.sculpt import bend, lerp, vec

F = 'Chasm'
UP = np.array([0.0, 1.0, 0.0])


class Flats:
    """Flat faces, gathered paint by paint: a hill of shacks is a handful of meshes. Each looks the way it's told to."""

    def __init__(self, s):
        self.s, self.q = s, {}

    def __call__(self, mat, out, *p):
        p = [np.array(a, float) for a in p]; n = np.cross(p[1] - p[0], p[2] - p[0]) if len(p) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
        self.q.setdefault(mat, []).append(p if np.dot(n, out) > 0 else p[::-1])

    def done(self):
        for m, L in self.q.items():
            V, f = [], []
            for p in L:
                f.append(tuple(range(len(V), len(V) + len(p)))); V += p
            self.s.mesh(np.array(V), f, m, orient=False, crease=1)


def shack(C, at, a, w, d, h, r, walls=('twall', 'twall2'), roofs=('troof', 'tcopper'), full=True, back=False, deep=1.5, kind=None):
    """One shack, its back's foot at 'at', looking out along bearing a (radians). None of them is quite square, and somebody's in."""
    O, T = vec(math.sin(a), 0, math.cos(a)), vec(math.cos(a), 0, -math.sin(a)); lx, lz, f = r.uniform(-.07, .07), r.uniform(-.03, .06), r.uniform(.94, 1.14); at = np.array(at, float)
    P = lambda x, y, z: at + T * (x * lerp(1, f, max(0, y) / h) + lx * y) + O * (z + lz * y * (z > .5)) + UP * y
    W, k = w / 2, r.integers(5) if kind is None else kind; wall, roof = walls[r.integers(len(walls))], roofs[r.integers(len(roofs))]; b = 0 if back else -1.0
    C(wall, O, P(-W, -deep, d), P(W, -deep, d), P(W, h, d), P(-W, h, d)); [C(wall, T * q, P(q * W, -deep, b), P(q * W, -deep, d), P(q * W, h, d), P(q * W, h, b)) for q in (-1, 1)]
    if back:
        C(wall, -O, P(-W, -deep, 0), P(W, -deep, 0), P(W, h, 0), P(-W, h, 0))
    e, j = .55, r.uniform(1.6, 3.4)
    if k in (0, 4):                              # a gable to the front
        for q in (-1, 1):
            C(roof, UP, P(q * (W + e), h - .35, b), P(0, h + j, b), P(0, h + j, d + e), P(q * (W + e), h - .35, d + e))
        C(wall, O, P(-W, h, d), P(W, h, d), P(0, h + j - .1, d)); back and C(wall, -O, P(-W, h, 0), P(W, h, 0), P(0, h + j - .1, 0))
    elif k == 1:                                 # a gable to the sides
        C(roof, UP + O, P(-W - e, h - .35, d + e), P(W + e, h - .35, d + e), P(W + e, h + j, d * .45), P(-W - e, h + j, d * .45)); C(roof, UP - O, P(-W - e, h - .1, b - .3), P(W + e, h - .1, b - .3), P(W + e, h + j, d * .45), P(-W - e, h + j, d * .45))
        [C(wall, T * q, P(q * W, h, d), P(q * W, h, b), P(q * W, h + j - .1, d * .45)) for q in (-1, 1)]
    elif k == 2:                                 # a lean-to
        C(roof, UP, P(-W - e, h - .3, d + e), P(W + e, h - .3, d + e), P(W + e, h + j, b - .2), P(-W - e, h + j, b - .2)); [C(wall, T * q, P(q * W, h, d), P(q * W, h, b), P(q * W, h + j - .1, b)) for q in (-1, 1)]
    else:                                        # half a pipe
        n = 5 if full else 3; A = [(-math.cos(math.pi * i / n) * (W + .15), h - .1 + math.sin(math.pi * i / n) * W * .72) for i in range(n + 1)]
        for (x0, y0), (x1, y1) in zip(A[:-1], A[1:]):
            C(roof, UP + T * (x0 + x1), P(x0, y0, b), P(x1, y1, b), P(x1, y1, d + e), P(x0, y0, d + e))
        for i in range(1, n):
            C(wall, O, P(0, h - .1, d), P(*A[i], d), P(*A[i + 1], d)) if i < n - 1 else C(wall, O, P(0, h - .1, d), P(*A[i], d), P(W, h - .1, d)); i == 1 and C(wall, O, P(0, h - .1, d), P(-W, h - .1, d), P(*A[1], d))
    lights = ('lampg', 'lampg', 'molten', 'neon', 'lampg', 'bulb')

    def pane(x, y, pw, ph, z=None, q=0):
        m = lights[r.integers(len(lights))]; N = O if q == 0 else T * q
        G = (lambda g, o: [P(x + u * (pw / 2 + g), y + v * (ph / 2 + g), d) + O * o for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) if q == 0 else (lambda g, o: [P(q * W, y + v * (ph / 2 + g), x + u * (pw / 2 + g)) + T * q * o for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        C(m, N, *G(0, .06))
    if not full:
        pane(r.uniform(-W * .3, W * .3), h * .58, min(w * .42, 2.8), 2.0); return
    n = 1 + (w > 7.5); door = r.integers(n + 1)
    for i in range(n + 1):
        x = (i - n / 2) * w / (n + 1)
        if i == door:
            C('night', O, *[P(x + u, y, d) + O * .06 for u, y in ((-.75, 0), (.75, 0), (.75, 2.5), (-.75, 2.5))]); h > 6 and pane(x, h - 1.7, 1.4, 1.5)
        else:
            pane(x, 2.1, 1.5, 1.7); h > 6 and pane(x, h - 1.7, 1.5, 1.5)
    for q in (-1, 1):
        r.random() < .6 and pane(d * .55, h * .5, 1.5, 1.7, q=q)
    if r.random() < .55:                         # its chimney, crooked
        x, z = r.uniform(-W * .6, W * .6), r.uniform(d * .2, d * .6); C.s.tube([P(x, h - .2, z), P(x + r.uniform(-.3, .9), h + j + 2.8, z)], [.40, .46], 'rust', n=4, cap0=False, cap1='molten' if r.random() < .5 else 'night')


def terraces(C, r, R, Y, n, foot=-4.0, seed=0, full=True):
    """The hill they stand on: what the last lot built, and patched. R the radius of each step, Y how high its top is. Gives how far out it is there: at(step, bearing)."""
    out = lambda k, a: R[k] * (1 + .16 * (noise(math.sin(a) * 1.7 + 5, k * .8, math.cos(a) * 1.7 + 5, seed) - .5)); A = [TAU * j / n for j in range(n)]; p = lambda k, a, y: (out(k, a) * math.sin(a), y, out(k, a) * math.cos(a))
    for k in range(len(R)):
        y0 = foot if k == 0 else Y[k - 1]
        for j in range(n):
            a, b = A[j], A[(j + 1) % n]; o = vec(math.sin(a), 0, math.cos(a)); m = ('trock', 'tplate', 'tbrick', 'tunder')[(0 if k == 0 else 1 + (j * 5 // n + k) % 3)]
            C(m, o, p(k, a, y0), p(k, b, y0), p(k, b, Y[k]), p(k, a, Y[k]))
            if k + 1 < len(R):
                C('tdeck', UP, p(k, a, Y[k]), p(k, b, Y[k]), p(k + 1, b, Y[k]), p(k + 1, a, Y[k]))
        if k + 1 == len(R):
            [C('tdeck', UP, (0, Y[k], 0), p(k, A[j], Y[k]), p(k, A[(j + 1) % n], Y[k])) for j in range(n)]
    return out


def girder(s, a, b, w0, w1, bays, r=.20):
    """A lattice seen from the far side of a chasm: four chords, one brace to a bay on each side."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); x = np.cross([0, 1, 0], d) if abs(d[1]) < .95 else np.cross([1, 0, 0], d); x /= np.linalg.norm(x); z = np.cross(d, x)
    at = lambda t, j: a + (b - a) * t + (x * (-1, 1, 1, -1)[j % 4] + z * (-1, -1, 1, 1)[j % 4]) * lerp(w0, w1, t) / 2
    [s.tube([at(0, j), at(1, j)], r, 'iron', n=3, cap0=False, cap1=False) for j in range(4)]; [s.tube([at(k / bays, j + k % 2), at((k + 1) / bays, j + 1 - k % 2)], r * .55, 'rust', n=3, cap0=False, cap1=False) for k in range(bays) for j in range(4)]


# ------------------------------------------------------------------ what's on top
def face(s, y, r=5.4, h=11.0):
    """A furnace somebody has given a face, or that grew one: a grin of fire behind iron teeth."""
    n = 14; s.lathe([(r * .92, y - 1), (r, y + .6), (r, y + h * .62), (r * .90, y + h * .80), (r * .58, y + h * .98), (r * .30, y + h * 1.04)], 'tplate2', n=n, cap0=False); [s.belt((0, y + q, 0), r + .02, r + .02, .5, .16, 'brass', n=n) for q in (.7, h * .60)]
    on = lambda a, t, o=.0: vec((r + o) * math.sin(a), y + t, (r + o) * math.cos(a)); lo = lambda u: 2.1 + 1.5 * abs(u) ** 1.6; hi = lambda u: 3.5 + 1.0 * abs(u) ** 1.4; U = np.linspace(-1, 1, 9); W = .98
    s.mesh(np.array([p for u in U for p in (on(u * W, lo(u), .14), on(u * W, hi(u) + .4 * (1 - u * u), .14))]), [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(8)], 'molten')
    for f in (lo, lambda u: hi(u) + .4 * (1 - u * u)):
        s.tube([on(u * (W + .02), f(u), .18) for u in U], .24, 'iron', n=5)
    for u in np.linspace(-.82, .82, 7):
        s.tube([on(u * W, lo(u), .20), on(u * W, hi(u) + .4 * (1 - u * u), .20)], .15, 'iron', n=4)
    for q in (-1, 1):
        c = on(q * .46, 6.0, .02); d = vec(math.sin(q * .46), 0, math.cos(q * .46)); s.tube([c - d * .4, c + d * .55], [1.15, 1.05], 'brass', n=10); s.tube([c + d * .3, c + d * .66], [.82, .78], 'bulb', n=10); s.box(tuple(c + d * .62 + [0, 1.05, 0]), (2.6, .42, .8), 'iron', rot=(0, math.degrees(q * .46), q * -16))
        s.tube(bend([(q * r * .9, y + 6.6, 0), (q * (r + 2.4), y + 7.4, 0), (q * (r + 3.2), y + 10.4, 0), (q * (r + 2.6), y + 14.0, 0)], 6), [1.05, 1.0, .95, .88, .8, .85, 1.1], "copper", n=7, cap1='molten')
    s.tube([(0, y + h, 0), (.2, y + h + 5.5, 0)], [1.3, 1.0], 'rust', n=8); s.belt((.2, y + h + 5.2, 0), 1.15, 1.15, .7, .2, 'brass', n=8); s.tube([(.2, y + h + 5.4, 0), (.2, y + h + 5.7, 0)], .85, 'molten', n=8)


def stacks(s, y):
    """The works' chimneys, three of them, and their engine house."""
    for k, (x, z, r, h) in enumerate(((-3.4, .4, 1.55, 19.0), (.6, -2.6, 1.8, 25.0), (3.9, 1.0, 1.35, 15.0))):
        s.rings([s.ring((x + q * .4, y + h * t, z), r * f, r * f, 9) for t, f, q in ((-.06, 1.35, 0), (.05, 1.2, 0), (.07, 1.0, 0), (.55, .82, .6), (.90, .70, 1), (.92, .98, 1), (.98, .98, 1), (1, .8, 1))], ('tbrick', 'tplate2', 'tbrick')[k], cap0=False, cap1='molten', crease=25); [s.belt((x + .3 * t, y + h * t, z), r * lerp(1, .74, t), r * lerp(1, .74, t), .45, .12, 'brass', n=9) for t in (.3, .6)]
    s.box((0, y + 2.2, 3.4), (7.4, 4.6, 4.4), 'twall', bevel=.1); s.box((0, y + 4.8, 3.4), (8.2, .5, 5.2), 'troof'); [s.box((q * 2.1, y + 2.5, 5.62), (1.8, 2.0, .10), 'molten') for q in (-1, 1)]; [s.box((q * 2.1, y + 2.5, 5.68), (.14, 2.0, .10), 'iron') for q in (-1, 1)]


def wheels(s, y):
    """Two great cogs in a gantry, meshed."""
    for q in (-1, 1):
        for z in (-2.2, 2.2):
            s.tube([(q * 6.4, y - .5, z), (q * .5, y + 16.8, z)], [.62, .50], 'iron', n=4, cap0=False, cap1=False)
        [s.tube([(q * lerp(6.4, .5, u), y + 17.3 * u - .5, -2.2), (q * lerp(6.4, .5, v), y + 17.3 * v - .5, 2.2)], .24, 'rust', n=3, cap0=False, cap1=False) for u, v in ((.05, .45), (.45, .85))]
    [s.tube([(-4.6, y + 4.8, z), (4.6, y + 4.8, z)], .34, 'rust', n=4, cap0=False, cap1=False) for z in (-2.2, 2.2)]
    s.tube([(0, y + 10.5, -3.2), (0, y + 10.5, 3.4)], .8, 'steel', n=6); gear(s, (0, y + 10.5, 0), 7.6, 1.6, 'brass', 14, spokes=5); gear(s, (8.2, y + 4.1, 0), 3.4, 1.4, 'copper', 7, spokes=4, turn=.2); s.tube([(8.2, y + 4.1, -2.0), (8.2, y + 4.1, 2.0)], .45, 'steel', n=5); [s.tube([(8.2, y - .5, z), (8.2, y + 4.4, z)], .35, 'iron', n=4) for z in (-1.7, 1.7)]
    s.box((0, y + 17.0, 0), (3.4, .9, 6.0), 'iron'); s.blob((0, y + 18.4, 0), (.75, .95, .75), 'bulb', n=6, k=4)


def crane(s, y):
    """A crane with nobody in it, holding up somebody's front door."""
    girder(s, (0, y - .5, 0), (0, y + 18, 0), 2.7, 2.2, 6, r=.24); s.box((0, y + 18.6, .4), (3.4, 2.7, 3.6), 'twall', taper=(.9, .9)); s.box((0, y + 20.1, .4), (4.0, .4, 4.2), 'troof'); s.box((0, y + 18.8, 2.24), (2.4, 1.3, .10), 'lampg'); s.box((0, y + 18.9, -5.2), (2.4, 2.4, 2.2), 'rust')
    girder(s, (0, y + 20.8, -5.6), (0, y + 23.0, 17.5), 1.6, .8, 9, r=.20); s.tube([(0, y + 20, 0), (0, y + 27, .3)], [.4, .2], 'iron', n=5); s.tube([(0, y + 26.8, .3), (0, y + 23.3, 16.5)], .07, 'rope', n=3); s.tube([(0, y + 26.8, .3), (0, y + 21.2, -5.4)], .07, 'rope', n=3); s.blob((0, y + 27.4, .3), .55, 'neon2', n=7, k=4)
    s.tube([(0, y + 22.6, 15.6), (0, y + 11.6, 15.6)], .08, 'rope', n=3); s.ringtube((0, y + 11.1, 15.6), .5, .13, 'brass', n=8, k=4); [s.tube([(0, y + 10.8, 15.6), (q * 1.3, y + 9.0, 15.6)], .06, 'rope', n=3) for q in (-1, 1)]; s.box((0, y + 7.0, 15.6), (2.8, 4.2, .3), 'enam', rot=(0, 16, 3)); s.blob((.9, y + 7.0, 15.9), .20, 'gold', n=6, k=4)


def goo(s, y):
    """A flask of something green, the size of a house, and where it goes."""
    for a in np.arange(5) * TAU / 5 + .3:
        s.tube([(5.0 * math.sin(a), y - .5, 5.0 * math.cos(a)), (3.6 * math.sin(a), y + 5.0, 3.6 * math.cos(a))], [.38, .30], 'iron', n=5)
    s.ringtube((0, y + 4.8, 0), 3.7, .34, 'brass', n=14, k=5, rot=(90, 0, 0)); s.lathe([(1.2, y + 2.6), (3.3, y + 4.2), (4.9, y + 7.2), (4.7, y + 10.2), (3.4, y + 12.4)], 'neon', n=14, cap0='brass'); s.lathe([(3.5, y + 12.3), (2.2, y + 14.0), (1.5, y + 15.2), (1.5, y + 17.4), (2.0, y + 17.8), (2.0, y + 18.4), (1.2, y + 18.4)], 'tcopper', n=12, cap0=False)
    [s.belt((0, y + q, 0), r, r, .5, .16, 'brass', n=14) for q, r in ((7.2, 4.95), (10.2, 4.78))]; [s.tube([(5.0 * math.sin(a), y + 7.0, 5.0 * math.cos(a)), (4.9 * math.sin(a), y + 10.4, 4.9 * math.cos(a))], .16, 'brass', n=4) for a in np.arange(7) * TAU / 7]
    s.tube(bend([(0, y + 16.4, 1.2), (0, y + 16.8, 4.2), (0, y + 14.0, 7.2), (0, y + 6.0, 7.8), (0, y + 1.0, 7.4)], 8), .62, 'copper', n=7); s.tube([(0, y - .5, 7.4), (0, y + 1.4, 7.4)], [1.7, 1.9], 'rust', n=10, cap1='neon')


def clock(s, y):
    """A clock tower, wrong on all four sides."""
    A = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; s.rings([[(a * w + dx, y + q, b * w) for a, b in A] for q, w, dx in ((-1, 3.3, 0), (.4, 2.9, 0), (11.0, 2.5, .5), (11.4, 3.3, .5), (17.0, 3.2, .9), (17.4, 3.9, .9))], 'twall2', cap0=False, crease=20); s.rings([[(a * w + dx, y + q, b * w) for a, b in A] for q, w, dx in ((17.4, 4.1, .9), (19.4, 2.7, 1.1), (24.6, .9, 1.9), (28.4, .08, 3.0))], 'tcopper', crease=20)
    for k in range(4):
        with s.at((.7, y + 14.2, 0), (0, 90 * k, 0)):
            s.tube([(0, 0, 3.1), (0, 0, 3.42)], 2.35, 'lampg', n=14); s.ringtube((0, 0, 3.42), 2.4, .26, 'brass', n=14, k=5); a = 40 + 77 * k; [s.box((q * math.sin(math.radians(b)), q * math.cos(math.radians(b)), 3.5), (.24, 2 * q, .12), 'night', rot=(0, 0, -b)) for b, q in ((a, .95), (a * 5 + 30, .65))]
        with s.at((.25, y + 5.4, 0), (0, 90 * k, 0)):
            s.box((0, 0, 2.72), (1.3, 2.4, .12), 'lampg' if k % 2 else 'molten'); s.box((0, 0, 2.78), (.14, 2.4, .12), 'iron')
    s.blob((3.05, y + 28.6, 0), .45, 'gold', n=7, k=4)


TOPS = (face, stacks, wheels, crane, goo, clock)


def lamps(C, a, b, n, sag):
    """A string of them from here to there."""
    a, b = np.array(a, float), np.array(b, float); P = [a + (b - a) * t - UP * 4 * sag * t * (1 - t) for t in np.linspace(0, 1, n)]; C.s.tube(P[::2] if n % 2 else P, .06, 'night', n=3, cap0=False, cap1=False)
    for k, p in enumerate(P[1:-1]):
        m = ('bulb', 'neon2', 'bulb')[k % 3]; q = [p - UP * .5 + vec(math.cos(u), 0, math.sin(u)) * .42 for u in np.arange(4) * TAU / 4 + .4]; [C(m, q[j] + q[(j + 1) % 4] - 2 * (p - UP * .5) + UP * e, q[j], q[(j + 1) % 4], p - UP * (.5 - e * .55)) for j in range(4) for e in (-1, 1)]


# ------------------------------------------------------------------ the hills
@prop(F, 64, n=6, ground=None)
def Heap(s, i):
    """A hill of shacks, 46 across and 60 to its top terrace; on that 0 a furnace with a face, 1 chimneys, 2 cogs in a gantry, 3 a crane, 4 a flask of goo, 5 a clock. @Rock, Plate, Plate2, Brick, Under, Deck, Wall, Wall2, Roof, Copper; Glow, Neon, Neon2, Paint."""
    mats(s, 99); s.hewn, s.thrift = 0, 5.0; r = np.random.default_rng(710 + i); C = Flats(s); R = [22.5, 18.0, 13.6, 9.4]; H = [15.0, 14.0, 13.0, 12.0]; Y = list(np.cumsum(H) + r.uniform(-1.2, 1.2, 4)); out = terraces(C, r, R, Y, 14, seed=40 + i)
    for k in range(3):                          # the shacks on the steps, their backs to the next
        m = (13, 10, 7)[k]; skip = r.integers(m)
        for j in range(m):
            a = TAU * (j + .5 * (k % 2) + r.uniform(-.12, .12)) / m
            if j == skip:                       # a gap, with a sign in it instead
                q = out(k + 1, a) + .3; c = vec(math.sin(a), 0, math.cos(a))
                with s.at(tuple(c * q + [0, Y[k] + 6.5, 0]), (0, math.degrees(a), 0)):
                    s.box((0, 0, .3), (6.4, 4.4, .4), 'night'); [s.box((0, e * 2.3, .4), (6.9, .35, .7), 'brass') for e in (-1, 1)]; P = [(2.4 * math.sin(t * 1.0 + i), 1.5 * math.sin(t * 2.0 + i * 1.3 + k)) for t in np.linspace(0, TAU, 13)]; s.tube([(x, y_, .66) for x, y_ in P], .19, ('neon2', 'neon')[(i + k) % 2], n=3, cap0=False, cap1=False)
                continue
            w, h = r.uniform(6.6, 9.4), r.uniform(5.4, 9.6); d = 5.2 + r.uniform(-.6, 1.6); shack(C, vec(math.sin(a), 0, math.cos(a)) * (out(k + 1, a) - .5) + UP * Y[k], a, w, d, h, r)
    for k in range(3):                          # ladders of steps from terrace to terrace, pipes down the walls
        for q in range(2):
            a = r.uniform(0, TAU); o = out(k + 1, a) + .5; c, t = vec(math.sin(a), 0, math.cos(a)), vec(math.cos(a), 0, -math.sin(a)); s.tube([c * o + UP * (Y[k] - .3), c * o + UP * (Y[k + 1] + 1.5)], .55, ('copper', 'rust')[q], n=5, cap0=False)
    for q in range(2):
        a = r.uniform(0, TAU); b = a + r.uniform(1.6, 2.6); lamps(C, vec(math.sin(a), 0, math.cos(a)) * 6 + UP * (Y[3] + 9), vec(math.sin(b), 0, math.cos(b)) * 17 + UP * (Y[1] + 9), 11, 3.5)
    TOPS[i](s, Y[3]); C.done()
    n = 3 if i != 4 else 2                      # and round the machine's feet, whoever minds it
    D = Flats(s)
    for j in range(n):
        a = math.pi + (j - (n - 1) / 2) * 1.15; shack(D, vec(math.sin(a), 0, math.cos(a)) * 4.6 + UP * Y[3], a, 5.2, 4.2, r.uniform(4.2, 6.0), r, back=True, deep=.2)
    D.done()


@prop(F, 32, n=4, ground=None)
def Mound(s, i):
    """The same a long way off: the same size, a fifth of the work. On top 0 chimneys, 1 a tank, 2 a clock's spire, 3 a cog. Slots as Heap."""
    mats(s, 99); s.hewn, s.thrift = 0, 9.0; r = np.random.default_rng(760 + i); C = Flats(s); R = [22.0, 15.5, 9.0]; Y = [18.0, 36.0, 52.0]; out = terraces(C, r, R, Y, 8, seed=60 + i, full=False)
    for k in range(2):
        m = (9, 6)[k]
        for j in range(m):
            a = TAU * (j + .5 * k + r.uniform(-.1, .1)) / m; shack(C, vec(math.sin(a), 0, math.cos(a)) * (out(k + 1, a) - .5) + UP * Y[k], a, r.uniform(8.0, 10.5), 6.8, r.uniform(7.5, 12.0), r, full=False)
    y = Y[2]
    if i == 0:
        [s.tube([(x, y - 1, z), (x + .5, y + h, z)], [1.9, 1.3], 'rust', n=6, cap1='molten') for x, z, h in ((-3.5, 0, 20), (2.5, -2, 26), (3.0, 4, 15))]
    elif i == 1:
        s.lathe([(5.0, y - .5), (5.4, y + 9), (4.4, y + 12), (.3, y + 15.5)], 'tplate2', n=8, cap0=False); s.belt((0, y + 5, 0), 5.3, 5.3, 1.6, .3, 'neon', n=8)
    elif i == 2:
        s.rings([[(a * w + dx, y + q, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, w, dx in ((-1, 3.4, 0), (14, 2.8, .4), (14.4, 3.8, .4), (27, .1, 2.4))], 'tcopper', cap0=False, crease=20); [s.box((q * 3.0 + .3, y + 10, 0), (.3, 3.6, 3.6), 'lampg') for q in (-1, 1)]; [s.box((.3, y + 10, q * 3.0), (3.6, 3.6, .3), 'lampg') for q in (-1, 1)]
    else:
        gear(s, (0, y + 8.5, 0), 8.2, 1.6, 'brass', 12, spokes=4); [s.tube([(q * 5, y - 1, e * 1.8), (0, y + 9, e * 1.8)], .5, 'iron', n=4) for q in (-1, 1) for e in (-1, 1)]
    C.done()


@prop(F, 64, n=4, ground=None)
def Cling(s, i):
    """Two or three shacks on a deck bracketed to a mountain's side: 15 wide, the slope behind it (at z 0, falling away in front), the deck at y 0. @Wall, Wall2, Roof, Copper, Deck; Glow, Neon, Neon2, Paint."""
    mats(s, 9); s.hewn, s.thrift = 0, 3.0; r = np.random.default_rng(790 + i); C = Flats(s); W, D = (7.5, 6.8, 8.2, 5.5)[i], 8.4
    s.box((0, -.25, D / 2 - 2.0), (2 * W, .5, D + 4), 'tdeck'); s.box((0, -.30, D + .1), (2 * W + .3, .7, .3), 'brass'); [s.tube([(x, -.4, D - .5), (x, -8.0, -1.5)], .30, 'iron', n=4) for x in np.linspace(-W + .8, W - .8, 4)]; [s.tube([(q * (W - .8), -9.5, -3.0), (q * (W - .8), -.4, 4.0)], .22, 'rust', n=4) for q in (-1, 1)]
    spots = ((-3.6, 7.0, 7.4), (3.7, 6.4, 5.6)) if i != 3 else ((0, 8.4, 8.6),)
    for x, w, h in spots:
        shack(C, (x, 0, -3.0), 0, w, 7.4, h, r, deep=.1, back=True)
    if i in (0, 2):                             # another on their roofs, a stair up to it
        shack(C, (r.uniform(-1.5, 1.5), 8.8, -4.0), 0, 6.0, 6.2, 5.6, r, deep=2.6, back=True)
    P = np.linspace(-W + .1, W - .1, 7); s.tube([(x, 1.15, D) for x in P], .07, 'brass', n=4); [s.tube([(x, 0, D), (x, 1.15, D)], .06, 'brass', n=3) for x in P]
    if i == 1:
        s.tube([(0, 0, 1.0), (0, 11.0, .6)], .8, 'copper', n=7); s.tube([(0, 11.0, .6), (0, 11.4, .6)], 1.1, 'molten', n=7)
    if i == 3:
        gear(s, (0, 13.0, -.5), 4.2, .9, 'copper', 12, spokes=5, rot=(0, 180, 0))
    lamps(C, (-W, 6.0, D - .6), (W, 6.4, D - .6), 9, 1.2); [s.tube([(q * W, 0, D - .6), (q * W, 6.3, D - .6)], .12, 'iron', n=4) for q in (-1, 1)]; C.done()
