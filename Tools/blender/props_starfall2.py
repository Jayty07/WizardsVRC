"""What fills Starfall Castle (family Starfall, second part): the commons' lounge, the gardens, the grotto and the rooms' own pieces.
Fronts face +Z, wall pieces stand on z = 0. Slots: Paint, Cloth, Glow, Glass, Crystal, Petal, Leaf."""
import math

import numpy as np

from people import dk, lt
from props import prop
from props_green import card, clump, flower, greens
from props_rooms import candle, leg, open_book, paw, shelf
from props_starfall import F, H, TAU, arch_pts, face_up, mats, pt, quadz
from props_street import cog, wheel
from props_town import beam, panes, quad
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec


def star5(r, n=5, inner=.42):
    return [((r if k % 2 == 0 else r * inner) * math.sin(k * math.pi / n), (r if k % 2 == 0 else r * inner) * math.cos(k * math.pi / n)) for k in range(2 * n)]


def crescent(r, t=.30, n=13):
    a = np.linspace(.62, TAU - .62, n); b = np.linspace(TAU - .95, .95, n - 2); return [(r * math.cos(q), r * math.sin(q)) for q in a] + [(r * t + r * .80 * math.cos(q), r * .80 * math.sin(q)) for q in b]


def arcbox(s, r0, r1, y0, y1, a0, a1, mat, n=6, top=None, ends=True):
    """A curved block: r0 to r1, y0 to y1, bearings a0 to a1."""
    A = np.linspace(a0, a1, n + 1); R = [[pt(r0, a, y0), pt(r1, a, y0), pt(r1, a, y1), pt(r0, a, y1)] for a in A]; s.rings(R, mat, crease=20, cap0=ends, cap1=ends)
    if top:
        for a, b in zip(A, A[1:]):
            face_up(s, [pt(r0, a, y1 + .01), pt(r1, a, y1 + .01), pt(r1, b, y1 + .01), pt(r0, b, y1 + .01)], top)


def cushion(s, p, w, h, d, mat, rot=(0, 0, 0)):
    s.blob(p, (w / 2, h / 2, d / 2), mat, n=8, k=5, power=3.4, rot=rot)


# ------------------------------------------------------------------ the commons
@prop(F, 128, ground=-999)
def TapBar(s):
    """The Crystal Tap's bar, a curve of it round the tree at north (radius 24, 58 degrees): a carved front of leaping hares, brass rail, a back wall of bottles and kegs under a root-thatched canopy hung with mugs. Its keeper stands at r 26.3."""
    mats(s, 99); a0, a1, n = -29, 29, 12; arcbox(s, 23.3, 24.3, 0, 1.06, a0, a1, 'darky', n); arcbox(s, 23.05, 24.55, 1.06, 1.20, a0 - .4, a1 + .4, 'wood', n); arcbox(s, 23.2, 23.36, .10, .22, a0, a1, 'gold', n)
    s.tube([pt(22.85, a, .26) for a in np.linspace(a0, a1, 15)], .045, 'brass', n=5); [s.tube([pt(22.85, a, .26), pt(23.3, a, .26)], .03, 'brass', n=4) for a in np.linspace(a0 + 1, a1 - 1, 9)]
    for k, a in enumerate(np.linspace(a0 + 3, a1 - 3, 9)):
        with s.at(pt(23.27, a, .62), (0, a + 180, 0)):
            s.slab(star5(.24) if k % 2 else crescent(.24), .06, 'gold', rot=(0, 0, 30 if k % 2 == 0 else 0))
    arcbox(s, 27.6, 28.3, 0, 1.0, a0 + 2, a1 - 2, 'darky', n); arcbox(s, 28.1, 28.35, 1.0, 3.5, a0 + 2, a1 - 2, 'dark', n)
    for j, y in enumerate((1.02, 1.75, 2.48)):
        arcbox(s, 27.55, 28.15, y - .06, y, a0 + 2, a1 - 2, 'wood', n)
        for k in range(26):
            a = a0 + 3.2 + (a1 - a0 - 6.4) * k / 25; q = (k * 7 + j * 5) % 9
            if 11 < k < 14 and j < 2:
                continue
            with s.at(pt(27.85, a, y)):
                m = ('b0', 'b1', 'b2', 'b4', 'b5', 'glass', 'red')[q % 7]; h = .30 + .05 * (q % 4); s.lathe([(.075, 0), (.085, .03), (.085, h * .6), (.035, h * .8), (.035, h), (.045, h + .03)], m, n=6)
    for k, a in enumerate((-2.4, 2.4)):                # two kegs in the middle, their taps
        with s.at(pt(27.7, a, 1.62), (90, a, 0)):
            s.lathe([(.44, -.55), (.55, -.2), (.55, .2), (.44, .55)], 'woody', n=11); [s.belt((0, y, 0), q, q, .07, .02, 'iron', n=11) for y, q in ((-.4, .50), (.4, .50))]
        p = pt(27.1, a, 1.45); s.tube([p, p + pt(-.2, a, 0), p + pt(-.24, a, -.14)], .035, 'brass', n=5); s.blob(p + pt(-.16, a, .12), (.04, .08, .04), 'red', n=5, k=3)
    for a in (a0 + 1, -10, 10, a1 - 1):                 # posts like young trees, a canopy of shingle and leaves
        s.tube(bend([pt(24.0, a, 1.2), pt(24.15, a, 2.6), pt(24.7, a, 3.9)], 3), [.13, .11, .11, .14], 'darkt', n=6); s.tube(bend([pt(28.3, a, 0), pt(28.4, a, 2.4), pt(27.8, a, 4.5)], 3), [.17, .14, .13, .14], 'darkt', n=6)
    A = np.linspace(a0 - 1, a1 + 1, n + 1)
    for (r0, y0), (r1, y1) in (((22.6, 3.75), (25.6, 4.95)), ((25.6, 4.95), (29.4, 4.05))):
        for a, b in zip(A, A[1:]):
            P = [pt(r0, a, y0), pt(r1, a, y1), pt(r1, b, y1), pt(r0, b, y0)]; quadz(s, P, 'troof', (0, 1, 0)); quadz(s, [np.array(p) - [0, .12, 0] for p in P], 'dark', (0, -1, 0))
    s.tube([pt(22.6, a, 3.72) for a in A], .10, 'moss', n=5); [s.blob(pt(22.6, a, 3.66), (.22, .16, .20), 'leaf', n=5, k=3) for a in np.linspace(a0, a1, 21)]; [s.blob(pt(22.5, a, 3.52), (.09, .09, .09), 'petal', n=5, k=3) for a in np.linspace(a0 + 1, a1 - 1, 15)]
    for k, a in enumerate(np.linspace(a0 + 2, a1 - 2, 11)):
        p = pt(23.6, a, 3.86); s.tube([p, p - [0, .55 + .1 * (k % 2), 0]], .012, 'rope', n=3); q = p - [0, .68 + .1 * (k % 2), 0]
        if k % 2:
            s.blob(q, (.13, .17, .13), 'lampg', n=6, k=4); s.spike(q + [0, .12, 0], q + [0, .24, 0], .13, 'gold', n=6, steps=1)
        else:
            s.lathe([(.07, 0), (.08, .02), (.075, .16)], 'brass', n=7) if False else s.tube([q - [0, .08, 0], q + [0, .10, 0]], .075, 'brass', n=7)


@prop(F, 64, ground=None)
def TapSign(s):
    """The Crystal Tap's sign: a tankard with a crystal for its foam, on a crescent of oak, 2.6 wide. Hangs from y 0."""
    mats(s, 99); [s.tube([(q * .8, 0, 0), (q * .8, -.45, 0)], .025, 'iron', n=4) for q in (-1, 1)]; s.slab([(-1.3, -.55), (1.3, -.55), (1.4, -1.0), (1.05, -1.75), (0, -2.05), (-1.05, -1.75), (-1.4, -1.0)], .14, 'dark'); s.slab([(-1.16, -.66), (1.16, -.66), (1.24, -1.0), (.94, -1.63), (0, -1.90), (-.94, -1.63), (-1.24, -1.0)], .18, 'b4')
    s.lathe([(.34, -1.70), (.38, -1.64), (.34, -1.0), (.38, -.96)], 'brass', n=9); s.ringtube((.44, -1.32, 0), .20, .05, 'brass', n=9, k=4); [s.gem((x, -.78, .06), .13, .5, 'crystal', n=6, rot=(0, 0, r)) for x, r in ((-.2, 14), (.02, 0), (.22, -16))]


@prop(F, 128)
def FirePit(s):
    """A round pit to talk in: a ring of deep curved sofa (r 2.2 to 3.4, open at +z), heaped with cushions, a rug, a stone bowl of fire in the middle. Slots Cloth, Paint (two colours of cushion), Flame."""
    mats(s, 99); s.rings([s.ring((0, y, 0), q, q, 18) for y, q in ((.0, 2.3), (.035, 2.25))], 'tcloth', cap0=False)
    for a0, a1 in ((25, 125), (127, 233), (235, 335)):
        arcbox(s, 2.15, 3.45, 0, .22, a0, a1, 'darky', 7); arcbox(s, 2.20, 3.10, .20, .48, a0 + .6, a1 - .6, 'cloth', 7); n = 3
        for k in range(n):
            a = lerp(a0, a1, (k + .5) / n); w = math.radians((a1 - a0) / n) * 2.7
            with s.at(pt(2.66, a, .52), (0, a, 0)):
                cushion(s, (0, .02, 0), w * .98, .24, .86, 'cloth')
            with s.at(pt(3.24, a, .80), (0, a, 0)):
                cushion(s, (0, .06, 0), w * 1.02, .78, .36, 'cloth', (-10, 0, 0))
            with s.at(pt(2.95, a + 9, .76), (0, a + 14 * (-1) ** k, 0)):
                cushion(s, (0, .05, 0), .52, .48, .20, 'pad', (-24, 0, 12 * (-1) ** k))
    s.lathe([(.95, 0), (1.05, .10), (.80, .22), (.70, .36), (.92, .52), (.98, .62), (.80, .64), (.72, .50)], 'trim2', n=12, cap1='coal')
    for k in range(6):
        a = k * TAU / 6; s.tube([(.6 * math.cos(a), .50, .6 * math.sin(a)), (.10 * math.cos(a + .4), .86, .10 * math.sin(a + .4))], [.09, .07], 'darkt', n=5)
    [s.blob((.86 * math.cos(a), .36, .86 * math.sin(a)), (.13, .13, .06), 'gold', n=6, k=3, rot=(0, 90 - math.degrees(a), 0)) for a in np.linspace(0, TAU, 9)[:-1]]


@prop(F, 64)
def MarshStick(s):
    """A toasting stick with a marshmallow on it, 1.1 m, lying along +z from its grip at the origin."""
    mats(s, 99); s.tube([(0, 0, -.1), (0, .01, .5), (.01, 0, .98)], [.018, .014, .010], 'darkt', n=5); s.lathe([(.05, 0), (.055, .03), (.055, .10), (.045, .13)], 'white', n=8) if False else s.blob((.01, 0, .99), (.045, .045, .06), 'white', n=7, k=4, power=3)


@prop(F, 128, ground=-999)
def Bandstand(s):
    """The commons' stage at north (r 24 to 32, 40 degrees): a low half-moon of boards in front of a great scallop shell, footlights along its lip, curtains either side; the screen hangs 7.4 x 4.2 in the shell's middle."""
    mats(s, 5); A = np.linspace(-20, 20, 9)
    for a, b in zip(A, A[1:]):
        P = [pt(24, a, .6), pt(32, a, .6), pt(32, b, .6), pt(24, b, .6)]; face_up(s, P, 'twood')
    arcbox(s, 23.7, 24.05, 0, .66, -20.3, 20.3, 'gold', 8); [s.blob(pt(23.6, a, .74), (.12, .14, .12), 'lampg', n=6, k=4) for a in np.linspace(-18, 18, 11)]; arcbox(s, 23.8, 32, 0, .59, -20.4, -20, 'darky', 1); arcbox(s, 23.8, 32, 0, .59, 20, 20.4, 'darky', 1)
    n = 14; c = np.array([0, .6, 29.5])
    for k in range(n):          # the shell's ribs, fluted, curling over the stage
        t0, t1 = math.pi * k / n, math.pi * (k + 1) / n; f = lambda t, u: c + np.array([math.cos(t) * (1.0 + 7.4 * u), math.sin(t) * (1.0 + 7.0 * u), 2.6 * math.sin(u * 2.2) - 4.6 * u ** 3]); m = (t0 + t1) / 2
        U = (0, .3, .6, .85, 1.0); L = [[f(t0, u), f(m, u) * [1, 1, 1] + np.array([0, 0, .55 * u]), f(t1, u)] for u in U]
        for q0, q1 in zip(L, L[1:]):
            for j in (0, 1):
                quadz(s, [q0[j], q0[j + 1], q1[j + 1], q1[j]], ('pad', 'white')[k % 2], (0, -.2, -1)); quadz(s, [q0[j], q0[j + 1], q1[j + 1], q1[j]], 'b4', (0, .2, 1))
        s.blob(f(m, 1.0) + [0, 0, .2], (.62, .62, .34), 'gold' if k % 2 else 'pad', n=7, k=4)
    [s.tube([f_ for f_ in bend([(q * 7.6, .6, 27.6), (q * 7.9, 3.4, 28.2), (q * 7.0, 6.2, 28.0)], 4)], [.62, .5, .42, .5, .7], 'cloth', n=8) for q in (-1, 1)]; [s.belt((q * 7.85, 2.6, 28.1), .52, .52, .18, .05, 'gold', n=9) for q in (-1, 1)]


@prop(F, 64, ground=None)
def ScreenFrame(s):
    """A gilt frame for a screen 7.4 x 4.2, stars at its corners. Centred, facing +z."""
    mats(s, 99); w, h = 3.7, 2.1; s.box((0, 0, -.10), (7.5, 4.3, .10), 'night'); [s.box((0, q * (h + .14), 0), (7.9, .28, .24), 'gold', bevel=.03) for q in (-1, 1)]; [s.box((q * (w + .14), 0, 0), (.28, 4.2, .24), 'gold', bevel=.03) for q in (-1, 1)]; [s.slab(star5(.46), .18, 'gold', c=(q * (w + .14), g * (h + .14), .08)) for q in (-1, 1) for g in (-1, 1)]; s.slab(crescent(.52), .16, 'gold', c=(0, h + .42, .06), rot=(0, 0, 90))


@prop(F, 64, ground=None, n=2)
def MirrorBig(s, i):
    """A great mirror's frame: 0 a wide one, glass 6 x 3.2, with silver birds holding ribbons, 1 a tall one, glass 2.4 x 3.4, ringed with moons. The glass's middle at the origin, facing +z."""
    mats(s, 99); w, h = ((3.0, 1.6), (1.2, 1.7))[i]; s.box((0, 0, -.12), (2 * w + .2, 2 * h + .2, .10), 'dark'); m = ('steel', 'gold')[i]
    for q in (-1, 1):
        s.tube(bend([(-w - .1, q * (h + .12), 0), (0, q * (h + .30), .05), (w + .1, q * (h + .12), 0)], 8), .13, m, n=6); s.tube(bend([(q * (w + .12), -h - .1, 0), (q * (w + .26), 0, .04), (q * (w + .12), h + .1, 0)], 6), .13, m, n=6)
        for g in (-1, 1):
            s.blob((q * (w + .14), g * (h + .14), .03), (.24, .24, .14), m, n=8, k=4); s.gem((q * (w + .14), g * (h + .14), .16), .10, .22, 'crystal', n=6)
    if i == 0:
        for q in (-1, 1):
            with s.at((q * 1.0, h + .62, .06), (0, 0, q * -12), (q, 1, 1) if q > 0 else (1, 1, 1)):
                g = 1 if q > 0 else -1; s.blob((g * .10, 0, 0), (.34, .16, .14), m, n=8, k=4); s.blob((g * -.26, .16, 0), (.12, .12, .11), m, n=7, k=4); s.spike((g * -.34, .16, 0), (g * -.52, .10, 0), .05, 'gold', n=4, steps=1); s.slab([(0, 0), (g * .62, .44), (g * .52, .06), (g * .20, -.10)], .06, m, c=(0, .06, .08)); s.slab([(0, 0), (g * .44, .10), (g * .42, -.12)], .05, m, c=(g * .38, -.02, 0))
        s.slab(star5(.36, 6), .12, 'gold', c=(0, h + .62, .05))
    else:
        [s.slab(crescent(.20), .10, 'gold', c=(q * (w + .30), y, .06), rot=(0, 0, 0 if q > 0 else 180)) for q in (-1, 1) for y in (-1.0, 0, 1.0)]; s.slab(star5(.34, 8, .5), .12, 'gold', c=(0, h + .52, .05))


@prop(F, 64)
def WallNiche(s):
    """An alcove's bench for the foot of a garden wall: 3.6 wide, 2.7 high, a scallop over it, cushions, ferns. Stands on z 0, comes out .9. Slot Paint."""
    mats(s, 99); s.box((0, .22, .48), (3.4, .44, .92), 'trim2', bevel=.03); s.box((0, .47, .48), (3.6, .10, 1.0), 'trim2', bevel=.02); P = arch_pts(0, 3.0, .5, 2.2, 'round', 9); s.tube([(x, y, .10) for x, y in P], .16, 'trim2', n=5); quadz(s, [(x, y, .03) for x, y in P], 'b4', (0, 0, 1))
    for k in range(7):
        a = math.pi * (k + .5) / 7; s.spike((0, 1.25, .06), (1.36 * math.cos(a), 1.25 + 1.36 * math.sin(a), .16), .22, 'white', n=5, steps=2) if False else s.tube([(0, 1.3, .06), (.7 * math.cos(a), 1.3 + .7 * math.sin(a), .10), (1.30 * math.cos(a), 1.3 + 1.26 * math.sin(a), .06)], [.05, .16, .20], 'white', n=5)
    [cushion(s, (x, .60, .50), 1.0, .20, .80, 'pad') for x in (-1.1, 0, 1.1)]; [cushion(s, (q * 1.3, .84, .30), .5, .46, .2, 'gold', (-18, q * -14, 0)) for q in (-1, 1)]; [clump(s, (q * 1.95, 0, .4), .7, n=9, b=4) for q in (-1, 1)]


@prop(F, 64, n=3)
def FloorCushion(s, i):
    """A cushion to flop on, a metre or so across: 0 round and tufted, 1 square with tassels, 2 a heap of them. Slots Paint, Cloth."""
    mats(s, 99)
    if i == 0:
        s.blob((0, .17, 0), (.55, .18, .55), 'pad', n=12, k=5, power=2.6); s.blob((0, .33, 0), (.06, .04, .06), 'gold', n=6, k=3); [s.tube([(.06 * math.cos(a), .335, .06 * math.sin(a)), (.50 * math.cos(a), .27, .50 * math.sin(a))], .012, 'gold', n=3) for a in np.linspace(0, TAU, 9)[:-1]]
    elif i == 1:
        cushion(s, (0, .15, 0), 1.0, .30, 1.0, 'cloth', (0, 12, 0)); [s.spike((q * .36, .15, g * .36), (q * .52, .04, g * .52), .05, 'gold', n=5, steps=1) for q in (-1, 1) for g in (-1, 1)]
    else:
        for k, (x, y, z, rx, ry, rz, m) in enumerate(((0, .15, 0, 0, 10, 0, 'pad'), (.72, .15, .2, 0, 50, 0, 'cloth'), (-.62, .15, .36, 0, -30, 0, 'gold'), (.18, .15, .74, 0, 0, 0, 'cloth'), (.30, .44, .30, 6, 30, 4, 'pad'), (-.34, .42, .10, -20, -20, 10, 'cloth'), (.05, .52, -.30, -50, 5, 0, 'pad'), (.68, .50, -.12, -40, 40, 8, 'gold'))):
            cushion(s, (x, y, z), .86, .28, .86, m, (rx, ry, rz))


# ------------------------------------------------------------------ the gardens
@prop(F, 64, ground=None)
def CanalBridge(s):
    """A humped bridge over the canal at north: 8 m wide, from r 41.6 to 48.4 at y 0, a metre high in the middle, fish for newels, lanterns."""
    mats(s, 4); Z = np.linspace(41.4, 48.6, 9); y = lambda z: .95 * math.sin((z - 41.4) / 7.2 * math.pi)
    for a, b in zip(Z, Z[1:]):
        quadz(s, [(-4, y(a), a), (4, y(a), a), (4, y(b), b), (-4, y(b), b)], 'tpave', (0, 1, 0))
    for q in (-1, 1):
        s.rings([[(q * 4.0, y(z) - .5, z), (q * 4.55, y(z) - .5, z), (q * 4.55, y(z) + .85, z), (q * 4.0, y(z) + .85, z)][::q] for z in Z], 'tstone', crease=30); s.tube([(q * 4.28, y(z) + .92, z) for z in Z], .20, 'ttrim', n=5)
        V = [(z, -1.9 + 2.0 * math.sin(math.acos(max(-1, min(1, (z - 45) / 3.1)))) ** .9) for z in np.linspace(42, 48, 9)]
        for (z0, y0), (z1, y1) in zip(V, V[1:]):
            quadz(s, [(q * 4.5, y0, z0), (q * 4.5, y1, z1), (q * 4.5, y((z1)) - .5, z1), (q * 4.5, y(z0) - .5, z0)], 'tstone', (q, 0, 0))
        for z in (41.6, 48.4):
            with s.at((q * 4.28, .8, z), (0, 180 if z < 45 else 0, 0)):
                s.box((0, .1, 0), (.8, 1.0, .8), 'ttrim', bevel=.03); s.tube(bend([(0, .6, .14), (0, 1.15, .22), (0, 1.5, -.04), (0, 1.95, -.26)], 5), [.22, .27, .22, .15, .10, .05], 'trim2', n=7); s.slab([(0, 0), (.30, .34), (0, .20), (-.30, .34)], .06, 'gold', c=(0, 1.95, -.26)); [s.blob((g * .18, .86, .34), .05, 'ink', n=5, k=3) for g in (-1, 1)]; s.slab([(0, 0), (.34, -.10), (.26, -.30)], .05, 'gold', c=(.16, 1.16, .16)); s.slab([(0, 0), (-.34, -.10), (-.26, -.30)], .05, 'gold', c=(-.16, 1.16, .16))
    for (z0, y0), (z1, y1) in zip(V, V[1:]):
        quadz(s, [(-4.5, y0, z0), (4.5, y0, z0), (4.5, y1, z1), (-4.5, y1, z1)], 'tstone', (0, -1, 0))


@prop(F, 16, ground=-999)
def CanalWater(s):
    """The canal's water, an eighth of the ring (r 42 to 48) at y 0. Slot tile Water."""
    mats(s, 3); [face_up(s, [pt(r, a, 0), pt(r + 3, a, 0), pt(r + 3, a + 5.625, 0), pt(r, a + 5.625, 0)], 'twater') for r in (42, 45) for a in np.arange(0, 45, 5.625)]


@prop(F, 64, n=2, ground=None)
def Lilies(s, i):
    """Lily pads and their flowers, 2.6 m across, on the water. Slot Petal."""
    mats(s, 99)
    for k in range(6 + i * 2):
        a = k * 2.4 + i; q = .42 * math.sqrt(k + .4); r = .24 + .10 * (k % 3); c = (q * math.cos(a), .015 + .004 * k, q * math.sin(a)); n = 9; P = [(c[0] + r * math.cos(t), c[1], c[2] + r * math.sin(t)) for t in np.linspace(a + .3, a + TAU - .3, n)] + [c]; face_up(s, P, 'moss')
        if k % 3 == 0:
            [s.slab([(0, 0), (.06, .10), (0, .22), (-.06, .10)], .012, 'petal', c=(c[0], .03, c[2]), rot=(-52, t, 0)) for t in range(0, 360, 60)]; [s.slab([(0, 0), (.045, .08), (0, .17), (-.045, .08)], .012, 'white', c=(c[0], .05, c[2]), rot=(-24, t, 0)) for t in range(30, 390, 72)]; s.blob((c[0], .08, c[2]), .04, 'gold', n=5, k=3)


@prop(F, 48, n=2)
def Koi(s, i):
    """A koi, .7 long, nose +z."""
    mats(s, 99); s.paint('koi', 'plain', (C(1, .46, .16), C(1, .96, .90))[i], brush=.5); s.tube([(0, 0, .34), (.01, .01, .16), (.03, .01, -.06), (-.02, 0, -.26)], [.04, .095, .085, .03], 'koi', n=7, flat=(.8, 1.1)); s.slab([(0, 0), (.13, -.18), (0, -.10), (-.13, -.18)], .016, 'white', c=(-.02, 0, -.26), rot=(90, 0, 0)); [s.slab([(0, 0), (q * .15, -.04), (q * .10, -.13)], .014, 'white', c=(q * .07, -.02, .12), rot=(90, 0, 0)) for q in (-1, 1)]; s.blob((.02, .07, .08), (.05, .03, .09), 'red' if i else 'white', n=6, k=3)


@prop(F, 64)
def SwanBoat(s):
    """A boat like a sleeping swan to drift round the canal in: 3 m long, two seats, prow +z. Slot Paint."""
    mats(s, 99); s.rings([[(x * w, y, z) for x, y in ((-1, .55), (-.92, .16), (-.45, -.14), (0, -.2), (.45, -.14), (.92, .16), (1, .55))] for z, w in ((-1.55, .22), (-1.1, .62), (-.3, .82), (.5, .76), (1.1, .48), (1.45, .14))], 'white', closed=False, cap0=False, cap1=False, crease=60); s.rings([[(x * w, y, z) for x, y in ((1, .55), (.86, .14), (.4, -.06), (0, -.1), (-.4, -.06), (-.86, .14), (-1, .55))] for z, w in ((-1.5, .17), (-1.05, .56), (-.3, .76), (.5, .70), (1.05, .42), (1.4, .10))], 'wood', closed=False, cap0=False, cap1=False, crease=60)
    s.tube(bend([(0, .35, 1.25), (0, .95, 1.55), (0, 1.5, 1.30), (0, 1.62, 1.0), (0, 1.40, .86)], 8), [.20, .17, .14, .12, .11, .11, .13, .14, .11], 'white', n=7); s.spike((0, 1.42, .92), (0, 1.16, .74), .07, 'gold', n=5, steps=1); [s.tube([(q * .11, 1.50, .92), (q * .13, 1.47, .85)], .018, 'ink', n=4) for q in (-1, 1)]
    for q in (-1, 1):
        for k in range(4):
            s.slab([(0, 0), (.9 - .14 * k, .10), (1.05 - .16 * k, .34), (.3, .40)], .05, 'white', c=(q * (.80 - .03 * k), .42 + .13 * k, .55 - .08 * k), rot=(0, 90, q * -(16 + 7 * k)))
    for z in (-.62, .34):
        s.box((0, .22, z), (1.2, .10, .46), 'dark', bevel=.02); cushion(s, (0, .33, z), 1.15, .16, .46, 'pad')
    [s.spike((x * .5, .45, -1.38), (x, .95 - abs(x) * .4, -1.86), .13, 'white', n=5, steps=2) for x in (-.36, 0, .36)]


@prop(F, 64)
def Hammock(s):
    """A striped hammock between two leaning posts hung with lanterns: 4.4 m along x, its middle .55 up. Slot Cloth, Paint."""
    mats(s, 99)
    for q in (-1, 1):
        s.tube(bend([(q * 2.1, 0, 0), (q * 2.35, 1.1, 0), (q * 2.2, 2.5, 0)], 4), [.17, .13, .11, .10, .13], 'darkt', n=6); s.blob((q * 2.1, .06, 0), (.34, .14, .30), 'rock', n=7, k=3); s.tube(bend([(q * 2.2, 2.42, 0), (q * 1.9, 2.70, 0), (q * 1.66, 2.46, 0)], 3), [.07, .06, .05, .03], 'darkt', n=5); s.blob((q * 1.66, 2.2, 0), (.13, .17, .13), 'lampg', n=6, k=4); s.tube([(q * 2.26, 1.70, 0), (q * 1.55, 1.16, 0)], .03, 'rope', n=4); [s.tube([(q * 1.75, 1.32, 0), (q * 1.40, 1.02, g * .5)], .016, 'rope', n=3) for g in (-1, 0, 1)]
    n = 8; X = np.linspace(-1.45, 1.45, n + 1); f = lambda x, z: (x, 1.02 - .48 * math.cos(x / 1.45 * math.pi / 2) + .22 * (abs(z) / .55) ** 2 * (1 - .3 * abs(x)), z * (1 + .25 * math.cos(x)))
    for a, b, k in zip(X, X[1:], range(n)):
        for z0, z1 in ((-.55, 0), (0, .55)):
            P = [f(a, z0), f(b, z0), f(b, z1), f(a, z1)]; m = ('cloth', 'white')[k % 2]; quadz(s, P, m, (0, 1, 0)); quadz(s, [np.array(p) - [0, .02, 0] for p in P], m, (0, -1, 0))
    cushion(s, (-1.0, .86, 0), .5, .18, .7, 'pad', (0, 0, -24)); [s.tube([f(x, q * .55) for x in X], .03, 'rope', n=4) for q in (-1, 1)]


@prop(F, 64)
def SwingFrame(s):
    """The frame of a garden swing: two arches of plaited willow in flower, a beam at 3.2 for the seat to hang from. Slot Petal."""
    mats(s, 99)
    for q in (-1, 1):
        s.tube(bend([(q * 1.7, 0, -1.0), (q * 1.55, 2.0, -.6), (q * 1.5, 3.25, 0), (q * 1.55, 2.0, .6), (q * 1.7, 0, 1.0)], 10), [.13, .11, .10, .09, .09, .11, .09, .09, .10, .11, .13], 'darkt', n=6)
        for k in range(9):
            u = (k + .5) / 9; p = bend([(q * 1.7, 0, -1.0), (q * 1.55, 2.0, -.6), (q * 1.5, 3.25, 0), (q * 1.55, 2.0, .6), (q * 1.7, 0, 1.0)], 9)[k]; s.blob(np.array(p) + [q * .04, 0, 0], (.17, .15, .17), 'leaf', n=5, k=3); s.blob(np.array(p) + [q * .16, .05, .05], (.08, .08, .08), 'petal', n=5, k=3)
    s.tube([(-1.7, 3.2, 0), (1.7, 3.2, 0)], .12, 'darkt', n=6)


@prop(F, 64, ground=None)
def SwingSeat(s):
    """The swing's seat, hung from the origin: a cushioned bench 2.2 wide, 2.55 down, on ropes. Slot Paint."""
    mats(s, 99); [s.tube([(q * 1.05, 0, 0), (q * 1.05, -1.5, 0), (q * 1.05, -2.5, g * .30)], .026, 'rope', n=4) for q in (-1, 1) for g in (-1, 1)]; s.box((0, -2.56, 0), (2.3, .10, .80), 'wood', bevel=.02); cushion(s, (0, -2.42, .02), 2.1, .20, .74, 'pad'); s.box((0, -2.02, -.40), (2.3, .72, .08), 'wood', rot=(-12, 0, 0), bevel=.02); [cushion(s, (x, -2.10, -.26), .62, .52, .18, m, (-16, 0, 0)) for x, m in ((-.7, 'gold'), (0, 'pad'), (.7, 'gold'))]


@prop(F, 128, ground=-999)
def HotSpring(s):
    """A hot spring among boulders, 9 x 7: the pool at y -.15 (its water's another piece), a ledge to sit on all round .55 under, a bamboo spout over a stone bowl, stepping stones, towels."""
    mats(s, 3); n = 16; A = np.linspace(0, TAU, n + 1)[:-1]; e = lambda a, k: np.array([(4.5 + .4 * math.sin(3 * a + 1)) * k * math.cos(a), 0, (3.4 + .35 * math.sin(2 * a)) * k * math.sin(a)]); prof = [(1.0, .06), (.94, .04), (.92, -.70), (.70, -.74), (.68, -1.15), (.02, -1.2)]
    for (k0, y0), (k1, y1) in zip(prof, prof[1:]):
        for i in range(n):
            a, b = A[i], A[(i + 1) % n]; P = [e(a, k0) + [0, y0, 0], e(b, k0) + [0, y0, 0], e(b, k1) + [0, y1, 0], e(a, k1) + [0, y1, 0]]; quadz(s, P, 'trim2' if k0 > .9 else 'tbed', (0, 1, 0) if abs(y0 - y1) < .2 else -e((a + b) / 2, 1))
    r = np.random.default_rng(3)
    for i in range(22):
        a = i * TAU / 22; g = r.uniform(.45, .95)
        if 1.35 < a < 1.8:
            continue
        s.blob(e(a, 1.10) + [0, .12 * g, 0], (g, g * r.uniform(.5, .95), g * .9), 'rock', n=7, k=4, power=2.5, crease=28)
    with s.at((-3.6, 0, -2.6), (0, 40, 0)):
        s.tube([(0, 0, -.6), (0, 1.5, -.6)], .10, 'moss', n=6); s.tube([(0, 1.25, -.8), (0, 1.0, .7)], .09, 'moss', n=6); [s.tube([(0, 1.25 - .17 * k, -.8 + 1.0 * k), (0, 1.24 - .17 * k, -.72 + 1.0 * k)], .11, 'wood', n=6) for k in (0, 1)]
    for k in range(3):
        s.box((3.9 + .1 * k, .75 + .16 * k, 2.5), (.7, .14, .5), ('white', 'pad', 'white')[k], rot=(0, 20 * k, 0), bevel=.03)
    [clump(s, e(a, 1.28), .8, n=8, b=4) for a in (.6, 2.2, 3.4, 4.4, 5.6)]


@prop(F, 16, ground=-999)
def SpringWater(s):
    """The hot spring's water (tile Water), milky, at y 0."""
    mats(s, 1.6); n = 16; A = np.linspace(0, TAU, n + 1)
    for a, b in zip(A, A[1:]):
        e = lambda t, k: ((4.5 + .4 * math.sin(3 * t + 1)) * k * math.cos(t), 0, (3.4 + .35 * math.sin(2 * t)) * k * math.sin(t)); face_up(s, [e(a, .95), e(b, .95), e(b, .5), e(a, .5)], 'twater'); face_up(s, [e(a, .5), e(b, .5), (0, 0, 0)], 'twater')


@prop(F, 64, n=4)
def Topiary(s, i):
    """A hedge clipped into a beast sitting on its tub, 2.6 to 3.4 m: 0 a fox, 1 a hare, 2 an owl, 3 a bear. Slots Leaf (its leaves), Paint (the tub)."""
    mats(s, 99); s.box((0, .32, 0), (1.3, .64, 1.3), 'paint', bevel=.03); s.box((0, .66, 0), (1.45, .12, 1.45), 'gold', bevel=.02); g = 'leaf'; b = lambda c, r, **k: s.blob(c, r, g, n=9, k=5, crease=30, **k)
    b((0, 1.35, 0), (.62, .72, .56)); b((0, 2.25, .12), (.46, .44, .44))
    if i == 0:
        s.spike((0, 2.16, .40), (0, 2.02, .96), .24, g, n=7, steps=1); [s.spike((q * .26, 2.5, .05), (q * .34, 3.05, -.05), .20, g, n=5, steps=1) for q in (-1, 1)]; s.tube(bend([(.3, .95, -.4), (.95, 1.1, -.5), (1.1, 1.8, -.4), (.95, 2.3, -.35)], 5), [.20, .28, .34, .32, .22, .05], g, n=7)
    elif i == 1:
        b((0, 2.15, .42), (.26, .22, .22)); [s.tube(bend([(q * .18, 2.6, 0), (q * .26, 3.1, -.05), (q * (.30 if q > 0 else .62), 3.5 if q > 0 else 3.2, -.02)], 3), [.13, .17, .15, .04], g, n=6) for q in (-1, 1)]; b((0, 1.0, -.6), (.24, .24, .22))
    elif i == 2:
        [s.blob((q * .19, 2.32, .46), (.17, .17, .08), 'gold', n=9, k=3) for q in (-1, 1)]; s.spike((0, 2.22, .52), (0, 2.05, .66), .08, 'gold', n=4, steps=1); [s.spike((q * .30, 2.56, .05), (q * .52, 2.95, 0), .15, g, n=5, steps=1) for q in (-1, 1)]; [b((q * .58, 1.35, -.02), (.20, .60, .42)) for q in (-1, 1)]
    else:
        b((0, 2.12, .46), (.24, .20, .24)); [b((q * .36, 2.62, 0), (.18, .18, .12)) for q in (-1, 1)]; [b((q * .58, 1.55, .26), (.20, .46, .22), rot=(-30, 0, q * 20)) for q in (-1, 1)]
    [s.blob((q * .16, 2.34, .50 if i != 2 else .54), .055, 'ink', n=6, k=3) for q in (-1, 1)]; [b((q * .34, .92, .44), (.24, .22, .32)) for q in (-1, 1)]


@prop(F, 128, ground=-999)
def CarouselBase(s):
    """The carousel's round step and its still middle: r 5.2, .35 high; a mirrored drum, an organ's pipes."""
    mats(s, 4); s.lathe([(5.5, 0), (5.5, .16), (5.2, .18), (5.2, .34)], 'ttrim', n=22); s.rings([s.ring((0, .345, 0), q, q, 22) for q in (5.2, .02)], 'twood', cap0=False, cap1=False) if False else [face_up(s, [(5.2 * math.cos(a), .35, 5.2 * math.sin(a)), (5.2 * math.cos(b), .35, 5.2 * math.sin(b)), (1.5 * math.cos(b), .35, 1.5 * math.sin(b)), (1.5 * math.cos(a), .35, 1.5 * math.sin(a))], 'twood') for a, b in zip(np.linspace(0, TAU, 23), np.linspace(0, TAU, 23)[1:])]
    s.rings([s.ring((0, y, 0), q, q, 10) for y, q in ((.3, 1.55), (.6, 1.4), (3.3, 1.4), (3.6, 1.6))], 'b4', crease=20)
    for k in range(10):
        a = (k + .5) * TAU / 10
        with s.at((1.36 * math.cos(a), 1.95, 1.36 * math.sin(a)), (0, 90 - math.degrees(a), 0)):
            s.box((0, 0, 0), (.62, 1.9, .06), 'steel' if k % 2 else 'gold', bevel=.02); [s.tube([(x, -.8, .08), (x, -.1 + .5 * (1 - abs(x) * 2.6), .08)], .06, 'brass', n=6) for x in (-.2, 0, .2)] if k % 2 == 0 else None


@prop(F, 128, ground=None)
def CarouselTop(s):
    """What turns: a striped tent on eight barley-sugar poles, its valance of stars and bulbs, y .35 up. Slots Paint, Glow."""
    mats(s, 99); n = 16; A = [k * TAU / n for k in range(n + 1)]
    for k in range(n):
        a, b = A[k], A[k + 1]; m = ('paint', 'white')[k % 2]; f = lambda q, t, y: (q * math.cos(t), y, q * math.sin(t))
        for (q0, y0), (q1, y1) in (((5.4, 3.7), (3.4, 4.7)), ((3.4, 4.7), (1.2, 6.1)), ((1.2, 6.1), (.1, 7.3))):
            quadz(s, [f(q0, a, y0), f(q0, b, y0), f(q1, b, y1), f(q1, a, y1)], m, (math.cos(a), 1, math.sin(a))); quadz(s, [f(q0, a, y0 - .06), f(q0, b, y0 - .06), f(q1, b, y1 - .06), f(q1, a, y1 - .06)], 'b4', (0, -1, 0))
        s.rings([[f(5.42, a, 3.75), f(5.42, b, 3.75), f(5.42, b, 3.2), f(5.42, (a + b) / 2, 2.95), f(5.42, a, 3.2)], [f(5.5, a, 3.75), f(5.5, b, 3.75), f(5.5, b, 3.2), f(5.5, (a + b) / 2, 2.95), f(5.5, a, 3.2)]], ('white', 'paint')[k % 2], crease=20); s.blob(f(5.56, a, 3.22), .10, 'glow', n=6, k=3)
        with s.at(f(5.56, (a + b) / 2, 3.42), (0, 90 - math.degrees((a + b) / 2), 0)):
            s.slab(star5(.17), .05, 'gold')
    s.lathe([(.1, 7.2), (.26, 7.4), (.1, 7.6), (.04, 8.2), (0, 8.3)], 'gold', n=8)
    for k in range(8):
        a = (k + .5) * TAU / 8; p = lambda y: (4.0 * math.cos(a), y, 4.0 * math.sin(a)); s.tube([p(.36), p(4.2)], .055, 'gold', n=6)


@prop(F, 128, n=4, ground=None)
def CarouselBeast(s, i):
    """A carousel beast on its pole (at the origin, saddle top at y 1.0): 0 a leaping fox, 1 a hare, 2 a bear, 3 a seahorse. Nose +z. Slots Paint (its harness)."""
    mats(s, 99); s.paint('hide', 'fur' if i < 3 else 'plain', (C(.92, .50, .20), C(.92, .88, .82), C(.55, .36, .24), C(.36, .72, .80))[i], **(dict(color2=(C(.72, .32, .12), C(.76, .68, .62), C(.40, .25, .17))[i]) if i < 3 else dict(brush=.4))); h = 'hide'
    if i < 3:
        s.rings([s.ring((0, y, 0), a, b, 9) @ np.eye(3) + [0, 0, z] if False else [(a * math.cos(t), y + b * math.sin(t), z) for t in np.linspace(0, TAU, 10)[:-1]] for z, y, a, b in ((-.72, .62, .16, .18), (-.45, .66, .30, .30), (0, .68, .30, .30), (.42, .74, .29, .32), (.66, .86, .20, .24))], h, crease=60); s.tube([(0, .86, .55), (0, 1.12, .80), (0, 1.26, .92)], [.24, .20, .20], h, n=7); s.blob((0, 1.32, .98), (.23, .22, .25), h, n=9, k=5)
        s.spike((0, 1.26, 1.14), (0, 1.20, (1.52, 1.34, 1.36)[i]), (.12, .12, .15)[i], ('white', 'white', 'hide')[i], n=6, steps=1); s.blob((0, 1.22, (1.50, 1.33, 1.36)[i]), .045, 'ink', n=5, k=3); [s.blob((q * .13, 1.38, 1.15), .035, 'ink', n=5, k=3) for q in (-1, 1)]
        [s.spike((q * .14, 1.46, .92), (q * (.20, .16, .24)[i], (1.78, 2.05, 1.62)[i], (.86, .74, .90)[i]), (.09, .08, .10)[i], h, n=5, steps=2) for q in (-1, 1)]
        for q in (-1, 1):
            s.tube(bend([(q * .20, .60, .46), (q * .22, .40, .82), (q * .22, .50, 1.10)], 3), [.13, .10, .08, .09], h, n=6); s.tube(bend([(q * .22, .56, -.50), (q * .24, .28, -.62), (q * .24, .16, -.98)], 3), [.16, .11, .08, .09], h, n=6)
        s.tube(bend([(0, .70, -.70), (0, .90, -1.05), (0, 1.22, -1.20)], 3), ([.10, .18, .16, .03], [.10, .12, .10, .04], [.08, .08, .07, .04])[i], 'white' if i == 1 else h, n=6)
    else:
        s.tube(bend([(0, .10, -.10), (0, -.05, .22), (0, .22, .34), (0, .45, .02), (0, .86, -.10), (0, 1.28, .16), (0, 1.55, .34)], 12), [.03, .05, .07, .09, .12, .18, .24, .27, .26, .23, .19, .18, .17], h, n=8); s.blob((0, 1.62, .42), (.19, .19, .22), h, n=8, k=5); s.tube([(0, 1.58, .56), (0, 1.48, .92)], [.09, .06], h, n=6); [s.blob((q * .15, 1.68, .50), .045, 'ink', n=5, k=3) for q in (-1, 1)]; [s.spike((0, 1.75 - .16 * k, .34 - .10 * k), (0, 1.98 - .20 * k, .18 - .20 * k), .08, 'gold', n=4, steps=1) for k in range(5)]; [s.slab([(0, 0), (.42, .22), (.46, -.02), (.36, -.24)], .04, 'gold', c=(q * .22, .95, -.14), rot=(0, 90 + q * 40, 0)) for q in (-1, 1)]
    cushion(s, (0, 1.00, 0), .56, .16, .62, 'pad'); s.rings([[(x, y, z) for x, y in ((-.36, .46), (-.34, .84), (0, 1.0), (.34, .84), (.36, .46))] for z in (-.28, .28)], 'paint', closed=False, cap0=False, cap1=False, crease=60); [s.tube([(q * .37, .46, -.28), (q * .37, .46, .28)], .03, 'gold', n=4) for q in (-1, 1)]; s.tube([(0, -.5, .10), (0, 3.4, .10)], .05, 'gold', n=7)


@prop(F, 128, ground=None)
def Balloon(s):
    """A hot-air balloon like a ripe pear, moored over the gardens: 9 m across, 14 tall from its basket's floor (y 0). Slots Paint, Glow (the burner)."""
    mats(s, 99); n = 16; prof = [(.9, 4.6), (2.2, 6.2), (3.8, 8.4), (4.5, 10.4), (4.2, 12.4), (2.8, 13.9), (1.0, 14.6), (.02, 14.75)]
    for k in range(n):
        a, b = k * TAU / n, (k + 1) * TAU / n; f = lambda q, t, y: (q * math.cos(t), y, q * math.sin(t))
        for (q0, y0), (q1, y1) in zip(prof, prof[1:]):
            quadz(s, [f(q0, a, y0), f(q0, b, y0), f(q1, b, y1), f(q1, a, y1)], ('paint', 'white', 'gold', 'white')[k % 4], (math.cos((a + b) / 2), (q0 - q1) * .4, math.sin((a + b) / 2)))
        if k % 2 == 0:
            with s.at(f(4.52, (a + b) / 2, 10.4), (0, 90 - math.degrees((a + b) / 2), 0)):
                s.slab(star5(.6), .10, 'gold' if k % 4 else 'b4')
    s.rings([[(x * w, y, z * w) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .85), (.1, .95), (1.05, 1.05), (1.15, 1.12))], 'straw' if False else 'wood', cap1=False, crease=20); s.rings([[(x * w, y, z * w) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for y, w in ((.12, .85), (1.15, 1.0))], 'dark', cap0='dark', cap1=False, crease=20); s.belt((0, 1.12, 0), 1.1, 1.1, .18, .08, 'pad', n=16, power=8)
    [s.tube([(q * 1.0, 1.1, g * 1.0), (q * .62, 4.7, g * .62)], .03, 'rope', n=3) for q in (-1, 1) for g in (-1, 1)]; s.lathe([(.18, 3.0), (.24, 3.1), (.2, 3.5)], 'brass', n=7); s.tube([(0, 3.4, 0), (.05, 3.9, 0), (0, 4.4, 0)], [.16, .13, .01], 'glow', n=6); [s.tube([(q * .8, 2.4, 0), (0, 3.1, 0)], .025, 'iron', n=3) for q in (-1, 1)]
    for a in (.5, 2.4, 4.2, 5.6):
        s.blob((1.22 * math.cos(a), .4, 1.22 * math.sin(a)), (.18, .26, .18), 'sackc' if False else 'cloth', n=6, k=4)


@prop(F, 64)
def MoonSeat(s):
    """A crescent moon to sit in for a picture: 3.4 m, star-hung, on a cloud. Seat at y .95, facing +z. Slots Glow."""
    mats(s, 99); P = crescent(1.75, .34, 17); s.slab(P, .5, 'gold', c=(-.1, 1.95, 0), rot=(0, 0, 28)); s.slab([(x * .93, y * .93) for x, y in P], .56, 'glow', c=(-.1, 1.95, 0), rot=(0, 0, 28)); [s.blob((x, y, z), (r, r * .7, r), 'white', n=8, k=5) for x, y, z, r in ((-1.0, .2, 0, .6), (-.2, .15, .25, .62), (.7, .2, 0, .66), (1.4, .16, .1, .46), (.2, .2, -.4, .6), (-1.6, .12, 0, .36))]
    for x, y, L in ((.9, 3.3, .5), (1.4, 2.8, .7), (.55, 3.6, .9)):
        s.tube([(x, y, 0), (x, y - L, 0)], .01, 'rope', n=3); s.slab(star5(.17), .06, 'lampg', c=(x, y - L - .15, 0))


@prop(F, 64)
def RoseArch(s):
    """An arch of roses over a path: 3.4 wide, 3.6 high. Slot Petal."""
    mats(s, 99); P = arch_pts(0, 3.2, 0, 3.5, 'round', 9)
    for z in (-.5, .5):
        s.tube([(x, y, z) for x, y in P], .07, 'white', n=5)
    for k in range(24):
        u = k / 23; j = u * (len(P) - 1); i = min(len(P) - 2, int(j)); x, y = lerp(np.array(P[i]), np.array(P[i + 1]), j - i); z = (-1) ** k * .3; s.tube([(x, y, -.5), (x, y, .5)], .03, 'white', n=4) if k % 3 == 0 else None; s.blob((x, y, z), (.30, .24, .34), 'leaf', n=6, k=4); s.blob((x * 1.05, y * 1.04 + .06, z * 1.4), (.13, .12, .13), 'petal', n=7, k=3); s.blob((x * .97, y * .98, -z), (.11, .10, .11), 'petal', n=6, k=3)


@prop(F, 64)
def PromLamp(s):
    """The promenade's lamp: a stag beetle climbing a post, three lanterns on its arms, 4.6 m. Slot Glow."""
    mats(s, 99); s.lathe([(.36, 0), (.38, .12), (.22, .30), (.16, .60), (.11, .72)], 'trim2', n=8); s.tube([(0, .7, 0), (0, 2.4, 0), (0, 4.1, 0)], [.10, .075, .06], 'iron', n=6); [s.lathe([(.13, y), (.16, y + .05), (.13, y + .10)], 'gold', n=8) for y in (1.0, 3.2)]
    s.blob((0, 2.0, .13), (.14, .24, .09), 'b4', n=7, k=5); s.blob((0, 2.30, .13), (.09, .10, .08), 'b4', n=6, k=4); [s.tube(bend([(q * .04, 2.38, .16), (q * .15, 2.50, .2), (q * .05, 2.64, .18)], 3), [.025, .025, .02, .005], 'gold', n=4) for q in (-1, 1)]; [s.tube([(q * .10, 2.0 + .12 * j, .12), (q * .24, 2.02 + .14 * j, .08), (q * .13, 1.92 + .14 * j, 0)], .018, 'ink', n=3) for q in (-1, 1) for j in (-1, 0, 1)]
    for k, (a, y) in enumerate(((90, 3.7), (270, 3.7), (0, 4.5))):
        if k < 2:
            d = pt(1, a); s.tube(bend([(0, 3.4, 0), d * .5 + [0, 4.0, 0], d * .72 + [0, 3.95, 0]], 4), .035, 'iron', n=4); p = d * .72 + [0, 3.6, 0]
        else:
            p = np.array([0, 4.45, 0])
        s.lathe([(0, 0), (.01, 0)], 'gold', n=6) if False else None; s.blob(p, (.18, .23, .18), 'glow', n=8, k=5); s.spike(p + [0, .16, 0], p + [0, .36, 0], .20, 'gold', n=7, steps=1); s.blob(p - [0, .22, 0], (.09, .05, .09), 'gold', n=6, k=3)


@prop(F, 64, ground=None)
def Festoon(s):
    """A swag of little lanterns and pennants, 10 m along x, sagging 1.2 from y 0. Slots Glow, Paint."""
    mats(s, 99); n = 14; y = lambda x: -1.2 * (1 - (x / 5) ** 2); s.tube([(x, y(x), 0) for x in np.linspace(-5, 5, 11)], .02, 'rope', n=3)
    for k in range(n):
        x = -5 + 10 * (k + .5) / n
        if k % 2:
            s.blob((x, y(x) - .17, 0), (.10, .13, .10), 'glow', n=6, k=4); s.spike((x, y(x) - .06, 0), (x, y(x) + .02, 0), .09, 'gold', n=5, steps=1)
        else:
            s.slab([(-.17, 0), (.17, 0), (0, -.40)], .02, ('paint', 'gold', 'white', 'paint')[k // 2 % 4], c=(x, y(x), 0))


@prop(F, 64, n=2)
def Picnic(s, i):
    """A picnic on a blanket, 2.8 x 2.4: basket, cakes, a teapot, plates. Slot tile Cloth, Paint."""
    mats(s, 99); face_up(s, [(-1.4, .03, -1.2), (1.4, .03, -1.15), (1.35, .03, 1.2), (-1.4, .03, 1.1)], 'tcloth', [(0, 0), (1.2, 0), (1.2, 1), (0, 1)]); s.rings([s.ring((-.7, y, -.5), a, b, 10) for y, a, b in ((.03, .34, .24), (.34, .42, .30), (.36, .38, .26), (.12, .32, .22))], 'wood', cap1='pad', crease=30); s.ringtube((-.7, .36, -.5), .36, .025, 'wood', n=10, k=4, arc=180)
    for k, (x, z) in enumerate(((.3, -.3), (.55, .45), (-.4, .55), (.95, -.55))):
        s.lathe([(0, 0)], 'white') if False else None
        with s.at((x, .035, z)):
            s.lathe([(.10, 0), (.20, .02), (.20, .035)], 'white', n=10); [(s.lathe([(.12, .035), (.13, .10), (.12, .16)], ('b3', 'blossom', 'b5')[k % 3], n=9), s.lathe([(.125, .15), (.13, .19), (.09, .21)], 'white', n=9), s.blob((0, .24, 0), .03, 'red', n=5, k=3)) if k % 2 == 0 else [s.blob((.07 * math.cos(a), .07, .07 * math.sin(a)), (.05, .045, .05), ('gold', 'red')[k // 2], n=6, k=3) for a in (0, 2.1, 4.2)]]
    with s.at((.0, .04, .05)):
        s.blob((0, .13, 0), (.15, .13, .15), 'paint', n=9, k=5); s.spike((.13, .13, 0), (.30, .24, 0), .04, 'paint', n=5, steps=1); s.ringtube((-.17, .15, 0), .07, .018, 'paint', n=8, k=4); s.blob((0, .27, 0), .035, 'gold', n=5, k=3)
    if i:
        s.tube([(1.1, .0, .9), (1.1, 2.6, .9)], .04, 'white', n=5); s.rings([s.ring((1.1, y, .9), q, q, 10) for y, q in ((2.2, 1.5), (2.5, .9), (2.75, .05))], 'paint', cap0='white', crease=40)


@prop(F, 64, n=3)
def TableSet(s, i):
    """A garden table for four, chairs tucked round: 0 a toadstool with stump stools, 1 iron and glass with a parasol, 2 a cable-drum low table with floor cushions. 2.6 across. Slot Paint."""
    mats(s, 99)
    if i == 0:
        s.tube([(0, 0, 0), (.03, .4, 0), (0, .72, 0)], [.26, .16, .22], 'white', n=8); s.lathe([(.35, .68), (.85, .66), (.90, .74), (.60, .82), (0, .86)], 'paint', n=12); [s.blob((.55 * math.cos(a), .82, .55 * math.sin(a)), (.12, .04, .12), 'white', n=6, k=3) for a in (.3, 1.6, 2.9, 4.4, 5.4)]
    elif i == 1:
        s.lathe([(.35, 0), (.32, .05), (.06, .10), (.05, .70)], 'iron', n=9); s.lathe([(.72, .70), (.75, .73), (.72, .76)], 'glass', n=14); s.ringtube((0, .73, 0), .74, .035, 'gold', n=16, k=4, rot=(90, 0, 0)); s.tube([(0, .7, 0), (0, 2.7, 0)], .035, 'white', n=5)
        for k in range(12):
            a, b = k * TAU / 12, (k + 1) * TAU / 12; f = lambda q, t, y: (q * math.cos(t), y, q * math.sin(t)); P = [f(1.7, a, 2.15), f(1.7, b, 2.15), f(0, b, 2.8)]; m = ('paint', 'white')[k % 2]; quadz(s, P, m, (0, 1, 0)); quadz(s, [np.array(p) - [0, .03, 0] for p in P], m, (0, -1, 0)); s.slab([(-.42, 0), (.42, 0), (.3, -.2), (0, -.28), (-.3, -.2)], .02, m, c=f(1.66, (a + b) / 2, 2.16), rot=(0, 90 - math.degrees((a + b) / 2), 0))
    else:
        s.lathe([(.75, 0), (.75, .06), (.34, .07), (.34, .34), (.75, .35), (.75, .42)], 'woody', n=14); [s.blob((.55 * math.cos(a), .43, .55 * math.sin(a)), .03, 'iron', n=5, k=3) for a in np.linspace(0, TAU, 7)[:-1]]
    for k in range(4):
        a = k * TAU / 4 + .785; p = (1.12 * math.cos(a), 0, 1.12 * math.sin(a))
        with s.at(p, (0, 270 - math.degrees(a), 0)):
            if i == 0:
                s.tube([(0, 0, 0), (0, .42, 0)], [.26, .22], 'darkt', n=8); s.lathe([(.225, .42), (.22, .43)], 'wood', n=8); cushion(s, (0, .47, 0), .46, .12, .46, 'pad')
            elif i == 1:
                [s.tube([(q * .18, 0, g * .18), (q * .16, .42, g * .16)], .02, 'white', n=4) for q in (-1, 1) for g in (-1, 1)]; cushion(s, (0, .45, 0), .48, .10, .48, 'pad'); s.tube(bend([(-.20, .42, -.2), (-.18, .85, -.26), (0, .98, -.28), (.18, .85, -.26), (.20, .42, -.2)], 8), .025, 'white', n=4); s.slab(star5(.14), .02, 'gold', c=(0, .74, -.25))
            else:
                cushion(s, (0, .14, 0), .8, .26, .8, ('pad', 'cloth')[k % 2], (0, 20 * k, 0))
    candle(s, (.1, (.86, .76, .42)[i], .1), .16, .03, 'brass')


@prop(F, 64)
def LogRing(s):
    """A campfire in a ring of stones: 1.8 across, a teepee of logs. Slot Flame isn't its business: the game lights it."""
    mats(s, 99)
    for k in range(9):
        a = k * TAU / 9; s.blob((.82 * math.cos(a), .10, .82 * math.sin(a)), (.20, .15, .18), 'rock', n=6, k=4, power=2.5, crease=28)
    [s.tube([(.55 * math.cos(a), .06, .55 * math.sin(a)), (.05 * math.cos(a + .5), .62, .05 * math.sin(a + .5))], [.085, .06], 'darkt', n=6) for a in np.linspace(0, TAU, 7)[:-1]]; s.lathe([(.7, .02), (.4, .09), (0, .13)], 'ember', n=9, cap0=False)


@prop(F, 64)
def Hedge(s):
    """Four metres of clipped hedge, 1.5 high, with a wavy top and a rose or two. Slots Leaf, Petal."""
    mats(s, 99); X = np.linspace(-2, 2, 6); s.rings([[(x, y + (.10 * math.sin(x * 3) if y > .5 else 0), z) for y, z in ((0, -.42), (0, .42), (1.0, .46), (1.45, .30), (1.52, 0), (1.45, -.30), (1.0, -.46))] for x in X], 'leaf', crease=40)
    for k in range(9):
        s.blob((-1.8 + .45 * k, .5 + .8 * ((k * 5) % 7) / 7, (-1) ** k * .45), (.10, .10, .07), 'petal', n=6, k=3)


@prop(F, 64)
def Wishing(s):
    """A wishing pool: a turtle carrying a shell-shaped basin, coins in it, 2 across. The shell's slot is Paint."""
    mats(s, 99); s.blob((0, .42, 0), (.95, .46, 1.05), 'paint', n=12, k=5); s.lathe([(.30, .80), (.88, .98), (.96, 1.14), (.84, 1.12), (.40, 1.0)], 'white', n=12, cap1='glass'); [s.tube([(.32 * math.cos(a), .84, .32 * math.sin(a)), (.90 * math.cos(a), 1.10, .90 * math.sin(a))], .035, 'gold', n=4) for a in np.linspace(0, TAU, 13)[:-1]]; s.tube([(0, .42, .85), (0, .60, 1.20), (0, .70, 1.42)], [.20, .18, .20], 'trim2', n=7); s.blob((0, .74, 1.48), (.21, .19, .24), 'trim2', n=8, k=5); [s.blob((q * .13, .80, 1.64), .035, 'ink', n=5, k=3) for q in (-1, 1)]; [paw(s, (q * .74, 0, g * .70), .28, 'trim2', 0 if g > 0 else 180) for q in (-1, 1) for g in (-1, 1)]
    [s.blob((.35 * math.cos(k * 2.4) * math.sqrt(k / 7), 1.07, .35 * math.sin(k * 2.4) * math.sqrt(k / 7)), (.06, .015, .06), 'gold', n=6, k=3) for k in range(8)]


@prop(F, 64, ground=None)
def Firefly(s):
    """A firefly the size of a cat, for hanging lights where no lamp would do. Slot Glow."""
    mats(s, 99); s.blob((0, -.10, 0), (.12, .16, .12), 'glow', n=7, k=5); s.blob((0, .10, .02), (.08, .09, .08), 'b4', n=6, k=4); s.blob((0, .22, .05), (.06, .06, .06), 'ink', n=6, k=3); [s.slab([(0, 0), (q * .26, .16), (q * .28, -.04), (q * .10, -.10)], .008, 'white', c=(q * .05, .14, -.05), rot=(0, q * -20, 0)) for q in (-1, 1)]; [s.tube([(q * .03, .26, .06), (q * .09, .38, .10)], .008, 'ink', n=3) for q in (-1, 1)]


# ------------------------------------------------------------------ the rooms
@prop(F, 64)
def TheatreSeat(s):
    """A velvet love seat for the Lantern Theatre: 1.9 wide, a star on its back, cup holders, facing +z (seat .5). Slot Paint."""
    mats(s, 99); s.box((0, .20, 0), (1.7, .34, .8), 'darky', bevel=.02); cushion(s, (0, .46, .04), 1.66, .24, .84, 'pad'); P = [(-.90, 0), (.90, 0), (.95, .70), (.62, .98), (.0, 1.12), (-.62, .98), (-.95, .70)]; s.slab(P, .22, 'pad', c=(0, .34, -.42), rot=(-10, 0, 0), bulge=.08); s.tube([(x, .34 + y * .985, -.42 - y * .176) for x, y in P[1:-1]], .06, 'gold', n=5); s.slab(star5(.20), .05, 'gold', c=(0, 1.02, -.42), rot=(-10, 0, 0))
    for q in (-1, 1):
        s.box((q * .92, .38, .02), (.18, .74, .86), 'pad', bevel=.03); s.blob((q * .92, .78, .02), (.12, .09, .46), 'pad', n=7, k=4); s.lathe([(.055, 0), (.055, .02)], 'gold', n=7) if False else s.tube([(q * .92, .82, .32), (q * .92, .88, .32)], .07, 'gold', n=8, cap1='ink')


@prop(F, 64)
def SnackCart(s):
    """A popcorn cart: glass box full, striped roof, two wheels, bottles of fizz. 1.5 x 2.3 high, facing +z. Slot Paint."""
    mats(s, 99); s.box((0, .72, 0), (1.3, .62, .8), 'paint', bevel=.03); s.box((0, 1.06, 0), (1.44, .08, .92), 'gold', bevel=.02); [s.tube([(q * .60, 1.1, g * .36), (q * .60, 1.9, g * .36)], .035, 'gold', n=5) for q in (-1, 1) for g in (-1, 1)]; s.box((0, 1.46, 0), (1.16, .72, .68), 'glass'); s.blob((0, 1.28, .0), (.50, .20, .32), 'wax', n=9, k=4); r = np.random.default_rng(1); [s.blob((r.uniform(-.45, .45), 1.42 + r.uniform(-.05, .06), r.uniform(-.28, .36)), (.05, .045, .05), ('wax', 'white', 'gold')[k % 3], n=5, k=3) for k in range(16)]
    n = 6
    for k in range(n):
        x0, x1 = -.78 + 1.56 * k / n, -.78 + 1.56 * (k + 1) / n; m = ('paint', 'white')[k % 2]; s.rings([[(x0, y, z), (x1, y, z), (x1, y + .05, z), (x0, y + .05, z)] for y, z in ((1.88, .56), (2.28, 0), (1.88, -.56))], m, crease=20); s.slab([(x0, 0), (x1, 0), ((x0 + x1) / 2, -.16)], .03, m, c=(0, 1.90, .57))
    [wheel(s, (q * .74, .36, 0), .36, axis='x', spokes=6, rim='gold', tyre='iron', hub='gold', w=.06) for q in (-1, 1)]; [s.tube([(q * .5, .42, .34), (q * .5, 0, .34)], .03, 'iron', n=4) for q in (-1, 1)]; [s.lathe([(.05, 0), (.055, .12), (.02, .2), (.02, .26)], 'glass', n=6) if False else s.tube([(x, 1.1, .44), (x, 1.24, .44), (x, 1.34, .44)], [.045, .045, .018], m, n=6) for x, m in ((-.5, 'red'), (-.36, 'b1'), (.42, 'b2'))]


@prop(F, 128, n=2)
def GrandBed(s, i):
    """0 a four-poster under a canopy of night sky, heaped with pillows, 2.4 x 2.8; 1 a pair of bunks in a carved wall-box with curtains, a ladder, a lamp each, 2.6 wide. Foot towards +z. Slots Cloth, Paint."""
    mats(s, 99)
    if i == 0:
        s.box((0, .32, 0), (2.3, .30, 2.7), 'darky', bevel=.03); cushion(s, (0, .60, .05), 2.2, .40, 2.6, 'white'); s.blob((0, .72, .45), (1.16, .26, 1.0), 'cloth', n=10, k=4, power=3); [cushion(s, (x, .92, z), w, .30, .46, m, (-24, y, 0)) for x, z, w, y, m in ((-.52, -.98, .9, 8, 'white'), (.52, -.98, .9, -6, 'white'), (-.36, -.70, .6, 14, 'pad'), (.38, -.66, .6, -18, 'gold'))]
        for q in (-1, 1):
            for g in (-1, 1):
                x, z = q * 1.12, g * 1.30; s.lathe([(0, 0)], 'dark') if False else s.tube([(x, 0, z), (x, .5, z), (x, .7, z), (x, 1.9, z), (x, 2.5, z)], [.11, .10, .07, .06, .08], 'darkt', n=7); s.blob((x, .60, z), .11, 'gold', n=7, k=4); s.tube(bend([(x, 2.42, z), (x - q * .12, 1.5, z - g * .05), (x + q * .02, .5, z)], 4), [.22, .14, .07, .15, .19], 'pad', n=7); s.belt((x - q * .08, 1.3, z), .11, .11, .06, .02, 'gold', n=7)
        s.box((0, 2.52, 0), (2.5, .16, 2.9), 'darky', bevel=.03); quadz(s, [(-1.15, 2.43, -1.35), (1.15, 2.43, -1.35), (1.15, 2.43, 1.35), (-1.15, 2.43, 1.35)], 'tpaper', (0, -1, 0)); [s.slab([(x, 0), (x + .4, 0), (x + .2, -.26)], .03, ('pad', 'gold')[k % 2], c=(0, 2.46, 1.46)) for k, x in enumerate(np.arange(-1.2, 1.2, .4))]; s.slab([(-1.15, 0), (1.15, 0), (1.1, .9), (.5, 1.4), (0, 1.5), (-.5, 1.4), (-1.1, .9)], .12, 'dark', c=(0, .4, -1.36)); s.slab(crescent(.32), .06, 'gold', c=(0, 1.36, -1.27))
    else:
        for q in (-1, 1):
            s.box((q * 1.28, 1.5, 0), (.12, 3.0, 1.5), 'darky', bevel=.02); s.slab([(0, 0), (.16, .1), (.10, .9), (.2, 1.5), (.08, 2.1), (.18, 2.9), (0, 3.0)][::1], .10, 'wood', c=(q * 1.30, 0, .72), rot=(0, 0 if q < 0 else 180, 0))
        s.box((0, 3.05, 0), (2.8, .14, 1.7), 'wood', bevel=.03); s.box((0, 1.5, -.72), (2.5, 3.0, .08), 'dark')
        for y, m in ((.42, 'cloth'), (1.92, 'pad')):
            s.box((0, y - .12, 0), (2.5, .16, 1.44), 'wood', bevel=.02); cushion(s, (0, y + .08, 0), 2.44, .26, 1.36, 'white'); s.blob((.32, y + .20, 0), (.92, .15, .68), m, n=9, k=4, power=3); cushion(s, (-.95, y + .28, 0), .48, .20, .9, 'white', (0, 0, -8)); s.tube(bend([(1.12, y + 1.0, .74), (1.02, y + .5, .78), (1.14, y + .02, .72)], 3), [.15, .10, .13, .16], m, n=6); s.tube([(-1.2, y + 1.02, .74), (1.2, y + 1.02, .74)], .025, 'gold', n=4); s.blob((-1.05, y + .86, -.5), (.09, .12, .09), 'lampg', n=6, k=4)
        [s.tube([(x, 0, 1.05), (x, 2.3, .78)], .035, 'wood', n=5) for x in (.35, .80)]; [s.tube([(.35, y, 1.05 - y * .117), (.80, y, 1.05 - y * .117)], .03, 'wood', n=5) for y in (.4, .8, 1.2, 1.6, 2.0)]


@prop(F, 64)
def Vanity(s):
    """A dressing table: hats on pegs, brushes, a ring of lamps round where its own mirror goes, a pouffe. 1.8 wide, back to z 0. Slot Paint."""
    mats(s, 99); s.box((0, .74, .34), (1.8, .10, .66), 'wood', bevel=.02); [leg(s, (q * .78, .70, .34 + g * .24), (q * .82, 0, .34 + g * .28), .045) for q in (-1, 1) for g in (-1, 1)]; [s.box((q * .58, .58, .40), (.48, .22, .54), 'paint', bevel=.02) for q in (-1, 1)]; [s.blob((q * .58, .58, .69), .035, 'gold', n=6, k=3) for q in (-1, 1)]; P = arch_pts(0, 1.2, .82, 1.4, 'round', 8); s.tube([(x, y, .06) for x, y in P], .07, 'gold', n=5); quadz(s, [(x, y, .05) for x, y in P], 'steel', (0, 0, 1)); [s.blob((x * 1.08, y + .02, .13), (.055, .055, .05), 'lampg', n=6, k=3) for x, y in P[1:-1]]
    cushion(s, (0, .34, 1.15), .72, .26, .60, 'pad'); s.box((0, .14, 1.15), (.5, .2, .42), 'dark', bevel=.02); [s.tube([(x, .79, .42), (x, .95, .42)], [.045, .02], m, n=6) for x, m in ((-.7, 'b1'), (-.56, 'red'), (.62, 'glass'), (.74, 'b4'))]


@prop(F, 64)
def HatStand(s):
    """A tree of hats: five on curling branches, 2 m. Slots Paint, Cloth."""
    mats(s, 99); s.tube(bend([(0, 0, 0), (.03, 1.0, 0), (0, 1.9, 0)], 3), [.07, .05, .05, .04], 'darkt', n=6); [s.tube(bend([(0, .06, 0), (.18 * math.cos(a), .10, .18 * math.sin(a)), (.34 * math.cos(a), 0, .34 * math.sin(a))], 3), .035, 'darkt', n=4) for a in (0, 2.1, 4.2)]
    for k, (a, y, m) in enumerate(((.3, 1.1, 'pad'), (2.4, 1.25, 'cloth'), (4.3, 1.0, 'b4'), (1.2, 1.7, 'b1'), (0, 1.95, 'pad'))):
        d = np.array([math.cos(a), 0, math.sin(a)]) * (.42 if k < 4 else 0); s.tube(bend([(0, y - .1, 0), d * .6 + [0, y - .05, 0], d + [0, y + .06, 0]], 3), .025, 'darkt', n=4) if k < 4 else None
        with s.at(d + [0, y + .06, 0], (8 * (-1) ** k, k * 50, 10)):
            s.rings([s.ring((0, yy, 0), q, q, 11) for yy, q in ((0, .30), (.02, .30), (.03, .15))], m, cap0=m, cap1=False, crease=30); s.tube(bend([(0, .02, 0), (.01, .24, 0), (.05, .42, .02), (.18, .50, .04)], 4), [.155, .12, .08, .04, .008], m, n=9); s.belt((0, .06, 0), .15, .15, .05, .015, 'gold', n=9)


@prop(F, 64)
def WandRack(s):
    """A fan of wands in a stand like a peacock's tail, 1.5 x 1.4, back to z 0. Slot Glow (their tips)."""
    mats(s, 99); s.box((0, .10, .26), (1.4, .20, .5), 'darky', bevel=.02); s.slab([(.52 * math.cos(a), .52 * math.sin(a)) for a in np.linspace(0, math.pi, 9)], .08, 'dark', c=(0, .2, .16))
    for k in range(9):
        a = math.pi * (k + 1) / 10; d = np.array([math.cos(a), math.sin(a), 0]); p = np.array([0, .22, .24]) + d * .34; q = p + d * .72; s.tube(bend([p, (p + q) / 2 + [.02 * (-1) ** k, 0, .02], q], 3), [.026, .022, .016, .01], ('woodt', 'darkt', 'b1', 'bone', 'red', 'gold', 'darkt', 'b2', 'woodt')[k], n=5); s.blob(q, .034, 'glow', n=6, k=3); s.blob(p, .035, 'gold', n=6, k=3)


@prop(F, 64, n=2)
def PetPerch(s, i):
    """Familiars waiting for a wizard: 0 a brass cage with a sleepy bird of paradise on a stand, 1 a basket of kittens under a heat lamp. Slot Paint."""
    mats(s, 99)
    if i == 0:
        s.tube([(0, 0, 0), (0, 1.0, 0)], [.05, .035], 'gold', n=6); s.lathe([(.28, 0), (.24, .05), (.05, .08)], 'gold', n=9); s.lathe([(.36, 1.0), (.38, 1.05), (.36, 1.08)], 'gold', n=12, cap1='dark'); [s.tube(bend([(.35 * math.cos(a), 1.06, .35 * math.sin(a)), (.38 * math.cos(a), 1.5, .38 * math.sin(a)), (.02 * math.cos(a), 1.95, .02 * math.sin(a))], 4), .012, 'gold', n=3) for a in np.linspace(0, TAU, 13)[:-1]]; s.ringtube((0, 2.02, 0), .06, .014, 'gold', n=8, k=4); s.tube([(-.3, 1.26, 0), (.3, 1.26, 0)], .015, 'darkt', n=4)
        s.blob((0, 1.40, 0), (.10, .13, .11), 'paint', n=8, k=5); s.blob((0, 1.56, .04), (.075, .075, .075), 'paint', n=7, k=4); s.spike((0, 1.55, .10), (0, 1.52, .17), .025, 'gold', n=4, steps=1); s.tube(bend([(0, 1.36, -.08), (0, 1.15, -.22), (.05, .88, -.20)], 4), [.05, .05, .035, .03, .05], 'gold', n=5); [s.spike((0, 1.62, .02), (.04 * k, 1.74, -.03), .015, 'gold', n=4, steps=1) for k in (-1, 0, 1)]
    else:
        s.rings([s.ring((0, y, 0), q, q * .8, 12) for y, q in ((0, .42), (.26, .52), (.30, .50), (.12, .40))], 'wood', cap1='pad', crease=30)
        for k, (a, c) in enumerate(((.2, C(.95, .62, .30)), (2.2, C(.90, .88, .86)), (4.1, C(.32, .30, .36)))):
            s.paint('cat%d' % k, 'fur', c, color2=dk(c, .2)); p = np.array([.20 * math.cos(a), .26, .15 * math.sin(a)]); s.blob(p, (.15, .10, .12), 'cat%d' % k, n=8, k=4); h = p + [.10 * math.cos(a), .10, .10 * math.sin(a) + .02]; s.blob(h, (.075, .07, .07), 'cat%d' % k, n=7, k=4); [s.spike(h + [q * .04, .05, 0], h + [q * .055, .12, 0], .025, 'cat%d' % k, n=4, steps=1) for q in (-1, 1)]; [s.blob(h + [q * .028, .01, .062], .010, 'ink', n=4, k=3) for q in (-1, 1)]
        s.tube(bend([(-.5, 0, -.3), (-.55, .9, -.3), (-.1, 1.15, -.1)], 5), .025, 'brass', n=4); s.lathe([(.16, .96), (.06, 1.14)], 'brass', n=8) if False else s.spike((-.08, .98, -.08), (-.08, 1.18, -.08), .17, 'brass', n=8, steps=1); s.blob((-.08, .97, -.08), .06, 'lampg', n=6, k=3)


@prop(F, 128)
def CakeCase(s):
    """The Golden Crumb's counter: a curved glass case of cakes on three shelves, a till like a gingerbread house, loaves on top. 3 m wide, front +z. Slot Paint."""
    mats(s, 99); s.box((0, .24, 0), (3.0, .48, .9), 'paint', bevel=.03); s.box((0, .04, .02), (3.1, .08, 1.0), 'dark'); [s.box((q * 1.47, .82, -.06), (.06, .72, .78), 'gold', bevel=.01) for q in (-1, 1)]; s.box((0, 1.22, -.16), (3.1, .08, .7), 'wood', bevel=.02); [s.box((0, y, -.06), (2.9, .03, .72), 'glass') for y in (.50, .84)]
    for a, b in zip(np.linspace(0, 1, 5), np.linspace(0, 1, 5)[1:]):
        f = lambda u: (.40 + .06 * math.sin(u * math.pi) - .22 * u ** 2, .48 + .74 * u); s.tube([(-1.46, f(a)[1], f(a)[0]), (1.46, f(a)[1], f(a)[0])], .012, 'gold', n=3)
    r = np.random.default_rng(4); cs = ('blossom', 'b3', 'b5', 'red', 'b2', 'wax')
    for k in range(18):
        x = -1.3 + 2.6 * (k % 9) / 8; y = .52 if k < 9 else .86; m = cs[r.integers(6)]; h = r.uniform(.12, .22)
        with s.at((x, y, .06 + .05 * (k % 2))):
            if k % 3 == 0:
                s.lathe([(.11, 0), (.12, h * .5), (.11, h)], m, n=9); s.lathe([(.115, h * .92), (.12, h + .03), (.05, h + .05)], 'white', n=9); s.blob((0, h + .07, 0), .025, 'red', n=5, k=3)
            elif k % 3 == 1:
                s.lathe([(.05, 0), (.075, .07)], 'b3', n=8); s.blob((0, .10, 0), (.085, .07, .085), m, n=8, k=4); s.blob((0, .17, 0), (.04, .04, .04), m, n=6, k=3)
            else:
                s.ringtube((0, .05, 0), .075, .04, m, n=9, k=5, rot=(90, 0, 0))
    [s.blob((x, 1.32, -.16), (.17, .09, .10), 'b3', n=8, k=4) for x in (-1.2, -.85, -.5)]; s.box((1.0, 1.42, -.16), (.42, .34, .34), 'b3', bevel=.02); s.slab([(-.30, 0), (.30, 0), (0, .26)], .40, 'white', c=(1.0, 1.58, -.16)); [s.blob((1.0 + x, 1.42, .02), .035, m, n=5, k=3) for x, m in ((-.12, 'red'), (0, 'b2'), (.12, 'gold'))]


@prop(F, 64)
def BreadShelf(s):
    """Shelves of loaves, buns and pretzels, 2.4 x 2.6, back to z 0."""
    mats(s, 99); [s.box((q * 1.2, 1.3, .26), (.10, 2.6, .52), 'woody', bevel=.02) for q in (-1, 1)]; s.box((0, 1.3, .04), (2.4, 2.6, .06), 'dark'); s.box((0, 2.64, .28), (2.7, .14, .66), 'wood', bevel=.03); s.paint('bun', 'plain', C(.86, .56, .26), brush=.6); s.paint('crust', 'plain', C(.66, .38, .18), brush=.6)
    for j, y in enumerate((.3, .86, 1.42, 1.98)):
        s.box((0, y, .28), (2.3, .06, .48), 'wood', rot=(6, 0, 0), bevel=.01)
        for k in range(7):
            x = -.96 + .32 * k; q = (k + j * 2) % 4
            if q == 0:
                s.blob((x, y + .13, .30), (.13, .10, .16), 'bun', n=8, k=4); [s.box((x, y + .22, .24 + .07 * g), (.16, .012, .02), 'wax', rot=(0, 24, 0)) for g in (0, 1)]
            elif q == 1:
                [s.blob((x + g * .07, y + .10, .30 + .1 * abs(g)), (.08, .07, .08), 'crust', n=6, k=4) for g in (-1, 0, 1)]
            elif q == 2:
                s.tube([(x, y + .06, .16), (x + .02, y + .34, .26)], [.055, .05], 'bun', n=6)
            else:
                [s.ringtube((x + g * .06, y + .13, .34), .065, .022, 'crust', n=8, k=4) for g in (-1, 1)]


@prop(F, 64, ground=None)
def BoardBig(s):
    """A notice board to hang words on: 4 x 2.6, a carved frame of vines, corkwork, pinned notes at its edges, lamps over. Centred, facing +z."""
    mats(s, 99); w, h = 2.0, 1.3; s.box((0, 0, -.06), (2 * w, 2 * h, .10), 'dark'); s.box((0, 0, 0), (2 * w - .3, 2 * h - .3, .04), 'b3'); [s.tube(bend([(-w - .05, q * h, 0), (0, q * (h + .12), .05), (w + .05, q * h, 0)], 6), .11, 'woodt', n=6) for q in (-1, 1)]; [s.tube([(q * w, -h - .05, 0), (q * (w + .06), 0, .04), (q * w, h + .05, 0)], .11, 'woodt', n=6) for q in (-1, 1)]; [s.blob((q * w, g * h, .05), (.18, .18, .12), 'gold', n=8, k=4) for q in (-1, 1) for g in (-1, 1)]
    for k, (x, y, r) in enumerate(((-1.55, .82, 6), (1.60, .74, -8), (-1.62, -.80, -5), (1.52, -.86, 9))):
        s.box((x, y, .035), (.36, .44, .012), 'page', rot=(0, 0, r)); s.blob((x, y + .18, .05), .025, ('red', 'b1', 'gold', 'b2')[k], n=5, k=3)
    [(s.tube(bend([(x, h + .06, 0), (x, h + .34, .16), (x, h + .26, .38)], 3), .025, 'gold', n=4), s.blob((x, h + .18, .38), (.10, .12, .10), 'lampg', n=6, k=4)) for x in (-1.2, 0, 1.2)]; [s.blob((x, h + .10, .10), (.14, .10, .08), 'leaf', n=6, k=3) for x in np.linspace(-1.7, 1.7, 9)]


@prop(F, 64)
def Easel(s):
    """An easel with a blank canvas 1.5 x 1.1 (its middle at 1.45), a ledge for pens, facing +z."""
    mats(s, 99); [s.tube([(q * .62, 0, .16), (q * .12, 2.3, -.16)], .035, 'woodt', n=5) for q in (-1, 1)]; s.tube([(0, 0, -.75), (0, 2.1, -.16)], .035, 'woodt', n=5); s.box((0, .86, .12), (1.3, .06, .14), 'wood', bevel=.01); s.box((0, 1.45, .06), (1.56, 1.16, .05), 'dark', rot=(-8, 0, 0)); s.box((0, 1.45, .09), (1.48, 1.08, .04), 'white', rot=(-8, 0, 0)); [s.tube([(x, .91, .15), (x + .16, .92, .16)], .014, m, n=5) for x, m in ((-.5, 'red'), (-.25, 'b1'), (0, 'b2'), (.25, 'gold'))]; s.blob((.72, .06, .4), (.13, .10, .13), 'b1', n=7, k=3)


@prop(F, 128)
def FourBoard(s):
    """The frame of a game of four in a row, on a table: seven columns .24 apart, six rows, the lowest at y 1.02, the middle one at x 0. Facing +z and -z alike. Slot Paint."""
    mats(s, 99); s.lathe([(.42, 0), (.40, .06), (.10, .12), (.09, .74)], 'darkt', n=9); s.box((0, .79, 0), (2.3, .10, 1.0), 'wood', bevel=.02); D = .24
    for k in range(8):
        x = (k - 3.5) * D; s.box((x, 1.62, 0), (.05, 1.56, .14), 'paint', bevel=.01)
    for j in range(7):
        y = .90 + j * D; s.box((0, y, 0), (7 * D + .05, .035, .12), 'paint')
    [s.tube([(q * (3.5 * D + .06), .84, 0), (q * (3.5 * D + .06), 2.42, 0)], .05, 'gold', n=6) for q in (-1, 1)]; [s.blob((q * (3.5 * D + .06), 2.50, 0), (.09, .09, .09), 'gold', n=7, k=4) for q in (-1, 1)]; s.slab(star5(.16), .06, 'gold', c=(0, 2.58, 0)); s.tube([(-.84, 2.42, 0), (.84, 2.42, 0)], .03, 'gold', n=5)


@prop(F, 16, ground=None, n=2)
def FourPiece(s, i):
    """A counter for it, .2 across: 0 a sun, 1 a moon."""
    mats(s, 99); s.rings([[(q * math.cos(a), q * math.sin(a), z) for a in np.linspace(0, TAU, 13)[:-1]] for z, q in ((-.035, .085), (-.02, .10), (.02, .10), (.035, .085))], ('gold', 'b1')[i], crease=25); [s.slab(star5(.055, 8, .55) if i == 0 else crescent(.055), .012, ('red', 'white')[i], c=(0, 0, z)) for z in (-.038, .038)]


@prop(F, 64)
def ChessTable(s):
    """A chess table mid-game, foxes against owls; two chairs' room each side. 1.1 square, .76 high."""
    mats(s, 99); s.lathe([(.32, 0), (.28, .06), (.08, .14), (.08, .6), (.2, .70)], 'darkt', n=8); s.box((0, .73, 0), (1.16, .08, 1.16), 'darky', bevel=.02)
    for i in range(8):
        for j in range(8):
            face_up(s, [((i - 4) * .12, .775, (j - 4) * .12), ((i - 3) * .12, .775, (j - 4) * .12), ((i - 3) * .12, .775, (j - 3) * .12), ((i - 4) * .12, .775, (j - 3) * .12)], ('page', 'b4')[(i + j) % 2])
    r = np.random.default_rng(8); used = set()
    for k in range(22):
        i, j = r.integers(0, 8), (r.integers(0, 4) if k % 2 else r.integers(4, 8))
        if (i, j) in used:
            continue
        used.add((i, j)); m = ('white', 'ink')[k % 2]; h = (.10, .13, .10, .16)[k % 4]; p = np.array([(i - 3.5) * .12, .776, (j - 3.5) * .12]); s.tube([p, p + [0, h * .5, 0], p + [0, h, 0]], [.038, .020, .028], m, n=6); s.blob(p + [0, h + .015, 0], (.028, .03, .028), m, n=6, k=3); [s.spike(p + [q * .018, h + .03, 0], p + [q * .026, h + .075, 0], .012, m, n=4, steps=1) for q in (-1, 1)] if k % 4 == 3 else None


@prop(F, 64, ground=None)
def DartBoard(s):
    """A dart board 1 m across, a yawning dragon's face for a target, scores chalked on slates either side. On z 0."""
    mats(s, 99); s.rings([[(q * math.cos(a), q * math.sin(a), z) for a in np.linspace(0, TAU, 21)[:-1]] for z, q in ((0, .60), (.08, .60), (.10, .52))], 'darky', cap1='page', crease=20)
    for q, m in ((.50, 'red'), (.40, 'page'), (.30, 'b2'), (.20, 'page'), (.11, 'red'), (.045, 'gold')):
        s.rings([[(q * math.cos(a), q * math.sin(a), z) for a in np.linspace(0, TAU, 21)[:-1]] for z in (.09, .11 + (.5 - q) * .03)], m, crease=20)
    [s.tube([(.11 * math.cos(a), .11 * math.sin(a), .125), (.5 * math.cos(a), .5 * math.sin(a), .115)], .006, 'gold', n=3) for a in np.linspace(0, TAU, 11)[:-1]]; [s.spike((q * .34, .48, .05), (q * .50, .86, .05), .10, 'darky', n=5, steps=2) for q in (-1, 1)]; [(s.box((q * 1.0, 0, .03), (.52, .9, .05), 'ink'), s.box((q * 1.0, .48, .04), (.6, .08, .08), 'wood', bevel=.01)) for q in (-1, 1)]; [s.box((q * 1.0 - .12 + .06 * k, .25 - .2 * (k // 4), .06), (.016, .10, .01), 'white', rot=(0, 0, 8 * (-1) ** k)) for q in (-1, 1) for k in range(7)]


@prop(F, 16, ground=None)
def Dart(s):
    """A dart, .24 long, point +z. Slot Paint."""
    mats(s, 99); s.tube([(0, 0, -.06), (0, 0, .06), (0, 0, .14)], [.012, .016, .001], 'steel', n=5); s.tube([(0, 0, -.06), (0, 0, -.09)], .008, 'dark', n=4); [s.slab([(0, 0), (.034, -.01), (.034, -.06), (0, -.045)], .004, 'paint', c=(0, 0, -.06), rot=(-90, 0, a)) for a in (0, 120, 240)]


@prop(F, 64, ground=None)
def Pen(s):
    """A pen for drawing in the air: a feathered quill as long as your forearm, its nib at the origin, pointing -y. Slot Glow (its ink)."""
    mats(s, 99); s.spike((0, .10, 0), (0, 0, 0), .018, 'glow', n=6, steps=1); s.tube([(0, .10, 0), (0, .24, 0)], [.018, .014], 'gold', n=6); s.tube(bend([(0, .24, 0), (.02, .40, 0), (.07, .56, 0)], 3), [.008, .007, .005, .002], 'white', n=4); [s.slab([(0, 0), (.045, .03), (.05, .10), (0, .09)], .006, 'white', c=(.004 + .012 * k, .27 + .055 * k, 0), rot=(0, (0, 180)[g], -8)) for k in range(5) for g in (0, 1)]


@prop(F, 64)
def InkStand(s):
    """Where the pens live: a frog holding a lily tray, 1 m high, six holes. Slot Paint."""
    mats(s, 99); s.blob((0, .30, 0), (.30, .26, .28), 'paint', n=9, k=5); s.blob((0, .56, .10), (.24, .17, .22), 'paint', n=9, k=4); [s.blob((q * .13, .70, .16), (.07, .08, .07), 'paint', n=7, k=4) for q in (-1, 1)]; [s.blob((q * .13, .71, .22), (.04, .05, .02), 'gold', n=6, k=3) for q in (-1, 1)]; [paw(s, (q * .26, 0, .20), .11, 'paint') for q in (-1, 1)]; [s.tube([(q * .24, .44, .04), (q * .38, .68, .02), (q * .30, .90, 0)], [.07, .05, .05], 'paint', n=5) for q in (-1, 1)]; s.lathe([(.10, .88), (.46, .92), (.50, .98), (.42, .96), (.02, .94)], 'moss', n=12); [s.tube([(.28 * math.cos(a), .94, .28 * math.sin(a)), (.28 * math.cos(a), 1.02, .28 * math.sin(a))], .05, 'gold', n=7, cap1='ink') for a in np.linspace(0, TAU, 7)[:-1]]


@prop(F, 128)
def BigScope(s):
    """The observatory's telescope, 7 m of brass on a cradle of cogs, aimed up at 40 degrees towards -z, a stair of steps and a stool at its eye. Slot Glass."""
    mats(s, 99); s.lathe([(1.7, 0), (1.7, .16), (1.3, .20), (1.2, .34)], 'darky', n=14); cog(s, (0, .42, 0), 1.1, .14, (90, 0, 0), 'brass', 18); [s.slab([(-.5, 0), (.5, 0), (.28, 1.9), (-.28, 1.9)], .14, 'dark', c=(q * .62, .4, 0), rot=(0, 90, 0)) for q in (-1, 1)]; cog(s, (.80, 2.1, 0), .62, .10, (0, 90, 0), 'brass', 14)
    with s.at((0, 2.2, 0), (-40, 180, 0)):
        s.tube([(0, 0, -2.4), (0, 0, -1.0)], [.17, .20], 'gold', n=10); s.tube([(0, 0, -1.0), (0, 0, 1.4)], [.32, .36], 'brass', n=12); s.tube([(0, 0, 1.4), (0, 0, 4.4)], [.46, .54], 'b1', n=12, cap1='glass'); [s.belt((0, 0, 0), .1, .1, .02, .01, 'gold', n=6) if False else s.ringtube((0, 0, z), q, .05, 'gold', n=14, k=4) for z, q in ((-1.0, .30), (1.4, .48), (2.6, .52), (4.4, .57), (-2.4, .19))]; s.tube([(.34, .2, -1.6), (.34, .2, .4)], .07, 'brass', n=6); [s.slab(star5(.16), .03, 'gold', c=(.52, .1, z), rot=(0, 90, 0)) for z in (1.9, 3.2, 3.9)]
    for k in range(3):
        s.box((0, .18 + .30 * k, 3.0 - .44 * k), (1.2, .36 + .6 * k, .44), 'wood', bevel=.02) if False else s.box((0, .15 * (k + 1), 3.3 - .42 * k), (1.2, .30 * (k + 1), .42), 'wood', bevel=.02)


@prop(F, 128, ground=None)
def SkyModel(s):
    """The heavens in brass to hang under a dome: a sun, seven planets on rings, a moon or two, 7 m across, its middle at the origin. Slots Glow, Paint."""
    mats(s, 99); s.blob((0, 0, 0), (.62, .62, .62), 'glow', n=12, k=7); [s.spike(np.array([math.cos(a), math.sin(a), 0]) * .58, np.array([math.cos(a), math.sin(a), 0]) * 1.0, .12, 'gold', n=4, steps=1) for a in np.linspace(0, TAU, 13)[:-1]]; s.tube([(0, .6, 0), (0, 2.6, 0)], .05, 'gold', n=5)
    for k, (q, r, m) in enumerate(((1.3, .13, 'red'), (1.7, .18, 'b5'), (2.1, .20, 'b2'), (2.5, .15, 'paint'), (2.95, .32, 'b3'), (3.3, .26, 'gold'), (3.6, .20, 'b1'))):
        t = (72 + 6 * k, 0, 12 * k); s.ringtube((0, 0, 0), q, .025, 'brass', n=28, k=3, rot=t); a = k * 2.2; p = euler(*t) @ np.array([q * math.cos(a), q * math.sin(a), 0]); s.blob(p, (r, r, r), m, n=9, k=6); s.ringtube(p, r * 1.6, .03, 'gold', n=14, k=3, rot=(70, 20, 0)) if k == 5 else None


@prop(F, 64, n=7)
def SchoolHeart(s, i):
    """What each school's classroom is built round, at its back wall (front +z, 5 m or so): 0 Fire's forge, a salamander coiled over the hearth; 1 Ice's frozen fall with a bear in it; 2 Storm's coil and ray; 3 Life's old tree with a door; 4 Death's gate with ravens; 5 Myth's open storybook, a dragon climbing out; 6 Balance's scales on a sun disc."""
    mats(s, 99)
    if i == 0:
        s.slab([(-2.2, 0), (2.2, 0), (2.0, 3.2), (1.2, 4.4), (.8, 6.6), (-.8, 6.6), (-1.2, 4.4), (-2.0, 3.2)], 1.6, 'tstone', c=(0, 0, .8)); s.slab(arch_pts(0, 2.4, .5, 2.0, 'round', 7), .3, 'ink', c=(0, 0, 1.55)); [s.blob((x, .62, 1.62), (.34, .24, .22), 'coal' if k % 2 else 'ember', n=6, k=4, power=2.5) for k, x in enumerate((-.8, -.4, 0, .4, .8))]; [s.tube([(x, .7, 1.66), (x + .1, 1.3, 1.62), (x - .05, 1.9 - abs(x) * .5, 1.6)], [.18, .20, .01], 'flame', n=5) for x in (-.6, 0, .6)]; s.tube(bend([(-2.3, 1.0, 1.7), (-1.7, 3.0, 1.75), (0, 3.55, 1.8), (1.6, 3.1, 1.75), (2.1, 2.2, 1.9), (1.8, 1.5, 2.2)], 12), [.06, .12, .18, .24, .28, .30, .30, .28, .26, .24, .22, .22, .22], 'red', n=8); s.blob((1.72, 1.42, 2.36), (.28, .20, .36), 'red', n=9, k=5); [s.blob((1.72 + q * .18, 1.56, 2.50), .06, 'gold', n=6, k=3) for q in (-1, 1)]; [s.spike((-1.6 + .5 * k, 3.1 + .45 * math.sin((k + .5) / 7 * math.pi), 1.78), (-1.6 + .5 * k, 3.5 + .5 * math.sin((k + .5) / 7 * math.pi), 1.78), .10, 'gold', n=4, steps=1) for k in range(7)]
        s.box((2.9, .45, 2.4), (.5, .9, .5), 'darkt', bevel=.03); s.slab([(-.5, 0), (.36, 0), (.7, .22), (.36, .26), (-.5, .26)], .32, 'iron', c=(2.9, .9, 2.4))
    elif i == 1:
        for k in range(9):
            x = -2.4 + .6 * k; h = 5.6 - .5 * abs(k - 4) + .4 * (k % 2); s.tube(bend([(x, h, .2), (x * .98, h * .5, .55 + .1 * (k % 2)), (x * 1.05, 0, 1.0)], 4), [.34, .40, .36, .42, .60], 'crystal', n=6)
        s.blob((0, 1.5, 1.0), (.70, .9, .5), 'white', n=9, k=5); s.blob((0, 2.55, 1.15), (.46, .42, .42), 'white', n=9, k=5); s.blob((0, 2.42, 1.52), (.22, .18, .2), 'white', n=7, k=4); s.blob((0, 2.50, 1.70), (.08, .06, .05), 'ink', n=6, k=3); [s.blob((q * .17, 2.66, 1.50), .045, 'ink', n=5, k=3) for q in (-1, 1)]; [s.blob((q * .36, 2.92, 1.05), (.15, .15, .09), 'white', n=7, k=3) for q in (-1, 1)]; [s.blob((q * .62, .6, 1.4), (.26, .24, .40), 'white', n=7, k=4) for q in (-1, 1)]
        [s.gem((x, .5, 1.6), .24, 1.5 + .3 * (k % 2), 'crystal', n=6, rot=(8, 0, -x * 9)) for k, x in enumerate((-2.6, -2.0, -1.4, 1.5, 2.1, 2.7))]
    elif i == 2:
        s.lathe([(1.5, 0), (1.5, .3), (1.1, .4), (.9, .9)], 'darky', n=12); [s.ringtube((0, 1.0 + .32 * k, 0), .78 - .05 * k, .11, 'brass', n=16, k=5, rot=(90, 0, 0)) for k in range(9)]; s.tube([(0, .9, 0), (0, 4.0, 0)], .42, 'b4', n=9); s.blob((0, 4.5, 0), (.75, .60, .75), 'steel', n=12, k=6)
        for k in range(5):
            a = k * TAU / 5 + .3; p = np.array([.6 * math.cos(a), 4.6, .6 * math.sin(a)]); d = np.array([math.cos(a), .2 * (-1) ** k, math.sin(a)]); q1, q2, q3 = p + d * .7 + [0, .3, 0], p + d * 1.2 - [0, .15, 0], p + d * 1.9 + [0, .2, 0]; s.tube([p, q1, q2, q3], [.05, .045, .04, .005], 'glow', n=4)
        s.slab([(0, -1.2), (.5, -.3), (1.9, .3), (.5, .5), (.25, .9), (-.25, .9), (-.5, .5), (-1.9, .3), (-.5, -.3)], .12, 'b1', c=(0, 5.8, 0), rot=(68, 0, 0)); [s.blob((q * .16, 5.92, .72), .05, 'glow', n=5, k=3) for q in (-1, 1)]
    elif i == 3:
        s.tube(bend([(0, 0, .2), (.15, 1.8, .3), (-.1, 3.6, .2), (.1, 5.6, .3)], 6), [1.7, 1.25, 1.05, .95, .85, .75, .6], 'tbark', n=10); s.slab(arch_pts(0, 1.1, 0, 2.0, 'round', 6), .2, 'b2', c=(0, .05, 1.42)); s.tube([(x, y + .05, 1.52) for x, y in arch_pts(0, 1.24, 0, 2.08, 'round', 6)], .09, 'darkt', n=5); s.blob((.34, 1.0, 1.56), .06, 'gold', n=6, k=3); s.blob((0, 2.75, 1.35), (.26, .30, .1), 'lampg', n=8, k=4)
        for q, y, L in ((-1, 3.4, 2.6), (1, 3.9, 2.4), (-1, 5.0, 1.8), (1, 5.4, 1.5)):
            s.tube(bend([(0, y, .3), (q * L * .6, y + .5, .6), (q * L, y + 1.1, .9)], 4), [.42, .32, .24, .16, .08], 'tbark', n=6); [s.blob((q * L + dx, y + 1.2 + dy, .9 + dz), (.75, .5, .7), 'leaf', n=7, k=4, crease=30) for dx, dy, dz in ((0, 0, 0), (-q * .7, .3, .3), (q * .4, .2, -.4))]
        s.blob((0, 6.2, .4), (1.6, .8, 1.3), 'leaf', n=9, k=5, crease=30); [s.tube(bend([(q * 1.0, .4, .9), (q * 1.9, .25, 1.6), (q * 2.7, 0, 1.8)], 3), [.45, .3, .2, .05], 'tbark', n=5) for q in (-1, 1)]; [flower(s, (x, 0, 2.0 + .3 * (k % 2)), .5, .2, k % 3) for k, x in enumerate((-2.2, -1.6, 1.5, 2.1, 2.6))]
    elif i == 4:
        P = arch_pts(0, 3.0, 0, 5.0, 'point', 8); s.tube([(x, y, .5) for x, y in P], .42, 'tstone', n=5); quadz(s, [(x, y, .3) for x, y in P], 'night', (0, 0, 1)); [s.tube([(x, 0, .5), (x, 4.6 - abs(x) * 1.3, .5)], .05, 'iron', n=4) for x in (-1.2, -.8, -.4, 0, .4, .8, 1.2)]; [s.tube([(-1.4, y, .5), (1.4, y, .5)], .05, 'iron', n=4) for y in (1.2, 2.6)]; s.blob((0, 5.4, .7), (.42, .44, .40), 'bone', n=9, k=5); [s.blob((q * .16, 5.42, 1.02), (.10, .12, .06), 'glow', n=6, k=3) for q in (-1, 1)]; s.spike((0, 5.25, 1.0), (0, 5.05, 1.35), .14, 'bone', n=5, steps=1); [s.spike((q * .3, 5.7, .6), (q * .95, 6.4, .5), .13, 'bone', n=5, steps=3, curl=(-q * .2, .1, 0)) for q in (-1, 1)]
        for q in (-1, 1):
            s.box((q * 2.3, .7, .8), (.9, 1.4, .9), 'tstone', bevel=.03); s.blob((q * 2.3, 1.75, .8), (.24, .30, .36), 'ink', n=8, k=5); s.blob((q * 2.3, 2.15, 1.0), (.17, .17, .18), 'ink', n=7, k=4); s.spike((q * 2.3, 2.12, 1.14), (q * 2.3, 2.02, 1.42), .06, 'gold', n=4, steps=1); s.slab([(0, 0), (q * .5, .3), (q * .7, -.1), (q * .3, -.4)], .06, 'ink', c=(q * 2.44, 1.8, .7), rot=(0, 20, 0)); [candle(s, (q * 2.3 + dx, 0, 1.6 + dz), h_, .07) for dx, dz, h_ in ((-.3, 0, .5), (.1, .2, .8), (.4, -.1, .35))]
    elif i == 5:
        s.box((0, .5, .9), (3.6, 1.0, 2.0), 'darky', bevel=.03); [s.slab([(0, 0), (q * 1.9, .12), (q * 1.9, 2.6), (0, 2.5)], .16, 'page', c=(0, 1.0, .9), rot=(-58, 0, 0)) for q in (-1, 1)]; s.slab([(-2.0, -.06), (2.0, -.06), (2.0, 2.7), (-2.0, 2.7)], .10, 'b1', c=(0, .92, .86), rot=(-58, 0, 0)); s.tube(bend([(.2, 1.6, .3), (1.0, 2.6, .2), (.2, 3.6, .0), (-.9, 4.3, .4), (-.6, 5.3, 1.0), (.1, 5.5, 1.5)], 12), [.42, .44, .44, .42, .40, .36, .33, .30, .27, .25, .23, .22, .22], 'b2', n=9); s.blob((.25, 5.5, 1.75), (.30, .24, .42), 'b2', n=9, k=5); s.spike((.3, 5.45, 2.0), (.4, 5.3, 2.5), .19, 'b2', n=6, steps=1); [s.blob((.25 + q * .2, 5.66, 1.9), .06, 'gold', n=6, k=3) for q in (-1, 1)]; [s.spike((.25 + q * .15, 5.7, 1.55), (.2 + q * .4, 6.3, 1.0), .08, 'gold', n=5, steps=2) for q in (-1, 1)]
        [s.slab([(0, 0), (q * 1.2, 1.3), (q * 2.6, 1.0), (q * 2.1, .4), (q * 1.4, .3), (q * 1.0, -.3), (q * .5, -.1)], .07, 'red', c=(q * .1, 3.7, .1), rot=(0, q * -18, 0)) for q in (-1, 1)]; [s.spike((bx, by, -.25), (bx - .05, by + .25, -.6), .09, 'gold', n=4, steps=1) for bx, by in ((.9, 2.7), (.3, 3.5), (-.7, 4.2))]
    else:
        s.lathe([(1.6, 0), (1.5, .3), (.7, .5), (.4, .8)], 'tstone', n=12); s.tube([(0, .7, 0), (0, 5.0, 0)], [.24, .14], 'gold', n=9); s.tube(bend([(-2.4, 4.3, 0), (0, 5.0, 0), (2.4, 4.7, 0)], 6), [.07, .10, .13, .15, .13, .10, .07], 'gold', n=6)
        for q, y in ((-1, 4.3), (1, 4.7)):
            [s.tube([(q * 2.4, y, 0), (q * 2.4 + .7 * math.cos(a), y - 1.9, .7 * math.sin(a))], .02, 'gold', n=3) for a in (0, 2.1, 4.2)]; s.lathe([(.05, 0)], 'gold', n=6) if False else s.rings([s.ring((q * 2.4, yy, 0), r, r, 12) for yy, r in ((y - 2.2, .3), (y - 2.0, .7), (y - 1.88, .85), (y - 1.92, .7))], 'gold', cap1='brass', crease=30)
        s.blob((-2.4, 2.75, 0), (.42, .36, .42), 'crystal', n=6, k=4, crease=20); [s.blob((2.4 + .2 * math.cos(a), 3.05, .2 * math.sin(a)), (.17, .14, .17), 'rock', n=6, k=3) for a in (0, 2, 4)]; s.rings([[(q * math.cos(a), 6.0 + q * math.sin(a), z) for a in np.linspace(0, TAU, 25)[:-1]] for z, q in ((-.1, 1.0), (.1, 1.0), (.14, .8))], 'gold', cap1='glow', crease=20); [s.spike((1.05 * math.cos(a), 6.0 + 1.05 * math.sin(a), 0), ((1.75 if k % 2 else 1.45) * math.cos(a), 6.0 + (1.75 if k % 2 else 1.45) * math.sin(a), 0), .14, 'gold', n=4, steps=1) for k, a in enumerate(np.linspace(0, TAU, 17)[:-1])]


@prop(F, 64)
def Bench2(s):
    """A classroom's long bench-desk, for tiers in an arc: 3.2 wide, desk .78 high at z .3, seat .46 at z -.45, books and inkwells. Facing +z. Slots Paint."""
    mats(s, 99); s.box((0, .76, .32), (3.2, .07, .60), 'wood', rot=(6, 0, 0), bevel=.02); s.box((0, .40, .58), (3.1, .70, .06), 'darky', bevel=.02); [s.slab([(-.3, 0), (.32, 0), (.30, .72), (-.18, .70)], .10, 'dark', c=(x, 0, .30), rot=(0, 90, 0)) for x in (-1.5, 0, 1.5)]; s.box((0, .45, -.46), (3.2, .07, .44), 'wood', bevel=.02); [s.box((x, .22, -.46), (.10, .42, .36), 'dark', bevel=.02) for x in (-1.4, 0, 1.4)]; cushion(s, (0, .51, -.46), 3.0, .09, .42, 'pad')
    for k, x in enumerate((-1.05, .05, 1.1)):
        [s.box((x + .02 * j, .83 + .06 * j, .30), (.34, .055, .26), ('paint', 'b3', 'b1')[(k + j) % 3], rot=(4, 10 * (-1) ** (k + j), 0), bevel=.01) for j in range(1 + k % 2)]; s.tube([(x + .36, .81, .42), (x + .36, .88, .42)], .035, 'ink', n=6); s.tube(bend([(x + .36, .88, .42), (x + .40, 1.05, .40), (x + .50, 1.16, .36)], 3), [.006, .012, .02, .003], 'white', n=4)


@prop(F, 128, n=2, ground=None)
def Bookwall(s, i):
    """The library's walls of books, 5 wide and 6.6 high, back to z 0: 0 shelves with a ladder on a rail, 1 shelves round a reading nook with a lamp and cushions. Slot Paint."""
    mats(s, 99); W, Ht = 5.0, 6.6; s.box((0, Ht / 2, .05), (W, Ht, .10), 'dark'); [s.box((x, Ht / 2, .34), (.14, Ht, .60), 'woody', bevel=.02) for x in (-W / 2 + .07, -W / 6, W / 6, W / 2 - .07)]; s.box((0, Ht + .08, .38), (W + .2, .22, .80), 'wood', bevel=.03); s.box((0, .10, .38), (W + .1, .20, .74), 'wood', bevel=.02); cols = 5
    for c in range(3):
        x0, x1 = -W / 2 + .16 + c * W / 3, -W / 2 - .02 + (c + 1) * W / 3
        for j in range(8):
            y = .22 + j * .80
            if i == 1 and c == 1 and j < 4:
                continue
            s.box(((x0 + x1) / 2, y, .34), (x1 - x0 + .1, .06, .58), 'wood'); x = x0 + .03; k = 0; r = np.random.default_rng(c * 11 + j * 3 + i * 50)
            while x < x1 - .12:         # books in blocks: a run of one height is one box, spines cut by the odd gold band
                n = r.uniform(.14, .42); h = r.uniform(.42, .66); w = min(n, x1 - x - .02); m = 'b%d' % r.integers(7); s.box((x + w / 2, y + .03 + h / 2, .40), (w - .02, h, .40), m, rot=(0, 0, r.uniform(-2, 2) if r.random() > .2 else -9)); s.box((x + w / 2, y + .03 + h * .82, .602), (w - .03, .03, .01), 'gold') if r.random() < .6 else None; x += w + (.16 if r.random() < .12 else 0)
    if i == 0:
        s.tube([(-W / 2, 5.0, .78), (W / 2, 5.0, .78)], .04, 'brass', n=5); [s.tube([(1.1 + q * .24, 5.05, .80), (1.1 + q * .28, 0, 1.55)], .04, 'woodt', n=5) for q in (-1, 1)]; [s.tube([(.84, .4 + .42 * k, 1.50 - .06 * k), (1.36, .4 + .42 * k, 1.50 - .06 * k)], .03, 'woodt', n=4) for k in range(11)]
    else:
        P = arch_pts(0, W / 3 - .1, .22, 3.0, 'round', 7); s.tube([(x, y, .66) for x, y in P], .10, 'gold', n=5); quadz(s, [(x, y, .11) for x, y in P], 'b1', (0, 0, 1)); s.box((0, .44, .42), (1.56, .44, .74), 'darky', bevel=.02); cushion(s, (0, .72, .44), 1.5, .18, .72, 'pad'); [cushion(s, (q * .5, 1.0, .28), .5, .46, .18, m, (-14, q * -20, 0)) for q, m in ((-1, 'gold'), (1, 'pad'))]; s.blob((0, 2.7, .42), (.15, .19, .15), 'lampg', n=7, k=4); s.tube([(0, 3.1, .42), (0, 2.86, .42)], .015, 'gold', n=3)


@prop(F, 64, n=2)
def Rug(s, i):
    """A rug: 0 round, 4 m, sun and moon; 1 long, 5 x 3, fringed. Slots Paint, tile Cloth."""
    mats(s, 99)
    if i == 0:
        for q, m, y in ((2.0, 'gold', .022), (1.9, 'paint', .03), (1.35, 'b1', .036), (1.25, 'white', .042), (1.15, 'paint', .048)):
            face_up(s, [(q * math.cos(a), y, q * math.sin(a)) for a in np.linspace(0, TAU, 25)[:-1]], m)
        P = star5(.95, 12, .62); face_up(s, [(x, .054, y) for x, y in P], 'gold'); face_up(s, [(.5 * math.cos(a), .060, .5 * math.sin(a)) for a in np.linspace(0, TAU, 17)[:-1]], 'b5'); s.rings([s.ring((0, y, 0), 2.0, 2.0, 24) for y in (0, .022)], 'gold', cap0=False, cap1=False)
    else:
        face_up(s, [(-2.5, .03, -1.5), (2.5, .03, -1.5), (2.5, .03, 1.5), (-2.5, .03, 1.5)], 'tcloth', [(0, 0), (1, 0), (1, 1), (0, 1)]); [s.box((0, .018, q * 1.5), (5.0, .034, .10), 'gold') for q in (-1, 1)]; [s.slab([(-.03, 0), (.03, 0), (.045, -.16), (-.045, -.16)], .015, 'white', c=(q * 2.5, .02, -1.4 + .2 * k), rot=(90, 90 * q, 0)) for q in (-1, 1) for k in range(15)]


@prop(F, 64, ground=None)
def Curtain2(s):
    """A drape held back on one side, 1.6 x 3.6, hung from y 0. Slot Cloth."""
    mats(s, 99); P = [(0, 0), (1.6, 0), (1.5, -.8), (.95, -1.7), (.62, -2.1), (.70, -2.9), (.78, -3.6), (-.02, -3.6), (0, -2.1)]
    for k in range(5):
        u0, u1 = k / 5, (k + 1) / 5; f = lambda u, y: ((np.interp(-y, [0, .8, 1.7, 2.1, 2.9, 3.6], [1.6, 1.5, .95, .62, .70, .78])) * u, y, .10 * math.sin(u * 15))
        for y0, y1 in ((0, -.8), (-.8, -1.7), (-1.7, -2.1), (-2.1, -2.9), (-2.9, -3.6)):
            [quadz(s, [f(u0, y0), f(u1, y0), f(u1, y1), f(u0, y1)], 'cloth', (0, 0, e)) for e in (-1, 1)]
    s.tube([(-.1, .04, 0), (1.75, .04, 0)], .05, 'gold', n=5); s.belt((.31, -2.1, 0), .36, .16, .10, .03, 'gold', n=8)


@prop(F, 64)
def Drum(s):
    """A kettledrum on lion's feet, .9 across. Slot Paint."""
    mats(s, 99); s.lathe([(.12, .22), (.36, .34), (.45, .60), (.45, .80)], 'brass', n=12, cap1='wax'); s.belt((0, .80, 0), .46, .46, .08, .03, 'paint', n=12); [leg(s, (.24 * math.cos(a), .34, .24 * math.sin(a)), (.36 * math.cos(a), 0, .36 * math.sin(a)), .04) for a in (.5, 2.6, 4.7)]; [s.tube([(-.2, .86, .1 * q), (.3, .90, .14 * q)], .014, 'wood', n=4) for q in (-1, 1)]


@prop(F, 128)
def Chimes(s):
    """Eight crystal bars on a frame like a stag's antlers, to ring by touch: 2.6 wide, 1.9 high; the bars hang at x -.98 to .98, y 1.0. Facing +z."""
    mats(s, 99); [s.tube(bend([(q * 1.3, 0, .2), (q * 1.25, 1.0, 0), (q * 1.05, 1.75, 0)], 4), [.09, .07, .06, .05, .06], 'gold', n=6) for q in (-1, 1)]; [s.tube([(q * 1.3, 0, -.35), (q * 1.25, .8, 0)], .05, 'gold', n=5) for q in (-1, 1)]; s.tube(bend([(-1.1, 1.70, 0), (0, 1.86, 0), (1.1, 1.70, 0)], 6), .06, 'gold', n=6); [s.spike((q * x, 1.80, 0), (q * (x + .12), 2.2 - .1 * k, 0), .035, 'gold', n=4, steps=2) for q in (-1, 1) for k, x in enumerate((.35, .7, 1.05))]


@prop(F, 32, ground=None)
def ChimeBar(s):
    """One of them: a crystal bar .7 long hung from y .38. Slot Glow."""
    mats(s, 99); s.gem((0, 0, 0), .075, .78, 'glow', n=6); s.tube([(0, .36, 0), (0, .66, 0)], .008, 'rope', n=3); s.ringtube((0, .38, 0), .03, .010, 'gold', n=8, k=4)


@prop(F, 64, ground=None)
def DiscoStar(s):
    """A mirrored star to turn over a dance floor, 1.4 across, hung from y .9. Slot Crystal."""
    mats(s, 99); r = np.random.default_rng(1)
    for k in range(20):
        a, b = k * 2.4, math.acos(1 - 2 * (k + .5) / 20); d = np.array([math.sin(b) * math.cos(a), math.cos(b), math.sin(b) * math.sin(a)]); s.spike(d * .28, d * .70, .15, ('steel', 'crystal', 'white')[k % 3], n=4, steps=1)
    s.blob((0, 0, 0), .34, 'steel', n=8, k=5); s.tube([(0, .6, 0), (0, .9, 0)], .02, 'iron', n=4)


@prop(F, 64)
def Lectern2(s):
    """A brass owl with its wings out for a lectern, a great book on them; 1.4 high, facing +z. For the guide book. Slot Paint."""
    mats(s, 99); s.lathe([(.32, 0), (.30, .06), (.08, .14), (.06, .55)], 'brass', n=9); s.blob((0, .74, 0), (.17, .22, .15), 'brass', n=9, k=5); s.blob((0, 1.0, .06), (.14, .13, .13), 'brass', n=8, k=5); [s.blob((q * .06, 1.02, .17), (.045, .05, .02), 'gold', n=6, k=3) for q in (-1, 1)]; s.spike((0, .98, .18), (0, .92, .24), .025, 'gold', n=4, steps=1); [s.slab([(0, 0), (q * .5, .18), (q * .56, .02), (q * .44, -.12), (q * .2, -.14)], .05, 'brass', c=(q * .10, .98, -.02), rot=(-24, 0, 0)) for q in (-1, 1)]
    with s.at((0, 1.22, -.02), (32, 0, 0)):
        [s.box((q * .24, .03 + .01 * abs(q), 0), (.47, .06, .60), 'page', rot=(0, 0, q * 6), bevel=.01) for q in (-1, 1)]; s.box((0, 0, 0), (1.02, .03, .66), 'paint', bevel=.01); [s.box((q * .24, .075, -.18 + .09 * k), (.34, .004, .02), 'ink', rot=(0, 0, q * 6)) for q in (-1, 1) for k in range(5)]
