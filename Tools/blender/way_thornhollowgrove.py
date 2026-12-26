"""Thornhollow Grove (World 1, Lv 10-11): old forest, paths that go where the trees let them; and through the middle of it the survey line, that doesn't.

    Ranger's Rest (0)       where the tunnel comes out, and the Boar Walk going west from it: Thornback Boars
    the Fern Hollow (-3)    down among the roots by the brook: more of them
    the High Thicket (6)    the west side, up the bank: boars and the first surveyors
    the Line (3)            dead straight, due north, everything on it cut down: surveyors, then the legionnaires who guard them
    Grandfather's Glade (8) east, up the Root Steps: Grandfather Oak
    the Camp (11)           the head of the line, on its bluff: a sergeant, a palisade, a tower
    the Boughs (14)         a walk through the treetops: from the Thicket, over the Hollow and the Line, to the Glade"""
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

import numpy as np

import ways
import ways_town as T
from ways import blob


def plan():
    w = ways.Way('ThornhollowGrove', 'Thornhollow Grove', 1, W=252, H=300, sea=-18, margin=40); w.tops = dict(country='Lawn'); w.mouth(-22, -134, 180, 0)
    w.floor('Rest', 0, pave=3.0).round(-22, -120, 12, .04, 1).road([(-22, -118), (-40, -104), (-66, -96), (-88, -78), (-94, -52)], 19)
    w.floor('Hollow', -3, pave=2.8).road([(-44, -62), (-30, -40), (-34, -14), (-52, 6), (-50, 30)], 19)
    w.floor('Thicket', 6, pave=3.0).road([(-100, -6), (-92, 22), (-98, 50), (-82, 78), (-58, 92)], 19)
    w.floor('Line', 3, pave=2.6, road='Soil', top='Yard').road([(24, -84), (24, 58)], 19.4, 'flat')
    w.floor('Glade', 8, pave=3.2).round(92, -14, 18.5, .06, 4)
    w.floor('Camp', 11, pave=2.8, road='Soil', top='Yard').round(24, 104, 21, .03, 8)
    w.floor('BoughA', 14, pave=0, body='deck', top='Plank', legs=False).round(-68, 40, 6.0); w.floor('BoughB', 14.6, pave=0, body='deck', top='Plank', legs=False).round(-14, 22, 6.0); w.floor('BoughC', 14, pave=0, body='deck', top='Plank', legs=False).round(58, 14, 6.0)
    w.floor('Nook', 6 + ways.KERB, pave=0).round(-113.6, 26, 8.0, .06, 3)
    w.stairs('HollowSteps', 'Rest', 'Hollow', [(-52, -92), (-52, -82), (-47, -70)], 6, rests=(.5,)); w.stairs('ThicketSteps', 'Rest', 'Thicket', [(-95, -46), (-104, -32), (-101, -12)], 8.5, rests=(.35, .7)); w.stairs('LineSteps', 'Rest', 'Line', [(-10, -116), (6, -112), (20, -100), (24, -84)], 8.5, rests=(.5,))
    w.stairs('BrookSteps', 'Hollow', 'Line', [(-26, -30), (-12, -34), (0, -32), (18, -32)], 5.5, rests=(.5,)); w.stairs('RootSteps', 'Line', 'Glade', [(36, -44), (50, -46), (64, -38), (78, -24)], 7, rests=(.33, .66)); w.stairs('CampSteps', 'Line', 'Camp', [(24, 58), (24, 86)], 10.5, rests=(.33, .66)); w.stairs('BackPath', 'Thicket', 'Camp', [(-50, 95), (-34, 100), (-16, 104), (6, 104)], 5.5, rests=(.4, .8)); w.stairs('FernPath', 'Hollow', 'Thicket', [(-50, 34), (-52, 48), (-62, 62), (-72, 74)], 5, rests=(.35, .7))
    w.bridge('Up', 'Thicket', 'BoughA', [(-92, 34), (-86, 41), (-80, 44.5), (-68, 41)], 2.8, ys=[6.3, 10, 14], look='timber', legs=True); w.bridge('RopeA', 'BoughA', 'BoughB', [(-66, 39), (-40, 30), (-16, 22)], 2.6, hump=-1.5, look='rope', legs=False); w.bridge('RopeB', 'BoughB', 'BoughC', [(-12, 22), (22, 18), (56, 14)], 2.6, hump=-1.2, look='rope', legs=False); w.bridge('Down', 'BoughC', 'Glade', [(60, 12), (70, 6), (80, -4)], 2.8, ys=[14, 11, 8.3], look='timber')
    w.beat(1, 'Rest', (0, .30, .98)); w.beat(2, 'Hollow', (0, .02, .98)); w.beat(6, 'Thicket', (0, .02, .98)); w.beat(3, 'Line', (0, .13, .44)); w.beat(4, 'Line', (0, .60, .93))
    w.water(Polygon([(-24, -80), (-10, -84), (4, -62), (2, -40), (-10, -40), (-8, -56)]).union(Polygon([(-20, -26), (2, -26), (6, 0), (0, 34), (-16, 60), (-30, 56), (-14, 30), (-10, 4)])), -4.3, 1.3); w.hill(Polygon([(2, -86), (12.5, -86), (12.5, 60), (2, 60)]), 3.2); w.hill(Polygon([(35.5, -86), (46, -86), (46, 60), (35.5, 60)]), 3.2); w.view(Polygon([(112, -60), (190, -60), (190, 40), (116, 30), (124, -14)]))
    return w


def look(L):
    T.surfaces(L, road=('Terrain/ForestFloor', '#d8c0a0', 3.0), walk=('Terrain/Grass', '#8cb868', 3.0), wall=('Terrain/StoneWall', '#98a088', 2.6), rock=('Terrain/MountainRock', '#8e8878', 6.0), lawn=('Terrain/Grass', '#7aa85c', 3.4), yard=('Terrain/Dirt', '#b8a488', 3.0), trim=('Street/Bark', '#c8a880', 1.6), wood=('Street/Timber', '#9a7658', 1.4), court=('Terrain/ForestFloor', '#c8b490', 2.6), path=('Terrain/Flagstone', '#a8a890', 2.4), Inlay=('Terrain/Cobble', '#c0bca0', 2.0), Soil=('Hub/Mud', '#a08c78', 3.2), Step=('Street/Bark', '#c0a07c', 1.6), Riser=('Street/Bark', '#8a6c54', 1.2), Bed=('Terrain/Dirt', '#5a5a48', 3.0))
    for n, c in zip(('LogA', 'LogB'), ('#c09870', '#a88868')):
        L.tile(n, 'Street/Boards', c, 2.6)
    for n, c in zip(('RoofA', 'RoofB'), ('#6a8a4a', '#8a7a4a')):
        L.tile(n, 'Street/Shingles', c, 2.4)
    L.tile('LeavesB', 'Street/Leaves', '#5a9a5a', 2.2); L.tile('LeavesC', 'Street/Leaves', '#a8b850', 2.2); L.say('waterdeep', '#1c4a3c'); L.say('watershallow', '#5aa88a')
    T.daylight(L, '215,44', '#fff0c0*0.90', '#6a9a88', '#b8c890', '#4a5a38', bounce='#8ab870*0.26', fill='40,30', filllight='#7ab0a0*0.28')


CAPS = ('#d8604a', '#8a6ad0', '#e0a040', '#4aa890')
LEAF, GLOW = ('#7ab04a', '#5a9a4a', '#a0b848', '#4a8a58'), '#ffe090*1'
RAIL = [('Green/BushBloom0', dict(Petal=('#ffd070', '#ffffff', '#c9a0ff'))), 'Green/Bush0', 'Green/Bush1', ('Green/Shrooms0', dict(solid=None, sc=1.6, often=1.5)), ('Green/Shrooms1', dict(solid=None, sc=1.6, often=1.5)), ('Land/Fern0', dict(solid=None, often=2)), ('Land/Fern1', dict(solid=None, often=2)), 'Green/BoulderMossy0', ('Room/LogSeat', dict(often=1.5)), ('Green/Roots0', dict(solid=None, sc=.7)), 'Land/Stump', ('Starfall/GlowCaps0', dict(solid=None, sc=1.3, Glow='#8affd0*1')), ('Starfall/GlowCaps1', dict(solid=None, sc=1.3, Glow='#8affd0*1'))]
KERB = [('Land/Fern0', dict(sc=.7, solid=None)), ('Green/Shrooms0', dict(sc=1.3, solid=None)), ('Green/Flowers0', dict(solid=None, Petal=('#ffd070', '#ffffff', '#ff9ab8'))), ('Green/Tuft0', dict(solid=None)), 'Green/BoulderMossy0', ('Starfall/StoneStack', dict(often=.5)), ('Starfall/GlowCaps0', dict(solid=None, Glow='#8affd0*1'))]
LOT = [('Land/Fern0', dict(any=True, solid=None, often=2)), ('Land/Fern1', dict(any=True, solid=None, often=2)), ('Green/Bush0', dict(any=True)), ('Green/Bush1', dict(any=True)), ('Green/Flowers0', dict(any=True, solid=None)), ('Green/Tuft1', dict(any=True, solid=None)), ('Green/Tuft0', dict(any=True, solid=None)), ('Green/Shrooms2', dict(any=True, solid=None, sc=1.5)), 'Land/Stump', ('Green/Roots0', dict(solid=None)), 'Green/BoulderMossy0', ('Castle/GiantShroom0', dict(often=.5, sc=.8, Cap=CAPS)), ('Starfall/GlowCaps1', dict(solid=None, sc=1.4, Glow='#8affd0*1'))]
TREES = [('Land/Tree1', dict(any=True, sc=(.7, 1.0), solid=.25)), ('Land/Tree3', dict(any=True, sc=(.7, 1.0), solid=.25)), ('Land/Birch0', dict(any=True, sc=(.7, 1.0), solid=.25)), ('Land/Conifer0', dict(any=True, sc=(.7, 1.0), solid=.25))]
CAMP = [('Keep/Camp0', dict(often=2)), ('Keep/Camp1', dict(often=2)), 'Street/Barrel', 'Street/Crate0', 'Street/Crate1', 'Street/Sacks0', 'Street/Woodpile', ('Street/Brazier', dict(Glow='#ff9a40*1.1')), 'Keep/Wagon', 'Street/WagonWheel', 'Castle/TrainingDummy']
FELLED = [('Land/Stump', dict(any=True, often=5, sc=(.8, 1.5))), ('Street/Woodpile', dict(any=True, often=1.5)), ('Room/LogSeat', dict(any=True, often=2, sc=1.6)), ('Street/Cart', dict(any=True, often=.5)), ('Green/Tuft1', dict(any=True, solid=None)), ('Land/Fern0', dict(any=True, solid=None)), ('Street/Crate0', dict(any=True, often=.5)), ('Green/Shrooms1', dict(any=True, solid=None, sc=1.5)), ('Green/Boulder1', dict(any=True))]
GLADE = [('Castle/GiantShroom0', dict(any=True, often=1.5, Cap=CAPS)), ('Castle/GiantShroom1', dict(any=True, often=1.5, Cap=CAPS)), ('Green/FairyRing', dict(any=True, solid=None, sc=1.6)), ('Starfall/LogRing', dict(any=True, sc=1.4)), ('Starfall/StoneStack', dict(any=True, sc=1.5)), ('Land/Fern1', dict(any=True, solid=None)), ('Starfall/GlowCaps1', dict(any=True, solid=None, sc=1.8, Glow='#8affd0*1')), ('Green/BoulderMossy0', dict(any=True, sc=1.4)), ('Green/BushBloom0', dict(any=True, Petal=('#ffd070', '#ffffff')))]
AIR = [('Starfall/Firefly', 'Twinkle', dict(sc=(1, 1.8), high=(1.0, 7.0))), ('Starfall/Firefly', 'Twinkle', dict(sc=(1, 1.8), high=(1.0, 7.0), Glow='#8affc0*1.2')), ('Starfall/Moth0', 'Flutter', dict(sc=(1.2, 2.2), Paint=('#a0e070', '#ffe070', '#8ad0ff'), high=(2, 10))), ('Street/BeadLantern', 'Drift', dict(sc=(1.8, 2.6), Globe='#c8ff9a*1.1', high=(10, 20)))]


def giants(w, d, n, seed=3, far=(3.6, 13.0), gap=15.0):
    """The old trees: wherever there's room beside a path."""
    g = np.random.default_rng(seed); x0, z0, x1, z1 = w.outline.bounds; walk = w.ground_.union(w.stair_); no = w.mountain((-30, 36), 30, -8); at = []; air = [q.P.buffer(3.6) for q in w.bridges]
    for x, z in g.uniform((x0, z0), (x1, z1), (n * 160, 2)):
        if len(at) >= n:
            break
        p = Point(x, z); r = walk.distance(p)
        if not far[0] < r < far[1] or no.distance(p) < 6 or any((x - a) ** 2 + (z - b) ** 2 < gap ** 2 for a, b in at) or any(q.contains(p) for q in air) or any(q.distance(p) < 3.4 for q, _, _ in w.waters) or any(v.distance(p) < 6 for v in w.views):
            continue
        h = w.height(np.array([x, x + 2, x - 2, x, x]), np.array([z, z, z, z + 2, z - 2]))
        if np.ptp(h) > .1:
            continue
        at.append((x, z)); k = len(at) % 3; w.L.group = 'Woods'; w.L.put('Ways/GiantTree%d' % k, (x, float(h[0]), z), g.uniform(0, 360), g.uniform(.86, 1.12), solid=None, Leaf=LEAF[len(at) % 4], Glow=GLOW); d.hold((x, z), 4.4); w.trees_ = getattr(w, 'trees_', []) + [(x, z, float(h[0]), 2.6, LEAF[len(at) % 4])]
    w.behind = getattr(w, 'behind', []) + [(x, z, 6.0) for x, z in at]; return len(at)


def layout():
    w = plan(); L = w.L; look(L); w.settle()
    w.person('B', -34.4, -124, 80); w.person('O', 87.5, -6.5, 235); w.thing('K', (13.2, -66, 90), (13.2, -10, 90), (13.2, 22, 90), (13.2, 48, 90)); w.thing('X', (24, 92, 0)); w.cache((-116.0, 29.6, 140), (102, -30.4, 330)); w.tower(24, 113, 180, 4.6, 10.8); w.find_spots(); w.pave(4, runner=None)

    def pieces(w, d):
        L.group = 'Yards'; L.put('Ways/GreatOak', (103, 8, 4.6), 235, .92, solid=None, Leaf='#a8b040', Glow='#ffe090*1.2'); d.hold((103, 4.6), 7.5); L.box((103, 14, 4.6), (6.4, 14, 6.4), yaw=45, name='Trunk'); [L.lamp((103 + a, 17, 4.6 + b), '#ffe090', 20, 1.5) for a, b in ((-7, -5), (-2, -9), (6, 4))]
        for n, k in (('BoughA', 1), ('BoughB', 0), ('BoughC', 2)):
            f = w.floors[n]; c = f.R.centroid; y = float(w.height(np.array([c.x]), np.array([c.y]))[0]); L.put('Ways/GiantTree%d' % k, (c.x, max(y, -5.6), c.y), k * 70, (.82, 1.78, .82), solid=None, Leaf=LEAF[k], Glow=GLOW); L.box((c.x, f.y - 6, c.y), (2.5, 22, 2.5), yaw=20, name='Trunk'); L.box((c.x, max(y, -5.6) + 1.2, c.y), (5.2, 3, 5.2), yaw=20, name='Trunk'); d.hold((c.x, c.y), 4.6); w.keepoff = getattr(w, 'keepoff', []) + [(c.x, c.y)]
        giants(w, d, 44)
        L.group = 'Yards'
        for k in range(26):                                 # the camp's palisade
            a = 360 * k / 26 + 5; x, z = ways.polar((24, 104), 25.2, a)
            if not (160 < a % 360 < 200) and w.floor_at(x, z) is None and not w.stair_.buffer(1.5).contains(Point(x, z)):
                L.put('Archrock/Fence', (x, 11, z), a, (1.9, 2.2, 1.6), solid=.9)
    d = T.dress(w, 'Lodge', ('LogA', 'LogB'), ('RoofA', 'RoofB'), ('#5a8f5e', '#a8623c', '#c0a04a'), (), KERB, RAIL, LOT, TREES, courts=dict(Nook=(LOT, 1.7)), lamp='Land/LampLodge', over=dict(Rest=dict(storeys=(0, 1), gap=.75, lot=(9, 18), wide=(7, 8.4)), Hollow=None, Thicket=None, Line=None, Glade=None, Camp=None, Nook=None), rail='branch', wood=['Land/Tree1', 'Land/Tree3', 'Land/Tree0', 'Land/Conifer0', 'Land/Conifer0', 'Land/Birch0', 'Land/Fern0', 'Green/Bush0'], n_wood=330, glow=GLOW, light='#ffd890', near=False, flags=[], hang=dict(climb=.6, box=.5), air=AIR, n_air=240, before=pieces, seed=5, rise=((5.0, 1.8), (11.0, 4.6), (19.0, 8.4), (29.0, 13.0)), woods=dict(Leaf=['Leaves', 'LeavesB', 'LeavesC'], Needle='Needles', Bark='Bark', away=1.6))
    for x0, x1 in ((3.2, 10.8), (37.2, 45)):                 # what's left on either side of the line
        P = Polygon([(x0, -84), (x1, -84), (x1, 58), (x0, 58)]).difference(w.stair_.buffer(1.6)).difference(unary_union([q[0].buffer(1.5) for q in w.waters])); [d.scatter(q, 3.2, FELLED, 2.4, 40, group='Lots', edge=.3) for q in ways.parts(P)]
    f = w.floors['Glade']; d.scatter(f.R.difference(Point(94, -10).buffer(7.5)).difference(LineString([(92, -14), (76, -26)]).buffer(3)).difference(LineString([(92, -14), (78, -4)]).buffer(3)), f.y, GLADE, 2.6, 16, group='Yards', edge=.4)
    f = w.floors['Camp']; d.scatter(f.V, f.y + ways.KERB, CAMP, 2.0, 26, group='Yards', edge=.05)
    L.group = 'Air'
    for x, y, z, r in ((-90, 2, -72, 10), (-34, -1, -14, 10), (-96, 8, 40, 10), (92, 10, -14, 14), (-22, 2, -118, 9), (-50, 0, 24, 9)):
        L.mark('fireflies', (x, y, z), 0, r=r); L.mark('pollen', (x, y + 2, z), 0, r=r, colour='#e8ffb0')
    w.close(); return w
