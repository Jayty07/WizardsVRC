"""Highroller Heights (World 3, Lv 33-35, a dungeon, north of Bigdig and a long way over it): where the money goes.

    the Strip (0)           in between the chips: Casino Bouncers. Old Pockets, Retired Cardsharp
    the West Strip (7) and the East Strip (7), up either side: Jackpot Golems
    the Forecourt (12)      the fountain, and the Golden Seam's front, eleven floors of it. Snick, Casino Doorman; Lulu, Croupier
    the Back Lot (14)       where the bins are, and a door nobody's meant to know about
    the Golden Seam (18)    the casino's floor, under the open dark: the roof was put up as a stake once, and lost. The vault at the back of it, The Assayer
                            before it, and the lift to what's left of the roof: Marshal Brannoch"""
import math

from shapely.geometry import LineString, Point, Polygon

import numpy as np

import ways
import ways_town as T
from ways import at, blob, length, polar, yaw

COURT, HALL = (6, -12), (-2, 65)


def box(x0, z0, x1, z1):
    return Polygon([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])


def plan():
    w = ways.Way('HighrollerHeights', 'Highroller Heights', 3, W=290, H=300, sea=-145, margin=24); w.tops = dict(country='Yard'); w.mouth(12, -136, 180, 0); G = dict(pave=3.8, top='Walk')
    w.floor('Gate', 0, **G).round(12, -124, 12).road([(12, -122), (18, -102), (9, -78)], 21)
    w.floor('West', 7, **G).road([(-50, -86), (-88, -72), (-102, -34)], 20)
    w.floor('East', 7, **G).road([(72, -86), (104, -68), (110, -30)], 20)
    w.floor('Court', 12, **{**G, 'road': 'Glass'}).round(*COURT, 21.6, .01, 4).cut(Polygon([polar(COURT, 4.6, a) for a in range(0, 360, 20)]))
    w.floor('BackLot', 14, **{**G, 'road': 'Yard'}).road([(114, 22), (113, 54), (94, 88)], 20)
    w.floor('Hall', 18, pave=4.2, top='Plank', road='Deck').shape([(-50, 40), (46, 40), (46, 90), (-50, 90)])
    w.floor('Terrace', 7 + ways.KERB, pave=0, top='Court').round(*w.beside('West', .52, -1), 8.6); w.floor('Bins', 14 + ways.KERB, pave=0, top='Metal').round(*w.beside('BackLot', .80, 1), 8.6); w.floor('Claim', 7 + ways.KERB, pave=0, top='Yard').round(*w.beside('East', .50, 1), 8.6)
    w.stairs('WestSteps', 'Gate', 'West', [(2, -100), (-20, -96), (-40, -89)], 9, rests=(.5,), top='Path'); w.stairs('EastSteps', 'Gate', 'East', [(28, -102), (46, -96), (62, -90)], 9, rests=(.5,), top='Path'); w.stairs('CourtSteps', 'Gate', 'Court', [(9, -68), (6, -34)], 12, rests=(.33, .66), top='Path')
    w.stairs('WestCourt', 'West', 'Court', [(-94, -26), (-66, -12), (-24, -11)], 8, rests=(.25, .5, .75), top='Path'); w.stairs('EastCourt', 'East', 'Court', [(102, -22), (72, -12), (36, -11)], 8, rests=(.25, .5, .75), top='Path'); w.stairs('LotSteps', 'East', 'BackLot', [(111, -22), (114, 14)], 8, rests=(.5,), top='Metal')
    w.stairs('RedCarpet', 'Court', 'Hall', [(6, 10), (6, 38)], 14, rests=(.5,), top='Sand')
    H = [(math.sin(k * math.tau / 6), math.cos(k * math.tau / 6)) for k in range(6)]
    w.beat(1, 'Gate', (0, .10, .97)); w.beat(2, 'West', (0, .04, .96)); w.beat(3, 'East', (0, .04, .96)); w.beat(4, 'BackLot', (0, .04, .96)); w.beat(6, 'Hall', [(-40, 65), (-26, 62), (-12, 65)]); w.beat(7, 'Hall', [(29 + 7.6 * a, 65 + 7.6 * b) for a, b in H], True); w.inner = {6, 7}
    w.hill(box(-78, 17.6, 74, 122), 30, near=.25); w.nohouse(box(-80, 14, 76, 124)); w.sheer.add('Hall'); return w


WALLS, ROOFS, PAINTS = ('TinA', 'TinB', 'TinC', 'Plush'), ('SheetA', 'SheetB'), ('#c83a5a', '#e0a838', '#3a3a80', '#2f8a7a', '#7a2a6a')


def look(L):
    T.surfaces(L, road=('Hub/Herringbone', '#d8b0a0', 2.8), walk=('Hub/Chequer', '#f0d8c0', 2.8), wall=('Hub/SootBrick', '#e8c0b8', 2.8), rock=('Hub/VeinRock', '#c8a8b8', 7.0), lawn=('Terrain/Dirt', '#94808c', 3.2), yard=('Terrain/DeckPlate', '#b8a0a0', 3.2), trim=('Hub/Rivet', '#f0c888', 2.0), wood=('Street/Timber', '#7c5850', 1.4), metal=('Hub/HexGrate', '#c8a890', 2.0), court=('Hub/Parquet', '#e8b898', 3.0), path=('Hub/Marble', '#e8c8b0', 2.8), Glass=('Hub/StarMosaic', '#ffffff', 5.0), Deck=('Hub/PeacockCarpet', '#ffffff', 5.0), Plank=('Hub/Parquet', '#d89c80', 3.0), Sand=('Street/Velvet', '#d83048', 2.6))
    for n, c in zip(('TinA', 'TinB', 'TinC'), ('#ffd890', '#e898a0', '#a8a0d8')):
        L.tile(n, 'Street/Corrugated', c, 2.4)
    L.tile('Plush', 'Hub/Damask', '#d88a98', 3.0)
    for n, c in zip(ROOFS, ('#d8a868', '#a07888')):
        L.tile(n, 'Hub/PatchTin', c, 2.6)
    L.tile('CasWall', 'Hub/Damask', '#e07088', 3.4); L.tile('CasLac', 'Hub/Marble', '#8a3048', 3.0); L.tile('CasWood', 'Hub/Panelling', '#d89060', 2.6); L.tile('CasPad', 'Hub/Quilted', '#b83850', 1.8); L.tile('Plate2', 'Hub/Rivet', '#c8a898', 2.4); L.tile('HazardT', 'Hub/Hazard', '#ffe8c0', 1.6)
    L.wear(Wall='CasWall', Lacquer='CasLac', Pad='CasPad', Carpet='WDeck', Plate='Plate2', Hazard='HazardT', Brick='WWall', Paper='Plush', Quilt='Plush', Rock2='WRock', Rock3='WWall', Cloth='Rugs'); L.look.update(Glow='#ffd070*1.2', Bulb='#ffd880*1.3', Neon='#ff5080*1.3', Neon2='#ffd050*1.3', Fabric='#c83a5a', Leaf='#5a9a70', Tuft='#80b888')
    T.daylight(L, '205,52', '#ffe0b8*0.66', '#6c5484', '#d08858', '#503440', bounce='#d88040*0.36', fill='30,30', filllight='#a070d8*0.30')


GLOW = '#ffd070*1.2'; NEON = ('#ff5080*1.3', '#ffd050*1.3', '#50e0ff*1.2', '#a060ff*1.3'); CAS = dict(Bulb='#ffd880*1.3', Neon='#ff5080*1.3', Neon2='#ffd050*1.3', Wood='CasWood', Pad='CasPad')
FRONT = [('Bigdig/Vendor0', dict(often=.8, Glow=GLOW, Paint=PAINTS, Neon=NEON)), ('Bigdig/Bench0', dict(often=1.4)), ('Bigdig/PipePot0', dict(often=1.6)), 'Bigdig/PipePot2', ('Casino/Goods1', dict(often=.8, **CAS)), ('Bigdig/Notice', dict(often=.5, sc=.8, Neon=NEON)), ('Bigdig/Arcade2', dict(often=.8, Glow=GLOW, Paint=PAINTS, Neon=NEON)), 'Bigdig/Crate2']
KERB = [('Bigdig/PipePot0', dict(often=2)), ('Bigdig/PipePot1', dict(often=1.4)), ('Bigdig/PosterPost', dict(often=.6, Paint=PAINTS, Glow=GLOW))]
RAIL = [('Bigdig/Bench1', dict(out=True, often=1.6)), 'Bigdig/PipePot1', 'Bigdig/PipePot2', ('Casino/Goods1', CAS), ('Casino/Goods4', CAS), ('Bigdig/PitGear2', dict(Glow=GLOW, Paint=PAINTS, Neon=NEON))]
LOT = ['Street/Tank', 'Bigdig/Crate2', 'Bigdig/Crate0', ('Casino/Goods3', CAS), ('Casino/Goods5', CAS), ('Casino/Bottle', dict(often=.5, sc=.5, **CAS)), 'Street/Barrel', 'Bigdig/PipePot0', 'Street/Scrap1']
BINS = ['Street/Barrel', 'Street/Drum1', 'Bigdig/Crate0', 'Bigdig/Crate1', 'Street/Scrap0', 'Street/Scrap1', 'Street/Sacks1', ('Bigdig/FireDrum', dict(Glow='#ff8a30*1.3')), ('Casino/Goods0', CAS), ('Casino/Goods2', CAS), 'Street/Tank']
TABLES = [('Casino/Game%d' % i, dict(often=1.6, any=True, **CAS)) for i in range(4)] + [('Casino/Booth', dict(often=.7, **CAS)), ('Casino/Island', dict(often=.8, any=True, **CAS)), ('Casino/Goods2', dict(often=.6, **CAS)), ('Casino/Goods3', dict(often=.5, **CAS)), ('Bigdig/PipePot0', dict(often=1.0))]
AIR = [('Starfall/Firefly', 'Twinkle', dict(sc=(1.0, 1.8), high=(1.2, 12), Glow=('#ffd060*1.5', '#ff80a0*1.4'))), ('Bigdig/ToyBalloon0', 'Float', dict(sc=(1.0, 1.8), high=(6, 18), Paint=PAINTS)), ('Bigdig/ToyBalloon1', 'Float', dict(sc=(1.0, 1.8), high=(6, 18), Paint=PAINTS)), ('Bigdig/LampJelly1', 'Drift', dict(sc=(1.2, 2.2), high=(10, 26), Glow=('#ffc850*1.3', '#ff70a0*1.3'))), ('Bigdig/Clockwork1', 'Flutter', dict(sc=(1.0, 1.7), high=(4, 14), Paint=PAINTS, Glow=GLOW))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors; E = w.edge
    w.person('P', *E('Gate', .56, 1)); w.person('H', 16.0, 7.6, 190); w.person('M', *E('Court', 246)); w.thing('K', E('Gate', .30, -1), E('West', .80, 1), E('East', .80, -1)); a = F['Bins'].R.centroid; w.thing('X', (a.x, a.y, 0)); w.thing('V', (9.4, 91.2, 180)); w.thing('Z', (-2, 88.4, 180)); a = F['Terrace'].R.centroid; w.cache((a.x - 2.4, a.y + 2.0, 60)); a = F['Claim'].R.centroid; w.dig(a.x + 2.2, a.y + 1.4, 270)
    w.L.mark('innerstart', (6, 18, 45.4), 0); w.L.mark('exit', (20.6, 18 + ways.KERB, 38.0), 0); w.L.mark('exit', (-26.0, 18 + ways.KERB, 91.6), 180); w.L.mark('lift', (22.6, 18 + ways.KERB, 91.4), 180); w.find_spots(); w.pave(17, runner=None)

    def pieces(w, d):
        L.group = 'Yards'; H = lambda x, z: float(w.height(np.array([x]), np.array([z]))[0]); P = lambda m, p, t=0, sc=1.0, solid=None, **k: L.put('Casino/' + m, p, t, sc, solid=solid, **{**CAS, **k})
        p, u = at(F['Gate'].lines[0], 9.0); L.put('Ways/ChipGate', (p[0], 0, p[1]), yaw(u) + 180, 1.0, solid=True, Paint='#c83a5a', Glow=GLOW, Neon='#ffd050*1.4'); w.walked.add('Ways/ChipGate'); n = np.array([u[1], -u[0]]); [d.hold(p + n * q * 11.4, 4.2) for q in (-1, 1)]; [L.lamp((p[0] + n[0] * q * 8, 5.0, p[1] + n[1] * q * 8), '#ffc860', 20, 2.0) for q in (-1, 1)]
        # the front of the house: eleven floors either side of the red carpet, a board across, and the bird
        for q in (-1, 1):
            for k in range(4):
                P('Front%d' % ((k + (q > 0)) % 3 == 1), (6 + q * (11.9 + 8.4 * k), 12, 17.3 + .02 * k), 180, (1.02, 1, 1), Neon=NEON[k % 4]); L.box((6 + q * (11.9 + 8.4 * k), 24, 19.4), (8.6, 26, 4.0), name='Front')
        P('Board', (6, 27.2, 14.4), 180, 1.0); P('Bird', (6, 32.6, 15.6), 180, 1.0); L.lamp((6, 30, 6), '#ffc860', 44, 2.6); L.lamp((-22, 22, 8), '#ff70a0', 30, 1.8); L.lamp((34, 22, 8), '#ff70a0', 30, 1.8); d.hold((6, 12), 8.4)
        P('Fountain', (COURT[0], 12, COURT[1]), 0, 1.0, solid=.9); d.hold(COURT, 4.6); L.lamp((COURT[0], 17, COURT[1]), '#ffd070', 24, 2.2)
        for x, z, s, t in ((-52, 110, .86, 180), (48, 111, .92, 180), (-126, 26, .74, 100), (74, 122, .70, 200), (-86, 92, .80, 140)):          # the towers behind it
            y = H(x, z)
            if y > -60:
                P('Skyscraper', (x, y - .5, z), t, s, solid=None, Neon=NEON[int(abs(x)) % 4], Neon2=NEON[int(abs(z)) % 4]); d.hold((x, z), 9 * s)
        # inside: walls, the vault, wheels, chandeliers on their wires
        T.plating(w, F['Hall'], ['Casino/Bay%d' % i for i in (1, 0, 4, 6, 3, 8, 5, 9, 7, 2)], ['Casino/Crest0', 'Casino/Crest1', 'Casino/Crest2'], sink=-.30, skip=lambda x, z: abs(x - 6) < 8.5 and z < 40 or abs(x + 2) < 7.6 and z > 88, lamp=('#ffd080', 13, 1.5), **CAS)
        P('Vault', (-2, 18 + ways.KERB, 94.6), 180, 1.0, solid=.9); d.hold((-2, 93), 5.0); d.hold((22.6, 91.4), 3.4); L.lamp((-2, 24, 88), '#ffd070', 22, 2.4)
        for x, t in ((-53.4, 90), (49.4, 270)):
            P('WheelStand', (x, 18 + ways.KERB, 65), t, 1.0, solid=.8); d.hold((x + (3 if t == 90 else -3), 65), 5.0); a = math.radians(t); P('Wheel', (x + 2.9 * math.sin(a), 18 + ways.KERB + 8.0, 65 + 2.9 * math.cos(a)), t, .9); L.lamp((x + 6 * math.sin(a), 25, 65), '#ff80a0', 20, 1.8)
        g = np.random.default_rng(29)
        for k, (x, z) in enumerate(((-38, 54), (-38, 76), (-14, 54), (-14, 76), (12, 54), (12, 76), (34, 52), (34, 78))):
            y = 18 + 9.4 + .8 * (k % 3); P('Chandelier%d' % (k % 2), (x, y, z), 40 * k); L.lamp((x, y - .8, z), '#ffd080', 22, 1.8); w.walked |= {'Casino/Chandelier0', 'Casino/Chandelier1', 'Casino/Garland'}
        for z in (54, 76):                                  # (what they hang by: a line of bulbs from wall to wall)
            for a, b in zip((-54, -38, -14, 12, 34), (-38, -14, 12, 34, 50)):
                T.cord(L, (a, 18 + (15.0 if a == -54 else 13.6), z), (b, 18 + (15.0 if b == 50 else 13.6), z), 1.1, [('Street/BeadBulb', dict(Globe=GLOW))], 2.0)
        for x, z, m, sc, r in ((-44, 86.6, 'Piano', 1.0, 2.8), (40, 86, 'Dice', 1.0, 2.2), (40, 44.6, 'Cards', .9, 2.4), (-44, 44.6, 'Bottle', .74, 2.2)):
            P(m, (x, 18 + ways.KERB if not (-50 < x < 46 and 40 < z < 90) else 18, z), 180 if z > 65 else 0, sc, solid=.8); d.hold((x, z), r)
        for x0, z0, x1, z1 in ((-46, 42.6, -3, 51.4), (15, 42.6, 42, 48.0), (-46, 78.6, -11, 87.6), (12, 82.0, 19, 87.6), (27, 82.0, 36, 87.6)):          # the tables, along both sides: the middle's for what walks up and down it
            d.scatter(box(x0, z0, x1, z1), 18, TABLES, 1.5, 12, group='Tables', edge=.6, clear=1.0)
        for k, (f, r, s, says) in enumerate((('Gate', .84, -1, 'Somebody has to win.\\nWhy not us?'), ('West', .94, 1, 'Loose slots!\\n(Loose floorboards too.)'), ('East', .06, 1, 'Ask about our\\nsecond chances.\\n(There are none.)'), ('East', .95, 1, 'The Golden Seam:\\nyou can check in'))):
            x, z, t = E(f, r, s, back=.5); T.billboard(w, d, (x, z), F[f].y + ways.KERB, (x + math.sin(math.radians(t)), z + math.cos(math.radians(t))), k, says, .9, Neon=NEON[k], Neon2=NEON[(k + 1) % 4], Glow=GLOW, Paint=PAINTS[k])
        for r in (20, 340):
            x, z, t = E('Court', r, back=1.4); P('Search', (x, 12 + ways.KERB, z), t, 1.0, solid=.8); d.hold((x, z), 1.3)
    S = dict(storeys=(1, 3), gap=.03, wide=(7.0, 9.6), deep=8.6); M = dict(storeys=(1, 4), gap=.05, wide=(7.0, 9.6), deep=8.6)
    d = T.dress(w, 'Rust', WALLS, ROOFS, PAINTS, FRONT, KERB, RAIL, LOT, (), courts=dict(Terrace=(LOT[3:6] + RAIL[:4], 1.8), Bins=(BINS, 1.8), Claim=(LOT, 1.9)), lamp='Bigdig/StreetLamp1', every=14.0, over=dict(Gate=S, West=M, East=M, Court=None, BackLot=dict(storeys=(0, 2), gap=.14, lot=(4, 7), wide=(7.0, 9.6), deep=8.6), Hall=None, Terrace=None, Bins=None, Claim=None), rail='iron', under='iron', wood=[('Bigdig/GiantCap%d' % i, dict(Cap=('#d85a70', '#e0a040', '#8a5ac8'), Glow='#ffe0a0*1.0')) for i in range(4)] + ['Street/Tank', ('Casino/Goods3', dict(sc=2.0, **CAS)), ('Casino/Dice', dict(sc=1.6, r=1.4, **CAS))], n_wood=80, glow=GLOW, light='#ffc870', glass='#ffd880*1.1', behind=dict(storeys=(1, 5), most=30, keep=.8, inset=4.6), bits=['Bigdig/NeonSign%d' % i for i in range(10)] * 2 + ['Bigdig/WallBit%d' % i for i in range(1, 18, 3)], flags=['Castle/Pennant'], hang=dict(climb=0, box=.0, bit=1.1, Paint=PAINTS, Neon=NEON, Neon2=NEON, Glow=GLOW), strings_=[('Street/BeadBulb', dict(Globe=c)) for c in ('#ffd070*1.3', '#ff80a0*1.3')], lit=('#ffd090', 13, .9), air=AIR, n_air=110, before=pieces, seed=53, share=.95, rise=((12.5, 7.0), (22.0, 15.0)))
    f = F['Court']; d.scatter(f.V, 12 + ways.KERB, RAIL, 2.4, 20, group='Yards', edge=.05)
    L.group = 'Air'; L.mark('fireflies', (COURT[0], 16, COURT[1]), 0, r=18); L.mark('fireflies', (HALL[0], 22, HALL[1]), 0, r=26); L.mark('sparks', (-12, 46, 12), 0, r=2.6, colour='#ffd060'); L.mark('sparks', (24, 46, 12), 0, r=2.6, colour='#ffd060'); w.close('none', -145); return w
