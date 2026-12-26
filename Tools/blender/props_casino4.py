"""The Golden Seam Casino, indoors all the way (family Casino): the wall at the lobby's end with the way out in it, and the glasshouse over the roof garden where the Marshal waits. See props_casino.py."""
import math

import numpy as np

from props import prop
from props_casino import F, TAU, WALL, bulb, bulbs, drape, fan, feather, flat, frame, mats, sconce, swag, tube, turned
from props_town import quad
from psxkit.paint import C
from psxkit.sculpt import lerp


def bow(w, spring, r, n=12):
    """A round arch's outline, foot to foot: w half its width, spring where it starts to turn, r how much higher its top is."""
    return [(-w, 0)] + [(-w * math.cos(math.pi * k / n), spring + r * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(w, 0)]


@prop(F, 64, ground=None, behind=[((-30, -2, -9), (30, 60, -1.36))])
def Lobby(s):
    """The wall at the lobby's end, 30 across and up to 17.4 high, z 0 its face, looking along +z: an archway in the middle 11.8 wide and 9.7 high and 1.3 deep, padded at the back round the tunnel's own mouth (4.7 x 4.6), a fan of feathers in lights over it; mirrors, curtains and lamps either side. @Wall, Velvet, Pad, Wood, Lacquer; Bulb, Neon, Neon2."""
    mats(s); W, w, sp, r = 15.0, 5.9, 4.4, 5.3; O = bow(w, sp, r); top = lambda x: 13.4 + 4.0 * math.sqrt(max(0, 1 - (x / W) ** 2)); A = O[1:-1]
    for (x0, y0), (x1, y1) in zip(A, A[1:]):                # the wall: over the arch, and either side of it
        quad(s, (x0, y0, 0), (x1, y1, 0), (x1, top(x1), 0), (x0, top(x0), 0), 'twall')
    for q in (-1, 1):
        X = [w, 8.2, 10.6, 12.8, W]
        for x0, x1 in zip(X, X[1:]):
            P = [(q * x0, 2.4, 0), (q * x1, 2.4, 0), (q * x1, top(x1), 0), (q * x0, top(x0), 0)]; quad(s, *P[::q], 'twall')
        x0, x1 = sorted((q * 6.55, q * W)); s.rings([[(x, y, z) for y, z in ((0, -.04), (0, .38), (.28, .38), (.40, .24), (.40, -.04))] for x in (x0, x1)], 'tlacq', cap0=True, cap1=True, crease=20); quad(s, (x0, .4, .18), (x1, .4, .18), (x1, 2.2, .18), (x0, 2.2, .18), 'twood'); s.rings([[(x, y, z) for y, z in ((2.2, .0), (2.2, .30), (2.36, .34), (2.44, .0))] for x in (x0, x1)], 'gilt', crease=20)
        s.rings([[(x, y, z) for y, z in ((8.3, -.02), (8.3, .24), (8.6, .48), (8.8, .48), (8.9, .34), (9.45, .34), (9.55, .62), (9.85, .74), (10, .74), (10, -.08))] for x in (x0, x1)], 'gilt', crease=20); quad(s, (x0 + .1, 8.92, .36), (x1 - .1, 8.92, .36), (x1 - .1, 9.44, .36), (x0 + .1, 9.44, .36), 'tlacq'); bulbs(s, (x0 + .5, 9.18), (x1 - .5, 9.18), 10, .36, .11)
        c = q * 10.0; M = [(c - 1.15, 3.0), (c - 1.15, 6.4), (c - .8, 7.0), (c + .8, 7.0), (c + 1.15, 6.4), (c + 1.15, 3.0)]; flat(s, M, .10, 'mirror'); frame(s, M, .26, .08, .18, shut=True); [flat(s, [(c + x, y), (c + x + .22, y), (c + x + .95, y + 2.0), (c + x + .73, y + 2.0)], .115, 'page') for x, y in ((-.95, 3.3), (-.45, 3.3), (-.1, 4.7))]; fan(s, c, 7.2, 3, .85, .30, 44, .30)
        drape(s, q * 6.7, q * 8.4, .3, 8.2, q * 8.1, .24); drape(s, q * 11.6, q * 13.0, .3, 8.2, q * 12.8, .24); [swag(s, a, b, 8.25, .6, .30) for a, b in ((min(q * 6.7, q * 9.9), max(q * 6.7, q * 9.9)), (min(q * 9.8, q * 13.0), max(q * 9.8, q * 13.0)))]
        quad(s, *((q * w, 0, -1.34), (q * w, 0, 0), (q * w, sp, 0), (q * w, sp, -1.34))[::q], 'tpad'); turned(s, ((.42, 0), (.42, .5), (.26, .7), (.22, 4.2), (.42, 4.4), (.50, 4.7), (.50, 4.9)), 'gilt', q * 6.2, .30, 9); s.blob((q * 6.2, 5.28, .30), .36, 'bulb', n=9, k=6)
    for (x0, y0), (x1, y1) in zip(A, A[1:]):                # the way through it: buttoned leather overhead
        quad(s, (x0, y0, -1.34), (x1, y1, -1.34), (x1, y1, 0), (x0, y0, 0), 'tpad')
    frame(s, O, .62, .06, .34); [bulb(s, -(w + .31) * math.cos(a), sp + (r + .31) * math.sin(a), .42, .15, ('bulb', 'neon2')[k % 2]) for k, a in enumerate(np.linspace(.06, math.pi - .06, 19))]; tube(s, [(-(w + .95) * math.cos(a), sp + (r + .95) * math.sin(a), .16) for a in np.linspace(.42, math.pi - .42, 15)], 'neon', .07)
    fan(s, 0, 10.6, 9, 3.4, .86, 72, .34); s.box((0, 10.55, .30), (3.2, .5, .6), 'gilt')
    hw, h, z = 2.35, 4.6, -1.33                             # the back of the archway, with a hole in it for the tunnel
    for (x0, y0), (x1, y1) in zip(A, A[1:]):
        a, b = max(-hw, min(hw, x0)), max(-hw, min(hw, x1)); quad(s, (x0, y0, z), (a, h, z), (b, h, z), (x1, y1, z), 'tpad')
    for q in (-1, 1):
        quad(s, *((q * hw, 0, z), (q * w, 0, z), (q * w, sp, z), (q * hw, h, z))[::q], 'tpad')


# ------------------------------------------------------------------ over the roof
WALLH, RISE, OUT, DEEP = 11.0, 20.0, .78, 26.78             # how high its sides stand, how much higher its ridge is; how far out of the deck's edge (z 0) the sides are, and how far in from there the ridge is


def over(t, o=0.0):
    """A place on its skin, (y, z): t 0 where the side begins to lean in, 1 at the ridge; o out of it (in, less than 0)."""
    a = t * math.pi / 2; y, z = WALLH + RISE * math.sin(a), OUT - DEEP * (1 - math.cos(a)); n = np.array([math.sin(a) / RISE, math.cos(a) / DEEP]); n /= np.linalg.norm(n); return y + n[0] * o, z + n[1] * o


def beam(s, x, P, w, m, d=(-.30, .16)):
    """A rib w wide across x along P [(y, z, (its outward way))]: d how far in and out of the skin it stands."""
    s.rings([[(x + a * w / 2, y + n[0] * o, z + n[1] * o) for a, o in ((-1, d[0]), (1, d[0]), (1, d[1]), (-1, d[1]))] for y, z, n in P], m, crease=22)


def way_out(t):
    a = t * math.pi / 2; n = np.array([math.sin(a) / RISE, math.cos(a) / DEEP]); return tuple(n / np.linalg.norm(n))


def stains(s):
    """Glass with the city's light behind it."""
    for n, c in dict(gpea=(.10, .66, .66), gleaf=(.34, .74, .40), gplum=(.60, .30, .82), geye=(.24, .30, .86), gold_=(1, .76, .30), grose=(.96, .30, .46), shine=(.80, .90, 1)).items():
        s.paint(n, 'plain', C(*c), brush=.35)


def pane(s, P, m, z=0.0):
    """A pane of coloured glass, seen from inside: P its corners (x, y, z), round either way."""
    P = [np.array(p, float) for p in P]; n = np.cross(P[1] - P[0], P[2] - P[0]); P = P if n[2] < 0 or abs(n[2]) < 1e-6 and n[1] < 0 else P[::-1]; s.mesh(np.array(P), [tuple(range(len(P)))], m, orient=False)


def lights(s, x0, x1, y0, y1, z, k):
    """A tall round-headed window between x0 and x1: bars, a head of coloured glass, two streaks of shine on the clear panes. The inside's at -z."""
    c, w = (x0 + x1) / 2, (x1 - x0) / 2; sp = y1 - w; H = [(c - w * math.cos(math.pi * j / 8), sp + w * math.sin(math.pi * j / 8)) for j in range(9)]; col = ('gpea', 'gplum', 'gold_', 'grose')
    for j in range(8):                                      # its head: a fan of eight
        pane(s, [(c, sp, z), (*H[j], z), (*H[j + 1], z)], col[(j + k) % 2 + (2 if k % 2 else 0)]); s.tube([(c, sp, z - .03), (*H[j], z - .03)], .035, 'gilt', n=4) if j else None
    s.tube([(*p, z - .02) for p in H], .09, 'gilt', n=4); s.blob((c, sp, z - .08), .20, 'bulb', n=7, k=4); [s.box((x, (y0 + sp) / 2, z), (.09, sp - y0, .10), 'gilt') for x in (x0, c, x1)]; [s.box((c, lerp(y0, sp, u), z), (x1 - x0, .07, .08), 'gilt') for u in (0, .34, .67, 1)]
    for x, y, h in ((c - w * .72, lerp(y0, sp, .08), 1.7), (c + w * .22, lerp(y0, sp, .42), 1.9)):
        [pane(s, [(x + o, y, z + .02), (x + o + b, y, z + .02), (x + o + b + .55, y + h, z + .02), (x + o + .55, y + h, z + .02)], 'shine') for o, b in ((0, .16), (.26, .06))]


@prop(F, 96, n=2, ground=None)
def GlassSide(s, i):
    """The glasshouse over the roof, 8.67 m of its length: a side of tall windows 11 high on a sill of lacquer, and half its vault, up to the ridge 31 up and 26 in. Along x, the deck's edge at z 0 and the inside at -z, one gilt rib at its -x end. Between the bars it's clear, but for the coloured panes; 0 and 1 have theirs in other places. @Lacquer; Bulb, Neon2."""
    mats(s); stains(s); L = 26.0 / 3; h = L / 2; z = OUT; s.box((0, .75, z), (L, 2.1, .5), 'tlacq'); s.box((0, 1.84, z), (L, .16, .74), 'gilt')
    lights(s, -h + .45, -.12, 1.95, 10.2, z, i); lights(s, .12, h - .45 + .28, 1.95, 10.2, z, i + 1); s.rings([[(x, y, zz) for y, zz in ((10.35, z + .2), (10.35, z - .30), (10.7, z - .55), (11.05, z - .55), (11.15, z - .2), (11.15, z + .2))] for x in (-h, h)], 'gilt', cap0=False, cap1=False, crease=20); bulbs(s, (-h + .8, 10.86), (h - .8, 10.86), 6, z - .56, -.12)
    T = np.linspace(0, 1, 7); P = [(y, zz, n) for y, zz, n in ((-.3, z, (0, 1)), (WALLH * .5, z, (0, 1)))] + [(*over(t), way_out(t)) for t in T]; beam(s, -h, P, .42, 'gilt', (-.42, .20))
    for k, t in enumerate(T[1:-1]):                         # a lamp on it every few metres
        y, zz = over(t, -.46); s.blob((-h, y, zz), .17, ('bulb', 'neon2')[k % 2], n=6, k=4)
    for x in (-h / 2, 0, h / 2):                            # the bars of the vault, and what runs across them
        s.tube([(x, *over(t, -.02)) for t in T], .055, 'old', n=4)
    R = np.linspace(0, 1, 7)
    for k, t in enumerate(R[1:-1]):
        y, zz = over(t, -.05); s.tube([(-h, y, zz), (h, y, zz)], .10 if k % 2 else .065, 'gilt' if k % 2 else 'old', n=4)
    for k in range(6):                                      # the coloured panes: feathers' eyes, one to a square, further apart the higher they are
        for j in range(4):
            if (j + 2 * k + 3 * i) % 4 not in ((0, 1) if k in (1, 4) else (0,)):
                continue
            x0, x1 = -h + h / 2 * j, -h + h / 2 * (j + 1); a, b = np.array(over(R[k])), np.array(over(R[k + 1])); n = np.array([a[1] - b[1], b[0] - a[0]]); n /= -np.linalg.norm(n); n = n if n[0] < 0 else -n; C = lambda u, v, o: (lerp(x0, x1, u), *(a + (b - a) * v - n * o)); m = ('gpea', 'gplum', 'gpea', 'geye')[(j + k) % 4]; pane(s, [C(0, 0, 0), C(1, 0, 0), C(1, 1, 0), C(0, 1, 0)], m)
            for e, (q, mm) in enumerate(((.40, 'gold_'), (.29, 'geye' if m != 'geye' else 'gpea'), (.15, 'neon2'))):
                pane(s, [C(.5 + q * math.cos(v), .5 + q * .86 * math.sin(v), -.03 - .03 * e) for v in np.arange(8) * TAU / 8], mm)


@prop(F, 32, ground=None)
def GlassRidge(s):
    """8.67 m of the glasshouse's ridge, along x, its middle at the origin: a gilt beam, a rail of bulbs under it. Bulb."""
    mats(s); L = 26.0 / 3; s.rings([[(x, y, z) for y, z in ((-.42, .22), (-.42, -.22), (.05, -.62), (.28, -.62), (.28, .62), (.05, .62))] for x in (-L / 2, L / 2)], 'gilt', cap0=False, cap1=False, crease=20); [s.blob((x, -.52, 0), .16, 'bulb', n=6, k=4) for x in np.linspace(-L / 2 + .9, L / 2 - .9, 5)]


@prop(F, 96, n=2, ground=None)
def GlassEnd(s, i):
    """An end of the glasshouse, 53 across and 31 high, along x, the deck's edge at z 0 and the inside at -z: six tall windows, a gilt cornice, and over it a half wheel of glass; 0 has the peacock's tail in it, eleven feathers of coloured glass, 1 is clear, for what stands before it. @Lacquer; Bulb, Neon, Neon2."""
    mats(s); stains(s); W, z = 26.0 + OUT, OUT; s.box((0, .75, z), (2 * W, 2.1, .5), 'tlacq'); s.box((0, 1.84, z), (2 * W, .16, .74), 'gilt'); A = np.linspace(0, math.pi, 25); rim = lambda a, k=1.0: (W * k * math.cos(a), WALLH + RISE * k * math.sin(a))
    X = np.linspace(-W + .5, W - .5, 7)
    for k, (a, b) in enumerate(zip(X, X[1:])):
        m = (a + b) / 2; lights(s, a + .42, m - .12, 1.95, 10.2, z, k); lights(s, m + .12, b - .42, 1.95, 10.2, z, k + 1)
    for k, x in enumerate(X):
        s.rings([[(x + a * w, y, z + b) for a, b in ((-1, .2), (-1, -d), (1, -d), (1, .2))] for y, w, d in ((1.9, .40, .50), (2.3, .30, .36), (9.9, .26, .32), (10.4, .40, .50))], 'gilt', crease=20)
    s.rings([[(x, y, zz) for y, zz in ((10.35, z + .2), (10.35, z - .30), (10.7, z - .62), (11.05, z - .62), (11.2, z - .2), (11.2, z + .2))] for x in (-W, W)], 'gilt', crease=20); bulbs(s, (-W + 1.2, 10.86), (W - 1.2, 10.86), 30, z - .63, -.14)
    P = [(-W, -.3)] + [rim(a) for a in A[::-1]] + [(W, -.3)]; C = np.array([0, WALLH]); s.rings([[(x + n[0] * o, y + n[1] * o, z + d) for o, d in ((-.42, -.34), (.34, -.34), (.34, .30), (-.42, .30))] for (x, y), n in ((p, (lambda v: v / np.linalg.norm(v))(np.array([p[0] / W ** 2, max(0, p[1] - WALLH) / RISE ** 2]))) for p in P)], 'gilt', crease=20)
    [s.blob((*rim(a, .985), z - .42), .20, ('bulb', 'neon2')[k % 2], n=6, k=4) for k, a in enumerate(np.linspace(.12, math.pi - .12, 23))]; n = 12
    for k in range(1, n):                                   # spokes, and two hoops
        a = math.pi * k / n; s.tube([(*rim(a, .10), z), (*rim(a, .985), z)], .09, 'gilt', n=4)
    [s.tube([(*rim(a, q), z - .02) for a in A], w, m, n=4) for q, w, m in ((.10, .16, 'gilt'), (.40, .07, 'old'), (.72, .10, 'gilt'))]; flat_ = [rim(a, .10) for a in A[::3]]; pane(s, [(x, y, z - .02) for x, y in flat_], 'bulb')
    for k in range(n):
        a = math.pi * (k + .5) / n; e = math.pi / n / 2
        if i == 0:                                          # a feather between each two
            for q0, q1, m in ((.10, .40, 'gpea' if k % 2 else 'gleaf'), (.40, .72, 'gleaf' if k % 2 else 'gpea')):
                pane(s, [(*rim(a - e * f, q), z + .02) for q, f in ((q0, .55), (q1, .55))] + [(*rim(a + e * f, q), z + .02) for q, f in ((q1, .55), (q0, .55))], m)
            c, u, v = np.array(rim(a, .845)), 2.45, 1.7; d = np.array([math.cos(a), math.sin(a)]); t = np.array([-d[1], d[0]])
            for j, (g, m) in enumerate(((1.0, 'gpea'), (.80, 'gold_'), (.58, 'geye'), (.30, 'neon2' if k % 2 else 'neon'))):
                pane(s, [(*(c + d * u * g * math.cos(b) * (1.0 if math.cos(b) > 0 else 1.25) - d * .35 * (1 - g) + t * v * g * math.sin(b)), z + .02 - .035 * j) for b in np.arange(12) * TAU / 12], m)
        elif k % 3 == 1:                                    # a streak of shine on a pane here and there
            c = np.array(rim(a, .56)); [pane(s, [(c[0] + o, c[1] - 1.6, z + .02), (c[0] + o + b, c[1] - 1.6, z + .02), (c[0] + o + b + 1.1, c[1] + 1.6, z + .02), (c[0] + o + 1.1, c[1] + 1.6, z + .02)], 'shine') for o, b in ((-.6, .30), (0, .10))]
        else:
            pane(s, [(*rim(a - e, .72), z + .02), (*rim(a - e, .985), z + .02), (*rim(a, .985), z + .02), (*rim(a + e, .985), z + .02), (*rim(a + e, .72), z + .02), (*rim(a, .72), z + .02)], ('gplum', 'gpea', 'geye')[k % 3])
