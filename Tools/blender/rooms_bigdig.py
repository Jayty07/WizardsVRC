"""The floors of Bigdig: what you walk on on each cog (in its own place: its middle at the origin, x east, z north), and in each of its rooms (in the room's own:
the middle of its front at the origin, z going in). Ups and downs, steps, lofts and all; props_bigdig2.py builds them, the layout asks them how high they are."""
import math

import numpy as np

from floors import Floor, disc, inside, rect, sector
from props_bigdig import BOILER, COGS, GATES, HOTEL, WAYS, pt

SHOPS = dict(Outfitters=45, Wands=135, Glitter=225, Potions=315)          # the four on the square: their bearings
SHOP_R = 15.4                                   # how far out their fronts stand


def circle(R, n=None, a0=0.0):
    n = n or max(16, int(R * 2.4)); return [(R * math.sin(math.tau * k / n + a0), R * math.cos(math.tau * k / n + a0)) for k in range(n)]


def heads(name):
    """Where the ways on and off a cog meet its rim: (bearing from its middle, half the way's width)."""
    x, z = COGS[name][:2]; out = []
    for a, b, p, q, w in WAYS:
        for n, e in ((a, p), (b, q)):
            if n == name:
                out.append((math.degrees(math.atan2(e[0] - x, e[2] - z)), w / 2 + .1))
    return out


# where the buildings that stand on a cog are, in the cog's own place: the middle of the front, and which way is in
STANDS = dict(Outfitters=('Square', tuple(pt(45, SHOP_R)[[0, 2]]), 45), Wands=('Square', tuple(pt(135, SHOP_R)[[0, 2]]), 135), Glitter=('Square', tuple(pt(225, SHOP_R)[[0, 2]]), 225), Potions=('Square', tuple(pt(315, SHOP_R)[[0, 2]]), 315),
              Hangar=('Works', (-11.9, 1.59), 97.6), Canteen=('Forge', (-1.5, 2.5), 0))


def stand(name, outline):
    """A building's footprint on its cog: the cog has no floor there, the building brings its own."""
    _, (x, z), yaw = STANDS[name]; c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return [(x + a * c + b * s, z - a * s + b * c) for a, b in outline]


def _square():
    f = Floor(circle(26.5, 64), 'tpave', 'tside'); f.holes = [circle(7.5, 32), stand('Outfitters', rect(-5.3, 5.3, .05, 9.9)), stand('Wands', [(x, z + 5) for x, z in circle(5.2, 20)]), stand('Potions', rect(-5.3, 5.3, .05, 9.9)), stand('Glitter', [(-5.3, .05), (5.3, .05), (5.3, 8.0), (3.4, 9.9), (-3.4, 9.9), (-5.3, 8.0)])]
    for b in SHOPS.values():                    # boards for the shops to stand on, a listening place let down round the drill
        f.area(.14, sector(0, 0, 14.0, 26.0, b - 24, b + 24, 8), 'tdeck', 'tside')
    for b in (45, 135, 225, 315):
        f.area(-.24, sector(0, 0, 8.3, 11.8, b - 31, b + 31, 9), 'tpave', 'tside'); f.area(-.48, sector(0, 0, 8.3, 11.2, b - 27, b + 27, 8), 'tfloor2', 'tside')
    return f


def _arrive():
    return Floor(circle(12.0, 32), 'tpave', 'tside')


def _hotel():
    f = Floor(circle(21.5, 52), 'tpave', 'tside'); f.holes = [circle(18.1, 40)]; return f


def _neon():
    f = Floor(circle(19.0, 48), 'tfloor2', 'tside'); f.area(.16, circle(6.0, 24), 'tdance', 'tplate')
    f.area(.35, sector(0, 0, 11.4, 18.7, 146, 214, 8), 'tdeck', 'tside'); f.area(.70, sector(0, 0, 12.2, 18.7, 149, 211, 8), 'tdeck', 'tside')          # the stage, to the south
    f.area(.20, sector(0, 0, 11.8, 18.7, -30, 30, 8), 'tdeck', 'tside')          # the bar's
    c = pt(236, 13.2); f.area(-.24, disc(c[0], c[2], 4.7, 18), 'tplate', 'tside'); f.area(-.48, disc(c[0], c[2], 4.1, 16), 'tfloor2', 'tside')          # somewhere to sink into, on the side with the view
    f.area(.24, sector(0, 0, 10.4, 18.7, 285, 326, 6), 'tdeck', 'tside'); f.area(.24, sector(0, 0, 10.6, 18.7, 74, 108, 5), 'tdeck', 'tside'); return f


def _works():
    f = Floor(circle(17.0, 44), 'tpave', 'tside'); f.holes = [stand('Hangar', rect(-10.45, 10.45, .05, 23.95))]; return f


def _garden():
    f = Floor(circle(19.0, 48), 'tpave', 'tside'); f.area(.10, circle(15.2, 40), 'tgrass', 'tstone')
    for h, x, z, r in ((.45, -7.6, 5.4, 5.2), (.85, -8.8, 6.4, 3.5), (.45, 7.8, -7.6, 5.0), (.85, 8.8, -8.6, 3.2), (.40, -1.2, -11.0, 3.4), (.45, 6.6, 9.6, 3.0)):
        f.area(h, disc(x, z, r, 14, .3), 'tgrass', 'tstone')
    f.area(-.55, disc(-2.2, 2.0, 3.4, 18), 'tbed', 'tstone'); f.area(-.95, disc(-2.0, 2.0, 2.5, 16), 'tbed', 'tstone')          # the pond
    f.area(.14, sector(0, 0, 13.4, 19.0, 51, 67, 3), 'tpave', 'tside'); f.area(.14, sector(0, 0, 13.4, 19.0, 217, 233, 3), 'tpave', 'tside')          # its doors' sills
    # two caps big enough to sit on, and the way up them
    f.deck(3.0, disc(7.6, -6.6, 3.5, 18), .30, 'tcloth', 'tbark', 'tcloth'); f.deck(5.4, disc(1.0, -10.4, 2.9, 16), .30, 'tcloth', 'tbark', 'tcloth')
    f.flight((10.6, 1.6), (9.4, -3.7), 1.3, .10, 3.0, 'tdeck', 'tbark'); None
    f.deck(4.2, disc(4.2, -10.2, 1.35, 12), .22, 'tcloth', 'tbark', 'tcloth'); return f


def _pit():
    f = Floor(circle(17.0, 44), 'tplate2', 'tside'); f.area(.02, circle(10.6, 32), 'tpave', 'tside')
    for h, r0 in ((.45, 11.7), (.90, 13.4), (1.35, 15.1)):          # the stands
        f.area(h, sector(0, 0, r0, 16.75, 274, 274 + 296, 30), 'tdeck', 'tplate')
    for b in (304, 40, 128, 196):                # ways up through them
        for k, h in enumerate((.225, .675, 1.125)):
            r0 = (11.25, 12.95, 14.65)[k]; f.area(h, sector(0, 0, r0, r0 + .46, b - 4.4, b + 4.4, 2), 'tgrate', 'tplate')
    return f


def _forge():
    f = Floor(circle(17.0, 44), 'tpave', 'tside'); f.holes = [stand('Canteen', rect(-5.05, 5.05, .05, 13.05))]; return f


def _library():
    f = Floor(circle(15.0, 40), 'tpave', 'tside'); f.holes = [circle(11.5, 32)]; return f


def _quay():
    f = Floor(circle(18.0, 46), 'tdeck', 'tside'); f.area(-1.5, disc(4.4, -.6, 9.6, 30), 'tplate2', 'tplate'); return f


def _crown():
    f = Floor(circle(17.0, 44), 'tpave', 'tside'); f.holes = [circle(6.0, 26)]
    for b in (100, 160, 290, 340):
        f.area(-.24, sector(0, 0, 11.0, 15.4, b - 17, b + 17, 5), 'tplate', 'tside'); f.area(-.48, sector(0, 0, 11.6, 14.9, b - 14.5, b + 14.5, 4), 'tfloor2', 'tside')
    return f


def _dock():
    return Floor(circle(9.5, 28), 'tdeck', 'tside')


def _nest():
    f = Floor(circle(8.5, 28), 'tdeck', 'tside'); f.holes = [circle(4.4, 20)]; return f


def _stoop():
    return Floor(circle(4.9, 20), 'tdeck', 'tside')


def _yard():
    f = Floor(circle(11.5, 32), 'tpave', 'tside'); f.area(.02, circle(9.0, 28), 'tplate2', 'tside'); return f


# ------------------------------------------------------------------ the rooms
def _outfitters():
    f = Floor(rect(-5.2, 5.2, 0, 9.8), 'tfloor', 'tside'); f.area(.24, disc(-1.0, 5.6, 1.9, 14), 'tcloth', 'tside'); f.deck(3.7, [(-5.0, 6.9), (5.0, 6.9), (5.0, 9.6), (-5.0, 9.6)], .26, 'tdeck', 'tceil', 'tside'); f.deck(3.7, rect(3.4, 5.0, 5.4, 6.9), .26, 'tdeck', 'tceil', 'tside')
    f.flight((4.25, .9), (4.25, 5.5), 1.3, 0, 3.7, rail=(1, 0)); f.rail([(-5.0, 7.0), (3.5, 7.0), (3.5, 5.45)], 3.7, kind='gold'); return f


def _wands():
    f = Floor(circle(5.0, 24), 'tfloor', 'tside'); f.outline = [(x, z + 5.0) for x, z in circle(5.0, 24)]; f.area(.22, disc(0, 5.0, 2.0, 14), 'ttile', 'tside'); f.deck(3.6, [(x, z + 5.0) for x, z in circle(4.9, 24)], .24, 'tdeck', 'tceil', 'tside', holes=[[(x, z + 5.0) for x, z in circle(3.0, 18)]])
    for k in range(6):                          # a stair that keeps to the wall
        a0, a1 = math.radians(150 + 27 * k), math.radians(150 + 27 * (k + 1)); f.flight((3.95 * math.sin(a0), 5 + 3.95 * math.cos(a0)), (3.95 * math.sin(a1), 5 + 3.95 * math.cos(a1)), 1.3, .6 * k, .6 * (k + 1), rail=(0, 0), rise=.2)
    f.D[-1] = (3.6, sector(0, 5.0, 2.9, 4.9, -48, 150, 14), .24, 'tdeck', 'tceil', 'tside', []); f.rail(sector(0, 5.0, 2.95, 2.95, -48, 150, 12)[:13], 3.6, kind='gold', gap=.6); return f


def _glitter():
    w, c = 5.2, 1.9; f = Floor([(-w, 0), (w, 0), (w, 9.8 - c), (w - c, 9.8), (-w + c, 9.8), (-w, 9.8 - c)], 'ttile', 'tside'); f.area(-.24, disc(0, 4.8, 2.9, 16), 'tfloor2', 'tside'); f.area(.24, rect(-3.3, 3.3, 7.9, 9.8), 'tfloor', 'tside'); return f


def _potions():
    f = Floor(rect(-5.2, 5.2, 0, 9.8), 'ttile', 'tside'); f.area(.25, rect(-5.2, 5.2, 5.5, 9.8), 'tgrate', 'tplate'); f.area(.50, rect(-5.2, 5.2, 5.9, 9.8), 'tgrate', 'tplate'); f.deck(3.6, rect(-5.0, -1.2, 5.2, 9.6), .26, 'tdeck', 'tceil', 'tside')
    f.flight((-4.2, .8), (-4.2, 5.3), 1.3, 0, 3.6, rail=(0, 1)); f.rail([(-3.5, 5.3), (-1.3, 5.3), (-1.3, 9.6)], 3.6, kind='gold'); return f


def _lobby():
    f = Floor(circle(18.0, 48), 'tfloor', 'tside')
    for b in (20, 285):                         # two hollows to lounge in, and a stage of a bar
        f.area(-.24, sector(0, 0, 6.6, 13.6, b - 29, b + 29, 9), 'tfloor', 'tside'); f.area(-.48, sector(0, 0, 7.2, 13.0, b - 25.5, b + 25.5, 8), 'tfloor2', 'tside')
    f.area(.20, sector(0, 0, 10.6, 18.0, 52, 108, 8), 'tdeck', 'tside'); f.area(.24, sector(0, 0, 11.6, 18.0, 160, 208, 7), 'tdeck', 'tside'); f.area(.48, sector(0, 0, 12.2, 18.0, 162.5, 205.5, 7), 'tdeck', 'tside')
    # half a gallery, and the way up to it
    f.deck(4.2, sector(0, 0, 13.4, 17.8, 235, 235 + 215, 26), .30, 'tdeck', 'tceil', 'tside'); f.flight(tuple(pt(207, 15.9)[[0, 2]]), tuple(pt(234.5, 15.9)[[0, 2]]), 2.0, .48, 4.2, 'tdeck', 'tside', rail=(0, 1)); f.rail(sector(0, 0, 13.5, 13.5, 236, 449, 26)[:27], 4.2, kind='gold', gap=.62); return f


def _boiler():
    y, R, z0, z1 = BOILER; r = R - .35; W = lambda h: math.sqrt(max(1, r * r - (h - y) ** 2)) + .12; f = Floor([(-W(0), .3), (W(0), .3), (W(0), 9.0), (W(-2.5), 38), (-W(-2.5), 38), (-W(0), 9.0)], 'tfloor', 'tside')
    for k in range(8):                          # the rows go down to the picture
        h = -.31 * (k + 1); zz = 9.6 + 2.75 * k; f.area(h, [(-W(h), zz), (W(h), zz), (W(-2.48), 38), (-W(-2.48), 38)], 'tfloor', 'tside')
        for x in (-4.95, 4.95):
            f.area(h + .155, rect(x - .6, x + .6, zz, zz + .5), 'tdeck', 'tside')
    f.deck(4.5, [(-8.2, .4), (8.2, .4), (9.2, 1.4), (9.6, 4), (9.4, 8.6), (3.4, 8.6), (2.6, 7.4), (-2.6, 7.4), (-3.4, 8.6), (-9.4, 8.6), (-9.6, 4), (-9.2, 1.4)], .32, 'tcloth', 'tceil', 'tside'); [f.flight((q * 8.1, 1.6), (q * 8.1, 7.6), 1.35, 0, 4.5, 'tdeck', 'tside', rail=(0, 1) if q > 0 else (1, 0)) if q > 0 else None for q in (-1, 1)]
    f.D[-1][6].append(rect(7.35, 8.85, 1.7, 7.5)); f.rail([(-9.4, 8.5), (-3.4, 8.5), (-2.6, 7.3), (2.6, 7.3), (3.4, 8.5), (9.4, 8.5)], 4.5, .60, kind='gold', gap=.6); f.rail([(7.3, 7.5), (7.3, 1.65), (8.9, 1.65)], 4.5, kind='gold', gap=.6); return f


def _reading():
    f = Floor(circle(11.4, 34), 'tfloor', 'tside'); f.area(-.24, circle(4.7, 20), 'tfloor', 'tside'); f.area(-.48, circle(4.1, 18), 'tfloor2', 'tside'); f.area(.30, sector(0, 0, 7.6, 11.4, -40, 40, 8), 'tdeck', 'tside')
    f.deck(4.4, sector(0, 0, 7.8, 11.3, 88, 272, 20), .28, 'tdeck', 'tceil', 'tside'); f.flight(tuple(pt(44, 9.9)[[0, 2]]), tuple(pt(86.5, 9.9)[[0, 2]]), 1.7, 0.0, 4.4, 'tdeck', 'tside', rail=(1, 0)); f.rail(sector(0, 0, 7.9, 7.9, 88, 272, 18)[:19], 4.4, kind='gold', gap=.6); return f


def _hangar():
    f = Floor(rect(-10.4, 10.4, 0, 24.0), 'tpave', 'tside')          # its own frame: x across it, z the way to the street
    f.area(-.6, rect(-9.6, -2.6, 7.8, 16.6), 'thazard', 'tplate'); f.area(-.3, rect(-7.2, -4.8, 7.1, 7.8), 'tgrate', 'tplate')          # the pit the walker's built over
    f.area(.22, rect(3.2, 10.4, 2.0, 11.0), 'tdeck', 'tside'); f.deck(4.3, rect(5.4, 10.2, 1.0, 23.0), .30, 'tdeck', 'tceil', 'tside'); f.flight((4.5, 21.0), (4.5, 14.4), 1.5, 0, 4.3, 'tgrate', 'tside', rail=(1, 0)); f.deck(4.3, rect(3.7, 5.4, 12.4, 14.5), .30, 'tdeck', 'tceil', 'tside')
    f.rail([(5.5, 1.1), (5.5, 12.4), (3.8, 12.4), (3.8, 14.4)], 4.3, kind='gold', gap=.6); f.rail([(5.5, 14.5), (5.5, 22.9)], 4.3, kind='gold', gap=.6); [f.post(5.5, z, 0 if z > 11 else .22, 4.0, .3, 'twood') for z in (1.3, 6.6, 11.6, 17.4, 22.7)]; return f


def _canteen():
    f = Floor(rect(-5.0, 5.0, 0, 13.0), 'ttile', 'tside'); f.area(.24, rect(-5.0, 5.0, 8.6, 13.0), 'tgrate', 'tplate'); f.deck(3.5, rect(-4.8, -.6, 7.2, 12.8), .28, 'tdeck', 'tceil', 'tside'); f.flight((-4.0, 2.2), (-4.0, 7.3), 1.3, 0, 3.5, rail=(0, 1)); f.rail([(-3.3, 7.3), (-.7, 7.3), (-.7, 12.8)], 3.5, kind='gold'); [f.post(-.75, z, 0 if z < 8 else .24, 3.22, .24, 'twood') for z in (7.45, 10.2)]; return f


def _welcome():
    f = Floor(rect(-5.55, 5.55, 0, 12.2), 'tfloor', 'tside'); f.area(-.24, rect(-4.4, .6, 4.0, 9.6), 'tfloor', 'tside'); f.area(-.48, rect(-3.9, .1, 4.5, 9.1), 'tfloor2', 'tside'); f.deck(3.6, rect(1.2, 5.2, 7.0, 11.8), .28, 'tdeck', 'tceil', 'tside'); f.flight((4.5, 1.6), (4.5, 7.1), 1.3, 0, 3.6, rail=(1, 0)); f.rail([(3.8, 7.1), (1.3, 7.1), (1.3, 11.8)], 3.6, kind='gold'); return f


def _mirrors():
    f = Floor(rect(-5.55, 5.55, 0, 12.2), 'ttile', 'tside'); f.area(.20, rect(-5.55, 5.55, 7.4, 12.2), 'tdance', 'tside'); f.area(-.24, disc(0, 3.9, 2.5, 16), 'tfloor2', 'tside'); return f


def _bilge():
    f = Floor(rect(-5.55, 5.55, 0, 13.2), 'tdeck', 'tside'); f.area(.30, rect(-5.55, 5.55, 9.2, 13.2), 'tcloth', 'tside'); f.area(-.24, disc(-1.8, 5.2, 2.9, 16), 'tdeck', 'tside'); f.area(-.48, disc(-1.8, 5.2, 2.3, 14), 'tfloor2', 'tside'); f.deck(3.5, rect(1.8, 5.2, 4.6, 12.8), .28, 'tdeck', 'tceil', 'tside'); f.flight((4.5, .9), (4.5, 4.7), 1.3, 0, 3.5, rail=(1, 0)); f.rail([(3.8, 4.7), (1.9, 4.7), (1.9, 12.8)], 3.5, kind='gold'); return f


def shore_edge(n=26):
    """The line of the springs' rock where it meets the gold, by bearing: (x, z)."""
    from land import noise
    return [tuple(pt(b, 41.5 + 5.0 * noise(b * .13, 2.0, 0, 5) + 5.0 * max(0, abs(b - 230) / 30 - .55))[[0, 2]]) for b in np.linspace(202, 261, n)]


def _shore():
    """(In the hub's own place, y 0 at -31.6.)"""
    wall = [tuple(pt(b, 64.4)[[0, 2]]) for b in np.linspace(261, 202, 18)]; f = Floor(shore_edge() + wall, 'trock2', 'trock2'); f.rim = True; H = 3.6; f.area(H, shore_edge() + wall, 'tpave', 'trock2')
    for h, b, r, q in ((H + .45, 214, 57.5, 5.2), (H + .9, 213, 59.5, 3.8), (H + 1.35, 212, 61, 2.6), (H + .45, 251, 57.5, 4.6), (H + .9, 252, 59.6, 3.2)):          # terraces against the wall
        c = pt(b, r); f.area(h, disc(c[0], c[2], q, 16, .2), 'tstone', 'trock2')
    for b, r, q in POOLS:                       # the springs
        c = pt(b, r); f.area(H - .30, disc(c[0], c[2], q + .5, 18, .4), 'tstone', 'tstone'); f.area(H - .85, disc(c[0], c[2], q, 18, .4), 'tbed', 'tstone')
    return f


POOLS = [(218.5, 49.0, 3.5), (225.5, 55.5, 2.3), (241.5, 47.5, 3.0), (247.0, 53.8, 1.9)]          # bearing, how far out, how big
FLOORS = dict(Square=_square(), Arrive=_arrive(), Hotel=_hotel(), Neon=_neon(), Works=_works(), Garden=_garden(), Pit=_pit(), Forge=_forge(), Library=_library(), Quay=_quay(), Crown=_crown(), Dock=_dock(), Nest=_nest(), Yard=_yard(), Stoop=_stoop(),
              Outfitters=_outfitters(), Wands=_wands(), Glitter=_glitter(), Potions=_potions(), Lobby=_lobby(), Boiler=_boiler(), Reading=_reading(), Hangar=_hangar(), Canteen=_canteen(), Welcome=_welcome(), Mirrors=_mirrors(), Bilge=_bilge(), Shore=_shore())


def gallery(b0, b1, near=None, r0=57.0):
    """A walk along the shaft's wall (the hub's own place), giving way to the cog it joins on to."""
    A = np.linspace(b0, b1, 22); inner = []
    for b in A:
        r = r0
        if near:
            x, z, _, R, _ = COGS[near]; d = pt(b, 1.0); k = x * d[0] + z * d[2]; q = R * R - (x * x + z * z - k * k); r = max(r0, k + math.sqrt(q) - .02) if q > 0 else r0
        inner.append(tuple(pt(b, r)[[0, 2]]))
    return inner + [tuple(pt(b, 63.6)[[0, 2]]) for b in A[::-1]]


GALLERIES = dict(Arrive=(3.0, gallery(239.0, 300.0, 'Arrive')), Quay=(-20.0, gallery(252.0, 284.0, 'Quay', 56.9)))


# which tunnels open straight off a cog
SILLS = dict(Neon='GlimmerMile', Works='SprocketRow', Forge='Rustworks', Stoop='HighrollerHeights')


def openings(name):
    """Where a cog's railing leaves a gap: (bearing from its middle, half its width)."""
    x, z, y, R, well = COGS[name]; out = heads(name) + dict(Nest=[(27.9, .85)], Dock=[(-82.7, 1.15), (95.2, 1.25)]).get(name, [])          # (the scaffold's top; the airship's gangplank and the tub's)
    if name in SILLS:
        b, _ = {n: (b, y) for n, b, y in GATES}[SILLS[name]]; p = pt(b, 62.6); out.append((math.degrees(math.atan2(p[0] - x, p[2] - z)), 2.8))
    if name in GALLERIES:                       # all along where its gallery joins it
        r0 = 57.0 if name == 'Arrive' else 56.9; A = [a for a in range(0, 360, 2) if math.hypot(x + (R - .2) * math.sin(math.radians(a)), z + (R - .2) * math.cos(math.radians(a))) > r0 - .1]
        u = sum(math.sin(math.radians(a)) for a in A); v = sum(math.cos(math.radians(a)) for a in A); m = math.degrees(math.atan2(u, v)); h = max(abs((a - m + 180) % 360 - 180) for a in A); out.append((m, math.radians(h + 1) * R))
    return out


WELLS = dict(Square=[(90.0, 1.15)], Crown=[(90.0, 1.15)], Nest=[])          # the same for the railing round the drill
