"""The Glimmer Mile (World 3, Lv 30-31, west of Bigdig): the only street in the world that's never been dark. It goes up in broad terraces, and every one's brighter than the last.

    the Lights (0)            in under the arch: Neon Wisps. Tixi Glimmerfang, Lucky Lou
    the Lower Mile (0)        Lampthieves
    the West Terrace (9) and the East Terrace (9), either side of the arcade
    the Middle Arcade (17)    a square round the great claw machine. Doc Flick
    the Arcade's Roof (28)    Agent Nightglass, among the signs"""
import math

from shapely.geometry import Point, Polygon

import numpy as np

import ways
import ways_town as T
from ways import at, blob, length, polar, yaw

CLAW, ROOF = (4, 36), (4, 112)


def plan():
    w = ways.Way('GlimmerMile', 'The Glimmer Mile', 3, W=224, H=336, sea=-104, margin=24); w.tops = dict(country='Yard'); w.mouth(-96, -135, 270, 0); G = dict(pave=3.8, top='Court')
    w.floor('Gate', 0, **G).round(-84, -135, 12).road([(-82, -135), (-52, -134), (-14, -128), (22, -122)], 20)
    w.floor('Lower', 4, **G).road([(66, -104), (68, -74), (46, -52), (10, -46)], 20)
    w.floor('West', 10, **G).road([(-64, -46), (-76, -12), (-74, 24)], 20)
    w.floor('East', 10, **G).road([(76, -16), (84, 16), (74, 50)], 20)
    w.floor('Arcade', 18, **{**G, 'road': 'Glass'}).round(*CLAW, 26.3, .005, 3).cut(Polygon([polar(CLAW, 8.3, a) for a in range(0, 360, 18)]))
    w.floor('Roof', 30, **{**G, 'road': 'Deck'}).round(*ROOF, 23.4, .012, 6).shape([(ROOF[0] - 9, ROOF[1] + 20), (ROOF[0] + 9, ROOF[1] + 20), (ROOF[0] + 9, ROOF[1] + 39), (ROOF[0] - 9, ROOF[1] + 39)])
    w.floor('Alley', 4 + ways.KERB, pave=0, top='Metal').round(*w.beside('Lower', .30, 1), 8.6); w.floor('Back', 10 + ways.KERB, pave=0, top='Metal').round(*w.beside('West', .55, -1), 8.6); w.floor('Claim', 10 + ways.KERB, pave=0, top='Yard').round(*w.beside('East', .55, 1), 8.6)
    w.stairs('LowerSteps', 'Gate', 'Lower', [(30, -121), (56, -112)], 9, rests=(.5,)); w.stairs('WestSteps', 'Lower', 'West', [(0, -46), (-32, -50), (-57, -50)], 9, rests=(.5,)); w.stairs('EastSteps', 'Lower', 'East', [(70, -62), (74, -26)], 9, rests=(.5,))
    w.stairs('ArcadeWest', 'West', 'Arcade', [(-68, 34), (-50, 40), (-24, 38)], 9, rests=(.5,)); w.stairs('ArcadeEast', 'East', 'Arcade', [(66, 42), (52, 40), (32, 37)], 9, rests=(.5,)); w.stairs('RoofSteps', 'Arcade', 'Roof', [(4, 60), (4, 92)], 11, rests=(.25, .5, .75)); w.stairs('BackSteps', 'West', 'Roof', [(-76, 34), (-74, 70), (-52, 100), (-18, 108)], 8, rests=(.2, .4, .6, .8))
    w.bridge('Marquee', 'East', 'Roof', [(76, 58), (70, 86), (28, 106)], 4.4, ys=[10.2, 21.5, 30.2], look='iron')
    H = [(math.sin(k * math.tau / 24), math.cos(k * math.tau / 24)) for k in range(24)]
    w.beat(1, 'Gate', (0, .24, .97)); w.beat(2, 'Lower', (0, .04, .96)); w.beat(3, 'West', (0, .04, .96)); w.beat(4, 'East', (0, .04, .96)); w.beat(6, 'Arcade', [(CLAW[0] + 17.2 * a, CLAW[1] + 17.2 * b) for a, b in H], True)
    w.nohouse(blob(ROOF[0], ROOF[1] + 40, 17)); w.nohouse(blob(-70, -118, 8)); return w


WALLS, ROOFS, PAINTS = ('TinA', 'TinB', 'TinC', 'Plush'), ('SheetA', 'SheetB'), ('#d8408a', '#4a6ad8', '#e0a030', '#2fa898', '#9a4ad0')


def look(L):
    T.surfaces(L, road=('Hub/Herringbone', '#b8a8e8', 2.8), walk=('Hub/Chequer', '#c8b8e0', 2.6), wall=('Hub/SootBrick', '#c8b8f0', 2.8), rock=('Hub/VeinRock', '#a89cd0', 7.0), lawn=('Terrain/Dirt', '#7c7098', 3.2), yard=('Terrain/Dirt', '#8478a0', 3.0), trim=('Hub/Rivet', '#d8b8e8', 2.0), wood=('Street/Timber', '#6c5c88', 1.4), metal=('Hub/HexGrate', '#a8a0c8', 2.0), court=('Hub/Chequer', '#d0c0e8', 2.8), path=('Hub/StarMosaic', '#f0c8f8', 3.0), Glass=('Hub/DanceTile', '#e8e0ff', 3.2, .35), Deck=('Hub/NeonCarpet', '#e0d8ff', 3.6, .25))
    for n, c in zip(('TinA', 'TinB', 'TinC'), ('#e0b8f0', '#a8b8f0', '#f0c0c8')):
        L.tile(n, 'Street/Corrugated', c, 2.4)
    L.tile('Plush', 'Hub/Quilted', '#7a4a98', 2.0)
    for n, c in zip(ROOFS, ('#9080c0', '#c080a8')):
        L.tile(n, 'Hub/PatchTin', c, 2.6)
    L.tile('Plate2', 'Hub/Rivet', '#a898c8', 2.4); L.tile('HazardT', 'Hub/Hazard', '#ffd8f0', 1.6); L.look.update(Glow='#ffd070*1.2', Fabric='#d8408a', Neon='#ff50b0*1.3', Neon2='#40e8f0*1.3', Leaf='#6a80c8', Tuft='#8a90d8'); L.wear(Brick='WWall', Plate='Plate2', Hazard='HazardT', Paper='Plush', Quilt='Plush', Rock2='WRock', Rock3='WWall', Cloth='Rugs')
    T.daylight(L, '200,52', '#dcd0ff*0.60', '#5a4c98', '#b060b0', '#3c3058', bounce='#d040a0*0.36', fill='20,30', filllight='#40c8e8*0.40')


GLOW = '#ffd070*1.2'; NEON = ('#ff50b0*1.3', '#40e8f0*1.3', '#a0ff70*1.2', '#ffb040*1.3', '#b070ff*1.3')
FRONT = [('Bigdig/Vendor0', dict(often=2, Glow=GLOW, Paint=PAINTS, Neon=NEON)), ('Bigdig/Vendor1', dict(often=1.6, Glow=GLOW, Paint=PAINTS, Neon=NEON)), ('Bigdig/Arcade0', dict(often=1.5, Glow=GLOW, Paint=PAINTS, Neon=NEON)), ('Bigdig/Arcade1', dict(often=2, Glow=GLOW, Paint=PAINTS, Neon=NEON)), ('Bigdig/Arcade2', dict(often=2, Glow=GLOW, Paint=PAINTS, Neon=NEON)), ('Bigdig/Bench0', {}), ('Bigdig/Stall1', dict(often=.7, sc=.86, Paint=PAINTS, Glow=GLOW, Fabric=PAINTS)), 'Bigdig/PipePot0', ('Bigdig/Notice', dict(often=.6, sc=.8, Neon=NEON)), 'Bigdig/Crate0']
KERB = [('Bigdig/PipePot0', dict(often=1.5)), ('Bigdig/PipePot1', {}), ('Bigdig/PosterPost', dict(often=.8, Paint=PAINTS, Glow=GLOW)), ('Bigdig/Vendor0', dict(often=.8, Glow=GLOW, Paint=PAINTS, Neon=NEON))]
RAIL = [('Bigdig/Bench1', dict(out=True, often=1.6)), 'Bigdig/PipePot1', 'Bigdig/PipePot2', ('Bigdig/Vendor0', dict(Glow=GLOW, Paint=PAINTS, Neon=NEON)), ('Bigdig/PitGear2', dict(Glow=GLOW, Paint=PAINTS, Neon=NEON)), ('Bigdig/Tinman1', dict(often=.5, Glow=GLOW)), 'Bigdig/Crate1']
LOT = ['Street/Tank', ('Bigdig/Vendor1', dict(Glow=GLOW, Paint=PAINTS, Neon=NEON)), 'Bigdig/Crate2', 'Street/Scrap0', ('Bigdig/Engine2', dict(Glow=GLOW)), ('Bigdig/FireDrum', dict(Glow='#ff70c0*1.2')), 'Bigdig/PipePot0', 'Bigdig/Crate0', ('Bigdig/Arcade2', dict(Glow=GLOW, Paint=PAINTS, Neon=NEON))]
GAMES = [('Bigdig/Arcade%d' % i, dict(Glow=GLOW, Paint=PAINTS, Neon=NEON)) for i in range(4)] + [('Bigdig/Vendor0', dict(Glow=GLOW, Paint=PAINTS, Neon=NEON)), ('Bigdig/Bench0', {}), 'Bigdig/PipePot1']
AIR = [('Starfall/Firefly', 'Twinkle', dict(sc=(1.0, 1.9), high=(1.2, 12), Glow=('#ff80d0*1.4', '#70e8ff*1.4', '#ffe070*1.4'))), ('Bigdig/ToyBalloon0', 'Float', dict(sc=(1.0, 1.8), high=(5, 15), Paint=PAINTS)), ('Bigdig/ToyBalloon1', 'Float', dict(sc=(1.0, 1.8), high=(5, 15), Paint=PAINTS)), ('Bigdig/LampJelly1', 'Drift', dict(sc=(1.2, 2.4), high=(9, 26), Glow=('#ff60c0*1.3', '#50e0ff*1.3', '#b080ff*1.3')))]


def layout():
    w = plan(); L = w.L; look(L); w.settle(); F = w.floors; E = w.edge
    w.person('O', *E('Gate', .24, 1)); w.person('F', *E('Lower', .62, 1)); w.person('B', *E('Arcade', 130)); w.thing('W', E('Gate', .62, -1), E('West', .34, 1), E('East', .72, -1)); w.thing('X', E('Roof', 262, back=3.6)); a = F['Alley'].R.centroid; w.cache((a.x + 2, a.y - 2, 300), E('Arcade', 305, back=1.9)); a = F['Claim'].R.centroid; w.dig(a.x + 2.2, a.y + 1.4, 270)
    w.tower(ROOF[0], ROOF[1] + 30, 180, 4.6, 24.0); w.find_spots(); w.pave(15, runner=None)

    def pieces(w, d):
        L.group = 'Yards'; H = lambda x, z: float(w.height(np.array([x]), np.array([z]))[0])
        p, u = at(F['Gate'].lines[0], 16.0); L.put('Ways/NeonArch', (p[0], 0, p[1]), yaw(u), 1.06, solid=True, Paint='#4a3a90', Glow=GLOW, Neon='#ff50b0*1.4', Neon2='#40e8f0*1.4'); w.walked.add('Ways/NeonArch'); n = np.array([u[1], -u[0]]); [d.hold(p + n * q * 11.7, 2.2) for q in (-1, 1)]; [L.lamp((p[0] + n[0] * q * 9, 5.0, p[1] + n[1] * q * 9), c, 20, 2.0) for q, c in ((-1, '#ff50b0'), (1, '#40e0f0'))]
        L.put('Ways/ClawKing', (CLAW[0], 18, CLAW[1]), 180, 1.0, solid=True, Paint='#d8408a', Glow=GLOW, Neon='#40e8f0*1.4', Glass='#b8e0ff*0.6'); d.hold(CLAW, 8.6); [L.lamp((CLAW[0] + 9 * a, 26, CLAW[1] + 9 * b), c, 24, 1.8) for a, b, c in ((0, -1, '#ff60c0'), (1, 0, '#60e0ff'), (-1, 0, '#ffd070'), (0, 1, '#b080ff'))]
        for k, (f, r, s, says) in enumerate((('Gate', .90, 1, 'Tonight and every night:\nthe lights'), ('Lower', .92, 1, 'Try your luck.\nWe have tried ours.'), ('West', .96, 1, 'Claw Hour:\nall day'), ('East', .08, 1, 'Do not feed\nthe wisps'), ('Roof', 70, 1, 'The best view in Bigdig\nis of this sign'), ('Roof', 290, 1, 'Somebody up here\nis not on the guest list'))):          # what's on tonight
            x, z, t = E(f, r, s, back=.5); T.billboard(w, d, (x, z), F[f].y + ways.KERB, (x + math.sin(math.radians(t)), z + math.cos(math.radians(t))), k, says, .9, Neon=NEON[k % 5], Neon2=NEON[(k + 1) % 5], Glow=GLOW, Paint=PAINTS[k % 5])
    S = dict(storeys=(1, 4), gap=.04, wide=(7.0, 9.6), deep=8.4); M = dict(storeys=(2, 4), gap=.06, wide=(7.0, 9.6), deep=8.4)
    d = T.dress(w, 'Rust', WALLS, ROOFS, PAINTS, FRONT, KERB, RAIL, LOT, (), courts=dict(Alley=(LOT, 1.8), Back=(GAMES, 1.8), Claim=(LOT, 1.9)), lamp='Bigdig/StreetLamp0', every=14.0, over=dict(Gate=S, Lower=S, West=M, East=M, Arcade=None, Roof=None, Alley=None, Back=None, Claim=None), rail='pipe', under='iron', wood=[('Bigdig/GiantCap%d' % i, dict(Cap=('#d060b0', '#6070d8', '#40a8b8'), Glow=('#ffb0e8*1.0', '#a0e8ff*1.0'))) for i in range(4)] + ['Street/Tank', ('Street/Scrap0', dict(sc=3.6, r=.9)), ('Street/Scrap1', dict(sc=3.0, r=.9))], n_wood=90, glow=GLOW, light='#ff9ad8', glass='#ffd080*1.1', behind=dict(storeys=(1, 4), most=44, keep=.85, inset=4.6), bits=['Bigdig/NeonSign%d' % i for i in range(10)] * 2 + ['Bigdig/WallBit%d' % i for i in range(0, 18, 3)], flags=['Castle/Pennant'], hang=dict(climb=0, box=.0, bit=1.3, Paint=PAINTS, Neon=NEON, Neon2=NEON, Glow=GLOW), strings_=[('Street/BeadBulb', dict(Globe=c)) for c in ('#ffd070*1.3', '#40f0ff*1.3', '#ff50b0*1.3', '#a0ff70*1.3')], lit=('#ffb0e0', 13, .9), air=AIR, n_air=110, before=pieces, seed=43, share=.95, rise=((12.5, 6.0), (22.0, 13.0)))
    f = F['Arcade']; d.scatter(f.V, 18 + ways.KERB, GAMES, 1.9, 40, group='Yards', edge=.05); f = F['Roof']; d.scatter(f.V, 30 + ways.KERB, RAIL + GAMES, 2.3, 26, group='Yards', edge=.05)
    L.group = 'Air'; L.mark('fireflies', (CLAW[0], 24, CLAW[1]), 0, r=20); L.mark('sparks', (ROOF[0] - 18, 40, ROOF[1] + 14), 0, r=2.4, colour='#ff80d0'); L.mark('sparks', (ROOF[0] + 18, 40, ROOF[1] + 14), 0, r=2.4, colour='#80e8ff'); w.close('none', -104); return w
