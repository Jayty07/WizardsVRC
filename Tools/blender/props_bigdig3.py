"""World 3's hub, part 3 (family Bigdig): the buildings on the cogs. Goblins build shops out of what they sell: a sewing machine, a valve, a ring, a still.
Each is modelled in its room's own frame (rooms_bigdig.py has their floors): the middle of its front, on its floor, x to the right as you go in, z in from the door;
the round ones, the hotel and the library, round their own middle."""
import math

import numpy as np

from land import hole, noise, panel, reveal
from props import prop
from props_bigdig import BOILER, F, HOTEL, TAU, gear, helix, lattice, mats, pipe_rail, pt, ring_pts
from props_bigdig2 import arc, gauge, lampy, lit, port, stack, wheel
from rooms_bigdig import FLOORS
from psxkit.sculpt import bend, curve, lerp, vec
from walls import Hole, along, beams, box_in, house, wall, win

KW = dict(frame='brass', trim='ttrim', skirt='brass')
LOBBY_DOORS = ((135.0, 5.0, 4.6), (255.0, 3.2, 3.2))          # the hotel's ways in: bearing, how wide, how high
BOOK_DOORS = ((112.5, 2.8, 3.2), (292.5, 2.8, 3.4))          # the library's


def gap(u, w, h, arch=0.0, **k):
    return Hole('gap', u, 0, w, h, arch, **{**dict(b=.20), **k})


def big(u, v, w, h, **k):
    return Hole('big', u, v, w, h, 0, **{**dict(b=.14), **k})


def rnd(R, n, a0=0.0):
    """A round house's outline, clockwise from above: its k-th side's middle at bearing a0 + 360 (k + 1/2) / n."""
    return [(R * math.sin(math.radians(a0) + TAU * k / n), R * math.cos(math.radians(a0) + TAU * k / n)) for k in range(n)]


def turn(n, t=.22):
    """How far short of its corners a wall's inside stops, in a house of n equal sides (so that it meets its neighbour's)."""
    e = t * math.tan(math.pi / n) - .004; return e, e


def lid(s, outline, y, mat, up=True):
    """A flat top or a ceiling."""
    panel(s, [tuple(p) for p in outline][::-1], [], lambda u, v: (u, y, v), mat, (3.0, 3.0), flip=up)


def lining(s, R, mat, to, closed=False, crease=50):
    """A skin over rings of points that's seen from inside: every face of it looks towards to(its middle)."""
    R = np.array(R, float); k, n = R.shape[:2]; V = R.reshape(-1, 3); f = []
    for i in range(k - 1):
        for j in range(n if closed else n - 1):
            q = (i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j); c = V[list(q)].mean(0); f.append(q if np.dot(np.cross(V[q[2]] - V[q[0]], V[q[3]] - V[q[1]]), np.array(to(c), float) - c) > 0 else q[::-1])
    s.mesh(V, f, mat, orient=False, crease=crease)


def cornice(s, outline, y, mat='brass', out=.18, h=.36, closed=True):
    """A moulding round the top of a house."""
    c = np.mean(outline, axis=0); P = [np.array(p) + (np.array(p) - c) / np.linalg.norm(np.array(p) - c) * out for p in outline]; Q = [np.array(p) - (np.array(p) - c) / np.linalg.norm(np.array(p) - c) * .10 for p in outline]
    s.rings([[(*p[:1], y + a, p[1]) for p in L] for L, a in ((Q, -h * .6), (P, -h * .3), (P, h * .4), (Q, h * .6))], mat, cap0=False, cap1=False, crease=25)


def rivets(s, pts, r=.09, mat='brass'):
    [s.blob(p, r, mat, n=5, k=3) for p in pts]


# ------------------------------------------------------------------ what you walk on, on every cog and in every room (rooms_bigdig.py)
def _floor(name, plan):
    def make(s):
        mats(s, 99); plan.build(s)
    make.__name__ = 'Floor' + name; make.salt = repr(plan); prop(F, 32, ground=None)(make)


for _n, _p in FLOORS.items():
    _floor(_n, _p)


# ------------------------------------------------------------------ the four shops on the square
def box_shop(s, w, d, h, front, side=(), back=(), **k):
    """Four walls, a ceiling, a roof with a rim round it."""
    O = [(-w, 0), (-w, d), (w, d), (w, 0)]; house(s, O, h, holes={0: list(side), 1: list(back), 2: [Hole(q.kind, d - q.u, q.v, q.w, q.h, q.arch, **q.kw) for q in side], 3: list(front)}, **{**KW, **k}); lid(s, [(-w + .2, .2), (-w + .2, d - .2), (w - .2, d - .2), (w - .2, .2)], h - .06, 'tceil', up=False); lid(s, O, h, 'troof'); cornice(s, O, h + .16, h=.5, out=.16); return O


@prop(F, 64, ground=None)
def ShopOutfitters(s):
    """Gearwright's Outfitters: a sewing machine the size of a house, with a house under it. @Wall, Paper, Ceil, Roof, Trim; Paint, Fabric, Glow."""
    mats(s, 8); w, d, h = 5.4, 10.0, 6.5; F_ = lambda x: w - x
    box_shop(s, w, d, h, [gap(F_(0), 2.6, 3.3, .7), big(F_(-3.3), .7, 2.9, 2.7), big(F_(3.3), .7, 2.9, 2.7), win(F_(-3.3), 4.4, 1.6, 1.2, kind='win'), win(F_(3.3), 4.4, 1.6, 1.2, kind='win')], [win(3.0, 1.2, 1.7, 2.0, .6), win(6.6, 1.2, 1.7, 2.0, .6), win(8.0, 4.4, 1.4, 1.2)])
    s.rings([[(q * a, y, z) for q in (1,) for a, y, z in ((-2.2, 3.75, 0), (2.2, 3.75, 0), (2.5, 3.55, -1.3), (-2.5, 3.55, -1.3))]] + [[(a, y + .12, z) for a, y, z in ((-2.2, 3.75, 0), (2.2, 3.75, 0), (2.5, 3.55, -1.3), (-2.5, 3.55, -1.3))]], 'enam2', crease=20); [s.tube([(q * 2.3, 3.6, -1.2), (q * 2.1, 2.7, -.02)], .05, 'iron', n=4) for q in (-1, 1)]
    # the machine: its bed, its arm, the wheel at its end, a reel of thread on top
    y = h + .3; s.box((0, y + .22, 4.2), (9.6, .5, 4.4), 'enam', bevel=.14); s.box((0, y + .50, 4.2), (8.8, .10, 3.6), 'steel')
    A = [((3.4, y + .4, 4.2), 1.35, 1.25), ((3.45, y + 1.8, 4.2), 1.0, 1.0), ((3.3, y + 3.3, 4.2), 1.0, 1.0)]; s.rings([[(c[0] + a * p, c[1], c[2] + b * q) for a, b in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6))] for c, p, q in A], 'enam', crease=40)
    s.rings([[(x, y + 3.75 + a * p, 4.2 + b * q) for a, b in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6))] for x, p, q in ((4.4, .70, .75), (4.1, .95, 1.0), (1.4, .80, .85), (-1.8, .72, .80), (-2.4, .85, .95), (-3.9, .85, .95), (-4.2, .60, .70))], 'enam', crease=40)
    s.box((-3.15, y + 2.55, 4.2), (1.3, 1.5, 1.4), 'enam', bevel=.12); s.tube([(-3.15, y + 1.9, 4.2), (-3.15, y + 1.5, 4.2)], [.30, .22], 'steel', n=8); s.box((-3.15, y + .66, 3.7), (.8, .12, 1.3), 'steel')
    for q in (-1, 1):                           # its name in gold leaf, near enough: scrolls and a badge
        z = 4.2 + q * .87; s.tube(bend([(-1.4, y + 3.6, z), (-.8, y + 4.0, z), (-.2, y + 3.5, z), (.5, y + 4.0, z), (1.2, y + 3.6, z)], 10), .05, 'gold', n=4); s.blob((3.35, y + 2.2, 4.2 + q * 1.02), (.42, .42, .08), 'gold', n=10, k=3)
    with s.at((4.75, y + 3.75, 4.2), (0, 90, 0)):
        s.ringtube((0, 0, 0), 1.45, .20, 'steel', n=16, k=5); [s.box((.72 * math.cos(a), .72 * math.sin(a), 0), (1.3, .20, .16), 'steel', rot=(0, 0, math.degrees(a))) for a in np.arange(4) * TAU / 4]; s.tube([(0, 0, -.5), (0, 0, .25)], .36, 'brass', n=8); s.tube([(.95, .5, .1), (.95, .5, .75)], .11, 'walnut', n=6)
    with s.at((1.6, y + 4.55, 4.2)):
        s.tube([(0, -.1, 0), (0, .15, 0)], .95, 'plank', n=12); s.lathe([(.70, .15), (.80, .5), (.80, 1.5), (.70, 1.85)], 'cloth', n=12); s.tube([(0, 1.85, 0), (0, 2.1, 0)], .95, 'plank', n=12); s.tube([(0, 2.1, 0), (0, 2.6, 0)], .10, 'steel', n=5)
    s.tube(bend([(.8, y + 5.6, 4.2), (-1.0, y + 5.6, 4.1), (-2.4, y + 4.9, 3.6), (-3.15, y + 3.0, 3.35), (-3.15, y + 1.4, 3.9)], 9), .035, 'cloth', n=4)
    for k, (x, z, r, hh) in enumerate(((3.9, 8.6, .55, 1.1), (2.6, 9.0, .42, .85), (-3.9, 8.7, .62, 1.2))):          # thimbles and spare reels at the back
        with s.at((x, h, z)):
            s.lathe([(r * 1.1, 0), (r, .1), (r * .82, hh), (r * .5, hh * 1.2), (.05, hh * 1.28)], ('steel', 'gold', 'steel')[k], n=10)


@prop(F, 64, ground=None)
def ShopWands(s):
    """Sparkwick Wands: a wireless valve on a brick base; its filament does the lighting. Round, 10 across. @Brick (as Wall), Paper, Ceil, Trim; Paint, Neon, Glow."""
    mats(s, 8); R, n, h = 5.35, 14, 6.5; O = [(x, z + 5.0) for x, z in rnd(R, n)]; side = 2 * R * math.sin(math.pi / n); fr = n // 2          # (its front: the side whose middle is due south)
    O = [(x, z + 5.0) for x, z in rnd(R, n, 180 / n)]; k0 = [k for k in range(n) if abs((O[k][0] + O[(k + 1) % n][0]) / 2) < .1 and O[k][1] < 5][0]
    H = {k0: [gap(side / 2, 1.9, 3.1, .7, b=.16)]}
    for j in (1, 2, 3, 4):
        for q in (-1, 1):
            H[(k0 + q * j) % n] = [win(side / 2, 1.0 if j != 3 else 1.3, 1.25, 2.1, .6)] if j != 4 else []
    house(s, O, h, holes=H, ends=turn(n), **KW); lid(s, [(x * .97, 5 + (z - 5) * .97) for x, z in O], h - .06, 'tceil', up=False); lid(s, O, h, 'troof'); cornice(s, O, h + .1, h=.6, out=.22)
    with s.at((0, 0, 5.0)):
        s.lathe([(5.0, h + .1), (5.1, h + .8), (4.7, h + 1.1), (4.5, h + 1.0)], 'enam', n=n, cap0=False, cap1=False); s.lathe([(4.6, h + 1.0), (.4, h + 1.15)], 'tplate', n=n, cap0=False)
        G = lambda t: (curve([(0, 4.5), (.22, 5.15), (.5, 4.7), (.75, 3.0), (.92, 1.3), (1, .5)], t), h + 1.0 + 7.4 * t)          # the glass, drawn only by its light: hoops and ribs
        for a in np.arange(10) * TAU / 10:
            s.tube([(r * math.sin(a), y, r * math.cos(a)) for r, y in (G(t) for t in np.linspace(0, 1, 9))], .075, 'brass', n=4)
        for t in (.22, .5, .75):
            r, y = G(t); s.ringtube((0, y, 0), r, .07, 'brass', n=20, k=4, rot=(90, 0, 0))
        s.lathe([(.55, h + 8.3), (.62, h + 8.6), (.30, h + 9.2), (.10, h + 9.9)], 'enam', n=8)
        for q in (-1, 1):                       # the posts, the plates and what glows between them
            s.tube([(q * 1.7, h + 1.0, 0), (q * 1.7, h + 5.6, 0)], .13, 'steel', n=6); s.box((q * 2.25, h + 3.4, 0), (.10, 3.0, 1.7), 'steel')
        P = [(1.0 * math.cos(k * TAU / 8), h + 1.9 + .11 * k, 1.0 * math.sin(k * TAU / 8)) for k in range(33)]; s.tube([(1.0, h + 1.1, 0)] + P + [(1.0, h + 6.0, 0)], .11, 'neon', n=5); s.tube([(-1.7, h + 5.6, 0), (0, h + 6.2, 0), (1.7, h + 5.6, 0)], .10, 'steel', n=5)
        s.blob((0, h + 3.6, 0), (.34, 1.5, .34), 'neon2', n=8, k=6)
    s.rings([[(a, y, z) for a, y, z in ((-1.5, 3.62 + e, -.30), (1.5, 3.62 + e, -.30), (1.7, 3.42 + e, -1.3), (-1.7, 3.42 + e, -1.3))] for e in (0, .10)], 'enam', crease=20)
    for a in np.arange(n) * 360 / n:            # its pins, down in the paving
        p = pt(a + 180 / n, R + .16); s.tube([(p[0], -.1, p[2] + 5), (p[0], h, p[2] + 5)], .11, 'brass', n=5) if abs(p[0]) > 1.4 or p[2] > 0 else s.tube([(p[0], 3.3, p[2] + 5), (p[0], h, p[2] + 5)], .11, 'brass', n=5)


@prop(F, 64, ground=None)
def ShopGlitter(s):
    """Glitter & Gold: a strongbox that's wearing a ring: claws at its corners, and a stone in them. Eight-sided. @Wall, Paper, Ceil, Trim; Paint, Crystal, Glow."""
    mats(s, 8); w, c, d, h = 5.4, 1.95, 10.0, 6.4; O = [(-w, 0), (-w, d - c), (-w + c, d), (w - c, d), (w, d - c), (w, 0)]; L = d - c
    house(s, O, h, holes={0: [win(2.4, 1.4, 1.2, 1.2), win(5.4, 1.4, 1.2, 1.2)], 4: [win(L - 2.4, 1.4, 1.2, 1.2), win(L - 5.4, 1.4, 1.2, 1.2)], 5: [gap(w, 2.6, 3.4, 1.3), big(w - 3.4, .9, 2.4, 2.2), big(w + 3.4, .9, 2.4, 2.2)]}, ends=turn(8), **KW); lid(s, [(x * .96, .2 + z * .96) for x, z in O], h - .06, 'tceil', up=False); lid(s, O, h, 'troof'); cornice(s, O, h + .1, h=.7, out=.26)
    for x, z in O:                              # corners thick enough to mean it
        s.box((x * 1.005, h / 2, z), (.62, h, .62), 'tplate2', bevel=.06); rivets(s, [(x * 1.005 + e * .16, y, z - .32) for y in np.arange(.6, h, 1.1) for e in (-1, 1)] if z < 1 else [])
    y = h + .5; m = d / 2
    with s.at((0, y, m)):
        s.lathe([(4.3, -.2), (4.4, .25), (3.7, .45), (3.4, .25)], 'gold', n=20, cap0=False, cap1=False); s.lathe([(3.5, .2), (.2, .3)], 'tplate', n=20, cap0=False)
        with s.at((0, 0, 0), (0, 22.5, 0), crease=5):          # the stone: a brilliant, near enough
            s.lathe([(.05, .5), (2.5, 3.0), (3.7, 4.6), (3.7, 5.0), (2.7, 6.2), (2.2, 6.4)], 'crystal', n=8)
        for a in np.arange(6) * TAU / 6 + .26:
            u = vec(math.sin(a), 0, math.cos(a)); s.tube(bend([u * 3.2 + [0, .2, 0], u * 4.2 + [0, 2.2, 0], u * 4.2 + [0, 4.4, 0], u * 3.5 + [0, 5.7, 0]], 7), [(0, .34), (.7, .26), (1, .30)], 'gold', n=6); s.blob(u * 3.45 + [0, 5.72, 0], .40, 'gold', n=8, k=5)
    s.rings([[(a, y_ + e, z) for a, y_, z in ((-1.9, 4.0, 0), (1.9, 4.0, 0), (2.2, 3.75, -1.3), (-2.2, 3.75, -1.3))] for e in (0, .12)], 'enam2', crease=20); [s.tube([(q * 2.0, 3.8, -1.2), (q * 1.8, 2.9, -.02)], .05, 'iron', n=4) for q in (-1, 1)]
    wheel(s, (-1.98, 1.75, 0), .34, 'gold'); s.tube([(-1.98, 2.6, .02), (-1.98, 2.6, -.16)], .30, 'steel', n=12); s.tube([(-1.98, 2.6, -.10), (-1.98, 2.6, -.20)], .22, 'gold', n=10)


@prop(F, 64, ground=None)
def ShopPotions(s):
    """Fuse & Fizz Potions: a still that somebody put a shop in. A flask on its roof, a worm of copper pipe down its side to a tub. @Wall, Paper, Ceil, Roof, Trim; Paint, Glow (what's brewing), Glass."""
    mats(s, 8); w, d, h = 5.4, 10.0, 6.4; F_ = lambda x: w - x
    box_shop(s, w, d, h, [gap(F_(1.4), 2.4, 3.2, 1.2), big(F_(-2.8), .8, 3.6, 2.6), win(F_(4.2), 1.3, 1.1, 1.7, .55), win(F_(-2.8), 4.3, 2.6, 1.2), win(F_(1.4), 4.3, 1.4, 1.2)], [win(2.6, 1.2, 1.5, 2.2, .75), win(5.4, 1.2, 1.5, 2.2, .75)])
    y = h + .3
    with s.at((-1.7, y, 5.4)):                  # the flask on its stove
        for a in np.arange(4) * TAU / 4 + .78:
            s.tube([(2.3 * math.sin(a), -.2, 2.3 * math.cos(a)), (1.9 * math.sin(a), 1.4, 1.9 * math.cos(a))], .14, 'iron', n=5)
        s.ringtube((0, 1.35, 0), 1.95, .13, 'iron', n=14, k=4, rot=(90, 0, 0)); s.lathe([(1.2, -.2), (1.3, .5), (.9, .8), (.6, 1.0)], 'copper', n=10); s.blob((0, 1.05, 0), (.6, .42, .6), 'molten', n=8, k=4)
        s.lathe([(.9, 1.3), (2.4, 2.0), (3.0, 3.4), (2.85, 4.2)], 'spirit', n=16, cap1=False); s.lathe([(2.85, 4.2), (2.4, 5.2), (1.2, 6.2), (.72, 7.0), (.72, 8.4), (.95, 8.6)], 'glass', n=16, cap0=False); s.lathe([(.80, 8.5), (.84, 9.2), (.66, 9.7)], 'plank', n=10); s.belt((0, 7.1, 0), .74, .74, .24, .05, 'brass', n=10); [s.blob((2.55 * math.sin(a), 3.9 + .3 * math.sin(3 * a), 2.55 * math.cos(a)), .30 + .12 * math.sin(5 * a), 'spirit', n=6, k=4) for a in np.arange(7) * TAU / 7]
    with s.at((3.0, y, 5.8)):                   # the still beside it
        s.lathe([(1.5, -.2), (1.6, .3), (1.6, 1.9), (1.2, 2.6), (.55, 3.0), (.42, 3.7), (.75, 4.2), (.70, 4.8), (.25, 5.2)], 'tcopper', n=12); [s.belt((0, q, 0), 1.6, 1.6, .2, .06, 'brass', n=12) for q in (.4, 1.8)]; gauge(s, 0, 1.1, .5, -1.58)
    s.tube(bend([(3.0, y + 5.1, 5.8), (3.2, y + 5.9, 5.4), (4.6, y + 5.6, 4.4), (6.1, y + 4.2, 3.4), (6.1, 6.6, 3.4)], 10), [(0, .26), (1, .18)], 'copper', n=7)
    P = [(6.1 + .55 * math.cos(k * TAU / 7), 6.4 - .115 * k, 3.4 + .55 * math.sin(k * TAU / 7)) for k in range(43)]; s.tube(P, .13, 'copper', n=5); s.tube([(6.1, 1.3, 3.4), (6.1, 6.6, 3.4)], .10, 'iron', n=5)
    with s.at((6.1, 0, 3.4)):
        s.lathe([(.80, 0), (.95, .1), (.95, 1.25), (.82, 1.3)], 'plank', n=10); s.tube([(0, 1.28, 0), (0, 1.33, 0)], .82, 'spirit', n=10); [s.belt((0, q, 0), .96, .96, .10, .04, 'iron', n=10) for q in (.3, 1.0)]
    s.rings([[(1.4 + a, y_ + e, z) for a, y_, z in ((-1.6, 3.7, 0), (1.6, 3.7, 0), (1.9, 3.45, -1.3), (-1.9, 3.45, -1.3))] for e in (0, .12)], 'enam', crease=20); [s.tube([(1.4 + q * 1.7, 3.5, -1.2), (1.4 + q * 1.5, 2.6, -.02)], .05, 'iron', n=4) for q in (-1, 1)]


@prop(F, 64, ground=None)
def Needle(s):
    """The sewing machine's needle, as long as you are, its eye at y .8. It goes up and down."""
    mats(s, 99); s.tube([(0, 1.5, 0), (0, .5, 0), (0, -.75, 0)], [.10, .09, .01], 'steel', n=6); s.tube([(0, 2.0, 0), (0, 1.45, 0)], .16, 'brass', n=6); s.box((0, -.25, 0), (.05, .30, .20), 'night')


# ------------------------------------------------------------------ the hotel
@prop(F, 64, ground=None)
def HotelTower(s):
    """The Gilded Rivet: three drums one on another, lamplit windows all round, and a rivet on top that you can see from the boroughs. Only the lowest is hollow. Middle of its lobby's floor at the origin. @Wall, Paper, Ceil, Roof, Trim, Copper; Paint, Fabric, Glow, Glass, Neon, Neon2."""
    mats(s, 12); n = 24; T_ = [(R, y - HOTEL['base']) for R, y in HOTEL['tiers']]; R, h = T_[0]; O = rnd(R, n, 360 / n / 2); side = 2 * R * math.sin(math.pi / n); H = {}
    for k in range(n):
        b = (360 * (k + 1) / n) % 360; door = [q for q in LOBBY_DOORS if abs((b - q[0] + 180) % 360 - 180) < 4]
        H[k] = [gap(side / 2, min(door[0][1], side - .7), door[0][2], 1.4 if door[0][1] > 4 else .8, b=.26)] if door else [win(side / 2, 1.0, 2.0, 2.5, .8, grid=(3, 3)), win(side / 2, 5.2, 2.0, 1.9, .6, grid=(3, 2))] if k % 2 else [win(side / 2, 5.2, 2.0, 1.9, .6, grid=(3, 2))]
    house(s, O, h, holes=H, ends=turn(n), **KW); lid(s, rnd(R - .2, n, 7.5), HOTEL['hall'], 'tceil', up=False); lid(s, O, h, 'tgrate'); cornice(s, O, h - .2, out=.5, h=1.0); cornice(s, O, 4.35, out=.14, h=.5); C_ = HOTEL['hall']; [s.box(tuple(pt(a, 10.4, C_ - .16)), (.34, .34, 15.0), 'brass', rot=(0, a, 0)) for a in np.arange(12) * 30 + 15]; [s.rings([[(r * math.sin(TAU * k / 36), y, r * math.cos(TAU * k / 36)) for k in range(36)] for r, y in ((q - .3, C_), (q - .3, C_ - .30), (q + .3, C_ - .30), (q + .3, C_))], 'copper', cap0=False, cap1=False, crease=25) for q in (3.0, 9.0, 14.0)]
    for k in range(n):                          # pilasters, and a lamp on every other
        a = 360 * (k + .5) / n
        with s.at(tuple(pt(a, R + .06)), (0, a + 180, 0)):
            s.box((0, h / 2, 0), (.62, h, .34), 'brass'); s.box((0, .25, -.05), (.84, .5, .5), 'tplate2')
            if k % 2:
                lampy(s, (0, 3.0, -.17), .24)
    pipe_rail(s, rnd(R - .3, 24) + [rnd(R - .3, 24)[0]], h, gap=4.8)
    for (R1, y1), (_, y0), m in ((T_[1], T_[0], 'twall'), (T_[2], T_[1], 'tpaper')):          # the storeys nobody's let you into: walls, and lit windows
        m_ = 20 if R1 > 12 else 16; O1 = rnd(R1, m_); s.rings([[(x, y, z) for x, z in O1] for y in (y0, (y0 + y1) / 2, y1)], 'twall', cap0=False, cap1=False, crease=25); lid(s, O1, y1, 'troof'); cornice(s, O1, y1 - .15, out=.4, h=.8); cornice(s, O1, (y0 + y1) / 2 - .1, out=.12, h=.4)
        for k in range(m_):
            a = 360 * (k + .5) / m_
            for j in range(2):
                with s.at(tuple(pt(a, R1 * math.cos(math.pi / m_), y0 + (y1 - y0) / 2 * j)), (0, a + 180, 0)):
                    lit(s, 0, .75, 1.7, 1.45, 0, arch=.4, nx=2, ny=1)
                    if (k + j) % 3 == 0:
                        s.box((0, .60, -.32), (2.1, .14, .62), 'tplate2'); [s.tube([(e, .6, -.58), (e, 1.25, -.58)], .03, 'brass', n=3) for e in np.linspace(-.95, .95, 6)]; s.tube([(-1.0, 1.25, -.58), (1.0, 1.25, -.58)], .045, 'brass', n=4)
                    elif (k + j) % 3 == 1:
                        s.rings([[(e, 2.42 + b + g, z) for e, b, z in ((-1.05, 0, 0), (1.05, 0, 0), (1.15, -.36, -.8), (-1.15, -.36, -.8))] for g in (0, .06)], 'enam2' if j else 'enam', crease=20)
    y = T_[2][1]; r = T_[2][0]                  # the rivet: a washer, a nut with six sides, a head
    s.lathe([(r * .90, y + .1), (r * .90, y + .7), (r * .60, y + .8)], 'steel', n=20, cap0=False, cap1=False); s.rings([s.ring((0, y + e, 0), q, q, 6) for q, e in ((r * .66, .75), (r * .74, 1.0), (r * .74, 3.0), (r * .66, 3.3))], 'brass', crease=20, cap0=False); s.lathe([(r * .60, y + 3.2), (r * .58, y + 4.2), (r * .50, y + 5.4), (r * .36, y + 6.4), (r * .18, y + 7.0), (.05, y + 7.15)], 'gold', n=16, cap0=False)
    for k in range(6):                          # a lamp at each corner of it, a cog let into every other side
        a = TAU * k / 6; s.blob((r * .80 * math.sin(a), y + 1.0, -r * .80 * math.cos(a)), .36, 'bulb', n=7, k=4); q = a + TAU / 12
        k % 2 == 0 and gear(s, (r * .655 * math.sin(q), y + 2.0, -r * .655 * math.cos(q)), .85, .3, 'copper', 10, rot=(0, -math.degrees(q), 0))
    s.tube([(0, y + 7.0, 0), (0, y + 9.6, 0)], [.12, .05], 'steel', n=5); s.blob((0, y + 9.7, 0), .34, 'neon2', n=8, k=5)
    # a canopy over the front door, bulbs all along it
    b, w, hh = LOBBY_DOORS[0]
    with s.at(tuple(pt(b, R)), (0, b + 180, 0)):
        s.rings([[(q * 3.6, 5.0 + g, z) if z > -1 else (q * 3.6, 5.0 + g, z) for q, z in ((-1, .3), (1, .3), (1, -3.0), (-1, -3.0))] for g in (0, .55)], 'enam', crease=20); s.box((0, 5.28, -3.04), (6.9, .30, .08), 'night'); [s.blob((x, 5.05, -3.05), .10, 'bulb', n=5, k=3) for x in np.linspace(-3.5, 3.5, 15)]; [s.blob((q * 3.62, 5.05, z), .10, 'bulb', n=5, k=3) for q in (-1, 1) for z in np.linspace(-2.7, -.3, 5)]; [s.tube([(q * 3.3, 0, -2.8), (q * 3.3, 5.0, -2.8)], .13, 'brass', n=6) for q in (-1, 1)]; [s.tube([(q * 3.3, 5.5, -2.8), (q * 2.6, 7.6, 0)], .05, 'iron', n=4) for q in (-1, 1)]
    b, w, hh = LOBBY_DOORS[1]
    with s.at(tuple(pt(b, R)), (0, b + 180, 0)):
        s.rings([[(q * 2.1, 3.7 + g - (.3 if z < -1 else 0), z) for q, z in ((-1, .1), (1, .1), (1, -1.6), (-1, -1.6))] for g in (0, .14)], 'enam2', crease=20)


# ------------------------------------------------------------------ the picture palace: a boiler in the north wall
@prop(F, 64, n=2, ground=None)
def Palace(s, i):
    """The Boiler: 0 the front of it, a drum twenty metres long sticking out of the shaft's wall over the gold, its door, its marquee; 1 its insides, back to the screen. Middle of its front, on its foyer's floor, at the origin; z in. @Wall, Paper, Quilt, Ceil, Trim, Plate; Paint, Fabric, Glow, Neon, Neon2."""
    mats(s, 12); yc, R, z0, z1 = BOILER; L = z1 - z0; n = 28; A = np.linspace(0, TAU, n + 1)[:-1]; C_ = lambda r, z: [(r * math.sin(a), yc + r * math.cos(a), z) for a in A]; r = R - .35
    if i == 0:
        s.rings([C_(R, z) for z in np.linspace(0, 21.5, 7)], 'twall', cap0=False, cap1=False, crease=40)
        for z in (.5, 5.5, 10.5, 15.5):         # hoops, and what they hang from
            s.rings([C_(q, z + e) for q, e in ((R - .1, -.35), (R + .30, -.28), (R + .30, .28), (R - .1, .35))], 'brass', cap0=False, cap1=False, crease=25); [s.blob(((R + .32) * math.sin(a), yc + (R + .32) * math.cos(a), z), .15, 'iron', n=5, k=3) for a in np.arange(20) * TAU / 20]
        for q in (-1, 1):
            for z in (5.5, 15.5):
                s.tube([(q * 7.2, yc - 8.2, z), (q * 9.5, yc - 14.5, 21.5)], .38, 'iron', n=6); s.tube([(q * 9.6, yc - 5.2, z), (q * 9.5, yc - 14.5, 21.5)], .26, 'rust', n=5)
        D = hole(0, 0, 4.4, 4.2, 1.5); V = [(R * 1.0 * math.sin(a), yc + R * math.cos(a)) for a in A[::-1]]; panel(s, V, [D], lambda u, v: (u, v, 0), 'twall', (2.8, 2.8), flip=True); reveal(s, D, lambda u, v, w: (u, v, w), .5, 'ttrim', sill=False, flip=True)
        s.rings([C_(q, e) for q, e in ((R + .35, .2), (R + .35, -.45), (R - .55, -.45), (R - .55, 0))], 'brass', cap0=False, cap1=False, crease=25); [s.blob(((R - .1) * math.sin(a), yc + (R - .1) * math.cos(a), -.47), .20, 'iron', n=6, k=3) for a in np.arange(24) * TAU / 24]
        [s.box((q * 2.42, 2.0, -.12), (.42, 4.0, .40), 'brass') for q in (-1, 1)]
        # the marquee: a lit board with a bow to it, bulbs round it, a fan of neon over
        s.rings([[(x, y, -.1 - 2.5 * (1 - (x / 5.2) ** 2) * k) for x, k in [(x, 1) for x in np.linspace(-5.2, 5.2, 9)] + [(5.2, 0), (-5.2, 0)]] for y in (4.7, 6.5)], 'enam', crease=20); s.rings([[(x, y, -.16 - 2.5 * (1 - (x / 5.2) ** 2) * k) for x, k in [(x, 1) for x in np.linspace(-4.9, 4.9, 9)] + [(4.9, 0), (-4.9, 0)]] for y in (4.95, 6.25)], 'cream', crease=20)
        for y in (4.72, 6.48):
            [s.blob((x, y, -.24 - 2.5 * (1 - (x / 5.2) ** 2)), .12, 'bulb', n=5, k=3) for x in np.linspace(-5.0, 5.0, 23)]
        for k, a in enumerate(np.linspace(-66, 66, 13)):
            q = math.radians(a); l0, l1 = 1.5, (5.6 if k % 2 == 0 else 4.4); s.tube([(l0 * math.sin(q), 6.9 + l0 * math.cos(q), -.6), (l1 * math.sin(q), 6.9 + l1 * math.cos(q), -.35)], .11, ('neon', 'neon2')[k % 2], n=5)
        gear(s, (0, 7.0, -.75), 1.5, .3, 'gold', 12, spokes=6); port(s, -6.6, 5.0, 1.15, 0); port(s, 6.6, 5.0, 1.15, 0); gauge(s, -5.2, 9.6, .9, 0, -50); gauge(s, 5.2, 9.6, .9, 0, 55); [lampy(s, (q * 3.4, 2.6, 0), .28) for q in (-1, 1)]; [s.box((q * 6.6, 1.5, -.05), (2.1, 2.8, .10), 'brass') for q in (-1, 1)]; [s.box((q * 6.6, 1.5, -.12), (1.8, 2.5, .06), 'cream') for q in (-1, 1)]
        for x, z, h, q in ((-4.5, 9, 6.0, .85), (-1.6, 12, 4.2, .55), (4.0, 14, 7.0, .95)):          # funnels
            stack(s, x, z, yc + math.sqrt(R * R - x * x) - .4, yc + R + h, q)
        return
    # ---- indoors
    Z = [0, 4.4, 8.6] + list(np.linspace(13.2, 38.2, 7)); H = lambda z: 0.0 if z < 9.6 else -.31 * min(8, int((z - 9.6) / 2.75) + 1)
    for z, w in zip(Z, Z[1:]):                  # the barrel: quilted low down, plates with a hoop between, ribs with bulbs in
        y0 = H(w + .01) - .2; a0 = math.acos(max(-1, min(1, (y0 - yc) / r))); k = 18; B = np.linspace(-a0, a0, k + 1); lining(s, [[(r * math.sin(a), yc + r * math.cos(a), q) for a in B] for q in (z, w)], 'tpaper', lambda c: (0, yc, c[2]))
        if z > .1:
            y0 = H(z) - .1; a0 = math.acos(max(-1, min(1, (y0 - yc) / r))); B = np.linspace(-a0, a0, 25); s.rings([[(q * math.sin(a), yc + q * math.cos(a), z + e) for q, e in ((r + .05, -.26), (r - .34, -.20), (r - .34, .20), (r + .05, .26))] for a in B], 'brass', closed=False, cap0=False, cap1=False, crease=25); [s.blob(((r - .38) * math.sin(a), yc + (r - .38) * math.cos(a), z), .12, 'bulb', n=5, k=3) for a in B[3:-3:2]]
    # its two ends
    D = hole(0, 0, 4.4, 4.2, 1.5); E = lambda y0: [(r * math.sin(a), yc + r * math.cos(a)) for a in np.linspace(math.acos((y0 - yc) / r), -math.acos((y0 - yc) / r), 25)]
    panel(s, E(0), [D], lambda u, v: (u, v, .5), 'tpaper', (2.8, 2.8)); panel(s, E(-2.5), [], lambda u, v: (u, v, 38.2), 'tquilt', (2.8, 2.8), flip=True)
    # the picture's frame: a proscenium of pipes and velvet, nothing in front of the screen itself (17 x 9.6, its foot 1.2 over the floor before it)
    x, y0, y1 = 8.1, .1, 9.2; z = 37.9; [s.tube([(q * (x + .28), -2.4, z), (q * (x + .28), y1 + .25, z)], .22, 'brass', n=7) for q in (-1, 1)]; s.tube([(-x - .28, y1 + .28, z), (x + .28, y1 + .28, z)], .22, 'brass', n=7); s.tube([(-x - .28, y0 - .28, z), (x + .28, y0 - .28, z)], .16, 'brass', n=6)
    [s.sheet(lambda u, v, q=q: vec(q * (x + .55 + u * .95), y1 + .2 - v * (11.3 - 1.2 * u), z + .05 + .13 * math.sin(u * 9 + 1)), 5, 3, .03, 'cloth') for q in (-1, 1)]; s.box((0, -1.6, 38.0), (2 * x + 1.4, 1.6, .24), 'tquilt'); [s.blob((a, -1.0, 37.8), .11, 'bulb', n=5, k=3) for a in np.linspace(-8, 8, 25)]


# ------------------------------------------------------------------ the library, and its clock
@prop(F, 64, ground=None)
def Library(s):
    """The clock room: a round tower with a clock's face to the drill and a copper dome over. Middle of its floor at the origin. @Wall, Paper, Ceil, Roof, Copper, Trim; Paint, Glow, Glass."""
    mats(s, 10); n, R, h = 16, 11.85, 9.6; O = rnd(R, n, -360 / n / 2); side = 2 * R * math.sin(math.pi / n); H = {}
    for k in range(n):
        b = (360 * k / n) % 360; door = [q for q in BOOK_DOORS if abs((b - q[0] + 180) % 360 - 180) < 4]; H[k] = [gap(side / 2, door[0][1], door[0][2], .9, b=.22)] if door else [] if k == 0 else [win(side / 2, 5.6, 1.7, 2.6, .85, grid=(2, 3))] if k % 2 else [win(side / 2, 1.2, 1.3, 2.0, .6)] if 90 < b < 270 else []
    house(s, O, h, holes=H, ends=turn(n), **KW); cornice(s, O, h, out=.40, h=.9); cornice(s, O, 4.4, out=.12, h=.4)
    for k in range(n):
        a = 360 * (k + .5) / n
        with s.at(tuple(pt(a, R + .05)), (0, a + 180, 0)):
            s.box((0, h / 2, 0), (.50, h, .30), 'brass')
    # the dome: copper outside, a painted ceiling in, a lantern on top with the works in it
    prof = [(R + .1, h + .2), (R - .6, h + 2.4), (R - 2.6, h + 4.6), (R - 5.6, h + 6.2), (2.6, h + 7.1)]; s.lathe(prof, 'tcopper', n=n, cap0=False, cap1=False, crease=60); lining(s, [s.ring((0, y, 0), q - .3, q - .3, n) for q, y in ((R, h - .1), (R - .6, h + 2.2), (R - 2.6, h + 4.3), (R - 5.6, h + 5.9), (2.6, h + 6.8))], 'tceil', lambda c: (0, h, 0), closed=True, crease=60)
    for k in range(n // 2):
        a = TAU * k / (n // 2); s.tube([(q * math.sin(a), y + .06, q * math.cos(a)) for q, y in prof], .16, 'brass', n=4); s.tube([((q - .42) * math.sin(a), y - .30, (q - .42) * math.cos(a)) for q, y in prof], .12, 'brass', n=4)
    for y in (h + 7.0, h + 9.2):
        s.lathe([(2.7, y), (2.9, y + .1), (2.9, y + .35), (2.6, y + .45)], 'brass', n=12, cap0=False, cap1=False)
    [s.tube([(2.6 * math.sin(a), h + 7.2, 2.6 * math.cos(a)), (2.6 * math.sin(a), h + 9.3, 2.6 * math.cos(a))], .13, 'brass', n=5) for a in np.arange(8) * TAU / 8]; s.lathe([(2.9, h + 9.5), (2.2, h + 10.6), (.9, h + 11.4), (.2, h + 11.9), (.1, h + 13.6)], 'tcopper', n=12); s.blob((0, h + 13.7, 0), .30, 'gold', n=8, k=5); s.blob((0, h + 8.2, 0), (.9, 1.0, .9), 'bulb', n=10, k=6)
    # the face, north, to the drill: lit, twelve studs, cogs showing at its edge
    with s.at((0, 5.6, R * math.cos(math.pi / n)), (0, 180, 0)):
        s.tube([(0, 0, .02), (0, 0, -.45)], [3.9, 3.9], 'brass', n=24); s.tube([(0, 0, -.40), (0, 0, -.50)], [3.55, 3.55], 'cream', n=24); [s.box((3.0 * math.sin(a), 3.0 * math.cos(a), -.55), (.22 if k % 3 else .34, .55 if k % 3 else .85, .08), 'enam' if k % 3 == 0 else 'iron', rot=(0, 0, -math.degrees(a))) for k, a in enumerate(np.arange(12) * TAU / 12)]
        s.ringtube((0, 0, -.52), 2.2, .05, 'brass', n=24, k=3); gear(s, (-3.6, -3.1, -.3), 1.25, .25, 'copper', 12, spokes=5); gear(s, (3.7, -2.9, -.3), 1.0, .25, 'gold', 10, spokes=5); gear(s, (3.4, 3.4, -.3), .9, .22, 'brass', 9)


@prop(F, 64, n=2, ground=None)
def ClockHand(s, i):
    """The great clock's hands, middle of the face at the origin, facing -z: 0 the long one, 1 the short."""
    mats(s, 99); l = (3.1, 2.0)[i]; s.slab([(-.12, -.7), (.12, -.7), (.10, l * .62), (.26, l * .70), (0, l), (-.26, l * .70), (-.10, l * .62)], .08, 'enam'); s.tube([(0, 0, .10), (0, 0, -.12)], .24, 'gold', n=10); s.ringtube((0, -.75, 0), .20, .06, 'enam', n=8, k=3)


# ------------------------------------------------------------------ the glasshouse
@prop(F, 64, ground=None)
def Glasshouse(s):
    """Ribs of iron over the mushroom garden, 37 across: hoops, a lantern on top, panes only where somebody's bothered; open all round its foot between the ribs, with a low wall. @Stone, Trim; Paint, Glass, Glow."""
    mats(s, 12); R, n = 18.2, 16; G = lambda t: (R * math.cos(t * math.pi / 2 * .93), 1.0 + 11.2 * math.sin(t * math.pi / 2 * .93)); T_ = np.linspace(0, 1, 7); gates = [59, 225]
    P = lambda a, t: (lambda q: tuple(pt(a, q[0], q[1])))(G(t)); free = lambda a: all(abs((a - g + 180) % 360 - 180) > 9 for g in gates)
    for k in range(n):
        a = 360 * k / n; s.tube([pt(a, R, 0)] + [P(a, t) for t in T_], .17, 'iron', n=5); s.blob(P(a, 0), .26, 'brass', n=7, k=4)
        for j in range(3):                      # panes here and there
            if (k * 5 + j * 3) % 4 == 0:
                b = 360 * (k + 1) / n; q = [P(a, T_[j + 2]), P(b, T_[j + 2]), P(b, T_[j + 3]), P(a, T_[j + 3])]; s.mesh(np.array(q + [tuple(np.array(p) * [.995, 1, .995] - [0, .05, 0]) for p in q]), [(0, 1, 2, 3), (7, 6, 5, 4)], 'glass')
    for j, t in enumerate(T_[1:]):
        r, y = G(t); s.ringtube((0, y, 0), r, .12 if j % 2 else .16, 'brass' if j % 2 == 0 else 'iron', n=32, k=4, rot=(90, 0, 0))
    r, y = G(1); s.lathe([(r + .2, y - .1), (r + .5, y + .2), (r + .5, y + .5), (r, y + .6)], 'enam', n=16, cap0=False, cap1=False); [s.tube([pt(a, r, y + .5), pt(a, r, y + 2.0)], .10, 'iron', n=4) for a in np.arange(8) * 45]; s.lathe([(r + .6, y + 2.0), (r * .7, y + 2.9), (.3, y + 3.6), (.08, y + 4.8)], 'tcopper', n=16); s.blob((0, y + 4.9, 0), .26, 'gold', n=7, k=4)
    for k in range(64):                         # the wall at its foot, but for the ways in
        a, b = 360 * k / 64, 360 * (k + 1) / 64
        if free((a + b) / 2):
            s.rings([[tuple(pt(q, R + e, h)) for e, h in ((-.24, 0), (.24, 0), (.24, .80), (.32, .84), (.32, 1.0), (-.32, 1.0), (-.32, .84), (-.24, .80))] for q in (a, b)], 'tstone', closed=True, crease=20, cap0=not free(a - 2), cap1=not free(b + 2))
    for g in gates:                             # hoops over those
        with s.at(tuple(pt(g, R)), (0, g, 0)):
            for z in (-.9, .9):
                s.tube([(-1.9, 0, z), (-1.9, 2.6, z)] + [(1.9 * math.cos(q), 2.6 + 1.5 * math.sin(q), z) for q in np.linspace(math.pi, 0, 8)] + [(1.9, 0, z)], .13, 'enam', n=5)
            [s.tube([(1.9 * math.cos(q), 2.6 + 1.5 * math.sin(q), -.9), (1.9 * math.cos(q), 2.6 + 1.5 * math.sin(q), .9)], .06, 'iron', n=4) for q in np.linspace(math.pi, 0, 7)]


# ------------------------------------------------------------------ the works
@prop(F, 64, ground=None)
def Hangar(s):
    """The Big Shed: a barrel of patched tin, 21 wide and 24 long, open at both ends, with a crane's rail down the middle. Middle of its near end at the origin, z through it. @Roof (its outside), Paper (its lining), Plate2, Hazard, Trim; Paint, Glow, Neon."""
    mats(s, 12); X_, h0, up, L = 10.6, 4.4, 5.6, 24.0; A = [(X_, 0), (X_, h0)] + [(X_ * math.cos(math.pi * k / 12), h0 + up * math.sin(math.pi * k / 12)) for k in range(1, 12)] + [(-X_, h0), (-X_, 0)]; Z = np.linspace(0, L, 6)
    s.rings([[(x, y, z) for x, y in A] for z in Z], 'troof', closed=False, cap0=False, cap1=False, crease=40); lining(s, [[(x * .975, y * .975 if y > 1 else y, z) for x, y in A] for z in Z], 'tpaper', lambda c: (0, 2, c[2]), crease=40)
    for z in (0, L):                            # its lips
        s.tube([(x * .99, y * .99, z) for x, y in A], .26, 'brass', n=5)
    for z in np.linspace(3, L - 3, 7):          # ribs
        s.tube([(x * .95, y * .95, z) for x, y in A], .14, 'iron', n=4)
    for q in (-1, 1):                           # lit windows down its sides, outside and in
        for z in np.linspace(3.6, L - 3.6, 5):
            with s.at((q * X_, 0, z), (0, -90 * q, 0)):
                lit(s, 0, 2.0, 2.6, 1.6, 0, nx=3, ny=2)
    D = [(x, y) for x, y in A]                  # the gable over its near door: a sign's place, a hoist's beam, two lamps
    for z, w in ((.0, -1), (L, 1)):
        P = [(x * .985, y * .985) for x, y in A if y > 6.2]; P = [(P[0][0] + .6, 6.2)] + P + [(P[-1][0] - .6, 6.2)]; panel(s, P, [], lambda u, v: (u, v, z + w * .10), 'tplate2', (3, 3), flip=w < 0); panel(s, P, [], lambda u, v: (u, v, z - w * .10), 'tpaper', (3, 3), flip=w > 0); s.box((0, 6.2, z), (18.4, .34, .5), 'thazard')
        for q in (-1, 1):
            s.box((q * 9.6, 3.0, z + w * .02), (1.5, 6.0, .3), 'tplate2'); s.box((q * 8.9, 3.0, z), (.36, 6.2, .5), 'thazard')
    s.box((0, 9.0, L / 2), (.4, .5, L + 3.0), 'iron'); s.box((0, 8.7, L / 2), (.8, .12, L + 3.0), 'iron'); [s.tube([(q * 4.6, 6.9, -.1), (q * 4.6, 7.3, -.7), (q * 4.6, 7.0, -1.0)], .05, 'iron', n=4) for q in (-1, 1)]; [(s.tube([(q * 4.6, 7.1, -1.0), (q * 4.6, 6.8, -1.0)], [.08, .46], 'enam', n=8), s.blob((q * 4.6, 6.74, -1.0), (.30, .18, .30), 'bulb', n=7, k=4)) for q in (-1, 1)]


# ------------------------------------------------------------------ the canteen
@prop(F, 64, ground=None)
def Canteen(s):
    """Slag & Skillet: the canteen's a cooking range, and there's always something on. 10.4 by 13.2. @Wall, Paper, Ceil, Tile, Trim; Paint, Glow, Glass."""
    mats(s, 8); w, d, h = 5.2, 13.2, 6.3; F_ = lambda x: w - x
    O = [(-w, 0), (-w, d), (w, d), (w, 0)]; sd = [win(3.4, 1.2, 1.6, 1.8), win(7.2, 1.2, 1.6, 1.8), win(10.6, 4.3, 1.6, 1.2)]
    house(s, O, h, holes={0: sd, 1: [], 2: [Hole(q.kind, d - q.u, q.v, q.w, q.h) for q in sd], 3: [gap(F_(.8), 2.8, 3.3, 1.2, b=.24), big(F_(-3.1), .9, 2.8, 2.3), win(F_(3.9), 1.3, 1.1, 1.6), win(F_(-3.0), 4.4, 2.2, 1.1), win(F_(.8), 4.4, 1.6, 1.1)]}, **KW)
    lid(s, [(-w + .2, .2), (-w + .2, d - .2), (w - .2, d - .2), (w - .2, .2)], h - .06, 'tceil', up=False); s.box((0, h + .22, d / 2), (2 * w + .8, .46, d + .8), 'tplate2', bevel=.10); s.tube([(-w - .1, h - .3, -.55), (w + .1, h - .3, -.55)], .11, 'brass', n=6); [s.tube([(x, h - .3, -.55), (x, h - .1, 0)], .07, 'brass', n=4) for x in (-w + .2, 0, w - .2)]          # the rail for the tea towels
    [s.sheet(lambda u, v, x=x: vec(x + (u - .5) * 1.1, h - .28 - v * 1.3, -.66 + .05 * math.sin(v * 5 + x)), 2, 3, .03, 'cloth') for x in (-3.6, 3.5)]
    for x in (-1.8, -1.0, 2.6, 3.4):            # knobs
        s.tube([(x, 3.95, 0), (x, 3.95, -.22)], .24, 'enam', n=9); s.box((x, 4.04, -.25), (.06, .22, .05), 'cream')
    y = h + .45
    for k, (x, z, r) in enumerate(((-2.4, 3.2, 1.9), (2.5, 3.3, 1.7), (-2.4, 8.6, 1.8), (2.5, 9.0, 1.9))):          # hobs, three of them hot
        s.tube([(x, y - .02, z), (x, y + .06, z)], r, 'iron', n=16); [s.ringtube((x, y + .08, z), r * q, .10, 'molten' if k != 3 else 'iron', n=14, k=3, rot=(90, 0, 0)) for q in (.35, .62, .88)]
    with s.at((-2.4, y + .15, 3.2)):            # a stockpot, its lid jumping; a pan with an egg in it; a kettle
        s.lathe([(1.55, 0), (1.6, .2), (1.6, 2.1), (1.7, 2.2)], 'steel', n=14); s.lathe([(1.7, 2.35), (1.5, 2.6), (.3, 2.9)], 'steel', n=14); s.blob((0, 3.05, 0), .24, 'walnut', n=7, k=4); [s.ringtube((q * 1.7, 1.6, 0), .30, .08, 'walnut', n=8, k=4, rot=(0, 90, 0)) for q in (-1, 1)]; s.tube([(0, 2.1, 0), (0, 2.34, 0)], 1.56, 'spirit', n=14)
    with s.at((2.5, y + .15, 3.3)):
        s.lathe([(1.3, 0), (1.7, .4), (1.6, .42), (1.25, .10)], 'iron', n=14); s.tube([(1.2, .3, -1.1), (2.4, .7, -2.6)], [.14, .20], 'walnut', n=6); s.blob((-.1, .16, .1), (1.05, .10, .9), 'cream', n=10, k=3); s.blob((0, .24, .1), (.42, .22, .42), 'bulb', n=8, k=4)
    with s.at((-2.4, y + .15, 8.6)):
        s.lathe([(1.2, 0), (1.5, .3), (1.35, 1.2), (.8, 1.8), (.5, 1.9)], 'copper', n=12); s.blob((0, 2.05, 0), .22, 'enam', n=7, k=4); s.tube(bend([(1.2, .7, 0), (2.0, 1.1, 0), (2.3, 1.9, 0)], 4), [.26, .18, .15, .14, .18], 'copper', n=6); s.tube(bend([(-.9, 1.6, 0), (-.8, 3.0, 0), (.8, 3.0, 0), (.9, 1.6, 0)], 6), .09, 'walnut', n=5)
    s.box((0, y + 1.6, d - .1), (2 * w + .4, 3.4, .5), 'enam', bevel=.08); s.box((0, y + 3.4, d - .5), (2 * w + .5, .16, 1.3), 'brass'); stack(s, 3.4, d - .9, y + 3.4, y + 9.4, .62); stack(s, -3.6, d - .9, y + 3.4, y + 6.4, .36, mat='copper'); [s.blob((x, y + 3.7, d - .6), (.30, .26, .30), ('enam2', 'glass', 'brass')[k % 3], n=7, k=4) for k, x in enumerate((-1.8, -.7, .4, 1.5))]


# ------------------------------------------------------------------ the rooms let into the wall
@prop(F, 64, n=3, ground=None)
def Den(s, i):
    """A room dug in the shaft's wall behind a front of its own: 0 the visitors' (a ticket office), 1 the hall of mirrors (a dressing-table's bulbs), 2 the Bilge (a ship's stern, below the water line). 11 wide, 12 or 13 deep. @Wall, Paper, Ceil, Trim; Paint, Glow, Glass, Neon, Neon2."""
    mats(s, 8); w, d, h = 5.45, (12.1, 12.1, 13.1)[i], 6.3; box_in(s, -w, w, .3, d, -.02, h - .1, 'tpaper', 'tceil', 's'); beams(s, -w, w, h - .1, .6, d - .4, 5, .30, .34, 'brass' if i != 2 else 'plank')
    kw = {**KW, 'ends': (0, 0)}; a, b = (w + .15, 0), (-w - .15, 0); F_ = lambda x: w + .15 - x
    H = ([gap(F_(0), 3.4, 3.5, 0, b=.24), big(F_(-3.7), .9, 2.9, 2.5), big(F_(3.7), .9, 2.9, 2.5), win(F_(-3.7), 4.5, 1.6, 1.1), win(F_(3.7), 4.5, 1.6, 1.1)], [gap(F_(0), 3.6, 4.2, 1.8, b=.26), win(F_(-3.8), 1.2, 1.6, 2.8, .8), win(F_(3.8), 1.2, 1.6, 2.8, .8)],
         [gap(F_(-1.2), 2.8, 3.2, 1.0, b=.26), win(F_(2.6), 1.4, 1.3, 1.3, .65), win(F_(4.3), 1.4, 1.3, 1.3, .65), win(F_(-4.1), 1.4, 1.3, 1.3, .65)])[i]
    wall(s, a, b, h + .4, holes=H, t=.3, **kw); s.box((0, h + .45, .10), (2 * w + .5, .5, .8), 'brass', bevel=.05); [s.box((q * (w + .10), h / 2, .05), (.5, h + .4, .6), 'tplate2', bevel=.04) for q in (-1, 1)]
    if i == 0:
        s.rings([[(q * x, y + e, z) for q, x, y, z in ((-1, 5.2, 4.05, 0), (1, 5.2, 4.05, 0), (1, 5.5, 3.75, -1.9), (-1, 5.5, 3.75, -1.9))] for e in (0, .14)], 'enam', crease=20); [s.tube([(q * 5.2, 0, -1.7), (q * 5.2, 3.8, -1.7)], .10, 'brass', n=6) for q in (-1, 1)]; [s.blob((x, 3.72, -1.95), .09, 'bulb', n=5, k=3) for x in np.linspace(-5.3, 5.3, 19)]; gauge(s, 0, 5.4, .72, 0, 25)
    elif i == 1:
        [s.blob((1.95 * math.cos(q) if abs(q) < 9 else 0, 2.45 + 1.95 * math.sin(q), -.22), .15, 'bulb', n=6, k=4) for q in np.linspace(0, math.pi, 9)]; [s.blob((q * 1.98, y, -.22), .15, 'bulb', n=6, k=4) for q in (-1, 1) for y in (.6, 1.3, 2.0)]; s.tube(bend([(-4.6, 5.2, -.2), (-2.4, 6.0, -.2), (0, 6.3, -.2), (2.4, 6.0, -.2), (4.6, 5.2, -.2)], 8), .10, 'neon2', n=5); s.tube(bend([(-4.2, 4.9, -.2), (-2.2, 5.6, -.2), (0, 5.85, -.2), (2.2, 5.6, -.2), (4.2, 4.9, -.2)], 8), .08, 'neon', n=5)
    else:                       # planks on a curve, a rudder that isn't wanted any more, a stern lamp
        for y in np.arange(.5, h, .62):
            [s.box((x, y, -.10), (l, .56, .18), 'plank') for x, l in ((-4.1, 2.9), (3.1, 5.0)) if y < 1.2 or y > 3.0]; s.box((-1.2, y, -.10), (3.0, .56, .18), 'plank') if y > 3.6 else None
        s.tube(bend([(-5.6, h + .2, -.4), (-2.8, h + .9, -.6), (0, h + 1.1, -.7), (2.8, h + .9, -.6), (5.6, h + .2, -.4)], 8), .20, 'gold', n=6); s.box((1.0, 2.4, -.35), (.34, 5.6, .34), 'plank')
        with s.at((3.0, 4.4, -.7)):
            s.tube([(0, .9, .6), (0, 1.0, 0), (0, .8, 0)], .06, 'iron', n=4); s.lathe([(.34, 0), (.42, .1), (.34, .72), (.10, .95)], 'bulb', n=7); s.belt((0, .06, 0), .42, .42, .10, .03, 'iron', n=7); s.belt((0, .70, 0), .36, .36, .10, .03, 'iron', n=7)
