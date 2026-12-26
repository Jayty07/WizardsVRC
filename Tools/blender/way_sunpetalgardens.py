"""Sunpetal Gardens (World 1, Lv 1-3): a garden wound round a hill like the shell of a snail, for the first wizards out of the gate.

    the Gate Lawn (0)     where the tunnel comes out, and the foot of the hill: Sprouts
    the Lily Walk (-3)    east, down by the pond the great Sunpetal grows out of: Newts; the Cascade Steps climb from its far end to the Long Border
    the Rose Walk (4.5)   west and up: Moths; the Bower is a little higher behind it, and the Arbour (11) inside it is the short way to the top
    the Long Border (9)   round the north side: more Newts
    the Nursery (13.5)    the inner bend of the shell, all seed beds: Sprouts
    the Crown (18)        the top of the hill: an overgrown gazebo, and a tower in the briars"""
from shapely.geometry import Point

import ways
import ways_town as T
from ways import arc, blob, polar, wedge

C = (0, 22)


def plan():
    w = ways.Way('SunpetalGardens', 'Sunpetal Gardens', 1, W=248, H=288, sea=-18); w.tops = dict(country='Lawn'); w.mouth(0, -130.5, 180, 0); P = lambda r, a: polar(C, r, a)
    w.floor('Lawn', 0).round(0, -117, 11).road([(0, -118), (0, -96), (0, -58)], 17).road(arc(C, 80, 152, 212), 19)
    w.floor('Lily', -3, pave=3.4).road(arc(C, 80, 62, 124), 18)
    w.floor('Rose', 4.5).road(arc(C, 80, 240, 300), 19)
    w.floor('Border', 9).road(arc(C, 80, 328, 380), 19)
    w.floor('Beds', 13.5, pave=3.2).road(arc(C, 41, 50, 172), 18)
    w.floor('Crown', 18, pave=3.4).round(*C, 19.4, .04, 2)
    w.floor('Arbour', 11, pave=0).round(*P(46, 285), 10.5, .10, 4)
    w.floor('Bower', 8, pave=0).round(*P(106, 262), 8.6, .10, 7)
    w.floor('Lookout', 13.2, pave=0).round(*P(105, 350), 7.8, .08, 5)
    w.stairs('RoseSteps', 'Lawn', 'Rose', arc(C, 80, 210, 242), 9.5, rests=(.5,)); w.stairs('BorderSteps', 'Rose', 'Border', arc(C, 80, 298, 330), 9.5, rests=(.5,)); w.stairs('LilySteps', 'Lawn', 'Lily', arc(C, 80, 154, 122), 8, rests=(.5,))
    w.stairs('Cascade', 'Lily', 'Border', arc(C, 80, 64, 18), 7, rests=(.2, .4, .6, .8)); w.stairs('BedSteps', 'Border', 'Beds', [P(80, 22), P(66, 24), P(52, 34), P(41, 52)], 8.5, rests=(.35, .7)); w.stairs('CrownSteps', 'Beds', 'Crown', [P(41, 170), P(37, 188), P(29, 200), P(16, 204)], 7, rests=(.5,))
    w.stairs('ArbourSteps', 'Rose', 'Arbour', [P(76, 258), P(64, 262), P(55, 271), P(46, 283)], 4.6, rests=(.5,)); w.stairs('ShortWay', 'Arbour', 'Crown', [P(46, 288), P(36, 297), P(28, 304), P(16, 306)], 4.2, rests=(.5,))
    w.stairs('BowerSteps', 'Rose', 'Bower', [P(84, 250), P(95, 252), P(104, 259)], 4, kind='ramp', top='Path'); w.stairs('LookoutSteps', 'Border', 'Lookout', [P(84, 338), P(94, 340), P(103, 347)], 4)
    w.beat(1, 'Lawn', (1, .06, .94)); w.beat(2, 'Lily', (0, .04, .96)); w.beat(3, 'Rose', (0, .04, .96)); w.beat(5, 'Beds', (0, .06, .94)); w.beat(6, 'Border', (0, .06, .94))
    w.water(wedge(C, 93.5, 132, 66, 121), -4.6, 1.8); w.view(wedge(C, 131, 230, 70, 118)); w.hill(wedge(C, 96, 150, 50, 66.5), 9.4); w.fall(P(99, 66.5), P(108, 66.5), 9.4, -4.6, P(103, 80)); w.nohouse(Point(*C).buffer(51)); w.nohouse(wedge(C, 92, 140, 60, 126))
    for a in (268, 312, 344, 12):                       # (steps of flowers between the inside of the Rose Walk and the Crown)
        w.hill(wedge(C, 27, 35, a - 14, a + 14), 14.6)
    return w


WALLS, ROOFS, PAINTS = ('PlasterA', 'PlasterB', 'PlasterC'), ('RoofA', 'RoofB', 'RoofC'), ('#e07aa0', '#5aa0c0', '#f0b84a', '#7ab860', '#a07ad0')


def look(L):
    T.surfaces(L, road=('Hub/SunPave', '#ffeccc', 3.2), walk=('Terrain/Grass', '#a8d070', 3.0), wall=('Hub/CastleStone', '#e0d0b8', 2.6), rock=('Terrain/MountainRock', '#c8a88c', 6.0), lawn=('Terrain/Grass', '#9ac866', 3.4), yard=('Terrain/Dirt', '#c09a70', 3.0), trim=('Hub/CastleStone', '#fff0d8', 2.4), wood=('Street/Boards', '#fff4e4', 1.4), court=('Hub/Herringbone', '#e8b890', 2.6), path=('Hub/RingPave', '#ffe4c4', 2.4), Inlay=('Hub/Marble', '#fff0e0', 2.6), Riser=('Hub/CastleStone', '#c8b498', 1.3), Step=('Hub/RingPave', '#fae6c8', 2.4))
    for n, c in zip(WALLS, ('#fff0dc', '#ffe0cc', '#e8f0dc')):
        L.tile(n, 'Street/Stucco', c, 4.0)
    for n, c in zip(ROOFS, ('#d8785c', '#c86a80', '#6a9a8a')):
        L.tile(n, 'Hub/FishScale', c, 1.6)
    L.tile('Leaves', 'Street/Leaves', '#8ac858', 2.2); L.tile('LeavesB', 'Street/Leaves', '#ffb0c8', 2.2); L.tile('LeavesC', 'Street/Leaves', '#c8d860', 2.2)
    T.daylight(L, '118,38', '#fff0d0*1.05', '#8ab8f0', '#f8d8b0', '#8aa070', bounce='#c8e0a0*0.22', fill='300,30', filllight='#a8c0f0*0.22')


PETALS = ('#ff8ab0', '#ffd050', '#ff9a5a', '#c08aff', '#fff0f4', '#ff6a7a'); PET = dict(Petal=PETALS)
FRONT = [('Green/PotFlowers0', dict(often=2, **PET)), ('Green/PotFlowers1', dict(often=2, **PET)), ('Green/PotTopiary0', PET), 'Green/PotBush0', ('Room/GardenBench', dict(often=2)), ('Castle/Bench', dict(often=1.5)), ('Starfall/PotBench', PET), 'Starfall/WaterCan', 'Street/Basket1', 'Street/Basket3', 'Street/BarrelRain', 'Street/Skep', ('Street/Pumpkins0', {}), ('Starfall/VegBed0', PET), ('Starfall/VegBed1', PET), ('Castle/Stall0', dict(often=.5, sc=.72, Paint=PAINTS, Fabric=PAINTS)), 'Street/Crate0', 'Starfall/PetHouse0', ('Green/Sunflowers0', {})]
KERB = [('Castle/FlowerBed0', dict(sc=.62, **PET)), ('Castle/FlowerBed1', dict(sc=.62, **PET)), ('Green/PotTopiary1', PET), ('Starfall/Topiary0', dict(sc=.75)), ('Starfall/Topiary3', dict(sc=.8)), ('Green/PotFlowers0', PET), ('Starfall/RoseArch', dict(sc=.5, often=.3, **PET))]
RAIL = [('Room/GardenBench', dict(out=True, often=2)), ('Green/BushBloom0', PET), ('Green/BushBloom1', PET), ('Green/Sunflowers0', {}), ('Green/Flowers0', dict(solid=None, sc=1.3, **PET)), ('Starfall/ScopeSmall', dict(out=True, often=.4)), 'Street/Birdbath', ('Green/HedgeMound1', dict(sc=.7))]
LOT = [('Green/BushBloom0', dict(any=True, **PET)), ('Green/Flowers0', dict(any=True, solid=None, **PET)), ('Green/Flowers1', dict(any=True, solid=None, **PET)), ('Green/Flowers2', dict(any=True, solid=None, **PET)), ('Starfall/VegBed0', PET), ('Starfall/VegBed1', PET), 'Street/Skep', 'Street/Birdbath', ('Starfall/Laundry', dict(often=.6)), ('Green/Sunflowers1', dict(any=True)), ('Castle/FlowerBed0', dict(sc=.8, **PET)), 'Starfall/PetHouse1', 'Green/HedgeMound1']
TREES = [('Land/Tree0', dict(any=True, sc=(.55, .75), solid=.25)), ('Land/Tree3', dict(any=True, sc=(.5, .7), solid=.25)), ('Land/Tree4', dict(any=True, sc=(.55, .75), solid=.25))]
ROOMS = [('Starfall/Topiary0', {}), ('Starfall/Topiary1', {}), ('Starfall/Topiary2', {}), ('Starfall/RoseArch', dict(sc=.8, **PET)), ('Castle/FlowerBed0', dict(sc=.9, **PET)), ('Castle/FlowerBed1', dict(sc=.9, **PET)), ('Room/GardenBench', dict(often=2)), 'Street/Birdbath', ('Green/BushBloom1', dict(any=True, **PET)), ('Green/PotTopiary1', PET), ('Starfall/Picnic0', dict(often=.7, Paint=PAINTS, Fabric=PAINTS)), ('Green/Flowers1', dict(any=True, solid=None, **PET)), 'Starfall/StoneStack', ('Starfall/TableSet1', dict(often=.4, sc=.8, Paint=PAINTS, Fabric=PAINTS))]
AIR = [('Starfall/Moth0', 'Flutter', dict(sc=(1.2, 2.4), Paint=PETALS, high=(1.8, 9))), ('Starfall/Moth0', 'Flutter', dict(sc=(1.2, 2.4), Paint=PETALS, high=(1.8, 9))), ('Starfall/Firefly', 'Twinkle', dict(sc=(1, 1.6), high=(1.2, 5.0))), ('Starfall/Kite0', 'Drift', dict(sc=(1, 1.4), high=(16, 30), Paint=PETALS, Fabric=PETALS)), ('Green/Flowers2', 'Spin', dict(sc=(.7, 1.1), high=(7.5, 14), **PET))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); P = lambda r, a: polar(C, r, a)
    w.person('M', -12.2, -120.6, 72); w.thing('X', (*P(10.5, 128), 0)); w.cache((*P(109, 264), 80), (*P(91.6, 9), 190)); w.tower(*P(12.5, 350), 170, 4.4, 10.2); w.find_spots(); w.pave(1)

    def pieces(w, d):
        L.group = 'Yards'; L.put('Ways/GreatSunpetal', (P(106, 94)[0], -5.6, P(106, 94)[1]), 262, 1.4, solid=None, Petal='#ffc83a', Glow='#ffe070*1.2'); L.lamp((P(102, 94)[0], 16, P(102, 94)[1]), '#ffd870', 40, 1.5)
        g = P(12, 112); L.put('Castle/Gazebo', (g[0], w.y(*g), g[1]), 300, 1.0, solid=None, Roof='RoofB'); d.hold(g, 4.4)
    S = dict(gap=.62, lot=(6.0, 12.0), storeys=(0, 1), wide=(7.2, 9.4))
    d = T.dress(w, 'Petal', WALLS, ROOFS, PAINTS, FRONT, KERB, RAIL, LOT, TREES, courts=dict(Arbour=(ROOMS, 1.6), Bower=(ROOMS, 1.6), Lookout=(RAIL + ROOMS[:6], 1.6)), lamp='Land/LampPetal', over=dict(Lawn=S, Lily=S, Rose=S, Border=S, Beds=S, Crown=None, Arbour=None, Bower=None, Lookout=None), rail='trellis', wood=['Land/Tree0', 'Land/Tree1', 'Land/Tree2', 'Land/Tree3', 'Land/Tree4', 'Land/Birch0'], n_wood=190, glow='#fff0b0*1', light='#ffe0a0', flags=['Castle/Pennant'], hang=dict(climb=.5, box=.8, Petal=PETALS, Paint=PAINTS), air=AIR, n_air=170, before=pieces, seed=2, share=.8, rise=((13, 3.0), (24, 6.4), (36, 10.0)), behind=dict(storeys=(0, 1), most=40, keep=.6), woods=dict(Leaf=['Leaves', 'LeavesB', 'LeavesC', 'Leaves'], Bark='Bark'))
    d.scatter(wedge(C, 24, 27, 214, 292), 14.6, [('Green/BushBloom0', dict(any=True, **PET)), ('Green/Flowers0', dict(any=True, solid=None, sc=1.4, **PET))], 1.3, 30, edge=.1)
    d.afloat([('Green/LilyPads0', dict(often=2, solid=None, sc=(1.2, 2.4))), ('Green/LilyPads1', dict(often=2, solid=None, sc=(1.2, 2.4))), ('Starfall/Lilies0', dict(often=2, solid=None, sc=(1, 1.6))), ('Starfall/SwanBoat', dict(often=.4, solid=None)), ('Starfall/PaperBoat', dict(often=2, sc=(1.2, 1.8), loose=True, name='Float', solid=None))], 46)
    L.group = 'Air'
    for x, z, y in ((*P(80, 180), 1.5), (*P(80, 92), -1), (*P(80, 270), 6), (*P(80, 354), 10.5), (*P(41, 110), 15), (*P(8, 200), 19.5)):
        L.mark('petals', (x, y + 5, z), 0, r=12, colour='#ffc0d8'); L.mark('pollen', (x, y, z), 0, r=10, colour='#fff0a0')
    w.close(); return w
