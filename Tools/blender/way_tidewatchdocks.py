"""Tidewatch Docks (World 1, Lv 7-9): a fishing town stacked up over a square harbour, its piers stood on piles in the bay.

    the Quay (0)          straight along the water, the harbourmaster's end to the south: smugglers and crabs
    Fenwick's Pier (-1.2) the south pier: nets, and an old diving bell at the end of it
    the Crab Pier, the Far Pier (-1.2)   out in the bay: crabs. The Marrow lies between them, and a gangway goes up one side of her and down the other
    Netloft Row (7)       up the Herring Steps, between the warehouses: thugs
    the Cooperage (12.5)  the top of the town: Selwyn's own yard; the Jib Walk goes from it over the Quay to the crane stage (9.5)
    Grell's Yard (3.5)    the north end of the quay: his gang, and the big warehouse with its tower; the Slip goes back down to the Far Pier"""
from shapely.geometry import LineString, Point, Polygon

import ways
import ways_town as T
from props_ways import brig_deck
from ways import blob

SHIP = (37.0, 13.4)          # the middle of the brig's deck


def plan():
    w = ways.Way('TidewatchDocks', 'Tidewatch Docks', 1, W=256, H=312, sea=-4.3); w.tops = dict(country='Lawn'); w.mouth(-30, -136.5, 180, 0); D = dict(pave=3.0, body='deck', road='Deck', top='Plank')
    w.floor('Quay', 0).round(-30, -122, 12).road([(-30, -122), (-30, -96), (-29, -40), (-31, 10), (-30, 58)], 19)
    w.floor('Fenwick', -1.2, **D).road([(-8, -84), (30, -84), (58, -80)], 9).round(68, -77, 11.5)
    w.floor('Crab', -1.2, **D).road([(-7, -20), (40, -20), (84, -24)], 18)
    w.floor('Far', -1.2, **D).road([(-7, 48), (34, 48), (66, 42), (90, 22)], 18)
    w.floor('Ship', 1.9, pave=0, body='deck', top='Plank', legs=False).shape([(SHIP[0] + x * .97, SHIP[1] + z * .96) for x, z in brig_deck()])
    w.floor('Loft', 7).road([(-86, -78), (-90, -46), (-88, -10), (-91, 28)], 19)
    w.floor('Coop', 12.5).round(-86, 82, 19, .05, 3)
    w.floor('Grell', 3.5).road([(-20, 110), (10, 112), (40, 111)], 19).round(64, 112, 17.5)
    w.floor('Stage', 9.5, pave=0, body='deck', top='Plank').round(3, 78, 5.6)
    w.stairs('HerringSteps', 'Quay', 'Loft', [(-38, -22), (-52, -24), (-66, -22), (-80, -26)], 6.5, rests=(.33, .66)); w.stairs('PilotSteps', 'Quay', 'Loft', [(-38, -118), (-54, -114), (-70, -106), (-84, -88)], 8, rests=(.33, .66)); w.stairs('CoopSteps', 'Loft', 'Coop', [(-91, 34), (-90, 48), (-87, 66)], 8.5, rests=(.5,))
    w.stairs('GrellSteps', 'Quay', 'Grell', [(-30, 62), (-30, 78), (-24, 92), (-14, 104)], 9.5, rests=(.4, .8)); w.stairs('Slip', 'Grell', 'Far', [(38, 102), (38, 80), (37, 58)], 7.5, kind='ramp', top='Path')
    for n, x, z, d in (('FenwickStep', -18, -84, 9), ('CrabStep', -18, -20, 14), ('FarStep', -18, 48, 14)):
        w.stairs(n, 'Quay', {'FenwickStep': 'Fenwick', 'CrabStep': 'Crab', 'FarStep': 'Far'}[n], [(x, z), (x + 14, z)], d)
    w.bridge('GangUp', 'Crab', 'Ship', [(28, -12), (28, -2), (30, 12)], 2.6, look='timber', legs=False); w.bridge('GangDown', 'Ship', 'Far', [(46, 14), (47, 26), (47, 44)], 2.6, look='timber', legs=False)
    w.bridge('JibWalk', 'Coop', 'Stage', [(-70, 80), (-46, 80), (-20, 80), (-2, 78)], 4.2, look='timber'); w.bridge('Chute', 'Stage', 'Grell', [(6, 80), (9, 90), (10, 108)], 3.0, look='timber')
    w.beat(7, 'Quay', (0, .30, .60)); w.beat(1, 'Crab', (0, .02, .98)); w.beat(2, 'Far', (0, .02, .98)); w.beat(3, 'Loft', (0, .03, .97)); w.beat(6, 'Coop', [(-86 + 8.5 * a, 82 + 8.5 * b) for a, b in ((1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87))], True); w.beat(4, 'Grell', (0, .04, .98))
    mole = LineString([(118, -128), (121, -96), (112, -62)]).buffer(7).union(Point(111, -56).buffer(9.5)); w.water(Polygon([(-19, -112), (60, -126), (170, -140), (170, 74), (96, 92), (-19, 92)]).difference(mole), -3.6, 1.7); w.hill(mole, -.9, 'Yard'); w.view(Polygon([(100, -150), (240, -150), (240, 170), (98, 170), (92, 134), (100, 60)]).difference(mole.buffer(3)))
    return w


WALLS, ROOFS, PAINTS = ('BoardA', 'BoardB', 'BoardC'), ('RoofA', 'RoofB', 'RoofC'), ('#c8503c', '#3a7a98', '#e0a83c', '#4a8a6a', '#8a5a8a')


def look(L):
    T.surfaces(L, road=('Terrain/Cobble', '#9ca4ac', 2.4), walk=('Terrain/Flagstone', '#b4b8b8', 2.6), wall=('Terrain/StoneWall', '#8c98a0', 2.6), rock=('Terrain/MountainRock', '#8a8c94', 6.0), lawn=('Terrain/Grass', '#7a9a6c', 3.2), yard=('Hub/Mud', '#a89a84', 3.0), trim=('Hub/CastleStone', '#ccd2d2', 2.8), wood=('Street/Timber', '#8a7058', 1.4), path=('Terrain/WoodPlanks', '#b89c78', 2.2), Inlay=('Terrain/Flagstone', '#d8dcd8', 2.6), Deck=('Terrain/WoodPlanks', '#a8957e', 2.6), Plank=('Hub/Decking', '#cdb594', 2.4), Bed=('Hub/Mud', '#5a6460', 4.0))
    for n, c in zip(WALLS, ('#c8d0cc', '#a8bcc8', '#d8c0a0')):
        L.tile(n, 'Hub/PaintBoard', c, 3.0)
    for n, c in zip(ROOFS, ('#5a7088', '#7a6a6a', '#4e6a6a')):
        L.tile(n, 'Street/Shingles', c, 2.4)
    L.tile('Water', 'Hub/Marble', '#5a9aa4', 3.0, .1); L.say('waterdeep', '#17434e'); L.say('watershallow', '#4c8c90'); L.say('waterwave', '.10,8'); L.say('wateralpha', '.9')
    T.daylight(L, '128,24', '#ffd8b0*0.72', '#7c8c9c', '#a8a49c', '#4c5450', bounce='#5a7088*0.30', fill='300,40', filllight='#7a94b0*0.34')


GLOW = '#ffd890*1'
FRONT = [('Street/Barrel', dict(often=2)), ('Street/Crate0', dict(often=1.5)), 'Street/Crate1', 'Street/RopeCoil', ('Street/Floats', dict(often=1.4)), 'Street/Fender', 'Street/Sacks0', 'Street/Sacks1', 'Street/BarrelRain', 'Street/Basket1', 'Street/Basket2', 'Room/Keg', 'Room/SeatBench', ('Castle/Bench', {}), ('Castle/Stall1', dict(often=.6, sc=.72, Paint=PAINTS, Fabric=PAINTS)), 'Green/PotBush0', ('Starfall/Laundry', dict(often=.5, sc=.7)), 'Street/WagonWheel', ('Bigdig/Dockside2', dict(often=.6))]
KERB = [('Street/Mooring', dict(often=2)), ('Street/Buoy', dict(Glow=GLOW)), 'Green/PotBush1', ('Room/PostLantern', dict(often=.7)), ('Green/PotTopiary0', dict(often=.5)), 'Street/Barrel']
RAIL = [('Street/Mooring', dict(often=2)), 'Street/RopeCoil', 'Street/Fender', 'Street/Floats', 'Street/Barrel', 'Street/Crate0', ('Castle/Bench', dict(out=True)), ('Starfall/ScopeSmall', dict(out=True, often=.4)), ('Street/Buoy', dict(often=.6, Glow=GLOW)), 'Street/Basket2']
LOT = ['Street/Floats', 'Street/RopeCoil', 'Street/Barrel', ('Starfall/Laundry', dict(often=2)), ('Green/Bush0', dict(any=True)), ('Green/Tuft1', dict(any=True, solid=None)), 'Green/Driftwood', 'Street/Crate1', 'Street/Boat', ('Green/Reeds0', dict(any=True, solid=None)), 'Starfall/VegBed0']
YARD = [('Street/Crate0', dict(often=2)), ('Street/Crate1', dict(often=2)), ('Street/Barrel', dict(often=2)), 'Street/Cart', 'Street/Woodpile', 'Street/Sacks0', 'Street/RopeCoil', 'Room/Keg', 'Street/Floats', 'Street/Oven', ('Castle/Stall1', dict(sc=.72, Paint=PAINTS, Fabric=PAINTS)), 'Room/RoundTable']
MARKET = [('Castle/Stall1', dict(often=3, sc=.85, Paint=PAINTS, Fabric=PAINTS)), ('Castle/Stall2', dict(often=3, sc=.85, Paint=PAINTS, Fabric=PAINTS)), ('Castle/Stall0', dict(often=2, sc=.85, Paint=PAINTS, Fabric=PAINTS)), 'Street/Barrel', 'Street/Crate0', 'Street/Crate1', 'Street/Basket2', 'Street/Cart', 'Street/Floats']
DECK = ['Street/Barrel', 'Street/RopeCoil', 'Street/Crate0', 'Street/Fender', 'Street/Sacks1']
AIR = [('Street/BeadLantern', 'Drift', dict(sc=(1.8, 3.0), Globe=('#ffd070*1.2', '#8ad8ff*1.2'), high=(10, 24))), ('Starfall/SkyFish0', 'Drift', dict(sc=(.9, 1.6), high=(8, 20))), ('Starfall/SkyFish1', 'Drift', dict(sc=(.9, 1.6), high=(8, 20))), ('Starfall/SkyFish2', 'Drift', dict(sc=(.9, 1.6), high=(8, 20))), ('Starfall/Firefly', 'Twinkle', dict(sc=(1, 1.6), high=(1.2, 5.0)))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors
    w.person('Q', -42.5, -126, 78); w.person('F', 61.5, -69.6, 200)
    w.thing('B', (-42.4, -70, 90), (-18.6, -44, -90), (-42.6, 26, 90)); w.thing('N', (-18.4, 60, -90), (-6, -30.4, 0), (84, 34.4, 230), (-42.0, -96, 90)); w.thing('W', (52, 108, 90)); w.cache((79.6, -78, -90)); w.walked.add('Ways/Brig'); w.L.mark('secret', (74.5, -1.2, -70.5), 48)
    w.tower(71, 119, 218, 4.6, 10.4); w.find_spots(); w.pave(2)

    def pieces(w, d):
        L.group = 'Yards'; L.put('Ways/Brig', (SHIP[0], 1.9, SHIP[1]), 0, solid=True, Paint='#c8503c', Glow=GLOW); [L.lamp((SHIP[0] + x, 4.6, SHIP[1]), '#ffc070', 14, 1.3) for x in (-13, 0, 15)]; d.hold((SHIP[0] + 5, SHIP[1]), 1.0); d.hold((SHIP[0] - 5.6, SHIP[1]), 1.0); d.hold((SHIP[0] - 12.4, SHIP[1]), 4.0); d.hold(SHIP, 1.7)
        L.put('Ways/Lighthouse', (111, -1.1, -56), 262, solid=.8, Paint='#c8503c', Glow='#ffe8a0*1.6'); L.lamp((111, 20.5, -56), '#ffe0a0', 60, 2.0)
        for z0, z1, n in ((14, 50, 14), (-104, -80, 8)):          # (the fish market down the middle of the quay, where nobody fights)
            d.scatter(LineString([(-30.5, z0), (-30.5, z1)]).buffer(2.8), 0, MARKET, 2.2, n, group='Yards', edge=.2)
        for x, z, t in ((-19.0, -58, 90), (-19.0, 10, 90), (88.5, -14.4, 20), (24, 58.6, 180)):
            if d.free((x, z), 1.7):
                L.put('Ways/JibCrane', (x, w.y(x, z), z), t, .82, solid=.35, Glow=GLOW); d.hold((x, z), 1.7)
    S = dict(storeys=(1, 3), gap=.12)
    d = T.dress(w, 'Quay', WALLS, ROOFS, PAINTS, FRONT, KERB, RAIL, LOT, courts=dict(Stage=(YARD[:6], 1.8)), lamp='Land/LampQuay', over=dict(Quay=S, Loft=S, Coop=S, Grell=S), rail='rope', wood=['Land/Conifer0', 'Land/Tree1', 'Land/Tree3', 'Land/Birch0', 'Land/Conifer0'], n_wood=120, glow=GLOW, light='#ffc070', bits=['Starfall/WallBit%d' % i for i in range(10)], flags=['Castle/Pennant'], hang=dict(climb=.10, box=.35, Paint=PAINTS, Petal=('#ff9ab8', '#ffd070', '#ffffff')), strings_=[('Street/BeadLantern', dict(Globe=c)) for c in ('#ffd070*1.1', '#8ad8ff*1.1')] + [('Street/BeadFlag0', dict(Fabric=c)) for c in ('#c8503c', '#3a7a98')], lit=('#ffd090', 13, .9), air=AIR, n_air=150, before=pieces, seed=3, share=.9, rise=((13.5, 4.6), (25.0, 9.0), (36.0, 14.0)), woods=dict(Leaf=['Leaves'], Needle='Needles', Bark='Bark'))
    d.afloat([('Street/Boat', dict(often=2, Paint=PAINTS, low=-.25, solid=None, sc=(1, 1.4))), ('Street/Buoy', dict(often=1, solid=None, Glow=GLOW)), ('Street/Floats', dict(often=.6, solid=None)), ('Starfall/PaperBoat', dict(often=.7, sc=(1.2, 1.8), loose=True, name='Float', solid=None))], 46, edge=6)
    L.group = 'Air'
    for x, y, z, r in ((40, -3.2, -50, 26), (60, -3.2, 14, 22), (90, -3.2, -90, 22), (-30, 1, -10, 14), (100, -3.2, 60, 20)):
        L.mark('mist', (x, y, z), 0, r=r, colour='#b8c4cc')
    w.close(level=-4.3); return w
