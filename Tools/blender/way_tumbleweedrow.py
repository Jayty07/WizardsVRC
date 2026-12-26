"""Tumbleweed Row (World 2, Lv 12-14): a frontier street that didn't fit its canyon, so it went up the sides and down the middle as well.

    the Row (0)          boardwalks and false fronts: Tumbleweed Sprites where the stage was robbed, the Penny Gang outside the bank
    the Wash (-4)        west, down in the dry river: the corral, and the gang's rustlers
    the Ledge (8)        east, up on the shelf: the stage line's yard. The Long Bridge goes from it over the Row to the tank stand (11), and down to the Wash
    the Back Lot (3.5)   north, where all three come together: the rest of the gang
    the Hideout (10)     through the horns, a box canyon with one way in: Bad Penny"""
from shapely.geometry import LineString, Point, Polygon

import ways
import ways_town as T
from ways import blob


def plan():
    w = ways.Way('TumbleweedRow', 'Tumbleweed Row', 2, W=252, H=312, sea=-15); w.tops = dict(country='Sand'); w.mouth(8, -142, 180, 0); D = dict(pave=4.9, top='Plank')
    w.floor('Row', 0, **D).round(8, -128, 12).road([(8, -126), (4, -96), (-8, -62), (-6, -24), (8, 10), (8, 40)], 19)
    w.floor('Wash', -4, pave=3.0, top='Sand').road([(-68, -94), (-80, -60), (-74, -22), (-82, 16)], 20)
    w.floor('Ledge', 8, **D).road([(74, -76), (86, -40), (82, 0), (68, 34)], 19)
    w.floor('Lot', 3.5, pave=3.6, top='Sand').road([(-46, 80), (-16, 74), (18, 78), (44, 88)], 20)
    w.floor('Hideout', 10, pave=3.2, top='Sand').round(-4, 127, 19.5, .05, 3)
    w.floor('Tank', 11, pave=0, body='deck', top='Plank').round(-36, -40, 5.6)
    w.floor('Shelf', 8 + ways.KERB, pave=0).round(109.2, -42, 9.6, .05, 5)
    w.stairs('WashSteps', 'Row', 'Wash', [(-4, -112), (-26, -118), (-48, -114), (-64, -98)], 7, rests=(.5,)); w.stairs('LedgeSteps', 'Row', 'Ledge', [(18, -122), (40, -120), (60, -108), (72, -84)], 8, rests=(.25, .5, .75)); w.stairs('LotSteps', 'Row', 'Lot', [(8, 44), (8, 74)], 9.5, rests=(.5,))
    w.stairs('WashUp', 'Wash', 'Lot', [(-82, 22), (-80, 46), (-64, 64), (-48, 76)], 7, rests=(.33, .66)); w.stairs('LedgeDown', 'Ledge', 'Lot', [(66, 40), (60, 60), (48, 80)], 7.5, rests=(.5,)); w.stairs('CanyonSteps', 'Lot', 'Hideout', [(-10, 78), (-8, 96), (-6, 116)], 10, rests=(.5,))
    w.bridge('LongBridge', 'Ledge', 'Tank', [(80, -34), (50, -37), (6, -39), (-32, -40)], 3.4, ys=[8.2, 9.6, 10.6, 11], look='timber'); w.bridge('TankWay', 'Tank', 'Wash', [(-38, -42), (-46, -46), (-52, -58), (-52, -74), (-66, -80)], 2.8, ys=[11, 7.2, 3.4, -.4, -3.8], look='timber')
    w.beat(1, 'Row', (0, .16, .42)); w.beat(3, 'Row', (0, .60, .98)); w.beat(2, 'Wash', (0, .03, .97)); w.beat(6, 'Ledge', (0, .03, .97)); w.beat(4, 'Lot', (0, .03, .97))
    return w


WALLS, ROOFS, PAINTS = ('BoardA', 'BoardB', 'BoardC', 'BoardD'), ('RoofA', 'RoofB'), ('#c8503c', '#3a8a92', '#e0a030', '#5a7a4a', '#8a4a6a')


def look(L):
    T.surfaces(L, road=('Hub/RoadDust', '#f0d0a4', 3.4), walk=('Terrain/DesertSand', '#f0d4a0', 3.0), wall=('Hub/Strata', '#f0c8a0', 4.0), rock=('Terrain/RedRock', '#f0b890', 6.0), lawn=('Terrain/DesertSand', '#f0d0a0', 3.6), yard=('Terrain/DesertSand', '#d8b088', 3.0), trim=('Street/Timber', '#d8a878', 1.8), wood=('Street/Timber', '#c89468', 1.4), court=('Terrain/WoodPlanks', '#d8b088', 2.4), path=('Terrain/DesertSand', '#d8b080', 3.2), Inlay=('Hub/SunPave', '#ffe8c0', 2.6), Plank=('Terrain/WoodPlanks', '#d0a478', 2.4), Step=('Terrain/WoodPlanks', '#d8b088', 2.0), Riser=('Street/Boards', '#a87c58', 1.4), Bed=('Terrain/RedRock', '#a87858', 4.0), Sand=('Terrain/DesertSand', '#f4d8a4', 3.4))
    for n, c in zip(WALLS, ('#e0c8a0', '#c8d8d0', '#e8b0a0', '#d8c0d0')):
        L.tile(n, 'Street/Clapboard', c, 2.6)
    for n, c in zip(ROOFS, ('#c88a68', '#a89888')):
        L.tile(n, 'Street/Shingles', c, 2.4)
    L.look.update(Glow='#ffd070*1', Fabric='#c84a3a'); L.wear(Rock2='WRock', Rock3='WWall', Cloth='Rugs')
    T.daylight(L, '236,34', '#ffe4b8*1.05', '#8ab4d8', '#f0c89c', '#a8785a', bounce='#e09868*0.28', fill='40,30', filllight='#a8b8e0*0.24')


GLOW = '#ffc860*1'
FRONT = [('Street/Barrel', dict(often=2)), ('Street/Crate0', {}), ('Street/Crate1', {}), 'Street/Sacks0', 'Street/Sacks1', ('Archrock/PlankBench', dict(often=2)), ('Archrock/RockChair', dict(often=2)), 'Street/WagonWheel', 'Street/BarrelRain', 'Green/PotCactus', 'Green/PotAgave', ('Archrock/SaddleRack', {}), ('Archrock/Luggage0', {}), ('Room/Keg', {}), ('Archrock/GoodsShelf0', dict(often=.6, sc=.8)), ('Archrock/Telegraph', dict(often=.4)), 'Street/HayLoad', ('Sight/CheckerTable', dict(often=.7, sc=.8))]
KERB = [('Sight/HitchRail', dict(often=2, sc=.8)), ('Street/Barrel', {}), 'Green/BarrelCactus', 'Green/PotCactus', ('Archrock/LampCrook', dict(often=.3, Glow=GLOW)), ('Sight/Trough', dict(sc=.8))]
RAIL = ['Green/PricklyPear0', 'Green/BarrelCactus', 'Green/Agave', ('Archrock/Fence', dict(often=.6)), 'Street/WagonWheel', 'Street/Barrel', ('Archrock/StationBench', dict(out=True)), 'Street/Crate0', ('Archrock/Scrub0', dict(solid=None)), ('Archrock/Scrub3', dict(solid=None)), ('Archrock/GreatCactus2', dict(sc=.8))]
LOT = [('Archrock/Scrub1', dict(any=True, solid=None)), ('Archrock/Scrub2', dict(any=True, solid=None)), ('Green/PricklyPear0', dict(any=True)), ('Green/Agave', dict(any=True)), 'Street/WagonWheel', 'Street/Cart', 'Street/Hay', ('Archrock/WashLine', dict(often=.6)), 'Street/Barrel', ('Archrock/Tent0', dict(often=.5, Fabric=PAINTS)), 'Street/Woodpile']
TREES = [('Land/Saguaro0', dict(any=True, solid=.3)), ('Land/Saguaro1', dict(any=True, solid=.3))]
CORRAL = [('Street/Hay', dict(often=2)), ('Archrock/HayMound0', {}), ('Archrock/HayMound1', {}), 'Sight/Trough', ('Archrock/Fence', dict(often=2)), 'Archrock/SaddleRack', 'Street/HayLoad', 'Street/WagonWheel', 'Archrock/TackWall', 'Street/Cart', ('Archrock/Bronco', dict(often=.6))]
GANG = [('Archrock/Tent0', dict(often=2, Fabric=PAINTS)), ('Archrock/Tent1', dict(often=2, Fabric=PAINTS)), 'Street/Crate0', 'Street/Crate1', 'Street/Barrel', 'Archrock/WagonTable', ('Archrock/StewPot', dict(Glow=GLOW)), ('Archrock/StoryFire', dict(Glow='#ff9a40*1.2')), 'Archrock/Safe', 'Archrock/WantedWall0', ('Archrock/ChuckWagon', dict(often=.6, Paint=PAINTS))]
AIR = [('Archrock/SkyLamp', 'Drift', dict(sc=(1.4, 2.4), Paint=PAINTS, Fabric=PAINTS, Glow=GLOW, high=(11, 26))), ('Starfall/Firefly', 'Twinkle', dict(sc=(.8, 1.4), high=(1.2, 6))), ('Starfall/Moth0', 'Flutter', dict(sc=(1.0, 1.8), Paint=('#ffd070', '#ff9a6a', '#ffffff')))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors; np = __import__('numpy')
    w.person('H', -4.6, -133.6, 60); w.person('L', -9.0, 4.6, 110); w.person('P', -92.4, -56, 90); w.mark('stop', 21.4, -133.0, 285, room=2.0)
    w.thing('M', (-22.0, -56, 90), (9.2, -80.4, -80), (-65.6, -40, -90), (98.4, -36, -95)); w.thing('T', (16.0, 47.4, 135), (26.8, 93.1, 60), (-1.2, 86.7, 75)); w.thing('X', (-6, 112, 0)); w.thing('C', (12.4, 138.6, 215)); w.cache((112.2, -46.6, 300)); w.tower(-6, 136.5, 180, 4.6, 10.4); w.find_spots(); w.pave(6)

    def pieces(w, d):
        L.group = 'Yards'; put = lambda m, x, z, t, sc=1.0, y=None, solid=.85, r=2.0, **k: (L.put(m, (x, float(w.height(np.array([x]), np.array([z]))[0]) if y is None else y, z), t, sc, solid=solid, **k), d.hold((x, z), r))
        L.put('Ways/HornGate', (-7.4, 3.5, 99.4), 184, 1.0, solid=None, Glow='#ffc050*1.3'); [L.box((-7.4 + q * 11.4, 8, 99.4 - q * .8), (2.6, 10, 2.6), name='Horn') for q in (-1, 1)]; [L.lamp((-7.4 + q * 6, 11, 96), '#ffb850', 18, 1.6) for q in (-1, 1)]; d.hold((4.4, 99), 2.6); d.hold((-19, 99.8), 2.6)
        put('Sight/Stagecoach', 15.6, -112.4, 205, 1.1, 0, r=3.6, Glow=GLOW); put('Sight/TrainWheel', 12.0, -108.4, 60, .8, 0, None, 1.4)
        c = F['Tank'].R.centroid; put('Archrock/WaterTower', c.x, c.y, 30, .9, 11, .9, 2.8, Paint='#c8503c', Glow=GLOW)
        put('Archrock/WindPump', 118.4, -36, 200, 1.0, None, .5, 1.8); put('Archrock/WagonBalloon', 52, 6, 40, 1.0, None, None, 5, Fabric='#e0a030', Paint='#c8503c')
    S = dict(storeys=(0, 2), gap=.10, wide=(7.0, 9.2)); B = dict(storeys=(0, 1), gap=.45, lot=(4, 9))
    d = T.dress(w, 'Front', WALLS, ROOFS, PAINTS, FRONT, KERB, RAIL, LOT, TREES, courts=dict(Shelf=(LOT + RAIL[:4], 1.8)), lamp='Archrock/LampCrook', over=dict(Row=S, Ledge=S, Wash=B, Lot=B, Hideout=None, Shelf=None), rail='split', wood=['Land/Saguaro0', 'Land/Saguaro1', 'Archrock/Hoodoo0', 'Archrock/Hoodoo1', 'Archrock/Hoodoo2', 'Archrock/Scrub1', 'Archrock/Scrub4', 'Green/PricklyPear0'], n_wood=210, glow=GLOW, light='#ffc070', behind=dict(storeys=(0, 1), most=46, keep=.6), bits=['Archrock/WallThing%d' % i for i in range(12)], flags=['Castle/Pennant'], hang=dict(climb=0, box=.10, Paint=PAINTS), strings_=[('Archrock/PaperLights', dict(Paint=c, Glow=GLOW, Fabric=c)) for c in ('#c8503c', '#3a8a92', '#e0a030')], lit=('#ffd080', 13, .8), air=AIR, n_air=110, before=pieces, seed=7, share=.9, rise=((13.5, 6.0), (24.0, 13.0), (34.0, 21.0)))
    f = F['Wash']; d.scatter(f.V.intersection(Polygon([(-104, -42), (-80, -42), (-80, 12), (-104, 12)])), -4 + ways.KERB, CORRAL, 1.6, 16, group='Yards', edge=.0); f = F['Hideout']; d.scatter(f.V, 10 + ways.KERB, GANG, 2.0, 22, group='Yards', edge=.05)
    L.group = 'Air'; L.mark('mist', (-78, -3.4, -40), 0, r=20, colour='#e8c090'); L.mark('sparks', (-6, 12, 122), 0, r=3, colour='#ffb050'); w.close('desert', -15); return w
