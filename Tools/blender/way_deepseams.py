"""The Deep Seams (World 3, Lv 31-33, a dungeon under Bigdig's east side): the Dominion found a vein of gold down here with no bottom to it, and put a machine at each end.

    the Camp (0)              under the lamps, before the hole: Seam Crawlers, Hollowed Diggers. Old Digger Mott, Surveyor Kib
    the Gallery (-8)          in through the cutting head and down
    the West Seam, the East Seam (-17)
    the Main Seam (-17)       the siphon, up to its arms in the vein; everything that comes out of it runs off down a channel to
    the Siphon Works (-23.5)    tiled like a bath house, and Chief Engineer Strake"""
import math

from shapely.geometry import LineString, Point, Polygon

import numpy as np

import ways
import ways_town as T
from ways import at, blob, length, polar, yaw

HEART, WORKS = (22, -26), (22, -97.5)


def plan():
    w = ways.Way('DeepSeams', 'The Deep Seams', 3, W=300, H=278, sea=-70, margin=26); w.tops = dict(country='Yard'); w.mouth(136, 105, 90, 0); C = dict(pave=4.0, top='Yard', cave=True)
    w.floor('Camp', 0, pave=3.6, top='Metal').round(124, 105, 12).road([(122, 105), (92, 103), (56, 106), (18, 108), (-22, 104)], 20)
    w.floor('Gallery', -8, **C).road([(78, 40), (30, 35), (-18, 40)], 20)
    w.floor('West', -17, **C).road([(-58, 10), (-74, -20), (-66, -54)], 20)
    w.floor('East', -17, **C).road([(104, 6), (112, -26), (98, -58)], 20)
    w.floor('Heart', -17, **C).round(*HEART, 25.2, .02, 5).road([(0, -26), (-64, -24)], 6.5, 'flat').road([(44, -26), (102, -28)], 6.5, 'flat')
    w.floor('Works', -23.5, pave=4.0, top='Court', road='Deck', cave=True).round(*WORKS, 23.4, .01, 6).shape([(WORKS[0] - 6, -118), (WORKS[0] + 6, -118), (WORKS[0] + 6, -132), (WORKS[0] - 6, -132)]).nopave(Polygon([(WORKS[0] - 12, -124.6), (WORKS[0] + 12, -124.6), (WORKS[0] + 12, -140), (WORKS[0] - 12, -140)]))
    w.floor('Vein', -17 + ways.KERB, pave=0, cave=True).round(-94.4, -30, 8.4, .04, 4); w.floor('Store', -17 + ways.KERB, pave=0, cave=True).round(130.4, -30, 8.4, .04, 8); w.floor('Claim', ways.KERB, pave=0, top='Yard').round(*w.beside('Camp', .60, 1), 8.6)
    w.stairs('Mouth', 'Camp', 'Gallery', [(36, 98), (36, 40)], 11, kind='ramp', top='Metal', cave=True); w.daylight(Polygon([(-60, 150), (120, 150), (120, 80), (-60, 80)])); w.nohouse(blob(36, 86, 18))
    w.stairs('WestIncline', 'Gallery', 'West', [(-24, 40), (-42, 34), (-54, 22), (-57, 8)], 8, rests=(.5,), cave=True); w.stairs('EastIncline', 'Gallery', 'East', [(84, 40), (96, 32), (102, 18), (103, 4)], 8, rests=(.5,), cave=True); w.stairs('HeartSteps', 'Gallery', 'Heart', [(26, 30), (24, -4)], 9, rests=(.33, .66), cave=True); w.stairs('WorksSteps', 'Heart', 'Works', [(22, -48), (22, -78)], 10, rests=(.5,), top='Metal', cave=True)
    H = [(math.sin(k * math.tau / 24), math.cos(k * math.tau / 24)) for k in range(24)]
    w.beat(1, 'Camp', (0, .20, .52)); w.beat(2, 'Camp', (0, .64, .97)); w.beat(3, 'West', (0, .04, .96)); w.beat(4, 'East', (0, .04, .96)); w.beat(6, 'Heart', [(HEART[0] + 16.0 * a, HEART[1] + 16.0 * b) for a, b in H], True); w.beat(5, 'Works', [(WORKS[0] + 9 * a, WORKS[1] + 9 * b) for a, b in H[::4]], True); w.inner = {5}
    w.hill(Polygon([(-120, 84), (150, 84), (150, 50), (96, 60), (-30, 62), (-120, 50)]), 15, near=2.4); w.hill(Polygon([(12, 84), (60, 84), (60, 48), (12, 48)]), 19, near=1.2); w.sheer.add('Works') if hasattr(w.sheer, 'add') else w.sheer.append('Works')
    return w


def look(L):
    T.surfaces(L, road=('Terrain/MineRock', '#b8a4b4', 3.6), walk=('Hub/HexGrate', '#c0a898', 2.2), wall=('Hub/SootBrick', '#c8b0b4', 2.8), rock=('Hub/VeinRock', '#c8b0cc', 6.0), lawn=('Terrain/MineRock', '#988894', 4.0), yard=('Terrain/MineRock', '#c0a8b4', 3.2), trim=('Hub/Rivet', '#c0a890', 2.0), wood=('Street/Timber', '#8c6c5c', 1.4), metal=('Hub/HexGrate', '#bca89c', 2.2), court=('Hub/PaintedTile', '#8ad0c8', 2.2), path=('Hub/CopperShingle', '#d8a890', 2.2), Deck=('Hub/PaintedTile', '#a8e0d8', 2.8), Soil=('Terrain/MineRock', '#a08c98', 4.0), Bed=('Terrain/MineRock', '#78687c', 4.0))
    for n, c in zip(('TinA', 'TinB'), ('#d8c0a8', '#a0b8b8')):
        L.tile(n, 'Street/Corrugated', c, 2.4)
    L.tile('SheetA', 'Hub/PatchTin', '#b89080', 2.6); L.tile('Deep', 'Terrain/MineRock', '#94809c', 3.0); L.tile('SiTile', 'Hub/PaintedTile', '#66b0aa', 2.0); L.tile('SiBase', 'Hub/SootBrick', '#6a7c80', 2.2); L.tile('SiPlate', 'Hub/Rivet', '#8aa4a4', 2.4); L.tile('HazardT', 'Hub/Hazard', '#ffe8c0', 1.6)
    L.wear(Tile='SiTile', Base='SiBase', Plate='SiPlate', Deep='Deep', Rock2='WRock', Rock3='WWall', Cloth='Rugs', Hazard='HazardT', Brick='WWall'); L.look.update(Glow='#ffc068*1.1', Ore='#ffc840*0.9', Crystal='#5ae0c8*0.8', Gold='#ffc030*1.1', Lamp='#ffe0a0*1.2', Glass='#ffe8b0*0.5')
    T.daylight(L, '140,46', '#ffd8b0*0.50', '#5c5078', '#a87468', '#40343c', bounce='#c89040*0.30', fill='300,30', filllight='#58c0b8*0.24')


GLOW, ORE, GEM, GOLD = '#ffc068*1.1', '#ffc840*0.9', '#5ae0c8*0.8', '#ffc030*1.1'; PAINTS = ('#c84a3a', '#2f8a84', '#e0a030')
FRONT = ['Street/Barrel', ('Bigdig/Bench0', dict(often=1.4)), 'Bigdig/Crate0', 'Bigdig/Crate1', 'Bigdig/MineCart0', ('Bigdig/Engine2', dict(Glow=GLOW)), 'Street/Tank', 'Street/Sacks1', ('Bigdig/Smithing0', dict(Glow='#ff7a30*1.4'))]
KERB = ['Street/Barrel', 'Bigdig/Crate0', 'Bigdig/MineCart1', ('Bigdig/FireDrum', dict(Glow='#ff8a30*1.3')), 'Street/Drum1']
RAIL = ['Street/Barrel', 'Bigdig/Crate0', 'Bigdig/MineCart0', 'Street/Scrap0', ('Bigdig/Bench1', dict(out=True)), 'Bigdig/MineCart1', 'Street/CoalHeap0', 'Street/Spool', ('Pit/Heap2', dict(Glow=GLOW))]
DARK = [('Pit/Mite0', dict(often=1.2)), ('Pit/Mite1', dict(Glow=GLOW)), ('Pit/Mite2', dict(often=1.4, Crystal=GEM, Glow=GLOW)), ('Pit/Caps0', dict(often=1.6, solid=None, Crystal=GEM, Ore=ORE)), ('Pit/Caps1', dict(often=1.6, solid=None, Crystal=GEM, Ore=ORE)), ('Pit/Heap0', dict(often=1.4, Ore=ORE, Crystal=GEM)), ('Siphon/Goods0', dict(Gold=GOLD)), ('Siphon/Goods1', dict(Gold=GOLD)), ('Siphon/Goods2', dict(Gold=GOLD)), 'Bigdig/MineCart0', ('Pit/Cart0', dict(Ore=ORE)), 'Street/Drum1']
WORK = [('Siphon/Goods%d' % i, dict(Gold=GOLD)) for i in range(5)] + [('Bigdig/Vat0', dict(Glow=GOLD, sc=1.5)), 'Street/Tank', 'Bigdig/Crate1', 'Street/Barrel']
FACE = [('Pit/Face0', dict(often=1.4, Ore=ORE)), ('Pit/Face1', dict(often=1.6, lit=True, Glow=GLOW)), ('Pit/Face3', dict(often=1.8, Glow=GLOW, Ore=ORE, Crystal=GEM)), ('Pit/Face4', dict(often=1.8, lit=True, Glow=GLOW, Ore=ORE)), ('Pit/Face5', dict(often=1.4, Crystal=GEM)), ('Pit/Face6', dict(often=1.4, Ore=ORE)), ('Pit/Face8', dict(often=1.2, Glow=GLOW, Crystal=GEM)), ('Siphon/Line0', dict(often=2.4, sink=-.10, lit=True, Gold=GOLD)), ('Siphon/Line1', dict(often=2.2, sink=-.10, Gold=GOLD)), ('Siphon/Line2', dict(often=2.2, sink=-.10, Gold=GOLD))]
AIR = [('Starfall/Firefly', 'Twinkle', dict(sc=(1, 1.7), high=(1.2, 7), Glow=('#ffd060*1.3', '#5ae0c8*1.2'))), ('Bigdig/LampJelly1', 'Drift', dict(sc=(.9, 1.6), high=(5, 8.5), Glow=('#5ae0c8*1.2', '#ffc860*1.2'))), ('Bigdig/Clockwork1', 'Flutter', dict(sc=(1.0, 1.6), high=(3, 8), Paint=PAINTS, Glow=GLOW))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors; E = w.edge; cave = [f for f in F.values() if f.cave]
    w.person('N', *E('Camp', .30, 1)); w.person('O', *E('Camp', .52, -1, back=1.8)); w.thing('M', E('Gallery', .90, 1, back=1.8), E('West', .74, 1, back=1.8), E('East', .74, -1, back=1.8)); w.thing('W', E('Heart', 40, back=1.8)); w.thing('J', E('Works', 62, back=1.7), E('Works', 298, back=1.7)); a = F['Store'].R.centroid; b = F['Vein'].R.centroid; w.cache((a.x + 3.0, a.y + 3.0, 240), (b.x - 3.4, b.y - 2.4, 60)); a = F['Claim'].R.centroid; w.dig(a.x - 1.8, a.y + 1.6, 160)
    w.L.mark('innerstart', (HEART[0], -17, HEART[1] - 20.4), 180); w.L.mark('exit', E('Works', 20, back=1.6)[:1] + (-23.5 + ways.KERB,) + E('Works', 20, back=1.6)[1:2], E('Works', 20)[2]); w.L.mark('exit', E('Gallery', .20, 1, back=1.8)[:1] + (-8 + ways.KERB,) + E('Gallery', .20, 1, back=1.8)[1:2], E('Gallery', .20, 1)[2]); w.find_spots(); w.pave(16, runner=None)

    def pieces(w, d):
        L.group = 'Yards'
        L.put('Ways/SeamMouth', (36, -.02, 85.4), 0, 1.0, solid=True, Paint='#c84a3a', Glow=GLOW, Neon='#40f0e0*1.3'); w.walked.add('Ways/SeamMouth'); L.lamp((36, 7, 95), '#ffc070', 22, 2.0); L.lamp((36, 5, 74), '#ffc070', 16, 1.6); [d.hold((36 + q * 10.4, 87), 4.4) for q in (-1, 1)]
        L.put('Siphon/Medusa', (HEART[0], -17.0, HEART[1]), 20, (.76, .74, .76), solid=.9, Gold='#ffc030*1.3', Lamp='#ffe0a0*1.4', Glass='#ffe8b0*0.6'); d.hold(HEART, 6.9); [L.lamp((*polar(HEART, 8.4, a),)[:1] + (-10.4,) + (polar(HEART, 8.4, a)[1],), '#ffc850', 18, 2.2) for a in (45, 165, 285)]; L.lamp((HEART[0], -4, HEART[1]), '#ffd070', 22, 2.0)
        L.put('Siphon/Rotary', (WORKS[0], -23.5, -128.0), 0, 1.25, solid=.9, Gold='#ffc030*1.3', Lamp='#ffe0a0*1.4'); L.lamp((WORKS[0], -17.5, -121), '#ffc850', 26, 2.8); d.hold((WORKS[0], -126), 5)
        for a, m in ((112, 'Vat0'), (142, 'Vat2'), (218, 'Vat1'), (248, 'Vat0')):          # what's been drawn off so far
            x, z, t = E('Works', a, back=2.2); L.put('Siphon/' + m, (x, -23.5 + ways.KERB, z), t, .82, solid=.85, Gold='#ffc030*1.3', Glass='#ffe8b0*0.5'); d.hold((x, z), 2.5); L.lamp((x, -20, z), '#ffc850', 12, 1.6)
        T.plating(w, F['Works'], ['Siphon/Bay%d' % i for i in range(10)], (), sink=-.55, skip=lambda x, z: z > -78 and abs(x - WORKS[0]) < 9, lamp=('#ffd890', 12, 1.3), Gold=GOLD, Lamp='#ffe0a0*1.3', Glass='#ffe8b0*0.5')
        x, z = F['Vein'].R.centroid.coords[0]; L.group = 'Yards'; L.put('Pit/Geode', (x - 4.0, -17 + ways.KERB, z + 3.6), 130, 1.0, solid=.8, Crystal=GEM, Ore=ORE); d.hold((x - 4.0, z + 3.6), 3.0); L.lamp((x, -13, z), '#5ae0c8', 16, 1.8)
        for m, f, r, s, sc, rad, k in (('Pit/Pump', 'West', .30, 1, .8, 3.0, dict(Glow=GLOW, Crystal=GEM)), ('Pit/Stamps', 'East', .32, -1, .8, 2.6, dict(Glow=GLOW, Ore=ORE)), ('Bigdig/Walker', 'Gallery', .62, 1, .74, 2.8, dict(Glow=GLOW, Paint='#c84a3a'))):
            x, z, t = E(f, r, s, back=1.7); L.group = 'Yards'; L.put(m, (x, F[f].y + ways.KERB, z), t, sc, solid=.7, **k); d.hold((x, z), rad)
        for f in cave:
            if f.name != 'Works':
                T.panels(w, f, FACE, (.4, 3.6), share=.92, seed=len(f.name) + 3, lamp=('#ffc060', 11, 1.5), sink=-.35)
        w.walked |= {'Pit/Set1', 'Siphon/Channel0'}
        for f in (F['Gallery'], F['West'], F['East']):
            l = f.lines[0]; m = length(l); s = 5.0
            while s < m - 4:
                p, u = at(l, s); L.group = 'Ribs'; L.put('Pit/Set1', (p[0], f.y, p[1]), yaw(u), (28.0 / 24, 1.0, 1), solid=None, Glow=GLOW); [L.box((p[0] + u[1] * q * 12.2, f.y + 5, p[1] - u[0] * q * 12.2), (1.0, 10, 1.0), yaw=yaw(u), name='Post') for q in (-1, 1)]; [d.hold((p[0] + u[1] * q * 12.2, p[1] - u[0] * q * 12.2), .9) for q in (-1, 1)]; L.lamp((p[0], f.y + 8.4, p[1]), '#ffc070', 17, 1.5); s += 16.5
            for k in range(int(m / 8.0) + 1):               # what runs down the middle: it only looks like a gutter
                p, u = at(l, min(m - .1, 8.0 * k + 1.5)); L.group = 'Channels'; L.put('Siphon/Channel0', (p[0], f.y + .012, p[1]), yaw(u), 1.0, solid=None, Gold=GOLD)
        for k in range(3):
            L.group = 'Channels'; L.put('Siphon/Channel0', (HEART[0], -16.988, HEART[1] - 11.4 - 7.6 * k), 0, 1.0, solid=None, Gold=GOLD) if k < 2 else None
        for x, z, f in ((HEART[0] - 15, HEART[1] + 15, 'Heart'), (HEART[0] + 16, HEART[1] + 14, 'Heart'), (WORKS[0] - 11, WORKS[1], 'Works'), (WORKS[0] + 11, WORKS[1], 'Works'), (-28, -25, 'Heart'), (72, -27, 'Heart')):
            y = F[f].y + 8.0; L.group = 'Ribs'; L.put('Pit/Hang', (x, y, z), 20 * x, 1.0, solid=None, Glow=GLOW); L.lamp((x, y - .5, z), '#ffc878', 22, 1.9)
        g = np.random.default_rng(13); hang = 0
        for x, z in g.uniform((-110, -118), (142, 60), (900, 2)):
            if hang < 60 and any(f.A.buffer(-1.0).contains(Point(x, z)) for f in cave if f.name != 'Works') and math.hypot(x - HEART[0], z - HEART[1]) > 12:
                hang += 1; L.group = 'Roof'; L.put('Pit/Tite%d' % (0 if hang % 3 else 2 if hang % 6 else 3), (x, w.lid.at(x, z) + .5, z), g.uniform(0, 360), g.uniform(.7, 1.25), solid=None, **({'Crystal': GEM, 'Ore': ORE} if hang % 3 == 0 and hang % 6 else {}))
    B = dict(storeys=(0, 2), gap=.22, lot=(4, 8))
    d = T.dress(w, 'Rust', ('TinA', 'TinB'), ('SheetA',), PAINTS, FRONT, KERB, RAIL, RAIL[:6] + ['Street/Boiler'], (), courts=dict(Vein=(DARK[:6], 1.8), Store=([('Siphon/Goods%d' % i, dict(Gold=GOLD)) for i in range(4)] + ['Bigdig/Crate1', 'Street/Barrel'], 1.7), Claim=(RAIL, 1.8)), lamp='Bigdig/StreetLamp1', every=14.0, over=dict({n: None for n in F if n != 'Camp'}, Camp=B), rail='pipe', under='iron', wood=[('Bigdig/GiantCap%d' % i, dict(Cap=('#8a5aa8', '#4aa0a0', '#c08a48'), Glow='#ffe0b0*0.9')) for i in range(4)] + [('Street/Scrap0', dict(sc=4.0, r=.9)), ('Street/CoalHeap0', dict(sc=3.4, r=1.0)), 'Street/Tank', ('Pit/Heap0', dict(sc=1.8, r=1.2, Ore=ORE, Crystal=GEM))], n_wood=110, glow=GLOW, light='#ffc070', glass='#ffc870*1.0', behind=dict(storeys=(0, 2), most=26, keep=.8, inset=4.6), bits=['Street/Gauge', 'Street/PipeDrop'] + ['Bigdig/WallBit%d' % i for i in range(0, 18, 2)], flags=['Castle/Pennant'], hang=dict(climb=0, box=.0, bit=.6, Paint=PAINTS, Glow=GLOW), air=AIR, n_air=130, before=pieces, seed=47, share=.92, rise=((12.5, 5.0), (22.0, 11.0)))
    for f in cave:
        if f.pave:
            d.rails(f, WORK if f.name == 'Works' else DARK, (3.0, 7.0), kinds=('bank',), inset=1.6)
    L.group = 'Air'
    for (x, z), f, r in ((HEART, 'Heart', 18), (WORKS, 'Works', 16), ((-72, -20), 'West', 14), ((110, -24), 'East', 14), ((30, 36), 'Gallery', 16)):
        L.mark('pollen', (x, F[f].y + 3, z), 0, r=r, colour='#ffd890'); L.mark('fireflies', (x, F[f].y, z), 0, r=r)
    L.mark('sparks', (HEART[0], -8, HEART[1]), 0, r=3, colour='#ffd060'); w.close('none', -70); return w
