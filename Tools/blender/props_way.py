"""Getting about (family Way): the tunnels under the mountains, whole, one for each world; the boards signs are lettered on; steps cut in stone.

A tunnel is a Z seen from above: from its mouth at the origin 9 m straight in along +z, 10 m to the right along +x, then on into the dark. It is 4.4 m wide and 4.4 high, and the way down the middle of it is always clear (nothing stands more than .6 m out from a wall). The game swaps you to its twin at the far end while you're between the bends, so both ends are this same model.
Metres, y up. Slots: @Wall, @Floor; Glow (lanterns), Charm (what's magic in it)."""
import math

import numpy as np

from props import prop
from props_town import quad
from psxkit.paint import C
from psxkit.sculpt import bend, lerp, vec

F = 'Way'
TAU = math.tau
W, SPRING, CROWN = 2.2, 2.75, 4.34


def mats(s):
    s.paint('twall', 'tile', C(1, 1, 1), slot='@Wall'); s.paint('tfloor', 'tile', C(1, 1, 1), slot='@Floor')
    [s.paint(n, k, C(*c)) for n, k, c in (('wood', 'wood', (.44, .30, .19)), ('plank', 'wood', (.60, .45, .29)), ('dark', 'wood', (.26, .18, .14)), ('iron', 'metal', (.25, .25, .30)), ('steel', 'metal', (.52, .54, .60)), ('brass', 'metal', (.86, .64, .30)), ('gold', 'metal', (.96, .76, .34)), ('rust', 'metal', (.58, .34, .22)), ('cu', 'metal', (.74, .44, .30)), ('verd', 'metal', (.30, .52, .47)))]
    s.paint('pale', 'stone', C(.66, .61, .66), crack=3); s.paint('stone', 'stone', C(.46, .42, .50), crack=3); s.paint('sand', 'stone', C(.80, .55, .38), crack=3); s.paint('red', 'cloth', C(.68, .16, .16), folds=1); s.paint('sack', 'cloth', C(.70, .58, .40), folds=2); s.paint('blue', 'cloth', C(.22, .28, .56), folds=1)
    [s.paint(n, 'plain', C(*c), brush=.35) for n, c in (('void', (.02, .02, .035)), ('ink', (.10, .09, .13)), ('page', (.90, .85, .72)), ('ochre', (.78, .42, .18)), ('white', (.92, .88, .80)), ('leaf', (.34, .64, .32)), ('moss', (.48, .62, .28)), ('hazard', (.92, .72, .16)), ('paint', (.92, .30, .44)), ('skin', (.52, .66, .36)))]
    s.paint('glow', 'glow', C(1, 1, 1), slot='Glow', cool=C(.86, .72, .52)); s.paint('charm', 'glow', C(1, 1, 1), slot='Charm', cool=C(.56, .74, .80)); s.step = 1.15


# ------------------------------------------------------------------ the shell every tunnel has
WALLS = (((-W, 11.2), 90, 11.2), ((W, 0), -90, 6.8), ((W, 6.8), 0, 10.0), ((7.8, 11.2), 180, 10.0), ((7.8, 15), 90, 3.8), ((12.2, 6.8), -90, 8.2))          # (x, z) of its left end as you face it, the way it looks, how long


def rise(t, e):
    """The height of the vault across the tunnel: t from -1 to 1 (e: how round it is)."""
    return SPRING + (CROWN - SPRING) * max(0.0, 1 - abs(t) ** e)


def height(x, z, e):
    a, b = rise((x - 0) / W, e) if x <= W + 1e-6 else -9, rise((z - 9) / W, e); c = rise((x - 10) / W, e) if x >= 7.8 - 1e-6 else -9
    if z < 6.8 - 1e-6:
        return a
    if z > 11.2 + 1e-6:
        return c
    return max(b, a if x <= W + 1e-6 else -9, c if x >= 7.8 - 1e-6 else -9)


def shell(s, e=1.7, rough=.0, wall='twall', roof='twall', seed=1):
    """Floor, walls and vault. e: how pointed the vault is (1.3 sharp, 2 round); rough: how far the walls wander, as if cut with picks."""
    g = np.random.default_rng(seed); wob = lambda p: rough * (math.sin(p[0] * 2.3 + p[1] * 3.1 + p[2] * 1.7) + math.sin(p[0] * 4.1 - p[1] * 2.2 + p[2] * 3.7)) * .5
    for (x0, x1, z0, z1) in ((-W, W, 0, 6.8), (-W, 12.2, 6.8, 11.2), (7.8, 12.2, 11.2, 15)):
        quad(s, (x0, .03, z1), (x1, .03, z1), (x1, .03, z0), (x0, .03, z0), 'tfloor')
    for (ox, oz), a, L in WALLS:
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); n = max(2, round(L / .8)); V = []; H = (0, .55, 1.3, 2.05, 1.0)
        for k in range(n + 1):
            u = L * k / n; x, z = ox + c * u, oz - q * u; top = height(min(max(x, -W), 12.2), z, e) + .16; ys = (0, .55, 1.3, 2.05, SPRING, top)
            for j, y in enumerate(ys):
                d = wob((x, y, z)) if 0 < k < n and 0 < j < 4 else 0; V.append((x + q * d, y, z + c * d))
        m = len(ys); s.mesh(np.array(V), [(k * m + j, (k + 1) * m + j, (k + 1) * m + j + 1, k * m + j + 1) for k in range(n) for j in range(m - 1) if abs(V[k * m + j + 1][1] - V[k * m + j][1]) + abs(V[(k + 1) * m + j + 1][1] - V[(k + 1) * m + j][1]) > 1e-4], wall, orient=False)
    def ceil(X, Z):
        nx, nz = len(X), len(Z); V = [(x, height(x + (1e-7 if x == X[0] else 0), z, e) + (rough * .5 * math.sin(x * 3 + z * 2.2) if 0 < i < nx - 1 and rough else 0), z) for i, x in enumerate(X) for z in Z]; s.mesh(np.array(V), [(i * nz + j, (i + 1) * nz + j, (i + 1) * nz + j + 1, i * nz + j + 1) for i in range(nx - 1) for j in range(nz - 1)], roof, orient=False)
    A = np.linspace(-W, W, 9); ceil(A, np.linspace(0, 6.79999, 7)); ceil(A, A + 9); ceil(np.linspace(W, 7.8, 6) + np.array([1e-5] + [0] * 4 + [-1e-5]), A + 9); ceil(A + 10, A + 9); ceil(A + 10, np.linspace(11.20001, 15, 4)); s.mesh(np.array([(7.8, 0, 14.98), (12.2, 0, 14.98), (12.2, 4.4, 14.98), (7.8, 4.4, 14.98)]), [(3, 2, 1, 0)], 'void', orient=False)
    # the face of the hill round the way in, behind the arch the mouth has
    P = [(-W, -.3), (-W, SPRING)] + [(W * q, rise(q, e)) for q in np.linspace(-1, 1, 9)[1:-1]] + [(W, SPRING), (W, -.3)]; O = [(-3.4, -.3), (-3.4, SPRING)] + [(3.4 * q, 5.7) for q in np.linspace(-1, 1, 7)] + [(3.4, SPRING), (3.4, -.3)]; V = np.array([(x, y, .03) for x, y in P + O]); n = len(P); i = len(s.f); s.mesh(V, [(n + k, n + k + 1, k + 1, k) for k in range(n - 1)], wall, orient=False); s.floose[i:] = [False] * (len(s.f) - i)


def along(s, k, u, y=0.0, z=0.0, turn=0):
    """Stands you u metres along wall k, facing out of it into the tunnel."""
    (ox, oz), a, L = WALLS[k]; c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); return s.at((ox + c * u + q * z, y, oz - q * u + c * z), (0, a + turn, 0))


ARCHES = ((0, .35, 0), (0, 3.5, 0), (0, 6.8, 0), (W, 9, 90), (5, 9, 90), (7.8, 9, 90), (10, 11.2, 0), (10, 13.3, 0))          # where a rib stands across it: its middle, and the way it looks


def ribs(s, e, fn):
    for i, (x, z, a) in enumerate(ARCHES):
        with s.at((x, 0, z), (0, a, 0)):
            fn(i, [(W * t, rise(t, e)) for t in np.linspace(-1, 1, 9)])


def lights(s, L, gloom=(.36, .33, .45), colour=(1.0, .80, .56), reach=6.0, strength=1.5):
    s.gloom = gloom; s.lamps = [((x, y, z), colour if len(q) == 0 else q[0], strength if len(q) < 2 else q[1], reach if len(q) < 3 else q[2]) for x, y, z, *q in L]


def quadup(s, P, y, m):
    s.rings([[(x, yy, z) for x, z in P] for yy in (y - .02, y)], m, cap0=False, crease=20)


@prop(F, 256, ground=None)
def Tunnel0(s):
    """Under Starfall's mountains: a wizards' passage, stone-vaulted, a star on every keystone and a few constellations let into the vault that still shine. Star lanterns on brackets, a shrine in a niche with its candles lit, roots and ivy come in from above, toadstools in the corners, somebody's books left on a barrel."""
    mats(s); e = 1.55; shell(s, e, .04); r = np.random.default_rng(3)
    def rib(i, P):
        [s.rings([[(q * (W + .02 - w), y, z) for w, z in ((0, -d), (o, -d * .8), (o, d * .8), (0, d))][::q] for y, o, d in ((0, .34, .36), (.42, .34, .36), (.52, .22, .26), (2.45, .20, .24), (2.60, .32, .34), (2.78, .32, .34))], 'pale', cap0=False, crease=24) for q in (-1, 1)]; s.tube([(x * .955, y - .06, 0) for x, y in P], .17, 'pale', n=5)
        with s.at((0, CROWN - .24, 0), (90, 0, 0)):
            s.rings([[(q * (1 if k % 2 == 0 else .46) * math.sin(TAU * k / 10), q * (1 if k % 2 == 0 else .46) * math.cos(TAU * k / 10), z) for k in range(10)] for q, z in ((.30, -.10), (.34, .06), (.20, .14))], 'gold' if i % 2 else 'charm', crease=20)
    ribs(s, e, rib)
    [(s.box((x + dx, .06, z + dz), (w, .08, d), 'pale'),) for (x, z, w, d) in ((0, 0, 0, 0),) for dx, dz in () for _ in ()]
    # constellations in the vault: little lights and the lines between them
    for cx, cz, S in ((0, 2.0, ((-.9, .3), (-.3, -.4), (.2, .3), (.9, -.2), (1.1, .5))), (3.6, 9.2, ((-.5, -.9), (.1, -.2), (-.3, .5), (.5, .9), (.7, .1), (.1, -.2))), (6.4, 8.9, ((-.6, .8), (-.2, .1), (.5, .3), (.7, -.7), (-.1, -.9), (-.2, .1))), (0, 5.2, ((-.8, -.5), (0, -.1), (.7, -.6), (.9, .4)))):
        P = [(cx + x, height(cx + x, cz + z, e) - .05, cz + z) for x, z in S]; [s.blob(p, .055, 'charm', n=5, k=3) for p in P]; [s.tube([a, b], .012, 'charm', n=3) for a, b in zip(P[:-1], P[1:])]
    L = []
    for k, u in ((0, 2.2), (0, 8.7), (5, 2.2), (3, 5.0), (1, 1.9)):                    # star lanterns
        with along(s, k, u):
            s.box((0, 2.62, .06), (.22, .46, .10), 'iron'); s.tube(bend([(0, 2.55, .08), (0, 2.45, .36), (0, 2.80, .52), (0, 2.92, .42)], 4), .032, 'iron', n=5); s.tube([(0, 2.84, .46), (0, 2.66, .46)], .012, 'iron', n=3); c = (0, 2.42, .46); [s.rings([[(c[0] + .11 * math.cos(a) * w, c[1] + .11 * math.sin(a) * w, c[2] + z) for a in np.arange(5) * TAU / 5 + .3] for w, z in ((1, -.08), (1, .08))], 'glow', crease=30)]; [s.spike((c[0] + .09 * math.sin(a), c[1] + .09 * math.cos(a), c[2]), (c[0] + .27 * math.sin(a), c[1] + .27 * math.cos(a), c[2]), .075, 'glow' if j % 2 == 0 else 'gold', n=4, steps=1) for j, a in enumerate(np.arange(6) * TAU / 6)]
        (ox, oz), a, _ = WALLS[k]; c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); L.append((ox + c * u + q * .62, 2.45, oz - q * u + c * .62))
    with along(s, 1, 5.1):                    # the shrine: a niche standing out of the wall, a figure of a wizard in it, candles
        s.rings([[(x, y, z) for x, z in ((-.62, 0), (-.62, .34), (.62, .34), (.62, 0))][::1] for y in (.0, .72)], 'pale', cap0=False, crease=20); s.box((0, .78, .20), (1.36, .12, .50), 'pale'); [s.box((q * .54, 1.42, .16), (.16, 1.2, .30), 'pale') for q in (-1, 1)]; s.rings([[(-.68, 2.0, z), (.68, 2.0, z), (0, 2.62, z)] for z in (.02, .36)], 'pale', crease=20); s.mesh(np.array([(-.46, .84, .03), (.46, .84, .03), (.46, 2.0, .03), (-.46, 2.0, .03)]), [(0, 1, 2, 3)], 'blue', orient=False); s.rings([s.ring((0, y, .20), w, w * .7, 8) for y, w in ((.84, .22), (1.2, .15), (1.42, .17), (1.55, .06))], 'stone', crease=30); s.blob((0, 1.60, .20), (.09, .10, .09), 'stone', n=7, k=4); s.spike((0, 1.64, .20), (.05, 1.96, .17), .13, 'stone', n=6); s.tube([(.17, .86, .30), (.17, 1.68, .28)], .018, 'gold', n=4); s.blob((.17, 1.73, .28), .05, 'charm', n=6, k=4)
        for x, h, z in ((-.50, .16, .36), (-.36, .26, .40), (.36, .12, .40), (.48, .22, .36), (.26, .08, .42)):
            s.rings([s.ring((x, .84 + y, z), w, w, 6) for y, w in ((0, .045), (h, .04))], 'white', crease=40); s.blob((x, .84 + h + .055, z), (.025, .05, .025), 'glow', n=5, k=3)
        s.box((0, .87, .38), (.20, .05, .14), 'gold')
    L.append((1.2, 1.35, 5.1, (1.0, .74, .46), .9, 3.6))
    with along(s, 3, 1.1):                    # roots and ivy down the corner of the bend
        [s.tube(bend([(x, 4.2, .02), (x + .1, 3.2, .16), (x - .12, 2.0, .10), (x + .05, .9, .14), (x + .22, .1, .26)], 7), [.09, .08, .07, .06, .05, .04, .03, .02], 'wood', n=5) for x in (-.1, .42, 1.0)]
        [s.mesh(np.array([(x, y + .12, z), (x + .12, y, z + .05), (x, y - .15, z + .03), (x - .12, y, z + .05)]), [(0, 3, 2, 1)], ('leaf', 'moss')[k % 2], orient=False) for k, (x, y, z) in enumerate(zip(r.uniform(-.4, 1.5, 26), r.uniform(.5, 4.0, 26), r.uniform(.12, .26, 26)))]
    for k, u, n in ((0, .35, 4), (2, 9.6, 3), (3, 9.7, 4), (0, 5.9, 2)):          # toadstools
        with along(s, k, u):
            for j in range(n):
                x, z, h = r.uniform(-.25, .25), .16 + r.uniform(0, .26), r.uniform(.12, .34); s.tube([(x, 0, z), (x + .02, h, z + .02)], [.035, .025], 'white', n=5); s.rings([s.ring((x + .02, h + y, z + .02), w, w, 7) for y, w in ((-.02, .11), (.03, .10), (.08, .04))], 'charm', crease=30)
    with along(s, 3, 7.6):                    # what somebody left: a barrel, books, a candle
        s.rings([s.ring((0, y, .32), w, w, 9) for y, w in ((0, .24), (.3, .29), (.55, .29), (.85, .24))], 'wood', crease=30); [s.rings([s.ring((0, y + d, .32), w, w, 9) for d in (0, .06)], 'iron', cap0=False, cap1=False) for y, w in ((.16, .285), (.62, .285))]; [s.box((.01 * k, .89 + .075 * k, .32), (.34, .07, .26), ('red', 'blue', 'leaf')[k], rot=(0, 16 * k - 10, 0)) for k in range(3)]; s.rings([s.ring((.66, y, .26), w, w * .9, 8) for y, w in ((0, .22), (.10, .26), (.36, .17), (.46, .10), (.52, .13))], 'sack', crease=50)
    with along(s, 2, 1.3):
        s.box((0, 2.0, .06), (1.0, .72, .05), 'dark'); s.box((0, 2.0, .09), (.88, .60, .02), 'page'); s.tube([(-.34, 1.84, .105), (-.16, 2.02, .105), (.04, 1.92, .105), (.20, 2.16, .105)], .014, 'red', n=3); [s.blob((x, y, .105), w, m, n=5, k=3) for x, y, w, m in ((-.34, 1.84, .035, 'ink'), (.20, 2.16, .05, 'gold'), (.32, 1.86, .03, 'ink'))]          # a map of where it goes
    lights(s, L, (.36, .34, .50))


@prop(F, 256, ground=None)
def Tunnel1(s):
    """Under Dustwind's buttes: cut with picks and held up with timber, oil lamps on the posts; hands, a sun and running beasts painted on the rock by somebody long before the miners; barrels, a wheel, a tub on its side, sand blown in at the mouth."""
    mats(s); e = 2.2; shell(s, e, .16, seed=2); r = np.random.default_rng(4)
    def rib(i, P):
        lean = .05 * (1 if i % 2 else -1); [s.tube([(q * 2.02, 0, lean), (q * (1.98), 2.0, 0), (q * 1.86, 3.36, 0)], [.16, .145, .14], 'wood', n=6) for q in (-1, 1)]; s.tube([(-2.12, 3.42, 0), (0, 3.50, 0), (2.12, 3.42, 0)], .17, 'wood', n=6); [s.tube([(q * 1.95, 2.55, 0), (q * 1.35, 3.40, 0)], .09, 'plank', n=5) for q in (-1, 1)]; [s.box((q * 1.88, 3.36, 0), (.20, .22, .36), 'iron') for q in (-1, 1)]; [s.rings([[(q * 2.02 + .19 * math.cos(b), y, lean * .5 + .19 * math.sin(b)) for b in np.arange(7) * TAU / 7] for y in (.9, 1.05)], 'sack', cap0=False, cap1=False, crease=30) for q in (-1, 1) if (i + q) % 3 == 0]
        i in (1, 4, 6) and [s.box((x, 3.70, z), (.34, .06, 2.2), 'plank', rot=(0, 2 * math.sin(x * 5), 1.5 * math.sin(x * 9))) for x in np.linspace(-1.5, 1.5, 7) for z in (0,)]
    ribs(s, e, rib); L = []
    for x, z, a in ((-1.62, 2.4 + 1.1, 0), (-1.62, 6.8, 0), (1.62, 6.8, 0), (7.8, 10.62, 0), (7.8, 7.4, 0), (5, 10.62, 0), (11.6, 11.2, 0)):      # oil lamps hung from the caps
        s.tube([(x, 3.34, z), (x, 2.98, z)], .012, 'iron', n=3); s.rings([s.ring((x, y, z), w, w, 7) for y, w in ((2.98, .03), (2.93, .13), (2.88, .10))], 'iron', crease=30); s.rings([s.ring((x, y, z), w, w, 7) for y, w in ((2.88, .075), (2.76, .10), (2.64, .075))], 'glow', crease=30); s.rings([s.ring((x, y, z), w, w, 7) for y, w in ((2.64, .10), (2.52, .12), (2.48, .09))], 'brass', crease=30); L.append((x * .92 + (.8 if x > 7 else 0) * .1, 2.72, z + (-.12 if z > 9 else .12)))
    def flat(P, z, m): s.rings([[(x, y, z + d) for x, y in P] for d in (-.012, .0)], m, cap0=False, crease=20)
    with along(s, 3, 5.0):                    # the paintings
        z = .17; [flat([(-1.4 + q * math.cos(a), 1.95 + q * math.sin(a)) for a in np.arange(12) * TAU / 12], z + d, m) for q, d, m in ((.40, 0, 'ochre'), (.27, .012, 'white'), (.15, .024, 'ochre'))]; [flat([(-1.4 + .46 * math.cos(a - .10), 1.95 + .46 * math.sin(a - .10)), (-1.4 + .46 * math.cos(a + .10), 1.95 + .46 * math.sin(a + .10)), (-1.4 + .74 * math.cos(a), 1.95 + .74 * math.sin(a))], z, 'ochre') for a in np.arange(11) * TAU / 11]
        for j, (x, y, k) in enumerate(((0, 1.55, 1), (.95, 1.85, .8), (1.75, 1.45, .9))):
            flat([(x + a * k, y + b * k) for a, b in ((-.34, .02), (-.20, .16), (.16, .15), (.28, .34), (.40, .36), (.36, .20), (.22, .02), (.10, -.03), (.16, -.28), (.10, -.28), (.02, -.05), (-.18, -.05), (-.26, -.28), (-.32, -.28), (-.28, -.06))], z, 'ochre' if j != 1 else 'white'); [s.tube([(x + .30 * k, y + .34 * k, z + .01), (x + (.30 + .10 * q) * k, y + .50 * k, z + .01), (x + (.22 + .22 * q) * k, y + .60 * k, z + .01)], .014, 'white' if j != 1 else 'ochre', n=3) for q in (-1, 1)]
    with along(s, 0, 5.3):
        for x, y, m in ((-.5, 1.5, 'white'), (0, 1.75, 'ochre'), (.45, 1.42, 'white'), (.15, 1.22, 'ochre')):
            flat([(x + .09 * math.cos(a), y + .10 * math.sin(a)) for a in np.arange(7) * TAU / 7], .17, m); [s.tube([(x + .07 * math.sin(a), y + .07 * math.cos(a), .175), (x + .20 * math.sin(a), y + .20 * math.cos(a), .175)], .018, m, n=3) for a in (-1.2, -.35, 0, .35, .75)]
    with along(s, 1, 4.9):                    # a tub on its side, ore out of it
        with s.at((0, .30, .30), (0, 12, 82)):
            s.rings([[(a * w, y, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((-.42, .24, .20), (.42, .34, .27))], 'rust', cap1='void', crease=20)
        [s.blob((-.55 - .16 * k, .07, .22 + .13 * math.sin(k * 2)), (.10, .08, .09), ('cu', 'stone')[k % 2], n=6, k=4) for k in range(4)]
    with along(s, 5, 4.3):                    # barrels, a crate, a wheel on the wall
        [(s.rings([s.ring((x, y, .30), w, w, 9) for y, w in ((0, .22), (.3, .27), (.55, .27), (.82, .22))], 'wood', crease=30), [s.rings([s.ring((x, y + d, .30), .275, .275, 9) for d in (0, .05)], 'iron', cap0=False, cap1=False) for y in (.18, .58)]) for x in (-.3, .28)]; s.ringtube((-.9, 1.55, .14), .46, .05, 'wood', n=12, k=5); [s.tube([(-.9, 1.55, .14), (-.9 + .45 * math.cos(a), 1.55 + .45 * math.sin(a), .14)], .028, 'plank', n=4) for a in np.arange(8) * TAU / 8]; s.blob((-.9, 1.55, .16), .08, 'iron', n=6, k=4)
    with along(s, 2, 8.8):
        s.box((0, .30, .30), (.80, .60, .50), 'plank'); [s.box((q * .36, .30, .30), (.08, .63, .53), 'dark') for q in (-1, 1)]; s.tube([(.52, .02, .34), (.74, 1.15, .12)], .025, 'plank', n=5); s.rings([[(.74 + x, 1.15 + y, .12 + z) for x, y in ((-.02, -.03), (.02, -.03), (.02, .03), (-.02, .03))] for z in (-.02, .02)], 'iron'); s.tube([(.40, 1.12, .12), (.74, 1.20, .12), (1.08, 1.10, .12)], [.012, .035, .012], 'iron', n=4)
    [quadup(s, P, .07, 'sand') for P in ([(-2.2, 0), (-1.1, 0), (-1.45, .9), (-1.8, 1.9), (-2.2, 2.4)], [(2.2, 0), (2.2, 1.7), (1.8, 1.2), (1.4, .4), (1.2, 0)])]; [quadup(s, P, .13, 'sand') for P in ([(-2.2, 0), (-1.55, 0), (-1.85, 1.2), (-2.2, 1.6)],)]
    with along(s, 0, 10.6):                    # a pot of cactus somebody waters
        s.rings([s.ring((.0, y, .34), w, w, 8) for y, w in ((0, .14), (.26, .20), (.30, .18))], 'cu', cap1='dark', crease=30); s.rings([s.ring((0, y, .34), w, w, 8) for y, w in ((.28, .10), (.5, .13), (.78, .10), (.86, .03))], 'leaf', crease=40); s.tube(bend([(.10, .52, .34), (.24, .54, .34), (.26, .74, .34)], 3), .055, 'leaf', n=6); s.blob((0, .89, .34), .05, 'paint', n=6, k=3)
    lights(s, L, (.38, .32, .37), (1.0, .78, .50), 5.6, 1.35)


@prop(F, 256, ground=None)
def Tunnel2(s):
    """Under Bigdig: a riveted pipe of a passage, hoops of iron, mains and cables along it, a run of grating with something bright under it, cage lamps, an extractor going round to itself, and a goblin's face in pink paint that wasn't in the plans."""
    mats(s); e = 2.4; shell(s, e, 0); r = np.random.default_rng(5)
    def rib(i, P):
        s.tube([(-W + .05, 0, 0)] + [(x * .965, y - .05, 0) for x, y in P] + [(W - .05, 0, 0)], .13, 'iron', n=6); [s.rings([[(q * (W - .02) - q * w, y, z) for w, z in ((0, -.30), (.24, -.24), (.24, .24), (0, .30))][::q] for y in (0, .5)], 'rust', cap0=False, crease=24) for q in (-1, 1)]; [s.blob((x * .92, y - .16, q * .15), .042, 'steel', n=5, k=3) for x, y in P[1:-1] for q in (-1, 1)]
        i in (1, 4) and [s.box((x * .93, y - .185, 0), (.30, .05, .22), ('hazard', 'ink')[k % 2], rot=(0, 0, math.degrees(math.atan2(P[min(k + 1, 8)][1] - P[max(k - 1, 0)][1], P[min(k + 1, 8)][0] - P[max(k - 1, 0)][0])))) for k, (x, y) in enumerate(P) if 1 < k < 7]
    ribs(s, e, rib); L = []
    def main(P, w, m, joint='iron'):
        s.tube(P, w, m, n=7); P = [np.array(p, float) for p in P]
        for a, b in zip(P[:-1], P[1:]):
            if np.linalg.norm(b - a) > 1.2:
                for t in (.18, .82):
                    c = lerp(a, b, t); d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, (0, 1, 0)); u /= np.linalg.norm(u) or 1; v = np.cross(d, u); s.rings([[c + d * h + (u * math.cos(TAU * k / 8) + v * math.sin(TAU * k / 8)) * w * 1.35 for k in range(8)] for h in (-.05, .05)], joint, crease=30)
    main([(-1.96, 2.35, .1), (-1.96, 2.35, 10.9), (-1.9, 2.35, 10.96), (7.9, 2.35, 10.96)], .14, 'cu'); main([(-2.02, 1.95, .1), (-2.02, 1.95, 11.0), (7.9, 1.95, 11.02)], .08, 'verd', 'brass'); main([(2.0, .55, .1), (2.0, .55, 6.6), (2.1, .55, 7.0), (12.0, .55, 7.0), (12.0, .55, 14.9)], .16, 'rust'); [s.tube([(x + .0, y - .02 * math.sin(k), z) for k, (x, y, z) in enumerate(P)], .028, m, n=4) for P, m in (([(1.55, 3.55, .1), (1.5, 3.45, 1.9), (1.55, 3.55, 3.5), (1.5, 3.42, 5.2), (1.55, 3.55, 6.8), (2.4, 3.5, 7.5), (5, 3.55, 7.45), (7.8, 3.55, 7.45), (11.4, 3.5, 7.6), (11.5, 3.5, 14)], 'ink'), ([(1.66, 3.48, .1), (1.62, 3.34, 1.8), (1.66, 3.48, 3.5), (1.62, 3.32, 5.1), (1.66, 3.48, 6.8), (2.4, 3.42, 7.36), (5, 3.48, 7.32), (7.8, 3.48, 7.32), (11.5, 3.42, 7.5), (11.6, 3.42, 14)], 'red'))]
    # the grating, and what's under it
    for x0, x1, z0, z1 in ((-.55, .55, 1.2, 6.4), (3.0, 7.2, 8.45, 9.55)):
        lng = x1 - x0 < z1 - z0; s.box(((x0 + x1) / 2, .026, (z0 + z1) / 2), (x1 - x0, .02, z1 - z0), 'charm'); [s.box(((x0 if q < 0 else x1), .045, (z0 + z1) / 2) if a else ((x0 + x1) / 2, .045, (z0 if q < 0 else z1)), (.10, .04, z1 - z0 + .1) if a else (x1 - x0 + .1, .04, .10), 'steel') for q in (-1, 1) for a in (0, 1)]; T = np.arange(z0 + .2, z1, .24) if lng else np.arange(x0 + .2, x1, .24); [s.box(((x0 + x1) / 2, .046, t) if lng else (t, .046, (z0 + z1) / 2), (x1 - x0, .03, .07) if lng else (.07, .03, z1 - z0), 'iron') for t in T]
        [L.append((x, .5, z, (.60, .95, 1.0), .75, 2.8)) for x, z in (((x0 + x1) / 2, lerp(z0, z1, t)) if lng else (lerp(x0, x1, t), (z0 + z1) / 2) for t in (.2, .5, .8))]
    for k, u in ((0, 2.0), (0, 8.7), (5, 2.2), (3, 4.9), (2, 1.6), (1, 1.9)):          # cage lamps
        with along(s, k, u):
            s.box((0, 2.95, .10), (.30, .30, .20), 'iron'); s.blob((0, 2.86, .32), (.11, .15, .11), 'glow', n=7, k=5); [s.tube([(.13 * math.cos(a), 3.02, .32 + .13 * math.sin(a)), (.14 * math.cos(a), 2.82, .32 + .14 * math.sin(a)), (0, 2.66, .32)], .014, 'steel', n=3) for a in np.arange(5) * TAU / 5]
        (ox, oz), a, _ = WALLS[k]; c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); L.append((ox + c * u + q * .6, 2.75, oz - q * u + c * .6))
    with along(s, 5, 2.3):                    # the extractor
        s.rings([[(q * math.cos(TAU * k / 14), 1.55 + q * math.sin(TAU * k / 14), z) for k in range(14)] for q, z in ((.72, .02), (.72, .26), (.60, .30), (.60, .06))], 'rust', cap0=False, cap1='void', crease=30); [s.mesh(np.array([(.10 * math.cos(a), 1.55 + .10 * math.sin(a), .16), (.55 * math.cos(a - .25), 1.55 + .55 * math.sin(a - .25), .10), (.55 * math.cos(a + .25), 1.55 + .55 * math.sin(a + .25), .22)]), [(0, 1, 2), (2, 1, 0)], 'steel', orient=False) for a in np.arange(5) * TAU / 5]; s.blob((0, 1.55, .18), .12, 'brass', n=7, k=4); [s.tube([(x, 1.55 - math.sqrt(max(0, .38 - x * x)), .30), (x, 1.55 + math.sqrt(max(0, .38 - x * x)), .30)], .016, 'steel', n=3) for x in (-.4, -.2, 0, .2, .4)]
    def flat(P, z, m): s.rings([[(x, y, z + d) for x, y in P] for d in (-.012, .0)], m, cap0=False, crease=20)
    with along(s, 3, 3.5):                    # the face
        z = .06; flat([(x, 1.35 + y) for x, y in ((-.46, .05), (-.36, -.30), (0, -.48), (.36, -.30), (.46, .05), (.30, .34), (0, .42), (-.30, .34))], z, 'paint'); [flat([(q * x, 1.35 + y) for x, y in ((.40, .14), (1.02, .40), (.42, -.12))][::q], z, 'paint') for q in (-1, 1)]; [flat([(q * .19 + .11 * math.cos(a), 1.42 + .10 * math.sin(a)) for a in np.arange(8) * TAU / 8], z + .014, 'ink') for q in (-1, 1)]; [flat([(q * .19 + .04 * math.cos(a), 1.42 + .04 * math.sin(a)) for a in np.arange(6) * TAU / 6], z + .028, 'charm') for q in (-1, 1)]; flat([(-.30, 1.18), (.30, 1.18), (.20, 1.02), (-.20, 1.02)], z + .014, 'ink'); [flat([(x - .05, 1.18), (x + .05, 1.18), (x, 1.08)], z + .028, 'white') for x in (-.2, -.07, .07, .2)]
        flat([(1.35, .95), (1.5, 1.0), (1.42, 1.75), (1.3, 1.7)], z, 'paint'); flat([(1.33, .72), (1.48, .76), (1.46, .88), (1.32, .84)], z, 'paint')
    with along(s, 2, 5.4):                    # valves, a gauge, a locker, a notice with a falling goblin on it
        [(s.ringtube((x, 1.55, .30), .22, .03, m, n=10, k=4), [s.tube([(x, 1.55, .30), (x + .21 * math.cos(a), 1.55 + .21 * math.sin(a), .30)], .018, m, n=3) for a in np.arange(4) * TAU / 4 + .4], s.tube([(x, 1.55, .02), (x, 1.55, .32)], .05, 'brass', n=5)) for x, m in ((-.5, 'red'), (.05, 'verd'))]; s.box((1.35, 1.0, .22), (.85, 2.0, .42), 'verd'); [s.box((1.35 + q * .2, 1.0, .44), (.36, 1.86, .03), 'verd') for q in (-1, 1)]; [s.box((1.35 + q * .2, 1.62 - .08 * k, .46), (.22, .03, .02), 'ink') for q in (-1, 1) for k in range(3)]; s.box((1.35 + .03, 1.0, .47), (.04, .20, .03), 'steel')
        s.rings([[(x, y, z) for x, y in ((-1.75, 1.5), (-1.15, 1.5), (-1.45, 2.05))] for z in (.04, .08)], 'hazard', crease=20); s.blob((-1.42, 1.80, .09), (.04, .05, .01), 'ink', n=6, k=3); s.tube([(-1.44, 1.74, .09), (-1.50, 1.62, .09), (-1.58, 1.60, .09)], .018, 'ink', n=3); s.tube([(-1.50, 1.62, .09), (-1.42, 1.56, .09)], .018, 'ink', n=3); s.tube([(-1.44, 1.72, .09), (-1.34, 1.72, .09)], .015, 'ink', n=3)
    with along(s, 1, 4.9):
        s.box((0, .85, .24), (1.0, .8, .46), 'iron'); s.box((0, 1.0, .48), (.7, .3, .03), 'charm'); [s.blob((-.32 + .16 * k, .66, .49), .035, m, n=5, k=3) for k, m in enumerate(('glow', 'red', 'glow', 'verd', 'red'))]; [s.tube([(x, 1.25, .2), (x, 2.2, .12), (x + .1, 3.3, .3)], .035, 'ink', n=4) for x in (-.3, .1, .35)]
    lights(s, L, (.38, .35, .44), (1.0, .80, .54), 5.6, 1.4)


# ------------------------------------------------------------------ signs and steps
@prop(F, 48, n=2, ground=None)
def Board(s, i):
    """The back a sign's lettered on: planks on two iron straps, 2.2 wide and 1 high about its middle, .1 deep; the reader looks along +z, so its front is at z -.05. Set side by side for a longer one, and stretched to fit."""
    mats(s); r = np.random.default_rng(20 + i); n = 4
    for k in range(n):
        y = -.5 + (k + .5) / n; a, b = 1.10 - (.05 * r.random() if k % 2 else 0), 1.10 - (0 if k % 2 else .05 * r.random()); s.rings([[(x, y + q * .118, z) for q, z in ((-1, -.045), (1, -.045), (1, .040), (-1, .040))] for x in (-a, b)], ('wood', 'dark')[(k + i) % 2], crease=20)
    [s.box((x, 0, .052), (.10, 1.04, .03), 'iron') for x in (-.72, .72)]; [s.box((x, q * .505, .0), (.10, .03, .11), 'iron') for x in (-.72, .72) for q in (-1, 1)]; [s.blob((x, y, .068), .025, 'steel', n=5, k=3) for x in (-.72, .72) for y in (-.36, .36)]


@prop(F, 48, n=3, ground=None)
def Step(s, i):
    """A step, 2 m of it along x: its tread at y 0, its front edge at z -.5 (you come up from -z), 1 deep and .4 down to the one below; the edge worn hollow where feet go, a crack, a chip gone. @Wall."""
    mats(s); r = np.random.default_rng(30 + i); X = np.linspace(-1, 1, 6); worn = [(.0, .0), (.012, .03), (.028, .05), (.030, .055), (.014, .03), (.0, .0)] if i < 2 else [(0, 0)] * 6; P = [[(x, y, z) for y, z in ((-.62, -.44), (-.10, -.44), (-.085, -.5 + b), (-.03 - a, -.5 + b), (-a, -.46 + b), (-a * .5, .1), (0, .5))] for x, (a, b) in zip(X, worn)]
    s.rings([list(q) for q in P], 'twall', cap0=False, cap1=False, closed=False, crease=30)
    i == 1 and s.tube([(-.3, .004, -.45), (-.2, .004, -.1), (-.28, .004, .2)], .008, 'ink', n=3); i == 2 and [s.blob((x, -.02, z), (.10, .05, .07), 'moss', n=6, k=3) for x, z in ((-.8, -.46), (.55, -.44))]


@prop(F, 16, ground=None)
def Cheek(s):
    """The side of a flight of steps, one step's worth: 1 high (its top at y 0) and 1 deep along z, facing +x. @Wall."""
    mats(s); quad(s, (0, -1, .5), (0, -1, -.5), (0, 0, -.5), (0, 0, .5), 'twall')
