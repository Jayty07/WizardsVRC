"""Lonesome Bend (World 2, Lv 22-25, a dungeon): a town that died when the railroad went round it, and the machine the railroad came back with.

    Main Street (0)          in past the sign: Restless Prospectors. Deputy Hollis meets you
    the West End (-4)        down where the creek was: Phantom Outlaws. Past it, behind the rocks, the hidden trail
    the Station (4)          a train that never left; Old Silas; the bell for the one that still runs
    Chapel Hill (12)         the chapel, the graves, Widow Mae and Parson Abel
    the Drill Fortress       dug into the hill behind the town and plated: the West Yard and the East Yard (6), the Gangway over between them,
                             and the Pit (-8) with the Heron standing over the Heartstone: Railmaster Calloway"""
import math

from shapely.geometry import LineString, Point, Polygon

import numpy as np

import ways
import ways_town as T
from ways import at, blob, length, polar, yaw

PIT = (0, 68)


def plan():
    w = ways.Way('LonesomeBend', 'Lonesome Bend', 2, W=290, H=356, sea=-30, margin=34); w.tops = dict(country='Lawn'); w.mouth(-40, -166, 180, 0); G = dict(pave=3.4, top='Walk'); I = dict(pave=3.2, top='Glass', road='Deck')
    w.floor('Main', 0, **G).round(-40, -150, 12).road([(-40, -148), (-32, -128), (4, -118), (48, -120)], 20)
    w.floor('WestEnd', -4, **G).road([(-84, -118), (-108, -90), (-102, -58)], 20)
    w.floor('Station', 4, **G).road([(94, -110), (105, -76), (98, -42)], 23)
    w.floor('Chapel', 12, **G).round(4, -56, 23.4, .015, 6).shape([(-8, -38), (16, -38), (16, -24), (-8, -24)]).nopave(Polygon([(-12, -36), (20, -36), (20, -10), (-12, -10)]))
    w.floor('WestYard', 6, **I).shape([(-110, 8), (-82, 8), (-82, 72), (-110, 72)]); w.floor('EastYard', 6, **I).shape([(82, 8), (110, 8), (110, 72), (82, 72)])
    w.floor('Pit', -8, **I).round(*PIT, 27).shape([(-15, 88), (15, 88), (15, 108), (-15, 108)]).nopave(Polygon([(-24, 90), (24, 90), (24, 130), (-24, 130)]))
    w.floor('Nook', 6 + ways.KERB, pave=0, top='Deck').round(-96, 83.4, 8.6); w.floor('Crypt', 12 + ways.KERB, pave=0, top='Court').round(*polar((4, -56), 35.0, 305), 8.8, .05, 3); w.floor('Platform', 4 + ways.KERB, pave=0, top='Plank').round(128.2, -78, 8.8, .04, 7); w.floor('Claim', ways.KERB, pave=0, top='Yard').round(24, -139.4, 8.5, .05, 9)
    w.stairs('WestSteps', 'Main', 'WestEnd', [(-42, -130), (-76, -120)], 8.5, rests=(.5,)); w.stairs('StationSteps', 'Main', 'Station', [(56, -121), (86, -112)], 8.5, rests=(.5,)); w.stairs('ChapelSteps', 'Main', 'Chapel', [(4, -112), (4, -76)], 9, rests=(.33, .66)); w.stairs('BackSteps', 'Station', 'Chapel', [(94, -60), (62, -64), (24, -58)], 8, rests=(.33, .66))
    w.stairs('Trail', 'WestEnd', 'WestYard', [(-104, -50), (-112, -30), (-100, -12), (-96, 12)], 7.5, rests=(.2, .4, .6, .8), top='Path')
    w.stairs('WestDrop', 'WestYard', 'Pit', [(-88, 58), (-24, 66)], 9, rests=(.25, .5, .75), top='Deck'); w.stairs('EastDrop', 'EastYard', 'Pit', [(88, 58), (24, 66)], 9, rests=(.25, .5, .75), top='Deck')
    w.bridge('Catwalk', 'WestEnd', 'Chapel', [(-96, -70), (-56, -68), (-20, -60)], 3.0, ys=[-3.8, 5, 12.2], look='timber'); w.bridge('Gangway', 'WestYard', 'EastYard', [(-86, 20), (-44, 14), (0, 12), (44, 14), (86, 20)], 4.0, ys=[6.2, 9.4, 10.6, 9.4, 6.2], look='iron')
    H = [(math.sin(k * math.tau / 8), math.cos(k * math.tau / 8)) for k in range(8)]
    w.beat(1, 'Main', (0, .25, .97)); w.beat(2, 'WestEnd', (0, .04, .96)); w.beat(3, 'Station', (0, .04, .96)); w.beat(4, 'Chapel', [(4 + 12.6 * a, -57 + 12.6 * b) for a, b in H], True)
    w.sheer |= {'WestYard', 'EastYard', 'Pit'}; w.lonely.append(Polygon([(-150, -10), (150, -10), (150, 190), (-150, 190)]))
    w.beat(6, 'WestYard', [(-96, 19), (-96, 61)]); w.beat(7, 'EastYard', [(96, 19), (96, 61)]); w.beat(5, 'Pit', [(PIT[0] + 11 * a, PIT[1] - 3 + 11 * b) for a, b in H], True); w.inner = {5, 6, 7}
    w.hill(Polygon([(-150, -6), (150, -6), (150, 150), (-150, 150)]), 16, near=.35); w.hill(Polygon([(-80, -2), (80, -2), (72, 36), (60, 104), (30, 122), (-30, 122), (-60, 104), (-72, 36)]), 6, near=.35)
    w.hill(Polygon([(-34, 92), (34, 92), (40, 150), (-40, 150)]), 16, near=.35); w.hill(Polygon([(-17, 100), (17, 100), (17, 124), (-17, 124)]), 2.4, near=.3);          # (a ledge for the Heron to stand on)
    w.nohouse(Polygon([(-130, -12), (130, -12), (130, 130), (-130, 130)])); w.nohouse(blob(4, -26, 16)); w.nohouse(blob(-112, -30, 15))
    return w


WALLS, ROOFS, PAINTS = ('BoardA', 'BoardB', 'BoardC'), ('RoofA', 'RoofB'), ('#4a7a80', '#7a5a78', '#8a6a4a', '#5a6a8a')


def look(L):
    T.surfaces(L, road=('Hub/RoadDust', '#b0a0a8', 3.2), walk=('Hub/Decking', '#a89ca0', 2.4), wall=('Terrain/StoneWall', '#8c8494', 2.6), rock=('Terrain/MountainRock', '#8a7c8c', 6.0), lawn=('Terrain/Dirt', '#8c8088', 3.6), yard=('Terrain/Dirt', '#7c7078', 3.0), trim=('Street/Timber', '#a89ca4', 1.8), wood=('Street/Timber', '#8a7c80', 1.4), court=('Terrain/Cobble', '#9c92a0', 2.4), path=('Terrain/Dirt', '#a4949c', 2.4), Deck=('Terrain/DeckPlate', '#9a969e', 2.8), Glass=('Hub/HexGrate', '#b09c90', 2.0))
    for n, c in zip(WALLS, ('#c0b8bc', '#a8b0b4', '#b4a498')):
        L.tile(n, 'Street/Clapboard', c, 2.6)
    for n, c in zip(ROOFS, ('#706880', '#807478')):
        L.tile(n, 'Street/Shingles', c, 2.4)
    L.tile('Armour', 'Hub/Rivet', '#a89c98', 2.4); L.tile('Ore', 'Hub/VeinRock', '#a898a0', 5.0); L.tile('DarkStone', 'Terrain/StoneWall', '#5c5468', 2.4); L.wear(Plate='Armour', Dark='DarkStone', Slate='RoofA', Rock2='WRock', Rock3='WWall', Cloth='Rugs'); L.look.update(Glow='#7affe0*1.0', Fabric='#4a7a80', Heart='#ffb850*1.5', Lamp='#ffb060*1.2', Flood='#fff0d0*1.4', Cloth='#a02c28', Leaf='#7c8c84', Tuft='#96a094', Petal='#b0a0b8', Hedge='#6c7c74')
    T.daylight(L, '252,16', '#ffb0a0*0.72', '#54508c', '#c87c90', '#54485c', bounce='#8a5a88*0.30', fill='60,40', filllight='#7ab8c8*0.36')


GHOST, LAMP, FIRE, RED = '#7affe0*1.1', '#ffc070*1.0', '#ff7a30*1.3', '#a02c28'
FORT = dict(Glow=FIRE, Lamp='#ffb060*1.3', Flood='#fff0d0*1.5', Cloth=RED, Heart='#ffb850*1.5')
FRONT = [('Street/Barrel', dict(often=2)), 'Street/Crate0', 'Street/Crate1', ('Archrock/PlankBench', dict(often=2)), ('Archrock/RockChair', dict(often=1.5)), 'Street/WagonWheel', 'Street/Sacks1', 'Street/BarrelRain', 'Room/Keg', 'Street/Rubble0', ('Street/Candles0', dict(Flame=GHOST)), ('Archrock/Telegraph', dict(often=.4)), 'Archrock/Safe']
KERB = [('Sight/HitchRail', dict(often=2, sc=.8)), 'Street/Barrel', ('Sight/Trough', dict(sc=.8)), 'Street/WagonWheel', ('Archrock/Scrub0', dict(solid=None))]
RAIL = [('Archrock/Scrub0', dict(solid=None, often=2)), ('Archrock/Scrub3', dict(solid=None, often=1.5)), ('Archrock/Fence', dict(often=1.5)), 'Street/WagonWheel', 'Street/Barrel', 'Street/Rubble0', ('Street/Headstone0', dict(often=.6)), 'Street/Crate0', 'Street/Rubble1']
LOT = [('Archrock/Scrub1', dict(any=True, solid=None, often=1.5)), ('Archrock/Scrub2', dict(any=True, solid=None)), 'Street/WagonWheel', 'Street/Cart', 'Street/Barrel', 'Street/Rubble0', 'Street/Rubble1', ('Keep/Deadwood0', dict(sc=.7, any=True)), 'Street/Woodpile', ('Archrock/WashLine', dict(often=.5))]
GRAVES = [('Street/Headstone0', dict(often=3)), ('Street/Headstone1', dict(often=3)), ('Sight/GraveMound', dict(often=2)), ('Archrock/Fence', {}), ('Archrock/Scrub0', dict(solid=None)), ('Street/Candles1', dict(Flame=GHOST)), ('Street/Candles0', dict(Flame=GHOST)), ('Archrock/Scrub3', dict(solid=None))]
STORES = [('Fort/Stores%d' % i, dict(FORT)) for i in range(6)] + ['Street/Barrel', 'Sight/BlastBarrel', 'Street/Crate1', ('Street/Gears0', {}), ('Fort/Waystone', dict(FORT, often=.6))]
PLATES = [('Fort/Plate%d' % i, dict(FORT, lit=i in (2, 6, 9))) for i in range(10)]; COMBS = [('Fort/Comb0', dict(often=3)), ('Fort/Comb1', dict(often=3)), ('Fort/Comb2', dict(FORT)), ('Fort/Comb3', dict(FORT))]
AIR = [('Starfall/Firefly', 'Twinkle', dict(sc=(.9, 1.8), high=(1.0, 8), Glow='#7affe0*1.4')), ('Starfall/Moth2', 'Flutter', dict(sc=(1.0, 2.0), Glow=GHOST)), ('Room/FloatCandle', 'Float', dict(sc=(1.0, 1.8), high=(6.6, 11), Flame='#9affea*1.3')), ('Street/BeadLantern', 'Drift', dict(sc=(1.6, 2.6), Globe=GHOST, high=(9, 20)))]
STOCK = {'Loco': ('Sight/Locomotive', 9.2, 1.12, dict(Glow=GHOST, Paint='#4a5a6a', Trim='#8a9a90')), 'Coach': ('Ways/Coach0', None, 1.0, dict(Glow=GHOST, Paint='#4a5a70')), 'Mail': ('Ways/Coach1', None, 1.0, dict(Glow=GHOST, Paint='#6a4a58')), 'Cattle': ('Sight/CattleCar', 7.4, 1.12, {}), 'Coal': ('Pit/Cart1', 3.6, 1.35, {}),
         'War': ('Fort/Engine', None, .9, dict(FORT)), 'Works': ('Fort/Car0', None, .9, dict(FORT)), 'Stores': ('Fort/Car1', None, .95, {}), 'Gun': ('Fort/Car2', None, .95, dict(FORT))}


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors; w.walked |= {'Sight/Track'}
    w.person('H', -27.0, -146.4, 285); w.person('P', 15.4, -34.4, 200); w.person('M', -20.4, -66.0, 80); w.person('O', 116.6, -66.0, 270); w.thing('K', (-116.6, -76, 100), (91.6, -57.0, 90), (22.0, -130.4, 0)); w.thing('X', (-103.5, -46.4, 0)); w.thing('V', (-15.6, 90.0, 150)); w.thing('Z', (0, 94.6, 180))
    w.cache((131.0, -81.0, 300), (-28.2, -33.6, 130), (-98.6, 86.6, 160)); w.dig(26.0, -143.6, 340); w.L.mark('innerstart', (-96, 6, 12.5), 0); w.L.mark('exit', (-108.4, 6 + ways.KERB, 7.2), 45); w.L.mark('exit', (23.0, -8 + ways.KERB, 87.0), 230); w.L.mark('secret', (98.0, 4 + ways.KERB, -27.4), 180); w.find_spots(); w.pave(11, runner=None)

    def pieces(w, d):
        L.group = 'Yards'; L.put('Ways/GhostChapel', (4, 12, -26.4), 180, 1.0, solid=True, Glow=GHOST); w.walked.add('Ways/GhostChapel'); L.lamp((4, 17, -37), '#7affe0', 18, 1.8); L.lamp((4, 28, -28.6), '#7affe0', 26, 1.5); d.hold((4, -32), 6.5)
        T.plating(w, F['WestYard'], PLATES, COMBS, lamp=('#ff9a50', 13, 1.4), seed=3); T.plating(w, F['EastYard'], PLATES, COMBS, lamp=('#ff9a50', 13, 1.4), seed=4); T.plating(w, F['Pit'], PLATES, (), lamp=('#ff8040', 14, 1.5), seed=5, skip=lambda x, z: z > 92 and abs(x) < 19)
        L.group = 'Yards'; L.put('Fort/Heartrock', (0, -8, 106.8), 180, (1.24, 1.13, 1.0), solid=True, Rock='Ore', Heart='#ffb850*1.6'); L.put('Fort/Heron', (0, 2.4, 112.0), 180, 1.0, solid=True, **FORT); w.walked |= {'Fort/Heron', 'Fort/Heartrock', 'Fort/Gantry'}; L.lamp((0, 0, 97), '#ffb450', 30, 3.0); L.lamp((0, 26, 103), '#ff7030', 38, 2.0); d.hold((0, 100), 9); L.mark('sparks', (0, -3, 98), 0, r=3.0, colour='#ffb050')
        L.put('Fort/Gantry', (0, 11.5, 88), 0, (1.12, 1, 1), solid=None, **FORT)
        for q in (-1, 1):
            for x, z, t in ((66, 34, 30), (50, 100, 140), (70, 88, 90)):
                L.put('Fort/Tower' if x > 60 else 'Fort/Mast', (q * x, float(w.height(np.array([q * x]), np.array([z]))[0]), z), q * t, 1.0, solid=.8, **FORT); L.lamp((q * x, 20, z), '#ffd8a0', 26, 1.3)
            for z in (13.0, 67.0):
                L.put('Fort/Angle%d' % (z > 40), (q * 111.4, 6 + ways.KERB, z + (-4.4 if z < 40 else 4.4)), 0 if q > 0 else 90, 1.0, solid=None, **FORT) if False else None
        L.put('Fort/Lastspike', (17.6, -8 + ways.KERB, 88.6), 215, 1.0, solid=.8, **FORT); d.hold((17.6, 88.6), 3.4); L.put('Fort/Crane', (-24.6, -8 + ways.KERB, 82.0), 120, .9, solid=.6, **FORT); d.hold((-24.6, 82.0), 2.4)
        f = F['Station'].lines[0]; T.siding(w, d, STOCK, f, 4, 9.8, 1, 68, ('Loco', 'Coal', 'Coach', None, 'Coach', 'Mail', 'Cattle'))
        T.siding(w, d, STOCK, [(-105.4, 9.0), (-105.4, 71.0)], 6, 0, 1, 61, ('War', 'Gun', None, 'Works', 'Stores')); T.siding(w, d, STOCK, [(105.4, 71.0), (105.4, 9.0)], 6, 0, 1, 61, ('War', 'Stores', None, 'Gun', 'Works'))
        L.group = 'Yards'
        for m, x, z, t, sc, r, k in (('Archrock/WaterTower', 85.6, -84.4, 130, 1.05, 2.8, dict(Paint='#4a7a80', Glow=GHOST)), ('Archrock/WindPump', -116.2, -104, 60, 1.0, 1.8, {}), ('Sight/Stagecoach', -53.0, -141.4, 160, 1.0, 3.4, dict(Glow=GHOST))):
            f = w.floor_at(x, z); y = w.y(x, z) if f else float(w.height(np.array([x]), np.array([z]))[0]); L.put(m, (x, y, z), t, sc, solid=.6, **k); d.hold((x, z), r)
    S = dict(storeys=(0, 1), gap=.22, wide=(7.0, 9.2)); R = dict(storeys=(0, 1), gap=.42, lot=(5, 10))
    d = T.dress(w, 'Front', WALLS, ROOFS, PAINTS, FRONT, KERB, RAIL, LOT, (), courts=dict(Nook=(STORES, 1.8), Crypt=(GRAVES, 1.6), Platform=(['Archrock/StationBench', 'Sight/LuggageCart', 'Archrock/Luggage0', 'Archrock/Luggage1', 'Street/Barrel', 'Street/Crate0'], 1.8), Claim=(LOT, 1.9)), lamp='Archrock/LampCrook', over=dict(Main=S, WestEnd=R, Station=R, Chapel=None, WestYard=None, EastYard=None, Pit=None, Nook=None, Crypt=None, Platform=None, Claim=None), own=dict(WestYard=(FIRE, '#ff9a50'), EastYard=(FIRE, '#ff9a50'), Pit=(FIRE, '#ff8a40')), rail='split', wood=['Keep/Deadwood0', 'Archrock/Hoodoo0', 'Archrock/Hoodoo1', 'Archrock/Scrub1', 'Archrock/Scrub4', 'Street/Headstone0', 'Land/Saguaro0'], n_wood=150, glow=GHOST, light='#7ae8d0', glass='#7affe0*0.8', behind=dict(storeys=(0, 1), most=36, keep=.55), bits=['Archrock/WallThing3', 'Archrock/WallThing7'], flags=['Castle/Pennant'], hang=dict(climb=0, box=0, Paint=PAINTS), air=AIR, n_air=140, before=pieces, seed=29, share=.85, rise=((13.5, 5.0), (24.0, 11.0), (34.0, 18.0)))
    f = F['Chapel']; d.scatter(f.V, 12 + ways.KERB, GRAVES, 1.7, 44, group='Yards', edge=.05)
    for n in ('WestYard', 'EastYard', 'Pit'):
        d.scatter(F[n].V, F[n].y + ways.KERB, STORES, 3.2, 14, group='Yards', edge=.1)
    L.group = 'Air'
    for x, y, z, r, c in ((-10, .6, -124, 20, '#7ab8b0'), (-104, -3.4, -88, 20, '#7ab8b0'), (104, 4.6, -76, 18, '#7ab8b0'), (4, 12.6, -56, 20, '#8ac8c0'), (0, -7.4, 66, 24, '#c88a6a')):
        L.mark('mist', (x, y, z), 0, r=r, colour=c)
    L.mark('fireflies', (4, 13.5, -56), 0, r=16); L.mark('sparks', (-105, 12, 16), 0, r=2, colour='#ff9a40'); L.mark('sparks', (105, 12, 64), 0, r=2, colour='#ff9a40'); w.close('desert', -30); return w
