"""The Fusewick Canals (World 3, Lv 28-30, below Bigdig): green water coming down through the town in three steps, and everything that isn't on the Company's books going up them at night.

    the Wharf (0)       in along the bottom water: Sludge Newts. Big Pinch, Sludge-Pilot Marla
    Fuse-Runners' Den (7)
    the West Wharf (14)
    the Locks (22)      Captain Sorrel, whose barge is stuck in the top lock
    the Marine Watch (15) across the swing bridge
    the East Wharf (8)
    the Canal Bed (-10) the bottom lock, pumped dry, in the middle of it all"""
import math

from shapely.geometry import Point, Polygon

import numpy as np

import ways
import ways_town as T
from ways import at, blob, length, polar, yaw

CANAL, BED = 8.0, (8, -30)
LOCKS = ((60, 20.2), (28, 9.2), (6, -2.0))                  # where each gate stands (z), and how high the water behind it is


def box(x0, z0, x1, z1):
    return Polygon([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])


def plan():
    w = ways.Way('FusewickCanals', 'The Fusewick Canals', 3, W=300, H=300, sea=-94, margin=24); w.tops = dict(country='Yard'); w.mouth(136, -120, 90, 0); G = dict(pave=3.4, top='Walk')
    w.floor('Gate', 0, **G).round(126, -120, 12).road([(124, -120), (92, -118), (50, -116), (14, -112)], 20)
    w.floor('Den', 7, **G).road([(-38, -107), (-80, -100), (-112, -72)], 20)
    w.floor('West', 14, **G).road([(-122, -34), (-119, 6), (-100, 46)], 20)
    w.floor('Locks', 22, **G).round(-31, 96, 23.2, .015, 4).shape([(-40, 118), (-22, 118), (-22, 136), (-40, 136)])
    w.floor('Marine', 15, **G).road([(36, 100), (70, 97), (102, 78)], 20)
    w.floor('East', 8, **G).road([(116, 38), (121, -2), (106, -42)], 20)
    w.floor('Bed', -10, pave=3.0, top='Metal', road='Yard').round(*BED, 24.6, .02, 5)
    w.floor('Stores', ways.KERB, pave=0, top='Court').round(*w.beside('Gate', .60, 1), 8.6); w.floor('Hold', 14 + ways.KERB, pave=0, top='Metal').round(*w.beside('West', .30, 1), 8.6); w.floor('Claim', 8 + ways.KERB, pave=0, top='Yard').round(*w.beside('East', .72, 1), 8.6)
    w.stairs('DenSteps', 'Gate', 'Den', [(4, -111), (-28, -108.4)], 8.5, rests=(.5,)); w.stairs('WestSteps', 'Den', 'West', [(-117, -64), (-122.6, -42)], 8.5, rests=(.5,)); w.stairs('LockSteps', 'West', 'Locks', [(-93, 55), (-74, 78), (-52, 90)], 8.5, rests=(.33, .66)); w.stairs('MarineSteps', 'Marine', 'East', [(109, 71), (116, 46)], 8.5, rests=(.5,)); w.stairs('EastSteps', 'East', 'Gate', [(103, -50), (108, -78), (118, -108)], 8.5, rests=(.33, .66))
    w.stairs('BedDrop', 'Den', 'Bed', [(-70, -92), (-44, -70), (-12, -44)], 8, rests=(.2, .4, .6, .8), top='Metal'); w.stairs('BedClimb', 'Bed', 'East', [(30, -34), (66, -40), (98, -32)], 8, rests=(.2, .4, .6, .8), top='Metal')
    w.bridge('SwingBridge', 'Locks', 'Marine', [(-12, 82), (8, 76), (32, 92)], 5.2, ys=[22.2, 23.2, 15.4], look='iron'); w.bridge('Pipewalk', 'West', 'East', [(-108, 16), (-52, 24), (8, 17), (66, 8), (112, 12)], 4.0, ys=[14.2, 14.6, 12.4, 10.0, 8.2], look='iron')
    H = [(math.sin(k * math.tau / 12), math.cos(k * math.tau / 12)) for k in range(12)]
    w.beat(1, 'Gate', (0, .22, .97)); w.beat(2, 'Den', (0, .04, .96)); w.beat(3, 'West', (0, .04, .96)); w.beat(4, 'Marine', (0, .04, .96)); w.beat(6, 'East', (0, .04, .96)); w.beat(7, 'Bed', [(BED[0] + 12.5 * a, BED[1] + 12.5 * b) for a, b in H], True)
    c = CANAL; tops = [138] + [z for z, _ in LOCKS]
    for (z, y), z1, half in zip(LOCKS, tops, (12.4, 9.0, 9.0)):          # the three locks, each with a towpath round it
        p = box(c - half, z, c + half, z1 - (.8 if z1 < 138 else 0)); w.hill(box(c - half - 5, z, c + half + 5, z1), y + 1.2, near=.2); w.water(p, y, 2.4); w.nohouse(p.buffer(9))
    for (z, y), y1 in zip(LOCKS, (9.2, -2.0, -10.3)):
        [w.fall((c + q + r, z - 1.0), (c + q - r, z - 1.0), y - 2.6, y1, (c + q, z - 14), out=1.5) for q, r in ((-5.2, 1.1), (-1.9, .7), (2.2, 1.3), (5.6, .7))]          # (out through the paddles)
    w.water(box(c - 8, .9, c + 8, 5.4), -10.4, 1.4); w.hill(Polygon([(-24, 6), (40, 6), (48, -20), (44, -62), (-30, -62), (-34, -20)]), -10, near=.3)
    south = Polygon([(-44, -131), (150, -134.6), (190, -190), (-44, -190)]); w.water(south, -3.2, 2.6); w.hill(south.buffer(2.5), -3.0); w.nohouse(south.buffer(3)); w.nohouse(blob(-31, 140, 16)); w.view(box(-20, -230, 260, -168)); return w


WALLS = dict(Rust=('TinA', 'TinB', 'TinC'), Quay=('BoardA', 'BoardB', 'BoardC')); ROOFS = dict(Rust=('SheetA', 'SheetB'), Quay=('SheetA', 'SheetB', 'SheetC')); PAINTS = ('#c87a2c', '#2f8a7a', '#8a4a9a', '#c8b83c', '#3a6a9a')


def look(L):
    T.surfaces(L, road=('Terrain/Cobble', '#b4b8c8', 2.4), walk=('Hub/Decking', '#c8b498', 2.4), wall=('Hub/SootBrick', '#c8d0c8', 2.8), rock=('Hub/VeinRock', '#a8b8c0', 7.0), lawn=('Terrain/Grass', '#6a9a80', 3.2), yard=('Terrain/Dirt', '#7c8488', 3.0), trim=('Hub/Rivet', '#b0b8a8', 2.0), wood=('Street/Timber', '#7c7468', 1.4), metal=('Hub/HexGrate', '#a8b0a4', 2.0), court=('Hub/CogTile', '#c8d4cc', 4.0), path=('Hub/CopperShingle', '#a8c0a8', 2.2))
    for n, c in zip(('TinA', 'TinB', 'TinC'), ('#b8e0d0', '#e8d8b0', '#b4b8e0')):
        L.tile(n, 'Street/Corrugated', c, 2.4)
    for n, c in zip(('BoardA', 'BoardB', 'BoardC'), ('#9cc0b0', '#d0b890', '#a8a0c0')):
        L.tile(n, 'Hub/Decking', c, 2.4)
    for n, c in zip(('SheetA', 'SheetB', 'SheetC'), ('#8ab8a0', '#c89c80', '#9490b8')):
        L.tile(n, 'Hub/PatchTin', c, 2.6)
    L.tile('Water', 'Hub/Ripple', '#7cc060', 3.0, .16); L.say('waterdeep', '#1c4c30'); L.say('watershallow', '#64b058'); L.say('waterwave', '.06,10'); L.say('wateralpha', '.94')
    L.tile('Plate2', 'Hub/Rivet', '#a4b0a4', 2.4); L.tile('HazardT', 'Hub/Hazard', '#ffe8c0', 1.6); L.look.update(Glow='#d8ff70*1.0', Ooze='#8ad868*0.7', Fabric='#2f8a7a', Neon='#80ff70*1.1', Neon2='#40e8e0*1.1', Leaf='#5aa878', Tuft='#7ac088'); L.wear(Brick='WWall', Plate='Plate2', Hazard='HazardT', Paper='Plate2', Quilt='Rugs', Rock2='WRock', Rock3='WWall', Cloth='Rugs')
    T.daylight(L, '150,50', '#e8f0c8*0.62', '#5c7c94', '#7cac84', '#3c5048', bounce='#60b050*0.36', fill='320,30', filllight='#8a78d8*0.30')


GLOW, OOZE, NEON = '#ffd878*1.1', '#8ad868*0.7', ('#80ff70*1.1', '#40e8e0*1.1', '#ffb040*1.1')
FRONT = ['Street/Barrel', 'Street/Crate0', 'Street/Crate1', 'Street/RopeCoil', 'Bigdig/Crate0', 'Bigdig/Crate1', 'Street/Fender', 'Street/Sacks1', ('Street/Drum0', dict(Glow=OOZE, often=1.4)), 'Street/Drum1', ('Bigdig/Bench0', {}), 'Street/Floats', ('Bigdig/Dockside0', dict(Glow=GLOW)), ('Bigdig/Dockside1', dict(Glow=GLOW)), 'Street/Tank']
KERB = ['Street/Barrel', 'Street/RopeCoil', 'Street/Drum1', 'Street/Fender', ('Bigdig/FireDrum', dict(often=.8, Glow='#a0ff60*1.2')), ('Bigdig/PosterPost', dict(often=.6, Paint=PAINTS, Glow=GLOW))]
RAIL = ['Street/RopeCoil', 'Street/Crate0', 'Street/Crate1', 'Street/Floats', 'Street/Barrel', ('Street/Drum0', dict(Glow=OOZE)), ('Bigdig/Bench1', dict(out=True)), 'Bigdig/Crate2', 'Bigdig/PipePot0', ('Bigdig/Dockside0', dict(Glow=GLOW)), ('Bigdig/Dockside1', dict(Glow=GLOW))]
LOT = ['Street/Tank', 'Street/Boiler', 'Street/Crate0', 'Bigdig/Crate1', 'Street/Barrel', ('Street/Drum0', dict(Glow=OOZE)), 'Street/Scrap0', 'Bigdig/Scrap1', 'Street/Boat', ('Bigdig/Engine1', dict(Glow=GLOW)), 'Street/Spool', 'Street/Sacks1']
MUCK = ['Street/Scrap0', 'Street/Scrap1', 'Bigdig/Scrap1', 'Bigdig/Scrap2', ('Street/Boat', dict(Paint=PAINTS)), 'Street/Tank', ('Street/Drum0', dict(Glow=OOZE, often=1.6)), 'Street/Gears0', 'Street/Barrel', 'Street/Crate1', 'Bigdig/MineCart1']
AIR = [('Starfall/Firefly', 'Twinkle', dict(sc=(.9, 1.7), high=(1.2, 10), Glow='#b0ff70*1.4')), ('Bigdig/LampJelly1', 'Drift', dict(sc=(1.0, 2.0), high=(8, 22), Glow=('#90f060*1.2', '#60e8e0*1.2'))), ('Starfall/SkyFish0', 'Drift', dict(sc=(.9, 1.6), high=(8, 18))), ('Starfall/SkyFish2', 'Drift', dict(sc=(.9, 1.6), high=(8, 18))), ('Bigdig/Clockwork0', 'Flutter', dict(sc=(1.0, 1.7), high=(3, 11), Paint=PAINTS, Glow=GLOW))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors; E = w.edge; c = CANAL
    w.person('B', *E('Gate', .20, 1)); w.person('M', *E('Gate', .52, -1)); w.thing('G', E('Bed', 24, back=1.6), E('Marine', .06, 1), E('West', .62, -1)); w.thing('X', E('Locks', 96, back=3.4)); w.thing('C', E('Gate', .92, -1), E('Den', .40, -1), E('East', .20, -1)); w.thing('F', E('Gate', .30, -1, back=2.2)); a = F['Hold'].R.centroid; w.cache((a.x - 3, a.y + 2, 120), E('Locks', 210, back=1.8)); a = F['Claim'].R.centroid; w.dig(a.x + 2.2, a.y + 1.4, 270)
    w.tower(-31, 127.4, 180, 4.6, 25.0); w.find_spots(); w.pave(14, runner=None)

    def pieces(w, d):
        L.group = 'Yards'; H = lambda x, z: float(w.height(np.array([x]), np.array([z]))[0])
        for k, (z, y) in enumerate(LOCKS):
            L.put('Ways/LockHead', (c, y, z), 180, (1.0 if k else 1.42, 1, 1), solid=True, Glow=GLOW, Paint=PAINTS[k], Ooze=OOZE); w.walked.add('Ways/LockHead'); L.lamp((c, y - 3, z - 10), '#c8ffb0', 24, 1.0); [L.lamp((c + q * (9.0 if k else 12.6), y + 3.6, z), '#ffd070', 13, 1.3) for q in (-1, 1)]; L.mark('mist', (c, (LOCKS + ((0, -10.3),))[k + 1][1] + .3, z - 5), 0, r=9, colour='#a0f080')
        L.put('Ways/SorrelBarge', (c - 1.6, 20.2, 104), 180, 1.0, solid=True, Paint='#7a4a9a', Glow=GLOW, Cloth='#c8b83c'); w.walked.add('Ways/SorrelBarge'); L.lamp((c - 1.6, 27, 104), '#ffd070', 24, 1.8)
        L.put('Ways/PumpWheel', (-3.9, 9.2, 44.4), 180, 1.0, solid=True, Paint='#2f8a7a', Glow=GLOW, Ooze=OOZE); w.walked.add('Ways/PumpWheel'); L.lamp((-6, 20, 40), '#90ff60', 24, 1.6)
        for m, f, r, s, sc, k in (('Bigdig/QuayCrane', 'Gate', .42, 1, .84, dict(Glow=GLOW, Paint='#c87a2c')), ('Bigdig/QuayCrane', 'Locks', 60, 1, .84, dict(Glow=GLOW, Paint='#7a4a9a')), ('Bigdig/QuayCrane', 'East', .5, -1, .84, dict(Glow=GLOW, Paint='#2f8a7a')), ('Bigdig/Walker', 'Bed', 300, 1, .8, dict(Glow=OOZE, Paint='#2f8a7a'))):
            x, z, t = E(f, r, s, back=.5); L.put(m, (x, F[f].y + ways.KERB, z), t, sc, solid=.6, **k); d.hold((x, z), 3.2)
    S = dict(storeys=(1, 3), gap=.08, wide=(7.0, 9.6), deep=8.4); M = dict(storeys=(0, 2), gap=.16, lot=(4, 7), wide=(7.0, 9.6), deep=8.4)
    d = T.dress(w, {'': 'Rust', 'Gate': 'Quay', 'East': 'Quay'}, WALLS, ROOFS, PAINTS, FRONT, KERB, RAIL, LOT, (), courts=dict(Stores=(LOT, 1.9), Hold=(LOT, 1.9), Claim=(LOT, 1.9)), lamp='Bigdig/StreetLamp2', every=14.0, over=dict(Gate=S, Den=S, West=S, Locks=None, Marine=M, East=S, Bed=None, Stores=None, Hold=None, Claim=None), rail='pipe', under='iron', wood=[('Bigdig/GiantCap%d' % i, dict(Cap=('#4aa880', '#7a9a48', '#5a78b8'), Glow='#c0ff90*0.9')) for i in range(4)] + ['Street/Tank', ('Street/Scrap0', dict(sc=4.4, r=.9)), ('Street/Scrap1', dict(sc=3.8, r=.9)), ('Bigdig/Scrap1', dict(sc=3.6, r=.95))], n_wood=140, glow=GLOW, light='#ffd080', glass='#ffd880*1.0', behind=dict(storeys=(0, 3), most=46, keep=.8, inset=4.6), bits=['Street/Gauge', 'Street/PipeDrop'] + ['Bigdig/WallBit%d' % i for i in range(1, 18, 2)], flags=['Castle/Pennant'], hang=dict(climb=.06, box=.12, bit=.55, Paint=PAINTS, Neon=NEON, Glow=GLOW), strings_=[('Street/BeadLantern', dict(Globe=c)) for c in ('#ffd070*1.1', '#a0ff70*1.1')], lit=('#d8ff90', 13, .8), air=AIR, n_air=100, before=pieces, seed=41, share=.95, rise=((12.5, 6.0), (22.0, 13.0)))
    f = F['Bed']; d.scatter(f.V, -10 + ways.KERB, MUCK, 2.0, 40, group='Yards', edge=.05); f = F['Locks']; d.scatter(f.V, 22 + ways.KERB, RAIL + LOT[:6], 2.4, 22, group='Yards', edge=.05)
    d.afloat([('Street/Boat', dict(often=2, Paint=PAINTS, low=-.25, solid=None, sc=(1, 1.5))), ('Street/Buoy', dict(often=1, solid=None, Glow=GLOW)), ('Street/Floats', dict(often=.6, solid=None)), ('Street/Drum1', dict(often=1, low=-.45, solid=None))], 16, edge=5)
    L.group = 'Air'; L.mark('mist', (60, -2.6, -146), 0, r=34, colour='#90d870'); L.mark('mist', (BED[0], -9.4, BED[1]), 0, r=20, colour='#90c080'); L.mark('fireflies', (BED[0], -4, BED[1]), 0, r=18); w.close('none', -94); return w
