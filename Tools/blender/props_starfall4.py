"""World 1's hub, part 4 (family Starfall): the rim. Eighteen dorm houses stand on the sea wall, two private rooms in each (their insides are props_dorm.py),
and a headland of rock closes over every tunnel.

Modelled in a bay's own frame on the sea wall: x along it (clockwise), z = 0 the wall's outer face (r 134.4), +z out to sea, y 0 the sea walk's level."""
import math

import numpy as np

from people import dk, lt
import props_crag as K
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
    s.rings([P(.52, -5.9), P(.74, -5.8), P(.74, -5.5), P(.50, -5.4)], 'ttrim', crease=20, cap0=False, cap1=False)
    for q in (-1, 1):          # buttresses at its corners and up its sides, stepped, spreading into the sea
        for z, w in ((Z1 - .1, 1.15), ((Z0 + Z1) / 2 + 1.9, .8), ((Z0 + Z1) / 2 - 2.3, .8)):
            s.rings([[(q * (X - .2), y, z - w), (q * (X + o), y, z - w), (q * (X + o), y, z + w + (o * .9 if w > 1 else 0)), (q * (X - .2), y, z + w + (o * .9 if w > 1 else 0))] for y, o in ((-18, 2.9), (-9, 2.3), (-8.2, 1.7), (-4.4, 1.35), (-3.7, .95), (-1.4, .75), (-.7, .2))], 'tstone', crease=20, cap0=False)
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
def headland(s, seed, L=(4.6, 9.0), R=(5.6, 9.6), deck=8.4):
    """What the three have in common, in the tunnel's own frame: crags either side of the mouth, a green shelf over it, the back of it going down to the sea in steps."""
    k = dict(top='tgrass', hang=1.0, lip=.4); S = -20
    K.cake(s, (-8.6, 6.2), (5.6, 5.6), [(-9, L[0], 1.0, (0, 0)), (L[0] - .4, L[1], .76, (-.4, 1.4))], seed, 11, cut=K.front(.8, x1=-3.05), **k); K.cake(s, (-10.6, 17), (6.4, 9.0), [(S, 6.4, 1.0, (0, 0)), (6.0, 11.0, .74, (.6, 1.4))], seed + 1, 12, bed=3.4, cut=lambda p: vec(min(p[0], -3.2) if p[1] < 5.2 and p[2] < 17 else p[0], p[1], p[2]), **k)
    K.cake(s, (4.6, 10.0), (10.4, 9.4), [(5.25, deck, 1.0, (0, 0))], seed + 2, 14, cut=K.front(.9), ground=5, **k); r = np.random.default_rng(seed); X = [(2.95, .9), (4.6, .25), (6.6, .9), (8.4, .3), (10.6, 1.1), (12.9, .5), (13.4, 5.6), (3.05, 6.2)]
    s.rings([[(x + (r.uniform(-.2, .2) if 0 < j < 6 else 0), y, z + o + r.uniform(-.15, .2)) for j, (x, z) in enumerate(X)] for y, o in ((-9, 0), (-.6, 0), (1.0, .35), (2.1, -.05), (2.25, .22), (3.7, .45), (4.9, 0), (5.7, .1))], 'trock', cap0=False, crease=14)
    K.cake(s, (18.0, 7.4), (5.2, 6.6), [(-9, R[0], 1.0, (0, 0)), (R[0] - .4, R[1], .74, (.2, 1.4))], seed + 3, 11, cut=K.front(1.6, x0=12.95), **k); K.cake(s, (19.6, 20), (6.6, 9.6), [(S, 7.6, 1.0, (0, 0))], seed + 4, 12, bed=3.4, cut=lambda p: vec(max(p[0], 13.1) if p[1] < 5.2 and p[2] < 17 else p[0], p[1], p[2]), **k)
    K.cake(s, (3.0, 29), (16.0, 11.0), [(S, 4.6, 1.0, (0, 0)), (4.2, 8.8, .80, (0, -1.6))], seed + 5, 15, bed=3.4, cut=lambda p: vec(p[0], p[1], max(p[2], 16.2) if p[1] < 5.2 else p[2]), **k); K.cake(s, (4.0, 38), (9.0, 6.4), [(S, -3.0, 1.0, (0, 0))], seed + 6, 12, bed=3.4, **k)
    [K.boulder(s, vec(x, y, z), (q, q * .9, q), seed + 10 + j) for j, (x, y, z, q) in enumerate(((-16, -13.6, 27, 3.0), (-11, -13.6, 37, 2.6), (15, -13.6, 41, 3.0), (25.4, -13.6, 30, 2.8), (-12.0, 0, 1.5, 1.2), (15.0, 0, 1.6, 1.3)))]


def fall(s, p, w, h, seed=0):
    """A stream that goes over the edge: a sheet of water, whiter where it breaks, and the foam it stands in."""
    g = np.random.default_rng(seed); n = 5; V = [[(p[0] + w * (u - .5) * (1 + .25 * v), p[1] - h * v + (.5 if v == 0 else 0), p[2] + (1.6 if v == 0 else -.60 - .35 * v - .25 * (j % 2) + g.uniform(-.1, .1))) for j, u in enumerate(np.linspace(0, 1, n))] for v in (0, .06, .3, .62, 1.0)]
    K.leaf(s, V, (0, 0, .35), 'stream', crease=30); [s.tube([(p[0] + w * u, p[1] + .1, p[2] - .5), (p[0] + w * u * 1.1, p[1] - h * .45, p[2] - .85), (p[0] + w * u * 1.2, p[1] - h, p[2] - 1.0)], [.10, .16, .22], 'foam', n=4) for u in (-.34, -.05, .26)]; [s.blob((p[0] + w * .62 * math.cos(a), p[1] - h + .1, p[2] - .9 + .7 * math.sin(a)), (.6, .4, .5), 'foam', n=6, k=3) for a in np.arange(6) * TAU / 6]


@prop(F, 128, n=3, ground=None, reach=14)
def Headland(s, i):
    """The rock a gate's tunnel goes into (the tunnel's mouth at z 1.6, its bend to +x), falling into the sea behind, green on every shelf: 0 the Beacon, a stack of ledges with a stair cut up it and a lamp at the top for whoever's late;
    1 the Bell Arch, a bridge of rock over the pass with a bell in it that rings by itself when somebody's homesick; 2 the Old Hat, a peak that the wind has bent over like a hat somebody sat on, a lantern on its end."""
    mats(s, 9.0); [s.paint(n, k, C(*c), **kw) for n, k, c, kw in (('pine', 'plain', (.22, .46, .30), dict(brush=.5)), ('pine2', 'plain', (.34, .58, .34), dict(brush=.5)), ('wall', 'stone', (.80, .72, .76), dict(crack=3)), ('roof', 'wood', (.44, .24, .62), {}), ('roof2', 'wood', (.72, .26, .24), {}), ('iron', 'metal', (.28, .27, .33), {}), ('stream', 'plain', (.46, .74, .94), dict(brush=.6)), ('foam', 'plain', (.92, .97, 1.0), dict(brush=.3)), ('charm', 'glow', (.62, .84, 1.0), {}), ('stoneb', 'stone', (.74, .68, .74), dict(crack=2)))]
    pines = lambda P: [K.pine(s, vec(x, y, z), h, j + 30 * i, ('pine', 'pine2')[j % 3 == 1]) for j, (x, y, z, h) in enumerate(P)]; tuft = lambda P: [clump(s, vec(*p) + (0, .3, 0), .9 + .3 * (j % 3), 'pine2', n=7, b=3) for j, p in enumerate(P)]
    with s.at((0, 0, 1.55)):
        if i == 0:
            headland(s, 201, (4.6, 9.2), (6.2, 11.0)); K.cake(s, (15.6, 21), (8.6, 8.0), [(5, 13.0, 1.0, (0, 0)), (12.6, 18.0, .76, (.8, .4)), (17.6, 22.4, .54, (1.4, .6))], 211, 12, bed=2.8, top='tgrass', hang=1.0); K.horn(s, [(-9.0, 6, 20), (-10.0, 14, 21), (-8.0, 21, 21), (-3.6, 25.4, 20)], [(0, 6.2), (.35, 4.4), (.7, 2.4), (1, .4)], 212, 9, 7, soil='tgrass', step=.18)
            c = vec(17.4, 23.0, 22.0)          # the light
            s.rings([s.ring(c + vec(.10 * (y > 3) * y * .2, y, 0), r, r, 10) for y, r in ((-.6, 2.9), (0, 2.7), (.5, 2.3), (3.2, 1.95), (6.4, 1.75), (6.6, 2.4), (7.0, 2.4))], ['stoneb', 'stoneb', 'wall', 'roof2', 'wall', 'stoneb'], cap0=False, cap1='stoneb', crease=30); s.blob(c + vec(.25, 8.2, 0), (1.05, 1.25, 1.05), 'lampg', n=8, k=5); [s.tube([c + vec(.25 + 1.5 * math.cos(a), 6.9, 1.5 * math.sin(a)), c + vec(.25 + 1.45 * math.cos(a), 9.6, 1.45 * math.sin(a))], .10, 'gold', n=4) for a in np.arange(8) * TAU / 8]
            s.rings([s.ring(c + vec(.25 + .5 * max(0, y - 10) * .5, y, 0), r, r, 10) for y, r in ((9.4, 2.3), (9.6, 2.35), (10.6, 1.35), (11.8, .7), (13.6, .05))], 'roof', cap0='dark', crease=30); s.blob(c + vec(1.15, 13.8, 0), .26, 'gold', n=6, k=3); s.box(c + vec(0, 1.3, -2.25), (1.0, 2.1, .4), 'dark'); [s.box(c + vec(1.9 * math.sin(a), y, -1.9 * math.cos(a)), (.5, .8, .3), 'glow', rot=(0, -math.degrees(a), 0)) for a, y in ((-.7, 3.4), (.6, 4.6))]
            for j in range(26):          # the stair, up and round
                a = -2.0 + j * .145; q = 8.4 - j * .19; y = 8.7 + j * .56; s.box((15.8 + q * math.cos(a), y, 21 + q * math.sin(a) * .96), (1.9, .34, .9), 'stoneb', rot=(0, -math.degrees(a), 0))
            K.perch(s, (-9.0, 9.7, 7.4), 14, 3.0, 2.8, 2, legs=4.0, seed=1); fall(s, (7.6, 8.4, .55), 1.9, 8.2, 1); pines(((-6.0, 9.4, 5.6, 4.4), (-11.4, 9.4, 9.8, 5.2), (-12.8, 11.4, 18.4, 6.0), (-6.4, 11.4, 21.4, 5.0), (1.4, 8.8, 8.2, 4.4), (4.2, 8.8, 13.4, 5.6), (10.4, 13.4, 16.6, 4.4), (21.2, 13.4, 19.0, 4.8), (19.0, 11.4, 8.6, 4.4), (-2.0, 9.2, 27, 6.0), (6.0, 9.2, 31, 5.0), (21.8, 7.9, 26, 5.4)))
        elif i == 1:
            headland(s, 221, (5.8, 10.0), (4.8, 8.2)); K.cake(s, (-10.0, 20), (7.2, 7.0), [(8, 14.6, 1.0, (0, 0))], 231, 11, bed=2.8, top='tgrass', hang=1.0); K.cake(s, (19.4, 21), (6.8, 7.4), [(5, 12.4, 1.0, (0, 0))], 232, 11, bed=2.8, top='tgrass', hang=1.0)
            arch = K.horn(s, [(-11.4, 12, 20), (-10.8, 18, 20), (-6.0, 24.6, 20), (2.6, 28.2, 20), (11.8, 26.4, 20.4), (18.4, 19.6, 21), (20.2, 10, 21)], [(0, 5.6), (.18, 4.3), (.36, 3.1), (.50, 2.5), (.64, 2.9), (.82, 4.3), (1, 5.6)], 233, 10, 13, step=.16, lean=1.0, flat=(1, 1.25), jag=.10); K.drift(s, arch, .22, .78, 3, 7, 'tgrass', .45, 13, .012)
            g = np.random.default_rng(4); [s.tube(bend([p, p + vec(g.uniform(-.3, .3), -l * .5, 0), p + vec(g.uniform(-.2, .2), -l, 0)], 4), [.16, .13, .10, .07, .02], 'pine2', n=4) for p, l in ((arch(t, k, 1.0), g.uniform(1.6, 4.4)) for t in np.linspace(.26, .74, 9) for k in (2, 8))]
            b = vec(3.0, 24.6, 20); s.box(b + vec(0, .5, 0), (.5, .5, 3.4), 'wood'); s.rings([s.ring(b + vec(0, y, 0), r, r, 12) for y, r in ((.1, .3), (-.3, .9), (-1.1, 1.3), (-2.6, 1.6), (-3.4, 2.1), (-3.7, 2.35), (-3.7, 2.0), (-2.4, 1.3))], 'gold', cap0='gold', cap1='night', crease=30); s.tube([b + vec(0, -2.4, 0), b + vec(.2, -4.3, 0)], .12, 'dark', n=5); s.blob(b + vec(.2, -4.5, 0), .42, 'dark', n=7, k=4); s.tube([b + vec(.2, -4.8, 0), b + vec(.5, -8.4, 0)], .05, 'rope', n=3); s.slab(crescent(.8), .26, 'gold', c=b + vec(.3, -9.2, 0))
            K.perch(s, (17.8, 8.7, 9.0), -14, 3.0, 2.8, 1, roof='roof2', legs=3.6, seed=2); K.perch(s, (-9.4, 10.5, 8.0), 12, 2.8, 2.8, 1, legs=3.6, seed=3); K.perch(s, (-11.8, 15.1, 21.0), 24, 2.8, 2.8, 2, roof='roof2', legs=0, seed=4);
            fall(s, (8.2, 8.4, .55), 1.7, 8.2, 2); pines(((-6.6, 10.2, 5.8, 4.4), (-13.2, 11.2, 14.0, 5.0), (-7.0, 15.0, 17.4, 5.0), (.6, 8.8, 7.0, 4.0), (3.4, 8.8, 11.6, 5.6), (9.6, 8.8, 8.4, 4.8), (6.8, 8.8, 15.6, 6.4), (20.8, 12.8, 18.4, 5.2), (17.6, 12.8, 24.0, 4.4), (21.4, 8.6, 9.4, 4.6), (-4.0, 9.2, 28, 5.6), (4.0, 9.2, 32, 6.2), (11.0, 9.2, 28, 5.0)))
        else:
            headland(s, 241, (5.0, 8.0), (7.0, 10.4), 7.8); K.cake(s, (4.4, 23), (15.0, 9.6), [(5, 11.6, 1.0, (0, 0))], 251, 15, bed=2.8, top='tgrass', hang=1.3)          # its brim
            hat = K.horn(s, [(4.8, 9, 23.4), (4.4, 15.5, 23.4), (5.8, 22.0, 23.2), (10.6, 28.0, 22.6), (17.6, 30.2, 21.8), (22.8, 27.2, 21.0)], [(0, 9.4), (.16, 7.6), (.36, 5.6), (.56, 4.0), (.74, 2.6), (.90, 1.3), (1, .35)], 252, 11, 12, soil=None, step=.15, lean=.9, jag=.12); K.drift(s, hat, .44, .92, 4, 7, 'tgrass', .4, 9, .014)
            [K.shard(s, vec(4.6 + 7.4 * math.cos(a), 13.6 + .5 * math.sin(a * 5), 23.4 + 7.2 * math.sin(a)), 2.2 + .7 * math.sin(j * 2.3), .52, ('charm', 'lampg')[j % 3 == 1], (24 * math.sin(a), 0, -24 * math.cos(a))) for j, a in enumerate(np.arange(15) * TAU / 15 + .1)]          # the band round it: crystal, grown
            e = vec(22.8, 27.0, 21.0); s.tube([e, e - vec(0, 1.7, 0)], .08, 'iron', n=3); s.rings([s.ring(e - vec(0, y, 0), r, r, 8) for y, r in ((1.6, .2), (2.1, 1.1), (2.3, 1.1))], 'roof', cap1='dark', crease=20); s.blob(e - vec(0, 3.3, 0), (.95, 1.1, .95), 'lampg', n=8, k=5); s.rings([s.ring(e - vec(0, y, 0), r, r, 8) for y, r in ((4.2, .9), (4.5, 1.0), (4.8, .4))], 'gold', cap0='gold', crease=20)
            K.perch(s, (-9.0, 8.5, 7.6), 12, 3.0, 2.8, 2, legs=3.6, seed=5); K.perch(s, (18.0, 10.9, 9.0), -16, 3.0, 2.8, 1, roof='roof2', legs=4.0, seed=6); K.perch(s, (-5.4, 12.2, 19.6), 10, 2.8, 2.7, 1, roof='roof2', legs=0, seed=7); fall(s, (7.8, 7.8, .55), 2.0, 7.6, 3); K.bridge(s, (-6.6, 8.6, 9.6), (-4.8, 12.0, 16.4), .5, .7, 6)
            pines(((-6.2, 8.2, 5.4, 4.2), (-11.8, 8.2, 9.8, 5.0), (-12.6, 11.4, 18.8, 6.0), (.2, 8.2, 7.0, 4.2), (4.2, 8.2, 9.8, 5.0), (12.6, 12.0, 16.4, 4.6), (15.8, 12.0, 20.0, 5.8), (-8.4, 12.0, 24.0, 5.0), (.8, 12.0, 15.4, 4.0), (20.6, 10.8, 10.2, 4.6), (22.0, 7.9, 20.0, 5.0), (.0, 9.2, 33, 5.6)))
        tuft(((-3.8, (9.4, 10.2, 8.2)[i], 4.4), (-10.4, (9.4, 10.2, 8.2)[i], 5.0), (2.0, (8.7, 8.7, 8.1)[i], 3.0), (7.4, (8.7, 8.7, 8.1)[i], 4.0), (11.6, (8.7, 8.7, 8.1)[i], 6.4), (16.4, (11.2, 8.4, 10.6)[i], 6.4), (20.0, (11.2, 8.4, 10.6)[i], 7.2)))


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
    mats(s, 9); s.hewn = 0; h = .06; s.rubbed((0, 0, 0), (2 * h, 2 * h, 2 * h), .017, 'paint'); P = {1: [(0, 0)], 2: [(-1, 1), (1, -1)], 3: [(-1, 1), (0, 0), (1, -1)], 4: [(-1, 1), (1, 1), (-1, -1), (1, -1)], 5: [(-1, 1), (1, 1), (-1, -1), (1, -1), (0, 0)], 6: [(-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1)]}
    for n, rot in ((1, (-90, 0, 0)), (6, (90, 0, 0)), (2, (0, 0, 0)), (5, (0, 180, 0)), (3, (0, 90, 0)), (4, (0, -90, 0))):
        with s.at((0, 0, 0), rot):
            [s.slab([(.0095 * math.cos(a), .0095 * math.sin(a)) for a in np.linspace(0, TAU, 7)[:-1]], .004, 'gold', c=(x * .026, y * .026, h + .001)) for x, y in P[n]]
