"""Copperbottom Mine (World 2, Lv 16-18, a dungeon): sixty years of going down after copper. The camp in the sun, then everything under the mountain.

    the Camp (0)             Nell Harlan's, and what's come up out of the ground after her: Tommyknockers, Hollowed Miners
    the Main Gallery (-7)    in at the mole's mouth and down the incline
    the West Gallery, the East Gallery (-14)   round either side of the shaft: miners trapped at the ends of them; Ore Golems on the east
    the Shaft (-14)          the works: armour racks, engines, holes that go further than anybody has. The Trestle comes through the rock from the Main Gallery and crosses it to the powder loft (-6.5)
    the Smelter (-22)        the bottom of the mountain: Foreman Grist"""
from shapely.geometry import LineString, Point, Polygon

import numpy as np

import ways
import ways_town as T
from ways import at, blob, length, polar, yaw


def plan():
    w = ways.Way('CopperbottomMine', 'Copperbottom Mine', 2, W=260, H=320, sea=-30, margin=26); w.tops = dict(country='Sand'); w.mouth(84, -150, 180, 0); C = dict(pave=4.0, top='Yard', cave=True)
    w.floor('Camp', 0, pave=3.6, top='Sand').round(84, -136, 12).road([(84, -134), (72, -122), (36, -122), (-2, -124), (-40, -120), (-76, -110)], 20)
    w.floor('Main', -7, **C).road([(-54, -58), (-4, -64), (48, -57)], 20)
    w.floor('West', -14, **C).road([(-88, -22), (-97, 10), (-86, 44)], 20)
    w.floor('East', -14, **C).road([(84, -20), (95, 12), (84, 46)], 20)
    w.floor('Shaft', -14, **C).round(0, 2, 22, .04, 5).road([(-18, 4), (-84, 6)], 6.5, 'flat').road([(18, 4), (82, 6)], 6.5, 'flat')
    w.floor('Smelter', -22, **C).round(0, 98, 23, .03, 6).shape([(-5.6, 112), (5.6, 112), (5.6, 131.6), (-5.6, 131.6)]).nopave(Polygon([(-11, 124.4), (11, 124.4), (11, 140), (-11, 140)]))
    w.floor('Loft', -6.5, pave=0, body='deck', top='Plank').round(-17.4, 19.5, 4.8)
    w.floor('Powder', -14 + ways.KERB, pave=0, cave=True).round(116.4, 14, 8.4, .04, 4); w.floor('Claim', ways.KERB, pave=0).round(-60.6, -131.8, 8.4, .05, 9)
    w.stairs('Mouth', 'Camp', 'Main', [(-4, -118), (-4, -66)], 11, kind='ramp', top='Path', cave=True); w.daylight(Polygon([(-60, -140), (60, -140), (60, -98), (-60, -98)]))
    w.stairs('WestIncline', 'Main', 'West', [(-60, -58), (-76, -52), (-86, -40), (-89, -24)], 8, rests=(.5,), cave=True); w.stairs('EastIncline', 'Main', 'East', [(54, -57), (72, -50), (82, -38), (85, -22)], 8, rests=(.5,), cave=True); w.stairs('ShaftSteps', 'Main', 'Shaft', [(0, -58), (0, -18)], 9, rests=(.33, .66), cave=True); w.stairs('LastSteps', 'Shaft', 'Smelter', [(0, 20), (0, 78)], 10, rests=(.33, .66), cave=True)
    w.bridge('Trestle', 'Main', 'Loft', [(30, -52), (26, -30), (14, -6), (-2, 10), (-14, 18)], 3.0, ys=[-6.8, -6.5, -6.5], look='timber', cave=True)
    w.beat(1, 'Camp', (0, .20, .48)); w.beat(2, 'Camp', (0, .60, .96)); w.beat(6, 'Main', (0, .03, .97)); w.beat(3, 'West', (0, .04, .96)); w.beat(4, 'East', (0, .04, .96)); w.beat(5, 'Smelter', [(9 * a, 98 + 9 * b) for a, b in ((1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87))], True); w.inner = {3, 4, 5, 6}
    w.hill(Polygon([(-120, -106.4), (120, -106.4), (120, -72), (60, -84), (-60, -84), (-120, -72)]), 17, near=2.4); w.hill(Polygon([(-34, -106.4), (28, -106.4), (28, -70), (-34, -70)]), 21, near=1.2)
    return w


def look(L):
    T.surfaces(L, road=('Terrain/Dirt', '#c8a088', 3.2), walk=('Terrain/Dirt', '#d8b090', 3.0), wall=('Street/Boards', '#b08860', 1.8), rock=('Terrain/MountainRock', '#c89c80', 5.0), lawn=('Terrain/DesertSand', '#e8c498', 3.6), yard=('Terrain/Dirt', '#b89078', 2.6), trim=('Street/Timber', '#c89868', 1.6), wood=('Street/Timber', '#b08058', 1.4), court=('Terrain/WoodPlanks', '#c8a078', 2.4), path=('Terrain/WoodPlanks', '#b89070', 2.6), Inlay=('Terrain/Cobble', '#d8b898', 2.0), Step=('Terrain/WoodPlanks', '#c8a07c', 2.0), Riser=('Street/Boards', '#8c6a50', 1.2), Bed=('Terrain/MineRock', '#a88870', 4.0), Sand=('Terrain/DesertSand', '#e8c498', 3.4), Plank=('Terrain/WoodPlanks', '#c09870', 2.4), Soil=('Terrain/MineRock', '#d0a890', 4.0))
    for n, c in zip(('BoardA', 'BoardB'), ('#c8a888', '#a89080')):
        L.tile(n, 'Street/Clapboard', c, 2.6)
    L.tile('RoofA', 'Street/Corrugated', '#c8a088', 2.4); L.tile('Deep', 'Terrain/MineRock', '#a08070', 3.0); L.wear(Deep='Deep', Rock2='WRock', Rock3='WWall', Cloth='Rugs', Plate='Deep'); L.look.update(Glow='#ffc068*1.1', Ore='#ff8a40*0.7', Crystal='#5ae0c8*0.8')
    T.daylight(L, '232,24', '#ffd09c*0.95', '#8a88a8', '#e8a878', '#8a6450', bounce='#d08050*0.26', fill='60,30', filllight='#8a90c0*0.22')


GLOW, ORE, GEM = '#ffc068*1.1', '#ff8a40*0.7', '#5ae0c8*0.8'
FRONT = [('Street/Barrel', dict(often=2)), 'Street/Crate0', 'Street/Crate1', 'Street/Sacks0', ('Archrock/PlankBench', dict(often=1.5)), 'Street/OreCart', 'Street/Woodpile', 'Street/WagonWheel', 'Archrock/OreShelf', 'Archrock/DigBench', 'Room/Keg']
KERB = [('Archrock/LampCrook', dict(often=.4, Glow=GLOW)), 'Street/Barrel', 'Street/Crate0', 'Street/OreCart', 'Green/PotCactus']
RAIL = ['Street/Barrel', 'Street/Crate0', 'Street/Crate1', 'Street/OreCart', 'Street/Woodpile', ('Archrock/Scrub0', dict(solid=None)), ('Archrock/PlankBench', dict(out=True)), 'Street/Rubble0']
DARK = [('Pit/Mite0', dict(often=1.5)), ('Pit/Mite1', dict(Glow=GLOW)), ('Pit/Mite2', dict(Crystal=GEM, Glow=GLOW)), ('Pit/Caps0', dict(often=1.5, solid=None, Crystal=GEM, Ore=ORE)), ('Pit/Caps1', dict(often=1.5, solid=None, Crystal=GEM, Ore=ORE)), ('Pit/Heap0', dict(Ore=ORE, Crystal=GEM)), ('Pit/Heap1', dict(Glow=GLOW)), ('Pit/Heap2', dict(Glow=GLOW)), 'Street/Barrel', 'Street/Crate1', ('Pit/Cart0', dict(Ore=ORE)), ('Pit/Cart2', dict(Glow=GLOW))]
CAMP = [('Archrock/Tent0', dict(often=2, Fabric=('#c8a070', '#a87858'))), ('Archrock/Tent1', dict(often=1.5, Fabric=('#c8a070', '#a87858'))), 'Street/Crate0', 'Street/Crate1', 'Street/Barrel', ('Archrock/StewPot', dict(Glow=GLOW)), 'Street/OreCart', 'Archrock/DigBench', 'Street/Woodpile', ('Pit/Heap1', dict(Glow=GLOW))]
FACE = [('Pit/Face0', dict(Ore=ORE)), ('Pit/Face1', dict(often=2.5, lit=True, Glow=GLOW)), ('Pit/Face2', dict(often=1.6, lit=True, Glow=GLOW)), ('Pit/Face3', dict(often=1.4, Glow=GLOW, Ore=ORE, Crystal=GEM)), ('Pit/Face4', dict(often=1.4, lit=True, Glow=GLOW, Ore=ORE)), ('Pit/Face5', dict(often=1.2, Crystal=GEM)), ('Pit/Face6', dict(Ore=ORE)), ('Pit/Face7', {}), ('Pit/Face8', dict(often=1.2, Glow=GLOW, Crystal=GEM)), ('Pit/Face9', dict(often=.4, Glow=GLOW))]
AIR = [('Starfall/Firefly', 'Twinkle', dict(sc=(1, 1.7), high=(1.2, 7), Glow='#5ae0c8*1.2')), ('Starfall/Firefly', 'Twinkle', dict(sc=(1, 1.6), high=(1.2, 7))), ('Starfall/Moth2', 'Flutter', dict(sc=(1.0, 1.8), high=(3, 8)))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors; cave = [f for f in F.values() if f.cave]
    w.person('N', 14.0, -110.6, 190); w.person('O', -20.0, -110.2, 170); w.thing('M', (-73.6, 47, 250), (74.4, 48, 110), (107.4, 5.6, -80)); w.thing('W', (0, 2, 0)); w.thing('J', (-19.6, 86.4, 60), (19.6, 86.4, -60)); w.cache((119.6, 18.6, 215)); w.dig(-62.6, -134, 30)
    w.L.mark('innerstart', (-4, -7, -66), 0); w.L.mark('exit', (-13.4, -7 + ways.KERB, -76.0), 0); w.L.mark('exit', (22.6, -22 + ways.KERB, 109.6), 245); w.find_spots(); w.pave(8, runner=None)

    def pieces(w, d):
        L.group = 'Yards'; H = lambda x, z: float(w.height(np.array([x]), np.array([z]))[0])
        L.put('Pit/Portal', (-4, .0, -101.4), 180, (1.02, 1, 1), solid=True, Glow=GLOW); w.walked.add('Pit/Portal'); L.lamp((-4, 7, -110), '#ffb860', 18, 1.8); L.lamp((-4, 6, -94), '#ffb860', 16, 1.4)
        L.put('Pit/Headframe', (-4, 20.6, -88), 180, 1.1, solid=None, Glow='#ffc068*1.4'); L.lamp((-4, 44, -90), '#ffd080', 50, 1.4)
        L.put('Pit/Smelter', (0, -22, 129.0), 180, 1.25, solid=.9, Glow='#ff7a28*1.4', Ore='#ff8a30*1.2'); L.lamp((0, -16, 118), '#ff7a30', 30, 3.0); L.lamp((0, -19, 112), '#ff9a40', 16, 1.6); d.hold((0, 124), 5)
        for m, x, z, t, r, k in (('Pit/Stamps', -14.6, -9.6, 50, 3.0, dict(Ore=ORE, Glow=GLOW)), ('Pit/Pump', 15.6, -8.0, -55, 3.6, dict(Glow=GLOW, Crystal=GEM)), ('Pit/Nugget', 16.0, 15.6, 230, 2.8, dict(Glow=GLOW, Ore=ORE)), ('Pit/Winze', -2.0, 3.0, 20, 2.6, dict(Glow='#ff9a40*1.2', Ore=ORE)), ('Pit/Geode', -101.6, 30, 95, 3.0, dict(Crystal=GEM, Ore=ORE)), ('Pit/Loco', -9.4, -19.6, 5, 1.8, dict(Glow=GLOW))):
            f = w.floor_at(x, z, 'ground'); L.group = 'Yards'; L.put(m, (x, w.y(x, z, f.name) if f else -14, z), t, 1.0, solid=.8, **k); d.hold((x, z), r)
        for q, f in ((polar((0, 2), 19.4, a), F['Shaft']) for a in (40, 215, 318)):
            m = 'Pit/Column%d' % (int(q[0]) % 3); y = w.y(*q, f.name)
            if y is not None and d.free(q, 2.0) and not d.no.contains(Point(q)):
                k = (w.lid.at(*q) - y + 1.2) / 12.0; L.put(m, (q[0], y, q[1]), 30, (1, k, 1), solid=None, Glow=GLOW, **({'Crystal': GEM} if m.endswith('0') else {})); L.box((q[0], y + 5, q[1]), (2.6, 10, 2.6), name='Column'); d.hold(q, 2.3)
        for q, p in w.bores():                              # lamplight along the trestle's own way through the rock
            for s in np.arange(4.0, q.L, 7.5):
                (x, z), _d = at(q.line, s); p.buffer(.5).contains(Point(x, z)) and L.lamp((x, q.y(s) + 2.6, z), '#ffb060', 10, 1.5)
        for f in cave:                                      # shored rock, side tunnels, seams: then timber across, lamps on wheels, stone hanging
            T.panels(w, f, FACE, (.5, 5.0), share=.85, seed=len(f.name), lamp=('#ffb860', 11, 1.5), sink=-.35)
        w.walked |= {'Pit/Set0', 'Pit/Set1', 'Pit/Track0'}; g = np.random.default_rng(3)
        for f in (F['Main'], F['West'], F['East']):
            l = f.lines[0]; m = length(l); s = 5.0
            while s < m - 4:
                p, u = at(l, s); L.group = 'Ribs'; L.put('Pit/Set1', (p[0], f.y, p[1]), yaw(u), (28.0 / 24, 1.0, 1), solid=None, Glow=GLOW); [L.box((p[0] + u[1] * q * 12.2, f.y + 5, p[1] - u[0] * q * 12.2), (1.0, 10, 1.0), yaw=yaw(u), name='Post') for q in (-1, 1)]; [d.hold((p[0] + u[1] * q * 12.2, p[1] - u[0] * q * 12.2), .9) for q in (-1, 1)]; L.lamp((p[0], f.y + 8.4, p[1]), '#ffc070', 17, 1.5); s += 15.5
            for k in range(int(m / 8.0) + 1):               # the railway, flat enough to fight on
                p, u = at(l, 8.0 * k + 1.5); L.group = 'Rails'; L.put('Pit/Track0', (p[0], f.y, p[1]), yaw(u), (1, .55, 1))
        for x, z, f in ((0, 2, 'Shaft'), (-10, 98, 'Smelter'), (10, 98, 'Smelter'), (-50, 5, 'Shaft'), (50, 5, 'Shaft')):
            y = F[f].y + (8.2 if abs(x) < 40 else 7.4); L.group = 'Ribs'; L.put('Pit/Hang', (x, y, z), 20 * x, 1.0, solid=None, Glow=GLOW); L.lamp((x, y - .5, z), '#ffc070', 22, 1.9)
        hang = 0
        for x, z in g.uniform((-116, -96), (124, 126), (900, 2)):
            if hang < 70 and any(f.A.buffer(-1.0).contains(Point(x, z)) for f in cave) and d.free((x, z), -1e9):
                hang += 1; L.group = 'Roof'; L.put('Pit/Tite%d' % (0 if hang % 4 else 2 if hang % 8 else 3), (x, w.lid.at(x, z) + .5, z), g.uniform(0, 360), g.uniform(.7, 1.25), solid=None, **({'Crystal': GEM, 'Ore': ORE} if hang % 4 == 0 and hang % 8 else {}))
    B = dict(storeys=(0, 1), gap=.35, lot=(4, 8))
    d = T.dress(w, 'Front', ('BoardA', 'BoardB'), ('RoofA',), ('#c8603c', '#3a8a92', '#e0a030'), FRONT, KERB, RAIL, [('Archrock/Scrub1', dict(any=True, solid=None)), 'Street/OreCart', 'Street/Crate0', 'Street/Woodpile', 'Street/Rubble0', 'Street/Cart'], [('Land/Saguaro0', dict(any=True, solid=.3))], courts=dict(Loft=(['Street/Barrel', 'Sight/BlastBarrel', 'Street/Crate0'], 2.2), Powder=(['Sight/BlastBarrel', 'Street/Barrel', ('Pit/Heap1', dict(Glow=GLOW)), 'Street/Crate1', ('Pit/Caps0', dict(solid=None, Crystal=GEM))], 1.7), Claim=(CAMP[2:], 1.8)), lamp='Archrock/LampCrook', over=dict({n: None for n in F if n != 'Camp'}, Camp=B), rail='split', wood=['Land/Saguaro0', 'Land/Saguaro1', 'Archrock/Hoodoo0', 'Archrock/Hoodoo1', 'Archrock/Scrub1', 'Pit/Butte0', 'Pit/Butte1'], n_wood=90, glow=GLOW, light='#ffc070', near=False, bits=['Archrock/WallThing%d' % i for i in range(12)], hang=dict(climb=0, box=0), air=AIR, n_air=150, before=pieces, seed=9, share=.9, rise=((12.5, 5.0), (22.0, 11.0)))
    for f in cave:
        if f.pave:
            d.rails(f, DARK, (3.0, 8.0), kinds=('bank',), inset=1.5)
    d.scatter(F['Camp'].V.intersection(blob(84, -136, 17)), ways.KERB, CAMP, 1.8, 10, group='Yards', edge=.05)
    L.group = 'Air'
    for x, y, z, r in ((-90, -13, 10, 12), (90, -13, 12, 12), (0, -13, 2, 14), (0, -21, 98, 14), (0, -6, -62, 14)):
        L.mark('pollen', (x, y + 3, z), 0, r=r, colour='#ffd0a0'); L.mark('fireflies', (x, y, z), 0, r=r)
    L.mark('sparks', (0, -18, 122), 0, r=3, colour='#ff8a30'); w.close('desert', -30); return w
