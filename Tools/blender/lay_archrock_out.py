"""Archrock out of doors (lay_archrock.py has the canyon and the houses): the streets on their three storeys, the dry river's bed, the camp on the south
shoulders, the railway, the lookout on the arch, the picture house under the falls, and what flies, rolls and swims about in between. All in the hub's own place."""
import math

import numpy as np

import fill
from land import fine, rough
from lay_archrock import BANK, BASE, BED, CELL, CLIFF, CROWN, GATES, GHOST, HUB, LAMP, LEDGE, OPEN, NOON, RAIL_X, RING, RIVER_E, RIVER_W, ROOMS, ROOST, ROWS, SCREEN_Z, SLOT, SOUTH, WARM, WELLS, FALLS_Z, NEXT, Place, cliff, land, row, size, top_line
from lay_archrock_rooms import BLOOM, LEAF, bits, moths
from props_starfall4 import DOOR

HUES = ('#c84a3a', '#3a9a92', '#e0a030', '#5a6ad0', '#e07aa8', '#7aa858')
POTS = ('#d07848', '#3a9a92', '#e0a040', '#c85a5a', '#5a6ad0')
SKINS = ('#5a9860', '#7aa858', '#5a9878', '#8ab84a')
# where each house's ways in are, along its front (from its middle)
WAYS_IN = dict(Store=(0,), Barber=(-4.6,), Saddler=(0,), Wand=(-3.4,), Assay=(0,), Marshal=(-1.2,), Barn=(0, -9.4, 9.4), Games=(-1.0, 1.0), Fossil=(0,), Wardrobe=(0,), Kitchen=(0, -4, 4), Press=(-5.2,), Lodge=(0,), Music=(0,), Bath=(0, -5, 5), Depot=(0, -9.6), Garden=(0,), Welcome=(0,), Glass=(0,))


def zone(L, group, y, **wear):
    return Place(L, group, HUB, y if callable(y) else (lambda x, z: y), **{**dict(Paint='#c84a3a', Fabric='#e0a030'), **wear})


def rail(L, group, pts, y, gaps=(), lamps=9.0, seg=2.9):
    """Rope rails along a line of (x, z) where there's a drop, a lantern every so often. gaps: (x, z, how wide)."""
    P = [np.array(p, float) for p in pts]; R = zone(L, group, y); far = 0.0; n = 0
    for a, b in zip(P, P[1:]):
        l = np.linalg.norm(b - a); m = max(1, int(round(l / seg))); d = (b - a) / l; w = l / m; yaw = -math.degrees(math.atan2(d[1], d[0]))
        for k in range(m):
            c = a + d * w * (k + .5); far += w
            if any(math.hypot(c[0] - x, c[1] - z) < r + w * .5 for x, z, r in gaps):
                continue
            R.put('RopeRail', c[0], c[1], yaw, scale=(w / 3.0, 1, 1), solid=0); L.group = group; L.box((c[0], y + .6, c[1]), (w, 1.25, .12), yaw=yaw, name='Rail'); n += 1
            if far > lamps:
                far = 0; q = c + np.array([d[1], -d[0]]) * .0; R.put('PaperLights', q[0] - d[1] * .55, q[1] + d[0] * .55, n * 40, scale=.8)
    return n


# ------------------------------------------------------------------ what lies about in the streets: (model, reach, scale, {slots}), or a thing of several
def street(R, seed=0):
    def hitch(x, z, k):
        a = 90 * (k % 2); q = math.radians(a); f = (math.sin(q), math.cos(q)); R.put('Sight/HitchRail', x, z, a, solid=.9); R.put('Sight/Trough', x + f[0] * .95, z + f[1] * .95, a, solid=.9); R.put('Street/Hay', x - f[0] * .9 + f[1] * .8, z - f[1] * .9 - f[0] * .8, a + 20, scale=.7, solid=.8); return 1.9

    def table(x, z, k):
        R.round_(x, z, 3, 1.15, 'BarrelSeat' if k % 2 else 'Room/SideChair', 'WagonTable' if k % 3 else 'Room/RoundTable', turn=k * 37, Paint=HUES[k % 6], Fabric=HUES[(k + 2) % 6]); return 1.9

    def cactus(x, z, k):
        R.put('GreatCactus%d' % (k % 5), x, z, k * 47, scale=.95, Leaf=SKINS[k % 4], Petal=BLOOM[k % 5]); R.put('Scrub%d' % (k % 4), x + .8, z + .5, k * 70, scale=.6, Leaf=LEAF[k % 3], Petal=BLOOM[k % 5]); return 1.35

    def rest(x, z, k):
        R.put('StationBench', x, z, k * 90, Paint=HUES[k % 6]); R.put('LampCrook', x + 1.45 * math.cos(math.radians(k * 90)), z - 1.45 * math.sin(math.radians(k * 90)), k * 90 + 180, scale=.9); return 1.85
    return {2.6: [('ChuckWagon', 2.6, .85, dict(Paint='#3a9a92'))], 1.9: [hitch, table, rest, ('Street/Cart', 1.6, 1.0, {}), ('Street/Well', 1.7, 1.0, dict(Roof='#c84a3a'))], 1.3: [cactus, ('Street/Woodpile', 1.2, .9, {}), ('Street/HayLoad', 1.1, 1.0, {}), cactus, ('Planter1', 1.3, 1.0, dict(Petal='#ff7a9a')), ('Hoodoo2', 1.3, .55, {})],
            .8: [('Street/Barrel', .55, .9, {}), ('Street/Crate0', .75, .75, {}), ('Green/PotAgave', .55, 1.2, dict(Leaf='#7aa858', Pot='#d07848')), ('Street/WagonWheel', .7, 1.0, {}), ('Street/Sacks0', .75, 1.0, {}), ('Street/Pumpkins0', .7, 1.0, {}), ('Scrub3', .8, .55, dict(Leaf='#7aa858'))], .5: [('Green/PotCactus', .45, 1.1, dict(Leaf='#7aa858', Pot='#3a9a92')), ('Street/Basket1', .45, .8, {}), ('Street/Jar0', .45, .9, dict(Pot='#d07848')), ('PaperLights', .45, .8, {}), ('Green/Sage', .4, .9, dict(Leaf='#a8b880'))]}


def riverbed(R, seed=0):
    def reeds(x, z, k):
        [R.put('GhostReed%d' % (j % 2), x + .7 * math.cos(a), z + .7 * math.sin(a), a * 60, scale=1.1, Glow=('#1c94c0*0.6', '#20a888*0.6', '#4a78d0*0.6')[k % 3]) for j, a in enumerate((k, k + 2.1, k + 4.2))]; return 1.25

    def fire(x, z, k):
        R.put('StewPot', x, z, k * 40, Glow='#ffb040*1'); [R.put('Room/LogSeat', x + 1.35 * math.sin(a), z + 1.35 * math.cos(a), math.degrees(a) + 180) for a in (k, k + 2.1, k + 4.2)]; return 1.9
    return {2.6: [('Wreckage0', 1.8, 1.15, {}), ('SandRaft', 2.0, 1.0, dict(Fabric='#c84a3a')), ('Hoodoo1', 1.8, .9, {})], 1.9: [('Hoodoo0', 1.4, .9, {}), ('Wreckage1', 1.7, 1.0, {}), fire, ('Street/Boat', 1.8, 1.1, dict(Paint='#3a9a92')), ('Hoodoo2', 1.6, 1.0, {}), ('Wreckage2', 1.6, 1.0, {})],
            1.3: [reeds, ('Scrub4', 1.25, 1.0, {}), ('Scrub2', 1.25, 1.0, dict(Tuft='#e0b850')), reeds, ('Green/Boulder0', 1.1, 1.0, dict(Rock='#c8886a')), ('Scrub0', 1.25, 1.0, dict(Leaf='#7aa858'))], .8: [('Green/Boulder1', .7, .6, dict(Rock='#c8886a')), ('Green/Driftwood', .75, .8, {}), ('Street/Buoy', .7, .8, {}), ('Scrub1', .8, .6, dict(Leaf='#7aa858')), ('Street/Floats', .6, .9, {})], .5: [('GhostReed1', .5, .8, dict(Glow='#1c94c0*0.6')), ('Green/Sage', .4, 1.0, dict(Leaf='#a8b880')), ('Street/RopeCoil', .45, .6, {})]}


def terrace(R, seed=0):
    def nook(x, z, k):
        R.put('CushionPile%d' % (k % 2), x, z, k * 80, Paint=HUES[k % 6], Fabric=HUES[(k + 1) % 6], scale=.9); R.put('PaperLights', x + .7, z - .6, k * 30, scale=.8); return 1.3

    def rock(x, z, k):
        R.put('RockChair', x - .6, z, 30 + k * 90, Paint=HUES[k % 6]); R.put('RockChair', x + .6, z + .2, 330 + k * 90, Paint=HUES[(k + 3) % 6]); R.put('Room/TeaTable', x, z + .95, 0, scale=.8); return 1.45

    def table(x, z, k):
        R.round_(x, z, 3, 1.1, 'Room/SideChair', 'Room/RoundTable', turn=k * 37, Paint=HUES[k % 6]); return 1.8
    return {2.6: [('Ramada0', 2.4, .9, {})], 1.9: [table, rock, ('Starfall/Hammock', 1.9, .75, dict(Fabric='#3a9a92', Paint='#c84a3a'))], 1.3: [nook, ('Planter0', 1.3, 1.0, {}), ('Planter1', 1.3, 1.0, dict(Petal='#ffd060')), ('GreatCactus2', 1.2, .7, dict(Leaf='#7aa858')), ('Planter2', 1.3, 1.0, {})], .8: [('DeckChair', .7, 1.0, dict(Paint='#c84a3a')), ('Green/PotAgave', .55, 1.3, dict(Leaf='#7aa858', Pot='#3a9a92')), ('Starfall/ScopeSmall', .6, .9, {}), ('Street/Basket3', .6, .9, {}), ('Green/PotBush0', .6, 1.2, dict(Leaf='#7aa858', Pot='#e0a040')), ('Street/Barrel', .55, .9, {})], .5: [('Green/PotCactus', .45, 1.1, dict(Leaf='#7aa858', Pot='#c85a5a')), ('Street/Jar1', .4, .9, dict(Pot='#3a9a92')), ('Street/Candles0', .4, .9, {}), ('Green/PotFlowers0', .5, 1.0, dict(Petal='#ff7a9a', Pot='#d07848')), ('Room/BookPile0', .45, .9, {})]}


def scatter(R, sets, lo, hi, ok=None, ways=(), gap=1.25, most=60, seed=0, again=True):
    """Fills a stretch of ground from one of the sets above, never the same thing twice running."""
    keys = sorted(sets, reverse=True); L = R.L; L.group = R.group
    with R.here():
        S = fill.Space(L, lambda x, z: None if ok is not None and not ok(x, z) else R.y(x, z), lo, hi); [S.way(p, w) for p, w in ways]
    S.flat = .5; n = {k: seed for k in keys}; rng = np.random.default_rng(seed)

    def put(x, z, space, k):
        for q in keys:
            if q <= space + .05:
                e = sets[q][n[q] % len(sets[q])]; n[q] += 1
                if callable(e):
                    return e(x, z, n[q] + seed)
                m, reach, s, kw = e; R.put(m, x, z, float(rng.uniform(0, 360)), scale=s, **kw); return reach
        return 0
    a = S.run(put, gap, most)
    if again:                                   # and once more round for the gaps, with small things only
        keys = [k for k in keys if k < 1]; a += scatter(R, {k: sets[k] for k in keys}, lo, hi, ok, [(p, w * .85) for p, w in ways], min(gap * .74, .98), most // 2, seed + 3, False) if keys else 0
    return a


# ------------------------------------------------------------------ where you arrive
def arrival(L):
    R = zone(L, 'Arrive', LEDGE); A = R.air
    R.mark('spawn', 0, -91.5); R.mark('home', 0, -101.4); R.mark('explore', 0, -88, key='ArchrockArrival'); R.put('WovenRug1', 0, -91.5, 0, dy=.006, scale=2.1, solid=0); R.put('Starfall/RuneRing0', 0, -91.5, 0, dy=.05, scale=3.0, solid=0, loose=True, name='Spin', Glow='#ffd070*0.9')
    R.put('TownSign', -13.2, -84.6, 180, solid=.95); R.put('Sight/BountyBoard', 13.4, -85.2, 180, solid=.9); R.mark('bounty', 13.4, -85.2, 180); R.mark('npc', -3.7, -85.4, 165, key='A'); R.lamp(13.4, LEDGE + 2.8, -86.6, LAMP, 7, 1.2)
    [R.put('LampCrook', q * x, z, a if q < 0 else 180 - a) for q in (-1, 1) for x, z, a in ((5.6, -98.6, 0), (6.6, -83.9, 0), (11.4, -92.0, 0), (22.6, -86.2, 180), (17.6, -99.8, 0))]
    # the key post: a room in the cliffs for whoever asks (its slate is what you press)
    R.put('KeyPost', 5.7, -85.1, 220, solid=True, Paint='#c84a3a', Fabric='#3a9a92', Glow='#ffd070*1', Leaf='#5a9860', Petal='#ff7a9a'); a = math.radians(220); R.mark('desk', 5.7 + .04 * math.sin(a), -85.1 + .04 * math.cos(a), 220, dy=1.98, name='Keys', atz=-14, across=150); R.lamp(3.8, LEDGE + 2.8, -86.4, LAMP, 7, 1.2)
    R.put('StationBench', 17.6, -84.0, 0, Paint='#3a9a92'); R.put('Starfall/ScopeSmall', .4, -83.4, 0, solid=.7); R.put('Starfall/ScopeSmall', -5.9, -83.4, 330, solid=.7); [R.put('Hoodoo0', q * 24.6, -99.6, 60 * q, scale=.95) for q in (-1, 1)]
    R.put('HeartCactus', 20.4, -91.6, 235, Leaf='#5a9860', Petal='#ff7a9a'); R.put('OldCamera', 16.8, -88.6 - .4, 55); R.put('CutOut1', -20.6, -88.0, 125, Paint='#c84a3a'); R.put('SnackWagon', -18.6, -94.4, 75, Fabric='#e8604c', Paint='#c84a3a'); R.mark('mug', -17.6, -94.1, 0, dy=1.05); R.mark('mug', -17.7, -94.6, 0, dy=1.05)
    R.put('Sight/Stagecoach', 15.6, -95.4, 70, solid=.8, Glow='#ffd070*1'); R.put('Luggage0', 13.4, -97.6, 30); R.put('Luggage1', 12.0, -96.2, 200, Paint='#5a6ad0'); R.put('Ramada1', -12.6, -92.4, 90); R.put('HideSofa0', -13.6, -92.4, 90, Paint='#c84a3a'); R.put('WagonTable', -11.9, -92.4, 0, scale=.7); R.put('BarrelSeat', -11.4, -90.9, 200); R.put('BarrelSeat', -11.4, -93.9, 340, Fabric='#3a9a92')
    # the arch home, and what's in it
    R.put('HomeArch', 0, -101.4, 0, solid=0, Paint='#c84a3a', Glow='#ffd070*0.9'); [L.box((0, LEDGE + y / 2, -101.4), (w, y, d)) for w, y, d in ((8.6, .16, 3.6), (7.0, .16, 4.8), (6.6, .30, 3.0))]; [L.box((q * 4.4, LEDGE + 2.5, -101.4), (.8, 5, .8)) for q in (-1, 1)]
    R.put('ArchVeil', 0, -101.4, 0, solid=0); [A('Whirl%d' % k, 0, LEDGE + 3.1, -101.4 + z, a, 'Wheel', s, Glow=c) for k, z, a, s, c in ((0, .30, 90, 1.0, '#ffd890*0.9'), (0, .22, 270, .78, '#ff9a80*0.8'), (1, .42, 90, 1.0, '#fff0c0*1'), (0, -.42, 90, 1.0, '#ffd890*0.9'))]; R.lamp(0, LEDGE + 3.2, -99.2, '#ffb890', 11, 1.5); [R.lamp(q * 5.1, LEDGE + 5.8, -100.9, LAMP, 7, 1.0) for q in (-1, 1)]
    # rails: the ledge's front, and the arms round to the high street
    rail(L, 'Arrive', [(-26.2, -82.9), (-10.1, -82.9)], LEDGE); rail(L, 'Arrive', [(-6.9, -82.9), (6.9, -82.9)], LEDGE, lamps=5); rail(L, 'Arrive', [(10.1, -82.9), (26.2, -82.9)], LEDGE)
    s2 = rough([(-27, -73.7), (-27.4, -68), (-27, -62)], .6, 3, 34); se = rough([(27, -68.8), (27.3, -76), (26.5, -82.5)], .6, 3, 33)
    rail(L, 'ArmWest', [(-27.0, -82.9), (-27.5, -79.3), (-27.5, -73.7)] + [(x - .5, z) for x, z in s2[1:-1]] + [(-27.5, -63.4)], LEDGE); rail(L, 'ArmEast', [(27.5, -63.4), (27.5, -68.8)] + [(x + .5, z) for x, z in se[1:-1]] + [(27.0, -82.9)], LEDGE)
    ways = [([(0, -101), (0, -84.5)], 2.6), ([(0, -91.5)], 3.6), ([(-13.5, -101), (-13.5, -98), (-5, -94), (0, -91.5)], 1.6), ([(13.5, -101), (13.5, -99), (5, -94), (0, -91.5)], 1.6), ([(0, -88), (-8.5, -85.6), (-8.5, -82)], 1.5), ([(0, -89), (8.5, -87.4), (8.5, -82)], 1.5), ([(0, -91.5), (4.0, -86.0)], 1.4), ([(-8.5, -87), (-24, -86), (-31, -80)], 1.5), ([(8.5, -87), (24, -86.4), (31, -80)], 1.5), ([(-2, -86.4), (-5, -87)], 1.2), ([(13.4, -88)], 1.3), ([(-19.5, -98), (-19.5, -101)], 1.0)]
    scatter(R, street(R), (-25.4, -100.6), (25.4, -83.6), ways=ways, gap=1.45, most=60, seed=3)
    [A('AirHat%d' % (k % 3), x, LEDGE + 2.6 + .3 * k, z, 40 * k, 'Drift', Paint=HUES[k]) for k, (x, z) in enumerate(((-4.6, -95.2), (5.2, -88.6), (9.4, -93.0)))]; A('CardFlock', 6.0, LEDGE + 3.4, -95.6, 200, 'Flock'); A('RopeDance', -7.0, LEDGE, -96.2, 0, 'Dance'); A('Roller', 9.0, LEDGE + .45, -89.4, 90, 'Tumble'); A('Starfall/PourPot', -11.9, LEDGE + 1.9, -92.0, 90, 'Pour', Paint='#c84a3a'); A('GhostFox0', -16.0, LEDGE, -89.0, 0, 'Lope', Glow='#2094bc*0.6'); moths(R, 10, (-20, -100), (20, -85), (LEDGE + 2.4, LEDGE + 5), seed=50)
    [R.put('LanternLine', q * 11.4, -99.2, 20 * q, up=LEDGE + 6.2, solid=0, loose=True, name='Sway', Paint='#c84a3a') for q in (-1, 1)]
    for q, g in ((-1, 'ArmWest'), (1, 'ArmEast')):
        R = zone(L, g, LEDGE); W = [([(q * 24, -86.2), (q * 30.5, -79), (q * 31.6, -70), (q * 31.4, -60)], 1.5)]
        [R.put('LampCrook', q * x, z, 90 - 90 * q) for x, z in ((34.6, -66), (33.6, -77))]; R.put('Stall3', q * 33.4, -71.6, -90 * q, Fabric='#8a5cf0', Glow='#1c94c0*0.6'); scatter(R, street(R), (min(q * 27.9, q * 36), -92), (max(q * 27.9, q * 36), -61), ok=lambda x, z, q=q: abs(x) < 35.2 - max(0, -72 - z) * .42 and abs(x) > 28.0, ways=W, gap=1.4, most=26, seed=7 + q); moths(R, 4, (q * 31 - 3, -84), (q * 31 + 3, -64), (LEDGE + 2, LEDGE + 4), seed=52 + q)


# ------------------------------------------------------------------ in front of every house: things on its porch
def porches(L):
    for n, (q, st, z0, z1, d) in list(ROOMS.items()) + [(n, (0, 2, 0, 0, 0)) for n in SOUTH]:
        w = size(n)[0]; F, yaw = row(n); mid = F[2]; g = ('MainW', 'MainE') if st == 1 else ('HighW', 'HighE'); chunk = lambda z: 0 if z < -46 else 1 if z < -12 else 2 if z < 22 else 3
        R = Place(L, 'Arrive' if q == 0 else '%s%d' % (g[q > 0], chunk(mid)), (F, yaw), lambda x, z: 0.0, Paint='#c84a3a'); r = np.random.default_rng(len(n) * 7 + ord(n[0])); doors = WAYS_IN[n]

        def what(k, rr, n=n):
            a = [('RockChair', .75, 1.0, dict(yaw=180 + float(rr.uniform(-25, 25)), Paint=HUES[k % 6])), ('Street/Barrel', .5, .85, {}), ('BarrelSeat', .7, 1.0, dict(yaw=180 + float(rr.uniform(-30, 30)), Fabric=HUES[(k + 1) % 6])), ('Street/Crate0', .7, .7, {}), ('Green/PotAgave', .5, 1.1, dict(Leaf='#7aa858', Pot=POTS[k % 5])), ('Street/Basket1', .45, .8, {}), ('Street/Sacks0', .7, .9, {}), ('Green/PotCactus', .45, 1.1, dict(Leaf='#7aa858', Pot=POTS[(k + 2) % 5])), ('Street/Jar0', .45, .9, dict(Pot=POTS[k % 5])), ('PaperLights', .45, .8, {})]
            i = (k * 3 + len(n)) % len(a); return [a[i], a[(i + 4) % len(a)], a[(i + 5) % len(a)], a[9]]
        R.fill(what, (-w / 2 + .5, -1.9), (w / 2 - .5, -.75), ways=[([(x, -4), (x, .5)], 1.25) for x in doors], gap=.80, most=int(w / 1.9), seed=len(n))
        [R.air('Starfall/BroomSweep', doors[0] + 1.9, 0, -2.2, 0, 'Sweep') for _ in range(1) if len(n) % 2]


# ------------------------------------------------------------------ the banks: Main Street, and the one across from it
W_WELL, E_WELL = ((-29.0, -23.4), (19.6, 25.2)), ((-36.0, -30.4), (19.6, 25.2))


def banks(L):
    for q, name, edge in ((-1, 'MainW', RIVER_W), (1, 'MainE', RIVER_E)):
        inner = [(x + q * .55, z) for x, z in edge]
        stairs = [(q * 17.2, -45.0 if q < 0 else -43.0 - 1.0, 1.9), (q * 18.9, 37.2 if q < 0 else 28.0, 1.9), (q * 17.5, -11.9, 1.3)]
        for c, (z0, z1) in enumerate(((-82, -46), (-46, -12), (-12, 22), (22, 66))):
            g = name + str(c); ex = lambda z: abs(np.interp(z, [p[1] for p in edge], [p[0] for p in edge])); Z = [z0] + [p[1] for p in edge if z0 < p[1] < z1] + [z1]; rail(L, g, [(q * (ex(z) + .55), z) for z in Z], BANK, gaps=stairs)
            R = zone(L, g, BANK)
            [R.put('LampCrook', q * (ex(z) + 1.0), z, 90 - 90 * q) for z in np.arange(z0 + 5, z1 - 2, 11.0) if all(abs(z - s[1]) > 2.4 for s in stairs)]
            gates = [g_ for g_ in GATES if g_[1][1] == BANK and g_[1][0] * q > 0]; ways = [([(q * 21.7, z0 - 1), (q * 21.7, z1 + 1)], 1.35)] + [([(q * 21.7, p[2]), (q * 28, p[2])], 1.9) for _, p, _ in gates] + [([(q * 21.7, s[1]), (s[0], s[1])], 1.5) for s in stairs] + [([(q * 21.7, z + SLOT / 2), (q * 27, z + SLOT / 2)], 1.4) for a, st, z in WELLS if a == q and st == 1] + [([(q * 21.7, -81.0), (q * 21.7, -78)], 2.2)]
            for n, (a, st, h0, h1, d) in ROOMS.items():
                if a == q and st == 1:
                    ways += [([(q * 21.7, (h0 + h1) / 2 - x * q), (q * 26.8, (h0 + h1) / 2 - x * q)], 1.25) for x in WAYS_IN[n]]
            R.ways = ways
            if q < 0:
                if c == 0:
                    R.put('Stall0', -19.9, -57.4, 270, Fabric='#c84a3a'); R.put('Stall2', -19.9, -52.6 + .4, 270, Fabric='#3a9a92', Glow='#ffd070*1'); R.put('ChuckWagon', -23.6, -69.6 + 1, 20, Paint='#c84a3a'); R.put('HayMound1', -24.6, -64.4, 40); R.put('Hoodoo0', -25.4, -80.6, 0, scale=.9)
                if c == 1:
                    R.mark('point', -20.0, -26.2, 90, key='TownPump'); R.mark('npc', -22.4, -28.0, 60, key='E'); R.put('Stall1', -20.0, -38.0, 270, Fabric='#e0a030'); R.put('Stall3', -20.0, -33.6, 270, Fabric='#8a5cf0', Glow='#1c94c0*0.6'); R.put('Sight/HitchRail', -23.7, -13.0, 90, solid=.9); R.put('Sight/Trough', -23.0, -12.6 - 7.5, 90, solid=.9)
                    [R.put('Street/Crate%d' % (k % 2), -24.8 + .9 * (k % 2), -40.6 + 1.0 * (k // 2), 12 * k, dy=.0 if k < 4 else .82, scale=.8, solid=.9) for k in range(4)]; R.put('Street/Crate0', -24.4, -40.1, 40, dy=.80, scale=.72, solid=.9); R.mark('explore', -24.0, -40.0, key='ArchrockCrates')
                if c == 2:
                    R.put('Ramada0', -20.0, 3.0, 90); R.put('Sight/CheckerTable', -20.0, 3.0, 0, solid=.7, scale=.9); R.put('StationBench', -20.2, -6.6, 90, Paint='#5a6ad0'); R.put('GreatCactus4', -20.4, 9.8, 0, scale=1.1, Leaf='#5a9860', Glow='#ffd070*1')
                if c == 3:
                    R.put('WantedWall1', -26.6, 47.0 - 1.6, 90, scale=.9); R.put('Sight/BountyBoard', -20.6, 30.6, 90, scale=.7, solid=.9) ; R.put('Checkpoint1', -20.9, 42.2, 90, Glow='#ff4030*1'); R.put('Tent1', -23.6, 60.4, 100, Fabric='#e0a030', Paint='#c84a3a'); R.put('Ramada1', -21.6, 54.6, 90, Cloth='Blanket')
            else:
                if c == 0:
                    R.put('Checkpoint0', 24.0, -70.4, 90, Glow='#ff4030*1'); R.put('Checkpoint1', 25.9, -72.6, 270, Glow='#ff4030*1'); R.put('Street/HayLoad', 22.8, -78.8, 40, scale=1.2, solid=.8); R.put('SnackWagon', 19.9, -56.6, 90, Fabric='#e0a030', Paint='#3a9a92'); R.mark('bronco', 20.4, -49.4, 300, paint='#c84a3a')
                if c == 1:
                    R.put('Stall0', 19.9, -38.4, 90, Fabric='#e0a030'); R.put('Starfall/PetHouse0', 24.6, -32.8, 270, solid=.8, Paint='#c84a3a'); R.put('Sight/HitchRail', 23.8, -40.4, 90, solid=.9); R.put('HornBox', 23.9, -9.6 - 1.4, 270, Paint='#8a5cf0'); R.put('CutOut0', 20.2, -19.4, 270, Paint='#c84a3a'); R.put('OldCamera', 22.6, -22.2 + .4, 150)
                if c == 2:
                    R.put('DigBench', 20.2, -4.0, 90); R.put('EggNest', 20.0, 1.4, 0, Glow='#1c94c0*0.6'); R.put('Street/OreCart', 20.6, 9.2, 80, solid=.85); R.put('Hoodoo2', 20.3, 14.8, 30, scale=.8); R.put('Street/Rubble0', 20.4, 5.6, 0, solid=0)
                if c == 3:
                    R.put('Stall1', 21.0, 42.2, 90, Fabric='#e07aa8'); R.put('MineHead', 24.6, 52.6, 270, Glow='#ffd070*1'); R.put('Street/OreCart', 22.8, 56.8, 20, solid=.85); R.put('Tent0', 24.6, 60.6, 250, Fabric='#3a9a92')
            scatter(R, street(R), (min(q * 17.6, q * 24.2), z0 + .4), (max(q * 17.6, q * 24.2), z1 - .4), ok=lambda x, z, ex=ex: abs(x) > ex(z) + 1.0, ways=ways, gap=1.3, most=34, seed=11 * c + (q > 0) * 5)
            if c in (0, 3):                      # and off the street, where the rock leaves room
                scatter(R, street(R), (min(q * 24.2, q * 26.6), -81 if c == 0 else 45.2), (max(q * 24.2, q * 26.6), -63.4 if c == 0 else 66), ways=ways, gap=1.2, most=16, seed=40 + c)
            moths(R, 7, (q * 21.6 - 3, z0 + 2), (q * 21.6 + 3, z1 - 2), (BANK + 2.2, BANK + 5), seed=60 + c + 9 * (q > 0)); R.air('Roller', q * 21.9, BANK + .45, (z0 + z1) / 2, 0, 'Tumble'); R.air('AirHat%d' % (c % 3), q * 20.4, BANK + 2.6, z0 + 9, 30, 'Drift', Paint=HUES[c]); R.air(('RopeDance', 'ShoeRing', 'CardFlock', 'DanceCactus0')[c], q * (23.4, 23.4, 23.4, 22.7)[c], BANK + (0, 2.4, 2.8, 0)[c], (z0 + z1) / 2 + (5.5, 5.5, 5.5, 1.8)[c], 40 * c, ('Dance', 'Juggle', 'Flock', 'Dance')[c], **(dict(Pot='#c84a3a') if c == 3 else {}))
    # things strung over it all: from the roofs to the steamer
    L.group = 'Lines'; R = zone(L, 'Lines', 0)
    for k, z in enumerate((-38.0, -27.0, -17.4, -6.0, 3.6, 13.6)):
        for q in (-1, 1):
            R.put('LongLine', q * 26.9, z, 0 if q < 0 else 180, up=LEDGE + 2.1, solid=0, Paint=HUES[k % 6], loose=True, name='Line'); [L.lamp((q * (26.9 - 18.9 * t), LEDGE + 2.1 - 2.4 * t - 2.0 * (1 - (2 * t - 1) ** 2) - .5, z), LAMP, 10, 1.1) for t in (.3, .7)]
    for q in (-1, 1):
        for z, s in ((-54, 1.0), (32, 1.0), (-14, 1.0), (12, 1.0)):
            R.put('FlagLine', q * 27.35, z, 90, up=LEDGE - .55, solid=0, loose=True, name='Sway', Paint=HUES[int(z) % 6], Fabric=HUES[(int(z) + 2) % 6])


# ------------------------------------------------------------------ the high street and the railway
def high(L):
    ex = lambda z: LEDGE + (.03 if -62 < z < 44.2 else 0)
    for q, name in ((-1, 'HighW'), (1, 'HighE')):
        for c, (z0, z1) in enumerate(((-61.6, -46), (-46, -12), (-12, 22), (22, 44))):
            R = zone(L, name + str(c), lambda x, z: ex(z)); ways = [([(q * 31.2, -64), (q * 31.2, 46)], 1.25)] if q < 0 else [([(31.2, -64), (31.2, -24), (33.0, -19), (34.6, -16)], 1.25), ([(34.4, -16), (34.4, 46)], 1.1)]
            ways += [([(q * 28.0, z + SLOT / 2), (q * 31.2, z + SLOT / 2)], 1.6) for a, st, z in WELLS if a == q and st == 1] + [([(q * 31.2, z + SLOT / 2), (q * 36, z + SLOT / 2)], 1.4) for a, st, z in WELLS if a == q and st == 2] + [([(q * 27, 22.4), (q * 31, 22.4)], 1.5)]
            for n, (a, st, h0, h1, d) in ROOMS.items():
                if a == q and st == 2:
                    ways += [([(q * 31.2, (h0 + h1) / 2 - x * q), (q * 35.8, (h0 + h1) / 2 - x * q)], 1.2) for x in WAYS_IN[n]]
            holes = [(z - .3, z + SLOT + .3) for a, st, z in WELLS if a == q and st == 1]; rails_ = lambda x, z: q > 0 and z > -19 and 28.2 < x < 36.2
            ok = lambda x, z: not any(a < z < b for a, b in holes) and not (q > 0 and z > -19.4 and x < 32.2) and not (q > 0 and -15.6 < z < 9.6 and 31.6 < x < 36.2)
            if q < 0:
                if c == 0:
                    None; R.put('Ramada0', -29.6, -56.4, 90); R.supper(-29.6, -56.4, 1, 90)
                if c == 1:
                    R.put('PaperRolls', -29.2, -41.0, 90, scale=.8); R.put('Stall1', -29.0, -35.4, 270, Fabric='#5a6ad0'); R.put('WashLine', -29.0, -17.6, 90, Fabric='#ffd070', Paint='#c84a3a')
                if c == 2:
                    [R.put('LampCrook', -28.2, z, 0, scale=.95) for z in (-6, 8)]; R.put('CushionPile0', -29.0, 1.4, 90, Paint='#3a9a92'); R.put('Starfall/ScopeSmall', -28.0, 3.4, 90, solid=.7)
                if c == 3:
                    R.put('SingHorn', -29.4, 28.4, 90, Glow='#ffd070*1'); R.put('PlankBench', -29.4, 32.4, 90); R.put('TubDrums', -29.0, 35.8, 90, Paint='#e0a030')
            else:
                if c == 0:
                    R.put('WashLine', 28.9, -55.4, 90, Fabric='#80d0e0', Paint='#3a9ac0'); R.put('TowelShelf', 29.0, -50.2, 270, Paint='#3a9ac0')
                if c == 1:
                    R.put('Luggage0', 33.6, -21.4 + .6, 30, Paint='#5a6ad0'); R.put('Sight/LuggageCart', 29.4, -22.6, 90, solid=.8)
                if c == 3:
                    R.put('Checkpoint0', 34.5, 41.0, 0, Glow='#ff4030*1', scale=.62); R.put('Checkpoint1', 35.2, 30.6, 270, Glow='#ff4030*1')
            scatter(R, terrace(R) if c in (0, 2) else street(R), (min(q * 27.6, q * 33.2), z0), (max(q * 27.6, q * 33.2), z1), ok=ok, ways=ways, gap=1.25, most=30, seed=70 + 9 * c + (q > 0)); moths(R, 5, (q * 31 - 3, z0 + 1), (q * 31 + 3, z1 - 1), (LEDGE + 2.2, LEDGE + 4.6), seed=80 + c + 7 * (q > 0))
    # the railway
    R = zone(L, 'Railway', LEDGE + .22); [R.put('RailRun', RAIL_X, z, 0, solid=0) for z in np.arange(-13.0, 49, 4.0)]; R.put('Buffers', RAIL_X, -17.0 + .6, 0, Glow='#ff5040*1'); R.put('Engine', RAIL_X, 14.4, 0, solid=True, Paint='#3a7a5a', Glow='#1c94c0*0.6', Glass='#ffe0a0*1'); L.lamp((RAIL_X, LEDGE + 3.4, 19.6), '#ffe0a0', 14, 1.8); L.lamp((RAIL_X, LEDGE + 2.2, 10.6), '#ff9a50', 6, 1.2); R.mark('steam', RAIL_X, 17.4, 0, dy=4.3, r=.5)
    for i, z, wall_, paper, p in ((0, 3.3, 'SideTeal', 'RedPaper', '#c84a3a'), (1, -9.6, 'SideOchre', 'TealPaper', '#5a6ad0')):
        C = Place(L, 'RoomCar%d' % i, ((RAIL_X, LEDGE + .22, z), 0), lambda x, z: 1.17, w=1.4, d=5.0, Paint=p, Fabric='#ffd070'); C.put('Carriage%d' % i, 0, 0, 0, up=0, solid=True, Wall=wall_, Paper=paper, Ceil='TinCream', Floor='Parquet', Trim='WhiteWood', Wood='Timber', Copper='Copper', Glass='#ffe0a0*1')
        if i == 0:
            [C.put('HideSofa1', q * .92, zz, a, scale=.72, Paint=('#c84a3a', '#3a9a92')[(zz > 0) ^ (q > 0)]) for q in (-1, 1) for zz, a in ((-3.9, 0), (-2.2, 180), (2.2, 0), (3.9, 180))]; [C.put('Room/TeaTable', q * .95, zz, 0, scale=.7) for q in (-1, 1) for zz in (-3.05, 3.05)]
        else:
            [C.put('Bunks', q * .98, zz, 0, scale=(.62, .92, .84), Cloth='Blanket') for q in (-1, 1) for zz in (-2.9, 2.9)]
        [C.lamp(0, 3.2, zz, WARM, 6, 1.3) for zz in (-2.6, 2.6)]; [C.put('HangLamps0', 0, zz, 0, up=3.95, scale=.55, loose=True, name='Sway') for zz in (-2.4, 2.4)]; C.air('AirHat%d' % (1 + i), .1, 3.0, .6, 30, 'Drift'); C.air('Starfall/PourPot', -.9, 2.4, -3.1, 0, 'Pour', Paint=p)
    R = zone(L, 'HighE2', LEDGE + 1.03); R.mark('depot', 34.6, -1.4, 270); [R.put('StationBench', 34.4, z, 90, scale=.8, Paint='#3a7a5a') for z in (-11.6 + 3, 5.4)]; R.put('StationClock', 34.9, 1.6, 270, scale=.9); R.put('Luggage1', 34.9, -6.0, 80, scale=.8); [L.lamp((34.4, LEDGE + 3.6, z), LAMP, 8, 1.2) for z in (-10, -1, 7)]
    # the mine's yard on the west ledge
    R = zone(L, 'HighW4', LEDGE); R.put('MineHead', -30.0, 61.6, 200, Glow='#ffd070*1'); [R.put('Sight/Track', -33.2 + .0 * k, 51.8 + 4 * k, 0, solid=0, scale=(.7, 1, 1)) for k in range(3)]; R.put('Street/OreCart', -33.2, 53.6, 90, dy=.18, solid=.85); R.put('Street/OreCart', -33.2, 57.4, 90, dy=.18, solid=.85); R.put('Street/Rubble0', -34.0, 63.6, 0, solid=.5); R.put('Street/Rubble1', -29.4, 65.4, 90, solid=.5); R.put('CrystalKiln', -29.4, 52.4, 270, scale=.8, Glow='#1c94c0*0.6')
    ne = [(-28.4, 44.9), (-28.3, 52.8)] + [(x - .6, z) for x, z in rough([(-27, 52.8), (-27.8, 60), (-28, 68)], .5, 3, 31)[1:-1]] + [(-28.6, 67.4)]; rail(L, 'HighW4', ne, LEDGE); scatter(R, street(R), (-35.4, 44.8), (-29, 67), ways=[([(-31.2, 42), (-31.2, 48.5), (-36, 48.5)], 1.9), ([(-31.2, 48.5), (-31.0, 57)], 1.2)], gap=1.25, most=20, seed=120); [R.put('Green/Crystals%d' % (k % 2), x, z, 50 * k, scale=1.4, Crystal='#80e0ff*0.8', Rock='#c8886a') for k, (x, z) in enumerate(((-35.0, 55.4), (-34.9, 60.4), (-31.8, 66.2)))]; [L.lamp((x, LEDGE + 1.6, z), GHOST, 7, 1.0) for x, z in ((-34.4, 56), (-32, 65))]


# ------------------------------------------------------------------ the roost: the cliff rooms' terraces, the camp on the south shoulders, the star-watcher's hut
def roost(L):
    Y = ROOST + .03; ext = land()
    for q, name in ((-1, 'RoostW'), (1, 'RoostE')):
        for c, (z0, z1) in enumerate(((-61.6, -36), (-36, -8.4), (20.4, 44))):
            R = zone(L, name + str(c), Y); ways = [([(q * 40.6, -64), (q * 40.6, -8), (q * 34.6, -6), (q * 34.6, 18), (q * 40.6, 21), (q * 40.6, 60)], 1.15)] + [([(q * 40.6, z + SLOT / 2), (q * 37.2, z + SLOT / 2)], 1.6) for a, st, z in WELLS if a == q and st == 2] + ([([(40.6, 37.4), (44.4, 36.9), (44.4, 21.6), (40.6, 21.2)], 1.0)] if q > 0 and c == 2 else [])
            holes = [(z - .3, z + SLOT + .3) for a, st, z in WELLS if a == q and st == 2]; ok = lambda x, z: not any(a < z < b and abs(x) < 47.6 for a, b in holes) and not (q > 0 and 23 < z < 35.2 and abs(x) < 45)
            for n, (a, z) in enumerate(CLIFF):
                if a == q:
                    ways.append(([(q * 40.6, z + CELL / 2 - q * DOOR[0]), (q * 45, z + CELL / 2 - q * DOOR[0])], 1.1)); m = z + CELL / 2
                    if z0 - 1 <= m < z1 + 1 and not any(h0 < m - 3 < h1 or h0 < m + 3 < h1 for h0, h1 in holes):
                        R.put('WashLine', q * 37.4, m + 1.0, 90, Fabric=HUES[n % 6], Paint=HUES[(n + 2) % 6]) if n % 3 == 0 else R.put('Starfall/Hammock', q * 38.0, m, 90, scale=.72, solid=.5, Fabric=HUES[n % 6], Paint=HUES[(n + 3) % 6], Rock='#c8886a') if n % 3 == 1 else R.put('Ramada1', q * 38.0, m, 90, scale=.8)
            scatter(R, terrace(R), (min(q * 36.5, q * 44.6), z0), (max(q * 36.5, q * 44.6), z1), ok=ok, ways=ways, gap=1.2, most=34, seed=140 + 5 * c + (q > 0)); moths(R, 5, (q * 40.6 - 3.6, z0 + 1), (q * 40.6 + 3.6, z1 - 1), (ROOST + 2, ROOST + 4.4), seed=150 + c + 5 * (q > 0)); [R.put('LampCrook', q * 43.6, z, 90 + 90 * q, scale=.9) for z in np.arange(z0 + 4, z1, 9.0) if ok(q * 43.6, z)]
        # the south shoulder
        g = 'Camp' + 'WE'[q > 0]; edge = rough([(-36, -62), (-36.5, -74), (-34, -84), (-26.5, -93), (-25.5, -104)], .8, 3, 21 if q < 0 else 23); E = [(-q * (x - .7), z) for x, z in edge]; E[0] = (q * 36.9, -62.6); E[-1] = (q * 26.4, -103.2)
        rail(L, g, E, ROOST); h = lambda x, z: ext.lift(x, z, ROOST, 'tsand'); R = zone(L, g, h); inx = lambda z: np.interp(z, [p[1] for p in edge[::-1]], [abs(p[0]) for p in edge[::-1]]); ok = lambda x, z: abs(x) > inx(z) + 1.6 and abs(x) < 44.4
        ways = [([(q * 40.6, -60), (q * 40.6, -70), (q * 39.6, -80)], 1.2)]
        if q < 0:                               # a camp, with the water tower over it
            R.put('WaterTower', -41.4, -97.4, 0, solid=.8, Paint='#c84a3a', Roof='Copper', Glow=GHOST + '*1'); R.put('StoryFire', -38.6, -84.6, 0, Glow='#ffb050*1'); R.mark('fire', -38.6, -84.6, 0, dy=.2, size=1.2); [R.put('Room/LogSeat', -38.6 + 2.5 * math.sin(a), -84.6 + 2.5 * math.cos(a), math.degrees(a) + 180, scale=1.2, solid=.9) for a in np.linspace(.55, math.tau - .98, 6)]; [R.mark('marsh', -38.6 + 1.7 * math.sin(a), -84.6 + 1.7 * math.cos(a), math.degrees(a)) for a in (.9, 3.0)]
            R.put('Tent1', -42.4, -78.6, 120, Fabric='#e0a030', Paint='#c84a3a'); R.put('Tent0', -42.8, -84.8, 90, Fabric='#3a9a92'); R.put('Tent0', -41.8, -90.4, 40, Fabric='#c84a3a'); R.put('ChuckWagon', -34.0, -92.4, 330, Paint='#c84a3a'); R.put('StewPot', -36.6, -89.6, 0); R.put('GuitarRack', -35.8, -81.0, 300, scale=.9); R.put('Starfall/ScopeSmall', -33.4, -87.6, 30, solid=.7); R.put('Bunks', -43.4, -72.2, 90); R.air('BandAir1', -36.2, ROOST + 2.4, -82.6, 210, 'Float', Glow='#1c94c0*0.6'); R.air('BandAir0', -40.4, ROOST + 2.3, -81.9, 160, 'Float', Glow='#1c94c0*0.6'); R.air('GhostFox0', -38.6, ROOST, -76.6, 0, 'Lope', Glow='#2094bc*0.6'); R.put('WindPump', -31.4, -99.6, 200, solid=.6, Paint='#c84a3a'); R.air('WindVanes', -31.4 - .75 * math.sin(math.radians(20)), ROOST + 9.0, -99.6 - .75 * math.cos(math.radians(20)), 200, 'Wheel', Paint='#c84a3a')
            ways += [([(-39.6, -80), (-38.6, -84.6)], 1.3), ([(-38.6, -84.6)], 3.4)]
        else:                                   # a garden of stones and cacti, a swing, a tub: somewhere quiet
            R.put('Starfall/SwingFrame', 38.4, -88.4, 330, solid=0, Leaf='#7aa858', Petal='#ff7a9a'); R.mark('swing', 38.4, -88.4, 330, paint='#c84a3a'); R.put('CopperTub', 42.0, -79.6, 270); R.put('Ramada1', 42.4, -72.4, 90); R.put('CushionPile0', 42.4, -72.4, 270, Paint='#e07aa8'); R.put('WindPump', 40.6, -98.2, 160, solid=.6, Paint='#3a9a92'); R.air('WindVanes', 40.6 + .75 * math.sin(math.radians(20)), ROOST + 9.0, -98.2 - .75 * math.cos(math.radians(20)), 160, 'Wheel', Paint='#3a9a92'); [R.put('GreatCactus%d' % (k % 5), x, z, k * 60, scale=1.15, Leaf=SKINS[k % 4], Petal=BLOOM[k % 5]) for k, (x, z) in enumerate(((34.6, -93.4), (43.2, -91.6), (37.2, -76.2), (43.4, -86.0), (30.8, -98.6)))]; [R.put('Hoodoo%d' % (k % 3), x, z, k * 80, scale=.8) for k, (x, z) in enumerate(((36.0, -99.8), (43.6, -103.0 + 2), (29.0, -101.8)))]; R.air('BloomAir', 37, ROOST + 2.4, -84, 0, 'Flutter', Petal='#ff7a9a'); R.put('DeckChair', 35.4, -84.0, 300, Paint='#5a6ad0'); R.put('DeckChair', 34.8, -86.0, 300, Paint='#c84a3a'); [R.air('DanceCactus%d' % (k % 2), x, h(x, z), z, 60 * k, 'Dance', Pot=POTS[k]) for k, (x, z) in enumerate(((39.6, -82.8), (41.4, -84.0), (40.8, -94.0)))]
            ways += [([(39.6, -80), (38.6, -85.4)], 1.2), ([(38.4, -86)], 1.6)]
        camp = {2.6: [('Hoodoo1', 1.8, .7, {})], 1.9: [('Hoodoo0', 1.4, .8, {}), ('Wreckage1', 1.7, .9, {})], 1.3: [('Scrub0', 1.25, 1.0, dict(Leaf='#7aa858')), ('Scrub1', 1.25, 1.0, dict(Leaf='#8ab84a', Petal='#ff7a9a')), ('GreatCactus2', 1.2, .8, dict(Leaf='#7aa858')), ('Scrub2', 1.25, 1.0, dict(Tuft='#e0b850')), ('Scrub3', 1.25, 1.0, dict(Leaf='#7aa858', Petal='#ffd060')), ('Scrub4', 1.25, 1.0, {})], .8: [('Green/Agave', .7, 1.1, dict(Leaf='#7aa858')), ('Green/Boulder1', .7, .6, dict(Rock='#c8886a')), ('Street/Barrel', .55, .9, {}), ('Green/PricklyPear0', .7, 1.0, dict(Leaf='#7aa858', Petal='#ff7a9a')), ('Street/Crate1', .7, .7, {})], .5: [('Green/Sage', .4, 1.0, dict(Leaf='#a8b880')), ('PaperLights', .45, .8, {}), ('Green/BarrelCactus', .4, 1.0, dict(Leaf='#7aa858', Petal='#ffd060'))]}
        scatter(R, camp, (min(q * 27, q * 44.4), -103), (max(q * 27, q * 44.4), -62.6), ok=ok, ways=ways, gap=1.35, most=60, seed=170 + (q > 0)); moths(R, 7, (q * 38.6 - 4.6, -100), (q * 38.6 + 4.6, -66), (ROOST + 2, ROOST + 4.6), seed=172 + (q > 0)); [L.lamp((q * x, ROOST + 2.8, z), LAMP, 9, 1.0) for x, z in ((41, -70), (37, -90))]
    # the north ends: a lookout over the mine's yard, and the star-watcher's
    rail(L, 'RoostW3', [(-36.6, 45.2), (-36.6, 67.2)], ROOST); R = zone(L, 'RoostW3', ROOST); R.put('Ramada0', -40.6, 63.0, 0); R.lounge(-40.6, 63.4, 180, rug=0, sides=(1, 1), Paint='#5a6ad0'); R.put('Starfall/ScopeSmall', -37.6, 58.6, 90, solid=.7); scatter(R, terrace(R), (-45, 45), (-37.4, 67), ways=[([(-40.6, 44), (-40.6, 58)], 1.2), ([(-40.6, 51 - 2.9), (-45, 51 - 2.9)], 1.1)], gap=1.25, most=20, seed=180); moths(R, 4, (-44, 46), (-38, 66), (ROOST + 2, ROOST + 4), seed=181)
    ne = [(27.7, 44.9), (27.7, 56)] + [(28.3, 62), (28.3, 67.2)]; rail(L, 'RoostE3', ne, ROOST); R = zone(L, 'RoostE3', ROOST); R.put('StarHut', 34.4, 61.8, 0, solid=True, Adobe='AdobeWhite', Paper='StarPaper', Floor='Parquet', Stone='CutStone', Trim='Timber', Wood='Timber', Paint='#5a48b0', Glow='#ffe080*1'); S = Place(L, 'RoomStars', ((34.4, ROOST, 61.8), 0), lambda x, z: .012, Paint='#5a48b0', Glow='#ffe080*1')
    S.put('Starfall/BigScope', 0, .5, 0, scale=.72, solid=.4); S.put('CushionPile0', -2.0, 1.4, 120, Paint='#8a5cf0'); S.put('Room/BookShelf1', 2.6, 1.4, 240, scale=.85, solid=.9); S.put('Starfall/GlobeBig', 2.2, -1.2, 0, scale=.6, solid=.7); S.put('Room/WritingDesk', -2.3, -.9, 70, scale=.85, solid=.9); S.air('Starfall/QuillAir', -2.1, 1.5, -.9, 60, 'Write'); S.lamp(0, 2.6, 0, '#c8a8ff', 7, 1.3); [S.air('Starfall/Firefly', 1.2 * math.sin(a), 3.4, 1.2 * math.cos(a), 0, 'Flutter', 1.0, Glow='#c8a8ff*1') for a in (0, 2, 4)]
    [R.put('Starfall/ScopeSmall', x, z, a, solid=.7) for x, z, a in ((29.4, 57.4, 270), (29.6, 51.2, 270))]; R.put('StationBench', 31.0, 53.4, 90, Paint='#5a48b0'); scatter(R, terrace(R), (28.4, 44.8), (45.2, 67), ok=lambda x, z: math.hypot(x - 34.4, z - 61.8) > 4.8, ways=[([(40.6, 43), (40.6, 58), (46, 58)], 1.8), ([(40.6, 54), (34.4, 54), (34.4, 58)], 1.3), ([(33, 40.8), (40, 44)], 1.3)], gap=1.35, most=26, seed=184); moths(R, 5, (30, 46), (44, 66), (ROOST + 2, ROOST + 4.4), glow='#c8a8ff*1', seed=185)
    # what people have nailed to the backs of the fronts below, for whoever walks along up here
    n = 0
    for name, (q, st, z0, z1, d) in ROOMS.items():
        top = top_line(name) if st < 3 else None
        if not top:
            continue
        up = NEXT[st]; w = size(name)[0]; X, Y_ = [p[0] for p in top], [p[1] for p in top]; g = (('HighW', 'HighE'), ('RoostW', 'RoostE'))[st - 1][q > 0] + str((0 if z1 <= -44 else 1 if z1 <= -7 else 2 if z1 <= 21 else 3) if st == 1 else (0 if z1 <= -36 else 1 if z1 <= 0 else 2)); L.group = g
        with L.at(*row(name)):
            for k, x in enumerate(np.arange(-w / 2 + 1.5, w / 2 - 1.2, 2.45)):
                t = min(np.interp(np.linspace(x - 1.05, x + 1.05, 9), X, Y_)) - up; pick = [c for c in ((13, 5, 0, 11, 7, 2, 10, 4, 15, 6, 3, 14, 1, 9)[(n * 5 + i) % 14] for i in range(14)) if fill.size('Archrock/WallThing%d' % c)[1][1] - fill.size('Archrock/WallThing%d' % c)[0][1] < t - .30]
                if t < .95 or not pick:
                    continue
                a, b = fill.size('Archrock/WallThing%d' % pick[0]); hh = b[1] - a[1]; n += 1; L.put('Archrock/WallThing%d' % pick[0], (float(x), up + max(.16 + hh / 2, min(1.55, t - .14 - hh / 2)) - (a[1] + b[1]) / 2, .315), 0, solid=0, Paint=HUES[n % 6], Fabric=HUES[(n + 2) % 6], Glow='#ffc860*0.8', Leaf='#7aa858', Cloth='Blanket')
    # round the arch's foot
    for q in (-1, 1):
        R = zone(L, 'Hang%s' % 'WE'[q > 0], ROOST); [R.put('Banquette' if k % 2 else 'PlankBench', q * 35.6, z, -90 * q, scale=.9) for k, z in enumerate((-4.4, 12.0 + 4.6))]; [R.put('Planter%d' % (k % 3), q * 32.1, z, 90, scale=.9) for k, z in enumerate((-7.6, 1.0, 9.4, 17.6))]; R.air('AirHat1', q * 34, ROOST + 2.3, 4, 0, 'Drift')


# ------------------------------------------------------------------ down in the river's bed
def bed(L):
    ext = land(); h = lambda x, z: ext.lift(x, z, BED, 'tbed'); hull = lambda x, z: abs(x) < 9.6 and -42 < z < 26 or abs(x) < 6 and -47 < z < 36
    R = zone(L, 'Bed0', h); R.mark('highnoon', 0, NOON, up=0); R.mark('noonpost', -9.2, NOON + 9.4, 0); R.put('Culvert', 0, -82.45, 0, solid=True, Stone='Rubble', Glow='#1c94c0*0.6'); L.put('Archrock/GhostRiver', (0, .34, 0)); R.mark('steam', 0, -80.4, 0, up=.2, r=3.4)
    [R.put('StationBench', q * 11.6, z, -90 * q, Paint=HUES[k]) for q in (-1, 1) for k, z in enumerate((-67, -59))]; [R.put('LampCrook', q * 11.0, z, 90 - 90 * q) for q in (-1, 1) for z in (-72, NOON, -54)]; R.put('BaitShed', -12.6, -74.6, 60, solid=True, Wall='SideTeal', Roof='Tin', Deck='Boardwalk', Paper='Boards', Trim='WhiteWood', Wood='Timber', Paint='#c84a3a'); R.put('Hoodoo1', 13.4, -76.4, 30); R.put('SandRaft', 13.0, -50.2, 60, Fabric='#3a9a92')
    ways0 = [([(0, NOON)], 10.4), ([(0, -72), (0, -80)], 1.4), ([(0, -52), (0, -44)], 1.8), ([(-9, -56), (-15.6, -55)], 1.4), ([(9, -52), (15.4, -33)], 1.3)]
    scatter(R, riverbed(R), (-17, -80.6), (17, -46.4), ok=lambda x, z: abs(x) < abs(np.interp(z, [p[1] for p in RIVER_W], [p[0] for p in RIVER_W])) - 1.4, ways=ways0, gap=1.3, most=64, seed=200)
    for c, (z0, z1) in enumerate(((-46, -12), (-12, 20))):
        R = zone(L, 'Bed%d' % (c + 1), h)
        for q in (-1, 1):
            scatter(R, riverbed(R), (min(q * 9.4, q * 16.4), z0), (max(q * 9.4, q * 16.4), z1), ok=lambda x, z: not hull(x, z) and abs(x) < 15.2, ways=[([(q * 12.4, z0 - 1), (q * 12.4, z1 + 1)], 1.0), ([(q * 10, -4.4), (q * 13, -4.4)], 1.2), ([(q * 10, 13.4), (q * 13, 13.4)], 1.2)] + ([([(q * 10, -2.8 if q < 0 else 14.8)], 1.9)] if c == 1 else []) + [([(q * 14.2, -6 + 18 * k) for k in (0, 1)][:1], 1.6), ([(q * 14.2, 12)], 1.6)], gap=1.12, most=46, seed=210 + 3 * c + (q > 0))
    # the practice ring
    R = zone(L, 'Bed3', h); R.mark('ring', 0, RING, up=0); n = 18; r = 9.5
    for k in range(n):
        a = math.tau * (k + .5) / n
        if abs(math.degrees(a) - 180) < 14 or min(abs(math.degrees(a)), 360 - math.degrees(a)) < 14:
            continue
        R.put('Fence', r * math.sin(a), RING + r * math.cos(a), math.degrees(a), scale=(1.10, 1, 1), solid=.95)
    R.put('CorralGate', 0, RING - r, 180, solid=0, Paint='#c84a3a', Glow='#ffd070*1'); R.put('CorralGate', 0, RING + r, 0, solid=0, Paint='#c84a3a', Glow='#ffd070*1'); R.mark('npc', -4.6, 34.6 + .4, 200, key='D'); R.put('SaddleRack', -7.4, 35.6, 40, Paint='#e0a030'); R.put('Sight/Trough', 6.6, 35.2, 20, solid=.9); R.mark('bronco', 8.8, 34.0 + .2, 160, paint='#3a9a92'); [R.put('Street/Hay', q * 6.4, z, a, scale=.9, solid=.9) for q in (-1, 1) for z, a in ((57.0, 30 * q),)]; [R.put('PlankBench', q * 11.4, z, -90 * q) for q in (-1, 1) for z in (47.4, 50.6)]
    scatter(R, riverbed(R), (-18.6, 30), (18.6, 60.2), ok=lambda x, z: not hull(x, z) and math.hypot(x, z - RING) > r + 1.2 and abs(x) < abs(np.interp(z, [p[1] for p in RIVER_W], [p[0] for p in RIVER_W])) - 1.6 and not (9 < abs(x) < 17.2 and 38.6 < z < 43), ways=[([(0, 35.4), (0, 33.6), (-8, 30.6)], 1.4), ([(0, 54.6), (0, 61)], 1.7), ([(0, 33.6), (8, 30.6)], 1.4), ([(-16, 25), (-13, 33), (-8, 34)], 1.2), ([(16, 40), (13, 34), (8, 32)], 1.2), ([(12.8, 34), (12.8, 57), (4, 59)], .9), ([(-12.8, 34), (-12.8, 57), (-4, 59)], .9)], gap=1.2, most=60, seed=220)
    # what the river remembers
    r_ = np.random.default_rng(9); R = zone(L, 'Spirits', 0)
    for k in range(34):
        z = -78 + 134 * k / 34; w = 15.5 if not -44 < z < 32 else 0; x = r_.uniform(-13, 13) if w else (r_.uniform(10.4, 14.4) * (1 if k % 2 else -1))
        if math.hypot(x, z - NOON) < 7 and k % 2:
            continue
        R.air('GhostFish%d' % (k % 3), x, r_.uniform(.7, 3.4), z, r_.uniform(-25, 25) + (180 if k % 5 == 0 else 0), 'School', r_.uniform(.9, 1.6), Glow=('#1c94c0*0.6', '#20a888*0.6', '#4a78d0*0.6')[k % 3])
    [R.air('GhostFish%d' % (k % 3), 0, 3.0 + .5 * (k * 7 % 5) - .8 * (k % 2), -10 + .37 * k, 0, 'Lap', (3.0 if k in (3, 12) else 1.4 + .25 * (k % 3)), Glow=('#1c94c0*0.6', '#20a888*0.6', '#4a78d0*0.6')[k % 3]) for k in range(20)]          # a shoal that goes up the river and down again, round the steamer
    [R.air('GhostFox0', x, h(x, z), z, 0, 'Lope', Glow='#2094bc*0.6') for x, z in ((-8.6, -76.0), (11.4, 58.0 - 5))]; [R.air('DustDevil', x, h(x, z), z, 0, 'Swirl', Glow='#ffd890*1') for x, z in ((8.4, -72.6), (-11.6, 38.4 - 3.4))]; [R.air('Roller', x, h(x, z) + .45, z, a, 'Tumble') for x, z, a in ((3.0, -76.0, 90), (-12.4, -28, 0), (12.4, 4, 0), (12.6, 52, 0))]
    [L.lamp((q * 12.4, 1.2, z), GHOST, 10, .9) for q in (-1, 1) for z in (-74, -36, -22, -8, 6, 18, 34, 56)]


# ------------------------------------------------------------------ on top of the steamer, and on the lookout
def aloft(L):
    from rooms_archrock import MAIN, UP1, UP2
    y = BED + MAIN + UP2 + .02; R = zone(L, 'TopDeck', y); R.put('HotTub', -4.9, 12.0, 180, Glow='#90f0ff*1', solid=0); L.group = 'TopDeck'
    [L.box((-4.9 + 1.42 * math.cos(a), y + .55, 12.0 + 1.42 * math.sin(a)), (.62, 1.12, .16), yaw=90 - math.degrees(a), name='Tub') for a in np.arange(14) * math.tau / 14 if not 4.3 < a < 5.2]; L.box((-4.9, y + .27, 12.0), (2.6, .54, 2.6), name='Tub'); R.put('PoolDisc', -4.9, 12.0, 0, dy=.86, scale=(1.32, 1, 1.32), solid=0, Water='Spring'); R.mark('steam', -4.9, 12.0, 0, dy=.9, r=1.2)
    [R.put('DeckChair', q * 6.2, z, -90 * q, Paint=HUES[k % 6], Fabric=HUES[(k + 2) % 6]) for q in (-1, 1) for k, z in enumerate((-15.4, -13.8, -12.2, -9.4, -7.8))]; [R.put('Room/TeaTable', q * 6.2, -10.8, 0) for q in (-1, 1)]; [R.put('Planter%d' % (k % 3), q * 5.0, z, 90, Petal=BLOOM[k % 5]) for q in (-1, 1) for k, z in enumerate((-18.2, 2.2, 5.6))]; R.put('Ramada1', 5.0, 13.8, 90, scale=.8); R.put('CushionPile0', 5.0, 13.8, 270, Paint='#c84a3a'); R.round_(5.0, 8.6, 3, 1.1, 'Room/SideChair', 'Room/RoundTable', Paint='#c84a3a')
    [R.put('Green/PotAgave', q * 7.0, z, 0, scale=1.3, Leaf='#7aa858', Pot=POTS[k % 5]) for q in (-1, 1) for k, z in enumerate((-20.4, -5.4, 0, 18.6))]; [R.put('PaperLights', q * 7.1, z, 0, scale=.9) for q in (-1, 1) for z in (-17, -3, 8, 15.4)]; None; moths(R, 8, (-6, -20), (6, 18), (y + 1.6, y + 4), seed=230); R.put('Starfall/ScopeSmall', 0, -31.6, 180, solid=.7); [L.lamp((q * 6, y + 2.6, z), LAMP, 8, 1.0) for q in (-1, 1) for z in (-14, 2, 14)]
    scatter(R, terrace(R), (-7.0, -31), (7.0, 19), ok=lambda x, z: not (abs(x) < 4.0 and -23.6 < z) and not (abs(x) < 6.6 and -33 < z < -24.4) and abs(x) < 7.2, ways=[([(q * 7.6, -11.9), (q * 5.0, -4), (q * 5.2, 20)], .8) for q in (-1, 1)] + [([(q * 8, 22.4), (0, 20)], 1.3) for q in (-1, 1)], gap=1.15, most=20, seed=231)
    # the foredeck and the promenades
    y = BED + MAIN + .02; R = zone(L, 'Foredeck', y); None; R.put('Capstan', 0, -37.4, 0, Paint='#c84a3a', solid=.8); [R.put('Street/Barrel', q * 3.4, -36.8, 0, solid=.85) for q in (-1, 1)]; [R.put('Street/RopeCoil', q * 2.2, -38.4, 0, scale=.8) for q in (-1, 1)]; [R.put('LampCrook', q * 2.4, -41.0, 90 - 90 * q, scale=.9) for q in (-1, 1)]; [R.put('PlankBench', q * 7.6, z, -90 * q, scale=.8) for q in (-1, 1) for z in (-10.6, -2.0, 6.4)]; R.air('Starfall/BroomSweep', 1.6, y, -34.6, 0, 'Sweep')
    # the lookout, fifty-five metres up
    from lay_archrock import STAIRS
    F = STAIRS['Crown']; yy = lambda x, z: CROWN + F.y(x, z - 6) + .02; R = zone(L, 'Crown', yy); R.put('Starfall/ScopeSmall', -9.4, -.2, 200, solid=.7); R.put('Starfall/ScopeSmall', 9.4, 12.2, 20, solid=.7); R.lounge(-6.4, 3.4, 0, rug=0, sides=(1, 1), Paint='#c84a3a'); R.put('Ramada1', 5.6, 9.6, 0); R.put('CushionPile0', 5.6, 9.8, 180, Paint='#5a6ad0'); R.put('CushionPile1', 6.9, 2.0, 200, Paint='#e07aa8'); R.put('BarrelSeat', 8.8, 1.2, 250); R.put('Room/TeaTable', 5.0, .8, 0); [R.put('DeckChair', x, 11.6, 0, Paint=HUES[k]) for k, x in enumerate((-9.0, -7.4, -5.8, -4.2))]; [R.put('StationBench', x, z, a, Paint='#3a9a92') for x, z, a in ((14.6, 6, 90), (-14.6, 6, 90))]; [R.put('Planter%d' % (k % 3), x, z, a, Petal=BLOOM[k % 5]) for k, (x, z, a) in enumerate(((-1.6, 12.3, 0), (1.6, 12.3, 0), (-10.4, 4.0, 90), (10.5, 8.8, 90)))]
    R.mark('balloon', 0, -2.85, 180, up=CROWN + .02, name='The Prairie Star'); R.put('SteamBell', 2.4, -.4, 180, scale=.7, solid=.6); [R.put('LampCrook', x, z, a, scale=.9) for x, z, a in ((-10.4, .4, 0), (10.2, 11.8, 180), (-2.6, -.6, 180), (-16.6, 2, 0), (16.6, 10, 180))]; [L.lamp((x, CROWN + 2.6, z), LAMP, 10, 1.1) for x, z in ((-6, 4), (6, 4), (0, 10), (-14, 6), (14, 6))]; [R.put('FlagLine', x, z, 0, up=CROWN + 3.4, solid=0, loose=True, name='Sway', Paint=HUES[k], Fabric=HUES[k + 1]) for k, (x, z) in enumerate(((-6.6, -.7), (6.6, 12.7)))]; [R.put('LampCrook', x, z, 0, scale=1.15) for x, z in ()]
    [R.air('Starfall/Kite%d' % k, x, CROWN + 9 + 2 * k, z, 200, 'Sway', 2.2) for k, (x, z) in enumerate(((-9, 14), (0, 18), (9, 15)))]; scatter(R, {1.3: terrace(R)[1.3], .8: terrace(R)[.8], .5: terrace(R)[.5]}, (-10.6, -.6), (10.6, 12.6), ways=[([(-17, 9.4), (-11, 9.4), (0, 6.4), (11, 2.6), (17, 2.6)], 1.1), ([(0, 6.4), (0, -2)], 1.2), ([(1, 2), (3.6, 2)], 1.0), ([(-10, -.2)], 1.4), ([(10, 12.2)], 1.4)], gap=1.3, most=12, seed=240); moths(R, 6, (-9, 0), (9, 12), (CROWN + 1.8, CROWN + 4), seed=241)


# ------------------------------------------------------------------ the picture house under the falls
def falls(L):
    L.group = 'Falls'
    for i in range(3):
        L.put('Archrock/Falls%d' % i, solid=True)
    L.put('Archrock/FallsGate', (0, 0, 61.2), 0, solid=True, Stone='Rubble', Trim='CutStone', Paint='#c84a3a', Glow='#ffd070*1'); L.mark('sign', (0, 7.2, 61.0), 0, text='The Falls', size=.9); L.put('Archrock/FallsScreen', (0, 5.7, SCREEN_Z), 0, solid=.9, Glow='#1c94c0*0.6'); L.mark('video', (0, 5.7, SCREEN_Z - .12), 180, name='Falls', w=16, h=9); L.mark('videopanel', (2.02, 2.7, 63.4), 270); L.mark('lampswitch', (-2.02, 2.7, 63.4), 90, group='Falls')
    R = zone(L, 'Falls', 0); n = 0; grotto(L)
    for k, (r, y) in enumerate(ROWS):
        rr = r + .75; step = math.degrees(2.62 / rr); b = -50.0
        while b < 50:
            x, z = rr * math.sin(math.radians(180 + b)), SCREEN_Z + rr * math.cos(math.radians(180 + b)); half = math.degrees(1.25 / rr)
            aisle = any(abs(b - a) < half + math.degrees(1.05 / rr) for a in (-42, -16, 16, 42)); inway = abs(x) < 3.6 and z < 69.4
            if not aisle and not inway:
                g = 'Falls%d' % (0 if b < -16 else 1 if b < 16 else 2); T = Place(L, g, HUB, lambda *_: y - .4); T.put('FallSeat%d' % ((n + k) % 2), x, z, b, Paint=HUES[(n * 5 + k) % 6], Fabric=HUES[(n + 2 * k) % 6], Cloth='Blanket'); n += 1
            b += step if not aisle else step * .3
    R = zone(L, 'Falls', -.4); [R.put('CushionPile%d' % (k % 2), x, z, 0, Paint=HUES[k], Fabric=HUES[k + 1]) for k, (x, z) in enumerate(((-6.6, 96.6), (6.6, 96.6), (-10.4, 98.8), (10.4, 98.8)))]; [R.put('GhostReed%d' % (k % 2), q * x, z, 40 * k, scale=1.3, Glow='#1c94c0*0.6') for q in (-1, 1) for k, (x, z) in enumerate(((13.6, 101.6), (15.2, 100), (11.8, 103.4), (17.0, 98.4)))]
    B = zone(L, 'Falls', BANK); B.put('SnackWagon', -20.5, 73.4, 200, Fabric='#e8604c', Paint='#c84a3a'); [B.mark('mug', -20.0 + .5 * k, 74.4, 0, dy=1.05) for k in (-1, 0, 1)]; B.put('Sight/TicketBooth', 20.0, 72.6, 160, solid=.9, Wall='SideRose', Roof='Shingles', Glass='#ffe0a0*1'); scatter(B, {1.9: [('Hoodoo0', 1.4, .9, {}), ('Hoodoo2', 1.6, 1.0, {})], 1.3: [('Scrub0', 1.25, 1.0, dict(Leaf='#7aa858')), ('GreatCactus1', 1.2, .9, dict(Leaf='#7aa858')), ('Scrub3', 1.25, 1.0, dict(Leaf='#7aa858'))], .8: [('Green/Boulder1', .7, .6, dict(Rock='#c8886a')), ('Green/Agave', .7, 1.1, dict(Leaf='#7aa858'))], .5: [('PaperLights', .45, .8, {}), ('Green/Sage', .4, 1, dict(Leaf='#a8b880'))]}, (-33, 67.4), (33, 92), ok=lambda x, z: math.hypot(x, z - SCREEN_Z) > ROWS[-1][0] + 4.6 and (abs(x) / 35) ** 2.6 + (max(0, z - 68) / 44) ** 2.6 < .72, ways=[([(-21.7, 64), (-19, 72), (-14, 74)], 1.4), ([(21.7, 64), (19, 72), (14, 74)], 1.4)], gap=1.4, most=36, seed=250)
    [L.lamp((x, y, z), c, r, s) for x, y, z, c, r, s in ((-22, BANK + 3, 73, LAMP, 11, 1.2), (22, BANK + 3, 73, LAMP, 11, 1.2), (0, 3.2, 63.4, LAMP, 8, 1.4), (-13, 3, 103, GHOST, 14, 1.2), (13, 3, 103, GHOST, 14, 1.2), (-20, 9, 88, '#ffb070', 18, .7), (20, 9, 88, '#ffb070', 18, .7), (0, 17, 84, '#c8a0ff', 26, .7))]
    A = zone(L, 'Falls', 0); [A.air('Starfall/CandleRing', x, y, z, 0, 'Drift', 1.5, Glow='#ffd890*1') for x, y, z in ((-15, 14, 78), (15, 14, 78), (0, 17, 76), (-24, 11, 82), (24, 11, 82))]; [A.air('GhostFish%d' % (k % 3), 26 * math.sin(a), 13 + 2 * math.sin(k * 2), 84 + 12 * math.cos(a), math.degrees(a) + 90, 'School', 1.5, Glow='#2094bc*0.6') for k, a in enumerate((-1.9, -1.2, 1.2, 1.9, 2.6, -2.6))]          # (all of it above or behind the rows: nothing in front of the picture)
    return n


def roof_at(x, z):
    """How high the alcove's roof is there."""
    from props_archrock import FALLS_N, FALLS_R
    q = 1 - (abs(x) / FALLS_R[0]) ** FALLS_N - (max(0, z - FALLS_Z) / FALLS_R[2]) ** FALLS_N; return BANK + FALLS_R[1] * max(0, q) ** (1 / FALLS_N)


def grotto(L):
    """What the falls left in there: the pool, falls that are only light now, crystals in the roof, and somewhere better to sit."""
    S = SCREEN_Z; L.group = 'Falls'; L.put('Archrock/Proscenium', (0, -.4, S), 0, solid=0, Cloth='Velvet', Copper='Copper', Glow='#ffd070*0.9', Paint='#c84a3a', Fabric='#e0b040'); [L.box((q * 12.1, 5, S + 1), (2.6, 12, 2.6)) for q in (-1, 1)]
    P = zone(L, 'Falls', -.4); L.group = 'Falls'; P.put('PoolDisc', 0, S - 6.6, 0, dy=.09, scale=(9.4, 1, 5.2), solid=0, Water='Water'); P.mark('steam', 0, S - 6.4, 0, dy=.2, r=6)
    for k in range(30):                         # stones round it, reeds, lights set down and forgotten
        a = math.tau * k / 30; x, z = 9.6 * math.cos(a), S - 6.6 + 5.4 * math.sin(a)
        if math.sin(a) > .78:
            continue
        P.put('Green/Boulder1', x, z, k * 47, scale=.36 + .12 * (k % 3), Rock=('#c8886a', '#b07458', '#d8a488')[k % 3], solid=0)
        if k % 3 == 0:
            P.put('GhostReed%d' % (k % 2), x * 1.06, S - 6.6 + (z - S + 6.6) * 1.1, k * 40, scale=.9, Glow='#1c94c0*0.6')
        elif k % 3 == 1:
            P.put('PaperLights', x * 1.13, S - 6.6 + (z - S + 6.6) * 1.2, k * 30, scale=.8)
    [P.put('Green/LilyPads%d' % (k % 2), x, z, k * 70, dy=.10, scale=1.0, solid=0, Leaf='#4a9a70', Petal='#a0d8ff') for k, (x, z) in enumerate(((-5.4, S - 4.6), (4.6, S - 8.4), (6.2, S - 5.0), (-2.6, S - 9.6), (-7.0, S - 7.6)))]; [P.air('SkyLamp', x, .35 + .1 * (k % 2), z, k * 50, 'Drift', .55, Glow='#ffb060*0.9') for k, (x, z) in enumerate(((-3.6, S - 5.6), (2.2, S - 6.4), (5.4, S - 7.4), (-6.2, S - 9.0), (.4, S - 9.6)))]
    # light coming down the walls, on to the ledges and over them
    for q in (-1, 1):
        for x, z, a, k, y0 in ((17.4, S - 1.4, 22, 1.0, BANK), (23.6, S - 6.4, 46, 1.1, BANK), (29.2, S - 14.6, 64, 1.0, BANK)):
            h = roof_at(x, z) - y0; L.put('Archrock/GhostFall', (q * x, y0 - .1, z), q * a, scale=(k, (h + .6) / 12, k), loose=True, name='Shimmer', Glow='#2094bc*0.55', Fabric='#125a78*0.45', Crystal='#86dcf0*0.7'); L.lamp((q * x * .96, y0 + 2.2, z - 2.0), GHOST, 11, 1.0); L.mark('steam', (q * x, y0 + .1, z - 1.0), 0, r=2.2)
    # crystals grown down out of the roof, and lanterns that went up and stayed
    r = np.random.default_rng(31)
    for k in range(34):
        w = .06 + .80 * ((k * .618) % 1); x = r.uniform(-.80, .80) * 35 * (1 - w ** 2.6) ** .385; z = FALLS_Z + 44 * w; y = roof_at(x, z)
        if y < BANK + 9.5:
            continue
        L.put('Green/Crystals%d' % (k % 2), (x, y + .15, z), 0, scale=r.uniform(1.3, 2.7), turn=(180 + r.uniform(-14, 14), r.uniform(0, 360), r.uniform(-14, 14)), solid=0, Crystal=('#58a8e8*0.55', '#a888f0*0.55', '#58d0b0*0.5', '#f0a870*0.5')[k % 4], Rock='#a86a52')
        if k % 4 == 0:
            L.lamp((x, y - 2.0, z), ('#70c0ff', '#b8a0ff', '#70e0c0', '#ffb888')[(k // 4) % 4], 13, .9)
    A = zone(L, 'Falls', 0); [A.air('SkyLamp', x, y, z, k * 40, 'Drift', r.uniform(.9, 1.4), Glow=('#ffb060*0.9', '#ffd080*0.9')[k % 2]) for k, (x, y, z) in enumerate([(r.uniform(-24, 24), r.uniform(12.5, 19), r.uniform(72, 96)) for _ in range(22)]) if y < roof_at(x, z) - 1.6]
    A.air('OldCatfish', 0, 16.4, 86, 90, 'Loop', .82, Paint='#1c6ca0*0.45', Fabric='#50b8c8*0.5', Glow='#ffd890*0.9', Crystal='#a0f0ff*0.9')
    [A.air('Starfall/Constel%d' % k, x, roof_at(x, z) - 1.5, z, a, 'Twinkle', 2.6, Glow='#ffe890*1') for k, (x, z, a) in enumerate(((-15, 82, 160), (13, 88, 200), (-3, 95, 180), (22, 78, 220)))]
    # boxes on the ledges: a sofa under a shade, turned to the picture
    B = zone(L, 'Falls', BANK)
    for q in (-1, 1):
        for k, (x, z) in enumerate(((28.6, 82.6), (25.6, 88.6), (21.4, 94.0))):
            a = math.degrees(math.atan2(0 - q * x, S - 3 - z)); f = (math.sin(math.radians(a)), math.cos(math.radians(a))); c = HUES[(k + (q > 0) * 3) % 6]; X, Z = q * x, z
            B.put('Ramada1', X, Z, a); B.put('HideSofa0', X - f[0] * .55, Z - f[1] * .55, a, Paint=c, Fabric=HUES[(k + 2) % 6]); B.put('WovenRug%d' % (k % 3), X + f[0] * .5, Z + f[1] * .5, a, dy=.012, scale=.8, solid=0); B.put('Room/TeaTable', X + f[0] * 1.0 + f[1] * .6, Z + f[1] * 1.0 - f[0] * .6, a, scale=.8); B.put('PaperLights', X + f[0] * 1.5 - f[1] * 1.0, Z + f[1] * 1.5 + f[0] * 1.0, a, scale=.8); B.put('CushionPile%d' % (k % 2), X + f[0] * 1.3 + f[1] * .2, Z + f[1] * 1.3 - f[0] * .2, a + 180, scale=.7, Paint=HUES[(k + 4) % 6], Fabric=c); L.lamp((X, BANK + 2.3, Z), LAMP, 6, .9)
        # up from the end of the rows
        rr = ROWS[-1][0] + .9; b = math.radians(180 - q * 50.4); x, z = rr * math.sin(b), S + rr * math.cos(b); T = Place(L, 'Falls', HUB, lambda *_: ROWS[-1][1] - .4); T.put('RowStep', x, z, q * 38, solid=0, Glow='#ffd070*0.9'); L.box((x, ROWS[-1][1] - .4 + .11, z), (1.5, .24, .9), yaw=q * 38)
    ledge = {1.9: [('Hoodoo0', 1.4, .9, {}), ('Hoodoo2', 1.6, 1.1, {}), ('Green/Crystals0', 1.3, 1.8, dict(Crystal='#58a8e8*0.55', Rock='#a86a52'))], 1.3: [('Green/Crystals1', 1.1, 1.4, dict(Crystal='#a888f0*0.55', Rock='#a86a52')), ('Scrub0', 1.25, 1.0, dict(Leaf='#7aa858')), ('GhostReed0', .9, 1.5, dict(Glow='#1c94c0*0.6')), ('TubDrums', 1.2, 1.0, {}), ('GreatCactus3', 1.2, .8, dict(Leaf='#7aa858', Petal='#ff7a9a')), ('Scrub3', 1.25, 1.0, dict(Leaf='#7aa858', Petal='#ffd060'))],
             .8: [('Green/Boulder1', .7, .6, dict(Rock='#c8886a')), ('Green/Agave', .7, 1.1, dict(Leaf='#7aa858')), ('GhostReed1', .7, 1.1, dict(Glow='#20a888*0.6')), ('Green/PricklyPear0', .7, 1.0, dict(Leaf='#7aa858', Petal='#ff7a9a'))], .5: [('PaperLights', .45, .8, {}), ('Green/Sage', .4, 1, dict(Leaf='#a8b880')), ('Green/BarrelCactus', .4, 1.0, dict(Leaf='#7aa858', Petal='#ffd060'))]}
    for q in (-1, 1):
        off = lambda x, z: math.degrees(math.atan2(abs(x), S - z)) > 55.5 and roof_at(x, z) > BANK + 2.6 and (abs(x) / 35) ** 2.6 + (max(0, z - 68) / 44) ** 2.6 < .80 and abs(x) > 13.8
        scatter(B, ledge, (min(q * 13, q * 34), 78), (max(q * 13, q * 34), S + 3), ok=off, ways=[([(q * 33, 80), (q * 29.4, 85.6), (q * 24.6, 92), (q * 19.6, 96.4)], .9)], gap=1.05, most=60, seed=300 + (q > 0)); moths(B, 6, (min(q * 15, q * 30), 80), (max(q * 15, q * 30), S - 2), (BANK + 1.8, BANK + 5), seed=310 + (q > 0))


# ------------------------------------------------------------------ the air over it all
def orbs(L):
    """Where the health and the mana start their rounds."""
    L.group = 'Sky'
    for k, (x, y, z) in enumerate(((-21.7, BANK, -50), (21.7, BANK, -30), (-21.7, BANK, 10), (21.7, BANK, 34), (-31, LEDGE, -40), (31, LEDGE, -48), (-40.6, ROOST, -34), (40.6, ROOST, 30), (8, LEDGE, -89), (4, BED, -76))):
        L.mark('orb', (x, y, z), 0, mana=k % 2)


def sky(L):
    R = zone(L, 'Sky', 0); R.air('Thunderbird', 58, 47, -10, 0, 'Round', 2.0, Paint='#5a48b0', Fabric='#3a9a92', Glow='#ffe080*1'); R.air('Thunderbird', -40, 40, 40, 200, 'Round', 1.3, Paint='#c84a3a', Fabric='#e0a030', Glow='#ffe080*1'); r = np.random.default_rng(12)
    L.put('Archrock/OldCatfish', (52, 78, 0), 0, 2.3, loose=True, name='Round', Paint='#1c6ca0*0.45', Fabric='#50b8c8*0.5', Glow='#ffd890*0.9', Crystal='#a0f0ff*0.9')
    for k in range(46):                         # lanterns let go
        a, d = r.uniform(0, math.tau), r.uniform(6, 34); R.air('SkyLamp', d * math.sin(a), r.uniform(24, 70), -20 + 1.9 * d * math.cos(a), r.uniform(0, 360), 'Drift', r.uniform(1.0, 1.7), Glow=('#ffb060*1', '#ffd080*1', '#ff9a70*1')[k % 3])
    [R.air('Starfall/BookFlock', x, y, z, a, 'Loop', 1.4) for x, y, z, a in ((16, 28, -40, 90), (-15, 31, 34, 300))]; [R.air('CardFlock', x, y, z, a, 'Loop', 1.5) for x, y, z, a in ((-13, 21, -66, 90), (14, 25, 26, 200))]; [R.air('Starfall/CarpetFly', x, y, z, a, 'Loop', 1.3, Cloth='#c84a3a') for x, y, z, a in ((17, 29, -8, 0), (-15, 26, -26, 180))]
    [R.air('Starfall/Constel%d' % (k % 5), 170 * math.sin(b), y, 4 + 210 * math.cos(b), math.degrees(b), 'Twinkle', s, Glow='#ffe890*1') for k, (b, y, s) in enumerate(((.2, 104, 14), (1.2, 96, 13), (2.4, 108, 14), (3.4, 94, 14), (4.4, 104, 13), (5.4, 98, 15)))]; [R.air('Starfall/Comet', x, y, z, a, 'Comet', 2.4, Glow='#ffe0c0*1') for x, y, z, a in ((120, 90, 60, 200), (-130, 96, -40, 80))]
    [L.mark('sparks', p, 0, r=q, colour=c) for p, q, c in (((0, 2, NOON), 10, '#8fe0ff'), ((0, 8, -20), 14, '#ffd890'), ((0, 2, RING), 10, '#ffd890'), ((0, LEDGE + 1, -92), 12, '#ffd890'))]; L.mark('aurora', (0, 60, 20), 0, r=70)


# ------------------------------------------------------------------ the ways out of town
def mouths(L):
    from props_archrock import GATES
    for i, (street, p, b) in enumerate(GATES):
        L.group = 'Mouth%d' % i; c, k = (('#f0dcb4', '#ffc070'), ('#d8a070', '#c8b0ff'), ('#c87840', '#ffb050'), ('#c84a3a', '#ffd080'), ('#7a6ad0', '#c0a0ff'), ('#6a8aa8', '#80e0e8'))[i]
        L.put('Archrock/Mouth%d' % i, p, b, Fabric=c, Glow={1: '#d8c0ff*0.8', 4: '#e8d0ff*1', 5: '#50c8c0*0.8'}.get(i, '#ffc860*0.9'), Crystal=('#40b0a0*0.5', '#a080ff*0.5', '#38b8a0*0.6', '#66d0ff*0.6', '#a890ff*0.7', '#50c8c0*0.6')[i], Copper='Copper', Stone='CutStone')
        with L.at(p, b):
            [L.box((q * 3.15, 2.4, -.55), (1.7, 5.4, 1.5)) for q in (-1, 1)]; L.lamp((0, 4.3, -2.2), k, 9, 1.5); L.lamp((0, 2.4, 2.6), k, 7, 1.0); [L.lamp((q * 2.9, 3.0, -2.6), k, 5, .8) for q in (-1, 1)]


def light(L):
    """The hour: an hour before dark. You see the sun low in the north under the arch as you arrive ('skysun'); the light it gives comes from further round and higher
    than that ('sun'), or a canyon this deep would have none: over the west rim, on to the steamer and the east bank. What it doesn't reach is violet, and has its lamps lit."""
    L.say('skysun', '352,12.5'); L.say('sun', '326,31'); L.say('sunlight', '#ffdcb6*1.14'); L.say('fill', '196,48'); L.say('filllight', '#8f86e6*0.42')
    L.say('sky', '#a29ce2'); L.say('horizon', '#c89c8e'); L.say('ground', '#70524a'); L.say('bounce', '#5a4696*0.34'); L.say('warm', '1.05,0.985,0.92')
    L.say('waterdeep', '#14586e'); L.say('watershallow', '#2f9cb4'); L.say('waterline', '#a8fbff'); L.say('wateralpha', '.17,.62'); L.say('waterwave', '.07,9')          # (only the river's ghost: you see its bed through it)


def outdoors(L):
    light(L)
    arrival(L); porches(L); banks(L); high(L); roost(L); bed(L); aloft(L); falls(L); sky(L); orbs(L); mouths(L)
