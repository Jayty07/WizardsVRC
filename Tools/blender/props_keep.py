"""The Hollow Keep (family Keep): World 1's dungeon, a king's castle with its roofs gone, nobody in its armour, and violet light where somebody ought to be.

Its walls come in lengths of 8 m (a cell of the map), stood on the line z = 0 and carved to +z, in storeys: a Foot (0 to 9 m), a Rise (3 m, stretched to fit) and a Crown whose
foot is the wall's top. Turrets, arches across the passages and the throne's apse are set pieces; the rest stands or hangs along the walls and never reaches further than 2.4 m out.
WizardsVRCSceneBuilder.DungeonArt.Keep.cs lays it all out. Metres, y up, +z forward."""
import math

import numpy as np

from land import noise
from props import prop
from props_bigdig import lining
from props_town import beam, quad
from psxkit.paint import C
from psxkit.sculpt import bend, lerp, vec

F = 'Keep'
TAU = math.tau
WALL = [((-20, -20, -9), (20, 60, -.02))]        # what stands against a wall has the wall behind it


def mats(s, step=2.6):
    for n in ('Stone', 'Dark', 'Slate'):
        s.paint('t' + n.lower(), 'tile', C(1, 1, 1), slot='@' + n)
    s.paint('iron', 'metal', C(.26, .24, .33)); s.paint('gold', 'metal', C(.82, .64, .28)); s.paint('old', 'metal', C(.50, .42, .34)); s.paint('wood', 'wood', C(.34, .25, .22), grain='y'); s.paint('plank', 'wood', C(.42, .31, .26), grain='x')
    s.paint('king', 'stone', C(.56, .52, .64), crack=3.0); s.paint('kingd', 'stone', C(.38, .34, .46), crack=3.0); s.paint('bone', 'plain', C(.82, .77, .72), brush=.4); s.paint('void', 'plain', C(.055, .035, .09)); s.paint('vine', 'plain', C(.30, .25, .34), brush=.5); s.paint('leaf', 'plain', C(.44, .28, .50), brush=.6)
    s.paint('cloth', 'cloth', C(.95, .95, .95), folds=3, slot='Cloth'); s.paint('clothd', 'cloth', C(.66, .66, .66), folds=3, slot='Cloth'); s.paint('wax', 'plain', C(.86, .80, .74), brush=.3); s.paint('page', 'plain', C(.80, .74, .64), brush=.3); s.paint('book', 'plain', C(.48, .24, .34), brush=.3); s.paint('book2', 'plain', C(.24, .32, .46), brush=.3)
    s.paint('glow', 'glow', C(1, 1, 1), slot='Glow', cool=C(.72, .52, .86)); s.paint('pane', 'glow', C(1, 1, 1), slot='Pane', cool=C(.62, .44, .74)); s.step = step


# ------------------------------------------------------------------ masonry
def face(s, y0, y1, z, m='tstone', x0=-4.0, x1=4.0, nx=4, ny=2, seed=0, warp=.05):
    """A stretch of wall, not quite flat: it has stood a long time."""
    P = lambda i, j: (lerp(x0, x1, i / nx), lerp(y0, y1, j / ny), z + (warp * 2 * (noise(i * 1.3 + seed, j * 1.7, 3.1, seed) - .5) if 0 < i < nx and 0 < j < ny else 0)); V = np.array([P(i, j) for i in range(nx + 1) for j in range(ny + 1)]); k = ny + 1
    s.mesh(V, [(i * k + j, i * k + k + j, i * k + k + j + 1, i * k + j + 1) for i in range(nx) for j in range(ny)], m, orient=False)


def moulding(s, prof, m='tdark', x0=-4.0, x1=4.0, n=1):
    """A course of carved stone along a wall: prof is (how far out, how high), from the bottom."""
    for k in range(n):
        a, b = lerp(x0, x1, k / n), lerp(x0, x1, (k + 1) / n)
        for (z0, y0), (z1, y1) in zip(prof[:-1], prof[1:]):
            quad(s, (a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1), m)


def ashlar(s, spots, z, m='tstone', r=None):
    """Blocks that stand proud of the wall: (x, y, w, h, how far out)."""
    for x, y, w, h, d in spots:
        s.rings([[(x + a * w / 2 * f, y + b * h / 2 * f, z + e) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for e, f in ((-.02, 1.0), (d * .8, 1.0), (d, .90))], m, cap0=False, crease=20)


def foot(s, seed, stones=9, clear=()):
    """What every length of wall has: a battered plinth, the wall over it, two courses, half a buttress at each end, blocks standing proud. (clear: x0, y0, x1, y1 to keep the blocks off.)"""
    r = np.random.default_rng(900 + seed); moulding(s, ((1.05, 0), (.95, .55), (.62, 1.75), (.62, 1.95), (.74, 2.05), (.74, 2.35), (.52, 2.55), (.34, 2.6)), n=2); face(s, 2.6, 8.55, .34, ny=3, seed=seed); moulding(s, ((.34, 8.45), (.60, 8.68), (.60, 8.95), (.34, 9.05)), n=1)
    for q in (-1, 1):
        prof = ((0, .62, 1.62), (2.5, .58, 1.42), (2.9, .54, 1.12), (5.9, .50, 1.00), (6.6, .47, .62), (7.7, .44, .56), (8.4, .36, .30))
        for (y0, w0, d0), (y1, w1, d1) in zip(prof[:-1], prof[1:]):
            A = lambda y, w, d: ((q * 4.0, y, d), (q * (4.0 - w), y, d), (q * (4.0 - w), y, .30)); a, b = A(y0, w0, d0), A(y1, w1, d1); m = 'tdark' if y0 in (0, 2.5, 5.9) and y1 - y0 < .8 or y0 == 0 else 'tstone'
            [quad(s, *((a[k], a[k + 1], b[k + 1], b[k]) if q < 0 else (a[k + 1], a[k], b[k], b[k + 1])), m) for k in range(2)]
    n = 0
    for _ in range(60):
        if n >= stones:
            break
        row = r.integers(0, 14); x, y, w, h = round(r.uniform(-3.0, 3.0), 2), 2.95 + row * .40, r.uniform(.55, 1.15), .36
        if any(x0 - w / 2 < x < x1 + w / 2 and y0 - .3 < y < y1 + .3 for x0, y0, x1, y1 in clear) or y > 8.2:
            continue
        ashlar(s, [(x, y, w, h, r.uniform(.05, .15))], .34, 'tdark' if n % 3 == 0 else 'tstone'); n += 1


def arch(w, h, n=6, x=0.0, y=0.0):
    """A pointed opening's outline, foot to foot over the top: w wide, h to the point, springing where its arcs do."""
    hw = w / 2; rise = min(1.15 * hw * 1.25, h * .6); sp = h - rise; cx = (rise * rise - hw * hw) / (2 * hw); R = cx + hw; a1 = math.atan2(rise, cx); L = [(-hw + R - R * math.cos(a1 * k / n), sp + R * math.sin(a1 * k / n)) for k in range(n + 1)]
    return [(x + a, y + b) for a, b in [(-hw, 0)] + L + [(-a, b) for a, b in L[-2::-1]] + [(hw, 0)]]


def rim(s, P, w, d, m, z, closed=False):
    """A raised border round an outline on a wall: what stops the eye at an opening."""
    c = np.mean(P, axis=0); O = [np.array(p) + (np.array(p) - c) / max(.01, np.linalg.norm(np.array(p) - c)) * w for p in P]; k = len(P)
    for i in range(k if closed else k - 1):
        j = (i + 1) % k; a, b, oa, ob = P[i], P[j], O[i], O[j]; F_ = lambda p, zz: (p[0], p[1], zz)
        quads = ((F_(a, z + d), F_(b, z + d), F_(ob, z + d * .8), F_(oa, z + d * .8)), (F_(oa, z + d * .8), F_(ob, z + d * .8), F_(ob, z - .02), F_(oa, z - .02)), (F_(a, z - .02), F_(b, z - .02), F_(b, z + d), F_(a, z + d)))
        for n_, q in enumerate(quads):
            q = [np.array(v) for v in q]; nrm = np.cross(q[2] - q[0], q[3] - q[1]); want = vec(0, 0, 1) if n_ == 0 else (vec(*(np.array(oa) - c), 0) if n_ == 1 else vec(*(c - np.array(a)), 0)); s.mesh(np.array(q), [(0, 1, 2, 3) if np.dot(nrm, want) > 0 else (3, 2, 1, 0)], m, orient=False)


def pane(s, P, m, z):
    """A flat shape on a wall, facing out."""
    V = np.array([(x, y, z) for x, y in P]); a = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))); s.mesh(V, [tuple(range(len(P))) if a > 0 else tuple(range(len(P)))[::-1]], m, orient=False)


def lancet(s, x, y, w, h, z=.34, lit='pane', bars=True):
    """A tall pointed window: its carved border, its glass, and the lead in it."""
    P = arch(w, h, 5, x, y); pane(s, P, lit, z + .03); rim(s, P, .20, .20, 'tdark', z); s.rings([[(x + a * (w / 2 + q), y + b, z + e) for a, b, e in ((-1, -.26, 0), (1, -.26, 0), (1, -.26, .34), (-1, -.26, .34))] for q in (.34,)] + [[(x + a * (w / 2 + .30), y + .0, z + e) for a, e in ((-1, 0), (1, 0), (1, .26), (-1, .26))]], 'tstone', crease=20)
    if bars:
        beam(s, (x, y), (x, y + h * .92), .09, .07, 'iron', z + .02, ends=False); [beam(s, (x - w / 2, y + h * t), (x + w / 2, y + h * t), .07, .06, 'iron', z + .02, ends=False) for t in (.22, .44, .62)]


def flame(s, p, h=1.0, r=.26, n=6):
    """The keep's fire: violet, and it doesn't warm anything."""
    x, y, z = p; s.rings([s.ring((x + dx * r, y + h * t, z + dz * r), r * w, r * w, n) for t, w, dx, dz in ((0, .55, 0, 0), (.16, 1.0, 0, 0), (.40, .80, .10, .05), (.70, .40, -.12, .10), (1.0, .03, .18, -.06))], 'glow', crease=50)


def crown(s, c, r, h, m='gold', n=6, jewels=True):
    """A crown, its points leaning out."""
    x, y, z = c; k = n * 2; s.rings([[(x + r * f * math.cos(TAU * i / k), y + e, z + r * f * math.sin(TAU * i / k)) for i in range(k)] for e, f in ((0, 1.0), (h * .36, 1.04))], m, cap0=False, cap1=False, crease=30); lining(s, [[(x + r * .93 * math.cos(TAU * i / k), y + e, z + r * .93 * math.sin(TAU * i / k)) for i in range(k)] for e in (0, h * .36)], m, lambda p: (x, p[1], z), closed=True)
    for i in range(n):
        a = TAU * i / n; d = vec(math.cos(a), 0, math.sin(a)); t = vec(-math.sin(a), 0, math.cos(a)) * r * math.tan(math.pi / n) * .92; b = np.array([x, y + h * .34, z]); s.mesh(np.array([b + d * r * 1.04 - t, b + d * r * 1.04 + t, b + d * r * 1.22 + [0, h * .66, 0], b + d * r * .93 - t, b + d * r * .93 + t]), [(0, 1, 2), (4, 3, 2), (1, 4, 2), (3, 0, 2)], m); jewels and s.blob(b + d * r * 1.24 + [0, h * .70, 0], r * .10, 'glow', n=5, k=3)


# ------------------------------------------------------------------ the curtain walls, a storey at a time
@prop(F, 48, n=8, behind=WALL)
def Foot(s, i):
    """8 m of wall, its first 9 m: 0 a cross for an archer, chains under it; 1 a tall window still lit; 2 three blind arches with a stag's head in each; 3 a door boarded over; 4 a hole knocked through, and what fell out of it; 5 a cold hearth; 6 a niche for a king to stand in; 7 plain, for what's hung on it or stood against it. @Stone, Dark; Glow, Pane, Cloth."""
    mats(s)
    if i >= 6:
        foot(s, 1 + i, 6 if i == 6 else 13, [(-1.9, 2.0, 1.9, 8.3)] if i == 6 else [(-.5, 4.6, .5, 5.9)])
        if i == 6:
            P = arch(2.7, 5.5, 6, 0, 2.7); pane(s, P, 'tdark', .36); rim(s, P, .26, .34, 'tdark', .34); beam(s, (-1.75, 2.62), (1.75, 2.62), .24, .5, 'tdark', .34); [pane(s, [(x + .10 * math.cos(a), y + .16 * math.sin(a)) for a in np.linspace(0, TAU, 7)[:-1]], 'glow', .385) for x, y in ((-.75, 6.3), (.75, 6.3), (0, 7.1), (-.95, 5.2), (.95, 5.2))]
        else:
            s.rings([[(a * w, 5.25 + b * w * 1.15, .30 + e) for a, b in ((-1, .8), (0, 1), (1, .8), (.8, -.3), (0, -1), (-.8, -.3))][::-1] for e, w in ((0, .52), (.16, .52), (.22, .42))], 'tdark', cap0=False, crease=20)
        return
    if i == 0:
        foot(s, 1, 9, [(-.9, 3.4, .9, 7.4)]); a0 = np.linspace(-math.pi * 1.32, math.pi * .32, 9); P = [(.13, 7.0), (-.13, 7.0)] + [(.44 * math.cos(a), 4.35 + .44 * math.sin(a)) for a in a0]; pane(s, P, 'pane', .38); rim(s, P, .24, .18, 'tdark', .34, closed=True)
        for x, n in ((-2.0, 5), (-1.3, 7), (2.2, 6)):
            s.ringtube((x, 4.0, .46), .16, .05, 'iron', n=6, k=3); [s.ringtube((x + .03 * (k % 2), 3.72 - .26 * k, .52), .13, .04, 'iron', n=5, k=3, rot=(0, 90 * (k % 2), 0)) for k in range(n - 2)]; s.ringtube((x, 3.60 - .26 * (n - 2), .52), .16, .045, 'iron', n=7, k=3, rot=(0, 90, 0))
    elif i == 1:
        foot(s, 2, 8, [(-1.2, 2.7, 1.2, 8.3)]); lancet(s, 0, 3.1, 1.7, 5.0); [s.tube([(q * 1.45, 6.4, .34), (q * 1.45, 6.5, .80), (q * 1.45, 6.75, .86)], .05, 'iron', n=5) for q in (-1, 1)]; [s.blob((q * 1.45, 6.86, .86), (.10, .16, .10), 'glow', n=6, k=4) for q in (-1, 1)]
    elif i == 2:
        foot(s, 3, 3, [(-3.3, 2.7, 3.3, 7.9)])
        for x in (-2.15, 0, 2.15):
            P = arch(1.55, 4.3, 5, x, 3.0); pane(s, P, 'tdark', .36); rim(s, P, .19, .24, 'tstone', .34); beam(s, (x - .95, 2.95), (x + .95, 2.95), .22, .34, 'tstone', .34); stag(s, (x, 4.9, .40), .62)
    elif i == 3:
        foot(s, 4, 6, [(-1.9, 2.0, 1.9, 7.3)]); P = arch(2.5, 5.2, 6, 0, .15); pane(s, P, 'void', 1.10); None
        [quad(s, *(((q * 1.25, .15, 1.10), (q * 1.25, .15, .30), (q * 1.25, 2.9, .30), (q * 1.25, 2.9, 1.10)) if q < 0 else ((q * 1.25, .15, .30), (q * 1.25, .15, 1.10), (q * 1.25, 2.9, 1.10), (q * 1.25, 2.9, .30))), 'tdark') for q in (-1, 1)]; rim(s, P, .36, .24, 'tdark', 1.06)
        s.rings([[(a * 1.62, y, z) for a, z in ((-1, .3), (1, .3), (1, d), (-1, d))] for y, d in ((0, 1.72), (.15, 1.72))], 'tstone', cap0=False, crease=20)
        for y, a, x, w in ((.95, 7, -.1, 2.9), (1.85, -5, .1, 3.0), (2.75, 11, 0, 2.8), (3.8, -8, .05, 2.5)):
            s.box((x, y, 1.42), (w, .34, .10), 'plank', rot=(0, 0, a)); [s.blob((x + q * w * .40 * math.cos(math.radians(a)), y + q * w * .40 * math.sin(math.radians(a)), 1.49), .05, 'iron', n=5, k=3) for q in (-1, 1)]
        [s.blob((q * .22 - .15, 2.30, 1.16), (.10, .06, .03), 'glow', n=6, k=3) for q in (-1, 1)]
    elif i == 4:
        foot(s, 5, 7, [(-1.7, 3.2, 1.9, 7.6)]); r = np.random.default_rng(5); P = [(1.55 * (1 + .30 * r.uniform(-1, 1)) * math.cos(a), 5.5 + 1.9 * (1 + .25 * r.uniform(-1, 1)) * math.sin(a)) for a in np.linspace(0, TAU, 12)[:-1]]; pane(s, P, 'void', .37); rim(s, P, .30, .16, 'tdark', .34, closed=True); [s.blob((q * .20 + .3, 5.7, .42), (.11, .06, .03), 'glow', n=6, k=3) for q in (-1, 1)]
        for x, z, w, h, a in ((-1.6, 1.35, .9, .55, 20), (-.5, 1.6, .7, .45, -15), (.6, 1.3, 1.0, .60, 40), (1.6, 1.55, .6, .40, 10), (.1, 1.15, .8, .85, 70), (-1.0, 1.05, .8, .8, -30)):
            s.box((x, h * .42, z), (w, h, w * .7), 'tdark' if w < .8 else 'tstone', rot=(8 * math.sin(x * 7), a, 9 * math.cos(x * 5)), bevel=.05)
        for q, sg in ((-1.3, 1), (.9, -1), (1.7, 1)):
            s.tube(bend([(q, 4.6, .40), (q + .2 * sg, 3.6, .72), (q - .15 * sg, 2.8, .95), (q + .3 * sg, 1.2, 1.12)], 6), [.09, .085, .08, .07, .055, .04, .015], 'vine', n=5)
    else:
        foot(s, 6, 6, [(-2.4, 2.0, 2.4, 7.4)]); s.rings([[(a * w, y, z) for a, z in ((-1, .30), (1, .30), (1, d), (-1, d))] for y, w, d in ((3.0, 2.15, 2.05), (3.35, 2.25, 2.15), (3.5, 2.05, 1.95), (6.4, .95, .95), (7.6, .85, .70))], 'tstone', cap0='tdark', crease=20); [s.rings([[(q * x + a * .30, y, .30 + b * d) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, x, d in ((0, 1.80, 1.75), (.3, 1.80, 1.75), (.4, 1.78, 1.55), (2.5, 1.78, 1.55), (3.0, 1.90, 1.80))], 'tdark', cap0=False, crease=20) for q in (-1, 1)]
        quad(s, (-1.5, 0, 1.10), (1.5, 0, 1.10), (1.5, 3.0, 1.10), (-1.5, 3.0, 1.10), 'void'); quad(s, (-1.5, .06, 1.95), (1.5, .06, 1.95), (1.5, .06, 1.10), (-1.5, .06, 1.10), 'tdark'); [s.tube([(x, .30, 1.35 + .1 * (k % 2)), (x + .7, .42, 1.62)], .10, 'wood', n=6) for k, x in enumerate((-.9, -.3, .2))]; [s.blob((x, .22, 1.5), (.18, .10, .16), 'glow', n=6, k=3) for x in (-.6, .05, .55)]; stag(s, (0, 4.6, 1.62), .55, tilt=-24); [s.tube([(x, 3.5, 1.80), (x, 3.5 + h, 1.80)], .07, 'wax', n=6) for x, h, y0 in ((-1.6, .34, 0), (-1.35, .2, 0), (1.5, .28, 0))]


def stag(s, c, k, m='king', tilt=0):
    """A stag's head looking out of a wall, cut in stone, its eyes lit."""
    with s.at(tuple(c), (tilt, 0, 0), k):
        None
        s.tube([(0, -.10, -.05), (0, .10, .42), (0, .02, .78), (0, -.16, 1.18), (0, -.20, 1.30)], [.40, .38, .30, .20, .13], m, n=8); [s.tube([(q * .28, .34, .30), (q * .62, .46, .26), (q * .86, .40, .24)], [.10, .13, .02], m, n=5, flat=(1, .5)) for q in (-1, 1)]; [s.blob((q * .235, .16, .66), (.075, .06, .06), 'glow', n=6, k=3) for q in (-1, 1)]
        for q in (-1, 1):
            P = bend([(q * .16, .42, .22), (q * .42, .95, .10), (q * .95, 1.35, .20), (q * .92, 1.95, .34)], 5); s.tube(P, [.09, .08, .075, .065, .05, .01], m, n=5); [s.spike(P[a], np.array(P[a]) + b, .055, m, n=4, steps=1) for a, b in ((1, (q * .02, .20, .34)), (2, (-q * .10, .46, .12)), (3, (q * .36, .26, .06)))]


@prop(F, 48, n=2, behind=WALL)
def Rise(s, i):
    """The same wall going up, 3 m of it (it's stretched to fit): 0 plain, 1 with a slit somebody has a light behind."""
    mats(s); r = np.random.default_rng(940 + i); face(s, 0, 3, .34, ny=2, seed=20 + i)
    ashlar(s, [(x, y, w, .34, d) for x, y, w, d in ((-3.4, .5, .8, .10), (-2.0, 1.9, 1.1, .12), (.9, .7, .9, .08), (2.6, 1.5, .8, .13), (3.5, 2.5, .7, .10), (-3.5, 2.4, .7, .09))], .34, 'tstone'); [ashlar(s, [(q * 3.72, y, .56, .62, .12)], .34, 'tdark') for q in (-1, 1) for y in (.5, 1.5, 2.5)]
    if i:
        pane(s, [(-.14, .7), (.14, .7), (.14, 2.4), (-.14, 2.4)], 'pane', .37); rim(s, [(-.14, .7), (-.14, 2.4), (.14, 2.4), (.14, .7)], .20, .14, 'tdark', .34, closed=True)


@prop(F, 48, n=4, behind=[((-20, -20, -9), (20, -.3, -.02))])
def Crown(s, i):
    """The top of a wall: corbels carrying a parapet out over nothing, and its teeth. Its y 0 is the wall's top, the last 3 m of it are its own. 0 whole; 1 a tooth out; 2 come down in steps; 3 a rotten timber gallery hung on the front. @Stone, Dark, Slate; Glow."""
    mats(s); face(s, -3.0, -.15, .34, ny=2, seed=30 + i); r = np.random.default_rng(950 + i); down = lambda x: (0 if i != 2 else -.1 + max(0, 1.75 - 1.05 * abs(x - .6)))        # how much of the parapet has come away there
    for k in range(6):                          # corbels, an arch between each and the next
        x = -3.33 + 6.67 * k / 5; s.rings([[(x + a * w, y, z) for a, z in ((-1, .30), (1, .30), (1, d), (-1, d))] for y, w, d in ((-1.95, .12, .42), (-1.55, .19, .74), (-1.40, .22, .78), (-.95, .24, 1.10))], 'tdark', cap0=False, cap1=False, crease=25)
    for k in range(5):
        a, b = -3.33 + 6.67 * k / 5 + .22, -3.33 + 6.67 * (k + 1) / 5 - .22; m = (a + b) / 2; P = [(a, -1.05), (lerp(a, m, .5), -.78), (m, -.66), (lerp(m, b, .5), -.78), (b, -1.05)]; [quad(s, (p[0], p[1], 1.06), (q[0], q[1], 1.06), (q[0], -.55, 1.06), (p[0], -.55, 1.06), 'tstone') for p, q in zip(P[:-1], P[1:])]; [quad(s, (q[0], q[1], 1.06), (p[0], p[1], 1.06), (p[0], p[1], .34), (q[0], q[1], .34), 'tdark') for p, q in zip(P[:-1], P[1:])]
    [quad(s, (q * 4 if q < 0 else 3.55, -1.05, 1.06), (-3.55 if q < 0 else 4, -1.05, 1.06), (-3.55 if q < 0 else 4, -.55, 1.06), (-4 if q < 0 else 3.55, -.55, 1.06), 'tstone') for q in (-1, 1)]; moulding(s, ((1.06, -.55), (1.20, -.48), (1.20, -.25), (1.08, -.18)), n=1)
    X = np.linspace(-4, 4, 17 if i == 2 else 3); T = [.95 - down(x) for x in X]            # the parapet: front, top, back
    for a, b, ta, tb in zip(X[:-1], X[1:], T[:-1], T[1:]):
        ta = tb = min(ta, tb) if i == 2 else ta
        if ta > -.15:
            quad(s, (a, -.2, 1.08), (b, -.2, 1.08), (b, tb, 1.08), (a, ta, 1.08), 'tstone'); quad(s, (a, ta, 1.08), (b, tb, 1.08), (b, tb, .52), (a, ta, .52), 'tdark'); quad(s, (b, -.2, .52), (a, -.2, .52), (a, ta, .52), (b, tb, .52), 'tstone')
            i == 2 and [quad(s, *(((x, -.2, 1.08), (x, -.2, .52), (x, ta, .52), (x, ta, 1.08)) if q > 0 else ((x, -.2, .52), (x, -.2, 1.08), (x, ta, 1.08), (x, ta, .52))), 'tdark') for x, q in ((a, -1), (b, 1))]
    for k in range(3):                          # teeth, swallow-tailed
        x = -2.67 + 2.67 * k; gone = (i == 1 and k == 1) or (i == 2 and k >= 1)
        if gone:
            i == 1 and s.box((x + .1, 1.05, .8), (1.1, .5, .52), 'tdark', rot=(0, 8, 14)); continue
        for q in (-1, 1):
            s.rings([[(x + q * .37 + a * .37, y + (e if a * q > 0 else 0), z) for a, z in ((-1, .54), (1, .54), (1, 1.06), (-1, 1.06))] for y, e in ((.93, 0), (2.05, .55))], 'tstone', cap0=False, cap1='tdark', crease=20)
    if i == 2:
        for x, y, a in ((.2, -.1, 20), (1.3, .05, -35), (2.1, .6, 12)):
            s.box((x, y, .82), (.62, .40, .44), 'tdark', rot=(6, a, 16))
    if i == 3:                                  # the gallery
        for x in (-2.6, 0, 2.6):
            s.tube([(x, -2.7, .34), (x, -1.2, 2.05)], .10, 'wood', n=4); s.box((x, -1.15, 1.25), (.20, .20, 1.9), 'wood')
        s.box((-.2, -1.0, 1.68), (6.6, .12, 1.0), 'plank', rot=(0, 0, 2)); [s.box((-3.2 + .64 * k, -.32 + .07 * math.sin(k * 5), 2.14), (.56, 1.25 - .5 * (k in (4, 5)), .07), 'wood', rot=(0, 0, 3 * math.sin(k * 3))) for k in range(11) if k != 8]; [s.box((x, .35, 2.12), (.16, 2.6, .16), 'wood', rot=(0, 0, 2)) for x in (-3.3, 0, 3.2)]
        s.rings([[(x, y + .16 * math.sin(x), z) for y, z in ((1.75, 2.55), (2.75, 1.1), (2.65, 1.1), (1.62, 2.55))] for x in (-3.8, -1.2, 1.3, 3.0)], 'tslate', crease=20); [s.blob((x, -.1, 1.9), (.09, .12, .05), 'glow', n=6, k=3) for x in (1.95, 2.25)]


@prop(F, 48)
def Quoin(s):
    """A pier for a corner where two walls meet and no turret stands, or where a wall steps up: 3.7 square at the foot, in three stages, 12 high (stretched to fit). A pinnacle goes on it."""
    mats(s); sq = lambda w, y: [(a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; P = ((0, 1.86), (.55, 1.80), (1.8, 1.56), (2.0, 1.56), (2.1, 1.66), (2.35, 1.66), (2.55, 1.50), (5.2, 1.44), (6.0, 1.16), (8.6, 1.10), (9.2, .98), (12, .95))
    s.rings([sq(w, y) for y, w in P], 'tstone', cap0=False, cap1=False, crease=20); W = lambda y: np.interp(y, [q[0] for q in P], [q[1] for q in P])
    for k in range(10):
        y = 3.0 + .86 * k; f = W(y); w = f * (1.04 if k % 2 else .74); [s.box((q * (f - w / 2 + .06), y, e * (f - (1.78 * f - w) / 2 + .06)), (w, .46, 1.78 * f - w), 'tdark') for q in (-1, 1) for e in (-1, 1) if (k + q + e) % 3 != 0]


@prop(F, 48, n=2)
def Pinnacle(s, i):
    """What stands on a pier: a gabled lantern with a spire, 6.5 m, a cold light in it (0), or half of one (1). y 0 is the pier's top. @Stone, Dark; Glow."""
    mats(s, 3); sq = lambda w, y: [(a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s.rings([sq(.95, -.4), sq(.98, -.1), sq(1.20, .1), sq(1.20, .35), sq(1.0, .5)], 'tdark', cap0=False, crease=20)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        H = 2.3 if i == 0 else (2.3, .8, 1.5, .5)[(a + 1) + (b + 1) // 2]; s.rings([[(a * .78 + u * .2, y, b * .78 + v * .2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y in (.45, H)], 'tstone', cap0=False, cap1='tdark', crease=20)
    if i == 0:
        s.rings([sq(1.12, 2.25), sq(1.16, 2.55), sq(.95, 2.7)], 'tdark', cap0='tdark', crease=20); flame(s, (0, .5, 0), 1.3, .30)
        for k in range(4):                      # a little gable on each side, the spire going up behind them
            with s.at((0, 2.6, 0), (0, 90 * k, 0)):
                s.rings([[(-.95, 0, z), (.95, 0, z), (0, 1.35, z)] for z in (.78, 1.06)], 'tstone', crease=20)
        s.rings([sq(.86, 2.6), sq(.50, 4.4), sq(.10, 6.3)], 'tstone', crease=20); [s.box((a * w, y, b * w), (.24, .24, .24), 'tdark', rot=(0, 45, 20)) for y, w in ((3.6, .70), (4.5, .52), (5.4, .32)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s.blob((0, 6.5, 0), (.26, .30, .26), 'tdark', n=6, k=4)
    else:
        [s.box((x, y, z), (w, w * .7, w * .8), 'tdark', rot=(20, a, 15)) for x, y, z, w, a in ((.1, .65, -.2, .7, 30), (-.4, .62, .3, .5, 70))]


# ------------------------------------------------------------------ the colossus that stood in the bailey, in pieces
@prop(F, 32, n=3)
def Colossus(s, i):
    """The first king was thirty metres of stone, and then somebody pushed him over. 0 his crown, 11 across, sunk aslant in the paving, a way in between its points on both sides (+z and -z); 1 his hand, 7 m, holding up a light; 2 his head, a stag's, on its cheek, 9 m long, cracked, still looking. @Stone, Dark; Glow."""
    mats(s, 4); s.paint('au', 'metal', C(.66, .50, .26)); r = np.random.default_rng(70 + i)
    if i == 0:
        n = 10; R = 5.4; T = 24
        def P(q, a, y): return (q * math.sin(a), y, q * math.cos(a))
        for k in range(T):                      # (open towards +z and -z: k 0 and 12 are the gaps' middles)
            a, b = TAU * (k - .5) / T, TAU * (k + .5) / T; m = abs(((k + 6) % 12) - 6); sink = .9 * math.sin(a + .5)
            if m <= 1:
                continue
            h0, h1 = 1.9 + .9 * math.sin(a + .5), 1.9 + .9 * math.sin(b + .5); V = [P(R, a, -.5), P(R, b, -.5), P(R + .25, b, h1), P(R + .25, a, h0), P(R - .5, a, -.5), P(R - .5, b, -.5), P(R - .30, b, h1), P(R - .30, a, h0)]
            s.mesh(np.array(V), [(0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7)] + ([(4, 0, 3, 7)] if m == 2 and (k % 12) == 2 else []) + ([(1, 5, 6, 2)] if m == 2 and (k % 12) == 10 else []), 'au', orient=False)
        for k in (3, 5, 7, 9, 15, 17, 19, 21):  # its points
            a = TAU * k / T; h = 1.8 + .9 * math.sin(a + .5); top = h + (4.4, 5.6, 5.0, 1.2, 4.6, 5.8, 2.0, 4.4)[(3, 5, 7, 9, 15, 17, 19, 21).index(k)]; w = .72 * TAU * R / T; t_ = np.array(P(1, a + math.pi / 2, 0)); d = np.array(P(1, a, 0)); full = top - h > 3; e = .06 if full else .55
            s.rings([[tuple(d * (R + o + f) + t_ * (q * ww) + vec(0, y, 0)) for q, f in ((-1, -.26), (1, -.26), (1, .22), (-1, .22))] for y, ww, o in ((h - .1, w, .02), (h + (top - h) * .45, w * .62, .35), (top, w * e, .9))], 'au', cap0=False, crease=20)
            if full:
                q = d * (R + 1.0) + vec(0, top + .35, 0); s.rings([s.ring(tuple(q + vec(0, y, 0)), ww, ww, 6) for y, ww in ((-.55, .05), (0, .42), (.55, .05))], 'glow', crease=20)
        for k in range(9):                      # paving it pushed up, and light growing in the cracks where it went in
            a = TAU * (k + .5) / 9
            if abs(math.sin(a)) < .45:
                continue
            q = P(R + r.uniform(.6, 1.1), a, .25); s.box(q, (r.uniform(1.0, 1.7), .35, r.uniform(.9, 1.4)), 'tdark', rot=(r.uniform(-18, 18), math.degrees(a), r.uniform(-14, 14)))
        for k, a in enumerate((1.1, 1.75, 2.1, 4.2, 4.75, 5.2)):
            for j in range(3):
                c = np.array(P(R - 1.0 + .3 * j, a + .10 * j, 0)); h = r.uniform(.8, 2.1); tilt = r.uniform(-.35, .35, 2); s.rings([s.ring(tuple(c + vec(tilt[0] * y, y, tilt[1] * y)), ww, ww, 5) for y, ww in ((-.1, .16), (h * .7, .20), (h, .02))], 'glow', crease=20)
        for k in range(6):
            a = TAU * k / 6 + .52
            if abs(math.sin(a)) > .4:           # stones in the band
                s.rings([[tuple(np.array(P(R + .13 + e, a, .75 + .55 * math.sin(a + .5))) + np.array(P(1, a + math.pi / 2, 0)) * (u * w) + vec(0, v * w, 0)) for u, v in ((-1, 0), (0, -1), (1, 0), (0, 1))] for e, w in ((0, .62), (.22, .40))], 'king', cap0=False, crease=20)
    elif i == 1:
        s.lathe([(2.3, -.4), (2.1, .5), (1.75, 2.0), (1.85, 2.8)], 'king', n=9, cap0=False); s.belt((0, .75, 0), 2.08, 2.08, .55, .18, 'au', n=9); s.box((0, 3.6, 0), (3.9, 2.6, 1.7), 'king', bevel=.45, rot=(-6, 0, 0))
        for k in range(4):                      # fingers, curling over
            x = -1.5 + 1.0 * k; L = (3.0, 3.5, 3.3, 2.5)[k]; Q = bend([(x, 4.6, -.1), (x * 1.12, 4.6 + L * .55, -.15), (x * 1.10, 4.6 + L * .85, .75), (x * .95, 4.6 + L * .72, 1.75)], 4)
            if k == 2:
                Q = Q[:3]
            s.tube(Q, [.52, .50, .46, .42, .34][:len(Q)], 'king', n=6, cap1='kingd'); [s.belt(tuple(Q[1]), .50, .50, .16, .06, 'kingd', n=6)]
        s.tube(bend([(1.7, 3.2, .3), (2.7, 4.0, .9), (2.5, 5.0, 1.7)], 3), [.62, .56, .48, .38], 'king', n=6); s.rings([s.ring((0, 6.6 + y, 1.1), w, w, 7) for y, w in ((-1.1, .06), (0, .80), (1.1, .06))], 'glow', crease=20)
        [s.box((2.7 * math.sin(a), .25, 2.7 * math.cos(a)), (1.3, .4, 1.0), 'tdark', rot=(14 * math.sin(a * 3), math.degrees(a), 12)) for a in np.arange(7) * TAU / 7]; s.box((3.2, .45, 1.6), (.95, .9, 1.5), 'king', bevel=.2, rot=(10, 40, 20))
    else:
        with s.at((0, 2.2, 0), (0, 0, 62)):     # lying on its cheek; its nose to +z
            s.rings([[(w * math.cos(a), y + h * math.sin(a), z) for a in np.arange(10) * TAU / 10] for z, y, w, h in ((-2.9, .1, 1.1, 1.2), (-2.2, .1, 1.95, 2.05), (-.8, .2, 2.35, 2.35), (.7, 0, 1.95, 2.0), (2.2, -.45, 1.30, 1.40), (3.7, -.75, 1.10, 1.05), (4.5, -.85, .75, .70))], 'king', crease=30)
            for q in (-1, 1):
                s.blob((q * 1.72, .75, .75), (.40, .46, .55), 'void', n=8, k=5); s.blob((q * 1.92, .75, .80), (.26, .30, .34), 'glow', n=7, k=4); s.box((q * 1.62, 1.42, .75), (.75, .34, 1.35), 'king', rot=(0, q * 12, q * -28), bevel=.1); s.blob((q * .42, -.62, 4.42), (.18, .22, .20), 'void', n=6, k=4)
                s.tube([(q * 1.9, 1.1, -1.2), (q * 3.0, 1.3, -1.6), (q * 3.7, .9, -1.9)], [.62, .55, .06], 'king', n=5); full = q < 0; A = bend([(q * .9, 2.0, -1.0), (q * 1.6, 3.8, -1.6), (q * 2.8, 5.2, -1.4), (q * 3.0, 6.6, -.4)], 5)
                s.tube(A if full else A[:3], ([.42, .38, .34, .30, .24, .08] if full else [.42, .38, .34]), 'bone', n=6, cap1='kingd')
                if full:
                    [s.tube([A[k], A[k] + np.array(o) * .5, A[k] + np.array(o)], [.26, .20, .04], 'bone', n=5) for k, o in ((2, (.6, 1.3, .9)), (3, (-1.2, .9, .3)), (4, (.9, 1.1, .5)))]
            s.rings([[(w * math.cos(a), 1.95 + .5 * w * math.sin(a) * .2 + y, -.9 + w * math.sin(a)) for a in np.arange(10) * TAU / 10] for y, w in ((0, 1.75), (.55, 1.85), (.62, 1.6))], 'au', cap0=False, cap1=False, crease=20)
        [s.box((x, .3, z), (w, .55, w * .8), 'king' if w > 1 else 'tdark', rot=(12, a, 9)) for x, z, w, a in ((2.6, 2.6, 1.3, 30), (3.0, -.4, .9, 70), (-2.8, 1.8, 1.0, 15), (-2.9, -1.9, 1.4, 50), (1.0, 5.4, 1.1, 20))]


@prop(F, 32, n=2)
def Top(s, i):
    """What's on top of a wall, 8 x 8: flags, and the bits that have fallen on them (1: a watchman's cold fire)."""
    mats(s, 9); V = np.array([(x * 4, 0, z * 4) for x in (-1, 0, 1) for z in (-1, 0, 1)]); s.mesh(V, [(k, k + 1, k + 4, k + 3) for k in (0, 1, 3, 4)], 'tdark', orient=False); [s.box((x, h * .4, z), (w, h, w * .8), 'tstone', rot=(5, a, 8)) for x, z, w, h, a in ((-1.5, .7, .9, .5, 20), (1.8, -1.2, .7, .4, 50), (.6, 1.6, .5, .4, -20))]
    if i:
        s.lathe([(.5, 0), (.7, .5), (.6, .55), (.5, .4)], 'iron', n=7); flame(s, (0, .4, 0), 1.1, .34, 5)


@prop(F, 16)
def Back(s):
    """The far side of a wall, where nobody goes: 8 m of it, 1 m high, stretched to the wall's height."""
    mats(s, 60); quad(s, (-4, 0, .02), (4, 0, .02), (4, 1, .02), (-4, 1, .02), 'tstone')


# ------------------------------------------------------------------ the turrets
def drum(s, prof, m, n=12, x=0, z=0, **k):
    s.rings([s.ring((x, y, z), r, r, n) for r, y in prof], m, **{**dict(cap0=False, cap1=False, crease=35), **k})


@prop(F, 48, n=2)
def Turret(s, i):
    """A round tower's first 12 m, 5.2 across: a battered foot, two bands, slits with a light behind them. (1: a third of its stones gone from one side, and roots in the hole.) @Stone, Dark; Pane."""
    mats(s, 3); drum(s, ((3.25, 0), (3.10, .8), (2.72, 2.6), (2.72, 2.8), (2.86, 2.9), (2.86, 3.3), (2.62, 3.5)), 'tdark'); drum(s, ((2.62, 3.5), (2.58, 7.4)), 'tstone'); drum(s, ((2.58, 7.4), (2.80, 7.55), (2.80, 7.9), (2.56, 8.05)), 'tdark'); drum(s, ((2.56, 8.05), (2.52, 12)), 'tstone')
    r = np.random.default_rng(960 + i)
    for k in range(16):
        a, y = r.uniform(0, TAU), 3.9 + .42 * r.integers(0, 18)
        if abs(y - 7.7) < .5:
            continue
        with s.at((0, y, 0), (0, math.degrees(a), 0)):
            s.box((0, 0, 2.52), (.62 + .3 * r.random(), .36, .34), 'tdark' if k % 3 == 0 else 'tstone')
    for k in range(4):
        with s.at((0, 4.4 + 5.2 * (k % 2), 0), (0, 90 * k + 45, 0)):
            pane(s, [(-.15, 0), (.15, 0), (.15, 1.5), (-.15, 1.5)], 'pane', 2.63); rim(s, [(-.15, 0), (-.15, 1.5), (.15, 1.5), (.15, 0)], .20, .20, 'tdark', 2.52, closed=True)
    if i:
        with s.at((0, 5.2, 0), (0, 20, 0)):
            P = [(.95 * (1 + .3 * r.uniform(-1, 1)) * math.cos(a), 1.1 * (1 + .3 * r.uniform(-1, 1)) * math.sin(a)) for a in np.linspace(0, TAU, 10)[:-1]]; pane(s, P, 'void', 2.66); rim(s, P, .25, .18, 'tdark', 2.52, closed=True); [s.tube(bend([(x, -.4, 2.7), (x + .3, -1.4, 2.95), (x - .1, -2.6, 2.95), (x + .4, -4.0, 3.15)], 5), [.10, .09, .07, .05, .03, .01], 'vine', n=5) for x in (-.5, .3)]


@prop(F, 48)
def TurretRise(s):
    """3 m more of it (stretched to fit)."""
    mats(s, 3); drum(s, ((2.52, 0), (2.52, 3)), 'tstone')
    for k in range(5):
        with s.at((0, .4 + .5 * k, 0), (0, 137 * k, 0)):
            s.box((0, 0, 2.44), (.8, .36, .32), 'tdark' if k % 2 else 'tstone')


@prop(F, 48, n=4)
def TurretHead(s, i):
    """What's left of its top (y 0 is where the drum ends): 0 a witch's hat of slates, slumping, a window in it; 1 broken off, open to the sky; 2 a belfry with a cracked bell; 3 a cage with a cold fire in it. @Stone, Dark, Slate; Glow, Pane, Cloth."""
    mats(s, 3); n = 12
    for k in range(n):                          # corbels all round
        with s.at((0, 0, 0), (0, 30 * k, 0)):
            s.rings([[(a * w, y, z) for a, z in ((-1, 2.4), (1, 2.4), (1, d), (-1, d))] for y, w, d in ((-1.3, .10, 2.55), (-.85, .18, 2.80), (-.2, .22, 3.15))], 'tdark', cap0=False, cap1=False, crease=25)
    drum(s, ((2.6, -.35), (3.05, -.30), (3.2, -.12), (3.2, .35), (3.05, .45)), 'tstone')
    if i == 0:
        drum(s, ((3.05, .45), (3.05, 1.7)), 'tstone'); tops = [((3.75, 1.25), (0, 0)), ((3.62, 1.55), (0, 0)), ((2.35, 4.0), (.10, 0)), ((1.45, 6.4), (.42, .10)), ((.72, 8.6), (1.05, .25)), ((.30, 10.0), (1.75, .45)), ((.05, 10.9), (2.45, .62))]
        s.rings([s.ring((x, y, z), r, r, n) for (r, y), (x, z) in tops], 'tslate', cap0='wood', crease=40); [s.ringtube((x, y, z), r + .03, .09, 'wood', n=12, k=4, rot=(90, 0, 0)) for r, y, x, z in ((2.36, 4.0, .10, 0),)]; s.blob((2.52, 11.0, .64), .26, 'gold', n=7, k=4); s.spike((2.52, 11.1, .64), (2.75, 12.2, .70), .10, 'gold', n=5, steps=2)
        for k in range(6):
            with s.at((0, .75, 0), (0, 60 * k + 30, 0)):
                pane(s, [(-.24, -.1), (.24, -.1), (.24, .55), (-.24, .55)], 'pane' if k % 2 else 'void', 3.02); rim(s, [(-.24, -.1), (-.24, .55), (.24, .55), (.24, -.1)], .12, .10, 'tdark', 2.93, closed=True)
        with s.at((.05, 3.0, 0), (0, 25, 0)):       # a dormer
            s.box((0, .1, 2.35), (1.0, 1.3, 1.3), 'wood'); pane(s, arch(.62, 1.0, 3, 0, -.45), 'pane', 3.03); s.rings([[(x, y, z) for x, y in ((-.78, .45), (0, 1.55), (.78, .45), (.66, .42), (0, 1.36), (-.66, .42))] for z in (3.25, 1.2)], 'tslate', crease=20)
    elif i == 1:
        r = np.random.default_rng(5); T = [.6 + 3.2 * max(0, math.cos(TAU * k / n - .7)) ** 1.5 + r.uniform(0, .5) for k in range(n)]; P = lambda k, q, y: (q * math.sin(TAU * k / n), y, q * math.cos(TAU * k / n))
        for k in range(n):
            t = T[k]; quad(s, P(k, 3.05, .4), P(k + 1, 3.05, .4), P(k + 1, 3.05, t), P(k, 3.05, t), 'tstone'); quad(s, P(k + 1, 2.45, .2), P(k, 2.45, .2), P(k, 2.45, t), P(k + 1, 2.45, t), 'tdark'); quad(s, P(k, 3.05, t), P(k + 1, 3.05, t), P(k + 1, 2.45, t), P(k, 2.45, t), 'tdark')
            for j, q in ((k, -1), (k + 1, 1)):
                o = T[(k + q) % n]
                if o < t - .01:
                    a, b = P(j, 3.05, o), P(j, 2.45, o); c, d = P(j, 2.45, t), P(j, 3.05, t); quad(s, *((b, a, d, c) if q < 0 else (a, b, c, d)), 'tdark')
        s.mesh(np.array([P(k, 2.5, .25) for k in range(n)]), [tuple(range(n))], 'tdark', orient=False); [s.box((x, .5, z), (w, .6, w), 'tstone', rot=(10, a, 14)) for x, z, w, a in ((-.9, -.6, 1.1, 20), (.6, -1.2, .8, 60), (-.3, .8, .7, 10))]; s.tube([(-.4, .3, .4), (.6, 3.6, .9)], .16, 'wood', n=5); s.tube([(.9, .3, -.6), (-.9, 2.9, 1.1)], .14, 'wood', n=5)
    elif i == 2:
        s.mesh(np.array([(3.05 * math.sin(TAU * k / n), .45, 3.05 * math.cos(TAU * k / n)) for k in range(n)]), [tuple(range(n))], 'tdark', orient=False)
        for k in range(6):
            with s.at((0, 0, 0), (0, 60 * k, 0)):
                s.rings([[(a * w, y, 2.55 + b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.45, .42), (.75, .42), (.85, .28), (3.7, .26), (3.85, .40), (4.1, .42))], 'tstone', cap0=False, crease=20)
        s.ringtube((0, 4.25, 0), 2.6, .34, 'tdark', n=12, k=5, rot=(90, 0, 0)); s.rings([s.ring((x, y, z), r, r, n) for r, y, x, z in ((3.45, 4.35, 0, 0), (3.3, 4.6, 0, 0), (1.7, 6.6, .1, 0), (.7, 8.4, .5, .1), (.05, 9.7, 1.1, .3))], 'tslate', cap0='wood', crease=40); s.tube([(-2.4, 4.0, 0), (2.4, 4.0, 0)], .16, 'wood', n=5)
        with s.at((0, 0, 0), (0, 0, 7)):
            s.lathe([(1.15, 1.35), (1.05, 1.5), (.78, 1.9), (.68, 2.7), (.50, 3.25), (.12, 3.45)], 'old', n=11, cap0=False); lining(s, [[(r * math.cos(a), y, r * math.sin(a)) for a in np.linspace(0, TAU, 12)[:-1]] for r, y in ((1.10, 1.35), (.70, 1.9), (.5, 3.0))], 'void', lambda p: (0, p[1], 0), closed=True); s.belt((0, 1.55, 0), 1.04, 1.04, .16, .06, 'gold', n=11); s.tube([(0, 3.4, 0), (0, 4.0, 0)], .07, 'iron', n=4); s.tube([(0, 3.0, 0), (.15, 1.2, .1)], .05, 'iron', n=4); s.blob((.16, 1.15, .1), .17, 'iron', n=7, k=4)
    else:
        s.mesh(np.array([(3.05 * math.sin(TAU * k / n), .45, 3.05 * math.cos(TAU * k / n)) for k in range(n)]), [tuple(range(n))], 'tdark', orient=False)
        for k in range(6):
            with s.at((0, 0, 0), (0, 60 * k, 0)):
                s.rings([[(a * .55, y, z) for a, z in ((-1, 2.55), (1, 2.55), (1, 3.12), (-1, 3.12))] for y in (.4, 1.55)], 'tstone', cap0=False, cap1='tdark', crease=20); s.tube(bend([(0, .5, 1.5), (0, 2.0, 2.1), (0, 3.6, 1.5), (0, 4.4, .25)], 6), .09, 'iron', n=4)
        s.lathe([(.6, .45), (.8, .7), (1.5, 1.3), (1.35, 1.4), (.9, 1.0)], 'iron', n=10); flame(s, (0, 1.0, 0), 3.0, .95, 8); s.ringtube((0, 2.6, 0), 2.0, .08, 'iron', n=12, k=4, rot=(90, 0, 0)); s.blob((0, 4.6, 0), .28, 'iron', n=7, k=4); s.spike((0, 4.7, 0), (0, 6.2, 0), .14, 'iron', n=5, steps=2)


# ------------------------------------------------------------------ the arches across the passages
@prop(F, 48, n=6)
def Rib(s, i):
    """A pointed arch across a passage 1, 2 or 3 cells wide (0, 1, 2), its piers against the walls, 7.4 m to where it springs; 3, 4, 5 the same with one side come down. Its span runs along x. @Stone, Dark; Glow."""
    mats(s, 3); n, lost = i % 3 + 1, i > 2; H = n * 4 - .6; pier = 7.0; rise = 1.2 * H; cx = (rise * rise - H * H) / (2 * H); R = cx + H; a1 = math.atan2(rise, -cx)
    for q in (-1, 1):
        x = q * H; sq = lambda w, y, d=None: [(x + a * w, y, b * (d or w)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; s.rings([sq(.86, 0), sq(.86, .5), sq(.72, .75), sq(.72, .95), sq(.52, 1.15), sq(.50, pier - .3)], 'tdark', cap0=False, cap1=False, crease=20)
        for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)):          # four slim shafts round it
            s.tube([(x + a * .50, 1.0, b * .50), (x + a * .50, pier - .3, b * .50)], .19, 'tstone', n=6, cap0=False, cap1=False); s.belt((x + a * .50, 3.9, b * .50), .20, .20, .20, .06, 'tdark', n=6)
        s.rings([sq(.62, pier - .55), sq(.70, pier - .35), sq(.92, pier + .10), sq(.98, pier + .20), sq(.98, pier + .42)], 'tdark', cap0=False, crease=20)
        for k in range(8):                      # leaves curling out under the cap
            a = TAU * k / 8 + .39; d = vec(math.cos(a), 0, math.sin(a)); s.tube([vec(x, pier - .8, 0) + d * .60, vec(x, pier - .35, 0) + d * .85, vec(x, pier - .12, 0) + d * 1.10, vec(x, pier - .30, 0) + d * 1.18], [.16, .15, .10, .04], 'tstone', n=4)
        m = 5 + 2 * n; stop = 2 + n if lost and q > 0 else m; P = [vec(x := q * (cx + R * math.cos(lerp(math.pi, a1, k / m))), pier + .4 + R * math.sin(lerp(math.pi, a1, k / m)), 0) for k in range(stop + 1)]
        up = [vec(q * -cx, pier + .4, 0) - p for p in P]; out = [-u / np.linalg.norm(u) for u in up]
        sec = lambda p, o, f=1.0: [p + o * a * f + vec(0, 0, b * f) for a, b in ((-.42, -.20), (-.42, .20), (-.22, .42), (.30, .50), (.46, .40), (.46, -.40), (.30, -.50), (-.22, -.42))]
        s.rings([sec(p, o) for p, o in zip(P, out)], 'tstone', cap0=False, cap1='tdark', crease=25); s.tube([p - o * .46 for p, o in zip(P, out)], .16, 'tdark', n=5, cap0=False)
        for k in range(1, stop, 2):             # a stone standing proud here and there
            s.rings([sec(lerp(P[k], P[k + 1], t), out[k], 1.09) for t in (.12, .62)], 'tdark', cap0=True, crease=25)
        if lost and q > 0:                      # what's left hangs on, and the rest is on the floor by the wall
            b = P[-1]; [s.box(tuple(b + np.array(o)), (.6, .5, .6), 'tdark', rot=r) for o, r in (((-.25, .3, .1), (20, 30, 40)), ((.15, .45, -.2), (10, 70, 10)))]; [s.box((q * H - 1.15 - .5 * k, .22, (.9, -.7, 1.3)[k]), (.8, .5, .7), 'tstone', rot=(6, 40 * k, 9)) for k in range(3)]
    top = pier + .4 + rise
    if not lost:
        s.rings([[(a * w, y, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((top - .75, .34, .52), (top - .5, .52, .66), (top + .45, .60, .66), (top + .75, .30, .40))], 'tdark', crease=20)
        for q in (-1, 1):
            with s.at((0, top - .15, q * .62), (0, 0 if q > 0 else 180, 0)):
                stag(s, (0, 0, 0), .62)
        if top > 14:                            # a ring of candles on a chain, high over the way
            h = top - 1.0; y = max(10.0, top - 5.5); s.tube([(0, h, 0), (0, y + 1.2, 0)], .05, 'iron', n=4); s.ringtube((0, y, 0), 1.5, .11, 'iron', n=12, k=4, rot=(90, 0, 0)); [(s.tube([(0, y + 1.2, 0), (1.5 * math.cos(a), y, 1.5 * math.sin(a))], .035, 'iron', n=3), s.tube([(1.5 * math.cos(a), y, 1.5 * math.sin(a)), (1.5 * math.cos(a), y + .35, 1.5 * math.sin(a))], .07, 'wax', n=5), s.blob((1.5 * math.cos(a), y + .52, 1.5 * math.sin(a)), (.08, .18, .08), 'glow', n=5, k=4)) for a in np.arange(6) * TAU / 6]


@prop(F, 48, n=3)
def Pillar(s, i):
    """A pillar of the great halls, standing free, 1.9 across at the foot: 0 whole, 10.4 m to where the vault it carried sprang from; 1 snapped off half way; 2 a stump, the rest of it leaning on that. @Stone, Dark; Glow."""
    mats(s, 3); T = (9.6, 6.2, 2.3)[i]; oc = lambda r, y, n=8, a0=.3927: [(r * math.cos(a0 + TAU * k / n), y, r * math.sin(a0 + TAU * k / n)) for k in range(n)]; s.rings([oc(1.30, 0), oc(1.30, .35), oc(1.12, .55), oc(1.12, .85), oc(.86, 1.15), oc(.80, 1.3)], 'tdark', cap0=False, cap1=False, crease=20)
    jag = lambda k: 0 if i == 0 else .75 * noise(k * 1.7, 3, 1, 5 + i); s.rings([oc(.66, 1.2), oc(.64, T * .5)] + [[(x, y + jag(k), z) for k, (x, y, z) in enumerate(oc(.62, T))]], 'tstone', cap0=False, cap1='tdark', crease=20)
    for k in range(8):                          # eight slim shafts round a core
        a = TAU * k / 8; c, q = math.cos(a), math.sin(a); s.tube([(c * .66, 1.05, q * .66), (c * .64, T + jag(k) * .8, q * .64)], .17, 'tstone', n=5, cap0=False, cap1=i > 0)
    [s.belt((0, y, 0), .78, .78, .26, .10, 'tdark', n=8) for y in (4.0, 7.0) if y < T - .8]
    if i == 0:
        s.rings([oc(.80, 9.3), oc(.92, 9.45), oc(.86, 9.6), oc(1.18, 10.15), oc(1.30, 10.25), oc(1.30, 10.5)], 'tdark', cap0=False, crease=20)
        for k in range(4):                      # a stag's head on each side under it; what's left of the vault's ribs over it
            with s.at((0, 0, 0), (0, 90 * k, 0)):
                stag(s, (0, 9.55, .86), .42); s.tube([(.55, 10.3, .55), (.95, 11.3, .95), (1.65, 12.3, 1.65), (2.25 - .5 * (k % 2), 12.85 - .3 * (k % 2), 2.25 - .5 * (k % 2))], [.42, .36, .33, .30], 'tstone', n=5, cap1='tdark')
    elif i == 1:
        [s.box((x, .3, z), (w, .6, w * .8), 'tstone' if w > .8 else 'tdark', rot=(8, a, 12)) for x, z, w, a in ((1.7, .5, 1.0, 20), (-1.5, 1.0, .7, 60), (.4, -1.8, .8, 10))]
    else:
        with s.at((.75, 1.95, .1), (0, 0, -58)):
            s.rings([oc(.62, 0), oc(.64, 2.9), [(x, y + .5 * noise(k * 1.3, 1, 2, 3), z) for k, (x, y, z) in enumerate(oc(.62, 3.6))]], 'tstone', cap0='tdark', cap1='tdark', crease=20); s.belt((0, 1.5, 0), .66, .66, .26, .10, 'tdark', n=8)
        [s.box((x, .25, z), (w, .5, w * .8), 'tdark', rot=(8, a, 12)) for x, z, w, a in ((-1.5, .7, .8, 40), (-.6, -1.6, .6, 10))]


@prop(F, 48, n=2, ground=None)
def Span(s, i):
    """The arch from one pillar to the next, 16 m apart along x, springing at 10.4: 0 whole, a lantern under its point; 1 only its two ends. @Stone, Dark; Glow."""
    mats(s, 3); H = 7.35; rise = 6.4; cx = (rise * rise - H * H) / (2 * H); R = cx + H; a1 = math.atan2(rise, -cx); y0 = 10.4; m = 9
    for q in (-1, 1):
        stop = m if i == 0 else (4 if q < 0 else 3); P = [vec(q * (cx + R * math.cos(lerp(math.pi, a1, k / m))), y0 + R * math.sin(lerp(math.pi, a1, k / m)), 0) for k in range(stop + 1)]; out = [(p - vec(q * cx, y0, 0)) / np.linalg.norm(p - vec(q * cx, y0, 0)) for p in P]
        sec = lambda p, o, f=1.0: [p + o * a * f + vec(0, 0, b * f) for a, b in ((-.34, -.18), (-.34, .18), (-.16, .36), (.34, .42), (.34, -.42), (-.16, -.36))]; s.rings([sec(p, o) for p, o in zip(P, out)], 'tstone', cap0=False, cap1='tdark', crease=25)
        [s.rings([sec(lerp(P[k], P[k + 1], t), out[k], 1.10) for t in (.15, .6)], 'tdark', crease=25) for k in range(1, stop, 2)]
        if i:
            [s.box(tuple(P[-1] + np.array(o)), (.5, .45, .5), 'tdark', rot=r) for o, r in (((-q * .2, .25, .1), (20, 30, 40)), ((q * .1, .4, -.15), (10, 70, 10)))]
    if i == 0:
        top = y0 + rise; s.rings([[(a * w, y, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((top - .7, .22, .40), (top - .4, .42, .52), (top + .35, .48, .52), (top + .6, .24, .30))], 'tdark', crease=20); s.tube([(0, top - .6, 0), (0, top - 3.0, 0)], .04, 'iron', n=4); y = top - 4.3
        s.rings([s.ring((0, yy, 0), r, r, 6) for r, yy in ((.08, y - .15), (.42, y), (.46, y + .1))], 'iron', crease=20); s.rings([s.ring((0, yy, 0), r, r, 6) for r, yy in ((.50, y + 1.0), (.10, y + 1.45))], 'iron', crease=20); [s.tube([(.42 * math.cos(a), y + .05, .42 * math.sin(a)), (.46 * math.cos(a), y + 1.02, .46 * math.sin(a))], .035, 'iron', n=3) for a in np.arange(6) * TAU / 6]; flame(s, (0, y + .1, 0), .85, .24)


# ------------------------------------------------------------------ let into the floor (no higher than a finger)
@prop(F, 48, n=2, ground=None)
def Mosaic(s, i):
    """A floor somebody was proud of, 7 across: 0 a stag's head in a star of twelve points; 1 a ring of crowns round the moon. Bits of it are gone. Glow."""
    mats(s, 9); s.paint('blue', 'stone', C(.34, .30, .56), crack=3.0); s.paint('pale', 'stone', C(.62, .58, .70), crack=3.0); r = np.random.default_rng(30 + i); y = .020
    def flat(P, m, h=y):
        a = sum(P[k][0] * P[(k + 1) % len(P)][1] - P[(k + 1) % len(P)][0] * P[k][1] for k in range(len(P))); s.mesh(np.array([(x, h, -z) for x, z in P]), [tuple(range(len(P))) if a > 0 else tuple(range(len(P)))[::-1]], m, orient=False)
    pol = lambda q, a: (q * math.cos(a), q * math.sin(a)); N = 24
    for k in range(N):
        a, b = TAU * k / N, TAU * (k + 1) / N
        for q0, q1, m in ((3.05, 3.40, 'gold' if k % 2 else 'old'), (2.55, 3.05, ('blue', 'king')[k % 2]), (0, 2.55, 'kingd')):
            if r.random() < (.10 if q0 else 0):
                continue
            flat([pol(q0, a), pol(q1, a), pol(q1, b), pol(q0, b)] if q0 else [(0, 0), pol(q1, a), pol(q1, b)], m)
    if i == 0:
        [flat([pol(.95, TAU * (k - .5) / 12), pol(2.50, TAU * k / 12), pol(.95, TAU * (k + .5) / 12)], ('gold', 'pale')[k % 2], y + .006) for k in range(12)]; flat([pol(1.05, TAU * k / 18) for k in range(18)], 'blue', y + .010); flat([(-.20, -.62), (.20, -.62), (.30, -.10), (.42, .22), (0, .36), (-.42, .22), (-.30, -.10)], 'pale', y + .015)
        for q in (-1, 1):
            [flat([(q * a, b), (q * c, d), (q * (c + e), d + .03), (q * (a + e), b + .03)], 'pale', y + .015) for a, b, c, d, e in ((.14, .30, .34, .70, .09), (.34, .60, .66, .78, .08), (.30, .62, .26, .92, .08), (.40, .20, .70, .30, .02))]; flat([(q * .10 + .05 * math.cos(a), .04 + .05 * math.sin(a)) for a in np.linspace(0, TAU, 7)[:-1]], 'glow', y + .020)
    else:
        flat([pol(.90, TAU * k / 18) for k in range(18)], 'pale', y + .008); flat([(.30 + .72 * math.cos(TAU * k / 16), .16 + .72 * math.sin(TAU * k / 16)) for k in range(16)], 'kingd', y + .014)
        for k in range(8):
            a = TAU * k / 8 + .39; c, q = math.cos(a), math.sin(a); X = lambda u, v: (c * (1.72 + v) - q * u, q * (1.72 + v) + c * u); flat([X(-.34, -.22), X(.34, -.22), X(.42, .30), X(.20, .06), X(0, .38), X(-.20, .06), X(-.42, .30)], 'gold', y + .008); flat([X(-.06, -.16), X(.06, -.16), X(.06, -.05), X(-.06, -.05)], 'glow', y + .014)


@prop(F, 32, n=3, ground=None)
def Fissure(s, i):
    """A crack in the floor with the light of whatever's under it, 7 m, branching. Glow."""
    mats(s, 9); r = np.random.default_rng(50 + i)
    def run(P, w, d=0):
        n = len(P); L, R_ = [], []
        for k, p in enumerate(P):
            a = P[min(k + 1, n - 1)] - P[max(k - 1, 0)]; a = np.array([-a[1], a[0]]) / max(.01, np.linalg.norm(a)); q = w * (1 - abs(2 * k / (n - 1) - .8)) if n > 2 else w; q = max(.02, q); L.append(p + a * q); R_.append(p - a * q)
        for k in range(n - 1):
            for f, h, m in ((1.9, .010, 'void'), (1.0, .016, 'glow')):
                c = [(P[k] + (L[k] - P[k]) * f), (P[k] + (R_[k] - P[k]) * f), (P[k + 1] + (R_[k + 1] - P[k + 1]) * f), (P[k + 1] + (L[k + 1] - P[k + 1]) * f)]; V = np.array([(x, h, z) for x, z in c]); nrm = np.cross(V[2] - V[0], V[3] - V[1]); s.mesh(V, [(0, 1, 2, 3) if nrm[1] > 0 else (3, 2, 1, 0)], m, orient=False)
        if d < 2:
            for k in range(1, n - 1, 2):
                a = r.uniform(.5, 1.1) * (1 if r.random() < .5 else -1); v = P[k + 1] - P[k]; v = np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)]); run([P[k], P[k] + v * .9 + r.uniform(-.2, .2, 2), P[k] + v * 1.7 + r.uniform(-.3, .3, 2)], w * .45, d + 1)
    z = np.linspace(-3.4, 3.4, 9); run([np.array([r.uniform(-.55, .55), q]) for q in z], .10)


# ------------------------------------------------------------------ the way to the throne
@prop(F, 48, n=3, ground=None)
def Carpet(s, i):
    """8 m of the king's carpet, 3.4 wide, lying in waves no higher than a finger, gold down both edges and a crown every 8 m (1 a tear in it, 2 its end, in rags). Runs along z. Cloth."""
    mats(s, 9); W, n, m = 1.55, 8, 8; r = np.random.default_rng(970 + i); y = lambda x, z: .022 + .022 * noise(x * 1.1 + 7, 0, z * .8 + 3 * i, 4); z1 = 4.0
    def strip(x0, x1, mat, h=0.0, cut=None):
        for k in range(n):
            a, b = -4 + 8 * k / n, -4 + 8 * (k + 1) / n
            if i == 2 and b > 3.1:
                b = 2.2 + 1.6 * noise(x0 * 2.3 + 4, 0, 0, 9)
                if b <= a:
                    continue
            if cut and cut(( x0 + x1) / 2, (a + b) / 2):
                continue
            quad(s, (x0, y(x0, b) + h, b), (x1, y(x1, b) + h, b), (x1, y(x1, a) + h, a), (x0, y(x0, a) + h, a), mat)
    X = np.linspace(-W, W, 7); tear = (lambda x, z: x > .4 and abs(z - 1.2) < .8 + .6 * (x - .4)) if i == 1 else None; [strip(a, b, 'cloth', cut=tear) for a, b in zip(X[:-1], X[1:])]; [strip(q * W + min(0, q * .16), q * W + max(0, q * .16), 'gold', .004) for q in (-1, 1)]; [strip(q * (W - .30) - .04, q * (W - .30) + .04, 'gold', .010, cut=tear) for q in (-1, 1)]
    if i != 2:
        for z, k in ((0, 1.0),):
            P = [(-.62, -.42), (.62, -.42), (.78, .50), (.38, .10), (0, .72), (-.38, .10), (-.78, .50)]; V = np.array([(a * k, y(a, z + b) + .014, z - b * k) for a, b in P]); s.mesh(V, [(0, 1, 2, 3, 4, 5, 6)], 'gold', orient=False); [s.mesh(np.array([(x + e * math.cos(a), y(x, z) + .020, z - .18 + e * math.sin(a)) for a in np.linspace(0, -TAU, 7)[:-1] for e in (.10,)]), [tuple(range(6))], 'glow', orient=False) for x in (-.36, 0, .36)]


@prop(F, 32, ground=None)
def Apse(s):
    """The throne's end of the hall: a cell 8 square and 18 high hollowed out of the wall, its mouth at z 4. A stepped dais, ribs closing overhead, a rose of violet glass, and under it the seat: a great stag's skull with the crown still hanging in the air over nobody. @Stone, Dark; Glow, Pane, Cloth."""
    mats(s, 3); T = lambda a, r, y, z0=.2: (r * math.sin(a), y, z0 - r * math.cos(a)); n = 10; A = np.linspace(-math.pi / 2, math.pi / 2, n + 1); R0 = 3.05
    lining(s, [[T(a, R0, y) for a in A] for y in np.linspace(1.0, 13.0, 5)], 'tstone', lambda p: (0, p[1], 1.2)); lining(s, [[T(a, R0 * math.cos(b), 13.0 + 4.0 * math.sin(b)) for a in A] for b in np.linspace(0, math.pi / 2 * .98, 5)], 'tdark', lambda p: (0, 12.0, 1.5))
    for q in (-1, 1):                           # the sides of its mouth, and the wall over it
        quad(s, *(((-R0, 0, .2), (-R0, 0, 3.4), (-R0, 13.0, 3.4), (-R0, 13.0, .2)) if q > 0 else ((R0, 0, 3.4), (R0, 0, .2), (R0, 13.0, .2), (R0, 13.0, 3.4))), 'tstone'); quad(s, *(((-4, 0, 3.4), (-R0, 0, 3.4), (-R0, 18, 3.4), (-4, 18, 3.4)) if q > 0 else ((R0, 0, 3.4), (4, 0, 3.4), (4, 18, 3.4), (R0, 18, 3.4))), 'tstone')
        s.rings([[(q * 3.55 + a * w, y, 3.35 + b * d) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, w, d in ((0, .60, .95), (.7, .56, .90), (.9, .44, .62), (9.0, .42, .60), (9.3, .56, .80), (9.7, .58, .84))], 'tdark', cap0=False, crease=20); [s.tube([(q * 3.55 + a * .30, 1.0, 3.95 + .12 * (a == 0)), (q * 3.55 + a * .30, 9.2, 3.95 + .12 * (a == 0))], .17, 'tstone', n=6, cap0=False, cap1=False) for a in (-1, 0, 1)]
    P = arch(2 * R0, 8.2, 8, 0, 6.2)[1:-1]; Q = [p for p in P if p[1] >= 9.6]; L = [(-R0, 9.6)] + [p for p in Q if abs(p[0]) < R0 - .01] + [(R0, 9.6)]          # its pointed mouth
    for a, b in zip(L[:-1], L[1:]):
        quad(s, (a[0], a[1], 3.4), (b[0], b[1], 3.4), (b[0], 18, 3.4), (a[0], 18, 3.4), 'tstone'); quad(s, (b[0], b[1], 3.4), (a[0], a[1], 3.4), (a[0], a[1], .6), (b[0], b[1], .6), 'tdark')
    s.rings([[(p[0] * f, 9.6 + (p[1] - 9.6) * f + g, 3.4 + e) for f, g, e in ((1.0, 0, 0), (1.0, 0, .55), (1.10, .1, .55), (1.18, .15, 0))] for p in L], 'tdark', closed=True, cap0=False, cap1=False, crease=25); moulding(s, ((3.4, 16.9), (3.85, 17.2), (3.85, 17.6), (3.4, 17.8)), n=2); [s.box((x, 18.6, 3.45), (.95, 1.6, .7), 'tstone', taper=(.92, .9)) for x in (-3.2, -1.6, 0, 1.6, 3.2)]; quad(s, (-4, 18, 3.8), (4, 18, 3.8), (4, 18, -4), (-4, 18, -4), 'tdark'); stag(s, (0, 15.2, 3.5), 1.05)
    for k in range(5):                          # ribs climbing the back and meeting overhead
        a = A[1 + 2 * k]; s.tube([T(a, R0 - .06, y) for y in (1.0, 7.0, 13.0)] + [T(a, (R0 - .06) * math.cos(b), 13.0 + 3.95 * math.sin(b)) for b in (.4, .8, 1.2, 1.5)], .15, 'tdark', n=5, cap0=False)
    for k, (w, d, h) in enumerate(((3.05, 3.9, .42), (2.75, 3.1, .42), (2.45, 2.35, .42))):        # the dais, a step to every hand of the clock
        y = .42 * k; O = [(-w, d)] + [(lerp(-w, w, u), d + .35 * math.sin(math.pi * u)) for u in (.25, .5, .75)] + [(w, d), (w, -2.8), (-w, -2.8)]; s.rings([[(x, yy, z) for x, z in O] for yy in (y, y + h - .08, y + h)], 'tdark' if k % 2 == 0 else 'tstone', cap0=False, crease=20); s.tube([(x, y + h, z) for x, z in O[:5]], .05, 'gold', n=4)
    # the rose: rings of stone, twelve petals of glass round one
    c = vec(0, 9.3, -2.62); s.ringtube(tuple(c), 1.95, .20, 'tdark', n=18, k=5); s.ringtube(tuple(c), .62, .11, 'tdark', n=12, k=4); s.mesh(np.array([(c[0] + .56 * math.cos(a), c[1] + .56 * math.sin(a), c[2] + .02) for a in np.linspace(0, TAU, 13)[:-1]]), [tuple(range(12))], 'glow', orient=False)
    for k in range(12):
        a, b = TAU * k / 12 + .05, TAU * (k + 1) / 12 - .05; m = (a + b) / 2; V = [(r * math.cos(t), r * math.sin(t)) for r, t in ((.70, a), (1.45, a), (1.82, m), (1.45, b), (.70, b))]; s.mesh(np.array([(c[0] + x, c[1] + y, c[2] + .02) for x, y in V]), [(0, 1, 2, 3, 4)], 'pane' if k % 2 else 'glow', orient=False); t = TAU * k / 12; s.tube([c + [.62 * math.cos(t), .62 * math.sin(t), .05], c + [1.9 * math.cos(t), 1.9 * math.sin(t), .05]], .06, 'tdark', n=4)
    # the seat: a stag's skull big enough to sit in, its antlers the back of it
    with s.at((0, 1.26, -.75)):
        s.box((0, .22, .1), (2.6, .44, 2.2), 'kingd', taper=(.94, .94)); s.box((0, .62, 0), (1.9, .42, 1.6), 'bone', bevel=.08, taper=(1.05, 1.05)); s.box((0, .88, .05), (1.55, .14, 1.35), 'cloth', bevel=.05)
        s.rings([s.ring((0, y, z), w, d, 10, power=2.6) for y, w, d, z in ((.6, .95, .34, -.80), (1.6, 1.12, .40, -.86), (2.6, 1.22, .46, -.94), (3.3, 1.02, .44, -.98), (3.7, .60, .34, -1.0))], 'bone', cap0=False, crease=45); [s.blob((q * .52, 2.75, -.50), (.27, .34, .16), 'void', n=9, k=4) for q in (-1, 1)]; [s.blob((q * .52, 2.72, -.38), (.10, .12, .06), 'glow', n=7, k=4) for q in (-1, 1)]; s.mesh(np.array([(-.20, 1.35, -.42), (.20, 1.35, -.42), (0, 2.0, -.42)]), [(0, 1, 2)], 'void', orient=False)
        for q in (-1, 1):
            P = bend([(q * .55, 3.35, -.95), (q * 1.35, 3.9, -1.05), (q * 1.95, 4.9, -.85), (q * 1.55, 6.1, -.70)], 7); s.tube(P, [.24, .22, .20, .18, .15, .12, .08, .02], 'bone', n=6); [s.tube([P[a], np.array(P[a]) + np.array(b) * .55 + [0, 0, .06], np.array(P[a]) + b], [.13, .10, .01], 'bone', n=5) for a, b in ((1, (q * .55, .10, .35)), (2, (-q * .10, 1.05, .20)), (4, (q * .55, .55, .18)), (5, (-q * .55, .50, .10)))]
            s.tube(bend([(q * 1.15, .5, -.5), (q * 1.25, 1.35, -.2), (q * 1.22, 1.45, .55), (q * 1.18, 1.05, .85)], 5), [.20, .21, .20, .18, .17, .12], 'bone', n=6); [s.spike((q * (1.10 + .10 * k), 1.12, .86), (q * (1.10 + .10 * k), .78, .98), .05, 'bone', n=4, steps=1) for k in range(3)]
        with s.at((0, 5.35, -.45), (14, 0, 6)):
            crown(s, (0, 0, 0), .62, .95)
        s.blob((0, 1.9, .0), (.17, .22, .17), 'glow', n=8, k=5)
    for q in (-1, 1):                           # a tall candlestick either side, all burnt down but one
        x, z = q * 2.25, 1.75; s.rings([s.ring((x, y, z), r, r, 8) for r, y in ((.36, .84), (.30, .92), (.09, 1.0), (.07, 2.4), (.16, 2.5), (.07, 2.6), (.07, 3.6), (.30, 3.75), (.32, 3.82))], 'iron', cap0=False, crease=40); flame(s, (x, 3.82, z), .95, .26)
    for q in (-1, 1):                           # and his colours, in rags
        banner(s, (q * 2.35, 12.6, -1.35), 1.3, 5.4, q * -38, seed=3 + q)


def banner(s, at, w, h, yaw=0, seed=0, n=5, z=.06):
    """A flag that has hung too long: its foot in tatters of different lengths, a crown sewn on."""
    r = np.random.default_rng(980 + seed)
    with s.at(tuple(at), (0, yaw, 0)):
        L = [h * r.uniform(.62, 1.0) for _ in range(n)]; X = np.linspace(-w / 2, w / 2, n + 1); m = 4; wz = lambda x, y: z + .07 * math.sin(x * 4.3 / w + y * 1.1 + seed) * min(1, -y / 1.2)
        for k in range(n):
            for j in range(m):
                a, b = -h * .56 * j / m, -h * .56 * (j + 1) / m; q = ((X[k], a), (X[k], b), (X[k + 1], b), (X[k + 1], a)); [s.mesh(np.array([(x, y, wz(x, y)) for x, y in q]), [(0, 1, 2, 3) if e > 0 else (3, 2, 1, 0)], 'cloth', orient=False) for e in (1, -1)]
            y0, x0, x1 = -h * .56, X[k], X[k + 1]; t = (x1 - x0) * .16; V = np.array([(x0, y0, wz(x0, y0)), (x0 + t, -L[k], wz(x0, -L[k])), (x1 - t * 2, -L[k] + .3, wz(x1, -L[k])), (x1, y0, wz(x1, y0))]); [s.mesh(V, [(0, 1, 2, 3) if e > 0 else (3, 2, 1, 0)], 'clothd', orient=False) for e in (1, -1)]
        s.tube([(-w / 2 - .25, .04, z), (w / 2 + .25, .04, z)], .055, 'iron', n=5); [s.blob((q * (w / 2 + .30), .04, z), .10, 'gold', n=6, k=4) for q in (-1, 1)]; k = w * .30; P = [(-.62, -.42), (.62, -.42), (.78, .50), (.38, .10), (0, .72), (-.38, .10), (-.78, .50)]; s.mesh(np.array([(a * k, -h * .26 + b * k, wz(a * k, -h * .26) + .05) for a, b in P]), [tuple(range(7))], 'gold', orient=False)


# ------------------------------------------------------------------ along the walls
@prop(F, 48, n=3, behind=WALL)
def Banner(s, i):
    """The king's colours on a wall, its rod at y 0 and on two brackets: 2.1 across, 4 to 6 long. Cloth."""
    mats(s, 9); banner(s, (0, 0, .28), 2.1, (5.6, 4.6, 6.2)[i], seed=10 + i); [s.tube([(q * .85, .30, 0), (q * .85, .22, .22), (q * .85, .06, .34)], .05, 'iron', n=4) for q in (-1, 1)]


@prop(F, 64, n=2, behind=WALL)
def Sconce(s, i):
    """A light on a wall, its bracket at y 0: 0 an iron antler with a bowl in its fork; 1 a gauntlet holding up a cage. Glow."""
    mats(s, 9); s.slab([(0, -.55), (.20, -.30), (.24, .20), (0, .50), (-.24, .20), (-.20, -.30)], .08, 'iron', c=(0, 0, .04))
    if i == 0:
        P = bend([(0, -.20, .06), (0, -.30, .50), (0, .05, .85), (0, .35, .80)], 5); s.tube(P, [.09, .08, .08, .07, .07, .09], 'old', n=6); [s.tube([P[2], np.array(P[2]) + [q * .30, .20, .10], np.array(P[2]) + [q * .36, .62, .12]], [.06, .05, .01], 'old', n=5) for q in (-1, 1)]; s.rings([s.ring((0, y, .80), r, r, 9) for r, y in ((.10, .34), (.30, .50), (.35, .66), (.27, .66), (.20, .54))], 'iron', crease=40); flame(s, (0, .56, .80), .95, .24)
    else:
        s.tube([(0, -.05, .06), (0, -.02, .55), (0, .10, .78)], [.13, .14, .13], 'iron', n=7); None; s.blob((0, .20, .84), (.15, .15, .13), 'iron', n=7, k=5); [s.tube([(x, .22, .96), (x, .10, 1.02), (x, .02, .92)], .042, 'iron', n=4) for x in (-.10, -.03, .04, .11)]; s.tube([(0, -.10, .92), (0, .62, .92)], .05, 'wood', n=5)
        s.rings([s.ring((0, y, .92), r, r, 6) for r, y in ((.10, .58), (.24, .66), (.24, .72))], 'iron', crease=20); [s.tube([(.21 * math.cos(a), .70, .92 + .21 * math.sin(a)), (.25 * math.cos(a), 1.15, .92 + .25 * math.sin(a)), (.05 * math.cos(a), 1.50, .92 + .05 * math.sin(a))], .028, 'iron', n=3) for a in np.arange(6) * TAU / 6]; flame(s, (0, .72, .92), .62, .16)


@prop(F, 48, n=3)
def King(s, i):
    """One of the hollow kings, 5.4 m, on a plinth: 0 a stag leaning on his sword, 1 a bear with a hammer, 2 an owl with a book. There's a hole through each where a heart was, and a light in it; the crowns have come off and hang there. Glow, Gold's painted on."""
    mats(s, 9); m, d = 'king', 'kingd'; s.rings([[(a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, 1.0), (.16, 1.0), (.26, .84), (.82, .80), (.94, .94), (1.08, .94))], 'tdark', cap0=False, crease=20)
    wide = (1.0, 1.22, 1.06)[i]
    with s.at((0, 1.08, 0)):
        # a robe to the ground, its folds; the hole is cut by ending the body in a ring of ribs round a light
        s.rings([s.ring((0, y, z), rx * wide, rz * wide, 14, shape=lambda a, p, y=y: p * (1 + (.10 if y < 1.0 else .04) * math.cos(a * 7))) for y, rx, rz, z in ((0, .78, .70, 0), (.35, .66, .60, 0), (1.15, .50, .46, 0), (1.62, .47, .43, .02))], m, cap0=False, cap1=d, crease=50)
        for k in range(8):                      # ribs of stone round where the heart was
            a = TAU * k / 8 + .2; c, q = math.cos(a), math.sin(a)
            if abs(a - math.pi / 2) > .5:
                s.tube([(c * .44 * wide, 1.60, q * .40 * wide), (c * .52 * wide, 1.98, q * .46 * wide), (c * .46 * wide, 2.40, q * .40 * wide)], .075, m, n=5)
        s.blob((0, 1.98, .0), (.22, .27, .22), 'glow', n=8, k=5); s.tube([(0, 1.62, 0), (0, 2.40, 0)], .035, 'glow', n=4)
        s.rings([s.ring((0, y, z), rx * wide, rz * wide, 12) for y, rx, rz, z in ((2.34, .50, .42, 0), (2.62, .60, .46, 0), (2.86, .50, .40, .02), (3.02, .24, .24, .05))], m, cap0=d, crease=45); s.ringtube((0, 2.90, .02), .46 * wide, .16, d, n=12, k=5, rot=(90, 0, 0), sy=.84)          # a fur collar
        [s.tube(bend([(q * .55 * wide, 2.72, 0), (q * .82 * wide, 2.05, .12), (q * (.46 if i != 2 else .52), 1.72, .62)], 4), [.22, .22, .24, .22, .15], m, n=7) for q in (-1, 1)]
        if i == 0:
            s.tube([(0, 2.95, .05), (0, 3.28, .16)], [.20, .18], m, n=7); stag(s, (0, 3.42, .12), .60, tilt=14); s.tube([(0, .02, .78), (0, 1.62, .74)], [.02, .085], 'iron', n=4, flat=(1, .4)); s.box((0, 1.66, .74), (.78, .12, .14), 'gold', bevel=.03); s.tube([(0, 1.70, .74), (0, 2.04, .74)], .06, 'wood', n=5); s.blob((0, 2.10, .74), .10, 'gold', n=7, k=4); [s.blob((q * .13, 1.86, .74), (.14, .12, .13), m, n=7, k=4) for q in (-1, 1)]; top = 4.85
        elif i == 1:
            s.blob((0, 3.38, .10), (.44, .40, .42), m, n=10, k=6); s.tube([(0, 3.30, .42), (0, 3.26, .74)], [.22, .17], m, n=7); s.blob((0, 3.36, .77), (.08, .06, .05), 'void', n=6, k=3); [s.blob((q * .34, 3.72, .02), (.13, .14, .08), m, n=7, k=4) for q in (-1, 1)]; [s.blob((q * .17, 3.47, .46), (.055, .05, .04), 'glow', n=6, k=3) for q in (-1, 1)]
            s.tube([(.62, 0, .70), (.40, 2.9, .66)], .065, 'wood', n=6); s.box((.64, .28, .70), (.52, .56, .92), 'iron', bevel=.07); None; [s.blob((x, y, z), (.16, .14, .16), m, n=7, k=4) for x, y, z in ((.50, 1.72, .66), (-.02, 1.70, .72))]; top = 4.05
        else:
            s.blob((0, 3.42, .08), (.46, .44, .40), m, n=10, k=6); [s.ringtube((q * .20, 3.46, .42), .17, .055, d, n=10, k=4) for q in (-1, 1)]; [s.blob((q * .20, 3.46, .43), (.10, .10, .05), 'glow', n=8, k=4) for q in (-1, 1)]; s.spike((0, 3.38, .44), (0, 3.18, .58), .085, 'gold', n=4, steps=2); [s.spike((q * .28, 3.72, .06), (q * .46, 4.12, -.02), .13, m, n=5, steps=2) for q in (-1, 1)]
            s.box((0, 1.70, .74), (.95, .10, .62), 'kingd', rot=(38, 0, 0)); [s.box((q * .22, 1.77, .72), (.42, .05, .54), 'page', rot=(38, 0, q * -8)) for q in (-1, 1)]; [s.slab([(0, 0), (q * .34, -.3), (q * .50, -1.2), (q * .30, -1.9), (q * .06, -1.3)], .10, d, c=(q * .56 * wide, 2.78, -.12), rot=(0, q * -20, 0)) for q in (-1, 1)]; top = 4.25
        with s.at((.05, top, .05), (8, 0, -9)):
            crown(s, (0, 0, 0), .36, .52)


@prop(F, 48, n=2)
def Brazier(s, i):
    """A cold fire to stand in a corner: 0 a bowl on three stag's legs; 1 a heap of candles that have run together. 1.4 across, 3 high. Glow."""
    mats(s, 9)
    if i == 0:
        s.rings([s.ring((0, y, 0), r, r, 10) for r, y in ((.22, 1.05), (.55, 1.25), (.72, 1.60), (.76, 1.72), (.62, 1.72), (.48, 1.50))], 'iron', crease=40); s.belt((0, 1.55, 0), .72, .72, .12, .05, 'gold', n=10); flame(s, (0, 1.45, 0), 1.9, .50, 7)
        for k in range(3):
            a = TAU * k / 3; q = vec(math.sin(a), 0, math.cos(a)); s.tube([q * .30 + [0, 1.30, 0], q * .66 + [0, .95, 0], q * .52 + [0, .45, 0], q * .72 + [0, .05, 0]], [.11, .10, .07, .09], 'iron', n=5); s.blob(tuple(q * .76 + [0, .07, 0]), (.11, .07, .11), 'iron', n=6, k=3)
    else:
        r = np.random.default_rng(6); s.blob((0, .10, 0), (.75, .22, .65), 'wax', n=10, k=4)
        for k in range(11):
            a, q = 2.4 * k, .16 + .042 * k; x, z, h = q * math.cos(a), q * math.sin(a), 1.25 - .085 * k + r.uniform(-.1, .1); s.tube([(x, 0, z), (x, h, z)], [.12, .085], 'wax', n=6); s.blob((x, h + .15, z), (.055, .15, .055), 'glow', n=5, k=4)


@prop(F, 48, n=3)
def Rubble(s, i):
    """What has come down: 0 a pillar in its drums, 1 a statue's crowned head on its side, 2 a heap of a wall with an arm of iron in it. 2.6 across, 1.4 high. @Stone, Dark."""
    mats(s, 9)
    if i == 0:
        for k, (x, z, a, e) in enumerate(((-1.0, .1, 6, 0), (.05, -.05, -5, 8), (1.15, .25, 14, -5))):
            with s.at((x, .56, z), (0, a, 90 + e)):
                s.rings([s.ring((0, y, 0), r, r, 10, shape=lambda t, p: p * (1 + .05 * math.cos(t * 5))) for r, y in ((.50, -.42), (.56, -.36), (.56, .36), (.50, .42))], 'tstone', crease=30)
        [s.box(p, d, 'tdark', rot=r) for p, d, r in (((-.2, .20, .85), (.7, .4, .5), (6, 20, 8)), ((.9, .15, -.75), (.5, .3, .6), (0, 50, 6)), ((-1.3, .18, -.7), (.6, .36, .5), (9, -30, 0)))]
    elif i == 1:
        with s.at((0, .72, 0), (0, 30, 74)):
            s.blob((0, 0, 0), (.78, .88, .80), 'king', n=10, k=6); s.tube([(0, -.15, .55), (0, -.28, 1.15), (0, -.30, 1.35)], [.44, .32, .20], 'king', n=8); [s.blob((q * .34, .16, .70), (.14, .10, .08), 'void', n=7, k=3) for q in (-1, 1)]; [s.tube([(q * .5, .6, 0), (q * .85, .95, 0)], [.20, .03], 'king', n=5) for q in (-1, 1)]; crown(s, (0, .62, 0), .62, .62, jewels=False)
        [s.box(p, d, 'tdark', rot=r) for p, d, r in (((1.1, .2, .5), (.7, .4, .5), (6, 20, 8)), ((-1.1, .15, -.4), (.5, .3, .6), (0, 50, 6)))]
    else:
        r = np.random.default_rng(8); s.blob((0, .15, 0), (1.35, .75, 1.05), 'tdark', n=10, k=4, crease=25); [s.box((r.uniform(-1.1, 1.1), .35 + .5 * r.random(), r.uniform(-.8, .8)), (r.uniform(.4, .9), .36, r.uniform(.4, .7)), 'tstone' if k % 2 else 'tdark', rot=(r.uniform(-20, 20), r.uniform(0, 90), r.uniform(-20, 20))) for k in range(8)]; s.tube([(.3, .7, .2), (.45, 1.25, .35), (.40, 1.50, .55)], [.12, .11, .09], 'iron', n=6); [s.tube([(.40 + .05 * k, 1.52, .56), (.42 + .07 * k, 1.75, .66)], .032, 'iron', n=4) for k in (-2, -1, 0, 1)]


@prop(F, 48, n=3)
def Armour(s, i):
    """A suit with nobody in it, on guard (2.4 m, its light where a head should be): 0 at ease with a halberd, 1 slumped against the wall, 2 a rack of what they carried. Glow, Cloth."""
    mats(s, 9)
    if i < 2:
        lean = 0 if i == 0 else -1; s.box((0, .06, 0), (1.0, .12, .8), 'tdark')
        with s.at((0, .12 if i == 0 else .02, 0 if i == 0 else -.1), (0 if i == 0 else -8, 0, 0)):
            y = 0 if i == 0 else -.55
            for q in (-1, 1):
                if i == 0:
                    s.tube([(q * .18, .06, 0), (q * .17, .52, .02), (q * .16, .98, 0)], [.10, .12, .15], 'iron', n=6); s.blob((q * .18, .05, .08), (.10, .07, .17), 'iron', n=6, k=3); s.blob((q * .17, .54, .07), (.12, .11, .09), 'old', n=6, k=4)
                else:
                    s.tube([(q * .20, .30, .05), (q * .26, .36, .55), (q * .28, .08, .92)], [.15, .12, .09], 'iron', n=6); s.blob((q * .28, .08, 1.02), (.09, .13, .08), 'iron', n=6, k=3)
                s.blob((q * .40, 1.72 + y, 0), (.20, .17, .20), 'iron', n=8, k=4); s.belt((q * .40, 1.66 + y, 0), .19, .19, .06, .03, 'gold', n=8)
            s.rings([s.ring((0, yy + y, 0), a, b, 10) for yy, a, b in ((.92, .30, .22), (1.10, .24, .19), (1.45, .35, .27), (1.72, .33, .25), (1.84, .17, .16))], 'iron', cap0='void', cap1='void', crease=45); s.slab([(-.22, 0), (.22, 0), (.17, -.72), (.03, -.60), (-.04, -.78), (-.18, -.66)], .04, 'cloth', c=(0, 1.02 + y, .20)); s.blob((0, 1.90 + y, 0), (.13, .10, .13), 'glow', n=7, k=4)
            with s.at((0, 2.22 + y + (.06 if i == 0 else -.10), .04 if i == 0 else .12), (0 if i == 0 else 24, 10, 6)):          # the helm, hanging where it was worn
                s.rings([s.ring((0, yy, z), a, b, 9) for yy, a, b, z in ((-.20, .16, .18, .02), (-.02, .19, .22, .01), (.16, .17, .19, 0), (.27, .07, .08, 0))], 'iron', cap0='void', crease=40); s.box((0, .02, .215), (.26, .05, .05), 'void'); [s.tube(bend([(q * .15, .16, 0), (q * .34, .30, 0), (q * .36, .56, .06)], 3), [.05, .045, .035, .005], 'old', n=5) for q in (-1, 1)]; [s.blob((q * .07, .02, .235), (.03, .02, .01), 'glow', n=5, k=3) for q in (-1, 1)]
            if i == 0:
                s.tube([(-.44, 1.62, 0), (-.56, 1.22, .10), (-.50, 1.14, .36)], [.11, .10, .08], 'iron', n=6); s.tube([(.44, 1.62, 0), (.58, 1.25, .12), (.52, 1.30, .38)], [.11, .10, .08], 'iron', n=6); s.tube([(.52, 0, .42), (.52, 2.75, .42)], .035, 'wood', n=5); s.slab([(0, 0), (.42, .10), (.48, .42), (.36, .70), (0, .56)], .04, 'iron', c=(.54, 2.05, .42)); s.spike((.52, 2.7, .42), (.52, 3.2, .42), .05, 'iron', n=4, steps=1)
            else:
                s.tube([(-.42, 1.10, 0), (-.62, .62, .2), (-.56, .22, .45)], [.11, .10, .08], 'iron', n=6); s.tube([(.42, 1.10, 0), (.60, .70, .25), (.30, .50, .52)], [.11, .10, .08], 'iron', n=6); s.tube([(-1.05, .06, .75), (.95, .10, .98)], .035, 'wood', n=5)
    else:
        [s.box((q * 1.0, .8, -.05), (.14, 1.6, .5), 'wood') for q in (-1, 1)]; [s.box((0, y, z), (2.2, .12, .12), 'wood') for y, z in ((.55, .15), (1.35, .0))]
        for k, x in enumerate((-.75, -.38, 0, .40, .78)):
            s.tube([(x, .05, .34), (x + .04 * (k % 2), 2.1 + .25 * (k % 3), -.02)], .035, 'wood', n=5); T = (x + .04 * (k % 2), 2.1 + .25 * (k % 3), -.02)
            (s.spike(T, (T[0], T[1] + .5, T[2] - .06), .07, 'iron', n=4, steps=1, flat=(1, .4)) if k % 2 == 0 else s.slab([(0, -.1), (.34, 0), (.36, .34), (0, .30)], .04, 'iron', c=(T[0], T[1] - .15, T[2])))
        s.slab([(0, .55), (.40, .40), (.38, -.10), (0, -.60), (-.38, -.10), (-.40, .40)], .08, 'iron', c=(-.35, .62, .48), rot=(-14, 6, 0), bulge=.06); s.slab([(0, .30), (.10, .05), (.32, .05), (.14, -.10), (.20, -.34), (0, -.18), (-.20, -.34), (-.14, -.10), (-.32, .05), (-.10, .05)], .04, 'gold', c=(-.35, .62, .56), rot=(-14, 6, 0))


@prop(F, 48, n=5)
def Feast(s, i):
    """What's left of the household, to stand against a wall: 0 a long table laid for nobody, 1 a bookcase half fallen, 2 a harp with a string still sounding, 3 a pew on its side and one upright, 4 a chest open on a light. Up to 3.4 across, 1.8 deep. Glow, Cloth."""
    mats(s, 9)
    if i == 0:
        s.box((0, .92, 0), (3.4, .12, 1.1), 'plank', sag=.02); [s.box((q * 1.4, .45, e * .35), (.14, .9, .14), 'wood', taper=(1.2, 1.2)) for q in (-1, 1) for e in (-1, 1)]; s.box((0, .22, 0), (2.8, .10, .12), 'wood'); s.sheet(lambda u, v: vec((v - .5) * 1.1, .995 - (.42 * max(0, abs(u - .5) * 2 - .92) / .08 if abs(u - .5) > .46 else 0), (u - .5) * 1.18), 8, 3, .015, 'cloth')
        for x in (-1.3, -.55, .55, 1.3):
            s.rings([s.ring((x, .98 + y, .28), r, r, 9) for r, y in ((.12, 0), (.20, .03), (.17, .02))], 'old', crease=40); s.rings([s.ring((x + .24, .98 + y, .10), r, r, 7) for r, y in ((.07, 0), (.025, .04), (.025, .12), (.075, .20), (.07, .28), (.055, .27), (.05, .20))], 'gold', crease=40)
        for x, h in ((-.12, .52), (.12, .40), (0, .62)):
            s.tube([(x, .98, -.15), (x, .98 + h, -.15)], .045, 'wax', n=5); s.blob((x, 1.10 + h, -.15), (.045, .13, .045), 'glow', n=5, k=4)
        s.blob((-.85, 1.10, -.18), (.26, .14, .18), 'bone', n=8, k=4); s.box((2.0, .30, .35), (.5, .08, .5), 'wood', rot=(0, 30, 62)); s.box((-.6, .46, -.95), (.55, .07, .45), 'plank'); s.box((-.6, .95, -1.15), (.55, .95, .06), 'plank', rot=(-6, 0, 0)); [s.box((-.6 + q * .22, .23, -.95 + e * .17), (.06, .46, .06), 'wood') for q in (-1, 1) for e in (-1, 1)]
    elif i == 1:
        with s.at((0, 0, .0), (0, 0, -7)):
            s.box((0, 1.5, -.28), (2.2, 3.0, .06), 'wood'); [s.box((q * 1.1, 1.5, 0), (.10, 3.0, .56), 'wood') for q in (-1, 1)]; [s.box((0, y, 0), (2.2, .08, .54), 'plank') for y in (.08, .85, 1.62, 2.38, 3.0)]; r = np.random.default_rng(3)
            for y in (.12, .89, 1.66, 2.42):
                x = -.98
                while x < .9:
                    w, h = r.uniform(.07, .15), r.uniform(.38, .60)
                    if r.random() < .72:
                        s.box((x + w / 2, y + h / 2, .02), (w * .92, h, .38), ('book', 'book2', 'cloth', 'old')[r.integers(4)], rot=(0, 0, r.uniform(-9, 3)))
                    x += w + (.10 if r.random() < .25 else .01)
        [s.box((x, .06, z), (.42, .10, .30), m, rot=(0, a, 0)) for x, z, a, m in ((.7, .75, 30, 'book'), (1.15, .60, -20, 'book2'), (.2, .85, 70, 'cloth'))]; s.box((-.5, 1.95, .75), (.34, .05, .26), 'book', rot=(24, 30, 0)); [s.box((-.5 + q * .09, 1.99, .75), (.17, .03, .24), 'page', rot=(24, 30, q * -10)) for q in (-1, 1)]; s.blob((-.5, 2.2, .78), .05, 'glow', n=5, k=3)
    elif i == 2:
        s.box((0, .10, 0), (1.2, .20, .8), 'wood', bevel=.05); s.tube(bend([(-.48, .2, 0), (-.62, 1.5, 0), (-.40, 2.5, 0), (-.10, 2.75, 0)], 6), [.13, .12, .11, .11, .12, .13, .10], 'gold', n=6); s.tube(bend([(-.12, 2.72, 0), (.22, 2.40, 0), (.55, 2.45, 0), (.72, 2.10, 0)], 5), [.12, .11, .10, .10, .10, .08], 'gold', n=6); s.tube([(-.42, .30, 0), (.72, 2.12, 0)], [.15, .11], 'wood', n=6); [s.tube([(lerp(-.32, .60, t), lerp(.52, 1.95, t), .0), (lerp(-.42, .60, t), lerp(2.55, 2.38, t) + .04, .0)], .008 if k != 3 else .016, 'gold' if k != 3 else 'glow', n=3) for k, t in enumerate(np.linspace(.08, .9, 8))]; s.box((1.1, .30, .3), (.6, .08, .4), 'plank', rot=(0, 20, 0)); [s.box((1.1 + q * .2, .14, .3), (.06, .28, .3), 'wood', rot=(0, 20, 0)) for q in (-1, 1)]; stag(s, (-.30, 2.80, 0), .20, m='old')
    elif i == 3:
        for (x, z, a, t) in ((-.1, .0, 0, 0), (.4, 1.05, 24, 84)):
            with s.at((x, .02 if t == 0 else .36, z), (t, a, 0)):
                s.box((0, .48, 0), (2.4, .08, .48), 'plank'); s.box((0, .95, -.26), (2.4, .80, .07), 'plank', rot=(-7, 0, 0)); [s.slab([(-.3, 0), (.28, 0), (.30, .50), (.0, .62), (-.18, 1.48), (-.34, 1.46)], .08, 'wood', c=(q * 1.22, 0, -.02), rot=(0, 90, 0)) for q in (-1, 1)]
    else:
        s.box((0, .34, 0), (1.5, .68, .9), 'plank', bevel=.03); [s.box((q * .55, .34, 0), (.14, .72, .96), 'iron') for q in (-1, 1)]; s.box((0, .69, 0), (1.28, .04, .70), 'glow')
        with s.at((0, .70, -.45), (-68, 0, 0)):
            s.rings([[(x, .42 * math.sin(a), .45 - .45 * math.cos(a)) for a in np.linspace(0, math.pi, 7)] for x in (-.75, .75)], 'plank', closed=True, crease=30); [s.rings([[(q * .55 + e * .08, .45 * math.sin(a), .45 - .48 * math.cos(a)) for a in np.linspace(0, math.pi, 7)] for e in (-1, 1)], 'iron', closed=True, crease=30) for q in (-1, 1)]
        crown(s, (.35, .72, .1), .20, .26, jewels=False); [s.blob((x, .74, z), (.05, .02, .05), 'gold', n=6, k=3) for x, z in ((-.4, .1), (-.3, -.12), (-.05, .15), (.05, -.05), (-.15, .0))]; [s.blob((x, .03, z), (.07, .03, .07), 'gold', n=6, k=3) for x, z in ((.9, .5), (.4, .75), (-.7, .65))]


@prop(F, 48, n=2, behind=WALL)
def Creeper(s, i):
    """Dead vine up a wall, 3.4 across: 6 m (0) or 4 m high (1), a few leaves it kept."""
    mats(s, 9); r = np.random.default_rng(990 + i); H = (6.4, 4.2)[i]
    for k in range(5):
        x = -1.2 + .6 * k; P = [(x, 0, .20)]; y = 0
        while y < H * (1 - .13 * abs(k - 2)):
            y += .75; x += r.uniform(-.34, .34); P.append((x, y, .10 + .10 * r.random()))
        s.tube(P, [lerp(.085, .02, t) for t in np.linspace(0, 1, len(P))], 'vine', n=4)
        for p in P[2:]:
            for _ in range(2):
                a = r.uniform(0, TAU); c = np.array(p) + [.16 * math.cos(a), .16 * math.sin(a), .10]; e = .15 + .08 * r.random(); s.mesh(np.array([c + [-e * .6, 0, 0], c + [0, -e, .05], c + [e * .6, 0, 0], c + [0, e, .05]]), [(0, 1, 2, 3)], 'leaf', orient=False)


@prop(F, 48, behind=WALL)
def Cage(s):
    """A cage on a bracket, its foot 3.6 m up from the bracket's y 0 minus 3: nobody in it but a light. Hang it with its bracket 7 m up."""
    mats(s, 9); s.tube([(0, 0, 0), (0, .30, .9), (0, .10, 1.5)], .09, 'iron', n=5); s.tube([(0, -.9, 0), (0, .15, 1.0)], .06, 'iron', n=4); [s.ringtube((0, -.12 - .22 * k, 1.5), .11, .035, 'iron', n=6, k=4, rot=(0, 90 * (k % 2), 0)) for k in range(5)]
    [s.ringtube((0, y, 1.5), r, .05, 'iron', n=9, k=4, rot=(90, 0, 0)) for y, r in ((-1.75, .42), (-2.6, .52), (-3.4, .50))]; s.rings([s.ring((0, y, 1.5), r, r, 9) for r, y in ((.46, -3.46), (.50, -3.40))], 'iron', crease=30)
    for a in np.arange(8) * TAU / 8:
        c, q = math.cos(a), math.sin(a); s.tube([(.50 * c, -3.4, 1.5 + .50 * q), (.52 * c, -2.6, 1.5 + .52 * q), (.42 * c, -1.75, 1.5 + .42 * q), (.05 * c, -1.18, 1.5 + .05 * q)], .028, 'iron', n=3)
    s.blob((0, -2.7, 1.5), (.13, .17, .13), 'glow', n=7, k=5)


@prop(F, 64)
def Waystone(s):
    """The stone in the middle of the keep's sigil, 1.6 high: a claw of dark rock holding up the way in. The gem over it is the game's. @Stone, Dark; Glow."""
    mats(s, 9); s.rings([[(w * math.cos(a + t), y, w * math.sin(a + t)) for a in np.linspace(0, TAU, 7)[:-1]] for y, w, t in ((0, .62, 0), (.16, .58, 0), (.24, .44, .05), (.85, .34, .35), (1.15, .42, .55), (1.24, .46, .60))], 'tdark', cap0=False, crease=20)
    for k in range(6):
        a = TAU * k / 6 + .60; d = vec(math.cos(a), 0, math.sin(a)); s.tube([d * .40 + [0, 1.15, 0], d * .56 + [0, 1.42, 0], d * .44 + [0, 1.68, 0], d * .22 + [0, 1.74, 0]], [.09, .08, .05, .01], 'gold', n=5)
    for k in range(3):
        a = TAU * k / 3 + .4; d = vec(math.cos(a), 0, math.sin(a)); t = vec(-math.sin(a), 0, math.cos(a)); c = d * .46 + vec(0, .55, 0); s.tube([c + t * .10 - [0, .14, 0], c - t * .08 - [0, .02, 0], c + t * .08 + [0, .08, 0], c - t * .04 + [0, .20, 0]], .025, 'glow', n=4)
    s.mesh(np.array([(.40 * math.cos(a), 1.26, .40 * math.sin(a)) for a in np.linspace(0, -TAU, 7)[:-1]]), [tuple(range(6))], 'glow', orient=False)


# ------------------------------------------------------------------ out on the floor of the courts, between the fights
@prop(F, 48)
def Well(s):
    """The bailey's well, 4 across: eight carved sides, a crooked roof on two posts, a bucket, and light a long way down. @Stone, Dark, Slate; Glow."""
    mats(s, 3); oc = lambda r, y, n=8: [(r * math.cos(TAU * (k + .5) / n), y, r * math.sin(TAU * (k + .5) / n)) for k in range(n)]
    s.rings([oc(2.3, 0), oc(2.3, .22), oc(1.95, .30)], 'tdark', cap0=False, cap1=False, crease=20); s.rings([oc(1.80, .28), oc(1.72, 1.15), oc(1.92, 1.22), oc(1.92, 1.50), oc(1.35, 1.50)], 'tstone', cap0=False, cap1=False, crease=20); lining(s, [oc(1.35, 1.50), oc(1.30, .5)], 'tdark', lambda p: (0, p[1], 0), closed=True)
    s.mesh(np.array(oc(1.32, .55)), [tuple(range(8))[::-1]], 'glow', orient=False)
    for q in (-1, 1):
        s.box((q * 1.62, 2.7, 0), (.26, 2.6, .30), 'wood', rot=(0, 0, q * -3)); s.tube([(q * 1.6, 2.6, 0), (q * 1.0, 3.9, 0)], .09, 'wood', n=4)
    s.tube([(-1.9, 2.55, 0), (2.1, 2.55, 0)], .13, 'plank', n=6); s.tube([(-.1, 2.55, 0), (.6, 2.55, 0)], .20, 'bone', n=6); s.tube([(2.1, 2.55, 0), (2.1, 2.1, .35), (2.45, 2.1, .35)], .06, 'iron', n=4); s.tube([(.25, 2.4, .18), (.25, 1.55, .18)], .035, 'bone', n=4); s.rings([s.ring((.25, y, .18), r, r, 8) for r, y in ((.23, 1.02), (.31, 1.52))], 'plank', cap1='void', crease=30)
    for q in (-1, 1):                           # the roof, one side sagging
        s.rings([[(x, y + (.10 * math.sin(x * 2) if q > 0 else 0), z) for y, z in ((4.75, 0), (3.72 - .15 * (q > 0), q * 1.55), (3.60 - .15 * (q > 0), q * 1.52), (4.60, 0))][::q] for x in (-2.15, -.7, .8, 2.15)], 'tslate', crease=20)
    s.spike((0, 4.6, 0), (.12, 5.7, 0), .13, 'iron', n=5, steps=2)


@prop(F, 48, n=2)
def Camp(s, i):
    """Where the Dominion's soldiers sleep: 0 a tent, its flap open on a light, spears stacked by it; 1 their fire with a pot on it, crates, a helmet on a pole. 5 to 6 across. Glow, Cloth."""
    mats(s, 3)
    if i == 0:
        R = [(-2.0, 0), (-1.75, .85), (0, 3.0), (1.75, .85), (2.0, 0)]
        for a, b in ((-2.3, -.2), (-.2, 2.2)):
            for (x0, y0), (x1, y1) in zip(R[:-1], R[1:]):
                sag = lambda x, z, y: y - .16 * (y > .5 and y < 2.9) - (.22 if abs(z + .2) < .01 and y > 2.9 else 0); quad(s, (x0, sag(x0, b, y0), b), (x1, sag(x1, b, y1), b), (x1, sag(x1, a, y1), a), (x0, sag(x0, a, y0), a), 'cloth' if y0 > .1 and y1 > .1 else 'clothd')
        lining(s, [[(x * .96, y * .97, z) for x, y in R] for z in (-2.25, 2.15)], 'clothd', lambda p: (0, .8, p[2])); s.mesh(np.array([(x, y, -2.3) for x, y in R]), [(4, 3, 2, 1, 0)], 'clothd', orient=False)
        for q in (-1, 1):
            quad(s, *((((q * 1.98, 0, 2.2), (q * 1.05, 0, 2.55), (q * .35, 2.35, 2.25), (q * 1.70, .85, 2.2))) if q < 0 else ((q * 1.05, 0, 2.55), (q * 1.98, 0, 2.2), (q * 1.70, .85, 2.2), (q * .35, 2.35, 2.25))), 'cloth'); s.tube([(q * .05, 3.35, 2.25), (q * 2.35, 0, 2.95)], .035, 'bone', n=3)
        s.tube([(0, 0, 2.18), (0, 3.55, 2.18)], .08, 'wood', n=5); s.tube([(0, 0, -2.28), (0, 3.4, -2.28)], .08, 'wood', n=5); s.blob((0, .55, -.6), (.20, .28, .20), 'glow', n=7, k=5); s.box((0, .16, -1.0), (1.0, .30, 1.8), 'plank'); s.box((0, .38, -1.0), (.95, .16, 1.75), 'clothd')
        s.rings([[(x, 2.95 + y, 2.30) for x, y in ((-.34, .2), (0, .62), (.34, .2), (0, -.36))], [(x * .7, 2.95 + y * .7, 2.40) for x, y in ((-.34, .2), (0, .62), (.34, .2), (0, -.36))]], 'gold', crease=20)
        for k in range(4):
            a = TAU * k / 4 + .4; s.tube([(2.9 + .62 * math.cos(a), 0, 1.0 + .62 * math.sin(a)), (2.9 - .10 * math.cos(a), 2.75, 1.0 - .10 * math.sin(a))], .045, 'wood', n=4); s.spike((2.9 - .10 * math.cos(a), 2.7, 1.0 - .10 * math.sin(a)), (2.9 - .24 * math.cos(a), 3.35, 1.0 - .24 * math.sin(a)), .09, 'iron', n=4, steps=2)
        s.belt((2.9, 2.35, 1.0), .16, .16, .14, .05, 'clothd', n=6)
    else:
        for k in range(8):
            a = TAU * k / 8; s.box((1.0 * math.cos(a), .16, 1.0 * math.sin(a)), (.52, .36, .42), 'tdark', rot=(0, -math.degrees(a), 8), bevel=.05)
        [s.tube([(.55 * math.cos(a), .12, .55 * math.sin(a)), (-.45 * math.cos(a), .30, -.45 * math.sin(a))], .10, 'wood', n=5) for a in (.3, 1.4, 2.5)]; flame(s, (0, .18, 0), 1.15, .34); [s.tube([(1.25 * math.cos(a), 0, 1.25 * math.sin(a)), (.05 * math.cos(a), 2.7, .05 * math.sin(a))], .055, 'iron', n=4) for a in (.8, 2.9, 5.0)]; s.tube([(0, 2.65, 0), (0, 1.95, 0)], .03, 'iron', n=3)
        s.lathe([(.20, 1.32), (.44, 1.45), (.50, 1.72), (.40, 1.95), (.47, 2.02)], 'iron', n=9); s.mesh(np.array([(.40 * math.cos(a), 1.93, .40 * math.sin(a)) for a in np.arange(8) * TAU / 8]), [tuple(range(8))[::-1]], 'vine', orient=False)
        for x, z, w, a in ((2.4, .8, .95, 15), (2.2, -.35, .75, 40), (-2.2, -1.0, .9, -20)):
            s.box((x, w * .45, z), (w, w * .9, w), 'plank', rot=(0, a, 0), bevel=.03); s.box((x, w * .45, z), (w * 1.04, w * .16, w * 1.04), 'iron', rot=(0, a, 0))
        s.box((2.35, 1.10, .75), (.55, .10, .40), 'page', rot=(0, 30, 0)); s.blob((2.2, .82, -.35), (.16, .14, .16), 'old', n=7, k=4); [s.tube([(-1.1 + .1 * k, .26, 2.0 + .1 * k), (.9 + .1 * k, .26, 2.3 - .2 * k)], .24, 'wood', n=6) for k in range(1)]
        s.tube([(-2.35, 0, 1.2), (-2.25, 3.2, 1.15)], .07, 'wood', n=5); s.blob((-2.24, 3.35, 1.15), (.30, .36, .32), 'iron', n=8, k=5); s.box((-2.20, 3.30, 1.44), (.40, .08, .10), 'void'); [s.spike((-2.24 + q * .24, 3.5, 1.15), (-2.24 + q * .75, 4.05, 1.0), .10, 'bone', n=5, steps=2) for q in (-1, 1)]; s.mesh(np.array([(-2.20, 2.9, 1.18), (-1.05, 2.75, 1.3), (-1.35, 2.35, 1.22), (-1.0, 1.95, 1.3), (-2.24, 1.9, 1.18)]), [(0, 4, 3, 2, 1)], 'cloth', orient=False); s.mesh(np.array([(-2.20, 2.9, 1.16), (-1.05, 2.75, 1.28), (-1.35, 2.35, 1.20), (-1.0, 1.95, 1.28), (-2.24, 1.9, 1.16)]), [(0, 1, 2, 3, 4)], 'cloth', orient=False)


@prop(F, 48, n=2)
def Deadwood(s, i):
    """A tree that came up through the paving when nobody was left to stop it, 9 to 11 m, and died too: lanterns hang in it that nobody lit. Its roots reach 3 m. @Dark; Glow."""
    mats(s, 3); r = np.random.default_rng(80 + i); H = (4.6, 3.7)[i]; lean = np.array([(.7, -.9)[i], 0, (.4, .6)[i]]); TR = [vec(0, 0, 0), vec(*(lean * .25)) + vec(0, H * .35, 0), vec(*(lean * .75)) + vec(0, H * .7, 0), vec(*(lean * 1.0)) + vec(0, H, 0)]
    s.tube(bend(TR, 5), [.95, .66, .55, .52, .50, .54], 'wood', n=7, cap0=False)
    for k in range(6):                          # roots, over and under the flags
        a = TAU * k / 6 + r.uniform(-.2, .2); L = r.uniform(2.0, 2.9); s.tube([(.5 * math.cos(a), .75, .5 * math.sin(a)), (L * .45 * math.cos(a), .34, L * .45 * math.sin(a)), (L * .8 * math.cos(a + .15), .16, L * .8 * math.sin(a + .15)), (L * math.cos(a + .1), -.1, L * math.sin(a + .1))], [.42, .27, .17, .05], 'wood', n=5)
        s.box(((L * .55) * math.cos(a + .4), .12, (L * .55) * math.sin(a + .4)), (r.uniform(.8, 1.2), .22, r.uniform(.6, .9)), 'tdark', rot=(r.uniform(-14, 14), math.degrees(a), r.uniform(-14, 14)))
    top = TR[-1]; tips = []
    for k in range(5):
        a = TAU * k / 5 + r.uniform(-.3, .3); L = r.uniform(2.6, 3.8); d = vec(math.cos(a), 0, math.sin(a)); B = [top - vec(0, .3, 0), top + d * L * .4 + vec(0, L * .5, 0), top + d * L * .8 + vec(0, L * .72, 0), top + d * L * 1.05 + vec(0, L * (1.15 if k % 2 else .62), 0)]; s.tube(B, [.40, .27, .16, .05], 'wood', n=5)
        for t, up in ((1, 1.2), (2, .8)):
            b = a + (1 if (k + t) % 2 else -1) * .9; e = vec(math.cos(b), 0, math.sin(b)); s.tube([B[t], B[t] + e * .8 + vec(0, up * .8, 0), B[t] + e * 1.5 + vec(0, up * 1.6, 0)], [.15, .10, .03], 'wood', n=4)
        tips.append(B[2])
    for k in (0, 2, 3):
        p = tips[k]; y = p[1] - (1.5, 1.1, 2.0)[k % 3]; s.tube([tuple(p), (p[0], y + .5, p[2])], .025, 'iron', n=3); s.rings([s.ring((p[0], y + q, p[2]), w, w, 6) for w, q in ((.10, .62), (.30, .42))], 'iron', cap0=False, crease=20); s.rings([s.ring((p[0], y + q, p[2]), w, w, 6) for w, q in ((.20, -.12), (.24, .02))], 'iron', crease=20); s.rings([s.ring((p[0], y + q, p[2]), w, w, 6) for w, q in ((.17, 0), (.22, .2), (.17, .42))], 'glow', cap0=False, cap1=False, crease=40)


@prop(F, 48)
def Tomb(s):
    """An older king's tomb, 3.4 long, its lid pushed aside from inside; light in it, candles round it. @Stone, Dark; Glow."""
    mats(s, 3); ob = lambda w, d, y, x=0: [(x + a * w, y, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    s.rings([ob(2.4, 1.6, 0), ob(2.4, 1.6, .22), ob(2.2, 1.4, .30)], 'tdark', cap0=False, crease=20); s.rings([ob(1.95, 1.12, .28), ob(1.85, 1.02, .5), ob(1.78, .96, 1.15), ob(1.98, 1.14, 1.28), ob(1.98, 1.14, 1.42), ob(1.55, .74, 1.42)], 'tstone', cap0=False, cap1=False, crease=20); lining(s, [ob(1.55, .74, 1.42), ob(1.5, .7, .95)], 'tdark', lambda p: (0, p[1], 0), closed=True); s.mesh(np.array(ob(1.5, .7, 1.0)), [(3, 2, 1, 0)], 'glow', orient=False)
    for x in (-1.2, 0, 1.2):
        for q in (-1, 1):
            pane(s, [(x + a, .55 + b) for a, b in arch(.72, .60, 3)], 'king', q * 1.02) if q > 0 else s.mesh(np.array([(x - a, .55 + b, -1.02) for a, b in arch(.72, .60, 3)]), [tuple(range(len(arch(.72, .60, 3))))[::-1]], 'king', orient=False)
    with s.at((.7, 1.62, .55), (0, 24, 9)):     # the lid, a king asleep on it
        s.rings([ob(1.95, 1.05, -.14), ob(2.0, 1.1, 0), ob(1.8, .92, .20)], 'king', crease=20); s.tube([(-1.2, .42, 0), (.2, .46, 0), (1.35, .32, 0)], [.42, .40, .26], 'king', n=7); s.blob((-1.55, .55, 0), (.34, .30, .28), 'king', n=8, k=5); None; s.tube([(-.75, .82, 0), (1.2, .66, 0)], .06, 'old', n=4); s.box((-.55, .84, 0), (.10, .10, .62), 'old')
        [s.tube([(-1.75, .70, q * .16), (-2.05, .98, q * .42), (-2.0, 1.25, q * .62)], [.07, .05, .02], 'bone', n=4) for q in (-1, 1)]
    r = np.random.default_rng(9)
    for x, z in ((-2.1, 1.35), (-1.8, 1.5), (-2.25, 1.0), (2.2, -1.3), (1.9, -1.5), (2.25, -.9), (-2.2, -1.3)):
        h = r.uniform(.25, .6); s.tube([(x, .22, z), (x, .22 + h, z)], .09, 'wax', n=5); s.blob((x, .36 + h, z), (.06, .13, .06), 'glow', n=5, k=4)


@prop(F, 48)
def Wagon(s):
    """A supply wagon that got this far, 4.6 long, one wheel off, its load sliding out: shields, a barrel, sacks. Cloth."""
    mats(s, 3)
    with s.at((0, 0, 0), (0, 0, -9)):
        s.box((0, 1.05, 0), (3.6, .16, 1.9), 'plank'); [s.box((0, 1.42, q * .95), (3.6, .62, .09), 'wood') for q in (-1, 1)]; s.box((-1.8, 1.42, 0), (.09, .62, 1.9), 'wood'); [s.box((x, .88, 0), (.18, .18, 2.0), 'wood') for x in (-1.2, 1.2)]; s.tube([(1.8, 1.0, 0), (3.6, .85, 0)], [.12, .09], 'wood', n=5)
        for x in (-1.4, 0, 1.4):
            Q = [(x, 1.7, -.95), (x, 2.7, -.80), (x, 3.15, 0), (x, 2.7, .80), (x, 1.7, .95)]; s.tube(Q, .045, 'bone', n=4)
        for (z0, y0), (z1, y1) in zip([(-.95, 1.75), (-.82, 2.7), (0, 3.18)], [(-.82, 2.7), (0, 3.18), (.45, 2.95)]):      # half its cover left
            quad(s, (-1.5, y0, z0), (.6, y0, z0), (.35, y1, z1), (-1.5, y1, z1), 'cloth'); quad(s, (.6, y0 - .02, z0), (-1.5, y0 - .02, z0), (-1.5, y1 - .02, z1), (.35, y1 - .02, z1), 'clothd')
    for x, z, y, rot in ((-1.35, 1.12, .78, (0, 0, 0)), (-1.35, -1.12, .78, (0, 0, 0)), (1.0, 1.12, .55, (0, 0, 0)), (1.6, -2.0, .12, (90, 0, 0))):
        with s.at((x, y, z), rot):
            s.ringtube((0, 0, 0), .66, .10, 'wood', n=10, k=4); s.blob((0, 0, 0), (.15, .15, .14), 'iron', n=6, k=3); [s.tube([(.1 * math.cos(a), .1 * math.sin(a), 0), (.6 * math.cos(a), .6 * math.sin(a), 0)], .05, 'wood', n=3) for a in np.arange(6) * TAU / 6]
    with s.at((2.5, .42, .9), (90, 30, 0)):
        s.rings([s.ring((0, y, 0), w, w, 9) for w, y in ((.32, -.55), (.42, 0), (.32, .55))], 'plank', crease=30); [s.belt((0, y, 0), .37, .37, .08, .03, 'iron', n=9) for y in (-.35, .35)]
    for x, z, a in ((2.3, -.5, 20), (2.9, -.1, 70)):
        s.blob((x, .30, z), (.46, .32, .38), 'page', n=7, k=4)
    for x, y, z, r_ in ((2.0, .75, .15, (60, 20, 0)), (-2.6, .7, .6, (75, -80, 0))):
        with s.at((x, y, z), r_):
            s.rings([[(a * w, b * w * 1.15, e) for a, b in ((-1, .8), (0, 1), (1, .8), (.8, -.3), (0, -1), (-.8, -.3))][::-1] for e, w in ((0, .60), (.08, .60), (.16, .40))], 'old', crease=20); s.blob((0, .05, .17), (.16, .16, .08), 'gold', n=6, k=3)
