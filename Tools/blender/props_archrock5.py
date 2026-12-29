"""World 2's hub, part 5 (family Archrock): what stands out of doors, the ways up and across, the train, and what the river's ghost and the town's magic move about by themselves."""
import math

import numpy as np

from floors import Floor, disc as ring_, rect, sector
from land import cdt, fine, hole, noise, panel, reveal
from people import dk, lt
from props import prop
from props_archrock import ARCH_IN, ARCH_OUT, ARCH_Z, BANK, BED, CROWN, F, FALLS_Z, LEDGE, ROOST, SCREEN_Z, TAU, arch_top, arch_x, mats
from props_archrock2 import star
from props_archrock4 import bottle, cushion, disc, hat, jar, lantern, leg4, two
from props_green import card, clump, flower
from props_rooms import candle
from props_starfall2 import crescent
from props_street import cog, wheel
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec
from walls import Hole, door, house, wall, win


# ------------------------------------------------------------------ ways up and across
@prop(F, 64, n=2, ground=None)
def RopeBridge(s, i):
    """A bridge of planks on ropes, sagging 1.1 m: 0 from the ledge to the steamer's top deck, 18.9 m along x, falling from y .9 to 0; 1 the same length, level. From x 0."""
    mats(s, 99); L = 18.9; y0, y1 = (.9, 0) if i == 0 else (0, 0); f = lambda t: y0 + (y1 - y0) * t - 1.1 * (1 - (2 * t - 1) ** 2); n = 46
    for k in range(n):
        t = (k + .5) / n; d = (f(t + .01) - f(t - .01)) / (.02 * L); s.box((L * t, f(t) - .03, .02 * math.sin(k * 2.7)), (L / n * .86, .06, 1.5 + .10 * math.sin(k * 5.1)), 'plank', rot=(0, 1.5 * math.sin(k * 3.3), math.degrees(math.atan(d))))
    for q in (-1, 1):
        T = np.linspace(0, 1, 13); s.tube([(L * t, f(t) - .02, q * .70) for t in T], .035, 'rope', n=4); s.tube([(L * t, f(t) + 1.02 - .10 * math.sin(t * math.pi), q * .84) for t in T], .040, 'rope', n=4); s.tube([(L * t, f(t) + .50, q * .78) for t in T], .022, 'rope', n=3)
        for k in range(19):
            t = (k + .5) / 19; s.tube([(L * t, f(t) - .02, q * .70), (L * t, f(t) + 1.02 - .10 * math.sin(t * math.pi), q * .84)], .016, 'rope', n=3)
        for x, y in ((0, y0), (L, y1)):
            s.tube([(x, y - .3, q * .86), (x, y + 1.25, q * .86)], .09, 'pole', n=6); s.blob((x, y + 1.3, q * .86), .11, 'pole', n=6, k=4)


def bridge_ramps(i=0):
    """What you walk on, for a layout: (middle, size, turn) in the bridge's own frame."""
    L = 18.9; y0, y1 = (.9, 0) if i == 0 else (0, 0); f = lambda t: y0 + (y1 - y0) * t - 1.1 * (1 - (2 * t - 1) ** 2); out = []; n = 7
    for k in range(n):
        a, b = k / n, (k + 1) / n; ya, yb = f(a), f(b); l = math.hypot(L / n, yb - ya); out.append(((L * (a + b) / 2, (ya + yb) / 2 - .08, 0), (l + .06, .2, 1.6), (0, 0, math.degrees(math.atan2(yb - ya, L / n)))))
    return out + [((L / 2, f(.5) + .9 + .3, q * .88), (L, 2.6, .08), (0, 0, 0)) for q in (-1, 1)]


@prop(F, 64, ground=None)
def Gangway(s):
    """A gangplank with rope rails, 8.7 m along x, climbing 2.2 m from the origin."""
    mats(s, 99); L, H = 8.7, 2.2; a = math.degrees(math.atan2(H, L)); l = math.hypot(L, H)
    with s.at((0, 0, 0), (0, 0, a)):
        s.box((l / 2, -.05, 0), (l, .10, 1.9), 'plank'); [s.box((l / 2, -.10, q * .92), (l + .1, .22, .12), 'wood') for q in (-1, 1)]; [s.box((.5 + .62 * k, .03, 0), (.10, .05, 1.8), 'wood') for k in range(14)]
    for q in (-1, 1):
        P = [vec(l * t * math.cos(math.radians(a)), l * t * math.sin(math.radians(a)), q * .96) for t in np.linspace(0, 1, 6)]; [s.tube([p, p + [0, 1.05, 0]], .05, 'pole', n=5) for p in P]; [s.tube(bend([a_ + [0, 1.0, 0], (a_ + b_) / 2 + [0, .82, 0], b_ + [0, 1.0, 0]], 4), .028, 'rope', n=3) for a_, b_ in zip(P, P[1:])]


@prop(F, 64, ground=None)
def BowStage(s):
    """The stage at her bow: a wide ramp from the river bed up to the foredeck, 8 m along z, climbing 2 m from the origin; slung from a boom."""
    mats(s, 99); L, H = 8.0, 2.0; a = -math.degrees(math.atan2(H, L)); l = math.hypot(L, H)
    with s.at((0, 0, 0), (a, 0, 0)):
        s.box((0, -.06, l / 2), (3.0, .12, l), 'plank'); [s.box((q * 1.5, -.02, l / 2), (.16, .30, l + .1), 'twood') for q in (-1, 1)]; [s.box((0, .03, .5 + .66 * k), (2.9, .05, .10), 'wood') for k in range(12)]
    s.tube([(0, 6.2, 9.6), (0, 4.6, 3.2)], [.14, .09], 'twood', n=6); [s.tube([(0, 4.6, 3.2), (q * 1.5, .85, 3.4)], .025, 'rope', n=3) for q in (-1, 1)]; s.tube([(0, 6.2, 9.6), (0, 2.0, 9.8)], .16, 'twood', n=6); lantern(s, (0, 3.9, 3.2), .60)


@prop(F, 64, ground=None)
def BankStair(s):
    """Steps cut in the bank, from the river bed up 5 m along z, 9 m long; the bank's on the -x side. From the origin, 2.6 wide."""
    mats(s, 99); n = 20; L, H = 9.0, 5.0
    for k in range(n):
        y = H * (k + 1) / n; z = L * k / n; s.box((.02 * math.sin(k * 3.1), y / 2 - .35, z + L / n / 2), (2.6, y + .7, L / n + .02), 'tstep' if k % 5 else 'trock2')
    s.box((0, H / 2 - .35, L + .9), (2.6, H + .7, 1.8), 'trock2')
    P = [(1.16, H * t + .0, L * t) for t in np.linspace(0, 1, 6)] + [(1.16, H, L + 1.6)]; [s.tube([p, (p[0], p[1] + 1.02, p[2])], .06, 'pole', n=5) for p in P]; [s.tube([(a[0], a[1] + .98, a[2]), (b[0], b[1] + .98, b[2])], .035, 'rope', n=4) for a, b in zip(P, P[1:])]


@prop(F, 64, n=2, ground=None)
def ArrivalStair(s, i):
    """The way down from where you arrive: 7.5 m along the ledge's front, resting once; 0 goes down towards -x, 1 towards +x. y 0 is the bank, the ledge is on -z, the top landing at the origin."""
    mats(s, 99); STAIRS['Arrival%d' % i].build(s)


def _arrival(q):
    R = lambda x0, x1, z0, z1: rect(min(q * x0, q * x1), max(q * x0, q * x1), z0, z1); f = Floor(R(-17.4, 1.6, 0, 3.3), 'tpave', 'trock2'); f.base = False; f.deck(7.5, R(-1.6, 1.6, 0, 3.3), 12.6, 'tpave', 'trock', 'trock2'); f.deck(3.75, R(-9.6, -7.4, 0, 3.3), 4.2, 'tpave', 'trock', 'trock2')
    out, in_ = ((0, 1), (1, 0)) if q > 0 else ((1, 0), (0, 1)); f.flight((q * -7.4, 1.62), (q * -1.6, 1.62), 3.1, 3.75, 7.5, top='tstep', side='trock2', rail=in_); f.flight((q * -15.4, 1.62), (q * -9.6, 1.62), 3.1, 0, 3.75, top='tstep', side='trock2', rail=in_)
    f.rail([(q * 1.55, .2), (q * 1.55, 3.2), (q * -1.6, 3.2)], 7.5); f.rail([(q * -7.4, 3.2), (q * -9.6, 3.2)], 3.75); return f


CR, CX = 4.7, -54.0                             # the chimney in the arch's west leg: its middle and how wide it is


STAIRS = {'Arrival0': _arrival(1), 'Arrival1': _arrival(-1)}
SPIN_Y = 24.2                                    # how far the stair inside it climbs, from the ledge to the arch's back
SPIN = [(112.0, 0.0), (432.0, 7.5), (468.0, 7.5), (966.0, SPIN_Y), (1020.0, SPIN_Y)]          # (bearing walked, height over the ledge): off to the left of the way in, level by the roost's door (at 450), twice round more, level at the top
SPIN_R = 2.35, 5.2                              # from where to where it's wide (the shaft's wall is at 4.7)


def spin(b):
    """How high over the ledge the stair is at a bearing."""
    return float(np.interp(b, [q[0] for q in SPIN], [q[1] for q in SPIN]))


def shaft(b, r, y):
    return CX + r * math.sin(math.radians(b)), y, ARCH_Z + r * math.cos(math.radians(b))


@prop(F, 64, ground=None)
def Chimney(s):
    """The hollow in the arch's west leg, in the hub's own place less the ledge's height: its wall, a stair winding up it with a floor at every door, a light at the bottom and its twin at the top. Doors to the ledge and the roost look east (+x); at the top it's open to the sky, the arch's back to the east, a balcony over the desert to the west. Slot Glow."""
    mats(s, 6); n = 28; Y = [0, 1.9, 3.8, 5.6, 7.5, 9.4, 11.3, 13.5, 16, 18.5, 21, 23, 24.2, 27.9]; pt_ = shaft; rim = lambda b: 27.9 + .55 * noise(math.sin(math.radians(b)) * 1.7, 0, math.cos(math.radians(b)) * 1.7, 74); near = lambda b, c: abs((b - c + 180) % 360 - 180)
    def face(pts, m, want):
        p = np.array(pts, float); q = np.cross(p[1] - p[0], p[2] - p[0]); s.mesh(p, [tuple(range(len(p))) if q @ np.array(want, float) >= 0 else tuple(range(len(p)))[::-1]], m, orient=False)
    V = []
    for a, y in enumerate(Y):
        for k in range(n):
            b = k * 360 / n + 360 / n / 2; g = 0 if y in (0, 3.8, 7.5, 11.3, 24.2) else .55 * noise(math.sin(math.radians(b)) * 2.1, y * .5, math.cos(math.radians(b)) * 2.1, 71); V.append(pt_(b, CR + g, y if y < 27 else rim(b)))
    V = np.array(V); by = {}
    for a in range(len(Y) - 1):
        for k in range(n):
            j = (k + 1) % n; m = ((k + 1) * 360 / n) % 360
            if near(m, 90) < 19 and (Y[a] < 3.7 or 7.4 < Y[a] < 11.2) or near(m, 270) < 19 and Y[a] > 24.1:
                continue
            by.setdefault(('trock', 'trock2', 'trock3')[a % 3], []).append((a * n + k, a * n + j, (a + 1) * n + j, (a + 1) * n + k))
    for m, fs in by.items():
        for f in fs[:1]:
            q = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); c = np.array([CX, V[f[0]][1], ARCH_Z]) - V[f[0]]
        s.mesh(V, [f if q @ c > 0 else f[::-1] for f in fs], m, orient=False)
    # outside, where it stands out of the ground and the arch's back: a stack of rock with a lip
    B = [k * 360 / n + 360 / n / 2 for k in range(n + 1)]; O = [(6.75, 19.6), (6.55, 21.6), (6.75, 23.2), (6.35, 24.2), (6.45, 25.9), (6.15, 27.35), (5.70, 28.15)]
    for (ra, ya), (rc, yc), m in zip(O, O[1:], ('trock', 'trock2', 'trock3', 'trock', 'trock2', 'trock3')):
        for b, c in zip(B, B[1:]):
            if near((b + c) / 2, 270) < 19 and ya > 24.1 and yc < 27.4:
                continue
            w = lambda b, r, y: pt_(b, r + .7 * (noise(math.sin(math.radians(b)) * 2.6, y * .45, math.cos(math.radians(b)) * 2.6, 72) - .4) * (y < 27), y + (rim(b) - 27.9) * (y > 27)); face([w(b, ra, ya), w(c, ra, ya), w(c, rc, yc), w(b, rc, yc)], m, pt_((b + c) / 2, 1, .2) - np.array([CX, 0, ARCH_Z]))
    for b, c in zip(B, B[1:]):
        P = [np.array(pt_(b, 5.70, 28.15 + rim(b) - 27.9)), np.array(pt_(c, 5.70, 28.15 + rim(c) - 27.9)), V[(len(Y) - 1) * n + (B.index(c)) % n], V[(len(Y) - 1) * n + B.index(b)]]; face(P, 'trock2', (0, 1, 0))
    # the floor, the steps, the floors at the doors
    face([pt_(k * 360 / n, CR + .5, 0) for k in range(n)], 'tpave', (0, 1, 0)); r0, r1 = SPIN_R
    for (b0, y0), (b1, y1) in zip(SPIN, SPIN[1:]):
        m = round((y1 - y0) / .2) or round((b1 - b0) / 12)
        for k in range(m):
            a, c = lerp(b0, b1, k / m), lerp(b0, b1, (k + 1) / m); y = lerp(y0, y1, (k + 1) / m); lap = .6 if y1 > y0 else 0; q = [pt_(a, r0, y), pt_(a, r1, y), pt_(c + lap, r1, y), pt_(c + lap, r0, y)]; lo = [(x, h - .46, z) for x, h, z in q]; mid = pt_((a + c) / 2, 1, 0) - np.array([CX, 0, ARCH_Z]); on = pt_((a + c) / 2 + 90, 1, 0) - np.array([CX, 0, ARCH_Z])
            face(q, 'tstep' if y1 > y0 else 'tpave', (0, 1, 0)); face(lo, 'trock3', (0, -1, 0)); face([q[0], q[1], lo[1], lo[0]], 'trock2', -on); face([q[0], q[3], lo[3], lo[0]], 'trock2', -mid)
    b, y = SPIN[-1]; q = [pt_(b, r0, y), pt_(b, r1, y), pt_(b, r1, y - .46), pt_(b, r0, y - .46)]; face(q, 'trock2', np.array(pt_(b + 90, 1, 0)) - np.array([CX, 0, ARCH_Z]))
    G = [a for a in np.arange(SPIN[0][0], 952, 14.0)]; Q = [np.array(pt_(b, r0 + .10, spin(b))) for b in G] + [np.array([-56.05, SPIN_Y, 4.45])]; ropes = [Q, [np.array(pt_(SPIN[-1][0] - 1.5, r, SPIN_Y)) for r in (2.5, 3.6, 4.6)]]          # a rope rail down the inside, and one across the end
    for R in ropes:
        for p in R:
            s.tube([p - [0, .1, 0], p + [0, 1.05, 0]], .045, 'pole', n=5)
        for p, c in zip(R, R[1:]):
            [s.tube([p + [0, h, 0], (p + c) / 2 + [0, h - .09, 0], c + [0, h, 0]], .028, 'rope', n=3) for h in (1.0, .55)]
    s.tube([(CX, 0, ARCH_Z), (CX, 12, ARCH_Z), (CX, 23.6, ARCH_Z)], [.34, .20, .30], 'spirit', n=8); [s.gem((CX + .5 * math.cos(a), .5 + .3 * (k % 3), ARCH_Z + .5 * math.sin(a)), .26, 1.3 + .5 * (k % 2), 'spirit', n=6, rot=(14 * math.sin(a), 0, -14 * math.cos(a))) for k, a in enumerate(np.linspace(0, TAU, 8)[:-1])]
    [s.gem((CX + .5 * math.cos(a), 23.55 - .2 * (k % 2), ARCH_Z + .5 * math.sin(a)), .24, 1.1 + .4 * (k % 2), 'spirit', n=6, rot=(-14 * math.sin(a), 0, 14 * math.cos(a))) for k, a in enumerate(np.linspace(0, TAU, 6)[:-1])]          # (set in the underside of the steps that cross over it)
    for bb, y in ((90, 0), (90, 7.5), (270, SPIN_Y)):          # the doors' own frames, out through the rock
        q = 1 if bb == 90 else -1; x0 = CX + q * (CR - .1); x1 = {0: -35.2, 7.5: -34.2, SPIN_Y: CX - 6.5}[y]; h = 3.7 if q > 0 else 2.9; w = 1.72 if q > 0 else 1.45; Z = [ARCH_Z - w, ARCH_Z + w]
        for z_, z in zip((-1, 1), Z):
            face([(x0, y - .05, z), (x1, y - .05, z), (x1, y + h, z), (x0, y + h, z)], 'trock3', (0, 0, -z_))
        face([(x0, y + h, Z[0]), (x1, y + h, Z[0]), (x1, y + h, Z[1]), (x0, y + h, Z[1])], 'trock2', (0, -1, 0)); face([(x0, y, Z[0]), (x1, y, Z[0]), (x1, y, Z[1]), (x0, y, Z[1])], 'tpave', (0, 1, 0))
        X = [x1 + q * .1] + ([x1 - q * 4.5, x1 - q * 9] if abs(x1 - x0) > 12 else []) + ([CX - CR + .25] if q < 0 else [])
        for x in X:
            [s.box((x, y + h / 2, ARCH_Z + z_ * (w - .08)), (.30, h, .30), 'wood') for z_ in (-1, 1)]; s.box((x, y + h - .12, ARCH_Z), (.34, .34, 2 * w + .5), 'wood')
        if q < 0:                               # (the rock over and beside this one)
            for x in (CX - CR + .05, CX - 6.35):
                s.box((x, y + h + .55, ARCH_Z), (.6, 1.2, 4.6), 'trock2', bevel=.12); [s.box((x, y + 1.7, ARCH_Z + z_ * 1.95), (.6, 3.6, 1.05), 'trock', bevel=.10) for z_ in (-1, 1)]
    # the balcony
    y = SPIN_Y; x0, x1 = CX - 6.4, CX - 9.0; s.box(((x0 + x1) / 2, y - .13, ARCH_Z), (x0 - x1, .22, 4.4), 'plank'); [s.box(((x0 + x1) / 2 + .3, y - .36, ARCH_Z + z), (x0 - x1 + 1.4, .26, .24), 'wood') for z in (-1.7, 0, 1.7)]; [s.tube([(x1 + .5, y - .45, ARCH_Z + z), (x0 + .4, y - 2.7, ARCH_Z + z)], .13, 'wood', n=6) for z in (-1.7, 1.7)]
    R = [np.array(p, float) for p in ((x0 + .1, y, ARCH_Z - 2.1), ((x0 + x1) / 2, y, ARCH_Z - 2.1), (x1 + .1, y, ARCH_Z - 2.1), (x1 + .1, y, ARCH_Z - .7), (x1 + .1, y, ARCH_Z + .7), (x1 + .1, y, ARCH_Z + 2.1), ((x0 + x1) / 2, y, ARCH_Z + 2.1), (x0 + .1, y, ARCH_Z + 2.1))]
    for p in R:
        s.tube([p - [0, .1, 0], p + [0, 1.08, 0]], .06, 'pole', n=5)
    for p, c in zip(R, R[1:]):
        [s.tube([p + [0, h, 0], (p + c) / 2 + [0, h - .08, 0], c + [0, h, 0]], .032, 'rope', n=4) for h in (1.0, .55)]


@prop(F, 16, ground=None)
def ChimneyWalk(s):
    """What you walk on inside it: smooth, over the steps' edges, with something along the inside and across the end."""
    mats(s, 99); r0, r1 = SPIN_R[0], CR + .1; step = {0: 320 / 38, 2: 498 / 84}
    def face(pts, want):
        p = np.array(pts, float); q = np.cross(p[1] - p[0], p[2] - p[0]); s.mesh(p, [(0, 1, 2, 3) if q @ np.array(want, float) >= 0 else (3, 2, 1, 0)], 'tstep', orient=False)
    y = lambda b: spin(b + (step[0] if b < 440 else step[2]) * .98)
    E = sorted({SPIN[0][0] - step[0] * .98, 432 - step[0] * .98, 468 - step[2] * .98, 966 - step[2] * .98, 1020.0} | {float(b) for b in np.arange(112, 1016, 8)})
    for a, c in zip(E, E[1:]):
        face([shaft(a, r0, y(a) + .012), shaft(a, r1, y(a) + .012), shaft(c, r1, y(c) + .012), shaft(c, r0, y(c) + .012)], (0, 1, 0))
    F_ = [shaft(b, r0 + .06, spin(b)) for b in np.arange(112, 953, 12)] + [(-56.05, SPIN_Y, 4.45)]
    for P in (F_, [shaft(1018.5, r, SPIN_Y) for r in (2.4, 4.8)]):
        for a, c in zip(np.array(P), np.array(P)[1:]):
            d = c - a; k = np.array([d[2], 0, -d[0]]); k = k / np.linalg.norm(k) * .06
            for e in (k, -k):
                face([a + e - [0, .3, 0], c + e - [0, .3, 0], c + e + [0, 1.2, 0], a + e + [0, 1.2, 0]], e)
            face([a + k + [0, 1.2, 0], c + k + [0, 1.2, 0], c - k + [0, 1.2, 0], a - k + [0, 1.2, 0]], (0, 1, 0))


@prop(F, 64, ground=None)
def HangWalk(s):
    """The way round the arch's foot on the roost: a gallery of planks hung off the rock, 33 m along x, 3.6 wide (the rock's on +z), reaching back on to the roofs at both ends. Level with the origin."""
    mats(s, 6); L = 33.0; panel(s, rect(-L / 2, L / 2, 0, 3.6), [], lambda u, v: (u, 0, v), 'tdeck', (3.2, 0), flip=True); [panel(s, rect(x, x + 2.2, 3.6, 4.75), [], lambda u, v: (u, 0, v), 'tdeck', (0, 0), flip=True) or panel(s, rect(x, x + 2.2, 3.6, 4.75), [], lambda u, v: (u, -.24, v), 'tceil', (0, 0)) for x in (-L / 2, L / 2 - 2.2)]; [s.box((q * L / 2, -.12, 1.8), (.10, .28, 3.6), 'wood') or s.tube([(q * (L / 2 - .05), 1.0, .1), (q * (L / 2 - .05), .92, 1.8), (q * (L / 2 - .05), 1.0, 3.5)], .032, 'rope', n=4) or s.tube([(q * (L / 2 - .05), 0, 3.5), (q * (L / 2 - .05), 1.05, 3.5)], .07, 'wood', n=5) for q in (-1, 1)]; panel(s, rect(-L / 2, L / 2, 0, 3.6), [], lambda u, v: (u, -.24, v), 'tceil', (3.2, 0)); s.box((0, -.12, .04), (L, .28, .10), 'wood')
    for k in range(9):
        x = -L / 2 + .3 + (L - .6) * k / 8; s.box((x, -.40, 1.8), (.22, .30, 3.6), 'wood'); s.tube([(x, -.5, .5), (x, -3.2, 3.2)], .11, 'wood', n=5); s.tube([(x, 0, .10), (x, 1.05, .10)], .07, 'wood', n=5)
        if k:
            [s.tube([(xp, h, .10), ((x + xp) / 2, h - .10, .10), (x, h, .10)], .032, 'rope', n=4) for h in (1.0, .55)]
        if k % 2:
            s.tube([(x, 1.0, .1), (x, 2.7, .1), (x + .35, 2.85, .1)], .05, 'wood', n=5); lantern(s, (x + .35, 2.3, .1), .46)
        xp = x


def _crown():
    """The lookout on the arch's crown: boards laid level over its back in three steps."""
    f = Floor(rect(-19, 19, -7.2, 7.2), 'tdeck', 'twood'); f.base = False; R = [(0, 19)]
    f.deck(0, rect(-11, 11, -7.0, 7.0), .3, 'tdeck', 'tceil', 'twood'); f.deck(-1.0, rect(-17.6, -11, -5.4, 5.4), .3, 'tdeck', 'tceil', 'twood'); f.deck(-1.0, rect(11, 17.6, -5.4, 5.4), .3, 'tdeck', 'tceil', 'twood'); f.deck(1.1, [(3.0, -6.8), (10.4, -6.8), (10.4, -1.2), (3.0, -1.2)], .25, 'tfloor2', 'tceil', 'twood')
    f.flight((-13.0, 3.4), (-11, 3.4), 2.6, -1.0, 0, rail=(1, 1)); f.flight((13.0, -3.4), (11, -3.4), 2.6, -1.0, 0, rail=(1, 1)); f.flight((1.0, -4.0), (3.0, -4.0), 2.0, 0, 1.1, rail=(1, 1))
    f.rail([(-11, -5.4), (-11, -6.9), (10.95, -6.9), (10.95, -5.4)], 0); f.rail([(-11, 5.4), (-11, 6.9), (10.95, 6.9), (10.95, 5.4)], 0); f.rail([(-17.5, 1.6), (-17.5, 5.3), (-11, 5.3)], -1.0); f.rail([(-17.5, -1.6), (-17.5, -5.3), (-11, -5.3)], -1.0); f.rail([(11, 5.3), (17.5, 5.3), (17.5, -5.3), (11, -5.3)], -1.0)
    f.rail([(3.05, -5.05), (3.05, -6.75), (10.35, -6.75), (10.35, -1.25), (3.05, -1.25), (3.05, -2.95)], 1.1); return f


STAIRS['Crown'] = _crown()


@prop(F, 32, ground=None)
def CrownDeck(s):
    """The lookout's boards, their middle at the origin (the hub puts it at the crown), and what props them."""
    mats(s, 99); STAIRS['Crown'].build(s)
    for x in (-17, -14, -10.5, -6, -2, 2, 6, 10.5, 14, 17):
        y = -.3 if abs(x) < 11 else -1.3; g = arch_top(x) - CROWN - .4
        for z in ((-6.4, 6.4) if abs(x) < 11 else (-5, 5)):
            s.box((x, (y + g) / 2, z), (.26, max(.1, y - g), .26), 'wood')


@prop(F, 64, ground=None)
def ArchStep(s):
    """Steps from the top of the chimney (x -56.4: they cross over the shaft) up the arch's back to the lookout (x -17.6), in the hub's own place."""
    mats(s, 6); P = arch_path(); n = 0
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        m = max(1, round((y1 - y0) / .24))
        for k in range(m):
            xa, xb = x0 + (x1 - x0) * k / m, x0 + (x1 - x0) * (k + 1) / m; y = y0 + (y1 - y0) * (k + 1) / m; s.box(((xa + xb) / 2, y - .45, ARCH_Z), (abs(xb - xa) + .04, .9, 2.8), 'tstep' if (n + k) % 4 else 'trock2')
        n += m
    for q in (-1, 1):
        Q = [np.array([x, y, ARCH_Z + q * 1.5]) for (x0, y0), (x1, y1) in zip(P, P[1:]) for x, y in [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in (0, .5)]] + [np.array([P[-1][0], P[-1][1], ARCH_Z + q * 1.5])]
        for a in Q:
            s.tube([a - [0, .6, 0], a + [0, 1.05, 0]], .06, 'pole', n=5)
        [s.tube([a + [0, 1.0, 0], (a + b) / 2 + [0, .88, 0], b + [0, 1.0, 0]], .032, 'rope', n=3) for a, b in zip(Q, Q[1:])]


def arch_path():
    """The line of those steps: (x, y) points, a little proud of the rock."""
    X = [-56.4, -53.0, -48.5, -43.5, -38.0, -32.0, -25.0, -17.6]; return [(x, LEDGE + SPIN_Y if k == 0 else arch_top(x) + .25 if k < len(X) - 1 else CROWN - 1.0) for k, x in enumerate(X)]


@prop(F, 64, ground=None)
def LiftCage(s):
    """A cage on a rope that goes up the arch: timber, a lantern, a gate that's always open at -z. 1.9 square, its floor at y 0. Glow, Paint."""
    mats(s, 99); s.box((0, -.08, 0), (1.9, .16, 1.9), 'plank'); s.box((0, 2.62, 0), (2.0, .14, 2.0), 'wood'); [s.box((a * .9, 1.3, b * .9), (.12, 2.6, .12), 'wood') for a in (-1, 1) for b in (-1, 1)]; [s.box((q * .9, h, 0), (.07, .10, 1.7), 'pad' if h > 1 else 'wood') for q in (-1, 1) for h in (.55, 1.05)]; [s.box((0, h, .9), (1.7, .10, .07), 'pad' if h > 1 else 'wood') for h in (.55, 1.05)]; [s.box((q * .9, 1.3, 0), (.05, 2.9, .06), 'wood', rot=(33 * e, 0, 0)) for q in (-1, 1) for e in (1,)]
    [s.tube([(a * .9, 2.68, b * .9), (0, 3.9, 0)], .03, 'iron', n=4) for a in (-1, 1) for b in (-1, 1)]; s.ringtube((0, 3.95, 0), .14, .04, 'iron', n=8, k=4); lantern(s, (0, 2.02, 0), .46); s.tube([(0, 2.48, 0), (0, 2.6, 0)], .012, 'iron', n=3)


@prop(F, 64, ground=None)
def LiftHead(s):
    """What hauls it: two timbers out from the edge, a wheel between them. The rope hangs at the origin, the edge is at z 1.6 (the lookout's side is +z), the deck at y 0. Glow."""
    mats(s, 99); [s.box((q * .7, 4.4, 1.2), (.24, .30, 5.6), 'wood') for q in (-1, 1)]; [s.box((q * .7, 2.1, 2.2), (.24, 4.4, .24), 'wood') for q in (-1, 1)]; [s.box((q * .7, 3.3, 3.3), (.18, .20, 3.4), 'wood', rot=(-44, 0, 0)) for q in (-1, 1)]; wheel(s, (0, 4.75, 0), .72, axis='x', spokes=8, w=.16); s.tube([(-.8, 4.75, 0), (.8, 4.75, 0)], .06, 'iron', n=6); s.box((0, -.1, .9), (2.4, .2, 1.5), 'plank'); s.tube([(0, 5.4, .1), (0, 5.45, 3.6), (0, 1.0, 4.0)], .03, 'rope', n=3); s.tube([(-.6, .8, 4.0), (.6, .8, 4.0)], .30, 'wood', n=10); [s.box((q * .7, .4, 4.0), (.12, .9, .5), 'wood') for q in (-1, 1)]; [s.box((q * 1.15, .6, .9), (.10, 1.2, 1.4), 'wood') for q in (-1, 1)]


@prop(F, 64, ground=None)
def LiftFoot(s):
    """Where it lands: a round of planks, posts, a painted arrow. Glow, Paint."""
    mats(s, 99); s.box((0, .04, 0), (3.0, .10, 3.0), 'plank'); [s.tube([(a * 1.45, 0, b * 1.45), (a * 1.45, 1.3 if b < 0 else 2.6, b * 1.45)], .09, 'pole', n=6) for a in (-1, 1) for b in (-1, 1)]; s.box((0, 2.5, 1.45), (3.1, .16, .16), 'wood'); s.slab([(-.5, 0), (.5, 0), (.5, .7), (.8, .7), (0, 1.4), (-.8, .7), (-.5, .7)], .08, 'pad', c=(0, 2.7, 1.45)); [s.tube([(q * 1.45, 1.0, -1.45), (q * 1.45, 1.0, 1.45)], .035, 'rope', n=4) for q in (-1, 1)]; [lantern(s, (q * 1.45, 1.3, -1.45), .40) for q in (-1, 1)]


# ------------------------------------------------------------------ the falls' picture house
@prop(F, 64, ground=None)
def FallsScreen(s):
    """The screen where the falls came down: a frame of driftwood and rope round 16 x 9 m (its middle at the origin, facing -z), nothing in front of it. Glow."""
    mats(s, 99); s.box((0, 0, .30), (16.6, 9.6, .30), 'night'); r = np.random.default_rng(3)
    for q in (-1, 1):
        s.tube(bend([(q * 8.5, -5.6, .35), (q * 8.7, -2, .1), (q * 8.4, 2, .3), (q * 8.7, 5.4, .2)], 6), [.42, .36, .34, .30, .30, .26, .20], 'pole', n=7); s.tube(bend([(-9.4, q * 4.95, .2), (-3, q * 5.1, .05), (3, q * 4.95, .3), (9.4, q * 5.1, .15)], 6), [.24, .30, .28, .30, .28, .30, .22], 'pole', n=7)
        [s.ringtube((q * 8.55, y * 5.0, .15), .42, .07, 'rope', n=9, k=4, rot=(0, 0, 0)) for y in (-1, 1)]; [lantern(s, (q * 8.95, y, -.05), .62) for y in (-3.2, 0, 3.2)]
    [s.gem((x, 5.55 + .1 * abs(x) ** .5, .2), .16, .70, 'spirit', n=5, rot=(0, 0, -3 * x)) for x in np.linspace(-7, 7, 9)]


@prop(F, 64, n=2)
def FallSeat(s, i):
    """A seat for two in the picture house: a log bench with a back, blankets and cushions, 2.3 m, looking +z. @Cloth, Paint, Fabric."""
    mats(s, 99); s.tube([(-1.12, .24, 0), (1.12, .24, 0)], .24, 'pole', n=8); s.box((0, .42, .02), (2.2, .10, .56), 'plank'); s.box((0, .78, -.34), (2.2, .52, .09), 'plank', rot=(-12, 0, 0)); [s.box((q * 1.05, .56, -.10), (.10, .62, .52), 'wood') for q in (-1, 1)]; cushion(s, (-.52, .52, .04), .92, .16, .56, ('pad', 'cloth')[i]); cushion(s, (.52, .52, .04), .92, .16, .56, ('cloth', 'pad')[i]); s.sheet(lambda u, v: vec((.62 if i else -.62) + (u - .5) * .62, 1.07 - .50 * min(1, v * 1.8) if v < .56 else .60 - (v - .56) * .2, -.44 + .20 * min(1, v * 1.8) if v < .56 else -.24 + (v - .56) * 1.2), 4, 7, .025, 'tcloth')


@prop(F, 64, ground=None)
def FallsGate(s):
    """The picture house's front, at the head of the river bed: a wall of stone 5 m high with a way through under a sign with bulbs all round, 14 m wide, 3.2 deep (its face at z 0, looking -z). Glow, Paint."""
    mats(s, 6); w, h = 7.0, 5.0; O = [(-w, -.4), (w, -.4), (w, h), (-w, h)]; H = hole(0, -.4, 4.2, 4.4, 2.1); panel(s, O, [H], lambda u, v: (u, v, 0), 'tstone', (3.4, 3), flip=True); reveal(s, H, lambda u, v, d: (u, v, d), 3.4, 'tstone', flip=True)
    s.ringtube((0, 1.9, -.06), 2.28, .16, 'ttrim', n=14, k=4, arc=180); s.box((0, 6.0, .10), (9.6, 1.9, .30), 'pad', bevel=.04); s.box((0, 6.0, -.08), (9.0, 1.4, .06), 'page'); [s.blob((x, y, -.14), .09, 'glow', n=6, k=4) for y in (5.12, 6.88) for x in np.linspace(-4.6, 4.6, 19)]; [s.blob((q * 4.72, y, -.14), .09, 'glow', n=6, k=4) for q in (-1, 1) for y in (5.5, 6.0, 6.5)]
    s.slab(star(1.0), .16, 'gold', c=(0, 7.7, .05)); s.blob((0, 7.7, -.10), (.30, .30, .12), 'spirit', n=8, k=4)
    for q in (-1, 1):
        s.box((q * 5.0, 2.2, -.10), (1.7, 2.5, .10), 'gold'); s.box((q * 5.0, 2.2, -.17), (1.45, 2.25, .06), 'duskb' if q < 0 else 'seab'); s.slab(crescent(.45) if q < 0 else [(-.5, -.3), (.5, -.3), (.62, 0), (.1, 0), (.1, .7), (-.4, .05), (-.6, .02)], .03, 'gold' if q < 0 else 'page', c=(q * 5.0, 2.3, -.22)); s.box((q * 4.6, 5.0, .1), (.22, .4, .22), 'wood')


@prop(F, 64, ground=None)
def GhostFall(s):
    """The falls' ghost: a sheet of light coming down 12 m, 5 wide, its foot in mist. Fabric (deep), Glow, Crystal (the bright threads)."""
    mats(s, 99); s.paint('deep', 'plain', C(1, 1, 1), slot='Fabric', brush=.2); r = np.random.default_rng(4); fall = lambda u, v, z, w=.0: vec((u - .5) * 5.0 * (1 + .06 * math.sin(v * 5)), 12 * (1 - v), z - .8 * v ** 2 + .16 * math.sin(u * 15 + w) + .07 * math.sin(v * 17 + u * 9))
    V = [fall(i / 10, j / 8, .06) for j in range(9) for i in range(11)]; two(s, V, [(j * 11 + i, j * 11 + i + 1, (j + 1) * 11 + i + 1, (j + 1) * 11 + i) for j in range(8) for i in range(10)], 'deep', .04)
    for k in range(9):
        x = .06 + .11 * k; w = (.055 + .03 * r.random()) * (1.0 if k % 3 else 1.5); top = 0 if k % 2 else .08 * r.random(); m = 'spirit' if k % 3 != 1 else 'crystal'; A = [fall(x - w / 2 * (1 + .5 * v), v, -.12) for v in np.linspace(top, 1, 8)]; B = [fall(x + w / 2 * (1 + .5 * v), v, -.12) for v in np.linspace(top, 1, 8)]
        two(s, A + B, [(a, 8 + a, 9 + a, a + 1) for a in range(7)], m, .02)
    [s.blob((r.uniform(-2.6, 2.6), .15 + .35 * r.random(), -1.0 + r.uniform(-.7, .5)), (.55, .30, .42), 'crystal' if k % 2 else 'spirit', n=7, k=4) for k in range(12)]; [s.blob((-2.2 + .55 * k, 11.95, .05 + .1 * (k % 2)), (.40, .20, .28), 'spirit', n=6, k=3) for k in range(9)]


# ------------------------------------------------------------------ the train
@prop(F, 128, ground=None)
def Engine(s):
    """Number Seven: an engine that ran on this line before it was the Iron Line. Along z, nose to +z, 8.4 m; the rail's top at y 0. She's nobody's and she's still warm. Paint, Glow, Glass."""
    mats(s, 99)
    s.box((0, .92, -.4), (1.7, .26, 7.2), 'coal'); [s.tube([(0, 1.85, z0), (0, 1.85, z1)], r, m, n=14) for z0, z1, r, m in ((-1.4, 2.9, .78, 'pad'), (2.9, 3.3, .80, 'brassy'), (3.3, 3.42, .70, 'coal'))]; [s.belt((0, 1.85, z), .80, .80, .12, .02, 'brassy', n=14, tilt=(90, 0, 0)) for z in (-1.2, .1, 1.4, 2.6)]
    s.blob((0, 1.85, 3.42), (.52, .52, .16), 'coal', n=10, k=4); s.slab(star(.34), .06, 'gold', c=(0, 1.85, 3.60))
    s.tube([(0, 2.55, 2.4), (0, 3.0, 2.4), (0, 3.5, 2.4), (0, 3.95, 2.4), (0, 4.1, 2.4)], [.22, .24, .34, .62, .52], 'coal', n=12); s.belt((0, 3.95, 2.4), .62, .62, .12, .03, 'brassy', n=12); [s.blob((0, 2.68, z), (.34, .36, .34), 'brassy', n=9, k=5) for z in (.9, -.5)]; s.tube([(0, 2.6, .2), (0, 2.95, .2)], .05, 'brassy', n=5); s.blob((0, 3.05, .2), (.16, .18, .16), 'brassy', n=8, k=5)
    s.box((0, 2.72, 3.0), (.44, .52, .40), 'coal', bevel=.02); s.tube([(0, 2.74, 3.20), (0, 2.74, 3.28)], [.20, .22], 'brassy', n=10); s.blob((0, 2.74, 3.27), (.17, .17, .08), 'spirit', n=9, k=4)
    # the cab
    [s.box(c, z, m, bevel=.02) for c, z, m in (((0, 1.55, -2.7), (2.4, 1.3, .12), 'pad'), ((-1.15, 1.55, -3.0), (.10, 1.3, 1.9), 'pad'), ((1.15, 1.55, -3.0), (.10, 1.3, 1.9), 'pad'), ((0, 3.42, -2.9), (2.8, .14, 2.6), 'coal'))]; [s.box((a * 1.15, 2.75, z), (.10, 1.3, .12), 'gold') for a in (-1, 1) for z in (-2.1, -3.9)]; s.box((0, 2.75, -2.05), (2.3, 1.2, .08), 'pad'); [s.box((a * .72, 2.85, -2.0), (.52, .62, .10), 'glass') for a in (-1, 1)]; [s.box((a * 1.15, 1.7, -3.0), (.14, .10, 2.0), 'gold') for a in (-1, 1)]; s.box((0, .95, -3.2), (2.4, .20, 2.0), 'plank'); s.box((0, 1.6, -2.0), (.9, .9, .10), 'coal'); s.box((0, 1.6, -2.06), (.62, .56, .04), 'spirit')
    # wheels, rods, the grin
    for q in (-1, 1):
        for z, r in ((-1.7, .72), (-.1, .72), (1.55, .42), (2.55, .42)):
            wheel(s, (q * .82, r, z), r, axis='x', spokes=10 if r > .5 else 7, rim='red', tyre='steel', hub='brassy', w=.14)
        s.box((q * 1.02, .52, -.9), (.07, .12, 2.0), 'steel'); s.tube([(q * 1.02, .60, .1), (q * 1.02, .82, 2.0)], .05, 'steel', n=5); s.tube([(q * .98, .86, 1.7), (q * .98, .86, 2.9)], .24, 'brassy', n=10); s.box((q * .95, 1.24, .6), (.40, .06, 4.4), 'plank'); s.tube([(q * .9, 2.25, -1.3), (q * .9, 2.25, 2.7)], .03, 'brassy', n=4)
    s.box((0, .84, 3.55), (2.2, .24, .24), 'red'); O = lambda y, k: [(x * k, y, 3.65 + .85 * (1 - abs(x) / 1.05) * (1 - (y - .1) / .7) * 1.0) for x in np.linspace(-1.05, 1.05, 9)]
    for a, b in zip(O(.75, .92), O(.12, 1.0)):
        s.tube([a, b], .045, 'red', n=4)
    s.tube(O(.12, 1.0), .05, 'gold', n=4); s.tube(O(.75, .92), .05, 'gold', n=4)


def _car(s, L, holes, inside='tpaper', roofm='tcopper'):
    """A railway car's body along z, L long, its floor at y 1.15, 3 m wide, 2.55 high inside; an open platform at each end."""
    w, h, y = 1.5, 2.6, 1.15; O = [(-w, -L / 2), (-w, L / 2), (w, L / 2), (w, -L / 2)]
    for i, (a, b) in enumerate(zip(O, O[1:] + O[:1])):
        wall(s, a, b, h, y, .10, holes[i], out='twall', inn=inside, trim='twood', frame='twood', panes='glass')
    n = 9; A = np.linspace(0, math.pi, n); prof_ = lambda k, d: [(math.cos(a) * (w + d) * k, y + h - .02 + math.sin(a) * (.62 + d)) for a in A]
    for o, m, fl in ((prof_(1.08, .12), roofm, 0), (prof_(1.0, 0), 'tceil', 1)):
        V = [(x, yy, z) for z in (-L / 2 - 1.1, L / 2 + 1.1) for x, yy in o]; fs = [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)]; V = np.array(V); q = np.cross(V[fs[3][1]] - V[fs[3][0]], V[fs[3][2]] - V[fs[3][0]]); fs = [f if (q[1] > 0) != bool(fl) else f[::-1] for f in fs]; s.mesh(V, fs, m, orient=False)
    for z, e in ((-L / 2 - 1.1, -1), (L / 2 + 1.1, 1)):
        o, i_ = prof_(1.08, .12), prof_(1.0, 0); V = np.array([(x, yy, z) for x, yy in o + i_]); s.mesh(V, [(k, k + 1, n + k + 1, n + k)[::e] for k in range(n - 1)], 'twood', orient=False)
    for z, e in ((-L / 2, 1), (L / 2, -1)):      # (the end walls up to the roof's curve)
        i_ = prof_(1.0, 0); V = np.array([(x, yy, z) for x, yy in i_] + [(0, y + h - .02, z)]); [s.mesh(V, [(k, k + 1, n)[::-d * e]], mm, orient=False) for d, mm in ((1, 'twall'), (-1, 'tceil')) for k in range(n - 1)]
    s.box((0, y - .10, 0), (3.1, .22, L + 2.0), 'twood'); panel(s, rect(-w + .05, w - .05, -L / 2 - 1.0, L / 2 + 1.0), [], lambda u, v: (u, y + .02, v), 'tfloor', (0, 3), flip=True)
    for q in (-1, 1):
        for z in (-L / 2 + 1.4, L / 2 - 1.4):
            [wheel(s, (q * .82, .42, z + d), .42, axis='x', spokes=6, rim='red', tyre='steel', hub='brassy', w=.13) for d in (-.55, .55)]; s.box((q * 1.0, .46, z), (.12, .30, 1.7), 'coal')
        for e in (-1, 1):
            zz = e * (L / 2 + 1.0); s.tube([(q * 1.4, y, zz), (q * 1.4, y + h, zz)], .05, 'brassy', n=5); [s.tube([(q * 1.4, y + k, zz), (q * .55, y + k, zz)], .03, 'brassy', n=4) for k in (.5, .95)]; s.tube([(q * .55, y, zz), (q * .55, y + .98, zz)], .04, 'brassy', n=5); [s.box((q * 1.75, .30 + .30 * k, e * (L / 2 + .55)), (.5 - .12 * k, .06, .8), 'iron') for k in range(3)]
    [s.box((0, .85, e * (L / 2 + 1.15)), (.3, .2, .5), 'iron') for e in (-1, 1)]


@prop(F, 64, n=2, ground=None)
def Carriage(s, i):
    """A railway carriage you can walk through, 10 m along z, doors in both ends and one in each side: 0 the parlour car, 1 the sleeper. The rail's top at y 0, its floor at 1.17. Slots @Wall, @Paper, Glass."""
    mats(s, 6); L = 10.0; Z = (1.2, 2.75, 7.25, 8.8); side = lambda: [door(5.0, 1.3, 2.25, .3)] + [win(z, .85, 1.05, 1.25, .25, b=.09, grid=(2, 1)) for z in Z]; _car(s, L, [side(), [door(1.5, 1.1, 2.25, .3)], side(), [door(1.5, 1.1, 2.25, .3)]])


@prop(F, 64)
def Buffers(s):
    """The end of the line: a stop of timbers and springs, a red lamp. Glow."""
    mats(s, 99); [s.box((q * .85, .6, 0), (.26, 1.4, .30), 'wood') for q in (-1, 1)]; s.box((0, 1.0, .12), (2.6, .34, .26), 'red'); [s.tube([(q * .85, 1.0, .25), (q * .85, 1.0, .62), (q * .85, 1.0, .66)], [.10, .10, .26], 'steel', n=9) for q in (-1, 1)]; [s.box((q * .85, .5, -.7), (.20, .22, 1.7), 'wood', rot=(38, 0, 0)) for q in (-1, 1)]; lantern(s, (0, 1.18, .1), .46)


@prop(F, 64, ground=None)
def RailRun(s):
    """4 m of the line along z: two rails on ties, their tops at y 0."""
    mats(s, 99); [s.box((0, -.17, -1.75 + .70 * k), (2.5, .14, .28), 'wood', rot=(0, 3 * (-1) ** k, 0)) for k in range(6)]; [s.box((q * .82, -.05, 0), (.10, .10, 4.02), 'steel') or s.box((q * .82, -.09, 0), (.20, .03, 4.02), 'iron') for q in (-1, 1)]


# ------------------------------------------------------------------ the streets
@prop(F, 64, n=4)
def Stall(s, i):
    """A market stall, 3 x 2.2, striped awning: 0 gourds, corn and peppers, 1 pots and blankets, 2 pies and drinks, 3 charms that hum. The keeper's behind, at -z. Fabric, Paint, @Cloth, Glow."""
    mats(s, 99); s.box((0, .84, .10), (3.0, .08, 1.0), 'plank'); s.box((0, .45, .52), (2.9, .72, .05), 'tcloth' if i in (1, 3) else 'plank'); [s.box((q * 1.42, 1.2, z), (.10, 2.4 if z > 0 else 2.75, .10), 'wood') for q in (-1, 1) for z in (.62, -.95)]
    n = 10
    for k in range(n):
        x = -1.6 + 3.2 * (k + .5) / n; W = np.array([(x - .16, 2.86, -1.15), (x + .16, 2.86, -1.15), (x + .16, 2.42, .95), (x - .16, 2.42, .95)]); s.mesh(W, [(3, 2, 1, 0)], ('cloth', 'white')[k % 2], orient=False); s.mesh(W - [0, .02, 0], [(0, 1, 2, 3)], ('cloth', 'white')[k % 2], orient=False); s.slab([(-.16, 0), (.16, 0), (.16, -.20), (0, -.32), (-.16, -.20)], .02, ('cloth', 'white')[k % 2], c=(x, 2.42, .96))
    y = .885; r = np.random.default_rng(i)
    if i == 0:
        for k in range(4):
            x = -1.1 + .73 * k; s.box((x, y + .10, .16), (.62, .20, .62), 'wood')
            for j in range(9):
                p = (x - .18 + .18 * (j % 3), y + .22 + .02 * (j // 3), -.02 + .18 * (j // 3))
                if k == 0: s.blob(p, (.12, .10, .11), ('clay', 'gold', 'moss')[j % 3], n=7, k=4); s.tube([p, (p[0] + .02, p[1] + .16, p[2])], .015, 'moss', n=3)
                elif k == 1: s.tube([(p[0], p[1], p[2] - .1), (p[0], p[1] + .02, p[2] + .12)], [.045, .03], 'gold', n=6); s.tube([(p[0], p[1], p[2] - .1), (p[0], p[1] - .01, p[2] - .2)], [.05, .01], 'moss', n=4)
                elif k == 2: s.spike((p[0], p[1], p[2] - .08), (p[0] + .03, p[1] - .02, p[2] + .14), .04, 'red', n=5, curl=(.03, 0, 0)); 
                else: s.blob(p, (.07, .07, .07), ('red', 'b4', 'red')[j % 3], n=6, k=4)
    elif i == 1:
        for k in range(7):
            x = -1.25 + .40 * k; h = .24 + .22 * r.random(); q = .10 + .07 * r.random(); s.tube([(x, y, .24), (x, y + h * .35, .24), (x, y + h * .8, .24), (x, y + h, .24)], [q * .6, q, q * .7, q * .8], ('clay', 'pad', 'white', 'sandy')[k % 4], n=9); s.belt((x, y + h * .45, .24), q * .98, q * .98, .04, .01, 'dark', n=9)
        [s.box((-1.1 + .55 * k, y + .05 + .09 * j, -.18), (.46, .08, .34), ('tcloth', 'cloth', 'pad', 'b1')[(k + j) % 4], bevel=.015) for k in range(5) for j in range(3 - k % 2)]; [s.sheet(lambda u, v, x=x: vec(x + (u - .5) * .9, 2.5 - 1.0 * v, -.98 + .03 * math.sin(u * 8)), 3, 4, .02, 'tcloth') for x in (-.75, .55)]
    elif i == 2:
        [s.tube([(-1.2 + .42 * k, y, .26), (-1.2 + .42 * k, y + .07, .26)], [.15, .18], 'sandy', n=10) or s.blob((-1.2 + .42 * k, y + .08, .26), (.15, .05, .15), ('red', 'gold', 'b4', 'clay')[k % 4], n=9, k=3) for k in range(5)]; [bottle(s, (-1.3 + .20 * k, y, -.12), .34, .065, ('glow', 'red', 'moss', 'b3')[k % 4]) for k in range(7)]; s.tube([(.95, y, .05), (.95, y + .52, .05)], .22, 'plank', n=11); [s.belt((.95, y + h, .05), .225, .225, .05, .012, 'iron', n=11) for h in (.1, .42)]; s.tube([(.95, y + .12, .26), (.95, y + .12, .36)], .025, 'brass', n=5); [s.tube([(.55 + .16 * k, y, .38), (.55 + .16 * k, y + .15, .38)], .055, 'tin', n=7) for k in range(2)]
    else:
        [s.gem((-1.2 + .30 * k, y + .20, .20 + .12 * (-1) ** k), .07, .30, 'crystal', n=6, rot=(8, 0, 10 * (-1) ** k)) for k in range(6)]; [s.ringtube((.72 + .22 * k, y + .16, .28), .08, .018, 'brass', n=9, k=3) for k in range(3)]; s.blob((.95, y + .16, -.10), .16, 'spirit', n=10, k=7); s.tube([(.95, y, -.1), (.95, y + .05, -.1)], [.14, .10], 'brass', n=8)
        for k in range(9):
            x = -1.3 + .32 * k; l = .30 + .25 * r.random(); s.tube([(x, 2.42, .70), (x, 2.42 - l, .70)], .006, 'rope', n=3); (s.slab(star(.08), .02, 'gold', c=(x, 2.38 - l, .70)) if k % 3 == 0 else s.gem((x, 2.36 - l, .70), .035, .13, 'spirit', n=5) if k % 3 == 1 else [card_(s, (x + .03 * q, 2.36 - l, .70), .16, q) for q in (-1, 0, 1)])


def card_(s, p, l, q):
    """A feather on a string."""
    s.slab([(0, 0), (.03, -l * .4), (.02, -l * .8), (0, -l), (-.02, -l * .8), (-.03, -l * .4)], .006, ('white', 'red', 'gold')[q + 1], c=p, rot=(0, 0, q * 16))


@prop(F, 64)
def Fence(s):
    """3 m of fence along x, the sort that's only leaning on itself: crossed poles at the ends, rails split by hand laid in the crooks, no two of them straight, a horseshoe over one."""
    mats(s, 99); g = np.random.default_rng(5)
    for x in (-1.5, 1.5):
        for q in (-1, 1): s.tube([(x + q * .05, -.1, q * .46), (x - q * .02, .72, q * .02), (x - q * .06, 1.36, -q * .28)], [.085, .078, .055], 'pole', n=5, crease=30)
    for h, d, r in ((.36, .16, .058), (.68, -.12, .062), (.98, .05, .070)):
        P = [(-1.66, h + g.uniform(-.03, .03), d)] + [(x, h + g.uniform(-.055, .055), d + g.uniform(-.05, .05)) for x in (-.75, .05, .85)] + [(1.66, h + g.uniform(-.03, .03), d)]; s.tube(P, [r * .7, r, r * 1.12, r, r * .75], 'pole', n=5, flat=(1.15, .85), crease=30)
    for p in ((-1.5, .84, -.02), (1.5, .84, .02)): [s.tube([(p[0] + .10 * math.cos(a), p[1] + .05 * math.sin(a * 2) + .03 * k, p[2] + .13 * math.sin(a)) for a in np.linspace(0, TAU, 7)], .020, 'rope', n=3) for k in range(2)]
    s.tube([(.42 + .085 * math.cos(a), .90 + .10 * math.sin(a), .13) for a in np.linspace(-1.0, math.pi + 1.0, 8)], .020, 'rustm', n=4)


@prop(F, 64)
def CorralGate(s):
    """The way into the practice ring: tall posts, a board between them, a star. 5 m wide. Glow, Paint."""
    mats(s, 99); [s.tube([(q * 2.4, -.2, 0), (q * 2.42, 2.2, 0), (q * 2.38, 4.4, 0)], [.18, .15, .13], 'pole', n=7) for q in (-1, 1)]; s.tube([(-2.9, 4.25, 0), (2.9, 4.30, 0)], .13, 'pole', n=6); s.box((0, 3.7, 0), (3.4, .70, .10), 'pad'); [s.tube([(q * 1.4, 4.2, 0), (q * 1.4, 4.0, 0)], .02, 'iron', n=3) for q in (-1, 1)]; s.slab(star(.42), .10, 'gold', c=(0, 4.85, 0)); [lantern(s, (q * 2.4, 3.0, .24), .46) for q in (-1, 1)]


@prop(F, 64, n=2)
def Ramada(s, i):
    """Shade: a roof of poles and brush on four posts, 4.4 x 3.2: 0 plain, 1 with blankets hung on two sides. @Roof, @Cloth, Glow."""
    mats(s, 99); [s.tube([(a * 2.0, 0, b * 1.4), (a * 2.0, 2.7, b * 1.4)], [.10, .08], 'pole', n=6) for a in (-1, 1) for b in (-1, 1)]; [s.tube([(-2.4, 2.72, b * 1.4), (2.4, 2.72, b * 1.4)], .08, 'pole', n=5) for b in (-1, 1)]; [s.tube([(-2.1 + .6 * k, 2.84, -1.8), (-2.1 + .6 * k, 2.84, 1.8)], .055, 'pole', n=5) for k in range(8)]; s.box((0, 2.95, 0), (4.6, .10, 3.6), 'troof'); [lantern(s, (x, 2.2, 0), .36) for x in (-1.0, 1.0)]
    if i:
        s.sheet(lambda u, v: vec((u - .5) * 3.8, 2.66 - 1.9 * v, -1.42 + .06 * math.sin(u * 13)), 9, 5, .03, 'tcloth'); s.sheet(lambda u, v: vec(-2.02 + .05 * math.sin(u * 11), 2.66 - 1.6 * v, (u - .5) * 2.5), 7, 5, .03, 'tcloth')


@prop(F, 64, n=3)
def Planter(s, i):
    """A long tub of growing things for a roof or a rail, 2.4 m: 0 cacti and sage in a clay trough with stepped ends, 1 flowers in a hollowed log on crossed legs, 2 herbs and a gourd vine in an old canoe. Leaf, Tuft, Petal, Glow."""
    mats(s, 99); r = np.random.default_rng(i + 2); s.paint('moss2', 'plain', C(1, 1, 1), slot='Leaf', brush=.35)
    if i == 0:
        E = [(-1.20, 0, .30), (-1.24, .30, .33), (-1.16, .62, .30), (-1.02, .62, .30), (-1.00, .50, .31), (1.00, .50, .31), (1.02, .62, .30), (1.16, .62, .30), (1.24, .30, .33), (1.20, 0, .30)]; s.rings([[(x, y, q * w) for x, y, w in E] for q in (-1, -.86)], 'tadobe', crease=26); s.rings([[(x, y, q * w) for x, y, w in E] for q in (.86, 1)], 'tadobe', crease=26); [s.box((q * 1.10, .30, 0), (.18, .60, .54), 'tadobe') for q in (-1, 1)]; s.box((0, .44, 0), (2.1, .06, .54), 'dark')
        [s.slab([(.10 * (1 if k % 2 == 0 else .55) * math.cos(k * TAU / 8), .10 * (1 if k % 2 == 0 else .55) * math.sin(k * TAU / 8)) for k in range(8)], .03, 'rustm', c=(x, .26, .335)) for x in (-.72, -.24, .24, .72)]; [s.tube([(q * .8, .03, -.30), (q * .8, .03, .30)], .05, 'pole', n=4) for q in (-1, 1)]
    elif i == 1:
        n = 8; H = lambda x, k, w: [(x, .36 + .27 * k * math.sin(a), .33 * k * math.cos(a)) for a in np.linspace(math.pi * 1.06, math.pi * 1.94, n)] + [(x, .36 + .20 * w * math.sin(a), .25 * w * math.cos(a)) for a in np.linspace(math.pi * 1.90, math.pi * 1.10, n)]
        s.rings([H(x, k, w) for x, k, w in ((-1.20, .86, .86), (-1.12, 1.02, 1), (-.4, .96, 1), (.35, 1.05, 1), (1.12, 1.0, 1), (1.22, .88, .88))], 'pole', crease=36); [s.slab([(.24 * math.cos(a), .20 * math.sin(a)) for a in np.linspace(math.pi, TAU, 7)], .06, 'pole', c=(q * 1.10, .36, 0), rot=(0, 90, 0)) for q in (-1, 1)]; s.box((0, .31, 0), (2.2, .05, .46), 'dark')
        for x in (-.82, .82): [s.tube([(x, 0, q * .34), (x, .52, -q * .30)], .045, 'pole', n=5) for q in (-1, 1)]; s.tube([(x, .20, -.24), (x, .20, .24)], .022, 'rope', n=3)
    else:
        n = 9; L_ = np.linspace(-1, 1, 11); W = lambda u: max(.015, .34 * (1 - abs(u) ** 2.6)); T = lambda u: .46 + .24 * abs(u) ** 3.2; B = lambda u: .06 + .34 * abs(u) ** 3.6
        s.rings([[(1.26 * u, lerp(T(u), B(u), math.sin(a) ** .8), W(u) * math.cos(a)) for a in np.linspace(0, math.pi, 7)] + [(1.26 * u * .96, lerp(T(u), B(u), math.sin(a) ** .8 * .84), W(u) * .86 * math.cos(a)) for a in np.linspace(math.pi, 0, 7)] for u in L_], 'plank', crease=40); s.box((0, .38, 0), (1.76, .05, .50), 'dark'); [s.tube([(1.26 * u, T(u) + .015, q * W(u)) for u in L_], .024, 'rustm', n=4) for q in (-1, 1)]; [s.box((x, .47, 0), (.10, .035, .62), 'pole') for x in (-.72, .72)]; [s.rings([[(x + a * .06, y, z * w) for a, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .30), (.16, .26))], 'pole', crease=20) for x in (-.62, .62)]; s.tube([(-.3, .52, .38), (.85, .16, .46)], .022, 'pole', n=4); s.slab([(0, -.17), (.08, -.10), (.07, .13), (0, .18), (-.07, .13), (-.08, -.10)], .025, 'pole', c=(.95, .13, .465), rot=(0, 0, 72))
    base = (.50, .36, .42)[i]; span = (1.0, 1.0, .86)[i]
    for k in range(9):
        x, z, y = span * (-1.0 + .25 * k), r.uniform(-.10, .10), base
        if i == 0:
            if k % 3 == 0: s.tube([(x, y, z), (x, y + .4 + .3 * r.random(), z)], [.09, .08], 'moss2', n=7); s.blob((x, y + .45, z), (.05, .04, .05), 'blossom', n=5, k=3)
            elif k % 3 == 1: s.blob((x, y + .10, z), (.14, .12, .14), 'moss2', n=9, k=5)
            else: [s.spike((x, y, z), (x + .22 * math.cos(a), y + .36, z + .22 * math.sin(a)), .05, 'tuft', n=4, steps=2) for a in np.linspace(0, TAU, 6)[:-1]]
        elif i == 1: [flower(s, (x + r.uniform(-.1, .1), y, z), .32 + .22 * r.random(), .09, j) for j in range(2)]; k % 2 or clump(s, (x, y + .08, z), .15, 'leaf', n=6, b=4)
        else:
            clump(s, (x, y + .12, z), .13 + .07 * r.random(), 'leaf', n=6, b=4); k % 4 == 1 and (s.tube(bend([(x, .47, .2), (x + .1, .50, .40), (x + .05, .15, .44)], 5), .02, 'moss', n=3) or s.blob((x + .05, .11, .46), (.11, .13, .11), 'clay', n=7, k=4))


@prop(F, 64)
def WashLine(s):
    """Washing on a line between two poles, 5 m: blankets, long johns, one sock. @Cloth, Fabric, Paint."""
    mats(s, 99); [s.tube([(q * 2.5, 0, 0), (q * 2.5, 2.3, 0)], .06, 'pole', n=5) for q in (-1, 1)]; [s.box((q * 2.5, 2.2, 0), (.06, .06, .9), 'pole') for q in (-1, 1)]; f = lambda x: 2.22 - .22 * (1 - (x / 2.5) ** 2); s.tube([(x, f(x), .3) for x in np.linspace(-2.5, 2.5, 7)], .012, 'rope', n=3)
    for x, w, l, m in ((-1.75, 1.0, 1.2, 'tcloth'), (-.70, .7, .9, 'cloth'), (1.0, 1.1, 1.3, 'tcloth')):
        s.sheet(lambda u, v, x=x, w=w, l=l: vec(x + (u - .5) * w, f(x + (u - .5) * w) - l * v, .3 + .10 * v * math.sin(u * 7 + x)), 5, 4, .02, m)
    s.slab([(-.22, 0), (.22, 0), (.24, -.5), (.10, -.55), (.12, -1.1), (.02, -1.1), (0, -.62), (-.02, -1.1), (-.12, -1.1), (-.10, -.55), (-.24, -.5)], .05, 'red', c=(.10, f(.1), .3)); s.slab([(-.05, 0), (.05, 0), (.05, -.24), (.14, -.32), (.10, -.38), (-.05, -.34)], .04, 'white', c=(1.95, f(1.95), .3))


@prop(F, 64, n=2, ground=None)
def LongBanner(s, i):
    """A banner to hang down a cliff, 2 x 6 from y 0: 0 woven, 1 a sun over a river. @Cloth, Fabric, Paint."""
    mats(s, 99); s.tube([(-1.2, 0, .1), (1.2, 0, .1)], .07, 'pole', n=6); s.sheet(lambda u, v: vec((u - .5) * 2.0, -6.0 * v - (.45 * (1 - abs(u - .5) * 2) if v > .99 else 0), .12 + .05 * math.sin(v * 7) + .03 * math.sin(u * 9)), 4, 9, .03, 'tcloth' if i == 0 else 'cloth'); [s.blob((q * 1.22, 0, .1), .11, 'gold', n=6, k=4) for q in (-1, 1)]
    if i:
        s.slab([(.55 * (1 if k % 2 == 0 else .62) * math.cos(k * TAU / 24), .55 * (1 if k % 2 == 0 else .62) * math.sin(k * TAU / 24)) for k in range(24)], .03, 'pad', c=(0, -1.5, .22)); s.slab([(.24 * math.cos(a), .24 * math.sin(a)) for a in np.linspace(0, TAU, 11)[:-1]], .03, 'gold', c=(0, -1.5, .25)); [s.tube([(-.8 + .2 * j, -3.2 - .5 * k + .10 * (-1) ** j, .22 + .02 * math.sin(3.2 + k)) for j in range(9)], .05, 'pad', n=4, flat=(1, .4)) for k in range(4)]


@prop(F, 64, ground=None)
def FlagLine(s):
    """A line of cut-paper flags, 8 m along x, sagging .8. Paint, Fabric."""
    mats(s, 99); f = lambda t: vec((t - .5) * 8, -.8 * (1 - (2 * t - 1) ** 2), 0); s.tube([f(k / 10) for k in range(11)], .014, 'rope', n=3)
    for k in range(13):
        p = f((k + .5) / 13); m = ('red', 'cloth', 'b2', 'pad', 'b4', 'white')[k % 6]; O = [(-.24, 0), (.24, 0), (.24, -.36), (.16, -.42), (.08, -.36), (0, -.42), (-.08, -.36), (-.16, -.42), (-.24, -.36)]; h = [[(.07 * math.cos(a) + x, .07 * math.sin(a) - .18) for a in np.linspace(0, TAU, 5)[:-1]] for x in (-.11, .11)]; panel(s, O[::-1], h, lambda u, v: (p[0] + u, p[1] + v, .008), m, (0, 0)); panel(s, O[::-1], h, lambda u, v: (p[0] + u, p[1] + v, -.008), m, (0, 0), flip=True)


@prop(F, 64, n=2)
def Tent(s, i):
    """A tent with its flaps tied back: 0 a pup tent with a bedroll, 1 a tall one with a carpet and a lamp. Faces +z. Fabric, @Cloth, Glow."""
    mats(s, 99)
    if i == 0:
        a, b, c, d, e, f = (-1.1, 0, 1.2), (1.1, 0, 1.2), (0, 1.6, 1.2), (-1.1, 0, -1.4), (1.1, 0, -1.4), (0, 1.55, -1.4); [two(s, p, [(0, 1, 2, 3)], 'cloth', .02) for p in ((a, d, f, c), (b, c, f, e))]; two(s, [d, e, f], [(0, 1, 2)], 'cloth', .02); [s.tube([(q * .1, 1.72, 1.2), (q * -1.2, 0, 1.24)], .035, 'pole', n=4) for q in (-1, 1)]; s.tube([(0, 1.6, 1.3), (0, 1.58, -1.5)], .035, 'pole', n=4); s.box((0, .08, -.1), (.9, .14, 2.0), 'tcloth'); cushion(s, (0, .22, -.95), .6, .18, .34, 'white'); [s.tube([(q * 1.1, .02, z), (q * 1.6, .02, z + .1)], .012, 'rope', n=3) for q in (-1, 1) for z in (-1.3, 1.1)]; lantern(s, (.45, .14, .7), .30)
    else:
        n = 8; R = [[(r * math.cos(a), y, r * math.sin(a)) for a in np.linspace(0, TAU, n + 1)[:-1] + TAU / 16] for y, r in ((0, 1.9), (1.7, 1.75), (3.5, .12))]
        for k in range(n):
            j = (k + 1) % n; m = np.degrees(math.atan2(R[0][k][0] + R[0][j][0], R[0][k][2] + R[0][j][2]))
            q = np.array([R[1][k], R[1][j], R[2][j], R[2][k]]); two(s, q, [(3, 2, 1, 0)], ('cloth', 'white')[k % 2], .02)
            if abs(m) > 24:
                two(s, [R[0][k], R[0][j], R[1][j], R[1][k]], [(3, 2, 1, 0)], ('cloth', 'white')[k % 2], .02)
            s.slab([(-.6, 0), (.6, 0), (.6, -.20), (0, -.38), (-.6, -.20)], .03, 'pad', c=((R[1][k][0] + R[1][j][0]) / 2 * 1.02, 1.74, (R[1][k][2] + R[1][j][2]) / 2 * 1.02), rot=(0, m, 0))
        s.tube([(0, 0, 0), (0, 3.9, 0)], .06, 'pole', n=6); s.slab([(0, 0), (.7, -.15), (0, -.34)], .02, 'red', c=(.02, 3.95, 0)); s.box((0, .03, 0), (2.4, .05, 2.4), 'tcloth'); cushion(s, (-.8, .20, -.5), .8, .3, .7, 'pad'); cushion(s, (.7, .20, -.7), .8, .3, .7, 'cloth'); lantern(s, (.05, 2.2, .12), .42)


@prop(F, 64)
def ChuckWagon(s):
    """A covered wagon with a kitchen let down at the back, 4.6 m along z (kitchen at +z). Fabric, Glow, Paint."""
    mats(s, 99); s.box((0, 1.15, -.3), (1.5, .60, 3.2), 'pad', bevel=.02); s.box((0, .84, -.3), (1.2, .12, 3.4), 'wood'); [wheel(s, (q * .92, r, z), r, axis='x', spokes=10, w=.09) for q in (-1, 1) for z, r in ((-1.3, .56), (.75, .72))]; n = 9
    G = lambda v: [(math.cos(a) * (.82 + .10 * math.sin(v * math.pi)), 1.42 + math.sin(a) * (1.25 + .12 * math.cos(v * 9)), -2.05 + 3.4 * v) for a in np.linspace(math.pi, 0, n)]; V = np.array([p for v in np.linspace(0, 1, 7) for p in G(v)]); f = [(a * n + b, a * n + b + 1, (a + 1) * n + b + 1, (a + 1) * n + b) for a in range(6) for b in range(n - 1)]; two(s, V, f, 'cloth', .02)
    s.box((0, 1.55, 1.38), (1.3, .75, .40), 'wood'); [s.box((-.4 + .4 * k, 1.36 + .36 * j, 1.60), (.34, .30, .04), 'plank') for k in range(3) for j in range(2)]; s.box((0, 1.10, 1.98), (1.4, .06, .85), 'plank'); [s.tube([(q * .6, 1.08, 2.35), (q * .6, 0, 2.4)], .035, 'pole', n=4) for q in (-1, 1)]; s.tube([(-.35, 1.13, 1.95), (-.35, 1.32, 1.95)], [.16, .18], 'iron', n=9); s.tube([(.1, 1.13, 2.1), (.1, 1.28, 2.1)], [.07, .06], 'tin', n=7); lantern(s, (.45, 1.13, 1.9), .34); s.tube([(0, .95, -2.0), (0, .70, -3.2)], .06, 'pole', n=5); s.tube([(.95, .9, .2), (.95, 1.4, .2)], .22, 'plank', n=9)


@prop(F, 64, n=3)
def Hoodoo(s, i):
    """A pillar the wind has carved, with a harder stone balanced on it: 0 4 m, 1 6.5 m, 2 a pair, 3 m. @Rock's three."""
    mats(s, 6); r = np.random.default_rng(i)
    def one(x, z, h, k):
        n = 9; Y = np.linspace(0, 1, 9); R = []
        for j, t in enumerate(Y):
            q = k * (1.0 - .55 * t + .20 * math.sin(t * 13 + i)) * (1 + .12 * (j % 2)); R.append([(x + q * (1 + .16 * math.sin(a * 3 + j)) * math.cos(a) + .12 * k * math.sin(t * 5), h * t, z + q * (1 + .16 * math.cos(a * 2 + j)) * math.sin(a)) for a in np.linspace(0, TAU, n + 1)[:-1]])
        for a in range(8):
            s.rings(R[a:a + 2], ('trock3', 'trock', 'trock', 'trock2', 'trock', 'trock3', 'trock2', 'trock')[a], cap0=False, cap1=a == 7)
        s.rings([[(x + q * (1 + .10 * math.sin(a * 2.0)) * math.cos(a) + .1, h + y, z + q * math.sin(a)) for a in np.linspace(0, TAU, n + 1)[:-1]] for y, q in ((-.10, k * .62), (.14 * h ** .5, k * 1.05), (.34 * h ** .5, k * 1.0), (.50 * h ** .5, k * .55))], 'trock3')
    [one(*a) for a in (((0, 0, 3.2, .95),), ((0, 0, 5.4, 1.35),), ((-.7, .2, 2.4, .7), (.9, -.3, 1.7, .6)))[i]]


@prop(F, 64, n=5)
def Scrub(s, i):
    """What grows where nothing should, a patch 2.6 m across: 0 sage and agave, 1 prickly pears and stones, 2 golden grass, 3 a barrel cactus and flowers, 4 driftwood and bones. Leaf, Tuft, Petal, Rock."""
    mats(s, 99); s.paint('moss2', 'plain', C(1, 1, 1), slot='Leaf', brush=.35); r = np.random.default_rng(i + 9); spot = lambda q=1.1: (r.uniform(-q, q), 0, r.uniform(-q, q))
    def agave(p, k=1.0):
        [s.spike((p[0], 0, p[2]), (p[0] + k * .5 * math.cos(a), k * (.42 + .2 * (j % 2)), p[2] + k * .5 * math.sin(a)), .07 * k, 'moss2', n=4, steps=2, curl=(0, -.08 * k, 0)) for j, a in enumerate(np.linspace(0, TAU, 10)[:-1])]
    def tuft(p, k=1.0, m='tuft'):
        [s.spike((p[0] + .06 * math.cos(a), 0, p[2] + .06 * math.sin(a)), (p[0] + k * .24 * math.cos(a), k * (.5 + .25 * (j % 3) / 2), p[2] + k * .24 * math.sin(a)), .022, m, n=3, steps=2) for j, a in enumerate(np.linspace(0, TAU, 8)[:-1])]
    stone = lambda p, k: s.blob((p[0], k * .3, p[2]), (k, k * .6, k * .8), 'rock', n=6, k=4, rot=(0, r.uniform(0, 180), 0))
    if i == 0:
        agave((-.5, 0, .2), 1.1); agave((.7, 0, -.5), .8); [clump(s, (x, .22, z), .28, 'tuft', n=6, b=4) for x, z in ((.4, .6), (-.7, -.7), (.05, -.2))]; stone((1.0, 0, .4), .18); tuft((-1.0, 0, .7))
    elif i == 1:
        for x, z, k in ((-.4, .1, 1.0), (.6, -.3, .8)):
            for dx, y, a, q in ((0, 0, 0, 1), (-.18, .5, 28, .85), (.20, .52, -26, .9), (-.05, .95, 6, .7)):
                with s.at((x + dx * k, y * k, z), (0, 20 * x, a), q * k):
                    s.blob((0, .28, 0), (.20, .29, .05), 'moss2', n=8, k=4); y > .4 and s.blob((.04, .58, 0), (.04, .06, .04), 'blossom', n=5, k=3)
        stone((.2, 0, .7), .28); stone((-.9, 0, -.6), .22); tuft((1.0, 0, .5), .8); tuft((-.9, 0, .6), .7)
    elif i == 2:
        [tuft(spot(), .8 + .5 * r.random(), 'hay' if k % 2 else 'tuft') for k in range(9)]; stone((.6, 0, -.7), .20)
    elif i == 3:
        s.blob((0, .32, 0), (.42, .38, .42), 'moss2', n=13, k=6, shape=lambda p: p * (1 + .08 * math.cos(7 * math.atan2(p[2], p[0])))); [s.blob((.14 * math.cos(a), .70, .14 * math.sin(a)), (.06, .06, .06), 'blossom', n=5, k=3) for a in (0, 2, 4)]; [flower(s, (x, 0, z), .3 + .15 * r.random(), .09, k % 3) for k, (x, z) in enumerate(((.7, .3), (.85, .05), (-.7, .5), (-.6, -.6), (.3, .9), (.5, -.8)))]; tuft((-.9, 0, 0), .8); stone((.9, 0, -.6), .22)
    else:
        s.tube(bend([(-1.1, .10, .2), (-.3, .24, 0), (.5, .16, .15), (1.1, .34, -.1)], 6), [.10, .13, .12, .10, .09, .07, .03], 'bark', n=6); s.tube([(-.1, .2, .02), (.1, .55, .3)], [.06, .02], 'bark', n=4); stone((.4, 0, -.7), .30); stone((-.6, 0, .8), .20); tuft((.8, 0, .6), .8); [s.tube([(-.8 + .1 * k, .03, -.6 + .12 * k), (-.5 + .1 * k, .16, -.7 + .12 * k), (-.35 + .1 * k, .03, -.62 + .12 * k)], .02, 'bone', n=4) for k in range(3)]


@prop(F, 64, n=3)
def Wreckage(s, i):
    """What the river left when it went: 0 a rowing boat with its bottom out, 1 crates and a paddle, 2 an anchor and chain. 3 m."""
    mats(s, 99)
    if i == 0:
        n = 9; rows = [[(w * math.cos(a), .05 + .55 * (1 - math.sin(a)), z) for a in np.linspace(0, math.pi, n)] for z, w in ((-1.5, .05), (-1.0, .45), (0, .62), (1.0, .50), (1.5, .30))]; V = np.array(rows).reshape(-1, 3); f = [(a * n + b, a * n + b + 1, (a + 1) * n + b + 1, (a + 1) * n + b) for a in range(4) for b in range(n - 1) if not (a == 1 and b in (4, 5))]; two(s, V, f, 'plank', .05); [s.box((0, .42, z), (1.1, .05, .24), 'wood') for z in (-.5, .5)]; s.tube([(.5, .5, -.8), (1.4, .1, .6)], .03, 'wood', n=4); s.box((1.5, .08, .75), (.16, .03, .5), 'wood', rot=(0, 30, 0))
    elif i == 1:
        s.box((-.5, .32, 0), (.9, .8, .9), 'plank', rot=(8, 24, -10), bevel=.02); s.box((.6, .22, .4), (.7, .6, .7), 'plank', rot=(-14, -10, 12), bevel=.02); s.box((.5, .15, -.8), (.9, .12, 2.2), 'red', rot=(4, 60, 10)); [s.box((-.9 + .5 * k, .04, 1.0), (.10, .05, 1.1), 'plank', rot=(0, 30 * k, 0)) for k in range(4)]
    else:
        s.tube([(0, .3, -1.0), (.1, .5, .9)], .10, 'iron', n=6); s.tube(bend([(-.9, .4, -.6), (-.5, .15, -1.1), (0, .3, -1.15), (.5, .25, -1.1), (.9, .7, -.5)], 8), [.03, .07, .10, .11, .11, .10, .08, .06, .03], 'iron', n=5); s.tube([(-.4, .5, .75), (.6, .48, .75)], .06, 'iron', n=5); s.ringtube((.1, .56, 1.05), .16, .04, 'iron', n=8, k=4); [s.ringtube((.2 + .22 * k, .05 + .02 * (k % 2), 1.2 + .1 * math.sin(k)), .10, .03, 'iron', n=6, k=3, rot=(90 if k % 2 else 20, 0, 0), sx=1.4) for k in range(8)]


@prop(F, 64)
def SnackWagon(s):
    """A red wagon that pops its own corn, 2.2 m, windows lit. Glow, Fabric, Paint."""
    mats(s, 99); s.box((0, 1.05, 0), (1.7, .60, .95), 'pad', bevel=.03); [wheel(s, (q * .95, .52, 0), .52, axis='x', spokes=12, rim='gold', w=.08) for q in (-1, 1)]; [s.box((a * .80, 1.80, b * .43), (.07, .95, .07), 'gold') for a in (-1, 1) for b in (-1, 1)]; s.box((0, 1.52, 0), (1.5, .36, .78), 'glow'); [s.blob((-.6 + .2 * (k % 7), 1.70 + .06 * (k // 7), -.2 + .2 * (k // 7)), .10, 'white', n=6, k=4) for k in range(18)]; s.tube([(.3, 2.2, 0), (.3, 1.95, 0)], [.20, .24], 'brassy', n=9)
    [s.slab([(-.2, 0), (.2, 0), (.2, -.16), (0, -.28), (-.2, -.16)], .02, ('cloth', 'white')[k % 2], c=(-.9 + .3 * k, 2.32, .62)) for k in range(7)]; s.rings([[(q * a, y, e * b) for q, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, b, y in ((1.06, .64, 2.30), (1.0, .60, 2.38), (.3, .2, 2.85))], 'cloth', crease=20); s.blob((0, 2.95, 0), .13, 'spirit', n=8, k=5); s.tube([(-.85, 1.0, .5), (-1.5, .95, .5)], .035, 'wood', n=4); s.tube([(-.85, 1.0, -.5), (-1.5, .95, -.5)], .035, 'wood', n=4); s.tube([(-1.5, .95, -.5), (-1.5, .95, .5)], .04, 'wood', n=5)


@prop(F, 64)
def HotTub(s):
    """A water tank off a tower, cut down to sit in, 3 m across; what's in it isn't water. Steps up at +z; the ledge inside is at y .55. Glow."""
    mats(s, 99); n = 16; s.rings([s.ring((0, y, 0), r, r, n) for y, r in ((0, 1.46), (.6, 1.52), (1.10, 1.50))], 'plank', cap0=False, cap1=False); s.rings([s.ring((0, y, 0), r, r, n) for y, r in ((1.10, 1.50), (1.14, 1.42), (1.10, 1.34), (.2, 1.34))], 'wood', cap0=False, cap1=False); [s.belt((0, y, 0), r, r, .08, .02, 'iron', n=n) for y, r in ((.2, 1.485), (.85, 1.52))]; s.rings([s.ring((0, y, 0), r, r, n) for y, r in ((.12, 1.32), (.14, .0))], 'wood', cap0=False); s.rings([s.ring((0, y, 0), r, r, n) for y, r in ((.55, 1.34), (.55, .92), (.12, .92))], 'plank', cap0=False, cap1=False); [s.box((0, .16 + .30 * k, 1.95 - .22 * k), (1.1, .10, .40), 'plank') for k in range(4)]; [s.tube([(q * .6, 0, 2.1), (q * .6, 1.9, 1.5)], .04, 'pole', n=5) for q in (-1, 1)]; [lantern(s, (1.42 * math.cos(a), 1.13, 1.42 * math.sin(a)), .30) for a in (2.6, 3.9, 5.2)]


@prop(F, 64)
def DeckChair(s):
    """A striped deck chair, leaning back; the sitter looks +z. Fabric, Paint."""
    mats(s, 99); [s.tube([(q * .32, 0, .62), (q * .32, 1.10, -.55)], .028, 'wood', n=4) or s.tube([(q * .29, 0, -.55), (q * .29, .72, .42)], .028, 'wood', n=4) for q in (-1, 1)]; [s.tube([(-.34, y, z), (.34, y, z)], .025, 'wood', n=4) for y, z in ((1.08, -.54), (.62, .30), (.04, .60), (.04, -.53))]
    for k in range(5):
        s.sheet(lambda u, v, k=k: vec(-.28 + .112 * (k + u), 1.08 - .46 * v - .42 * math.sin(v * math.pi) * .75, -.54 + .84 * v), 1, 7, .012, ('cloth', 'pad')[k % 2])


@prop(F, 64, n=2)
def Checkpoint(s, i):
    """The Dominion's: 0 a barrier of grey steel with a red lamp, 4 m, 1 a board of proclamations somebody's drawn moustaches on, 2.4 m. Glow."""
    mats(s, 99); s.paint('grey', 'metal', C(.44, .46, .52)); s.paint('dred', 'cloth', C(.72, .10, .12)); s.paint('iron2', 'metal', C(.26, .27, .32))
    if i == 0:
        [s.box((q * 1.9, .62, 0), (.40, 1.24, .60), 'grey', taper=(.6, .7)) for q in (-1, 1)]; s.box((-.1, 1.08, 0), (3.7, .18, .10), 'grey', rot=(0, 0, 0)); [s.box((-1.6 + .70 * k, 1.08, .055), (.34, .18, .01), 'dred') for k in range(5)]; s.blob((1.9, 1.40, 0), .15, 'spirit', n=8, k=5); [s.box((q * 1.0, .45, 0), (.12, 1.0, .12), 'iron2', rot=(a, 0, 0)) for q in (-1, 1) for a in (35, -35)]; s.box((-1.9, 2.3, 0), (.10, 2.6, .10), 'iron2'); s.sheet(lambda u, v: vec(-1.85 + .85 * u, 3.5 - 1.5 * v, .06 * math.sin(u * 5 + v * 2)), 4, 4, .02, 'dred'); cog(s, (-1.43, 2.85, .07), .26, .03, (0, 0, 0), 'grey')
    else:
        [s.box((q * 1.15, 1.1, 0), (.14, 2.3, .14), 'grey') for q in (-1, 1)]; s.box((0, 1.45, 0), (2.4, 1.5, .08), 'iron2'); s.box((0, 2.28, 0), (2.6, .20, .20), 'dred'); cog(s, (0, 2.50, .02), .24, .06, (0, 0, 0), 'grey')
        for k, (x, y, a) in enumerate(((-.72, 1.50, 0), (0, 1.52, 0), (.72, 1.48, 2))):
            s.box((x, y, .05), (.62, 1.0, .01), 'page', rot=(0, 0, a)); s.box((x, y + .38, .058), (.50, .10, .006), 'dred', rot=(0, 0, a)); s.blob((x, y + .10, .06), (.13, .15, .01), 'grey', n=8, k=3); [s.box((x, y - .18 - .08 * j, .058), (.46 - .08 * (j % 2), .03, .004), 'night') for j in range(4)]; s.tube([(x - .14, y + .04, .072), (x - .05, y + .07, .076), (x, y + .055, .076), (x + .05, y + .07, .076), (x + .14, y + .04, .072)], .016, ('red', 'b1', 'gold')[k], n=4); k == 1 and [s.ringtube((x + q * .055, y + .13, .075), .045, .008, 'red', n=8, k=3) for q in (-1, 1)]


@prop(F, 64)
def TownSign(s):
    """The board that tells you where you are: a plank as long as a wagon on two posts, an arch and a sun cut in its top, arrows nailed under it. 4 m. Glow."""
    mats(s, 99); [s.tube([(q * 1.7, -.2, 0), (q * 1.72, 3.2, 0)], [.13, .10], 'pole', n=6) for q in (-1, 1)]; s.slab([(-2.1, 0), (2.1, 0), (2.1, .9), (1.3, 1.0), (.95, 1.45), (0, 1.75), (-.95, 1.45), (-1.3, 1.0), (-2.1, .9)], .12, 'plank', c=(0, 2.0, 0)); s.ringtube((0, 2.92, .05), .62, .09, 'clay', n=12, k=4, arc=180); s.slab([(.22 * (1 if k % 2 == 0 else .6) * math.cos(k * TAU / 16), .22 * (1 if k % 2 == 0 else .6) * math.sin(k * TAU / 16)) for k in range(16)], .04, 'spirit', c=(0, 3.10, .08)); [s.slab([(-.8, -.13), (.55, -.13), (.8, 0), (.55, .13), (-.8, .13)], .06, m, c=(x, y, .06), rot=(0, 0 if q > 0 else 180, a)) for x, y, a, m, q in ((.25, 1.65, 4, 'red', 1), (-.25, 1.30, -3, 'b2', -1), (.2, .96, 2, 'gold', 1))]


@prop(F, 64)
def MineHead(s):
    """The mine's headframe, 6.5 m: two legs, a wheel, a rope down into the dark. Glow."""
    mats(s, 99); [s.box((q * 1.1, 3.0, 0), (.30, 6.4, .30), 'wood', rot=(0, 0, q * 8)) for q in (-1, 1)]; [s.box((q * .95, 2.8, -1.4), (.22, 6.4, .22), 'wood', rot=(26, 0, q * 6)) for q in (-1, 1)]; [s.box((0, y, 0), (w, .22, .22), 'wood') for y, w in ((1.6, 2.6), (3.4, 2.1), (5.8, 1.6))]; [s.box((0, 2.5, .02), (2.9, .14, .12), 'wood', rot=(0, 0, a)) for a in (38, -38)]; wheel(s, (0, 6.1, .1), .85, axis='x', spokes=8, w=.14); s.tube([(0, 6.9, .1), (0, 6.95, .12)], .03, 'rope', n=3); s.tube([(0, 6.1, .95), (0, .1, .95)], .03, 'rope', n=3); s.tube([(0, .3, .95), (0, .9, .95)], [.30, .36], 'iron', n=9); lantern(s, (.9, 3.5, .25), .5)


@prop(F, 64, ground=None)
def Culvert(s):
    """Where the river went out: a brick arch 8 m wide in the south wall, barred, the last of the light going under. Faces +z, its foot at the origin. Glow."""
    mats(s, 6); n = 11; A = np.linspace(0, math.pi, n); O = [(4.0 * math.cos(a), 1.0 + 3.6 * math.sin(a)) for a in A]; s.slab([(4.0, -.6)] + O + [(-4.0, -.6)], .10, 'night', c=(0, 0, .30)); 
    for a in range(n - 1):
        for r0, r1, z in ((1.0, 1.16, .62),):
            P = [np.array([O[a][0] * k, 1.0 + (O[a][1] - 1.0) * k, 0]) for k in (r0, r1)]; Q = [np.array([O[a + 1][0] * k, 1.0 + (O[a + 1][1] - 1.0) * k, 0]) for k in (r0, r1)]; W = np.array([P[0], P[1], Q[1], Q[0]]); W2 = W + [0, 0, z]; s.mesh(np.concatenate([W, W2]), [(4, 5, 6, 7), (5, 1, 2, 6), (0, 4, 7, 3)], 'tstone', orient=False)
    [s.box((q * 4.32, .3, .31), (.66, 1.8, .62), 'tstone') for q in (-1, 1)]; [s.tube([(x, -.4, .46), (x, 1.0 + 3.6 * math.sqrt(max(0, 1 - (x / 4.0) ** 2)), .46)], .06, 'iron', n=5) for x in np.linspace(-3.4, 3.4, 9)]; [s.tube([(-3.9, y, .46), (3.9, y, .46)], .05, 'iron', n=5) for y in (1.0, 2.4)]; [s.blob((x, .10, .38), (.9, .16, .10), 'spirit', n=8, k=3) for x in (-2.6, -.8, 1.0, 2.7)]


# ------------------------------------------------------------------ the river's ghost, and the rest of the magic
@prop(F, 64, n=3, ground=None)
def GhostFish(s, i):
    """Fish the river remembers, made of its light, swimming +z: 0 a trout, 1 a catfish, 2 a paddlefish as long as you. Glow."""
    mats(s, 99); L, w, h = ((.9, .10, .17), (1.2, .17, .16), (2.0, .20, .24))[i]; Z = np.linspace(-.5, .5, 8); s.tube([(0, 0, z * L) for z in Z], [max(.012, h * math.sin((z + .56) / 1.12 * math.pi) ** .8) for z in Z], 'spirit', n=7, flat=(w / h, 1.0))
    s.slab([(0, 0), (-.20, .22), (-.12, 0), (-.20, -.22)], .012, 'spirit', c=(0, 0, -.5 * L), rot=(0, -90, 0)); s.slab([(0, 0), (.22, 0), (.10, .14)], .012, 'spirit', c=(0, h * .8, -.12 * L), rot=(0, -90, 0)); [s.slab([(0, 0), (q * .22, -.10), (q * .06, -.14)], .012, 'spirit', c=(q * w * .8, -h * .4, .18 * L), rot=(24, 0, 0)) for q in (-1, 1)]; [s.blob((q * w * .75, h * .3, .36 * L), .022, 'white', n=5, k=3) for q in (-1, 1)]
    if i == 1: [s.tube(bend([(q * .06, -.04, .5 * L), (q * .22, -.06, .56 * L), (q * .34, -.16, .48 * L)], 4), .010, 'spirit', n=3) for q in (-1, 1)]
    if i == 2: s.box((0, 0, .62 * L), (.16, .03, .50), 'spirit', taper=(1, 1))


@prop(F, 64, n=2, ground=None)
def GhostFox(s, i):
    """A fox made of the river's light, running +z (0) or sitting (1); its feet at y 0. Glow, Fabric (its shadowed side)."""
    mats(s, 99); g = 'spirit'
    if i == 0:
        s.tube(bend([(0, .44, -.34), (0, .50, 0), (0, .50, .32)], 5), [.11, .13, .13, .13, .12, .09], g, n=7); s.tube([(0, .52, .30), (0, .64, .46)], [.09, .08], g, n=6); s.blob((0, .68, .52), (.11, .10, .12), g, n=7, k=5); s.spike((0, .66, .60), (0, .62, .82), .06, g, n=5); [s.spike((q * .07, .74, .50), (q * .10, .92, .47), .045, g, n=4, steps=1) for q in (-1, 1)]; s.tube(bend([(0, .46, -.34), (0, .60, -.62), (0, .54, -.95), (0, .66, -1.2)], 7), [.05, .09, .13, .15, .14, .11, .07, .01], g, n=6); [s.tube(bend([(q * .08, .46, z), (q * .09, .24, z + d * .5), (q * .08, .02, z + d)], 4), [.055, .045, .035, .03, .028], g, n=5) for q, z, d in ((-1, .28, .30), (1, .28, .10), (-1, -.28, -.34), (1, -.28, -.10))]; [s.blob((q * .05, .71, .61), .016, 'night', n=4, k=3) for q in (-1, 1)]
    else:
        s.tube(bend([(0, .10, -.16), (0, .32, -.10), (0, .54, .04)], 5), [.17, .18, .16, .14, .11, .08], g, n=7); s.blob((0, .68, .08), (.12, .11, .13), g, n=7, k=5); s.spike((0, .66, .18), (0, .62, .40), .06, g, n=5); [s.spike((q * .07, .75, .05), (q * .10, .94, .02), .045, g, n=4, steps=1) for q in (-1, 1)]; [s.tube([(q * .07, .42, .10), (q * .08, .02, .18)], [.045, .03], g, n=5) for q in (-1, 1)]; s.tube(bend([(0, .08, -.20), (.24, .08, -.24), (.36, .10, .02), (.22, .10, .24)], 7), [.05, .09, .12, .13, .12, .09, .05, .01], g, n=6); [s.blob((q * .05, .71, .18), .016, 'night', n=4, k=3) for q in (-1, 1)]


@prop(F, 64, ground=None)
def Roller(s):
    """A tumbleweed with somewhere to be, .9 m, its middle at the origin; two eyes in it. Leaf, Glow."""
    mats(s, 99); r = np.random.default_rng(7)
    for k in range(13):
        a = r.normal(size=3); a /= np.linalg.norm(a); b = np.cross(a, r.normal(size=3)); b /= np.linalg.norm(b); c = np.cross(a, b); q = .30 + .15 * r.random(); s.tube([a * .10 * math.sin(3 * t) + (b * math.cos(t) + c * math.sin(t)) * q for t in np.linspace(0, TAU * .86, 9)], .018, 'bark' if k % 3 else 'hay', n=3)
    [s.blob((q * .10, .10, .34), .045, 'spirit', n=6, k=4) for q in (-1, 1)]


@prop(F, 64, ground=None)
def DustDevil(s):
    """A little whirlwind with a hat, a boot and a letter in it, 3.4 m. Glow."""
    mats(s, 99); P = [((.10 + .30 * (k / 40) ** 1.4 * 2.6) * math.cos(k * .72), 3.4 * k / 40, (.10 + .30 * (k / 40) ** 1.4 * 2.6) * math.sin(k * .72)) for k in range(41)]; s.tube(P, [.03 + .07 * k / 40 for k in range(41)], 'sandy', n=4, flat=(1, .5)); s.tube([(-x * .8, y + .10, -z * .8) for x, y, z in P[4:]], [.02 + .05 * k / 36 for k in range(37)], 'hay', n=3); hat(s, (.62, 2.5, .1), .20, 'hide', 'red', rot=(20, 0, 30)); s.tube([(-.5, 1.8, .2), (-.5, 1.5, .2), (-.5, 1.46, .36)], [.07, .06, .05], 'hide', n=6); s.box((.2, 2.0, -.55), (.26, .18, .01), 'page', rot=(20, 40, 14)); [s.blob((.9 * math.cos(a), 3.0 - .3 * k, .9 * math.sin(a)), .04, 'spirit', n=5, k=3) for k, a in enumerate((0, 1.7, 3.3, 5))]


@prop(F, 64, ground=None)
def CardFlock(s):
    """A hand of cards flying like birds. Fabric."""
    mats(s, 99); r = np.random.default_rng(3)
    for k in range(7):
        x, y, z = (-1.2 + .4 * k, .3 * math.sin(k * 1.9), .5 * abs(k - 3) - .8)
        with s.at((x, y, z), (r.uniform(-20, 20), 0, 0)):
            for q in (-1, 1):
                W = np.array([(0, 0, -.16), (0, 0, .16), (q * .20, .08, .16), (q * .20, .08, -.16)]); two(s, W, [(0, 1, 2, 3)], 'page', .006); s.box((q * .10, .045, 0), (.07, .004, .10), ('red', 'night')[k % 2], rot=(0, 45, q * 22))


@prop(F, 64, n=3, ground=None)
def AirHat(s, i):
    """A hat on nobody, tipping. Paint."""
    mats(s, 99); hat(s, (0, 0, 0), .30, ('hide', 'dark', 'pad')[i], ('red', 'gold', 'white')[i])


@prop(F, 64, ground=None)
def ShoeRing(s):
    """Horseshoes going round and round in the air, 1.2 m, throwing themselves. Glow."""
    mats(s, 99)
    for k in range(5):
        a = k * TAU / 5; s.ringtube((.52 * math.cos(a), .52 * math.sin(a), 0), .11, .025, 'steel' if k else 'gold', n=8, k=4, arc=270, rot=(0, 20 * k, math.degrees(a) + 40), sy=1.2)


@prop(F, 64, ground=None)
def RopeDance(s):
    """A lasso standing up by itself and spinning its loop, 2.2 m. Glow."""
    mats(s, 99); s.tube(bend([(.3, .02, .2), (-.1, .03, .25), (-.2, .06, -.1), (0, .4, 0), (.06, 1.1, 0), (0, 1.6, 0)], 12), .028, 'rope', n=4); s.ringtube((.02, 1.72, 0), .48, .028, 'rope', n=14, k=4, rot=(78, 0, 8)); [s.blob((.48 * math.cos(a), 1.74, .48 * math.sin(a)), .03, 'spirit', n=5, k=3) for a in np.linspace(0, TAU, 6)[:-1]]


@prop(F, 64, ground=None)
def SkyLamp(s):
    """A paper lantern let go into the sky. Glow, Fabric."""
    mats(s, 99); s.rings([s.ring((0, y, 0), r, r, 8) for y, r in ((-.42, .22), (-.20, .34), (.15, .40), (.40, .28), (.48, .08))], 'spirit', cap0=False); s.belt((0, -.42, 0), .22, .22, .04, .012, 'wood', n=8); s.blob((0, -.36, 0), (.08, .12, .08), 'flame', n=6, k=4)


@prop(F, 128, ground=None)
def Thunderbird(s):
    """The great bird that goes round the arch at dusk: 7 m across, feathers with stars in them, flying +z. Paint, Fabric, Glow."""
    mats(s, 99); s.tube(bend([(0, 0, -1.3), (0, .05, -.4), (0, .05, .6), (0, .20, 1.3)], 7), [.10, .28, .40, .46, .44, .36, .28, .22], 'pad', n=9); s.blob((0, .30, 1.45), (.26, .26, .32), 'white', n=8, k=5); s.spike((0, .26, 1.70), (0, .08, 2.12), .12, 'gold', n=5, curl=(0, .10, 0)); [s.blob((q * .17, .36, 1.58), .05, 'spirit', n=6, k=4) for q in (-1, 1)]; [s.spike((q * .10, .48, 1.3), (q * .22, .78, .9), .06, 'cloth', n=4, steps=2) for q in (-1, 0, 1)]
    for q in (-1, 1):
        A = [vec(q * x, y, z) for x, y, z in ((.3, .12, .75), (1.3, .34, .95), (2.3, .30, .75), (3.4, .08, .15))]; s.tube(A, [.16, .14, .10, .04], 'pad', n=6)
        for k in range(12):
            t = k / 11; i = min(2, int(t * 3)); p = A[i] + (A[i + 1] - A[i]) * (t * 3 - i); L = 1.25 + .45 * math.sin(t * 2.6); d = vec(q * (.10 + 1.0 * t ** 2), -.06, -1.0 + .5 * t ** 2); d /= np.linalg.norm(d); o = vec(-d[2], 0, d[0]) * .15; W = np.array([p - o, p + o, p + d * L * .8 + o * 1.1, p + d * L, p + d * L * .8 - o * 1.1]); two(s, W, [(0, 1, 2, 3, 4)], ('cloth', 'pad', 'white')[k % 3], .02); k % 2 and s.blob(p + d * L * .7 + [0, .02, 0], .045, 'spirit', n=5, k=3)
    for k in range(5):
        a = (k - 2) * .22; d = vec(math.sin(a), 0, -math.cos(a)); p = vec(.10 * (k - 2), .02, -1.2); o = vec(-d[2], 0, d[0]) * .16; W = np.array([p - o * .5, p + o * .5, p + d * 1.2 + o, p + d * 1.45, p + d * 1.2 - o]); two(s, W, [(0, 1, 2, 3, 4)], ('cloth', 'pad')[k % 2], .02)


@prop(F, 64, n=2)
def GhostReed(s, i):
    """What grew along the water, shining: 0 reeds, 1 lilies lying on nothing. 1.4 m. Glow, Leaf."""
    mats(s, 99); r = np.random.default_rng(i)
    if i == 0:
        for k in range(9):
            x, z = r.uniform(-.5, .5), r.uniform(-.4, .4); h = .8 + .8 * r.random(); s.tube([(x, 0, z), (x + .04, h * .6, z), (x + .14 * r.uniform(-1, 1), h, z)], [.018, .014, .006], 'spirit', n=3); k % 2 == 0 and s.tube([(x + .06, h * .82, z), (x + .07, h * 1.02, z)], .035, 'spirit', n=5)
    else:
        for x, z, q in ((-.4, .1, .30), (.3, -.25, .36), (.15, .45, .24)):
            s.slab([(q * math.cos(a), q * math.sin(a)) for a in np.linspace(.3, TAU - .1, 10)] + [(0, 0)], .02, 'spirit', c=(x, .02, z), rot=(90, 40 * x, 0)); [s.spike((x, .04, z), (x + .14 * math.cos(a), .20, z + .14 * math.sin(a)), .05, 'white', n=4, steps=1, flat=(1, .4)) for a in np.linspace(0, TAU, 7)[:-1]] if q > .28 else None


def _platform():
    """The station's platform: a metre up from the street, steps at both ends and in the middle."""
    f = Floor(rect(-12, 12, 0, 1.9), 'tdeck', 'twood'); f.rim = True; f.area(1.0, rect(-10.8, 10.8, 0, 1.9)); f.stair((-12, .95), (-10.8, .95), 1.9, 0, 1.0); f.stair((12, .95), (10.8, .95), 1.9, 0, 1.0); f.stair((0, .0), (0, 1.0), 2.4, 0, 1.0); return f


STAIRS['Platform'] = _platform()


@prop(F, 64, ground=None)
def Platform(s):
    """The platform, 24 m along x: the steps down to the street are on the -z side, the train on +z."""
    mats(s, 99); STAIRS['Platform'].build(s); s.box((0, 1.012, 1.72), (21.4, .02, .16), 'gold')


@prop(F, 64, ground=None)
def BridgeTower(s):
    """What the long bridge rests on: four legs of timber 20 m tall, braced, a platform on top 7.3 x 3 with rails and a lantern. From the river bed, y 0; the bridges come in at either end along x."""
    mats(s, 6); H = ROOST - .04
    for a in (-1, 1):
        for b in (-1, 1):
            s.tube([(a * 4.3, -.6, b * 2.0), (a * 3.3, H, b * 1.35)], [.26, .19], 'pole', n=6)
        for k in range(4):
            y0, y1 = .4 + 4.8 * k, .4 + 4.8 * (k + 1); w = lambda y: 4.3 - y / H; d = lambda y: 2.0 - .65 * y / H; s.box((0, y1, a * d(y1)), (2 * w(y1) + .3, .22, .18), 'twood'); s.box((a * w(y1), y1, 0), (.18, .22, 2 * d(y1) + .3), 'twood')
            for e in (-1, 1):
                p, q = np.array([-e * w(y0), y0, a * d(y0)]), np.array([e * w(y1), y1, a * d(y1)]); s.tube([p, q], .085, 'pole', n=4)
            p, q = np.array([a * w(y0), y0, -a * (-1) ** k * d(y0)]), np.array([a * w(y1), y1, a * (-1) ** k * d(y1)]); s.tube([p, q], .085, 'pole', n=4)
    s.box((0, H - .10, 0), (7.3, .24, 3.0), 'tdeck'); [s.box((0, H - .30, q * 1.3), (7.3, .24, .2), 'twood') for q in (-1, 1)]
    for q in (-1, 1):
        [s.tube([(x, H, q * 1.42), (x, H + 1.08, q * 1.42)], .06, 'pole', n=5) for x in (-3.6, -1.2, 1.2, 3.6)]; [s.tube([(-3.6, H + h, q * 1.42), (3.6, H + h, q * 1.42)], .035, 'rope', n=4) for h in (1.02, .55)]
    s.tube([(0, H, 1.42), (0, H + 3.1, 1.42), (0, H + 3.3, 1.1)], .07, 'pole', n=5); lantern(s, (0, H + 2.6, 1.05), .56); s.slab(star(.4), .06, 'gold', c=(0, H + 3.5, 1.42))
