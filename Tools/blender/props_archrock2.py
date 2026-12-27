"""World 2's hub, part 2 (family Archrock): the Dusty Lantern, a paddle steamer that was going upriver on the day the river stopped. It has been the saloon ever since.
Modelled where it lies, over its main deck (y 0 here is y 2 in the hub): bow to the south (-z), its wheel at the north end."""
import math

import numpy as np

from floors import rect
from land import cdt, fine, panel
from people import dk, lt
from props import prop
from props_archrock import F, TAU, mats
from props_street import cog, wheel
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec
from rooms_archrock import DECK0, DECK1, DECK2, FLOORS, HMID, HX, HZ0, HZ1, MAIN, SKY, UP1, UP2, UP3
from walls import Hole, along, beams, box_in, door, edge, fit, gaps, house, wall, win


def _floor(name, plan):
    def make(s):
        mats(s, 99); plan.build(s)
    make.__name__ = 'Floor' + name; make.salt = repr(plan); prop(F, 32, ground=None)(make)


for _n, _p in FLOORS.items():
    _floor(_n, _p)


def star(r, n=5, k=.45, a0=0.0):
    return [((r if i % 2 == 0 else r * k) * math.sin(a0 + i * math.pi / n), (r if i % 2 == 0 else r * k) * math.cos(a0 + i * math.pi / n)) for i in range(2 * n)]


def wainscot(s, a, b, holes, h=1.05, y=0.0, t=.22, mat='twood', rail='twood'):
    """Panelling along the inside of a wall (walls.py), with a rail on top."""
    with along(s, a, b, y) as l:
        for g0, g1 in gaps(t, l - t, [(o.u - o.w / 2 - .12, o.u + o.w / 2 + .12) for o in holes if o.v < h]):
            if g1 - g0 < .2:
                continue
            panel(s, [(g0, 0), (g1, 0), (g1, h), (g0, h)], [], lambda u, v: (u, v, -t - .03), mat, (2.5, 0), flip=True); s.box(((g0 + g1) / 2, h, -t - .05), (g1 - g0, .09, .12), rail); s.box(((g0 + g1) / 2, .10, -t - .05), (g1 - g0, .20, .06), rail)


# ------------------------------------------------------------------ the hull
@prop(F, 64, ground=None)
def SteamHull(s):
    """What's under the main deck, down into the sand: white planks, a red foot, a rubbing strake. Its name's for the game to write."""
    mats(s, 6); P = fine(DECK0, 3.2); n = len(P); rows = []
    for y, k, e in ((-.02, 1.0, 0), (-.34, 1.0, 0), (-.36, .955, 0), (-1.25, .93, .3), (-3.1, .74, 1.6)):
        rows.append([(x * k, y, z + (e if z < -30 else -e * .3 if z > 20 else 0)) for x, z in P])
    for i, m in ((0, 'twood'), (1, 'twood'), (2, 'thull'), (3, 'trock3')):
        V = np.array(rows[i] + rows[i + 1]); s.mesh(V, [(j, (j + 1) % n, n + (j + 1) % n, n + j)[::-1] for j in range(n)], m if i != 3 else 'tcopper', orient=False)
    if True:                                    # which side is out?
        for i in range(len(s.f)):
            f = s.f[i]; V = np.array([s.v[j] for j in f[:3]]); m = V.mean(0); q = np.cross(V[1] - V[0], V[2] - V[0]); o = np.array([m[0], 0, (m[2] + 9) * .3]) if abs(q[1]) < abs(q[0]) + abs(q[2]) else np.array([0, -1, 0])
            if q @ o < 0:
                s.f[i] = f[::-1]; s.fst[i] = s.fst[i][::-1] if s.fst[i] is not None else None
    s.tube([(x * 1.01, -.2, z) for x, z in P + P[:1]], .13, 'rope', n=5)
    for q in (-1, 1):                           # anchors, and the props the town put under her
        s.tube([(q * 7.2, -.3, -34.5), (q * 7.25, -1.6, -34.6)], .05, 'iron', n=4); s.ringtube((q * 7.3, -1.7, -34.6), .34, .07, 'iron', n=8, k=4, arc=180, rot=(0, 90, 180)); s.tube([(q * 7.3, -.9, -34.6), (q * 7.3, -2.0, -34.6)], .07, 'iron', n=5)
        for z in (-24, -12, 0, 12):
            s.tube([(q * 7.7, -.7, z), (q * 10.6, -2.3, z + .4)], .15, 'pole', n=6)


# ------------------------------------------------------------------ the deckhouses
SIDE0 = [door(6.4, 1.7, 2.9, .5, leaf='cloth', ajar=95), door(17.0, 1.7, 2.9, .5), door(34.0, 1.7, 2.9, .5)] + [win(u, .95, 1.35, 2.1, .4) for u in (9.4, 12.0, 14.4, 19.8, 22.4, 25.2, 30.6, 37.6, 40.2)]


def side0(q):
    """The main deck's side openings, u from the end that wall starts at."""
    L = HZ1 - HZ0; Z = [('d', -5.0), ('d', 12.0)] + [('w', z) for z in (-17.5, -14.8, -12.1, -9.2, -1.8, 1.6, 4.2, 8.4, 15.4, 18.0)]
    return [door(z - HZ0 if q < 0 else HZ1 - z, 1.8, 2.9, .5, hood=0) if k == 'd' else win(z - HZ0 if q < 0 else HZ1 - z, .95, 1.35, 2.2, .45) for k, z in Z]


def side1(q):
    Z = [('d', -11.9), ('d', 9.0), ('d', 17.2)] + [('w', z) for z in (-20.4, -17.2, -14.6, -8.6, -5.4, -2.2, 1.0, 4.0, 6.9 + .4, 11.4, 14.6, 19.0)]
    return [door(z - HZ0 if q < 0 else HZ1 - z, 1.3 if z > 6 else 1.8, 2.45, .35 if z > 6 else .5, leaf='cloth' if z > 6 else None, side=-1, ajar=88) if k == 'd' else win(z - HZ0 if q < 0 else HZ1 - z, .95, 1.0, 1.9, .35, shut='cloth') for k, z in Z]


BACK0 = [win(3.3, 1.0, 1.35, 2.0, .45), win(9.9, 1.0, 1.35, 2.0, .45)]
FRONT0 = [door(6.6, 3.0, 3.5, .9), win(2.6, .9, 1.8, 2.5, .5, kind='big', grid=(2, 1)), win(10.6, .9, 1.8, 2.5, .5, kind='big', grid=(2, 1))]
FRONT1 = [door(6.6, 2.6, 2.7, .7), win(2.4, .95, 1.3, 1.9, .4, shut='cloth'), win(10.8, .95, 1.3, 1.9, .4, shut='cloth')]
CORNERS = [(-HX, HZ0), (-HX, HZ1), (HX, HZ1), (HX, HZ0)]


@prop(F, 64, ground=None)
def SteamHouse0(s):
    """The main deck's walls: the saloon hall, the wall behind its stage, the card room. Slot Fabric: the doors."""
    mats(s); H = [side0(-1), BACK0, side0(1), FRONT0]; house(s, CORNERS, UP1 - .22, .0, .22, dict(enumerate(H)), out='thull', inn='tpaper', trim='twood', frame='twood')
    [wainscot(s, CORNERS[i], CORNERS[(i + 1) % 4], H[i]) for i in range(4)]
    D = [door(1.35, 1.5, 2.5, .4), door(2 * HX - 1.35, 1.5, 2.5, .4)]
    for z, q in ((HMID - .1, 1), (HMID + .1, -1)):      # between the hall and the card room: two faces
        a, b = ((HX, z), (-HX, z)) if q > 0 else ((-HX, z), (HX, z)); wall(s, a, b, UP1 - .22, 0, .2, D, out='tpaper' if q > 0 else 'tpaper2', inn=None, trim='twood')
    beams(s, -HX + .2, HX - .2, UP1 - .22, HMID + .4, HZ1 - .4, 6)
    for z in (-10.4, -7.4, -4.4, -1.4, 1.4):         # posts under the gallery
        for q in (-1, 1):
            post(s, q * 3.9, z, .04 if z < 0 else .62, UP1 - .22)


def post(s, x, z, y0, y1, r=.12, m='twood', cap='gold'):
    """A turned post with a bracket either side at its top."""
    s.box((x, y0 + .45, z), (.34, .90, .34), m); 
    s.tube([(x, y0 + .9, z), (x, y0 + 1.05, z), (x, y0 + 1.6, z), (x, y1 - .55, z), (x, y1 - .30, z), (x, y1, z)], [r * 1.35, r, r * .82, r * 1.05, r * 1.6, r * 1.9], m, n=7)
    s.belt((x, y0 + 1.0, z), r * 1.1, r * 1.1, .08, .03, cap, n=7)


@prop(F, 64, ground=None)
def SteamHouse1(s):
    """The boiler deck's walls: round the gallery, and four cabins aft with doors on to the promenade. Slot Fabric: shutters and doors."""
    mats(s); H = [side1(-1), [win(3.3, .95, 1.0, 1.9, .35, shut='cloth'), win(9.9, .95, 1.0, 1.9, .35, shut='cloth')], side1(1), FRONT1]; h = UP2 - UP1 - .26
    house(s, CORNERS, h, UP1, .22, dict(enumerate(H)), out='thull', inn='tpaper', trim='twood', frame='twood')
    [wainscot(s, CORNERS[i], CORNERS[(i + 1) % 4], H[i], .9, UP1) for i in range(4)]
    wall(s, (HX - .22, HMID - .1), (-HX + .22, HMID - .1), h, UP1, .2, (), out='tpaper', inn=None)          # the gallery's end
    zm, X = 13.1, HX - .22
    for (x0, x1, z0, z1) in ((-X, -.1, HMID + .1, zm - .1), (.1, X, HMID + .1, zm - .1), (-X, -.1, zm + .1, HZ1 - .22), (.1, X, zm + .1, HZ1 - .22)):          # the cabins' inner walls
        q = 1 if x0 > 0 else -1; far = z0 > zm - 1
        wall(s, (x0, z0), (x1, z0), h, UP1, .1, (), out='tpaper2', inn=None)
        if not far:
            wall(s, (x1, z1), (x0, z1), h, UP1, .1, (), out='tpaper2', inn=None)
        wall(s, *(((.1, z1), (.1, z0)) if q > 0 else ((-.1, z0), (-.1, z1)))[::-1], h, UP1, .1, (), out='tpaper2', inn=None)
    beams(s, -X, X, UP2 - .26, HMID + .3, HZ1 - .4, 7, .2, .22); beams(s, -X, X, UP2 - .26, HZ0 + .3, -15.8, 3, .22, .26); beams(s, -X, X, UP2 - .26, -1.0, HMID - .3, 3, .22, .26)


@prop(F, 64, ground=None)
def SteamTrim(s):
    """Posts round the decks with fretwork between them, and a scalloped edge to every roof. Slot Fabric: the scallops."""
    mats(s, 99)
    def fret(a, b, y0, y1):
        a, b = np.array(a, float), np.array(b, float); d = b - a; l = float(np.linalg.norm(d)); yaw = math.degrees(math.atan2(-d[1], d[0]))
        s.tube([(a[0], y0, a[1]), (a[0], y0 + .9, a[1]), (a[0], y1, a[1])], [.10, .075, .075], 'twood', n=6); s.box((a[0], y0 + .10, a[1]), (.26, .2, .26), 'twood')
        with s.at((a[0], y1, a[1]), (0, yaw, 0)):
            for q, x in ((1, .08), (-1, l - .08)):
                s.slab([(0, 0), (q * .80, 0), (q * .74, -.10), (q * .46, -.14), (q * .24, -.30), (q * .14, -.62), (0, -.70)], .05, 'twood', c=(x, 0, 0)); s.ringtube((x + q * .20, -.20, 0), .09, .025, 'gold', n=7, k=3)
            s.box((l / 2, -.06, 0), (l, .12, .08), 'twood')
    def round_(line, y0, y1, step=3.2, skip=()):
        P = [np.array(p, float) for p in line]
        for a, b in zip(P, P[1:]):
            l = np.linalg.norm(b - a); n = max(1, round(l / step))
            for k in range(n):
                p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
                if not any(x0 < (p[0] + q[0]) / 2 < x1 and z0 < (p[1] + q[1]) / 2 < z1 for x0, x1, z0, z1 in skip):
                    fret(p, q, y0, y1)
                elif True:
                    s.tube([(p[0], y0, p[1]), (p[0], y1, p[1])], .075, 'twood', n=6)
    for q in (-1, 1):
        round_([(q * 8.15, -24.8), (q * 8.15, 23.2)][::q], .02, UP1 - .22); round_([(q * 7.75, -21.9), (q * 7.75, 23.0)][::q], UP1, UP2 - .26)
        round_([(q * 5.0, -28.9), (q * 7.4, -27.9), (q * 8.05, -24.9)][::q], .02, UP1 - .22) ; round_([(0, -26.7), (q * 3.95, -26.3), (q * 6.8, -25.0), (q * 7.7, -22.0)][::q], UP1, UP2 - .26)
    round_([(-7.75, 23.05), (7.75, 23.05)][::-1], UP1, UP2 - .26, 3.1); round_([(-5.0, -28.95), (5.0, -28.95)], .02, UP1 - .22, 3.3)
    def scallop(line, y, r=.34):
        P = [np.array(p, float) for p in line]
        for a, b in zip(P, P[1:]):
            d = b - a; l = float(np.linalg.norm(d)); n = max(1, round(l / (2 * r))); w = l / n / 2; yaw = math.degrees(math.atan2(-d[1], d[0]))
            with s.at((a[0], y, a[1]), (0, yaw, 0)):
                O = [(0, .10), (0, 0)]
                for k in range(n):
                    O += [(2 * w * k + w * (1 - math.cos(t)), -.26 * math.sin(t)) for t in (math.pi * .28, math.pi * .5, math.pi * .72)] + [(2 * w * (k + 1), 0)]
                O += [(l, .10)]; O = O[::-1]; V = np.array([(x, y_, z) for z in (.03, -.03) for x, y_ in O]); m = len(O)
                T = cdt([O], [], (0, 0)); 
                for z, fl in ((.03, 0), (-.03, 1)):
                    at = {}; W, fs = [], []
                    for t in T:
                        g = []
                        for p in (t[::-1] if fl else t):
                            kk = (round(p[0], 4), round(p[1], 4))
                            if kk not in at:
                                at[kk] = len(W); W.append((p[0], p[1], z))
                            g.append(at[kk])
                        fs.append(tuple(g))
                    s.mesh(np.array(W), fs, 'cloth', orient=False)
    for q in (-1, 1):
        scallop([(q * 8.36, -25), (q * 8.36, 23.4)][::q][::-1] if q > 0 else [(q * 8.36, -25), (q * 8.36, 23.4)], UP1 - .30, .42); scallop([(q * 7.96, -22), (q * 7.96, 23.2)][::-1] if q > 0 else [(q * 7.96, -22), (q * 7.96, 23.2)], UP2 - .36, .42)
    scallop([(5.2, -29.26), (-5.2, -29.26)], UP1 - .30, .42); scallop([(7.0, -25.26), (4.0, -26.66), (0, -27.06), (-4.0, -26.66), (-7.0, -25.26)], UP2 - .36, .42); scallop([(-7.9, 23.26), (7.9, 23.26)], UP2 - .36, .42)


@prop(F, 64, ground=None)
def SteamTop(s):
    """On the hurricane deck: the glass lantern over the hall, the texas, the pilot house with its little dome, the two chimneys and the great lantern between them. Slots Fabric, Glow."""
    mats(s, 6); y = UP2; (x0, z0), (x1, z1) = SKY[0], SKY[2]
    for a, b in (((x0, z0), (x0, z1)), ((x0, z1), (x1, z1)), ((x1, z1), (x1, z0)), ((x1, z0), (x0, z0))):
        l = math.dist(a, b); n = round(l / 1.35); wall(s, a, b, 1.25, y - .1, .14, [win(l * (k + .5) / n, .22, l / n - .22, .84, kind='lit', b=.07, grid=(2, 1)) for k in range(n)], out='twood', inn='twood', trim='twood', panes='glass')
    R = [(x0 - .3, y + 1.15, z0 - .3), (x1 + .3, y + 1.15, z0 - .3), (x1 + .3, y + 1.15, z1 + .3), (x0 - .3, y + 1.15, z1 + .3)]; T = [(-.5, y + 2.0, z0 + 1.6), (.5, y + 2.0, z0 + 1.6), (.5, y + 2.0, z1 - 1.6), (-.5, y + 2.0, z1 - 1.6)]
    for i in range(4):
        j = (i + 1) % 4; q = [R[j], R[i], T[i], T[j]]; s.mesh(np.array(q), [(0, 1, 2, 3)], 'troof', orient=False); s.mesh(np.array([(p[0], p[1] - .06, p[2]) for p in q]), [(3, 2, 1, 0)], 'tceil', orient=False)
    s.mesh(np.array(T), [(3, 2, 1, 0)], 'troof', orient=False); [s.box((0, y + 2.1, z), (.14, .5, .14), 'gold') for z in np.linspace(z0 + 1.8, z1 - 1.8, 6)]; s.tube([(0, y + 2.32, z0 + 1.8), (0, y + 2.32, z1 - 1.8)], .05, 'gold', n=5)
    # the texas: the captain's quarters
    C4 = [(-3.3, 4.0), (-3.3, 15.8), (3.3, 15.8), (3.3, 4.0)]; H = {0: [win(2.0, .9, 1.0, 1.5, .3, shut='cloth'), win(9.9, .9, 1.0, 1.5, .3, shut='cloth')], 1: [door(3.3, 1.3, 2.4, .35)], 2: [win(2.2, .9, 1.0, 1.5, .3, shut='cloth'), win(5.9, .9, 1.0, 1.5, .3, shut='cloth'), win(9.6, .9, 1.0, 1.5, .3, shut='cloth')], 3: [door(3.3, 1.3, 2.4, .35), win(1.3, .9, .9, 1.5, .3), win(5.3, .9, .9, 1.5, .3)]}
    house(s, C4, UP3 - UP2 - .24, y, .2, H, out='thull', inn='tpaper', trim='twood'); [wainscot(s, C4[i], C4[(i + 1) % 4], H.get(i, ()), .9, y, .2) for i in range(4)]
    # the pilot house: windows all round, a dome, and a star on top
    y = UP3; C8 = [(-2.4, 5.4), (-2.4, 9.8), (-1.2, 11.0), (1.2, 11.0), (2.4, 9.8), (2.4, 5.4), (1.2, 4.2), (-1.2, 4.2)]; HO = {}
    for i in range(8):
        l = math.dist(C8[i], C8[(i + 1) % 8]); HO[i] = [door(l / 2, 1.25, 2.4, .3)] if i == 2 else [win(l * (k + .5) / max(1, round(l / 1.5)), 1.0, l / max(1, round(l / 1.5)) - .30, 1.35, b=.08, grid=(1, 1)) for k in range(max(1, round(l / 1.5)))]
    house(s, C8, 2.75, y, .16, HO, out='thull', inn='twood', trim='twood'); P = np.array(C8) * 1.0; m = np.array([0, 7.6]); rings = []
    for k, h in ((1.16, 2.72), (1.18, 2.86), (.92, 3.25), (.66, 3.85), (.36, 4.35), (.10, 4.60)):
        rings.append([(m[0] + (p[0] - m[0]) * k, y + h, m[1] + (p[1] - m[1]) * k) for p in P])
    s.rings(rings, 'tcopper', cap0=False, crease=25); s.rings([[(m[0] + (p[0] - m[0]) * k, y + h, m[1] + (p[1] - m[1]) * k) for p in P] for k, h in ((1.15, 2.70), (.90, 3.05), (.1, 3.9))][::-1], 'tceil', cap0=False, cap1=False, orient=False)
    s.tube([(0, y + 4.5, 7.6), (0, y + 6.0, 7.6)], [.07, .04], 'gold', n=5); s.blob((0, y + 4.85, 7.6), .20, 'gold', n=8, k=5); s.slab(star(.52), .10, 'gold', c=(0, y + 6.3, 7.6)); s.blob((0, y + 6.3, 7.6), (.17, .17, .12), 'spirit', n=6, k=4)
    # the chimneys, and what hangs between them
    for q in (-1, 1):
        x, z = q * 3.5, -26.0 + .55; s.tube([(x, UP1 - .4, z), (x, 24.0, z)], [.72, .62], 'night', n=12); [s.belt((x, h, z), .70, .70, .26, .05, 'brassy', n=12) for h in (UP2 + 1.0, 14.5, 18.8, 22.6)]
        s.rings([s.ring((x, h, z), r, r, 12) for h, r in ((23.6, .64), (24.2, .95), (24.5, 1.02), (24.6, .84))], 'brassy', cap0=False, cap1=False, crease=30)
        for k in range(12):                     # a crown of iron feathers
            a = k * TAU / 12; o = np.array([math.cos(a), 0, math.sin(a)]); s.spike(vec(x, 24.4, z) + o * .92, vec(x, 25.5, z) + o * 1.45, .20, 'brassy', n=4, steps=2, flat=(1, .3), curl=tuple(o * .12))
        s.rings([s.ring((x, h, z), r, r, 10) for h, r in ((24.45, .80), (24.1, .60), (23.0, .56))], 'glow', cap0=False, crease=30, orient=False)
        [s.tube([(x, 21.0, z), (x + q * a, UP2, z + b)], .025, 'iron', n=3) for a, b in ((3.0, 2.6), (2.6, 14))]
    z = -25.45; s.tube([(-3.0, 20.6, z), (3.0, 20.6, z)], .09, 'brassy', n=6); s.tube([(0, 20.6, z), (0, 19.9, z)], .05, 'iron', n=4); [s.ringtube((q * 1.6, 20.6, z), .5, .05, 'brassy', n=9, k=3) for q in (-1, 1)]
    s.rings([s.ring((0, h, z), r, r, 8) for h, r in ((19.9, .10), (19.6, .55), (19.35, 1.15), (19.25, 1.20), (19.15, .95))], 'brassy', crease=20); s.rings([s.ring((0, h, z), r, r, 8) for h, r in ((19.15, .82), (18.1, 1.0), (16.9, .74))], 'spirit', crease=20); s.rings([s.ring((0, h, z), r, r, 8) for h, r in ((16.9, .92), (16.75, 1.0), (16.5, .7), (16.3, .2))], 'brassy', crease=20)
    for k in range(8):
        a = (k + .5) * TAU / 8; s.tube([(math.cos(a) * .92, 19.15, z + math.sin(a) * .92), (math.cos(a) * 1.10, 18.1, z + math.sin(a) * 1.10), (math.cos(a) * .86, 16.9, z + math.sin(a) * .86)], .045, 'brassy', n=4)


@prop(F, 64)
def Boilers(s):
    """Her boilers, on the foredeck between the stairs: three drums in brick, fire doors open on something that isn't quite fire. Faces -z. Slot Glow."""
    mats(s, 6); s.box((0, .95, 0), (5.4, 1.9, 2.6), 'tstone')
    for q in (-1, 0, 1):
        x = q * 1.75; s.tube([(x, 2.0, -1.45), (x, 2.0, 1.45)], .82, 'rustm', n=12); s.tube([(x, 2.0, -1.52), (x, 2.0, -1.44)], .70, 'brassy', n=12); s.blob((x, 2.0, -1.5), (.30, .30, .12), 'steel', n=8, k=4); [s.blob((x + .55 * math.cos(a), 2.0 + .55 * math.sin(a), -1.53), .05, 'iron', n=5, k=3) for a in np.linspace(0, TAU, 9)[:-1]]
        s.box((x, .80, -1.32), (1.05, .86, .08), 'iron'); s.box((x, .80, -1.37), (.80, .62, .04), 'spirit'); [s.box((x + d, .80, -1.40), (.06, .62, .04), 'iron') for d in (-.26, 0, .26)]
        with s.at((x + .55, .80, -1.38), (0, 62, 0)):
            s.box((.40, 0, 0), (.84, .74, .07), 'iron'); s.tube([(.66, .1, -.06), (.66, -.1, -.06)], .03, 'brass', n=4)
        s.tube([(x, 2.75, .3), (x, 3.3, .3), (0, 3.55, .3)] if q else [(0, 2.8, .3), (0, 4.6, .3)], .16, 'brassy', n=7)
    s.ringtube((2.72, 2.6, -1.0), .22, .04, 'brass', n=9, k=3)


@prop(F, 64)
def WheelFrame(s):
    """What holds the great wheel out behind her stern: two long timbers, bearings, stays. Its axle's at (0, 3.6, 5.6) from here (the stern's middle, at the main deck). +z astern."""
    mats(s, 8)
    for q in (-1, 1):
        x = q * 6.9; s.box((x, 3.0, 2.7), (.5, .62, 10.6), 'twood', rot=(-4, 0, 0)); s.box((x, 1.42, .4), (.42, 3.44, .42), 'twood'); s.box((x, 3.6, 5.6), (.72, 1.1, 1.2), 'iron'); s.tube([(x, 7.72, -2.4), (x, 3.6, 7.4)], .05, 'iron', n=4); s.tube([(x, 7.8, -2.4), (x, 0, -3.4)], .18, 'twood', n=6)
        s.tube([(x - q * .5, 3.6, 5.6), (x + q * .55, 3.6, 5.6)], .34, 'brassy', n=10); s.tube([(x, 3.4, 5.4), (x, 1.2, 1.0)], .11, 'steel', n=5)
    s.box((0, 5.9, -.5), (14.0, .3, .3), 'twood')


@prop(F, 64, ground=None)
def PaddleWheel(s):
    """The great wheel, turning about x through the origin: three red rims, spokes, and a paddle at every spoke. Seats hang from it (WheelSeat). Slot Paint: the rims."""
    mats(s, 99); R, n = 5.4, 12
    s.tube([(-6.6, 0, 0), (6.6, 0, 0)], .26, 'iron', n=8)
    for x in (-5.2, 0, 5.2):
        s.ringtube((x, 0, 0), R * .97, .13, 'paint', n=24, k=4, rot=(0, 90, 0)); s.ringtube((x, 0, 0), R * .62, .09, 'paint', n=18, k=4, rot=(0, 90, 0)); s.tube([(x - .28, 0, 0), (x + .28, 0, 0)], .62, 'brassy', n=12)
        for k in range(n):
            a = k * TAU / n; s.tube([(x, .5 * math.cos(a), .5 * math.sin(a)), (x, R * 1.02 * math.cos(a), R * 1.02 * math.sin(a))], .085, 'plank', n=4)
    for k in range(n):
        a = math.degrees(k * TAU / n)
        with s.at((0, 0, 0), (a, 0, 0)):
            s.box((0, R - .42, .08), (11.4, .95, .12), 'plank'); s.box((0, R + .02, .08), (11.4, .10, .18), 'iron')


@prop(F, 64, ground=None)
def WheelSeat(s):
    """A swing seat for two that hangs from the great wheel, its pin at the origin; it sits at y -1.55, looking towards -x... and back. Slots Fabric, Paint."""
    mats(s, 99); [s.tube([(q * .82, 0, 0), (q * .82, -1.0, -.28), (q * .80, -1.6, -.30)], .04, 'brassy', n=4) for q in (-1, 1)]; s.tube([(-.95, 0, 0), (.95, 0, 0)], .06, 'brassy', n=5)
    s.box((0, -1.62, .02), (1.62, .10, .66), 'paint', bevel=.02); s.box((0, -1.55, .04), (1.46, .10, .54), 'cloth', bevel=.03); s.box((0, -1.22, -.32), (1.62, .74, .08), 'paint', rot=(-8, 0, 0), bevel=.02); [s.box((q * .80, -1.36, .02), (.07, .08, .62), 'paint') for q in (-1, 1)]; s.box((0, -1.98, .44), (1.4, .06, .26), 'plank'); [s.tube([(q * .62, -1.64, .30), (q * .62, -1.98, .44)], .03, 'brassy', n=4) for q in (-1, 1)]
    s.sheet(lambda u, v: vec((u - .5) * 1.96, .12 + .22 * math.sin(v * math.pi) - .05 * abs(math.sin(u * math.pi * 4)) * (abs(v - .5) * 2) ** 3, (v - .5) * 1.5), 8, 4, .03, 'cloth')


@prop(F, 64)
def Capstan(s):
    """The foredeck's capstan, a rope round it and its bars in. Slot Paint."""
    mats(s, 99); s.lathe([(.62, 0), (.62, .10), (.40, .20), (.30, .55), (.42, .85), (.56, .92), (.56, 1.12), (.30, 1.20)], 'paint', n=10); [s.ringtube((0, .42 + .1 * k, 0), .37, .05, 'rope', n=9, k=4, rot=(90, 0, 0)) for k in range(3)]; [s.tube([(0, 1.02, 0), (1.25 * math.cos(a), 1.02, 1.25 * math.sin(a))], .045, 'pole', n=5) for a in np.linspace(.3, .3 + TAU, 7)[:-1]]; s.tube(bend([(.36, .42, 0), (.9, .1, .3), (1.6, .05, -.2), (2.2, .05, .5)], 7), .05, 'rope', n=4)


@prop(F, 64)
def ShipWheel(s):
    """The pilot's wheel on its stand, 2 m across: half of it below the floor in a slot, as they were. Faces -z (you stand behind, at +z). Slot Glow."""
    mats(s, 99); s.box((0, .62, -.34), (.34, 1.24, .30), 'darkt'); s.ringtube((0, 1.0, 0), .86, .055, 'wood', n=16, k=5); s.ringtube((0, 1.0, 0), .34, .05, 'brass', n=10, k=4); s.blob((0, 1.0, 0), (.15, .15, .10), 'brass', n=8, k=4); s.blob((0, 1.0, .08), (.08, .08, .05), 'spirit', n=6, k=3)
    for k in range(10):
        a = k * TAU / 10; o = vec(math.cos(a), math.sin(a), 0); p0, p1 = vec(0, 1.0, 0) + o * .12, vec(0, 1.0, 0) + o * 1.08
        if p1[1] > .02:
            s.tube([p0, p0 + o * .7, p0 + o * .76, p1], [.03, .035, .05, .035], 'wood', n=5)
    s.box((0, .04, 0), (.5, .08, .9), 'darkt')


@prop(F, 64)
def SteamBell(s):
    """A brass bell in a frame with a rope to pull. The bell's at y 1.5."""
    mats(s, 99); [s.tube([(q * .42, 0, 0), (q * .40, 1.8, 0)], .05, 'iron', n=5) for q in (-1, 1)]; s.box((0, 1.84, 0), (1.0, .10, .12), 'iron'); s.lathe([(.36, 1.18), (.34, 1.24), (.24, 1.40), (.19, 1.62), (.10, 1.74), (0, 1.78)], 'brass', n=10); s.blob((0, 1.18, 0), .07, 'iron', n=6, k=4); s.tube([(0, 1.12, 0), (.03, .55, .02)], .02, 'rope', n=3); s.blob((.03, .5, .02), .05, 'rope', n=5, k=3)
