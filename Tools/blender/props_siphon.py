"""The Siphon Works (family Siphon): under the Deep Seams of World 3, where the Dominion bottles what it steals. An old pumping station: glazed tile, cast iron with leaves on it, brass, glass, and gold in all of it.

Its walls come in lengths of 8 m (a cell of the map), stood on the line z = 0 and built out to +z, 10 m high, a cast-iron cresting on top. Everything runs to the Medusa, which hangs over the last ring and drinks.
WizardsVRCSceneBuilder.DungeonArt.Siphon.cs lays it all out. Metres, y up, +z forward."""
import math

import numpy as np

from props import prop
from props_bigdig import lining
from props_town import quad
from psxkit.paint import C
from psxkit.sculpt import bend, lerp, vec

F = 'Siphon'
TAU = math.tau
WALL = [((-20, -20, -9), (20, 60, -.02))]


def mats(s, step=99):
    s.paint('ttile', 'tile', C(1, 1, 1), slot='@Tile'); s.paint('tbase', 'tile', C(1, 1, 1), slot='@Base'); s.paint('tplate', 'tile', C(1, 1, 1), slot='@Plate')
    s.paint('cream', 'stone', C(.80, .76, .64), crack=3.4); s.paint('brass', 'metal', C(.86, .66, .32)); s.paint('worn', 'metal', C(.62, .48, .28)); s.paint('cu', 'metal', C(.76, .44, .30)); s.paint('patina', 'metal', C(.30, .52, .47)); s.paint('iron', 'metal', C(.24, .30, .31)); s.paint('black', 'metal', C(.13, .15, .17)); s.paint('steel', 'metal', C(.50, .52, .54))
    s.paint('wood', 'wood', C(.42, .29, .20)); s.paint('plank', 'wood', C(.56, .41, .27)); s.paint('red', 'metal', C(.66, .19, .15)); s.paint('void', 'plain', C(.04, .05, .055)); s.paint('page', 'plain', C(.86, .82, .70), brush=.3); s.paint('hide', 'cloth', C(.50, .38, .28), folds=2)
    s.paint('gold', 'glow', C(1, 1, 1), slot='Gold', cool=C(.86, .62, .34)); s.paint('glass', 'glow', C(1, 1, 1), slot='Glass', cool=C(.46, .70, .68)); s.paint('lamp', 'glow', C(1, 1, 1), slot='Lamp', cool=C(.80, .42, .40)); s.step = step


# ------------------------------------------------------------------ brass and iron
def ring(q, y, n=10, x=0.0, z=0.0, a0=0.0):
    return [(x + q * math.cos(TAU * k / n + a0), y, z + q * math.sin(TAU * k / n + a0)) for k in range(n)]


def turned(s, prof, m, x=0.0, z=0.0, n=10, **k):
    """Something turned on a lathe, standing at (x, z): prof is (how wide, how high) from the bottom."""
    s.rings([ring(q, y, n, x, z) for q, y in prof], m, **{**dict(crease=32), **k})


def disc(s, c, r, z1, m, cap=None, n=10, d=.12):
    """Something round on a wall, facing +z."""
    x, y, z = c; s.rings([[(x + q * math.cos(TAU * k / n), y + q * math.sin(TAU * k / n), zz) for k in range(n)] for q, zz in ((r, z), (r, z + d), (r * .86, z + d + .03))], m, cap0=False, cap1=cap or m, crease=30)


def dial(s, c, r=.3, a=40, n=10):
    x, y, z = c; disc(s, c, r, 0, 'brass', 'page', n, .10); s.box((x + r * .30 * math.sin(math.radians(a)), y + r * .30 * math.cos(math.radians(a)), z + .15), (r * .10, r * .85, .02), 'red', rot=(0, 0, -a)); s.blob((x, y, z + .14), r * .10, 'brass', n=5, k=3)


def valve(s, c, r=.34, m='red', rot=(0, 0, 0), n=10):
    with s.at(c, rot):
        s.ringtube((0, 0, 0), r, r * .12, m, n=n, k=4); [s.tube([(0, 0, 0), (r * math.cos(a), r * math.sin(a), 0)], r * .08, m, n=3) for a in np.arange(5) * TAU / 5 + .3]; s.tube([(0, 0, -.32), (0, 0, .05)], r * .15, 'brass', n=5)


def pipe(s, P, r, m='brass', n=7, flange=True, every=2):
    """A run of pipe with a collar at every joint."""
    s.tube(P, r, m, n=n)
    if flange:
        P = [np.array(p, float) for p in P]
        for k in range(0, len(P), every):
            d = P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]; d /= np.linalg.norm(d); t = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); t /= np.linalg.norm(t); b = np.cross(d, t); s.rings([[P[k] + d * e + (t * math.cos(TAU * i / n) + b * math.sin(TAU * i / n)) * r * 1.38 for i in range(n)] for e in (-r * .28, r * .28)], 'iron', crease=30)


def bottle(s, p, h=.62, m='gold', lean=(0, 0, 0)):
    with s.at(p, lean):
        s.rings([ring(q * h, y * h, 5) for q, y in ((.19, 0), (.21, .52), (.08, .74), (.08, 1.0))], m, cap0=False, cap1='brass', crease=40)


def globe(s, p, r=.24, m='gold'):
    """A gas globe in a brass claw."""
    x, y, z = p; turned(s, ((r * .35, y - r * 1.5), (r * .62, y - r * 1.15), (r * .72, y - r * .8)), 'brass', x, z, 7); s.blob((x, y, z), r, m, n=8, k=5); turned(s, ((r * .42, y + r * .85), (r * .14, y + r * 1.25), (r * .05, y + r * 1.7)), 'brass', x, z, 7)


def crateful(s, p, a=0, w=1.0, n=(3, 2)):
    """An open crate of bottles."""
    with s.at(p, (0, a, 0)):
        d = w * .72; [s.box(c, e, 'plank') for c, e in (((0, .05, 0), (w, .10, d)), ((0, .28, d / 2), (w, .46, .06)), ((0, .28, -d / 2), (w, .46, .06)), ((w / 2, .28, 0), (.06, .46, d)), ((-w / 2, .28, 0), (.06, .46, d)))]; [bottle(s, ((i - (n[0] - 1) / 2) * w / n[0] * .92, .10, (j - (n[1] - 1) / 2) * d / n[1] * .9), .58) for i in range(n[0]) for j in range(n[1])]


# ------------------------------------------------------------------ the walls, a length at a time
def arch(w, h, n=8, x=0.0, y=0.0):
    """A round-topped opening's outline, foot to foot."""
    r = w / 2; return [(x - r, y)] + [(x - r * math.cos(math.pi * k / n), y + h - r + r * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(x + r, y)]


def shell(s, hole=None):
    """What every length has: a stone foot, glazed tile, a band, and half a column of cast iron at each end, leaves at its head. hole: an arch's outline to leave open."""
    s.rings([[(x, y, z) for y, z in ((0, .10), (0, .62), (.70, .56), (.85, .44), (1.0, .40), (1.0, .10))] for x in (-4, 4)], 'tbase', cap0=False, cap1=False, crease=20) if hole is None else [s.rings([[(x, y, z) for y, z in ((0, .10), (0, .62), (.70, .56), (.85, .44), (1.0, .40), (1.0, .10))] for x in xs], 'tbase', cap0=False, cap1='tbase' if xs[0] < 0 else False, crease=20) for xs in ((-4, hole[0][0]), (hole[-1][0], 4))]
    if hole is None:
        quad(s, (-4, 1.0, .22), (4, 1.0, .22), (4, 8.4, .22), (-4, 8.4, .22), 'ttile')
    else:                                       # the tile round an arch
        xs = [p[0] for p in hole]; top = max(p[1] for p in hole); quad(s, (-4, 1.0, .22), (xs[0], 1.0, .22), (xs[0], 8.4, .22), (-4, 8.4, .22), 'ttile'); quad(s, (xs[-1], 1.0, .22), (4, 1.0, .22), (4, 8.4, .22), (xs[-1], 8.4, .22), 'ttile'); H = [p for p in hole if p[1] > 1.01 or True]
        for (x0, y0), (x1, y1) in zip(hole[:-1], hole[1:]):
            if x1 - x0 > 1e-6:
                quad(s, (x0, y0, .22), (x1, y1, .22), (x1, 8.4, .22), (x0, 8.4, .22), 'ttile')
    s.rings([[(x, y, z) for y, z in ((8.4, .20), (8.4, .50), (8.65, .62), (9.2, .62), (9.45, .82), (9.8, .86), (10, .86), (10, .10))] for x in (-4, 4)], 'cream', cap0=False, cap1=False, crease=20); [s.box((-3.5 + k, 8.94, .66), (.42, .34, .10), 'patina', rot=(0, 0, 45)) for k in range(8)]
    for q in (-1, 1):                           # half a column, its open side on the seam
        P = ((0, .74), (.7, .74), (.85, .60), (1.0, .60), (1.1, .46), (6.9, .38), (7.1, .50), (7.3, .42), (8.0, .74), (8.4, .84)); A = np.linspace(0, math.pi / 2, 4)
        for (y0, r0), (y1, r1) in zip(P[:-1], P[1:]):
            for a0, a1 in zip(A[:-1], A[1:]):
                p = lambda y, r, a: (q * (4 - r * math.sin(a)), y, .30 + r * math.cos(a) * .95); v = (p(y0, r0, a0), p(y0, r0, a1), p(y1, r1, a1), p(y1, r1, a0)); quad(s, *(v if q < 0 else v[::-1]), 'brass' if y0 in (.85, 6.9) else 'iron')
        [s.tube([(q * (4 - .52 * math.sin(a)), 7.2, .30 + .52 * math.cos(a)), (q * (4 - .80 * math.sin(a)), 7.9, .30 + .80 * math.cos(a)), (q * (4 - 1.02 * math.sin(a)), 7.75, .30 + 1.02 * math.cos(a))], [.13, .11, .03], 'brass', n=4) for a in (.15, .8, 1.35)]


def border(s, O, w=.34, z=.22, d=.28, m='cream'):
    """A raised border round an opening."""
    c = (np.mean([p[0] for p in O]), min(p[1] for p in O)); Q = [(p[0] + (w if p[0] > c[0] + 1e-6 else -w if p[0] < c[0] - 1e-6 else 0) * (1 if abs(p[1] - c[1]) < 1e-6 else abs(p[0] - c[0]) / (max(q[0] for q in O) - c[0])), p[1] + (0 if abs(p[1] - c[1]) < 1e-6 else w * (max(0, p[1] - (max(q[1] for q in O) - (O[-1][0] - O[0][0]) / 2)) / ((O[-1][0] - O[0][0]) / 2)))) for p in O]
    for (a, b), (e, f) in zip(zip(O[:-1], O[1:]), zip(Q[:-1], Q[1:])):
        quad(s, (*a, z + d), (*b, z + d), (*f, z + d), (*e, z + d), m); quad(s, (*e, z + d), (*f, z + d), (*f, z - .02), (*e, z - .02), m); quad(s, (*a, z - .3), (*b, z - .3), (*b, z + d), (*a, z + d), m)


@prop(F, 48, n=10, behind=WALL)
def Bay(s, i):
    """8 m of the works' wall, 10 high: 0 a vat behind an arch, gold in it to the shoulder; 1 pipes in a row like an organ's; 2 a pump: flywheel, rod and cylinder; 3 the great dial and its children; 4 a round window of glass bricks; 5 a pike's head in brass, spitting gold into a basin; 6 shelves of bottles behind a grille; 7 an iron door, a lamp over it, a warning on it;
    8 a mosaic of a hand wringing a mountain out; 9 three runs of pipe, valves, a hose on its reel. @Tile, Base; Gold, Glass, Lamp."""
    mats(s); r = np.random.default_rng(20 + i)
    if i == 0:
        O = arch(4.4, 7.4); shell(s, O); border(s, O); lining(s, [[(x, y, .22) for x, y in O], [(x, y, -2.6) for x, y in O]], 'tbase', lambda p: (0, 3, p[2])); s.mesh(np.array([(x, y, -2.58) for x, y in O]), [tuple(range(len(O)))[::-1]], 'ttile', orient=False); quad(s, (-2.2, .02, .6), (2.2, .02, .6), (2.2, .02, -2.6), (-2.2, .02, -2.6), 'tbase')
        turned(s, ((1.6, 0), (1.6, .5), (1.35, .65)), 'iron', z=-.95, n=12); turned(s, ((1.28, .65), (1.28, 4.6)), 'gold', z=-.95, n=12, cap0=False, cap1='gold'); turned(s, ((1.27, 4.6), (1.27, 5.4)), 'glass', z=-.95, n=12, cap0=False, cap1=False); turned(s, ((1.5, 5.4), (1.5, 5.65), (1.2, 6.2), (.45, 6.6), (.45, 7.3)), 'brass', z=-.95, n=12); [turned(s, ((1.40, y), (1.40, y + .22)), 'brass', z=-.95, n=12) for y in (1.9, 3.3)]; [s.tube([(1.38 * math.cos(a), .6, -.95 + 1.38 * math.sin(a)), (1.38 * math.cos(a), 5.5, -.95 + 1.38 * math.sin(a))], .07, 'brass', n=4) for a in (.35, 1.1, 2.04, 2.8)]; dial(s, (0, 2.65, .48), .30, 70); [s.blob((x, y, .30), w, 'glass', n=6, k=4) for x, y, w in ((-.4, 1.4, .09), (.3, 2.1, .12), (.5, 3.9, .08), (-.5, 3.7, .13))]
    elif i == 1:
        shell(s); H = (5.4, 6.4, 7.3, 7.9, 7.9, 7.3, 6.4, 5.4)
        for k, h in enumerate(H):
            x = -2.8 + .8 * k; s.tube([(x, .9, .72), (x, h, .72)], .28 - .012 * abs(k - 3.5), ('brass', 'cu')[k % 2], n=7, cap0=False, cap1=False); [s.rings([ring(.35, yy + e, 7, x, .72) for e in (0, .26)], 'iron' if yy < h else 'brass', cap0=False, crease=30) for yy in (h * .55, h)]; quad(s, (x - .13, 1.7, .99), (x + .13, 1.7, .99), (x, 2.5, 1.02), (x, 2.5, 1.02), 'gold') if k % 2 == 0 else valve(s, (x, 1.9, 1.12), .26)
        s.box((0, .50, .85), (7.0, 1.0, 1.0), 'iron'); s.box((0, 1.05, .85), (7.1, .12, 1.1), 'brass'); [dial(s, (x, .55, 1.36), .22, a) for x, a in ((-2.4, 20), (-.8, 80), (.8, 140), (2.4, 50))]
    elif i == 2:
        shell(s); s.box((.2, .55, 1.0), (6.2, 1.1, 1.3), 'tbase'); s.rings([[(-1.7 + q * 2.15 * math.cos(TAU * k / 16), 3.2 + q * 2.15 * math.sin(TAU * k / 16), z) for k in range(16)] for q, z in ((1, .75), (1, 1.10), (.84, 1.10), (.84, .75), (1, .75))], 'red', cap0=False, cap1=False, crease=30); [s.tube([(-1.7, 3.2, .92), (-1.7 + 1.9 * math.cos(a), 3.2 + 1.9 * math.sin(a), .92)], .09, 'iron', n=4) for a in np.arange(6) * TAU / 6 + .2]; disc(s, (-1.7, 3.2, .7), .42, 0, 'brass', n=8, d=.5)
        with s.at((2.3, 1.75, 1.0), (0, 0, 90)):
            turned(s, ((.62, -.95), (.62, -.75), (.52, -.7), (.52, .9), (.62, .95), (.62, 1.15), (.2, 1.2)), 'brass'); [turned(s, ((.56, y), (.56, y + .16)), 'iron') for y in (-.2, .4)]
        s.tube([(1.1, 1.75, 1.05), (.1, 1.9, 1.15), (-1.0, 2.2, 1.18)], .11, 'steel', n=6); s.tube([(-1.0, 2.2, 1.18), (-1.7, 3.2, 1.18)], .13, 'iron', n=5); pipe(s, bend([(2.3, 2.3, .8), (2.3, 6.4, .7), (1.6, 7.2, .65), (-2.6, 7.2, .65)], 6), .24, 'cu', 7, every=3); dial(s, (1.0, 5.2, .24), .55, 110); [dial(s, (x, y, .24), .24, a) for x, y, a in ((2.0 - .9, 6.2, 20), (.2, 6.1, 70))]; [turned(s, ((.13, 1.1), (.13, 1.45), (.05, 1.5)), 'brass', x, 1.35, 6) for x in (-2.9, -.5)]
    elif i == 3:
        shell(s); disc(s, (0, 4.9, .22), 2.5, 0, 'brass', 'page', 18, .30); [s.box((2.05 * math.sin(a), 4.9 + 2.05 * math.cos(a), .58), (.10, .42 if k % 3 == 0 else .24, .03), 'black', rot=(0, 0, -math.degrees(a))) for k, a in enumerate(np.linspace(-2.2, 2.2, 13))]; s.mesh(np.array([(2.28 * math.sin(a), 4.9 + 2.28 * math.cos(a), .565) for a in np.linspace(1.3, 2.2, 5)] + [(1.75 * math.sin(a), 4.9 + 1.75 * math.cos(a), .565) for a in np.linspace(2.2, 1.3, 5)]), [tuple(range(10))[::-1]], 'red', orient=False); s.box((.62, 4.36, .62), (.13, 1.9, .05), 'red', rot=(0, 0, -131)); s.blob((0, 4.9, .60), .24, 'brass', n=8, k=4)
        [dial(s, (x, y, .22), w, a) for x, y, w, a in ((-2.95, 7.3, .40, 30), (2.95, 7.3, .40, 100), (-2.8, 2.4, .46, -40), (2.8, 2.4, .46, 60), (-1.5, 1.75, .30, 90), (1.5, 1.75, .30, -20))]; pipe(s, [(-2.8, 1.0, .5), (-2.8, 1.9, .5)], .10); pipe(s, [(2.8, 1.0, .5), (2.8, 1.9, .5)], .10); [s.blob((x, 7.85, .60), .16, 'lamp' if k == 2 else 'gold', n=7, k=4) for k, x in enumerate((-.8, -.4, 0, .4, .8))]
    elif i == 4:
        shell(s); n = 14; c = (0, 5.0); s.rings([[(q * math.cos(TAU * k / n), 5.0 + q * math.sin(TAU * k / n), z) for k in range(n)] for q, z in ((2.75, .20), (2.75, .55), (2.35, .60), (2.35, .30))], 'cream', cap0=False, cap1=False, crease=30); s.mesh(np.array([(2.36 * math.cos(TAU * k / n), 5.0 + 2.36 * math.sin(TAU * k / n), .32) for k in range(n)]), [tuple(range(n))], 'glass', orient=False)
        [s.tube([(2.35 * math.cos(a), 5.0 + 2.35 * math.sin(a), .42), (-2.35 * math.cos(a), 5.0 - 2.35 * math.sin(a), .42)], .08, 'iron', n=4) for a in np.arange(4) * TAU / 8]; [s.ringtube((0, 5.0, .42), q, .07, 'iron', n=14, k=4) for q in (.85, 1.6)]; disc(s, (0, 5.0, .38), .42, 0, 'brass', 'gold', 8, .16); pipe(s, [(-3.0, .9, .55), (-3.0, 5.0, .55), (-3.0, 8.2, .55)], .16, 'cu', every=1); globe(s, (0, 1.95, .85), .24); s.tube([(0, 1.2, .3), (0, 1.35, .85), (0, 1.6, .85)], .05, 'brass', n=4)
    elif i == 5:
        shell(s); s.rings([[(q * 2.6 * math.cos(a), y, .3 + q * 1.75 * math.sin(a)) for a in np.linspace(0, math.pi, 9)] for q, y in ((1.0, 0), (.92, .35), (.80, .5), (.86, 1.0), (1.02, 1.15), (1.02, 1.32), (.88, 1.32), (.84, 1.1))], 'cream', cap0=False, cap1=False, crease=30); s.mesh(np.array([(.85 * 2.6 * math.cos(a), 1.16, .3 + .85 * 1.75 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]), [tuple(range(9))[::-1]], 'gold', orient=False)
        O = arch(3.4, 3.6, 8, 0, 3.0); s.mesh(np.array([(x, y, .26) for x, y in O]), [tuple(range(len(O)))[::-1]], 'patina', orient=False); border(s, O, .26, .22, .22, 'brass')
        s.rings([[(w * math.cos(a), y + h * math.sin(a), z) for a in np.arange(10) * TAU / 10] for z, y, w, h in ((.24, 4.7, 1.05, 1.25), (.7, 4.65, 1.0, 1.05), (1.15, 4.5, .78, .72), (1.6, 4.35, .60, .46), (1.95, 4.28, .50, .30))], 'brass', cap0=False, cap1=False, crease=28); s.rings([[(w * math.cos(a), y + h * math.sin(a), z) for a in np.arange(8) * TAU / 8] for z, y, w, h in ((.6, 3.85, .62, .34), (1.2, 3.70, .50, .24), (1.7, 3.62, .38, .14))], 'brass', cap0=False, crease=28); s.mesh(np.array([(.48 * math.cos(a), 4.28 + .28 * math.sin(a), 1.93) for a in np.arange(10) * TAU / 10]), [tuple(range(10))], 'void', orient=False)
        [s.spike((x, 4.10, 1.88), (x * 1.02, 3.86, 1.94), .06, 'page', n=4, steps=2) for x in (-.36, -.18, .18, .36)]; [(s.blob((q * .72, 5.02, 1.05), (.20, .24, .20), 'page', n=8, k=4), s.blob((q * .84, 5.02, 1.14), (.11, .14, .11), 'lamp', n=6, k=3)) for q in (-1, 1)]; [s.rings([[(q * (1.0 + .9 * t), 4.6 + dy * w + .3 * t, .5 - .1 * t + dz) for dy, dz in ((-1, -.04), (1, -.04), (1, .04), (-1, .04))][::q] for t, w in ((0, .30), (.6, .62), (1, .50))], 'cu', crease=20) for q in (-1, 1)]; s.rings([[(q, 5.9 + y, z) for q, y, z in ((-.05, -.2, .3), (.05, -.2, .3), (.05, .7, .45), (-.05, .7, .45))], [(q, 5.7 + y, z) for q, y, z in ((-.05, -.3, 1.0), (.05, -.3, 1.0), (.05, .3, .9), (-.05, .3, .9))]], 'cu', crease=20)
        s.rings([[(w * math.cos(a), y + w * .5 * math.sin(a) * c, z + w * .6 * math.sin(a)) for a in np.arange(7) * TAU / 7] for y, z, w, c in ((3.92, 1.75, .26, 1), (3.55, 2.02, .24, .6), (2.6, 2.08, .20, 0), (1.15, 1.85, .30, 0))], 'gold', cap0=False, cap1=False, crease=45)
    elif i == 6:
        O = arch(5.0, 6.8); shell(s, O); border(s, O); lining(s, [[(x, y, .22) for x, y in O], [(x, y, -1.3) for x, y in O]], 'tbase', lambda p: (0, 3, p[2])); s.mesh(np.array([(x, y, -1.28) for x, y in O]), [tuple(range(len(O)))[::-1]], 'void', orient=False)
        for j, y in enumerate((.9, 2.2, 3.5, 4.8)):
            s.box((0, y, -.55), (4.9, .12, 1.1), 'wood')
            for k in range(8 if j < 3 else 6):
                x = (-2.1 + .6 * k) if j < 3 else (-1.5 + .6 * k); r.random() < .86 and bottle(s, (x, y + .06, -.45 + r.uniform(-.12, .12)), .86 + .1 * r.random(), 'gold' if r.random() < .8 else 'glass')
        [s.tube([(x, .02, .10), (x, 4.3 + math.sqrt(max(0, 6.25 - x * x)), .10)], .045, 'iron', n=4) for x in (-1.9, -1.15, -.4, .4, 1.15, 1.9)]; [s.box((0, y, .10), (4.9, .10, .08), 'iron') for y in (1.6, 4.3)]; disc(s, (0, 2.9, .10), .5, 0, 'brass', 'red', 8)
    elif i == 7:
        O = arch(3.4, 5.4); shell(s, O); border(s, O, .42); s.mesh(np.array([(x, y, .02) for x, y in O]), [tuple(range(len(O)))[::-1]], 'iron', orient=False); [s.mesh(np.array([(x, y, -.05 + e) for x, y in O]), [], 'iron', orient=False) for e in ()]; [s.box((0, y, .10), (3.3, .28, .12), 'black') for y in (.8, 2.6, 4.2)]; s.box((0, 2.6, .12), (.16, 5.2, .10), 'black'); [turned(s, ((.09, .0), (.09, .1), (.02, .14)), 'brass', 0, 0, 5) for _ in ()]; [s.blob((x, y, .18), .08, 'brass', n=5, k=3) for y in (.8, 2.6, 4.2) for x in (-1.3, -.7, .7, 1.3)]; valve(s, (.7, 3.4, .45), .46); s.box((-.8, 3.4, .14), (.9, 1.1, .05), 'page', rot=(0, 0, 4)); s.rings([[(-.8 + q * x, 3.45 + y, .18) for x, y in ((0, .38), (.22, .02), (.20, -.18), (0, -.32), (-.20, -.18), (-.22, .02))] for q in (1, .96)], 'red', crease=20); s.box((0, 6.3, .5), (1.4, .5, .5), 'iron'); s.rings([[(.26 * w * math.cos(a), 6.3 + .26 * w * math.sin(a), z) for a in np.arange(8) * TAU / 8] for w, z in ((1, .75), (1, .95), (.5, 1.1))], 'lamp', cap0=False, crease=40); [globe(s, (q * 2.7, 4.6, .9), .24) or s.tube([(q * 2.7, 3.9, .25), (q * 2.7, 3.95, .9), (q * 2.7, 4.2, .9)], .05, 'brass', n=4) for q in (-1, 1)]
    elif i == 8:
        shell(s); O = arch(5.4, 6.4, 10, 0, 1.5); s.mesh(np.array([(x, y, .26) for x, y in O]), [tuple(range(len(O)))[::-1]], 'glass', orient=False); border(s, O, .30, .22, .16, 'brass'); f = lambda P, m, z: s.mesh(np.array([(x, y, z) for x, y in P]), [tuple(range(len(P))) if sum(P[k][0] * P[(k + 1) % len(P)][1] - P[(k + 1) % len(P)][0] * P[k][1] for k in range(len(P))) > 0 else tuple(range(len(P)))[::-1]], m, orient=False)
        f([(-2.4, 1.6), (2.4, 1.6), (2.4, 2.3), (1.2, 3.0), (.7, 4.2), (.2, 4.0), (-.3, 4.6), (-.8, 3.3), (-1.7, 2.8), (-2.4, 2.1)], 'patina', .28); f([(-.55, 3.75), (-.3, 4.6), (.2, 4.0), (.7, 4.2), (.85, 3.75), (.1, 3.45)], 'cream', .29); [f([(x, 1.9 + dy), (x + .16, 2.25 + dy), (x, 2.75 + dy), (x - .16, 2.25 + dy)], 'gold', .30) for x, dy in ((-1.5, 0), (-.5, .35), (.45, .2), (1.4, -.05))]
        for k in range(4):
            y = 6.35 - .52 * k; f([(-2.0 + .3 * k, y), (1.5 - .1 * k, y + .32), (1.75 - .1 * k, y + .10), (1.45 - .1 * k, y - .16), (-1.9 + .3 * k, y - .42)], 'cream', .30 + .01 * k); f([(1.15 - .1 * k, y + .26), (1.5 - .1 * k, y + .30), (1.7 - .1 * k, y + .12), (1.3 - .1 * k, y + .0)], 'brass', .32 + .01 * k)
        f([(-2.3, 7.0), (-1.2, 7.3), (-1.0, 4.6), (-1.7, 4.3), (-2.3, 5.0)], 'red', .31); f([(-2.3, 5.4), (-1.05, 5.5), (-1.0, 5.1), (-2.3, 5.0)], 'brass', .33)
    else:
        shell(s); [pipe(s, [(-4, y, z), (-1.4, y, z), (1.4, y, z), (4, y, z)], w, m, 8, every=1) for y, z, w, m in ((2.7, .58, .20, 'glass'), (3.5, .50, .15, 'cu'), (6.3, .72, .36, 'brass'))]; pipe(s, bend([(-2.2, 6.3, .72), (-2.2, 5.0, 1.0), (-2.2, 3.5, .60)], 3), .14, 'cu', every=2); valve(s, (-2.2, 4.8, 1.32), .36); valve(s, (.2, 2.7, 1.0), .28); dial(s, (1.4, 5.1, .24), .42, 120); dial(s, (2.4, 4.7, .24), .28, 10)
        with s.at((2.2, 1.55, .85), (0, 0, 0)):
            s.rings([[(q * math.cos(TAU * k / 11), q * math.sin(TAU * k / 11), z) for k in range(11)] for q, z in ((.75, -.24), (.75, -.18), (.34, -.16), (.34, .16), (.75, .18), (.75, .24))], 'red', crease=30); [s.ringtube((0, 0, z), .52, .11, 'hide', n=11, k=4) for z in (-.08, .08)]; s.tube([(.5, -.2, .1), (.75, -.9, .3), (.4, -1.4, .5)], .08, 'hide', n=5); s.tube([(.4, -1.4, .5), (.1, -1.45, .65)], [.07, .12], 'brass', n=6)
        s.box((-1.0, 1.5, .55), (1.0, 1.3, .5), 'iron'); s.box((-1.0, 1.7, .82), (.7, .4, .04), 'gold'); [s.box((-1.3 + .3 * k, 1.2, .83), (.12, .22, .06), ('red', 'brass', 'red')[k]) for k in range(3)]


@prop(F, 48, n=3, behind=[((-20, -20, -9), (20, -.2, -.02))])
def Crest(s, i):
    """What runs along the top of the wall (y 0): 0 a cast-iron cresting of drops and leaves; 1 the same with a glass lantern in the middle; 2 a tank on legs, its gold showing through a slot, a pipe going in. Gold, Glass."""
    mats(s); s.rings([[(x, y, z) for y, z in ((0, .30), (0, .86), (.16, .80), (.16, .36))] for x in (-4, 4)], 'iron', cap0=False, cap1=False, crease=20)
    for k in range(8):
        x = -3.5 + k
        if i and 2 <= k <= 5:
            continue
        s.rings([[(x + a * w, y, .58 + b * .07) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.16, .10), (.45, .34), (.75, .38), (1.05, .20), (1.40, .02))], 'brass' if k % 2 else 'iron', cap0=False, crease=20); [s.tube([(x, .20, .58), (x + q * .34, .42, .58), (x + q * .46, .80, .58)], [.05, .045, .02], 'patina', n=4) for q in (-1, 1)]
    if i == 1:
        s.rings([ring(q, y, 8, 0, .2) for q, y in ((1.5, 0), (1.5, .3), (1.3, .4))], 'iron', crease=30); s.rings([ring(q, y, 8, 0, .2) for q, y in ((1.22, .4), (1.22, 1.8))], 'gold', cap0=False, cap1=False, crease=40); [s.tube([(1.28 * math.cos(a), .35, .2 + 1.28 * math.sin(a)), (1.28 * math.cos(a), 1.85, .2 + 1.28 * math.sin(a))], .07, 'brass', n=4) for a in np.arange(8) * TAU / 8]; s.rings([ring(q, y, 8, 0, .2) for q, y in ((1.55, 1.8), (1.45, 2.0), (.85, 2.6), (.30, 2.85), (.30, 3.1), (.05, 3.6))], 'patina', cap0='iron', crease=30)
    elif i == 2:
        with s.at((0, 2.3, .1), (0, 0, 90)):
            s.rings([ring(q, y, 12) for q, y in ((.3, -2.2), (.95, -1.9), (1.15, -1.4), (1.15, 1.4), (.95, 1.9), (.3, 2.2))], 'cu', crease=30); [s.rings([ring(1.2, y + e, 12) for e in (-.1, .1)], 'iron', cap0=False, cap1=False, crease=30) for y in (-1.0, 1.0)]
        [s.box((q * 1.1, .6, .1), (.24, 1.3, 1.5), 'iron') for q in (-1, 1)]; s.box((0, 2.35, 1.24), (1.5, .34, .08), 'gold'); pipe(s, [(1.8, 2.3, .1), (2.9, 2.3, .1), (2.9, 0, .1)], .18, 'brass', every=1); turned(s, ((.3, 3.3), (.3, 3.7), (.45, 3.8), (.1, 4.1)), 'brass', 0, .1, 8)


@prop(F, 48, n=2)
def Post(s, i):
    """Where the wall turns a corner: 0 a cluster of cast-iron columns under one leafy head, gas globes on arms; 1 a glass column with gold rising in it, brass-bound. 2.4 across, 10 high (stretched). Gold."""
    mats(s); turned(s, ((1.35, 0), (1.35, .7), (1.15, .85), (1.05, 1.0)), 'tbase', n=8, cap1=False)
    if i == 0:
        turned(s, ((.62, 1.0), (.55, 7.4)), 'iron', n=8, cap0=False, cap1=False); [s.tube([(.80 * math.cos(a), 1.0, .80 * math.sin(a)), (.74 * math.cos(a), 7.5, .74 * math.sin(a))], .20, 'patina', n=6) for a in np.arange(4) * TAU / 4 + TAU / 8]; [turned(s, ((.98, y), (1.06, y + .1), (.98, y + .3)), 'brass', n=8) for y in (1.0, 4.2, 7.2)]
        for a in np.arange(4) * TAU / 4:
            c, q = math.cos(a), math.sin(a); s.tube(bend([(.8 * c, 5.0, .8 * q), (1.5 * c, 5.1, 1.5 * q), (1.65 * c, 5.5, 1.65 * q)], 3), .06, 'brass', n=4); globe(s, (1.65 * c, 5.95, 1.65 * q), .26)
    else:
        turned(s, ((.80, 1.0), (.80, 7.4)), 'gold', n=10, cap0=False, cap1=False); [s.tube([(.86 * math.cos(a), 1.0, .86 * math.sin(a)), (.86 * math.cos(a), 7.4, .86 * math.sin(a))], .08, 'brass', n=4) for a in np.arange(5) * TAU / 5]; [turned(s, ((.95, y), (1.0, y + .08), (.95, y + .26)), 'brass', n=10) for y in (1.0, 2.6, 4.2, 5.8, 7.2)]
    turned(s, ((.95, 7.4), (.85, 7.6), (1.35, 8.4), (1.5, 8.5), (1.5, 9.2), (1.75, 9.5), (1.75, 10.0)), 'cream', n=8, cap0=False); [s.tube([(.85 * math.cos(a), 7.6, .85 * math.sin(a)), (1.35 * math.cos(a), 8.35, 1.35 * math.sin(a)), (1.72 * math.cos(a), 8.15, 1.72 * math.sin(a))], [.22, .18, .04], 'brass', n=4) for a in np.arange(8) * TAU / 8 + .2]; turned(s, ((.4, 10.0), (.7, 10.4), (.55, 11.0), (.12, 11.4), (.05, 12.1)), 'brass', n=8)


@prop(F, 16)
def Blank(s):
    """The side of the works nobody looks at: 8 m of tile, 1 m high, stretched. @Tile."""
    mats(s); quad(s, (-4, 0, .02), (4, 0, .02), (4, 1, .02), (-4, 1, .02), 'ttile')


@prop(F, 48, n=2)
def Roof(s, i):
    """The top of the works, 8 x 8: 0 plates and a skylight, 1 a cowl and a coil of pipe. @Plate; Glass."""
    mats(s); quad(s, (-4, 0, 4), (4, 0, 4), (4, 0, -4), (-4, 0, -4), 'tplate')
    if i == 0:
        s.rings([[(a * w, y, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((0, 2.4, 1.6), (.5, 2.4, 1.6), (.5, 2.2, 1.4))], 'iron', cap0=False, cap1=False, crease=20); [quad(s, *(((q * 2.2, .5, 1.4), (q * 2.2, .5, -1.4), (0, 1.5, -1.4), (0, 1.5, 1.4))[::q]), 'glass') for q in (-1, 1)]; [s.mesh(np.array([(-2.2, .5, z), (2.2, .5, z), (0, 1.5, z)]), [(0, 1, 2) if z > 0 else (0, 2, 1)], 'glass', orient=False) for z in (-1.4, 1.4)]
    else:
        turned(s, ((.6, 0), (.6, 1.6), (1.05, 1.8), (1.05, 2.3), (.2, 2.7)), 'patina', -1.4, .8, 9); [s.ringtube((1.5, .3 + .34 * k, -.8), .95, .15, 'cu', n=12, k=5, rot=(90, 0, 0)) for k in range(4)]
