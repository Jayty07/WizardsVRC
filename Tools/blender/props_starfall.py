"""World 1's hub, Starfall Castle (family Starfall): the island, the great tree, its decks and bridges, and the ring castle round it.
Where each piece stands is lay_starfall.py's business. The island and the tree are modelled where they stand, round (0, 0, 0), north = +Z;
the castle's pieces in a bay's own frame: x along the wall, z = 0 the front wall's face, +z outwards into the rooms, y 0 its floor.

Heights: grotto -4.5, commons 1.5, gardens 4.5, promenade and halls 6, gallery 13.5, upper gallery and roof gardens 21, canopy deck 17, crow's nest 38."""
import math

import numpy as np

from people import dk, lt
from props import prop
from props_green import card, clump, flower, greens
from props_rooms import candle, kit, paw
from props_street import cog, wheel
from props_town import beam, panes, quad
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec

F = 'Starfall'
TAU = math.tau
GROTTO, COMMONS, GARDEN, HALL, GALLERY, UPPER, CANOPY, NEST = -4.5, 1.5, 4.5, 6.0, 13.5, 21.0, 17.0, 38.0
R_TREE, R_COMMONS, R_WALK, R_CANAL0, R_CANAL1, R_GARDEN, R_PROM, R_ARC, R_ROOM, R_BACK, R_SEA = 15, 33, 34.5, 42, 48, 72, 73.5, 82, 90, 116, 134
BAY = 15.0
WALL = [((-40, -40, -9), (40, 60, -.02))]
TILES = ('Wall', 'Roof', 'Trim', 'Stone', 'Gold', 'Cloth', 'Bark', 'Leaf', 'Grass', 'Rock', 'Water', 'Pave', 'Mosaic', 'Floor', 'Paper', 'Wood', 'Bed', 'Hedge', 'Ceil', 'Ring', 'Step', 'Side', 'Deck', 'Floor2', 'Paper2')


def mats(s, step=5.0):
    kit(s); greens(s)
    for n in TILES:
        s.paint('t' + n.lower(), 'tile', C(1, 1, 1), slot='@' + n)
    s.paint('trim2', 'stone', C(.86, .82, .88), crack=3); s.paint('dark', 'wood', C(.33, .20, .13), grain='x'); s.paint('night', 'plain', C(.10, .08, .16)); s.paint('lampg', 'glow', C(1, .84, .48), hot=C(1, .97, .78)); s.paint('rope', 'rope', C(.80, .64, .40)); s.paint('plank', 'wood', C(.62, .42, .27), grain='x', planks=3); s.paint('blossom', 'plain', C(1, 1, 1), slot='Petal', brush=.3); s.paint('cloth', 'cloth', C(.95, .95, .95), folds=2, slot='Fabric'); s.step = step


def pt(r, b, y=0.0):
    b = math.radians(b); return np.array([r * math.sin(b), y, r * math.cos(b)])


def turn(b):
    return (0, b, 0)


def face_up(s, pts, mat, st=None):
    """One face, whichever way its points go round, looking up."""
    p = np.array(pts, float); n = np.cross(p[1] - p[0], p[2] - p[0]); i = tuple(range(len(p)))
    if n[1] < 0:
        i = i[::-1]
    s.mesh(p, [i], mat, st=None if st is None else [[st[k] for k in i]], orient=False)


# ------------------------------------------------------------------ the island: rings of ground, each cell a height and a surface
SEG = 192                                       # wedges round; an avenue is six of them near the middle, four further out
RINGS = [6.5, 9, 12, 15, 18, 21, 24, 27, 30, 33, 34.5, 36.5, 38.5, 40, 42, 45, 48, 49, 52, 56, 60, 64, 68, 70.5, 72, 73.5, 76, 79.5, 82, 86, 90, 91, 96, 103, 110, 116, 118, 122, 128, 133, 134.4]
AVENUES = [k * 45 for k in range(8)]


def off(b, c):
    return abs((b - c + 180) % 360 - 180)


def avenue(b, r, half=4.0):
    """How near a bearing is to an avenue's middle, in metres either side."""
    return min(math.radians(off(b, a)) * r for a in AVENUES)


GATE_AT = (90, 135, 180, 225, 270, 315)
DORMS = [i for i in range(24) if i * 15 not in GATE_AT]          # the bays with a dorm house on the sea wall
WAYS = ((-4.5, 4.5), (13.0, 17.7))              # ... and the gaps it needs in the wall, metres along it from the bay's middle


def along(b, r):
    """(bay, metres along from its middle, clockwise) of a bearing."""
    i = round(b / BAY) % 24; return i, math.radians((b - i * BAY + 180) % 360 - 180) * r


def seaway(b):
    """Is this a gap in the sea wall (a tunnel's causeway, or a way to a dorm house)?"""
    if min(off(b, a) for a in GATE_AT) * math.pi / 180 * R_SEA < 4.6:
        return True
    i, x = along(b, R_SEA); return i in DORMS and any(a < x < c for a, c in WAYS)


def ledge(b):
    """Is the cliff cut down here for something to stand on?"""
    i, x = along(b, R_SEA); return min(off(b, a) for a in GATE_AT) * math.pi / 180 * R_SEA < 4.6 or i in DORMS and -8.9 < x < 17.7


def ground(b, r):
    """(height, surface) at bearing b, r from the middle. None = no ground here."""
    if r < R_COMMONS:
        for c in (45, 225):                     # the two ways down to the grotto
            if 25.4 < r < 30.6 and -17 < (b - c + 180) % 360 - 180 < 7.6:
                return None
        return COMMONS, 'mosaic' if r < 9 or 18 < r < 21 else 'ring'
    if r < 40 and min(off(b, a) for a in (0, 90, 180, 270)) * math.pi / 180 * r < 4.9:
        return COMMONS, 'ring'                  # (what the steps down stand in)
    if r < R_WALK:
        return GARDEN + .7, 'stone'
    if r < R_CANAL0:
        return GARDEN, 'pave' if r < 38.5 or avenue(b, r) < 4 else 'grass'
    if r < R_CANAL1:
        return GARDEN - 2.2, 'bed'
    if r < 70.5:
        for c in (112.5, 157.5):                # the training yard and the duelling circle are paved round
            x = np.linalg.norm(pt(r, b) - pt(60, c))
            if x < 11.2:
                return GARDEN, 'pave'
        return GARDEN, 'pave' if avenue(b, r) < (3.6 if min(off(b, a) for a in (0, 90, 180, 270)) < 20 else 2.8) or r < 49 else 'grass'
    if r < R_PROM:
        return (GARDEN, 'pave') if avenue(b, r) < 4.2 else (HALL + .75, 'hedge') if r > 72 else (GARDEN, 'grass')
    if r < R_ARC:
        return HALL, 'mosaic' if 76 < r < 79.5 else 'ring'
    if 90 < r < 91 and min(off(b, a) for a in GATE_AT) > 7.5:         # (a sill under the straight fronts, which the round promenade doesn't quite meet)
        return HALL - .02, 'pave'
    if r < R_BACK + 2:                          # (the rooms have floors of their own; the gatehouses don't)
        return (HALL, 'pave') if r < 90 or r > R_BACK or min(off(b, a) for a in (90, 135, 180, 225, 270, 315)) < 7.5 else None
    if r < R_SEA - 1:
        return HALL, 'pave' if 122 < r < 128 or min(off(b, a) for a in (45, 90, 135, 180, 225, 270, 315)) * math.pi / 180 * r < 4.4 else 'grass'
    return (HALL, 'pave') if seaway(b) else (HALL + 1.1, 'stone')


SURF = dict(mosaic=('tmosaic', 4.0), ring=('tring', 4.2), pave=('tpave', 4.0), grass=('tgrass', 0), bed=('tbed', 0), hedge=('thedge', 0), stone=('ttrim', 0), floor=('tfloor', 0))


def isle(s, b0, b1, r0, r1, riser='tstone'):
    """The ground from bearing b0 to b1 and r0 to r1, with the walls between its heights."""
    rs = [r0] + [r for r in RINGS if r0 < r < r1] + [r1]; n = SEG // 360 if False else None; d = 360 / SEG; i0, i1 = round(b0 / d), round(b1 / d); g = {}
    for j in range(len(rs) - 1):
        for i in range(i0 - 1, i1 + 1):
            g[i, j] = ground((i + .5) * d, (rs[j] + rs[j + 1]) / 2)
    out = {}
    for j in range(len(rs) - 1):
        a, c = rs[j], rs[j + 1]; most = 1; i = i0            # (never two wedges in one: a longer chord wouldn't meet its neighbours' edge)
        while i < i1:
            q = g[i, j]
            if q is None:
                i += 1; continue
            k = i + 1
            while k < i1 and k - i < most and g[k, j] == q:
                k += 1
            h, m = q; paint, tile = SURF[m]; P = [pt(a, i * d, h), pt(c, i * d, h), pt(c, k * d, h), pt(a, k * d, h)]; mid = (a + c) / 2; t = tile or 1.0; around = lambda x: math.radians(x * d) * (round(mid / 6) * 6 + 3) / t
            face_up(s, P, paint, [(around(i), a / t), (around(i), c / t), (around(k), c / t), (around(k), a / t)] if tile else None); i = k
        for i in range(i0, i1):                 # walls: to the next ring out, and round to the next wedge
            q = g[i, j]; o = g.get((i, j + 1)) if j + 2 < len(rs) else ground((i + .5) * d, r1 + .3) if r1 < 100 else None          # (the inner piece builds the wall where the two pieces meet)
            if q and o and abs(q[0] - o[0]) > .01:
                wall(s, pt(c, i * d), pt(c, (i + 1) * d), min(q[0], o[0]), max(q[0], o[0]), riser, out_=q[0] > o[0])
            if q and j + 2 == len(rs) and r1 > 100:         # the shore: down behind the cliff's edge
                wall(s, pt(c, i * d), pt(c, (i + 1) * d), HALL - .9, q[0], riser, out_=True)
            w = g.get((i + 1, j))
            if q and w and i + 1 < i1 + 1 and abs(q[0] - w[0]) > .01:
                x = (i + 1) * d; e = pt(1, x + 90); wall(s, pt(a, x), pt(c, x), min(q[0], w[0]), max(q[0], w[0]), riser, toward=e if q[0] > w[0] else -e)


def wall(s, a, b, y0, y1, mat, out_=None, toward=None):
    """An upright face from a to b, facing 'toward' (or away from the middle, or to it)."""
    a, b = np.array(a, float), np.array(b, float); P = np.array([a + [0, y0, 0], b + [0, y0, 0], b + [0, y1, 0], a + [0, y1, 0]]); n = np.cross(P[1] - P[0], P[2] - P[0]); want = np.array(toward, float) if toward is not None else (a + b) * (1 if out_ else -1); f = (0, 1, 2, 3)
    if n @ want < 0:
        f = f[::-1]
    s.mesh(P, [f], mat, orient=False)


@prop(F, 16, n=8, ground=-999)
def Ground(s, i):
    """An eighth of the island inside the promenade: commons, garden walk, canal, gardens."""
    mats(s, 4.0); isle(s, i * 45, i * 45 + 45, 0, R_PROM)


@prop(F, 16, n=8, ground=-999)
def Outer(s, i):
    """An eighth of the promenade, the halls' floors and the sea walk."""
    mats(s, 6.0); isle(s, i * 45, i * 45 + 45, R_PROM, 134.4)


@prop(F, 16, n=8, ground=-999)
def Cliff(s, i):
    """An eighth of the island's shore: cliffs in shelves and buttresses, going down into the sea, tufted on top, cut to a ledge where a tunnel's causeway or a dorm house stands."""
    mats(s, 7); r = np.random.default_rng(40 + i); n = 24; d = 45 / n; B = np.linspace(i * 45, i * 45 + 45, n + 1); lump = lambda b, k: 2.4 * math.sin(math.radians(b * 8 + k * 40)) + 1.6 * math.sin(math.radians(b * 24 + k * 90)) + 1.0 * math.sin(math.radians(b * 48 + k * 17))
    prof = [(134.4, 7.1), (135.4, 6.9), (136.6, 4.6), (139.5, 3.8), (140.6, .6), (144.5, -.4), (145.6, -4.2), (149.5, -5.4), (151, -9)]; cut = [ledge(b + d / 2) for b in np.concatenate([[B[0] - d], B])]           # (wedge j lies between B[j - 1] and B[j])

    def P(k, j, low):
        b = B[j]; a, y = prof[k]; y += .5 * lump(b * 2, k + 3) if 1 < k < 8 else 0; return pt(max(a + lump(b, k) * min(1, k / 2), 134.4 + .4 * k), b, min(y, HALL - .12 - .1 * k) if low and k < 4 else y)          # (never in behind the shore)
    for k in range(len(prof) - 1):
        for j in range(n):
            low = cut[j + 1]; q = [P(k, j, low), P(k, j + 1, low), P(k + 1, j + 1, low), P(k + 1, j, low)]; quadz(s, q, 'tgrass' if k in (0, 2) and not low else 'trock', pt(1, B[j]) + [0, .6, 0])
    for j in range(n + 1):                      # the sides of the cuts
        if cut[j] != cut[j + 1]:
            for k in range(4):
                a, b, c, e = P(k, j, True), P(k + 1, j, True), P(k + 1, j, False), P(k, j, False)
                if c[1] - b[1] > .01 or e[1] - a[1] > .01:
                    quadz(s, [a, b, e] if c[1] - b[1] < .01 else [a, b, c] if e[1] - a[1] < .01 else [a, b, c, e], 'trock', pt(1, B[j] + 90) * (1 if cut[j + 1] else -1))
    for k in range(5):
        b = r.uniform(i * 45 + 3, i * 45 + 42); q = r.uniform(152, 160); h = r.uniform(4, 9); s.blob(pt(q, b, -8 + h * .3), (r.uniform(3, 5), h, r.uniform(3, 5)), 'trock', n=7, k=4, power=2.6, crease=25)


# ------------------------------------------------------------------ stairs
def flight(s, r0, y0, r1, y1, b, w, tread='tstone', riser='ttrim', cheeks=True, n=None, spread=False, under=None):
    """A straight flight on an avenue's line, from (r0, y0) to (r1, y1), w wide."""
    n = n or max(2, round(abs(y1 - y0) / .3)); o, t = pt(1, b), pt(1, b + 90); up = 1 if y1 > y0 else -1
    for k in range(n):
        a, c = lerp(r0, r1, k / n), lerp(r0, r1, (k + 1) / n); y = y0 + (y1 - y0) * (k + (1 if up > 0 else 0)) / n; yb = y - (y1 - y0) / n * up; ww = w * (1 + (.16 * (1 - k / n) if spread else 0)); P = [o * a + t * ww / 2, o * c + t * ww / 2, o * c - t * ww / 2, o * a - t * ww / 2]; face_up(s, [p + [0, y, 0] for p in P], tread)
        e = a if up > 0 else c; q = o * e; wall(s, q + t * ww / 2, q - t * ww / 2, yb, y, riser, toward=-o if up > 0 else o)
        if under is not None or not cheeks:
            for g in (-1, 1):
                wall(s, o * a + t * g * ww / 2, o * c + t * g * ww / 2, y - .6 if under else min(y0, y1), y, riser, toward=t * g)
    if cheeks:
        for g in (-1, 1):
            c = t * g * (w / 2 + .5); ring = [[o * a + c + t * q * .5 + [0, y + h, 0] for a, y in ((r0, y0), (r1, y1))] for q, h in ((-1, .55), (1, .55), (1, -.2), (-1, -.2))]
            s.rings([[ring[k][e] for k in range(4)] for e in (0, 1)], 'ttrim', crease=20)


def ramped(r0, y0, r1, y1, b, w):
    """What you really walk on: a smooth ramp under the steps (for the layout)."""
    a, c = pt(r0, b, y0), pt(r1, b, y1); m = (a + c) / 2; L = np.linalg.norm(c - a); return m, (-math.degrees(math.atan2(y1 - y0, r1 - r0)), b, 0), (w, .3, L)


@prop(F, 64, ground=-999)
def CommonsStair(s):
    """Down from the gardens (r 40, 4.5) to the commons (r 33, 1.5) at north: ten steps, a fox and a hare on the cheeks with lanterns in their paws."""
    mats(s, 99); flight(s, 33.0, COMMONS, 40.0, GARDEN, 0, 8.0)
    for q in (-1, 1):
        x = q * 5.1; s.box((x, 3.2, 34), (1.7, 4.6, 2.0), 'tstone', bevel=.03); s.box((x, 5.6, 34), (2.0, .3, 2.3), 'ttrim', bevel=.03)
        with s.at((x, 5.74, 34), (0, 180 + q * 12, 0)):
            s.rings([s.ring((0, y, z), a, d, 8) for y, z, a, d in ((0, 0, .46, .44), (.5, .02, .42, .40), (1.0, .06, .30, .28), (1.3, .08, .20, .20))], 'trim2', crease=50); s.blob((0, 1.56, .14), (.27, .26, .28), 'trim2', n=9, k=5); s.spike((0, 1.50, .34), (0, 1.42, .66), .13, 'trim2', n=6, steps=1); [s.blob((g * .11, 1.64, .36), .035, 'ink', n=5, k=3) for g in (-1, 1)]
            [s.spike((g * .14, 1.74, .06), (g * (.22 if q > 0 else .16), 2.16 if q > 0 else 2.52, -.04), .10, 'trim2', n=5, steps=2) for g in (-1, 1)]; [paw(s, (g * .22, 0, .42), .15, 'trim2') for g in (-1, 1)]; [s.tube([(g * .30, 1.1, .1), (g * .30, .86, .46), (g * .06, .98, .62)], [.10, .08, .08], 'trim2', n=5) for g in (-1, 1)]; s.lathe([(.16, .82), (.18, .86), (.18, 1.18), (.06, 1.32)], 'lampg', n=7) if False else None
            with s.at((0, .92, .70)):
                s.lathe([(.17, -.02), (.20, .02), (.17, .06)], 'gold', n=7); s.lathe([(.14, .06), (.17, .20), (.14, .36)], 'lampg', n=7); s.lathe([(.19, .36), (.10, .46), (.02, .54)], 'gold', n=7)


@prop(F, 64, ground=-999)
def PromStair(s):
    """Up from the gardens (r 69.6, 4.5) to the promenade (r 73.5, 6) at north, flower urns either side."""
    mats(s, 99); flight(s, 69.6, GARDEN, 73.6, HALL, 0, 7.0)
    for q in (-1, 1):
        with s.at((q * 4.1, HALL + .5, 73.2)):
            s.lathe([(.26, 0), (.22, .10), (.42, .34), (.52, .66), (.46, .78), (.36, .74)], 'trim2', n=9); [flower(s, (.24 * math.cos(a), .72, .24 * math.sin(a)), .5 + .15 * (k % 2), .16, k % 3) for k, a in enumerate(np.linspace(0, TAU, 7)[:-1])]; clump(s, (0, .74, 0), .4, n=7, b=3)


@prop(F, 128, ground=-999)
def GrandStair(s):
    """The great stair at north: from the gardens (r 60, 4.5) up over the promenade to the gallery (r 82, 13.5), eight metres wide, an arch under it to walk through; water runs down channels in its cheeks. Turned round it is the arrival stair."""
    mats(s, 6); w = 9.0; flight(s, 60, GARDEN, 82, GALLERY, 0, w, cheeks=False, n=30, under=True); slope = 9 / 22; y = lambda r: GARDEN + (r - 60) * slope
    for q in (-1, 1):           # cheek walls, a channel of water down each, urn posts
        for a, c in ((60, 72.6), (82.0, 82.0)):
            if a != c:
                P = [(q * w / 2, GARDEN - .3, a), (q * w / 2, GARDEN - .3, c), (q * w / 2, y(c) + .7, c), (q * w / 2, y(a) + .7, a)]; O = [(p[0] + q * 1.9, p[1], p[2]) for p in P]; s.rings([P, O] if q > 0 else [O, P], 'tstone', crease=20)
        A = [(z, HALL + 3.9 * math.sin(math.acos(np.clip((z - 77.8) / 4.7, -1, 1))) ** .8) for z in np.linspace(73.2, 82.4, 9)]        # the arch over the promenade
        top = [(z, y(min(z, 82)) + .7) for z in np.linspace(72.6, 82.8, 9)]; prof = [(72.6, HALL - .1)] + A + [(82.8, HALL - .1)] + top[::-1]
        for x0, x1, m in ((q * w / 2, q * (w / 2 + 1.9), 'tstone'),):
            n = len(prof); V = np.array([(x, yy, z) for x in (x0, x1) for z, yy in prof]); arch = list(range(0, 11)); topi = list(range(11, n))
            quads = [(arch[k + 1], arch[k + 2] if k + 2 <= 10 else arch[-1], n - 1 - k - 0, n - 1 - k + 0) for k in range(0)]
            for side, base in ((-q, 0), (q, n)):
                for k in range(8):
                    a0, a1 = 1 + k, 2 + k; t0, t1 = n - 1 - k, n - 2 - k; f = tuple(base + i for i in (a0, a1, t1, t0)); p = V[list(f)]; nn = np.cross(p[1] - p[0], p[2] - p[0]); s.mesh(V, [f if nn[0] * side > 0 else f[::-1]], m, orient=False)
                f = tuple(base + i for i in (0, 1, n - 1)); p = V[list(f)]; nn = np.cross(p[1] - p[0], p[2] - p[0]); s.mesh(V, [f if nn[0] * side > 0 else f[::-1]], m, orient=False)
        P = np.array([[(x, y(z) + .72, z) for z in (60, 71, 82)] for x in (q * (w / 2 + .45), q * (w / 2 + 1.45))]); [face_up(s, [P[0][k], P[0][k + 1], P[1][k + 1], P[1][k]], 'twater') for k in (0, 1)]
        for x in (q * (w / 2 + .2), q * (w / 2 + 1.7)):
            s.tube([(x, y(60) + .80, 59.8), (x, y(82) + .80, 82)], .26, 'ttrim', n=4)
        for z in (60.4, 67.2, 74, 80.8):
            with s.at((q * (w / 2 + .95), y(z) + .7, z)):
                s.box((0, .55, 0), (1.5, 1.5, 1.5), 'trim2', bevel=.03); s.lathe([(.30, 1.3), (.24, 1.42), (.46, 1.7), (.54, 1.98), (.44, 2.04)], 'gold', n=9); s.blob((0, 2.22, 0), (.40, .40, .40), 'lampg', n=8, k=5); [s.spike((.40 * math.cos(a), 2.0, .40 * math.sin(a)), (.20 * math.cos(a), 2.86, .20 * math.sin(a)), .07, 'gold', n=4, steps=2, curl=(.10 * math.cos(a), 0, .10 * math.sin(a))) for a in np.linspace(0, TAU, 7)[:-1]]
        with s.at((q * (w / 2 + .95), GARDEN, 59.0)):       # a basin at the foot for the water to fall into
            s.lathe([(1.5, 0), (1.6, .5), (1.3, .56), (1.2, .30)], 'trim2', n=10); s.lathe([(1.22, .40), (.01, .40)], 'twater', n=10, cap0=False); s.box((0, 1.3, .9), (1.0, 1.5, .08), 'twater')
    z = np.linspace(73.2, 82.4, 9); V = [(z_, HALL + 3.9 * math.sin(math.acos(np.clip((z_ - 77.8) / 4.7, -1, 1))) ** .8) for z_ in z]        # the vault's underside
    for (z0, y0), (z1, y1) in zip(V, V[1:]):
        p = np.array([(-w / 2, y0, z0), (w / 2, y0, z0), (w / 2, y1, z1), (-w / 2, y1, z1)]); nn = np.cross(p[1] - p[0], p[2] - p[0]); s.mesh(p, [(0, 1, 2, 3) if nn[1] < 0 else (3, 2, 1, 0)], 'tstone', orient=False)
    [s.slab([(.0, .9), (.22, .28), (.86, .28), (.36, -.12), (.56, -.76), (0, -.36), (-.56, -.76), (-.36, -.12), (-.86, .28), (-.22, .28)], .16, 'gold', c=(q * (w / 2 + 1.96), 11.0, 77.8), rot=(0, 90, 0)) for q in (-1, 1)]


def helix(s, r, w, b0, y0, b1, y1, tread='plank', n=None, rail=True, lamps=4, inner=False):
    """A stair winding round the middle from bearing b0 at y0 to b1 at y1: treads on a stringer, rope rail on the outside with lanterns."""
    L = abs(math.radians(b1 - b0)) * r; n = n or max(4, round(L / .82)); U = np.linspace(0, 1, n + 1)
    for k in range(n):
        a, c = lerp(b0, b1, U[k]), lerp(b0, b1, U[k + 1]); y = lerp(y0, y1, U[k + 1]); over = (c - a) * .10; v = [pt(r - w / 2, a - over, y), pt(r + w / 2, a - over, y), pt(r + w / 2, c, y), pt(r - w / 2, c, y)]; s.rings([[p - [0, .14, 0] for p in v], v], tread, crease=20)
    m = max(6, n // 3); path = lambda q, h: [pt(q, lerp(b0, b1, u), lerp(y0, y1, u) + h) for u in np.linspace(0, 1, m + 1)]
    for q in (r - w / 2 + .15, r + w / 2 - .15):
        s.tube(path(q, -.26), .15, 'darkt', n=4)
    if rail:
        for q in ((r + w / 2 - .06,) if not inner else (r + w / 2 - .06, r - w / 2 + .06)):
            for j in range(0, m + 1):
                p = pt(q, lerp(b0, b1, j / m), lerp(y0, y1, j / m)); s.tube([p - [0, .2, 0], p + [0, 1.05, 0]], [.07, .05], 'darkt', n=4)
                if j % lamps == 1:
                    s.blob(p + [0, 1.24, 0], (.14, .17, .14), 'lampg', n=6, k=4)
            for h in (.55, 1.0):
                pts = []
                for j in range(m):
                    p, z = pt(q, lerp(b0, b1, j / m), lerp(y0, y1, j / m) + h), pt(q, lerp(b0, b1, (j + 1) / m), lerp(y0, y1, (j + 1) / m) + h); pts += [p, (p + z) / 2 - [0, .10, 0]]
                s.tube(pts + [z], .035, 'rope', n=3)


STAIR_LOW = dict(r=13.6, w=2.6, b0=200, y0=COMMONS, b1=200 + 430, y1=CANOPY)         # commons to canopy deck, once and a bit round
STAIR_HIGH = dict(r=9.4, w=2.2, b0=100, y0=CANOPY, b1=100 + 700, y1=NEST)            # deck to crow's nest
GROTTO_LID = .62                                 # how high the rock round the stair's slot goes
STAIR_GROTTO = [dict(r=28, w=4.6, b0=c - 17, y0=COMMONS, b1=c + 17, y1=GROTTO) for c in (45, 225)]


@prop(F, 128, n=2, ground=-999)
def TreeStair(s, i):
    """The stairs that wind round the tree: 0 from the commons to the canopy deck, 1 from the deck to the crow's nest."""
    mats(s, 99); q = (STAIR_LOW, STAIR_HIGH)[i]; helix(s, q['r'], q['w'], q['b0'], q['y0'], q['b1'], q['y1'], inner=False)
    for k in range(1, 9 if i == 0 else 14):         # branches holding it up
        u = k / (9 if i == 0 else 14); b, y = lerp(q['b0'], q['b1'], u), lerp(q['y0'], q['y1'], u); s.tube(bend([pt(q['r'] - q['w'] / 2 - 2.6, b - 4, y - 2.2), pt(q['r'] - q['w'] / 2 + .3, b, y - .9), pt(q['r'] + q['w'] / 2 - .2, b + 2, y - .34)], 4), [.42, .34, .26, .20, .14], 'tbark', n=5)


@prop(F, 64, n=2, ground=-999)
def GrottoStair(s, i):
    """Curving steps from the commons down into the grotto, a root for a rail."""
    mats(s, 99); q = STAIR_GROTTO[i]; n = 20; r, w = q['r'], q['w']
    for k in range(n):
        a, c = lerp(q['b0'], q['b1'], k / n), lerp(q['b0'], q['b1'], (k + 1) / n); y = lerp(q['y0'], q['y1'], (k + 1) / n) if k < n else 0; y = q['y0'] - (k + 1) * 6 / n + .0; v = [pt(r - w / 2, a, y), pt(r + w / 2, a, y), pt(r + w / 2, c, y), pt(r - w / 2, c, y)]; face_up(s, v, 'tpave', None); wall(s, pt(r - w / 2, a), pt(r + w / 2, a), y, y + 6 / n, 'ttrim', toward=pt(1, a + 90))
    e0, e1, rail = q['b0'] - .3, q['b1'], q['b0'] + 24.5; A = np.linspace(q['b0'], e1, 9); G = [np.linspace(e0, e1, 9), np.linspace(q['b0'], rail, 7)]; top = GROTTO_LID
    for g in (-1, 1):           # the slot's sides: walls with two faces, from the grotto's floor to the commons
        for a, c in zip(A, A[1:]):
            wall(s, pt(r + g * w / 2, a), pt(r + g * w / 2, c), GROTTO - .1, COMMONS, 'tstone', out_=g < 0)
        for a, c in zip(G[0], G[0][1:]):
            wall(s, pt(r + g * (w / 2 + .4), a), pt(r + g * (w / 2 + .4), c), GROTTO - .1, top, 'tstone', out_=g > 0)
        wall(s, pt(r + g * w / 2, e1), pt(r + g * (w / 2 + .4), e1), GROTTO - .1, top, 'tstone', toward=pt(1, e1 + 90))
        for a, c in zip(G[1], G[1][1:]):
            s.rings([[pt(r + g * (w / 2 + o), x, COMMONS + h) for o, h in ((.02, -.1), (.55, -.1), (.55, .85), (.02, .85))] for x in (a, c)], 'ttrim', crease=20)
    wall(s, pt(r - w / 2 - .4, e0), pt(r + w / 2 + .4, e0), GROTTO - .1, top, 'tstone', toward=-pt(1, e0 + 90)); wall(s, pt(r - 2.7, rail), pt(r + 2.7, rail), top - .5, COMMONS + .01, 'tstone', toward=-pt(1, rail + 90))          # behind the top step, and over the way out below
    s.rings([[pt(x, rail + o, COMMONS + h) for o, h in ((-.05, -.1), (1.1, -.1), (1.1, .85), (-.05, .85))] for x in (r - w / 2 - .55, r + w / 2 + .55)], 'ttrim', crease=20)
    e = q['b0']; s.rings([[pt(r + x, e - o, COMMONS + h) for x, h in ((-w / 2 - .5, -.1), (w / 2 + .5, -.1), (w / 2 + .5, .85), (-w / 2 - .5, .85))] for o in (0, -.01)], 'ttrim') if False else None
    b = q['b0'] + 1.2; P = bend([pt(r - w / 2 - .4, b, COMMONS - .3), pt(r - w / 2 - .1, b, COMMONS + 2.6), pt(r, b, COMMONS + 3.6), pt(r + w / 2 + .1, b, COMMONS + 2.6), pt(r + w / 2 + .4, b, COMMONS - .3)], 8); s.tube(P, [.62, .5, .44, .40, .40, .42, .46, .52, .62], 'tbark', n=6)     # a root arching over the way in, a lantern on it
    p = pt(r, b, COMMONS + 3.1); s.tube([p, p - [0, .5, 0]], .03, 'iron', n=4); s.lathe([(.05, 0), (.22, -.08), (.20, -.14)], 'gold', n=7) if False else None; s.blob(p - [0, .78, 0], (.22, .28, .22), 'lampg', n=7, k=4); s.spike(p - [0, .56, 0], p - [0, .34, 0], .24, 'gold', n=7, steps=1)


# ------------------------------------------------------------------ the great tree
def stem(k, u):
    """Where the k-th of its nine stems runs: from a root at r 12, in to a waist at y 15, twisting a third of the way round, and up to the crown at 40."""
    y = [(0, COMMONS - 1.0), (.10, COMMONS + 1.2), (.30, 8.5), (.52, 16.0), (.76, 28.0), (1.0, 42.0)]; r = [(0, 13.4), (.10, 10.2), (.30, 7.4), (.52, 5.0), (.76, 3.6), (1.0, 3.0)]; return pt(curve(r, u), k * 40 + 8 + 150 * u ** 1.15, curve(y, u))


@prop(F, 16, ground=-999)
def Tree(s):
    """The Starfall Tree: nine stems plaited into one, a cage of them round the crystal's chamber (you walk in between), a column above it."""
    mats(s, 5); r = np.random.default_rng(6)
    for k in range(9):
        fat = (1.0, .86, 1.12)[k % 3]; U = np.linspace(0, 1, 15); s.tube([stem(k, u) for u in U], [fat * curve([(0, 1.9), (.08, 1.55), (.3, 1.25), (.55, 1.55), (.8, 1.35), (1, 1.0)], u) for u in U], 'tbark', n=7)
        for j, (da, L) in enumerate(((-13, 7.5), (9, 6.5))):        # roots, running out over the commons and down
            b = k * 40 + 8 + da; a = stem(k, .05); s.tube(bend([a, pt(14.6, b, COMMONS + .9), pt(14 + L * .6, b + da * .4, COMMONS + .25), pt(14 + L, b + da * .7, COMMONS - .5)], 6), [1.25, 1.0, .78, .60, .46, .32, .14], 'tbark', n=6)
    for k in range(18):         # the joins: knots and burrs where stem meets stem
        b, y = r.uniform(0, 360), r.uniform(15, 36); q = curve([(13, 6.0), (20, 4.6), (28, 3.7), (42, 3.0)], y); s.blob(pt(q, b, y), (r.uniform(.9, 1.7), r.uniform(1.2, 2.2), r.uniform(.9, 1.7)), 'tbark', n=6, k=4)
    s.rings([s.ring((0, y, 0), q, q, 12) for y, q in ((14.6, 3.6), (17, 4.2), (24, 3.6), (32, 3.0), (42, 2.6))], 'tbark', cap0='night', cap1=False)


LIMBS = [(k * 40 + 20 + 9 * ((k * 5) % 3 - 1), 27 + (k * 7) % 5 * 1.8, 25 + (k * 4) % 7 * 1.6) for k in range(9)]     # bearing, where it leaves the trunk, how far it reaches


def limb(k, u):
    b, y, L = LIMBS[k]; return pt(2.6 + L * u, b + 16 * math.sin(u * 2.4 + k), y + 10.5 * math.sin(u * 1.75) + 3.0 * u)


@prop(F, 16, ground=-999)
def Limbs(s):
    """Its nine great limbs, each forking twice, with the crown's leader curling up over them."""
    mats(s, 6)
    for k in range(9):
        U = np.linspace(0, 1, 8); s.tube([limb(k, u) for u in U], [1.75 * (1 - .82 * u) for u in U], 'tbark', n=6)
        for u0, da, L in ((.34, 34, 13), (.55, -38, 11), (.76, 30, 7)):
            p = limb(k, u0); b = LIMBS[k][0] + da; s.tube(bend([p, p + pt(L * .5, b, 2.2), p + pt(L, b + da * .3, 5.6)], 4), [1.0 * (1 - .6 * u0), .75 * (1 - .5 * u0), .5, .34, .12], 'tbark', n=5)
    s.tube(bend([(0, 40, 0), (1.2, 47, .8), (-.6, 53, -.4), (1.8, 58, 1.2)], 6), [2.8, 2.2, 1.7, 1.2, .8, .5, .15], 'tbark', n=6)


@prop(F, 64, n=4, ground=None, reach=.8)
def Bough(s, i):
    """A cloud of leaf and blossom, 10 m across: lumps of leaf in pads, the light on their tops, sprays of blossom at the edge, a ragged underside."""
    mats(s, 99); r = np.random.default_rng(60 + i); n = (7, 6, 8, 5)[i]
    for k in range(n):
        a = k * 2.4 + i; d = (0 if k == 0 else 2.9 + .5 * (k % 3)); w = 3.3 - .16 * k; c = np.array([d * math.cos(a), .5 * (k % 3) - .3 * d * .3, d * math.sin(a)]); s.blob(c, (w * r.uniform(.95, 1.15), w * r.uniform(.44, .56), w * r.uniform(.95, 1.15)), 'tleaf', n=8, k=5, shape=None, crease=65)
    for k in range(26):
        a = r.uniform(0, TAU); q = r.uniform(3.2, 5.6); p = np.array([q * math.cos(a), r.uniform(-.9, 1.5) - (q - 4) * .3, q * math.sin(a)]); card(s, p, r.uniform(1.1, 1.7), a, 'leaves') if False else None
        w = r.uniform(.30, .62); s.slab([(w * (1 if j % 2 == 0 else .45) * math.cos(j * TAU / 10), w * (1 if j % 2 == 0 else .45) * math.sin(j * TAU / 10)) for j in range(10)], .10, 'blossom', c=p, rot=(r.uniform(-60, 60), r.uniform(0, 360), 0))


@prop(F, 64, ground=None)
def LanternString(s):
    """A lantern on a long cord under the boughs: paper, starred, tasselled; 4 m from its hook at y 0, the slot's colour."""
    mats(s, 99); s.tube([(0, 0, 0), (.03, -1.6, 0), (0, -2.9, 0)], .022, 'rope', n=3); s.lathe([(.05, -2.86), (.22, -2.94), (.20, -3.0)], 'gold', n=8); s.lathe([(.18, -3.0), (.40, -3.18), (.46, -3.42), (.40, -3.66), (.18, -3.84)], 'glow', n=10, cap0=False, cap1=False); [s.belt((0, y, 0), q, q, .03, .012, 'gold', n=10) for y, q in ((-3.18, .405), (-3.42, .465), (-3.66, .405))]; s.lathe([(.20, -3.84), (.14, -3.90)], 'gold', n=8); s.spike((0, -3.88, 0), (0, -4.26, 0), .06, 'red', n=5, steps=1)


# ------------------------------------------------------------------ decks up in it
BRIDGES = [(45, UPPER), (90, GALLERY), (270, GALLERY), (315, UPPER)]         # the sky bridges' bearings, and which gallery each lands on


def deck(s, r0, r1, y, b0=0, b1=360, gaps=(), mat='twood', rail=True, edge='tbark', step=11.25, hole=()):
    """A ring of planking from r0 to r1 at y, rope railed on the outside, gaps (bearing, half width in metres) where bridges and stairs meet it."""
    n = max(3, round((b1 - b0) / step)); B = np.linspace(b0, b1, n + 1)
    for a, c in zip(B, B[1:]):
        m = (a + c) / 2
        if any(off(m, h) < w for h, w in hole):
            continue
        q = (r0 + r1) / 2
        for u, v in ((r0, q), (q, r1)):
            P = [pt(u, a, y), pt(v, a, y), pt(v, c, y), pt(u, c, y)]; face_up(s, P, mat, [(math.radians(a) * q / 3, u / 3), (math.radians(a) * q / 3, v / 3), (math.radians(c) * q / 3, v / 3), (math.radians(c) * q / 3, u / 3)]); D = np.array(P) - [0, .5, 0]; nn = np.cross(D[1] - D[0], D[2] - D[0]); s.mesh(D, [(0, 1, 2, 3) if nn[1] < 0 else (3, 2, 1, 0)], 'tceil', orient=False)
        s.rings([[pt(r1 + o, x, y + h) for o, h in ((-.1, -.62), (.32, -.62), (.32, .06), (-.1, .06))] for x in (a, c)], edge, crease=20)
        if r0 > 1:
            s.rings([[pt(r0 - o, x, y + h) for o, h in ((-.1, -.62), (.25, -.62), (.25, .04), (-.1, .04))][::-1] for x in (a, c)], edge, crease=20)
    if rail:
        m = max(4, round(math.radians(b1 - b0) * r1 / 2.4)); posts = [lerp(b0, b1, j / m) for j in range(m + 1)]; free = lambda b: not any(math.radians(off(b, g)) * r1 < w for g, w in gaps)
        for j, b in enumerate(posts):
            if free(b) and not (j == m and b1 - b0 >= 359):
                p = pt(r1, b, y); s.tube([p, p + [0, .6, 0], p + [0, 1.18, 0]], [.11, .08, .09], 'darkt', n=5); s.blob(p + [0, 1.24, 0], (.13, .11, .13), 'gold', n=6, k=3) if j % 3 else s.blob(p + [0, 1.40, 0], (.17, .21, .17), 'lampg', n=6, k=4)
        for b, c in zip(posts, posts[1:]):
            if free(b) and free(c):
                for h in (.62, 1.06):
                    p, z = pt(r1, b, y + h), pt(r1, c, y + h); s.tube([p, (p + z) / 2 - [0, .14, 0], z], .045, 'rope', n=4)


@prop(F, 64, n=4, ground=-999)
def CanopyDeck(s, i):
    """A quarter of the canopy deck: r 11 to 24 at 17 m, all planks, railed, with gaps where the bridges land. Quarter 0 is round north."""
    mats(s, 5); b0 = i * 90 - 45; deck(s, 11.0 if i != 2 else 15.3, 24, CANOPY, b0, b0 + 90, gaps=[(b, 2.2) for b, _ in BRIDGES])
    if i == 2:                 # (the stair comes up through this one's inside edge)
        pass
    for b in (b0 + 14, b0 + 45, b0 + 76):          # braces down to the trunk like a mushroom's gills
        s.tube(bend([pt(5.2, b, CANOPY - 6.5), pt(10, b + 3, CANOPY - 3.4), pt(21.5, b, CANOPY - .55)], 5), [.7, .6, .5, .42, .36, .30], 'tbark', n=5)


@prop(F, 64, ground=-999)
def CrowNest(s):
    """The crow's nest at 38 m: a round deck 8 across from the trunk, a little shingled roof half over it, a star vane."""
    mats(s, 5); deck(s, 3.4, 8.2, NEST, 0, 360, gaps=((800 % 360, 1.7),), step=20, hole=((800 % 360 - 14, 22),)); [s.tube(bend([pt(2.4, b, NEST - 5), pt(5, b, NEST - 2.6), pt(7.6, b, NEST - .5)], 4), [.5, .42, .34, .28, .2], 'tbark', n=5) for b in range(0, 360, 60)]
    A = [k * 30 for k in range(7)]; s.rings([[pt(q, 200 + a, NEST + h) for a in A] for q, h in ((8.9, 3.4), (6.0, 4.6), (3.0, 6.6))], 'troof', closed=False, cap0=False, cap1=False, crease=40); s.rings([[pt(q, 200 + a, NEST + h - .16) for a in A[::-1]] for q, h in ((8.9, 3.4), (6.0, 4.6), (3.0, 6.6))], 'dark', closed=False, cap0=False, cap1=False, crease=40); [s.tube([pt(8.0, 200 + a, NEST), pt(8.0, 200 + a, NEST + 3.7)], .12, 'darkt', n=5) for a in A[::2]]




def bridge_y(top, r):
    """A sky bridge's height at r: the deck's end at 24, the castle's at 82, sagging between."""
    u = (r - 24) / 58; return lerp(CANOPY, top, u) - 3.2 * math.sin(u * math.pi)


@prop(F, 64, n=2, ground=-999)
def SkyBridge(s, i):
    """A plank bridge on ropes from the canopy deck (r 24, y 17) to the castle at north: 0 to the gallery (13.5), 1 to the upper gallery (21). Lanterns and pennants all along."""
    mats(s, 99); top = (GALLERY, UPPER)[i]; n = 64; Z = np.linspace(24, 82, n + 1); y = lambda z: bridge_y(top, z); cols = ('red', 'b1', 'gold', 'b2')
    for k in range(n):
        z0, z1 = Z[k] + .03, Z[k + 1] - .05; a, b = y(z0), y(z1); j = .03 * math.sin(k * 5.1); s.rings([[(q, h + d + j * q, z) for q, z, h in ((-1.6, z0, a), (1.6, z0, a), (1.6, z1, b), (-1.6, z1, b))] for d in (-.12, 0)], 'plank' if k % 7 else 'wood', crease=20)
    for q in (-1, 1):
        W = np.linspace(24, 82, 20); s.tube([(q * 1.5, y(z) - .2, z) for z in W], .10, 'rope', n=4); s.tube([(q * 1.72, y(z) + 1.15 + .9 * abs((z - 53) / 29) ** 2, z) for z in W], .075, 'rope', n=4); s.tube([(q * 1.68, y(z) + .6, z) for z in W], .04, 'rope', n=3)
        for k, z in enumerate(np.linspace(25, 81, 29)):
            h = y(z) + 1.15 + .9 * abs((z - 53) / 29) ** 2; s.tube([(q * 1.5, y(z) - .2, z), (q * 1.72, h, z)], .03, 'rope', n=3)
            if k % 4 == 2:
                s.blob((q * 1.78, h + .22, z), (.17, .21, .17), 'lampg', n=6, k=4); s.spike((q * 1.78, h + .36, z), (q * 1.78, h + .56, z), .19, 'gold', n=6, steps=1)
            elif k % 2 == 1:
                s.slab([(-.20, 0), (.20, 0), (0, -.52)], .03, cols[k // 2 % 4], c=(q * 1.74, h - .02, z), rot=(0, 90, 0))
        for z, r_ in ((24.1, 0), (81.9, 0)):
            s.tube([(q * 1.75, y(z) - .9, z), (q * 1.75, y(z) + 2.3, z)], [.22, .16], 'darkt', n=6); s.blob((q * 1.75, y(z) + 2.4, z), .2, 'gold', n=7, k=4)


# ------------------------------------------------------------------ the grotto under the commons
@prop(F, 64, n=4, ground=-999)
def Grotto(s, i):
    """A quarter of the grotto: its floor in shelves round a warm pool, its walls and roof of rock, hanging with roots, crystals in every crack."""
    mats(s, 4.5); r = np.random.default_rng(80 + i); b0, n = i * 90, 12; B = np.linspace(b0, b0 + 90, n + 1); w = lambda b, k: .7 * math.sin(math.radians(b * 8 + k * 50)) + .5 * math.sin(math.radians(b * 20 + k * 80))
    prof = [(0.2, -6.2, 'bed'), (7.6, -6.2, 'bed'), (9.0, -5.5, 'bed'), (12.6, -5.3, 'bed'), (14.0, GROTTO, 'pave'), (19, GROTTO, 'pave'), (25, GROTTO, 'pave'), (30.4, GROTTO, 'pave'), (31.8, -2.6, 'rock'), (31.2, -.6, 'rock'), (28.0, .35, 'rock'), (21, .55, 'rock'), (13, .30, 'rock'), (6, .55, 'rock'), (.2, .4, 'rock')]
    c, wd = (45, 225)[i // 2] if i in (0, 2) else (None), 0
    for k in range(len(prof) - 1):
        (ra, ya, _), (rb, yb, m) = prof[k], prof[k + 1]
        for j in range(n):
            mid = (B[j] + B[j + 1]) / 2
            if k >= 9 and k <= 11 and c is not None and 24 < (ra + rb) / 2 < 31 and -17 < mid - c < 8:
                if k in (9, 10):                # (the stair comes down through the roof here: rock up to its walls)
                    cut = 30.65 if k == 9 else 25.35; F = lambda b: [pt(q, b, y) for q, y in (((31.2 + w(b, 9), -.6 + .3 * w(b * 1.7, 9)), (cut, GROTTO_LID - .02)) if k == 9 else ((cut, GROTTO_LID - .02), (21, .55 + .3 * w(b * 1.7, 11))))]; (p0, p1), (q0, q1) = F(B[j]), F(B[j + 1]); quadz(s, [p0, q0, q1, p1], 'trock', (0, -1, 0))
                continue
            f = lambda b, q, y, kk: pt(q + (w(b, kk) if kk in (2, 3, 4, 8, 9, 10) else 0), b, y + (.3 * w(b * 1.7, kk) if kk >= 9 else 0)); P = np.array([f(B[j], ra, ya, k), f(B[j + 1], ra, ya, k), f(B[j + 1], rb, yb, k + 1), f(B[j], rb, yb, k + 1)]); nn = np.cross(P[1] - P[0], P[2] - P[0]); cen = P.mean(0); want = np.array([0, 1.0, 0]) if k < 7 else np.array([-cen[0] * .06, -1.0 if k > 9 else 0, -cen[2] * .06]); s.mesh(P, [(0, 1, 2, 3) if nn @ want > 0 else (3, 2, 1, 0)], {'bed': 'tbed', 'pave': 'tpave', 'rock': 'trock'}[m], orient=False)
    for k in range(9):          # teeth of rock, roots coming through, crystals
        b, q = r.uniform(b0 + 2, b0 + 88), r.uniform(10, 24); L = r.uniform(.8, 2.0); s.spike(pt(q, b, .6), pt(q + .2, b, .5 - L), L * .28, 'trock', n=6, steps=2)
    for k in range(4):
        b, q = r.uniform(b0 + 5, b0 + 85), r.uniform(7, 22); s.tube(bend([pt(q - .4, b - 2, 1.6), pt(q + .3, b, .2), pt(q + 1, b + 5, -1.5), pt(q - .5, b + 2, -3.2), pt(q + .6, b + 7, -4.9)], 7), [.75, .62, .46, .36, .30, .28, .32, .42], 'tbark', n=6)
    for k in range(5):
        b = r.uniform(b0 + 4, b0 + 86); q = r.uniform(27.5, 30.6)
        if c is not None and off(b, c) < 20:
            continue
        p = pt(q, b, GROTTO); [s.gem(p + pt(.5 * j, b + 90, .45 + .3 * (j % 2)), .22 + .06 * j, 1.3 + .5 * (j % 2), 'crystal', n=6, rot=(r.uniform(-25, 25), 0, r.uniform(-25, 25))) for j in range(3)]


@prop(F, 16, ground=-999)
def GrottoWater(s):
    """The grotto's warm pool, radius 14, at y 0."""
    mats(s, 3); [face_up(s, [pt(r0, a, 0), pt(r1, a, 0), pt(r1, a + 15, 0), pt(r0, a + 15, 0)] if r0 else [pt(r1, a, 0), pt(r1, a + 15, 0), (0, 0, 0)], 'twater') for r0, r1 in ((0, 4), (4, 9), (9, 14.2)) for a in range(0, 360, 15)]


@prop(F, 48, n=2)
def GlowCaps(s, i):
    """Mushrooms that light their own corner: .9 across, the slot's colour."""
    mats(s, 99); s.paint('stalk', 'plain', C(.92, .90, .86), brush=.3); r = np.random.default_rng(3 + i)
    for k in range(5 + i):
        a = k * 2.4; d = .13 * math.sqrt(k) * 1.6; h = r.uniform(.16, .60); p = np.array([d * math.cos(a), 0, d * math.sin(a)]); w = h * .42 + .05; s.tube([p, p + [.02, h * .6, 0], p + [.03, h, .01]], [w * .34, w * .24, w * .28], 'stalk', n=6)
        with s.at(p + [.03, h, .01], (r.uniform(-12, 12), 0, r.uniform(-12, 12))):
            s.lathe([(w * .2, -.01), (w, -.02), (w * 1.02, .04), (w * .7, w * .6), (0, w * .86)], 'glow', n=9)


# ================================================================== the ring castle, a bay (15 degrees) at a time
H = 7.5                                         # a storey


def half(z):
    """Half a bay's width, z out from its front wall."""
    return (R_ROOM + z) * math.tan(math.radians(BAY / 2))


def quadz(s, pts, mat, want, st=None):
    """A face, whichever way round, looking the way 'want' points."""
    p = np.array(pts, float); n = np.cross(p[1] - p[0], p[2] - p[0]); i = tuple(range(len(p))); i = i if n @ np.array(want, float) >= 0 else i[::-1]; s.mesh(p, [i], mat, st=None if st is None else [[st[k] for k in i]], orient=False)


def arch_pts(xc, w, y0, h, kind='round', n=7):
    """A doorway's or window's outline from its left foot over the top to its right: spring at 62% unless square."""
    if kind == 'square':
        return [(xc - w / 2, y0), (xc - w / 2, y0 + h), (xc + w / 2, y0 + h), (xc + w / 2, y0)]
    sp = y0 + h - w / 2 * (1.25 if kind == 'point' else 1.0); out = [(xc - w / 2, y0)]
    for k in range(n + 1):
        t = k / n
        if kind == 'point':
            u = abs(2 * t - 1); x = (1 - u) ** .85; out.append((xc + (-1 if t < .5 else 1) * w / 2 * (1 - x) if t != .5 else xc, sp + (y0 + h - sp) * math.sin((1 - u) * math.pi / 2) ** .8))
        else:
            a = math.pi * (1 - t); out.append((xc + w / 2 * math.cos(a), sp + (y0 + h - sp) * math.sin(a)))
    return out + [(xc + w / 2, y0)]


def pierced(s, h0, h1, y0, y1, z0, z1, holes, front='twall', back='tpaper', reveal='ttrim'):
    """A wall across the bay (half widths h0 at z0, h1 at z1), y0 to y1, with arched holes [(x, w, foot, height, kind)] right through it."""
    holes = sorted(holes)
    for z, hw, mat, want in ((z0, h0, front, (0, 0, -1)), (z1, h1, back, (0, 0, 1))):
        if mat is None:
            continue
        x = -hw
        for xc, w, f, h, kind in holes + [(hw, 0, 0, 0, None)]:
            a = xc - w / 2 if kind else hw
            if a - x > .02:
                quadz(s, [(x, y0, z), (a, y0, z), (a, y1, z), (x, y1, z)], mat, want)
            if kind is None:
                break
            P = arch_pts(xc, w, f, h, kind)
            if f - y0 > .02:
                quadz(s, [(a, y0, z), (a + w, y0, z), (a + w, f, z), (a, f, z)], mat, want)
            top = P[1:-1]           # over the arch: strips up to the wall's top
            quadz(s, [(P[0][0], f, z), (P[1][0], P[1][1], z), (P[1][0], y1, z), (P[0][0], y1, z)], mat, want) if abs(P[0][0] - P[1][0]) > .01 else None
            for p, q in zip(top, top[1:]):
                if q[0] - p[0] > .01 and y1 - max(p[1], q[1]) > .01:
                    quadz(s, [(p[0], p[1], z), (q[0], q[1], z), (q[0], y1, z), (p[0], y1, z)], mat, want)
            x = a + w
    for xc, w, f, h, kind in holes:
        P = arch_pts(xc, w, f, h, kind); c = np.array([xc, f + h * .5, 0])
        for p, q in zip(P, P[1:]):
            m = np.array([(p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0]); quadz(s, [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], reveal, c - m)
        if f - y0 > .02:
            quadz(s, [(xc - w / 2, f, z0), (xc + w / 2, f, z0), (xc + w / 2, f, z1), (xc - w / 2, f, z1)], reveal, (0, 1, 0))


def surround(s, xc, w, f, h, z, d=.18, b=.26, kind='round', mat='ttrim', sill=True, side=-1):
    """A moulding round an opening, standing 'd' off the wall at z (side -1: the hub's side)."""
    P = arch_pts(xc, w + b, f, h + b / 2, kind); s.tube([(x, y, z + side * d * .4) for x, y in P], b * .62, mat, n=4, flat=(1.0, .8))
    if sill and kind:
        s.box((xc, f - .10, z + side * d * .6), (w + b * 3, .22, d * 2.2), mat, bevel=.03)


def leaded(s, xc, w, f, h, z, kind='round', mat='glass', side=-1, nx=2, ny=3):
    """A glowing window in an opening, leaded, seen from both sides."""
    P = arch_pts(xc, w, f, h, kind); [quadz(s, [(x, y, z + e * .03) for x, y in P], mat, (0, 0, e)) for e in (-1, 1)]
    for k in range(1, nx):
        x = xc - w / 2 + w * k / nx; s.tube([(x, f, z), (x, f + h * (.97 if nx % 2 == 0 and k == nx // 2 else .84), z)], .05, 'darkt', n=4)
    for k in range(1, ny):
        y = f + h * k / ny * .9; s.tube([(xc - w / 2, y, z), (xc + w / 2, y, z)], .045, 'darkt', n=4)


def column(s, x, z, h, r=.42, beast=0, base='tstone', y=0.0):
    """A pillar of the arcade: a clawed foot, a waisted shaft, a capital with a beast looking out of the leaves: owl, fox, hare, bear."""
    with s.at((x, y, z)):
        s.rings([s.ring((0, yy, 0), q, q, 8, phase=.5) for yy, q in ((0, r * 1.7), (.30, r * 1.7), (.42, r * 1.25), (.60, r * 1.3), (.70, r))], 'ttrim', crease=25, cap0=False); s.rings([s.ring((0, yy, 0), q, q, 8, phase=.5) for yy, q in ((.68, r), (h * .5, r * .86), (h - .9, r * .92))], base, crease=40, cap0=False, cap1=False)
        s.rings([s.ring((0, yy, 0), q, q, 8, phase=.5) for yy, q in ((h - .95, r * 1.2), (h - .85, r * 1.0), (h - .45, r * 1.35), (h - .22, r * 1.75), (h, r * 1.8))], 'ttrim', crease=25)
        with s.at((0, h - .62, -r * 1.25), (0, 180, 0), r * 1.9):
            s.blob((0, .10, .05), (.30, .27, .24), 'trim2', n=8, k=5)
            if beast == 0:
                [s.blob((q * .13, .15, .25), (.10, .10, .05), 'gold', n=7, k=3) for q in (-1, 1)]; [s.blob((q * .13, .15, .30), (.045, .05, .02), 'ink', n=5, k=3) for q in (-1, 1)]; s.spike((0, .10, .26), (0, -.04, .34), .05, 'gold', n=4, steps=1); [s.spike((q * .20, .30, .04), (q * .34, .50, .0), .08, 'trim2', n=4, steps=1) for q in (-1, 1)]
            else:
                s.spike((0, .02, .20), (0, -.04, .50 - .08 * (beast == 3)), .14 + .05 * (beast == 3), 'trim2', n=6, steps=1); [s.blob((q * .12, .16, .24), .035, 'ink', n=5, k=3) for q in (-1, 1)]; [s.spike((q * .17, .30, .02), (q * (.24 + .10 * (beast == 3)), (.62, .92, .46)[beast - 1], -.04), (.11, .09, .12)[beast - 1], 'trim2', n=5, steps=1) for q in (-1, 1)]


@prop(F, 128, n=2, ground=None)
def Arcade(s, i):
    """A bay of the cloister round the ring: three arches on beast-headed pillars at z -7.7, a beamed ceiling, the gallery's paving on top at 7.5. 0 the ground's (stone), 1 the upper one's (timber, lighter)."""
    mats(s, 5.0); z = -7.7; hw = half(z); X = [-hw, -hw / 3, hw / 3, hw]; w = 2 * hw / 3
    if i == 0:
        [column(s, x * (1 if abs(x) < hw - .1 else .999), z, 4.5, .44, (k + 1) % 4) for k, x in enumerate(X[:-1])]
        pierced(s, half(z - .35), half(z + .35), 4.4, 7.05, z - .35, z + .35, [((X[k] + X[k + 1]) / 2, w - .9, 4.4, 2.1, 'round') for k in range(3)], 'twall', 'twall', 'ttrim')
        for k in range(3):
            c = (X[k] + X[k + 1]) / 2; surround(s, c, w - .9, 4.4, 2.1, z - .35, .12, .24, 'round', 'ttrim', False); s.slab([(.0, .42), (.10, .13), (.40, .13), (.17, -.06), (.26, -.36), (0, -.17), (-.26, -.36), (-.17, -.06), (-.40, .13), (-.10, .13)], .12, 'gold', c=(X[k] * .995, 6.35, z - .42), rot=(0, 180, 0))
    else:
        for k, x in enumerate(X[:-1]):
            s.box((x, .22, z), (.8, .44, .8), 'ttrim', bevel=.03); s.tube([(x, .4, z), (x, 2.8, z), (x, 5.4, z)], [.26, .20, .24], 'twood', n=8); [s.belt((x, y, z), .25, .25, .14, .04, 'gold', n=8) for y in (.8, 4.9)]; [s.tube(bend([(x, 4.5, z), (x + q * .9, 5.4, z), (x + q * 1.9, 6.2, z)], 3), [.18, .16, .15, .15], 'darkt', n=5) for q in (-1, 1)]
        s.box((0, 6.55, z), (2 * hw, .55, .5), 'twood', bevel=.02); [s.tube(bend([(X[k] + .6, 6.4, z), ((X[k] + X[k + 1]) / 2, 5.5, z), (X[k + 1] - .6, 6.4, z)], 6), .05, 'rope', n=3) for k in range(3)]; [s.blob(((X[k] + X[k + 1]) / 2 + q * w * .22, 5.62 - .0, z), (.15, .18, .15), 'lampg', n=6, k=4) for k in range(3) for q in (-1, 0, 1)]
    a, b = -8.25, .05; quadz(s, [(-half(a), H, a), (half(a), H, a), (half(b), H, b), (-half(b), H, b)], 'tpave' if i == 0 else 'tdeck', (0, 1, 0)); quadz(s, [(-half(a), 7.0, a), (half(a), 7.0, a), (half(b), 7.0, b), (-half(b), 7.0, b)], 'tceil', (0, -1, 0))
    s.rings([[(q * half(a - o), y, a - o) for o, y in ((-.2, 6.9), (.14, 7.02), (.14, H + .0), (-.2, H + .02))] for q in (-1, 1)], 'ttrim', crease=20, cap0=False, cap1=False)
    for x in np.linspace(-.86, .86, 7):
        s.box((x * half(-4), 6.86, -4), (.30, .34, 7.4), 'dark' if i else 'twood', bevel=.02)
    for k in range(3):          # a lantern hung in each arch
        c = (X[k] + X[k + 1]) / 2 * .98; s.tube([(c, 6.9, -4.2), (c, 6.0, -4.2)], .03, 'iron', n=4); s.lathe([(.05, 0), (.30, -.16), (.26, -.24)], 'gold', n=6) if False else None
        with s.at((c, 5.95, -4.2)):
            s.lathe([(.24, -.70), (.26, -.62), (.20, -.58)], 'gold', n=6); s.lathe([(.18, -.60), (.25, -.36), (.18, -.10)], 'lampg', n=6); s.lathe([(.32, -.12), (.16, .06), (.03, .14)], 'gold', n=6)


@prop(F, 64, ground=None)
def Rail(s):
    """A third of a bay's balustrade (7.2 wide, 1.1 high): turned balusters, a flower box on its hub side."""
    mats(s, 99); W = 7.2; s.box((0, 1.04, 0), (W, .16, .30), 'ttrim'); s.box((0, .08, 0), (W, .16, .26), 'ttrim')
    for k in range(9):
        with s.at((-W / 2 + W * (k + .5) / 9, .16, 0)):
            s.lathe([(.07, 0), (.14, .24), (.06, .55), (.08, .82)], 'trim2', n=4, cap0=False, cap1=False)
    [s.box((q * W / 2, .62, 0), (.42, 1.25, .42), 'tstone') for q in (-1, 1)]; [s.gem((q * W / 2, 1.36, 0), .19, .42, 'gold', n=5) for q in (-1, 1)]
    s.box((0, .74, -.32), (3.8, .34, .36), 'darky')
    for k in range(6):
        x = -1.6 + 3.2 * k / 5; flower(s, (x, .86, -.32), .26 + .10 * (k % 3), .15, k % 3); clump(s, (x + .22, .84, -.38), .28, n=4, b=2) if k % 2 == 0 else None
    for k in range(4):
        x = -1.5 + k; s.tube([(x, .82, -.46), (x + .06, .5, -.56), (x - .04, .04 - .2 * (k % 2), -.52)], [.03, .025, .006], 'moss', n=3); [s.gem((x + .05 * (-1) ** j, .58 - .26 * j, -.56), .085, .14, 'leaf', n=4) for j in range(2)]


def doorway_school(s, z, w=4.4, h=5.5):
    surround(s, 0, w, 0, h, z, .34, .5, 'round', 'ttrim', False)


@prop(F, 128, ground=None)
def FrontSchool(s):
    """A school's front: a deep arched doorway between leaning buttresses, its crest over it, tall windows glowing the school's colour, cressets. Slots Glass, Glow, Paint (the school's), Cloth."""
    mats(s, 5.0); D = [(0, 4.4, 0, 5.5, 'round'), (-7.6, 2.0, 1.3, 4.3, 'point'), (7.6, 2.0, 1.3, 4.3, 'point')]; pierced(s, half(0), half(.9), 0, 7.49, 0, .9, D, 'twall', 'tpaper', 'ttrim')
    for x, w, f, h, k in D:
        [surround(s, x, w, f, h, z, .34 if x == 0 else .2, .5 if x == 0 else .28, k, 'ttrim', x != 0, side) for z, side in ((0, -1), (.9, 1))]
        if x:
            leaded(s, x, w, f, h, .45, k)
    for q in (-1, 1):
        s.rings([[(q * 3.35 + a * .62 * k, y, .05 - d * k2) for a, d in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, k, k2 in ((0, 1.0, 1.35), (.5, .9, 1.25), (4.6, .72, .8), (5.6, .8, .9), (5.9, .3, .3))], 'tstone', crease=20, cap0=False); s.gem((q * 3.35, 6.5, -.4), .24, .9, 'glow', n=6)
        s.tube([(q * 5.2, 3.1, .05), (q * 5.2, 3.0, -.55), (q * 5.2, 3.3, -.75)], .06, 'iron', n=5); s.lathe([(.10, 0), (.26, .2), (.24, .28)], 'iron', n=7) if False else None
        with s.at((q * 5.2, 3.3, -.75)):
            s.lathe([(.08, 0), (.26, .20), (.25, .30), (.18, .26)], 'iron', n=7); [s.tube([(.09 * math.cos(a), .24, .09 * math.sin(a)), (.12 * math.cos(a + 1), .50, .12 * math.sin(a + 1)), (.02, .80 - .1 * j, 0)], [.10, .09, .005], 'glow', n=5) for j, a in enumerate((0, 2.1, 4.2))]
        s.slab([(-.62, 0), (.62, 0), (.62, -3.0), (0, -3.7), (-.62, -3.0)], .06, 'cloth', c=(q * 10.3, 6.4, -.22)); s.tube([(q * 10.3 - .8, 6.45, -.22), (q * 10.3 + .8, 6.45, -.22)], .06, 'gold', n=5); s.gem((q * 10.3, 5.0, -.30), .30, .8, 'glow', n=4)
    s.rings([[(x * k, 6.05 + y * k, -.30 - .2 * e) for x, y in ((0, 1.05), (.85, .45), (.62, -.70), (0, -1.05), (-.62, -.70), (-.85, .45))] for e, k in ((0, 1.0), (1, 1.0), (1.3, .82))], 'gold', cap1='paint', crease=20)


@prop(F, 128, ground=None)
def FrontHall(s):
    """A great room's front: a wide doorway with its doors folded back, a pair of columns either side, tall windows, a frieze of moons. Slots Glass, Glow, Paint."""
    mats(s, 5.0); D = [(0, 5.4, 0, 5.9, 'round'), (-7.7, 2.6, 1.1, 4.8, 'round'), (7.7, 2.6, 1.1, 4.8, 'round')]; pierced(s, half(0), half(.9), 0, 7.49, 0, .9, D, 'twall', 'tpaper', 'ttrim')
    for x, w, f, h, k in D:
        [surround(s, x, w, f, h, z, .3 if x == 0 else .2, .42 if x == 0 else .28, k, 'ttrim', x != 0, side) for z, side in ((0, -1), (.9, 1))]
        if x:
            leaded(s, x, w, f, h, .45, k, nx=3, ny=4)
    for q in (-1, 1):
        column(s, q * 3.75, -.55, 6.3, .30, 0 if q < 0 else 1, 'marble' if False else 'trim2'); s.slab([(0, 0), (1.35, .12), (1.35, 5.0), (0, 5.3)][::1], .14, 'boardy' if False else 'darky', c=(q * 2.75, .02, 1.0), rot=(0, 90 - q * 12, 0)); s.blob((q * 5.6, 4.3, -.42), (.30, .38, .30), 'lampg', n=8, k=5); s.tube([(q * 5.6, 5.1, .05), (q * 5.6, 5.2, -.42), (q * 5.6, 4.7, -.42)], .05, 'gold', n=5)
    for k in range(11):
        x = -10 + 2 * k; s.slab([(.26 * math.cos(a), .26 * math.sin(a)) for a in np.linspace(.6, TAU - .6, 9)] + [(.12 + .20 * math.cos(a), .20 * math.sin(a)) for a in np.linspace(TAU - 1.0, 1.0, 7)], .08, 'gold', c=(x, 6.62, -.06), rot=(0, 180, 35)) if abs(x) > 3.4 else None


@prop(F, 128, ground=None)
def FrontShop(s):
    """Two shops side by side: bow windows of little panes full of light, a stable door each, striped awnings on curly brackets, a hanging sign's arm. Slots Glass, Paint (the woodwork), Cloth (the awnings)."""
    mats(s, 5.0); D = [(q * 2.6, 1.7, 0, 3.2, 'round') for q in (-1, 1)] + [(q * 7.0, 4.6, .9, 2.7, 'square') for q in (-1, 1)]; pierced(s, half(0), half(.9), 0, 7.49, 0, .9, D, 'twall', 'tpaper', 'ttrim')
    for q in (-1, 1):
        [surround(s, q * 2.6, 1.7, 0, 3.2, z, .2, .3, 'round', 'paint', False, side) for z, side in ((0, -1), (.9, 1))]; s.box((q * 3.38, .62, 1.0), (.10, 1.2, 1.5), 'paint', bevel=.02)
        B = [(q * 7.0 + 2.5 * math.cos(a), -.9 * math.sin(a)) for a in np.linspace(math.pi, 0, 6)]       # the bow window
        for (x0, z0), (x1, z1) in zip(B, B[1:]):
            n = (z1 - z0, 0, -(x1 - x0)); n = np.array(n) * (1 if n[2] < 0 else -1); quadz(s, [(x0, 0, z0), (x1, 0, z1), (x1, .95, z1), (x0, .95, z0)], 'paint', n); quadz(s, [(x0, .95, z0), (x1, .95, z1), (x1, 3.6, z1), (x0, 3.6, z0)], 'glass', n); s.tube([(x0, .9, z0), (x0, 3.7, z0)], .07, 'paint', n=4)
            for y in (1.6, 2.25, 2.9):
                s.tube([(x0, y, z0), (x1, y, z1)], .035, 'paint', n=4)
        s.rings([[(x, y, z * 1.12) for x, z in B] for y in (3.6, 3.85)], 'paint', closed=True, crease=20); s.rings([[(x, y, z * 1.10) for x, z in B] for y in (.90, 1.02)], 'paint', closed=True, crease=20)
        A = [(q * 5.6 + u * 4.9, 4.7, -.02) for u in (-1, 1)]
        for k in range(8):          # the awning, a scalloped edge
            x0, x1 = q * 5.6 - 4.9 + 9.8 * k / 8, q * 5.6 - 4.9 + 9.8 * (k + 1) / 8; m = 'cloth' if k % 2 else 'white'; s.rings([[(x0, 4.75, 0), (x1, 4.75, 0), (x1, 4.05, -1.75), (x0, 4.05, -1.75)], [(x0, 4.82, 0), (x1, 4.82, 0), (x1, 4.12, -1.78), (x0, 4.12, -1.78)]], m, crease=20); s.slab([(x0, 0), (x1, 0), (x1 - .15, -.28), ((x0 + x1) / 2, -.42), (x0 + .15, -.28)], .04, m, c=(0, 4.08, -1.77))
        s.tube(bend([(q * 10.7, 4.0, 0), (q * 10.7, 3.4, -.5), (q * 10.7, 4.0, -1.6)], 4), .05, 'iron', n=4); s.box((q * 7, 5.75, -.10), (4.8, .95, .16), 'darky', bevel=.03); [s.blob((q * 7 + g * 2.5, 5.75, -.16), .13, 'gold', n=6, k=3) for g in (-1, 1)]


@prop(F, 128, ground=None)
def FrontOpen(s):
    """A front that's all opening: three arches to walk straight through, garlands across them. For the market and the cafe."""
    mats(s, 5.0); D = [(x, 6.0, 0, 5.6, 'round') for x in (-7.5, 0, 7.5)]; pierced(s, half(0), half(.9), 0, 7.49, 0, .9, D, 'twall', 'tpaper', 'ttrim')
    for x, w, f, h, k in D:
        [surround(s, x, w, f, h, z, .24, .40, k, 'ttrim', False, side) for z, side in ((0, -1), (.9, 1))]; P = bend([(x - 2.7, 4.4, -.2), (x, 3.7, -.3), (x + 2.7, 4.4, -.2)], 8); s.tube(P, .07, 'moss', n=4)
        for j, p in enumerate(P[1:-1]):
            s.blob(np.array(p) - [0, .10, 0], (.17, .15, .13), 'leaf', n=5, k=3); s.blob(np.array(p) + [0, -.14, -.12], (.10, .10, .08), 'petal' if j % 2 else 'lampg', n=6, k=3)
    [s.gem((q * 3.75, 6.35, -.18), .34, 1.0, 'glow', n=6) for q in (-1, 1)]


@prop(F, 128, n=4, ground=None)
def Upper(s, i):
    """A storey over the gallery, its door ajar on the walk: 0 paired lancets, 1 a timbered oriel, 2 shutters and flower boxes, 3 a row of round stars. Slots Glass, Paint (shutters, doors)."""
    mats(s, 5.0); door = (0, 2.2, 0, 3.7, 'round'); W = [[(x, 1.3, 1.2, 3.7, 'point') for x in (-9.2, -7.0, 7.0, 9.2)] + [(x, 1.3, 1.2, 3.7, 'point') for x in (-4.2, 4.2)], [(-7.4, 5.0, .9, 3.4, 'square'), (7.4, 5.0, .9, 3.4, 'square')], [(x, 1.9, 1.3, 2.9, 'round') for x in (-8.6, -4.6, 4.6, 8.6)], [(x, 2.4, 1.9, 2.4, 'round') for x in (-8.4, -4.4, 4.4, 8.4)]][i]
    pierced(s, half(0), half(.9), 0, H + .02, 0, .9, [door] + W, 'twall', 'tpaper', 'ttrim'); [surround(s, 0, 2.2, 0, 3.7, z, .2, .32, 'round', 'ttrim', False, side) for z, side in ((0, -1), (.9, 1))]; s.box((0, -.135, .46), (2.5, .30, 1.06), 'ttrim', bevel=.01)          # (the doorstep fills the wall's thickness)
    s.slab([(0, 0), (1.05, 0), (1.05, 2.8), (.6, 3.4), (0, 3.6)], .12, 'paint', c=(-1.05, .02, .75), rot=(0, 62, 0)); s.blob((0, 4.35, -.30), (.24, .30, .24), 'lampg', n=7, k=4); s.tube([(0, 4.9, .05), (0, 4.95, -.3), (0, 4.6, -.3)], .04, 'gold', n=4)
    for x, w, f, h, k in W:
        if i == 1:
            B = [(x - 2.5, 0), (x - 1.7, -1.1), (x + 1.7, -1.1), (x + 2.5, 0)]
            for (x0, z0), (x1, z1) in zip(B, B[1:]):
                n = np.array([z1 - z0, 0, -(x1 - x0)]); n = n * (1 if n[2] < 0 else -1); quadz(s, [(x0, .55, z0), (x1, .55, z1), (x1, 1.2, z1), (x0, 1.2, z0)], 'boardy' if False else 'darky', n); quadz(s, [(x0, 1.2, z0), (x1, 1.2, z1), (x1, 4.1, z1), (x0, 4.1, z0)], 'glass', n); s.tube([(x0, .5, z0), (x0, 4.3, z0)], .10, 'darkt', n=4); L = math.hypot(x1 - x0, z1 - z0); m = max(1, round(L / .9))
                for j in range(1, m):
                    u = j / m; s.tube([(lerp(x0, x1, u), 1.2, lerp(z0, z1, u)), (lerp(x0, x1, u), 4.1, lerp(z0, z1, u))], .05, 'darkt', n=4)
                [s.tube([(x0, y, z0), (x1, y, z1)], .055, 'darkt', n=4) for y in (1.2, 2.2, 3.2, 4.1)]
            s.rings([[(px * 1.0 + (px - x) * g, y, pz - .1 * (g > 0)) for px, pz in B] for y, g in ((4.1, .10), (4.4, .12), (5.5, -.55))], 'troof', crease=20); s.rings([[(px + (px - x) * g, y, pz) for px, pz in B] for y, g in ((-.3, -.7), (.3, -.1), (.58, .04))], 'dark', crease=20)
        else:
            [surround(s, x, w, f, h, z, .16, .24, k, 'ttrim', True, side) for z, side in ((0, -1), (.9, 1))]; leaded(s, x, w, f, h, .45, k, nx=2 if w > 1.5 else 1, ny=3)
            if i == 2:
                for q in (-1, 1):
                    s.slab([(0, 0), (.85, 0), (.85, 2.1), (.45, 2.6), (0, 2.75)] if q > 0 else [(0, 0), (-.85, 0), (-.85, 2.1), (-.45, 2.6), (0, 2.75)], .09, 'paint', c=(x + q * (w / 2 + .22), f, -.14), rot=(0, q * -14, 0))
                s.box((x, f - .28, -.42), (w + .6, .34, .42), 'darky', bevel=.02); [flower(s, (x - w / 2 + w * j / 4, f - .16, -.44), .34, .14, j % 3) for j in range(5)]
    s.box((0, H - .28, -.10), (2 * half(0), .34, .40), 'ttrim', bevel=.02); [s.box((x, H - .62, -.12), (.26, .36, .34), 'ttrim', bevel=.02) for x in np.linspace(-half(0) + .6, half(0) - .6, 15)]


@prop(F, 64, ground=None)
def DoorShut(s):
    """A closed door for an upper storey's doorway (2.2 x 3.7), a moon for a knocker. Slot Paint."""
    mats(s, 99); P = arch_pts(0, 2.2, 0, 3.7, 'round'); [quadz(s, [(x, y, .30 + e * .06) for x, y in P], 'paint', (0, 0, e)) for e in (-1, 1)]; [s.box((0, y, .22), (2.0, .16, .06), 'iron', bevel=.01) for y in (.7, 2.3)]; s.ringtube((0, 1.6, .18), .20, .035, 'gold', n=10, k=4); s.tube([(0, 0, .22), (0, 3.6, .22)], .03, 'dark', n=4)


@prop(F, 64, n=3, ground=None)
def High(s, i):
    """A storey above that, nobody's door: rows of lit windows, 0 plain, 1 with a balcony, 2 a great round window with a star in it."""
    mats(s, 6.0); W = [[(x, 1.5, 1.6, 3.2, 'round') for x in (-9.4, -6.0, -2.6, 2.6, 6.0, 9.4)], [(x, 1.5, 1.4, 3.6, 'point') for x in (-9, -6.6, 6.6, 9)] + [(0, 3.4, .6, 5.0, 'round')], [(x, 1.4, 1.6, 3.4, 'round') for x in (-9.6, -7.2, 7.2, 9.6)] + [(0, 5.6, 1.0, 5.6, 'round')]][i]; pierced(s, half(0), half(.4), 0, H + .02, 0, .4, W, 'twall', None, 'ttrim')
    for x, w, f, h, k in W:
        surround(s, x, w, f, h, 0, .2, .26 if w < 3 else .46, k); leaded(s, x, w, f, h, .22, k, nx=2 if w < 3 else 4, ny=3 if w < 3 else 5)
    if i == 1:
        s.rings([[(2.7 * math.cos(a), y, -1.9 * math.sin(a)) for a in np.linspace(0, math.pi, 7)] for y in (.05, .42)], 'ttrim', crease=20); [s.tube([(2.55 * math.cos(a), .4, -1.78 * math.sin(a)), (2.55 * math.cos(a), 1.3, -1.78 * math.sin(a))], .06, 'gold', n=4) for a in np.linspace(.1, math.pi - .1, 10)]; s.tube([(2.55 * math.cos(a), 1.32, -1.78 * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 9)], .09, 'gold', n=4)
    if i == 2:
        s.slab([(1.7 * (1 if k % 2 == 0 else .45) * math.sin(k * TAU / 16), 1.7 * (1 if k % 2 == 0 else .45) * math.cos(k * TAU / 16)) for k in range(16)], .10, 'gold', c=(0, 3.9, .05))
    s.box((0, H - .30, -.12), (2 * half(0), .44, .44), 'ttrim', bevel=.02)


@prop(F, 64, n=4, ground=None)
def Roof(s, i):
    """A bay's roof, eave to eave over 28 m of depth, the ridge 10 up over z 12, sagging like an old horse: 0 dormers, 1 a clock gable, 2 chimneys and a skylight, 3 a lantern cupola with a vane."""
    mats(s, 6.0); prof = [(-1.5, -.35), (3.2, 4.1), (8.0, 8.0), (12.6, 10.2), (17.4, 8.0), (23, 3.9), (28.6, -.35)]; sag = lambda x, z: -.5 * math.cos(x * math.pi / 2) * (1 if 2 < z < 25 else .3); U = np.linspace(-1, 1, 5)
    for (z0, y0), (z1, y1) in zip(prof, prof[1:]):
        for a, b in zip(U, U[1:]):
            quadz(s, [(a * half(z0), y0 + sag(a, z0), z0), (b * half(z0), y0 + sag(b, z0), z0), (b * half(z1), y1 + sag(b, z1), z1), (a * half(z1), y1 + sag(a, z1), z1)], 'troof', (0, 1, 0)); quadz(s, [(a * half(z0), y0 + sag(a, z0) - .3, z0), (b * half(z0), y0 + sag(b, z0) - .3, z0), (b * half(z1), y1 + sag(b, z1) - .3, z1), (a * half(z1), y1 + sag(a, z1) - .3, z1)], 'dark', (0, -1, 0)) if z0 < 0 or z1 > 25 else None
    s.tube([(u * half(12.6), 10.32 + sag(u, 12), 12.6) for u in U], .32, 'ttrim', n=5); s.tube([(u * half(-1.5), -.42 + sag(u, 0), -1.5) for u in U], .26, 'ttrim', n=4)
    for q in (-1, 1):           # the gable ends, in case a neighbour stands lower
        P = [(q * half(z) * .995, y - .3, z) for z, y in prof]; quadz(s, P, 'twall', (q, 0, 0))
    def dormer(x, z, w=2.6, h=2.6):
        y = np.interp(z, [p[0] for p in prof], [p[1] for p in prof]); y0 = y - .3
        s.box((x, y0 + h / 2, z + 1.4), (w, h, 3.0), 'twall', bevel=.02); quadz(s, [(x - w * .36, y0 + .55, z - .13), (x + w * .36, y0 + .55, z - .13), (x + w * .36, y0 + h - .1, z - .13), (x, y0 + h + .35, z - .13), (x - w * .36, y0 + h - .1, z - .13)], 'glass', (0, 0, -1)); s.tube([(x, y0 + .5, z - .16), (x, y0 + h + .3, z - .16)], .05, 'darkt', n=4); s.tube([(x - w * .36, y0 + h * .55, z - .16), (x + w * .36, y0 + h * .55, z - .16)], .05, 'darkt', n=4)
        for q in (-1, 1):
            s.rings([[(x, y0 + h + 1.7, zz), (x + q * w * .74, y0 + h - .25, zz), (x + q * w * .74, y0 + h - .45, zz), (x, y0 + h + 1.42, zz)] for zz in (z - .55, z + 4.4)], 'troof', crease=20)
        s.spike((x, y0 + h + 1.6, z - .5), (x, y0 + h + 2.7, z - .5), .14, 'gold', n=5, steps=1)
    if i == 0:
        [dormer(x, 1.2) for x in (-7, 0, 7)]; [dormer(x, 6.4, 1.9, 1.9) for x in (-3.6, 3.6)]
    elif i == 1:
        dormer(-8, 1.6); dormer(8, 1.6); s.rings([[(-3.4, -.4, z), (3.4, -.4, z), (3.4, 4.2, z), (0, 8.8, z), (-3.4, 4.2, z)] for z in (-1.0, 6)], 'twall', crease=20); [s.rings([[(0, 9.5, z), (q * 4.3, 3.7, z), (q * 4.3, 3.3, z), (0, 9.0, z)] for z in (-1.6, 9)], 'troof', crease=20) for q in (-1, 1)]
        s.rings([[(q * math.cos(a), 3.9 + q * math.sin(a), z) for a in np.linspace(0, TAU, 17)[:-1]] for z, q in ((-1.0, 2.2), (-1.35, 2.3), (-1.4, 1.95))], 'gold', cap1='page', crease=20); [s.box((1.6 * math.sin(a), 3.9 + 1.6 * math.cos(a), -1.44), (.13, .36, .06), 'ink', rot=(0, 0, -math.degrees(a))) for a in np.linspace(0, TAU, 13)[:-1]]; s.tube([(0, 3.9, -1.5), (.55, 4.9, -1.5)], [.09, .03], 'ink', n=4); s.tube([(0, 3.9, -1.5), (-1.1, 3.2, -1.5)], [.08, .02], 'ink', n=4)
    elif i == 2:
        dormer(-4.4, 1.4, 3.0, 2.8); dormer(4.4, 1.4, 3.0, 2.8)
        for x, z, h in ((-8.6, 9.5, 5.4), (6.8, 15.5, 6.0), (9.4, 8.5, 4.8)):
            s.box((x, 7 + h / 2, z), (1.7, h + 2, 1.5), 'tstone', bevel=.03, rot=(0, 0, 2.5 if x < 0 else -3)); s.box((x - (.10 if x < 0 else -.14), 8.1 + h, z), (2.1, .4, 1.9), 'ttrim', bevel=.03); [s.lathe([(.26, 0), (.32, .3), (.24, .8), (.28, .9)], 'trim2', n=7) if False else s.tube([(x + g * .45, 8.2 + h, z), (x + g * .47, 9.2 + h, z)], [.26, .20], 'red', n=7) for g in (-1, 1)]
    else:
        dormer(-7.4, 1.4); dormer(7.4, 1.4); s.rings([s.ring((0, y, 12.6), q, q, 8, phase=.5) for y, q in ((8.4, 2.4), (11.0, 2.2), (11.2, 2.6))], 'twall', crease=20); [s.tube([(1.9 * math.cos(a), 11, 12.6 + 1.9 * math.sin(a)), (1.9 * math.cos(a), 14, 12.6 + 1.9 * math.sin(a))], .16, 'ttrim', n=5) for a in np.linspace(0, TAU, 9)[:-1]]; s.blob((0, 12.4, 12.6), (.9, 1.1, .9), 'lampg', n=8, k=5); s.rings([s.ring((0, y, 12.6), q, q, 8, phase=.5) for y, q in ((13.9, 2.7), (14.3, 2.3), (15.8, 1.5), (17.4, .5), (18.6, .06))], 'troof', crease=40); s.tube([(0, 18.4, 12.6), (0, 20.6, 12.6)], .07, 'gold', n=4); s.slab([(-1.1, 0), (.9, .10), (1.3, .5), (.7, .42), (.5, .9), (-.2, .5), (-.9, .75), (-.7, .3)], .08, 'gold', c=(0, 19.9, 12.6))


@prop(F, 64, n=4, ground=None)
def Garden(s, i):
    """A roof garden over the southern halls: paving, a parapet at its back with the sea beyond, and in it 0 lawns and a pergola of roses, 1 round lawns and a tunnel of wisteria,
    2 the kitchens' beds and bean poles, 3 a lily pool, a lawn and an arbour. The bay's whole depth at y 0."""
    mats(s, 6.0); quadz(s, [(-half(0), 0, 0), (half(0), 0, 0), (half(28), 0, 28), (-half(28), 0, 28)], 'tpave', (0, 1, 0)); s.rings([[(q * half(z), y, z) for z, y in ((27.2, -.4), (28.4, -.4), (28.4, 1.15), (27.2, 1.15))] for q in (-1, 1)], 'tstone', crease=20, cap0=False, cap1=False); s.rings([[(q * half(z), y, z) for z, y in ((27.0, 1.15), (28.6, 1.15), (28.6, 1.4), (27.0, 1.4))] for q in (-1, 1)], 'ttrim', crease=20, cap0=False, cap1=False)
    r = np.random.default_rng(40 + i)

    def bed(x, z, w, d, top, h=.62, n=0, rim='ttrim'):          # raised, its edge a hand higher than what's in it
        P = lambda k: [(x + a * (w / 2 - k), z + b * (d / 2 - k)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] if not n else [(x + (w / 2 - k) * math.cos(TAU * (q + .5) / n), z + (d / 2 - k) * math.sin(TAU * (q + .5) / n)) for q in range(n)]
        s.rings([[(a, y, b) for a, b in P(k)] for k, y in ((0, 0), (0, h), (.26, h), (.26, h - .10))], rim, crease=20, cap0=False, cap1=False); quadz(s, [(a, h - .09, b) for a, b in P(.25)], top, (0, 1, 0))
    flowers = lambda q, n, x0, z0, dx, dz: [(flower(s, (q * (x0 + (k * 1.7) % dx), .5, z0 + dz * k / n), .7 + .2 * (k % 3), .26, k % 3), clump(s, (q * (x0 - .8 + (k * 1.7) % dx), .5, z0 + .6 + dz * k / n), .5 + .12 * (k % 3), n=9, b=5)) for k in range(n)]
    leaf = lambda c, z, a, b: s.blob(c, z, 'leaf', n=6, k=3) or None
    if i == 0:
        for q in (-1, 1):
            bed(q * 9.4, 13.4, 6.4, 12.0, 'tgrass'); flowers(q, 7, 8.0, 8.6, 3.4, 11.2)
        for z in (9.5, 13.5, 17.5):
            [s.tube([(q * 2.6, 0, z), (q * 2.5, 3.5, z)], [.16, .13], 'twood', n=6) for q in (-1, 1)]; s.tube([(-3.4, 3.45, z), (0, 3.62, z), (3.4, 3.45, z)], .15, 'twood', n=4)
        [s.tube([(x, 3.62, 8.6), (x, 3.62, 18.4)], .10, 'twood', n=4) for x in (-2.6, -1.3, 0, 1.3, 2.6)]
        for k in range(22):
            x, z = (-2.8 + (k * 1.93) % 5.6), 8.8 + (k * 2.7) % 9.4; s.blob((x, 3.74 + .1 * (k % 2), z), (.55, .24, .5), 'leaf', n=6, k=3); s.blob((x + .2, 3.92, z - .2), (.16, .13, .16), 'petal', n=6, k=3); s.blob((x - .2, 3.48, z + .3), (.13, .13, .13), 'petal', n=6, k=3) if k % 2 else None
    elif i == 1:
        for q in (-1, 1):
            for z, w in ((9.4, 5.6), (17.0, 6.6)):
                bed(q * 9.3, z, w, w, 'tgrass', n=8); [flower(s, (q * 9.3 + w * .36 * math.cos(a), .52, z + w * .36 * math.sin(a)), .55 + .15 * (k % 3), .22, k % 3) for k, a in enumerate(np.arange(5) * TAU / 5 + z)]
        Z = np.linspace(7.6, 19.2, 7)
        for n, z in enumerate(Z):                               # hoops, and what's grown over them
            s.tube(bend([(-2.5, -.02, z), (-2.45, 2.1, z), (-1.5, 3.35, z), (0, 3.75, z), (1.5, 3.35, z), (2.45, 2.1, z), (2.5, -.02, z)], 10), .085, 'iron', n=5)
        for x, y in ((-2.44, 1.9), (-1.62, 3.22), (0, 3.74), (1.62, 3.22), (2.44, 1.9)):
            s.tube([(x, y, Z[0] - .1), (x, y, Z[-1] + .1)], .05, 'iron', n=4)
        for k in range(26):
            x, y = ((-1.62, 3.22), (0, 3.74), (1.62, 3.22), (-2.44, 1.9), (0, 3.74), (2.44, 1.9))[k % 6]; z = 7.8 + (k * 3.17) % 11.2; s.blob((x, y + .06, z), (.62, .30, .66), 'leaf', n=6, k=3)
            if k % 3 != 1:
                s.rings([s.ring((x * .92, y - .02 - d, z + .1), g, g, 5) for d, g in ((0, .15), (.22, .17), (.5, .11), (.78, .03))], 'petal', crease=40, cap0=False)
    elif i == 2:
        for q in (-1, 1):
            for n, z in enumerate((8.6, 12.9, 17.2)):
                bed(q * 9.4, z, 6.0, 2.9, 'tbed', .5, rim='twood')
                for a in range(2):
                    for b in range(5):
                        x, zz = q * 9.4 - 2.1 + 1.05 * b, z - .55 + 1.1 * a; m = (n + (q > 0)) % 3
                        if m == 0:                              # cabbages
                            s.blob((x, .55, zz), (.30, .26, .30), 'leaf', n=7, k=4); [s.blob((x + .27 * math.cos(t), .48, zz + .27 * math.sin(t)), (.20, .06, .16), 'leaf', n=5, k=3) for t in np.arange(4) * TAU / 4 + b]
                        elif m == 1:                            # carrots, one out already
                            clump(s, (x, .42, zz), .46, n=5, b=2); s.rings([s.ring((x, y, zz), g, g, 6) for y, g in ((.38, .13), (.50, .12), (.53, .03))], 'petal', crease=40, cap0=False)
                        else:                                   # a row of something tall
                            clump(s, (x, .40, zz), .85, n=6, b=3); flower(s, (x + .2, .40, zz), .8 + .15 * (b % 3), .22, b % 3) if (a + b) % 2 else None
        for z in (9.0, 13.4, 17.8):                             # beans, up their poles
            [s.tube([(x + 1.05 * math.cos(t), -.02, z + 1.05 * math.sin(t)), (x - .16 * math.cos(t), 3.3, z - .16 * math.sin(t))], .05, 'twood', n=4) for x in (-1.7, 1.7) for t in np.arange(5) * TAU / 5]; [s.belt((x, 2.88, z), .13, .13, .14, .05, 'rope', n=8) for x in (-1.7, 1.7)]
            for x in (-1.7, 1.7):
                for k in range(9):
                    u, t = .10 + .078 * k, TAU * ((k * 2) % 5) / 5; g = 1.05 - 1.21 * u; s.blob((x + g * math.cos(t), 3.3 * u, z + g * math.sin(t)), (.27, .20, .27), 'leaf', n=6, k=3); s.blob((x + g * math.cos(t) * 1.16, 3.3 * u - .16, z + g * math.sin(t) * 1.16), (.07, .12, .07), 'petal', n=5, k=3) if k % 2 else None
    else:
        bed(-9.4, 13.4, 6.4, 12.0, 'tgrass'); flowers(-1, 7, 8.0, 8.6, 3.4, 11.2); P = lambda k, y: [(9.4 + (3.2 - k) * math.copysign(abs(math.cos(t)) ** .62, math.cos(t)), y, 13.4 + (6.0 - k) * math.copysign(abs(math.sin(t)) ** .62, math.sin(t))) for t in TAU * (np.arange(16) + .5) / 16]
        s.rings([P(k, y) for k, y in ((0, 0), (0, .55), (-.08, .66), (.34, .66), (.40, .50))], 'tstone', crease=20, cap0=False, cap1=False); quadz(s, P(.38, .52), 'twater', (0, 1, 0))
        for k, (x, z, g) in enumerate(((8.4, 9.6, .52), (10.6, 11.2, .42), (8.2, 13.0, .46), (10.4, 15.0, .56), (8.8, 17.2, .44), (11.0, 17.6, .36))):
            R_ = [(x + g * math.cos(t), .55 + .03 * (q % 2), z + g * math.sin(t)) for q, t in enumerate(np.linspace(.3, TAU - .3, 9) + k)]; [quadz(s, [(x, .565, z), a, b], 'leaf', (0, 1, 0)) for a, b in zip(R_, R_[1:])]; s.rings([s.ring((x, y, z), a, a, 6, phase=.5 * (n % 2)) for n, (y, a) in enumerate(((.56, .05), (.66, .16), (.76, .17), (.72, .05)))], 'petal', crease=60, cap0=False) if k % 2 == 0 else None
        N = 8; c = 13.4; [(s.tube([(2.7 * math.cos(t), -.02, c + 2.7 * math.sin(t)), (2.7 * math.cos(t), 2.9, c + 2.7 * math.sin(t))], [.15, .12], 'ttrim', n=6), s.box((2.7 * math.cos(t), .12, c + 2.7 * math.sin(t)), (.42, .26, .42), 'ttrim', rot=(0, -math.degrees(t), 0)), s.tube(bend([(2.7 * math.cos(t), 2.95, c + 2.7 * math.sin(t)), (2.2 * math.cos(t), 3.9, c + 2.2 * math.sin(t)), (.9 * math.cos(t), 4.5, c + .9 * math.sin(t)), (.1 * math.cos(t), 4.62, c + .1 * math.sin(t))], 5), .07, 'gold', n=4)) for t in TAU * (np.arange(N) + .5) / N]
        s.tube([(2.7 * math.cos(t), 2.95, c + 2.7 * math.sin(t)) for t in np.linspace(0, TAU, N + 1) + TAU / N / 2], .16, 'ttrim', n=5); s.tube([(1.62 * math.cos(t), 4.22, c + 1.62 * math.sin(t)) for t in np.linspace(0, TAU, 17)], .05, 'gold', n=4); s.blob((0, 4.72, c), (.24, .30, .24), 'gold', n=7, k=5)
        for k in range(24):
            t, u = TAU * ((k * 3) % 8 + .5) / 8, (k * .37) % 1; g, y = 2.72 - 1.9 * u ** 1.6, 2.95 + 1.62 * u ** .62; s.blob((g * math.cos(t) + .1, y + .05, c + g * math.sin(t)), (.44, .24, .44), 'leaf', n=6, k=3); s.blob((g * 1.06 * math.cos(t), y + .22, c + g * 1.06 * math.sin(t)), (.14, .12, .14), 'petal', n=6, k=3) if k % 2 else None



@prop(F, 32, n=4, ground=None)
def Back(s, i):
    """The ring's outer face, a storey of it at z 26 to 28 (r 116-118), seen from the sea walk: buttresses, lit windows, ivy. 0 windows, 1 a big window over the sea, 2 the gatehouse's (nothing in the middle), 3 as 0 with a plain wall inside, for a room that wants the dark."""
    mats(s, 7.0); blind = i == 3; i %= 3; W = [[(x, 2.0, 1.6, 4.0, 'round') for x in (-11, -5.5, 0, 5.5, 11)], [(0, 9.0, .9, 5.6, 'round'), (-10, 2.4, 1.6, 4.0, 'round'), (10, 2.4, 1.6, 4.0, 'round')], [(0, 9.2, 0, 6.2, 'round'), (-10, 1.8, 1.8, 3.4, 'round'), (10, 1.8, 1.8, 3.4, 'round')]][i]; pierced(s, half(26), half(28), 0, H + .02, 26, 28, W, 'tpaper' if i < 2 else 'twall', 'twall', 'ttrim')
    for x, w, f, h, k in W:
        if i == 2 and x == 0:
            surround(s, x, w, f, h, 28, .3, .5, k, 'ttrim', False, 1); continue
        surround(s, x, w, f, h, 28, .2, .3, k, 'ttrim', True, 1); blind or surround(s, x, w, f, h, 26, .2, .3, k, 'ttrim', True, -1); leaded(s, x, w, f, h, 27, k, nx=2 if w < 4 else 6, ny=3 if w < 4 else 4)
    [s.rings([[(q * 7.6 + a * .8, y, 27.9 + b * d) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, d in ((0, 1.6), (5.4, 1.1), (6.6, .5))], 'tstone', crease=20, cap0=False) for q in (-1, 1)] if i != 1 else None
    if blind:
        quadz(s, [(-half(25.9), 0, 25.9), (half(25.9), 0, 25.9), (half(25.9), H + .02, 25.9), (-half(25.9), H + .02, 25.9)], 'tpaper', (0, 0, -1))


@prop(F, 64, ground=None)
def Party(s):
    """A storey of the wall between two bays, where one stands taller than its neighbour: it runs out along +z from r 90 on the line between them (x 0), dressed on both faces: two slim lit windows, a buttress, a string course."""
    mats(s, 7.0); W = [(z, 2.4, 1.1, 3.4, 'round') for z in (8.0, 20.0)]
    for q in (-1, 1):
        with s.at((q * .18, 0, 14.6), (0, q * 90, 0)):          # (a frame whose +z looks out of this face)
            e = 14.3; x = -e
            for xc, w, f, h, k in [((z - 14.6) * -q, f_, w_, h_, k_) for z, f_, w_, h_, k_ in (W if q < 0 else W[::-1])]:
                P = arch_pts(xc, w, f, h, k, 5); quadz(s, [(x, 0, 0), (xc - w / 2, 0, 0), (xc - w / 2, H + .02, 0), (x, H + .02, 0)], 'twall', (0, 0, 1)); quadz(s, [(xc - w / 2, 0, 0), (xc + w / 2, 0, 0), (xc + w / 2, f, 0), (xc - w / 2, f, 0)], 'twall', (0, 0, 1)); T = P[1:-1]
                [quadz(s, [(*a, 0), (*b, 0), (b[0], H + .02, 0), (a[0], H + .02, 0)], 'twall', (0, 0, 1)) for a, b in zip(T, T[1:]) if b[0] - a[0] > .01]; quadz(s, [(a, b, -.10) for a, b in P], 'glass', (0, 0, 1)); s.tube([(a, b, .06) for a, b in P], .15, 'ttrim', n=4); s.box((xc, f - .08, .10), (w + .7, .2, .34), 'ttrim', bevel=.03); s.tube([(xc, f, -.04), (xc, f + h, -.04)], .05, 'darkt', n=4); x = xc + w / 2
            quadz(s, [(x, 0, 0), (e, 0, 0), (e, H + .02, 0), (x, H + .02, 0)], 'twall', (0, 0, 1)); s.box((0, H - .30, .10), (2 * e, .40, .30), 'ttrim', bevel=.02); s.rings([[(a * .8, y, b * d) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, d in ((0, 1.1), (5.2, .7), (6.4, .2))], 'tstone', crease=20, cap0=False)


@prop(F, 64, ground=None)
def Turret(s):
    """A storey of the slim round towers that stand between bays: 1.9 in radius, drawn in at the waist, four ribs up it that spread at the foot and carry the course above, slits of light under pointed hoods, a sill with something growing on it."""
    mats(s, 5.0); s.rings([s.ring((0, y, 0), q, q, 12) for y, q in ((0, 1.95), (.9, 1.80), (3.4, 1.72), (5.9, 1.76), (H - .5, 1.86), (H, 1.92))], 'twall', crease=50, cap0=False, cap1=False); s.rings([s.ring((0, y, 0), q, q, 12) for y, q in ((-.18, 1.95), (-.12, 2.14), (.12, 2.14), (.22, 1.95))], 'ttrim', crease=30, cap0=False, cap1=False); s.rings([s.ring((0, y, 0), q, q, 12) for y, q in ((H - 1.10, 1.78), (H - .98, 1.95), (H - .84, 1.95), (H - .76, 1.82))], 'ttrim', crease=30, cap0=False, cap1=False)
    for a in (20, 95, 155, 205, 265, 340):          # ribs
        with s.at((0, 0, 0), (0, a, 0)): s.rings([[(-w, y, 1.62), (-w, y, z), (w, y, z), (w, y, 1.62)] for y, w, z in ((.10, .24, 2.26), (.80, .20, 2.04), (1.4, .15, 1.93), (H - 1.5, .15, 1.93), (H - 1.0, .20, 2.08))], 'ttrim', crease=24, cap0=False)
    for a in (180, 126, 234):
        with s.at((0, 0, 0), (0, a, 0)):
            quadz(s, [(-.26, 2.6, 1.84), (.26, 2.6, 1.84), (.26, 4.4, 1.84), (0, 4.95, 1.84), (-.26, 4.4, 1.84)], 'lampg', (0, 0, 1)); s.tube([(x, y, 1.86) for x, y in arch_pts(0, .68, 2.55, 2.5, 'point', 4)], .10, 'ttrim', n=4); s.tube([(x * 1.45, y + .30, 1.92) for x, y in arch_pts(0, .68, 4.05, 1.0, 'point', 4)], .085, 'ttrim', n=4); s.box((0, 2.42, 1.98), (1.0, .20, .46), 'ttrim', bevel=.03); s.tube([(0, 2.65, 1.88), (0, 4.8, 1.88)], .025, 'iron', n=3)
    with s.at((0, 0, 0), (0, 180, 0)): [clump(s, (x, 2.62, 2.08), r, 'moss', n=6, b=3) for x, r in ((-.32, .17), (0, .20), (.30, .16))]


@prop(F, 64, n=4, ground=None)
def TurretTop(s, i):
    """What the turrets wear, 6 to 11 m: 0 a wizard's hat with its tip fallen, 1 an onion, 2 a steep spire on a lit gallery, 3 an open belvedere with a bell."""
    mats(s, 5.0); R = lambda P, m, c=40, cap0=False, cap1=True: s.rings([s.ring((dx, y, 0), q, q, 10) for y, q, dx in P], m, crease=c, cap0=cap0, cap1=cap1); R([(-.1, 1.92, 0), (.5, 2.5, 0), (1.5, 2.5, 0)], 'twall', 25, cap1='ttrim'); [s.box((2.3 * math.cos(a), 1.75, 2.3 * math.sin(a)), (.6, .6, .5), 'ttrim', rot=(0, 90 - math.degrees(a), 0), bevel=.03) for a in np.linspace(0, TAU, 9)[:-1]]
    if i == 0:
        R([(1.4, 2.75, 0), (1.7, 2.2, 0), (4.0, 1.45, .05), (6.4, .85, .2), (8.4, .42, .7), (9.3, .2, 1.4), (9.0, .05, 2.0)], 'troof', cap0='dark'); s.gem((2.1, 8.5, 0), .24, .7, 'gold', n=5); [s.belt((.02, 2.2, 0), 2.10, 2.10, .3, .08, 'gold', n=10)]
    elif i == 1:
        R([(1.3, 2.4, 0), (1.9, 1.9, 0), (3.0, 2.6, 0), (4.4, 2.5, 0), (5.7, 1.6, 0), (6.8, .7, 0), (7.8, .3, 0), (8.8, .04, 0)], 'troof', 60, cap0='dark'); s.lathe([(.10, 8.5), (.34, 8.8), (.10, 9.1), (.04, 10.0), (0, 10.2)], 'gold', n=7)
    elif i == 2:
        [s.tube([(1.7 * math.cos(a), 1.5, 1.7 * math.sin(a)), (1.7 * math.cos(a), 3.6, 1.7 * math.sin(a))], .13, 'ttrim', n=5) for a in np.linspace(0, TAU, 9)[:-1]]; s.blob((0, 2.5, 0), (.8, 1.0, .8), 'lampg', n=8, k=4); R([(3.5, 2.6, 0), (3.8, 2.0, 0), (6.4, 1.2, 0), (9.4, .5, 0), (11.6, .04, 0)], 'troof', cap0='dark'); s.gem((0, 11.9, 0), .26, 1.0, 'gold', n=5)
    else:
        [s.tube([(1.9 * math.cos(a), 1.5, 1.9 * math.sin(a)), (1.9 * math.cos(a), 4.0, 1.9 * math.sin(a))], .16, 'ttrim', n=5) for a in np.linspace(0, TAU, 7)[:-1]]; s.lathe([(.80, 2.2), (.70, 2.4), (.50, 3.0), (.40, 3.4), (.10, 3.6)], 'gold', n=10); s.blob((0, 2.15, 0), .16, 'iron', n=6, k=3); R([(3.9, 2.9, 0), (4.3, 2.4, 0), (5.4, 1.7, 0), (5.8, 1.9, 0), (6.8, 1.0, 0), (8.4, .1, 0)], 'troof', cap0='dark'); s.tube([(0, 8.2, 0), (0, 10.4, 0)], .05, 'gold', n=4); s.slab([(0, 0), (1.5, -.35), (1.2, -.6), (1.5, -.85), (0, -1.1)], .05, 'cloth', c=(0, 10.3, 0))


@prop(F, 64, ground=None)
def Gatehouse(s):
    """The way through the ring to a street's tunnel: a vault nine metres wide from front to back, ribs, niches with stone beasts keeping watch, and the front's arch with a star clock over it. z -0.1 to 28. Slot Glow."""
    mats(s, 5.5); G = [(0, 9.2, 0, 6.2, 'round'), (-8.6, 1.8, 1.4, 3.8, 'point'), (8.6, 1.8, 1.4, 3.8, 'point')]; pierced(s, half(0), half(.9), 0, 7.49, 0, .9, G, 'twall', None, 'ttrim'); surround(s, 0, 9.2, 0, 6.2, 0, .4, .6, 'round', 'ttrim', False)
    [(surround(s, x, w, f, h, 0, .2, .28, k), leaded(s, x, w, f, h, .45, k)) for x, w, f, h, k in G[1:]]
    P = arch_pts(0, 9.2, 0, 6.2, 'round', 9); Z = np.linspace(.9, 26, 6)
    for a, b in zip(Z, Z[1:]):
        for p, q in zip(P, P[1:]):
            m = np.array([-(p[0] + q[0]) / 2, 3.0 - (p[1] + q[1]) / 2, 0]); quadz(s, [(*p, a), (*q, a), (*q, b), (*p, b)], 'tstone', m)
    for z in Z[1:-1]:
        s.tube([(x * .985, y * .99, z) for x, y in P], .30, 'ttrim', n=4)
        for q in (-1, 1):
            with s.at((q * 4.35, 3.2, z - 2.4)):
                s.tube([(0, 0, 0), (-q * .4, .05, 0)], .05, 'iron', n=4); s.blob((-q * .5, .32, 0), (.24, .32, .24), 'lampg', n=7, k=4); s.spike((-q * .5, .58, 0), (-q * .5, .86, 0), .24, 'gold', n=6, steps=1)
    s.rings([[(q * math.cos(a), 6.98 + q * math.sin(a), z) for a in np.linspace(0, TAU, 17)[:-1]] for z, q in ((.0, 1.5), (-.4, 1.55), (-.44, 1.25))], 'gold', cap1='glow', crease=20) if False else None; s.slab([((1.0 if k % 2 == 0 else .42) * math.sin(k * TAU / 16), (1.0 if k % 2 == 0 else .42) * math.cos(k * TAU / 16)) for k in range(16)], .2, 'gold', c=(0, 6.5, -.42)); s.blob((0, 6.5, -.52), (.34, .34, .10), 'glow', n=8, k=4)


@prop(F, 64, ground=None)
def SpiralTower(s):
    """An open spiral stair from the promenade up past the gallery (7.5) to the upper one (15): a stone post, treads fanned round it, a cage of slim pillars and a hat. It stands at the origin; its landings reach +z."""
    mats(s, 6); s.tube([(0, 0, 0), (0, 16.2, 0)], [.42, .36], 'tstone', n=8); n = 52
    for k in range(n):          # two turns and a bit to each floor, coming out at +z each time
        a0, a1 = 2 * TAU * k / n, 2 * TAU * (k + 1.12) / n; y = 15.0 * (k + 1) / n; f = lambda q, a, yy: (q * math.sin(a), yy, q * math.cos(a)); s.rings([[f(.3, a0, y + d), f(2.75, a0, y + d), f(2.75, a1, y + d), f(.3, a1, y + d)] for d in (-.16, 0)], 'ttrim', crease=20)
    U = np.linspace(0, 1, 57); s.tube([(2.72 * math.sin(2 * TAU * u), 15 * u + 1.05, 2.72 * math.cos(2 * TAU * u)) for u in U if u < .985], .06, 'gold', n=4); s.tube([(2.72 * math.sin(2 * TAU * u), 15 * u + .5, 2.72 * math.cos(2 * TAU * u)) for u in U if u < .985], .035, 'iron', n=3)
    for k in range(8):
        a = (k + .5) * TAU / 8; p = lambda y: (2.95 * math.sin(a), y, 2.95 * math.cos(a)); s.tube([p(0), p(8), p(17.2)], [.15, .12, .14], 'ttrim', n=5); s.blob(p(4 + 1.5 * k % 11), (.15, .2, .15), 'lampg', n=6, k=4) if k % 2 else None
    for y in (7.5, 15.0):
        s.box((0, y - .14, 3.9), (2.6, .28, 2.4), 'ttrim', bevel=.02); [s.tube([(q * 1.24, y, 2.9), (q * 1.24, y + 1.05, 2.9), (q * 1.24, y + 1.05, 4.9)], .05, 'gold', n=4) for q in (-1, 1)]
    s.rings([s.ring((0, y, 0), q, q, 10) for y, q in ((17.0, 3.7), (17.4, 3.0), (18.8, 2.2), (20.6, 1.0), (22.4, .3), (23.4, .03))], 'troof', cap0='dark', crease=40); s.lathe([(.08, 23.2), (.26, 23.5), (.08, 23.8), (0, 24.5)], 'gold', n=6)


# ------------------------------------------------------------------ rooms
@prop(F, 16, n=6, ground=None)
def Shell(s, i):
    room(s, i, True)


@prop(F, 16, n=13, ground=None)
def Walls(s, i):
    """A Shell without its floor, for a room whose floor goes up and down (rooms_starfall.py)."""
    room(s, i, False)


def boss(s, x, y, z, r, mat, turn=0.0, n=8):
    """A gilt star on a ceiling at y: a flat back against the boards, a raised one on it, a bud in the middle."""
    P = lambda q, w, h: [(x + q * (1 if k % 2 == 0 else w) * math.cos(turn + math.pi * k / n), h, z + q * (1 if k % 2 == 0 else w) * math.sin(turn + math.pi * k / n)) for k in range(2 * n)]
    s.rings([P(r, .72, y + .01), P(r, .72, y - .03), P(r * .84, .50, y - .035), P(r * .62, .50, y - .085), P(r * .20, .9, y - .10), P(r * .11, 1.0, y - .165)], mat, cap0=False, crease=22)


def room(s, i, floor):
    """A room behind a front, z .9 to 26: floor, side walls, wainscot, ceiling (the front and back walls are their own pieces). 0 timber beams, 1 ribbed vault, 2 coffers with gold, 3 a shallow dome, 4 two storeys high with a gallery all round it, 5 two storeys high and nothing else,
    6 beams, and a paper of its own (Paper2) on the right-hand wall, 7 cloths slung between the beams, 8 an inn's great roof trusses, 9 panes of daylight, 10 a tent, 11 boughs in leaf, 12 iced like a cake. Slots tiles Floor, Paper, Ceil, Trim, Wood."""
    mats(s, 4.5); z0, z1 = .9, 26.0; top = (7.1, 7.1, 7.1, 5.85, 14.7, 14.7)[i] if i < 6 else 7.1; Z = np.linspace(z0, z1, 7)
    if floor:
        quadz(s, [(-half(z0), 0, 0), (half(z0), 0, 0), (half(z1), 0, z1), (-half(z1), 0, z1)], 'tfloor', (0, 1, 0))
    for q in (-1, 1):
        w = lambda z, o=.25: q * (half(z) - o)
        for a, b in zip(Z, Z[1:]):
            quadz(s, [(w(a), 0, a), (w(b), 0, b), (w(b), top, b), (w(a), top, a)], 'tpaper2' if i == 6 and q > 0 else 'tpaper', (-q, 0, 0))
        s.rings([[(w(z, o), y, z) for o, y in ((.24, 0), (.42, 0), (.38, 1.15), (.50, 1.2), (.50, 1.32), (.24, 1.36))][::q] for z in (z0, z1)], 'twood', crease=20, cap0=False, cap1=False); s.rings([[(w(z, o), y, z) for o, y in ((.24, top - .55), (.55, top - .3), (.55, top - .1), (.24, top))][::q] for z in (z0, z1)], 'ttrim', crease=20, cap0=False, cap1=False)
        for z in Z[1:-1]:
            s.box((w(z, .42), top / 2, z), (.42, top, .62), 'ttrim', bevel=.02); s.box((w(z, .50), .35, z), (.60, .70, .84), 'ttrim', bevel=.02); s.box((w(z, .52), top - .8, z), (.64, .5, .86), 'ttrim', bevel=.02)
    ceil = lambda y: quadz(s, [(-half(z0), y, z0), (half(z0), y, z0), (half(z1), y, z1), (-half(z1), y, z1)], 'tceil', (0, -1, 0))
    if i in (0, 4, 5, 6):
        ceil(top); [s.box((0, top - .32, z), (2 * half(z) - .5, .5, .46), 'twood', bevel=.03) for z in Z[1:-1]]; [s.box((x, top - .14, (z0 + z1) / 2), (.24, .26, z1 - z0), 'twood', bevel=.02) for x in (-9, -4.5, 0, 4.5, 9)]
        [s.tube(bend([(q * (half(z) - .6), top - 2.2, z), (q * (half(z) - 1.4), top - 1.1, z), (q * (half(z) - 2.8), top - .55, z)], 3), .16, 'twood', n=4) for q in (-1, 1) for z in Z[1:-1]]
        if i == 4:
            g = lambda z: half(z) - 3.6             # the walk above: along both sides, across both ends (its balustrades come with the floor, which knows where the stairs are)
            for q in (-1, 1):
                s.rings([[(q * (half(z) - o), y, z) for o, y in ((.2, 7.1), (3.6, 7.1), (3.6, 7.5), (.2, 7.5))][::q] for z in (z0, z1)], 'twood', crease=20); [s.tube(bend([(q * (half(z) - .6), 5.4, z), (q * (half(z) - 1.6), 6.4, z), (q * (half(z) - 3.2), 7.1, z)], 3), .18, 'twood', n=4) for z in Z[1:-1]]
            for za, zb in ((z0, 3.2), (23.0, z1)):
                s.rings([[(q * g(z), y, z) for z, y in ((za, 7.1), (zb, 7.1), (zb, 7.5), (za, 7.5))] for q in (-1, 1)], 'twood', crease=20)
                for q in (-1, 1):
                    quadz(s, [(q * g(za), 7.505, za), (q * g(zb), 7.505, zb), (-q * g(zb), 7.505, zb), (-q * g(za), 7.505, za)], 'tdeck', (0, 1, 0)) if q > 0 else None
            [quadz(s, [(q * (half(z0) - .25), 7.508, z0), (q * (half(z1) - .25), 7.508, z1), (q * g(z1), 7.508, z1), (q * g(z0), 7.508, z0)], 'tdeck', (0, 1, 0)) for q in (-1, 1)]
    elif i == 1:
        X = np.linspace(-1, 1, 9); y = lambda u: top - 2.1 * abs(u) ** 2.4
        for a, b in zip(Z, Z[1:]):
            for u, v in zip(X, X[1:]):
                quadz(s, [(u * (half(a) - .3), y(u) + .02, a), (v * (half(a) - .3), y(v) + .02, a), (v * (half(b) - .3), y(v) + .02, b), (u * (half(b) - .3), y(u) + .02, b)], 'tceil', (0, -1, 0))
        [s.tube([(u * (half(z) - .4), y(u) - .06, z) for u in X], .20, 'ttrim', n=4) for z in Z[1:-1]]; [s.tube([(u * (half(lerp(a, b, (u + 1) / 2 if g > 0 else (1 - u) / 2)) - .4), y(u) - .04, lerp(a, b, (u + 1) / 2 if g > 0 else (1 - u) / 2)) for u in X], .12, 'ttrim', n=4) for a, b in zip(Z[1:-1], Z[2:-1]) for g in (-1, 1)]
    elif i == 7:                        # the market: awnings slung from beam to beam, every other one left out for the lamps
        ceil(top); [s.box((0, top - .30, z), (2 * half(z) - .5, .46, .34), 'twood', bevel=.03) for z in Z[1:-1]]
        for n, (a, b) in enumerate(zip(Z, Z[1:])):
            if n % 2 == 0:
                a, b = a + .06, b - .06; m = 4 if n else 3; U = np.linspace(-1, 1, 6 * m + 1); V = (0, .5, 1); y = lambda u, v: top - .50 - .85 * abs(math.sin(math.pi * m * (u + 1) / 2)) ** .8 - .16 * math.sin(math.pi * v); P = lambda u, v: (u * (half(lerp(a, b, v)) - .75), y(u, v), lerp(a, b, v))
                [quadz(s, [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)], 'tcloth', (0, -1, 0)) for u0, u1 in zip(U, U[1:]) for v0, v1 in zip(V, V[1:])]
                for v, d in ((0, -1), (1, 1)):          # a valance along each side of it, cut in points
                    for u0, u1 in zip(U, U[1:]):
                        p, q = np.array(P(u0, v)), np.array(P(u1, v)); quadz(s, [p, q, (p + q) / 2 - [0, .26, 0]], 'tcloth', (0, 0, d)); quadz(s, [p, q, (p + q) / 2 - [0, .26, 0]], 'tcloth', (0, 0, -d))
                [s.blob(np.array(P(u, v)) + [0, .02, 0], .10, 'gold', n=6, k=3) for u in np.linspace(-1, 1, m + 1) for v in (0, 1)]
    elif i == 8:                        # the inn: hammer beams, an arch between them, a turned drop from the middle of each
        ceil(top); [s.box((x, top - .13, (z0 + z1) / 2), (.22, .24, z1 - z0), 'twood', bevel=.02) for x in (-10.4, -7.2, -3.7, 0, 3.7, 7.2, 10.4)]
        for n, z in enumerate(Z[1:-1]):
            w = half(z) - .4; s.box((0, top - .36, z), (2 * w, .40, .42), 'twood', bevel=.03)
            for q in (-1, 1) if n < 4 else ():
                x = w - 3.3; s.box((q * (w - 1.7), 4.62, z), (3.4, .36, .38), 'twood', bevel=.03); s.box((q * x, (4.8 + top) / 2 - .25, z), (.30, top - 4.8 - .5, .34), 'twood', bevel=.02); s.blob((q * (w - 3.42), 4.62, z), (.24, .30, .27), 'gold', n=7, k=5); s.tube(bend([(q * w, 2.9, z), (q * (w - .5), 3.9, z), (q * (w - 2.4), 4.5, z)], 4), .17, 'twood', n=4)
                s.tube(bend([(q * (x - .1), 4.9, z), (q * (x - .9), 5.9, z), (q * (x - 2.6), 6.55, z), (q * .2, 6.72, z)], 5), .15, 'twood', n=4); s.tube(bend([(q * (w - .1), 4.8, z), (q * (w - 1.4), 5.6, z), (q * (w - 2.0), top - .5, z)], 3), .12, 'twood', n=4)
            with s.at((0, 0, z)):
                s.lathe([(0, top - 1.35), (.10, top - 1.27), (.17, top - 1.10), (.08, top - .92), (.20, top - .74), (.24, top - .55)], 'gold' if n % 2 else 'twood', n=8)
    elif i == 9:                        # the studio: a ceiling of glass, lit from behind the way the north sky would
        s.paint('daylight', 'glow', C(1, .97, .88), hot=C(1, 1, .96), slot='Glass'); X = np.linspace(-9.2, 9.2, 6); W_ = np.linspace(3.2, 23.6, 6); y = top - .02
        quadz(s, [(-half(z0), y, z0), (half(z0), y, z0), (half(W_[0]), y, W_[0]), (-half(W_[0]), y, W_[0])], 'tceil', (0, -1, 0)); quadz(s, [(-half(W_[-1]), y, W_[-1]), (half(W_[-1]), y, W_[-1]), (half(z1), y, z1), (-half(z1), y, z1)], 'tceil', (0, -1, 0))
        for a, b in zip(W_, W_[1:]):
            [quadz(s, [(q * X[-1], y, a), (q * half(a), y, a), (q * half(b), y, b), (q * X[-1], y, b)], 'tceil', (0, -1, 0)) for q in (-1, 1)]
            for c, d in zip(X, X[1:]):
                quadz(s, [(c + .12, y + .30, a + .12), (d - .12, y + .30, a + .12), (d - .12, y + .30, b - .12), (c + .12, y + .30, b - .12)], 'daylight', (0, -1, 0)); [s.box(((c + d) / 2, y + .26, a + (b - a) * t), (d - c - .2, .06, .07), 'twood') for t in (1 / 3, 2 / 3)]; s.box(((c + d) / 2, y + .27, (a + b) / 2), (.07, .06, b - a - .2), 'twood')
        [s.box((x, y + .06, (W_[0] + W_[-1]) / 2), (.26, .50, W_[-1] - W_[0] + .26), 'twood', bevel=.02) for x in X]; [s.box((0, y + .04, z), (X[-1] - X[0] + .1, .42, .24), 'twood', bevel=.02) for z in W_]
    elif i == 10:                       # the sleepover: a tent, from a ring in the middle to the walls, sagging between its ropes
        c = 13.4; n = 18; hub, low = top - .06, top - 1.35; A = np.linspace(0, TAU, n + 1) + .1; T = (0, .30, .62, 1)
        E = lambda t: edge_of(np.array([math.cos(t), math.sin(t)]), c, z0, z1)
        def at(t, u, sag):
            e = E(t); r0 = np.array([.9 * math.cos(t), c + .9 * math.sin(t)]); p = r0 + (e - r0) * u; return (p[0], hub + (low - hub) * (u ** .72) - sag * .42 * (.25 + .75 * u) * (u > 0), p[1])
        for a, b in zip(A, A[1:]):
            m = (a + b) / 2
            for u0, u1 in zip(T, T[1:]):
                [quadz(s, [at(t0, u0, g0), at(t1, u0, g1), at(t1, u1, g1), at(t0, u1, g0)], 'tceil', (0, -1, 0)) for t0, t1, g0, g1 in ((a, m, 0, 1), (m, b, 1, 0))]
            s.tube([np.array(at(a, u, 0)) - [0, .02, 0] for u in T], .045, 'gold', n=4)
            p, q, e = np.array(at(a, 1, 0)), np.array(at(b, 1, 0)), np.array(at(m, 1, 1)); inn = np.array([-math.cos(m), 0, -math.sin(m)]); [quadz(s, [x + inn * .10, z + inn * .10, (x + z) / 2 + inn * .10 - [0, .46, 0]], 'tceil', inn) for x, z in ((p, e), (e, q))]
        for (a, b) in zip(A, A[1:]):                # (what shows over its edge)
            e, g = E(a), E(b); quadz(s, [(e[0], low - .5, e[1]), (g[0], low - .5, g[1]), (g[0], top, g[1]), (e[0], top, e[1])], 'tceil', (-math.cos((a + b) / 2), 0, -math.sin((a + b) / 2)))
        s.tube([(1.0 * math.cos(t), hub - .02, c + 1.0 * math.sin(t)) for t in np.linspace(0, TAU, 17)], .10, 'gold', n=5)
        with s.at((0, 0, c)):
            s.lathe([(0, hub - .55), (.14, hub - .45), (.22, hub - .25), (.95, hub - .02), (1.0, hub + .05)], 'gold', n=12)
    elif i == 11:                       # the green class: the pillars have come into leaf and met in the middle
        ceil(top); clumpy = lambda x, z, a, b, d=.5: s.rings([[(x + a * g * (1 + .12 * math.cos(3 * t + x)) * math.cos(t), top - d * e, z + b * g * (1 + .12 * math.cos(3 * t + x)) * math.sin(t)) for t in np.arange(9) * TAU / 9 + z] for g, e in ((1, 0), (.84, .55), (.40, 1))], 'tleaf', cap0=False)          # (up against the boards: only its underside's to be seen)
        for n, z in enumerate(Z[1:-1]):
            w = half(z) - .55; k = .5 * (-1) ** n
            for q in (-1, 1):
                P = bend([(q * (w + .1), 4.5, z), (q * (w - .5), 5.6, z), (q * (w - 2.6), 6.45, z + k * .5), (q * (w - 6.4), 6.72, z + k), (q * .3, 6.80, z + k * .6)], 7); s.tube(P, [(0, .30), (.4, .23), (1, .13)], 'tbark', n=6); s.tube(bend([(q * (w - .15), 5.2, z), (q * (w - .9), 5.9, z + 1.0), (q * (w - 1.6), 6.6, z + 1.9)], 4), [(0, .15), (1, .06)], 'tbark', n=5); s.tube(bend([(q * (w - .15), 5.2, z), (q * (w - .9), 5.9, z - 1.0), (q * (w - 1.6), 6.6, z - 1.9)], 4), [(0, .15), (1, .06)], 'tbark', n=5)
                for u, g in ((.34, 1), (.62, -1), (.86, 1)):
                    x, z1 = q * w * (1 - u), z + k * .75; p = np.array([x, 6.60 + .16 * u, z1]); s.tube(bend([p, p + [-q * .8, .08, g * .9], p + [-q * 1.3, .30, g * 1.8]], 3), [(0, .12), (1, .05)], 'tbark', n=5); clumpy(x - q * 1.1, z1 + g * 1.5, 1.7, 1.25, .62); clumpy(x + q * .5, z1 - g * .7, 1.25, 1.0, .48)
                clumpy(q * (w - 1.7), z + 1.7, 1.35, 1.1, .70); clumpy(q * (w - 1.7), z - 1.7, 1.2, 1.2, .60)
        for n, (a, b) in enumerate(zip(Z[1:-1], Z[2:-1])):          # (and a vine from each to the next, along the walls)
            for q in (-1, 1):
                V = [np.array([q * (half(lerp(a, b, u)) - .86), 5.35 - (.62 + .1 * (n % 2)) * math.sin(math.pi * u), lerp(a, b, u)]) for u in np.linspace(0, 1, 9)]; s.tube(V, .055, 'tbark', n=4); [s.blob(V[j] + [0, -.10, 0], (.24, .26, .30), 'tleaf', n=6, k=4) for j in (1, 3, 4, 6, 7)]
    elif i == 12:                       # the cake room: icing, run down the walls and set, a cherry wherever there's a corner for one
        s.paint('icing', 'plain', C(1, .97, .94), slot='Fabric', brush=.10); s.paint('cherry', 'plain', C(.86, .16, .22), brush=.12); ceil(top)
        for q in (-1, 1):
            for n, (a, b) in enumerate(zip(Z, Z[1:])):
                m = 7; U = np.linspace(a + (.34 if n else 0), b - (.34 if n < 5 else 0), 2 * m + 1); r = np.random.default_rng(n * 2 + (q > 0)); D = [.30 if k % 2 == 0 else r.uniform(.62, 1.5) for k in range(2 * m + 1)]; x = lambda z, o: q * (half(z) - o)
                for k in range(0, 2 * m, 2):        # one drip: a tongue of it, thicker at the end
                    zs = (U[k], (U[k] + U[k + 1]) / 2, U[k + 1], (U[k + 1] + U[k + 2]) / 2, U[k + 2]); d = D[k + 1]; Y_ = ((.30, .30), (.36, d * .82), (.40, d), (.36, d * .82), (.30, .30)); o = (.30, .44, .52, .44, .30)
                    F = [[(x(z, .24), top - .56, z), (x(z, g), top - .60, z), (x(z, g + .02), top - .56 - yb * .75, z), (x(z, .26), top - .56 - yb, z)] for z, (ya, yb), g in zip(zs, Y_, o)]
                    for f0, f1 in zip(F, F[1:]):
                        [quadz(s, [f0[j], f1[j], f1[j + 1], f0[j + 1]], 'icing', (-q, -.2 if j == 2 else 0, 0)) for j in (1, 2)]
            [s.blob((q * (half(z) - .85), top - .36, z), (.24, .24, .24), 'cherry', n=7, k=5) for z in Z[1:-1]]
        for n, z in enumerate(np.linspace(z0 + 2.4, z1 - 2.4, 6)):                # piped across the ceiling, rope by rope
            X = np.linspace(-half(z) + .6, half(z) - .6, 57); s.tube([(x, top - .06, z + .34 * math.sin(x * 1.5 + n * math.pi)) for x in X], .13, 'icing', n=4); [s.blob((x, top - .10, z - .34 * math.cos(math.pi * (k + n))), (.17, .13, .17), 'icing', n=6, k=3) for k, x in enumerate(np.arange(-5, 6) * math.pi / 1.5 + math.pi / 3)]
        for k, z in enumerate((5.2, 13.4, 21.6)):                   # a rosette for every lamp
            [s.rings([[(math.cos(t) * g * (1 + .10 * math.cos(6 * t)), top - h, z + math.sin(t) * g * (1 + .10 * math.cos(6 * t))) for t in np.linspace(0, TAU, 25)[:-1]] for g, h in ((1.35, .0), (1.25, .16), (.8, .20))], 'icing', crease=30, cap0=False)]; s.rings([[(math.cos(t) * g, top - h, z + math.sin(t) * g) for t in np.linspace(0, TAU, 13)[:-1]] for g, h in ((.62, .19), (.5, .32), (.1, .36))], 'icing', crease=30, cap0=False)
    elif i == 2:
        ceil(top); [s.box((0, top - .2, z), (2 * half(z) - .5, .36, .4), 'ttrim', bevel=.02) for z in np.linspace(z0 + 1.8, z1 - 1.8, 8)]; [s.box((x, top - .2, (z0 + z1) / 2), (.4, .36, z1 - z0 - 1), 'ttrim', bevel=.02) for x in np.linspace(-10.5, 10.5, 8)]; [boss(s, x, top, z, .40, 'gold', turn=.39 * ((k + j) % 2)) for k, x in enumerate(np.linspace(-9, 9, 7)) for j, z in enumerate(np.linspace(z0 + 3.4, z1 - 3.4, 7))]
    else:
        c = 13.4; A = np.linspace(0, TAU, 25); f = lambda q, y, a: (q * math.cos(a), y, c + q * math.sin(a)); D = [(10.4, top - .02), (8.8, top + .75), (5.6, top + 1.3), (.02, top + 1.52)]          # (it has to fit under the floor above)
        for (q0, y0), (q1, y1) in zip(D, D[1:]):
            for a, b in zip(A, A[1:]):
                quadz(s, [f(q0, y0, a), f(q0, y0, b), f(q1, y1, b), f(q1, y1, a)], 'tceil', (0, -1, 0))
        for a, b in zip(A, A[1:]):              # the flat round the dome
            m = (a + b) / 2; d = np.array([math.cos(m), math.sin(m)]); e = lambda t: edge_of(np.array([math.cos(t), math.sin(t)]), c, z0, z1); p, q = e(a), e(b); mid = []
            for x, z in ((half(z0), z0), (-half(z0), z0), (half(z1), z1), (-half(z1), z1)):          # (a corner of the room between the two)
                t = math.atan2(z - c, x) % TAU
                if a < t < b:
                    mid = [(x, top, z)]
            quadz(s, [(10.4 * math.cos(a), top, c + 10.4 * math.sin(a)), (10.4 * math.cos(b), top, c + 10.4 * math.sin(b)), (q[0], top, q[1])] + mid + [(p[0], top, p[1])], 'tceil', (0, -1, 0))
        s.tube([(10.4 * math.cos(a), top - .05, c + 10.4 * math.sin(a)) for a in A], .24, 'gold', n=4); [s.tube([(10.2 * math.cos(a), top + .05, c + 10.2 * math.sin(a)), (8.7 * math.cos(a), top + .70, c + 8.7 * math.sin(a)), (5.5 * math.cos(a), top + 1.22, c + 5.5 * math.sin(a)), (.3 * math.cos(a), top + 1.42, c + .3 * math.sin(a))], .11, 'gold', n=4) for a in A[:-1:3]]


def edge_of(d, c, z0, z1):
    """Where a ray from a room's middle meets its walls (plan)."""
    best = 1e9
    for t in ([(z0 - c) / d[1]] if d[1] < 0 else []) + ([(z1 - c) / d[1]] if d[1] > 0 else []):
        best = min(best, t)
    k = math.tan(math.radians(BAY / 2)); den = abs(d[0]) - k * d[1]
    if den > 1e-6:
        best = min(best, (R_ROOM + c) * k / den)
    return np.array([d[0] * best, c + d[1] * best])


# ------------------------------------------------------------------ the Headmaster's tower
@prop(F, 16, n=3, ground=None)
def KeepTower(s, i):
    """The great tower at north, stacked: 0 its foot (15 m: a drum 12 in radius out of the halls' roofs), 1 a storey of its shaft (12 m, waisted, balconies and tall windows), 2 the star clock's storey (14 m, faces to all four sides)."""
    mats(s, 6); N = 16; R = lambda P, m, c=40, **k: s.rings([s.ring((0, y, 0), q, q, N, phase=.5) for y, q in P], m, crease=c, **{**dict(cap0=False, cap1=False), **k})
    if i == 0:
        R([(-1, 13.4), (.6, 13.2), (3, 12.2), (13.4, 11.4)], 'twall'); R([(13.2, 11.4), (13.6, 12.5), (14.8, 12.5), (15.0, 11.2)], 'ttrim', 25)
        for k in range(8):
            with s.at((0, 0, 0), (0, 45 * k + 22.5, 0)):
                s.rings([[(a * w, y, 11.2 + b * d) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, w, d in ((-1, 1.2, 4.0), (6, 1.0, 2.8), (11, .8, 1.4), (13, .5, .4))], 'tstone', crease=20, cap0=False)
    elif i == 1:
        R([(0, 10.8), (6, 10.2), (12, 10.6)], 'twall'); R([(-.3, 10.9), (-.1, 11.4), (.4, 11.4), (.6, 10.8)], 'ttrim', 25)
    else:
        R([(0, 10.7), (1.5, 11.8), (12.4, 11.8), (13.2, 12.8), (14.0, 12.8)], 'twall', 25); R([(13.1, 12.9), (13.4, 13.4), (14.2, 13.4), (14.4, 12.6)], 'ttrim', 25)
    for k in range(8 if i < 2 else 4):
        with s.at((0, 0, 0), (0, (45 * k) if i < 2 else 90 * k, 0)):
            z = (11.7, 10.4, 11.86)[i]
            if i == 2:
                s.rings([[(q * math.cos(a), 7 + q * math.sin(a), zz) for a in np.linspace(0, TAU, 25)[:-1]] for zz, q in ((z - .5, 4.6), (z + .4, 4.7), (z + .5, 4.1))], 'gold', cap1='night', crease=20); [s.slab([((.62 if j % 2 == 0 else .26) * math.sin(j * TAU / 10), (.62 if j % 2 == 0 else .26) * math.cos(j * TAU / 10)) for j in range(10)], .14, 'gold' if h % 3 else 'lampg', c=(3.4 * math.sin(h * TAU / 12), 7 + 3.4 * math.cos(h * TAU / 12), z + .56)) for h in range(12)]
                s.tube([(0, 7, z + .7), (1.2, 9.2, z + .7)], [.24, .06], 'gold', n=4); s.tube([(0, 7, z + .66), (-2.9, 6.2, z + .66)], [.20, .04], 'gold', n=4); s.blob((0, 7, z + .7), .42, 'lampg', n=8, k=4); s.ringtube((0, 7, z + .56), 2.5, .06, 'gold', n=20, k=4)
            else:
                f, h, w = ((4.0, 6.0, 2.4), (2.6, 6.4, 1.9))[i]; quadz(s, [(x, y, z + (.02 if i else -.1 * (y - 4))) for x, y in arch_pts(0, w, f, h, 'point')], 'glass', (0, 0, 1)); s.tube([(x, y, z + (.08 if i else -.1 * (y - 4) + .06)) for x, y in arch_pts(0, w + .4, f, h + .2, 'point')], .24, 'ttrim', n=4); [s.tube([(-w / 2, f + h * u, z + .08), (w / 2, f + h * u, z + .08)], .08, 'darkt', n=4) for u in (.3, .6)]; s.tube([(0, f, z + .08), (0, f + h * .95, z + .08)], .08, 'darkt', n=4)
                if i == 1 and k % 2 == 0:
                    s.rings([[(2.2 * math.cos(a), y, z - .2 + 2.0 * math.sin(a)) for a in np.linspace(0, math.pi, 8)] for y in (1.7, 2.2)], 'ttrim', crease=20); s.spike((0, 1.8, z + .7), (0, -.4, z - .1), 1.3, 'ttrim', n=8, steps=2); s.tube([(2.1 * math.cos(a), 3.2, z - .2 + 1.9 * math.sin(a)) for a in np.linspace(.05, math.pi - .05, 8)], .08, 'gold', n=4); [s.tube([(2.1 * math.cos(a), 2.1, z - .2 + 1.9 * math.sin(a)), (2.1 * math.cos(a), 3.2, z - .2 + 1.9 * math.sin(a))], .05, 'gold', n=4) for a in np.linspace(.05, math.pi - .05, 9)]


@prop(F, 32, ground=None)
def KeepCrown(s):
    """Its crown, 40 m: a ring of eight small turrets, a tall bent hat of a roof with dormers alight, an armillary of gold rings round the tip."""
    mats(s, 7); N = 16; R = lambda P, m, c=45, **k: s.rings([s.ring((dx, y, dz), q, q, N, phase=.5) for y, q, dx, dz in P], m, crease=c, **{**dict(cap0=False, cap1=False), **k}); R([(-.2, 12.7, 0, 0), (1.8, 12.7, 0, 0), (1.8, 11.4, 0, 0), (.6, 11.3, 0, 0)], 'ttrim', 25)
    R([(.4, 11.6, 0, 0), (3, 9.8, 0, 0), (9, 7.6, 0, 0), (16, 5.2, .2, 0), (22, 3.2, .8, .1), (27, 1.7, 2.2, .3), (30.5, .8, 4.4, .6), (31.4, .25, 6.4, .9)], 'troof'); R([(4.2, 9.5, 0, 0), (4.4, 10.0, 0, 0), (5.8, 9.4, 0, 0), (6.0, 8.8, 0, 0)], 'gold', 25)
    for k in range(8):
        with s.at((0, 0, 0), (0, 45 * k, 0)):
            with s.at((0, .4, 11.6)):
                s.rings([s.ring((0, y, 0), q, q, 8) for y, q in ((-4, .4), (-1.5, 1.5), (3.4, 1.4), (3.6, 1.8))], 'twall', crease=40); s.rings([s.ring((0, y, 0), q, q, 8) for y, q in ((3.5, 2.0), (4.0, 1.5), (6.2, .7), (8.4, .05))], 'troof', cap0='dark', crease=40); quadz(s, [(-.3, .6, 1.47), (.3, .6, 1.47), (.3, 2.2, 1.45), (0, 2.8, 1.45), (-.3, 2.2, 1.45)], 'lampg', (0, 0, 1)); s.spike((0, 8.2, 0), (0, 9.8, 0), .12, 'gold', n=4, steps=1)
            if k % 2 == 0:
                with s.at((0, 9.6, 6.6)):
                    s.box((0, 1.3, 0), (2.4, 2.6, 2.6), 'twall', bevel=.02); quadz(s, [(-.8, .5, 1.33), (.8, .5, 1.33), (.8, 2.0, 1.33), (0, 2.7, 1.33), (-.8, 2.0, 1.33)], 'lampg', (0, 0, 1)); [s.rings([[(0, 4.4, z), (q * 1.8, 2.3, z), (q * 1.8, 2.05, z), (0, 4.1, z)] for z in (1.8, -2.6)], 'troof', crease=20) for q in (-1, 1)]
    s.gem((7.0, 31.0, 1.0), .7, 2.2, 'crystal', n=6); [s.ringtube((3.0, 27.4, .4), q, .16, 'gold', n=24, k=4, rot=r_) for q, r_ in ((5.4, (74, 0, 14)), (4.7, (30, 40, 0)), (6.2, (96, 0, -24)))]


@prop(F, 16, ground=-999)
def Causeway(s):
    """The last few metres to a tunnel's mouth at north: paving from r 133 to 138.6, nine wide, on a spur of rock."""
    mats(s, 4); quadz(s, [(-4.8, HALL + .01, 133.2), (4.8, HALL + .01, 133.2), (4.8, HALL + .01, 138.6), (-4.8, HALL + .01, 138.6)], 'tpave', (0, 1, 0))
    for q in (-1, 1):
        quadz(s, [(q * 4.8, HALL, 133.2), (q * 4.8, HALL, 138.6), (q * 6.4, -8, 139.4), (q * 6.4, -8, 133.2)], 'trock', (q, 0, 0)); s.box((q * 4.8, HALL + .5, 135.8), (.7, 1.1, 5.4), 'tstone', bevel=.03); s.box((q * 4.8, HALL + 1.12, 135.8), (.95, .2, 5.6), 'ttrim', bevel=.03)


SEATS_SEA = (-18.2, -10.4, -3.0, 4.6, 11.6, 19.2)          # the benches along it, degrees from its middle


@prop(F, 64, ground=-999)
def SeaWall(s):
    """An eighth of the parapet's lamps and seats along the sea walk (r 131 to 134, 45 degrees round north): seahorses cast in iron on scalloped stone feet, a lantern hung from each one's nose; stone benches between them, a brass spyglass."""
    mats(s, 6)
    for b in (-19.6, -12, -4.5, 3.4, 11.4, 18):          # (clear of the ways to the dorm houses)
        with s.at(pt(133.8, b, HALL + 1.1), (0, b, 0)):
            s.rings([[(r * (1 if k % 2 else sc) * math.sin(k * TAU / 12), y, r * (1 if k % 2 else sc) * math.cos(k * TAU / 12)) for k in range(12)] for y, r, sc in ((0, .66, .86), (.16, .66, .86), (.26, .48, .88), (.56, .30, .94), (.74, .34, 1.0), (.84, .50, 1.0), (.96, .50, 1.0))], 'ttrim', cap0=False, crease=24)
            P = bend([(0, 1.12, -.10), (0, 1.00, .10), (0, 1.16, .26), (0, 1.44, .18), (0, 1.82, -.06), (0, 2.22, .02), (0, 2.56, .12), (0, 2.80, .02), (0, 2.80, -.20), (0, 2.68, -.42)], 14); s.tube(P, [.03, .05, .065, .08, .10, .135, .165, .17, .155, .13, .115, .12, .105, .055, .035], 'iron', n=6, crease=40)
            s.slab([(0, -.34), (.20, -.20), (.26, .02), (.18, .24), (0, .34)], .04, 'gold', c=(0, 1.98, .06), rot=(0, -90, 0), crease=20); [s.spike((0, 2.84 - .07 * j, .06 + .08 * j), (0, 3.04 - .10 * j, .12 + .13 * j), .045, 'gold', n=4, steps=1) for j in range(3)]; [s.blob((q * .095, 2.80, -.06), (.03, .035, .035), 'lampg', n=6, k=3) for q in (-1, 1)]; [s.tube([(q * r_, y, z) for q in (-1, 0, 1)], .022, 'gold', n=3) for y, z, r_ in ((1.62, -.10, .13), (1.80, -.20, .14), (1.98, -.19, .13))]
            s.tube([(0, 2.67, -.41), (0, 2.52, -.44)], .014, 'gold', n=3); s.rings([s.ring((0, y, -.44), r, r, 6) for y, r in ((2.54, .04), (2.44, .21), (2.38, .21))], 'gold', cap0=False, crease=24); s.rings([s.ring((0, y, -.44), r, r, 6) for y, r in ((2.38, .15), (2.18, .20), (1.96, .13))], 'lampg', cap0=False, crease=30); s.rings([s.ring((0, y, -.44), r, r, 6) for y, r in ((1.98, .17), (1.92, .18), (1.82, .04))], 'gold', cap0='gold', crease=24)
    for b in SEATS_SEA:
        with s.at(pt(132.3, b, HALL), (0, b, 0)):
            s.rings([[(x, y + .05 * (x / 1.7) ** 2, z) for y, z in ((.34, -.40), (.34, .40), (.44, .46), (.52, .42), (.54, .30), (.52, 0), (.54, -.30), (.52, -.42), (.44, -.46))] for x in (-1.70, -.85, 0, .85, 1.70)], 'ttrim', crease=30); [s.tube([(q * 1.74, .56, -.43), (q * 1.74, .56, .43)], .10, 'ttrim', n=7) for q in (-1, 1)]
            for q in (-1, 1): s.rings([[(q * 1.2 + a * w, y, c * d) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((0, .24, .40), (.08, .24, .40), (.18, .13, .26), (.28, .16, .30), (.36, .26, .40))], 'tstone', cap0=False, crease=22)
    with s.at(pt(132.2, 1.4, HALL), (0, 1.4, 0)):
        [s.tube([(0, 1.1, 0), (.45 * math.cos(a), 0, .45 * math.sin(a))], .05, 'dark', n=4) for a in (0, 2.1, 4.2)]; s.tube([(0, 1.25, -.5), (0, 1.45, .1), (0, 1.62, .6)], [.09, .12, .15], 'brass', n=8, cap1='glass')
