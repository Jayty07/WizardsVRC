"""Starfall Castle out of doors: nothing left bare between the gardens' big things, along the walks, on the roofs or by the sea, and what goes on in the air."""
import math

import numpy as np

import lay_starfall as ls
from fill import Space
from floors import inside
from lay_starfall_rooms import GOLD, Room, _things, corner, table
from props_starfall import CANOPY, COMMONS, DORMS, GALLERY, GARDEN, GROTTO, H, HALL, NEST, UPPER, avenue, ground, half, off, pt

PETALS = ('#ff9ac8', '#ffd070', '#c9a0ff', '#ffffff', '#ff8a70', '#8fd0ff'); GREENS = ('#6fc04a', '#86d058', '#58a84c')


class _Ground:
    ramps = ()

    def __init__(self, y):
        self.y = y


class Plot(Room):
    """A piece of ground to put things down on: a frame, and how high the ground is in it."""
    def __init__(self, L, name, at, yaw, y, c='#c84a72'):
        self.L, self.name, self.at, self.yaw, self.F, self.c, self.base = L, name, at, yaw, _Ground(y), c, 0; L.group = name

    def here(self):
        return self.L.at(self.at, self.yaw)

    def y(self, x, z, up=None):
        h = up if up is not None else self.F.y(x, z); return 0.0 if h is None else h

    def fill(self, T, lo, hi, gap=1.6, ways=(), most=60, seed=0, wall=None, step=.6, meadow=0):
        self.L.group = self.name
        with self.here():
            S = Space(self.L, self.F.y, lo, hi, wall=wall, step=step)
        for q in ways:
            S.way(*q)
        c0 = {k: seed for k in T}

        def put(x, z, want, k):
            if not T.get(want):
                return 0
            r = T[want][c0[want] % len(T[want])](x, z, None, k + seed); c0[want] += 1; return r
        n = S.run(put, gap, most, seed)
        if meadow:                                                      # and the grass itself, long between everything
            clear = np.array([S.clear(x, z) for x, z in S.P]) > .5; done = []
            for j in np.argsort(-S.D):
                x, z = S.P[j]
                if clear[j] and S.D[j] > .45 and all((x - a) ** 2 + (z - b) ** 2 > meadow ** 2 for a, b in done) and ground_is(self, x, z):
                    done.append((x, z)); m = len(done) + seed; self.put('Meadow%d' % (m % 4), x, z, m * 77, scale=1.0 + .15 * (m % 3), Tuft=('#86c85a', '#9ad868', '#74b850')[m % 3], Petal=PETALS[m % 6])
        return n


def ground_is(R, x, z):
    """Is it grass there?"""
    for dx, dz in ((0, 0), (1.3, 0), (-1.3, 0), (0, 1.3), (0, -1.3)):
        with R.here():
            p = R.L.world((x + dx, 0, z + dz))
        g = ground(math.degrees(math.atan2(p[0], p[2])) % 360, math.hypot(p[0], p[2]))
        if g is None or g[1] != 'grass':
            return False
    return True


def _green(R, c='#c84a72', flavour='lawn'):
    """What grows and gets left about on grass, by how much room there is."""
    L = R.L; leaf = lambda k: GREENS[k % 3]; pet = lambda k: PETALS[k % 6]; plant = lambda m, x, z, k, s=1.0, **q: R.put('Green/' + m, x, z, k * 53, scale=s, **{**dict(Leaf=leaf(k), Petal=pet(k), Tuft='#8ed05a', Rock='#b8a8b0', Cap=('#e8604c', '#b06ad0', '#e8a04c')[k % 3], Pot='#d88a5c'), **q})

    def tree(x, z, up, k):
        with R.here():
            ls.tree_at(L, R.p(x, z), k % 5, .85 + .12 * (k % 3), ('LeafPink', 'LeafGreen', 'LeafLilac', 'LeafGold', 'LeafGreen')[k % 5])
        for j in range(3):
            p = pt(1.35, j * 120 + k * 35); plant(('Flowers0', 'Shrooms0', 'Tuft1', 'Flowers1', 'BushBloom0')[(j + k) % 5], x + p[0], z + p[2], k + j, .8)
        return 1.9

    def rest(x, z, up, k):                                              # a tree to sit under
        r = tree(x, z, up, k)
        for j in range(3):
            p = pt(2.1, j * 120 + 60 + k * 35); R.put('Room/LogSeat', x + p[0], z + p[2], j * 120 + k * 35, sit=.45)
        R.put('Heap%d' % ((0, 5, 2, 3)[k % 4]), x + pt(2.0, k * 35)[0], z + pt(2.0, k * 35)[2], k * 20, Paint=c, Glow=GOLD, scale=.9); return 2.4

    def grove(x, z, up, k):                                             # toadstools
        R.put('Castle/GiantShroom%d' % (k % 2), x, z, k * 50, scale=.62, Cap=('#e8604c', '#b06ad0', '#e8a04c')[k % 3]); [R.put('GlowCaps%d' % (j % 2), x + pt(1.5, j * 72 + k * 20)[0], z + pt(1.5, j * 72 + k * 20)[2], j * 50, scale=1.2, Glow=('#a8ffb0*0.9', '#8fe0ff*0.9', '#ff9ae0*0.9')[(j + k) % 3]) for j in range(5)]; None; return 2.1

    def bed(x, z, up, k):
        R.put('Castle/FlowerBed%d' % (k % 2), x, z, k * 40, scale=1.15, Leaf=leaf(k), Petal=pet(k), Tuft='#8ed05a', Stone='Stone'); return 1.45

    def picnic(x, z, up, k):
        R.put('Picnic%d' % (k % 2), x, z, k * 40, scale=1.0, Cloth='Rug', Paint=pet(k)); [R.put('FloorCushion%d' % j, x + pt(1.5, j * 180 + k * 30)[0], z + pt(1.5, j * 180 + k * 30)[2], j * 90, scale=.9, Paint=pet(k + j), Cloth='#ffe8c8') for j in (0, 1)]; R.mark('seat', x + .8, z, k * 40, h=.12); return 2.0

    def bench(x, z, up, k):
        a = math.degrees(math.atan2(-x, 14 - z)) if flavour == 'lawn' else 180; R.put('Room/GardenBench', x, z, a, scale=1.3, sit=.55, Paint=(c, '#5a6ad0', '#3a9a92')[k % 3]); p = pt(1.25, a + 90); plant('PotFlowers%d' % (k % 2), x + p[0], z + p[2], k, 1.1); p = pt(1.2, a - 90); R.put('Street/GlobeLamp', x + p[0], z + p[2], 0, scale=1.05, Globe='#ffe0a0*0.9'); return 1.5

    def pots_(x, z, up, k):
        R.put('Castle/Planter', x, z, k * 30, scale=1.0, solid=.8, Leaf=leaf(k), Petal=pet(k), Tuft='#8ed05a'); plant('PotTopiary%d' % (k % 2), x + .95, z + .5, k, 1.0, Pot=('#8a5cf0', '#c84a72')[k % 2]); return 1.2

    def cart(x, z, up, k):
        R.put('Street/Cart' if k % 2 else 'Street/HayLoad', x, z, k * 40, scale=1.0, solid=.7); plant('Sunflowers0', x + 1.4, z + .6, k, 1.0); return 1.7

    def line(x, z, up, k):
        R.put('Laundry', x, z, 90 * (k % 2) + 20); R.put('Street/Basket%d' % (k % 5), x + .6, z + .8, k * 40, scale=1.2, Pot='#e8a04c'); return 1.9

    def one(m, r, s=1.0, **kw):
        return lambda x, z, up, k: (R.put(m, x, z, k * 53, scale=s * (1 + .12 * (k % 3)), **{**dict(Leaf=leaf(k), Petal=pet(k), Tuft='#8ed05a', Rock='#b8a8b0', Cap=('#e8604c', '#b06ad0', '#e8a04c')[k % 3], Pot='#d88a5c', Paint=pet(k), Glow=GOLD), **kw}), r)[1]
    heap = lambda x, z, up, k: (R.put('Heap%d' % ((0, 5, 3, 6, 9, 2)[k % 6]), x, z, k * 60, Paint=pet(k), Glow=GOLD), .7)[1]
    T = {2.6: [rest, picnic, rest, grove, rest, line], 1.9: [tree, bed, grove, tree, cart, bed, picnic], 1.3: [bench, one('Green/BushBloom0', .95), pots_, one('Green/HedgeMound0', 1.0), one('Land/Stump', .7, 1.0), one('StoneStack', .5, 1.1), one('Green/BushBloom1', .95), one('Topiary0', .8, .8), one('Street/Birdbath', .6, 1.1), one('DancePlant1', .5, 1.2), one('Topiary2', .8, .8), one('Street/Skep', .5, 1.1)], .8: [one('Green/Flowers0', .7, 1.1), one('Green/BoulderMossy0', .7), one('Green/Sunflowers1', .6, 1.1), heap, one('Green/Shrooms1', .5, 1.3), one('Green/Flowers2', .7, 1.1), one('Land/Fern0', .6, 1.1, Leaf='LeafGreen'), one('Green/FairyRing', .8, .55), one('Green/Flowers1', .7, 1.1), one('Green/Boulder1', .6)], .5: [one('Green/Tuft1', .4, 1.2), one('GlowCaps0', .4, 1.1, Glow='#a8ffb0*0.9'), one('Green/Tuft2', .4, 1.2), one('GlowCaps1', .4, 1.1, Glow='#ff9ae0*0.9')]}
    return T


def _walkway(R, c, k0=0, plants=True, sea=False):
    """What collects along a covered walk: chairs and tables, trunks, plants, somebody's hobby."""
    T = _things(R, c, ('inn', 'study', 'cafe', 'art', 'play', 'shop', 'music')[k0 % 7]); pet = lambda k: PETALS[k % 6]

    def one(m, r, s=1.0, **kw):
        return lambda x, z, up, k: (R.put(m, x, z, k * 53, scale=s, **{**dict(Leaf=GREENS[k % 3], Petal=pet(k), Tuft='#8ed05a', Pot=('#8a5cf0', '#c84a72', '#3a9a92')[k % 3], Paint=pet(k), Glow=GOLD, Globe='#ffe0a0*0.9'), **kw}), r)[1]
    stalls = lambda x, z, up, k: (R.put('Street/Barrel', x, z, 0), R.put('Street/Crate%d' % (k % 2), x + .85, z + .1, k * 20), R.put('Street/Basket%d' % (k % 5), x + .85, z + .1, k * 40, .92, scale=.9, Pot='#e8a04c'), 1.0)[3]
    T = {k: list(v) for k, v in T.items()}; T[2.6] = T[2.6] + T[1.9]; T[1.9] = T[1.9] + T[1.3][:2]; T[1.3] = T[1.3] + [stalls, one('Castle/Planter', .75), one('Green/PotTopiary0', .5, 1.4), one('PetPerch0', .6, 1.1), one('Green/PotBush0', .5, 1.3)]; T[.8] = T[.8] + [one('Green/PotFlowers0', .45, 1.2), one('Green/PotShrooms', .45, 1.2, Cap='#e8604c'), one('Green/PotFlowers1', .45, 1.2)]
    return T


GATE_THINGS = {     # what gives away where a gatehouse's tunnel comes out
    180: ('#ffb050', [('Green/Sunflowers0', 1.3), ('Green/Sunflowers1', 1.3), ('Green/PotFlowers0', 1.4), ('Castle/FlowerBed0', .8), ('Green/BushBloom0', 1.0)]),
    270: ('#c84a30', [('Room/PostLantern', 1.0), ('Room/PostLantern', 1.1), ('Street/BarrelGlow', 1.0), ('Starfall/LampTall', 1.0), ('Street/Candles0', 1.6)]),
    90: ('#3a7ac0', [('Street/RopeCoil', 1.2), ('Street/Barrel', 1.0), ('Street/NetFloats', 1.1), ('Street/Floats', 1.2), ('Street/Crate0', 1.0), ('Green/Driftwood', 1.1)]),
    135: ('#e8542c', [('Street/Jar0', 1.4), ('Street/Jar1', 1.4), ('Street/Brazier', 1.0), ('Street/CoalHeap0', .7), ('Starfall/Kiln', .85), ('Street/Jar2', 1.5)]),
    225: ('#5cb85c', [('Green/Shrooms0', 1.6), ('Green/Roots0', 1.0), ('Starfall/GlowCaps0', 1.6), ('Land/Stump', 1.0), ('Green/BoulderMossy0', 1.0), ('Green/Shrooms2', 1.5)]),
    315: ('#8a7ac8', [('Street/Headstone0', 1.2), ('Street/Candles1', 1.6), ('Street/Headstone1', 1.2), ('Room/Bust', 1.1), ('Street/Candles0', 1.6), ('Room/BeastSkull', .7)])}


def gatehouses(L):
    """The six vaulted ways through to the tunnels: each dressed as the place it leads to."""
    for b, (c, kinds) in GATE_THINGS.items():
        i = round(b / 15); R = Plot(L, 'Gate%03d' % b, pt(90, b, HALL), b, lambda x, z: 0.0, c); g = dict(Glow='#ffd070*1', Paint=c, Leaf='#6fc04a', Petal='#ffd070', Tuft='#8ed05a', Pot=c, Cap='#e8604c', Flame='#ffb050*1', Rock='#b8a8b0', Globe='#ffe0a0*1')
        for q in (-1, 1):
            for k, z in enumerate((2.6, 5.4, 8.2, 11.0, 13.8, 16.6, 19.4, 22.2)):
                x = q * 3.75
                if k % 3 == (q > 0):
                    R.put('Room/GardenBench', x + q * .1, z, -q * 90, scale=1.25, sit=.55, Paint=c)
                else:
                    m, s = kinds[(k * 2 + (q > 0)) % len(kinds)]; R.put(m, x, z, k * 50 if 'Lantern' not in m else -q * 90, scale=s, **{**g, **(dict(Stone='Stone') if 'FlowerBed' in m else {}), **(dict(Cloth='#ffe0b0') if 'LampTall' in m else {})}); m2, s2 = kinds[(k * 3 + 1 + (q > 0)) % len(kinds)]; R.put(m2, x - q * .1, z + 1.25, k * 70, scale=s2 * .8, **{**g, **(dict(Stone='Stone') if 'FlowerBed' in m2 else {}), **(dict(Cloth='#ffe0b0') if 'LampTall' in m2 else {})})
            [R.put('WallBit%d' % ((k * 3 + (q > 0) * 5 + i) % 10), q * 4.42, z, -q * 90, 2.5, scale=.9, Crystal='#8fe0ff*0.6', **g) for k, z in enumerate((6.8, 12.4, 18.0))]
        R.put('Rug1', 0, 13.0, 90, .012, scale=(4.4, 1, .8), Cloth='Rug'); [R.float('Hang%d' % ((1, 0, 5, 2, 4, 3)[i // 3 % 6] if k % 2 else 1), 0, 6.1, z, k * 40, 'Sway', 1.0, **g) for k, z in enumerate((4.6, 10.0, 15.4, 20.8))]; R.moths(5, (-2.6, 2.6), (3, 24), (2.8, 4.4), seed=i); R.lamp(0, 4.2, 7, '#ffd090', 11, 1.3); R.lamp(0, 4.2, 19, '#ffd090', 11, 1.3); R.mark('sparks', 0, 24, 0, 2, r=2, colour=c)


def around(L):
    """Every walk that goes round: the promenade and the arcade behind it, the two galleries over it, the roof gardens, the path along the sea."""
    say = {}
    for i in range(24):
        kind = ls.BAYS[i]; c = (ls.SCHOOLS.get(kind) or ('#5a6ad0', '#c84a72', '#3a9a92', '#ffb050', '#8a5cf0')[i % 5]); w = lambda z: half(z) - .5
        # under the gallery: doors stay clear, the way along too
        R = Plot(L, 'Ring%02d' % i, pt(90, i * 15, HALL), i * 15, lambda x, z: 0.0 if abs(x) < half(z) - .2 else None, c); doors = [([(0, -8), (0, 0)], 3.0 if kind != 'Market' and kind != 'Cafe' else 3.4), ([(-13, -5.0), (13, -5.0)], 1.35)] + ([([(q * 7.5, -4), (q * 7.5, 0)], 1.6) for q in (-1, 1)] if kind in ('Market', 'Cafe') else [])
        n = R.fill(_walkway(R, c, i), (-12, -7.6), (12, -.5), 1.5, doors, 14, i, wall=lambda x, z: -.35 - z)
        # the promenade before it
        R = Plot(L, 'Prom%02d' % i, pt(90, i * 15, HALL), i * 15, lambda x, z: 0.0 if abs(x) < half(z) - .2 and -16.0 < z < -8.6 else None, c); ways = [([(-12, -12.2), (12, -12.2)], 1.7), ([(0, -16.4), (0, -8)], 3.8 if i % 3 == 0 else 1.8)]
        n2 = R.fill(_green(R, c, 'prom'), (-11, -16.0), (11, -8.7), 1.6, ways, 10, i * 3)
        say[i] = [n, n2]
        for lv in (1, 2):                                               # the galleries
            y0 = HALL + lv * H; R = Plot(L, 'Gallery%d%02d' % (lv, i), pt(90, i * 15, y0), i * 15, lambda x, z: 0.0 if abs(x) < half(z) - .2 else None, c); R.c = c; ways = [([(-13, -5.4), (13, -5.4)], 1.35), ([(0, -5.4), (0, 0)], 1.5)] + ([([(0, -8), (0, -5)], 1.8)] if i in ls.SPIRALS or any(b == i * 15 for b, _ in ls.sf.BRIDGES) or lv == 1 and i in (0, 12) else [])
            if lv == 1 and i in (0, 12):                                 # (the balconies over the grand stairs: arrival() and landing() furnish those)
                ways.append(([(0, -8), (0, 0)], (11.0, 6.0)[i > 0]))
            say[i].append(R.fill(_walkway(R, c, i * 2 + lv), (-12, -7.5), (12, -.5), 1.55, ways, 14, i * 5 + lv, wall=lambda x, z: min(-.35 - z, z + 7.75)))
            if lv == 2 or i not in (0, 12):
                R.put('Rug1', 0, -5.4, 0, .012, scale=(4.0, 1, .52), Cloth='Rug')
            with R.here():
                for q in (-1, 1):                                       # its wall, between the windows, and its ceiling
                    L.put('Starfall/WallBit%d' % ((i * 3 + lv * 2 + (q > 0)) % 10), (q * 11.0 if lv == 1 else q * 2.0, 2.4, -.02), 180, .9, Paint=c, Glow=GOLD, Crystal='#8fe0ff*0.6') if (i + lv) % 2 or q < 0 else None
                    L.put('Starfall/Hang%d' % ((i + lv * 3 + (q > 0) * 2) % 7), (q * 6.8, 6.7 if lv == 1 else 6.2, -4.2), i * 40, 1.05, loose=True, name='Sway', Paint=c, Glow=GOLD, Leaf='#6fc04a') if (i + lv + (q > 0)) % 2 else None
            R.moths(2, (-9, 9), (-6.6, -2.2), (2.7, 3.8), seed=i * 7 + lv)
        if i in ls.GARDENS:                                             # up on the roof
            R = Plot(L, 'Roof%02d' % i, pt(90, i * 15, UPPER), i * 15, lambda x, z: 0.0 if abs(x) < half(z) - .6 else None, c); T = _green(R, c, 'roof'); T[2.6] = [T[2.6][1], T[2.6][5], lambda x, z, up, k: (corner(R, x, z, 180, PETALS[k % 6], k * 3 + 1), 2.5)[1]]; T[1.9] = [T[1.9][1], T[1.9][2], lambda x, z, up, k: (table(R, x, z, PETALS[k % 6], k * 5 + 1, 3), 1.8)[1]]; T[1.3] = T[1.3][:3] + [lambda x, z, up, k: (R.put('VegBed%d' % (k % 2), x, z, 90 * (k % 2), solid=.9, Leaf='#6fc04a'), 1.35)[1], lambda x, z, up, k: (R.put('ScopeSmall', x, z, 0), .7)[1], lambda x, z, up, k: (R.put('PotBench', x, z, 180, solid=.9, Pot='#d88a5c', Leaf='#6fc04a'), 1.1)[1]] + T[1.3][7:]
            say[i].append(R.fill(T, (-15, .8), (15, 25.4), 1.9, [([(-15, 3.6), (15, 3.6)], 1.3), ([(0, 0), (0, 25)], .9)], 22, i * 7, wall=lambda x, z: min(25.6 - z, half(z) - .3 - abs(x)))); R.float('WaterCan', 5.6, 1.6, 9.0, 40 * i, 'Pour', 1.2, Paint=c); R.moths(3, (-11, 11), (5, 23), (2.2, 3.6), seed=i * 11)
    # along the sea, a stretch at a time
    for k in range(24):
        b = k * 15 + 7.5; R = Plot(L, 'Sea%02d' % k, pt(126, b, HALL), b, lambda x, z, b=b: (lambda r: 0.0 if 118.6 < r < 132.6 else None)(math.hypot(x, z + 126)), ('#5a6ad0', '#c84a72', '#3a9a92')[k % 3]); T = _green(R, R.c, 'sea'); T[2.6] = T[2.6] + [lambda x, z, up, n: (R.put('Street/Boat', x, z, n * 40, scale=1.0, solid=.6, Paint=PETALS[n % 6]), R.put('Street/RopeCoil', x + 1.7, z, 0), 2.3)[2]]; T[1.3] = T[1.3] + [lambda x, z, up, n: (R.put('ScopeSmall', x, z, 0, solid=.5), .8)[1], lambda x, z, up, n: (R.put('Heap9', x, z, n * 40, Glow=GOLD), .8)[1]]
        rel = lambda p, b=b: np.array(p)[[0, 2]] @ np.array([[math.cos(math.radians(b)), math.sin(math.radians(b))], [-math.sin(math.radians(b)), math.cos(math.radians(b))]]) + [0, -126]
        gates = [([rel(pt(118, g)), rel(pt(134, g))], 5.5) for g in ls.GATES if off(g, b) < 12]
        for i in (k, (k + 1) % 24):                                     # and to the dorm houses' doors
            if i in DORMS:
                gates += [([rel(pt(q, i * 15) + pt(x, i * 15 + 90)) for q in (125, 134)], w) for x, w in ((0, 3.4), (15.3, 1.7))]
        way = [np.array(pt(125, b + d)[[0, 2]]) @ np.array([[math.cos(math.radians(b)), math.sin(math.radians(b))], [-math.sin(math.radians(b)), math.cos(math.radians(b))]]) + [0, -126] for d in (-9, -4.5, 0, 4.5, 9)]; say['sea%d' % k] = R.fill(T, (-16.8, -8.4), (16.8, 7.0), 2.0, [(way, 1.7)] + gates, 30, k * 9, step=.7, meadow=3.4)
    return say


def lawns(L):
    """The eight gardens, between what was laid out by hand."""
    say = {}
    for k, b in enumerate((22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5)):
        m = [];

        def y(x, z, b=b):
            a = math.radians(b); wx, wz = 60 * math.sin(a) - x * math.cos(a) - z * math.sin(a), 60 * math.cos(a) + x * math.sin(a) - z * math.cos(a); r, q = math.hypot(wx, wz), math.degrees(math.atan2(wx, wz)); g = ground(q % 360, r); return 0.0 if g and 49.6 < r < 70.0 and avenue(q, r) > 4.6 else None
        from rooms_starfall import FLOORS
        MOUNDS = {0: [('Rockery', 0, 0, 0)], 1: [('Fort', 0, 1.2, 0)], 3: [('StandL', 0, 0, 0), ('StandR', 0, 0, 0)], 4: [('Landing', 9.6, 3.2, 0)], 5: [('RoseMound', 0, 0, 0)], 6: [('Row', 0, -6.9, 180)], 7: [('Hill', -10.6, -3.8, 0)]}
        R = Plot(L, 'Garden%d' % k, pt(60, b, GARDEN), b + 180, y, ('#3a9a92', '#e8604c', '#c84a30', '#5a6ad0', '#e0608e', '#e0608e', '#e8a030', '#5cb85c')[k]); ways = [([(0, 0)], 11.4)] if k in (2, 3) else []
        for name, x, z, a in MOUNDS.get(k, ()):
            F = FLOORS[name]; q = np.array(F.outline); s = -1 if a else 1; mid = q.mean(0); reach = np.linalg.norm(q - mid, axis=1).max(); ways.append(([(x + s * mid[0], z + s * mid[1])], reach + .7)) if not name.startswith('Stand') else None
            for p0, p1, w_, h0, h1 in F.ramps:
                ways.append(([(x + s * p0[0], z + s * p0[1]), (x + s * p1[0], z + s * p1[1])], w_ / 2 + .5)); d = (p0 - p1) / np.linalg.norm(p0 - p1) * 1.6; ways.append(([(x + s * p0[0], z + s * p0[1]), (x + s * (p0[0] + d[0]), z + s * (p0[1] + d[1]))], w_ / 2 + .3))
        if k == 1:
            ways.append(([(2.5, .7), (10.2, -.2)], 1.6))
        if k == 0:
            ways.append(([(2.7, -1.9), (-1.4, .4)], 1.4))
        say['garden%d' % k] = R.fill(_green(R, R.c), (-21, -10.4), (21, 10.6), 1.7, ways, 70, k * 13 + 2, meadow=3.0)
        R.moths(6, (-15, 15), (-8, 8), (1.8, 4.2), seed=k * 9, glow=('#ffd070*1', '#c0ff90*1', '#8fe0ff*1')[k % 3]); R.mark('fireflies', 0, 0, 0, 1.5, r=14)
    return say


def _swim(L, model, r, b, y, n, scale=1.0, **k):
    """Something going round the tree clockwise, a school of them."""
    [L.put('Starfall/' + model, pt(r + 1.4 * math.sin(j * 2.4), b + j * 360 / n, y + 1.6 * math.sin(j * 1.7)), b + j * 360 / n + 90, scale * (1 + .14 * (j % 3)), loose=True, name='Round', **k) for j in range(n)]


def aloft(L):
    """What goes on in the air."""
    L.group = 'Sky'
    for j in range(16):
        _r = 24 + 3.0 * (j % 3); a = j * 22.5; L.put('Starfall/SkyFish%d' % (j % 3), pt(_r, a, 23.5 + 2.6 * math.sin(j * 1.9)), a + 90, 1.5 + .5 * (j % 3), loose=True, name='Round', Glow='#ffe8b0*1')
    for j in range(9):
        a = j * 40 + 10; L.put('Starfall/SkyFish%d' % ((j + 1) % 3), pt(45, a, GARDEN + 1.8 + .8 * (j % 2)), a + 90, 1.0, loose=True, name='Round', Glow='#ffe8b0*1')
    [L.put('Starfall/StarSpiral', (0, y, 0), a, (s, 5.2, s), loose=True, name='Spin', Glow=c) for y, a, s, c in ((3.0, 0, 7.4, '#8fd0ff*0.9'), (3.4, 180, 7.0, '#ffb0e8*0.9'), (22, 90, 6.0, '#ffe090*0.9'))]; [L.put('Starfall/RuneRing%d' % k, (0, y, 0), 0, s, loose=True, name='Spin', Glow=c) for k, y, s, c in ((0, COMMONS + .05, 8.6, '#8fd0ff*0.8'), (2, 45.5, 15.0, '#ffe890*0.9'), (1, 41.0, 21.0, '#8fd0ff*0.8'), (0, 15.2, 13.0, '#ffb0e8*0.6'))]
    for k, (r, b, y, m, s) in enumerate(((96, 20, 58, 0, 8.0), (104, 66, 50, 1, 7.0), (88, 118, 46, 2, 6.4), (110, 152, 60, 0, 7.4), (98, 204, 44, 1, 6.6), (106, 250, 56, 2, 8.0), (90, 292, 48, 1, 7.2), (112, 334, 62, 0, 8.4), (150, 45, 40, 2, 11.0), (158, 210, 46, 0, 12.0), (152, 300, 34, 1, 11.0))):
        L.put('Starfall/Islet2%d' % m, pt(r, b, y), b * 3, s, loose=True, name='Drift', Leaf='#6fc04a', Petal=PETALS[k % 6], Glow='#ffd070*1'); [L.put('Starfall/Islet2%d' % ((m + j) % 3), pt(r + 6 * j - 9, b + 7 * j - 10, y - 5 + 3 * j), b, s * .38, loose=True, name='Drift', Leaf='#6fc04a', Petal=PETALS[(k + j) % 6], Glow='#ffd070*1') for j in (0, 2)]
    L.put('Starfall/SkyWhale', pt(76, 250, 52), 340, 1.0, loose=True, name='Whale', Glow='#ffe890*1')
    [L.put('Starfall/Constel%d' % (k % 5), pt(r, b, y), b, s, loose=True, name='Twinkle', Glow='#ffe890*1') for k, (r, b, y, s) in enumerate(((150, 10, 92, 14), (160, 70, 80, 13), (150, 130, 96, 14), (165, 190, 84, 15), (155, 262, 98, 14), (160, 318, 82, 13)))]; [L.put('Starfall/Comet', pt(r, b, y), b + 100, 2.4, loose=True, name='Comet', Glow='#c8e8ff*1') for r, b, y in ((130, 40, 84), (140, 170, 92), (120, 285, 88))]
    [L.put('Starfall/BookFlock', pt(r, b, y), b + 90, 1.5, loose=True, name='Round', ) for r, b, y in ((66, 334, 34), (58, 325, 29), (70, 345, 38), (50, 160, 27), (92, 80, 40))]
    [L.put('Starfall/Crane', pt((56, 64, 52)[k % 3], k * 24, (13, 18, 23)[k % 3]), k * 24 + 90, 1.8, loose=True, name='Round', Paint=PETALS[k % 6]) for k in range(15)]
    [L.put('Starfall/CandleRing', pt(r, b, y), b, 1.7, loose=True, name='Drift', Glow='#ffd890*1') for k, (r, b, y) in enumerate((r, b * 45 + d, y) for r, y, d in ((13, 9.6, 10), (21, 11.4, 32), (28, 9.0, 0)) for b in range(8))]
    [L.put('Starfall/Moth%d' % (k % 3), pt(18 + (k * 7) % 14, k * 47, COMMONS + 3.2 + (k * 5) % 7 * .55), k * 80, 1.4, loose=True, name='Flutter', Glow=('#ffd070*1', '#8fe0ff*1', '#ffb0e8*1')[k % 3]) for k in range(26)]; [L.put('Starfall/Moth%d' % (k % 3), pt(24 + (k * 11) % 20, k * 61, CANOPY + 3.4 + (k * 5) % 7 * .5), k * 80, 1.4, loose=True, name='Flutter', Glow='#ffd070*1') for k in range(20)]
    [L.put('Starfall/Kite%d' % (k % 3), pt(116, k * 45 + 22, HALL + 34 + 3 * (k % 3)), k * 45 + 200, 2.6, loose=True, name='Sway') for k in range(8)]; [L.put('Starfall/CarpetFly', pt(r, b, y), b + 90, 1.3, loose=True, name='Round', Cloth=c) for r, b, y, c in ((60, 100, 25, '#c84a72'), (54, 220, 30, '#3a9a92'), (68, 20, 27, '#8a5cf0'))]; [L.put('Starfall/BubbleW%d' % (k % 3), pt(60 + 5 * math.sin(k * 2), 22.5 + 6 * math.cos(k * 3), GARDEN + 2.2 + k * .8), k * 50, 1.6 + .3 * (k % 3), loose=True, name='Drift', Glow='#fff0a0*1') for k in range(10)]
    L.group = 'Canal'; [L.put('Starfall/PaperBoat', pt(43.4 + (k * 1.37) % 3.2, k * 13.8 + 3, ls.WATER + .02), k * 57, 1.15, loose=True, name='Float', Paint=PETALS[k % 6], Glow='#ffd070*1') for k in range(26)]
    L.group = 'Commons'; L.put('Starfall/StarFount', (0, COMMONS + 2.6, 0), 0, 1.5, loose=True, name='Spin', Glow='#c8e8ff*1'); [L.put('Starfall/BroomSweep', pt(r, b, COMMONS), a, 1.0, loose=True, name='Sweep') for r, b, a in ((20.4, 205, 30), (29.4, 40, 120), (22, 285, 200))]; [L.put('Starfall/PourPot', pt(23.7, a, COMMONS + 1.2), a, 1.2, loose=True, name='Pour', Paint=c) for a, c in ((118, '#c84a72'), (131, '#5a9ad0'), (147, '#ffd070'))]; [L.mark('sparks', pt(r, b, COMMONS + .5), 0, r=6, colour=c) for r, b, c in ((8, 0, '#8fd0ff'), (24, 90, '#ffd890'), (24, 270, '#ffb0e8'))]; L.mark('petals', (0, 24, 0), 0, r=36); L.mark('aurora', (0, 30, 0), 0, r=60)


ROOMS = {0: 'Hall of Mirrors', 1: 'The Observatory', 2: 'School of Fire', 3: 'The Lantern Theatre', 4: 'School of Ice', 5: 'School of Storm', 6: 'Dorms, Tidewatch Docks', 7: 'The Games Room', 8: 'School of Life', 9: 'Dorms, Kiln Street', 10: 'Market Hall', 11: 'The Bakery',
         12: 'Dorms, Sunpetal Gardens', 13: 'The Inn', 14: 'The Bazaar', 15: 'Dorms, Thornhollow Grove', 16: 'School of Balance', 17: 'The Music Room', 18: 'Dorms, Lantern Row', 19: 'School of Myth', 20: 'School of Death', 21: 'Dorms, the Hollow Keep', 22: 'The Library', 23: 'The Library'}
ABOVE = {7: 'The Studio', 10: 'The Den', 11: 'Seaglass and Starling', 12: 'The Common Room', 13: 'Moonrise and Rosewood', 14: 'The Sleepover', 17: 'The Sky Bar'}


def names(L):
    """Every way in has its name over it: on the arcade for the rooms at the foot of the stairs (and which street a passage goes to, past the dorms), over the doors on the gallery."""
    for i in range(24):
        # (on the arcade's middle arch; the grand stairs cover that at north and south, so there it's over the doorway itself)
        for lv, text, y, z in ((0, ROOMS.get(i), *{0: (6.55, -.30), 12: (5.45, -.55)}.get(i, (6.42, -8.20))), (1, ABOVE.get(i), 6.46 if i == 12 else 5.70, -.20 if i == 12 else -.34)):
            if text:
                k = 0 if len(text) < 15 else 1 if len(text) < 19 else 2; L.group = 'Ring%02d' % i
                with L.at(pt(90, i * 15, HALL + lv * H), i * 15):
                    L.put('Starfall/NameBoard%d' % k, (0, y, z), 0, 1.0 if len(text) < 24 else (1.06, 1, 1), Paint=(ls.SCHOOLS.get(ls.BAYS[i]) if lv == 0 else None) or '#4a44b8'); L.mark('sign', (0, y, z - .085), 0, text=text, size=.33 if len(text) < 22 else .30, bare=1)


def arrival(L):
    """Where people come in: the balcony over the north steps, under the keep, looking south over everything into the sun. The key desk (a room of your own) and
    the gatekeeper on the right, the settings on the left; the Headmaster's own door behind. (x to the right of whoever's arriving, z towards the steps.)"""
    R = Plot(L, 'Arrival', pt(86.4, 0, GALLERY), 180, lambda x, z: 0.0, '#5a6ad0'); R.put('Rug0', 0, 1.0, 0, .016, scale=1.8, Paint='#5a6ad0'); R.float('RuneRing0', 0, .06, 1.4, 0, 'Spin', 2.6, Glow='#8fc0ff*1'); R.mark('spawn', 0, 1.4, 0)
    R.put('KeyWall', 6.7, 3.0, 232, solid=True, Paint='#8a5cf0', Glow=GOLD); R.mark('desk', *_out(6.7, 3.0, 232, 0, .03), 232, 1.98, name='Keys'); R.mark('npc', 5.0, -.7, 292, key='Bramwell'); R.lamp(5.4, 2.9, 1.9, '#ffd8a0', 7, 1.3)
    R.put('SetStand', -6.0, 3.1, 128, solid=True, Paint='#3a9a92'); R.mark('settings', *_out(-6.0, 3.1, 128, 0, -.02), 128, 1.66); R.lamp(-5.0, 2.9, 2.2, '#ffd8a0', 6, 1.0)
    R.put('WayPost', 5.45, 9.0, 0, -1.28, solid=.5, Paint='#4a44b8', Glow=GOLD); R.mark('sign', 5.80, 8.825, 0, 1.34, text='A room of your own', size=.285, bare=1); R.mark('sign', 5.10, 8.825, 0, .74, text='Settings', size=.34, bare=1)
    for q in (-1, 1):
        R.put('Castle/Planter', q * 11.0, 2.9, 0, scale=1.1, solid=.8, Leaf='#6fc04a', Petal='#ff9ac8', Tuft='#8ed05a'); R.put('Room/GardenBench', q * 9.6, 3.7, 180, scale=1.35, sit=.55, Paint='#c84a72'); R.put('Room/FernUrn', q * 11.0, -2.8, 0, solid=.6, Leaf='#5cb85c')
    R.mark('pedestal', -4.3, .2, 0); R.moths(6, (-7, 7), (-2, 4), (2.6, 4.2), seed=200); R.float('Crane', 2.6, 4.2, 2.4, 20, 'Post', 1.2, Paint='#ffd070'); R.float('Crane', -3.4, 4.6, 1.0, -30, 'Post', 1.2, Paint='#ff9ac8'); R.mark('sparks', 0, 1.4, 0, .4, r=3, colour='#a0c8ff')


def _out(x, z, yaw, dx, dz):
    """A spot in front of something that stands turned."""
    p = pt(dz, yaw) + pt(dx, yaw + 90); return x + p[0], z + p[2]


def landing(L):
    """The balcony over the south steps, before the common room: beasts on watch, somewhere to sit."""
    R = Plot(L, 'Landing', pt(86.4, 180, GALLERY), 0, lambda x, z: 0.0, '#c84a72'); R.put('Rug0', 0, .6, 0, .016, scale=1.9, Paint='#c84a72'); R.float('RuneRing0', 0, .06, .6, 0, 'Spin', 3.0, Glow='#ffc0a0*1')
    for q in (-1, 1):
        R.put('Room/BeastStatue', q * 5.4, -1.6, 0, scale=1.15, solid=.9, Glow='#fff0a0*0.8'); R.put('Castle/Planter', q * 7.6, 2.6, 0, scale=1.1, solid=.8, Leaf='#6fc04a', Petal='#ff9ac8', Tuft='#8ed05a'); R.put('PlantTall%d' % (q > 0), q * 5.2, 3.0, 0, scale=1.15, solid=.4, Pot='#c84a72', Paint='#c84a72', Leaf='#6fc04a', Glow=GOLD); R.put('Room/GardenBench', q * 7.6, -2.0, 0, scale=1.35, sit=.55, Paint='#3a9a92')
    R.moths(6, (-7, 7), (-2, 4), (2.6, 4.2), seed=230); R.float('Crane', 2.6, 3.4, 2.4, 20, 'Post', 1.2, Paint='#ffd070'); R.float('Crane', -3.0, 4.0, 3.4, -30, 'Post', 1.2, Paint='#8fd0ff'); R.mark('sparks', 0, .6, 0, .4, r=3, colour='#ffd0a0')


def ring_way(r, w, a0=0, a1=360, n=36):
    return ([tuple(pt(r, a)[[0, 2]]) for a in np.linspace(a0, a1, n + 1)], w)


def spoke(b, r0, r1, w):
    return ([tuple(pt(r0, b)[[0, 2]]), tuple(pt(r1, b)[[0, 2]])], w)


def middle(L):
    """The commons round the tree, the grotto under it, the deck up in it."""
    say = {}
    R = Plot(L, 'Commons', (0, COMMONS, 0), 0, lambda x, z: (lambda r, b: 0.0 if 13.8 < r < 32.2 and ground(b, r) else None)(math.hypot(x, z), math.degrees(math.atan2(x, z)) % 360), '#c84a72'); T, U = _walkway(R, '#c84a72', 2), _green(R, '#5a6ad0', 'plaza')
    toad = lambda x, z, up, k: (R.put('TableSet2', x, z, k * 40, scale=.95, Paint=PETALS[k % 6], Cloth='#ffe8c8'), R.put('Litter%d' % (k % 12), x, z, k * 30, .66, scale=.7, Paint=PETALS[k % 6], Glow=GOLD), 1.25)[2]
    T = {2.6: [T[2.6][0], U[2.6][3]], 1.9: [toad, T[1.9][0], U[1.9][1], toad], 1.3: [T[1.3][1], U[1.3][2], toad, U[1.3][0], T[1.3][0], U[1.3][9]], .8: [T[.8][0], U[.8][0], U[.8][4], T[.8][2]], .5: U[.5] + T[.5][:2]}; ways = [ring_way(23.9, .95)] + [spoke(b, 33, 21, 2.4) for b in (0, 90, 180, 270)] + [spoke(b, 21, 26, 1.7) for b in (43, 223)] + [([tuple(pt(26, a)[[0, 2]]) for a in np.linspace(30, 60, 5)], 1.6), ([tuple(pt(26, a)[[0, 2]]) for a in np.linspace(210, 240, 5)], 1.6), spoke(135, 21, 23, 2.0), spoke(315, 16, 24, 2.2)]
    say['commons'] = R.fill(T, (-32.4, -32.4), (32.4, 32.4), 1.55, ways, 90, 3); R.moths(14, (-24, 24), (-24, 24), (2.4, 5.0), seed=300)

    R = Plot(L, 'Grotto', (0, GROTTO, 0), 0, lambda x, z: 0.0 if 14.6 < math.hypot(x, z) < 28.6 else None, '#6a5ad0'); CR = ('#8fd0ff*0.7', '#e0a0ff*0.7', '#a0ffd8*0.7'); GL = ('#8fe0ff*1', '#ff9ae0*1', '#a8ffb0*1', '#ffe080*1')
    one = lambda m, r, s=1.0, **kw: (lambda x, z, up, k: (R.put(m, x, z, k * 53, scale=s * (1 + .15 * (k % 3)), **{**dict(Crystal=CR[k % 3], Rock='#8a78b0', Glow=GL[k % 4], Cap=('#b06ad0', '#3ab0c0', '#e8604c')[k % 3], Paint=('#6ad0e0', '#e07ac0')[k % 2], Leaf='#4fa08a', Petal='#e0a0ff', Tuft='#5ab0a0'), **kw}), r)[1])
    nest = lambda x, z, up, k: ([R.put('FloorCushion%d' % ((j + k) % 3), x + pt(.7, j * 120 + k * 40)[0], z + pt(.7, j * 120 + k * 40)[2], j * 120, scale=1.1, Paint=('#6ad0e0', '#e07ac0', '#8a7ae0')[j], Cloth='#e8e0ff') for j in range(3)], R.mark('seat', x, z, k * 40, h=.28), R.put('GlowCaps%d' % (k % 2), x, z, 0, scale=.8, Glow=GL[k % 4]), 1.3)[3]
    pool = lambda x, z, up, k: (R.put('Rug0', x, z, 0, .012, scale=.9, Paint=('#3a5ab0', '#8a3a90')[k % 2]), R.put('Room/TeaTable', x, z, 0), R.put('Litter%d' % ((1, 11, 5, 6)[k % 4]), x, z, k * 40, .9, scale=.9, Paint='#6ad0e0', Glow=GL[k % 4]), [R.put('Room/TubChair', x + pt(1.4, a)[0], z + pt(1.4, a)[2], a + 180, sit=.52, Paint=('#6a5ad0', '#3a9a92')[k % 2]) for a in (20, 140, 260)], 1.9)[4]
    shroom = lambda x, z, up, k: (R.put('Castle/GiantShroom%d' % (k % 2), x, z, k * 40, scale=.55, Cap=('#b06ad0', '#3ab0c0', '#e07ac0')[k % 3]), [R.put('GlowCaps%d' % (j % 2), x + pt(1.4, j * 90 + k * 20)[0], z + pt(1.4, j * 90 + k * 20)[2], j * 50, scale=1.3, Glow=GL[(j + k) % 4]) for j in range(4)], 1.9)[2]
    T = {2.6: [pool, shroom], 1.9: [shroom, pool, nest], 1.3: [one('Castle/Crystal0', .9, 1.5), nest, one('Green/Crystals0', .9, 1.5), one('Sight/SpringRock0', 1.0, .8), one('Castle/Crystal1', .9, 1.4), one('PetHouse1', .7, 1.0)], .8: [one('Green/Shrooms2', .6, 1.6), one('GlowCaps0', .6, 1.6), one('Green/Stalagmites0', .7), one('Green/FairyRing', .8, .6), one('Heap1', .6)], .5: [one('GlowCaps1', .4, 1.1), one('Green/Shrooms0', .4, 1.2)]}
    say['grotto'] = R.fill(T, (-29, -29), (29, 29), 1.6, [ring_way(18.6, 1.0)] + [spoke(b, 18, 28, 1.8) for b in (52, 232)], 80, 4)
    with R.here():
        L.put('Starfall/FloorIsle', (0, -1.7, 0), 20, solid=True, Pave='CavePave', Rock='Cave'); [L.put('Starfall/FloorStone', pt(r, 135 + 6 * (-1) ** k, -1.72), k * 50, 1.0, solid=True, Pave='CavePave', Rock='Cave') for k, r in enumerate((5.4, 7.4, 9.4, 11.4, 13.2))]; [L.put('Starfall/FloorStone', pt(r, 315 + 6 * (-1) ** k, -1.72), k * 50, 1.0, solid=True, Pave='CavePave', Rock='Cave') for k, r in enumerate((5.4, 7.4, 9.4, 11.4, 13.2))]
        L.put('Castle/StarCrystal', (0, 3.2, 0), 30, 1.0, loose=True, name='Spin', Crystal='#8fe0ff*0.9'); L.put('Starfall/StarFount', (0, .75, 0), 0, .9, loose=True, name='Spin', Glow='#a0f0ff*1'); [L.put('Castle/Crystal%d' % (k % 2), pt(3.2, a, .15), a, .9, Crystal=CR[k % 3]) for k, a in enumerate((60, 100, 200, 250, 300))]; [L.put('Starfall/FloorCushion%d' % (k % 3), pt(2.1, a, .46), a, 1.0, Paint='#6ad0e0', Cloth='#e8e0ff') for k, a in enumerate((20, 170, 280))]; [L.mark('seat', pt(2.1, a, .46), a, h=.28) for a in (20, 170, 280)]; L.put('Starfall/RuneRing2', (0, .5, 0), 0, 2.6, loose=True, name='Spin', Glow='#8fe0ff*1'); L.lamp((0, 3, 0), '#a0f0ff', 12, 1.5)
        [L.put('Starfall/SkyFish%d' % (k % 3), pt(8 + 3 * (k % 3), k * 45, 2.0 + .7 * (k % 3)), k * 45 + 90, 1.1, loose=True, name='Round', Glow='#c0f8ff*1') for k in range(8)]; [L.put('Starfall/PaperBoat', pt(6.4 + (k * 1.7) % 6, k * 47 + 8, -.30), k * 40, 1.1, loose=True, name='Float', Paint=('#ffffff', '#c8a0ff', '#8fe0ff')[k % 3], Glow='#ffd070*1') for k in range(10)]; [L.put('Green/LilyPads%d' % (k % 2), pt(8 + (k * 2.3) % 5, k * 71, -.31), k * 30, 1.0, Leaf='#4fa08a', Petal='#e0a0ff') for k in range(9)]; L.put('Starfall/Constel3', pt(16, 200, 2.6), 200, .8, loose=True, name='Drift', Glow='#a0f0ff*1')
    R.moths(12, (-22, 22), (-22, 22), (1.6, 3.2), seed=320, glow='#a0f0ff*1')

    R = Plot(L, 'Canopy', (0, CANOPY, 0), 0, lambda x, z: (lambda r, b: 0.0 if (12.4 if min(off(b, 180), 90) > 46 else 16.4) < r < 23.2 else None)(math.hypot(x, z), math.degrees(math.atan2(x, z)) % 360), '#8a5cf0'); T = _walkway(R, '#8a5cf0', 3); T[1.9] = T[1.9][:2] + [toad_up(R)]; T[1.3] = [toad_up(R)] + T[1.3]
    say['canopy'] = R.fill(T, (-24, -24), (24, 24), 1.5, [ring_way(17.4, .9)] + [spoke(b, 15, 24, 1.5) for b, _ in ls.sf.BRIDGES] + [spoke(270, 11, 15, 1.4)], 70, 5); R.moths(8, (-20, 20), (-20, 20), (2.4, 4.0), seed=340); [R.put('Rug1', *pt(17.4, a)[[0, 2]], a, .012, scale=(2.2, 1, .5), Cloth='Rug') for a in range(15, 360, 30)]
    return say


def toad_up(R):
    return lambda x, z, up, k: (R.put('TableSet2', x, z, k * 40, scale=.9, Paint=PETALS[k % 6], Cloth='#ffe8c8'), R.put('Litter%d' % (k % 12), x, z, k * 30, .63, scale=.7, Paint=PETALS[k % 6], Glow=GOLD), 1.2)[2]


def outdoors(L):
    L.out = {}; arrival(L); landing(L); names(L); gatehouses(L); L.out.update(lawns(L)); L.out.update(around(L)); L.out.update(middle(L)); aloft(L)
