"""The Rustworks (World 3, Lv 27-28, south of Bigdig): where everything in the town is melted down and made again, in that order.

    the Gate (0)             in under the pipes: Slag Elementals. Grandmaw Hesk
    the Foundry Line (-8)    sunk, along the slag channel that runs right across the works, ladles tipping into it
    the Middle Works (4)     Rogue Drill-Bots; the Union Hall's court off it
    the Stack (11)           the Union Smokestack on its island and a road right round it, a valve to each furnace: Dominion Sappers
    the East Smelters (0)   under the blast furnaces
    the Smelter Yard (14)    Drillmaster Vane and the Siphon Drill"""
import math

from shapely.geometry import Point, Polygon

import numpy as np

import ways
import ways_town as T
from ways import at, blob, length, polar, yaw

STACK = (-66, -46)


def plan():
    w = ways.Way('Rustworks', 'The Rustworks', 3, W=292, H=280, sea=-92, margin=24); w.tops = dict(country='Yard'); w.mouth(4, 124, 0, 0); G = dict(pave=3.4, top='Metal', road='Yard')
    w.floor('Gate', 0, **G).round(4, 110, 12).road([(4, 108), (-10, 90), (-44, 84), (-84, 88)], 20)
    w.floor('Foundry', -8, **G).road([(-92, 32), (-46, 26), (4, 30), (52, 20)], 22)
    w.floor('Middle', 4, **G).road([(58, 84), (92, 70), (104, 34)], 20)
    w.floor('Stack', 11, **G).round(*STACK, 25.8, .01, 5).cut(Polygon([polar(STACK, 7.3, a) for a in range(0, 360, 18)]))
    w.floor('East', 0, **G).road([(100, -28), (92, -62), (62, -88)], 20)
    w.floor('Smelter', 14, **G).round(4, -92, 22.4, .02, 3).shape([(-5, -128), (13, -128), (13, -110), (-5, -110)])
    w.floor('Hall', 4 + ways.KERB, pave=0, top='Court').round(*w.beside('Middle', .30, -1, r=9.2), 9.2); w.floor('Slag', -8 + ways.KERB, pave=0, top='Metal').round(*w.beside('Foundry', .02, 1), 8.6); w.floor('Claim', ways.KERB, pave=0, top='Yard').round(*w.beside('Gate', .70, 1), 8.6)
    w.stairs('FoundrySteps', 'Gate', 'Foundry', [(-52, 78), (-54, 38)], 9, rests=(.33, .66), top='Metal'); w.stairs('MiddleSteps', 'Gate', 'Middle', [(12, 106), (36, 98), (58, 88)], 8.5, rests=(.5,), top='Metal'); w.stairs('EastSteps', 'Middle', 'East', [(105, 26), (108, 4), (102, -18)], 8.5, rests=(.5,), top='Metal')
    w.stairs('StackSteps', 'Foundry', 'Stack', [(-72, 18), (-70, -18)], 9, rests=(.25, .5, .75), top='Metal'); w.stairs('SmelterEast', 'East', 'Smelter', [(56, -92), (24, -92)], 8, rests=(.33, .66), top='Metal'); w.stairs('SmelterWest', 'Stack', 'Smelter', [(-48, -68), (-14, -86)], 8, rests=(.5,), top='Metal')
    w.bridge('Conveyor', 'Middle', 'Stack', [(88, 44), (48, -2), (-6, -22), (-42, -38)], 4.2, ys=[4.2, 9.0, 12.6, 11.2], look='iron')
    H = [(math.sin(k * math.tau / 24), math.cos(k * math.tau / 24)) for k in range(24)]
    w.beat(1, 'Gate', (0, .24, .97)); w.beat(3, 'Foundry', (0, .04, .96)); w.beat(2, 'Middle', (0, .04, .96)); w.beat(6, 'East', (0, .04, .96)); w.beat(4, 'Stack', [(STACK[0] + 16.3 * a, STACK[1] + 16.3 * b) for a, b in H], True)
    trough = Polygon([(-124, 4), (-60, 2), (-10, 6), (44, -6), (88, -14), (92, -2), (50, 4), (-6, 14.5), (-60, 10.8), (-124, 14)]); w.water(trough.difference(Polygon([(-80, -30), (-60, -30), (-60, 30), (-80, 30)])), -9.6, 1.4, of='Lava'); w.hill(trough.buffer(3.0), -8, near=.2); w.nohouse(trough.buffer(5)); w.nohouse(blob(50, -28, 20)); w.nohouse(blob(4, -132, 16)); w.nohouse(blob(-28, 14, 13)); w.nohouse(blob(22, 8, 13)); w.view(Polygon([(-20, -20), (60, -26), (50, -62), (-22, -60)]))
    return w


WALLS, ROOFS, PAINTS = ('TinA', 'TinB', 'BrickA', 'TinC'), ('SheetA', 'SheetB'), ('#c84a3a', '#e0a030', '#4a6a8a', '#5a5a5a')


def look(L):
    T.surfaces(L, road=('Terrain/DeckPlate', '#dcd0d0', 3.2), walk=('Hub/HexGrate', '#e0c8b0', 2.2), wall=('Hub/SootBrick', '#ecd0c8', 2.8), rock=('Hub/VeinRock', '#c4b4d0', 7.0), lawn=('Terrain/Dirt', '#94889c', 3.2), yard=('Terrain/DeckPlate', '#ccc0c4', 3.4), trim=('Hub/Rivet', '#c8a890', 2.0), wood=('Street/Timber', '#7c6058', 1.4), metal=('Hub/HexGrate', '#c4ac9c', 2.0), court=('Hub/CogTile', '#e0ccc0', 4.0), path=('Hub/Hazard', '#e8c890', 2.0))
    for n, c in zip(('TinA', 'TinB', 'TinC'), ('#ffe8d0', '#a8dcd4', '#c8d0e8')):
        L.tile(n, 'Street/Corrugated', c, 2.4)
    L.tile('BrickA', 'Hub/SootBrick', '#ffe4d4', 2.6)
    for n, c in zip(ROOFS, ('#e0a890', '#a4b4c8')):
        L.tile(n, 'Hub/PatchTin', c, 2.6)
    L.tile('Plate2', 'Hub/Rivet', '#c0a898', 2.4); L.tile('HazardT', 'Hub/Hazard', '#ffe8c0', 1.6); L.look.update(Glow='#ff9a40*1.2', Fabric='#c84a3a', Neon='#ffb040*1.1', Neon2='#ff5040*1.1', Leaf='#5a8a70', Tuft='#7a9880'); L.wear(Brick='BrickA', Plate='Plate2', Hazard='HazardT', Paper='Plate2', Quilt='Rugs', Rock2='WRock', Rock3='WWall', Cloth='Rugs')
    T.daylight(L, '208,48', '#ffd4a8*0.66', '#7468a0', '#c88a68', '#54404c', bounce='#d8643c*0.34', fill='40,30', filllight='#70a0d8*0.34')


GLOW, FIRE = '#ffb050*1.1', '#ff7a30*1.4'; NEON = ('#ffb040*1.1', '#ff5040*1.1', '#40f0e0*1.0')
FRONT = [('Bigdig/Crate0', {}), 'Bigdig/Crate2', ('Street/CoalHeap0', dict(often=1.5)), 'Street/Barrel', ('Street/Drum0', dict(Glow=GLOW)), 'Street/Drum1', 'Street/Tank', ('Bigdig/PitGear0', {}), 'Street/Gears0', ('Bigdig/Bench2', dict(often=1.2)), ('Bigdig/Smithing0', dict(Glow=FIRE)), ('Bigdig/Engine2', dict(Glow=GLOW)), 'Street/Spool', 'Sight/BlastBarrel']
KERB = ['Street/Drum1', 'Street/CoalHeap1', 'Sight/BlastBarrel', ('Bigdig/FireDrum', dict(often=1.4, Glow=FIRE)), 'Bigdig/Crate0', ('Bigdig/PosterPost', dict(often=.6, Paint=PAINTS, Glow=GLOW))]
RAIL = ['Street/Scrap0', 'Bigdig/Scrap1', 'Bigdig/Scrap3', 'Street/CoalHeap0', ('Bigdig/Bench1', dict(out=True)), 'Bigdig/PitGear2', 'Bigdig/MineCart1', 'Street/Barrel', 'Bigdig/Crate1', ('Bigdig/Tinman1', dict(often=.6, Glow=GLOW))]
LOT = ['Street/Scrap1', 'Bigdig/Scrap2', 'Street/Boiler', 'Street/Tank', 'Bigdig/MineCart0', ('Bigdig/Engine0', dict(Glow=GLOW)), ('Bigdig/FireDrum', dict(Glow=FIRE)), 'Street/CoalHeap0', 'Bigdig/PitGear1', ('Bigdig/Smithing2', dict(Glow=FIRE))]
WORKS = [('Bigdig/Smithing0', dict(Glow=FIRE, often=1.5)), ('Bigdig/Smithing1', dict(Glow=FIRE)), ('Bigdig/Smithing3', dict(Glow=FIRE)), ('Bigdig/Engine0', dict(Glow=GLOW)), ('Bigdig/Engine2', dict(Glow=GLOW)), 'Street/Boiler', 'Street/Tank', 'Street/CoalHeap0', 'Bigdig/MineCart1', 'Bigdig/PitGear0', 'Bigdig/PitGear2', ('Bigdig/FireDrum', dict(Glow=FIRE)), 'Sight/BlastBarrel', 'Bigdig/Scrap3']
AIR = [('Starfall/Firefly', 'Twinkle', dict(sc=(.9, 1.7), high=(1.2, 12), Glow='#ff8a40*1.4')), ('Bigdig/Clockwork1', 'Flutter', dict(sc=(1.0, 1.7), high=(3, 11), Paint=PAINTS, Glow=GLOW)), ('Bigdig/LampJelly1', 'Drift', dict(sc=(1.0, 1.8), high=(9, 22), Glow='#ff9a50*1.2'))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors; E = w.edge
    w.person('E', *E('Gate', .30, -1)); w.person('V', *E('Foundry', .30, 1, line=0)); w.thing('G', *[E('Stack', a) for a in (95, 215, 335)]); c = F['Hall'].R.centroid; w.thing('X', (c.x, c.y, 0)); w.thing('O', (c.x + 1.5, c.y + 5.6, 195)); a = F['Slag'].R.centroid; w.cache((a.x - 2, a.y - 2.5, 40), E('East', .95, 1, back=1.8)); a = F['Claim'].R.centroid; w.dig(a.x, a.y - 2.4, 0)
    w.tower(4, -119.4, 0, 4.6, 25.4); w.find_spots(); w.pave(13, runner=None)

    def pieces(w, d):
        L.group = 'Yards'; H = lambda x, z: float(w.height(np.array([x]), np.array([z]))[0])
        L.put('Ways/UnionStack', (STACK[0], 11, STACK[1]), 60, 1.0, solid=True, Glow=FIRE, Paint='#c84a3a', Neon='#ffb040*1.3'); L.lamp((STACK[0], 14, STACK[1] + 9), '#ff8a40', 18, 2.0); L.lamp((STACK[0], 40, STACK[1]), '#ff8040', 50, 2.0); [L.lamp((*polar(STACK, 9.5, a),)[:1] + (13.4,) + (polar(STACK, 9.5, a)[1],), '#ff7a30', 13, 1.8) for a in (60, 180, 300)]; d.hold(STACK, 7.4)
        for x, t in ((-28, 4), (22, -9)):                   # ladles over the channel
            z = 10.2 if x < 0 else 4.2; L.put('Ways/SlagLadle', (x, -8.0, z), t, 1.0, solid=True, Glow=FIRE, Paint='#e0a030'); w.walked.add('Ways/SlagLadle'); L.lamp((x, -4, z + 3), '#ff8030', 22, 2.4); L.mark('sparks', (x, -8, z + 3), 0, r=2.4, colour='#ffb050'); [d.hold((x + q * 7.0, z + e * 3.3), 1.2) for q in (-1, 1) for e in (-1, 1)]
        for x, z, t in ((112.6, -70.4, 300), (84.8, -100.4, 330), (66.4, -58.0, 150)):          # the blast furnaces the east side's for
            y = H(x, z)
            if y > -40:
                L.put('Bigdig/BlastFurnace', (x, y, z), t, 1.15, solid=.85, Glow=FIRE); d.hold((x, z), 6.0); L.lamp((x - 4 * math.sin(math.radians(t - 180)), y + 4, z - 4 * math.cos(math.radians(t - 180))), '#ff8030', 16, 1.8)
        c = F['Hall'].R.centroid; q = np.array([c.x, c.y]); n = np.array(at(F['Middle'].lines[0], length(F['Middle'].lines[0]) * .30)[0]) - q; n /= np.linalg.norm(n); b = q - n * 6.2; L.put('Bigdig/Notice', (b[0], 4 + ways.KERB, b[1]), yaw(n), 1.2, solid=.6, Neon='#ffb040*1.1', Glow=GLOW); d.hold(b, 2.6)
        for f, r, m, k in (('Smelter', 318, 'Bigdig/Walker', dict(Glow=FIRE, Paint='#c84a3a')), ('Smelter', 48, 'Bigdig/QuayCrane', dict(Glow=GLOW, Paint='#e0a030')), ('Middle', None, 'Bigdig/QuayCrane', dict(Glow=GLOW, Paint='#4a6a8a'))):
            x, z, t = E(f, r, back=.4) if r is not None else E(f, .92, -1, back=.6); L.put(m, (x, F[f].y + ways.KERB, z), t, .84, solid=.6, **k); d.hold((x, z), 3.4)
        L.put('Fort/Kettle', (*E('Smelter', 130, back=.2)[:1], 14 + ways.KERB, E('Smelter', 130, back=.2)[1]), 300, 1.0, solid=.7, Glow=FIRE, Lamp=GLOW, Plate='Plate2'); d.hold(E('Smelter', 130, back=.2)[:2], 3.0)
    S = dict(storeys=(0, 2), gap=.10, wide=(8.0, 11.0), deep=9.0); M = dict(storeys=(0, 2), gap=.22, lot=(4, 8), wide=(8.0, 11.0), deep=9.0)
    d = T.dress(w, 'Rust', WALLS, ROOFS, PAINTS, FRONT, KERB, RAIL, LOT, (), courts=dict(Hall=(['Bigdig/Bench0', 'Bigdig/Bench1', ('Bigdig/FireDrum', dict(Glow=FIRE)), 'Bigdig/LongTable0', 'Street/Barrel', 'Bigdig/Crate0'], 2.0), Slag=(WORKS, 1.8), Claim=(LOT, 1.9)), lamp='Bigdig/StreetLamp1', every=14.0, over=dict(Gate=S, Foundry=M, Middle=S, Stack=None, East=M, Smelter=None, Hall=None, Slag=None, Claim=None), rail='grate', under='iron', wood=['Street/Tank', 'Street/Boiler', 'Land/PipeStack', ('Bigdig/GiantCap1', dict(Cap=('#d89048', '#c86a5a'), Glow='#ffd090*0.9'))] + [('Street/Scrap%d' % i, dict(sc=q, r=.9)) for i, q in ((0, 4.8), (1, 3.8), (0, 6.4), (1, 5.4))] + [('Street/CoalHeap0', dict(sc=3.0, r=1.0)), ('Street/CoalHeap1', dict(sc=2.4, r=1.0))], n_wood=130, glow=GLOW, light='#ff9a50', glass='#ff9a40*1.0', behind=dict(storeys=(0, 3), most=60, keep=.8, inset=4.6), bits=['Street/Gauge', 'Street/PipeDrop'] + ['Bigdig/WallBit%d' % i for i in range(0, 18, 2)], flags=['Castle/Pennant'], hang=dict(climb=0, box=.0, bit=.6, Paint=PAINTS, Neon=NEON, Glow=GLOW), air=AIR, n_air=110, before=pieces, seed=37, share=.95, rise=((12.5, 6.0), (20.0, 13.0)))
    f = F['Stack']; d.scatter(f.V, 11 + ways.KERB, WORKS, 2.6, 22, group='Yards', edge=.05); f = F['Smelter']; d.scatter(f.V, 14 + ways.KERB, WORKS, 2.4, 20, group='Yards', edge=.05)
    L.group = 'Air'
    for x, y, z in ((STACK[0], 52, STACK[1]), (100, 6, -70), (4, 22, -100)):
        L.mark('sparks', (x, y, z), 0, r=2.6, colour='#ff9a40')
    L.mark('mist', (-10, -9, 8), 0, r=30, colour='#c86a4a'); L.mark('fireflies', (-50, -6, 26), 0, r=16); w.close('none', -92); return w
