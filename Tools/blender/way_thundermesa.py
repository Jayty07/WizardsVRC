"""Thunder Mesa (World 2, Lv 20-22): four mesas and the sky between them, each one higher than the last, and lightning walking about on top.

    the Foot (0)              where the trail comes up: Skywatcher Orla's camp, Stormhawks
    the Lower Shelf (8)       west: Mesa Wardens
    the Middle Shelf (16)     the storm spire in its middle and a road right round it: Elder Basalt; Hail Devils
    the West Shelf (24), the East Shelf (26)   over the desert on either side
    the Summit (35)           the Heartstone gate, and the one who guards it
    the Nest, the Hollow      a hawk's pinnacle, and a cave mouth nobody can see from above
Between them carved stairs where the rock allowed, rope and planks where it didn't. The desert's 44 m down."""
import math

from shapely.geometry import Point, Polygon

import numpy as np

import ways
import ways_town as T
from ways import at, blob, length, polar, yaw


def plan():
    w = ways.Way('ThunderMesa', 'Thunder Mesa', 2, W=288, H=336, sea=-44, margin=9.5); w.tops = dict(country='Sand'); w.mouth(62, -156, 180, 0); G = dict(pave=3.4, top='Walk')
    w.floor('Foot', 0, **G).round(62, -140, 12.5).road([(62, -138), (50, -118), (18, -110), (-10, -112)], 20)
    w.floor('Lower', 8, **G).road([(-74, -104), (-96, -78), (-88, -48)], 20)
    w.floor('Middle', 16, **G).round(0, -36, 26.5, .015, 3).cut(Polygon([polar((0, -36), 6.6, a) for a in range(0, 360, 18)]))
    w.floor('West', 24, **G).road([(-92, 6), (-104, 36), (-90, 66)], 20)
    w.floor('East', 26, **G).road([(80, -66), (100, -36), (92, 0)], 20)
    w.floor('Summit', 35, **G).round(0, 88, 27.0, .02, 8).shape([(-9, 108), (9, 108), (9, 127), (-9, 127)])
    w.floor('Nest', 31 + ways.KERB, pave=0, top='Sand').round(116, 44, 8.8, .06, 5); w.floor('Hollow', 5 + ways.KERB, pave=0, top='Sand').round(40, -77, 8.8, .06, 4); w.floor('Claim', ways.KERB, pave=0, top='Sand').round(24.6, -132.8, 8.5, .05, 9)
    w.stairs('FootSteps', 'Foot', 'Lower', [(-20, -112), (-44, -116), (-68, -108)], 8.5, rests=(.33, .66)); w.stairs('WestSteps', 'Middle', 'West', [(-28, -26), (-54, -14), (-82, -2)], 8.5, rests=(.25, .5, .75)); w.stairs('SummitSteps', 'West', 'Summit', [(-84, 74), (-64, 90), (-30, 90)], 8.5, rests=(.25, .5, .75))
    w.stairs('HollowSteps', 'Foot', 'Hollow', [(34, -104), (39, -82)], 6, rests=(.5,))
    w.bridge('Span', 'Lower', 'Middle', [(-80, -56), (-52, -44), (-26, -38)], 4.6, ys=[8.2, 13.6, 16.2], look='stone'); w.bridge('Sway', 'Middle', 'East', [(24, -44), (48, -58), (72, -66)], 3.0, ys=[16.2, 20.2, 26.2], hump=-1.2, look='rope', legs=False)
    w.bridge('Shiver', 'East', 'Summit', [(86, 6), (60, 44), (26, 76)], 3.0, ys=[26.2, 29.0, 35.2], hump=-1.6, look='rope', legs=False); w.bridge('Feather', 'East', 'Nest', [(98, 8), (112, 36)], 2.6, ys=[26.2, 31.2], hump=-.5, look='rope', legs=False); w.bridge('Whisper', 'West', 'Middle', [(-84, 10), (-50, 8), (-14, -10)], 3.0, ys=[24.2, 21.0, 16.2], hump=-1.4, look='rope', legs=False)
    H = [(math.sin(k * math.tau / 12), math.cos(k * math.tau / 12)) for k in range(12)]
    w.beat(1, 'Foot', (0, .24, .97)); w.beat(2, 'Lower', (0, .04, .96)); w.beat(3, 'West', (0, .04, .96)); w.beat(4, 'East', (0, .04, .96)); w.beat(6, 'Middle', [(16.4 * a, -36 + 16.4 * b) for a, b in H], True)
    for x, z, r, y, s in ((-44, -72, 7.5, 2, 1), (46, 6, 8, 20, 2), (-46, 40, 9, 16, 3), (54, 104, 9, 24, 4), (-118, -30, 8, 12, 5), (122, -84, 10, 6, 6), (-52, 128, 9, 28, 7), (96, 96, 11, 14, 8), (-124, 104, 10, 18, 9), (14, 30, 6, 10, 10)):
        w.pads.append((blob(x, z, r, .10, s), y))          # (pinnacles nobody lives on)
    return w


WALLS, ROOFS, PAINTS = ('AdobeA', 'AdobeB'), ('ReedA', 'ReedB'), ('#4a78b0', '#c86a4a', '#e0b050', '#6a5aa0')


def look(L):
    T.surfaces(L, road=('Terrain/Flagstone', '#d8b4a0', 3.4), walk=('Hub/SunPave', '#e8c4ac', 2.6), wall=('Terrain/StoneWall', '#c8a494', 2.6), rock=('Terrain/RedRock', '#dcb0a4', 7.0), lawn=('Terrain/DesertSand', '#d8b498', 3.6), yard=('Terrain/DesertSand', '#c89c84', 3.0), trim=('Hub/Strata', '#e0bca4', 2.4), wood=('Street/Timber', '#a88468', 1.4), court=('Hub/SunPave', '#d8b49c', 2.6), path=('Hub/RoadDust', '#e0b8a4', 3.0))
    for n, c in zip(WALLS, ('#f0ccb0', '#dca890')):
        L.tile(n, 'Street/Adobe', c, 3.4)
    for n, c in zip(ROOFS, ('#c8a47c', '#b08868')):
        L.tile(n, 'Hub/Reed', c, 2.0)
    L.look.update(Glow='#8adcff*1.2', Fabric='#4a78b0', Heart='#ffb850*1.4'); L.wear(Rock2='WTrim', Rock3='WWall', Cloth='Rugs')
    T.daylight(L, '214,34', '#d8d4f0*0.95', '#5c6488', '#a49aa8', '#7c5c54', bounce='#a87468*0.30', fill='40,30', filllight='#8ab0f0*0.34')


GLOW, LAMP = '#8adcff*1.2', '#ffc868*1.1'
CAMP = [('Archrock/Tent0', dict(often=2, Fabric=PAINTS)), ('Archrock/Tent1', dict(often=1.5, Fabric=PAINTS)), 'Street/Crate0', 'Street/Barrel', ('Archrock/StewPot', dict(Glow='#ff9a40*1.2')), 'Room/LogSeat', 'Archrock/Luggage1', 'Street/Woodpile', ('Street/Jar1', dict(Glow=LAMP)), 'Archrock/PlankBench', 'Green/PotCactus']
FRONT = ['Street/Barrel', ('Street/Jar0', dict(Glow=LAMP)), ('Street/Jar2', dict(Glow=LAMP)), 'Street/Basket0', 'Green/PotAgave', 'Street/Sacks0', ('Archrock/PlankBench', dict(often=1.5)), 'Archrock/ClayOven', 'Street/Woodpile']
KERB = ['Green/BarrelCactus', 'Green/Agave', ('Starfall/StoneStack', dict(often=2.5)), ('Green/Boulder1', {}), ('Castle/Crystal1', dict(often=.8, Crystal=GLOW)), 'Green/PotCactus']
RAIL = [('Green/Boulder0', dict(often=1.5)), ('Green/Boulder1', dict(often=1.5)), ('Archrock/Scrub0', dict(solid=None, often=1.5)), ('Archrock/Scrub3', dict(solid=None)), 'Green/BarrelCactus', 'Green/Agave', ('Starfall/StoneStack', dict(often=2)), ('Green/Crystals0', dict(often=.8, Crystal=GLOW)), ('Green/Crystals1', dict(often=.8, Crystal=GLOW)), ('Archrock/GreatCactus0', dict(sc=.8)), ('Green/Sage', dict(solid=None))]
STONES = [('Sight/StandingStone0', dict(often=1.5)), 'Sight/StandingStone1', ('Green/Boulder0', {}), ('Green/Boulder1', {}), ('Starfall/StoneStack', dict(often=2)), ('Green/Crystals0', dict(Crystal=GLOW)), ('Archrock/Scrub0', dict(solid=None, often=1.5)), ('Archrock/Scrub3', dict(solid=None)), 'Green/Agave', ('Castle/Crystal1', dict(Crystal=GLOW))]
AIR = [('Starfall/Firefly', 'Twinkle', dict(sc=(.9, 1.8), high=(1.2, 9), Glow='#a0e4ff*1.4')), ('Starfall/Moth0', 'Flutter', dict(sc=(1.0, 1.8), Paint=('#8ad0ff', '#c8a0ff', '#ffffff'))), ('Archrock/SkyLamp', 'Drift', dict(sc=(1.3, 2.2), Paint=PAINTS, Fabric=PAINTS, Glow=LAMP, high=(12, 28)))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors
    w.person('O', 73.4, -132.0, 285); w.person('B', 13.0, -11.0, 200); w.mark('stop', 49.0, -147.0, 60, room=2.0); w.thing('W', (-107.8, -76, 90), (-117.2, 38, 90), (113.4, -36, 270)); w.thing('X', (-18.6, 100.6, 0)); w.cache((119.6, 47.6, 215), (42.6, -73.4, 215)); w.dig(26.0, -135.4, 340)
    w.tower(0, 118.4, 180, 4.6, 24.0); w.find_spots(); w.pave(10, runner=None)

    def pieces(w, d):
        L.group = 'Yards'; H = lambda x, z: float(w.height(np.array([x]), np.array([z]))[0])
        L.put('Ways/StormSpire', (0, 16, -36), 0, 1.0, solid=True, Glow='#8adcff*1.6'); L.lamp((0, 38, -36), '#9ae0ff', 46, 2.4); L.lamp((0, 19, -42), '#8ad4ff', 16, 1.6); d.hold((0, -36), 6.6)
        g = (-23.6, 107.6); L.put('Ways/HeartstoneGate', (g[0] - 2.0, 35, g[1] + 2.0), 135, .92, solid=True, Glow='#8adcff*1.3', Heart='#ffb850*1.5'); w.walked.add('Ways/HeartstoneGate'); L.lamp((-19, 40, 103), '#ffb450', 22, 2.2); d.hold((-20, 104), 9)
        for m, x, z, t, y, sc in ((0, -40.6, 101.4, 200, None, 1.0), (0, 16.0, 118.0, 180, 35.2, .92), (1, -106.6, -30.4, 30, None, 1.0), (1, 118.6, -8, 250, None, 1.0), (0, 26.4, -12.8, 210, None, .9), (0, -61.6, 80.0, 150, None, 1.0)):
            y = H(x, z) if y is None else y; f = w.floor_at(x, z)
            if y > -30:
                L.put('Ways/StoneWarden%d' % m, (x, y, z), t, sc, solid=.8, Glow='#8adcff*1.4'); d.hold((x, z), 5.0)
        for x, z in ((56.4, -104.6), (100.6, 13.6), (-104.4, 78.4)):          # Orla's rods
            y = H(x, z)
            if y > -30:
                L.put('Fort/Mast', (x, y, z), 0, 1.0, solid=.5, Flood='#8adcff*1.3', Lamp='#8adcff*1.3'); d.hold((x, z), 1.8); L.mark('sparks', (x, y + 12, z), 0, r=1.6, colour='#a0e8ff')
    B = dict(storeys=(0, 1), gap=.5, lot=(5, 10), wide=(6.6, 8.6), deep=7.6)
    d = T.dress(w, 'Pueblo', WALLS, ROOFS, PAINTS, FRONT, KERB, RAIL, (), (), courts=dict(Nest=(RAIL[:9], 1.6), Hollow=(STONES + CAMP[2:6], 1.7), Claim=(CAMP, 1.9)), lamp='Archrock/LampCrook', every=19.0, over=dict(Foot=B, Lower=None, Middle=None, West=None, East=None, Summit=None, Nest=None, Hollow=None, Claim=None), rail='adobe', near=False, wood=['Archrock/Hoodoo0', 'Archrock/Hoodoo1', 'Archrock/Hoodoo2', 'Green/PricklyPear0', 'Archrock/Scrub1', 'Archrock/Scrub4', ('Sight/StandingStone0', dict(sc=1.4)), 'Land/Saguaro0'], n_wood=120, glow=LAMP, light='#ffc070', bits=['Archrock/WallThing3', 'Archrock/WallThing7'], flags=['Castle/Pennant'], hang=dict(climb=0, box=0, Paint=PAINTS), air=AIR, n_air=110, before=pieces, seed=23, share=.9)
    f = F['Foot']; d.scatter(f.V.intersection(blob(62, -140, 17)), ways.KERB, CAMP, 1.8, 12, group='Yards', edge=.05)
    for n in ('Middle', 'Summit'):
        d.scatter(F[n].V, F[n].y + ways.KERB, STONES, 2.4, 24, group='Yards', edge=.05)
    for n in ('Lower', 'West', 'East'):
        d.scatter(F[n].V, F[n].y + ways.KERB, STONES, 3.6, 10, group='Yards', edge=.05)
    L.group = 'Air'
    for x, y, z in ((0, 40, -36), (-25, 46, 109)):
        L.mark('sparks', (x, y, z), 0, r=3.0, colour='#a0e8ff')
    L.mark('mist', (0, -8, 0), 0, r=40, colour='#a8b4d8'); L.mark('mist', (-60, 4, 20), 0, r=30, colour='#a8b4d8'); L.mark('mist', (60, 6, 30), 0, r=30, colour='#a8b4d8'); w.close('desert', -44); return w
