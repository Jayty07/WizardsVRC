"""Copperbottom Mine (family Pit): World 2's dungeon, honest hands' work for sixty years, timbered, lantern-lit, and full of things that glow by themselves.

Its walls come in lengths of 8 m (a cell of the map), stood on the line z = 0 and hewn to +z, 10 m high (stretched to the roof); side tunnels go back behind the line. Every length
has the same outline at both ends, so any two join. Timber sets span the galleries, a railway runs through, and the big machines and geodes stand out on the floor.
WizardsVRCSceneBuilder.DungeonArt.Mine.cs lays it all out (and hangs the cavern's roof over it). Metres, y up, +z forward."""
import math

import numpy as np

from land import noise
from props import prop
from props_bigdig import lining
from props_town import beam, quad
from psxkit.paint import C
from psxkit.sculpt import bend, lerp, vec

F = 'Pit'
TAU = math.tau
WALL = [((-20, -20, -9), (20, 60, -.02))]
KNOT = (0, .9, 2.4, 4.4, 6.6, 8.4, 10)                     # where every length of wall has a row of corners
EDGE = (1.35, 1.05, .72, 1.05, .66, .98, .60)              # and how far it stands out there, at both its ends


def mats(s, step=99):
    s.paint('trock', 'tile', C(1, 1, 1), slot='@Rock'); s.paint('tdeep', 'tile', C(1, 1, 1), slot='@Deep')
    s.paint('wood', 'wood', C(.52, .36, .22), grain='y'); s.paint('beam', 'wood', C(.44, .30, .19)); s.paint('plank', 'wood', C(.60, .44, .28)); s.paint('old', 'wood', C(.34, .25, .19)); s.paint('bark', 'wood', C(.30, .22, .17), grain='y')
    s.paint('iron', 'metal', C(.27, .26, .29)); s.paint('rust', 'metal', C(.50, .29, .19)); s.paint('brass', 'metal', C(.80, .58, .26)); s.paint('cu', 'metal', C(.74, .42, .26)); s.paint('patina', 'metal', C(.34, .58, .50)); s.paint('rail', 'metal', C(.42, .40, .42))
    s.paint('rope', 'plain', C(.66, .54, .38), brush=.4); s.paint('sack', 'cloth', C(.62, .52, .38), folds=2); s.paint('red', 'cloth', C(.62, .20, .15), folds=2); s.paint('void', 'plain', C(.05, .035, .03)); s.paint('pale', 'stone', C(.62, .54, .46), crack=2.4); s.paint('grit', 'stone', C(.44, .35, .28), crack=2.4)
    s.paint('ore', 'glow', C(1, 1, 1), slot='Ore', cool=C(.70, .42, .36)); s.paint('verd', 'glow', C(1, 1, 1), slot='Crystal', cool=C(.46, .74, .72)); s.paint('glow', 'glow', C(1, 1, 1), slot='Glow', cool=C(.90, .62, .42)); s.step = step


# ------------------------------------------------------------------ rock, and what grows in it
def rock(s, seed, holes=(), lumps=1.0, m='trock'):
    """8 m of hewn rock, its ends alike in every length; holes: (x0, x1, which knot is its top), open to the floor, or (x0, x1, top, bottom)."""
    X = {-4.0, 4.0} | {round(v, 3) for h in holes for v in h[:2]}
    while True:
        L = sorted(X); wide = [(a, b) for a, b in zip(L[:-1], L[1:]) if b - a > 1.75]
        if not wide:
            break
        X.add(round(sum(wide[0]) / 2, 3))
    X = sorted(X); r = np.random.default_rng(300 + seed); inside = lambda i, j: any(h[0] - .01 <= X[i] and X[i + 1] <= h[1] + .01 and (h[3] if len(h) > 3 else 0) <= j < h[2] for h in holes); at = {}
    for i, x in enumerate(X):
        for j, y in enumerate(KNOT):
            free = min(1, (4 - abs(x)) / 1.5); lip = any(h[0] - .01 <= x <= h[1] + .01 and j <= h[2] for h in holes); d = EDGE[j] + free * lumps * 1.25 * (noise(x * .75 + seed * 3.1, y * .55, seed, 7) - .42) + free * r.uniform(-.10, .10)
            jx, jy = (r.uniform(-.28, .28), r.uniform(-.25, .25)) if 0 < i < len(X) - 1 and 0 < j < len(KNOT) - 1 and not lip else (0, 0); at[i, j] = (x + jx, y + jy, max(.22, min(1.75, d)) if not lip else max(.35, min(1.2, d)))
    V = np.array([at[i, j] for i in range(len(X)) for j in range(len(KNOT))]); k = len(KNOT); F_ = []
    for i in range(len(X) - 1):
        for j in range(k - 1):
            if not inside(i, j):
                a, b, c, d = i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1; F_ += [(a, b, c), (a, c, d)] if (i + j + seed) % 2 else [(a, b, d), (b, c, d)]
    s.mesh(V, F_, m, orient=False, crease=12); return lambda x, y: float(np.interp(y, KNOT, [np.interp(x, X, [at[i, j][2] for i in range(len(X))]) for j in range(k)]))


def crystals(s, spots, m='verd', n=5, seed=0):
    """Crystals: (where from, which way, how long, how thick), each a leaning prism with a point."""
    for k, (p, d, L, w) in enumerate(spots):
        p, d = np.array(p, float), np.array(d, float); d /= np.linalg.norm(d); t = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); t /= np.linalg.norm(t); b = np.cross(d, t); a0 = k * 1.3
        s.rings([[p + d * L * h + (t * math.cos(a0 + TAU * i / n) + b * math.sin(a0 + TAU * i / n)) * w * f for i in range(n)] for h, f in ((-.12, .72), (.62, 1.0), (1.0, .06))], m, crease=15)


def lantern(s, p, r=.20, m='glow'):
    """A miner's lamp: a tin cap with a ring, four bars, a flame that fills it."""
    x, y, z = p; s.rings([s.ring((x, y + h, z), w, w, 6) for h, w in ((.62, r * .30), (.42, r * 1.25), (.36, r * 1.25))], 'iron', cap1=False, crease=20); s.rings([s.ring((x, y + h, z), w, w, 6) for h, w in ((-.10, r * .9), (-.02, r * 1.2), (.04, r * 1.2))], 'iron', crease=20); s.rings([s.ring((x, y + h, z), w, w, 6) for h, w in ((.03, r * .75), (.18, r), (.37, r * .72))], m, cap0=False, cap1=False, crease=50); s.ringtube((x, y + .70, z), .09, .025, 'iron', n=6, k=3)


def log(s, a, b, r=.30, m='wood', n=7, cap=True):
    """A round timber, its cut ends pale, a little thinner at the top."""
    s.tube([a, b], [r, r * .92], m, n=n, cap0='plank' if cap else False, cap1='plank' if cap else False)


def wedge(s, p, w=.5, rot=(0, 0, 0)):
    s.box(p, (w, .14, .34), 'plank', rot=rot)


def pick(s, p, rot):
    with s.at(p, rot):
        s.tube([(0, 0, 0), (0, 1.25, 0)], .045, 'plank', n=5); s.tube([(-.42, 1.02, 0), (-.2, 1.17, 0), (0, 1.22, 0), (.2, 1.17, 0), (.42, 1.02, 0)], [.02, .055, .07, .055, .02], 'iron', n=4)


def ladder(s, a, b, w=.52, m='plank'):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); e = np.cross(d / L, (0, 0, 1)); e = np.array([1, 0, 0]) if np.linalg.norm(e) < .3 else e / np.linalg.norm(e)
    [s.tube([a + e * q * w / 2, b + e * q * w / 2], .055, m, n=4) for q in (-1, 1)]; [s.tube([a + d * t - e * w / 2, a + d * t + e * w / 2], .035, m, n=3) for t in np.arange(.45, L - .1, .5) / L]


def barrel(s, p, r=.34, h=.9, m='plank', rot=(0, 0, 0)):
    with s.at(p, rot):
        s.rings([s.ring((0, y, 0), w, w, 8) for w, y in ((r * .82, 0), (r, h * .5), (r * .82, h))], m, crease=30); [s.belt((0, y, 0), r * .92, r * .92, .07, .03, 'iron', n=8) for y in (h * .22, h * .78)]


# ------------------------------------------------------------------ the walls, a length at a time
@prop(F, 48, n=10, behind=WALL)
def Face(s, i):
    """8 m of the mine's wall, 10 high: 0 plain rock; 1 shored with timber, a lantern on it; 2 a side tunnel, its lamp still lit a good way in; 3 a seam of copper being followed, a ladder against it; 4 a stage half way up with somebody's dinner on it; 5 a geode the pick broke into;
    6 a chute from the level above, choked with ore; 7 the Corps' pipes and gauges; 8 plain rock, a ledge with glowing caps on it, and at its foot a door a hand high (knock back, says Cobb); 9 an old heading, boarded, propped and marked. @Rock, Deep; Ore, Crystal, Glow."""
    mats(s); r = np.random.default_rng(700 + i)
    if i == 0:
        z = rock(s, 0); crystals(s, [((x, y, z(x, y) - .1), (dx, .5, 1), L, .09) for x, y, dx, L in ((-2.2, 3.1, -.4, .55), (-1.9, 2.8, .3, .40), (2.4, 5.6, .5, .60), (2.1, 5.9, -.3, .45))], 'ore')
    elif i == 1:
        z = rock(s, 1, lumps=.6)
        for q in (-1, 1):
            log(s, (q * 2.6, -.1, 2.05), (q * 2.35, 6.4, 1.25), .27); s.box((q * 2.6, .07, 2.05), (.8, .16, .7), 'old')
        log(s, (-3.4, 6.55, 1.25), (3.4, 6.62, 1.25), .30); [wedge(s, (q * 2.36, 6.95, 1.2), .6, (0, 0, q * 8)) for q in (-1, 1)]
        for k in range(6):
            y = 1.1 + .95 * k; s.box((.08 * math.sin(k * 3), y, 1.52 - .07 * k), (5.6 - .3 * (k % 2), .52, .10), 'plank' if k % 2 else 'old', rot=(5, 0, 2.2 * math.sin(k * 5)))
        s.tube([(0, 6.5, 1.55), (0, 6.35, 1.75)], .05, 'iron', n=4); lantern(s, (0, 5.55, 1.80), .24); s.tube([(0, 6.36, 1.78), (0, 6.24, 1.80)], .02, 'iron', n=3); pick(s, (2.0, 0, 2.15), (-14, 20, 10))
    elif i == 2:
        z = rock(s, 2, holes=[(-1.75, 1.75, 3)]); A = [(-1.75, 0), (-1.75, 3.1), (-1.0, 4.4), (1.0, 4.4), (1.75, 3.1), (1.75, 0)]; B = [(-1.5, 0), (-1.55, 2.6), (-.9, 3.7), (.8, 3.8), (1.5, 2.8), (1.45, 0)]
        s.mesh(np.array([(-1.75, 3.1, .7), (-1.75, 4.4, .9), (-1.0, 4.4, .9)]), [(0, 2, 1)], 'trock', orient=False); s.mesh(np.array([(1.75, 3.1, .7), (1.75, 4.4, .9), (1.0, 4.4, .9)]), [(0, 1, 2)], 'trock', orient=False)
        lining(s, [[(x, y, .75) for x, y in A], [(x + .1, y, -1.4) for x, y in B], [(x * .85 + .5, y * .9, -3.6) for x, y in B]], 'tdeep', lambda p: (0, 1.8, p[2])); s.mesh(np.array([(x * .85 + .5, y * .9, -3.58) for x, y in B]), [tuple(range(6))[::-1]], 'void', orient=False); quad(s, (-1.75, .02, 1.3), (1.75, .02, 1.3), (1.75, .02, -3.6), (-1.75, .02, -3.6), 'tdeep')
        for z0, f in ((1.15, 1.0), (-1.7, .88)):
            [log(s, (q * 1.62 * f, 0, z0), (q * 1.42 * f, 3.75 * f, z0), .22 * f) for q in (-1, 1)]; log(s, (-1.95 * f, 3.9 * f, z0), (1.95 * f, 3.95 * f, z0), .24 * f)
        [s.box((x * 1.0, .06, z_), (1.7, .05, .22), 'old') for x, z_ in ((0, 1.7), (.0, .9), (.02, .1), (.06, -.7), (.12, -1.5))]; [s.tube([(q * .55, .085, 2.1), (q * .55 + .02, .085, -.4), (q * .5 + .25, .085, -3.4)], .035, 'rail', n=4) for q in (-1, 1)]; lantern(s, (.1, 2.75, -1.7), .20); s.tube([(.1, 3.4, -1.7), (.1, 3.5, -1.7)], .02, 'iron', n=3); s.box((0, 4.75, 1.45), (1.9, .62, .08), 'plank', rot=(-6, 0, 3)); [s.box((x, 4.75, 1.50), (.10, .34, .03), 'old', rot=(-6, 0, a)) for x, a in ((-.5, 0), (-.2, 0), (.1, 0), (.42, 28))]
    elif i == 3:
        z = rock(s, 3); L = [(-3.3, 1.6), (-2.2, 2.5), (-1.2, 2.9), (.0, 4.3), (1.0, 5.0), (1.9, 6.4), (3.1, 7.3)]
        for (x0, y0), (x1, y1) in zip(L[:-1], L[1:]):       # the seam: a gutter hacked out along it, ore standing in it
            for t in (.15, .5, .85):
                x, y = lerp(x0, x1, t), lerp(y0, y1, t); k = r.uniform(.35, .75); crystals(s, [((x + r.uniform(-.15, .15), y + r.uniform(-.2, .2), z(x, y) - .12), (r.uniform(-.6, .6), r.uniform(-.2, .7), 1), k, .10 + .10 * r.random())], 'ore' if r.random() < .8 else 'verd')
            a, b = vec(x0, y0, z(x0, y0) + .04), vec(x1, y1, z(x1, y1) + .04); up = vec(0, .30, 0); s.mesh(np.array([a - up, b - up, b + up * .8, a + up]), [(0, 1, 2, 3)], 'cu', orient=False)
        ladder(s, (1.0, 0, 2.25), (.75, 6.2, z(.8, 6) + .12)); s.tube([(2.2, 7.6, z(2.2, 7.6)), (2.5, 7.7, 1.9)], .05, 'iron', n=4); lantern(s, (2.5, 6.9, 1.9), .20); pick(s, (-2.6, 0, 1.75), (-10, -30, -12)); s.rings([s.ring((-1.9, y, 1.9), w, w, 8) for w, y in ((.24, .02), (.33, .5))], 'iron', cap1='ore', crease=30)
    elif i == 4:
        z = rock(s, 4, lumps=.7)
        for x in (-2.7, 0, 2.7):
            log(s, (x, 4.35, .3), (x, 4.42, 2.25), .16); log(s, (x, 2.4, .6), (x, 4.3, 2.0), .13)
        [s.box((.05 * math.sin(k * 7), 4.62, .95 + .42 * k), (6.4 - .4 * (k % 2), .10, .38), 'plank' if k % 3 else 'old', rot=(0, 1.5 * math.sin(k * 4), 0)) for k in range(4)]; ladder(s, (-3.2, 0, 2.35), (-3.1, 5.4, 2.2)); [log(s, (x, 4.6, 2.22), (x, 5.6, 2.22), .07, n=5) for x in (-2.4, .1, 2.8)]; s.tube([(-2.4, 5.45, 2.22), (.1, 5.35, 2.24), (2.8, 5.5, 2.22)], .035, 'rope', n=4)
        s.box((1.6, 4.95, 1.4), (.9, .55, .7), 'plank', rot=(0, 12, 0)); s.box((1.5, 5.26, 1.4), (.55, .06, .4), 'red', rot=(0, 20, 0)); s.rings([s.ring((1.75, y, 1.45), w, w, 6) for w, y in ((.07, 5.28), (.09, 5.5))], 'iron', crease=20); s.box((.5, 4.86, 1.5), (.6, .36, .5), 'old', rot=(0, -20, 0)); lantern(s, (.5, 5.05, 1.5), .19); s.tube([(-1.4, 4.67, 2.2), (-1.4, 1.6, 2.2)], .03, 'rope', n=3); s.rings([s.ring((-1.4, y, 2.2), w, w, 8) for w, y in ((.22, .95), (.31, 1.5))], 'iron', cap1='ore', crease=30); barrel(s, (2.9, 0, 1.9), .38, 1.0); s.blob((2.1, .28, 1.85), (.42, .30, .36), 'sack', n=7, k=4)
    elif i == 5:
        z = rock(s, 5, holes=[(-1.6, 1.6, 4, 2)]); O = [(1.6 * math.cos(a), 4.5 + 2.1 * math.sin(a)) for a in np.arange(10) * TAU / 10 + .3]; R_ = [[(x * f, 4.5 + (y - 4.5) * f, zz) for x, y in O] for f, zz in ((1.12, 1.0), (.98, .2), (.72, -.9), (.30, -1.5))]
        lining(s, R_, 'verd', lambda p: (0, 4.5, 2.0), closed=True, crease=10); s.mesh(np.array(R_[-1]), [tuple(range(10))], 'verd', orient=False)
        for k in range(12):
            a = TAU * k / 12 + r.uniform(-.2, .2); f = r.uniform(.70, 1.0); p = (1.5 * f * math.cos(a), 4.5 + 1.95 * f * math.sin(a), .6 - 1.2 * (1 - f)); crystals(s, [(p, (-math.cos(a) * .8, -math.sin(a) * .8, .9), r.uniform(.5, 1.15), r.uniform(.10, .19))], 'verd')
        for k in range(10):                     # the rind it broke through
            a0, a1 = TAU * k / 10 + .3, TAU * (k + 1) / 10 + .3; P = lambda a, f, zz: (1.6 * f * math.cos(a), 4.5 + 2.1 * f * math.sin(a), zz); s.mesh(np.array([P(a0, 1.10, 1.02), P(a1, 1.10, 1.02), P(a1, 1.42 + .12 * math.sin(k * 5), .75), P(a0, 1.42 + .12 * math.sin((k - 1) * 5), .75)]), [(0, 3, 2, 1)], 'pale', orient=False)
        [crystals(s, [((x, .05, zz), (dx, 1, .2), L, .13)], 'verd') for x, zz, dx, L in ((-1.2, 1.9, -.3, .5), (-.9, 2.0, .2, .8), (1.3, 1.85, .3, .6))]; [s.box((x, .2, zz), (w, w * .6, w * .8), 'pale', rot=(10, a, 14)) for x, zz, w, a in ((.4, 2.0, .6, 20), (-2.0, 1.8, .5, 60), (.9, 2.1, .35, 10))]
    elif i == 6:
        z = rock(s, 6, lumps=.6); [log(s, (q * 1.35, 0, 1.95), (q * 1.25, 5.2, 1.75), .22) for q in (-1, 1)]; log(s, (-1.8, 5.3, 1.75), (1.8, 5.3, 1.75), .24)
        for q in (-1, 1):
            s.mesh(np.array([(q * 1.05, 9.8, .5), (q * 1.05, 9.8, 1.3), (q * .95, 3.1, 2.25), (q * .95, 2.4, 1.6), (q * 1.05, 5.0, .7)]), [(0, 1, 2, 3, 4) if q > 0 else (4, 3, 2, 1, 0)], 'plank', orient=False); s.mesh(np.array([(q * .97, 9.8, .5), (q * .97, 9.8, 1.3), (q * .87, 3.1, 2.25), (q * .87, 2.4, 1.6), (q * .97, 5.0, .7)]), [(4, 3, 2, 1, 0) if q > 0 else (0, 1, 2, 3, 4)], 'old', orient=False)
        quad(s, (-1.0, 9.6, .75), (-.9, 2.6, 1.72), (.9, 2.6, 1.72), (1.0, 9.6, .75), 'old'); s.box((0, 2.95, 2.0), (1.9, .9, .10), 'iron', rot=(-52, 0, 0))
        for k in range(17):                     # what's stuck in it
            t = r.random(); x = r.uniform(-.65, .65); y = lerp(3.2, 9.0, t); c = (x, y, lerp(1.95, 1.0, t)); w = r.uniform(.30, .55); (s.box(c, (w, w * .8, w * .8), 'grit', rot=(r.uniform(0, 90), r.uniform(0, 90), 20)) if k % 3 else crystals(s, [((x, y, c[2] - .1), (r.uniform(-.5, .5), .3, 1), w, .13)], 'ore'))
        [s.box((x, .18, zz), (w, w * .7, w * .8), 'grit', rot=(10, a, 14)) for x, zz, w, a in ((-.5, 1.9, .55, 20), (.3, 2.05, .42, 60), (.8, 1.8, .36, 10))]; crystals(s, [((.0, .05, 2.05), (.2, 1, .3), .4, .13)], 'ore')
    elif i == 7:
        z = rock(s, 7, lumps=.5)
        for x, w, m in ((-2.3, .30, 'cu'), (-1.45, .22, 'patina')):
            s.tube(bend([(x, -.1, 1.75), (x, 7.0, 1.65), (x + .1, 8.4, 1.5), (x + .3, 10.0, .9)], 4), w, m, n=8); [s.belt((x, y, 1.70), w * 1.05, w * 1.05, .20, .07, 'iron', n=8) for y in (.6, 3.2, 5.8)]
        s.tube([(-1.45, 3.9, 1.68), (2.5, 3.9, 1.72), (2.5, 1.0, 1.75)], .16, 'cu', n=7); s.rings([s.ring((2.5, y, 1.75), w, w, 9) for w, y in ((.55, 0), (.62, .15), (.62, 1.0), (.40, 1.25))], 'iron', crease=30); s.ringtube((.4, 3.9, 2.02), .36, .05, 'rust', n=10, k=4); [s.tube([(.4 - .34 * math.cos(a), 3.9 - .34 * math.sin(a), 2.02), (.4 + .34 * math.cos(a), 3.9 + .34 * math.sin(a), 2.02)], .03, 'rust', n=3) for a in (.4, 1.45, 2.5)]
        for x, y, w in ((1.35, 5.3, .42), (2.35, 5.0, .32)):
            with s.at((x, y, 1.75), (90, 0, 0)):
                s.rings([s.ring((0, h, 0), q, q, 10) for q, h in ((w, -.35), (w, .08), (w * .86, .12))], 'brass', cap1='pale', crease=30)
            s.box((x + w * .2, y + w * .22, 1.90), (.05, w * .85, .03), 'red', rot=(0, 0, -42)); s.tube([(x, y - w, 1.7), (x, 3.95, 1.7)], .05, 'cu', n=5)
        s.box((.35, 6.9, 1.55), (1.9, 1.0, .12), 'iron', rot=(-3, 0, 2)); [s.box((.35 + x, 6.9, 1.63), (w, .10, .02), 'red', rot=(-3, 0, a)) for x, w, a in ((-.4, .6, 45), (-.4, .6, -45), (.45, .7, 0))]; s.spike((2.5, 1.2, 1.75), (2.5, 1.75, 1.75), .10, 'brass', n=6, steps=2)
    elif i == 8:
        z = rock(s, 8); s.mesh(np.array([(-3.0, 3.6, .9), (-2.2, 3.5, 1.9), (-.4, 3.55, 2.05), (.9, 3.65, 1.7), (1.4, 3.7, .9), (.6, 3.0, .8), (-2.4, 2.9, .8)]), [(0, 1, 2, 3, 4), (1, 0, 6), (2, 1, 6, 5), (3, 2, 5), (4, 3, 5)], 'trock', orient=False, crease=10)
        for x, zz, h, w in ((-2.1, 1.45, .55, .36), (-1.65, 1.65, .85, .46), (-1.1, 1.5, .42, .30), (-.3, 1.7, .62, .40), (.3, 1.5, .36, .26)):       # caps that glow
            s.tube([(x, 3.5, zz), (x + .05, 3.55 + h, zz + .05)], [.09, .06], 'pale', n=5); s.rings([s.ring((x + .05, 3.55 + h + y, zz + .05), q * w, q * w, 7) for q, y in ((1.0, -.10), (.86, .10), (.40, .24))], 'verd', cap0='pale', crease=40)
        s.box((2.35, .42, 1.62), (.62, .86, .16), 'old'); s.rings([[(2.35 + x, y, zz) for x, y in ((-.24, .02), (.24, .02), (.24, .52), (.13, .70), (-.13, .70), (-.24, .52))] for zz in (1.66, 1.74)], 'red', crease=20); s.blob((2.50, .36, 1.76), .035, 'brass', n=5, k=3); s.blob((2.35, .56, 1.75), (.07, .07, .02), 'glow', n=6, k=3); lantern(s, (2.86, .52, 1.80), .07); s.box((2.35, .92, 1.70), (.80, .10, .30), 'plank', rot=(8, 0, 0)); s.box((2.35, .04, 1.95), (.40, .05, .26), 'sack')
    else:
        z = rock(s, 9, holes=[(-1.75, 1.75, 3)]); quad(s, (-1.75, 0, .4), (1.75, 0, .4), (1.75, 4.4, .4), (-1.75, 4.4, .4), 'void'); [quad(s, *(((q * 1.75, 0, .4), (q * 1.75, 0, 1.2), (q * 1.75, 4.4, .95), (q * 1.75, 4.4, .4)) if q > 0 else ((q * 1.75, 0, 1.2), (q * 1.75, 0, .4), (q * 1.75, 4.4, .4), (q * 1.75, 4.4, .95))), 'tdeep') for q in (-1, 1)]
        for k, (y, a, w) in enumerate(((.7, 5, 4.2), (1.65, -8, 4.3), (2.6, 4, 4.0), (3.5, -3, 4.2))):
            s.box((.1 * math.sin(k * 4), y, 1.42), (w, .42, .10), 'plank' if k % 2 else 'old', rot=(0, 0, a))
        log(s, (-2.0, 0, 1.75), (-1.9, 4.7, 1.35), .24); log(s, (2.0, 0, 1.75), (1.9, 4.6, 1.35), .24); log(s, (-2.4, 4.85, 1.35), (2.4, 4.7, 1.35), .26); log(s, (1.2, 0, 2.25), (-.6, 4.4, 1.6), .15); s.box((-.7, 2.15, 1.56), (1.25, .95, .06), 'pale', rot=(0, 0, 6)); [s.box((-.7 + dx, 2.15 + dy, 1.60), (w, .09, .02), 'red', rot=(0, 0, a)) for dx, dy, w, a in ((0, 0, .8, 50), (0, 0, .8, -40))]; [s.blob((x, 3.0, .5), (.09, .06, .03), 'glow', n=6, k=3) for x in (.35, .75)]


@prop(F, 48, n=2)
def Buttress(s, i):
    """Where two walls make a corner outwards: a pier of rock with a timber crib round it (0), or a leaning stack of slabs (1). 3.6 across, 10 high (stretched to the roof). @Rock."""
    mats(s); r = np.random.default_rng(720 + i); n = 9
    R_ = [[((w + r.uniform(-.16, .16)) * math.cos(TAU * k / n) + dx, y + (r.uniform(-.2, .2) if 0 < j < 6 else 0), (w + r.uniform(-.16, .16)) * math.sin(TAU * k / n) + dz) for k in range(n)] for j, (y, w, dx, dz) in enumerate(((0, 1.95, 0, 0), (1.0, 1.7, 0, .05), (2.6, 1.35, .05, 0), (4.4, 1.55, 0, 0), (6.4, 1.25, -.05, 0), (8.4, 1.45, 0, .05), (10, 1.6, 0, 0)))]
    s.rings(R_, 'trock', cap0=False, cap1=False, crease=12)
    if i == 0:
        for k in range(5):
            y = .35 + .62 * k; [log(s, *(((-2.1, y, q * 1.75), (2.1, y, q * 1.75)) if k % 2 == 0 else ((q * 1.75, y, -2.1), (q * 1.75, y, 2.1))), .24, n=6) for q in (-1, 1)]
        lantern(s, (1.75, 3.35, 1.75), .20)
    else:
        for y, a, w in ((.35, 10, 4.0), (1.0, 40, 3.5), (3.4, 15, 3.1), (4.3, 60, 3.4)):
            s.box((0, y, 0), (w, .55, w * .92), 'trock', rot=(4, a, -5))
        crystals(s, [((1.4, 1.3, 1.2), (.8, .8, .7), .9, .16), ((1.55, 1.2, .8), (1, .4, .2), .7, .13), ((1.1, 1.3, 1.5), (.3, .9, .8), .6, .12)], 'verd')


# ------------------------------------------------------------------ timber across the galleries
def lamps(s, spots, y, drop=1.6):
    for x in spots:
        s.tube([(x, y, 0), (x, y - drop + .75, 0)], .03, 'iron', n=3); lantern(s, (x, y - drop, 0), .30)


@prop(F, 48, n=3)
def Set(s, i):
    """A timber set across a gallery: 0 one cell wide, 1 three, 2 five (with two posts inside it, 12 m out); the end posts stand 1.8 m off the walls and the cap runs on into the rock. Its cap is 10.9 m up; what's over it props the roof. Its span runs along x. Glow."""
    mats(s); H = (2.45, 10.2, 18.2)[i]; y = 11.0; r = np.random.default_rng(740 + i); posts = [-H, H] + ([-12.0, 12.0] if i == 2 else [])
    for x in posts:
        log(s, (x + (.12 if x < 0 else -.12), -.1, 0), (x, y - .3, 0), .46 if i else .36, n=8); s.box((x, .12, 0), (1.5, .26, 1.3), 'old', rot=(0, 5, 0)); s.belt((x, 2.2, 0), .46, .46, .22, .06, 'iron', n=8); s.box((x, y - .42, 0), (1.5 if i else 1.0, .34, .95), 'beam')
        for q in ((1,) if x == -H else (-1,) if x == H else (-1, 1)):      # knees
            L = 2.4 if i else 1.5; log(s, (x + q * .3, y - L - .5, 0), (x + q * L, y - .45, 0), .24, n=6)
    log(s, (-H - 1.8, y, 0), (.4, y + .04, 0), .40 if i else .32, n=8); log(s, (-.5, y - .02, .12), (H + 1.8, y + .02, .12), .40 if i else .32, n=8); [s.box((x, y, .06), (.18, .98, 1.02), 'iron') for x in (-.4, .4)]
    if i:                                       # a truss over it, and props to the roof
        bays = [(-H, H)] if i == 1 else [(-H, -12.0), (-12.0, 12.0), (12.0, H)]
        for a, b in bays:
            w = b - a; m = (a + b) / 2; up = 3.1 if w > 12 else 1.5; log(s, (m, y + .3, 0), (m, y + up, 0), .26, n=6); [log(s, (e, y + .3, 0), (m, y + up - .15, 0), .26, n=6) for e in (a + .8, b - .8)]
            if w > 12:
                [log(s, (m + q * w * .25, y + .3, 0), (m + q * w * .25, y + up * .5, 0), .20, n=6) for q in (-1, 1)]; [log(s, (m, y + .5, 0), (m + q * w * .25, y + up * .5, 0), .16, n=5) for q in (-1, 1)]
        [log(s, (x, y + .2, 0), (x + r.uniform(-.4, .4), y + 5.5, r.uniform(-.3, .3)), .20, n=5) for x in np.linspace(-H + 1.0, H - 1.0, 5 if i == 1 else 9)]
    else:
        [s.box((x, y + .42, .05 * math.sin(x * 5)), (.62, .12, 2.6), 'plank' if k % 2 else 'old', rot=(0, 3 * math.sin(k * 3), 0)) for k, x in enumerate(np.linspace(-3.2, 3.2, 9))]
    lamps(s, (0,) if i == 0 else (-7.0, 0, 7.0) if i == 1 else (-15.6, -6.0, 0, 6.0, 15.6), y - .3, 1.9)
    if i:
        s.tube(bend([(-H + 2, y - .4, .3), (-H * .5, y - 1.6, .35), (0, y - .5, .3), (H * .5, y - 1.7, .35), (H - 2, y - .4, .3)], 9), .06, 'rope', n=4)


# ------------------------------------------------------------------ what hangs from the roof and stands on the floor
@prop(F, 48, n=4, ground=None)
def Tite(s, i):
    """Stone hanging from the roof (y 0 is the roof; it reaches 3.4 down): 0 one great one and its children, 1 a curtain of it, 2 crystals, 3 roots that came through from the mesa. @Rock; Crystal."""
    mats(s); r = np.random.default_rng(760 + i)
    def one(x, z, L, w):
        n = 7; s.rings([[(x + q * w * (1 + .16 * math.sin(k * 2.3 + x)) * math.cos(TAU * k / n) + dx, y, z + q * w * math.sin(TAU * k / n)) for k in range(n)] for q, y, dx in ((1.25, .8, 0), (1.0, -L * .12, 0), (.62, -L * .35, .04), (.42, -L * .62, .02), (.03, -L, .06))], 'trock', cap0=False, crease=14)
    if i == 0:
        one(0, 0, 3.3, 1.0); one(1.5, .5, 1.9, .6); one(-1.2, .9, 1.5, .5); one(-.6, -1.3, 2.2, .6); one(1.1, -1.2, 1.0, .4)
    elif i == 1:
        x = np.linspace(-3.2, 3.2, 12); d = lambda k: .5 * math.sin(k * 1.1); L = [1.2 + 1.7 * abs(math.sin(k * 1.9)) + .4 * r.random() for k in range(12)]
        for a in range(11):
            for q in (-1, 1):
                P = [(x[a], .6, d(a) + q * .30), (x[a + 1], .6, d(a + 1) + q * .30), (x[a + 1], -L[a + 1], d(a + 1) + q * .04), (x[a], -L[a], d(a) + q * .04)]; quad(s, *(P[::-1] if q > 0 else P), 'trock')
        [one(xx, zz, l, .4) for xx, zz, l in ((-2.6, 1.1, 1.4), (2.2, -1.2, 1.8), (.4, 1.3, 1.1))]
    elif i == 2:
        s.blob((0, .5, 0), (1.7, .9, 1.5), 'trock', n=8, k=4); [crystals(s, [((1.1 * math.cos(a) * f, .1, 1.0 * math.sin(a) * f), (.7 * math.cos(a) * f, -1, .7 * math.sin(a) * f), r.uniform(1.1, 2.7) * (1.2 - .5 * f), r.uniform(.16, .30))], 'verd' if k % 4 else 'ore', n=6) for k, (a, f) in enumerate([(r.uniform(0, TAU), r.uniform(.1, 1)) for _ in range(9)])]
    else:
        for k in range(7):
            a = r.uniform(0, TAU); q = r.uniform(.1, 1.5); L = r.uniform(1.6, 3.4); x, z = q * math.cos(a), q * math.sin(a); s.tube(bend([(x * .5, .8, z * .5), (x, -L * .2, z), (x + .3 * math.sin(k * 3), -L * .6, z + .3 * math.cos(k * 5)), (x + .1 * math.sin(k), -L, z + .2)], 5), [.20, .17, .13, .09, .05, .015], 'bark', n=5)
        s.blob((0, .55, 0), (1.5, .7, 1.4), 'trock', n=8, k=4)


@prop(F, 48, n=3)
def Mite(s, i):
    """Stone standing on the floor by a wall, up to 3.2 m: 0 a family of them, 1 a pair grown together, a lamp left on one, 2 crystals through the floor. 2.2 across. @Rock; Crystal, Glow."""
    mats(s); r = np.random.default_rng(780 + i)
    def one(x, z, L, w):
        n = 7; s.rings([[(x + q * w * (1 + .14 * math.sin(k * 2.3 + x)) * math.cos(TAU * k / n), y, z + q * w * math.sin(TAU * k / n)) for k in range(n)] for q, y in ((1.5, -.05), (1.0, L * .12), (.70, L * .40), (.46, L * .70), (.10, L))], 'trock', cap0=False, crease=14)
    if i == 0:
        one(0, 0, 3.1, .62); one(-.75, .3, 1.7, .40); one(.7, .35, 1.2, .36); one(.35, -.6, 2.1, .42)
    elif i == 1:
        one(-.35, 0, 2.7, .66); one(.55, .15, 1.45, .62); lantern(s, (.55, 1.46, .15), .19); s.blob((-.8, .3, .7), (.4, .34, .36), 'sack', n=7, k=4)
    else:
        s.blob((0, .05, 0), (1.15, .42, 1.0), 'trock', n=8, k=4); crystals(s, [((q * math.cos(a), .15, q * math.sin(a)), (.65 * q * math.cos(a), 1, .65 * q * math.sin(a)), L, w) for q, a, L, w in ((0, 0, 2.5, .30), (.45, .5, 1.8, .24), (.5, 1.9, 1.3, .20), (.55, 3.2, 1.9, .22), (.5, 4.4, 1.1, .18), (.8, 5.4, .8, .16))], 'verd', n=6)


@prop(F, 48, n=3)
def Heap(s, i):
    """Things in corners, 2.4 across: 0 ore tipped out in a heap, a shovel in it; 1 powder kegs, a coil of fuse and a plunger; 2 sacks, a water butt, a helmet, a canary's cage. Ore, Glow."""
    mats(s); r = np.random.default_rng(790 + i)
    if i == 0:
        s.rings([[((w + r.uniform(-.12, .12)) * math.cos(TAU * k / 9), y + r.uniform(-.06, .06), (w + r.uniform(-.12, .12)) * math.sin(TAU * k / 9)) for k in range(9)] for w, y in ((1.25, 0), (.95, .42), (.55, .85), (.12, 1.15))], 'grit', cap0=False, crease=12)
        [crystals(s, [((q * math.cos(a), 1.05 * (1 - q / 1.3), q * math.sin(a)), (math.cos(a) + r.uniform(-.4, .4), .9, math.sin(a)), r.uniform(.25, .5), .12)], 'ore' if k % 3 else 'verd') for k, (q, a) in enumerate([(r.uniform(.2, 1.0), r.uniform(0, TAU)) for _ in range(9)])]; s.tube([(.5, .55, .55), (1.05, 1.75, .95)], .045, 'plank', n=5); s.box((.38, .35, .45), (.34, .06, .46), 'iron', rot=(35, 30, 20))
    elif i == 1:
        for x, z, y in ((-.6, .1, 0), (.15, -.45, 0), (.1, .45, 0), (-.2, 0, .82)):
            barrel(s, (x, y, z), .36, .82, 'plank'); s.box((x, y + .42, z + .33), (.34, .34, .04), 'red')
        s.box((.95, .28, .55), (.5, .56, .4), 'old'); s.tube([(.95, .5, .55), (.95, .95, .55)], .03, 'iron', n=4); s.tube([(.68, .95, .55), (1.22, .95, .55)], .045, 'plank', n=5); [s.ringtube((.75, .05 + .08 * k, -.75), .30 - .02 * k, .05, 'rope', n=9, k=4, rot=(90, 0, 0)) for k in range(3)]; s.tube([(.95, .1, .75), (.6, .04, 1.0), (.1, .04, .85)], .025, 'rope', n=3)
    else:
        [s.blob(p, (.44, .30, .36), 'sack', n=7, k=4) for p in ((-.6, .28, .3), (.1, .28, .55), (-.3, .74, .4), (-.75, .28, -.4))]; (s.rings([s.ring((.75, y, -.25), w, w, 9) for w, y in ((.42, 0), (.48, .5), (.44, 1.0))], 'plank', cap1='void', crease=30), [s.belt((.75, y, -.25), .46, .46, .07, .03, 'iron', n=9) for y in (.22, .8)])
        s.blob((-.28, 1.08, .42), (.26, .20, .28), 'brass', n=8, k=4); s.box((-.28, 1.10, .66), (.12, .12, .08), 'glow'); s.tube([(.1, 0, -.75), (.1, 2.1, -.7)], .05, 'wood', n=5); s.tube([(.1, 2.05, -.7), (.55, 2.05, -.55)], .035, 'iron', n=4); s.ringtube((.55, 1.95, -.55), .06, .02, 'iron', n=6, k=3); [s.tube([(.55 + .2 * math.cos(a), 1.35, -.55 + .2 * math.sin(a)), (.55 + .2 * math.cos(a), 1.72, -.55 + .2 * math.sin(a)), (.55, 1.9, -.55)], .015, 'brass', n=3) for a in np.arange(6) * TAU / 6]; s.belt((.55, 1.36, -.55), .2, .2, .05, .02, 'brass', n=8); s.blob((.55, 1.50, -.55), (.07, .08, .10), 'glow', n=6, k=4)
