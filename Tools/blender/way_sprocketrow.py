"""Sprocket Row (World 3, Lv 25-27, east of Bigdig): the Company's market, one street wound round a hole.

    the Gate (0)             in from the town under the great cog: Scrap Rats, Runner stalls, Pobble's shoeshine
    Collectors' Corner (6)   first turn: Company Collectors
    the Counting House (12)  the Company's great till looks out over the road
    the Bruiser Lot (17)     third turn
    the Top (23)             Copperjaw's, his strongbox, and the back alley where the scrip goes
    the Scrap Yard (-9)      the hole in the middle that everything's thrown down: everybody can see it, not everybody comes back up
The Cogwalk goes over the hole from the Top to the Corner."""
import math

from shapely.geometry import Point, Polygon

import numpy as np

import ways
import ways_town as T
from ways import at, blob, length, polar, yaw

PIT = (2, 2)


def plan():
    w = ways.Way('SprocketRow', 'Sprocket Row', 3, W=304, H=260, sea=-96, margin=26); w.tops = dict(country='Yard'); w.mouth(-136, 98, 270, 0); G = dict(pave=3.4, top='Walk')
    w.floor('Gate', 0, **G).round(-122, 96, 12).road([(-122, 96), (-92, 92), (-58, 88), (-22, 90)], 20)
    w.floor('Corner', 6, **G).road([(34, 82), (72, 66), (92, 34)], 20)
    w.floor('Counting', 12, **G).road([(96, -20), (78, -60), (38, -80)], 20)
    w.floor('Lot', 17, **G).round(-32, -84, 20.5, .02, 4)
    w.floor('Top', 23, **G).round(-92, -34, 23.4, .02, 6).shape([(-126, -44), (-110, -44), (-110, -26), (-126, -26)])
    w.floor('Yard', -9, pave=3.0, top='Metal', road='Yard').round(*PIT, 24, .03, 5)
    w.floor('Alley', 23 + ways.KERB, pave=0, top='Court').round(*w.beside('Top', 14, r=8.8), 8.8); w.floor('Attic', 12 + ways.KERB, pave=0, top='Metal').round(*w.beside('Counting', .02, -1), 8.6); w.floor('Claim', 6 + ways.KERB, pave=0, top='Yard').round(*w.beside('Corner', .45, -1), 8.6)
    w.stairs('CornerSteps', 'Gate', 'Corner', [(-12, 90), (24, 86)], 8.5, rests=(.5,)); w.stairs('CountingSteps', 'Corner', 'Counting', [(95, 26), (99, 8), (98, -10)], 8.5, rests=(.5,)); w.stairs('LotSteps', 'Counting', 'Lot', [(28, -83), (-10, -84)], 8.5, rests=(.5,)); w.stairs('TopSteps', 'Lot', 'Top', [(-48, -76), (-74, -52)], 8.5, rests=(.5,))
    w.stairs('YardDrop', 'Gate', 'Yard', [(-46, 80), (-34, 60), (-16, 20)], 8, rests=(.33, .66), top='Metal'); w.stairs('YardClimb', 'Yard', 'Counting', [(20, -12), (50, -36), (76, -54)], 8, rests=(.2, .4, .6, .8), top='Metal')
    w.bridge('Cogwalk', 'Top', 'Corner', [(-72, -28), (-34, -4), (10, 14), (50, 40), (72, 58)], 4.0, ys=[23.2, 23.4, 20.6, 14.2, 6.2], look='iron')
    H = [(math.sin(k * math.tau / 10), math.cos(k * math.tau / 10)) for k in range(10)]
    w.beat(1, 'Gate', (0, .20, .97)); w.beat(2, 'Corner', (0, .04, .96)); w.beat(3, 'Counting', (0, .04, .96)); w.beat(4, 'Lot', [(-32 + 9.6 * a, -84 + 9.6 * b) for a, b in H], True); w.beat(6, 'Yard', [(PIT[0] + 12 * a, PIT[1] + 12 * b) for a, b in H], True)
    w.nohouse(blob(*PIT, 62)); w.hill(Polygon([(-60, 60), (54, 62), (68, 30), (66, -44), (20, -62), (-58, -54), (-64, 0)]), -9, near=.3); w.nohouse(blob(-134, -34, 18)); q, u = at(w.floors['Counting'].lines[0], length(w.floors['Counting'].lines[0]) * .52); n = np.array([-u[1], u[0]]); n = n if n @ (np.array([140, -90]) - q) > 0 else -n; w.nohouse(blob(*(q + n * 22), 13)); w.till = (q, n)
    return w


WALLS, ROOFS, PAINTS = ('TinA', 'TinB', 'TinC', 'TinD'), ('SheetA', 'SheetB', 'SheetC'), ('#c84a3a', '#2f9a94', '#e0a030', '#7a4a9a', '#5a8a3a')


def look(L):
    T.surfaces(L, road=('Hub/CogTile', '#fff0e8', 4.2), walk=('Hub/Decking', '#e8c4a8', 2.4), wall=('Hub/SootBrick', '#f4d8cc', 2.8), rock=('Hub/VeinRock', '#d4c4dc', 7.0), lawn=('Terrain/Dirt', '#a494a8', 3.2), yard=('Terrain/Dirt', '#a4929c', 3.0), trim=('Hub/Rivet', '#d0b8a4', 2.0), wood=('Street/Timber', '#8c6c60', 1.4), metal=('Hub/HexGrate', '#b8a498', 2.0), court=('Hub/PatchTin', '#c0a8a0', 2.8), path=('Hub/CopperShingle', '#d8a890', 2.2))
    for n, c in zip(WALLS, ('#ffe0c8', '#c0dcd8', '#f0c890', '#d8c8e8')):
        L.tile(n, 'Street/Corrugated', c, 2.4)
    for n, c in zip(ROOFS, ('#d89c84', '#8ab0a8', '#a89cc0')):
        L.tile(n, 'Hub/PatchTin', c, 2.6)
    L.tile('Plate2', 'Hub/Rivet', '#c0aca0', 2.4); L.look.update(Glow='#ffc060*1.1', Fabric='#c84a3a', Neon='#40f0e0*1.1', Neon2='#ff50b0*1.1', Leaf='#5a9a78', Tuft='#7ab890'); L.tile('HazardT', 'Hub/Hazard', '#ffe8c0', 1.6); L.wear(Brick='WWall', Plate='Plate2', Hazard='HazardT', Paper='Plate2', Quilt='Rugs', Rock2='WRock', Rock3='WWall', Cloth='Rugs')
    T.daylight(L, '232,52', '#ffdcb8*0.74', '#7466a4', '#c49078', '#54424e', bounce='#b0704c*0.34', fill='60,30', filllight='#60ccc4*0.36')


GLOW, NEON = '#ffc060*1.1', ('#40f0e0*1.1', '#ff50b0*1.1', '#a0ff70*1.1', '#ffb040*1.1')
FRONT = [('Bigdig/Stall0', dict(often=1.5, sc=.86, Paint=PAINTS, Glow=GLOW, Fabric=PAINTS)), ('Bigdig/Stall1', dict(often=1.5, sc=.86, Paint=PAINTS, Glow=GLOW, Fabric=PAINTS)), ('Bigdig/Stall2', dict(often=1.5, sc=.86, Paint=PAINTS, Glow=GLOW, Fabric=PAINTS)), ('Bigdig/Crate0', dict(often=1.5)), 'Bigdig/Crate1', 'Bigdig/Crate2', ('Bigdig/Vendor0', dict(Glow=GLOW, Paint=PAINTS, Neon=NEON)), ('Bigdig/Vendor1', dict(Glow=GLOW, Paint=PAINTS, Neon=NEON)), ('Bigdig/Bench0', dict(often=1.5)), 'Street/Drum1', ('Street/Drum0', dict(Glow=GLOW)), 'Street/Tank', 'Bigdig/PipePot0', 'Bigdig/PipePot2', 'Street/Barrel', ('Bigdig/Scrap0', {}), ('Bigdig/PitGear0', {}), ('Bigdig/Notice', dict(often=.5, sc=.8, Neon=NEON))]
KERB = [('Bigdig/PipePot0', dict(often=1.5)), ('Bigdig/PipePot1', {}), 'Street/Drum1', ('Bigdig/PosterPost', dict(often=1.2, Paint=PAINTS, Glow=GLOW)), ('Bigdig/FireDrum', dict(often=.8, Glow='#ff8a30*1.3')), ('Bigdig/Crate0', {}), 'Street/Barrel']
RAIL = ['Bigdig/Crate0', 'Bigdig/Crate1', 'Street/Scrap0', 'Bigdig/Scrap1', 'Bigdig/Scrap2', ('Bigdig/Bench1', dict(out=True)), 'Bigdig/PipePot1', 'Street/Barrel', ('Bigdig/PitGear1', {}), ('Bigdig/PitGear2', {}), 'Street/Spool', ('Bigdig/Tinman0', dict(often=.6, Glow=GLOW))]
LOT = ['Street/Scrap0', 'Bigdig/Scrap1', 'Bigdig/Scrap3', 'Street/Tank', 'Street/Boiler', 'Bigdig/Crate2', ('Bigdig/Washing0', dict(often=.6, Fabric=PAINTS)), ('Bigdig/Engine1', dict(Glow=GLOW)), 'Bigdig/MineCart0', ('Bigdig/FireDrum', dict(Glow='#ff8a30*1.3')), 'Bigdig/PipePot0']
SCRAP = [('Bigdig/Scrap0', dict(often=.6)), ('Bigdig/Scrap1', dict(often=2)), ('Bigdig/Scrap2', dict(often=.8)), ('Bigdig/Scrap3', dict(often=2)), ('Street/Scrap0', dict(often=2)), ('Street/Scrap1', dict(often=2)), 'Bigdig/PitGear0', 'Bigdig/PitGear2', 'Street/Gears0', 'Street/Tank', 'Street/Boiler', 'Bigdig/MineCart1', ('Bigdig/FireDrum', dict(Glow='#ff8a30*1.3')), 'Bigdig/Smithing1']
CAPS, CAPGLOW = ('#c8609a', '#4aa8a0', '#d89048', '#8a70c8'), ('#ffb0e0*0.9', '#90fff0*0.9', '#ffe0a0*0.9', '#d0c0ff*0.9')
AIR = [('Starfall/Firefly', 'Twinkle', dict(sc=(.9, 1.6), high=(1.2, 9), Glow='#ffb060*1.3')), ('Bigdig/ToyBalloon0', 'Float', dict(sc=(1.0, 1.6), high=(5, 13), Paint=PAINTS)), ('Bigdig/ToyBalloon1', 'Float', dict(sc=(1.0, 1.6), high=(5, 13), Paint=PAINTS)), ('Bigdig/LampJelly0', 'Drift', dict(sc=(1.0, 1.9), high=(8, 22), Glow=('#40f0e0*1.2', '#ff9a50*1.2'))), ('Bigdig/Clockwork0', 'Flutter', dict(sc=(1.0, 1.7), high=(3, 11), Paint=PAINTS, Glow=GLOW)), ('Bigdig/Clockwork1', 'Flutter', dict(sc=(1.0, 1.7), high=(3, 11), Paint=PAINTS, Glow=GLOW))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors
    E = w.edge; w.person('P', *E('Gate', .16, 1)); w.person('H', *E('Corner', .22, 1)); w.person('Z', *E('Corner', .80, -1)); w.thing('T', E('Corner', .12, -1), E('Counting', .34, -1), E('Lot', 200)); w.thing('M', E('Gate', .55, -1), E('Corner', .62, 1), E('Counting', .86, -1), E('Yard', 50, back=1.6)); w.thing('C', E('Top', 330)); a = F['Alley'].R.centroid; w.thing('X', (a.x, a.y, 0))
    a = F['Attic'].R.centroid; w.cache((a.x + 3, a.y - 3, 300), E('Lot', 120, back=1.8)); a = F['Claim'].R.centroid; w.dig(a.x + 2.2, a.y + 1.6, 230)
    w.tower(-117.0, -35, 90, 4.6, 24.0); w.find_spots(); w.pave(12)

    def pieces(w, d):
        L.group = 'Yards'; H = lambda x, z: float(w.height(np.array([x]), np.array([z]))[0])
        L.put('Ways/CogGate', (-96.5, 0, 92.6), 97, 1.0, solid=True, Paint='#c84a3a', Neon='#40f0e0*1.2', Glow=GLOW); w.walked.add('Ways/CogGate'); L.lamp((-96, 9, 92), '#ffb850', 20, 1.8); [d.hold((-96.5 + q * 1.3, 92.6 + q * 10.4), 2.0) for q in (-1, 1)]
        q, n = w.till; c = q + n * 19.8; y = 12 + ways.KERB; L.put('Ways/GrandTill', (c[0], y, c[1]), yaw(-n), 1.12, solid=True, Paint='#2f8a84', Neon='#ffb040*1.3', Glow=GLOW); w.walked.add('Ways/GrandTill'); d.hold(c - n * 4, 7.2); L.lamp((*(c - n * 9),)[:1] + (y + 8,) + ((c - n * 9)[1],), '#ffc060', 22, 2.0)
        for m, x, z, t, sc, r, k in (('Bigdig/Walker', -10.6, 25.4, 160, .9, 4.0, dict(Glow='#ff9040*1.2', Paint='#c84a3a')), ('Bigdig/ChainHoist0', 0, 0, 0, 1.0, 0, {}), ('Bigdig/QuayCrane', 23.4, -20.0, 300, .9, 3.0, dict(Glow=GLOW, Paint='#e0a030')), ('Bigdig/WayPole', -52.0, 76.0, 30, 1.0, 1.0, dict(Glow=GLOW, Neon='#40f0e0*1', Paint='#e0a030')), ('Bigdig/WayPole', 83.0, 21.0, 200, 1.0, 1.0, dict(Glow=GLOW, Neon='#ff50b0*1', Paint='#2f9a94')), ('Bigdig/DeepBell', 0, 0, 0, 1, 0, {})):
            f = w.floor_at(x, z)
            if r and f is not None:
                L.put(m, (x, w.y(x, z), z), t, sc, solid=.7, **k); d.hold((x, z), r)
        for k, (x, z, to, says) in enumerate(((-32, 111.6, (-34, 90), 'Everything must go!\n(It has to. The shelf fell.)'), (112.6, 4.0, (92, 4), 'Paid in scrip?\nSpend it here.\nYou can only spend it here.'), (4.0, -106.0, (10, -82), 'Lost a cog?\nBuy it back.'), (-118.6, -6.6, (-96, -30), 'Copperjaw says:\nsmile, you owe him.'))):          # what the Company would like you to buy
            y = H(x, z)
            if y > -50:
                T.billboard(w, d, (x, z), y, to, k, says, Neon=NEON[k], Neon2=NEON[(k + 1) % 4], Glow=GLOW, Paint=PAINTS[k])
    S = dict(storeys=(1, 3), gap=.05, wide=(7.0, 9.6), deep=8.6); M = dict(storeys=(1, 4), gap=.06, wide=(7.0, 9.4), deep=8.4)
    d = T.dress(w, 'Rust', WALLS, ROOFS, PAINTS, FRONT, KERB, RAIL, LOT, (), courts=dict(Alley=(LOT, 1.7), Attic=(SCRAP, 1.7), Claim=(LOT, 1.9)), lamp='Bigdig/StreetLamp0', every=13.0, over=dict(Gate=S, Corner=M, Counting=M, Lot=M, Top=S, Yard=None, Alley=dict(storeys=(1, 2), gap=.0, wide=(5.0, 7.0), deep=6.0), Attic=None, Claim=None), rail='pipe', under='iron', wood=[('Bigdig/GiantCap%d' % i, dict(Cap=CAPS, Glow=CAPGLOW)) for i in range(4)] + [('Street/Scrap%d' % i, dict(sc=q, r=.9)) for i, q in ((0, 4.8), (1, 3.8), (0, 6.4), (1, 5.4), (0, 3.2))] + ['Street/Tank', 'Street/Boiler'], n_wood=170, glow=GLOW, light='#ffb860', glass='#ffc060*1.0', behind=dict(storeys=(1, 3), most=56, keep=.8, inset=4.6), bits=['Bigdig/WallBit%d' % i for i in range(18)] + ['Bigdig/NeonSign%d' % i for i in range(10)], flags=['Castle/Pennant'], hang=dict(climb=0, box=.0, bit=.8, Paint=PAINTS, Neon=NEON, Glow=GLOW), strings_=[('Bigdig/Bulbs0', dict(Glow=c)) for c in ('#ffc060*1.2', '#40f0e0*1.2', '#ff50b0*1.2')] if False else [('Street/BeadBulb', dict(Globe=c)) for c in ('#ffc060*1.2', '#40f0e0*1.2', '#ff50b0*1.2')], lit=('#ffc070', 13, .8), air=AIR, n_air=120, before=pieces, seed=31, share=.95, rise=((12.5, 7.0), (22.0, 15.0)))
    f = F['Yard']; d.scatter(f.V, -9 + ways.KERB, SCRAP, 2.0, 40, group='Yards', edge=.05); f = F['Lot']; d.scatter(f.V, 17 + ways.KERB, LOT, 2.6, 12, group='Yards', edge=.05)
    L.group = 'Air'; L.mark('sparks', (-10, -4, 25), 0, r=2.4, colour='#ff9a40'); L.mark('mist', (*PIT, )[:1] + (-8.4,) + (PIT[1],), 0, r=24, colour='#a08070'); L.mark('fireflies', (0, 4, 0), 0, r=20); w.close('none', -96); return w
