"""World 3's hub, part 7 (family Bigdig): railings, galleries, sills and rugs: what keeps you on the cogs, and what's underfoot."""
import math

import numpy as np

from floors import Floor
from props import prop
from props_bigdig import COGS, F, GATES, NAMES, TAU, ZIP, gear, mats, off, pipe_rail, pt, wall_r, zip_at
from rooms_bigdig import GALLERIES, WELLS, openings
from props_bigdig2 import gauge
from psxkit.sculpt import bend, lerp, vec


def ring_rail(s, R, gaps, y=0.0, step=3, gap=2.2, lamps=0):
    """A pipe railing round a circle, but for its gaps (bearing, half width)."""
    free = lambda a: all(abs(math.radians(off(a, b))) * R > w for b, w in gaps); n = int(round(360 / step)); A = [360 * k / n for k in range(n)]; start = next((k for k in range(n) if not free(A[k])), None)
    if start is None:
        pipe_rail(s, [tuple(pt(a, R)[[0, 2]]) for a in A[::2] + [360]], y, gap=gap); return
    run = []
    for k in range(start, start + n + 1):
        a = A[k % n] + 360 * (k // n)
        if free(a):
            run.append(a)
        elif len(run) > 1:
            m = max(1, int(round((run[-1] - run[0]) / (2 * step)))); pipe_rail(s, [tuple(pt(q, R)[[0, 2]]) for q in np.linspace(run[0], run[-1], m + 1)], y, gap=gap); run = []
        else:
            run = []


@prop(F, 64, n=len(NAMES), ground=None)
def CogRail(s, i):
    """The railing round a cog, and round the hole in it where the drill goes through; open where there's a way on or off. Middle of its floor at the origin."""
    mats(s, 99); n = NAMES[i]; x, z, y, R, well = COGS[n]; ring_rail(s, R - .20, openings(n), gap=2.4 if R > 12 else 2.0)
    if well:
        ring_rail(s, well + .22, WELLS.get(n, []), step=6, gap=1.9)


@prop(F, 32, n=len(GALLERIES), ground=None)
def Gallery(s, i):
    """A walk along the shaft's wall, on brackets (in the hub's own place). @Grate, Under, Plate; Glow."""
    name = list(GALLERIES)[i]; mats(s, 12); y, P = GALLERIES[name]; n = len(P) // 2; I, O = P[:n], P[n:][::-1]; r0 = 57.0 if name == 'Arrive' else 56.9
    f = Floor([(0, 0), (1, 0), (1, 1)]); f.base = False; f.deck(y, P, .30, 'tgrate', 'tunder', 'tplate'); f.build(s); B = [math.degrees(math.atan2(a, b)) % 360 for a, b in I]; onto = [math.hypot(a, b) > r0 + .05 for a, b in I]          # (where it joins its cog)
    run = []; lifts = [(255.0, 1.15)]
    for k in range(int(B[0] * 2), int(B[-1] * 2) + 1):
        b = k / 2; j = int(np.clip(np.searchsorted(B, b) - 1, 0, n - 2)); free = not (onto[j] or onto[j + 1]) and all(abs(math.radians(b - q)) * r0 > w for q, w in lifts)
        if free:
            run.append(b)
        if (not free or k == int(B[-1] * 2)) and len(run) > 1:
            pipe_rail(s, [tuple(pt(q, r0 + .15)[[0, 2]]) for q in np.linspace(run[0], run[-1], max(2, int((run[-1] - run[0]) / 5) + 1))], y, gap=2.0)
        if not free:
            run = []
    for b, way in ((B[0], name == 'Quay'), (B[-1], False)):          # its two ends (at the quay's south one the long stair comes in)
        for a, c in (((r0 + .15, 58.4), (61.7, 63.0)) if way else ((r0 + .15, 63.0),)):
            pipe_rail(s, [tuple(pt(b, a)[[0, 2]]), tuple(pt(b, c)[[0, 2]])], y, gap=1.6)
    for b in np.arange(B[0] + 3, B[-1], 6.0):   # brackets, a lamp under each
        w = wall_r(b, y - 4); s.tube([pt(b, r0 + .3, y - .3), pt(b, w + .3, y - 4.4)], .16, 'iron', n=4); s.tube([pt(b, r0 + .3, y - .42), pt(b, 63.4, y - .42)], .14, 'iron', n=4); s.blob(pt(b, r0 + .8, y - .72), (.22, .16, .22), 'bulb', n=7, k=4)


@prop(F, 32, ground=None)
def Sill(s):
    """A plate over the crack between a cog and a tunnel's mouth: 5.6 wide, 3.4 deep, its middle at the origin, its top at y .03. @Hazard, Grate, Plate."""
    mats(s, 12); s.box((0, -.09, 0), (5.6, .24, 3.4), 'tgrate'); [s.box((q * 2.7, -.08, 0), (.30, .26, 3.5), 'thazard') for q in (-1, 1)]; [s.tube([(q * 2.7, .0, -1.6), (q * 2.7, 1.05, -1.6), (q * 2.7, 1.05, 1.6), (q * 2.7, .0, 1.6)], .055, 'brass', n=5) for q in (-1, 1)]; [s.tube([(q * 2.7, .55, -1.6), (q * 2.7, .55, 1.6)], .035, 'iron', n=4) for q in (-1, 1)]; [s.tube([(q * 1.6, -.2, 1.2), (q * 1.6, -2.4, 2.2)], .12, 'iron', n=4) for q in (-1, 1)]


@prop(F, 32, ground=None)
def Jetty(s):
    """Where you step off the square to the drill's lift: a plate 2.3 wide and 1.7 deep, its outer edge at z 0, going to -z; rails. @Grate, Hazard."""
    mats(s, 12); s.box((0, -.10, -.78), (2.3, .20, 1.7), 'tgrate'); s.box((0, -.09, -1.60), (2.34, .22, .16), 'thazard'); [s.tube([(q * 1.10, -.05, .05), (q * 1.10, 1.05, .05), (q * 1.10, 1.05, -1.55), (q * 1.10, -.05, -1.55)], .055, 'brass', n=5) for q in (-1, 1)]; [s.tube([(q * 1.10, .55, .05), (q * 1.10, .55, -1.55)], .035, 'iron', n=4) for q in (-1, 1)]; [s.tube([(q * .9, -.2, -1.3), (q * .9, -1.6, .3)], .10, 'iron', n=4) for q in (-1, 1)]


@prop(F, 64, n=4, ground=None)
def Mat(s, i):
    """A rug: 0 tartan, 3.2 x 2.2, 1 round, a cog on it, 2.6 across, 2 a runner, 1.2 x 4.2, 3 a hide of patches, 2.2 across. @Cloth; Paint, Fabric."""
    mats(s, 99)
    if i in (0, 2):
        w, d = ((1.6, 1.1), 0, (.6, 2.1))[i]; s.box((0, .012, 0), (2 * w, .024, 2 * d), 'tcloth'); [s.box((0, .016, q * (d - .06)), (2 * w + .02, .030, .12), 'cloth') for q in (-1, 1)]
        if i == 0:
            [s.box((q * (w + .07), .010, -d + .11 + .22 * k), (.14, .012, .05), 'rope') for q in (-1, 1) for k in range(10)]
        else:
            [s.box((-.5 + .2 * k, .010, q * (d + .07)), (.05, .012, .14), 'rope') for q in (-1, 1) for k in range(6)]
    elif i == 1:
        s.tube([(0, 0, 0), (0, .022, 0)], 1.3, 'cloth', n=22); gear(s, (0, .020, 0), 1.0, .014, 'enam', 12, (90, 0, 0)); s.tube([(0, .02, 0), (0, .034, 0)], .34, 'cloth', n=14)
    else:
        r = np.random.default_rng(3); O = [(1.1 * (1 + .14 * math.sin(3 * a) + .05 * r.uniform(-1, 1)) * math.sin(a), 1.0 * (1 + .14 * math.sin(3 * a)) * math.cos(a)) for a in np.arange(20) * TAU / 20]; s.rings([[(x * k, y, z * k) for x, z in O] for y, k in ((0, 1), (.022, .98))], 'enam2', crease=20, cap0=False); [s.slab([(-.22, -.17), (.20, -.20), (.24, .18), (-.18, .20)], .008, ('enam', 'cream', 'hide', 'verdi')[k], c=(.5 * math.cos(k * 1.7), .026, .45 * math.sin(k * 1.7)), rot=(90, 40 * k, 0)) for k in range(4)]


@prop(F, 64, ground=None)
def Notice(s):
    """A board to read, 3.4 x 2.4, its middle at the origin, its back at z 0: pipes round it, bulbs along the top, two spanners holding it up. (What it says is the game's.) Paint, Glow."""
    mats(s, 99); s.box((0, 0, .02), (3.3, 2.3, .04), 'walnut'); w, h = 1.66, 1.16
    [s.tube([(-w, q * h, .06), (w, q * h, .06)], .07, 'copper', n=6) for q in (-1, 1)]; [s.tube([(q * w, -h, .06), (q * w, h, .06)], .07, 'copper', n=6) for q in (-1, 1)]; [s.blob((a * w, b * h, .06), .13, 'brass', n=7, k=5) for a in (-1, 1) for b in (-1, 1)]; [s.blob((x, h + .15, .10), .055, 'bulb', n=5, k=3) for x in np.linspace(-1.4, 1.4, 8)]; [s.box((q * 1.1, h + .28, .04), (.10, .5, .04), 'steel') for q in (-1, 1)]; s.box((0, -h - .16, .06), (1.0, .16, .10), 'enam')


@prop(F, 64)
def Projector(s):
    """What throws the pictures: a lamphouse, two reels, a lens to +z, on three legs; 1.9 high. Paint, Glow."""
    mats(s, 99); [s.tube([(.55 * math.sin(a), 0, .55 * math.cos(a)), (0, .95, 0)], .035, 'iron', n=4) for a in (.5, 2.6, 4.7)]; s.box((0, 1.20, 0), (.46, .50, .80), 'enam', bevel=.04); s.tube([(0, 1.24, .40), (0, 1.24, .72)], [.13, .17], 'brass', n=10); s.tube([(0, 1.24, .70), (0, 1.24, .74)], .13, 'bulb', n=10)
    for z, r in ((-.22, .34), (.26, .28)):
        gear(s, (.28, 1.62 + r * .3, z), r, .05, 'steel', 12, (0, 90, 0), spokes=5); s.tube([(.25, 1.62 + r * .3, z), (.31, 1.62 + r * .3, z)], r * .7, 'night', n=12)
    s.tube([(-.10, 1.45, -.2), (-.10, 1.72, -.2)], .10, 'iron', n=7); s.rings([s.ring((-.10, 1.72 + h, -.2), q, q, 7) for q, h in ((.16, 0), (.02, .14))], 'iron', crease=20); s.tube([(.24, 1.1, .1), (.40, 1.1, .1)], .03, 'steel', n=5); s.blob((.42, 1.02, .1), .04, 'walnut', n=6, k=4)


@prop(F, 64, ground=None)
def FishTank(s):
    """What's in the middle of the hotel's lobby: a tank of lit water in brass, 4.6 across and 4.4 high (clockwork fish inside), a bench round its foot. Paint, Glow, Neon, @Quilt."""
    mats(s, 99); n = 20; R = lambda r, y: [(r * math.sin(TAU * k / n), y, r * math.cos(TAU * k / n)) for k in range(n)]
    s.rings([R(3.05, 0), R(3.05, .44), R(2.35, .44)], ['enam', 'tquilt'], cap0=False, cap1=False, crease=25); s.rings([R(2.35, .44), R(2.35, .95), R(2.50, 1.0), R(2.50, 1.15), R(2.2, 1.2)], ['enam', 'brass', 'brass', 'brass'], cap0=False, cap1=False, crease=25); s.tube([(0, 1.0, 0), (0, 1.12, 0)], 2.2, 'neon', n=n)
    s.rings([R(2.2, 3.9), R(2.5, 3.95), R(2.5, 4.15), R(1.9, 4.4), R(.5, 4.62), R(.4, 4.62)], 'brass', cap0=False, crease=25); s.tube([(0, 3.86, 0), (0, 3.92, 0)], 2.2, 'bulb', n=n)
    for k in range(10):
        a = TAU * k / 10; s.tube([(2.24 * math.sin(a), 1.1, 2.24 * math.cos(a)), (2.24 * math.sin(a), 3.98, 2.24 * math.cos(a))], .07, 'brass', n=5); s.blob((3.06 * math.sin(a), .22, 3.06 * math.cos(a)), .08, 'gold', n=5, k=3)
    for k in range(9):                          # weed and a sunk crown
        a, q = k * 2.4, 1.6 * math.sqrt(k / 9); x, z = q * math.cos(a), q * math.sin(a); s.tube([(x + .16 * math.sin(t * 5 + k), 1.1 + (1.0 + .16 * k) * t, z + .16 * math.cos(t * 4 + k)) for t in np.linspace(0, 1, 6)], [.07, .06, .05, .04, .03, .005], ('leafy', 'verdi')[k % 2], n=4, flat=(1.5, .5))
    s.lathe([(.34, 1.12), (.38, 1.40)], 'gold', n=10, cap0=False, cap1=False); [s.spike((.36 * math.cos(a), 1.38, .36 * math.sin(a)), (.42 * math.cos(a), 1.66, .42 * math.sin(a)), .07, 'gold', n=4, steps=1) for a in np.arange(6) * TAU / 6]


# ------------------------------------------------------------------ the arch home
@prop(F, 64, ground=None)
def HomeArch(s):
    """The arch home, as goblins would build one if you showed them a drawing: two pistons, half a cogwheel over the top, a dial for how far, valves. You come out of it towards +z; its hole is 4.2 wide and 5.6 high. @Plate, Hazard; Paint, Fabric, Glow, Neon, Neon2."""
    mats(s, 6); s.rings([[(r * math.cos(a), y, r * .62 * math.sin(a)) for a in np.linspace(0, TAU, 19)[:-1]] for r, y in ((4.5, -.05), (4.4, .14))], 'tplate', cap0=False)
    for q in (-1, 1):
        x = q * 2.95; s.box((x, .45, 0), (1.65, .75, 1.5), 'thazard', bevel=.06); s.tube([(x, .8, 0), (x, 2.4, 0)], .62, 'enam', n=12); s.tube([(x, 2.4, 0), (x, 3.55, 0)], .40, 'steel', n=10); [s.belt((x, y, 0), .63, .63, .14, .05, 'brass', n=12) for y in (.95, 2.25)]; s.box((x, 3.55, 0), (1.5, .30, 1.3), 'iron', bevel=.05)
        for k in range(3):
            s.tube([(x + q * .82, .9 + .55 * k, .35), (x + q * .82, 1.25 + .55 * k, .35)], .10, ('neon', 'bulb', 'neon2')[k], n=7); s.tube([(x + q * .82, .84 + .55 * k, .35), (x + q * .82, .92 + .55 * k, .35)], .14, 'brass', n=7)
        s.tube(bend([(x + q * .5, .3, -.6), (x + q * 1.1, 1.5, -.6), (x + q * .9, 3.6, -.5), (q * 2.6, 5.4, -.4)], 7), .10, 'copper', n=6)
    n = 11; c = 3.45; O = []
    for k in range(n):                          # the wheel over the top
        for d, r in ((-.32, 2.95), (-.19, 3.42), (.19, 3.42), (.32, 2.95)):
            O.append((math.pi * (1 - (k + .5 + d) / n), r))
    s.rings([[(r * math.cos(a), c + r * math.sin(a), z) for a, r in O] + [(2.18 * math.cos(a), c + 2.18 * math.sin(a), z) for a, _ in O[::-1]] for z in (-.42, .42)], 'brass', crease=25); [s.blob((2.62 * math.cos(a), c + 2.62 * math.sin(a), .46), .11, 'gold', n=5, k=3) for a in np.linspace(.15, math.pi - .15, 9)]
    s.tube([(2.16 * math.cos(a), c + 2.16 * math.sin(a), .30) for a in np.linspace(0, math.pi, 13)], .055, 'neon', n=4); s.tube([(2.16 * math.cos(a), c + 2.16 * math.sin(a), -.30) for a in np.linspace(0, math.pi, 13)], .055, 'neon2', n=4); [s.tube([(q * 2.14, .75, z), (q * 2.14, c, z)], .055, m, n=4) for q in (-1, 1) for z, m in ((.30, 'neon'), (-.30, 'neon2'))]
    with s.at((0, 6.75, .30), (0, 180, 0)):
        gauge(s, 0, 0, .62, -.05, -40)
    for q in (-1, 1):                           # where its board hangs, 7.4 to 8.6 up
        s.tube([(q * 2.4, 6.2, 0), (q * 2.6, 8.7, 0)], .09, 'iron', n=5); s.blob((q * 2.6, 8.8, 0), (.16, .20, .16), 'bulb', n=7, k=5)


@prop(F, 64, ground=None)
def HomeVeil(s):
    """What's in it, seen from both sides. @Veil."""
    mats(s, 99); P = [(-2.14, .14), (2.14, .14), (2.14, 3.45)] + [(2.14 * math.cos(a), 3.45 + 2.14 * math.sin(a)) for a in np.linspace(0, math.pi, 13)[1:-1]] + [(-2.14, 3.45)]; n = len(P); V = np.array([(0, 2.9, z) for z in (.05, -.05)] + [(x, y, z) for z in (.05, -.05) for x, y in P]); s.mesh(V, [(0, 2 + k, 2 + (k + 1) % n) for k in range(n)] + [(1, 2 + n + (k + 1) % n, 2 + n + k) for k in range(n)], 'tveil', orient=False)


# ------------------------------------------------------------------ water that isn't gold
@prop(F, 32, n=2, ground=None)
def Pool(s, i):
    """A sheet of water lying at y 0: 0 round, 1 across half, 1 the quay's basin, 9.5 across half, with a lit rim. @Bed (the water); Glow."""
    mats(s, 60); R = (1.0, 9.55)[i]; n = (18, 36)[i]; J = (0, .5, 1.0) if i == 0 else (0, .3, .6, .85, 1.0); V = [(0, 0, 0)] + [(R * r * math.sin(TAU * k / n), 0, R * r * math.cos(TAU * k / n)) for r in J[1:] for k in range(n)]; f = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(1 + j * n + k, 1 + (j + 1) * n + k, 1 + (j + 1) * n + (k + 1) % n, 1 + j * n + (k + 1) % n) for j in range(len(J) - 2) for k in range(n)]; V = np.array(V); s.mesh(V, [q if np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]])[1] > 0 else q[::-1] for q in f], 'tbed', orient=False)
    if i:
        s.ringtube((0, .06, 0), R + .02, .06, 'spirit', n=40, k=4, rot=(90, 0, 0))


@prop(F, 64, n=2, ground=None)
def CogPad(s, i):
    """A lily pad with teeth, floating at y 0: 0 bare, 1 with a flower that's a lamp. .9 across. Leaf, Petal, Glow."""
    mats(s, 99); gear(s, (0, .02, 0), .45, .03, 'leaf', 11, (90, 0, 0), hub='leafy')
    if i:
        s.blob((0, .12, 0), .08, 'spirit', n=7, k=4); [s.spike((.05 * math.cos(a), .05, .05 * math.sin(a)), (.24 * math.cos(a), .24, .24 * math.sin(a)), .06, 'blossom', n=4, steps=1, flat=(1, .4)) for a in np.arange(8) * TAU / 8]


@prop(F, 64, ground=None)
def Doorstep(s):
    """What's outside a house on the rim, right of its door (3.4 across, 1.2 deep, its back at z 0, facing -z): a seat off a tram, a boot-scraper, a window box of moss. Paint, Cap, Glow, Leaf."""
    mats(s, 99); s.box((-.6, .47, -.42), (1.5, .06, .42), 'enam'); s.box((-.6, .82, -.16), (1.5, .34, .05), 'enam', rot=(10, 0, 0)); [s.tube([(-.6 + q * .62, 0, -.55), (-.6 + q * .62, .46, -.42), (-.6 + q * .62, 1.0, -.12)], .035, 'iron', n=4) for q in (-1, 1)]

    with s.at((1.05, 0, -.45)):
        s.lathe([(.20, 0), (.30, .05), (.34, .40), (.30, .44)], 'copper', n=10, cap1='clay')
        for k, (a, h, r) in enumerate(((.3, .42, .20), (2.4, .28, .15), (4.2, .56, .17))):
            c = (.12 * math.cos(a), .42, .12 * math.sin(a)); s.tube([c, (c[0] * 1.5, .42 + h, c[2] * 1.5)], [.045, .035], 'stalk', n=5)
            with s.at((c[0] * 1.5, .42 + h, c[2] * 1.5)):
                s.lathe([(r, -.02), (r * .8, r * .42), (.01, r * .7)], 'cap', n=8, cap0='spirit')


# ------------------------------------------------------------------ the quick way down
@prop(F, 64, ground=None)
def ZipLine(s):
    """The cable from the rim down to the trams, a gantry at either end of it, bulbs all along (in the hub's own place; the chair's the game's). Paint, Glow."""
    mats(s, 99); a, b = np.array(ZIP[0]), np.array(ZIP[1]); d = (b - a) * [1, 0, 1]; d /= np.linalg.norm(d); r = np.array([d[2], 0, -d[0]]); up = np.array([0, 3.05, 0]); P = [np.array(zip_at(u)) + up for u in np.linspace(0, 1, 25)]
    A, B = a - d * 1.7 + up + [0, .55, 0], b + d * 1.5 + up; P = [A] + P + [B]; s.tube(P, .055, 'iron', n=4)
    for k in range(2, len(P) - 2):
        s.tube([P[k], P[k] + [0, .26, 0]], .025, 'iron', n=3); s.blob(P[k] + [0, .42, 0], (.13, .17, .13), 'bulb', n=6, k=4)
    for p, foot, q in ((A, a[1] - .25, -1), (B, b[1] - .25, 1)):
        yaw = math.degrees(math.atan2(d[0], d[2]))
        for e in (-1, 1):
            c = p + r * e * 1.25; s.tube([(c[0], foot, c[2]), c + [0, .25, 0]], .13, 'enam', n=6); s.blob(c + [0, .42, 0], (.16, .19, .16), 'bulb', n=7, k=5); t = c + d * q * 1.3; s.tube([(t[0], foot, t[2]), c - [0, .5, 0]], .07, 'iron', n=4); s.box((c[0], foot + .05, c[2]), (.42, .10, .42), 'iron', rot=(0, yaw, 0))
        s.tube([p - r * 1.4 + [0, .02, 0], p + r * 1.4 + [0, .02, 0]], .12, 'enam', n=6)
        with s.at(tuple(p + d * q * .12), (0, yaw, 0)):
            gear(s, (0, 0, 0), .36, .14, 'gold', 11, spokes=5); s.box((0, .52, 0), (2.0, .42, .10), 'enam', bevel=.03)


@prop(F, 64, ground=None)
def ZipChair(s):
    """What you go down it in: a seat for two off a tram on a pair of pulleys, facing +z, its footboard at y 0, the cable 3.05 up. Paint, Fabric, Glow."""
    mats(s, 99); s.box((0, -.03, .30), (1.36, .07, .74), 'plank'); [s.box((0, .44, -.20 + .13 * k), (1.36, .05, .11), 'enam' if k % 2 else 'enam2') for k in range(4)]; [s.box((0, .62 + .14 * k, -.30 - .03 * k), (1.36, .11, .04), 'enam2' if k % 2 else 'enam', rot=(-12, 0, 0)) for k in range(4)]
    for q in (-1, 1):
        s.tube(bend([(q * .70, -.02, .62), (q * .70, .02, .02), (q * .70, .46, .10), (q * .70, .70, .20), (q * .70, .72, -.24), (q * .70, 1.12, -.38), (q * .62, 2.0, -.20), (q * .10, 2.86, 0)], 14), .040, 'brass', n=5); s.tube([(q * .70, .46, .12), (q * .70, .46, -.28)], .035, 'brass', n=4); s.blob((q * .74, 1.22, -.40), (.10, .13, .10), 'bulb', n=7, k=4)
    s.box((0, 2.90, 0), (.24, .26, .50), 'enam', bevel=.04); [gear(s, (0, 3.13, z), .17, .07, 'gold', 9, rot=(0, 90, 0)) for z in (-.30, .30)]; [s.box((q * .07, 3.0, 0), (.03, .30, .84), 'iron') for q in (-1, 1)]; s.tube([(0, 2.78, 0), (0, 2.45, 0)], .02, 'rope', n=3); s.blob((0, 2.40, 0), .06, 'enam2', n=6, k=4)
