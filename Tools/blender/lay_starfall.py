"""World 1's hub: Starfall Castle, laid out. Six levels round one great tree (see props_starfall.py for the pieces and the heights).

Bearings: 0 = north, clockwise; a bay of the ring castle is 15 degrees, bay 0 at north. The map, the heights and everything the game needs to know
(where a professor stands, where a gate's tunnel starts) come from here too: see marks() and town_map()."""
import math

import numpy as np

import props_stairs as st
import props_starfall as sf
from hublay import Lay, rot
from props_starfall import CANOPY, COMMONS, GALLERY, GARDEN, GROTTO, H, HALL, NEST, R_ARC, R_BACK, R_PROM, R_ROOM, UPPER, half, off, pt

SCHOOLS = dict(Fire='#e8542c', Ice='#7cc8f0', Storm='#8a5ce0', Life='#5cb85c', Death='#5a6a62', Myth='#e8c040', Balance='#d0905a')
# what each bay of the ring is (on the ground), and what's upstairs
BAYS = {0: 'Mirrors', 1: 'Observatory', 2: 'Fire', 3: 'Theatre', 4: 'Ice', 5: 'Storm', 6: 'Gate', 7: 'Games', 8: 'Life', 9: 'Gate', 10: 'Market', 11: 'Cafe', 12: 'Gate', 13: 'Inn', 14: 'Market', 15: 'Gate', 16: 'Balance', 17: 'Music', 18: 'Gate', 19: 'Myth', 20: 'Death', 21: 'Gate', 22: 'Library', 23: 'Library'}
UPSTAIRS = {0: 'Welcome', 12: 'Kettle', 13: 'Bedrooms', 14: 'Sleepover', 10: 'Den', 11: 'Bedrooms', 7: 'Studio', 17: 'SkyBar'}
TALL = ('Theatre', 'Library', 'Observatory')
PAPER = {0: 'Stars', 1: 'Stars', 2: 'Soot', 3: 'Damask', 4: 'Snow', 5: 'Stars', 7: 'Damask', 8: 'Ivy', 13: 'Damask', 17: 'Damask', 19: 'Damask', 20: 'Cave'}         # the walls indoors (cream where it isn't said)
UPPAPER = {0: 'Stars', 1: 'Stars', 3: 'Damask', 10: 'Ivy', 11: 'Damask', 12: 'Damask', 13: 'Stars', 14: 'Stars', 17: 'Stars'}
SPIRALS = {4: (0, 1), 10: (1, 1), 14: (2, -1), 20: (3, -1)}             # the bays with a stair tower by them: which tower, and before which of the arcade's side arches (the middle one's the room's own way in)
UPWAY = {4: ('the Studio, and a bridge to the tree', ('Upper gallery', 'a bridge to the treetops')), 10: ('the Den, Seaglass and Starling', ('Roof gardens', 'and the upper gallery')), 14: ('the Sleepover, Moonrise, Rosewood', ('Roof gardens', 'and the upper gallery')), 20: ('the Sky Bar, and a bridge to the tree', ('Upper gallery', 'a bridge to the treetops'))}          # what each comes out by
TOWER = 7.19, -11.39                           # where one stands in its bay: how far to that side, how far out from the front wall (its doors touch the galleries' edges)
GATES = {180: 'SunpetalGardens', 270: 'LanternRow', 90: 'TidewatchDocks', 135: 'KilnStreet', 225: 'ThornhollowGrove', 315: 'HollowKeep'}
WATER = GARDEN - .55
GARDENS = range(8, 17)                          # bays with a roof garden instead of more storeys


def storeys(i):
    """How many storeys stand over the ground floor's (0 = just the gallery's)."""
    if i in GARDENS:
        return 1
    return 5 if i in (23, 0, 1) else 4 if i in (21, 22, 2, 3) else 3 if i in (19, 20, 4, 5) else 2


# a floor, a wallpaper (and a ceiling, some of them) for every room: Tools/make_rooms.py draws them; metres to a repeat
OWN = dict(SuitFloor=3.6, StaveFloor=4.4, ReadFloor=3.6, BookCarpet=4.0, TeaTiles=2.7, BerryTiles=2.8, InnBoards=2.2,
             LeafFloor=3.6, SplashBoards=3.6, HexGlass=3.4, StormSlate=4.2, CryptFlags=4.2, SunMoonTiles=3.0, ScaleMosaic=3.2,
             StarChart=5.0, Cobbles=3.0, ClayTiles=3.0, DreamCarpet=4.4, LoomRug=3.6, SuitPaper=3.2, BerryPaper=3.2,
             HushPaper=3.6, HarpPaper=3.8, QuillPaper=3.6, MapPaper=5.0, TeaPaper=3.6, PeachStripe=3.6, FeatherPaper=3.6,
             SwatchPaper=3.6, BubblePaper=4.0, SheepPaper=4.2, CrestPaper=3.6, SwanPaper=4.0, BoltPaper=4.0, GhostPaper=3.6,
             BeastPaper=3.4, DunePaper=4.6, FernPaper=4.0, RosePaper=3.6, ShellPaper=3.8, DawnSky=7.0, PleatSky=4.0,
             Aurora=8.0, AwningCloth=3.4, MoonRug=3.6, RoseParquet=3.4, TideFloor=3.8, NestFloor=2.4, MoonPaper=3.6, StarlingPaper=3.8)
CEILS = dict(CeilRose='#f0b4a8', CeilMint='#b8ccaa', CeilSky='#aebcd0', CeilWalnut='#b0825e', CeilCream='#ecd0ac', CeilMoss='#a8a87c', CeilPlum='#c88a90')          # (boards overhead, each lot washed another colour)

# Every room's own timber (its beams, posts, wainscot, the edges of its floors): bare wood of some kind, or painted; and the boards of its steps and lofts, washed to go with it.
WOODS = dict(ClassFire='-#94625a', ClassIce='#d6e8f8', ClassStorm='#6a74b4', ClassLife='-#d8d088', ClassMyth='#d8783a', ClassDeath='#56685e', ClassBalance='#dcc08a', Mirrors='#efe4f6', Observatory='#46549a', Theatre='#6e2230', Games='#7e3444',
             MarketA='#7fb4b0', MarketB='#e2b04c', Cafe='#fbe4da', Inn='-#c08a5c', Music='#5a3870', LibraryA='-#e89a78', LibraryB='-#c8b494', Welcome='#f2e2c0', Kettle='#eeb070', Suites13='-#e88a7a', Suites11='#a4c4bc', Sleepover='#b8a2e6',
             Den='-#b8b06c', Studio='#f8f2e4', SkyBar='#3a3c78')
DECKS = dict(Observatory='#94a0d8', Games='#d89468', MarketA='#c0ccbc', MarketB='#ecbc7c', Cafe='#f6c8b0', Inn='#bc8860', Music='#a878a0', LibraryA='#dc9a74', LibraryB='#c4a888', Welcome='#eec896', Kettle='#f4bc7c', Suites13='#d8948a', Suites11='#b0c4b8',
             Studio='#f4e6d0', SkyBar='#8486c4', Sleepover='#c8b0e8', Den='#b0a068', ClassIce='#c8dcec', ClassStorm='#98a0d0', ClassMyth='#e0a070', ClassDeath='#8c9c94', ClassBalance='#e8cc98')


def look(L):
    for k, c in WOODS.items():
        L.tile('Beams' + k, 'Street/Timber' if c[0] == '-' else 'Rooms/PaintTimber', c.lstrip('-'), 1.6 if c[0] == '-' else 2.2)
    for k, c in DECKS.items():
        L.tile('Planks' + k, 'Hub/Decking', c, 3.0)
    for k, m in OWN.items():
        L.tile(k, 'Rooms/' + k, '#ffffff', m, *((.22,) if k in ('HexGlass', 'Aurora') else ()))
    for k, c in CEILS.items():
        L.tile(k, 'Hub/Decking', c, 3.0)
    L.tile('Castle', 'Hub/CastleStone', '#ffffff', 3.6); L.tile('Trim', 'Hub/Marble', '#fbe6cc', 2.8); L.tile('Stone', 'Hub/CastleStone', '#e0cde2', 3.2); L.tile('Violet', 'Hub/FishScale', '#8a5cf0', 3.4); L.tile('Rose', 'Hub/FishScale', '#e0608e', 3.4); L.tile('Teal', 'Hub/FishScale', '#3ea8a0', 3.4)
    [L.tile('Stair' + n, 'Street/Stucco', c, 2.8) for n, c in zip(st.NAMES, ('#8f9cff', '#ffd45e', '#ff94bc', '#c496ff'))]; L.tile('StairGold', 'Street/Stucco', '#ffd040', 2.0, .22)
    L.tile('Midnight', 'Hub/FishScale', '#4a52b8', 3.4); L.tile('Sunny', 'Hub/FishScale', '#ffcc48', 3.4); L.tile('Amber', 'Hub/FishScale', '#ff9c3a', 3.4); L.tile('SnailSkin', 'Street/Stucco', '#ffd2ac', 3.4)
    L.tile('Bark', 'Rooms/GreatBark', '#cfae9c', 5.0); L.tile('LeafPink', 'Hub/Foliage', '#ffa6cc', 4.0, .10); L.tile('LeafLilac', 'Hub/Foliage', '#cfa6ff', 4.0, .10); L.tile('LeafGold', 'Hub/Foliage', '#ffdc94', 4.0, .10); L.tile('LeafGreen', 'Hub/Foliage', '#8fd860', 3.0); L.tile('LeafRoom', 'Hub/Foliage', '#74b058', 2.6)
    for k, c in enumerate(('#8ed46a', '#a0d058', '#84cc78')):
        L.tile('LeafRoof%d' % k, 'Hub/Foliage', c, 1.7)
    L.tile('Grass', 'Terrain/Grass', '#b0cc88', 3.4); L.tile('Rock', 'Terrain/MountainRock', '#c79a86', 6.0); L.tile('Cave', 'Terrain/MountainRock', '#8a78b0', 5.0); L.tile('CavePave', 'Terrain/Flagstone', '#a08cc0', 3.6); L.tile('Bed', 'Terrain/Dirt', '#6f9a8c', 4.0); L.tile('Hedge', 'Street/Hedge', '#4fa04a', 1.8); L.tile('Pave', 'Hub/RingPave', '#f2dcc6', 2.8); L.tile('RingUV', 'Hub/RingPave', '#f6e2cc', 0); L.tile('MosaicUV', 'Hub/StarMosaic', '#ffffff', 0); L.tile('Planks', 'Hub/Decking', '#e2b48a', 3.0); L.tile('PlanksUV', 'Hub/Decking', '#e2b48a', 0); L.tile('Beams', 'Street/Timber', '#cf9a6c', 1.6)
    L.tile('CeilWood', 'Hub/Decking', '#d8ac84', 3.0); L.tile('Parquet', 'Hub/Parquet', '#f0c8a0', 3.2); L.tile('Chequer', 'Hub/Chequer', '#ffffff', 4.0); L.tile('Brick', 'Hub/Herringbone', '#ffffff', 2.6); L.tile('MosaicW', 'Hub/StarMosaic', '#ffffff', 3.2); L.tile('Stars', 'Hub/StarPaper', '#ffffff', 3.0); L.tile('Damask', 'Hub/Damask', '#ffffff', 2.6); L.tile('Cream', 'Street/Stucco', '#f6e4c8', 3.2); L.tile('Ivy', 'Hub/Ivy', '#ffffff', 4.0); L.tile('Gold', 'Street/Metal', '#ffcf5a', 2.0, .12); L.tile('Water', 'Hub/Ripple', '#6fd0f0', 3.0, .25)
    for k in SCHOOLS:
        L.tile('Banner' + k, 'School/Banner' + k, '#ffffff', 0); L.tile('Carpet' + k, 'School/Carpet' + k, '#ffffff', 0)
    L.tile('Sand', 'Terrain/DesertSand', '#f0d8a0', 3.0); L.tile('Snow', 'Terrain/MountainSnow', '#e6f2ff', 4.0); L.tile('Soot', 'Hub/SootBrick', '#e8b0a0', 3.0); L.tile('Rug', 'Hub/Woven', '#ffffff', 3.0)
    L.wear(Wall='Castle', Roof='Violet', Trim='Trim', Stone='Stone', Gold='Gold', Cloth='Rug', Bark='Bark', Leaf='#68a84c', Grass='Grass', Rock='Rock', Water='Water', Pave='Pave', Mosaic='MosaicUV', Ring='RingUV', Floor='Parquet', Paper='Cream', Wood='Beams', Bed='Bed', Hedge='Hedge', Ceil='CeilWood', Glass='#ffd890*0.55', Glow='#ffd070*0.8', Crystal='#8fd0ff*0.5', Paint='#8a5cf0', Fabric='#c84a72', Flame='#ffb050*0.9', Petal='#ff9ac8', Tuft='#7cc850', Cap='#e8604c', Pot='#d88a5c', Neon='#ff8ad0*0.8', Globe='#ffd890*0.9', Pool='#6fd0f0', Ball='#8fd0ff*0.4')
    L.wear(Plank='Planks', Roof2='Rose')                         # (the rest of what broad things wear: props_broad.py)
    L.wear(Rock='#b8a8b0', Cloth='#c84a72'); L.wear(Step='Planks', Side='Stone', Deck='Planks', Floor2='Parquet', Paper2='Cream')
    L.tile('LightFloor', 'Hub/Chequer', '#ffb0f0', 2.4, .35); L.tile('Quilt', 'Hub/Woven', '#ffd8f0', 2.2); L.tile('Velvet', 'Hub/Damask', '#a83048', 2.2); L.tile('Lava', 'Terrain/MountainRock', '#ff7a30', 2.6, .9); L.tile('IceTile', 'Hub/Ripple', '#a8e4ff', 3.4, .12); L.tile('SnowSide', 'Hub/CastleStone', '#cfe6ff', 3.2); L.tile('Earth', 'Terrain/Dirt', '#b88a64', 2.6); L.tile('SunFloor', 'Hub/Marble', '#ffdc8c', 3.0); L.tile('MoonFloor', 'Hub/Marble', '#8fa6e0', 3.0); L.tile('StarFloor', 'Hub/StarPaper', '#8a7ad0', 4.2)


def hour(L):
    """Where the sun stands in the sky over the castle: low and to the left of the great tree as you arrive under the keep and look south, and clear of the roofs from
    most of the gardens. (Its light comes from the same side, higher up: HubLight's own.)"""
    L.say('skysun', '143,21')


def bay(L, i, y=HALL):
    return L.at(pt(R_ROOM, i * 15, y), i * 15)


def island(L):
    L.group = 'Island'
    for k in range(8):
        L.put('Starfall/Ground%d' % k, solid=True); L.put('Starfall/Outer%d' % k, solid=True); L.put('Starfall/Cliff%d' % k, scale=(1.00016, 1, 1.00016), solid=True)
    for k in (0, 90, 180, 270):
        L.put('Starfall/CommonsStair', yaw=k); m, t, z = sf.ramped(33, COMMONS, 40, GARDEN, k, 8.0); L.box(m - [0, .17, 0], z, turn=t, name='StairWalk'); [L.box(pt(36, k, 3.2) + pt(q * 5.0, k + 90), (1.8, 5, 8.6), yaw=k, name='StairSide') for q in (-1, 1)]
    for k in range(8):
        if k in (0, 4):
            continue
        L.put('Starfall/PromStair', yaw=k * 45); m, t, z = sf.ramped(69.6, GARDEN, 73.6, HALL, k * 45, 7.0); L.box(m - [0, .17, 0], z, turn=t, name='StairWalk')
    for b in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5):
        L.put('Starfall/SeaWall', yaw=b, solid=True); [seats(L, pt(132.3, b + a, HALL), b + a + 180, (-.9, .9), .55) for a in sf.SEATS_SEA[::2]]
    for b in GATES:
        L.put('Starfall/Causeway', yaw=b, solid=True); L.mark('gate', pt(136, b, HALL), b, key=GATES[b])
    for k in range(8):
        L.put('Starfall/CanalWater', (0, WATER, 0), k * 45); L.put('Starfall/CanalBridge', (0, GARDEN, 0), k * 45, np.array([1 if k % 2 == 0 else .72, 1, 1]), solid=True)
    for b in (0, 180):
        L.put('Starfall/GrandStair', yaw=b, solid=True); m, t, z = sf.ramped(60, GARDEN, 82, GALLERY, b, 9.0); L.box(m - [0, .15, 0], z, turn=t, name='StairWalk')


def tower(i):
    """Where bay i's stair tower stands."""
    q = SPIRALS[i][1]; b = math.radians(i * 15); return pt(90 + TOWER[1], i * 15) + np.array([math.cos(b), 0, -math.sin(b)]) * q * TOWER[0]


def tree(L):
    L.group = 'Tree'; L.put('Starfall/Tree', solid=True); L.put('Starfall/Limbs'); L.put('Starfall/RootStair'); [L.put('Starfall/TreeStair%d' % i, Wood='Planks') for i in (0, 1)]; [L.put('Starfall/TreeWalk%d' % i, solid='only') for i in (0, 1)]; [L.put('Starfall/CanopyDeck%d' % i, solid=True, Wood='PlanksUV') for i in range(4)]; L.put('Starfall/CrowNest', solid=True, Wood='PlanksUV'); [L.put('Starfall/GrottoStair%d' % i, solid=True) for i in (0, 1)]
    a = st.STEPS_IN; L.put('Hall/TreeGate', pt(19.1, a, COMMONS), a, solid=None)
    for p in (pt(19.1, a, COMMONS + 3.05) + pt(.07, a), pt(19.1, a, COMMONS + 3.05) - pt(.07, a)):
        o = math.hypot(p[0], p[2]) > 19.1; [L.mark('sign', p + [0, h, 0], a + (180 if o else 0), text=x, size=z, bare=1) for x, h, z in (((('The Treetops', .08, .34), ('and the crow\'s nest', -.15, .19)) if o else (('The Commons', 0, .34),)))]
    for m, b, r, y, w in ((0, 290.0, 11.75, CANOPY, "Crow's nest"), (1, 285.0, 11.75, CANOPY, 'The commons'), (1, 94.0, 7.35, NEST, 'The treetops')):
        L.put('Hall/TreeSign%d' % m, pt(r, b, y), b, solid=.3); [L.mark('sign', pt(r + g * .056, b, y + 1.62) + pt((.70, -.70)[m], b + 90), b + (180 if g > 0 else 0), text=w, size=.21, bare=1) for g in (-1, 1)]
    for p in [pt(21.0, st.STEPS_IN, 4.4)] + [pt(st.low(b)[0] + .6, b, st.low(b)[1] + 2.6) for b in (40, 110, 180, 240)] + [pt(st.HIGH_R + .6, b, st.high(b)[1] + 2.6) for b in (330, 430, 530, 630, 730)]:
        L.lamp(p, '#ffd090', 8, 1.0)
    for b, y in sf.BRIDGES:
        L.put('Starfall/SkyBridge%d' % (0 if y == GALLERY else 1), yaw=b); Z = np.linspace(23.8, 82.2, 21)
        with L.at((0, 0, 0), b):                         # (you walk on lengths of ramp between its ropes)
            for z0, z1 in zip(Z, Z[1:]):
                a, c = sf.bridge_y(y, max(24, z0)), sf.bridge_y(y, min(82, z1)); q = -math.degrees(math.atan2(c - a, z1 - z0)); l = math.hypot(z1 - z0, c - a) + .05; L.box((0, (a + c) / 2 - .15, (z0 + z1) / 2), (3.2, .3, l), turn=(q, 0, 0), name='StairWalk'); [L.box((g * 1.66, (a + c) / 2 + .5, (z0 + z1) / 2), (.12, 1.3, l), turn=(q, 0, 0), name='StairSide') for g in (-1, 1)]
    free = [pt(st.HIGH_R, b, st.high(b)[1] + h) for b in np.arange(560, 802, 6) for h in (-.3, 1.2, 2.5)] + [pt(q, b, NEST + h) for q in (3.5, 7.5) for b in range(0, 360, 30) for h in (0, 1.4, 2.8)]          # where people are, up there: no leaves in their faces
    def bough(p, yaw, scale, **slots):
        nonlocal n
        k = np.broadcast_to(np.array(scale, float), 3); d = (np.array(free) - np.array(p) - [0, .3 * k[1], 0]) / [6.6 * k[0], 2.9 * k[1], 6.6 * k[2]]
        if (d * d).sum(1).min() > 1:
            L.put('Starfall/Bough%d' % (n % 4), p, yaw, scale, **slots)
        n += 1
    r = np.random.default_rng(12); L.group = 'Crown'; tints = ('LeafPink', 'LeafLilac', 'LeafPink', 'LeafGold', 'LeafLilac'); blooms = ('#ffd6ea', '#f0dcff', '#fff0b8'); n = 0
    for k in range(9):
        for u, sc in ((.42, 1.1), (.62, 1.35), (.82, 1.5), (1.0, 1.35)):
            for g in (-1, 0, 1):
                if u < .5 and g:
                    continue
                p = sf.limb(k, u) + pt(g * (4 + 7 * u), sf.LIMBS[k][0] + 90) + [0, r.uniform(1, 4.5) - abs(g) * 1.2, 0]; bough(p, r.uniform(0, 360), np.array([1, r.uniform(.85, 1.15), 1]) * sc * r.uniform(.9, 1.1), Leaf=tints[(k + (g + 1)) % 5], Petal=blooms[n % 3])
    for k in range(11):
        a = k * 137.5; q = 3.2 * math.sqrt(k + .3); bough(pt(q, a, 58 - q * .75), a, 1.6 - .04 * k, Leaf=tints[k % 5], Petal=blooms[k % 3])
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
                    gap = i in SPIRALS and t == SPIRALS[i][1] or t == 0 and ((lv == 1 and i in (0, 12)) or any(b == i * 15 and y == HALL + lv * H for b, y in sf.BRIDGES))
                    if not gap:
                        L.put('Starfall/Rail', (t * 2 * half(-8.05) / 3, lv * H + .009 * ((t + i) % 3), -8.05 + .012 * t), 0, solid=1, Petal=('#ff9ac8', '#ffd070', '#c9a0ff')[(i + t) % 3])
            front = 'FrontSchool' if col else 'Gatehouse' if kind == 'Gate' else 'FrontOpen' if kind in ('Market', 'Cafe') else 'FrontHall'
            L.put('Starfall/' + front, solid=True, Paper=PAPER.get(i, 'Cream'), **(dict(Glass=col + '*0.6', Glow=col + '*0.9', Paint=col) if col else {}))
            # upstairs
            up = UPSTAIRS.get(i)
            if up == 'Welcome':
                L.put('Starfall/FrontKeep', (0, H, 0), solid=True, Paper='Stars', Paint='#4a44b8', Leaf='#6fc04a', Petal='#ff9ac8')
            elif up == 'Kettle':
                L.put('Starfall/FrontOpen', (0, H, 0), solid=True, Paper='Damask')
            else:
                L.put('Starfall/Upper%d' % ((i * 3 + 1) % 4), (0, H, 0), solid=True, Paper=UPPAPER.get(i, 'Cream'), Paint=('#7a52c8', '#c84a72', '#2f8a84', '#c07a30')[i % 4])
                if not up and kind not in TALL:
                    L.put('Starfall/DoorShut', (0, H, 0), solid=True, Paint=('#7a52c8', '#c84a72', '#2f8a84', '#c07a30')[i % 4])
            for k in range(2, n + 1):
                L.put('Starfall/High%d' % ((i + k * 2) % 3), (0, k * H, 0), solid=k == 2)
            if i in GARDENS:
                L.put('Starfall/Garden%d' % (0, 2, 1, 3, 0, 3, 2, 1, 3)[i - 8], (0, 2 * H, 0), solid=True, Leaf='LeafRoof%d' % (i % 3), Petal=('#ff9ac8', '#ffb050', '#b8a0ff', '#fff0f4', '#ff7a8a', '#ffd070', '#ff8a5a', '#c08aff', '#8fc8ff')[i - 8])
            else:
                L.put('Starfall/Roof%d' % ((i * 5 + 1) % 4), (0, (n + 1) * H, 0), Roof=roof)
            for k in range(0, n + 1):
                L.put('Starfall/Back%d' % (3 if kind == 'Theatre' else 2 if kind == 'Gate' and k == 0 else 1 if k == 0 and kind in ('Inn', 'Cafe', 'Observatory', 'Music') or k == 1 and up else 0), (0, k * H, 0), solid=k < 2, Paper=PAPER.get(i, 'Cream') if k == 0 or k == 1 and kind in TALL else UPPAPER.get(i, 'Cream'))
        for k in range(min(n, storeys((i + 1) % 24)) + 1, max(n, storeys((i + 1) % 24)) + 1):          # where a neighbour stands lower, the wall between them shows
            b = i * 15 + 7.5; L.put('Starfall/Party', pt(90, b, HALL + k * H), b, solid=k == 2)
        if i % 2 == 0:                          # a turret on every other corner
            b = i * 15 + 7.5; m = max(storeys(i), storeys((i + 1) % 24)) + 1 + (1 if i % 4 == 0 else 0)
            for k in range(1, m + 1):
                L.put('Starfall/Turret', pt(89.6, b, HALL + k * H), b)
            L.put('Starfall/TurretTop%d' % (i // 2 % 4), pt(89.6, b, HALL + (m + 1) * H), b, Roof=('Rose', 'Violet', 'Teal')[i // 2 % 3])
    for i, (k, q) in SPIRALS.items():       # the stair towers: what you see, what you walk on, who lives there and where it says you're going
        L.group = 'Ring%02d' % i; E = st.EAVES
        with bay(L, i), L.at((q * TOWER[0], 0, TOWER[1])):
            L.put('Starfall/StairTower%d' % k, Side='Stair' + st.NAMES[k], Gold='StairGold', **(dict(Roof='Midnight', Roof2='Midnight'), dict(Roof='Sunny', Roof2='Amber'), dict(Roof='Rose', Roof2='Teal', Stalk='SnailSkin'), dict(Roof='Violet', Roof2='Sunny'))[k]); L.put('Starfall/SpiralWalk', solid='only')
            [L.lamp(p, '#ffd090', 8, 1.1) for p in ((0, 2.7, -1.9), (0, 6.2, -1.9), (0, 9.9, 1.9), (0, 13.2, -1.9), (0, 17.4, 1.0))]
            L.put('Hall/RoofFriend%d' % k, ((1.0, E + 8.0, 0), (0, E + 2.88, 0), (3.75, 20.55, 0), (0, E + .60, 0))[k], (180, 180, 90, 22.5)[k]); L.put('Hall/BatVane', (0, E + 10.5, 0)) if k == 3 else None
            L.put('Hall/TinyLift%d' % k, (0, .02, 0)); L.put('Hall/SmallDoor%d' % k, pt(1.95, st.SHUT, .03), st.SHUT + 90); [L.put('Hall/TowerLamp%d' % k, pt(3.20, b, y), b) for b, y in ((157.5, 2.75), (202.5, 2.75), (-22.5, 9.9), (22.5, 9.9), (-22.5, 17.4), (22.5, 17.4))]
            for (z, y, yaw), out_, in_ in (((-2.87, 3.55, 0), ('The %s Stair' % st.NAMES[k], 'to the galleries'), ('The way out', 'to the promenade')), ((2.87, 9.98, 180), ('The %s Stair' % st.NAMES[k], 'up to the roofs, down to the grass'), ('Gallery', UPWAY[i][0])), ((2.87, 17.5, 180), ('The %s Stair' % st.NAMES[k], 'down to the gallery'), UPWAY[i][1])):
                L.put('Hall/TowerBoard%d' % k, (0, y, z), 0)
                for g, w in ((1, out_), (-1, in_)):          # (each side of it: its own two lines)
                    n = (1 if yaw == 0 else -1) * g; [L.mark('sign', (0, y + h, z - n * .056), 0 if n > 0 else 180, text=x, size=min(big, 1.42 / (.42 * len(x))), bare=1) for x, h, big in ((w[0], .075, .235), (w[1], -.105, .15))]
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
def walk(L, name, at=(0, 0, 0), yaw=0):
    """The ramps under a mound's steps."""
    from rooms_starfall import FLOORS
    with L.at(at, yaw):
        [L.box(p, z, turn=t, name='StairWalk') for p, z, t in FLOORS[name].boxes()]


def mound(L, name, at=(0, 0, 0), yaw=0, **tiles):
    """One of the gardens' things to climb (rooms_starfall.py)."""
    L.put('Starfall/Floor' + name, at, yaw, solid=True, **tiles); walk(L, name, at, yaw)


def gardens(L):
    L.group = 'Canal'
    for k in range(16):
        a = k * 22.5 + 11; L.put('Starfall/Lilies%d' % (k % 2), pt(43.4 + 3.0 * (k % 2), a, WATER + .01), a, 1.1, Petal=('#ffb0d8', '#ffffff', '#ffe080')[k % 3]); [L.put('Starfall/Koi%d' % ((k + j) % 2), pt(44.2 + .8 * j, a + 5 + 3.1 * j, WATER - .26 - .05 * j), a + 96 + 160 * (j % 2), 1.35, loose=True, name='School') for j in range(3)]
    for k in range(4):
        L.mark('boat', pt(45, k * 90 + 30, WATER), k * 90 + 120, paint=('#ff9ac8', '#8fd0ff', '#ffd070', '#b08aff')[k])
    for k in range(8):                          # and out of it again, on either bank between every two bridges
        for r, b, q in ((sf.R_CANAL0, k * 45 + 24.5, -90), (sf.R_CANAL1, k * 45 + 20.5, 90)):
            p, w = pt(r, b, GARDEN), rot((0, b + q, 0)); L.put('Starfall/BankStair', p, b + q, solid=True); m, t, z = sf.ramped(0, 0, 2.0, -1.45, b + q, 1.6); L.box(p + w @ [.72, -.725 - .15, 1.0], z, turn=t, name='StairWalk')
    L.group = 'Walk'
    for k in range(24):
        a = k * 15 + 7.5
        if min(off(a, c) for c in range(0, 360, 90)) > 9:
            L.put('Starfall/Hedge', pt(40.6, a, GARDEN), a, (1.25, .55, .9), Leaf='#86ac6c', Petal=('#ff9ac8', '#ffffff', '#ffd070')[k % 3])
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
        mound(L, 'Rockery', Side='Rock', Pave='Pave'); L.put('Starfall/Spill', (2.7, 1.2, -1.9), 250, solid=None, Water='Water', Rock='#b8a8b8')
        for x, z, y, h in ((-5.4, 2.4, 10, 0), (7.0, -2.6, 200, 1.2)):
            with L.at((x, h, z), y):
                L.put('Starfall/HotSpring', (0, .22, 0), solid=True, Rock='#b8a8b8', Leaf='#6fc04a'); L.put('Starfall/SpringWater', (0, .08, 0)); L.mark('steam', (0, .2, 0), 0, r=3.6); [L.mark('seat', (3.5 * math.cos(a), -.52, 2.65 * math.sin(a)), 270 - math.degrees(a), h=.30) for a in np.linspace(.3, 5.9, 9)]
        L.put('Castle/Gazebo', (-13.6, 0, -3.2), 0, .8, Roof='Teal', Stone='Stone', Trim='Trim', Glow='#ffd070*0.8', solid=.2); [seat(L, np.array([-13.6, .2, -3.2]) + pt(1.5, a), a + 180, .55, 'Room/TubChair', Paint='#3a9a92') for a in (0, 120, 240)]; L.put('Starfall/FloorCushion2', (-.4, 0, 7.6), 20, Paint='#8fe0d0', Cloth='#ffffff'); L.mark('seat', (-.4, 0, 7.6), 0, h=.32); L.put('Street/Birdbath', (0, 0, -6.6)); L.put('Starfall/Topiary1', (-8.6, 0, -7.4), 40, Leaf='#58a84c', Paint='#3a9a92', solid=.7)
    L.group = 'Garden1'                 # the hammock grove
    with here(67.5):
        for x, z, y, c in ((-10.6, 5, 20, '#ff9ac8'), (-4.6, 8, -12, '#ffd070'), (13.0, 3.4, 70, '#8fd0ff'), (4.6, 8, 10, '#b08aff')):
            L.put('Starfall/Hammock', (x, 0, z), y, Cloth=c, Paint='#fff0d8'); L.mark('seat', (x, 0, z), y, h=.62)
        for x, z, y, c in ((-7, -4.6, 30, '#c84a72'), (0, -6.4, 0, '#5a6ad0'), (7, -4.6, -30, '#3a9a92')):
            L.put('Starfall/SwingFrame', (x, 0, z), y, Petal=('#ff9ac8', '#ffffff', '#ffd070')[int(x) % 3]); L.mark('swing', (x, 3.2, z), y, paint=c)
        with L.at((0, 0, 1.2)):         # the fort, and the quick way down
            mound(L, 'Fort', Side='Earth', Deck='Planks', Step='Planks'); L.put('Starfall/IceSlide', (2.5, .12, -.5), 98, (1, 1.0, 1), solid=True, Crystal='#ffb050'); L.put('Starfall/Heap2', (-.6, 4.1, -.8), 40); L.put('Starfall/Hang1', (0, 6.6, 0), 0, 1.0, loose=True, name='Sway', Glow='#ffd070*1'); L.put('Castle/Pennant', (0, 6.4, 0), 0, 1.0, Cloth='#c84a72') if False else None; L.put('Starfall/ScopeSmall', (.9, 4.1, 1.4), 20); [L.put('Starfall/FloorCushion%d' % k, p, k * 70, 1.0, Paint=('#ff9ac8', '#8fd0ff', '#ffd070')[k], Cloth='#ffe8c8') for k, p in enumerate(((1.0, .7, 0), (-.7, .7, .9), (-.3, .7, -1.2)))]; L.lamp((0, 3.2, 0), '#ffd090', 8, 1.3)
        [L.put('Castle/GiantShroom%d' % (k % 2), (x, 0, z), k * 50, .8, Cap=c) for k, (x, z, c) in enumerate(((-13, -1, '#e8604c'), (13.4, -2.4, '#b06ad0'), (12, 7.6, '#e8a04c')))]
        for k in range(14):
            L.put('Starfall/Firefly', (-13 + (k * 7.3) % 26, 2.4 + (k * 5) % 3 * .6, -7 + (k * 4.1) % 15), k * 50, 1.1, loose=True, name='Drift', Glow='#d8ff90*1')
    L.group = 'Garden2'                 # the training yard
    with here(112.5):
        L.mark('ring', (0, 0, 0), 0, digit=1); L.mark('explore', (0, 0, 9.4), 0, key='TrainingGrounds')
        for k, (x, z) in enumerate(((-13.4, -4), (-13.8, 0), (-13.4, 4))):
            L.put('Castle/TrainingDummy', (x, 0, z), 90, 1.1, solid=.5)
        for x, z, y in ((13.2, 3.6, -90), (13.6, -1, -90)):
            L.put('Room/SeatBench', (x, 0, z), y, 1.5, Paint='#c84a30'); seats(L, (x, 0, z), y, (-.5, .5), .6)
        L.mark('npc', (11.6, 0, 7.4), 215, key='Holloway'); L.mark('pad', (-12.2, .06, 8.0), 0); L.put('Room/WallRod', (13.6, 1.2, -5), -90) if False else None; L.put('Street/Barrel', (13.0, 0, 6.6), solid=1); L.put('Castle/Obelisk', (0, 0, 9.8), 0, .7, Gold='Gold', Stone='Stone', solid=1)
    L.group = 'Garden3'                 # the duelling circle
    with here(157.5):
        L.mark('duel', (0, 0, 0), 0)
        mound(L, 'StandL', Deck='Planks', Side='Beams'); mound(L, 'StandR', Deck='Planks', Side='Beams')
        for j, (r, h) in enumerate(((11.75, .4), (13.15, .8), (14.45, 1.2))):       # three rows either side, each a step above the last
            for a in (62, 81, 99, 118, 242, 261, 279, 298):
                L.put('Room/SeatBench', pt(r, a, h), a + 180, 1.35, Paint=('#5a6ad0', '#c84a72')[a < 180]); seats(L, pt(r, a, h), a + 180, (-.5, .5) if j else (0,), .58)
        [L.put('Castle/BannerPole', pt(14.9, a), a + 180, 1.0, Cloth=('#5a6ad0', '#c84a72')[a < 180]) if False else L.put('Starfall/PromLamp', pt(15.6, a), a + 180, .9, Glow='#ffe0a0*1') for a in (50, 130, 230, 310)]
    L.group = 'Garden4'                 # the festival green
    with here(202.5):
        L.put('Starfall/CarouselBase', (-5.2, 0, -.6), solid=True, Wood='Parquet'); L.mark('carousel', (-5.2, 0, -.6), 0); L.lamp((-5.2, 3.6, -.6), '#ffd0a0', 12, 1.3)
        L.mark('way', (9.6, 1.5, 3.2), 0, name='Balloon', n=0, seconds=24, paint='#e0608e'); [L.items.append(dict(k='k', kind='way', pos=np.array(q, float), turn=(0, 0, 0), kw=dict(name='Balloon', n=k + 1), group=L.group)) for k, q in enumerate(((-13.6, 22, -58.0), (-18.5, 44, -62.0), (-33.0, 60, -60.0)))]; L.put('Starfall/FloorLanding', (9.6, 0, 3.2), 0, solid=True, Deck='Planks', Side='Beams', Step='Planks'); walk(L, 'Landing', (9.6, 0, 3.2)); L.put('Starfall/SnackCart', (4.4, 0, -6.2), 200, 1.1, Paint='#c8303a', Glass='#ffe8b0*0.5', solid=.9); [L.put('Starfall/TableSet1', (x, 0, z), y, Paint=c, Glass='#c8f0ff*0.2') for x, z, y, c in ((3.6, -1.6, 10, '#e0608e'), (8.6, -4.6, 40, '#ffb040'), (2.6, 4.2, 70, '#5ab0e0'))]; [L.mark('seat', np.array([x, 0, z]) + pt(1.12, y + 45 + 90 * k), y + 225 + 90 * k, h=.50) for x, z, y in ((3.6, -1.6, 10), (8.6, -4.6, 40), (2.6, 4.2, 70)) for k in range(4)]
        for x, z, y in ((-1, 7.6, 0), (-10.8, 6.4, 40)):
            L.put('Starfall/Festoon', (x, 4.4, z), y, Glow='#ffe0a0*1', Paint='#e0608e')
    L.group = 'Garden5'                 # the rose garden
    with here(247.5):
        mound(L, 'RoseMound', Side='Stone', Pave='Pave'); L.put('Castle/Gazebo', (0, 1.05, 0), 0, 1.05, Roof='Rose', Stone='Stone', Trim='Trim', Glow='#ffd070*0.8', solid=.2); [seat(L, pt(2.0, a, 1.33), a + 180, .55, 'Room/Couch' if a == 180 else 'Room/ArmChair', Paint='#e0608e') for a in (90, 180, 270)]; L.put('Room/TeaTable', (0, 1.33, 0)); L.put('Starfall/Litter1', (0, 2.2, 0), 30, .8, Paint='#ff9ac8')
        L.put('Starfall/MoonSeat', (-9.6, 0, 1), 60, 1.15, Glow='#ffe890*0.7', solid=.5); L.mark('seat', np.array([-9.6, .55, 1]), 60, h=.6); L.mark('sign', (-9.6, 5.6, 1), 240, text='Smile!')
        for k, (x, z, y) in enumerate(((0, -6.8, 0), (-5.4, 0, 90), (5.4, 0, 90), (0, 6.6, 0))):
            L.put('Starfall/RoseArch', (x, 0, z), y, Leaf='#5fae48', Petal=('#ff7aa8', '#ffffff', '#ffb0c8', '#ffd070')[k])
        for k in range(14):
            a = k * 360 / 14 + 13
            if min(off(a, c) for c in (0, 90, 180, 270)) > 16:
                L.put('Starfall/Hedge', pt(7.4, a), a, (.76, .8, 1), Leaf='#7aa868', Petal=('#ff7aa8', '#ffffff')[k % 2], solid=.9)
        [L.put('Starfall/Topiary%d' % k, (x, 0, z), y, Leaf='#58a84c', Paint='#e0608e', solid=.6) for k, (x, z, y) in enumerate(((9.8, 5.2, 210), (10.2, -4.6, 300), (-6.6, 6.6, 160), (-7.6, -6.2, 30)))]; L.put('Starfall/Wishing', (10.8, 0, .4), 270, Paint='#4a9a6a', Glass='#8fe0ff*0.4', solid=.9)
    L.group = 'Garden6'                 # the bazaar
    with here(292.5):
        for k, (x, z, y) in enumerate(((-9.4, 5.4, 160), (-3.4, 6.6, 175), (3.4, 6.6, 185), (9.4, 5.4, 200), (-10.6, -1.6, 90))):
            L.put('Castle/Stall%d' % (k % 3), (x, 0, z), y, 1.15, solid=.9, Paint=('#d83a3a', '#3a68d8', '#e8a030', '#3aa858', '#9a48c8')[k])
        L.mark('npc', (3.2, 0, 3.4), 175, key='Pell'); L.mark('npc', (9.2, 0, 2.6), 200, key='Selwyn'); L.mark('point', (-4.6, 0, 2.4), 0, key='SupplyCrate'); L.mark('explore', (0, 0, 0), 0, key='Bazaar'); [L.mark('point', p, 0, key='BazaarStall', n=k) for k, p in enumerate(((-11.6, 0, 3.4), (.6, 0, 3.8), (11.8, 0, 3.0)))]
        mound(L, 'Row', (0, 0, -6.9), 180, Deck='Planks', Side='Beams', Step='Planks'); [goods(L, (x, 1.2, -7.2), k * 50, k + 1, c) for k, (x, c) in enumerate(((-4.4, '#c84a72'), (0, '#5a6ad0'), (4.4, '#3a9a58')))]; [L.put('Starfall/Hang%d' % k, (x, 5.0, -7), 0, 1.1, loose=True, name='Sway', Glow='#ffd070*1', Paint='#e8a030', Leaf='#6fc04a') for k, x in ((1, -2.2), (2, 2.2))]; L.put('Street/Cart', (-14.4, 0, -5.4), 30, 1.2, solid=.8); L.put('Street/Well', (12.2, 0, -2.2), 0, Roof='#c84a4a', solid=.8); [L.put('Street/Crate%d' % (k % 2), p, k * 30, solid=1) for k, p in enumerate(((12.2, 0, -7.2), (13.3, 0, -6.6), (12.7, 1.0, -6.9), (-7, 0, 7.6)))]; [L.put('Street/Barrel', p, solid=1) for p in ((-12.6, 0, -.2), (-12.2, 0, .9), (12.6, 0, 5.4))]; [L.put('Starfall/Festoon', (x, 4.8, 1.2), 0, 1.1, Glow='#ffe0a0*1', Paint='#e8a030') for x in (-5.6, 5.6)]
    L.group = 'Garden7'                 # the school green
    with here(337.5):
        L.mark('explore', (0, 0, 0), 0, key='SchoolGreen'); L.put('Starfall/LogRing', (5.4, 0, 0)); L.mark('fire', (5.4, .1, 0), 0, size=1.3); L.lamp((5.4, 1.5, 0), '#ffa050', 9, 1.6); L.mark('marsh', (7.6, 0, 1.6), 0); L.put('Street/Barrel', (7.6, 0, 1.6), solid=1)
        for a in range(0, 360, 45):
            if a != 90:
                seat(L, np.array([5.4, 0, 0]) + pt(2.7, a), a + 180, .46, 'Room/LogSeat')
        for k, (x, z, y) in enumerate(((-3.6, 4.4, 20), (-10.4, 6.0, -25), (-1.6, -6.4, 50), (11.4, -4.4, 0))):
            L.put('Starfall/Picnic%d' % (k % 2), (x, 0, z), y, 1.05, Cloth='Rug', Paint=('#e0608e', '#5ab0e0')[k % 2]); [L.mark('seat', np.array([x, 0, z]) + pt(1.0, y + a), y + a + 180, h=.10) for a in (0, 90, 180, 270)]
        mound(L, 'Hill', (-10.6, 0, -3.8), 0, Side='Rock'); L.put('Castle/Statue', (-10.6, 1.6, -3.8), 40, .62, Gold='Gold', Stone='Stone', solid=.8); L.put('Starfall/Easel', (0, 0, 7.6), 200, solid=.6)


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
            L.put('Starfall/HatStand', pt(12.6, a), a, Paint='#c84a72', Cloth='#5a6ad0') if k in (1, 5) else L.put('Green/PotShrooms', pt(12.8, a), a, 1.2, Cap='#e8604c', Pot='#8a5cf0') if k != 6 else None          # (that's where the stair to the crow's nest starts)
        for a in (15, 75, 105, 165, 195, 255, 285, 345):
            L.put('Starfall/Telescope' if False else 'Room/PostLantern', pt(22.8, a), a, Glow='#ffe0a0*1')
        L.put('Room/Keg', pt(13.6, 60), 240 - 180 + 180, .9); L.put('Sight/CheckerTable', pt(16.4, 300), 30, solid=.7); [seat(L, pt(16.4, 300) + pt(1.2, 30 + g), 210 + g, .55, 'Room/Stool') for g in (0, 180)]; L.put('Starfall/Chimes', pt(21.8, 120), 300, solid=.7); L.mark('chimes', pt(21.8, 120), 300); L.lamp(pt(17, 0, 3), '#ffcf90', 14, 1.1); L.lamp(pt(17, 180, 3), '#ffb0d0', 14, 1.1)
        L.put('Starfall/MirrorBig1', pt(12.0, 330, 1.9), 330, .9) if False else None
    L.group = 'Nest'
    with L.at((0, NEST, 0)):
        for a in (215, 250, 290, 330):
            seat(L, pt(5.6, a), a, .52, 'Room/TubChair', Paint='#5a6ad0')
        L.put('Starfall/Rug0', pt(5.8, 272, .01), 0, .8, Paint='#c84a72'); L.put('Room/TeaTable', pt(6.6, 272)); L.lamp(pt(6, 270, 2.6), '#ffd090', 9, 1.1); L.put('Sight/NeonSign', (0, 0, 0)) if False else None; L.mark('fireworks', pt(7.0, 180, 0), 0); L.put('Starfall/Lectern2', pt(7.0, 180), 0, Paint='#c84a72'); L.mark('sign', pt(7.0, 180, 1.9), 180, text='Touch for fireworks')
    # the lifts: a basket to the treetops from beside the south way, and another from there up through the leaves to the crow's nest
    for name, to, secs, way in (('Canopy', 'the treetops', 11, ((27.0, 171, COMMONS), (27.2, 171, 10.5), (26.0, 171, 19.4), (22.0, 171, 19.7), (18.0, 170, CANOPY))), ('Nest', "the crow's nest", 16, ((19.0, 45, CANOPY), (24.0, 45, 20.5), (26.0, 41, 32.0), (18.5, 32, 40.6), (10.5, 23, 41.0), (6.4, 20, NEST)))):
        for k, (r, b, y) in enumerate(way):
            L.mark('way', pt(r, b, y), b + (180 if k == 0 else 0), name=name, n=k, seconds=secs, to=to)


# ------------------------------------------------------------------ the promenade, the galleries, the roofs, the sea walk
def walks(L):
    L.group = 'Promenade'
    for k in range(48):
        a = k * 7.5 + 3.75
        if min(off(a, c) for c in range(0, 360, 45)) < 4.2 or any(math.hypot(*(pt(75, a + d) - tower(i))[[0, 2]]) < 5.6 for i in SPIRALS for d in (0, 3.2)):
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


def rooms(L):
    import lay_starfall_rooms as R
    for i, kind in BAYS.items():
        if kind in SCHOOLS:
            R.CLASSES[list(SCHOOLS).index(kind)](L, i)

    R.ground_rooms(L)

    R.upstairs(L)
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
    from lay_starfall_props import Castle
    L = Castle('Starfall'); look(L); hour(L); island(L); tree(L); ring(L); commons(L); grotto(L); gardens(L); treetops(L); walks(L); rooms(L)
    import lay_starfall_dorms as D; D.rim(L); L.settle()                    # (what's been laid out by hand, before the gaps are filled round it)
    import lay_starfall_out as O; O.outdoors(L); L.settle()
    import lay_starfall_rooms as R; L.filled = {**R.bare(L), **R.bare_up(L)}; L.settle()
    import lay_sounds as S; return S.hear(L)


def ALSO():
    """Models the game puts here itself, which want a place on the hub's picture too: a dorm room's insides."""
    import props
    return ['Dorm/' + e[0] for e in props.load()['Dorm']]
