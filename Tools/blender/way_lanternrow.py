"""Lantern Row (World 1, Lv 3-5): a hill street of candlemakers that winds up from the canal to the Snuffer's Tower and crosses over itself on the way.

    Wick Street (0)      where the tunnel comes out, and the first road: Wisps
    the Eel Walk (-3)    down by the canal: Alley Wisps, and a lost cat at the end of it; the Hundred Steps climb from there straight to Long Row
    Tallow Square (5)    up the Tallow Steps: Snatchers; Taper Lane runs on from it: their gang
    the Yard (8.5)       a court behind Taper Lane; from its stoop the Chandlers' Bridge goes over the lane to the Loft (13), a terrace high over Wick Street
    Long Row (12)        up the Lantern Steps (or Snip Alley, from the Yard): the Lamplighters
    Snuffer's Rise (18)  the top of the hill, and the tower"""
from shapely.geometry import LineString, Polygon

import ways
import ways_town as T
from ways import blob


def plan():
    w = ways.Way('LanternRow', 'Lantern Row', 1, W=248, H=288, sea=-18); w.tops = dict(country='Lawn'); w.mouth(12, -133, 180, 0)
    # ---- the floors
    w.floor('Wick', 0).round(12, -120, 11).cut(blob(12, -119, 3.1)).road([(12, -116), (0, -102), (-22, -92), (-48, -90), (-72, -82), (-86, -66)], 19)
    w.floor('Eel', -3, pave=3.2).road([(56, -97), (75, -88), (86, -68), (86, -44)], 18)
    w.floor('Tallow', 5).round(-74, -14, 18.5).road([(-66, -10), (-44, -4), (-20, -8), (-2, -18)], 19)
    w.floor('Yard', 8.5, pave=0).round(-14, 31, 11.5, .10, 3)
    w.floor('Stoop', 13, pave=0).round(-41, 25, 5.4)
    w.floor('Loft', 13, pave=0).round(-34, -45, 9.4, .08, 5)
    w.floor('Row', 12).road([(38, -2), (58, 10), (68, 30), (62, 52), (42, 66), (22, 73)], 19)
    w.floor('Rise', 18).round(-42, 98, 19)
    w.floor('Claim', ways.KERB, pave=0).round(-93, -87.5, 8.2, .08, 2)
    # ---- the ways between them
    w.stairs('EelSteps', 'Eel', 'Wick', [(47, -103), (36, -110), (24, -117)], 7, rests=(.33, .66))
    w.stairs('TallowSteps', 'Wick', 'Tallow', [(-91, -57), (-95, -46), (-89, -34)], 9.5, rests=(.5,))
    w.stairs('LanternSteps', 'Tallow', 'Row', [(7, -21), (18, -19), (30, -9)], 9.5, rests=(.5,))
    w.stairs('SnufferSteps', 'Row', 'Rise', [(11, 77), (-4, 82), (-22, 91)], 9.5, rests=(.35, .7))
    w.stairs('HundredSteps', 'Eel', 'Row', [(87, -34), (97, -22), (99, -4), (87, 11), (80, 19)], 5.5, rests=(.2, .4, .6, .8))
    w.stairs('YardSteps', 'Tallow', 'Yard', [(-31, 5.5), (-27, 12), (-21, 20)], 5)
    w.stairs('StoopSteps', 'Yard', 'Stoop', [(-24, 33), (-30, 32), (-36.5, 28)], 3.6)
    w.stairs('SnipAlley', 'Yard', 'Row', [(-3, 33), (14, 38), (34, 36), (56, 31)], 4.6, kind='ramp', top='Path')
    w.bridge('Chandlers', 'Stoop', 'Loft', [(-41, 20), (-40, 2), (-37, -18), (-34, -36)], 4.6, hump=.5)
    # ---- who walks where
    w.beat(1, 'Wick', (0, .22, .52)); w.beat(5, 'Wick', (0, .66, 1)); w.beat(2, 'Tallow', [(-74 + 8 * a, -14 + 8 * b) for a, b in ((1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87))], True)
    w.beat(3, 'Tallow', (0, .34, .98)); w.beat(6, 'Row', (0, .08, .88)); w.beat(7, 'Eel', (0, .04, .96))
    # ---- the canal, and where you see out over the roofs
    bank = LineString(w.floors['Eel'].lines[0]); w.water(bank.buffer(24.5).difference(bank.buffer(12.2)).intersection(Polygon([(66, -140), (130, -140), (130, -38), (100, -36), (86, -66), (74, -92)])), -4.4, 1.6)
    w.hill(Polygon([(-52, -56), (-16, -56), (-14, -74), (-54, -74)]), 4.6)
    return w


WALLS, ROOFS = ('PlasterA', 'PlasterB', 'PlasterC'), ('RoofA', 'RoofB', 'RoofC'); PAINTS = ('#4f7aa0', '#a8423c', '#5a8f5e', '#c08a3a', '#7a52a8')


def look(L):
    T.surfaces(L, road=('Terrain/Cobble', '#a08cb0', 2.4), walk=('Terrain/Flagstone', '#c4aebc', 2.6), wall=('Terrain/StoneWall', '#a48ea8', 2.6), rock=('Terrain/MountainRock', '#8a7a94', 6.0), lawn=('Terrain/Grass', '#6f9468', 3.2), yard=('Terrain/Dirt', '#8a7480', 3.0), trim=('Hub/CastleStone', '#dcc6d4', 2.8), wood=('Street/Timber', '#8a5c48', 1.4), path=('Terrain/Flagstone', '#b8a0b4', 1.7), Inlay=('Terrain/Flagstone', '#f0d8d0', 2.6))
    for n, c in zip(WALLS, ('#c8a8b0', '#d8b890', '#a898c0')):
        L.tile(n, 'Street/Stucco', c, 4.0)
    for n, c in zip(ROOFS, ('#5a4684', '#6e4a78', '#44507c')):
        L.tile(n, 'Street/RoofTiles', c, 2.6)
    L.tile('LeavesB', 'Street/Leaves', '#8a6a9a', 2.2); L.tile('LeavesC', 'Street/Leaves', '#b06a78', 2.2)
    T.daylight(L, '262,16', '#ff9a5c*0.95', '#6a5cb8', '#b8687c', '#4a3448', bounce='#5a3c8a*0.34', fill='60,40', filllight='#6a64d8*0.30')


WAX, GLASS = ('#fff0d0', '#ffd8a0', '#ffc890', '#f8e0c8'), ('#8fd0ff*0.5', '#ff9ac0*0.5', '#ffd070*0.6', '#a8e08a*0.5')
FRONT = [('Street/Barrel', dict(often=1.4)), 'Street/Crate0', 'Street/Crate1', 'Street/Sacks0', ('Street/Jar0', dict(Glow=GLASS)), ('Street/Jar1', dict(Glow=GLASS)), ('Street/JarShelf', dict(Glow=GLASS)), ('Castle/Bench', dict(often=1.6)), ('Street/Candles0', dict(often=1.6)), ('Street/Candles1', dict(often=1.6)), ('Green/PotFlowers0', dict(often=1.3)), 'Green/PotFlowers1',
         'Green/PotBush0', 'Street/Woodpile', ('Starfall/CandleBank', dict(often=.8)), 'Street/Basket1', 'Street/Basket3', 'Room/ScrollBasket', ('Starfall/PotBench', dict(often=.5)), ('Room/Keg', dict(often=.7)), ('Castle/Stall0', dict(often=.5, sc=.72, Paint=PAINTS)), ('Castle/Stall1', dict(often=.5, sc=.72, Paint=PAINTS)), ('Starfall/SnackCart', dict(often=.4, Paint=PAINTS))]
KERB = [('Green/PotTopiary0', {}), ('Green/PotTopiary1', {}), ('Starfall/Topiary0', dict(sc=.8)), ('Starfall/Topiary2', dict(sc=.8)), ('Green/PotFlowers0', {}), ('Green/PotShrooms', {}), ('Street/Candles1', dict(sc=1.3))]
RAIL = [('Castle/Bench', dict(out=True, often=2)), ('Green/PotFlowers1', {}), ('Starfall/ScopeSmall', dict(out=True, often=.5)), 'Street/Barrel', 'Street/Crate0', ('Room/PostLantern', dict(often=.8)), 'Green/PotBush1', ('Street/Candles0', dict(sc=1.3))]
LOT = [('Green/Bush0', dict(any=True)), ('Green/Bush1', dict(any=True)), ('Green/BushBloom0', dict(any=True)), ('Green/Flowers0', dict(any=True, solid=None)), ('Green/Flowers1', dict(any=True, solid=None)), 'Starfall/VegBed0', 'Starfall/VegBed1', ('Starfall/Laundry', {}), 'Street/Skep', ('Green/Tuft0', dict(any=True, solid=None)), 'Street/Birdbath', 'Starfall/PetHouse0', 'Green/Shrooms1']
TREES = [('Land/Tree0', dict(any=True, sc=(.55, .75), solid=.25)), ('Land/Tree2', dict(any=True, sc=(.55, .75), solid=.25)), ('Land/Birch0', dict(any=True, sc=(.6, .8), solid=.25))]
WORKS = [('Starfall/Cauldron', dict(any=True)), 'Street/Oven', ('Starfall/CandleRing', dict(any=True)), ('Street/Candles0', dict(sc=1.4, any=True)), ('Street/Candles1', dict(sc=1.4, any=True)), 'Street/Barrel', ('Street/Jar2', dict(Glow=GLASS)), 'Street/Crate1', 'Street/Sacks1', 'Room/RoundTable', ('Starfall/CandleBank', dict(often=2)), 'Street/Cart', 'Street/Well', 'Starfall/PotBench', 'Street/HayLoad', 'Green/PotFlowers0']
AIR = [('Room/FloatCandle', 'Float', dict(sc=(1.2, 2.0), high=(5.0, 11.0))), ('Street/BeadLantern', 'Drift', dict(sc=(1.8, 3.0), Globe=('#ffb050*1.2', '#ff8a60*1.2', '#ffd070*1.2'), high=(10, 24))), ('Starfall/Moth0', 'Flutter', dict(sc=(1.2, 2.2))), ('Starfall/Moth1', 'Flutter', dict(sc=(1.2, 2.2))), ('Starfall/Moth2', 'Flutter', dict(sc=(1.2, 2.2))), ('Starfall/Firefly', 'Twinkle', dict(sc=(1, 1.6), high=(1.2, 5.0)))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors
    # ---- who and what is where
    w.person('T', .8, -125.4, 72); w.person('K', -93.6, -17.0, 84); w.person('J', -16, 25.5, 200)
    w.thing('L', (-31.5, -80.2, 180), (-40, -15.6, 0), (77.6, 40, 270)); w.thing('X', (-42, 92, 0)); w.thing('C', (-39, -49.5, 40)); w.thing('G', (-8.5, 38.5, 215), (-58.5, 107.5, 130)); w.cache((48.6, -90.2, 135), (-24, 110.5, 225)); w.dig(-95.5, -90.5, 45)
    w.tower(-46, 110, 172, 4.6, 10.5); w.find_spots(); w.pave(0)
    # ---- the town round it
    for name, kw in dict(Wick=dict(storeys=(1, 3)), Tallow=dict(storeys=(1, 3)), Eel=dict(storeys=(1, 2)), Row=dict(storeys=(1, 3)), Rise=dict(storeys=(0, 2)), Yard=dict(storeys=(1, 2), wide=(6, 8), deep=7), Claim=dict(storeys=(0, 1), wide=(6, 8), deep=7)).items():
        w.terrace(F[name], seed=len(w.houses_) + 3, **kw)
    w.country(seed=2); w.raise_ground('stone'); T.houses(w, 'Timber', WALLS, ROOFS, PAINTS)
    T.neighbours(w, 'Timber', WALLS, ROOFS, PAINTS, seed=4)
    # ---- what's in it
    L.group = 'Yards'; L.put('Ways/GreatCandle', (12, .2, -119), 0, solid=.8, Flame='#ffb050*1.3'); L.lamp((12, 10.6, -119), '#ffb060', 26, 2.4)
    d = T.Dress(w, 1); d.hold((12, -119), 2.3); d.scatter(blob(12, -119, 3.0), .22, [('Green/Flowers0', dict(any=True, solid=None)), ('Green/Flowers1', dict(any=True, solid=None)), ('Green/Tuft0', dict(any=True, solid=None))], .7, 14, edge=.2); [d.lamps(F[n], 'Land/LampTimber') for n in ('Wick', 'Eel', 'Tallow', 'Row', 'Rise')]
    for n in ('Wick', 'Eel', 'Tallow', 'Row', 'Rise'):
        d.fronts(F[n], FRONT, .85, (.2, 1.0)); d.rails(F[n], RAIL); d.kerbs(F[n], KERB)
    for n in ('Wick', 'Eel', 'Tallow', 'Row', 'Rise', 'Yard', 'Claim'):
        d.walls(F[n], bits=['Starfall/WallBit%d' % i for i in range(10)] + ['Starfall/Poster0', 'Starfall/Poster2'], flags=['Castle/Pennant'], Petal=('#ff9ab8', '#ffd070', '#c9a0ff', '#ff8a70'), Paint=PAINTS)
    d.afloat([('Street/Boat', dict(often=1.5, Paint=PAINTS, low=-.25, solid=None)), ('Starfall/PaperBoat', dict(often=4, sc=(1.2, 1.8), loose=True, name='Float', solid=None)), ('Starfall/Lilies0', dict(often=1.5, solid=None)), ('Green/LilyPads0', dict(often=1, solid=None))], 26)
    d.court(F['Yard'], WORKS, 1.6); d.court(F['Loft'], RAIL + WORKS[:4] + LOT[:6], 1.7); d.court(F['Stoop'], RAIL, 1.4); d.court(F['Claim'], FRONT[:9], 1.8); d.lots(LOT, TREES)
    T.woods(w, ['Land/Tree0', 'Land/Tree1', 'Land/Tree2', 'Land/Tree3', 'Land/Tree4', 'Land/Birch0'], 170, 3, Leaf=['Leaves', 'LeavesB', 'LeavesC'], Bark='Bark')
    for f in ('Wick', 'Tallow', 'Row', 'Eel'):
        T.strings(w, F[f], [('Street/BeadLantern', dict(Globe=c)) for c in ('#ffb050*1.1', '#ff8a60*1.1', '#ffd070*1.1')], seed=len(f), lit=('#ffb060', 13, 1.1))
    d.air(AIR, 190); L.group = 'Air'
    for x, y, z, r in ((-20, 2, -92, 9), (-74, 7, -14, 9), (62, 14, 30, 9), (84, 0, -60, 9), (-34, 14, -45, 6), (-14, 10, 31, 7)):
        L.mark('fireflies', (x, y, z), 0, r=r)
    L.mark('sparks', (12, 11, -119), 0, r=1.2, colour='#ffb050'); L.mark('mist', (100, -3.6, -80), 0, r=12, colour='#a8a0d0'); w.close()
    return w
