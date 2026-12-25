"""Calloway's Drill Fortress (family Fort): World 2's second dungeon, a military railhead bolted onto the rock: armour plate, brass, red cloth, floodlights and steam.

Its walls come in lengths of 8 m (a cell of the map), stood on the line z = 0 and built out to +z, 10 m high, a comb of blades on top of each. The war train stands where the longest
wall would be; over the end wall stands the drill, which everybody calls the Heron. WizardsVRCSceneBuilder.DungeonArt.Fortress.cs lays it all out. Metres, y up, +z forward."""
import math

import numpy as np

from props import prop
from props_bigdig import lining
from props_town import beam, quad
from psxkit.paint import C
from psxkit.sculpt import bend, lerp, vec

F = 'Fort'
TAU = math.tau
WALL = [((-20, -20, -9), (20, 60, -.02))]


def mats(s, step=99):
    s.paint('tplate', 'tile', C(1, 1, 1), slot='@Plate'); s.paint('trock', 'tile', C(1, 1, 1), slot='@Rock')
    s.paint('steel', 'metal', C(.44, .45, .50)); s.paint('dark', 'metal', C(.22, .22, .26)); s.paint('gun', 'metal', C(.30, .32, .36)); s.paint('brass', 'metal', C(.84, .62, .28)); s.paint('rust', 'metal', C(.50, .30, .20)); s.paint('cu', 'metal', C(.72, .42, .28)); s.paint('rail', 'metal', C(.56, .55, .56))
    s.paint('hazard', 'plain', C(.95, .70, .14), brush=.4); s.paint('red', 'metal', C(.62, .16, .14)); s.paint('cream', 'plain', C(.86, .80, .66), brush=.4); s.paint('wood', 'wood', C(.46, .33, .22)); s.paint('plank', 'wood', C(.56, .43, .29)); s.paint('sack', 'cloth', C(.62, .54, .40), folds=2); s.paint('void', 'plain', C(.04, .035, .05)); s.paint('grit', 'stone', C(.40, .35, .33), crack=2.4)
    s.paint('cloth', 'cloth', C(.95, .95, .95), folds=3, slot='Cloth'); s.paint('glow', 'glow', C(1, 1, 1), slot='Glow', cool=C(.90, .62, .42)); s.paint('lamp', 'glow', C(1, 1, 1), slot='Lamp', cool=C(.80, .40, .40)); s.paint('flood', 'glow', C(1, 1, 1), slot='Flood', cool=C(.70, .76, .90)); s.paint('heart', 'glow', C(1, 1, 1), slot='Heart', cool=C(.50, .78, .74)); s.step = step


# ------------------------------------------------------------------ iron
def stud(s, p, r=.07, m='brass', d=(0, 0, 1)):
    p, d = np.array(p, float), np.array(d, float); t = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); t /= np.linalg.norm(t); b = np.cross(d, t); V = [p + t * r, p + b * r, p - t * r, p - b * r, p + d * r * .7]; s.mesh(np.array(V), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], m, orient=False)


def slab(s, x0, y0, x1, y1, z=0.0, d=.22, m='tplate', cut=.35, riv='steel', turn=0.0):
    """A plate of armour bolted flat on a wall: its corners cut, its edges bevelled, a rivet at each."""
    c = ((x0 + x1) / 2, (y0 + y1) / 2); ca, sa = math.cos(math.radians(turn)), math.sin(math.radians(turn)); R = lambda x, y: (c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca)
    P = lambda e: [(x0 + cut + e * .4, y0 + e), (x1 - cut - e * .4, y0 + e), (x1 - e, y0 + cut + e * .4), (x1 - e, y1 - cut - e * .4), (x1 - cut - e * .4, y1 - e), (x0 + cut + e * .4, y1 - e), (x0 + e, y1 - cut - e * .4), (x0 + e, y0 + cut + e * .4)]
    s.rings([[(*R(x, y), z + h) for x, y in P(e)] for h, e in ((-.02, 0), (d, 0), (d + .07, .09))], m, cap0=False, crease=20)
    if riv:
        [stud(s, (*R(x, y), z + d + .07), .075, riv) for x, y in ((x0 + cut + .14, y0 + .28), (x1 - cut - .14, y0 + .28), (x1 - cut - .14, y1 - .28), (x0 + cut + .14, y1 - .28))]


def bars(s, x0, x1, y, h=.62, z=.42, w=.34):
    """The yellow band along the foot of everything here, black bars leaning across it."""
    quad(s, (x0, y, z), (x1, y, z), (x1, y + h, z), (x0, y + h, z), 'hazard'); quad(s, (x0, y + h, z), (x1, y + h, z), (x1, y + h, z - .2), (x0, y + h, z - .2), 'hazard'); n = int((x1 - x0) / .8)
    for k in range(n):
        x = lerp(x0, x1, (k + .5) / n); a, b = max(x0, x - w / 2 - .18), min(x1, x + w / 2 + .18); quad(s, (a, y + .01, z + .015), (min(x1, a + w), y + .01, z + .015), (b, y + h - .01, z + .015), (max(x0, b - w), y + h - .01, z + .015), 'void')


def cog(s, c, r, t=.12, n=10, m='brass', hole=.36, rot=(0, 0, 0)):
    """The Dominion's cog, flat to +z."""
    with s.at(c, rot):
        k = n * 4; P = lambda f, z: [(f * (r if i % 4 in (1, 2) else r * .80) * math.sin(TAU * (i - .5) / k), f * (r if i % 4 in (1, 2) else r * .80) * math.cos(TAU * (i - .5) / k), z) for i in range(k)]
        s.rings([P(1, 0), P(1, t)], m, cap0=False, crease=20); s.rings([[(r * hole * math.sin(TAU * i / 8), r * hole * math.cos(TAU * i / 8), z) for i in range(8)] for z in (t, t + .02)], 'void', cap0=False, crease=20)


def wheelv(s, c, r=.34, m='red', rot=(0, 0, 0), n=10):
    """A valve wheel, facing +z."""
    with s.at(c, rot):
        s.ringtube((0, 0, 0), r, r * .13, m, n=n, k=4); [s.tube([(0, 0, 0), (r * math.cos(a), r * math.sin(a), 0)], r * .09, m, n=3) for a in np.arange(4) * TAU / 4 + .4]; s.tube([(0, 0, -.3), (0, 0, .06)], r * .16, 'brass', n=5)


def gauge(s, c, r=.28, a=40):
    x, y, z = c; s.rings([[(x + q * math.cos(TAU * k / 10), y + q * math.sin(TAU * k / 10), zz) for k in range(10)] for q, zz in ((r, z), (r, z + .14), (r * .84, z + .16))], 'brass', cap0=False, cap1='cream', crease=30); s.box((x + r * .3 * math.sin(math.radians(a)), y + r * .3 * math.cos(math.radians(a)), z + .175), (r * .12, r * .8, .02), 'red', rot=(0, 0, -a))


def bulkhead(s, p, r=.18, m='lamp'):
    """A lamp in a cage on a wall, facing +z."""
    x, y, z = p; s.box((x, y, z + .05), (r * 2.6, r * 3.0, .10), 'dark'); s.rings([[(x + q * r * math.cos(TAU * k / 7), y + q * r * 1.25 * math.sin(TAU * k / 7), z + h) for k in range(7)] for q, h in ((1, .08), (1, .22), (.5, .34))], m, cap0=False, crease=50); [s.tube([(x + dx * r * 1.15, y - r * 1.4, z + .10), (x + dx * r * 1.15, y, z + .40), (x + dx * r * 1.15, y + r * 1.4, z + .10)], .018, 'steel', n=3) for dx in (-.5, .5)]


def horn(s, p, r=.42, L=.9, rot=(0, 0, 0), m='brass'):
    """A loudspeaker, its mouth to +z."""
    with s.at(p, rot):
        s.rings([[(q * math.cos(TAU * k / 9), q * math.sin(TAU * k / 9), z) for k in range(9)] for q, z in ((r * .22, -L * .3), (r * .22, 0), (r * .40, L * .4), (r, L * .7), (r * 1.05, L * .72))], m, cap1=False, crease=30); lining(s, [[(q * math.cos(TAU * k / 9), q * math.sin(TAU * k / 9), z) for k in range(9)] for q, z in ((r * 1.03, L * .72), (r * .36, L * .36))], 'void', lambda c: (0, 0, L * 2), closed=True)


def flood(s, p, rot=(0, 0, 0), r=.42):
    """A floodlight, facing +z."""
    with s.at(p, rot):
        s.rings([[(q * math.cos(TAU * k / 9), q * math.sin(TAU * k / 9), z) for k in range(9)] for q, z in ((r * .4, -.42), (r * .85, -.28), (r, .10), (r * 1.08, .12), (r * 1.08, .20), (r * .92, .20))], 'gun', cap1='flood', crease=30); [s.tube([(q * r * 1.15, 0, -.05), (q * r * 1.15, -r * 1.3, -.05), (0, -r * 1.35, -.05)], .05, 'dark', n=4) for q in (-1, 1)]


def drum(s, p, r=.38, h=1.05, m='red', rot=(0, 0, 0)):
    with s.at(p, rot):
        s.rings([s.ring((0, y, 0), q, q, 9) for q, y in ((r, 0), (r, h * .30), (r * 1.06, h * .33), (r, h * .36), (r, h * .64), (r * 1.06, h * .67), (r, h * .70), (r, h), (r * .88, h), (r * .88, h - .04))], m, crease=30)


def crate(s, p, w=1.2, h=None, d=None, a=0, m='plank'):
    """A crate knocked together in a hurry: boards of uneven length round a dark box, posts at its corners that stand a little proud, a rope for a handle, one lid board sprung."""
    h, d = h or w * .85, d or w; x, y, z = p; g = np.random.default_rng(int(abs(x * 71 + y * 37 + z * 53 + w * 91) * 10) % 9973)
    with s.at((x, y, z), (0, a, 0)):
        s.box((0, h * .5, 0), (w * .93, h * .94, d * .93), 'dark'); n = 3; b = h * .92 / n
        for k in range(n):
            yy = h * .04 + b * (k + .5); u, v = g.uniform(.96, 1.06, 2)
            s.box((g.uniform(-.02, .02), yy, d * .47), (w * u, b * .88, .06), m, rot=(0, 0, g.uniform(-1.6, 1.6))); [s.box((q * w * .47, yy, 0), (.06, b * .88, d * v), m, rot=(g.uniform(-1.6, 1.6), 0, 0)) for q in (-1, 1)]
        [s.box((q * w * .46, h * .5, d * .46 + .02), (.13, h * g.uniform(1.0, 1.07), .12), 'wood', taper=(.86, .9), rot=(0, 0, g.uniform(-2, 2))) for q in (-1, 1)]; [s.box((w * (k / 3 - .333), h * .98 + (.03 if k == 1 else 0), 0), (w * .31, .06, d * g.uniform(.98, 1.06)), m, rot=(0, g.uniform(-2, 2), 3 if k == 1 else 0)) for k in range(3)]
        s.tube([(q * w * .15, h * .60 - .10 * (1 - abs(q)) * w, d * .50 + .03 + .05 * (1 - abs(q))) for q in (-1, -.5, 0, .5, 1)], .026, 'sack', n=4)


# ------------------------------------------------------------------ the bastions, a length at a time
def back(s, holes=()):
    """Behind the plates: the wall itself, ribbed; holes: (x0, x1, y1), open from the floor."""
    X = sorted({-4.0, 4.0} | {v for h in holes for v in h[:2]}); Y = sorted({0.0, 10.0} | {h[2] for h in holes})
    for a, b in zip(X[:-1], X[1:]):
        for c, d in zip(Y[:-1], Y[1:]):
            if not any(h[0] - .01 <= a and b <= h[1] + .01 and d <= h[2] + .01 for h in holes):
                quad(s, (a, c, .16), (b, c, .16), (b, d, .16), (a, d, .16), 'tplate')
    for q in (-1, 1):                           # half a rib at each end, all the way up, leaning in
        prof = ((0, .62, 1.05), (.9, .55, .95), (6.2, .40, .62), (8.6, .40, .80), (10, .46, 1.15))
        for (y0, w0, d0), (y1, w1, d1) in zip(prof[:-1], prof[1:]):
            a, b = [((q * 4, y, d), (q * (4 - w), y, d), (q * (4 - w), y, .14)) for y, w, d in ((y0, w0, d0), (y1, w1, d1))]; [quad(s, *((a[k], a[k + 1], b[k + 1], b[k]) if q < 0 else (a[k + 1], a[k], b[k], b[k + 1])), 'dark') for k in range(2)]
        [stud(s, (q * 3.72, y, float(np.interp(y, [p[0] for p in prof], [p[2] for p in prof]))), .09) for y in (1.6, 3.4, 5.2, 7.2, 9.2)]


@prop(F, 48, n=10, behind=WALL)
def Plate(s, i):
    """8 m of the fortress's wall, 10 high: 0 plates over plates and a row of louvres; 1 a gun looking out from under its lid; 2 a blast door with a wheel on it, a red lamp over it; 3 pipes, a pressure tank and its gauges; 4 the Dominion's colours, hung between two lamps; 5 loudspeakers, a floodlight and a clock that is never late;
    6 the brig: bars, and a light behind them; 7 the doors of a boiler, heat coming through; 8 orders, posters and wanted bills, a bench under them; 9 a lift for shells, its cage half way up. @Plate; Glow, Lamp, Flood, Cloth."""
    mats(s); r = np.random.default_rng(40 + i)
    if i == 0:
        back(s); bars(s, -3.4, 3.4, .0); [slab(s, *p, .16 + .10 * (k % 2)) for k, p in enumerate(((-3.3, .8, -.2, 3.6), (.0, .7, 3.3, 3.3), (-3.3, 3.8, .6, 6.4), (.8, 3.5, 3.3, 6.6), (-3.3, 6.7, 3.3, 8.3)))]
        for k in range(5):
            s.box((-1.5, 4.35 + .36 * k, .58), (2.6, .07, .30), 'dark', rot=(38, 0, 0))
        [bulkhead(s, (2.05, 5.4, .5), .16, 'glow')]
    elif i == 1:
        back(s); bars(s, -3.4, 3.4, .0); slab(s, -3.3, .8, -1.7, 6.6); slab(s, 1.7, .8, 3.3, 6.6); slab(s, -3.3, 6.8, 3.3, 8.4, .2); s.rings([[(x, y, z) for x, y in ((-1.5, 2.2), (1.5, 2.2), (1.5, 4.9), (-1.5, 4.9))] for z in (.16, .75)], 'dark', cap0=False, crease=20); quad(s, (-1.15, 2.5, .77), (1.15, 2.5, .77), (1.15, 4.6, .77), (-1.15, 4.6, .77), 'void')
        s.box((0, 5.35, 1.15), (3.2, .16, 1.5), 'steel', rot=(-34, 0, 0)); [s.tube([(q * 1.3, 4.6, .7), (q * 1.3, 5.2, 1.5)], .06, 'brass', n=4) for q in (-1, 1)]
        with s.at((0, 3.5, .5), (-7, 0, 0)):
            s.rings([[(q * math.cos(TAU * k / 9), q * math.sin(TAU * k / 9), z) for k in range(9)] for q, z in ((.62, -.2), (.62, .45), (.40, .6), (.34, 1.35), (.46, 1.38), (.46, 1.68), (.26, 1.68), (.24, 1.4))], 'gun', cap1='void', crease=30); [s.rings([[(q * math.cos(TAU * k / 9), q * math.sin(TAU * k / 9), z) for k in range(9)] for z in (.72, .86)], 'brass', cap0=False, crease=30) for q in (.42,)]
        for k in range(4):
            s.rings([s.ring((-2.9 + .32 * k, y, .95), w, w, 6) for w, y in ((.13, .62), (.13, 1.25), (.10, 1.4), (.02, 1.75))], 'brass', crease=40)
        s.box((-2.4, .50, .9), (1.6, .22, .5), 'dark')
    elif i == 2:
        back(s, [(-1.9, 1.9, 5.0)]); bars(s, -3.4, -2.3, .0); bars(s, 2.3, 3.4, .0); quad(s, (-1.9, 0, -.25), (1.9, 0, -.25), (1.9, 5, -.25), (-1.9, 5, -.25), 'void'); O = [(-1.9, 0), (-1.9, 4.2), (-1.2, 5.0), (1.2, 5.0), (1.9, 4.2), (1.9, 0)]; o2 = [(-2.4, 0), (-2.4, 4.45), (-1.45, 5.5), (1.45, 5.5), (2.4, 4.45), (2.4, 0)]
        for (a, b), (c, d) in zip(zip(O[:-1], O[1:]), zip(o2[:-1], o2[1:])):
            quad(s, (*a, .62), (*b, .62), (*d, .55), (*c, .55), 'hazard' if a[0] == b[0] else 'dark'); quad(s, (*a, -.2), (*b, -.2), (*b, .62), (*a, .62), 'dark'); quad(s, (*c, .55), (*d, .55), (*d, .14), (*c, .14), 'dark')
        for q in (-1, 1):                       # the two leaves, not quite shut
            s.rings([[(q * x, y, z) for x, y in ((.10, .05), (1.88, .05), (1.88, 4.2), (1.2, 4.95), (.10, 4.95), (.10, 3.2), (.34, 2.9), (.34, 2.1), (.10, 1.8))][::q] for z in (-.12, .24)], 'steel', cap0=False, crease=20); [s.box((q * 1.0, y, .30), (1.5, .24, .12), 'dark') for y in (.9, 4.0)]; [stud(s, (q * x, y, .36), .08) for x in (.45, 1.55) for y in (.9, 4.0)]
        quad(s, (-.30, 1.9, -.05), (.30, 1.9, -.05), (.30, 3.1, -.05), (-.30, 3.1, -.05), 'glow'); wheelv(s, (.95, 2.5, .48), .52); s.box((0, 6.15, .45), (1.6, .8, .5), 'dark'); bulkhead(s, (-.38, 6.15, .68), .20); bulkhead(s, (.38, 6.15, .68), .20, 'glow'); slab(s, -3.3, 6.9, 3.3, 8.4); [slab(s, q * 2.95 - .4, .9, q * 2.95 + .4, 6.0, .16, .16, cut=.2) for q in (-1, 1)]
    elif i == 3:
        back(s); bars(s, -3.4, 3.4, .0); slab(s, -3.3, 6.6, 3.3, 8.4)
        for x, w, m in ((-3.0, .20, 'cu'), (-2.45, .26, 'steel'), (-1.8, .18, 'red')):
            s.tube(bend([(x, 0, .62), (x, 6.2, .62), (x + .5, 7.6, .55), (x + .5, 10, .5)], 3), w, m, n=7); [s.belt((x, y, .62), w * 1.06, w * 1.06, .16, .05, 'dark', n=7) for y in (.9, 3.2, 5.6)]
        with s.at((1.35, 2.7, .95), (0, 0, 90)):
            s.rings([s.ring((0, y, 0), w, w, 10) for w, y in ((.25, -1.75), (.72, -1.5), (.86, -1.1), (.86, 1.1), (.72, 1.5), (.25, 1.75))], 'steel', crease=30); [s.belt((0, y, 0), .87, .87, .14, .05, 'brass', n=10) for y in (-.9, 0, .9)]
        [s.box((1.35 + q * 1.0, .95, .9), (.24, 1.9, .9), 'dark') for q in (-1, 1)]; s.tube([(-1.8, 4.6, .66), (.4, 4.6, .8), (.4, 3.5, .95)], .14, 'red', n=6); wheelv(s, (-.6, 4.6, .98), .36); [gauge(s, (x, y, .5), w, a) for x, y, w, a in ((1.3, 5.2, .42, 60), (2.35, 5.0, .30, -30), (2.3, 5.8, .26, 100))]; s.tube([(1.3, 4.8, .55), (1.3, 3.5, .9)], .05, 'brass', n=4); s.tube([(2.9, 3.0, 1.0), (3.1, 3.4, 1.0), (3.1, 6.4, .6)], .11, 'brass', n=5)
    elif i == 4:
        back(s); bars(s, -3.4, 3.4, .0); [slab(s, q * 2.55 - .75, .8, q * 2.55 + .75, 8.4) for q in (-1, 1)]; quad(s, (-1.8, .7, .2), (1.8, .7, .2), (1.8, 8.5, .2), (-1.8, 8.5, .2), 'dark')
        W = lambda y, x: .42 + .10 * math.sin(y * 1.5 + x) + .03 * y; Y = np.linspace(1.5, 7.9, 6)
        for a, b in zip(Y[:-1], Y[1:]):
            for x0, x1 in ((-1.35, 0), (0, 1.35)):
                e = lambda x, y: y + (.55 if a == Y[0] and y == a and abs(x) > 1 else 0) - (.35 if y == Y[0] and x == 0 else 0); quad(s, (x0, e(x0, a), W(a, x0)), (x1, e(x1, a), W(a, x1)), (x1, b, W(b, x1)), (x0, b, W(b, x0)), 'cloth')
        s.tube([(-1.7, 7.95, .55), (1.7, 7.95, .55)], .08, 'brass', n=5); [s.blob((q * 1.75, 7.95, .55), .14, 'brass', n=6, k=4) for q in (-1, 1)]; cog(s, (0, 5.0, .62), .92, .08, 8); s.box((0, 5.0, .74), (.30, .30, .08), 'red', rot=(0, 0, 45)); [s.box((0, 3.2 - .32 * k, .60), (1.5 - .3 * k, .13, .04), 'brass') for k in range(3)]
        [bulkhead(s, (q * 2.55, 5.6, .46), .22, 'glow') for q in (-1, 1)]
    elif i == 5:
        back(s); bars(s, -3.4, 3.4, .0); slab(s, -3.3, .8, 3.3, 3.3); slab(s, -3.3, 3.6, -1.3, 8.4, .16, .2); slab(s, 1.3, 3.6, 3.3, 8.4, .16, .2); s.tube([(-2.3, 3.6, .8), (-2.3, 7.0, .8)], .09, 'dark', n=5); [horn(s, (-2.3 + dx, y, .85), w, w * 1.9, (0, a, 0)) for dx, y, w, a in ((-.35, 6.9, .50, -24), (.40, 6.2, .42, 26), (-.30, 5.3, .38, -14))]
        s.rings([[(1.15 * q * math.cos(TAU * k / 12), 6.2 + 1.15 * q * math.sin(TAU * k / 12), z) for k in range(12)] for q, z in ((1, .2), (1, .62), (.88, .66))], 'brass', cap0=False, cap1='cream', crease=30); [s.box((.90 * math.sin(a), 6.2 + .90 * math.cos(a), .67), (.07, .16, .02), 'dark', rot=(0, 0, -math.degrees(a))) for a in np.arange(12) * TAU / 12]; s.box((.16, 6.42, .69), (.09, .62, .03), 'dark', rot=(0, 0, -38)); s.box((-.20, 6.46, .70), (.06, .84, .03), 'dark', rot=(0, 0, 22)); s.blob((0, 6.2, .70), .08, 'red', n=6, k=3)
        flood(s, (2.3, 6.4, 1.15), (32, -10, 0), .52); s.box((2.3, 5.7, .75), (.9, .14, .9), 'dark'); s.box((0, 4.45, .45), (2.3, .70, .14), 'dark'); [s.box((-.9 + .30 * k, 4.45, .54), (.16, .34, .02), 'hazard', rot=(0, 0, 0)) for k in range(7) if k != 3]
    elif i == 6:
        back(s, [(-2.4, 2.4, 3.9)]); bars(s, -3.4, -2.7, .0); bars(s, 2.7, 3.4, .0); lining(s, [[(-2.4, 0, .2), (-2.4, 3.9, .2), (2.4, 3.9, .2), (2.4, 0, .2)], [(-2.4, 0, -2.4), (-2.4, 3.9, -2.4), (2.4, 3.9, -2.4), (2.4, 0, -2.4)]], 'grit', lambda p: (0, 2, p[2])); quad(s, (-2.4, 0, -2.38), (2.4, 0, -2.38), (2.4, 3.9, -2.38), (-2.4, 3.9, -2.38), 'grit'); quad(s, (-2.4, .02, .2), (2.4, .02, .2), (2.4, .02, -2.4), (-2.4, .02, -2.4), 'grit')
        [s.tube([(x, 0, .34), (x, 3.9, .34)], .06, 'dark', n=5) for x in np.linspace(-2.2, 2.2, 10)]; [s.box((0, y, .34), (4.8, .16, .16), 'dark') for y in (.2, 2.6, 3.8)]; s.box((1.55, 1.5, .42), (.34, .44, .16), 'brass'); s.box((-1.2, .55, -1.7), (2.0, .14, 1.0), 'plank'); s.box((-1.2, .70, -1.75), (1.9, .18, .9), 'sack'); s.rings([s.ring((1.4, y, -1.6), w, w, 7) for w, y in ((.20, .02), (.26, .5))], 'rust', cap1='void', crease=30); s.tube([(.5, 3.9, -1.2), (.5, 3.2, -1.2)], .03, 'dark', n=3); s.blob((.5, 3.0, -1.2), (.20, .26, .20), 'glow', n=7, k=4); [s.box((-.6 + .12 * k, 2.2, -2.34), (.05, .5, .03), 'cream', rot=(0, 0, 60 if k == 4 else 0)) for k in range(5)]; slab(s, -3.3, 4.3, 3.3, 8.4); bulkhead(s, (0, 5.0, .46), .18)
    elif i == 7:
        back(s); bars(s, -3.4, 3.4, .0); s.rings([[(2.9 * q * math.cos(a), 4.0 + 3.0 * q * math.sin(a), z) for a in np.arange(12) * TAU / 12 + TAU / 24] for q, z in ((1, .16), (1, .85), (.90, .95))], 'gun', cap0=False, crease=20); [stud(s, (2.62 * math.cos(a), 4.0 + 2.72 * math.sin(a), .95), .10) for a in np.arange(12) * TAU / 12]
        for q in (-1, 1):
            s.rings([[(q * 1.05 + a * .85, 3.3 + b * .95, z) for a, b in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))] for z in (.93, 1.15)], 'dark', cap0=False, crease=20); [quad(s, (q * 1.05 - .5, 2.85 + .32 * k, 1.165), (q * 1.05 + .5, 2.85 + .32 * k, 1.165), (q * 1.05 + .5, 3.0 + .32 * k, 1.165), (q * 1.05 - .5, 3.0 + .32 * k, 1.165), 'glow') for k in range(3)]; s.box((q * .22, 3.3, 1.22), (.12, .7, .14), 'brass'); s.tube([(q * 2.0, 6.4, .7), (q * 2.2, 7.6, .8), (q * 2.2, 10, .6)], .30, 'cu', n=7)
        gauge(s, (0, 5.6, .96), .52, 118); [gauge(s, (q * 1.25, 5.25, .96), .26, 60 * q) for q in (-1, 1)]; quad(s, (-1.8, 1.35, .96), (1.8, 1.35, .96), (1.7, 1.75, .96), (-1.7, 1.75, .96), 'glow'); [s.box((-1.5 + .5 * k, 1.55, 1.0), (.10, .5, .08), 'dark') for k in range(7)]; s.rings([[((w + .1 * math.sin(k * 3)) * math.cos(TAU * k / 8), y, 1.35 + w * .55 * math.sin(TAU * k / 8)) for k in range(8)] for w, y in ((1.15, .02), (.8, .35), (.2, .6))], 'void', cap0=False, crease=12); s.tube([(1.3, .1, 1.7), (1.65, 1.5, 1.05)], .045, 'plank', n=5)
    elif i == 8:
        back(s); bars(s, -3.4, 3.4, .0); slab(s, -3.3, 5.6, 3.3, 8.4); s.box((0, 3.3, .30), (6.4, 3.6, .22), 'plank'); [s.box((0, y, .44), (6.6, .16, .10), 'dark') for y in (1.5, 5.1)]
        for x, y, w, h, a, m in ((-2.4, 3.6, 1.2, 1.9, 2, 'cloth'), (-.9, 3.4, 1.1, 1.6, -3, 'cream'), (.45, 3.8, 1.0, 1.4, 4, 'cream'), (1.9, 3.5, 1.6, 2.2, -1, 'cloth'), (.5, 2.4, .9, .9, -6, 'cream'), (-2.0, 2.1, .8, .8, 7, 'cream')):
            s.box((x, y, .43), (w, h, .02), m, rot=(0, 0, a))
        cog(s, (-2.4, 3.95, .45), .36, .03, 8); [s.box((-2.4, 3.2 - .16 * k, .45), (.8 - .2 * k, .07, .02), 'cream', rot=(0, 0, 2)) for k in range(2)]; [s.box((1.9 + .05 * k, 2.95 - .2 * k, .45), (1.2 - .3 * k, .10, .02), 'cream', rot=(0, 0, -1)) for k in range(2)]; s.blob((1.9, 3.95, .45), (.34, .42, .03), 'dark', n=8, k=3); [s.blob((1.9 + q * .28, 4.35, .45), (.14, .22, .02), 'dark', n=6, k=3) for q in (-1, 1)]; [s.box((x + .02 * k, y - .18 * k, .45), (w, .05, .02), 'dark', rot=(0, 0, a)) for x, y, w, a in ((-.9, 3.8, .7, -3), (.45, 4.1, .6, 4)) for k in range(5)]
        s.box((0, .62, 1.05), (4.6, .12, .5), 'plank'); [s.box((q * 1.9, .3, 1.05), (.14, .6, .44), 'dark') for q in (-1, 1)]; [bulkhead(s, (q * 2.6, 6.6, .46), .20, 'glow') for q in (-1, 1)]; None
    else:
        back(s); bars(s, -3.4, 3.4, .0); [slab(s, q * 2.75 - .55, .8, q * 2.75 + .55, 8.4) for q in (-1, 1)]; quad(s, (-2.0, 0, .2), (2.0, 0, .2), (2.0, 10, .2), (-2.0, 10, .2), 'dark'); [s.box((q * 1.75, 5.0, .75), (.20, 10, .20), 'steel') for q in (-1, 1)]; [s.tube([(-1.75, y, .8), (1.75, y + 1.2, .8)], .05, 'dark', n=3) for y in np.arange(0, 9, 2.4)]
        for y in (4.2, 6.6):
            s.box((0, y, 1.15), (3.3, .14, 1.7), 'hazard' if y < 5 else 'dark')
        [s.tube([(a * 1.55, 4.2, 1.15 + b * .75), (a * 1.55, 6.6, 1.15 + b * .75)], .05, 'dark', n=4) for a in (-1, 1) for b in (-1, 1)]; [s.rings([s.ring((-1.0 + .52 * k, y, 1.2), w, w, 7) for w, y in ((.21, 4.28), (.21, 5.2), (.17, 5.45), (.02, 6.0))], 'brass' if k % 2 else 'gun', crease=40) for k in range(5)]
        [s.tube([(q * .3, 6.7, 1.15), (q * .3, 10, .9)], .04, 'dark', n=3) for q in (-1, 1)]; s.box((2.75, 3.2, .60), (.42, .7, .24), 'dark'); s.blob((2.75, 3.38, .74), .08, 'lamp', n=6, k=3); s.blob((2.75, 3.05, .74), .08, 'glow', n=6, k=3); [s.rings([s.ring((x, y, z), w, w, 7) for w, y in ((.21, .02), (.21, .92), (.17, 1.15), (.02, 1.7))], 'brass', crease=40) for x, z in ((-1.2, 1.5), (-.7, 1.75), (-.65, 1.2))]


@prop(F, 48, n=4, behind=[((-20, -20, -9), (20, -.2, -.02))])
def Comb(s, i):
    """What runs along the top of a bastion (y 0 is its top; it hangs .8 below): 0 a comb of blades leaning out; 1 the same and a coil of wire; 2 a searchlight on a turntable between two short combs; 3 blades, and the horns that call the shifts. @Plate; Flood, Lamp."""
    mats(s); s.rings([[(x, y, z) for y, z in ((-.8, .10), (-.35, .55), (.25, .95), (.42, .95), (.42, .35), (0, .10))] for x in (-4, 4)], 'dark', cap0=False, cap1=False, crease=20); quad(s, (-4, -.33, .58), (4, -.33, .58), (4, -.05, .77), (-4, -.05, .77), 'hazard')
    skip = {2: (3, 4, 5, 6)}.get(i, ())
    for k in range(10):
        if k in skip:
            continue
        x = -3.6 + .8 * k; h = 1.5 if k % 2 else 1.05; s.rings([[(x + a * w, y, z + b * .05) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, z in ((.30, .24, .72), (.30 + h * .45, .30, .98), (.30 + h * .75, .20, 1.22), (.30 + h, .02, 1.50))], 'steel' if k % 2 else 'red', cap0=False, crease=20)
    s.tube([(-4, .85, .05), (4, .85, .05)], .05, 'steel', n=4); [s.tube([(x, 0, .05), (x, .9, .05)], .05, 'steel', n=4) for x in (-3.2, -1.1, 1.1, 3.2)]
    if i == 1:
        P = [(-3.9 + 7.8 * t / 40, 1.0 + .42 * math.sin(t * TAU / 5), .55 + .42 * math.cos(t * TAU / 5)) for t in range(41)]; s.tube(P, .025, 'rail', n=3)
    elif i == 2:
        s.rings([s.ring((0, y, .1), w, w, 10) for w, y in ((1.1, .0), (1.1, .22), (.35, .30), (.35, .9))], 'dark', crease=30); [s.box((q * .86, 1.6, .1), (.14, 1.5, .5), 'dark') for q in (-1, 1)]
        with s.at((0, 2.0, .1), (18, 0, 0)):
            s.rings([[(q * math.cos(TAU * k / 11), q * math.sin(TAU * k / 11), z) for k in range(11)] for q, z in ((.35, -.75), (.70, -.5), (.78, .40), (.86, .42), (.86, .58), (.74, .58))], 'gun', cap1='flood', crease=30); [s.box((x, 0, .62), (.05, 1.4, .05), 'dark') for x in (-.3, 0, .3)]
    elif i == 3:
        s.tube([(0, 0, .2), (0, 3.0, .2)], .10, 'dark', n=5); [horn(s, (dx, y, .3), .56, 1.1, (0, a, 0)) for dx, y, a in ((-.2, 2.7, -35), (.2, 2.7, 35), (0, 1.9, 0))]; s.blob((0, 3.15, .2), .16, 'lamp', n=7, k=4)


@prop(F, 48, n=2)
def Deck(s, i):
    """The top of a bastion, 8 x 8: 0 a hatch and a vent, 1 a stack with a cowl, sandbags and a stove for whoever has the watch. @Plate; Glow."""
    mats(s); quad(s, (-4, 0, 4), (4, 0, 4), (4, 0, -4), (-4, 0, -4), 'tplate')
    if i == 0:
        s.rings([s.ring((1.4, y, -.8), w, w, 9) for w, y in ((.95, 0), (.95, .32), (.80, .42))], 'steel', crease=30); wheelv(s, (1.4, .62, -.8), .36, rot=(-90, 0, 0)); s.rings([s.ring((-1.8, y, 1.0), w, w, 8) for w, y in ((.34, 0), (.34, 1.3), (.60, 1.4), (.60, 1.75), (.1, 2.0))], 'dark', crease=30)
    else:
        s.tube(bend([(1.6, 0, 1.2), (1.6, 2.4, 1.2), (1.6, 3.2, 1.7)], 3), .42, 'rust', n=8, cap1='void'); [s.blob((-1.9 + .85 * k, .22 + .36 * j, -1.0), (.50, .22, .32), 'sack', n=6, k=4) for j in range(2) for k in range(4 - j)]; s.rings([s.ring((-1.2, y, .6), w, w, 7) for w, y in ((.34, 0), (.40, .7), (.30, .8))], 'dark', crease=30); s.box((-1.2, .38, .98), (.34, .26, .05), 'glow')


@prop(F, 16)
def Blank(s):
    """The side of a bastion nobody looks at: 8 m of it, 1 m high, stretched. @Plate."""
    mats(s); quad(s, (-4, 0, .02), (4, 0, .02), (4, 1, .02), (-4, 1, .02), 'tplate')


@prop(F, 48, n=2)
def Angle(s, i):
    """Where a bastion turns a corner: 0 an iron pier with a ram's skull of plate on it and a red lamp over that, 1 a round drum with a slit all round and a dome. 3 across, 10 high (stretched). @Plate; Lamp, Glow."""
    mats(s); oc = lambda w, y, c=.42: [(a * w * (1 if abs(b) < 1 or True else 1), y, b * w) for a, b in ((-1, -c), (-c, -1), (c, -1), (1, -c), (1, c), (c, 1), (-c, 1), (-1, c))]
    if i == 0:
        s.rings([oc(w, y, .55) for w, y in ((1.75, 0), (1.70, .55), (1.35, 1.6), (1.25, 7.6), (1.6, 8.6), (1.6, 10.4))], 'tplate', cap0=False, cap1='dark', crease=20); s.rings([oc(w, y, .55) for w, y in ((1.80, .56), (1.72, .95))], 'hazard', cap0=False, cap1=False, crease=20); [s.rings([oc(w, y, .55) for w, y in ((1.40, yy), (1.40, yy + .3))], 'dark', crease=20) for yy in (2.6, 5.2, 7.3)]
        for a in (0, 90, 180, 270):
            with s.at((0, 6.3, 0), (0, a, 0)):
                s.rings([[(x * w, y * h + yy, z) for x, y in ((-1, .5), (-.6, 1), (.6, 1), (1, .5), (.55, -1), (-.55, -1))] for z, w, h, yy in ((1.2, .55, .55, 0), (1.75, .48, .50, -.05), (2.05, .30, .30, -.25))], 'steel', cap0=False, crease=20); [s.tube(bend([(q * .5, .35, 1.4), (q * 1.05, .55, 1.3), (q * 1.25, .05, 1.55), (q * .95, -.30, 1.85)], 4), [.17, .16, .12, .08, .02], 'brass', n=5) for q in (-1, 1)]; [s.blob((q * .30, .12, 1.80), .08, 'lamp', n=6, k=3) for q in (-1, 1)]
        s.rings([s.ring((0, y, 0), w, w, 8) for w, y in ((.42, 10.4), (.42, 10.7), (.30, 10.75), (.34, 11.2), (.05, 11.5))], 'lamp', crease=40)
    else:
        s.rings([s.ring((0, y, 0), w, w, 12) for w, y in ((1.9, 0), (1.85, .5), (1.6, 1.4), (1.6, 6.8))], 'tplate', cap0=False, cap1=False, crease=30); s.rings([s.ring((0, y, 0), w, w, 12) for w, y in ((1.95, .55), (1.80, .95))], 'hazard', cap0=False, cap1=False, crease=30); s.rings([s.ring((0, y, 0), w, w, 12) for w, y in ((1.6, 6.8), (2.05, 7.3), (2.05, 8.1))], 'dark', cap0=False, cap1=False, crease=30); s.rings([s.ring((0, y, 0), 1.75, 1.75, 12) for y in (8.1, 8.6)], 'glow', cap0=False, cap1=False, crease=40); s.rings([s.ring((0, y, 0), w, w, 12) for w, y in ((2.05, 8.6), (2.15, 8.7), (2.15, 9.1), (1.5, 9.8), (.7, 10.3), (.2, 10.45))], 'steel', cap0='dark', crease=30); [s.box((1.9 * math.cos(a), 8.35, 1.9 * math.sin(a)), (.18, .6, .18), 'dark') for a in np.arange(6) * TAU / 6]; [s.belt((0, y, 0), 1.62, 1.62, .26, .07, 'dark', n=12) for y in (2.6, 5.0)]; s.tube([(0, 10.4, 0), (0, 12.6, 0)], .06, 'dark', n=4); s.mesh(np.array([(.05, 12.5, 0), (1.7, 12.2, .15), (1.2, 11.9, .1), (1.7, 11.5, .15), (.05, 11.5, 0)]), [(0, 4, 3, 2, 1)], 'cloth', orient=False); s.mesh(np.array([(.05, 12.5, -.02), (1.7, 12.2, .13), (1.2, 11.9, .08), (1.7, 11.5, .13), (.05, 11.5, -.02)]), [(0, 1, 2, 3, 4)], 'cloth', orient=False)


@prop(F, 64)
def Tower(s):
    """A watchtower to stand on a bastion, 17 m: four legs like a crane fly's, a cabin like a helmet with its visor up, a searchlight, a ladder, a flag. Its light looks to +z. @Plate; Glow, Lamp, Flood, Cloth."""
    mats(s); H = 9.0
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        s.tube([(a * 3.0, 0, b * 3.0), (a * 3.1, 3.6, b * 3.1), (a * 1.3, H, b * 1.3)], [.16, .22, .20], 'steel', n=6); s.blob((a * 3.1, 3.6, b * 3.1), .32, 'brass', n=7, k=4); s.rings([s.ring((a * 3.0, y, b * 3.0), w, w, 7) for w, y in ((.55, 0), (.55, .15), (.25, .3))], 'dark', crease=30); s.tube([(a * 3.1, 3.6, b * 3.1), (0, 5.4, 0)], .07, 'dark', n=4)
    s.tube([(0, 5.4, 0), (0, H, 0)], .30, 'dark', n=7); [s.tube([(a * 3.1, 3.6, b * 3.1), (c * 3.1, 3.6, d * 3.1)], .06, 'dark', n=3) for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
    s.rings([s.ring((0, y, 0), w, w, 10) for w, y in ((1.2, H - .3), (2.5, H + .1), (2.6, H + .3))], 'dark', crease=20); [s.tube([(2.45 * math.cos(a), H + .3, 2.45 * math.sin(a)), (2.45 * math.cos(a), H + 1.3, 2.45 * math.sin(a))], .04, 'steel', n=3) for a in np.arange(10) * TAU / 10]; s.ringtube((0, H + 1.3, 0), 2.45, .045, 'steel', n=10, k=3, rot=(90, 0, 0))
    s.rings([s.ring((0, y, 0), w, w, 10) for w, y in ((1.75, H + .3), (1.80, H + 1.5))], 'tplate', cap0=False, cap1=False, crease=30); s.rings([s.ring((0, y, 0), 1.60, 1.60, 10) for y in (H + 1.5, H + 2.2)], 'glow', cap0=False, cap1=False, crease=40); s.rings([s.ring((0, y, 0), w, w, 10) for w, y in ((2.0, H + 2.2), (2.1, H + 2.35), (1.85, H + 3.2), (1.2, H + 3.9), (.35, H + 4.2))], 'red', cap0='dark', crease=30); s.rings([[(x, y, z * .9) for y, z in ((H + 3.0, 1.95), (H + 4.6, 1.5), (H + 4.9, .2), (H + 4.4, -1.5), (H + 3.4, -1.95), (H + 3.9, -.9), (H + 4.15, .3), (H + 3.6, 1.4))] for x in (-.14, .14)], 'brass', crease=20)
    s.box((0, H + 2.55, 2.1), (2.6, .14, .9), 'steel', rot=(-28, 0, 0)); flood(s, (0, H + .95, 2.75), (24, 0, 0), .60); s.box((0, H + .15, 2.5), (.9, .14, .9), 'dark'); [s.tube([(q * .26 + 2.3, 0, 2.9), (q * .26 + 1.6, H, 1.7)], .045, 'steel', n=3) for q in (-1, 1)]; [s.tube([(2.3 - .26 - .7 * t, H * t, 2.9 - 1.2 * t), (2.3 + .26 - .7 * t, H * t, 2.9 - 1.2 * t)], .03, 'steel', n=3) for t in np.arange(.06, 1, .07)]
    s.tube([(-.9, H + 3.6, -.9), (-.9, H + 8.0, -.9)], .06, 'dark', n=4); s.blob((-.9, H + 8.1, -.9), .20, 'lamp', n=7, k=4)
    for e, o in ((0, 1), (-.02, -1)):
        s.mesh(np.array([(-.85, H + 7.7, -.9 + e), (.3, H + 7.8, -.7 + e), (1.6, H + 7.4, -.85 + e), (1.1, H + 7.0, -.8 + e), (1.6, H + 6.5, -.85 + e), (.3, H + 6.5, -.75 + e), (-.85, H + 6.4, -.9 + e)]), [(0, 6, 5, 1), (1, 5, 4, 3), (1, 3, 2)] if o > 0 else [(1, 5, 6, 0), (3, 4, 5, 1), (2, 3, 1)], 'cloth', orient=False)
