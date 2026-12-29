"""Coyote Gulch (World 2, Lv 14-16): a canyon with its river stolen, and everybody who lived off it living on its shelves.

    the Ranch (0)          where the trail comes in: coyotes round the corral
    the Bandits' Den (3)   west, across the wash: Coyote Bandits
    the Creek Bed (-6)     dry, down the middle to the foot of the dam: cracked stones
    the Butte (5)          an island in the gulch, the water tower on it: Cactus Brutes. The Swing goes from it over the creek to the ruins
    the Adobe Ruins (11)   the west shelf: a town older than anybody
    Scorpion Flats (14)    the east shelf
    the Dam (17)           right across the top, water behind it, the sluices in its face; past it Old Mesquite's Grove (20)"""
from shapely.geometry import LineString, Point, Polygon

import numpy as np

import ways
import ways_town as T
from ways import blob


def plan():
    w = ways.Way('CoyoteGulch', 'Coyote Gulch', 2, W=260, H=316, sea=-20); w.tops = dict(country='Sand'); w.mouth(66, -146, 180, 0); G = dict(pave=3.2, top='Sand')
    w.floor('Ranch', 0, **G).round(66, -132, 12).road([(66, -130), (58, -104), (34, -90), (2, -86)], 19)
    w.floor('Den', 3, **G).round(-84, -62, 19.5, .05, 3)
    w.floor('Creek', -6, pave=2.8, top='Sand', road='Soil').road([(-10, -46), (-24, -18), (-16, 14), (-26, 44)], 19)
    w.floor('Butte', 5, **G).round(34, -26, 18.8, .04, 6)
    w.floor('Ruins', 11, pave=3.4, top='Sand').road([(-86, 4), (-94, 36), (-84, 70)], 19)
    w.floor('Flats', 14, **G).road([(92, -36), (98, 0), (88, 36), (70, 62)], 20)
    w.floor('Dam', 17, pave=3.0).road([(-52, 106), (-18, 114), (18, 114), (50, 104)], 12)
    w.floor('Grove', 20, **G).round(94, 112, 19.2, .05, 8)
    w.floor('Cave', -6 + ways.KERB, pave=0).round(-41.0, -2, 8.4, .04, 4); w.floor('Perch', 14 + ways.KERB, pave=0).round(119.6, 4, 8.6, .06, 5); w.floor('Claim', ways.KERB, pave=0).round(30.6, -111.4, 8.6, .05, 9)
    w.stairs('DenSteps', 'Ranch', 'Den', [(-6, -86), (-28, -90), (-52, -84), (-68, -74)], 8, rests=(.5,)); w.stairs('CreekSteps', 'Ranch', 'Creek', [(4, -78), (2, -66), (-6, -50)], 7.5, rests=(.5,)); w.stairs('ButteSteps', 'Ranch', 'Butte', [(36, -84), (40, -68), (37, -44)], 7.5, rests=(.5,)); w.stairs('FlatsSteps', 'Ranch', 'Flats', [(74, -124), (98, -114), (108, -92), (104, -66), (94, -44)], 8.5, rests=(.2, .4, .6, .8))
    w.stairs('RuinSteps', 'Den', 'Ruins', [(-90, -44), (-98, -30), (-96, -14), (-88, 0)], 7.5, rests=(.33, .66)); w.stairs('RuinUp', 'Ruins', 'Dam', [(-82, 76), (-74, 92), (-58, 102)], 7.5, rests=(.5,)); w.stairs('FlatsUp', 'Flats', 'Dam', [(66, 68), (62, 84), (52, 100)], 7.5, rests=(.5,)); w.stairs('GroveSteps', 'Dam', 'Grove', [(54, 104), (66, 108), (80, 110)], 7.5)
    w.bridge('Swing', 'Butte', 'Ruins', [(18, -20), (-10, -6), (-46, 10), (-80, 18)], 2.8, ys=[5.2, 6.4, 8.8, 11.2], hump=-1.6, look='rope', legs=False); w.bridge('Plank', 'Butte', 'Flats', [(50, -20), (62, -10), (72, 0), (86, 4)], 3.0, ys=[5.2, 8, 11, 14.2], look='timber')
    w.beat(1, 'Ranch', (0, .26, .97)); w.beat(7, 'Creek', (0, .03, .97)); w.beat(3, 'Ruins', (0, .04, .96)); w.beat(4, 'Flats', (0, .03, .97)); H6 = ((1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87)); w.beat(2, 'Den', [(-84 + 8.2 * a, -62 + 8.2 * b) for a, b in H6], True); w.beat(6, 'Butte', [(34 + 7.8 * a, -26 + 7.8 * b) for a, b in H6], True)
    lake = Polygon([(-120, 118), (-60, 113), (-18, 123), (18, 123), (52, 113), (66, 124), (70, 150), (50, 196), (-120, 196)]); w.hill(lake.buffer(5), 15.6); w.water(lake, 15.2, 1.05); w.nohouse(lake.buffer(4)); foot = Polygon([(-44, 58), (6, 54), (22, 66), (36, 92), (36, 112), (-40, 112), (-46, 84)]); w.hill(foot.buffer(1), -6); w.water(foot, -6.5, 1.0); w.nohouse(foot.buffer(6))
    w.nohouse(blob(0, -40, 3)); w.nohouse(blob(62, 24, 16)); w.hill(blob(56, 26, 14.5), 9.0)
    return w


WALLS, ROOFS, PAINTS = ('AdobeA', 'AdobeB', 'AdobeC'), ('ReedA', 'ReedB'), ('#3a8a92', '#c8503c', '#e0a030', '#6a5aa0')


def look(L):
    T.surfaces(L, road=('Hub/RoadDust', '#f0c8a0', 3.4), walk=('Terrain/DesertSand', '#f0d0a0', 3.0), wall=('Terrain/StoneWall', '#d8bca4', 2.6), rock=('Terrain/RedRock', '#f0b08c', 6.0), lawn=('Terrain/DesertSand', '#f0cc9c', 3.6), yard=('Terrain/DesertSand', '#d8ac84', 3.0), trim=('Hub/Strata', '#f0c8a0', 2.4), wood=('Street/Timber', '#c08c64', 1.4), court=('Hub/SunPave', '#f0d0a8', 2.6), path=('Hub/SunPave', '#f0cca0', 2.8), Inlay=('Hub/SunPave', '#ffe8c4', 2.4), Step=('Hub/Strata', '#f0c8a4', 2.2), Riser=('Terrain/RedRock', '#c08870', 2.0), Bed=('Hub/Mud', '#b88a68', 3.4), Sand=('Terrain/DesertSand', '#f4d4a4', 3.4), Soil=('Hub/Mud', '#d8b08c', 3.4), Plank=('Terrain/WoodPlanks', '#d0a478', 2.4))
    for n, c in zip(WALLS, ('#f0d0a8', '#e0b088', '#f0e0c8')):
        L.tile(n, 'Street/Adobe', c, 3.4)
    for n, c in zip(ROOFS, ('#d8b078', '#c89868')):
        L.tile(n, 'Hub/Reed', c, 2.0)
    L.look.update(Glow='#ffd070*1', Fabric='#3a8a92'); L.wear(Rock2='WTrim', Rock3='WWall', Cloth='Rugs'); L.tile('Water', 'Hub/Ripple', '#5ab8b0', 3.0, .15); L.say('waterdeep', '#14606a'); L.say('watershallow', '#4ab0a8')
    T.daylight(L, '248,40', '#ffe0b0*1.05', '#88b8dc', '#f4c498', '#b07c5c', bounce='#e8905c*0.30', fill='60,30', filllight='#a0b8e8*0.24')


GLOW = '#ffc860*1'
FRONT = [('Archrock/Sacks', {}), ('Street/Jar0', dict(Glow=GLOW)), ('Street/Jar1', dict(Glow=GLOW)), ('Street/Jar2', dict(Glow=GLOW)), 'Street/Basket0', 'Street/Basket2', 'Archrock/ClayOven', ('Archrock/PlankBench', dict(often=1.5)), 'Green/PotAgave', 'Green/PotCactus', 'Street/Sacks0', 'Street/Barrel', 'Street/Woodpile', ('Archrock/CushionPile0', {}), ('Archrock/SpiceWall', dict(often=.5)), 'Street/WagonWheel', ('Street/Pumpkins0', {})]
KERB = ['Green/BarrelCactus', 'Green/Agave', 'Green/PotCactus', 'Street/Jar1', ('Green/Boulder1', {}), ('Starfall/StoneStack', dict(often=.7))]
RAIL = ['Green/PricklyPear0', 'Green/BarrelCactus', 'Green/Agave', ('Green/Boulder0', {}), ('Archrock/Scrub0', dict(solid=None, often=1.5)), ('Archrock/Scrub3', dict(solid=None, often=1.5)), ('Archrock/GreatCactus0', dict(sc=.8)), ('Archrock/GreatCactus3', dict(sc=.7)), 'Street/Barrel', ('Room/LogSeat', {}), ('Green/Sage', dict(solid=None))]
LOT = [('Archrock/Scrub1', dict(any=True, solid=None)), ('Archrock/Scrub2', dict(any=True, solid=None)), ('Green/PricklyPear0', dict(any=True)), ('Green/Agave', dict(any=True)), ('Archrock/Ramada0', dict(often=.8, Glow=GLOW)), 'Archrock/ClayOven', 'Street/Jar0', 'Street/Rubble0', ('Archrock/WashLine', dict(often=.6)), 'Street/Pumpkins0', 'Street/HayLoad']
TREES = [('Land/Saguaro0', dict(any=True, solid=.3)), ('Land/Saguaro1', dict(any=True, solid=.3))]
RANCH = [('Street/Hay', dict(often=2)), ('Archrock/HayMound0', {}), 'Sight/Trough', ('Archrock/Fence', dict(often=2)), 'Street/HayLoad', 'Street/WagonWheel', 'Street/Cart', 'Street/Barrel', ('Archrock/ChuckWagon', dict(often=.5, Paint=PAINTS))]
CAMP = [('Archrock/Tent0', dict(often=2, Fabric=PAINTS)), ('Archrock/Tent1', dict(often=2, Fabric=PAINTS)), 'Street/Crate0', 'Street/Crate1', 'Street/Barrel', ('Archrock/StewPot', dict(Glow=GLOW)), ('Archrock/StoryFire', dict(Glow='#ff9a40*1.2')), 'Archrock/WantedWall1', 'Archrock/Luggage1', 'Room/LogSeat', 'Street/WagonWheel']
AIR = [('Archrock/SkyLamp', 'Drift', dict(sc=(1.4, 2.4), Paint=PAINTS, Fabric=PAINTS, Glow=GLOW, high=(11, 26))), ('Starfall/Firefly', 'Twinkle', dict(sc=(.8, 1.4), high=(1.2, 6))), ('Starfall/Moth0', 'Flutter', dict(sc=(1.0, 1.8), Paint=('#5ad0c0', '#ff9a6a', '#ffd070')))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors
    w.person('R', 78.2, -127, 285); w.person('P', 24.0, -8.0, 160); w.mark('stop', 53.6, -138.0, 65, room=2.0)
    w.thing('C', (-2.4, -41.6, 250), (-30.6, 2, 90), (-13.0, 42, 250)); w.thing('G', (-26, 104.0, 0), (0, 107.8, 0), (26, 104.4, 0)); w.thing('X', (-44, 107, 0)); w.thing('F', (-22, 38, 0)); w.cache((-44.4, -4.6, 60), (122.4, 6.0, 280)); w.dig(28.4, -113.6, 40); w.tower(98, 120.4, 208, 4.6, 10.4); w.find_spots(); w.pave(7)

    def pieces(w, d):
        L.group = 'Yards'; H = lambda x, z: float(w.height(np.array([x]), np.array([z]))[0])
        L.put('Ways/CoyoteRock', (56, 9.0, 26), 250, 1.15, solid=None, Glow='#ff9a40*1.2'); L.lamp((49, 26, 24), '#ff9a50', 26, 1.8); d.hold((56, 26), 13)
        for x in (-26, 0, 26):
            z = 100.6 if x else 102.2; L.put('Ways/DamWorks', (x, -5.0, z), 180, (1, 1, 1), solid=.8, Glow='#ff5030*1.2'); L.lamp((x, 10, z - 4), '#ff7040', 14, 1.2)
        c = (34, -26); L.put('Archrock/WaterTower', (c[0] + 11.4, 5 + ways.KERB, c[1] + 17.4), 215, 1.25, solid=.7, Paint='#3a8a92', Glow=GLOW); d.hold((c[0] + 11.4, c[1] + 17.4), 3.2)
        x, z = 86, -138; L.put('Archrock/WindPump', (x, H(x, z), z), 250, 1.2, solid=.5); d.hold((x, z), 2.0); x, z = -108, -44; L.put('Archrock/GreatBones', (x, H(x, z), z), 60, 1.1, solid=None, Glow=GLOW); d.hold((x, z), 7)
    for a, b, y0, y1, to in (((-15, 103), (-10.6, 104), 14.4, -6.4, (-12, 80)), ((11, 104), (15.4, 103.2), 14.4, -6.4, (12, 80))):
        w.fall(a, b, y0, y1, to, out=1.4)
    A = dict(storeys=(0, 2), gap=.16, wide=(7.0, 9.0)); R = dict(storeys=(0, 1), gap=.5, lot=(5, 10))
    d = T.dress(w, {'': 'Pueblo', 'Ranch': 'Front'}, dict(Pueblo=WALLS, Front=('AdobeC', 'AdobeA')), dict(Pueblo=ROOFS, Front=ROOFS), PAINTS, FRONT, KERB, RAIL, LOT, TREES, courts=dict(Cave=(LOT[:6] + RAIL[:4], 1.8), Perch=(RAIL, 1.7), Claim=(RANCH, 1.8)), lamp='Archrock/LampCrook', over=dict(Ranch=R, Ruins=A, Creek=None, Den=None, Butte=None, Flats=dict(storeys=(0, 0), gap=.7, lot=(9, 16)), Dam=None, Grove=None, Cave=None, Perch=None, Claim=None), rail='adobe', wood=['Land/Saguaro0', 'Land/Saguaro1', 'Archrock/Hoodoo0', 'Archrock/Hoodoo1', 'Archrock/Hoodoo2', 'Archrock/Scrub1', 'Archrock/Scrub4', 'Green/PricklyPear0', 'Green/BarrelCactus'], n_wood=250, glow=GLOW, light='#ffc070', behind=dict(storeys=(0, 1), most=40, keep=.6), bits=['Archrock/WallThing%d' % i for i in range(12)], hang=dict(climb=0, box=0), strings_=[('Archrock/PaperLights', dict(Paint=c, Glow=GLOW, Fabric=c)) for c in ('#c8503c', '#3a8a92', '#e0a030')], lit=('#ffd080', 13, .8), air=AIR, n_air=110, before=pieces, seed=8, share=.85, rise=((6.0, 2.6), (12.5, 7.0), (21.0, 13.0), (31.0, 20.0)))
    f = F['Den']; d.scatter(f.V, f.y + ways.KERB, CAMP, 2.0, 22, group='Yards', edge=.05); f = F['Ranch']; d.scatter(f.V.intersection(blob(66, -132, 17)), ways.KERB, RANCH, 1.8, 9, group='Yards', edge=.05); f = F['Grove']; d.scatter(f.V, f.y + ways.KERB, RAIL + LOT[:4], 1.8, 26, group='Yards', edge=.05)
    L.group = 'Air'; L.mark('mist', (-10, -5.6, 86), 0, r=16, colour='#d8f0f0'); L.mark('fireflies', (-20, -4, 10), 0, r=10); w.close('desert', -20); return w
