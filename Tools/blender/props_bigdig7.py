"""World 3's hub, part 7 (family Bigdig): railings, galleries, sills and rugs: what keeps you on the cogs, and what's underfoot."""
import math

import numpy as np

from floors import Floor
from props import prop
from props_bigdig import COGS, F, GATES, NAMES, TAU, gear, mats, off, pipe_rail, pt, wall_r
from rooms_bigdig import GALLERIES, WELLS, openings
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
