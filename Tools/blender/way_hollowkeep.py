"""The Hollow Keep (World 1, Lv 11-13, a dungeon): Morvane's castle on its crag, straight up it from the watch's camp to the throne.

    the Crag Court (0)     where the party arrives: Captain Vale and her tents. A bridge goes over the cleft to the gate
    the Bailey (5)         right and left behind the gate, round the front of the keep: Hollowed Knights, east and west
    the Lantern Hall (13)  up the King's Stair: a hall with its roof fallen in, its lanterns still burning
    the Chapel (13)        west of it, by its own stair from the Bailey, or along the Rampart (17) over the west wall
    the Throne Hall (22)   the top of the crag: Morvane, and the way out"""
from shapely.geometry import LineString, Point, Polygon

import ways
import ways_town as T
from ways import arc, blob, polar


def plan():
    w = ways.Way('HollowKeep', 'The Hollow Keep', 1, W=256, H=312, sea=-30, margin=15); w.tops = dict(country='Yard'); w.mouth(0, -146, 180, 0)
    w.floor('Court', 0, pave=3.0).round(0, -127, 17.5, .04, 2)
    w.floor('Bailey', 5).road([(-96, -10), (-90, -40), (-62, -62), (-24, -70), (24, -70), (62, -62), (90, -40), (96, -10)], 20)
    w.floor('Hall', 13).road([(-34, 26), (0, 26), (34, 24), (66, 24)], 21)
    w.floor('Chapel', 13).round(-88, 62, 19.5, .02, 3)
    w.floor('Throne', 22, pave=3.4).road([(0, 92), (0, 116)], 40)
    w.floor('Rampart', 17.5, pave=0, body='deck', top='Court').round(-50, -36, 5.4)
    w.floor('Postern', 13 + ways.KERB, pave=0).round(94, 40, 9.0, .05, 6)
    w.bridge('Drawbridge', 'Court', 'Bailey', [(0, -112), (0, -98), (0, -78)], 9.0, ys=[0.1, 3.4, 5.1], look='stone')
    w.stairs('KingsStair', 'Bailey', 'Hall', [(0, -62), (0, 18)], 11, rests=(.25, .5, .75)); w.stairs('ChapelStair', 'Bailey', 'Chapel', [(-97, -4), (-100, 14), (-92, 44)], 8, rests=(.33, .66)); w.stairs('PosternStair', 'Bailey', 'Postern', [(97, -4), (102, 12), (97, 32)], 7, rests=(.33, .66))
    w.stairs('Cloister', 'Hall', 'Chapel', [(-42, 26), (-56, 34), (-72, 52)], 7, kind='ramp', top='Walk'); w.stairs('ThroneStair', 'Hall', 'Throne', [(0, 36), (0, 74)], 12, rests=(.33, .66)); w.stairs('Gallery', 'Hall', 'Postern', [(72, 26), (88, 36)], 7, kind='ramp', top='Walk')
    w.bridge('RampartN', 'Chapel', 'Rampart', [(-78, 48), (-66, 20), (-54, -10), (-50, -34)], 3.6, ys=[13.2, 16.5, 18, 17.5], look='stone'); w.bridge('RampartS', 'Rampart', 'Bailey', [(-48, -40), (-34, -43), (-19, -44), (-14, -56)], 3.2, ys=[17.5, 13.5, 9, 5.2], look='stone', legs=True)
    w.beat(1, 'Bailey', (0, .03, .40)); w.beat(2, 'Bailey', (0, .60, .97)); w.beat(3, 'Hall', (0, .02, .98)); w.beat(4, 'Chapel', [(-88 + 8.6 * a, 62 + 8.6 * b) for a, b in ((1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.87), (.5, -.87))], True); w.beat(5, 'Throne', [(-6, 104), (6, 104), (6, 112), (-6, 112)], True); w.nohouse(Point(0, 145).buffer(6))
    w.view(Polygon([(-60, -104), (60, -104), (60, -88), (-60, -88)])); w.view(Polygon([(-200, -104), (-60, -104), (-60, -80), (-104, -56), (-200, -40)])); w.view(Polygon([(200, -104), (60, -104), (60, -80), (104, -56), (200, -40)]))
    return w


def look(L):
    T.surfaces(L, road=('Terrain/Flagstone', '#a4a0b0', 3.0), walk=('Terrain/Flagstone', '#c0bcc8', 2.2), wall=('Terrain/StoneWall', '#98949f', 2.6), rock=('Terrain/MountainRock', '#8c8898', 6.0), lawn=('Terrain/MountainRock', '#787484', 5.0), yard=('Terrain/Dirt', '#7c7680', 3.4), trim=('Hub/CastleStone', '#ccc6d6', 2.8), wood=('Street/Timber', '#7a6a70', 1.4), court=('Terrain/Cobble', '#a8a4b4', 2.4), path=('Hub/Damask', '#a878d0', 2.4), Inlay=('Hub/CastleStone', '#d8ccf0', 2.4))
    L.tile('KeepStone', 'Terrain/StoneWall', '#aaa6b4', 2.8); L.tile('KeepDark', 'Terrain/StoneWall', '#6c667c', 2.4); L.tile('KeepSlate', 'Street/Shingles', '#605a80', 2.2); L.wear(Stone='KeepStone', Dark='KeepDark', Slate='KeepSlate'); L.look.update(Cloth='#6a2ca0', Glow='#a080ff*1.2', Pane='#8a70e0*0.8')
    T.daylight(L, '248,14', '#ffc8b0*0.62', '#5c6490', '#9880a8', '#3c3a50', bounce='#5a4c9a*0.26', fill='70,45', filllight='#7090c0*0.40')


GLOW, WARM = '#a080ff*1.2', '#ffb060*1.2'; WEAR = dict(Stone='KeepStone', Dark='KeepDark', Slate='KeepSlate', Glow=GLOW, Pane='#8a70e0*0.8', Cloth='#6a2ca0', light='#9478ff')
KERB = [('Keep/Brazier1', dict(Glow=GLOW, often=2)), ('Keep/Pinnacle1', dict(sc=.55)), ('Keep/Brazier0', dict(Glow=GLOW, sc=.8))]
RAIL = [('Keep/Rubble0', {}), ('Keep/Rubble1', {}), ('Keep/Brazier1', dict(Glow=GLOW)), ('Street/Crate0', {}), ('Street/Barrel', {}), ('Keep/Armour1', dict(Glow=GLOW))]
RUIN = [('Keep/Rubble0', dict(any=True, often=2)), ('Keep/Rubble1', dict(any=True, often=2)), ('Keep/Rubble2', dict(any=True)), ('Keep/Tomb', dict(sc=.8, Glow=GLOW)), ('Keep/Brazier1', dict(Glow=GLOW)), ('Keep/Pinnacle1', dict(any=True, sc=.8)), ('Street/Headstone0', dict(any=True)), ('Street/Headstone1', dict(any=True))]
CAMP = [('Keep/Camp0', dict(often=2, Cloth=('#3a6aa0', '#a8423c'), Glow=WARM)), ('Keep/Camp1', dict(often=2, Cloth=('#3a6aa0', '#a8423c'), Glow=WARM)), 'Street/Barrel', 'Street/Crate0', 'Street/Crate1', 'Street/Sacks0', 'Street/Woodpile', ('Keep/Brazier1', dict(Glow=WARM)), 'Street/HayLoad', 'Castle/TrainingDummy', 'Room/LogSeat', ('Keep/Wagon', dict(Cloth='#3a6aa0'))]
AIR = [('Starfall/Firefly', 'Twinkle', dict(sc=(1, 1.8), high=(1.0, 8.0), Glow='#a080ff*1.3')), ('Starfall/Moth2', 'Flutter', dict(sc=(1.2, 2.2), Glow='#a080ff*1')), ('Street/BeadLantern', 'Drift', dict(sc=(1.8, 3.0), Globe='#a080ff*1.2', high=(9, 22))), ('Room/FloatCandle', 'Float', dict(sc=(1.2, 2.2), high=(7.2, 11), Flame='#b890ff*1.3'))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors
    w.person('R', -8, -115.5, 180); w.thing('L', (-32, 39.2, 180), (62, 36.8, 180), (-103.6, 70, 110)); w.thing('X', (0, 82, 0)); w.cache((98.6, 44.6, 225)); w.L.mark('exit', (-21.2, 22 + ways.KERB, 122), 90); w.find_spots(); w.pave(5, width=4.2)

    def pieces(w, d):
        L.group = 'Yards'; put = lambda m, x, y, z, t, sc=1.0, **k: L.put(m, (x, y, z), t, sc, **{a: v for a, v in {**WEAR, **k}.items() if a != 'light' and (a in T.fill.slots(m) or '@' + a in T.fill.slots(m))})
        put('Keep/Apse', 0, 22 + ways.KERB, 143.4, 180); L.lamp((0, 30, 137), '#a080ff', 24, 2.6); d.hold((0, 134), 4.0)
        for q in (-1, 1):
            for z in (84, 100, 116, 130):                   # the throne hall's pillars, and what they still hold up
                put('Keep/Pillar%d' % (0 if (z + q) % 3 else 1), q * 21.4, 22 + ways.KERB, z, 90 * q, solid=.35); d.hold((q * 21.4, z), 1.6)
            put('Keep/Colossus%d' % (0 if q < 0 else 1), q * 44, 5, -88 + 6, 200 if q < 0 else 160, 1.0) if False else None
            put('Keep/Turret0', q * 9.6, 5, -82.5, 0); put('Keep/TurretRise', q * 9.6, 17, -82.5, 0); put('Keep/TurretRise', q * 9.6, 20, -82.5, 90); put('Keep/TurretHead0', q * 9.6, 23, -82.5, 30 * q); L.box((q * 9.6, 11, -82.5), (5.0, 12, 5.0), yaw=45, name='Tower')
        put('Keep/Span0', 0, 5.2, -82.4, 0, (1.2, 1, 1)); L.lamp((0, 13, -84), '#a080ff', 16, 1.6)
        for x, z, y, t in ((-108, 96, 13, 150), (108, 74, 13, 210)):
            put('Keep/Deadwood0', x, y, z, t)
    C = dict(storeys=(1, 1), gap=.06, wide=(7.4, 8.8), deep=6.4)
    d = T.dress(w, 'Grim', ('KeepStone',), ('KeepSlate',), ('#6a2ca0',), (), KERB, RAIL, (), courts=dict(Postern=(RUIN, 1.9), Rampart=(RUIN[4:6], 2.4)), lamp='Land/LampGrim', over=dict(Court=None, Bailey=C, Hall=C, Chapel=C, Throne=C, Postern=C), own=dict(Court=(WARM, '#ffb060')), rail='merlon', under='pier', near=False, glow=GLOW, light='#a088ff', walls_=False, air=AIR, n_air=170, before=pieces, seed=6, rise=((40.0, 1.0),), build=lambda w: T.bays(w, (0, 2), .26, WEAR, warm=('Court',), seed=6))
    f = F['Court']; d.scatter(f.R.difference(blob(0, -127, 9.6)).difference(LineString([(0, -146), (0, -108)]).buffer(4.5)), 0, CAMP, 2.0, 18, group='Yards', edge=.3)
    T.ribs(w, F['Hall'].lines[0], 27.4, 14.5, 5.0, .4, 2, 13 + ways.KERB, skip=((0, 26, 9),), **{k: v for k, v in WEAR.items() if k != 'light'})
    for q in ((-88, 62),):
        for a in range(0, 360, 45):                         # the chapel: a ring of pillars, one or two down
            p = polar(q, 21.2, a + 22.5); m = 'Keep/Pillar%d' % (0 if a % 135 else 1)
            if w.floor_at(*p) is F['Chapel'] and not d.no.contains(Point(p)) and d.free(p, 1.0):
                L.group = 'Yards'; L.put(m, (p[0], 13 + ways.KERB, p[1]), a, solid=.35, Stone='KeepStone', Dark='KeepDark', **({'Glow': GLOW} if 'Glow' in T.fill.slots(m) else {})); d.hold(p, 1.4)
    L.group = 'Air'
    for x, y, z, r in ((0, 1, -100, 14), (-70, 6, -56, 14), (70, 6, -56, 14), (10, 14, 26, 14), (-88, 14, 62, 12), (0, 23, 106, 14)):
        L.mark('mist', (x, y, z), 0, r=r, colour='#6a5aa0'); L.mark('fireflies', (x, y + 1.5, z), 0, r=r * .8)
    w.close(); return w
