"""Highroller Heights (World 3, Lv 33-35, a dungeon, north of Bigdig and a long way over it): where the money goes. All of it's indoors: the Golden Seam bought
the street, then it put a roof on it, with a night painted on the inside that's better than the one there is.

    the Promenade (0)       in between the chips, under the painted sky: Casino Bouncers. Old Pockets, Retired Cardsharp
    the West Wing (7), papered in peacock, and the East Wing (7), in violet: Jackpot Golems
    the Dome (12)           the fountain, and the Golden Seam's own front, eleven floors of it, indoors. Snick, Casino Doorman; Lulu, Croupier
    Behind the Scenes (14)  where the bins are, and a door nobody's meant to know about
    the Golden Seam (18)    the casino's floor. The vault at the back of it, The Assayer before it, and the lift to the roof garden: Marshal Brannoch"""
import math

from shapely.geometry import LineString, Point, Polygon

import numpy as np

import ways
import ways_town as T
from ways import at, blob, length, polar, yaw

COURT, HALL = (6, 0), (-2, 77)


def box(x0, z0, x1, z1):
    return Polygon([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])


def plan():
    w = ways.Way('HighrollerHeights', 'Highroller Heights', 3, W=280, H=300, sea=-145, margin=18); w.tops = dict(country='Yard'); w.mouth(12, -136, 180, 0); G = dict(pave=3.8, top='Walk', cave=True)
    w.floor('Gate', 0, **G).round(12, -124, 12).road([(12, -122), (18, -98), (9, -66)], 21)
    w.floor('West', 7, **G).road([(-50, -78), (-88, -64), (-102, -24)], 20)
    w.floor('East', 7, **G).road([(72, -78), (104, -60), (110, -20)], 20)
    w.floor('Court', 12, **{**G, 'road': 'Glass'}).round(*COURT, 21.6, .01, 4)
    w.floor('BackLot', 14, **{**G, 'road': 'Yard', 'top': 'Metal'}).road([(114, 34), (113, 66), (94, 100)], 20)
    w.floor('Hall', 18, pave=4.2, top='Plank', road='Deck', cave=True).shape([(-50, 52), (46, 52), (46, 102), (-50, 102)])
    S = dict(pave=0, cave=True); w.floor('Terrace', 7 + ways.KERB, top='Court', **S).round(*w.beside('West', .52, -1), 8.6); w.floor('Bins', 14 + ways.KERB, top='Metal', **S).round(*w.beside('BackLot', .80, 1), 8.6); w.floor('Claim', 7 + ways.KERB, top='Yard', **S).round(*w.beside('East', .50, 1), 8.6)
    w.stairs('WestSteps', 'Gate', 'West', [(2, -92), (-20, -88), (-40, -81)], 9, rests=(.5,), top='Path', cave=True); w.stairs('EastSteps', 'Gate', 'East', [(28, -94), (46, -88), (62, -82)], 9, rests=(.5,), top='Path', cave=True); w.stairs('CourtSteps', 'Gate', 'Court', [(9, -56), (6, -22)], 12, rests=(.33, .66), top='Path', cave=True)
    w.stairs('WestCourt', 'West', 'Court', [(-94, -16), (-66, -1), (-24, 1)], 8, rests=(.25, .5, .75), top='Path', cave=True); w.stairs('EastCourt', 'East', 'Court', [(102, -12), (72, -1), (36, 1)], 8, rests=(.25, .5, .75), top='Path', cave=True); w.stairs('LotSteps', 'East', 'BackLot', [(111, -12), (114, 26)], 8, rests=(.5,), top='Metal', cave=True)
    w.stairs('RedCarpet', 'Court', 'Hall', [(6, 22), (6, 50)], 14, rests=(.5,), top='Sand', cave=True)
    H = [(math.sin(k * math.tau / 6), math.cos(k * math.tau / 6)) for k in range(6)]
    w.beat(1, 'Gate', (0, .32, .97)); w.beat(2, 'West', (0, .04, .96)); w.beat(3, 'East', (0, .04, .96)); w.beat(4, 'BackLot', (0, .04, .96)); w.beat(6, 'Hall', [(-40, 77), (-26, 74), (-12, 77)]); w.beat(7, 'Hall', [(29 + 7.6 * a, 77 + 7.6 * b) for a, b in H], True); w.inner = {6, 7}
    w.hill(blob(*COURT, 47), 47, near=.25)                  # (what stands round the dome, outside)
    # each hall its own ceiling (how high it starts, how much higher it is in the middle, what it's papered with) and its own walls
    w.halls = {'': (10.8, 1.4, 'Snow'), 'Gate': (12.6, 4.8, 'Snow'), 'West': (12.4, 4.2, 'Snow'), 'East': (12.4, 4.2, 'Snow'), 'Court': (33.8, 9.5, 'Snow'), 'BackLot': (10.4, 1.6, 'Soil'), 'LotSteps': (9.6, .8, 'Soil'), 'Hall': (14.4, 5.4, 'Lawn'), 'RedCarpet': (12.0, 2.4, 'Lawn'), 'Terrace': (10.2, 2.0, 'Lawn'), 'Bins': (9.0, 1.0, 'Soil'), 'Claim': (8.8, 1.0, 'Soil')}
    w.plain = dict(Gate=('Plank', 'Wall'), Court=('Plank', 'Wall'), Hall=('Plank', 'Wall'), West=('Plank', 'Bed'), Terrace=('Plank', 'Bed'), East=('Plank', 'Lava'), Claim=(None, 'Soil'), BackLot=('Metal', 'Soil'), Bins=('Metal', 'Soil'), WestSteps=(None, 'Bed'), WestCourt=(None, 'Bed'), EastSteps=(None, 'Lava'), EastCourt=(None, 'Lava'), LotSteps=(None, 'Soil'), CourtSteps=(None, 'Wall'), RedCarpet=(None, 'Wall')); return w


WALLS, ROOFS, PAINTS = ('TinA', 'TinB', 'TinC', 'Plush'), ('SheetA', 'SheetB'), ('#c83a5a', '#e0a838', '#3a3a80', '#2f8a7a', '#7a2a6a')


def look(L):
    T.surfaces(L, road=('Hub/Marble', '#ecd4c8', 2.6), walk=('Hub/Chequer', '#f0d8c0', 2.8), wall=('Hub/Damask', '#d86478', 3.6), rock=('Hub/VeinRock', '#c8a8b8', 7.0), lawn=('Hub/PressedTin', '#ffdc98', 3.4), yard=('Terrain/DeckPlate', '#c8b4b0', 3.2), trim=('Hub/Rivet', '#f0c888', 2.0), wood=('Street/Timber', '#7c5850', 1.4), metal=('Hub/HexGrate', '#c8a890', 2.0), court=('Hub/Parquet', '#e8b898', 3.0), path=('Hub/Marble', '#e8c8b0', 2.8), Glass=('Hub/StarMosaic', '#ffffff', 5.0), Deck=('Hub/PeacockCarpet', '#ffffff', 5.0), Plank=('Hub/Parquet', '#d89c80', 3.0), Sand=('Street/Velvet', '#d83048', 2.6), Snow=('Hub/StarPaper', '#ffffff', 6.0, .30), Soil=('Hub/SootBrick', '#f0c4b0', 2.8), Bed=('Hub/PaleDamask', '#3f9c96', 3.6), Step=('Hub/Marble', '#f0d0b0', 2.4), Riser=('Hub/Marble', '#c08068', 1.6))
    L.tile('Violet', 'Hub/PaleDamask', '#7a5cc8', 3.6); L.wear(Lava='Violet')
    for n, c in zip(('TinA', 'TinB', 'TinC'), ('#ffd890', '#e898a0', '#a8a0d8')):
        L.tile(n, 'Street/Corrugated', c, 2.4)
    L.tile('Plush', 'Hub/Damask', '#d88a98', 3.0)
    for n, c in zip(ROOFS, ('#d8a868', '#a07888')):
        L.tile(n, 'Hub/PatchTin', c, 2.6)
    L.tile('CasWall', 'Hub/Damask', '#e07088', 3.4); L.tile('CasLac', 'Hub/Marble', '#8a3048', 3.0); L.tile('LacTeal', 'Hub/Marble', '#1f6a68', 3.0); L.tile('LacViolet', 'Hub/Marble', '#4a3490', 3.0); L.tile('CasWood', 'Hub/Panelling', '#d89060', 2.6); L.tile('CasPad', 'Hub/Quilted', '#b83850', 1.8); L.tile('Plate2', 'Hub/Rivet', '#c8a898', 2.4); L.tile('HazardT', 'Hub/Hazard', '#ffe8c0', 1.6)
    L.wear(Lacquer='CasLac', Pad='CasPad', Carpet='WDeck', Plate='Plate2', Hazard='HazardT', Brick='WSoil', Paper='Plush', Quilt='Plush', Rock2='WRock', Rock3='WSoil', Cloth='Rugs'); L.look.update(Glow='#ffd070*1.2', Bulb='#ffd880*1.3', Neon='#ff5080*1.3', Neon2='#ffd050*1.3', Fabric='#c83a5a', Leaf='#5a9a70', Tuft='#80b888')
    T.daylight(L, '205,62', '#ffe0b8*0.30', '#7c6488', '#c89478', '#5c4448', bounce='#e0a068*0.42', fill='30,40', filllight='#c098e0*0.26')


GLOW = '#ffd070*1.2'; NEON = ('#ff5080*1.3', '#ffd050*1.3', '#50e0ff*1.2', '#a060ff*1.3'); CAS = dict(Bulb='#ffd880*1.3', Neon='#ff5080*1.3', Neon2='#ffd050*1.3', Wood='CasWood', Pad='CasPad')
PALMS = [('Bigdig/PipePot0', dict(often=1.6)), ('Bigdig/PipePot1', dict(often=1.2)), ('Bigdig/PipePot2', {})]
WALK = PALMS + [('Bigdig/Bench0', dict(often=1.8)), ('Casino/Goods1', dict(often=.8, **CAS)), ('Casino/Goods4', dict(often=1.4, **CAS)), ('Bigdig/Vendor0', dict(often=.7, Glow=GLOW, Paint=PAINTS, Neon=NEON)), ('Bigdig/Arcade2', dict(often=1.2, Glow=GLOW, Paint=PAINTS, Neon=NEON)), ('Bigdig/Arcade1', dict(often=.8, Glow=GLOW, Paint=PAINTS, Neon=NEON))]
BINS = ['Street/Barrel', 'Street/Drum1', 'Bigdig/Crate0', 'Bigdig/Crate1', 'Street/Scrap0', 'Street/Scrap1', 'Street/Sacks1', ('Bigdig/FireDrum', dict(Glow='#ff8a30*1.3')), ('Casino/Goods0', CAS), ('Casino/Goods2', CAS), 'Street/Tank']
STORES = BINS + [('Casino/Goods5', dict(often=1.4, **CAS)), ('Bigdig/Engine2', dict(Glow=GLOW)), 'Street/Boiler', ('Casino/Bottle', dict(often=.6, sc=.4, **CAS))]
SUITE = PALMS + [('Casino/Booth', dict(often=1.4, **CAS)), ('Casino/Goods4', CAS), ('Casino/Goods1', CAS), ('Casino/Cards', dict(often=.5, sc=.5, **CAS))]
TABLES = [('Casino/Game%d' % i, dict(often=1.6, any=True, **CAS)) for i in range(4)] + [('Casino/Booth', dict(often=.7, **CAS)), ('Casino/Island', dict(often=.8, any=True, **CAS)), ('Casino/Goods2', dict(often=.6, **CAS)), ('Casino/Goods3', dict(often=.5, **CAS)), ('Bigdig/PipePot0', dict(often=1.0))]
AIR = [('Starfall/Firefly', 'Twinkle', dict(sc=(1.0, 1.8), high=(1.2, 9), Glow=('#ffd060*1.5', '#ff80a0*1.4'))), ('Bigdig/ToyBalloon0', 'Float', dict(sc=(1.0, 1.7), high=(4.5, 9), Paint=PAINTS)), ('Bigdig/ToyBalloon1', 'Float', dict(sc=(1.0, 1.7), high=(4.5, 9), Paint=PAINTS)), ('Bigdig/Clockwork1', 'Flutter', dict(sc=(1.0, 1.6), high=(4, 9), Paint=PAINTS, Glow=GLOW))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors; E = w.edge; K = ways.KERB
    w.person('P', *E('Gate', .56, 1, back=1.1)); w.person('H', 16.6, 19.4, 190); w.person('M', *E('Court', 246, back=1.6)); w.thing('K', E('Gate', .42, -1, back=1.3), E('West', .80, 1, back=1.3), E('East', .80, -1, back=1.3)); a = F['Bins'].R.centroid; w.thing('X', (a.x, a.y, 0)); w.thing('V', (9.4, 103.0, 180)); w.thing('Z', (-2, 100.2, 180)); a = F['Terrace'].R.centroid; w.cache((a.x - 2.4, a.y + 2.0, 60)); a = F['Claim'].R.centroid; w.dig(a.x + 2.2, a.y + 1.4, 270)
    w.L.mark('innerstart', (6, 18, 57.4), 0); w.L.mark('exit', (20.6, 18 + K, 50.2), 0); w.L.mark('exit', (-26.0, 18 + K, 103.4), 180); w.L.mark('lift', (22.6, 18 + K, 103.2), 180); w.find_spots(); w.pave(17, runner='Sand')

    def pieces(w, d):
        L.group = 'Yards'; H = lambda x, z: float(w.height(np.array([x]), np.array([z]))[0]); P = lambda m, p, t=0, sc=1.0, solid=None, **k: L.put('Casino/' + m, p, t, sc, solid=solid, **{**CAS, **k}); BAYS = [('Casino/Bay0', dict(often=1.4)), ('Casino/Bay4', {}), ('Casino/Bay5', dict(often=1.3)), ('Casino/Bay6', dict(often=1.3)), ('Casino/Plain', dict(often=.8))]; CREST = ['Casino/Crest0', 'Casino/Crest2']
        # the lobby: the wall round the way out, chips either side of the street, pillars in the corners
        p, u = at(F['Gate'].lines[0], 5.0); L.put('Ways/ChipGate', (p[0], 0, p[1]), yaw(u) + 180, .80, solid=True, Paint='#c83a5a', Glow=GLOW, Neon='#ffd050*1.4'); w.walked.add('Ways/ChipGate'); n = np.array([u[1], -u[0]]); [d.hold(p + n * q * 9.1, 3.5) for q in (-1, 1)]; [L.lamp((p[0] + n[0] * q * 6, 5.0, p[1] + n[1] * q * 6), '#ffc860', 20, 1.8) for q in (-1, 1)]; P('Lobby', (12, -.02, -134.5), 0, name='Lobby'); [L.box((12 + q * 10.4, 4.5, -135.2), (9.0, 9.4, 1.4), name='LobbyWall') for q in (-1, 1)]; [P('Post0', (12 + q * 12.6, 0, -133.3), 40 * q) for q in (-1, 1)]; [d.hold((x, -134.0), 1.0) for x in range(-2, 28, 2)]; [L.lamp((12 + q * 9, 5.5, -131.5), '#ffc478', 14, 1.7) for q in (-1, 1)]; L.lamp((12, 8.6, -132.5), '#ffb070', 13, 1.6)
        for f, wear in (('Gate', {}), ('West', dict(Wall='WBed', Lacquer='LacTeal', Neon2='#50f0d0*1.2')), ('East', dict(Wall='Violet', Lacquer='LacViolet', Neon='#a060ff*1.3'))):
            T.plating(w, F[f], BAYS, CREST, sink=-.25, tall=1.0, least=3.0, lamp=('#ffd080', 13, 1.5), seed=len(f), **{**CAS, **wear}); l = F[f].lines[0]; m = length(l); s = 8.0 if f != 'Gate' else 17.0; k = 0
            while s < m - 3:                                # down the middle of it, a chandelier; from wall to wall between them, bulbs
                p, u = at(l, s); n = np.array([u[1], -u[0]]); T.hung(w, d, 'Casino/Chandelier1', p[0], p[1], F[f].y + 9.4, 1.0, **CAS)
                if s + 9 < m:
                    p, u = at(l, s + 9); n = np.array([u[1], -u[0]]); a, b = p + n * 14.0, p - n * 14.0; T.cord(L, (a[0], F[f].y + 12.6, a[1]), (b[0], F[f].y + 12.6, b[1]), 1.6, [('Street/BeadBulb', dict(Globe=c)) for c in (GLOW, NEON[k % 4])], 1.6); k += 1
                s += 18.0
        # the dome: the house's own front all round it, a board over the red carpet, and the bird
        T.plating(w, F['Court'], ['Casino/Front0', 'Casino/Front0', 'Casino/Front1'], (), high=33.0, tall=1.0, sink=-.35, least=4.0, seed=5, **CAS); P('Board', (6, 27.4, 17.2), 180, .92); P('Bird', (6, 32.6, 18.0), 180, .80); d.hold((6, 23), 7.4)
        P('Fountain', (COURT[0], 12, COURT[1]), 0, 1.0, solid=.9); d.hold(COURT, 4.6); L.lamp((COURT[0], 17, COURT[1]), '#ffd070', 24, 2.2); T.hung(w, d, 'Casino/Chandelier0', *COURT, 32.0, 2.3, reach=40, strong=2.8, **CAS); [L.lamp((*polar(COURT, 15, a),)[:1] + (y,) + (polar(COURT, 15, a)[1],), c, 26, 1.9) for a, y, c in ((45, 22, '#ffb878'), (135, 26, '#ff90a0'), (225, 22, '#ffb878'), (315, 26, '#ff90a0'))]
        for r in (22, 338):
            x, z, t = E('Court', r, back=1.6); P('Search', (x, 12 + K, z), t, 1.0, solid=.8); d.hold((x, z), 1.3)
        [T.sconces(w, q, light='#ffc478') for q in w.flights]
        # behind the scenes
        T.panels(w, F['BackLot'], [('Siphon/Line%d' % i, dict(often=1.2, sink=-.15, Gold='#c8a050*0.5', Glass='#ffe8b0*0.4', Plate='Plate2')) for i in range(4)] + [('Casino/Vent', dict(often=1.6, sink=-.1, **CAS)), ('Casino/Plain', dict(often=.6, sink=-.2, **CAS))], (1.0, 6.0), share=.8, seed=4, lamp=('#ffb870', 12, 1.4))
        l = F['BackLot'].lines[0]; m = length(l)
        for s in np.arange(7.0, m - 2, 13.0):
            p, u = at(l, s); L.group = 'Lamps'; T.hung(w, d, 'Pit/Hang', p[0], p[1], 14 + 8.0, .5, chain='Casino/Chain', light='#ffc070', reach=20, strong=1.7, Glow=GLOW) if False else L.lamp((p[0], 14 + 8.6, p[1]), '#ffc070', 20, 1.8)
        # the casino: walls, the vault, wheels, chandeliers
        T.plating(w, F['Hall'], ['Casino/Bay%d' % i for i in (1, 0, 4, 6, 3, 8, 5, 9, 7)], CREST, sink=-.30, tall=1.2, least=3.0, skip=lambda x, z: abs(x + 2) < 7.6 and z > 98, lamp=('#ffd080', 13, 1.6), **CAS)
        P('Vault', (-2, 18 + K, 106.4), 180, 1.0, solid=.9); d.hold((-2, 105), 5.0); d.hold((22.6, 103.2), 3.4); L.lamp((-2, 24, 100), '#ffd070', 22, 2.4)
        for x, t in ((-53.54, 90), (49.54, 270)):
            P('WheelStand', (x, 18 + K, 77), t, .98, solid=.8); d.hold((x + (3 if t == 90 else -3), 77), 5.0); a = math.radians(t); P('Wheel', (x + 2.9 * math.sin(a), 18 + K + 8.0, 77 + 2.9 * math.cos(a)), t, .9); L.lamp((x + 6 * math.sin(a), 25, 77), '#ff80a0', 20, 1.8)
        for k, (x, z) in enumerate(((-38, 65), (-38, 89), (-14, 65), (-14, 89), (12, 65), (12, 89), (35, 64), (35, 90))):
            T.hung(w, d, 'Casino/Chandelier%d' % (k % 2), x, z, 18 + 9.6 + .7 * (k % 3), 1.0, **CAS)
        for x, z, m, sc, r in ((-44, 98.4, 'Piano', 1.0, 2.8), (40, 98, 'Dice', 1.0, 2.2), (40, 56.4, 'Cards', .9, 2.4), (-44, 56.4, 'Bottle', .74, 2.2)):
            P(m, (x, 18, z), 180 if z > 77 else 0, sc, solid=.8); d.hold((x, z), r)
        for x0, z0, x1, z1 in ((-46, 54.6, -3, 63.4), (15, 54.6, 42, 60.0), (-46, 90.6, -11, 99.6), (12, 94.0, 19, 99.6), (27, 94.0, 36, 99.6)):          # the tables, along both sides: the middle's for what walks up and down it
            d.scatter(box(x0, z0, x1, z1), 18, TABLES, 1.5, 12, group='Tables', edge=.6, clear=1.0)
        # outside, where nobody goes: the towers on its roof, for the rest of the town to look up at
        L.group = 'Behind'
        for x, z, s, t in ((-54, 124, .86, 180), (50, 124, .92, 180), (-128, 30, .74, 100)):
            y = H(x, z)
            if y > -60:
                P('Skyscraper', (x, y - .5, z), t, s, solid=None, Neon=NEON[int(abs(x)) % 4], Neon2=NEON[int(abs(z)) % 4])
    d = T.dress(w, 'Rust', WALLS, ROOFS, PAINTS, (), PALMS, (), (), (), courts=dict(Terrace=(SUITE, 1.8), Bins=(BINS, 1.8), Claim=(STORES, 1.9)), lamp='Bigdig/StreetLamp1', every=15.0, over={n: None for n in F}, rail='iron', under='iron', wood=(), glow=GLOW, light='#ffc870', near=False, walls_=False, air=AIR, n_air=90, before=pieces, seed=53)
    for f, items in (('Gate', WALK), ('West', WALK), ('East', WALK), ('Hall', WALK), ('BackLot', STORES)):
        d.rails(F[f], items, (1.6, 4.6), kinds=('bank',), inset=1.75)
    f = F['Court']; d.scatter(f.V, 12 + K, WALK, 2.0, 26, group='Yards', edge=1.3)
    L.group = 'Air'; L.mark('fireflies', (COURT[0], 16, COURT[1]), 0, r=18); L.mark('fireflies', (HALL[0], 22, HALL[1]), 0, r=26); [L.mark('sparks', (6 + q * 13, 34, 17), 0, r=2.2, colour='#ffd060') for q in (-1, 1)]; w.close('none', -145); return w
