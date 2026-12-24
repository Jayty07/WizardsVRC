"""World 1's hub: Starfall Castle, laid out. Six levels round one great tree (see props_starfall.py for the pieces and the heights).

Bearings: 0 = north, clockwise; a bay of the ring castle is 15 degrees, bay 0 at north. The map, the heights and everything the game needs to know
(where a professor stands, where a gate's tunnel starts) come from here too: see marks() and town_map()."""
import math

import numpy as np

import props_starfall as sf
from hublay import Lay
from props_starfall import CANOPY, COMMONS, GALLERY, GARDEN, GROTTO, H, HALL, NEST, R_ARC, R_BACK, R_PROM, R_ROOM, UPPER, half, off, pt

SCHOOLS = dict(Fire='#e8542c', Ice='#7cc8f0', Storm='#8a5ce0', Life='#5cb85c', Death='#5a6a62', Myth='#e8c040', Balance='#d0905a')
# what each bay of the ring is (on the ground), and what's upstairs
BAYS = {0: 'Mirrors', 1: 'Observatory', 2: 'Fire', 3: 'Theatre', 4: 'Ice', 5: 'Storm', 6: 'Gate', 7: 'Games', 8: 'Life', 9: 'Gate', 10: 'Market', 11: 'Cafe', 12: 'Gate', 13: 'Inn', 14: 'Market', 15: 'Gate', 16: 'Balance', 17: 'Music', 18: 'Gate', 19: 'Myth', 20: 'Death', 21: 'Gate', 22: 'Library', 23: 'Library'}
UPSTAIRS = {12: 'Welcome', 13: 'Bedrooms', 14: 'Sleepover', 10: 'Den', 11: 'Bedrooms', 7: 'Studio', 17: 'SkyBar'}
TALL = ('Theatre', 'Library', 'Observatory')
PAPER = {0: 'Stars', 1: 'Stars', 2: 'Soot', 3: 'Damask', 4: 'Snow', 5: 'Stars', 7: 'Damask', 8: 'Ivy', 13: 'Damask', 17: 'Damask', 19: 'Damask', 20: 'Cave'}         # the walls indoors (cream where it isn't said)
UPPAPER = {1: 'Stars', 3: 'Damask', 10: 'Ivy', 11: 'Stars', 12: 'Stars', 13: 'Stars', 14: 'Stars', 17: 'Stars'}
SPIRALS = (4, 10, 14, 20)
GATES = {180: 'SunpetalGardens', 270: 'LanternRow', 90: 'TidewatchDocks', 135: 'KilnStreet', 225: 'ThornhollowGrove', 315: 'HollowKeep'}
WATER = GARDEN - .55
GARDENS = range(8, 17)                          # bays with a roof garden instead of more storeys


def storeys(i):
    """How many storeys stand over the ground floor's (0 = just the gallery's)."""
    if i in GARDENS:
        return 1
    return 5 if i in (23, 0, 1) else 4 if i in (21, 22, 2, 3) else 3 if i in (19, 20, 4, 5) else 2


def look(L):
    L.tile('Castle', 'Hub/CastleStone', '#ffffff', 5.2); L.tile('Trim', 'Hub/Marble', '#fbe6cc', 3.4); L.tile('Stone', 'Hub/CastleStone', '#e0cde2', 4.2); L.tile('Violet', 'Hub/FishScale', '#8a5cf0', 3.4); L.tile('Rose', 'Hub/FishScale', '#e0608e', 3.4); L.tile('Teal', 'Hub/FishScale', '#3ea8a0', 3.4)
    L.tile('Bark', 'Street/Bark', '#94786c', 4.6); L.tile('LeafPink', 'Hub/Foliage', '#ffa6cc', 4.0, .10); L.tile('LeafLilac', 'Hub/Foliage', '#cfa6ff', 4.0, .10); L.tile('LeafGold', 'Hub/Foliage', '#ffdc94', 4.0, .10); L.tile('LeafGreen', 'Hub/Foliage', '#8fd860', 3.0)
    L.tile('Grass', 'Terrain/Grass', '#b0cc88', 3.4); L.tile('Rock', 'Terrain/MountainRock', '#c79a86', 6.0); L.tile('Cave', 'Terrain/MountainRock', '#8a78b0', 5.0); L.tile('CavePave', 'Terrain/Flagstone', '#a08cc0', 3.6); L.tile('Bed', 'Terrain/Dirt', '#6f9a8c', 4.0); L.tile('Hedge', 'Street/Hedge', '#4fa04a', 1.8); L.tile('Pave', 'Hub/RingPave', '#f2dcc6', 3.6); L.tile('RingUV', 'Hub/RingPave', '#f6e2cc', 0); L.tile('MosaicUV', 'Hub/StarMosaic', '#ffffff', 0); L.tile('Planks', 'Hub/Decking', '#e2b48a', 3.0); L.tile('PlanksUV', 'Hub/Decking', '#e2b48a', 0); L.tile('Beams', 'Street/Timber', '#cf9a6c', 1.6)
    L.tile('CeilWood', 'Hub/Decking', '#d8ac84', 3.0); L.tile('Parquet', 'Hub/Parquet', '#f0c8a0', 3.2); L.tile('Chequer', 'Hub/Chequer', '#ffffff', 4.0); L.tile('Brick', 'Hub/Herringbone', '#ffffff', 2.6); L.tile('MosaicW', 'Hub/StarMosaic', '#ffffff', 4.0); L.tile('Stars', 'Hub/StarPaper', '#ffffff', 4.0); L.tile('Damask', 'Hub/Damask', '#ffffff', 3.6); L.tile('Cream', 'Street/Stucco', '#f6e4c8', 4.0); L.tile('Ivy', 'Hub/Ivy', '#ffffff', 4.0); L.tile('Gold', 'Street/Metal', '#ffcf5a', 2.0, .12); L.tile('Water', 'Hub/Marble', '#6fd0f0', 3.0, .25)
    for k in SCHOOLS:
        L.tile('Banner' + k, 'School/Banner' + k, '#ffffff', 0); L.tile('Carpet' + k, 'School/Carpet' + k, '#ffffff', 0)
    L.tile('Sand', 'Terrain/DesertSand', '#f0d8a0', 3.0); L.tile('Snow', 'Terrain/MountainSnow', '#e6f2ff', 4.0); L.tile('Soot', 'Hub/SootBrick', '#e8b0a0', 3.0); L.tile('Rug', 'Hub/Woven', '#ffffff', 3.0)
    L.wear(Wall='Castle', Roof='Violet', Trim='Trim', Stone='Stone', Gold='Gold', Cloth='Rug', Bark='Bark', Leaf='#7cc850', Grass='Grass', Rock='Rock', Water='Water', Pave='Pave', Mosaic='MosaicUV', Ring='RingUV', Floor='Parquet', Paper='Cream', Wood='Beams', Bed='Bed', Hedge='Hedge', Ceil='CeilWood', Glass='#ffd890*0.55', Glow='#ffd070*0.8', Crystal='#8fd0ff*0.5', Paint='#8a5cf0', Fabric='#c84a72', Flame='#ffb050*0.9', Petal='#ff9ac8', Tuft='#7cc850', Cap='#e8604c', Pot='#d88a5c', Neon='#ff8ad0*0.8', Globe='#ffd890*0.9', Pool='#6fd0f0', Ball='#8fd0ff*0.4')
    L.wear(Rock='#b8a8b0', Cloth='#c84a72'); L.wear(Step='Planks', Side='Stone', Deck='Planks', Floor2='Parquet')
    L.tile('Velvet', 'Hub/Damask', '#a83048', 2.2); L.tile('StarFloor', 'Hub/StarPaper', '#8a7ad0', 4.2)


def bay(L, i, y=HALL):
    return L.at(pt(R_ROOM, i * 15, y), i * 15)


def island(L):
    L.group = 'Island'
    for k in range(8):
        L.put('Starfall/Ground%d' % k, solid=True); L.put('Starfall/Outer%d' % k, solid=True); L.put('Starfall/Cliff%d' % k, solid=True)
    for k in (0, 90, 180, 270):
        L.put('Starfall/CommonsStair', yaw=k); m, t, z = sf.ramped(33, COMMONS, 40, GARDEN, k, 8.0); L.box(m - [0, .17, 0], z, turn=t, name='StairWalk'); [L.box(pt(36, k, 3.2) + pt(q * 5.0, k + 90), (1.8, 5, 8.6), yaw=k, name='StairSide') for q in (-1, 1)]
    for k in range(8):
        if k in (0, 4):
            continue
        L.put('Starfall/PromStair', yaw=k * 45); m, t, z = sf.ramped(69.6, GARDEN, 73.6, HALL, k * 45, 7.0); L.box(m - [0, .17, 0], z, turn=t, name='StairWalk')
    for b in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 0):
        L.put('Starfall/SeaWall', yaw=b, solid=True)
    for b in GATES:
        L.put('Starfall/Causeway', yaw=b, solid=True); L.mark('gate', pt(136, b, HALL), b, key=GATES[b])
    for k in range(8):
        L.put('Starfall/CanalWater', (0, WATER, 0), k * 45); L.put('Starfall/CanalBridge', (0, GARDEN, 0), k * 45, np.array([1 if k % 2 == 0 else .72, 1, 1]), solid=True)
    for b in (0, 180):
        L.put('Starfall/GrandStair', yaw=b, solid=True); m, t, z = sf.ramped(60, GARDEN, 82, GALLERY, b, 9.0); L.box(m - [0, .15, 0], z, turn=t, name='StairWalk')


def tree(L):
    L.group = 'Tree'; L.put('Starfall/Tree', solid=True); L.put('Starfall/Limbs'); [L.put('Starfall/TreeStair%d' % i) for i in (0, 1)]; [L.put('Starfall/CanopyDeck%d' % i, solid=True, Wood='PlanksUV') for i in range(4)]; L.put('Starfall/CrowNest', solid=True, Wood='PlanksUV'); [L.put('Starfall/GrottoStair%d' % i, solid=True) for i in (0, 1)]
    for b, y in sf.BRIDGES:
        L.put('Starfall/SkyBridge%d' % (0 if y == GALLERY else 1), yaw=b)
    r = np.random.default_rng(12); L.group = 'Crown'; tints = ('LeafPink', 'LeafLilac', 'LeafPink', 'LeafGold', 'LeafLilac'); blooms = ('#ffd6ea', '#f0dcff', '#fff0b8'); n = 0
    for k in range(9):
        for u, sc in ((.42, 1.1), (.62, 1.35), (.82, 1.5), (1.0, 1.35)):
            for g in (-1, 0, 1):
                if u < .5 and g:
                    continue
                p = sf.limb(k, u) + pt(g * (4 + 7 * u), sf.LIMBS[k][0] + 90) + [0, r.uniform(1, 4.5) - abs(g) * 1.2, 0]; L.put('Starfall/Bough%d' % (n % 4), p, r.uniform(0, 360), np.array([1, r.uniform(.85, 1.15), 1]) * sc * r.uniform(.9, 1.1), Leaf=tints[(k + (g + 1)) % 5], Petal=blooms[n % 3]); n += 1
    for k in range(11):
        a = k * 137.5; q = 3.2 * math.sqrt(k + .3); L.put('Starfall/Bough%d' % (k % 4), pt(q, a, 58 - q * .75), a, 1.6 - .04 * k, Leaf=tints[k % 5], Petal=blooms[k % 3])
    L.group = 'Lanterns'
    for k in range(46):
        a = k * 137.508; q = 9 + 27 * math.sqrt((k + .5) / 46); j = min(range(9), key=lambda j: off(sf.LIMBS[j][0], a)); y = np.interp(q, (6, 20, 38), (30, 37, 38)) - 1.5; s = r.uniform(.9, 1.7); L.put('Starfall/LanternString', pt(q, a, y), a, (1.3, s, 1.3), Glow=('#ffd070*0.9', '#ff9ac8*0.9', '#9ad0ff*0.9', '#ffe6a0*0.9')[k % 4])


def ring(L):
    for i in range(24):
        kind, n = BAYS[i], storeys(i); L.group = 'Ring%02d' % i; roof = ('Violet', 'Rose', 'Violet', 'Teal')[i % 4] if kind not in SCHOOLS else 'Violet'; col = SCHOOLS.get(kind)
        with bay(L, i):
            L.put('Starfall/Arcade0', solid=True); L.put('Starfall/Arcade1', (0, H, 0), solid=True)
            for lv in (1, 2):
                for t in (-1, 0, 1):
                    gap = t == 0 and (i in SPIRALS or (lv == 1 and i in (0, 12)) or any(b == i * 15 and y == HALL + lv * H for b, y in sf.BRIDGES))
                    if not gap:
                        L.put('Starfall/Rail', (t * 2 * half(-8.05) / 3, lv * H, -8.05), 0, solid=1, Petal=('#ff9ac8', '#ffd070', '#c9a0ff')[(i + t) % 3])
            front = 'FrontSchool' if col else 'Gatehouse' if kind == 'Gate' else 'FrontOpen' if kind in ('Market', 'Cafe') else 'FrontHall'
            L.put('Starfall/' + front, solid=True, Paper=PAPER.get(i, 'Cream'), **(dict(Glass=col + '*0.6', Glow=col + '*0.9', Paint=col) if col else {}))
            # upstairs
            up = UPSTAIRS.get(i)
            if up == 'Welcome':
                L.put('Starfall/FrontOpen', (0, H, 0), solid=True, Paper='Stars')
            else:
                L.put('Starfall/Upper%d' % ((i * 3 + 1) % 4), (0, H, 0), solid=True, Paper=UPPAPER.get(i, 'Cream'), Paint=('#7a52c8', '#c84a72', '#2f8a84', '#c07a30')[i % 4])
                if not up and kind not in TALL:
                    L.put('Starfall/DoorShut', (0, H, 0), solid=True, Paint=('#7a52c8', '#c84a72', '#2f8a84', '#c07a30')[i % 4])
            for k in range(2, n + 1):
                L.put('Starfall/High%d' % ((i + k * 2) % 3), (0, k * H, 0), solid=k == 2)
            if i in GARDENS:
                L.put('Starfall/Garden', (0, 2 * H, 0), solid=True)
            else:
                L.put('Starfall/Roof%d' % ((i * 5 + 1) % 4), (0, (n + 1) * H, 0), Roof=roof)
            for k in range(0, n + 1):
                L.put('Starfall/Back%d' % (3 if kind == 'Theatre' else 2 if kind == 'Gate' and k == 0 else 1 if k == 0 and kind in ('Inn', 'Cafe', 'Observatory', 'Music') or k == 1 and up else 0), (0, k * H, 0), solid=k < 2, Paper=PAPER.get(i, 'Cream') if k == 0 or k == 1 and kind in TALL else UPPAPER.get(i, 'Cream'))
        if i % 2 == 0:                          # a turret on every other corner
            b = i * 15 + 7.5; m = max(storeys(i), storeys((i + 1) % 24)) + 1 + (1 if i % 4 == 0 else 0)
            for k in range(1, m + 1):
                L.put('Starfall/Turret', pt(89.6, b, HALL + k * H), b)
            L.put('Starfall/TurretTop%d' % (i // 2 % 4), pt(89.6, b, HALL + (m + 1) * H), b, Roof=('Rose', 'Violet', 'Teal')[i // 2 % 3])
    for i in SPIRALS:
        L.group = 'Ring%02d' % i; L.put('Starfall/SpiralTower', pt(79.0, i * 15, HALL), i * 15, Roof='Rose')
    L.group = 'Keep'
    with L.at(pt(106, 0, 0)):
        y = HALL + 6 * H - 6; L.put('Starfall/KeepTower0', (0, y, 0)); L.put('Starfall/KeepTower1', (0, y + 15, 0)); L.put('Starfall/KeepTower1', (0, y + 27, 0), 22.5); L.put('Starfall/KeepTower2', (0, y + 39, 0)); L.put('Starfall/KeepCrown', (0, y + 53, 0))



# ------------------------------------------------------------------ odds and ends used everywhere
def seat(L, p, yaw, h=.5, model=None, **slots):
    """Somewhere to sit: the chair (if it has one of its own) and the mark for it."""
    if model:
        L.put(model, p, yaw, **slots)
    L.mark('seat', p, yaw, h=h)


def seats(L, p, yaw, xs, h=.5, z=0.0):
    """Several places on one bench, x along it."""
    with L.at(p, yaw):
        for x in xs:
            L.mark('seat', (x, 0, z), 0, h=h)


def tree_at(L, p, k=0, scale=1.0, leaf='LeafGreen', kind='Tree'):
    L.put('Land/%s%d' % (kind, k), p, k * 77, scale, Bark='Bark', Leaf=leaf, Needle=leaf); L.box(np.array(p) + [0, 1.5, 0], (.7, 3, .7), name='Trunk')


def plant(L, p, k, scale=1.0):
    """One of a dozen green things, by number."""
    m = ('BushBloom0', 'Flowers0', 'Bush1', 'Flowers1', 'HedgeMound0', 'Tuft1', 'BushBloom1', 'Flowers2', 'Sunflowers0', 'BoulderMossy0', 'Tuft0', 'HedgeMound1')[k % 12]; L.put('Green/' + m, p, k * 137.5, scale, Leaf=('#6fc04a', '#86d058', '#58a84c')[k % 3], Petal=('#ff9ac8', '#ffd060', '#c9a0ff', '#ffffff', '#ff8a70')[k % 5], Tuft='#8ed05a', Rock='#b8a8b0')


def pit(L, p, yaw, cloth, pad):
    L.put('Starfall/FirePit', p, yaw, solid=True, Cloth=cloth, Paint=pad); L.mark('fire', np.array(p) + [0, .55, 0], yaw, size=1.5); L.lamp(np.array(p) + [0, 1.6, 0], '#ffa050', 9, 1.7)
    with L.at(p, yaw):
        for a in (42, 75, 108, 145, 180, 215, 252, 285, 318):
            L.mark('seat', pt(2.62, a), a + 180, h=.52)


# ------------------------------------------------------------------ the commons, under the tree
def commons(L):
    L.group = 'Commons'
    with L.at((0, COMMONS, 0)):
        L.mark('crystal', (0, 0, 0)); L.put('Castle/StarCrystal', (0, 9.2, 0), 15, 2.4, loose=True, name='StarfallCrystal', Crystal='#66a6ff*0.7'); L.put('Castle/Fountain', (0, 0, 0), 0, (.92, .9, .92), solid=.8, Stone='Stone', Gold='Gold')
        L.put('Starfall/TapBar', yaw=135, solid=True); L.mark('npc', pt(26.2, 135), 315, key='Mabel'); L.put('Starfall/TapSign', pt(22.3, 135, 4.5), 315, 1.15); L.mark('bell', pt(23.8, 124, 1.2), 300); L.mark('sign', pt(22.0, 135, 5.2), 135, text='The Crystal Tap')
        for k in range(11):
            a = 135 - 25 + 5 * k; seat(L, pt(22.1, a), a, .78, 'Room/BarStool'); L.mark('mug', pt(23.6, a + 2.0, 1.2), a) if k % 2 == 0 else None
        L.put('Starfall/Bandstand', yaw=315, solid=True, Wood='Parquet'); L.put('Starfall/ScreenFrame', pt(30.2, 315, 4.1), 135); L.mark('video', pt(30.12, 315, 4.1), 135, name='Commons', w=7.4, h=4.2); L.mark('videopanel', pt(23.2, 290, 0), 110 + 180); L.put('Sight/Piano', pt(28.4, 330, .6), 120); seat(L, pt(27.6, 332.5, .6), 330 - 28, .55, 'Room/Stool')
        for b, c, q in ((17, '#c84a72', '#ffd070'), (73, '#5a6ad0', '#ff9ac8'), (197, '#3a9a92', '#ffb050'), (253, '#8a5cf0', '#8fe0c0')):
            pit(L, pt(27.6, b), b, c, q)
        for a, m in ((283, 'MirrorBig0'), (101, 'MirrorBig1')):
            L.put('Starfall/' + m, pt(32.7, a, 2.0), a + 180); L.mark('mirror', pt(32.66, a, 2.0), a, w=6 if m[-1] == '0' else 2.4, h=3.2 if m[-1] == '0' else 3.4, group='Commons')
        for a in (12, 64, 78, 168, 192, 248, 264):
            L.put('Starfall/WallNiche', pt(32.95, a), a + 180, Paint=('#c84a72', '#ffd070', '#5a6ad0')[int(a) % 3]); seats(L, pt(32.45, a), a + 180, (-1.1, 0, 1.1), .58)
        for k in range(10):             # an audience for the stage: cushions and low tables on rugs
            a = 299 + 32 * (k % 5) / 4; r = 18.2 + 2.6 * (k // 5); L.put('Starfall/FloorCushion%d' % (k % 2), pt(r, a), a, 1.15, Paint=('#ff7aa8', '#ffd070', '#7ac8ff', '#b88aff')[k % 4], Cloth=('#ffe0b0', '#c8a0ff')[k % 2]); L.mark('seat', pt(r, a), a, h=.26)
        for a, m in ((302, 0), (328, 0), (315, 1)):
            L.put('Starfall/Rug%d' % m, pt(19.4, a, .012 + .004 * m), a, .95, Paint='#6a48c0', Cloth='Rug')
        for a in (150, 118, 220, 45, 350, 170, 95, 275):
            L.put('Starfall/TableSet2', pt(18.4, a), a * 3, .95, Paint=('#ff9ac8', '#ffd070', '#8fd0ff')[a % 3], Cloth='#ffe8c8'); [L.mark('seat', pt(18.4, a) + pt(1.06, a * 3 + 45 + 90 * k), a * 3 + 225 + 90 * k, h=.28) for k in range(4)]
        for k in range(24):             # roots' own garden, lamps in it
            a = k * 15 + 6; plant(L, pt(14.8 + 1.1 * (k % 3), a), k * 5 + 1, .8); L.put('Starfall/GlowCaps%d' % (k % 2), pt(15.8, a + 6), a, 1.1, Glow=('#8fe0ff*0.9', '#ff9ae0*0.9', '#a8ffb0*0.9')[k % 3]) if k % 2 else None
        for a in (0, 90, 180, 270):
            for q in (-1, 1):
                L.put('Street/GlobeLamp', pt(31.0, a + q * 12), 0, 1.2, Globe='#ffe0a0*0.9'); L.put('Green/PotBush%d' % (q > 0), pt(31.6, a + q * 9.5), a, 1.2, Leaf='#6fc04a', Petal='#ff9ac8', Pot='#b06ad0')
        for a in (45, 135, 225, 315):
            L.lamp(pt(20, a, 4.5), '#ffcf90', 15, 1.2)
        for k in range(12):
            L.put('Starfall/Festoon', pt(28.2, k * 30 + 15, 6.4), k * 30 + 15, 1.35, Glow='#ffe0a0*1', Paint=('#c84a72', '#5a6ad0', '#3a9a92')[k % 3])
        L.mark('pens', pt(21.0, 262), 82); L.put('Starfall/InkStand', pt(21.0, 262), 82, Paint='#4fae6a'); L.put('Starfall/Chimes', pt(22.6, 340), 160, solid=.7); L.mark('chimes', pt(22.6, 340), 160)


def grotto(L):
    L.group = 'Grotto'
    for i in range(4):
        L.put('Starfall/Grotto%d' % i, solid=True, Rock='Cave', Pave='CavePave', Bed='CavePave')
    L.put('Starfall/GrottoWater', (0, GROTTO - .32, 0), Water='Water')
    with L.at((0, GROTTO, 0)):
        L.mark('pool', (0, -.32, 0), 0, r=13.6); L.mark('steam', (0, 0, 0), 0, r=10); L.lamp((0, 2.2, 0), '#60d0ff', 17, 1.5)
        for b, c in ((90, '#ff9ae0'), (180, '#80ffd0'), (270, '#c0a0ff'), (0, '#ffc080')):
            L.lamp(pt(21, b, 2.8), c, 14, 1.2)
        for k in range(20):             # a ledge to sit on in the warm water, all round
            L.mark('seat', pt(12.2, k * 18 + 4, -.75), k * 18 + 184, h=.32)
        for k in range(38):
            a = k * 137.5; r = 15 + 13.5 * ((k * 0.618) % 1); near = min(off(a, c + 10) for c in (45, 225))
            if near < 22 and r > 22:
                continue
            (L.put('Starfall/GlowCaps%d' % (k % 2), pt(r, a), a, 1.0 + (k % 4) * .5, Glow=('#8fe0ff*1', '#ff9ae0*1', '#a8ffb0*1', '#ffe080*1')[k % 4]) if k % 2 == 0 else L.put('Green/Crystals%d' % (k // 2 % 2), pt(r, a), a, 1.3, Crystal=('#8fd0ff*0.7', '#e0a0ff*0.7')[k // 2 % 2], Rock='#8a78b0') if k % 4 == 1 else L.put('Land/Stalagmite%d' % (k % 3), pt(r + 1, a), a, .5 + .1 * (k % 5), Rock='Cave'))
        for a, t in ((90, 0), (135, 1), (270, 0), (315, 1), (170, 0), (350, 1)):
            with L.at(pt(24.4, a), a + 180):
                L.put('Starfall/FloorCushion2', (0, 0, 0), 0, 1.3, Paint=('#6ad0e0', '#e07ac0')[t], Cloth='#e8e0ff'); L.put('Starfall/Rug0', (0, .01, .4), 0, .9, Paint=('#3a5ab0', '#8a3a90')[t]); [L.mark('seat', (x, 0, z), y, h=.32) for x, z, y in ((0, .1, 0), (-.9, .5, 40), (1.0, .4, -40))]
        L.put('Starfall/MirrorBig0', pt(29.9, 90, 2.1), 270, .9); L.mark('mirror', pt(29.86, 90, 2.1), 90, w=5.4, h=2.88, group='Grotto')
        for a in (120, 300):
            L.put('Starfall/GrandBed1', pt(28.6, a), a + 180, Cloth='#5a6ad0', Paint='#b05ad0', solid=.95); L.lamp(pt(26.4, a, 2.4), '#ffb070', 7, .9)
        for k in range(16):
            L.put('Starfall/Firefly', pt(9 + (k * 5) % 17, k * 67, 2.6 + (k * 7) % 4 * .5), k * 40, 1.2, loose=True, name='Drift', Glow=('#c8ff90*1', '#ffe080*1')[k % 2])


# ------------------------------------------------------------------ the gardens
def gardens(L):
    L.group = 'Canal'
    for k in range(16):
        a = k * 22.5 + 11; L.put('Starfall/Lilies%d' % (k % 2), pt(43.4 + 3.0 * (k % 2), a, WATER + .01), a, 1.1, Petal=('#ffb0d8', '#ffffff', '#ffe080')[k % 3]); L.mark('koi', pt(45, a + 6, WATER - .25), a + 96, n=k % 2)
    for k in range(4):
        L.mark('boat', pt(45, k * 90 + 30, WATER), k * 90 + 120, paint=('#ff9ac8', '#8fd0ff', '#ffd070', '#b08aff')[k])
    L.group = 'Walk'
    for k in range(24):
        a = k * 15 + 7.5
        if min(off(a, c) for c in range(0, 360, 90)) > 9:
            L.put('Starfall/Hedge', pt(40.6, a, GARDEN), a, (1.25, .55, .9), Leaf='#5fae48', Petal=('#ff9ac8', '#ffffff', '#ffd070')[k % 3])
        L.put('Starfall/PromLamp', pt(39.3, a, GARDEN), a + 180, .8, Glow='#ffe0a0*1'); L.put('Room/GardenBench', pt(38.6, a + 5, GARDEN), a + 185, 1.2, Paint='#c84a72'); seats(L, pt(38.6, a + 5, GARDEN), a + 185, (-.4, .4), .5)
        for q in (0, 1):
            plant(L, pt(34.0, a - 4 + 8 * q, GARDEN + .7), k * 3 + q, .7)
    for k, b in enumerate((22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5)):
        L.group = 'Garden%d' % k
        for j in range(26):             # planting round every garden's edges, thick
            a = b - 15.5 + 31 * ((j * .618) % 1); r = (50.2 + 1.2 * (j % 2)) if j % 3 == 0 else 69.8 - 1.4 * (j % 2)
            if sf.avenue(a, r) > 5.4:
                plant(L, pt(r, a, GARDEN), j * 7 + k, 1.0 + .3 * (j % 3))
        for q in (-1, 1):
            a = b + q * 15.2; tree_at(L, pt(67.0, a, GARDEN), (k * 2 + (q > 0)) % 5, 1.0, ('LeafPink', 'LeafGreen', 'LeafLilac', 'LeafGold', 'LeafGreen')[(k * 2 + (q > 0)) % 5]); L.put('Starfall/PromLamp', pt(56, b + q * 17.2, GARDEN), b + 180, .9, Glow='#ffe0a0*1')
        L.lamp(pt(60, b, GARDEN + 5), '#ffe0b0', 18, .8)

    def here(b, r=60):
        return L.at(pt(r, b, GARDEN), b + 180)
    L.group = 'Garden0'                 # the moon baths
    with here(22.5):
        for x, z, y in ((-5.4, 2.4, 10), (5.6, -2.6, 200)):
            with L.at((x, 0, z), y):
                L.put('Starfall/HotSpring', (0, .22, 0), solid=True, Rock='#b8a8b8', Leaf='#6fc04a'); L.put('Starfall/SpringWater', (0, .08, 0)); L.mark('steam', (0, .2, 0), 0, r=3.6); [L.mark('seat', (3.5 * math.cos(a), -.52, 2.65 * math.sin(a)), 270 - math.degrees(a), h=.30) for a in np.linspace(.3, 5.9, 9)]
        L.put('Castle/Gazebo', (6.4, 0, 6.6), 0, .8, Roof='Teal', Stone='Stone', Trim='Trim', Glow='#ffd070*0.8', solid=.2); [seat(L, np.array([6.4, .2, 6.6]) + pt(1.5, a), a + 180, .55, 'Room/TubChair', Paint='#3a9a92') for a in (0, 120, 240)]; L.put('Starfall/FloorCushion2', (-.4, 0, 7.6), 20, Paint='#8fe0d0', Cloth='#ffffff'); L.mark('seat', (-.4, 0, 7.6), 0, h=.32); L.put('Street/Birdbath', (0, 0, -6.6)); L.put('Starfall/Topiary1', (-10.4, 0, -4), 40, Leaf='#58a84c', Paint='#3a9a92', solid=.7)
    L.group = 'Garden1'                 # the hammock grove
    with here(67.5):
        for x, z, y, c in ((-10, 4, 20, '#ff9ac8'), (-4.6, 7, -15, '#ffd070'), (10.4, 3, 60, '#8fd0ff'), (4.2, 7.4, 10, '#b08aff')):
            L.put('Starfall/Hammock', (x, 0, z), y, Cloth=c, Paint='#fff0d8'); L.mark('seat', (x, 0, z), y, h=.62)
        for x, z, y, c in ((-7, -4.6, 30, '#c84a72'), (0, -6.4, 0, '#5a6ad0'), (7, -4.6, -30, '#3a9a92')):
            L.put('Starfall/SwingFrame', (x, 0, z), y, Petal=('#ff9ac8', '#ffffff', '#ffd070')[int(x) % 3]); L.mark('swing', (x, 3.2, z), y, paint=c)
        L.put('Starfall/TableSet0', (0, 0, 1.6), 20, Paint='#e8604c', solid=.4); [L.mark('seat', np.array([0, 0, 1.6]) + pt(1.12, 65 + 90 * k), 245 + 90 * k, h=.52) for k in range(4)]; [L.put('Castle/GiantShroom%d' % (k % 2), (x, 0, z), k * 50, .8, Cap=c) for k, (x, z, c) in enumerate(((-13, -1, '#e8604c'), (13.4, -2.4, '#b06ad0'), (12, 7.6, '#e8a04c')))]
        for k in range(14):
            L.put('Starfall/Firefly', (-13 + (k * 7.3) % 26, 2.4 + (k * 5) % 3 * .6, -7 + (k * 4.1) % 15), k * 50, 1.1, loose=True, name='Drift', Glow='#d8ff90*1')
    L.group = 'Garden2'                 # the training yard
    with here(112.5):
        L.mark('ring', (0, 0, 0), 0, digit=1)
        for k, (x, z) in enumerate(((-13.4, -4), (-13.8, 0), (-13.4, 4))):
            L.put('Castle/TrainingDummy', (x, 0, z), 90, 1.1, solid=.5)
        for x, z, y in ((13.2, 3.6, -90), (13.6, -1, -90)):
            L.put('Room/SeatBench', (x, 0, z), y, 1.5, Paint='#c84a30'); seats(L, (x, 0, z), y, (-.5, .5), .6)
        L.mark('npc', (11.6, 0, 7.4), 215, key='Holloway'); L.mark('pad', (-12.2, .06, 8.0), 0); L.put('Room/WallRod', (13.6, 1.2, -5), -90) if False else None; L.put('Street/Barrel', (13.0, 0, 6.6), solid=1); L.put('Castle/Obelisk', (0, 0, 9.8), 0, .7, Gold='Gold', Stone='Stone', solid=1)
    L.group = 'Garden3'                 # the duelling circle
    with here(157.5):
        L.mark('duel', (0, 0, 0), 0)
        for a in (60, 90, 120, 240, 270, 300):
            L.put('Room/SeatBench', pt(11.6, a), a + 180, 1.5, Paint='#5a6ad0'); seats(L, pt(11.6, a), a + 180, (-.5, .5), .6)
    L.group = 'Garden4'                 # the festival green
    with here(202.5):
        L.put('Starfall/CarouselBase', (-5.2, 0, -.6), solid=True, Wood='Parquet'); L.mark('carousel', (-5.2, 0, -.6), 0); L.lamp((-5.2, 3.6, -.6), '#ffd0a0', 12, 1.3)
        L.mark('balloon', (9.6, 0, 3.2), 0, paint='#e0608e'); L.put('Starfall/SnackCart', (4.4, 0, -6.2), 200, 1.1, Paint='#c8303a', Glass='#ffe8b0*0.5', solid=.9); [L.put('Starfall/TableSet1', (x, 0, z), y, Paint=c, Glass='#c8f0ff*0.2') for x, z, y, c in ((3.6, -1.6, 10, '#e0608e'), (8.6, -4.6, 40, '#ffb040'), (3.4, 5.0, 70, '#5ab0e0'))]; [L.mark('seat', np.array([x, 0, z]) + pt(1.12, y + 45 + 90 * k), y + 225 + 90 * k, h=.50) for x, z, y in ((3.6, -1.6, 10), (8.6, -4.6, 40), (3.4, 5.0, 70)) for k in range(4)]
        for x, z, y in ((-1, 7.6, 0), (-10.8, 6.4, 40)):
            L.put('Starfall/Festoon', (x, 4.4, z), y, Glow='#ffe0a0*1', Paint='#e0608e')
    L.group = 'Garden5'                 # the rose garden
    with here(247.5):
        L.put('Castle/Gazebo', (0, 0, 0), 0, 1.05, Roof='Rose', Stone='Stone', Trim='Trim', Glow='#ffd070*0.8', solid=.2); [seat(L, pt(2.0, a, .28), a + 180, .55, 'Room/Couch' if a == 180 else 'Room/ArmChair', Paint='#e0608e') for a in (90, 180, 270)]; L.put('Room/TeaTable', (0, .28, 0))
        L.put('Starfall/MoonSeat', (-9.6, 0, 1), 60, 1.15, Glow='#ffe890*0.7', solid=.5); L.mark('seat', np.array([-9.6, .55, 1]), 60, h=.6); L.mark('sign', (-9.6, 5.6, 1), 240, text='Smile!')
        for k, (x, z, y) in enumerate(((0, -6.8, 0), (-5.4, 0, 90), (5.4, 0, 90), (0, 6.6, 0))):
            L.put('Starfall/RoseArch', (x, 0, z), y, Leaf='#5fae48', Petal=('#ff7aa8', '#ffffff', '#ffb0c8', '#ffd070')[k])
        for k in range(14):
            a = k * 360 / 14 + 13
            if min(off(a, c) for c in (0, 90, 180, 270)) > 16:
                L.put('Starfall/Hedge', pt(7.0, a), a, (.72, .8, 1), Leaf='#58a84c', Petal=('#ff7aa8', '#ffffff')[k % 2], solid=.9)
        [L.put('Starfall/Topiary%d' % k, (x, 0, z), y, Leaf='#58a84c', Paint='#e0608e', solid=.6) for k, (x, z, y) in enumerate(((9.8, 5.2, 210), (10.2, -4.6, 300), (-6.6, 6.6, 160), (-7.6, -6.2, 30)))]; L.put('Starfall/Wishing', (10.8, 0, .4), 270, Paint='#4a9a6a', Glass='#8fe0ff*0.4', solid=.9)
    L.group = 'Garden6'                 # the bazaar
    with here(292.5):
        for k, (x, z, y) in enumerate(((-9.4, 5.4, 160), (-3.4, 6.6, 175), (3.4, 6.6, 185), (9.4, 5.4, 200), (-10.6, -1.6, 90))):
            L.put('Castle/Stall%d' % (k % 3), (x, 0, z), y, 1.15, solid=.9, Paint=('#d83a3a', '#3a68d8', '#e8a030', '#3aa858', '#9a48c8')[k])
        L.mark('npc', (3.2, 0, 3.4), 175, key='Pell'); L.mark('npc', (9.2, 0, 2.6), 200, key='Selwyn'); L.mark('point', (-4.6, 0, 2.4), 0, key='SupplyCrate'); L.mark('explore', (0, 0, 0), 0, key='Bazaar'); [L.mark('point', p, 0, key='BazaarStall', n=k) for k, p in enumerate(((-11.6, 0, 3.4), (.6, 0, 3.8), (11.8, 0, 3.0)))]
        L.put('Street/Cart', (6.8, 0, -4.6), 30, 1.2, solid=.8); L.put('Street/Well', (-2.4, 0, -4.8), 0, Roof='#c84a4a', solid=.8); [L.put('Street/Crate%d' % (k % 2), p, k * 30, solid=1) for k, p in enumerate(((9.6, 0, -4.8), (10.7, 0, -4.2), (10.1, 1.0, -4.5), (-7, 0, 7.6)))]; [L.put('Street/Barrel', p, solid=1) for p in ((-12.6, 0, -.2), (-12.2, 0, .9), (12.6, 0, 5.4))]; [L.put('Starfall/Festoon', (x, 4.8, 1.2), 0, 1.1, Glow='#ffe0a0*1', Paint='#e8a030') for x in (-5.6, 5.6)]
    L.group = 'Garden7'                 # the school green
    with here(337.5):
        L.mark('explore', (0, 0, 0), 0, key='SchoolGreen'); L.put('Starfall/LogRing', (5.4, 0, 0)); L.mark('fire', (5.4, .1, 0), 0, size=1.3); L.lamp((5.4, 1.5, 0), '#ffa050', 9, 1.6); L.mark('marsh', (7.6, 0, 1.6), 0); L.put('Street/Barrel', (7.6, 0, 1.6), solid=1)
        for a in range(0, 360, 45):
            if a != 90:
                seat(L, np.array([5.4, 0, 0]) + pt(2.7, a), a + 180, .46, 'Room/LogSeat')
        for k, (x, z, y) in enumerate(((-3.6, 4.4, 20), (-9.6, 3.2, -25), (-5.4, -4.8, 50), (11.4, -4.4, 0))):
            L.put('Starfall/Picnic%d' % (k % 2), (x, 0, z), y, 1.05, Cloth='Rug', Paint=('#e0608e', '#5ab0e0')[k % 2]); [L.mark('seat', np.array([x, 0, z]) + pt(1.0, y + a), y + a + 180, h=.10) for a in (0, 90, 180, 270)]
        L.put('Castle/Statue', (-10.6, 0, -3.8), 40, .8, Gold='Gold', Stone='Stone', solid=.8); L.put('Starfall/Easel', (0, 0, 7.6), 200, solid=.6)


# ------------------------------------------------------------------ up in the tree
def treetops(L):
    L.group = 'Canopy'
    with L.at((0, CANOPY, 0)):
        for k in range(8):
            a = k * 45 + 22.5; L.put('Starfall/TableSet2', pt(18.6, a), a, .9, Paint=('#ff9ac8', '#ffd070')[k % 2], Cloth='#c8a0ff') if k % 2 == 0 else None
            if k % 2 == 0:
                [L.mark('seat', pt(18.6, a) + pt(1.0, a + 45 + 90 * j), a + 225 + 90 * j, h=.26) for j in range(4)]
            else:
                L.put('Starfall/FloorCushion2', pt(20.6, a), a, 1.35, Paint=('#8fe0c0', '#ff9ac8')[k // 2 % 2], Cloth='#ffe8c8'); L.put('Starfall/Rug0', pt(19.4, a, .01), a, .8, Paint='#6a48c0'); [L.mark('seat', pt(20.4, a + d), a + 180, h=.32) for d in (-2.6, 2.6)]
            L.put('Starfall/HatStand', pt(12.6, a), a, Paint='#c84a72', Cloth='#5a6ad0') if k in (1, 5) else L.put('Green/PotShrooms', pt(12.8, a), a, 1.2, Cap='#e8604c', Pot='#8a5cf0')
        for a in (15, 75, 105, 165, 195, 255, 285, 345):
            L.put('Starfall/Telescope' if False else 'Room/PostLantern', pt(22.8, a), a, Glow='#ffe0a0*1')
        L.put('Room/Keg', pt(13.6, 60), 240 - 180 + 180, .9); L.put('Sight/CheckerTable', pt(16.4, 300), 30, solid=.7); [seat(L, pt(16.4, 300) + pt(1.2, 30 + g), 210 + g, .55, 'Room/Stool') for g in (0, 180)]; L.put('Starfall/Chimes', pt(21.8, 120), 300, solid=.7); L.mark('chimes', pt(21.8, 120), 300); L.lamp(pt(17, 0, 3), '#ffcf90', 14, 1.1); L.lamp(pt(17, 180, 3), '#ffb0d0', 14, 1.1)
        L.put('Starfall/MirrorBig1', pt(12.0, 330, 1.9), 330, .9) if False else None
    L.group = 'Nest'
    with L.at((0, NEST, 0)):
        for a in (215, 250, 290, 330):
            seat(L, pt(5.6, a), a, .52, 'Room/TubChair', Paint='#5a6ad0')
        L.put('Starfall/Rug0', pt(5.8, 272, .01), 0, .8, Paint='#c84a72'); L.put('Room/TeaTable', pt(6.6, 272)); L.lamp(pt(6, 270, 2.6), '#ffd090', 9, 1.1); L.put('Sight/NeonSign', (0, 0, 0)) if False else None; L.mark('fireworks', pt(7.0, 180, 0), 0); L.put('Starfall/Lectern2', pt(7.0, 180), 0, Paint='#c84a72'); L.mark('sign', pt(7.0, 180, 1.9), 180, text='Touch for fireworks')
    L.mark('lift', pt(9.6, 270, COMMONS), 270, name='Low', y=CANOPY); L.mark('lift', pt(12.8, 270, CANOPY), 270, name='Mid'); L.mark('lift', pt(6.6, 20, NEST), 20, name='High')


# ------------------------------------------------------------------ the promenade, the galleries, the roofs, the sea walk
def walks(L):
    L.group = 'Promenade'
    for k in range(48):
        a = k * 7.5 + 3.75
        if min(off(a, c) for c in range(0, 360, 45)) < 4.2:
            continue
        L.put('Starfall/PromLamp', pt(74.7, a, HALL), a, Glow='#ffe0a0*1') if k % 2 else L.put('Castle/Planter', pt(74.9, a, HALL), a, solid=.9, Leaf='#6fc04a', Petal=('#ff9ac8', '#ffd070', '#c9a0ff')[k % 3], Tuft='#8ed05a')
        if k % 2:
            L.put('Castle/Bench', pt(75.4, a + 3.2, HALL), a + 3.2, solid=.9); seats(L, pt(75.4, a + 3.2, HALL), a + 3.2, (-.45, .45), .52)
    for i in range(24):
        if BAYS[i] == 'Gate' or i in (0, 12):
            continue
        L.group = 'Ring%02d' % i
        with bay(L, i):
            for q in (-1, 1):
                L.put('Green/PotTopiary%d' % (i % 2), (q * 3.6, 0, -1.0), 0, 1.25, Leaf='#58a84c', Pot=('#8a5cf0', '#c84a72')[i % 2], solid=.8); L.put('Room/GardenBench', (q * 8.6, 0, -1.0), 180, 1.4, Paint=('#5a6ad0', '#c84a72', '#3a9a92')[i % 3]); seats(L, (q * 8.6, 0, -1.0), 180, (-.45, .45), .55)
            for lv in (1, 2):
                y = lv * H; q = 1 if (i + lv) % 2 else -1; kind = (i * 2 + lv) % 5
                with L.at((q * 7.4, y, -3.4)):          # a corner to sit in on every gallery, no two together alike
                    if kind == 0:
                        L.put('Starfall/Rug0', (0, .01, 0), 0, .8, Paint='#3a5ab0'); seat(L, (0, 0, 1.5), 180, .5, 'Room/Couch', Paint='#c84a72'); L.mark('seat', (.6, 0, 1.5), 180, h=.5); seat(L, (-1.7, 0, -.3), 90, .55, 'Room/ArmChair', Paint='#ffb050'); L.put('Room/TeaTable', (0, 0, 0))
                    elif kind == 1:
                        L.put('Starfall/ChessTable', (0, 0, 0), 0, solid=.9); [seat(L, (0, 0, g * 1.15), 90 + g * 90, .5, 'Room/SideChair', Paint='#3a9a92') for g in (-1, 1)]; L.put('Room/BookShelf%d' % (i % 2), (2.4, 0, 3.0), 180, Glow='#8fe0ff*0.6')
                    elif kind == 2:
                        L.put('Starfall/FloorCushion2', (0, 0, .4), 0, 1.3, Paint='#ff9ac8', Cloth='#8fd0ff'); [L.mark('seat', (x, 0, .3), 180, h=.32) for x in (-.7, .7)]; L.put('Room/PostLantern', (1.8, 0, 1.4), 200, Glow='#ffd070*1'); L.put('Room/BookPile0', (-1.6, 0, .8), 30)
                    elif kind == 3:
                        L.put('Room/RoundTable', (0, 0, 0), solid=.8); [seat(L, pt(1.25, a), a + 180, .5, 'Room/SideChair', Paint='#8a5cf0') for a in (45, 165, 285)]; L.put('Room/Candlestick', (0, .88, 0)); L.put('Green/PotShrooms', (2.2, 0, 2.4), 0, 1.2, Cap='#e8604c', Pot='#3a9a92')
                    else:
                        L.put('Starfall/Easel', (0, 0, .8), 180, solid=.6); seat(L, (0, 0, -.9), 0, .55, 'Room/Stool'); L.put('Room/ScrollBasket', (1.4, 0, 1.0)); L.put('Green/PotFlowers0', (-1.6, 0, 1.6), 0, 1.2, Petal='#ffd070', Pot='#c84a72', Tuft='#8ed05a')
            if i in GARDENS:
                L.group = 'Roof%02d' % i
                with L.at((0, 2 * H, 0)):
                    for q in (-1, 1):
                        L.put('Room/Couch', (q * 1.7, 0, 13.5), -q * 90, Paint=('#e0608e', '#5a6ad0', '#ffb050')[i % 3]); seats(L, (q * 1.7, 0, 13.5), -q * 90, (-.45, .45), .5)
                    L.put('Room/TeaTable', (0, 0, 13.5)); L.lamp((0, 3, 13.5), '#ffd0a0', 9, .9) if i % 2 else None; k = i % 3
                    if k == 0:
                        L.put('Starfall/Hammock', (0, 0, 22.6), 0, Cloth='#8fd0ff', Paint='#ffffff'); L.mark('seat', (0, 0, 22.6), 0, h=.62)
                    elif k == 1:
                        L.put('Starfall/TableSet1', (0, 0, 22.4), 0, Paint='#ffb050', Glass='#c8f0ff*0.2'); [L.mark('seat', np.array([0, 0, 22.4]) + pt(1.12, 45 + 90 * j), 225 + 90 * j, h=.5) for j in range(4)]
                    else:
                        L.put('Starfall/MoonSeat', (0, 0, 24.4), 180, .9, Glow='#ffe890*0.7'); L.mark('seat', (0, .5, 24.2), 180, h=.45)
                    [L.put('Starfall/Topiary%d' % ((i + g) % 4), (g2 * 9.6, 0, 3.4), 180, .85, Leaf='#58a84c', Paint='#8a5cf0', solid=.6) for g, g2 in ((0, -1), (1, 1))]
    L.group = 'SeaWalk'
    for k in range(64):
        a = k * 5.625 + 2.8
        if min([off(a, c) for c in GATES]) < 6:
            continue
        r = (119.6, 130.4)[k % 2]; (tree_at(L, pt(r, a, HALL), k % 5, .85, ('LeafGreen', 'LeafPink', 'LeafGreen', 'LeafGold')[k % 4]) if k % 4 == 0 else plant(L, pt(r, a, HALL), k, 1.3))
        if k % 4 == 1:
            L.put('Starfall/PromLamp', pt(121.4, a, HALL), a, Glow='#ffe0a0*1')
    for a in range(0, 360, 45):
        for d in (-24, -16, -8, 8, 16) if False else ():
            pass


# ------------------------------------------------------------------ the rooms
def shell(L, i, kind=0, y=0.0, **slots):
    with bay(L, i):
        L.put('Starfall/Shell%d' % kind, (0, y, 0), solid=True, **slots)


CLUTTER = {     # what stands along a room's walls, between its pillars, by the kind of room
    'study': (('Room/BookShelf0', 0, 1.0), ('Room/PotionCabinet', 0, 1.0), ('Room/BookShelf1', 0, 1.0), ('Room/WritingDesk', .55, 1.0), ('Room/TallClock', 0, 1.0), ('Room/BookcaseBig0', 0, .62)),
    'parlour': (('Room/BookShelf0', 0, 1.0), ('Room/FernUrn', .9, .8), ('Room/BookShelf1', 0, 1.0), ('Room/TallClock', 0, 1.0), ('Room/Nightstand', .4, 1.2), ('Green/PotTopiary0', .6, 1.2)),
    'shop': (('Room/PotionCabinet', 0, 1.0), ('Room/BookShelf0', 0, 1.0), ('Room/Trunk', .6, 1.0), ('Starfall/BreadShelf', 0, .9), ('Room/ScrollBasket', .6, 1.2), ('Room/BookShelf1', 0, 1.0))}


def dress(L, i, y=HALL, kind='study', z0=1, z1=6, skip=(), glow='#ffd070*0.6', pictures=True):
    """Fills a room's side walls, one thing to each gap between its pillars, a picture or a lamp over it."""
    Z = np.linspace(.9, 26, 7); C_ = CLUTTER[kind]
    with bay(L, i, y):
        for q in (-1, 1):
            for k in range(z0 - 1, z1):
                if (q, k) in skip:
                    continue
                z = (Z[k] + Z[k + 1]) / 2; m, d, sc = C_[(k * 5 + i + (q > 0) * 3) % len(C_)]; x = q * (half(z) - .52 - d); L.put(m, (x, 0, z), -q * 90, sc, solid=.95, Glow=glow, Leaf='#6fc04a', Pot='#8a5cf0', Paint='#c84a72')
                if m.endswith(('Desk', 'Trunk', 'Basket', 'stand', 'Urn', 'iary0')) and pictures:
                    L.put('Room/Portrait' if k % 2 else 'Room/StarChart', (q * (half(z) - .34), 3.8, z), -q * 90, 1.0)
                L.put('Room/Sconce', (q * (half(Z[k + 1]) - .75), 3.3, Z[k + 1]), -q * 90, 1.4, Crystal='#ffd890*1') if k < 5 and k % 2 == 0 else None


def classroom(L, i, s):
    """A school's room: benches in arcs before what the school is built round, its professor, its own weather."""
    name = list(SCHOOLS)[s]; c = SCHOOLS[name]
    shell(L, i, (0, 1, 1, 0, 1, 2, 3)[s], Floor=('Brick', 'Snow', 'Chequer', 'Parquet', 'Chequer', 'MosaicW', 'Sand')[s], Paper=('Soot', 'Snow', 'Stars', 'Ivy', 'Cave', 'Damask', 'Cream')[s], Ceil=('CeilWood', 'Snow', 'Stars', 'CeilWood', 'Cave', 'CeilWood', 'Stars')[s], Trim=('Stone', 'Trim', 'Trim', 'Beams', 'Stone', 'Trim', 'Trim')[s])
    L.group = 'Class' + name; dress(L, i, z0=2, z1=5, glow=c + '*0.7')
    with bay(L, i):
        L.put('Starfall/SchoolHeart%d' % s, (0, 0, 24.0), 180, (.96, 1, 1, .92, 1, 1, .74)[s], solid=.9, Glow=('#ffb050*1', '#c8f0ff*0.8', '#ffe860*1', '#ffe0a0*1', '#8fffb0*1', '#ffe0a0*1', '#ffe080*1')[s], Crystal='#9adcff*0.35', Leaf='#5cb85c', Petal='#ff9ac8', Flame='#ffb050*1', Bark='Bark', Stone='Stone')
        L.mark('professor', (-3.1, 0, 19.6), 180, school=s); L.put('Room/TeachersDesk', (3.2, 0, 20.2), 180, 1.1, solid=.9); [L.put('Room/ChalkBoard', (q * 8.6, 3.2, 25.5), 180, (.86, .86, 1)) for q in (-1, 1)]
        for r, z in enumerate((14.2, 10.6, 7.0)):
            for q in (-1, 1):
                for x, dz, y in ((2.9, 0, 0), (7.0 + r * .1, .75, -q * 16)):
                    L.put('Starfall/Bench2', (q * x, 0, z + dz), y, solid=.95, Paint=c); seats(L, (q * x, 0, z + dz), y, (-1, 0, 1), .52, -.46)
        L.put('Starfall/Rug1', (0, .012, 18.8), 0, (1.7, 1, .9), Cloth='Carpet' + name); L.put('Starfall/Rug1', (0, .010, 7.6), 90, (3.0, 1, .52), Cloth='Carpet' + name)
        for q in (-1, 1):
            for z in (5.0, 9.4, 13.8, 18.2):
                x = q * (half(z) - .34); L.put('Castle/BannerPicture', (x, 5.7, z), -q * 90, (.8, .84, 1), Cloth='Banner' + name, Gold='Gold')
            L.put('Room/BookShelf%d' % (q > 0), (q * 9.6, 0, 1.45), 0, 1.0, Glow=c + '*0.6') if s not in (1, 6) else None
        L.lamp((0, 5.6, 9), '#ffe0c0', 15, 1.1); L.lamp((0, 4.6, 20), c, 13, 1.6); [L.put('Room/HangLantern', (q * 5.4, (6.4, 5.9, 5.9, 6.4, 5.9, 6.5, 5.8)[s], z), 0, 1.3, Glow=c + '*1') for q in (-1, 1) for z in (8.6, 15.6)]; [L.put('Room/' + m, (x, 0, z), y, 1.0) for m, x, z, y in (('BookPile0', 4.9, 21.2, 20), ('BookPile1', 1.6, 21.4, 70), ('ScrollBasket', -5.0, 21.8, 0), ('BookPile1', -1.4, 3.4, 30), ('Trunk', -9.4, 23.4, 200))]
        X = [(q * (half(z) - 1.6), 0, z) for z in (4.4, 21.6) for q in (-1, 1)]
        if s == 0:
            [(L.put('Street/Brazier', p, solid=.8, Flame='#ffa040*1'), L.mark('fire', np.array(p) + [0, 1.35, 0], 0, size=.8)) for p in X]; L.put('Room/LavaTrough', (-8.0, 0, 22.6), 0, (1.4, 1, 1)); L.put('Room/LavaTrough', (8.0, 0, 22.6), 0, (1.4, 1, 1)); [L.put('Street/CoalHeap%d' % k, (q * 9.8, 0, 17.5), 30, 1.1) for k, q in enumerate((-1, 1))]
        elif s == 1:
            [(L.put('Room/SnowDrift', p, k * 95), L.put('Castle/Crystal0', np.array(p) + [0, .3, 0], k * 40, 1.3, Crystal='#9adcff*0.4')) for k, p in enumerate(X)]; [L.put('Room/Icicles%d' % (k % 2), (-9 + k * 1.9, 6.6 - .02 * (k - 5) ** 2, 4 + (k * 6.1) % 19), k * 30, 1.2, Crystal='#c0eaff*0.3') for k in range(11)]
        elif s == 2:
            [L.put('Room/StormRod', p, k * 90, solid=.4) for k, p in enumerate(X)]; [L.put('Room/Cloud', (-8 + k * 4, 5.9, 5 + (k * 7.3) % 16), k * 60, 1.0, loose=True, name='Cloud', Paint='#7a72b0') for k in range(5)]
        elif s == 3:
            [tree_at(L, p, k, .55, 'LeafGreen') for k, p in enumerate(X[:2])]; [L.put('Castle/FlowerBed%d' % (k % 2), p, k * 50, .9, Leaf='#5cb85c', Petal=('#ff9ac8', '#ffd070')[k], Tuft='#8ed05a') for k, p in enumerate(X[2:])]; [L.put('Starfall/GlowCaps%d' % (k % 2), (q * 10.2, 0, z), k * 40, 1.6, Glow='#a8ffb0*0.9') for k, (q, z) in enumerate(((-1, 16), (1, 16), (-1, 11), (1, 12)))]
        elif s == 4:
            [L.put('Street/Headstone%d' % (k % 2), p, 90 if p[0] < 0 else -90, 1.2, solid=.9) for k, p in enumerate(X)]; [L.put('Street/Candles%d' % (k % 2), (q * (half(z) - 1.0), 0, z), k * 70, 1.5, Flame='#a0ffc0*1') for k, (q, z) in enumerate((q, z) for z in (7, 11, 16) for q in (-1, 1))]; [L.put('Room/BeastSkull', (-6 + 4 * k, 5.2, 9 + 3 * (k % 2)), 180, loose=True, name='Drift', Glow='#8fffb0*1') for k in range(4)]
        elif s == 5:
            [L.put('Room/BeastStatue', p, -90 if p[0] > 0 else 90, solid=.9, Glow='#fff0a0*0.8') for p in X]; [L.put('Room/Tome', (-7 + k * 2.8, 4.6 + (k % 3) * .6, 6 + (k * 5.3) % 13), k * 63, .9, loose=True, name='FloatingBook', Paint=('#4a6ae0', '#c84a72')[k % 2]) for k in range(6)]
        else:
            [L.put('Room/SandTemple', p, k * 90, solid=.9) for k, p in enumerate(X[:2])]; [L.put('Room/GiantHourglass', p, 0, 1.3, solid=.9, Glow='#ffd890*0.4') for p in X[2:]]; [L.put('Room/BalanceRing', (-4 + 4 * k, 5.6, 11), 0, 1.5, loose=True, name='Spin', Crystal='#ffe0a0*0.6') for k in range(3)]


def rooms(L):
    for i, kind in BAYS.items():
        if kind in SCHOOLS:
            classroom(L, i, list(SCHOOLS).index(kind))

    # ---- the hall of mirrors, under the grand stair
    shell(L, 0, 3, Floor='Chequer', Paper='Stars', Ceil='Stars', Trim='Trim'); L.group = 'Mirrors'
    with bay(L, 0):
        L.put('Starfall/MirrorBig0', (0, 2.4, 25.4), 180, (1.55, 1.15, 1)); L.mark('mirror', (0, 2.4, 25.34), 0, w=9.3, h=3.68, group='Hall')
        for q in (-1, 1):
            for z in (8.2, 13.4, 18.6):
                x = q * (half(z) - .45); L.put('Starfall/MirrorBig1', (x, 2.3, z), -q * 90 + q * -7.5 + q * 7.5, 1.12); L.mark('mirror', (x - q * .05, 2.3, z), q * 90, w=2.7, h=3.8, group='Hall')
            L.put('Starfall/Vanity', (q * 7.8, 0, 25.3), 180, Paint='#c84a72', solid=.9); L.put('Starfall/HatStand', (q * 10.6, 0, 23.0), 0, Paint=('#c84a72', '#3a9a92')[q > 0], Cloth='#ffd070'); L.put('Starfall/Curtain2', (q * 4.8, 5.4, 25.2), 180, (q * 1.0 if q > 0 else 1.0, 1.4, 1), Cloth='#8a3ac0'); L.put('Room/CoatStand', (q * 10.4, 0, 3.4), 0, Paint='#5a6ad0'); L.put('Room/Couch', (q * 3.4, 0, 9.0), 0, 1.1, Paint='#8a5cf0'); seats(L, (q * 3.4, 0, 9.0), 0, (-.5, .5), .52)
        L.put('Starfall/Rug0', (0, .012, 14.6), 0, 1.9, Paint='#6a48c0'); L.put('Starfall/DiscoStar', (0, 5.7, 13.4), 0, 1.2, loose=True, name='Spin', Crystal='#ffb0e8*0.6'); L.lamp((0, 5.6, 18), '#fff0e0', 16, 1.5); L.lamp((0, 5.6, 7), '#c8b0ff', 13, 1.1); L.mark('sign', (0, 6.4, 1.2), 180, text='') if False else None

    # ---- the observatory
    shell(L, 1, 4, Floor='MosaicW', Paper='Stars', Ceil='Stars', Trim='Trim'); L.group = 'Observatory'; dress(L, 1, z0=2, z1=5)
    with bay(L, 1):
        L.put('Starfall/BigScope', (0, 0, 17.6), 0, 1.25, solid=.4, Glass='#8fe0ff*0.8'); L.put('Starfall/SkyModel', (0, 10.6, 11.5), 0, 1.15, loose=True, name='Spin', Glow='#ffe080*1', Paint='#8a5cf0'); L.mark('npc', (4.6, 0, 12.4), 190, key='Wick'); L.lamp((0, 9.5, 11.5), '#ffe0a0', 17, 1.7); L.lamp((0, 3.4, 5), '#a0b8ff', 12, 1.1)
        for k, p in enumerate(((-9.4, 0, 7.4), (9.6, 0, 9.6), (-10.6, 0, 18.4))):
            L.mark('point', p, 0, key='Lens', n=k)
        L.mark('point', (8.6, 0, 18.6), 180, key='CipherWheel'); L.put('Room/StormOrrery', (-6.2, 0, 21.6), 30, 1.2, Crystal='#8fd0ff*0.7'); [L.put('Room/StarChart', (q * (half(z) - .34), 3.4, z), -q * 90, 1.25) for q in (-1, 1) for z in (6.2, 11.0, 16.0)]; [L.put('Room/BookShelf%d' % (q > 0), (q * 8.8, 0, 25.7), 180, Glow='#8fe0ff*0.6') for q in (-1, 1)]; L.put('Room/WritingDesk', (6.6, 0, 4.4), 200, Glow='#ffd070*0.8'); seat(L, (6.3, 0, 5.4), 200, .5, 'Room/SideChair', Paint='#5a6ad0'); [seat(L, (x, 0, 5.6), 0, .55, 'Room/ArmChair', Paint='#8a5cf0') for x in (-4.4, -2.4)]; L.put('Starfall/Rug0', (0, .012, 9.4), 0, 1.5, Paint='#24408a')

    import lay_starfall_rooms as R; R.theatre(L)

    # ---- the games parlour
    shell(L, 7, 2, Floor='Parquet', Paper='Damask', Ceil='CeilWood', Trim='Beams'); L.group = 'Games'; dress(L, 7, kind='parlour')
    with bay(L, 7):
        for x, z, y in ((-5.4, 9.4, 0), (5.4, 9.4, 0)):
            L.put('Starfall/FourBoard', (x, 0, z), y, Paint='#3a68d8', solid=.8); L.mark('fours', (x, 0, z), y); [seat(L, (x, 0, z + g * 1.5), 90 + g * 90, .62, 'Room/Stool') for g in (-1, 1)]
        for x, z in ((-7.6, 16.0), (0, 14.6), (7.6, 16.0)):
            L.put('Starfall/ChessTable', (x, 0, z), 20, solid=.9); [seat(L, np.array([x, 0, z]) + pt(1.15, 20 + a), 200 + a, .5, 'Room/SideChair', Paint='#c84a30') for a in (0, 180)]
        L.put('Starfall/DartBoard', (0, 1.8, 25.7), 180, 1.2); L.mark('darts', (0, 1.8, 25.5), 180); L.put('Sight/CardTable', (-6.4, 0, 21.6), 0, .8, Paint='#2a8a50', solid=.6); [seat(L, np.array([-6.4, 0, 21.6]) + pt(2.1, a), a + 180, .5, 'Room/SideChair', Paint='#3a9a50') for a in (30, 90, 150, 210, 270, 330)]; L.put('Starfall/Rug0', (-6.4, .012, 21.6), 0, 1.5, Paint='#2a6a40'); L.put('Starfall/Rug0', (0, .012, 19), 0, 1.2, Paint='#a03a30'); [seat(L, pt(1.3, a) + [0, 0, 19.0], a + 180, .5, 'Room/SideChair', Paint='#c84a30') for a in (45, 135, 225, 315)]; [(L.put('Starfall/TableSet2', (q * 10.2, 0, 7.4), 20, .9, Paint='#ffb050', Cloth='#ffe8c8'), [L.mark('seat', np.array([q * 10.2, 0, 7.4]) + pt(1.0, 65 + 90 * j), 245 + 90 * j, h=.26) for j in range(4)]) for q in (-1, 1)]; [(L.put('Sight/SlotMachine', (6.0 + 1.9 * k, 0, 25.0), 180, solid=.9, Neon=('#ff5ac0*0.9', '#5ae0ff*0.9', '#ffd050*0.9')[k], Glow='#ffe080*0.9')) for k in range(3)]
        L.put('Room/Hearth', (-11.0 + .0, 0, 5.2), 90, Crystal='#ffb050*0.6', solid=.9) if False else None; [L.put('Room/BookShelf%d' % (q > 0), (q * 8.6, 0, 1.4), 0, Glow='#ffd070*0.6') for q in (-1, 1)]; L.put('Room/Couch', (0, 0, 5.4), 0, 1.15, Paint='#c84a30'); seats(L, (0, 0, 5.4), 0, (-.5, .5), .52); L.put('Starfall/Rug1', (0, .012, 9.6), 0, (1.0, 1, 1.4), Cloth='Rug'); [L.put('Room/HangLantern', (x, 6.7, z), 0, 1.3, Glow='#ffc060*1') for x, z in ((-5.4, 9.4), (5.4, 9.4), (0, 14.6), (-6.4, 21.6), (0, 21))]; L.lamp((0, 5, 10), '#ffc080', 15, 1.4); L.lamp((0, 5, 20), '#ffb070', 13, 1.2); L.mark('dice', (0, 0, 19.0), 0); L.put('Room/RoundTable', (0, 0, 19.0), solid=.8)

    # ---- the market arcade's two halves
    for i, floor in ((10, 'MosaicW'), (14, 'Chequer')):
        shell(L, i, 0, Floor=floor, Paper='Cream', Ceil='CeilWood', Trim='Beams')
    L.group = 'MarketA'; dress(L, 10, kind='shop')
    with bay(L, 10):
        stand(L, (-7.4, 0, 11.0), 60, 'Hats & Robes', 0, '#c84a72'); stand(L, (0, 0, 17.4), 180, 'Wands & Staves', 1, '#5a6ad0'); stand(L, (7.4, 0, 11.0), -60, 'Potions & Remedies', 2, '#3a9a58')
        [L.put('Starfall/HatStand', p, k * 60, 1.05, Paint=('#c84a72', '#ffd070', '#5a6ad0')[k], Cloth=('#8a5cf0', '#3a9a92', '#e8604c')[k]) for k, p in enumerate(((-10.6, 0, 14.6), (-10.2, 0, 7.4), (-11.4, 0, 18.4)))]; [L.put('Starfall/WandRack', (x, 2.0 + .1 * k, 25.7), 180, 1.3, Glow=('#ffe080*1', '#8fe0ff*1', '#ff9ae0*1')[k]) for k, x in enumerate((-3.4, 0, 3.4))]; [L.put('Room/PotionCabinet', (half(z) - .4, 0, z), -90, 1.1) for z in (14.4, 17.6)]; [L.put('Room/PotionCabinet', (x, 0, 25.7), 180, 1.1) for x in (7.4, 9.8)]; L.put('Starfall/Vanity', (-9.0, 0, 25.4), 180, Paint='#c84a72'); L.put('Street/JarShelf', (half(8) - .4, 2.6, 8), -90, 1.3, Pot='#5a9ad0')
        L.lamp((0, 5, 9), '#ffd0a0', 15, 1.3); L.lamp((0, 5, 20), '#ffd0a0', 13, 1.2); [L.put('Room/HangLantern', (x, 6.7, z), 0, 1.3, Glow='#ffc060*1') for x, z in ((-5, 8), (5, 8), (0, 14), (-6, 19), (6, 19))]; L.put('Starfall/Wishing', (0, 0, 9.4), 180, .8, Paint='#8a5cf0', Glass='#8fe0ff*0.4', solid=.9); [goods(L, p, k * 50, k, c) for k, (p, c) in enumerate((((-4.6, 0, 6.0), '#c84a72'), ((4.6, 0, 6.0), '#3a9a58'), ((-4.4, 0, 14.0), '#5a6ad0'), ((4.4, 0, 14.0), '#ffb050'), ((-6.8, 0, 20.4), '#c84a72'), ((6.4, 0, 20.8), '#3a9a58')))]; [L.put('Starfall/Rug1', (x, .012, 9.8), 90, (1.5, 1, .8), Cloth='Rug') for x in (-2.6, 2.6)]; [L.put('Street/Sacks%d' % (k % 2), p, k * 50) for k, p in enumerate(((-2.6, 0, 20.6), (2.8, 0, 20.4), (9.6, 0, 4.6)))]
    L.group = 'MarketB'; dress(L, 14, kind='shop', z0=1, z1=2)
    with bay(L, 14):
        stand(L, (-6.4, 0, 12.4), 50, 'Familiars & Pets', 4, '#e8904c'); stand(L, (6.4, 0, 12.4), -50, 'Cards & Curios', 6, '#8a5cf0')
        [L.put('Starfall/PetPerch0', p, k * 40, 1.15, Paint=c) for k, (p, c) in enumerate((((-10.6, 0, 8), '#e8604c'), ((-11.2, 0, 13.6), '#3ab0c0'), ((-9.4, 0, 18.6), '#ffd050'), ((-4.2, 0, 20), '#c84ab0')))]; [L.put('Starfall/PetPerch1', p, k * 80, 1.2, Paint='#e8904c') for k, p in enumerate(((-7.4, 0, 22), (-11.8, 0, 22)))]; L.put('Room/OwlPerch', (-3.0, 0, 6.4), 40); L.put('Room/OwlBody', (-3.0, 1.62, 6.4), 40); L.put('Room/OwlHead', (-3.0, 2.1, 6.4), 30)
        [L.put('Room/BookShelf%d' % (k % 2), (half(z) - .4, 0, z), -90, 1.05, Glow='#c8a0ff*0.8') for k, z in enumerate((7, 9.4, 17.6, 20))]; L.put('Sight/CardCounter', (6.6, 0, 22.6), 180, 1.1, solid=.9); [L.put('Room/Trunk', p, y) for p, y in (((10.4, 0, 24), 200), ((3.4, 0, 24.6), 170))]; L.put('Room/StarChart', (0, 3.6, 25.7), 180, 1.4); [goods(L, p, k * 50, k + 1, c) for k, (p, c) in enumerate((((-1.0, 0, 11.6), '#e8904c'), ((4.8, 0, 6.2), '#8a5cf0'), ((-6.0, 0, 6.0), '#e8904c'), ((-3.6, 0, 16.4), '#3ab0c0'), ((4.2, 0, 17.6), '#8a5cf0'), ((10.0, 0, 14.0), '#c84a72')))]; L.put('Starfall/Rug0', (0, .012, 17.6), 0, 1.4, Paint='#6a48c0'); L.put('Starfall/Rug0', (-7.6, .012, 21.6), 0, 1.2, Paint='#e8904c'); L.lamp((-5, 5, 13), '#ffd0a0', 14, 1.3); L.lamp((6, 5, 16), '#e0b0ff', 14, 1.2); [L.put('Room/HangLantern', (x, 6.7, z), 0, 1.3, Glow='#ffc060*1') for x, z in ((-5, 8), (5, 8), (0, 15), (-6, 20), (6, 20))]; L.put('Room/RoundTable', (0, 0, 17.6), solid=.8); [seat(L, np.array([0, 0, 17.6]) + pt(1.25, a), a + 180, .5, 'Room/SideChair', Paint='#8a5cf0') for a in (0, 120, 240)]

    # ---- the Golden Crumb
    shell(L, 11, 0, Floor='Brick', Paper='Cream', Ceil='CeilWood', Trim='Beams'); L.group = 'Cafe'; dress(L, 11, kind='parlour', z0=1, z1=4)
    with bay(L, 11):
        L.put('Starfall/CakeCase', (0, 0, 17.4), 180, 1.25, Paint='#e87a5a', Glass='#fff0c8*0.35', solid=.95); L.mark('shop', (0, 0, 17.4), 180, label='The Golden Crumb Bakery', index=3); [L.put('Starfall/BreadShelf', (x, 0, 25.6), 180, 1.1, solid=1) for x in (-8.2, -5.2, 5.2, 8.2)]; L.put('Street/Oven', (0, 0, 24.2), 180, 1.4, solid=.9); L.mark('fire', (0, .9, 23.4), 0, size=.6)
        for k, (x, z) in enumerate(((-7.6, 5.0), (0, 4.6), (7.6, 5.0), (-3.8, 8.4), (3.8, 8.4), (-7.8, 11.4), (7.8, 11.4), (0, 12.0), (-9.6, 16.4), (9.6, 16.4))):
            L.put('Starfall/TableSet%d' % (0 if k % 4 else 1), (x, 0, z), k * 20, .95, Paint=('#e87a5a', '#ffd070', '#8fd0a0')[k % 3], Glass='#c8f0ff*0.2'); [L.mark('seat', np.array([x, 0, z]) + pt(1.08, k * 20 + 45 + 90 * j), k * 20 + 225 + 90 * j, h=.5) for j in range(4)]; L.mark('mug', (x + .3, .74, z - .2), 0)
        L.lamp((0, 5, 7), '#ffcf90', 15, 1.5); L.lamp((0, 4, 21), '#ffa060', 12, 1.5); [L.put('Starfall/Rug0', (x, .012, 8.0), 0, 1.25, Paint=c) for x, c in ((-6, '#c85a4a'), (6, '#4a8a6a'))]; [L.put('Green/PotFlowers%d' % (k % 2), (x, 0, z), k * 40, 1.3, Petal=('#ff9ac8', '#ffd070')[k % 2], Pot='#e87a5a', Tuft='#8ed05a') for k, (x, z) in enumerate(((-4.4, 15.4), (4.4, 15.4), (-4.2, 2.2), (4.2, 2.2)))]; L.put('Starfall/SnackCart', (-8.6, 0, 20.6), 150, 1.1, Paint='#e87a5a', Glass='#ffe8b0*0.6', solid=.9); [L.put('Green/HangingBasket', (x, 6.6, 2.4), 0, 1.3, Leaf='#6fc04a', Petal='#ff9ac8', Tuft='#8ed05a') for x in (-7.5, 0, 7.5)]; [L.put('Room/HangLantern', (x, 6.7, z), 0, 1.3, Glow='#ffc060*1') for x, z in ((-5, 9), (5, 9), (0, 14), (-8, 19), (8, 19))]

    # ---- the Fallen Star Inn, its bedrooms upstairs and next door's
    shell(L, 13, 0, Floor='Parquet', Paper='Damask', Ceil='CeilWood', Trim='Beams'); L.group = 'Inn'; dress(L, 13, kind='parlour', skip=((-1, 1), (-1, 2), (-1, 3)))
    with bay(L, 13):
        L.put('Sight/FrontDesk', (0, 0, 18.6), 180, .9, solid=.9, Metal='Gold', Neon='#ffc060*0.7'); L.put('Sight/KeyRack', (0, 0, 25.7), 180, 1.0); L.mark('shop', (3.2, 0, 17.4), 180, label='The Fallen Star Inn', index=5); L.put('Room/GreatHearth', (-half(11) + .3, 0, 11), 90, 1.0, Stone='Stone', solid=.9); L.mark('hearth', (-half(11) + 1.0, 0, 11), 90); L.lamp((-9.4, 2, 11), '#ff9a50', 12, 1.8)
        for p, y, m in (((-6.6, 0, 8.4), -45, 'ArmChair'), ((-6.0, 0, 11), -90, 'Couch'), ((-6.6, 0, 13.6), -135, 'ArmChair')):
            seat(L, p, y, .52, 'Room/' + m, Paint='#8a3a50')
        L.put('Room/HearthRug1', (-8.4, .012, 11)); L.put('Room/TeaTable', (-7.6, 0, 11)); L.put('Room/TallClock', (9.4, 0, 25.6), 180); L.put('Sight/LuggageCart', (7.8, 0, 14.6), 40, Paint='#c84a30', solid=.8); [L.put('Room/Trunk', p, y, solid=.9) for p, y in (((9.6, 0, 12.8), 100), ((10.4, 0, 16.4), 60))]; seat(L, (6.4, 0, 6.4), 200, .52, 'Room/Couch', Paint='#5a6ad0'); L.put('Room/FernUrn', (10.0, 0, 6.0), Leaf='#5cb85c'); L.put('Room/FernUrn', (-10.0, 0, 21.0), Leaf='#5cb85c'); L.put('Starfall/Rug1', (0, .012, 9), 90, (2.6, 1, 1.3), Cloth='Rug'); [(L.put('Room/RoundTable', (x, 0, z), solid=.8), [seat(L, np.array([x, 0, z]) + pt(1.35, a), a + 180, .5, 'Room/SideChair', Paint='#5a6ad0') for a in (30, 150, 270)], L.put('Room/Candlestick', (x, .9, z)), L.mark('mug', (x + .3, .9, z + .2), 0)) for x, z in ((4.8, 10.6), (9.0, 8.8), (4.6, 5.0))]; L.put('Starfall/HatStand', (-3.6, 0, 3.2), 0, Paint='#c84a72', Cloth='#ffd070'); [L.put('Green/PotTopiary%d' % k, (q * 3.4, 0, 17.0), 0, 1.3, Leaf='#58a84c', Pot='#c84a72') for k, q in enumerate((-1, 1))]; seat(L, (9.4, 0, 21.4), 230, .52, 'Room/ArmChair', Paint='#c84a30'); L.lamp((3, 5, 14), '#ffd0a0', 14, 1.2); L.put('Room/Chandelier', (0, 5.8, 10), 0, 1.1, Crystal='#ffe8c0*0.8'); [L.put('Room/Portrait', (half(z) - .34, 3.6, z), -90, 1.2) for z in (8.6, 11.6, 19)]
    for i, tint, name in ((13, '#5a6ad0', 'BedroomA'), (11, '#c84a72', 'BedroomB')):
        shell(L, i, 0, H, Floor='Parquet', Paper='Stars', Ceil='CeilWood', Trim='Beams'); L.group = name
        with bay(L, i, HALL + H):
            L.put('Starfall/GrandBed0', (0, 0, 22.4), 180, 1.25, Cloth=tint, Paint='#ffd070', Paper='Stars', solid=.9); [L.mark('seat', (x, 0, 20.4), 180, h=.95) for x in (-.8, .8)]; [L.put('Room/Nightstand', (q * 2.4, 0, 24.6), 180, 1.2) for q in (-1, 1)]; [L.put('Starfall/GrandBed1', (q * (half(z) - 1.2), 0, z), -q * 90, 1.05, Cloth=tint, Paint='#ff9ac8', solid=.95) for q in (-1, 1) for z in (9.6, 14.6)]; [L.mark('seat', (q * (half(z) - 1.9), 0, z), -q * 90, h=.60) for q in (-1, 1) for z in (9.6, 14.6)]
            L.put('Starfall/Rug0', (0, .012, 13), 0, 1.8, Paint=tint); L.put('Starfall/FloorCushion2', (0, 0, 13), 0, 1.4, Paint='#ffd070', Cloth='#ffe8f0'); [L.mark('seat', pt(1.2, a) + [0, 0, 13], a + 180, h=.3) for a in (0, 90, 180, 270)]; L.put('Starfall/MirrorBig1', (-6.4, 2.2, 25.4), 180); L.mark('mirror', (-6.4, 2.2, 25.36), 0, w=2.4, h=3.4, group=name); L.put('Starfall/Vanity', (6.8, 0, 25.4), 180, Paint=tint); L.mark('lampswitch', (2.0, 1.5, 1.2), 0, group=name); L.lamp((0, 4.6, 13), '#ffb880', 15, 1.1); L.mark('lock', (0, 0, .5), 180, group=name); [L.put('Starfall/LanternString', (x, 7.0, z), 0, .8, Glow='#ffd890*0.9') for x, z in ((-5, 7), (5, 7), (-4, 18), (4, 18))]; [L.put('Starfall/Curtain2', (q * 9.0, 6.2, 25.4), 180, (1.3, 1.5, 1), Cloth=tint) for q in (-1, 1)]; [L.put('Room/WritingDesk', (q * 5.6, 0, 18.6), 180 + q * 20, Glow='#ffd070*0.8', solid=.9) for q in (-1, 1)]; [seat(L, (q * 5.4, 0, 17.6), q * 20, .5, 'Room/SideChair', Paint=tint) for q in (-1, 1)]; [L.put('Room/Trunk', (q * 1.1, 0, 19.2), 0, .95, solid=.9) for q in (-1, 1)]; [L.put('Room/CoatStand', (q * 8.4, 0, 3.6), 0, Paint=tint) for q in (-1, 1)]; [seat(L, (q * 3.6, 0, 5.4), q * 24, .52, 'Room/ArmChair', Paint='#8a5cf0') for q in (-1, 1)]; L.put('Room/TeaTable', (0, 0, 6.2)); L.put('Starfall/Rug1', (0, .012, 5.6), 0, 1.5, Cloth='Rug'); [L.put('Room/BookShelf%d' % k, (q * (half(20) - .5), 0, 20), -q * 90, Glow='#ffd070*0.6') for k, q in enumerate((-1, 1))]; [L.put('Room/FernUrn', (q * 9.8, 0, 23.4), 0, .9, Leaf='#5cb85c') for q in (-1, 1)]

    # ---- the sleepover loft, the den
    shell(L, 14, 3, H, Floor='Planks', Paper='Stars', Ceil='Stars', Trim='Gold'); L.group = 'Sleepover'
    with bay(L, 14, HALL + H):
        for k in range(17):
            a = k * 137.5; r = 1.6 + 6.4 * math.sqrt((k + .5) / 17); p = pt(r, a) + [0, 0, 13.4]; L.put('Starfall/FloorCushion%d' % (k % 3), p, a, 1.25, Paint=('#ff9ac8', '#8fd0ff', '#ffd070', '#b08aff')[k % 4], Cloth=('#ffe8c8', '#c8f0e0')[k % 2]); L.mark('seat', p, a + 180, h=.28)
        L.put('Starfall/Rug0', (0, .012, 13.4), 0, 3.6, Paint='#3a2a80'); [L.put('Room/Cloud', (-7 + k * 3.4, 4.7 + (k % 2) * .5, 7 + (k * 5.7) % 14), k * 50, 1.1, loose=True, name='Cloud', Paint='#ffe0f4') for k in range(5)]; [L.put('Starfall/LanternString', (x, 5.8, z), 0, .62, Glow=c) for x, z, c in ((-6, 9, '#ff9ac8*0.9'), (6, 9, '#8fd0ff*0.9'), (-7, 18, '#ffd070*0.9'), (7, 18, '#b0ffc0*0.9'), (0, 21, '#ffd070*0.9'))]; L.put('Starfall/MoonSeat', (0, 0, 23.6), 180, 1.2, Glow='#ffe890*0.8'); L.mark('seat', (0, .6, 23.4), 180, h=.62); [L.put('Starfall/GrandBed1', (q * 6.6, 0, 24.9), 180, Cloth='#6a5ad0', Paint='#ff9ac8') for q in (-1, 1)]; L.lamp((0, 4.8, 13), '#c8a8ff', 16, 1.0); L.mark('lampswitch', (2.0, 1.5, 1.2), 0, group='Sleepover'); L.mark('lock', (0, 0, .5), 180, group='Sleepover')
    shell(L, 10, 1, H, Floor='Parquet', Paper='Ivy', Ceil='CeilWood', Trim='Beams'); L.group = 'Den'
    with bay(L, 10, HALL + H):
        L.put('Room/GreatHearth', (0, 0, 25.6), 180, 1.05, Stone='Stone', solid=.9); L.mark('hearth', (0, 0, 24.8), 180); L.lamp((0, 2.2, 22), '#ff9a50', 14, 1.9); [seat(L, pt(4.4, a) + [0, 0, 20.6], a + 180, .52, 'Room/Couch' if a % 90 == 0 else 'Room/ArmChair', Paint='#3a7a58') for a in (90, 135, 180, 225, 270)]; L.put('Room/HearthRug1', (0, .012, 20.4), 0, 1.3); L.put('Room/TeaTable', (0, 0, 19.6)); [L.put('Starfall/Bookwall%d' % (k % 2), (q * (half(z) - .4), 0, z), -q * 90, Paint='#3a9a92', solid=.9) for k, (q, z) in enumerate(((-1, 7), (1, 7), (-1, 13), (1, 13)))] if False else [L.put('Room/BookcaseBig%d' % (k % 2), (q * (half(z) - .4), 0, z), -q * 90, 1, Glow='#ffd070*0.6', solid=.9) for k, (q, z) in enumerate(((-1, 6.6), (1, 6.6), (-1, 12.6), (1, 12.6)))]
        L.put('Starfall/MirrorBig0', (0, 2.4, 1.05), 0, .7) if False else None; L.put('Room/RoundTable', (0, 0, 9), solid=.8); [seat(L, pt(1.3, a) + [0, 0, 9], a + 180, .5, 'Room/SideChair', Paint='#c84a30') for a in (0, 90, 180, 270)]; L.mark('lampswitch', (2.0, 1.5, 1.2), 0, group='Den'); L.mark('lock', (0, 0, .5), 180, group='Den'); L.lamp((0, 5, 9), '#ffd0a0', 12, .9)

    # ---- the studio, the sky bar, the music room
    shell(L, 7, 0, H, Floor='Planks', Paper='Cream', Ceil='CeilWood', Trim='Beams'); L.group = 'Studio'; dress(L, 7, HALL + H, 'parlour')
    with bay(L, 7, HALL + H):
        [L.put('Starfall/Easel', (x, 0, z), y, solid=.6) for x, z, y in ((-7.6, 8, 60), (-8.4, 13, 90), (-7.6, 18, 120), (7.6, 8, -60), (8.4, 13, -90), (7.6, 18, -120))]; [seat(L, (x, 0, z), y, .62, 'Room/Stool') for x, z, y in ((-5.8, 8.9, 240), (-6.4, 13, 270), (-5.8, 17.1, 300), (5.8, 8.9, 120), (6.4, 13, 90), (5.8, 17.1, 60))]; [(L.put('Starfall/InkStand', (x, 0, 13), 0, 1.1, Paint=c), L.mark('pens', (x, 0, 13), 0)) for x, c in ((-1.4, '#4fae6a'), (1.4, '#e87a5a'))]; [L.put('Room/ChalkBoard', (x, 3.2, 25.6), 180) for x in (-6, 6)]; [L.put('Room/JarShelf' if False else 'Street/JarShelf', (q * (half(5) - .35), 2.6, 5), -q * 90, 1.4, Pot=c) for q, c in ((-1, '#e87a5a'), (1, '#5a9ad0'))]; L.lamp((0, 5, 9), '#fff0d8', 15, 1.4); L.lamp((0, 5, 19), '#fff0d8', 14, 1.3); L.put('Starfall/Rug0', (0, .012, 13), 0, 1.7, Paint='#e8904c'); [L.put('Room/ScrollBasket', (x, 0, 24.6), 30, 1.2) for x in (-1.2, 1.0)]; L.put('Room/Bust', (0, 0, 23.6), 180, 1.2)
    shell(L, 17, 2, H, Floor='Chequer', Paper='Stars', Ceil='Stars', Trim='Gold'); L.group = 'SkyBar'; dress(L, 17, HALL + H, 'parlour')
    with bay(L, 17, HALL + H):
        L.put('Sight/BarBack', (-3.1, 0, 25.6), 180, 1.05); L.put('Sight/BarBack', (0, 0, 25.6), 180, 1.05); L.put('Sight/BarBack', (3.1, 0, 25.6), 180, 1.05); L.mark('bar', (0, 0, 22.4), 180, w=9); [seat(L, (-3.9 + 1.3 * k, 0, 20.9), 0, .78, 'Room/BarStool') for k in range(7)]; [L.mark('mug', (-3 + 2 * k, 1.2, 22.3), 0) for k in range(4)]
        for k, (x, z) in enumerate(((-7.6, 8), (7.6, 8), (-8.4, 15), (8.4, 15))):
            L.put('Starfall/TableSet1' if False else 'Room/RoundTable', (x, 0, z), solid=.8); [seat(L, np.array([x, 0, z]) + pt(1.4, a), a + 180, .52, 'Room/TubChair', Paint=('#5a6ad0', '#c84a72')[k % 2]) for a in (45, 135, 225, 315)]; L.put('Room/Candlestick', (x, .88, z), 0, 1.2)
        L.put('Starfall/SkyModel', (0, 5.0, 12), 0, .55, loose=True, name='Spin', Glow='#ffe080*1', Paint='#8a5cf0'); L.put('Starfall/Rug0', (0, .012, 12), 0, 1.6, Paint='#24408a'); L.lamp((0, 4.6, 12), '#a0b0ff', 16, 1.2); L.lamp((0, 3.6, 23), '#ffc080', 11, 1.4); L.put('Starfall/MirrorBig0', (0, 2.3, 1.1), 0, .8) if False else None
    shell(L, 17, 3, 0, Floor='Parquet', Paper='Damask', Ceil='Stars', Trim='Gold'); L.group = 'Music'; dress(L, 17, kind='parlour', z0=4, z1=6)
    with bay(L, 17):
        L.box((0, .3, 22.6), (18, .6, 6.2), name='Dais'); L.put('Starfall/Rug1', (0, .62, 22.4), 0, (3.0, 1, 1.6), Cloth='Rug'); L.mark('dais', (0, 0, 22.6), 0, w=18, d=6.2, h=.6)
        with L.at((0, .6, 0)):
            L.put('Sight/Piano', (-6.0, 0, 22.6), 150, solid=.9); seat(L, (-5.3, 0, 21.2), -30, .6, 'Room/Stool'); L.put('Sight/ReedOrgan', (6.4, 0, 23.6), 200, 1.2, solid=.9); [L.put('Starfall/Drum', (x, 0, 23.4), k * 40, 1.0, Paint='#c84a72') for k, x in enumerate((1.6, 2.8, 4.0))]; L.put('Starfall/Chimes', (-1.4, 0, 22.4), 180, solid=.7); L.mark('chimes', (-1.4, 0, 22.4), 180)
        L.put('Starfall/DiscoStar', (0, 5.6, 11), 0, 1.5, loose=True, name='Spin', Crystal='#ff9ae8*0.8'); L.mark('dance', (0, 0, 11), 0, r=6.4); [seat(L, (q * (half(z) - 1.6), 0, z), -q * 90, .52, 'Room/Couch', Paint='#8a5cf0') for q in (-1, 1) for z in (5.6, 10.4, 15.2)]; [L.put('Room/Sconce', (q * (half(z) - .6), 3.4, z), -q * 90, 1.4, Crystal='#ffd890*1') for q in (-1, 1) for z in (8, 13)]; L.lamp((0, 5.4, 11), '#ff9ad8', 15, 1.4); L.lamp((0, 4.6, 22), '#ffd090', 12, 1.4)

    # ---- the library: two bays run together, two storeys of books
    L.group = 'Library'
    for i in (22, 23):
        shell(L, i, 4, Floor='Parquet', Paper='Cream', Ceil='CeilWood', Trim='Beams')
        with bay(L, i):
            for k, x in enumerate((-10.3, -5.1, 5.1, 10.3)):
                L.put('Starfall/Bookwall%d' % ((k + i) % 2), (x, 0, 25.7), 180, solid=.95, Paint=('#c84a72', '#3a9a92')[i % 2])
            for q in (-1, 1):
                for k, z in enumerate((4.6, 10.0, 15.4, 20.8)):
                    L.put('Starfall/Bookwall%d' % ((k + (q > 0)) % 2), (q * (half(z) - .4), 0, z), -q * 90, (1, 1, 1), solid=.95, Paint=('#c84a72', '#3a9a92')[k % 2]); L.put('Room/BookcaseBig%d' % (k % 2), (q * (half(z) - .4), H, z), -q * 90, 1, Glow='#ffd070*0.5')
            L.put('Room/OfficeWindow' if False else 'Room/TallClock', (0, 0, 25.6), 180, 1.3)
            for z in (9, 15):
                for x in (-3.4, 3.4):
                    L.put('Room/RoundTable', (x, 0, z), 0, 1.15, solid=.8); [seat(L, np.array([x, 0, z]) + pt(1.45, a), a + 180, .5, 'Room/SideChair', Paint='#3a7a58') for a in (0, 90, 180, 270)]; L.put('Room/OpenBook', (x + .1, 1.0, z), 30, Paint='#c84a30'); L.put('Room/Candlestick', (x - .4, 1.0, z + .2))
            L.put('Starfall/Rug1', (0, .012, 12), 90, (2.9, 1, 3.0), Cloth='Rug'); L.put('Room/Chandelier', (0, 11.4, 12), 0, 2.0, Crystal='#ffe8c0*0.8'); L.lamp((0, 9.6, 12), '#ffd8a0', 18, 1.6); L.lamp((0, 3.4, 20), '#ffc890', 11, 1.2)
    with bay(L, 23):
        L.mark('npc', (-3.6, 0, 20.6), 180, key='Wren'); L.mark('point', (4.2, 0, 21.4), 180, key='SpellTome')
    with bay(L, 22):
        L.mark('point', (4.4, 0, 21.2), 180, key='OldRoster')
        for q in (-1, 1):
            seat(L, (q * 2.2, 0, 21.4), 180 - q * 30, .52, 'Room/ArmChair', Paint='#8a3a50')

    # ---- the welcome hall, over the south gate: where you arrive
    shell(L, 12, 3, H, Floor='MosaicW', Paper='Stars', Ceil='Stars', Trim='Gold'); L.group = 'Welcome'
    with bay(L, 12, HALL + H):
        for x, k, y in ((-9.4, 'rules', 55), (-5.2, 'clock', 25), (5.2, 'players', -25), (9.4, 'credits', -55)):
            z = 21.4 if abs(x) > 8 else 24.4; L.put('Starfall/BoardBig', (x, 2.7, z), 180 + y * -1 if False else 180 + (-y), 1.15); L.mark('board', (x, 2.7, z), 180 - y, what=k)
        L.put('Starfall/Lectern2', (0, 0, 17.0), 180, 1.25, Paint='#5a6ad0', solid=.8); L.mark('board', (0, 3.7, 25.2), 180, what='guide'); L.put('Starfall/BoardBig', (0, 3.7, 25.3), 180, (1.1, 1.1, 1)); L.put('Starfall/MirrorBig1', (-half(8) + .5, 2.3, 8), 90, 1.1); L.put('Starfall/MirrorBig1', (half(8) - .5, 2.3, 8), -90, 1.1); L.mark('mirror', (-half(8) + .55, 2.3, 8), 270, w=2.64, h=3.74, group='Welcome'); L.mark('mirror', (half(8) - .55, 2.3, 8), 90, w=2.64, h=3.74, group='Welcome')
        [seat(L, pt(3.6, a) + [0, 0, 12], a, .52, 'Room/Couch', Paint=('#c84a72', '#5a6ad0')[k % 2]) for k, a in enumerate((60, 120, 240, 300))]; L.put('Castle/Planter', (0, 0, 12), 0, 1.5, Leaf='#6fc04a', Petal='#ff9ac8', Tuft='#8ed05a', solid=.9); L.put('Starfall/SkyModel', (0, 5.2, 13.4), 0, .62, loose=True, name='Spin', Glow='#ffe080*1', Paint='#8a5cf0'); L.lamp((0, 5, 12), '#ffe0b0', 17, 1.5); L.lamp((0, 4, 22), '#ffd0a0', 13, 1.3); L.put('Room/Trunk', (10.6, 0, 14.6), 250, 1.2); L.mark('settings', (6.8, 1.7, 1.3), 0)
        L.mark('spawn', (0, 0, -4.2), 180); L.mark('npc', (3.4, 0, -5.6), 150, key='Bramwell')
    L.mark('keep', pt(R_ROOM, 0, GALLERY), 180); L.mark('npc', pt(54, 182, GARDEN), 0, key='Herald')
    for k, a in enumerate((12, 102, 192, 282)):
        L.mark('orb', pt(77.7, a, HALL), 0, mana=k % 2); L.mark('orb', pt(36.8, a + 40, GARDEN), 0, mana=(k + 1) % 2)


def goods(L, p, yaw, k, paint='#c84a72'):
    """A market table heaped with something, baskets and jars at its feet."""
    with L.at(p, yaw):
        L.put(('Room/RoundTable', 'Sight/CheckerTable', 'Room/RoundTable', 'Sight/ShopCounter')[k % 4], (0, 0, 0), 0, 1.15, solid=.85, Paint=paint, Crystal='#8fd0ff*0.5'); r = [('Street/Basket%d' % ((k + j) % 5), pt(.95 + .2 * (j % 2), 50 + 95 * j)) for j in range(3)] + [('Street/Jar%d' % ((k + j) % 3), pt(1.25, 100 + 160 * j)) for j in range(2)]
        for j, (m, q) in enumerate(r):
            L.put(m, q, j * 70, 1.1, Paint=paint, Pot=('#5a9ad0', '#e8a04c', '#8a5cf0')[j % 3], Glow='#ffd070*0.5')
        if k % 4 != 3:
            [L.put(m, (x, .98, z), y, sc, Paint=c, Pot=c, Petal='#ff9ac8', Tuft='#8ed05a', Leaf='#6fc04a', Cap=c) for m, x, z, y, sc, c in ((('Room/Bottle0', -.3, .1, 0, 1.1, '#e8604c'), ('Room/Bottle2', 0, -.2, 40, 1.1, '#5ab0e0'), ('Room/Bottle3', .28, .12, 90, 1.1, '#8fd05a')), (('Room/Tome', -.2, .1, 30, .6, '#5a6ad0'), ('Room/OpenBook', .25, -.1, 200, .9, '#c84a72')), (('Green/PotFlowers0', 0, 0, 0, .62, '#ffb050'), ('Room/Candlestick', .4, .2, 0, 1, '#ffffff')))[k % 4 % 3]]


def stand(L, p, yaw, label, index, paint):
    """A shop's stand in the market: its counter with an awning over, its name, where you click to buy."""
    with L.at(p, yaw):
        L.put('Castle/Stall%d' % (index % 3), (0, 0, 0), 0, 1.25, solid=.9, Paint=paint); L.mark('shop', (0, 0, .3), 0, label=label, index=index)


def layout():
    L = Lay('Starfall'); look(L); island(L); tree(L); ring(L); commons(L); grotto(L); gardens(L); treetops(L); walks(L); rooms(L)
    return L
