"""Iron Line Railyard (World 2, Lv 18-20): the Dominion's yard at dusk, coal smoke lying over it, everything in it on rails and none of it going your way.

    the Gate (0)            off the trail between the sheds: gate guards
    the Freight Line (-6)   the cutting along the south: trains standing on both sides of it
    the Middle Yard (3)     up out of the cutting, the engines' way to the roundhouse goes through it
    Signal Hill (12)        the signal tower on its island, a road right round it; the High Line goes from it over the whole yard
    the East Sidings (0)    under the coal stage
    the Roundhouse (6)      the turntable in the middle, two wings of sheds, and between them the Juggernaut's"""
import math

from shapely.geometry import Point, Polygon

import numpy as np

import ways
import ways_town as T
from ways import at, blob, length, polar, yaw


def plan():
    w = ways.Way('IronLineRailyard', 'Iron Line Railyard', 2, W=272, H=324, sea=-24, margin=36); w.tops = dict(country='Sand'); w.mouth(-74, -150, 180, 0); G = dict(pave=3.4, top='Walk', road='Yard')
    w.floor('Gate', 0, **G).round(-74, -134, 12).road([(-74, -132), (-62, -112), (-30, -102), (6, -106), (30, -112)], 20)
    w.floor('Freight', -6, **G).road([(66, -66), (20, -52), (-32, -46), (-88, -54)], 27)
    w.floor('Middle', 3, **G).road([(-92, 6), (-46, -2), (0, 6), (38, 0)], 22)
    w.floor('Hill', 12, **G).round(-74, 66, 24.4, .02, 4).cut(Polygon([polar((-74, 66), 6.0, a) for a in range(0, 360, 20)]))
    w.floor('East', 0, **G).road([(90, -28), (102, 4), (92, 40)], 22)
    w.floor('Round', 6, **G).round(30, 80, 23.6).shape([(21.4, 98), (38.6, 98), (38.6, 118), (21.4, 118)]).nopave(Polygon([(18, 101), (42, 101), (42, 130), (18, 130)]))
    w.floor('Stage', 11 + ways.KERB, pave=0, top='Plank').round(98.6, 82, 8.8, .04, 3); w.floor('Culvert', -6 + ways.KERB, pave=0, top='Court').round(-112.6, -57, 8.4, .05, 6); w.floor('Claim', ways.KERB, pave=0, top='Sand').round(13, -129.4, 8.4, .05, 9)
    w.stairs('GateSteps', 'Gate', 'Freight', [(-26, -94), (-30, -62)], 9, rests=(.5,)); w.stairs('EastSteps', 'Gate', 'East', [(36, -112), (68, -107), (91, -88), (92, -36)], 8, rests=(.2, .4, .6, .8))
    w.stairs('YardSteps', 'Freight', 'Middle', [(-62, -40), (-66, -8)], 9, rests=(.33, .66)); w.stairs('YardSteps2', 'Freight', 'Middle', [(24, -44), (22, -12)], 9, rests=(.33, .66)); w.stairs('HillSteps', 'Middle', 'Hill', [(-70, 14), (-74, 42)], 9, rests=(.33, .66))
    w.stairs('SidingSteps', 'Middle', 'East', [(46, -1), (84, 0)], 9, rests=(.33, .66)); w.stairs('TableRamp', 'Middle', 'Round', [(14, 14), (22, 34), (29, 60)], 9, kind='ramp', top='Path'); w.stairs('StageSteps', 'East', 'Stage', [(95, 48), (99, 78)], 6, rests=(.5,))
    w.bridge('HighLine', 'Hill', 'Stage', [(-50, 60), (-16, 44), (28, 38), (66, 50), (92, 78)], 4.0, ys=[12.3, 14.2, 14.6, 13.4, 11.4], look='iron')
    H6 = [(math.sin(k * math.tau / 10), math.cos(k * math.tau / 10)) for k in range(10)]
    w.beat(1, 'Gate', (0, .24, .97)); w.beat(3, 'Freight', (0, .04, .96)); w.beat(2, 'Middle', (0, .04, .96)); w.beat(6, 'East', (0, .04, .96)); w.beat(4, 'Hill', [(-74 + 15.2 * a, 66 + 15.2 * b) for a, b in H6], True)
    w.nohouse(blob(30, 80, 45)); w.hill(blob(30, 84, 44), 6 + ways.KERB, near=.5); w.nohouse(blob(110, 96, 26))
    return w


WALLS, ROOFS, PAINTS = ('TinA', 'TinB', 'TinC'), ('SheetA', 'SheetB'), ('#b8402e', '#2f7f88', '#e0922a', '#5a5f8c')


def look(L):
    T.surfaces(L, road=('Terrain/Dirt', '#cdb6aa', 3.0), walk=('Hub/Decking', '#c8a080', 2.4), wall=('Hub/SootBrick', '#f0c4aa', 2.6), rock=('Terrain/RedRock', '#e8b8a0', 6.0), lawn=('Terrain/DesertSand', '#d8b088', 3.6), yard=('Terrain/Dirt', '#a88c80', 2.8), trim=('Hub/Rivet', '#a89890', 1.8), wood=('Street/Timber', '#a07c60', 1.4), court=('Hub/RingPave', '#c0a898', 2.8), path=('Terrain/RailTies', '#c8a890', 2.6), metal=('Street/Metal', '#7a7078', 2.0))
    for n, c in zip(WALLS, ('#ffdcc0', '#c8e0dc', '#f4e4c4')):
        L.tile(n, 'Street/Corrugated', c, 2.4)
    for n, c in zip(ROOFS, ('#e0a890', '#a8a4b8')):
        L.tile(n, 'Hub/PatchTin', c, 2.6)
    L.tile('YardBrick', 'Terrain/Brick', '#d8a088', 3.0); L.tile('Slab', 'Terrain/DeckPlate', '#8c8488', 2.2); L.look.update(Glow='#ffb850*1.1', Fabric='#b8402e'); L.wear(Brick='YardBrick', Plate='Slab', Rock2='WRock', Rock3='WWall', Cloth='Rugs')
    T.daylight(L, '262,26', '#ffc896*1.0', '#8886b0', '#f0b080', '#94705c', bounce='#c87c58*0.34', fill='70,34', filllight='#9a98d4*0.34')


GLOW, FIRE = '#ffc060*1.1', '#ff7a30*1.3'
FRONT = [('Street/Barrel', dict(often=2)), 'Street/Crate0', 'Street/Crate1', 'Street/Sacks0', 'Street/Spool', 'Street/CoalHeap0', ('Archrock/PlankBench', dict(often=1.5)), 'Sight/TrainWheel', ('Street/Drum0', dict(Glow=GLOW)), 'Street/Drum1', 'Street/Gears0', ('Archrock/Telegraph', dict(often=.6)), ('Sight/LuggageCart', dict(often=.6)), 'Street/Tank', 'Room/Keg']
KERB = ['Street/Barrel', 'Street/Crate0', 'Street/Drum1', 'Street/CoalHeap1', ('Archrock/LampCrook', dict(often=.3, Glow=GLOW)), 'Street/Spool', 'Sight/TrainWheel']
RAIL = ['Street/Barrel', 'Street/Crate1', 'Street/CoalHeap0', 'Street/CoalHeap1', 'Street/Scrap0', 'Street/Scrap1', 'Street/Gears1', ('Archrock/StationBench', dict(out=True)), ('Archrock/Scrub0', dict(solid=None)), 'Street/Woodpile', 'Street/Rubble0', 'Sight/TrainWheel']
LOT = [('Archrock/Scrub1', dict(any=True, solid=None)), 'Street/Scrap0', 'Street/Tank', 'Street/Boiler', 'Street/CoalHeap0', 'Street/Crate0', 'Street/OreCart', 'Street/Woodpile', ('Archrock/WashLine', dict(often=.5)), 'Street/Spool']
SHEDS = [('Street/Boiler', dict(often=2)), 'Street/Tank', 'Street/Gears0', 'Street/Gears1', 'Street/CoalHeap0', 'Sight/TrainWheel', 'Street/Drum0', 'Street/Drum1', 'Street/Spool', 'Street/Crate1', 'Sight/WaterPump']
AIR = [('Starfall/Firefly', 'Twinkle', dict(sc=(.9, 1.6), high=(1.4, 8), Glow='#ff9a50*1.2')), ('Starfall/Firefly', 'Twinkle', dict(sc=(.8, 1.3), high=(4, 16), Glow='#ffd080*1.2')), ('Starfall/Moth2', 'Flutter', dict(sc=(1.0, 1.7), high=(2.5, 9)))]
CARS = {'Engine': ('Archrock/Engine', 9.6, 1.08, dict(Glow=GLOW, Paint='#5a5f8c')), 'Loco': ('Sight/Locomotive', 9.2, 1.12, dict(Glow=FIRE, Paint='#8a3028', Trim='#d8a048')), 'Cattle': ('Sight/CattleCar', 7.4, 1.12, {}), 'Coach': ('Ways/Coach0', None, 1.0, dict(Glow=GLOW, Paint='#2f7f88')), 'Mail': ('Ways/Coach1', None, 1.0, dict(Glow=GLOW, Paint='#a83c2c')), 'Flat': ('Fort/Car1', None, .96, {}), 'Gun': ('Fort/Car2', None, .96, dict(Glow=GLOW)), 'Works': ('Fort/Car0', None, .92, dict(Glow=GLOW, Lamp=GLOW)), 'War': ('Fort/Engine', None, .9, dict(Glow=FIRE)), 'Coal': ('Pit/Cart1', 3.6, 1.35, {})}


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors; w.trains = []; T_ = (30, 80)
    w.person('E', -87.4, -139.4, 70); w.mark('stop', -60.8, -141.4, 300, room=2.0); w.thing('G', (-97.4, 80.4, 120), (-60.0, 90.2, 200), (-50.4, 74.6, 262)); w.thing('X', (10.8, 96.0, 0)); w.thing('O', (53.8, 87.8, 250)); w.cache((101.8, 86.0, 215), (-115.6, -60.6, 40)); w.dig(15.0, -132.0, 20)
    w.tower(30, 109.4, 180, 4.6, 29.4); w.find_spots(); w.pave(9, runner=None); f = F['Round']; from props_ways import TABLE_N, TABLE_R; f.inlays.append((Polygon([polar(T_, TABLE_R, k * 360 / TABLE_N) for k in range(TABLE_N)]), None, True)); L.put('Ways/Turntable', (T_[0], 6, T_[1]), 0, solid=True); w.walked |= {'Ways/Turntable', 'Ways/Roundhouse'}

    def pieces(w, d):
        L.group = 'Yards'; c = (-74, 66); L.put('Ways/SignalTower', (c[0], 12, c[1]), 160, 1.0, solid=True, Paint='#b8402e', Glow='#ffc868*1.3'); d.hold(c, 5.8); L.lamp((c[0], 28, c[1]), '#ffc060', 34, 1.8); L.lamp((c[0], 14.5, c[1] - 6), '#ffb050', 15, 1.4)
        for t in (22, 278):                                 # the roundhouse's wings, engines looking out of them
            L.group = 'Yards'; L.put('Ways/Roundhouse', (T_[0], 6 + ways.KERB, T_[1]), t, 1.0, solid=True, Paint='#8a3028', Glow=FIRE, Brick='YardBrick', Roof='SheetB')
            for k in (0, 1):
                a = t + 15 + 30 * k; q = polar(T_, 31.4, a); L.group = 'Trains'; L.put('Sight/Locomotive' if k == (t < 90) else 'Archrock/Engine', (q[0], 6 + ways.KERB + .1, q[1]), a + 180, 1.12, solid=True, Glow=FIRE, **(dict(Paint=PAINTS[k], Trim='#d8a048') if k == (t < 90) else dict(Paint='#5a5f8c'))); L.lamp((*polar(T_, 27.2, a),)[:1] + (11.5,) + (polar(T_, 27.2, a)[1],), '#ff9048', 16, 1.7)
                for r in np.arange(TABLE_R + 2, 40, 4.1):
                    p = polar(T_, r, a); L.group = 'Track'; L.put('Archrock/RailRun', (p[0], (6 if r < 23.6 else 6 + ways.KERB) + .035, p[1]), a)
        L.group = 'Yards'; f = F['Freight'].lines[0]; T.siding(w, d, CARS, f, -6, 11.0, 1, 36, ('Mail', 'Cattle', 'Cattle')); T.siding(w, d, CARS, f, -6, 11.0, 58, 118, ('Flat', 'Coal', 'Coal', None, 'Cattle', 'Works', 'Gun'))
        T.siding(w, d, CARS, f, -6, -11.0, 6, 86, ('War', 'Gun', None, 'Coal', 'Coal', 'Cattle', None, 'Flat', 'Coach')); T.siding(w, d, CARS, f, -6, -11.0, 111, 150, ('Cattle', None, 'Mail', 'Loco'))
        T.siding(w, d, CARS, F['Middle'].lines[0], 3, 9.4, 34, 84, ('Flat', 'Coal', None, 'Engine', 'Cattle')); T.siding(w, d, CARS, F['East'].lines[0], 0, 9.4, 4, 64, ('Cattle', 'Coal', None, 'Coach', 'Cattle', 'Loco'))
        L.group = 'Yards'; q, u = at(F['East'].lines[0], 34); n = np.array([u[1], -u[0]]); q = q - n * 15.4; H = float(w.height(np.array([q[0]]), np.array([q[1]]))[0])
        x, z = polar(T_, 30.4, 310); L.group = 'Trains'; L.put('Sight/CattleCar', (x, 6 + ways.KERB, z), 40, 1.12, solid=True); d.hold((x, z), 3.4)          # (the one you hide in)
        L.group = 'Yards'; x, z = -108, 14; y = float(w.height(np.array([x]), np.array([z]))[0])
        for m, x, z, t, sc, r, k in (('Archrock/WaterTower', -11.4, 19.6, 200, 1.05, 2.8, dict(Paint='#2f7f88', Glow=GLOW)), ('Archrock/WaterTower', 78.6, 34.6, 90, 1.0, 2.8, dict(Paint='#b8402e', Glow=GLOW)), ('Fort/Crane', 52.6, -46.4, 200, 1.0, 3.0, dict(Glow=GLOW))):
            f = w.floor_at(x, z); y = w.y(x, z) if f else float(w.height(np.array([x]), np.array([z]))[0]); L.put(m, (x, y, z), t, sc, solid=.6, **k); d.hold((x, z), r)
    S = dict(storeys=(0, 2), gap=.14, wide=(7.4, 10.4), deep=8.8); R = dict(storeys=(0, 1), gap=.45, lot=(5, 10), wide=(7.4, 10.0))
    d = T.dress(w, 'Rust', WALLS, ROOFS, PAINTS, FRONT, KERB, RAIL, LOT, (), courts=dict(Stage=(SHEDS[4:] + ['Street/Barrel'], 1.9), Culvert=(LOT[1:] + RAIL[:6], 1.8), Claim=(LOT, 1.9)), lamp='Archrock/LampCrook', over=dict(Gate=S, Freight=R, Middle=R, East=S, Hill=None, Round=None, Stage=None, Culvert=None, Claim=None), rail='pipe', wood=['Land/Saguaro0', 'Archrock/Hoodoo0', 'Archrock/Hoodoo1', 'Archrock/Hoodoo2', 'Archrock/Scrub1', 'Archrock/Scrub4', 'Street/Scrap0'], n_wood=150, glow=GLOW, light='#ffb060', glass='#ffb860*1.0', behind=dict(storeys=(0, 2), most=60, keep=.7), bits=['Street/Gauge', 'Street/PipeDrop', 'Archrock/WallThing3', 'Archrock/WallThing7'], flags=['Castle/Pennant'], hang=dict(climb=0, box=0, Paint=PAINTS), air=AIR, n_air=110, before=pieces, seed=19, share=.92, rise=((13.5, 6.0), (24.0, 13.0), (34.0, 20.0)))
    f = F['Round']; d.scatter(f.V.difference(blob(30, 104, 12)), 6 + ways.KERB, SHEDS, 2.4, 14, group='Yards', edge=.05); f = F['Hill']; d.scatter(f.V, 12 + ways.KERB, SHEDS[1:] + RAIL[:5], 2.4, 22, group='Yards', edge=.05)
    L.group = 'Air'
    for x, y, z in ((8, 14, 104), (54, 14, 104), (20, 4, -60), (100, 6, 24)):
        L.mark('sparks', (x, y, z), 0, r=2.4, colour='#ff9a40')
    L.mark('mist', (-20, -5.4, -50), 0, r=22, colour='#c8a898'); L.mark('mist', (30, 6.6, 82), 0, r=18, colour='#d8b0a0'); w.close('desert', -24); return w
