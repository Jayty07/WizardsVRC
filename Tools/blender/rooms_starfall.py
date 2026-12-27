"""The floors of Starfall Castle's rooms: where each goes up and down. The models (Starfall/Floor<Name>) are made from these in props_starfall3.py,
and lay_starfall_rooms.py asks them how high the floor is wherever it stands something. Places in a room's own metres (see floors.py)."""
import math

from floors import Floor, disc, rect, sector

T = math.tan(math.radians(7.5))


def W(z, o=.25):
    """Half a room's width, z in from its front wall."""
    return (90 + z) * T - o


def plan(top='tfloor', side='tside'):
    return Floor([(-W(0, 0), 0), (W(0, 0), 0), (W(26), 26), (-W(26), 26)], top, side)


FLOORS = {}


# ---- the Lantern Theatre: rows that climb away from the screen, and a balcony at the back, over the way in. Nothing stands between a seat and the screen.
f = FLOORS['Theatre'] = plan()
for z0, z1, h in ((8.8, 11.6, .6), (11.6, 14.4, .4), (14.4, 17.2, .2)):
    f.area(h, [(-W(z0) + 1.7, z0), (W(z0) - 1.7, z0), (W(z1) - 1.7, z1), (-W(z1) + 1.7, z1)])
f.stair((0, 7.5), (0, 8.8), 2.2, 0, .6)
f.area(.42, [(-W(23.9), 24.4), (-9, 23.9), (0, 23.6), (9, 23.9), (W(23.9), 24.4), (W(26), 26), (-W(26), 26)], 'tfloor2')
EDGE = [(-W(5.6), 5.6), (-8, 6.3), (0, 6.6), (8, 6.3), (W(5.6), 5.6)]
f.deck(7.5, [(-W(.9), .9), (W(.9), .9)] + EDGE[::-1], .42, 'tfloor', 'tceil', 'tcloth')
for q in (-1, 1):
    for x0, x1, h in ((1.35, 1.7, .35), (1.7, 2.05, .70), (2.05, 0, 1.05)):
        R = [(q * x0, .92), (q * (x1 or W(.92)), .92), (q * (x1 or W(3.3)), 3.3), (q * x0, 3.3)]; f.deck(7.5 + h, R, h, 'tfloor', 'twood', 'tcloth')
    f.post(q * 4.4, 5.9, 0, 7.08, .30, 'gold'); f.post(q * 9.4, 5.5, 0, 7.08, .30, 'gold'); f.wall((q * 1.15, 8.86), (q * (W(8.8) - 1.75), 8.86), .6, .22, .16, 'tcloth', 'gold')
for a, b in zip(EDGE, EDGE[1:]):
    f.wall(a, b, 7.5, .56, .14, 'tcloth', 'gold')


def ribbon(P, w):
    """A strip w wide along a line of (x, z), as an outline."""
    import numpy as np
    P = np.array(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1) * w / 2
    return [tuple(p) for p in P + n] + [tuple(p) for p in (P - n)[::-1]]


def wind(P, n):
    from psxkit.sculpt import bend
    return [(p[0], p[2]) for p in bend([(x, 0, z) for x, z in P], n)]


def both(*args):
    """q = -1 and 1."""
    return (-1, 1)


# ---- Fire: steps down to the forge floor between two channels of lava; landings bridged across them half way
f = FLOORS['ClassFire'] = plan()
for z0, z1, h in ((6.4, 10.6, -.4), (10.6, 14.8, -.8), (14.8, 21.4, -1.2)):
    f.area(h, rect(-9.2, 9.2, z0, z1)); f.stair((0, z0 - .5), (0, z0 + .7), 2.4, h + .4, h)
f.area(-.7, rect(-9.2, 9.2, 21.4, 26), 'tfloor2'); f.stair((0, 21.9), (0, 20.7), 9.0, -.7, -1.2)
for q in (-1, 1):
    f.area(-1.6, rect(min(q * 9.2, q * 10.6), max(q * 9.2, q * 10.6), 6.4, 24.8), 'tring', 'tside'); f.area(0, rect(min(q * 7.4, q * 9.2), max(q * 7.4, q * 9.2), 16.0, 17.6)); f.stair((q * 7.4, 16.8), (q * 5.2, 16.8), 1.6, 0, -1.2)
    f.rail([(q * 10.66, 6.4), (q * 10.66, 16.05)], 0, .95, 'iron', .5); f.rail([(q * 10.66, 17.55), (q * 10.66, 24.8)], 0, .95, 'iron', .5); f.rail([(q * 7.4, 16.0), (q * 9.2, 16.0)], 0, .95, 'iron', .5); f.rail([(q * 7.4, 17.6), (q * 9.2, 17.6)], 0, .95, 'iron', .5); f.rail([(q * 9.14, 6.4), (q * 9.14, 10.6)], -.4, .75, 'iron', .5); f.rail([(q * 9.14, 10.6), (q * 9.14, 14.8)], -.8, .75, 'iron', .5)

# ---- Ice: a frozen pond with steps round it, a snowy bank to sit up on, a loft with a slide off it
f = FLOORS['ClassIce'] = plan()
for r, h in ((8.4, -.3), (7.0, -.6), (5.7, -.9)):
    f.area(h, disc(0, 14.6, r, 18), 'tfloor2' if r < 6 else None)
f.area(.3, [(-6, 26), (-5.2, 22.8), (-3, 21.9), (3, 21.9), (5.2, 22.8), (6, 26)])
f.area(.9, [(-W(4.8), 4.8), (-10.0, 4.8), (-9.2, 8), (-9.2, 13), (-9.0, 17), (-9.8, 20.4), (-W(20.4), 20.4)]); f.stair((-10.9, 3.2), (-10.9, 4.9), 1.7, 0, .9); f.stair((-11.6, 22.0), (-11.6, 20.3), 1.9, 0, .9)
LOFT = [(7.4, 3.0), (W(3), 3.0), (W(9), 9.0), (7.4, 9.0)]
f.deck(3.7, LOFT, .26, 'tdeck', 'twood', 'twood'); f.flight((12.1, 16.6), (11.55, 9.0), 1.5, 0, 3.7, rail=(0, 1)); f.rail([(7.45, 3.05), (7.45, 7.3)], 3.7); f.rail([(8.8, 8.95), (10.7, 8.95)], 3.7); [f.post(x, z, 0, 3.44) for x, z in ((7.6, 3.2), (7.6, 8.8), (10.6, 8.8))]

# ---- Storm: the conductor's steps in the middle, benches climbing either side, a gallery for flying things from
f = FLOORS['ClassStorm'] = plan()
for r, h in ((5.8, .3), (5.05, .6), (4.3, .9), (3.55, 1.2)):
    f.area(h, disc(0, 13.2, r, 8), 'tfloor2' if r < 4 else None)
for q in (-1, 1):
    f.area(.4, [(q * 8.2, 5.4), (q * W(5.4), 5.4), (q * W(19.6), 19.6), (q * 8.2, 19.6)]); f.area(.8, [(q * 10.5, 5.4), (q * W(5.4), 5.4), (q * W(19.6), 19.6), (q * 10.5, 19.6)]); f.stair((q * 11.3, 4.2), (q * 11.3, 5.5), 1.6, 0, .8); f.stair((q * 9.35, 4.9), (q * 9.35, 5.5), 2.2, 0, .4)
    f.flight((q * 12.9, 24.6), (q * 12.2, 17.2), 1.5, 0, 3.4, rail=(1, 0) if q > 0 else (0, 1)); f.rail([(q * 10.35, 17.1), (q * 9.95, 3.6)], 3.4); [f.post(q * x, z, y, 3.14) for x, z, y in ((10.1, 3.8, 0), (10.2, 10.4, .4), (10.4, 16.9, .4))]
f.deck(3.4, [(-W(.9), .9), (W(.9), .9), (W(17.2), 17.2), (10.3, 17.2), (9.9, 3.5), (-9.9, 3.5), (-10.3, 17.2), (-W(17.2), 17.2)], .26, 'tdeck', 'twood', 'twood'); f.rail([(-9.9, 3.56), (9.9, 3.56)], 3.4)

# ---- Life: terraces of earth, a stream off the great tree's mound, planks across it
f = FLOORS['ClassLife'] = plan('tgrass', 'tside')
f.area(0, wind([(0, 0), (-.5, 5), (-1.0, 11), (0, 18.5)], 9)[0:0] or ribbon(wind([(0, -.5), (.3, 5), (-.9, 11), (-.4, 18.6)], 10), 2.6), 'tfloor'); f.area(0, rect(-W(0, 0), W(0, 0), 0, 2.6), 'tfloor')
for r, h in ((8.2, .35), (6.5, .70), (4.9, 1.05)):
    f.area(h, disc(0, 25.2, r, 16))
for q, z0 in ((-1, 4.6), (1, 11.4)):
    f.area(.5, [(q * 8.6, z0), (q * W(z0), z0), (q * W(21.4), 21.4), (q * 9.2, 21.4)]); f.area(1.0, [(q * 11.0, z0 + 1.4), (q * W(z0 + 1.4), z0 + 1.4), (q * W(21.4), 21.4), (q * 11.6, 21.4)]); f.stair((q * 7.7, z0 + 2.2), (q * 8.8, z0 + 2.2), 1.8, 0, .5, 'tstep')
STREAM = wind([(1.4, 21.0), (3.8, 17.4), (1.9, 13.2), (4.4, 9.6), (9.4, 7.6)], 14); S0, S1 = ribbon(STREAM, 1.7), disc(10.0, 7.2, 2.1, 12)
for q in (S0, S1):
    f.area(-.55, q, 'tbed', 'trock'); f.deck(-.17, q, .02, 'twater', 'twater', 'twater')
for x, z, a in ((3.05, 11.2, 0), (3.4, 16.1, 0)):
    f.deck(.09, rect(x - 1.5, x + 1.5, z - .7, z + .7), .12, 'tdeck', 'twood', 'twood'); f.rail([(x - 1.45, z - .66), (x + 1.45, z - .66)], .09, .8); f.rail([(x - 1.45, z + .66), (x + 1.45, z + .66)], .09, .8)

# ---- Balance: a way down the middle, a floor of sun as far above it as the floor of moon is below
f = FLOORS['ClassBalance'] = plan()
f.area(.8, [(-W(5), 5.0), (-2.2, 5.0), (-2.2, 20.6), (-W(20.6), 20.6)], 'tfloor2'); f.area(-.8, [(2.2, 5.0), (W(5) - 1.1, 5.0), (W(20.6) - 1.1, 20.6), (2.2, 20.6)], 'tring')
for z in (7.4, 18.0):
    f.stair((-2.15, z), (-3.8, z), 2.6, 0, .8); f.stair((2.15, z), (3.8, z), 2.6, 0, -.8)
f.rail([(2.26, 8.75), (2.26, 16.65)], 0, .85, 'gold'); f.rail([(2.26, 5.0), (2.26, 6.05)], 0, .85, 'gold'); f.rail([(2.26, 5.0), (W(5) - 1.1, 5.0)], 0, .85, 'gold'); f.rail([(2.26, 20.6), (W(20.6) - 1.1, 20.6)], 0, .85, 'gold')

# ---- Myth: a small open-air theatre, indoors: rings of steps round a floor for telling things on, a stage, a loft of costumes
f = FLOORS['ClassMyth'] = plan()
for r, h in ((8.8, -.27), (6.6, -.54), (4.3, -.81)):
    f.area(h, disc(0, 16.4, r, 20), 'tfloor2' if r < 5 else None)
f.area(.3, [(-9.4, 26), (-9.0, 20.6), (-4, 19.6), (4, 19.6), (9.0, 20.6), (9.4, 26)]); f.stair((0, 17.9), (0, 19.7), 5.0, -.81, .3)
f.deck(3.3, [(10.0, 3.2), (W(3.2), 3.2), (W(13.4), 13.4), (10.4, 13.4)], .26, 'tdeck', 'twood', 'twood'); f.flight((13.0, 20.6), (12.45, 13.4), 1.5, 0, 3.3, rail=(1, 0)); f.rail([(11.6, 13.35), (10.45, 13.35), (10.05, 3.25), (W(3.2) - .5, 3.25)], 3.3, .95, 'gold'); [f.post(x, z, 0, 3.04) for x, z in ((10.2, 3.5), (10.3, 8.4), (10.5, 13.1))]

# ---- Death: a nave going quietly down, pews either side, chapels up along the walls, a pool that shows you somebody else
f = FLOORS['ClassDeath'] = plan()
f.area(-.22, rect(-9.4, 9.4, 5.4, 22.0))
for z0, z1, h in ((5.4, 10.2, -.45), (10.2, 14.8, -.9), (14.8, 22.0, -1.35)):
    f.area(h, rect(-3.0, 3.0, z0, z1), 'tfloor2'); f.stair((0, z0 - .5), (0, z0 + .7), 3.0, h + .45, h)
f.area(-.9, rect(-5.2, 5.2, 22.0, 26), 'tfloor2'); f.stair((0, 22.6), (0, 21.4), 5.0, -.9, -1.35)
for q in (-1, 1):
    f.area(.35, [(q * 10.2, 6.4), (q * W(6.4), 6.4), (q * W(21), 21), (q * 10.2, 21)]); f.stair((q * 9.4, 7.6), (q * 10.3, 7.6), 1.8, -.22, .35); f.stair((q * 9.4, 19.4), (q * 10.3, 19.4), 1.8, -.22, .35); f.stair((q * 4.2, 17.6), (q * 3.0, 17.6), 1.6, -.22, -1.35) if False else None
f.area(-.75, disc(6.4, 19.0, 1.9, 12), 'tbed'); f.deck(-.36, disc(6.4, 19.0, 1.9, 12), .02, 'twater', 'twater', 'twater')


def gallery(f, front=(), back=(), left=(), right=()):
    """Balustrades for a room with a walk above (Walls4), and gaps in them, each (from, to)."""
    g = lambda z: W(z, 3.55)
    def line(at, lo, hi, gaps):
        for a, b in gaps:
            f.rail([at(lo), at(a)], 7.5); lo = b
        f.rail([at(lo), at(hi)], 7.5)
    line(lambda x: (x, 3.16), -g(3.2), g(3.2), front); line(lambda x: (x, 23.04), -g(23), g(23), back); line(lambda z: (-g(z), z), 3.2, 23, left); line(lambda z: (g(z), z), 3.2, 23, right)


# ---- the Looking-Glass Hall: a round floor to be seen on, four curtained corners with a glass each, a step up to the great one
f = FLOORS['Mirrors'] = plan()
f.area(-.25, disc(0, 11.2, 6.2, 18)); f.area(-.5, disc(0, 11.2, 5.4, 18), 'tfloor2')
for q in (-1, 1):
    f.area(.36, [(q * 7.8, 3.4), (q * W(3.4), 3.4), (q * W(19), 19), (q * 8.2, 19)]); [f.stair((q * 6.9, z), (q * 8.0, z), 2.0, 0, .36) for z in (5.4, 17.2)]; f.wall((q * 8.0, 11.2), (q * (W(11.2) - .05), 11.2), .36, 2.5, .22, 'tpaper', 'twood'); f.wall((q * 7.9, 3.4), (q * (W(3.4) - .05), 3.4), .36, 2.0, .20, 'tpaper', 'twood')
f.area(.3, rect(-9.4, 9.4, 20.2, 26)); f.area(.6, rect(-7.6, 7.6, 21.2, 26), 'tfloor2')

# ---- the observatory: the great glass on its steps, a pit with the sky laid out in it, desks along the walls, the walk above
f = FLOORS['Observatory'] = plan()
for r, h in ((5.7, .3), (4.9, .6), (4.1, .9), (3.4, 1.2)):
    f.area(h, disc(0, 16.6, r, 16), 'tfloor2' if r < 4 else None)
f.area(-.3, disc(0, 6.4, 3.9, 16)); f.area(-.6, disc(0, 6.4, 3.2, 16), 'tfloor2')
for q in (-1, 1):
    f.area(.45, [(q * 9.6, 8.6), (q * W(8.6), 8.6), (q * W(22), 22), (q * 10.4, 22)]); f.stair((q * 8.8, 10.4), (q * 9.8, 10.4), 1.8, 0, .45)
f.flight((-7.4, 12.4), (-7.9, 23.0), 1.5, 0, 7.5); f.flight((7.4, 12.4), (7.9, 23.0), 1.5, 0, 7.5); gallery(f, back=((-8.7, -7.1), (7.1, 8.7)))

# ---- the games parlour: two pits to play in, a step up at the back, a loft over it for people who want to think
f = FLOORS['Games'] = plan()
for q in (-1, 1):
    a, b = sorted((q * 2.0, q * 9.9)); f.area(-.3, rect(a, b, 4.4, 13.8)); a, b = sorted((q * 2.6, q * 9.3)); f.area(-.6, rect(a, b, 5.0, 13.2), 'tfloor2')
f.area(.5, [(-W(17), 17), (W(17), 17), (W(26), 26), (-W(26), 26)]); f.stair((0, 16.0), (0, 17.1), 5.0, 0, .5)
f.deck(3.7, [(5.8, 18.0), (W(18), 18.0), (W(25.9), 25.9), (5.8, 25.9)], .26, 'tdeck', 'twood', 'twood'); f.flight((-.8, 24.9), (5.8, 24.9), 1.5, .5, 3.7, rail=(1, 0)); f.rail([(5.85, 24.0), (5.85, 18.05), (W(18) - .5, 18.05)], 3.7); [f.post(x, z, .5, 3.44) for x, z in ((6.0, 18.2), (10.2, 18.2), (6.0, 23.8))]

# ---- the market's first half: boardwalks up both sides, a well in a dip, a terrace at the back and a loft over that
f = FLOORS['MarketA'] = plan()
for q in (-1, 1):
    f.area(.5, [(q * 6.2, 4.2), (q * W(4.2), 4.2), (q * W(26), 26), (q * 6.8, 26)], 'tfloor2'); [f.stair((q * 5.1, z), (q * 6.4, z), 2.0, 0, .5) for z in (6.4, 14.6)]; f.flight((q * 12.4, 13.6), (q * 13.2, 21.4), 1.5, .5, 3.9, rail=(1, 0) if q > 0 else (0, 1)); [f.post(q * x, 21.6, y, 3.64) for x, y in ((6.6, 1.0), (11.8, .5))]
f.area(-.25, disc(0, 9.6, 3.7, 14)); f.area(-.5, disc(0, 9.6, 3.0, 14)); f.area(1.0, rect(-6.75, 6.75, 18.4, 26), 'tfloor2'); f.stair((0, 16.6), (0, 18.5), 5.0, 0, 1.0)
f.deck(3.9, [(-W(21.4), 21.4), (W(21.4), 21.4), (W(25.9), 25.9), (-W(25.9), 25.9)], .26, 'tdeck', 'twood', 'twood'); f.rail([(-12.2, 21.45), (12.2, 21.45)], 3.9)

# ---- its second half: a hillside of pets, a den of cards, a loft full of sweets
f = FLOORS['MarketB'] = plan()
for x0, x1, z0, z1, h in ((-4.4, -5.0, 4.6, 19.6, .4), (-7.8, -8.4, 6.4, 18.8, .8), (-10.8, -11.4, 8.2, 18.0, 1.2)):
    f.area(h, [(-W(z0), z0), (x0, z0), (x1, z1), (-W(z1), z1)], 'tfloor2')
f.area(-.3, rect(3.2, 11.0, 6.2, 16.8)); f.area(-.6, rect(3.9, 10.3, 6.9, 16.1), 'tring'); f.area(.4, [(-W(20.2), 20.2), (W(20.2), 20.2), (W(26), 26), (-W(26), 26)]); f.stair((0, 19.2), (0, 20.3), 5.0, 0, .4)
f.deck(3.8, [(-W(20.8), 20.8), (W(20.8), 20.8), (W(25.9), 25.9), (-W(25.9), 25.9)], .26, 'tdeck', 'twood', 'twood'); f.flight((12.5, 12.8), (13.2, 20.8), 1.5, 0, 3.8, rail=(1, 0)); f.rail([(12.2, 20.85), (-W(20.8) + .5, 20.85)], 3.8); [f.post(x, 21.0, .4, 3.54) for x in (-9.6, -3.4, 3.4, 9.6)]

# ---- the Golden Crumb: booths a step up along the walls, the counter under a little loft, a sunny terrace on the sea
f = FLOORS['Cafe'] = plan()
for q in (-1, 1):
    f.area(.45, [(q * 7.9, 3.2), (q * W(3.2), 3.2), (q * W(16.6), 16.6), (q * 8.4, 16.6)], 'tfloor2'); [f.stair((q * 7.0, z), (q * 8.1, z), 1.6, 0, .45) for z in (4.4, 9.9, 15.4)]; f.stair((q * 7.2, 18.6), (q * 7.2, 20.1), 3.0, 0, .75)
f.area(.75, [(-W(20), 20), (W(20), 20), (W(26), 26), (-W(26), 26)], 'tfloor2')
f.deck(3.7, rect(-4.8, 4.8, 13.6, 19.2), .26, 'tdeck', 'twood', 'twood'); f.flight((11.6, 18.3), (4.8, 18.3), 1.5, 0, 3.7); f.rail([(4.75, 17.5), (4.75, 13.65), (-4.75, 13.65), (-4.75, 19.15), (4.75, 19.15)], 3.7); [f.post(x, z, 0, 3.44) for x in (-4.6, 4.6) for z in (13.8, 19.0)]

# ---- the Fallen Star Inn: a pit before the fire, dinner on the right a step or two up, rooms' keys at the back, a loft with the piano
f = FLOORS['Inn'] = plan()
f.area(-.35, [(-W(6.2), 6.2), (-4.0, 6.2), (-4.0, 15.8), (-W(15.8), 15.8)]); f.area(-.7, [(-W(6.9), 6.9), (-4.7, 6.9), (-4.7, 15.1), (-W(15.1), 15.1)], 'tfloor2')
f.area(.6, [(5.0, 3.6), (W(3.6), 3.6), (W(17), 17), (5.4, 17)]); [f.stair((3.8, z), (5.2, z), 2.0, 0, .6) for z in (5.4, 15.0)]; f.rail([(5.1, 6.5), (5.3, 13.9)], .6); f.area(.3, [(-W(19.4), 19.4), (W(19.4), 19.4), (W(26), 26), (-W(26), 26)]); f.stair((0, 18.6), (0, 19.5), 6.0, 0, .3)
f.deck(3.9, [(5.6, 18.6), (W(18.6), 18.6), (W(25.9), 25.9), (5.6, 25.9)], .26, 'tdeck', 'twood', 'twood'); f.flight((12.2, 11.0), (12.9, 18.6), 1.5, .6, 3.9, rail=(1, 0)); f.rail([(12.0, 18.65), (5.65, 18.65), (5.65, 25.6)], 3.9); [f.post(x, z, .3, 3.64) for x, z in ((5.8, 18.8), (10.0, 18.8), (5.8, 25.0))]

# ---- the music room: a floor to dance on, the orchestra in rising rows round it, sofas either side
f = FLOORS['Music'] = plan()
for r, h in ((7.8, .4), (10.6, .8), (13.3, 1.2)):
    f.area(h, sector(0, 10.2, r, 30, -60, 60, 12), 'tdeck')
f.stair((0, 17.2), (0, 23.6), 2.0, 0, 1.2, 'tstep', rise=.2); f.area(-.2, disc(0, 10.2, 6.3, 18)); f.area(-.4, disc(0, 10.2, 5.6, 18), 'tfloor2')
for q in (-1, 1):
    f.area(.35, [(q * 8.4, 2.6), (q * W(2.6), 2.6), (q * W(12.4), 12.4), (q * 9.0, 12.4)]); f.stair((q * 7.5, 7.4), (q * 8.6, 7.4), 2.0, 0, .35)

# ---- the library's reading room: a pit of cushions, the librarian on her island, stairs up either side of her to the walk
f = FLOORS['LibraryA'] = plan()
f.area(-.3, disc(0, 7.6, 4.5, 18)); f.area(-.6, disc(0, 7.6, 3.8, 18), 'tfloor2'); f.area(.3, disc(0, 18.0, 4.4, 14)); f.area(.6, disc(0, 18.0, 3.6, 14), 'tfloor2')
for q in (-1, 1):
    f.area(.45, [(q * 9.4, 4.2), (q * W(4.2), 4.2), (q * W(22), 22), (q * 10.2, 22)]); [f.stair((q * 8.6, z), (q * 9.6, z), 1.8, 0, .45) for z in (5.4,)]; f.flight((q * 7.2, 12.2), (q * 7.8, 23.0), 1.6, 0, 7.5)
gallery(f, back=((-8.65, -6.95), (6.95, 8.65)))

# ---- the stacks: nobody agrees how many floors there are
f = FLOORS['LibraryB'] = plan()
f.area(-.5, rect(-8.6, -2.6, 5.0, 20.6), 'tfloor2'); f.stair((-1.6, 12.6), (-2.8, 12.6), 2.0, 0, -.5); f.stair((-5.6, 4.2), (-5.6, 5.2), 2.2, 0, -.5); f.area(.9, rect(2.8, 9.0, 6.2, 20.6), 'tfloor2'); f.stair((5.9, 4.4), (5.9, 6.4), 2.4, 0, .9); f.stair((1.6, 17.4), (2.9, 17.4), 2.0, 0, .9)
f.deck(3.6, [(-8.8, 9.6), (9.2, 9.6), (9.2, 13.2), (-8.8, 13.2)], .26, 'tdeck', 'twood', 'twood'); f.flight((8.2, 20.0), (8.2, 13.2), 1.4, .9, 3.6, rail=(1, 0)); f.flight((-8.0, 13.2), (-8.6, 23.0), 1.4, 3.6, 7.5); f.rail([(-8.75, 9.65), (9.15, 9.65), (9.15, 13.15)], 3.6); f.rail([(7.4, 13.15), (-7.2, 13.15)], 3.6); f.rail([(-8.75, 9.65), (-8.75, 13.15)], 3.6); [f.post(x, z, y, 3.34) for x, y in ((-8.5, -.5), (-2.9, 0 if False else -.5), (2.4, 0), (8.9, .9)) for z in (9.8, 13.0)]; gallery(f, back=((-9.4, -7.8),))


# ================================================================== upstairs, where nothing can be dug down, only built up
# ---- the welcome hall: the castle in small on a plinth, lounges either side, a dais of boards
f = FLOORS['Welcome'] = plan()
f.area(.25, disc(0, 10.8, 3.3, 16)); f.area(.5, disc(0, 10.8, 2.6, 16), 'tfloor2')
for q in (-1, 1):
    f.area(.4, [(q * 7.4, 3.0), (q * W(3), 3.0), (q * W(18.4), 18.4), (q * 8.0, 18.4)], 'tdeck'); [f.stair((q * 6.4, z), (q * 7.6, z), 2.0, 0, .4) for z in (5.0, 16.0)]
f.area(.5, [(-W(20), 20.0), (-7, 20.0), (-3.4, 19.4), (3.4, 19.4), (7, 20.0), (W(20), 20.0), (W(26), 26), (-W(26), 26)], 'tdeck'); f.stair((0, 18.1), (0, 19.6), 5.6, 0, .5)

# ---- the common room: a ring to sit on round the kettle, games a step up on one side, a loft of blankets over the desks on the other, a dais under the great window
f = FLOORS['Kettle'] = plan()
for a0, a1 in ((26, 154), (206, 334)):
    f.area(.24, sector(0, 9.6, 2.7, 5.0, a0, a1, 8)); f.area(.46, sector(0, 9.6, 3.4, 5.0, a0 + 2, a1 - 2, 8), 'tfloor2')
f.area(.4, [(7.4, 3.0), (W(3), 3.0), (W(17.4), 17.4), (8.0, 17.4)], 'tdeck'); [f.stair((6.4, z), (7.6, z), 2.0, 0, .4) for z in (5.4, 14.6)]
f.area(.6, [(-W(19.6), 19.6), (W(19.6), 19.6), (W(26), 26), (-W(26), 26)], 'tdeck'); f.stair((0, 18.1), (0, 19.65), 6.6, 0, .6); f.area(1.02, rect(-4.9, 4.9, 24.8, 26), 'tfloor2')
f.deck(3.3, [(-W(2.2), 2.2), (-5.9, 2.2), (-5.9, 5.4), (-7.5, 5.4), (-7.5, 16.6), (-W(16.6), 16.6)], .26, 'tdeck', 'twood', 'twood'); f.flight((-6.7, 13.0), (-6.7, 5.4), 1.4, 0, 3.3, rail=(1, 0)); f.rail([(-W(2.2) + .4, 2.25), (-5.95, 2.25), (-5.95, 5.35)], 3.3); f.rail([(-7.55, 5.5), (-7.55, 16.55), (-W(16.6) + .4, 16.55)], 3.3); [f.post(x, z, 0, 3.04) for x, z in ((-6.1, 2.4), (-7.7, 9.6), (-7.7, 16.4))]

# ---- two suites to a bay: a sitting room up a step, a kitchen, a bath under the loft, the bed up in it
f = FLOORS['Suites'] = plan()
f.area(0, rect(0, 16, 4.7, 26), 'tfloor2'); f.area(0, rect(-16, 16, .9, 4.7), 'tcloth')
for q in (-1, 1):                         # (each has its own paper, on its own side of the wall between)
    f.wall((q * .061, 4.7), (q * .061, 25.95), 0, 7.05, .118, 'tpaper2' if q > 0 else 'tpaper', None)
    for a, b, y, h in ((0, 5.2, 0, 7.05), (7.0, W(4.7), 0, 7.05), (5.2, 7.0, 2.8, 4.25)):
        f.wall((q * a, 4.7), (q * b, 4.7), y, h, .24, 'tpaper2' if q > 0 else 'tpaper', None)
    [f.post(q * x, 4.7, 0, 2.8, .20) for x in (5.2, 7.0)]; f.area(.36, [(q * 7.6, 5.9), (q * W(5.9), 5.9), (q * W(16.4), 16.4), (q * 8.0, 16.4)], 'tdeck'); f.stair((q * 6.7, 11.2), (q * 7.8, 11.2), 2.4, 0, .36)
    f.deck(3.1, [(q * .13, 17.6), (q * W(17.6), 17.6), (q * W(25.9), 25.9), (q * .13, 25.9)], .26, 'tdeck', 'twood', 'twood'); f.flight((q * .95, 10.0), (q * .95, 17.6), 1.35, 0, 3.1, rail=(0, 1) if q < 0 else (1, 0)); f.rail([(q * 1.75, 17.66), (q * (W(17.6) - .4), 17.66)], 3.1); [f.post(q * x, 17.8, 0, 2.84) for x in (4.6, 9.4)]

# ---- the sleepover: a great round nest, its rim to sit on, a step up at the back for bunks and forts
f = FLOORS['Sleepover'] = plan()
for r, h in ((8.8, .3), (7.8, .6), (5.6, .3), (4.4, 0)):
    f.area(h, disc(0, 13.0, r, 20), 'tfloor2' if r < 5 or 7 < r < 8 else None)
f.area(.5, [(-W(22.4), 22.4), (W(22.4), 22.4), (W(26), 26), (-W(26), 26)]); f.stair((0, 21.8), (0, 22.5), 3.0, 0, .5)

# ---- the den: beds in the walls along a step, a ring of cushions round the lamp, the fire at the end
f = FLOORS['Den'] = plan()
for q in (-1, 1):
    f.area(.45, [(q * 9.0, 2.0), (q * W(2), 2.0), (q * W(21.6), 21.6), (q * 10.0, 21.6)]); [f.stair((q * 8.2, z), (q * 9.3, z), 2.0, 0, .45) for z in (5.0, 14.6)]
f.area(.25, disc(0, 8.4, 4.4, 16)); f.area(0, disc(0, 8.4, 3.4, 16), 'tfloor2'); f.area(.3, rect(-8.4, 8.4, 17.0, 26))

# ---- the studio: easels in the light, a stand for whoever's sitting, clay and dust under a loft for the ink and paper
f = FLOORS['Studio'] = plan()
f.area(.25, disc(5.6, 10.6, 2.6, 8)); f.area(.5, disc(5.6, 10.6, 1.9, 8), 'tfloor2'); f.deck(3.4, [(-W(15.4), 15.4), (1.4, 15.4), (1.4, 25.9), (-W(25.9), 25.9)], .26, 'tdeck', 'twood', 'twood'); f.flight((8.4, 24.9), (1.4, 24.9), 1.5, 0, 3.4, rail=(0, 1)); f.rail([(1.35, 24.0), (1.35, 15.45), (-W(15.4) + .5, 15.45)], 3.4); [f.post(x, z, 0, 3.14) for x, z in ((1.1, 15.7), (-5.4, 15.7), (-10.6, 15.7), (1.1, 23.8))]; f.area(.4, [(-W(17), 17), (-6.2, 17), (-6.2, 25.9), (-W(25.9), 25.9)]); f.stair((-5.2, 20.4), (-6.4, 20.4), 2.4, 0, .4)

# ---- the sky bar: a floor of lights with everything else a step above it, the bar higher again, a perch in the corner
f = FLOORS['SkyBar'] = plan()
f.area(.4, [(-W(3.0), 3.0), (W(3.0), 3.0), (W(26), 26), (-W(26), 26)]); f.stair((0, 2.0), (0, 3.2), 5.0, 0, .4); f.area(.2, disc(0, 10.4, 6.2, 18)); f.area(0, disc(0, 10.4, 5.5, 18), 'tfloor2'); f.area(.7, rect(-7.6, 7.6, 19.4, 26)); f.stair((0, 18.6), (0, 19.5), 9.0, .4, .7)
f.deck(3.5, [(8.6, 17.6), (W(17.6), 17.6), (W(25.9), 25.9), (8.6, 25.9)], .26, 'tdeck', 'twood', 'twood'); f.flight((12.2, 9.8), (12.8, 17.6), 1.4, .4, 3.5, rail=(1, 0)); f.rail([(11.9, 17.65), (8.65, 17.65), (8.65, 25.6)], 3.5); [f.post(x, z, .4, 3.24) for x, z in ((8.8, 17.8), (8.8, 25.0))]; f.area(.9, rect(-12.0, -7.4, 4.4, 8.2), 'tdeck'); f.stair((-6.4, 6.3), (-7.6, 6.3), 1.8, .4, .9)


# ================================================================== out of doors: things to climb in the gardens (in a garden's own frame: the middle at r 60, +z towards the tree)
def knoll(outline, top='tgrass', side='tside'):
    f = Floor(outline, top, side); f.rim = True; return f


# ---- the moon baths: the upper spring on a rockery, its overflow falling into the lower one
f = FLOORS['Rockery'] = knoll(disc(7.0, -2.6, 7.2, 14))
for r, h in ((7.2, .4), (6.1, .8), (5.1, 1.2)):
    f.area(h, disc(7.0, -2.6, r, 14))
f.stair((7.0, 4.7), (7.0, 2.3), 2.4, 0, 1.2, 'tpave')

# ---- the hammock grove's fort: a mound, a platform in the air, a slide off it
f = FLOORS['Fort'] = knoll(disc(0, 0, 5.4, 12))
for r, h in ((5.4, .35), (4.6, .7)):
    f.area(h, disc(0, 0, r, 12))
f.deck(4.1, disc(0, 0, 2.9, 8), .24, 'tdeck', 'twood', 'twood'); P = disc(0, 0, 2.82, 8); f.rail([P[k] for k in (1, 2, 3, 4, 5)], 4.1); f.rail([P[k] for k in (6, 7)], 4.1); [f.post(x * .86, z * .86, .7, 3.86, .22) for x, z in P[::2]]; f.flight((-5.2, -4.2), (-2.0, -1.8), 1.3, .35, 4.1) if False else f.flight((-7.4, 1.1), (-2.7, .5), 1.3, 0, 4.1)

# ---- the duelling circle's stands, both sides
f = FLOORS['Stands'] = None
for n, a in (('StandL', 270), ('StandR', 90)):
    f = FLOORS[n] = knoll(sector(0, 0, 11.0, 15.0, a - 38, a + 38, 10), 'tdeck'); f.area(.4, sector(0, 0, 11.0, 15.0, a - 38, a + 38, 10), 'tdeck'); f.area(.8, sector(0, 0, 12.4, 15.0, a - 38, a + 38, 10), 'tdeck'); f.area(1.2, sector(0, 0, 13.8, 15.0, a - 38, a + 38, 10), 'tdeck')
del FLOORS['Stands']

# ---- the rose garden's mound, the arbour on top
f = FLOORS['RoseMound'] = knoll(disc(0, 0, 6.3, 16))
for r, h in ((6.3, .35), (5.4, .7), (4.5, 1.05)):
    f.area(h, disc(0, 0, r, 16), 'tpave' if r < 5 else None)

# ---- the balloon's landing, the bazaar's upper row, the hill on the school green
f = FLOORS['Landing'] = knoll(disc(0, 0, 3.6, 10), 'tdeck')
f.area(1.5, disc(0, 0, 3.6, 10), 'tdeck'); f.rail(disc(0, 0, 3.45, 10)[4:] + disc(0, 0, 3.45, 10)[:2], 1.5); f.flight((0, 6.6) if False else (1.6, 6.4), (.8, 3.3), 1.6, 0, 1.5) if False else f.flight((0, 6.2), (0, 3.4), 1.8, 0, 1.5)
f = FLOORS['Row'] = knoll(rect(-6.4, 6.4, -2.2, 2.2), 'tdeck'); f.area(1.2, rect(-6.4, 6.4, -2.2, 2.2), 'tdeck'); f.flight((-9.2, 0), (-6.4, 0), 1.8, 0, 1.2); f.flight((9.2, 0), (6.4, 0), 1.8, 0, 1.2); f.rail([(-6.3, -2.1), (6.3, -2.1)], 1.2); f.rail([(6.3, 2.1), (1.4, 2.1)], 1.2); f.rail([(-1.4, 2.1), (-6.3, 2.1)], 1.2); f.flight((0, 4.9), (0, 2.2), 2.2, 0, 1.2)
f = FLOORS['Hill'] = knoll(disc(0, 0, 5.6, 14))
for r, h in ((5.6, .4), (4.5, .8), (3.4, 1.2), (2.4, 1.6)):
    f.area(h, disc(.3 * (5.6 - r), 0, r, 14))

# ---- the grotto's island and the stones across to it (from the pool's bed up)
f = FLOORS['Isle'] = knoll(disc(0, 0, 4.0, 14), 'tpave', 'trock')
f.area(1.85, disc(0, 0, 4.0, 14)); f.area(2.15, disc(.2, .1, 2.9, 12)); f.area(2.45, disc(.3, -.2, 1.5, 10))
f = FLOORS['Stone'] = knoll(disc(0, 0, .85, 9), 'tpave', 'trock'); f.area(1.8, disc(0, 0, .85, 9))
