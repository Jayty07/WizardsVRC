"""Kiln Street (World 1, Lv 8-10): the forge quarter, folded back and forth up its hill five times, with a river of slag down the middle of it.

    the Foot (0)           where the tunnel comes out: Cinder Imps; the Slag Walk (-4) goes off it to the heaps, past the frames nobody would sign for
    the Kiln Yard (6)      the great bottle kilns: more imps
    Forge Lane (12)        Cole's shop; his yard is out at the end of it, his strange frames stood about in it: sentries and imps
    the Back Forge (18)    what walks at night: Hollowed Sentries
    the Furnace Hall (24)  the top of the street, sealed; the Gantry goes from Forge Lane out over the Kiln Yard's roofs and down to the Foot"""
from shapely.geometry import LineString, Point, Polygon

import ways
import ways_town as T
from ways import blob


def plan():
    w = ways.Way('KilnStreet', 'Kiln Street', 1, W=268, H=288, sea=-18); w.tops = dict(country='Lawn'); w.mouth(-84, -130, 180, 0)
    w.floor('Foot', 0).round(-84, -116, 12).road([(-84, -114), (-78, -100), (-54, -90), (-20, -90), (14, -97), (48, -98)], 19)
    w.floor('Yard', 6).road([(66, -48), (36, -40), (2, -44), (-34, -40), (-58, -30)], 20)
    w.floor('Lane', 12).road([(-72, 20), (-42, 14), (-10, 8), (24, 12), (50, 20)], 19)
    w.floor('Cole', 12).round(95, 22, 19.4, .04, 3)
    w.floor('Back', 18).road([(60, 74), (30, 66), (0, 66), (-28, 74)], 19)
    w.floor('Hall', 24).round(-66, 104, 21, .03, 6)
    w.floor('Slag', -4, pave=3.2).road([(84, -112), (100, -92), (104, -66), (98, -44)], 18)
    w.floor('Stack', 13.4, pave=0, body='deck', top='Deck').round(-26, -66, 4.6)
    w.floor('Tip', -4 + ways.KERB, pave=0).round(122.6, -88, 8.0, .10, 4)
    w.stairs('KilnSteps', 'Foot', 'Yard', [(58, -92), (68, -80), (72, -62), (68, -50)], 9, rests=(.5,)); w.stairs('LaneSteps', 'Yard', 'Lane', [(-66, -24), (-78, -14), (-82, 0), (-76, 14)], 9, rests=(.5,)); w.stairs('BackSteps', 'Lane', 'Back', [(58, 27), (68, 38), (72, 54), (66, 70)], 9, rests=(.5,)); w.stairs('HallSteps', 'Back', 'Hall', [(-36, 78), (-46, 86), (-56, 96)], 9, rests=())
    w.stairs('SlagSteps', 'Foot', 'Slag', [(54, -102), (66, -112), (80, -115)], 8, rests=(.5,)); w.stairs('TipSteps', 'Slag', 'Yard', [(95, -36), (90, -24), (78, -24), (69, -36)], 5.5, rests=(.4, .8))
    w.bridge('ColeWalk', 'Lane', 'Cole', [(52, 20), (62, 20.5), (82, 22)], 7.0, look='stone'); w.bridge('Gantry', 'Lane', 'Stack', [(-12, 0), (-14, -22), (-20, -46), (-25, -62)], 3.6, ys=[12.2, 14.6, 14.2, 13.4], look='iron'); w.bridge('Ladderway', 'Stack', 'Foot', [(-28, -68), (-42, -69.5), (-58, -71), (-68, -77), (-70, -88)], 3.0, look='iron', ys=[13.4, 9.0, 4.6, .3])
    w.beat(1, 'Foot', (0, .34, .98)); w.beat(2, 'Yard', (0, .06, .94)); w.beat(7, 'Lane', (0, .05, .95)); w.beat(3, 'Back', (0, .03, .97)); w.beat(6, 'Slag', (0, .05, .95)); w.beat(4, 'Cole', [(95 + 8.4 * a, 22 + 8.4 * b) for a, b in ((1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87))], True)
    # ---- the slag: out from under the hall, and down a storey at a time to the heaps
    for poly, y in ((Polygon([(-36, 104), (4, 88), (8, 100), (-30, 120)]), 21.5), (Polygon([(-14, 28), (6, 28), (8, 48), (-16, 48)]), 15.0), (Polygon([(20, -20), (40, -18), (42, -2), (18, -4)]), 9.0), (Polygon([(70, -146), (128, -146), (140, -104), (112, -100), (92, -128)]), -6.6)):
        w.hill(poly.buffer(3), y + .7); w.water(poly, y, 1.2, 'Lava'); w.nohouse(poly.buffer(1))
    w.fall((14, 86.5), (22, 86.5), 20, 18.4, (18, 70), 'Lava') if False else None
    w.nohouse(Point(-66, 130).buffer(16)); w.nohouse(blob(-12, -66, 9)); w.nohouse(blob(28, -70, 9)); w.nohouse(blob(-44, 42, 8.5))
    for x, z, y in ((28, -69, 3.0), (-1.5, -69, 3.0), (-45, 43, 15)):
        w.hill(blob(x, z, 8.5), y)
    return w


WALLS, ROOFS, PAINTS = ('BrickA', 'BrickB', 'BrickC'), ('RoofA', 'RoofB', 'RoofC'), ('#c8603a', '#3a6a7a', '#d8a03c', '#7a4a3a', '#5a6a4a')


def look(L):
    T.surfaces(L, road=('Terrain/Cobble', '#b8a49c', 2.4), walk=('Terrain/Flagstone', '#a89a98', 2.6), wall=('Terrain/StoneWall', '#b89c90', 2.4), rock=('Hub/VeinRock', '#e0c8c0', 6.0), lawn=('Terrain/Dirt', '#b09484', 3.4), yard=('Terrain/Dirt', '#a08878', 3.0), trim=('Hub/CastleStone', '#c0aca4', 2.8), wood=('Street/Timber', '#7c5848', 1.4), metal=('Street/Metal', '#8a8088', 2.0), path=('Terrain/DeckPlate', '#b89c90', 2.2), Inlay=('Terrain/Brick', '#e8b890', 2.0), Deck=('Terrain/DeckPlate', '#9c8c88', 2.4), Bed=('Hub/VeinRock', '#806058', 4.0))
    L.tile('BrickA', 'Terrain/Brick', '#f0c0a4', 2.6); L.tile('BrickB', 'Terrain/Brick', '#c8b0a8', 2.6); L.tile('BrickC', 'Street/Plaster', '#e8c8a8', 3.5)
    for n, c in zip(ROOFS, ('#7a6468', '#9a6a58', '#5e6474')):
        L.tile(n, 'Street/Shingles', c, 2.4)
    L.tile('Leaves', 'Street/Leaves', '#8a7a48', 2.2); L.tile('Needles', 'Street/Leaves', '#5a6a48', 1.8)
    T.daylight(L, '232,26', '#ffd0a0*0.95', '#8a86a0', '#d0a48c', '#6a5a54', bounce='#c8683a*0.22', fill='60,40', filllight='#8a8ab8*0.30')


GLOW = '#ff9a40*1.1'
FRONT = [('Street/CoalHeap0', dict(often=1.4)), 'Street/CoalHeap1', ('Street/Barrel', dict(often=1.3)), 'Street/Crate0', 'Street/Crate1', 'Street/Woodpile', 'Street/Oven', ('Street/Jar0', dict(Glow=GLOW)), ('Street/Jar1', dict(Glow=GLOW)), ('Street/Jar2', dict(Glow=GLOW)), 'Starfall/PotWheel', 'Starfall/Bellows', 'Archrock/IronPress', 'Street/WagonWheel', 'Street/BarrelRain', 'Castle/Bench', 'Room/SeatBench', 'Starfall/PotBench', ('Street/Brazier', dict(often=1.4, Glow=GLOW)), 'Room/Keg', 'Archrock/DigBench', 'Green/PotBush0']
KERB = [('Street/Brazier', dict(often=2, Glow=GLOW)), 'Street/Barrel', 'Green/PotBush1', 'Street/Crate0', 'Green/PotTopiary0', ('Street/Jar0', dict(sc=1.3, Glow=GLOW)), 'Street/OreCart']
RAIL = ['Street/Barrel', 'Street/CoalHeap1', 'Street/Crate0', ('Castle/Bench', dict(out=True)), ('Street/Brazier', dict(often=1.5, Glow=GLOW)), 'Street/OreCart', 'Street/Woodpile', ('Room/PostLantern', dict(often=.7))]
LOT = ['Street/CoalHeap0', 'Street/CoalHeap1', 'Street/Woodpile', 'Street/Rubble0', 'Street/Rubble1', 'Street/OreCart', 'Street/Oven', ('Green/Tuft1', dict(any=True, solid=None)), 'Street/Cart', 'Starfall/Kiln', 'Street/WagonWheel', ('Starfall/Laundry', dict(often=.5))]
FORGE = [('Starfall/Kiln', dict(often=1.5)), ('Archrock/CrystalKiln', dict(Glow=GLOW)), 'Street/Oven', 'Street/OreCart', ('Street/CoalHeap0', dict(often=2)), 'Street/Woodpile', 'Starfall/Bellows', 'Archrock/IronPress', 'Street/Barrel', 'Street/Crate1', 'Archrock/DigBench', 'Street/Cart', ('Street/Brazier', dict(Glow=GLOW)), 'Street/WagonWheel']
AIR = [('Starfall/Firefly', 'Twinkle', dict(sc=(.8, 1.4), high=(1.2, 12.0), Glow='#ff8a30*1.3')), ('Street/BeadLantern', 'Drift', dict(sc=(1.8, 3.0), Globe=('#ff9a40*1.2', '#ffc060*1.2'), high=(10, 24))), ('Starfall/Moth1', 'Flutter', dict(sc=(1.0, 1.8), Glow='#ff9a40*1'))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors
    w.person('I', -97.2, -112, 96); w.person('C', 36, 27.4, 200); w.person('T', 80.4, -99.6, 60)
    w.thing('X', (109.0, 35.6, 225), (106.4, 7.9, -45), (90.2, 41.0, 165)); w.thing('H', (124.6, -83.6, 220)); w.thing('E', (-62, 97, 0)); w.cache((-28.4, 85.6, 160), (108.6, -40.8, 235))
    w.tower(-72, 112, 142, 4.6, 10.6); w.find_spots(); w.pave(3)

    def pieces(w, d):
        L.group = 'Yards'
        for k, (x, z, y, t, i) in enumerate(((28, -69, 3.0, 0, 0), (-1.5, -69, 3.0, 180, 1), (-45, 43, 15, 180, 0))):
            L.put('Ways/BottleKiln%d' % i, (x, y, z), t, solid=.8, Glow=GLOW); L.lamp((x, y + 3, z + (7 if t == 0 else -7)), '#ff8a38', 16, 1.7); L.mark('sparks', (x, y + (17 if i == 0 else 21), z), 0, r=2.0, colour='#ff9a40')
        L.put('Ways/GreatFurnace', (-70, 24, 133.4), 172, solid=.9, Glow='#ff7a28*1.3'); L.lamp((-68, 29, 124), '#ff7a30', 26, 2.6); L.mark('sparks', (-68, 42, 133), 0, r=4, colour='#ff8a30')
        for x, z, t, i in ((116, -100, 20, 0), (128, -96, 130, 1), (127, -78, 70, 0), (118, -70, 200, 1), (86, -134, 0, 1), (116, -124, 90, 0)):
            y = float(w.height(__import__('numpy').array([x]), __import__('numpy').array([z]))[0]); L.put('Ways/SlagHeap%d' % i, (x, y, z), t, solid=None, Glow='#ff6a20*1'); d.hold((x, z), 5.0)
        L.lamp((104, -3, -128), '#ff7a30', 34, 2.4)
    S = dict(storeys=(1, 3), gap=.16)
    d = T.dress(w, 'Kiln', WALLS, ROOFS, PAINTS, FRONT, KERB, RAIL, LOT, courts=dict(Stack=(FORGE[4:7], 2.2), Tip=(LOT[:6], 1.8)), lamp='Land/LampKiln', over=dict(Foot=S, Yard=S, Lane=S, Back=S, Slag=dict(storeys=(0, 1), gap=.4, lot=(5, 9)), Cole=dict(storeys=(0, 1), gap=.2), Hall=dict(storeys=(0, 2), gap=.2), Tip=None), rail='iron', under='iron', wood=['Land/Tree4', 'Land/Tree1', 'Land/Conifer0', 'Land/Stump'], n_wood=80, glow=GLOW, light='#ff9a50', bits=['Bigdig/WallBit%d' % i for i in (0, 1, 3, 8, 12, 16)] + ['Starfall/WallBit%d' % i for i in range(4)], flags=['Castle/Pennant'], hang=dict(climb=.05, box=.12, Paint=PAINTS), strings_=[('Street/BeadLantern', dict(Globe=c)) for c in ('#ff9a40*1.1', '#ffc060*1.1')], lit=('#ffa050', 13, 1.0), air=AIR, n_air=150, before=pieces, seed=4, share=.9, woods=dict(Leaf=['Leaves'], Needle='Needles', Bark='Bark'))
    P = blob(95, 22, 19.4 + 3.2, .04, 3).difference(Point(95, 22).buffer(19.8)); d.scatter(P, 12 + ways.KERB, FORGE, 1.9, 26, group='Yards', edge=.1)
    L.group = 'Air'
    for x, y, z, r in ((-20, 3, -90, 12), (0, 8, -44, 14), (-10, 14, 10, 14), (10, 20, 66, 14), (95, 14, 22, 9), (100, -2, -80, 12), (-66, 27, 104, 12)):
        L.mark('sparks', (x, y, z), 0, r=r * .4, colour='#ff9a40')
    L.mark('steam', (28, 20.4, -69), 0, r=2.4, colour='#6a5a58'); L.mark('steam', (-1, 24.4, -69), 0, r=2.0, colour='#6a5a58'); L.mark('steam', (-45, 32.4, 43), 0, r=2.4, colour='#6a5a58')
    w.close(); return w
