"""The Golden Seam Casino (family Casino): Highroller Heights' dungeon, on top of World 3. All surface: velvet, damask, buttoned leather, black lacquer, gilt, mirrors and light. Its bird is a peacock, and its feathers are everywhere: along the walls, in the carpet, over the doors; its tail is the wheel of fortune.

Its walls come in lengths of 8 m (a cell of the map), stood on the line z = 0 and built out to +z, 10 m high, feathers of neon along the top.
WizardsVRCSceneBuilder.DungeonArt.Casino.cs lays it all out, cell by cell. Metres, y up, +z forward."""
import math

import numpy as np

from props import prop
from props_bigdig import lining
from props_town import quad
from psxkit.paint import C
from psxkit.sculpt import bend, lerp, vec

F = 'Casino'
TAU = math.tau
WALL = [((-20, -20, -9), (20, 60, -.02))]


def mats(s):
    [s.paint(n, 'tile', C(1, 1, 1), slot='@' + k) for n, k in (('twall', 'Wall'), ('tvelvet', 'Velvet'), ('tpad', 'Pad'), ('twood', 'Wood'), ('tlacq', 'Lacquer'), ('tcarpet', 'Carpet'), ('trock', 'Rock'))]
    s.paint('gilt', 'metal', C(.94, .72, .32)); s.paint('old', 'metal', C(.68, .47, .23)); s.paint('lacq', 'metal', C(.12, .09, .14)); s.paint('iron', 'metal', C(.24, .22, .28)); s.paint('steel', 'metal', C(.58, .58, .64)); s.paint('coin', 'metal', C(1, .80, .34)); s.paint('mirror', 'metal', C(.60, .68, .78))
    s.paint('velvet', 'cloth', C(.60, .09, .15), folds=3); s.paint('plum', 'cloth', C(.33, .13, .42), folds=2); s.paint('felt', 'cloth', C(.12, .44, .30), folds=0); s.paint('hide', 'cloth', C(.50, .11, .17), folds=2); s.paint('wood', 'wood', C(.38, .22, .16)); s.paint('page', 'plain', C(.93, .90, .80), brush=.3); s.paint('red', 'plain', C(.80, .10, .15), brush=.3); s.paint('ink', 'plain', C(.10, .08, .12), brush=.2); s.paint('void', 'plain', C(.05, .03, .06)); s.paint('leaf', 'plain', C(.20, .48, .28), brush=.4)
    s.paint('pea', 'metal', C(.09, .46, .50)); s.paint('eye', 'metal', C(.28, .12, .48))
    s.paint('bulb', 'glow', C(1, 1, 1), slot='Bulb', cool=C(.90, .74, .50)); s.paint('neon', 'glow', C(1, 1, 1), slot='Neon', cool=C(.86, .42, .66)); s.paint('neon2', 'glow', C(1, 1, 1), slot='Neon2', cool=C(.40, .78, .78))


# ------------------------------------------------------------------ gilt and feathers
def ring(q, y, n=10, x=0.0, z=0.0, a0=0.0):
    return [(x + q * math.cos(TAU * k / n + a0), y, z + q * math.sin(TAU * k / n + a0)) for k in range(n)]


def turned(s, prof, m, x=0.0, z=0.0, n=10, **k):
    """Something turned on a lathe, standing at (x, z): prof is (how wide, how high) from the bottom."""
    s.rings([ring(q, y, n, x, z) for q, y in prof], m, **{**dict(crease=32), **k})


def flat(s, P, z, m, both=False, back=None):
    """A flat shape facing +z (from both sides, if asked; its back at the depth 'back'): P its outline as (x, y)."""
    P = [(float(x), float(y)) for x, y in P]; n = len(P); a = sum(P[k][0] * P[(k + 1) % n][1] - P[(k + 1) % n][0] * P[k][1] for k in range(n)); f = tuple(range(n)) if a > 0 else tuple(range(n))[::-1]
    s.mesh(np.array([(x, y, z) for x, y in P]), [f], m, orient=False); both and s.mesh(np.array([(x, y, z - .012 if back is None else back) for x, y in P]), [f[::-1]], m, orient=False)


def feather(s, p, a, L, w, z=0.0, both=False, eye='neon2', vane='pea', quill='gilt'):
    """A peacock's feather, flat, facing +z: its foot at p, leaning a degrees from upright towards +x, L long, w across its eye."""
    a = math.radians(a); d, n = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a)); P = lambda *v: [(p[0] + d[0] * u * L + n[0] * o * w, p[1] + d[1] * u * L + n[1] * o * w) for u, o in v]; e = w / L
    flat(s, P((0, -.10), (0, .10), (.55, .34), (1 - 1.05 * e, .50), (1 - .42 * e, .42), (1, 0), (1 - .42 * e, -.42), (1 - 1.05 * e, -.50), (.55, -.34)), z, vane, both); flat(s, P((.02, -.05), (.02, .05), (1 - 1.1 * e, .05), (1 - 1.1 * e, -.05)), z + .02, quill, both, z - .032)
    [flat(s, P(*((1 - .62 * e + q * e * .5 * math.cos(b) - (.10 * e if j else 0), q * .5 * math.sin(b)) for b in np.arange(k) * TAU / k)), z + .02 + .015 * j, m, both, z - .032 - .015 * j) for j, (q, m, k) in enumerate(((.72, 'gilt', 8), (.50, 'eye', 7), (.28, eye, 6)))]


def fan(s, x, y, n, L, w, spread=70, z=0.0, both=False, eyes=('neon2', 'neon'), **k):
    """Feathers spread in a fan from one point, the middle one in front and longest (and of two that match, the right one a hair before the left)."""
    A = np.linspace(-spread, spread, n)
    for j in sorted(range(n), key=lambda j: -abs(A[j])):
        q = abs(A[j]) / (spread or 1); feather(s, (x + .05 * L * math.sin(math.radians(A[j])), y), A[j], L * (1 - .16 * q), w, z + .05 * (1 - q) + (.025 / max(1, n - 1) if A[j] > 0 else 0), both, eyes[j % len(eyes)], **k)
    s.blob((x, y + .02, z + .10), w * .42, 'gilt', n=7, k=4)


def bulb(s, x, y, z, r=.11, m='bulb'):
    s.rings([[(x + q * r * math.cos(TAU * k / 5), y + q * r * math.sin(TAU * k / 5), z + e * r) for k in range(5)] for q, e in ((1, 0), (.72, 1.0))], m, cap0=False, crease=60)


def bulbs(s, a, b, n, z, r=.11, m=('bulb',)):
    [bulb(s, *lerp(np.array(a, float), np.array(b, float), k / max(1, n - 1)), z, r, m[k % len(m)]) for k in range(n)]


def tube(s, P, m='neon', r=.045, shut=False):
    """A run of neon, bent through P (each x, y, z)."""
    s.tube(list(P) + ([P[0]] if shut else []), r, m, n=4)


def stool(s, x, z, y=0.0, m='velvet'):
    turned(s, ((.24, y), (.22, y + .06), (.05, y + .12), (.05, y + .66)), 'gilt', x, z, 7, cap1=False); turned(s, ((.24, y + .64), (.30, y + .70), (.30, y + .80), (.20, y + .86)), m, x, z, 8)


def coins(s, x, z, n=4, y=0.0, r=.13, m='coin'):
    """A stack of them, the last two a little crooked."""
    if n > 3:
        turned(s, ((r * .97, y), (r * .97, y + .055 * (n - 2))), m, x, z, 7, cap0=False)
    for k in range(max(0, n - 2) if n > 3 else 0, n):
        q = .022 * math.sin(k * 2.7 + x * 9), .022 * math.cos(k * 1.9 + z * 7); turned(s, ((r, y + .055 * k), (r, y + .055 * k + .045)), m, x + q[0], z + q[1], 7)


def shaded(s, p, m='velvet', h=.62):
    """A little table lamp with a fringed shade."""
    x, y, z = p; turned(s, ((.15, y), (.05, y + .08), (.04, y + h * .6)), 'gilt', x, z, 7, cap1=False); turned(s, ((.27, y + h * .55), (.12, y + h)), m, x, z, 8, cap0=False); turned(s, ((.27, y + h * .50), (.27, y + h * .56)), 'gilt', x, z, 8, cap0='bulb', cap1=False)


def sconce(s, x, y, z=.22):
    s.box((x, y - .18, z + .03), (.22, .62, .08), 'gilt'); s.tube([(x, y - .3, z + .05), (x, y - .42, z + .34), (x, y - .12, z + .42)], .045, 'gilt', n=5); turned(s, ((.07, y - .14), (.13, y - .05), (.13, y)), 'gilt', x, z + .42, 7); s.blob((x, y + .16, z + .42), (.13, .19, .13), 'bulb', n=7, k=5)


def drape(s, x0, x1, y0, y1, tie=None, z=.30, m='velvet', n=9, deep=.13):
    """A curtain hung from (x0..x1, y1) to y0 in folds; tied back to x = tie two fifths of the way up."""
    V = []; ys = (y1, lerp(y1, y0, .30), lerp(y1, y0, .58), lerp(y1, y0, .66), y0)
    for j, y in enumerate(ys):
        g = (0, .35, .92, 1, .55)[j] if tie is not None else 0; w = (1, .82, .34, .26, .62)[j] if tie is not None else 1
        for k in range(n):
            u = k / (n - 1); x = lerp(x0, x1, u); x = lerp(x, tie + (u - .5) * (x1 - x0) * w, g) if tie is not None else x; V.append((x, y, z + deep * (.5 + .5 * math.cos(k * math.pi)) * (1.15 if j else .8) + (.10 if j in (2, 3) and tie is not None else 0)))
    s.mesh(np.array(V), [(j * n + k, (j + 1) * n + k, (j + 1) * n + k + 1, j * n + k + 1) if x1 > x0 else (j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k, j * n + k) for j in range(len(ys) - 1) for k in range(n - 1)], m, orient=False, crease=50)
    if tie is not None:
        s.belt((tie, lerp(y1, y0, .62), z + .16), .30, .20, .16, .04, 'gilt', n=8); s.tube([(tie, lerp(y1, y0, .64), z + .38), (tie, lerp(y1, y0, .72), z + .40)], [.05, .10], 'gilt', n=5)


def swag(s, x0, x1, y, dip, z=.36, m='velvet', n=7, w=.75):
    """A swag of cloth between two points, gold fringe along its hem."""
    R = [[(lerp(x0, x1, k / (n - 1)), y - dip * d * math.sin(math.pi * k / (n - 1)) - w * d * (.35 + .65 * math.sin(math.pi * k / (n - 1))), z + b) for k in range(n)] for d, b in ((0, 0), (.42, .22), (.72, .16), (1, .24))]; V = [p for r in R for p in r]
    s.mesh(np.array(V), [(j * n + k, (j + 1) * n + k, (j + 1) * n + k + 1, j * n + k + 1) for j in range(3) for k in range(n - 1)], m, orient=False, crease=50); H = R[-1]; s.mesh(np.array([p for p in H] + [(x, yy - .12, zz) for x, yy, zz in H]), [(k, n + k, n + k + 1, k + 1) for k in range(n - 1)], 'gilt', orient=False)


def arch(w, h, n=8, x=0.0, y=0.0):
    """A round-topped opening's outline, foot to foot."""
    r = w / 2; return [(x - r, y)] + [(x - r * math.cos(math.pi * k / n), y + h - r + r * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(x + r, y)]


def frame(s, O, w=.26, z=.22, d=.16, m='gilt', shut=False):
    """A moulding round an outline (open at the foot, unless shut)."""
    O = [np.array(p, float) for p in O]; n = len(O); c = sum(O) / n; Q = []
    for k, p in enumerate(O):
        a, b = O[(k - 1) % n] if shut or k else O[0], O[(k + 1) % n] if shut or k < n - 1 else O[-1]; t = b - a; t = t / (np.linalg.norm(t) or 1); o = np.array([t[1], -t[0]]); o = o if np.dot(o, p - c) > 0 else -o; Q.append(p + o * w)
    for k in range(n if shut else n - 1):
        a, b, e, f = O[k], O[(k + 1) % n], Q[(k + 1) % n], Q[k]; sw = (b[0] - a[0]) * (f[1] - a[1]) - (b[1] - a[1]) * (f[0] - a[0]) > 0
        for v in (((*a, z + d * .7), (*b, z + d * .7), (*((b + e) / 2), z + d), (*((a + f) / 2), z + d)), ((*((a + f) / 2), z + d), (*((b + e) / 2), z + d), (*e, z + d * .4), (*f, z + d * .4)), ((*f, z + d * .4), (*e, z + d * .4), (*e, z - .03), (*f, z - .03)), ((*b, z + d * .7), (*a, z + d * .7), (*a, z - .03), (*b, z - .03))):
            quad(s, *(v if sw else v[::-1]), m)


# ------------------------------------------------------------------ the walls, a length at a time
def shell(s, gap=None, low=True):
    """What every length has: panelling to the hip, damask, a gilt cornice with a row of bulbs, and half a pilaster at each end with a fan of feathers for a head. gap: (x0, x1, y1) to leave open from the floor; low: panelling."""
    X = [(-4, 4)] if gap is None else [(-4, gap[0]), (gap[1], 4)]
    for x0, x1 in X:
        s.rings([[(x, y, z) for y, z in ((0, .10), (0, .52), (.28, .52), (.40, .40), (.40, .10))] for x in (x0, x1)], 'tlacq', cap0=False, cap1=False, crease=20); quad(s, (x0, .4, .34), (x1, .4, .34), (x1, 2.2, .34), (x0, 2.2, .34), 'twood'); s.rings([[(x, y, z) for y, z in ((2.2, .18), (2.2, .46), (2.36, .50), (2.44, .18))] for x in (x0, x1)], 'gilt', cap0=False, cap1=False, crease=20); quad(s, (x0, 2.4, .18), (x1, 2.4, .18), (x1, 8.3, .18), (x0, 8.3, .18), 'twall')
    if gap is not None:
        quad(s, (gap[0], gap[2], .18), (gap[1], gap[2], .18), (gap[1], 8.3, .18), (gap[0], 8.3, .18), 'twall')
    s.rings([[(x, y, z) for y, z in ((8.3, .16), (8.3, .42), (8.6, .66), (8.8, .66), (8.9, .52), (9.45, .52), (9.55, .80), (9.85, .92), (10, .92), (10, .10))] for x in (-4, 4)], 'gilt', cap0=False, cap1=False, crease=20); quad(s, (-4, 8.92, .54), (4, 8.92, .54), (4, 9.44, .54), (-4, 9.44, .54), 'tlacq'); bulbs(s, (-3.6, 9.18), (3.6, 9.18), 10, .54, .11)
    for q in (-1, 1):
        s.rings([[(q * (4 - w), y, z) for w, z in ((0, .1), (0, d), (o * .8, d), (o, d - .16), (o, .1))][::q] for y, o, d in ((0, .62, .78), (.5, .62, .78), (.62, .48, .64), (6.9, .42, .58), (7.0, .56, .72), (7.2, .56, .72))], 'lacq', cap0=False, crease=24); quad(s, *(((q * 4, .8, .655), (q * 3.72, .8, .655), (q * 3.76, 6.7, .60), (q * 4, 6.7, .60))[::-q]), 'gilt')
        [feather(s, (q * 3.98, 7.15), -q * a, 1.35 - .1 * j, .34, .74 - .03 * j, eye=('neon', 'neon2')[j % 2]) for j, a in enumerate((8, 34, 60))]


@prop(F, 48, n=10, behind=WALL)
def Bay(s, i):
    """8 m of the casino's wall, 10 high: 0 a mirror between curtains; 1 a bank of four one-armed bandits under a fan of neon; 2 a private box, a sofa under it; 3 a bar; 4 the cashier's cage; 5 a tank of gold fish; 6 the house's portrait; 7 padded doors, a fanlight of feathers over them; 8 the four suits in neon; 9 the board of odds.
    @Wall, Velvet, Pad, Wood, Lacquer; Bulb, Neon, Neon2."""
    mats(s); r = np.random.default_rng(40 + i)
    if i == 0:
        shell(s); O = arch(3.2, 6.2, 8, 0, 1.1); flat(s, O, .30, 'mirror'); frame(s, O + [O[0]], .30, .28, .20); [flat(s, [(x, y), (x + .28, y), (x + 1.2, y + 2.3), (x + .92, y + 2.3)], .315, 'page') for x, y in ((-1.1, 2.0), (-.55, 2.0), (-.3, 4.2))]; fan(s, 0, 7.05, 5, 1.5, .42, 62, .52)
        [drape(s, q * 1.7, q * 3.5, .45, 8.1, q * 3.1) for q in (-1, 1)]; [swag(s, a, b, 8.2, .7) for a, b in ((-3.4, -1.1), (-1.15, 1.15), (1.1, 3.4))]; s.box((0, .95, .62), (3.7, .12, .8), 'gilt'); [s.tube([(q * 1.5, .9, .75), (q * 1.62, .5, .85), (q * 1.4, 0, .9)], [.10, .08, .05], 'gilt', n=5) for q in (-1, 1)]; [shaded(s, (q * 1.3, 1.0, .72)) for q in (-1, 1)]; coins(s, -.3, .75, 6, 1.0); coins(s, .1, .85, 3, 1.0); s.blob((.6, 1.14, .75), (.20, .14, .16), 'velvet', n=6, k=4)
    elif i == 1:
        shell(s); s.box((0, .18, .95), (7.0, .36, 1.3), 'tlacq'); s.box((0, .37, .95), (7.1, .06, 1.36), 'gilt')
        for k in range(4):
            x = -2.55 + 1.7 * k; m = ('velvet', 'pea', 'plum', 'velvet')[k]; s.rings([[(x + a * w, y, z0 + (z1 - z0) * b) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, w, z0, z1 in ((.4, .62, .45, 1.45), (1.15, .62, .45, 1.45), (1.35, .58, .45, 1.15), (2.35, .58, .45, 1.0), (2.45, .66, .45, 1.12), (3.05, .66, .45, 1.12))], m, crease=20); O = [(x - .66, 3.05)] + [(x - .66 * math.cos(math.pi * j / 6), 3.05 + .42 * math.sin(math.pi * j / 6)) for j in range(1, 6)] + [(x + .66, 3.05)]
            s.rings([[(a, b, z) for a, b in O] for z in (.45, 1.12)], 'gilt', cap0=False, crease=20); flat(s, [(x + .50 * math.cos(b), 2.98 + .36 * math.sin(b)) for b in np.arange(10) * TAU / 10], 1.14, ('neon', 'neon2')[k % 2]); quad(s, (x - .46, 1.45, 1.145), (x + .46, 1.45, 1.145), (x + .46, 2.15, 1.055), (x - .46, 2.15, 1.055), 'bulb')
            for j in range(3):
                u = x - .29 + .29 * j; quad(s, (u - .12, 1.55, 1.15), (u + .12, 1.55, 1.15), (u + .12, 2.05, 1.09), (u - .12, 2.05, 1.09), 'page'); c = ('red', 'gilt', 'pea', 'eye')[(k * 2 + j * 3 + (k == 1) * -3 * j) % 4]; quad(s, (u, 1.66, 1.165), (u + .08, 1.80, 1.15), (u, 1.94, 1.13), (u - .08, 1.80, 1.15), c)
            s.box((x, 1.02, 1.55), (.86, .10, .34), 'gilt'); s.blob((x + .1, 1.10, 1.56), (.26, .10, .13), 'coin', n=7, k=3); s.tube([(x + .62, 1.5, .95), (x + .78, 1.55, 1.0), (x + .80, 2.1, .92)], .035, 'steel', n=4); s.blob((x + .80, 2.18, .91), .085, 'red', n=6, k=4); stool(s, x, 2.0)
        fan(s, 0, 4.0, 9, 3.3, .72, 78, .26); [tube(s, [((3.6 - .28 * j) * math.cos(a), 4.05 + (3.6 - .28 * j) * math.sin(a), .30) for a in np.linspace(.06, math.pi - .06, 13)], m) for j, m in enumerate(('neon', 'neon2'))]
    elif i == 2:
        shell(s, (-2.2, 2.2, 7.2)); lining(s, [[(x, y, z) for x, y in ((-2.2, 3.9), (-2.2, 7.2), (2.2, 7.2), (2.2, 3.9))] for z in (.2, -2.0)], 'tpad', lambda p: (0, 5.5, p[2])); quad(s, (-2.2, 3.9, -2.0), (2.2, 3.9, -2.0), (2.2, 7.2, -2.0), (-2.2, 7.2, -2.0), 'twall'); quad(s, (-2.2, 4.3, .3), (2.2, 4.3, .3), (2.2, 4.3, -2), (-2.2, 4.3, -2), 'tcarpet'); quad(s, (-2.2, 0, .18), (2.2, 0, .18), (2.2, 3.9, .18), (-2.2, 3.9, .18), 'twall')
        A = np.linspace(0, math.pi, 9); s.rings([[(q * 2.55 * -math.cos(a), y, .25 + q * 1.15 * math.sin(a)) for a in A] for q, y in ((.15, 3.0), (.70, 3.45), (.98, 3.95), (1.0, 4.35), (.92, 4.45), (.90, 5.1), (1.0, 5.2), (1.0, 5.36), (.82, 5.36), (.82, 4.35))], 'velvet', cap0=False, cap1=False, crease=30); [s.tube([(q * 2.57 * -math.cos(a), y, .25 + q * 1.17 * math.sin(a)) for a in A], .07, 'gilt', n=4) for q, y in ((1.0, 4.35), (1.0, 5.34))]; fan(s, 0, 4.42, 5, .72, .24, 66, 1.38)
        [drape(s, q * .2, q * 2.3, 4.4, 7.3, q * 2.05, .02) for q in (-1, 1)]; swag(s, -2.4, 2.4, 7.4, .5, .28); frame(s, [(-2.2, 4.3), (-2.2, 7.2), (2.2, 7.2), (2.2, 4.3)], .22, .2, .14); shaded(s, (1.35, 5.36, .75), 'plum', .5); s.box((-.6, 5.42, 1.12), (.34, .08, .14), 'gilt', rot=(0, 20, 0)); [(s.box((q * .75, 5.4, -.5), (.75, 1.3, .14), 'tpad'), s.box((q * .75, 6.1, -.5), (.85, .10, .20), 'gilt')) for q in (-1, 1)]; s.blob((0, 6.75, -.7), .22, 'bulb', n=8, k=5)
        s.box((0, .32, 1.0), (4.6, .64, 1.0), 'tpad'); s.box((0, 1.15, .60), (4.6, 1.3, .30), 'tpad'); s.box((0, 1.84, .60), (4.7, .10, .36), 'gilt'); [s.box((q * 2.3, .62, .95), (.28, 1.0, 1.1), 'tpad') for q in (-1, 1)]; [s.box((x, .84, .88), (.5, .5, .2), m, rot=(-16, a, 0)) for x, m, a in ((-1.7, 'plum', 14), (1.6, 'pea', -12))]
    elif i == 3:
        shell(s); O = [(-3.1, 2.6), (-3.1, 6.6), (3.1, 6.6), (3.1, 2.6)]; flat(s, O, .24, 'mirror'); frame(s, O, .24, .22, .16, shut=True)
        for j, y in enumerate((2.7, 3.75, 4.8)):
            s.box((0, y, .46), (6.0, .08, .44), 'wood'); s.box((0, y - .05, .66), (6.0, .05, .05), ('neon', 'bulb', 'neon2')[j]); [turned(s, ((.11, y + .04), (.11, y + .40), (.045, y + .56), (.045, y + h)), m, x, .46, 5, cap0=False, crease=45) for x, h, m in ((-2.75 + .39 * k + r.uniform(-.04, .04), r.uniform(.66, .82), ('red', 'pea', 'bulb', 'eye', 'gilt', 'leaf', 'neon2')[r.integers(0, 7)]) for k in range(15)) if r.random() < .9]
        s.box((0, .56, 1.5), (6.4, 1.12, .55), 'tpad'); s.box((0, 1.17, 1.52), (6.7, .12, .80), 'tlacq'); s.box((0, 1.10, 1.94), (6.7, .05, .05), 'gilt'); s.tube([(-3.2, .22, 1.95), (3.2, .22, 1.95)], .04, 'gilt', n=5); [stool(s, x, 2.32, m='plum') for x in (-2.1, -.7, .7, 2.1)]; shaded(s, (-2.6, 1.23, 1.45), 'pea', .55); [turned(s, ((.05, 1.23), (.012, 1.27), (.012, 1.42), (.10, 1.60)), 'neon' if k % 2 else 'neon2', x, 1.62, 6) for k, x in enumerate((-1.2, .2, .5))]; turned(s, ((.07, 1.23), (.07, 1.5), (.02, 1.6), (.02, 1.74)), 'pea', 1.5, 1.5, 6)
        tube(s, [(-1.1, 8.0, .34), (0, 6.98, .34), (1.1, 8.0, .34)], 'neon', shut=True); tube(s, [(0, 6.98, .34), (0, 6.86, .34)], 'neon'); tube(s, [(-.7, 7.62, .36), (.7, 7.62, .36)], 'neon2'); tube(s, [(.2, 7.4, .38), (1.3, 8.2, .38)], 'bulb'); s.blob((.35, 7.52, .40), .13, 'neon2', n=6, k=4)
    elif i == 4:
        shell(s); O = arch(4.4, 5.6, 8, 0, 1.35); flat(s, O, .24, 'void'); frame(s, O, .34, .22, .30); [s.tube([(x, 1.4, .50), (x, 1.35 + 5.6 - 2.2 + math.sqrt(max(0, 4.84 - x * x)), .50)], .035, 'gilt', n=4) for x in np.arange(-1.95, 2, .39) if abs(x) > .6 or True]; [s.box((0, y, .50), (4.3, .08, .06), 'gilt') for y in (2.9, 4.75)]; s.rings([[(q * .55 * math.cos(a), 1.42 + q * .85 * math.sin(a), z) for a in np.linspace(0, math.pi, 7)] for q, z in ((1.12, .46), (1.12, .62), (.94, .62), (.94, .46))], 'gilt', cap0=False, cap1=False, crease=30); flat(s, [(.92 * .55 * math.cos(a), 1.42 + .92 * .85 * math.sin(a)) for a in np.linspace(0, math.pi, 7)], .56, 'bulb')
        s.box((0, .62, .95), (5.2, 1.24, 1.0), 'twood'); s.box((0, 1.30, 1.0), (5.5, .14, 1.25), 'tlacq'); s.box((0, 1.24, 1.62), (5.5, .06, .06), 'gilt'); [coins(s, x, z, n, 1.37, .12, m) for x, z, n, m in ((-2.2, 1.2, 9, 'coin'), (-1.9, 1.35, 6, 'coin'), (-1.95, 1.0, 11, 'coin'), (-1.55, 1.2, 4, 'coin'), (1.3, 1.25, 7, 'red'), (1.6, 1.1, 5, 'pea'), (1.65, 1.4, 8, 'page'))]; shaded(s, (2.3, 1.37, 1.1), 'leaf', .55); s.blob((-.9, 1.50, 1.25), (.30, .22, .24), 'page', n=7, k=5); s.box((.75, 1.40, 1.3), (.34, .04, .24), 'page', rot=(0, 15, 0))
        [tube(s, [(q * .62 * math.cos(a), 7.62 + q * .62 * math.sin(a), .40) for a in np.arange(12) * TAU / 12], 'bulb', shut=True) for q in (1, .72)]; feather(s, (0, 7.22), 0, .85, .30, .38); [sconce(s, q * 3.0, 4.6) for q in (-1, 1)]; [flat(s, [(x - .5, 2.8), (x + .5, 2.8), (x + .5, 3.7), (x - .5, 3.7)], .22, 'page') for x in (-3.0, 3.0)]; [s.box((x + o, 3.02 + .2 * k, .235), (w, .06, .01), 'ink') for x in (-3.0, 3.0) for k, (o, w) in enumerate(((0, .7), (-.1, .5), (.05, .6)))]
    elif i == 5:
        shell(s); O = [(-3.0, 2.7), (-3.0, 6.5), (-2.4, 7.1), (2.4, 7.1), (3.0, 6.5), (3.0, 2.7)]; flat(s, O, .24, 'neon2'); frame(s, O, .30, .22, .34, shut=True); s.box((0, 2.35, .62), (6.8, .34, .9), 'gilt'); f = lambda P, z, m: flat(s, P, z, m)
        f([(-2.95, 2.75), (2.95, 2.75), (2.95, 3.0), (1.6, 3.25), (.2, 3.02), (-1.4, 3.3), (-2.95, 3.05)], .26, 'bulb'); [f([(x - .10, 3.0), (x + .10, 3.0), (x + .22 * math.sin(h * 3), 3.0 + h * .5), (x + .12, 3.0 + h), (x - .06, 3.0 + h * .55)], .2615 + .0024 * k, m) for k, (x, h, m) in enumerate(((-2.6, 2.6, 'leaf'), (-2.2, 1.9, 'pea'), (-1.9, 3.0, 'leaf'), (2.1, 2.2, 'leaf'), (2.5, 2.9, 'pea'), (1.75, 1.3, 'leaf')))]
        f([(-.9, 3.05), (.9, 3.05), (.9, 4.0), (.62, 4.0), (.62, 3.8), (.3, 3.8), (.3, 4.5), (0, 5.0), (-.3, 4.5), (-.3, 3.8), (-.62, 3.8), (-.62, 4.0), (-.9, 4.0)], .275, 'plum'); f([(-.24, 3.05), (.24, 3.05), (.24, 3.4), (0, 3.62), (-.24, 3.4)], .29, 'bulb')
        for x, y, w, q in ((-1.3, 5.6, .55, 1), (1.4, 5.2, .70, -1), (.1, 6.2, .42, 1), (-.9, 4.55, .34, -1), (2.2, 6.0, .38, -1)):
            f([(x + q * w * a, y + w * b) for a, b in ((.95, 0), (.45, .36), (-.35, .28), (-.62, .04), (-1.15, .42), (-1.0, 0), (-1.15, -.42), (-.62, -.04), (-.35, -.28), (.45, -.32))], .30, 'coin'); f([(x + q * w * a, y + w * b) for a, b in ((.35, .30), (-.15, .62), (-.35, .25))], .305, 'red'); f([(x + q * w * (.52 + .09 * math.cos(b)), y + w * (.08 + .09 * math.sin(b))) for b in np.arange(6) * TAU / 6], .315, 'ink')
        [s.blob((x, y, .28), w, 'page', n=5, k=3) for x, y, w in ((-1.9, 6.4, .07), (-1.85, 6.7, .05), (.95, 5.6, .06), (1.0, 6.5, .08), (-.2, 5.3, .05))]; [s.rings([[(q * 3.15 + .42 * w * math.cos(a), y + .42 * w * math.sin(a) * (1 if math.sin(a) > 0 else .2), z) for a in np.arange(8) * TAU / 8] for w, z in ((1, .5), (.5, .72))], 'gilt', cap0=False, crease=30) for q in (-1, 1) for y in (6.95, 2.75)]; [s.box((x, .9, .75), (.3, 1.8, .5), 'gilt', taper=(1.3, 1.2)) for x in (-2.6, 2.6)]; fan(s, 0, 7.35, 3, .9, .30, 44, .50)
    elif i == 6:
        shell(s); O = [(-1.9, 2.9), (-1.9, 7.5), (1.9, 7.5), (1.9, 2.9)]; flat(s, O, .26, 'plum'); frame(s, O, .36, .24, .26, shut=True); f = lambda P, z, m: flat(s, P, z, m); [fan(s, q * 2.02, y, 3, .62, .24, 50, .54) for q, y in ((-1, 7.55), (1, 7.55))]
        [feather(s, (0, 3.9), a, 3.3 - .012 * abs(a), .60, .27 + .0037 * j, eye=('gilt', 'neon2')[j % 2]) for j, a in enumerate((-62, -46, -31, -16, 16, 31, 46, 62))]; f = lambda P, z, m: flat(s, P, z + .022, m)          # (the bird stands clear of its feathers, and no two of those are level)
        f([(-1.05, 2.95), (1.05, 2.95), (.85, 3.6), (.40, 4.25), (.34, 5.05), (.46, 5.35), (.36, 5.75), (.0, 5.92), (-.36, 5.75), (-.46, 5.35), (-.34, 5.05), (-.40, 4.25), (-.85, 3.6)], .33, 'pea'); f([(-.95, 2.95), (-.15, 2.95), (-.55, 4.0), (-.85, 3.6)], .345, 'ink'); f([(.95, 2.95), (.15, 2.95), (.55, 4.0), (.85, 3.6)], .345, 'ink'); f([(-.15, 2.95), (.15, 2.95), (.34, 4.15), (0, 4.3), (-.34, 4.15)], .34, 'page'); f([(0, 4.12), (.24, 4.28), (.24, 3.98)], .36, 'red'); f([(0, 4.12), (-.24, 4.28), (-.24, 3.98)], .36, 'red')
        f([(-.62, 5.72), (.62, 5.72), (.62, 5.84), (-.62, 5.84)], .36, 'ink'); f([(-.40, 5.84), (.40, 5.84), (.46, 6.62), (-.46, 6.62)], .36, 'ink'); f([(-.41, 5.86), (.41, 5.86), (.42, 6.02), (-.42, 6.02)], .37, 'red'); f([(-.13, 5.42), (.13, 5.42), (0, 5.02)], .37, 'gilt'); [f([(x + .13 * math.cos(b), 5.50 + .13 * math.sin(b)) for b in np.arange(8) * TAU / 8], .36, 'page') for x in (-.22, .22)]; [f([(x + .055 * math.cos(b), 5.49 + .06 * math.sin(b)) for b in np.arange(6) * TAU / 6], .37, 'ink') for x in (-.20, .20)]; s.ringtube((.22, 5.50, .38), .17, .03, 'gilt', n=9, k=3); s.tube([(.36, 5.4, .39), (.44, 4.9, .40), (.36, 4.4, .38)], .015, 'gilt', n=3)
        s.tube([(0, 8.1, .3), (0, 8.05, .85), (0, 7.95, .9)], .04, 'gilt', n=4); s.rings([[(x, y, z) for y, z in ((7.98, .78), (8.10, .9), (7.98, 1.02))] for x in (-1.1, 1.1)], 'gilt', crease=20); s.box((0, 7.97, .9), (2.0, .04, .14), 'bulb'); [sconce(s, q * 2.95, 5.4) for q in (-1, 1)]; s.box((0, 1.15, .72), (3.4, .12, .8), 'tlacq'); [s.tube([(q * 1.5, 1.1, .85), (q * 1.66, .7, 1.0), (q * 1.36, 0, .98)], [.12, .09, .05], 'gilt', n=5) for q in (-1, 1)]; turned(s, ((.16, 1.21), (.30, 1.5), (.24, 1.85), (.12, 1.95), (.18, 2.05)), 'pea', 0, .72, 9); [feather(s, (.02 * a, 2.0), a, 1.0, .26, .72 + .02 * j, True) for j, a in enumerate((-34, -12, 12, 34))]
    elif i == 7:
        O = arch(4.4, 7.0); shell(s); flat(s, O, .36, 'tlacq'); frame(s, O, .40, .34, .26); [s.box((q * 1.02, 2.35, .44), (1.9, 4.5, .16), 'tpad') for q in (-1, 1)]; s.box((0, 2.35, .54), (.10, 4.5, .06), 'gilt'); s.box((0, 4.72, .48), (4.2, .18, .28), 'gilt')
        for q in (-1, 1):
            [s.rings([[(q * 1.05 + w * math.cos(a), 3.4 + w * math.sin(a), z) for a in np.arange(10) * TAU / 10] for w, z in ((.46, .50), (.46, .60), (.34, .60), (.34, .52))], 'gilt', cap0=False, cap1=False, crease=30)]; flat(s, [(q * 1.05 + .35 * math.cos(a), 3.4 + .35 * math.sin(a)) for a in np.arange(10) * TAU / 10], .535, 'bulb'); s.box((q * .28, 2.0, .54), (.26, .9, .04), 'gilt'); s.box((q * 1.02, .30, .54), (1.8, .42, .04), 'gilt'); sconce(s, q * 3.1, 4.4); turned(s, ((.24, 0), (.22, .06), (.05, .12), (.05, 1.0), (.10, 1.06), (.02, 1.18)), 'gilt', q * 2.5, 1.35, 7); turned(s, ((.24, 0), (.22, .06), (.05, .12), (.05, 1.0), (.10, 1.06), (.02, 1.18)), 'gilt', q * 1.7, 2.1, 7); s.tube(bend([(q * 2.5, .95, 1.35), (q * 2.25, .62, 1.7), (q * 1.7, .95, 2.1)], 5), .05, 'velvet', n=5)
        flat(s, [(2.1 * math.cos(a), 4.82 + 2.1 * math.sin(a)) for a in np.linspace(0, math.pi, 11)], .40, 'neon'); fan(s, 0, 4.9, 7, 2.0, .52, 80, .44, eyes=('bulb', 'neon2')); s.box((0, .03, 1.35), (3.0, .05, 2.0), 'tcarpet')
    elif i == 8:
        shell(s); s.box((0, 5.45, .24), (7.0, 3.5, .16), 'tlacq'); frame(s, [(-3.5, 3.7), (-3.5, 7.2), (3.5, 7.2), (3.5, 3.7)], .20, .22, .20, shut=True); bulbs(s, (-3.6, 7.3), (3.6, 7.3), 13, .42, .09); bulbs(s, (-3.6, 3.6), (3.6, 3.6), 13, .42, .09); y = 5.45; H = lambda x, u: [(x + .72 * a, y + u * .72 * b, .40) for a, b in ((0, -1.05), (-.62, -.30), (-.98, .30), (-.80, .78), (-.38, .82), (0, .42), (.38, .82), (.80, .78), (.98, .30), (.62, -.30))]
        tube(s, H(-2.6, 1), 'neon', .055, True); tube(s, [(-.87 + .60 * a, y + .82 * b, .40) for a, b in ((0, 1.05), (1, 0), (0, -1.05), (-1, 0))], 'neon', .055, True); tube(s, H(.87, -1), 'neon2', .055, True); tube(s, [(.87 - .3, y - .92, .40), (.87, y - .30, .40), (.87 + .3, y - .92, .40)], 'neon2', .055, True)
        [tube(s, [(2.6 + ox + .34 * math.cos(a), y + oy + .34 * math.sin(a), .40) for a in np.arange(9) * TAU / 9], 'neon2', .055, True) for ox, oy in ((0, .52), (-.42, -.08), (.42, -.08))]; tube(s, [(2.6 - .3, y - .92, .40), (2.6, y - .15, .40), (2.6 + .3, y - .92, .40)], 'neon2', .055, True)
        s.box((0, .32, 1.0), (6.4, .64, 1.0), 'tpad'); s.box((0, 1.20, .58), (6.4, 1.3, .28), 'tpad'); s.box((0, 1.90, .58), (6.5, .10, .34), 'gilt'); [s.box((x, .62, .95), (.26, 1.0, 1.1), 'tpad') for x in (-3.2, 0, 3.2)]; [s.box((x, .84, .86), (.5, .5, .2), m, rot=(-16, a, 0)) for x, m, a in ((-2.6, 'pea', 10), (-.6, 'plum', -14), (2.4, 'velvet', -8))]
        turned(s, ((.34, 0), (.08, .08), (.07, .66), (.44, .70), (.44, .76)), 'gilt', 1.6, 2.0, 9); turned(s, ((.05, .76), (.012, .80), (.012, .94), (.10, 1.1)), 'neon2', 1.5, 1.95, 6); coins(s, 1.78, 2.08, 4, .76)
    else:
        shell(s); s.box((0, 5.3, .26), (6.4, 4.0, .2), 'tlacq'); frame(s, [(-3.2, 3.3), (-3.2, 7.3), (3.2, 7.3), (3.2, 3.3)], .20, .24, .22, shut=True)
        for j in range(7):
            y = 6.85 - .5 * j; w = r.uniform(.7, 1.3); flat(s, [(-2.9, y - .075), (-2.9 + w, y - .075), (-2.9 + w, y + .075), (-2.9, y + .075)], .38, ('page', 'bulb')[j == 2]); [flat(s, [(-1.25 + .62 * k, y - .13), (-.85 + .62 * k, y - .13), (-.85 + .62 * k, y + .13), (-1.25 + .62 * k, y + .13)], .375, 'lacq') for k in range(6)]
            for k in range(6):
                x = -1.05 + .62 * k; m = 'bulb' if j == 2 else ('neon', 'neon2', 'bulb')[(j * 2 + k) % 3]; q = r.integers(0, 4); [flat(s, [(x + a * .11 + e * (.025 if a else .08), y + b * .06 + g * (.05 if a else .02)) for e, g in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .39, m) for a, b in (((0, 1), (0, -1), (1, 0), (-1, 0)), ((1, 1), (1, -1)), ((0, 1), (1, 0), (0, -1)), ((0, 1), (1, 0), (-1, -1), (0, -1)))[q]]
        s.mesh(np.array([(2.55, 6.0, .42), (2.95, 5.85, .42), (2.55, 5.70, .42)]), [(0, 2, 1)], 'neon', orient=False); fan(s, 0, 7.45, 3, .8, .28, 40, .46); s.box((0, .70, .95), (6.6, 1.4, .9), 'twood'); s.box((0, 1.46, 1.0), (6.9, .14, 1.15), 'tlacq'); s.box((0, 1.40, 1.57), (6.9, .06, .06), 'gilt'); [s.box((x, 1.55, z), (.30, .02, .20), 'page', rot=(0, a, 0)) for x, z, a in ((-2.4, 1.2, 10), (-1.9, 1.05, -20), (-.4, 1.25, 30), (.9, 1.1, 5), (2.2, 1.2, -12))]; shaded(s, (-1.1, 1.53, .95), 'leaf', .55); shaded(s, (1.6, 1.53, .95), 'leaf', .55); coins(s, .2, 1.1, 7, 1.53); coins(s, 2.7, 1.0, 5, 1.53, m='pea'); [stool(s, x, 2.1) for x in (-2.0, 0, 2.0)]


@prop(F, 48, n=3, behind=[((-20, -20, -9), (20, -.2, -.02))])
def Crest(s, i):
    """What runs along the top of the wall (y 0): 0 two fans of feathers in lights; 1 one great one, a gilt urn of coins at each side; 2 scallops of bulbs between gilt finials. Bulb, Neon, Neon2."""
    mats(s); s.rings([[(x, y, z) for y, z in ((0, .30), (0, .95), (.22, .86), (.22, .40))] for x in (-4, 4)], 'gilt', cap0=False, cap1=False, crease=20)
    if i == 0:
        [(fan(s, x, .25, 7, 2.0, .52, 74, .60, True), tube(s, [(x + 1.55 * math.cos(a), .3 + 1.28 * math.sin(a), .72) for a in np.linspace(.15, math.pi - .15, 8)], 'bulb', .035)) for x in (-2, 2)]
    elif i == 1:
        fan(s, 0, .3, 9, 3.4, .80, 72, .60, True); s.blob((0, .55, .72), (.62, .5, .35), 'gilt', n=9, k=5); [(turned(s, ((.36, .2), (.16, .4), (.2, .55), (.62, 1.0), (.66, 1.2), (.58, 1.24)), 'gilt', q * 3.2, .62, 9, cap1=False), s.blob((q * 3.2, 1.24, .62), (.55, .34, .5), 'coin', n=9, k=5)) for q in (-1, 1)]
    else:
        for x in (-4, -1.333, 1.333):
            [bulb(s, x + 2.667 * u, .55 + 1.1 * math.sin(math.pi * u), .66, .10, ('bulb', 'neon')[k % 2]) for k, u in enumerate(np.linspace(.08, .92, 8))]; s.tube([(x + 2.667 * u, .45 + 1.1 * math.sin(math.pi * u), .60) for u in np.linspace(0, 1, 7)], .06, 'gilt', n=4)
        [(turned(s, ((.24, .2), (.12, .4), (.34, .8), (.30, 1.2), (.10, 1.6), (.04, 2.2)), 'gilt', x, .60, 8)) for x in (-2.667, 0, 2.667)]


@prop(F, 48, n=2)
def Post(s, i):
    """Where the wall turns a corner: 0 a column of black lacquer and gilt with a head of feathers; 1 a column of mirrors with a ribbon of neon wound up it. 2.4 across, 10 high (stretched). @Lacquer; Bulb, Neon, Neon2."""
    mats(s); turned(s, ((1.30, 0), (1.30, .5), (1.10, .7), (1.05, .9)), 'tlacq', n=8, cap1=False); turned(s, ((1.0, .9), (1.12, 1.0), (1.0, 1.2)), 'gilt', n=10, cap0=False)
    if i == 0:
        turned(s, ((.78, 1.2), (.70, 7.0)), 'lacq', n=10, cap0=False, cap1=False); [s.tube([(.80 * math.cos(a), 1.2, .80 * math.sin(a)), (.72 * math.cos(a), 7.0, .72 * math.sin(a))], .07, 'gilt', n=4) for a in np.arange(5) * TAU / 5]; [turned(s, ((.86, y), (.96, y + .1), (.86, y + .3)), 'gilt', n=10) for y in (3.9, 6.9)]; [s.blob((.92 * math.cos(a), 4.05, .92 * math.sin(a)), .13, 'bulb', n=6, k=4) for a in np.arange(6) * TAU / 6]
    else:
        turned(s, ((.80, 1.2), (.80, 7.0)), 'mirror', n=8, cap0=False, cap1=False, crease=20); tube(s, [(.92 * math.cos(a), 1.3 + 5.6 * k / 26, .92 * math.sin(a)) for k, a in enumerate(np.linspace(0, TAU * 2.6, 27))], 'neon', .07); tube(s, [(.92 * math.cos(a), 1.3 + 5.6 * k / 26, .92 * math.sin(a)) for k, a in enumerate(np.linspace(math.pi, math.pi + TAU * 2.6, 27))], 'neon2', .07); turned(s, ((.90, 6.9), (1.0, 7.0), (.90, 7.2)), 'gilt', n=10)
    turned(s, ((.80, 7.2), (.95, 8.0), (1.5, 9.0), (1.5, 9.4), (1.7, 9.6), (1.7, 10.0)), 'gilt', n=8, cap0=False)
    for k in range(8):
        a = 360 * k / 8
        with s.at((0, 7.15, 0), (0, a, 0)):
            with s.at((0, 0, .92), (26, 0, 0)):
                feather(s, (0, 0), 0, 2.1, .66, 0, eye=('neon', 'neon2')[k % 2])
    turned(s, ((.5, 10.0), (.5, 10.2), (.85, 10.7), (.85, 10.9), (.6, 11.2), (.15, 11.5), (.05, 12.3)), 'gilt', n=9)


@prop(F, 48, behind=WALL)
def Plain(s):
    """8 m of the casino's wall with nothing on it, for something to stand against. @Wall, Wood, Lacquer; Bulb, Neon, Neon2."""
    mats(s); shell(s)


@prop(F, 16)
def Blank(s):
    """The side of the casino nobody looks at: 8 m of lacquer, 1 m high, stretched. @Lacquer."""
    mats(s); quad(s, (-4, 0, .02), (4, 0, .02), (4, 1, .02), (-4, 1, .02), 'tlacq')


@prop(F, 48, n=2)
def Roof(s, i):
    """The top of the casino, 8 x 8: 0 a dome of glass, lit from under; 1 cowls, and the back of a sign. @Lacquer; Bulb, Neon2."""
    mats(s); quad(s, (-4, 0, 4), (4, 0, 4), (4, 0, -4), (-4, 0, -4), 'tlacq')
    if i == 0:
        turned(s, ((2.3, 0), (2.3, .5), (2.1, .6)), 'gilt', n=12, cap1=False); turned(s, ((2.1, .55), (1.9, 1.3), (1.3, 1.95), (.35, 2.3)), 'bulb', n=12, cap0=False); [s.tube([(2.14 * math.cos(a), .55, 2.14 * math.sin(a)), (1.94 * math.cos(a), 1.3, 1.94 * math.sin(a)), (1.33 * math.cos(a), 1.98, 1.33 * math.sin(a)), (.3 * math.cos(a), 2.36, .3 * math.sin(a))], .06, 'gilt', n=4) for a in np.arange(6) * TAU / 6]; turned(s, ((.40, 2.25), (.30, 2.5), (.12, 2.7), (.05, 3.3)), 'gilt', n=8)
    else:
        [turned(s, ((.5, 0), (.5, h), (.9, h + .2), (.9, h + .6), (.15, h + .95)), 'iron', x, z, 8) for x, z, h in ((-2.2, 1.6, 1.3), (-.6, 2.1, .7), (2.3, -1.9, 1.0))]; s.box((1.4, .5, 1.4), (1.8, 1.0, 1.4), 'iron'); [s.tube([(-3 + 3 * k, 0, -1.2), (-3 + 3 * k, 2.6, -.6)], .10, 'iron', n=4) for k in range(3)]; s.box((0, 1.9, -.6), (6.6, 1.3, .12), 'iron')
