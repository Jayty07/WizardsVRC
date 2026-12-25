"""World 2's hub laid out: Archrock, a town in a dry river's canyon. This has its materials, the canyon, the stranded steamer, the houses and every way
up, down and across; lay_archrock_rooms.py furnishes the rooms, lay_archrock_out.py the streets, the river bed, the roofs, the arch and the falls.

    python3 build.py hubs Archrock --part quick        -> WorldData/Hubs/Archrock.txt, its picture and its map
x east, z north, y up; you arrive at the south end, looking north (props_archrock.py has the plan and its heights)."""
import math

import numpy as np

import fill
from floors import inside
from hublay import Lay
from props_archrock import (BANK, BED, CELL, CLIFF, CROWN, DEEP, FALLS_Z, FLOOR, FRONT, GATES, IN_Z, LEDGE, NOON, OPEN, PARTS, RAIL_X, RIM, RING, ROOMS, ROOST, ROWS, SCREEN_Z, SLOT, SOUTH, SOUTH_Z, WELLS, RIVER_E, RIVER_W, arch_top, land)
from props_archrock3 import BASE, NEXT, STREET, WELLS_, size
from props_archrock5 import CX, SPIN_Y, STAIRS, arch_path, bridge_ramps, spiral
from rooms_archrock import FLOORS, HMID, HX, HZ0, HZ1, MAIN, UP1, UP2, UP3
from props_starfall4 import WALL_T

WARM, LAMP, GHOST = '#ffc078', '#ffb050', '#70e0ff'


def look(L):
    t = L.tile
    # the canyon
    t('RedRock', 'Hub/Strata', '#ffdccc', 8.0); t('CreamRock', 'Terrain/RedRock', '#ffdcb0', 5.0); t('DarkRock', 'Terrain/RedRock', '#e49a7c', 5.0); t('Sand', 'Terrain/DesertSand', '#ffcc94', 6.0); t('RiverBed', 'Terrain/DesertSand', '#f0b488', 5.0); t('Dirt', 'Hub/RoadDust', '#fff0e0', 4.2); t('SunPave', 'Hub/SunPave', '#ffe8d0', 3.4)
    t('Boardwalk', 'Hub/Decking', '#e4c4b0', 3.0); t('Rubble', 'Terrain/StoneWall', '#f0b898', 2.6); t('CutStone', 'Terrain/Flagstone', '#ffdcc0', 2.6)
    # painted boards, adobe, roofs
    for n, c in dict(Cream='#fff4d8', Rose='#ffc0b0', Ochre='#f4b860', Indigo='#8a84e8', Teal='#68c4b4', Barn='#e0604c', Sage='#a8cc90', Pink='#ffb4cc', White='#ffffff', Sky='#9ccce8').items():
        t('Side' + n, 'Hub/PaintBoard', c, 2.4)
    for n, c in dict(Cream='#fff0d0', Teal='#6cb8ac', Red='#d8604c', Sky='#94c4e0').items():
        t('Plank' + n, 'Hub/PaintPlank', c, 2.4)
    t('AdobePink', 'Hub/Mud', '#ffb8a0', 4.0); t('AdobeSand', 'Hub/Mud', '#ffdcb0', 4.0); t('AdobeRust', 'Hub/Mud', '#f09070', 4.0); t('AdobeWhite', 'Hub/Mud', '#fff6ec', 4.0); t('Bricks', 'Street/Adobe', '#ffd8b0', 3.6)
    t('Shingles', 'Street/Shingles', '#f0b090', 2.4); t('Copper', 'Hub/CopperShingle', '#ffffff', 3.0); t('Tin', 'Street/Corrugated', '#f0d8c8', 2.4); t('Thatch', 'Hub/Reed', '#ffffff', 2.6); t('Iron', 'Street/Metal', '#8a98a0', 2.4)
    # indoors
    t('Hull', 'Hub/Hull', '#fff6e8', 3.2); t('WhiteWood', 'Hub/PaintPlank', '#fff6ea', 2.0); t('Boards', 'Street/Boards', '#e0a880', 2.4); t('Timber', 'Street/Timber', '#e0a878', 1.6); t('Beams', 'Street/Timber', '#d09870', 1.6); t('Mahogany', 'Street/Timber', '#b86848', 1.6)
    t('Parquet', 'Hub/Parquet', '#ffc898', 3.0); t('PaleFloor', 'Hub/PaleBoards', '#ffe0bc', 2.8); t('OldFloor', 'Hub/Decking', '#d8a47c', 2.8); t('Woven', 'Hub/Woven', '#ffffff', 3.0); t('Blanket', 'Hub/Woven', '#ffffff', 1.15); t('Painted', 'Hub/PaintedTile', '#ffffff', 2.0); t('Chequer', 'Hub/Chequer', '#ffe8d8', 2.4); t('Marble', 'Hub/Marble', '#fff0e0', 3.0); t('Brick', 'Hub/Herringbone', '#ffd8c0', 2.2)
    t('RedPaper', 'Hub/PaleDamask', '#c4483e', 2.2); t('GoldPaper', 'Hub/PaleDamask', '#e4b468', 2.2); t('TealPaper', 'Hub/PaleDamask', '#4c9c96', 2.2); t('Carpet', 'Hub/PaleDamask', '#387682', 1.9)
    for n, c in dict(Cream='#fff4dc', Mint='#b8e4c8', Blue='#a4c4ec', Rose='#ffc8c8', Gold='#f8d080').items():
        t('Stripe' + n, 'Hub/Pinstripe', c, 2.6)
    t('TinCream', 'Hub/PressedTin', '#fff0d8', 2.4); t('TinTeal', 'Hub/PressedTin', '#7cc4b8', 2.4); t('TinRed', 'Hub/PressedTin', '#e08070', 2.4); t('Velvet', 'Street/Velvet', '#d84050', 2.4); t('StarPaper', 'Hub/StarPaper', '#ffffff', 4.0); t('Straw', 'Terrain/ForestFloor', '#ffd890', 3.0); t('Grass', 'Terrain/Grass', '#d8d080', 3.4); t('Water', 'Hub/Marble', '#70e0ff', 3.0, .25); t('Spring', 'Hub/Marble', '#4cc4d8', 2.2, .30); t('Veil', 'Hub/Veil', '#ffffff', 3.2, .8)
    L.wear(Water='Water', Veil='Veil', Brick='Brick', Rock='RedRock', Rock2='CreamRock', Rock3='DarkRock', Sand='Sand', Bed='RiverBed', Dirt='Dirt', Pave='SunPave', Step='SunPave', Stone='Rubble', Hull='Hull', Deck='Boardwalk', Wood='WhiteWood', Paper='RedPaper', Paper2='TealPaper', Floor='Parquet', Floor2='Woven', Ceil='Beams', Copper='Copper', Roof='Copper', Cloth='Blanket', Side='Timber', Trim='Timber', Wall='Boards', Back='Boards', Adobe='AdobeSand', Metal='Iron', Tile='Painted', Grass='Grass', Leaf='Grass', Bark='Timber')
    L.look.update(Rock='#c8886a', Leaf='#7aa858', Tuft='#c8b458', Pot='#d08050', Glow='#ffc860*0.8', Glass='#ffe0a0*1', Crystal='#66d0ff*0.6', Petal='#ff8a9a', Paint='#c84a3a', Fabric='#e8c060')


# ------------------------------------------------------------------ frames, and putting things down in them
# where you can sit on things: x, z, which way you look (from the way it faces), how high
SEATS = {
    'HideSofa0': [(-.62, .06, 0, .54), (.02, .06, 0, .54), (.66, .06, 0, .54)], 'HideSofa1': [(0, .06, 0, .54)], 'RockChair': [(0, .06, 0, .58)], 'BarrelSeat': [(0, .06, 0, .56)], 'SaddleStool': [(0, 0, 0, .86)], 'PlankBench': [(-.72, 0, 0, .5), (0, 0, 0, .5), (.72, 0, 0, .5)], 'Banquette': [(-.95, .46, 0, .53), (0, .46, 0, .53), (.95, .46, 0, .53)],
    'CushionPile0': [(0, .12, 0, .28), (.60, -.40, 20, .28), (-.62, -.34, -20, .28)], 'CushionPile1': [(0, 0, 0, .30), (.92, -.24, 10, .27), (-.86, .30, -10, .27)], 'BarberChair': [(0, .06, 0, .64)], 'StationBench': [(-.8, .32, 0, .48), (0, .32, 0, .48), (.8, .32, 0, .48), (-.4, -.32, 180, .48), (.4, -.32, 180, .48)], 'FallSeat0': [(-.52, .06, 0, .60), (.52, .06, 0, .60)],
    'FallSeat1': [(-.52, .06, 0, .60), (.52, .06, 0, .60)], 'DeckChair': [(0, .06, 0, .46)], 'StoneBed': [(0, .10, 0, .42)], 'ReadLedge': [(0, .50, 0, .57)], 'Bunks': [(0, .20, 0, .62)], 'Cot': [(0, .10, 0, .50)], 'CopperTub': [(0, -.30, 0, .34)], 'HotTub': [(1.12 * math.sin(a), 1.12 * math.cos(a), math.degrees(a) + 180, .56) for a in (.9, 1.7, 2.5, 3.3, 4.1, 4.9, 5.6)],
    'Room/SideChair': [(0, .05, 0, .5)], 'Room/Stool': [(0, 0, 0, .55)], 'Room/BarStool': [(0, 0, 0, .78)], 'Room/LogSeat': [(0, 0, 0, .46)], 'Starfall/LogRing': [], 'WindowSeat': [(-.5, 0, 0, .5), (.5, 0, 0, .5)], 'Tent1': [(-.8, -.45, 30, .34), (.7, -.65, -30, .34)], 'BarberStep': []}
# the light a thing gives: where, its colour, how far, how strong
LIGHTS = {
    'LampCrook': [(.60, 2.5, 0, LAMP, 9, 1.3)], 'HangLamps0': [(0, -1.4, .1, LAMP, 8, 1.2)], 'HangLamps1': [(0, -1.3, 0, LAMP, 10, 1.4)], 'PaperLights': [(0, .5, .2, LAMP, 4.5, .9)], 'CrystalKiln': [(0, .9, 1.6, '#ff9a50', 6, 1.2)], 'ClayOven': [(0, 1.0, 1.4, '#ff9a50', 5.5, 1.1)], 'StewPot': [(0, .8, 0, '#ff9a50', 6, 1.0)], 'StoryFire': [(0, 1.1, 0, '#ffb060', 13, 1.7)],
    'VaultDoor': [(.5, 1.5, 1.2, '#ffd060', 6, 1.0)], 'Fortune': [(0, 1.8, .9, '#ffd060', 4, .8)], 'TargetRange': [(0, 2.2, 1.3, '#ffd060', 6, 1.0)], 'HornBox': [(0, .9, .9, '#ffb050', 4, .8)], 'StarGlass': [(0, .4, 1.5, '#ffe0a0', 7, 1.0)], 'Ramada0': [(0, 2.1, 0, LAMP, 6, 1.1)], 'Ramada1': [(0, 2.1, 0, LAMP, 6, 1.1)], 'SnackWagon': [(0, 1.8, 1.0, '#ffd070', 6, 1.0)], 'HotTub': [(0, 1.3, 0, GHOST, 5, 1.0)],
    'CopperTub': [(0, 1.0, 0, GHOST, 3.5, .7)], 'CorralGate': [(-2.2, 3.0, .6, LAMP, 6, 1.0), (2.2, 3.0, .6, LAMP, 6, 1.0)], 'LiftFoot': [(0, 1.8, -1.2, LAMP, 5, 1.0)], 'ReadLedge': [(.5, 1.0, .9, LAMP, 3.5, .8)], 'Boilers': [(0, 1.1, -2.0, GHOST, 7, 1.3)], 'SteamOrgan': [(0, 1.8, 1.0, '#80e0ff', 5, .8)], 'Tent1': [(0, 2.0, .3, LAMP, 5, 1.0)], 'Tent0': [(.4, .5, .9, LAMP, 3, .7)], 'ChuckWagon': [(.4, 1.5, 2.3, LAMP, 5, .9)],
    'DustDevil': [], 'Buffers': [(0, 1.5, .6, '#ff5040', 4, .8)], 'Sight/Stove': [(0, .8, .9, '#ff9a50', 5.5, 1.1)], 'GhostReed0': [(0, .8, 0, GHOST, 4, .6)], 'DarkTable': [(0, 1.5, .8, '#ff4030', 6, 1.2)], 'Culvert': [(0, 1.0, 1.4, GHOST, 9, 1.0)], 'MarshalDesk': [(-.7, 1.4, .3, LAMP, 5, .9)], 'Counter2': [(-1.1, 1.6, .2, LAMP, 5, .8)]}
# what you bump into (a share of its size, boxed); anything not here you can walk through, or it says so where it's put
SOLID = dict(HideSofa=.92, RockChair=.7, BarrelSeat=.85, SaddleStool=.6, PlankTable=.95, PlankBench=.9, WagonTable=.8, Banquette=.97, Bunks=.97, Cot=.95, LampCrook=0, GoodsShelf=.98, Counter=.98, Sacks=.85, PickleKeg=.85, ClothBolts=.92, HatWall=0, SaddleRack=.75, DressForm=.6, WandWall=.98, CrystalKiln=.82, WandTree=.45, WandLathe=.92, VaultDoor=.9, BigScales=.4, Teller=.98, GemCase=.95, OreShelf=.98, Safe=.9, MarshalDesk=.96,
             BarberChair=.75, BarberShelf=.98, OldCamera=.5, CutOut=.96, DarkTable=.96, StallGate=.98, HayMound=0, Billiards=.96, TargetRange=.98, Fortune=.92, HornBox=.9, EggNest=.85, FossilSlab=.9, DigBench=.95, CostumeRail=.9, WigTable=.8, ClayOven=.88, StewPot=.55, SpiceWall=.98, TileCounter=.98, IronPress=.92, TypeCase=.95, PaperRolls=.92, BookNiche=.98, StoryFire=.75, GuitarRack=.9, SteamOrgan=.95, TubDrums=.85, SingHorn=0, TowelShelf=.97,
             StoneBed=.96, CopperTub=.92, StationBench=.95, TicketCage=.98, Luggage=.88, Telegraph=.92, ToyTown=.97, GreatCactus=.5, GlassCase=.95, Stall=.9, Planter=.95, WashLine=0, ChuckWagon=.85, Hoodoo=.8, Wreckage=.75, SnackWagon=.85, DeckChair=.7, Checkpoint=.96, TownSign=.95, Buffers=.95, MineHead=.6, TailBoard=.9)


def plain(model):
    n = model.split('/')[1]; return n.rstrip('0123456789')


class Place:
    """Somewhere with a floor: whatever's put down stands at whatever height the floor has there, wears the place's colours, gives its light and can be sat on."""
    family = 'Archrock'                         # whose things it means when it only says their name (another hub has a Place of its own, and its own tables)
    tables = lambda self: (SEATS, LIGHTS, SOLID)
    hung = 'WallThing%d'                        # ... and what it has for bare walls

    def __init__(self, L, group, frame, floor=None, w=8.0, d=14.0, **wear):
        self.L, self.group, self.frame, self.F, self.w, self.d, self.c = L, group, frame, floor, w, d, wear; L.group = group

    def here(self):
        return self.L.at(*self.frame)

    def y(self, x, z, up=None):
        if up is not None:
            return up
        return self.F.y(x, z) if hasattr(self.F, 'y') else self.F(x, z) if self.F else 0.0

    def put(self, model, x, z, yaw=0, dy=0.0, up=None, scale=1.0, lit=True, sit=True, solid=None, **k):
        L = self.L; full = model if '/' in model else self.family + '/' + model; key = model; has = fill.slots(full); s = {}; seats, lights, solids = self.tables()
        for n in has:
            q = n.lstrip('@'); v = k.get(q, self.c.get(q))
            if v is not None and (str(v)[0] == '#') == (n[0] != '@'):
                s[q] = v
        extra = {n: v for n, v in k.items() if n in ('loose', 'name', 'turn')}
        if solid is None:
            solid = solids.get(plain(full), None) if '/' not in model else None
        L.group = self.group
        with self.here():
            p = (x, self.y(x, z, up) + dy, z); L.put(full, p, yaw, scale, solid=solid or None, **extra, **s); q = scale if np.isscalar(scale) else np.mean(scale)
            with L.at(p, yaw):
                if sit:
                    [L.mark('seat', (a * q, 0, b * q), t, h=round(h * q, 3)) for a, b, t, h in seats.get(key, ())]
                if lit:
                    [L.lamp((a * q, b * q, c_ * q), col, reach, strong) for a, b, c_, col, reach, strong in lights.get(key, ())]
        return self

    def air(self, model, x, y, z, yaw=0, name='Drift', scale=1.0, **k):
        """Something the magic holds up or moves about, y over the place's own zero."""
        return self.put(model, x, z, yaw, up=y, scale=scale, solid=0, loose=True, name=name, **k)

    def wall(self, model, side, u, dy=0.0, off=.03, up=None, scale=1.0, **k):
        """Against a wall, facing into the room: n the far one, s the front, w left, e right; u along it (x, or z)."""
        x, z, yaw = dict(n=(u, self.d - off, 180), s=(u, .33 + off, 0), w=(-self.w + off, u, 90), e=(self.w - off, u, 270))[side]; b = dict(n=(u, self.d - .7), s=(u, .9), w=(-self.w + .6, u), e=(self.w - .6, u))[side]
        return self.put(model, x, z, yaw, up=self.y(*b, up) + dy, scale=scale, **k)

    def mark(self, kind, x, z, yaw=0, dy=0.0, up=None, **k):
        self.L.group = self.group
        with self.here():
            self.L.mark(kind, (x, self.y(x, z, up) + dy, z), yaw, **k)
        return self

    def lamp(self, x, y, z, colour=WARM, reach=11, strength=1.15):
        self.L.group = self.group
        with self.here():
            self.L.lamp((x, y, z), colour, reach, strength)
        return self

    def rug(self, x, z, i=0, yaw=0, scale=1.0, up=None, lift=.004, **k):
        return self.put('WovenRug%d' % i, x, z, yaw, dy=lift, up=up, scale=scale, solid=0, **k)

    def ramps(self, floor=None):
        """The slopes over its stairs."""
        self.L.group = self.group
        with self.here():
            [self.L.box(p, z, turn=t, name='StairWalk') for p, z, t in (floor or self.F).boxes()]
        return self

    # ---- things that go together
    def supper(self, x, z, kind=1, yaw=0, up=None, benches=(1, 1)):
        """A long table and a bench either side."""
        a = math.radians(yaw); self.put('PlankTable%d' % kind, x, z, yaw, up=up)
        for q, on in zip((-1, 1), benches):
            on and self.put('PlankBench', x + q * .92 * math.sin(a), z + q * .92 * math.cos(a), yaw + (0 if q < 0 else 180), up=up)
        return self

    def lounge(self, x, z, yaw=0, up=None, rug=0, sides=(1, 1), table='WagonTable', **k):
        """A sofa facing yaw, chairs at the sides, a table in the middle, a rug under it."""
        a = math.radians(yaw); f, r = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)]); at = lambda u, v: (x + r[0] * u + f[0] * v, z + r[1] * u + f[1] * v)
        if rug is not None:
            self.rug(*at(0, .15), rug, yaw, 1.05, up=up)
        self.put('HideSofa0', *at(0, -1.45), yaw, up=up, **k); table and self.put(table, *at(0, .1), yaw + 30, up=up, scale=.8, **k)
        for q, on in zip((-1, 1), sides):
            on and self.put('HideSofa1', *at(q * 1.75, .15), yaw - q * 78, up=up, **k)
        return self

    def round_(self, x, z, n=4, r=1.25, chair='BarrelSeat', table='WagonTable', up=None, turn=20, **k):
        self.put(table, x, z, turn, up=up, **k)
        for j in range(n):
            a = math.radians(turn + 360 * j / n); self.put(chair, x + r * math.sin(a), z + r * math.cos(a), math.degrees(a) + 180, up=up, **k)
        return self

    def fill(self, what, lo, hi, ok=None, ways=(), gap=1.3, most=40, seed=0, y=None):
        """Leaves no bare floor between lo and hi (x, z): what(k) -> [(model, how far it reaches, scale, {slots})...] for the k-th thing, biggest first."""
        L = self.L; L.group = self.group; me = self
        with self.here():
            f = (lambda x, z: None if ok is not None and not ok(x, z) else me.y(x, z) if y is None else y(x, z)); S = fill.Space(L, f, lo, hi); [S.way(p, w) for p, w in ways]
        self.minds(S, y is not None); r = np.random.default_rng(seed); self.was = (lo, hi, ok, ways) if y is None else getattr(self, 'was', None)

        def put(x, z, space, k):
            for m, reach, scale, kw in what(k, r):
                if reach <= space:
                    me.put(m, x, z, kw.pop('yaw', None) if 'yaw' in kw else float(r.uniform(0, 360)), scale=scale, up=None if y is None else y(x, z), **kw); return reach
            return 0
        return S.run(put, gap, most)

    def minds(self, S, up=False):
        """What the floor itself has standing on it: posts, partitions, stairs (and room to get on and off them)."""
        F = self.F
        if not hasattr(F, 'D'):
            return
        O = [] if up else [(x, z, 1, 0, w / 2, w / 2, y0, y1) for x, z, y0, y1, w, *_ in F.C]
        for a, b, y, h, t, *_ in F.walls:
            d = np.array(b) - a; l = np.linalg.norm(d); O.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, d[0] / l, d[1] / l, l / 2, t / 2 + .05, y, y + h))
        for a, b, w, y0, y1, *_ in F.F:
            a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d); d /= l; n = max(1, int(l / .5))
            for k in range(n):
                h = y0 + (y1 - y0) * (k + .5) / n; c = a + d * l * (k + .5) / n; O.append((c[0], c[1], d[0], d[1], l / n / 2, w / 2, min(y0, h - 2.0), h + 2.2))
            [S.way([tuple(q)], w / 2 + .55) for q in (a - d * .5, b + d * .5)]
        for a, b, w, y0, y1 in F.ramps:             # (steps cut in the floor as well)
            l = np.linalg.norm(b - a); d = (b - a) / l; S.way([tuple(a - d * .5), tuple(b + d * .5)], w / 2 + .1) if not any(np.allclose(a, f[0]) and np.allclose(b, f[1]) for f in F.F) else None
        for k in O:
            S.O.append(k); S.D = np.minimum(S.D, S.far(k))

    def rugs(self, most=3, seed=0, gap=1.35):
        """Rugs where there's still bare floor to walk on: they're in nobody's way."""
        L = self.L; L.group = self.group; lo, hi, ok, _ = self.was; me = self; r = np.random.default_rng(seed)
        with self.here():
            S = fill.Space(L, lambda x, z: None if ok is not None and not ok(x, z) else me.y(x, z), lo, hi); m, o = L._at[-1]
            for q in L.items:                   # (and not on top of one another)
                if q['k'] == 'm' and q['group'] == self.group and 'Rug' in q['model']:
                    p = m.T @ (q['pos'] - o); a, b = (np.array(v) * q['scale'] for v in fill.size(q['model'])); t = m.T @ fill.turned(q); S.O.append((p[0], p[2], t[0, 0], -t[2, 0], b[0], b[2], p[1] - 1, p[1] + 2)); S.D = np.minimum(S.D, S.far(S.O[-1]))
        self.minds(S)

        def put(x, z, space, k):
            for i, reach, half in ((0, 1.9, 1.55), (1, 1.3, 1.3)):
                if reach <= space:
                    me.rug(x, z, i, int(r.integers(4)) * 45 if i == 0 else 0); return half + .2
            return 0
        return S.run(put, gap, most)

    def lofts(self, what, gap=1.25, most=9, seed=0, walk=.75):
        """The same, for its lofts."""
        for j, (y, poly, thick, top, under, side, holes) in enumerate(self.F.D):
            P = np.array(poly); lo, hi = P.min(0), P.max(0); ok = lambda x, z: inside(poly, x, z) and not any(inside(q, x, z) for q in holes); edge = lambda x, z, r=.35: all(ok(x + r * a, z + r * b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            self.fill(what, lo + .4, hi - .3, ok=edge, y=lambda x, z, y=y: y, gap=gap, most=most, seed=seed + 40 * j)

    def hang(self, picks, seed=0, sides='wen', H=7.0, skip=(), paints=('#c84a3a', '#3a9a92', '#e0a030', '#5a6ad0'), low=1.85, high=4.35):
        """Things on its bare walls, in rows: at eye height, higher where there's nothing but wall, and along the lofts. picks: WallThings; skip: (side, from, to) left alone."""
        L, F = self.L, self.F; w, d = self.w, self.d; R = {q: [] for q in sides}; m, o = self.here().__enter__()._at[-1]; L._at.pop(); from hublay import rot
        near = lambda q, lo, hi: dict(n=(d - hi[2], lo[0], hi[0]), w=(lo[0] + w, lo[2], hi[2]), e=(w - hi[0], lo[2], hi[2]))[q]
        for q in L.items:
            if q['group'] != self.group or q['k'] not in 'mk' or 'l' in q.get('flags', ''):
                continue
            p = m.T @ (q['pos'] - o)
            if q['k'] == 'm':
                n = q['model'].split('/')[1]
                if fill.skin(q['model']):
                    continue
                a, b = (np.array(v) * q['scale'] for v in fill.size(q['model'])); r = m.T @ rot(q['turn']); C = np.array([p + r @ [(a, b)[i & 1][0], (a, b)[i >> 1 & 1][1], (a, b)[i >> 2][2]] for i in range(8)])
            elif q['kind'] in ('mirror', 'video', 'board', 'darts', 'lampswitch', 'settings', 'videopanel'):
                h = (q['kw'].get('w', 1.6 if q['kind'] == 'board' else .8) / 2, q['kw'].get('h', 2.0 if q['kind'] == 'board' else .8) / 2); C = np.array([p - [h[0], h[1], h[0]], p + [h[0], h[1], h[0]]])
                if abs(p[0]) < w - .5:
                    C[:, 2] = p[2]
                else:
                    C[:, 0] = p[0]
            else:
                continue
            lo, hi = C.min(0), C.max(0)
            for side in sides:
                g, u0, u1 = near(side, lo, hi)
                if g < .85:
                    R[side].append((u0 - .12, u1 + .12, lo[1] - .12, hi[1] + (.12 if hi[1] - lo[1] > 1.2 else .25)))
        rng = np.random.default_rng(seed); deck = lambda x, z: [y for y, poly, _, _, _, _, holes in F.D if inside(poly, x, z) and not any(inside(q, x, z) for q in holes)]; last = []; k = 0
        for side in sides:
            U = np.arange(-w + .4, w - .3, .2) if side == 'n' else np.arange(.9, d - .3, .2); at = lambda u, g=.45: dict(n=(u, d - g), w=(-w + g, u), e=(w - g, u))[side]; B = R[side] + [(a, b, -5, 20) for q, a, b in skip if q == side]; base = [F.y(*at(u)) for u in U]; dk = [deck(*at(u)) for u in U]
            for a, b, fw, y0, y1, *_ in F.F:        # stairs along it
                a, b = np.array(a, float), np.array(b, float); D_ = b - a; l = np.linalg.norm(D_); D_ /= l
                for u in U:
                    e = np.array(at(u, .6)) - a; t = e @ D_; v = abs(e @ [-D_[1], D_[0]])
                    if -.4 < t < l + .4 and v < fw / 2 + .1:
                        h = y0 + (y1 - y0) * np.clip(t / l, 0, 1); B.append((u - .12, u + .12, h - .7, h + 1.0))
            for a, b, y, h, *_ in F.walls:          # partitions that meet it
                for p in (a, b):
                    g = dict(n=d - p[1], w=p[0] + w, e=w - p[0])[side]; g < .5 and B.append(((p[0] if side == 'n' else p[1]) - .2, (p[0] if side == 'n' else p[1]) + .2, y, y + h))
            [B.append((u - .12, u + .12, y - .5, y + .85)) for u, ys in zip(U, dk) for y in ys]; [B.append((x_ - .3, x_ + .3, y0, y1)) for x, z, y0, y1, *_ in F.C for x_ in ((x,) if side == 'n' and z > d - .6 else (z,) if side != 'n' and abs((w if side == 'e' else -w) - x) < .6 else ())]
            rows = [(1, lambda i: base[i] + low, 1.0), (2, lambda i: base[i] + high if not dk[i] else 99, 1.35), (3, lambda i: dk[i][0] + low - .1 if dk[i] else 99, 1.0)]
            for n_, v, tall in rows:
                i = 0
                while i < len(U):
                    pick = None
                    for j in rng.permutation(len(picks)):
                        c = picks[j]; a, b = (np.array(q) for q in fill.size(self.family + '/' + self.hung % c)); wd, hh = b[0] - a[0], (b[1] - a[1]) / 2; vv = v(i)
                        if hh > tall or c in last or vv > 50 or U[i] + wd > U[-1] + .3:
                            continue
                        i1 = min(len(U) - 1, i + int(wd / .2) + 1); vs = [v(q) for q in range(i, i1 + 1)]
                        if max(vs) - min(vs) > .02 or vv + hh > H - .2 or vv - hh < base[i] + .8 or any(q1 > U[i] and q0 < U[i] + wd and r1 > vv - hh and r0 < vv + hh for q0, q1, r0, r1 in B):
                            continue
                        pick = (c, wd, hh, vv, a, b); break
                    if pick is None:
                        i += 1; continue
                    c, wd, hh, vv, a, b = pick; x, z = at(U[i] + wd / 2, .012); yaw = dict(n=180, w=90, e=270)[side]; self.put(self.hung % c, x, z, yaw, up=vv - (a[1] + b[1]) / 2, solid=0, Paint=paints[k % len(paints)], Fabric=paints[(k + 2) % len(paints)] if c != 4 else '#ffd070'); B.append((U[i], U[i] + wd, vv - hh, vv + hh)); last = (last + [c])[-4:]; k += 1; i += int((wd + float(rng.uniform(.35, .8))) / .2) + 1
        return k


def row(name):
    """A house's frame: where, which way."""
    if name in SOUTH:
        x0, x1, d = SOUTH[name]; return (((x0 + x1) / 2, BASE[2], SOUTH_Z), 180)
    q, st, z0, z1, d = ROOMS[name]; return ((q * FRONT[st], BASE[st], (z0 + z1) / 2), 90 * q)


def room(L, name):
    return L.at(*row(name))


def cliff(k):
    q, z = CLIFF[k]; return ((q * FRONT[3], BASE[3], z + CELL / 2), 90 * q)


HUB = ((0, 0, 0), 0)

SHELLS = dict(
    Store=dict(Wall='SideCream', Roof='Shingles', Paper='StripeMint', Ceil='TinCream', Paint='#3a9a92', Fabric='#e8604c'), Barber=dict(Wall='SideRose', Paint='#c84a4a', Paper='StripeCream', Ceil='TinRed'), Saddler=dict(Wall='SideOchre', Roof='Shingles', Paper='Boards', Paint='#7a4a30', Wood='Timber'),
    Wand=dict(Wall='SideIndigo', Paper='StarPaper', Ceil='Beams', Paint='#5a48b0', Glow='#ffe080*1'), Assay=dict(Stone='CutStone', Trim='AdobeWhite', Paint='#3a7a5a', Paper='StripeGold', Ceil='TinTeal'), Marshal=dict(Adobe='AdobeSand', Roof='Shingles', Wood='Timber', Paint='#3a5a8a', Paper='AdobeWhite', Trim='Timber'),
    Barn=dict(Wall='PlankRed', Paint='#c0503c', Paper='Boards', Ceil='Boards'), Games=dict(Wall='SideTeal', Paint='#3aa06a', Glow='#ffd060*1', Paper='RedPaper', Ceil='TinTeal'), Fossil=dict(Stone='Rubble', Paper='CutStone', Glow='#60e0ff*1', Wood='Timber'), Wardrobe=dict(Wall='SidePink', Paint='#e07aa8', Fabric='#fff0f4', Paper='StripeRose', Ceil='TinCream'),
    Kitchen=dict(Adobe='AdobePink', Paper='AdobeSand', Ceil='Thatch', Paint='#3a8ac0', Wood='Timber'), Press=dict(Adobe='AdobeSand', Paper='AdobeWhite', Ceil='Boards', Paint='#e0a030', Wood='Timber'), Lodge=dict(Glow='#ffd070*1', Wood='Timber'), Music=dict(Glow='#80e0ff*1', Wood='Timber'),
    Bath=dict(Adobe='AdobeWhite', Paint='#3a9ac0', Paper='AdobeWhite'), Depot=dict(Wall='PlankCream', Paint='#3a7a5a', Glass='#ffe0a0*1', Paper='StripeMint', Ceil='Boards'), Garden=dict(Glass='#c8ffe0*0.8', Paint='#3a9a70', Paper='AdobeWhite', Ceil='Boards'),
    Welcome=dict(Wall='Boards', Wood='Timber', Paper='StripeCream', Paint='#c84a3a', Fabric='#ffd070', Roof='Shingles', Ceil='Boards'), Glass=dict(Adobe='AdobeWhite', Paper='StripeBlue', Ceil='Thatch', Paint='#5a6ad0', Glow='#ffe0a0*1', Wood='Timber'))
FLOORING = dict(
    Store=dict(Floor='PaleFloor', Floor2='Woven', Step='PaleFloor'), Barber=dict(Floor='Chequer', Floor2='Parquet', Step='Parquet'), Saddler=dict(Floor='OldFloor', Floor2='Woven', Step='OldFloor'), Wand=dict(Floor='Parquet', Floor2='Marble', Step='CutStone', Side='Rubble'), Assay=dict(Floor='Marble', Floor2='Painted', Step='CutStone'),
    Marshal=dict(Floor='OldFloor', Floor2='Woven', Step='OldFloor'), Barn=dict(Floor='Straw', Floor2='OldFloor', Step='OldFloor', Wood='Boards'), Games=dict(Floor='Parquet', Floor2='Chequer', Step='Parquet'), Fossil=dict(Floor='CutStone', Floor2='Marble', Step='CutStone', Wood='Timber'), Wardrobe=dict(Floor='PaleFloor', Floor2='Velvet', Step='PaleFloor', Wood='WhiteWood'),
    Kitchen=dict(Floor='Brick', Floor2='Woven', Step='Brick', Side='AdobePink', Trim='Painted'), Press=dict(Floor='PaleFloor', Floor2='OldFloor', Step='PaleFloor'), Lodge=dict(Floor='CutStone', Floor2='Woven', Step='CutStone', Side='Rubble', Trim='CutStone'), Music=dict(Floor='Parquet', Floor2='Marble', Step='Parquet', Side='Rubble'),
    Bath=dict(Floor='SunPave', Tile='Painted', Trim='Marble', Side='CutStone'), Depot=dict(Floor='PaleFloor', Floor2='Woven', Step='PaleFloor'), Garden=dict(Floor='Brick', Floor2='Painted', Step='Brick', Stone='Rubble', Grass='Grass', Bed='RiverBed'),
    Welcome=dict(Floor='PaleFloor', Floor2='Woven', Step='PaleFloor'), Glass=dict(Floor='Marble', Floor2='Painted', Step='Marble', Wood='Timber'))


# ------------------------------------------------------------------ the land
def canyon(L):
    L.group = 'Canyon'
    for i in range(len(PARTS)):
        L.put('Archrock/Canyon%d' % i, solid=True)
    for i in range(8):
        L.put('Archrock/Desert%d' % i)
    L.put('Archrock/FallsTop')
    for i in range(4):
        L.put('Archrock/Arch%d' % i, solid=True)
    r = np.random.default_rng(4)                # buttes out in the desert, near and far
    for k, (b, d, h) in enumerate(((20, 175, 3.4), (52, 150, 2.6), (75, 230, 5.0), (104, 165, 3.0), (128, 250, 5.4), (152, 190, 3.2), (178, 260, 4.4), (205, 180, 2.8), (232, 245, 5.6), (258, 160, 3.0), (281, 235, 4.8), (306, 170, 3.4), (331, 255, 5.2), (352, 300, 6.4), (8, 320, 5.6), (38, 290, 4.6))):
        a = math.radians(b); x, z = d * math.sin(a), 4 + d * 1.25 * math.cos(a); L.put('Far/Butte%d' % (k % 4), (x, 29.5, z), k * 77, (h * 1.15, h, h * 1.15), Rock='RedRock', Top='Sand')


# ------------------------------------------------------------------ the steamer
STEAMER = ((0, BED + MAIN, 0), 0)


def steamer(L):
    L.group = 'Steamer'
    with L.at(*STEAMER):
        S = dict(Fabric='#c84a3a', Glow='#ffc060*1', Paint='#c84a3a', Glass='#ffe0a0*1')
        for n in ('SteamHull', 'FloorSteam0', 'FloorSteam1', 'FloorSteam2', 'SteamHouse0', 'SteamHouse1', 'SteamTrim', 'SteamTop'):
            L.put('Archrock/' + n, solid=True, Step='Mahogany', Ceil='TinCream' if n != 'SteamTop' else 'TinTeal', Trim='WhiteWood', Floor2='Carpet', **S)
        L.put('Archrock/WheelFrame', (0, 0, 23.6), solid=True, Trim='WhiteWood')
        for n in ('Steam0', 'Steam1', 'Steam2'):
            [L.box(p, z, turn=t, name='StairWalk') for p, z, t in FLOORS[n].boxes()]
        L.mark('wheel', (0, 3.6, 29.2), 0, r=4.6, n=6)
        L.lamp((0, 18.0, -28.5), '#ffc060', 26, 2.2); L.lamp((0, 18.0, -22), '#ffc060', 22, 1.6)          # the great lantern
        for q in (-1, 1):                       # lamps along her decks
            for z in (-20, -8, 4, 16):
                L.lamp((q * 7.5, 3.9, z), LAMP, 7, 1.0); L.lamp((q * 7.4, UP1 + 3.3, z + 3), LAMP, 7, 1.0)
        L.mark('sign', (0, UP1 - .02, -29.42), 0, text='The Dusty Lantern', size=.62)
    L.group = 'Ways'
    L.put('Archrock/BowStage', (0, BED, -49.5), 0, solid=True); L.box((0, 1.0 - .08, -45.5), (3.0, .2, 8.3), turn=(-math.degrees(math.atan2(2, 8)), 0, 0), name='StairWalk')
    for q, yaw in ((-1, 0), (1, 180)):          # planks to the boiler deck from either bank, and up to the main deck from the bed
        with L.at((q * 17.0, BANK, -11.9), yaw):
            L.put('Archrock/Gangway', solid=True); a = math.degrees(math.atan2(2.2, 8.7)); L.box((4.35, 1.1 - .06, 0), (9.0, .2, 1.9), turn=(0, 0, a), name='StairWalk'); [L.box((4.35, 1.1 + .55, e * .96), (9.0, 1.0, .08), turn=(0, 0, a), name='Rail') for e in (-1, 1)]
        for z in (-6.0, 12.0):
            with L.at((q * 13.9, BED, z), yaw):
                L.put('Archrock/Gangway', scale=(.63, .91, .85), solid=True); L.box((2.74, 1.0 - .06, 0), (5.9, .2, 1.62), turn=(0, 0, math.degrees(math.atan2(2.0, 5.48))), name='StairWalk')


# ------------------------------------------------------------------ the town's houses
def town(L):
    L.group = 'Town'
    for n, slots in SHELLS.items():
        with room(L, n):
            L.put('Archrock/Shell' + n, solid=True, **slots); L.put('Archrock/Floor' + n, solid=True, **{**dict(Wood='Timber', Trim='Timber', Deck='Boardwalk'), **slots, **FLOORING.get(n, {})}); [L.box(p, z, turn=t, name='StairWalk') for p, z, t in FLOORS[n].boxes()]
    for q, st, z in WELLS:
        i = (st - 1) * 2 + (z in OPEN)
        with L.at((q * FRONT[st], BASE[st], z + SLOT / 2), 90 * q):
            L.put('Archrock/Well%d' % i, solid=True, Wall='Boards', Adobe='AdobeSand', Wood='Timber'); [L.box(p, s, turn=t, name='StairWalk') for p, s, t in WELLS_[i].boxes()]; L.lamp((0, 3.0, 6.5), LAMP, 9, 1.2)
    # where a row of them stops and the cliff takes over
    for st, z, e in ((1, -62, -1), (1, 44.2, 1), (2, -62, -1), (2, -8, 1), (2, 20, -1), (2, 43.6, 1), (3, -62, -1), (3, -14, 1), (3, 21, -1), (3, 45, 1)):
        for q in (-1, 1):
            zz = 57 if (q, st, z) == (-1, 3, 45) else z; L.put('Archrock/Buttress%d' % (st == 3), (q * FRONT[st], FLOOR[st], zz + e * 1.0), 90 * q, solid=True)
    for k in range(len(CLIFF)):
        with L.at(*cliff(k)):
            L.put('Archrock/CliffFront%d' % (k % 4), solid=True, Adobe=('AdobePink', 'AdobeWhite', 'AdobeRust')[k % 3], Stone=('CutStone', 'Rubble')[k // 2 % 2], Roof='Thatch', Trim='Timber', Wood='Timber', Glow='#ffc860*0.8', Glass='#ffd890*1', Paint=('#3a9a92', '#c84a3a', '#e0a030', '#5a6ad0')[k % 4])


# ------------------------------------------------------------------ the ways up, down and across
def ways(L):
    L.group = 'Ways'; W = dict(Wood='Timber', Trim='Timber')
    for q in (-1, 1):
        # from the river bed to the banks
        L.put('Archrock/BankStair', (q * 15.6, BED, -53 if q < 0 else -35), 0 if q < 0 else 180, solid=True); L.put('Archrock/BankStair', (q * 18.25, BED, 27 if q < 0 else 38), 0 if q < 0 else 180, solid=True)
        for x, z in ((q * 15.6, -53 if q < 0 else -35), (q * 18.25, 27 if q < 0 else 38)):
            with L.at((x, BED, z), 0 if q < 0 else 180):
                L.box((0, 2.55 - .1, 4.55), (2.6, .2, 10.3), turn=(-math.degrees(math.atan2(5, 9)), 0, 0), name='StairWalk'); L.box((1.2, 3.1, 4.5), (.1, 1.0, 10.3), turn=(-math.degrees(math.atan2(5, 9)), 0, 0), name='Rail')
        # from where you arrive to the banks
        i = 0 if q < 0 else 1
        with L.at((q * 8.5, BANK, -82.6)):
            L.put('Archrock/ArrivalStair%d' % i, solid=True, **W); [L.box(p, s, turn=t, name='StairWalk') for p, s, t in STAIRS['Arrival%d' % i].boxes()]
        # rope bridges to the steamer's top deck
        with L.at((q * 26.8, LEDGE, 22.4), 180 if q > 0 else 0):
            L.put('Archrock/RopeBridge0', (0, -.9, 0)); [L.box((p[0], p[1] - .9, p[2]), s, turn=t, name='StairWalk' if abs(p[2]) < .1 else 'Rail') for p, s, t in bridge_ramps(0)]
        # the way round the arch's foot, and the lifts
        with L.at((q * 31.6, ROOST, 6), 90 * q):
            L.put('Archrock/HangWalk', solid=True, **W); [L.lamp((x, 2.4, .8), LAMP, 7, 1.0) for x in (-10.5, -3.5, 3.5, 10.5)]
    # the long bridge across the canyon on the roost, resting on two towers
    for i, x in enumerate((-35.65, -9.45, 16.75)):
        with L.at((x, ROOST, 40.8)):
            L.put('Archrock/RopeBridge1'); [L.box(p, s, turn=t, name='StairWalk' if abs(p[2]) < .1 else 'Rail') for p, s, t in bridge_ramps(1)]
    for q in (-1, 1):
        L.put('Archrock/BridgeTower', (q * 13.1, BED, 40.8), 0 if q < 0 else 180, solid=True, **W); L.lamp((q * 13.1, ROOST + 2.6, 40.8), LAMP, 11, 1.4)
    # up inside the arch, over its back, and the lookout
    L.put('Archrock/Chimney', (0, LEDGE, 0), solid=True, Glow='#80e0ff*1', Wood='Timber'); n = 40
    for k in range(n):
        (b0, y0), (b1, y1) = spiral(k / n), spiral((k + 1) / n); r = 3.55; a, b = (np.array([CX + r * math.sin(math.radians(t)), y, 6.0 + r * math.cos(math.radians(t))]) for t, y in ((b0, y0), (b1, y1))); d = b - a; l = math.hypot(d[0], d[2]); m = (a + b) / 2; L.box((m[0], LEDGE + m[1] + .02, m[2]), (2.7, .2, math.hypot(l, d[1]) + .35), turn=(-math.degrees(math.atan2(d[1], l)), math.degrees(math.atan2(d[0], d[2])), 0), name='StairWalk')
    [L.lamp((CX, LEDGE + y, 6), GHOST, 11, 1.3) for y in (2, 8, 14, 20, 26)]; [L.lamp((-41, LEDGE + y + 2.6, 6), LAMP, 8, 1.1) for y in (0, 7.5)]
    L.put('Archrock/ArchStep', solid=True); P = arch_path()
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        L.box(((x0 + x1) / 2, (y0 + y1) / 2 - .06, 6), (math.hypot(x1 - x0, y1 - y0) + .1, .2, 2.8), turn=(0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))), name='StairWalk'); [L.box(((x0 + x1) / 2, (y0 + y1) / 2 + .6, 6 + e * 1.55), (math.hypot(x1 - x0, y1 - y0) + .1, 1.2, .1), turn=(0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0))), name='Rail') for e in (-1, 1)]
    with L.at((0, CROWN, 6)):
        L.put('Archrock/CrownDeck', solid=True, Floor2='Woven', **W); [L.box(p, s, turn=t, name='StairWalk') for p, s, t in STAIRS['Crown'].boxes()]
    for q, x, z, yaw in ((-1, -10.0, -2.85, 0), (1, 10.0, 14.85, 180)):
        L.put('Archrock/LiftFoot', (x, BED, z), yaw, Paint='#e0a030'); L.lamp((x, BED + 1.8, z), LAMP, 7, 1.1); L.put('Archrock/LiftHead', (x, CROWN, z), yaw, solid=.9); name = 'West' if q < 0 else 'East'
        L.mark('way', (x, BED + .10, z), yaw + 180, name=name, n=0, seconds=19, to='the arch'); L.mark('way', (x, CROWN + .02, z), yaw, name=name, n=1, to='the river bed')
    # the station platform
    with L.at((33.85, BASE[2] - .03, -3.0), 270):
        L.put('Archrock/Platform', solid=True, **W); [L.box(p, s, turn=t, name='StairWalk') for p, s, t in STAIRS['Platform'].boxes()]


_tops = {}


def top_line(name):
    """The line of a house's false front, in its own frame: (x, y) from left to right as you face it (None: it hasn't one)."""
    if name not in _tops:
        import props
        import props_archrock3 as p3
        from psxkit.sculpt import Sculpt
        got, was = [], p3.front

        def front(s, w, st, holes, top, *a, **k):
            got.append(list(top)); return was(s, w, st, holes, top, *a, **k)
        p3.front = front
        try:
            next(e for e in props.load()['Archrock'] if e[0] == 'Shell' + name)[1](Sculpt(name))
        finally:
            p3.front = was
        _tops[name] = got[0] if got else None
    return _tops[name]


def layout(only=None):
    import lay_archrock_out as o
    import lay_archrock_rooms as r
    L = Lay('Archrock'); look(L); canyon(L); steamer(L); town(L); ways(L); r.rooms(L, only); o.outdoors(L); return L


def ALSO():
    """Models the game puts here itself, which want a place on the hub's picture too: a private room's insides."""
    import props
    return ['Dorm/' + e[0] for e in props.load()['Dorm']]
