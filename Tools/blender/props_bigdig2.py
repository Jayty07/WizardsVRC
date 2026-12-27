"""World 3's hub, part 2 (family Bigdig): the rim. A walk goes right round the shaft's lip, on the inside of a gear as wide as the town, and goblins' houses stand
shoulder to shoulder along it, each somebody's private room (its insides are props_dorm.py): a boiler, a shack of patched tin, half a tramcar, a copper kettle.

A house's own frame is its room's: the middle of its front wall's inside, on its floor, x to the right as you go in, z in from the door."""
import math

import numpy as np

from land import hole, noise, panel, reveal
from props import prop
from props_bigdig import F, TAU, LIFTS, RIM, WALK, busy, gear, horn, mats, off, pipe_rail, pt, wall_r
from props_starfall4 import DOOR, SEA
from psxkit.sculpt import bend, lerp, vec

X, FR, BK, TALL, T = 5.5, -.3, 9.3, 5.0, .3          # half a house's width, its front's and its back's faces, how high its walls go before the roof, how thick
GAPS = [(75.0, 1.75), (255.0, 1.75), (45.0, 1.05)] + [(b, 1.05) for b, *_ in LIFTS['Rim']]          # where the inside railing's open: bearing, half the width


# ------------------------------------------------------------------ the walk
@prop(F, 32, n=12, ground=None)
def RimWalk(s, i):
    """Thirty degrees of the walk round the lip, round bearing 30 i: a grating along the edge, paving, boards at the doorsteps; the great gear's teeth, girders and lamps under it, a railing with lamps on. @Grate, Pave, Deck, Plate, Plate2, Under; Glow."""
    mats(s, 20); b0, n = 30 * i - 15, 12; B = [b0 + 30 * k / n for k in range(n + 1)]; y = RIM; r0, r1 = WALK; P = lambda b, r, h=0.0: tuple(pt(b, r, y + h))
    for a, c, m in ((r0, r0 + 1.3, 'tgrate'), (r0 + 1.3, r0 + 3.9, 'tpave'), (r0 + 3.9, r0 + 6.4, 'tpave'), (r0 + 6.4, r1 + .4, 'tdeck')):
        V = [P(b, r) for b in B for r in (a, c)]; s.mesh(np.array(V), [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(n)], m, orient=False)
    for r in (r0 + 1.3, r0 + 6.4):              # the kerbs between
        s.rings([[P(b, r - .06, -.05), P(b, r - .06, .05), P(b, r + .06, .05), P(b, r + .06, -.05)] for b in B], 'tplate', closed=False, crease=20, cap0=False, cap1=False)
    s.rings([[P(b, r0 + .05, .07), P(b, r0 - .12, .07), P(b, r0 - .12, -.62), P(b, r0 + .30, -.62)] for b in B], 'tplate', crease=20, cap0=False, cap1=False)
    V = [q for b in B for q in (P(b, r0 + .30, -.62), P(b, wall_r(b, y - 1.0) + .5, -1.0))]; s.mesh(np.array(V), [(2 * k + 2, 2 * k + 3, 2 * k + 1, 2 * k) for k in range(n)], 'tunder', orient=False)
    free = lambda b, more=0.0: all(abs(math.radians(off(b, g))) * r0 > w + more for g, w in GAPS)
    for k in range(6):                          # the teeth
        b = b0 + 5 * (k + .5)
        if free(b, 1.2):
            q = lambda e, r, h: P(b + e, r, h); s.rings([[q(-1.15, r0 - .10, h), q(1.15, r0 - .10, h), q(.62, r0 - 1.15, h), q(-.62, r0 - 1.15, h)] for h in (-1.9, -.40)], ('brass', 'copper')[(k + i) % 2] if k % 3 else 'gold', crease=20)
    for k in range(3):                          # girders down to the wall, a lamp in each
        b = b0 + 10 * (k + .5); w = wall_r(b, y - 6.5); held = not busy(b, y - 7.4, y - 5.6, .4)          # (nothing to stand on over a tunnel's mouth)
        held and s.tube([P(b, r0 + .2, -.8), P(b, w + .3, -6.8)], .20, 'iron', n=4); s.tube([P(b, r0 + .2, -.85), P(b, w + .6, -.95)], .17, 'iron', n=4)
        for t in (.30, .62) if held else ():
            a = lerp(pt(b, r0 + .2, y - .8), pt(b, w + .3, y - 6.8), t); s.tube([a, (a[0], y - .95, a[2])], .09, 'rust', n=3)
        if held:                                # (and no lamp in front of its name)
            s.tube([P(b, r0 + 1.0, -1.0), P(b, r0 + 1.0, -1.7)], [.10, .34], 'iron', n=6); s.blob(P(b, r0 + 1.0, -1.78), (.30, .18, .30), 'bulb', n=7, k=4)
    run = []                                    # the railing
    for b in np.arange(b0, b0 + 30.01, .5):
        if free(b):
            run.append(b)
        if (not free(b) or b > b0 + 29.9) and len(run) > 1:
            m = max(1, int(round((run[-1] - run[0]) / 5))); pipe_rail(s, [tuple(pt(a, r0 + .12)[[0, 2]]) for a in np.linspace(run[0], run[-1], m + 1)], y + .06, gap=1.75)
        if not free(b):
            run = []
    for k in range(3):
        b = b0 + 10 * k + 5
        if free(b, .4):
            p = pt(b, r0 + .12, y); s.tube([p, p + [0, 3.0, 0]], [.09, .06], 'iron', n=6)
            c = p + pt(b, .55) + [0, 3.0, 0]; s.tube(bend([p + [0, 2.7, 0], p + [0, 3.35, 0] + pt(b, .15), c + [0, .42, 0], c + [0, .10, 0]], 5), .045, 'brass', n=5); s.tube([c + [0, .14, 0], c - [0, .10, 0]], [.07, .40], 'enam', n=8); s.blob(c - [0, .14, 0], (.26, .18, .26), 'bulb', n=8, k=4)


# ------------------------------------------------------------------ the houses
def arc(w, y0, rise, n=8):
    """The line of a vaulted top, right to left."""
    return [(w * math.cos(math.pi * k / n), y0 + rise * math.sin(math.pi * k / n)) for k in range(n + 1)]


def front(s, top, m, z=FR, inn=False):
    """A house's front wall and end wall, up to the line 'top' (right to left), with the holes every private room has: its door, and its window on the world."""
    dx, dw, dh = DOOR; wx, ww, wf, wh = SEA; D, W = hole(dx, 0, dw, dh), hole(wx, wf, ww, wh); lines = top if isinstance(top[0], list) else (top, top)
    panel(s, [(-X, 0), (X, 0)] + lines[0], [D], lambda u, v: (u, v, FR), m, (2.8, 2.6), flip=True); panel(s, [(-X, 0), (X, 0)] + lines[1], [W], lambda u, v: (u, v, BK), m, (2.8, 2.6))
    reveal(s, D, lambda u, v, w: (u, v, FR + w), T, 'ttrim', sill=False, flip=True); reveal(s, W, lambda u, v, w: (u, v, BK - w), T, 'ttrim')
    # what's behind the window for whoever's outside: lamplight, curtains and bars, facing out only (from the room you look straight through them)
    f = lambda P, mat, d: s.mesh(np.array([(wx + x, wf + y, BK - d) for x, y in P]), [tuple(range(len(P)))], mat, orient=False); h = ww / 2; f([(-h, 0), (h, 0), (h, wh), (-h, wh)], 'glass', .20)
    [f([(q * h, 0), (q * h * .70, 0), (q * h * .56, wh * .42), (q * h * .30, wh), (q * h, wh)][::-q], 'enam2', .185) for q in (-1, 1)]; [f([(x - .05, 0), (x + .05, 0), (x + .05, wh), (x - .05, wh)], 'iron', .17) for x in (-h / 3, h / 3)]; f([(-h, wh * .62), (h, wh * .62), (h, wh * .62 + .09), (-h, wh * .62 + .09)], 'iron', .165)
    [s.box((wx + q * (ww / 2 + .13), wf + wh / 2, BK + .04), (.26, wh + .4, .20), 'brass') for q in (-1, 1)]; s.box((wx, wf + wh + .13, BK + .05), (ww + .7, .26, .24), 'brass'); s.box((wx, wf - .12, BK + .12), (ww + .7, .20, .42), 'brass')


def sides(s, m, top=TALL, z0=FR, z1=BK):
    for q in (-1, 1):
        panel(s, [(z0, 0), (z1, 0), (z1, top), (z0, top)], [], lambda u, v, q=q: (q * X, v, u), m, (3.2, 2.6), flip=q > 0)


def doorway(s, hood='enam', post='brass'):
    """Round the door: posts, a hood, a caged lamp either side. (Its number's plate hangs right of it: that's kept clear.)"""
    dx, dw, dh = DOOR
    for q in (-1, 1):
        s.box((dx + q * (dw / 2 + .12), dh / 2, FR - .05), (.24, dh, .20), post); lampy(s, (dx + q * (dw / 2 + .58), 2.25, FR))
    s.box((dx, dh + .14, FR - .06), (dw + .7, .28, .26), post); s.rings([[(dx + a * 1.62, dh + .34 + b, z) for a, b in ((-1, -.10), (1, -.10), (1, .02), (.6, .42), (-.6, .42), (-1, .02))] for z in (FR, FR - 1.05)], hood, crease=20); [s.tube([(dx + q * 1.45, dh + .26, FR - .95), (dx + q * 1.45, dh - .55, FR)], .05, 'iron', n=4) for q in (-1, 1)]
    s.box((dx, .06, FR - .55), (2.3, .12, .95), 'tgrate')


def lampy(s, c, r=.17):
    """A bulb in a cage on a wall that faces -z."""
    x, y, z = c; s.box((x, y - .26, z - .05), (.26, .12, .12), 'iron'); s.tube([(x, y - .26, z - .06), (x, y - .26, z - .26), (x, y - .14, z - .26)], .035, 'iron', n=4); s.blob((x, y, z - .26), (r * .85, r, r * .85), 'bulb', n=7, k=5); [s.tube(bend([(x + r * math.sin(a), y - .13, z - .26 + r * math.cos(a)), (x + r * 1.25 * math.sin(a), y + .02, z - .26 + r * 1.25 * math.cos(a)), (x, y + r * 1.35, z - .26)], 3), .016, 'iron', n=3) for a in (0, 1.57, 3.14, 4.71)]


def lit(s, x, y, w, h, z=FR, arch=0.0, nx=2, ny=2, frame='brass'):
    """A window that's only light and bars, in a wall that faces -z."""
    P = hole(x, y, w, h, arch); s.mesh(np.array([(a, b, z - .03) for a, b in P]), [tuple(range(len(P)))[::-1]], 'glass', orient=False); s.tube([(a, b, z - .05) for a, b in P + [P[0]]], .085, frame, n=4); [s.tube([(x - w / 2 + w * k / nx, y, z - .06), (x - w / 2 + w * k / nx, y + h - arch * .3, z - .06)], .030, 'iron', n=3) for k in range(1, nx)]; [s.tube([(x - w / 2, y + (h - arch) * k / ny, z - .06), (x + w / 2, y + (h - arch) * k / ny, z - .06)], .030, 'iron', n=3) for k in range(1, ny)]


def port(s, x, y, r, z=FR, frame='brass'):
    P = [(x + r * math.cos(a), y + r * math.sin(a), z - .03) for a in np.linspace(0, TAU, 13)[:-1]]; s.mesh(np.array(P), [tuple(range(12))[::-1]], 'glass', orient=False); s.ringtube((x, y, z - .05), r, .10, frame, n=12, k=4); [s.blob((x + r * math.cos(a), y + r * math.sin(a), z - .13), .045, 'iron', n=4, k=3) for a in np.linspace(0, TAU, 7)[:-1]]; s.tube([(x - r, y, z - .05), (x + r, y, z - .05)], .03, 'iron', n=3)


def gauge(s, x, y, r, z=FR, a=40):
    s.tube([(x, y, z), (x, y, z - .12)], [r, r], 'brass', n=12); s.tube([(x, y, z - .10), (x, y, z - .14)], [r * .84, r * .84], 'cream', n=12); s.box((x + r * .3 * math.sin(math.radians(a)), y + r * .3 * math.cos(math.radians(a)), z - .15), (.035, r * .72, .02), 'enam', rot=(0, 0, -a)); [s.box((x + r * .66 * math.sin(q), y + r * .66 * math.cos(q), z - .15), (.03, r * .16, .02), 'iron', rot=(0, 0, -math.degrees(q))) for q in np.linspace(-2.2, 2.2, 7)]


def stack(s, x, z, y0, y1, r=.38, cap=True, mat='iron'):
    """A chimney pipe, not quite straight, with a hat."""
    P = bend([(x, y0, z), (x + .12, lerp(y0, y1, .4), z), (x - .10, lerp(y0, y1, .75), z + .08), (x, y1, z)], 4); s.tube(P, r, mat, n=8); [s.belt(tuple(P[k]), r + .02, r + .02, .18, .05, 'brass', n=8) for k in (1, 3)]; cap and (s.rings([s.ring((x, y1 + h, z), q, q, 8) for q, h in ((r * 1.7, .22), (r * 1.7, .30), (.05, .75))], mat, crease=20), [s.tube([(x + r * .8 * math.sin(a), y1 - .05, z + r * .8 * math.cos(a)), (x + r * 1.1 * math.sin(a), y1 + .26, z + r * 1.1 * math.cos(a))], .03, 'iron', n=3) for a in (0, 2.1, 4.2)])


def wheel(s, c, r, mat='enam', rot=(0, 0, 0)):
    """A valve's wheel, in the plane that faces -z."""
    with s.at(c, rot):
        s.ringtube((0, 0, -.16), r, r * .13, mat, n=12, k=4); [s.tube([(0, 0, -.16), (r * math.cos(a), r * math.sin(a), -.16)], r * .08, mat, n=3) for a in np.arange(5) * TAU / 5]; s.tube([(0, 0, 0), (0, 0, -.24)], r * .20, 'brass', n=6)


@prop(F, 64, n=4, ground=None)
def RimHouse(s, i):
    """A house with a private room in it: 0 a boiler lying down, 1 a shack of patched tin with a tank on its head, 2 half a tramcar, 3 a copper kettle. @Wall, Roof, Trim, Grate; Paint (its trim), Fabric (its curtains), Glow, Glass, Neon."""
    mats(s, 8)
    if i == 0:                  # ---- the boiler
        top = arc(X, TALL, 2.9, 10); front(s, top, 'twall'); sides(s, 'twall'); A = arc(X, TALL, 2.9, 10); s.rings([[(x, y, z) for x, y in A] for z in np.linspace(FR, BK, 4)], 'troof', closed=False, cap0=False, cap1=False, crease=40)
        for z in (FR, 2.9, 6.1, BK):            # hoops
            s.tube([(X + .06, 0, z)] + [(x * 1.015, y + .06, z) for x, y in A] + [(-X - .06, 0, z)], .15, 'brass', n=4)
        for z, w in ((FR, -1), (BK, 1)):        # rivets round its ends
            [s.blob((x * .93, y - .28 * (y > TALL + .3), z + w * .03), (.11, .11, .09), 'brass', n=5, k=3) for x, y in arc(X, TALL, 2.9, 14)[1:-1]]
        port(s, 0, 6.25, .72); [port(s, q * 2.35, 5.75, .36) for q in (-1, 1)]; lit(s, 2.5, 1.2, 2.2, 1.9, nx=3, ny=2); doorway(s); gauge(s, 4.55, 3.4, .52, a=-35); wheel(s, (4.55, 2.0, FR), .46)
        s.tube(bend([(4.55, 2.9, FR - .12), (4.55, 2.45, FR - .14)], 1), .07, 'copper', n=5); s.tube(bend([(-5.15, 0, FR - .30), (-5.15, 3.6, FR - .30), (-4.95, 4.2, FR - .30), (-4.2, 4.35, FR - .30), (3.2, 4.35, FR - .30), (4.2, 4.3, FR - .22), (4.55, 3.95, FR - .12)], 14), .12, 'copper', n=6); [s.box((x, 4.35, FR - .15), (.16, .34, .34), 'iron') for x in (-3.0, 0, 2.4)]
        stack(s, -2.6, 6.6, 7.0, 10.2, .46); stack(s, 2.9, 5.2, 6.8, 8.7, .26, mat='copper')
        with s.at((0, 7.85, 2.0)):              # its safety valve, and a whistle
            s.lathe([(.62, -.1), (.62, .30), (.48, .42), (.48, .95), (.60, 1.05), (.34, 1.45), (.08, 1.6)], 'brass', n=10)
        s.tube([(.95, 7.6, 1.6), (.95, 8.7, 1.6)], [.10, .07], 'gold', n=6); s.blob((.95, 8.8, 1.6), .12, 'gold', n=6, k=4)
    elif i == 1:                # ---- the shack
        hi, lo = 7.0, 5.5; tp = lambda x: hi - (hi - lo) * (x + X) / (2 * X); L0 = [(X, tp(X)), (1.8, tp(1.8)), (-X, tp(-X))]; front(s, L0, 'twall')
        for q in (-1, 1):
            panel(s, [(FR, 0), (BK, 0), (BK, tp(q * X)), (FR, tp(q * X))], [], lambda u, v, q=q: (q * X, v, u), 'twall', (3.2, 2.6), flip=q > 0)
        n = 7
        for k in range(n):                      # its roof: sheets lapped any old how
            a, b = -X - .5 + (2 * X + 1.0) * k / n, -X - .5 + (2 * X + 1.0) * (k + 1.12) / n; d = .05 * (k % 2) + .02; e0, e1 = FR - .75 - .22 * ((k * 5) % 3), BK + .35 + .2 * ((k * 7) % 3); ya, yb = tp(a) + .10 + d, tp(b) + .10 + d; s.rings([[(a, ya, z), (b, yb, z), (b, yb + .07, z), (a, ya + .07, z)] for z in (e0, e1)], 'troof', crease=15)
        for x, y, w, h, t in ((-4.4, 4.3, 1.7, 1.5, 4), (-.9, 4.6, 2.3, 1.2, -3), (2.0, 4.1, 1.8, 1.1, 5), (4.3, 1.2, 1.6, 1.9, -4), (.3, .75, 1.5, 1.3, 3)):          # patches nailed on it
            s.box((x, y, FR - .03), (w, h, .07), 'troof', rot=(0, 0, t)); [s.blob((x + a * w * .42, y + b * h * .40, FR - .08), .05, 'iron', n=4, k=3) for a in (-1, 1) for b in (-1, 1)]
        lit(s, 2.3, 1.3, 1.9, 1.7, nx=2, ny=2, frame='enam'); doorway(s, 'troof', 'enam'); s.box((2.3, 3.35, FR - .45), (2.7, .06, 1.0), 'troof', rot=(-24, 0, 3)); [s.tube([(2.3 + q * 1.2, 3.18, FR - .85), (2.3 + q * 1.2, 2.5, FR)], .04, 'iron', n=3) for q in (-1, 1)]
        # a tank on its head, on crooked legs, dripping into a bucket; a stove's pipe with two minds
        with s.at((-2.6, 6.5, 4.6)):
            [s.tube([(q * 1.1, -.4, p * 1.1), (q * .85, 1.35, p * .85)], .11, 'iron', n=4) for q in (-1, 1) for p in (-1, 1)]; s.lathe([(1.45, 1.3), (1.5, 1.45), (1.42, 3.6), (1.5, 3.75), (1.05, 4.35), (.10, 4.75)], 'enam', n=12); [s.belt((0, h, 0), 1.48, 1.48, .16, .05, 'iron', n=12) for h in (1.9, 3.1)]; s.tube([(1.2, 1.5, -.4), (1.7, 1.2, -.6), (1.7, -.1, -.6)], .08, 'copper', n=5)
        s.tube([(3.4, 5.4, 6.2), (3.4, 7.2, 6.2), (4.5, 7.8, 6.2), (4.5, 9.4, 6.2)], .30, 'rust', n=7); s.rings([s.ring((4.5, 9.4 + h, 6.2), q, q, 7) for q, h in ((.62, .10), (.62, .16), (.05, .55))], 'iron', crease=20); [s.belt(p, .32, .32, .16, .05, 'brass', n=7) for p in ((3.4, 6.6, 6.2), (4.5, 8.6, 6.2))]
        for k, (x, y, z) in enumerate(((-4.6, 7.0, 1.0), (.2, 6.45, .6))):          # a trumpet that hears who's coming, and a weather-cog
            if k:
                s.tube([(x, y, z), (x, y + 1.7, z)], .05, 'iron', n=4)
                gear(s, (x, y + 1.7, z), .62, .10, 'gold', 8)
            else:
                horn(s, bend([(x, y, z), (x, y + .9, z), (x, y + 1.3, z - .5), (x, y + 1.25, z - 1.3)], 6), [.08, .08, .10, .16, .26, .42, .62])
    elif i == 2:                # ---- the tramcar
        r = .5; R = lambda y, g=0.0: [(x, y, z) for x, z in _round(X + g, FR - g, BK + g, r + g)]
        # its front and its end are flat between the corners, so the door and the window sit true
        for lo, hi, m in ((0, 2.5, 'twall'), (2.5, TALL + .2, 'tpaper')):
            for q in (-1, 1):
                panel(s, [(FR, lo), (BK, lo), (BK, hi), (FR, hi)], [], lambda u, v, q=q: (q * X, v, u), m, (3.2, 2.6), flip=q > 0)
        dx, dw, dh = DOOR; wx, ww, wf, wh = SEA; D, W = hole(dx, 0, dw, dh), hole(wx, wf, ww, wh); front(s, [(X, TALL + .2), (-X, TALL + .2)], 'twall')
        for y, m, g in ((.55, 'brass', .10), (4.05, 'brass', .10), (TALL + .16, 'enam', .16)):          # belts of brass right round it (they stop for the door)
            for q in (-1, 1):
                s.box((q * (X + g / 2), y, (FR + BK) / 2), (g, .22, BK - FR + .2), m)
            if y > 3:
                s.box((0, y, FR - g / 2), (2 * X + .2, .22, g), m); s.box((0, y, BK + g / 2), (2 * X + .2, .22, g), m)
            else:
                s.box(((dx + dw / 2 + .24 + X) / 2, y, FR - g / 2), (X - dx - dw / 2 - .24, .22, g), m); s.box(((-X + dx - dw / 2 - .24) / 2, y, FR - g / 2), (X + dx - dw / 2 - .24, .22, g), m)
        # the roof: a bow, and a raised light along the middle of it
        A = arc(X + .35, TALL + .2, 1.05, 8); s.rings([[(x, y, z) for x, y in A] for z in (FR - .55, 2.9, 6.1, BK + .45)], 'troof', closed=False, crease=40, cap0=False, cap1=False); [s.mesh(np.array([(x, y, z) for x, y in A]), [tuple(range(9)) if w > 0 else tuple(range(9))[::-1]], 'enam', orient=False) for z, w in ((FR - .55, -1), (BK + .45, 1))]
        s.mesh(np.array([(-X - .35, TALL + .2, FR - .55), (X + .35, TALL + .2, FR - .55), (X + .35, TALL + .2, FR), (-X - .35, TALL + .2, FR)]), [(0, 1, 2, 3)], 'enam', orient=False)
        s.box((0, 6.35, 4.5), (4.4, 1.1, 8.6), 'tpaper'); s.rings([[(x * .62, y + 1.65 - .35, z) for x, y in arc(X, TALL + .4, .55, 6)] for z in (-.1, 9.1)], 'troof', crease=40)
        for q in (-1, 1):
            for k in range(5):
                with s.at((q * 2.2, 0, .9 + 1.8 * k), (0, 90 * q, 0)):
                    lit(s, 0, 6.05, 1.35, .62, 0, nx=1, ny=1)
        lit(s, 2.4, 1.15, 3.9, 2.35, nx=3, ny=1); s.box((2.4, 4.62, FR - .12), (4.6, .62, .16), 'night'); s.box((2.4, 4.62, FR - .21), (4.3, .42, .02), 'bulb'); doorway(s)          # its window, and the blind that says where it's going
        with s.at((-2.9, 4.72, FR - .30)):      # the headlamp
            s.tube([(0, 0, .3), (0, 0, -.22)], [.34, .44], 'brass', n=10); s.blob((0, 0, -.22), (.36, .36, .16), 'bulb', n=10, k=4)
        for q in (-1, 1):                       # wheels, half sunk in the boards, and a bumper that still means it
            for z in (1.6, 7.4):
                with s.at((q * (X + .10), .35, z), (0, 90, 0)):
                    s.tube([(0, 0, -.10), (0, 0, .10)], [.75, .75], 'iron', n=12); s.tube([(0, 0, -.14), (0, 0, .14)], [.30, .30], 'enam', n=8)
        s.box((2.4, .30, FR - .30), (4.6, .30, .22), 'iron'); [s.tube([(x, .30, FR), (x, .30, FR - .55)], .15, 'steel', n=7) for x in (.9, 3.9)]; [s.tube([(x, .30, FR - .52), (x, .30, FR - .60)], .30, 'steel', n=10) for x in (.9, 3.9)]
        s.tube([(0, 6.9, 5.6), (0, 7.4, 5.6)], .16, 'iron', n=6); s.tube([(0, 7.4, 5.6), (0, 9.2, 1.4)], [.09, .05], 'iron', n=5); s.tube([(-.9, 9.2, 1.4), (.9, 9.2, 1.4)], .06, 'copper', n=5); stack(s, 1.4, 7.6, 6.8, 8.5, .24)
    else:                       # ---- the kettle
        front(s, [(X, TALL), (-X, TALL)], 'twall'); sides(s, 'twall'); zc, hz = (FR + BK) / 2, (BK - FR) / 2; n = 24; se = lambda g, h, p: [(x, h, z) for x, z in _super(X * g, hz * g, zc, p, n)]
        s.rings([se(1.0, TALL - .02, 40), se(1.075, TALL + .10, 14), se(1.075, TALL + .42, 12), se(1.02, TALL + .50, 12)], 'brass', crease=20, cap0=False, cap1=False)
        s.rings([se(1.02, TALL + .48, 12), se(1.0, TALL + 1.5, 5), se(.88, TALL + 2.7, 3.2), se(.66, TALL + 3.7, 2.5), se(.44, TALL + 4.25, 2.1)], 'troof', crease=60, cap0=False, cap1=False); s.rings([se(.46, TALL + 4.2, 2), se(.49, TALL + 4.34, 2), se(.46, TALL + 4.5, 2), se(.34, TALL + 4.85, 2), se(.10, TALL + 5.15, 2)], 'brass', crease=30); s.blob((0, TALL + 5.5, zc), (.52, .46, .52), 'enam', n=10, k=6)
        horn(s, bend([(X * .82, TALL + 1.5, zc - 1.6), (X + .9, TALL + 2.0, zc - 2.6), (X + .8, TALL + 3.4, zc - 4.0), (X + 1.1, TALL + 4.3, zc - 5.0)], 8), [.95, .80, .68, .59, .52, .46, .42, .45, .52], 'copper'); s.ringtube((X + 1.1, TALL + 4.3, zc - 5.0), .50, .09, 'brass', n=10, k=4, rot=(-45, 0, 0))          # its spout leans over next door
        s.tube(bend([(-X * .62, TALL + 3.0, zc), (-X * .70, TALL + 5.2, zc), (0, TALL + 7.0, zc), (X * .70, TALL + 5.2, zc), (X * .62, TALL + 3.0, zc)], 12), .24, 'iron', n=6); s.tube(bend([(-1.5, TALL + 6.66, zc), (0, TALL + 7.0, zc), (1.5, TALL + 6.66, zc)], 4), .38, 'walnut', n=8)
        for a in (-1, 1):
            port(s, a * 2.6, TALL + 1.62, .40, FR + .02)
        port(s, 0, TALL + 1.75, .62, FR + .01); lit(s, 2.4, 1.2, 2.1, 2.2, arch=.9, nx=2, ny=2); doorway(s, 'copper'); [s.blob((x, .55, FR - .02), (.13, .13, .10), 'brass', n=5, k=3) for x in (-5.1, -.9, .2, 4.6, 5.2)]; gauge(s, 4.55, 3.7, .46, a=60)
        for q in (-1, 1):                       # feet
            [s.blob((q * (X + .22), .15, z), (.46, .42, .50), 'brass', n=8, k=4) for z in (FR + .2, BK - .2)]


def _round(x, z0, z1, r, n=3):
    out = []
    for cx, cz, a in ((x - r, z0 + r, 270), (x - r, z1 - r, 0), (-x + r, z1 - r, 90), (-x + r, z0 + r, 180)):
        out += [(cx + r * math.cos(math.radians(a + 90 * k / n)), cz + r * math.sin(math.radians(a + 90 * k / n))) for k in range(n + 1)]
    return out


def _super(x, z, zc, p, n):
    out = []
    for k in range(n):
        a = TAU * (k + .5) / n; c, q = math.cos(a), math.sin(a); f = (abs(c) ** p + abs(q) ** p) ** (-1 / p); out.append((x * c * f, zc + z * q * f))
    return out[::-1]


@prop(F, 64, n=4, ground=None)
def RimGap(s, i):
    """What stops the wind between two houses, wedge-shaped, its front at z 0: 0 pipes that go up and over, 1 a tin gate that's nailed shut, 2 shelves of lamp-moss in jars, 3 a rain butt and a ladder. @Roof, Wall; Paint, Glow, Cap."""
    mats(s, 8); s.rings([[(-w, 0, z), (w, 0, z), (w, h, z), (-w, h, z)] for z, w, h in ((.55, 1.0, 4.4), (.75, 1.0, 4.4))], 'troof', crease=20)
    if i == 0:
        for k, (x, r, m) in enumerate(((-.52, .20, 'copper'), (-.08, .16, 'brass'), (.36, .22, 'verdi'))):
            s.tube(bend([(x, 0, .28), (x, 3.6, .28), (x, 5.2, .5), (x + .5, 6.0, 1.4), (x + 1.2, 6.1, 3.0)], 8), r, m, n=7); [s.belt((x, y, .28), r + .03, r + .03, .16, .05, 'iron', n=7) for y in (.7, 2.6)]
        wheel(s, (-.08, 1.5, .14), .30); gauge(s, .36, 2.2, .24, .08)
    elif i == 1:
        s.box((0, 1.35, .44), (1.36, 2.7, .10), 'enam'); [s.box((0, y, .36), (1.5, .20, .08), 'plank', rot=(0, 0, a)) for y, a in ((.9, 14), (1.9, -11))]; s.blob((.45, 1.35, .34), .08, 'brass', n=6, k=4); lampy(s, (0, 3.3, .55), .20)
    elif i == 2:
        for y in (.45, 1.35, 2.25):
            s.box((0, y, .32), (1.5, .08, .46), 'plank'); r = np.random.default_rng(int(y * 10))
            for k in range(4):
                x = -.54 + .36 * k; h = r.uniform(.26, .5); s.tube([(x, y + .04, .30), (x, y + .04 + h, .30)], .125, ('bulb', 'neon', 'neon2', 'bulb')[(k + int(y)) % 4], n=7); s.tube([(x, y + .04 + h, .30), (x, y + .12 + h, .30)], .10, 'brass', n=6)
    else:
        with s.at((-.18, 0, .10)):
            s.lathe([(.42, 0), (.50, .55), (.44, 1.15)], 'enam', n=10); [s.belt((0, y, 0), .48, .48, .08, .03, 'iron', n=10) for y in (.25, .9)]; s.tube([(0, 1.14, 0), (0, 1.18, 0)], .40, 'neon', n=10)
        s.tube([(-.18, 1.5, .30), (-.18, 4.4, .42)], .08, 'copper', n=5); [s.tube([(x, 0, .05), (x, 4.6, .50)], .05, 'iron', n=4) for x in (.42, .86)]; [s.tube([(.42, .5 + .5 * k, .10 + .049 * k), (.86, .5 + .5 * k, .10 + .049 * k)], .035, 'brass', n=4) for k in range(8)]


@prop(F, 64, n=4, ground=None)
def Billboard(s, i):
    """A great lit board on girders, 9 m wide, its foot at y 0, facing -z: what it says is the game's to write. The frame's different every time: 0 chasing bulbs, 1 cogs, 2 an arrow, 3 a sunburst of neon. Paint, Neon, Neon2, Glow, Fabric."""
    mats(s, 99); [(s.tube([(x, 0, .5), (x, 6.0, .3)], .16, 'iron', n=5), s.tube([(x, 0, 2.2), (x, 4.6, .4)], .11, 'rust', n=4)) for x in (-3.4, 0, 3.4)]; [s.tube([(-3.4, y, .45), (3.4, y, .45)], .09, 'rust', n=4) for y in (.9,)]
    s.box((0, 4.1, 0), (9.0, 3.9, .24), 'enam'); s.box((0, 4.1, -.10), (8.5, 3.4, .12), 'night'); [s.box((q * 4.5, 4.1, -.06), (.24, 4.1, .34), 'brass') for q in (-1, 1)]; [s.box((0, 4.1 + q * 2.0, -.06), (9.2, .24, .34), 'brass') for q in (-1, 1)]
    if i == 0:
        for k in range(26):
            u = k / 26 * 25.8; x, y = (u - 4.5, 6.1) if u < 9 else (4.5, 6.1 - (u - 9)) if u < 13 else (4.5 - (u - 13), 2.1) if u < 22 else (-4.5, 2.1 + (u - 22)); s.blob((x, y, -.28), .13, 'bulb', n=6, k=4)
    elif i == 1:
        for x, y, r, m in ((-4.4, 6.0, 1.15, 'brass'), (-3.0, 7.0, .75, 'copper'), (4.5, 2.4, .95, 'gold'), (4.6, 6.2, .8, 'brass')):
            gear(s, (x, y, -.32), r, .2, m, 10, spokes=5)
    elif i == 2:
        s.tube(bend([(-4.9, 1.0, -.2), (-5.6, 4.2, -.2), (-4.2, 7.2, -.2), (0, 7.6, -.2), (2.9, 7.3, -.2)], 10), .11, 'neon2', n=5); [s.tube([(3.0, 7.28, -.2), (2.1, 7.28 + q * .72, -.2)], .11, 'neon2', n=5) for q in (-1, 1)]
    else:
        [s.tube([(1.5 * math.cos(a), 6.25 + 1.0 * math.sin(a), -.1), ((3.0 if k % 2 else 2.4) * math.cos(a), 6.25 + (2.4 if k % 2 else 1.8) * math.sin(a), -.1)], .09, ('neon', 'neon2')[k % 2], n=4) for k, a in enumerate(np.linspace(.12, math.pi - .12, 11))]
    [(s.tube([(x, 6.1, -.1), (x, 6.55, -.7)], .04, 'iron', n=4), s.tube([(x, 6.62, -.66), (x, 6.42, -.86)], [.06, .24], 'iron', n=6)) for x in (-2.6, 0, 2.6)] if i != 3 else None


@prop(F, 32, ground=None)
def RingRail(s):
    """A twelfth of the rail the ring tram hangs from, middle of its arc on +z, in the hub's own place: the rail, and hangers up to the rim's girders."""
    from props_bigdig import RINGRAIL
    mats(s, 99); r, y = RINGRAIL; B = np.linspace(-15, 15, 7); s.rings([[tuple(pt(b, r + a, y + h)) for a, h in ((-.10, 0), (.10, 0), (.05, .10), (.05, .30), (.16, .42), (-.16, .42), (-.05, .30), (-.05, .10))] for b in B], 'steel', crease=20, cap0=False, cap1=False)
    for b in (-10, 0, 10):
        s.tube([pt(b, r, y + .40), pt(b, r + .3, y + 1.3), pt(b, WALK[0] + .4, RIM - .9)], .11, 'iron', n=4); s.tube([pt(b, r + .2, y + 1.1), pt(b, 62.4, y + .8)], .08, 'rust', n=3); s.box(tuple(pt(b, r, y + .48)), (.5, .16, .8), 'brass', rot=(0, b, 0))


@prop(F, 64, ground=None)
def RingTram(s):
    """The car that goes round it, hung from its wheels (the rail's foot at y 0), +x the way it goes. Paint, Fabric, Glow, Glass."""
    mats(s, 99)
    for x in (-1.5, 1.5):
        s.box((x, .12, 0), (.9, .22, .62), 'iron'); [s.tube([(x + d, .30, q * .20), (x + d, .30, q * .34)], .20, 'brass', n=8) for d in (-.3, .3) for q in (-1, 1)]; s.box((x, -.22, 0), (.16, .5, .16), 'iron')
    prof = [(0, -.42), (.52, -.50), (.66, -.72), (.68, -1.35), (.60, -1.95), (.40, -2.12), (-.40, -2.12), (-.60, -1.95), (-.68, -1.35), (-.66, -.72), (-.52, -.50)]
    s.rings([[(x, (y + 1.3) * k - 1.3, z * k) for z, y in prof] for x, k in ((-2.75, .55), (-2.45, .86), (-1.9, 1.0), (1.9, 1.0), (2.45, .86), (2.75, .55))], 'enam', crease=40)
    for q in (-1, 1):
        for x in (-1.44, -.48, .48, 1.44):
            s.box((x, -1.02, q * .675), (.80, .56, .05), 'bulb'); s.ringtube((x, -1.02, q * .70), .40, .05, 'brass', n=8, k=3, sy=.72)
        s.box((0, -1.55, q * .672), (4.4, .14, .06), 'brass'); s.box((0, -1.78, q * .64), (4.0, .16, .06), 'enam2')
        s.blob((q * 2.72, -1.35, 0), (.12, .20, .20), 'bulb', n=8, k=4)
    s.tube([(-2.6, -.40, 0), (2.6, -.40, 0)], .06, 'brass', n=4)


# ------------------------------------------------------------------ the lifts
@prop(F, 64, ground=None)
def Lift(s):
    """A birdcage of a lift, its floor at y 0, open to -z: brass bars, a cog on its head with the chain through it, a lamp inside. 2 across. Paint, Glow."""
    mats(s, 99); s.tube([(0, -.22, 0), (0, 0, 0)], [.72, 1.0], 'rust', n=12); s.tube([(0, 0, 0), (0, .02, 0)], [1.0, 1.0], 'plank', n=12); [s.box((x, .025, 0), (.03, .012, 1.7), 'walnuty') for x in np.linspace(-.6, .6, 5)]; s.ringtube((0, .03, 0), 1.0, .06, 'brass', n=16, k=4, rot=(90, 0, 0)); s.lathe([(.72, -.22), (.30, -.6), (.10, -.72)], 'iron', n=10)
    for k in range(16):
        a = TAU * k / 16
        if abs(((math.degrees(a) - 180 + 180) % 360) - 180) > 42:          # (the way in)
            c, q = math.sin(a), math.cos(a); s.tube(bend([(c, .02, q), (c, 2.0, q), (c * .86, 2.55, q * .86), (c * .30, 3.0, q * .30)], 5), .030, 'brass', n=4)
    for y in (.95, 2.0):
        s.ringtube((0, y, 0), 1.0, .045, 'brass', n=14, k=4, rot=(90, 132, 0), arc=276)
    [s.tube(bend([(q * .70, .02, -.72), (q * .70, 2.0, -.72), (q * .60, 2.55, -.62), (q * .2, 3.0, -.2)], 5), .055, 'enam', n=5) for q in (-1, 1)]
    s.lathe([(.34, 2.95), (.40, 3.05), (.16, 3.25), (.16, 3.4)], 'enam', n=10); s.blob((0, 2.62, 0), (.17, .20, .17), 'bulb', n=8, k=5); s.tube([(0, 3.0, 0), (0, 2.78, 0)], .04, 'iron', n=4)
    gear(s, (0, 3.75, 0), .42, .14, 'gold', 9)
    [s.box((0, 3.6, q * .16), (.24, .7, .06), 'iron') for q in (-1, 1)]


@prop(F, 64, n=2, ground=None)
def LiftGate(s, i):
    """Where a lift comes in: 0 at its foot, a ring of railing round it with its way in at -z; 1 at its head, posts and a bell where you step off (towards -z), over the walk's edge. Paint, Glow."""
    mats(s, 99)
    if i == 0:
        A = [math.radians(a) for a in range(-140, 141, 20)]; [s.tube([(1.42 * math.sin(a), 0, 1.42 * math.cos(a)), (1.42 * math.sin(a), 1.12, 1.42 * math.cos(a))], .045, 'iron', n=4) for a in A]
        for h, r in ((1.08, .06), (.55, .035)):
            s.tube([(1.42 * math.sin(a), h, 1.42 * math.cos(a)) for a in A], r, 'brass', n=5)
        s.tube([(0, .0, 0), (0, .06, 0)], [1.34, 1.34], 'tplate', n=14)
    for q in (-1, 1):
        x, z = (q * 1.0, -1.22) if i == 0 else (q * 1.12, -1.30); s.tube([(x, 0, z), (x, 2.9, z)], .10, 'enam', n=6); s.blob((x, 3.08, z), (.19, .22, .19), 'bulb', n=8, k=5); s.tube([(x, 2.86, z), (x, 2.95, z)], .17, 'brass', n=8)
    z = -1.22 if i == 0 else -1.30; w = 1.0 if i == 0 else 1.12; s.tube(bend([(-w, 2.55, z), (0, 3.05, z), (w, 2.55, z)], 6), .07, 'brass', n=5); s.box((0, 2.78, z - .02), (1.3, .36, .10), 'enam')
    if i == 1:
        s.box((0, -.075, -1.485), (2.6, .16, 1.63), 'tgrate')       # its step, from the lift's edge onto the walk


# ------------------------------------------------------------------ what keeps the crown's nest up, and the way there
def nest_stair():
    """The scaffold from the crown up to the nest: flights of (x, z, y), in its own frame: x along it, -z out; the crown's floor at 0. Each flight a floor of its own."""
    from floors import Floor, rect
    f = Floor(rect(-1, 1, -1, 1)); f.base = False; h, w = 13.0 / 6, 1.25
    for k in range(6):
        q = 1 if k % 2 == 0 else -1; z = .68 if k % 2 == 0 else -.68; f.flight((-q * 1.85, z), (q * 1.85, z), w, h * k, h * (k + 1), 'tgrate', 'tplate', rail=(0, 1) if k % 2 == 0 else (0, 1)); y = h * (k + 1)
        f.deck(y, rect(q * 1.85, q * 3.15, -1.32, 1.32) if q > 0 else rect(-3.15, -1.85, -1.32, 1.32), .12, 'tgrate', 'tunder', 'tplate')
    return f


@prop(F, 32, ground=None)
def NestStair(s):
    """That scaffold: six flights in a frame of poles, 13 m up, lamps on every landing. @Grate, Plate, Under; Glow, Paint."""
    mats(s, 12); f = nest_stair(); f.build(s); h = 13.0 / 6; P = [(x, z) for x in (-3.15, 0, 3.15) for z in (-1.40, 1.40)]
    for x, z in P:
        s.tube([(x, -.02, z), (x, 14.2 if x else 13.0, z)], .09, 'iron', n=5)
    for k in range(6):
        y = h * (k + 1); q = 1 if k % 2 == 0 else -1; [s.tube([(-3.15, y - .12, z), (3.15, y - .12, z)], .055, 'rust', n=4) for z in (-1.40, 1.40)]; x = q * 3.15
        for a, b in (((x, -1.36), (x, 1.36)), ((x, 1.36), (q * 1.9, 1.36)), ((x, -1.36), (q * 1.9, -1.36))):
            if k == 5 and a[1] < 0 and b[0] != x or k == 5 and False:
                continue
            [s.tube([(a[0], y + g, a[1]), (b[0], y + g, b[1])], .045, 'brass', n=4) for g in (1.0, .5)]
        s.tube([(x, y + 1.7, -1.4), (x - q * .4, y + 1.95, -1.1)], .03, 'iron', n=3); s.blob((x - q * .45, y + 1.86, -1.05), (.14, .16, .14), 'bulb', n=7, k=4)
        s.tube([(-3.15 * q, y - h, 1.40), (3.15 * q, y, 1.40)], .045, 'rust', n=3)
