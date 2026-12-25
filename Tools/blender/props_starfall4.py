"""World 1's hub, part 4 (family Starfall): the rim. Eighteen dorm houses stand on the sea wall, two private rooms in each (their insides are props_dorm.py),
and a headland of rock closes over every tunnel.

Modelled in a bay's own frame on the sea wall: x along it (clockwise), z = 0 the wall's outer face (r 134.4), +z out to sea, y 0 the sea walk's level."""
import math

import numpy as np

from people import dk, lt
from props import prop
from props_green import card, clump, flower
from props_starfall import F, TAU, arch_pts, half, leaded, mats, pierced, pt, quadz, surround
from props_starfall2 import crescent, star5
from props_street import cog
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec

# the house, in metres (props_dorm.py and the layout use these too)
X, Z0, Z1, FLOOR2, EAVE = 5.6, 3.4, 13.0, 5.5, 10.7           # half its width; its front and back; the upper room's floor; where the roof starts
WALL_T = .3
DOOR = (-2.9, 1.9, 2.9)                                          # the doors: middle, width, height (both floors the same)
SEA = (0.0, 4.6, 1.05, 2.8)                                      # the window over the sea: middle, width, foot, height
STAIR = (15.4, 6.2, 1.3, 3.1)                                    # the outside stair: its foot's x, its head's x, between these z


def plate(s, O, U, V, xs, ys, mat, holes=(), want=None, uv=None):
    """A flat piece in cells, O + U x + V y, with square holes [(x0, x1, y0, y1)]: small cells take the lamps' light better than one great face."""
    O, U, V = (np.array(q, float) for q in (O, U, V)); n = np.cross(U, V) if want is None else np.array(want, float); X_ = sorted({round(float(q), 4) for q in list(xs) + [h[k] for h in holes for k in (0, 1) if xs[0] < h[k] < xs[-1]]}); Y_ = sorted({round(float(q), 4) for q in list(ys) + [h[k] for h in holes for k in (2, 3) if ys[0] < h[k] < ys[-1]]})
    for a, b in zip(X_, X_[1:]):
        for c, d in zip(Y_, Y_[1:]):
            mx, my = (a + b) / 2, (c + d) / 2
            if any(h[0] < mx < h[1] and h[2] < my < h[3] for h in holes):
                continue
            q = [(a, c), (b, c), (b, d), (a, d)]; quadz(s, [O + U * x + V * y for x, y in q], mat, n, None if uv is None else [(x * uv, y * uv) for x, y in q])


def cells(a, b, step):
    return np.linspace(a, b, max(1, int(round((b - a) / step))) + 1)


@prop(F, 64, ground=-999)
def DormBase(s):
    """The ledge a dorm house stands on: a paved doorstep garden behind the sea wall, the bastion under the house down to the sea, and the outside stair up to the balcony before the upper door."""
    mats(s, 6); x0, x1 = -8.72, 17.5
    plate(s, (0, -.012, 0), (1, 0, 0), (0, 0, 1), cells(x0, x1, 3.2), [-1.45, 1.0, Z0 + .02], 'tpave', want=(0, 1, 0))
    for a, b, holes in ((x0, -X - .1, 0), (X + .1, x1, 0)):          # what holds the garden up
        plate(s, (0, 0, Z0), (1, 0, 0), (0, 1, 0), cells(a, b, 3.0), [-8.5, -4, 0], 'tstone', want=(0, 0, 1))
    for q, x in ((-1, x0), (1, x1)):
        plate(s, (x, 0, 0), (0, 0, 1), (0, 1, 0), [-.7, 1.4, Z0], [-8.5, -4, 0], 'tstone', want=(q, 0, 0))
    for x in (9.0, 14.6):
        s.rings([[(x + a * .8, y, Z0 - .05 + b * d) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, d in ((-9, 2.2), (-3, 1.3), (-.6, .5))], 'tstone', crease=20, cap0=False)
    for a, b, z in ((x0 + .1, -X - .2, Z0 - .15), (X + .2, x1 - .1, Z0 - .15)):             # a low wall round it
        s.box(((a + b) / 2, .42, z), (b - a, .86, .34), 'tstone'); s.box(((a + b) / 2, .90, z), (b - a + .1, .14, .52), 'ttrim', bevel=.03)
    for x in (x0 + .18, x1 - .18):
        s.box((x, .42, 1.4), (.34, .86, 3.5), 'tstone'); s.box((x, .90, 1.4), (.52, .14, 3.6), 'ttrim', bevel=.03); s.box((x, .62, Z0 - .15), (.62, 1.26, .62), 'ttrim', bevel=.03); s.blob((x, 1.42, Z0 - .15), (.27, .27, .27), 'trim2', n=8, k=5)
    # the bastion
    P = lambda q, y: [(-X - q, y, Z0 + .1), (X + q, y, Z0 + .1), (X + q, y, Z1 + q), (-X - q, y, Z1 + q)]; s.rings([P(1.0, -18), P(.75, -9), P(.42, -3), P(.16, -.35)], 'tstone', crease=20, cap0=False, cap1=False); s.rings([P(.16, -.35), P(.34, -.30), P(.34, -.02), P(.10, .16)], 'ttrim', crease=20, cap0=False, cap1=False)
    for x, z, a in ((-X - .44, 8.2, -90), (X + .44, 8.2, 90), (0, Z1 + .46, 0)):              # cellar lights, lit
        with s.at((x, -3.6, z), (0, a, 0)):
            for u in ((-1.9, 1.9) if a == 0 else (0,)):
                Q = arch_pts(u, 1.0, 0, 1.5, 'round', 5); quadz(s, [(p, q, .05) for p, q in Q], 'lampg', (0, 0, 1)); s.tube([(p, q, .06) for p, q in Q], .13, 'ttrim', n=4); [s.tube([(u + e * .22, .02, .10), (u + e * .22, 1.3, .10)], .03, 'iron', n=4) for e in (-1, 1)]
    # the stair along the front, solid underneath, and its rails
    a, b, z0, z1 = STAIR; n = 22; dx = (b - a) / n; up = FLOOR2 / n
    for k in range(n):
        u, v, y = a + dx * k, a + dx * (k + 1), up * (k + 1); quadz(s, [(u, y, z0), (v, y, z0), (v, y, z1), (u, y, z1)], 'tstone', (0, 1, 0)); quadz(s, [(u, y - up, z0), (u, y, z0), (u, y, z1), (u, y - up, z1)], 'ttrim', (1, 0, 0))
        for z, w in ((z0, -1), (z1, 1)):
            quadz(s, [(u, 0, z), (v, 0, z), (v, y, z), (u, y, z)], 'tstone', (0, 0, w))
    plate(s, (b, 0, 0), (0, 0, 1), (0, 1, 0), [z0, z1], [0, FLOOR2], 'tstone', want=(-1, 0, 0))
    Q = arch_pts(8.4, 1.3, 0, 2.2, 'round', 6); quadz(s, [(p, q, z0 - .02) for p, q in Q], 'night', (0, 0, -1)); s.tube([(p, q, z0 - .03) for p, q in Q], .13, 'ttrim', n=4); [s.tube([(8.0 + .2 * (k % 5) + .1 * (k // 5 % 2), .12 + .19 * (k // 5), z0 + .3), (8.0 + .2 * (k % 5) + .1 * (k // 5 % 2), .12 + .19 * (k // 5), z0 - .16)], .09, ('woodt', 'darkt')[k % 2], n=6) for k in range(20)]          # logs under it
    for z in (z0 + .06, z1 - .06):
        s.tube([(a, .98, z), (b, FLOOR2 + .98, z)], .055, 'darkt', n=5); [s.tube([(a + dx * k, up * k, z), (a + dx * k, up * k + .98, z)], .04, 'iron', n=4) for k in range(0, n + 1, 2)]; s.blob((a, 1.12, z), .12, 'gold', n=7, k=4)
    # the balcony: boards on posts with a brace each, a balustrade, window boxes
    c0, c1, w0 = -X - .1, b, 1.05; plate(s, (0, FLOOR2, 0), (1, 0, 0), (0, 0, 1), cells(c0, c1, 3), [w0, Z0 + .02], 'tdeck', want=(0, 1, 0)); plate(s, (0, FLOOR2 - .26, 0), (1, 0, 0), (0, 0, 1), cells(c0, c1, 3), [w0, Z0 + .02], 'twood', want=(0, -1, 0)); s.box(((c0 + c1) / 2, FLOOR2 - .14, w0), (c1 - c0, .30, .14), 'darkt'); s.box((c0, FLOOR2 - .14, (w0 + Z0) / 2), (.14, .30, Z0 - w0), 'darkt')
    for x in (c0 + .15, .9, c1 - .15):
        s.tube([(x, 0, w0 + .18), (x, 2.6, w0 + .18), (x, FLOOR2 - .26, w0 + .18)], [.15, .12, .14], 'darkt', n=6); s.box((x, .12, w0 + .18), (.46, .26, .46), 'ttrim', bevel=.02); [s.tube(bend([(x, FLOOR2 - 1.5, w0 + .18), (x + q * .25, FLOOR2 - .7, w0 + .18), (x + q * 1.0, FLOOR2 - .30, w0 + .18)], 4), .075, 'darkt', n=5) for q in (-1, 1) if c0 < x + q < c1]
    y = FLOOR2; s.tube([(c0 + .06, y + 1.0, Z0), (c0 + .06, y + 1.0, w0 + .06), (c1, y + 1.0, w0 + .06)], .055, 'darkt', n=5); s.tube([(c0 + .06, y + .14, Z0), (c0 + .06, y + .14, w0 + .06), (c1, y + .14, w0 + .06)], .035, 'darkt', n=4); [s.tube([(x, y + .14, w0 + .06), (x, y + 1.0, w0 + .06)], .028, 'darkt', n=4) for x in np.arange(c0 + .4, c1, .40)]; [s.tube([(c0 + .06, y + .14, z), (c0 + .06, y + 1.0, z)], .028, 'darkt', n=4) for z in (1.6, 2.1, 2.6, 3.1)]
    for x in (-4.2, .2, 3.6):
        s.box((x, y + .72, w0 - .10), (1.5, .26, .26), 'wood', bevel=.02); [flower(s, (x + (k - 3) * .21, y + .82, w0 - .10 + .04 * (-1) ** k), .22 + .05 * (k % 3), .075, k % 3) for k in range(7)]; clump(s, (x, y + .84, w0 - .10), .30, n=6, b=3)


def lit(s, x, y, w, h, kind='round', z=.0, trim='ttrim', nx=2, ny=2):
    """A window in the plane z, looking +z: warm light behind leads (nobody can see in)."""
    P = arch_pts(x, w, y, h, kind, 6); quadz(s, [(a, b, z + .03) for a, b in P], 'lampg', (0, 0, 1)); s.tube([(a, b, z + .05) for a, b in P + ([P[0]] if kind == 'square' else [])], .12, trim, n=4); [s.tube([(x - w / 2 + w * k / nx, y, z + .06), (x - w / 2 + w * k / nx, y + h * (.95 if nx % 2 == 0 and k == nx // 2 else .8), z + .06)], .03, 'darkt', n=4) for k in range(1, nx)]; [s.tube([(x - w / 2, y + h * k / ny * .92, z + .06), (x + w / 2, y + h * k / ny * .92, z + .06)], .03, 'darkt', n=4) for k in range(1, ny)]


def porthole(s, x, y, r, z=0.0, trim='gold'):
    P = [(x + r * math.cos(a), y + r * math.sin(a), z + .03) for a in np.linspace(0, TAU, 13)[:-1]]; quadz(s, P, 'lampg', (0, 0, 1)); s.ringtube((x, y, z + .05), r, .09, trim, n=12, k=4); [s.blob((x + r * math.cos(a), y + r * math.sin(a), z + .12), .04, trim, n=4, k=3) for a in np.linspace(0, TAU, 7)[:-1]]


def lantern(s, x, y, z):
    """A lantern on a bracket out of the wall behind it (+z)."""
    s.tube(bend([(x, y + .5, z), (x, y + .62, z - .25), (x, y + .42, z - .42)], 4), .03, 'iron', n=4); s.lathe([(.05, 0), (.13, .04), (.11, .30), (.15, .34), (.03, .46)], 'lampg', n=6) if False else None
    with s.at((x, y, z - .42)):
        s.lathe([(.12, .0), (.14, .04), (.11, .06)], 'iron', n=6); s.lathe([(.10, .06), (.12, .18), (.10, .32)], 'lampg', n=6); s.lathe([(.16, .32), (.10, .42), (.02, .48)], 'iron', n=6)


@prop(F, 64, n=4, ground=None)
def DormHouse(s, i):
    """A dorm house's outside, two rooms high, the same doors and sea windows in each: 0 a timbered cottage on a stone foot, 1 a stone tower-house with a turret at its corner, 2 a toadstool's fat stalk, 3 a ship's hull planked round. Slots Paint (its trim)."""
    mats(s, 6); s.paint('plaster', 'plain', C(.95, .88, .74), brush=.3); s.paint('stalk', 'plain', C(.96, .90, .80), brush=.35); s.paint('strake', 'wood', C(.62, .40, .24), grain='x'); s.paint('strake2', 'wood', C(.50, .31, .19), grain='x'); m = ('twall', 'twall', 'stalk', 'strake')[i]; m2 = ('plaster', 'twall', 'stalk', 'strake2')[i]; dx, dw, dh = DOOR; wx, ww, wf, wh = SEA
    for y0, y1, mat in ((0, FLOOR2, m), (FLOOR2, EAVE, m2)):
        plate(s, (0, 0, Z0), (1, 0, 0), (0, 1, 0), cells(-X, X, 2.8), cells(y0, y1, 2.7), mat, [(dx - dw / 2, dx + dw / 2, y0, y0 + dh)], (0, 0, -1)); plate(s, (0, 0, Z1), (1, 0, 0), (0, 1, 0), cells(-X, X, 2.8), cells(y0, y1, 2.7), mat, [(wx - ww / 2, wx + ww / 2, y0 + wf, y0 + wf + wh)], (0, 0, 1))
        for q in (-1, 1):
            plate(s, (q * X, 0, 0), (0, 0, 1), (0, 1, 0), cells(Z0, Z1, 3.2), cells(y0, y1, 2.7), mat, want=(q, 0, 0))
        for x0, x1, ya, yb, za, zb in ((dx - dw / 2, dx + dw / 2, y0, y0 + dh, Z0, Z0 + WALL_T), (wx - ww / 2, wx + ww / 2, y0 + wf, y0 + wf + wh, Z1 - WALL_T, Z1)):             # the openings' own sides
            for q, x in ((1, x0), (-1, x1)):
                quadz(s, [(x, ya, za), (x, yb, za), (x, yb, zb), (x, ya, zb)], 'ttrim', (q, 0, 0))
            quadz(s, [(x0, yb, za), (x1, yb, za), (x1, yb, zb), (x0, yb, zb)], 'ttrim', (0, -1, 0)); s.box(((x0 + x1) / 2, ya - .05, (za + zb) / 2), (x1 - x0 + .2, .124, WALL_T + .16), 'ttrim', bevel=.01)
        # the doorway dressed: posts, a hood with a crest's place, lanterns
        t = ('darkt', 'ttrim', 'paint', 'darkt')[i]
        for q in (-1, 1):
            s.box((dx + q * (dw / 2 + .14), y0 + dh / 2, Z0 - .06), (.28, dh, .22), t, bevel=.02); lantern(s, dx + q * (dw / 2 + .62), y0 + 2.0, Z0)
        s.box((dx, y0 + dh + .15, Z0 - .08), (dw + .8, .30, .28), t, bevel=.02); s.rings([[(dx - 1.45, y0 + dh + .32, z), (dx, y0 + dh + 1.0, z), (dx + 1.45, y0 + dh + .32, z), (dx + 1.45, y0 + dh + .20, z), (dx, y0 + dh + .86, z), (dx - 1.45, y0 + dh + .20, z)] for z in (Z0, Z0 - .75)], ('troof', 'troof', 'paint', 'strake2')[i], crease=20)
        # a lit window beside it, painted over inside
        with s.at((0, 0, Z0), (0, 180, 0)):
            (lit(s, -2.4, y0 + 1.2, 2.0, 1.9, ('square', 'point', 'round', 'square')[i], nx=3, ny=2) if i != 3 else [porthole(s, x, y0 + 2.1, .55) for x in (-1.2, -3.4)]); (s.box((-2.4, y0 + 1.06, .14), (2.4, .18, .42), 'wood', bevel=.02), [flower(s, (-3.3 + .3 * k, y0 + 1.14, .18), .24 + .05 * (k % 3), .08, k % 3) for k in range(7)]) if i in (0, 2) else None
        with s.at((0, 0, Z1)):                                         # round the sea window
            # what's behind it, for whoever's out at sea: lamplight, curtains, bars, all facing out only (from the room you look straight through them)
            f = lambda P, mat, z: quadz(s, [(wx + x, y0 + wf + y, z) for x, y in P], mat, (0, 0, 1)); h = ww / 2; f([(-h, 0), (h, 0), (h, wh), (-h, wh)], 'glass', -.20)
            [f([(q * h, 0), (q * h * .66, 0), (q * h * .52, wh * .42), (q * h * .26, wh), (q * h, wh)], 'paint', -.185) for q in (-1, 1)]; [f([(x - .04, 0), (x + .04, 0), (x + .04, wh), (x - .04, wh)], 'darkt', -.17) for x in (-h / 3, h / 3)]; f([(-h, wh * .62), (h, wh * .62), (h, wh * .62 + .08), (-h, wh * .62 + .08)], 'darkt', -.165)
            [s.box((wx + q * (ww / 2 + .16), y0 + wf + wh / 2, .06), (.32, wh + .5, .26), t, bevel=.02) for q in (-1, 1)]; s.box((wx, y0 + wf + wh + .16, .08), (ww + .9, .32, .32), t, bevel=.02); s.box((wx, y0 + wf - .14, .16), (ww + .8, .22, .50), 'ttrim', bevel=.03); [s.tube(bend([(wx + q * 2.2, y0 + wf - .2, .2), (wx + q * 2.3, y0 + wf - .8, .12), (wx + q * 2.2, y0 + wf - 1.1, 0)], 3), .10, t, n=5) for q in (-1, 1)]
    if i == 0:                  # beams over plaster, a stone foot
        L = lambda a, b, w=.20: s.tube([a, b], w * .62, 'darkt', n=4)
        for f, W, z in (((0, 0, Z0 - .02), 0, 0), ((0, 0, Z1 + .02), 180, 0)):
            with s.at(f, (0, 180 - W, 0)):
                g = -1 if W == 0 else 1; [L((x, FLOOR2 - .1, 0), (x, EAVE, 0)) for x in (-X + .1, -X * .36 if W == 0 else -2.9, X * .16 if W == 0 else 2.9, X - .1)]; L((-X, FLOOR2 + .02, 0), (X, FLOOR2 + .02, 0), .30); L((-X, EAVE - .1, 0), (X, EAVE - .1, 0), .26); L((-X, FLOOR2 + 3.55 if W == 0 else FLOOR2 + 4.1, 0), (X, FLOOR2 + 3.55 if W == 0 else FLOOR2 + 4.1, 0)); [L((q * X * .98, FLOOR2 + .1, 0), (q * 3.4, FLOOR2 + 2.2, 0)) for q in (-1, 1)] if W else None
        for q in (-1, 1):
            with s.at((q * (X + .02), 0, 8.2), (0, q * 90, 0)):
                [L((x, FLOOR2 - .1, 0), (x, EAVE, 0)) for x in (-4.7, -1.6, 1.6, 4.7)]; [L((-4.8, y, 0), (4.8, y, 0), .26) for y in (FLOOR2 + .02, EAVE - .1)]; [L((e * 4.6, FLOOR2 + .2, 0), (e * 1.7, EAVE - .3, 0)) for e in (-1, 1)]; lit(s, 0, FLOOR2 + 1.5, 1.5, 1.9, 'square'); lit(s, -2.2, 1.3, 1.2, 2.0, 'round'); lit(s, 2.2, 1.3, 1.2, 2.0, 'round'); s.box((0, FLOOR2 + 1.36, .16), (1.9, .16, .40), 'wood', bevel=.02); [flower(s, (-.75 + .25 * k, FLOOR2 + 1.44, .18), .22 + .05 * (k % 3), .08, k % 3) for k in range(7)]
    elif i == 1:                # quoins, a string course, ivy, a round turret on the seaward corner
        for x, z in ((-X, Z0), (X, Z0), (-X, Z1)):
            [s.box((x + math.copysign(.10, x), .35 + .70 * k, z + (.10 if z > 5 else -.10)), (.72 if k % 2 else .5, .60, .5 if k % 2 else .72), 'ttrim', bevel=.02) for k in range(15)]
        s.rings([[(-X - q, y, Z0 - q), (X + q, y, Z0 - q), (X + q, y, Z1 + q), (-X - q, y, Z1 + q)] for y, q in ((FLOOR2 - .42, 0), (FLOOR2 - .36, .16), (FLOOR2 - .12, .16), (FLOOR2 - .06, 0))], 'ttrim', crease=20, cap0=False, cap1=False)
        with s.at((X + .82, 0, Z1 + .82)):         # (clear of the rooms' own corner)
            s.rings([s.ring((0, y, 0), q, q, 10) for y, q in ((-2.6, .25), (-.4, 1.2), (.4, 1.5), (13.2, 1.45))], 'twall', crease=30); s.rings([s.ring((0, y, 0), q, q, 10) for y, q in ((13.0, 1.5), (13.2, 1.95), (13.5, 1.95))], 'ttrim', crease=20); s.rings([s.ring((0, y, 0), q, q, 10) for y, q in ((13.4, 2.1), (15.6, 1.0), (18.4, .08))], 'troof', crease=40); s.blob((0, 18.5, 0), .16, 'gold', n=7, k=4); s.spike((0, 18.5, 0), (0, 19.6, 0), .07, 'gold', n=5, steps=1)
            for a, y in ((40, 2.4), (80, 7.0), (10, 10.6), (60, 11.4)):
                with s.at((0, 0, 0), (0, a, 0)):
                    lit(s, 0, y, .55, 1.3, 'round', 1.42, nx=1, ny=2)
        for q in (-1, 1):
            with s.at((q * (X + .01), 0, 8.2), (0, q * 90, 0)):
                [lit(s, x, y, 1.0, 2.2, 'point') for x, y in ((-2.4, 1.4), (.9, 1.4), (-2.4, FLOOR2 + 1.4), (.9, FLOOR2 + 1.4))]; [clump(s, (-4.4 + .5 * math.sin(k * 2.1), .3 + .42 * k, .08), .55, n=5, b=3) for k in range(12)]
    elif i == 2:                # it bulges; gills of trim; round windows; small ones growing at its foot
        for x, z, a in ((-X, Z0, 225), (X, Z0, 135), (X, Z1, 45), (-X, Z1, 315)):
            s.tube([(x + math.copysign(.52, x), y, z + (.52 if z > 5 else -.52)) for y in (-.1, 1.5, 4, 7, EAVE)], [1.05, .92, .80, .78, .92], 'stalk', n=8)
        for y, q in ((FLOOR2 - .3, .16), (EAVE - 1.2, .20)):
            s.rings([[(-X - e, yy, Z0 - e), (X + e, yy, Z0 - e), (X + e, yy, Z1 + e), (-X - e, yy, Z1 + e)] for yy, e in ((y - .3, .0), (y - .1, q), (y + .1, q), (y + .3, 0))], 'paint', crease=60, cap0=False, cap1=False)
        for q in (-1, 1):
            with s.at((q * (X + .01), 0, 8.2), (0, q * 90, 0)):
                [porthole(s, x, y, r, 0, 'paint') for x, y, r in ((-2.2, 2.4, .8), (1.2, 1.9, .55), (2.4, 3.3, .4), (-1.4, FLOOR2 + 2.2, .7), (1.9, FLOOR2 + 2.0, .8))]
        for x, z, h, w in ((X + 1.2, 11.6, 2.4, 1.0), (X + 1.9, 10.2, 1.5, .7), (-X - 1.1, 12.0, 1.9, .8)):
            s.tube([(x - np.sign(x) * .5, -2.5, z), (x, 0, z), (x, h, z)], [.32, .26, .18], 'stalk', n=7); s.rings([s.ring((x, h + y, z), q * w, q * w, 10) for y, q in ((-.10, .5), (-.12, 1.0), (.12, 1.02), (.45, .66), (.62, .1))], 'paint', crease=60); [s.blob((x + w * .62 * math.cos(a), h + .34, z + w * .62 * math.sin(a)), (.13, .08, .13), 'white', n=6, k=3) for a in (.3, 1.7, 3.1, 4.6)]
    else:                       # strakes lapped over each other, ribs, portholes, a rope and an anchor
        for k in range(1, 13):
            y = k * EAVE / 13; s.rings([[(-X - q, yy, Z0 - q), (X + q, yy, Z0 - q), (X + q, yy, Z1 + q), (-X - q, yy, Z1 + q)] for yy, q in ((y - .10, .09), (y + .02, .01))], ('strake', 'strake2')[k % 2], crease=20, cap0=False, cap1=False) if abs(y - 1.6) > 9 else None
        for x, z in ((-X, Z0), (X, Z0), (-X, Z1), (X, Z1)):
            s.tube([(x, -.2, z), (x, EAVE, z)], .22, 'darkt', n=6)
        for q in (-1, 1):
            with s.at((q * (X + .02), 0, 8.2), (0, q * 90, 0)):
                [porthole(s, x, y, .48) for x, y in ((-3.0, 2.2), (0, 2.2), (3.0, 2.2), (-1.5, FLOOR2 + 2.4), (1.5, FLOOR2 + 2.4))]; [s.tube([(x, 0, .06), (x, EAVE, .06)], .12, 'darkt', n=4) for x in (-1.5 * 1.0 - .0, 1.5)] if False else None; s.tube(bend([(-4.6, FLOOR2 + .4, .2), (-1.5, FLOOR2 - .5, .3), (1.5, FLOOR2 - .5, .3), (4.6, FLOOR2 + .4, .2)], 8), .07, 'rope', n=5); [s.ringtube((x, FLOOR2 - .7, .28), .36, .10, ('red', 'white')[k % 2], n=10, k=5) for k, x in enumerate((-1.5, 1.5))]


@prop(F, 64, n=4, ground=None)
def DormRoof(s, i):
    """What tops it, from its eaves (y 0) up: 0 a steep gable with a dormer and a crooked chimney, 1 a wizard's hat, brim and all, 2 a toadstool's cap, 3 a boat turned over, keel up. Slots Paint."""
    mats(s, 6); s.paint('strake', 'wood', C(.62, .40, .24), grain='x'); s.paint('strake2', 'wood', C(.50, .31, .19), grain='x'); s.paint('stalk', 'plain', C(.96, .90, .80), brush=.35); s.paint('capp', 'plain', C(.97, .97, .97), slot='Paint', brush=.4); s.paint('plaster', 'plain', C(.95, .88, .74), brush=.3); zc = (Z0 + Z1) / 2
    if i == 0:
        prof = [(-7.0, -.9), (-3.9, 2.3), (0, 7.2), (3.9, 2.3), (7.0, -.9)]; Z = [Z0 - 1.1, zc - 2, zc + 2, Z1 + .9]; sag = (0, -.25, -.25, 0)
        for (z0, a), (z1, b) in zip(zip(Z, sag), list(zip(Z, sag))[1:]):
            for (x0, y0), (x1, y1) in zip(prof, prof[1:]):
                n = (y0 - y1, x1 - x0); quadz(s, [(x0, y0 + a, z0), (x1, y1 + a, z0), (x1, y1 + b, z1), (x0, y0 + b, z1)], 'troof', (n[0], n[1], 0)); quadz(s, [(x0, y0 + a - .28, z0), (x1, y1 + a - .28, z0), (x1, y1 + b - .28, z1), (x0, y0 + b - .28, z1)], 'twood', (-n[0], -n[1], 0))
        for z, w in ((Z0 - 1.1, -1), (Z1 + .9, 1)):
            [s.tube([(x0, y0 - .14, z), (x1, y1 - .14, z)], .20, 'darkt', n=4) for (x0, y0), (x1, y1) in zip(prof, prof[1:])]; s.spike((0, 6.6, z), (0, 8.6, z), .16, 'gold', n=5, steps=1)
        for z, w in ((Z0, -1), (Z1, 1)):          # the gable walls, a round light in each
            quadz(s, [(-X, -.02, z), (X, -.02, z), (3.7, 2.0, z), (0, 6.8, z), (-3.7, 2.0, z)], 'plaster', (0, 0, w))
            with s.at((0, 0, z), (0, 0 if w > 0 else 180, 0)):
                porthole(s, 0, 3.0, .75, 0, 'ttrim'); [s.tube([(a, b, .03), (c, d, .03)], .13, 'darkt', n=4) for a, b, c, d in ((-X, .08, X, .08), (-3.6, 1.95, 3.6, 1.95), (-1.6, 2.0, -.6, 5.6), (1.6, 2.0, .6, 5.6))]
        with s.at((3.6, 2.2, zc + .6)):
            s.box((.4, .9, 0), (2.2, 2.4, 1.8), 'plaster', bevel=.02); [s.rings([[(-1.2, 3.1, 0), (1.8, 2.9, 0), (1.8, 2.7, 0), (-1.2, 2.9, 0)] if False else [(x, 3.0, 0), (x, 1.95, q * 1.25), (x, 1.78, q * 1.25), (x, 2.8, 0)] for x in (-1.6, 1.8)], 'troof', crease=20) for q in (-1, 1)]
            with s.at((1.5, 0, 0), (0, 90, 0)):
                lit(s, 0, .5, 1.0, 1.3, 'round')
        s.tube([(-3.2, 2.0, zc + 2.6), (-3.4, 5.0, zc + 2.6), (-3.2, 7.4, zc + 2.6), (-3.5, 8.8, zc + 2.6)], [.62, .55, .52, .50], 'tstone', n=4, phase=.5, crease=20); s.box((-3.52, 8.9, zc + 2.6), (1.0, .24, 1.0), 'ttrim', rot=(0, 0, 4), bevel=.03); [s.lathe([(0, 0)], 'dark') if False else s.tube([(-3.7 + .4 * k, 9.0, zc + 2.6), (-3.7 + .4 * k, 9.7, zc + 2.6)], [.15, .12], 'trim2', n=6) for k in (0, 1)]
    elif i == 1:
        s.rings([s.ring((0, y, zc), a, b, 12, power=p) for y, a, b, p in ((-.35, X + 1.9, 6.6, 3.2), (-.10, X + 2.0, 6.7, 3.2), (.25, X + .3, 5.2, 3.0), (1.2, 4.9, 4.5, 2.6))], 'troof', crease=30, cap0='twood', cap1=False)
        path = [(0, 1.1, zc), (.1, 3.6, zc), (.5, 6.4, zc - .2), (1.3, 8.8, zc - .3), (2.9, 10.4, zc - .3), (4.6, 10.7, zc - .2)]; s.tube(bend(path, 10), [(0, 4.8), (.2, 3.7), (.45, 2.3), (.7, 1.25), (.88, .55), (1, .10)], 'troof', n=12); s.rings([s.ring((0, y, zc), a, b, 12, power=2.7) for y, a, b in ((.9, 5.12, 4.75), (1.0, 5.2, 4.8), (1.9, 4.72, 4.35), (2.0, 4.6, 4.25))], 'paint', crease=30, cap0=False, cap1=False)
        with s.at((0, 1.45, zc - 4.7)):
            s.slab(star5(.85), .22, 'gold', rot=(0, 180, 0)); s.box((0, 0, 0), (0, 0, 0), 'gold') if False else None
        s.ringtube((4.7, 10.5, zc - .2), .22, .05, 'gold', n=9, k=4); s.slab(star5(.55), .12, 'lampg', c=(4.75, 9.75, zc - .2), rot=(0, 30, 0))
        for a, y, r in ((30, 4.2, 2.9), (200, 5.4, 2.4), (110, 3.2, 3.7)):
            q = pt(r, a, y) + [.2, 0, zc]
            with s.at(q, (-24, a, 0)):
                porthole(s, 0, 0, .52, 0, 'gold')
        [s.slab(star5(.34), .08, 'gold', c=pt(r, a, y) + [x, 0, zc], rot=(-28, a, 20)) for a, y, r, x in ((70, 5.0, 2.9, .3), (150, 3.9, 3.5, .1), (260, 4.4, 3.2, .1), (320, 6.8, 2.0, .6), (170, 7.4, 1.8, .8))]
    elif i == 2:
        s.rings([s.ring((0, y, zc), a, a * .96, 16) for y, a in ((-.1, 5.4), (-.75, 8.2), (-.45, 9.0), (.6, 9.1), (2.6, 7.9), (4.6, 5.6), (6.0, 2.9), (6.5, .3))], 'capp', crease=70, cap0=False); s.rings([s.ring((0, y, zc), a, a * .96, 16) for y, a in ((-.72, 8.3), (.4, 5.2))], 'stalk', cap0=False, cap1=False); r = np.random.default_rng(3)
        for k in range(16):             # gills, and spots
            a = k * TAU / 16; quadz(s, [(5.3 * math.cos(a), .2, zc + 5.1 * math.sin(a)), (8.2 * math.cos(a), -.70, zc + 7.9 * math.sin(a)), (6.7 * math.cos(a), -.62, zc + 6.4 * math.sin(a))], 'trim2', (-math.sin(a), 0, math.cos(a))); quadz(s, [(5.3 * math.cos(a), .2, zc + 5.1 * math.sin(a)), (8.2 * math.cos(a), -.70, zc + 7.9 * math.sin(a)), (6.7 * math.cos(a), -.62, zc + 6.4 * math.sin(a))], 'trim2', (math.sin(a), 0, -math.cos(a)))
        for k in range(13):
            u = (.10, .32, .32, .55, .55, .55, .55, .78, .78, .78, .78, .78, .78)[k]; a = k * 2.399; R = np.interp(u, (0, .32, .55, .8, 1), (0, 4.6, 6.9, 8.4, 9.1)); y = np.interp(R, (0, 2.9, 5.6, 7.9, 9.1), (6.5, 6.0, 4.6, 2.6, .6)); w = .55 + .35 * r.random(); s.blob((R * math.cos(a), y, zc + R * .96 * math.sin(a)), (w, .30, w), 'white', n=8, k=3, rot=(math.degrees(u * 1.0) * math.sin(a) * .8, 0, -math.degrees(u * 1.0) * math.cos(a) * .8))
        for a in (.5, 2.6, 4.9):          # a chimney like a small cap, dormers like eyes
            q = np.array([6.9 * math.cos(a), 2.9, zc + 6.6 * math.sin(a)])
            with s.at(q, (0, 90 - math.degrees(a), 0)):
                s.blob((0, .35, .2), (1.1, 1.0, 1.0), 'capp', n=9, k=5); porthole(s, 0, .35, .6, 1.08, 'gold')
        s.tube([(2.2, 4.6, zc + 2), (2.4, 7.6, zc + 2.1)], [.45, .38], 'stalk', n=7); s.rings([s.ring((2.4, y, zc + 2.1), q, q, 9) for y, q in ((7.4, .4), (7.45, .85), (7.7, .8), (8.1, .2))], 'capp', crease=60)
    else:
        n = 9; Zs = np.linspace(Z0 - 1.9, Z1 + 2.2, n); W = [(.12, 1.9), (3.6, .9), (5.6, .3), (6.3, 0), (6.45, 0), (6.3, 0), (5.7, .25), (4.4, .7), (2.9, 1.3)]; sect = lambda w, l: [(-w, -.55 + l), (-w * .98, 1.1 + l * .7), (-w * .72, 3.0 + l * .4), (-w * .30, 4.3 + l * .2), (0, 4.75 + l * .1), (w * .30, 4.3 + l * .2), (w * .72, 3.0 + l * .4), (w * .98, 1.1 + l * .7), (w, -.55 + l)]
        for k in range(n - 1):
            A, B = sect(*W[k]), sect(*W[k + 1])
            for j in range(8):
                q = [(*A[j], Zs[k]), (*A[j + 1], Zs[k]), (*B[j + 1], Zs[k + 1]), (*B[j], Zs[k + 1])]; c = np.mean(q, 0); quadz(s, q, ('strake', 'strake2')[j % 2] if j not in (0, 7) else 'paint', (c[0], c[1] - .4, (c[2] - zc) * .2)); quadz(s, [(x * .97, y - .12, z) for x, y, z in q], 'strake2', (-c[0], -c[1] + .4, -(c[2] - zc) * .2))
        A = sect(*W[-1]); quadz(s, [(x, y, Zs[-1]) for x, y in A], 'strake', (0, 0, 1)); s.tube([(0, sect(*W[k])[4][1] + .16, Zs[k]) for k in range(n)], .20, 'darkt', n=5); s.tube(bend([(0, 6.6 * .8, Zs[0]), (0, 4.0, Zs[0] - .7), (0, 2.0, Zs[0] - .5)], 5), [.22, .20, .18, .16, .22, .3], 'gold', n=6)
        for q in (-1, 1):
            [porthole_side(s, q, z) for z in (5.6, 8.2, 10.8)]; s.tube([(q * (w + .12), -.40 + l, z) for (w, l), z in zip(W, Zs)], .16, 'darkt', n=5)
        s.tube([(1.6, 4.0, 10.6), (1.6, 6.3, 10.6), (1.6, 6.9, 10.2), (1.6, 6.9, 9.7)], [.30, .28, .30, .34], 'brass', n=8); s.tube([(0, 4.8, zc), (0, 9.6, zc)], [.13, .06], 'darkt', n=6); s.slab([(0, 0), (1.9, -.55), (0, -1.2)], .04, 'paint', c=(.06, 9.4, zc), rot=(0, 24, 0)); [s.blob((0, 5.6 + .0 * k, zc), .12, 'gold', n=6, k=4) for k in (0,)]; s.tube([(0, 8.6, zc), (0, 4.6, Zs[1])], .025, 'rope', n=3); s.tube([(0, 8.6, zc), (0, 4.6, Zs[-2])], .025, 'rope', n=3); [s.blob((0, lerp(8.6, 4.6, u) - .16, lerp(zc, z, u)), (.10, .13, .10), 'lampg', n=6, k=4) for z in (Zs[1], Zs[-2]) for u in (.2, .4, .6, .8)]


def porthole_side(s, q, z):
    with s.at((q * 5.55, 1.9, z), (-24, q * 90, 0)):
        porthole(s, 0, 0, .42, .0)


# ------------------------------------------------------------------ rock over the tunnels
@prop(F, 16, n=3, ground=-999)
def Headland(s, i):
    """The rock a tunnel goes into, a gate's frame (the tunnel's mouth at z 1.6, its bend to +x): twin crags with a saddle between, sheer at the front, falling into the sea behind, green on the shelves."""
    mats(s, 7); r = np.random.default_rng(60 + i); xs = [-17.0, -14, -11, -8, -5.2, -2.95, 0, 2.95, 5.2, 8, 11, 14, 17.5, 21, 24.5, 27.5]; zs = [1.5, 4.5, 8, 12, 16, 20.5, 25, 30, 35, 40, 44]; pk = [((-9.5, 15, 25, 13), (15, 18, 32, 15), (3, 33, 17, 15)), ((-8, 19, 33, 14), (17, 14, 22, 13), (6, 31, 20, 14)), ((-10, 13, 21, 12), (10, 24, 35, 16), (20, 12, 19, 10))][i]
    def h(x, z):
        y = max([0] + [t * max(0, 1 - math.hypot(x - a, z - b) / w) ** 1.15 for a, b, t, w in pk]); y = max(y, 7.4 + 1.2 * math.sin(x * .5 + i) + 1.0 * math.sin(z * .45 + x * .2)) if z < 26 else y + 3 * math.sin(x * .3)
        e = min((x + 17) / 7, (27.5 - x) / 7, (44 - z) / 9, 1); e = max(0, e); y = lerp(-19, y, math.sin(e * math.pi / 2) ** .8) + (1.0 * math.sin(x * 1.3 + z * .9 + i * 2) if 0 < e < 1 else 0)
        return max(y, 6.4) if -4.5 < x < 14.6 and z < 18.5 else y
    H = np.array([[h(x, z) for z in zs] for x in xs]); V = lambda a, b: np.array([xs[a] + (.7 * math.sin(a * 2.1 + b * 1.7) if 0 < b and 0 < a < len(xs) - 1 else 0), H[a, b], zs[b] + (.8 * math.sin(a * 1.3 + b * 2.9) if 0 < b < len(zs) - 1 else 0)])
    for a in range(len(xs) - 1):
        for b in range(len(zs) - 1):
            for T in (((a, b), (a, b + 1), (a + 1, b + 1)), ((a, b), (a + 1, b + 1), (a + 1, b))) if (a + b) % 2 else (((a, b), (a, b + 1), (a + 1, b)), ((a + 1, b), (a, b + 1), (a + 1, b + 1))):
                P = np.array([V(*t) for t in T]); n = np.cross(P[1] - P[0], P[2] - P[0]); n = n if n[1] > 0 else -n; quadz(s, P, 'tgrass' if n[1] / (np.linalg.norm(n) + 1e-9) > .80 and P[:, 1].mean() > -3 else 'trock', n)
        x0, x1 = xs[a], xs[a + 1]; y0, y1 = H[a, 0], H[a + 1, 0]; foot = 5.1 if -3 < (x0 + x1) / 2 < 3 else -9          # the front, open where the tunnel goes in
        Y = [lerp(foot, 1, u) for u in (0,)]
        for u0, u1 in ((0, .5), (.5, 1)):
            f = lambda x, y, u: (x, lerp(foot, y, u), 1.5 - (.9 * math.sin(u * math.pi) * (1 + .5 * math.sin(x * 1.7)) if foot < 0 else 0)); quadz(s, [f(x0, y0, u0), f(x1, y1, u0), f(x1, y1, u1), f(x0, y0, u1)], 'trock', (0, 0, -1))
    for k in range(7):          # boulders at its feet
        x = r.uniform(-20, 30); s.blob((x, -9 + r.uniform(0, 2), r.uniform(8, 42) if -14 < x < 25 else r.uniform(4, 30)), (r.uniform(2, 4.5), r.uniform(3, 7), r.uniform(2, 4.5)), 'trock', n=7, k=4, power=2.6, crease=25) if not -12 < x < 22 else None


# ------------------------------------------------------------------ for the workings of the place (put there by the game, not the layout)
@prop(F, 64, ground=None)
def StarWard(s):
    """A curtain of starlight across a doorway, 2.0 wide and 3.0 high (it's stretched to fit): folds of night sky with stars sewn on, a gilt moon for a lock in the middle. Seen from both sides. Slots Fabric, Glow."""
    mats(s, 9); s.sheet(lambda u, v: vec((u - .5) * 2.0, 3.0 * (1 - v) + (.10 * math.sin(math.pi * u) if v < .01 else 0), .07 * math.sin(u * 25.1) * (.55 + .45 * v)), 20, 7, .05, 'cloth')
    r = np.random.default_rng(9)
    for q in (-1, 1):
        with s.at((0, 0, 0), (0, 0 if q > 0 else 180, 0)):
            s.slab(crescent(.34), .06, 'gold', c=(.02, 1.36, .15)); s.slab(star5(.13, 5, .45), .05, 'lampg', c=(.16, 1.40, .17)); s.tube([(.34 * math.cos(a), 1.36 + .34 * math.sin(a), .13) for a in np.linspace(0, TAU, 17)], .022, 'gold', n=4)
            [s.slab(star5(.035 + .05 * r.random(), 5, .45), .02, 'glow', c=(r.uniform(-.86, .86), y, .12), rot=(0, 0, r.uniform(0, 72))) for y in np.linspace(.18, 2.82, 15) if abs(y - 1.36) > .42]
    s.tube([(-1.06, 3.04, 0), (1.06, 3.04, 0)], .035, 'gold', n=6); [s.blob((q * 1.08, 3.04, 0), .065, 'gold', n=7, k=4) for q in (-1, 1)]; [s.tube([(-.95 + .19 * k + .035 * math.cos(a), 3.04 + .055 * math.sin(a), .055 * math.cos(a) * .3) for a in np.linspace(0, TAU, 7)], .012, 'gold', n=3) for k in range(11)]


@prop(F, 64, ground=None)
def LiftBubble(s):
    """What you ride up the great tree in: a gilt hoop of a floor 1.9 across with a rail, lamps on three stalks and a crown of leaves over your head, open all round. Its floor's top is y 0. Slots Glow, Paint."""
    mats(s, 9); R = lambda r, y, n=14: s.ring((0, y, 0), r, r, n)
    s.rings([R(.05, -.42), R(.40, -.30), R(.86, -.12), R(.98, -.06), R(.95, 0), R(0.02, 0)], 'wood', crease=50); s.tube([(.97 * math.cos(a), -.04, .97 * math.sin(a)) for a in np.linspace(0, TAU, 17)], .05, 'gold', n=5); s.slab([(.62 * (1 if k % 2 == 0 else .42) * math.sin(k * TAU / 16), .62 * (1 if k % 2 == 0 else .42) * math.cos(k * TAU / 16)) for k in range(16)], .012, 'gold', c=(0, .008, 0), rot=(-90, 0, 0)); s.gem((0, -.46, 0), .13, .34, 'glow', n=7)
    for k in range(3):
        a = k * TAU / 3 + .5; p = lambda r, y, d=0: vec(r * math.cos(a + d), y, r * math.sin(a + d)); s.tube(bend([p(.92, -.02), p(1.16, .7), p(1.10, 1.7), p(.62, 2.45), p(.10, 2.72)], 9), [.055, .05, .045, .04, .04, .036, .034, .03, .03, .026], 'gold', n=5); s.tube([p(1.13, 1.30), p(1.32, 1.42), p(1.36, 1.30)], .018, 'gold', n=4); s.blob(p(1.36, 1.17), (.10, .13, .10), 'glow', n=7, k=5); s.blob(p(1.36, 1.30), (.06, .035, .06), 'gold', n=6, k=3)
        s.tube([p(1.12, .95, d) for d in np.linspace(.35, 1.75, 7)], .026, 'gold', n=4)
    [s.sheet(lambda u, v, a=a: vec(math.cos(a) * .85 * v + math.cos(a + 1.57) * .20 * math.sin(math.pi * v) * (u - .5) * 2, 2.74 + .22 * math.sin(math.pi * v * .9) - .12 * v, math.sin(a) * .85 * v + math.sin(a + 1.57) * .20 * math.sin(math.pi * v) * (u - .5) * 2), 2, 4, .03, 'paint') for a in np.linspace(0, TAU, 7)[:-1]]; s.gem((0, 2.98, 0), .12, .36, 'glow', n=7)


@prop(F, 32, ground=None)
def Die(s):
    """A die, 12 cm, its corners rubbed round, gilt pips: 1 up (+y), 6 down, 2 front (+z), 5 back, 3 right (+x), 4 left. Slot Paint."""
    mats(s, 9); s.hewn = 0; h = .06; s.box((0, 0, 0), (2 * h, 2 * h, 2 * h), 'paint', bevel=.012); P = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (-1, -1), (1, -1), (0, 0)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}
    for n, rot in ((1, (-90, 0, 0)), (6, (90, 0, 0)), (2, (0, 0, 0)), (5, (0, 180, 0)), (3, (0, 90, 0)), (4, (0, -90, 0))):
        with s.at((0, 0, 0), rot):
            [s.slab([(.0105 * math.cos(a), .0105 * math.sin(a)) for a in np.linspace(0, TAU, 7)[:-1]], .004, 'gold', c=(x * .032, y * .032, h + .001)) for x, y in P[n]]
