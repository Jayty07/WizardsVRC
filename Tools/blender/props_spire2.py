"""The bosses' towers (family Spire), part 2: what each boss has made of the room at the top (Set<Key>, by the encounter's key in the world's data), in the room's own frame.
The middle is kept clear (12.6 m out), the way in at bearing 180 and the way out at 207 too; the biggest thing stands at 0, behind the boss. Metres, y up."""
import math

import numpy as np

from props import prop
from props_quest import barrel, book, chain, chest, crate, face, flat, gauge, gear, ring, rock, turned, wheel
from props_spire import F, PIERS, R, TAU, candle, fixed, mats as roommats, polar, star, trim
from psxkit.paint import C
from psxkit.sculpt import bend

V = lambda *a: np.array(a, float)


def bay(s, b, r=R, k=1.3):
    """As in part 1, but what's put there is k times as big: these are big rooms."""
    return s.at(polar(r, b), (0, b + 180, 0), k)


def room(fn):
    def make(s): mats(s); fn(s); trim(s)
    make.__name__ = fn.__name__; make.__doc__ = fn.__doc__
    return prop(F, 128, ground=None, colours=64)(make)


def mats(s):
    roommats(s); s.paint('rose', 'cloth', C(.80, .20, .34), folds=1); s.paint('moss', 'plain', C(.36, .46, .22), brush=.5); s.paint('briar', 'wood', (.34, .27, .20)); s.paint('cactus', 'cloth', C(.34, .52, .32), folds=3); s.paint('ice', 'stone', C(.66, .84, .96), crack=5); s.paint('brick', 'stone', C(.58, .30, .24), crack=6); s.paint('navy', 'cloth', C(.18, .22, .40), folds=1); s.paint('canvas', 'cloth', C(.72, .70, .66), folds=2); s.paint('copper', 'metal', (.86, .50, .30)); s.paint('sand', 'plain', C(.82, .64, .42), brush=.4); s.paint('glass', 'plain', C(.36, .50, .54), brush=.25)


# ------------------------------------------------------------------ bits they share
def lamp(s, p, k=1.0, lit=False, m='iron', glass=None, hang=0.0):
    """A street lantern somebody has taken off its post."""
    x, y, z = p; g = 'glow' if lit else glass or 'glass'
    s.rings([ring(q * k, y + h * k, 6, x, z) for q, h in ((.20, 0), (.24, .07), (.17, .11))], m, crease=20); s.rings([ring(q * k, y + h * k, 6, x, z) for q, h in ((.15, .11), (.22, .50))], g, cap0=False, cap1=False, crease=20); s.rings([ring(q * k, y + h * k, 6, x, z) for q, h in ((.28, .50), (.13, .70), (.05, .76), (.05, .84))], m, crease=20)
    [s.tube([(x + .16 * k * math.cos(a), y + .1 * k, z + .16 * k * math.sin(a)), (x + .235 * k * math.cos(a), y + .5 * k, z + .235 * k * math.sin(a))], .018 * k, m, n=3) for a in np.arange(6) * TAU / 6]; hang and s.tube([(x, y + .84 * k, z), (x, y + .84 * k + hang, z)], .02 * k, 'iron', n=3)


def candles(s, x, z, n=9, seed=0, y=0.0, lit=0, spread=.6):
    """Candle ends in a pool of their own wax."""
    g = np.random.default_rng(seed); flat(s, [(x + spread * 1.25 * g.uniform(.8, 1.15) * math.cos(a), z + spread * 1.1 * g.uniform(.8, 1.15) * math.sin(a)) for a in np.arange(9) * TAU / 9], y + .03, 'cream')
    for i in range(n): a, q = g.uniform(0, TAU), spread * math.sqrt(g.uniform(0, 1)); candle(s, x + q * math.cos(a), y + .02, z + q * math.sin(a), g.uniform(.12, .62), g.uniform(.05, .10), 'cream' if i % 3 else 'bone', i < lit)


def heap(s, x, z, r, h, m, seed=0, n=11, y=0.0):
    g = np.random.default_rng(seed); s.rings([[(x + r * q * g.uniform(.86, 1.12) * math.cos(TAU * k / n), y + h * t * g.uniform(.95, 1.05), z + r * q * g.uniform(.86, 1.12) * math.sin(TAU * k / n)) for k in range(n)] for q, t in ((1, 0), (.86, .30), (.55, .68), (.16, 1.0))], m, cap0=False, crease=24)


def sack(s, x, z, k=1.0, m='sack', a=0, y=0.0):
    with s.at((x, y, z), (0, a, 0)): turned(s, tuple((q * k, h * k) for q, h in ((.26, 0), (.36, .16), (.34, .42), (.16, .62), (.09, .68), (.17, .80))), m, n=8); s.ringtube((0, .68 * k, 0), .10 * k, .025 * k, 'dark', n=7, k=3, rot=(90, 0, 0))


def banner(s, x, y, w, h, m, z=.16, mark=None, pole='wood'):
    """A hanging, its foot cut to a swallow's tail, on a pole along the wall."""
    s.tube([(x - w * .62, y, z), (x + w * .62, y, z)], .05, pole, n=5); [s.blob((x + q * w * .62, y, z), (.09, .09, .09), 'gold', n=6, k=4) for q in (-1, 1)]
    s.sheet(lambda u, v: (x + w * (u - .5), y - h * v * (1 - .16 * (1 - abs(2 * u - 1)) * (v > .9)), z + .03 + .05 * math.sin(u * 9 + v * 2)), 6, 5, .02, m); mark and mark(x, y - h * .42, z + .11)


def disc(s, x, y, z, q, m, d=.05, n=12, back=None):
    s.rings([[(x + r * math.cos(TAU * k / n), y + r * math.sin(TAU * k / n), zz) for k in range(n)] for r, zz in ((q, z), (q, z + d))], m, cap0=False, crease=24)


def table(s, x, z, w=1.8, d=1.0, h=.82, m='plank', leg='wood', a=0):
    with s.at((x, 0, z), (0, a, 0)): s.box((0, h, 0), (w, .09, d), m); s.box((0, h - .11, 0), (w - .16, .12, d - .16), leg); [s.box((q * (w / 2 - .1), h / 2, e * (d / 2 - .1)), (.11, h, .11), leg, taper=(1.15, 1.15)) for q in (-1, 1) for e in (-1, 1)]


def stool(s, x, z, h=.5, m='wood', y=0.0): turned(s, ((.22, h - .07), (.25, h - .04), (.24, h)), m, x, z, n=8); [s.tube([(x + .15 * math.cos(a), y + h - .07, z + .15 * math.sin(a)), (x + .23 * math.cos(a), y, z + .23 * math.sin(a))], .035, m, n=4) for a in np.arange(3) * TAU / 3 + .3]


def coil(s, x, z, r=.42, n=4, m='sack', y=0.0): [s.ringtube((x, y + .05 + .085 * i, z), r * (1 - .03 * i), .05, m, n=11, k=4, rot=(90, 0, 0)) for i in range(n)]


def leaves(s, P, m='leaf', k=.22, seed=0):
    """Leaves in pairs along a stem."""
    g = np.random.default_rng(seed); P = [V(*p) for p in P]
    for i in range(1, len(P)):
        for q in (-1, 1):
            d = P[i] - P[i - 1]; d = d / max(1e-6, np.linalg.norm(d)); side = np.cross(d, V(0, 1, .2)); side = side / max(1e-6, np.linalg.norm(side)) * q; up = V(0, .4, 0) + side; up = up / np.linalg.norm(up); w = k * g.uniform(.8, 1.25); a = P[i]; s.mesh(np.array([a, a + up * w + d * w * .5, a + up * w * 2.1, a + up * w - d * w * .5]), [(0, 1, 2, 3), (3, 2, 1, 0)], m, orient=False)


def rose(s, p, k=.22, m='rose'): x, y, z = p; [s.rings([[(x + k * q * math.cos(TAU * i / 6 + t), y + k * h, z + k * q * math.sin(TAU * i / 6 + t)) for i in range(6)] for q, h in ((.35 * w, 0), (1.0 * w, .55), (.8 * w, .9))], m, crease=14, cap1=False) for w, t in ((1, 0), (.62, .5))]; s.blob((x, y + k * .72, z), (k * .34, k * .36, k * .34), 'orange', n=5, k=3)


def thorns(s, P, r, n=10, seed=0, m='bone', L=.34):
    g = np.random.default_rng(seed); P = [V(*p) for p in P]
    for i in range(n): j = int(g.integers(0, len(P) - 1)); f = g.uniform(); p = P[j] + (P[j + 1] - P[j]) * f; d = V(*g.normal(size=3)); t = P[j + 1] - P[j]; d -= t * (d @ t) / max(1e-9, t @ t); d /= max(1e-6, np.linalg.norm(d)); s.spike(tuple(p + d * r * .7), tuple(p + d * (r + L)), r * .28, m, n=4, steps=1)


def shelf(s, w, ys, d=.5, m='wood', side=True, z=.12, top=None):
    """Shelves against the wall: boards at the heights ys between two uprights."""
    H = top or ys[-1] + .7; side and [s.box((q * w / 2, H / 2, z + d / 2), (.12, H, d), m) for q in (-1, 1)]; [s.box((0, y, z + d / 2), (w, .07, d), m) for y in ys]; s.box((0, H, z + d / 2), (w + .24, .10, d + .08), m)


# ================================================================== Starfall Isle
@room
def SetBriarwick(s):
    """Old Briarwick has slept here since before there was a wall to break: a root as thick as a cart has come through the stones and gone all round the room, there's a bed of moss and petals in its crook, roses on everything, and what was once a gardener's bothy is somewhere underneath."""
    A = [polar(16.0, 292, 0), polar(14.9, 306, 2.0), polar(15.2, 322, 4.7), polar(14.5, 338, 6.5), polar(14.2, 0, 7.3), polar(14.6, 20, 6.6), polar(15.3, 36, 5.2), polar(14.8, 50, 3.0), polar(15.4, 64, .6), polar(16.0, 70, -.4)]; P = bend(A, 22); L = [.95 - .62 * abs(2 * i / 22 - .75) ** 1.4 * .7 for i in range(23)]; s.tube(P, [max(.28, l) for l in L], 'briar', n=9); thorns(s, P, .72, 26, 1, L=.55)
    for k, (b, t, h) in enumerate(((318, 346, 2.6), (12, 40, 3.2), (300, 278, 4.2), (60, 92, 3.6), (345, 330, 4.4))):                    # lesser stems, winding off it
        Q = bend([polar(14.9, b, .1), polar(14.2, b + (t - b) * .3, h * .8), polar(15.4, b + (t - b) * .7, h * .55), polar(15.2, t, h * 1.35)], 9); s.tube(Q, [.24 - .02 * i for i in range(10)], 'briar', n=6); thorns(s, Q, .14, 9, k, L=.24); leaves(s, Q, 'leaf', .24, k); [rose(s, tuple(q + V(0, .12, 0)), .26, ('rose', 'cream', 'rose')[k % 3]) for q in Q[3::3]]
    with bay(s, 0, 14.4, 1.2):                    # his bed
        for k in range(9): a = TAU * k / 9; Q = [(2.9 * math.cos(a + d) * (1.05 if j != 1 else 1), .22 + .5 * (j == 1), 1.15 * math.sin(a + d)) for j, d in enumerate((0, .45, .9))]; s.tube(bend(Q, 4), [.26, .30, .30, .26, .16], 'briar', n=6)
        s.rings([[(q * 2.7 * math.cos(TAU * k / 14), y, q * 1.05 * math.sin(TAU * k / 14)) for k in range(14)] for q, y in ((1, .05), (.95, .38), (.6, .30), (.2, .24))], 'moss', cap0=False, crease=60); g = np.random.default_rng(4)
        for i in range(16): x, z = g.uniform(-2.1, 2.1), g.uniform(-.65, .65); a = g.uniform(0, TAU); s.mesh(np.array([(x + .15 * math.cos(a + d), .42 + .03 * (j % 2), z + .13 * math.sin(a + d)) for j, d in enumerate((0, 1.6, 3.1, 4.7))]), [(0, 1, 2, 3)], 'rose', orient=False)
    for i in range(2, 21):
        p = V(*P[i]); d = V(*P[min(22, i + 1)]) - V(*P[max(0, i - 1)]); d /= np.linalg.norm(d); up = V(0, 1, 0) - d * d[1]; up /= np.linalg.norm(up); q = max(.28, L[i]); into = -V(p[0], 0, p[2]) / np.hypot(p[0], p[2])
        s.blob(tuple(p + up * q * .74), (q * .78, q * .34, q * .78), 'moss', n=7, k=3); leaves(s, [tuple(p + up * q * .8), tuple(p + up * q * 1.0 + into * q * .8), tuple(p + up * q * .2 + into * q * 1.25), tuple(p - up * q * .8 + into * q * 1.3)], 'leaf', .34, i)
        i % 2 == 0 and rose(s, tuple(p + up * q * .55 + into * q * .85), .62, ('rose', 'cream', 'orange')[(i // 2) % 3])
    g = np.random.default_rng(9)
    with bay(s, 292, 15.6):                    # where it came in: a hole, and what came out of it
        fixed(s, [(1.7 * math.cos(a) * q, 1.5 + 1.8 * math.sin(a) * q, .36) for a, q in zip(np.arange(9) * TAU / 9, (1, .8, 1.1, .85, 1, .9, 1.1, .8, 1))], [tuple(range(9))], 'void'); [s.box((g.uniform(-2.2, 2.2), .22 + .3 * (i % 3 == 0), .7 + g.uniform(0, 1.6)), (.8, .44, .5), 'rib', rot=(g.uniform(-14, 14), g.uniform(0, 180), g.uniform(-14, 14))) for i in range(9)]
    with bay(s, 90, 15.7):                    # the bothy: a potting bench, half swallowed
        table(s, 0, .5, 3.0, .9, .9); [turned(s, ((.13 * k, .95), (.20 * k, .95 + .34 * k), (.23 * k, .95 + .36 * k), (.23 * k, .95 + .44 * k)), 'mud', x, .5, n=8) for x, k in ((-1.1, 1), (-.62, .8), (-.2, 1.1), (.9, .9))]; [leaves(s, [(x, 1.3, .5), (x + .04, 1.6, .5), (x - .03, 1.85, .52)], 'leaf', .16, i) for i, x in enumerate((-1.1, -.2, .9))]; shelf(s, 2.9, (1.9, 2.5), .34, 'plank', top=3.0); [turned(s, ((.10, y), (.16, y + .26), (.17, y + .32)), 'mud', x, .28, n=7) for x, y in ((-1.1, 1.94), (-.6, 1.94), (.3, 1.94), (.95, 2.54), (-.2, 2.54))]
        turned(s, ((.24, 0), (.26, .42), (.20, .5)), 'verd', 1.9, 1.0, n=9); s.tube(bend([(2.1, .1, 1.0), (2.45, .4, 1.0), (2.65, .56, 1.0)], 3), .05, 'verd', n=5); s.tube(bend([(1.72, .42, 1.0), (1.5, .7, 1.0), (1.9, .78, 1.0)], 4), .03, 'verd', n=4); [s.tube([(x, .05, .9), (x - .1, 1.75, .3)], .035, 'wood', n=5) for x in (-1.9, -2.2)]; s.box((-1.88, .22, .92), (.30, .44, .05), 'steel', rot=(-18, 0, 0)); [s.tube([(-2.32 + .08 * i, .02, .95), (-2.32 + .08 * i, .3, .88)], .012, 'steel', n=3) for i in range(4)]; sack(s, 2.5, .45, .9)
    with bay(s, 45, 15.2):                    # a sundial, tipped over
        turned(s, ((.62, 0), (.62, .14), (.42, .22), (.32, .7)), 'rib', -.4, .9, n=8)
        with s.at((.6, .30, 1.1), (62, 30, 0)): turned(s, ((.62, 0), (.66, .12), (.60, .16)), 'rib', n=10); s.mesh(np.array([(0, .16, -.3), (0, .16, .3), (0, .55, .3)]), [(0, 1, 2), (2, 1, 0)], 'verd', orient=False)
        heap(s, 1.6, .6, .9, .35, 'dirt', 3)
    for b, r in ((247.5, 13.6), (135, 14.6), (232, 14.6), (320, 13.1), (38, 13.0)):                    # toadstools
        with bay(s, b, r):
            for i in range(5): x, z, k = g.uniform(-1.1, 1.1), g.uniform(-.6, .7), g.uniform(.35, 1.0); turned(s, ((.09 * k, 0), (.06 * k, .34 * k), (.05 * k, .42 * k)), 'cream', x, z, n=6); turned(s, ((.05 * k, .40 * k), (.30 * k, .38 * k), (.25 * k, .52 * k), (.10 * k, .62 * k)), ('charm', 'red', 'orange')[i % 3], x, z, n=8)
    with bay(s, 135, 15.6):                    # beehives, still lived in
        s.box((0, .32, .3), (2.6, .10, .8), 'plank'); [s.box((x, .15, .3), (.12, .3, .6), 'wood') for x in (-1.1, 1.1)]
        for x in (-.8, .05, .85): [s.ringtube((x, .44 + .11 * i, .3), q, .07, 'sand', n=10, k=4, rot=(90, 0, 0)) for i, q in enumerate((.34, .36, .35, .30, .22, .12))]; s.rings([[(x + .07 * math.cos(a), .5 + .08 * math.sin(a), zz) for a in np.arange(6) * TAU / 6] for zz in (.72, .74)], 'void', cap0=False)
    for k, b in enumerate(PIERS):                    # ivy up every pier
        if b in (202.5,): continue
        with bay(s, b, 15.1):
            Q = [(.55 * math.sin(i * 1.1 + k), .3 + .55 * i, .18 + .06 * math.cos(i)) for i in range(5 + (k * 5) % 6)]; s.tube(Q, .035, 'briar', n=3); leaves(s, Q, 'leaf', .20, k + 20)


@room
def SetSnuffer(s):
    """Ashwick's hoard: every lantern off Lantern Row, put out and set on a shelf; candles by the thousand, in drifts, and none of them lit; his snuffers in a rack; planks nailed over the windows. The only light he keeps is the one that eats the others."""
    with bay(s, 0, 14.4):                    # the Hollow Lantern, on its steps, chained
        for i, (w, d) in enumerate(((5.0, 3.0), (4.0, 2.3), (3.0, 1.7))): s.box((0, .16 + .3 * i, 0), (w, .32, d), 'slag', bevel=.05)
        y = .92; s.rings([ring(q, y + h, 8) for q, h in ((1.0, 0), (1.25, .18), (.95, .42))], 'iron', crease=20); s.rings([ring(q, y + h, 8) for q, h in ((1.5, 2.6), (1.52, 2.78), (.95, 3.4), (.35, 3.9), (.25, 4.4), (.40, 4.5), (.02, 4.95))], 'iron', crease=20)
        for a in np.arange(8) * TAU / 8 + TAU / 16: c, n = math.cos(a), math.sin(a); s.tube([(.92 * c, y + .3, .92 * n), (1.24 * c, y + 2.7, 1.24 * n)], .075, 'iron', n=4); s.spike((1.44 * c, y + 2.7, 1.44 * n), (1.80 * c, y + 3.35, 1.80 * n), .10, 'iron', n=4, curl=(0, .2, 0))
        s.rings([[(q * x, y + 1.5 + 1.1 * yy, q * z) for x, _, z in ring(1, 0, 6)] for q, yy in ((.05, -.9), (.50, -.1), (.05, .9))], 'charm', crease=10); [s.rings([[(.80 * math.cos(a) + q * x, y + 1.5 + .5 * math.sin(a * 2) + .30 * yy, .80 * math.sin(a) + q * z) for x, _, z in ring(1, 0, 4)] for q, yy in ((.02, -1), (.13, 0), (.02, 1))], 'void', crease=10) for a in np.arange(7) * TAU / 7]; s.ringtube((0, y + 1.5, 0), .98, .035, 'iron', n=16, k=4, rot=(90, 0, 0)); [chain(s, [(q * 1.5, y + 2.8, .2), (q * 5.2, 6.4, -.6)], .10, 'iron') for q in (-1, 1)]; [chain(s, [(q * 1.2, y + .2, .9), (q * 3.0, .1, 1.5)], .09, 'iron') for q in (-1, 1)]; [candles(s, q * x, z, 12, i, 0, 0, .55) for q in (-1, 1) for i, (x, z) in enumerate(((3.1, .9), (3.9, .0)))]
    for b in (45, 315, 90, 270):                    # the shelves
        with bay(s, b, 15.9):
            w = 6.6 if b in (45, 315) else 5.4; g = np.random.default_rng(b); shelf(s, w, (.12, 1.12, 2.12, 3.12), .62, 'dark', top=4.1, z=.35); [s.box((x, 2.0, .62), (.07, 4.0, .5), 'dark') for x in (-w / 6, w / 6)]
            for y in (.16, 1.16, 2.16, 3.16):
                for x in np.arange(-w / 2 + .42, w / 2 - .2, .62): g.uniform() < .86 and lamp(s, (x + g.uniform(-.06, .06), y, .66), g.uniform(.72, .98), False, ('iron', 'brass', 'verd', 'iron')[int(g.integers(4))])
    with bay(s, 67.5, 13.9): candles(s, 0, 0, 16, 7, 0, 0, .9)
    with bay(s, 292.5, 13.9): candles(s, 0, 0, 16, 8, 0, 0, .9)
    with bay(s, 135, 15.3):                    # his chair, his bed of candle-boxes, and the snuffers
        [s.box((x, h / 2, z), (.12, h, .12), 'dark') for x in (-.5, .5) for z, h in ((-.1, 2.3), (.8, .95))]; s.box((0, .62, .35), (1.05, .12, 1.0), 'dark'); s.box((0, 1.5, -.1), (.95, 1.6, .08), 'plum'); s.box((0, .73, .38), (.9, .12, .85), 'plum', bevel=.04); [s.box((x, .95, .35), (.10, .08, .95), 'dark') for x in (-.5, .5)]; lamp(s, (0, 2.25, -.1), .7)
        [s.tube([(1.6 + .32 * i, .04, .6), (1.7 + .34 * i, 3.1 + .2 * (i % 2), -.1)], .035, 'wood', n=5) for i in range(5)]; [s.rings([ring(q, 3.1 + .2 * (i % 2) + h, 7, 1.7 + .34 * i, -.1) for q, h in ((.16, -.05), (.12, .16), (.03, .36))], 'brass', cap0=False, crease=20) for i in range(5)]; s.box((2.35, 1.5, .15), (2.0, .10, .12), 'dark'); crate(s, 1.3, .6, .8, at=(-1.8, 0, .4), a=8, lid=False, inside='cream'); candles(s, -1.8, .4, 9, 12, .30, 0, .34)
    with bay(s, 225, 15.4):                    # lamp-posts, stacked like logs
        for i, (y, x) in enumerate(((.12, 0), (.12, .32), (.12, .64), (.36, .16), (.36, .48))): s.tube([(-2.6 + .2 * i, y, .3 + x), (1.9 + .15 * i, y, .3 + x)], .10, 'verd' if i % 2 else 'iron', n=7); lamp(s, (2.1 + .15 * i, y - .2, .3 + x), .6)
        heap(s, -1.2, 1.6, .8, .5, 'cream', 3); candles(s, -1.2, 1.6, 8, 21, .38, 0, .35)
    for b in (45, 90, 135, 225, 270, 315):                    # the boarded windows
        with bay(s, b, 16.3):
            g = np.random.default_rng(b + 1); [s.box((g.uniform(-.15, .15), y, .5), (3.0, .34, .07), ('plank', 'wood')[i % 2], rot=(0, 0, g.uniform(-13, 13))) for i, y in enumerate((5.2, 6.1, 7.0, 8.0))]
    for k, b in enumerate((22.5, 337.5, 112.5, 247.5, 157.5)):                    # the ones he hasn't room for hang from the piers
        for i in range(3): p = polar(14.4 - .5 * i, b + (i - 1) * 4, 5.0 + .6 * ((i + k) % 3)); lamp(s, p, .9, False, ('iron', 'brass')[(i + k) % 2], hang=2.2 - .3 * i)


@room
def SetGrell(s):
    """Captain Grell couldn't bear to be ashore, so she had the stern of her old ship hauled up here plank by plank: the great cabin's windows, the wheel, the desk with the manifests; cargo she can't move since the harbour was watched; a rowing boat slung from the wall and her anchor propped beside it."""
    with bay(s, 0, 15.2, 1.05):                    # the stern
        g = lambda x: .55 - .05 * x * x
        for i in range(9): y = .2 + .46 * i if i < 3 else 4.1 + .46 * (i - 3); s.tube(bend([(-5.6, y + .5, g(5.6) - .5 + .2), (-2.8, y + .1, g(2.8)), (0, y, g(0)), (2.8, y + .1, g(2.8)), (5.6, y + .5, g(5.6) - .5 + .2)], 8), .25, 'wood' if i % 2 else 'plank', n=4, power=1.0, phase=math.pi / 4)
        for i in range(-2, 3):                    # five windows, each leaning a little more
            x = 1.9 * i; z = g(x); [s.tube([(x + q * .82, 1.35 + .02 * x * x, z), (x + q * .74, 3.85 + .02 * x * x, z + .02)], .11, 'gold', n=5) for q in (-1, 1)]; s.rings([[(x + cx, 1.4 + cy, z - .06 + zz) for cx, cy in ((-.74, 0), (.74, 0), (.68, 2.0), (0, 2.45), (-.68, 2.0))] for zz in (0, .02)], 'glow', cap0=False); [s.box((x, 1.4 + y, z), (1.42, .06, .07), 'wood') for y in (.7, 1.4)]; [s.tube([(x + q * .70, 1.45 + dy, z + .01), (x + q * .70 - q * min(1.4, 2.1 - dy) * 1.0, 1.45 + dy + min(1.4, 2.1 - dy), z + .01)], .022, 'dark', n=3) for q in (-1, 1) for dy in (0, .47, .94, 1.41)]; [s.tube([(x + q * .70 - q * e, 1.45, z + .01), (x + q * -.70, 1.45 + 1.4 - e, z + .01)], .022, 'dark', n=3) for q in (-1, 1) for e in (.47, .94)]
        s.tube(bend([(-5.4, 1.5, .1), (0, 1.12, .95), (5.4, 1.5, .1)], 8), .13, 'gold', n=5); [s.tube(bend([(x, 1.2, g(x) + .1), (x, .75, g(x) + .5), (x, .2, g(x))], 3), .07, 'gold', n=4) for x in np.arange(-4.5, 4.6, .9)]; [lamp(s, (x, 6.75, .3), 1.5, True, 'brass') for x in (-3.4, 0, 3.4)]; [s.rings([[(q * x + cx, 5.45 + q * y, .84 + zz) for x, y in star(1, .8, 7)] for q, zz in ((.62, 0), (.5, .12))], 'gold', crease=20) for cx in (-2.4, 2.4)]
    with bay(s, 0, 13.5, 1.1):                    # her desk and the wheel
        table(s, 1.5, .1, 2.4, 1.1, .86, 'wood', 'dark'); [s.box((1.5 + dx, .925, .1 + dz), (.44, .02, .32), 'page', rot=(0, a, 0)) for dx, dz, a in ((-.7, .1, 12), (-.2, -.15, -20), (.35, .12, 40))]; book(s, (2.3, .98, .1), .36, .46, .1, 'red', rot=(90, 20, 0)); candle(s, 1.0, .91, -.25, .25); turned(s, ((.09, .9), (.09, 1.1), (.03, 1.18), (.03, 1.28)), 'verd', 2.55, -.25, n=7); turned(s, ((.4, 0), (.3, .3), (.24, 1.0)), 'dark', -1.8, 0, n=8)
        s.box((-1.8, 1.15, 0), (.3, .8, .4), 'dark'); wheel(s, (-1.8, 1.45, .32), .92, 'wood', spokes=8, hub='brass', t=.11); [s.tube([(-1.8 + .9 * math.cos(a), 1.45 + .9 * math.sin(a), .32), (-1.8 + 1.18 * math.cos(a), 1.45 + 1.18 * math.sin(a), .32)], .045, 'wood', n=5) for a in np.arange(8) * TAU / 8]
    with bay(s, 45, 15.3):                    # cargo
        [crate(s, w, h, d, at=(x, y, z), a=a) for w, h, d, x, y, z, a in ((1.6, 1.2, 1.3, -1.7, 0, .6, 4), (1.4, 1.1, 1.2, .1, 0, .5, -8), (1.7, 1.3, 1.3, 2.0, 0, .7, 6), (1.3, .9, 1.1, -1.4, 1.27, .6, 14), (1.2, .9, 1.1, 1.0, 1.24, .55, -5), (1.0, .8, .9, -.2, 2.2, .5, 20))]; [barrel(s, x, z, .40, 1.05) for x, z in ((-2.9, 1.2), (3.2, 1.0), (.4, 1.9))]
        Q = lambda u, v: (-2.6 + 5.0 * u, 3.4 - 2.6 * v + .5 * math.sin(math.pi * u), .9 + .5 * v + .25 * math.sin(5 * u + 3 * v)); [s.tube([Q(u, v) for v in np.linspace(0, 1, 5)], .022, 'sack', n=3) for u in np.linspace(0, 1, 9)]; [s.tube([Q(u, v) for u in np.linspace(0, 1, 9)], .022, 'sack', n=3) for v in np.linspace(0, 1, 6)]
    with bay(s, 315, 15.2):                    # the rowing boat, slung
        for q in (-1, 1): s.tube(bend([(q * 2.3, 6.4, .1), (q * 2.3, 6.9, .7), (q * 2.3, 6.5, 1.5)], 4), .11, 'iron', n=5); s.tube([(q * 2.3, 6.5, 1.5), (q * 2.0, 4.3, 1.1)], .03, 'sack', n=3)
        B = lambda f, t: ((-3.1 + 6.2 * f), 3.35 + .55 * abs(2 * f - 1) ** 2 + (1 - math.cos(t * math.pi / 2)) * .85, 1.0 + math.sin(t * math.pi / 2) * .78 * (1 - abs(2 * f - 1) ** 2.6)); s.sheet(lambda u, v: B(u, 2 * v - 1), 10, 8, .07, 'blue', back='plank'); [s.box((x, 3.95, 1.0), (.3, .05, 1.2), 'plank') for x in (-1.3, 0, 1.3)]; [s.tube([(-2.4, 4.3, .8 + q * .3), (2.6, 4.45, .9 + q * .3)], .04, 'wood', n=5) for q in (-1, 1)]; coil(s, -1.5, .9, .5, 5); coil(s, 1.9, .7, .4, 3); [turned(s, ((.05, .1), (.30, .32), (.34, .6), (.20, .86), (.05, .95)), m, x, z, n=9) for x, z, m in ((.2, .8, 'red'), (.8, 1.3, 'cream'))]
    with bay(s, 90, 15.4):                    # the anchor, and a great deal of chain
        with s.at((0, 0, .7), (-14, 0, 8)): s.tube([(0, .5, 0), (0, 3.7, 0)], .15, 'iron', n=6); s.tube(bend([(-1.35, 1.35, 0), (-1.0, .55, 0), (0, .16, 0), (1.0, .55, 0), (1.35, 1.35, 0)], 8), .17, 'iron', n=6); [s.spike((q * 1.32, 1.1, 0), (q * 1.5, 1.95, 0), .30, 'iron', n=4, steps=1, flat=(1, .5)) for q in (-1, 1)]; s.tube([(-.9, 3.25, 0), (.9, 3.25, 0)], .11, 'wood', n=6); s.ringtube((0, 3.95, 0), .28, .06, 'iron', n=9, k=4)
        chain(s, [(0, 4.1, .1), (1.6, 3.2, .3), (2.4, .2, 1.0), (1.2, .1, 1.7), (-.6, .1, 1.5)], .12, 'iron'); [barrel(s, x, z, .42, 1.1) for x, z in ((-2.4, .7), (-1.7, 1.4))]
    with bay(s, 270, 15.3):                    # a figurehead that was never fitted: a gull with a ship in its beak
        s.box((0, .35, .5), (1.3, .7, 1.2), 'wood', taper=(.8, .8)); s.tube(bend([(0, .6, .3), (0, 1.6, .5), (0, 2.5, 1.0)], 4), [.62, .66, .56, .46, .36], 'cream', n=9); s.blob((0, 2.95, 1.2), (.42, .40, .46), 'cream', n=9, k=6); s.spike((0, 2.9, 1.5), (0, 2.62, 2.35), .20, 'orange', n=6, curl=(0, -.12, 0)); [s.blob((q * .34, 3.06, 1.38), (.07, .09, .07), 'ink', n=6, k=4) for q in (-1, 1)]; [s.sheet(lambda u, v, q=q: (q * (.45 + 1.7 * u), 2.0 + 1.5 * u - .9 * v * (1 - .5 * u), .45 - .45 * u + .1 * v), 4, 4, .06, 'grey') for q in (-1, 1)]; None
        [crate(s, 1.1, .8, .9, at=(x, 0, .8), a=a) for x, a in ((-2.5, 10), (2.5, -14))]; [turned(s, ((.09, .87), (.12, 1.0), (.05, 1.22), (.05, 1.34)), 'verd', 2.3 + .28 * i, .8 + .1 * (i % 2), n=7) for i in range(3)]
    with bay(s, 135, 15.4):                    # a hammock between two posts, a sea chest, a lamp
        [s.tube([(x, 0, .8), (x, 2.7, .7)], .10, 'wood', n=6) for x in (-2.2, 2.2)]; s.sheet(lambda u, v: (-2.1 + 4.2 * u, 1.9 - 1.0 * math.sin(math.pi * u) ** .8 + .14 * abs(2 * v - 1), .8 + (.45 if .08 < u < .92 else .08) * (2 * v - 1)), 10, 3, .03, 'cream'); s.box((-1.1, 1.3, .8), (.5, .16, .5), 'red', rot=(0, 0, -24), bevel=.06); lamp(s, (2.2, 1.9, 1.0), .7, True, 'brass')
        with s.at((.3, 0, 1.5), (0, 12, 0)): chest(s)
    with bay(s, 235, 15.2):                    # buoys and fish-boxes by the way out
        [s.box((0, .16 + .3 * i, .6), (1.3 - .1 * i, .28, .8), 'plank', rot=(0, 7 * i, 0)) for i in range(3)]; turned(s, ((.08, .05), (.42, .4), (.42, .62), (.10, 1.3), (.06, 1.7)), 'red', 1.5, .8, n=9); s.ringtube((1.5, .52, .8), .43, .05, 'cream', n=9, k=3, rot=(90, 0, 0))
    for b, r in ((67.5, 13.9), (292.5, 13.9)):
        with bay(s, b, r): barrel(s, -.5, 0, .42, 1.1); barrel(s, .45, .25, .38, 1.0, m='plank'); coil(s, 0, .95, .34, 3)


@room
def SetVesper(s):
    """Captain Vesper's workshop at the top of Kiln Street: three kilns roaring behind her, bellows, a crucible tipping into moulds, and on every bench, in rows, the thing the Dominion sent her here to make: Hollow Lanterns, half finished."""
    def hollow(x, y, z, k=1.0, done=1.0): s.rings([ring(q * k, y + h * k, 6, x, z) for q, h in ((.18, 0), (.22, .06), (.16, .12))], 'iron', crease=20); done > .3 and s.rings([ring(q * k, y + h * k, 6, x, z) for q, h in ((.14, .12), (.20, .50))], 'charm' if done >= 1 else 'glass', cap0=False, cap1=False, crease=20); done > .6 and s.rings([ring(q * k, y + h * k, 6, x, z) for q, h in ((.28, .50), (.14, .68), (.03, .84))], 'iron', crease=20); done <= .3 and [s.tube([(x + .15 * k * math.cos(a), y + .1 * k, z + .15 * k * math.sin(a)), (x + .2 * k * math.cos(a), y + .5 * k, z + .2 * k * math.sin(a))], .016, 'iron', n=3) for a in np.arange(6) * TAU / 6]
    with bay(s, 0, 14.6, 1.16):                    # the kilns
        for x, k in ((0, 1.0), (-3.7, .72), (3.7, .72)):
            turned(s, tuple((q * k, y * k) for q, y in ((1.95, 0), (2.05, .5), (2.0, 1.9), (1.7, 3.3), (1.05, 4.5), (.72, 5.0), (.68, 6.6), (.86, 6.7), (.86, 7.0))), 'brick', x, -.1, n=12); [s.ringtube((x, y * k, -.1), q * k, .07, 'iron', n=12, k=4, rot=(90, 0, 0)) for q, y in ((2.06, .9), (2.02, 1.95), (1.68, 3.4))]
            P = [(-.72 * k, .35 * k), (-.72 * k, 1.35 * k), (-.4 * k, 1.85 * k), (.4 * k, 1.85 * k), (.72 * k, 1.35 * k), (.72 * k, .35 * k)]; z = 1.95 * k - .06; s.rings([[(x + a, b, z + zz) for a, b in P] for zz in (-.2, .02)], 'glow', cap0=False, crease=20); [s.tube([(x + a * 1.12, b * 1.05, z + .04) for a, b in P][i:i + 2], .15 * k, 'iron', n=5) for i in range(5)]; s.box((x, .28 * k, z + .14), (2.0 * k, .16, .5), 'iron')
            with s.at((x + .95 * k, 1.1 * k, z + .1), (0, 62, 0)): s.box((.7 * k, 0, 0), (1.35 * k, 1.6 * k, .12), 'iron'); s.box((.7 * k, 0, .08), (.9 * k, .1, .06), 'steel')
            disc(s, x, 3.95 * k, 1.42 * k, .22 * k, 'glow', .06, 8)
        s.tube(bend([(-3.7, 5.0, -.1), (-2.2, 6.0, -.3), (-.4, 5.4, -.2)], 5), .30, 'cu', n=7); s.tube(bend([(3.7, 5.0, -.1), (2.2, 6.0, -.3), (.4, 5.4, -.2)], 5), .30, 'cu', n=7)
    with bay(s, 45, 15.4):                    # the bench, the drawings
        table(s, 0, .8, 4.6, 1.1, .92, 'plank', 'wood'); [hollow(-1.9 + .62 * i, .97, .75, 1.0, (.3, .3, .5, .5, .9, 1.0, 1.0)[i]) for i in range(7)]; s.box((0, 2.75, .32), (3.4, 2.0, .10), 'wood'); s.box((0, 2.75, .39), (3.1, 1.75, .03), 'blue'); [s.tube([(.0 + .5 * math.cos(a) * q, 2.75 + .7 * math.sin(a) * q, .42) for a in np.linspace(0, TAU, 9)], .016, 'white', n=3) for q in (.5, 1.0)]; [s.tube([(x, y, .42), (x + .7, y, .42)], .012, 'white', n=3) for x in (-1.4, .75) for y in (2.2, 2.45, 2.7, 2.95, 3.2)]
        [s.tube([(x, 1.0, 1.15), (x + .3, 1.0, 1.05)], .03, 'steel', n=4) for x in (-1.6, -.4, 1.1)]; stool(s, -.8, 1.9, .62); stool(s, 1.3, 1.8, .62)
    with bay(s, 315, 15.2):                    # bellows and coal
        heap(s, -1.7, .8, 1.7, 1.25, 'coal', 2); s.box((-1.7, .3, 2.0), (3.6, .6, .14), 'wood'); [s.box((x, .4, 1.4), (.12, .8, 1.3), 'wood') for x in (-3.4, .1)]; s.tube([(-.6, .1, 2.3), (-.9, 1.7, 1.1)], .04, 'wood', n=5); s.box((-.55, .16, 2.36), (.42, .5, .06), 'steel', rot=(-26, 0, 0))
        with s.at((2.2, 1.35, .9), (0, 28, 0)): [s.rings([[(q * w * cx, y + .5 * cx * 0, 1.0 * cz * q) for cx, cz in ((-1, -1), (-.9, .5), (0, 1.3), (.9, .5), (1, -1))] for q, y in ((1, y0), (1, y0 + .10))], 'wood', crease=20) for y0, w in ((-.55, .7), (.45, .7))]; [s.rings([[(q * .7 * cx, y, 1.0 * cz * q) for cx, cz in ((-1, -1), (-.9, .5), (0, 1.3), (.9, .5), (1, -1))] for q, y in ((.96, -.45), (1.02, -.2), (.90, 0), (1.02, .2), (.96, .45))], 'hide', cap0=False, cap1=False, crease=20)]; s.tube([(0, -.4, 1.2), (0, -.4, 2.0)], .10, 'iron', n=6); s.box((0, .62, -.6), (.12, .10, 1.4), 'wood')
        [s.box((2.2 + dx, .4, .9 + dz), (.12, .8, .12), 'wood') for dx in (-.6, .6) for dz in (-.7, .7)]
    with bay(s, 90, 15.3):                    # boxed and ready to go
        [crate(s, 1.5, .9, 1.2, at=(x, y, .8), a=a) for x, y, a in ((-1.8, 0, 3), (0, 0, -4), (1.8, 0, 6), (-.9, .97, -7))]; crate(s, 1.5, .8, 1.2, at=(1.1, .97, .8), a=9, lid=False, inside='sand', full=.7); [hollow(.75 + .36 * i, 1.55, .75 + .12 * (i % 2), .9) for i in range(3)]; banner(s, 0, 5.4, 2.0, 2.6, 'red', .3, lambda x, y, z: s.rings([[(x + q * a, y + q * b, z + zz) for a, b in star(1, .36, 4)] for q, zz in ((.55, 0), (.5, .04))], 'ink', crease=20))
    with bay(s, 270, 14.9):                    # the crucible, tipping into its moulds
        [s.box((q * 1.5, 1.7, 0), (.26, 3.4, .4), 'iron') for q in (-1, 1)]; s.box((0, 3.45, 0), (3.6, .30, .5), 'iron'); chain(s, [(0, 3.3, 0), (0, 2.75, 0)], .07)
        with s.at((0, 2.2, 0), (34, 0, 0)): turned(s, ((.30, -.55), (.62, -.35), (.74, .15), (.82, .45), (.70, .45)), 'slag', n=10); flat(s, [(.70 * math.cos(a), .70 * math.sin(a)) for a in np.arange(10) * TAU / 10], .36, 'glow'); [s.tube([(q * .74, .1, 0), (q * 1.45, .1, 0)], .07, 'iron', n=5) for q in (-1, 1)]
        s.tube(bend([(0, 2.15, .86), (0, 1.5, 1.12), (0, .42, 1.18)], 5), [.10, .08, .07, .06, .07, .10], 'glow', n=6); s.box((0, .2, 1.2), (2.4, .4, .8), 'stone'); [s.rings([[(x + .2 * math.cos(a), y, 1.2 + .2 * math.sin(a)) for a in np.arange(6) * TAU / 6] for y in (.40, .42)], 'glow', cap0=False) for x in (-.8, -.27, .27, .8)]
    with bay(s, 135, 15.3):                    # anvil, trough, hammers
        turned(s, ((.5, 0), (.44, .55)), 'wood', -.9, 1.0, n=9); s.box((-.9, .72, 1.0), (.5, .34, .34), 'iron', taper=(1.3, 1.2)); s.box((-.9, .95, 1.0), (1.1, .16, .42), 'iron'); s.spike((-.4, .95, 1.0), (.10, 1.0, 1.0), .15, 'iron', n=5); s.tube([(-1.2, 1.07, .9), (-.6, 1.07, 1.2)], .03, 'wood', n=4); s.box((-.62, 1.10, 1.19), (.14, .14, .30), 'steel'); s.box((1.4, .35, .8), (2.0, .7, .9), 'wood'); flat(s, [(.5, .42), (2.3, .42), (2.3, 1.18), (.5, 1.18)], .66, 'blue'); shelf(s, 3.2, (2.1,), .3, 'plank', side=False, top=2.12); [s.tube([(-1.3 + .4 * i, 2.1, .45), (-1.3 + .4 * i, 1.35, .45)], .03, 'wood', n=4) for i in range(7)]; [s.box((-1.3 + .4 * i, 1.35, .45), (.12, .14, .26), 'steel') for i in range(7)]
    with bay(s, 232, 15.3): [s.box((x, .12 + .2 * j, .7), (.42, .2, .9), 'brick', rot=(0, g_, 0)) for j in range(3) for x, g_ in ((-.9, 3 * j), (-.45, -4 * j), (0, 2 * j), (.45, 5 - j))]; barrel(s, 1.5, .9, .42, 1.0, lid=False)
    for b in (22.5, 337.5): p = polar(13.3, b); turned(s, ((.5, 0), (.34, .2), (.22, .8), (.5, 1.05), (.6, 1.3), (.5, 1.3)), 'iron', p[0], p[2], n=9); [s.spike((p[0] + .2 * math.cos(a), 1.2, p[2] + .2 * math.sin(a)), (p[0] + .12 * math.cos(a), 2.0 + .3 * math.sin(3 * a), p[2] + .12 * math.sin(a)), .17, 'glow', n=5) for a in np.arange(5) * TAU / 5]


@room
def SetRoan(s):
    """Sergeant Roan has pitched his camp indoors, by the book: his tent with the flaps laced back, the map table squared to it, kit in rows, surveying gear in its rack; and the cold that comes with him has come up the walls in spikes."""
    with bay(s, 0, 15.2, 1.12):                    # the tent
        for q in (-1, 1): s.sheet(lambda u, v, q=q: (q * (.0 + 3.3 * v ** .92), 4.6 - 3.3 * v - .28 * math.sin(math.pi * v), -.7 + 2.5 * u), 5, 5, .04, 'navy' if q < 0 else 'navy'); s.sheet(lambda u, v, q=q: (q * (3.28 + .12 * v), 1.32 - 1.3 * v, -.7 + 2.5 * u), 4, 2, .04, 'canvas'); s.mesh(np.array([(q * 3.3, .02, 1.84), (q * 3.25, 1.35, 1.84), (0, 4.55, 1.84), (q * .7, 2.6, 1.9), (q * 1.9, 1.5, 2.05), (q * 2.3, .02, 2.0)]), [(0, 1, 2, 3), (0, 3, 4, 5), (3, 2, 1, 0), (5, 4, 3, 0)], 'canvas', orient=False); s.tube([(q * 1.95, 1.5, 2.08), (q * 2.3, 1.6, 2.0)], .05, 'red', n=4)
        fixed(s, [(-3.2, .02, .3), (3.2, .02, .3), (3.2, 1.4, .3), (0, 4.4, .3), (-3.2, 1.4, .3)], [(0, 1, 2, 3, 4)], 'void'); s.tube([(0, 0, 1.9), (0, 5.1, 1.9)], .08, 'wood', n=6); s.blob((0, 5.2, 1.9), (.13, .16, .13), 'gold', n=6, k=4); [s.tube([(q * 3.3, 1.35, z), (q * 4.5, .05, z + .3)], .02, 'sack', n=3) for q in (-1, 1) for z in (-.3, 1.7)]; [s.box((q * 1.6, .32, .9), (1.0, .5, 1.6), 'grey', bevel=.06) for q in (-1,)]; lamp(s, (0, 3.0, 1.6), .7, True, 'brass')
        for q in (-1, 1): s.tube([(q * 4.9, 0, 1.4), (q * 4.9, 5.6, 1.4)], .07, 'wood', n=6); s.sheet(lambda u, v, q=q: (q * (4.9 - 1.3 * u), 5.4 - 1.9 * v * (1 - .22 * u), 1.4 + .13 * math.sin(6 * u + 2 * v)), 5, 4, .02, 'blue'); s.spike((q * 4.9, 5.5, 1.4), (q * 4.9, 6.1, 1.4), .09, 'gold', n=5)
    with bay(s, 0, 12.9, 1.0): table(s, 0, 0, 2.8, 1.2, .84, 'plank'); s.box((0, .895, 0), (2.4, .02, .95), 'page'); [s.blob((x, .92, z), (r_, .06, r_ * .7), m, n=7, k=3) for x, z, r_, m in ((-.5, .05, .42, 'moss'), (.35, -.1, .30, 'moss'), (.8, .2, .18, 'sand'))]; [s.spike((x, .92, z), (x, 1.15, z), .05, m, n=4, steps=1) for x, z, m in ((-.6, .0, 'red'), (-.2, .2, 'red'), (.4, -.1, 'blue'), (.85, .2, 'red'), (.05, -.3, 'blue'))]; candle(s, 1.2, .9, -.4, .2); candle(s, -1.2, .9, -.4, .16)
    with bay(s, 45, 15.6):                    # halberds and shields
        [s.box((0, y, .35), (4.4, .14, .16), 'wood') for y in (.7, 1.9)]; [s.box((q * 2.2, 1.1, .35), (.18, 2.2, .3), 'wood') for q in (-1, 1)]
        for i in range(8): x = -1.85 + .53 * i; s.tube([(x, .05, .52), (x, 3.0, .42)], .035, 'wood', n=5); s.spike((x, 2.95, .42), (x, 3.6, .42), .07, 'steel', n=4, steps=1); s.mesh(np.array([(x, 2.95, .42), (x + .32, 3.1, .44), (x + .36, 2.65, .44), (x, 2.55, .42)]), [(0, 1, 2, 3), (3, 2, 1, 0)], 'steel', orient=False)
        for x in (-1.5, 0, 1.5):
            with s.at((x, .62, .95), (-16, 0, 0)): s.rings([[(q * cx, q * cy, z) for cx, cy in ((-.46, .5), (0, .62), (.46, .5), (.44, -.1), (0, -.66), (-.44, -.1))] for q, z in ((1, 0), (1, .06), (.4, .14))], 'blue', crease=20); disc(s, 0, .05, .13, .13, 'steel', .05, 7)
    with bay(s, 315, 15.4):                    # survey gear: the instrument, chains, stakes in a bin
        [s.tube([(-1.2, 1.65, .9), (-1.2 + .75 * math.cos(a), .02, .9 + .7 * math.sin(a))], .045, 'wood', n=5) for a in np.arange(3) * TAU / 3 + .5]; turned(s, ((.20, 1.6), (.22, 1.72), (.10, 1.8), (.10, 1.95)), 'brass', -1.2, .9, n=9); s.tube([(-1.2, 2.1, .45), (-1.2, 2.1, 1.4)], .09, 'brass', n=8); s.ringtube((-1.2, 2.1, .9), .24, .03, 'brass', n=10, k=4, rot=(0, 90, 0)); crate(s, 1.1, .8, .8, at=(1.0, 0, .7), lid=False, a=6); [s.tube([(.65 + .14 * i, .2, .6 + .12 * (i % 3)), (.55 + .18 * i, 1.7 + .1 * (i % 2), .5 + .12 * (i % 3))], .03, 'cream', n=4) for i in range(6)]; [s.box((.55 + .18 * i, 1.62 + .1 * (i % 2), .5 + .12 * (i % 3)), (.09, .16, .09), 'red') for i in range(6)]; coil(s, 2.4, .8, .36, 3, 'steel'); s.box((.6, 3.1, .3), (3.0, 1.9, .08), 'wood'); s.box((.6, 3.1, .35), (2.7, 1.6, .03), 'page'); [s.tube([(.6 + 1.0 * math.cos(a) * w, 3.1 + .6 * math.sin(a) * w, .38) for a in np.linspace(0, TAU, 11) for w in (1 + .12 * math.sin(4 * a),)], .018, 'blue', n=3)]; s.tube([(-.5, 2.6, .38), (.2, 3.0, .38), (.9, 2.9, .38), (1.6, 3.5, .38)], .016, 'red', n=3)
    with bay(s, 90, 15.3):                    # stores and a cot, blankets folded
        [crate(s, 1.2, .8, 1.0, at=(x, y, .6), a=0) for x, y in ((-2.2, 0), (-.95, 0), (-1.6, .87))]; s.box((1.5, .42, .8), (2.4, .10, .95), 'canvas'); [s.tube([(1.5 + q * 1.1, 0, .4), (1.5 + q * 1.1, .45, 1.2)], .035, 'wood', n=4) for q in (-1, 1)]; [s.tube([(1.5 + q * 1.1, 0, 1.2), (1.5 + q * 1.1, .45, .4)], .035, 'wood', n=4) for q in (-1, 1)]; [s.box((.75, .53 + .11 * i, .8), (.6, .10, .7), ('blue', 'grey', 'red')[i], bevel=.03) for i in range(3)]; s.box((2.4, .55, .8), (.42, .16, .7), 'cream', bevel=.06); [s.blob((.9 + .5 * i, .14, 1.7), (.14, .16, .26), 'dark', n=7, k=4) for i in range(2)]
    with bay(s, 270, 15.4):                    # drum, bugle, sandbags
        [[s.blob((-1.9 + .78 * i + .39 * (j % 2), .17 + .27 * j, .9), (.44, .17, .30), 'sack', n=8, k=4) for i in range(5 - j % 2)] for j in range(4)]; turned(s, ((.42, 1.2), (.42, 1.75)), 'blue', 0, .85, n=11); [s.ringtube((0, y, .85), .43, .04, 'brass', n=11, k=4, rot=(90, 0, 0)) for y in (1.22, 1.73)]; flat(s, [(.42 * math.cos(a), .85 + .42 * math.sin(a)) for a in np.arange(11) * TAU / 11], 1.77, 'cream'); [s.tube([(-.1, 1.8, .7 + .2 * i), (.45, 1.9, .9 + .1 * i)], .02, 'wood', n=4) for i in range(2)]
    with bay(s, 135, 14.9):                    # the brew-up
        [s.blob((.62 * math.cos(a), .10, .62 * math.sin(a)), (.18, .14, .16), 'stone', n=6, k=3) for a in np.arange(8) * TAU / 8]; [s.tube([(.45 * math.cos(a), .06, .45 * math.sin(a)), (0, .4, 0)], .07, 'wood', n=5) for a in np.arange(5) * TAU / 5]; [s.spike((.12 * math.cos(a), .15, .12 * math.sin(a)), (.1 * math.cos(a), .75 + .15 * math.sin(3 * a), .1 * math.sin(a)), .11, 'glow', n=5) for a in np.arange(4) * TAU / 4]; [s.tube([(.7 * math.cos(a), 0, .7 * math.sin(a)), (0, 1.75, 0)], .035, 'iron', n=4) for a in np.arange(3) * TAU / 3]; s.tube([(0, 1.7, 0), (0, 1.2, 0)], .015, 'iron', n=3); turned(s, ((.16, .82), (.24, .95), (.20, 1.15), (.06, 1.2)), 'dark', n=8); [s.tube([(q * 1.5 - .1, .2, -.7), (q * 1.5 + .1, .2, .7)], .2, 'wood', n=7) for q in (-1, 1)]
    with bay(s, 232, 15.3): [s.tube([(x, 0, .6), (x + .1, 2.4, .5)], .13, 'wood', n=6) for x in np.arange(-1.6, 1.7, .32)]; [s.spike((x + .1, 2.38, .5), (x + .1, 2.75, .5), .13, 'wood', n=6, steps=1) for x in np.arange(-1.6, 1.7, .32)]; [s.tube([(-1.8, y, .74), (1.8, y, .74)], .05, 'wood', n=5) for y in (.7, 1.8)]
    g = np.random.default_rng(6)                    # the cold
    for b in (22.5, 337.5, 67.5, 292.5, 112.5, 247.5, 157.5):
        with bay(s, b, 14.75):
            for i in range(6): x, z = g.uniform(-1.3, 1.3), g.uniform(-.4, .5); h = g.uniform(.6, 2.3); s.rings([ring(q * (.12 + .11 * h), y * h, 5, x + y * .25 * x, z + .1 * y) for q, y in ((.8, 0), (1, .45), (.02, 1))], 'ice', cap0=False, crease=8)
            [s.spike((x, 7.0, .3), (x + .05, 7.0 - h, .3), .10, 'ice', n=5, steps=1) for x, h in ((-.7, 1.2), (-.4, .7), (-.1, 1.5), (.3, .9), (.65, 1.3))]


# ================================================================== the Dustwind Reach
def saguaro(s, x, z, h, arms=(), m='cactus', r=.34):
    """A saguaro with its arms where you want them: (height, reach, rise, bearing)."""
    def limb(P, q): s.tube(P, q, m, n=9); T = V(*P[-1]); s.blob(tuple(T), (q[-1] * 1.02, q[-1] * 1.1, q[-1] * 1.02), m, n=9, k=4); [s.spike(tuple(T + V(math.cos(a) * q[-1] * .5, q[-1] * .8, math.sin(a) * q[-1] * .5)), tuple(T + V(math.cos(a) * q[-1] * .9, q[-1] * 1.5, math.sin(a) * q[-1] * .9)), q[-1] * .32, ('rose', 'cream')[int(a) % 2], n=5, steps=1) for a in (0.2, 1.7, 3.3, 4.8)]
    limb([(x, 0, z), (x + .03, h * .5, z), (x, h, z)], [r * .82, r * 1.06, r * .86])
    for y, w, up, b in arms: a = math.radians(b); c, n = math.cos(a), math.sin(a); limb(bend([(x + c * r * .5, y, z + n * r * .5), (x + c * w * .8, y + .02, z + n * w * .8), (x + c * w, y + up * .35, z + n * w), (x + c * w, y + up, z + n * w)], 6), [r * .55, r * .60, r * .62, r * .64, r * .64, r * .62, r * .56])


def pear(s, x, z, k=1.0, seed=0, y=0.0):
    """A prickly pear: pads growing out of pads, red fruit along the tops."""
    g = np.random.default_rng(seed); todo = [(V(x, y, z), 0.0, 1.0, 0)]
    while todo:
        p, lean, q, depth = todo.pop(); w, h = .30 * k * q, .44 * k * q; a = g.uniform(0, TAU); u = V(math.cos(a), 0, math.sin(a)); up = V(math.sin(lean) * u[0], math.cos(lean), math.sin(lean) * u[2]); c = p + up * h * .92; n = np.cross(u, up)
        s.rings([[tuple(c + u * w * e * math.cos(t) + up * h * e * math.sin(t) + n * d) for t in np.arange(9) * TAU / 9] for e, d in ((.82, -.055 * k), (1, 0), (.82, .055 * k))], 'cactus', crease=40); top = c + up * h * .9
        depth == 2 and [s.blob(tuple(top + u * w * e), (.05 * k, .075 * k, .05 * k), 'rose', n=5, k=3) for e in (-.5, 0, .5)]
        if depth < 2: todo += [(c + up * h * .62 + u * w * e * .62, lean + e * g.uniform(.35, .7), q * .86, depth + 1) for e in ((-1, 1) if depth else (-1, .1, 1))]


def rails(s, z0, z1, gauge=.72, y=.0, m='steel', x=0.0):
    [s.box((x + q * gauge, y + .16, (z0 + z1) / 2), (.10, .14, abs(z1 - z0)), m) for q in (-1, 1)]; [s.box((x, y + .05, z), (gauge * 2 + .7, .10, .24), 'wood', rot=(0, 3 * math.sin(z * 7), 0)) for z in np.arange(min(z0, z1) + .25, max(z0, z1), .62)]


def poster(s, x, y, z, k=1.0, tilt=0.0, seed=0):
    with s.at((x, y, z), (0, 0, tilt)): s.box((0, 0, 0), (.62 * k, .86 * k, .02), 'page'); s.box((0, .33 * k, .013), (.50 * k, .10 * k, .008), 'ink'); s.blob((0, .02 * k, .0), (.17 * k, .20 * k, .03), ('hide', 'grey', 'sand', 'rust')[seed % 4], n=7, k=3); s.box((0, .17 * k, .025), (.42 * k, .05 * k, .02), 'dark'); s.box((0, .22 * k, .025), (.22 * k, .10 * k, .02), 'dark'); s.box((0, -.30 * k, .013), (.38 * k, .07 * k, .008), 'red')


@room
def SetBadPenny(s):
    """Bad Penny's hideout, which used to be somebody's saloon: she kept the back bar and the piano, threw the card table at somebody, papered a wall with her own wanted posters, and hung the thing she's named for behind the bar, as big as a cartwheel. Everything she's been paid with is in the strongbox."""
    with bay(s, 0, 15.6, 1.18):                    # the back bar
        s.box((0, .55, .2), (8.4, 1.1, .8), 'wood'); s.box((0, 1.14, .2), (8.7, .10, 1.0), 'plank'); [s.box((x, 2.9, .0), (.34, 3.5, .4), 'wood') for x in (-4.0, -2.3, 2.3, 4.0)]; s.box((0, 4.72, .06), (8.9, .34, .7), 'wood'); s.box((0, 4.98, .1), (9.2, .18, .9), 'plank')
        for q in (-1, 1): [s.box((q * 3.15, y, .1), (1.5, .07, .42), 'plank') for y in (1.9, 2.65, 3.4)]; [turned(s, ((.085, y), (.095, y + .28), (.035, y + .40), (.035, y + .54)), ('verd', 'rust', 'blue', 'orange', 'glass')[(i * 3 + j) % 5], q * 3.15 - .58 + .23 * i, .12, n=7) for j, y in enumerate((1.94, 2.69, 3.44)) for i in range(6) if (i * 5 + j * 3) % 7]
        disc(s, 0, 2.95, .10, 1.62, 'copper', .14, 22); s.ringtube((0, 2.95, .25), 1.52, .085, 'copper', n=22, k=4); s.ringtube((0, 2.95, .25), 1.18, .035, 'copper', n=20, k=3)                    # the penny: her own face on it, winking
        s.blob((.02, 2.92, .24), (.62, .74, .14), 'cu', n=10, k=5); [s.spike((q * .34, 3.42, .26), (q * .52, 3.98, .26), .20, 'cu', n=5, steps=1, flat=(1, .5)) for q in (-1, 1)]; s.box((0, 3.44, .32), (1.55, .12, .10), 'dark', rot=(0, 0, 6)); s.box((0, 3.66, .30), (.82, .40, .10), 'dark', rot=(0, 0, 6)); s.spike((0, 2.80, .36), (0, 2.52, .52), .20, 'cu', n=5, steps=1); s.blob((-.24, 3.10, .37), (.09, .10, .04), 'ink', n=6, k=3); s.box((.26, 3.09, .38), (.22, .05, .04), 'ink', rot=(0, 0, -12))
        None
    with bay(s, 0, 13.5, 1.12):                    # in front of it, the strongbox, with her boots' marks on the lid
        s.box((0, .42, 0), (1.9, .84, 1.1), 'iron', bevel=.04); [s.box((x, .43, 0), (.14, .90, 1.16), 'steel') for x in (-.7, 0, .7)]; s.box((0, .95, -.02), (1.96, .24, 1.12), 'iron', bevel=.06); s.box((0, .62, .58), (.36, .40, .08), 'brass'); s.ringtube((0, .50, .66), .12, .025, 'steel', n=8, k=4); [sack(s, x, z, .8, 'sack', 30 * i) for i, (x, z) in enumerate(((-1.45, .2), (1.5, .1), (1.35, .75), (-1.6, -.5)))]; g = np.random.default_rng(3); [turned(s, ((.10, .01), (.10, .04)), 'gold' if i % 3 else 'copper', g.uniform(-1.4, 1.6), g.uniform(.75, 1.5), n=7) for i in range(16)]
    with bay(s, 45, 15.6):                    # the piano, with a jug on it
        s.box((0, .85, .35), (2.6, 1.7, .62), 'wood'); s.box((0, 1.74, .35), (2.75, .09, .76), 'plank'); s.box((0, .92, .85), (2.5, .12, .46), 'wood'); s.box((0, 1.0, .88), (2.3, .04, .32), 'white'); [s.box((-1.05 + .165 * i, 1.03, .80), (.07, .03, .18), 'ink') for i in range(14) if i % 7 not in (2, 6)]; [s.tube([(q * 1.15, .86, .98), (q * 1.15, 0, .95)], .07, 'wood', n=6) for q in (-1, 1)]; s.box((0, 1.38, .68), (1.4, .5, .03), 'red'); turned(s, ((.14, 1.79), (.19, 1.95), (.16, 2.1), (.06, 2.2), (.07, 2.28)), 'cream', .8, .35, n=8); candle(s, -.9, 1.79, .4, .2, lit=True); stool(s, 0, 1.7, .55)
        for x, m in ((-2.5, 'rust'), (2.4, 'wood')): barrel(s, x, .8, .42, 1.1, m=m)
    with bay(s, 315, 15.5):                    # bunks
        for y in (.55, 1.75): s.box((0, y, .55), (3.0, .12, 1.1), 'plank'); s.box((0, y + .14, .55), (2.8, .16, .98), 'sack', bevel=.05); s.box((.35, y + .24, .58), (2.0, .08, 1.0), ('red', 'teal')[y > 1], bevel=.03); s.box((-1.15, y + .28, .55), (.5, .16, .7), 'cream', bevel=.06)
        [s.box((x, 1.35, z), (.12, 2.7, .12), 'wood') for x in (-1.55, 1.55) for z in (.06, 1.08)]; [s.box((1.62, .45 + .4 * i, .6), (.05, .06, .8), 'wood') for i in range(5)]; s.tube([(-1.75, 2.5, 1.1), (-2.4, 2.5, .6)], .03, 'wood', n=4); s.rings([ring(q, y, 10, -2.2, .75) for q, y in ((.50, 2.44), (.52, 2.47), (.22, 2.50), (.20, 2.72), (.14, 2.74))], 'hide', crease=20)
        [s.blob((-2.0 + .3 * i, .13, 1.6 - .1 * i), (.12, .15, .24), 'hide', n=7, k=4) for i in range(2)]
    with bay(s, 90, 15.0):                    # the card table, where it landed
        with s.at((.2, .62, .3), (74, 24, 0)): turned(s, ((1.05, 0), (1.10, .05), (1.05, .10)), 'wood', n=14); flat(s, [(.92 * math.cos(a), .92 * math.sin(a)) for a in np.arange(14) * TAU / 14], .115, 'green'); s.tube([(0, 0, 0), (0, -.8, 0)], .09, 'wood', n=6); s.box((0, -.82, 0), (.9, .08, .14), 'wood'); s.box((0, -.82, 0), (.14, .08, .9), 'wood')
        g = np.random.default_rng(8); [s.box((g.uniform(-1.8, 2.0), .02 + .004 * i, g.uniform(.5, 1.9)), (.16, .008, .24), 'white' if i % 3 else 'red', rot=(0, g.uniform(0, 180), 0)) for i in range(18)]; stool(s, -1.7, .4)
        with s.at((1.9, .25, .9), (86, 60, 0)): stool(s, 0, 0)
        shelf(s, 4.2, (2.6,), .4, 'plank', side=False, z=-1.3, top=2.62)
    with bay(s, 270, 16.0):                    # the wanted posters: mostly of her
        g = np.random.default_rng(12); s.box((0, 2.5, .25), (6.2, 3.3, .08), 'plank'); [s.box((x, 2.5, .31), (.05, 3.3, .03), 'wood') for x in np.arange(-2.4, 2.5, .8)]; [poster(s, -2.5 + .84 * i + g.uniform(-.06, .06), 3.45 - .98 * j + g.uniform(-.05, .05), .33 + .004 * ((i * 2 + j) % 5), 1.0 if (i, j) != (3, 1) else 1.4, g.uniform(-7, 7), i + j) for j in range(3) for i in range(7) if (i, j) not in ((3, 0), (3, 2))]; [s.spike((x, y, .36), (x + .1, y + .12, .75), .03, 'steel', n=4, steps=1) for x, y in ((.3, 2.7), (-1.6, 3.6), (1.9, 1.7))]
        crate(s, 1.2, .8, 1.0, at=(-1.9, 0, .9), a=8); crate(s, 1.1, .7, .9, at=(-.5, 0, .8), a=-10, lid=False, inside='gold', full=.8); sack(s, .9, .8, 1.1, 'sack'); sack(s, 1.7, .9, .95, 'canvas', 40); sack(s, 1.3, 1.5, .8, 'sack', 80)
    with bay(s, 135, 15.3):                    # a saddle, hay, a lasso
        [s.box((x, .28 + .56 * y, .6 + .1 * y), (1.25, .54, .85), 'sand', rot=(0, a, 0), bevel=.03) for x, y, a in ((-1.6, 0, 4), (-.3, 0, -3), (-1.0, 1, 6))]; [s.tube([(1.0 + q * .55, 0, .55 + e * .35), (1.0 + q * .5, 1.15, .55)], .06, 'wood', n=5) for q in (-1, 1) for e in (-1, 1)]; s.tube([(.35, 1.15, .55), (1.65, 1.15, .55)], .10, 'wood', n=6)
        s.sheet(lambda u, v: (.62 + .8 * u, 1.36 - .55 * abs(2 * v - 1) ** 1.6 + .10 * math.sin(math.pi * u), .55 + .52 * (2 * v - 1)), 4, 6, .06, 'hide'); s.blob((.66, 1.5, .55), (.10, .17, .12), 'hide', n=6, k=4); s.box((1.42, 1.44, .55), (.12, .26, .46), 'hide', bevel=.05); [s.ringtube((1.0, .5, .55 + q * .56), .12, .03, 'brass', n=8, k=3) for q in (-1, 1)]; [coil(s, 2.5, .8, .36, 5)]
    with bay(s, 232, 15.3): [s.tube([(-1.1 + .16 * i + .08 * j, .12 + .15 * j, .4), (-1.1 + .16 * i + .08 * j, .12 + .15 * j, 1.1)], .075, 'red', n=6) for j in range(3) for i in range(6 - j)]; crate(s, 1.2, .8, .9, at=(1.0, 0, .7), a=-6); [s.box((1.0, .4, 1.17), (.62, .30, .02), 'red')]
    s.ringtube((0, 8.2, 0), 1.9, .14, 'wood', n=18, k=5, rot=(90, 0, 0)); [s.tube([(1.9 * math.cos(a), 8.2, 1.9 * math.sin(a)), (-1.9 * math.cos(a), 8.2, -1.9 * math.sin(a))], .07, 'wood', n=5) for a in np.arange(4) * TAU / 8]; [lamp(s, (1.9 * math.cos(a), 7.62, 1.9 * math.sin(a)), .62, True) for a in np.arange(8) * TAU / 8]; [s.tube([(1.9 * math.cos(a), 8.2, 1.9 * math.sin(a)), (0, 11.4, 0)], .03, 'sack', n=3) for a in np.arange(4) * TAU / 4 + .4]                    # a wagon wheel for a chandelier


@room
def SetOldMesquite(s):
    """Nobody built this one: the oldest cactus in the gulch grew up through the floor, and the room has turned into its garden. Its spring is dry, the mud of it cracked like a plate; saguaros with elf owls in them, prickly pears, a mesquite whose roots have come down through the roof, and a sun somebody painted on the wall for it a very long time ago."""
    with bay(s, 0, 16.1, 1.12):                    # the painted sun
        for q, w, m in ((2.35, .16, 'cream'), (1.7, .22, 'rust'), (1.0, .16, 'cream')): s.rings([[(e * math.cos(a) * q, 5.6 + e * math.sin(a) * q, .36 + zz) for a in np.arange(20) * TAU / 20] for e, zz in ((1, 0), (1, .02), (1 - w / q, .02), (1 - w / q, 0))], m, cap0=False, cap1=False, crease=20)
        [face(s, [(2.55 * math.cos(a - .09), 5.6 + 2.55 * math.sin(a - .09)), (3.25 * math.cos(a), 5.6 + 3.25 * math.sin(a)), (2.55 * math.cos(a + .09), 5.6 + 2.55 * math.sin(a + .09))], .38, ('cream', 'rust')[i % 2]) for i, a in enumerate(np.arange(16) * TAU / 16)]; [face(s, [(q * .32 - .12, 5.72), (q * .32 + .12, 5.72), (q * .32, 5.92)], .38, 'cream') for q in (-1, 1)]; face(s, [(-.4, 5.35), (0, 5.2), (.4, 5.35), (0, 5.28)], .38, 'cream')
    with bay(s, 0, 14.2, 1.12):                    # the spring: a basin of stones, cracked mud, one bright puddle left
        g = np.random.default_rng(2); [rock(s, (3.1 * math.cos(a), -.05, 1.5 * math.sin(a)), g.uniform(.34, .60), 'red rock', i, 7, g.uniform(.8, 1.4)) for i, a in enumerate(np.arange(15) * TAU / 15)]; flat(s, [(2.9 * math.cos(a), 1.3 * math.sin(a)) for a in np.arange(14) * TAU / 14], .05, 'mud')
        for i in range(17): x, z = g.uniform(-2.3, 2.3), g.uniform(-.95, .95); a0 = g.uniform(0, TAU); k = g.uniform(.24, .40); s.rings([[(x + k * e * math.cos(a0 + d), y, z + k * .8 * e * math.sin(a0 + d)) for d in np.arange(5) * TAU / 5] for e, y in ((1, .05), (1, .10), (.8, .085))], 'sand', cap0=False, crease=10)
        flat(s, [(.2 + .62 * math.cos(a), .1 + .36 * math.sin(a)) for a in np.arange(9) * TAU / 9], .115, 'charm')
    with bay(s, 28, 14.6): saguaro(s, 0, 0, 5.4, ((2.2, 1.15, 1.9, 200), (2.9, 1.0, 1.5, 20)), r=.46); s.rings([[(.13 * math.cos(a), 4.3 + .16 * math.sin(a), .455 + zz) for a in np.arange(7) * TAU / 7] for zz in (0, .02)], 'void', cap0=False); s.blob((0, 4.27, .47), (.10, .12, .07), 'hide', n=7, k=4); [s.blob((q * .045, 4.31, .54), .026, 'glow', n=5, k=3) for q in (-1, 1)]; [rock(s, (x, -.05, z), k, 'red rock', i, 7) for i, (x, z, k) in enumerate(((.9, .5, .4), (-.8, .4, .5), (.2, .9, .3)))]
    with bay(s, 332, 14.6): saguaro(s, 0, 0, 6.3, ((2.0, 1.2, 2.5, 160), (3.1, 1.05, 1.7, -10), (3.8, .9, 1.0, 95)), r=.52); [rock(s, (x, -.05, z), k, 'red rock', i + 5, 7) for i, (x, z, k) in enumerate(((-1.0, .5, .5), (.9, .6, .38)))]; pear(s, 1.7, .2, .9, 4)
    with bay(s, 58, 14.9): pear(s, 0, 0, 1.3, 1); pear(s, 1.4, .4, .9, 2); [s.spike((-1.4, 0, .4), (-1.4 + .95 * math.cos(a), .75 + .2 * math.sin(3 * a), .4 + .95 * math.sin(a)), .13, 'moss', n=4, curl=(0, .25, 0)) for a in np.arange(9) * TAU / 9]
    with bay(s, 90, 15.4):                    # an old camp, a very old camper
        s.blob((-.9, .30, .9), (.26, .25, .30), 'bone', n=8, k=5); [s.blob((-.9 + q * .10, .33, 1.17), (.06, .07, .04), 'void', n=5, k=3) for q in (-1, 1)]; s.rings([ring(q, y, 10, -.9, .85) for q, y in ((.52, .46), (.54, .49), (.24, .52), (.21, .74), (.12, .76))], 'hide', crease=20); [s.tube(bend([(-.9 + .5 * f, .08, 1.5 + .12 * i), (-.6 + .5 * f, .28, 1.5 + .12 * i), (-.2 + .4 * f, .08, 1.52 + .12 * i)], 3), .035, 'bone', n=4) for i, f in enumerate((0, .1, .2, .3))]
        for x, z, q, m in ((1.2, .8, 1.1, 'mud'), (2.1, .5, .8, 'teal'), (1.8, 1.4, .6, 'cream')): turned(s, tuple((a * q, y * q) for a, y in ((.26, 0), (.52, .36), (.56, .72), (.30, 1.10), (.24, 1.22), (.34, 1.34), (.26, 1.32))), m, x, z, n=9)
        heap(s, -2.6, .4, 1.4, .7, 'sand', 5); wheel(s, (-2.4, .75, .75), .8, 'wood', rot=(-24, 10, 0), spokes=8, hub='iron', t=.1)
    with bay(s, 302, 14.9): pear(s, 0, .1, 1.2, 9); saguaro(s, -1.6, .2, 2.2, (), r=.36); [s.blob((1.5 + .5 * i, .30 - .05 * i, .6 + .3 * (i % 2)), (.36 - .05 * i, .36 - .05 * i, .36 - .05 * i), 'cactus', n=10, k=5) for i in range(3)]; [s.spike((1.5 + .5 * i, .58 - .08 * i, .6 + .3 * (i % 2)), (1.5 + .5 * i, .82 - .08 * i, .6 + .3 * (i % 2)), .11, 'orange', n=6, steps=1) for i in range(3)]
    with bay(s, 270, 15.2): saguaro(s, .3, 0, 4.4, ((1.7, 1.0, 1.4, 180), (2.3, .9, .9, 10)), r=.40); heap(s, 1.4, .3, 1.7, .6, 'sand', 7); [rock(s, (x, -.05, z), k, 'red rock', i + 9, 7, 1.3) for i, (x, z, k) in enumerate(((-1.5, .4, .7), (-2.3, .8, .45), (-1.0, 1.1, .3)))]
    with bay(s, 135, 15.0): pear(s, -1.2, 0, 1.1, 14); saguaro(s, .5, .1, 3.1, ((1.3, .8, .9, 0),), r=.34); [s.spike((1.9, 0, .4), (1.9 + .85 * math.cos(a), .7 + .2 * math.sin(3 * a), .4 + .85 * math.sin(a)), .12, 'moss', n=4, curl=(0, .25, 0)) for a in np.arange(9) * TAU / 9]
    with bay(s, 232, 15.2): pear(s, -.5, 0, .9, 17); [rock(s, (x, -.05, z), k, 'red rock', i + 14, 7) for i, (x, z, k) in enumerate(((.9, .2, .6), (1.5, .7, .35)))]
    g = np.random.default_rng(21)                    # the mesquite's roots, down through the roof
    for i, b in enumerate((345, 8, 40, 75, 110, 150, 215, 255, 290, 318)):
        r1 = g.uniform(13.0, 15.0); P = bend([polar(8.2, b - 12, 11.7), polar(r1 - 1.6, b - 4, 9.4 + g.uniform(-.6, .6)), polar(r1, b, 6.8), polar(r1 + .5, b + 5, 4.8 - g.uniform(0, 1.6))], 9); s.tube(P, [.30 - .026 * k for k in range(10)], 'briar', n=6); leaves(s, P[4:], 'leaf', .20, i); i % 2 == 0 and [s.blob(tuple(p + V(.05, -.2, 0)), (.10, .13, .10), 'charm', n=6, k=4) for p in P[5:9:2]]


@room
def SetJuggernaut(s):
    """The depot's round house. The Juggernaut wouldn't fit through the door, so it came through the wall: a black engine with a plough like a jaw, its lamp still lit, bricks all over the floor; coal, a water crane, the lever frame, spare wheels, and Captain Vesper's chest and maps, for she's here in person this time."""
    with bay(s, 0, 15.2, 1.16):                    # the engine
        rails(s, -.6, 2.4, .9); s.tube([(0, 2.75, -1.2), (0, 2.75, .9)], 1.72, 'plate', n=16); s.ringtube((0, 2.75, .9), 1.74, .14, 'iron', n=18, k=5); disc(s, 0, 2.75, .92, 1.58, 'iron', .16, 16); s.ringtube((0, 2.75, 1.10), 1.05, .06, 'steel', n=16, k=4); [s.blob((1.36 * math.cos(a), 2.75 + 1.36 * math.sin(a), 1.10), .075, 'steel', n=5, k=3) for a in np.arange(12) * TAU / 12]; s.tube([(0, 2.75, 1.0), (0, 2.75, 1.42)], .13, 'brass', n=7); [s.box((0, 2.75, 1.42), (1.0, .10, .10), 'steel', rot=(0, 0, r)) for r in (35, -55)]
        [s.box((q * .62, 2.75 + .5, 1.16), (.5, .20, .06), 'glow', rot=(0, 0, -q * 24)) for q in (-1, 1)]                    # two lit slots in the smokebox door: it looks at you
        turned(s, ((.42, 4.2), (.34, 4.7), (.36, 5.7), (.62, 6.2), (.70, 6.5), (.56, 6.5)), 'iron', 0, .1, n=10); s.box((0, 4.70, 1.0), (.75, .75, .55), 'plate', bevel=.05); disc(s, 0, 4.72, 1.28, .31, 'glow', .06, 10); s.ringtube((0, 4.72, 1.31), .34, .06, 'brass', n=10, k=4)
        s.box((0, 1.05, .9), (4.4, .5, .7), 'red'); [s.tube([(q * 1.55, 1.05, 1.2), (q * 1.55, 1.05, 1.72)], .12, 'steel', n=7) for q in (-1, 1)]; [disc(s, q * 1.55, 1.05, 1.70, .36, 'steel', .08, 10) for q in (-1, 1)]
        [s.tube([(x, .92, 1.25), (x * 1.18, .10, 2.35 - .30 * abs(x))], .07, 'steel', n=4) for x in np.arange(-1.8, 1.9, .36)]; s.tube([(-2.15, .12, 1.75), (0, .10, 2.42), (2.15, .12, 1.75)], .10, 'iron', n=5); [s.box((q * 2.0, 1.7, -.1), (.9, 1.1, 1.5), 'plate') for q in (-1, 1)]; [s.tube([(q * 2.0, 1.75, .6), (q * 2.0, 1.75, 1.0)], .34, 'steel', n=9) for q in (-1, 1)]
        for q in (-1, 1): s.tube([(q * 1.3, 3.95, .7), (q * 1.3, 3.95, -1.1)], .09, 'copper', n=6); s.tube([(q * 2.55, .85, -.4), (q * 2.55, .85, -.2)], .82, 'iron', n=14)
        g = np.random.default_rng(5); O = [(3.5 * math.cos(a) * w, 2.7 + 3.5 * math.sin(a) * w) for a, w in zip(np.arange(16) * TAU / 16, (1.0, .92, 1.06, .95, 1.08, .97, 1.05, .9, 1.02, .94, 1.0, 1.0, 1.0, 1.0, 1.0, .95))]; O = [(x, max(0, y)) for x, y in O]; fixed(s, [(x, y, -.62 + .05 * x * x * .9) for x, y in O], [tuple(range(16))], 'void'); [s.box((x + g.uniform(-.2, .2), y + g.uniform(-.1, .1), -.35 + .045 * x * x), (.75, .42, .6), 'brick', rot=(0, 0, g.uniform(-20, 20))) for x, y in O if y > .3]
        [s.box((g.uniform(2.6, 5.0) * q, .16, g.uniform(.4, 2.6)), (.62, .32, .40), 'brick', rot=(g.uniform(-16, 16), g.uniform(0, 180), g.uniform(-10, 10))) for q in (-1, 1) for _ in range(8)]
    with bay(s, 45, 15.2): heap(s, .3, .7, 2.0, 1.5, 'coal', 4, 13); [rock(s, (x, 0, z), .22, 'coal', i, 6) for i, (x, z) in enumerate(((-1.9, 1.3), (-1.4, 2.0), (1.9, 1.9), (2.5, 1.0)))]; s.tube([(-1.2, .1, 2.0), (-1.7, 1.8, .9)], .04, 'wood', n=5); s.box((-1.1, .16, 2.1), (.44, .5, .06), 'steel', rot=(-26, 0, 0)); [s.box((2.7, .5 + .02 * i, .3), (.1, 1.0, .1), 'wood') for i in range(1)]
    with bay(s, 315, 15.0):                    # the water crane
        turned(s, ((.55, 0), (.55, .3), (.30, .5), (.26, 3.6), (.36, 3.7), (.36, 3.95)), 'verd', -.4, .1, n=9); s.tube(bend([(-.4, 3.8, .1), (.4, 4.5, .5), (1.5, 4.4, 1.0), (2.0, 3.6, 1.2)], 7), .22, 'verd', n=8); s.tube([(2.0, 3.6, 1.2), (2.05, 2.3, 1.2)], [.24, .20], 'hide', n=8); wheel(s, (-.4, 1.5, .42), .36, 'red'); s.box((1.9, .35, 1.2), (1.6, .7, 1.1), 'wood'); flat(s, [(1.2, .75), (2.6, .75), (2.6, 1.65), (1.2, 1.65)], .66, 'blue'); chain(s, [(1.9, 4.3, 1.1), (1.0, 2.0, 1.2)], .05)
    with bay(s, 90, 15.2):                    # the lever frame, under a signal
        s.box((0, .22, .5), (3.6, .44, .9), 'iron'); [(s.tube([(-1.45 + .36 * i, .3, .6), (-1.45 + .36 * i, 1.65, .6 + (.45 if i in (2, 5) else -.18))], .035, 'steel', n=5), s.tube([(-1.45 + .36 * i, 1.38, .6 + (.36 if i in (2, 5) else -.14)), (-1.45 + .36 * i, 1.72, .6 + (.47 if i in (2, 5) else -.19))], .055, ('red', 'blue', 'orange', 'white')[i % 4], n=6)) for i in range(9)]; shelf(s, 3.6, (2.4,), .3, 'wood', side=False, top=2.42); [turned(s, ((.16, 2.45), (.16, 2.7), (.05, 2.78)), 'brass', -1.2 + .6 * i, .27, n=8) for i in range(5)]
        s.tube([(2.6, 0, .5), (2.6, 5.8, .5)], .11, 'iron', n=6); s.box((2.0, 5.2, .58), (1.3, .34, .05), 'red', rot=(0, 0, -34)); s.box((1.72, 5.40, .62), (.14, .36, .05), 'white', rot=(0, 0, -34)); disc(s, 2.85, 5.0, .5, .16, 'glow', .1, 8)
    with bay(s, 270, 15.2):                    # wheels and rods
        for x, z, a in ((-1.6, .3, -14), (-.6, .7, -17), (1.5, .4, -14)):
            with s.at((x, .95, z), (a, 0, 0)): s.ringtube((0, 0, 0), .86, .10, 'iron', n=18, k=5); [s.tube([(0, 0, 0), (.82 * math.cos(t), .82 * math.sin(t), 0)], .05, 'rust', n=4) for t in np.arange(8) * TAU / 8]; s.tube([(0, 0, -.12), (0, 0, .16)], .17, 'rust', n=8); s.box((.0, -.55, 0), (.7, .3, .1), 'rust')
        table(s, 2.9, .9, 1.2, .8, .9); [s.box((2.6 + .25 * i, 1.0, .9), (.08, .08, .5), 'steel', rot=(0, 20 * i, 0)) for i in range(3)]
    with bay(s, 135, 15.2):                    # Vesper's things
        with s.at((-1.2, 0, .8), (0, 14, 0)): chest(s, m='dark')
        table(s, 1.0, .7, 2.2, 1.0, .86, 'wood', 'dark'); s.box((1.0, .915, .7), (1.9, .02, .8), 'page'); [s.tube([(.2, .93, .5), (.8, .93, .9), (1.4, .93, .6), (1.85, .93, .85)], .016, 'red', n=3)]; lamp(s, (1.8, .92, .45), .62, False, 'iron', 'charm'); candle(s, .25, .92, 1.0, .2); banner(s, .2, 5.6, 1.9, 2.7, 'red', .3, lambda x, y, z: s.rings([[(x + q * a, y + q * b, z + zz) for a, b in star(1, .36, 4)] for q, zz in ((.55, 0), (.5, .04))], 'ink', crease=20))
    with bay(s, 232, 15.2): [s.box((-.2 + .06 * i, .12 + .24 * j, .4 + .34 * i), (2.6, .22, .30), 'wood', rot=(0, 2 * j - 2, 0)) for j in range(3) for i in range(3)]; [s.tube([(1.5, .10 + .2 * i, .4), (1.5, .10 + .2 * i, 1.4)], .10, 'steel', n=6) for i in range(2)]
    [lamp(s, polar(13.2, b, 4.9), .95, True, 'iron', hang=3.6) for b in (30, 330)]


@room
def SetWardenPrime(s):
    """The top of the mesa's own tower, and older than the mesa's people: six standing stones, each cut with a sign and lit from inside it; stones that never came down hanging over them; the great balance, dead level; and the first Warden's face in the north wall, hands open, waiting to see what you'll do."""
    with bay(s, 0, 16.1, 1.16):                    # the face
        s.rings([[(x * w, y, .1 + z * d) for x, z in ((-1, 0), (-.94, .5), (-.6, .86), (0, 1), (.6, .86), (.94, .5), (1, 0))] for y, w, d in ((0, 3.6, 1.1), (1.0, 3.2, 1.3), (2.0, 2.3, 1.75), (3.2, 2.25, 1.8), (4.2, 2.5, 1.75), (5.4, 2.55, 1.7), (6.4, 2.35, 1.4), (7.2, 1.7, .8))], 'red rock', cap0=False, crease=26)
        s.box((0, 5.35, 1.78), (3.7, .62, .8), 'red rock', rot=(12, 0, 0), bevel=.12); s.box((0, 4.35, 1.95), (.72, 1.75, .75), 'red rock', taper=(.62, .7), bevel=.08); s.box((0, 3.0, 1.85), (1.9, .34, .5), 'red rock', bevel=.08); s.box((0, 2.62, 1.82), (1.7, .30, .5), 'red rock', bevel=.08); s.box((0, 2.82, 1.92), (1.6, .07, .3), 'charm'); [s.box((q * 1.08, 4.72, 1.72), (.82, .28, .3), 'charm', rot=(0, 0, q * 5)) for q in (-1, 1)]; [s.box((q * 1.45, 3.7, 1.55), (.6, .5, .7), 'red rock', bevel=.12) for q in (-1, 1)]
        s.rings([[(q * x, 6.15 + q * y, 1.36 + zz) for x, y in star(1, .55, 6)] for q, zz in ((.46, 0), (.46, .14))], 'charm', crease=10); [s.tube([(q * .5, 6.1, 1.42), (q * 1.4, 6.25, 1.25), (q * 2.0, 5.95, .9)], .05, 'charm', n=4) for q in (-1, 1)]
        for q in (-1, 1): s.box((q * 3.0, .55, 2.1), (1.9, .6, 1.6), 'red rock', rot=(-8, 0, q * 5), bevel=.18); [s.tube(bend([(q * 3.0 + (i - 1.5) * .46, .72, 2.8), (q * 3.0 + (i - 1.5) * .50, .78, 3.35), (q * 3.0 + (i - 1.5) * .50, 1.12, 3.62)], 3), .22, 'red rock', n=6) for i in range(4)]; s.tube(bend([(q * 3.0 - q * .95, .75, 1.9), (q * 3.0 - q * 1.35, .95, 2.3), (q * 3.0 - q * 1.2, 1.25, 2.6)], 3), .22, 'red rock', n=6); s.blob((q * 3.0, 1.75, 2.3), (.30, .38, .30), 'charm', n=7, k=4)
    M = 'stone'
    def sign(k):
        T = np.linspace(0, TAU, 9)
        return ([[(.42 * math.cos(a), .42 * math.sin(a)) for a in T], [(0, -.42), (0, .42)]], [[(-.4, -.4), (0, .45), (.4, -.4), (-.4, -.4)], [(-.2, 0), (.2, 0)]], [[(.08 * t * math.cos(t), .08 * t * math.sin(t)) for t in np.linspace(.4, 5.8, 12)]], [[(-.42, -.2), (-.2, .25), (0, -.2), (.2, .25), (.42, -.2)], [(-.42, -.45), (.42, -.45)]], [[(0, -.45), (0, .45)], [(-.35, .1), (0, .45), (.35, .1)], [(-.35, -.3), (.35, -.3)]], [[(-.4, .4), (.4, .4), (-.4, -.4), (.4, -.4), (-.4, .4)]])[k]
    for k, b in enumerate((45, 90, 135, 232, 270, 315)):                    # the stones
        with bay(s, b, 14.9 if b != 232 else 15.1):
            w, h, t = (1.05, 4.4, .55); s.rings([[(x * w * q + .08 * y * math.sin(k * 2), y, z * t * q + .1 * math.sin(k + y)) for x, z in ((-1, -.8), (-.86, .8), (.0, 1.0), (.86, .8), (1, -.8))] for y, q in ((0, 1.12), (.8, 1.0), (2.6, .94), (3.8, .86), (h, .58))], M, cap0=False, crease=14); [s.tube([(x * 1.15, 2.35 + y * 1.25, .62 + .1 * math.sin(k + 2.4) - .05 * abs(x)) for x, y in L], .055, 'charm', n=4) for L in sign(k)]
            [rock(s, (x, -.05, z), q, M, k * 3 + i, 7) for i, (x, z, q) in enumerate(((-1.5, .3, .42), (1.45, .5, .34), (.6, .95, .22)))]; [s.rings([[(x + q * e * math.cos(a), y + q * f, z_ + q * e * math.sin(a)) for a in np.arange(7) * TAU / 7] for e, f in ((.2, -.62), (.8, -.2), (.95, .15), (.5, .42))], M, crease=10) for x, y, z_, q in ((-.7, 6.0, .3, .62), (.8, 6.9, .1, .45), (.1, 7.7, .5, .30))]; [s.blob((x, y, z_), (.05, .10, .05), 'charm', n=4, k=3) for x, y, z_ in ((-.7, 5.3, .3), (.8, 6.35, .1))]
    with bay(s, 67.5, 13.5):                    # the great balance
        turned(s, ((.62, 0), (.62, .2), (.34, .35), (.18, .6), (.16, 2.5), (.28, 2.6), (.06, 2.95)), 'brass', n=9); s.tube([(-1.5, 2.62, 0), (0, 2.78, 0), (1.5, 2.62, 0)], .08, 'brass', n=6)
        for q in (-1, 1): [s.tube([(q * 1.5, 2.62, 0), (q * 1.5 + .5 * math.cos(a), 1.3, .5 * math.sin(a))], .018, 'gold', n=3) for a in np.arange(3) * TAU / 3 + .5]; turned(s, ((.10, 1.08), (.42, 1.15), (.60, 1.32), (.55, 1.32), (.35, 1.2)), 'brass', q * 1.5, 0, n=10); q < 0 and rock(s, (-1.5, 1.2, 0), .26, M, 4, 7); q > 0 and s.blob((1.5, 1.44, 0), (.16, .22, .16), 'charm', n=6, k=4)
    for b, k in ((292.5, 0), (112.5, 1), (247.5, 2)):                    # bowls that burn by themselves
        x, _, z = polar(13.6, b); turned(s, ((.5, 0), (.36, .2), (.26, .9), (.55, 1.15), (.72, 1.4), (.6, 1.42), (.4, 1.3)), M, x, z, n=9); [s.spike((x + .24 * math.cos(a), 1.32, z + .24 * math.sin(a)), (x + .12 * math.cos(a), 2.1 + .35 * math.sin(3 * a), z + .12 * math.sin(a)), .19, 'charm' if k != 1 else 'glow', n=5) for a in np.arange(5) * TAU / 5]


# ================================================================== Bigdig
def plates(s, x0, x1, y0, y1, z, m='plate', d=.10, riv='steel'):
    s.box(((x0 + x1) / 2, (y0 + y1) / 2, z + d / 2), (x1 - x0, y1 - y0, d), m); [s.blob((x, y, z + d), (.045, .045, .03), riv, n=5, k=3) for x in (x0 + .12, x1 - .12) for y in (y0 + .12, y1 - .12)]


def tyre(s, x, y, z, r=.55, rot=(90, 0, 0)): s.ringtube((x, y, z), r, r * .30, 'coal', n=14, k=6, rot=rot)


def oildrum(s, x, z, m='red', y=0.0, lid=True, r=.38, h=1.05):
    turned(s, ((r, y), (r, y + h)), m, x, z, n=11); [s.ringtube((x, y + h * f, z), r * 1.02, .028, 'steel', n=11, k=3, rot=(90, 0, 0)) for f in (.02, .34, .67, .98)]; not lid and flat(s, [(x + r * .92 * math.cos(a), z + r * .92 * math.sin(a)) for a in np.arange(11) * TAU / 11], y + h + .012, 'void')


def fang(s, p, q, w=.22, m='copper'): s.spike(p, q, w, m, n=5, steps=2)


@room
def SetCopperjaw(s):
    """Copperjaw Grubb is paid to sit on a box, so he's made himself comfortable: the strongbox, with a sofa cushion on it, inside the biggest set of copper jaws in Bigdig; his gym, with a punchbag that's lost every round; a barber's chair and a shelf of other people's teeth; and the lot he's meant to be watching, brought upstairs in heaps."""
    with bay(s, 0, 15.0, 1.18):                    # the jaws, and the box in them
        for up in (0, 1):
            A = np.linspace(.12, math.pi - .12, 13); P = [(3.3 * math.cos(a), (.35 if not up else 5.0) + (.25 if not up else .55) * math.sin(a) * (1 if not up else 1), -.3 + 1.7 * math.sin(a)) for a in A]; s.tube(P, .42, 'copper', n=7); [s.tube([P[i], tuple(V(*P[i]) + V(0, 0, .02))], .47, 'cu', n=7) for i in (2, 6, 10)]
            for i in range(1, 12): p = V(*P[i]); L = (1.15 if i in (3, 9) else .72) * (1 if not up else -1); fang(s, tuple(p + V(0, .2 * (1 if not up else -1), 0)), tuple(p + V(0, .25 * (1 if not up else -1) + L, .06)), .25, 'gold' if i in (3, 9) else 'bone')
        for q in (-1, 1): s.tube([(q * 3.3, .4, -.1), (q * 3.65, 2.7, -.5), (q * 3.3, 5.0, -.1)], .36, 'girder', n=6); gear(s, (q * 3.55, 2.7, .0), .85, 10, .3, 'brass'); s.tube([(q * 2.7, .9, .1), (q * 3.05, 4.4, .1)], .12, 'steel', n=6); s.tube([(q * 2.8, 1.7, .1), (q * 2.95, 3.6, .1)], .20, 'red', n=7)
        s.box((0, .95, .1), (2.5, 1.9, 1.5), 'plate', bevel=.06); [s.box((x, .95, .1), (.16, 1.96, 1.58), 'steel') for x in (-1.05, 1.05)]; [s.box((0, y, .1), (2.56, .14, 1.56), 'steel') for y in (.12, 1.8)]; disc(s, 0, .98, .86, .46, 'steel', .10, 14); wheel(s, (0, .98, 1.02), .40, 'brass', spokes=5, hub='brass', t=.10); [s.blob((x, y, .88), .05, 'brass', n=5, k=3) for x in (-.8, .8) for y in (.4, .95, 1.5)]
        s.box((0, 2.02, .15), (1.7, .26, 1.25), 'red', bevel=.10); s.box((0, 2.75, -.45), (1.9, 1.4, .26), 'red', bevel=.10); [s.box((q * .98, 2.35, .1), (.24, .62, 1.2), 'red', bevel=.10) for q in (-1, 1)]; [s.box((x, .16 + .26 * i, 1.45 - .28 * i), (1.0, .26, .5), 'girder') for i, x in ((0, -1.75), (1, -1.75))]; None
    with bay(s, 45, 15.0):                    # the gym
        s.tube([(-1.0, 0, .3), (-1.0, 4.2, .3), (.4, 4.2, .9)], .10, 'girder', n=6); chain(s, [(.4, 4.15, .9), (.4, 3.2, .9)], .06); turned(s, ((.20, 3.2), (.46, 3.05), (.50, 2.2), (.48, 1.4), (.36, 1.05), (.10, .95)), 'hide', .4, .9, n=10); s.ringtube((.4, 2.6, .9), .50, .05, 'dark', n=10, k=3, rot=(90, 0, 0)); s.box((.4, 2.05, 1.38), (.5, .36, .06), 'cream', rot=(0, 0, 14))
        s.box((2.3, .48, .7), (.6, .14, 1.9), 'red', bevel=.04); [s.box((2.3, .22, z), (.5, .44, .10), 'steel') for z in (.0, 1.4)]; [s.tube([(q * .55 + 2.3, 0, .0), (q * .55 + 2.3, 1.3, .0)], .05, 'steel', n=5) for q in (-1, 1)]; s.tube([(1.0, 1.34, .02), (3.6, 1.34, .02)], .045, 'steel', n=6); [s.tube([(2.3 + q * x, 1.34, .02), (2.3 + q * (x + .13), 1.34, .02)], r_, m, n=12) for q in (-1, 1) for x, r_, m in ((.85, .44, 'iron'), (1.0, .34, 'rust'))]; [(s.tube([(-2.6 + .5 * i, .16, 1.0), (-2.35 + .5 * i, .16, 1.0)], .04, 'steel', n=5), [s.blob((-2.6 + .5 * i + d, .16, 1.0), (.10, .17, .17), 'iron', n=7, k=4) for d in (0, .28)]) for i in range(3)]
    with bay(s, 315, 15.1):                    # teeth
        shelf(s, 4.2, (1.55, 2.35, 3.15), .42, 'girder', top=3.9)
        for j, y in enumerate((1.6, 2.4, 3.2)):
            for i in range(4):
                x = -1.5 + i * 1.0; q = .20 + .04 * ((i + j) % 3)
                for u in (0, 1): s.tube([(x + q * math.cos(a), y + .06 + u * .20, .34 + q * .9 * math.sin(a)) for a in np.linspace(0, math.pi, 7)], .05, ('red', 'copper', 'rose')[(i + j) % 3], n=5); [s.box((x + q * math.cos(a), y + (.13 if u == 0 else .19), .34 + q * .9 * math.sin(a)), (.05, .08, .05), 'white' if (k + i) % 5 else 'gold', rot=(0, math.degrees(-a), 0)) for k, a in enumerate(np.linspace(.2, math.pi - .2, 7))]
        turned(s, ((.42, 0), (.42, .08), (.12, .16), (.10, .5)), 'steel', .3, 1.5, n=10); s.box((.3, .62, 1.5), (.82, .18, .86), 'verd', bevel=.06); s.box((.3, 1.15, 1.08), (.78, 1.0, .18), 'verd', rot=(-14, 0, 0), bevel=.06); s.box((.3, 1.78, .90), (.40, .24, .14), 'verd', rot=(-14, 0, 0), bevel=.05); [s.box((.3 + q * .50, .86, 1.5), (.12, .10, .7), 'steel') for q in (-1, 1)]; s.box((.3, .30, 2.1), (.5, .08, .3), 'steel', rot=(20, 0, 0)); s.tube(bend([(-.9, 0, 1.3), (-.9, 1.9, 1.3), (-.5, 2.35, 1.45), (-.1, 2.15, 1.6)], 6), .04, 'steel', n=5); turned(s, ((.22, 2.0), (.10, 2.14), (.04, 2.2)), 'glow', -.06, 1.6, n=8)
    with bay(s, 90, 14.9):                    # the lot, in a heap
        g = np.random.default_rng(3); heap(s, .1, .2, 2.7, 1.5, 'rust', 2, 13); [tyre(s, x, y, z, r_, (a, b_, 0)) for x, y, z, r_, a, b_ in ((-1.9, .2, 1.4, .55, 90, 0), (-1.9, .52, 1.4, .52, 90, 0), (1.7, .65, 1.2, .55, 20, 30), (.3, 1.6, .5, .5, 70, 0))]
        for i in range(16): a = g.uniform(0, TAU); q = g.uniform(.5, 2.2); y = 1.45 * (1 - q / 2.9); s.box((.1 + q * math.cos(a), y + .1, .2 + .8 * q * abs(math.sin(a))), (g.uniform(.3, 1.1), .07, g.uniform(.3, .7)), ('plate', 'verd', 'orange', 'girder', 'cu')[i % 5], rot=(g.uniform(-40, 40), g.uniform(0, 180), g.uniform(-40, 40)))
        [gear(s, (x, y, z), r_, 9, .1, m, rot=(a, 20, 0)) for x, y, z, r_, m, a in ((-.7, 1.3, 1.0, .42, 'brass', -40), (1.1, 1.2, .9, .3, 'cu', -60), (2.3, .3, 1.6, .5, 'steel', -80))]; s.tube(bend([(-.4, 1.4, .5), (-.6, 2.3, .4), (.1, 2.6, .3)], 4), .10, 'cu', n=7); s.box((.9, 1.9, .3), (1.1, .5, .8), 'blue', rot=(12, 20, -14), bevel=.10); [s.blob((.55 + .7 * i, 1.85 - .1 * i, .78), (.12, .12, .06), 'glow' if i else 'glass', n=7, k=4) for i in range(2)]
    with bay(s, 270, 15.4):                    # tool wall and a sign with a hand on it: keep out
        s.box((0, 2.3, .12), (5.4, 2.6, .10), 'plank'); [s.tube([(x, 3.2, .26), (x + .02, 2.2, .26)], .05, m, n=5) for x, m in ((-2.3, 'red'), (-1.9, 'wood'), (-1.5, 'wood'))]; [s.box((x, 3.25, .28), (.34, .18, .14), 'steel') for x in (-1.9, -1.5)]; s.ringtube((-2.3, 3.32, .26), .14, .05, 'steel', n=8, k=4); [s.box((-.9 + .22 * i, 2.8, .26), (.08, 1.1 - .12 * i, .05), 'steel') for i in range(6)]; [tyre(s, 1.1 + .9 * i, 2.2, .32, .40, (0, 0, 0)) for i in range(2)]
        disc(s, 1.55, 4.85, .3, .78, 'red', .10, 18); s.ringtube((1.55, 4.85, .42), .78, .05, 'glow', n=18, k=4); s.box((1.5, 4.72, .45), (.36, .42, .08), 'cream', bevel=.03); [s.tube([(1.36 + .10 * i, 4.9, .46), (1.34 + .115 * i, 5.24 - .03 * abs(i - 1.5), .46)], .05, 'cream', n=5) for i in range(4)]; s.tube([(1.66, 4.75, .46), (1.92, 4.98, .46)], .05, 'cream', n=5)
        table(s, -.2, 1.0, 4.6, .9, .9, 'plate', 'girder'); s.box((-1.6, 1.1, 1.0), (.5, .3, .4), 'verd'); s.tube([(-1.6, 1.12, 1.2), (-1.6, 1.12, 1.5)], .05, 'steel', n=5); [oildrum(s, x, z, m) for x, z, m in ((2.7, 1.2, 'orange'), (3.2, .5, 'verd'))]
    with bay(s, 135, 15.1):                    # the barrier off the lot, and its box
        s.box((-1.2, .6, .7), (.7, 1.2, .7), 'orange', bevel=.04); s.blob((-1.2, 1.35, .7), (.16, .18, .16), 'glow', n=8, k=4)
        for i in range(8): s.box((-.65 + .46 * i, 1.0 + .16 * i, .7), (.48, .16, .10), ('red', 'cream')[i % 2], rot=(0, 0, 19))
        oildrum(s, 1.4, 1.5, 'rust', lid=False); [s.spike((1.4 + .16 * math.cos(a), 1.0, 1.5 + .16 * math.sin(a)), (1.4 + .1 * math.cos(a), 1.75 + .25 * math.sin(3 * a), 1.5 + .1 * math.sin(a)), .13, 'glow', n=5) for a in np.arange(5) * TAU / 5]; [stool(s, x, z, .45, 'girder') for x, z in ((.4, 1.9), (2.4, 1.8))]
    with bay(s, 232, 15.2): tyre(s, 0, .16, .6); tyre(s, .04, .48, .62); tyre(s, -.02, .80, .58); oildrum(s, 1.4, .6, 'blue')
    [s.tube(bend([polar(14.4, b, 7.4), polar(13.4, b + 11, 6.7), polar(14.4, b + 22, 7.4)], 6), .025, 'dark', n=3) for b in (22.5, 67.5, 270, 315)]; [s.blob(polar(13.75, b + 6 + 5 * i, 6.74 + .10 * abs(i - 1)), (.11, .15, .11), ('glow', 'charm', 'glow')[i], n=6, k=4) for b in (22.5, 67.5, 270, 315) for i in range(3)]


@room
def SetDrillmasterVane(s):
    """Drillmaster Vane's workshop, everything on its mark: the great bit hangs from its gantry over the test bore, still turning if you listen; bits by the dozen in order of size, cores by depth, gauges by pressure; a lathe, a rail truck, and a row of hard hats that have never been dropped."""
    with bay(s, 0, 14.9, 1.14):                    # the drill
        for q in (-1, 1): s.tube([(q * 3.2, 0, -.5), (q * 2.0, 7.0, -.2)], .22, 'girder', n=4, power=1.0, phase=math.pi / 4); s.tube([(q * 3.0, 0, 1.2), (q * 1.9, 7.0, .2)], .18, 'girder', n=4, power=1.0, phase=math.pi / 4); [s.tube([(q * (3.1 - .17 * y), y, -.45 + .04 * y), (q * (3.0 - .16 * (y + 1.4)), y + 1.4, 1.2 - .14 * (y + 1.4))], .06, 'steel', n=4) for y in (.6, 2.2, 3.8)]; s.box((q * 3.1, .14, .35), (1.2, .28, 2.4), 'plate')
        s.box((0, 7.1, 0), (5.2, .55, .9), 'girder'); gear(s, (-1.0, 7.1, .62), .95, 14, .24, 'brass'); gear(s, (.72, 7.35, .62), .62, 9, .24, 'cu'); s.tube([(0, 7.0, 0), (0, 5.4, 0)], .30, 'steel', n=9); turned(s, ((.55, 5.5), (1.05, 5.3), (1.05, 4.6), (.8, 4.4)), 'plate', n=12); [s.ringtube((0, y, 0), 1.06, .06, 'brass', n=12, k=4, rot=(90, 0, 0)) for y in (5.25, 4.65)]
        T = np.linspace(0, 1, 9); s.rings([ring(.88 * (1 - .82 * t ** 1.5) + .02, 4.4 - 3.7 * t, 10) for t in T], 'steel', crease=24)                    # the bit: a cone with three blades wound down it
        for k in range(3): s.tube([(.98 * (1 - .80 * t ** 1.5) * math.cos(TAU * (k / 3 + 1.4 * t)), 4.35 - 3.65 * t, .98 * (1 - .80 * t ** 1.5) * math.sin(TAU * (k / 3 + 1.4 * t))) for t in np.linspace(0, 1, 19)], [.20 - .13 * t for t in np.linspace(0, 1, 19)], 'gold' if k == 0 else 'steel', n=4)
        turned(s, ((1.5, 0), (1.5, .30), (1.15, .42), (1.05, .30)), 'girder', n=16); flat(s, [(1.08 * math.cos(a), 1.08 * math.sin(a)) for a in np.arange(14) * TAU / 14], .26, 'charm'); [s.box((1.33 * math.cos(a), .38, 1.33 * math.sin(a)), (.22, .12, .22), ('orange', 'ink')[i % 2], rot=(0, -math.degrees(a), 0)) for i, a in enumerate(np.arange(16) * TAU / 16)]
        for q in (-1, 1): s.tube(bend([(q * 1.0, 5.0, .1), (q * 1.9, 4.6, .6), (q * 2.3, 3.0, .8), (q * 2.7, 1.6, .9)], 7), .12, 'cu', n=6)
    with bay(s, 45, 15.6):                    # the bits, in order
        s.box((0, 1.0, .22), (6.6, .16, .5), 'wood'); s.box((0, 2.6, .12), (6.6, .16, .3), 'wood'); [s.box((q * 3.2, 1.5, .16), (.18, 3.0, .32), 'wood') for q in (-1, 1)]
        for i in range(10): x, h, q = -2.85 + .63 * i, 1.0 + .20 * i, .08 + .018 * i; s.rings([ring(q * (1 - .9 * t), 1.10 + h * t, 7, x, .3) for t in (0, .35, .75, 1)], 'steel', crease=20); s.tube([(x + q * 1.12 * (1 - .85 * t) * math.cos(9 * t), 1.10 + h * t, .3 + q * 1.12 * (1 - .85 * t) * math.sin(9 * t)) for t in np.linspace(0, 1, 13)], q * .26, ('steel', 'gold', 'cu')[i % 3], n=3); s.box((x, .84, .49), (.26, .14, .02), 'cream')
        [crate(s, 1.1, .7, .7, at=(x, 0, .55), a=a, m='plate', trim='orange') for x, a in ((-2.2, 0), (-.8, 0), (.6, 0), (2.0, 0))]
    with bay(s, 315, 15.7):                    # the cores
        shelf(s, 6.0, (.35, 1.05, 1.75, 2.45, 3.15), .62, 'girder', top=3.7)
        for j, y in enumerate((.52, 1.22, 1.92, 2.62, 3.32)):
            for i in range(8):
                g = np.random.default_rng(j * 9 + i); z = .44; x0 = -2.72 + .70 * i; X = [x0, x0 + .12 + .2 * g.uniform(), x0 + .40 + .1 * g.uniform(), x0 + .62]; [s.tube([(X[k], y, z), (X[k + 1], y, z)], .13, ('sand', 'rust', 'slag', 'stone', 'charm' if (i + j) % 7 == 0 else 'pale')[(i + j * 2 + k) % 5], n=7) for k in range(3)]
    with bay(s, 90, 15.4):                    # pressure
        plates(s, -2.6, 2.6, 1.0, 3.7, .1, 'plate'); [gauge(s, (-2.0 + 1.0 * i, 3.05 - .95 * j, .24), .36 if j == 0 else .28, 40 + 37 * ((i * 3 + j) % 7)) for j in range(2) for i in range(5)]; [s.tube([(-2.0 + 1.0 * i, 1.05, .22), (-2.0 + 1.0 * i, 0, .22)], .07, ('cu', 'verd', 'red')[i % 3], n=6) for i in range(5)]; s.box((0, .5, .9), (4.6, .9, .5), 'girder'); [(s.tube([(-1.8 + .6 * i, .95, .9), (-1.8 + .6 * i, 1.65, .9 + (.25 if i % 2 else -.1))], .04, 'steel', n=5), s.blob((-1.8 + .6 * i, 1.7, .9 + (.27 if i % 2 else -.11)), .10, ('red', 'orange', 'blue')[i % 3], n=7, k=4)) for i in range(7)]; [s.blob((-2.2 + .55 * i, 4.0, .24), (.12, .12, .08), 'glow' if i % 3 == 0 else 'glass', n=7, k=4) for i in range(9)]
    with bay(s, 270, 15.0):                    # the lathe
        s.box((0, .55, .5), (4.4, 1.1, .8), 'verd', bevel=.04); s.box((0, 1.14, .5), (4.6, .10, .9), 'steel'); s.box((-1.7, 1.75, .5), (.9, 1.2, .8), 'verd', bevel=.06); None; s.tube([(-1.25, 1.75, .5), (-1.05, 1.75, .5)], .42, 'steel', n=12); s.tube([(-1.05, 1.75, .5), (.9, 1.75, .5)], .18, 'brass', n=9); None; s.box((1.35, 1.6, .5), (.7, .9, .6), 'verd', bevel=.05); s.spike((1.0, 1.75, .5), (.75, 1.75, .5), .10, 'steel', n=6); s.box((.1, 1.32, .75), (.6, .3, .5), 'plate'); wheel(s, (.1, 1.30, 1.06), .26, 'red'); gear(s, (-2.25, 1.75, .5), .62, 12, .14, 'brass', rot=(0, 90, 0), hole=.3); s.box((-2.1, 2.9, .3), (.14, 1.4, .10), 'hide'); [s.tube(bend([(-.2 + .3 * i, 1.2, 1.0), (-.1 + .3 * i, 1.0, 1.2), (.1 + .3 * i, .5, 1.15), (.0 + .3 * i, .1, 1.3)], 4), .025, 'gold', n=3) for i in range(4)]
        shelf(s, 4.4, (2.95,), .3, 'girder', side=False, top=2.97); [s.box((-1.4 + .5 * i, 3.10, .28), (.34, .20, .2), ('red', 'orange', 'blue', 'verd')[i % 4]) for i in range(7)]
    with bay(s, 135, 15.0):                    # a truck of spoil on its rails
        with s.at((.2, 0, .7), (0, 90, 0)): rails(s, -2.2, 2.2, .5, m='steel')
        s.box((.2, .75, .7), (2.2, .16, 1.15), 'girder'); s.rings([[(.2 + x * w, y, .7 + z * d) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((.83, .82, .46), (1.65, 1.15, .68))], 'plate', crease=20); heap(s, .2, .7, .98, .42, 'slag', 4, 9, 1.55); [s.rings([ring(q, 1.7 + h, 5, .2 + x, .7 + z) for q, h in ((.12, 0), (.14, .2), (.01, .45))], 'charm', crease=8) for x, z in ((-.3, .1), (.35, -.15))]; [s.tube([(.2 + x, .40, .7 + q * .42), (.2 + x, .40, .7 + q * .54)], .24, 'steel', n=10) for x in (-.7, .7) for q in (-1, 1)]
    with bay(s, 232, 15.6):                    # hats and lockers
        [plates(s, -1.5 + .75 * i, -.8 + .75 * i, .1, 2.0, .1 + 0 * i, ('verd', 'girder')[i % 2], .5) for i in range(4)]; [s.box((-1.15 + .75 * i, 1.55 - .1 * k, .62), (.34, .04, .02), 'void') for i in range(4) for k in range(3)]; [turned(s, ((.21, 2.06), (.20, 2.14), (.17, 2.24), (.06, 2.31)), ('orange', 'cream', 'orange', 'red')[i], -1.15 + .75 * i, .36, n=9) for i in range(4)]


@room
def SetLieutenantSorrel(s):
    """The bridge and foredeck of a Threadfleet barge, bolted to the top of a tower because the locks can't be watched from the water: the wheelhouse, twin funnels, her boat in its davits, the capstan with a real anchor chain on it, and the cargo that sails on the Admiral's tide, strapped down in glowing cans."""
    with bay(s, 0, 15.3, 1.14):                    # the wheelhouse
        s.box((0, .5, .1), (8.6, 1.0, 2.4), 'plate'); s.box((0, 1.04, .1), (8.8, .12, 2.6), 'plank'); plates(s, -3.0, 3.0, 1.1, 2.5, .0, 'cream', .16, 'brass'); [s.box((x, 3.2, .08), (.16, 1.5, .2), 'cream') for x in (-3.0, -1.8, -.6, .6, 1.8, 3.0)]; s.rings([[(x, y, .05 + z) for x, y in ((-3.0, 2.5), (3.0, 2.5), (3.0, 3.9), (-3.0, 3.9))] for z in (0, .02)], 'glow', cap0=False); s.box((0, 4.02, .2), (6.6, .24, 1.6), 'navy'); s.box((0, 4.24, .1), (6.0, .20, 1.2), 'cream'); [s.box((q * 3.0, 2.5, -.5), (.16, 3.0, 1.1), 'cream') for q in (-1, 1)]
        for q in (-1, 1): turned(s, ((.62, 3.9), (.62, 6.4), (.70, 6.5), (.70, 7.2), (.58, 7.2)), 'navy', q * 1.7, -.5, n=12); s.ringtube((q * 1.7, 5.7, -.5), .64, .16, 'orange', n=12, k=4, rot=(90, 0, 0)); s.ringtube((q * 1.7, 7.2, -.5), .66, .06, 'steel', n=12, k=4, rot=(90, 0, 0))
        s.tube([(0, 4.3, -.2), (0, 7.8, -.2)], .08, 'steel', n=6); s.tube([(-1.2, 6.6, -.2), (1.2, 6.6, -.2)], .05, 'steel', n=5); s.blob((0, 5.0, .1), (.20, .26, .20), 'glow', n=8, k=5); s.sheet(lambda u, v: (.06 + 1.3 * u, 7.7 - .8 * v, -.2 + .10 * math.sin(7 * u)), 5, 3, .02, 'navy'); s.rings([[(.7 + q_ * x, 7.3 + q_ * y, -.10 + z) for x, y in star(1, .42, 6)] for q_, z in ((.24, 0), (.24, .05))], 'white', crease=20)
        for x in np.arange(-4.2, 4.3, 1.05): abs(x) > 1.0 and s.tube([(x, 1.1, 1.3), (x, 2.05, 1.3)], .045, 'brass', n=5)
        for q in (-1, 1): [s.tube([(q * 1.05, y, 1.3), (q * 4.2, y, 1.3)], .04, 'brass', n=5) for y in (1.6, 2.05)]; s.ringtube((q * 3.2, 1.7, 1.38), .34, .09, 'red', n=12, k=5); [s.box((q * 3.2 + .34 * math.cos(a), 1.7 + .34 * math.sin(a), 1.38), (.16, .10, .21), 'cream', rot=(0, 0, math.degrees(a))) for a in np.arange(4) * TAU / 4 + .78]; s.box((0, .5, 1.75), (1.9, .34, .5), 'plank') if q > 0 else s.box((0, .82, 1.45), (1.9, .34, .5), 'plank')
        turned(s, ((.30, 1.1), (.20, 1.3), (.16, 2.0)), 'dark', 0, .75, n=8); wheel(s, (0, 2.35, .92), .66, 'wood', spokes=8, hub='brass', t=.09); [s.tube([(.64 * math.cos(a), 2.35 + .64 * math.sin(a), .92), (.88 * math.cos(a), 2.35 + .88 * math.sin(a), .92)], .035, 'wood', n=5) for a in np.arange(8) * TAU / 8]; turned(s, ((.22, 1.1), (.14, 1.25), (.12, 1.95)), 'brass', 1.35, .8, n=8); disc(s, 1.35, 2.2, .72, .30, 'brass', .16, 12); s.box((1.42, 2.28, .90), (.05, .26, .03), 'red', rot=(0, 0, -36))
    with bay(s, 45, 15.2):                    # the boat
        for q in (-1, 1): s.tube(bend([(q * 1.9, 0, .1), (q * 1.9, 3.0, .1), (q * 1.9, 3.9, .7), (q * 1.9, 3.7, 1.5)], 7), .11, 'cream', n=6); [s.tube([(q * 1.9, 3.7, 1.4 + e), (q * 1.8, 2.45, 1.1 + e)], .025, 'sack', n=3) for e in (-.1, .1)]; s.box((q * 1.9, .15, .2), (.6, .3, .6), 'plate')
        s.sheet(lambda u, v: (-2.5 + 5.0 * u, 1.55 + .45 * abs(2 * u - 1) ** 2 + (1 - math.cos((2 * v - 1) * math.pi / 2)) * .75, 1.1 + math.sin((2 * v - 1) * math.pi / 2) * .68 * (1 - abs(2 * u - 1) ** 2.6)), 10, 8, .07, 'cream', back='plank'); s.sheet(lambda u, v: (-2.3 + 4.6 * u, 2.40 + .30 * abs(2 * u - 1) ** 2 + .30 * math.sin(math.pi * v), 1.1 + (v - .5) * 1.3 * (1 - abs(2 * u - 1) ** 2.6)), 8, 4, .03, 'navy'); [s.ringtube((-.9 + 1.8 * i, 1.95, 1.78), .24, .07, 'red', n=10, k=4) for i in range(2)]
    with bay(s, 315, 14.9):                    # the capstan
        turned(s, ((.95, 0), (.95, .22), (.55, .4), (.42, .9), (.52, 1.35), (.72, 1.5), (.72, 1.75), (.30, 1.85)), 'plate', -.3, .4, n=12); [s.box((-.3 + .74 * math.cos(a), 1.62, .4 + .74 * math.sin(a)), (.18, .14, .18), 'void', rot=(0, -math.degrees(a), 0)) for a in np.arange(6) * TAU / 6]; [s.tube([(-.3 + .7 * math.cos(a), 1.62, .4 + .7 * math.sin(a)), (-.3 + 1.7 * math.cos(a), 1.66, .4 + 1.7 * math.sin(a))], .06, 'wood', n=6) for a in (.5, 1.7, 2.7)]
        chain(s, [(-.3 + .52 * math.cos(a), .72 + .04 * i, .4 + .52 * math.sin(a)) for i, a in enumerate(np.linspace(0, 9, 24))], .10, 'iron'); chain(s, [(.2, .8, .3), (1.6, .25, .7), (3.0, .12, 1.2)], .12, 'iron'); [turned(s, ((.26, 0), (.20, .12), (.17, .5), (.30, .62), (.26, .74)), 'iron', x, .5, n=9) for x in (2.2, 3.0)]
    for b, n in ((90, 3), (270, 3)):                    # the cargo
        with bay(s, b, 15.0):
            for j in range(2):
                for i in range(n - j):
                    x = -1.9 + 1.9 * i + .95 * j; y = .72 + 1.22 * j; s.tube([(x, y, -.5), (x, y, 1.25)], .60, 'plate', n=12); [s.ringtube((x, y, z), .62, .06, 'orange', n=12, k=4) for z in (-.2, 1.0)]; s.ringtube((x, y, .4), .605, .11, 'charm', n=12, k=4); disc(s, x, y, 1.25, .44, 'girder', .08, 12); disc(s, x, y, 1.33, .24, 'charm', .05, 9); [s.blob((x + .5 * math.cos(a), y + .5 * math.sin(a), 1.27), .05, 'steel', n=5, k=3) for a in np.arange(6) * TAU / 6]
            [s.box((x, .08, .4), (.22, .16, 2.0), 'wood') for x in (-2.6, -.95, .95, 2.6)]; [s.tube([(q * 3.0, .1, .1), (q * 1.6, 2.4, .1), (0, 2.62, .1)], .035, 'sack', n=4) for q in (-1, 1)]
    with bay(s, 135, 15.0):                    # a searchlight and the flag locker
        turned(s, ((.7, 0), (.7, .2), (.3, .4), (.26, 1.1)), 'plate', -1.3, .7, n=10); [s.box((-1.3 + q * .62, 1.5, .7), (.10, .9, .24), 'brass') for q in (-1, 1)]; s.tube([(-1.3, 1.65, .3), (-1.3, 1.8, 1.15)], [.44, .56], 'navy', n=12); s.ringtube((-1.3, 1.80, 1.16), .57, .06, 'brass', n=12, k=4, rot=(-10, 0, 0)); disc(s, -1.3, 1.80, 1.14, .50, 'glow', .05, 12)
        s.box((1.4, .95, .35), (2.6, 1.9, .7), 'wood'); [s.box((.45 + .63 * (i % 4), 1.55 - .55 * (i // 4), .71), (.56, .48, .03), 'void') for i in range(12)]; [s.blob((.45 + .63 * (i % 4), 1.48 - .55 * (i // 4), .74), (.20, .15, .06), ('red', 'cream', 'blue', 'orange', 'green')[(i * 3) % 5], n=7, k=4) for i in range(12)]
    with bay(s, 232, 15.2): coil(s, -.8, .8, .6, 6); coil(s, .7, .6, .5, 4); s.ringtube((0, 1.9, .35), .46, .12, 'red', n=12, k=5); turned(s, ((.24, 0), (.18, .12), (.16, .5), (.28, .62), (.24, .72)), 'iron', 1.8, .7, n=9)
    for a0, a1 in ((22.5, 67.5), (292.5, 337.5)):                    # signal flags, pier to pier
        P = [np.array(polar(14.4, a0 + (a1 - a0) * f, 7.6 - 1.0 * math.sin(math.pi * f))) for f in np.linspace(0, 1, 15)]; s.tube(P, .025, 'sack', n=3)
        for i in range(1, 14): p = P[i]; d = P[i] - P[i - 1]; d = d / np.linalg.norm(d); m = ('red', 'cream', 'blue', 'orange', 'navy', 'white')[(i * 5) % 6]; s.sheet(lambda u, v: tuple(p + d * (u - .5) * .62 - V(0, .06 + .62 * v, 0) + np.cross(d, V(0, 1, 0)) * .05 * math.sin(4 * u + 3 * v + i)), 2, 2, .015, m)


@room
def SetAgentNightglass(s):
    """Agent Nightglass's office, where the Silent Office keeps everybody: the wall behind her desk is all of you, in photographs and red thread; round peepholes into every corner of the Glimmer Mile; drawers and drawers; three great listening-horns with their ears to the city's pipes; the coats and faces she goes out in; clocks set to other people's hours."""
    with bay(s, 0, 16.0, 1.2):                    # the wall
        s.box((0, 3.6, .30), (9.0, 5.0, .10), 'dark'); s.box((0, 3.6, .37), (8.6, 4.6, .04), 'mud'); [s.box((0, 3.6 + q * 2.45, .40), (9.2, .20, .2), 'wood') for q in (-1, 1)]; [s.box((q * 4.5, 3.6, .40), (.20, 5.1, .2), 'wood') for q in (-1, 1)]; g = np.random.default_rng(17); N = []
        for i in range(26): x, y = -3.7 + 1.24 * (i % 7) + g.uniform(-.25, .25), 5.2 - 1.05 * (i // 7) + g.uniform(-.22, .22); N.append((x, y)); a = g.uniform(-9, 9); w = g.uniform(.6, .85)
        for i, (x, y) in enumerate(N):
            with s.at((x, y, .42 + .006 * (i % 4)), (0, 0, g.uniform(-9, 9))): s.box((0, 0, 0), (.78, .62, .015), 'page' if i % 3 else 'cream'); i % 3 and (s.box((0, .03, .012), (.66, .44, .008), ('grey', 'blue', 'navy')[i % 3]), s.blob((0, -.02, .015), (.13, .17, .012), ('hide', 'sand', 'fur', 'rust')[i % 4], n=7, k=3), s.blob((0, -.17, .015), (.22, .07, .012), ('green', 'red', 'plum', 'blue')[i % 4], n=7, k=3)); i % 3 == 0 and [s.box((0, .16 - .11 * k, .012), (.58 - .1 * (k % 2), .035, .006), 'ink') for k in range(4)]
            s.blob((x, y + .26, .47), .045, 'red', n=5, k=3)
        for i, j in ((0, 9), (9, 11), (11, 4), (4, 18), (18, 25), (25, 11), (2, 11), (7, 16), (16, 11), (6, 11), (13, 20), (20, 11), (22, 16), (1, 9)): s.tube([(N[i][0], N[i][1] + .26, .49), (N[j][0], N[j][1] + .26, .49)], .014, 'red', n=3)
        [turned(s, ((.10, 6.5), (.24, 6.3), (.26, 6.25)), 'verd', x, .85, n=8) for x in (-3, 0, 3)]; [s.tube([(x, 6.5, .85), (x, 6.6, .3)], .03, 'brass', n=4) for x in (-3, 0, 3)]; [s.blob((x, 6.24, .85), (.10, .08, .10), 'glow', n=6, k=3) for x in (-3, 0, 3)]
    with bay(s, 0, 13.7, 1.1):                    # her desk
        s.box((0, .84, 0), (3.4, .12, 1.4), 'dark', bevel=.03); [s.box((q * 1.2, .40, 0), (.86, .80, 1.2), 'wood') for q in (-1, 1)]; [s.box((q * 1.2, .2 + .27 * i, .62), (.72, .22, .04), 'dark') for q in (-1, 1) for i in range(3)]; [s.blob((q * 1.2, .2 + .27 * i, .66), .035, 'brass', n=5, k=3) for q in (-1, 1) for i in range(3)]; s.box((0, .912, .05), (1.5, .02, .8), 'green'); s.box((-.1, .93, .05), (.44, .02, .60), 'page', rot=(0, 8, 0)); s.box((.42, .93, .10), (.44, .02, .60), 'page', rot=(0, -14, 0)); s.tube([(.62, .95, -.1), (.80, 1.25, -.2)], .02, 'white', n=4)
        turned(s, ((.16, .90), (.16, .95), (.03, 1.0), (.03, 1.35)), 'brass', -1.2, .1, n=8); s.rings([[(-1.2 + x, y, .1 + z) for x, z in ((-.34, -.1), (.34, -.1), (.30 * w + .04, .16), (-.30 * w - .04, .16))] for y, w in ((1.34, 1), (1.52, .6))], 'verd', crease=20); s.box((-1.2, 1.32, .12), (.5, .04, .16), 'glow'); [book(s, (1.25, .96 + .10 * i, -.1), .40, .52, .09, ('red', 'navy', 'plum')[i], rot=(90, 12 * i, 0)) for i in range(3)]; turned(s, ((.10, 1.26), (.13, 1.40), (.12, 1.44)), 'white', 1.25, -.1, n=8)
        s.box((0, .55, -1.15), (.95, .14, .8), 'plum', bevel=.05); s.box((0, 1.45, -1.5), (1.05, 1.8, .18), 'plum', bevel=.06); [s.spike((q * .46, 2.3, -1.5), (q * .62, 2.95, -1.5), .12, 'dark', n=5, steps=1) for q in (-1, 1)]; [s.box((q * .52, .82, -1.1), (.10, .10, .8), 'dark') for q in (-1, 1)]
    with bay(s, 45, 15.9):                    # the peepholes
        plates(s, -3.2, 3.2, .9, 4.5, .1, 'plate'); g = np.random.default_rng(31)
        for i in range(12): x, y = -2.4 + 1.6 * (i % 4), 3.85 - 1.12 * (i // 4); s.ringtube((x, y, .26), .46, .07, 'brass', n=12, k=4); disc(s, x, y, .20, .44, ('charm', 'glow', 'charm', 'void', 'charm')[(i * 2) % 5], .03, 12); [s.box((x + g.uniform(-.2, .2), y - .20 + .05 * k, .245), (g.uniform(.14, .4), g.uniform(.12, .3), .012), 'void') for k in range(2)]; s.blob((x + g.uniform(-.12, .12), y - .12, .25), (.07, .14, .02), 'ink', n=6, k=3)
        s.box((0, .45, .8), (4.4, .9, .5), 'dark'); [s.blob((-1.9 + .32 * i, .93, .85), (.07, .05, .07), ('red', 'glow', 'orange', 'charm')[i % 4], n=6, k=3) for i in range(13)]; stool(s, -.9, 1.6, .7, 'dark'); stool(s, 1.0, 1.65, .7, 'dark')
    with bay(s, 315, 15.8):                    # everybody, by name
        s.box((0, 2.1, .4), (6.0, 4.2, .7), 'wood')
        for j in range(9):
            for i in range(10): x, y = -2.65 + .59 * i, .32 + .45 * j; o = .28 if (i, j) in ((3, 5), (7, 2)) else 0; s.box((x, y, .77 + o / 2), (.52, .38, .05 + o), 'dark'); s.box((x, y + .06, .81 + o), (.24, .10, .02), 'page'); s.blob((x, y - .08, .82 + o), .030, 'brass', n=5, k=3)
        a, b = V(1.9, 0, 1.75), V(1.9, 4.5, .85); [s.tube([a + (q * .28, 0, 0), b + (q * .28, 0, 0)], .05, 'plank', n=5) for q in (-1, 1)]; [s.tube([a + (b - a) * f - (.28, 0, 0), a + (b - a) * f + (.28, 0, 0)], .035, 'plank', n=4) for f in np.arange(.08, .97, .1)]; s.tube([(-3.0, 4.35, .85), (3.0, 4.35, .85)], .045, 'brass', n=5)
    with bay(s, 90, 15.3):                    # the ears
        for i, (x, y, k) in enumerate(((-1.8, 1.9, 1.0), (.2, 2.9, 1.3), (2.1, 1.7, .9))): P = bend([(x, y + 1.6 * k, -.2), (x, y + 1.0 * k, .1), (x, y + .2 * k, .3), (x, y, .9 * k), (x + .05, y + .1, 1.6 * k)], 9); s.tube(P, [.07 * k, .08 * k, .09 * k, .11 * k, .14 * k, .19 * k, .27 * k, .38 * k, .55 * k, .80 * k], ('brass', 'copper', 'brass')[i], n=12); T = P[-1]; s.ringtube(tuple(T), .80 * k, .05 * k, 'gold', n=14, k=4, rot=(-6, 0, 0)); disc(s, T[0], T[1], T[2] - .02, .66 * k, 'cu', .05, 12); disc(s, T[0], T[1], T[2] + .03, .46 * k, 'dark', .03, 12); disc(s, T[0], T[1], T[2] + .06, .26 * k, 'void', .02, 10); s.tube([(x, y + .3 * k, .2), (x, 0, .4)], .06, 'iron', n=5)
        s.box((0, .5, 1.3), (1.4, .10, .7), 'dark'); [s.tube([(q * .6, .5, 1.3), (q * .6, 0, 1.3)], .05, 'dark', n=5) for q in (-1, 1)]; s.ringtube((0, .72, 1.3), .20, .035, 'dark', n=10, k=4); [s.blob((q * .20, .62, 1.3), (.06, .11, .11), 'hide', n=7, k=4) for q in (-1, 1)]; s.box((.45, .57, 1.3), (.36, .03, .5), 'page')
    with bay(s, 270, 15.4):                    # who she is tonight
        s.tube([(-2.6, 2.5, .7), (2.6, 2.5, .7)], .05, 'brass', n=6); [s.tube([(q * 2.6, 0, .7), (q * 2.6, 2.5, .7)], .06, 'brass', n=6) for q in (-1, 1)]
        for i, m in enumerate(('red', 'blue', 'hide', 'green', 'grey', 'cream')): x = -2.05 + .82 * i; s.rings([[(x + w * c, y, .7 + .17 * d) for c, d in ((-1, -.8), (0, -1), (1, -.8), (1, .8), (0, 1), (-1, .8))] for y, w in ((2.32, .10), (2.22, .30), (1.6, .27), (.75, .36))], m, crease=30); s.tube(bend([(x - .12, 2.3, .7), (x, 2.42, .7), (x + .02, 2.56, .7)], 3), .02, 'steel', n=3); [s.blob((x, 1.95 - .28 * k, .88), .03, 'gold', n=5, k=3) for k in range(4)]
        shelf(s, 5.6, (2.95,), .5, 'wood', side=False, top=2.97, z=.4)
        for i, (hat, skin) in enumerate((('red', 'sand'), ('dark', 'fur'), ('blue', 'cream'), ('green', 'rust'), ('plum', 'grey'))): x = -2.1 + 1.05 * i; turned(s, ((.14, 3.0), (.10, 3.1), (.18, 3.28), (.21, 3.45), (.15, 3.62)), skin, x, .65, n=8); s.spike((x, 3.36, .82), (x, 3.32, 1.02), .08, skin, n=5, steps=1); turned(s, ((.34, 3.56), (.35, 3.60), (.19, 3.62), (.17, 3.62 + .16 + .1 * (i % 3)), (.10, 3.66 + .18 + .1 * (i % 3))), hat, x, .65, n=9); [s.blob((x + q * .07, 3.42, .83), (.025, .03, .02), 'ink', n=4, k=3) for q in (-1, 1)]
    with bay(s, 135, 15.8):                    # other people's hours
        for i in range(6): x, y = -2.0 + 2.0 * (i % 3), 4.1 - 1.55 * (i // 3); disc(s, x, y, .14, .62, ('wood', 'brass', 'verd')[i % 3], .12, 12); disc(s, x, y, .26, .52, 'page', .02, 12); a = 40 + 67 * i; [s.box((x + .5 * L * math.sin(math.radians(q)), y + .5 * L * math.cos(math.radians(q)), .30), (.05, L, .02), 'ink', rot=(0, 0, -q)) for q, L in ((a, .26), (a * 5, .40))]; [s.box((x + .44 * math.sin(t), y + .44 * math.cos(t), .29), (.03, .07, .01), 'ink', rot=(0, 0, -math.degrees(t))) for t in np.arange(12) * TAU / 12]; s.box((x, y - .82, .2), (.7, .16, .03), 'brass')
        table(s, 0, .7, 3.4, .8, .8, 'dark', 'wood'); [s.box((-1.2 + .6 * i, .92 + .05 * (i % 2), .7), (.42, .14 + .1 * (i % 2), .55), 'page', rot=(0, 9 * (i % 3) - 9, 0)) for i in range(5)]
    with bay(s, 232, 15.6): [s.tube([(-1.0 + .5 * i, 0, .3), (-1.0 + .5 * i, 5.4, .3)], .15, ('glass', 'brass')[i % 2], n=8) for i in range(5)]; [s.blob((-1.0 + .5 * i, 1.2 + 1.3 * ((i * 3) % 4) * .7, .44), (.10, .20, .06), 'red', n=6, k=4) for i in (0, 2, 4)]; s.box((0, .9, .55), (2.9, .16, .6), 'dark')
