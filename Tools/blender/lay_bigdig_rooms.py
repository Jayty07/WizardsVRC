"""What's in each of Bigdig's rooms (lay_bigdig.py has the cogs and the buildings): the four shops, the hotel's lobby, the Boiler, the clock room, the big shed,
the canteen and the three dens in the wall. Each is laid out in its own frame: x along its front (to the right as you go in), z in from the door; the round ones
round their middle, by bearing. lay_bigdig_out.py has everything under the open cavern."""
import math

import numpy as np

import fill
from floors import inside
from lay_archrock import Place
from lay_bigdig import GOLD, HUB, LAMP, PINK, TEAL, WARM, row
from props_bigdig import BOILER, COGS, DENS, HOTEL, pt
from rooms_bigdig import FLOORS

# where you can sit on things: x, z, which way you look (from the way it faces), how high
SEATS = {
    'Settle0': [(-.72, .02, 0, .50), (0, .02, 0, .50), (.72, .02, 0, .50)], 'Settle1': [(0, .02, 0, .50)], 'Settle2': [(-.90, .19, 24, .50), (0, 0, 0, .50), (.90, .19, -24, .50)], 'Pew0': [(-.32, .06, 0, .49), (.32, .06, 0, .49)], 'Pew1': [(-.6, 0, 0, .53), (0, 0, 0, .53), (.6, 0, 0, .53)], 'Pew2': [(-.30, .10, 0, .52), (.30, .10, 0, .52)],
    'Perch0': [(0, 0, 0, .56)], 'Perch1': [(0, 0, 0, .84)], 'Perch2': [(0, .06, 0, .42)], 'Perch3': [(0, 0, 0, .50)], 'Hammock0': [(.1, 0, 0, .52)], 'Hammock1': [(.1, 0, 0, .60)], 'TubSeat': [(0, .06, 0, .52)], 'Bunk': [(.1, .10, 0, .62)], 'SteamTub': [(1.10 * math.sin(a), 1.10 * math.cos(a), math.degrees(a) + 180, .57) for a in np.radians((62, 121, 180, 239, 298))],
    'TramCar': [(x + d, -.70, 0, .96) for x in (-2.5, 0, 2.5) for d in (-.5, .5)], 'MineCart1': [(0, -.18, 0, .74)], 'FishTank': [(2.7 * math.sin(a), 2.7 * math.cos(a), math.degrees(a), .46) for a in np.arange(8) * math.tau / 8]}
SEATS.update({'Room/SideChair': [(0, .05, 0, .5)], 'Room/Stool': [(0, 0, 0, .55)]})
# the light a thing gives: where, its colour, how far, how strong
LIGHTS = {
    'StreetLamp0': [(.74, 2.8, 0, LAMP, 10, 1.4)], 'StreetLamp1': [(0, 3.1, 0, LAMP, 10, 1.3)], 'StreetLamp2': [(0, 2.0, .35, TEAL, 8, 1.1)], 'Pendant0': [(0, -1.75, 0, LAMP, 8, 1.2)], 'Pendant1': [(0, -2.05, 0, LAMP, 10, 1.4)], 'Pendant2': [(0, -1.6, 0, LAMP, 7, 1.0)], 'Pendant3': [(0, -2.3, 0, LAMP, 13, 1.6)], 'Bar2': [(0, 1.7, .4, LAMP, 5, .9)], 'BackBar': [(0, 1.7, .9, '#ffc070', 5, .9)],
    'TableLamp0': [(0, .5, .4, LAMP, 3.5, .8)], 'TableLamp1': [(0, .6, .2, TEAL, 3, .7)], 'TableLamp2': [(0, .6, 0, LAMP, 3.5, .8)], 'Arcade0': [(0, 1.6, .9, LAMP, 4, .8)], 'Arcade1': [(0, 1.5, .8, TEAL, 4, .8)], 'Arcade2': [(0, 1.7, .8, PINK, 4, .8)], 'Arcade3': [(0, 1.6, .5, PINK, 4, .7)], 'Jukebox': [(0, 1.4, .9, PINK, 5, 1.0)], 'Vendor0': [(0, 1.3, 1.0, LAMP, 5, .9)], 'Vendor1': [(0, 1.7, .7, LAMP, 5, .9)], 'Vendor2': [(0, 2.2, 1.0, LAMP, 5, .8)],
    'Oracle': [(0, 1.5, .8, TEAL, 4.5, .9)], 'KeyEngine': [(0, 3.4, .9, PINK, 6, .9), (-2.8, 3.6, .5, LAMP, 6, 1.0), (2.8, 3.6, .5, LAMP, 6, 1.0)], 'SetEngine': [(0, 1.6, .9, TEAL, 4, .7)], 'WayPole': [(0, 5.3, .3, LAMP, 8, 1.0)], 'TramCar': [(-2, 2.5, .4, LAMP, 6, 1.0), (2, 2.5, .4, LAMP, 6, 1.0)], 'DeepBell': [(0, 2.4, 2.3, GOLD, 8, 1.3)], 'BonkBox': [(0, 2.3, .2, LAMP, 4.5, .9)],
    'Decks': [(0, 1.4, .3, TEAL, 6, 1.0)], 'WandRack0': [(0, 1.4, .9, '#ffd090', 4.5, .8)], 'WandRack1': [(0, 2.0, .3, TEAL, 6, 1.1)], 'Vat0': [(0, 1.4, .2, '#a0ff80', 5, .9)], 'Vat1': [(0, 1.3, .5, '#a0ff80', 4.5, .8)], 'Vat2': [(0, 1.0, .9, '#a0ff80', 4, .7)], 'BlastFurnace': [(0, 1.8, 4.4, '#ff9a40', 15, 2.2), (0, .8, 6.4, GOLD, 8, 1.4), (0, 10.4, 0, '#ff9a40', 14, 1.6)], 'Smithing0': [(0, 1.3, .1, '#ff9a40', 4, .8)], 'Smithing1': [(0, 1.4, .4, GOLD, 6, 1.1)],
    'Walker': [(0, 4.6, 2.8, LAMP, 9, 1.3), (0, 7.0, 0, TEAL, 7, 1.0)], 'Engine0': [(0, .8, 1.1, '#ff9a40', 6, 1.2)], 'Engine1': [(0, 1.1, .8, TEAL, 5, .9)], 'FireDrum': [(0, 1.25, 0, '#ff9040', 9, 1.5)], 'SteamTub': [(0, 1.3, 0, GOLD, 5, 1.0)], 'PitGear0': [(0, 2.8, 0, LAMP, 8, 1.2)], 'PitGear2': [(0, 2.0, .9, PINK, 5, .8)], 'Stall0': [(-.5, 1.6, .5, '#ff9a40', 5, 1.0), (0, 2.1, 1.3, LAMP, 6, .9)], 'Stall1': [(0, 1.7, .7, LAMP, 7, 1.3)], 'Stall2': [(0, 2.1, 1.2, LAMP, 6, 1.0)], 'Stall3': [(0, 2.1, 1.2, LAMP, 6, 1.0)],
    'PosterPost': [(0, 3.4, .5, LAMP, 7, 1.0)], 'Dockside1': [(.55, 2.0, .3, LAMP, 6, 1.0)], 'QuayCrane': [(-1.6, 2.2, 1.8, LAMP, 8, 1.1)], 'PipeArch0': [(0, 3.4, 0, LAMP, 8, 1.2)], 'PipeArch1': [(-3, 4.7, 0, LAMP, 7, 1.0), (3, 4.7, 0, LAMP, 7, 1.0)], 'PipeArch2': [(0, 4.5, .7, LAMP, 6, .8), (0, 4.5, -.7, LAMP, 6, .8)], 'FishTank': [(0, 2.6, 3.0, TEAL, 9, 1.0), (0, 2.6, -3.0, TEAL, 9, 1.0), (3.0, 2.6, 0, TEAL, 9, 1.0), (-3.0, 2.6, 0, TEAL, 9, 1.0)], 'Projector': [(0, 1.3, 1.4, WARM, 4, .8)],
    'GiantCap0': [(1.6, 5.6, 1.6, '#80ffe0', 10, 1.2)], 'GiantCap1': [(1.0, 3.6, 1.6, '#ffa0e0', 8, 1.1)], 'GiantCap2': [(0, 1.8, 2.3, '#80ffe0', 7, 1.0)], 'GiantCap3': [(0, 2.0, 1.4, '#ffd080', 6, .9)], 'PipePot1': [(0, 1.2, .6, '#80ffe0', 3.5, .6)], 'Bench1': [(0, 1.5, .3, WARM, 4.5, .9)], 'Shelf2': [(0, 1.3, 1.1, '#ffc070', 4, .7)], 'Scrap3': [], 'Crate2': [(0, 1.0, .2, LAMP, 3, .6)], 'Tinman0': []}
# what you bump into (a share of its size, boxed); anything not here you can walk through, or it says so where it's put
SOLID = dict(Settle=.92, Pew=.9, Perch=.8, Hammock=.5, TubSeat=.8, Bunk=.97, CogTable=.72, LongTable=.95, Bar=.98, BackBar=.98, Shelf=.98, Till=.98, Bench=.95, StreetLamp=.35, KeyEngine=.96, SetEngine=.9, WayPole=.16, Arcade=.94, Jukebox=.8, Vendor=.88, Oracle=.92, BonkBox=.94, Decks=.96, Speaker=.94, Mannequin=.5, Rail=.7, WandRack=.8, GemCase=.92, Vat=.85,
             Smithing=.9, Scrap=.85, Crate=.88, MineCart=.85, WalkerLeg=.8, Engine=.88, FireDrum=.9, Dockside=.6, PitGear=.6, Periscope=.6, GiantCap=.22, PipePot=.85, Moss=0, Stall=.92, PosterPost=.9, Tinman=.8, FishTank=.92, Projector=.6, TableLamp=.8)
QUILTS = ('Quilt', 'QuiltTeal', 'QuiltPlum', 'QuiltMustard', 'QuiltBlue')
PAINT = ('#c84a3a', '#3f9a90', '#e0a030', '#4a70b0', '#8a4a80', '#5a9a4a')
CLOTH = ('#ffd070', '#e8604c', '#50b8a8', '#ff9ac8', '#7a8ae8', '#f0dcb0')
GLOWCAP = (('#c84a80', '#ffb0e0*1'), ('#3f8a9a', '#80ffe0*1'), ('#d08a30', '#ffe080*1'), ('#7a4ab0', '#c0a0ff*1'), ('#4a9a5a', '#c0ff90*1'))


class Spot(Place):
    """Somewhere in Bigdig with a floor."""
    family, hung = 'Bigdig', 'WallBit%d'
    tables = lambda self: (SEATS, LIGHTS, SOLID)

    def mat(self, x, z, i=0, yaw=0, scale=1.0, up=None, **k):
        return self.put('Mat%d' % i, x, z, yaw, dy=.004, up=up, scale=scale, solid=0, **k)

    def rug(self, x, z, i=0, yaw=0, scale=1.0, up=None, lift=.004, **k):
        return self.mat(x, z, i, yaw, scale, up, **k)

    def lounge(self, x, z, yaw=0, up=None, mat=0, sides=(1, 1), table=0, q=0, **k):
        """A settee facing yaw, armchairs at its sides, a table in the middle, a rug under it."""
        a = math.radians(yaw); f, r = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)]); at = lambda u, v: (x + r[0] * u + f[0] * v, z + r[1] * u + f[1] * v); k = {**dict(Quilt=QUILTS[q % 5], Paint=PAINT[(q + 2) % 6]), **k}
        if mat is not None:
            self.mat(*at(0, 0), mat, yaw, 1.05, up=up)
        self.put('Settle0', *at(0, -1.35), yaw, up=up, **k); table is not None and self.put('CogTable%d' % table, *at(0, .05), yaw + 30, up=up)
        for e, on in zip((-1, 1), sides):
            on and self.put(('Settle1', 'TubSeat')[(q + (e > 0)) % 2], *at(e * 1.65, .15), yaw - e * 78, up=up, **{**k, 'Quilt': QUILTS[(q + 1) % 5], 'Paint': PAINT[(q + 3) % 6]})
        return self

    def diner(self, x, z, n=4, kind=2, turn=20, up=None, chair='Perch0', r=1.12, q=0):
        """A cog to eat off, and drums round it."""
        self.put('CogTable%d' % kind, x, z, turn, up=up, Paint=PAINT[q % 6])
        for j in range(n):
            a = math.radians(turn + 45 + 360 * j / n); self.put(chair, x + r * math.sin(a), z + r * math.cos(a), math.degrees(a) + 180, up=up, Paint=PAINT[(q + j) % 6], Fabric=CLOTH[(q + j * 2) % 6])
        return self

    def supper(self, x, z, kind=1, yaw=0, up=None, benches=(1, 1)):
        a = math.radians(yaw); self.put('LongTable%d' % kind, x, z, yaw, up=up)
        for q, on in zip((-1, 1), benches):
            on and self.put('Pew1', x + q * .82 * math.sin(a), z + q * .82 * math.cos(a), yaw + (0 if q < 0 else 180), up=up)
        return self

    def by(self, model, b, r, turn=180, **k):
        """In a round room: at a bearing, so far out, facing the middle (turn 180) or away from it (0)."""
        p = pt(b, r); return self.put(model, p[0], p[2], b + turn, **k)

    def ringed(self, picks, R, bearings, dy=2.2, up=None, **k):
        """Things on a round room's wall, their middles dy up."""
        for j, b in enumerate(bearings):
            n = self.hung % picks[j % len(picks)]; a, c = fill.size('Bigdig/' + n); p = pt(b, R); h = self.y(p[0] * .95, p[2] * .95, up); self.put(n, p[0], p[2], b + 180, up=h + dy - (a[1] + c[1]) / 2, solid=0, Paint=PAINT[j % 6], Fabric=CLOTH[(j * 2 + 1) % 6], **k)
        return self

    def song(self, n, lo, hi, y=(1.6, 4.5), seed=0, glow='#ffd060*1'):
        """Notes the gold's singing, drifting about."""
        r = np.random.default_rng(seed); [self.air('SongNote%d' % (k % 3), r.uniform(lo[0], hi[0]), r.uniform(*y), r.uniform(lo[1], hi[1]), r.uniform(0, 360), 'Flutter', r.uniform(.6, 1.0), Glow=glow) for k in range(n)]; return self

    def sparks(self, n, lo, hi, y=(1.4, 4.4), glow='#ffd070*1', seed=0):
        r = np.random.default_rng(seed + 90); [self.air('Starfall/Firefly', r.uniform(lo[0], hi[0]), r.uniform(*y), r.uniform(lo[1], hi[1]), r.uniform(0, 360), 'Flutter', .6, Glow=glow) for _ in range(n)]; return self


def spot(L, name, floor=None, w=8.0, d=14.0, group=None, **wear):
    return Spot(L, group or 'Room' + name, row(name), floor if floor is not None else FLOORS.get(name), w, d, **wear)


# ------------------------------------------------------------------ the clutter of goblins living somewhere: (model, how far it reaches, how big, what else)
def clutter(theme, c=0):
    P, C_ = lambda k: PAINT[(c + k) % 6], lambda k: CLOTH[(c + k) % 6]; cap = lambda k: dict(Cap=GLOWCAP[(c + k) % 5][0], Glow=GLOWCAP[(c + k) % 5][1])
    small = [('Perch0', .45, 1.0, dict(Paint=P(0), Fabric=C_(1))), ('Street/Jar0', .5, 1.0, dict(Pot='#b87840')), ('Room/BookPile0', .5, 1.0, {}), ('PipePot2', .6, .9, dict(Paint=P(1), **cap(0))), ('Perch3', .5, 1.0, dict(Fabric=C_(2))), ('TableLamp1', .3, 1.2, dict(Neon='#ff9a40*1')), ('Tinman1', .5, 1.0, dict(Paint=P(2))), ('Street/Basket1', .6, .9, {}), ('Moss3', .7, .9, cap(1)), ('Crate2', .8, .8, {})]
    sets = dict(
        shop=[('Crate0', .75, .9, dict(Paint=P(0))), ('Crate1', .95, .9, dict(Paint=P(1))), ('Scrap2', .8, .9, {}), ('Street/Barrel', .6, .9, {}), ('Street/Sacks0', .8, 1.0, {}), ('GemCase1', .4, 1.0, {}), ('Scrap0', 1.1, .8, {}), ('PipePot1', .8, .9, dict(Paint=P(3), **cap(2)))],
        cosy=[('Settle1', .9, 1.0, dict(Quilt=QUILTS[c % 5], Paint=P(1))), ('TubSeat', .8, 1.0, dict(Paint=P(2))), ('Perch2', .55, 1.1, dict(Fabric=C_(0))), ('CogTable0', .75, .9, dict(Paint=P(3))), ('PipePot1', .8, 1.0, dict(Paint=P(0), **cap(0))), ('PipePot0', 1.2, .9, cap(3)), ('Perch2', .55, 1.2, dict(Fabric=C_(3)))],
        green=[('GiantCap3', 1.3, .8, cap(0)), ('Moss1', .9, 1.2, cap(1)), ('Moss0', .8, 1.3, cap(2)), ('Moss2', .6, 1.3, dict(Petal='#ff80c0', **cap(3))), ('PipePot1', .8, 1.0, dict(Paint=P(0), **cap(4))), ('Moss3', .8, 1.3, cap(1)), ('Moss0', .8, 1.6, cap(3)), ('Moss1', .9, 1.4, cap(0))],
        works=[('Scrap0', 1.1, 1.0, {}), ('Scrap1', 1.5, .9, {}), ('Scrap2', .8, 1.0, {}), ('Scrap3', 1.2, .9, dict(Paint=P(0))), ('Crate1', .95, 1.0, dict(Paint=P(1))), ('MineCart0', 1.3, .8, dict(Paint=P(2), Crystal='#ffcc50*0.6')), ('Crate0', .75, 1.0, dict(Paint=P(3))), ('Street/Barrel', .6, .9, {}), ('Engine1', 1.2, .8, dict(Paint=P(4)))],
        quay=[('Dockside0', .8, 1.0, {}), ('Crate1', .95, 1.0, dict(Paint=P(0))), ('Street/RopeCoil', .8, .8, {}), ('Street/Barrel', .6, .9, {}), ('Street/Sacks0', .8, 1.0, {}), ('Crate0', .75, .9, dict(Paint=P(1))), ('Dockside2', 1.1, .9, dict(Paint=P(2), Fabric=C_(1))), ('Street/Basket2', .6, 1.0, {})],
        town=[('PipePot0', 1.2, 1.0, cap(0)), ('PipePot1', .8, 1.1, dict(Paint=P(0), **cap(1))), ('Pew0', .9, 1.0, dict(Paint=P(1))), ('Street/Cart', 1.6, .85, dict(Paint=P(2))), ('CogTable3', .85, 1.0, dict(Paint=P(2))), ('Street/BarrelRain', .6, 1.0, {}), ('PipePot2', .6, 1.1, dict(Paint=P(3), **cap(2))), ('StreetLamp1', .6, 1.0, {}), ('Crate1', .95, .9, dict(Paint=P(4))), ('Perch0', .5, 1.0, dict(Paint=P(5), Fabric=C_(2))), ('Vendor0', .8, 1.0, dict(Paint=P(0)))])
    main = sets[theme]

    def what(k, r):
        a = [main[(k * 3 + j) % len(main)] for j in range(3)] + [small[(k * 7 + j) % len(small)] for j in range(4)]; return [(m, q, s, dict(kw)) for m, q, s, kw in sorted(a, key=lambda e: -e[1])]
    return what


def lamps(R, spots, kind=0, **k):
    """Lights on chains: (x, z, how high the beam is)."""
    [R.put('Pendant%d' % kind, x, z, j * 50, up=y, loose=True, name='Sway', Paint=PAINT[j % 6], **k) for j, (x, z, y) in enumerate(spots)]


def notice(R, what, x, z, yaw, h, scale=.95, **k):
    """A board to read, its middle h up."""
    R.put('Notice', x, z, yaw, up=h, scale=scale, solid=.6, **k); R.mark('board', x, z, yaw, up=h, what=what)


# ------------------------------------------------------------------ the shops on the square
def outfitters(L):
    R = spot(L, 'Outfitters', w=5.18, d=9.78, Paint='#c84a3a', Fabric='#ffd070', Quilt='QuiltTeal'); w = R.w; H = 6.4
    R.put('Till0', -2.9, 7.4, 180, Fabric='#ffd070'); R.mark('shop', -2.9, 8.9, 180, dy=0, label="Gearwright's Outfitters", index=0); R.mark('sign', 0, -.12, 0, dy=5.05, text="Gearwright's\nOutfitters", size=.46)
    R.wall('Shelf3', 'n', 0.0, Paint='#3f9a90'); R.wall('Shelf3', 'n', 2.6, Paint='#8a4a80', Fabric='#50b8a8'); R.put('Rail1', 4.4, 7.2, 270, Paint='#4a70b0')
    # to be measured: the step in the middle, a glass, three who'll stand still for it
    R.put('Mannequin0', -1.0, 5.5, 200, Paint='#8a4a80', Fabric='#4a70b0'); R.mark('mirror', -w + .08, 5.5, 270, dy=1.75, w=2.3, h=2.9, group='Outfitters'); R.put('Mannequin1', -4.3, 1.0, 160, Paint='#e0a030', Fabric='#50b8a8'); R.put('Mannequin2', 2.4, .95, 200); R.put('Mannequin0', -2.6, 1.0, 190, Paint='#3f9a90', Fabric='#e8604c')
    R.put('Rail0', -3.7, 3.0, 20, Paint='#3f9a90', Fabric='#e8604c'); R.put('Rail0', 2.5, 5.2, 90, Fabric='#ff9ac8', Paint='#4a70b0'); R.put('TubSeat', .6, 3.2, 200, Paint='#3f9a90'); R.put('CogTable0', 1.6, 2.7, 10, scale=.8)
    # up in the loft: hats, somewhere to wait, bolts of cloth
    R.lounge(-3.0, 8.4, 90, up=3.7, mat=3, sides=(0, 0), q=1); R.wall('Shelf3', 'n', .6, up=3.7, Paint='#c84a3a'); R.put('Mannequin2', 2.4, 9.0, 210, up=3.7, Paint='#4a70b0', Fabric='#ff9ac8'); R.put('Rail0', 4.3, 8.6, 90, up=3.7, scale=.9, Fabric='#7a8ae8'); R.put('Tinman2', 2.0, 7.6, 220, up=3.7, Paint='#e0a030')
    # it all goes on by itself: needles, a brush, hats that won't keep still
    R.air('Starfall/KnitAir', 3.2, 1.7, 4.0, 180, 'Knit', Paint='#c84a3a'); R.air('AirBit3', 1.2, 2.6, 6.8, 200, 'Paint', Paint='#e0a030', Neon='#ff90d0*1'); R.air('Archrock/AirHat0', -2.2, 3.0, 3.8, 20, 'Drift', Paint='#c84a3a'); R.air('Archrock/AirHat1', .2, 3.5, 2.4, 60, 'Drift', Paint='#3f9a90'); R.air('AirBit4', -3.8, 2.9, 5.0, 0, 'Spin', scale=.8); R.air('Tinman0', .4, .02, 4.6, 140, 'Dance', Paint='#4a70b0'); R.song(4, (-4, 1.5), (4, 6), seed=1)
    lamps(R, ((-1.0, 4.6, H - .1), (2.6, 3.0, H - .1), (-2.4, 8.4, H - .1))); [R.lamp(x, y, z) for x, y, z in ((-3.4, 3.0, 2.0), (-1.0, 3.0, 8.4), (3.6, 3.0, 8.4), (1.0, 5.6, 8.6))]
    R.hang((0, 2, 3, 5, 9, 12, 14, 15, 16, 7), 1, 'we', H, skip=(('w', 3.9, 7.0), ('w', 7.4, 8.8), ('e', 2.0, 7.6), ('e', 7.4, 8.8)))
    R.fill(clutter('shop', 0), (-w + .5, .8), (w - .4, 9.2), ways=(([(0, .3), (0, 2.4), (-2.6, 4.6), (-2.6, 6.2)], .9), ([(0, 1.4), (4.25, .7)], .8), ([(1.0, 4.4), (1.0, 8.4)], .7)), gap=1.05, most=14, seed=1); R.lofts(clutter('cosy', 0), most=4, seed=1)


def wands(L):
    R = spot(L, 'Wands', w=5.0, d=10.0, Paint='#4a70b0', Fabric='#7a8ae8', Neon='#ffb040*1', Neon2='#ff7040*1'); H = 6.4; c = lambda b, r: (r * math.sin(math.radians(b)), 5.0 + r * math.cos(math.radians(b)))          # (by bearing from its middle: 0 the back)
    R.put('Till2', 0, 7.7, 180, Fabric='#e0a030'); R.mark('shop', 0, 9.0, 180, label='Sparkwick Wands', index=1); R.mark('sign', 0, -.55, 0, dy=5.05, text='Sparkwick Wands', size=.44)
    for b in (-34, 0, 34):                      # walls of them, bending round the back
        x, z = c(b, 4.83); R.put('WandRack0', x, z, b + 180, scale=(.92, 1.05, 1), solid=.9)
    R.put('WandRack1', 0, 5.0, 0, solid=.7, Neon='#80c8ff*1', Neon2='#ff90ff*1'); R.put('Bench1', *c(96, 3.5), 276, Neon='#80c8ff*1'); R.put('Bench0', *c(-88, 3.6), 92); R.put('GemCase0', *c(-128, 3.3), 52, Crystal='#80c8ff*0.6')
    [R.put('TubSeat', *c(b, 3.2), b + 180, Paint=p) for b, p in ((146, '#8a4a80'),)]; R.put('Tinman2', *c(-155, 3.6), 30, Paint='#8a4a80'); R.mat(0, 1.6, 1, 0, .8, Paint='#ffd070', Fabric='#3a3a7a')
    # round the gallery: more of them, a bench to read on, somewhere to look down from
    [R.put('WandRack0', *c(b, 4.83), b + 180, up=3.6, scale=(.92, .95, 1), solid=.9, Neon=('#80c8ff*1', '#ff90ff*1', '#a0ff90*1')[k % 3]) for k, b in enumerate((-20, 14, 48, 82, 116))]; R.put('Perch2', *c(140, 3.9), 320, up=3.6, Fabric='#7a8ae8'); R.put('TableLamp1', *c(130, 4.4), 0, up=3.6, scale=1.3); R.mat(*c(30, 3.75), 1, 0, .62, up=3.6, Paint='#8a4a80', Fabric='#ffd070'); R.put('CogTable0', *c(30, 3.75), 20, up=3.6, scale=.7); [R.put(m, *c(b, r), a, up=3.6, scale=s, **w) for m, b, r, a, s, w in (('Perch2', 47, 3.55, 230, 1.0, dict(Fabric='#ff9ac8')), ('Perch2', 12, 3.45, 170, 1.0, dict(Fabric='#ffd070')), ('PipePot2', 99, 4.5, 0, .8, dict(Paint='#e0a030', Glow='#80c8ff*1')), ('Room/BookPile0', 65, 4.45, 40, 1.0, {}), ('Crate2', -4, 4.4, 20, .8, {}), ('Street/Basket1', 31, 4.55, 0, .9, {}))]
    # every so often one goes off
    for k in range(10):
        a = k * math.tau / 10; R.air('Archrock/LooseWand', 2.6 * math.cos(a), 3.4 + .7 * math.sin(a * 3), 5 + 2.6 * math.sin(a), math.degrees(a), 'Float', Glow=('#ffe080*1', '#ff9ae0*1', '#80e0ff*1', '#a8ffb0*1')[k % 4])
    R.air('AirBit5', 1.4, 2.2, 2.6, 0, 'Float', Glow='#80c8ff*1'); R.air('AirBit5', -1.6, 2.7, 3.0, 0, 'Float', Glow='#ff90ff*1'); R.air('Starfall/QuillAir', .7, 1.7, 7.6, 200, 'Write'); R.sparks(10, (-3.4, 2), (3.4, 8.4), (1.8, 5.6), '#a0c8ff*1', 2)
    R.put('Pendant2', 0, 5.0, 0, up=H - .1, loose=True, name='Sway', Neon='#ff90ff*1'); [R.lamp(*q) for q in ((-2.6, 2.6, 7.4, '#ffc890', 7, 1.2), (2.6, 2.6, 7.4, '#ffc890', 7, 1.2), (0, 2.6, 1.8, WARM, 7, 1.1), (0, 5.6, 5.0, '#a0c8ff', 9, 1.0))]
    ok = lambda x, z: math.hypot(x, z - 5) < 4.2; R.fill(clutter('shop', 3), (-4.4, .8), (4.4, 9.2), ok=ok, ways=(([(0, .3), (0, 2.4), (-2.2, 4.6), (-1.4, 6.6)], .75), ([(1.6, 2.6), (2.6, 2.0)], .8)), gap=1.0, most=9, seed=2)


def glitter(L):
    R = spot(L, 'Glitter', w=5.18, d=9.78, Paint='#8a4a80', Fabric='#ffd070', Crystal='#ff80d0*0.6', Quilt='QuiltPlum'); w = R.w; H = 6.3
    R.put('Till1', -1.4, 8.4, 180, Crystal='#80e0ff*0.6'); R.put('Till1', 1.4, 8.4, 180, Crystal='#ffd070*0.6'); R.mark('shop', 0, 9.3, 180, label='Glitter & Gold', index=2); R.mark('sign', 0, -.12, 0, dy=5.2, text='Glitter & Gold', size=.48)
    [R.put('GemCase0', x, z, a, Crystal=q, Paint=p) for x, z, a, q, p in ((-4.2, 5.4, 90, '#ff80d0*0.6', '#3f9a90'), (4.2, 5.4, 270, '#80ffb0*0.6', '#c84a3a'), (-3.0, 1.2, 0, '#ffd070*0.6', '#4a70b0'), (3.0, 1.2, 0, '#80e0ff*0.6', '#e0a030'))]; [R.put('GemCase1', x, z, k * 60, scale=1.2, Crystal=q) for k, (x, z, q) in enumerate(((-4.4, 2.8, '#80e0ff*0.6'), (4.4, 2.8, '#ff80d0*0.6'), (-3.2, 7.4, '#80ffb0*0.6'), (3.2, 7.4, '#ffd070*0.6')))]
    # the round in the middle: try them on
    R.put('Settle2', 0, 2.9, 0, Quilt='QuiltPlum', Paint='#e0a030'); R.put('CogTable0', 0, 4.9, 0, Paint='#8a4a80'); R.mark('mirror', -w + .08, 4.0, 270, dy=1.9, w=1.4, h=2.0, group='Glitter'); [R.put('Archrock/Safe', x, 9.0, a, scale=.95, solid=.9) for x, a in ((-3.0, 160), (3.0, 200))]; R.wall('WallBit11', 'n', 0, 3.6)
    [R.put('Sight/GoldPile', x, z, a, scale=s, solid=.6) for x, z, a, s in ((-4.4, 7.2, 40, .55), (4.4, 7.2, 100, .55))]; R.put('Vein0', 0, 9.66, 180, up=4.4, scale=1.5, solid=0, Crystal='#ff80d0*0.8')
    for k in range(10):                         # rings and stones going round over the case
        a = k * math.tau / 10; R.air('Archrock/GemAir%d' % (k % 3), 1.7 * math.cos(a), 2.6 + .4 * math.sin(2 * a), 4.8 + 1.7 * math.sin(a), 40 * k, 'Float', 1.2, Crystal=('#ff80d0*0.8', '#80e0ff*0.8', '#ffd070*0.8', '#80ffb0*0.8')[k % 4])
    R.air('Archrock/CoinAir', -1.6, 1.9, 7.4, 0, 'Spin'); R.air('Archrock/CoinAir', 1.7, 2.2, 7.4, 60, 'Spin'); R.air('Clockwork3', 2.6, 3.4, 3.4, 200, 'Flutter', Paint='#3f9a90', Glass='#ffb0e0*0.9'); R.song(4, (-4, 2), (4, 8), seed=3); R.sparks(8, (-4, 2), (4, 8), glow='#ffb0e0*1', seed=3)
    lamps(R, ((0, 4.8, H - .1),), 1); lamps(R, ((-3.4, 3.4, H - .1), (3.4, 3.4, H - .1))); [R.lamp(x, y, z, q, 7, 1.0) for x, y, z, q in ((-3.6, 2.4, 6.6, '#ffb0e0'), (3.6, 2.4, 6.6, '#a0ffd0'), (0, 3.0, 7.4, WARM), (0, 5.0, 8.6, '#ff90d8'))]
    R.hang((0, 2, 7, 8, 15, 4, 13, 12), 3, 'we', H, skip=(('w', 1.4, 7.2), ('e', 1.6, 6.4))); R.fill(clutter('shop', 4), (-w + .5, .8), (w - .4, 8.0), ways=(([(0, .3), (-1.9, 2.4), (-2.4, 5.4), (-1.6, 7.4)], .8), ([(0, .3), (1.9, 2.4), (2.4, 5.4), (1.6, 7.4)], .8)), gap=.95, most=14, seed=3)


def potions(L):
    R = spot(L, 'Potions', w=5.18, d=9.78, Paint='#5a9a4a', Fabric='#ffd070', Glow='#a0ff70*1'); w = R.w; H = 6.3
    R.put('Till2', 2.2, 5.0, 180, Glow='#ffd070*1'); R.mark('shop', 2.2, 6.3, 180, label='Fuse & Fizz Potions', index=3); R.mark('sign', 1.4, -.12, 0, dy=5.9, text='Fuse & Fizz', size=.44)
    [R.wall('Shelf2', 'n', x, Glow=g, Neon=n, Neon2=m) for x, g, n, m in ((-3.6, '#a0ff70*1', '#60e0ff*1', '#ff80d0*1'), (-1.1, '#ffd070*1', '#a0ff70*1', '#ff8050*1'), (1.4, '#ff90e0*1', '#ffd070*1', '#60e0ff*1'), (3.9, '#a0ff70*1', '#ff80d0*1', '#ffd070*1'))]; R.wall('Shelf2', 'e', 7.6, Glow='#ffd070*1'); R.wall('Shelf0', 'w', 7.8, Glow='#ff9ae0*1')
    # what's on: a kettle, three flasks talking, a cask
    R.put('Vat0', .2, 7.4, 0, Glow='#a0ff70*1'); R.put('Vat1', -2.6, 7.2, 180, Glow='#ffd070*1', Neon='#60e0ff*1', Neon2='#ff80d0*1'); R.put('Vat2', 4.3, 3.0, 270, Glow='#ff90e0*1'); R.put('Vat2', -4.4, 1.0, 40, scale=.9, Glow='#60e0ff*1')
    R.put('Vendor0', 4.5, 1.1, 300, Paint='#c84a3a'); R.diner(-1.6, 3.2, 3, 0, 10, r=.95, q=1); R.put('PipePot1', -3.0, 1.0, 0, Paint='#5a9a4a', Cap='#c84a80', Glow='#ffb0e0*1')
    # the loft: things that have to be left alone for a year
    R.wall('Shelf2', 'n', -3.0, up=3.6, Glow='#ff9ae0*1'); R.wall('Shelf0', 'w', 7.6, up=3.6); R.put('Vat2', -1.9, 6.4, 200, up=3.6, scale=.85, Glow='#ffd070*1'); R.put('TubSeat', -3.4, 6.2, 60, up=3.6, Paint='#8a4a80')
    R.air('AirBit7', .3, 2.2, 6.6, 0, 'Pour', Paint='#c84a3a'); R.air('AirBit2', -2.2, 2.5, 6.4, 200, 'Pour', Paint='#5a9a4a'); [R.air('Street/Jar%d' % (k % 3), 1.0 + .9 * k, 2.3 + .3 * (k % 2), 6.8, 40 * k, 'Float', .5, Pot=('#c84a80', '#3f9a90', '#e0a030', '#4a70b0')[k]) for k in range(4)]; R.air('Tinman1', .4, 0, 4.4, 200, 'Sweep', Paint='#5a9a4a'); R.air('Starfall/QuillAir', 2.6, 1.6, 4.9, 180, 'Write'); R.sparks(12, (-4, 2), (4.4, 8.6), (1.4, 5.6), '#c0ff90*1', 4)
    lamps(R, ((1.6, 3.4, H - .1), (2.2, 7.4, H - .1))); lamps(R, ((-1.8, 2.8, H - .1),), 2, Neon='#a0ff70*1'); [R.lamp(*q) for q in ((-2.4, 2.4, 6.2, '#c0ff90', 7, 1.1), (3.4, 2.6, 8.4, '#ffd090', 7, 1.0), (0, 1.8, 8.6, '#a0ff80', 6, .9), (-3.0, 5.2, 8.0, '#ffa0e0', 7, 1.0))]
    R.hang((0, 1, 2, 3, 6, 7, 10, 12, 17), 4, 'we', H, skip=(('w', 1.4, 6.4), ('e', 1.4, 6.4))); R.fill(clutter('shop', 5), (-w + .5, .8), (w - .4, 9.0), ways=(([(1.4, .3), (1.4, 3.6)], .9), ([(1.4, 1.6), (-3.0, 2.2), (-4.2, .7)], .7), ([(3.9, 5.2), (3.9, 7.4), (-1.0, 8.6)], .6)), gap=1.05, most=10, seed=4); R.lofts(clutter('shop', 1), most=3, seed=4)


# ------------------------------------------------------------------ the Gilded Rivet
def lobby(L):
    R = spot(L, 'Lobby', w=18, d=18, Paint='#a83a48', Fabric='#f0dcb0', Quilt='Quilt'); H = HOTEL['hall']; G = 4.2
    R.put('FishTank', 0, 0, 0, Paint='#a83a48', Quilt='QuiltTeal', Neon='#50e8e0*1', solid=.94)
    for k in range(9):                          # what swims in it
        a = k * 2.4; r = .5 + .15 * (k % 6); R.air('Clockwork2', r * math.cos(a), 1.7 + .24 * k, r * math.sin(a), 57 * k, 'School', .62, Paint=PAINT[k % 6])
    R.put('Pendant3', 0, 0, 0, up=H + .02, scale=1.25, loose=True, name='Sway'); [R.by('Pendant1', b, 10.0, up=H, loose=True, name='Sway') for b in (45, 112, 150, 210, 250, 315, 0)]
    # the desk: Mags', and behind it the machine with the keys to the rim
    [R.by('Till%d' % (k % 2), b, 13.7, Paint='#a83a48', Fabric='#e0a030') for k, b in enumerate((172.5, 184, 195.5))]; R.by('KeyEngine', 184, 17.0, solid=True, Paint='#a83a48', Fabric='#e0a030'); p = pt(184, 16.96); R.mark('desk', p[0], p[2], 4, dy=1.98, name='Lobby', atz=0, across=172); q = pt(181, 15.2); R.mark('npc', q[0], q[2], 1, key='Q')
    R.by('Shelf4', 165.5, 16.9, Paint='#3f9a90'); R.by('Shelf4', 201.5, 16.9, Paint='#3f9a90'); R.by('Tinman0', 168, 12.4, Paint='#a83a48'); R.mark('sign', *pt(184, 17.4)[[0, 2]], 184, dy=5.3, text='The Gilded Rivet', size=.6)
    # the bar, under the gallery on the side with the view
    bar = (58, 66.6, 75.2, 83.8, 92.4, 101); [R.by('Bar%d' % (k % 2), b, 13.4, 180, Paint='#3f9a90', Fabric='#e0a030') for k, b in enumerate(bar)]; [R.by('Bar2', b, 13.2, 180, Paint='#3f9a90') for b in (53, 106)]; [R.by('BackBar', b, 17.45, Paint='#3f9a90') for b in (63, 72.5, 82, 91.5, 101)]; [R.by('Perch1', b, 12.35, 0, Paint=PAINT[k % 6]) for k, b in enumerate(np.linspace(55, 104, 11))]
    [R.mark('mug', *pt(b, 13.3)[[0, 2]], 0, dy=1.13) for b in (57, 70, 80, 88, 96)]; R.mark('bell', *pt(63, 13.4)[[0, 2]], 243, dy=1.13); R.by('Tinman2', 78, 15.4, Paint='#e0a030')
    # two hollows to sink into: by the fire, and by the music
    for b0, q, m in ((20, 0, 'QuiltPlum'), (285, 3, 'QuiltTeal')):
        for k, d in enumerate((-19, 0, 19)):
            R.by('Settle0', b0 + d, 12.2, Quilt=m, Paint=PAINT[(q + k) % 6]); R.by('CogTable%d' % (0 if k != 1 else 3), b0 + d, 10.4 if k != 1 else 9.9, Paint=PAINT[(q + k + 1) % 6])
        [R.by('Settle1' if (k + q) % 2 else 'TubSeat', b0 + d, 8.0, 0, Quilt=QUILTS[(q + k) % 5], Paint=PAINT[(q + k + 3) % 6]) for k, d in enumerate((-20, -9, 9, 20))]; R.by('Mat0', b0, 9.9, 0, dy=.004, solid=0, scale=1.5); [R.by('TableLamp%d' % (k % 3), b0 + d, 12.8, scale=1.3) for k, d in enumerate((-9.5, 9.5))]
    R.by('Engine0', 38, 16.6, Paint='#c84a3a', scale=1.15); R.mark('hearth', *pt(38, 15.6)[[0, 2]], 218); R.by('Jukebox', 300, 16.7, Paint='#8a4a80'); R.by('Sight/Piano', 268, 15.6, solid=.9); R.by('Room/Stool', 268, 14.2)
    # the lift, which doesn't
    R.by('Lift', 119, 16.4, 180, solid=.9, Paint='#e0a030'); R.mark('sign', *pt(119, 15.3)[[0, 2]], 119, dy=2.95, text='Out of order', size=.26); [R.by('Archrock/Luggage%d' % (k % 2), b, r, a) for k, (b, r, a) in enumerate(((148, 16.2, 30), (152, 15.0, 140), (124, 14.6, 60), (216, 13.0, 20)))]; R.by('Vendor2', 150.5, 12.6, Paint='#a83a48')
    # half a gallery: books, beds in racks for whoever missed the last tram, somewhere to look down on it all from
    [R.by('Shelf4', b, 17.35, up=G, Paint=PAINT[k % 6]) for k, b in enumerate((262, 271, 280, 352, 1, 10))]; [R.by('Bunk', b, 17.0, 180, up=G, Paint=PAINT[k % 6], Fabric=CLOTH[k % 6]) for k, b in enumerate((312, 322, 332))]; [R.by('Shelf3', b, 17.35, up=G, Paint=PAINT[(k + 2) % 6]) for k, b in enumerate((45, 72))]
    for k, b in enumerate((248, 291, 342, 22, 58, 84)):
        R.by('Settle1', b - 3.4, 15.9, up=G, Quilt=QUILTS[k % 5], Paint=PAINT[(k + 1) % 6]); R.by('TubSeat', b + 3.4, 15.9, up=G, Paint=PAINT[(k + 4) % 6]); R.by('CogTable%d' % (0 if k % 2 else 3), b, 14.6, up=G, scale=.8); R.by('Mat1', b, 15.0, up=G, dy=.004, solid=0, Paint=CLOTH[k % 6], Fabric=PAINT[k % 6])
    R.by('Arcade0', 34, 17.0, up=G, Paint='#4a70b0'); R.by('Arcade1', 29.5, 17.0, up=G, Paint='#8a4a80'); R.mark('fours', *pt(302, 15.4)[[0, 2]], 302, up=G); R.by('Starfall/FourBoard', 302, 15.4, 0, up=G, scale=.92, solid=.6)
    R.ringed((2, 0, 13, 6, 15, 12, 4, 8, 14, 1), 17.86, (112, 127, 142.5, 157.5, 217.5, 232.5, 247.5, 262.5, 292.5, 307.5, 322.5, 337.5, 352.5), 2.1); R.ringed((7, 3, 11, 9, 14, 2, 13), 17.86, (105, 120, 135, 150, 165, 195, 210, 225), 6.4, up=0)
    R.mark('mirror', *pt(218, 17.86)[[0, 2]], 218, dy=1.9, w=2.2, h=3.0, group='Lobby'); R.mark('lampswitch', *pt(143.5, 17.80)[[0, 2]], 323.5, dy=1.4, group='RoomLobby')
    # the middle of the floor: islands of it, each with its own idea of comfort; the works of the lift going round overhead
    for k, b in enumerate((112, 158, 226, 340)):
        R.by('Settle2', b - 8, 9.0, 0, Quilt=QUILTS[k % 5], Paint=PAINT[(k + 1) % 6]); R.by('CogTable%d' % (1 if k % 2 else 3), b - 8, 7.0, Paint=PAINT[k]); R.by('Mat%d' % (1 if k % 2 else 3), b - 8, 7.3, dy=.004, solid=0, scale=1.25, Paint=CLOTH[k], Fabric=PAINT[(k + 2) % 6]); R.by('PipePot0', b + 9, 8.6, 90, Cap=GLOWCAP[k][0], Glow=GLOWCAP[k][1])
    R.by('Stall1', 214, 9.6, 180, Paint='#a83a48', Fabric='#f0dcb0'); R.by('PosterPost', 146, 11.4, Paint='#a83a48'); R.by('PosterPost', 122, 11.4, Paint='#3f9a90'); [R.by('Arcade%d' % k, b, 17.0, Paint=PAINT[k + 1]) for k, b in ((0, 238), (1, 234), (2, 230))]
    for k, (b, r, s_) in enumerate(((30, 6.4, .8), (100, 7.2, 1.0), (165, 6.6, .85), (235, 7.0, .95), (300, 6.6, .8))):
        q = pt(b, r); R.put('WallCog%d' % (k % 2), q[0], q[2], 0, up=H - .75 - .1 * (k % 2), scale=s_ * .62, turn=(90, 0, 0), loose=True, name='Cog' if k % 2 else 'CogBack', solid=0, Paint=PAINT[k])
    # it looks after itself: trays that come round, a kettle, notes, balloons somebody let go of
    R.air('Tinman0', 4.4, 0, -4.4, 210, 'Dance', Paint='#a83a48'); R.air('Tinman1', -5.0, 0, 4.4, 30, 'Sweep', Paint='#3f9a90'); R.air('AirBit7', *(lambda q: (q[0], 1.7, q[2]))(pt(20, 10.0)), 0, 'Pour', Paint='#c84a3a'); [R.air('AirBit6', *(lambda q: (q[0], 1.9 + .2 * (k % 2), q[2]))(pt(62 + 13 * k, 12.9)), 40 * k, 'Float') for k in range(4)]; [R.air('ToyBalloon%d' % (k % 2), 7 * math.cos(k * 2.1), 4.8 + .5 * (k % 3), 7 * math.sin(k * 2.1), 60 * k, 'Drift', Paint=PAINT[k % 6]) for k in range(6)]; [R.air('Clockwork%d' % (k % 2), 5.5 * math.cos(k * 1.6), 5.8 + .3 * k, 5.5 * math.sin(k * 1.6), 70 * k, 'Flock', Paint=PAINT[k], Fabric='#6a4a7a') for k in range(4)]; R.song(9, (-12, -12), (12, 12), (2.4, 6.5), 5); R.sparks(16, (-13, -13), (13, 13), (2, 7), seed=5)
    [R.lamp(*(lambda q: (q[0], y, q[2]))(pt(b, r)), c, 10, 1.2) for b, r, y, c in ((184, 14.6, 3.4, WARM), (80, 15.4, 2.6, '#ffc080'), (20, 11, 3.0, WARM), (285, 11, 3.0, WARM), (135, 14, 3.4, WARM), (240, 15, 2.8, WARM), (330, 15.4, 2.8, WARM), (270, 15.6, 6.4, WARM), (320, 15.6, 6.4, WARM), (10, 15.6, 6.4, WARM), (60, 15.6, 6.4, WARM))]
    ok = lambda x, z: math.hypot(x, z) < 16.9 and (math.hypot(x, z) > 4.6)
    R.fill(clutter('cosy', 1), (-17, -17), (17, 17), ok=ok, ways=(([tuple(pt(135, 17.6)[[0, 2]]), tuple(pt(135, 4.5)[[0, 2]])], 1.7), ([tuple(pt(255, 17.6)[[0, 2]]), tuple(pt(248, 5.2)[[0, 2]])], 1.2), ([tuple(pt(b, 5.0)[[0, 2]]) for b in range(0, 361, 20)], 1.0), ([tuple(pt(b, 11.8)[[0, 2]]) for b in range(110, 236, 9)], .9), ([tuple(pt(b, 11.4)[[0, 2]]) for b in range(50, 112, 8)], .8), ([tuple(pt(199, 14)[[0, 2]]), tuple(pt(206, 16)[[0, 2]])], 1.0), ([tuple(pt(334, 6)[[0, 2]]), tuple(pt(334, 16.4)[[0, 2]])], .8)), gap=1.0, most=40, seed=5); R.lofts(clutter('cosy', 2), most=9, seed=5)


# ------------------------------------------------------------------ the picture palace
def boiler(L):
    R = spot(L, 'Boiler', w=9.5, d=38, Paint='#c84a3a', Fabric='#c84a5a', Quilt='QuiltPlum'); yc, B, z0, z1 = BOILER; W = lambda h: math.sqrt(max(1, (B - .35) ** 2 - (h - yc) ** 2))
    # the foyer: corn, fizz, tickets, the bills
    R.put('Vendor1', -4.6, 3.6, 40, Fabric='#ffd070'); R.put('Vendor2', 4.4, 3.4, 215, Paint='#c84a3a', Fabric='#ffd070'); R.put('Vendor0', -7.4, 1.5, 60, Paint='#4a70b0'); R.put('Vendor0', -8.2, 3.4, 80, Paint='#8a4a80'); R.put('PosterPost', -2.9, 1.5, 20, Fabric='#ffd070'); R.put('PosterPost', 3.0, 1.4, 100, Paint='#3f9a90'); R.put('Settle0', -8.0, 6.4, 90, Quilt='QuiltPlum'); R.put('CogTable0', -6.4, 6.4, 0); R.put('Pew0', 5.8, 6.6, 270, Paint='#3f9a90'); R.put('Jukebox', 6.3, 1.4, 320, Paint='#8a4a80')
    R.mat(0, 3.6, 2, 0, 1.3); R.mat(0, 7.4, 1, 0, 1.0, Paint='#ffd070', Fabric='#8a3a5a'); R.mark('lampswitch', -2.46, .62, 0, dy=1.5, group='RoomBoiler')
    R.put('SetEngine', -7.6, 9.15, 180, Paint='#c84a3a', scale=.9); R.mark('videopanel', -7.6, 8.96, 180, dy=1.46)          # (behind the last row at the side: it faces the foyer, and nobody has to look round it)
    # eight rows, and cushions down in front, all of it well under the picture
    R.mark('video', 0, 38.08, 180, up=4.65, name='Boiler', w=16, h=9)
    for k in range(8):
        zz = 9.6 + 2.75 * k; h = -.31 * (k + 1); z = zz + 1.15; e = W(h) - .55; sofas = k in (2, 5)
        for x in ((-2.75, 0, 2.75) if sofas else (-3.55, -2.13, -.71, .71, 2.13, 3.55)):
            R.put('Settle0' if sofas else 'Pew2', x, z, 0, Quilt=QUILTS[(k + int(x > 0)) % 5], Paint=('#3f9a90', '#e0a030', '#4a70b0')[k % 3], Fabric=('#c84a5a', '#a83a70', '#8a4a80')[k % 3])
        for q in (-1, 1):
            for x in ((7.2,) if sofas else (6.35, 7.78, 9.2)):
                if x + .75 < e + .5:
                    R.put('Settle0' if sofas else 'Pew2', q * x, z, -4 * q, Quilt=QUILTS[(k + 2) % 5], Paint='#e0a030', Fabric=('#c84a5a', '#a83a70', '#8a4a80')[k % 3])
            R.lamp(q * (W(h + 1.2) - 1.0), h + 1.2, z, ('#ff9a60', '#ff80a0')[k % 2], 7, 1.0)
        [R.put('TableLamp%d' % (k % 3), q * 4.25, z + .9, 0, scale=.9) for q in (-1, 1)] if k % 2 else None
    F_ = -2.48
    for k in range(22):                         # the floor in front: sacks, sleepers, a cart full of cushions
        a, b = k % 8, k // 8; x = -7.0 + 2.0 * a + (b % 2) * .9; z = 31.4 + 1.9 * b
        if abs(x) < 6.2:
            R.put(('Perch2', 'Perch2', 'Perch3', 'Perch2')[k % 4], x, z, 10 * (-1) ** k, Fabric=CLOTH[k % 6], scale=1.15)
    [R.mat(x, z, i, a, 1.2) for x, z, i, a in ((-4.6, 33, 0, 0), (0, 32.4, 1, 0), (4.6, 33, 0, 90), (0, 35.6, 3, 40))]; R.put('MineCart1', -5.7, 36.0, 160, Paint='#e0a030'); R.put('MineCart1', 5.7, 36.0, 200, Paint='#3f9a90')
    # the balcony: settees, and the machine
    [R.put('Settle0', x, 6.6, 0, up=4.5, Quilt=QUILTS[(k + 1) % 5], Paint=PAINT[k]) for k, x in enumerate((-7.6, -4.7))]; R.put('Settle0', 5.4, 6.6, 0, up=4.5, Quilt='QuiltTeal'); [R.put('CogTable%d' % k, x, 3.2, 20 * k, up=4.5, Paint=PAINT[k]) for k, x in ((3, -7.4), (0, -4.4), (3, 4.4))]; R.put('Tinman1', -5.9, 3.0, 170, up=4.5, Paint='#e0a030', solid=0);          # (nobody sits behind the settees: they'd have a row of heads in the way)
    for p, z, a in (((-6.4, 0, 8.5), (6.2, 1.2, .12), 0), ((6.4, 0, 8.5), (6.2, 1.2, .12), 0), ((0, 0, 7.3), (5.4, 1.2, .12), 0), ((-3.0, 0, 7.9), (.12, 1.2, 1.4), 0), ((3.0, 0, 7.9), (.12, 1.2, 1.4), 0)):          # (its rail's low, to see over: there's more of it than shows)
        with R.here():
            L.box((p[0], 5.1, p[2]), z, yaw=a, name='Rail')
    R.put('Projector', 0, 6.2, 0, up=4.5, Paint='#4a70b0'); R.put('Shelf4', 0, .75, 0, up=4.5, scale=.9); R.put('Bench0', -3.0, 1.2, 0, up=4.5); R.put('CogTable0', -6.2, 8.0, 0, up=4.5, scale=.8); R.put('PipePot1', 3.0, 1.2, 0, up=4.5, Cap='#c84a80', Glow='#ffb0e0*1')
    R.air('AirBit6', -5.4, 1.9, 4.4, 0, 'Float'); R.air('Tinman0', -1.4, 0, 6.2, 200, 'Dance', Paint='#c84a3a'); R.air('AirBit2', .9, 6.7, 5.6, 0, 'Pour', Paint='#5a9a4a'); [R.air('ToyBalloon%d' % (k % 2), -6 + 3.4 * k, 3.0 + .3 * (k % 2), 2.6 + 1.2 * (k % 3), 50 * k, 'Drift', Paint=PAINT[k]) for k in range(4)]; R.sparks(16, (-4.6, 10), (4.6, 34), (11.2, 14.6), '#ffd0a0*1', 6)          # (up under the vault: nothing may come between a seat and the picture)
    [R.put('Pendant2', x, z, 0, up=yc + W(yc) * math.cos(x / 10.4) - .4, loose=True, name='Sway', Neon='#ff90c0*1') for x, z in ((-3.4, 11.6), (3.4, 11.6), (0, 17.2), (-3.4, 22.8), (3.4, 22.8))]; [R.put('Pendant0', x, z, 0, up=4.2, loose=True, name='Sway', scale=.8) for x, z in ((-5, 4.4), (0, 3.4), (4.6, 5.2))]
    [R.lamp(x, y, z, c, 9, 1.1) for x, y, z, c in ((-6, 2.8, 4, WARM), (0, 2.8, 4, WARM), (5, 2.8, 4.6, WARM), (-5.6, 6.6, 5, WARM), (5, 6.6, 5, WARM), (0, 7.2, 14, '#ffb090'), (0, 7.0, 22, '#ff90a0'), (-5.6, .4, 33, '#ff9a70'), (5.6, .4, 33, '#ff9a70'))]
    for z in (12.4, 18.0, 23.6, 29.2):           # a lamp on every other rib
        [(R.put('WallBit7', q * (W(3.6) - .12), z, -90 * q, up=3.3, solid=0, scale=1.1, Paint='#e0a030', Neon=('#ff90c0*1', '#ffb060*1')[int(z) % 2]), R.lamp(q * 8.4, 4.0, z, ('#ffb070', '#ff90a0')[int(z) % 2], 9, 1.1)) for q in (-1, 1)]
    [R.lamp(q * 8.9, 5.0, 37.0, '#ffc080', 7, .8) for q in (-1, 1)]; [R.put('WallBit%d' % c, q * (W(1.8) - .16), z, -90 * q, up=1.9, solid=0, Paint=PAINT[c % 6]) for q, z, c in ((-1, 5.0, 6), (-1, 8.0, 2), (1, 5.6, 13))]


# ------------------------------------------------------------------ the clock room
def reading(L):
    R = spot(L, 'Reading', w=11.4, d=11.4, Paint='#4a70b0', Fabric='#e0a030', Quilt='QuiltBlue'); RW_, G = 11.30, 4.4
    # the pit: four settles in a ring round a stove that's older than the town
    [R.by('Settle2', b, 2.35, 180, Quilt=QUILTS[k], Paint=PAINT[(k + 2) % 6]) for k, b in enumerate((45, 135, 225, 315))]; R.put('Engine0', 0, 0, 0, scale=.72, Paint='#c84a3a'); [R.by('Starfall/BookTower%d' % (k % 2), b, 3.8, 40 * k, scale=.42) for k, b in enumerate((20, 110, 200, 290))]; [R.by('TableLamp%d' % (k % 3), b, 3.75, scale=1.2) for k, b in enumerate((70, 160, 250, 340))]
    # shelves right round under the gallery, and right round again on it
    low = (131, 146, 161, 176, 191, 206, 221, 236, 251, 266); [R.by('Shelf4', b, RW_ - .1, scale=(1.08, 1.35, 1), Paint=PAINT[k % 6], Fabric=CLOTH[k % 6]) for k, b in enumerate(low)]; [R.by('Shelf4', b, RW_ - .1, up=G, scale=(1.08, 1.35, 1), Paint=PAINT[(k + 3) % 6], Fabric=CLOTH[(k + 2) % 6]) for k, b in enumerate(range(116, 270, 15))]
    [R.by('Room/LibraryLadder', b, 9.8, up=u, scale=.9) for b, u in ((153, None), (243, None), (198, G))]
    # behind the clock's face, on the step: desks, and the works going round over them
    R.by('LongTable2', -24, 9.2, Paint='#c84a3a'); R.by('LongTable2', 24, 9.2, Paint='#3f9a90'); [R.by('Perch0', b, 8.05, 0, Paint=PAINT[k]) for k, b in enumerate((-29, -19, 19, 29))]; R.by('Bench0', 0, 10.4, 180)
    for b, r, y, m, s, n in ((0, 11.0, 5.4, 'WallCog1', .62, 'Mill'), (-17, 10.8, 3.6, 'WallCog1', .40, 'MillBack'), (16, 10.8, 7.4, 'WallCog1', .46, 'MillBack'), (15, 10.9, 3.7, 'WallCog1', .28, 'MillBack')):
        p = pt(b, r); R.put(m, p[0], p[2], 180 + b * .1, up=y, scale=s, loose=True, name=n, solid=0)
    # round the floor: corners to read in, a globe, a glass, chess
    for k, (b, r) in enumerate(((58, 7.0), (128, 6.6), (180, 6.6), (232, 6.6), (322, 8.6))):
        R.by('TubSeat' if k % 2 else 'Settle1', b - 7, r, 180 + 60, Quilt=QUILTS[k % 5], Paint=PAINT[k % 6]); R.by('CogTable%d' % (3 if k == 2 else 0), b + 3, r + .2, scale=.8); R.by('TubSeat', b + 12, r, 180 - 60, Paint=PAINT[(k + 2) % 6]); R.by('Mat1' if k % 2 else 'Mat3', b, r, dy=.004, solid=0, Paint=CLOTH[k], Fabric=PAINT[k % 6])
    R.by('Starfall/GlobeBig', 85, 6.8, scale=.62, solid=.8); R.by('Starfall/ScopeSmall', 304, 7.0, 0, solid=.7); R.mark('pens', *pt(276, 7.2)[[0, 2]], 0)
    [R.by('Settle1', b, 9.0, up=G, Quilt=QUILTS[k % 5], Paint=PAINT[(k + 1) % 6]) for k, b in enumerate((112, 150, 178, 206, 244))]; [R.by('CogTable0', b + 7.5, 9.0, up=G, scale=.7) for b in (112, 150, 206, 244)]; R.by('Hammock0', 264, 9.6, 90, up=G, Fabric='#7a8ae8')
    R.ringed((2, 13, 6, 15, 0, 8, 10), RW_, (67.5, 90 - 1, 292.5 + 22.5, 337.5, 22.5, 45), 2.6); R.ringed((7, 11, 14, 4, 12, 3), RW_, (45, 67.5, 90, 292.5, 315, 337.5), 7.6, up=0)
    # books on the wing, a duster, ink that knows what you meant
    [R.air('Room/Tome', 5.6 * math.cos(k * 1.3), 2.6 + .55 * (k % 5), 5.6 * math.sin(k * 1.3), 47 * k, 'FloatingBook', Paint=PAINT[k % 6]) for k in range(10)]; [R.air('Starfall/BookFlock', 6.5 * math.cos(k * 2.1), 6.6 + .4 * k, 6.5 * math.sin(k * 2.1), 80 * k, 'Flock', Paint=PAINT[(k + 2) % 6]) for k in range(4)]; [R.air('Starfall/QuillAir', *(lambda q: (q[0], 1.45, q[2]))(pt(b, 9.0)), b, 'Write') for b in (-26, 21)]; R.air('Tinman1', *(lambda q: (q[0], 0, q[2]))(pt(100, 7.4)), 200, 'Sweep', Paint='#4a70b0'); R.song(6, (-7, -7), (7, 7), (2.6, 8), 7); R.sparks(12, (-8, -8), (8, 8), (2, 9), seed=7)
    R.put('Pendant3', 0, 0, 0, up=15.2, scale=1.2, loose=True, name='Sway'); [R.by('Pendant1', b, 6.2, up=9.6 + 3.2, loose=True, name='Sway') for b in (60, 180, 300)]; [R.lamp(*(lambda q: (q[0], y, q[2]))(pt(b, r)), c, 10, 1.15) for b, r, y, c in ((0, 8, 3.2, WARM), (150, 8.6, 2.8, WARM), (215, 8.6, 2.8, WARM), (270, 8, 2.8, WARM), (70, 7, 3.2, WARM), (0, 0, 2.4, '#ff9a50'), (150, 9, 6.8, WARM), (215, 9, 6.8, WARM), (0, 4, 9.5, WARM))]
    ok = lambda x, z: 4.9 < math.hypot(x, z) < 10.2
    R.fill(clutter('cosy', 3), (-10.5, -10.5), (10.5, 10.5), ok=ok, ways=(([tuple(pt(112.5, 11.2)[[0, 2]]), tuple(pt(112.5, 4.4)[[0, 2]])], .9), ([tuple(pt(292.5, 11.2)[[0, 2]]), tuple(pt(292.5, 4.4)[[0, 2]])], .9), ([tuple(pt(b, 5.6)[[0, 2]]) for b in range(0, 361, 20)], .55), ([tuple(pt(b, 9.4)[[0, 2]]) for b in range(124, 280, 12)], .7), ([tuple(pt(41, 5.4)[[0, 2]]), tuple(pt(41, 9.8)[[0, 2]])], .9)), gap=1.05, most=16, seed=7); R.lofts(clutter('cosy', 4), most=5, seed=7)


# ------------------------------------------------------------------ the big shed
def hangar(L):
    R = spot(L, 'Hangar', w=10.2, d=24, Paint='#e0a030', Fabric='#3f9a90'); w = R.w
    R.put('Walker', -6.1, 12.5, 180, up=-.6, solid=True, Paint='#c84a3a', Fabric='#e0a030', Neon='#60e0ff*1'); R.put('WalkerLeg', -6.0, 20.4, 0, Paint='#c84a3a'); R.mark('sign', 0, -.12, 0, dy=7.6, text='The Big Shed', size=.8); R.mark('sign', 0, 24.12, 180, dy=7.6, text='Mind the walker', size=.7)
    R.put('ChainHoist0', 0, 17.2, 90, up=8.66, loose=True, name='Sway', Paint='#4a70b0'); R.put('ChainHoist1', 0, 6.0, 0, up=8.66, loose=True, name='Sway'); R.put('ChainHoist1', 0, 21.6, 0, up=8.66, loose=True, name='Sway')
    # the left side, before the pit and behind it
    [R.wall('Shelf1', 'w', z, scale=(1, 1.1, 1), Paint=p) for z, p in ((2.0, '#4a70b0'), (4.6, '#3f9a90'), (22.0, '#8a4a80'))]; R.put('Engine0', -8.9, 6.4, 90, scale=1.1, Paint='#3f9a90'); R.put('Scrap0', -6.4, 3.4, 30); R.put('MineCart0', -4.2, 2.0, 20, Paint='#4a70b0'); R.put('Smithing0', -3.6, 5.0, 200); R.put('Smithing1', -6.0, 5.4, 160); R.put('Scrap1', -8.6, 18.0, 90)
    # the shop floor on the right, under the drawing office
    [R.wall('Bench%d' % k, 'e', z, Paint=p, off=.5) for k, z, p in ((2, 3.4, '#c84a3a'), (0, 5.9, '#4a70b0'), (1, 8.4, '#8a4a80'))]; [R.put('Perch0', 8.4, z, 90, Paint=PAINT[j]) for j, z in enumerate((3.4, 5.9, 8.4))]; R.put('LongTable2', 5.6, 5.0, 90, Paint='#c84a3a'); R.put('Tinman2', 4.2, 7.6, 250, Paint='#4a70b0'); R.put('Smithing3', 6.4, 9.8, 180); R.put('Crate1', 4.4, 2.9, 20)
    [R.put(m, x, z, a, Paint=p) for m, x, z, a, p in (('Engine1', 8.9, 12.8, 270, '#c84a3a'), ('Engine2', 8.6, 15.8, 270, '#3f9a90'), ('Engine0', 9.1, 18.4, 270, '#e0a030'))]; [R.wall('Shelf1', 'e', z, scale=(1, 1.1, 1), Paint=p) for z, p in ((20.4, '#c84a3a'), (22.9 - .4, '#4a70b0'))]; R.put('Scrap3', 6.6, 19.6, 200, Paint='#8a4a80')
    # upstairs: plans, tea, two beds nobody admits to, and the whistle
    U = 4.3; R.put('LongTable2', 8.6, 3.6, 90, up=U); R.put('Perch0', 7.4, 3.6, 90, up=U); [R.put('Shelf4', 9.7, z, 270, up=U, Paint=p) for z, p in ((6.4, '#c84a3a'), (9.0, '#4a70b0'))]; R.lounge(7.9, 12.2, 270, up=U, q=2, sides=(1, 0)); R.put('Bunk', 9.0, 16.6, 270, up=U, Fabric='#7a8ae8'); R.put('Bunk', 9.0, 19.2, 270, up=U, Paint='#3f9a90'); R.put('Jukebox', 9.2, 21.6, 260, up=U, Paint='#4a70b0'); R.diner(7.4, 21.4, 3, 3, 0, up=U, q=2)
    R.put('SetEngine', 6.2, 1.8, 0, up=U, scale=.8, Paint='#c84a3a'); R.mark('horn', 6.2, 1.8, 180, up=U)
    # tools that have got the idea
    for k, (x, y, z) in enumerate(((-3.4, 2.6, 9.6), (-9.0, 3.4, 11.6), (-4.6, 5.4, 10.2), (-7.6, 5.8, 15.4), (-6.0, 2.2, 19.6), (5.4, 2.0, 6.4), (-3.0, 4.0, 14.6))):
        R.air('AirBit%d' % (k % 4), x, y, z, 50 * k, ('Paint', 'Knit', 'Pour', 'Paint')[k % 4], 1.4, Paint=PAINT[k % 6], Neon='#60e0ff*1')
    [R.air('Tinman%d' % (k % 3), x, y, z, a, ('Dance', 'Sweep', 'Dance')[k % 3], Paint=PAINT[(k + 1) % 6]) for k, (x, y, z, a) in enumerate(((1.6, 0, 9.4, 200), (-1.6, 0, 19.6, 60), (2.4, 0, 3.4, 220)))]; [R.air('AirBit4', x, y, z, 0, 'Spin', s) for x, y, z, s in ((-7.4, 7.4, 10.4, 1.4), (-4.0, 6.6, 15.8, 1.0), (4.4, 3.2, 9.4, .9))]; R.sparks(12, (-9, 6), (-2, 20), (1, 6), '#80e0ff*1', 8); R.song(5, (-3, 2), (3, 22), (2, 6), 8)
    lamps(R, ((-1.6, 3.0, 8.8), (-1.6, 12.0, 8.8), (-1.6, 21.0, 8.8)), 1); lamps(R, ((7.6, 4.6, 4.0), (7.6, 9.6, 4.0), (7.6, 14.4, 4.0), (7.6, 20.6, 4.0))); [R.lamp(*q) for q in ((-6, 3.0, 4, WARM, 10, 1.3), (-6, 1.0, 9.0, '#ffd0a0', 9, 1.2), (-6, 3.0, 20, WARM, 10, 1.3), (1.6, 3.4, 8, WARM, 11, 1.2), (1.6, 3.4, 18, WARM, 11, 1.2), (7.8, 6.8, 5, WARM, 9, 1.1), (7.8, 6.8, 12, WARM, 9, 1.1), (7.8, 6.8, 19, WARM, 9, 1.1))]
    ok = lambda x, z: not (-10 < x < -2.0 and 7.0 < z < 17.4)
    R.fill(clutter('works', 1), (-w + .7, 1.0), (w - .6, 23), ok=ok, ways=(([(0, -.5), (0, 24.5)], 2.1), ([(0, 5), (3.6, 5.6), (3.6, 9.4)], .8), ([(3.0, 12), (4.5, 13.2)], 1.0), ([(4.5, 21.5), (3, 22.4)], 1.0), ([(-1, 6.4), (-7, 6.6)], .7), ([(-2, 18.4), (-8, 18.6)], .7)), gap=1.15, most=20, seed=8); R.lofts(clutter('cosy', 0), most=6, seed=8)
    R.hang((0, 1, 5, 6, 10, 12, 13, 15, 16), 8, 'w', 5.0, skip=(('w', .8, 6), ('w', 20.6, 23.4)), low=2.3)


# ------------------------------------------------------------------ the canteen
def canteen(L):
    R = spot(L, 'Canteen', w=4.98, d=12.98, Paint='#3f9a90', Fabric='#ffd070'); w = R.w; H = 6.2
    R.mark('sign', -1.0, -.12, 0, dy=5.2 + .55, text='Slag & Skillet', size=.42)
    [R.put('Bar%d' % k, x, 8.15, 180, Paint='#c84a3a', Fabric='#ffd070') for k, x in ((0, .9), (1, 2.9))]; R.put('Bar2', 4.3, 8.1, 180, Paint='#c84a3a'); [R.put('Perch1', x, 7.05, 0, Paint=PAINT[k]) for k, x in enumerate((.2, 1.1, 2.0, 2.9, 3.8))]; [R.mark('mug', x, 8.1, 0, dy=1.13) for x in (.4, 1.6, 2.3)]; R.mark('bell', 3.6, 8.1, 180, dy=1.13)
    # the kitchen: what's in the pots is on the board, in goblin
    R.wall('BackBar', 'n', 3.4, Paint='#c84a3a'); R.put('Vat0', .8, 12.0, 180, Glow='#ffb050*1'); R.put('Engine0', -1.0, 12.2, 180, scale=.95, Paint='#c84a3a'); R.wall('Shelf0', 'e', 10.6, Paint='#e0a030'); R.put('LongTable1', 1.2, 10.1, 0, scale=.85); R.put('Vat2', -3.9, 11.9, 140, Glow='#ffd070*1'); R.wall('Shelf0', 'w', 9.6, scale=.95, Paint='#8a4a80')
    # tables: this side of the bar and up over the kitchen
    R.diner(-2.0, 1.9, 4, 2, 10, q=0); R.diner(3.4, 2.0, 4, 2, 40, q=2); R.supper(1.7, 4.9, 1, 0); R.diner(-1.6, 5.0, 4, 2, 30, q=4); R.diner(-2.6, 8.8, 4, 2, 0, up=3.5, q=1); R.diner(-2.5, 11.4, 4, 3, 20, up=3.5, q=3)
    R.air('AirBit7', .8, 2.4, 11.4, 180, 'Pour', Paint='#c84a3a'); [R.air('AirBit6', -1.0 + 1.2 * k, 1.9 + .25 * (k % 2), 6.4 + .3 * k, 40 * k, 'Float') for k in range(4)]; R.air('Tinman0', .5, 0, 3.2, 180, 'Dance', Paint='#c84a3a'); R.air('Tinman0', 2.9, .24, 9.4, 20, 'Dance', Paint='#3f9a90'); R.air('AirBit1', 1.8, 1.7, 10.0, 90, 'Knit', .9); R.song(3, (-4, 2), (4, 7), seed=9)
    lamps(R, ((-1.9, 2.0, H - .1), (3.0, 2.2, H - .1), (1.6, 5.2, H - .1), (2.4, 9.6, H - .1))); lamps(R, ((-2.5, 9.9, H + .9),)); [R.lamp(*q) for q in ((-2, 2.6, 4.6, WARM, 8, 1.1), (3.2, 2.8, 10.6, '#ffc080', 8, 1.2), (-2.4, 2.4, 10.6, WARM, 7, 1.0), (-2.6, 5.4, 10, WARM, 7, 1.0))]
    R.hang((0, 3, 5, 9, 12, 16, 17, 2, 4), 9, 'we', H, skip=(('w', 2.0, 8.6), ('w', 9.8, 11.6), ('e', 2.4, 4.4), ('e', 6.2, 8.2), ('e', 9.8, 11.6))); R.fill(clutter('shop', 2), (-w + .5, .8), (w - .4, 12.4), ways=(([(.8, .3), (.4, 3.4), (-.1, 7), (-.4, 9.4)], .85), ([(.4, 2.4), (-4.0, 1.4)], .7)), gap=1.1, most=8, seed=9)


# ------------------------------------------------------------------ in the wall
def welcome(L):
    R = spot(L, 'Welcome', w=5.42, d=12.0, Paint='#c84a3a', Fabric='#ffd070', Quilt='QuiltMustard'); w = R.w; H = 6.1
    R.mark('sign', 0, -.14, 0, dy=6.25, text='Start here', size=.52)
    # the boards: which way's what, how to behave, who's about, the time, thanks
    notice(R, 'guide', -w + .05, 6.6, 90, 1.95 + .1, 1.13, Paint='#c84a3a'); notice(R, 'rules', -2.9, 11.86, 180, 2.15, .95, Paint='#3f9a90'); notice(R, 'players', w - .05, 2.4 + .3, 270, 2.15 + 2.6, .95, Paint='#4a70b0'); notice(R, 'clock', -2.9, 11.86, 180, 4.75, .95, Paint='#e0a030'); notice(R, 'credits', 2.9, 11.86, 180, 1.75, .95, Paint='#8a4a80'); notice(R, 'dorms', -w + .05, 2.2, 90, 2.1, .95, Paint='#5a9a4a')
    # sit down and read them
    R.put('Settle0', -1.0, 6.6, 270, Quilt='QuiltMustard', Paint='#c84a3a'); R.put('CogTable0', -2.4, 6.6, 0); R.put('Settle1', -2.2, 4.9 + .1, 330, Quilt='QuiltTeal'); R.put('TubSeat', -2.2, 8.4, 210, Paint='#4a70b0'); R.mat(-1.9, 6.7, 0, 90, .9)
    R.put('Till1', .7, 9.7, 195, Paint='#c84a3a', Fabric='#ffd070'); R.put('Tinman1', .9, 10.9, 195, Paint='#4a70b0', solid=0); R.put('Oracle', 3.6, 8.7, 200, Paint='#8a4a80', Neon='#a0ffd0*1'); a = math.radians(200); R.mark('fortune', 3.6 + .45 * math.sin(a), 8.7 + .45 * math.cos(a), 200)
    R.put('Archrock/Luggage0', 1.6, 1.2, 30); R.put('Archrock/Luggage1', -2.4, 1.1, 170); R.put('Tinman2', 1.5, 3.4, 210, Paint='#e0a030')
    R.lounge(3.2, 9.6, 180, up=3.6, sides=(0, 1), q=1); R.put('Shelf4', 1.8, 11.55, 180, up=3.6, scale=.95); R.put('Shelf3', 4.2, 11.55, 180, up=3.6, scale=.95)
    R.air('AirBit7', -2.4, 1.8, 6.6, 0, 'Pour', Paint='#c84a3a'); R.air('ToyBalloon0', .8, 3.4, 4.0, 0, 'Drift', Paint='#c84a3a'); R.air('ToyBalloon1', -.6, 3.9, 9.4, 60, 'Drift', Paint='#3f9a90'); R.air('Starfall/QuillAir', -1.6, 1.7, 11.2, 0, 'Write'); R.song(4, (-4, 2), (3, 10), seed=10); R.sparks(6, (-4, 2), (4, 10), seed=10)
    lamps(R, ((-1.6, 2.8, H - .1), (-1.8, 6.6, H - .1), (-1.6, 10.0, H - .1), (2.6, 4.2, H - .1))); [R.lamp(*q) for q in ((-3, 3.0, 4, WARM, 8, 1.2), (-3, 3.0, 9.6, WARM, 8, 1.2), (3.2, 2.6, 9.6, WARM, 7, 1.0), (3, 5.4, 9.4, WARM, 7, 1.0), (3, 3, 2.4, WARM, 8, 1.1))]
    R.fill(clutter('cosy', 5), (-w + .6, .9), (w - .6, 11.2), ways=(([(0, .3), (.4, 3.4), (.4, 8.4), (-1, 10.6)], .9), ([(.4, 2.0), (4.5, 1.2)], .75), ([(.4, 8), (3, 7.6)], .7), ([(-4.6, 9.6), (-1, 10.4)], .6)), gap=.95, most=16, seed=10)


def mirrors(L):
    R = spot(L, 'Mirrors', w=5.42, d=12.0, Paint='#8a4a80', Fabric='#ff9ac8', Quilt='QuiltPlum', Neon='#ff80d0*1', Neon2='#80e0ff*1'); w = R.w; H = 6.1
    R.mark('sign', 0, -.14, 0, dy=5.1, text='Hall of Mirrors', size=.40)
    R.mark('mirror', 0, 11.9, 0, up=2.65, w=9.6, h=4.6, group='Mirrors'); R.mark('mirror', -w + .06, 5.6, 270, dy=2.0, w=3.2, h=3.2, group='MirrorsWest'); [R.put('Bulbs1', 0, 11.6, 0, up=y, solid=0) for y in (5.9,)]
    # tables with bulbs round them; rails of somebody else's clothes
    for k, z in enumerate((2.2, 5.0, 7.0 - .1)):
        R.wall('GemCase0', 'e', z, off=.42, Paint=PAINT[k], Crystal='#ff80d0*0.6'); R.wall('WallBit7', 'e', z, 1.7, off=.02, scale=1.3); R.put('Perch0', w - 1.6, z, 90, Paint=PAINT[(k + 3) % 6], Fabric='#ff9ac8')
    R.put('Rail0', -4.4, 2.2, 90, Fabric='#ff9ac8', Paint='#3f9a90'); R.put('Rail0', -4.4, 9.0, 90, Fabric='#7a8ae8', Paint='#c84a3a'); R.put('Mannequin0', -2.2, 1.1, 200, Paint='#c84a3a', Fabric='#ff9ac8'); R.put('Mannequin2', 2.4, 1.1, 170, Paint='#3f9a90'); R.put('Mannequin1', 4.6, 9.2, 250)
    R.put('Settle2', 0, 2.2, 0, Quilt='QuiltPlum', Paint='#e0a030'); R.put('Settle1', -1.7, 5.1, 130, Quilt='QuiltTeal', Paint='#8a4a80'); R.put('TubSeat', 1.7, 5.1, 230, Paint='#3f9a90'); R.put('CogTable0', 0, 4.1, 0); R.put('Speaker1', -4.7, 11.0, 150, Paint='#8a4a80'); R.put('Speaker1', 4.7, 11.0, 210, Paint='#8a4a80')
    R.put('MirrorBall', 0, 8.6, 0, up=H - .1, scale=.7, loose=True, name='Spin', solid=0); [R.air('AirBit3', x, 2.2, z, a, 'Paint', Paint=p, Neon=n) for x, z, a, p, n in ((3.6, 3.4, 90, '#c84a3a', '#ff80d0*1'), (3.4, 6.0, 90, '#3f9a90', '#80e0ff*1'))]; R.air('Archrock/AirHat0', -2.6, 3.2, 6.4, 0, 'Drift', Paint='#8a4a80'); R.air('Archrock/AirHat2', 1.4, 3.6, 6.8, 90, 'Drift', Paint='#c84a3a'); R.sparks(12, (-4, 2), (4, 11), glow='#ffb0e8*1', seed=11); R.song(3, (-3, 3), (3, 9), seed=11, glow='#ffb0e0*1')
    lamps(R, ((0, 4.0, H - .1),), 1); lamps(R, ((-3.6, 6.6, H - .1), (3.2, 6.6, H - .1)), 2); [R.lamp(*q) for q in ((-3, 3.4, 10, '#ffc0e0', 8, 1.2), (3, 3.4, 10, '#c0e0ff', 8, 1.2), (3.6, 2.6, 4, WARM, 7, 1.1), (-3.6, 2.6, 4, WARM, 7, 1.1), (0, 3, 1.6, WARM, 7, 1.0))]
    R.fill(clutter('cosy', 4), (-w + .6, .9), (w - .6, 7.2), ways=(([(0, .3), (-1.4, 1.8), (-2.6, 4.0), (-2.4, 7.2), (0, 9)], .8), ([(0, .3), (1.6, 1.8), (2.6, 4.0), (2.4, 7.2)], .8)), gap=1.05, most=8, seed=11); R.mark('lampswitch', w - .1, .9, 270, dy=1.45, group='RoomMirrors')


def bilge(L):
    R = spot(L, 'Bilge', w=5.42, d=13.0, Paint='#3f9a90', Fabric='#e8604c', Quilt='QuiltTeal', Neon='#50e8ff*1', Neon2='#ff9050*1'); w = R.w; H = 6.1
    R.mark('sign', -1.2, -.24, 0, dy=5.4, text='The Bilge', size=.62)
    [R.wall('BackBar', 'n', x, Paint='#c84a3a') for x in (-3.8, -1.1)]; [R.put('Bar%d' % k, x, 10.3, 180, Paint='#3f9a90', Fabric='#e0a030') for k, x in ((1, -3.6), (0, -1.6))]; R.put('Bar2', -.2, 10.3, 180, Paint='#3f9a90'); [R.put('Perch1', x, 9.35 - .4, 0, Paint=PAINT[k]) for k, x in enumerate((-4.2, -3.3, -2.4, -1.5))]; [R.mark('mug', x, 10.25, 0, dy=1.13) for x in (-4.1, -2.6, -1.2)]; R.mark('bell', -2.0, 10.3, 180, dy=1.13)
    # the hollow, with a net over it; a tub that's taken on water on purpose
    [R.put('Settle1', -1.8 + 1.75 * math.sin(a), 5.2 + 1.75 * math.cos(a), math.degrees(a) + 180, Quilt=QUILTS[k], Paint=PAINT[(k + 1) % 6]) for k, a in enumerate(np.radians((70, 160, 250, 340)))]; R.put('CogTable3', -1.8, 5.2, 0); R.put('Jukebox', -4.8, 1.3, 60, Paint='#c84a3a'); R.put('Arcade1', -4.7, 3.0, 90, Paint='#4a70b0'); R.wall('Starfall/DartBoard', 'w', 7.6, 1.75, off=.04); R.mark('darts', -w + .06, 7.6, 90, dy=1.75)
    R.diner(3.4, 7.2, 4, 1, 10, q=2); R.diner(3.4, 10.8, 4, 2, 30, q=4); R.put('Arcade2', 4.7, 5.2, 270, Paint='#8a4a80'); R.put('Dockside1', 2.2, 12.2, 200); R.put('Street/Barrel', 1.3, 12.3, 0, solid=.8)
    R.put('Hammock0', 3.4, 6.4, 0, up=3.5, Fabric='#e8604c'); R.put('Hammock1', 3.4, 8.6, 0, up=3.5, Paint='#4a70b0'); R.put('Settle0', 3.2, 12.0, 180, up=3.5, Quilt='QuiltTeal'); R.put('CogTable0', 3.2, 10.6, 0, up=3.5); R.put('Shelf0', 4.95, 10.6, 270, up=3.5, scale=.95)
    [R.put('NeonSign%d' % k, x, 12.9, 180, up=y, solid=0, scale=.8, Neon=n, Neon2=m) for k, x, y, n, m in ((7, -2.45, 4.6, '#50e8ff*1', '#ff9050*1'), (1, -4.4, 4.5, '#ffd060*1', '#ff80c0*1'))]
    [R.air('Clockwork2', -1.8 + 1.7 * math.cos(k * 1.25), 3.0 + .3 * (k % 3), 5.2 + 1.7 * math.sin(k * 1.25), 70 * k, 'School', .9, Paint=PAINT[k % 6]) for k in range(6)]; R.air('LampJelly1', .9, 4.3, 3.4, 0, 'Drift', Glow='#a0f0ff*1'); R.air('LampJelly1', -4.0, 4.6, 5.4, 0, 'Drift', Glow='#ffc0a0*1'); R.air('Tinman0', .6, 0, 7.6, 200, 'Dance', Paint='#3f9a90'); [R.air('AirBit6', -3.6 + 1.1 * k, 2.0, 9.6, 40 * k, 'Float') for k in range(3)]; R.sparks(8, (-4, 2), (4, 11), glow='#a0f0ff*1', seed=12)
    lamps(R, ((-1.8, 5.2, H - .1),), 2, Glow='#a0f0ff*1'); lamps(R, ((-3.4, 9.6, H - .1), (.8, 2.4, H - .1), (.8, 9.6, H - .1))); [R.lamp(*q) for q in ((-1.8, 2.2, 5.2, '#90e8ff', 7, 1.1), (3.4, 2.6, 7, WARM, 7, 1.0), (3.4, 2.6, 11, WARM, 7, 1.0), (-3, 3, 11.4, WARM, 7, 1.0), (3.2, 5.4, 9, WARM, 8, 1.0), (0, 3, 1.6, WARM, 7, 1.0))]
    R.hang((1, 3, 4, 7, 8, 11, 12, 17, 9), 12, 'we', H, skip=(('w', .6, 3.8), ('w', 6.0, 9.2), ('e', .6, 5.0))); R.fill(clutter('quay', 0), (-w + .6, .9), (w - .6, 12.2), ways=(([(-1.2, .3), (.5, 3), (.7, 8.6), (.5, 11.6)], .85), ([(.2, 1.8), (4.5, .8)], .65), ([(.6, 8.4), (-4.6, 8.6)], .55), ([(.4, 11.4), (-4.6, 11.4)], .5)), gap=1.05, most=9, seed=12); R.mark('lampswitch', w - .1, 9.4, 270, dy=1.45, group='RoomBilge')


ROOMS = [outfitters, wands, glitter, potions, lobby, boiler, reading, hangar, canteen, welcome, mirrors, bilge]
